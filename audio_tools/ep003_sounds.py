"""Episode 003 sound kit (Never Look at the Moon After Midnight). Synthesised with numpy / scipy: original, free to
use, no attribution.

    python audio_tools/ep003_sounds.py            -> assets/sfx/<name>.wav (48 kHz mono)

town_siren      the town's emergency air-raid siren: slow rise, a long wail, fall (8 s, echoing over the roofs)
town_siren_far  the same far away, behind walls
phone_buzz      a phone vibrating on a hard surface (three buzzes)
curtain_swish   curtains pulled shut
door_slam       a front door slammed
scream_far      distant screams across the town
moon_crack      a gigantic crack: a deep split, stone-like crackles, debris and a sub-bass drop
moon_rumble     a deep, slow, shaking rumble (something moving inside)
moon_blink      a soft, low "whum" (the moon blinking)
eyes_open       a wet, slow, creaking open (two enormous eyes)
whoosh_deep     a heavy transition whoosh into a flashback
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep001_sounds as E  # noqa: E402

SR = E.SR
t_ = E.t_
rs = np.random.RandomState(3003)


def env(n, a=0.01, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def town_siren(d=8.0, far=False):
    t = t_(d)
    rise = np.clip(t / 2.2, 0, 1)
    fall = np.clip((d - t) / 2.0, 0, 1)
    f = 180 + 520 * np.minimum(rise, fall) ** 0.8 + 12 * np.sin(2 * np.pi * 0.35 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.18 * np.sin(5 * ph)
    x *= 0.3 + 0.7 * np.minimum(1, t / 0.6)
    x *= np.minimum(1, (d - t) / 0.5)
    x = E.lp(x, 2600 if not far else 1100)
    out = E.reverb(x, size=2.2, mix=0.45 if not far else 0.6)
    if far:
        out = E.lp(out, 900) * 0.7
    return out


def phone_buzz():
    out = np.zeros(int(2.2 * SR))
    for k in range(3):
        n = int(0.42 * SR)
        t = np.arange(n) / SR
        m = np.sin(2 * np.pi * 165 * t) * (1 + 0.6 * np.sign(np.sin(2 * np.pi * 330 * t)))
        rattle = E.bp(rs.randn(n), 1800, 5000) * 0.25 * (np.sin(2 * np.pi * 82 * t) > 0.6)
        x = (m * 0.6 + rattle) * np.minimum(1, t / 0.02) * np.minimum(1, (0.42 - t) / 0.03)
        E.put(out, x, k * 0.68)
    return out


def curtain_swish():
    n = int(0.75 * SR)
    t = np.arange(n) / SR
    x = E.bp(rs.randn(n), 600, 4500) * np.sin(np.pi * t / 0.75) ** 1.5
    rings = sum(E.bp(rs.randn(int(0.04 * SR)), 2500, 7000) * env(int(0.04 * SR), 0.001, 0.01) for _ in range(1))
    out = x * 0.8
    for k in range(6):
        E.put(out, rings * 0.3, 0.05 + k * 0.1)
    return out


def door_slam():
    out = np.zeros(int(1.4 * SR))
    th = np.sin(2 * np.pi * np.cumsum(95 * np.exp(-t_(0.4) * 9) + 48) / SR) * env(int(0.4 * SR), 0.001, 0.12)
    E.put(out, th * 1.2, 0.0)
    E.put(out, E.bp(rs.randn(int(0.12 * SR)), 300, 3000) * env(int(0.12 * SR), 0.0005, 0.03) * 0.6, 0.0)
    E.put(out, E.metal_hit((1400, 2100, 3300), decay=0.04, g=0.25), 0.05)
    return E.reverb(out, size=0.8, mix=0.25)


def scream_far(d=3.0, seed=5):
    r = np.random.RandomState(seed)
    out = np.zeros(int(d * SR) + SR)
    for v in range(7):
        dur = r.uniform(0.6, 1.3)
        t = t_(dur)
        f0 = r.uniform(420, 720) * (1 + 0.25 * np.sin(np.pi * t / dur)) * (1 + 0.03 * np.sin(2 * np.pi * 7 * t))
        y = E.formants(E.glottal(f0), [850, 1300, 2900], child=v % 2 == 0)
        y = y * np.sin(np.pi * t / dur) ** 0.7
        E.put(out, y * r.uniform(0.3, 1.0), r.uniform(0, d - dur * 0.8))
    out = E.lp(out, 2400)
    return E.reverb(out[:int(d * SR)], size=2.4, mix=0.6) * 0.8


def moon_crack():
    d = 4.0
    out = np.zeros(int(d * SR))
    split = E.bp(rs.randn(int(0.5 * SR)), 200, 5000) * env(int(0.5 * SR), 0.001, 0.12) * 1.4
    E.put(out, split, 0.0)
    for k in range(26):                                              # crackles running along the crack
        tt = 0.05 + (k / 26.0) ** 0.7 * 1.6 + rs.uniform(0, 0.03)
        c = E.bp(rs.randn(int(0.05 * SR)), 800, 6000) * env(int(0.05 * SR), 0.0005, 0.012)
        E.put(out, c * rs.uniform(0.3, 0.9), tt)
    sub = np.sin(2 * np.pi * np.cumsum(55 * np.exp(-t_(3.0) * 0.6) + 22) / SR) * env(int(3.0 * SR), 0.02, 1.4)
    E.put(out, sub * 1.3, 0.02)
    E.put(out, E.lp(rs.randn(int(2.5 * SR)), 300) * env(int(2.5 * SR), 0.2, 0.9) * 0.6, 0.3)   # debris rumble
    return E.reverb(out, size=2.0, mix=0.35)


def moon_rumble(d=5.0):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = E.lp(rs.randn(n), 140) * 3.0
    x += 0.6 * np.sin(2 * np.pi * 31 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t))
    x *= np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 1.0)
    for k in range(4):                                               # heavy shifts inside
        E.put(x, np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t_(0.6) * 5) + 30) / SR) * env(int(0.6 * SR), 0.01, 0.2),
              0.6 + k * 1.1)
    return x


def moon_blink():
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(140 - 80 * t / 0.6) / SR) * np.sin(np.pi * t / 0.6) ** 2


def eyes_open():
    d = 1.6
    n = int(d * SR)
    t = np.arange(n) / SR
    creak = E.bp(rs.randn(n), 300, 1400) * (0.4 + 0.6 * (np.sin(2 * np.pi * 23 * t) > 0.3)) * np.sin(np.pi * t / d)
    wet = E.lp(rs.randn(n), 900) * np.sin(np.pi * t / d) ** 3 * 0.5
    low = np.sin(2 * np.pi * np.cumsum(60 + 30 * t / d) / SR) * np.sin(np.pi * t / d) * 0.8
    return E.reverb(creak * 0.6 + wet + low, size=1.2, mix=0.3)


def whoosh_deep():
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    x = E.bp(rs.randn(n), 120, 1800) * np.sin(np.pi * t / 1.1) ** 2
    x += np.sin(2 * np.pi * np.cumsum(90 - 50 * t) / SR) * np.sin(np.pi * t / 1.1) * 0.6
    return E.reverb(x, size=1.0, mix=0.3)


def main():
    os.makedirs(E.OUT, exist_ok=True)
    E.save("town_siren", town_siren())
    E.save("town_siren_far", town_siren(far=True))
    E.save("phone_buzz", phone_buzz())
    E.save("curtain_swish", curtain_swish())
    E.save("door_slam", door_slam())
    E.save("scream_far", scream_far())
    E.save("moon_crack", moon_crack())
    E.save("moon_rumble", moon_rumble())
    E.save("moon_blink", moon_blink())
    E.save("eyes_open", eyes_open())
    E.save("whoosh_deep", whoosh_deep())
    print("Episode 003 sounds written to", E.OUT)


if __name__ == "__main__":
    main()
