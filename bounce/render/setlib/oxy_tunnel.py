"""oxy_tunnel: the maintenance tunnel under the Episode 005 city (twenty years without anyone); metadata in
oxy_tunnel.json.

A straight concrete tunnel along y (x -7..7, floor z 0, ceiling z 12) from the entrance at y = +24 down to the
dark at y = -170. Steel ribs every 10 studs, three pipes along each wall, cable trays under the ceiling, a grated
drain down the middle with puddles, dead ceiling tubes, LEVEL 9 signs, rubble and old crates. Emergency lamps
(red, in cages) on the walls every 12 studs: switchable lamps (plan beat "lamps": "off", then "lights" on: they
come on one after another down the tunnel; their lamp_x is the distance along it). The camera works from inside.
Looks: tunnel (dark, his flashlight), tunnel_red (the emergency lights on).
"""
import math
import random

import oxy_kit as K
import proplib as PL
import sets as S
from sets import Batch, mat, emit_mat

Y0, Y1, HW, H = 24.0, -170.0, 7.0, 12.0


def build(rng, lk):
    rng = random.Random(91)
    L = Y0 - Y1
    yc = (Y0 + Y1) / 2
    conc = S.concrete_mat("oxt_conc", "#6f7378")
    wall = S.concrete_mat("oxt_wall", "#5c6168")
    steel = mat("oxt_steel", "#3d434d", 0.45, spec=0.6)
    B = Batch("oxt_shell")
    B.box((0, yc, -0.25), (HW * 2 + 2, L, 0.5), conc)
    B.box((0, yc, H + 0.5), (HW * 2 + 2, L, 1.0), wall)
    for sx in (-1, 1):
        B.box((sx * (HW + 0.5), yc, H / 2), (1.0, L, H + 1), wall)
        B.box((sx * (HW - 0.05), yc, 0.6), (0.2, L, 1.2), mat("oxt_stain", "#3a3d40", 0.95))   # damp line
    B.box((0, yc, 0.02), (1.6, L, 0.05), mat("oxt_drain", "#202326", 0.5, spec=0.5))
    for sx in (-1, 1):                                                             # the entrance wall with a doorway
        B.box((sx * 5.0, Y0 + 0.5, H / 2), (4.0, 1.0, H + 1), wall)
    B.box((0, Y0 + 0.5, 10.0), (6.0, 1.0, 4.0), wall)
    B.box((0, Y0 + 6.0, H / 2), (8.0, 1.0, H + 1), wall)                          # the stair landing behind it
    for sx in (-1, 1):
        B.box((sx * 3.5, Y0 + 3.2, H / 2), (1.0, 5.6, H + 1), wall)
    B.box((0, Y1 - 0.5, H / 2), (HW * 2 + 2, 1.0, H + 1), wall)                    # the far end
    y = Y0 - 4
    while y > Y1:
        for sx in (-1, 1):
            B.box((sx * (HW - 0.4), y, H / 2), (0.8, 0.9, H), steel)
        B.box((0, y, H - 0.4), (HW * 2, 0.9, 0.8), steel)
        y -= 10.0
    for k in range(int(L / 7)):                                                    # puddles
        if rng.random() < 0.45:
            B.box((rng.uniform(-4.5, 4.5), Y0 - rng.uniform(4, L - 4), 0.03),
                  (rng.uniform(1.5, 3.5), rng.uniform(2, 5), 0.02), mat("oxt_puddle", "#0d1114", 0.03, spec=1.0))
    for k in range(int(L / 9)):                                                    # rubble, crates
        if rng.random() < 0.5:
            s = rng.uniform(0.4, 1.2)
            B.box((rng.choice((-1, 1)) * rng.uniform(4.5, 6.0), Y0 - rng.uniform(6, L - 6), s / 2), (s, s * 1.3, s),
                  mat("oxt_rubble", "#585c60", 0.95), yaw=rng.uniform(0, 90))
    for sx in (-1, 1):                                                             # cable trays under the ceiling
        B.box((sx * 3.0, yc, H - 1.4), (2.2, L, 0.3), steel)
        for j in range(3):
            B.box((sx * 3.0 + (j - 1) * 0.5, yc, H - 1.15), (0.25, L, 0.25), mat("oxt_cable", "#15171b", 0.7))
    tube = mat("oxt_tube", "#9aa3a8", 0.4)
    y = Y0 - 9
    while y > Y1:                                                                  # dead ceiling tubes
        B.box((0, y, H - 0.2), (0.5, 3.5, 0.3), tube)
        y -= 20.0
    B.build()
    k = PL.Kit("oxt_pipes")                                                        # pipes along the walls
    for sx in (-1, 1):
        for (z, r, c) in ((2.2, 0.75, "#5d6a74"), (4.3, 0.5, "#7a5a40"), (8.6, 0.9, "#4f5b66")):
            k.cyl(r, L, (sx * (HW - 0.4 - r), yc, z), c, rot=(90, 0, 0), sides=14, rough=0.45, bevel=0.0)
        y = Y0 - 6
        while y > Y1:
            for (z, r) in ((2.2, 0.75), (4.3, 0.5), (8.6, 0.9)):
                k.cyl(r + 0.15, 0.5, (sx * (HW - 0.4 - r), y, z), "#2e3338", rot=(90, 0, 0), sides=14, bevel=0.0)
            y -= 8.0
    red = emit_mat("oxt_lamp", "#ff2414", 14.0)
    cage = mat("oxt_cage", "#2a2d31", 0.5)
    y, i = Y0 - 6, 0
    while y > Y1 + 6:                                                              # emergency lamps
        sx = 1 if i % 2 == 0 else -1
        C = Batch("oxt_cage_%d" % i)
        C.box((sx * (HW - 0.3), y, 9.6), (0.6, 1.6, 1.0), cage)
        C.build()
        b = S.box("oxt_bulb_%d" % i, (sx * (HW - 0.65), y, 9.6), (0.35, 1.0, 0.55), red, bevel=0)
        K.tag(b, -y, 14.0)
        lt = K.light("oxt_light_%d" % i, "POINT", (sx * (HW - 1.6), y, 9.2), 4800.0, "#ff2a18", 0.6,
                     shadow=i < 10)
        K.tag(lt, -y, 4800.0, kind="light")
        y -= 12.0
        i += 1
    for (y_, sx) in ((-34, 1), (-96, -1), (-150, 1)):                              # LEVEL 9 signs
        p = K.picture("lvl_%d" % y_, "ox_sign_level", 5.6, 2.4, (sx * (HW - 0.06), y_, 6.0), -90 * sx, emit=0.25)
    K.light("oxt_fill", "POINT", (0, Y0 + 3.0, 6), 900.0, "#7fa8c8", 3.0, shadow=False)  # cold spill from the stairs
    for y_ in (8, -20, -45, -75, -105, -140):                                      # faint cold light far apart
        K.light("oxt_cold", "POINT", (0, y_, H - 1.5), 1100.0, "#6f9fb8", 3.0, shadow=False)
