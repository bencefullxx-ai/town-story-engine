"""Bounce engine runner: scene script -> baked JSON -> Blender frames -> captions -> MP4 + contact sheet.

    python bounce/run.py bounce/scenes/demo.py                    # 24 fps, 540x960 preview
    python bounce/run.py bounce/scenes/demo.py --fps 24 --res 1080x1920 --samples 32 --out bounce/out/demo_final
    python bounce/run.py bounce/scenes/walk.py --sheet-only        # bake + render, sheet of every frame, no mp4
    python bounce/run.py bounce/scenes/walk.py --curves            # also plot the channel curves (no Blender)

A scene script defines build() -> anim.Scene (see scenes/demo.py).
Outputs in --out (default bounce/out/<scene name>): bake.json, frames/0001.png..., sheet_NN.jpg, out.mp4,
curves.png.
"""
import argparse
import glob
import importlib.util
import json
import math
import os
import subprocess
import sys


def _settings():
    """The project's settings.py (finds Blender on Windows, Mac and Linux)."""
    import importlib.util
    p = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "settings.py"))
    spec = importlib.util.spec_from_file_location("settings", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "core"))
sys.path.insert(0, os.path.join(HERE, "moves"))
sys.path.insert(0, os.path.join(HERE, "tools"))
import anim  # noqa: E402



def blender_exe():
    return _settings().blender_exe()


def load_scene(path):
    spec = importlib.util.spec_from_file_location("scene_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--blur", type=float, default=0.0)  # reference: no motion blur
    ap.add_argument("--dof", type=float, default=0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--frames", default=None, help="a-b (1-based) render only these")
    ap.add_argument("--curves", action="store_true", help="plot channel curves only, no render")
    ap.add_argument("--sheet-only", action="store_true")
    ap.add_argument("--quality", default=None, help="preview | final (renderer default: auto by resolution)")
    ap.add_argument("--look", default=None, help="look preset override: day | night | interior")
    args = ap.parse_args()

    sc = load_scene(args.scene)
    out = args.out or os.path.join(HERE, "out", sc.name)
    os.makedirs(out, exist_ok=True)
    data = sc.bake(args.fps)
    bake = os.path.join(out, "bake.json")
    anim.save(data, bake)
    import plot_curves
    plot_curves.plot(sc, os.path.join(out, "curves.png"), fps=30)
    print("baked", len(data["frames"]), "frames ->", bake)
    if args.curves:
        return

    fdir = os.path.join(out, "frames")
    opts = ["--res", args.res, "--samples", str(args.samples), "--blur", str(args.blur), "--dof", str(args.dof)]
    if args.frames:
        opts += ["--frames", args.frames]
    if args.quality:
        opts += ["--quality", args.quality]
    if args.look:
        opts += ["--look", args.look]
    if os.environ.get("TSE_ENGINE") in ("eevee", "cycles"):     # set by the GPU-server jobs (gpu check result)
        opts += ["--engine", os.environ["TSE_ENGINE"]]
    sys.path.insert(0, ROOT)
    import hashlib
    key = hashlib.sha256(open(bake, "rb").read() + json.dumps(opts).encode()).hexdigest()
    kfile = os.path.join(out, "render.key")
    have = len(glob.glob(os.path.join(fdir, "*.png")))
    if not args.frames and os.path.exists(kfile) and open(kfile).read().strip() == key and have == len(data["frames"]):
        print("cached: %d frames unchanged since the last render (same bake + options)" % have)
        import post
        post.sheet(fdir, out, data["fps"])
        print("done ->", out)
        return
    if os.path.exists(kfile):
        os.remove(kfile)
    if os.path.isdir(fdir) and not args.frames:          # stale frames: start clean
        for f in glob.glob(os.path.join(fdir, "*.png")):
            os.remove(f)
    from remote_gpu import client as rgpu
    if rgpu.enabled():                     # draw on the GPU server (settings.json "remote_gpu"), frames come back
        try:
            out, err = rgpu.render_bake(bake, fdir, opts, label="segment " + os.environ.get("SEG", "")), ""
        except rgpu.RemoteError as e:
            out, err = "", "GPU server: %s" % e
    else:
        cmd = [blender_exe(), "-b", "--python", os.path.join(HERE, "render", "blender_render.py"), "--", bake,
               fdir] + opts
        r = subprocess.run(cmd, capture_output=True, text=True)
        out, err = r.stdout, r.stderr
    if "RENDERED" not in out:
        print(out[-4000:])
        print(err[-4000:])
        sys.exit("render failed")
    import post
    post.captions(fdir, data)
    if not args.frames:
        open(kfile, "w").write(key)        # frames now match this bake + options (see "cached" above)
    post.sheet(fdir, out, data["fps"])
    if not args.sheet_only:
        post.encode(fdir, os.path.join(out, "out.mp4"), data["fps"])
    print("done ->", out)


if __name__ == "__main__":
    main()
