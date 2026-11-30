"""police_station: Maple Town's small police office (Episode 001; saved set, metadata in police_station.json).

The camera comes from the open +y side. Back wall: the officer's evidence board (MISSING posters, the truck photo,
notes, the town map, red string) under MAPLE TOWN POLICE, a window with blinds (light falls through them in
stripes), a wall clock, filing cabinets. The officer's desk in the middle faces the camera (files, a green banker's
lamp, a phone, a mug, a name plate; the cassette recorder is a plan prop: propinfo SURFACES "desk"). A second desk
with an old computer at the back right, the interview table at the front right (Emma's chair behind it, facing the
camera), a water cooler, a coat rack with a police cap, a plant, the door on the left wall.
Looks: room (day, ceiling lights on) / room_night (lights off: the desk lamp, cold light through the blinds).
"""
import math

import bpy

import proplib
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat

W, D0, D1, H = 17.0, -12.0, 14.0, 12.0


def _light(name, kind, loc, energy, color, size=1.0, rot=None, spot=None):
    lt = bpy.data.lights.new(name, kind)
    lt.energy = energy
    lt.color = color
    if kind == "AREA":
        lt.size = size
    else:
        lt.shadow_soft_size = size
    if spot:
        lt.spot_size, lt.spot_blend = math.radians(spot), 0.2
    ob = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    return ob


def build(rng, lk):
    night = bool(lk.get("night")) or lk.get("name") == "room_night" or float(lk.get("lights", 1.0)) < 0.7
    k = float(lk.get("lights", 1.0))
    wall = mat("ps_wall", "#d9d2bf", 0.9)
    wain = mat("ps_wain", "#2f5d62", 0.7)
    trim = mat("ps_trim", "#f1ede2", 0.7)
    wood = mat("ps_wood", "#6b4428", 0.55)
    wood2 = mat("ps_wood2", "#8a5a36", 0.55)
    metal = mat("ps_metal", "#8f979f", 0.4, spec=0.6)
    dark = mat("ps_dark", "#24272d", 0.45)
    manila = mat("ps_manila", "#e6c983", 0.85)
    paperm = mat("ps_paper", "#f4f1e8", 0.9)

    # floor: big two-tone tiles
    F = Batch("ps_floor")
    t1, t2 = mat("ps_tile1", "#9aa3ad", 0.6), mat("ps_tile2", "#7f8994", 0.6)
    for i, x in enumerate(range(-18, 18, 4)):
        for j, y in enumerate(range(-12, 30, 4)):
            F.box((x + 2, y + 2, -0.05), (4.0, 4.0, 0.1), t1 if (i + j) % 2 else t2)
    F.build()

    # back wall: wainscot, the evidence board, the sign, the window with blinds, the clock
    B = Batch("ps_back")
    wx, wz, ww, wh = 10.5, 6.6, 6.0, 5.0                                                 # the window (an opening)
    x0, x1, z0, z1 = wx - ww / 2, wx + ww / 2, wz - wh / 2, wz + wh / 2
    for (cx, cz, sx, sz) in (((-W - 1 + x0) / 2, H / 2, x0 + W + 1, H), ((W + 1 + x1) / 2, H / 2, W + 1 - x1, H),
                             (wx, z0 / 2, ww, z0), (wx, (z1 + H) / 2, ww, H - z1)):
        B.box((cx, D0 - 0.5, cz), (sx, 1.0, sz), wall)
    B.box((0, D0 + 0.05, 1.8), (2 * W, 0.12, 3.6), wain)
    B.box((0, D0 + 0.1, 3.65), (2 * W, 0.2, 0.2), trim)
    for (cx, cz, sx, sz) in ((x0 - 0.2, wz, 0.4, wh + 0.8), (x1 + 0.2, wz, 0.4, wh + 0.8),
                             (wx, z1 + 0.2, ww + 0.8, 0.4), (wx, z0 - 0.2, ww + 0.8, 0.4)):
        B.box((cx, D0 + 0.05, cz), (sx, 0.5, sz), trim)
    B.box((wx, D0 - 9.0, wz), (ww + 6, 0.2, wh + 6), emit_mat("ps_sky", "#10203f" if night else "#cfe8ff",
                                                                0.5 if night else 1.4))
    for s in range(16):                                                                  # blinds (slats)
        B.box((wx, D0 + 0.2, z0 + 0.2 + s * (wh / 16)), (ww, 0.08, 0.17), mat("ps_slat", "#e9e3d2", 0.6),
              yaw=0.0)
    B.box((wx, D0 + 0.4, wz + wh / 2 + 0.25), (ww + 0.4, 0.3, 0.35), trim)
    B.box((-11.0, D0 + 0.1, 9.2), (1.8, 0.15, 1.8), trim)                                # clock
    objs = B.build()
    S.cutaway(objs if isinstance(objs, list) else [objs], (0.0, D0, 0.0), (0.0, 1.0, 0.0))
    face = S.box("ps_clockface", (-11.0, D0 + 0.2, 9.2), (1.5, 0.06, 1.5), mat("ps_clock", "#fbfaf4", 0.5), bevel=0.7)
    for a, L in ((0, 0.55), (110, 0.4)):                                                 # hands: nearly 11
        r = math.radians(a)
        hand = S.box("ps_hand", (-11.0 + math.sin(r) * L / 2, D0 + 0.28, 9.2 + math.cos(r) * L / 2),
                     (0.08, 0.04, L), dark, bevel=0.0)
        hand.rotation_euler[1] = r
    t = K.text("MAPLE TOWN POLICE", (-1.0, D0 + 0.12, 10.6), 0.95, "#1f2d57",
               rot=(math.radians(90), 0, math.radians(180)), extrude=0.06)
    t.name = "ps_sign"
    board = proplib.build("evidence_board")                                              # the officer's board
    board.location = (-1.0, D0 + 0.15, 4.4)

    for side in (-1, 1):                                                                 # side walls (cutaways)
        Sw = Batch("ps_side_%d" % side)
        Sw.box((side * (W + 0.5), (D0 + D1) / 2, H / 2), (1.0, D1 - D0 + 2, H), wall)
        Sw.box((side * (W - 0.05), (D0 + D1) / 2, 1.8), (0.12, D1 - D0, 3.6), wain)
        Sw.box((side * (W - 0.1), (D0 + D1) / 2, 3.65), (0.2, D1 - D0, 0.2), trim)
        if side < 0:                                                                     # the door + POLICE glass
            Sw.box((-W + 0.15, 8.0, 4.0), (0.3, 4.8, 8.0), trim)
            Sw.box((-W + 0.22, 8.0, 3.8), (0.25, 4.0, 7.6), wood2)
            Sw.box((-W + 0.38, 8.0, 5.4), (0.06, 2.6, 2.2), mat("ps_frost", "#cfe0ea", 0.2, spec=0.8))
            Sw.box((-W + 0.45, 6.5, 3.6), (0.25, 0.3, 0.3), mat("ps_knob", "#d9b65a", 0.3, spec=0.8))
        objs = Sw.build()
        S.cutaway(objs if isinstance(objs, list) else [objs], (side * W, 0.0, 0.0), (-side, 0.0, 0.0))
    Ce = Batch("ps_ceiling")
    Ce.box((0, (D0 + D1) / 2, H + 0.25), (2 * W + 2, D1 - D0 + 2, 0.5), mat("ps_ceil", "#efebe2", 0.9))
    for x in (-8.0, 0.0, 8.0):
        for y in (-6.0, 4.0):
            Ce.box((x, y, H - 0.1), (4.0, 1.4, 0.2), emit_mat("ps_panel", "#f4f8ff", 0.15 if night else 2.2))
    objs = Ce.build()
    S.cutaway(objs if isinstance(objs, list) else [objs], (0.0, 0.0, H), (0.0, 0.0, -1.0))

    # filing cabinets (back left)
    Fc = Batch("ps_cabinets")
    for x in (-15.0, -12.8):
        Fc.box((x, D0 + 1.3, 2.7), (2.0, 2.4, 5.4), metal)
        for z in (1.2, 2.6, 4.0):
            Fc.box((x, D0 + 2.52, z + 0.35), (1.7, 0.06, 1.15), mat("ps_drawer", "#a3abb3", 0.4, spec=0.6))
            Fc.box((x, D0 + 2.6, z + 0.7), (0.6, 0.1, 0.12), dark)
    Fc.box((-12.8, D0 + 1.3, 5.7), (1.6, 1.6, 0.6), manila)                               # files piled on top
    Fc.build()

    # the officer's desk (faces the camera) + chair + desk things
    Dk = Batch("ps_desk")
    dx, dy = -1.0, -6.0
    Dk.box((dx, dy, 2.85), (8.0, 3.4, 0.3), wood)
    Dk.box((dx, dy + 1.55, 1.4), (8.0, 0.25, 2.6), wood2)                                  # front panel
    for sx in (-1, 1):
        Dk.box((dx + sx * 3.4, dy, 1.4), (1.1, 3.2, 2.8), wood2)                           # drawer pedestals
    Dk.box((dx, dy - 2.6, 1.6), (2.2, 2.2, 0.3), mat("ps_chair", "#2b2d33", 0.6))        # chair
    Dk.box((dx, dy - 3.6, 3.2), (2.2, 0.3, 3.0), mat("ps_chair", "#2b2d33", 0.6))
    Dk.box((dx, dy - 2.6, 0.8), (0.3, 0.3, 1.6), metal)
    for i, (x, y, h) in enumerate(((-4.0, -6.6, 0.9), (-3.3, -5.4, 0.6), (2.6, -5.6, 1.2), (1.6, -6.9, 0.4))):
        Dk.box((dx + x + 1.0, y, 3.0 + h / 2), (1.5, 1.1, h), manila if i % 2 == 0 else paperm)   # file stacks
        Dk.box((dx + x + 1.0, y - 0.56, 3.0 + h / 2), (1.3, 0.04, h * 0.9), mat("ps_tab", "#d9b56a", 0.85))
    Dk.box((dx + 2.0, dy + 1.0, 3.25), (1.6, 0.3, 0.5), mat("ps_plate", "#c9a24a", 0.3, spec=0.8))   # name plate
    Dk.box((dx + 3.0, dy - 1.0, 3.15), (0.9, 1.4, 0.3), dark)                              # phone
    Dk.box((dx + 3.0, dy - 1.0, 3.4), (0.9, 0.35, 0.25), dark)
    Dk.box((dx - 0.2, dy + 0.4, 3.3), (0.5, 0.5, 0.6), mat("ps_mug", "#f2f2ec", 0.5))      # mug
    Dk.build()
    pl = K.text("OFFICER", (dx + 2.0, dy + 1.17, 3.2), 0.22, "#2b2d33", rot=(math.radians(90), 0, math.radians(180)),
                extrude=0.01)
    pl.rotation_euler = (math.radians(90), 0, math.radians(180))
    lamp = Batch("ps_lamp")                                                                 # green banker's lamp
    lamp.box((dx - 3.0, dy - 0.8, 3.1), (0.8, 0.6, 0.2), mat("ps_brass", "#c9a24a", 0.3, spec=0.8))
    lamp.box((dx - 3.0, dy - 0.8, 3.6), (0.12, 0.12, 0.9), mat("ps_brass", "#c9a24a", 0.3, spec=0.8))
    lamp.box((dx - 3.0, dy - 0.6, 4.15), (1.6, 0.7, 0.35), mat("ps_lampgreen", "#1f6b46", 0.3, spec=0.7))
    lamp.box((dx - 3.0, dy - 0.6, 3.95), (1.4, 0.5, 0.05), emit_mat("ps_bulb", "#ffd79a", 3.0 if night else 0.6))
    lamp.build()

    # second desk with an old computer (back right)
    D2 = Batch("ps_desk2")
    D2.box((8.0, -9.0, 2.85), (6.0, 3.0, 0.3), wood)
    for sx in (-1, 1):
        D2.box((8.0 + sx * 2.6, -9.0, 1.4), (0.8, 2.8, 2.8), wood2)
    D2.box((8.2, -9.6, 4.2), (2.4, 2.0, 2.4), mat("ps_crt", "#d8d0bd", 0.5))
    D2.box((8.2, -8.58, 4.25), (1.9, 0.05, 1.6), emit_mat("ps_screen", "#2b6b5a", 0.6 if night else 0.9))
    D2.box((8.2, -8.0, 3.05), (2.0, 0.7, 0.12), mat("ps_kb", "#cfc8b6", 0.6))
    D2.box((8.0, -6.6, 1.6), (2.0, 2.0, 0.3), mat("ps_chair", "#2b2d33", 0.6))
    D2.build()

    # interview table (Emma) front right: her chair behind it, facing the camera; crayons on the table
    It = Batch("ps_interview")
    tx, ty = 9.0, 3.0
    It.box((tx, ty, 2.65), (5.0, 2.8, 0.25), wood)
    for sx in (-1, 1):
        for sy in (-1, 1):
            It.box((tx + sx * 2.2, ty + sy * 1.1, 1.3), (0.3, 0.3, 2.6), wood2)
    It.box((tx, ty - 2.6, 1.5), (2.0, 2.0, 0.25), mat("ps_chair2", "#3a6ea5", 0.6))       # Emma's chair
    It.box((tx, ty - 3.5, 2.9), (2.0, 0.25, 2.6), mat("ps_chair2", "#3a6ea5", 0.6))
    for sx in (-1, 1):
        for sy in (-1, 1):
            It.box((tx + sx * 0.8, ty - 2.6 + sy * 0.8, 0.7), (0.2, 0.2, 1.4), metal)
    It.box((tx + 1.6, ty + 0.4, 2.85), (1.0, 0.6, 0.18), mat("ps_crayonbox", "#f2c230", 0.6))
    for i, c in enumerate(("#d62828", "#2a6fdb", "#2a9d4b", "#1a1a1a")):
        It.box((tx + 0.6 + i * 0.22, ty + 0.9, 2.82), (0.12, 0.6, 0.12), mat("ps_crayon_" + c[1:], c, 0.6))
    It.build()

    # water cooler, coat rack with a police cap, a plant
    Mi = Batch("ps_misc")
    Mi.box((-15.4, 1.0, 1.8), (1.4, 1.4, 3.6), mat("ps_cooler", "#e8e8e4", 0.5))
    Mi.box((-15.4, 1.0, 4.6), (1.2, 1.2, 2.0), mat("ps_water", "#7fb8e6", 0.1, spec=0.9))
    Mi.box((-15.0, 5.0, 3.5), (0.25, 0.25, 7.0), wood2)
    Mi.box((-15.0, 5.0, 0.15), (1.4, 1.4, 0.3), wood2)
    Mi.box((-15.0, 5.0, 7.1), (1.2, 1.2, 0.5), mat("ps_cap", "#1f2d57", 0.6))             # cap on the rack
    Mi.box((-15.0, 5.6, 6.9), (1.0, 0.6, 0.12), mat("ps_cap", "#1f2d57", 0.6))
    Mi.box((15.0, -9.6, 0.9), (1.8, 1.8, 1.8), mat("ps_pot", "#c76b4a", 0.7))
    for (ddx, ddy, dz, s) in ((0, 0, 2.6, 1.6), (0.5, 0.3, 3.6, 1.2), (-0.4, -0.3, 3.4, 1.1)):
        Mi.box((15.0 + ddx, -9.6 + ddy, dz), (s, s, s), mat("ps_leaf", "#3f8f4f", 0.8))
    Mi.build()

    # lights: ceiling panels by day, the desk lamp and cold blinds light at night
    if night:
        _light("ps_desklamp", "POINT", (dx - 3.0, dy - 0.4, 3.9), 950.0 * max(0.6, k), (1.0, 0.72, 0.42), size=0.5)
        _light("ps_fill", "POINT", (0.0, 8.0, H - 1.0), 260.0, (0.6, 0.7, 1.0), size=4.0)
        _light("ps_blinds", "SPOT", (wx, D0 - 4.0, wz + 1.5), 6000.0, (0.55, 0.68, 1.0), size=0.05,
               rot=(math.radians(80), 0, 0), spot=40)
    else:
        for x in (-8.0, 0.0, 8.0):
            for y in (-6.0, 4.0):
                _light("ps_panel_l", "AREA", (x, y, H - 0.3), 650.0, (1.0, 0.98, 0.94), size=3.0)
        _light("ps_blinds", "SPOT", (wx, D0 - 4.0, wz + 2.5), 22000.0, (1.0, 0.95, 0.85), size=0.05,
               rot=(math.radians(72), 0, 0), spot=40)
