"""Episode 001 sound kit (Never Buy Ice Cream After Sunset): the ice cream truck's melody and its changing versions,
and the episode's sound effects. Synthesised with numpy / scipy: original, free to use, no attribution.

    python audio_tools/ep001_sounds.py            -> assets/sfx/<name>.wav (48 kHz mono)

The melody (an original waltz on an electronic chime box, played through the truck's old speaker):
    melody_truck      the tune as the town knows it (11 s, loops)           melody_far       far away, a street off
    melody_v1/v2/v3   how it changed after each missing child (one note wrong -> minor -> slow and detuned)
    melody_tape_1..3  the same three on the officer's cassette recordings  melody_muffled   under a pillow
    melody_jake       with a child's voice singing inside it (Jake)        melody_voices    every lost child's voice
Effects mix as sound effects; names starting with "melody" go to the story-music layer (audio_tools/mix.py).
"""
import os

import numpy as np
from scipy import signal

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "sfx")
rs = np.random.RandomState(1001)


def t_(d):
    return np.arange(int(d * SR)) / SR


def save(name, x, peak=0.89):
    import wave
    x = np.asarray(x, np.float64)
    x = x - np.mean(x)
    x = x / (np.abs(x).max() + 1e-12) * peak
    w = wave.open(os.path.join(OUT, name + ".wav"), "w")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()
    return name


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype="low", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype="high", fs=SR, output="sos"), x)


def reverb(x, size=1.0, mix=0.3, seed=3):
    r = np.random.RandomState(seed)
    n = int(SR * 1.8 * size)
    t = np.arange(n) / SR
    ir = r.randn(n) * np.exp(-t / (0.32 * size))
    ir = lp(ir, 6000)
    ir[:int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    wet = signal.fftconvolve(x, ir)
    wet = np.pad(wet, (0, max(0, len(x) + n - len(wet))))[: len(x) + n]
    wet *= (np.abs(x).max() + 1e-9) / (np.abs(wet).max() + 1e-9)
    return np.pad(x, (0, n)) * (1 - mix) + wet * mix


def env_ad(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / d)


def put(out, x, at):
    i = int(at * SR)
    if i < 0:                                                      # starts before the buffer: drop that part
        x, i = x[-i:], 0
    if i >= len(out) or len(x) == 0:
        return
    m = min(len(x), len(out) - i)
    out[i:i + m] += x[:m]


def loopable(x, fade=0.5):
    """crossfade the tail into the head so the sound loops without a click."""
    f = int(fade * SR)
    y = x[:-f].copy()
    y[:f] = y[:f] * np.linspace(0, 1, f) + x[-f:] * np.linspace(1, 0, f)
    return y


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


# ------------------------------------------------------------------ the melody
# an original waltz (3/4): (midi note, beats)
TUNE = [(76, 1), (79, 1), (84, 1), (83, 1), (79, 1), (76, 1), (77, 1), (81, 1), (86, 1), (84, 2), (81, 1),
        (79, 1), (76, 1), (79, 1), (84, 1), (83, 1), (81, 1), (79, 1), (77, 1), (74, 1), (72, 3)]


def variant(k):
    """how the tune changed after each missing child."""
    if k == 0:
        return TUNE, 132.0, 0.0
    if k == 1:                                                     # one note goes wrong, the end does not resolve
        v = list(TUNE)
        v[8] = (85, 1)
        v[-1] = (71, 3)
        return v, 128.0, 0.0
    minor = {76: 75, 81: 80, 83: 82, 86: 86, 74: 74}
    v = [(minor.get(m, m), b) for m, b in TUNE]
    if k == 2:                                                     # minor, slower
        return v, 110.0, 0.0
    v = v[:12] + [(m - 12 if i % 3 == 2 else m, b) for i, (m, b) in enumerate(v[12:])]   # slow, detuned, sinking
    v[-1] = (60, 4)
    return v, 92.0, 22.0


def chime(f_contour, dur, bright=1.0):
    """one electronic chime-box note: square-ish tone + a bell partial, quick attack, ringing decay."""
    n = len(f_contour)
    ph = 2 * np.pi * np.cumsum(f_contour) / SR
    x = (np.sin(ph) + 0.33 * np.sin(3 * ph) * bright + 0.18 * np.sin(5 * ph) * bright + 0.12 * np.sin(2 * ph)
         + 0.22 * np.sin(2.76 * ph) * np.exp(-np.arange(n) / SR / 0.18))
    return x * env_ad(n, 0.004, dur * 0.55)


def melody(k=0, wow=0.004, length=None, voice=None, voices=0):
    notes, bpm, cents = variant(k)
    beat = 60.0 / bpm
    total = sum(b for _, b in notes) * beat
    out = np.zeros(int((total + 1.6) * SR))
    r = np.random.RandomState(40 + k)
    t = 0.0
    for m, b in notes:
        d = b * beat + 0.9
        n = int(d * SR)
        tt = (t + np.arange(n) / SR)
        det = 2 ** (r.uniform(-cents, cents) / 1200.0) if cents else 1.0
        f = midi(m) * det * (1 + wow * np.sin(2 * np.pi * 0.7 * tt) + wow * 0.4 * np.sin(2 * np.pi * 5.3 * tt))
        put(out, chime(f, b * beat + 0.4) * 0.55, t)
        if voice is not None or voices:                            # children singing the tune an octave lower
            for vi in range(max(1, voices) if voices else 1):
                vf = midi(m - 12) * (1 + (vi - voices / 2) * 0.006 if voices else 1) \
                    * (1 + 0.018 * np.sin(2 * np.pi * (5.2 + vi * 0.4) * tt))
                vow = ("a", "o", "u", "a", "e")[(vi + int(t / beat)) % 5] if voices else "a"
                g = 0.55 if voices else 0.9
                put(out, sing(vf[: int((b * beat + 0.15) * SR)], vow, child=True) * g / max(1, voices) ** 0.5, t)
        t += b * beat
    out = out[: int((total + 1.2) * SR)]
    if length:
        out = np.tile(out, int(np.ceil(length / (len(out) / SR))))[: int(length * SR)]
    return out


def speaker(x, drive=1.2):
    """the truck's old horn speaker: narrow band, a little crunch."""
    y = bp(x, 380, 4600, 2)
    y = np.tanh(drive * y / (np.abs(y).max() + 1e-9)) / np.tanh(drive)
    return y + 0.15 * bp(y, 1800, 3200)


def tape(x, seed=0):
    """a cassette recording of it: band-limited, hiss, wow and flutter."""
    r = np.random.RandomState(70 + seed)
    n = len(x)
    tt = np.arange(n) / SR
    warp = 1 + 0.012 * np.sin(2 * np.pi * 0.9 * tt) + 0.004 * np.sin(2 * np.pi * 6.0 * tt)
    pos = np.cumsum(warp)
    pos = pos / pos[-1] * (n - 1)
    y = np.interp(pos, np.arange(n), x)
    y = bp(y, 300, 3400, 3)
    y = y / (np.abs(y).max() + 1e-9)
    return y + hp(r.randn(n), 3000) * 0.025 + bp(r.randn(n), 60, 120) * 0.01


# ------------------------------------------------------------------ voices (formant synthesis)
VOWELS = {"a": (850, 1220, 2810), "e": (530, 1840, 2480), "i": (300, 2300, 3000), "o": (570, 840, 2410),
          "u": (300, 870, 2240), "ae": (660, 1720, 2410)}


def formants(src, fs, child=False, bws=(80, 110, 160)):
    k = 1.22 if child else 1.0
    y = np.zeros_like(src)
    for f, bw, g in zip(fs, bws, (1.0, 0.6, 0.35)):
        f = min(f * k, SR / 2 - 2000)
        b, a = signal.iirpeak(f, f / bw, fs=SR)
        y += signal.lfilter(b, a, src) * g
    return y


def glottal(f0):
    """band-limited buzzy source following the pitch contour f0 (array)."""
    ph = 2 * np.pi * np.cumsum(f0) / SR
    nh = int(5000 / max(80.0, float(np.max(f0))))
    return sum(np.sin(h * ph) / h for h in range(1, max(2, nh)))


def sing(f0, vowel="a", child=True, breath=0.08):
    n = len(f0)
    src = glottal(f0) + rs.randn(n) * breath
    y = formants(src, VOWELS[vowel], child)
    e = np.minimum(1, np.arange(n) / (0.06 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.12 * SR))
    return y * e


def whisper(syllables, rate=4.2, seed=5, child=True):
    """unvoiced breathy syllables (a whisper you can't quite make out)."""
    r = np.random.RandomState(seed)
    out = np.zeros(int((len(syllables) / rate + 0.6) * SR))
    for i, v in enumerate(syllables):
        d = r.uniform(0.16, 0.26)
        n = int(d * SR)
        src = r.randn(n)
        y = formants(src, VOWELS[v], child, bws=(160, 220, 300)) + hp(r.randn(n), 4000) * 0.4 * (i % 2)
        e = np.sin(np.pi * np.arange(n) / n) ** 1.5
        put(out, y * e, i / rate + r.uniform(-0.02, 0.02))
    return hp(out, 500)


def babble(d, voices=12, seed=9, low=True):
    """a crowd murmuring: many voices, no words."""
    r = np.random.RandomState(seed)
    out = np.zeros(int(d * SR))
    for v in range(voices):
        f_base = r.uniform(100, 140) if (low and v % 3) else r.uniform(170, 240)
        t = r.uniform(0, 0.4)
        while t < d:
            sd = r.uniform(0.12, 0.3)
            n = int(sd * SR)
            f0 = f_base * (1 + 0.08 * np.sin(np.linspace(0, r.uniform(1, 3), n)))
            y = sing(f0, r.choice(list(VOWELS)), child=False, breath=0.15)
            put(out, y * r.uniform(0.4, 1.0), t)
            t += sd + (r.uniform(0.25, 0.9) if r.random() < 0.18 else r.uniform(0.0, 0.05))
    return reverb(lp(out, 2600), 0.8, 0.35)[: int(d * SR)]


# ------------------------------------------------------------------ effects
def engine(d=6.0, rpm=750.0, load=0.0):
    n = int(d * SR)
    tt = np.arange(n) / SR
    fire = rpm / 60.0 * 3.0                                        # six cylinders, four-stroke
    fj = fire * (1 + 0.02 * np.sin(2 * np.pi * 0.37 * tt) + 0.01 * rs.randn(n).cumsum() / np.sqrt(n))
    ph = 2 * np.pi * np.cumsum(fj) / SR
    pulses = np.maximum(0, np.sin(ph)) ** 6
    body = lp(pulses, 220) * 3.0 + 0.6 * np.sin(ph / 2) + 0.25 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    clatter = bp(rs.randn(n), 1800, 4200) * pulses * (0.04 + 0.08 * load)
    hiss = bp(rs.randn(n), 400, 1600) * (0.015 + 0.08 * load)
    return loopable(lp(body, 600) + clatter + hiss + lp(rs.randn(n), 80) * 0.15)


def siren(d=8.0, far=False):
    tt = t_(d)
    f = 720 + 560 * (0.5 - 0.5 * np.cos(2 * np.pi * tt / 4.0))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.6 + np.sin(ph) * 0.4
    x = bp(x, 500, 3600)
    if far:
        x = reverb(lp(x, 1500), 1.4, 0.55)[: len(tt)]
    return x * np.minimum(1, tt / 0.4) * np.minimum(1, (d - tt) / 0.6)


def radio(d=2.6, seed=3):
    r = np.random.RandomState(seed)
    out = np.zeros(int(d * SR))
    put(out, hp(r.randn(int(0.14 * SR)), 1200) * 0.8, 0.0)                  # squelch
    t = 0.18
    while t < d - 0.4:
        sd = r.uniform(0.09, 0.2)
        n = int(sd * SR)
        f0 = r.uniform(105, 135) * (1 + 0.1 * np.linspace(0, 1, n))
        put(out, sing(f0, r.choice(list(VOWELS)), child=False, breath=0.3) * r.uniform(0.6, 1.0), t)
        t += sd + (r.uniform(0.08, 0.25) if r.random() < 0.25 else 0.01)
    put(out, np.sin(2 * np.pi * 1350 * t_(0.09)) * 0.5, d - 0.25)            # end beep
    y = bp(out, 400, 2800, 3)
    return np.tanh(3 * y / (np.abs(y).max() + 1e-9)) + hp(r.randn(len(out)), 2000) * 0.05


def metal_hit(freqs=(900, 1530, 2380, 3400), decay=0.05, g=1.0, seed=0):
    r = np.random.RandomState(seed)
    d = decay * 5
    n = int(d * SR)
    tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * (1 + r.uniform(-0.03, 0.03)) * tt) * np.exp(-tt / (decay * a))
            for f, a in zip(freqs, (1.0, 0.7, 0.5, 0.3)))
    click = hp(r.randn(n), 2000) * np.exp(-tt / 0.002)
    return (x + click) * g


def freezer_rattle(d=3.0):
    out = np.zeros(int(d * SR))
    r = np.random.RandomState(4)
    t = 0.0
    while t < d - 0.2:
        put(out, metal_hit(decay=r.uniform(0.02, 0.05), g=r.uniform(0.4, 1.0), seed=int(t * 100)), t)
        if r.random() < 0.3:
            put(out, lp(r.randn(int(0.06 * SR)), 200) * np.exp(-np.arange(int(0.06 * SR)) / SR / 0.02) * 2.0, t)
        t += r.uniform(0.04, 0.09)
    return out * np.minimum(1, t_(d) / 0.15) * np.minimum(1, (d - t_(d)) / 0.3)


def knock(n_knocks=3, gap=0.42):
    out = np.zeros(int((n_knocks * gap + 1.0) * SR))
    for i in range(n_knocks):
        k_ = metal_hit((150, 340, 610, 980), decay=0.07, g=1.0 + 0.15 * i, seed=20 + i)
        put(out, lp(k_, 2500), i * gap)
        put(out, lp(rs.randn(int(0.08 * SR)), 300) * np.exp(-np.arange(int(0.08 * SR)) / SR / 0.02), i * gap)
    return reverb(out, 0.4, 0.15)


def cry_muffled(d=3.2, seed=6):
    r = np.random.RandomState(seed)
    out = np.zeros(int(d * SR))
    t = 0.1
    while t < d - 0.5:
        sd = r.uniform(0.5, 0.9)
        n = int(sd * SR)
        f0 = r.uniform(380, 460) * (1 + 0.25 * np.sin(np.linspace(0.2, 2.8, n))) * (1 + 0.03 * np.sin(np.linspace(0, 60, n)))
        sob = 0.6 + 0.4 * np.abs(np.sin(np.linspace(0, r.uniform(6, 10), n)))
        put(out, sing(f0, r.choice(("a", "ae")), child=True, breath=0.2) * sob, t)
        t += sd + r.uniform(0.15, 0.4)
    return reverb(lp(out, 800, 4), 0.5, 0.35)[: len(out)]


def buzz(d=2.0):
    tt = t_(d)
    x = sum(np.sin(2 * np.pi * 120 * h * tt) / h ** 0.8 for h in range(1, 9))
    crackle = hp(rs.randn(len(tt)), 3000) * (rs.rand(len(tt)) < 0.002) * 6
    return x * 0.4 + crackle


def lamp_off():
    out = np.zeros(int(0.9 * SR))
    put(out, buzz(0.18) * np.linspace(1, 0.2, int(0.18 * SR)), 0.0)
    put(out, metal_hit((2600, 4100), decay=0.01, g=1.2, seed=31), 0.17)
    put(out, lp(rs.randn(int(0.3 * SR)), 140) * np.exp(-np.arange(int(0.3 * SR)) / SR / 0.06) * 3, 0.17)
    return out


def lamp_on():
    out = np.zeros(int(1.2 * SR))
    for k_ in range(5):
        put(out, metal_hit((2400, 3900), decay=0.006, g=0.6, seed=40 + k_), k_ * 0.07)
    b = buzz(0.9)
    put(out, b * np.minimum(1, t_(0.9) / 0.1) * np.linspace(1, 0.4, len(b)), 0.3)
    return out


def paper_rustle(d=0.9, seed=8, soft=False):
    r = np.random.RandomState(seed)
    out = np.zeros(int(d * SR))
    t = 0.0
    while t < d - 0.05:
        n = int(r.uniform(0.006, 0.03) * SR)
        put(out, hp(r.randn(n), 1500 if soft else 2500) * np.exp(-np.arange(n) / n * 3) * r.uniform(0.3, 1.0), t)
        t += r.uniform(0.004, 0.03)
    out = bp(out, 900, 9000)
    return out * np.sin(np.pi * t_(d) / d) ** 0.5


def flutter(d=1.4, seed=12):
    tt = t_(d)
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (16 - 6 * tt / d) * tt))
    return bp(rs.randn(len(tt)), 900, 5000) * am * np.exp(-tt / (d * 0.6)) + paper_rustle(d, seed, True) * 0.4


def breath(kind="in", d=0.6, seed=0):
    r = np.random.RandomState(seed)
    n = int(d * SR)
    src = r.randn(n)
    y = formants(src, VOWELS["a" if kind == "in" else "u"], False, bws=(300, 400, 500))
    e = (np.linspace(0, 1, n) ** 1.6 if kind == "in" else np.linspace(1, 0, n) ** 1.2) * np.sin(np.pi * np.arange(n) / n) ** 0.4
    return hp(y, 300) * e


def breathing(d=4.0, rate=0.55):
    out = np.zeros(int(d * SR))
    t, i = 0.0, 0
    while t < d - 0.6:
        put(out, breath("in", rate * 0.8, i), t)
        put(out, breath("out", rate, i + 50) * 0.8, t + rate * 0.8)
        t += rate * 1.9
        i += 1
    return out


def gasp():
    out = breath("in", 0.32, 77) * 1.4
    f0 = np.linspace(260, 330, int(0.18 * SR))
    put(out, sing(f0, "a", child=True) * 0.25, 0.12)
    return out


def growl(d=2.6, base=62.0, seed=2, roar=False):
    r = np.random.RandomState(seed)
    n = int(d * SR)
    tt = np.arange(n) / SR
    shape = np.sin(np.pi * tt / d) ** 0.7
    f0 = base * (1 + (0.6 if roar else 0.15) * shape) * (1 + 0.04 * np.sin(2 * np.pi * 7 * tt)) \
        * (1 + 0.02 * r.randn(n).cumsum() / np.sqrt(n))
    src = glottal(f0) + glottal(f0 / 2) * 0.6
    rasp = r.randn(n) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * tt)) * (1.2 if roar else 0.6)
    y = formants(src + rasp, (420, 980, 2300) if not roar else (620, 1150, 2500), False, bws=(140, 200, 300))
    y = np.tanh(2.5 * y / (np.abs(y).max() + 1e-9))
    return reverb(y * shape + lp(r.randn(n), 120) * shape * 0.5, 0.9 if roar else 0.6, 0.3 if roar else 0.2)[: n + int(0.6 * SR)]


def cracks(d=1.6, count=8, seed=14):
    r = np.random.RandomState(seed)
    out = np.zeros(int(d * SR))
    for i in range(count):
        t = r.uniform(0.0, d - 0.15)
        n = int(r.uniform(0.008, 0.02) * SR)
        c = hp(r.randn(n), 1500) * np.exp(-np.arange(n) / n * 4) * r.uniform(0.6, 1.2)
        put(out, c, t)
        put(out, metal_hit((210, 470), decay=0.02, g=0.4, seed=60 + i), t)
    return out


def creak(d=2.0, seed=15):
    r = np.random.RandomState(seed)
    out = np.zeros(int(d * SR))
    t = 0.0
    while t < d - 0.05:
        f = 140 - 60 * t / d + r.uniform(-8, 8)
        put(out, metal_hit((610, 1380, 2300), decay=0.012, g=r.uniform(0.4, 1.0), seed=int(t * 1000) % 997), t)
        t += 1.0 / f * r.uniform(2.5, 5.0)
    return bp(out, 300, 4000)


def transform():
    out = np.zeros(int(4.2 * SR))
    sweep = bp(rs.randn(int(3.4 * SR)), 200, 3000) * np.linspace(0, 1, int(3.4 * SR)) ** 2
    put(out, sweep * 0.6, 0.0)
    put(out, growl(3.0, 55, 4) * 0.9, 0.3)
    put(out, cracks(2.4, 12, 16) * 0.8, 0.5)
    put(out, roar() * 1.0, 2.6)
    return out


def roar():
    return growl(2.4, 95, 5, roar=True)


def lock_click():
    out = np.zeros(int(0.45 * SR))
    put(out, metal_hit((3100, 5200, 7400), decay=0.008, g=1.0, seed=70), 0.0)
    put(out, bp(rs.randn(int(0.08 * SR)), 1500, 6000) * 0.3, 0.02)
    put(out, metal_hit((2400, 4300), decay=0.012, g=1.3, seed=71), 0.13)
    return out


def window_shut():
    out = np.zeros(int(0.9 * SR))
    put(out, bp(rs.randn(int(0.45 * SR)), 600, 3500) * np.linspace(0.2, 1, int(0.45 * SR)) * 0.35, 0.0)
    put(out, lp(rs.randn(int(0.25 * SR)), 250) * np.exp(-np.arange(int(0.25 * SR)) / SR / 0.04) * 2.5, 0.45)
    put(out, metal_hit((1900, 3100), decay=0.02, g=0.6, seed=72), 0.46)
    return out


def boom(d=3.0):
    tt = t_(d)
    f = 32 + 60 * np.exp(-tt / 0.16)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.9)
    hit = lp(rs.randn(len(tt)), 900) * np.exp(-tt / 0.07) * 3
    return reverb(sub + hit * 0.4, 1.2, 0.3)[: len(tt)]


def horror_hit():
    out = np.zeros(int(3.6 * SR))
    put(out, boom(3.2) * 1.2, 0.0)
    tt = t_(2.4)
    scr = sum(np.sin(2 * np.pi * f * tt * (1 + 0.01 * np.sin(2 * np.pi * 9 * tt))) for f in (2210, 2330, 2650, 3390))
    put(out, reverb(scr * np.exp(-tt / 0.7) * 0.25 + bp(rs.randn(len(tt)), 2000, 7000) * np.exp(-tt / 0.3) * 0.3,
                    1.0, 0.4)[: len(tt)], 0.0)
    return out


def swell(d=1.6):
    x = reverb(np.pad(hp(rs.randn(int(0.05 * SR)), 1500), (0, int(d * SR))), 1.4, 1.0)[: int(d * SR)]
    return x[::-1] * np.linspace(0.2, 1, len(x)) ** 2


def stinger():
    tt = t_(1.8)
    x = sum(sum(np.sin(2 * np.pi * midi(m) * h * (1 + dd) * tt) / h for h in range(1, 7))
            for m, dd in ((48, 0.0), (49, 0.003), (55, -0.002), (56, 0.004), (60, 0.0)))
    return reverb(x * env_ad(len(tt), 0.008, 0.5), 1.0, 0.35)


def drone(d=8.0):
    tt = t_(d)
    fs = (32.5, 32.5 * 1.5 + 0.125, 65.0 + 0.25, 97.5 + 0.375)                  # whole cycles over 8 s: loops
    x = sum(np.sin(2 * np.pi * f * tt) * a for f, a in zip(fs, (1.0, 0.5, 0.4, 0.2)))
    x += bp(rs.randn(len(tt)), 200, 700) * 0.15 * (0.6 + 0.4 * np.sin(2 * np.pi * tt / d))
    return loopable(np.concatenate([x, x[: int(0.5 * SR)]]))


def mic_feedback():
    tt = t_(1.3)
    f = 2650 * (1 + 0.004 * np.sin(2 * np.pi * 5 * tt))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, (tt / 0.9) ** 2) * np.minimum(1, (1.3 - tt) / 0.05)
    return x + 0.2 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * np.minimum(1, (tt / 0.9) ** 2)


def hammer(seed=0):
    out = np.zeros(int(0.5 * SR))
    put(out, metal_hit((310, 540, 920), decay=0.03, g=1.0, seed=80 + seed), 0.0)
    put(out, metal_hit((2800, 4100), decay=0.04, g=0.5, seed=90 + seed), 0.0)
    return out


def staple():
    out = np.zeros(int(0.25 * SR))
    put(out, metal_hit((3600, 5400), decay=0.004, g=1.0, seed=91), 0.0)
    put(out, metal_hit((1200, 2600), decay=0.01, g=1.2, seed=92), 0.05)
    return out


def tyres(d=1.6):
    tt = t_(d)
    f = 1300 * (1 + 0.08 * np.sin(2 * np.pi * 6 * tt) + 0.05 * rs.randn(len(tt)).cumsum() / np.sqrt(len(tt)))
    sq = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * 0.2
    return (sq + bp(rs.randn(len(tt)), 1500, 6000) * 0.6) * np.sin(np.pi * tt / d) ** 0.5


def car_door():
    out = np.zeros(int(0.7 * SR))
    put(out, lp(rs.randn(int(0.2 * SR)), 180) * np.exp(-np.arange(int(0.2 * SR)) / SR / 0.04) * 3.0, 0.0)
    put(out, metal_hit((420, 760, 1350), decay=0.04, g=0.8, seed=93), 0.0)
    put(out, metal_hit((2900, 4600), decay=0.006, g=0.6, seed=94), 0.02)
    return out


def bike(d=2.2):
    out = np.zeros(int(d * SR))
    t, rate = 0.0, 22.0
    while t < d:
        put(out, metal_hit((4200, 6100), decay=0.003, g=0.5, seed=int(t * 999) % 500), t)
        t += 1.0 / rate
        rate = max(9.0, rate * 0.995)
    return out


def wind(d=8.0):
    n = int(d * SR)
    tt = np.arange(n) / SR
    x = rs.randn(n)
    gust = 0.5 + 0.5 * np.sin(2 * np.pi * tt / 5.3) * np.sin(2 * np.pi * tt / 3.1 + 1)
    y = lp(x, 500) * (0.4 + 0.6 * gust) + bp(x, 600, 1600) * 0.25 * gust
    return loopable(y)


def bell(f=196.0, d=4.0):
    tt = t_(d)
    parts = ((0.5, 1.0, 2.6), (1.0, 0.8, 2.0), (1.19, 0.5, 1.4), (1.5, 0.35, 1.0), (2.0, 0.4, 0.8), (2.52, 0.2, 0.5),
             (3.0, 0.15, 0.4))
    x = sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt / dc) for r, a, dc in parts)
    return reverb(x * np.minimum(1, tt / 0.003), 1.0, 0.25)[: len(tt)]


def clock_flip():
    return metal_hit((2100, 3800), decay=0.006, g=1.0, seed=95)[: int(0.1 * SR)]


def sign_off():
    out = np.zeros(int(0.8 * SR))
    put(out, buzz(0.35) * np.linspace(1, 0.1, int(0.35 * SR)) * 0.6, 0.0)
    put(out, metal_hit((2500, 4200), decay=0.01, g=1.0, seed=96), 0.33)
    return out


def frost(d=1.6):
    out = np.zeros(int(d * SR))
    r = np.random.RandomState(17)
    for _ in range(140):
        n = int(r.uniform(0.001, 0.004) * SR)
        put(out, hp(r.randn(n), 4500) * r.uniform(0.2, 1.0), r.uniform(0, d - 0.01))
    return out * np.linspace(0.3, 1, len(out))


def _mixed(*xs):
    n = max(len(x) for x in xs)
    return sum(np.pad(x, (0, n - len(x))) for x in xs)


def main():
    os.makedirs(OUT, exist_ok=True)
    made = []
    base = [melody(k) for k in range(4)]
    made.append(save("melody_truck", speaker(base[0])))
    made.append(save("melody_far", reverb(lp(speaker(base[0]), 1500, 3), 1.6, 0.55)))
    for k in (1, 2, 3):
        made.append(save("melody_v%d" % k, speaker(base[k])))
        made.append(save("melody_tape_%d" % k, tape(base[k], k)))
    made.append(save("melody_muffled", reverb(lp(speaker(base[0]), 520, 4), 0.35, 0.25)))
    made.append(save("melody_jake", reverb(speaker(melody(3, voice="jake")), 1.2, 0.4)))
    made.append(save("melody_voices", reverb(speaker(melody(3, voices=5)), 1.5, 0.5)))
    made.append(save("melody_voices_far", reverb(lp(speaker(melody(3, voices=5)), 1400, 3), 1.8, 0.6)))
    sounds = dict(engine_idle=engine(6.0, 720, 0.0), engine_drive=engine(6.0, 1300, 0.6), siren=siren(),
                  siren_far=siren(far=True), radio=radio(), freezer_rattle=freezer_rattle(), knock3=knock(3),
                  knock_metal=knock(1), cry_muffled=cry_muffled(),
                  whisper=whisper(["e", "o", "u", "e", "a", "e", "i", "u", "o"], 4.0),
                  kids_whisper=_mixed(whisper(["i", "a", "u", "e", "o", "i", "e", "a", "u", "e", "i", "o"], 6.0, 21),
                                      whisper(["o", "e", "i", "u", "a", "e", "o", "i"], 4.5, 22)),
                  buzz=buzz(), lamp_off=lamp_off(), lamp_on=lamp_on(), paper_rustle=paper_rustle(),
                  newspaper_flap=flutter(2.0, 31), money_flutter=flutter(1.3, 32), breathing=breathing(),
                  breath_out=breath("out", 1.1, 5), gasp=gasp(), growl=growl(), roar=roar(), bone_crack=cracks(),
                  stretch_creak=creak(), transform=transform(), lock_click=lock_click(), window_shut=window_shut(),
                  horror_hit=horror_hit(), swell=swell(), stinger=stinger(), drone=drone(),
                  crowd_murmur=loopable(babble(8.5)), mic_feedback=mic_feedback(), staple=staple(),
                  tyre_screech=tyres(), car_door=car_door(), bike_tick=bike(), wind=wind(), clock_bell=bell(),
                  clock_flip=clock_flip(), sign_off=sign_off(), frost_crackle=frost())
    for i in range(3):
        sounds["hammer_%d" % i] = hammer(i)
    for nm, x in sounds.items():
        made.append(save(nm, x))
    print("\n".join(made))
    print(len(made), "sounds ->", OUT)


if __name__ == "__main__":
    main()
