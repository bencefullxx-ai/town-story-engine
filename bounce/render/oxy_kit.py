"""Episode 005 (Everyone Had 10 Minutes of Oxygen Left): the futuristic night city, shared by the sets oxy_city
(the avenue and the oxygen tower's plaza), oxy_roof (a rooftop above it) and oxy_gate (the skyline behind the
facility).

Lamps are "switchable" (render/sets.py update_effects): plan beat "lights" / "lamps" turn them off and on.
Groups: "street" = street lights, neon, adverts, the tower (the first blackout), "windows" = the buildings'
lit floors (they shut down one by one later). Emergency lights are inverted: they come ON when the power goes off.
"""
import math
import random

import bpy

import sets as S
from sets import Batch, mat, emit_mat

WIN_COLS = ["#ffd9a0", "#ffe7c2", "#bfe3ff", "#d6f0ff", "#ffcf8a", "#e8f4ff"]
NEON = ["#3ee8ff", "#ff3ec8", "#7c5cff", "#3ee8ff", "#ffb02e"]
_M = {}


def tag(objs, x, on, group="", invert=False, kind="emit"):
    """make objects switchable lamps (sets.update_effects)."""
    if not isinstance(objs, (list, tuple)):
        objs = [objs]
    for o in objs:
        if o is None:
            continue
        o["switch_lamp"] = 1
        o["lamp_x"] = float(x)
        o["lamp_on"] = float(on)
        o["lamp_kind"] = kind
        o["lamp_group"] = group
        if invert:
            o["lamp_invert"] = 1


def light(name, kind, loc, energy, color, size=0.5, rot=(0, 0, 0), shadow=True, spot=110.0, blend=0.5):
    lt = bpy.data.lights.new(name, kind)
    lt.energy = energy
    lt.color = S.hexcol(color)[:3] if isinstance(color, str) else color
    if kind == "SPOT":
        lt.spot_size = math.radians(spot)
        lt.spot_blend = blend
    if kind == "AREA":
        lt.size = size
    else:
        lt.shadow_soft_size = size
    try:
        lt.use_shadow = shadow
    except Exception:
        pass
    ob = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def picture(name, image, w, h, loc, yaw=0.0, emit=1.6):
    """a w x h picture facing +y turned by yaw (degrees), centre at loc (assets/generated/story/<image>.png)."""
    import proplib_ep001 as E1
    me = bpy.data.meshes.new("pic_" + name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [],
                   [(1, 0, 3, 2)])
    uv = me.uv_layers.new(name="UVMap")
    U = {0: (1.0, 0.0), 1: (0.0, 0.0), 2: (0.0, 1.0), 3: (1.0, 1.0)}
    for loop in me.loops:
        uv.data[loop.index].uv = U[loop.vertex_index]
    me.materials.append(E1.image_mat(image, emit))
    ob = bpy.data.objects.new("pic_" + name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    return ob


def _objs(r):
    return r if isinstance(r, list) else [r]


# ------------------------------------------------------------------ buildings
def tower(rng, idx, x, y, w, d, h, face_yaw=0.0, ads=None, neon=True, body=None, base_z=0.0, glass=None):
    """a futuristic tower: setback blocks, lit floors (own material: switchable "windows"), neon corner strips
    ("street"), a roof antenna with a red light; ads = [(image, side)] adverts on the face toward +y (side 0)."""
    body = body or mat("ox_body%d" % (idx % 5), ["#2a3346", "#323b52", "#262c3c", "#3a3f55", "#2d3a4a"][idx % 5], 0.45,
                       spec=0.6)
    glass = glass or mat("ox_glass", "#14223c", 0.12, spec=0.95)
    wc = WIN_COLS[idx % len(WIN_COLS)]
    wmat = emit_mat("ox_win_%d" % idx, wc, 1.5)
    wmat["no_haze"] = False
    B = Batch("ox_tw_%d" % idx)
    Wn = Batch("ox_twin_%d" % idx)
    Nn = Batch("ox_tneon_%d" % idx)
    levels = [(w, d, h * rng.uniform(0.55, 0.7))]
    if h > 45:
        levels.append((w * 0.78, d * 0.78, h * rng.uniform(0.2, 0.28)))
    if h > 80:
        levels.append((w * 0.5, d * 0.5, h * 0.12))
    z0 = base_z
    for (lw, ld, lh) in levels:
        B.box((x, y, z0 + lh / 2), (lw, ld, lh), body)
        B.box((x, y, z0 + lh / 2), (lw * 0.94, ld + 0.05, lh * 0.98), glass)          # glass skin front / back
        B.box((x, y, z0 + lh / 2), (lw + 0.05, ld * 0.94, lh * 0.98), glass)
        z = z0 + 3.0
        while z < z0 + lh - 1.5:
            if rng.random() < 0.8:
                Wn.box((x, y, z), (lw * 0.9, ld + 0.14, 1.0), wmat)
                Wn.box((x, y, z), (lw + 0.14, ld * 0.9, 1.0), wmat)
            z += 2.8
        mull = mat("ox_mull", "#1a2132", 0.5)                           # window frames: rows of panes, not stripes
        n = max(2, int(lw / 2.4))
        for i in range(n + 1):
            xx = x - lw * 0.45 + lw * 0.9 * i / n
            B.box((xx, y, z0 + lh / 2), (0.45, ld + 0.3, lh * 0.97), mull)
        n = max(2, int(ld / 2.4))
        for i in range(n + 1):
            yy = y - ld * 0.45 + ld * 0.9 * i / n
            B.box((x, yy, z0 + lh / 2), (lw + 0.3, 0.45, lh * 0.97), mull)
        if neon:
            nm = emit_mat("ox_neon_%d" % (idx % len(NEON)), NEON[idx % len(NEON)], 6.0)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    Nn.box((x + sx * lw / 2, y + sy * ld / 2, z0 + lh / 2), (0.35, 0.35, lh), nm)
            Nn.box((x, y + ld / 2 + 0.1, z0 + lh - 0.3), (lw, 0.3, 0.3), nm)
        z0 += lh
    B.box((x, y, z0 + 4.0), (0.4, 0.4, 8.0), mat("ox_ant", "#9aa3b5", 0.4))
    B.build()
    tag(_objs(Wn.build()), x, 1.5, "windows")
    if neon:
        tag(_objs(Nn.build()), x, 6.0, "street")
    if "red" not in _M:
        _M["red"] = emit_mat("ox_red", "#ff2a2a", 8.0)
    beacon = S.box("ox_beacon_%d" % idx, (x, y, z0 + 8.2), (0.7, 0.7, 0.7), _M["red"], bevel=0)
    tag(beacon, x, 8.0, "street")
    for k, (image, side) in enumerate(ads or []):
        aw, ah = min(w * 0.7, 11.0), min(w * 0.7, 11.0) * 1.55
        az = base_z + rng.uniform(14, max(16, min(h * 0.5, 34)))
        yaw = face_yaw
        a = math.radians(yaw)
        off = (d / 2 + 0.25)
        p = picture("ad_%d_%d" % (idx, k), image, aw, ah, (x - math.sin(a) * off, y + math.cos(a) * off, az), yaw,
                    emit=2.0)
        tag(p, x, 2.0, "street", kind="emit")
    return z0


def streetlight(idx, x, y, facing, h=14.0, shadow=False):
    """a futuristic street light: a slim pole, an arm over the road, a long glowing bar, a spot light down."""
    pole = mat("ox_pole", "#4a5263", 0.35, spec=0.7)
    B = Batch("ox_sl_%d" % idx)
    B.box((x, y, h / 2), (0.5, 0.5, h), pole)
    B.box((x, y + facing * 2.5, h), (0.35, 5.0, 0.35), pole)
    B.build()
    bar = S.box("ox_slbar_%d" % idx, (x, y + facing * 4.4, h - 0.3), (0.5, 2.6, 0.18),
                emit_mat("ox_slglow", "#d9f2ff", 10.0), bevel=0)
    tag(bar, x, 10.0, "street")
    L = light("ox_sl_%d" % idx, "SPOT", (x, y + facing * 4.4, h - 0.6), 1800.0, "#cfe9ff", 0.6, shadow=shadow,
              spot=120.0, blend=0.6)
    tag(L, x, 1800.0, "street", kind="light")


# ------------------------------------------------------------------ the city
def ground(oz=0.0):
    G = Batch("ox_ground")
    G.box((0, 0, oz - 0.6), (2400, 2400, 1.0), S.asphalt_mat("ox_asphalt"))
    G.build()


def avenue(rng, oz=0.0, x0=-260, x1=260, plaza=(-36, 36)):
    """the main avenue along x: road (y -9..9), raised sidewalks (9..16 and -16..-9), lane marks, glowing kerbs,
    a zebra crossing at x 0, planters with trees, street lights both sides."""
    side = S.concrete_mat("ox_side", "#8d93a3")
    B = Batch("ox_avenue")
    L = (x1 - x0)
    for sg in (-1, 1):
        B.box(((x0 + x1) / 2, sg * 12.5, oz + 0.15), (L, 7.0, 0.3), side)
        B.box(((x0 + x1) / 2, sg * 9.1, oz + 0.2), (L, 0.4, 0.4), mat("ox_kerb", "#6b7180", 0.6))
    white = mat("ox_mark", "#e8edf5", 0.6)
    x = x0
    while x < x1:
        B.box((x, 0, oz + 0.02), (5.0, 0.35, 0.04), white)
        x += 10.0
    for k in range(-6, 7):
        B.box((k * 1.4, 0, oz + 0.02), (0.8, 16.0, 0.04), white)                    # zebra at x 0
    B.build()
    K = Batch("ox_kerbglow")
    kg = emit_mat("ox_kerbglow", "#3ee8ff", 3.0)
    for sg in (-1, 1):
        K.box(((x0 + x1) / 2, sg * 8.75, oz + 0.05), (L, 0.18, 0.08), kg)
    tag(_objs(K.build()), 0.0, 3.0, "street")
    T = Batch("ox_planters")
    leaf, trunk = mat("ox_leaf", "#2f6b4f", 0.9), mat("ox_trunk", "#5a3d2a", 0.9)
    pl = mat("ox_planter", "#3a4152", 0.5)
    for sg in (-1, 1):
        x = x0 + 18
        while x < x1 - 10:
            if not (-8 < x < 8):
                T.box((x, sg * 14.6, oz + 0.8), (3.0, 3.0, 1.0), pl)
                S.lowpoly_pine(T, x, sg * 14.6, rng.uniform(1.2, 1.6), leaf, trunk, rot=rng.uniform(0, 1))
            x += 26.0
    T.build()
    for i, x in enumerate(range(int(x0) + 6, int(x1), 30)):
        for sg in (-1, 1):
            streetlight(i * 2 + (sg > 0), x + (8 if sg > 0 else 0), sg * 10.2, -sg, shadow=abs(x) < 45)
    red = emit_mat("ox_emerg", "#ff1a1a", 9.0)
    for i, x in enumerate(range(int(x0) + 21, int(x1), 60)):            # emergency beacons: ON in the blackout
        for sg in (-1, 1):
            xx = x + (8 if sg > 0 else 0)
            b = S.box("ox_emerg_%d_%d" % (i, sg), (xx, sg * 10.2, 6.2), (0.9, 0.9, 0.9), red, bevel=0)
            tag(b, xx, 9.0, "street", invert=True)
            L = light("ox_emerg_%d_%d" % (i, sg), "POINT", (xx, sg * 9.0, 6.0), 1400.0, "#ff2a1a", 0.8,
                      shadow=abs(xx) < 70)
            tag(L, xx, 1400.0, "street", invert=True, kind="light")


def blocks(rng, oz=0.0, x0=-250, x1=250, plaza=(-36, 36), front=True, idx0=0):
    """towers along both sides of the avenue (the back side y < -18 leaves the plaza open)."""
    ads = ["ox_ad1", "ox_ad2", "ox_ad3"]
    idx = idx0
    x = x0
    while x < x1:
        w = rng.uniform(16, 24)
        if not (plaza[0] - w / 2 < x < plaza[1] + w / 2):
            h = rng.uniform(30, 115) if abs(x) > 60 else rng.uniform(45, 90)
            d = rng.uniform(16, 26)
            tower(rng, idx, x, -20 - d / 2, w, d, h, 0.0,
                  ads=[(ads[idx % 3], 0)] if rng.random() < 0.45 else None, base_z=oz)
            idx += 1
        x += w + rng.uniform(4, 9)
    if front:
        x = x0 + 7
        while x < x1:
            w = rng.uniform(16, 24)
            h = rng.uniform(26, 80)
            d = rng.uniform(16, 24)
            tower(rng, idx, x, 44 + d / 2, w, d, h, 180.0,
                  ads=[(ads[idx % 3], 0)] if rng.random() < 0.3 else None, base_z=oz)
            idx += 1
            x += w + rng.uniform(5, 10)
    return idx


def skyline(rng, oz=0.0, r0=230.0, r1=420.0, n=150, sectors=16, idx0=500, cx=0.0, cy=0.0):
    """the far city all round: towers with lit floors (switchable "windows", one material per sector so the
    blackout runs across the city), red roof lights."""
    body = mat("ox_far", "#1c2436", 0.5)
    groups = {}
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.01, 0.01)
        r = rng.uniform(r0, r1)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        h = rng.uniform(40, 170) if rng.random() < 0.7 else rng.uniform(20, 60)
        w, d = rng.uniform(14, 26), rng.uniform(14, 26)
        sec = int((a % (2 * math.pi)) / (2 * math.pi) * sectors)
        if sec not in groups:
            wm = emit_mat("ox_farwin_%d" % sec, WIN_COLS[sec % len(WIN_COLS)], 1.8)
            wm["no_haze"] = False
            groups[sec] = (Batch("ox_far_%d" % sec), Batch("ox_farwin_%d" % sec), wm)
        B, Wn, wmat = groups[sec]
        B.box((x, y, oz + h / 2), (w, d, h), body)
        z = oz + 3.0
        while z < oz + h - 2:
            if rng.random() < 0.8:
                Wn.box((x, y, z), (w + 0.12, d + 0.12, 1.0), wmat)
            z += 3.2
        if h > 90:
            B.box((x, y, oz + h + 3), (0.5, 0.5, 6), body)
    for sec, (B, Wn, _) in groups.items():
        B.build()
        a = 2 * math.pi * (sec + 0.5) / sectors
        tag(_objs(Wn.build()), cx + 300 * math.cos(a), 1.8, "windows")


def city(rng, oz=0.0, front=True):
    """the whole night city around the origin (the avenue along x at y 0, the plaza at x -36..36, y < -16)."""
    ground(oz)
    avenue(rng, oz)
    idx = blocks(rng, oz, front=front)
    skyline(rng, oz, idx0=idx)
