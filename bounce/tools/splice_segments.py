"""Splice re-rendered segments into a finished video (no full re-render): fix a few shots after QC.

For each fixed segment: its frames (raw renders, as the pod's story_render receives them) are graded with the same
grade ("vivid"), the captions are burned by the same code (post.captions, the same caption data as story_render),
and the frames replace that segment's frames exactly (trim / concat by frame number). The sound is untouched.

    python bounce/tools/splice_segments.py <clip name> <in.mp4> <out.mp4> <dir with s<i>.mp4> seg [seg ...]

Each s<i>.mp4 holds segment i's raw frames at final quality (e.g. from remote_gpu/fix_segments.py). Episode 005
used it to repair 9 beats for $0.13 instead of a second full render.
"""
import glob, json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = ROOT + "/bounce/clips/" + sys.argv[1]
sys.path[:0] = [ROOT + "/bounce/tools", ROOT + "/bounce/core", ROOT + "/bounce/moves", ROOT + "/bounce/camera"]
import grade, post, plan_story  # noqa: E402
SRC, DST, HERE, SEGS = sys.argv[2], sys.argv[3], os.path.abspath(sys.argv[4]), [int(x) for x in sys.argv[5:]]
FPS, SEGMENTS, frames_of, _ = plan_story.load(CLIP)
PLAN = json.load(open(CLIP + "/plan.json"))
tm = json.load(open(CLIP + "/timings.json"))
words, times = tm["words"], tm["times"]
caps = []
for k, w in enumerate(words):                                     # = story_render step 3
    t0 = times[k][0]
    t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
    raw = w.strip('".,!?;:¿¡“”')
    text = raw.lower()
    hl = {h.lower() for h in PLAN.get("highlight", [])}
    if text:
        st = {"reference": "ref_word", "reference2": "ref2_word", "reference3": "ref3_word"}.get(PLAN.get("captions"), "word")
        shown = raw.replace("’", "'") if st in ("ref2_word", "ref3_word") else text
        caps.append([t0, t1, shown, st + "_hl" if text in hl or text.strip("'") in hl else st])
_pl = plan_story.Plan(CLIP)
for _b in _pl.p["beats"]:
    for _tx in _b.get("texts", []):
        _t0 = _b["_t0"] + plan_story._at(_b, _tx[0], _b["_t0"])
        caps.append([_t0, _t0 + float(_tx[2] if len(_tx) > 2 else 1.2), _tx[1], "comic"])
data = dict(fps=FPS, captions=caps, effects=[])
work = os.path.join(HERE, "splice_frames")
shutil.rmtree(work, ignore_errors=True)
os.makedirs(work)
runs = []
for i in SEGS:
    f0, f1 = frames_of(SEGMENTS[i][1], SEGMENTS[i][2])
    raw = os.path.join(HERE, "raw_s%d" % i)
    shutil.rmtree(raw, ignore_errors=True)
    os.makedirs(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "s%d.mp4" % i), "-pix_fmt", "rgb24",
                    os.path.join(raw, "%04d.png")], check=True)
    src = sorted(glob.glob(os.path.join(raw, "*.png")))
    if len(src) != f1 - f0:
        sys.exit("segment %d: %d frames, expected %d" % (i, len(src), f1 - f0))
    beat_grade = PLAN["beats"][i].get("grade")
    pairs = [(s, os.path.join(work, "%04d.png" % (f0 + k + 1)), beat_grade) for k, s in enumerate(src)]
    grade.grade_files(pairs, PLAN.get("grade", "vivid"))
    runs.append((f0 + 1, f1))                                        # global 1-based frames f0+1 .. f1
    print("segment %d: frames %d-%d graded" % (i, f0 + 1, f1), flush=True)
post.captions(work, data)
print("captions burned", flush=True)
total = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout)
runs.sort()
inputs, chains, parts, cur = ["-i", SRC], [], [], 1
chains.append("[0:v]split=%d%s" % (len(runs) + 1, "".join("[o%d]" % k for k in range(len(runs) + 1))))
for k, (a, b) in enumerate(runs):
    clip = os.path.join(HERE, "fixrun%d.mp4" % k)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(a), "-i",
                    os.path.join(work, "%04d.png"), "-frames:v", str(b - a + 1), "-c:v", "libx264", "-crf", "8",
                    "-pix_fmt", "yuv420p", clip], check=True)
    inputs += ["-i", clip]
    chains.append("[o%d]trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS[p%d]" % (k, cur - 1, a - 1, k))
    chains.append("[%d:v]setpts=PTS-STARTPTS[r%d]" % (k + 1, k))
    parts += ["[p%d]" % k, "[r%d]" % k]
    cur = b + 1
chains.append("[o%d]trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS[pe]" % (len(runs), cur - 1, total))
parts.append("[pe]")
chains.append("%sconcat=n=%d:v=1:a=0[v]" % ("".join(parts), len(parts)))
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(chains), "-map", "[v]",
                "-map", "0:a", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
                "-r", str(FPS), "-c:a", "copy", DST], check=True)
n2 = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                         "stream=nb_read_frames", "-of", "csv=p=0", DST], capture_output=True, text=True).stdout)
print("frames: original %d, fixed %d -> %s" % (total, n2, DST), flush=True)
