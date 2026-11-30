"""Episode 002 staging: writes bounce/clips/ep002_every_step/plan.json (one beat per narration sentence).

    python examples/ep002_every_step/make_plan.py

Bright comedy look (day / dusk, no horror). Everybody important has a money counter over the head ("$1,234",
render/money.py): every footstep costs $1 ("-$1" pops), every carried object earns $1 per step ("+$N" pops).
Sets: maple_street (road along x, |y| < 9; far houses at y = -36), school_front (school and road behind, -y),
shoe_store (counter front y = -4.3, parents behind it), jake_bedroom (the hero's room: bed left, desk right,
window in the middle of the back wall y = -8), cafeteria, town_hall (steps edge y = -8, podium (0, -5.5), the
square y = 0..12). The hero is kai in his yellow hoodie; his backpack changes with the plan (hero_* avatars).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLIP = os.path.join(ROOT, "bounce", "clips", "ep002_every_step")
T = json.load(open(os.path.join(CLIP, "timings.json")))
LINES = [ln["text"] for ln in T["lines"]]
DUR = [ln["t1"] - ln["t0"] for ln in T["lines"]]
NEXT = [T["lines"][i + 1]["t0"] - T["lines"][i]["t0"] if i + 1 < len(T["lines"]) else T["duration"] + 1.7 - T["lines"][i]["t0"]
        for i in range(len(T["lines"]))]


def cam(at, pos, target, fov=45, move="hold", amount=None, punch=None):
    s = {"at": at, "cam": list(pos), "target": list(target), "fov": fov, "move": move}
    if amount is not None:
        s["amount"] = amount
    if punch:
        s["punch"] = punch
    return s


def on(at, who, size="medium", height="chest", az=0, top=0.42, **kw):
    s = {"at": at, "on": who, "size": size, "height": height, "az": az}
    if top is not None and size in ("medium", "close", "xclose") or isinstance(size, float):
        s["top_y"] = top
    s.update(kw)
    return s


B = []


def beat(text, **kw):
    kw["text"] = text
    kw.setdefault("life", [0, 0])
    B.append(kw)


def M(v=None, keys=None, **kw):
    d = dict(kw)
    if keys is not None:
        d["keys"] = keys
    else:
        d["v"] = v
    return d


SOLD = lambda x, y, yaw=0: {"prop": "sign_board", "name": "sold", "pos": [x, y, 0.0], "yaw": yaw,  # noqa: E731
                            "opts": {"image": "sold_sign", "w": 3.4, "h": 1.8, "top": 3.8}}

# ============================================================ A. The rule (0 - 16 s)
beat(LINES[0], set="maple_street", look="day", life=[3, 1],
     place={"runner": [-11.0, 3.0, -90], "walker": [6.0, -4.5, 90]},
     do=[{"who": "runner", "do": "run", "to": [13.0, 3.5], "at": 0.0},
         {"who": "runner", "do": "face", "face": "worried", "at": "w3"},
         {"who": "walker", "do": "walk", "to": [-6.0, -4.0], "at": 0.0},
         {"who": "walker", "do": "face", "face": "sad", "at": 0.0}],
     money={"runner": M(100, per_step=-1), "walker": M(57, per_step=-1)},
     shots=[on(0.0, "runner", "medium", "ground", 35, follow=True, amount=0.25),
            on("w4", "runner", "close", "chest", 15, follow=True, top=0.5)],
     sfx=[["whoosh", 0.0, 0.5], ["coin_down", 0.05, 0.3]])

beat(LINES[1], set="maple_street", look="day", life=[2, 1],
     place={"carrier": [9.0, 1.0, 90]},
     do=[{"who": "carrier", "do": "hold", "item": "pizza_box", "at": 0.0},
         {"who": "carrier", "do": "walk", "to": [-7.0, 1.5], "at": 0.0},
         {"who": "carrier", "do": "face", "face": "happy", "at": "w6"}],
     money={"carrier": M(240, per_step=1)},
     shots=[on(0.0, "carrier", "medium", "chest", -30, follow=True),
            on("w6", "carrier", "close", "chest", -10, follow=True, top=0.5)],
     sfx=[["coin_up", "w3", 0.3]])

GUARDS = {"g1": (-3.2, 4.9), "g2": (3.2, 4.9), "g3": (-3.2, -4.9), "g4": (3.2, -4.9)}
beat(LINES[2], set="town_hall", look="day", life=[0, 2],
     place=dict({"mayor": [0.0, 2.3, 0]}, **{g: [x, 2.0 + y, 0] for g, (x, y) in GUARDS.items()}),
     seated={"mayor": "floor"}, raised={"mayor": 4.4},
     props=[{"prop": "palanquin", "name": "chair", "pos": [0.0, 2.0, 0.0]}],
     do=[{"who": "mayor", "do": "face", "face": "smug", "at": 0.0},
         {"who": "mayor", "do": "hold", "item": "mug", "at": "w1", "arm": "down"},
         {"who": "mayor", "do": "look", "turn": 15, "nod": -8, "at": "w3"}],
     money={"mayor": M(5000000, z=5.6)},
     not_shown={"walked": "he HASN'T walked: he sits on his chair, carried"},
     shots=[cam(0.0, [5.5, 15.0, 3.2], [0.0, 2.3, 7.4], fov=40, move="push", amount=0.18)],
     sfx=[["cash_register", 0.0, 0.35]])

beat(LINES[3], set="maple_street", look="day", life=[2, 0],
     place=dict({"mayor": [-12.0, 1.5, -90]}, **{g: [-12.0 + y, 1.5 - x, -90] for g, (x, y) in GUARDS.items()}),
     seated={"mayor": "floor"}, raised={"mayor": 4.4},
     props=[{"prop": "palanquin", "name": "chair", "pos": [-12.3, 1.5, 0.0], "yaw": -90,
             "path": [[0.0, -12.3, 1.5, -90], [round(NEXT[3], 2), -1.3, 1.5, -90]]}],
     do=[{"who": "mayor", "do": "glide", "to": [-1.0, 1.5], "dur": round(NEXT[3], 2), "at": 0.0},
         {"who": "mayor", "do": "face", "face": "smug", "at": 0.0},
         {"who": "mayor", "do": "wave", "at": "w5"}]
        + [{"who": g, "do": "glide", "to": [-1.0 + y, 1.5 - x], "dur": round(NEXT[3], 2), "at": 0.0, "legs": True,
            "phase": 0.5 * (k % 2)} for k, (g, (x, y)) in enumerate(GUARDS.items())],
     money={"mayor": M(5000000, z=5.6)},
     shots=[cam(0.0, [6.0, 13.0, 2.6], [-6.0, 1.5, 4.6], fov=46, move="push", amount=0.12)],
     sfx=[["step_concrete", 0.2, 0.3], ["coin_up", "w3", 0.2]])

beat(LINES[4], set="school_front", look="day", life=[2, 1],
     place={"girl": [-9.0, 1.0, -90], "jax": [8.0, 2.8, 120]},
     do=[{"who": "girl", "do": "walk", "to": [4.0, 1.2], "at": 0.0},
         {"who": "girl", "do": "face", "face": "smug", "at": 0.0},
         {"who": "jax", "do": "face", "face": "shock", "at": "w9"},
         {"who": "jax", "do": "pose", "pose": "hands_on_face", "at": "w9"}],
     money={"girl": M(2500000, per_step=250), "jax": M(14)},
     shots=[on(0.0, "girl", "medium", "chest", 55, follow=True),
            on("w7", "girl", "close", "chest", -20, follow=True, top=0.5)],
     sfx=[["coin_jingle", "w8", 0.3]])

beat(LINES[5], set="driveway", look="day", life=[0, 0],
     place={"baby": [0.0, 4.0, 0]},
     seated={"baby": "floor"}, raised={"baby": 1.05},
     props=[{"prop": "coin_pile", "name": "coins", "pos": [0.0, 3.8, 0.0]}],
     do=[{"who": "baby", "do": "face", "face": "joy", "at": 0.0},
         {"who": "baby", "do": "pose", "pose": "both_arms_up", "at": "w3"}],
     money={"baby": M(1000000, z=3.5, scale=0.85)},
     dollars=[{"who": "baby", "at": 0.0, "rate": 3}],
     coins=[{"kind": "burst", "at": "w3", "pos": [0.0, 3.8, 1.2], "n": 14, "up": 9}],
     shots=[cam(0.0, [0.0, 12.0, 2.2], [0.0, 3.8, 3.0], fov=34, move="push", amount=0.2)],
     sfx=[["coin_jingle", "w3", 0.4], ["cheer", "w3", 0.12, 1.2]])

# ============================================================ B. Me (16 - 28 s)
beat(LINES[6], set="maple_street", look="day", life=[1, 1],
     place={"me": [0.0, 3.0, 0]},
     do=[{"who": "me", "do": "pose", "pose": "shrug", "face": "neutral", "at": "w1"}],
     money={"me": M(302)},
     shots=[on(0.0, "me", "close", "chest", 0, move="push", amount=0.25, top=0.5)],
     sfx=[["ui_pop", "w1", 0.3]])

beat(LINES[7], set="shoe_store", look="room",
     place={"mom": [-6.8, -6.2, 0], "dad": [-1.8, -6.2, 0]},
     do=[{"who": "mom", "do": "wave", "at": "w1"}, {"who": "dad", "do": "face", "face": "happy", "at": 0.0},
         {"who": "dad", "do": "pose", "pose": "point", "at": "w4"}],
     money={"mom": M(5), "dad": M(3)},
     shots=[cam(0.0, [-1.0, 9.0, 5.6], [-3.0, -6.0, 5.0], fov=48, move="push", amount=0.15)],
     sfx=[["bell", 0.0, 0.25, 1.2]])

beat(LINES[8], set="shoe_store", look="room",
     place={"mom": [-6.0, -6.2, 10], "dad": [-2.4, -6.2, -10]},
     do=[{"who": "mom", "do": "face", "face": "sad", "at": 0.0}, {"who": "dad", "do": "face", "face": "sad", "at": 0.0},
         {"who": "dad", "do": "pose", "pose": "facepalm", "at": "w1"},
         {"who": "mom", "do": "look", "nod": 18, "at": "w0"}],
     money={"mom": M(5), "dad": M(3)},
     shots=[cam(0.0, [-2.2, 2.6, 5.0], [-4.2, -5.8, 4.4], fov=46, move="push", amount=0.12)],
     sfx=[["wind", 0.0, 0.25, 1.4], ["sad", "w1", 0.3]])

beat(LINES[9], set="school_front", look="day", life=[2, 2], bus="w3",
     place={"me": [-12.0, 1.2, -90]},
     do=[{"who": "me", "do": "walk", "to": [6.0, 1.4], "at": 0.0},
         {"who": "me", "do": "face", "face": "worried", "at": "w5"}],
     money={"me": M(keys=[[0.0, 302], ["end", 272]], per_step=-1, pop_only=True)},
     shots=[on(0.0, "me", "medium", "chest", 35, follow=True),
            on("w5", "me", "close", "chest", 10, follow=True, top=0.5)])

beat(LINES[10], set="driveway", look="dusk", life=[0, 0],
     place={"me": [9.0, 10.0, 90]},
     do=[{"who": "me", "do": "walk", "to": [-2.0, 10.0], "at": 0.0},
         {"who": "me", "do": "face", "face": "sad", "at": 0.0}],
     money={"me": M(keys=[[0.0, 272], ["end", 242]], per_step=-1, pop_only=True)},
     shots=[on(0.0, "me", "medium", "chest", -35, follow=True)])

beat(LINES[11], set="jake_bedroom", look="room_warm",
     place={"me": [-7.9, -1.2, 0]},
     seated={"me": "bed"},
     props=[{"prop": "poster", "name": "calendar", "pos": [4.6, -7.75, 5.6], "opts": {"image": "calendar_friday", "w": 1.6, "h": 1.92}}],
     do=[{"who": "me", "do": "face", "face": "sad", "at": 0.0},
         {"who": "me", "do": "look", "nod": 16, "at": "w4"}],
     money={"me": M(2)},
     shots=[cam(0.0, [4.6, -3.0, 5.6], [4.6, -7.75, 5.6], fov=34, move="push", amount=0.2),
            on("w2", "me", "medium", "chest", 15, top=0.42)],
     sfx=[["clock_tick", 0.0, 0.3], ["coin_down", "w5", 0.3]])

beat(LINES[12], set="jake_bedroom", look="room_warm",
     place={"me": [6.0, -3.2, -20]},
     props=[{"prop": "poster", "name": "plan", "pos": [8.4, -7.75, 4.9], "opts": {"image": "plan_paper", "w": 1.6, "h": 2.08}}],
     do=[{"who": "me", "do": "pose", "pose": "think", "face": "evil", "at": 0.0},
         {"who": "me", "do": "point", "xy": [8.4, -7.6], "face": "grin", "at": "w5"}],
     money={"me": M(2)},
     shots=[cam(0.0, [3.0, 4.0, 5.2], [7.0, -5.5, 4.6], fov=46, move="push", amount=0.15)],
     sfx=[["idea", "w5", 0.45]])

# ============================================================ C. The plans (28 - 47 s)
beat(LINES[13], set="maple_street", look="day", life=[1, 1],
     place={"me": [0.0, -3.0, 0]},
     do=[{"who": "me", "do": "jump", "dy": 4.0, "height": 3.2, "at": "w2"},
         {"who": "me", "do": "face", "face": "joy", "at": "w2"}],
     money={"me": M(2, per_land=-2)},
     shots=[on(0.0, "me", "medium", "ground", 20, top=0.42)],
     sfx=[["boing_big", "w2", 0.45]])

beat(LINES[14], set="maple_street", look="day", life=[1, 1],
     place={"me": [-2.0, 1.0, -30]},
     do=[{"who": "me", "do": "hop", "at": "w1"}, {"who": "me", "do": "hop", "at": "w4"},
         {"who": "me", "do": "face", "face": "shock", "at": "w2"}],
     money={"me": M(0, per_land=-2)},
     not_shown={"steps": "footsteps: each landing pops -$2"},
     shots=[on(0.0, "me", "medium", "chest", -15, top=0.42)],
     sfx=[["boing", "w1", 0.3], ["boing", "w4", 0.3]])

beat(LINES[15], set="maple_street", look="day",
     place={"me": [0.0, 3.0, 0]},
     do=[{"who": "me", "do": "face", "face": "neutral", "at": 0.0}, {"who": "me", "do": "freeze", "at": 0.0}],
     money={"me": M(-4)},
     shots=[on(0.0, "me", "close", "chest", 0, top=0.5, move="push", amount=0.3)],
     sfx=[["sad", 0.05, 0.4]])

beat(LINES[16], set="maple_street", look="day", life=[2, 1],
     place={"me": [-14.0, 3.0, -90]},
     props=[{"prop": "skateboard", "name": "skateboard", "pos": [-3.5, 3.0, 0.0], "yaw": -90,
             "path": [[0.0, -14.0, 3.0, -90], [round(NEXT[16], 2), 2.0, 3.0, -90]]}],
     do=[{"who": "me", "do": "skate", "to": [2.0, 3.0], "dur": round(NEXT[16], 2), "at": 0.0, "push": 0.65},
         {"who": "me", "do": "face", "face": "joy", "at": 0.0}],
     money={"me": M(-4)},
     shots=[on(0.0, "me", "medium", "ground", 50, follow=True),
            cam("w3", [-1.5, 11.0, 2.0], [-3.5, 3.0, 2.0], fov=50)])

beat(LINES[17], set="maple_street", look="day", life=[1, 1],
     place={"me": [-2.4, 2.8, -40], "cop": [2.4, 2.6, 40]},
     props=[{"prop": "skateboard", "name": "skateboard", "pos": [-2.6, 4.6, 0.0], "yaw": 20},
            {"prop": "police_car", "name": "police", "pos": [1.5, -6.5, 0.0], "yaw": 0, "opts": {"night": False}}],
     do=[{"who": "cop", "do": "give", "to": "me", "item": "fine_ticket", "at": "w2"},
         {"who": "cop", "do": "face", "face": "angry", "at": 0.0},
         {"who": "me", "do": "face", "face": "shock", "at": "w5"}],
     money={"me": M(-4)},
     money_events=[{"at": "w5", "who": "me", "dv": -50, "pop": "-$50", "gain": 0.5}],
     shots=[cam(0.0, [0.0, 14.5, 4.6], [1.0, 1.0, 4.4], fov=46),
            cam("w5", [-4.4, 9.2, 5.0], [-2.4, 2.8, 5.2], fov=36, move="push", amount=0.2)],
     sfx=[["whistle", 0.0, 0.35], ["paper_rustle", "w3", 0.4]])

beat(LINES[18], set="maple_street", look="day", life=[1, 1],
     place={"me": [-8.0, 3.0, -90]},
     props=[{"prop": "skateboard", "name": "skateboard", "pos": [-3.0, 3.0, 0.0], "yaw": -90,
             "path": [[0.0, -8.0, 3.0, -90], [round(NEXT[18], 2), 2.0, 3.0, -90]]}],
     do=[{"who": "me", "do": "skate", "to": [2.0, 3.0], "dur": round(NEXT[18], 2), "at": 0.0, "push": 0.5},
         {"who": "me", "do": "face", "face": "angry", "at": "w1"}],
     money={"me": M(-54, per_step=-1)},
     shots=[on(0.0, "me", "medium", "ground", 65, follow=True)])

beat(LINES[19], set="school_front", look="day", life=[1, 0],
     place={"meb": [-10.0, 1.2, -90]},
     do=[{"who": "meb", "do": "walk", "to": [5.0, 1.2], "at": 0.0},
         {"who": "meb", "do": "hold", "item": "homework", "at": 0.0},
         {"who": "meb", "do": "face", "face": "happy", "at": "w2"}],
     money={"meb": M(-57, per_step=9)},
     shots=[on(0.0, "meb", "medium", "chest", 55, follow=True)],
     sfx=[["coin_up", "w2", 0.3]])

beat(LINES[20], set="school_front", look="day", life=[2, 1],
     place={"meb": [6.0, 1.2, 90]},
     do=[{"who": "meb", "do": "walk", "to": [-8.0, 1.6], "at": 0.0},
         {"who": "meb", "do": "face", "face": "joy", "at": "w2"}],
     money={"meb": M(keys=[[0.0, -21], ["end", 45]], per_step=9, pop_only=True, coins=2)},
     shots=[on(0.0, "meb", "medium", "chest", -20, follow=True)],
     sfx=[["cash_register", "w3", 0.3]])

BOOKS = [("#ef4444", -1.6, -1.2), ("#22c55e", 1.8, -0.6), ("#facc15", -0.6, -2.6), ("#a855f7", 2.4, -2.2),
         ("#f97316", -2.4, 0.4), ("#06b6d4", 0.6, -3.4)]
beat(LINES[21], set="maple_street", look="day", life=[1, 0],
     place={"meb": [0.0, 1.0, 25], "met": [0.0, 1.0, 25]},
     props=[{"prop": "book", "name": "books", "pos": [0.0, 0.0, -5.0], "opts": {"color": c},
             "path": [[0.0, 0.3 * k - 0.6, 0.2, 0, 4.0, 0], ["w3", 0.3 * k - 0.6, 0.2, 0, 4.0, 0],
                      ["w3+0.25", dx * 0.6, 1.0 + dy * 0.4, 90, 6.2, 160], ["w3+0.6", dx, 1.0 + dy, 200, 0.14, 360]],
             "show": "w3"} for k, (c, dx, dy) in enumerate(BOOKS)],
     do=[{"who": "meb", "do": "walk", "to": [0.0, 1.0], "at": 0.0},
         {"who": "meb", "do": "face", "face": "happy", "at": 0.0},
         {"who": "meb", "do": "hide", "at": "w3"},
         {"who": "met", "do": "hide", "at": 0.0}, {"who": "met", "do": "show", "at": "w3"},
         {"who": "met", "do": "shock", "at": "w3+0.05"}],
     money={"meb": M(45), "met": M(45)},
     shots=[on(0.0, "meb", "medium", "chest", 55, top=0.42)],
     sfx=[["rip", "w3", 0.7], ["book_thuds", "w3+0.45", 0.6]])

beat(LINES[22], set="maple_street", look="day", life=[1, 1],
     place={"met": [0.0, 9.6, 0]},
     seated={"met": "floor"},
     props=[{"prop": "book", "name": "books", "pos": [x, y, 0.0], "yaw": yw, "opts": {"color": c}}
            for (c, x, y, yw) in (("#ef4444", -2.2, 8.4, 30), ("#22c55e", 2.0, 9.0, -50), ("#facc15", -1.0, 11.6, 80),
                                  ("#a855f7", 2.6, 11.0, 10))],
     do=[{"who": "met", "do": "face", "face": "teary", "at": 0.0},
         {"who": "met", "do": "look", "nod": 14, "at": "w2"}],
     money={"met": M(keys=[[0.0, 45], ["w3", 0]])},
     money_events=[{"at": "w3", "who": "met", "dv": 0, "pop": "BROKE", "gain": 0.3}],
     shots=[on(0.0, "met", "close", "high", 10, top=0.5, move="push", amount=0.2)],
     sfx=[["sad_trombone", 0.0, 0.45]])

# ============================================================ D. The discovery (47 - 58 s)
beat(LINES[23], set="maple_street", look="day", life=[2, 1],
     place={"oldman": [-15.0, 0.5, -90], "me": [7.0, 6.0, 120]},
     do=[{"who": "oldman", "do": "hold", "item": "marble_bag", "at": 0.0},
         {"who": "oldman", "do": "walk", "to": [3.0, 0.8], "at": 0.0},
         {"who": "oldman", "do": "face", "face": "happy", "at": 0.0},
         {"who": "me", "do": "face", "face": "sus", "at": "w4"},
         {"who": "me", "do": "turn", "yaw": 150, "at": "w5"}],
     money={"oldman": M(84000, per_step=499), "me": M(0)},
     shots=[cam(0.0, [12.0, 14.0, 4.6], [-4.0, 1.0, 4.2], fov=46),
            on("w9", "oldman", "close", "chest", 30, follow=True, top=0.5)],
     sfx=[["coin_jingle", "w10", 0.25]])

beat(LINES[24], set="maple_street", look="day", life=[1, 1],
     place={"oldman": [-4.0, 0.8, -90]},
     do=[{"who": "oldman", "do": "hold", "item": "marble_bag", "at": 0.0},
         {"who": "oldman", "do": "walk", "to": [9.0, 1.0], "at": 0.0},
         {"who": "oldman", "do": "face", "face": "joy", "at": "w3"}],
     money={"oldman": M(keys=[[0.0, 86000], ["end", 312000]], per_step=499, pop_only=True, coins=3)},
     dollars=[{"who": "oldman", "at": 0.0, "rate": 3}],
     shots=[on(0.0, "oldman", "medium", "chest", -25, follow=True, top=0.42)],
     sfx=[["cash_register", "w3", 0.3]])

beat(LINES[25], set="maple_street", look="day", life=[1, 1],
     place={"me": [7.0, 6.0, 20]},
     do=[{"who": "me", "do": "face", "face": "shock", "at": 0.0},
         {"who": "me", "do": "face", "face": "grin", "at": "w3"},
         {"who": "me", "do": "pose", "pose": "think", "at": "w3"}],
     flashes=[["w3", 0.35, "#fff7c2"]],
     money={"me": M(0)},
     shots=[on(0.0, "me", "close", "chest", 0, top=0.5, move="push", amount=0.35)],
     sfx=[["idea", "w3", 0.5]])

beat(LINES[26], set="maple_street", look="day", life=[1, 1],
     place={"me": [-0.8, -8.6, -35]},
     props=[{"prop": "sign_board", "name": "rule", "pos": [-5.0, -12.6, 0.0],
             "opts": {"image": "town_rule", "w": 4.6, "h": 3.3, "top": 7.6}}],
     do=[{"who": "me", "do": "point", "xy": [-5.0, -12.6], "face": "sus", "at": 0.0},
         {"who": "me", "do": "face", "face": "evil", "at": "w5"}],
     money={"me": M(0)},
     shots=[cam(0.0, [-3.6, -1.0, 6.0], [-5.0, -12.6, 5.6], fov=46, move="push", amount=0.25),
            on("w5", "me", "close", "chest", 25, top=0.5)],
     sfx=[["ui_pop", "w7", 0.35]])

# ============================================================ E. The rise (58 - 70 s)
beat(LINES[27], set="jake_bedroom", look="room_warm",
     place={"mes": [-2.0, -5.0, 0]},
     props=[{"prop": "soldier_bin", "name": "soldiers", "pos": [-2.0, -1.6, 0.0]}],
     do=[{"who": "mes", "do": "pose", "pose": "hold_forward", "face": "grin", "at": "w2"},
         {"who": "mes", "do": "face", "face": "evil", "at": "w7"}],
     money={"mes": M(0)},
     shots=[cam(0.0, [-2.0, 6.0, 8.0], [-2.0, -2.6, 2.6], fov=46, move="push", amount=0.15),
            cam("w7", [6.0, -2.0, 5.4], [-2.0, -5.0, 4.6], fov=46)],
     sfx=[["coin_jingle", "w2", 0.2], ["ui_pop", "w7", 0.3]])

beat(LINES[28], set="maple_street", look="day", life=[2, 2],
     place={"mes": [-12.0, 1.0, -90]},
     do=[{"who": "mes", "do": "walk", "to": [4.0, 1.2], "at": 0.0},
         {"who": "mes", "do": "face", "face": "joy", "at": "w2"}],
     money={"mes": M(0, per_step=999, coins=4)},
     shots=[on(0.0, "mes", "medium", "chest", 40, follow=True),
            on("w5", "mes", "close", "chest", -10, follow=True, top=0.5)],
     sfx=[["coin_jingle", "w2", 0.3]])

beat(LINES[29], set="school_front", look="day", life=[2, 1],
     place={"mes": [-14.0, 1.0, -90]},
     do=[{"who": "mes", "do": "run", "to": [12.0, 1.2], "at": 0.0},
         {"who": "mes", "do": "face", "face": "joy", "at": 0.0}],
     money={"mes": M(11988, per_step=999)},
     coins=[{"kind": "spray", "who": "mes", "at": 0.0, "until": "end", "n": 22}],
     shots=[on(0.0, "mes", "medium", "chest", 40, follow=True)],
     sfx=[["whoosh", 0.0, 0.4], ["coin_jingle", 0.3, 0.3]])

CLASS = {"k1": [-5.4, 2.4, 30], "k2": [5.2, 2.6, -35], "k3": [-8.2, -1.8, 45], "k4": [8.2, -1.6, -50]}
beat(LINES[30], set="cafeteria", look="hall",
     place=dict({"mes": [0.0, -0.6, 0]}, **CLASS),
     do=[{"who": k, "do": "shock", "at": "w5+%.2f" % (0.05 * i)} for i, k in enumerate(CLASS)]
        + [{"who": "mes", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w5"}],
     money={"mes": M(keys=[[0.0, 988000], ["w5", 1000998]], z=6.6)},
     coins=[{"kind": "rain", "area": [-6, -3, 6, 2], "at": "w4", "until": "end", "n": 30, "z": 14}],
     shots=[cam(0.0, [0.0, 12.5, 5.0], [0.0, -0.6, 5.4], fov=48, move="push", amount=0.15)],
     sfx=[["cash_register", "w5", 0.45], ["gasp_crowd", "w5", 0.35], ["coin_jingle", "w5", 0.35]])

beat(LINES[31], set="town_hall", look="dusk", life=[0, 1],
     place=dict({"mayor": [3.2, 2.3, -15], "mes": [-4.2, 4.0, 25]},
                **{g: [3.2 + x, 2.0 + y, -15] for g, (x, y) in GUARDS.items()}),
     seated={"mayor": "floor"}, raised={"mayor": 4.4},
     props=[{"prop": "palanquin", "name": "chair", "pos": [3.2, 2.0, 0.0], "yaw": -15}],
     do=[{"who": "mayor", "do": "face", "face": "smug", "at": 0.0},
         {"who": "mayor", "do": "face", "face": "shock", "at": "w4"},
         {"who": "mes", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": "w2"}],
     money={"mayor": M(5000000, z=5.6), "mes": M(keys=[[0.0, 4200000], ["w4", 9999999]])},
     shots=[cam(0.0, [-1.0, 20.0, 6.4], [-0.4, 2.5, 6.6], fov=46, move="push", amount=0.12)],
     sfx=[["cash_register", "w4", 0.35], ["gasp", "w5", 0.3]])

# ============================================================ F. The ending (70 - 86 s)
CROWD = {"c1": [-6.0, 4.0, 180], "c2": [-2.0, 5.0, 180], "c3": [3.0, 4.5, 180], "c4": [7.0, 5.0, 180],
         "c5": [-4.0, 8.0, 180], "c6": [1.0, 8.5, 180]}
beat(LINES[32], set="town_hall", look="dusk", life=[0, 0],
     place=dict({"mayor": [0.0, -7.4, 0]}, **CROWD),
     props=[{"prop": "podium", "name": "podium", "pos": [0.0, -5.5, 0.0]},
            {"prop": "banner2", "name": "banner", "pos": [0.0, -12.0, 2.4], "opts": {"image": "banner_no_toys"},
             "anim": {"unroll": [["w2", "w4"]]}}],
     do=[{"who": "mayor", "do": "face", "face": "furious", "at": 0.0},
         {"who": "mayor", "do": "pose", "pose": "point", "at": "w3"}],
     money={"mayor": M(5000000)},
     shots=[cam(0.0, [2.2, -1.0, 7.4], [0.0, -7.4, 5.6], fov=42, move="push", amount=0.15),
            cam("w3", [0.0, 12.0, 6.4], [0.0, -10.0, 8.0], fov=50)],
     not_shown={"carrying": "the banner says NO CARRYING TOYS"},
     sfx=[["mic_feedback", 0.0, 0.2], ["gasp_crowd", "w4", 0.4]])

beat(LINES[33], set="town_hall", look="dusk", life=[0, 2],
     place={"mes": [0.0, 4.0, 0]},
     do=[{"who": "mes", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": 0.0},
         {"who": "mes", "do": "look", "turn": -10, "nod": -10, "at": "w3"}],
     money={"mes": M(12000000)},
     dollars=[{"who": "mes", "at": 0.0, "rate": 4}],
     coins=[{"kind": "rain", "area": [-5, 1, 5, 6], "at": 0.0, "until": "end", "n": 18, "z": 15}],
     shots=[on(0.0, "mes", "medium", "ground", 15, top=0.42, move="push", amount=0.2)],
     sfx=[["coin_jingle", 0.2, 0.3]])

beat(LINES[34], set="maple_street", look="day", life=[2, 1],
     place={"mes": [0.0, 0.0, 0]},
     props=[SOLD(x, -20.0) for x in (-36.0, -18.0, 0.0, 18.0, 36.0)] + [SOLD(x, 20.0, 180) for x in (-27.0, 9.0, 27.0)],
     do=[{"who": "mes", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w1"}],
     money={"mes": M(12000000)},
     money_events=[{"at": "w1", "who": "mes", "dv": -10000000, "pop": "-$10,000,000", "gain": 0.45}],
     shots=[cam(0.0, [0.0, 30.0, 24.0], [0.0, -14.0, 1.5], fov=50, move="push", amount=0.1)],
     sfx=[["stamp", "w1", 0.5], ["cash_register", "w1+0.1", 0.4]])

beat(LINES[35], set="town_hall", look="day", life=[0, 0],
     place=dict({"mes": [0.0, -7.4, 0]}, **CROWD),
     props=[{"prop": "podium", "name": "podium", "pos": [0.0, -5.5, 0.0]},
            {"prop": "banner2", "name": "banner", "pos": [0.0, -12.0, 2.4], "opts": {"image": "banner_new_rule"},
             "anim": {"unroll": [["w2", "w4"]]}}],
     do=[{"who": "mes", "do": "pose", "pose": "point", "face": "grin", "at": "w1"}],
     money={"mes": M(2000000)},
     shots=[cam(0.0, [0.0, 7.0, 5.4], [0.0, -10.0, 7.6], fov=52, move="push", amount=0.1)],
     sfx=[["cheer", "w4", 0.25, 1.2]])

SQUARE = {"c1": [-8.0, 6.0, 150], "c2": [-4.0, 8.0, 170], "c3": [4.0, 8.0, 190], "c4": [8.0, 6.0, 210],
          "c5": [-6.5, 10.5, 160], "c6": [6.5, 10.5, 200], "mes": [0.0, 9.0, 180]}
beat(LINES[36], set="town_hall", look="day", life=[0, 0],
     place=dict({"mayor": [0.0, 0.0, 0]}, **SQUARE),
     do=[{"who": "mayor", "do": "face", "face": "angry", "at": 0.0},
         {"who": "mayor", "do": "pose", "pose": "point", "face": "furious", "at": "w3"}]
        + [{"who": c, "do": "hop", "at": "w6+%.2f" % (0.07 * i)} for i, c in enumerate(SQUARE) if c != "mes"]
        + [{"who": c, "do": "face", "face": "joy", "at": "w5"} for c in SQUARE],
     money=dict({c: M(300 + 97 * i) for i, c in enumerate(SQUARE)}, mayor=M(2000000, hide=True)),
     money_events=[{"at": "w5+%.2f" % (0.06 * i), "who": c, "dv": 100, "pop": "+$100", "gain": 0.25}
                   for i, c in enumerate(SQUARE)],
     coins=[{"kind": "rain", "area": [-9, 3, 9, 12], "at": "w5", "until": "end", "n": 30, "z": 16}],
     shots=[cam(0.0, [1.8, 4.6, 4.6], [0.0, 0.0, 5.2], fov=44, move="push", amount=0.15),
            cam("w5", [0.0, -6.0, 6.5], [0.0, 8.0, 4.2], fov=56)],
     sfx=[["cheer", "w6", 0.45], ["coin_jingle", "w5", 0.4]])

beat(LINES[37], set="town_hall", look="day", life=[0, 0],
     place=dict({"mayor": [0.0, 0.0, 0]}, **SQUARE),
     do=[{"who": "mayor", "do": "pose", "pose": "arms_crossed", "face": "blank", "at": 0.0},
         {"who": "mayor", "do": "freeze", "at": "w2"}]
        + [{"who": c, "do": "face", "face": "grin", "at": 0.0} for c in SQUARE],
     money=dict({c: M(400 + 97 * i + 100) for i, c in enumerate(SQUARE)}),
     shots=[cam(0.0, [0.0, -6.0, 6.5], [0.0, 8.0, 4.2], fov=56),
            on("w2", "mayor", "close", "chest", 0, top=0.45, move="push", amount=0.25),
            cam("w3+1.4", [3.0, 15.0, 4.6], [0.0, 0.0, 4.4], fov=44, move="push", amount=0.08)],
     sfx=[["crowd_murmur", 0.0, 0.15, 1.5], ["sad", "w3+1.6", 0.25]])

CAST = {"runner": "theo", "walker": "nora", "carrier": "pizza_guy", "mayor": "mayor", "girl": "rich_girl",
        "jax": "jax", "baby": "baby", "me": "hero_pack", "meb": "hero_books", "met": "hero_torn",
        "mes": "hero_soldiers", "mom": "mom", "dad": "dad", "cop": "officer", "oldman": "teacher",
        "k1": "mia", "k2": "dex", "k3": "zoe", "k4": "lily",
        "c1": "nora", "c2": "red", "c3": "ivy", "c4": "gary", "c5": "fogg", "c6": "grandma"}
CAST.update({g: "bodyguard" for g in GUARDS})

plan = {"fps": 30, "captions": "reference2", "grade": "vivid", "ambience": True, "tail": 1.7,
        "highlight": ["dollar", "millionaires", "broke", "jumping", "skateboard", "schoolbooks", "marbles",
                      "thousand", "millionaire", "mayor", "town", "hundred", "since", "great"],
        "cast": CAST, "beats": B}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
print("plan.json: %d beats, %.1f s" % (len(B), T["duration"] + 1.7))
