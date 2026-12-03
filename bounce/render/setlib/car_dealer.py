"""car_dealer: inside LUXURY MOTORS, the richest car dealership in town (Episode 007); metadata in car_dealer.json.

The camera comes from the open +y side. A polished white floor with dark tiles, a charcoal back wall (y -18) with
the gold LUXURY MOTORS sign, tall windows on the left wall full of sky and palm trees, the sales desk with a computer
on the right (x 14..20, y -2), plants, gold stripes. Display cars stand on low platforms: a red one left (-15, -9),
a black one right (15, -10). The middle (0, -6) is kept free for the plan's own hero car on its turntable (props
"turntable" + "sports_car"). Bright white showroom lights (scaled by the look's "lights").
"""
import math

import bpy

import oxy_kit as K
import sets as S
from sets import Batch, mat, emit_mat, plane

W, D0, D1, H = 24.0, -18.0, 14.0, 26.0


def build(rng, lk):
    k = float(lk.get("lights", 1.0))
    floor = mat("cd_floor", "#f6f5f1", 0.12, spec=0.95)
    tile = mat("cd_tile", "#2a2a31", 0.15, spec=0.9)
    wall = mat("cd_wall", "#2b2b33", 0.7)
    wall2 = mat("cd_wall2", "#ece9e2", 0.8)
    gold = mat("cd_gold", "#e0b021", 0.25, spec=0.85)
    dark = mat("cd_dark", "#141418", 0.4, spec=0.6)
    plane("cd_floor", -W - 20, D0 - 5, W + 20, D1 + 40, 0.0, floor)
    F = Batch("cd_floor_tiles")
    for x in range(-22, 23, 8):                                                      # a dark tile grid
        F.box((x, (D0 + D1) / 2, 0.01), (0.25, D1 - D0, 0.02), tile)
    for y in range(int(D0), int(D1) + 1, 8):
        F.box((0, y, 0.01), (2 * W, 0.25, 0.02), tile)
    for (x, y) in ((-15.0, -9.0), (15.0, -10.0)):                                    # display platforms
        F.box((x, y, 0.2), (8.0, 14.0, 0.4), mat("cd_plat", "#dedbd3", 0.3, spec=0.8))
        F.box((x, y, 0.42), (8.2, 14.2, 0.06), gold)
    F.build()
    B = Batch("cd_back")
    B.box((0, D0 - 0.5, H / 2), (2 * W + 2, 1.0, H), wall)
    B.box((0, D0 + 0.05, 2.2), (2 * W, 0.12, 0.25), gold)                            # gold stripes
    B.box((0, D0 + 0.05, 20.5), (2 * W, 0.12, 0.25), gold)
    objs = B.build()
    S.cutaway(objs if isinstance(objs, list) else [objs], (0.0, D0, 0.0), (0.0, 1.0, 0.0))
    K.picture("cd_motors", "p7_motors", 24.0, 5.6, (0.0, D0 + 0.15, 14.0), 0.0, emit=0.7)
    sky = emit_mat("cd_sky", "#bfe3ff", 1.6)
    for side in (-1, 1):
        Wb = Batch("cd_wall_%d" % side)
        Wb.box((side * (W + 0.5), (D0 + D1) / 2, H / 2), (1.0, D1 - D0 + 2, H), wall2 if side > 0 else wall)
        if side < 0:                                                                 # tall windows: sky + palms
            for y in (-12.0, -2.0, 8.0):
                Wb.box((-W + 0.05, y, 9.0), (0.1, 8.0, 13.0), sky)
                Wb.box((-W + 0.12, y, 9.0), (0.12, 0.4, 13.0), dark)
                Wb.box((-W + 0.12, y, 9.0), (0.12, 8.0, 0.4), dark)
                for dz in (4.0, 8.0):                                                # palm silhouettes
                    Wb.box((-W + 0.1, y + 1.5, dz + 2.0), (0.08, 0.7, 4.0), mat("cd_palm", "#3a7d44", 0.9))
                Wb.box((-W + 0.1, y + 1.5, 13.2), (0.08, 4.6, 0.9), mat("cd_palm", "#3a7d44", 0.9))
        objs = Wb.build()
        S.cutaway(objs if isinstance(objs, list) else [objs], (side * W, 0.0, 0.0), (-side, 0.0, 0.0))
    D = Batch("cd_furniture")
    D.box((17.0, -2.0, 1.6), (6.0, 3.0, 3.2), mat("cd_desk", "#f4f2ec", 0.3, spec=0.7))  # sales desk
    D.box((17.0, -2.0, 3.25), (6.4, 3.4, 0.15), gold)
    D.box((17.5, -2.6, 4.3), (2.4, 0.2, 1.6), dark)                                  # computer
    D.box((17.5, -2.48, 4.3), (2.1, 0.05, 1.3), emit_mat("cd_screen", "#7fd3ff", 1.2))
    for (x, y) in ((-21.0, -15.0), (21.0, -15.0), (21.0, 9.0)):                     # plants in gold pots
        D.box((x, y, 1.0), (2.0, 2.0, 2.0), gold)
        for (dx, dy, dz, s) in ((0, 0, 3.0, 1.8), (0.6, 0.3, 4.2, 1.3), (-0.5, -0.4, 4.0, 1.2)):
            D.box((x + dx, y + dy, dz), (s, s, s), mat("cd_leaf", "#3f8f4f", 0.8))
    for x in (-16.0, 0.0, 16.0):                                                    # ceiling light bars
        D.box((x, -4.0, H - 1.0), (8.0, 20.0, 0.3), emit_mat("cd_lightbar", "#fffaf0", 3.0 * k))
    D.build()
    import proplib as PL
    for (x, y, yaw, c) in ((-15.0, -9.0, 25.0, "#c1121f"), (15.0, -10.0, -25.0, "#111114")):
        r = PL.build("sports_car", opts={"color": c})
        r.location = (x, y, 0.45)
        r.rotation_euler = (0.0, 0.0, math.radians(yaw))
    for i, (loc, e) in enumerate((((0.0, -2.0, 18.0), 5200.0), ((-15.0, -6.0, 16.0), 2600.0),
                                   ((15.0, -6.0, 16.0), 2600.0), ((0.0, 8.0, 16.0), 2600.0))):
        lt = bpy.data.lights.new("cd_light_%d" % i, "POINT")
        lt.energy = e * k
        lt.color = (1.0, 0.97, 0.92)
        lt.shadow_soft_size = 3.0
        ob = bpy.data.objects.new("cd_light_%d" % i, lt)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = loc
    win = bpy.data.lights.new("cd_window", "AREA")
    win.energy = 3000.0
    win.size = 20.0
    win.color = (1.0, 0.97, 0.9)
    ob = bpy.data.objects.new("cd_window", win)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (-W + 1.5, -2.0, 10.0)
    ob.rotation_euler = (0.0, math.radians(90), 0.0)
