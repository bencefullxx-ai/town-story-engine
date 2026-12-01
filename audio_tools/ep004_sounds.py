"""Episode 004 sound kit (The World's Most Useless Superpower: bright superhero comedy). Synthesised with numpy /
scipy: original, free to use, no attribution.

    python audio_tools/ep004_sounds.py            -> assets/sfx/<name>.wav (48 kHz mono)

power_up        a golden power awakening: a rising shimmer chord with sparkling bells (1.8 s)
potato_poof     the cartoon transformation: a round "bloop" that drops in pitch, a soft puff, a tiny boing
potato_poof_big the same, enormous: a deep bloop, a big puff, a low thud, sparkles (the meteor / the arena floor)
teleport        a quick sci-fi "zwip" out and back in
fly_by          a superhero flying past: a doppler whoosh with wind
laser           a laser beam: a buzzing zap that holds and stops (1.2 s)
laugh_family    a few people laughing ("ha ha ha", adults and a child)
laugh_crowd     a whole crowd laughing
sizzle          fries in hot oil (3 s, loopable)
fire_crackle    a burning building: low roar and crackles (4 s, loopable)
rubble_crash    a concrete wall smashed: crack, crumble, debris falling
slide_whistle   the comedy slip: a slide whistle up and straight down
meteor_roar     a burning meteor: a deep, growing roar with crackles (5 s)
riser           tension before the impact: noise and a tone rising for 3 s, cut at the top
party_horn      a party horn blowout with a confetti pop
fireworks       three firework pops and crackles
time_stop       time freezing: a reversed whoosh into a frozen "tink"
countdown_beep  one short countdown beep
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep001_sounds as E  # noqa: E402

SR = E.SR
t_ = E.t_
rs = np.random.RandomState(4004)


def env(n, a=0.01, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def glide(f0, f1, d, curve=1.0):
    t = t_(d)
    f = f0 + (f1 - f0) * (t / d) ** curve
    return 2 * np.pi * np.cumsum(f) / SR


def bell(f, d=1.2, g=1.0):
    t = t_(d)
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * (2.5 + 1.5 * m)) for m, a in ((1, 1), (2.76, 0.4), (5.4, 0.2)))
    return x * g * np.minimum(1, t / 0.002)


def power_up(d=1.8):
    t = t_(d)
    out = np.zeros(len(t))
    for k, base in enumerate((220.0, 277.18, 329.63, 440.0)):        # A major, sweeping up an octave
        ph = glide(base, base * 2, d, 0.8)
        out += (np.sin(ph) + 0.3 * np.sin(2 * ph + k)) * (0.25 + 0.75 * (t / d))
    out *= np.minimum(1, (d - t) / 0.25) * np.minimum(1, t / 0.3)
    shimmer = E.bp(rs.randn(len(t)), 5000, 11000) * (t / d) ** 2 * 0.5
    for k in range(14):                                                # sparkling bells climbing
        at = 0.1 + k * (d - 0.4) / 14
        E.put(out, bell(1200 + 140 * k + rs.uniform(-40, 40), 0.6, 0.35), at)
    return E.reverb(out * 0.6 + shimmer, size=1.2, mix=0.3)


def potato_poof(big=False):
    d = 1.6 if big else 0.8
    out = np.zeros(int(d * SR))
    bd = 0.5 if big else 0.22                                          # the round bloop
    ph = glide(520 if not big else 300, 120 if not big else 55, bd, 0.6)
    bl = np.sin(ph) * env(len(ph), 0.004, bd * 0.6)
    E.put(out, bl, 0.0)
    n = int((0.9 if big else 0.45) * SR)                               # the puff of smoke
    puff = E.lp(rs.randn(n), 1800 if not big else 900) * env(n, 0.01, 0.15 if not big else 0.35) * 0.8
    E.put(out, puff, 0.02)
    if big:
        th = np.sin(2 * np.pi * 48 * t_(0.8)) * env(int(0.8 * SR), 0.005, 0.3) * 1.2
        E.put(out, th, 0.05)
        for k in range(8):
            E.put(out, bell(1500 + 220 * k, 0.5, 0.18), 0.25 + 0.06 * k)
    else:                                                              # a tiny comic boing
        ph2 = 2 * np.pi * np.cumsum(330 + 60 * np.sin(2 * np.pi * 14 * t_(0.35))) / SR
        E.put(out, np.sin(ph2) * env(len(ph2), 0.005, 0.12) * 0.35, 0.18)
    return E.reverb(out, size=0.8 if not big else 1.6, mix=0.2 if not big else 0.3)


def teleport():
    d = 0.6
    out = np.zeros(int(d * SR))
    a = np.sin(glide(2400, 300, 0.22, 0.5)) * env(int(0.22 * SR), 0.002, 0.12)
    b = np.sin(glide(300, 2600, 0.22, 2.0)) * env(int(0.22 * SR), 0.05, 0.2)
    E.put(out, a, 0.0)
    E.put(out, b, 0.3)
    fl = E.bp(rs.randn(len(out)), 3000, 9000) * 0.15 * np.abs(np.sin(2 * np.pi * 30 * t_(d)))
    return E.reverb(out + fl, size=0.7, mix=0.25)


def fly_by(d=1.4):
    t = t_(d)
    n = rs.randn(len(t))
    centre = 0.55 * d
    g = np.exp(-((t - centre) / (0.25 * d)) ** 2)
    hi = E.bp(n, 900, 4000) * g
    lo = E.lp(rs.randn(len(t)), 400) * g * 0.8
    tone = np.sin(glide(180, 110, d)) * g * 0.15                       # a slight doppler drop
    return hi * 0.7 + lo + tone


def laser(d=1.2):
    t = t_(d)
    f = 1150 + 40 * np.sin(2 * np.pi * 9 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    x = 0.5 * saw + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(4.02 * ph)
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 60 * t)
    zap = np.sin(glide(3200, 900, 0.08)) * env(int(0.08 * SR), 0.001, 0.05)
    x[:len(zap)] += zap * 1.5
    x *= np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.06)
    return E.lp(x, 6000) * 0.7


def _ha(f0, n_ha=4, rate=5.2, child=False, seed=0, d=None):
    """one person laughing: 'ha ha ha ha', pitch stepping down."""
    r = np.random.RandomState(seed)
    d = d or (n_ha / rate + 0.4)
    out = np.zeros(int(d * SR))
    for k in range(n_ha):
        dur = 0.13 + r.uniform(-0.02, 0.03)
        f = f0 * (1.12 - 0.05 * k) * (1 + 0.04 * np.sin(np.linspace(0, 3, int(dur * SR))))
        src = E.glottal(f) if hasattr(E, "glottal") else np.sin(2 * np.pi * np.cumsum(f) / SR)
        voc = E.formants(src, (850, 1350, 2600) if not child else (1000, 1600, 3000), child=child)
        breath = E.bp(r.randn(len(voc)), 900, 3500) * 0.25
        e_ = np.sin(np.linspace(0, np.pi, len(voc))) ** 0.7
        h = E.hp(r.randn(int(0.035 * SR)), 1500) * 0.35 * np.linspace(1, 0, int(0.035 * SR))
        at = k / rate + r.uniform(-0.01, 0.01)
        E.put(out, h, at)
        E.put(out, (voc + breath) * e_, at + 0.03)
    return out


def laugh(voices=4, d=2.4, seed=7):
    r = np.random.RandomState(seed)
    out = np.zeros(int(d * SR))
    for v in range(voices):
        child = v % 4 == 3
        f0 = (r.uniform(105, 140) if v % 2 == 0 else r.uniform(185, 240)) if not child else r.uniform(280, 330)
        x = _ha(f0, n_ha=r.randint(4, 8), rate=r.uniform(4.6, 6.0), child=child, seed=seed + v)
        x /= (np.abs(x).max() or 1.0)
        E.put(out, x * r.uniform(0.5, 1.0), r.uniform(0.0, 0.35))
    return E.reverb(out, size=0.9 if voices < 8 else 1.6, mix=0.22)


def sizzle(d=3.0):
    t = t_(d)
    base = E.bp(rs.randn(len(t)), 2500, 9000) * 0.35
    pops = np.zeros(len(t))
    for k in range(int(d * 45)):
        i = rs.randint(0, len(t) - 200)
        pops[i:i + 120] += rs.uniform(-1, 1) * np.exp(-np.arange(120) / 18.0)
    x = base * (0.7 + 0.3 * np.sin(2 * np.pi * 0.7 * t)) + E.hp(pops, 1500) * 0.6
    return E.loopable(x) if hasattr(E, "loopable") else x


def fire_crackle(d=4.0):
    t = t_(d)
    roar = E.lp(rs.randn(len(t)), 260) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.9 * t)) * 1.6
    cr = np.zeros(len(t))
    for k in range(int(d * 22)):
        i = rs.randint(0, len(t) - 600)
        L = rs.randint(80, 600)
        cr[i:i + L] += rs.uniform(-1, 1) * np.exp(-np.arange(L) / (L / 5.0))
    x = roar + E.bp(cr, 800, 6000) * 0.9
    return E.loopable(x) if hasattr(E, "loopable") else x


def rubble_crash():
    d = 1.8
    out = np.zeros(int(d * SR))
    crack = E.bp(rs.randn(int(0.08 * SR)), 600, 7000) * env(int(0.08 * SR), 0.001, 0.02) * 1.5
    E.put(out, crack, 0.0)
    th = np.sin(2 * np.pi * 62 * t_(0.6)) * env(int(0.6 * SR), 0.002, 0.18) * 1.2
    E.put(out, th, 0.01)
    for k in range(40):                                                 # chunks and gravel landing
        L = int(rs.uniform(0.02, 0.09) * SR)
        ch = E.bp(rs.randn(L), rs.uniform(300, 900), rs.uniform(2000, 6000)) * env(L, 0.001, 0.02)
        E.put(out, ch * rs.uniform(0.2, 0.8), 0.05 + rs.uniform(0, 1.3) ** 1.6)
    dust = E.lp(rs.randn(len(out)), 700) * env(len(out), 0.05, 0.6) * 0.35
    return E.reverb(out + dust, size=1.2, mix=0.25)


def slide_whistle():
    d = 1.1
    t = t_(d)
    f = np.where(t < 0.35, 600 + 900 * (t / 0.35), 1500 - 1250 * np.clip((t - 0.35) / 0.6, 0, 1) ** 0.8)
    f *= 1 + 0.015 * np.sin(2 * np.pi * 6 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.12 * np.sin(2 * ph) + E.bp(rs.randn(len(t)), 1000, 4000) * 0.05
    x *= np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)
    return x * 0.7


def meteor_roar(d=5.0):
    t = t_(d)
    grow = np.clip(t / (0.8 * d), 0, 1) ** 1.3
    low = E.lp(rs.randn(len(t)), 160) * 2.2
    mid = E.bp(rs.randn(len(t)), 300, 1600) * 0.6
    rumble = np.sin(2 * np.pi * (38 + 6 * np.sin(2 * np.pi * 0.3 * t)) * t) * 0.6
    cr = np.zeros(len(t))
    for k in range(int(d * 14)):
        i = rs.randint(0, len(t) - 800)
        L = rs.randint(200, 800)
        cr[i:i + L] += rs.uniform(-1, 1) * np.exp(-np.arange(L) / (L / 4.0))
    x = (low + mid + rumble + E.bp(cr, 700, 5000) * 0.5) * (0.25 + 0.75 * grow)
    x *= np.minimum(1, (d - t) / 0.4)
    return x


def riser(d=3.0):
    t = t_(d)
    g = (t / d) ** 2
    noise = E.bp(rs.randn(len(t)), 800, 8000) * g * 0.5
    tone = np.sin(glide(110, 880, d, 2.0)) * g * 0.5 + np.sin(glide(165, 1320, d, 2.0)) * g * 0.25
    x = noise + tone
    x[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return x


def party_horn():
    d = 1.3
    out = np.zeros(int(d * SR))
    t = t_(0.9)
    f = 420 + 40 * (t / 0.9)
    ph = 2 * np.pi * np.cumsum(f) / SR
    sq = np.sign(np.sin(ph)) * 0.4 + np.sin(2 * ph) * 0.2
    horn = E.bp(sq, 300, 3000) * np.minimum(1, t / 0.03) * np.minimum(1, (0.9 - t) / 0.05)
    E.put(out, horn, 0.0)
    pop = E.hp(rs.randn(int(0.05 * SR)), 800) * env(int(0.05 * SR), 0.001, 0.01) * 1.6
    E.put(out, pop, 0.85)
    for k in range(25):                                                 # confetti flutter
        L = int(0.01 * SR)
        E.put(out, E.hp(rs.randn(L), 4000) * rs.uniform(0.05, 0.2), 0.9 + rs.uniform(0, 0.35))
    return out


def fireworks():
    d = 3.0
    out = np.zeros(int(d * SR))
    for k, at in enumerate((0.0, 0.8, 1.5)):
        boom = np.sin(2 * np.pi * 70 * t_(0.5)) * env(int(0.5 * SR), 0.002, 0.12) + \
            E.lp(rs.randn(int(0.5 * SR)), 1200) * env(int(0.5 * SR), 0.002, 0.08)
        E.put(out, boom, at)
        for j in range(50):
            L = int(0.006 * SR)
            E.put(out, E.hp(rs.randn(L), 3000) * rs.uniform(0.1, 0.4), at + 0.15 + rs.uniform(0, 0.9))
    return E.reverb(out, size=2.0, mix=0.35)


def time_stop():
    d = 1.2
    out = np.zeros(int(d * SR))
    n = int(0.7 * SR)
    w = E.bp(rs.randn(n), 600, 5000) * (np.arange(n) / n) ** 2.5         # a reversed whoosh
    E.put(out, w, 0.0)
    E.put(out, bell(2100, 1.0, 1.0) + bell(3150, 1.0, 0.5), 0.7)        # the frozen "tink"
    return E.reverb(out, size=1.5, mix=0.35)


def countdown_beep():
    t = t_(0.18)
    return np.sin(2 * np.pi * 988 * t) * np.minimum(1, t / 0.004) * np.minimum(1, (0.18 - t) / 0.02) * 0.6


def main():
    os.makedirs(E.OUT, exist_ok=True)
    E.save("power_up", power_up())
    E.save("potato_poof", potato_poof())
    E.save("potato_poof_big", potato_poof(big=True))
    E.save("teleport", teleport())
    E.save("fly_by", fly_by())
    E.save("laser", laser())
    E.save("laugh_family", laugh(4, 2.4, 7))
    E.save("laugh_crowd", laugh(12, 3.2, 21))
    E.save("sizzle", sizzle())
    E.save("fire_crackle", fire_crackle())
    E.save("rubble_crash", rubble_crash())
    E.save("slide_whistle", slide_whistle())
    E.save("meteor_roar", meteor_roar())
    E.save("riser", riser())
    E.save("party_horn", party_horn())
    E.save("fireworks", fireworks())
    E.save("time_stop", time_stop())
    E.save("countdown_beep", countdown_beep())
    print("Episode 004 sounds written to", E.OUT)


if __name__ == "__main__":
    main()
