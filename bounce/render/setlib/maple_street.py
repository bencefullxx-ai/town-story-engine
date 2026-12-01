"""maple_street: Episode 001's neighbourhood (saved set; metadata in maple_street.json).

A suburban street along x: the road (y -9..9) with sidewalks and curbs, two rows of colourful Roblox-style houses
with porches, shutters, chimneys and garages (front walls at y = -36 facing the camera, and y = +36 behind it),
lawns, picket fences and hedges, mailboxes, trees, parked cars, a tree line behind the houses, cobra-head street
lamps on both sidewalks (switchable: plan beat "lights"), lit windows and porch lamps at night, a moon in night
looks. Jake's house is the far house at x = 0 (bedroom window upstairs, left), Oliver's house the far one at x = -36.
Actors stand on the road / sidewalk around the origin; the camera comes from +y.

Looks: day, dusk (sunset), street_night (deep blue moonlight), fog_dawn (grey morning fog).
SET_VARIANT=pine (setlib/pine_street.py): the "different neighbourhood" of the ending, other colours and layout.
"""
import math
import random

import sets as S
import sets_school as K
import street_kit as T
from sets import Batch, emit_mat, plane

FAR_Y, NEAR_Y = -36.0, 36.0
FAR_X = [-108.0, -72.0, -36.0, 0.0, 36.0, 72.0, 108.0]
NEAR_X = [-90.0, -54.0, -18.0, 18.0, 54.0, 90.0]


def build(rng, lk, palette=None, seed=11, skip=(), jake=(0, 0.0), oliver=(0, -36.0), vary=0):
    """skip: houses (row, x) left out (a bedroom set builds its own room there, see render/bedroom_kit.py).
    jake / oliver: which houses get Jake's blue and Oliver's yellow colours (None = none).
    vary: another mix of storeys / garages / doors (another neighbourhood)."""
    night = bool(lk.get("night"))
    R = random.Random(seed)
    plane("lawn", -900, -900, 900, 900, 0.0, S.grass_mat("st_lawn"))
    G = Batch("st_ground")
    asphalt = S.asphalt_mat("st_asphalt")
    side = S.concrete_mat("st_sidewalk", "#d3cfd6")
    curb = T.m("curb", "#bdb8c0", 0.85)
    yellow = T.m("road_yellow", "#f2c230", 0.6)
    white = T.m("road_white", "#f1f0ea", 0.6)
    G.box((0, 0, 0.03), (900, 18.0, 0.06), asphalt)
    for xx in range(-440, 441, 8):                                   # dashed centre line
        G.box((xx, 0, 0.07), (4.5, 0.35, 0.02), yellow)
    for yy in (-8.4, 8.4):
        G.box((0, yy, 0.07), (900, 0.3, 0.02), white)
    for sgn in (-1, 1):
        G.box((0, sgn * 9.2, 0.22), (900, 0.5, 0.44), curb)
        G.box((0, sgn * 12.0, 0.2), (900, 5.0, 0.4), side)
        for xx in range(-440, 441, 6):                               # sidewalk joints
            G.box((xx, sgn * 12.0, 0.41), (0.12, 5.0, 0.02), T.m("joint", "#b3afb7", 0.9))
    G.build()

    pal = palette or T.SIDING
    houses = {}
    D = Batch("st_dressing")
    walk = S.concrete_mat("st_walk", "#cfcad2")
    for row, (yy, xs, f) in enumerate(((FAR_Y, FAR_X, 1), (NEAR_Y, NEAR_X, -1))):
        for k, x in enumerate(xs):
            style = dict(siding=pal[(k * 3 + row * 5) % len(pal)], roof=T.ROOFS[(k + row) % len(T.ROOFS)],
                         door=T.DOORS[(k * 2 + row + vary) % len(T.DOORS)], storeys=2 if (k + row + vary) % 3 else 1,
                         garage=(1 if k % 2 else -1) if (k + row + vary) % 2 == 0 else 0,
                         shutter=T.shade(pal[(k * 3 + row * 5 + 2) % len(pal)], 0.6))
            if (row, x) == jake:                                     # Jake's house: blue, two storeys, garage right
                style.update(siding="#8fc4ec", roof="#3e4f6b", door="#b3322f", storeys=2, garage=1, shutter="#2c4a73")
            if (row, x) == oliver:                                   # Oliver's house: yellow, two storeys
                style.update(siding="#f7d774", roof="#6b3f35", door="#2f5fb3", storeys=2, garage=0, shutter="#6b4f2a")
            if (row, x) in skip:                                     # no house, but keep its yard
                a = dict(skipped=True, style=style)
            else:
                B = Batch("house_%d_%d" % (row, k))
                a = T.house(B, x, yy, f, style, R, night, lit_share=0.6 if night else 0.0)
                B.build()
            houses[(row, x)] = a
            # front walk (sidewalk -> porch steps), driveway (sidewalk -> garage), mailbox, fence or hedge
            y_side, y_porch = -f * 14.5, yy + f * 7.0
            D.box((x + style.get("door_dx", 0.0), (y_side + y_porch) / 2, 0.08), (3.4, abs(y_porch - y_side), 0.16),
                  walk)
            if "garage" in a:
                D.box((a["garage"][0], (y_side + yy) / 2, 0.08), (11.0, abs(yy - y_side), 0.16), walk)
            K.place("mailbox", (x + 7.0, -f * 15.6, 0.0), yaw=0 if f > 0 else 180)
            if k % 3 == 1:
                for fx in (-15.0, 4.0):
                    K.place("fence", (x + fx, -f * 15.9, 0.0), yaw=0 if f > 0 else 180)
            elif k % 3 == 2:
                K.place("hedge", (x - 10.0, -f * 16.6, 0.0), yaw=0 if f > 0 else 180)
            for bx in (-8.0, 7.5):                                   # bushes and a flower bed by the porch
                K.place("bush" if (k + int(bx)) % 2 else "bush2", (x + bx, yy + f * 2.5, 0.0), scale=0.7)
            K.place("flowers", (x - 9.0, yy + f * 7.0, 0.0), yaw=90, scale=0.8)
    D.build()

    # trees: one in most yards, a pine tree line behind both rows
    TB = Batch("st_trees")
    leaf = T.m("leaf", "#4fa63a", 0.8)
    leaf2 = T.m("leaf2", "#3f8f34", 0.8)
    trunk = T.m("trunk", "#6b4428", 0.85)
    for row, (yy, xs, f) in enumerate(((FAR_Y, FAR_X, 1), (NEAR_Y, NEAR_X, -1))):
        for k, x in enumerate(xs):
            if (k + row) % 2 == 0:
                K._round_tree(TB, x + 16.0, yy + f * 9.0, 1.7, leaf if k % 2 else leaf2, trunk, R)
        for k in range(60):
            px = -260 + k * 9 + R.uniform(-3, 3)
            S.lowpoly_pine(TB, px, yy - f * (38 + R.uniform(0, 30)), R.uniform(2.6, 4.0), leaf2 if k % 2 else leaf,
                           trunk, rot=R.uniform(0, 1))
    TB.build()

    # street lamps: far sidewalk (arms over the road) and near sidewalk, staggered
    idx = 0
    for x in (-126, -90, -54, -18, 18, 54, 90, 126):
        T.street_lamp(x, -10.6, 1, idx, night)
        idx += 1
    for x in (-144, -108, -72, -30, 30, 72, 108, 144):              # none right in front of the middle
        T.street_lamp(x, 10.6, -1, idx, night)
        idx += 1

    # parked cars (kept away from the middle, where the truck and the actors are)
    for i, (x, y, c) in enumerate(((-64.0, -6.2, "#d6453d"), (52.0, -6.2, "#3d7fd6"), (86.0, 6.2, "#ececec"),
                                   (-100.0, 6.2, "#2f8f5b"))):
        T.car(x, y, 0, c, name="parked_%d" % i, night=night)

    _distant_blocks(R, night, pal)                                   # the rest of the town (aerial shots)

    if night:                                                        # a big moon low over the far roofs + stars
        import moon as _moon                                         # the one consistent moon (render/moon.py):
        _moon.build()                                                # craters; eyes / crack from plan "moon"
        sb = Batch("stars")
        star = emit_mat("star", "#dfe6ff", 2.2)
        for k in range(220):
            a = R.uniform(-1.3, 1.3)
            el = R.uniform(0.25, 1.1)
            r = 700.0
            sb.box((r * math.sin(a), -r * math.cos(a) * math.cos(el), r * math.sin(el) * 0.6 + 80),
                   (0.9, 0.9, 0.9), star)
        sb.build(shadows=False)
    return houses


def _distant_blocks(R, night, pal):
    """more streets of simple houses beyond the tree lines, so aerial shots see a whole town, not one street."""
    G = Batch("st_far_roads")
    asphalt = S.asphalt_mat("st_asphalt")
    side = S.concrete_mat("st_sidewalk", "#d3cfd6")
    for yy in (-175.0, 175.0):                                       # two more streets along x
        G.box((0, yy, 0.03), (900, 16.0, 0.06), asphalt)
        for sg in (-1, 1):
            G.box((0, yy + sg * 10.5, 0.2), (900, 5.0, 0.4), side)
    for xx in (-200.0, -100.0, 100.0, 200.0):                        # cross streets
        G.box((xx, 0, 0.035), (14.0, 420.0, 0.07), asphalt)
    G.build()
    H = Batch("st_far_houses")
    roofs = [T.m("far_roof", c, 0.85) for c in T.ROOFS]
    walls = [T.m("far_wall", c, 0.8) for c in (pal or T.SIDING)]
    win = T.em("far_win", "#ffcf7a", 2.6) if night else T.m("far_glass", "#7fb2d6", 0.1, spec=0.9)
    dark = T.m("far_dark", "#1a2238", 0.2)
    for yy, f in ((-140.0, 1), (-210.0, -1), (140.0, -1), (210.0, 1)):
        for k in range(-9, 10):
            x = k * 30.0 + R.uniform(-3, 3)
            if any(abs(x - cx) < 14 for cx in (-200.0, -100.0, 100.0, 200.0)):
                continue
            w, d, h = R.uniform(16, 22), R.uniform(12, 16), R.choice((8.0, 11.0, 15.0))
            H.box((x, yy - f * d / 2, h / 2), (w, d, h), walls[(k + int(yy)) % len(walls)])
            H.cone((x, yy - f * d / 2, h), max(w, d) * 0.72, 0.0, R.uniform(4, 6), roofs[k % len(roofs)], sides=4,
                   rot=math.pi / 4)
            for wx in (-w / 4, w / 4):
                H.box((x + wx, yy + f * 0.05, h * 0.6), (2.4, 0.2, 2.4), win if R.random() < 0.55 else dark)
            if R.random() < 0.5:
                S.lowpoly_pine(H, x + w / 2 + 4, yy - f * (d + 4), R.uniform(2.2, 3.2), T.m("leaf2", "#3f8f34", 0.8),
                               T.m("trunk", "#6b4428", 0.85), rot=R.uniform(0, 1))
    H.build()
