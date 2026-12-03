"""Story props (DanBloxStory Episode 001 and later): registered into proplib.BUILDERS on import.

    icecream_truck   the one truck of the episode: hollow body (the driver stands at the serving window), menu board
                     of children's names (JAKE fades in letter by letter), lit FREE ICE CREAM sign, a chest freezer
                     on the back (lid shakes / jumps), driver's door that opens on an empty cab, roof speaker horn,
                     giant cone, headlights. opts: menu (names), lit (night: lights on), jake (JAKE shown from the
                     start), sign (FREE ICE CREAM on). Moving parts are tagged with custom property "part".
Front = +y, base at z = 0, 1 unit = 1 stud. Animations: animate(root, anim, fps) with the plan prop's "anim".
"""
import math

import bpy

import proplib as PL
import sets_school as K

R90 = math.radians(90)


def _text(k, body, loc, size, color, face="+x", emit=0.0, extrude=0.04, part=None):
    rotz = {"+y": 180, "-y": 0, "+x": 90, "-x": -90}[face]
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


def _reparent(ob, pivot):
    """keep ob where it is but move it under pivot (pivot has no rotation when this runs)."""
    loc = ob.location.copy()
    ob.parent = pivot
    ob.location = loc - pivot.location


def icecream_truck(k, menu=None, lit=False, jake=False, sign=True):
    white, pink, mint = "#f7f5f0", "#ff8fb1", "#8fe3c9"
    glass = "#1e2a3a"
    names = menu or ["OLIVER", "MIA", "LUCAS", "SOFIA", "NOAH", "ELLA", "LIAM"]
    # chassis, bumpers, wheels
    k.box((9.0, 22.6, 1.0), (0, 0.2, 1.7), "#3d4249", bevel=0.1)
    k.box((9.6, 0.8, 1.0), (0, 11.6, 1.6), "#c9ccd2", rough=0.3)
    k.box((9.6, 0.8, 1.0), (0, -11.6, 1.6), "#c9ccd2", rough=0.3)
    for x in (-4.5, 4.5):
        for y in (7.6, -6.6):
            k.cyl(1.65, 1.2, (x, y, 1.65), "#1c1c1f", rot=(0, 90, 0), rough=0.8)
            k.cyl(0.85, 1.3, (x, y, 1.65), "#d5d8dd", rot=(0, 90, 0), rough=0.3)
    # body (hollow): floor, back wall, partition, left wall, right wall with the serving window, roof
    k.box((8.6, 15.0, 0.4), (0, -3.5, 2.4), "#6b6f78")
    k.box((9.0, 0.5, 8.6), (0, -11.0, 6.5), white)
    k.box((9.0, 0.5, 8.6), (0, 4.0, 6.5), white)
    k.box((0.5, 15.5, 8.6), (-4.5, -3.5, 6.5), white)
    k.box((0.5, 15.5, 2.8), (4.5, -3.5, 3.6), white)                   # under the window
    k.box((0.5, 15.5, 1.6), (4.5, -3.5, 10.0), white)                  # over the window
    k.box((0.5, 3.0, 4.2), (4.5, 2.5, 7.1), white)                     # beside the window (front)
    k.box((0.5, 5.0, 4.2), (4.5, -8.5, 7.1), white)                    # beside the window (back, the menu)
    k.box((9.6, 16.0, 0.6), (0, -3.5, 11.0), white, bevel=0.15)
    k.box((8.0, 14.0, 0.1), (0, -3.5, 10.65), "#e8e4dc")               # ceiling
    for sx in (-1, 1):                                                 # pink + mint stripes, ICE CREAM lettering
        k.box((0.12, 15.6, 0.9), (sx * 4.78, -3.5, 3.0), pink, rough=0.4)
        k.box((0.12, 15.6, 0.3), (sx * 4.78, -3.5, 3.75), mint, rough=0.4)
    _text(k, "ICE CREAM", (-4.82, -3.8, 8.2), 2.3, pink, face="-x", extrude=0.08)
    _text(k, "ICE CREAM", (4.82, -3.0, 10.0), 1.0, pink, face="+x", extrude=0.06)
    # serving window: sill, striped awning
    k.box((1.6, 7.6, 0.35), (5.2, -2.5, 5.25), "#d9d4ca", rough=0.5)
    for i in range(6):
        k.box((2.4, 1.3, 0.2), (5.6, -6.1 + i * 1.3, 9.7), pink if i % 2 == 0 else white, rot=(-18, 0, 0), bevel=0.02)
    # menu board (children's names) beside the window
    k.box((0.2, 4.4, 5.6), (4.85, -8.6, 7.1), "#1d2d5a", rough=0.6)
    _text(k, "MENU", (4.98, -8.6, 9.45), 0.7, "#ffd84d", face="+x", emit=0.6, extrude=0.03)
    rows = names[:7]
    for i, nm in enumerate(rows):
        _text(k, nm, (4.98, -8.6, 8.8 - i * 0.56), 0.44, "#f4f1e8", face="+x", emit=0.25, extrude=0.02,
              part="menu_%d" % i)
    for j, ch in enumerate("JAKE"):                                     # JAKE at the bottom, one letter each
        t = _text(k, ch, (4.98, -9.25 + j * 0.42, 8.8 - 7 * 0.56), 0.44, "#ff5a5a", face="+x",
                  emit=0.9, extrude=0.02, part="jake_%d" % j)
        t.hide_render = not jake
    # FREE ICE CREAM sign under the window (lit)
    k.box((0.15, 8.0, 1.1), (4.85, -2.5, 4.3), "#ffffff", rough=0.4)
    _text(k, "FREE ICE CREAM", (4.95, -2.5, 4.25), 0.62, "#e03a6c", face="+x", emit=1.6 if sign else 0.0,
          extrude=0.02, part="free_sign")
    # cab: walls, windscreen, hood, the driver's door (left) on a hinge pivot, seat, wheel, dash lights
    k.box((9.0, 7.0, 4.2), (0, 7.6, 4.4), white)
    k.box((9.0, 0.5, 2.6), (0, 11.0, 7.8), white)
    k.box((8.0, 0.2, 2.2), (0, 11.15, 7.8), glass, rough=0.08)
    k.box((9.0, 7.2, 0.6), (0, 7.6, 9.4), white)
    k.box((0.5, 7.0, 2.6), (4.5, 7.6, 7.8), white)
    k.box((0.2, 4.0, 2.0), (4.65, 8.0, 7.8), glass, rough=0.08)
    k.box((8.6, 2.6, 1.0), (0, 11.6, 3.0), "#e8e4dc")
    k.box((2.2, 2.4, 2.6), (-2.0, 6.0, 3.7), "#3a3f48", rough=0.8)    # seat (empty)
    k.box((2.2, 0.6, 3.0), (-2.0, 4.9, 5.2), "#3a3f48", rough=0.8)
    k.torus(0.9, 0.12, (-2.0, 9.6, 6.4), "#202226", rot=(70, 0, 0))   # steering wheel
    k.box((7.0, 1.2, 0.8), (0, 10.4, 5.6), "#2a2d33")                 # dashboard
    for i, c in enumerate(("#39ff88", "#ffcf33", "#ff4040")):
        k.box((0.4, 0.1, 0.25), (-3.0 + i * 0.7, 9.78, 5.85), c, emit=4.0)
    piv = _pivot(k, "door", (-4.6, 10.6, 2.4))                       # hinge at the front edge of the door
    for ob in (k.box((0.35, 6.4, 7.0), (-4.6, 7.4, 5.9), white),
               k.box((0.15, 3.6, 2.2), (-4.85, 7.4, 7.8), glass, rough=0.08),
               k.box((0.2, 0.9, 0.3), (-4.85, 5.2, 5.4), "#c9ccd2", rough=0.3)):
        _reparent(ob, piv)
    # roof: speaker horn (front), giant cone with a pink scoop
    k.cyl(0.35, 1.0, (0, 2.5, 11.8), "#9aa1aa", rough=0.35)
    k.cyl(0.45, 2.6, (0, 3.9, 12.4), "#c3c7ce", rot=(-90, 0, 0), r2=1.25, rough=0.3)
    k.cyl(0.25, 2.8, (0, -6.0, 12.7), "#c98b4f", rot=(180, 0, 0), r2=1.4, sides=12, rough=0.7)
    k.sphere(1.6, (0, -6.0, 14.8), pink, rough=0.55)
    # lights
    head = "#fff6d8"
    for x in (-3.2, 3.2):
        k.box((1.6, 0.2, 1.0), (x, 11.85, 4.0), head, emit=7.0 if lit else 0.6)
        k.box((1.2, 0.2, 0.8), (x, -11.95, 4.2), "#ff2a2a", emit=3.0 if lit else 0.8)
    # chest freezer bolted on the back: body, frost, lid (pivot), handle, label
    k.box((7.0, 3.2, 3.4), (0, -13.6, 3.9), "#e9f4fb", rough=0.3)
    for i in range(7):
        k.box((0.8 + (i % 3) * 0.5, 0.12, 0.4 + (i % 2) * 0.3), (-2.8 + i * 0.95, -15.25, 3.0 + (i * 37 % 5) * 0.45),
              "#ffffff", rough=0.2, emit=0.3)
    lid = _pivot(k, "freezer_lid", (0, -12.1, 5.6))
    for ob in (k.box((7.2, 3.4, 0.45), (0, -13.6, 5.85), "#dbe9f2", rough=0.3),
               k.box((2.6, 0.4, 0.4), (0, -15.4, 5.7), "#9aa1aa", rough=0.3)):
        _reparent(ob, lid)
    _text(k, "FREEZER", (0, -15.28, 4.3), 0.6, "#5b86b8", face="-y", extrude=0.02)
    hand = [k.box((0.5, 0.06, 0.55), (1.6, -15.3, 3.4), "#8fb6d4", rough=0.1, bevel=0.0)]   # a small handprint
    for j in range(4):                                                 # in the frost (shown by anim "show")
        hand.append(k.box((0.1, 0.06, 0.36), (1.42 + j * 0.12, -15.3, 3.85), "#8fb6d4", rough=0.1, bevel=0.0))
    hand.append(k.box((0.1, 0.06, 0.3), (1.92, -15.3, 3.45), "#8fb6d4", rot=(0, 35, 0), rough=0.1, bevel=0.0))
    for o in hand:
        o["part"] = "handprint"
        o.hide_render = True
    fr = _pivot(k, "freezer", (0, -13.6, 2.2))
    fr["part"] = "freezer"
    if lit:                                                            # a dim cab light (the empty seat reads)
        Lc = bpy.data.lights.new("truck_cab", "POINT")
        Lc.energy = 260.0
        Lc.color = (1.0, 0.82, 0.6)
        Lc.shadow_soft_size = 1.0
        obc = bpy.data.objects.new("truck_cab", Lc)
        bpy.context.scene.collection.objects.link(obc)
        obc.parent = k.root
        obc.location = (0.0, 7.4, 8.6)
        obc["part"] = "cab_light"
    if lit:                                                            # cold glow out of the serving window:
        Lw = bpy.data.lights.new("truck_window_glow", "POINT")          # lights whoever stands at the counter
        Lw.energy = 160.0
        Lw.color = (0.66, 0.82, 1.0)
        Lw.shadow_soft_size = 1.5
        obw = bpy.data.objects.new("truck_window_glow", Lw)
        bpy.context.scene.collection.objects.link(obw)
        obw.parent = k.root
        obw.location = (5.6, -2.5, 6.0)
        obw["part"] = "window_glow"
    if lit:                                                            # eerie cold light inside the body
        L = bpy.data.lights.new("truck_inside", "POINT")
        L.energy = 220.0                                               # dim and cold: the driver stays visible
        L.color = (0.62, 0.8, 1.0)
        L.shadow_soft_size = 2.0
        ob = bpy.data.objects.new("truck_inside", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = k.root
        ob.location = (0.0, -3.5, 9.5)
        ob["part"] = "inside_light"


def _parts(root):
    out = {}
    stack = list(root.children)
    while stack:
        o = stack.pop()
        if "part" in o.keys():
            out.setdefault(o["part"], []).append(o)
        stack.extend(o.children)
    return out


def animate(root, anim, fps):
    """plan prop "anim" (times already in seconds): door [[t, deg]], freezer_shake [[t0, t1]], lid_jump [t],
    jake [[t0, t1]] (letters appear one by one), sign_off [t] (the FREE ICE CREAM sign flickers out),
    show [[t, part, 1|0]] (a tagged part appears / disappears: "handprint" in the freezer frost), and the Episode 001
    props' own (proplib_ep001.animate: unroll, spin, flip)."""
    P = _parts(root)
    f = lambda t: int(round(t * fps)) + 1                                # noqa: E731
    import proplib_ep006
    import proplib_ep007
    if "car_wheel" in P or "car_window" in P:                          # Episode 007 sports car: its own keys
        proplib_ep007.animate(root, anim, fps, P)
        return
    if any(k.startswith("pup_") for k in P) or "puddle" in P:          # Episode 006 dogs / the black drip: their
        proplib_ep006.animate(root, anim, fps, P)                       # keys (look, jump, sit...) are their own
        return
    import proplib_ep001
    proplib_ep001.animate(root, anim, fps, P)
    import proplib_ep003
    proplib_ep003.animate(root, anim, fps, P)
    import proplib_ep004
    proplib_ep004.animate(root, anim, fps, P)
    import proplib_ep005
    proplib_ep005.animate(root, anim, fps, P)
    proplib_ep006.animate(root, anim, fps, P)
    for t, part, on in anim.get("show", []):
        for o in P.get(part, []):
            o.hide_render = not bool(on)
            o.keyframe_insert("hide_render", frame=f(t))
    for t, deg in anim.get("door", []):
        for o in P.get("door", []):
            o.rotation_euler = (0, 0, math.radians(-deg))
            o.keyframe_insert("rotation_euler", frame=f(t))
    for t0, t1 in anim.get("freezer_shake", []):
        for o in P.get("freezer_lid", []):
            n = int((t1 - t0) * fps)
            for i in range(n + 1):
                a = math.radians(2.6 * math.sin(i * 2.3) + (1.5 if i % 3 == 0 else 0.0))
                o.rotation_euler = (a, 0, math.radians(1.2 * math.sin(i * 3.1)))
                o.keyframe_insert("rotation_euler", frame=f(t0) + i)
            o.rotation_euler = (0, 0, 0)
            o.keyframe_insert("rotation_euler", frame=f(t1) + 1)
    for t in anim.get("lid_jump", []):
        for o in P.get("freezer_lid", []):
            for df, deg in ((0, 0), (1, 9), (2, 4), (3, 7), (5, 0)):
                o.rotation_euler = (math.radians(deg), 0, 0)
                o.keyframe_insert("rotation_euler", frame=f(t) + df)
    for t0, t1 in anim.get("jake", []):
        letters = sorted(P.get("jake_0", []) + P.get("jake_1", []) + P.get("jake_2", []) + P.get("jake_3", []),
                         key=lambda o: o["part"])
        for j, o in enumerate(letters):
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=1)
            o.keyframe_insert("hide_render", frame=f(t0 + (t1 - t0) * j / max(1, len(letters))) - 1)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f(t0 + (t1 - t0) * j / max(1, len(letters))))
    for t in anim.get("sign_off", []):
        for o in P.get("free_sign", []):
            node = next((n for ms in o.material_slots for n in ms.material.node_tree.nodes if n.type == "EMISSION"),
                        None)
            if node is None:
                continue
            on = node.inputs["Strength"].default_value
            for df, v in ((-1, on), (0, 0.0), (2, on), (3, 0.0), (5, on * 0.6), (6, 0.0)):
                node.inputs["Strength"].default_value = v
                node.inputs["Strength"].keyframe_insert("default_value", frame=f(t) + df)


PL.BUILDERS.update(icecream_truck=icecream_truck)

import proplib_ep001  # noqa: E402,F401  (Episode 001 props: posters, signs, the evidence board, ...)
import proplib_ep002  # noqa: E402,F401  (Episode 002 props: palanquin, coins, signs, marbles, soldiers, ...)
import proplib_ep003  # noqa: E402,F401  (Episode 003 props: curtains, siren, planks, teddy bear, ...)
import proplib_ep004  # noqa: E402,F401  (Episode 004 props: potatoes, meteor, lasers, fire, stadium screen, ...)
import proplib_ep005  # noqa: E402,F401  (Episode 005 props: oxygen tower, screens, cars, console, creature, ...)
import proplib_ep006  # noqa: E402,F401  (Episode 006 props: Lucky the puppy, dog pack, rain, police glow, box)
import proplib_ep007  # noqa: E402,F401  (Episode 007 props: the sports car, the showroom turntable)
