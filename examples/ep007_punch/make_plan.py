"""Episode 007 staging: writes bounce/clips/ep007_punch/plan.json (one beat per narration line).

    python examples/ep007_punch/make_plan.py

Money (never unexplained): Alex $5 -> Brad's 2 punches $2,005 -> 10 punches $12,005 -> pays Brad $5,000 -> $7,005 ->
the car $7,000 -> $5. Brad $8,000 -> $6,000 -> -$4,000 -> +$5,000 = $1,000 -> punches the officer -> $0.
Counters over heads: Alex green, Brad gold (red while dropping / negative / broke). Every punch: the attacker's fist,
the victim knocked back, "+$1,000" (green) over the victim, "-$1,000" (red) over the attacker, a coin burst, a punch
sound. Camera rule: ~60 % wide / full-body, ~30 % medium, ~10 % close (reactions, phone screens are object shots).

Places
  pine_street   road along x (|y| < 9), sidewalks at y +-12, houses beyond; the TOWN RULE billboard at (7, -17)
  school_front  sidewalk y -4.5 .. 5 (actors at y ~0), the road y -22 .. -5 (cameras there), the school behind (+y)
  school_hall   corridor along x, lockers on both walls (y ~ +-6); cameras inside, y -4 .. 5
  jake_bedroom  Alex's room: bed x -10.6..-5.2 / y -7.8..0.8 (top 3.1), desk with a piggy bank (7.6, -5), window back
  rich_street   avenue along x, far sidewalk y -12 with LUXURY MOTORS (glass front y -24, entrance x -7..7, driveway),
                near sidewalk y 12 (mansions behind hedges); the hero car stops in the near lane (y 5)
  car_dealer    showroom: the gold car on the turntable (0, -6), price stand, sales desk (17, -2); cameras from +y
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLIP = os.path.join(ROOT, "bounce", "clips", "ep007_punch")
T = json.load(open(os.path.join(CLIP, "timings.json")))
LINES = [ln["text"] for ln in T["lines"]]
ALEX_C, GREEN, RED, GOLD = "#3dff6e", "#4dff7a", "#ff4040", "#ffd21a"


def cam(at, pos, target, fov=50, move="hold", amount=None, **kw):
    s = {"at": at, "cam": list(pos), "target": list(target), "fov": fov, "move": move}
    if amount is not None:
        s["amount"] = amount
    s.update(kw)
    return s


def front(at, pos, yaw, dist, z=5.0, tz=None, ang=0.0, fov=50, move="hold", amount=None, **kw):
    a = math.radians(yaw + ang)
    fx, fy = -math.sin(a), math.cos(a)
    return cam(at, [pos[0] + fx * dist, pos[1] + fy * dist, z], [pos[0], pos[1], z - 0.4 if tz is None else tz],
               fov, move, amount, **kw)


def on(at, who, size="wide", height="chest", az=0, **kw):
    s = {"at": at, "on": who, "size": size, "height": height, "az": az}
    s.update(kw)
    return s


def R(ref, off):
    """a word reference shifted by off seconds ("w3" + 0.2 -> "w3+0.20"); numbers stay numbers."""
    if isinstance(ref, (int, float)):
        return round(ref + off, 3)
    return "%s%+.2f" % (ref, off) if off else ref


B = []


def beat(text, **kw):
    kw["text"] = text
    kw.setdefault("life", [0, 0])
    i = len(B)                                   # money / coin / dollar times: plain numbers there are absolute
    for key in ("money_events", "coins", "dollars"):                  # seconds, so pin them to this beat
        for it in kw.get(key, []):
            for fld in ("at", "until"):
                if isinstance(it.get(fld), (int, float)):
                    it[fld] = "b%d:%.3f" % (i, it[fld])
    B.append(kw)


def prop(kind, pos, yaw=0, **kw):
    p = {"prop": kind, "pos": list(pos), "yaw": yaw}
    p.update(kw)
    return p


def phone(img, pos, yaw=180, name="phone", **kw):
    """a big phone screen for close-up inserts (prop phone_big: the screen faces the prop's front)."""
    return prop("phone_big", pos, yaw, name=name, opts={"image": img}, **kw)


LPUNCH = {"larm.swing": 92, "larm.twist": 10, "rarm.swing": 30, "rarm.twist": 50, "torso.twist": 22,
          "torso.pitch": 6, "head.turn": -10}
WINDUP = {"rarm.swing": 40, "rarm.raise": 30, "rarm.twist": 60, "larm.swing": 60, "torso.twist": 25, "torso.pitch": -4}
FISTS = {"arms.swing": (70, 70), "arms.twist": (55, 55), "torso.pitch": 4}
HIT = {"head.nod": -18, "torso.pitch": -10, "arms.swing": (25, 25), "arms.raise": (20, 20)}


def punch(att, vic, ref, n=0, left=False, push=0.45, vic_face="joy", vic_col=GREEN, gain=0.75, coins=5, pops=True,
          att_pop=True, money=True):
    """one punch landing at ref: (do, money_events, sfx, coins)."""
    do = [{"who": att, "do": "pose", "pose": LPUNCH if left else "punch", "face": "angry", "at": R(ref, -0.1)},
          {"who": att, "do": "pose", "pose": FISTS, "at": R(ref, 0.2)},
          {"who": vic, "do": "pose", "pose": HIT, "face": "pain", "at": ref},
          {"who": vic, "do": "pose", "pose": "rest", "face": vic_face, "at": R(ref, 0.3)}]
    if push:
        do.append({"who": vic, "do": "backwards", "dist": push, "dur": 0.16, "at": ref})
    ev = []
    if money:
        ev.append({"at": ref, "who": vic, "dv": 1000, "pop": "+$1,000" if pops else False, "color": vic_col,
                   "gain": 0.3})
        ev.append({"at": ref, "who": att, "dv": -1000, "pop": "-$1,000" if (pops and att_pop) else False,
                   "color": RED, "gain": 0.25})
    sfx = [["punch_%d" % (n % 5), ref, gain]]
    cn = [{"kind": "burst", "at": ref, "who": vic, "n": coins}] if coins else []
    return do, ev, sfx, cn


def merge(*parts):
    do, ev, sfx, cn = [], [], [], []
    for p in parts:
        do += p[0]
        ev += p[1]
        sfx += p[2]
        cn += p[3]
    return do, ev, sfx, cn


def alex_m(v, **kw):
    d = {"keys": [[0.0, v]], "color": ALEX_C}
    d.update(kw)
    return d


def brad_m(v, **kw):
    d = {"keys": [[0.0, v]], "z": 7.3}
    d.update(kw)
    return d


CAST = {"alex": "alex", "alex2": "alex", "brad": "brad", "officer": "officer", "dealer": "dealer", "kid": "theo",
        "girl": "mia", "k1": "nora", "k2": "milo", "k3": "lily", "k4": "red", "k5": "zoe", "k6": "ivy"}
RULE = prop("sign_board", [7.0, -17.0, 0.0], 0, name="rule billboard",
            opts={"image": "p7_rule", "w": 7.2, "h": 4.05, "top": 8.2})

# ================================================================ HOOK (0 - 11.5 s): the rule, shown at once
d0 = merge(punch("kid", "alex", 0.3, 0, push=0.5), punch("kid", "alex", "w10", 1, left=True, push=0.4))
beat(LINES[0], set="pine_street", look="day", life=[2, 2],
     place={"alex": [0.0, -12.0, 20], "kid": [-3.4, -10.8, -110]},
     do=d0[0] + [{"who": "alex", "do": "face", "face": "joy", "at": "w4"}],
     money_events=d0[1], coins=d0[3],
     props=[RULE],
     sfx=d0[2] + [["laugh_crowd", "w8", 0.2]],
     shots=[cam(0.0, [5.0, 1.5, 5.5], [-1.2, -11.8, 3.6], 50, "push", 0.25, shake=[0.3, 0.6, 1.6]),
            cam("w5", [-9.0, -0.5, 5.2], [-0.6, -12.0, 3.8], 48, "push", 0.2, shake=["w10", "w10+0.35", 1.4])])
d1 = punch("girl", "alex", "w7", 2, push=0.5)
beat(LINES[1], set="pine_street", look="day", life=[2, 2],
     place={"alex": [0.0, -12.0, 20], "girl": [3.9, -12.7, 110]},
     do=d1[0] + [{"who": "alex", "do": "pose", "pose": "cheer", "face": "joy", "at": "w9"}],
     money_events=d1[1], coins=d1[3], props=[RULE],
     sfx=d1[2] + [["coin_jingle", "w11", 0.5]],
     shots=[cam(0.0, [7.0, -5.5, 7.4], [7.0, -17.0, 6.2], 62, "push", 0.2),
            cam("w6", [7.5, 2.0, 5.4], [1.2, -12.2, 3.6], 50, "push", 0.25, shake=["w7", "w7+0.35", 1.4])])
beat(LINES[2], set="pine_street", look="day", life=[2, 2],
     place={"alex": [0.0, -12.0, 0], "girl": [3.2, -12.8, 110]},
     do=[{"who": "alex", "do": "pose", "pose": {"rarm.swing": 150, "rarm.twist": 20, "head.tilt": 8}, "face": "smug",
          "at": 0.05}],
     sfx=[["whoosh_1", 0.0, 0.3]],
     shots=[front(0.0, [0.0, -12.0], 0, 13.0, 5.4, ang=-12, fov=50, move="push", amount=0.3)])
d3 = punch("kid", "alex", "w3", 3, push=0.45, vic_face="joy")
beat(LINES[3], set="pine_street", look="day", life=[2, 2],
     place={"alex": [0.0, -12.0, 70], "kid": [-3.4, -11.3, -110]},
     do=d3[0] + [{"who": "kid", "do": "pose", "pose": "hands_on_head", "face": "cry", "at": "w4+0.1"}],
     money_events=[d3[1][0], dict(d3[1][1], pop="-$1,000")], coins=d3[3],
     sfx=d3[2] + [["sad_trombone", "w5", 0.45]],
     shots=[cam(0.0, [-11.0, 0.5, 5.2], [-1.6, -11.8, 3.4], 50, "push", 0.25, shake=["w3", "w3+0.3", 1.4]),
            front("w4", [-3.4, -11.3], -110, 5.0, 5.0, ang=30, fov=46, move="push", amount=0.2)])

# ================================================================ $5 (12 - 15.9 s): Alex's room
beat(LINES[4], set="jake_bedroom", look="room",
     place={"alex": [-2.0, 2.0, 0]},
     do=[{"who": "alex", "do": "hold", "item": "phone", "at": 0.0},
         {"who": "alex", "do": "pose", "pose": "laugh", "face": "joy", "at": "w3"}],
     sfx=[["laugh_family", "w4", 0.25]],
     shots=[cam(0.0, [5.0, 10.5, 7.5], [-2.0, 1.5, 2.8], 62, "push", 0.2)])
beat(LINES[5], set="jake_bedroom", look="room",
     place={"alex": [4.6, -2.0, 20]},
     money={"alex": alex_m(5)},
     do=[{"who": "alex", "do": "pose", "pose": "shrug", "face": "sad", "at": "w3"}],
     sfx=[["coin_down_1", "w3", 0.4]],
     shots=[cam(0.0, [-1.0, 7.5, 6.5], [6.0, -3.0, 3.4], 56, "push", 0.25)])

# ================================================================ BRAD (15.9 - 32.7 s): school front
d6 = punch("brad", "alex", "w12", 0, push=0.6, vic_face="shock")
beat(LINES[6], set="school_front", look="day", life=[2, 2],
     place={"alex": [-1.5, 0.3, -90], "brad": [18.0, 0.8, 90]},
     money={"alex": alex_m(5), "brad": brad_m(8000)},
     dollars=[{"who": "brad", "at": 0.0, "until": "w7", "rate": 2.5}],
     do=[{"who": "brad", "do": "walk", "to": [1.1, 0.3], "at": 0.0},
         {"who": "brad", "do": "face", "face": "smug", "at": 0.1}] + d6[0],
     money_events=d6[1], coins=d6[3],
     sfx=d6[2] + [["step_concrete_1", 0.2, 0.3]],
     shots=[on(0.0, "brad", size=0.38, height="chest", az=-50, follow=True),
            cam("w7", [-4.0, -15.0, 5.2], [0.0, 0.3, 3.8], 50, "push", 0.25, shake=["w12", "w12+0.35", 1.6])])
beat(LINES[7], set="school_front", look="day", life=[0, 2],
     place={"alex": [-2.1, 0.3, 200], "brad": [1.1, 0.3, 90]},
     money={"alex": alex_m(1005), "brad": brad_m(7000)},
     do=[{"who": "alex", "do": "hold", "item": "phone", "at": 0.0},
         {"who": "alex", "do": "face", "face": "shock", "at": 0.1}],
     props=[phone("p7_bank_a1005", [-2.1, -4.0, 0.6], show="w2")],
     sfx=[["message_ping", "w1", 0.6], ["ui_confirm_1", "w4", 0.4]],
     shots=[cam(0.0, [-12.0, -12.0, 6.0], [-1.5, 0.3, 3.8], 52, "push", 0.2),
            cam("w2", [-2.1, -10.6, 3.5], [-2.1, -4.0, 3.5], 48, "push", 0.25)])
beat(LINES[8], set="school_front", look="day", life=[2, 2],
     place={"alex": [-2.1, 0.3, -90], "brad": [1.1, 0.3, 90]},
     do=[{"who": "brad", "do": "pose", "pose": "point", "face": "angry", "at": 0.1}],
     shots=[front(0.0, [1.1, 0.3], 90, 5.5, 6.2, ang=-55, fov=46, move="push", amount=0.2)])
d9 = punch("brad", "alex", "w1", 1, left=True, push=0.6, vic_face="joy")
beat(LINES[9], set="school_front", look="day", life=[2, 2],
     place={"alex": [-2.1, 0.3, -90], "brad": [0.6, 0.3, 90]},
     money={"alex": alex_m(1005), "brad": brad_m(7000)},
     do=d9[0], money_events=d9[1], coins=d9[3], sfx=d9[2] + [["gasp_crowd", "w2", 0.3]],
     shots=[cam(0.0, [-1.0, -13.0, 3.2], [-0.8, 0.3, 4.0], 52, "push", 0.3, shake=["w1", "w1+0.35", 1.8])])
beat(LINES[10], set="school_front", look="day", life=[2, 2],
     place={"alex": [-2.7, 0.3, 200], "brad": [0.6, 0.3, 90]},
     money={"alex": alex_m(2005), "brad": brad_m(6000)},
     do=[{"who": "alex", "do": "pose", "pose": "cheer", "face": "joy", "at": 0.05}],
     coins=[{"kind": "burst", "at": t, "pos": [-2.7, 3.4, 4.4], "n": 5, "spread": 2.5}      # a fountain from just
            for t in (0.0, 0.3, 0.6, 0.9, 1.2)],                                         # BEHIND his head: face clear
     sfx=[["coin_jingle", 0.0, 0.5], ["cheer", "w1", 0.25]],
     shots=[front(0.0, [-2.7, 0.3], 200, 14.0, 5.6, ang=-10, fov=52, move="push", amount=0.25)])
beat(LINES[11], set="school_front", look="day", life=[2, 2],
     place={"alex": [-2.7, 0.3, 200], "brad": [3.0, 1.5, -90]},
     money={"alex": alex_m(2005), "brad": brad_m(6000)},
     do=[{"who": "alex", "do": "hold", "item": "phone", "at": 0.0},
         {"who": "brad", "do": "walk", "to": [22.0, 1.5], "at": 0.0}],
     sfx=[["ui_toggle_1", "w1", 0.4]],
     shots=[cam(0.0, [-9.0, -10.0, 5.4], [-1.0, 0.6, 3.6], 52, "push", 0.2)])
beat(LINES[12], set="school_front", look="day", life=[2, 2],
     place={"alex": [-2.7, 0.3, 200]},
     money={"alex": alex_m(2005)},
     do=[{"who": "alex", "do": "hold", "item": "phone", "at": 0.0}],
     props=[phone("p7_bank_a5", [-2.7, -4.2, 0.6], show="w4", hide="w7-0.15"),
            phone("p7_bank_a2005", [-2.7, -4.2, 0.6], show="w7-0.15", name="balance")],
     sfx=[["ui_pop_2", "w7-0.15", 0.5], ["cash_register", "w7", 0.4]],
     shots=[cam(0.0, [-9.5, -9.0, 5.2], [-2.0, 0.4, 3.8], 52, "push", 0.2),
            cam("w4", [-2.7, -10.8, 3.5], [-2.7, -4.2, 3.5], 48, "push", 0.3)])

# ================================================================ THE PLAN (32.7 - 51.9 s): the school hallway
beat(LINES[13], set="school_hall", look="hall", life=[1, 1],
     place={"alex": [-6.0, -3.0, 30], "brad": [10.0, 3.5, 160]},
     money={"alex": alex_m(2005), "brad": brad_m(6000)},
     do=[{"who": "alex", "do": "pose", "pose": "think", "face": "sus", "at": "w2"},
         {"who": "alex", "do": "turn", "yaw": 70, "at": "w3"}],
     sfx=[["idea", "w4", 0.35]],
     shots=[cam(0.0, [-18.0, 2.0, 6.5], [-5.0, -2.0, 3.5], 58, "push", 0.2)])
beat(LINES[14], set="school_hall", look="hall", life=[1, 1],
     place={"brad": [6.0, 0.0, 20], "k1": [9.5, 1.5, 120]},
     money={"brad": brad_m(6000)},
     money_events=[{"at": "w3", "who": "brad", "dv": 0, "pop": "-$1,000", "color": RED, "gain": 0.3},
                   {"at": "w10", "who": "brad", "dv": 0, "pop": "-$1,000", "color": RED, "gain": 0.3}],
     do=[{"who": "brad", "do": "pose", "pose": "laugh2", "face": "joy", "at": 0.1}],
     sfx=[["laugh_crowd", 0.2, 0.15]],
     shots=[cam(0.0, [-8.0, 3.0, 6.5], [6.0, 0.0, 4.2], 58, "push", 0.2),
            front("w5", [6.0, 0.0], 20, 11.0, 5.3, tz=5.0, ang=-20, fov=52, move="push", amount=0.2)])
beat(LINES[15], set="school_hall", look="hall", life=[1, 1],
     place={"alex": [-6.0, -3.0, -40]},
     money={"alex": alex_m(2005)},
     do=[{"who": "alex", "do": "pose", "pose": "point", "face": "smug", "at": "w2"}],
     fx=[["w4", "sparkle", {"pos": [-6.0, -3.0, 7.4], "n": 6, "area": 1.0, "color": "#ffd23f", "size": 0.5}]],
     sfx=[["idea", "w2", 0.5]],
     shots=[front(0.0, [-6.0, -3.0], -40, 12.0, 5.6, ang=10, fov=52, move="push", amount=0.25)])
beat(LINES[16], set="school_hall", look="hall", life=[1, 1],
     place={"alex": [-0.5, 0.2, -115], "brad": [3.6, 0.2, 90]},
     money={"alex": alex_m(2005, hide=True), "brad": brad_m(6000)},
     do=[{"who": "alex", "do": "pose", "pose": "point", "face": "happy", "at": "w5"},
         {"who": "brad", "do": "face", "face": "shock", "at": "w6"}],
     shots=[cam(0.0, [5.5, -5.4, 5.3], [0.5, 0.2, 4.8], 52, "push", 0.15),
            front("w6", [3.6, 0.2], 90, 8.0, 5.4, tz=5.3, ang=-40, fov=54, move="push", amount=0.15)])
beat(LINES[17], set="school_hall", look="hall", life=[0, 0],
     place={"alex": [-0.5, 0.2, -90], "brad": [3.6, 0.2, 90]},
     money={"alex": alex_m(2005, hide=True), "brad": brad_m(6000)},      # Alex's counter overlapped Brad's here
     do=[{"who": "brad", "do": "pose", "pose": "laugh", "face": "joy", "at": 0.05},
         {"who": "brad", "do": "pose", "pose": "reach", "face": "happy", "at": "w3-0.2"},
         {"who": "alex", "do": "pose", "pose": "reach", "face": "smug", "at": "w3-0.2"}],
     sfx=[["laugh_crowd", 0.1, 0.15], ["hit_soft_light_1", "w3", 0.4]],
     shots=[front(0.0, [3.6, 0.2], 90, 12.0, 5.8, ang=-50, fov=52, move="push", amount=0.15),
            cam("w3-0.3", [-5.0, 5.5, 5.2], [1.6, 0.2, 4.3], 60)])
beat(LINES[18], set="school_hall", look="hall", life=[1, 1],
     place={"brad": [3.6, 0.2, 20]},
     money={"brad": brad_m(6000)},
     dollars=[{"who": "brad", "at": 0.0, "until": "end", "rate": 4.0}],
     do=[{"who": "brad", "do": "pose", "pose": FISTS, "face": "smug", "at": 0.1}],
     sfx=[["money_flutter", 0.2, 0.4]],
     shots=[front(0.0, [3.6, 0.2], 20, 13.0, 5.8, ang=-15, fov=52, move="push", amount=0.25)])
beat(LINES[19], set="school_hall", look="hall", life=[0, 0],
     place={"alex": [-0.5, 0.2, -20]},
     do=[{"who": "alex", "do": "face", "face": "smug", "at": 0.0}],
     sfx=[["stinger", "w5", 0.35]],
     shots=[front(0.0, [-0.5, 0.2], -20, 6.5, 4.9, tz=4.6, fov=44, move="push", amount=0.3)])

# ================================================================ TEN PUNCHES (51.9 - 72.2 s): school front, a crowd
CROWD = {"k1": [-8.5, 3.4, -150], "k2": [-4.2, 5.0, 180], "k3": [0.5, 5.6, 170], "k4": [5.2, 5.0, 150],
         "k5": [9.4, 3.4, 120], "k6": [-12.5, 0.6, -120]}
hits = [punch("brad", "alex", round(0.4 + 0.25 * i, 2), i, left=bool(i % 2), push=0, gain=0.6, coins=3, pops=(i == 0))
        for i in range(10)]
for _h in hits:                     # the coins burst from just BEHIND his head (away from both cameras): his face and
    for _c in _h[3]:                # his counter stay in front of them
        _c.pop("who")
        _c.update(pos=[-1.3, 3.4, 4.4], spread=2.5)
d20 = merge(*hits)
beat(LINES[20], set="school_front", look="day", life=[0, 0],
     place=dict({"alex": [-1.3, 0.3, 200], "brad": [1.6, 0.3, 90]}, **CROWD),
     money={"alex": alex_m(2005), "brad": brad_m(6000)},
     do=d20[0] + [{"who": c, "do": "pose", "pose": "cheer" if j % 2 else "hands_on_head",
                   "face": "joy" if j % 2 else "shock", "at": 0.3 + 0.1 * j} for j, c in enumerate(CROWD)],
     money_events=d20[1], coins=d20[3],
     contacts=[["brad", "alex", 0.3, "end"]],                   # the ten fists land on Alex: intended contact
     sfx=d20[2] + [["gasp_crowd", 0.3, 0.3], ["cheer", 1.4, 0.3]],
     shots=[cam(0.0, [-2.0, -13.0, 7.5], [0.0, 1.5, 3.4], 56, "push", 0.25, shake=[0.4, 2.8, 0.9]),
            cam(1.65, [3.0, -11.5, 4.4], [0.0, 0.3, 4.6], 60, "push", 0.2, shake=[1.65, 3.1, 1.2])])
beat(LINES[21], set="school_front", look="day", life=[0, 0],
     place=dict({"alex": [-1.3, 0.3, 210], "brad": [1.3, 0.3, 90]}, **CROWD),
     money={"alex": alex_m(12005, scale=1.3), "brad": brad_m(-4000)},
     do=[{"who": "alex", "do": "pose", "pose": "cheer", "face": "joy", "at": 0.05}],
     coins=[{"kind": "rain", "at": 0.0, "until": "end", "area": [-5, -3, 3, 3], "n": 40, "z": 14}],
     props=[phone("p7_bank_a12005", [-1.3, -4.0, 0.6], show="w4-0.1")],
     sfx=[["coin_jingle", 0.0, 0.5], ["message_ping", "w4-0.1", 0.5]],
     shots=[cam(0.0, [-4.0, -14.0, 6.0], [-0.5, 0.6, 3.8], 54, "push", 0.2),
            cam("w4-0.1", [-1.3, -10.6, 3.5], [-1.3, -4.0, 3.5], 48, "push", 0.2)])
beat(LINES[22], set="school_front", look="day", life=[0, 0],
     place=dict({"alex": [-1.3, 0.3, -90], "brad": [1.3, 0.3, 90]}, **CROWD),
     money={"alex": alex_m(12005), "brad": brad_m(-4000)},
     do=[{"who": "alex", "do": "give", "to": "brad", "item": "money_bag", "at": "w4"},
         {"who": "brad", "do": "face", "face": "joy", "at": "w4+0.2"}],
     money_events=[{"at": "w4", "who": "alex", "dv": -5000, "pop": "-$5,000", "color": RED},
                   {"at": "w4", "who": "brad", "dv": 5000, "pop": "+$5,000", "color": GOLD}],
     sfx=[["cash_register", "w4", 0.5], ["money_flutter", "w4", 0.3]],
     shots=[cam(0.0, [0.0, -16.0, 6.0], [0.0, 0.5, 3.6], 52, "push", 0.2)])
beat(LINES[23], set="school_front", look="day", life=[0, 0],
     place=dict({"brad": [1.3, 0.3, 200]}, **CROWD),
     money={"brad": brad_m(1000)},
     money_events=[{"at": "w4", "who": "brad", "dv": 0, "pop": "-$10,000", "color": RED, "gain": 0.4}],
     do=[{"who": "brad", "do": "hold", "item": "money_bag", "at": 0.0},
         {"who": "brad", "do": "face", "face": "joy", "at": 0.0}],
     sfx=[["coin_down_2", "w4", 0.4]],
     shots=[front(0.0, [1.3, 0.3], 200, 14.0, 5.8, ang=15, fov=52, move="push", amount=0.25)])
beat(LINES[24], set="school_front", look="day", life=[0, 0],
     place=dict({"alex": [-1.3, 0.3, 160]}, **CROWD),
     money={"alex": alex_m(7005)},
     money_events=[{"at": "w4", "who": "alex", "dv": 0, "pop": "+$5,000 PROFIT", "color": GREEN, "gain": 0.45}],
     do=[{"who": "alex", "do": "pose", "pose": "cheer", "face": "joy", "at": "w3"}],
     coins=[{"kind": "burst", "at": "w4", "who": "alex", "n": 14}],
     sfx=[["cheer", "w4", 0.3]],
     shots=[front(0.0, [-1.3, 0.3], 160, 14.0, 5.6, ang=-15, fov=52, move="push", amount=0.25)])
beat(LINES[25], set="school_front", look="day", life=[0, 0],
     place=dict({"brad": [1.3, 0.3, 200]}, **CROWD),
     money={"brad": brad_m(1000)},
     money_events=[{"at": "w4", "who": "brad", "dv": 0, "pop": "-$5,000", "color": RED, "gain": 0.4}],
     do=[{"who": "brad", "do": "hold", "item": "money_bag", "at": 0.0}],
     sfx=[["sad_trombone", "w4", 0.3]],
     shots=[cam(0.0, [8.0, -13.0, 5.6], [1.3, 0.3, 3.8], 52, "push", 0.25)])
beat(LINES[26], set="school_front", look="day", life=[2, 2],
     place={"brad": [1.3, 0.3, 200], "alex": [-2.0, -0.6, 150]},
     money={"brad": brad_m(1000), "alex": alex_m(7005)},
     do=[{"who": "brad", "do": "hold", "item": "phone", "at": "w2"},
         {"who": "brad", "do": "face", "face": "neutral", "at": "w3"}],
     sfx=[["ui_toggle_2", "w3", 0.4]],
     shots=[cam(0.0, [9.0, -11.0, 5.6], [0.0, 0.0, 3.6], 54, "push", 0.2)])
beat(LINES[27], set="school_front", look="day", life=[0, 2],
     place={"brad": [1.3, 0.3, 200]},
     do=[{"who": "brad", "do": "pose", "pose": "hands_on_head", "face": "furious", "at": "w3"}],
     props=[phone("p7_bank_b1000", [1.3, -4.0, 0.6], hide="w3-0.1")],
     sfx=[["ui_error_2", 0.1, 0.5], ["gasp_crowd", "w3", 0.25]],
     shots=[cam(0.0, [1.3, -10.6, 3.5], [1.3, -4.0, 3.5], 48, "push", 0.25),
            front("w3-0.1", [1.3, 0.3], 200, 8.0, 5.4, tz=5.4, ang=10, fov=48, move="push", amount=0.25)])

# ================================================================ THE OFFICER (72.2 - 83.9 s)
beat(LINES[28], set="school_front", look="day", life=[1, 2],
     place={"brad": [1.3, 0.3, 150]},
     do=[{"who": "brad", "do": "pose", "pose": FISTS, "face": "furious", "at": 0.0}],
     sfx=[["growl", 0.0, 0.25]],
     shots=[front(0.0, [1.3, 0.3], 150, 8.5, 5.3, tz=5.2, ang=-20, fov=50, move="push", amount=0.3)])
beat(LINES[29], set="school_front", look="day", life=[2, 2],
     place={"alex": [-1.3, 0.3, -90], "brad": [1.9, 0.3, 90], "officer": [-12.0, 1.6, -90]},
     money={"alex": alex_m(7005), "brad": brad_m(1000)},
     do=[{"who": "brad", "do": "pose", "pose": WINDUP, "face": "furious", "at": "w3"},
         {"who": "officer", "do": "walk", "to": [-5.0, 1.0], "at": 0.0},
         {"who": "alex", "do": "face", "face": "sus", "at": "w3"}],
     sfx=[["step_concrete_2", 0.2, 0.3]],
     shots=[cam(0.0, [-1.5, -17.0, 6.2], [-1.2, 0.6, 3.6], 58, "push", 0.2)])
beat(LINES[30], set="school_front", look="day", life=[2, 2],
     place={"alex": [-1.3, 0.3, -90], "brad": [1.9, 0.3, 90], "officer": [-5.0, 1.0, -90]},
     money={"alex": alex_m(7005), "brad": brad_m(1000)},
     do=[{"who": "brad", "do": "pose", "pose": WINDUP, "face": "furious", "at": 0.0},
         {"who": "alex", "do": "walk", "to": [-4.2, -3.6], "at": "w1"},
         {"who": "officer", "do": "walk", "to": [-1.2, 0.4], "at": "w3"}],
     sfx=[["whoosh_0", "w2", 0.5], ["slide_whistle", "w2", 0.3]],
     shots=[cam(0.0, [7.0, -13.0, 5.0], [-2.0, -0.6, 3.6], 56, "push", 0.25)])
d31 = punch("brad", "officer", "w2", 4, push=0.7, vic_face="shock", vic_col=GOLD, coins=10)
beat(LINES[31], set="school_front", look="day", life=[2, 2],
     place={"alex": [-4.2, -3.6, -120], "brad": [1.9, 0.3, 90], "officer": [-1.2, 0.4, -90]},
     money={"alex": alex_m(7005), "brad": brad_m(1000)},
     do=d31[0] + [{"who": "alex", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": "w2+0.1"},
                  {"who": "brad", "do": "face", "face": "shock", "at": "w3"}],
     money_events=d31[1], coins=d31[3],
     sfx=d31[2] + [["gasp_crowd", "w3", 0.4], ["siren", "w4", 0.3]],
     shots=[cam(0.0, [1.0, -16.0, 5.5], [-1.5, -0.6, 3.8], 56, "push", 0.25, shake=["w2", "w2+0.4", 1.8])])
beat(LINES[32], set="school_front", look="day", life=[2, 2],
     place={"officer": [-2.0, 0.6, 210]},
     money_events=[{"at": "w3", "who": "officer", "dv": 0, "pop": "+$1,000", "color": GOLD, "gain": 0.4}],
     do=[{"who": "officer", "do": "pose", "pose": "cheer", "face": "happy", "at": "w2"}],
     coins=[{"kind": "burst", "at": "w3", "who": "officer", "n": 12}],
     sfx=[["cash_register", "w3", 0.35]],
     shots=[front(0.0, [-2.0, 0.6], 210, 12.0, 5.8, ang=10, fov=52, move="push", amount=0.25)])
beat(LINES[33], set="school_front", look="day", life=[2, 2],
     place={"brad": [1.5, 0.3, 190], "officer": [-1.6, 0.6, -80]},
     money={"brad": brad_m(0, color="#ff3b3b")},
     money_events=[{"at": "w2", "who": "brad", "dv": 0, "pop": "-$1,000", "color": RED, "gain": 0.35}],
     do=[{"who": "brad", "do": "pose", "pose": "hands_on_face", "face": "cry", "at": "w2"},
         {"who": "officer", "do": "point", "xy": [1.5, 0.3], "face": "angry", "at": "w3"}],
     sfx=[["sad_trombone", "w2", 0.5]],
     shots=[cam(0.0, [2.0, -15.5, 6.0], [0.2, 0.4, 3.8], 52, "push", 0.25)])

# ================================================================ THE CAR (83.9 - 101.8 s)
beat(LINES[34], set="rich_street", look="day", life=[0, 2],
     place={"alex": [-28.0, -12.0, -90]},
     money={"alex": alex_m(7005, scale=1.15)},
     do=[{"who": "alex", "do": "walk", "to": [-10.0, -12.0], "at": 0.0},
         {"who": "alex", "do": "face", "face": "joy", "at": 0.1}],
     sfx=[["step_concrete_3", 0.1, 0.35]],
     shots=[on(0.0, "alex", size=0.36, height="chest", az=40, follow=True)])
beat(LINES[35], set="rich_street", look="day", life=[0, 2],
     place={"alex": [-9.0, -12.0, -90]},
     money={"alex": alex_m(7005)},
     do=[{"who": "alex", "do": "walk", "to": [0.0, -15.0], "at": 0.0},
         {"who": "alex", "do": "walk", "to": [0.0, -30.0], "at": "w5"}],
     sfx=[["step_concrete_1", 0.1, 0.35], ["door_open_1", "w7", 0.3]],
     shots=[cam(0.0, [14.0, 7.0, 6.5], [-1.0, -22.0, 7.0], 56, "push", 0.2)])
beat(LINES[36], set="car_dealer", look="room", life=[0, 0],
     place={"alex": [-3.5, 2.0, -150], "dealer": [4.5, 1.5, 40]},
     money={"alex": alex_m(7005)},
     do=[{"who": "dealer", "do": "pose", "pose": "ta-da", "face": "happy", "at": 0.1},
         {"who": "alex", "do": "face", "face": "shock", "at": "w2"},
         {"who": "dealer", "do": "face", "face": "joy", "at": "w5"}],
     props=[prop("turntable", [0.0, -6.0, 0.0], 0, name="showroom"),
            prop("sports_car", [0.0, -6.0, 0.35], 30, name="sports car", opts={"color": "#f2b705"}),
            prop("sign_board", [5.0, -1.5, 0.0], -20, name="price", opts={"image": "p7_price", "w": 2.4, "h": 2.93,
                                                                       "top": 5.6})],
     sfx=[["swell", 0.1, 0.35], ["ui_maximize_2", "w5", 0.4]],
     shots=[cam(0.0, [0.5, 13.5, 9.5], [0.0, -2.5, 2.8], 64, "push", 0.2),
            front("w5", [4.5, 1.5], 40, 9.0, 5.6, ang=-15, fov=52, move="push", amount=0.2)])
CAR_DEALER = [prop("turntable", [0.0, -6.0, 0.0], 0, name="showroom"),
              prop("sports_car", [0.0, -6.0, 0.35], 30, name="sports car", opts={"color": "#f2b705"}),
              prop("sign_board", [5.0, -1.5, 0.0], -20, name="price", opts={"image": "p7_price", "w": 2.4,
                                                                         "h": 2.93, "top": 5.6})]
beat(LINES[37], set="car_dealer", look="room", life=[0, 0],
     not_shown={"spot": "an idiom (\"on the spot\"): Alex pays at once"},
     place={"alex": [2.6, 3.0, -90], "dealer": [6.0, 3.0, 90]},
     money={"alex": alex_m(7005)},
     do=[{"who": "alex", "do": "give", "to": "dealer", "item": "money_bag", "at": "w2"},
         {"who": "dealer", "do": "pose", "pose": "cheer", "face": "joy", "at": "w5"}],
     money_events=[{"at": "w2", "who": "alex", "dv": -7000, "pop": "-$7,000", "color": RED, "gain": 0.4}],
     props=CAR_DEALER,
     sfx=[["cash_register", "w2", 0.55]],
     shots=[cam(0.0, [4.0, 13.5, 7.5], [4.0, 1.5, 3.4], 60, "push", 0.2)])
SEAT_D = (-0.55, -7.35)          # the driver's seat of the showroom car (turntable, yaw 30)
beat(LINES[38], set="car_dealer", look="room", life=[0, 0],
     place={"alex": [SEAT_D[0], SEAT_D[1], 30], "dealer": [6.0, 3.0, 140]},
     seated={"alex": "floor"}, raised={"alex": 1.7},
     money={"alex": alex_m(5, scale=1.2)},
     do=[{"who": "alex", "do": "pose", "pose": "cheer", "face": "joy", "at": "w3"}],
     props=CAR_DEALER + [phone("p7_bank_a5end", [-9.0, 9.0, 0.6], 200, hide="w3-0.1")],
     sfx=[["ui_error_1", 0.1, 0.3], ["engine_idle", "w3", 0.5]],
     shots=[cam(0.0, [-7.8, 2.5, 3.5], [-9.0, 9.0, 3.5], 48, "push", 0.2),
            cam("w3-0.1", [-8.0, 6.0, 6.5], [-0.8, -6.8, 2.8], 56, "push", 0.2)])
beat(LINES[39], set="rich_street", look="day", life=[2, 1],
     place={"alex": [-1.15, -36.9, 0]},
     seated={"alex": "floor"}, raised={"alex": 1.75},
     money={"alex": alex_m(5)},
     do=[{"who": "alex", "do": "glide", "to": [-1.15, -14.3], "dur": 1.5, "at": 0.0},
         {"who": "alex", "do": "face", "face": "smug", "at": 0.1}],
     props=[prop("sports_car", [0.0, -36.0, 0.6], 0, name="car", opts={"color": "#f2b705"},
                 path=[[0.0, 0.0, -36.0, 0, 0.6], [1.5, 0.0, -13.4, 0, 0.25]], anim={"wheels": [[0.0, 1.5, 1.6]]})],
     sfx=[["engine_drive", 0.0, 0.6], ["tyre_screech", 1.4, 0.3]],
     shots=[cam(0.0, [9.0, -2.0, 4.2], [0.0, -24.0, 3.4], 52, "push", 0.2)])
beat(LINES[40], set="rich_street", look="day", life=[2, 1],
     place={"brad": [2.0, 12.0, 180]},
     money={"brad": brad_m(0, color="#ff3b3b")},
     do=[{"who": "brad", "do": "face", "face": "sad", "at": 0.0}],
     sfx=[["wind", 0.0, 0.3]],
     shots=[cam(0.0, [2.5, -1.0, 5.0], [2.0, 12.0, 4.0], 52, "push", 0.3)])
beat(LINES[41], set="rich_street", look="day", life=[2, 1],
     place={"brad": [2.0, 12.0, 180]},
     money={"brad": brad_m(0, color="#ff3b3b")},
     do=[{"who": "brad", "do": "pose", "pose": "shrug", "face": "cry", "at": "w2"}],
     sfx=[["sad_trombone", "w3", 0.35]],
     shots=[cam(0.0, [9.0, -3.0, 6.0], [2.0, 12.0, 4.0], 56, "push", 0.2)])
CAR_X = 4.0                       # the hero car stopped in the near lane, nose +x; the driver sits at (x - 0.9, 6.15)
CAR_ON_ROAD = prop("sports_car", [CAR_X, 5.0, 0.0], -90, name="car", opts={"color": "#f2b705"})
beat(LINES[42], set="rich_street", look="day", life=[2, 1],
     place={"alex": [CAR_X - 0.9, 6.15, -90], "brad": [3.0, 10.6, 180]},
     seated={"alex": "floor"}, raised={"alex": 1.35},
     money={"alex": alex_m(5), "brad": brad_m(0, color="#ff3b3b")},
     do=[{"who": "brad", "do": "pose", "pose": "reach", "face": "sad", "at": "w1"}],
     props=[CAR_ON_ROAD],
     sfx=[["engine_idle", 0.0, 0.35]],
     shots=[cam(0.0, [12.0, -3.0, 8.0], [3.0, 8.8, 3.8], 50, "push", 0.2)])
beat(LINES[43], set="rich_street", look="day", life=[2, 1],
     place={"alex": [CAR_X - 0.9, 6.15, -90], "brad": [3.0, 10.6, 180]},
     seated={"alex": "floor"}, raised={"alex": 1.35},
     do=[{"who": "alex", "do": "look", "turn": 60, "at": "w2"}],
     props=[dict(CAR_ON_ROAD, anim={"window": [["w1", 1.0]]})],
     sfx=[["engine_idle", 0.0, 0.3], ["window_shut", "w1", 0.4]],
     shots=[cam(0.0, [13.5, 13.0, 4.6], [3.2, 8.2, 3.2], 60, "push", 0.2)])
beat(LINES[44], set="rich_street", look="day", life=[2, 1],
     place={"alex": [CAR_X - 0.9, 6.15, -90], "brad": [3.0, 10.6, 180]},
     seated={"alex": "floor"}, raised={"alex": 1.35},
     do=[{"who": "alex", "do": "look", "turn": 60, "at": 0.0},
         {"who": "alex", "do": "face", "face": "smug", "at": 0.0},
         {"who": "brad", "do": "face", "face": "cry", "at": "w4"}],
     props=[dict(CAR_ON_ROAD, anim={"window": [[0.0, 1.0]]})],
     sfx=[["engine_idle", 0.0, 0.3]],
     shots=[cam(0.0, [5.2, 10.0, 4.8], [3.1, 6.2, 3.9], 46, "push", 0.25)])

# ================================================================ CTA (105.7 s - end): the car drives off, no black
DRIVE = [(CAR_X, 0.0), (34.0, "end")]
beat(LINES[45], set="rich_street", look="day", life=[2, 1],
     place={"alex": [CAR_X - 0.9, 6.15, -90], "brad": [3.0, 10.6, 180]},
     seated={"alex": "floor"}, raised={"alex": 1.35},
     money={"alex": alex_m(5), "brad": brad_m(0, color="#ff3b3b")},
     do=[{"who": "alex", "do": "glide", "to": [33.1, 6.15], "dur": 2.62, "at": 0.0},
         {"who": "brad", "do": "pose", "pose": "hands_on_head", "face": "cry", "at": "w2"}],
     props=[prop("sports_car", [CAR_X, 5.0, 0.0], -90, name="car", opts={"color": "#f2b705"},
                 path=[[0.0, CAR_X, 5.0, -90], [2.62, 34.0, 5.0, -90]], anim={"wheels": [[0.0, 2.62, 2.0]]})],
     sfx=[["engine_drive", 0.0, 0.6], ["laugh_crowd", "w4", 0.15]],
     shots=[cam(0.0, [-12.0, -6.0, 5.0], [12.0, 6.0, 3.0], 54, "push", 0.15),
            cam(1.35, [4.0, 14.5, 5.2], [26.0, 5.0, 3.2], 52, "push", 0.15)])
beat(LINES[46], set="rich_street", look="day", life=[2, 2],
     place={"alex": [33.1, 6.15, -90]},
     seated={"alex": "floor"}, raised={"alex": 1.35},
     money={"alex": alex_m(5)},
     do=[{"who": "alex", "do": "glide", "to": [120.0, 6.15], "dur": 4.6, "at": 0.0},
         {"who": "alex", "do": "wave", "at": 0.3}],
     props=[prop("sports_car", [34.0, 5.0, 0.0], -90, name="car", opts={"color": "#f2b705"},
                 path=[[0.0, 34.0, 5.0, -90], [4.6, 120.9, 5.0, -90]], anim={"wheels": [[0.0, 4.6, 2.2]]})],
     sfx=[["engine_drive", 0.0, 0.5], ["swell", 0.5, 0.35]],
     shots=[on(0.0, "alex", size=0.42, height="high", az=-35, follow=True),
            cam(2.2, [48.0, -2.0, 11.0], [112.0, 5.0, 1.5], 46, "push", 0.15)])

plan = {"fps": 30, "captions": "phrases", "tail": 2.4, "music_db": 9.5,
        "highlight": ["$1,000", "$5", "$2,005", "$10,000", "$5,000", "$7,005", "Brad", "punched"],
        "ending_waiver": "the story ends on Alex's payoff line; the last two lines are the call to action the user "
                         "asked for (comment question + follow), over the final drive-away scene",
        "structure": {"hook": [0, 3], "conflict": [4, 19], "revelation": [20, 33], "twist": [34, 44],
                      "resolution": [45, 46]},
        "cast": CAST, "beats": B}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
print("wrote %d beats -> %s" % (len(B), os.path.join(CLIP, "plan.json")))
