"""oxy_pipes: the pipe hall under the Episode 005 city; metadata in oxy_pipes.json.

A vast round shaft (radius 44) crossed by a steel catwalk at z 0 along y (x -2.6..2.6) from the tunnel door at
y = +44 to the glowing doorway of the main chamber at y = -44. Hundreds of pipes line the walls from the dark
bottom (z -90) up to the roof (z 50); dozens more slant down from the walls into the depths; ring pipes circle
the shaft. The wall pipes breathe (a slow swell every ~4 s: something feeds through them). Cables run along the
catwalk to the chamber. Red emergency lamps on the walls and under the catwalk, pale light shafts from roof grates.
Looks: tunnel_red.
"""
import math
import random

import oxy_kit as K
import proplib as PL
import sets as S
from sets import Batch, mat, emit_mat

R = 44.0


def _cycle_scale(ob, s, P=126):
    for f, v in ((1, (1, 1, 1)), (1 + P // 2, (s, s, 1)), (1 + P, (1, 1, 1))):
        ob.scale = v
        ob.keyframe_insert("scale", frame=f)
    ad = ob.animation_data
    act = ad.action
    fcs = list(act.fcurves) if hasattr(act, "fcurves") else [fc for ly in act.layers for st in ly.strips
                                                            for bag in st.channelbags for fc in bag.fcurves]
    for fc in fcs:
        fc.modifiers.new("CYCLES")


def build(rng, lk):
    rng = random.Random(33)
    cols = [mat("oxp_p%d" % i, c, r, spec=0.5) for i, (c, r) in enumerate(
        (("#5d6a74", 0.45), ("#6b4f3a", 0.7), ("#4b5560", 0.4), ("#7a7f86", 0.4), ("#3f4a3f", 0.6), ("#5a4038", 0.7)))]
    P = Batch("oxp_wallpipes")
    for k in range(170):                                                           # the wall of pipes
        a = 2 * math.pi * k / 170 + rng.uniform(-0.006, 0.006)
        r = R - rng.uniform(0.6, 3.6)
        pr = rng.uniform(0.45, 1.5)
        P.cone((r * math.cos(a), r * math.sin(a), -90), pr, pr, 140, rng.choice(cols), sides=10)
    W = Batch("oxp_wall")
    W.cone((0, 0, -92), R + 1.5, R + 1.5, 145, mat("oxp_rock", "#2f3034", 0.9), sides=48)
    W.cone((0, 0, -95), R + 1, R + 1, 3, mat("oxp_floor", "#141518", 0.9), sides=48)
    W.cone((0, 0, 52), R + 2, 6, 10, mat("oxp_roof", "#222428", 0.9), sides=48)
    W.build()
    for ob in K._objs(P.build()):
        _cycle_scale(ob, 1.012)
    k = PL.Kit("oxp_pipes")
    for z in (-60, -30, -8, 18, 36):                                               # ring pipes
        k.torus(R - 4.2, 0.9, (0, 0, z), "#4f5b66", seg=48, ring=10)
    for j in range(26):                                                            # pipes slanting into the depths
        a = 2 * math.pi * j / 26 + 0.07
        x0, y0, z0 = (R - 5) * math.cos(a), (R - 5) * math.sin(a), rng.uniform(-6, 26)
        x1, y1, z1 = 7 * math.cos(a), 7 * math.sin(a), -88
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        Ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        p = math.degrees(math.acos(dz / Ln))
        yaw = math.degrees(math.atan2(dx, -dy))
        if abs(math.cos(a)) < 0.16:                                                # keep clear of the catwalk
            continue
        k.cyl(rng.uniform(0.7, 1.3), Ln, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), rng.choice(
            ["#5d6a74", "#6b4f3a", "#4b5560"]), rot=(p, 0, yaw), sides=12, bevel=0.0)
    C = Batch("oxp_catwalk")                                                       # the catwalk
    steel = mat("oxp_steel", "#3d434d", 0.45, spec=0.6)
    C.box((0, 0, -0.15), (5.2, 2 * R, 0.3), mat("oxp_grate", "#2a2e34", 0.5, spec=0.6))
    C.box((0, 0, -0.9), (4.0, 2 * R, 1.2), steel)
    for sx in (-1, 1):
        C.box((sx * 2.5, 0, 3.4), (0.15, 2 * R, 0.15), steel)
        C.box((sx * 2.5, 0, 1.8), (0.15, 2 * R, 0.15), steel)
        y = -R
        while y <= R:
            C.box((sx * 2.5, y, 1.7), (0.2, 0.2, 3.4), steel)
            y += 4.0
        for j in range(3):                                                         # cables to the chamber
            C.box((sx * (2.2 - j * 0.35), 0, 0.15 + j * 0.02), (0.22, 2 * R, 0.22), mat("oxp_cable", "#121417", 0.7))
    for sg in (-1, 1):                                                             # doorways
        C.box((0, sg * (R + 1.0), 7.5), (14, 2.0, 1.4), steel)
        for sx in (-1, 1):
            C.box((sx * 6.5, sg * (R + 1.0), 3.5), (1.4, 2.0, 9.0), steel)
    C.box((0, -(R + 6), 4.0), (11, 8, 9), mat("oxp_beyond", "#1a0d06", 0.9))
    C.build()
    K.light("oxp_door_glow", "POINT", (0, -(R + 1.0), 4.0), 6000.0, "#ff8a2a", 3.0)    # the chamber's glow
    S.box("oxp_door_fill", (0, -(R + 2.1), 4.0), (11.6, 0.2, 7.8), emit_mat("oxp_doorlight", "#ff9a40", 2.5), bevel=0)
    red = emit_mat("oxp_red", "#ff2414", 9.0)
    for j in range(10):                                                            # red lamps on the walls
        a = 2 * math.pi * (j + 0.5) / 10
        x, y = (R - 5.2) * math.cos(a), (R - 5.2) * math.sin(a)
        z = (6, -14, 22, -30, 10)[j % 5]
        b = S.box("oxp_lamp_%d" % j, (x, y, z), (1.0, 1.0, 1.0), red, bevel=0)
        K.tag(b, a, 9.0)
        L = K.light("oxp_light_%d" % j, "POINT", (x * 0.92, y * 0.92, z), 4000.0, "#ff2a18", 1.0, shadow=j < 6)
        K.tag(L, a, 4000.0, kind="light")
    for y in range(-36, 40, 12):                                                   # under the catwalk
        L = K.light("oxp_under_%d" % y, "POINT", (0, y, -2.2), 500.0, "#ff3a20", 0.5, shadow=False)
    beam = emit_mat("oxp_beam", "#ffd7b0", 0.06, alpha=0.05)
    Bm = Batch("oxp_beams")
    for (x, y) in ((-18, 14), (16, -10)):
        Bm.cone((x, y, -60), 7, 1.2, 112, beam, sides=20)
    for ob in K._objs(Bm.build()):
        ob.visible_shadow = False
    K.light("oxp_top", "SPOT", (0, 0, 48), 9000.0, "#ffd7b0", 2.0, rot=(0, 0, 0), spot=70.0, blend=0.9)
