"""Suspense sound kit, synthesised (numpy only, original, free to use).

    python audio_tools/suspense_audio.py sfx                      -> assets/sfx/clock_tick_*, clock_tock_*,
                                                                      heartbeat_*, boom_* (.wav, 48 kHz mono)
    python audio_tools/suspense_audio.py music <clip_dir>         -> <clip>/audio/music.wav from plan.json "music"

plan.json "music": {"end": 38.7, "total": 40.7, "sections": [[t, "name"], ...]} with section names
    open (bell + low drone), walk (drone + soft pad), stare (pad + eerie high beating + pulse every second),
    alley (darker, lower, slow tremolo), drain (pulse twice a second + rising pad), home (accelerating pulse +
    riser), held (only a low drone: heartbeats and ticks carry it). The music stops dead at "end".
    Story moods for any video: tension (pad + soft pulse), warm (D major pad + gentle plucks), sad (minor pad + a
    slow falling melody), reveal (deep hit + rising swell), resolve (bigger warm pad, faster plucks, a lift).
    "ending": "fade" breathes the music out over the last seconds instead of cutting dead.
"""
import json
import os
import sys
import wave

import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rs = np.random.RandomState(11)


def save(path, x, peak=0.9):
    x = x / (np.abs(x).max() + 1e-9) * peak if peak else x
    w = wave.open(path, "w")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


def t_(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(0, len(x), 4096):                    # chunked one-pole (fast enough for a few seconds)
        seg = x[i:i + 4096]
        out = np.empty_like(seg)
        for j, v in enumerate(seg):
            acc = (1 - a) * v + a * acc
            out[j] = acc
        y[i:i + 4096] = out
    return y


def lp_fft(x, fc, order=2):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** (2 * order))
    return np.fft.irfft(X, len(x))


def hp_fft(x, fc, order=2):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(X, len(x))


def modes(freqs, decays, gains, d):
    t = t_(d)
    return sum(g * np.sin(2 * np.pi * f * t) * np.exp(-t / dc) for f, dc, g in zip(freqs, decays, gains))


def reverb(x, size=0.9, mix=0.25):
    ir_len = int(SR * 1.6 * size)
    t = np.arange(ir_len) / SR
    ir = rs.randn(ir_len) * np.exp(-t / (0.35 * size))
    ir = lp_fft(ir, 5000)
    ir[0] = 0
    wet = np.convolve(x, ir)
    wet = np.pad(wet, (0, max(0, len(x) + ir_len - len(wet))))[: len(x) + ir_len]
    wet = wet / (np.abs(wet).max() + 1e-9) * (np.abs(x).max() + 1e-9)
    out = np.pad(x, (0, ir_len)) * (1 - mix) + wet * mix
    return out


# ------------------------------------------------------------------ one-shots


def clock(hi=True, var=0):
    r = np.random.RandomState(100 + var + (0 if hi else 50))
    d = 0.12
    click = r.randn(int(0.004 * SR)) * np.exp(-np.arange(int(0.004 * SR)) / (0.0008 * SR))
    click = hp_fft(np.pad(click, (0, int(d * SR) - len(click))), 1500)
    base = np.array([2350.0, 3480.0, 5150.0, 7020.0]) if hi else np.array([1640.0, 2610.0, 3900.0, 5600.0])
    base *= 1 + r.uniform(-0.015, 0.015)
    body = modes(base, [0.018, 0.012, 0.008, 0.005], [1.0, 0.6, 0.4, 0.2], d)
    thump = modes([820.0 if hi else 640.0], [0.01], [0.5], d)
    return reverb(click * 1.4 + body + thump, size=0.35, mix=0.12)


def heartbeat(var=0):
    r = np.random.RandomState(200 + var)
    d = 0.75

    def thump(f0, f1, dur, g):
        t = t_(dur)
        f = f1 + (f0 - f1) * np.exp(-t / 0.035)
        ph = 2 * np.pi * np.cumsum(f) / SR
        env = (1 - np.exp(-t / 0.006)) * np.exp(-t / 0.075)
        x = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
        n = lp_fft(r.randn(len(t)), 260) * 3.0
        return (x + n * 0.25) * env * g

    out = np.zeros(int(d * SR))
    lub = thump(95, 48, 0.3, 1.0)
    dub = thump(115, 58, 0.25, 0.72)
    out[: len(lub)] += lub
    i = int(0.27 * SR)
    out[i:i + len(dub)] += dub[: len(out) - i]
    return lp_fft(out, 900)


def boom():
    d = 3.2
    t = t_(d)
    f = 30 + 55 * np.exp(-t / 0.18)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.9)
    hit = lp_fft(rs.randn(len(t)), 900) * np.exp(-t / 0.08) * 4
    ring = 0.06 * np.sin(2 * np.pi * 3520 * t) * np.exp(-t / 1.6) * (1 - np.exp(-t / 0.2))
    return reverb(sub + hit * 0.4 + ring, size=1.2, mix=0.3)[: int(d * SR)]


def make_sfx():
    out = os.path.join(ROOT, "assets", "sfx")
    for v in range(3):
        save(os.path.join(out, "clock_tick_%d.wav" % v), clock(True, v))
        save(os.path.join(out, "clock_tock_%d.wav" % v), clock(False, v))
    for v in range(2):
        save(os.path.join(out, "heartbeat_%d.wav" % v), heartbeat(v))
    save(os.path.join(out, "boom_0.wav"), boom())
    print("sfx -> assets/sfx: clock_tick_0-2, clock_tock_0-2, heartbeat_0-1, boom_0")


# ------------------------------------------------------------------ music


def saw(f, t, n=12):
    return sum(((-1) ** (k + 1)) * np.sin(2 * np.pi * f * k * t) / k for k in range(1, n + 1))


def make_music(clip):
    cfg = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))["music"]
    end, total = float(cfg["end"]), float(cfg.get("total", cfg["end"]))
    secs = sorted(cfg["sections"]) + [[end, "_end"]]
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)

    def window(a, b, fade_in=0.6, fade_out=0.6):
        w = np.clip((t - a) / max(fade_in, 1e-3), 0, 1) * np.clip((b - t) / max(fade_out, 1e-3), 0, 1)
        return w

    def span(name):
        for (a, nm), (b, _) in zip(secs, secs[1:]):
            if nm == name:
                yield a, b

    def put(x, at, g=1.0):
        i = int(at * SR)
        if i >= n or i + len(x) <= 0:
            return
        m = min(len(x), n - i)
        out[i:i + m] += x[:m] * g

    # low drone under everything (D + A, slowly beating), darker in the alley and the held ending
    drone = lp_fft(saw(36.71, t) * 0.5 + saw(55.0 * 1.003, t) * 0.35 + saw(73.42 * 0.997, t) * 0.3, 260)
    swell = 0.75 + 0.25 * np.sin(2 * np.pi * t / 7.3)
    out += drone * swell * 0.55 * window(0, end, 0.05, 0.02)
    # pad: D minor with an added flat sixth (Bb over D/F): tense, unresolved
    pad_notes = [146.83, 174.61, 233.08, 293.66]
    pad = sum(np.sin(2 * np.pi * f * t + i) + 0.3 * np.sin(4 * np.pi * f * t) for i, f in enumerate(pad_notes))
    pad *= 0.5 + 0.5 * np.sin(2 * np.pi * t / 5.1) ** 2
    for name, g in (("walk", 0.18), ("stare", 0.28), ("drain", 0.34), ("home", 0.38)):
        for a, b in span(name):
            out += pad * g * window(a, b, 1.2, 0.4)
    for a, b in span("alley"):                              # alley: an octave down, slow tremolo
        low = sum(np.sin(np.pi * f * t + i) for i, f in enumerate(pad_notes))
        out += low * 0.3 * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t)) * window(a, b, 0.4, 0.4)
    # eerie high beating pair (D6 / Eb6)
    hi = (np.sin(2 * np.pi * 1174.66 * t) + np.sin(2 * np.pi * 1244.51 * t)) * 0.5
    for name, g in (("stare", 0.05), ("drain", 0.07), ("alley", 0.035)):
        for a, b in span(name):
            out += hi * g * window(a, b, 1.5, 0.5)

    # pulse: soft low hits (taiko-like), every second, twice a second when draining, accelerating at home
    def hit(g=1.0):
        d = 0.5
        tt = t_(d)
        f = 48 + 60 * np.exp(-tt / 0.03)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.16)
        x += lp_fft(rs.randn(len(tt)), 400) * np.exp(-tt / 0.02) * 0.6
        return x * g

    for a, b in span("stare"):
        k = np.ceil(a)
        while k < b:
            put(hit(0.55), k)
            k += 1.0
    for a, b in span("drain"):
        k = np.ceil(a * 2) / 2
        while k < b:
            put(hit(0.6 if k % 1 == 0 else 0.4), k)
            k += 0.5
    for a, b in span("home"):
        k, step = a, 0.9
        while k < b:
            put(hit(0.55 + 0.4 * (k - a) / max(1e-3, b - a)), k)
            k += step
            step = max(0.22, step * 0.88)
        # riser into the held ending: rising tone + noise sweep
        d = b - a
        tt = t_(d)
        u = tt / d
        tone = np.sin(2 * np.pi * np.cumsum(220 + 660 * u ** 2) / SR) * u ** 2 * 0.25
        nz = hp_fft(rs.randn(len(tt)), 2000) * (u ** 3) * 0.12
        put(tone + nz, a)
    # opening: a deep clock-bell strike on frame 1
    for a, b in span("open"):
        bell = modes([146.83, 293.3, 405.4, 792.0, 1130.0], [2.4, 1.6, 1.1, 0.6, 0.35], [1.0, 0.55, 0.5, 0.3, 0.2], 4.0)
        put(reverb(bell, 1.0, 0.3)[: int(4.0 * SR)], a + 0.02, 0.9)
    # ---- story moods (any video): warm, sad, reveal, resolve; "tension" = stare
    for a, b in span("tension"):
        out += pad * 0.26 * window(a, b, 1.2, 0.5)
        k = np.ceil(a)
        while k < b:
            put(hit(0.45), k)
            k += 1.0
    maj = [146.83, 185.00, 220.00, 293.66]                 # D major: warm, safe
    warm_pad = sum(np.sin(2 * np.pi * f * t + i) + 0.25 * np.sin(4 * np.pi * f * t) for i, f in enumerate(maj))
    warm_pad *= 0.65 + 0.35 * np.sin(2 * np.pi * t / 6.3) ** 2
    arp = [293.66, 369.99, 440.0, 587.33, 440.0, 369.99]

    def pluck(f, g=1.0, d=1.6):
        x = modes([f, 2 * f, 3.01 * f], [d, d * 0.5, d * 0.3], [1.0, 0.35, 0.12], d)
        return x * g

    for name, gp, ga, step in (("warm", 0.16, 0.10, 0.5), ("resolve", 0.24, 0.14, 0.375)):
        for a, b in span(name):
            out += warm_pad * gp * window(a, b, 1.6, 1.2)
            k, j = a + 0.25, 0
            while k < b - 0.4:
                put(pluck(arp[j % len(arp)] * (2 if name == "resolve" and j % 4 == 3 else 1), ga), k)
                k += step
                j += 1
            if name == "resolve":                          # a slow lift into the ending
                d = b - a
                tt = t_(d)
                lift = sum(np.sin(2 * np.pi * f * 2 * tt) for f in maj) * np.clip(tt / max(d, 1e-3), 0, 1) * 0.06
                put(lift, a)
    mnr = [146.83, 174.61, 220.00, 261.63]                 # D minor (add C): tender, sad
    sad_pad = sum(np.sin(2 * np.pi * f * t + 0.5 * i) for i, f in enumerate(mnr))
    sad_pad *= 0.55 + 0.45 * np.sin(2 * np.pi * t / 8.0) ** 2
    melody = [440.0, 392.0, 349.23, 329.63, 293.66, 329.63, 349.23, 261.63]
    for a, b in span("sad"):
        out += sad_pad * 0.2 * window(a, b, 1.8, 1.0)
        k, j = a + 0.4, 0
        while k < b - 0.8:
            put(pluck(melody[j % len(melody)], 0.11, 2.4), k)
            k += 1.2
            j += 1
    for a, b in span("reveal"):                            # a deep hit on the reveal, then a rising swell
        put(hit(1.0), a)
        put(reverb(modes([73.42, 110.0, 146.83], [3.0, 2.0, 1.4], [1.0, 0.5, 0.3], 3.0), 1.4, 0.35)[:int(3 * SR)],
            a + 0.01, 0.6)
        out += pad * 0.3 * window(a, b, 0.3, 0.8) * np.clip((t - a) / max(b - a, 1e-3), 0, 1)
    if cfg.get("ending", "cut") == "fade":                 # a story that ends: let the music breathe out
        f = int(min(3.0, end * 0.1) * SR)
        out[int(end * SR) - f:int(end * SR)] *= np.linspace(1, 0, f) ** 1.5
        out[int(end * SR):] = 0.0
    else:
        out[int(end * SR):] = 0.0                          # sudden cut to black: the music stops dead
        f = int(0.01 * SR)
        out[int(end * SR) - f:int(end * SR)] *= np.linspace(1, 0, f)
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    save(os.path.join(clip, "audio", "music.wav"), out, peak=0.8)
    print("music -> %s (%.1f s, stops at %.2f s)" % (os.path.join(clip, "audio", "music.wav"), total, end))


if __name__ == "__main__":
    if sys.argv[1] == "sfx":
        make_sfx()
    else:
        make_music(os.path.abspath(sys.argv[2]))
