"""oxy_core: the main chamber under the Episode 005 city; metadata in oxy_core.json.

A vast cavern (floor radius 70 at z 0) with the giant OXYGEN ENGINE at (0, -26): a stepped base, a 36-stud core
with a glass band and turbine rings (dead and dark until the restart: switchable lamps, plan beat "lamps": "off"
then "lights" on), four pistons, a ring catwalk at z 10, a manifold behind it (y -40) where the creature's hoses
plug in (prop "creature" at (0, -52): its eye opens high over the engine). Thick cables run over the floor from the entrance (y +66) to the engine.
Red emergency lamps on the cavern walls (ON while the engine is off). The console (prop "restart_console") and the
MAIN POWER lever (prop "power_lever") are placed by the plan. Looks: chamber, chamber_on.
"""
import math
import random

import oxy_kit as K
import proplib as PL
import sets as S
from sets import Batch, mat, emit_mat

EY = -26.0


def build(rng, lk):
    rng = random.Random(44)
    B = Batch("oxc_room")
    plate = mat("oxc_plate", "#3a3f47", 0.5, spec=0.6)
    B.cone((0, 0, -0.5), 72, 72, 0.5, plate, sides=56)
    for k in range(28):                                                            # floor plate seams
        a = math.pi * k / 28
        B.box((0, 0, 0.01), (140 * abs(math.cos(a)) + 0.2, 0.15, 0.02), mat("oxc_seam", "#22262c", 0.6),
              yaw=math.degrees(a))
    rock = mat("oxc_rock", "#2b292d", 0.95)
    for k in range(60):                                                            # the cavern walls
        a = 2 * math.pi * k / 60
        r = rng.uniform(72, 80)
        h = rng.uniform(88, 100)                                                 # up to the roof: no sky
        B.box((r * math.cos(a), r * math.sin(a), h / 2), (rng.uniform(14, 22), rng.uniform(10, 18), h), rock,
              yaw=math.degrees(a) + rng.uniform(-20, 20))
    conc = S.concrete_mat("oxc_conc", "#5f646c")
    for k in range(20):                                                            # concrete ribs
        a = 2 * math.pi * (k + 0.5) / 20
        B.box((69 * math.cos(a), 69 * math.sin(a), 22), (3.0, 3.0, 44), conc, yaw=math.degrees(a))
    steel = mat("oxc_steel", "#4b5260", 0.4, spec=0.7)
    dark = mat("oxc_dark", "#1f232b", 0.5)
    B.cone((0, EY, 0), 18, 18, 1.5, dark, sides=40)                                # engine base
    B.cone((0, EY, 1.5), 14, 14, 2.5, steel, sides=40)
    B.box((0, -40, 7), (50, 6, 14), dark)                                          # manifold (hoses plug in)
    for x in range(-22, 23, 6):
        B.box((x, -36.9, 7), (2.6, 0.4, 11), steel)
    B.cone((0, 0, 82), 86, 18, 26, rock, sides=40)                                 # the cavern roof (high)
    B.cone((0, 0, 106), 20, 20, 4, rock, sides=24)
    for sx in (-1, 1):                                                             # cables over the floor
        for j in range(3):
            x = sx * (3.0 + j * 0.8)
            B.box((x, 21, 0.25), (0.6, 90, 0.5), mat("oxc_cable", "#121417", 0.6))
    B.cone((0, EY, 9.6), 13.5, 13.5, 0.4, mat("oxc_grate", "#2a2e34", 0.5, spec=0.6), sides=40)   # ring catwalk
    for k in range(24):
        a = 2 * math.pi * k / 24
        B.box((13.3 * math.cos(a), EY + 13.3 * math.sin(a), 11.6), (0.2, 0.2, 3.4), steel)
    B.box((0, 52, 16), (30, 6, 32), conc)                                          # the entrance wall
    B.box((0, 52, 16), (12, 7, 18), mat("oxc_door", "#0a0b0d", 1.0))
    B.build()
    k = PL.Kit("oxc_engine")
    k.cyl(8.0, 36.0, (0, EY, 22.0), "#4b5260", sides=40, rough=0.35, bevel=0.0)
    k.cyl(8.6, 3.0, (0, EY, 40.5), "#1f232b", sides=40)
    k.cyl(6.0, 6.0, (0, EY, 45.0), "#4b5260", r2=3.0, sides=32)
    for i in range(4):                                                             # pistons
        a = math.pi / 4 + math.pi / 2 * i
        x, y = 11.0 * math.cos(a), EY + 11.0 * math.sin(a)
        k.cyl(1.7, 22.0, (x, y, 15.0), "#6b7280", sides=16)
        k.cyl(2.3, 3.0, (x, y, 27.0), "#2c3038", sides=16)
        k.cyl(1.0, 10.0, (x, y, 33.0), "#9aa3b5", sides=12)
    for j in range(5):                                                             # pipes from the top to the back
        x = -16 + j * 8
        k.cyl(1.4, 20.0, (x * 0.6, EY - 8, 34.0), "#59627a", rot=(60, 0, 0), sides=14)
    band = k.cyl(8.3, 9.0, (0, EY, 16.0), "#1b3e48", sides=40, rough=0.08)        # the glass band (core)
    core_m = emit_mat("oxc_core", "#4ff0ff", 6.0)
    band.data.materials.clear()
    band.data.materials.append(core_m)
    K.tag(band, 0.0, 6.0)
    for i, z in enumerate((6.0, 26.0, 33.0)):
        rg = k.torus(8.5, 0.6, (0, EY, z), "#4ff0ff", seg=40)
        m = emit_mat("oxc_ring_%d" % i, "#4ff0ff", 8.0)
        rg.data.materials.clear()
        rg.data.materials.append(m)
        K.tag(rg, 0.0, 8.0)
    for (x, y, z, e) in ((0, EY + 12, 16, 12000.0), (0, EY - 12, 30, 8000.0), (0, EY, 48, 8000.0)):
        L = K.light("oxc_core_light", "POINT", (x, y, z), e, "#4ff0ff", 3.0)
        K.tag(L, 0.0, e, kind="light")
    red = emit_mat("oxc_red", "#ff2414", 10.0)
    for j in range(8):                                                             # emergency lamps (ON while off)
        a = 2 * math.pi * (j + 0.25) / 8
        x, y = 66 * math.cos(a), 66 * math.sin(a)
        b = S.box("oxc_lamp_%d" % j, (x, y, 14), (1.4, 1.4, 1.4), red, bevel=0)
        K.tag(b, a, 10.0, invert=True)
        L = K.light("oxc_light_%d" % j, "POINT", (x * 0.9, y * 0.9, 14), 12000.0, "#ff2a18", 1.5, shadow=j < 5)
        K.tag(L, a, 12000.0, invert=True, kind="light")
    for (x, y) in ((-14, EY + 6), (14, EY + 6)):                                   # red lamps on the engine base
        L = K.light("oxc_base_red", "POINT", (x, y, 5), 2500.0, "#ff2a18", 0.8)
        K.tag(L, 0.0, 2500.0, invert=True, kind="light")
    K.light("oxc_back_glow", "POINT", (0, -40, 50), 12000.0, "#ff6a3a", 8.0)         # behind the engine: the creature
    K.light("oxc_flesh_l", "SPOT", (-40, -30, 44), 30000.0, "#c0306a", 4.0, rot=(-45, 0, -125), spot=70.0)
    K.light("oxc_flesh_r", "SPOT", (40, -30, 44), 30000.0, "#7a3cff", 4.0, rot=(-45, 0, 125), spot=70.0)
