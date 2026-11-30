"""One command for a whole "In this world" Short (bounce engine). Run from the project folder.

    python make_video.py new <name> --script my_script.txt      start a video from YOUR script (or --text "...")
    python make_video.py new <name>                             empty folder; write script.txt yourself / with the skill
    python make_video.py voice <name> [--target 89]             makes the narration from script.txt (free voice by
                                                                default, see settings.json) -> vo.wav + word timings,
                                                                then the house voice style (1.15x, +2 semitones).
                                                                Your own recording at audio/vo_raw.mp3 always wins.
                                                                --redo makes a new voice even if one exists.
    python make_video.py check <name>                           every beat: picture matches the line, collisions
                                                                (incl. extras/creatures), hook motion, cut rate,
                                                                camera (back of head, blocked, tiny, edge, inside)
    python make_video.py preview <name>                         540x960 render + contact sheets (fast)
    python make_video.py final <name>                           1080x1920 final -> bounce/clips/<name>/out.mp4
    python make_video.py cast                                   list the characters you can use
    python make_video.py demo [--final]                         make the built-in test video (checks everything works)
    python make_video.py post <name>                            redo grade / captions / sound mix only
    python make_video.py restyle <name>                         an episode rendered before the voice style: styled
                                                                voice (settings.json "voice_style") + the video
                                                                retimed to match (every frame kept, no render),
                                                                effects moved, music stretched -> <name>_final.mp4
    python make_video.py voices <name> export                   voices / music / effects / ambience as separate
                                                                WAVs, one track per character, every line alone,
                                                                voice_timing.json (made automatically by produce)
    python make_video.py voices <name> replace <folder>         changed voice WAVs back in: aligned word by word,
                                                                remixed, audio swapped without re-rendering ->
                                                                out_new_voices.mp4 (+ report, QC)
    python make_video.py dub <name>_es                          translated copy of a finished clip: needs
                                                                beats_es.json (one line per source beat); voice from
                                                                audio/vo_raw.* or the voice in settings.json; reuses the
                                                                source staging + music; then check + final as usual

Files in bounce/clips/<name>/: script.txt, plan.json (staging, see bounce/tools/plan_story.py), story.py (generated
stub; a hand-written story.py also works), audio/vo_raw.*, audio/music.wav (instrumental), timings.json, out.mp4.
Full rules: bounce/STORY_PIPELINE.md.
"""
import argparse
import glob
import json
import math
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(ROOT, "bounce")
CLIPS = os.path.join(B, "clips")
STUB = '''import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story  # noqa: E402
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
'''


def clip_dir(name):
    return os.path.join(CLIPS, name)


def cmd_new(a):
    d = clip_dir(a.name)
    os.makedirs(os.path.join(d, "audio"), exist_ok=True)
    raw = a.text or (open(a.script, encoding="utf8").read() if a.script else "")
    sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
    import dialogue_voice as DV
    dialogue = DV.is_dialogue(raw)
    text = raw.strip() + "\n" if dialogue else re.sub(r"\s+", " ", raw).strip()   # dialogue keeps its lines
    if text.strip():
        open(os.path.join(d, "script.txt"), "w", encoding="utf8").write(text)
    if not os.path.exists(os.path.join(d, "story.py")):
        open(os.path.join(d, "story.py"), "w").write(STUB)
    pp = os.path.join(d, "plan.json")
    if text.strip() and not os.path.exists(pp):
        if dialogue:      # skeleton: one beat per spoken line (group lines of one scene into one beat when staging)
            items = [it for it in DV.parse(text) if "speaker" in it]
            beats = [dict(text=it["text"], set="baseplate", place={}, do=[]) for it in items]
            cast = {sp: "" for sp in dict.fromkeys(it["speaker"] for it in items)}
        else:             # skeleton: one beat per sentence, to be staged (set, place, do) by the assistant
            sents = re.findall(r"[^.!?]+[.!?\"]*", text)
            beats = [dict(text=s.strip(), set="baseplate", place={}, do=[]) for s in sents if s.strip()]
            cast = {}
        json.dump(dict(cast=cast, beats=beats), open(pp, "w", encoding="utf8"), indent=2)
    print("ready:", d)
    print("next: stage plan.json (sets, places, actions), then: python make_video.py voice", a.name,
          "   (or put your own recording at audio/vo_raw.mp3 first)")


def make_voice(d):
    sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
    import make_voice as MV
    MV.make(d)
    return True


def cmd_voice(a):
    d = clip_dir(a.name)
    if not os.path.exists(os.path.join(d, "script.txt")):
        sys.exit("no script.txt in %s yet: run  python make_video.py new %s --script your_script.txt" % (d, a.name))
    sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
    import dialogue_voice as DV
    if DV.is_dialogue(open(os.path.join(d, "script.txt"), encoding="utf8").read()):
        DV.make(d)                     # every character in their own voice; timings straight from the TTS
        _voice_style(d)
        return
    # ignore empty/broken files left behind by a voice attempt that failed
    have = [p for p in glob.glob(os.path.join(d, "audio", "vo_raw.*")) if os.path.getsize(p) >= 2000]
    if not have or a.redo:
        make_voice(d)
    subprocess.run([sys.executable, os.path.join(B, "tools", "vo_prep.py"), d, os.path.join(d, "script.txt"),
                    str(a.target)], check=True)
    _voice_style(d)


def _voice_style(d):
    """the house voice style (settings.json "voice_style": 1.15x, +2 semitones) on the new voice + its word timings,
    before anything is staged, so the animation is built on the styled voice."""
    sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
    import voice_style
    r = voice_style.style_clip(d)
    if r and not r.get("already"):
        print("voice style: %.2fx speed, %+g semitones (formants kept), %.1f LUFS -> %.1f s"
              % (r["speed"], r["semitones"], r["lufs"], r["seconds"]))


def cmd_dub(a):
    d = clip_dir(a.name)
    cfg = glob.glob(os.path.join(d, "beats_*.json"))
    if not cfg:
        sys.exit("write " + os.path.join(d, "beats_es.json") + " first (see bounce/tools/dub.py)")
    c = json.load(open(cfg[0], encoding="utf8"))
    open(os.path.join(d, "script.txt"), "w", encoding="utf8").write(" ".join(c["beats"]))
    os.makedirs(os.path.join(d, "audio"), exist_ok=True)
    if not glob.glob(os.path.join(d, "audio", "vo_raw.*")):
        make_voice(d)   # tip: pick a voice that speaks the language in settings.json first
    subprocess.run([sys.executable, os.path.join(B, "tools", "dub.py"), d], check=True)


def _story(d):
    import importlib.util
    spec = importlib.util.spec_from_file_location("story_" + os.path.basename(d), os.path.join(d, "story.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _prop_xyz(path, t):
    """Position of a moving prop at time t from its path [(t, x, y, yaw[, z]), ...] (clamped at the ends)."""
    keys = sorted(path, key=lambda k: k[0])
    pt = lambda k: (k[1], k[2], k[4] if len(k) > 4 else 0.0)
    if t <= keys[0][0]:
        return pt(keys[0])
    for k0, k1 in zip(keys, keys[1:]):
        if t <= k1[0]:
            u = (t - k0[0]) / max(1e-6, k1[0] - k0[0])
            return tuple(a + (b - a) * u for a, b in zip(pt(k0), pt(k1)))
    return pt(keys[-1])


def _hook_action(S, secs=1.0, fps=24):
    """Does something big happen in the hook's first second? Any of: a person moves 2.5+ studs (run, fall, launch,
    crowd surge; measured as the farthest point from where they started, so a fall-and-bounce counts), a moving
    prop travels 2.5+ studs (crash, thrown object, vehicle), or a body visibly changes size (girth 0.3+)."""
    fr = S.bake(fps)["frames"][:int(secs * fps)]
    people = size = 0.0
    for n in fr[0]["actors"]:
        p0, g0 = fr[0]["actors"][n]["loc"], fr[0]["actors"][n].get("girth", 0.0)
        for f in fr:
            people = max(people, math.dist(p0, f["actors"][n]["loc"]))
            size = max(size, abs(f["actors"][n].get("girth", 0.0) - g0))
    props = 0.0
    for p in S.props:
        if p.get("path") and len(p["path"]) > 1:
            q0 = _prop_xyz(p["path"], 0.0)
            props = max(props, max(math.dist(q0, _prop_xyz(p["path"], j / fps)) for j in range(len(fr))))
    ok = people >= 2.5 or props >= 2.5 or size >= 0.3
    return ok, "people move max %.1f studs, props %.1f, size change %.2f" % (people, props, size)


def cmd_check(a):
    """Build every beat without rendering. Problems: collisions, a hook with no motion in its first second,
    shots longer than 3 s, unknown sets."""
    d = clip_dir(a.name)
    sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
    import setinfo
    st = _story(d)
    bad = 0
    sys.path.insert(0, os.path.join(B, "tools"))
    pp = os.path.join(d, "plan.json")
    if os.path.exists(pp):                  # the picture shows what the line says (user rule 2026-11-19)
        sys.path.insert(0, os.path.join(B, "tools"))
        import picture_check
        for i, missing, waived, warn in picture_check.check_plan(json.load(open(pp, encoding="utf8"))):
            for word, need in missing:
                bad += 1
                print("beat %2d PICTURE: the line says %r but the beat stages none of: %s" % (i, word, need))
            for word, why in waived:
                print("beat %2d picture waiver %r: %s   <- show the user" % (i, word, why))
            for x in warn:
                print("beat %2d picture warning: %s" % (i, x))
    for i, seg in enumerate(st.SEGMENTS):
        name, t0, t1, set_name = seg[:4]
        os.environ["SEG"] = str(i)
        S = st.build(i)
        msgs = []
        if set_name.replace("_night", "") not in setinfo.SETS and set_name not in setinfo.SETS:
            msgs.append("unknown set %r: build it (render/setlib) first" % set_name)
        for t, x, y, ov in S.collisions():
            msgs.append("bodies overlap: %s + %s at %.2fs (%.2f studs)" % (x, y, t, ov))
        import shot_check                     # camera + extras/creature checks (OLD_VIDEO_ISSUES.md 10-18)
        msgs += shot_check.check(S)
        cuts = sorted([c[0] for c in S.cuts] + [S.duration])
        for c0, c1 in zip(cuts, cuts[1:]):
            if c1 - c0 > 3.05:
                msgs.append("shot %.1f-%.1fs is %.1fs long (max 3 s)" % (c0, c1, c1 - c0))
        if i == 0:
            ok, what = _hook_action(S, fps=st.FPS)
            if not ok:
                msgs.append("HOOK: nothing big happens in the first second (%s): stage this premise's own action "
                            "at w0 (a fall, crowd surge, crash, prop flying in, growing...)" % what)
        print("beat %2d %-14s %5.2f-%5.2f %-16s %s" % (i, name, t0, t1, set_name, "ok" if not msgs else ""))
        for m in msgs:
            print("    - " + m)
        bad += len(msgs)
    print("\n%d problem(s)" % bad)


def _render(a, extra):
    d = clip_dir(a.name)
    subprocess.run([sys.executable, os.path.join(B, "tools", "story_render.py"), d] + extra, check=True)


def cmd_demo(a):
    """The test video: copies examples/demo into bounce/clips/demo, then voice, check and a quick render."""
    import shutil
    d = clip_dir("demo")
    os.makedirs(os.path.join(d, "audio"), exist_ok=True)
    for f in ("script.txt", "plan.json"):
        shutil.copy(os.path.join(ROOT, "examples", "demo", f), os.path.join(d, f))
    if not os.path.exists(os.path.join(d, "story.py")):
        open(os.path.join(d, "story.py"), "w").write(STUB)
    a.name, a.target, a.redo = "demo", 15.0, False
    print("1/3 making the voice...")
    cmd_voice(a)
    print("2/3 checking the staging...")
    cmd_check(a)
    print("3/3 drawing the video (about 1-5 minutes)...")
    if a.final:
        _render(a, ["--res", "1080x1920", "--samples", "24", "--quality", "final", "--jobs", a.jobs])
    else:
        _render(a, ["--res", "540x960", "--samples", "8", "--jobs", "4"])
    print()
    print("YOUR TEST VIDEO IS READY: " + os.path.join(d, "out.mp4"))


def cmd_produce(a):
    """The whole production after the story and plan are written: story check -> voices -> real-length check ->
    staging check -> music -> GPU render on the pod (or this computer) -> download, verify, QC, backup -> pod off.
    Every step that is already done and unchanged is skipped (resume after an interruption)."""
    d = clip_dir(a.name)
    tools = os.path.join(B, "tools")
    print("1/6 story check")
    if subprocess.run([sys.executable, os.path.join(tools, "story_check.py"), d]).returncode != 0:
        sys.exit("fix the story first (see FAIL above)")
    print("2/6 voices")
    tj = os.path.join(d, "timings.json")
    if a.redo or not os.path.exists(tj) or os.path.getmtime(tj) < os.path.getmtime(os.path.join(d, "script.txt")):
        cmd_voice(a)
    dur = json.load(open(tj))["duration"]
    pj = os.path.join(d, "plan.json")
    plan = json.load(open(pj, encoding="utf8")) if os.path.exists(pj) else {}
    total = dur + float(plan.get("tail", 0.0))
    print("   the story is %.1f s long (from the real audio)" % total)
    if total < 61.0:
        sys.exit("the video would be %.1f s: at least 61 s is required. Add story (a scene, a reaction, a twist), "
                 "never filler or silence." % total)
    if not plan:
        sys.exit("write plan.json next (make-town-video skill), then run produce again")
    print("3/6 staging check")
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cmd_check(a)
    out = buf.getvalue()
    print("\n".join(l for l in out.splitlines() if "problem" in l or "FAIL" in l or "waiver" in l))
    if "\n0 problem(s)" not in out:
        print(out)
        sys.exit("fix every staging problem above, then run produce again")
    sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
    import signature_music
    if plan.get("soundtrack") == "generated" or not signature_music.config().get("enabled", True):
        if plan.get("music"):
            print("4/6 music (this episode's own generated music)")
            subprocess.run([sys.executable, os.path.join(ROOT, "audio_tools", "suspense_audio.py"), "music", d],
                           check=True)
    else:
        print("4/6 music: the signature soundtrack (%s), looped to the length when the sound is mixed"
              % os.path.basename(signature_music.config()["file"]))
    sys.path.insert(0, ROOT)
    import settings
    if (settings.load().get("runpod") or {}).get("pod_id") and not a.local:
        print("5/6 render on the Runpod GPU (starts the pod, stops it when done)")
        from remote_gpu import runpod_pod
        rc = runpod_pod.main(["render", a.name])
        if rc:
            sys.exit("the GPU render did not finish cleanly (see above)")
    else:
        print("5/6 render on this computer")
        _render(a, ["--res", "1080x1920", "--samples", "24", "--quality", "final", "--jobs", a.jobs])
        print("6/6 quality control")
        if subprocess.run([sys.executable, os.path.join(tools, "qc.py"), d]).returncode != 0:
            sys.exit("the video FAILED quality control (see above)")
    print("+ voice export (separate voices, music, effects, ambience + timing data, for voice changes later)")
    try:
        sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
        import voice_tools
        r = voice_tools.export(a.name)
        print("   -> %s" % r["zip"])
    except (Exception, SystemExit) as e:                                                 # noqa: BLE001
        print("   voice export skipped (%s): run  python make_video.py voices %s export" % (e, a.name))
    print("\nDONE: %s" % os.path.join(d, "out.mp4"))


def cmd_cast():
    """Every character you can put in a video (assets/avatars_classic/<name>)."""
    base = os.path.join(ROOT, "assets", "avatars_classic")
    names = sorted(n for n in os.listdir(base) if os.path.exists(os.path.join(base, n, "avatar.json")))
    roles = {}
    for n in names:
        spec = os.path.join(ROOT, "avatars_classic", n + ".json")
        if os.path.exists(spec):
            roles[n] = json.load(open(spec, encoding="utf8")).get("role", "")
    print("%d characters (picture of all of them: assets/cast_lineup.jpg; after adding characters: python tools/cast_picture.py):" % len(names))
    for n in names:
        print("  %-12s %s" % (n, roles.get(n, "")))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "gpu":       # python make_video.py gpu keygen|connect|setup|...
        sys.path.insert(0, ROOT)
        from remote_gpu import client
        sys.exit(client.main(sys.argv[2:]))
    if len(sys.argv) > 1 and sys.argv[1] == "restyle":   # restyle <name>: house voice style on a rendered episode
        sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
        import voice_style
        sys.exit(voice_style.main(["restyle"] + sys.argv[2:]))     # restyle <name> [--signature]
    if len(sys.argv) > 1 and sys.argv[1] == "voices":    # voices <name> export | replace <folder> | selftest
        sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
        import voice_tools
        sys.exit(voice_tools.main(sys.argv[2:]))
    if len(sys.argv) > 1 and sys.argv[1] == "pod":       # Runpod pod over HTTPS only: status|setup|check|render ...
        sys.path.insert(0, ROOT)
        from remote_gpu import runpod_pod
        sys.exit(runpod_pod.main(sys.argv[2:]))
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["new", "voice", "check", "preview", "final", "post", "dub", "cast", "demo",
                                    "gpu", "pod", "produce", "qc", "voices"])
    ap.add_argument("name", nargs="?")
    ap.add_argument("--script")
    ap.add_argument("--text")
    ap.add_argument("--target", type=float, default=89.0)
    ap.add_argument("--jobs", default=None)
    ap.add_argument("--redo", action="store_true", help="voice: make a new voice even if one exists")
    ap.add_argument("--final", action="store_true", help="demo: full quality 1080x1920")
    ap.add_argument("--gpu", action="store_true", help="draw the frames on the GPU server (python make_video.py gpu)")
    ap.add_argument("--local", action="store_true", help="draw on this computer even if remote_gpu.use is on")
    a = ap.parse_args()
    if a.gpu or a.local:
        os.environ["TSE_RENDER"] = "remote" if a.gpu else "local"
    if a.cmd == "cast":
        return cmd_cast()
    if a.jobs is None:
        sys.path.insert(0, ROOT)
        import settings
        a.jobs = str(settings.load().get("render_jobs", 3))
    if a.cmd == "demo":
        return cmd_demo(a)
    if not a.name:
        ap.error("give the video's name, e.g.  python make_video.py %s my_video" % a.cmd)
    if a.cmd == "new":
        cmd_new(a)
    elif a.cmd == "voice":
        cmd_voice(a)
    elif a.cmd == "check":
        cmd_check(a)
    elif a.cmd == "preview":
        _render(a, ["--res", "540x960", "--samples", "8", "--jobs", "4"])
        subprocess.run([sys.executable, os.path.join(B, "tools", "frame_qc.py"), clip_dir(a.name)])
    elif a.cmd == "final":
        _render(a, ["--res", "1080x1920", "--samples", "24", "--quality", "final", "--jobs", a.jobs])
    elif a.cmd == "dub":
        cmd_dub(a)
    elif a.cmd == "post":
        _render(a, ["--only-post"])
    elif a.cmd == "produce":
        cmd_produce(a)
    elif a.cmd == "qc":
        sys.exit(subprocess.run([sys.executable, os.path.join(B, "tools", "qc.py"), clip_dir(a.name)]).returncode)


if __name__ == "__main__":
    main()
