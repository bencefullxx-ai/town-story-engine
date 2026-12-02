"""Episode 006 sound kit (In This Town, You're Not Allowed to Have Pets). Synthesised with numpy / scipy:
original, free to use, no attribution.

    python audio_tools/ep006_sounds.py            -> assets/sfx/<name>.wav (48 kHz mono)

rain            steady rain on a street (6 s, loopable)
thunder         a thunder crack and its long rolling tail (4 s)
bark_0..2       a small dog's bark (three takes: playful, alert, fierce)
whimper         a scared puppy whimpering (1.4 s)
dog_growl       a small dog's low growl (1.8 s)
drip            thick black liquid dripping onto a wooden floor (1.6 s)
creature_scream the imposter's scream: a human voice tearing into a shriek (1.8 s)
pack_barks      a whole pack of dogs barking (4 s)
shriek_crowd    many creatures shrieking in fear, far away (3 s)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep001_sounds as E  # noqa: E402

SR = E.SR
t_ = E.t_
rs = np.random.RandomState(6006)


def put(out, x, at):
    E.put(out, np.asarray(x, dtype=float), at)
    return out


def noise(d):
    return rs.randn(int(d * SR))


def env(n, a=0.01, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def rain(d=6.0):
    x = 0.5 * E.bp(noise(d), 800, 8000)
    n = int(d * SR)
    for _ in range(int(d * 900)):                                     # drops
        at = rs.randint(0, n - 600)
        L = rs.randint(120, 500)
        x[at:at + L] += E.hp(rs.randn(L), 2000) * np.exp(-np.arange(L) / (L / 5)) * rs.uniform(0.1, 0.5)
    return E.loopable(x * 0.6, 0.5)


def thunder(d=4.0):
    t = t_(d)
    crack = E.hp(noise(d), 1500) * np.exp(-t * 9) * 1.2
    roll = E.lp(noise(d), 180) * (np.exp(-t * 0.9) * (1 + 0.6 * np.sin(2 * np.pi * 1.3 * t))) * 2.2
    return E.reverb(crack + roll, 2.2, 0.4)


def bark(kind=0):
    """a small dog's bark: a short voiced burst with a falling pitch and a noisy formant."""
    f0, d, fall, rough = ((620, 0.16, 0.55, 0.3), (520, 0.2, 0.5, 0.45), (430, 0.24, 0.45, 0.7))[kind]
    out = np.zeros(int(0.7 * SR))
    for k, at in enumerate((0.0, 0.26) if kind == 2 else (0.0,)):
        t = t_(d)
        f = f0 * (1.0 - fall * (t / d) ** 0.7)
        ph = 2 * np.pi * np.cumsum(f) / SR
        src = np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph) * 0.3 + rough * E.bp(noise(d), 1000, 4000)
        v = E.formants(src, (900, 1700, 2600)) if hasattr(E, "formants") else src
        v = v * np.minimum(1, t / 0.008) * np.exp(-t / (d * 0.45))
        put(out, 0.9 * v / (np.abs(v).max() + 1e-9), at)
    return E.reverb(out, 0.6, 0.15)


def whimper(d=1.4):
    t = t_(d)
    out = np.zeros(len(t))
    for k, (at, L, f0) in enumerate(((0.0, 0.45, 1100), (0.55, 0.35, 1250), (0.95, 0.4, 1000))):
        tt = t_(L)
        f = f0 * (1 + 0.15 * np.sin(np.pi * tt / L)) * (1 - 0.2 * tt / L)
        v = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L) ** 1.5
        v += 0.15 * E.bp(rs.randn(len(tt)), 800, 3000) * np.sin(np.pi * tt / L)
        put(out, 0.5 * v, at)
    return E.reverb(out, 0.5, 0.15)


def dog_growl(d=1.8):
    t = t_(d)
    f = 95 + 10 * np.sin(2 * np.pi * 3.2 * t)
    src = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 + 0.6 * E.lp(noise(d), 25))
    x = E.bp(src, 120, 1400) + 0.3 * E.bp(noise(d), 300, 1200)
    return x * np.clip(t / 0.15, 0, 1) * np.clip((d - t) / 0.3, 0, 1) * 0.6


def drip(d=1.6):
    out = np.zeros(int(d * SR))
    for k, at in enumerate((0.0, 0.42, 0.75, 1.1, 1.3)):
        L = int(0.12 * SR)
        tt = np.arange(L) / SR
        f = 380 * (1 + 2.5 * np.exp(-tt * 40))
        v = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 30)
        put(out, 0.6 * v + 0.2 * E.lp(rs.randn(L), 900) * np.exp(-tt * 40), at)
    return E.reverb(out, 0.7, 0.2)


def creature_scream(d=1.8):
    t = t_(d)
    f = 180 + 900 * (t / d) ** 0.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    v = np.sign(np.sin(ph)) * 0.4 + np.sin(2.02 * ph) * 0.3 + np.sin(3.1 * ph) * 0.2
    v = E.bp(v + 0.5 * E.bp(noise(d), 1500, 6000) * (t / d), 200, 7000)
    v *= np.clip(t / 0.05, 0, 1) * np.clip((d - t) / 0.4, 0, 1)
    low = np.sin(2 * np.pi * np.cumsum(70 - 20 * t / d) / SR) * np.exp(-t * 1.5) * 0.6
    return E.reverb(v + low, 1.2, 0.3)


def pack_barks(d=4.0):
    out = np.zeros(int(d * SR))
    takes = [bark(0), bark(1), bark(2)]
    for _ in range(26):
        b = takes[rs.randint(0, 3)]
        g = rs.uniform(0.25, 0.7)
        put(out, b * g, rs.uniform(0.0, d - 0.6))
    return E.reverb(out, 1.4, 0.35)


def shriek_crowd(d=3.0):
    out = np.zeros(int(d * SR))
    for _ in range(9):
        s = creature_scream(rs.uniform(0.9, 1.6))
        put(out, 0.35 * s, rs.uniform(0.0, d - 1.6))
    return E.lp(E.reverb(out, 2.0, 0.5), 3500)


def main():
    os.makedirs(E.OUT, exist_ok=True)
    jobs = [("rain", rain()), ("thunder", thunder()), ("bark_0", bark(0)), ("bark_1", bark(1)), ("bark_2", bark(2)),
            ("whimper", whimper()), ("dog_growl", dog_growl()), ("drip", drip()), ("creature_scream", creature_scream()),
            ("pack_barks", pack_barks()), ("shriek_crowd", shriek_crowd())]
    for name, x in jobs:
        E.save(name, x)
    print("Episode 006 sounds written to", E.OUT)


if __name__ == "__main__":
    main()
