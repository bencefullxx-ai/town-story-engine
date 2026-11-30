"""Bedroom kit: a kid's bedroom built INTO one house of a street set, so its window looks out on the real street
(DanBloxStory Episode 001: Jake's room, Oliver's room, the last "maybe yours" room; 2026-11-30).

    room(street_build, rng, lk, house=(0, 0.0), storey=1, deco=JAKE, street_kw={})

The street is built first without that house (street_build(rng, lk, skip=[house], ...)), then turned 180 degrees and
lowered, so the bedroom floor is at z = 0 around the origin and the open side faces +y like every set. The window is
in the middle of the back wall (y = D0) and looks out on the street (toward -y). Street positions map into the room
with to_room(): (sx, sy, sz) -> (hx - sx, -36 - sy + D0, sz - floor_z). The street lamps, cars, houses and yards are
the same objects as in the street shots, so the view matches them.

Pieces (deco sets the colours): bed on legs (room to hide under it, pillow at the head), bedside table with a lamp,
desk with a chair, a corkboard (the newspaper clipping pins there in Jake's room), shelves with toys, posters, a
rug, a door on the right wall, curtains. Side walls and the ceiling are cutaways (any camera angle works).
Spots (in the set json): bed_side, window, desk, door, under_bed, pillow, the outside curb for the truck.
"""
import math

import bpy

import sets as S
from sets import Batch, mat, emit_mat

W, D0, D1, H = 11.0, -8.0, 16.0, 9.4          # half width, back (window) wall, open front, ceiling
WIN_W, WIN_H, WIN_Z = 6.4, 5.0, 4.6           # window opening (centre height above the floor)
FRONT_Y = -36.0                               # the far houses' front wall in the street sets
FLOOR_Z = {0: 1.2, 1: 1.2 + 9.5}              # street height of the ground floor / upstairs floor

JAKE = dict(wall="#a9c6dd", wall2="#9dbbd3", floor="#a0714b", rug="#2f5f9e", rug2="#e2b04a", blanket="#d9473f",
            blanket2="#f2f2ec", wood="#6b4428", curtain="#2c4a73", posters=("#e0663f", "#3fa7e0", "#4fbf6a"),
            corkboard=True, piggy=True)
OLIVER = dict(wall="#f3dfa2", wall2="#ead38f", floor="#9a6b45", rug="#7a4fa0", rug2="#f0c75e", blanket="#7d4fd0",
              blanket2="#f6efe0", wood="#7a4b2f", curtain="#9c3d54", posters=("#4fbf6a", "#e0663f", "#f2c230"),
              corkboard=False, piggy=False)
GUEST = dict(wall="#d6c8e6", wall2="#cbbcdd", floor="#8f6644", rug="#3a7d6c", rug2="#e7d3a1", blanket="#3a7d6c",
             blanket2="#efe8dc", wood="#5f3f28", curtain="#5b3f7a", posters=("#f2c230", "#3fa7e0", "#e0663f"),
             corkboard=False, piggy=False)

XF = {}                                        # the last room's mapping (to_room)


def street(name):
    """a saved street set's module (render/setlib/<name>.py) to build the room into."""
    import importlib.util
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "setlib", name + ".py")
    spec = importlib.util.spec_from_file_location("setlib_%s_room" % name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def to_room(sx, sy, sz=0.0):
    """a street position -> the same spot in the bedroom set's coordinates."""
    return (XF["hx"] - sx, FRONT_Y - sy + D0, sz - XF["fz"])


def _light(name, kind, loc, energy, color, size=1.0, rot=None):
    lt = bpy.data.lights.new(name, kind)
    lt.energy = energy
    lt.color = color
    if kind == "AREA":
        lt.size = size
    else:
        lt.shadow_soft_size = size
    ob = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    return ob


def _cut(objs, p, n):
    objs = objs if isinstance(objs, list) else [objs]
    S.cutaway(objs, p, n)


def room(street_build, rng, lk, house=(0, 0.0), storey=1, deco=None, street_kw=None):
    deco = deco or JAKE
    night = bool(lk.get("night"))
    k = float(lk.get("lights", 1.0))
    hx = house[1]
    fz = FLOOR_Z[storey]
    XF.update(hx=hx, fz=fz)

    # 1. the street around the room, without this house; then turned and lowered under the room
    before = set(bpy.data.objects)
    n_occ = len(S.OCCLUDERS)
    street_build(rng, lk, skip=[tuple(house)], **(street_kw or {}))
    del S.OCCLUDERS[n_occ:]                                   # outside things never stand between camera and actors
    xf = bpy.data.objects.new("street_xform", None)
    bpy.context.scene.collection.objects.link(xf)
    for ob in set(bpy.data.objects) - before - {xf}:
        if ob.parent is None:
            ob.parent = xf
    xf.rotation_euler = (0.0, 0.0, math.pi)                  # (sx, sy, sz) -> (hx - sx, FRONT_Y + D0 - sy, sz - fz)
    xf.location = (hx, FRONT_Y + D0, -fz)
    bpy.context.view_layer.update()

    # 2. the room
    wall = mat("br_wall_" + deco["wall"][1:], deco["wall"], 0.9)
    wall2 = mat("br_wall2_" + deco["wall2"][1:], deco["wall2"], 0.9)
    trim = mat("br_trim", "#f6f1e8", 0.7)
    floor = mat("br_floor_" + deco["floor"][1:], deco["floor"], 0.55)
    wood = mat("br_wood_" + deco["wood"][1:], deco["wood"], 0.6)
    outside = mat("br_out", "#8fc4ec", 0.8)
    plank = mat("br_plank", "#000000", 0.9)

    F = Batch("br_floor")
    F.box((0, (D0 + D1) / 2, -0.25), (2 * W + 2, D1 - D0 + 2, 0.5), floor)
    for x in range(-10, 11, 2):                                                     # floor boards
        F.box((x + 0.5, (D0 + D1) / 2, 0.005), (0.06, D1 - D0, 0.01), plank)
    F.build()

    # back wall around the window opening (outside face painted like the house siding)
    x0, x1 = -WIN_W / 2, WIN_W / 2
    z0, z1 = WIN_Z - WIN_H / 2, WIN_Z + WIN_H / 2
    Bk = Batch("br_back")
    for (cx, cz, sx, sz) in (((-W + x0) / 2 - 0.5, H / 2, (x0 + W) + 1, H),             # left of the window
                             ((W + x1) / 2 + 0.5, H / 2, (W - x1) + 1, H),              # right
                             (0.0, z0 / 2, WIN_W, z0),                                  # below
                             (0.0, (z1 + H) / 2, WIN_W, H - z1)):                       # above
        Bk.box((cx, D0 - 0.3, cz), (sx, 0.6, sz), wall)
        Bk.box((cx, D0 - 0.62, cz), (sx, 0.04, sz), outside)
    Bk.box((0, D0 + 0.02, 0.35), (2 * W, 0.12, 0.7), trim)                              # skirting
    # window frame, sill, cross muntins (open: no glass, the street is right there)
    for (cx, cz, sx, sz) in ((x0 - 0.2, WIN_Z, 0.4, WIN_H + 0.8), (x1 + 0.2, WIN_Z, 0.4, WIN_H + 0.8),
                             (0.0, z1 + 0.2, WIN_W + 0.8, 0.4), (0.0, z0 - 0.2, WIN_W + 0.8, 0.4)):
        Bk.box((cx, D0 + 0.05, cz), (sx, 0.9, sz), trim)
    Bk.box((0.0, D0 + 0.45, z0 - 0.35), (WIN_W + 1.6, 1.0, 0.3), trim)                 # sill
    Bk.box((0.0, D0 - 0.3, WIN_Z), (0.18, 0.12, WIN_H), trim)                           # muntins (thin)
    Bk.box((0.0, D0 - 0.3, WIN_Z + 0.6), (WIN_W, 0.12, 0.18), trim)
    objs = Bk.build()
    # the back wall stays (camera outside looking in at the window: shots from the street side are in the street set)

    for side in (-1, 1):                                                               # side walls (cutaways)
        Sw = Batch("br_side_%d" % side)
        Sw.box((side * (W + 0.3), (D0 + D1) / 2, H / 2), (0.6, D1 - D0 + 1.2, H), wall2)
        Sw.box((side * (W - 0.06), (D0 + D1) / 2, 0.35), (0.12, D1 - D0, 0.7), trim)
        _cut(Sw.build(), (side * W, 0.0, 0.0), (-side, 0.0, 0.0))
    Ce = Batch("br_ceiling")
    Ce.box((0, (D0 + D1) / 2, H + 0.25), (2 * W + 1.2, D1 - D0 + 1.2, 0.5), mat("br_ceil", "#f4efe6", 0.9))
    Ce.box((0, 2.0, H - 0.1), (2.2, 2.2, 0.2), emit_mat("br_ceil_lamp", "#fff4dc", 0.08 if night else 0.6))
    _cut(Ce.build(), (0.0, 0.0, H), (0.0, 0.0, -1.0))
    Fr = Batch("br_front")                                                              # a front wall: only seen
    Fr.box((0, D1 + 0.3, H / 2), (2 * W + 1.2, 0.6, H), wall2)                          # in reverse shots
    _cut(Fr.build(), (0.0, D1, 0.0), (0.0, -1.0, 0.0))

    # curtains + rod
    cur = mat("br_curtain_" + deco["curtain"][1:], deco["curtain"], 0.9)
    Cu = Batch("br_curtains")
    for sx in (-1, 1):
        for j in range(3):                                                               # folds
            Cu.box((sx * (WIN_W / 2 + 0.9 + j * 0.55), D0 + 0.7 + (j % 2) * 0.12, WIN_Z + 0.2), (0.6, 0.3, WIN_H + 1.6),
                   cur)
    Cu.box((0, D0 + 0.75, z1 + 1.1), (WIN_W + 5.2, 0.18, 0.18), mat("br_rod", "#9aa1aa", 0.35, spec=0.7))
    Cu.build()

    # bed (headboard on the back wall, left of the window): legs, frame, mattress, blanket, pillow
    blanket = mat("br_blanket_" + deco["blanket"][1:], deco["blanket"], 0.9)
    sheet = mat("br_sheet_" + deco["blanket2"][1:], deco["blanket2"], 0.9)
    bx0, bx1, by0, by1 = -10.6, -5.2, D0 + 0.2, D0 + 8.8
    bxc, byc = (bx0 + bx1) / 2, (by0 + by1) / 2
    Bd = Batch("br_bed")
    for lx in (bx0 + 0.3, bx1 - 0.3):
        for ly in (by0 + 0.3, by1 - 0.3):
            Bd.box((lx, ly, 0.9), (0.4, 0.4, 1.8), wood)
    Bd.box((bxc, byc, 2.05), (bx1 - bx0, by1 - by0, 0.5), wood)                          # frame (underside 1.8)
    Bd.box((bxc, byc, 2.7), (bx1 - bx0 - 0.3, by1 - by0 - 0.3, 0.8), sheet)              # mattress (top 3.1)
    Bd.box((bxc, byc + 1.5, 3.2), (bx1 - bx0 - 0.1, by1 - by0 - 3.0, 0.3), blanket)      # blanket
    Bd.box((bxc, by0 + 3.2, 3.32), (bx1 - bx0 - 0.1, 0.7, 0.18), sheet)                  # folded edge
    Bd.box((bxc, by0 + 0.1, 3.4), (bx1 - bx0 + 0.3, 0.5, 4.6), wood)                     # headboard
    Bd.box((bxc, by1 - 0.1, 2.6), (bx1 - bx0 + 0.3, 0.4, 2.6), wood)                     # footboard
    Bd.build()
    Pw = Batch("br_pillow")                                                              # the pillow (a spot)
    Pw.box((bxc, by0 + 1.45, 3.45), (3.6, 1.7, 0.7), mat("br_pillow", "#fbfaf4", 0.9))
    Pw.build()

    # bedside table + lamp between the bed and the window
    Bs = Batch("br_bedside")
    Bs.box((-4.2, D0 + 1.1, 1.2), (1.8, 1.8, 2.4), wood)
    Bs.box((-4.2, D0 + 1.1, 2.45), (1.9, 1.9, 0.12), mat("br_top", "#8a5a36", 0.6))
    Bs.box((-4.2, D0 + 0.6, 2.75), (0.5, 0.5, 0.5), mat("br_lampbase", "#3a3f4a", 0.5))
    Bs.box((-4.2, D0 + 0.6, 3.55), (1.0, 1.0, 0.9), emit_mat("br_lampshade", "#ffcf8a", 1.6 * k if night else 0.4))
    Bs.build()

    # desk + chair against the back wall right of the window, corkboard above it
    Dk = Batch("br_desk")
    Dk.box((7.6, D0 + 1.4, 2.9), (5.6, 2.6, 0.25), wood)
    for lx in (5.0, 10.2):
        Dk.box((lx, D0 + 1.4, 1.4), (0.3, 2.4, 2.8), wood)
    Dk.box((7.6, D0 + 4.0, 1.7), (2.0, 2.0, 0.25), mat("br_chair", "#3a7dd8", 0.6))     # chair
    Dk.box((7.6, D0 + 4.9, 2.9), (2.0, 0.25, 2.6), mat("br_chair", "#3a7dd8", 0.6))
    for lx in (6.8, 8.4):
        for ly in (D0 + 3.2, D0 + 4.8):
            Dk.box((lx, ly, 0.8), (0.2, 0.2, 1.6), mat("br_metal", "#9aa1aa", 0.35, spec=0.7))
    Dk.box((6.0, D0 + 1.3, 3.25), (1.6, 1.1, 0.45), mat("br_book", "#c0392b", 0.8))     # books + a pencil cup
    Dk.box((9.4, D0 + 1.0, 3.45), (0.5, 0.5, 0.9), mat("br_cup", "#f2c230", 0.6))
    Dk.box((9.4, D0 + 1.2, 4.3), (0.9, 0.9, 0.5), emit_mat("br_desklamp", "#ffd79a", 1.4 * k if night else 0.3))
    if deco.get("corkboard"):
        Dk.box((7.6, D0 + 0.08, 6.3), (4.6, 0.15, 3.0), mat("br_cork_frame", "#5b3a22", 0.6))
        Dk.box((7.6, D0 + 0.16, 6.3), (4.2, 0.08, 2.6), mat("br_cork", "#c49a63", 0.95))
        for (px, pz, w, h, c) in ((6.0, 6.9, 1.0, 1.1, "#f2f2ec"), (9.2, 6.0, 1.2, 0.9, "#6fb3e8"),
                                  (6.4, 5.6, 0.9, 0.7, "#f4a6b8")):                      # drawings, a photo
            Dk.box((px, D0 + 0.22, pz), (w, 0.04, h), mat("br_note_" + c[1:], c, 0.8))
    Dk.build()

    # shelves with toys on the right wall, posters on the left wall, a rug, a toy box, a ball
    Sh = Batch("br_shelves")
    for z in (4.2, 6.0):
        Sh.box((W - 0.6, 2.0, z), (1.0, 5.0, 0.2), wood)
    toys = (("#e0663f", 0.9), ("#3fa7e0", 1.2), ("#4fbf6a", 0.8), ("#f2c230", 1.0), ("#9b59b6", 0.7))
    for j, (c, h) in enumerate(toys):
        Sh.box((W - 0.6, 0.0 + j * 1.0, 4.3 + h / 2), (0.7, 0.7, h), mat("br_toy_" + c[1:], c, 0.6))
        Sh.box((W - 0.6, 0.4 + j * 0.9, 6.1 + 0.35), (0.6, 0.6, 0.7), mat("br_toy_" + c[1:], c, 0.6))
    for j, c in enumerate(deco["posters"]):
        Sh.box((-W + 0.08, -0.5 + j * 3.4, 6.2 - (j % 2) * 0.6), (0.1, 2.4, 3.0), mat("br_poster_" + c[1:], c, 0.8))
        Sh.box((-W + 0.12, -0.5 + j * 3.4, 6.2 - (j % 2) * 0.6), (0.06, 1.4, 1.4), mat("br_poster_w", "#f6f1e8", 0.8))
    rug = mat("br_rug_" + deco["rug"][1:], deco["rug"], 0.95)
    rug2 = mat("br_rug2_" + deco["rug2"][1:], deco["rug2"], 0.95)
    Sh.box((1.0, 3.0, 0.02), (8.0, 6.0, 0.04), rug)
    Sh.box((1.0, 3.0, 0.03), (5.6, 3.6, 0.04), rug2)
    Sh.box((-9.4, D0 + 10.6, 1.0), (2.6, 2.0, 2.0), mat("br_toybox", "#e0663f", 0.7))
    Sh.box((-9.4, D0 + 10.6, 2.05), (2.8, 2.2, 0.15), mat("br_toylid", "#c9512f", 0.7))
    Sh.build()
    ball = S.box("br_ball", (4.4, 6.5, 0.7), (1.4, 1.4, 1.4), mat("br_ball", "#e8742a", 0.6), bevel=0.6)
    S.occluder([ball])

    # door on the right wall (front part of the room)
    Do = Batch("br_door")
    Do.box((W - 0.15, 7.5, 3.9), (0.3, 4.6, 7.8), trim)
    Do.box((W - 0.22, 7.5, 3.7), (0.25, 3.8, 7.4), mat("br_door", "#f1ede4", 0.6))
    Do.box((W - 0.45, 6.0, 3.6), (0.25, 0.3, 0.3), mat("br_knob", "#d9b65a", 0.3, spec=0.8))
    _cut(Do.build(), (W, 0.0, 0.0), (-1.0, 0.0, 0.0))

    # lights: window light (moon blue / daylight), bedside lamp at night, ceiling light by day
    _light("br_window", "AREA", (0.0, D0 - 1.5, WIN_Z + 0.8), (520.0 if night else 1600.0) * max(0.5, k),
           (0.55, 0.66, 1.0) if night else (1.0, 0.97, 0.9), size=WIN_W, rot=(1.3, 0.0, 0.0))   # in, a bit down
    if night:
        _light("br_bedlamp", "POINT", (-4.2, D0 + 1.2, 3.9), 240.0 * k, (1.0, 0.72, 0.42), size=0.6)
        _light("br_fill", "POINT", (2.0, 8.0, H - 1.0), 160.0 * k, (0.75, 0.8, 1.0), size=3.0)   # soft night fill
        _light("br_underbed", "POINT", (bxc + 1.6, byc - 1.2, 0.9), 22.0, (0.6, 0.7, 1.0), size=0.8)  # under the bed
        _light("br_desklamp", "POINT", (9.4, D0 + 1.2, 4.6), 160.0 * k, (1.0, 0.78, 0.5), size=0.5)      # desk lamp
    else:
        _light("br_ceiling_l", "POINT", (0.0, 2.0, H - 0.8), 900.0, (1.0, 0.96, 0.9), size=1.5)
    return dict(bed=(bxc, byc), pillow=(bxc, by0 + 1.45, 3.8), window=(0.0, D0 + 1.6), desk=(7.6, D0 + 3.0),
                door=(W - 1.5, 7.5), under_bed=(bxc, byc, 0.0))
