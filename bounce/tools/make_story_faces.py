"""Story faces in the house face style (1024x1024, black outlines, white eyes on transparent):

    python bounce/tools/make_story_faces.py      -> assets/generated/faces/<name>.png

creepy_smile1  friendly-creepy: half-lidded eyes, a wide toothy grin            (Episode 001: the driver smiles)
creepy_smile2  the grin stretches past the cheeks, corners curling up           ("his smile stretched ...")
creepy_smile3  ear to ear, sharp teeth, tiny pupils                             ("... across his entire face")
white_eyes     the ear-to-ear grin and blank white eyes; white_eyes.glow.png makes them glow in the render
"""
import math
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "generated", "faces")
INK = (20, 20, 20, 255)
WHITE = (255, 255, 255, 255)
SS = 2                                                   # supersampling for smooth outlines


def _eye(d, cx, cy, r, pupil=0.32, lid=0.0, blank=False, w=24):
    rx, ry = r, r * 0.86
    box = [cx - rx, cy - ry, cx + rx, cy + ry]
    d.ellipse(box, fill=WHITE, outline=INK, width=w)
    if not blank:
        pr = r * pupil
        d.ellipse([cx - pr, cy - pr + r * 0.05, cx + pr, cy + pr + r * 0.05], fill=INK)
    if lid > 0:                                          # a heavy upper lid: flat line across the eye
        y = cy - ry + 2 * ry * lid
        d.rectangle([cx - rx - w, cy - ry - w, cx + rx + w, y], fill=(0, 0, 0, 0))
        d.line([cx - rx - w * 0.4, y, cx + rx + w * 0.4, y], fill=INK, width=w + 4)
        d.arc(box, 0, 180, fill=INK, width=w)


def _grin(d, x0, x1, ytop, depth, curl, teeth, sharp, w=22):
    """a mouth from x0 to x1: flat-ish top with curled-up corners, round bottom, teeth along the top."""
    n = 60
    top, bot = [], []
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u
        e = abs(2 * u - 1)
        top.append((x, ytop - curl * e ** 3))
        bot.append((x, ytop - curl * e ** 3 + depth * math.sin(math.pi * u) ** 0.8))
    poly = top + bot[::-1]
    d.polygon(poly, fill=(40, 10, 16, 255))
    # teeth: a row hanging from the top lip (sharp triangles or square tiles)
    for k in range(teeth):
        u0, u1 = (k + 0.5) / (teeth + 1), (k + 1.5) / (teeth + 1)
        xa, xb = x0 + (x1 - x0) * u0, x0 + (x1 - x0) * u1
        ya = ytop - curl * abs(2 * (u0 + u1) / 2 - 1) ** 3
        h = depth * (0.55 if sharp else 0.42) * math.sin(math.pi * (u0 + u1) / 2) ** 0.5
        if sharp:
            d.polygon([(xa, ya), (xb, ya), ((xa + xb) / 2, ya + h)], fill=WHITE, outline=INK)
        else:
            d.rectangle([xa + 3, ya, xb - 3, ya + h], fill=WHITE, outline=INK, width=6)
    d.line(poly + [poly[0]], fill=INK, width=w, joint="curve")


def face(name, eyes, mouth):
    S = 1024 * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for cx in (341, 683):
        _eye(d, cx * SS, 470 * SS, eyes["r"] * SS, eyes.get("pupil", 0.32), eyes.get("lid", 0.0),
             eyes.get("blank", False), w=24 * SS)
    if eyes.get("brows"):
        for cx, s in ((341, -1), (683, 1)):
            d.line([((cx - 120) * SS, (300 + s * eyes["brows"]) * SS), ((cx + 120) * SS, (300 - s * eyes["brows"]) * SS)],
                   fill=INK, width=26 * SS)
    _grin(d, mouth["x0"] * SS, mouth["x1"] * SS, mouth["y"] * SS, mouth["depth"] * SS, mouth["curl"] * SS,
          mouth["teeth"], mouth.get("sharp", False), w=22 * SS)
    im = im.resize((1024, 1024), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, name + ".png"))
    if eyes.get("blank"):                                # glow mask: the eye whites only (the renderer lights them)
        g = Image.new("RGB", (S, S), (0, 0, 0))
        gd = ImageDraw.Draw(g)
        for cx in (341, 683):
            r = eyes["r"] * SS
            gd.ellipse([cx * SS - r, 470 * SS - r * 0.86, cx * SS + r, 470 * SS + r * 0.86], fill=(255, 255, 255))
        g.resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, name + ".glow.png"))
    return os.path.join(OUT, name + ".png")


FACES = {
    "creepy_smile1": (dict(r=118, pupil=0.3, lid=0.42), dict(x0=300, x1=724, y=670, depth=120, curl=40, teeth=8)),
    "creepy_smile2": (dict(r=118, pupil=0.24, lid=0.3), dict(x0=170, x1=854, y=660, depth=150, curl=110, teeth=12)),
    "creepy_smile3": (dict(r=124, pupil=0.13, brows=34), dict(x0=40, x1=984, y=650, depth=190, curl=190, teeth=16,
                                                                sharp=True)),
    "white_eyes": (dict(r=132, blank=True, brows=40), dict(x0=30, x1=994, y=650, depth=200, curl=200, teeth=16,
                                                            sharp=True)),
}


if __name__ == "__main__":
    for nm, (e, m) in FACES.items():
        print(face(nm, e, m))
