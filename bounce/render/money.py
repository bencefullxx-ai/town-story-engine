"""Money over heads (plan.json "money"; DanBloxStory Episode 002 "Every Step Costs $1").

bake.json carries (all times in segment seconds):
  "money": {actor: {"keys": [[t, dollars], ...], "steps": [[t, delta], ...], "z": 6.6, "scale": 1.0, "color": "#hex"}}
      value(t) = the keys (linear between them, constant outside) + every step delta at or before t. Shown as
      "$1,234" in the caption yellow with a thick black outline, floating over the head and facing the camera, a
      gold "$" coin spinning on its left. A drop flashes it red (negative values stay red), a rise pops it bigger.
  "pops":  [[t, actor, "+$999", "#hex", dx, dz], ...]   a small outlined text that pops up beside the head and
      floats up (every paid / earned step, fines, "$" signs around rich people)
  "coins": [{"kind": "burst" | "spray" | "rain", "t0", "t1", "who": actor | None, "pos": [x, y, z], "n",
             "area": [x0, y0, x1, y1], "z", "seed"}]                 gold "$" coins: physics, spin, gravity
"""
import math
import os
import random

import bpy

import sets as bsets

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf")
YELLOW = "#ffe01a"
RED = "#ff3b3b"
GREEN = "#3dff6e"
POP_LIFE = 0.8
G = 24.0                                  # coin gravity, studs / s^2

COUNTERS = {}     # actor -> dict(root, txt, out, coin, spec, flash)
POPS = []         # dict(t, actor, text, color, root, txt, out, dx, dz)
COINS = []        # dict(ob, t0, life, p0, v0, spin, rain)
_SH = {}


def _font():
    try:
        return bpy.data.fonts.load(FONT, check_existing=True) if os.path.exists(FONT) else None
    except Exception:
        return None


def _attr_emit(name, base):
    """emission whose colour comes from the object's "mcol" custom property (keyed per object, never per material)."""
    if name in _SH:
        return _SH[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    ac = nt.nodes.new("ShaderNodeAttribute")
    ac.attribute_type = "OBJECT"
    ac.attribute_name = "mcol"
    em.inputs["Strength"].default_value = base
    nt.links.new(ac.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    m["no_haze"] = True
    _SH[name] = m
    return m


def _black():
    if "black" not in _SH:
        _SH["black"] = bsets.emit_mat("money_outline", "#050505", 1.0)
    return _SH["black"]


def _gold():
    if "gold" not in _SH:
        m = bsets.mat("coin_gold", "#f5b800", rough=0.28, emit=0.35)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Metallic"].default_value = 0.85
        _SH["gold"] = m
        _SH["gold_dark"] = bsets.mat("coin_gold_dark", "#c98400", rough=0.35, emit=0.25)
        _SH["gold_dark"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.8
    return _SH["gold"], _SH["gold_dark"]


def _text(body, size, mat, font, parent, loc, offset=0.0, extrude=0.02, name="money_txt"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.offset = offset
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    if font:
        cu.font = font
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.data.materials.append(mat)
    return ob


def _billboard(name, cam):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    c = root.constraints.new("TRACK_TO")        # local +Z at the camera, +Y up
    c.target = cam
    c.track_axis = "TRACK_Z"
    c.up_axis = "UP_Y"
    return root


def coin_mesh():
    """one gold coin with a raised "$" on both faces (a mesh; copies share it). Faces along local Z."""
    if "coin_mesh" in _SH:
        return _SH["coin_mesh"]
    gold, dark = _gold()
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.42, depth=0.1)
    disc = bpy.context.active_object
    disc.data.materials.append(gold)
    bv = disc.modifiers.new("bevel", "BEVEL")
    bv.width = 0.03
    bv.segments = 2
    bpy.ops.object.modifier_apply(modifier="bevel")
    bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.025, major_segments=28, minor_segments=6)
    rim = bpy.context.active_object
    rim.location.z = 0.05
    rim.data.materials.append(dark)
    parts = [disc, rim]
    font = _font()
    for side in (1, -1):
        cu = bpy.data.curves.new("coin_sign", "FONT")
        cu.body = "$"
        cu.size = 0.55
        cu.extrude = 0.018
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        if font:
            cu.font = font
        t = bpy.data.objects.new("coin_sign", cu)
        bpy.context.scene.collection.objects.link(t)
        t.data.materials.append(dark)
        t.location = (0, 0, 0.065 * side)
        if side < 0:
            t.rotation_euler = (0, math.pi, 0)
        parts.append(t)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts[2:]:
        p.select_set(True)
        bpy.context.view_layer.objects.active = p
    bpy.ops.object.convert(target="MESH")
    rim2 = bpy.data.objects.new("rim2", rim.data.copy())
    bpy.context.scene.collection.objects.link(rim2)
    rim2.location.z = -0.05
    parts.append(rim2)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = disc
    bpy.ops.object.join()
    disc.name = "coin_template"
    disc.hide_render = True
    disc.location = (0, 0, -500)
    _SH["coin_mesh"] = disc.data
    return disc.data


def _coin(name, parent=None):
    ob = bpy.data.objects.new(name, coin_mesh())
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def fmt(v):
    n = int(round(v))
    return ("-$" if n < 0 else "$") + "{:,}".format(abs(n))


def value(spec, t):
    keys = spec.get("keys") or [[0.0, 0.0]]
    if t <= keys[0][0]:
        v = keys[0][1]
    elif t >= keys[-1][0]:
        v = keys[-1][1]
    else:
        v = keys[-1][1]
        for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
            if t0 <= t <= t1:
                v = v0 + (v1 - v0) * (t - t0) / max(1e-6, t1 - t0)
                break
    for ts, dv in spec.get("steps") or []:
        if ts <= t + 1e-6:
            v += dv
    return v


def _flash(spec, t):
    """(red 0..1, pop 0..1): a recent drop flashes red, a recent rise pops the number."""
    red, pop = 0.0, 0.0
    for ts, dv in spec.get("steps") or []:
        a = t - ts
        if 0 <= a < 0.3:
            k = 1 - a / 0.3
            if dv < 0:
                red = max(red, k)
            elif dv > 0:
                pop = max(pop, k)
    return red, pop


def _lerp(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(4))


def build(data, cam):
    specs = data.get("money") or {}
    pops = data.get("pops") or []
    coins = data.get("coins") or []
    if not specs and not pops and not coins:
        return
    font = _font()
    tmat = _attr_emit("money_txt", 1.35)
    for name, spec in specs.items():
        if name not in data["actors"]:
            continue
        sc = spec.get("scale", 1.0)
        root = _billboard("money_" + name, cam)
        root.scale = (sc, sc, sc)
        txt = _text("$0", 0.95, tmat, font, root, (0.32, 0, 0.03), name="money_txt")
        out = _text("$0", 0.95, _black(), font, root, (0.32, 0, -0.02), offset=0.075, extrude=0.03, name="money_out")
        coin = _coin("money_coin", root)
        coin.location = (-1.5, 0.0, 0.0)
        coin.scale = (1.05, 1.05, 1.05)
        COUNTERS[name] = dict(root=root, txt=txt, out=out, coin=coin, spec=spec, last="")
    side = {}
    for k, p in enumerate(sorted(pops, key=lambda e: e[0])):
        t, actor, text, col = p[0], p[1], p[2], p[3]
        if actor not in data["actors"]:
            continue
        s = side.get(actor, 1)
        side[actor] = -s
        root = _billboard("pop_%d" % k, cam)
        m = _attr_emit("pop_txt", 1.5)
        txt = _text(text, 0.62, m, font, root, (0, 0, 0.03), name="pop_txt")
        out = _text(text, 0.62, _black(), font, root, (0, 0, -0.02), offset=0.06, extrude=0.03, name="pop_out")
        txt["mcol"] = list(bsets.hexcol(col))
        for o in (root, txt, out):
            o.hide_render = True
        dx = p[4] if len(p) > 4 and p[4] is not None else 1.25 * s
        dz = p[5] if len(p) > 5 and p[5] is not None else 4.9
        POPS.append(dict(t=t, actor=actor, root=root, objs=(txt, out), dx=dx, dz=dz,
                         jit=random.Random(k * 7 + 3).uniform(-0.25, 0.25)))
    frames = data["frames"]
    fps = data["fps"]
    dur = len(frames) / fps
    for ci, c in enumerate(coins):
        rng = random.Random(c.get("seed", 17 + ci * 101))
        kind = c.get("kind", "burst")
        t0, t1 = c.get("t0", 0.0), c.get("t1", c.get("t0", 0.0))
        n = int(c.get("n", 10))
        births = []
        if kind == "burst":
            births = [t0 + rng.uniform(0, 0.06) for _ in range(n)]
        else:                                          # n per second over [t0, t1]
            cnt = max(1, int(n * max(0.05, t1 - t0)))
            births = sorted(t0 + (t1 - t0) * (i + rng.random()) / cnt for i in range(cnt))
        for tb in births:
            if tb > dur:
                continue
            fi = min(len(frames) - 1, max(0, int(tb * fps)))
            if kind == "rain":
                x0, y0, x1, y1 = c["area"]
                p0 = (rng.uniform(x0, x1), rng.uniform(y0, y1), c.get("z", 16.0) + rng.uniform(0, 4))
                v0 = (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), -rng.uniform(6, 11))
                life = 3.2
            else:
                if c.get("who") and c["who"] in frames[fi]["actors"]:
                    st = frames[fi]["actors"][c["who"]]
                    x, y, z = st["loc"]
                    yaw = math.radians(st.get("yaw", 0.0))
                    h = c.get("h", 3.2)
                else:
                    x, y, z = c.get("pos", [0, 0, 0])
                    yaw, h = 0.0, 0.0
                p0 = (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), z + h)
                if kind == "spray":                    # flying out behind a runner
                    fx, fy = -math.sin(yaw), math.cos(yaw)
                    sp = rng.uniform(3, 6)
                    v0 = (-fx * sp + rng.uniform(-2, 2), -fy * sp + rng.uniform(-2, 2), rng.uniform(5, 9))
                else:
                    a = rng.uniform(0, 2 * math.pi)
                    sp = rng.uniform(1.5, c.get("spread", 4.5))
                    v0 = (math.cos(a) * sp, math.sin(a) * sp, rng.uniform(7, c.get("up", 11)))
                life = c.get("life", 1.5)
            ob = _coin("coin_p")
            s = c.get("size", 1.0) * rng.uniform(0.8, 1.15)
            ob.scale = (s, s, s)
            ob.hide_render = True
            COINS.append(dict(ob=ob, t0=tb, life=life, p0=p0, v0=v0, rain=kind == "rain",
                              spin=(rng.uniform(6, 14) * rng.choice([-1, 1]), rng.uniform(3, 9), rng.uniform(0, 6.28))))


def update(frame, data, fr):
    if not COUNTERS and not POPS and not COINS:
        return
    t = (frame - 1) / data["fps"]
    yel, red = bsets.hexcol(YELLOW), bsets.hexcol(RED)
    for name, C in COUNTERS.items():
        st = fr["actors"].get(name)
        vis = bool(st and st.get("vis", True)) and not C["spec"].get("hide")
        for o in (C["txt"], C["out"], C["coin"]):
            o.hide_render = not vis
        if not vis:
            continue
        spec = C["spec"]
        x, y, z = st["loc"]
        bob = 0.06 * math.sin(2 * math.pi * 0.8 * t + len(name))
        C["root"].location = (x, y, z + spec.get("z", 6.6) + bob)
        v = value(spec, t)
        body = fmt(v)
        if body != C["last"]:
            C["txt"].data.body = body
            C["out"].data.body = body
            C["last"] = body
        rd, pp = _flash(spec, t)
        base = bsets.hexcol(spec["color"]) if spec.get("color") else yel   # per-person colour (Episode 007)
        col = red if v < -0.5 else _lerp(base, red, rd)
        C["txt"]["mcol"] = list(col)
        sc = spec.get("scale", 1.0) * (1.0 + 0.22 * pp * pp)
        C["root"].scale = (sc, sc, sc)
        w = 0.62 * 0.95 * len(body)                # coin sits left of the number, whatever its width
        C["coin"].location = (-w / 2 - 0.25, 0.0, 0.0)
        C["coin"].rotation_euler = (0.0, 2 * math.pi * 0.6 * t, 0.0)
    for P in POPS:
        age = t - P["t"]
        st = fr["actors"].get(P["actor"])
        on = 0 <= age <= POP_LIFE and st and st.get("vis", True)
        P["root"].hide_render = not on
        for o in P["objs"]:
            o.hide_render = not on
        if not on:
            continue
        x, y, z = st["loc"]
        u = age / POP_LIFE
        s = min(1.0, age / 0.08) * (1.0 + 0.25 * math.exp(-age * 18)) * (1.0 if u < 0.75 else max(0.0, (1 - u) / 0.25))
        cam = fr["cam"]["pos"]
        dxc, dyc = cam[0] - x, cam[1] - y
        dl = math.hypot(dxc, dyc) or 1.0
        rx, ry = dyc / dl, -dxc / dl                    # camera-right on the ground
        P["root"].location = (x + rx * P["dx"], y + ry * P["dx"], z + P["dz"] + P["jit"] + 1.6 * (1 - (1 - u) ** 2))
        P["root"].scale = (s, s, s)
    for c in COINS:
        age = t - c["t0"]
        on = 0 <= age <= c["life"]
        c["ob"].hide_render = not on
        if not on:
            continue
        px = c["p0"][0] + c["v0"][0] * age
        py = c["p0"][1] + c["v0"][1] * age
        pz = c["p0"][2] + c["v0"][2] * age - (0 if c["rain"] else 0.5 * G * age * age)
        if pz < 0.06:                                   # lands and lies flat
            pz = 0.06
            c["ob"].rotation_euler = (0.0, 0.0, c["spin"][2])
        else:
            c["ob"].rotation_euler = (c["spin"][0] * age, c["spin"][1] * age * 0.3, c["spin"][2] + c["spin"][1] * age)
        c["ob"].location = (px, py, pz)
