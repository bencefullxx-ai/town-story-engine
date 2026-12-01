"""Episode 004 staging: writes bounce/clips/ep004_potato/plan.json (one beat per narration sentence).

    python examples/ep004_potato/make_plan.py

Bright superhero comedy. Camera rule (CLAUDE.md "Camera framing"): ~60 % wide / full-body shots with the town, the
stadium or the sky around the characters, ~30 % medium, ~10 % close-ups for the big reactions.

Places
  maple_street / pine_street (day): road along x (|y| < 9), houses' fronts at y = -36 (x step 36), front lawns
      y -14 .. -30, front walks at y -29.5. Hedges on the camera side from y ~11.5.
  dining_room: the long dinner table at y -5; the party table prop in front at (0, -0.4).
  school_front: sidewalk y -4 .. 4.5, road y -22 .. -5, the walk to the doors at y -31, school facade y ~ -36.
  fry_shop: counter front y -4.3 (staff behind at y -6.2), TV on the back wall at (8, -10.7), tables y 4 .. 6.
  town_hall: steps front edge y -8, podium (0, -5.5), the crowd y 0 .. 12 facing -y.
  arena: sand floor x -46..46, y -36..36, stands all round, the skyline beyond; the big screen at (-30, -33).
  field: open meadow round the origin, a fence at y 24, the barn far back left.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLIP = os.path.join(ROOT, "bounce", "clips", "ep004_potato")
T = json.load(open(os.path.join(CLIP, "timings.json")))
LINES = [ln["text"] for ln in T["lines"]]
GOLD, CYAN, RED = "#ffd23f", "#22d3ee", "#ff3b30"


def cam(at, pos, target, fov=50, move="hold", amount=None, punch=None):
    s = {"at": at, "cam": list(pos), "target": list(target), "fov": fov, "move": move}
    if amount is not None:
        s["amount"] = amount
    if punch:
        s["punch"] = punch
    return s


def front(at, pos, yaw, dist, z=5.0, tz=None, ang=0.0, fov=50, move="hold", amount=None):
    """a camera `dist` studs in front of someone at pos facing `yaw` (ang turns it round them), aimed at the face."""
    a = math.radians(yaw + ang)
    fx, fy = -math.sin(a), math.cos(a)
    return cam(at, [pos[0] + fx * dist, pos[1] + fy * dist, z], [pos[0], pos[1], z - 0.4 if tz is None else tz],
               fov, move, amount)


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


def board(image, pos, w, h, top, yaw=0, name="sign", **kw):
    return prop("sign_board", pos, yaw, name=name, opts={"image": image, "w": w, "h": h, "top": top}, **kw)


def banner(image, pos, w, h, top, yaw=0, name="banner", **kw):
    return prop("banner2", pos, yaw, name=name, opts={"image": image, "w": w, "h": h, "top": top}, **kw)


def grown(p, size):
    p["scale"] = size
    return p


def grow(at, x, y, yaw=0, z=0.0, size=1.0, start=0.25):
    """a potato popping into existence: tiny -> overshoot -> its size."""
    return [[at, x, y, yaw, z, 0, size * start], [at + "+0.18", x, y, yaw, z, 0, size * 1.12],
            [at + "+0.32", x, y, yaw, z, 0, size]]


def poof(at, pos, big=False, color=GOLD):
    """the transformation: golden sparkles + a white puff (+ the sound)."""
    x, y, z = pos
    return [[at, "sparkle", {"pos": [x, y, z + 1.5], "n": 12 if big else 7, "area": 5.0 if big else 1.8,
                              "color": color, "size": 1.6 if big else 0.9}],
            [at, "dust", {"pos": [x, y, z], "n": 12 if big else 8, "size": 2.6 if big else 1.1,
                          "spread": 8.0 if big else 3.0, "dur": 0.7}]]


def laughs(who, t0, n=5, step=0.28, face="joy"):
    """people laughing: rocking between two laugh poses."""
    out = []
    for k in range(n):
        out.append({"who": who, "do": "pose", "pose": "laugh" if k % 2 == 0 else "laugh2",
                    "face": face if k == 0 else None, "at": "%s+%.2f" % (t0, k * step) if isinstance(t0, str) else t0 + k * step})
    return [{k: v for k, v in d.items() if v is not None} for d in out]


UP = {"rarm.swing": 168, "rarm.raise": -6, "head.nod": -18}                      # pointing at the sky
LOOKUP = {"head.nod": -34, "torso.pitch": -6}
FLAIL = {"arms.swing": (160, 150), "arms.raise": (-30, -20), "torso.pitch": -14, "head.nod": -20}
ARENA_SCREEN = [-30.0, -33.0, 0.0]


def screen(images, show=None):
    p = prop("jumbotron", ARENA_SCREEN, 0, name="screen", scale=0.8, opts={"images": images})
    if show:
        p["anim"] = {"screen": show}
    return p


def judges(cards=None):
    p = prop("judges_table", [26.0, -26.0, 0.0], -20, name="judges")
    if cards:
        p["anim"] = {"cards": cards}
    return p


JUDGES = {"j1": [22.0, -27.8, -20], "j2": [25.8, -29.2, -20], "j3": [29.6, -30.6, -20]}

# ================================================================ HOOK: the random superpower (0 - 11 s)
beat(LINES[0], set="maple_street", look="day", grade="vivid", life=[3, 1],
     place={"nova": [-34.0, 4.0, -90], "bolt": [40.0, -3.0, 90], "blink": [6.0, 12.4, 20]},
     flying={"nova": 11.0},
     do=[{"who": "nova", "do": "pose", "pose": "superman", "at": 0.0},
         {"who": "nova", "do": "glide", "to": [30.0, -6.0], "at": 0.0, "dur": 4.0},
         {"who": "bolt", "do": "glide", "to": [-36.0, -3.0], "at": "w4", "dur": 0.9, "legs": True, "period": 0.16},
         {"who": "bolt", "do": "face", "face": "grin", "at": "w4"},
         {"who": "blink", "do": "vanish", "at": "w8"}],
     props=[prop("streak", [44.0, -3.0, 2.6], -90, name="trail", path=[["w4", 44.0, -3.0, -90, 2.6],
                                                                       ["w4+0.9", -36.0, -3.0, -90, 2.6]],
                 show="w4", hide="w4+1.0"),
            prop("tp_ring", [6.0, 12.4, 0.0], name="ring", anim={"pop": ["w8"]})],
     fx=[["w8", "sparkle", {"pos": [6.0, 12.4, 3.0], "n": 8, "area": 1.6, "color": CYAN}]],
     shots=[cam(0.0, [-18.0, 12.0, 8.0], [-24.0, 1.0, 11.0], fov=58),
            cam("w4", [-4.0, 14.0, 3.0], [6.0, -3.0, 3.4], fov=58),
            cam("w7", [-2.0, 26.0, 6.0], [6.0, 8.0, 3.4], fov=50)],
     texts=[[0.2, "WHOOSH!", 1.0], ["w5", "ZOOM!", 0.8]],
     sfx=[["fly_by", 0.0, 0.7], ["whoosh", "w4", 0.6], ["teleport", "w8", 0.6]])

beat(LINES[1], set="maple_street", look="day", grade="vivid", life=[3, 2],
     place={"nova": [-8.0, -12.0, 0]},
     do=[{"who": "nova", "do": "pose", "pose": "superman", "at": 0.0},
         {"who": "nova", "do": "fly", "h": 16.0, "at": 0.1, "dur": 0.9},
         {"who": "nova", "do": "glide", "to": [6.0, -14.0], "at": 0.2, "dur": 1.0}],
     fx=[[0.1, "dust", {"pos": [-8.0, -12.0, 0.0], "n": 8, "size": 1.0, "spread": 3.0}]],
     shots=[cam(0.0, [-2.0, 14.0, 2.0], [-4.0, -14.0, 9.0], fov=60)],
     sfx=[["fly_by", 0.0, 0.8], ["wind", 0.0, 0.25, 1.2]])

beat(LINES[2], set="maple_street", look="day", grade="vivid", life=[2, 1],
     place={"blink": [-14.0, -11.0, 20], "kid": [-6.0, -12.5, -30]},
     do=[{"who": "blink", "do": "vanish", "at": "w1"},
         {"who": "blink", "do": "show", "at": "w1+0.3"},
         {"who": "kid", "do": "shock", "at": "w1+0.2"}],
     props=[prop("tp_ring", [-14.0, -11.0, 0.0], name="ring", anim={"pop": ["w1"]}),
            prop("tp_ring", [12.0, 4.0, 0.0], name="ring2", anim={"pop": ["w1+0.3"]})],
     moves_blink=[12.0, 4.0],
     fx=[["w1", "sparkle", {"pos": [-14.0, -11.0, 3.0], "n": 8, "area": 1.5, "color": CYAN}],
         ["w1+0.3", "sparkle", {"pos": [12.0, 4.0, 3.0], "n": 8, "area": 1.5, "color": CYAN}]],
     shots=[cam(0.0, [-3.0, 15.0, 4.6], [-1.0, -4.0, 3.6], fov=56)],
     sfx=[["teleport", "w1", 0.7]])

beat(LINES[3], set="pine_street", look="day", grade="vivid", life=[0, 0],
     place={"tick": [-2.0, -11.0, 0], "w1": [8.0, -4.0, 90], "w2": [-12.0, 2.0, -90], "w3": [14.0, 4.0, 120]},
     props=[prop("homework_desk", [0.0, -13.4, 0.0], name="homework")],
     do=[{"who": "tick", "do": "draw", "at": "w11", "until": "w15+0.3"},
         {"who": "tick", "do": "face", "face": "grin", "at": "w11"},
         {"who": "w1", "do": "pose", "pose": {"rarm.swing": 40, "larm.swing": -30, "lleg.swing": 25,
                                             "rleg.swing": -25}, "at": 0.0},
         {"who": "w2", "do": "pose", "pose": "wave", "at": 0.0},
         {"who": "w3", "do": "pose", "pose": "point", "at": 0.0}],
     texts=[["w4", "TIME STOPPED", 1.3]],
     flashes=[["w4", 0.35, "#bfe3ff"]],
     shots=[cam(0.0, [6.0, 22.0, 8.0], [0.0, -6.0, 3.0], fov=58),
            front("w8", [-2.0, -11.0], 0, 9.0, z=5.2, tz=4.0, ang=-25, fov=50)],
     sfx=[["time_stop", "w3", 0.7], ["paper_rustle", "w11", 0.5], ["clock_tick", "w12", 0.3]])

# ================================================================ THE BIRTHDAY (11 - 29 s)
FAMILY = {"mom": [-2.6, -3.0, 0], "dad": [1.2, -3.0, 0], "gran": [-6.0, -1.6, 30], "bro": [13.0, -2.4, 60]}
BDAY_PROPS = [prop("poster", [0.0, -12.4, 5.8], name="birthday banner", opts={"image": "birthday_banner", "w": 12.0,
                                                                              "h": 2.8}),
              prop("balloons", [-9.0, -3.5, 0.0], name="balloons"), prop("balloons", [9.0, -3.5, 0.0], name="balloons")]

beat(LINES[4], set="dining_room", look="room", grade="vivid",
     place=dict(FAMILY, max=[13.0, 3.0, 90]),
     props=BDAY_PROPS + [prop("party_table", [0.0, -0.4, 0.0], 180, name="table")],
     do=[{"who": "max", "do": "walk", "to": [6.4, 1.4], "at": 0.0},
         {"who": "max", "do": "face", "face": "happy", "at": "w4"},
         {"who": "mom", "do": "walk", "to": [2.4, -2.8], "at": "w9"},
         {"who": "dad", "do": "walk", "to": [8.8, -2.2], "at": "w9"},
         {"who": "gran", "do": "walk", "to": [0.8, 3.6], "at": "w9"},
         {"who": "bro", "do": "walk", "to": [10.4, 3.8], "at": "w9"},
         {"who": "mom", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w13"},
         {"who": "bro", "do": "wave", "at": "w13"}],
     shots=[cam(0.0, [2.0, 22.0, 7.0], [2.0, -3.0, 4.0], fov=55, move="push", amount=0.1),
            on("w4", "max", "medium", "chest", -30, follow=True),
            cam("w9", [-4.0, 18.0, 6.0], [5.0, -1.0, 3.6], fov=52)],
     texts=[["w5", "HAPPY 18TH!", 1.0]],
     sfx=[["party_horn", "w5", 0.5], ["cheer", "w13", 0.4]])

AURA = [5.0, 0.4, 2.9]
FAM2 = {"mom": [2.4, -2.8, -30], "dad": [8.8, -2.2, 20], "gran": [0.8, 3.6, -60], "bro": [10.4, 3.8, 60]}
beat(LINES[5], set="dining_room", look="room", grade="vivid",
     place=dict(FAM2, max=[6.4, 1.4, 65]),
     props=BDAY_PROPS + [prop("party_table", [0.0, -0.4, 0.0], 180, name="table"),
                         prop("aura", AURA, name="golden light", opts={"r": 0.6}, show="w1")],
     do=[{"who": "max", "do": "pose", "pose": "power", "face": "shock", "at": "w0"},
         {"who": "mom", "do": "shock", "at": "w2"}, {"who": "bro", "do": "shock", "at": "w3"}],
     fx=[["w1", "sparkle", {"pos": AURA, "n": 10, "area": 1.4, "color": GOLD}],
         ["w4", "sparkle", {"pos": AURA, "n": 8, "area": 2.0, "color": GOLD}]],
     flashes=[["w1", 0.45, "#ffe9a8"]],
     not_shown={"hands": "his hands are raised in front of him inside the golden light (aura prop)"},
     shots=[front(0.0, [6.4, 1.4], 65, 8.0, z=5.2, tz=4.4, ang=-20, fov=48, move="push", amount=0.1),
            front("w5", [6.4, 1.4], 65, 11.0, z=6.0, tz=4.0, ang=-35, fov=52)],
     sfx=[["power_up", "w1", 0.8]])

beat(LINES[6], set="dining_room", look="room", grade="vivid",
     place=dict(FAM2, max=[6.4, 1.4, 60]),
     props=BDAY_PROPS + [prop("party_table", [0.0, -0.4, 0.0], 180, name="table"),
                         prop("aura", AURA, name="golden light", opts={"r": 0.7})],
     do=[{"who": "max", "do": "pose", "pose": "power", "face": "joy", "at": 0.0},
         {"who": "mom", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w1"},
         {"who": "dad", "do": "pose", "pose": "flex_r", "face": "grin", "at": "w2"},
         {"who": "gran", "do": "pose", "pose": "hands_on_face", "face": "joy", "at": "w3"},
         {"who": "bro", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w5"}],
     fx=[["w5", "sparkle", {"pos": AURA, "n": 10, "area": 2.0, "color": GOLD}]],
     shots=[front(0.0, [6.4, 1.4], 60, 8.5, z=5.4, tz=4.2, ang=-25, fov=46, move="push", amount=0.1)],
     texts=[["w6", "LEGENDARY?!", 1.0]],
     sfx=[["cheer", "w1", 0.45], ["swell", "w4", 0.4]])

POTATO_AT = [0.0, -0.4, 0.0]
beat(LINES[7], set="dining_room", look="room", grade="vivid",
     place=dict(FAM2, max=[6.0, 1.2, 90]),
     props=BDAY_PROPS + [prop("party_table", [0.0, -0.4, 0.0], 180, name="table", hide="w11"),
                         prop("aura", AURA, name="golden light", opts={"r": 0.7}, hide="w11"),
                         prop("potato", POTATO_AT, name="giant potato", show="w11",
                              path=grow("w11", 0.0, -0.4, 20, 0.0, 1.6))],
     do=[{"who": "max", "do": "pose", "pose": "reach", "face": "joy", "at": "w3"},
         {"who": "max", "do": "face", "face": "shock", "at": "w12"},
         {"who": "mom", "do": "shock", "at": "w11+0.1"}, {"who": "dad", "do": "shock", "at": "w11+0.15"},
         {"who": "gran", "do": "shock", "at": "w11+0.2"}, {"who": "bro", "do": "shock", "at": "w11+0.1"}],
     fx=poof("w11", [0.0, -0.4, 1.0], big=False),
     shots=[front(0.0, [6.0, 1.2], 90, 9.0, z=5.8, tz=3.6, ang=-40, fov=50),
            cam("w11", [15.0, 12.0, 7.0], [2.0, -1.0, 3.0], fov=55, punch="w11+0.05")],
     texts=[["w11", "POOF!", 1.0]],
     sfx=[["potato_poof", "w11", 0.9], ["ui_scratch", "w11-0.15", 0.4]])

beat(LINES[8], set="dining_room", look="room", grade="vivid",
     place=dict(FAM2, max=[6.2, 1.6, 60]),
     props=BDAY_PROPS + [prop("potato", POTATO_AT, 20, name="giant potato", scale=1.6)],
     place_fix={"gran": [2.4, 4.4, -60], "dad": [9.4, -2.6, 20]},
     do=laughs("mom", 0.0) + laughs("dad", 0.1) + laughs("gran", 0.05) + laughs("bro", 0.15) +
     [{"who": "max", "do": "pose", "pose": "shrug", "face": "sad", "at": 0.1}],
     shots=[cam(0.0, [-3.0, 18.0, 5.0], [3.0, -0.5, 3.2], fov=55)],
     texts=[["w2", "HA HA HA!", 1.0]],
     sfx=[["laugh_family", 0.0, 0.8]])

beat(LINES[9], set="dining_room", look="room", grade="vivid",
     place=dict(FAM2, max=[6.0, 1.2, 30]),
     props=BDAY_PROPS + [prop("potato", POTATO_AT, 20, name="giant potato", scale=1.6)],
     do=[{"who": "max", "do": "pose", "pose": "hands_on_head", "face": "shock", "at": "w2"},
         {"who": "max", "do": "face", "face": "sad", "at": "w6"}] + laughs("bro", 0.0, 3),
     shots=[front(0.0, [6.0, 1.2], 30, 5.0, z=5.4, tz=5.0, ang=-10, fov=40, move="push", amount=0.1)],
     texts=[["w5", "USELESS!", 1.0]],
     sfx=[["sad_trombone", "w4", 0.6]])

beat(LINES[10], set="maple_street", look="day", grade="vivid", life=[2, 1],
     place={"max": [-6.0, -11.5, -60]},
     props=[prop("police_car", [2.0, -6.5, 0.0], 90, name="car", opts={"night": False}, hide="w5"),
            grown(prop("potato", [2.0, -6.5, 0.0], name="potato", show="w5", path=grow("w5", 2.0, -6.5, 0, 0.0, 2.2)), 2.2)],
     do=[{"who": "max", "do": "walk", "to": [-3.4, -10.4], "at": 0.0},
         {"who": "max", "do": "pose", "pose": "reach", "face": "worried", "at": "w3"},
         {"who": "max", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": "w6"}],
     fx=poof("w5", [2.0, -6.5, 1.0], big=True),
     shots=[cam(0.0, [-16.0, 16.0, 6.0], [0.0, -8.0, 3.0], fov=52, move="push", amount=0.1),
            cam("w5", [14.0, 14.0, 5.0], [0.0, -8.0, 3.0], fov=55)],
     texts=[["w5", "POOF!", 1.0]],
     sfx=[["potato_poof_big", "w5", 0.8]])

# ================================================================ REJECTED (31 - 41 s)
ACAD = [0.0, -30.6, 0.0]
beat(LINES[11], set="school_front", look="day", grade="vivid", life=[3, 1],
     place={"max": [-2.0, -26.5, 0]},
     props=[{"pos": [0.0, -31.2, 12.6], "size": [31.0, 0.3, 5.0], "color": "#1d4ed8"},
            board("academy_1", ACAD, 16.0, 4.98, 17.8, name="academy", hide="w2"),
            board("academy_2", ACAD, 16.0, 4.98, 17.8, name="academy2", show="w2", hide="w3+0.3"),
            board("academy_3", ACAD, 16.0, 4.98, 17.8, name="academy3", show="w3+0.3")],
     do=[{"who": "max", "do": "hold", "item": "letter", "at": 0.0},
         {"who": "max", "do": "face", "face": "sad", "at": "w3"}],
     shots=[cam(0.0, [0.0, -4.0, 7.0], [0.0, -30.0, 9.0], fov=56),
            cam("w2", [3.0, -18.0, 4.8], [-2.0, -26.5, 4.2], fov=48),
            cam("w3+0.3", [-9.0, -10.0, 6.0], [0.0, -30.0, 10.0], fov=56)],
     texts=[["w1", "REJECTED", 0.7], ["w2+0.1", "REJECTED", 0.7], ["w3+0.4", "REJECTED", 0.8]],
     sfx=[["stamp", "w1", 0.8], ["stamp", "w2+0.1", 0.8], ["stamp", "w3+0.4", 0.8]])

GRAN = [26.0, -12.0, -90]
CANS = [38.0, -12.6, 0.0]
beat(LINES[12], set="maple_street", look="day", grade="vivid", life=[2, 1],
     place={"gran": [26.0, -12.0, -30], "max": [22.0, -9.6, -120]},
     props=[prop("can_fence", CANS, name="cans")],
     do=[{"who": "max", "do": "face", "face": "sad", "at": 0.0},
         {"who": "gran", "do": "turn", "yaw": -90, "at": "w5"},
         {"who": "gran", "do": "face", "face": "laser_eyes", "at": "w5"},
         {"who": "gran", "do": "morph", "glow": 1.0, "at": "w5", "dur": 0.4}],
     shots=[cam(0.0, [30.5, -2.0, 5.4], [24.5, -11.0, 4.4], fov=50)],
     sfx=[["power_up", "w5", 0.4]])

beat(LINES[13], set="maple_street", look="day", grade="vivid", life=[2, 1],
     place={"gran": GRAN, "max": [22.0, -9.6, -120]},
     props=[prop("can_fence", CANS, name="cans",
                 anim={"zap": [["w3", 0], ["w4", 1], ["w5", 2], ["w6", 3], ["w6+0.2", 4]]}),
            prop("laser_beams", [27.0, -12.0, 5.05], -94, name="lasers", opts={"L": 12.5}, show="w2", hide="w6+0.5",
                 path=[["w2", 27.0, -12.0, -94, 5.05, -8], ["w6+0.4", 27.0, -12.0, -84, 5.05, -8]])],
     do=[{"who": "gran", "do": "face", "face": "laser_eyes", "at": 0.0},
         {"who": "gran", "do": "morph", "glow": 1.0, "at": 0.0, "dur": 0.1},
         {"who": "max", "do": "shock", "at": "w3"},
         {"who": "max", "do": "pose", "pose": "hands_on_head", "face": "shock", "at": "w5"}],
     fx=[["w3", "sparkle", {"pos": [34.8, -12.6, 3.3], "n": 3, "area": 0.6, "color": RED}],
         ["w5", "sparkle", {"pos": [38.0, -12.6, 3.3], "n": 3, "area": 0.6, "color": RED}]],
     shots=[cam(0.0, [47.0, -3.0, 6.0], [30.0, -11.5, 4.2], fov=56)],
     texts=[["w3", "ZAP!", 0.8]],
     sfx=[["laser", "w2", 0.6], ["metal", "w3", 0.4], ["metal", "w5", 0.4]])

# ================================================================ THE FRY SHOP + THE NEWS (37 - 49 s)
SHOP = {"max": [-4.0, -6.2, 0], "cook": [3.0, -6.2, 0], "c1": [-11.4, 4.2, -60], "c2": [-6.6, 4.2, 60],
        "c3": [2.4, 6.2, 60], "c4": [11.4, 4.2, 60]}
beat(LINES[14], set="fry_shop", look="room", grade="vivid",
     place=SHOP,
     do=[{"who": "max", "do": "hold", "item": "fries_box", "at": 0.0},
         {"who": "max", "do": "face", "face": "sad", "at": "w2"},
         {"who": "c1", "do": "eat", "item": "fries_box", "at": 0.2},
         {"who": "c3", "do": "eat", "item": "fries_box", "at": 0.4},
         {"who": "cook", "do": "wave", "at": "w6"}],
     shots=[cam(0.0, [0.0, 22.0, 7.0], [0.0, -5.0, 4.0], fov=58, move="push", amount=0.1),
            cam("w5", [-1.0, 4.0, 5.0], [-4.0, -6.2, 4.6], fov=44)],
     sfx=[["sizzle", 0.0, 0.35, 3.0], ["cash_register", "w6", 0.4]])

TV = [8.0, -10.7, 6.6]
beat(LINES[15], set="fry_shop", look="room", grade="vivid",
     place={"max": [-4.0, -6.2, -40], "cook": [3.0, -6.2, -60], "c1": [-11.4, 4.2, -150],
            "c2": [-6.6, 4.2, -150], "c3": [2.4, 6.2, -160], "c4": [11.4, 4.2, 170]},
     do=[{"who": "max", "do": "turn", "yaw": -150, "at": "w4"},
         {"who": "max", "do": "face", "face": "shock", "at": "w6"},
         {"who": "c2", "do": "point", "xy": [8.0, -10.7], "at": "w5"}],
     shots=[cam(0.0, [8.0, 1.5, 6.6], TV, fov=46, move="push", amount=0.1),
            cam("w5", [4.2, -8.8, 5.6], [-4.0, -6.2, 4.8], fov=46)],
     texts=[["w0", "BREAKING NEWS", 1.0]],
     sfx=[["ui_confirm", 0.0, 0.5], ["crowd_murmur", "w5", 0.3]])

beat(LINES[16], set="town_hall", look="day", grade="vivid", life=[4, 2],
     place={"mayor": [2.8, -6.6, -10], "c1": [-6.0, 3.0, 180], "c2": [-2.0, 4.0, 170], "c3": [3.0, 3.4, 190],
            "c4": [7.0, 4.6, 200]},
     props=[prop("podium", [0.0, -5.5, 0.0], name="podium"),
            banner("comp_banner", [0.0, -11.5, 2.4], 12.0, 2.8, 9.0, name="competition banner")],
     do=[{"who": "mayor", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": "w3"},
         {"who": "c2", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w5"},
         {"who": "c4", "do": "wave", "at": "w6"}],
     shots=[cam(0.0, [6.0, 22.0, 9.0], [0.0, -6.0, 5.0], fov=58, move="push", amount=0.1),
            cam("w5", [4.6, 1.0, 5.4], [2.8, -6.6, 4.8], fov=45)],
     sfx=[["cheer", "w3", 0.45], ["mic_feedback", 0.0, 0.25]])

beat(LINES[17], set="town_hall", look="day", grade="vivid", life=[0, 2],
     place={"max": [26.0, 9.0, 120], "j3": [12.0, -0.6, 0]},
     props=[prop("signup_desk", [12.0, 1.0, 0.0], name="sign up desk")],
     do=[{"who": "max", "do": "run", "to": [16.6, 1.6], "at": 0.0},
         {"who": "max", "do": "turn", "yaw": 90, "at": "w2"},
         {"who": "max", "do": "draw", "at": "w2+0.1", "until": "w3+0.3"},
         {"who": "max", "do": "face", "face": "grin", "at": "w2"}],
     shots=[cam(0.0, [24.0, 22.0, 6.0], [16.0, 2.0, 3.2], fov=55),
            cam("w2", [9.0, 12.0, 4.2], [14.0, 1.2, 3.2], fov=46)],
     texts=[["w2+0.2", "SIGNED!", 0.8]],
     sfx=[["whoosh", 0.0, 0.4], ["paper_rustle", "w2", 0.6]])

# ================================================================ TITAN + THE COMPETITION (49 - 73 s)
HEROES = {"nova": [-12.0, 4.0, 20], "bolt": [-8.0, 9.0, 10], "blink": [12.0, 6.0, -20]}
beat(LINES[18], set="arena", look="day", grade="vivid",
     place=dict(HEROES, titan=[0.0, -6.0, 0], max=[8.0, 10.0, 150]),
     props=[screen(["screen_ch1"]), judges()],
     place_j=JUDGES,
     do=[{"who": "titan", "do": "drop", "height": 40.0, "time": 0.9, "at": "w4", "face": "smug"},
         {"who": "titan", "do": "pose", "pose": "flex_r", "face": "smug", "at": "w6"},
         {"who": "max", "do": "shock", "at": "w4+0.1"},
         {"who": "nova", "do": "shock", "at": "w4+0.2"}],
     fx=[["w4", "dust", {"pos": [0.0, -6.0, 0.0], "n": 12, "size": 2.0, "spread": 7.0, "dur": 0.8}]],
     shots=[cam(0.0, [6.0, 34.0, 4.0], [0.0, -10.0, 9.0], fov=60),
            cam("w4", [4.0, 24.0, 12.0], [0.0, -6.0, 4.0], fov=55, punch="w4+0.05"),
            cam("w6+0.2", [1.5, -1.0, 7.4], [0.0, -6.0, 7.0], fov=40)],
     texts=[["w4", "BOOM!", 1.0]],
     sfx=[["boom", "w4", 0.9], ["cheer", "w4+0.4", 0.5]])

beat(LINES[19], set="arena", look="day", grade="vivid",
     place={"titan": [0.0, -2.0, 30], "max": [5.0, 3.4, 120], "nova": [-12.0, 4.0, 20], "bolt": [-8.0, 9.0, 10]},
     props=[screen(["screen_ch1"])],
     do=[{"who": "titan", "do": "point", "xy": [40.0, 30.0], "at": "w3", "face": "smug"},
         {"who": "max", "do": "face", "face": "sad", "at": "w4"}] + laughs("bolt", "w6", 3),
     shots=[cam(0.0, [-9.5, 12.5, 6.0], [2.5, 0.7, 5.4], fov=50),
            front("w6", [0.0, -2.0], 30, 9.5, z=7.2, tz=6.4, ang=15, fov=48)],
     texts=[["w6", "GO MAKE FRIES!", 1.2]],
     sfx=[["laugh_crowd", "w7", 0.4]])

beat(LINES[20], set="arena", look="day", grade="vivid",
     place={"titan": [0.0, -2.0, 30], "max": [5.0, 3.4, 120]},
     props=[screen(["screen_ch1"])],
     do=[{"who": "max", "do": "pose", "pose": "arms_crossed", "face": "angry", "at": "w1"},
         {"who": "titan", "do": "shock", "at": "w2"}],
     shots=[cam(0.0, [2.2, 2.6, 5.3], [5.0, 3.4, 5.0], fov=40)],
     texts=[["w2", "NO.", 0.8]],
     sfx=[["stinger", "w1", 0.3]])

WALLS = [-24.0, -8.0, 8.0, 24.0]
CONT = {"titan": [-28.5, -10.0, -70], "nova": [-12.5, -10.0, -70], "bolt": [3.5, -10.0, -70],
        "max": [19.5, -10.0, -70]}
beat(LINES[21], set="arena", look="day", grade="vivid",
     place=CONT,
     props=[screen(["screen_ch1"])] +
     [prop("concrete_wall", [x, -12.0, 0.0], name="concrete wall",
           anim={"smash": [["w7", "w7+0.3", "w8+0.2", None][i]]} if i < 3 else {}) for i, x in enumerate(WALLS)],
     do=[{"who": "titan", "do": "pose", "pose": "punch", "face": "angry", "at": "w7-0.1"},
         {"who": "nova", "do": "pose", "pose": "punch", "face": "angry", "at": "w7+0.2"},
         {"who": "bolt", "do": "pose", "pose": "punch", "face": "angry", "at": "w8+0.1"},
         {"who": "max", "do": "face", "face": "worried", "at": "w6"}],
     fx=[["w7", "dust", {"pos": [-24.0, -12.0, 1.0], "n": 10, "size": 1.8, "spread": 6.0}],
         ["w7+0.3", "dust", {"pos": [-8.0, -12.0, 1.0], "n": 10, "size": 1.8, "spread": 6.0}],
         ["w8+0.2", "dust", {"pos": [8.0, -12.0, 1.0], "n": 10, "size": 1.8, "spread": 6.0}]],
     shots=[cam(0.0, [0.0, 26.0, 12.0], [0.0, -12.0, 3.0], fov=62, move="push", amount=0.1),
            cam("w7-0.2", [-23.0, -2.0, 4.6], [-26.0, -11.0, 3.8], fov=50)],
     texts=[["w7", "CRASH!", 0.9]],
     not_shown={"wall": "four concrete_wall props (the check only knows maze walls)"},
     sfx=[["punch", "w7", 0.9], ["rubble_crash", "w7", 0.8], ["rubble_crash", "w7+0.3", 0.6],
          ["rubble_crash", "w8+0.2", 0.6], ["cheer", "w8+0.4", 0.4]])

beat(LINES[22], set="arena", look="day", grade="vivid",
     place={"max": [19.5, -10.0, -70], "j1": JUDGES["j1"], "j2": JUDGES["j2"], "j3": JUDGES["j3"]},
     props=[screen(["screen_ch1"]), judges([["w5+0.4", "score_1", "score_10", "score_0"]]),
            prop("concrete_wall", [24.0, -12.0, 0.0], name="wall", hide="w5"),
            grown(prop("potato", [24.0, -12.0, 0.0], name="potato", show="w5", path=grow("w5", 24.0, -12.0, 0, 0.0, 1.5)), 1.5)],
     do=[{"who": "max", "do": "pose", "pose": "reach", "face": "worried", "at": "w1"},
         {"who": "max", "do": "pose", "pose": "shrug", "face": "grin", "at": "w6"},
         {"who": "j2", "do": "pose", "pose": "facepalm", "at": "w6"}],
     fx=poof("w5", [24.0, -12.0, 1.0]),
     shots=[cam(0.0, [21.5, -3.5, 4.8], [20.5, -10.0, 4.0], fov=48),
            cam("w5", [34.0, 6.0, 6.0], [24.0, -18.0, 3.0], fov=58)],
     texts=[["w5", "POOF!", 0.9]],
     not_shown={"wall": "his concrete_wall prop turns into the potato"},
     sfx=[["potato_poof", "w5", 0.9], ["laugh_crowd", "w5+0.5", 0.5]])

BLD = [0.0, -20.0, 0.0]
beat(LINES[23], set="arena", look="day", grade="vivid",
     place={"p1": [-4.0, -21.0, 0], "p2": [0.0, -23.4, 0], "p3": [4.0, -21.0, 0], "fire1": [-14.0, -4.0, -40],
            "fire2": [-10.0, -2.0, -30], "max": [10.0, 4.0, -150], "titan": [-4.0, 4.0, 160]},
     raised={"p1": 12.6, "p2": 12.6, "p3": 12.6},
     props=[screen(["screen_ch1", "screen_ch2"], [["w1", 1]]), prop("burning_building", BLD, name="burning building")],
     do=[{"who": "p1", "do": "wave", "at": 0.0}, {"who": "p2", "do": "pose", "pose": "both_arms_up",
                                                   "face": "scared", "at": 0.2},
         {"who": "p3", "do": "wave", "at": 0.4},
         {"who": "fire1", "do": "run", "to": [-9.0, -8.0], "at": "w6"},
         {"who": "titan", "do": "run", "to": [-4.0, -6.0], "at": "w7"}],
     shots=[cam(0.0, [10.0, 34.0, 6.0], [0.0, -16.0, 9.0], fov=60, move="push", amount=0.08),
            cam("w8", [-12.0, 10.0, 2.5], [0.0, -21.0, 12.0], fov=55)],
     texts=[["w9", "HELP!", 0.9]],
     sfx=[["fire_crackle", 0.0, 0.5, 3.7], ["siren", "w2", 0.35, 3.0], ["gasp_crowd", "w8", 0.4]])

beat(LINES[24], set="arena", look="day", grade="vivid",
     place={"max": [8.6, -15.0, 120], "e1": [4.4, -20.6, 0], "e2": [4.6, -21.0, 0], "e3": [4.2, -21.2, 0],
            "fire1": [-9.0, -8.0, -30], "fire2": [-14.5, -4.5, -20]},
     props=[screen(["screen_ch2"]),
            prop("burning_building", BLD, name="burning building", anim={"clear": ["w8"]}),
            prop("potato", [4.5, -18.6, 0.0], name="potato", show="w8", scale=0.7,
                 path=grow("w8", 4.5, -18.6, 0, 0.0, 0.7) + [["w9+0.2", 4.5, -18.6, 0, 0.0, 0, 0.7],
                                                            ["w11", 12.0, -14.0, 0, 0.0, -360, 0.7]])],
     do=[{"who": "max", "do": "pose", "pose": "reach", "face": "worried", "at": "w1"},
         {"who": "e1", "do": "hide", "at": 0.0}, {"who": "e2", "do": "hide", "at": 0.0},
         {"who": "e3", "do": "hide", "at": 0.0},
         {"who": "e1", "do": "show", "at": "w9"}, {"who": "e1", "do": "run", "to": [0.0, 10.0], "at": "w9"},
         {"who": "e2", "do": "show", "at": "w10"}, {"who": "e2", "do": "run", "to": [6.0, 12.0], "at": "w10"},
         {"who": "e3", "do": "show", "at": "w11"}, {"who": "e3", "do": "run", "to": [-6.0, 12.0], "at": "w11"},
         {"who": "max", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w12"},
         {"who": "fire1", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w12"}],
     fx=poof("w8", [4.5, -18.6, 1.0]),
     shots=[on(0.0, "max", "medium", "chest", -60),
            cam("w8", [4.0, 18.0, 5.0], [4.0, -16.0, 4.0], fov=55, move="pull", amount=0.12)],
     texts=[["w8", "POOF!", 0.9]],
     sfx=[["fire_crackle", 0.0, 0.4, 4.6], ["potato_poof", "w8", 0.9], ["door_open", "w8+0.2", 0.5],
          ["cheer", "w12", 0.6]])

beat(LINES[25], set="arena", look="day", grade="vivid",
     place={"max": [-16.0, 14.0, -120], "titan": [0.0, -14.0, 0]},
     props=[screen(["screen_ch2", "screen_final"], [["w0", 1]])],
     do=[{"who": "max", "do": "walk", "to": [-3.0, 6.0], "at": 0.0},
         {"who": "max", "do": "pose", "pose": "shrug", "face": "worried", "at": "w2"},
         {"who": "titan", "do": "pose", "pose": "flex_l", "face": "smug", "at": "w3"}],
     shots=[cam(0.0, [14.0, 32.0, 14.0], [-4.0, -4.0, 4.0], fov=58, move="push", amount=0.1)],
     sfx=[["cheer", 0.0, 0.45], ["drone", "w2", 0.25]])

beat(LINES[26], set="arena", look="day", grade="vivid",
     place={"max": [0.0, 8.0, 180], "titan": [0.0, -16.0, 0]},
     props=[screen(["screen_final"]),
            prop("streak", [0.0, -16.0, 2.6], 0, name="trail", path=[["w1", 0.0, -16.0, 0, 2.6],
                                                                         ["w6", 0.0, -1.5, 0, 2.6]], show="w1")],
     do=[{"who": "titan", "do": "run", "to": [0.0, -1.5], "at": "w1", "face": "angry"},
         {"who": "max", "do": "pose", "pose": "power", "face": "worried", "at": "w3"}],
     fx=[["w2", "dust", {"pos": [0.0, -12.0, 0.0], "n": 6, "size": 1.2, "spread": 3.0}],
         ["w4", "dust", {"pos": [0.0, -7.0, 0.0], "n": 6, "size": 1.2, "spread": 3.0}]],
     shots=[cam(0.0, [16.0, 4.0, 2.2], [0.0, -6.0, 4.0], fov=58),
            on("w4", "max", "medium", "chest", 0)],
     sfx=[["whoosh", "w1", 0.6], ["step_concrete", "w2", 0.4], ["roar", "w3", 0.3]])

GP = [0.0, -2.0, 0.0]
beat(LINES[27], set="arena", look="day", grade="vivid",
     place={"max": [0.0, 8.0, 180], "titan": [0.0, -1.5, 0]},
     props=[screen(["screen_final"]),
            grown(prop("potato", GP, name="giant potato", show="w11", path=grow("w11", 0.0, -2.0, 0, 0.0, 2.4)), 2.4)],
     do=[{"who": "titan", "do": "pose", "pose": "punch", "face": "angry", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "touch_down", "face": "worried", "at": "w2"},
         {"who": "titan", "do": "fly", "h": 5.6, "dur": 0.25, "at": "w11"},
         {"who": "titan", "do": "pose", "pose": FLAIL, "face": "shock", "at": "w11+0.1"}],
     fx=poof("w11", [0.0, -2.0, 1.0], big=True),
     shots=[cam(0.0, [-12.0, 14.0, 2.6], [0.0, 1.0, 3.0], fov=46),
            cam("w10", [16.0, 22.0, 6.0], [0.0, -1.0, 4.5], fov=55, punch="w11+0.05"),
            cam("w12+0.45", [1.5, 4.5, 12.8], [0.0, -1.5, 12.4], fov=40)],
     texts=[["w11", "POOF!", 1.0]],
     sfx=[["potato_poof_big", "w11", 0.9]])

beat(LINES[28], set="arena", look="day", grade="vivid",
     place={"max": [0.0, 8.0, 180], "titan": [0.0, -2.0, 0]},
     flying={"titan": 5.6},
     props=[screen(["screen_final"]), prop("potato", GP, name="giant potato", scale=2.4)],
     do=[{"who": "titan", "do": "pose", "pose": FLAIL, "face": "shock", "at": 0.0},
         {"who": "titan", "do": "fly", "h": 60.0, "dur": 1.6, "at": "w3"},
         {"who": "titan", "do": "glide", "to": [10.0, -150.0], "dur": 1.6, "at": "w3"},
         {"who": "max", "do": "pose", "pose": LOOKUP, "face": "shock", "at": "w4"}],
     fx=[["w8", "sparkle", {"pos": [10.0, -150.0, 60.0], "n": 1, "size": 4.0}]],
     shots=[on(0.0, "titan", "medium", "chest", 0),
            cam("w3", [0.0, 40.0, 6.0], [0.0, -40.0, 22.0], fov=62)],
     texts=[["w1", "WHOA!", 0.8], ["w4", "WHEEE!", 1.0]],
     sfx=[["slide_whistle", "w1", 0.35], ["fly_by", "w3", 0.6], ["ui_pop", "w8", 0.4]])

beat(LINES[29], set="arena", look="day", grade="vivid",
     place={"max": [0.0, 6.0, 0], "nova": [-8.0, 9.0, 20], "bolt": [8.0, 10.0, -20], "blink": [-14.0, 4.0, 30]},
     props=[screen(["screen_winner"]), prop("confetti", [0.0, 2.0, 0.0], name="confetti",
                                           opts={"w": 60, "d": 40, "h": 24, "n": 320}, anim={"fall": [[0.0, 1.6]]})],
     do=[{"who": "max", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0.0},
         {"who": "nova", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0.2},
         {"who": "bolt", "do": "wave", "at": 0.3}],
     not_shown={"crowd": "the arena's stands are packed with cheering, bouncing fans (part of the set)"},
     shots=[cam(0.0, [30.0, 50.0, 40.0], [0.0, 0.0, 2.0], fov=60, move="push", amount=0.12),
            on(0.9, "max", "medium", "chest", 10)],
     sfx=[["cheer", 0.0, 0.8], ["fireworks", 0.1, 0.4], ["party_horn", 0.2, 0.4]])

# ================================================================ THE METEOR (83 - 102 s)
MET0 = [-150.0, -340.0, 190.0]
MET = [-70.0, -250.0, 120.0]
MET_S = 24.0
beat(LINES[30], set="arena", look="day", grade="vivid",
     place={"max": [0.0, 6.0, 160], "nova": [-8.0, 9.0, 170], "bolt": [8.0, 10.0, 200], "blink": [-14.0, 4.0, 170]},
     props=[screen(["screen_winner", "screen_meteor"], [["w2", 1]]),
            prop("meteor", MET0, name="meteor", scale=MET_S, path=[[0.0] + MET0[:2] + [0] + [MET0[2]],
                                                                   [3.2, -50.0, -175.0, 0, 100.0]])],
     do=[{"who": "max", "do": "pose", "pose": LOOKUP, "face": "shock", "at": "w2"},
         {"who": "nova", "do": "pose", "pose": UP, "face": "scared", "at": "w4"},
         {"who": "bolt", "do": "pose", "pose": "hands_on_head", "face": "scared", "at": "w5"}],
     shots=[cam(0.0, [20.0, 30.0, 3.0], [-35.0, -170.0, 80.0], fov=58),
            cam("w3", [-1.2, 2.5, 4.6], [0.0, 6.0, 4.8], fov=40),
            cam("w5+0.2", [0.0, -12.0, 3.0], [-2.0, 6.0, 4.0], fov=56)],
     texts=[["w4", "METEOR!", 1.0]],
     sfx=[["meteor_roar", 0.0, 0.6, 5.0], ["gasp_crowd", "w2", 0.5], ["town_siren_far", "w5", 0.35]])

MET2 = [-60.0, -235.0, 110.0]
beat(LINES[31], set="arena", look="day", grade="vivid",
     place={"nova": [-20.0, -80.0, 180], "blink": [-30.0, -150.0, 180]},
     flying={"nova": 40.0, "blink": 95.0},
     props=[prop("meteor", MET, name="meteor", scale=MET_S, path=[[0.0] + MET[:2] + [0, MET[2]],
                                                                  [2.0] + MET2[:2] + [0, MET2[2]]])],
     do=[{"who": "nova", "do": "pose", "pose": "superman", "at": 0.0},
         {"who": "nova", "do": "fly", "h": 90.0, "dur": 1.2, "at": 0.0},
         {"who": "nova", "do": "glide", "to": [-45.0, -200.0], "dur": 1.2, "at": 0.0},
         {"who": "nova", "do": "glide", "to": [-20.0, -150.0], "dur": 0.5, "at": "w3+0.2"},
         {"who": "blink", "do": "pose", "pose": "punch", "at": "w2"}],
     props_extra=None,
     fx=[["w3", "sparkle", {"pos": [-48.0, -215.0, 100.0], "n": 6, "area": 6.0, "size": 3.0}],
         ["w3", "dust", {"pos": [-48.0, -215.0, 100.0], "n": 8, "size": 3.0, "spread": 8.0}]],
     shots=[cam(0.0, [30.0, -40.0, 60.0], [-50.0, -210.0, 105.0], fov=50)],
     texts=[["w3", "BONK!", 0.9]],
     sfx=[["meteor_roar", 0.0, 0.5, 2.0], ["fly_by", 0.0, 0.6], ["metal_heavy", "w3", 0.7]])

MET3 = [-55.0, -228.0, 106.0]
beat(LINES[32], set="arena", look="day", grade="vivid",
     place={"titan": [-48.0, -195.0, 180]},
     flying={"titan": 96.0},
     props=[prop("meteor", MET2, name="meteor", scale=MET_S, path=[[0.0] + MET2[:2] + [0, MET2[2]],
                                                                   [1.6] + MET3[:2] + [0, MET3[2]]])],
     do=[{"who": "titan", "do": "pose", "pose": "strain", "face": "angry", "at": 0.0},
         {"who": "titan", "do": "glide", "to": [-44.0, -186.0], "dur": 1.4, "at": "w1"},
         {"who": "titan", "do": "face", "face": "shock", "at": "w3"}],
     fx=[[0.1, "sparkle", {"pos": [-49.0, -205.0, 98.0], "n": 6, "area": 3.0, "size": 2.0, "color": "#ff9a3c"}]],
     shots=[cam(0.0, [-20.0, -150.0, 92.0], [-52.0, -210.0, 100.0], fov=55)],
     sfx=[["meteor_roar", 0.0, 0.6, 1.8], ["stretch_creak", "w1", 0.4]])

beat(LINES[33], set="arena", look="day", grade="vivid",
     place={"max": [2.0, 6.0, 30], "titan": [-4.0, 3.0, -40]},
     props=[screen(["screen_meteor"]), prop("meteor", MET3, name="meteor", scale=MET_S)],
     do=[{"who": "titan", "do": "land", "at": 0.0},
         {"who": "max", "do": "pose", "pose": UP, "face": "angry", "at": "w1"},
         {"who": "titan", "do": "face", "face": "worried", "at": "w3"},
         {"who": "titan", "do": "nod", "at": "w6"}],
     flying={"titan": 6.0},
     shots=[cam(0.0, [-1.0, 20.0, 6.0], [-1.0, 4.5, 5.0], fov=50),
            cam("w5", [-8.0, 16.0, 2.5], MET3, fov=55)],
     sfx=[["thud", 0.3, 0.5], ["meteor_roar", 0.0, 0.3, 2.4]])

beat(LINES[34], set="arena", look="day", grade="vivid",
     place={"max": [2.0, 6.0, 0], "titan": [0.6, 4.6, 0]},
     contacts=[["titan", "max", 0.0, 2.1]],
     props=[prop("meteor", MET3, name="meteor", scale=MET_S)],
     do=[{"who": "titan", "do": "pose", "pose": "superman", "face": "grin", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "superman", "face": "joy", "at": 0.0},
         {"who": "titan", "do": "fly", "h": 26.0, "dur": 1.8, "at": "w1"},
         {"who": "max", "do": "fly", "h": 27.0, "dur": 1.8, "at": "w1"},
         {"who": "titan", "do": "glide", "to": [-6.0, -24.0], "dur": 1.6, "at": "w2"},
         {"who": "max", "do": "glide", "to": [-4.6, -22.6], "dur": 1.6, "at": "w2"}],
     shots=[cam(0.0, [16.0, 26.0, 6.0], [0.0, -6.0, 14.0], fov=60)],
     texts=[["w5", "TEAM UP!", 0.9]],
     sfx=[["fly_by", "w1", 0.8], ["wind", "w1", 0.4, 1.8]])

HERO_SKY = {"titan": [-44.0, -190.0, 180], "max": [-42.6, -192.0, 180]}
beat(LINES[35], set="arena", look="day", grade="vivid",
     place=HERO_SKY, flying={"titan": 100.0, "max": 101.5},
     contacts=[["titan", "max", 0.0, 2.6]],
     props=[prop("meteor", MET3, name="meteor", scale=MET_S,
                 path=[[0.0] + MET3[:2] + [0, MET3[2]], [2.5, -52.0, -222.0, 0, 104.0]])],
     do=[{"who": "titan", "do": "pose", "pose": "superman", "face": "angry", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "reach", "face": "angry", "at": "w5"},
         {"who": "max", "do": "glide", "to": [-45.0, -196.0], "dur": 0.6, "at": "w5"},
         {"who": "titan", "do": "glide", "to": [-46.4, -194.0], "dur": 0.6, "at": "w5"}],
     fx=[["w6", "sparkle", {"pos": [-48.0, -205.0, 101.0], "n": 6, "area": 2.0, "color": GOLD, "size": 1.4}]],
     shots=[cam(0.0, [15.0, -135.0, 108.0], [-46.0, -205.0, 103.0], fov=62),
            cam("w5", [-18.0, -176.0, 114.0], [-47.0, -204.0, 103.0], fov=55)],
     texts=[["w0", "3", 0.5], ["w2", "2", 0.5], ["w4", "1", 0.5]],
     sfx=[["countdown_beep", "w0", 0.3], ["countdown_beep", "w2", 0.3], ["countdown_beep", "w4", 0.3],
          ["riser", "w0-0.4", 0.5], ["meteor_roar", 0.0, 0.6, 2.4]])

METP = [-52.0, -222.0, 104.0]
beat(LINES[36], set="arena", look="day", grade="vivid",
     place={"titan": [-30.0, -175.0, 160], "max": [-28.6, -177.0, 160]}, flying={"titan": 102.0, "max": 103.5},
     contacts=[["titan", "max", 0.0, 2.3]],
     props=[prop("meteor", METP, name="meteor", scale=MET_S, hide="w0+0.15"),
            prop("potato", METP, name="gigantic potato", show="w0+0.15", scale=10.5,
                 path=[["w0+0.15"] + METP[:2] + [0, METP[2] - 14.0, 0, 3.0], ["w0+0.4"] + METP[:2] + [0, METP[2] - 14.0, 0, 12.0],
                       ["w0+0.6"] + METP[:2] + [0, METP[2] - 14.0, 0, 10.5]])],
     do=[{"who": "titan", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w2"},
         {"who": "max", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w3"}],
     fx=poof("w0+0.15", [METP[0], METP[1], METP[2] - 8.0], big=True),
     flashes=[["w0+0.15", 0.6, "#fff3c4"]],
     shots=[cam(0.0, [10.0, -120.0, 110.0], [-48.0, -215.0, 96.0], fov=60),
            cam("w3", [8.0, 24.0, 2.0], [-40.0, -200.0, 80.0], fov=56)],
     texts=[["w0+0.15", "POOF!", 1.1]],
     sfx=[["potato_poof_big", "w0+0.15", 1.0], ["cheer", "w3", 0.5]])

beat(LINES[37], set="field", look="day", grade="vivid",
     place={"titan": [-34.0, -118.0, 30]}, flying={"titan": 62.0},
     props=[prop("potato", [-40.0, -126.0, 50.0], name="gigantic potato", scale=10.5,
                 path=[[0.0, -40.0, -126.0, 0, 50.0, 0, 10.5], ["w6", 0.0, -40.0, 0, 0.0, 30, 10.5],
                       ["w6+0.2", 0.0, -40.0, 0, 0.0, 30, 10.5]])],
     do=[{"who": "titan", "do": "pose", "pose": "strain", "face": "angry", "at": 0.0},
         {"who": "titan", "do": "glide", "to": [6.0, -30.0], "dur": 1.8, "at": 0.0},
         {"who": "titan", "do": "fly", "h": 14.0, "dur": 1.8, "at": 0.0}],
     fx=[["w6", "dust", {"pos": [0.0, -40.0, 0.0], "n": 16, "size": 5.0, "spread": 22.0, "dur": 1.0}]],
     shots=[cam(0.0, [40.0, 60.0, 30.0], [-10.0, -50.0, 10.0], fov=60)],
     texts=[["w6", "THUD!", 1.0]],
     sfx=[["fly_by", 0.0, 0.6], ["boom", "w6", 1.0], ["rubble_crash", "w6+0.1", 0.5]])

# ================================================================ THE ENDING (102 - 115.5 s)
CROWD = {"c1": [-9.0, 4.0, 190], "c2": [-4.0, 6.0, 175], "c3": [3.0, 5.0, 185], "c4": [8.0, 4.0, 160],
         "c5": [-12.0, 9.0, 200], "c6": [12.0, 9.0, 160]}
beat(LINES[38], set="town_hall", look="day", grade="vivid", life=[3, 3],
     place=dict(CROWD, maxh=[-2.0, -9.0, 0], titan=[3.0, -9.0, -10]),
     props=[prop("confetti", [0.0, -2.0, 0.0], name="confetti", opts={"w": 36, "d": 24, "h": 18, "n": 260},
                 anim={"fall": [[0.0, 1.7]]})],
     do=[{"who": "maxh", "do": "wave", "at": 0.0}, {"who": "titan", "do": "pose", "pose": "both_arms_up", "at": 0.2},
         {"who": "c1", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0.1},
         {"who": "c3", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0.3},
         {"who": "c5", "do": "wave", "at": 0.2}, {"who": "c6", "do": "pose", "pose": "both_arms_up", "at": 0.4}],
     shots=[cam(0.0, [16.0, 30.0, 14.0], [0.0, -4.0, 4.0], fov=60, move="push", amount=0.1),
            cam(1.0, [-0.5, 4.0, 7.0], [0.5, -9.0, 6.0], fov=50)],
     sfx=[["cheer", 0.0, 0.8], ["fireworks", 0.2, 0.5], ["party_horn", 0.4, 0.4]])

beat(LINES[39], set="town_hall", look="day", grade="vivid", life=[3, 3],
     place=dict(CROWD, maxh=[0.0, -9.0, 0]),
     props=[banner("billboard_max", [0.0, -11.8, 2.4], 9.0, 5.5, 10.4, name="famous superhero billboard")],
     do=[{"who": "maxh", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w1"},
         {"who": "c2", "do": "pose", "pose": "point", "at": "w2"}, {"who": "c4", "do": "wave", "at": "w3"}],
     fx=[["w3", "sparkle", {"pos": [-6.0, 2.0, 6.0], "n": 2, "size": 1.2}],
         ["w5", "sparkle", {"pos": [7.0, 3.0, 6.0], "n": 2, "size": 1.2}]],
     shots=[cam(0.0, [-12.0, 22.0, 6.0], [0.0, -8.0, 6.0], fov=58),
            cam("w4", [4.0, 2.0, 4.0], [0.0, -9.0, 5.2], fov=44, move="push", amount=0.1)],
     texts=[["w3", "HERO!", 0.9]],
     sfx=[["cheer", 0.0, 0.6], ["ui_pop", "w3", 0.3]])

beat(LINES[40], set="town_hall", look="day", grade="vivid", life=[2, 2],
     place={"gran": [6.0, 6.0, 10], "c3": [2.0, 7.0, 170]},
     do=[{"who": "gran", "do": "look", "turn": 20, "at": 0.0},
         {"who": "gran", "do": "face", "face": "laser_eyes", "at": "w2"},
         {"who": "gran", "do": "morph", "glow": 1.0, "at": "w2", "dur": 0.2}],
     shots=[cam(0.0, [5.4, 9.6, 5.3], [6.0, 6.0, 5.0], fov=40)],
     sfx=[["stinger", "w2", 0.35]])

GPF = [0.0, -24.0, 0.0]
beat(LINES[41], set="field", look="day", grade="vivid",
     place={"gran": [11.0, -24.0, 90], "maxh": [16.5, -20.0, 90], "titan": [17.0, -28.0, 90]},
     props=[prop("potato", GPF, name="giant potato", scale=4.0, hide="w9"),
            grown(prop("fries_pile", GPF, name="french fries", show="w9", path=grow("w9", 0.0, -24.0, 0, 0.0, 1.3)), 1.3),
            prop("laser_beams", [10.3, -24.0, 5.05], 90, name="lasers", opts={"L": 9.0}, show="w3", hide="w9",
                 path=[["w3", 10.3, -24.0, 90, 5.05, -10], ["w9", 10.3, -24.0, 96, 5.05, -10]])],
     do=[{"who": "gran", "do": "face", "face": "laser_eyes", "at": 0.0},
         {"who": "gran", "do": "morph", "glow": 1.0, "at": 0.0, "dur": 0.1},
         {"who": "maxh", "do": "shock", "at": "w9+0.1"},
         {"who": "titan", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w9+0.2"}],
     fx=[["w6", "dust", {"pos": [3.0, -24.0, 4.0], "n": 6, "size": 1.6, "spread": 4.0, "color": "#9ca3af"}]] +
     poof("w9", [0.0, -24.0, 2.0], big=True),
     shots=[cam(0.0, [7.0, 6.0, 6.5], [7.0, -24.0, 4.6], fov=60),
            cam("w8", [20.0, 2.0, 9.0], [6.0, -22.0, 4.0], fov=60)],
     texts=[["w9", "SIZZLE!", 1.0]],
     sfx=[["laser", "w3", 0.6], ["laser", "w3+1.1", 0.5], ["sizzle", "w6", 0.6, 1.4], ["potato_poof_big", "w9", 0.8]])

EAT = {"maxh": [-6.0, -10.0, 30], "titan": [6.0, -10.0, -30], "gran": [-2.0, -8.0, 10], "c1": [-12.0, -14.0, 60],
       "c2": [11.0, -15.0, -60], "c3": [-14.0, -6.0, 40], "c4": [14.0, -6.0, -40], "c5": [2.0, -6.0, 0]}
beat(LINES[42], set="field", look="day", grade="vivid", life=[4, 3],
     place=EAT,
     props=[prop("fries_pile", GPF, name="french fries", scale=1.3),
            banner("free_fries", [0.0, -40.0, 0.0], 16.0, 3.7, 16.0, name="free fries banner"),
            prop("confetti", [0.0, -12.0, 0.0], name="confetti", opts={"w": 40, "d": 24, "h": 20, "n": 240},
                 anim={"fall": [["w2", 4.2]]})],
     do=[{"who": w, "do": "eat", "item": "fries_box", "at": 0.1 * k} for k, w in enumerate(EAT) if w != "titan"] +
     [{"who": "titan", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w3"}],
     shots=[on(0.0, ["maxh", "gran"], "medium", "chest", 0),
            cam("w7", [30.0, 50.0, 30.0], [0.0, -18.0, 4.0], fov=60, move="pull", amount=0.2)],
     texts=[["w4", "FREE FRIES!", 1.2]],
     sfx=[["cheer", 0.0, 0.6], ["party_horn", "w2", 0.4], ["fireworks", "w7", 0.4]])

# ------------------------------------------------------------------ cast + write
CAST = {"max": "max", "maxh": "max_hero", "titan": "titan", "gran": "grandma", "mom": "mom", "dad": "dad",
        "bro": "ben", "nova": "nova", "blink": "blink", "bolt": "bolt", "tick": "tick", "kid": "milo",
        "w1": "gary", "w2": "nora", "w3": "skye", "cook": "lunchlady", "c1": "mia", "c2": "jax", "c3": "rosa",
        "c4": "dex", "c5": "ivy", "c6": "remy", "mayor": "mayor", "j1": "mayor", "j2": "principal",
        "j3": "teacher", "fire1": "fire1", "fire2": "fire2", "p1": "tess", "p2": "red", "p3": "pip",
        "e1": "tess", "e2": "red", "e3": "pip"}
# Max wears his SUPER FRIES uniform at work and when he runs straight from work to sign up
for i in (14, 15, 17):
    b = B[i]
    if "place" in b and "max" in b["place"]:
        b["place"]["maxf"] = b["place"].pop("max")
        for d in b.get("do", []):
            if d.get("who") == "max":
                d["who"] = "maxf"
        for sh in b.get("shots", []):
            if sh.get("on") == "max":
                sh["on"] = "maxf"
            elif isinstance(sh.get("on"), list):
                sh["on"] = ["maxf" if n == "max" else n for n in sh["on"]]
CAST["maxf"] = "max_fry"
for b in B:                                           # judges' places + helper keys the engine does not know
    if "place_j" in b:
        b["place"].update(b.pop("place_j"))
    b.pop("moves_blink", None)
    b.pop("props_extra", None)
    if "place_fix" in b:
        b["place"].update(b.pop("place_fix"))
B[18]["place"].update(JUDGES)
B[2]["do"].append({"who": "blink", "do": "glide", "to": [12.0, 4.0], "dur": 0.05, "at": "w1+0.2"})
plan = {"fps": 30, "captions": "reference", "grade": "vivid", "ambience": True, "tail": 1.5,
        "soundtrack": "generated", "music_db": 20, "cast": CAST,
        "highlight": ["superpower", "potato", "useless", "lasers", "titan", "meteor", "gigantic", "fries",
                      "legendary", "rejected", "together"],
        "beats": B}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
print("plan.json: %d beats" % len(B))
