"""Episode 006 story props (In This Town, You're Not Allowed to Have Pets), registered into proplib.BUILDERS.

Front = +y, base at z = 0, 1 unit = 1 stud. Sizes are in core/propinfo.py.

    puppy          LUCKY: a small golden puppy (~1.8 tall) with a moving head, jaw, tail and four legs. Always wags.
                   opts collar (a blue collar with a gold tag), coat. Moves with the prop "path".
                   anim "trot" [[t0, t1]] / "run" [[t0, t1]] (legs + bounce), "tilt" [[t, deg]] (head tilt, 0 = back),
                   "look" [[t, yaw]] (head turn), "bark" [t, ...] (jaw snaps open, head jerks), "growl" [[t0, t1]]
                   (crouch, head low, teeth), "jump" [[t, height, dur]] (a leap: the body arcs, legs stretch),
                   "shiver" [[t0, t1]] (scared: trembling, tail tucked), "sit" [[t0, t1]], "wag" [[t0, t1, speed]]
    puppy_held     Lucky in Max's arms (hand prop; same look, legs tucked)
    dog_pack       a crowd of dogs of every colour and size (opts n, w, d, seed): they bounce like running dogs;
                   move the whole pack with the prop "path"
    rain           falling rain (opts w, d, h, n) around a spot, looping
    police_glow    red / blue police light flashing through windows (two coloured lights; opts energy)
    cardboard_box  a wet open cardboard box with an old blanket inside (Lucky's box)
"""
import math
import random

import bmesh
import bpy

import proplib as PL
import sets as S

GOLD, GOLD_D, CREAM = "#e3a845", "#b9792c", "#f6dfae"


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


def _cycle(ob, keys, path):
    for f, v in keys:
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=f)
    for fc in _fcurves(ob):
        if fc.data_path == path:
            fc.modifiers.new("CYCLES")


def _empty(k, name, loc, parent=None, part=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.parent = parent or k.root
    e.location = loc
    e.rotation_euler = tuple(math.radians(a) for a in rot)
    if part:
        e["part"] = part
    return e


def _to(ob, parent, loc):
    ob.parent = parent
    ob.location = loc
    return ob


def _light(k, name, loc, energy, color, size=0.6, parent=None):
    lt = bpy.data.lights.new(name, "POINT")
    lt.energy = energy
    lt.color = S.hexcol(color)[:3]
    lt.shadow_soft_size = size
    lo = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = parent or k.root
    lo.location = loc
    return lo


# ------------------------------------------------------------------ Lucky
def _puppy_parts(k, coat=GOLD, coat_d=GOLD_D, collar=False, held=False):
    body = _empty(k, "pup_body", (0, 0, 0.82), part="pup_body")
    _to(k.box((0.95, 1.55, 0.8), (0, 0, 0), coat, bevel=0.22), body, (0, 0, 0))
    _to(k.box((0.75, 0.5, 0.6), (0, 0, 0), CREAM, bevel=0.18), body, (0, 0.62, -0.1))            # chest fluff
    head = _empty(k, "pup_head", (0, 0.0, 0.0), parent=body, part="pup_head")
    head.location = (0, 0.82, 0.48)
    _to(k.box((0.98, 0.86, 0.82), (0, 0, 0), coat, bevel=0.28), head, (0, 0, 0))
    _to(k.box((0.56, 0.42, 0.34), (0, 0, 0), CREAM, bevel=0.14), head, (0, 0.55, -0.16))         # snout
    _to(k.sphere(0.12, (0, 0, 0), "#1a1210", rough=0.25), head, (0, 0.78, -0.05))                 # nose
    for sx in (-1, 1):
        _to(k.sphere(0.15, (0, 0, 0), "#120c0a", scale=(1, 0.6, 1.1), rough=0.15), head, (sx * 0.23, 0.42, 0.12))
        _to(k.sphere(0.05, (0, 0, 0), "#ffffff", rough=0.1), head, (sx * 0.2, 0.5, 0.18))         # eye shine
        _to(k.box((0.26, 0.2, 0.55), (0, 0, 0), coat_d, rot=(0, sx * -18, 0), bevel=0.09), head,
            (sx * 0.52, -0.02, 0.12))                                                             # floppy ears
        _to(k.box((0.2, 0.06, 0.06), (0, 0, 0), coat_d, rot=(0, sx * 12, 0), bevel=0.02), head,
            (sx * 0.22, 0.45, 0.31))                                                              # brows
        lid = _to(k.box((0.36, 0.08, 0.36), (0, 0, 0), coat, bevel=0.06), head, (sx * 0.23, 0.47, 0.12))
        lid["part"] = "pup_lid"                                                                   # closed eyes (sleep)
        lid.hide_render = True
    jaw = _empty(k, "pup_jaw", (0, 0, 0), parent=head, part="pup_jaw")
    jaw.location = (0, 0.42, -0.33)
    _to(k.box((0.44, 0.4, 0.12), (0, 0, 0), CREAM, bevel=0.05), jaw, (0, 0.15, 0))
    _to(k.box((0.26, 0.3, 0.06), (0, 0, 0), "#f472b6", bevel=0.03), jaw, (0, 0.18, 0.07))          # tongue
    _to(k.box((0.42, 0.06, 0.08), (0, 0, 0), "#ffffff", bevel=0.02), head, (0, 0.73, -0.3))       # little teeth
    tail = _empty(k, "pup_tail", (0, -0.75, 0.25), parent=body, part="pup_tail", rot=(-55, 0, 0))
    _to(k.box((0.17, 0.17, 0.62), (0, 0, 0), coat, bevel=0.07), tail, (0, 0, 0.3))
    _to(k.box((0.16, 0.16, 0.18), (0, 0, 0), CREAM, bevel=0.06), tail, (0, 0, 0.62))
    legs = {}
    for nm, sx, sy in (("fl", -1, 1), ("fr", 1, 1), ("bl", -1, -1), ("br", 1, -1)):
        leg = _empty(k, "pup_leg_" + nm, (sx * 0.3, sy * 0.52, -0.3), parent=body, part="pup_leg_" + nm)
        if held:
            leg.rotation_euler = (math.radians(55 if sy > 0 else -55), 0, 0)
        _to(k.box((0.27, 0.27, 0.56), (0, 0, 0), coat, bevel=0.08), leg, (0, 0, -0.26))
        _to(k.box((0.3, 0.36, 0.14), (0, 0, 0), CREAM, bevel=0.06), leg, (0, 0.05, -0.52))
        legs[nm] = leg
    if collar:
        _to(k.box((0.95, 0.2, 0.2), (0, 0, 0), "#2563eb", bevel=0.05), head, (0, -0.32, -0.3))
        _to(k.cyl(0.11, 0.04, (0, 0, 0), "#f2c94c", rot=(90, 0, 0), sides=12), head, (0, -0.06, -0.46))
    if not held:                                                          # always wagging, softly breathing
        _cycle(tail, [(1, (math.radians(-55), 0, math.radians(-28))), (6, (math.radians(-55), 0, math.radians(28))),
                      (11, (math.radians(-55), 0, math.radians(-28)))], "rotation_euler")
        _cycle(body, [(1, (1.0, 1.0, 1.0)), (24, (1.02, 1.0, 1.03)), (47, (1.0, 1.0, 1.0))], "scale")
    return body, head, jaw, tail, legs


def puppy(k, collar=False, coat=GOLD):
    _puppy_parts(k, coat=coat, collar=collar)


def puppy_held(k, collar=True, coat=GOLD, coat_d=GOLD_D):
    body, head, jaw, tail, legs = _puppy_parts(k, coat=coat, coat_d=coat_d, collar=collar, held=True)
    body.location = (0, 0, 0.0)
    tail.rotation_euler = (math.radians(-20), 0, 0)


def pet_held(k):
    """the hook's confiscated pet: a grey puppy (never mistaken for Lucky), carried by the officer."""
    puppy_held(k, collar=False, coat="#9c948c", coat_d="#5f5852")


def letter_pet(k):
    """the mailbox letter in Max's hand (WE KNOW YOU HAVE AN ANIMAL.)."""
    import proplib_ep004
    proplib_ep004.letter(k, image="pet_letter")


# ------------------------------------------------------------------ the dogs at the edge of town
_COATS = [("#e3a845", "#b9792c"), ("#8b5a2b", "#5e3a1a"), ("#f5f0e6", "#c9c0b0"), ("#2b2b2b", "#111111"),
          ("#c26a2e", "#8a4a1c"), ("#d9c6a0", "#a8946c"), ("#6b6b6b", "#3d3d3d"), ("#f2d29b", "#c49a58")]


def _dog_mesh(k, rs, x, y, s, yaw):
    """one simple dog joined into a single mesh (fast for big packs)."""
    coat, coat_d = rs.choice(_COATS)
    parts = [k.box((0.95, 1.6, 0.8), (0, 0, 0.95), coat, bevel=0.2),
             k.box((0.9, 0.85, 0.8), (0, 0.95, 1.45), coat, bevel=0.25),
             k.box((0.5, 0.45, 0.32), (0, 1.5, 1.3), coat_d, bevel=0.12),
             k.sphere(0.1, (0, 1.75, 1.4), "#111111", rough=0.3)]
    for sx in (-1, 1):
        parts.append(k.sphere(0.11, (sx * 0.22, 1.36, 1.6), "#111111", rough=0.2))
        parts.append(k.box((0.24, 0.18, 0.5), (sx * 0.5, 0.9, 1.6), coat_d, rot=(0, sx * -15, 0), bevel=0.08))
        for yy in (0.55, -0.55):
            parts.append(k.box((0.26, 0.26, 0.6), (sx * 0.3, yy, 0.3), coat, bevel=0.07))
    parts.append(k.box((0.16, 0.6, 0.16), (0, -0.95, 1.4), coat, rot=(-45, 0, 0), bevel=0.06))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.scale = (s, s, s)
    ob.location = (x, y, 0.95 * s)                                     # its origin is the body centre
    ob.rotation_euler = (0, 0, math.radians(yaw))
    ob["part"] = "pack_dog"
    return ob


def dog_pack(k, n=140, w=60.0, d=40.0, seed=6, bounce=True):
    rs = random.Random(seed)
    for i in range(n):
        x = rs.uniform(-w / 2, w / 2)
        y = rs.uniform(-d / 2, d / 2)
        s = rs.uniform(0.5, 0.95)
        ob = _dog_mesh(k, rs, x, y, s, rs.uniform(-12, 12))
        if bounce:                                                       # a running bounce, each its own rhythm
            P = rs.randint(9, 13)
            ph = rs.randint(0, P)
            z0, z1 = 0.95 * s, 0.95 * s + 0.25 * s
            _cycle(ob, [(1 - ph, (x, y, z0)), (1 - ph + P // 2, (x, y, z1)), (1 - ph + P, (x, y, z0))], "location")


# ------------------------------------------------------------------ weather, police, the box
def rain(k, w=36.0, d=36.0, h=26.0, n=900):
    m = S.emit_mat("ep6_rain", "#cfe0ff", 0.8, alpha=0.35)
    rs = random.Random(4)
    P = 12                                                               # frames to fall one height (fast rain)
    for g in range(3):
        bm = bmesh.new()
        for i in range(n // 3):
            x, y = rs.uniform(-w / 2, w / 2), rs.uniform(-d / 2, d / 2)
            z = rs.uniform(0, 2 * h)
            L = rs.uniform(0.9, 1.6)
            v = [bm.verts.new((x - 0.02, y, z)), bm.verts.new((x + 0.02, y, z)),
                 bm.verts.new((x + 0.02, y, z + L)), bm.verts.new((x - 0.02, y, z + L))]
            bm.faces.new(v)
            v = [bm.verts.new((x, y - 0.02, z)), bm.verts.new((x, y + 0.02, z)),
                 bm.verts.new((x, y + 0.02, z + L)), bm.verts.new((x, y - 0.02, z + L))]
            bm.faces.new(v)
        me = bpy.data.meshes.new("rain_%d" % g)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        ob = bpy.data.objects.new("rain_%d" % g, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = k.root
        ob.visible_shadow = False
        ph = g * P // 3
        _cycle(ob, [(1 - ph, (0, 0, 0.0)), (1 - ph + P, (0, 0, -h))], "location")
        for fc in _fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def police_glow(k, energy=3000.0):
    for i, col in enumerate(((1.0, 0.12, 0.15), (0.15, 0.3, 1.0))):
        L = bpy.data.lights.new("police_light", "POINT")
        L.energy = energy
        L.color = col
        L.shadow_soft_size = 1.5
        ob = bpy.data.objects.new("police_light", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = k.root
        ob.location = (-1.5 + 3.0 * i, 0, 2.5)
        ob["police_light"] = i
        ob["police_on"] = energy


def cardboard_box(k):
    c, c2 = "#9b7448", "#7d5a35"
    k.box((2.2, 1.6, 0.1), (0, 0, 0.05), c2, bevel=0.02)
    for sx in (-1, 1):
        k.box((0.08, 1.6, 1.2), (sx * 1.06, 0, 0.6), c, bevel=0.02)
        k.box((0.08, 0.9, 0.06), (sx * 1.06, 0, 1.18), c2, bevel=0.0)
        k.box((0.08, 1.0, 0.7), (sx * 1.38, 0.0, 1.35), c, rot=(0, sx * 55, 0), bevel=0.02)    # flaps
    for sy in (-1, 1):
        k.box((2.2, 0.08, 1.2), (0, sy * 0.76, 0.6), c, bevel=0.02)
    k.box((1.9, 1.3, 0.35), (0, 0, 0.3), "#6f8fb3", rot=(0, 4, 2), bevel=0.15)                # old blanket
    k.box((1.4, 0.5, 0.06), (0, 0.79, 0.75), "#c9b18a", bevel=0.0)                            # a wet label


def black_drip(k, h=3.0):
    """the fake father's 'blood': thick black drops falling from hand height into a spreading glossy puddle."""
    m = S.mat("ep6_ink", "#050505", 0.08, spec=1.0)
    for i in range(5):
        d = k.sphere(0.16, (0, 0, 0), "#050505", scale=(1, 1, 1.6), rough=0.08)
        d.data.materials.clear()
        d.data.materials.append(m)
        d.location = (0.1 * (i % 2), 0.05 * i, h)
        d["part"] = "drop_%d" % i
        d.hide_render = True
    pd = k.cyl(0.9, 0.04, (0, 0.2, 0.03), "#050505", sides=24, rough=0.08)
    pd.data.materials.clear()
    pd.data.materials.append(m)
    pd.scale = (0.01, 0.01, 1.0)
    pd["part"] = "puddle"


# ------------------------------------------------------------------ animation
def _key(ob, path, f, value, index=None):
    setattr(ob, path, value)
    if index is None:
        ob.keyframe_insert(path, frame=f)
    else:
        ob.keyframe_insert(path, index=index, frame=f)


def animate(root, anim, fps, parts):
    f = lambda t: int(round(t * fps)) + 1                                # noqa: E731
    R = math.radians
    body = (parts.get("pup_body") or [None])[0]
    head = (parts.get("pup_head") or [None])[0]
    jaw = (parts.get("pup_jaw") or [None])[0]
    tail = (parts.get("pup_tail") or [None])[0]
    legs = {nm: (parts.get("pup_leg_" + nm) or [None])[0] for nm in ("fl", "fr", "bl", "br")}
    for t in anim.get("drip", []):                                      # black drops fall, the puddle spreads
        for i in range(5):
            for o in parts.get("drop_%d" % i, []):
                t0 = t + 0.32 * i
                z0_ = o.location.z
                _key(o, "hide_render", max(1, f(t0) - 1), True)
                _key(o, "hide_render", f(t0), False)
                _key(o, "location", f(t0), (o.location.x, o.location.y, z0_), 2)
                _key(o, "location", f(t0 + 0.42), (o.location.x, o.location.y, 0.05), 2)
                _key(o, "hide_render", f(t0 + 0.45), True)
        for o in parts.get("puddle", []):
            _key(o, "scale", f(t + 0.42), (0.05, 0.05, 1.0))
            _key(o, "scale", f(t + 2.2), (1.0, 0.8, 1.0))
    if body is None:
        return
    z0 = body.location.z
    for key, P, amp, bob in (("trot", 12, 32, 0.07), ("run", 8, 48, 0.14)):
        for t0, t1 in anim.get(key, []):
            a, b = f(t0), f(t1)
            for fr in range(a, b + 1, 2):
                ph = 2 * math.pi * (fr - a) / P
                for nm, leg in legs.items():
                    if leg is None:
                        continue
                    s = 1 if nm in ("fl", "br") else -1
                    leg.rotation_euler = (R(amp * s * math.sin(ph)), 0, 0)
                    leg.keyframe_insert("rotation_euler", index=0, frame=fr)
                body.location.z = z0 + bob * abs(math.sin(ph))
                body.keyframe_insert("location", index=2, frame=fr)
            for leg in legs.values():
                if leg is not None:
                    _key(leg, "rotation_euler", b + 2, (0, 0, 0), 0)
            body.location.z = z0
            body.keyframe_insert("location", index=2, frame=b + 2)
    if head is not None:
        for t, deg in anim.get("tilt", []):
            head.keyframe_insert("rotation_euler", index=1, frame=max(1, f(t) - 5))
            _key(head, "rotation_euler", f(t), (head.rotation_euler.x, R(deg), head.rotation_euler.z), 1)
        for t, yaw in anim.get("look", []):
            head.keyframe_insert("rotation_euler", index=2, frame=max(1, f(t) - 5))
            _key(head, "rotation_euler", f(t), (head.rotation_euler.x, head.rotation_euler.y, R(yaw)), 2)
        for t in anim.get("bark", []):
            for df, hx, jx in ((-1, 0, 0), (1, -10, 30), (3, -4, 12), (5, 0, 0)):
                _key(head, "rotation_euler", f(t) + df, (R(hx), head.rotation_euler.y, head.rotation_euler.z), 0)
                if jaw is not None:
                    _key(jaw, "rotation_euler", f(t) + df, (R(jx), 0, 0), 0)
    for t0, t1 in anim.get("growl", []):
        a, b = f(t0), f(t1)
        _key(body, "location", a, (0, 0, z0), 2)
        _key(body, "location", a + 4, (0, 0, z0 - 0.2), 2)
        _key(body, "location", b, (0, 0, z0 - 0.2), 2)
        _key(body, "location", b + 6, (0, 0, z0), 2)
        if head is not None:
            _key(head, "rotation_euler", a, (0, head.rotation_euler.y, head.rotation_euler.z), 0)
            _key(head, "rotation_euler", a + 4, (R(12), head.rotation_euler.y, head.rotation_euler.z), 0)
            _key(head, "rotation_euler", b + 6, (0, head.rotation_euler.y, head.rotation_euler.z), 0)
        if jaw is not None:
            for fr in range(a + 4, b, 3):                                # snarling: the jaw quivers half open
                _key(jaw, "rotation_euler", fr, (R(10 + 5 * ((fr // 3) % 2)), 0, 0), 0)
            _key(jaw, "rotation_euler", b + 6, (0, 0, 0), 0)
    for t, hgt, dur in anim.get("jump", []):
        a = f(t)
        n = max(4, int(dur * fps))
        for j in range(0, n + 1, 2):
            u = j / n
            body.location.z = z0 + 4 * hgt * u * (1 - u)
            body.rotation_euler.x = R(-25 * (1 - 2 * u))
            body.keyframe_insert("location", index=2, frame=a + j)
            body.keyframe_insert("rotation_euler", index=0, frame=a + j)
            for nm, leg in legs.items():                                 # front legs reach, back legs push
                if leg is not None:
                    _key(leg, "rotation_euler", a + j, (R((55 if nm[0] == "f" else -55) * (1 if u < 0.85 else 0)),
                                                       0, 0), 0)
        _key(body, "rotation_euler", a + n + 2, (0, 0, 0), 0)
    for t0, t1 in anim.get("shiver", []):
        a, b = f(t0), f(t1)
        for fr in range(a, b + 1):
            body.location.x = 0.04 * (1 if fr % 2 else -1)
            body.keyframe_insert("location", index=0, frame=fr)
        _key(body, "location", b + 1, (0, 0, z0), 0)
        if tail is not None:
            if tail.animation_data:
                tail.animation_data_clear()
            _key(tail, "rotation_euler", a, (R(-55), 0, 0))
            _key(tail, "rotation_euler", a + 4, (R(60), 0, 0))           # tucked between the legs
            _key(tail, "rotation_euler", b, (R(60), 0, 0))
        if head is not None:
            _key(head, "rotation_euler", a + 4, (R(18), head.rotation_euler.y, head.rotation_euler.z), 0)
            _key(head, "rotation_euler", b, (R(18), head.rotation_euler.y, head.rotation_euler.z), 0)
            _key(head, "rotation_euler", b + 6, (0, head.rotation_euler.y, head.rotation_euler.z), 0)
    for t0, t1 in anim.get("sleep", []):                                # lies down, chin on the paws, eyes shut
        a, b = f(t0), f(t1)
        for fr, px, dz, hx in ((a, 0, 0, 0), (a + 8, 0, -0.5, 16), (b, 0, -0.5, 16), (b + 8, 0, 0, 0)):
            _key(body, "location", fr, (0, 0, z0 + dz), 2)
            if head is not None:
                _key(head, "rotation_euler", fr, (R(hx), head.rotation_euler.y, head.rotation_euler.z), 0)
        for nm, leg in legs.items():
            if leg is not None:
                rx = 80 if nm[0] == "f" else -80                       # front paws forward, back legs tucked
                for fr, v in ((a, 0), (a + 8, rx), (b, rx), (b + 8, 0)):
                    _key(leg, "rotation_euler", fr, (R(v), 0, 0), 0)
        for o in parts.get("pup_lid", []):
            if a + 5 > 1:
                _key(o, "hide_render", a + 5, True)
            _key(o, "hide_render", max(1, a + 6), False)
            _key(o, "hide_render", b + 6, True)
    for t0, t1 in anim.get("sit", []):
        a, b = f(t0), f(t1)
        for fr, px, dz in ((a, 0, 0), (a + 6, 28, -0.25), (b, 28, -0.25), (b + 6, 0, 0)):
            _key(body, "rotation_euler", fr, (R(px), 0, 0), 0)
            _key(body, "location", fr, (0, 0, z0 + dz), 2)
        for nm in ("bl", "br"):
            if legs[nm] is not None:
                for fr, rx in ((a, 0), (a + 6, -70), (b, -70), (b + 6, 0)):
                    _key(legs[nm], "rotation_euler", fr, (R(rx), 0, 0), 0)


PL.BUILDERS.update(puppy=puppy, puppy_held=puppy_held, pet_held=pet_held, letter_pet=letter_pet,
                   dog_pack=dog_pack, rain=rain, police_glow=police_glow,
                   cardboard_box=cardboard_box, black_drip=black_drip)
