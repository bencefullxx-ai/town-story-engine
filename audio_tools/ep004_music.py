"""Episode 004 original score (The World's Most Useless Superpower). Synthesised with numpy / scipy: written for this
episode, owned by the project, free for commercial use (no samples, no third-party music).

    python audio_tools/ep004_music.py <clip_dir> [seconds]     -> <clip>/audio/music.wav (stereo 48 kHz)

Sections follow the story (times in seconds, from examples/ep004_potato/PRODUCTION_STATE.md):
    hero      0.0-11.2   upbeat heroic hook: drums, bass, brass fanfare stabs (C major, 120 bpm)
    party    11.2-16.2   warm and playful (pizzicato + glockenspiel), the family gathers
    magic    16.2-21.3   a golden swell rising, "something legendary is coming"
    stop     21.3-24.9   the build falls apart (a deflating drop) into a comic beat
    comedy   24.9-37.8   bouncy oom-pah (tuba, pizzicato, woodblock): laughing, rejected, grandma's lasers
    shop     37.8-41.0   a light funky groove in the fry restaurant
    march    41.0-48.9   a sporty competition march (snare rolls, brass)
    rival    48.9-56.3   a heavy "boss" riff for Titan
    action   56.3-72.9   driving action (16th-note bass, toms) through the challenges
    final    72.9-83.0   epic battle, a hit when the crowd goes crazy
    meteor   83.0-97.6   dark epic build (C minor, choir pad, war drums, a riser to the impact)
    triumph  97.6-102.6  the potato: a heroic comic reprise
    party2  102.6-end    the celebration anthem, faded on the last frame
"""
import os
import sys
import wave

import numpy as np
from scipy import signal

SR = 48000
BPM = 120.0
BEAT = 60.0 / BPM
rs = np.random.RandomState(404)

SECTIONS = [(0.0, "hero"), (11.2, "party"), (16.2, "magic"), (21.3, "stop"), (24.9, "comedy"), (37.8, "shop"),
            (41.0, "march"), (48.9, "rival"), (56.3, "action"), (72.9, "final"), (83.0, "meteor"),
            (97.6, "triumph"), (102.6, "party2")]
LEVEL = {"hero": 0.9, "party": 0.6, "magic": 0.75, "stop": 0.5, "comedy": 0.7, "shop": 0.6, "march": 0.8,
         "rival": 0.85, "action": 0.9, "final": 1.0, "meteor": 1.0, "triumph": 0.95, "party2": 1.0}


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def t_(d):
    return np.arange(int(d * SR)) / SR


def lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, min(fc, SR / 2 - 100), btype="low", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype="high", fs=SR, output="sos"), x)


def adsr(n, a=0.01, d=0.1, s=0.7, r=0.1):
    t = np.arange(n) / SR
    dur = n / SR
    e = np.where(t < a, t / max(a, 1e-4), np.where(t < a + d, 1 - (1 - s) * (t - a) / max(d, 1e-4), s))
    return e * np.clip((dur - t) / max(r, 1e-4), 0, 1)


# ------------------------------------------------------------------ instruments
def kick(g=1.0):
    t = t_(0.35)
    f = 50 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * g


def snare(g=1.0):
    t = t_(0.22)
    return (hp(rs.randn(len(t)), 1500) * 0.7 + np.sin(2 * np.pi * 190 * t) * 0.5) * np.exp(-t * 18) * g


def hat(g=0.3, open_=False):
    t = t_(0.25 if open_ else 0.06)
    return hp(rs.randn(len(t)), 7000) * np.exp(-t * (12 if open_ else 60)) * g


def clap(g=0.6):
    t = t_(0.2)
    x = hp(rs.randn(len(t)), 1200) * np.exp(-t * 25)
    for d in (0.008, 0.016):
        x[int(d * SR):] += hp(rs.randn(len(t) - int(d * SR)), 1200) * np.exp(-t[:len(t) - int(d * SR)] * 30) * 0.6
    return x * g


def tom(m, g=1.0, d=0.6):
    t = t_(d)
    f = hz(m) * (1 + 0.5 * np.exp(-t * 20))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * g


def wood(g=0.4):
    t = t_(0.08)
    return np.sin(2 * np.pi * 1100 * t) * np.exp(-t * 60) * g


def saw(f, d, voices=3, detune=0.006):
    t = t_(d)
    x = np.zeros(len(t))
    for v in range(voices):
        ff = f * (1 + detune * (v - (voices - 1) / 2))
        ph = (ff * t + rs.rand()) % 1.0
        x += 2 * ph - 1
    return x / voices


def brass(m, d, g=1.0, bright=2500):
    x = saw(hz(m), d, 3, 0.004)
    n = len(x)
    e = adsr(n, 0.04, 0.15, 0.75, 0.08)
    cut = 600 + bright * e
    y = np.zeros(n)                                               # a filter that opens with the envelope
    step = 960
    for i in range(0, n, step):
        seg = x[max(0, i - 200):i + step]
        f = lp(seg, float(np.mean(cut[i:i + step])))
        y[i:i + step] = f[-len(y[i:i + step]):]
    return y * e * g


def pluck(m, d=0.5, g=1.0, bright=0.6):
    t = t_(d)
    f = hz(m)
    x = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (6 + 5 * h)) for h, a in ((1, 1), (2, bright * 0.5),
                                                                                      (3, bright * 0.25)))
    return x * np.minimum(1, t / 0.003) * g


def glock(m, g=0.5):
    t = t_(1.0)
    f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t * 4) * g


def tuba(m, d=0.35, g=1.0):
    t = t_(d)
    ph = 2 * np.pi * hz(m) * t
    x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
    return lp(x, 900) * adsr(len(t), 0.02, 0.08, 0.6, 0.06) * g


def bass(m, d, g=1.0, cut=700):
    x = saw(hz(m), d, 2, 0.003) * 0.6 + np.sin(2 * np.pi * hz(m) * t_(d)) * 0.7
    return lp(x, cut) * adsr(len(x), 0.005, 0.1, 0.8, 0.04) * g


def pad(ms, d, g=1.0, cut=1800, choir=False):
    x = sum(saw(hz(m), d, 4, 0.008) for m in ms) / len(ms)
    if choir:                                                     # an "ah" choir: formant peaks
        y = np.zeros(len(x))
        for f, bw, a in ((750, 90, 1.0), (1200, 120, 0.6), (2600, 160, 0.3)):
            b, a_ = signal.iirpeak(f, f / bw, fs=SR)
            y += signal.lfilter(b, a_, x) * a
        x = y * 2.0
    return lp(x, cut) * adsr(len(x), 0.4, 0.3, 0.85, 0.5) * g


def reverb(x, size=1.0, mix=0.25):
    n = int(SR * 1.6 * size)
    t = np.arange(n) / SR
    ir = rs.randn(n) * np.exp(-t * 3.2 / size)
    ir = lp(ir, 5000)
    wet = signal.fftconvolve(x, ir)[:len(x)]
    wet *= np.sqrt(np.mean(x ** 2) + 1e-12) / (np.sqrt(np.mean(wet ** 2)) + 1e-12)
    return x * (1 - mix) + wet * mix


# ------------------------------------------------------------------ the score
def make(total):
    n = int(total * SR)
    L = np.zeros(n)          # mono bus, widened at the end

    def put(x, at, g=1.0):
        i = int(at * SR)
        if i >= n or i + len(x) <= 0:
            return
        if i < 0:
            x, i = x[-i:], 0
        m = min(len(x), n - i)
        L[i:i + m] += x[:m] * g

    bounds = SECTIONS + [(total, "_end")]

    def beats(a, b, every=1.0):
        k = 0
        t = a
        while t < b - 1e-6:
            yield k, t
            k += 1
            t = a + k * every * BEAT

    for (a, name), (b, _) in zip(bounds, bounds[1:]):
        lvl = LEVEL[name]
        if name in ("hero", "party2", "triumph"):                     # I-V-vi-IV, brass stabs, full kit
            prog = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
            for k, t in beats(a, b, 0.5):
                bar = int(k // 8) % 4
                root, ch = prog[bar]
                step = k % 8
                if step in (0, 4):
                    put(kick(1.0), t, lvl)
                if step in (2, 6):
                    put(snare(0.8), t, lvl)
                    if name != "hero":
                        put(clap(0.5), t, lvl)
                put(hat(0.18, open_=step == 7), t, lvl)
                put(bass(root - 12 if step % 2 else root, BEAT * 0.45, 0.55), t, lvl)
                if step in (0, 3, 6):                               # the fanfare stabs
                    for m in ch:
                        put(brass(m + (12 if name == "party2" else 0), BEAT * (0.9 if step == 6 else 0.4), 0.22),
                            t, lvl)
            mel = [72, 74, 76, 79, 76, 74, 72, 67] if name != "triumph" else [72, 76, 79, 84, 79, 76, 79, 84]
            for k, t in beats(a + 4 * BEAT, b, 1.0):                # a simple heroic tune on top
                put(brass(mel[k % len(mel)], BEAT * 0.9, 0.16, 3500), t, lvl)
                if name == "party2" and k % 2 == 0:
                    put(glock(mel[k % len(mel)] + 12, 0.25), t, lvl)
        elif name == "party":                                          # pizzicato + glockenspiel, gentle
            notes = [60, 64, 67, 72, 67, 64, 65, 69, 72, 69, 67, 64]
            for k, t in beats(a, b, 0.5):
                put(pluck(notes[k % len(notes)], 0.4, 0.45), t, lvl)
                if k % 4 == 0:
                    put(glock(84 + [0, 4, 7, 4][(k // 4) % 4], 0.3), t, lvl)
                    put(bass(36 + [0, 5, 7, 5][(k // 4) % 4], BEAT * 1.8, 0.35), t, lvl)
        elif name == "magic":                                          # a golden swell, faster and faster
            d = b - a
            put(pad([60, 64, 67, 71], d, 0.45, 2400) * np.linspace(0.3, 1.2, int(d * SR)), a, lvl)
            k, t = 0, a
            while t < b - 0.1:
                put(glock(79 + (k * 5) % 17, 0.22), t, lvl)
                t += max(0.08, 0.32 - 0.02 * k)
                k += 1
            for k, t in beats(b - 4 * BEAT, b, 0.25):                   # a snare roll into the reveal
                put(snare(0.25 + 0.5 * k / 16), t, lvl)
        elif name == "stop":                                           # the build deflates
            put(np.sin(2 * np.pi * np.cumsum(np.linspace(392, 130, int(0.9 * SR))) / SR) * np.exp(-t_(0.9) * 2)
                * 0.4, a + 0.6, lvl)
            for k, t in beats(a + 2.0, b, 1.0):
                put(tuba(36 if k % 2 == 0 else 43, 0.3, 0.6), t, lvl)
                put(wood(0.3), t + BEAT / 2, lvl)
        elif name == "comedy":                                         # oom-pah: tuba on 1/3, chords on 2/4
            prog = [(41, [65, 69, 72]), (36, [64, 67, 70]), (41, [65, 69, 72]), (36, [64, 67, 70])]
            mel = [72, 72, 74, 72, 77, 76, None, 72, 72, 74, 72, 79, 77, None]
            for k, t in beats(a, b, 1.0):
                root, ch = prog[(k // 4) % 4]
                if k % 2 == 0:
                    put(tuba(root if (k // 2) % 2 == 0 else root + 7, 0.3, 0.8), t, lvl)
                else:
                    for m in ch:
                        put(pluck(m, 0.25, 0.25, 0.9), t, lvl)
                    put(wood(0.25), t, lvl)
                note = mel[k % len(mel)]
                if note:
                    put(pluck(note, 0.35, 0.35, 1.0), t + 0.02, lvl)
                put(hat(0.08), t + BEAT / 2, lvl)
        elif name == "shop":                                           # light funk
            for k, t in beats(a, b, 0.5):
                step = k % 8
                if step in (0, 3, 5):
                    put(kick(0.7), t, lvl)
                if step in (2, 6):
                    put(snare(0.5), t, lvl)
                put(hat(0.12), t, lvl)
                put(bass([40, 40, 43, 45, 40, 38, 40, 43][step], BEAT * 0.4, 0.5, 900), t, lvl)
                if step in (1, 5):
                    for m in (64, 67, 71):
                        put(pluck(m, 0.2, 0.18, 1.2), t, lvl)
        elif name in ("march", "rival"):
            heavy = name == "rival"
            for k, t in beats(a, b, 0.5):
                step = k % 8
                if step in (0, 4) or (heavy and step == 3):
                    put(kick(1.0 if heavy else 0.8), t, lvl)
                put(snare(0.35 if step % 2 else 0.6), t, lvl)
                if heavy:
                    put(bass([38, 38, 41, 38, 43, 41, 38, 36][step], BEAT * 0.45, 0.7, 500), t, lvl)
                else:
                    put(bass([43, 43, 47, 50][step % 4], BEAT * 0.45, 0.5), t, lvl)
            riff = [62, 62, 65, 62, 67, 65, 62, 60] if heavy else [67, 67, 71, 74, 72, 71, 69, 67]
            for k, t in beats(a, b, 1.0):
                put(brass(riff[k % 8] - (12 if heavy else 0), BEAT * 0.85, 0.25 if heavy else 0.18,
                          1500 if heavy else 3000), t, lvl)
        elif name in ("action", "final"):
            prog = [38, 34, 36, 38] if name == "action" else [36, 32, 34, 31]
            for k, t in beats(a, b, 0.25):
                bar = int(k // 16) % 4
                step = k % 16
                put(bass(prog[bar] + (12 if step % 4 == 2 else 0), BEAT * 0.22, 0.45, 800), t, lvl)
                if step in (0, 6, 8, 11):
                    put(kick(1.0), t, lvl)
                if step in (4, 12):
                    put(snare(0.8), t, lvl)
                if step % 2 == 0:
                    put(hat(0.15), t, lvl)
                if step == 14 and bar % 2 == 1:
                    put(tom(45, 0.6), t, lvl)
                    put(tom(41, 0.6), t + BEAT / 4, lvl)
            for k, t in beats(a, b, 2.0):
                root = prog[k % 4] + 24
                put(pad([root, root + 3, root + 7], BEAT * 2, 0.22, 2200), t, lvl)
        elif name == "meteor":                                         # dark epic build to the impact
            d = b - a
            prog = [(36, [60, 63, 67]), (32, [60, 63, 68]), (39, [58, 63, 67]), (34, [58, 62, 65])]
            for k, t in beats(a, b, 4.0):
                root, ch = prog[k % 4]
                put(pad(ch, BEAT * 4, 0.4, 1600, choir=True), t, lvl)
                put(bass(root - 12, BEAT * 4, 0.6, 300), t, lvl)
            for k, t in beats(a, b - 3.0, 1.0):                         # war drums, getting busier
                put(tom(36, 0.9, 0.8), t, lvl)
                if k % 2 == 1 or t > a + d * 0.5:
                    put(tom(41, 0.5), t + BEAT / 2, lvl)
            for k, t in beats(b - 3.0, b - 0.05, 0.25):                 # the last 3 s: a 16th-note snare build
                put(snare(0.2 + 0.7 * (k / 24.0)), t, lvl)
            r = t_(3.0)
            put(np.sin(2 * np.pi * np.cumsum(np.linspace(110, 880, len(r))) / SR) * (r / 3.0) ** 2 * 0.25, b - 3.0,
                lvl)
    # the potato beat in "stop" and the impact moment: a short silence makes the joke land
    for at, dur in ((23.2, 0.55), (97.35, 0.3)):
        i, j = int(at * SR), int((at + dur) * SR)
        f = int(0.03 * SR)
        L[i:i + f] *= np.linspace(1, 0, f)
        L[i + f:j] = 0.0
    L = reverb(L, 1.0, 0.18)
    fade = int(3.0 * SR)                                               # breathe out on the last frame
    L[-fade:] *= np.linspace(1, 0, fade) ** 1.5
    d = int(0.012 * SR)                                                # a little width: a short delay on one side
    R = np.concatenate([np.zeros(d), L[:-d]]) * 0.85 + L * 0.15
    st = np.stack([L, R], 1)
    st /= (np.abs(st).max() or 1.0) / 0.8
    return st


def save(path, st):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    w = wave.open(path, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


def main(argv):
    clip = os.path.abspath(argv[0])
    total = float(argv[1]) if len(argv) > 1 else None
    if total is None:
        import json
        tm = json.load(open(os.path.join(clip, "timings.json")))
        plan = json.load(open(os.path.join(clip, "plan.json")))
        total = tm["duration"] + float(plan.get("tail", 0.0))
    st = make(total)
    out = os.path.join(clip, "audio", "music.wav")
    save(out, st)
    print("music -> %s (%.2f s, original score)" % (out, total))


if __name__ == "__main__":
    main(sys.argv[1:])
