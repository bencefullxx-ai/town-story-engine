"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    # story props (render/proplib_story.py)
    "icecream_truck": dict(size=(9.6, 27.6, 15.0)),
    # Episode 001 story props (render/proplib_ep001.py)
    "poster": dict(size=(1.9, 0.1, 2.5)),
    "paper": dict(size=(2.4, 3.2, 0.05)),
    "rule_sign": dict(size=(4.2, 0.5, 8.4)),
    "evidence_board": dict(size=(9.4, 0.3, 5.6)),
    "banner": dict(size=(12.6, 0.4, 9.8)),
    "podium": dict(size=(3.2, 2.2, 4.2)),
    "cassette": dict(size=(1.6, 1.0, 0.6)),
    "bedside_clock": dict(size=(1.3, 0.6, 0.7)),
    "piggy_bank": dict(size=(1.3, 1.8, 1.4)),
    "money": dict(size=(1.0, 0.45, 0.05), hand=True, grip=(0.0, 0.0, -1.95), hold_rot=(-90.0, 0.0, 0.0)),
    "cone": dict(size=(0.7, 0.7, 1.4), hand=True, grip=(0.0, 0.2, -2.0), hold_rot=(-90.0, 0.0, 0.0)),
    "flashlight": dict(size=(0.4, 1.0, 0.4), hand=True, grip=(0.0, 0.0, -1.9), hold_rot=(0.0, 0.0, 0.0)),
    "music_note": dict(size=(1.4, 0.5, 2.0)),
    "police_car": dict(size=(15.0, 7.0, 6.2)),
    "frost_marks": dict(size=(26.0, 8.0, 0.2)),
    # Episode 002 story props (render/proplib_ep002.py)
    "palanquin": dict(size=(5.0, 12.0, 7.7)),
    "coin_pile": dict(size=(3.8, 3.8, 1.3)),
    "sign_board": dict(size=(4.4, 0.4, 6.5)),
    "banner2": dict(size=(12.6, 0.4, 9.8)),
    "marble_bag": dict(size=(1.3, 1.1, 1.5), hand=True, grip=(0.0, 0.0, -2.1), hold_rot=(-90.0, 0.0, 0.0)),
    "money_bag": dict(size=(1.7, 1.6, 1.9), hand=True, grip=(0.0, 0.0, -2.3), hold_rot=(-90.0, 0.0, 0.0)),
    "fine_ticket": dict(size=(1.64, 0.05, 1.06), hand=True),
    "soldier_bin": dict(size=(4.4, 3.0, 2.3)),
    "book": dict(size=(1.0, 1.3, 0.28)),
    "cash_register": dict(size=(2.0, 1.6, 2.2)),
    "sneaker": dict(size=(0.7, 1.5, 0.7)),
    "shoe_shelf": dict(size=(8.0, 1.6, 6.8)),
    # Episode 006 story props (render/proplib_ep006.py)
    "sports_car": dict(size=(5.4, 11.2, 3.0)),                        # Episode 007: nose +y, driver at (-1.15, -0.9)
    "turntable": dict(size=(13.0, 13.0, 0.2)),                        # flat: never blocks
    "puppy": dict(size=(1.0, 2.6, 1.9)),
    "puppy_held": dict(size=(1.0, 2.4, 1.6), hand=True, grip=(0.0, 0.6, -1.6), hold_rot=(-90.0, 0.0, 0.0)),
    "pet_held": dict(size=(1.0, 2.4, 1.6), hand=True, grip=(0.0, 0.6, -1.6), hold_rot=(-90.0, 0.0, 0.0)),
    "letter_pet": dict(size=(1.22, 0.05, 1.62), hand=True, grip=(0.0, 0.3, -2.2), hold_rot=(90.0, 0.0, 180.0)),
    "dog_pack": dict(size=(50.0, 30.0, 0.25)),           # a crowd of dogs moving through: never blocks a shot
    "rain": dict(size=(30.0, 30.0, 0.2)),
    "police_glow": dict(size=(10.0, 10.0, 0.2)),
    "cardboard_box": dict(size=(2.8, 1.7, 1.6)),
    "black_drip": dict(size=(1.8, 1.8, 0.2)),
    # Episode 005 story props (render/proplib_ep005.py)
    "oxy_tower": dict(size=(28.0, 28.0, 102.0)),
    "city_screen": dict(size=(25.2, 1.0, 14.7)),
    "city_car": dict(size=(15.0, 7.0, 5.4)),
    "phone_hand": dict(size=(0.5, 0.08, 0.95), hand=True, grip=(0.0, 0.3, -2.2), hold_rot=(-90.0, 0.0, 180.0)),
    "grate_shadow": dict(size=(9.0, 3.0, 7.0)),
    "restart_console": dict(size=(9.0, 3.4, 11.8)),
    "power_lever": dict(size=(3.4, 1.2, 7.6)),
    "creature": dict(size=(96.0, 40.0, 68.0)),
    "steam": dict(size=(0.2, 0.2, 0.2)),               # drifting steam: never blocks a shot
    "tower_beam": dict(size=(0.2, 0.2, 0.2)),
    # Episode 004 story props (render/proplib_ep004.py)
    "potato": dict(size=(4.0, 2.8, 2.4)),
    "potato_small": dict(size=(0.8, 0.56, 0.48), hand=True, grip=(0.0, 0.1, -2.2), hold_rot=(-90.0, 0.0, 0.0)),
    "party_table": dict(size=(10.0, 3.4, 4.9)),
    "balloons": dict(size=(2.0, 1.4, 7.8)),
    "concrete_wall": dict(size=(7.4, 2.6, 5.0)),
    "fire": dict(size=(2.2, 2.2, 3.0)),
    "smoke": dict(size=(4.0, 4.0, 16.0)),
    "burning_building": dict(size=(14.6, 9.2, 13.0)),
    "meteor": dict(size=(2.5, 2.5, 2.5)),
    "laser_beams": dict(size=(1.0, 12.0, 1.0)),
    "fryer": dict(size=(3.2, 2.6, 4.2)),
    "fries_box": dict(size=(0.75, 0.45, 1.25), hand=True, grip=(0.0, 0.1, -2.2), hold_rot=(-90.0, 0.0, 0.0)),
    "fries_pile": dict(size=(13.2, 13.2, 7.5)),
    "tv_wall": dict(size=(6.0, 0.4, 3.6)),
    "jumbotron": dict(size=(17.0, 1.4, 19.5)),
    "judges_table": dict(size=(9.0, 2.6, 3.8)),
    "signup_desk": dict(size=(6.0, 2.3, 2.8)),
    "clipboard": dict(size=(1.1, 0.1, 1.5), hand=True, grip=(0.0, 0.3, -2.2), hold_rot=(-90.0, 0.0, 180.0)),
    "letter": dict(size=(1.22, 0.05, 1.62), hand=True, grip=(0.0, 0.3, -2.2), hold_rot=(-90.0, 0.0, 180.0)),
    "confetti": dict(size=(0.2, 0.2, 0.2)),            # falling paper: never blocks a shot
    "streak": dict(size=(0.8, 7.0, 0.9)),
    "aura": dict(size=(2.4, 2.4, 2.4)),
    "tp_ring": dict(size=(3.4, 3.4, 6.0)),
    "homework_desk": dict(size=(4.4, 2.4, 4.8)),
    "can_fence": dict(size=(9.0, 0.6, 3.7)),
    # Episode 003 story props (render/proplib_ep003.py)
    "curtains": dict(size=(4.8, 0.3, 4.6)),
    "siren_pole": dict(size=(2.8, 2.8, 15.7)),
    "planks": dict(size=(6.6, 0.4, 5.4)),
    "hammer": dict(size=(1.0, 0.3, 1.9), hand=True, grip=(0.0, 0.0, -1.9), hold_rot=(0.0, 0.0, 0.0)),
    "teddy_bear": dict(size=(1.6, 1.5, 2.5)),
    "teddy": dict(size=(0.75, 0.7, 1.15), hand=True, grip=(0.0, 0.1, -2.3), hold_rot=(-90.0, 0.0, 0.0)),
    "newspaper": dict(size=(1.94, 0.05, 2.57), hand=True, grip=(0.0, 0.3, -2.4), hold_rot=(-90.0, 0.0, 180.0)),
    "phone_big": dict(size=(3.2, 0.5, 5.8)),
    "missing_poster": dict(size=(1.54, 0.05, 2.04), hand=True, grip=(0.0, 0.3, -2.2), hold_rot=(-90.0, 0.0, 180.0)),          # front +y; serving window + menu on the right (+x)
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
    "police_station": {"desk": (-4.6, -7.4, 2.6, -4.6, 3.0), "interview_table": (6.8, 1.8, 11.2, 4.2, 2.78)},
    "jake_bedroom": {"desk": (5.2, -7.8, 10.2, -5.4, 3.03), "bedside": (-5.0, -7.7, -3.4, -6.1, 2.5),
                     "bed": (-10.4, -7.6, -5.4, 0.6, 3.1)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    "living_room": {"sofa%d" % (i + 1): (x, -9.2, 0.0, 1.6) for i, x in enumerate((-3.0, 0.0, 3.0))},
    "police_station": {"desk_chair": (-1.0, -8.6, 0.0, 1.75), "emma_chair": (9.0, 0.4, 0.0, 1.62)},
    "jake_bedroom": {"bed": (-7.9, -2.0, -90.0, 3.1), "desk_chair": (7.6, -4.0, 180.0, 1.85)},
    "oliver_bedroom": {"bed": (-7.9, -2.0, -90.0, 3.1)},
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
