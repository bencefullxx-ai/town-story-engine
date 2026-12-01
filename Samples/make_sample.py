"""The sample video "cloned narrator + signature music v2" (2026-12-01): Episode 004's first 26.2 s re-voiced.

    python3 Samples/make_sample.py <takes folder: D01_narrator.wav + .align.json ...> <out premaster.wav> [26.2] [9]

Gentler fit: the clone keeps its own pace in phrase chunks (stretch limited to 0.90-1.12); each chunk starts on
its first word's caption time, so pauses (not drawn-out words) absorb the timing difference. Caption error per word
is kept <= TOL."""
import sys, json, os
import numpy as np
sys.path[:0] = ["audio_tools", "."]
import voice_tools as V
import elevenlabs_tts as ET
S, OUT = sys.argv[1], sys.argv[2]
END = float(sys.argv[3]) if len(sys.argv) > 3 else 26.2
NL = int(sys.argv[4]) if len(sys.argv) > 4 else 9
TOL, RLO, RHI, LEAD, TAIL = 0.07, 0.90, 1.12, 0.015, 0.12
C = "bounce/clips/ep004_potato_sig"
E = C + "/voice_export"
d = json.load(open(E + "/voice_timing.json"))
SR = V.SR
vo = V.read(E + "/voices_only.wav")
stems = [V.read(E + "/stems/" + f) for f in ("music_only.wav", "sound_effects_only.wav", "ambience_only.wav",
                                              "story_music_only.wav")]
new_vo = vo.copy()
worst_all = 0.0
for l in d["dialogues"][:NL]:
    take = os.path.join(S, "%s_narrator.wav" % l["id"])
    x = V.read(take)
    al = json.load(open(os.path.splitext(take)[0] + ".align.json"))["alignment"]
    words = [w["word"] for w in l["words"]]
    nt, found = ET.word_times(al, words, 0.0)
    n = len(words)
    A = [w["start"] for w in l["words"]] + [l["words"][-1]["end"]]
    M = [t[0] for t in nt] + [nt[-1][1]]
    for k in range(1, n + 1):
        A[k] = max(A[k], A[k - 1] + 0.02)
        M[k] = max(M[k], M[k - 1] + 0.02)
    chunks, i, t_free = [], 0, A[0]
    while i < n:
        best = None
        for j in range(i + 1, n + 1):
            r = min(RHI, max(RLO, (A[j] - A[i]) / (M[j] - M[i])))
            p0 = max(A[i], t_free)
            err = max(abs(p0 + (M[k] - M[i]) * r - A[k]) for k in range(i, j))
            if err <= TOL or j == i + 1:
                best = (j, r, p0, err)
            else:
                break
        j, r, p0, err = best
        chunks.append(best + (i,))
        t_free = p0 + (M[j] - M[i]) * r
        i = j
    r0, r1 = int(round(l["start"] * SR)), int(round(l["end"] * SR))
    line = np.zeros(len(new_vo), np.float32)
    for c, (j, r, p0, err, i) in enumerate(chunks):
        lead = min(0.06, M[0]) if c == 0 else LEAD
        tail = TAIL if j == n else LEAD
        b0 = int(round((M[i] - lead) * SR))
        b1 = int(round((M[j] - (0 if j == n else LEAD)) * SR)) + (int(TAIL * SR) if j == n else 0)
        b1 = min(b1, len(x))
        seg = V._fit(x[b0:b1], int(round((b1 - b0) * r)))
        f = int(0.006 * SR)
        if len(seg) > 2 * f:
            seg[:f] *= np.linspace(0, 1, f)
            seg[-f:] *= np.linspace(1, 0, f)
        i0 = max(0, int(round((p0 - lead * r) * SR)))
        m = min(len(seg), len(line) - i0)
        line[i0:i0 + m] += seg[:m]
    a0 = max(0, int(round((A[0] - 0.06) * SR)))
    a1 = min(len(line), int(round((A[-1] + TAIL + 0.3) * SR)))
    seg, gain = V._level(line[a0:a1].copy(), vo[r0:r1])
    new_vo[r0:r1] = 0.0
    new_vo[a0:a1] += seg
    worst = max(c[3] for c in chunks)
    worst_all = max(worst_all, worst)
    print("%s  %d chunks  stretch %s  worst caption offset %3d ms  level %+.1f dB" % (
        l["id"], len(chunks), " ".join("%.2f" % c[1] for c in chunks), worst * 1000, gain))
nn = len(new_vo)
mix = new_vo.copy()
for s in stems:
    k = min(nn, len(s))
    mix[:k] += s[:k]
mix = mix[:int(END * SR)]
f = int(0.6 * SR)
mix[-f:] *= np.linspace(1, 0, f)
V.write24(OUT, mix)
V.write24(os.path.splitext(OUT)[0] + "_voice.wav", new_vo[:int(END * SR)])
print("worst caption offset overall %d ms; pre-master %.2f s, peak %.3f -> %s" % (
    worst_all * 1000, len(mix) / SR, np.abs(mix).max(), OUT))
