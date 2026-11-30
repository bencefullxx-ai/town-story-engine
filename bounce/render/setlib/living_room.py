"""living_room: a cosy family living room (saved set; metadata in living_room.json).

The camera comes from the open +y side. A sofa against the back wall faces the camera (seats "sofa1".."sofa3" in
core/propinfo.py SEATS), a coffee table and a rug in front of it, a TV on the left wall, a bookshelf and the door on
the right, a window with curtains on the back wall (sky blue by day, deep blue at night), framed pictures, a plant,
a side table with a lamp and a floor lamp (warm practical lights, scaled by the look's "lights": dim in
room_night, bright in room_warm). Side walls are cutaways, so side angles work.
"""
import bpy

import sets as S
from sets import Batch, mat, emit_mat, plane

W, D0, D1, H = 16.0, -14.0, 9.0, 24.0         # half width, back wall y, open front y, wall height (tall: no sky)


def build(rng, lk):
    night = bool(lk.get("night"))
    k = float(lk.get("lights", 1.0))
    floor = mat("lr_floor", "#9a6b45", 0.55)
    wall = mat("lr_wall", "#e9dcc8", 0.9)
    wall_side = mat("lr_wall_side", "#e2d3bd", 0.9)
    trim = mat("lr_trim", "#f6f1e8", 0.7)
    sofa = mat("lr_sofa", "#3d5a80", 0.85)
    cushion = mat("lr_cushion", "#e0b04f", 0.85)
    wood = mat("lr_wood", "#6b4428", 0.6)
    rug = mat("lr_rug", "#b5654a", 0.95)
    rug2 = mat("lr_rug2", "#e7c79b", 0.95)
    dark = mat("lr_dark", "#1d2128", 0.4, spec=0.6)
    metal = mat("lr_metal", "#9aa1aa", 0.35, spec=0.7)
    green = mat("lr_plant", "#3f8f4f", 0.8)
    pot = mat("lr_pot", "#c76b4a", 0.7)
    curtain = mat("lr_curtain", "#9c3d54", 0.9)
    books = [mat("lr_book%d" % i, c, 0.8) for i, c in enumerate(("#c0392b", "#2e86de", "#27ae60", "#f39c12",
                                                                    "#8e44ad", "#16a085"))]
    sky = emit_mat("lr_window_sky", "#1b2a55" if night else "#bfe3ff", 0.7 if night else 1.6)
    screen = emit_mat("lr_tv", "#202c44" if night else "#101418", 0.6)
    shade = emit_mat("lr_shade", "#ffd79a", 2.6 * k)

    plane("lr_floor", -W, D0, W, D1 + 30, 0.0, floor)
    # walls: back (window + pictures), left and right (cutaways)
    B = Batch("lr_back")
    B.box((0, D0 - 0.5, H / 2), (2 * W + 2, 1.0, H), wall)
    B.box((0, D0 + 0.02, 0.35), (2 * W, 0.12, 0.7), trim)                              # skirting
    B.box((-6.0, D0 + 0.03, 6.6), (6.4, 0.1, 5.4), trim)                               # window frame
    B.box((-6.0, D0 + 0.06, 6.6), (5.8, 0.06, 4.8), sky)
    B.box((-6.0, D0 + 0.1, 6.6), (0.18, 0.1, 4.8), trim)                               # mullions
    B.box((-6.0, D0 + 0.1, 6.6), (5.8, 0.1, 0.18), trim)
    for x in (-9.9, -2.1):                                                             # curtains
        B.box((x, D0 + 0.35, 6.2), (1.5, 0.35, 7.6), curtain)
    B.box((-6.0, D0 + 0.4, 10.2), (9.6, 0.2, 0.2), metal)                              # rail
    for (x, z, w, h, c) in ((2.5, 8.2, 2.6, 2.0, "#e0b04f"), (5.9, 8.6, 2.0, 2.8, "#5aa0d8"),
                            (8.9, 8.0, 2.2, 1.7, "#e07a5f")):                          # framed pictures
        B.box((x, D0 + 0.05, z), (w + 0.3, 0.1, h + 0.3), wood)
        B.box((x, D0 + 0.1, z), (w, 0.06, h), mat("lr_pic_%s" % c[1:], c, 0.8))
    objs = B.build()
    S.cutaway(objs if isinstance(objs, list) else [objs], (0.0, D0, 0.0), (0.0, 1.0, 0.0))   # a camera behind it
    for side, m in ((-1, wall_side), (1, wall_side)):
        Wb = Batch("lr_wall_%d" % side)
        Wb.box((side * (W + 0.5), (D0 + D1) / 2, H / 2), (1.0, D1 - D0 + 2, H), m)
        Wb.box((side * (W - 0.06), (D0 + D1) / 2, 0.35), (0.12, D1 - D0, 0.7), trim)
        objs = Wb.build()
        S.cutaway(objs if isinstance(objs, list) else [objs], (side * W, 0.0, 0.0), (-side, 0.0, 0.0))

    F = Batch("lr_furniture")
    # sofa (seat top 1.6) + cushions
    F.box((0, -9.6, 0.8), (9.6, 3.6, 1.6), sofa)
    F.box((0, -11.1, 2.4), (9.6, 1.0, 3.2), sofa)
    for x in (-5.1, 5.1):
        F.box((x, -9.6, 1.4), (1.0, 3.6, 2.8), sofa)
    for x, c in ((-3.0, cushion), (3.0, mat("lr_cushion2", "#d96c4a", 0.85))):
        F.box((x, -10.4, 2.5), (1.6, 0.6, 1.5), c)
    # rug + coffee table with a mug and books
    F.box((0, -5.2, 0.02), (14.0, 8.4, 0.04), rug)
    F.box((0, -5.2, 0.03), (11.0, 6.0, 0.04), rug2)
    F.box((0, -5.4, 1.1), (5.2, 2.6, 0.25), wood)
    for x in (-2.3, 2.3):
        for y in (-6.4, -4.4):
            F.box((x, y, 0.5), (0.25, 0.25, 1.0), wood)
    F.box((-1.2, -5.5, 1.4), (0.6, 0.6, 0.5), mat("lr_mug", "#f2f2f2", 0.5))
    F.box((1.2, -5.2, 1.32), (1.6, 1.1, 0.2), books[1])
    # TV on the left wall
    F.box((-W + 0.9, -5.0, 1.0), (1.6, 6.0, 2.0), wood)
    F.box((-W + 0.6, -5.0, 4.6), (0.3, 6.4, 3.6), dark)
    F.box((-W + 0.78, -5.0, 4.6), (0.05, 6.0, 3.2), screen)
    # bookshelf on the right wall + the door
    F.box((W - 0.8, -9.0, 4.0), (1.4, 5.0, 8.0), wood)
    for z in (1.2, 3.2, 5.2, 7.0):
        F.box((W - 0.85, -9.0, z), (1.3, 4.7, 0.18), mat("lr_shelf", "#8a5a36", 0.6))
        x0 = -11.1
        for j in range(7):
            F.box((W - 1.0, x0 + j * 0.62, z + 0.75), (0.9, 0.42, 1.3 - 0.15 * (j % 3)), books[(j + int(z)) % 6])
    F.box((W - 0.15, 1.5, 4.0), (0.3, 4.4, 8.0), trim)                                  # door frame + door
    F.box((W - 0.2, 1.5, 3.8), (0.25, 3.6, 7.4), mat("lr_door", "#8c5b3b", 0.6))
    F.box((W - 0.4, 0.2, 3.8), (0.25, 0.25, 0.25), metal)
    # plant in the back-left corner
    F.box((-W + 2.2, D0 + 2.2, 0.9), (1.8, 1.8, 1.8), pot)
    for (dx, dy, dz, s) in ((0, 0, 2.8, 1.6), (0.6, 0.3, 3.8, 1.2), (-0.5, -0.4, 3.6, 1.1), (0.1, 0.5, 4.6, 0.9)):
        F.box((-W + 2.2 + dx, D0 + 2.2 + dy, dz), (s, s, s), green)
    # side table + lamp (left of the sofa), floor lamp (right)
    F.box((-6.9, -10.0, 0.9), (1.8, 1.8, 1.8), wood)
    F.box((-6.9, -10.0, 2.3), (0.3, 0.3, 1.0), metal)
    F.box((-6.9, -10.0, 3.2), (1.3, 1.3, 1.0), shade)
    F.box((7.0, -10.4, 3.2), (0.25, 0.25, 6.4), metal)
    F.box((7.0, -10.4, 6.6), (1.6, 1.6, 1.3), shade)
    F.box((7.0, -10.4, 0.1), (1.3, 1.3, 0.2), metal)
    F.build()

    for (loc, energy) in (((-6.9, -9.2, 3.6), 260.0), ((7.0, -9.6, 6.0), 420.0)):     # warm practicals
        lt = bpy.data.lights.new("lr_lamp", "POINT")
        lt.energy = energy * k
        lt.color = (1.0, 0.8, 0.55)
        lt.shadow_soft_size = 0.8
        ob = bpy.data.objects.new("lr_lamp", lt)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = loc
    win = bpy.data.lights.new("lr_window", "AREA")                                    # light through the window
    win.energy = (450.0 if night else 1400.0) * max(0.5, k)
    win.color = (0.55, 0.65, 1.0) if night else (1.0, 0.97, 0.9)
    win.size = 6.0
    ob = bpy.data.objects.new("lr_window", win)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (-6.0, D0 + 1.0, 6.6)
    ob.rotation_euler = (-1.5708, 0.0, 0.0)
