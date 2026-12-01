"""Episode 003 story props (Never Look at the Moon After Midnight), registered into proplib.BUILDERS on import.

Front = +y (the camera side), base at z = 0, 1 unit = 1 stud. Sizes are in core/propinfo.py.

    curtains      a lit window seen from the street with two curtains: anim "close" [[t0, t1]] slides them shut,
                  "dark" [t] turns the room light off (opts w, h: the window opening; glow colour)
    siren_pole    the town's emergency siren: a tall pole, three horn speakers, a red beacon that flashes while
                  anim "alarm" [[t0, t1]] runs
    planks        boards nailed across a window one by one: anim "nail" [t, t, ...] (one time per board)
    hammer        a claw hammer (hand)
    teddy_bear    a worn brown teddy bear sitting (placed; also "teddy" in the hand)
    newspaper     the 1986 MAPLE GAZETTE held open (hand)
    phone_big     a phone lying in close-up with a picture on its screen (opts image)
"""
import math

import bpy

import proplib as PL
import proplib_ep001 as E1
import sets as S


def curtains(k, w=4.0, h=4.4, glow="#ffcf7a", fabric="#7b2d43"):
    lamp = S.emit_mat("ep3_room_glow_%s" % glow.strip("#"), glow, 2.6)
    dark = S.mat("ep3_room_dark", "#0d1220", 0.2)
    g = k.box((w, 0.05, h), (0, -0.1, h / 2), "#ffffff", bevel=0.0)
    g.data.materials.clear()
    g.data.materials.append(lamp)
    g["part"] = "room_glow"
    d = k.box((w, 0.05, h), (0, -0.09, h / 2), "#0d1220", bevel=0.0)
    d.data.materials.clear()
    d.data.materials.append(dark)
    d["part"] = "room_dark"
    d.hide_render = True
    for side in (-1, 1):                                             # each curtain hangs from its outer edge
        piv = E1._pivot(k, "curtain_%s" % ("l" if side < 0 else "r"), (side * w / 2, 0.0, h / 2))
        c = k.box((w / 2 + 0.1, 0.1, h + 0.2), (side * (w / 2 - (w / 4 + 0.05)), 0.0, h / 2), fabric, rough=0.9,
                  bevel=0.02)
        E1._under(c, piv)
        piv.scale = (0.28, 1, 1)
    k.box((w + 0.8, 0.12, 0.16), (0, 0.05, h + 0.1), "#3a3a3a", bevel=0.0)    # rail


def siren_pole(k):
    k.cyl(0.32, 14.0, (0, 0, 7.0), "#7d848c", rough=0.4)
    k.box((2.2, 2.2, 0.6), (0, 0, 0.3), "#5c636b", rough=0.6)
    k.cyl(0.9, 1.0, (0, 0, 14.2), "#9aa1a9", rough=0.4)
    for a in (0, 120, 240):                                          # three horn speakers on top
        r = math.radians(a)
        x, y = math.sin(r) * 1.2, math.cos(r) * 1.2
        k.cyl(0.35, 1.6, (x, y, 13.6), "#c9ced4", rot=(90, 0, -a), r2=0.95, rough=0.35)
    b = k.sphere(0.55, (0, 0, 15.1), "#ff2a2a", emit=0.2)
    b["part"] = "beacon"
    lt = bpy.data.lights.new("siren_light", "POINT")
    lt.energy = 0.0
    lt.color = (1.0, 0.12, 0.08)
    lt.shadow_soft_size = 0.4
    lo = bpy.data.objects.new("siren_light", lt)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = k.root
    lo.location = (0, 0, 15.4)
    lo["part"] = "siren_light"
    k.box((1.6, 0.2, 1.0), (0, 0.4, 3.2), "#f4d03f", rough=0.5)       # a yellow warning plate
    E1._text(k, "!", (0, 0.52, 3.05), 0.8, "#1a1a1a", extrude=0.02)


def planks(k, w=6.4, h=5.4, n=4):
    for i in range(n):
        z = 0.6 + i * (h - 1.2) / max(1, n - 1)
        tilt = (-7, 5, -4, 8, -6)[i % 5]
        p = k.box((w, 0.28, 0.85), (0, 0, z), "#a87b4f", rot=(0, tilt, 0), rough=0.9, bevel=0.04)
        p["part"] = "plank_%d" % i
        for sx in (-1, 1):
            nail = k.cyl(0.07, 0.1, (sx * (w / 2 - 0.4), 0.16, z), "#3a3a3a", rot=(90, 0, 0), bevel=0.0)
            nail["part"] = "plank_%d" % i


def hammer(k):
    k.box((0.22, 0.22, 1.8), (0, 0, 0.0), "#8b5a2b", rough=0.7, bevel=0.04)
    k.box((0.9, 0.3, 0.3), (0.15, 0, 0.95), "#5f6368", rough=0.35, bevel=0.05)
    k.box((0.25, 0.25, 0.25), (0.55, 0, 0.95), "#4a4e52", rough=0.35, bevel=0.03)


def teddy_bear(k, scale=1.0, sitting=True):
    s = scale
    fur, dark = "#8a5a33", "#5b3a20"
    k.sphere(0.75 * s, (0, 0, 0.8 * s), fur, scale=(1.0, 0.85, 1.1), rough=0.95)       # body
    k.sphere(0.55 * s, (0, 0.05 * s, 1.85 * s), fur, rough=0.95)                       # head
    for sx in (-1, 1):
        k.sphere(0.2 * s, (sx * 0.42 * s, 0.0, 2.3 * s), fur, rough=0.95)               # ears
        k.sphere(0.12 * s, (sx * 0.42 * s, 0.08 * s, 2.32 * s), dark, rough=0.95)
        k.sphere(0.24 * s, (sx * 0.62 * s, 0.25 * s, 1.0 * s), fur, scale=(0.8, 1.2, 0.8), rough=0.95)   # arms
        k.sphere(0.28 * s, (sx * 0.38 * s, 0.55 * s, 0.25 * s), fur, scale=(0.9, 1.3, 0.8), rough=0.95)  # legs
        k.sphere(0.07 * s, (sx * 0.18 * s, 0.5 * s, 1.98 * s), "#101010", rough=0.2)    # eyes
    k.sphere(0.22 * s, (0, 0.45 * s, 1.78 * s), "#c9a27a", scale=(1.0, 0.8, 0.8), rough=0.9)  # muzzle
    k.sphere(0.07 * s, (0, 0.63 * s, 1.84 * s), "#101010", rough=0.2)                  # nose
    k.box((0.5 * s, 0.05 * s, 0.25 * s), (0.25 * s, 0.6 * s, 0.9 * s), "#d23b3b", rot=(0, 0, 0), bevel=0.0)  # bow


def teddy(k):
    teddy_bear(k, scale=0.45)


def newspaper(k):
    E1.image_plane(k, "newspaper_1986", 1.9, 2.53, (0, 0, 1.27))
    k.box((1.94, 0.02, 2.57), (0, -0.02, 1.27), "#d9d2bf", rough=0.95, bevel=0.0)


def missing_poster(k):
    E1.image_plane(k, "missing_emily", 1.5, 2.0, (0, 0, 1.0))
    k.box((1.54, 0.02, 2.04), (0, -0.02, 1.0), "#e8e2d2", rough=0.95, bevel=0.0)


def phone_big(k, image="phone_photo"):
    k.box((3.2, 0.35, 5.8), (0, 0, 2.9), "#16171b", rough=0.3, bevel=0.25)
    E1.image_plane(k, image, 2.9, 5.15, (0, 0.19, 2.9), emit=1.2)
    k.box((0.9, 0.06, 0.18), (0, 0.19, 5.62), "#000000", bevel=0.0)


def animate(root, anim, fps, parts):
    f = lambda t: int(round(t * fps)) + 1                                # noqa: E731
    for t0, t1 in anim.get("close", []):
        for nm in ("curtain_l", "curtain_r"):
            for o in parts.get(nm, []):
                o.scale = (0.28, 1, 1)
                o.keyframe_insert("scale", frame=1)
                o.keyframe_insert("scale", frame=f(t0))
                o.scale = (1.0, 1, 1)
                o.keyframe_insert("scale", frame=f(t1))
    for t in anim.get("dark", []):
        for nm, before in (("room_glow", False), ("room_dark", True)):
            for o in parts.get(nm, []):
                o.hide_render = before
                o.keyframe_insert("hide_render", frame=1)
                o.keyframe_insert("hide_render", frame=f(t) - 1)
                o.hide_render = not before
                o.keyframe_insert("hide_render", frame=f(t))
    for t0, t1 in anim.get("alarm", []):
        for o in parts.get("siren_light", []):
            n0, n1 = f(t0), f(t1)
            o.data.energy = 0.0
            o.data.keyframe_insert("energy", frame=1)
            o.data.keyframe_insert("energy", frame=n0 - 1)
            for fr in range(n0, n1 + 1):
                on = ((fr - n0) // 6) % 2 == 0
                o.data.energy = 9000.0 if on else 300.0
                o.data.keyframe_insert("energy", frame=fr)
            o.data.energy = 0.0
            o.data.keyframe_insert("energy", frame=n1 + 1)
        for o in parts.get("beacon", []):
            node = next((n for ms in o.material_slots for n in ms.material.node_tree.nodes
                         if n.type == "BSDF_PRINCIPLED"), None)
            if node is None:
                continue
            n0, n1 = f(t0), f(t1)
            for fr in range(n0, n1 + 1):
                node.inputs["Emission Strength"].default_value = 14.0 if ((fr - n0) // 6) % 2 == 0 else 1.0
                node.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr)
    nails = anim.get("nail", [])
    if nails:
        for i in range(8):
            ob = parts.get("plank_%d" % i, [])
            for o in ob:
                o.hide_render = True
                o.keyframe_insert("hide_render", frame=1)
                if i < len(nails):
                    o.hide_render = False
                    o.keyframe_insert("hide_render", frame=f(nails[i]))


PL.BUILDERS.update(curtains=curtains, siren_pole=siren_pole, planks=planks, hammer=hammer, teddy_bear=teddy_bear,
                   teddy=teddy, newspaper=newspaper, phone_big=phone_big, missing_poster=missing_poster)
