"""How wide is the camera? One line per shot: its size class from how much of the frame height the main person takes.

    python bounce/tools/framing_report.py bounce/clips/<name> [--json out.json]

For every shot (every camera cut of every beat) at its middle: each visible cast member in front of the lens is
measured (body height / frame height at their distance); the biggest one is the subject.
  wide   subject under 45 % of the frame height (full body with plenty of town around), or a far/aerial view
  medium 45 - 90 %
  close  over 90 % (head and shoulders)
  object no person in frame (the moon, a sign, a phone): counted apart
The house rule (CLAUDE.md "Camera framing"): ~60 % wide, ~30 % medium, ~10 % close among the shots with people.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import plan_story  # noqa: E402


def classify(S, t):
    c = S.camera_at(t).sample(t)
    pos, tgt, fov = c["pos"], c["target"], c["fov"]
    fwd = [tgt[i] - pos[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in fwd)) or 1.0
    fwd = [v / n for v in fwd]
    best = 0.0
    for a in S.actors:
        if a.name.startswith("_") or getattr(a, "extra", False) or not a.visible_at(t):
            continue
        w = a.world(t)
        x, y, z = w["loc"]
        sc = 1.0
        seen = None
        for hz in (2.6, 4.6):                          # the body's middle, else the head (a face close-up)
            pt = (x, y, z + hz * sc)
            v = [pt[i] - pos[i] for i in range(3)]
            d = sum(v[i] * fwd[i] for i in range(3))
            if d <= 0.5:
                continue
            off = math.sqrt(max(0.0, sum(vv * vv for vv in v) - d * d))
            half_v = d * math.tan(math.radians(fov) / 2)
            if off <= half_v * 1.05:                   # inside the portrait frame (width = 9/16 of the height)
                seen = 5.2 * sc / (2 * half_v)
                break
        if seen is None:
            continue
        best = max(best, seen)
    if best <= 0:
        return "object", 0.0
    return ("wide" if best < 0.45 else "medium" if best < 0.9 else "close"), best


def main():
    clip = os.path.abspath(sys.argv[1])
    FPS, SEGS, frames_of, build = plan_story.load(clip)
    rows = []
    for i, (name, t0, t1, st, _b) in enumerate(SEGS):
        S = build(i)
        cuts = sorted(set([0.0] + [t for t, _c in S.cuts if t < S.duration - 0.05]))
        for k, c in enumerate(cuts):
            end = cuts[k + 1] if k + 1 < len(cuts) else S.duration
            cls, frac = classify(S, (c + end) / 2)
            rows.append(dict(beat=i, t=round(t0 + c, 2), dur=round(end - c, 2), size=cls, frac=round(frac, 2)))
    people = [r for r in rows if r["size"] != "object"]
    tot = sum(r["dur"] for r in people) or 1.0
    share = {k: round(100 * sum(r["dur"] for r in people if r["size"] == k) / tot) for k in ("wide", "medium", "close")}
    count = {k: sum(1 for r in rows if r["size"] == k) for k in ("wide", "medium", "close", "object")}
    for r in rows:
        print("b%02d %7.2f s  %4.2f s  %-6s %.2f" % (r["beat"], r["t"], r["dur"], r["size"], r["frac"]))
    print("shots:", count, "| screen time with people: wide %(wide)d %%, medium %(medium)d %%, close %(close)d %%" % share)
    if "--json" in sys.argv:
        json.dump(dict(rows=rows, share=share, count=count), open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)


if __name__ == "__main__":
    main()
