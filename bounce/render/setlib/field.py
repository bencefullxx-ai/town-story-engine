"""field: the empty field outside the city where the giant potato lands (Episode 004; metadata in field.json).

Rolling green farmland: a wide open meadow round the origin (the landing spot, x -30..30, y -40..10), a wooden
fence along the front, hay bales, a red barn and a silo far back left, low hills, scattered pines, and the city
skyline small on the horizon behind (so the shot reads "safely outside the city"). Bright day.
Looks: day.
"""
import math
import random

import sets as S
from sets import Batch, mat


def build(rng, lk):
    rng = random.Random(77)
    G = Batch("fd_ground")
    G.box((0, 0, -0.1), (800, 800, 0.2), mat("fd_grass", "#78c257", 0.95))
    for k in range(60):                                                         # mown stripes / darker patches
        x, y = rng.uniform(-200, 200), rng.uniform(-200, 120)
        G.box((x, y, 0.005), (rng.uniform(8, 30), rng.uniform(4, 12), 0.01), mat("fd_patch", "#6fb34f", 0.95),
              yaw=rng.uniform(0, 180))
    G.build()
    H = Batch("fd_hills")
    for k in range(9):
        x = -260 + k * 65 + rng.uniform(-15, 15)
        H.cone((x, -230 + rng.uniform(-20, 20), -2), rng.uniform(50, 80), rng.uniform(25, 40), rng.uniform(14, 26),
               mat("fd_hill", "#6aa84f", 0.95), 9, rng.uniform(0, 1))
    H.build()
    Fe = Batch("fd_fence")                                                      # a wooden fence in front
    wood = mat("fd_wood", "#a0703f", 0.85)
    for x in range(-60, 61, 6):
        Fe.box((x, 24, 1.3), (0.5, 0.5, 2.6), wood)
    for z in (1.0, 2.1):
        Fe.box((0, 24, z), (121, 0.25, 0.35), wood)
    Fe.build()
    Hb = Batch("fd_hay")
    hay = mat("fd_hay", "#e9c46a", 0.95)
    for (x, y) in ((-42, 6), (-38, 9), (40, 2), (45, -6), (-52, -20), (55, 12)):
        Hb.cone((x, y, 0), 2.0, 2.0, 2.4, hay, 12, 0.0)
    Hb.build()
    Bn = Batch("fd_barn")                                                       # the barn and the silo
    red, white = mat("fd_red", "#b91c1c", 0.8), mat("fd_white", "#f8fafc", 0.8)
    Bn.box((-70, -70, 7), (26, 18, 14), red)
    Bn.box((-70, -60.9, 5), (8, 0.3, 10), white)
    Bn.cone((-70, -70, 14), 15.5, 0.5, 8, mat("fd_roof", "#4b5563", 0.7), 4, math.pi / 4)
    Bn.cone((-48, -74, 0), 5, 5, 26, mat("fd_silo", "#cbd5e1", 0.5), 16, 0.0)
    Bn.cone((-48, -74, 26), 5.2, 0.3, 4, mat("fd_silo_top", "#94a3b8", 0.5), 16, 0.0)
    Bn.build()
    T = Batch("fd_trees")
    leaf, trunk = mat("fd_leaf", "#3f9d4b", 0.9), mat("fd_trunk", "#7c4a26", 0.9)
    for k in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(70, 220)
        x, y = r * math.cos(a), r * math.sin(a)
        if y > 10 and abs(x) < 60:
            continue
        S.lowpoly_pine(T, x, y, rng.uniform(1.8, 3.2), leaf, trunk, rot=rng.uniform(0, 1))
    T.build()
    C = Batch("fd_city")                                                        # the city, far away behind
    cols = ["#93c5fd", "#cbd5e1", "#fde68a", "#fca5a5", "#c4b5fd"]
    for k in range(26):
        x = -170 + k * 13 + rng.uniform(-3, 3)
        h = rng.uniform(18, 60)
        C.box((x, -330, h / 2), (rng.uniform(8, 12), 10, h), mat("fd_tower%d" % (k % 5), cols[k % 5], 0.7))
    C.build()
