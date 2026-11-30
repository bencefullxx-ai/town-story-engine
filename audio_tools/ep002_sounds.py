"""Episode 002 sound kit (Every Step Costs $1): money, comedy and town effects. Synthesised with numpy / scipy:
original, free to use, no attribution.

    python audio_tools/ep002_sounds.py            -> assets/sfx/<name>.wav (48 kHz mono)

coin_up_0..3     a bright two-note coin "ding" (money earned: every paid-for step, payouts)
coin_down_0..3   a short falling "bloop" (money lost: every step that costs)
cash_register    ka-ching: bell + drawer
coin_jingle      a handful of coins clinking (bursts, coin rain)
skate_roll       skateboard wheels rolling on a sidewalk (+ joint clacks)
rip              fabric tearing (the backpack breaks)
book_thuds       books falling on the ground one after another
cheer            a crowd cheering "yay!"
sad_trombone     wah-wah-wah-waaah (comedy fail)
boing_big        a springy jump
whistle          a police whistle
idea             a bright "ding!" (an idea)
stamp            a rubber stamp thump (SOLD)
gasp_crowd       a crowd gasping
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep001_sounds as E  # noqa: E402

SR = E.SR
t_ = E.t_
rs = np.random.RandomState(2002)


def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def tone(f, dur, decay, harm=(1.0, 0.4, 0.15), det=1.0):
    t = t_(dur)
    x = sum(h * np.sin(2 * np.pi * f * (k + 1) * det * t) for k, h in enumerate(harm))
    return x * env(len(t), 0.001, decay)


def coin_up(k):
    f = [1318.5, 1396.9, 1244.5, 1480.0][k]
    a = tone(f, 0.09, 0.05, (1.0, 0.5, 0.25, 0.1))
    b = tone(f * 1.335, 0.32, 0.12, (1.0, 0.45, 0.2, 0.08))
    out = np.zeros(int(0.42 * SR))
    E.put(out, a, 0.0)
    E.put(out, b, 0.07)
    return E.reverb(out, size=0.3, mix=0.12)


def coin_down(k):
    d = 0.22
    t = t_(d)
    f0 = [620, 580, 660, 600][k]
    f = f0 * np.exp(-t * 6.5)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * np.sin(2 * np.pi * np.cumsum(2 * f) / SR)
    return x * env(len(t), 0.003, 0.09) * (1 - t / d)


def cash_register():
    out = np.zeros(int(1.4 * SR))
    E.put(out, E.bp(rs.randn(int(0.12 * SR)) * env(int(0.12 * SR), 0.001, 0.04), 1500, 6000) * 0.5, 0.0)
    E.put(out, E.metal_hit((1200, 1850, 2700, 3900), decay=0.08, g=0.5), 0.02)
    E.put(out, tone(2093, 0.9, 0.35, (1.0, 0.6, 0.3, 0.15)) * 0.9, 0.16)          # ding
    E.put(out, tone(2637, 0.9, 0.3, (1.0, 0.5, 0.2)) * 0.6, 0.16)
    dr = E.bp(rs.randn(int(0.35 * SR)), 300, 2500) * env(int(0.35 * SR), 0.01, 0.15)
    E.put(out, dr * 0.5, 0.45)                                                   # the drawer
    return E.reverb(out, size=0.5, mix=0.15)


def coin_jingle(n=14, d=1.1, seed=4):
    r = np.random.RandomState(seed)
    out = np.zeros(int(d * SR) + SR // 2)
    for i in range(n):
        f = r.uniform(2400, 5200)
        x = sum(h * np.sin(2 * np.pi * f * m * np.arange(int(0.12 * SR)) / SR) for m, h in ((1, 1), (1.47, 0.5), (2.1, 0.3)))
        E.put(out, x * env(len(x), 0.0005, 0.03) * r.uniform(0.3, 1.0), r.uniform(0, d))
    return E.reverb(out, size=0.35, mix=0.12)


def skate_roll(d=4.0):
    n = int(d * SR)
    x = E.lp(rs.randn(n), 420) * 1.4 + E.bp(rs.randn(n), 900, 2400) * 0.15
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 7.3 * np.arange(n) / SR)
    out = x * np.minimum(1, np.arange(n) / (0.1 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.3 * SR))
    for k in range(int(d / 0.55)):                                             # sidewalk joints
        c = E.bp(rs.randn(int(0.05 * SR)), 300, 1800) * env(int(0.05 * SR), 0.001, 0.015)
        E.put(out, c * 1.5, 0.3 + k * 0.55)
    return out


def rip(d=0.55):
    n = int(d * SR)
    x = rs.randn(n)
    am = (rs.rand(n) > 0.82).astype(float)
    am = np.convolve(am, np.ones(60) / 60, "same")
    x = E.bp(x * (0.4 + am * 3), 800, 6000) * np.sin(np.pi * np.arange(n) / n) ** 0.5
    return x


def book_thuds(n=6, seed=3):
    r = np.random.RandomState(seed)
    out = np.zeros(int(1.6 * SR))
    for i in range(n):
        th = np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t_(0.18) * 12) + 70) / SR) * env(int(0.18 * SR), 0.001, 0.05)
        sl = E.bp(r.randn(int(0.08 * SR)), 1500, 5000) * env(int(0.08 * SR), 0.001, 0.02) * 0.3
        tt = 0.05 + i * r.uniform(0.09, 0.2)
        E.put(out, th * r.uniform(0.6, 1.0), tt)
        E.put(out, sl, tt)
    return out


def cheer(d=2.4, seed=7):
    r = np.random.RandomState(seed)
    out = np.zeros(int(d * SR) + SR)
    for v in range(16):
        f0 = r.uniform(170, 420)
        dur = r.uniform(0.7, 1.5)
        t = t_(dur)
        contour = f0 * (1 + 0.35 * np.sin(np.pi * t / dur)) * (1 + 0.02 * np.sin(2 * np.pi * 6 * t))
        src = E.glottal(contour)
        y = E.formants(src, [700, 1200, 2600] if v % 2 else [600, 1700, 2500], child=v % 3 == 0)
        y = y * np.sin(np.pi * t / dur) ** 0.6
        E.put(out, y * r.uniform(0.4, 1.0), r.uniform(0, d - dur * 0.7))
    out += E.bp(r.randn(len(out)), 600, 4000) * 0.04 * np.sin(np.pi * np.arange(len(out)) / len(out))
    for i in range(10):                                                         # claps
        c = E.bp(r.randn(int(0.03 * SR)), 900, 3500) * env(int(0.03 * SR), 0.0005, 0.008)
        E.put(out, c * 0.6, r.uniform(0.2, d))
    return E.reverb(out[:int(d * SR)], size=0.6, mix=0.2)


def sad_trombone():
    out = np.zeros(int(2.6 * SR))
    notes = [(293.7, 0.42), (277.2, 0.42), (261.6, 0.42), (246.9, 1.1)]
    tt = 0.0
    for k, (f, d) in enumerate(notes):
        t = t_(d)
        vib = 1 + (0.025 * np.sin(2 * np.pi * 5.5 * t) * (t / d) if k == 3 else 0)
        ff = f * vib * (1 - 0.04 * (t / d) if k == 3 else 1)
        ph = 2 * np.pi * np.cumsum(ff) / SR
        x = sum(h * np.sin(ph * (m + 1)) for m, h in enumerate((1.0, 0.8, 0.6, 0.45, 0.3, 0.2)))
        x = E.lp(x, 2200) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.06)
        E.put(out, x, tt)
        tt += d + 0.03
    return E.reverb(out, size=0.4, mix=0.15)


def boing_big():
    d = 0.6
    t = t_(d)
    f = 160 + 380 * np.abs(np.sin(2 * np.pi * 9 * t)) * np.exp(-t * 2.5)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.003, 0.25)


def whistle(d=0.9):
    t = t_(d)
    f = 2900 + 120 * np.sign(np.sin(2 * np.pi * 26 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.8 + E.bp(rs.randn(len(t)), 2500, 4000) * 0.15
    return x * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05)


def idea():
    out = np.zeros(int(1.0 * SR))
    E.put(out, tone(1568, 0.8, 0.3, (1, 0.4, 0.1)), 0.0)
    E.put(out, tone(2349, 0.8, 0.3, (1, 0.3)), 0.06)
    return E.reverb(out, size=0.4, mix=0.18)


def stamp():
    th = np.sin(2 * np.pi * np.cumsum(110 * np.exp(-t_(0.3) * 10) + 55) / SR) * env(int(0.3 * SR), 0.001, 0.08)
    sl = E.bp(rs.randn(int(0.06 * SR)), 400, 3000) * env(int(0.06 * SR), 0.0005, 0.02)
    out = np.zeros(int(0.4 * SR))
    E.put(out, th, 0.0)
    E.put(out, sl * 0.6, 0.0)
    return out


def gasp_crowd(seed=11):
    r = np.random.RandomState(seed)
    out = np.zeros(int(1.2 * SR))
    for v in range(10):
        n = int(r.uniform(0.25, 0.45) * SR)
        x = E.bp(r.randn(n), r.uniform(700, 1100), r.uniform(2200, 3600)) * np.sin(np.pi * np.arange(n) / n) ** 2
        E.put(out, x * r.uniform(0.5, 1.0), r.uniform(0, 0.12))
    return E.reverb(out, size=0.5, mix=0.2)


def main():
    os.makedirs(E.OUT, exist_ok=True)
    for k in range(4):
        E.save("coin_up_%d" % k, coin_up(k), peak=0.8)
        E.save("coin_down_%d" % k, coin_down(k), peak=0.75)
    E.save("cash_register", cash_register())
    E.save("coin_jingle", coin_jingle())
    E.save("skate_roll", skate_roll())
    E.save("rip", rip())
    E.save("book_thuds", book_thuds())
    E.save("cheer", cheer())
    E.save("sad_trombone", sad_trombone())
    E.save("boing_big", boing_big())
    E.save("whistle", whistle())
    E.save("idea", idea())
    E.save("stamp", stamp())
    E.save("gasp_crowd", gasp_crowd())
    print("Episode 002 sounds written to", E.OUT)


if __name__ == "__main__":
    main()
