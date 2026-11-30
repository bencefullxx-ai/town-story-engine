"""Writes bounce/clips/death_clock/plan.json (The Death Clock, part 1)."""
import json
import os
import math
import sys

CLIP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bounce", "clips", "death_clock")
tm = json.load(open(CLIP + "/timings.json"))
W = tm["times"]
Y, D, H = 365 * 86400, 86400, 3600


def face_to(a, b):
    """yaw (deg) for someone at a to face b (yaw 0 faces +y, -90 faces +x)."""
    return round(math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1])), 1)


def tw(i):
    return W[i][0]


texts = [
    (0, "In this town, everyone is born with a timer showing when they will die."),
    (14, "But one morning, my timer started counting backwards."),
    (22, "Everyone stared at me like I was some kind of monster."),
    (33, "An old man pulled me aside and whispered,"),
    (41, "\"You're not gaining time. You're stealing it.\""),
    (48, "I looked around."),
    (51, "Every second I gained was being taken from someone else."),
    (61, "Then I ran home"),
    (65, "and saw my mother's timer."),
    (70, "Three seconds left."),
    (73, "And mine was still going up."),
]
start = [0.0] + [tw(i) for i, _ in texts[1:]]
END = 38.7
t_started = tw(19)                     # "started" (b1 w5)
B5, B6_END = start[5], start[7]
B8 = start[8]

# ---------------------------------------------------------------- timers
V_JAX = 41 * Y + 203 * D + 7 * H + 12 * 60 + 30
jax_up_b5 = V_JAX + 0.45 + (B5 - t_started)
people = {
    "jax": {"keys": [[t_started, V_JAX], [t_started + 0.45, V_JAX + 0.45], [B5, jax_up_b5],
                     [B6_END, jax_up_b5 + 47 * D + 5 * H]],
            "rate0": -1, "rate": 37.0,
            "colors": [[0, "#67e8f9"], [start[2] + 0.35, "#ff2a2a"]],
            "pulse": [[start[2] + 0.35, 0.35], [tw(45), 0.7], [start[10], 1.0]],
            "glitch": [[t_started, t_started + 0.45]]},
    "mom": {"keys": [[B8 - 0.4, 3.99], [start[10], 2.999], [37.0, 1.999], [END, 1.0]], "rate": -1,
            "colors": [[0, "#ff2a2a"]], "pulse": [[0, 0.6], [start[9], 0.85], [37.0, 1.2]]},
    "oldman": {"keys": [[0, 2 * Y + 41 * D + 13 * H + 3 * 60 + 51]], "colors": [[0, "#a5f3fc"]]},
}
drain_years = {"nora": (35, 9), "dad": (52, 14), "zoe": (23, 6), "kai": (61, 11), "lily": (44, 8)}
for k, (name, (yrs, lost)) in enumerate(drain_years.items()):
    v0 = yrs * Y + (37 + 61 * k) * D + (5 + 3 * k) * H + (17 * k) * 60 + 11
    people[name] = {"keys": [[0, v0], [B5 + 0.6, v0 - (B5 + 0.6)], [B6_END, v0 - (B5 + 0.6) - lost * Y - 113 * D]],
                    "colors": [[0, "#67e8f9"], [B5 + 0.6, "#fbbf24"], [start[6] + 2.0, "#fb923c"]]}
vg = 4 * D + 7 * H + 13 * 60 + 9
people["grandma"] = {"keys": [[0, vg], [B5 + 0.6, vg - (B5 + 0.6)], [B6_END, 2 * H + 11 * 60 + 40]],
                     "colors": [[0, "#fbbf24"], [B5 + 0.6, "#fb923c"], [tw(57), "#ff3b3b"]],
                     "pulse": [[tw(57), 0.5]]}

# ---------------------------------------------------------------- beats
J = [0.0, 0.8]
J2 = [0.0, 1.4]
beats = []

# B0  hook: a busy street, everyone wears a glowing timer; a runner streaks past
beats.append({
    "set": "school_front", "look": "gloom", "life": [0, 2],
    "place": {"kai": [0.0, -8.0, 0], "nora": [-7.6, 0.6, 35], "grandma": [9.8, 0.6, -30]},
    "followers": [{"leader": "kai", "n": 12, "cols": 4, "gap": 3.9, "back": 3.2, "row": 3.5, "gait": "walk"}],
    "do": [{"who": "kai", "do": "walk", "to": [0.0, 3.4], "at": 0},
           {"who": "nora", "do": "walk", "to": [-8.8, 2.4], "at": 0.2},
           {"who": "grandma", "do": "face", "face": "worried", "at": "w11"},
           {"who": "grandma", "do": "look", "turn": -12, "nod": 10, "at": "w12"}],
    "shots": [{"at": 0, "on": "kai", "size": "medium", "height": "ground", "az": 0, "top_y": 0.3, "amount": 0.3,
               "pose_at": 1.3},
              {"at": "w3", "on": "kai", "size": "wide", "height": "chest", "az": 22, "amount": 0.25},
              {"at": "w8", "on": "nora", "size": "close", "height": "chest", "az": -15, "top_y": 0.5, "follow": True},
              {"at": "w11", "on": "grandma", "size": "close", "height": "chest", "az": 15, "top_y": 0.5,
               "amount": 0.35}],
})

# B1  he walks to work; his timer glitches and starts counting UP
beats.append({
    "set": "school_front", "look": "gloom", "life": [0, 4],
    "place": {"jax": [-7.5, 0.8, -90]},
    "do": [{"who": "jax", "do": "walk", "to": [0, 0.8], "at": 0},
           {"who": "jax", "do": "turn", "yaw": 0, "at": "w3"},
           {"who": "jax", "do": "look", "turn": 0, "nod": -18, "at": "w5"},
           {"who": "jax", "do": "face", "face": "shock", "at": "w6"}],
    "shots": [{"at": 0, "on": "jax", "size": "medium", "height": "chest", "az": 45, "follow": True},
              {"at": "w4", "on": "jax", "size": 0.72, "height": "shoulder", "az": 8, "top_y": 0.52,
               "amount": 0.3},
              {"at": "w7", "on": "jax", "size": "close", "height": "chest", "az": -20, "top_y": 0.5,
               "punch": "w7"}],
})

# B2  everyone stops, stares, backs away; his timer turns red
pos2 = {"nora": [-4.2, -2.0], "dad": [4.4, -2.2], "zoe": [-7.6, -1.6], "kai": [7.8, -1.4], "lily": [0.5, -3.6]}
start2 = {k: [v[0], v[1] - 3.2] for k, v in pos2.items()}
do2 = [{"who": "jax", "do": "face", "face": "worried", "at": "w1"},
       {"who": "jax", "do": "look", "turn": 35, "at": "w2"},
       {"who": "jax", "do": "look", "turn": -35, "at": "w6"},
       {"who": "jax", "do": "face", "face": "teary", "at": "w10"}]
for k, (nm, p) in enumerate(pos2.items()):
    do2.append({"who": nm, "do": "walk", "to": p, "at": 0.05 * k})
    do2.append({"who": nm, "do": "turn", "yaw": face_to(p, J2), "at": "w1+%.2f" % (0.08 * k)})
    do2.append({"who": nm, "do": "face", "face": "shock", "at": "w1+%.2f" % (0.1 + 0.08 * k)})
    do2.append({"who": nm, "do": "backwards", "dist": 2.6, "dur": 2.4, "at": "w4+%.2f" % (0.15 * k)})
    do2.append({"who": nm, "do": "face", "face": "terror", "at": "w8+%.2f" % (0.1 * k)})
beats.append({
    "set": "school_front", "look": "gloom", "life": [0, 0],
    "place": dict({"jax": [J2[0], J2[1], 0]}, **{nm: [start2[nm][0], start2[nm][1], 0] for nm in pos2}),
    "do": do2,
    "sfx": [["boom", "w1", 0.35]],
    "shots": [{"at": 0, "on": ["jax", "nora", "dad", "kai", "zoe"], "size": "wide", "height": "chest", "az": 6,
               "world_az": True},
              {"at": "w1", "on": "nora", "size": "close", "height": "chest", "az": 0, "top_y": 0.46},
              {"at": "w3", "on": "jax", "size": "close", "height": "chest", "az": 0, "top_y": 0.52, "punch": "w3"},
              {"at": "w6", "on": ["dad", "kai"], "size": "medium", "height": "chest", "az": 25, "world_az": True},
              {"at": "w10", "on": "jax", "size": "medium", "height": "ground", "az": 25, "top_y": 0.45},
              {"at": "w10+1.6", "on": "jax", "size": "close", "height": "chest", "az": -10, "top_y": 0.55,
               "amount": 0.4}],
})

# B3  an old man grabs his arm and pulls him aside
OM = [-3.2, 0.6]
beats.append({
    "set": "school_front", "look": "gloom", "life": [3, 1],
    "place": {"jax": [0, 0.8, 0], "oldman": [-5.6, -2.0, -40]},
    "contacts": [["oldman", "jax", 0.35, "end"]],
    "do": [{"who": "oldman", "do": "walk", "to": OM, "at": 0},
           {"who": "oldman", "do": "turn", "yaw": -35, "at": "w2"},
           {"who": "oldman", "do": "point", "xy": J, "at": "w3"},
           {"who": "oldman", "do": "face", "face": "sus", "at": "w2"},
           {"who": "jax", "do": "face", "face": "shock", "at": "w3+0.15"},
           {"who": "oldman", "do": "walk", "to": [-10.5, 1.2], "at": "w4"},
           {"who": "jax", "do": "walk", "to": [-8.6, 1.0], "at": "w4+0.25"}],
    "shots": [{"at": 0, "on": "jax", "size": "medium", "height": "chest", "az": 0, "top_y": 0.4},
              {"at": "w3", "on": ["oldman", "jax"], "size": 0.7, "height": "chest", "az": 0, "world_az": True,
               "punch": "w3+0.1"},
              {"at": "w5", "on": "oldman", "size": "medium", "height": "chest", "az": 55, "world_az": True,
               "follow": True}],
})

# B4  the dark alley: the whisper
OA, JA = [-1.4, -0.2], [1.4, -0.2]
beats.append({
    "set": "alley",
    "place": {"oldman": [OA[0], OA[1], -55], "jax": [JA[0], JA[1], 55]},
    "contacts": [],
    "do": [{"who": "oldman", "do": "face", "face": "talk", "at": 0},
           {"who": "oldman", "do": "look", "turn": -10, "nod": 12, "at": 0.1},
           {"who": "jax", "do": "face", "face": "worried", "at": 0},
           {"who": "oldman", "do": "face", "face": "sus", "at": "w3+0.1"},
           {"who": "oldman", "do": "face", "face": "talk", "at": "w4"},
           {"who": "jax", "do": "face", "face": "shock", "at": "w5"},
           {"who": "oldman", "do": "face", "face": "sad", "at": "w6+0.3"},
           {"who": "jax", "do": "face", "face": "terror", "at": "w6+0.6"},
           {"who": "jax", "do": "backwards", "dist": 1.0, "dur": 0.8, "at": "w6+0.4"}],
    "sfx": [["boom", "w5", 0.5]],
    "shots": [{"at": 0, "on": "oldman", "size": "close", "height": "chest", "az": 25, "top_y": 0.46},
              {"at": "w4", "on": "jax", "size": "close", "height": "chest", "az": -25, "top_y": 0.5, "punch": "w5"},
              {"at": "w6+0.4", "on": ["oldman", "jax"], "size": "medium", "height": "chest", "az": 0,
               "world_az": True, "amount": 0.3}],
})

# B5  he looks around: everyone's timers are falling
ring = {"nora": [-4.4, -2.0], "dad": [3.9, -2.2], "zoe": [-7.3, -3.1], "kai": [6.5, -2.5], "grandma": [-2.5, -4.9]}
pl5 = dict({"jax": [J2[0], J2[1], 0]}, **{nm: [p[0], p[1], face_to(p, J2)] for nm, p in ring.items()})
pl5["grandma"][2] = 0
beats.append({
    "set": "school_front", "look": "gloom", "life": [0, 4],
    "timer_extras": {"rate": -40 * D, "colors": [[0, "#67e8f9"], ["w1", "#fbbf24"]]},
    "place": pl5,
    "do": [{"who": "jax", "do": "look", "turn": 45, "at": "w0"},
           {"who": "jax", "do": "look", "turn": -45, "at": "w2"},
           {"who": "jax", "do": "face", "face": "worried", "at": 0},
           {"who": "nora", "do": "face", "face": "worried", "at": "w2"},
           {"who": "dad", "do": "face", "face": "pain", "at": "w2+0.3"}],
    "drains": [{"from": ["nora", "dad", "zoe", "kai", "grandma", "extras"], "to": "jax", "at": "w2", "n": 6, "r": 0.16}],
    "shots": [{"at": 0, "on": "jax", "size": "medium", "height": "chest", "az": 0},
              {"at": "w2", "on": ["jax", "nora", "dad"], "size": "wide", "height": "chest", "az": 6,
               "world_az": True},
              {"at": "w2+1.1", "on": "nora", "size": "close", "height": "chest", "az": 0, "world_az": True,
               "top_y": 0.5}],
})

# B6  every second he gains is taken from someone else
beats.append({
    "set": "school_front", "look": "gloom", "life": [0, 4],
    "timer_extras": {"rate": -55 * D, "colors": [[0, "#fbbf24"], ["w6", "#fb923c"]]},
    "place": pl5,
    "do": [{"who": "jax", "do": "face", "face": "terror", "at": "w1"},
           {"who": "grandma", "do": "face", "face": "pain", "at": "w5"},
           {"who": "dad", "do": "face", "face": "pain", "at": 0},
           {"who": "nora", "do": "face", "face": "cry", "at": "w3"},
           {"who": "grandma", "do": "look", "turn": 0, "nod": 22, "at": "w8"},
           {"who": "jax", "do": "pose", "pose": "hands_on_head", "face": "terror", "at": "w9+0.4"}],
    "drains": [{"from": ["nora", "dad", "zoe", "kai", "grandma", "extras"], "to": "jax", "at": 0, "n": 7, "r": 0.16}],
    "shots": [{"at": 0, "on": "jax", "size": 0.7, "height": "chest", "az": 15, "top_y": 0.5, "amount": 0.25},
              {"at": "w3", "on": ["jax", "nora", "dad"], "size": "wide", "height": "shoulder", "az": -6,
               "world_az": True},
              {"at": "w6", "on": "grandma", "size": "close", "height": "chest", "az": 0, "world_az": True,
               "top_y": 0.5},
              {"at": "w9", "on": "dad", "size": "close", "height": "chest", "az": 0, "world_az": True, "top_y": 0.5},
              {"at": "w9+0.75", "on": "jax", "size": "medium", "height": "ground", "az": 10, "top_y": 0.4,
               "punch": "w9+0.45"}],
})

# B7  he runs home
beats.append({
    "set": "driveway", "look": "gloom", "life": [0, 0],
    "place": {"jax": [12.5, 2.6, 95]},
    "do": [{"who": "jax", "do": "run", "to": [3.8, -0.6], "at": 0}],
    "shots": [{"at": 0, "on": "jax", "size": 0.4, "height": "chest", "az": 78, "world_az": True, "follow": True,
               "amount": 0.3}],
})

# B8  ... and sees his mother, standing dead still. Her timer: three seconds.
MOM = [-1.2, -3.8]
JH = [3.6, -0.8]
beats.append({
    "set": "driveway", "look": "gloom", "life": [0, 0],
    "place": {"mom": [MOM[0], MOM[1], 0], "jax": [JH[0], JH[1], face_to(JH, MOM)]},
    "do": [{"who": "mom", "do": "freeze", "at": 0},
           {"who": "mom", "do": "face", "face": "blank", "at": 0},
           {"who": "jax", "do": "face", "face": "shock", "at": "w1"}],
    "shots": [{"at": 0, "on": "mom", "size": "medium", "height": "chest", "az": 0, "world_az": True},
              {"at": "w3", "on": "mom", "size": 0.65, "height": "chest", "az": 0, "top_y": 0.5,
               "amount": 0.3}],
})

# B9  three seconds left
beats.append({
    "set": "driveway", "look": "gloom", "life": [0, 0],
    "place": {"mom": [MOM[0], MOM[1], 0], "jax": [JH[0], JH[1], face_to(JH, MOM)]},
    "do": [{"who": "mom", "do": "freeze", "at": 0},
           {"who": "mom", "do": "face", "face": "blank", "at": 0},
           {"who": "jax", "do": "face", "face": "terror", "at": 0},
           {"who": "jax", "do": "turn", "yaw": -25, "at": "w2"}],
    "shots": [{"at": 0, "on": "mom", "size": 0.8, "height": "shoulder", "az": 0, "top_y": 0.5,
               "amount": 0.2},
              {"at": "w2+0.3", "on": "jax", "size": "close", "height": "chest", "az": 0, "top_y": 0.55}],
})

# B10  and mine was still going up  -> heartbeat, cut to black
beats.append({
    "set": "driveway", "look": "gloom", "life": [0, 0],
    "place": {"mom": [MOM[0], MOM[1], 0], "jax": [JH[0], JH[1], -25]},
    "do": [{"who": "mom", "do": "freeze", "at": 0},
           {"who": "mom", "do": "face", "face": "blank", "at": 0},
           {"who": "jax", "do": "face", "face": "terror", "at": 0},
           {"who": "jax", "do": "face", "face": "shock", "at": 37.75 - start[10]},
           {"who": "jax", "do": "freeze", "at": 37.75 - start[10]}],
    "shots": [{"at": 0, "on": "jax", "size": "close", "height": "chest", "az": -10, "top_y": 0.56},
              {"at": "w4", "on": "jax", "size": 0.8, "height": "shoulder", "az": 5, "top_y": 0.5,
               "amount": 0.2},
              {"at": 36.95 - start[10], "on": "mom", "size": 0.8, "height": "shoulder", "az": 0, "top_y": 0.5,
               "move": "hold", "punch": 37.0 - start[10]},
              {"at": 37.7 - start[10], "on": "jax", "size": "xclose", "height": "chest", "az": 0, "top_y": 0.42,
               "move": "hold", "punch": 37.75 - start[10]},
              {"at": 38.25 - start[10], "on": "mom", "size": 0.85, "height": "shoulder", "az": 0, "top_y": 0.5,
               "amount": 0.25, "punch": 38.3 - start[10]}],
})

for (wi, text), b in zip(texts, beats):
    b["text"] = text
    b.setdefault("contacts", [])

plan = json.load(open(CLIP + "/plan.json"))
plan.update({
    "title": "The Death Clock - Part 1",
    "grade": "moody",
    "soundtrack": "generated",      # made before the signature soundtrack: keeps its own music
    "music_db": 13,
    "cast": {"jax": "jax", "mom": "mom", "oldman": "teacher", "nora": "nora", "dad": "dad", "zoe": "zoe",
             "kai": "kai", "lily": "lily", "grandma": "grandma"},
    "timers": {"people": people, "extras": {"years": [8, 75], "colors": [[0, "#67e8f9"]], "scale": 0.82}},
    "highlight": ["timer", "die", "backwards", "monster", "whispered", "stealing", "second", "taken", "home",
                  "mother's", "three", "up"],
    "sound": {
        "ticks": {"t0": 0.0, "t1": END, "period": 1.0,
                  "gain": [[0, 0.18], [start[5], 0.26], [start[7], 0.38], [start[10], 0.7], [END, 1.0]]},
        "heartbeats": [[33.4, 0.35], [34.35, 0.45], [35.25, 0.55], [36.1, 0.72], [36.95, 0.95], [37.7, 1.1],
                       [38.3, 1.25]],
        "extra": [[t_started, "ui_glitch", 0.7], [END, "boom", 1.2]],
    },
    "music": {"end": END, "total": END + 2.0,
              "sections": [[0.0, "open"], [start[1], "walk"], [start[2], "stare"], [start[3], "walk"],
                           [start[4], "alley"], [start[5], "drain"], [start[7], "home"], [36.6, "held"]]},
    "end_card": {"text": "TO BE CONTINUED…", "dur": 2.0, "delay": 0.35, "fade": 0.3},
    "beats": beats,
})
json.dump(plan, open(CLIP + "/plan.json", "w"), indent=1, ensure_ascii=False)
print("beats:", ["%.2f" % s for s in start])
