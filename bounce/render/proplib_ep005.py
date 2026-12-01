"""Episode 005 story props (Everyone Had 10 Minutes of Oxygen Left), registered into proplib.BUILDERS on import.

Front = +y (the camera side), base at z = 0, 1 unit = 1 stud. Sizes are in core/propinfo.py.

    oxy_tower      the city's oxygen machine: a 90-stud column with glowing cyan rings (switchable lamp group
                   "street": dark in the blackout), eight turbine fans that spin, big pipes into the ground and a
                   screen on its base (opts images [...]; anim "screen" [[t, i]]). anim "fans" [[t, speed]]:
                   the fans change speed (1 = normal, 0 = stopped) over ~1.6 s; opts off=True: still from the start
    city_screen    a giant screen on a building (opts images [...], w, h); anim "screen" [[t, i]], "glow" [[t, "#hex",
                   energy]] (the light it throws on the street), "blink" [[t0, t1]] (flashes on / off)
    city_car       a car (opts color, night) along x; moves with the prop "path"; anim "crash" [[t, spin, tilt]]: the
                   body jolts, spins `spin` degrees and rocks `tilt` degrees at t (it keeps sliding on its path)
    phone_hand     Daniel's phone (hand) with the UNKNOWN NUMBER message glowing
    grate_shadow   a wall grate (opts w, h) with something dark and huge sliding past behind it; anim "slide"
                   [[t0, t1]] (left to right), "bang" [t] (the grate shakes, dust)
    restart_console the main chamber's console: a monitor (opts images [...]; anim "screen" [[t, i]]), switches,
                   the big red EMERGENCY RESTART button under a glass cover; anim "open" [t] (the cover flips up),
                   "press" [t] (the button goes down), "alarm" [[t0, t1]] (the red lamp on top flashes)
    power_lever    the MAIN POWER lever on its plate, pulled down to OFF, the lock broken on the floor
    creature       the thing under the city: a mountain of dark breathing flesh with glowing veins, hoses plugged
                   into it, one gigantic eye. anim "open" [[t, dur]] (the lids open; [t] = 0.9 s), "close" [t],
                   "look" [[t, yaw, pitch]] (the eye turns, degrees), "glow" [[t, x]] (iris brightness, 1 = normal),
                   "shake" [[t0, t1, amp]] (the whole mass trembles), "stir" [[t0, t1]] (it starts to move: heaves,
                   veins flare); opts open (0..1 at the start), breathe (1 = slow breathing, 0 = still)
    steam          white steam puffs rising and fading all the time (opts s)
    tower_beam     a pale beam of light (volumetric look: soft additive cone) for searchlights / shafts (opts r, h,
                   color)
"""
import math
import random

import bmesh
import bpy

import proplib as PL
import proplib_ep001 as E1
import sets as S


def _fcurves(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out += list(bag.fcurves)
    return out


def _cycle(ob, keys, path="location"):
    for f, v in keys:
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=f)
    for fc in _fcurves(ob):
        if fc.data_path == path:
            fc.modifiers.new("CYCLES")


def _empty(k, name, loc, rot=(0, 0, 0), parent=None, part=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.parent = parent or k.root
    e.location = loc
    e.rotation_euler = tuple(math.radians(a) for a in rot)
    if part:
        e["part"] = part
    return e


def _reparent(ob, parent, loc):
    ob.parent = parent
    ob.location = loc
    return ob


def _light(k, name, kind, loc, energy, color, size=0.5, rot=(0, 0, 0), part=None, spot=60.0, parent=None):
    lt = bpy.data.lights.new(name, kind)
    lt.energy = energy
    lt.color = S.hexcol(color)[:3] if isinstance(color, str) else color
    if kind == "AREA":
        lt.size = size
    else:
        lt.shadow_soft_size = size
    if kind == "SPOT":
        lt.spot_size = math.radians(spot)
        lt.spot_blend = 0.6
    lo = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = parent or k.root
    lo.location = loc
    lo.rotation_euler = tuple(math.radians(a) for a in rot)
    if part:
        lo["part"] = part
    return lo


def _own_emit(ob, name, color, strength):
    """give a part its own emission material (so it can be switched / keyed alone)."""
    m = S.emit_mat(name, color, strength)
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return m


def _lamp(objs, x, on, group="", invert=False, kind="emit"):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        o["switch_lamp"] = 1
        o["lamp_x"] = float(x)
        o["lamp_on"] = float(on)
        o["lamp_kind"] = kind
        o["lamp_group"] = group
        if invert:
            o["lamp_invert"] = 1


def _hemi(k, r, loc, color, upper=True, rough=0.55, name="lid"):
    """a half sphere (a lid): the upper (z > 0) or lower half."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=r)
    kill = [v for v in bm.verts if (v.co.z < -1e-4 if upper else v.co.z > 1e-4)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    return k._ob(bm, color, loc, (0, 0, 0), rough, 0.0, 0.0, True)


# ------------------------------------------------------------------ the oxygen tower
def oxy_tower(k, images=("ox_logo",), off=False):
    metal, dark = "#3b4357", "#232838"
    k.cyl(13.0, 4.0, (0, 0, 2.0), dark, sides=40, rough=0.45)
    k.cyl(11.5, 3.0, (0, 0, 5.5), metal, sides=40, rough=0.4)
    k.cyl(7.5, 80.0, (0, 0, 47.0), metal, sides=36, rough=0.35, bevel=0.0)
    k.cyl(7.9, 4.0, (0, 0, 88.0), dark, sides=36)
    k.cyl(4.0, 10.0, (0, 0, 95.0), metal, r2=1.2, sides=24)
    rings = []
    for z in (14, 26, 38, 52, 66, 78):
        rings.append(k.torus(8.2, 0.55, (0, 0, z), "#3ee8ff", emit=7.0))
    for i, rg in enumerate(rings):
        _own_emit(rg, "oxt_ring_%d" % i, "#3ee8ff", 7.0)
        _lamp(rg, 0.0, 7.0, "street")
    tip = k.sphere(1.3, (0, 0, 100.8), "#ff2a2a", emit=10.0)
    _own_emit(tip, "oxt_tip", "#ff2a2a", 10.0)
    _lamp(tip, 0.0, 10.0, "street")
    for i in range(8):                                                     # pipes into the ground
        a = 2 * math.pi * (i + 0.5) / 8
        x, y = 9.6 * math.cos(a), 9.6 * math.sin(a)
        k.cyl(1.4, 30.0, (x, y, 15.0), "#59627a", sides=16, rough=0.35)
        k.cyl(1.7, 1.0, (x, y, 8.0), dark, sides=16)
        k.cyl(1.7, 1.0, (x, y, 22.0), dark, sides=16)
    fan_specs = [(40.0, 6.2), (64.0, 4.6)]
    for zi, (z, R) in enumerate(fan_specs):
        for j in range(4):
            yaw = 90 * j
            a = math.radians(yaw)
            ox, oy = -math.sin(a) * (7.5 + 2.2), math.cos(a) * (7.5 + 2.2)
            mount = _empty(k, "oxt_mount", (ox, oy, z), (-90, 0, yaw))           # local z = outward
            hous = k.torus(R, 0.75, (0, 0, 0), dark)
            _reparent(hous, mount, (0, 0, 0))
            back = k.cyl(R, 1.0, (0, 0, 0), "#161a26", sides=32)
            _reparent(back, mount, (0, 0, -1.2))
            spin = _empty(k, "oxt_fan", (0, 0, 0), parent=mount, part="fan")
            hub = k.cyl(R * 0.2, 1.2, (0, 0, 0), "#9aa3b5", sides=20)
            _reparent(hub, spin, (0, 0, 0.2))
            for b in range(6):
                bb = math.radians(60 * b)
                bl = k.box((R * 0.85, R * 0.26, 0.18), (0, 0, 0), "#aeb6c8", rot=(18, 0, 60 * b), bevel=0.06)
                _reparent(bl, spin, (math.cos(bb) * R * 0.5, math.sin(bb) * R * 0.5, 0.2))
            glow = k.cyl(R * 0.95, 0.1, (0, 0, 0), "#3ee8ff", sides=32, emit=1.2)
            _own_emit(glow, "oxt_fanglow_%d_%d" % (zi, j), "#3ee8ff", 1.2)
            _reparent(glow, mount, (0, 0, -0.65))
            _lamp(glow, 0.0, 1.2, "street")
            spin["spin"] = 300.0 if zi == 0 else 360.0
            if not off:
                _spin_keys(spin, [(0.0, 1.0)], 30)
    for z, e in ((20.0, 6000.0), (58.0, 6000.0)):
        L = _light(k, "oxt_core", "POINT", (0, 12.0, z), e, "#5fe8ff", 3.0)
        _lamp(L, 0.0, e, "street", kind="light")
    for i, im in enumerate(images):                                        # the screen on the base
        pl = E1.image_plane(k, im, 9.6, 5.4, (0, 11.9 + 0.01 * i, 10.0), emit=1.6)
        pl["part"] = "screen_%d" % i
        pl.hide_render = i != 0
    k.box((10.4, 1.0, 6.2), (0, 11.4, 10.0), dark, bevel=0.1)


def _spin_keys(spin, speeds, fps, T=30.0):
    """the fan's rotation over 0..T s from piecewise speeds [(t, factor)] (factor x its "spin" deg/s), eased
    changes over 1.6 s (a stopping machine winds down)."""
    w0 = float(spin.get("spin", 300.0))
    speeds = sorted(speeds)
    step = 2
    ang = 0.0
    n = int(T * fps)
    for fr in range(0, n + 1, step):
        t = fr / fps
        cur = speeds[0][1]
        for j, (ts, v) in enumerate(speeds):
            if t >= ts:
                prev = speeds[j - 1][1] if j > 0 else v
                u = min(1.0, (t - ts) / 1.6)
                u = 1 - (1 - u) ** 2
                cur = prev + (v - prev) * u
        spin.rotation_euler = (0, 0, math.radians(ang))
        spin.keyframe_insert("rotation_euler", index=2, frame=fr + 1)
        ang += w0 * cur * step / fps


# ------------------------------------------------------------------ screens, cars, phone
def city_screen(k, images=("ox_logo",), w=24.0, h=13.5, glow="#7fe6ff", energy=3000.0, pole=0.0):
    k.box((w + 1.2, 1.0, h + 1.2), (0, -0.5, h / 2), "#111522", bevel=0.15)
    if pole > 0:                                                         # stands on two pylons (its base at z 0)
        for sx in (-w / 3, w / 3):
            k.box((1.2, 1.2, pole), (sx, -1.0, -pole / 2), "#2a3040", bevel=0.08)
    for i, im in enumerate(images):
        pl = E1.image_plane(k, im, w, h, (0, 0.06 + 0.01 * i, h / 2), emit=1.8)
        pl["part"] = "screen_%d" % i
        pl.hide_render = i != 0
    L = _light(k, "screen_glow", "AREA", (0, 3.0, h / 2), energy, glow, size=w * 0.8, rot=(90, 0, 0),
               part="screen_light")
    L.data.shape = "RECTANGLE"
    L.data.size_y = h * 0.8


def city_car(k, color="#d94141", night=True, kind="sedan"):
    import street_kit as T
    body = _empty(k, "car_body", (0, 0, 0), part="car_body")
    before = set(bpy.data.objects)
    T.car(0.0, 0.0, 0, color, kind=kind, name=k.name, night=night)
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not k.root and ob is not body:
            ob.parent = body
    if night:
        _light(k, "car_head", "SPOT", (8.0, 0, 2.4), 2500.0, "#fff3d6", 0.3, rot=(0, -90, 0), spot=70.0,
               parent=body)


def phone_hand(k):
    k.box((0.5, 0.08, 0.95), (0, 0, 0), "#16171b", rough=0.3, bevel=0.06)
    E1.image_plane(k, "ox_phone", 0.44, 0.8, (0, 0.05, 0), emit=2.2)
    _light(k, "phone_glow", "POINT", (0, 0.6, 0), 60.0, "#dfe8ff", 0.3)


# ------------------------------------------------------------------ underground
def grate_shadow(k, w=8.0, h=6.0):
    k.box((w + 1.0, 1.2, h + 1.0), (0, -0.4, h / 2 + 0.5), "#2a2f38", bevel=0.1)
    k.box((w, 0.4, h), (0, -2.6, h / 2 + 0.5), "#050607", bevel=0.0)                    # the dark behind
    for i in range(int(w / 0.7) + 1):
        x = -w / 2 + i * 0.7
        k.box((0.16, 0.2, h), (x, 0.1, h / 2 + 0.5), "#5b6372", rough=0.4, bevel=0.0)
    for z in (0.9, h / 2 + 0.5, h + 0.1):
        k.box((w, 0.25, 0.22), (0, 0.15, z), "#5b6372", rough=0.4, bevel=0.0)
    lt = _light(k, "grate_back", "POINT", (0, -2.0, h * 0.6), 80.0, "#ff3020", 1.5)
    limb = _empty(k, "limb", (-w * 1.6, -1.4, h / 2 + 0.5), part="limb")
    rs = random.Random(5)
    for j in range(9):
        r = 1.6 - 0.1 * j + rs.uniform(-0.1, 0.1)
        s = k.sphere(r, (0, 0, 0), "#1a1216", scale=(1.3, 0.8, 1.0), rough=0.35)
        _reparent(s, limb, (-j * 1.5, 0, 0.6 * math.sin(j * 0.9)))
        if j % 2 == 0:
            v = k.sphere(r * 0.3, (0, 0, 0), "#ff2a40", rough=0.3, emit=2.5)
            _reparent(v, limb, (-j * 1.5, 0.5, 0.4 * math.sin(j * 0.9) + r * 0.6))


def restart_console(k, images=("ox_t1",)):
    steel, dark = "#4b5263", "#1b1f2a"
    k.box((9.0, 3.2, 3.6), (0, 0, 1.8), dark, bevel=0.12)
    k.box((9.0, 3.4, 0.5), (0, 0.4, 3.9), steel, rot=(-24, 0, 0), bevel=0.1)
    rs = random.Random(3)
    for i in range(14):
        x = -4.0 + (i % 7) * 0.9
        y = -0.4 + (i // 7) * 1.1
        c = rs.choice(["#22c55e", "#ef4444", "#f59e0b", "#3ee8ff"])
        b = k.box((0.36, 0.36, 0.16), (x, y + 0.6, 4.25 - (y + 0.6) * 0.45), c, rot=(-24, 0, 0), emit=1.5, bevel=0.03)
    for i in range(3):                                                    # switches
        k.box((0.22, 0.22, 0.9), (2.2 + i * 0.6, 0.6, 4.6), "#c9ced8", rot=(-34, 0, 0), bevel=0.04)
    k.cyl(1.25, 0.5, (2.9, -0.3, 4.15), "#2a2f3a", rot=(-24, 0, 0))       # button base
    btn = k.cyl(0.95, 0.7, (0, 0, 0), "#ff1a1a", rot=(0, 0, 0), emit=2.2)
    _own_emit(btn, "console_btn", "#ff2a2a", 2.4)
    bmount = _empty(k, "btn_mount", (2.9, -0.3, 4.15), (-24, 0, 0))
    bpress = _empty(k, "btn_press", (0, 0, 0), parent=bmount, part="button")
    _reparent(btn, bpress, (0, 0, 0.55))
    hinge = _empty(k, "cover_hinge", (0, -1.3, 0.3), parent=bmount, part="cover")
    cov = k.box((2.7, 2.7, 1.6), (0, 0, 0), "#bfe6ff", rough=0.05, bevel=0.08)
    cov.data.materials.clear()
    gm = S.mat("console_glass", "#bfe6ff", 0.05, spec=1.0)
    try:
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Alpha"].default_value = 0.35
        gm.surface_render_method = "BLENDED"
    except Exception:
        pass
    cov.data.materials.append(gm)
    _reparent(cov, hinge, (0, 1.3, 0.55))
    E1.image_plane(k, "ox_hazard", 8.6, 0.6, (0, 1.62, 3.0), emit=0.4)
    k.box((0.5, 0.5, 4.5), (-2.5, -1.4, 6.0), steel, bevel=0.06)                       # the monitor on an arm
    k.box((6.8, 0.5, 4.1), (-2.5, -1.0, 9.6), dark, bevel=0.12)
    for i, im in enumerate(images):
        pl = E1.image_plane(k, im, 6.2, 3.5, (-2.5, -0.72 + 0.01 * i, 9.6), emit=1.8)
        pl["part"] = "screen_%d" % i
        pl.hide_render = i != 0
    lamp = k.cyl(0.45, 0.8, (3.9, -1.2, 4.6), "#ff2a2a", emit=0.3)
    _own_emit(lamp, "console_alarm", "#ff2a2a", 0.3)
    lamp["part"] = "alarm"
    L = _light(k, "console_alarm_light", "POINT", (3.9, -0.6, 5.4), 0.0, "#ff2020", 1.0, part="alarm_light")
    _light(k, "console_fill", "POINT", (-2.5, 2.0, 9.6), 250.0, "#ffd0d0", 2.0, part="screen_light")


def power_lever(k):
    k.box((3.4, 1.2, 7.6), (0, 0, 3.8), "#2a2f38", bevel=0.1)
    E1.image_plane(k, "ox_sign_power", 3.0, 3.75, (0, 0.62, 5.1), emit=0.5)
    piv = _empty(k, "lever_pivot", (1.9, 0.6, 5.0), (0, 0, 0), part="lever")
    piv.rotation_euler = (math.radians(130), 0, 0)                                    # pulled down: OFF
    arm = k.box((0.3, 0.3, 3.0), (0, 0, 0), "#c9ced8", bevel=0.06)
    _reparent(arm, piv, (0, 0, 1.5))
    knob = k.sphere(0.45, (0, 0, 0), "#ff2a2a", rough=0.3)
    _reparent(knob, piv, (0, 0, 3.1))
    k.box((0.9, 0.5, 0.7), (-0.8, 2.6, 0.35), "#8b8f98", rot=(0, 0, 30), bevel=0.08)      # the broken lock
    k.torus(0.4, 0.09, (-0.4, 2.4, 0.2), "#8b8f98", rot=(90, 0, 10))
    k.box((3.4, 0.08, 0.12), (0, 0.35, 0.8), "#ff2a2a", emit=0.6, bevel=0.0)


def creature(k, open=0.0, breathe=1.0):
    """the thing under the city (local front = +y, the eye high up at (0, 4, 54): over the engine)."""
    rs = random.Random(9)
    flesh = ["#2a1d2b", "#33222f", "#251a26", "#3a2534"]
    mass = _empty(k, "mass", (0, 0, 0), part="mass")
    blobs = []
    for i in range(70):                                                     # the mountain of flesh
        a = rs.uniform(-1.0, 1.0)
        x = a * 44.0
        z = rs.uniform(4.0, 62.0) * (1.0 - 0.5 * abs(a))
        y = rs.uniform(-14.0, -2.0) - 0.15 * z
        r = rs.uniform(6.0, 12.0)
        s = k.sphere(r, (0, 0, 0), rs.choice(flesh), scale=(rs.uniform(1.0, 1.6), 0.8, rs.uniform(0.7, 1.1)),
                     rough=0.32)
        _reparent(s, mass, (x, y, z))
        blobs.append(s)
    veins = []
    for i in range(16):                                                     # glowing veins (dim, organic)
        x = rs.uniform(-34, 34)
        z = rs.uniform(6, 56) * (1.0 - 0.4 * abs(x) / 40)
        v = k.cyl(0.22, rs.uniform(4, 9), (0, 0, 0), "#ff2a40", r2=0.08, rot=(rs.uniform(-70, 70), 0,
                  rs.uniform(-40, 40)), emit=0.8, sides=8)
        _reparent(v, mass, (x, rs.uniform(1.0, 4.0) - 0.1 * z, z))
        veins.append(v)
    vm = S.emit_mat("creature_vein", "#c4122e", 0.9)
    for v in veins:
        v.data.materials.clear()
        v.data.materials.append(vm)
        v["part"] = "vein"
    for i in range(7):                                                      # hoses plugged into it (toward +y)
        x = -24 + i * 8
        z = 6 + (i % 3) * 5
        k.cyl(1.3, 26.0, (x * 0.9, 12.0, z), "#3d4456", rot=(90, 0, rs.uniform(-8, 8)), sides=14, rough=0.4)
        k.cyl(2.0, 1.4, (x * 0.9, 0.6, z), "#22262f", rot=(90, 0, 0), sides=14)
    eye = _empty(k, "eye_root", (0, 4.0, 54.0), part="eye")
    sock = k.sphere(8.2, (0, 0, 0), "#3a2534", scale=(1.25, 0.55, 1.0), rough=0.3)          # the socket ridge
    _reparent(sock, eye, (0, -1.6, 0))
    ball = _empty(k, "eyeball", (0, 0, 0), parent=eye, part="eyeball")
    eb = k.sphere(6.0, (0, 0, 0), "#8a7d5a", rough=0.15)
    _reparent(eb, ball, (0, 0, 0))
    iris = k.sphere(3.9, (0, 0, 0), "#d6e21a", scale=(1.0, 0.22, 1.0), emit=1.0)
    im = S.emit_mat("creature_iris", "#d6e21a", 1.0)
    iris.data.materials.clear()
    iris.data.materials.append(im)
    iris["part"] = "iris"
    _reparent(iris, ball, (0, 5.35, 0))
    ring = k.sphere(2.4, (0, 0, 0), "#ff7a10", scale=(1.0, 0.22, 1.0), emit=1.6)
    rm = S.emit_mat("creature_iris_in", "#ff7a10", 2.2)
    ring.data.materials.clear()
    ring.data.materials.append(rm)
    _reparent(ring, ball, (0, 5.78, 0))
    pup = k.sphere(1.0, (0, 0, 0), "#020101", scale=(0.95, 0.3, 3.4), rough=0.2)
    pup["part"] = "pupil"
    _reparent(pup, ball, (0, 6.1, 0))
    gl = k.sphere(6.25, (0, 0, 0), "#ffffff", rough=0.02)                                    # wet cornea gloss
    gm = S.mat("creature_cornea", "#ffffff", 0.02, spec=1.0)
    try:
        b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Alpha"].default_value = 0.12
        gm.surface_render_method = "BLENDED"
    except Exception:
        pass
    gl.data.materials.clear()
    gl.data.materials.append(gm)
    _reparent(gl, ball, (0, 0, 0))
    up = _empty(k, "lid_up", (0, 0, 0), parent=eye, part="lid_up")
    lo = _empty(k, "lid_lo", (0, 0, 0), parent=eye, part="lid_lo")
    lu = _hemi(k, 7.5, (0, 0, 0), "#3a2534", upper=True)
    _reparent(lu, up, (0, 0, 0))
    ll = _hemi(k, 7.4, (0, 0, 0), "#33222f", upper=False)
    _reparent(ll, lo, (0, 0, 0))
    _set_lids(up, lo, open)
    _light(k, "flesh_key", "POINT", (-22.0, 16.0, 18.0), 7000.0, "#c04a7a", 6.0)          # shows the hoses + flesh
    _light(k, "flesh_key2", "POINT", (24.0, 12.0, 30.0), 6000.0, "#7a4ad0", 6.0)
    L = _light(k, "eye_light", "POINT", (0, 16.0, 52.0), 0.0, "#d6e21a", 4.0, part="eye_light")
    L.data.energy = 5000.0 * open
    L["on"] = 5000.0
    if breathe:                                                             # slow breathing, ~4.2 s a breath
        P = 126
        _cycle(mass, [(1, (1.0, 1.0, 1.0)), (1 + P // 2, (1.03, 1.05, 1.045)), (1 + P, (1.0, 1.0, 1.0))], "scale")


def _set_lids(up, lo, u, frame=None):
    """u = 0 closed .. 1 wide open."""
    up.rotation_euler = (math.radians(78.0 * u), 0, 0)
    lo.rotation_euler = (math.radians(-52.0 * u), 0, 0)
    if frame is not None:
        up.keyframe_insert("rotation_euler", index=0, frame=frame)
        lo.keyframe_insert("rotation_euler", index=0, frame=frame)


def steam(k, s=1.0, n=8, rise=12.0):
    m = S.emit_mat("ep5_steam", "#d8e2ea", 0.6, alpha=0.35)
    rs = random.Random(12)
    P = 60
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.9 * s)
        ob = bpy.context.object
        bpy.ops.object.shade_smooth()
        ob.data.materials.append(m)
        ob.parent = k.root
        ob.visible_shadow = False
        ph = int(i * P / n)
        x0 = rs.uniform(-0.4, 0.4) * s
        _cycle(ob, [(1 - ph, (x0, 0.0, 0.0)), (1 - ph + P, (x0 + rs.uniform(-1, 1) * s, 0.0, rise * s))])
        _cycle(ob, [(1 - ph, (0.5, 0.5, 0.5)), (1 - ph + P, (2.4, 2.4, 2.0))], "scale")


def tower_beam(k, r=6.0, h=60.0, color="#bfe6ff", strength=0.25):
    b = k.cyl(r * 0.15, h, (0, 0, h / 2), color, r2=r, sides=28, bevel=0.0)
    m = S.emit_mat("ep5_beam_" + color.strip("#"), color, strength, alpha=0.18)
    b.data.materials.clear()
    b.data.materials.append(m)
    b.visible_shadow = False


# ------------------------------------------------------------------ animation
def animate(root, anim, fps, parts):
    f = lambda t: int(round(t * fps)) + 1                                # noqa: E731
    if "fans" in anim:                                                   # the tower's fans change speed
        sp = [(float(t), float(v)) for t, v in anim["fans"]]
        if sp[0][0] > 0:
            sp = [(0.0, float(anim.get("fans0", 1.0)))] + sp
        for o in parts.get("fan", []):
            if o.animation_data:
                o.animation_data_clear()
            _spin_keys(o, sp, fps, T=max(t for t, _ in sp) + 8.0)
    for t, col, e in anim.get("glow", []):                               # a screen's light colour / energy
        for o in parts.get("screen_light", []):
            if o.type != "LIGHT":
                continue
            o.data.color = S.hexcol(col)[:3]
            o.data.energy = float(e)
            o.data.keyframe_insert("color", frame=f(t))
            o.data.keyframe_insert("energy", frame=f(t))
    for t0, t1 in anim.get("blink", []):                                 # a screen flashes on / off
        n = int((t1 - t0) * fps)
        for nm, obs in parts.items():
            if nm.startswith("screen_"):
                for o in obs:
                    if o.hide_render:
                        continue
                    for j in range(0, n + 1, 4):
                        o.hide_render = (j // 4) % 2 == 1
                        o.keyframe_insert("hide_render", frame=f(t0) + j)
                    o.hide_render = False
                    o.keyframe_insert("hide_render", frame=f(t1) + 1)
    for t, spin, tilt in anim.get("crash", []):                          # the car's impact
        for o in parts.get("car_body", []):
            o.keyframe_insert("rotation_euler", frame=f(t))
            o.keyframe_insert("location", frame=f(t))
            for j, (u, rz, rx, dz) in enumerate(((0.12, 0.25, 1.0, 0.6), (0.3, 0.7, -0.5, 0.25), (0.6, 0.95, 0.2, 0.0),
                                                 (0.9, 1.0, 0.0, 0.0))):
                o.rotation_euler = (math.radians(tilt * rx), 0, math.radians(spin * rz))
                o.location = (0, 0, dz)
                o.keyframe_insert("rotation_euler", frame=f(t + u))
                o.keyframe_insert("location", frame=f(t + u))
    for t0, t1 in anim.get("slide", []):                                 # something huge slides past the grate
        for o in parts.get("limb", []):
            x0 = o.location.x
            o.keyframe_insert("location", index=0, frame=f(t0))
            o.location.x = -x0 + 14.0
            o.keyframe_insert("location", index=0, frame=f(t1))
    for t in anim.get("bang", []):                                       # the grate is hit from behind
        p0 = root.location.copy()
        root.keyframe_insert("location", frame=f(t))
        for j, dz in enumerate((0.22, -0.18, 0.12, -0.08, 0.0)):
            root.location = (p0.x, p0.y, p0.z + dz)
            root.keyframe_insert("location", frame=f(t) + 1 + j)
    for t in anim.get("open", []):                                       # console cover flips up / lids open
        tt = t[0] if isinstance(t, (list, tuple)) else t
        dur = t[1] if isinstance(t, (list, tuple)) and len(t) > 1 else 0.9
        for o in parts.get("cover", []):
            o.keyframe_insert("rotation_euler", frame=f(tt))
            o.rotation_euler = (math.radians(115), 0, 0)
            o.keyframe_insert("rotation_euler", frame=f(tt + 0.35))
        ups, los = parts.get("lid_up", []), parts.get("lid_lo", [])
        for up, lo in zip(ups, los):
            _set_lids(up, lo, 0.0, f(tt))
            _set_lids(up, lo, 0.12, f(tt + dur * 0.25))                  # a twitch first
            _set_lids(up, lo, 0.06, f(tt + dur * 0.38))
            _set_lids(up, lo, 1.0, f(tt + dur))
        for o in parts.get("eye_light", []):
            o.data.energy = 0.0
            o.data.keyframe_insert("energy", frame=f(tt))
            o.data.energy = float(o.get("on", 9000.0))
            o.data.keyframe_insert("energy", frame=f(tt + dur))
    for t in anim.get("close", []):
        for up, lo in zip(parts.get("lid_up", []), parts.get("lid_lo", [])):
            _set_lids(up, lo, 1.0, f(t))
            _set_lids(up, lo, 0.0, f(t + 0.25))
    for t, yaw, pitch in anim.get("look", []):                           # the eye turns
        for o in parts.get("eyeball", []):
            o.keyframe_insert("rotation_euler", frame=max(1, f(t) - 6))
            o.rotation_euler = (math.radians(pitch), 0, math.radians(yaw))
            o.keyframe_insert("rotation_euler", frame=f(t))
    for t, x in anim.get("glow_eye", []):                                # iris brightness
        for o in parts.get("iris", []):
            m = o.data.materials[0]
            n = next((nd for nd in m.node_tree.nodes if nd.type == "EMISSION"), None)
            if n is not None:
                n.inputs["Strength"].default_value = 1.0 * float(x)
                n.inputs["Strength"].keyframe_insert("default_value", frame=f(t))
    for t0, t1, amp in anim.get("shake", []):                            # the whole mass trembles
        for o in parts.get("mass", []) + parts.get("eye", []):
            p0 = o.location.copy()
            n = int((t1 - t0) * fps)
            rs = random.Random(int(t0 * 10))
            o.keyframe_insert("location", frame=f(t0))
            for j in range(1, n + 1, 2):
                o.location = (p0.x + rs.uniform(-amp, amp), p0.y + rs.uniform(-amp, amp) * 0.5,
                              p0.z + rs.uniform(-amp, amp) * 0.6)
                o.keyframe_insert("location", frame=f(t0) + j)
            o.location = p0
            o.keyframe_insert("location", frame=f(t1) + 1)
    for t0, t1 in anim.get("stir", []):                                  # it starts to move
        for o in parts.get("mass", []):
            n = int((t1 - t0) * fps)
            for j in range(0, n + 1, 3):
                u = j / max(1, n)
                o.rotation_euler = (math.radians(3.0 * math.sin(j * 0.21) * u), 0,
                                    math.radians(4.0 * math.sin(j * 0.13) * u))
                o.location.z = 1.5 * math.sin(j * 0.17) * u
                o.keyframe_insert("rotation_euler", frame=f(t0) + j)
                o.keyframe_insert("location", index=2, frame=f(t0) + j)
        for o in parts.get("vein", [])[:1]:
            m = o.data.materials[0]
            n_ = next((nd for nd in m.node_tree.nodes if nd.type == "EMISSION"), None)
            if n_ is not None:
                n_.inputs["Strength"].default_value = 0.9
                n_.inputs["Strength"].keyframe_insert("default_value", frame=f(t0))
                n_.inputs["Strength"].default_value = 5.0
                n_.inputs["Strength"].keyframe_insert("default_value", frame=f(t0 + 0.8))
    for t in anim.get("press", []):                                      # the big red button
        for o in parts.get("button", []):
            o.keyframe_insert("location", index=2, frame=f(t) - 2)
            o.location.z = -0.45
            o.keyframe_insert("location", index=2, frame=f(t))
    for t0, t1 in anim.get("alarm", []):                                 # the red alarm lamp flashes
        n = int((t1 - t0) * fps)
        for o in parts.get("alarm", []):
            m = o.data.materials[0]
            nd = next((x for x in m.node_tree.nodes if x.type == "EMISSION"), None)
            if nd is None:
                continue
            for j in range(0, n + 1, 5):
                nd.inputs["Strength"].default_value = 12.0 if (j // 5) % 2 == 0 else 0.3
                nd.inputs["Strength"].keyframe_insert("default_value", frame=f(t0) + j)
            nd.inputs["Strength"].default_value = 0.3
            nd.inputs["Strength"].keyframe_insert("default_value", frame=f(t1) + 1)
        for o in parts.get("alarm_light", []):
            for j in range(0, n + 1, 5):
                o.data.energy = 1500.0 if (j // 5) % 2 == 0 else 0.0
                o.data.keyframe_insert("energy", frame=f(t0) + j)
            o.data.energy = 0.0
            o.data.keyframe_insert("energy", frame=f(t1) + 1)


PL.BUILDERS.update(oxy_tower=oxy_tower, city_screen=city_screen, city_car=city_car, phone_hand=phone_hand,
                   grate_shadow=grate_shadow, restart_console=restart_console, power_lever=power_lever,
                   creature=creature, steam=steam, tower_beam=tower_beam)
