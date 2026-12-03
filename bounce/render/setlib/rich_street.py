"""rich_street: the richest street in town (Episode 007); metadata in rich_street.json.

The avenue runs along x (asphalt y -9..9, sidewalks 9.5..14.5 both sides, palm trees on both kerbs). On the far side
(-y) the LUXURY MOTORS dealership: a glass showroom x -26..26, its glass front at y -24 with a wide open entrance in
the middle (x -7..7) and a concrete driveway down to the road, the gold LUXURY MOTORS sign over the front, gold sports
cars shining inside. White mansions with columns stand beside it (far side x +-75) and across the avenue (near side,
fronts at y 34 facing -y, x -48 / 0 / 48) behind trimmed hedges. Luxury cars are parked far down the kerbs (|x| > 45),
so the near lane in front of the dealership (y ~5) is free for the hero car. Looks: day, golden, dusk.
"""
import math
import random

import bpy

import oxy_kit as K
import sets as S
import street_kit as T
from sets import Batch, mat, emit_mat, plane


def glass_mat(name, color="#bcd9ee", alpha=0.18):
    """see-through shop glass: a faint tint and reflections, the showroom visible behind it."""
    m = mat(name, color, 0.04, spec=0.9)
    try:
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Alpha"].default_value = alpha
        for attr, val in (("surface_render_method", "DITHERED"), ("blend_method", "HASHED")):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
    except StopIteration:
        pass
    return m


def palm(B, x, y, h, trunk, leaf, leaf2, rng):
    """a Roblox palm: a slightly leaning trunk of stacked blocks and a crown of long flat fronds."""
    lean = rng.uniform(-0.12, 0.12)
    n = int(h / 1.2)
    for i in range(n):
        z = 0.6 + i * 1.2
        B.box((x + lean * z, y, z), (1.1 - 0.012 * i, 1.1 - 0.012 * i, 1.25), trunk, yaw=(i * 17) % 90)
    top = (x + lean * h, y, h + 0.6)
    for j in range(8):
        a = j * 45 + rng.uniform(-8, 8)
        r = math.radians(a)
        for s, (dist, dz, w) in enumerate(((1.6, 0.1, 1.2), (3.3, -0.4, 1.0), (4.8, -1.2, 0.8))):
            B.box((top[0] + math.cos(r) * dist, top[1] + math.sin(r) * dist, top[2] + dz), (1.9, w, 0.22),
                  leaf if j % 2 else leaf2, yaw=a)
    B.box(top, (1.4, 1.4, 1.0), leaf2)


def mansion(B, x, y, facing, rng, night, siding, roof):
    T.house(B, x, y, facing, dict(siding=siding, roof=roof, door="#2b2d33", storeys=2, garage=0, w=40.0, d=26.0,
                                  shutter="#3c4048"), rng, night, lit_share=0.6 if night else 0.0)
    col = mat("rs_column", "#fbfaf6", 0.5)
    f = facing
    for cx in (-9.0, -3.0, 3.0, 9.0):                                        # a white portico with columns
        B.box((x + cx, y + f * 3.2, 5.6), (1.1, 1.1, 11.0), col)
    B.box((x, y + f * 3.2, 11.4), (22.0, 6.8, 0.8), col)
    B.box((x, y + f * 2.0, 0.35), (22.0, 5.0, 0.7), mat("rs_step", "#e9e4da", 0.7))


def build(rng, lk):
    rng = random.Random(707)
    night = bool(lk.get("night"))
    plane("rs_lawn", -900, -900, 900, 900, 0.0, S.grass_mat("rs_grass"))
    G = Batch("rs_ground")
    G.box((0, 0, 0.04), (900, 18.0, 0.08), S.asphalt_mat("rs_asphalt"))
    walk = S.concrete_mat("rs_walk", "#e6e1d8")
    for sgn in (-1, 1):
        G.box((0, sgn * 12.0, 0.18), (900, 5.0, 0.36), walk)
        G.box((0, sgn * 9.4, 0.22), (900, 0.4, 0.44), mat("rs_kerb", "#f4f1ea", 0.6))
    dash = mat("rs_dash", "#f4d03f", 0.5)
    for x in range(-300, 301, 12):
        G.box((x, 0, 0.09), (6.0, 0.35, 0.02), dash)
    G.box((0, -16.5, 0.12), (14.0, 15.0, 0.24), S.concrete_mat("rs_drive", "#d9d4cc"))    # dealership driveway
    hedge = mat("rs_hedge", "#2f7d3a", 0.9)
    for x0, x1 in ((-90, -54), (-42, -6), (6, 42), (54, 90)):                  # hedges in front of the mansions
        G.box(((x0 + x1) / 2, 17.0, 1.2), (x1 - x0, 2.0, 2.4), hedge)
    G.build()

    # LUXURY MOTORS: a glass showroom
    D = Batch("rs_dealer")
    dark = mat("rs_frame", "#16161c", 0.35, spec=0.7)
    glass = glass_mat("rs_glass")
    floor = mat("rs_showfloor", "#f3f1ec", 0.15, spec=0.9)
    D.box((0, -43.0, 0.3), (52.0, 38.0, 0.6), floor)
    D.box((0, -62.5, 8.0), (52.0, 1.0, 16.0), mat("rs_backwall", "#2a2a33", 0.6))
    for sx in (-1, 1):
        D.box((sx * 26.0, -43.0, 8.0), (1.0, 38.0, 16.0), mat("rs_sidewall", "#2a2a33", 0.6))
    D.box((0, -43.0, 16.3), (53.0, 39.0, 0.8), dark)                                # roof
    for x in range(-26, 27, 6):                                                     # front mullions
        if abs(x) < 7:
            continue
        D.box((x, -24.0, 8.0), (0.5, 0.6, 16.0), dark)
    for x0, x1 in ((-26.0, -7.0), (7.0, 26.0)):
        D.box(((x0 + x1) / 2, -24.0, 8.0), (x1 - x0, 0.2, 15.6), glass)
    D.box((0, -24.0, 12.6), (14.0, 0.2, 6.8), glass)                                # glass over the entrance
    D.box((0, -24.0, 9.0), (14.4, 0.7, 0.5), dark)
    D.box((0, -24.2, 15.8), (53.0, 1.0, 1.0), mat("rs_gold", "#e0b021", 0.3, spec=0.8))
    for x in (-18.0, 0.0, 18.0):                                                    # ceiling light panels
        D.box((x, -43.0, 15.8), (10.0, 18.0, 0.1), emit_mat("rs_ceiling", "#fff6e6", 2.5))
    D.build()
    K.picture("rs_motors", "p7_motors", 26.0, 6.0, (0.0, -23.4, 19.6), 0.0, emit=0.6)
    S_ = Batch("rs_signpost")
    S_.box((0, -23.9, 17.6), (27.0, 0.6, 7.0), dark)
    S_.build()
    import proplib as PL
    for (x, y, yaw, c) in ((-15.0, -40.0, 30.0, "#f2b705"), (15.0, -40.0, -30.0, "#c1121f"),
                           (0.0, -52.0, 0.0, "#111114")):
        r = PL.build("sports_car", opts={"color": c})
        r.location = (x, y, 0.6)
        r.rotation_euler = (0.0, 0.0, math.radians(yaw))
    for i, x in enumerate((-15.0, 15.0)):
        lt = bpy.data.lights.new("rs_show_%d" % i, "POINT")
        lt.energy = 2500.0
        lt.color = (1.0, 0.95, 0.85)
        lt.shadow_soft_size = 2.0
        ob = bpy.data.objects.new("rs_show_%d" % i, lt)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (x, -36.0, 12.0)

    # mansions, palms, lamps, parked luxury cars
    B = Batch("rs_houses")
    whites = ["#f7f4ec", "#f2ead8", "#eef0f4", "#f6efe2"]
    roofs = ["#3e4f6b", "#4d4a57", "#2f3a45"]
    for k, x in enumerate((-75.0, 75.0)):
        mansion(B, x, -40.0, 1, rng, night, whites[k], roofs[k % 3])
    for k, x in enumerate((-48.0, 0.0, 48.0)):
        mansion(B, x, 34.0, -1, rng, night, whites[(k + 2) % 4], roofs[(k + 1) % 3])
    B.build()
    P = Batch("rs_palms")
    trunk, leaf, leaf2 = mat("rs_trunk", "#8b6a45", 0.9), mat("rs_leaf", "#2e9e4f", 0.85), mat("rs_leaf2", "#24803f", 0.85)
    for sgn in (-1, 1):
        for x in range(-108, 109, 18):
            if sgn < 0 and abs(x) < 10:
                continue
            palm(P, x + (4 if sgn > 0 else 0), sgn * 15.6, rng.uniform(11, 14), trunk, leaf, leaf2, rng)
    P.build()
    for i, x in enumerate((-72.0, -36.0, 36.0, 72.0)):
        T.street_lamp(x, -10.6, 1, 700 + i, night)
        T.street_lamp(x + 18.0, 10.6, -1, 720 + i, night)
    for (x, y, c) in ((-62.0, 6.4, "#111114"), (-95.0, -6.4, "#f4f4f2"), (64.0, -6.4, "#1d3557"),
                      (100.0, -6.4, "#c1121f")):
        T.car(x, y, 0, c, kind="sedan", name="rs_car_%d" % int(x), night=night)
