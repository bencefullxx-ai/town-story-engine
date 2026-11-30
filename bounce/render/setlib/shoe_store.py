"""shoe_store: the hero's parents' shoe shop (Episode 002; saved set, metadata in shoe_store.json).

The camera comes from the open +y side. Back wall: SHOE STORE sign, three shelf units packed with sneakers, a
99% OFF poster. The counter (cash register with $0 on its screen) stands at the back left, its front at y = -4.3:
the parents stand behind it at y = -6.2. A fitting bench and a stack of shoe boxes at the front right, the shop
window on the right wall (bright street outside), the door + bell on the left wall. Bright, colourful, no customers.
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
    wall = mat("ss_wall", "#fde7f3", 0.9)
    stripe = mat("ss_stripe", "#a78bfa", 0.8)
    trim = mat("ss_trim", "#ffffff", 0.7)
    wood = mat("ss_wood", "#b7794a", 0.55)
    wood2 = mat("ss_wood2", "#8b5e3c", 0.55)

    F = Batch("ss_floor")                                                      # checker floor
    t1, t2 = mat("ss_tile1", "#fef3c7", 0.55), mat("ss_tile2", "#c4b5fd", 0.55)
    for i, x in enumerate(range(-16, 16, 4)):
        for j, y in enumerate(range(-12, 28, 4)):
            F.box((x + 2, y + 2, -0.05), (4.0, 4.0, 0.1), t1 if (i + j) % 2 else t2)
    F.build()

    B = Batch("ss_back")
    B.box((0, D0 - 0.5, H / 2), (2 * W + 2, 1.0, H), wall)
    B.box((0, D0 + 0.05, 1.2), (2 * W, 0.12, 2.4), stripe)
    B.box((0, D0 + 0.1, 2.45), (2 * W, 0.2, 0.2), trim)
    objs = B.build()
    S.cutaway(objs if isinstance(objs, list) else [objs], (0.0, D0, 0.0), (0.0, 1.0, 0.0))
    sign = proplib.build("sign_board", opts=dict(image="shoe_sign", w=9.0, h=2.3, top=H - 0.6, post="#fde7f3"))
    sign.location = (0.0, D0 + 0.35, 0.0)
    for x in (-9.0, 0.5, 10.0):                                                # sneaker walls
        sh = proplib.build("shoe_shelf", opts=dict(rows=4, w=7.4 if x else 7.0))
        sh.location = (x, D0 + 1.0, 0.0)
    po = proplib.build("poster", opts=dict(image="shoe_sale", w=2.4, h=2.9))
    po.location = (5.2, D0 + 0.2, 4.8)

    for side in (-1, 1):                                                       # side walls (cutaways)
        Sw = Batch("ss_side_%d" % side)
        if side > 0:                                                           # the shop window (an opening)
            y0, y1, z0, z1 = -6.0, 6.0, 2.0, 8.5
            for (cy, cz, sy, sz) in (((D0 - 1 + y0) / 2, H / 2, y0 - D0 + 1, H), ((D1 + 1 + y1) / 2, H / 2, D1 + 1 - y1, H),
                                     (0.0, z0 / 2, y1 - y0, z0), (0.0, (z1 + H) / 2, y1 - y0, H - z1)):
                Sw.box((W + 0.5, cy, cz), (1.0, sy, sz), wall)
            Sw.box((W + 0.1, 0.0, z0 - 0.1), (0.6, y1 - y0 + 0.6, 0.3), trim)
            Sw.box((W + 9.0, 0.0, 5.0), (0.2, 40.0, 16.0), emit_mat("ss_street", "#bfe3ff", 1.3))
            for k_, yy in enumerate((-3.5, 0.0, 3.5)):                         # a house row outside (simple)
                Sw.box((W + 7.0, yy * 3, 3.0), (0.4, 6.0, 6.0), mat("ss_out%d" % k_, ["#93c5fd", "#fca5a5", "#86efac"][k_], 0.8))
        else:
            Sw.box((-W - 0.5, (D0 + D1) / 2, H / 2), (1.0, D1 - D0 + 2, H), wall)
            Sw.box((-W + 0.15, 7.0, 3.8), (0.3, 4.2, 7.6), trim)               # the door
            Sw.box((-W + 0.25, 7.0, 3.6), (0.25, 3.6, 7.2), mat("ss_door", "#38bdf8", 0.5))
            Sw.box((-W + 0.4, 5.6, 3.6), (0.25, 0.3, 0.3), mat("ss_knob", "#facc15", 0.3, spec=0.8))
        Sw.box((side * (W - 0.05), (D0 + D1) / 2, 1.2), (0.12, D1 - D0, 2.4), stripe)
        objs = Sw.build()
        S.cutaway(objs if isinstance(objs, list) else [objs], (side * W, 0.0, 0.0), (-side, 0.0, 0.0))
    Ce = Batch("ss_ceiling")
    Ce.box((0, (D0 + D1) / 2, H + 0.25), (2 * W + 2, D1 - D0 + 2, 0.5), mat("ss_ceil", "#fff7fb", 0.9))
    for x in (-8.0, 0.0, 8.0):
        for y in (-5.0, 5.0):
            Ce.box((x, y, H - 0.1), (3.6, 1.2, 0.2), emit_mat("ss_panel", "#fffaf0", 2.4))
    objs = Ce.build()
    S.cutaway(objs if isinstance(objs, list) else [objs], (0.0, 0.0, H), (0.0, 0.0, -1.0))

    Ct = Batch("ss_counter")                                                   # the counter (back left)
    cx, cy = -4.0, -4.3
    Ct.box((cx, cy - 0.9, 2.75), (7.4, 2.2, 0.3), wood)
    Ct.box((cx, cy + 0.15, 1.35), (7.4, 0.25, 2.7), mat("ss_front", "#f472b6", 0.6))
    for sx in (-1, 1):
        Ct.box((cx + sx * 3.5, cy - 0.9, 1.35), (0.3, 2.0, 2.7), wood2)
    Ct.box((cx + 2.6, cy - 0.9, 3.2), (1.4, 1.0, 0.6), mat("ss_box1", "#fb923c", 0.7))    # shoe boxes on it
    Ct.box((cx + 2.6, cy - 0.9, 3.75), (1.3, 0.9, 0.5), mat("ss_box2", "#38bdf8", 0.7))
    Ct.build()
    reg = proplib.build("cash_register", opts=dict(screen="$0"))
    reg.location = (cx - 1.4, cy - 0.8, 2.9)

    Fb = Batch("ss_front")                                                     # fitting bench + box stacks
    Fb.box((8.5, 4.0, 1.4), (6.0, 1.8, 0.4), mat("ss_bench", "#7c3aed", 0.6))
    for sx in (-1, 1):
        Fb.box((8.5 + sx * 2.6, 4.0, 0.6), (0.4, 1.4, 1.2), wood2)
    cols = ["#fb923c", "#38bdf8", "#f472b6", "#a3e635", "#facc15"]
    for i in range(5):
        Fb.box((12.4, 8.0, 0.55 + i * 1.05), (1.9 - 0.05 * i, 1.4, 1.0), mat("ss_sb%d" % i, cols[i], 0.7))
    Fb.box((-12.5, 2.0, 0.4), (2.0, 2.0, 0.8), mat("ss_mat", "#fbbf24", 0.8))          # a foot measuring stool
    Fb.build()
    for (x, y, c) in ((6.6, 4.2, "#ef4444"), (7.4, 4.2, "#ef4444"), (10.0, 4.3, "#22c55e")):
        sn = proplib.build("sneaker", opts=dict(color=c))
        sn.location = (x, y, 1.6)

    for x in (-8.0, 0.0, 8.0):
        for y in (-5.0, 5.0):
            _light("ss_panel_l", "AREA", (x, y, H - 0.3), 700.0, (1.0, 0.97, 0.94), size=3.0)
    _light("ss_window", "AREA", (W + 3.0, 0.0, 6.0), 4000.0, (1.0, 0.97, 0.9), size=8.0,
           rot=(0.0, math.radians(-90), 0.0))
