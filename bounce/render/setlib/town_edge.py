"""town_edge: where Maplewood ends and the fields begin (Episode 006's ending); metadata in town_edge.json.

A meadow around the origin with a dirt road running along y (x -4..4) from the fields (+y, behind the camera side)
into town (-y). A white wooden fence across the meadow at y = -26 with the road through a gap, the green town limit
sign "YOU ARE NOW LEAVING MAPLEWOOD" beside the road at (9, -24) facing +y, then the town itself: two rows of real
Maplewood houses (street_kit) facing the road at y -60 .. -130, street lamps, trees. Open fields, haystacks and a
tree line all round behind the camera side. Actors / dogs stand in the meadow (y -20 .. +30).
Looks: dawn_gold (the ending), dusk, street_night.
"""
import math
import random

import oxy_kit as K
import sets as S
import street_kit as T
from sets import Batch, mat, plane


def build(rng, lk):
    rng = random.Random(606)
    night = bool(lk.get("night"))
    plane("meadow", -900, -900, 900, 900, 0.0, S.grass_mat("te_grass"))
    G = Batch("te_ground")
    dirt = mat("te_dirt", "#9b7a55", 0.95)
    G.box((0, -10, 0.03), (8.0, 260, 0.06), dirt)
    asphalt = S.asphalt_mat("te_asphalt")
    G.box((0, -95, 0.05), (14.0, 70, 0.08), asphalt)                             # the street into town
    for sgn in (-1, 1):
        G.box((sgn * 9.5, -95, 0.15), (5.0, 70, 0.3), S.concrete_mat("te_side", "#d3cfd6"))
    fence = mat("te_fence", "#f2efe6", 0.7)
    for x in range(-90, 91, 3):                                                  # the fence, a gap for the road
        if abs(x) < 7:
            continue
        G.box((x, -26, 1.2), (0.3, 0.3, 2.4), fence)
    for z in (0.9, 1.9):
        G.box((-48.5, -26, z), (83, 0.18, 0.3), fence)
        G.box((48.5, -26, z), (83, 0.18, 0.3), fence)
    hay = mat("te_hay", "#d9b45a", 0.95)
    for (x, y) in ((-40, 20), (-32, 34), (44, 26), (55, 12), (-58, 6)):          # haystacks in the fields
        G.cone((x, y, 0), 3.2, 2.2, 3.4, hay, sides=10)
    G.build()
    sign = K.picture("town_limit", "pet_townlimit", 8.0, 4.0, (9.0, -24.0, 4.2), 0.0, emit=0.15)
    P = Batch("te_signpost")
    for sx in (-3.4, 3.4):
        P.box((9.0 + sx, -24.25, 2.6), (0.35, 0.35, 5.2), mat("te_post", "#5d6470", 0.4))
    P.build()
    pal = T.SIDING
    for row, (yy, f) in enumerate(((-66.0, 1), (-66.0, 1))):
        pass
    k = 0
    for side, xs in ((-1, (-32.0, -64.0)), (1, (32.0, 64.0))):                  # houses either side of the street
        for yy in (-70.0, -106.0):
            for x in xs[:1]:
                style = dict(siding=pal[k % len(pal)], roof=T.ROOFS[k % len(T.ROOFS)], door=T.DOORS[k % len(T.DOORS)],
                             storeys=2 if k % 3 else 1, garage=0, shutter=T.shade(pal[(k + 2) % len(pal)], 0.6))
                B = Batch("te_house_%d" % k)
                T.house(B, x if side > 0 else x, yy, 1, style, rng, night, lit_share=0.5 if night else 0.0)
                B.build()
                k += 1
    for i, yy in enumerate((-64.0, -94.0, -124.0)):
        T.street_lamp(-12.0, yy, 1, 400 + i, night)
    leaf, trunk = mat("te_leaf", "#3f8d4b", 0.9), mat("te_trunk", "#6b4426", 0.9)
    Tr = Batch("te_trees")
    for i in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(70, 160)
        x, y = r * math.cos(a), r * math.sin(a)
        if -140 < y < -40 and abs(x) < 80:
            continue
        S.lowpoly_pine(Tr, x, y, rng.uniform(2.0, 3.4), leaf, trunk, rot=rng.uniform(0, 1))
    for x in (-22, -16, 18, 24):
        S.lowpoly_pine(Tr, x, -40 + rng.uniform(-3, 3), rng.uniform(1.6, 2.2), leaf, trunk)
    Tr.build()
