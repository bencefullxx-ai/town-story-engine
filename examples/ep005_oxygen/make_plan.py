"""Episode 005 staging: writes bounce/clips/ep005_oxygen/plan.json (one beat per narration line).

    python examples/ep005_oxygen/make_plan.py

Sci-fi survival thriller with a creature twist. Camera rule (CLAUDE.md "Camera framing"): ~60 % wide / full-body
shots with the city, the tunnels or the machine around Daniel, ~30 % medium, ~10 % close-ups for the reveals.

Places (see each set's docstring)
  oxy_city: avenue along x (road |y| < 9, sidewalks 9..16), plaza x -36..36 y < -16, the oxygen tower (prop) at
      (0, -62), the rule sign at (0, -30), giant screens on pylons at (-22, -20) and (22, -20), one at (0, 43) facing -y.
  oxy_roof: roof z 0 (x -22..22, y -18..18), parapet at y 18.4, the dark city 70 studs below toward +y.
  oxy_gate: yard y > -26, fence y 14 (gate open x -8..8), bunker face y -27, doorway x -9..9 (red inside).
  oxy_tunnel: x -7..7 from the door at y +24 down to y -170 (emergency lamps on the walls every 12 studs).
  oxy_pipes: catwalk x -2.6..2.6 along y -44..44 at z 0 over the abyss; the chamber's doorway at y -44.
  oxy_core: floor radius 70, entrance y +52, the engine at (0, -26) (base radius 18), creature at (0, -52) (its eye
      high over the engine at (0, -48, 54)), console at (16, -2), MAIN POWER lever at (-16, -4).
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLIP = os.path.join(ROOT, "bounce", "clips", "ep005_oxygen")
T = json.load(open(os.path.join(CLIP, "timings.json")))
LINES = [ln["text"] for ln in T["lines"]]
RED, CYAN, ORANGE = "#ff2a1a", "#3ee8ff", "#ff9a40"

IMGS = ["ox_logo", "ox_fail", "ox_t8", "ox_t5", "ox_t1", "ox_t10s", "ox_t9s", "ox_t8s", "ox_restored", "ox_awake"]
I = {n: k for k, n in enumerate(IMGS)}


def cam(at, pos, target, fov=50, move="hold", amount=None, **kw):
    s = {"at": at, "cam": list(pos), "target": list(target), "fov": fov, "move": move}
    if amount is not None:
        s["amount"] = amount
    s.update(kw)
    return s


def front(at, pos, yaw, dist, z=5.0, tz=None, ang=0.0, fov=50, move="hold", amount=None, **kw):
    """a camera `dist` studs in front of someone at pos facing `yaw` (ang turns it round them), aimed at the face."""
    a = math.radians(yaw + ang)
    fx, fy = -math.sin(a), math.cos(a)
    return cam(at, [pos[0] + fx * dist, pos[1] + fy * dist, z], [pos[0], pos[1], z - 0.4 if tz is None else tz],
               fov, move, amount, **kw)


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


# ---------------------------------------------------------------- the city's props
def tower(fans=None, screen=None, off=False, name="machine"):
    p = prop("oxy_tower", [0.0, -62.0, 0.0], name=name, opts={"images": ["ox_logo", "ox_fail", "ox_restored", "ox_awake"],
                                                              "off": off})
    an = {}
    if fans:
        an["fans"] = fans
    if screen:
        an["screen"] = screen
    if an:
        p["anim"] = an
    return p


def screens(img=0, show=None, red=False, blink=None, glow=None, extra_front=False):
    """the giant screens: on pylons either side of the plaza and one facing back down the avenue."""
    col, en = (RED, 9000.0) if red else ("#7fe6ff", 4000.0)
    out = []
    spots = [("screen", [-22.0, -20.0, 9.0], 0), ("screen2", [22.0, -20.0, 9.0], 0)]
    if extra_front:
        spots.append(("screen3", [0.0, 43.0, 12.0], 180))
    for nm, pos, yaw in spots:
        p = prop("city_screen", pos, yaw, name=nm, opts={"images": IMGS, "pole": pos[2], "glow": col, "energy": en})
        an = {}
        sh = ([[0.0, img]] if img else []) + (show or [])
        if sh:
            an["screen"] = sh
        if glow:
            an["glow"] = glow
        if an:
            p["anim"] = an
        out.append(p)
    return out


def city(img=0, show=None, red=False, blink=None, glow=None, fans=None, tower_off=False, tower_screen=None, cars=None):
    return [tower(fans, tower_screen, tower_off)] + screens(img, show, red, blink, glow) + (cars or [])


def car(nm, color, path, crash=None):
    p = prop("city_car", path[0][1:3] + [0.0], path[0][3], name=nm, opts={"color": color, "night": True},
             path=path)
    if crash:
        p["anim"] = {"crash": crash}
    return p


GASP = {"arms.swing": (118, 118), "arms.twist": (38, 38), "head.nod": -16, "torso.pitch": 8}       # hands to throat
LOOKUP = {"head.nod": -34, "torso.pitch": -6}
LOOKDOWN = {"head.nod": 26, "torso.pitch": 10}
CHEER = "cheer"
PEOPLE = {"p1": "mom", "p2": "kai", "p3": "skye", "p4": "theo", "p5": "gary", "p6": "zoe", "p7": "nora", "p8": "dex"}
D = "daniel"

# ================================================================ HOOK: the rule (0 - 7.1 s)
beat(LINES[0], set="oxy_city", look="city_night", life=[3, 2],
     place={"p1": [-14.0, 12.5, -90], "p2": [10.0, 11.5, 90], "p3": [-4.0, -22.0, 180]},
     do=[{"who": "p1", "do": "walk", "to": [-5.0, 12.8], "at": 0.0},
         {"who": "p2", "do": "walk", "to": [2.0, 10.8], "at": 0.3},
         {"who": "p3", "do": "pose", "pose": LOOKUP, "at": "w9"}],
     props=city(),
     sfx=[["drone", 0.0, 0.35], ["whoosh_deep", 0.0, 0.5]],
     shots=[cam(0.0, [60.0, 110.0, 80.0], [0.0, -50.0, 30.0], 48, "push", 0.55),
            cam("w7", [16.0, -38.0, 38.0], [0.0, -52.3, 40.0], 42, "push", 0.25),
            cam("w12", [0.0, -7.5, 6.6], [0.0, -30.0, 6.4], 42, "push", 0.12)])
beat(LINES[1], set="oxy_city", look="city_night", life=[5, 2],
     place={"p4": [-7.0, -24.0, 160], "p5": [-12.0, -23.0, 200]},
     do=[{"who": "p4", "do": "point", "xy": [0.0, -62.0], "at": "w2"},
         {"who": "p5", "do": "pose", "pose": LOOKUP, "at": "w3"}],
     props=city(),
     shots=[cam(0.0, [-12.0, -16.0, 2.0], [0.0, -62.0, 46.0], 62, "push", 0.3),
            cam("w6", [-2.0, -6.0, 3.0], [-9.0, -26.0, 6.0], 50, "push", 0.2)])

# ================================================================ BLACKOUT (7.6 - 23.2 s)
beat(LINES[2], set="oxy_city", look="city_night", life=[2, 1],
     place={"p1": [-8.0, 10.6, -90], "p6": [8.0, 15.2, 90]},
     do=[{"who": "p1", "do": "walk", "to": [2.0, 11.0], "at": 0.0},
         {"who": "p6", "do": "walk", "to": [-1.0, 15.2], "at": 0.0},
         {"who": "p1", "do": "shock", "at": "w13+0.2"},
         {"who": "p6", "do": "pose", "pose": LOOKUP, "face": "shock", "at": "w13+0.3"}],
     props=city(fans=[["w12", 0.0]], cars=[car("car_a", "#2563eb", [[0.0, -80.0, -4.5, 0, 0.0], ["w13+1.0", 30.0, -4.5, 0, 0.0]])]),
     lights=[["w12", "off", 0.0, "all", "street"]],
     texts=[["w3", "2:13 AM", 1.6]],
     sfx=[["power_down", "w13", 1.0], ["spark", "w13+0.2", 0.6]],
     shots=[cam(0.0, [-70.0, 5.0, 6.0], [40.0, 0.0, 14.0], 50, "push", 0.25),
            cam("w9", [0.0, 40.0, 8.0], [0.0, -40.0, 32.0], 55, "push", 0.2)])
beat(LINES[3], set="oxy_city", look="city_dark", lamps=["street"],
     place={"p1": [-4.0, 12.0, 180], "p6": [4.0, 13.0, 200], "p2": [12.0, 11.0, 160]},
     do=[{"who": "p1", "do": "pose", "pose": LOOKUP, "face": "shock", "at": "w2"},
         {"who": "p6", "do": "pose", "pose": "hands_on_face", "face": "terror", "at": "w2+0.2"},
         {"who": "p2", "do": "point", "xy": [-22.0, -20.0], "at": "w3"}],
     props=city(show=[["w2", I["ox_fail"]]], glow=[["w2", RED, 9000.0]], tower_off=True,
                tower_screen=[["w2", 1]]),
     sfx=[["klaxon", "w2", 0.7], ["ui_glitch_1", "w2", 0.6]],
     shots=[cam(0.0, [-6.0, 2.0, 4.0], [-22.0, -20.0, 15.0], 50, "push", 0.25),
            cam("w4", [0.0, 38.0, 10.0], [0.0, -34.0, 22.0], 58, "push", 0.2)])
beat(LINES[4], set="oxy_city", look="city_dark", lamps=["street"],
     place={"p3": [-14.0, -14.0, 180]},
     do=[{"who": "p3", "do": "pose", "pose": LOOKUP, "face": "shock", "at": 0.0}],
     props=city(img=I["ox_fail"], red=True, tower_off=True, blink=None),
     sfx=[["klaxon", 0.0, 0.5]],
     shots=[cam(0.0, [-22.0, -4.0, 15.0], [-22.0, -20.0, 15.6], 50, "push", 0.4)])
beat(LINES[5], set="oxy_city", look="city_dark", lamps=["street"],
     place={"p7": [-20.0, -12.0, 0], "p8": [-15.0, -13.0, 20]},
     do=[{"who": "p7", "do": "pose", "pose": GASP, "face": "terror", "at": 0.0},
         {"who": "p8", "do": "shock", "at": "w1"}],
     props=city(img=I["ox_fail"], red=True, tower_off=True),
     sfx=[["heartbeat_0", 0.0, 0.6], ["gasp", "w1", 0.5]],
     shots=[front(0.0, [-20.0, -12.0], 0, 7.5, 5.2, ang=15, fov=48, move="push", amount=0.3)])
beat(LINES[6], set="oxy_city", look="city_dark", lamps=["street"],
     place={"p1": [-40.0, 3.0, -90], "p2": [-46.0, -2.0, -90], "p3": [-36.0, -5.0, -90], "p4": [-50.0, 5.0, -90],
            "p6": [-44.0, 6.5, -90], "p5": [-54.0, 0.0, -90]},
     do=[{"who": w, "do": "run", "to": [x, y], "at": dt} for w, x, y, dt in
         (("p1", 20.0, 3.0, 0.0), ("p2", 14.0, -2.0, 0.1), ("p3", 24.0, -5.0, 0.0), ("p4", 10.0, 5.0, 0.2),
          ("p6", 16.0, 6.5, 0.15), ("p5", 6.0, 0.0, 0.3))]
        + [{"who": "p3", "do": "pose", "pose": GASP, "face": "terror", "at": "w5"},
           {"who": "p1", "do": "face", "face": "scream", "at": "w4"}],
     props=city(img=I["ox_fail"], red=True, tower_off=True),
     sfx=[["crowd_murmur", 0.0, 0.8], ["gasp_crowd", "w5", 0.7], ["step_concrete_1", 0.2, 0.4]],
     shots=[on(0.0, "p1", size=0.34, height="chest", az=-55, follow=True),
            cam("w5", [6.0, 14.0, 2.2], [-20.0, 0.0, 4.5], 55, "pull", 0.2)])
beat(LINES[7], set="oxy_city", look="city_dark", lamps=["street"],
     props=city(img=I["ox_fail"], red=True, tower_off=True, cars=[
         car("cars", "#e11d48", [[0.0, -46.0, -4.5, 0, 0.0], ["w1", 2.0, -2.5, 0, 0.0], ["w1+0.4", 5.0, -1.0, 25, 0.0],
                                 ["w1+1.2", 7.5, 1.0, 40, 0.0]], crash=[["w1", 50.0, 6.0]]),
         car("car_b", "#f59e0b", [[0.0, 52.0, 4.5, 180, 0.0], ["w1", 12.0, 2.0, 200, 0.0], ["w1+0.4", 10.5, 4.0, 230, 0.0],
                                  ["w1+1.2", 10.0, 6.0, 250, 0.0]], crash=[["w1", -60.0, -5.0]]),
         prop("smoke", [8.0, 1.0, 1.0], name="smoke", show="w1+0.2"),
         prop("fire", [9.0, 2.0, 1.2], name="fire", scale=0.8, show="w1+0.3")]),
     fx=[["w1", "sparkle", {"pos": [7.0, 0.0, 2.5], "n": 16, "area": 3.0, "color": "#ffd23f", "size": 1.2}],
         ["w1", "dust", {"pos": [7.0, 0.0, 0.5], "n": 12, "size": 2.0, "spread": 7.0, "dur": 0.8}]],
     sfx=[["tyre_screech", 0.0, 0.6], ["car_crash", "w1", 1.0]],
     flashes=[["w1", 0.35, "#fff1d6"]],
     shots=[cam(0.0, [2.0, 22.0, 6.0], [8.0, 0.0, 2.0], 52, "push", 0.25, shake=["w1", "w1+0.5", 2.4])])
beat(LINES[8], set="oxy_city", look="city_dark", lamps=["street"],
     props=city(img=I["ox_fail"], red=True, tower_off=True),
     lights=[["w0+0.3", "off", 0.09, "left", "windows"]],
     sfx=[["lamp_off", "w0+0.4", 0.5], ["lamp_off", "w3", 0.5], ["power_down", "w5", 0.45]],
     shots=[cam(0.0, [-150.0, 170.0, 120.0], [40.0, -60.0, 10.0], 52, "push", 0.25)])

# ================================================================ DANIEL (23.7 - 38.7 s)
beat(LINES[9], set="oxy_roof", look="city_dark", lamps=["street"],
     place={D: [4.0, 9.0, 0]},
     do=[{"who": D, "do": "pose", "pose": LOOKUP, "face": "sus", "at": 0.0},
         {"who": D, "do": "pose", "pose": "rest", "at": "w7"},
         {"who": D, "do": "hold", "item": "phone", "at": "w8", "arm": "down"},
         {"who": D, "do": "face", "face": "shock", "at": "w9"}],
     sfx=[["wind", 0.0, 0.4], ["phone_buzz", "w8", 0.8], ["message_ping", "w9", 0.7]],
     shots=[cam(0.0, [-2.0, -2.0, 7.5], [10.0, 40.0, -14.0], 56, "push", 0.2),
            front("w5", [4.0, 9.0], 0, 10.0, 5.0, ang=25, fov=50, move="push", amount=0.25),
            front("w9", [4.0, 9.0], 0, 6.0, 5.0, ang=-12, fov=48, move="push", amount=0.25)])
beat(LINES[10], set="oxy_roof", look="city_dark", lamps=["street"],
     place={D: [4.0, 9.0, 0]},
     props=[prop("phone_big", [30.0, 0.0, 0.0], name="phone", opts={"image": "ox_phone"})],
     sfx=[["message_ping", 0.0, 0.4]],
     shots=[cam(0.0, [30.0, 6.2, 2.9], [30.0, 0.0, 2.9], 42, "push", 0.2)])
beat(LINES[11], set="oxy_roof", look="city_dark", lamps=["street"],
     place={D: [4.0, 9.0, 0]},
     do=[{"who": D, "do": "hold", "item": "phone", "at": 0.0, "until": "w1", "arm": "down"},
         {"who": D, "do": "face", "face": "shock", "at": 0.0},
         {"who": D, "do": "turn", "yaw": 30, "at": "w1"}],
     sfx=[["horror_hit", 0.0, 0.5]],
     shots=[front(0.0, [4.0, 9.0], 0, 4.6, 5.0, ang=-10, fov=44, move="push", amount=0.35)])
beat(LINES[12], set="oxy_gate", look="city_dark", lamps="off",
     place={D: [-6.0, 48.0, 180]},
     do=[{"who": D, "do": "run", "to": [0.0, -12.0], "at": 0.0},
         {"who": D, "do": "hold", "item": "flashlight", "at": 0.0}],
     sfx=[["step_concrete_2", 0.0, 0.5], ["siren_far", 0.0, 0.35]],
     shots=[on(0.0, D, size=0.34, height="chest", az=30, follow=True),
            on("w5", D, size="medium", height="chest", az=20, follow=True)])
beat(LINES[13], set="oxy_gate", look="city_dark", lamps="off",
     place={D: [0.0, -10.0, 180]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "walk", "to": [0.0, -18.0], "at": 0.0},
         {"who": D, "do": "turn", "yaw": 150, "at": "w6"},
         {"who": D, "do": "face", "face": "sus", "at": "w7"}],
     sfx=[["stretch_creak", "w7", 0.5], ["drone", 0.0, 0.4]],
     shots=[cam(0.0, [4.0, 30.0, 6.0], [0.0, -26.0, 10.0], 52, "push", 0.25),
            front("w7", [0.0, -18.0], 150, 6.0, 5.0, ang=20, fov=48, move="push", amount=0.2)])
beat(LINES[14], set="oxy_tunnel", look="tunnel", lamps="off",
     place={D: [0.0, 22.0, 180]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "walk", "to": [0.0, 8.0], "at": 0.0, "stop": False}],
     sfx=[["wind", 0.0, 0.3], ["step_concrete_3", 0.3, 0.4]],
     shots=[cam(0.0, [2.5, -6.0, 3.0], [0.0, 22.0, 5.0], 52, "push", 0.2, handheld=True)])
beat(LINES[15], set="oxy_tunnel", look="tunnel", lamps="off",
     place={D: [0.0, 6.0, 180]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "walk", "to": [0.0, 0.0], "at": 0.0}],
     props=[prop("city_screen", [-4.6, -2.0, 4.2], -90, name="screen", opts={"images": ["ox_t8"], "w": 5.2, "h": 2.9,
                                                                           "glow": RED, "energy": 600.0})],
     sfx=[["klaxon", 0.0, 0.35], ["countdown_beep", 0.1, 0.6]],
     shots=[cam(0.0, [3.0, -7.0, 5.4], [-4.6, -2.0, 5.6], 48, "push", 0.25)])
beat(LINES[16], set="oxy_tunnel", look="tunnel", lamps="off",
     place={D: [0.0, -2.0, 180]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "walk", "to": [0.0, -16.0], "at": 0.0},
         {"who": D, "do": "turn", "yaw": -90, "at": "w9"},
         {"who": D, "do": "face", "face": "terror", "at": "w9"}],
     props=[prop("grate_shadow", [6.4, -20.0, 0.0], 90, name="grate", anim={"slide": [["w7", "w9+0.6"]], "bang": ["w10"]})],
     not_shown={"walls": "the tunnel's own walls (oxy_tunnel) with a grate where something slides past"},
     sfx=[["wall_scrape", "w7", 0.9], ["pipe_groan", 0.0, 0.4]],
     shots=[cam(0.0, [2.0, -26.0, 5.0], [0.0, -6.0, 4.6], 50, "pull", 0.2, handheld=True),
            cam("w8", [-5.0, -26.0, 4.2], [6.4, -20.0, 3.6], 50, "push", 0.25)])
beat(LINES[17], set="oxy_tunnel", look="tunnel", lamps="off",
     place={D: [0.0, -16.0, -90]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "face", "face": "terror", "at": 0.0}],
     props=[prop("grate_shadow", [6.4, -20.0, 0.0], 90, name="grate")],
     sfx=[["breathing", 0.0, 0.3]],
     shots=[cam(0.0, [4.5, -11.5, 5.0], [0.0, -16.0, 4.8], 48, "push", 0.25, handheld=True),
            cam("w2", [-5.5, -10.0, 6.0], [3.0, -20.0, 4.0], 52, "push", 0.2)])
beat(LINES[18], set="oxy_tunnel", look="tunnel", lamps="off",
     place={D: [0.0, -18.0, 180]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "shock", "at": "w4+0.2"}],
     lights=[["w3", "on", 0.06, "left"]],
     sfx=[["relay_on", "w4", 1.0], ["horror_hit", "w4", 0.5]],
     shots=[cam(0.0, [0.0, 10.0, 6.0], [0.0, -80.0, 5.0], 55, "push", 0.2),
            front("w4+0.4", [0.0, -18.0], 180, 7.0, 5.0, ang=30, fov=50)])
beat(LINES[19], set="oxy_pipes", look="tunnel_red",
     place={D: [0.0, 36.0, 180]},
     do=[{"who": D, "do": "walk", "to": [0.0, 20.0], "at": 0.0},
         {"who": D, "do": "pose", "pose": LOOKDOWN, "at": "w9"}],
     sfx=[["pipe_groan", 0.0, 0.7], ["giant_breath", "w6", 0.25]],
     not_shown={"ran": "the pipes 'ran' along the walls (no one runs)", "walls": "the pipe hall's walls of pipes"},
     shots=[cam(0.0, [0.0, 37.0, 9.0], [0.0, 4.0, -5.0], 62, "push", 0.25),
            cam("w8", [3.0, 12.0, 3.0], [0.0, -44.0, 4.0], 58, "push", 0.2),
            front("w13", [0.0, 20.0], 180, 8.0, 4.0, ang=30, fov=55)])
beat(LINES[20], set="oxy_core", look="chamber", lamps="off",
     place={D: [2.0, 46.0, 180]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "walk", "to": [3.0, 14.0], "at": 0.0}],
     props=[prop("creature", [0.0, -52.0, 0.0], name="chamber", opts={"open": 0.0}),
            prop("restart_console", [16.0, -2.0, 0.0], -30, name="console", opts={"images": ["ox_t5", "ox_warn", "ox_restored"]}),
            prop("power_lever", [-16.0, -4.0, 0.0], 30, name="lever")],
     sfx=[["drone", 0.0, 0.5], ["giant_breath", "w3", 0.3]],
     shots=[cam(0.0, [7.0, 20.0, 5.0], [2.0, 40.0, 5.0], 52, "pull", 0.2),
            cam("w8", [-24.0, 44.0, 34.0], [0.0, -10.0, 12.0], 58, "push", 0.25)])


def core_props(console=0, console_anim=None, eye_open=0.0, creature_anim=None, name_c="machine"):
    cp = prop("restart_console", [16.0, -2.0, 0.0], -30, name="console",
              opts={"images": ["ox_t5", "ox_warn", "ox_restored", "ox_t1", "ox_t10s"]})
    an = dict(console_anim or {})
    if console:
        an.setdefault("screen", [])
        an["screen"] = [[0.0, console]] + an["screen"]
    if an:
        cp["anim"] = an
    cr = prop("creature", [0.0, -52.0, 0.0], name=name_c, opts={"open": eye_open})
    if creature_anim:
        cr["anim"] = creature_anim
    return [cr, cp, prop("power_lever", [-16.0, -4.0, 0.0], 30, name="lever")]


# ================================================================ THE CHAMBER (57.1 - 77.6 s)
beat(LINES[21], set="oxy_core", look="chamber", lamps="off",
     place={D: [3.0, 12.0, 160]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0}],
     props=core_props(console_anim={"alarm": [[0.0, 1.2]]}),
     sfx=[["countdown_beep", 0.05, 0.7], ["klaxon", 0.0, 0.3]],
     shots=[cam(0.0, [17.2, 5.0, 10.2], [13.5, -1.4, 9.6], 45, "push", 0.35)])
beat(LINES[22], set="oxy_core", look="chamber", lamps="off",
     place={D: [2.0, 10.0, 180]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "walk", "to": [0.0, -2.0], "at": 0.0}],
     props=core_props(console=0),
     sfx=[["step_concrete_1", 0.1, 0.4]],
     shots=[cam(0.0, [-14.0, 22.0, 3.0], [0.0, -24.0, 22.0], 58, "push", 0.25)])
beat(LINES[23], set="oxy_core", look="chamber", lamps="off",
     place={D: [-10.0, 2.0, 150]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "face", "face": "shock", "at": "w2"}],
     props=core_props(),
     sfx=[["metal_heavy_1", "w3", 0.5], ["stinger", "w4", 0.45]],
     shots=[cam(0.0, [-11.0, 4.0, 4.5], [-15.2, -2.6, 4.2], 45, "push", 0.35),
            front("w4", [-10.0, 2.0], 150, 5.5, 5.0, ang=-20, fov=48)])
beat(LINES[24], set="oxy_core", look="chamber", lamps="off",
     place={D: [-4.0, 0.0, 180]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "turn", "yaw": 190, "at": "w4"}],
     props=core_props(),
     sfx=[["giant_breath", "w2", 1.0], ["pipe_groan", 0.0, 0.4]],
     shots=[cam(0.0, [-26.0, 10.0, 8.0], [6.0, -56.0, 30.0], 55, "push", 0.3),
            cam("w6", [26.0, -18.0, 20.0], [0.0, -52.0, 40.0], 55, "push", 0.25)])
beat(LINES[25], set="oxy_core", look="chamber", lamps="off",
     place={D: [-4.0, 0.0, 190]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "walk", "to": [-6.0, -8.0], "at": 0.0}],
     props=core_props(),
     sfx=[["step_concrete_4", 0.1, 0.4], ["heartbeat_1", 0.0, 0.6]],
     shots=[cam(0.0, [-2.0, 6.0, 1.2], [-6.0, -10.0, 4.0], 50, "push", 0.2)])
beat(LINES[26], set="oxy_core", look="chamber", lamps="off",
     place={D: [-6.0, -8.0, 190]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "pose", "pose": "cover", "face": "terror", "at": "w3"}],
     props=core_props(creature_anim={"shake": [["w2", "w4+0.6", 1.2]]}),
     sfx=[["quake", "w2", 1.0]],
     shots=[cam(0.0, [-22.0, 16.0, 6.0], [-4.0, -20.0, 14.0], 58, "hold", shake=["w2", "w4+0.6", 2.0])])
beat(LINES[27], set="oxy_core", look="chamber", lamps="off",
     place={D: [-6.0, -8.0, 190]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0}],
     props=core_props(creature_anim={"open": [["w3", 1.0]], "look": [["w4+0.4", -6.0, -14.0]]}),
     sfx=[["eye_open", "w3", 1.0], ["horror_hit", "w4", 0.7]],
     shots=[cam(0.0, [0.0, -12.0, 62.0], [0.0, -48.0, 54.0], 42, "push", 0.4)])
beat(LINES[28], set="oxy_core", look="chamber", lamps="off",
     place={D: [-6.0, -8.0, 190]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": D, "do": "backwards", "dist": 2.0, "dur": 1.0, "at": 0.0},
         {"who": D, "do": "face", "face": "terror", "at": 0.0}],
     props=core_props(eye_open=1.0, creature_anim={"look": [[0.0, -6.0, -14.0]]}),
     sfx=[["giant_breath", 0.0, 0.8], ["swell", 0.0, 0.5]],
     shots=[cam(0.0, [30.0, 40.0, 4.0], [0.0, -40.0, 40.0], 62, "push", 0.25)])
beat(LINES[29], set="oxy_core", look="chamber", lamps="off",
     place={D: [-6.0, -6.0, 190]},
     props=core_props(eye_open=1.0, creature_anim={"stir": [[0.0, 1.8]]}),
     sfx=[["pipe_groan", 0.0, 0.6], ["heartbeat_0", 0.0, 0.7]],
     shots=[cam(0.0, [-30.0, -22.0, 30.0], [0.0, -50.0, 28.0], 56, "push", 0.3)])
beat(LINES[30], set="oxy_city", look="city_dark", lamps="off",
     props=city(img=I["ox_t5"], red=True, tower_off=True, tower_screen=[[0.0, 1]]),
     sfx=[["moon_rumble", 0.0, 0.6], ["giant_breath", 0.5, 0.35]],
     shots=[cam(0.0, [120.0, 160.0, 150.0], [0.0, -40.0, -30.0], 55, "push", 0.35),
            cam("w7", [-40.0, 20.0, 60.0], [0.0, -62.0, 0.0], 55, "push", 0.3)])

# ================================================================ THE CHOICE (78.1 - 92.8 s)
beat(LINES[31], set="oxy_city", look="city_dark", lamps="off",
     place={"p7": [-20.0, -12.0, 10]},
     do=[{"who": "p7", "do": "pose", "pose": GASP, "face": "terror", "at": 0.0}],
     props=city(img=I["ox_t1"], red=True, tower_off=True, blink=None),
     sfx=[["klaxon", 0.0, 0.5], ["countdown_beep", 0.05, 0.7]],
     shots=[cam(0.0, [-17.0, 2.0, 5.5], [-21.0, -16.0, 9.0], 52, "push", 0.3)])
beat(LINES[32], set="oxy_core", look="chamber", lamps="off",
     place={D: [-8.0, -6.0, 120]},
     do=[{"who": D, "do": "hold", "item": "flashlight", "at": 0.0, "until": "w1"},
         {"who": D, "do": "run", "to": [20.0, -0.85], "at": "w1"}],
     props=core_props(eye_open=1.0, console=3, creature_anim={"look": [["w2", 10.0, -10.0]]}),
     sfx=[["step_concrete_2", "w1", 0.5], ["heartbeat_1", 0.0, 0.6]],
     shots=[cam(0.0, [-2.0, 20.0, 4.0], [2.0, -2.0, 4.0], 56, "push", 0.2),
            cam("w4", [10.0, 14.0, 3.0], [19.0, -1.5, 4.0], 52, "hold")])
beat(LINES[33], set="oxy_core", look="chamber", lamps="off",
     place={D: [20.0, -0.85, 150]},
     do=[{"who": D, "do": "face", "face": "shock", "at": "w4"}],
     props=core_props(eye_open=1.0, console=3, console_anim={"screen": [["w3", 1]], "alarm": [["w3", "w6+0.4"]]}),
     sfx=[["ui_error_2", "w3", 0.8], ["klaxon", "w3", 0.6]],
     shots=[cam(0.0, [17.2, 5.0, 10.2], [13.5, -1.4, 9.6], 44, "push", 0.4)])
beat(LINES[34], set="oxy_core", look="chamber", lamps="off",
     place={D: [20.0, -0.85, 150]},
     do=[{"who": D, "do": "face", "face": "terror", "at": 0.0},
         {"who": D, "do": "turn", "yaw": 200, "at": "w3"}],
     props=core_props(eye_open=1.0, console=2, creature_anim={"look": [[0.0, 12.0, -12.0]], "glow_eye": [["w3", 2.0]]}),
     sfx=[["giant_breath", 0.0, 0.6], ["stinger", "w3", 0.5]],
     shots=[cam(0.0, [24.5, -3.5, 4.6], [20.0, -0.85, 4.9], 46, "push", 0.3),
            cam("w3", [32.0, 6.0, 4.0], [0.0, -48.0, 50.0], 58, "push", 0.2)])
beat(LINES[35], set="oxy_city", look="city_dark", lamps="off",
     place={"p1": [-6.0, 3.0, 20], "p2": [4.0, -2.0, -30], "p3": [12.0, 5.0, 40], "p6": [-14.0, -4.0, -10],
            "p5": [20.0, -1.0, 10]},
     do=[{"who": "p1", "do": "fall", "at": "w4"}, {"who": "p2", "do": "pose", "pose": GASP, "face": "terror", "at": 0.0},
         {"who": "p3", "do": "fall_back", "at": "w7"}, {"who": "p6", "do": "fall", "at": "w8"},
         {"who": "p5", "do": "pose", "pose": GASP, "face": "pain", "at": "w2"}],
     props=city(img=I["ox_t1"], red=True, tower_off=True),
     sfx=[["gasp_crowd", 0.0, 0.7], ["bodyfall_1", "w4+0.3", 0.5], ["bodyfall_3", "w8+0.3", 0.5]],
     shots=[cam(0.0, [-2.0, 22.0, 8.0], [4.0, 0.0, 2.5], 55, "push", 0.25)])
beat(LINES[36], set="oxy_city", look="city_dark", lamps="off",
     props=city(img=I["ox_t10s"], red=True, tower_off=True),
     sfx=[["countdown_beep", 0.0, 1.0]],
     shots=[cam(0.0, [-22.0, 2.0, 15.6], [-22.0, -20.0, 15.6], 48, "push", 0.3)])
beat(LINES[37], set="oxy_core", look="chamber", lamps="off",
     place={D: [20.0, -0.85, 150]},
     do=[{"who": D, "do": "pose", "pose": "reach", "face": "furious", "at": 0.0}],
     props=core_props(eye_open=1.0, console=4, console_anim={"open": ["w0"]}),
     sfx=[["countdown_beep", 0.0, 1.0], ["lock_click", "w0+0.2", 0.6]],
     shots=[cam(0.0, [24.0, 4.0, 8.0], [18.4, -3.7, 4.5], 48, "push", 0.35)])
beat(LINES[38], set="oxy_core", look="chamber", lamps="off",
     place={D: [20.0, -0.85, 150]},
     props=core_props(eye_open=1.0, creature_anim={"glow_eye": [[0.0, 3.0]], "look": [[0.0, 12.0, -14.0]]}),
     sfx=[["countdown_beep", 0.0, 1.0], ["giant_breath", 0.0, 0.5]],
     shots=[cam(0.0, [4.0, -14.0, 60.0], [0.0, -48.0, 54.0], 40, "push", 0.5)])
beat(LINES[39], set="oxy_core", look="chamber", lamps="off",
     place={D: [20.0, -0.85, 150]},
     do=[{"who": D, "do": "pose", "pose": "punch", "face": "furious", "at": "w1-0.1"}],
     props=core_props(eye_open=1.0, console=4, console_anim={"open": [0.0], "press": ["w1"], "screen": [["w1+0.3", 2]]}),
     lights=[["w1+0.3", "on", 0.0, "all"]],
     flashes=[["w1+0.3", 0.5, "#bff4ff"]],
     sfx=[["machine_start", "w1+0.2", 1.0], ["punch_1", "w1", 0.6]],
     shots=[cam(0.0, [23.5, 2.5, 7.0], [18.4, -3.7, 4.3], 46, "push", 0.3, punch="w1"),
            cam("w2", [-24.0, 34.0, 8.0], [0.0, -24.0, 20.0], 58, "push", 0.3)])

# ================================================================ SAVED? (93.6 - 99.3 s)
beat(LINES[40], set="oxy_city", look="city_dark", lamps="off",
     place={"p1": [-6.0, 3.0, 20], "p2": [4.0, -2.0, -30]},
     do=[{"who": "p1", "do": "pose", "pose": LOOKUP, "face": "shock", "at": "w2"},
         {"who": "p2", "do": "pose", "pose": LOOKUP, "face": "shock", "at": "w2"}],
     props=city(img=I["ox_t8s"], show=[["w1+0.2", I["ox_restored"]]], glow=[["w1+0.2", CYAN, 4000.0]], tower_off=True,
                fans=[["w1+0.2", 1.0]], tower_screen=[["w1+0.2", 2]]),
     lights=[["w1", "on", 0.02, "ends"]],
     sfx=[["machine_start", "w1", 0.6], ["lamp_on", "w1+0.2", 0.6]],
     shots=[cam(0.0, [0.0, 38.0, 10.0], [0.0, -34.0, 26.0], 58, "push", 0.25)])
beat(LINES[41], set="oxy_city", look="city_night", life=[0, 0],
     place={"p1": [-6.0, 3.0, 20], "p6": [-14.0, -4.0, -10], "p3": [12.0, 5.0, 40]},
     do=[{"who": "p6", "do": "get_up", "at": 0.0}, {"who": "p3", "do": "get_up", "at": 0.2},
         {"who": "p1", "do": "pose", "pose": "hands_on_head", "face": "happy", "at": 0.1}],
     seated={"p6": "floor", "p3": "floor"},
     props=city(img=I["ox_restored"], fans=None) + [prop("steam", [-30.0, -16.0, 0.0], name="steam"),
                                                    prop("steam", [30.0, -16.0, 0.0], name="steam2")],
     sfx=[["whoosh_deep", 0.0, 0.7], ["breath_out", 0.3, 0.6], ["steam_hiss", 0.0, 0.5]],
     shots=[cam(0.0, [-17.0, 9.0, 4.2], [-10.0, -1.0, 3.8], 50, "push", 0.25)])
beat(LINES[42], set="oxy_city", look="city_night", life=[6, 3],
     place={"p1": [-6.0, 3.0, 0], "p2": [4.0, 2.0, -20], "p3": [12.0, 5.0, 10], "p4": [-12.0, 6.0, 20],
            "p5": [18.0, 4.0, -10], "p6": [-18.0, 3.0, 15]},
     do=[{"who": w, "do": "pose", "pose": CHEER, "face": "joy", "at": dt} for w, dt in
         (("p1", 0.0), ("p2", 0.1), ("p3", 0.2), ("p4", 0.05), ("p5", 0.15), ("p6", 0.25))],
     props=city(img=I["ox_restored"]),
     sfx=[["cheer", 0.0, 0.9]],
     shots=[cam(0.0, [0.0, 30.0, 4.0], [0.0, 0.0, 6.0], 58, "push", 0.25)])
beat(LINES[43], set="oxy_core", look="chamber_on",
     place={D: [20.0, -0.85, 20]},
     do=[{"who": D, "do": "face", "face": "happy", "at": 0.0},
         {"who": D, "do": "pose", "pose": {"torso.pitch": -4, "head.nod": -10}, "at": 0.0}],
     props=core_props(eye_open=0.0, console=2),
     sfx=[["breath_out", 0.0, 0.6], ["engine_idle", 0.0, 0.4]],
     shots=[cam(0.0, [17.6, 5.4, 4.4], [20.0, -0.85, 5.4], 50, "push", 0.2)])

# ================================================================ THE TWIST (99.8 - 110 s)
beat(LINES[44], set="oxy_core", look="chamber_on",
     place={D: [20.0, -0.85, 20]},
     do=[{"who": D, "do": "turn", "yaw": 200, "at": "w5"},
         {"who": D, "do": "backwards", "dist": 2.5, "dur": 1.0, "at": "w6"},
         {"who": D, "do": "face", "face": "terror", "at": "w6"}],
     props=core_props(eye_open=0.0, console=2, creature_anim={"open": [["w4", 0.6]], "stir": [["w5", "w7+0.6"]],
                                                              "look": [["w6", 12.0, -12.0]]}),
     sfx=[["quake", "w4", 0.8], ["eye_open", "w4", 0.8], ["giant_breath", "w6", 0.7]],
     shots=[cam(0.0, [-30.0, 16.0, 20.0], [0.0, -46.0, 44.0], 60, "push", 0.25, shake=["w5", "w7+0.5", 1.2]),
            cam("w6", [25.0, -2.5, 5.6], [20.5, -0.5, 5.0], 50, "hold")])
beat(LINES[45], set="oxy_city", look="city_night", life=[4, 2],
     place={"p1": [-6.0, 3.0, 0], "p2": [4.0, 2.0, -20], "p4": [-12.0, 6.0, 20]},
     do=[{"who": "p1", "do": "pose", "pose": CHEER, "face": "joy", "at": 0.0},
         {"who": "p2", "do": "pose", "pose": CHEER, "face": "joy", "at": 0.0},
         {"who": "p1", "do": "turn", "yaw": 180, "at": "w4+0.2"},
         {"who": "p2", "do": "turn", "yaw": 180, "at": "w4+0.3"},
         {"who": "p1", "do": "pose", "pose": "rest", "face": "shock", "at": "w4+0.3"},
         {"who": "p2", "do": "pose", "pose": "rest", "face": "shock", "at": "w4+0.4"}],
     props=city(img=I["ox_restored"], show=[["w4", I["ox_awake"]]], glow=[["w4", RED, 9000.0]],
                tower_screen=[[0.0, 2], ["w4", 3]]),
     sfx=[["ui_glitch_2", "w4", 0.8], ["horror_hit", "w4", 0.6]],
     shots=[cam(0.0, [1.0, 12.0, 4.6], [-1.0, 2.0, 4.8], 52, "push", 0.25),
            cam("w4", [-14.0, -4.0, 12.0], [-22.0, -20.0, 15.6], 50, "push", 0.35)])
beat(LINES[46], set="oxy_city", look="city_night",
     props=city(img=I["ox_awake"], red=True, tower_screen=[[0.0, 3]]),
     sfx=[["klaxon", 0.0, 0.6]],
     shots=[cam(0.0, [22.0, -5.0, 15.6], [22.0, -20.0, 15.6], 46, "push", 0.45)])
beat(LINES[47], set="oxy_city", look="city_night", life=[0, 0],
     place={"p1": [-6.0, 3.0, 180], "p2": [4.0, 2.0, 160], "p3": [12.0, 5.0, 200], "p4": [-12.0, 6.0, 170],
            "p5": [18.0, 4.0, 190], "p6": [-18.0, 3.0, 175]},
     do=[{"who": w, "do": "pose", "pose": LOOKDOWN, "face": "terror", "at": dt} for w, dt in
         (("p1", "w3"), ("p2", "w3+0.1"), ("p3", "w4"), ("p4", "w3+0.2"), ("p5", "w4+0.1"), ("p6", "w4+0.2"))],
     props=city(img=I["ox_awake"], red=True, tower_screen=[[0.0, 3]]),
     sfx=[["moon_rumble", 0.0, 0.7], ["drone", 0.0, 0.5]],
     shots=[cam(0.0, [90.0, 150.0, 110.0], [0.0, -30.0, 0.0], 52, "push", 0.3, shake=["w4", "w6+0.4", 0.8])])
beat(LINES[48], set="oxy_core", look="chamber_on",
     props=core_props(eye_open=1.0, console=2, creature_anim={"look": [[0.0, 0.0, -18.0]], "glow_eye": [[0.0, 2.5]],
                                                              "shake": [["w1", "w4+0.4", 0.6]]}),
     sfx=[["hit_black", "w4+0.55", 1.0], ["quake", "w1", 0.6]],
     shots=[cam(0.0, [28.0, 40.0, 8.0], [0.0, -40.0, 44.0], 58, "push", 0.3, shake=["w1", "w2", 0.8]),
            cam("w2", [0.0, -16.0, 60.0], [0.0, -48.0, 54.0], 40, "push", 0.6, shake=["w2", "w4+0.4", 1.0])])

plan = {"fps": 30, "captions": "reference3", "tail": 0.6, "cut_to_black": 109.95,
        "ending_waiver": "the user's brief: the creature's line 'Who turned on the lights?' is the twist ending, "
                         "then cut to black; the story is resolved (the oxygen is restored), not a to-be-continued",
        "structure": {"hook": [0, 1], "conflict": [2, 20], "revelation": [21, 30], "climax": [31, 39],
                      "resolution": [40, 43], "twist": [44, 48]},
        "cast": dict(PEOPLE, daniel="daniel"), "beats": B}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
print("wrote %d beats -> %s" % (len(B), os.path.join(CLIP, "plan.json")))
