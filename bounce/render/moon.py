"""The moon of the night sets (Episode 003 "Never Look at the Moon After Midnight"): one consistent Roblox-style moon
with craters, two huge eyes that open / blink / glow, a slow turn, a move toward someone, a crack that spreads and
glows (the moon is an egg), something moving inside (pulse + shake + the crack widening).

maple_street (and every set built on it: the bedrooms) builds it at night with build(); plan beats animate it with
"moon" (plan_story.add_moon -> bake "moon", segment seconds):
    {"eyes": [[t, 0..1], ...]      open amount (no key: no eyes, a plain moon)
     "blink": [t, ...]             a quick blink (0.28 s)
     "flicker": [t, ...]           the whole moon goes dark and back twice ("the moon was blinking")
     "turn": [[t, yaw], ...]       degrees about the vertical axis (0 = the eyes face the street, +y)
     "move": [[t, x, y, z], ...]   position (default: its place over the far roofs)
     "crack": [[t, 0..1], ...]     how far the crack has spread
     "widen": [[t, 1..3], ...]     crack width (something inside pushing)
     "shake": [[t0, t1, amp], ...] tremble (studs)
     "glow": [[t, x], ...]         surface brightness multiplier (1 = normal)
     "scale": 1.0}
"""
import math
import random

import bpy
import bmesh
from mathutils import Vector

import sets as bsets

POS = (-110.0, -500.0, 250.0)
R = 42.0
MOON = {}


def _attr_mat(name, color, attr, base, rough=0.85):
    """principled surface whose emission strength = base x the object's custom property `attr` (per-frame, no
    shader rebuild)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = bsets.hexcol(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = bsets.hexcol(color)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type = "OBJECT"
    at.attribute_name = attr
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = base
    nt.links.new(at.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    m["no_haze"] = True
    return m


def _sphere(name, r, segs=(48, 24)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs[0], v_segments=segs[1], radius=r)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _surf(az, el, r=1.0):
    """a point on the unit sphere: az around z from +y (degrees, + = toward +x), el up."""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * r


def _orient(ob, n):
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = n.to_track_quat("Y", "Z")


def build(pos=POS, r=R, parent=None):
    rng = random.Random(1986)
    root = bpy.data.objects.new("moon_root", None)
    bpy.context.scene.collection.objects.link(root)
    if parent is not None:
        root.parent = parent
    root.location = pos
    body = _sphere("moon_body", r, (64, 32))
    body.parent = root
    surf = _attr_mat("moon_surface", "#e6dfc6", "mglow", 0.42)
    body.data.materials.append(surf)
    body["mglow"] = 1.0
    body["no_haze"] = True
    crat = _attr_mat("moon_crater", "#a89f84", "mglow", 0.22)
    craters = []
    for k in range(16):                                             # craters, mostly on the visible side
        az, el = rng.uniform(-80, 80), rng.uniform(-60, 65)
        if abs(az) < 44 and -16 < el < 16:                          # keep the eye band clear
            el += 32
        cr = r * rng.uniform(0.07, 0.17)
        c = _sphere("moon_crater", 1.0, (20, 10))
        c.scale = (cr, cr * 0.22, cr)
        n = _surf(az, el)
        c.location = n * (r - cr * 0.06)
        _orient(c, n)
        c.parent = root
        c.data.materials.append(crat)
        c["mglow"] = 1.0
        craters.append(c)
    # eyes: a glowing white almond, an orange iris, a black slit pupil; the pivot's z scale opens it
    white = _attr_mat("moon_eye_white", "#fffbe8", "eglow", 1.4, rough=0.4)
    iris = _attr_mat("moon_eye_iris", "#ff4a12", "eglow", 3.2, rough=0.3)
    black = bsets.mat("moon_pupil", "#0a0705", rough=0.3)
    eyes = []
    for side in (-1, 1):
        n = _surf(side * 25, 0)
        piv = bpy.data.objects.new("moon_eye_pivot", None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = root
        piv.location = n * (r * 0.985)
        _orient(piv, n)
        parts = []
        for nm, mat, sc, off in (("w", white, (0.3, 0.08, 0.19), 0.0), ("i", iris, (0.13, 0.07, 0.13), 0.045),
                                 ("p", black, (0.035, 0.07, 0.11), 0.075)):
            e = _sphere("moon_eye_" + nm, 1.0, (32, 16))
            e.parent = piv
            e.scale = tuple(v * r for v in sc)
            e.location = (0.0, off * r, 0.0)
            e.data.materials.append(mat)
            e["eglow"] = 1.0
            parts.append(e)
        lid = _sphere("moon_eye_lid", 1.0, (32, 16))                # the closed lid: a moon-coloured ridge
        lid.parent = piv
        lid.scale = (0.31 * r, 0.04 * r, 0.025 * r)
        lid.location = (0.0, 0.02 * r, 0.0)
        lid.data.materials.append(surf)
        lid["mglow"] = 1.0
        eyes.append(dict(pivot=piv, parts=parts, lid=lid))
    # the crack: a zigzag from the upper left over the face to the lower right, plus two branches
    cmat = _attr_mat("moon_crack", "#ffb347", "cglow", 7.0, rough=0.3)
    path = [(-62, 46), (-50, 40), (-42, 30), (-30, 33), (-16, 22), (-6, 26), (2, 12), (8, 16), (4, -6), (12, -14),
            (6, -28), (18, -36), (26, -50)]
    branches = [[(-28, 27), (-30, 46), (-22, 58)], [(20, -6), (14, -24), (22, -40)]]
    segs = []

    def seg_line(pts, order0):
        for k in range(len(pts) - 1):
            a, b = _surf(*pts[k]) * r * 1.012, _surf(*pts[k + 1]) * r * 1.012
            mid = (a + b) / 2
            ln = (b - a).length
            s = bpy.data.objects.new("moon_crack_seg", bpy.data.meshes.new("moon_crack_seg"))
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bm.to_mesh(s.data)
            bm.free()
            bpy.context.scene.collection.objects.link(s)
            s.parent = root
            s.location = mid
            d = (b - a).normalized()
            nrm = mid.normalized()
            side = d.cross(nrm).normalized()
            from mathutils import Matrix
            m = Matrix((side, d, nrm)).transposed()               # x = across, y = along, z = out
            s.rotation_mode = "QUATERNION"
            s.rotation_quaternion = m.to_quaternion()
            s.scale = (0.02 * r, ln * 1.06, 0.03 * r)
            s.data.materials.append(cmat)
            s["cglow"] = 1.0
            s.hide_render = True
            segs.append(dict(ob=s, order=order0 + k, w=0.02 * r))

    seg_line(path, 0)
    seg_line(branches[0], 4)
    seg_line(branches[1], 9)
    n_order = max(s["order"] for s in segs) + 1
    MOON.update(root=root, body=body, craters=craters, eyes=eyes, segs=segs, n=n_order, base=tuple(pos), r=r)
    return root


def _keys(ks, t, dflt):
    if not ks:
        return dflt
    if t <= ks[0][0]:
        return ks[0][1:] if len(ks[0]) > 2 else ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            u = u * u * (3 - 2 * u)
            if len(a) > 2:
                return [a[i] + (b[i] - a[i]) * u for i in range(1, len(a))]
            return a[1] + (b[1] - a[1]) * u
    last = ks[-1]
    return last[1:] if len(last) > 2 else last[1]


def update(frame, data, fr):
    if not MOON:
        return
    spec = data.get("moon") or {}
    t = (frame - 1) / data["fps"]
    M = MOON
    pos = _keys(spec.get("move"), t, None)
    x, y, z = (pos if pos else M["base"])
    for t0, t1, amp in spec.get("shake") or []:
        if t0 <= t <= t1:
            k = amp * min(1.0, (t - t0) / 0.25, (t1 - t) / 0.25 + 0.0001)
            x += k * math.sin(t * 61.0)
            z += k * math.sin(t * 47.0 + 1.3)
    M["root"].location = (x, y, z)
    yaw = _keys(spec.get("turn"), t, 0.0)
    M["root"].rotation_euler = (0.0, 0.0, math.radians(yaw))
    sc = float(spec.get("scale", 1.0))
    M["root"].scale = (sc, sc, sc)
    glow = _keys(spec.get("glow"), t, 1.0)
    for tf in spec.get("flicker") or []:                            # dark - light - dark - light
        dt = t - tf
        if 0 <= dt < 0.12 or 0.24 <= dt < 0.34:
            glow *= 0.06
    for o in [M["body"]] + M["craters"] + [e["lid"] for e in M["eyes"]]:
        o["mglow"] = glow
    eyes = _keys(spec.get("eyes"), t, None)
    for b in spec.get("blink") or []:
        dt = t - b
        if 0 <= dt <= 0.28 and eyes is not None:
            eyes = min(eyes, abs(dt - 0.14) / 0.14 * eyes)
    for e in M["eyes"]:
        show = eyes is not None
        e["lid"].hide_render = not show
        for p in e["parts"]:
            p.hide_render = not show or eyes < 0.04
            p["eglow"] = 0.6 + 0.4 * glow if eyes else 0.0
        if show:
            e["pivot"].scale = (1.0, 1.0, max(0.02, eyes))
            e["lid"].scale = (0.31 * M["r"], 0.04 * M["r"], 0.025 * M["r"] / max(0.02, eyes) * (1.0 - 0.7 * eyes))
    c = _keys(spec.get("crack"), t, 0.0)
    w = _keys(spec.get("widen"), t, 1.0)
    pulse = 1.0 + (0.45 * (0.5 + 0.5 * math.sin(t * 9.0)) if c >= 0.99 else 0.0)
    for s in M["segs"]:
        on = c > 0 and s["order"] < c * M["n"] + 1e-6
        s["ob"].hide_render = not on
        if on:
            s["ob"]["cglow"] = pulse
            sx = s["w"] * w * (1.0 + 0.25 * math.sin(t * 13.0 + s["order"])) if w > 1.01 else s["w"] * w
            s["ob"].scale = (sx, s["ob"].scale[1], s["ob"].scale[2])
