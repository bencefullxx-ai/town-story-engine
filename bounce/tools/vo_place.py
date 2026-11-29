"""Place narration phrases at set times (scene-locked pacing) after vo_prep.

    python bounce/tools/vo_place.py <clip_dir>

Reads plan.json "vo_place": {"at": [[word_index, start_seconds], ...], "total": 40.7}. Each listed word starts a
phrase; the phrase (up to the next listed word) is cut from audio/vo.wav and moved so its first word starts at
start_seconds. Gaps are silence, nothing is sped up or slowed down. Rewrites audio/vo.wav and timings.json
(duration = total). The untouched originals stay as audio/vo_unplaced.wav and timings_unplaced.json, so running
it again starts from them.
"""
import json
import os
import shutil
import sys
import wave

import numpy as np

clip = os.path.abspath(sys.argv[1])
A = os.path.join(clip, "audio")
cfg = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))["vo_place"]
src_wav, src_tm = os.path.join(A, "vo_unplaced.wav"), os.path.join(clip, "timings_unplaced.json")
if not os.path.exists(src_wav):
    shutil.copyfile(os.path.join(A, "vo.wav"), src_wav)
    shutil.copyfile(os.path.join(clip, "timings.json"), src_tm)
w = wave.open(src_wav)
SR = w.getframerate()
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
w.close()
tm = json.load(open(src_tm))
words, times = tm["words"], tm["times"]
at = sorted((int(i), float(t)) for i, t in cfg["at"])
if at[0][0] != 0:
    at.insert(0, (0, times[0][0]))
total = float(cfg.get("total", 0)) or None
lead, tail = 0.04, 0.3
phrases = []
for k, (wi, t_new) in enumerate(at):
    wj = at[k + 1][0] if k + 1 < len(at) else len(words)
    s0 = max(0.0, times[wi][0] - lead)
    s1 = times[wj - 1][1] + tail
    if k + 1 < len(at):
        s1 = min(s1, times[wj][0] - lead)
    phrases.append((wi, wj, s0, s1, t_new - lead))
end = max(p[4] + (p[3] - p[2]) for p in phrases)
total = max(total or 0.0, end + 0.1)
out = np.zeros(int(total * SR) + 1, np.float32)
new_times = [None] * len(words)
prev_end = -1.0
for wi, wj, s0, s1, d0 in phrases:
    if d0 < prev_end - 1e-3:
        sys.exit("phrase at word %d (%r) would overlap the previous one: start it after %.2f s" % (wi, words[wi], prev_end + lead))
    seg = a[int(s0 * SR):int(s1 * SR)].copy()
    f = min(len(seg) // 2, int(0.012 * SR))
    if f:
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
    i0 = int(d0 * SR)
    out[i0:i0 + len(seg)] += seg[: len(out) - i0]
    shift = d0 - s0
    for k in range(wi, wj):
        new_times[k] = [round(times[k][0] + shift, 3), round(times[k][1] + shift, 3)]
    prev_end = d0 + (s1 - s0)
ww = wave.open(os.path.join(A, "vo.wav"), "w")
ww.setnchannels(1)
ww.setsampwidth(2)
ww.setframerate(SR)
ww.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
ww.close()
json.dump(dict(words=words, times=new_times, duration=round(total, 3)), open(os.path.join(clip, "timings.json"), "w"),
          indent=0)
for wi, wj, s0, s1, d0 in phrases:
    print("%6.2f-%6.2f  %s" % (d0 + lead, d0 + s1 - s0, " ".join(words[wi:wj])))
print("total %.2f s" % total)
