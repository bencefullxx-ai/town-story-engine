"""oxy_roof: a rooftop high above the Episode 005 city (Daniel's night shift); metadata in oxy_roof.json.

A flat roof 44 x 36 at z 0 (x -22..22, y -18..18) with a low parapet, AC units, vents, a water tank, an antenna
with a red light, the stair door shed at the back left (-14, -12), a portable work light on a tripod (it runs on
its battery: it stays on in the blackout) and a toolbox. The city is 70 studs below: the avenue runs along x at
y = +70 (camera side looks over the parapet at y = 18 down to it), towers all round.
Lamp groups as in the city: "street", "windows". Looks: city_night, city_dark.
"""
import math
import random

import bpy

import oxy_kit as K
import sets as S
from sets import Batch, mat, emit_mat

DX, DY, DZ = 0.0, 70.0, -70.0          # where the city sits relative to the roof


def build(rng, lk):
    rng = random.Random(77)
    before = set(bpy.data.objects)
    K.ground()
    K.avenue(rng, x0=-200, x1=200)
    K.blocks(rng, x0=-200, x1=200)
    K.skyline(rng, idx0=600)
    for ob in set(bpy.data.objects) - before:                       # the whole city 70 studs down, in front
        ob.location = (ob.location.x + DX, ob.location.y + DY, ob.location.z + DZ)
    roof = S.concrete_mat("oxr_roof", "#7d8391")
    B = Batch("oxr_roof")
    B.box((0, 0, -35.0), (44, 36, 70.0), mat("oxr_bld", "#2a3142", 0.5))               # the building itself
    B.box((0, 0, 0.1), (44, 36, 0.2), roof)
    par = mat("oxr_par", "#5d6475", 0.6)
    for sg in (-1, 1):
        B.box((0, sg * 18.4, 0.8), (45.6, 0.8, 1.6), par)
        B.box((sg * 22.4, 0, 0.8), (0.8, 36.8, 1.6), par)
    unit = mat("oxr_unit", "#9aa1ae", 0.4, spec=0.6)
    grill = mat("oxr_grill", "#2f3440", 0.6)
    for (x, y) in ((8, -10), (15, -10), (15, -2)):                                  # AC units
        B.box((x, y, 1.6), (5.0, 4.0, 3.2), unit)
        B.box((x, y, 3.25), (3.4, 3.4, 0.1), grill)
    for (x, y) in ((-4, -14), (2, -15), (-18, 4)):                                  # vents
        B.box((x, y, 1.2), (1.6, 1.6, 2.4), unit)
        B.box((x, y, 2.6), (2.2, 2.2, 0.4), grill)
    B.box((-14, -12, 4.0), (8.0, 7.0, 8.0), mat("oxr_shed", "#4a5162", 0.5))        # the stair door shed
    B.box((-14, -8.45, 2.6), (2.6, 0.1, 5.2), mat("oxr_door", "#2a2f3a", 0.5))
    for (x, y) in ((16, 10), (19, 10), (16, 14), (19, 14)):                         # water tank legs
        B.box((x, y, 3.0), (0.5, 0.5, 6.0), grill)
    B.cone((17.5, 12, 6.0), 3.6, 3.6, 6.5, mat("oxr_tank", "#6b5a4a", 0.7), sides=16)
    B.box((-18, 12, 9.0), (0.5, 0.5, 18.0), unit)                                   # antenna
    B.box((5, 8, 0.6), (2.4, 1.2, 1.0), mat("oxr_tool", "#d33a2c", 0.5))            # toolbox
    for k_ in range(6):                                                             # cables on the roof
        B.box((-6 + k_ * 0.3, 0, 0.25), (0.15, 24, 0.12), grill)
    B.build()
    tip = S.box("oxr_ant", (-18, 12, 18.4), (0.7, 0.7, 0.7), emit_mat("oxr_red", "#ff2a2a", 8.0), bevel=0)
    K.tag(tip, -18, 8.0, "street")
    T = Batch("oxr_tripod")                                                         # the work light
    for a in (0, 120, 240):
        r = math.radians(a)
        T.box((6 + 0.8 * math.cos(r), 2 + 0.8 * math.sin(r), 2.4), (0.18, 0.18, 4.8), grill)
    T.box((6, 2, 5.2), (1.8, 0.8, 1.2), mat("oxr_lamp", "#ffd23f", 0.5))
    T.build()
    S.box("oxr_lampface", (6, 2.42, 5.2), (1.5, 0.05, 0.9), emit_mat("oxr_lampglow", "#fff2d0", 12.0), bevel=0)
    K.light("oxr_work", "SPOT", (6, 2.8, 5.4), 4000.0, "#fff0d0", 0.5, rot=(80, 0, 200), spot=95.0, blend=0.7)
    K.light("oxr_fill", "POINT", (0, 10, 6), 400.0, "#7f9cff", 4.0, shadow=False)
    K.light("oxr_moonfill", "AREA", (4, 30, 12), 2500.0, "#9fb4ff", 12.0, rot=(75, 0, 180), shadow=False)
    lt = K.light("oxr_door_light", "POINT", (-14, -7.8, 5.6), 250.0, "#ffd08a", 0.4)
    S.box("oxr_door_bulb", (-14, -8.4, 5.8), (0.5, 0.3, 0.3), emit_mat("oxr_bulb", "#ffd08a", 10.0), bevel=0)
