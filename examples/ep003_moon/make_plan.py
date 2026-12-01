"""Episode 003 staging: writes bounce/clips/ep003_moon/plan.json (one beat per narration sentence).

    python examples/ep003_moon/make_plan.py

Camera rule for this episode (CLAUDE.md "Camera framing"): ~60 % wide / full-body shots with the town around the
characters, ~30 % medium, ~10 % close-ups for the big reactions. Hand-placed cameras 12-40 studs away for people,
telephoto only for the moon and for inserts (clock, phone, newspaper).

Places (maple_street: road along x, |y| < 9; far houses' fronts at y = -36, x = -108 .. 108 step 36; Jake's blue
house x = 0, Emily's yellow house x = -36; far lamps x = -126 .. 126 step 36 at y = -10.6):
  Jake's roof ridge: (0, -47) at z 27.35 (two storeys, 32 deg roof); his front door at (0, -35.7), porch roof over
  y -36.4 .. -30.6, the front walk at y -29.5. The moon (render/moon.py) floats at (-110, -500, 250).
  Rooms: jake_bedroom (bed x -7.9, desk x 7.6, door right), living_room (window (-6, -14) z 6.6, sofa y -9.6).
1986 beats use the "flashback_bw" grade (sepia black and white).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLIP = os.path.join(ROOT, "bounce", "clips", "ep003_moon")
T = json.load(open(os.path.join(CLIP, "timings.json")))
LINES = [ln["text"] for ln in T["lines"]]
MOON = [-110.0, -500.0, 250.0]
RIDGE = [0.0, -47.0]
RZ = 27.35
FB = {"grade": "flashback_bw"}


def cam(at, pos, target, fov=50, move="hold", amount=None, punch=None):
    s = {"at": at, "cam": list(pos), "target": list(target), "fov": fov, "move": move}
    if amount is not None:
        s["amount"] = amount
    if punch:
        s["punch"] = punch
    return s


def moon_cam(at, pos, fov=20, move="push", amount=0.08, target=None):
    return cam(at, pos, target or MOON, fov=fov, move=move, amount=amount)


def on(at, who, size="wide", height="chest", az=0, **kw):
    s = {"at": at, "on": who, "size": size, "height": height, "az": az}
    s.update(kw)
    return s


B = []


def beat(text, **kw):
    kw["text"] = text
    kw.setdefault("life", [0, 0])
    B.append(kw)


def prop(kind, pos, yaw=0, **kw):
    p = {"prop": kind, "pos": list(pos), "yaw": yaw}
    p.update(kw)
    return p


def board(image, pos, w, h, top, yaw=0, name="sign"):
    return prop("sign_board", pos, yaw, name=name, opts={"image": image, "w": w, "h": h, "top": top})


UP = {"rarm.swing": 168, "rarm.raise": -6, "head.nod": -18}                     # pointing at the sky
FILM = {"rarm.swing": 118, "rarm.raise": -8, "head.nod": -6}                    # phone up, recording
LOOKUP = {"head.nod": -34, "torso.pitch": -6}

# ================================================================ HOOK: the rule (0 - 14 s)
beat(LINES[0], set="maple_street", look="street_night", life=[4, 1],
     place={"kid": [14.0, 5.6, 90], "gran": [16.0, 1.6, 90]},
     do=[{"who": "kid", "do": "run", "to": [-6.0, 5.6], "at": 0.0},
         {"who": "gran", "do": "run", "to": [-4.0, 1.6], "at": 0.0},
         {"who": "kid", "do": "face", "face": "worried", "at": "w3"},
         {"who": "kid", "do": "pose", "pose": LOOKUP, "at": "w7"},
         {"who": "gran", "do": "face", "face": "shock", "at": "w8"}],
     moon={"eyes": [["w9", 0.0], ["w9+0.15", 0.35], ["w9+0.6", 0.0]]},
     shots=[on(0.0, ["kid", "gran"], "wide", "ground", 35, follow=True, amount=0.2),
            moon_cam("w8", [0.0, 6.0, 3.0], fov=20)],
     texts=[], sfx=[["whoosh", 0.0, 0.45], ["wind", 0.0, 0.3, 3.6], ["moon_blink", "w9", 0.5]])

beat(LINES[1], set="maple_street", look="street_night", life=[3, 1],
     props=[board("clock_1155", [-24.0, -12.6, 0.0], 3.6, 1.66, 8.6, name="clock"),
            prop("siren_pole", [10.0, -13.0, 0.0], name="alarm", anim={"alarm": [["w6", 99.0]]})],
     shots=[cam(0.0, [24.0, 10.0, 4.5], [-4.0, -18.0, 7.0], fov=55),
            cam("w4", [-24.0, -3.0, 7.6], [-24.0, -12.6, 7.8], fov=30, move="push", amount=0.12),
            cam("w6", [14.0, -3.5, 1.4], [10.0, -13.0, 13.5], fov=58),
            cam("w9", [70.0, 90.0, 75.0], [0.0, -20.0, 0.0], fov=55, move="push", amount=0.06)],
     texts=[["w7", "WEEE-OOO", 1.4]],
     sfx=[["clock_tick", "w4", 0.4], ["town_siren", "w6", 0.55, 4.0]])

HOUSE_X = 36.0
CURT = [(28.0, 3.6), (44.0, 3.6), (28.0, 12.9), (36.0, 12.9), (44.0, 12.9)]
beat(LINES[2], set="maple_street", look="street_night", life=[1, 1],
     place={"nb": [HOUSE_X + 1.0, -27.0, 180]},
     props=[prop("curtains", [x, -35.4, z], name="curtains",
                 anim={"close": [["w%d" % (1 + k % 2), "w%d+0.5" % (2 + k % 2)]], "dark": ["w%d+%.2f" % (9, 0.12 * k)]})
            for k, (x, z) in enumerate(CURT)],
     do=[{"who": "nb", "do": "walk", "to": [HOUSE_X + 1.0, -33.4], "at": 0.0},
         {"who": "nb", "do": "hide", "at": "w5"}],
     shots=[cam(0.0, [HOUSE_X, -4.0, 12.0], [HOUSE_X, -36.0, 9.0], fov=52),
            cam("w8", [72.0, 7.0, 5.0], [30.0, -30.0, 9.0], fov=52)],
     sfx=[["curtain_swish", "w1", 0.45], ["curtain_swish", "w2+0.2", 0.35], ["door_slam", "w5", 0.45],
          ["lock_click", "w6", 0.5], ["lamp_off", "w9", 0.35]])

beat(LINES[3], set="maple_street", look="street_night",
     props=[board("sign_moon_rule_old", [-6.0, 13.4, 0.0], 3.6, 2.57, 7.0, yaw=180, name="rule")],
     not_shown={"exist": "an old rule sign: the rule is old"},
     shots=[cam(0.0, [-3.0, 1.0, 4.4], [-6.0, 13.4, 5.6], fov=44, move="push", amount=0.25)],
     sfx=[["whoosh_deep", "w5", 0.6]])

# ================================================================ PROGRESSION 1: 1986 (14 - 45 s)
beat(LINES[4], set="maple_street", look="street_night", life=[0, 1], **FB,
     place={"emily": [-39.0, 4.0, -60]},
     props=[prop("soccer_ball", [-35.0, 4.5, 0.0], name="ball",
                 path=[[0.0, -37.0, 4.8, 0, 0.0, 0], [1.0, -33.0, 5.5, 0, 0.0, 300], [2.2, -36.5, 3.4, 0, 0.0, 600],
                       [3.4, -34.0, 6.0, 0, 0.0, 900], [4.4, -35.5, 5.0, 0, 0.0, 1000]])],
     do=[{"who": "emily", "do": "hop", "at": 0.4}, {"who": "emily", "do": "hop", "at": 1.3},
         {"who": "emily", "do": "walk", "to": [-36.0, 4.6], "at": 1.9},
         {"who": "emily", "do": "face", "face": "happy", "at": 0.0},
         {"who": "emily", "do": "turn", "yaw": 175, "at": "w12"},
         {"who": "emily", "do": "pose", "pose": LOOKUP, "face": "worried", "at": "w13"}],
     shots=[cam(0.0, [-6.0, 34.0, 24.0], [-36.0, -8.0, 2.0], fov=50, move="push", amount=0.08),
            cam("w5", [-27.0, 10.6, 3.4], [-36.0, 4.0, 2.4], fov=46),
            cam("w12", [-36.0, -7.0, 1.0], [-36.0, 4.4, 4.4], fov=50)],
     sfx=[["wind", 0.0, 0.25, 5.7], ["hit_soft_light", 1.0, 0.3], ["hit_soft_light", 3.4, 0.3]])

beat(LINES[5], set="maple_street", look="street_night", **FB,
     moon={"flicker": ["w2", "w3+0.05"]},
     shots=[moon_cam(0.0, [-36.0, 4.0, 3.0], fov=20)],
     sfx=[["moon_blink", "w2", 0.6], ["moon_blink", "w3+0.05", 0.5]])

beat(LINES[6], set="maple_street", look="street_night", **FB,
     place={"emily": [-36.0, 4.0, 180]},
     do=[{"who": "emily", "do": "run", "to": [-36.0, -16.0], "at": 0.0},
         {"who": "emily", "do": "face", "face": "shock", "at": 0.0}],
     not_shown={"home": "she runs up to her house's porch"},
     shots=[cam(0.0, [-31.0, -27.0, 3.4], [-36.0, -6.0, 2.6], fov=52)],
     sfx=[["whoosh", 0.0, 0.35]])

beat(LINES[7], set="living_room", look="room_night", **FB,
     place={"mom": [-3.0, -9.2, 0], "dad": [3.0, -9.2, 0], "emily": [0.6, -4.6, 165]},
     seated={"mom": "sofa1", "dad": "sofa3"},
     do=[{"who": "dad", "do": "pose", "pose": "shrug", "face": "joy", "at": 0.0},
         {"who": "mom", "do": "face", "face": "happy", "at": 0.0},
         {"who": "emily", "do": "pose", "pose": UP, "face": "worried", "at": 0.0}],
     shots=[cam(0.0, [6.0, 8.0, 5.2], [0.0, -7.6, 2.8], fov=56)],
     sfx=[["crowd_murmur", 0.0, 0.1, 0.9]])

beat(LINES[8], set="oliver_bedroom", look="room_warm", **FB,
     place={"mom": [5.0, 3.0, 60]},
     do=[{"who": "mom", "do": "pose", "pose": "hands_on_face", "face": "terror", "at": "w4"}],
     not_shown={"gone": "the empty bed: she is gone"},
     shots=[cam(0.0, [6.0, 13.0, 6.2], [-4.0, -4.0, 2.8], fov=56, move="push", amount=0.1)],
     sfx=[["gasp", "w4", 0.5], ["stinger", "w5", 0.3]])

beat(LINES[9], set="maple_street", look="day", life=[2, 1], **FB,
     place={"o1": [-24.0, 6.0, 90], "o2": [-6.0, -5.0, -60], "o3": [8.0, 6.5, 120]},
     props=[prop("police_car", [-14.0, -3.5, 0.0], 0, name="police", opts={"night": False}),
            prop("police_car", [16.0, 4.0, 0.0], 180, name="police2", opts={"night": False})],
     do=[{"who": "o1", "do": "walk", "to": [-34.0, 6.0], "at": 0.0},
         {"who": "o2", "do": "walk", "to": [-2.0, -12.5], "at": 0.0},
         {"who": "o3", "do": "pose", "pose": "point", "at": 0.3}],
     shots=[cam(0.0, [24.0, 34.0, 20.0], [-8.0, -4.0, 2.0], fov=56)],
     sfx=[["siren_far", 0.0, 0.3, 1.4], ["radio", 0.2, 0.25]])

beat(LINES[10], set="maple_street", look="day", life=[1, 1], **FB,
     place={"o1": [-22.0, -3.5, 120]},
     props=[prop("teddy_bear", [-30.0, 0.8, 0.0], 25, name="teddy")],
     do=[{"who": "o1", "do": "walk", "to": [-28.2, -0.8], "at": 0.0},
         {"who": "o1", "do": "pose", "pose": {"torso.pitch": 40, "head.nod": 24, "rarm.swing": 70}, "face": "worried",
          "at": "w7"}],
     not_shown={"street": "the bear lies on the road of Maple Street"},
     shots=[cam(0.0, [-30.0, 11.2, 4.2], [-28.0, -1.0, 1.6], fov=52),
            cam("w5", [-30.6, 4.6, 0.9], [-30.0, 0.6, 1.1], fov=42)],
     sfx=[["wind", 0.0, 0.2, 2.7], ["sad", "w5", 0.2]])

beat(LINES[11], set="maple_street", look="street_night", **FB,
     place={"o1": [12.0, 3.0, 90]},
     do=[{"who": "o1", "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": "o1", "do": "walk", "to": [-6.0, 2.5], "at": 0.0},
         {"who": "o1", "do": "turn", "yaw": 176, "at": "w9"},
         {"who": "o1", "do": "pose", "pose": LOOKUP, "face": "shock", "at": "w10"}],
     moon={"move": [["w11", -110, -500, 250], ["end", -70, -330, 190]], "glow": [["w11", 1.0], ["end", 1.3]]},
     shots=[on(0.0, "o1", "wide", "chest", 35, follow=True),
            on("w5", "o1", "wide", "ground", -40, follow=True),
            cam("w9", [-6.0, -8.5, 1.2], [-6.0, 2.5, 4.2], fov=50),
            cam("w11", [-6.5, 5.0, 3.2], [-80.0, -400.0, 215.0], fov=22)],
     sfx=[["wind", 0.0, 0.3, 5.6], ["heartbeat", "w9", 0.45], ["moon_rumble", "w11", 0.5, 2.6]])

beat(LINES[12], set="maple_street", look="street_night", **FB,
     place={"o1": [-6.0, 2.5, 176]},
     props=[prop("flashlight", [-6.4, 2.0, 0.15], 70, name="flashlight", show="w1")],
     do=[{"who": "o1", "do": "pose", "pose": LOOKUP, "face": "terror", "at": 0.0},
         {"who": "o1", "do": "hide", "at": "w1"}],
     moon={"move": [[0.0, -70, -330, 190]]},
     flashes=[["w1", 0.95, "#ffffff"]],
     shots=[cam(0.0, [-6.0, -10.5, 3.0], [-6.0, 2.5, 2.8], fov=52)],
     sfx=[["horror_hit", "w1", 0.55], ["whoosh_deep", "w1", 0.4]])

beat(LINES[13], set="maple_street", look="day", life=[2, 1], **FB,
     place={"v1": [17.6, -9.8, 195], "v2": [22.4, -9.6, 160]},
     props=[board("missing_wall", [20.0, -12.6, 0.0], 5.8, 3.99, 6.6, name="missing")],
     do=[{"who": "v1", "do": "face", "face": "worried", "at": 0.0},
         {"who": "v2", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": "w4"}],
     not_shown={"vanished": "the wall of twelve MISSING posters"},
     shots=[cam(0.0, [20.0, 3.2, 4.4], [20.0, -12.6, 4.7], fov=46, move="push", amount=0.18)],
     sfx=[["paper_rustle", 0.0, 0.3], ["stinger", "w3", 0.3]])

CROWD = {"c1": [-6.0, 4.0, 180], "c2": [-2.0, 5.0, 180], "c3": [3.0, 4.5, 180], "c4": [7.0, 5.0, 180],
         "c5": [-4.0, 8.0, 180], "c6": [1.0, 8.5, 180]}
beat(LINES[14], set="town_hall", look="day", **FB,
     place=dict({"mayor": [0.0, -7.4, 0]}, **CROWD),
     props=[prop("podium", [0.0, -5.5, 0.0], name="podium"),
            prop("banner2", [0.0, -12.0, 2.4], name="banner", opts={"image": "banner_moon_rule"},
                 anim={"unroll": [["w1", "w4"]]})],
     do=[{"who": "mayor", "do": "pose", "pose": "point", "face": "angry", "at": "w2"}],
     shots=[cam(0.0, [7.0, 22.0, 9.5], [0.0, -8.0, 6.0], fov=52)],
     sfx=[["mic_feedback", 0.0, 0.2], ["crowd_murmur", 0.3, 0.25, 1.9]])

beat(LINES[15], set="maple_street", look="day", life=[2, 1], **FB,
     place={"worker": [-9.6, 11.8, 230], "w2": [-2.6, 10.6, 150]},
     props=[board("sign_moon_rule", [-6.0, 13.4, 0.0], 3.6, 2.57, 7.0, yaw=180, name="rule")],
     do=[{"who": "worker", "do": "hold", "item": "hammer", "at": 0.0},
         {"who": "worker", "do": "loop", "kind": "swat", "at": 0.2, "until": "w4"},
         {"who": "w2", "do": "pose", "pose": "point", "face": "worried", "at": "w3"}],
     shots=[cam(0.0, [-1.0, 1.4, 4.4], [-6.0, 13.4, 5.0], fov=50, move="push", amount=0.12)],
     sfx=[["hammer", 0.3, 0.4], ["hammer", 0.8, 0.4], ["hammer", 1.3, 0.35]])

# ================================================================ PROGRESSION 2: Jake (45 - 91 s)
beat(LINES[16], set="maple_street", look="day", life=[7, 3],
     shots=[cam(0.0, [-70.0, 80.0, 64.0], [0.0, -16.0, 0.0], fov=55, move="push", amount=0.06)],
     sfx=[["bird", 0.2, 0.25], ["bird", 1.1, 0.2]])

beat(LINES[17], set="maple_street", look="street_night", life=[0, 0],
     shots=[cam(0.0, [-40.0, 70.0, 50.0], [-40.0, -160.0, 70.0], fov=60, move="push", amount=0.08)],
     sfx=[["stinger", "w1", 0.45], ["wind", 0.0, 0.3, 0.9]])

beat(LINES[18], set="jake_bedroom", look="street_night",
     place={"jake": [3.0, -3.4, -18]},
     do=[{"who": "jake", "do": "hold", "item": "phone", "at": 0.0},
         {"who": "jake", "do": "face", "face": "smug", "at": 0.0},
         {"who": "jake", "do": "pose", "pose": "shrug", "at": "w9"}],
     shots=[cam(0.0, [3.0, 14.0, 6.0], [0.5, -4.0, 3.6], fov=56),
            cam("w6", [1.2, 4.6, 4.6], [3.0, -3.4, 4.2], fov=46)],
     not_shown={"legend": "the legend (the rule everyone obeys)", "fake": "his smug face"},
     sfx=[["ui_pop", "w9", 0.25]])

ROOF = {"jake": [RIDGE[0], RIDGE[1], 166]}
beat(LINES[19], set="maple_street", look="street_night",
     place=ROOF, raised={"jake": RZ},
     do=[{"who": "jake", "do": "hold", "item": "phone", "at": 0.0},
         {"who": "jake", "do": "pose", "pose": FILM, "face": "smug", "at": "w8"}],
     shots=[cam(0.0, [-12.0, -80.0, 33.0], [0.0, -47.0, 28.0], fov=50),
            cam("w8", [-3.0, -57.0, 31.0], [0.0, -47.0, 29.6], fov=44)],
     texts=[["w9", "REC", 1.6]],
     sfx=[["wind", 0.0, 0.35, 2.8], ["ui_toggle", "w9", 0.4]])

beat(LINES[20], set="maple_street", look="street_night",
     place=ROOF, raised={"jake": RZ},
     do=[{"who": "jake", "do": "hold", "item": "phone", "at": 0.0},
         {"who": "jake", "do": "pose", "pose": FILM, "at": 0.0}],
     shots=[cam(0.0, [6.0, -33.0, 33.5], [-30.0, -180.0, 90.0], fov=56)],
     sfx=[["wind", 0.0, 0.4, 1.4]])

beat(LINES[21], set="maple_street", look="street_night",
     place=ROOF, raised={"jake": RZ},
     moon={"turn": [[0.0, -80.0], ["end", 0.0]], "eyes": [[0.0, 0.04]]},
     shots=[moon_cam(0.0, [5.0, -45.0, 31.0], fov=18, amount=0.12)],
     sfx=[["moon_rumble", 0.0, 0.4, 2.3], ["heartbeat", "w4", 0.35]])

beat(LINES[22], set="maple_street", look="street_night",
     place=ROOF, raised={"jake": RZ},
     do=[{"who": "jake", "do": "hold", "item": "phone", "at": 0.0},
         {"who": "jake", "do": "face", "face": "terror", "at": "w4"}],
     moon={"eyes": [[0.0, 0.04], ["w1", 0.04], ["w3", 1.0]]},
     shots=[moon_cam(0.0, [5.0, -45.0, 31.0], fov=16, amount=0.1),
            cam("w5", [-2.2, -53.5, 32.6], [0.0, -47.0, 32.2], fov=40)],
     sfx=[["eyes_open", "w1", 0.6], ["heartbeat", "w2", 0.5], ["horror_hit", "w3", 0.35]])

beat(LINES[23], set="jake_bedroom", look="street_night",
     place={"jake": [-0.5, -6.4, 0]},
     do=[{"who": "jake", "do": "run", "to": [7.6, 5.4], "at": 0.0},
         {"who": "jake", "do": "face", "face": "terror", "at": 0.0},
         {"who": "jake", "do": "turn", "yaw": 200, "at": "w5"}],
     shots=[cam(0.0, [-5.0, 15.0, 6.2], [2.0, 0.0, 3.2], fov=58)],
     texts=[["w5", "CLICK!", 1.0]],
     sfx=[["door_slam", "w4", 0.55], ["lock_click", "w5", 0.6], ["heartbeat", 0.0, 0.4]])

beat(LINES[24], set="jake_bedroom", look="street_night",
     place={"jake": [-7.9, -2.0, -90]}, seated={"jake": "bed"},
     do=[{"who": "jake", "do": "hold", "item": "phone", "at": 0.0},
         {"who": "jake", "do": "face", "face": "worried", "at": 0.0},
         {"who": "jake", "do": "shock", "at": "w2"}],
     shots=[cam(0.0, [-2.6, 8.0, 5.2], [-7.6, -2.0, 4.6], fov=52)],
     texts=[["w3", "BZZZ BZZZ", 1.3]],
     sfx=[["phone_buzz", "w2", 0.6]])

PHONE = prop("phone_big", [12.0, -1.0, 0.0], 0, name="phone", opts={"image": "phone_photo"})
beat(LINES[25], set="jake_bedroom", look="street_night",
     props=[PHONE],
     not_shown={"number": "the phone screen says Unknown number", "picture": "the photo on the phone screen"},
     shots=[cam(0.0, [12.0, 7.4, 2.9], [12.0, -1.0, 2.9], fov=40, move="push", amount=0.1)],
     sfx=[["ui_pop", "w1", 0.4], ["heartbeat", 0.4, 0.3]])

beat(LINES[26], set="jake_bedroom", look="street_night",
     place={"jake": [-7.9, -2.0, -90]}, seated={"jake": "bed"},
     props=[PHONE],
     do=[{"who": "jake", "do": "hold", "item": "phone", "at": 0.0},
         {"who": "jake", "do": "face", "face": "terror", "at": "w5"}],
     shots=[cam(0.0, [12.0, 5.2, 3.4], [12.0, -1.0, 3.4], fov=36, move="push", amount=0.12),
            cam("w5", [-5.2, 1.9, 5.8], [-7.9, -2.0, 5.6], fov=40)],
     not_shown={"photograph": "the photo on the phone screen", "roof": "the photo shows him on the roof"},
     sfx=[["stinger", "w5", 0.35]])

beat(LINES[27], set="maple_street", look="street_night",
     shots=[cam(0.0, [0.4, -46.6, 118.0], [0.0, -47.0, 27.0], fov=30, move="push", amount=0.15)],
     sfx=[["whisper", 0.0, 0.35], ["drone", 0.0, 0.3, 1.0]])

beat(LINES[28], set="maple_street", look="street_night", life=[0, 0],
     lights=[["w1", "off", 0.16, "right"]],
     shots=[cam(0.0, [44.0, 6.5, 4.0], [-30.0, -2.0, 5.0], fov=55)],
     sfx=[["lamp_off", "w1", 0.4], ["lamp_off", "w2", 0.35], ["lamp_off", "w3", 0.35]])

beat(LINES[29], set="living_room", look="room_night",
     place={"jake": [11.0, -1.0, 90], "grandpa": [-2.6, -12.0, 125]},
     props=[prop("planks", [-6.0, -13.5, 4.0], name="windows", anim={"nail": [0.0, "w7", "w8+0.2", "w10"]})],
     do=[{"who": "jake", "do": "run", "to": [3.0, -5.0], "at": 0.0},
         {"who": "jake", "do": "face", "face": "terror", "at": 0.0},
         {"who": "grandpa", "do": "hold", "item": "hammer", "at": 0.0},
         {"who": "grandpa", "do": "loop", "kind": "swat", "at": 0.0},
         {"who": "grandpa", "do": "face", "face": "worried", "at": 0.0}],
     shots=[cam(0.0, [9.0, 10.0, 6.2], [1.0, -7.0, 4.0], fov=56),
            cam("w6", [3.0, -3.2, 5.6], [-4.4, -12.8, 5.4], fov=48)],
     sfx=[["hammer", "w7", 0.5], ["hammer", "w8+0.2", 0.5], ["hammer", "w10", 0.5]])

GPLANKS = prop("planks", [-6.0, -13.5, 4.0], name="windows", anim={"nail": [0.0, 0.0, 0.0, 0.0]})
beat(LINES[30], set="living_room", look="room_night",
     place={"jake": [2.4, -7.6, 60], "grandpa": [-2.0, -9.4, -50]},
     props=[GPLANKS],
     do=[{"who": "grandpa", "do": "hold", "item": "newspaper", "at": "w2"},
         {"who": "grandpa", "do": "face", "face": "worried", "at": 0.0},
         {"who": "jake", "do": "face", "face": "worried", "at": 0.0}],
     shots=[cam(0.0, [0.0, 7.0, 4.6], [0.0, -8.8, 3.6], fov=52),
            cam("w6", [-0.4, -3.0, 4.4], [-2.0, -9.4, 3.8], fov=46)],
     sfx=[["paper_rustle", "w2", 0.5]])

NEWS = prop("poster", [9.0, -13.6, 3.0], 0, name="newspaper", opts={"image": "newspaper_1986", "w": 1.9, "h": 2.53})
beat(LINES[31], set="living_room", look="room_night", props=[GPLANKS, NEWS],
     shots=[cam(0.0, [9.0, -9.6, 4.3], [9.0, -13.6, 4.27], fov=36)],
     sfx=[["paper_rustle", 0.0, 0.3]])

beat(LINES[32], set="living_room", look="room_night", props=[GPLANKS, NEWS],
     not_shown={"disappeared": "the headline says it", "scientists": "the headline says it"},
     shots=[cam(0.0, [9.0, -11.3, 5.0], [9.0, -13.6, 5.0], fov=34, move="push", amount=0.15)],
     sfx=[["stinger", 0.0, 0.35], ["drone", 0.2, 0.25, 2.2]])

beat(LINES[33], set="living_room", look="room_night",
     place={"jake": [2.4, -7.6, 60], "grandpa": [-2.0, -9.4, -50]}, props=[GPLANKS],
     do=[{"who": "jake", "do": "pose", "pose": "headscrub", "face": "sus", "at": 0.0}],
     shots=[cam(0.0, [4.8, -3.6, 5.9], [2.4, -7.6, 5.7], fov=42)])

beat("If the moon disappeared forty years ago,", set="living_room", look="room_night",
     place={"jake": [-1.0, -8.6, 165], "grandpa": [-4.6, -9.0, 200]}, props=[GPLANKS],
     not_shown={"disappeared": "they stare at the boarded window: the moon behind it"},
     shots=[cam(0.0, [2.6, 3.6, 5.2], [-5.2, -13.0, 6.0], fov=52)],
     sfx=[["drone", 0.0, 0.3, 3.7], ["wind", 0.0, 0.2, 2.0]])
beat("what had everyone been looking at?", set="maple_street", look="street_night", lamps="off",
     shots=[moon_cam(0.0, [0.0, 6.0, 3.0], fov=18, amount=0.14)],
     not_shown={"looking": "the moon everyone has been looking at"},
     sfx=[["wind", 0.0, 0.25, 1.8]])

# ================================================================ PROGRESSION 3: Emily returns (91 - 104 s)
beat(LINES[35], set="living_room", look="room_night",
     place={"jake": [0.0, -6.0, -70], "grandpa": [-3.4, -7.4, -60]}, props=[GPLANKS],
     do=[{"who": "jake", "do": "face", "face": "shock", "at": "w2"},
         {"who": "grandpa", "do": "face", "face": "terror", "at": "w2+0.1"}],
     not_shown={"front": "the door on the right wall", "door": "the knock on the door on the right wall"},
     shots=[cam(0.0, [10.5, 6.0, 5.0], [0.0, -7.0, 3.8], fov=54)],
     texts=[["w3", "KNOCK KNOCK", 1.3]],
     sfx=[["knock3", "w3", 0.7]])

PORCH = {"emily": [0.5, -29.4, 180]}
TORCH = prop("flashlight", [0.0, -35.4, 4.6], 0, name="torch")            # Jake's torch behind the camera: lights her
beat(LINES[36], set="maple_street", look="street_night", lamps="off",
     place=PORCH, props=[TORCH],
     do=[{"who": "emily", "do": "hold", "item": "teddy", "at": 0.0, "arm": "down"},
         {"who": "emily", "do": "face", "face": "neutral", "at": 0.0}],
     shots=[cam(0.0, [0.0, -35.0, 3.4], [0.5, -27.0, 3.0], fov=64, move="push", amount=0.06)],
     sfx=[["wind", 0.0, 0.35, 2.3], ["creak", 0.2, 0.25]])

beat(LINES[37], set="maple_street", look="street_night", lamps="off",
     place=PORCH, props=[TORCH],
     do=[{"who": "emily", "do": "hold", "item": "teddy", "at": 0.0, "arm": "down"},
         {"who": "emily", "do": "face", "face": "neutral", "at": 0.0}],
     shots=[cam(0.0, [0.4, -32.8, 3.8], [0.5, -29.4, 3.7], fov=40)],
     sfx=[["stinger", 0.0, 0.35]])

DUO = {"jake": [-2.0, -31.6, -50], "emily": [2.0, -29.6, 60]}
beat(LINES[38], set="maple_street", look="street_night", lamps="off",
     place=DUO,
     do=[{"who": "jake", "do": "hold", "item": "missing_poster", "at": 0.0},
         {"who": "emily", "do": "hold", "item": "teddy", "at": 0.0, "arm": "down"},
         {"who": "jake", "do": "face", "face": "terror", "at": 0.0}],
     not_shown={"aged": "the 1986 MISSING poster next to her: the same face"},
     shots=[cam(0.0, [0.4, -21.0, 3.8], [0.0, -31.0, 3.4], fov=48)],
     sfx=[["paper_rustle", 0.0, 0.3]])

beat(LINES[39], set="maple_street", look="street_night", lamps="off",
     place=DUO,
     do=[{"who": "jake", "do": "pose", "pose": "shrug", "face": "worried", "at": "w1"},
         {"who": "emily", "do": "hold", "item": "teddy", "at": 0.0, "arm": "down"}],
     shots=[cam(0.0, [6.0, -22.0, 4.4], [0.0, -30.8, 3.4], fov=46)])

beat(LINES[40], set="maple_street", look="street_night", lamps="off",
     place={"emily": [0.5, -25.5, 180]},
     do=[{"who": "emily", "do": "hold", "item": "teddy", "at": 0.0, "arm": "down"},
         {"who": "emily", "do": "pose", "pose": UP, "face": "neutral", "at": "w1"}],
     moon={"move": [[0.0, 60.0, 480.0, 210.0]]},
     not_shown={"pointed": "she points straight up at the sky"},
     shots=[cam(0.0, [-1.0, -31.0, 1.3], [0.5, -22.0, 6.5], fov=62)],
     sfx=[["wind", 0.0, 0.3, 1.3]])

beat(LINES[41], set="maple_street", look="street_night", lamps="off",
     place={"emily": [0.5, -29.4, 180]}, props=[TORCH],
     do=[{"who": "emily", "do": "hold", "item": "teddy", "at": 0.0, "arm": "down"},
         {"who": "emily", "do": "face", "face": "neutral", "at": 0.0}],
     shots=[cam(0.0, [0.35, -32.4, 3.8], [0.5, -29.4, 3.7], fov=40, move="push", amount=0.12)],
     sfx=[["whisper", 0.0, 0.5]])

beat(LINES[42], set="maple_street", look="street_night", lamps="off",
     place={"emily": [0.5, -29.4, 180]}, props=[TORCH],
     do=[{"who": "emily", "do": "hold", "item": "teddy", "at": 0.0, "arm": "down"},
         {"who": "emily", "do": "face", "face": "creepy_smile1", "at": "w4"}],
     not_shown={"egg": "the moon cracks open next (the reveal)"},
     shots=[cam(0.0, [0.4, -31.8, 3.8], [0.5, -29.4, 3.75], fov=36, move="push", amount=0.18)],
     sfx=[["whisper", 0.0, 0.6], ["heartbeat", "w3", 0.5]])

# ================================================================ CLIMAX: the egg (104 - 122 s)
beat(LINES[43], set="maple_street", look="street_night", lamps="off",
     place={"jake": [-2.2, -27.0, 170], "emily": [2.2, -26.4, 175]},
     do=[{"who": "jake", "do": "pose", "pose": LOOKUP, "face": "terror", "at": "w4"},
         {"who": "emily", "do": "hold", "item": "teddy", "at": 0.0, "arm": "down"}],
     moon={"crack": [["w1", 0.0], ["w4+0.4", 1.0]], "shake": [["w1", "w5", 2.5]], "glow": [["w1", 1.0], ["end", 1.3]]},
     flashes=[["w1", 0.6, "#fff1c9"]],
     shots=[moon_cam(0.0, [0.0, 4.0, 3.0], fov=20, amount=0.1),
            cam("w5", [12.0, 2.0, 1.4], [-34.0, -150.0, 66.0], fov=62)],
     sfx=[["moon_crack", "w1", 0.85], ["boom", "w1", 0.45]])

beat(LINES[44], set="maple_street", look="street_night", lamps="off",
     moon={"crack": [[0.0, 1.0]], "widen": [[0.0, 1.0], ["end", 2.8]], "shake": [[0.0, "end", 3.5]],
           "glow": [[0.0, 1.3]]},
     shots=[moon_cam(0.0, [0.0, 4.0, 3.0], fov=14, amount=0.12)],
     sfx=[["moon_rumble", 0.0, 0.7, 1.8]])

CRACKED = {"crack": [[0.0, 1.0]], "widen": [[0.0, 2.8]], "glow": [[0.0, 1.3]]}
beat(LINES[45], set="maple_street", look="street_night", lamps="off", life=[2, 0],
     props=[prop("siren_pole", [10.0, -13.0, 0.0], name="alarm", anim={"alarm": [[0.0, 99.0]]})],
     moon=CRACKED,
     shots=[cam(0.0, [15.0, 2.0, 1.3], [6.0, -16.0, 12.5], fov=60)],
     texts=[["w2", "WEEE-OOO", 1.4]],
     sfx=[["town_siren", 0.0, 0.6, 4.4]])

RUNNERS = {"r1": [44.0, -27.0, 180], "r2": [28.0, -27.5, 180], "r3": [72.0, -28.0, 180], "r4": [56.0, 26.0, 0],
           "r5": [20.0, 27.0, 0]}
beat(LINES[46], set="maple_street", look="street_night", lamps="off",
     place=RUNNERS,
     props=[prop("siren_pole", [10.0, -13.0, 0.0], name="alarm", anim={"alarm": [[0.0, 99.0]]})],
     do=[{"who": r, "do": "run", "to": [p[0] - 18.0, p[1] * 0.12], "at": 0.1 * k}
         for k, (r, p) in enumerate(RUNNERS.items())]
        + [{"who": r, "do": "face", "face": "terror", "at": 0.0} for r in RUNNERS],
     moon=CRACKED,
     not_shown={"curtains": "this time they run out of their houses"},
     shots=[cam(0.0, [80.0, 6.0, 6.0], [36.0, -12.0, 5.0], fov=56)],
     sfx=[["town_siren_far", 0.0, 0.4, 2.5], ["door_slam", 0.2, 0.3], ["scream_far", 0.6, 0.3]])

beat(LINES[47], set="maple_street", look="street_night", lamps="off",
     place={"r1": [40.0, 0.0, 90]},
     followers=[{"leader": "r1", "n": 12, "cols": 3, "gap": 4.4, "back": 4.0, "row": 5.0, "gait": "run"}],
     do=[{"who": "r1", "do": "run", "to": [-4.0, 0.5], "at": 0.0},
         {"who": "r1", "do": "face", "face": "terror", "at": 0.0}],
     moon=CRACKED,
     shots=[cam(0.0, [40.0, 34.0, 30.0], [16.0, 0.0, 2.0], fov=58)],
     sfx=[["scream_far", 0.0, 0.5], ["town_siren_far", 0.0, 0.35, 1.4]])

beat(LINES[48], set="pine_street", look="street_night", life=[0, 0],
     shots=[cam(0.0, [6.0, 5.0, 2.2], [-40.0, -6.0, 4.0], fov=55, move="push", amount=0.2)],
     sfx=[["wind", 0.0, 0.35, 1.0]])

beat(LINES[49], set="pine_street", look="street_night", life=[0, 0],
     moon={"crack": [[0.0, 1.0]], "widen": [[0.0, 2.2]], "glow": [[0.0, 1.25]],
           "eyes": [[0.0, 0.0], ["w9", 0.0], ["w9+0.25", 1.0]]},
     not_shown={"your": "the last shot turns to the viewer: the moon over another town opens its eye"},
     shots=[cam(0.0, [8.0, 8.0, 2.4], [-40.0, -150.0, 70.0], fov=60, move="push", amount=0.12),
            moon_cam("w7", [8.0, 8.0, 2.4], fov=18, amount=0.12),
            moon_cam("w9+0.6", [8.0, 8.0, 2.4], fov=12, amount=0.15)],
     sfx=[["heartbeat", 0.0, 0.4], ["moon_rumble", "w3", 0.4, 2.0], ["eyes_open", "w9", 0.6],
          ["horror_hit", "w9+0.25", 0.6]])

CAST = {"kid": "theo", "gran": "grandma", "nb": "gary", "emily": "emma", "mom": "mom", "dad": "dad", "o1": "officer",
        "o2": "officer2", "o3": "officer3", "v1": "fogg", "v2": "doctor", "mayor": "mayor", "worker": "pizza_guy",
        "w2": "lunchlady", "jake": "remy", "grandpa": "teacher",
        "c1": "nora", "c2": "red", "c3": "ivy", "c4": "dad_rain", "c5": "ben", "c6": "tess",
        "r1": "jax", "r2": "mia", "r3": "dex", "r4": "rosa", "r5": "kai"}

plan = {"fps": 30, "captions": "reference3", "grade": "cinematic", "ambience": True, "tail": 1.7,
        "highlight": ["moon", "midnight", "11:55", "1986", "Emily", "blinking", "gone", "teddy", "vanished", "Jake",
                      "eyes", "sky", "disappeared", "egg", "crack", "run", "your"],
        "cast": CAST, "beats": B}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
print("plan.json: %d beats, %.1f s, %d shots" % (len(B), T["duration"] + 1.7, sum(len(b.get("shots", [])) for b in B)))
