"""Render a segmented story clip end to end.

    python bounce/tools/story_render.py <clip_dir> [--res 540x960] [--samples 12] [--quality preview|final]
                                        [--segs 0,3,5] [--only-post]

<clip_dir>/story.py defines SEGMENTS and build(index); timings.json holds word times; audio/vo.wav the voice.
Steps: each segment -> run.py (frames in <clip>/segs/<i>/frames) -> joined into <clip>/frames (absolute numbering)
-> word captions (1-2 words, just below the middle) -> sfx.json from the segments' "sfx" effects + impacts
-> audio mix (audio_tools/mix.py) -> <clip>/out.mp4.
"""
import argparse
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
sys.path.insert(0, HERE)
import post  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--res", default="540x960")
ap.add_argument("--samples", type=int, default=12)
ap.add_argument("--quality", default=None)
ap.add_argument("--segs", default=None)
ap.add_argument("--only-post", action="store_true")
ap.add_argument("--ambience", action="store_true", help="add per-set ambience beds (off by default: user 2026-11-18)")
ap.add_argument("--jobs", type=int, default=3, help="segments rendered at the same time")
ap.add_argument("--grade", default=None, help="colour grade preset from grade.py, or none (default: plan.json "
                                           "\"grade\", else vivid)")
ap.add_argument("--music-db", default=None, help="music bed level under the voice, dB (default: plan.json "
                                                "\"music_db\", else 21)")
ap.add_argument("--audio-only", action="store_true", help="no pictures: bake the scenes (no render), rebuild the "
                "sound events and the mix; with STEMS_DIR set, also write the separate tracks (voice_tools.py export)")
ap.add_argument("--gpu", action="store_true", help="draw the frames on the GPU server (settings.json remote_gpu)")
ap.add_argument("--local", action="store_true", help="draw the frames on this computer even if remote_gpu.use")
args = ap.parse_args()
if args.gpu or args.local:
    os.environ["TSE_RENDER"] = "remote" if args.gpu else "local"
clip = os.path.abspath(args.clip)

spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)
FPS = story.FPS
_pp = os.path.join(clip, "plan.json")
PLAN = json.load(open(_pp, encoding="utf8")) if os.path.exists(_pp) else {}
args.grade = args.grade or PLAN.get("grade", "vivid")
args.ambience = args.ambience or bool(PLAN.get("ambience"))      # plan "ambience": true = quiet place sounds
music_db_cli = args.music_db
args.music_db = str(args.music_db or PLAN.get("music_db", 21))
segs = list(range(len(story.SEGMENTS))) if not args.segs else [int(s) for s in args.segs.split(",")]

# ------------------------------------------------------------------ 1. render segments
if args.audio_only:                     # only the bakes are needed (sound events come from the animation)
    for i in segs:
        if not os.path.exists(os.path.join(clip, "segs", str(i), "bake.json")):
            subprocess.run([sys.executable, os.path.join(B, "run.py"), os.path.join(clip, "story.py"), "--fps",
                            str(FPS), "--curves", "--out", os.path.join(clip, "segs", str(i))],
                           env=dict(os.environ, SEG=str(i)), check=True, capture_output=True)
elif not args.only_post:
    from concurrent.futures import ThreadPoolExecutor
    sys.path.insert(0, ROOT)
    from remote_gpu import client as rgpu
    if rgpu.enabled():                 # sync the project and pick the engine once; the segments reuse both
        try:
            args.jobs = rgpu.prepare()
        except rgpu.RemoteError as e:
            sys.exit("GPU server: %s" % e)

    def render_seg(i):
        out = os.path.join(clip, "segs", str(i))
        cmd = [sys.executable, os.path.join(B, "run.py"), os.path.join(clip, "story.py"), "--fps", str(FPS),
               "--res", args.res, "--samples", str(args.samples), "--sheet-only", "--out", out]
        if args.quality:
            cmd += ["--quality", args.quality]
        env = dict(os.environ, SEG=str(i))
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        ok = "done ->" in r.stdout
        print("segment %d %s %s" % (i, story.SEGMENTS[i][0], "ok" if ok else "FAILED"), flush=True)
        if not ok:
            print(r.stdout[-2000:], r.stderr[-2000:], flush=True)
        return ok

    with ThreadPoolExecutor(max(1, args.jobs)) as ex:
        results = list(ex.map(render_seg, segs))
    if not all(results):
        sys.exit(1)

# ------------------------------------------------------------------ 2. join frames
fdir = os.path.join(clip, "frames")
os.makedirs(fdir, exist_ok=True)
for f in ([] if args.audio_only else glob.glob(os.path.join(fdir, "*.png"))):     # audio-only never touches frames
    os.remove(f)
import foley  # noqa: E402
sfx, pairs, amb = [], [], []
prev_set = None
for i, (name, t0, t1, set_name, fn) in enumerate(story.SEGMENTS):
    f0, f1 = story.frames_of(t0, t1)
    src = [] if args.audio_only else sorted(glob.glob(os.path.join(clip, "segs", str(i), "frames", "*.png")))
    if len(src) != f1 - f0 and not args.audio_only:
        print("segment %d has %d frames, expected %d" % (i, len(src), f1 - f0))
    beat_grade = None                                  # plan beat "grade" (e.g. "flashback") overrides the plan's
    if name.startswith("b") and name[1:].isdigit() and int(name[1:]) < len(PLAN.get("beats", [])):
        beat_grade = PLAN["beats"][int(name[1:])].get("grade")
    for k, s in enumerate(src[: f1 - f0]):
        pairs.append((s, os.path.join(fdir, "%04d.png" % (f0 + k + 1)), beat_grade))
    bake = json.load(open(os.path.join(clip, "segs", str(i), "bake.json")))
    base = f0 / FPS
    fx, bed = foley.segment(bake, base, set_name, prev_set)
    sfx += fx
    if bed and args.ambience:          # ambience beds read as hiss/noise to the user: off unless asked for
        amb.append(bed)
    prev_set = set_name
    for e in bake.get("effects", []):
        if e["kind"] == "sfx":
            sfx.append([round(base + e["t"], 3), e["name"], e.get("gain", 1.0), e.get("dur")])
if args.audio_only:
    pass
elif args.grade != "none":
    import grade
    grade.grade_files(pairs, args.grade)
else:
    for s, d, _g in pairs:
        shutil.copyfile(s, d)
snd = PLAN.get("sound") or {}           # plan "sound": clock ticks, heartbeats, extra one-shots (absolute s)
tk = snd.get("ticks")
if tk:                                   # {"t0", "t1", "period", "gain": [[t, g], ...]}: tick-tock, gain ramps
    def _g(t):
        pts = tk.get("gain", [[0.0, 0.3]])
        if t <= pts[0][0]:
            return pts[0][1]
        for (a0, g0), (a1, g1) in zip(pts, pts[1:]):
            if t <= a1:
                return g0 + (g1 - g0) * (t - a0) / max(1e-6, a1 - a0)
        return pts[-1][1]
    t, k = tk.get("t0", 0.0), 0
    per = tk.get("period", 1.0)
    while t < tk.get("t1", 1e9):
        sfx.append([round(t, 3), "clock_tick" if k % 2 == 0 else "clock_tock", round(_g(t), 3), None])
        t += per
        k += 1
for t, g in snd.get("heartbeats", []):
    sfx.append([t, "heartbeat", g, None])
for e in snd.get("extra", []):
    sfx.append([e[0], e[1], e[2] if len(e) > 2 else 0.8, e[3] if len(e) > 3 else None])
sfx.sort(key=lambda e: e[0])
json.dump(sfx, open(os.path.join(clip, "sfx.json"), "w"))
json.dump(amb, open(os.path.join(clip, "amb.json"), "w"))

# ------------------------------------------------------------------ 3. word captions (one word at a time, lowercase)
tm = json.load(open(os.path.join(clip, "timings.json")))
words, times = tm["words"], tm["times"]
cp = os.path.join(clip, "captions.json")       # a dub (tools/dub.py): staging keeps the source words, captions
if os.path.exists(cp):                         # show the spoken language
    c = json.load(open(cp, encoding="utf8"))
    words, times = c["words"], c["times"]
caps = []
for k, w in enumerate(words):
    t0 = times[k][0]
    t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
    raw = w.strip('".,!?;:¿¡\u201c\u201d')
    text = raw.lower()
    hl = {h.lower() for h in PLAN.get("highlight", [])}      # plan "highlight": key words in yellow
    if text:
        st = {"reference": "ref_word", "reference2": "ref2_word", "reference3": "ref3_word"}.get(PLAN.get("captions"), "word")
        shown = raw.replace("\u2019", "'") if st in ("ref2_word", "ref3_word") else text    # own case (ep 002+)
        caps.append([t0, t1, shown, st + "_hl" if text in hl or text.strip("'") in hl else st])
try:                                           # comic sound-effect words: plan beat "texts": [["w3", "KNOCK", 1.2]]
    sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
    import plan_story as _ps
    _pl = _ps.Plan(clip)
    for _b in _pl.p["beats"]:
        for _tx in _b.get("texts", []):
            _t0 = _b["_t0"] + _ps._at(_b, _tx[0], _b["_t0"])
            caps.append([_t0, _t0 + float(_tx[2] if len(_tx) > 2 else 1.2), _tx[1], "comic"])
except Exception as _e:                        # never lose the captions over a comic word
    print("comic texts skipped:", _e)
data = dict(fps=FPS, captions=caps, effects=[])
if not args.audio_only:
    post.captions(fdir, data)

# ------------------------------------------------------------------ 4. audio + encode
total = tm["duration"] + float(PLAN.get("tail", 0.0))   # the closing image after the last line keeps its sound
card = PLAN.get("end_card")              # {"text": "TO BE CONTINUED...", "dur": 2.0}: hard cut to black + title
if card and args.audio_only:              # same length, but never touch the frames
    total += float(card.get("dur", 2.0))
elif card:
    total += post.end_card(fdir, FPS, int(round(tm["duration"] * FPS)), card)
if not args.audio_only:                   # the sound must never be shorter than the picture: "-shortest" on the
    _nfr = len([f for f in os.listdir(fdir) if f.endswith(".png")])     # final mux would cut the copied video a
    total = max(total, _nfr / float(FPS) + 0.5 / FPS)                    # few frames early (Episode 004 preview)
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import signature_music  # noqa: E402
menv = signature_music.mix_env(clip, total, PLAN, music_db_cli)    # the signature soundtrack (unless the plan says
rep = menv.pop("_report", None)                                      # "soundtrack": "generated")
if rep:
    print("signature soundtrack: %d seamless jumps, fades out at %.2f s%s" % (rep["jumps"], total,
                                                                         "  (CLICK CHECK FAILED)" if rep["clicks"] else ""))
mixenv = dict(os.environ, MUSIC_DB=args.music_db)
mixenv.update(menv)                                                   # the signature bed's own level wins
subprocess.run([sys.executable, os.path.join(ROOT, "audio_tools", "mix.py"), "%.3f" % total], cwd=clip,
               check=True, env=mixenv)
if args.audio_only:
    print("audio done ->", os.path.join(clip, "audio", "final_audio.wav"))
    sys.exit(0)
post.sheet(fdir, clip, FPS, per=FPS * 3, cols=8, w=120)
silent = os.path.join(clip, "silent.mp4")
post.encode(fdir, silent, FPS)
out = os.path.join(clip, "out.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", os.path.join(clip, "audio", "final_audio.wav"),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
print("done ->", out)
