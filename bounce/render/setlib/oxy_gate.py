"""oxy_gate: the old oxygen facility's entrance at the edge of the Episode 005 city; metadata in oxy_gate.json.

A concrete yard (the camera side, y > -26), a chain-link fence along y = 14 with its gate wide open at x -8..8, the
bunker face (64 wide, 26 tall) built into a rocky hill at y = -30, a doorway 18 wide x 14 tall in its middle whose
massive blast doors stand open (slid into the wall), a ramp going down into the dark (red glow far inside), the
sign OXYGEN FACILITY 01 - SUBJECT HOLDING - LEVEL 9 above it, hazard stripes, rusty pipes and vents on the hill,
dead flood lights, a red emergency beacon (ON in the blackout), barriers and crates. The dark city skyline
behind the hill. Looks: city_dark.
"""
import math
import random

import oxy_kit as K
import sets as S
from sets import Batch, mat, emit_mat


def build(rng, lk):
    rng = random.Random(88)
    K.ground()
    K.skyline(rng, r0=130, r1=320, n=120, cx=0.0, cy=-330.0, idx0=700)
    conc = S.concrete_mat("oxg_conc", "#8a8f98")
    yard = S.concrete_mat("oxg_yard", "#6d727b")
    rock = mat("oxg_rock", "#3c3a3f", 0.95)
    B = Batch("oxg_main")
    B.box((0, 10, 0.05), (160, 90, 0.1), yard)
    n = 0
    while n < 40:                                                                  # the hill behind the bunker
        x = rng.uniform(-95, 95)
        y = rng.uniform(-82, -48)
        w = rng.uniform(16, 30)
        if abs(x) - w / 2 < 14 and y > -80:                                       # keep the way down clear
            continue
        h = rng.uniform(16, 40) * (1 - abs(x) / 140)
        B.box((x, y, h / 2), (w, rng.uniform(12, 18), h), rock, yaw=rng.uniform(-12, 12))
        n += 1
    B.box((0, -90, 18), (60, 14, 36), rock)                                       # the hill over the way down
    B.box((-22.5, -30, 13), (27, 6, 26), conc)                                    # bunker face either side
    B.box((22.5, -30, 13), (27, 6, 26), conc)
    B.box((0, -30, 21), (18, 6, 10), conc)                                         # above the doorway
    B.box((0, -30.5, 26.6), (66, 7, 1.2), mat("oxg_cap", "#6a6f78", 0.8))
    for sx in (-1, 1):                                                              # door frame pillars
        B.box((sx * 9.8, -26.6, 8), (1.6, 1.2, 16), mat("oxg_frame", "#3d424c", 0.5, spec=0.6))
        B.box((sx * 14.2, -26.0, 7), (9.0, 2.2, 14), mat("oxg_blast", "#59616e", 0.45, spec=0.7))   # doors (open)
        for z in range(1, 14, 3):
            B.box((sx * 14.2, -24.85, z + 0.5), (8.6, 0.1, 0.6), mat("oxg_bolt", "#2c3038", 0.4))
    B.box((0, -27.0, 14.6), (21, 1.2, 1.2), mat("oxg_frame", "#3d424c", 0.5, spec=0.6))
    dark = S.concrete_mat("oxg_inner", "#5e636b")
    for sx in (-1, 1):                                                             # the way down: an open tunnel
        B.box((sx * 9.5, -52, 6.5), (1.0, 40, 15), dark)
    B.box((0, -52, 14.5), (20, 40, 1.0), dark)
    B.box((0, -72.5, 6.5), (20, 1.0, 15), dark)
    for k in range(10):                                                            # the ramp steps down inside
        B.box((0, -28 - k * 2.2, -0.2 - k * 0.7), (17.6, 2.2, 0.4), mat("oxg_ramp", "#2a2c30", 0.9))
    for k in range(8):                                                             # pipes over the hill
        x = -40 + k * 11
        B.cone((x, -34 - (k % 3) * 4, 30), 1.1, 1.1, 14, mat("oxg_pipe", "#6b4f3a", 0.7), sides=10)
    fence = mat("oxg_fence", "#7b818c", 0.5, spec=0.6)
    for x in range(-70, 71, 4):                                                    # the fence, gate open in the middle
        if -8 < x < 8:
            continue
        B.box((x, 14, 3.0), (0.25, 0.25, 6.0), fence)
    for z in (0.6, 3.0, 5.8):
        B.box((-39, 14, z), (62, 0.12, 0.12), fence)
        B.box((39, 14, z), (62, 0.12, 0.12), fence)
    for sx in (-1, 1):                                                             # the gate wings, swung open
        B.box((sx * 8.6, 18.0, 3.0), (0.3, 8.0, 6.0), fence, yaw=sx * 8)
    for (x, y) in ((-18, -8), (-14, -6), (20, -10), (24, -6)):                     # concrete barriers
        B.box((x, y, 1.0), (4.0, 1.4, 2.0), conc, yaw=rng.uniform(-15, 15))
    for (x, y, s) in ((-30, -14, 3.0), (-26, -16, 2.4), (32, -15, 2.8)):           # crates
        B.box((x, y, s / 2), (s, s, s), mat("oxg_crate", "#6b5a3a", 0.8))
    for sx in (-1, 1):                                                             # dead flood light towers
        B.box((sx * 34, -18, 11), (0.8, 0.8, 22), fence)
        B.box((sx * 34, -17.2, 22.5), (5.0, 1.0, 2.4), mat("oxg_flood", "#2c3038", 0.5))
    B.build()
    sign = K.picture("facility_sign", "ox_sign_facility", 17.0, 8.5, (0, -26.85, 20.6), 0.0, emit=0.9)
    for sx in (-1, 1):
        K.picture("hz_%d" % sx, "ox_hazard", 1.4, 14.0, (sx * 9.8, -25.95, 7.0), 0.0, emit=0.15).rotation_euler = (
            0, math.radians(90), 0)
    K.light("oxg_sign_light", "SPOT", (0, -10, 8), 6000.0, "#cfd8ff", 1.0, rot=(-50, 0, 0), spot=60.0)
    K.light("oxg_moon_fill", "AREA", (0, 30, 40), 40000.0, "#7f95ff", 60.0, rot=(-60, 0, 0))  # cold moonlight on it
    for sx in (-1, 1):                                                             # the flood lights: ON (someone...)
        L = K.light("oxg_flood_%d" % sx, "SPOT", (sx * 34, -16.4, 22.0), 60000.0, "#ffc98a", 1.5,
                    rot=(-62, 0, -sx * 52), spot=55.0, blend=0.5)
        K.tag(L, sx * 34, 60000.0, "street", invert=True, kind="light")
        g = S.box("oxg_floodglow_%d" % sx, (sx * 34, -16.65, 22.5), (4.4, 0.1, 1.8), emit_mat("oxg_fg", "#fff0d0", 8.0),
                  bevel=0)
        K.tag(g, sx * 34, 8.0, "street", invert=True)
    rs_ = emit_mat("oxg_inner_red", "#ff2414", 6.0)
    for sx in (-1, 1):
        S.box("oxg_redstrip_%d" % sx, (sx * 8.9, -50, 12.0), (0.2, 36, 0.4), rs_, bevel=0)
    for y_ in (-36, -50, -64):                                                     # red glow deep inside
        K.light("oxg_inside", "POINT", (0, y_, 8.0), 6000.0, "#ff2a1a", 2.0)
    red = emit_mat("oxg_beacon", "#ff1a1a", 10.0)
    for sx in (-1, 1):
        b = S.box("oxg_beacon_%d" % sx, (sx * 11.5, -26.0, 16.2), (1.0, 1.0, 1.0), red, bevel=0)
        K.tag(b, sx * 11.5, 10.0, "street", invert=True)
        L = K.light("oxg_beacon_%d" % sx, "POINT", (sx * 11.5, -24.0, 15.0), 2500.0, "#ff2a1a", 1.0)
        K.tag(L, sx * 11.5, 2500.0, "street", invert=True, kind="light")
