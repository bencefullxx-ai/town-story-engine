"""Voice export and voice replacement for a finished episode (no re-render).

    python make_video.py voices <name> export                 separate tracks + per-character voices + timing data
    python make_video.py voices <name> replace <file|folder>  put changed voices back, remix, swap the audio track
    python make_video.py voices <name> selftest               proves the replacement on fake changed voices

EXPORT -> bounce/clips/<name>/voice_export/ (and voice_export_<name>.zip):
    stems/voices_only.wav, music_only.wav, sound_effects_only.wav, ambience_only.wav (+ story_music_only.wav)
        full length, 48 kHz 24-bit PCM, the original timeline (every silent gap kept), each at its level in the mix:
        the four summed = the pre-master mix (the master then compresses and normalises loudness)
    voices/<role>.wav            full-length track per character (and <role>_voiceover.wav for narration lines)
    lines/<ID>_<role>.wav        each spoken line alone, 0.15 s of room before and after (for line-by-line changers)
    voice_timing.json            every line: id, role, text, start/end (s and video frames), words with times,
                                 caption windows, mouth-open (lip-sync) windows, scene, duration, file names
    README.txt                   what to change and how to send it back
The stems are rebuilt from the scene data (deterministic, no pictures) and checked against the delivered MP4.

REPLACE (the changed WAVs in <folder>; any sample rate, mono or stereo, any mix of the three file kinds):
    1. identify each file: by name (voices_only, a role, a line id D07...) else by its speech pattern against every
       original track / line clip
    2. the changer's latency and speed drift over the whole file (speech-envelope correlation over a speed grid)
    3. every line: envelope fit near the expected place, then FORCED ALIGNMENT of the line's known words
       (pocketsphinx, the aligner that timed the original) on the original and on the new voice
         same performance (a voice changer, envelope match >= 0.97): one even stretch at the file's speed, offset =
           median over the word anchors (aligner slips beyond 60 ms of the envelope fit are ignored)
         new take (own rhythm): piecewise warp so every word starts where the original word started
    4. pitch-preserving time-stretch (ffmpeg atempo), level-matched to the original line
    5. a new voice track from silence: each line only in its own stretch of the timeline (never into the next), the
       replaced lines new, lines not sent original -> no old voice left under a new one; + the ORIGINAL music,
       effects and ambience -> the same master chain as mix.py
    6. the new audio muxed into the existing video, picture stream copied (no re-encode, no render)
    7. checks: duration, picture untouched (stream hash), loudness, true peak, clipping, delivery QC (qc.py), and per
       line where the new words really landed (aligner + envelope); a line > 1 frame off is listed with its frames
       as a section that would need lip-sync / caption work, before any re-render
    -> bounce/clips/<name>/out_new_voices.mp4 and voice_replace/ (new voice track, mix, report, QC). out.mp4 is
       never touched.
"""
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import wave
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR = 48000
MASTER_AF = "acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1:LRA=5"   # = mix.py
MOUTH_PERIOD, MOUTH_OPEN = 0.21, 0.125                                                             # = core/anim.py
PAD = 0.15                                                       # room around each exported line clip


# ------------------------------------------------------------------ audio io
def read(path, sr=SR):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def write24(path, x, sr=SR):
    a = (np.clip(x, -1, 1 - 2 ** -23) * 8388608).astype(np.int32)
    b = np.zeros((len(a), 3), np.uint8)
    b[:, 0], b[:, 1], b[:, 2] = a & 255, (a >> 8) & 255, (a >> 16) & 255
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(3)
        w.setframerate(sr)
        w.writeframes(b.tobytes())


def db(x):
    return 20 * math.log10(max(1e-9, float(np.sqrt(np.mean(np.square(x)))) if len(x) else 1e-9))


def _video_info(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,r_frame_rate:format=duration",
                        "-of", "json", video], capture_output=True, text=True, check=True)
    info = json.loads(r.stdout)
    v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    return num / den, float(info["format"]["duration"])


# ------------------------------------------------------------------ export
def _clip(name):
    return os.path.join(ROOT, "bounce", "clips", name)


def _video_of(clip):
    for f in ("out.mp4",):
        if os.path.exists(os.path.join(clip, f)):
            return os.path.join(clip, f)
    raise SystemExit("no finished video (out.mp4) in %s" % clip)


def _role_file(ln):
    return ln["speaker"] + ("_voiceover" if "voiceover" in (ln.get("note") or "") else "")


def _role_of(d):
    """voice_timing.json line -> its voice's name (narration by a character = <role>_voiceover)."""
    return d["role"] + ("_voiceover" if "voiceover" in d.get("kind", "") else "")


def _clip_span(d, N):
    return max(0, int((d["start"] - PAD) * SR)), min(N, int((d["end"] + PAD) * SR))


def _split(vo, dialogues):
    """per-voice full-length tracks and per-line clips cut from the voice track (in memory)."""
    N = len(vo)
    tracks, clips = {}, {}
    for d in dialogues:
        role = _role_of(d)
        tracks.setdefault(role, np.zeros(N, np.float32))
        i0, i1 = max(0, int((d["start"] - 0.02) * SR)), min(N, int((d["end"] + 0.05) * SR))
        tracks[role][i0:i1] = vo[i0:i1]
        c0, c1 = _clip_span(d, N)
        clips[d["id"]] = vo[c0:c1]
    return tracks, clips


def export(name, split=False):
    """voices_only.wav (the one file to send through a voice changer) + the hidden parts of the mix and the timing
    data needed to put changed voices back. split=True also writes one track per voice and every line alone."""
    clip = _clip(name)
    video = _video_of(clip)
    fps, vdur = _video_info(video)
    tm = json.load(open(os.path.join(clip, "timings.json")))
    plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
    out = os.path.join(clip, "voice_export")
    if os.path.isdir(out):
        shutil.rmtree(out)
    stems = os.path.join(out, "stems")
    os.makedirs(stems)
    zpath = os.path.join(clip, "voice_export_%s.zip" % name)
    if os.path.exists(zpath):
        os.remove(zpath)
    # 1. rebuild the mix from the scene data (no pictures), the separate parts on the way
    print("1/3 rebuilding the soundtrack as separate parts (no rendering)...", flush=True)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bounce", "tools", "story_render.py"), clip, "--audio-only"],
                       capture_output=True, text=True, env=dict(os.environ, STEMS_DIR=stems))
    if r.returncode != 0:
        raise SystemExit("could not rebuild the audio: " + (r.stderr or r.stdout)[-800:])
    nv = int(round(vdur * SR))                          # every full-length track = exactly the video's length
    for k in ("voices_only", "music_only", "sound_effects_only", "ambience_only", "story_music_only"):
        if not os.path.exists(os.path.join(stems, k + ".wav")):
            continue
        x = read(os.path.join(stems, k + ".wav"))
        write24(os.path.join(stems, k + ".wav"), x[:nv] if len(x) >= nv else np.pad(x, (0, nv - len(x))))
    shutil.move(os.path.join(stems, "voices_only.wav"), os.path.join(out, "voices_only.wav"))
    # 2. check: the rebuilt master matches the audio inside the delivered MP4
    rebuilt = read(os.path.join(clip, "audio", "final_audio.wav"))
    delivered = read(video)
    n = min(len(rebuilt), len(delivered))
    a, b = rebuilt[:n], delivered[:n]
    corr = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
    resid = db(a - b) - db(b)
    match = dict(correlation=round(corr, 5), difference_db=round(resid, 1))
    print("   rebuilt soundtrack vs the delivered video's audio: correlation %.4f, difference %.1f dB"
          % (corr, resid), flush=True)
    vo = read(os.path.join(out, "voices_only.wav"))
    N = len(vo)
    # 3. timing data
    print("2/3 voice_timing.json...", flush=True)
    lines = tm.get("lines") or [dict(speaker="narrator", emotion="", note="voiceover", text=" ".join(tm["words"]),
                                     t0=tm["times"][0][0], t1=tm["times"][-1][1], w0=0, w1=len(tm["words"]) - 1)]
    beats = plan.get("beats", [])
    bstart = []
    k = 0
    for bt in beats:                                   # beat start = time of its first word (plan_story's rule)
        bstart.append(tm["times"][min(k, len(tm["times"]) - 1)][0] if k else 0.0)
        k += len(bt["text"].split())
    hl = {h.lower() for h in plan.get("highlight", [])}
    dialogues = []
    for idx, ln in enumerate(lines):
        words, mouth = [], []
        vo_line = "voiceover" in (ln.get("note") or "")
        for wi in range(ln["w0"], ln["w1"] + 1):
            w0, w1 = tm["times"][wi]
            cap_end = tm["times"][wi + 1][0] if wi + 1 < len(tm["times"]) else tm["duration"]
            text = tm["words"][wi]
            ct = text.strip('".,!?;:¿¡“”').lower()
            words.append(dict(index=wi, word=text, start=round(w0, 3), end=round(w1, 3),
                              start_frame=int(w0 * fps), end_frame=max(int(w0 * fps), int(math.ceil(w1 * fps)) - 1),
                              caption=dict(text=ct, start=round(w0, 3), end=round(cap_end, 3),
                                           start_frame=int(w0 * fps), end_frame=int(math.ceil(cap_end * fps)) - 1,
                                           highlight=ct in hl or ct.strip("'") in hl)))
            if not vo_line:
                t = w0
                while t < w1:
                    e = min(w1, t + MOUTH_OPEN)
                    mouth.append(dict(start=round(t, 3), end=round(e, 3), start_frame=int(t * fps),
                                      end_frame=max(int(t * fps), int(math.ceil(e * fps)) - 1)))
                    t += MOUTH_PERIOD
        bi = max([j for j, st in enumerate(bstart) if st <= ln["t0"] + 1e-6] or [0])
        dialogues.append(dict(
            id="D%02d" % (idx + 1), role=ln["speaker"], kind="narration (voiceover)" if vo_line else "dialogue",
            emotion=ln.get("emotion", ""), text=ln["text"],
            start=round(ln["t0"], 3), end=round(ln["t1"], 3), duration=round(ln["t1"] - ln["t0"], 3),
            start_frame=int(ln["t0"] * fps), end_frame=int(math.ceil(ln["t1"] * fps)) - 1,
            speech_start=words[0]["start"], speech_end=words[-1]["end"], words=words, lip_sync=mouth,
            scene=dict(beat=bi, set=beats[bi].get("set") if beats else None,
                       look=beats[bi].get("look") if beats else None)))
    tracks, clips = _split(vo, dialogues)
    covered = db(vo - sum(tracks.values())) - db(vo)         # nothing in the voice track outside the lines
    data = dict(
        episode=name, video=os.path.basename(video), fps=fps, frames=int(round(vdur * fps)),
        duration=round(vdur, 6), sample_rate=SR, format="WAV, 48 kHz, 24-bit PCM, mono",
        send_to_voice_changer="voices_only.wav",
        frame_rule="frame k shows time k/fps .. (k+1)/fps (0-based); start_frame = int(t*fps)",
        levels="voices_only + stems/music_only + stems/sound_effects_only + stems/ambience_only (+ stems/"
               "story_music_only) = the pre-master mix; "
               "the master then compresses 3:1 at -18 dB and normalises to -14 LUFS",
        stems=dict(dict(voices_only="voices_only.wav", music_only="stems/music_only.wav",
                        sound_effects_only="stems/sound_effects_only.wav", ambience_only="stems/ambience_only.wav"),
                   **({"story_music_only": "stems/story_music_only.wav"}
                      if os.path.exists(os.path.join(stems, "story_music_only.wav")) else {})),
        rebuilt_vs_delivered=match, voice_outside_lines_db=round(covered, 1),
        lip_sync_rule="mouth open for %.3f s every %.3f s from each word's start, inside the word (voiceover: none); "
                      "captions: one word from its start until the next word starts" % (MOUTH_OPEN, MOUTH_PERIOD),
        dialogues=dialogues)
    if split:                                           # optional: one track per voice, every line alone
        os.makedirs(os.path.join(out, "voices"))
        os.makedirs(os.path.join(out, "lines"))
        for role, x in tracks.items():
            write24(os.path.join(out, "voices", role + ".wav"), x)
        data["voices"] = {role: "voices/%s.wav" % role for role in sorted(tracks)}
        for d in dialogues:
            f = "lines/%s_%s.wav" % (d["id"], _role_of(d))
            write24(os.path.join(out, f), clips[d["id"]])
            d["files"] = dict(track="voices/%s.wav" % _role_of(d), clip=f,
                              clip_start=round(_clip_span(d, N)[0] / SR, 3))
    json.dump(data, open(os.path.join(out, "voice_timing.json"), "w"), indent=1, ensure_ascii=False)
    with open(os.path.join(out, "README.txt"), "w") as f:
        f.write(README % dict(name=name, n=len(dialogues), dur=vdur, fps=fps, frames=int(round(vdur * fps)),
                              roles=", ".join(sorted(tracks))))
    if split:
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(glob.glob(os.path.join(out, "**", "*"), recursive=True)):
                if os.path.isfile(f) and "/stems/" not in f:
                    z.write(f, os.path.join("voice_export_%s" % name, os.path.relpath(f, out)))
    print("3/3 done: %d lines (%s) -> %s" % (len(dialogues), ", ".join(sorted(tracks)),
                                             os.path.join(out, "voices_only.wav")), flush=True)
    return dict(dir=out, file=os.path.join(out, "voices_only.wav"), zip=zpath if split else None, match=match,
                roles=sorted(tracks), lines=len(dialogues), voice_outside_lines_db=round(covered, 1))


README = """Voice export: %(name)s  (%(n)d spoken lines, %(dur).3f s = %(frames)d frames at %(fps)g fps)

voices_only.wav   every spoken line (dialogue and narration: %(roles)s) on the original timeline.
                  No music, no sound effects, no ambience. Every pause and silence kept, exactly the video's length,
                  original speaking speed. WAV, 48 kHz, 24-bit PCM, mono.

Run voices_only.wav through your voice changer and send the result back (one file, any name, any sample rate).
Latency or small speed differences from the changer are fine: every line and word is re-aligned to the picture
automatically, then the episode's music, sound effects and ambience are mixed back in and the audio track of the
video is replaced (no re-render).

voice_timing.json   lines, words, captions and mouth (lip-sync) timing in seconds and video frames
stems/              the music, effects and ambience (kept to rebuild the final mix; you don't need to send them)
"""


# ------------------------------------------------------------------ alignment helpers
def _env(x, hop=0.01):
    h = int(hop * SR)
    n = len(x) // h
    e = np.sqrt(np.mean(np.square(x[:n * h].reshape(n, h)), 1) + 1e-12)
    return np.log10(e + 1e-4)


def _xcorr_lag(a, b, max_lag):
    """lag (frames) that best maps a onto b (b[t + lag] ~ a[t]) within +-max_lag (positive = b is later)."""
    a = (a - a.mean()) / (a.std() + 1e-9)
    b = (b - b.mean()) / (b.std() + 1e-9)
    best, lag = -1e9, 0
    for L in range(-max_lag, max_lag + 1):
        if L >= 0:
            n = min(len(a), len(b) - L)
            if n <= 10:
                continue
            v = float(np.dot(a[:n], b[L:L + n]) / n)
        else:
            n = min(len(a) + L, len(b))
            if n <= 10:
                continue
            v = float(np.dot(a[-L:-L + n], b[:n]) / n)
        if v > best:
            best, lag = v, L
    return lag, best


def _time_map(ref, x, speeds=(0.88, 1.12), max_lag=3.0):
    """Linear time map new_t = a * t + b between an original track and a changed one (b = the changer's latency,
    a = its speed change), from the speech envelopes over a grid of speeds (coarse, then fine). Only a first guess:
    every line is then found exactly by forced alignment. Returns (a, b, score)."""
    er, ex = _env(ref), _env(x)
    er = (er - er.mean()) / (er.std() + 1e-9)
    ex = (ex - ex.mean()) / (ex.std() + 1e-9)
    tgrid = np.arange(len(er))
    L = int(max_lag / 0.01)
    nfft = 1 << int(np.ceil(np.log2(len(er) + len(ex) + 2 * L)))
    FR = np.fft.rfft(er, nfft)
    lags = np.concatenate([np.arange(0, L + 1), np.arange(-L, 0)])

    def score(a):
        g = np.interp(tgrid * a, np.arange(len(ex)), ex, left=0.0, right=0.0)    # x seen on ref's clock
        cc = np.fft.irfft(np.conj(FR) * np.fft.rfft(g, nfft), nfft)
        vals = np.concatenate([cc[:L + 1], cc[-L:]])
        k = int(np.argmax(vals))
        return float(vals[k] / len(er)), float(lags[k] * 0.01 * a)
    best = (-1e9, 1.0, 0.0)
    for a in np.arange(speeds[0], speeds[1] + 1e-9, 0.002):
        sc, b = score(a)
        if sc > best[0]:
            best = (sc, float(a), b)
    for a in np.arange(best[1] - 0.003, best[1] + 0.003 + 1e-9, 0.0002):
        sc, b = score(a)
        if sc > best[0]:
            best = (sc, float(a), b)
    return best[1], best[2], best[0]


def _local_lag(ref, new, t0, t1, guess, max_lag=0.6):
    """Where does [t0, t1] of `ref` sit in `new`, near t + guess? Envelope cross-correlation (does not depend on
    the voice's pitch or timbre). Returns (shift in s, score 0..1)."""
    a = ref[max(0, int(t0 * SR)):max(0, int(t1 * SR))]
    c0 = max(0, int((t0 + guess - max_lag) * SR))
    b = new[c0:max(c0, int((t1 + guess + max_lag) * SR))]
    if len(a) < int(0.08 * SR) or len(b) <= len(a) or np.abs(a).max() < 1e-4:
        return guess, 0.0
    ea, eb = _env(a), _env(b)
    ea = (ea - ea.mean()) / (ea.std() + 1e-9)
    n = len(ea)
    best, lag = -2.0, 0
    for k in range(0, len(eb) - n + 1):
        w = eb[k:k + n]
        v = float(np.dot(ea, (w - w.mean()) / (w.std() + 1e-9)) / n)
        if v > best:
            best, lag = v, k
    return (c0 / SR - t0) + lag * 0.01, best


def _line_env_fit(ref, new, r0, r1, guess, speed=1.0, max_lag=0.6):
    """Where and how fast is line [r0, r1] of `ref` in `new`? Envelope match over shifts and a few stretches around
    the file's speed: map new_t = r0 + shift + stretch * (t - r0). Returns (shift, stretch, score 0..1)."""
    a = ref[max(0, int(r0 * SR)):max(0, int(r1 * SR))]
    if len(a) < int(0.08 * SR) or np.abs(a).max() < 1e-4:
        return guess, speed, 0.0
    ea = _env(a)
    ea = (ea - ea.mean()) / (ea.std() + 1e-9)
    c0 = max(0.0, r0 + guess - max_lag - 0.2)
    eb = _env(new[int(c0 * SR):max(int(c0 * SR), int((r1 + guess + max_lag + 0.4) * SR))])
    if len(eb) < len(ea):
        return guess, speed, 0.0
    tb = c0 + 0.005 + np.arange(len(eb)) * 0.01                      # frame centres of eb (absolute s)
    ta = np.arange(len(ea)) * 0.01                                     # relative to r0
    best = (guess, speed, -2.0)
    for st in np.arange(speed - 0.03, speed + 0.03 + 1e-9, 0.0025):
        for L in np.arange(-max_lag, max_lag + 1e-9, 0.01):
            g = np.interp(r0 + guess + L + st * ta, tb, eb)
            sd = g.std()
            if sd < 1e-6:
                continue
            v = float(np.dot(ea, (g - g.mean()) / sd) / len(ea))
            if v > best[2]:
                best = (guess + L, float(st), v)
    return best


_ALIGNER = []


def _words_at(x, t_abs, toks):
    """Forced alignment of the known words `toks` in x (48 kHz) with pocketsphinx (audio_tools/narrate.py, the same
    aligner that timed the original). Returns [[start, end] in absolute seconds, or None] per word."""
    if len(x) < int(0.15 * SR) or np.abs(x).max() < 1e-4:
        return [None] * len(toks)
    if not _ALIGNER:
        sys.path.insert(0, HERE)
        import narrate
        _ALIGNER.append(narrate.aligner())
    from scipy.signal import resample_poly
    try:
        T = _ALIGNER[0](resample_poly(x.astype(np.float64), 1, 2).astype(np.float32), toks)    # 48 k -> 24 k
    except Exception:                                                                        # noqa: BLE001
        return [None] * len(toks)
    return [[t_abs + t[0], t_abs + t[1]] if t else None for t in T]


def _clean_pairs(pairs, r0, r1):
    """anchor pairs (original time, new time): inside the region, increasing in both, isolated aligner slips out."""
    pairs = sorted(p for p in pairs if r0 + 0.005 < p[0] < r1 - 0.005)
    keep = []
    for p in pairs:
        if not keep or (p[0] > keep[-1][0] + 0.04 and p[1] > keep[-1][1] + 0.02):
            keep.append(p)
    if len(keep) >= 3:                                  # one anchor that disagrees with both neighbours (which agree)
        res = [n - o for o, n in keep]
        drop = set()
        for k in range(len(keep)):
            nb = [res[j] for j in (k - 1, k + 1) if 0 <= j < len(keep)]
            if len(nb) == 2 and abs(nb[0] - nb[1]) < 0.03 and all(abs(res[k] - v) > 0.06 for v in nb):
                drop.add(k)
            if len(nb) == 1 and len(keep) >= 4:
                j = 1 if k == 0 else len(keep) - 2
                j2 = 2 if k == 0 else len(keep) - 3
                if abs(res[j] - res[j2]) < 0.03 and abs(res[k] - res[j]) > 0.08:
                    drop.add(k)
        keep = [p for k, p in enumerate(keep) if k not in drop]
    return keep


def _seg(x, b0, b1):
    """x[b0:b1] with silence where it runs off either end."""
    if b1 <= b0:
        return np.zeros(0, np.float32)
    out = np.zeros(b1 - b0, np.float32)
    s0, s1 = max(0, b0), min(len(x), b1)
    if s1 > s0:
        out[s0 - b0:s1 - b0] = x[s0:s1]
    return out


def _warp(new, A, M, n_out, f=int(0.004 * SR)):
    """Piecewise pitch-preserving stretch: new[M[k]..M[k+1]] -> exactly A[k]..A[k+1] (times in s), short crossfades
    at the joins (each piece runs f samples long into the next, so every anchor lands exactly)."""
    base = int(round(A[0] * SR))
    pieces = []
    for k in range(len(A) - 1):
        a0, a1 = int(round(A[k] * SR)) - base, int(round(A[k + 1] * SR)) - base
        b0, b1 = int(round(M[k] * SR)), int(round(M[k + 1] * SR))
        last = k == len(A) - 2
        ext = 0 if last else f
        r = (b1 - b0) / max(1, a1 - a0)
        pieces.append(_fit(_seg(new, b0, b1 + int(round(ext * r))), a1 - a0 + ext))
    out = _xfade_join(pieces, f)
    return out[:n_out] if len(out) >= n_out else np.pad(out, (0, n_out - len(out)))


def _atempo(x, factor):
    """pitch-preserving tempo change (ffmpeg atempo, WSOLA). factor > 1 = faster / shorter."""
    if abs(factor - 1.0) < 0.003 or len(x) < 64:
        return x
    chain = []
    f = factor
    while f > 2.0:
        chain.append(2.0)
        f /= 2.0
    while f < 0.5:
        chain.append(0.5)
        f /= 0.5
    chain.append(f)
    af = ",".join("atempo=%.6f" % c for c in chain)
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af,
                        "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], input=x.astype(np.float32).tobytes(),
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def _fit(x, n):
    """stretch x to exactly n samples (pitch preserved), trimming/padding the last few samples."""
    if n <= 0:
        return np.zeros(0, np.float32)
    y = _atempo(x, len(x) / float(n)) if len(x) > 0 else np.zeros(n, np.float32)
    if len(y) >= n:
        return y[:n]
    return np.pad(y, (0, n - len(y)))


def _xfade_join(pieces, f=int(0.004 * SR)):
    out = pieces[0].copy()
    for p in pieces[1:]:
        if len(p) == 0:
            continue
        k = min(f, len(out), len(p))
        if k > 0:
            ramp = np.linspace(0, 1, k, dtype=np.float32)
            head = out[-k:] * (1 - ramp) + p[:k] * ramp
            out = np.concatenate([out[:-k], head, p[k:]])
        else:
            out = np.concatenate([out, p])
    return out


# ------------------------------------------------------------------ replace
def _identify(path, data, orig_tracks, orig_clips, orig_vo):
    """which original voice a changed file is: by name (voices_only, a role, a line id D07...), else by comparing its
    speech pattern with every original track (long files) or line clip (short files)."""
    base = os.path.splitext(os.path.basename(path))[0].lower()
    m = re.search(r"\bd(\d{1,3})\b|(?:^|_)d(\d{1,3})(?:_|$)", base)
    if m:
        did = "D%02d" % int(m.group(1) or m.group(2))
        if any(d["id"] == did for d in data["dialogues"]):
            return ("line", did, "file name")
    if re.search(r"voices?[\s_.-]*only|all[\s_.-]*voices|^voices$|dialogue[\s_.-]*only", base):
        return ("all", None, "file name")
    x = read(path)
    ex = _env(x)
    norm = re.sub(r"[^a-z]", "", base)
    for role in sorted(orig_tracks, key=len, reverse=True):
        if re.sub(r"[^a-z]", "", role) in norm:
            if len(x) > 20 * SR:                        # a full-length file: does it hold only that voice, or all?
                s_all = _xcorr_lag(_env(orig_vo), ex, 300)[1]
                s_role = _xcorr_lag(_env(orig_tracks[role]), ex, 300)[1]
                if s_all > s_role + 0.1:
                    return ("all", None, "speech pattern %.2f (all voices) over the name '%s' (%.2f)"
                            % (s_all, role, s_role))
            return ("role", role, "file name")
    best = (None, None, -1)
    cands = ([("__all__", orig_vo)] + list(orig_tracks.items()) if len(x) > 20 * SR else
             list(orig_clips.items()) + list(orig_tracks.items()))
    for key, y in cands:
        lag, score = _xcorr_lag(_env(y), ex, 300)
        if score > best[2] + 0.02 or (best[0] is None):           # ties go to the whole voice track (listed first)
            best = (key, lag, score)
    key = best[0]
    if key == "__all__":
        return ("all", None, "speech pattern (%.2f)" % best[2])
    if key in orig_clips:
        return ("line", key, "speech pattern (%.2f)" % best[2])
    return ("role", key, "speech pattern (%.2f)" % best[2])


def _align_line(d, region, ref_words, env_ref, new, guess, lo, hi, fps, speed=1.0, known_speed=False):
    """Line d (original region [r0, r1] s) found in `new` near r0 + guess, never outside [lo, hi]: envelope fit
    (where + how fast), then forced alignment of its own words. Same performance (a voice changer): the envelope
    fit rejects aligner slips and the line gets one even stretch. A new take: word-by-word warp where words moved.
    Returns audio for exactly the region on the original timeline + a report."""
    r0, r1 = region
    one = 1.0 / fps
    toks = [w["word"] for w in d["words"]]
    rep = dict(id=d["id"], role=d["role"])
    shift, st, sc = _line_env_fit(env_ref, new, r0, r1, guess, speed)
    if sc < 0.3:
        shift, st = guess, speed

    def P(t):
        return r0 + shift + st * (t - r0)
    pad = 0.35 if sc >= 0.75 else 0.35 + 0.25 * (r1 - r0)      # a new take can be longer or shorter
    w0, w1 = max(lo, P(r0) - pad), min(hi, P(r1) + pad)
    i0, i1 = max(0, int(w0 * SR)), min(len(new), int(w1 * SR))
    win = new[i0:i1] if i1 > i0 else np.zeros(0, np.float32)
    if len(win) < int(0.15 * SR) or np.abs(win).max() < 1e-4:
        rep["error"] = "no speech found near the expected place"
        return None, rep
    nw = _words_at(win, i0 / SR, toks)
    found = sum(1 for n in nw if n)
    raw = []
    for o, n in zip(ref_words, nw):
        if o and n:
            raw += [(o[0], n[0]), (o[1], n[1])]
    same = False
    if sc >= 0.97 and raw:                              # same performance: the envelope fit is the referee
        good = [q for q in raw if abs(q[1] - P(q[0])) <= 0.06]
        if len(good) >= max(2, 0.6 * len(raw)):
            raw, same = good, True
    pairs = _clean_pairs(raw, r0, r1)
    if len(pairs) >= 2 and found >= max(1, (len(toks) + 1) // 2):
        how = "forced alignment"
    elif sc >= 0.5:                 # words not recognised (very short line or heavy effect): envelope fit
        pairs = [(r0 + 0.01, P(r0 + 0.01)), (r1 - 0.01, P(r1 - 0.01))]
        how = "speech envelope"
    else:
        rep["error"] = "line not recognised in the new audio (words %d/%d, envelope %.2f)" % (found, len(toks), sc)
        return None, rep
    o = np.array([q[0] for q in pairs])
    n = np.array([q[1] for q in pairs])
    if same or how == "speech envelope":
        # same performance: the speed is the whole file's (known_speed: measured over the full track) or the
        # envelope fit's; only the line's offset is estimated, as a median over the word anchors (robust)
        s_ = speed if known_speed else st
        c_ = float(np.median(n - s_ * o))
        if how == "speech envelope" or len(pairs) < 3:
            c_ = 0.5 * c_ + 0.5 * (P(r0) - s_ * r0) if how != "speech envelope" else P(r0) - s_ * r0
    else:
        s_, c_ = (float(v) for v in np.polyfit(o, n, 1))
        if not 0.6 < s_ < 1.6:
            s_, c_ = 1.0, float(np.median(n - o))
    res = n - (s_ * o + c_)
    big = np.abs(res) > one
    run = any(big[k] and big[k + 1] and res[k] * res[k + 1] > 0 for k in range(len(res) - 1))
    n_out = int(round(r1 * SR)) - int(round(r0 * SR))
    A, M, mode = [r0, r1], [s_ * r0 + c_, s_ * r1 + c_], "line"
    if (not same and len(pairs) >= 3) or run:      # a new take (its own rhythm), or words that moved: word by word
        A2 = [r0] + list(o) + [r1]
        M2 = [n[0] - (o[0] - r0) * s_] + list(n) + [n[-1] + (r1 - o[-1]) * s_]
        ratios = [(M2[k + 1] - M2[k]) / (A2[k + 1] - A2[k]) for k in range(len(A2) - 1)]
        if all(0.33 < r < 3.0 for r in ratios):
            A, M, mode = A2, M2, "words"
        else:
            mode = "line (word warp out of range)"
    out = _warp(new, A, M, n_out)
    rep.update(found_at=round(M[0], 3), latency=round(M[0] - r0, 3), stretch=round((M[-1] - M[0]) / (r1 - r0), 4),
               method=mode, found_by=how, same_performance=same, envelope_match=round(sc, 2),
               words_found="%d/%d" % (found, len(toks)), word_drift_before_ms=round(float(np.abs(res).max()) * 1000),
               map=dict(original=[round(v, 4) for v in A], new=[round(float(v), 4) for v in M]))
    return out, rep


def _level(out, ref_line):
    """match the original line's speech loudness (bounded), short fades at the region edges."""
    def sp(x):
        m = np.abs(x) > 0.005
        return db(x[m]) if np.any(m) else db(x)
    gain = max(-12.0, min(12.0, sp(ref_line) - sp(out))) if len(out) else 0.0
    out = out * (10 ** (gain / 20))
    f = int(0.008 * SR)
    if len(out) > 2 * f:
        out[:f] *= np.linspace(0, 1, f)
        out[-f:] *= np.linspace(1, 0, f)
    return out.astype(np.float32), gain


def _onsets_check(orig_line, new_line):
    """where speech starts/ends in the new vs the original line (energy, 10 ms steps): (start error, end error) s."""
    eo, en = _env(orig_line), _env(new_line)

    def first_last(e):
        idx = np.nonzero(e > e.max() - 1.6)[0]
        return (idx[0] * 0.01, idx[-1] * 0.01) if len(idx) else (0.0, 0.0)
    (a0, a1), (b0, b1) = first_last(eo), first_last(en)
    return abs(b0 - a0), abs(b1 - a1)


def _regions(ds, N):
    """each line's own stretch of the timeline: a little room around its words, never into the next line."""
    reg = {}
    for i, d in enumerate(ds):
        r0, r1 = d["start"] - 0.06, d["end"] + 0.10
        if i > 0:
            r0 = max(r0, (ds[i - 1]["end"] + d["start"]) / 2)
        if i + 1 < len(ds):
            r1 = min(r1, (d["end"] + ds[i + 1]["start"]) / 2)
        reg[d["id"]] = (max(0.0, r0), min(N / SR, r1))
    return reg


def replace(name, folder, tag="", qc=True):
    clip = _clip(name)
    exp = os.path.join(clip, "voice_export")
    data = json.load(open(os.path.join(exp, "voice_timing.json")))
    fps = data["fps"]
    one = 1.0 / fps
    video = os.path.join(clip, data["video"])
    stems = {k: read(os.path.join(exp, v)) for k, v in data["stems"].items()}
    N = len(stems["voices_only"])
    orig_vo = stems["voices_only"]
    orig_tracks, orig_clips = _split(orig_vo, data["dialogues"])     # per voice / per line, from the one track
    ds = sorted(data["dialogues"], key=lambda d: d["start"])
    role_of = {d["id"]: _role_of(d) for d in ds}
    regions = _regions(ds, N)
    files = [folder] if os.path.isfile(folder) else sorted(       # one file, or a folder of them
        f for f in glob.glob(os.path.join(folder, "**", "*"), recursive=True)
        if os.path.isfile(f) and f.lower().endswith((".wav", ".flac", ".mp3", ".m4a", ".ogg", ".aif", ".aiff")))
    if not files:
        raise SystemExit("no audio files in %s" % folder)
    out_dir = os.path.join(clip, "voice_replace" + tag)
    os.makedirs(out_dir, exist_ok=True)
    rank = dict(line=3, role=2, all=1)                  # the most specific file wins for a line
    plan_lines, ident = {}, []
    for f in files:
        kind, key, how = _identify(f, data, orig_tracks, orig_clips, orig_vo)
        x = read(f)
        if kind == "line":
            d = next(dd for dd in ds if dd["id"] == key)
            canvas = np.zeros(N, np.float32)          # the clip back where it was cut from, then searched around
            c0 = _clip_span(d, N)[0]
            canvas[c0:c0 + len(x)] = x[:max(0, N - c0)]
            lag, _ = _xcorr_lag(_env(orig_clips[key]), _env(x), 100)
            entries, spd = {key: lag * 0.01}, 1.0
            span = (c0 / SR, (c0 + len(x)) / SR)
            src, members, info = canvas, {key}, dict(file=os.path.basename(f), is_line=key, how=how)
        else:
            ref = orig_vo if kind == "all" else orig_tracks[key]
            a, b, score = _time_map(ref, x)                          # first guess: latency + speed drift
            spd, span = a, None
            members = {d["id"] for d in ds if kind == "all" or role_of[d["id"]] == key}
            entries = {did: a * d["start"] + b - d["start"] for d in ds for did in [d["id"]] if did in members}
            src, info = x, dict(file=os.path.basename(f), is_track=key or "all voices", how=how,
                                first_guess_latency=round(b, 3), first_guess_speed=round(a, 4))
        ident.append(info)
        for did, g in entries.items():
            if did not in plan_lines or rank[kind] > plan_lines[did]["rank"]:
                plan_lines[did] = dict(src=src, guess=g, file=os.path.basename(f), members=members, kind=kind,
                                       rank=rank[kind], speed=spd, span=span)
    new_vo = np.zeros(N, np.float32)
    reports, kept = [], []
    for i, d in enumerate(ds):
        r0, r1 = regions[d["id"]]
        i0, i1 = int(round(r0 * SR)), int(round(r1 * SR))
        if d["id"] not in plan_lines:
            new_vo[i0:i1] += orig_vo[i0:i1]                 # not sent: the original line stays
            kept.append(d["id"])
            continue
        p = plan_lines[d["id"]]
        ref = orig_tracks[role_of[d["id"]]]
        toks = [w["word"] for w in d["words"]]
        a0 = max(0, int((r0 - 0.25) * SR))
        ref_words = _words_at(ref[a0:int((r1 + 0.25) * SR)], a0 / SR, toks)   # same aligner on the original
        prev = [regions[x["id"]][1] for x in ds[:i] if x["id"] in p["members"]]
        nxt = [regions[x["id"]][0] for x in ds[i + 1:] if x["id"] in p["members"]]
        env_ref = orig_vo if p["kind"] == "all" else ref
        sh = p["guess"]
        lo = (prev[-1] + sh) if prev else 0.0
        hi = (nxt[0] + sh) if nxt else N / SR
        if p["kind"] == "line":                         # a single-line file holds only this line: search all of it
            lo, hi = p["span"]
        aligned, rep = _align_line(d, (r0, r1), ref_words, env_ref, p["src"], p["guess"], lo, hi, fps, p["speed"],
                                   p["kind"] != "line")
        rep["source"] = p["file"]
        if aligned is None:
            new_vo[i0:i1] += orig_vo[i0:i1]
            rep["kept_original"] = True
            reports.append(rep)
            continue
        aligned, gain = _level(aligned, ref[i0:i1])
        new_vo[i0:i0 + len(aligned)] += aligned[:max(0, N - i0)]
        # check: the new voice's words where the original's were (aligner, cross-checked by the envelope)
        after = _words_at(aligned, r0, toks)
        words, worst = [], 0.0
        for w, o, a in zip(d["words"], ref_words, after):
            if not (o and a):
                continue
            e = a[0] - o[0]
            el, esc = _local_lag(ref, new_vo, max(r0, o[0] - 0.08), min(r1, o[1] + 0.08), 0.0, max_lag=0.2)
            err = min(abs(e), abs(el)) if esc >= 0.6 else abs(e)
            worst = max(worst, err)
            if err > one:
                words.append(dict(word=w["word"], start=w["start"], start_frame=w["start_frame"],
                                  off_ms=round(err * 1000)))
        e_start, e_end = _onsets_check(ref[i0:i1], aligned)
        fix = bool(e_start > one or e_end > one or words)
        rep.update(gain_db=round(gain, 1), onset_error_ms=round(e_start * 1000), end_error_ms=round(e_end * 1000),
                   worst_word_error_ms=round(worst * 1000), words_checked=sum(1 for o, a in zip(ref_words, after)
                                                                          if o and a),
                   words_off=words, needs_visual_fix=fix)
        if fix:
            rep["section"] = dict(start=d["start"], end=d["end"], start_frame=d["start_frame"],
                                  end_frame=d["end_frame"], scene=d.get("scene"))
        reports.append(rep)
    # what each changed file did overall (from the lines actually found)
    for info in ident:
        pts = [(r["found_at"] - r["latency"], r["found_at"]) for r in reports
               if r.get("source") == info["file"] and "found_at" in r]
        if len(pts) >= 2:
            s, c = np.polyfit([q[0] for q in pts], [q[1] for q in pts], 1)
            info.update(measured_latency=round(float(c), 3), measured_speed=round(float(s), 4))
        elif pts:
            info.update(measured_latency=round(pts[0][1] - pts[0][0], 3))
    mask = np.zeros(N, bool)
    for r0, r1 in regions.values():
        mask[int(round(r0 * SR)):int(round(r1 * SR))] = True
    outside = db(orig_vo[~mask]) - db(orig_vo) if np.any(~mask) else -120.0
    # remix with the ORIGINAL music, effects and ambience; same master as mix.py
    mix = new_vo + sum(v for k_, v in stems.items() if k_ != "voices_only")   # music, effects, ambience, story music
    peak_pre = float(np.abs(mix).max())
    write24(os.path.join(out_dir, "voices_only_new.wav"), new_vo)
    write24(os.path.join(out_dir, "mix_new.wav"), mix)
    final = os.path.join(out_dir, "final_audio_new.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out_dir, "mix_new.wav"), "-af", MASTER_AF,
                    "-ar", str(SR), "-ac", "2", final], check=True)
    out_video = os.path.join(clip, "out_new_voices%s.mp4" % tag)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", final, "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out_video], check=True)
    rep = verify(video, out_video, final, peak_pre)
    if qc:                                              # the engine's delivery QC on the new file (own folder)
        r = subprocess.run([sys.executable, os.path.join(ROOT, "bounce", "tools", "qc.py"), clip, "--video",
                            out_video, "--out", out_dir], capture_output=True, text=True)
        rep["qc"] = dict(passed=r.returncode == 0, report=os.path.relpath(os.path.join(out_dir, "qc.json"), clip),
                         failed=[l.strip() for l in r.stdout.splitlines() if l.strip().startswith("FAIL")])
    rep.update(identified=ident, lines=reports, kept_original_lines=kept,
               old_voice_outside_lines_db=round(outside, 1),
               old_voice_in_replaced_lines="none (the new voice track starts from silence)",
               needs_visual_fix=[r["id"] for r in reports if r.get("needs_visual_fix")],
               not_found=[r["id"] for r in reports if r.get("kept_original")])
    json.dump(rep, open(os.path.join(out_dir, "replace_report.json"), "w"), indent=1)
    return rep, out_video


def _vhash(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:v:0", "-c", "copy", "-f", "md5", "-"],
                       capture_output=True, text=True, check=True)
    return r.stdout.strip()


def verify(orig_video, new_video, final_wav, peak_pre):
    fps, d0 = _video_info(orig_video)
    _, d1 = _video_info(new_video)
    lu = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", new_video, "-af", "ebur128=peak=true", "-f",
                         "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", lu)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", lu)
    x = read(final_wav)
    clipped = int(np.sum(np.abs(x) >= 0.999))
    same_video = _vhash(orig_video) == _vhash(new_video)
    return dict(video=os.path.basename(new_video), duration=round(d1, 3), original_duration=round(d0, 3),
                duration_ok=abs(d1 - d0) <= 1.0 / fps, picture_unchanged=same_video,
                loudness_lufs=float(I[-1]) if I else None, true_peak_dbtp=float(tp[-1]) if tp else None,
                clipped_samples=clipped, pre_master_peak=round(peak_pre, 3))


def _chain_truth(af, tmp):
    """the exact time map new_t = a * t + b of an ffmpeg effect chain, measured on short beeps."""
    T = np.arange(1.0, 86.0, 5.0)
    x = np.zeros(int(88 * SR), np.float32)
    t = np.arange(int(0.03 * SR)) / SR
    for s0 in T:
        x[int(s0 * SR):int(s0 * SR) + len(t)] = 0.5 * np.sin(2 * np.pi * 440 * t)
    src, dst = os.path.join(tmp, "_beeps.wav"), os.path.join(tmp, "_beeps_fx.wav")
    write24(src, x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, dst], check=True)
    y = read(dst)
    on, last = [], -10 ** 9
    for k in np.nonzero(np.abs(y) > 0.05)[0]:
        if k - last > SR * 0.5:
            on.append(k / SR)
        last = k
    a, b = np.polyfit(T[:len(on)], np.array(on[:len(T)]), 1)
    os.remove(src)
    os.remove(dst)
    return float(a), float(b)


def _selftest_run(name, tmp, tag, truth):
    rep, out = replace(name, tmp, tag=tag, qc=False)
    data = json.load(open(os.path.join(_clip(name), "voice_export", "voice_timing.json")))
    byid = {d["id"]: d for d in data["dialogues"]}
    true_err, per_line = {}, {}
    for l in rep["lines"]:
        d = byid[l["id"]]
        if "map" not in l:
            per_line[l["id"]] = "NOT REPLACED: %s" % l.get("error")
            continue
        T = truth[l["source"]]
        A, M = l["map"]["original"], l["map"]["new"]
        errs = [abs(float(np.interp(T(t), M, A)) - t) for t in [w["start"] for w in d["words"]] + [d["end"]]]
        true_err[l["id"]] = round(max(errs) * 1000)
        per_line[l["id"]] = "%s %s, latency %+d ms, stretch %.3f, TRUE worst word error %d ms" % (
            l["role"], l["method"], round(l["latency"] * 1000), l["stretch"], true_err[l["id"]])
    os.remove(out)
    rd = os.path.join(_clip(name), "voice_replace" + tag)
    for f in glob.glob(os.path.join(rd, "*.wav")):
        os.remove(f)
    one = 1000.0 / data["fps"]
    worst = max(true_err.values() or [0])
    ok = (rep["duration_ok"] and rep["picture_unchanged"] and rep["clipped_samples"] == 0
          and len(true_err) == len(rep["lines"]) and worst <= one)
    return dict(passed=ok, identified=rep["identified"], replaced=len(rep["lines"]),
                kept=len(rep["kept_original_lines"]), true_worst_word_error_ms=worst, duration_ok=rep["duration_ok"],
                picture_unchanged=rep["picture_unchanged"], loudness=rep["loudness_lufs"],
                true_peak=rep["true_peak_dbtp"], clipped=rep["clipped_samples"],
                flagged_by_the_checks=rep["needs_visual_fix"], per_line=per_line)


def selftest(name):
    """Fake voice-changer results with exactly known timing, run the replacement, measure the TRUE timing error of
    every word against the original timeline.
      1. the default workflow: the one voices_only.wav, pitched up 3.3 semitones (formants shifted), 1.5 % faster,
         120 ms latency, 44.1 kHz stereo, saved under a meaningless name (found by its speech pattern)
      2. per-voice files and line clips (export --split): pitch/speed/latency per voice, a voice with no name,
         a line clip, a re-performed line with a longer pause
    Real outputs are left alone (voice_replace_selftest*/, audio removed after the check)."""
    clip = _clip(name)
    exp = os.path.join(clip, "voice_export")
    data = json.load(open(os.path.join(exp, "voice_timing.json")))
    vo = read(os.path.join(exp, data["stems"]["voices_only"]))
    tracks, clips = _split(vo, data["dialogues"])
    tmp = os.path.join(clip, "voice_selftest_in")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)

    def fx(x, dst, af):
        src = os.path.join(tmp, "_src.wav")
        write24(src, x)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", "44100", "-ac", "2", dst],
                       check=True)
        os.remove(src)
        A, B = _chain_truth(af, tmp)
        return lambda t: A * t + B
    # 1. the default: one file with every voice
    af = "adelay=120,rubberband=pitch=1.189207,asetrate=48720,aresample=48000"
    truth1 = {"my_changer_output_final.wav": fx(vo, os.path.join(tmp, "my_changer_output_final.wav"), af)}
    run1 = _selftest_run(name, tmp, "_selftest", truth1)
    run1["test"] = "voices_only.wav: +3.3 semitones, 1.5 % faster, 120 ms latency, 44.1 kHz stereo, no name"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    # 2. per-voice files and line clips
    tests, truth2 = [], {}
    if "mom" in tracks:
        truth2["mom_changed.wav"] = fx(tracks["mom"], os.path.join(tmp, "mom_changed.wav"),
                                       "adelay=120,rubberband=pitch=1.189207,asetrate=48960,aresample=48000")
        tests.append("mom: +3.3 semitones, 2 % faster, 120 ms latency")
    if "nora" in tracks:
        truth2["nora_vc.wav"] = fx(tracks["nora"], os.path.join(tmp, "nora_vc.wav"),
                                   "adelay=50,asetrate=45600,aresample=48000")
        tests.append("nora: 5 % slower, 50 ms latency")
    narr = [r for r in tracks if r.endswith("_voiceover")]
    if narr:
        truth2["track_x.wav"] = fx(tracks[narr[0]], os.path.join(tmp, "track_x.wav"), "adelay=200")
        tests.append("%s as 'track_x.wav': 200 ms latency, no name" % narr[0])
    old = [d for d in data["dialogues"] if d["role"] == "old_man"]
    if old:
        d = max(old, key=lambda d: d["duration"])
        f = "%s_old_man_fx.wav" % d["id"]
        c0 = _clip_span(d, len(vo))[0] / SR
        m = fx(clips[d["id"]], os.path.join(tmp, f), "adelay=80,rubberband=pitch=0.890899")
        truth2[f] = lambda t, m=m, c0=c0: c0 + m(t - c0)
        tests.append("%s (old man line clip): -2 semitones, 80 ms latency" % d["id"])
    kai = [d for d in data["dialogues"] if d["role"] == "kai" and len(d["words"]) >= 4]
    if kai:
        d = max(kai, key=lambda d: max(b["start"] - a["end"] for a, b in zip(d["words"], d["words"][1:])))
        tc = max((b["start"] - a["end"], (a["end"] + b["start"]) / 2) for a, b in zip(d["words"], d["words"][1:]))[1]
        cut = int(round(tc * SR)) - _clip_span(d, len(vo))[0]
        x = clips[d["id"]]
        f = "%s_kai_take2.wav" % d["id"]
        write24(os.path.join(tmp, f), np.concatenate([x[:cut], np.zeros(int(0.25 * SR), np.float32), x[cut:]]))
        truth2[f] = lambda t, tc=tc: t + (0.25 if t > tc else 0.0)
        tests.append("%s (kai line clip): re-performed, one pause 250 ms longer" % d["id"])
    run2 = _selftest_run(name, tmp, "_selftest", truth2)
    run2["test"] = "; ".join(tests)
    shutil.rmtree(tmp, ignore_errors=True)
    summary = dict(passed=run1["passed"] and run2["passed"], one_frame_ms=round(1000.0 / data["fps"], 1),
                   default_single_file=run1, per_voice_files=run2)
    json.dump(summary, open(os.path.join(clip, "voice_replace_selftest", "selftest.json"), "w"), indent=1)
    return summary


# ------------------------------------------------------------------ command line
def main(argv):
    if len(argv) >= 2 and argv[1] == "selftest":
        r = selftest(argv[0])
        print(json.dumps(r, indent=1))
        return 0 if r["passed"] else 1
    if len(argv) < 2 or argv[1] not in ("export", "replace"):
        print(__doc__.split("EXPORT")[0].strip())
        return 2
    name, cmd = argv[0], argv[1]
    if cmd == "export":
        r = export(name, split="--split" in argv)
        print("send this file through the voice changer: %s" % r["file"])
        if r["zip"]:
            print("per-voice tracks and line clips: %s" % r["zip"])
        return 0
    if len(argv) < 3:
        print("give the changed voice file (or a folder of them)")
        return 2
    rep, out = replace(name, os.path.abspath(argv[2]))
    print("new video -> %s" % out)
    for i in rep["identified"]:
        print("  %-28s -> %-16s (%s)%s" % (i["file"], i.get("is_line") or i.get("is_track"), i["how"],
                                          "  latency %+.3f s" % i["measured_latency"] if "measured_latency" in i
                                          else ""))
    print("duration %.3f s (original %.3f s) %s | picture unchanged: %s | %s LUFS, true peak %s dBTP | clipped "
          "samples %d" % (rep["duration"], rep["original_duration"], "ok" if rep["duration_ok"] else "WRONG",
                          rep["picture_unchanged"], rep["loudness_lufs"], rep["true_peak_dbtp"],
                          rep["clipped_samples"]))
    for l in rep["lines"]:
        if "error" in l:
            print("  %s %-10s %s (original kept)" % (l["id"], l["role"], l["error"]))
        else:
            print("  %s %-10s latency %+.3f s, stretch %.3f (%s, %s), start/end/worst word off %d/%d/%d ms%s"
                  % (l["id"], l["role"], l["latency"], l["stretch"], l["method"], l["found_by"],
                     l["onset_error_ms"], l["end_error_ms"], l["worst_word_error_ms"],
                     "  <- check: %s" % (", ".join(w["word"] for w in l["words_off"]) or "line start/end")
                     if l.get("needs_visual_fix") else ""))
    if rep["kept_original_lines"]:
        print("lines not sent (original voice kept): %s" % ", ".join(rep["kept_original_lines"]))
    if "qc" in rep:
        print("delivery QC: %s%s" % ("PASSED" if rep["qc"]["passed"] else "FAILED",
                                     "" if rep["qc"]["passed"] else " - " + "; ".join(rep["qc"]["failed"])))
    if rep["needs_visual_fix"]:
        print("NEEDS LIP-SYNC / CAPTION WORK before any re-render (only these sections):")
        for l in rep["lines"]:
            if l.get("needs_visual_fix"):
                sec = l["section"]
                print("  %s %s  %.2f-%.2f s = frames %d-%d (beat %s, %s)" % (
                    l["id"], l["role"], sec["start"], sec["end"], sec["start_frame"], sec["end_frame"],
                    (sec.get("scene") or {}).get("beat"), (sec.get("scene") or {}).get("set")))
    else:
        print("lip-sync and captions: every replaced line within one frame, no re-render needed")
    print("report -> %s" % os.path.join(_clip(name), "voice_replace", "replace_report.json"))
    ok = rep["duration_ok"] and rep["picture_unchanged"] and rep["clipped_samples"] == 0 and \
        rep.get("qc", {}).get("passed", True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
