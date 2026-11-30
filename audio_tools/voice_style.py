"""The house voice style: faster, brighter, more energetic voices for viral story Shorts (FFmpeg, CPU only).

    python audio_tools/voice_style.py preview <name> [A=1.10,1 B=1.15,2 C=1.20,3]   short voice previews to compare
    python audio_tools/voice_style.py apply <in.wav> <out.wav> [--speed 1.15] [--semitones 2]

Speed and pitch are changed independently (rubberband, high-quality pitch, formants preserved so a higher voice
stays the same person instead of a chipmunk; short window = clear speech), then a clarity chain: low cut, less mud,
more presence and air, gentle de-essing, light compression, and loudness normalisation (two-pass: measure, then gain
+ true-peak limiter). Pauses get faster too (the whole timeline is scaled by 1/speed; time_map() gives the exact
mapping so word timings can follow).
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR = 48000
CLARITY = ("equalizer=f=250:t=q:w=1.0:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=3,highshelf=f=9000:g=2,deesser=i=0.35,"
           "acompressor=threshold=-20dB:ratio=2.5:attack=6:release=90:makeup=1.5")


def chain(speed=1.15, semitones=2.0):
    """the FFmpeg filter chain for one voice style (before loudness normalisation)."""
    return ("highpass=f=70,rubberband=tempo=%.4f:pitch=%.6f:formant=preserved:pitchq=quality:window=short,%s"
            % (speed, 2 ** (semitones / 12.0), CLARITY))


def _loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null",
                        "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)


def apply(src, dst, speed=1.15, semitones=2.0, lufs=-16.0, tp=-1.5, extra_in=None):
    """src -> dst (48 kHz mono 24-bit WAV): style chain, then gain to `lufs` and a true-peak limiter at `tp` dBTP.
    Returns dict(lufs, true_peak, seconds)."""
    tmp = dst + ".tmp.wav"
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-af", chain(speed, semitones), "-ar", str(SR), "-ac", "1",
           "-c:a", "pcm_f32le", tmp]
    subprocess.run(cmd, check=True)
    i, _ = _loudness(tmp)
    gain = (lufs - i) if i is not None and i > -70 else 0.0
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    "volume=%.2fdB,alimiter=limit=%.4f:attack=3:release=50:level=disabled" % (gain, 10 ** (tp / 20)),
                    "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", dst], check=True)
    os.remove(tmp)
    i2, p2 = _loudness(dst)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst],
                       capture_output=True, text=True)
    return dict(lufs=i2, true_peak=p2, seconds=round(float(r.stdout.strip()), 3))


def time_map(speed=1.15, semitones=2.0, tmpdir=None):
    """the exact map new_t = a * t + b of the style chain, measured on short beeps (rubberband adds a small, fixed
    delay). Use it to move word timings, effects and cuts onto the new voice."""
    sys.path.insert(0, HERE)
    import voice_tools as V
    tmpdir = tmpdir or os.path.join(ROOT, "bounce", "clips")
    T = np.arange(1.0, 86.0, 5.0)
    x = np.zeros(int(88 * SR), np.float32)
    t = np.arange(int(0.03 * SR)) / SR
    for s0 in T:
        x[int(s0 * SR):int(s0 * SR) + len(t)] = 0.5 * np.sin(2 * np.pi * 440 * t)
    a_src, a_dst = os.path.join(tmpdir, "_beeps.wav"), os.path.join(tmpdir, "_beeps_style.wav")
    V.write24(a_src, x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a_src, "-af",
                    "rubberband=tempo=%.4f:pitch=%.6f:formant=preserved:pitchq=quality:window=short"
                    % (speed, 2 ** (semitones / 12.0)), a_dst], check=True)
    y = V.read(a_dst)
    os.remove(a_src)
    os.remove(a_dst)
    on, last = [], -10 ** 9
    for k in np.nonzero(np.abs(y) > 0.05)[0]:
        if k - last > SR * 0.5 / speed:
            on.append(k / SR)
        last = k
    a, b = np.polyfit(T[:len(on)], np.array(on[:len(T)]), 1)
    return float(a), float(b)


def preview(name, variants):
    """A short excerpt of the episode's real voice track (the opening narration + a few characters) in every
    variant -> bounce/clips/<name>/voice_previews/<label>_<speed>x_+<st>st.wav, all at the same loudness."""
    sys.path.insert(0, HERE)
    import voice_tools as V
    clip = os.path.join(ROOT, "bounce", "clips", name)
    exp = os.path.join(clip, "voice_export")
    data = json.load(open(os.path.join(exp, "voice_timing.json")))
    vo = V.read(os.path.join(exp, data["stems"]["voices_only"]))
    ds = data["dialogues"]
    pick = []
    k = 0                                                # the opening: lines until ~12 s
    while k < len(ds) and ds[k]["end"] < 13.0:
        k += 1
    pick.append((0.0, ds[max(0, k - 1)]["end"] + 0.25))
    seen = {d["role"] for d in ds[:k]}
    for d in ds[k:]:                                     # one line for every voice not heard yet
        if d["role"] not in seen and d["duration"] > 2.0:
            pick.append((d["start"] - 0.2, d["end"] + 0.25))
            seen.add(d["role"])
    gap = np.zeros(int(0.45 * SR), np.float32)
    exc = np.concatenate([np.concatenate([vo[int(a * SR):int(b * SR)], gap]) for a, b in pick])
    out = os.path.join(clip, "voice_previews")
    os.makedirs(out, exist_ok=True)
    src = os.path.join(out, "_excerpt.wav")
    V.write24(src, exc / (np.abs(exc).max() + 1e-9) * 0.7)
    res = []
    for label, speed, st in variants:
        f = os.path.join(out, "%s_%.2fx_+%gst.wav" % (label, speed, st))
        r = apply(src, f, speed, st)
        r.update(file=f, label=label, speed=speed, semitones=st)
        res.append(r)
    os.remove(src)
    return dict(excerpt_seconds=round(len(exc) / SR, 2), parts=[(round(a, 2), round(b, 2)) for a, b in pick],
                roles=sorted(seen), previews=res)


def main(argv):
    if len(argv) >= 2 and argv[0] == "preview":
        vs = []
        for v in (argv[2:] or ["A=1.10,1", "B=1.15,2", "C=1.20,3"]):
            label, rest = v.split("=")
            sp, st = rest.split(",")
            vs.append((label, float(sp), float(st)))
        print(json.dumps(preview(argv[1], vs), indent=1))
        return 0
    if len(argv) >= 3 and argv[0] == "apply":
        sp = float(argv[argv.index("--speed") + 1]) if "--speed" in argv else 1.15
        st = float(argv[argv.index("--semitones") + 1]) if "--semitones" in argv else 2.0
        print(json.dumps(apply(argv[1], argv[2], sp, st)))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
