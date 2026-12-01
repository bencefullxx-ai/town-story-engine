"""Episode 004 story props (The World's Most Useless Superpower), registered into proplib.BUILDERS on import.

Front = +y (the camera side), base at z = 0, 1 unit = 1 stud. Sizes are in core/propinfo.py.

    potato         a lumpy potato, 4 x 2.8 x 2.4 at scale 1 (prop "scale": 4 = arena size, 14 = the meteor)
    potato_small   one in the hand
    party_table    the birthday table: cloth, a two-tier cake with "18" candles, plates, cups, presents
    balloons       a bunch of balloons on strings
    concrete_wall  a grey wall 6 x 1.2 x 5; anim "smash" [t]: it bursts into chunks that fly and land
    fire           flames that flicker all the time (+ an orange light); anim "out" [t]: gone
    smoke          a column of dark smoke puffs rising all the time
    burning_building  a two-storey brick building on fire: lit windows, flames, smoke, a side EMERGENCY EXIT
                   blocked by rubble; anim "clear" [t]: the rubble vanishes and the exit door swings open
    meteor         a burning rock with glowing cracks, a flame tail (local -y and up) and a strong orange light
    laser_beams    two red laser beams from the origin along +y (opts L), with a glow and a hot tip
    fryer          a deep fryer: golden oil, a basket of fries, bubbles
    fries_box      a red box of fries (hand)
    fries_pile     a mountain of fries (the giant potato, cooked)
    tv_wall        a wall TV with a picture (opts image)
    jumbotron      the stadium's big screen on two posts (opts images [...]); anim "screen" [[t, i]]: picture i
    judges_table   a long judges' table with a JUDGES skirt and three cards; anim "cards" [[t, "score_10", ...]]
    signup_desk    a table with the competition banner on its front, a clipboard and a pen
    clipboard      the sign-up sheet on a clipboard (hand)
    confetti       coloured paper (opts w, d, h, n); anim "fall" [[t0, t1]]: it rains down fluttering
    streak         a speed streak (long glowing line) to move along a path behind a runner / flyer
    aura           a golden glow (opts r) that pulses, with a warm light
    tp_ring        a teleport ring of light; anim "pop" [t]: it flashes open and shut
    homework_desk  a small desk with the A+ homework and a pencil; a ball frozen in mid-air beside it
    can_fence      a fence with five tin cans; anim "zap" [[t, i]]: can i is blasted off the fence
"""
import math
import random

import bpy

import proplib as PL
import proplib_ep001 as E1
import sets as S

POTATO = "#b5793f"
POTATO_D = "#6b4423"


def _fcurves(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []                                                     # Blender 4.4+ layered actions
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out += list(bag.fcurves)
    return out


def _wobble(ob, path, index, strength, scale=6.0):
    ob.keyframe_insert(path, index=index, frame=1)
    for fc in _fcurves(ob):
        if fc.data_path == path and fc.array_index == index:
            m = fc.modifiers.new("NOISE")
            m.strength = strength
            m.scale = scale
            m.phase = random.uniform(0, 100)


def _cycle(ob, keys, path="location"):
    """keys [(frame, value-tuple)]: one cycle, then repeated forever (F-curve cycles)."""
    for f, v in keys:
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=f)
    for fc in _fcurves(ob):
        if fc.data_path == path:
            fc.modifiers.new("CYCLES")
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def _light(k, name, loc, energy, color, size=0.5, part=None):
    lt = bpy.data.lights.new(name, "POINT")
    lt.energy = energy
    lt.color = color
    lt.shadow_soft_size = size
    lo = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = k.root
    lo.location = loc
    if part:
        lo["part"] = part
    return lo


# ------------------------------------------------------------------ potatoes
def potato(k, seed=7):
    rs = random.Random(seed)
    lumps = [((0, 0, 1.2), (2.0, 1.35, 1.15)), ((-0.9, 0.05, 1.15), (1.2, 1.15, 1.0)),
             ((0.95, -0.05, 1.18), (1.15, 1.1, 1.0)), ((0.2, 0.25, 1.4), (1.1, 1.0, 0.9))]
    for (x, y, z), (a, b, c) in lumps:
        k.sphere(1.0, (x, y, z), POTATO, scale=(a, b, c), rough=0.85)
    for i in range(11):                                         # eyes and spots
        u = rs.uniform(0, 2 * math.pi)
        v = rs.uniform(-0.6, 0.9)
        x = 1.85 * math.cos(u) * math.cos(v)
        y = 1.25 * math.sin(u) * math.cos(v)
        z = 1.2 + 1.08 * math.sin(v)
        k.sphere(0.09 + rs.uniform(0, 0.06), (x, y, z), POTATO_D, scale=(1, 1, 0.55), rough=0.9)
    for i in range(6):                                          # lighter dusty patches
        u = rs.uniform(0, 2 * math.pi)
        k.sphere(0.25, (1.6 * math.cos(u), 1.05 * math.sin(u), 1.0 + rs.uniform(-0.4, 0.5)), "#c99560",
                 scale=(1, 1, 0.35), rough=0.95)


def potato_small(k):
    sk = PL.Kit("potato_small_inner")
    potato(sk)
    sk.root.parent = k.root
    sk.root.scale = (0.2, 0.2, 0.2)


# ------------------------------------------------------------------ the birthday
def party_table(k):
    k.box((6.4, 3.2, 0.22), (0, 0, 2.5), "#f8f6f2", rough=0.8, bevel=0.06)          # the cloth
    k.box((6.5, 3.3, 0.9), (0, 0, 2.05), "#ffd6e7", rough=0.9, bevel=0.04)          # skirt
    for sx in (-2.8, 2.8):
        for sy in (-1.3, 1.3):
            k.cyl(0.14, 1.6, (sx, sy, 0.8), "#8b5e3c")
    k.cyl(1.05, 0.8, (0, 0, 3.0), "#ffffff", rough=0.6)                             # the cake
    k.cyl(1.08, 0.12, (0, 0, 3.38), "#ff6fae", rough=0.5)
    k.cyl(0.72, 0.7, (0, 0, 3.75), "#ff9ac8", rough=0.6)
    k.cyl(0.74, 0.1, (0, 0, 4.1), "#ffffff")
    for x in (-0.25, 0.25):
        k.cyl(0.06, 0.5, (x, 0, 4.4), "#38bdf8")
        k.sphere(0.09, (x, 0, 4.74), "#ffcf4a", scale=(1, 1, 1.6), emit=6.0)
    E1._text(k, "18", (0, 0.76, 3.75), 0.42, "#ffffff", rotz=180)
    for x, y in ((-2.2, 0.6), (2.2, 0.6), (-2.2, -0.6), (2.2, -0.6), (-1.1, 1.0), (1.1, 1.0)):
        k.cyl(0.42, 0.06, (x, y, 2.64), "#ffffff")
        k.cyl(0.22, 0.5, (x * 0.85, y - 0.35 if y > 0 else y + 0.35, 2.86), "#60a5fa" if x < 0 else "#f97316")
    for x, c, s in ((4.0, "#a855f7", 1.1), (4.6, "#22c55e", 0.8), (-4.1, "#facc15", 1.0)):
        k.box((s, s, s), (x, 0.4, s / 2), c, bevel=0.04)
        k.box((s + 0.04, 0.16, s + 0.04), (x, 0.4, s / 2), "#ffffff", bevel=0.0)


def balloons(k):
    cols = ["#ef4444", "#f59e0b", "#3b82f6", "#22c55e", "#a855f7"]
    for i, c in enumerate(cols):
        a = i * 1.3
        x, y, z = math.cos(a) * 0.6, math.sin(a) * 0.4, 6.0 + (i % 3) * 0.6
        k.sphere(0.65, (x, y, z), c, scale=(1, 1, 1.18), rough=0.25)
        k.cyl(0.02, z - 0.6, (x / 2, y / 2, (z - 0.6) / 2), "#e5e7eb")
    k.box((0.5, 0.5, 0.3), (0, 0, 0.15), "#9ca3af")


# ------------------------------------------------------------------ the challenges
def concrete_wall(k, w=6.0, h=5.0, d=1.2):
    rs = random.Random(5)
    wall = k.box((w, d, h), (0, 0, h / 2), "#9ca3af", rough=0.95, bevel=0.04)
    wall["part"] = "wall"
    for z in (h * 0.33, h * 0.66):
        s = k.box((w + 0.02, d + 0.02, 0.06), (0, 0, z), "#7c828c", bevel=0.0)
        s["part"] = "wall"
    for i in range(16):                                           # the chunks (hidden until the smash)
        cx = (i % 4 - 1.5) * w / 4 + rs.uniform(-0.2, 0.2)
        cz = (i // 4 + 0.5) * h / 4
        c = k.box((w / 4 * 0.9, d * 0.9, h / 4 * 0.9), (cx, 0, cz), "#9ca3af", rough=0.95, bevel=0.05)
        c["part"] = "chunk"
        c.hide_render = True
    k.box((w + 1.4, d + 1.4, 0.2), (0, 0, 0.1), "#6b7280", bevel=0.02)


def fire(k, s=1.0):
    rs = random.Random(11)
    for i, (x, y, hgt, r, c) in enumerate(((0, 0, 3.0, 0.9, "#ff5a1f"), (0.6, 0.2, 2.2, 0.6, "#ff7b1c"),
                                           (-0.6, -0.1, 2.4, 0.65, "#ff5a1f"), (0.1, 0.1, 1.9, 0.55, "#ffd23f"),
                                           (-0.3, 0.3, 1.4, 0.4, "#fff1a8"))):
        fl = k.cyl(r * s, hgt * s, (x * s, y * s, hgt * s / 2), c, r2=0.02, rough=0.5,
                   emit=8.0 if i < 3 else 12.0, bevel=0.0)
        fl["part"] = "flame"
        fl.visible_shadow = False
        _wobble(fl, "scale", 2, 0.35, 4.0 + i)
        _wobble(fl, "scale", 0, 0.15, 5.0 + i)
    lt = _light(k, "fire_light", (0, 0, 2.0 * s), 900.0 * s, (1.0, 0.45, 0.12), 1.0, part="flame")
    lt.data.keyframe_insert("energy", frame=1)
    for fc in _fcurves(lt.data):
        m = fc.modifiers.new("NOISE")
        m.strength = 400.0 * s
        m.scale = 3.0


def smoke(k, s=1.0, n=7, rise=14.0):
    mat = S.mat("ep4_smoke", "#3f3f46", 1.0)
    rs = random.Random(8)
    P = 72
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0 * s)
        ob = bpy.context.object
        bpy.ops.object.shade_smooth()
        ob.data.materials.append(mat)
        ob.parent = k.root
        ob.visible_shadow = False
        ob["part"] = "smoke"
        ph = int(i * P / n)
        x0, y0 = rs.uniform(-0.5, 0.5) * s, rs.uniform(-0.5, 0.5) * s
        keys = [(1 - ph, (x0, y0, 0.0)), (1 - ph + P, (x0 + rs.uniform(-1, 1) * s, y0, rise * s))]
        _cycle(ob, keys, "location")
        _cycle(ob, [(1 - ph, (0.6, 0.6, 0.6)), (1 - ph + P, (2.2, 2.2, 2.0))], "scale")


def burning_building(k):
    brick, trim = "#b4533c", "#f1e9dc"
    k.box((14.0, 8.0, 12.0), (0, -4.0, 6.0), brick, rough=0.9, bevel=0.05)
    k.box((14.6, 8.6, 0.6), (0, -4.0, 12.3), "#4b5563", bevel=0.04)
    for row, z in enumerate((3.4, 8.2)):
        for x in (-4.5, 0.0, 4.5):
            if row == 0 and x == 4.5:
                continue
            k.box((2.6, 0.25, 2.6), (x, 0.05, z), trim, bevel=0.03)
            win = k.box((2.2, 0.2, 2.2), (x, 0.12, z), "#ff9a3c", emit=3.5, bevel=0.0)
            win.visible_shadow = False
    k.box((3.0, 0.4, 4.2), (-0.2, 0.1, 2.1), "#3f2a1d", bevel=0.03)                 # the front door, on fire
    # the side emergency exit (front right) and the rubble that blocks it
    door = k.box((2.4, 0.2, 4.0), (4.5, 0.12, 2.0), "#15803d", bevel=0.03)
    door["part"] = "exit_door"
    sign = k.box((2.2, 0.15, 0.6), (4.5, 0.15, 4.5), "#16a34a", emit=2.5, bevel=0.0)
    E1._text(k, "EXIT", (4.5, 0.26, 4.36), 0.42, "#ffffff", rotz=180, emit=2.0)
    rs = random.Random(3)
    for i in range(9):
        r = k.box((rs.uniform(0.8, 1.6), rs.uniform(0.8, 1.4), rs.uniform(0.6, 1.2)),
                  (4.5 + rs.uniform(-1.3, 1.3), 1.0 + rs.uniform(-0.3, 0.5), 0.4 + (i % 3) * 0.6), "#6b7280",
                  rot=(rs.uniform(-15, 15), rs.uniform(-15, 15), rs.uniform(0, 90)), rough=0.95)
        r["part"] = "rubble"
    beam = k.box((4.2, 0.5, 0.5), (4.4, 1.0, 2.2), "#5b3a20", rot=(0, 28, 0))
    beam["part"] = "rubble"
    for x, z, sc in ((-4.5, 8.8, 0.8), (0.0, 9.0, 0.9), (-0.2, 4.4, 0.9), (-4.5, 4.0, 0.7), (5.5, 12.6, 1.1),
                     (-5.0, 12.6, 1.0)):
        fk = PL.Kit("bfire")
        fire(fk, sc)
        fk.root.parent = k.root
        fk.root.location = (x, 0.6 if z < 12 else -2.0, z - 1.0 if z < 12 else z)
    sk = PL.Kit("bsmoke")
    smoke(sk, 1.6, 8, 18.0)
    sk.root.parent = k.root
    sk.root.location = (0, -4.0, 12.6)


# ------------------------------------------------------------------ the meteor
def meteor(k, tail_only=False):
    rs = random.Random(21)
    if tail_only:                                                # just the flames (behind a potato: the thumbnail)
        for j, (r, L, c, e) in enumerate(((1.2, 6.5, "#ff4a10", 7.0), (0.85, 8.0, "#ff9a1f", 9.0),
                                          (0.5, 9.0, "#fff1a8", 12.0))):
            t = k.cyl(r, L, (0, -L / 2 * 0.8, L / 2 * 0.55), c, r2=0.02, rot=(-120, 0, 0), emit=e, bevel=0.0)
            t.visible_shadow = False
        _light(k, "meteor_light", (0, 0.0, 0.0), 2.0e6, (1.0, 0.5, 0.18), 1.0)
        return
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.0)
    ob = bpy.context.object
    for v in ob.data.vertices:
        n = v.co.normalized()
        bump = 1.0 + 0.09 * math.sin(7 * n.x + 2) * math.cos(5 * n.y) + rs.uniform(-0.03, 0.03)
        v.co = n * bump
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(S.mat("ep4_meteor_rock", "#3b2f2a", 0.95))
    ob.parent = k.root
    ob.location = (0, 0, 0)
    for i in range(34):                                           # glowing lava cracks
        a, b = rs.uniform(0, 2 * math.pi), rs.uniform(-1.2, 1.2)
        p = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
        c = k.box((0.6, 0.07, 0.07), (p[0] * 1.02, p[1] * 1.02, p[2] * 1.02), "#ff7b1c", emit=12.0,
                  rot=(rs.uniform(0, 180), rs.uniform(0, 180), rs.uniform(0, 180)), bevel=0.0)
        c.visible_shadow = False
    halo = k.sphere(1.25, (0, 0, 0), "#ff8a2a", emit=2.0)
    halo.visible_shadow = False
    halo.data.materials.clear()
    halo.data.materials.append(S.emit_mat("ep4_meteor_halo", "#ff5a00", 2.2, alpha=0.12))
    for j, (r, L, c, e) in enumerate(((1.2, 6.5, "#ff4a10", 7.0), (0.85, 8.0, "#ff9a1f", 9.0),
                                      (0.5, 9.0, "#fff1a8", 12.0))):
        t = k.cyl(r, L, (0, -L / 2 * 0.8, L / 2 * 0.55), c, r2=0.02, rot=(-120, 0, 0), emit=e, bevel=0.0)
        t.visible_shadow = False
        _wobble(t, "scale", 2, 0.12, 3.0 + j)
    _light(k, "meteor_light", (0, 0.0, 0.0), 2.0e6, (1.0, 0.5, 0.18), 1.0)


def laser_beams(k, L=12.0):
    for sx in (-0.28, 0.28):
        b = k.cyl(0.07, L, (sx, L / 2, 0), "#ff2a2a", rot=(-90, 0, 0), emit=18.0, bevel=0.0)
        b.visible_shadow = False
        g = k.cyl(0.22, L, (sx, L / 2, 0), "#ff3b30", rot=(-90, 0, 0), bevel=0.0)
        g.visible_shadow = False
        g.data.materials.clear()
        g.data.materials.append(S.emit_mat("ep4_laser_glow", "#ff2a2a", 3.0, alpha=0.3))
    tip = k.sphere(0.6, (0, L, 0), "#fff1a8", emit=14.0)
    tip.visible_shadow = False
    _light(k, "laser_light", (0, L - 0.5, 0), 3000.0, (1.0, 0.25, 0.2), 0.5)


# ------------------------------------------------------------------ the restaurant
def fryer(k):
    k.box((3.2, 2.2, 3.0), (0, 0, 1.5), "#c0c6cf", rough=0.3, bevel=0.06)
    k.box((2.8, 1.8, 0.1), (0, 0, 3.02), "#e3b23c", emit=0.6, rough=0.2, bevel=0.0)
    for i in range(7):
        b = k.sphere(0.12, (-1.1 + i * 0.36, (i % 3 - 1) * 0.45, 3.06), "#f6d27a", emit=0.8)
        _wobble(b, "location", 2, 0.06, 2.0)
    k.box((1.6, 1.1, 0.7), (0.3, 0.2, 3.45), "#9ca3af", rough=0.4, bevel=0.03)
    for i in range(9):
        k.box((0.12, 0.12, 0.9), (-0.25 + i * 0.13, 0.2 + (i % 2) * 0.2, 3.7), "#ffcf4a",
              rot=(0, 10 - i * 3, 0), bevel=0.02)
    k.cyl(0.07, 2.2, (0.3, 1.4, 3.9), "#1f2937", rot=(-70, 0, 0))
    k.box((3.0, 0.12, 0.5), (0, 1.12, 2.2), "#111827", bevel=0.0)


def fries_box(k):
    k.box((0.75, 0.45, 0.8), (0, 0, 0.4), "#e63946", bevel=0.04)
    for i in range(8):
        k.box((0.09, 0.09, 0.65), (-0.27 + i * 0.08, (i % 2 - 0.5) * 0.12, 0.9), "#ffcf4a",
              rot=(0, (i - 4) * 4, 0), bevel=0.01)


def fries_pile(k, n=220):
    rs = random.Random(31)
    for i in range(n):
        r = 6.0 * math.sqrt(rs.random())
        a = rs.uniform(0, 2 * math.pi)
        z = max(0.3, 6.0 * (1 - r / 6.4) + rs.uniform(-0.4, 0.4))
        k.box((0.5, 0.5, 3.0), (r * math.cos(a), r * math.sin(a), z), "#ffcf4a" if i % 5 else "#f2b632",
              rot=(rs.uniform(-80, 80), rs.uniform(-80, 80), rs.uniform(0, 180)), rough=0.6, bevel=0.08)
    k.cyl(6.6, 0.4, (0, 0, 0.2), "#e63946")


# ------------------------------------------------------------------ screens, desks, judges
def tv_wall(k, image="tv_news", w=5.6, h=3.15):
    k.box((w + 0.4, 0.3, h + 0.4), (0, 0, h / 2), "#111827", bevel=0.08)
    E1.image_plane(k, image, w, h, (0, 0.17, h / 2), emit=1.4)


def jumbotron(k, images=("screen_ch1",), w=16.0, h=9.0, z=10.0):
    for sx in (-w / 2 + 1.0, w / 2 - 1.0):
        k.box((0.8, 0.8, z), (sx, -0.6, z / 2), "#374151", bevel=0.04)
    k.box((w + 1.0, 0.6, h + 1.0), (0, 0, z + h / 2), "#111827", bevel=0.1)
    for i, im in enumerate(images):
        pl = E1.image_plane(k, im, w, h, (0, 0.32 + 0.01 * i, z + h / 2), emit=1.5)
        pl["part"] = "screen_%d" % i
        pl.hide_render = i != 0


def judges_table(k):
    k.box((9.0, 2.4, 0.2), (0, 0, 2.6), "#f8fafc", bevel=0.04)
    k.box((9.0, 0.2, 2.5), (0, 1.1, 1.25), "#1d4ed8", bevel=0.03)
    E1._text(k, "JUDGES", (0, 1.24, 1.2), 0.9, "#facc15", rotz=180)
    for x in (-3.0, 0.0, 3.0):
        k.cyl(0.05, 0.8, (x + 0.6, 0.3, 3.1), "#111827")
        k.sphere(0.13, (x + 0.6, 0.3, 3.55), "#111827")
        for j, im in enumerate(("score_10", "score_0", "score_1")):
            c = E1.image_plane(k, im, 1.2, 0.84, (x, 0.9, 3.4), rot=(-15, 0, 0), emit=0.3)
            c["part"] = "card_%d_%s" % (int(x / 3 + 1), im)
            c.hide_render = True


def signup_desk(k):
    k.box((6.0, 2.2, 0.2), (0, 0, 2.5), "#f8fafc", bevel=0.04)
    E1.image_plane(k, "comp_banner", 6.0, 1.4, (0, 1.12, 1.6))
    k.box((6.0, 0.1, 2.4), (0, 1.06, 1.2), "#1d4ed8", bevel=0.0)
    k.box((1.1, 1.5, 0.06), (-1.2, 0.2, 2.64), "#8b5e3c", bevel=0.01)
    E1.image_plane(k, "signup_sheet", 1.0, 1.36, (-1.2, 0.2, 2.68), rot=(-90, 0, 0))
    k.cyl(0.04, 1.0, (-0.4, 0.3, 2.66), "#111827", rot=(0, 90, 20))


def letter(k, image="rejected"):
    E1.image_plane(k, image, 1.2, 1.6, (0, 0, 0.8))
    k.box((1.22, 0.02, 1.62), (0, -0.02, 0.8), "#f4f1e8", rough=0.95, bevel=0.0)


def clipboard(k):
    k.box((1.1, 0.06, 1.5), (0, 0, 0.75), "#8b5e3c", bevel=0.01)
    E1.image_plane(k, "signup_sheet", 1.0, 1.36, (0, 0.04, 0.73))


def confetti(k, w=20.0, d=12.0, h=14.0, n=160):
    rs = random.Random(9)
    cols = ["#ef4444", "#f59e0b", "#3b82f6", "#22c55e", "#a855f7", "#ec4899", "#facc15"]
    for i in range(n):
        p = k.box((0.32, 0.03, 0.22), (rs.uniform(-w / 2, w / 2), rs.uniform(-d / 2, d / 2), h),
                  cols[i % len(cols)], emit=0.4, bevel=0.0)
        p["part"] = "confetti"
        p["fall"] = rs.uniform(0.75, 1.25)
        p.visible_shadow = False
        p.hide_render = True


def streak(k, L=7.0, color="#fef08a"):
    s = k.box((0.25, L, 0.25), (0, -L / 2, 0), color, bevel=0.0)
    s.data.materials.clear()
    s.data.materials.append(S.emit_mat("ep4_streak_" + color.strip("#"), color, 6.0, alpha=0.55))
    s.visible_shadow = False
    s2 = k.box((0.12, L * 0.8, 0.12), (0.5, -L * 0.4, 0.6), color, bevel=0.0)
    s2.data.materials.clear()
    s2.data.materials.append(S.emit_mat("ep4_streak_" + color.strip("#"), color, 6.0, alpha=0.55))
    s2.visible_shadow = False


def aura(k, r=1.2, color="#ffd23f"):
    a = k.sphere(r, (0, 0, 0), color, emit=4.0)
    a.data.materials.clear()
    a.data.materials.append(S.emit_mat("ep4_aura_" + color.strip("#"), color, 2.6, alpha=0.3))
    a.visible_shadow = False
    core = k.sphere(r * 0.4, (0, 0, 0), "#fff7cc", emit=6.0)
    core.visible_shadow = False
    for ob in (a, core):
        _wobble(ob, "scale", 0, 0.12, 3.0)
        _wobble(ob, "scale", 1, 0.12, 3.0)
        _wobble(ob, "scale", 2, 0.12, 3.0)
    _light(k, "aura_light", (0, 0, 0), 350.0, (1.0, 0.82, 0.35), 0.8)


def tp_ring(k, color="#22d3ee"):
    ring = k.torus(1.6, 0.12, (0, 0, 0.1), color, emit=10.0)
    ring["part"] = "ring"
    ring.visible_shadow = False
    col = k.cyl(1.5, 6.0, (0, 0, 3.0), color, bevel=0.0)
    col.data.materials.clear()
    col.data.materials.append(S.emit_mat("ep4_tp_" + color.strip("#"), color, 3.0, alpha=0.25))
    col["part"] = "ring"
    col.visible_shadow = False


def homework_desk(k):
    k.box((3.0, 2.0, 0.16), (0, 0, 2.3), "#c08552", bevel=0.03)
    for sx in (-1.3, 1.3):
        for sy in (-0.8, 0.8):
            k.cyl(0.08, 2.2, (sx, sy, 1.1), "#6b4423")
    E1.image_plane(k, "homework", 1.0, 1.25, (0.2, 0.0, 2.4), rot=(-90, 0, 0))
    for i in range(4):
        E1.image_plane(k, "homework", 1.0, 1.25, (-0.9, 0.1, 2.4 + 0.01 * i), rot=(-90, 0, 10 * i))
    k.cyl(0.05, 0.9, (0.6, 0.4, 2.45), "#facc15", rot=(0, 90, 30))
    k.sphere(0.6, (2.6, 1.2, 4.2), "#ef4444", rough=0.4)                           # a ball frozen in the air
    k.box((1.2, 0.05, 0.05), (2.6, 1.2, 4.2), "#ffffff", bevel=0.0)


def can_fence(k):
    for x in range(-4, 5, 2):
        k.box((0.3, 0.3, 3.2), (x, 0, 1.6), "#c08552", bevel=0.03)
    k.box((9.0, 0.3, 0.4), (0, 0, 2.6), "#c08552", bevel=0.03)
    k.box((9.0, 0.3, 0.4), (0, 0, 1.2), "#c08552", bevel=0.03)
    for i, x in enumerate((-3.2, -1.6, 0.0, 1.6, 3.2)):
        c = k.cyl(0.32, 0.9, (x, 0, 3.25), "#d1d5db", rough=0.25)
        c["part"] = "can_%d" % i
        lab = k.cyl(0.33, 0.45, (x, 0, 3.25), ["#ef4444", "#3b82f6", "#22c55e", "#f59e0b", "#a855f7"][i])
        lab["part"] = "can_%d" % i


# ------------------------------------------------------------------ animations
def animate(root, anim, fps, parts):
    f = lambda t: int(round(t * fps)) + 1                                # noqa: E731
    rs = random.Random(17)
    for t in anim.get("smash", []):                                      # the concrete wall bursts
        for o in parts.get("wall", []):
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=1)
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=f(t))
        for o in parts.get("chunk", []):
            p0 = o.location.copy()
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=1)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f(t))
            vx, vy, vz = rs.uniform(-6, 6), rs.uniform(4, 12), rs.uniform(4, 9)
            spin = (rs.uniform(-400, 400), rs.uniform(-400, 400), rs.uniform(-200, 200))
            n = int(1.4 * fps)
            for j in range(n + 1):
                tt = j / fps
                z = p0.z + vz * tt - 16.0 * tt * tt
                land = z <= 0.35
                if land:
                    z = 0.35
                o.location = (p0.x + vx * min(tt, 0.9), p0.y + vy * min(tt, 0.9), z)
                o.rotation_euler = tuple(math.radians(s * min(tt, 0.8)) for s in spin)
                o.keyframe_insert("location", frame=f(t) + j)
                o.keyframe_insert("rotation_euler", frame=f(t) + j)
    for t in anim.get("out", []):                                        # fire put out
        for o in parts.get("flame", []):
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=1)
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=f(t))
    for t in anim.get("clear", []):                                      # the exit is free (the rubble is a potato)
        for o in parts.get("rubble", []):
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=1)
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=f(t))
        for o in parts.get("exit_door", []):
            o.rotation_euler = (0, 0, 0)
            o.keyframe_insert("rotation_euler", frame=f(t) + 3)
            o.rotation_euler = (0, 0, math.radians(-100))
            o.keyframe_insert("rotation_euler", frame=f(t) + 10)
    for t, i in anim.get("screen", []):                                 # the big screen changes picture
        for nm, obs in parts.items():
            if nm.startswith("screen_"):
                for o in obs:
                    on = nm == "screen_%d" % int(i)
                    o.hide_render = not on
                    o.keyframe_insert("hide_render", frame=f(t))
    for entry in anim.get("cards", []):                                  # judges raise their cards
        t, picks = entry[0], entry[1:]
        for j, im in enumerate(picks):
            for o in parts.get("card_%d_%s" % (j, im), []):
                z = o.location.z
                o.hide_render = True
                o.keyframe_insert("hide_render", frame=1)
                o.hide_render = False
                o.keyframe_insert("hide_render", frame=f(t) + j * 3)
                o.location.z = z - 0.6
                o.keyframe_insert("location", index=2, frame=f(t) + j * 3)
                o.location.z = z + 0.6
                o.keyframe_insert("location", index=2, frame=f(t) + j * 3 + 5)
    for t0, t1 in anim.get("fall", []):                                  # confetti rain
        n = int((t1 - t0) * fps)
        for o in parts.get("confetti", []):
            p0 = o.location.copy()
            k = o.get("fall", 1.0)
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=1)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f(t0))
            ph = rs.uniform(0, 6.28)
            for j in range(0, n + 1, 2):
                tt = j / fps
                z = max(0.05, p0.z - 3.2 * k * tt)
                o.location = (p0.x + 0.6 * math.sin(3 * tt + ph), p0.y + 0.4 * math.cos(2.3 * tt + ph), z)
                o.rotation_euler = (math.radians(200 * tt * k), math.radians(140 * tt), math.radians(90 * tt))
                o.keyframe_insert("location", frame=f(t0) + j)
                o.keyframe_insert("rotation_euler", frame=f(t0) + j)
    for t in anim.get("pop", []):                                        # teleport ring flash
        for o in parts.get("ring", []):
            o.scale = (0.01, 0.01, 0.01)
            o.keyframe_insert("scale", frame=f(t) - 1)
            o.scale = (1.3, 1.3, 1.0)
            o.keyframe_insert("scale", frame=f(t) + 4)
            o.scale = (0.01, 0.01, 0.01)
            o.keyframe_insert("scale", frame=f(t) + 12)
    for t, i in anim.get("zap", []):                                     # a can blasted off the fence
        for o in parts.get("can_%d" % int(i), []):
            p0 = o.location.copy()
            n = int(0.9 * fps)
            o.keyframe_insert("location", frame=f(t))
            for j in range(1, n + 1, 2):
                tt = j / fps
                o.location = (p0.x + 2.5 * tt, p0.y - 6.0 * tt, p0.z + 7.0 * tt - 9.8 * tt * tt)
                o.rotation_euler = (math.radians(720 * tt), 0, math.radians(300 * tt))
                o.keyframe_insert("location", frame=f(t) + j)
                o.keyframe_insert("rotation_euler", frame=f(t) + j)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f(t) + n)
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=f(t) + n + 1)


PL.BUILDERS.update(potato=potato, potato_small=potato_small, party_table=party_table, balloons=balloons,
                   concrete_wall=concrete_wall, fire=fire, smoke=smoke, burning_building=burning_building,
                   meteor=meteor, laser_beams=laser_beams, fryer=fryer, fries_box=fries_box, fries_pile=fries_pile,
                   tv_wall=tv_wall, jumbotron=jumbotron, judges_table=judges_table, signup_desk=signup_desk,
                   clipboard=clipboard, letter=letter, confetti=confetti, streak=streak, aura=aura, tp_ring=tp_ring,
                   homework_desk=homework_desk, can_fence=can_fence)
