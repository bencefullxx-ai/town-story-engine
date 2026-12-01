"""fry_shop: SUPER FRIES, the french fry restaurant where Max works (Episode 004; metadata in fry_shop.json).

The camera comes from the open +y side. Back wall: the SUPER FRIES sign, the menu board, the TV with the news on the
right. The counter's front is at y = -4.3 (Max and a co-worker stand behind it at y = -6.2) with two fryers and a
cash register; customers sit at three red tables in front. The shop window on the right wall (a bright street
outside), the door on the left wall. Bright, warm, busy.
Looks: room (day).
"""
import math

import bpy

import proplib
import sets as S
from sets import Batch, mat, emit_mat

W, D0, D1, H = 15.0, -11.0, 13.0, 11.0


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


def build(rng, lk):
    wall = mat("fs_wall", "#fff4d6", 0.9)
    stripe = mat("fs_stripe", "#e63946", 0.7)
    trim = mat("fs_trim", "#ffffff", 0.7)
    steel = mat("fs_steel", "#c0c6cf", 0.3, spec=0.7)

    F = Batch("fs_floor")                                                      # checker floor
    t1, t2 = mat("fs_tile1", "#ffffff", 0.5), mat("fs_tile2", "#e63946", 0.5)
    for i, x in enumerate(range(-16, 16, 4)):
        for j, y in enumerate(range(-12, 28, 4)):
            F.box((x + 2, y + 2, -0.05), (4.0, 4.0, 0.1), t1 if (i + j) % 2 else t2)
    F.build()

    B = Batch("fs_back")
    B.box((0, D0 - 0.5, H / 2), (2 * W + 2, 1.0, H), wall)
    B.box((0, D0 + 0.05, 1.2), (2 * W, 0.12, 2.4), stripe)
    B.box((0, D0 + 0.1, 2.45), (2 * W, 0.2, 0.2), trim)
    for x in range(-14, 15, 2):                                                # red / white wall stripes up top
        B.box((x, D0 + 0.05, H - 1.0), (1.0, 0.1, 2.0), stripe if (x // 2) % 2 else trim)
    objs = B.build()
    S.cutaway(objs if isinstance(objs, list) else [objs], (0.0, D0, 0.0), (0.0, 1.0, 0.0))
    sign = proplib.build("sign_board", opts=dict(image="fry_sign", w=9.0, h=2.3, top=H - 2.2, post="#fff4d6"))
    sign.location = (-3.0, D0 + 0.35, 0.0)
    menu = proplib.build("poster", opts=dict(image="fry_menu", w=5.6, h=3.5))
    menu.location = (-3.0, D0 + 0.2, 4.6)
    tv = proplib.build("tv_wall", opts=dict(image="tv_news", w=5.6, h=3.15))
    tv.location = (8.0, D0 + 0.3, 5.0)

    for side in (-1, 1):                                                       # side walls (cutaways)
        Sw = Batch("fs_side_%d" % side)
        if side > 0:                                                           # the shop window (an opening)
            y0, y1, z0, z1 = -6.0, 6.0, 2.0, 8.5
            for (cy, cz, sy, sz) in (((D0 - 1 + y0) / 2, H / 2, y0 - D0 + 1, H), ((D1 + 1 + y1) / 2, H / 2, D1 + 1 - y1, H),
                                     (0.0, z0 / 2, y1 - y0, z0), (0.0, (z1 + H) / 2, y1 - y0, H - z1)):
                Sw.box((W + 0.5, cy, cz), (1.0, sy, sz), wall)
            Sw.box((W + 0.1, 0.0, z0 - 0.1), (0.6, y1 - y0 + 0.6, 0.3), trim)
            Sw.box((W + 9.0, 0.0, 5.0), (0.2, 40.0, 16.0), emit_mat("fs_street", "#bfe3ff", 1.3))
            for k_, yy in enumerate((-3.5, 0.0, 3.5)):                         # a house row outside (simple)
                Sw.box((W + 7.0, yy * 3, 3.0), (0.4, 6.0, 6.0), mat("fs_out%d" % k_, ["#93c5fd", "#fca5a5", "#86efac"][k_], 0.8))
        else:
            Sw.box((-W - 0.5, (D0 + D1) / 2, H / 2), (1.0, D1 - D0 + 2, H), wall)
            Sw.box((-W + 0.15, 7.0, 3.8), (0.3, 4.2, 7.6), trim)               # the door
            Sw.box((-W + 0.25, 7.0, 3.6), (0.25, 3.6, 7.2), mat("fs_door", "#f59e0b", 0.5))
            Sw.box((-W + 0.4, 5.6, 3.6), (0.25, 0.3, 0.3), mat("fs_knob", "#facc15", 0.3, spec=0.8))
        Sw.box((side * (W - 0.05), (D0 + D1) / 2, 1.2), (0.12, D1 - D0, 2.4), stripe)
        objs = Sw.build()
        S.cutaway(objs if isinstance(objs, list) else [objs], (side * W, 0.0, 0.0), (-side, 0.0, 0.0))
    Ce = Batch("fs_ceiling")
    Ce.box((0, (D0 + D1) / 2, H + 0.25), (2 * W + 2, D1 - D0 + 2, 0.5), mat("fs_ceil", "#fffdf5", 0.9))
    for x in (-8.0, 0.0, 8.0):
        for y in (-5.0, 5.0):
            Ce.box((x, y, H - 0.1), (3.6, 1.2, 0.2), emit_mat("fs_panel", "#fffaf0", 2.4))
    objs = Ce.build()
    S.cutaway(objs if isinstance(objs, list) else [objs], (0.0, 0.0, H), (0.0, 0.0, -1.0))

    Ct = Batch("fs_counter")                                                   # the long counter
    cy = -4.3
    Ct.box((0.0, cy - 0.9, 2.75), (20.0, 2.2, 0.3), steel)
    Ct.box((0.0, cy + 0.15, 1.35), (20.0, 0.25, 2.7), mat("fs_front", "#e63946", 0.6))
    Ct.box((0.0, cy + 0.3, 1.9), (20.0, 0.1, 0.35), mat("fs_front_stripe", "#ffd23f", 0.6))
    for i in range(6):                                                         # trays of fries on the counter
        Ct.box((-7.0 + i * 2.8, cy - 0.6, 2.98), (1.6, 1.0, 0.15), mat("fs_tray", "#e63946", 0.6))
    Ct.build()
    for x in (-6.0, 1.5):
        fr = proplib.build("fryer")
        fr.location = (x, D0 + 1.6, 0.0)
    reg = proplib.build("cash_register", opts=dict(screen="$2"))
    reg.location = (6.5, cy - 0.8, 2.9)
    for i in range(6):
        fb = proplib.build("fries_box")
        fb.location = (-7.0 + i * 2.8, cy - 0.6, 3.05)

    Tb = Batch("fs_tables")                                                    # customer tables and stools
    red = mat("fs_table", "#e63946", 0.5)
    for (x, y) in ((-9.0, 4.0), (0.0, 6.0), (9.0, 4.0)):
        Tb.box((x, y, 2.4), (3.6, 2.6, 0.2), red)
        Tb.box((x, y, 1.2), (0.4, 0.4, 2.4), steel)
        for sx in (-2.4, 2.4):
            Tb.box((x + sx, y, 1.4), (1.2, 1.2, 0.25), mat("fs_stool", "#ffd23f", 0.6))
            Tb.box((x + sx, y, 0.7), (0.3, 0.3, 1.4), steel)
    Tb.build()
    for (x, y) in ((-9.0, 4.0), (9.0, 4.0)):
        fb = proplib.build("fries_box")
        fb.location = (x + 0.6, y, 2.5)

    for x in (-8.0, 0.0, 8.0):
        for y in (-5.0, 5.0):
            _light("fs_panel_l", "AREA", (x, y, H - 0.3), 700.0, (1.0, 0.97, 0.94), size=3.0)
    _light("fs_window", "AREA", (W + 3.0, 0.0, 6.0), 4000.0, (1.0, 0.97, 0.9), size=8.0,
           rot=(0.0, math.radians(-90), 0.0))
