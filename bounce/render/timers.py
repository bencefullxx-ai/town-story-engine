"""Floating death timers (plan.json "timers"): a glowing countdown over a person's head, plus drain particles.

bake.json carries
    "timers": {actor: {"keys": [[t, seconds], ...], "rate": -1, "rate0": -1,
                       "colors": [[t, "#hex"], ...], "pulse": [[t, amp], ...], "glitch": [[t0, t1], ...],
                       "z": 6.45, "scale": 1.0}}
    "drains": [{"from": actor, "to": actor, "t0": s, "t1": s, "n": 6, "speed": 0.9, "color": "#hex"}]
Times are segment seconds. The value between keys is linear; before the first key it runs at rate0 and after
the last at rate (seconds per second: -1 = a normal countdown, +1 = counting up). Shown as "58Y 211D" over a big
"04:17:39"; under one day only the big line. Each digit sits in its own fixed slot, so the line never wobbles.
The panel faces the camera (TRACK_TO), follows the actor's root and hides with the actor.
"""
import math
import os
import random

import bpy

import sets as bsets

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf")
YEAR = 365 * 86400

TIMERS = {}     # actor -> dict(root, panel, rim, line1, slots, mats, spec)
DRAINS = []     # (spec, [particle objects], material)


def _font():
    try:
        return bpy.data.fonts.load(FONT, check_existing=True) if os.path.exists(FONT) else None
    except Exception:
        return None


def _emit_material(name, color, strength):
    m = bsets.emit_mat(name, color, strength)
    em = next(n for n in m.node_tree.nodes if n.type == "EMISSION")
    return m, em


def _text(body, size, mat, font, parent, loc):
    cu = bpy.data.curves.new("timer_txt", "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = 0.015
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    if font:
        cu.font = font
    ob = bpy.data.objects.new("timer_txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.data.materials.append(mat)
    return ob


def _slab(name, w, h, d, mat, parent, z):
    ob = bsets.box(name, (0, 0, z), (w, h, d), mat, bevel=min(w, h) * 0.22)
    ob.parent = parent
    return ob


def _lerp_col(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(4))


def value(spec, t):
    keys = spec["keys"]
    if t <= keys[0][0]:
        return keys[0][1] + spec.get("rate0", -1.0) * (t - keys[0][0])
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            return v0 + (v1 - v0) * u
    tl, vl = keys[-1]
    return vl + spec.get("rate", -1.0) * (t - tl)


def color(spec, t):
    cols = spec.get("colors") or [[0.0, "#67e8f9"]]
    cur = bsets.hexcol(cols[0][1])
    for tk, h in cols[1:]:
        if t < tk:
            break
        u = min(1.0, (t - tk) / 0.3)
        cur = _lerp_col(cur, bsets.hexcol(h), u)
    return cur


def pulse(spec, t):
    amp = 0.0
    for tk, a in spec.get("pulse") or []:
        if t >= tk:
            amp = a
    if amp <= 0:
        return 0.0
    ph = (t * 1.25) % 1.0                       # lub-dub: two bumps per beat (75 bpm)
    beat = math.exp(-((ph - 0.05) / 0.06) ** 2) + 0.7 * math.exp(-((ph - 0.27) / 0.06) ** 2)
    return amp * beat


def fmt(v):
    s = int(math.floor(max(0.0, v) + 1e-6))
    hh, mm, ss = (s % 86400) // 3600, (s % 3600) // 60, s % 60
    big = "%02d:%02d:%02d" % (hh, mm, ss)
    if s < 86400:
        return "", big
    return "%dY %03dD" % (s // YEAR, (s % YEAR) // 86400), big


def build(data, cam):
    """Make every timer and drain particle in the bake, key their positions on every frame."""
    specs = data.get("timers") or {}
    if not specs and not data.get("drains"):
        return
    font = _font()
    for name, spec in specs.items():
        if name not in data["actors"]:
            continue
        sc = spec.get("scale", 1.0)
        root = bpy.data.objects.new("timer_" + name, None)
        bpy.context.scene.collection.objects.link(root)
        c = root.constraints.new("TRACK_TO")         # billboard: local +Z at the camera, +Y up
        c.target = cam
        c.track_axis = "TRACK_Z"
        c.up_axis = "UP_Y"
        root.scale = (sc, sc, sc)
        col0 = spec.get("colors", [[0, "#67e8f9"]])[0][1]
        tmat, tem = _emit_material("timer_txt_" + name, col0, 3.2)
        smat, sem = _emit_material("timer_small_" + name, col0, 2.2)
        rmat, rem = _emit_material("timer_rim_" + name, col0, 1.4)
        pmat = bsets.emit_mat("timer_panel_" + name, "#070b14", 1.0)
        S2, S1 = 0.74, 0.36
        dw, cw = 0.47 * S2, 0.25 * S2                 # digit / colon slot widths
        widths = [dw, dw, cw, dw, dw, cw, dw, dw]
        total = sum(widths)
        x = -total / 2
        slots = []
        for k, w in enumerate(widths):
            slots.append(_text("0" if w == dw else ":", S2, tmat, font, root, (x + w / 2, -0.17, 0.02)))
            x += w
        line1 = _text("00Y 000D", S1, smat, font, root, (0, 0.33, 0.02))
        W = total + 0.42
        panel = _slab("timer_panel", W, 1.32, 0.08, pmat, root, -0.06)
        rim = _slab("timer_rim", W + 0.14, 1.46, 0.05, rmat, root, -0.1)
        TIMERS[name] = dict(root=root, panel=panel, rim=rim, line1=line1, slots=slots, spec=spec, sc=sc,
                            mats=(tem, sem, rem), W=W, rnd=random.Random(sum(map(ord, name))))
    for d in data.get("drains") or []:
        if d["from"] not in TIMERS or d["to"] not in TIMERS:
            continue
        m, em = _emit_material("drain", d.get("color", "#fca5a5"), 6.0)
        parts = []
        for k in range(d.get("n", 6)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=d.get("r", 0.12))
            p = bpy.context.active_object
            p.data.materials.append(m)
            p.hide_render = True
            parts.append(p)
        DRAINS.append((d, parts))
    fps = data["fps"]
    for i, fr in enumerate(data["frames"]):
        t = i / fps
        for name, T in TIMERS.items():
            st = fr["actors"].get(name)
            if not st:
                continue
            x, y, z = st["loc"]
            bob = 0.05 * math.sin(2 * math.pi * (t * 0.7 + (hash(name) % 100) / 100.0))
            T["root"].location = (x, y, z + T["spec"].get("z", 6.45) + bob)
            T["root"].keyframe_insert("location", frame=i + 1)


def _pos(name, fr):
    T = TIMERS[name]
    st = fr["actors"][name]
    x, y, z = st["loc"]
    return (x, y, z + T["spec"].get("z", 6.45))


def update(frame, data, fr):
    if not TIMERS:
        return
    t = (frame - 1) / data["fps"]
    for name, T in TIMERS.items():
        st = fr["actors"].get(name)
        vis = bool(st and st.get("vis", True))
        spec = T["spec"]
        objs = [T["panel"], T["rim"], T["line1"]] + T["slots"]
        for o in objs:
            o.hide_render = not vis
        if not vis:
            continue
        l1, big = fmt(value(spec, t))
        glitch = any(a <= t <= b for a, b in spec.get("glitch") or [])
        if glitch:
            r = T["rnd"]
            big = "".join(ch if ch == ":" else str(r.randint(0, 9)) for ch in big)
            l1 = "%dY %03dD" % (r.randint(0, 99), r.randint(0, 364))
        for ob, ch in zip(T["slots"], big):
            if ob.data.body != ch:
                ob.data.body = ch
        T["line1"].data.body = l1
        T["line1"].hide_render = not l1
        tall = bool(l1)
        T["panel"].scale = (1.0, 1.0 if tall else 0.66, 1.0)
        T["rim"].scale = (1.0, 1.0 if tall else 0.69, 1.0)
        for o, dy in [(T["panel"], 0.0), (T["rim"], 0.0)]:
            o.location.y = 0.0 if tall else -0.17
        c = color(spec, t)
        p = pulse(spec, t)
        if glitch:
            c = _lerp_col(c, (1, 1, 1, 1), T["rnd"].random() * 0.7)
        tem, sem, rem = T["mats"]
        tem.inputs["Color"].default_value = c
        sem.inputs["Color"].default_value = c
        rem.inputs["Color"].default_value = c
        tem.inputs["Strength"].default_value = 3.2 * (1 + 1.6 * p)
        sem.inputs["Strength"].default_value = 2.2 * (1 + 1.2 * p)
        rem.inputs["Strength"].default_value = 1.4 * (1 + 2.5 * p)
        s = T["sc"] * (1 + 0.1 * p)
        T["root"].scale = (s, s, s)
    for d, parts in DRAINS:
        a, b = fr["actors"].get(d["from"]), fr["actors"].get(d["to"])
        on = d["t0"] <= t <= d["t1"] and a and b and a.get("vis", True) and b.get("vis", True)
        for k, p in enumerate(parts):
            p.hide_render = not on
            if not on:
                continue
            P0, P1 = _pos(d["from"], fr), _pos(d["to"], fr)
            u = ((t - d["t0"]) * d.get("speed", 0.9) + k / len(parts)) % 1.0
            dist = math.dist(P0[:2], P1[:2])
            M = ((P0[0] + P1[0]) / 2, (P0[1] + P1[1]) / 2, max(P0[2], P1[2]) + 1.2 + 0.12 * dist)
            q = [(1 - u) ** 2 * P0[i] + 2 * (1 - u) * u * M[i] + u * u * P1[i] for i in range(3)]
            p.location = q
            sc = math.sin(math.pi * u) ** 0.5
            p.scale = (sc, sc, sc)
