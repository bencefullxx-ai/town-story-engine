"""Run with the Qwen environment: HF_HUB_DISABLE_XET=1 .venv_qwen_tts/bin/python Voice_Test/tools/voice_compare.py out.json
(needs speechbrain in that environment and the ElevenLabs line caches of Episodes 005/006).
Final comparison numbers for the report: two independent speaker-verification models (WavLM-base-plus-sv,
SpeechBrain ECAPA-TDNN), pace in syllables/s, pitch, level. ElevenLabs = the reference narrator."""
import glob, json, os, sys, numpy as np, soundfile as sf, librosa, torch
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/audio_tools"]
from el_lines import lines
import narrate as N
from transformers import AutoFeatureExtractor, WavLMForXVector
from speechbrain.inference.speaker import EncoderClassifier
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
fe = AutoFeatureExtractor.from_pretrained(R + "models/wavlm-base-plus-sv")
wv = WavLMForXVector.from_pretrained(R + "models/wavlm-base-plus-sv").eval()
ec = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb", savedir=R + "models/spkrec-ecapa-voxceleb",
                                    run_opts={"device": "cpu"})
REF = {("ep005", i) for i in range(0, 9)} | {("ep006", i) for i in range(4, 11)}
C = {}
def load(p):
    a, sr = sf.read(p, dtype="float32", always_2d=True)
    a = librosa.resample(a.mean(1), orig_sr=sr, target_sr=16000)
    nz = np.nonzero(np.abs(a) > 0.01)[0]
    return a[nz[0]:nz[-1] + 1] if len(nz) else a
def emb(p):
    if p not in C:
        a = load(p)
        with torch.no_grad():
            e1 = wv(**fe(a, sampling_rate=16000, return_tensors="pt")).embeddings[0].numpy()
            e2 = ec.encode_batch(torch.from_numpy(a)[None]).squeeze().numpy()
        C[p] = (e1 / np.linalg.norm(e1), e2 / np.linalg.norm(e2))
    return C[p]
def cos(a, b): return (float(a[0] @ b[0]), float(a[1] @ b[1]))
def cent(ps):
    e = [emb(p) for p in ps]
    c1, c2 = np.mean([x[0] for x in e], 0), np.mean([x[1] for x in e], 0)
    return (c1 / np.linalg.norm(c1), c2 / np.linalg.norm(c2))
def pitch(p):
    a = load(p)
    f0, v, _ = librosa.pyin(a, fmin=65, fmax=420, sr=16000, frame_length=1024)
    f0 = f0[v & ~np.isnan(f0)]
    return (float(np.median(f0)), float(np.std(12 * np.log2(f0 / 100)))) if len(f0) > 5 else (None, None)
def sps(p, text):
    return N.syllables(text.split()) / (len(load(p)) / 16000)
EL = {(e, i): (t, p) for e, i, t, p in lines()}
pool = [p for k, (t, p) in EL.items() if k not in REF]
CEN = cent(pool)
held = sorted(glob.glob(R + "Voice_Test/elevenlabs_original/*.wav"))
out = {}
def summ(name, vals):
    v = np.array(vals)
    out[name] = dict(wavlm=round(float(v[:, 0].mean()), 3), ecapa=round(float(v[:, 1].mean()), 3),
                     wavlm_min=round(float(v[:, 0].min()), 3), ecapa_min=round(float(v[:, 1].min()), 3), n=len(v))
summ("ElevenLabs line vs ElevenLabs narrator (same voice: the ceiling)",
     [cos(emb(p), cent([q for q in pool if q != p])) for p in held])
fish = [p[:-10] + ".wav" for p in sorted(glob.glob(R + "bounce/clips/ep007_punch/audio/lines/*.fish.json"))][:12]
summ("Fish Audio 'roblox rant' (Episode 007 narrator) vs ElevenLabs narrator", [cos(emb(p), CEN) for p in fish])
edge = sorted(glob.glob(R + "bounce/clips/ep007_punch/audio/lines/*.mp3"))[:5]
summ("Microsoft voices (Brad, dealer) vs ElevenLabs narrator", [cos(emb(p), CEN) for p in edge])
summ("Original 62 s sample (with music) vs ElevenLabs narrator",
     [cos(emb(R + "assets/voices/danbloxstory_narrator/original_sample.mp3"), CEN)])
qs = sorted(glob.glob(R + "Voice_Test/qwen_same_lines/*.wav"))
summ("Qwen3-TTS (default style) vs ElevenLabs narrator, 8 held-out lines", [cos(emb(p), CEN) for p in qs])
summ("Qwen3-TTS vs the SAME line by ElevenLabs (8 pairs)",
     [cos(emb(q), emb(e)) for q, e in zip(qs, held)])
tk = sorted(glob.glob(R + "Voice_Test/Qwen_test_take*.wav"))
summ("Qwen3-TTS test text (Alex), 3 takes, vs ElevenLabs narrator", [cos(emb(p), CEN) for p in tk])
summ("Qwen3-TTS test takes vs each other (consistency)", [cos(emb(tk[i]), emb(tk[j])) for i in range(3) for j in range(i + 1, 3)])
meta = {"%s_%02d" % k: v[0] for k, v in EL.items()}
rows = []
for q, e in zip(qs, held):
    i = os.path.basename(q)[:-4]
    t = meta[i]
    pe, pq = pitch(e), pitch(q)
    rows.append(dict(line=i, text=t, el_seconds=round(len(load(e)) / 16000, 2), qwen_seconds=round(len(load(q)) / 16000, 2),
                     el_sps=round(sps(e, t), 2), qwen_sps=round(sps(q, t), 2), el_f0=round(pe[0] or 0), qwen_f0=round(pq[0] or 0),
                     el_var=round(pe[1] or 0, 2), qwen_var=round(pq[1] or 0, 2),
                     wavlm=round(cos(emb(q), emb(e))[0], 3), ecapa=round(cos(emb(q), emb(e))[1], 3)))
out["pairs"] = rows
TT = ("Hi, my name is Alex, and I live in a town where every step costs one dollar. At first, I thought it was a joke. "
      "But when I took my first step, my phone immediately showed one dollar.")
out["takes"] = [dict(take=os.path.basename(p), seconds=round(len(load(p)) / 16000, 2), sps=round(sps(p, TT), 2),
                     f0=round(pitch(p)[0] or 0), var=round(pitch(p)[1] or 0, 2),
                     wavlm=round(cos(emb(p), CEN)[0], 3), ecapa=round(cos(emb(p), CEN)[1], 3)) for p in tk]
el_all = [p for k, (t, p) in EL.items()]
pe = [pitch(p) for p in held]
out["elevenlabs_held_pitch_median_hz"] = round(float(np.median([x[0] for x in pe if x[0]])))
out["qwen_held_pitch_median_hz"] = round(float(np.median([r["qwen_f0"] for r in rows if r["qwen_f0"]])))
json.dump(out, open(sys.argv[1], "w"), indent=1)
for k, v in out.items():
    if k not in ("pairs", "takes"): print(k, v)
for r in rows: print(r)
for r in out["takes"]: print(r)
