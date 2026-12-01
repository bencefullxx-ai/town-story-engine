"""oxy_city: the futuristic night city of Episode 005 (Everyone Had 10 Minutes of Oxygen Left); metadata in
oxy_city.json. The city itself is render/oxy_kit.py.

The avenue runs along x (road y -9..9, sidewalks 9..16 and -16..-9, a zebra crossing at x 0), towers on both
sides (back side y < -18, front side y > 44) with lit floors, neon strips and adverts, street lights every 30
studs, the far skyline all round. The PLAZA opens behind the road at x -36..36, y -16..-80: glowing tiles, benches,
the rule sign "OXYGEN MACHINE - NEVER TURN IT OFF" at (0, -30) facing +y, and the spot for the oxygen tower
(prop "oxy_tower" at (0, -62)). Lamp groups: "street" (the first blackout), "windows" (the buildings, later).
Looks: city_night, city_dark.
"""
import math

import oxy_kit as K
import sets as S
from sets import Batch, mat, emit_mat


def build(rng, lk):
    import random
    rng = random.Random(505)
    K.city(rng)
    P = Batch("ox_plaza")
    tile = S.concrete_mat("ox_plaza", "#a5abba")
    P.box((0, -48, 0.12), (72, 64, 0.24), tile)
    for x in (-36, 36):
        P.box((x, -48, 0.6), (1.2, 64, 1.2), mat("ox_plz_edge", "#3a4152", 0.5))
    for k in range(6):                                                          # benches
        x = -26 + k * 10.4
        if abs(x) < 6:
            continue
        P.box((x, -22, 0.9), (5.0, 1.6, 0.4), mat("ox_bench", "#5b6478", 0.5))
        P.box((x, -22.6, 1.6), (5.0, 0.3, 1.2), mat("ox_bench", "#5b6478", 0.5))
    P.box((-4.5, -30.75, 4.5), (0.6, 0.6, 9.0), mat("ox_post", "#4a5263", 0.4, spec=0.7))   # the rule sign's posts
    P.box((4.5, -30.75, 4.5), (0.6, 0.6, 9.0), mat("ox_post", "#4a5263", 0.4, spec=0.7))
    P.box((0, -30.25, 6.4), (12.6, 0.3, 6.6), mat("ox_sign_back", "#0d1424", 0.5))
    P.build()
    G = Batch("ox_plaza_glow")
    gl = emit_mat("ox_plz_glow", "#3ee8ff", 3.5)
    for r in (20, 26):
        for k in range(48):
            a = 2 * math.pi * k / 48
            x, y = r * math.cos(a), -62 + r * math.sin(a)
            if y > -17 or abs(x) > 35:
                continue
            G.box((x, y, 0.26), (1.8, 0.35, 0.04), gl, yaw=math.degrees(a) + 90)
    K.tag(K._objs(G.build()), 0.0, 3.5, "street")
    sign = K.picture("rule_sign", "ox_sign_tower", 12.0, 6.0, (0, -30.05, 6.4), 0.0, emit=1.4)
    K.tag(sign, 0.0, 1.4, "street")
    K.tag(S.point((0, -24, 9.0), "#7fe6ff", 900.0, 3.0), 0.0, 900.0, "street", kind="light")   # the sign's glow
    for x in (-22.0, 22.0):                                                     # red light on people at the screens
        K.tag(S.point((x, -6.0, 7.0), "#ff3a2a", 2500.0, 3.0), x, 2500.0, "street", invert=True, kind="light")
