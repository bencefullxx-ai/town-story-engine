"""The signature background soundtrack: one music track under every video, looped seamlessly to the last frame.

Settings (settings.py defaults, settings.json "signature_music"):
    {"enabled": true, "file": "assets/music/DanBloxStory_background_v2.mp3", "db_under_voice": 12, "duck_db": 4,
     "fade_out": 3.0}
v2 (user, 2026-12-01): a 74.4 s MP3, 13 dB under the voice (user 2026-12-01: v1 18 dB, v2 15 dB, then 12 dB: "a little bit louder", Episode 005 brief "about 3 dB higher"). Any format: ffmpeg decodes it and
resamples to 48 kHz (speed and pitch unchanged). Leading digital silence is skipped; a long track (over 30 s) plays
straight through and jumps back once, by whole bars, near its end (v1, 10 s, keeps the frequent bar jumps).
Every video uses the signature track (no plan setting needed). A plan.json "soundtrack" changes that only for
episodes made before it ("generated": their own mood music, suspense_audio.py) or when the user asks for different
music for one video ("assets/music/<file>": looped the same way).

    python audio_tools/signature_music.py analyse                    find the loop (cached next to the track)
    python audio_tools/signature_music.py render <seconds> <out.wav> the looped bed, exactly that long

The loop: the track's music body (everything before a closing hit / silence at the end) is searched for the
period at which the music repeats (spectral self-similarity), then the join is placed where the audio just before
and after the loop end matches the loop start best, refined to the sample by waveform correlation, and crossfaded
with the real continuation of the track (its natural decay, not silence). The bed plays the intro once, then the
loop, and fades out naturally over the last seconds so it ends exactly on the final frame. The mixer (mix.py)
keeps it under the voice and dips it whenever someone speaks (DUCK_DB).
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR = 48000
DEFAULT = {"enabled": True, "file": "assets/music/DanBloxStory_background_v2.mp3", "db_under_voice": 12, "duck_db": 4,
           "fade_out": 3.0}                    # v2 (user, 2026-12-01): 74.4 s, 13 dB under the voice (user 2026-12-01: v1 18 dB, v2 15 dB, then 12 dB: "a little bit louder", Episode 005 brief "about 3 dB higher")


def config():
    sys.path.insert(0, ROOT)
    import settings
    c = dict(DEFAULT)
    c.update(settings.load().get("signature_music") or {})
    return c


def _read(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)


def _write(path, x):
    a = (np.clip(x, -1, 1 - 2 ** -23) * 8388608).astype(np.int32)
    if a.ndim == 1:
        a = a[:, None]
    b = np.zeros(a.shape + (3,), np.uint8)
    b[..., 0], b[..., 1], b[..., 2] = a & 255, (a >> 8) & 255, (a >> 16) & 255
    with wave.open(path, "w") as w:
        w.setnchannels(a.shape[1])
        w.setsampwidth(3)
        w.setframerate(SR)
        w.writeframes(b.tobytes())


def _levels(m, hop):
    n = len(m) // hop
    return 20 * np.log10(np.sqrt(np.mean(m[:n * hop].reshape(n, hop) ** 2, 1)) + 1e-9)


def _pulse_features(m, T, ph, K):
    """per pulse (beat subdivision): chroma (harmony) and band energies (rhythm / timbre), unit vectors."""
    freqs = np.fft.rfftfreq(8192, 1 / SR)
    pc = np.full(len(freqs), -1)
    ok = (freqs > 55) & (freqs < 2000)
    pc[ok] = (np.round(12 * np.log2(freqs[ok] / 440.0)) % 12).astype(int)
    ed = np.unique(np.geomspace(20, 4000, 17).astype(int))
    CH, BD = [], []
    for k in range(K):
        a = m[int((ph + k * T) * SR):int((ph + (k + 1) * T) * SR)]
        sp = np.abs(np.fft.rfft(a * np.hanning(len(a)), 8192))
        ch = np.array([sp[pc == i].sum() for i in range(12)])
        CH.append(ch / (np.linalg.norm(ch) + 1e-12))
        bd = np.log(np.array([sp[i:j].sum() for i, j in zip(ed[:-1], ed[1:])]) + 1e-9)
        bd -= bd.mean()
        BD.append(bd / (np.linalg.norm(bd) + 1e-12))
    return np.array(CH), np.array(BD)


def _frame_features(m, hop):
    """log spectrum in 24 bands per 10 ms frame, each frame normalised."""
    nf = 2048
    fr = np.lib.stride_tricks.sliding_window_view(np.pad(m, (0, nf)), nf)[::hop][:len(m) // hop] * np.hanning(nf)
    S = np.abs(np.fft.rfft(fr, axis=1)) ** 2
    edges = np.unique(np.geomspace(3, S.shape[1] - 1, 25).astype(int))
    B = np.log(np.stack([S[:, a:b].sum(1) for a, b in zip(edges[:-1], edges[1:])], 1) + 1e-9)
    B -= B.mean(1, keepdims=True)
    return B / (np.linalg.norm(B, axis=1, keepdims=True) + 1e-9)


def analyse(path=None, force=False):
    """Find the beat grid and the bar-aligned jump points of the track (cached in <track>.loop.json)."""
    path = path or os.path.join(ROOT, config()["file"])
    cache = os.path.splitext(path)[0] + ".loop.json"
    st = os.stat(path)
    if os.path.exists(cache) and not force:
        c = json.load(open(cache))
        if c.get("size") == st.st_size and c.get("version") == 3:
            return c
    x = _read(path)
    m = x.mean(1)
    lv = _levels(m, int(0.01 * SR))
    sound = np.nonzero(lv > -60)[0]
    last = sound[-1] if len(sound) else len(lv) - 1
    start = float(max(0.0, (sound[0] if len(sound) else 0) * 0.01 - 0.01))   # skip leading digital silence (v2: 0.85 s)
    body_lv = float(np.median(lv[:max(10, int(0.8 * last))]))
    body_end = last * 0.01                     # a closing hit: the level jumps 10 dB over the music for 0.1 s+
    for i in range(int(0.6 * last), last - 10):
        if np.all(lv[i:i + 10] > body_lv + 10):
            body_end = i * 0.01
            break
    # the beat grid (pulse = the regular note value), from spectral flux with a comb search
    hop, nf = 128, 1024
    fr = np.lib.stride_tricks.sliding_window_view(m[:int(body_end * SR)], nf)[::hop] * np.hanning(nf)
    Sx = np.log1p(np.abs(np.fft.rfft(fr, axis=1)) * 10)
    flux = np.maximum(0, np.diff(Sx, axis=0)).sum(1)
    tf = (np.arange(len(flux)) + 1) * hop / SR + nf / 2 / SR
    flux = (flux - flux.mean()) / (flux.std() + 1e-9)
    best = (-1e9, 0.0, 0.0)
    for T in np.arange(0.25, 0.45, 0.0005):
        for ph in np.arange(0.0, T, 0.004):
            sc = np.interp(np.arange(ph, body_end - 0.05, T), tf, flux).mean()
            if sc > best[0]:
                best = (sc, T, ph)
    for T in np.arange(best[1] - 0.001, best[1] + 0.001, 0.00005):   # finer
        for ph in np.arange(max(0.0, best[2] - 0.01), best[2] + 0.01, 0.0005):
            sc = np.interp(np.arange(ph, body_end - 0.05, T), tf, flux).mean()
            if sc > best[0]:
                best = (sc, T, ph)
    _, T, ph = best
    xf = 0.12
    K = int((body_end - 0.05 - ph) / T)                     # whole pulses in the music body
    last_src = int((body_end - xf - 0.05 - ph) / T)         # the latest jump: room for the crossfade before the hit
    CH, BD = _pulse_features(m, T, ph, K + 1)
    F = _frame_features(m, int(0.01 * SR))

    def join(i, j, w=25):                                   # +-0.25 s of sound around the two points
        a, b = int(round((ph + j * T) / 0.01)), int(round((ph + i * T) / 0.01))
        if a - w < 0 or b + w > len(F):
            return -1.0
        return float(np.mean(np.sum(F[a - w:a + w] * F[b - w:b + w], 1)))

    def ctx(i, j, d=3):                                     # 3 pulses before and after: harmony + rhythm
        s = [0.5 * np.dot(CH[i + o], CH[j + o]) + 0.5 * np.dot(BD[i + o], BD[j + o])
             for o in range(-d, d) if 0 <= j + o and i + o <= K]
        return float(np.mean(s)) if s else -1.0
    # the bar: the jump distance whose jumps keep the music's context best (over the whole body)
    bars = {}
    for B in (6, 8, 12, 16):
        v = [ctx(i, i - B) for i in range(B + 3, last_src + 1)]
        if v:
            bars[B] = float(np.mean(v))
    bar = max(bars, key=bars.get)
    jumps = []
    long_track = body_end - start > 30.0                    # v2 (74 s): play it through, loop back far, rarely
    backs = [bar * k for k in range(1, K // bar + 1)] if long_track else [bar, 2 * bar, 3 * bar]
    first_src = max(bar + 3, last_src - 4 * bar) if long_track else bar + 3
    for i in range(first_src, last_src + 1):
        for back in backs:
            j = i - back
            if j >= 3 and ph + j * T >= start + 0.3:          # never jump back into the silent lead-in
                a_, c_ = join(i, j), ctx(i, j)
                if a_ >= 0.95 and c_ >= 0.70:
                    jumps.append(dict(src=i, dst=j, join=round(a_, 3), context=round(c_, 3)))
    res = dict(version=3, file=os.path.relpath(path, ROOT), size=st.st_size, duration=round(len(m) / SR, 4),
               start=round(start, 3), body_end=round(body_end, 3), body_level_db=round(body_lv, 1), pulse=round(T, 5),
               first_pulse=round(ph, 4), pulses=K, latest_jump_pulse=last_src, bar_pulses=bar,
               bar_scores={str(k): round(v, 3) for k, v in bars.items()}, xfade=xf, jumps=jumps,
               stereo_correlation=round(float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]), 3), long_track=bool(long_track))
    json.dump(res, open(cache, "w"), indent=1)
    return res


def _path(info, total, seed=7):
    """The order of play: from the start, forward pulse by pulse; at jump points sometimes (and at the last one
    always) jump back by whole bars, never twice in a row the same way when there is a choice. Deterministic."""
    rng = np.random.RandomState(seed)
    T, ph = info["pulse"], info["first_pulse"]
    J = {}
    for jp in info["jumps"]:
        J.setdefault(jp["src"], []).append(jp)
    srcs = sorted(J)
    if not srcs:
        raise SystemExit("no clean loop point found in the soundtrack")
    segs, t, cur, since, lastj = [], 0.0, 0, 99, None       # segments [from_s, to_s] of the track
    start = float(info.get("start", 0.0))                   # the first sound (no silent lead-in)
    while cur > 0 or ph + cur * T < start:                  # begin counting pulses at the first sound
        if ph + cur * T >= start:
            break
        cur += 1
    if info.get("long_track"):                              # a long track: straight through, then one far jump back
        best = {}                                            # per source: its best (farthest, clean) jump
        for jp in info["jumps"]:
            q = jp["join"] + jp["context"]
            if q >= 1.75 and (jp["src"] not in best or jp["src"] - jp["dst"] > best[jp["src"]]["src"] - best[jp["src"]]["dst"]):
                best[jp["src"]] = jp
        if not best:
            best = {jp["src"]: jp for jp in sorted(info["jumps"], key=lambda j: j["join"] + j["context"])}
        src = max(best)                                      # as late as possible (the most of the song)
        jp = best[src]
        while t < total + 1.0:
            end = ph + src * T
            segs.append((start, end))
            t += end - start
            start = ph + jp["dst"] * T
        return segs
    while t < total + 1.0:
        nxt = cur + 1
        if cur in J and since >= 4:
            later = [s_ for s_ in srcs if s_ > cur]
            must = not later
            if must or rng.rand() < 0.5:
                opts = [jp for jp in J[cur] if (jp["src"], jp["dst"]) != lastj] or J[cur]
                w = np.array([jp["join"] + jp["context"] for jp in opts])
                jp = opts[int(rng.choice(len(opts), p=w / w.sum()))]
                end = ph + cur * T
                segs.append((start, end))
                t += end - start
                start, cur, since, lastj = ph + jp["dst"] * T, jp["dst"], 0, (jp["src"], jp["dst"])
                continue
        cur, since = nxt, since + 1
        if cur > info["latest_jump_pulse"] + 1:
            raise SystemExit("the loop path ran past the last jump point")
    return segs


def render(total, out_file, path=None, fade_out=None, info=None):
    """The bed: the track from its start, jumping back by whole bars at clean points (crossfaded with the track's
    own continuation), until exactly `total` seconds; then a natural fade on the last seconds. 48 kHz 24-bit stereo
    WAV. Returns a report (the jumps, a click check)."""
    cfg = config()
    path = path or os.path.join(ROOT, cfg["file"])
    fade_out = cfg["fade_out"] if fade_out is None else fade_out
    info = info or analyse(path)
    x = _read(path)
    n = int(round(total * SR))
    xf = int(info["xfade"] * SR)
    fi = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, xf))[:, None]     # fade-in; fade-out = 1 - fi (sums to 1)
    out = np.zeros((n + len(x) + 2 * xf, 2))
    pos, joins, used = 0, [], []
    for a, b in _path(info, total):
        i0, i1 = int(round(a * SR)), int(round(b * SR))
        seg = x[i0:i1 + xf].copy()                                 # with the track's own continuation for the fade
        if pos > 0:
            seg[:xf] = out[pos:pos + xf] * (1 - fi) + seg[:xf] * fi
            joins.append(pos)
            used.append(round(a, 3))
        out[pos:pos + len(seg)] = seg
        pos += i1 - i0
        if pos >= n:
            break
    out = out[:n]
    f = min(n, int(fade_out * SR))
    if f > 0:                                                      # a natural fade: slow at first, then away
        out[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
    k = min(n, int(0.01 * SR))
    out[:k] *= np.linspace(0, 1, k)[:, None]
    _write(out_file, out)
    steps = np.abs(np.diff(x[:int(info["body_end"] * SR)].mean(1)))
    typical = float(np.percentile(steps, 99.9))
    jumps = [float(np.abs(np.diff(out[max(0, j - xf):j + xf].mean(1))).max()) for j in joins if j < n - xf]
    return dict(file=out_file, seconds=round(n / SR, 6), jumps=len(joins), join_times=[round(j / SR, 2) for j in joins],
                landing_points=used, worst_join_step=round(max(jumps), 4) if jumps else 0.0,
                track_step_p999=round(typical, 4), clicks=bool(jumps and max(jumps) > 1.5 * typical),
                fade_out=fade_out)


def mix_env(clip, total, plan, music_db_cli=None):
    """What story_render / restyle pass to mix.py for this clip: the signature bed (MUSIC_FILE, DUCK_DB, MUSIC_DB)
    or {} when the clip uses its generated music."""
    cfg = config()
    soundtrack = plan.get("soundtrack") or ("signature" if cfg.get("enabled", True) else "generated")
    if soundtrack == "generated":
        return {}
    track = None if soundtrack == "signature" else os.path.join(ROOT, soundtrack)   # a file only if the user asked
    bed = os.path.join(clip, "audio", "music_signature.wav")
    os.makedirs(os.path.dirname(bed), exist_ok=True)
    rep = render(total, bed, path=track, info=analyse(track) if track else None)
    db = music_db_cli or plan.get("music_db") or cfg["db_under_voice"]
    return dict(MUSIC_FILE=bed, DUCK_DB=str(cfg["duck_db"]), MUSIC_DB=str(db), _report=rep)


def main(argv):
    if argv and argv[0] == "analyse":
        print(json.dumps(analyse(force="--force" in argv), indent=1))
        return 0
    if len(argv) >= 3 and argv[0] == "render":
        print(json.dumps(render(float(argv[1]), argv[2]), indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
