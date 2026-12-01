"""Quality control of a FINISHED video, before it is delivered. Every check reads the real exported MP4.

    python bounce/tools/qc.py <clip_dir> [--video path/to.mp4] [--out dir] [--timescale 1.15]
        -> qc.json, qc_sheet_NN.jpg in <clip> (or dir); exit 1 = FAIL. --timescale: the video was sped up after
        rendering by this factor (voice_style.py restyle)

FAIL (must be fixed, then the affected scenes re-rendered):
  format        H.264 video 1080x1920 at the clip's fps, AAC audio, yuv420p (plays everywhere)
  duration      at least 61 s (and the length the timeline says, +-0.6 s)
  frames        frame count = duration x fps (no missing frames)
  decode        a full decode of the file finds no errors
  black         no black frames anywhere (blackdetect); no "to be continued" card
  flash         no 1-6 frame flash of one flat colour between detailed frames (a camera passing through a hedge)
  story         complete-story rules (story_check.py): no cliffhanger text, the last line ends the story
  ending        the last spoken word ends >= 1.0 s before the video does (the characters get to react)
  hook          a line starts in the first 0.6 s
  audio         loudness -16..-12 LUFS integrated, true peak <= -0.5 dBTP, no silence longer than 2.5 s
  captions      every script word has a caption time, in order, inside the audio
  cast          every character in the plan has its avatar; every set exists
WARN:
  static        a stretch of 3+ s where the picture barely changes (freezedetect)
  sheets        contact sheets of the whole video (one tile every ~1.45 s) to look at: qc_sheet_NN.jpg
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, "bounce", "core")]
MIN_S = 61.0


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    r = _run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
              "stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,pix_fmt,sample_rate,channels,"
              "duration:"
              "format=duration", "-of", "json", path])
    return json.loads(r.stdout) if r.returncode == 0 else None


def blank_flashes(video, fps, max_run=6):
    """1-6 nearly featureless frames (one flat colour: a camera inside a hedge, a wall, the ground) between
    detailed frames: a flash the viewer sees. The caption band (below 57 % height) is ignored.
    -> [(start seconds, frames)]"""
    import numpy as np
    W, H = 54, 55
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "crop=iw:ih*0.57:0:0,scale=%d:%d,format=gray"
                        % (W, H), "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8)
    if not len(a):
        return []
    std = a[: len(a) // (W * H) * W * H].reshape(-1, H, W).astype(np.float32).reshape(-1, W * H).std(axis=1)
    flat = std < 4.0
    out, i, n = [], 0, len(std)
    while i < n:
        if flat[i]:
            j = i
            while j < n and flat[j]:
                j += 1
            if j - i <= max_run and i > 0 and j < n and std[i - 1] > 15 and std[j] > 15:
                out.append((i / float(fps), j - i))
            i = j
        else:
            i += 1
    return out


def run_qc(clip, video=None, out_dir=None, timescale=1.0):
    """timescale: the video was retimed by this factor after rendering (voice_style.py restyle): fps x factor,
    the timeline / factor."""
    video = video or os.path.join(clip, "out.mp4")
    out_dir = out_dir or clip
    res = []

    def add(name, ok, detail, level="FAIL"):
        res.append(dict(name=name, ok=bool(ok), level=level, detail=detail))

    plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
    tm = json.load(open(os.path.join(clip, "timings.json")))
    fps = int(plan.get("fps", 24))              # the episode's frame rate (30 for DanBloxStory episodes)
    expect = tm["duration"] + float(plan.get("tail", 0.0)) + float((plan.get("end_card") or {}).get("dur", 0.0))
    if timescale != 1.0:
        fps = fps * timescale
        expect = expect / timescale
        tm = dict(tm, times=[[a / timescale, b / timescale] for a, b in tm["times"]],
                  duration=tm["duration"] / timescale)

    if not os.path.exists(video):
        add("file", False, "no video at %s" % video)
        return res
    info = probe(video)
    if not info:
        add("format", False, "ffprobe cannot read the file")
        return res
    v = [s for s in info["streams"] if s["codec_type"] == "video"]
    a = [s for s in info["streams"] if s["codec_type"] == "audio"]
    dur = float(info["format"]["duration"])
    vf = v[0] if v else {}
    num, den = (int(x) for x in vf.get("r_frame_rate", "0/1").split("/"))
    vfps = num / den if den else 0
    fmt_ok = bool(v and a) and vf.get("codec_name") == "h264" and (vf.get("width"), vf.get("height")) == (1080, 1920) \
        and abs(vfps - fps) < 0.01 and a[0].get("codec_name") == "aac" and vf.get("pix_fmt") == "yuv420p"
    add("format", fmt_ok, "%s %sx%s %.3g fps %s, audio %s %s Hz" % (vf.get("codec_name"), vf.get("width"),
                                                                 vf.get("height"), vfps, vf.get("pix_fmt"),
                                                                 a[0].get("codec_name") if a else "none",
                                                                 a[0].get("sample_rate") if a else "-"))
    add("duration", dur >= MIN_S and abs(dur - expect) <= 0.6,
        "%.2f s (minimum %.0f s; the timeline says %.2f s)" % (dur, MIN_S, expect))
    nf = int(vf.get("nb_read_frames") or 0)
    adur = float(a[0].get("duration", 0) or 0) if a else 0.0
    add("frames", abs(nf - round(expect * fps)) <= 1, "%d frames (%.2f s at %.4g fps); the timeline needs %d" %
        (nf, nf / float(fps), fps, round(expect * fps)))
    d = _run(["ffmpeg", "-v", "error", "-i", video, "-f", "null", "-"])
    add("decode", d.returncode == 0 and not d.stderr.strip(), "clean" if not d.stderr.strip() else d.stderr[-300:])

    bl = _run(["ffmpeg", "-hide_banner", "-i", video, "-vf", "blackdetect=d=0.08:pix_th=0.06:pic_th=0.97",
               "-an", "-f", "null", "-"])
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bl.stderr)
    cut = plan.get("cut_to_black")          # a planned hard cut to black at the very end (the user's own ending)
    planned = [b_ for b_ in blacks if cut is not None and float(b_[0]) >= float(cut) - 0.1
               and float(b_[1]) >= dur - 0.1]
    blacks = [b_ for b_ in blacks if b_ not in planned]
    add("black", not blacks, ("none" if not blacks else "black frames at %s" %
                              ", ".join("%s-%s s" % b_ for b_ in blacks[:5]))
        + ("; planned cut to black at the end %s-%s s (plan \"cut_to_black\")" % planned[0] if planned else ""))
    fz = _run(["ffmpeg", "-hide_banner", "-i", video, "-vf", "freezedetect=n=-60dB:d=3", "-an", "-f", "null", "-"])
    frozen = re.findall(r"freeze_start: ([\d.]+)", fz.stderr)
    add("static", not frozen, "none" if not frozen else "3 s+ with almost no change at %s s" % ", ".join(frozen[:5]),
        "WARN")
    fl = blank_flashes(video, fps)
    add("flash", not fl, "none" if not fl else "%d blank flash(es) (camera inside something?) at %s s" % (
        len(fl), ", ".join("%.2f (%d fr)" % f for f in fl[:6])))

    import story_check
    sc = story_check.check(clip)
    add("story", not sc["fails"], "; ".join(sc["fails"]) or "complete story (%d lines, %d words)" %
        (sc["lines"], sc["words"]))
    card = (plan.get("end_card") or {}).get("text", "")
    add("no cliffhanger card", not (card and story_check.CLIFF.search(card)), card or "no end card")
    last_word_end = tm["times"][-1][1] if tm["times"] else 0
    add("ending", dur - last_word_end >= 1.0, "%.1f s after the last word" % (dur - last_word_end))
    first = tm["times"][0][0] if tm["times"] else 99
    add("hook", first <= 0.6, "first word at %.2f s" % first)

    lu = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-af", "ebur128=peak=true", "-f", "null", "-"])
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", lu.stderr)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", lu.stderr)
    I, tp = (float(I[-1]) if I else -99.0), (float(tp[-1]) if tp else 0.0)
    sil = _run(["ffmpeg", "-hide_banner", "-i", video, "-af", "silencedetect=noise=-50dB:d=2.5", "-f", "null", "-"])
    gaps = re.findall(r"silence_start: ([\d.]+)", sil.stderr)
    add("audio", -16.5 <= I <= -11.5 and tp <= -0.5 and not gaps,
        "%.1f LUFS, true peak %.1f dBTP, %s" % (I, tp, "no long silences" if not gaps else
                                               "silence at %s s" % ", ".join(gaps[:4])))

    import dialogue_voice as DV
    script = open(os.path.join(clip, "script.txt"), encoding="utf8").read()
    if DV.is_dialogue(script):
        sw = [w for it in DV.parse(script) if "speaker" in it for w in it["text"].split()]
    else:
        sw = [w for l in script.splitlines() if l.strip() and not l.startswith("#") for w in l.split()]
    tw = tm["words"]
    mono = all(tm["times"][i][0] <= tm["times"][i + 1][0] for i in range(len(tm["times"]) - 1))
    inside = all(0 <= t0 <= t1 <= tm["duration"] + 0.01 for t0, t1 in tm["times"])
    add("captions", sw == tw and mono and inside, "%d/%d words timed, %s, %s" % (
        len(tw), len(sw), "in order" if mono else "OUT OF ORDER", "inside the audio" if inside else "OUTSIDE"))

    import setinfo
    miss = []
    for role, av in plan.get("cast", {}).items():
        if not (os.path.isdir(os.path.join(ROOT, "assets", "avatars_classic", av)) or
                os.path.isdir(os.path.join(ROOT, "assets", "avatars", av))):
            miss.append("avatar %s (%s)" % (av, role))
    for b in plan.get("beats", []):
        st = b.get("set", "baseplate")
        try:
            setinfo.get(st)
        except Exception:
            if not os.path.exists(os.path.join(ROOT, "bounce", "render", "setlib", st + ".py")):
                miss.append("set " + st)
        for who in list(b.get("place", {})) + [d.get("who") for d in b.get("do", []) if d.get("who")]:
            if who not in plan.get("cast", {}):
                miss.append("role %s is not in the cast" % who)
    add("cast", not miss, "all characters and sets present, one avatar per role" if not miss else
        "; ".join(sorted(set(miss))[:6]))

    for f in glob.glob(os.path.join(out_dir, "qc_sheet_*.jpg")):
        os.remove(f)
    per = 28
    n = max(1, int(dur / 1.45))
    for k in range(0, n, per):
        t0 = k * 1.45
        _run(["ffmpeg", "-v", "error", "-y", "-ss", "%.2f" % t0, "-i", video, "-vf",
              "fps=1/1.45,scale=216:384,tile=7x4", "-frames:v", "1",
              os.path.join(out_dir, "qc_sheet_%02d.jpg" % (k // per + 1))])
    sheets = sorted(glob.glob(os.path.join(out_dir, "qc_sheet_*.jpg")))
    add("sheets", bool(sheets), "%d contact sheet(s): %s" % (len(sheets), ", ".join(os.path.basename(s)
                                                                                 for s in sheets)), "WARN")
    return res


def main(argv):
    clip = os.path.abspath(argv[0])
    video = argv[argv.index("--video") + 1] if "--video" in argv else None
    out_dir = os.path.abspath(argv[argv.index("--out") + 1]) if "--out" in argv else clip
    ts = float(argv[argv.index("--timescale") + 1]) if "--timescale" in argv else 1.0
    res = run_qc(clip, video, out_dir, ts)
    failed = [r for r in res if not r["ok"] and r["level"] == "FAIL"]
    for r in res:
        tag = "ok  " if r["ok"] else ("FAIL" if r["level"] == "FAIL" else "warn")
        print("  %s %-20s %s" % (tag, r["name"], r["detail"]))
    out = dict(video=video or os.path.join(clip, "out.mp4"), passed=not failed, checks=res)
    json.dump(out, open(os.path.join(out_dir, "qc.json"), "w"), indent=1)
    print("QC %s (%d checks, %d failed) -> %s" % ("PASSED" if not failed else "FAILED", len(res), len(failed),
                                                 os.path.join(out_dir, "qc.json")))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
