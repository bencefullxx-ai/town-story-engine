"""Blink and talk versions of every face, made from the face itself so a character's design never changes.

    python tools/face_variants.py            (re)make assets/generated/faces_auto/  (fast; safe to run again)

For each character's own face (assets/avatars_classic/<name>/face.png -> key "avatar_<name>") and each
expression face (assets/generated/faces/<face>.png -> key "<face>") it writes
    faces_auto/<key>~blink.png   the eyes closed as short downward arcs, same width and place as the eyes
    faces_auto/<key>~talk.png    the mouth open (dark oval with a tongue), centred where the mouth is
Features are found as connected blobs of opaque pixels: the two largest blobs in the upper part are the eyes
(eyebrows, tears and sweat drops stay), the largest blob in the lower part is the mouth. A face whose mouth is
already open (scream, shock...) keeps it for "talk"; faces with closed eyes (sleep) keep them for "blink".
The renderer (bounce/render/blender_render.py) uses these when the bake asks for "<face>~blink" / "~talk",
and falls back to the plain face if a file is missing.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

try:
    from scipy import ndimage
except ImportError:  # pragma: no cover
    ndimage = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "generated", "faces_auto")
INK = (20, 20, 20, 255)
TONGUE = (232, 96, 122, 255)


def _blobs(alpha):
    lab, n = ndimage.label(alpha > 40)
    out = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        if len(xs) < 12:
            continue
        out.append(dict(k=k, area=len(xs), x0=xs.min(), x1=xs.max(), y0=ys.min(), y1=ys.max(),
                        cx=xs.mean(), cy=ys.mean()))
    return lab, out


def _features(im):
    a = np.asarray(im)[..., 3]
    H, W = a.shape
    lab, blobs = _blobs(a)
    upper = [b for b in blobs if b["cy"] < 0.58 * H]
    lower = [b for b in blobs if b["cy"] >= 0.58 * H]
    eyes = sorted(upper, key=lambda b: -b["area"])[:2]
    eyes = [e for e in eyes if e["area"] > 0.25 * max(x["area"] for x in eyes)] if eyes else []
    mouth = max(lower, key=lambda b: b["area"]) if lower else None
    return lab, eyes, mouth, H, W


def _erase(im, lab, blob, pad=1):
    arr = np.asarray(im).copy()
    m = lab == blob["k"]
    if pad:
        m = ndimage.binary_dilation(m, iterations=pad)
    arr[m, 3] = 0
    return Image.fromarray(arr)


def blink(im):
    lab, eyes, mouth, H, W = _features(im)
    if not eyes:
        return im.copy()
    if all((e["y1"] - e["y0"]) < 0.35 * (e["x1"] - e["x0"]) for e in eyes):
        return im.copy()                                   # eyes already closed lines (sleep)
    out = im
    for e in eyes:
        out = _erase(out, lab, e, pad=2)
    d = ImageDraw.Draw(out)
    for e in eyes:
        w = max((e["x1"] - e["x0"]) * 0.95, H * 0.075)
        cx, cy = (e["x0"] + e["x1"]) / 2.0, e["cy"] + 0.08 * (e["y1"] - e["y0"])
        th = max(3, int(round(H * 0.022)))
        h = max(w * 0.38, th * 2.0)
        d.arc([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], start=15, end=165, fill=INK, width=th)
    return out


def talk(im):
    lab, eyes, mouth, H, W = _features(im)
    if mouth is not None:
        bw, bh = mouth["x1"] - mouth["x0"] + 1, mouth["y1"] - mouth["y0"] + 1
        fill = mouth["area"] / float(bw * bh)
        if bh > 0.09 * H and fill > 0.45:                  # already an open mouth (scream, shock...)
            return im.copy()
        cx, cy = (mouth["x0"] + mouth["x1"]) / 2.0, mouth["y0"] + 0.45 * bh
        big_eyes = bool(eyes) and max(e["x1"] - e["x0"] for e in eyes) > 0.14 * W
        w = max(0.42 * bw, (0.12 if big_eyes else 0.075) * W)
        out = _erase(im, lab, mouth, pad=2)
    else:
        cx, cy, w = W / 2.0, 0.72 * H, 0.08 * W
        out = im.copy()
    h = w * 0.78
    d = ImageDraw.Draw(out)
    d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=INK)
    tw, thh = w * 0.62, h * 0.42
    d.ellipse([cx - tw / 2, cy + h / 2 - thh * 1.15, cx + tw / 2, cy + h / 2 - thh * 0.15], fill=TONGUE)
    return out


def sources():
    for p in sorted(glob.glob(os.path.join(ROOT, "assets", "avatars_classic", "*", "face.png"))):
        yield "avatar_" + os.path.basename(os.path.dirname(p)), p
    for p in sorted(glob.glob(os.path.join(ROOT, "assets", "generated", "faces", "*.png"))):
        yield os.path.splitext(os.path.basename(p))[0], p


def make_all(force=False, quiet=False):
    if ndimage is None:
        print("face_variants: scipy is missing (pip install scipy); talking/blinking faces are skipped")
        return 0
    os.makedirs(OUT, exist_ok=True)
    n = 0
    for key, path in sources():
        for var, fn in (("blink", blink), ("talk", talk)):
            dst = os.path.join(OUT, "%s~%s.png" % (key, var))
            if not force and os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(path):
                continue
            im = Image.open(path).convert("RGBA")
            fn(im).save(dst)
            n += 1
    if not quiet:
        print("face variants: %d written -> %s" % (n, OUT))
    return n


if __name__ == "__main__":
    make_all(force="--force" in sys.argv)
