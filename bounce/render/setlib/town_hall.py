"""town_hall: Maple Town's town hall and the square in front of it (Episode 001: the mayor's new rule; saved set,
metadata in town_hall.json).

A cream stone building with red brick wings, six white columns, a pediment with TOWN HALL, a clock tower, tall
windows and a big double door, on a stepped platform (front edge of the steps at y = -8). The square in front
(the camera side, +y): stone paving, flower beds, round trees, benches, lamp posts, two flagpoles, shops along both
sides and a road at the far edge. The mayor's podium and banner are plan props (podium at about (0, -5.5), the
banner on the top step between the columns at about (0, -11.5, 2.4)); the crowd stands at y = 0..12 facing -y.
"""
import math

import sets as S
import sets_school as K
import street_kit as T
from sets import Batch, mat, plane


def build(rng, lk):
    night = bool(lk.get("night"))
    stone = mat("th_stone", "#e8dcc4", 0.8)
    stone2 = mat("th_stone2", "#d6c8ac", 0.8)
    brick = S._brick_mat("th_brick", c1="#a65a48", c2="#97503f", mortar="#d9c9be")
    white = mat("th_white", "#f6f3ea", 0.6)
    roof = mat("th_roof", "#3e4f6b", 0.8)
    glass = mat("th_glass", "#26384f", 0.08, spec=0.9) if not night else S.emit_mat("th_glass_lit", "#ffcf7a", 2.6)
    door = mat("th_door", "#5b3a22", 0.55)
    gold = mat("th_gold", "#d9b65a", 0.3, spec=0.8)

    plane("th_lawn", -600, -600, 600, 600, 0.0, S.grass_mat("th_grass"))
    G = Batch("th_ground")
    pave = S.concrete_mat("th_pave", "#d7d2c8")
    G.box((0, 6, 0.05), (110, 52, 0.1), pave)
    for x in range(-54, 56, 6):                                                        # paving joints
        G.box((x, 6, 0.105), (0.12, 52, 0.01), mat("th_joint", "#b9b3a8", 0.9))
    for y in range(-20, 32, 6):
        G.box((0, y, 0.105), (110, 0.12, 0.01), mat("th_joint", "#b9b3a8", 0.9))
    G.box((0, 40, 0.03), (300, 16, 0.06), S.asphalt_mat("th_road"))                      # road at the far edge
    for xx in range(-140, 141, 8):
        G.box((xx, 40, 0.07), (4.5, 0.35, 0.02), mat("th_yellow", "#f2c230", 0.6))
    G.build()

    # the building: centre block + brick wings
    B = Batch("th_building")
    B.box((0, -24, 1.2), (60, 22, 2.4), stone2)                                         # base platform
    B.box((0, -26, 2.4 + 9.0), (30, 18, 18.0), stone)                                   # centre block
    for sx in (-1, 1):
        B.box((sx * 23, -25, 2.4 + 7.0), (16, 16, 14.0), brick)                           # wings
        B.box((sx * 23, -25, 16.6), (17, 17, 0.6), white)                                 # cornice
        for wx in (-4.5, 0.0, 4.5):
            x = sx * 23 + wx
            B.box((x, -16.9, 7.0), (2.6, 0.3, 4.8), white)
            B.box((x, -16.82, 7.0), (2.0, 0.3, 4.2), glass)
            B.box((x, -16.9, 12.6), (2.6, 0.3, 3.4), white)
            B.box((x, -16.82, 12.6), (2.0, 0.3, 2.8), glass)
    B.box((0, -16.9, 2.4 + 5.0), (7.0, 0.4, 10.0), white)                               # door frame
    B.box((0, -16.7, 2.4 + 4.6), (6.0, 0.3, 9.2), door)
    B.box((0, -16.5, 2.4 + 4.6), (0.15, 0.2, 9.2), mat("th_line", "#3e2a18", 0.6))
    for sx in (-0.6, 0.6):
        B.box((sx, -16.4, 2.4 + 4.4), (0.25, 0.25, 0.8), gold)
    for x in (-9.5, 9.5):                                                               # centre windows
        for z in (7.5, 14.5):
            B.box((x, -16.9, z), (3.2, 0.3, 5.0), white)
            B.box((x, -16.82, z), (2.6, 0.3, 4.4), glass)
    # steps (front edge y = -8), the top landing, and the portico: six columns, entablature, pediment, TOWN HALL
    B.box((0, -14.0, 1.2), (34, 6.0, 2.4), stone2)
    for y0, z in ((-10.5, 1.8), (-9.5, 1.2), (-8.5, 0.6)):
        B.box((0, y0, z / 2), (34, 1.0, z), stone2)
    for x in (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5):
        B.box((x, -12.8, 2.6), (2.0, 2.0, 0.4), white)
        B.cone((x, -12.8, 2.8), 0.85, 0.75, 13.0, white, sides=12)
        B.box((x, -12.8, 16.0), (2.0, 2.0, 0.5), white)
    B.box((0, -13.5, 16.9), (32, 4.0, 1.4), white)                                      # entablature
    B.build()
    _pediment("th_pediment", -16.6, 16.6, -15.5, -11.4, 17.6, 4.6, mat("th_ped", "#f6f3ea", 0.6))
    T._roof_x("th_roof_c", 0.0, -26.0, 20.4, 30.0, 18.0, 22, roof, overhang=0.8)
    t = K.text("TOWN HALL", (0.0, -11.4, 16.65), 1.05, "#2b2d33", rot=(math.radians(90), 0, math.radians(180)),
               extrude=0.05)
    t.name = "th_title"
    # clock tower
    C = Batch("th_tower")
    C.box((0, -26, 26.0), (8, 8, 8.0), stone)
    C.box((0, -26, 30.4), (9, 9, 0.8), white)
    C.box((0, -21.9, 26.0), (5.0, 0.2, 5.0), mat("th_clockface", "#fbfaf4", 0.5))
    C.box((0, -21.75, 26.6), (0.25, 0.1, 1.9), mat("th_hand", "#22252b", 0.5))
    C.box((0.6, -21.75, 26.0), (1.4, 0.1, 0.25), mat("th_hand", "#22252b", 0.5))
    C.cone((0, -26, 30.8), 5.8, 0.0, 7.0, roof, sides=4, rot=math.pi / 4)
    C.build()

    # the square: flower beds, trees, benches, lamp posts, flagpoles
    D = Batch("th_square")
    leaf, trunk = mat("th_leaf", "#4fa63a", 0.8), mat("th_trunk", "#6b4428", 0.85)
    for x in (-34, 34):
        for y in (-2, 16):
            D.box((x, y, 0.4), (8, 8, 0.8), mat("th_bed", "#8a6a46", 0.9))
            K._round_tree(D, x, y, 1.6, leaf, trunk, rng)
    for x in (-22, 22):                                                                 # benches facing in
        D.box((x, 20, 1.5), (6, 1.6, 0.3), mat("th_bench", "#7a4b2f", 0.6))
        D.box((x, 20.9, 2.6), (6, 0.3, 1.8), mat("th_bench", "#7a4b2f", 0.6))
        for bx in (-2.6, 2.6):
            D.box((x + bx, 20, 0.75), (0.3, 1.4, 1.5), mat("th_iron", "#2b2d33", 0.5))
    for x, col in ((-18, "#2f5f9e"), (18, "#c1121f")):                                   # flagpoles
        D.box((x, -6, 0.3), (1.2, 1.2, 0.6), stone2)
        D.cone((x, -6, 0.6), 0.18, 0.12, 15.0, mat("th_pole", "#c9ccd2", 0.3, spec=0.7), sides=8)
        D.box((x + 2.3, -6, 13.6), (4.4, 0.1, 2.6), mat("th_flag_" + col[1:], col, 0.7))
        D.box((x + 2.3, -5.95, 13.6), (1.2, 0.1, 1.2), mat("th_flag_w", "#f6f3ea", 0.7))
    D.build()
    for i, (x, y) in enumerate(((-28, 8), (28, 8), (-28, 26), (28, 26))):
        T.street_lamp(x, y, -1 if y > 10 else 1, 100 + i, night)
    # shops along both sides of the square
    shop_cols = (("#f4a6b8", "#6b3f35"), ("#9ad1f5", "#3e4f6b"), ("#f7d774", "#4d4a57"), ("#a8e6a3", "#5c5c5c"))
    for i, x in enumerate((-58.0, 58.0)):
        for j, y in enumerate((-4.0, 22.0)):
            sid, rf = shop_cols[(i * 2 + j) % 4]
            Bh = Batch("th_shop_%d_%d" % (i, j))
            st = dict(siding=sid, roof=rf, door=T.DOORS[(i + j) % len(T.DOORS)], storeys=2, garage=0,
                      shutter=T.shade(sid, 0.6), w=22.0, d=18.0, chimney=False)
            T.house(Bh, x, y, 1, st, rng, night, lit_share=0.5 if night else 0.0)
            Bh.build()
    # across the road (behind the crowd): a row of shops facing the town hall, pines behind them
    far_cols = ("#f6b98a", "#c9b6f2", "#8fd3c7", "#f2f2ec", "#f4a6b8", "#f7d774")
    for i, x in enumerate((-75.0, -45.0, -15.0, 15.0, 45.0, 75.0)):
        sid = far_cols[i]
        Bh = Batch("th_far_%d" % i)
        st = dict(siding=sid, roof=T.ROOFS[i % len(T.ROOFS)], door=T.DOORS[i % len(T.DOORS)],
                  storeys=2 if i % 3 else 1, garage=0, shutter=T.shade(sid, 0.6), w=24.0, d=18.0)
        T.house(Bh, x, 52.0, -1, st, rng, night, lit_share=0.5 if night else 0.0)
        Bh.build()
    P = Batch("th_pines")
    for kk in range(40):
        S.lowpoly_pine(P, -160 + kk * 8 + rng.uniform(-2, 2), 86 + rng.uniform(0, 20), rng.uniform(2.6, 3.8),
                       leaf if kk % 2 else mat("th_leaf2", "#3f8f34", 0.8), trunk, rot=rng.uniform(0, 1))
    P.build()
    return {}


def _pediment(name, x0, x1, y0, y1, z0, h, material):
    """a triangular gable facing +y (front at y1)."""
    import bpy
    xm = (x0 + x1) / 2
    v = [(x0, y1, z0), (x1, y1, z0), (xm, y1, z0 + h), (x0, y0, z0), (x1, y0, z0), (xm, y0, z0 + h)]
    f = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (0, 2, 5, 3), (1, 4, 5, 2)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(material)
    S._link(bpy.data.objects.new(name, me))
