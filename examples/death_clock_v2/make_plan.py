"""Writes bounce/clips/death_clock_v2/plan.json: The Death Clock (complete story, ~87 s).

Run after the voice (audio_tools/dialogue_voice.py): every time below comes from the real dialogue timings.
Story: everyone sees how long they have left; Jax's clock counts UP. His mother's clock is falling, his best
friend loses a day when she hugs him, the class calls him a thief. An old man explains: someone who loves you is
feeding your clock. Twist: his mother has been giving him her time since he was born with ten minutes. He gives it
back and they split it; his friend's day returns; his clock counts down like everyone else's.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.join(HERE, "..", "..", "bounce", "clips", "death_clock_v2")
tm = json.load(open(os.path.join(CLIP, "timings.json")))
L, T = tm["lines"], tm["times"]
Y, D, H = 365 * 86400, 86400, 3600


def wt(line, word=0):
    """absolute time of a word (line index, word index in that line)."""
    return T[L[line]["w0"] + word][0]


def lend(line):
    return L[line]["t1"]


def face_to(a, b):
    return round(math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1])), 1)


def cheat(a, b, k=0.45):
    """stage a conversation 'cheated' to the lens: turn only part of the way toward the partner (yaw 0 = camera)."""
    y = face_to(a, b)
    return round(y * k, 1)


GROUPS = [[0], [1], [2, 3, 4], [5, 6, 7], [8, 9, 10], [11, 12], [13, 14, 15], [16, 17, 18], [19, 20, 21], [22, 23],
          [24], [25]]


def bw(bi, line, word=0, off=0.0):
    """beat-local word ref "wN[+x]" for (line, word) inside beat bi."""
    n = sum(len(L[k]["text"].split()) for k in GROUPS[bi] if k < line)
    return "w%d%s" % (n + word, ("%+.2f" % off) if off else "")


def rel(bi, t):
    """beat-relative seconds for an absolute time (the beat starts at its first line)."""
    return round(t - (0.0 if bi == 0 else wt(GROUPS[bi][0])), 3)


# ---------------------------------------------------------------- key moments
t_glitch = wt(1, 4)                       # "counting"
t_hug0, t_hug1 = wt(6, 5) + 0.15, wt(7, 3)
t_tr0 = lend(21) + 0.15                   # the transfer: after "Like always."
t_tr1 = t_tr0 + 2.3
END = tm["duration"] + 1.8                # closing image after the last line
V_EQ = 38 * Y + 112 * D + 9 * H + 41 * 60 + 17

# ---------------------------------------------------------------- timers (seconds of life left)
V_JAX = 41 * Y + 203 * D + 7 * H + 12 * 60 + 30
jax_hug0 = V_JAX + (t_hug0 - t_glitch)
jax_night = jax_hug0 + D + (wt(16) - t_hug1)
jax_peak = jax_night + 40 * (t_tr0 - wt(16))
people = {
    "jax": {"keys": [[t_glitch, V_JAX], [t_glitch + 0.45, V_JAX + 0.45], [t_hug0, jax_hug0], [t_hug1, jax_hug0 + D],
                     [wt(16), jax_night], [t_tr0, jax_peak], [t_tr1, V_EQ]],
            "rate0": -1, "rate": -1,
            "colors": [[0, "#67e8f9"], [t_glitch + 0.45, "#a5f3fc"], [wt(8), "#ff2a2a"], [t_tr0 + 1.2, "#67e8f9"]],
            "pulse": [[wt(8), 0.35], [wt(16), 0.6], [t_tr1, 0.0]],
            "glitch": [[t_glitch, t_glitch + 0.45]]},
    "mom": {"keys": [[wt(2), 2 * Y + 41 * D + 13 * H + 3 * 60 + 33], [lend(4) + 1, 2 * Y + 41 * D + 13 * H + 3 * 60 + 33 -
                                                                       (lend(4) + 1 - wt(2))],
                     [wt(16), 9.99], [t_tr0, 4.99], [t_tr1, V_EQ]],
            "rate0": -1, "rate": -1,
            "colors": [[0, "#fbbf24"], [wt(16) - 1, "#ff2a2a"], [t_tr0 + 1.2, "#67e8f9"]],
            "pulse": [[0, 0.2], [wt(16) - 1, 0.9], [t_tr1, 0.0]]},
    "nora": {"keys": [[0, 63 * Y + 112 * D + 5 * H + 47 * 60 + 2], [t_hug0, 63 * Y + 112 * D + 5 * H + 47 * 60 + 2 - t_hug0],
                      [t_hug1, 63 * Y + 111 * D + 5 * H + 47 * 60 + 2 - t_hug1],
                      [wt(22) - 0.5, 63 * Y + 111 * D + 5 * H + 47 * 60 + 2 - wt(22) + 0.5],
                      [wt(22), 63 * Y + 112 * D + 5 * H + 47 * 60 + 2 - wt(22)]],
             "colors": [[0, "#67e8f9"], [t_hug0, "#fbbf24"], [wt(22) - 0.5, "#67e8f9"]]},
    "old_man": {"keys": [[0, 79 * Y + 166 * D + 4 * H + 21 * 60 + 9]], "colors": [[0, "#bae6fd"]]},
    "kai": {"keys": [[0, 58 * Y + 9 * D + 17 * H + 2 * 60 + 44]], "colors": [[0, "#67e8f9"]]},
    "zoe": {"keys": [[0, 66 * Y + 301 * D + 2 * H + 59 * 60 + 13]], "colors": [[0, "#67e8f9"]]},
    "lily": {"keys": [[0, 71 * Y + 44 * D + 20 * H + 8 * 60 + 51]], "colors": [[0, "#67e8f9"]]},
    "grandma": {"keys": [[0, 4 * D + 7 * H + 13 * 60 + 9]], "colors": [[0, "#fbbf24"]], "pulse": [[0, 0.25]]},
}

beats = []
CHAIR2, CHAIR3 = [-4.0, -10.0], [0.0, -10.0]

# B0  HOOK: a cold morning street, a glowing clock over every head; a runner streaks past, a bus roars by
beats.append({
    "set": "school_front", "look": "gloom", "life": [2, 2], "bus": "w5",
    "place": {"kai": [-12.0, 2.0, -90], "nora": [-15.5, 3.4, -90], "grandma": [-7.5, -3.4, 20],
              "jax": [1.6, -3.6, 0]},
    "do": [{"who": "kai", "do": "run", "to": [11.0, 2.2], "at": 0},
           {"who": "nora", "do": "walk", "to": [-3.5, 2.9], "at": 0.1},
           {"who": "jax", "do": "walk", "to": [1.1, 0.8], "at": 0.9},
           {"who": "grandma", "do": "face", "face": "worried", "at": "w5"},
           {"who": "grandma", "do": "look", "turn": -10, "nod": 14, "at": "w6"}],
    "shots": [{"at": 0, "on": "kai", "size": 0.45, "height": "ground", "az": 35, "follow": True, "amount": 0.3},
              {"at": "w4", "on": "grandma", "size": "close", "height": "chest", "az": 15, "top_y": 0.5,
               "amount": 0.3},
              {"at": "w9", "on": "jax", "size": "medium", "height": "chest", "az": 10, "follow": True}],
})

# B1  his clock glitches ... and starts counting UP
beats.append({
    "set": "school_front", "look": "gloom", "life": [0, 3],
    "place": {"jax": [1.1, 0.8, 0]},
    "do": [{"who": "jax", "do": "look", "turn": 0, "nod": -18, "at": "w2"},
           {"who": "jax", "do": "face", "face": "shock", "at": "w4+0.35"},
           {"who": "jax", "do": "pose", "pose": "hands_on_head", "face": "shock", "at": "w5"}],
    "sfx": [["ui_glitch", rel(1, t_glitch), 0.8]],
    "shots": [{"at": 0, "on": "jax", "size": "medium", "height": "chest", "az": 25, "amount": 0.2},
              {"at": "w2", "on": "jax", "size": 0.72, "height": "shoulder", "az": 8, "top_y": 0.52, "amount": 0.3},
              {"at": "w5", "on": "jax", "size": "close", "height": "chest", "az": -15, "top_y": 0.5, "punch": "w5"}],
})

# B2  breakfast: mom's clock dropped nine years overnight; she brushes it off and turns away (worried)
MOM2 = [-12.4, -5.8]
beats.append({
    "set": "dining_room", "look": "room", "life": [0, 0],
    "place": {"jax": [CHAIR2[0], CHAIR2[1] + 0.2, 0], "mom": [MOM2[0], MOM2[1], -55]},
    "seated": {"jax": "chair2"},
    "do": [{"who": "jax", "do": "eat", "item": "cookie", "at": bw(2, 2, 1), "until": bw(2, 3, 0, -0.1)},
           {"who": "mom", "do": "turn", "yaw": 95, "at": bw(2, 4, 3, 0.25)},
           {"who": "mom", "do": "face", "face": "worried", "at": bw(2, 4, 3, 0.45)}],
})

# B3  school hallway: Nora runs up, hugs him ... and her clock loses a whole day
JH3, NO3 = [0.5, -0.9], [-2.1, -0.7]
beats.append({
    "set": "school_hall", "life": [3, 1],
    "place": {"jax": [JH3[0], JH3[1], cheat(JH3, NO3)], "nora": [-11.0, 0.0, -90],
              "zoe": [8.0, 1.4, cheat([8.0, 1.4], JH3)], "lily": [11.0, -1.2, cheat([11.0, -1.2], JH3)]},
    "contacts": [["nora", "jax", 0.4, rel(3, t_hug1) + 0.5]],
    "do": [{"who": "nora", "do": "run", "to": NO3, "at": 0},
           {"who": "nora", "do": "turn", "yaw": cheat(NO3, JH3), "at": 1.4},
           {"who": "nora", "do": "turn", "yaw": face_to(NO3, JH3), "at": rel(3, t_hug0) - 0.25},
           {"who": "jax", "do": "turn", "yaw": face_to(JH3, NO3) * 0.75, "at": rel(3, t_hug0) - 0.2},
           {"who": "nora", "do": "pose", "pose": "hold_forward", "face": "happy", "at": rel(3, t_hug0), "hold": 1.2},
           {"who": "jax", "do": "pose", "pose": "hold_forward", "at": rel(3, t_hug0) + 0.05, "hold": 1.2},
           {"who": "jax", "do": "turn", "yaw": cheat(JH3, NO3), "at": bw(3, 7, 0, 0.3)},
           {"who": "nora", "do": "backwards", "dist": 1.3, "dur": 0.6, "at": bw(3, 7, 0, 0.1)},
           {"who": "nora", "do": "face", "face": "shock", "at": bw(3, 7, 0, 0.05)},
           {"who": "nora", "do": "look", "turn": 0, "nod": -20, "at": bw(3, 7, 2)},
           {"who": "zoe", "do": "face", "face": "sus", "at": bw(3, 7, 4)}],
    "drains": [{"from": "nora", "to": "jax", "at": rel(3, t_hug0), "until": rel(3, t_hug1), "n": 7, "r": 0.15,
                "color": "#fde68a"}],
    "shots": [{"at": 0, "on": "jax", "size": 0.48, "height": "chest", "az": -45, "amount": 0.2},
              {"at": bw(3, 5, 1), "kind": "ots", "on": "nora", "over": "jax", "side": "right"},
              {"at": bw(3, 6, 0), "on": "jax", "size": "close", "height": "chest", "az": -45, "top_y": 0.5},
              {"at": rel(3, t_hug0) - 0.2, "on": "jax", "size": 0.62, "height": "chest", "az": 25,
               "top_y": 0.6, "amount": 0.2},
              {"at": bw(3, 7, 0, 0.1), "on": "nora", "size": "close", "height": "chest", "az": -10, "top_y": 0.5,
               "punch": bw(3, 7, 4)},
              {"at": bw(3, 7, 6), "on": "jax", "size": "close", "height": "chest", "az": -45, "top_y": 0.5}],
})

# B4  "He's stealing time!": the class backs away; Nora can't stay
NO4, KA4 = [-3.0, -0.5], [3.8, 2.4]
beats.append({
    "set": "school_hall", "life": [2, 0],
    "place": {"jax": [JH3[0], JH3[1], cheat(JH3, KA4)], "nora": [NO4[0], NO4[1], cheat(NO4, JH3)],
              "kai": [KA4[0], KA4[1], cheat(KA4, JH3, 0.4)], "zoe": [7.4, 0.2, cheat([7.4, 0.2], JH3)],
              "lily": [10.6, 2.6, cheat([10.6, 2.6], JH3)]},
    "do": [{"who": "zoe", "do": "backwards", "dist": 2.2, "dur": 1.2, "at": bw(4, 8, 3, 0.05)},
           {"who": "lily", "do": "backwards", "dist": 2.4, "dur": 1.3, "at": bw(4, 8, 3, 0.15)},
           {"who": "zoe", "do": "face", "face": "terror", "at": bw(4, 8, 3)},
           {"who": "lily", "do": "face", "face": "shock", "at": bw(4, 8, 3, 0.1)},
           {"who": "nora", "do": "turn", "yaw": 95, "at": bw(4, 10, 3, 0.35)},
           {"who": "nora", "do": "walk", "to": [-12.0, 1.4], "at": bw(4, 10, 3, 0.55)}],
    "sfx": [["boom", "w1", 0.3]],
    "shots": [{"at": 0, "on": "kai", "size": "medium", "height": "chest", "az": -35, "punch": "w1"},
              {"at": bw(4, 8, 3), "on": ["jax", "nora", "kai"], "size": "wide", "height": "chest",
               "az": 0, "world_az": True},
              {"at": bw(4, 9, 0), "on": "jax", "size": "close", "height": "chest", "az": 12, "top_y": 0.5},
              {"at": bw(4, 10, 0), "kind": "ots", "on": "nora", "over": "jax", "side": "left"},
              {"at": bw(4, 10, 3, 0.4), "on": "jax", "size": "medium", "height": "chest", "az": 25, "amount": 0.2}],
})

# B5  the alley: alone, head down; an old man steps out of the dark
JA, OM = [1.85, -1.2], [-1.85, -1.2]
beats.append({
    "set": "alley", "not_shown": {"run": "figurative: 'clocks don't run backwards'"},
    "place": {"jax": [JA[0], JA[1], 25], "old_man": [-1.4, -7.5, 0]},
    "do": [{"who": "jax", "do": "face", "face": "sad", "at": 0},
           {"who": "jax", "do": "look", "turn": 0, "nod": 22, "at": 0.1},
           {"who": "old_man", "do": "walk", "to": OM, "at": 0},
           {"who": "old_man", "do": "turn", "yaw": cheat(OM, JA), "at": 1.9}],
    "shots": [{"at": 0, "on": "jax", "size": 0.42, "height": "chest", "az": 0, "amount": 0.2},
              {"at": 1.0, "on": "old_man", "size": "medium", "height": "chest", "az": 15, "top_y": 0.45,
               "follow": True},
              {"at": bw(5, 12, 0), "on": "jax", "size": "close", "height": "chest", "az": -15, "top_y": 0.5}],
})

# B6  "Someone who loves you is feeding yours." His own clock counted up for sixty years. "Go home. Now."
beats.append({
    "set": "alley", "not_shown": {"home": "he is told to go home: he runs out, the next scene is at home"},
    "place": {"jax": [JA[0], JA[1], cheat(JA, OM)], "old_man": [OM[0], OM[1], cheat(OM, JA)]},
    "do": [{"who": "jax", "do": "face", "face": "shock", "at": bw(6, 13, 6, 0.2)},
           {"who": "jax", "do": "face", "face": "terror", "at": bw(6, 14, 15, 0.1)},
           {"who": "jax", "do": "run", "to": [1.6, 7.6], "at": bw(6, 15, 3, 0.15)}],
})

# B7  home, night (living room): "Mom!" She sinks onto the sofa; her clock: nine seconds. The secret.
SO1, SO2 = [-1.6, -9.2], [1.6, -9.2]
beats.append({
    "set": "living_room", "look": "room_night", "life": [0, 0],
    "not_shown": {"gave": "she gave him her TIME: shown by the clocks, not an object"},
    "place": {"mom": [SO1[0], SO1[1] + 2.2, 0], "jax": [13.5, 1.5, face_to([13.5, 1.5], [SO2[0], -6.6])]},
    "contacts": [["mom", "jax", 0.5, "end"]],
    "do": [{"who": "mom", "do": "sit", "on": "sofa1", "at": 0.15, "face": "sad"},
           {"who": "jax", "do": "run", "to": [0.3, -6.6], "at": 0},
           {"who": "jax", "do": "face", "face": "shock", "at": 0},
           {"who": "jax", "do": "sit", "on": "sofa2", "at": bw(7, 17, 4), "face": "teary"}],
    "sfx": [["door_open", 0.0, 0.7]],
    "shots": [{"at": 0, "on": "jax", "size": 0.45, "height": "chest", "az": 105, "world_az": True, "follow": True},
              {"at": 0.75, "on": "mom", "size": "medium", "height": "chest", "az": 0, "top_y": 0.52, "amount": 0.25},
              {"at": 2.6, "on": ["mom", "jax"], "size": "medium", "height": "chest", "az": 0, "world_az": True,
               "top_y": 0.55},
              {"at": bw(7, 17, 3), "on": "mom", "size": "close", "height": "chest", "az": 5, "top_y": 0.5},
              {"at": bw(7, 17, 9), "on": "jax", "size": "close", "height": "chest", "az": -5, "top_y": 0.5},
              {"at": bw(7, 18, 0), "on": ["mom", "jax"], "size": "medium", "height": "chest", "az": 0,
               "world_az": True, "top_y": 0.55},
              {"at": bw(7, 18, 4), "on": "mom", "size": "close", "height": "chest", "az": -10, "top_y": 0.5,
               "amount": 0.3},
              {"at": bw(7, 18, 6, 0.1), "on": "jax", "size": "close", "height": "chest", "az": 5, "top_y": 0.5}],
})

# B8  "Then we split it. Half each." The light flows back: both clocks settle on the same number.
beats.append({
    "set": "living_room", "look": "room_night", "life": [0, 0],
    "place": {"mom": [-3.0, -9.0, 0], "jax": [0.0, -9.0, 0]},
    "seated": {"mom": "sofa1", "jax": "sofa2"},
    "contacts": [["mom", "jax", -1, "end"]],
    "do": [{"who": "jax", "do": "face", "face": "teary", "at": 0},
           {"who": "mom", "do": "face", "face": "teary", "at": rel(8, t_tr1) - 0.4},
           {"who": "mom", "do": "face", "face": "happy", "at": rel(8, t_tr1) + 0.35},
           {"who": "jax", "do": "face", "face": "happy", "at": rel(8, t_tr1) + 0.5},
           {"who": "mom", "do": "nod", "at": rel(8, t_tr1) + 0.6}],
    "drains": [{"from": "jax", "to": "mom", "at": rel(8, t_tr0), "until": rel(8, t_tr1), "n": 9, "r": 0.17,
                "color": "#fde68a", "speed": 0.8}],
    "flashes": [[rel(8, t_tr1), 0.45, "#fff7d6"]],
    "sfx": [["boom", rel(8, t_tr0), 0.4], ["ui_maximize", rel(8, t_tr1), 0.6]],
    "shots": [{"at": 0, "on": "jax", "size": "close", "height": "chest", "az": -5, "top_y": 0.5},
              {"at": bw(8, 19, 3), "on": ["mom", "jax"], "size": "medium", "height": "chest", "az": 0, "world_az": True,
               "top_y": 0.55},
              {"at": bw(8, 20, 0), "on": "mom", "size": "close", "height": "chest", "az": 5, "top_y": 0.5},
              {"at": bw(8, 20, 2), "on": "jax", "size": "close", "height": "chest", "az": -5, "top_y": 0.5},
              {"at": bw(8, 21, 0), "on": ["mom", "jax"], "size": "medium", "height": "chest", "az": 0,
               "world_az": True, "top_y": 0.55},
              {"at": rel(8, t_tr0) - 0.05, "on": ["mom", "jax"], "size": 0.5, "height": "chest", "az": 0,
               "world_az": True, "top_y": 0.64, "amount": 0.35},
              {"at": rel(8, t_tr1) + 0.1, "on": "mom", "size": "close", "height": "chest", "az": 10, "top_y": 0.48}],
})

# B9  the next morning: Nora at the door. Her missing day came back. A hug, and nothing drains.
JD, ND = [0.4, -3.0], [3.6, -2.7]
beats.append({
    "set": "driveway", "look": "day", "life": [0, 0],
    "place": {"jax": [JD[0], JD[1], cheat(JD, ND)], "nora": [4.6, -9.5, face_to([4.6, -9.5], ND)]},
    "contacts": [["nora", "jax", bw(9, 23, 6, 0.0), "end"]],
    "do": [{"who": "nora", "do": "walk", "to": ND, "at": 0},
           {"who": "nora", "do": "turn", "yaw": cheat(ND, JD), "at": 0.75},
           {"who": "nora", "do": "walk", "to": [2.0, -2.85], "at": bw(9, 23, 6, 0.0)},
           {"who": "jax", "do": "turn", "yaw": face_to(JD, ND) * 0.8, "at": bw(9, 23, 6, 0.1)},
           {"who": "nora", "do": "pose", "pose": "hold_forward", "face": "happy", "at": bw(9, 23, 6, 0.55), "hold": 1.5},
           {"who": "jax", "do": "pose", "pose": "hold_forward", "face": "happy", "at": bw(9, 23, 6, 0.6),
            "hold": 1.5}],
    "shots": [{"at": 0, "on": "nora", "size": "medium", "height": "chest", "az": 0, "follow": True},
              {"at": bw(9, 22, 5), "kind": "ots", "on": "nora", "over": "jax", "side": "left"},
              {"at": bw(9, 23, 0), "on": "jax", "size": "close", "height": "chest", "az": 20, "world_az": True,
               "top_y": 0.5},
              {"at": bw(9, 23, 6, 0.3), "on": "jax", "size": "medium", "height": "chest", "az": 30, "top_y": 0.5}],
})

# B10  breakfast again, golden light: two clocks, the same number, both counting down
beats.append({
    "set": "dining_room", "look": "room_warm", "life": [0, 0],
    "place": {"mom": [CHAIR2[0], CHAIR2[1] + 0.2, 0], "jax": [CHAIR3[0], CHAIR3[1] + 0.2, 0]},
    "seated": {"mom": "chair2", "jax": "chair3"},
    "contacts": [["mom", "jax", -1, "end"]],
    "do": [{"who": "mom", "do": "face", "face": "joy", "at": "w2"},
           {"who": "jax", "do": "look", "turn": 30, "at": "w1"},
           {"who": "jax", "do": "face", "face": "happy", "at": "w1"},
           {"who": "mom", "do": "look", "turn": -28, "at": "w2+0.1"}],
    "shots": [{"at": 0, "on": ["mom", "jax"], "size": "medium", "height": "chest", "az": 0, "world_az": True,
               "top_y": 0.55, "amount": 0.2},
              {"at": "w3", "on": "jax", "size": 0.72, "height": "shoulder", "az": 6, "top_y": 0.52, "amount": 0.25},
              {"at": "w6+0.2", "on": "mom", "size": "close", "height": "chest", "az": 10, "top_y": 0.5}],
})

# B11  walking to school with Nora; the old man on the corner nods. Closing image.
beats.append({
    "set": "school_front", "look": "day", "life": [0, 3],
    "place": {"jax": [-1.9, -3.6, 0], "nora": [1.9, -3.8, 0], "old_man": [-7.6, 1.6, face_to([-7.6, 1.6], [-1.2, 1.5])]},
    "do": [{"who": "jax", "do": "walk", "to": [-1.8, 1.5], "at": 0},
           {"who": "nora", "do": "walk", "to": [1.9, 1.3], "at": 0.05},
           {"who": "old_man", "do": "wave", "at": "w3"},
           {"who": "old_man", "do": "face", "face": "happy", "at": "w3"},
           {"who": "jax", "do": "look", "turn": 45, "at": "w4"},
           {"who": "jax", "do": "nod", "at": "w5"},
           {"who": "jax", "do": "face", "face": "happy", "at": "w4"},
           {"who": "jax", "do": "look", "turn": 0, "nod": -14, "at": "w9"}],
    "shots": [{"at": 0, "on": ["jax", "nora"], "size": "medium", "height": "chest", "az": 0, "world_az": True,
               "follow": True, "amount": 0.15},
              {"at": "w3", "on": "old_man", "size": "medium", "height": "chest", "az": -20, "top_y": 0.42},
              {"at": "w6", "on": "jax", "size": "medium", "height": "chest", "az": 15, "top_y": 0.42, "amount": 0.2},
              {"at": "w12+0.1", "on": "jax", "size": 0.72, "height": "shoulder", "az": 5, "top_y": 0.5,
               "amount": 0.25}],
})

for bi, b in zip(range(len(beats)), beats):
    b["text"] = " ".join(L[k]["text"] for k in GROUPS[bi])
    b.setdefault("contacts", [])

plan = {
    "title": "The Death Clock",
    "grade": "cinematic",
    "soundtrack": "generated",      # made before the signature soundtrack: keeps its own music
    "music_db": 17,
    "ambience": True,
    "tail": 1.8,
    "structure": {"hook": 0, "conflict": 3, "revelation": 6, "twist": 7, "resolution": 8, "ending": 11},
    "cast": {"jax": "jax", "mom": "mom", "old_man": "teacher", "nora": "nora", "kai": "kai", "zoe": "zoe",
             "lily": "lily", "grandma": "grandma"},
    "timers": {"people": people, "extras": {"years": [8, 75], "colors": [[0, "#67e8f9"]], "scale": 0.82}},
    "highlight": ["up", "two", "wrong", "day", "stealing", "feeding", "loves", "zero", "minutes", "back", "split",
                  "down"],
    "sound": {
        "ticks": {"t0": 0.0, "t1": t_tr0, "period": 1.0,
                  "gain": [[0, 0.16], [wt(5), 0.2], [wt(11), 0.28], [wt(16), 0.5], [t_tr0, 0.75]]},
        "heartbeats": [[wt(17) + k * 0.86, 0.3 + 0.03 * k] for k in range(int((t_tr0 - wt(17)) / 0.86))],
        "extra": [],
    },
    "music": {"end": END, "total": END, "ending": "fade",
              "sections": [[0.0, "open"], [wt(1), "tension"], [wt(2), "warm"], [wt(5), "tension"], [wt(8), "stare"],
                           [wt(11), "alley"], [wt(13, 2), "reveal"], [wt(14), "sad"], [wt(16), "home"],
                           [wt(17), "sad"], [wt(19), "home"], [t_tr0, "resolve"]]},
    "beats": beats,
}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("plan: %d beats, ends %.2f s (transfer %.2f-%.2f)" % (len(beats), END, t_tr0, t_tr1))
