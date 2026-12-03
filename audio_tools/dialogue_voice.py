"""Voices for a DIALOGUE script: every character speaks with their own voice, word timings straight from the TTS.

    python audio_tools/dialogue_voice.py <clip_dir>        (make_video.py voice calls this for dialogue scripts)

script.txt, one line per spoken line:
    JAX (voiceover): Everyone in my town can see exactly how long they have left.
    MOM [warm]: Eat something, Jax. You're late again.
    OLD MAN [whisper]: Clocks don't run backwards, boy.
    (pause 1.5)                      a silence that the picture fills (a reaction, a look, an effect)
    ---                              a scene change: a slightly longer breath
Speaker names become roles in lower case ("OLD MAN" -> "old_man"); "(voiceover)" just marks narration by that
character. The [emotion] changes the delivery: warm, happy, excited, sad, weak, scared, whisper, angry, shout,
serious, cold.

voice.json (in the clip folder):
    {"voices": {"jax": {"voice": "en-US-BrianNeural", "pitch": "+12Hz", "rate": "+4%"}, "mom": {...}},
     "rate": "+0%", "gap": 0.30, "gap_change": 0.42, "gap_scene": 0.75}
Every role needs a voice; the narrator role defaults to en-US-AndrewNeural.

Writes audio/vo.wav (48 kHz mono, peak-normalised), timings.json
    {"words": [...], "times": [[t0, t1], ...], "duration": s,
     "lines": [{"speaker", "emotion", "text", "t0", "t1", "w0", "w1"}]}   (w0..w1: word index range)
and caches each line in audio/lines/ (so changing one line re-makes only that line).
Duration comes from the real audio: nothing is stretched or padded.
"""
import asyncio
import hashlib
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

SR = 48000
EMOTION = {   # rate %, pitch Hz, volume %
    "warm": (-3, 0, 0), "happy": (4, 4, 0), "excited": (8, 6, 8), "sad": (-10, -6, -8), "weak": (-16, -5, -22),
    "scared": (7, 6, 0), "whisper": (-8, -2, -30), "angry": (5, -2, 12), "shout": (6, 4, 18),
    "serious": (-5, -3, 0), "cold": (-4, -6, -5), "crying": (-12, 4, -12), "relieved": (-6, 2, 0),
}
LINE_RE = re.compile(r"^\s*([A-Za-z][A-Za-z _'-]*?)\s*(?:\(([^)]*)\))?\s*(?:\[([^\]]*)\])?\s*:\s*(.+?)\s*$")


def parse(text):
    """script.txt -> [{"speaker", "note", "emotion", "text"} | {"pause": s} | {"scene": True}]"""
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("---"):
            out.append({"scene": True})
            continue
        m = re.match(r"^\(pause\s+([\d.]+)\)$", line, re.I)
        if m:
            out.append({"pause": float(m.group(1))})
            continue
        m = LINE_RE.match(line)
        if not m:
            raise ValueError("not a dialogue line (want 'NAME: words'): %r" % raw)
        out.append(dict(speaker=re.sub(r"\s+", "_", m.group(1).strip().lower()), note=(m.group(2) or "").strip(),
                        emotion=(m.group(3) or "").strip().lower(), text=m.group(4).strip()))
    return out


def is_dialogue(text):
    lines = [l for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    return bool(lines) and sum(1 for l in lines if LINE_RE.match(l) or l.strip().startswith(("---", "(pause"))) \
        >= 0.8 * len(lines)


def _num(v, unit):
    m = re.match(r"^\s*([+-]?\d+(?:\.\d+)?)\s*" + unit + r"\s*$", str(v or "0" + unit))
    return float(m.group(1)) if m else 0.0


def _prosody(base, emotion, global_rate):
    er, ep, ev = EMOTION.get(emotion, (0, 0, 0))
    rate = _num(base.get("rate"), "%") + _num(global_rate, "%") + er
    pitch = _num(base.get("pitch"), "Hz") + ep
    vol = _num(base.get("volume"), "%") + ev
    return "%+d%%" % round(rate), "%+dHz" % round(pitch), "%+d%%" % round(vol)


def _edge_setup():
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    if ca and os.path.isfile(ca):
        import ssl
        import edge_tts.communicate
        edge_tts.communicate.SSL_CTX = ssl.create_default_context(cafile=ca)
    return proxy


async def _tts(text, voice, rate, pitch, volume, mp3, proxy):
    import edge_tts
    com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume, proxy=proxy,
                               boundary="WordBoundary")
    marks = []
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                marks.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
    return marks


def _decode(mp3):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def _align(words, marks, n_audio):
    """Script words -> (t0, t1) from the TTS word marks (in order; tolerant of split/merged tokens)."""
    times, j = [], 0
    for w in words:
        nw = _norm(w)
        k = j
        while k < len(marks) and _norm(marks[k][2]) != nw and k < j + 3:
            k += 1
        if k < len(marks) and _norm(marks[k][2]) == nw:
            j = k
        if j < len(marks):
            times.append([marks[j][0], marks[j][1]])
            j += 1
        else:
            last = times[-1][1] if times else 0.0
            times.append([last, min(n_audio / SR, last + 0.25)])
    for i in range(1, len(times)):                       # monotonic, no overlaps
        times[i][0] = max(times[i][0], times[i - 1][0] + 0.01)
        times[i][1] = max(times[i][1], times[i][0] + 0.05)
    return times


def make(clip):
    cfg = json.load(open(os.path.join(clip, "voice.json"), encoding="utf8"))
    items = parse(open(os.path.join(clip, "script.txt"), encoding="utf8").read())
    voices = dict(cfg.get("voices") or {})
    voices.setdefault("narrator", {"voice": "en-US-AndrewNeural"})
    # the narrator (settings.json "narrator": the user's cloned ElevenLabs voice "Roblox" since 2026-12-01; Fish Audio
    # "roblox rant" before): the character who has the "(voiceover)" lines (all of their lines, so they sound the
    # same on and off screen) and any NARRATOR role
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import fish_tts as FT
    import elevenlabs_tts as ET
    import qwen_narrator as QT
    import settings as _ST
    prov = os.environ.get("TSE_NARRATOR") or (_ST.load().get("narrator") or {}).get("provider")   # env: one run only
    nar = ET.config() if prov == "elevenlabs" else QT.config() if prov == "qwen3tts" else FT.config()
    fish_on = prov in ("fish", "elevenlabs", "qwen3tts")   # a narrator voice is set (Fish, ElevenLabs or Qwen3-TTS)
    narr_roles = set(cfg.get("narrator_roles") or
                     {it["speaker"] for it in items if "speaker" in it and "voiceover" in (it.get("note") or "")})
    narr_roles.add("narrator")
    if not fish_on:
        narr_roles = set()
    missing = sorted({it["speaker"] for it in items if "speaker" in it} - set(voices) - narr_roles)
    if missing:
        raise SystemExit("voice.json has no voice for: %s" % ", ".join(missing))
    adir = os.path.join(clip, "audio")
    ldir = os.path.join(adir, "lines")
    os.makedirs(ldir, exist_ok=True)
    proxy = _edge_setup()
    if prov == "qwen3tts":     # the self-hosted narrator: every missing line made in one batch, checked, cached
        QT.say_lines(list(dict.fromkeys(
            (it["text"], os.path.join(ldir, QT.line_key(it["text"], nar) + ".wav"))
            for it in items if it.get("speaker") in narr_roles)), nar)
    gap, gap_change, gap_scene = cfg.get("gap", 0.30), cfg.get("gap_change", 0.42), cfg.get("gap_scene", 0.75)
    pieces, words, times, lines, fish_lines, line_idx = [], [], [], [], [], []
    t, prev, pend = 0.0, None, 0.0
    for it in items:
        if "pause" in it:
            pend += it["pause"]
            continue
        if it.get("scene"):
            pend += gap_scene - gap
            continue
        lw = it["text"].split()
        if it["speaker"] in narr_roles and prov == "elevenlabs":   # the cloned narrator: exact word times
            key = hashlib.sha1(json.dumps([it["text"], "elevenlabs", nar["voice_id"], nar.get("model"),
                                           nar.get("speed"), nar.get("stability"), nar.get("similarity_boost"),
                                           nar.get("style"), nar.get("use_speaker_boost")]).encode()).hexdigest()[:16]
            wav, mj = os.path.join(ldir, key + ".wav"), os.path.join(ldir, key + ".el.json")
            if not (os.path.exists(wav) and os.path.exists(mj)):  # cached: a line is never paid for twice
                info = ET.say(it["text"], wav)
                raw = _decode(wav)
                nz = np.nonzero(np.abs(raw) > 0.01)[0]                # the same front trim as _trim
                lead = (max(0, int(nz[0]) - int(0.03 * SR)) if len(nz) else 0) / SR
                lt, found = ET.word_times(info["alignment"], lw, lead)
                json.dump(dict(times=lt, found=found, words=len(lw), chars=len(it["text"])), open(mj, "w"))
            audio = _trim(_decode(wav))
            lt = json.load(open(mj))["times"]
            fish_lines.append(json.load(open(mj)))
        elif it["speaker"] in narr_roles and prov == "qwen3tts":   # self-hosted clone: word times by alignment
            wav = os.path.join(ldir, QT.line_key(it["text"], nar) + ".wav")
            mj = wav[:-4] + ".qwen.json"
            audio = _trim(_decode(wav))
            meta = json.load(open(mj))
            if "times" not in meta:
                lt, found = QT.word_times(audio, it["text"])
                meta.update(times=lt, found=found, words=len(lw), chars=len(it["text"]))
                json.dump(meta, open(mj, "w"), indent=1)
            lt = meta["times"]
            fish_lines.append(meta)
        elif it["speaker"] in narr_roles:              # Fish Audio narrator: its own style, word times by alignment
            key = hashlib.sha1(json.dumps([it["text"], "fish", nar["reference_id"], nar.get("model"),
                                           nar.get("speed"), nar.get("pace")]).encode()).hexdigest()[:16]
            wav, mj = os.path.join(ldir, key + ".wav"), os.path.join(ldir, key + ".fish.json")
            if not (os.path.exists(wav) and os.path.exists(mj)):
                info = FT.say_paced(it["text"], wav)               # even pace: fast takes are made again slower
                audio = _trim(_decode(wav))
                lt, found = FT.word_times(audio, lw)
                json.dump(dict(times=lt, found=found, words=len(lw), speed=info["speed"], pace=info["pace"],
                               tries=info["tries"]), open(mj, "w"))
            audio = _trim(_decode(wav))
            lt = json.load(open(mj))["times"]
            fish_lines.append(json.load(open(mj)))
        else:
            v = voices[it["speaker"]]
            audio, lt = _edge_line(it, v, cfg, ldir, proxy)
        if pieces or pend:
            g = (gap if prev == it["speaker"] else gap_change) + pend
            pieces.append(np.zeros(int(round(g * SR)), np.float32))
            t += len(pieces[-1]) / SR
        pend = 0.0
        w0 = len(words)
        words += lw
        times += [[round(t + max(0.0, a), 3), round(t + max(0.0, b), 3)] for a, b in lt]
        lines.append(dict(speaker=it["speaker"], emotion=it["emotion"], note=it["note"], text=it["text"],
                          t0=round(t, 3), t1=round(t + len(audio) / SR, 3), w0=w0, w1=len(words) - 1,
                          voice="%s:%s" % (prov, nar.get("voice_name", "")) if it["speaker"] in narr_roles
                          else "edge"))
        line_idx.append((len(pieces), it))
        pieces.append(audio)
        t += len(audio) / SR
        prev = it["speaker"]
    _level_characters(pieces, line_idx, narr_roles, voices)
    tail = np.zeros(int(0.35 * SR), np.float32)
    vo = np.concatenate(pieces + [tail]) if pieces else tail
    peak = float(np.abs(vo).max()) or 1.0
    vo = vo / peak * 0.89
    with wave.open(os.path.join(adir, "vo.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((vo * 32767).astype(np.int16).tobytes())
    dur = round(len(vo) / SR, 3)
    json.dump(dict(words=words, times=times, duration=dur, lines=lines),
              open(os.path.join(clip, "timings.json"), "w"), indent=1)
    fw = sum(x["words"] for x in fish_lines)
    print("dialogue voice: %d lines, %d words, %.1f s -> %s%s" % (
        len(lines), len(words), dur, os.path.join(adir, "vo.wav"),
        "  (narrator: %s '%s', %d lines, %d/%d words timed)" % (
            {"elevenlabs": "ElevenLabs", "qwen3tts": "Qwen3-TTS"}.get(prov, "Fish Audio"), nar.get("voice_name"),
            len(fish_lines),
            sum(x["found"] for x in fish_lines), fw) if fish_lines else ""))
    return dur


def _trim(audio):
    nz = np.nonzero(np.abs(audio) > 0.01)[0]                         # trim the TTS's own lead/tail silence
    a0 = max(0, int(nz[0]) - int(0.03 * SR)) if len(nz) else 0
    a1 = min(len(audio), int(nz[-1]) + int(0.08 * SR)) if len(nz) else len(audio)
    return audio[a0:a1]


VOICE_FX = {   # voice.json "fx": a character's voice effect; pitch only (rubberband), so every word keeps its time
    # "monster" (Episode 005's creature): two octave-ish layers, darker, with a huge underground echo
    "monster": "[0:a]asplit=2[a][b];[a]rubberband=pitch=0.62:formant=shifted[x];"
               "[b]rubberband=pitch=0.44:formant=shifted,volume=0.55[y];"
               "[x][y]amix=inputs=2:normalize=0,lowpass=f=4200,bass=g=5:f=90,"
               "aecho=0.8:0.55:70|160|320:0.35|0.25|0.15,apad=pad_dur=1.2",
}


def voice_fx(audio, kind):
    """a voice effect (VOICE_FX) on one line: same speed and word times, changed pitch / colour / space."""
    if kind not in VOICE_FX:
        raise SystemExit("unknown voice fx %r (known: %s)" % (kind, ", ".join(VOICE_FX)))
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-filter_complex", VOICE_FX[kind], "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=audio.astype(np.float32).tobytes(), capture_output=True, check=True)
    y = np.frombuffer(r.stdout, np.float32).copy()
    pk = np.abs(y).max() if len(y) else 0
    return y * (0.9 / pk) if pk > 0.9 else y


def _speech_db(x):
    """loudness of the speech in a line (the samples above 2 % of its peak), dB."""
    if not len(x):
        return -99.0
    m = np.abs(x) > 0.02 * (float(np.abs(x).max()) or 1.0)
    return float(10 * np.log10(np.mean(x[m] ** 2) + 1e-12))


def _level_characters(pieces, line_idx, narr_roles, voices):
    """the characters' lines as loud as the narrator's speech (Microsoft voices come out several dB quieter), keeping
    each emotion's own volume (whisper stays quiet) and a voice's "gain_db" from voice.json."""
    narr = [_speech_db(pieces[i]) for i, it in line_idx if it["speaker"] in narr_roles]
    if not narr:
        return
    ref = float(np.median(narr))
    for i, it in line_idx:
        if it["speaker"] in narr_roles:
            continue
        vol = EMOTION.get(it["emotion"], (0, 0, 0))[2]
        tgt = ref + 20 * np.log10(max(0.2, 1 + vol / 100.0)) + float((voices.get(it["speaker"]) or {}).get("gain_db", 0))
        g = max(-6.0, min(12.0, tgt - _speech_db(pieces[i])))
        pieces[i] = (pieces[i] * 10 ** (g / 20)).astype(np.float32)


def _edge_line(it, v, cfg, ldir, proxy):
    """one line in a Microsoft voice: (audio, word times) from the TTS's own word marks (cached)."""
    rate, pitch, vol = _prosody(v, it["emotion"], cfg.get("rate"))
    key = hashlib.sha1(json.dumps([it["text"], v["voice"], rate, pitch, vol]).encode()).hexdigest()[:16]
    mp3, mj = os.path.join(ldir, key + ".mp3"), os.path.join(ldir, key + ".json")
    if not (os.path.exists(mp3) and os.path.getsize(mp3) > 1500 and os.path.exists(mj)):
        for attempt in range(4):
            try:
                marks = asyncio.run(_tts(it["text"], v["voice"], rate, pitch, vol, mp3, proxy))
                if os.path.getsize(mp3) > 1500:
                    break
            except Exception as e:                                    # noqa: BLE001 - network hiccups
                if attempt == 3:
                    raise SystemExit("voice failed for %r: %s" % (it["text"], e))
        json.dump(marks, open(mj, "w"))
    marks = json.load(open(mj))
    audio = _decode(mp3)
    if v.get("fx"):
        audio = voice_fx(audio, v["fx"])
    nz = np.nonzero(np.abs(audio) > 0.01)[0]                         # trim the TTS's own lead/tail silence
    a0 = max(0, int(nz[0]) - int(0.03 * SR)) if len(nz) else 0
    audio = _trim(audio)
    off = a0 / SR
    lw = it["text"].split()
    return audio, _align(lw, [(m0 - off, m1 - off, tx) for m0, m1, tx in marks], len(audio))


if __name__ == "__main__":
    make(os.path.abspath(sys.argv[1]))
