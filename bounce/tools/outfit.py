"""Paint new outfits onto the bundled classic characters (no Roblox install, no account, works anywhere).

    python bounce/tools/outfit.py build                  every character in OUTFITS -> assets/avatars_classic/<name>/
    python bounce/tools/outfit.py build officer driver   only these
    python bounce/tools/outfit.py sides remy             debug: a colour-coded copy "zz_sides" (front red, back blue,
                                                         right green, left yellow, top white, bottom black)

How it works: a classic R6 character is six boxes (torso 2x2x1 studs, arms and legs 1x2x1) whose clothes live in one
picture, body.png. Every triangle of every box knows where it sits in that picture (its UVs) and where it sits on the
body (its 3D corners), so each pixel of body.png gets a body position: part, side and the spot on that side. An outfit
is then painted like on a real box: "navy on the whole torso, a gold badge on the left chest, black shoes on the
bottom of the legs". Pixels no triangle uses are left alone; painted areas are grown 3 px so no seams show.

Sides use Roblox space (x = the character's right, y = up, the character looks toward -z). On every side, `s` runs
left -> right and `t` bottom -> top AS SEEN by someone looking at that side (front: s > 0 is the character's left).

An outfit can also keep the base character's own clothes on some parts, change the height, drop accessories, copy
accessories from other characters and recolour them (a red cap -> a navy police cap).
"""
import argparse
import json
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AV = os.path.join(ROOT, "assets", "avatars_classic")
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf")
BODY = ("Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg")
SIDES = "FBRLTD"                       # front(-z) back(+z) right(+x) left(-x) top(+y) down(-y)


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def _side_of(n):
    ax = int(np.argmax(np.abs(n)))
    pos = n[ax] > 0
    return {0: "R" if pos else "L", 1: "T" if pos else "D", 2: "B" if pos else "F"}[ax]


def _st(side, p):
    """face-local (s, t) as seen by a viewer looking at that side (see the module docstring)."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    return {"F": (-x, y), "B": (x, y), "R": (-z, y), "L": (z, y), "T": (x, -z), "D": (x, z)}[side]


class Painter:
    """Every used pixel of body.png with its body position; paint with masks."""

    def __init__(self, avatar, img):
        self.H, self.W = img.shape[:2]
        self.img = img
        P, S, X, Y, Z, PX, PY = [], [], [], [], [], [], []
        for pi, pname in enumerate(BODY):
            part = avatar["parts"][pname]
            uv = np.array(part["uvs"], dtype=np.float64)
            vt = np.array(part["verts"], dtype=np.float64)
            nm = np.array(part["normals"], dtype=np.float64)
            for f in part["faces"]:
                side = _side_of(nm[f].mean(0))
                a = np.stack([uv[f][:, 0] * self.W, uv[f][:, 1] * self.H], 1)          # rbx_import: Blender uv = (u, 1 - v)
                x0, y0 = np.floor(a.min(0)).astype(int)
                x1, y1 = np.ceil(a.max(0)).astype(int)
                if x1 <= x0 or y1 <= y0:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
                (ax, ay), (bx, by), (cx, cy) = a
                den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                if abs(den) < 1e-9:
                    continue
                l0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
                l1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
                l2 = 1.0 - l0 - l1
                ins = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
                if not ins.any():
                    continue
                pos = l0[ins, None] * vt[f[0]] + l1[ins, None] * vt[f[1]] + l2[ins, None] * vt[f[2]]
                n = int(ins.sum())
                P.append(np.full(n, pi)); S.append(np.full(n, SIDES.index(side)))
                X.append(pos[:, 0]); Y.append(pos[:, 1]); Z.append(pos[:, 2])
                PX.append(np.floor(gx[ins]).astype(int)); PY.append(np.floor(gy[ins]).astype(int))
        self.part, self.side = np.concatenate(P), np.concatenate(S)
        self.x, self.y, self.z = np.concatenate(X), np.concatenate(Y), np.concatenate(Z)
        self.px = np.clip(np.concatenate(PX), 0, self.W - 1)
        self.py = np.clip(np.concatenate(PY), 0, self.H - 1)
        pos = np.stack([self.x, self.y, self.z], 1)
        self.s = np.zeros_like(self.x)
        self.t = np.zeros_like(self.x)
        for k, sd in enumerate(SIDES):
            m = self.side == k
            self.s[m], self.t[m] = _st(sd, pos[m])
        # distance to the nearest edge of the side the pixel is on (for soft edge shading)
        half = np.array([[1.0, 1.0, 0.5]] + [[0.5, 1.0, 0.5]] * 4)[self.part]
        ax = np.array([0, 0, 1, 1, 2, 2])[self.side]                  # the axis the side faces along
        d = np.full(self.x.shape, 9.0)
        for k in range(3):
            dk = half[:, k] - np.abs(pos[:, k])
            d = np.where(ax == k, d, np.minimum(d, dk))
        self.edge = d
        rs = np.random.RandomState(7)                                 # a soft fabric texture: a few waves in 3D
        nz = np.zeros_like(self.x)
        for _ in range(7):
            v = rs.normal(size=3)
            v /= np.linalg.norm(v)
            nz += np.sin((pos @ v) * rs.uniform(4.0, 11.0) + rs.uniform(0, 6.28)) * rs.uniform(0.5, 1.0)
        self.noise = nz / 7.0
        self.col = img[self.py, self.px, :3].astype(np.float32).copy()
        self.done = np.zeros(self.x.shape, bool)

    # ---------------------------------------------------------------- masks
    def where(self, parts=None, sides=None, y=None, s=None, t=None):
        m = np.ones(self.x.shape, bool)
        if parts is not None:
            parts = [parts] if isinstance(parts, str) else parts
            m &= np.isin(self.part, [BODY.index(p) for p in parts])
        if sides is not None:
            m &= np.isin(self.side, [SIDES.index(c) for c in sides])
        for arr, rng in ((self.y, y), (self.s, s), (self.t, t)):
            if rng is not None:
                m &= (arr >= rng[0]) & (arr <= rng[1])
        return m

    # ---------------------------------------------------------------- paint
    def fill(self, mask, colour, fabric=0.035, edge=0.07):
        c = rgb(colour) if isinstance(colour, str) else np.asarray(colour, np.float32)
        k = 1.0 + fabric * self.noise[mask]
        k *= 1.0 - edge * np.clip(1.0 - self.edge[mask] / 0.1, 0.0, 1.0)
        self.col[mask] = np.clip(c[None, :] * k[:, None], 0, 255)
        self.done |= mask

    def shade(self, mask, k):
        """darken (k < 1) or lighten what is already painted; k is a number or one per masked pixel."""
        self.col[mask] = np.clip(self.col[mask] * np.reshape(k, (-1, 1)), 0, 255)
        self.done |= mask

    def decal(self, part, side, img, centre, size):
        """an RGBA picture (PIL) on one side of one part, centred at (s, t), size (w, h) in studs."""
        m = self.where(part, side)
        w, h = size
        u = (self.s[m] - (centre[0] - w / 2)) / w
        v = 1.0 - (self.t[m] - (centre[1] - h / 2)) / h
        ok = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
        a = np.asarray(img.convert("RGBA"), np.float32)
        ih, iw = a.shape[:2]
        idx = np.nonzero(m)[0][ok]
        smp = a[np.clip((v[ok] * ih).astype(int), 0, ih - 1), np.clip((u[ok] * iw).astype(int), 0, iw - 1)]
        al = smp[:, 3:4] / 255.0
        self.col[idx] = self.col[idx] * (1 - al) + smp[:, :3] * al
        self.done[idx] |= al[:, 0] > 0.02

    def text(self, part, side, words, centre, height, colour, outline=None, max_w=None):
        f = ImageFont.truetype(FONT, 200)
        bb = f.getbbox(words)
        pad = 30
        im = Image.new("RGBA", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((pad - bb[0], pad - bb[1]), words, font=f, fill=colour,
               stroke_width=14 if outline else 0, stroke_fill=outline)
        w = height * im.width / im.height
        if max_w and w > max_w:
            height, w = height * max_w / w, max_w
        self.decal(part, side, im, centre, (w, height))

    def result(self, grow=3):
        out = self.img.copy()
        out[self.py[self.done], self.px[self.done], :3] = self.col[self.done].astype(np.uint8)
        out[self.py[self.done], self.px[self.done], 3] = 255
        # grow the painted pixels outward a few px so texture filtering never pulls in old colours at UV seams
        painted = np.zeros(out.shape[:2], bool)
        painted[self.py[self.done], self.px[self.done]] = True
        used = np.zeros(out.shape[:2], bool)
        used[self.py, self.px] = True
        for _ in range(grow):
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                src = np.roll(np.roll(painted, dy, 0), dx, 1)
                new = src & ~painted & ~used
                if new.any():
                    out[new] = np.roll(np.roll(out, dy, 0), dx, 1)[new]
                    painted |= new
        return out


# ------------------------------------------------------------------ little pictures (badges, logos)
def _canvas(n=256):
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def badge_star(gold="#e8c04a", dark="#8a6a1c"):
    im, d = _canvas()
    c, r1, r2 = 128, 118, 52
    pts = []
    for k in range(14):
        a = -math.pi / 2 + k * math.pi / 7
        r = r1 if k % 2 == 0 else r2
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    d.polygon(pts, fill=gold, outline=dark)
    d.line(pts + [pts[0]], fill=dark, width=8)
    d.ellipse([c - 40, c - 40, c + 40, c + 40], fill="#f6dd7a", outline=dark, width=8)
    return im


def shield_patch(base="#e8c04a", inner="#1d2b55", ring="#f2f2f2"):
    im, d = _canvas()
    pts = [(28, 20), (228, 20), (228, 130), (128, 240), (28, 130)]
    d.polygon(pts, fill=base)
    d.line(pts + [pts[0]], fill="#151515", width=10)
    inn = [(56, 46), (200, 46), (200, 124), (128, 204), (56, 124)]
    d.polygon(inn, fill=inner)
    d.ellipse([98, 78, 158, 138], fill=ring)
    return im


def name_tag(fill="#e8c04a", edge="#8a6a1c"):
    im = Image.new("RGBA", (300, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, 296, 86], 14, fill=fill, outline=edge, width=8)
    d.rectangle([40, 38, 260, 52], fill=edge)
    return im


def cone_patch(pink="#ff6fae"):
    im, d = _canvas()
    d.ellipse([8, 8, 248, 248], fill="#ffffff", outline=pink, width=16)
    d.polygon([(88, 132), (168, 132), (128, 226)], fill="#e3a857", outline="#8a5a24")
    for k in range(3):
        d.line([(96 + k * 22, 140), (140 + k * 10, 200)], fill="#b07a36", width=4)
    d.ellipse([78, 58, 178, 146], fill=pink, outline="#c24683", width=6)
    d.ellipse([110, 30, 146, 66], fill="#d8263c")
    return im


def bow_tie(col="#ff6fae", dark="#c24683"):
    im = Image.new("RGBA", (300, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(10, 10), (150, 75), (10, 140)], fill=col, outline=dark)
    d.polygon([(290, 10), (150, 75), (290, 140)], fill=col, outline=dark)
    d.rounded_rectangle([118, 42, 182, 108], 10, fill=dark)
    return im


def tie(col="#14161c"):
    im = Image.new("RGBA", (100, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(30, 0), (70, 0), (80, 40), (20, 40)], fill=col)
    d.polygon([(38, 40), (62, 40), (86, 330), (50, 398), (14, 330)], fill=col)
    return im


def collar(col, line):
    im = Image.new("RGBA", (400, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for sgn in (-1, 1):
        x = 200 + sgn * 20
        pts = [(x, 0), (200 + sgn * 190, 0), (200 + sgn * 150, 110), (200 + sgn * 10, 150)]
        d.polygon(pts, fill=col)
        d.line(pts + [pts[0]], fill=line, width=10)
    return im


# ------------------------------------------------------------------ outfits
def _shoes(P, colour="#16161a", sole="#0b0b0d", top=-0.72):
    legs = ["Left Leg", "Right Leg"]
    P.fill(P.where(legs, "FBRL", y=(-2, top)), colour, edge=0.12)
    P.fill(P.where(legs, "FBRL", y=(-2, -0.9)), sole, edge=0.0)
    P.fill(P.where(legs, "D"), sole, edge=0.0)
    P.fill(P.where(legs, "F", y=(top - 0.06, top)), "#2a2a30", edge=0.0)          # laces / tongue line


def _hands(P, skin, sleeve_end=-0.62):
    arms = ["Left Arm", "Right Arm"]
    P.fill(P.where(arms, "FBRL", y=(-2, sleeve_end)), skin, fabric=0.0, edge=0.05)
    P.fill(P.where(arms, "D"), skin, fabric=0.0, edge=0.05)


def police(P, skin, shirt="#1f2d57", pants="#161d38", trim="#e8c04a"):
    T, arms, legs = "Torso", ["Left Arm", "Right Arm"], ["Left Leg", "Right Leg"]
    dark = (rgb(shirt) * 0.7).tolist()
    P.fill(P.where(T), shirt)
    P.fill(P.where(arms), shirt)
    P.fill(P.where(arms, "FBRL", y=(-0.66, -0.5)), dark, edge=0.0)                 # cuffs
    _hands(P, skin, -0.66)
    P.fill(P.where(legs), pants)
    for leg, sd in (("Right Leg", "R"), ("Left Leg", "L")):                       # outer stripe
        P.fill(P.where(leg, sd, s=(-0.07, 0.07)), "#33427a", edge=0.0)
    _shoes(P)
    P.fill(P.where(T, "FBRL", y=(-1.01, -0.8)), "#121216", edge=0.0)               # belt
    P.fill(P.where(T, "F", y=(-0.98, -0.83), s=(-0.13, 0.13)), "#c8ccd4", edge=0.0)  # buckle
    P.fill(P.where(T, "F", y=(-0.94, -0.87), s=(-0.07, 0.07)), "#121216", edge=0.0)
    P.fill(P.where(T, "F", s=(-0.035, 0.035), y=(-0.8, 0.98)), dark, edge=0.0)    # placket
    for yb in (-0.55, -0.2, 0.15):
        P.fill(P.where(T, "F", s=(-0.025, 0.025), y=(yb - 0.025, yb + 0.025)), "#c8ccd4", edge=0.0)
    for sc in (-0.5, 0.5):                                                          # chest pockets with flaps
        P.fill(P.where(T, "F", s=(sc - 0.26, sc + 0.26), y=(-0.05, 0.36)), dark, edge=0.0)
        P.fill(P.where(T, "F", s=(sc - 0.23, sc + 0.23), y=(-0.02, 0.27)), shirt, edge=0.0)
        P.fill(P.where(T, "F", s=(sc - 0.02, sc + 0.02), y=(0.28, 0.32)), "#c8ccd4", edge=0.0)
    P.decal(T, "F", collar(shirt, "#0e1430"), (0, 0.88), (1.5, 0.6))
    P.decal(T, "F", tie(), (0, 0.55), (0.22, 0.9))
    P.decal(T, "F", badge_star(), (0.5, 0.62), (0.34, 0.34))
    P.decal(T, "F", name_tag(), (-0.5, 0.5), (0.4, 0.12))
    P.text(T, "B", "POLICE", (0, 0.42), 0.36, trim, outline="#0b0f22", max_w=1.7)
    for arm, sd in (("Right Arm", "R"), ("Left Arm", "L")):
        P.decal(arm, sd, shield_patch(), (0, 0.62), (0.5, 0.5))
    P.fill(P.where(T, "T"), shirt)


def ice_cream_man(P, skin, white="#f3f2ee", pink="#ff6fae", pants="#efeeea"):
    T, arms, legs = "Torso", ["Left Arm", "Right Arm"], ["Left Leg", "Right Leg"]
    P.fill(P.where(T), white, fabric=0.03)
    P.fill(P.where(arms), white, fabric=0.03)
    P.fill(P.where(arms, "FBRL", y=(-0.66, -0.54)), pink, edge=0.0)               # pink cuffs
    _hands(P, skin, -0.66)
    P.fill(P.where(legs), pants, fabric=0.03)
    for leg, sd in (("Right Leg", "R"), ("Left Leg", "L")):
        P.fill(P.where(leg, sd, s=(-0.06, 0.06)), pink, edge=0.0)
    _shoes(P)
    P.fill(P.where(T, "F", s=(-0.05, 0.05), y=(-1.0, 0.8)), pink, edge=0.0)       # pink placket
    for yb in (-0.7, -0.35, 0.0, 0.35):
        P.fill(P.where(T, "F", s=(0.1, 0.16), y=(yb - 0.03, yb + 0.03)), "#d9d6cf", edge=0.0)
        P.fill(P.where(T, "F", s=(-0.16, -0.1), y=(yb - 0.03, yb + 0.03)), "#d9d6cf", edge=0.0)
    P.fill(P.where(T, "FBRL", y=(-1.01, -0.9)), pink, edge=0.0)                    # pink hem
    P.decal(T, "F", collar(white, pink), (0, 0.88), (1.5, 0.6))
    P.decal(T, "F", bow_tie(), (0, 0.8), (0.5, 0.25))
    P.decal(T, "F", cone_patch(pink), (0.52, 0.42), (0.42, 0.42))
    P.text(T, "B", "ICE CREAM", (0, 0.45), 0.3, pink, outline="#7a2148", max_w=1.75)
    P.fill(P.where(T, "T"), white, fabric=0.03)


def _jag(s, base, amp=0.06, seed=0.0):
    """a torn edge: height of the tear along s (uneven, never a regular zigzag)."""
    return (base + amp * np.sin(s * 13.0 + seed) + amp * 0.7 * np.sin(s * 31.0 + 2.3 * seed)
            + amp * 0.5 * np.abs(np.sin(s * 71.0 + 0.7 * seed)) - amp * 0.9 * np.sin(s * 5.0 + 1.9 * seed) ** 8)


def rips(n=3):
    """claw tears for a shirt front: dark gaps with ragged light fabric edges."""
    im = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rs = np.random.RandomState(4)
    for i in range(n):
        x0, y0 = 60 + i * 95, 40 + i * 18
        x1, y1 = x0 + 150, y0 + 300
        L, R = [], []
        for k in range(13):
            u = k / 12.0
            w = 16 * math.sin(math.pi * u) ** 0.7 + 2
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            L.append((cx - w + rs.uniform(-4, 4), cy + rs.uniform(-3, 3)))
            R.append((cx + w + rs.uniform(-4, 4), cy + rs.uniform(-3, 3)))
        d.polygon(L + R[::-1], fill=(201, 196, 180, 255))                        # frayed light edge
        d.polygon([(x + 5, y) for x, y in L] + [(x - 5, y) for x, y in R[::-1]], fill=(48, 46, 44, 255))  # the gap
    return im


def monster_uniform(P, skin):
    """the driver's uniform after the change: grimy, stained, the sleeves and trousers torn, grey skin showing."""
    T, arms, legs = "Torso", ["Left Arm", "Right Arm"], ["Left Leg", "Right Leg"]
    ice_cream_man(P, skin, white="#d8d3c4", pink="#c25a88", pants="#cbc5b5")
    for parts, base, amp in ((arms, -0.08, 0.07), (legs, -0.35, 0.06)):
        cut = _jag(P.s, base, amp, P.side * 1.7 + P.part * 0.9)
        m = P.where(parts, "FBRL") & (P.y < cut)
        P.fill(m, skin, fabric=0.05, edge=0.06)
        band = P.where(parts, "FBRL") & (P.y >= cut) & (P.y < cut + 0.035)
        P.shade(band, 0.6)                                                        # frayed dark edge
    hem = _jag(P.s, -0.93, 0.04, P.side * 2.1)                                    # a ragged shirt hem
    P.fill(P.where(T, "FBRL") & (P.y < hem), "#5b5a52", fabric=0.0, edge=0.0)
    P.fill(P.where(arms + legs, "D"), skin, fabric=0.0)
    stain = P.where([T] + arms + legs, "FBRL") & P.done
    k = 1.0 - 0.3 * np.clip((P.noise[stain] - 0.2) / 0.35, 0.0, 1.0)             # grime blotches
    P.shade(stain, k)
    P.decal(T, "F", rips(), (-0.35, -0.15), (0.9, 0.9))


def stretch_arms(av, k):
    """arms k times longer from the shoulder down (the shoulder end stays where it is)."""
    for side in ("Left Arm", "Right Arm"):
        p = av["parts"][side]
        py = p["pivot"][1] - p["center"][1]
        p["verts"] = [[x, y if y >= py else py + (y - py) * k, z] for x, y, z in p["verts"]]


def claws(av, k, colour="#1d1b1a"):
    """three long curved claws hanging from each (stretched) hand: accessories on the arms."""
    tint = (rgb(colour) / 255.0).tolist()
    for side in ("Left Arm", "Right Arm"):
        p = av["parts"][side]
        py = p["pivot"][1] - p["center"][1]
        yb = py + (-1.0 - py) * k
        V, N, F = [], [], []
        for fx in (-0.3, 0.0, 0.3):
            def sq(y, z, w):
                return [(fx - w, y, z - w), (fx + w, y, z - w), (fx + w, y, z + w), (fx - w, y, z + w)]
            base, mid, tip = sq(yb + 0.06, 0.0, 0.1), sq(yb - 0.42, -0.1, 0.065), (fx, yb - 0.85, -0.32)
            tris = []
            for i in range(4):
                j = (i + 1) % 4
                tris += [(base[i], base[j], mid[j]), (base[i], mid[j], mid[i]), (mid[i], mid[j], tip)]
            for tri in tris:
                a, b, c = (np.array(v, float) for v in tri)
                n = np.cross(b - a, c - a)
                ln = np.linalg.norm(n)
                n = (n / ln).tolist() if ln > 1e-9 else [0.0, 0.0, -1.0]
                F.append([len(V), len(V) + 1, len(V) + 2])
                V += [list(a), list(b), list(c)]
                N += [n, n, n]
        av["accessories"].append(dict(id="claws_" + side[0], name="Claws (%s)" % side, part=side, texture=None,
                                      tint=tint, verts=V, normals=N, uvs=[[0.0, 0.0]] * len(V), faces=F))


def _box_acc(av, part, c, s, colour, aid, rot=0.0):
    """a solid-colour box accessory on a body part (part-local studs; the character looks toward -z, so the back
    is +z and up is +y). rot: degrees about the part's z axis (tilt sideways)."""
    tint = (rgb(colour) / 255.0).tolist()
    cx, cy, cz = c
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    P = [(x, y, z) for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)]
    P = [(cx + x * ca - y * sa, cy + x * sa + y * ca, cz + z) for x, y, z in P]
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    V, N, F = [], [], []
    for q in quads:
        a, b, cc, d = (np.array(P[i], float) for i in q)
        n = np.cross(b - a, cc - a)
        n = (n / (np.linalg.norm(n) or 1.0)).tolist()
        for tri in ((a, b, cc), (a, cc, d)):
            F.append([len(V), len(V) + 1, len(V) + 2])
            V += [list(v) for v in tri]
            N += [n, n, n]
    _merge_acc(av, part, aid, tint, V, N, F)


def _merge_acc(av, part, aid, tint, V, N, F):
    for a in av["accessories"]:                                     # same colour on the same part: one mesh
        if a.get("id") == aid:
            off = len(a["verts"])
            a["verts"] += V
            a["normals"] += N
            a["uvs"] += [[0.0, 0.0]] * len(V)
            a["faces"] += [[i + off for i in f] for f in F]
            return
    av["accessories"].append(dict(id=aid, name=aid, part=part, texture=None, tint=tint, verts=V, normals=N,
                                  uvs=[[0.0, 0.0]] * len(V), faces=F))


def _gem_acc(av, part, c, r, colour, aid):
    """an octahedron (a cut diamond) accessory."""
    tint = (rgb(colour) / 255.0).tolist()
    cx, cy, cz = c
    tips = [(cx, cy + r * 1.3, cz), (cx, cy - r * 1.1, cz)]
    ring = [(cx + r * math.cos(k * math.pi / 3), cy, cz + r * math.sin(k * math.pi / 3)) for k in range(6)]
    V, N, F = [], [], []
    for tip in tips:
        for k in range(6):
            a, b, cc = np.array(tip, float), np.array(ring[k], float), np.array(ring[(k + 1) % 6], float)
            n = np.cross(b - a, cc - a)
            n = n / (np.linalg.norm(n) or 1.0)
            if np.dot(n, a - np.array(c)) < 0:
                b, cc, n = cc, b, -n
            F.append([len(V), len(V) + 1, len(V) + 2])
            V += [list(a), list(b), list(cc)]
            N += [n.tolist()] * 3
    _merge_acc(av, part, aid, tint, V, N, F)


def backpack(av, kind="school"):
    """a backpack on the torso's back (+z), its straps over the shoulders. kind: school (plain), books (books
    sticking out of the top), soldiers (bulging, a heap of tiny green toy soldiers spilling out), torn (ripped open,
    empty, a flap hanging), diamonds (a pink bag full of diamonds)."""
    body = {"diamonds": "#f472b6", "soldiers": "#2563eb", "torn": "#2563eb"}.get(kind, "#2563eb")
    dark = {"diamonds": "#be185d"}.get(kind, "#1e3a8a")
    big = 1.25 if kind == "soldiers" else 1.0
    T = "Torso"
    if kind == "torn":                                              # ripped: lower half, flap hanging open
        _box_acc(av, T, (0, -0.45, 0.95), (1.5, 0.75, 0.85), body, "pack_body")
        _box_acc(av, T, (0.38, 0.05, 0.98), (0.62, 0.35, 0.75), body, "pack_body", rot=18)
        _box_acc(av, T, (-0.55, 0.2, 1.05), (0.5, 0.7, 0.1), dark, "pack_dark", rot=-35)
    else:
        _box_acc(av, T, (0, -0.1, 0.5 + 0.45 * big), (1.5 * big, 1.65 * big, 0.9 * big), body, "pack_body")
        _box_acc(av, T, (0, 0.62 * big, 0.5 + 0.47 * big), (1.56 * big, 0.3, 0.95 * big), dark, "pack_dark")
        _box_acc(av, T, (0, -0.45 * big, 0.5 + 0.92 * big), (1.0, 0.6, 0.12), dark, "pack_dark")   # front pocket
    for x in (-0.5, 0.5):                                           # straps: over the shoulder, down the chest
        _box_acc(av, T, (x, 0.95, 0.0), (0.24, 0.12, 1.08), dark, "pack_dark")
        _box_acc(av, T, (x, 0.25, -0.53), (0.24, 1.45, 0.07), dark, "pack_dark")
    top = -0.1 + 0.83 * big
    if kind == "books":
        cols = ["#ef4444", "#22c55e", "#facc15", "#a855f7", "#f97316", "#06b6d4"]
        for k, x in enumerate((-0.55, -0.33, -0.1, 0.12, 0.34, 0.56)):
            h = 0.75 + 0.18 * (k % 3)
            _box_acc(av, T, (x, top + h / 2 - 0.1, 0.95), (0.2, h, 0.78), cols[k], "pack_book%d" % k,
                     rot=(-8 + 5 * k) if k % 2 else 4)
    if kind == "soldiers":
        rng = np.random.RandomState(5)
        for k in range(70):
            x = rng.uniform(-0.85, 0.85)
            hgt = 0.55 * (1 - (abs(x) / 0.95) ** 2) * rng.uniform(0.4, 1.0)
            y = top + hgt + rng.uniform(-0.05, 0.08)
            z = 0.5 + 0.45 * big + rng.uniform(-0.45, 0.45)
            col = ["#4d7c0f", "#3f6212", "#65a30d"][k % 3]
            _box_acc(av, T, (x, y, z), (0.11, 0.26, 0.11), col, "pack_soldier%d" % (k % 3),
                     rot=rng.uniform(-90, 90))
            _box_acc(av, T, (x, y + 0.17, z), (0.09, 0.09, 0.09), col, "pack_soldier%d" % (k % 3))
        for k in range(10):                                         # a few falling down the sides
            x = rng.choice([-1, 1]) * rng.uniform(0.95, 1.1)
            y = rng.uniform(-0.9, 0.6)
            _box_acc(av, T, (x, y, 1.0 + rng.uniform(-0.3, 0.3)), (0.11, 0.26, 0.11), "#4d7c0f", "pack_soldier0",
                     rot=rng.uniform(-90, 90))
    if kind == "diamonds":
        rng = np.random.RandomState(9)
        for k in range(9):
            x = -0.6 + 1.2 * k / 8 + rng.uniform(-0.05, 0.05)
            col = ["#67e8f9", "#a5f3fc", "#22d3ee"][k % 3]
            _gem_acc(av, T, (x, top + 0.22 + rng.uniform(0, 0.25), 0.95 + rng.uniform(-0.25, 0.25)),
                     0.2 + rng.uniform(0, 0.08), col, "pack_gem%d" % (k % 3))



# ------------------------------------------------------------------ Episode 004 (The World's Most Useless Superpower)
def emblem(letter="T", fill="#e8c04a", edge="#8a6a1c", ink="#b3261e", shape="shield"):
    """a hero chest emblem: a gold shield / circle with one big letter or symbol."""
    im, d = _canvas()
    if shape == "shield":
        d.polygon([(20, 24), (236, 24), (236, 120), (128, 240), (20, 120)], fill=edge)
        d.polygon([(34, 36), (222, 36), (222, 116), (128, 222), (34, 116)], fill=fill)
    else:
        d.ellipse([12, 12, 244, 244], fill=edge)
        d.ellipse([26, 26, 230, 230], fill=fill)
    if letter == "bolt":
        d.polygon([(150, 30), (70, 140), (124, 140), (96, 230), (190, 108), (134, 108), (170, 30)], fill=ink)
    elif letter == "clock":
        d.ellipse([60, 60, 196, 196], outline=ink, width=14)
        d.line([(128, 128), (128, 78)], fill=ink, width=14)
        d.line([(128, 128), (166, 146)], fill=ink, width=12)
    elif letter == "star":
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            r = 100 if k % 2 == 0 else 42
            pts.append((128 + r * math.cos(a), 128 + r * math.sin(a)))
        d.polygon(pts, fill=ink)
    elif letter == "potato":
        d.ellipse([48, 70, 208, 190], fill=ink)
        for x, y in ((92, 104), (150, 120), (118, 158), (168, 154)):
            d.ellipse([x - 9, y - 7, x + 9, y + 7], fill="#5a3a1a")
    elif letter == "ring":
        d.ellipse([58, 58, 198, 198], outline=ink, width=22)
        d.ellipse([104, 104, 152, 152], fill=ink)
    else:
        f = ImageFont.truetype(FONT, 170)
        bb = f.getbbox(letter)
        d.text((128 - (bb[0] + bb[2]) / 2, (112 if shape == "shield" else 128) - (bb[1] + bb[3]) / 2), letter,
               font=f, fill=ink)
    return im


def fries_logo():
    im, d = _canvas()
    for k, x in enumerate(range(70, 190, 24)):                       # golden fries
        d.rectangle([x, 30 + (k % 2) * 14, x + 16, 150], fill="#ffd23f", outline="#c99a12", width=3)
    d.polygon([(48, 110), (208, 110), (190, 236), (66, 236)], fill="#e63946", outline="#9d1c26")
    d.text((92, 150), "SF", font=ImageFont.truetype(FONT, 64), fill="#ffd23f")
    return im


def hoodie_max(P, skin, body="#ff7a1a", band="#ffd23f", pants="#1fa39a", shoe="#e63946"):
    T, arms, legs = "Torso", ["Left Arm", "Right Arm"], ["Left Leg", "Right Leg"]
    dark = (rgb(body) * 0.78).tolist()
    P.fill(P.where(T), body)
    P.fill(P.where(arms), body)
    P.fill(P.where(arms, "FBRL", y=(-0.68, -0.5)), dark, edge=0.0)                # ribbed cuffs
    _hands(P, skin, -0.68)
    P.fill(P.where(T, "FBRL", y=(-0.12, 0.12)), band, edge=0.0)                    # a bright chest band
    P.fill(P.where(arms, "FBRL", y=(0.18, 0.36)), band, edge=0.0)                  # matching sleeve bands
    P.fill(P.where(T, "F", s=(-0.55, 0.55), y=(-0.78, -0.32)), dark, edge=0.0)     # front pocket
    P.fill(P.where(T, "F", s=(-0.5, 0.5), y=(-0.74, -0.36)), body, edge=0.0)
    for sx in (-0.18, 0.18):                                                       # drawstrings
        P.fill(P.where(T, "F", s=(sx - 0.03, sx + 0.03), y=(0.45, 0.92)), "#fff4e0", edge=0.0)
    P.fill(P.where(T, "FBRL", y=(-1.01, -0.86)), dark, edge=0.0)                    # hem
    P.fill(P.where(legs), pants)
    for leg, sd in (("Right Leg", "R"), ("Left Leg", "L")):
        P.fill(P.where(leg, sd, s=(-0.05, 0.05)), (rgb(pants) * 0.8).tolist(), edge=0.0)
    _shoes(P, shoe, "#f4f4f4")
    P.fill(P.where(T, "T"), body)


def hoodie_alex(P, skin):
    """Episode 007's Alex: teal hoodie with white bands, dark jeans, pink-red sneakers (never confused with Max)."""
    hoodie_max(P, skin, body="#13b5a6", band="#f4f4f4", pants="#2b2d42", shoe="#ff3864")


def letterman(P, skin, body="#c1121f", sleeve="#f4f1ea", trim="#ffd23f", pants="#16161a", letter="B"):
    """Episode 007's Brad, the richest bully in school: red letterman jacket, cream sleeves, gold trim, a big gold
    letter, a gold chain, black jeans, white sneakers."""
    T, arms, legs = "Torso", ["Left Arm", "Right Arm"], ["Left Leg", "Right Leg"]
    P.fill(P.where(T), body)
    P.fill(P.where(arms), sleeve)
    P.fill(P.where(arms, "FBRL", y=(-0.7, -0.56)), trim, edge=0.0)                # striped cuffs
    P.fill(P.where(arms, "FBRL", y=(-0.56, -0.5)), body, edge=0.0)
    _hands(P, skin, -0.7)
    P.fill(P.where(T, "FBRL", y=(-1.01, -0.86)), trim, edge=0.0)                    # striped hem
    P.fill(P.where(T, "FBRL", y=(-0.86, -0.8)), body, edge=0.0)
    P.fill(P.where(T, "F", s=(-0.04, 0.04), y=(-0.86, 0.9)), (rgb(body) * 0.7).tolist(), edge=0.0)   # zip line
    P.decal(T, "F", collar(trim, "#7a1414"), (0, 0.88), (1.5, 0.6))
    for k in range(9):                                                              # gold chain over the chest
        x = -0.42 + 0.105 * k
        y = 0.62 - 0.5 * (1 - ((x / 0.42) ** 2))
        P.fill(P.where(T, "F", s=(x - 0.045, x + 0.045), y=(y - 0.04, y + 0.04)), "#ffd23f", edge=0.0)
    P.decal(T, "F", emblem(letter, trim, "#a16207", "#c1121f", "circle"), (-0.45, -0.2), (0.62, 0.62))
    P.text(T, "B", "BRAD", (0, 0.35), 0.32, trim, outline="#7a1414", max_w=1.6)
    P.fill(P.where(legs), pants)
    _shoes(P, "#f4f4f4", "#c9c9c9")
    P.fill(P.where(T, "T"), body)


def fry_uniform(P, skin, shirt="#d62828", trim="#ffd23f", pants="#22252b"):
    T, arms, legs = "Torso", ["Left Arm", "Right Arm"], ["Left Leg", "Right Leg"]
    P.fill(P.where(T), shirt)
    P.fill(P.where(arms), shirt)
    P.fill(P.where(arms, "FBRL", y=(-0.1, 0.02)), trim, edge=0.0)                  # short sleeves with a stripe
    _hands(P, skin, -0.02)
    P.decal(T, "F", collar(trim, "#9d1c26"), (0, 0.88), (1.5, 0.6))
    P.fill(P.where(T, "F", s=(-0.8, 0.8), y=(-1.0, 0.05)), "#f6f1e7", edge=0.0)     # white apron
    P.fill(P.where(T, "F", s=(-0.8, 0.8), y=(0.02, 0.07)), "#c9c2b4", edge=0.0)
    P.decal(T, "F", fries_logo(), (0.0, -0.45), (0.8, 0.8))
    P.decal(T, "F", name_tag(), (-0.52, 0.42), (0.4, 0.12))
    P.text(T, "B", "SUPER FRIES", (0, 0.4), 0.3, trim, outline="#7a1414", max_w=1.75)
    P.fill(P.where(legs), pants)
    _shoes(P)
    P.fill(P.where(T, "T"), shirt)


def hero_suit(P, skin, suit, trim, emblem_img=None, boots=None, gloves=None, belt=None, muscles=False,
              trunks=None):
    T, arms, legs = "Torso", ["Left Arm", "Right Arm"], ["Left Leg", "Right Leg"]
    dark = (rgb(suit) * 0.72).tolist()
    P.fill(P.where(T), suit, fabric=0.02)
    P.fill(P.where(arms), suit, fabric=0.02)
    P.fill(P.where(legs), suit, fabric=0.02)
    if gloves:
        P.fill(P.where(arms, "FBRL", y=(-2, -0.45)), gloves, edge=0.05)
        P.fill(P.where(arms, "D"), gloves, edge=0.0)
    else:
        P.fill(P.where(arms, "FBRL", y=(-0.5, -0.4)), trim, edge=0.0)
    if boots:
        P.fill(P.where(legs, "FBRL", y=(-2, -0.25)), boots, edge=0.05)
        P.fill(P.where(legs, "FBRL", y=(-0.3, -0.2)), trim, edge=0.0)
        P.fill(P.where(legs, "D"), (rgb(boots) * 0.6).tolist(), edge=0.0)
    else:
        _shoes(P, dark, "#121214")
    if trunks:
        P.fill(P.where(T, "FBRL", y=(-1.01, -0.72)), trunks, edge=0.0)
        P.fill(P.where(legs, "FBRL", y=(0.75, 1.01)), trunks, edge=0.0)
    if belt:
        P.fill(P.where(T, "FBRL", y=(-0.86, -0.7)), belt, edge=0.0)
        P.fill(P.where(T, "F", s=(-0.16, 0.16), y=(-0.9, -0.66)), (rgb(belt) * 0.75).tolist(), edge=0.0)
    for sd in ("R", "L"):                                                           # side stripes
        P.fill(P.where(T, sd, s=(-0.08, 0.08)), trim, edge=0.0)
        for leg in legs:
            P.fill(P.where(leg, sd, s=(-0.06, 0.06), y=(-0.2, 1.0)), trim, edge=0.0)
    if muscles:                                                                     # pecs and abs, drawn in shade
        P.fill(P.where(T, "F", s=(-0.02, 0.02), y=(-0.6, 0.55)), dark, edge=0.0)
        for yb in (-0.45, -0.2, 0.05):
            P.fill(P.where(T, "F", s=(-0.45, 0.45), y=(yb - 0.02, yb + 0.02)), dark, edge=0.0)
        for sx in (-0.5, 0.5):
            P.fill(P.where(T, "F", s=(sx - 0.42, sx + 0.42), y=(0.2, 0.24)), dark, edge=0.0)
    if emblem_img is not None:
        P.decal(T, "F", emblem_img, (0.0, 0.5), (0.95, 0.95))
    P.fill(P.where(T, "T"), suit)


def firefighter(P, skin, coat="#c9a227", band="#e5e7eb", pants="#3b3b3b"):
    T, arms, legs = "Torso", ["Left Arm", "Right Arm"], ["Left Leg", "Right Leg"]
    P.fill(P.where(T), coat)
    P.fill(P.where(arms), coat)
    _hands(P, skin, -0.7)
    P.fill(P.where(arms, "FBRL", y=(-0.74, -0.62)), "#2b2b2b", edge=0.0)
    for yb in (-0.62, 0.0):                                                          # reflective bands
        P.fill(P.where(T, "FBRL", y=(yb - 0.08, yb + 0.08)), band, edge=0.0)
        P.fill(P.where(T, "FBRL", y=(yb - 0.03, yb + 0.03)), "#f4d03f", edge=0.0)
    P.fill(P.where(arms, "FBRL", y=(-0.45, -0.3)), band, edge=0.0)
    P.fill(P.where(T, "F", s=(-0.04, 0.04)), "#2b2b2b", edge=0.0)
    P.fill(P.where(legs), pants)
    P.fill(P.where(legs, "FBRL", y=(-0.35, -0.22)), band, edge=0.0)
    _shoes(P)
    P.text(T, "B", "FIRE", (0, 0.4), 0.42, band, outline="#3b2b06", max_w=1.6)
    P.fill(P.where(T, "T"), coat)


def coverall(P, skin, suit="#1f3a5f", band="#ff7a1a", stripe="#ffd23f", name="DANIEL"):
    """Episode 005: Daniel's maintenance coveralls: navy, orange hi-vis bands, MAINTENANCE on the back."""
    T, arms, legs = "Torso", ["Left Arm", "Right Arm"], ["Left Leg", "Right Leg"]
    P.fill(P.where(T), suit)
    P.fill(P.where(arms), suit)
    _hands(P, skin, -0.7)
    P.fill(P.where(arms, "FBRL", y=(-0.74, -0.62)), "#2b2b2b", edge=0.0)          # work gloves' cuffs
    for yb in (-0.55,):
        P.fill(P.where(T, "FBRL", y=(yb - 0.09, yb + 0.09)), band, edge=0.0)
        P.fill(P.where(T, "FBRL", y=(yb - 0.03, yb + 0.03)), stripe, edge=0.0)
    P.fill(P.where(arms, "FBRL", y=(-0.42, -0.28)), band, edge=0.0)
    P.fill(P.where(T, "F", s=(-0.035, 0.035)), "#14263f", edge=0.0)              # the zip
    P.fill(P.where(legs), suit)
    P.fill(P.where(legs, "FBRL", y=(-0.42, -0.28)), band, edge=0.0)
    P.fill(P.where(legs, "FBRL", y=(-0.38, -0.32)), stripe, edge=0.0)
    _shoes(P)
    P.text(T, "B", "MAINTENANCE", (0, 0.35), 0.24, "#ffffff", outline="#0b1626", max_w=1.7)
    P.text(T, "F", name, (0.45, 0.45), 0.16, "#ffffff", outline="#0b1626", max_w=0.7)
    P.fill(P.where(T, "T"), suit)


def _ep4(suit, trim, emb, **kw):
    return lambda P, skin: hero_suit(P, skin, suit, trim, emb, **kw)


OUTFITS = {
    # name: base character; paint = outfit painter (none: the base's own clothes); height (metadata); scale (drawn
    # size, 1 = everyone; the renderer scales from the feet); drop / add / recolor accessories; skin; arms (longer
    # arms x), claws; face (its own face from assets/generated/faces, with the .glow.png mask if there is one)
    # Episode 001: Jake is played by remy as he is; Oliver and Emma are milo and lily drawn smaller ("little")
    "oliver": dict(base="milo", height=0.85, scale=0.85, role="Oliver, the first missing boy (Episode 001)"),
    "emma": dict(base="lily", height=0.85, scale=0.85, role="Emma, the girl who came back (Episode 001)"),
    "officer": dict(base="dad", paint=police, role="the investigating police officer", drop=["Pal Hair"],
                    add=[("principal", "BuzzCut", "#6b4226"), ("pizza_guy", "Red Cap", "#1f2d57")]),
    "officer_old": dict(base="dad", paint=police, role="the same officer, twenty years later", drop=["Pal Hair"],
                        add=[("principal", "BuzzCut", "#a9a9a6"), ("principal", "GrayOfficerStache", None),
                             ("pizza_guy", "Red Cap", "#1f2d57")]),
    "officer2": dict(base="doctor", paint=police, height=1.2, role="police officer", drop=["HAIR"],
                     add=[("principal", "BuzzCut", "#1c1714"), ("pizza_guy", "Red Cap", "#1f2d57")]),
    "officer3": dict(base="pizza_guy", paint=police, role="police officer", recolor=[("Red Cap", "#1f2d57")]),
    "driver": dict(base="fogg", paint=ice_cream_man, role="the ice cream truck driver (Episode 001)",
                   drop=["Mailman Bag", "mustache"], add=[("pizza_guy", "Red Cap", "#f4f3ef")]),
    "driver_monster": dict(base="fogg", paint=monster_uniform, height=1.65, scale=1.45, skin="#a7b0a3", arms=1.9, claws=True,
                           face="white_eyes", role="what the driver really is (Episode 001): tall, long arms, "
                                                    "glowing white eyes, a huge smile, the uniform torn",
                           drop=["Mailman Bag", "mustache"], add=[("pizza_guy", "Red Cap", "#c9c4b6")]),
    # Episode 002 (Every Step Costs $1): the hero is kai in his yellow hoodie; his backpack changes with the plan
    "hero_pack": dict(base="kai", pack="school", role="the hero, school backpack (Episode 002)"),
    "hero_books": dict(base="kai", pack="books", role="the hero, backpack stuffed with schoolbooks (Episode 002)"),
    "hero_torn": dict(base="kai", pack="torn", role="the hero, backpack ripped open (Episode 002)"),
    "hero_soldiers": dict(base="kai", pack="soldiers", role="the hero, backpack of 1000 toy soldiers (Episode 002)"),
    "rich_girl": dict(base="skye", pack="diamonds", role="the richest girl in school: backpack of diamonds (Episode 002)"),
    "baby": dict(base="ben", height=0.5, scale=0.5, role="a millionaire baby (Episode 002)"),
    "bodyguard": dict(base="principal", role="the mayor's bodyguard: black suit, shades (Episode 002)",
                      drop=["Stache"], add=[("skye", "Glasses", None)]),
    # Episode 004: The World's Most Useless Superpower
    "max": dict(base="jax", paint=hoodie_max, role="Max, the potato hero: messy hair, orange hoodie, teal jeans"),
    "max_fry": dict(base="jax", paint=fry_uniform, add=[("pizza_guy", "Red Cap", "#d62828")],
                    role="Max at work: SUPER FRIES uniform, red cap"),
    "max_hero": dict(base="jax", paint=_ep4("#ff7a1a", "#ffd23f", emblem("potato", "#ffd23f", "#a16207", "#8b5a2b", "circle"), boots="#e63946", gloves="#ffd23f",
                                            belt="#1fa39a"), cape="#ffd23f",
                     role="Max, the famous superhero: orange suit, yellow cape (the ending)"),
    "titan": dict(base="dad", height=1.45, scale=1.25, cape="#c1121f",
                  paint=_ep4("#1d4ed8", "#facc15", emblem("T", "#facc15", "#a16207", "#c1121f"), boots="#c1121f", gloves="#c1121f", belt="#facc15",
                             muscles=True),
                  role="Titan, the strongest superhero in the country: tall, blue suit, red cape, gold T"),
    "nova": dict(base="zoe", cape="#f472b6", paint=_ep4("#7c3aed", "#f9a8d4", emblem("star", "#f9a8d4", "#be185d", "#7c3aed", "circle"), boots="#f472b6",
                                                         gloves="#f472b6"), role="Nova, a flying hero"),
    "blink": dict(base="dex", paint=_ep4("#111827", "#22d3ee", emblem("ring", "#111827", "#22d3ee", "#22d3ee", "circle"), boots="#22d3ee", belt="#22d3ee"),
                  role="Blink, a teleporting hero"),
    "bolt": dict(base="kai", paint=_ep4("#dc2626", "#facc15", emblem("bolt", "#facc15", "#a16207", "#dc2626", "circle"), boots="#facc15", gloves="#facc15"),
                 role="Bolt, a super-speed hero"),
    "tick": dict(base="theo", paint=_ep4("#15803d", "#fde68a", emblem("clock", "#fde68a", "#a16207", "#15803d", "circle"), belt="#fde68a"),
                 role="Tick, the hero who stops time (only for homework)"),
    "fire1": dict(base="dad_rain", paint=firefighter, recolor=[("Rain Protection Hat", "#c1121f")],
                  role="a firefighter"),
    "fire2": dict(base="gary", paint=firefighter, add=[("dad_rain", "Rain Protection Hat", "#c1121f")],
                  role="a firefighter"),
    # Episode 006: In This Town, You're Not Allowed to Have Pets. The imposters: one consistent creature look
    # (grey-green skin, white glowing eyes + huge smile, long clawed arms) wearing the clothes of who they pretend to be
    "imp_dad": dict(base="dad", skin="#8a9a86", face="white_eyes", arms=1.55, claws=True, height=1.1, scale=1.08,
                    role="the fake father revealed (Episode 006): Dad's own clothes, grey-green skin, white eyes"),
    "imp_neighbor": dict(base="gary", skin="#8a9a86", face="white_eyes", arms=1.55, claws=True, height=1.1, scale=1.08,
                         role="an imposter neighbour (Episode 006)"),
    "imp_neighbor2": dict(base="mom", skin="#8a9a86", face="white_eyes", arms=1.5, claws=True, height=1.1, scale=1.06,
                          role="an imposter neighbour (Episode 006)"),
    "imp_teacher": dict(base="teacher", skin="#8a9a86", face="white_eyes", arms=1.5, claws=True, height=1.1,
                        scale=1.06, role="an imposter teacher (Episode 006)"),
    "imp_officer": dict(base="officer", skin="#8a9a86", face="white_eyes", arms=1.55, claws=True, height=1.1,
                        scale=1.08, role="an imposter police officer (Episode 006)"),
    "imp_officer2": dict(base="officer2", skin="#8a9a86", face="white_eyes", arms=1.55, claws=True, height=1.1,
                         scale=1.08, role="an imposter police officer (Episode 006)"),
    "imp_lady": dict(base="lunchlady", skin="#8a9a86", face="white_eyes", arms=1.5, claws=True, height=1.1, scale=1.06,
                     role="an imposter neighbour (Episode 006)"),
    # Episode 005: Everyone Had 10 Minutes of Oxygen Left
    "daniel": dict(base="dad", paint=coverall, add=[("dad_rain", "Rain Protection Hat", "#f2b705")],
                   role="Daniel, the maintenance worker: navy coveralls, orange hi-vis bands, a yellow work hat"),
    # Episode 007: Every Punch Makes You $1,000 Richer
    "alex": dict(base="remy", paint=hoodie_alex, role="Alex, who loves getting punched: messy dark hair, teal hoodie"),
    "brad": dict(base="dex", paint=letterman, height=1.12, scale=1.1,
                 role="Brad, the richest bully in school: blue hair, red letterman jacket, gold B, gold chain"),
    "dealer": dict(base="principal", role="the luxury car dealer: black suit, tie"),
}


def recolor_png(src, dst, target):
    """a coloured accessory picture -> the same shading in another colour (keeps light/dark and alpha)."""
    im = np.asarray(Image.open(src).convert("RGBA"), np.float32)
    lum = im[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    a = im[..., 3] > 8
    ref = np.median(lum[a]) if a.any() else 128.0
    k = (lum / max(ref, 1.0))[..., None]
    t = rgb(target)[None, None, :]
    light = t + (255 - t) * np.clip(k - 1.0, 0, 1) * 0.4             # brighter than the base: a little lighter
    out = np.where(k > 1.0, light, t * k)
    im[..., :3] = np.clip(out, 0, 255)
    Image.fromarray(im.astype(np.uint8), "RGBA").save(dst)


def _acc(avatar, name_part):
    for a in avatar["accessories"]:
        if name_part.lower() in a["name"].lower():
            return a
    raise SystemExit("no accessory matching %r" % name_part)


def build(name, spec):
    base = spec["base"]
    src, dst = os.path.join(AV, base), os.path.join(AV, name)
    av = json.load(open(os.path.join(src, "avatar.json")))
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(dst):                                         # a clean rebuild
        os.remove(os.path.join(dst, f))
    shutil.copy(os.path.join(src, "face.png"), os.path.join(dst, "face.png"))
    av["name"] = name
    if spec.get("height"):
        av["height"] = spec["height"]
    if spec.get("scale"):                                             # drawn bigger than everyone (the renderer)
        av["scale"] = spec["scale"]
    av["role"] = spec.get("role", "")
    av["outfit"] = dict(base=base, painted=bool(spec.get("paint")))
    keep = []
    for a in av["accessories"]:
        if any(d.lower() in a["name"].lower() for d in spec.get("drop", [])):
            continue
        keep.append(a)
    av["accessories"] = keep
    for nm, col in spec.get("recolor", []):
        a = _acc(av, nm)
        new = "acc_%s_%s.png" % (a["id"], name)
        recolor_png(os.path.join(src, a["texture"]), os.path.join(dst, new), col)
        a["texture"] = new
    for other, nm, col in spec.get("add", []):
        o = json.load(open(os.path.join(AV, other, "avatar.json")))
        a = dict(_acc(o, nm))
        new = "acc_%s_%s.png" % (a["id"], name)
        if col:
            recolor_png(os.path.join(AV, other, a["texture"]), os.path.join(dst, new), col)
        else:
            shutil.copy(os.path.join(AV, other, a["texture"]), os.path.join(dst, new))
        a["texture"] = new
        av["accessories"].append(a)
    for a in av["accessories"]:                                       # the rest: copy as they are
        if a["texture"] and not os.path.exists(os.path.join(dst, a["texture"])):
            shutil.copy(os.path.join(src, a["texture"]), os.path.join(dst, a["texture"]))
    if spec.get("skin"):
        av["parts"]["Head"]["color"] = (rgb(spec["skin"]) / 255.0).tolist()
    body = np.asarray(Image.open(os.path.join(src, "body.png")).convert("RGBA")).copy()
    if spec.get("paint"):
        P = Painter(av, body)
        skin = (np.array(av["parts"]["Head"]["color"]) * 255).tolist()
        spec["paint"](P, skin)
        body = P.result()
    Image.fromarray(body, "RGBA").save(os.path.join(dst, "body.png"), optimize=True)
    if spec.get("arms"):                                              # geometry changes come after the painting
        stretch_arms(av, spec["arms"])
        if spec.get("claws"):
            claws(av, spec["arms"])
    if spec.get("cape"):                                              # Episode 004 hero capes (a thin box behind)
        _box_acc(av, "Torso", (0.0, -0.4, 0.58), (1.9, 2.8, 0.07), spec["cape"], "cape")
        _box_acc(av, "Torso", (0.0, 0.93, 0.5), (2.05, 0.16, 0.2), spec["cape"], "cape")
    if spec.get("pack"):                                              # Episode 002 backpacks (solid accessories)
        backpack(av, spec["pack"])
    if spec.get("face"):                                              # its own face (+ glow mask if there is one)
        fdir = os.path.join(ROOT, "assets", "generated", "faces")
        shutil.copy(os.path.join(fdir, spec["face"] + ".png"), os.path.join(dst, "face.png"))
        if os.path.exists(os.path.join(fdir, spec["face"] + ".glow.png")):
            shutil.copy(os.path.join(fdir, spec["face"] + ".glow.png"), os.path.join(dst, "face.glow.png"))
    json.dump(av, open(os.path.join(dst, "avatar.json"), "w"))
    print("built", name, "from", base, "(painted)" if spec.get("paint") else "")


def sides(base):
    src = os.path.join(AV, base)
    av = json.load(open(os.path.join(src, "avatar.json")))
    body = np.asarray(Image.open(os.path.join(src, "body.png")).convert("RGBA")).copy()
    P = Painter(av, body)
    for sd, c in zip(SIDES, ("#e03030", "#3050e0", "#30c040", "#e0d030", "#ffffff", "#101010")):
        P.fill(P.where(sides=sd), c, fabric=0.0, edge=0.0)
    P.text("Torso", "F", "FRONT", (0.3, 0.3), 0.4, "#ffffff")
    build_spec = dict(base=base)
    build("zz_sides", build_spec)
    Image.fromarray(P.result(), "RGBA").save(os.path.join(AV, "zz_sides", "body.png"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["build", "sides"])
    ap.add_argument("names", nargs="*")
    a = ap.parse_args()
    if a.mode == "sides":
        sides(a.names[0] if a.names else "remy")
        return
    for n in a.names or list(OUTFITS):
        build(n, OUTFITS[n])


if __name__ == "__main__":
    main()
