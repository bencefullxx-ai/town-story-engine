"""Episode 005 sound kit (Everyone Had 10 Minutes of Oxygen Left: sci-fi survival thriller with a creature).
Synthesised with numpy / scipy: original, free to use, no attribution.

    python audio_tools/ep005_sounds.py            -> assets/sfx/<name>.wav (48 kHz mono)

power_down      the city's power dying: a heavy breaker thunk, a sinking electric hum, sparks (2.8 s)
klaxon          an emergency alarm: a two-tone industrial horn, 2 cycles (2.4 s, loopable)
car_crash       two cars colliding: a deep thump, crunching metal, glass shattering, debris (2.0 s)
spark           an electrical failure: crackling zaps (0.8 s)
relay_on        emergency lights coming on: heavy relays clunking one after another with a hum (1.8 s)
giant_breath    something enormous breathing in and out, slow and deep (4.2 s)
wall_scrape     something heavy dragging behind a wall: a low scrape and two thumps (2.6 s)
pipe_groan      old pipes groaning under pressure (3.0 s)
eye_open        the giant eye opening: a wet slide over a sub-bass swell (2.0 s)
quake           the chamber shaking: a deep rumble, rattling metal and falling grit (3.5 s)
machine_start   the oxygen engine restarting: an electric surge and turbines spinning up to a roar (3.2 s)
steam_hiss      a burst of steam from a pipe (1.6 s)
hit_black       the cut to black: a huge low impact with a long dark tail (3.0 s)
message_ping    a phone message arriving: two soft rising tones (0.6 s)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep001_sounds as E  # noqa: E402

SR = E.SR
t_ = E.t_
rs = np.random.RandomState(5005)


def put(out, x, at):
    """x mixed into out at `at` seconds (returns out)."""
    E.put(out, np.asarray(x, dtype=float), at)
    return out


def noise(d):
    return rs.randn(int(d * SR))


def env(n, a=0.01, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def glide(f0, f1, d, curve=1.0):
    t = t_(d)
    f = f0 + (f1 - f0) * (t / d) ** curve
    return 2 * np.pi * np.cumsum(f) / SR


def thunk(d=0.6, f=55.0, g=1.0):
    t = t_(d)
    x = np.sin(glide(f * 2.2, f, d, 0.3)) * np.exp(-t * 7) + 0.4 * E.lp(noise(d), 400) * np.exp(-t * 30)
    return x * g


def crackle(d, rate=40.0, g=1.0):
    n = int(d * SR)
    out = np.zeros(n)
    for _ in range(int(d * rate)):
        at = rs.randint(0, max(1, n - 2400))
        L = rs.randint(200, 2400)
        out[at:at + L] += E.hp(rs.randn(L), 2500) * np.exp(-np.arange(L) / (L / 4)) * rs.uniform(0.3, 1.0)
    return out * g


def power_down(d=2.8):
    t = t_(d)
    out = thunk(0.8, 48.0, 1.0)
    out = np.pad(out, (0, len(t) - len(out)))
    f = 120.0 * np.exp(-t * 1.1) + 18.0                              # the hum sinks
    hum = sum(a * np.sin(2 * np.pi * np.cumsum(f * m) / SR) for m, a in ((1, 1.0), (2, 0.5), (3, 0.3)))
    out += 0.55 * hum * np.exp(-t * 0.9) * np.minimum(1, t / 0.02)
    out += 0.35 * crackle(d, 18) * np.exp(-t * 1.6)
    return E.reverb(out, 1.4, 0.3)


def klaxon(d=2.4):
    t = t_(d)
    gate = ((t % 1.2) < 1.0).astype(float)
    f = np.where((t % 1.2) < 0.5, 520.0, 410.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.6 + 0.4 * np.sin(2 * ph)
    x = E.bp(x, 300, 3000) * gate
    sm = np.convolve(gate, np.ones(480) / 480, mode="same")
    return E.reverb(x * sm, 1.6, 0.35)


def car_crash(d=2.0):
    t = t_(d)
    out = 1.2 * thunk(0.7, 45.0)
    out = np.pad(out, (0, len(t) - len(out)))
    crunch = E.bp(noise(d), 300, 4000) * np.exp(-t * 4.0)
    out += 0.9 * crunch * np.minimum(1, t / 0.005)
    for k in range(5):
        m = E.metal_hit((700 + k * 230, 1300 + k * 300, 2500 + k * 190), 0.15, 0.8, k)
        out = put(out, m, 0.02 + 0.07 * k)
    glass = E.hp(noise(1.0), 3500) * env(int(1.0 * SR), 0.002, 0.18)
    out = put(out, 0.7 * glass, 0.06)
    for k in range(14):                                               # tinkling shards, debris
        L = int(0.05 * SR)
        s = np.sin(2 * np.pi * rs.uniform(3000, 7000) * np.arange(L) / SR) * np.exp(-np.arange(L) / (L / 5))
        out = put(out, 0.15 * s, rs.uniform(0.25, 1.6))
    return E.reverb(out, 1.0, 0.2)


def spark(d=0.8):
    return E.reverb(crackle(d, 55, 1.0) + 0.3 * E.bp(noise(d), 2000, 8000) * env(int(d * SR), 0.001, 0.08), 0.6, 0.2)


def relay_on(d=1.8):
    t = t_(d)
    out = np.zeros(len(t))
    for k in range(4):
        out = put(out, thunk(0.35, 80.0 + 10 * k, 0.8), 0.1 + 0.32 * k)
    hum = (np.sin(2 * np.pi * 100 * t) + 0.5 * np.sin(2 * np.pi * 200 * t)) * np.clip((t - 0.15) / 1.2, 0, 1)
    out += 0.18 * hum
    return E.reverb(out, 1.5, 0.35)


def giant_breath(d=4.2):
    t = t_(d)
    inn = np.clip(np.sin(np.pi * np.clip(t / 1.9, 0, 1)), 0, 1)
    out_ = np.clip(np.sin(np.pi * np.clip((t - 2.0) / 2.2, 0, 1)), 0, 1)
    air = E.lp(noise(d), 700) * (0.7 * inn ** 1.5 + 1.0 * out_ ** 1.2)
    rumble = E.lp(noise(d), 120) * (0.8 * out_ + 0.4 * inn)
    growl = np.sin(2 * np.pi * np.cumsum(38 + 6 * np.sin(2 * np.pi * 3 * t)) / SR) * out_ ** 2 * 0.5
    return E.reverb(air + 1.4 * rumble + growl, 2.0, 0.4)


def wall_scrape(d=2.6):
    t = t_(d)
    sc = E.bp(noise(d), 150, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.3 * t)) * np.clip(np.sin(np.pi * t / d), 0, 1)
    out = 0.8 * sc
    out = put(out, 1.2 * thunk(0.6, 40.0), 0.5)
    out = put(out, 1.0 * thunk(0.6, 36.0), 1.7)
    return E.reverb(out, 1.8, 0.45)


def pipe_groan(d=3.0):
    t = t_(d)
    f = 70 + 25 * np.sin(2 * np.pi * 0.4 * t) + 8 * np.sin(2 * np.pi * 5.3 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR)
    x = E.bp(x * (1 + 0.4 * E.lp(noise(d), 30)), 60, 1200) * np.clip(np.sin(np.pi * t / d), 0, 1) ** 0.6
    return E.reverb(x + 0.25 * crackle(d, 6), 1.8, 0.4)


def eye_open(d=2.0):
    t = t_(d)
    wet = E.bp(noise(d), 200, 1800) * np.exp(-((t - 0.5) / 0.25) ** 2) * 0.9
    swell = np.sin(2 * np.pi * np.cumsum(30 + 12 * t) / SR) * np.clip(t / 0.6, 0, 1) * np.exp(-np.clip(t - 1.0, 0, 9) * 1.5)
    click = put(np.zeros(len(t)), thunk(0.5, 60.0, 0.6), 0.85)
    return E.reverb(wet + 1.2 * swell + click, 2.2, 0.45)


def quake(d=3.5):
    t = t_(d)
    rum = E.lp(noise(d), 90) * 2.2 * np.clip(t / 0.4, 0, 1) * np.clip((d - t) / 0.8, 0, 1)
    out = rum + 0.35 * crackle(d, 25)
    for k in range(10):
        m = E.metal_hit((500 + k * 150, 1100 + k * 210, 2100 + k * 120), 0.08, 0.35, k)
        out = put(out, m, rs.uniform(0.2, d - 0.5))
    return E.reverb(out, 2.0, 0.4)


def machine_start(d=3.2):
    t = t_(d)
    f = 40 + 260 * (t / d) ** 1.6
    turb = sum(a * np.sin(2 * np.pi * np.cumsum(f * m) / SR) for m, a in ((1, 1.0), (1.5, 0.4), (3, 0.3), (6, 0.15)))
    roar = E.bp(noise(d), 200, 3000) * (t / d) ** 2
    out = 0.6 * turb * np.clip(t / 0.3, 0, 1) + 0.5 * roar
    out = put(out, 1.4 * thunk(0.9, 50.0), 0.0)
    out += 0.4 * crackle(d, 20) * np.exp(-t * 1.2)
    return E.reverb(out, 1.6, 0.3)


def steam_hiss(d=1.6):
    t = t_(d)
    return E.hp(noise(d), 2500) * np.minimum(1, t / 0.02) * np.exp(-t * 1.8) * 0.8


def hit_black(d=3.0):
    t = t_(d)
    sub = np.sin(2 * np.pi * np.cumsum(60 * np.exp(-t * 2) + 26) / SR) * np.exp(-t * 1.1)
    out = 1.3 * sub + 0.6 * E.lp(noise(d), 300) * np.exp(-t * 3)
    return E.reverb(out, 2.6, 0.5)


def message_ping(d=0.6):
    t = t_(d)
    out = np.zeros(len(t))
    for k, f in enumerate((880.0, 1318.5)):
        L = int(0.25 * SR)
        s = np.sin(2 * np.pi * f * np.arange(L) / SR) * env(L, 0.004, 0.09)
        out = put(out, 0.6 * s, k * 0.14)
    return E.reverb(out, 0.8, 0.25)


def main():
    os.makedirs(E.OUT, exist_ok=True)
    for name, fn in (("power_down", power_down), ("klaxon", klaxon), ("car_crash", car_crash), ("spark", spark),
                     ("relay_on", relay_on), ("giant_breath", giant_breath), ("wall_scrape", wall_scrape),
                     ("pipe_groan", pipe_groan), ("eye_open", eye_open), ("quake", quake),
                     ("machine_start", machine_start), ("steam_hiss", steam_hiss), ("hit_black", hit_black),
                     ("message_ping", message_ping)):
        E.save(name, fn())
    print("Episode 005 sounds written to", E.OUT)


if __name__ == "__main__":
    main()
