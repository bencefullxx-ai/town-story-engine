"""Episode 001 story props (Never Buy Ice Cream After Sunset), registered into proplib.BUILDERS on import.

Pictures come from assets/generated/story/<name>.png (bounce/tools/make_story_papers.py). Front = +y (the camera
side), base at z = 0, 1 unit = 1 stud. Sizes for framing / placing are in core/propinfo.py.

    poster            a paper poster on a thin board (opts image: missing_oliver, missing_jake_old, ...)
    paper             a sheet lying flat, picture up (opts image: newspaper_old, crayon_drawing; w = width)
    rule_sign         NO ICE CREAM AFTER SUNSET on a post (opts rusty, lawn = a small sign on a stake)
    evidence_board    the officer's corkboard: missing posters, the truck photo, notes, the town map, red string
    banner            the mayor's banner between two poles (anim "unroll": [t0, t1])
    podium            wooden podium with the town seal and two microphones
    cassette          the officer's cassette recorder (anim "spin": [[t0, t1]] turns the reels)
    bedside_clock     digital clock "10:59" -> "11:00" (anim "flip": t)
    piggy_bank        a pink piggy bank
    money             a five-dollar bill
    cone              an ice cream cone (opts melted: unfinished, melting, a puddle under it)
    flashlight        a flashlight with a real spot beam (opts on)
    music_note        a glowing music note carrying a faint face (opts kid: oliver, mia, lucas, jake)
    police_car        white / black police car with a light bar that flashes (and lights the street) at night
    frost_marks       frost patches and tyre tracks left on the road where the truck stood
"""
import math
import os

import bpy

import proplib as PL
import sets_school as K
import street_kit as T

R90 = math.radians(90)
STORY = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets",
                     "generated", "story")
_MATS = {}


def image_mat(name, emit=0.0, rough=0.85):
    key = (name, emit)
    if key in _MATS:
        return _MATS[key]
    mat = bpy.data.materials.new("img_" + name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(STORY, name + ".png"), check_existing=True)
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    _MATS[key] = mat
    return mat


def image_plane(k, name, w, h, loc, rot=(0, 0, 0), emit=0.0, part=None):
    """a w x h picture facing +y (rot turns it), its centre at loc."""
    me = bpy.data.meshes.new("img_" + name)
    v = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]
    me.from_pydata(v, [], [(1, 0, 3, 2)])                               # normal +y
    uv = me.uv_layers.new(name="UVMap")
    U = {0: (1.0, 0.0), 1: (0.0, 0.0), 2: (0.0, 1.0), 3: (1.0, 1.0)}   # seen from +y: -x is the viewer's right
    for loop in me.loops:
        uv.data[loop.index].uv = U[loop.vertex_index]
    me.materials.append(image_mat(name, emit))
    ob = bpy.data.objects.new("img_" + name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    if part:
        ob["part"] = part
    return ob


def _text(k, body, loc, size, color, rotz=180, emit=0.0, extrude=0.03, part=None):
    t = K.text(body, loc, size, color, rot=(R90, 0, math.radians(rotz)), extrude=extrude, emit=emit)
    t.parent = k.root
    if part:
        t["part"] = part
    return t


def _pivot(k, name, loc):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.parent = k.root
    e.location = loc
    e["part"] = name
    return e


def _under(ob, pivot):
    loc = ob.location.copy()
    ob.parent = pivot
    ob.location = loc - pivot.location


# ------------------------------------------------------------------ paper
def poster(k, image="missing_oliver", w=1.8, h=2.4):
    k.box((w + 0.08, 0.06, h + 0.08), (0, -0.03, h / 2), "#d9d4c8", rough=0.9, bevel=0.0)
    image_plane(k, image, w, h, (0, 0.005, h / 2))
    for x in (-w / 2 + 0.15, w / 2 - 0.15):                           # staples / tape
        k.box((0.22, 0.03, 0.08), (x, 0.03, h - 0.12), "#c9ccd2", rough=0.3, bevel=0.0)


def paper(k, image="newspaper_old", w=2.4, aspect=None):
    if aspect is None:
        im = bpy.data.images.load(os.path.join(STORY, image + ".png"), check_existing=True)
        aspect = im.size[1] / max(1, im.size[0])
    h = w * aspect
    image_plane(k, image, w, h, (0, 0, 0.09), rot=(90, 0, 0))         # picture up (on top of a road), top -y


def rule_sign(k, rusty=False, lawn=False):
    img = "sign_rule_rusty" if rusty else "sign_rule"
    if lawn:                                                           # a small sign on a stake in a lawn
        k.box((0.2, 0.2, 2.6), (0, -0.12, 1.3), "#8a6a46", rough=0.9)
        k.box((2.5, 0.1, 1.9), (0, -0.02, 2.9), "#f4f2ec", rough=0.6, bevel=0.02)
        image_plane(k, img, 2.4, 1.8, (0, 0.035, 2.9))
        return
    post = "#7a5a3c" if rusty else "#9aa1aa"
    k.box((0.35, 0.35, 8.4), (0, -0.25, 4.2), post, rough=0.6 if rusty else 0.35)
    k.box((4.2, 0.12, 3.2), (0, -0.02, 6.6), "#8a8f96" if not rusty else "#6e4a2e", rough=0.5, bevel=0.04)
    image_plane(k, img, 4.0, 3.0, (0, 0.045, 6.6))


def evidence_board(k, posters=("missing_oliver", "missing_mia", "missing_lucas")):
    """corkboard 9 x 5.2 hung with its bottom at z = 0 (mount it on a wall at the height you want)."""
    k.box((9.4, 0.25, 5.6), (0, -0.12, 2.8), "#5b3a22", rough=0.6)
    k.box((9.0, 0.1, 5.2), (0, 0.02, 2.8), "#c49a63", rough=0.95, bevel=0.0)
    pins = []
    for i, nm in enumerate(posters):
        x = -3.4 + i * 1.9
        image_plane(k, nm, 1.5, 2.0, (x, 0.09, 3.7 - (i % 2) * 0.25), rot=(0, (i - 1) * 3, 0))
        pins.append((x, 4.55 - (i % 2) * 0.25))
    image_plane(k, "truck_photo", 1.7, 1.5, (2.9, 0.09, 3.9), rot=(0, -4, 0))
    pins.append((2.9, 4.5))
    image_plane(k, "town_map", 2.6, 1.95, (2.6, 0.08, 1.45))
    pins.append((2.6, 2.2))
    image_plane(k, "note_11pm", 1.1, 1.1, (-2.6, 0.1, 1.2), rot=(0, 5, 0))
    image_plane(k, "note_melody", 1.1, 1.1, (-0.6, 0.1, 1.15), rot=(0, -6, 0))
    pins += [(-2.6, 1.6), (-0.6, 1.55)]
    for (x, z) in pins:
        k.sphere(0.1, (x, 0.2, z), "#d62828", rough=0.4)
    for a, b in ((0, 3), (1, 3), (2, 3), (3, 4), (0, 5), (1, 6), (2, 4)):  # red string pin to pin
        (x0, z0), (x1, z1) = pins[a], pins[b]
        L = math.hypot(x1 - x0, z1 - z0)
        ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
        k.box((L, 0.03, 0.04), ((x0 + x1) / 2, 0.22, (z0 + z1) / 2), "#c1121f", rot=(0, -ang, 0), rough=0.6,
              bevel=0.0)


def banner(k, w=12.0, h=2.6, top=9.0):
    for x in (-w / 2 - 0.3, w / 2 + 0.3):
        k.cyl(0.18, top + 0.6, (x, 0, (top + 0.6) / 2), "#c9a24a", rough=0.3)
        k.sphere(0.32, (x, 0, top + 0.75), "#e2bc5c", rough=0.3)
    roll = _pivot(k, "banner_roll", (0, 0, top))                       # scale z 0 -> 1 unrolls it downward
    ob = image_plane(k, "banner_rule", w, h, (0, 0.02, top - h / 2))
    _under(ob, roll)
    bar = k.cyl(0.14, w + 0.6, (0, 0.02, top), "#7a5a3c", rot=(0, 90, 0), rough=0.6)
    bar.name = "banner_bar"


def podium(k):
    """chest-high for a Roblox adult (top at 3.0): the speaker's face stays clear; microphones at the sides."""
    k.box((2.8, 1.8, 2.8), (0, 0, 1.4), "#6b4428", rough=0.55)
    k.box((3.2, 2.2, 0.22), (0, -0.1, 2.9), "#7a5030", rough=0.5, rot=(-8, 0, 0))
    k.cyl(0.62, 0.08, (0, 0.92, 1.6), "#e2bc5c", rot=(90, 0, 0), rough=0.3)        # the town seal
    k.cyl(0.44, 0.1, (0, 0.95, 1.6), "#2f5f9e", rot=(90, 0, 0), rough=0.4)
    for x in (-1.0, 1.0):                                                         # two microphones, aimed in
        k.cyl(0.05, 1.1, (x, 0.2, 3.4), "#2a2d33", rot=(-30, x * 18, 0), rough=0.4)
        k.sphere(0.16, (x * 0.82, -0.12, 3.95), "#3a3f48", rough=0.5)


def cassette(k):
    k.box((1.6, 1.0, 0.5), (0, 0, 0.25), "#2b2d33", rough=0.45)
    k.box((1.1, 0.06, 0.32), (0, 0.5, 0.3), "#1a1c20", rough=0.2)
    for i, c in enumerate(("#c9ccd2", "#c9ccd2", "#d62828", "#c9ccd2")):
        k.box((0.2, 0.25, 0.08), (-0.45 + i * 0.3, 0.3, 0.53), c, rough=0.3, bevel=0.0)
    k.box((1.1, 0.5, 0.04), (0, -0.15, 0.51), "#6f8fae", rough=0.2, emit=0.2)  # the cassette window
    for x in (-0.3, 0.3):
        p = _pivot(k, "reel", (x, -0.15, 0.53))
        for a in (0, 60, 120):
            ob = k.box((0.32, 0.05, 0.04), (x, -0.15, 0.53), "#f2f2ec", rot=(0, 0, a), bevel=0.0)
            _under(ob, p)


def bedside_clock(k):
    k.box((1.3, 0.6, 0.7), (0, 0, 0.35), "#1f2228", rough=0.4)
    k.box((1.1, 0.04, 0.45), (0, 0.3, 0.37), "#0b0c0f", rough=0.2)
    _text(k, "10:59", (0, 0.33, 0.25), 0.36, "#ff2a2a", emit=6.0, part="time_a")
    t = _text(k, "11:00", (0, 0.33, 0.25), 0.36, "#ff2a2a", emit=6.0, part="time_b")
    t.hide_render = True


def piggy_bank(k):
    pink = "#f4a3bd"
    k.sphere(0.6, (0, 0, 0.68), pink, scale=(1.0, 1.35, 0.95), rough=0.35)
    k.cyl(0.24, 0.22, (0, 0.82, 0.7), "#f08aa9", rot=(90, 0, 0), rough=0.35)
    for x in (-0.09, 0.09):
        k.box((0.06, 0.03, 0.09), (x, 0.94, 0.7), "#7a3a4c", bevel=0.0)
        k.box((0.1, 0.03, 0.1), (x * 3.2, 0.62, 0.98), "#1a1a1a", bevel=0.0)       # eyes
        k.box((0.2, 0.1, 0.22), (x * 3.4, 0.4, 1.26), pink, rot=(20, 0, 0))        # ears
    for x in (-0.32, 0.32):
        for y in (-0.42, 0.42):
            k.cyl(0.12, 0.3, (x, y, 0.15), "#f08aa9", rough=0.4)
    k.box((0.45, 0.08, 0.04), (0, 0, 1.32), "#3a2a2e", bevel=0.0)                 # coin slot


def money(k):
    k.box((1.0, 0.45, 0.02), (0, 0, 0.01), "#9fc99a", rough=0.8, bevel=0.0)
    k.box((0.84, 0.32, 0.005), (0, 0, 0.022), "#7fb37a", rough=0.8, bevel=0.0)
    _text(k, "5", (0.36, 0, 0.03), 0.22, "#2f5f3a", rotz=180, extrude=0.005).rotation_euler = (0, 0, 0)
    _text(k, "5", (-0.36, 0, 0.03), 0.22, "#2f5f3a", rotz=180, extrude=0.005).rotation_euler = (0, 0, 0)
    k.cyl(0.11, 0.01, (0, 0, 0.026), "#5e8f5a", rough=0.8)


def cone(k, melted=False):
    k.cyl(0.04, 0.9, (0, 0, 0.45), "#d9a45a", r2=0.3, sides=14, rough=0.7)
    for i in range(4):
        k.box((0.03, 0.62, 0.02), (0, 0, 0.3 + i * 0.16), "#b07a36", rot=(0, 0, 45 + i * 30), bevel=0.0)
    if melted:                                                         # unfinished: half a scoop, drips, a puddle
        k.sphere(0.3, (0, 0, 0.98), "#ff8fb1", scale=(1.0, 1.0, 0.55), rough=0.3)
        for a in (20, 140, 260):
            x, y = 0.26 * math.cos(math.radians(a)), 0.26 * math.sin(math.radians(a))
            k.cyl(0.05, 0.3, (x, y, 0.78), "#ff8fb1", rough=0.3)
        k.cyl(0.55, 0.02, (0.25, 0.1, 0.01), "#ff9fc0", rough=0.15)
    else:
        k.sphere(0.34, (0, 0, 1.05), "#ff8fb1", rough=0.35)
        k.sphere(0.06, (0.05, 0.05, 1.4), "#d8263c", rough=0.3)


def flashlight(k, on=True):
    k.cyl(0.13, 0.9, (0, 0, 0), "#2a2d33", rot=(90, 0, 0), rough=0.4)
    k.cyl(0.2, 0.25, (0, 0.55, 0), "#3a3f48", rot=(90, 0, 0), rough=0.4)
    k.cyl(0.17, 0.02, (0, 0.68, 0), "#fff6d8", rot=(90, 0, 0), emit=8.0 if on else 0.0)
    if on:
        L = bpy.data.lights.new("flashlight", "SPOT")
        L.energy = 900.0
        L.spot_size = math.radians(28)
        L.spot_blend = 0.6
        L.color = (1.0, 0.95, 0.82)
        L.shadow_soft_size = 0.1
        ob = bpy.data.objects.new("flashlight", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = k.root
        ob.location = (0, 0.7, 0)
        ob.rotation_euler = (math.radians(-90), 0, 0)                  # spot points along +y


def music_note(k, kid="oliver", glow=0.9):
    col = "#ffd6f0"
    k.sphere(0.42, (0, 0, 0.42), col, scale=(1.2, 0.5, 0.9), emit=glow, rough=0.3)
    k.box((0.1, 0.1, 1.5), (0.45, 0, 1.15), col, emit=glow, bevel=0.0)
    k.box((0.5, 0.1, 0.16), (0.68, 0, 1.82), col, rot=(0, 25, 0), emit=glow, bevel=0.0)
    image_plane(k, "face_" + kid, 0.5, 0.5, (0, 0.23, 0.42), emit=0.7)               # a faint face on the note


def police_car(k, night=True):
    before = set(bpy.data.objects)
    T.car(0.0, 0.0, 0, "#f4f4f2", kind="police", name=k.name, night=night)
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not k.root:
            ob.parent = k.root
    if night:                                                          # red / blue light on the street around it
        for i, col in enumerate(((1.0, 0.15, 0.18), (0.2, 0.35, 1.0))):
            L = bpy.data.lights.new("police_light", "POINT")
            L.energy = 2500.0
            L.color = col
            L.shadow_soft_size = 0.6
            ob = bpy.data.objects.new("police_light", L)
            bpy.context.scene.collection.objects.link(ob)
            ob.parent = k.root
            ob.location = (0.0, -1.2 if i == 0 else 1.2, 7.0)
            ob["police_light"] = i
            ob["police_on"] = 2500.0


def frost_marks(k):
    for y in (-3.0, 3.0):                                              # tyre tracks
        k.box((26.0, 1.2, 0.02), (0, y, 0.08), "#2a2c30", rough=0.95, bevel=0.0)
    for (x, y, s) in ((-8, 0.5, 1.1), (-2, -1.0, 1.5), (5, 0.8, 1.3), (10, -0.6, 0.9), (-12, -0.4, 0.8),
                      (-5, 1.6, 0.6), (2, -2.2, 0.7), (8, 2.0, 0.5)):
        k.cyl(s, 0.02, (x, y, 0.09), "#cfe3f0", rough=0.25, sides=9)                  # thin frost, no glow


PL.BUILDERS.update(poster=poster, paper=paper, rule_sign=rule_sign, evidence_board=evidence_board, banner=banner,
                   podium=podium, cassette=cassette, bedside_clock=bedside_clock, piggy_bank=piggy_bank,
                   money=money, cone=cone, flashlight=flashlight, music_note=music_note, police_car=police_car,
                   frost_marks=frost_marks)


def animate(root, anim, fps, parts):
    """the Episode 001 props' animations (called from proplib_story.animate): unroll [[t0, t1]] (banner),
    spin [[t0, t1]] (cassette reels), flip [t] (clock 10:59 -> 11:00)."""
    f = lambda t: int(round(t * fps)) + 1                                # noqa: E731
    for t0, t1 in anim.get("unroll", []):
        for o in parts.get("banner_roll", []):
            o.scale = (1, 1, 0.02)
            o.keyframe_insert("scale", frame=1)
            o.keyframe_insert("scale", frame=f(t0))
            o.scale = (1, 1, 1)
            o.keyframe_insert("scale", frame=f(t1))
    for t0, t1 in anim.get("spin", []):
        for o in parts.get("reel", []):
            for i in range(int((t1 - t0) * fps) + 1):
                o.rotation_euler = (0, 0, -i * 0.35)
                o.keyframe_insert("rotation_euler", frame=f(t0) + i)
    for t in anim.get("flip", []):
        for nm, before in (("time_a", False), ("time_b", True)):
            for o in parts.get(nm, []):
                o.hide_render = before
                o.keyframe_insert("hide_render", frame=1)
                o.keyframe_insert("hide_render", frame=f(t) - 1)
                o.hide_render = not before
                o.keyframe_insert("hide_render", frame=f(t))
