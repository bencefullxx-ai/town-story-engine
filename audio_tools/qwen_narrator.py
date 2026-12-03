"""The DanBloxStory narrator, self-hosted and free: a Qwen3-TTS voice clone of the channel's ElevenLabs narrator.

Why: the ElevenLabs clone "Roblox" needs a paid plan with instant voice cloning (refused on pay-as-you-go,
2026-12-03). Qwen3-TTS (Alibaba Qwen team, Apache-2.0 code AND weights) clones a voice from a few seconds of clean
speech + its exact words and runs on this computer: no subscription, no per-character cost.

    python audio_tools/qwen_narrator.py check                       is everything there? (free, quick)
    python audio_tools/qwen_narrator.py setup                       install the separate environment + download the model
    python audio_tools/qwen_narrator.py build-voice                 (re)make the reference clips from the saved ElevenLabs
                                                               lines of Episodes 005/006 (clean, exact words)
    python audio_tools/qwen_narrator.py build-voice --style NAME --wav clean.wav --text "its exact words"
                                                               add / replace a style from any clean recording
    python audio_tools/qwen_narrator.py say "text" out.wav [--style S]
    python audio_tools/qwen_narrator.py narrate script.txt --out DIR [--mp3] [--style S] [--language English]
                                                               a whole script -> DIR/narration.wav (+ .mp3),
                                                               narration_timing.json, narration_report.json
    python audio_tools/qwen_narrator.py test --out DIR              the voice test (the user's Alex text, 3 takes)

How it works
- Code: third_party/Qwen3-TTS (the user's uploaded official source, qwen-tts 0.1.1), installed in its own Python
  3.12 environment .venv_qwen_tts (torch CPU build; the project's own Python is not touched). The model runs in
  audio_tools/qwen_narrator_worker.py inside that environment; this file only starts it, so it needs no torch.
- Model: models/Qwen3-TTS-12Hz-1.7B-Base (downloaded once, git-ignored). 0.6B-Base is also there (tested: no faster
  on this CPU, slightly less accurate).
- Voice: assets/voices/danbloxstory_narrator/voice.json (PRIVATE, git-ignored): reference clips cut from the
  channel's own ElevenLabs narration (Episodes 005/006: no music, exact script words) = the official "ICL" voice
  clone (ref_audio + ref_text). The computed voice prompt is cached next to it (prompt_<style>.pt).
  Styles = different reference clips of the SAME voice: the delivery follows the clip ("default" a
  dramatic "In this city..." hook, "story" / "calm" storytelling, "action" short urgent lines). The Base model takes no style instructions; choosing the reference IS the style.
- Every line is generated on its own (several per batch), then checked: speech recognition must hear every word,
  pace within limits, no long pause inside; a failed take is made again (another seed), the best take is kept and
  any line still off is reported. Lines are trimmed, faded (no clicks), levelled to the same loudness and cached
  (a line is never made twice). Narration only: never any music or effects in these files.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VENV = os.path.join(ROOT, ".venv_qwen_tts")
VENV_PY = os.path.join(VENV, "bin", "python")
WORKER = os.path.join(HERE, "qwen_narrator_worker.py")
SR = 48000
DEFAULT = {
    "provider": "qwen3tts", "voice_name": "DanBloxStory narrator (Qwen3-TTS clone of the ElevenLabs 'Roblox' voice)",
    "voice_dir": "assets/voices/danbloxstory_narrator", "style": "default",
    "model": "Qwen3-TTS-12Hz-1.7B-Base", "language": "English", "device": "auto", "batch": 8, "seed": 1,
    # the official generation settings of the Qwen3-TTS README (sampling on, temperature 0.9)
    "temperature": 0.9, "top_k": 50, "top_p": 1.0, "repetition_penalty": 1.05,
    "retakes": 2,                                   # extra tries for a line that fails the check
    # syllables per second (lines of 4+ words): the ElevenLabs narrator measured 4.1-6.4 (5th-95th percentile,
    # mean 5.2, max 6.7) over its 89 lines of Episodes 005/006; the limits sit just outside that range
    "pace": {"min_sps": 3.6, "max_sps": 6.9},
    "max_pause": 0.9,                               # longest silence allowed inside a line (s)
    "level_db": -20.0,                              # speech level of every line (dBFS RMS of the voiced part)
    "qc_model": "medium.en",                        # faster-whisper model for the word check
}
TORCH = "2.8.0"
MODELS = ["Qwen/Qwen3-TTS-12Hz-1.7B-Base", "Qwen/Qwen3-TTS-12Hz-0.6B-Base"]
TEST_TEXT = ("Hi, my name is Alex, and I live in a town where every step costs one dollar. At first, I thought it was "
             "a joke. But when I took my first step, my phone immediately showed one dollar.")
# the reference clips: consecutive ElevenLabs narration lines (clean, no music) with their exact words
# "default" won the 2026-12-03 voice test: the closest and steadiest match to the ElevenLabs narrator on 8 held-out
# lines with two independent speaker models (SpeechBrain ECAPA 0.881 / WavLM-SV 0.980; ElevenLabs vs itself 0.913)
EL_STYLES = {"default": ("ep005_oxygen", 0, 2), "story": ("ep006_pets", 4, 6), "calm": ("ep006_pets", 7, 10),
             "action": ("ep005_oxygen", 3, 8)}


# ----------------------------------------------------------------------------------------------- configuration
def config():
    sys.path.insert(0, ROOT)
    import settings
    st = settings.load()
    c = json.loads(json.dumps(DEFAULT))
    n = st.get("narrator") or {}
    if n.get("provider") != "qwen3tts":             # another narrator is active: Qwen keeps its own block
        n = st.get("narrator_qwen") or {}
    for k, v in n.items():
        if isinstance(v, dict) and isinstance(c.get(k), dict):
            c[k].update(v)
        else:
            c[k] = v
    return c


def _abs(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def voice_dir(cfg=None):
    return _abs((cfg or config())["voice_dir"])


def voice(cfg=None, style=None):
    """the reference clip of a style: dict(style, wav, text, sig, prompt_cache)."""
    cfg = cfg or config()
    vd = voice_dir(cfg)
    vj = os.path.join(vd, "voice.json")
    if not os.path.exists(vj):
        raise SystemExit("The narrator voice is not set up yet (no %s). Run: python audio_tools/qwen_narrator.py build-voice"
                         % os.path.relpath(vj, ROOT))
    v = json.load(open(vj, encoding="utf8"))
    style = style or cfg.get("style") or v.get("default_style", "default")
    if style not in v["styles"]:
        raise SystemExit("no narrator style '%s' (have: %s)" % (style, ", ".join(v["styles"])))
    s = v["styles"][style]
    wav = os.path.join(vd, s["wav"])
    if not os.path.exists(wav):
        raise SystemExit("the narrator's reference recording is missing: %s" % os.path.relpath(wav, ROOT))
    sig = hashlib.sha256(open(wav, "rb").read() + s["text"].encode() + cfg["model"].encode()).hexdigest()[:16]
    return dict(style=style, wav=wav, text=s["text"], sig=sig,
                prompt_cache=os.path.join(vd, "prompt_%s_%s.pt" % (style, cfg["model"].split("-")[-2])))


def line_key(text, cfg=None, style=None):
    """cache key of one narrator line: the words + everything that changes the sound."""
    cfg = cfg or config()
    v = voice(cfg, style)
    return hashlib.sha1(json.dumps([text, "qwen3tts", v["sig"], cfg["model"], cfg["language"], cfg["temperature"],
                                    cfg["top_k"], cfg["top_p"], cfg["repetition_penalty"], cfg["seed"],
                                    cfg["level_db"]]).encode()).hexdigest()[:16]


def _gen_kwargs(cfg):
    """the official Qwen3-TTS sampling settings (the worker adds max_new_tokens per batch: a line cannot run away)"""
    t = float(cfg["temperature"])
    return dict(do_sample=True, top_k=int(cfg["top_k"]), top_p=float(cfg["top_p"]), temperature=t,
                repetition_penalty=float(cfg["repetition_penalty"]), subtalker_dosample=True,
                subtalker_top_k=int(cfg["top_k"]), subtalker_top_p=float(cfg["top_p"]), subtalker_temperature=t)


# ------------------------------------------------------------------------------------------------ audio helpers
def _read(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def _write(path, a, bits=16, sr=SR):
    a = np.clip(a, -1.0, 1.0)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setframerate(sr)
        if bits == 24:
            w.setsampwidth(3)
            v = (a * 8388607).astype(np.int32)
            b = np.zeros((len(v), 3), np.uint8)
            b[:, 0], b[:, 1], b[:, 2] = v & 255, (v >> 8) & 255, (v >> 16) & 255
            w.writeframes(b.tobytes())
        else:
            w.setsampwidth(2)
            w.writeframes((a * 32767).astype(np.int16).tobytes())


def _voiced_rms_db(a):
    hop = int(0.02 * SR)
    fr = a[:len(a) // hop * hop].reshape(-1, hop)
    lv = np.sqrt((fr ** 2).mean(1) + 1e-12)
    loud = lv[lv > lv.max() * 0.1] if len(lv) else lv
    return float(20 * np.log10(np.sqrt((loud ** 2).mean()) + 1e-9)) if len(loud) else -99.0


def _speech_span(a):
    """first and last sample of the speech: 10 ms frames within 40 dB of the take's loudest frame; a short stray
    sound (< 50 ms) at either end, 120 ms or more away from the speech (a breath tick, a codec blip), is left out."""
    hop = int(0.01 * SR)
    n = len(a) // hop
    if n < 3:
        return 0, len(a)
    env = 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    on = env > env.max() - 40
    runs, i = [], 0
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            runs.append([i, j])
            i = j
        else:
            i += 1
    if not runs:
        return 0, len(a)
    while len(runs) > 1 and runs[0][1] - runs[0][0] < 5 and runs[1][0] - runs[0][1] >= 12:
        runs.pop(0)
    while len(runs) > 1 and runs[-1][1] - runs[-1][0] < 5 and runs[-1][0] - runs[-2][1] >= 12:
        runs.pop()
    return runs[0][0] * hop, min(len(a), runs[-1][1] * hop)


def finish(a, level_db):
    """trim the take to its speech (30 ms before, 80 ms after; stray end blips left out), fade in 8 ms / out 25 ms
    (no clicks), speech level -> level_db."""
    s0, s1 = _speech_span(a)
    a = a[max(0, s0 - int(0.03 * SR)): min(len(a), s1 + int(0.08 * SR))].copy()
    fi, fo = min(int(0.008 * SR), len(a) // 4), min(int(0.025 * SR), len(a) // 4)
    if fi and fo:
        a[:fi] *= np.linspace(0, 1, fi)
        a[-fo:] *= np.linspace(1, 0, fo) ** 2
    g = 10 ** ((level_db - _voiced_rms_db(a)) / 20)
    a = a * g
    pk = float(np.abs(a).max()) if len(a) else 0.0
    return a * (0.97 / pk) if pk > 0.97 else a


# ------------------------------------------------------------------------------------------------- word check
_ASR = {}
LANG = {"english": "en", "chinese": "zh", "japanese": "ja", "korean": "ko", "german": "de", "french": "fr",
        "russian": "ru", "portuguese": "pt", "spanish": "es", "italian": "it"}


def _asr(cfg):
    name = cfg.get("qc_model", "medium.en")
    if LANG.get(str(cfg["language"]).lower(), "en") != "en" and name.endswith(".en"):
        name = name[:-3]                                # English-only recogniser -> the multilingual one
    if name not in _ASR:
        from faster_whisper import WhisperModel
        _ASR[name] = WhisperModel(name, device="cpu", compute_type="int8")
    return _ASR[name]


def _words(s):
    sys.path.insert(0, HERE)
    import narrate as N
    s = s.lower().replace("’", "'").replace(",000", "000")
    s = re.sub(r"(\d):(\d\d)", lambda m: m.group(1) + " " + ("" if m.group(2) == "00" else m.group(2)), s)
    out = []
    for tok in re.split(r"[\s\-–—/]+", s):
        tok = re.sub(r"[^a-z0-9'$%]", "", tok)
        if tok:
            out += N.spoken(tok)
    out = [w.strip("'") for w in out if w.strip("'")]
    return [("dollar" if w == "dollars" and i and out[i - 1] == "one" else w) for i, w in enumerate(out)]   # "$1"


def _edits(r, h):
    d = np.zeros((len(r) + 1, len(h) + 1), int)
    d[:, 0], d[0, :] = range(len(r) + 1), range(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1]))
    return int(d[-1, -1])


def check_take(a, text, cfg):
    """speech recognition on one finished take: word errors, words per second, longest inside pause."""
    from scipy.signal import resample_poly
    x = resample_poly(a.astype(np.float64), 1, 3).astype(np.float32)        # 48 k -> 16 k
    segs, _ = _asr(cfg).transcribe(x, language=LANG.get(str(cfg["language"]).lower()),
                                   beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    segs = list(segs)
    hyp = " ".join(s.text.strip() for s in segs)
    ws = [w for s in segs for w in s.words]
    ref = _words(text)
    err = _edits(ref, _words(hyp))
    gaps = [ws[i + 1].start - ws[i].end for i in range(len(ws) - 1)]
    sys.path.insert(0, HERE)
    import narrate as N
    n = len(text.split())
    dur = max(0.3, len(a) / SR)
    wps, sps = n / dur, N.syllables(text.split()) / dur
    tol = len(ref) // 15                            # 1 word in 15 for the recogniser's own mistakes
    pace = cfg["pace"]
    ok_pace = n < 4 or pace["min_sps"] <= sps <= pace["max_sps"]
    ok = err <= tol and ok_pace and (max(gaps) if gaps else 0) <= cfg["max_pause"]
    return dict(ok=bool(ok), errors=err, tolerance=tol, words=len(ref), wps=round(wps, 2), sps=round(sps, 2),
                max_pause=round(max(gaps), 2) if gaps else 0.0, heard=hyp, seconds=round(len(a) / SR, 2))


def _score(q):
    """lower = better take: word errors first, then pace outside the limits, then long pauses."""
    return (q["errors"] - q["tolerance"] if q["errors"] > q["tolerance"] else 0, 0 if q["ok"] else 1,
            abs(q.get("sps", 5.2) - 5.2), q["max_pause"])


# ----------------------------------------------------------------------------------------------- the generator
def _run_worker(items, cfg, v, seed, log):
    """items: [(text, out_24k_wav)] -> made by the worker in one model load."""
    if not os.path.exists(VENV_PY):
        raise SystemExit("The Qwen3-TTS environment is not installed. Run: python audio_tools/qwen_narrator.py setup")
    with tempfile.TemporaryDirectory() as td:
        job = dict(model_dir=_abs(os.path.join("models", cfg["model"])), device=cfg["device"],
                   threads=os.cpu_count() or 4, language=cfg["language"], seed=seed, batch=cfg["batch"],
                   voice=dict(wav=v["wav"], text=v["text"], prompt_cache=v["prompt_cache"]), gen=_gen_kwargs(cfg),
                   items=[dict(text=t, out=o) for t, o in items])
        jp = os.path.join(td, "job.json")
        json.dump(job, open(jp, "w"))
        env = dict(os.environ, PYTHONWARNINGS="ignore", TOKENIZERS_PARALLELISM="false")
        p = subprocess.Popen([VENV_PY, "-P", WORKER, jp], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, env=env, cwd=ROOT)
        for line in p.stdout:
            if line.startswith("{"):
                ev = json.loads(line)
                if ev["event"] == "loaded":
                    log("  narrator model ready (%s, %s) in %.0f s" % (ev["device"], ev["dtype"], ev["seconds"]))
                elif ev["event"] == "batch":
                    log("  narrator: %d/%d lines (%.1f s of voice in %.0f s)" % (ev["done"], ev["total"],
                                                                               ev["audio"], ev["seconds"]))
        err = p.stderr.read()
        if p.wait() != 0:
            raise SystemExit("Qwen3-TTS failed:\n" + "\n".join(err.strip().splitlines()[-12:]))


def say_lines(jobs, cfg=None, style=None, log=print):
    """jobs: [(text, out_wav)] -> every missing line made, checked and kept (48 kHz mono 16-bit WAV + out.qwen.json).
    Returns {out_wav: qc}. Lines already made (wav + qwen.json) are kept as they are."""
    cfg = cfg or config()
    v = voice(cfg, style)
    for t, o in jobs:                                # a line checked by an older version: checked again (no remake)
        mj = o[:-4] + ".qwen.json"
        if os.path.exists(o) and os.path.exists(mj) and "sps" not in json.load(open(mj)):
            m = json.load(open(mj))
            m.update(check_take(_read(o), t, cfg))
            json.dump(m, open(mj, "w"), indent=1)
    todo = [(t, o) for t, o in jobs if not (os.path.exists(o) and os.path.exists(o[:-4] + ".qwen.json"))]
    best = {}
    tries = {}
    with tempfile.TemporaryDirectory() as td:
        for attempt in range(1 + int(cfg["retakes"])):
            if not todo:
                break
            t0 = time.time()
            log("narrator (Qwen3-TTS, style '%s'): %d line(s)%s" % (v["style"], len(todo),
                                                                    " - retake %d" % attempt if attempt else ""))
            items = [(t, os.path.join(td, "a%d_%d.wav" % (attempt, i))) for i, (t, o) in enumerate(todo)]
            _run_worker(items, cfg, v, int(cfg["seed"]) + 1000 * attempt, log)
            nxt = []
            for (text, out), (_, tmp) in zip(todo, items):
                a = finish(_read(tmp), float(cfg["level_db"]))
                q = check_take(a, text, cfg)
                tries[out] = tries.get(out, 0) + 1
                if out not in best or _score(q) < _score(best[out][1]):
                    best[out] = (a, q)
                if not best[out][1]["ok"]:
                    nxt.append((text, out))
            log("  checked in %.0f s: %d/%d lines pass" % (time.time() - t0, len(todo) - len(nxt), len(todo)))
            todo = nxt
    res = {}
    for text, out in jobs:
        if out in best:
            a, q = best[out]
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            _write(out, a)
            q = dict(q, text=text, tries=tries[out], style=v["style"], voice_sig=v["sig"], model=cfg["model"])
            json.dump(q, open(out[:-4] + ".qwen.json", "w"), indent=1)
            if not q["ok"]:
                log("  CHECK THIS LINE (best of %d takes: %d word error(s), %.1f syllables/s, pause %.2f s): %s"
                    % (q["tries"], q["errors"], q["sps"], q["max_pause"], text))
        res[out] = json.load(open(out[:-4] + ".qwen.json"))
    return res


def word_times(a, text):
    """[start, end] of every word (forced alignment on the known words, the same aligner as the Fish narrator)."""
    sys.path.insert(0, HERE)
    import fish_tts as FT
    return FT.word_times(a, text.split())


# --------------------------------------------------------------------------------------------- whole narration
def parse_script(text):
    """plain narration or a DanBloxStory script ("NARRATOR: ...", "ALEX (voiceover): ...", "---", "(pause 1.5)")
    -> [{"text"} | {"pause": s} | {"scene": True}], one item per sentence. Character lines (other speakers) are
    skipped: this file makes the narrator only."""
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            if out and not line and "scene" not in out[-1]:
                out.append({"scene": True})                      # a blank line = a new section
            continue
        if line.startswith("---"):
            out.append({"scene": True})
            continue
        m = re.match(r"^\(pause\s+([\d.]+)\)$", line, re.I)
        if m:
            out.append({"pause": float(m.group(1))})
            continue
        m = re.match(r"^\s*([A-Za-z][A-Za-z _'-]*?)\s*(?:\(([^)]*)\))?\s*(?:\[([^\]]*)\])?\s*:\s*(.+)$", line)
        if m:
            if m.group(1).strip().upper() != "NARRATOR" and "voiceover" not in (m.group(2) or "").lower():
                continue
            line = m.group(4)
        for s in re.findall(r"[^.!?]+(?:[.!?]+[\"'”]?|$)", line):
            if s.strip():
                out.append({"text": s.strip()})
    while out and "text" not in out[-1]:
        out.pop()
    return out


def narrate(script_text, out_dir, mp3=False, style=None, language=None, log=print, gap=0.30, gap_scene=0.75):
    """a whole script -> out_dir/narration.wav (48 kHz 24-bit mono, the narrator only), optional narration.mp3,
    narration_timing.json (every sentence and word) and narration_report.json (the check of every line)."""
    cfg = config()
    if language:
        cfg["language"] = language
    items = parse_script(script_text)
    lines_dir = os.path.join(out_dir, "lines")
    os.makedirs(lines_dir, exist_ok=True)
    jobs = []
    for it in items:
        if "text" in it:
            it["wav"] = os.path.join(lines_dir, line_key(it["text"], cfg, style) + ".wav")
            jobs.append((it["text"], it["wav"]))
    t0 = time.time()
    qc = say_lines(list(dict.fromkeys(jobs)), cfg, style, log)
    pieces, sents, words, times, t, pend = [], [], [], [], 0.0, 0.0
    for it in items:
        if "pause" in it:
            pend += it["pause"]
            continue
        if it.get("scene"):
            pend += gap_scene - gap
            continue
        a = _read(it["wav"])
        if pieces:
            g = np.zeros(int(round((gap + pend) * SR)), np.float32)
            pieces.append(g)
            t += len(g) / SR
        pend = 0.0
        lt, found = word_times(a, it["text"])
        w0 = len(words)
        words += it["text"].split()
        times += [[round(t + x0, 3), round(t + x1, 3)] for x0, x1 in lt]
        q = qc[it["wav"]]
        sents.append(dict(text=it["text"], t0=round(t, 3), t1=round(t + len(a) / SR, 3), w0=w0, w1=len(words) - 1,
                          check="ok" if q["ok"] else "CHECK", heard=q["heard"], tries=q["tries"]))
        pieces.append(a)
        t += len(a) / SR
    pieces.append(np.zeros(int(0.35 * SR), np.float32))
    vo = np.concatenate(pieces)
    pk = float(np.abs(vo).max()) or 1.0
    vo = vo * (0.89 / pk)                                           # -1 dBFS peak, the same as the pipeline's vo.wav
    os.makedirs(out_dir, exist_ok=True)
    wav = os.path.join(out_dir, "narration.wav")
    _write(wav, vo, bits=24)
    if mp3:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libmp3lame", "-b:a", "192k",
                        os.path.join(out_dir, "narration.mp3")], check=True)
    v = voice(cfg, style)
    json.dump(dict(words=words, times=times, duration=round(len(vo) / SR, 3), sentences=sents),
              open(os.path.join(out_dir, "narration_timing.json"), "w"), indent=1)
    rep = dict(voice=cfg["voice_name"], style=v["style"], model=cfg["model"], language=cfg["language"],
               sentences=len(sents), words=len(words), seconds=round(len(vo) / SR, 2),
               lines_to_check=[s["text"] for s in sents if s["check"] != "ok"], made_in_seconds=round(time.time() - t0),
               lufs=_lufs(wav), files=sorted(os.listdir(out_dir)))
    json.dump(rep, open(os.path.join(out_dir, "narration_report.json"), "w"), indent=1)
    log("narration: %d sentences, %d words, %.1f s -> %s%s" % (len(sents), len(words), len(vo) / SR,
        os.path.relpath(wav, ROOT), "" if not rep["lines_to_check"] else
        "  (%d line(s) to listen to: see narration_report.json)" % len(rep["lines_to_check"])))
    return rep


def _lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null",
                        "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    return float(m[-1]) if m else None


# ------------------------------------------------------------------------------------------- voice + install
def build_voice(style=None, wav=None, text=None, log=print):
    """the reference clips. Without --wav: cut from the saved ElevenLabs narration of Episodes 005/006 (each style =
    consecutive lines joined with 0.32 s of silence; the words are the lines' exact script text)."""
    cfg = config()
    vd = voice_dir(cfg)
    os.makedirs(vd, exist_ok=True)
    vj = os.path.join(vd, "voice.json")
    v = json.load(open(vj, encoding="utf8")) if os.path.exists(vj) else dict(
        name="DanBloxStory narrator", language="English", default_style="default", styles={},
        note="PRIVATE (git-ignored). Reference clips of the channel's ElevenLabs narrator 'Roblox' (voice_id "
             "YI8fMPPBcN5KuatqXMzv): its own narration of Episodes 005/006, clean (no music), with the exact words.",
        original_sample=dict(file="original_sample.mp3", note="the clone's source recording (62 s, the user's "
                             "upload): it has background music under the voice, so it is kept but NOT used"))
    if wav:
        if not text:
            raise SystemExit("--text: the exact words of the recording are needed")
        a = _read(wav)
        name = "ref_%s.wav" % style
        _write(os.path.join(vd, name), a)
        v["styles"][style] = dict(wav=name, text=text.strip(), seconds=round(len(a) / SR, 2), source=os.path.basename(wav))
    else:
        sys.path.insert(0, HERE)
        import elevenlabs_tts as ET
        nar = ET.config()
        for st, (ep, i0, i1) in EL_STYLES.items():
            if style and st != style:
                continue
            tm = json.load(open(os.path.join(ROOT, "bounce", "clips", ep, "timings.json")))
            parts, texts, used = [], [], []
            for i, ln in enumerate(tm["lines"]):
                if not (i0 <= i <= i1 and ln.get("voice", "").startswith("elevenlabs")):
                    continue
                key = hashlib.sha1(json.dumps([ln["text"], "elevenlabs", nar["voice_id"], nar.get("model"),
                                   nar.get("speed"), nar.get("stability"), nar.get("similarity_boost"),
                                   nar.get("style"), nar.get("use_speaker_boost")]).encode()).hexdigest()[:16]
                p = os.path.join(ROOT, "bounce", "clips", ep, "audio", "lines", key + ".wav")
                if not os.path.exists(p):
                    raise SystemExit("missing ElevenLabs line %s #%d (%s): the reference cannot be rebuilt here; "
                                     "send a clean recording of the narrator instead" % (ep, i, p))
                a = _read(p)
                nz = np.nonzero(np.abs(a) > 0.01)[0]
                a = a[max(0, nz[0] - int(0.03 * SR)): nz[-1] + int(0.08 * SR)]
                if parts:
                    parts.append(np.zeros(int(0.32 * SR), np.float32))
                parts.append(a)
                texts.append(ln["text"])
                used.append(i)
            y = np.concatenate(parts)
            _write(os.path.join(vd, "ref_%s.wav" % st), y)
            v["styles"][st] = dict(wav="ref_%s.wav" % st, text=" ".join(texts), seconds=round(len(y) / SR, 2),
                                   source="ElevenLabs narration %s lines %s" % (ep, used))
            log("voice style '%s': %.1f s from %s lines %d-%d" % (st, len(y) / SR, ep, i0, i1))
    json.dump(v, open(vj, "w", encoding="utf8"), indent=1)
    for p in os.listdir(vd):                             # a changed reference: its cached voice prompt is redone
        if p.startswith("prompt_"):
            os.remove(os.path.join(vd, p))
    return v


def check(log=print):
    """free check of everything the narrator needs (nothing is generated)."""
    cfg = config()
    ok = True
    def row(good, what, fix=""):
        nonlocal ok
        ok = ok and good
        log("[%s] %s%s" % ("OK " if good else "!! ", what, "" if good else "   -> " + fix))
    row(os.path.exists(VENV_PY), "separate Qwen3-TTS environment (%s)" % os.path.relpath(VENV, ROOT),
        "python audio_tools/qwen_narrator.py setup")
    if os.path.exists(VENV_PY):
        r = subprocess.run([VENV_PY, "-P", "-W", "ignore", "-c", "import torch, qwen_tts, transformers; print(torch."
                            "__version__, transformers.__version__, torch.cuda.is_available())"],
                           capture_output=True, text=True, cwd=ROOT)
        row(r.returncode == 0, "packages: torch / transformers / GPU: %s" % (r.stdout.strip().splitlines() or [""])[-1],
            "python audio_tools/qwen_narrator.py setup")
    md = _abs(os.path.join("models", cfg["model"]))
    row(os.path.exists(os.path.join(md, "model.safetensors")) and
        os.path.exists(os.path.join(md, "speech_tokenizer", "model.safetensors")), "model %s" % cfg["model"],
        "python audio_tools/qwen_narrator.py setup")
    try:
        v = voice(cfg)
        row(True, "voice: style '%s', reference %.1f s: \"%s...\"" % (
            v["style"], os.path.getsize(v["wav"]) / 2 / SR, v["text"][:60]))
    except SystemExit as e:
        row(False, "voice: %s" % e, "python audio_tools/qwen_narrator.py build-voice")
    try:
        import faster_whisper  # noqa: F401
        row(True, "word check (faster-whisper %s)" % cfg["qc_model"])
    except ImportError:
        row(False, "word check (faster-whisper)", "pip install faster-whisper")
    return ok


def setup(log=print):
    """install: the separate environment (Python 3.12), torch (CPU build, or CUDA when an NVIDIA GPU is present),
    the uploaded Qwen3-TTS source, then the models (once; kept in models/)."""
    py = shutil.which("python3.12") or "/usr/bin/python3.12"
    if not os.path.exists(VENV_PY):
        subprocess.run([py, "-m", "venv", VENV], check=True)
        subprocess.run([VENV_PY, "-m", "pip", "install", "-q", "--upgrade", "pip"], check=True)
    gpu = shutil.which("nvidia-smi") and subprocess.run(["nvidia-smi"], capture_output=True).returncode == 0
    idx = "https://download.pytorch.org/whl/" + ("cu128" if gpu else "cpu")
    subprocess.run([VENV_PY, "-m", "pip", "install", "-q", "--index-url", idx, "torch==" + TORCH,
                    "torchaudio==" + TORCH], check=True)
    subprocess.run([VENV_PY, "-m", "pip", "install", "-q", os.path.join(ROOT, "third_party", "Qwen3-TTS")], check=True)
    for repo in MODELS:
        dst = _abs(os.path.join("models", repo.split("/")[1]))
        if os.path.exists(os.path.join(dst, "model.safetensors")):
            continue
        log("downloading %s (once) ..." % repo)
        subprocess.run([VENV_PY, "-P", "-c", "import sys; from huggingface_hub import snapshot_download; "
                        "snapshot_download(sys.argv[1], local_dir=sys.argv[2], max_workers=4)", repo, dst],
                       check=True, env=dict(os.environ, HF_HUB_DISABLE_XET="1"))
    return check(log)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(prog="qwen_narrator.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("setup")
    b = sub.add_parser("build-voice")
    b.add_argument("--style")
    b.add_argument("--wav")
    b.add_argument("--text")
    s = sub.add_parser("say")
    s.add_argument("text")
    s.add_argument("out")
    s.add_argument("--style")
    n = sub.add_parser("narrate")
    n.add_argument("script")
    n.add_argument("--out", required=True)
    n.add_argument("--mp3", action="store_true")
    n.add_argument("--style")
    n.add_argument("--language")
    t = sub.add_parser("test")
    t.add_argument("--out", required=True)
    t.add_argument("--takes", type=int, default=3)
    t.add_argument("--style")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return 0 if check() else 1
    if a.cmd == "setup":
        return 0 if setup() else 1
    if a.cmd == "build-voice":
        build_voice(a.style, a.wav, a.text)
        return 0
    if a.cmd == "say":
        cfg = config()
        tmp = os.path.join(tempfile.mkdtemp(), "line.wav")
        q = say_lines([(a.text, tmp)], cfg, a.style)[tmp]
        shutil.copy(tmp, a.out)
        print(json.dumps({k: q[k] for k in ("ok", "errors", "sps", "seconds", "heard")}))
        return 0
    if a.cmd == "narrate":
        src = sys.stdin.read() if a.script == "-" else open(a.script, encoding="utf8").read()
        narrate(src, a.out, mp3=a.mp3, style=a.style, language=a.language)
        return 0
    if a.cmd == "test":
        cfg = config()
        os.makedirs(a.out, exist_ok=True)
        for k in range(a.takes):                          # each take: its own seed, the same voice
            cfg_k = dict(cfg, seed=int(cfg["seed"]) + 7 * k)
            d = os.path.join(a.out, "take_%d" % (k + 1))
            os.makedirs(d, exist_ok=True)
            wav = os.path.join(d, "line.wav")
            q = say_lines([(TEST_TEXT, wav)], cfg_k, a.style)[wav]
            print("take %d: %.2f s, %d word error(s), %.1f syllables/s, heard: %s" % (k + 1, q["seconds"],
                                                                                        q["errors"], q["sps"], q["heard"]))
        return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
