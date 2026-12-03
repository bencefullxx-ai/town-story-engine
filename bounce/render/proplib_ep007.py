"""Episode 007 story props (In This Town, Every Punch Makes You $1,000 Richer), registered into proplib.BUILDERS.

Front = +y, base at z = 0, 1 unit = 1 stud. Sizes are in core/propinfo.py.

    sports_car   the GOLD TURBO GT: a low two-seat convertible (5.4 x 11.2 x 3.0), nose to +y. Gold paint, black
                 trim, gold rims, glowing headlights, red tail lights, a spoiler, black leather seats. The driver sits
                 at local (-1.15, -0.9), seat top z 1.15 (left-hand drive). The driver's door window (part
                 "car_window") rolls down: anim "window" [[t, 0..1]] (1 = fully down); "wheels" [[t0, t1, turns/s]]
                 spins the wheels while the car moves on its "path". opts color, trim, rim.
    turntable    the showroom's round display platform (radius 6.5): white top, glowing gold rim
"""
import math

import bpy

import proplib as PL

GOLD, BLACK = "#f2b705", "#141418"


def sports_car(k, color=GOLD, trim=BLACK, rim="#ffd23f"):
    W, L = 5.4, 11.2
    k.box((W, L, 1.0), (0, 0, 1.05), color, rough=0.2, bevel=0.35)                       # main body
    k.box((W - 0.3, 3.6, 0.7), (0, 3.4, 1.55), color, rough=0.2, rot=(-6, 0, 0), bevel=0.3)   # long low bonnet
    k.box((W - 0.4, 2.6, 0.8), (0, -3.9, 1.7), color, rough=0.2, bevel=0.3)               # rear deck
    k.box((W + 0.1, 0.5, 0.5), (0, 5.45, 0.75), trim, rough=0.4, bevel=0.15)              # front lip
    k.box((W + 0.1, 0.5, 0.6), (0, -5.5, 0.8), trim, rough=0.4, bevel=0.15)               # rear diffuser
    for sx in (-1, 1):                                                                    # headlights / tail lights
        k.box((1.2, 0.2, 0.35), (sx * 1.8, 5.6, 1.35), "#fff6d8", emit=4.0, bevel=0.06)
        k.box((1.3, 0.2, 0.3), (sx * 1.8, -5.6, 1.45), "#ff2a2a", emit=2.5, bevel=0.06)
        k.box((0.2, 3.2, 0.35), (sx * (W / 2 + 0.02), 0.2, 1.0), trim, rough=0.4, bevel=0.05)   # side stripes
    tint = "#26364a"
    k.box((W - 0.7, 0.16, 1.0), (0, 1.25, 2.2), tint, rough=0.05, rot=(-38, 0, 0), bevel=0.05)    # tinted windscreen
    k.box((W - 0.5, 0.22, 0.2), (0, 1.0, 2.62), trim, rot=(-38, 0, 0), bevel=0.05)
    for sx in (-1, 1):                                                                    # raised doors / flanks
        k.box((0.4, 5.0, 0.85), (sx * (W / 2 - 0.2), -0.7, 1.95), color, rough=0.2, bevel=0.15)
    k.box((W - 0.5, 2.2, 0.95), (0, -3.3, 1.95), color, rough=0.2, bevel=0.35)            # rear deck hump
    for sx in (-1.15, 1.15):                                                              # roll hoops behind seats
        k.box((1.2, 0.5, 0.7), (sx, -2.3, 2.55), color, rough=0.2, bevel=0.22)
    k.box((W - 0.4, 0.45, 0.16), (0, -5.0, 2.75), trim, bevel=0.06)                       # spoiler
    for sx in (-1.6, 1.6):
        k.box((0.25, 0.4, 0.55), (sx, -5.0, 2.4), trim, bevel=0.04)
    k.box((W - 1.0, 4.0, 0.4), (0, -0.9, 1.45), "#202026", rough=0.7, bevel=0.1)          # cabin tub
    for sx in (-1.15, 1.15):                                                              # black leather seats
        k.box((1.4, 1.4, 0.4), (sx, -0.9, 1.15), "#1a1a1f", rough=0.6, bevel=0.15)
        k.box((1.4, 0.45, 1.3), (sx, -1.7, 1.85), "#1a1a1f", rough=0.6, rot=(12, 0, 0), bevel=0.18)
    k.torus(0.42, 0.08, (-1.15, 0.45, 2.0), "#0e0e12", rot=(70, 0, 0))                    # steering wheel
    win = k.box((0.1, 2.4, 0.75), (-(W / 2 - 0.2), -0.6, 2.75), tint, rough=0.05, bevel=0.03)
    win["part"] = "car_window"                                                            # the driver's window
    k.box((0.1, 2.4, 0.75), (W / 2 - 0.2, -0.6, 2.75), tint, rough=0.05, bevel=0.03)
    for sx in (-1, 1):                                                                    # wheels on axle pivots
        for sy in (-3.5, 3.6):
            piv = bpy.data.objects.new("car_wheel", None)
            bpy.context.scene.collection.objects.link(piv)
            piv.parent = k.root
            piv.location = (sx * (W / 2 - 0.05), sy, 1.0)
            piv["part"] = "car_wheel"
            parts = [k.cyl(1.0, 0.7, (0, 0, 0), "#141416", rot=(0, 90, 0), sides=28, bevel=0.1),
                     k.cyl(0.62, 0.14, (sx * 0.36, 0, 0), rim, rot=(0, 90, 0), sides=12, rough=0.25, bevel=0.03)]
            for a in range(5):                                                            # spokes (show the spin)
                parts.append(k.box((0.1, 0.16, 1.15), (sx * 0.42, 0, 0), rim, rot=(a * 36, 0, 0), bevel=0.0))
            for o in parts:
                loc, rot = o.location.copy(), o.rotation_euler.copy()
                o.parent = piv
                o.location, o.rotation_euler = loc, rot


def turntable(k, r=6.5):
    k.cyl(r, 0.35, (0, 0, 0.175), "#f4f2ec", rough=0.25, sides=48, bevel=0.08)
    k.torus(r, 0.12, (0, 0, 0.35), "#ffd23f", emit=3.0, seg=64)


def animate(root, anim, fps, parts):
    f = lambda t: int(round(t * fps)) + 1                                # noqa: E731
    for o in parts.get("car_window", []):
        z0 = o.location.z
        o.keyframe_insert("location", index=2, frame=1)
        for t, v in anim.get("window", []):
            o.keyframe_insert("location", index=2, frame=max(1, f(t) - 1))
            o.location.z = z0 - 0.95 * float(v)
            o.keyframe_insert("location", index=2, frame=f(t) + int(0.6 * fps))
    for t0, t1, tps in anim.get("wheels", []):
        for o in parts.get("car_wheel", []):
            a, b = f(t0), f(t1)
            o.keyframe_insert("rotation_euler", index=0, frame=a)
            o.rotation_euler.x += 2 * math.pi * tps * (t1 - t0)
            o.keyframe_insert("rotation_euler", index=0, frame=b)


PL.BUILDERS.update(sports_car=sports_car, turntable=turntable)
