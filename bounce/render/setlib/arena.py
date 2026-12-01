"""arena: the superhero competition stadium (Episode 004; metadata in arena.json).

A sand floor 92 x 72 studs (x -46..46, y -36..36) with a padded blue wall, stands on all four sides (six tiers on
three sides, four tiers on the camera side +y) packed with blocky fans who bounce and cheer all the time, HERO
CHAMPIONSHIP banners on the stand fronts, four floodlight towers, and the city's skyline all around beyond the
stands (tall towers with window bands: the meteor shots look over them). Bright day.
Looks: day.
"""
import math
import random

import bpy

import proplib
import sets as S
from sets import Batch, mat, emit_mat

FX, FY = 46.0, 36.0


def _cycle(ob, keys, path="location"):
    for f, v in keys:
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=f)
    ad = ob.animation_data
    act = ad.action
    fcs = list(act.fcurves) if hasattr(act, "fcurves") else [fc for ly in act.layers for st in ly.strips
                                                            for bag in st.channelbags for fc in bag.fcurves]
    for fc in fcs:
        if fc.data_path == path:
            fc.modifiers.new("CYCLES")


def _fan(B, rng, x, y, z, yaw, mats, skins):
    """one blocky fan facing the floor (yaw: degrees, 0 = facing +y)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    body = rng.choice(mats)
    B.box((x, y, z + 0.8), (1.1, 0.6, 1.3) if abs(s) < 0.5 else (0.6, 1.1, 1.3), body)
    B.box((x, y, z + 1.85), (0.75, 0.75, 0.75), rng.choice(skins))
    if rng.random() < 0.55:                                   # arms up
        for sx in (-0.65, 0.65):
            dx, dy = sx * c, sx * s
            B.box((x + dx, y + dy, z + 1.9), (0.3, 0.3, 1.1), body)


def build(rng, lk):
    rng = random.Random(404)
    sand = mat("ar_sand", "#e9c98a", 0.95)
    line = mat("ar_line", "#ffffff", 0.7)
    pad = mat("ar_pad", "#1d4ed8", 0.6)
    concrete = mat("ar_conc", "#cbd5e1", 0.85)
    seat = mat("ar_seat", "#ef4444", 0.6)

    F = Batch("ar_floor")
    F.box((0, 0, -0.05), (2 * FX, 2 * FY, 0.1), sand)
    F.box((0, 0, 0.01), (0.4, 2 * FY - 4, 0.02), line)                          # centre line + circle marks
    for k in range(48):
        a = 2 * math.pi * k / 48
        F.box((10 * math.cos(a), 10 * math.sin(a), 0.01), (1.4, 0.4, 0.02), line)
    F.box((0, 0, -0.2), (600, 600, 0.2), mat("ar_ground", "#7bbf5a", 0.95))   # the city ground around
    F.build()

    W = Batch("ar_wall")                                                       # padded wall round the floor
    for sgn in (-1, 1):
        W.box((0, sgn * (FY + 0.5), 1.0), (2 * FX + 2, 1.0, 2.0), pad)
        W.box((sgn * (FX + 0.5), 0, 1.0), (1.0, 2 * FY + 2, 2.0), pad)
        W.box((0, sgn * (FY + 0.5), 2.05), (2 * FX + 2, 1.1, 0.12), mat("ar_padtop", "#facc15", 0.6))
        W.box((sgn * (FX + 0.5), 0, 2.05), (1.1, 2 * FY + 2, 0.12), mat("ar_padtop", "#facc15", 0.6))
    W.build()

    # the stands: tiers rising away from the floor, fans on every tier (8 groups that bounce out of phase)
    fan_mats = [mat("ar_fan%d" % i, c, 0.7) for i, c in enumerate(
        ["#ef4444", "#3b82f6", "#22c55e", "#facc15", "#a855f7", "#f97316", "#ec4899", "#14b8a6", "#ffffff", "#1f2937"])]
    skins = [mat("ar_skin%d" % i, c, 0.7) for i, c in enumerate(["#f5d0a9", "#e0ac69", "#c68642", "#8d5524", "#ffdbac"])]
    groups = [Batch("ar_fans_%d" % g) for g in range(8)]
    T = Batch("ar_tiers")
    sides = [("back", 6), ("left", 6), ("right", 6), ("front", 4)]
    for side, n in sides:
        for t in range(n):
            d = 3.0 * t + 1.5
            z = 2.0 + 1.8 * t
            if side in ("back", "front"):
                sg = -1 if side == "back" else 1
                y = sg * (FY + 1.0 + d)
                L = 2 * FX + 6 * t + 6
                T.box((0, y, z / 2), (L, 3.0, z), concrete)
                T.box((0, y - sg * 0.6, z + 0.3), (L, 1.0, 0.6), seat)
                x = -L / 2 + 1.0
                while x < L / 2 - 0.8:
                    if rng.random() < 0.88:
                        _fan(groups[rng.randrange(8)], rng, x, y, z, 0 if side == "back" else 180, fan_mats, skins)
                    x += 1.6
            else:
                sg = -1 if side == "left" else 1
                x = sg * (FX + 1.0 + d)
                L = 2 * FY
                T.box((x, 0, z / 2), (3.0, L, z), concrete)
                T.box((x - sg * 0.6, 0, z + 0.3), (1.0, L, 0.6), seat)
                y = -L / 2 + 1.0
                while y < L / 2 - 0.8:
                    if rng.random() < 0.88:
                        _fan(groups[rng.randrange(8)], rng, x, y, z, 90 * sg, fan_mats, skins)
                    y += 1.6
    T.build()
    for g, B in enumerate(groups):
        ob = B.build()
        obs = ob if isinstance(ob, list) else [ob]
        for o in obs:
            o.location = (0, 0, 0)
            ph = int(g * 1.7)
            amp = 0.35 + 0.05 * (g % 3)
            _cycle(o, [(1 + ph, (0, 0, 0.0)), (5 + ph, (0, 0, amp)), (9 + ph, (0, 0, 0.0)), (13 + ph, (0, 0, 0.0))])

    for x in (-24.0, 24.0):                                                    # banners on the stand fronts
        b = proplib.build("poster", opts=dict(image="arena_banner", w=20.0, h=3.5))
        b.location = (x, -(FY + 2.2), 3.6)
    for sg in (-1, 1):
        b = proplib.build("poster", opts=dict(image="arena_banner", w=18.0, h=3.15))
        b.location = (sg * (FX + 2.2), -10.0, 3.6)
        b.rotation_euler = (0, 0, math.radians(-90 * sg))

    L_ = Batch("ar_lights")                                                    # floodlight towers
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (FX + 24), sy * (FY + 24)
            L_.box((x, y, 16), (1.2, 1.2, 32), mat("ar_pole", "#9ca3af", 0.5))
            L_.box((x, y, 33), (7.0, 1.0, 3.0), mat("ar_lamp_back", "#374151", 0.5))
            L_.box((x - sx * 0.0, y - sy * 0.55, 33), (6.4, 0.2, 2.4), emit_mat("ar_lamp", "#fffbe6", 6.0))
    L_.build()

    C = Batch("ar_city")                                                       # the skyline all round
    tower_cols = ["#93c5fd", "#cbd5e1", "#fde68a", "#fca5a5", "#a7f3d0", "#c4b5fd", "#e5e7eb"]
    win = mat("ar_win", "#1e3a5f", 0.15, spec=0.9)
    for k in range(64):
        a = 2 * math.pi * k / 64 + rng.uniform(-0.03, 0.03)
        r = rng.uniform(120, 190)
        x, y = r * math.cos(a), r * math.sin(a)
        if y > 40 and abs(x) < 120:                                             # keep the camera side lower
            h = rng.uniform(10, 22)
        else:
            h = rng.uniform(26, 78)
        w, d = rng.uniform(10, 18), rng.uniform(10, 18)
        body = mat("ar_tower%d" % (k % 7), tower_cols[k % 7], 0.6)
        C.box((x, y, h / 2), (w, d, h), body)
        z = 3.0
        while z < h - 2:
            C.box((x, y, z), (w + 0.12, d + 0.12, 1.1), win)
            z += 3.2
        C.box((x, y, h + 0.4), (w * 0.4, d * 0.4, 0.8), mat("ar_roof", "#6b7280", 0.7))
    C.build()
    tb = Batch("ar_trees")                                                     # trees between stadium and city
    leaf, trunk = mat("ar_leaf", "#3f9d4b", 0.9), mat("ar_trunk", "#7c4a26", 0.9)
    for k in range(40):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(78, 105)
        S.lowpoly_pine(tb, r * math.cos(a), r * math.sin(a), rng.uniform(2.0, 3.2), leaf, trunk, rot=rng.uniform(0, 1))
    tb.build()
