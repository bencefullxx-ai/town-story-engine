"""Episode 006 staging: writes bounce/clips/ep006_pets/plan.json (one beat per narration line).

    python examples/ep006_pets/make_plan.py

Mystery / horror with heart. Lucky (prop "puppy", always the same golden puppy; the blue collar from the moment Max
names him) moves in every scene. Camera rule: ~60 % wide / full-body, ~30 % medium, ~10 % close-ups for the reveals.

Places
  maple_street: road along x (|y| < 9), sidewalks 9.5..14.5; Max's blue house = the far house at x 0 (front wall
      y -36, porch toward +y), its mailbox at (7, -15.6); hedges / yards on the camera side from y ~ 11.5: keep cameras
      at z >= 3.5 there or at y < 9; never inside a house (|y| > 36 at z < 30).
  jake_bedroom (Max's room): bed x -10.6..-5.2, y -7.8..0.8 (mattress top 3.1), window centre (0, -6.4) in the back
      wall y -8, desk (7.6, -5), door right wall (9.5, 7.5). The street outside: bedroom_kit.to_room(sx, sy) =
      (-sx, -44 - sy), 10.7 studs below the floor ("raised": -10.7).
  dining_room: the long dinner table at y -5.
  living_room: sofa on the back wall (y ~ -12) facing +y, coffee table at y ~ -6, door on the right.
  town_edge: meadow, road along y (x -4..4) into town (-y), fence y -26, the town limit sign (9, -24), houses y < -60.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLIP = os.path.join(ROOT, "bounce", "clips", "ep006_pets")
T = json.load(open(os.path.join(CLIP, "timings.json")))
LINES = [ln["text"] for ln in T["lines"]]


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


B = []


def beat(text, **kw):
    kw["text"] = text
    kw.setdefault("life", [0, 0])
    B.append(kw)


def prop(kind, pos, yaw=0, **kw):
    p = {"prop": kind, "pos": list(pos), "yaw": yaw}
    p.update(kw)
    return p


def lucky(pos, yaw=0, collar=True, anim=None, path=None, scale=1.0, **kw):
    p = prop("puppy", pos, yaw, name="puppy", opts={"collar": collar}, scale=scale)
    if anim:
        p["anim"] = anim
    if path:
        p["path"] = path
    p.update(kw)
    return p


def rain(x=0.0, y=0.0, w=44.0, d=44.0):
    """rain over a box of w x d studs centred on (x, y): keep every camera of the beat OUTSIDE it (a drop right in
    front of the lens is a big white streak)."""
    return prop("rain", [x, y, 0.0], name="rain", opts={"w": w, "d": d, "h": 26, "n": int(1400 * w * d / 1936)})


def sign(pos, yaw=0, image="pet_sign", w=3.0, h=3.75, top=6.4, name="sign"):
    return prop("sign_board", pos, yaw, name=name, opts={"image": image, "w": w, "h": h, "top": top})


def cops(n=3, arrive=None):
    """police cars around Max's house (lights flashing); arrive = ref: they drive in."""
    spots = [(-16.0, -3.0, -20), (14.0, 3.5, 200), (30.0, -3.0, 190)][:n]   # police_car yaw 0 = nose to +x
    out = []
    for i, (x, y, yaw) in enumerate(spots):
        p = prop("police_car", [x, y, 0.0], yaw, name="police cars" if i == 0 else "car%d" % i, opts={"night": True})
        if arrive:
            sx = x - 40 if x < 0 else x + 40
            p["path"] = [[0.0, sx, y, yaw, 0.0], [arrive + "+%.1f" % (0.3 * i), x, y, yaw, 0.0]]
        out.append(p)
    return out


RAID_GLOW = [prop("police_glow", [-6.0, -17.0, 6.0], name="lights", opts={"energy": 9000}),       # through the window
             prop("police_glow", [-4.0, -11.0, 8.0], name="glow", opts={"energy": 4000})]        # and inside the room
GASP = {"arms.swing": (118, 118), "arms.twist": (38, 38), "head.nod": -16, "torso.pitch": 8}
LOOKUP = {"head.nod": -30, "torso.pitch": -5}
CROUCH = {"torso.pitch": 30, "head.nod": 18, "arms.swing": (40, 40)}
PLEAD = {"arms.swing": (70, 70), "arms.twist": (30, 30), "head.nod": -8}
CREEP = {"arms.swing": (75, 75), "arms.raise": (6, 6), "torso.pitch": 10, "head.nod": 8}      # creature arms forward
HAND_OUT = {"rarm.swing": 70, "rarm.twist": 10}
MAXH = [6.0, 6.0]
CAST = {"max": "max", "max2": "max", "mom": "mom", "dad": "dad", "impdad": "imp_dad", "mayor": "mayor", "cop1": "officer",
        "cop2": "officer2", "kid": "theo", "c1": "imp_neighbor", "c2": "imp_neighbor2", "c3": "imp_teacher",
        "c4": "imp_officer", "c5": "imp_officer2", "c6": "imp_lady"}

# ================================================================ HOOK (0 - 13.8 s)
beat(LINES[0], set="maple_street", look="day", life=[0, 2],
     place={"cop1": [-18.0, -12.0, 90], "kid": [-26.0, -12.0, 90]},
     do=[{"who": "cop1", "do": "walk", "to": [-4.0, -12.0], "at": 0.0},
         {"who": "cop1", "do": "hold", "item": "pet_held", "at": 0.0},
         {"who": "cop1", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "kid", "do": "run", "to": [-12.0, -12.0], "at": 0.2},
         {"who": "kid", "do": "pose", "pose": PLEAD, "face": "cry", "at": "w6"}],
     props=[sign([6.0, -12.6, 0.0], 0), prop("police_car", [10.0, -4.5, 0.0], 0, name="police car", opts={"night": False},
                                              path=[[0.0, -50.0, -4.5, 0, 0.0], ["w5", 10.0, -4.5, 0, 0.0]])],
     sfx=[["siren", 0.0, 0.5], ["whimper", "w3", 0.6], ["cry_muffled", "w7", 0.5]],
     shots=[cam(0.0, [4.0, -3.0, 3.0], [-8.0, -11.0, 3.0], 52, "push", 0.3),
            cam("w6", [6.0, -8.3, 4.6], [6.0, -12.6, 4.6], 66, "push", 0.2)])
beat(LINES[1], set="maple_street", look="day", life=[2, 1],
     not_shown={"dogs": "the NO PETS sign and the town notice show the crossed-out dog, cat, bird and fish"},
     props=[sign([6.0, -12.6, 0.0], 0), sign([-14.0, -12.4, 0.0], 0, image="pet_poster", w=2.6, h=3.75,
                                             name="poster")],
     sfx=[["paper_rustle", 0.0, 0.4]],
     shots=[cam(0.0, [6.0, -6.0, 4.8], [6.0, -12.6, 4.8], 40, "push", 0.35),
            cam("w4", [-11.0, -4.0, 4.8], [-14.0, -12.4, 4.6], 45, "push", 0.25)])
beat(LINES[2], set="maple_street", look="day", life=[2, 1],
     place={"cop1": [-4.0, -12.0, -90], "cop2": [1.0, -4.5, 120], "kid": [-12.0, -12.0, -90]},
     do=[{"who": "cop1", "do": "hold", "item": "pet_held", "at": 0.0},
         {"who": "cop1", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "cop1", "do": "walk", "to": [7.5, -9.8], "at": 0.0},
         {"who": "cop2", "do": "point", "xy": [-12.0, -12.0], "at": "w4"},
         {"who": "kid", "do": "pose", "pose": PLEAD, "face": "cry", "at": 0.0},
         {"who": "kid", "do": "pose", "pose": "hands_on_face", "face": "sob", "at": "w9"}],
     props=[prop("police_car", [12.0, -4.5, 0.0], 0, name="patrol car", opts={"night": False})],
     sfx=[["car_door", "w12", 0.6], ["whimper", "w6", 0.5]],
     shots=[cam(0.0, [24.0, -11.0, 4.5], [2.0, -10.5, 3.0], 55, "push", 0.2),
            front("w9", [-12.0, -12.0], -90, 7.0, 5.0, ang=-25, fov=48)])
beat(LINES[3], set="maple_street", look="day", life=[0, 2],
     place={"mayor": [-40.0, -13.0, 30]},
     do=[{"who": "mayor", "do": "pose", "pose": {"head.nod": 6}, "face": "smug", "at": 0.0}],
     sfx=[["drone", 0.0, 0.4]],
     shots=[cam(0.0, [-30.0, 2.0, 4.5], [-40.0, -13.0, 4.6], 38, "push", 0.4)])
beat(LINES[4], set="maple_street", look="rain_dusk",
     place={"max": [-10.0, -12.0, -90]},
     do=[{"who": "max", "do": "walk", "to": [1.5, -12.0], "at": 0.0}],
     props=[rain(3, -24, 40, 26), prop("cardboard_box", [4.0, -13.6, 0.0], 15, name="dog"),
            lucky([4.0, -13.6, 0.35], 20, collar=False, scale=0.8, anim={"tilt": [["w6", 22]]})],
     sfx=[["rain", 0.0, 0.8], ["whimper", "w5", 0.7], ["thunder", 0.2, 0.5]],
     shots=[cam(0.0, [9.0, -2.0, 6.0], [2.0, -13.0, 1.5], 50, "push", 0.25),
            cam("w6", [5.5, -9.5, 1.6], [4.0, -13.6, 1.3], 44, "push", 0.25)])

# ================================================================ MAX AND LUCKY (14.4 - 41.1 s)
beat(LINES[5], set="maple_street", look="day", life=[3, 1],
     place={"max": [-4.0, -12.0, 0]},
     do=[{"who": "max", "do": "wave", "at": "w2"}],
     sfx=[["bird_1", 0.0, 0.4]],
     shots=[front(0.0, [-4.0, -12.0], 0, 16.0, 5.5, ang=-15, fov=50, move="push", amount=0.2)])
beat(LINES[6], set="dining_room", look="room",
     not_shown={"dog": "a wish: Max begs his parents for one (the dog arrives two lines later)"},
     place={"max": [0.0, -1.5, 180], "dad": [-4.0, -10.0, 0], "mom": [4.0, -10.0, 0]},
     seated={"dad": "chair2", "mom": "chair4"},
     do=[{"who": "max", "do": "pose", "pose": PLEAD, "face": "sad", "at": "w3"},
         {"who": "dad", "do": "look", "turn": -20, "at": "w7"},
         {"who": "dad", "do": "pose", "pose": "arms_crossed", "face": "neutral", "at": "w8"},
         {"who": "mom", "do": "pose", "pose": "shrug", "face": "sad", "at": "w9"}],
     sfx=[["plate_1", 0.2, 0.3]],
     shots=[cam(0.0, [9.0, 6.0, 6.0], [0.0, -5.0, 3.5], 55, "push", 0.2),
            cam("w8", [-0.5, 3.5, 6.5], [-4.0, -10.0, 4.2], 52),
            cam("w13", [1.0, -12.5, 7.6], [0.0, -1.5, 4.5], 56)])
beat(LINES[7], set="maple_street", look="rain_dusk",
     place={"max": [-12.0, -12.0, -90]},
     do=[{"who": "max", "do": "walk", "to": [1.0, -12.2], "at": 0.0},
         {"who": "max", "do": "turn", "yaw": -60, "at": "w4"},
         {"who": "max", "do": "pose", "pose": CROUCH, "face": "shock", "at": "w9"}],
     props=[rain(0, -24, 60, 26), prop("cardboard_box", [4.0, -13.6, 0.0], 15, name="cardboard box"),
            lucky([4.0, -13.6, 0.35], 20, collar=False, scale=0.8, anim={"tilt": [["w10", 20]], "look": [["w8", -30]]})],
     sfx=[["rain", 0.0, 0.8], ["whimper", "w9", 0.7], ["thunder", "w1", 0.4]],
     shots=[cam(0.0, [-20.0, 4.0, 7.0], [-6.0, -12.0, 3.0], 55, "push", 0.2),
            cam("w6", [-6.0, -3.0, 6.0], [3.0, -13.0, 1.8], 52, "push", 0.25),
            cam("w11", [5.6, -10.0, 1.4], [4.0, -13.6, 1.2], 42, "push", 0.3)])
beat(LINES[8], set="maple_street", look="rain_dusk",
     place={"max": [1.0, -12.2, -60]},
     do=[{"who": "max", "do": "pose", "pose": CROUCH, "face": "sad", "at": 0.0}],
     props=[rain(3, -24, 40, 26), prop("cardboard_box", [4.0, -13.6, 0.0], 15, name="box"),
            lucky([4.0, -13.6, 0.35], 20, collar=False, scale=0.8, anim={"shiver": [[0.0, 1.6]]})],
     sfx=[["rain", 0.0, 0.8], ["whimper", 0.2, 0.8]],
     shots=[cam(0.0, [4.6, -9.2, 2.2], [4.0, -13.6, 1.2], 40, "push", 0.35)])
beat(LINES[9], set="maple_street", look="rain_dusk",
     place={"max": [3.0, -13.0, 180]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "max", "do": "look", "turn": -35, "at": "w2"},
         {"who": "max", "do": "walk", "to": [1.0, -28.0], "at": "w3"}],
     props=[rain(-12, -22, 34, 30), prop("cardboard_box", [4.0, -13.6, 0.0], 15, name="box")],
     sfx=[["rain", 0.0, 0.8], ["door_open_1", "w5", 0.5]],
     shots=[cam(0.0, [9.0, -26.0, 4.5], [2.0, -17.0, 3.0], 52, "push", 0.2)])
beat(LINES[10], set="jake_bedroom", look="room_warm",
     place={"max": [-6.0, 2.5, 0]},
     do=[{"who": "max", "do": "pose", "pose": "hold_forward", "face": "joy", "at": "w2"}],
     props=[lucky([-3.6, 2.6, 0.0], -60, collar=False, anim={"tilt": [["w3", 24]]}, hide="w3"),
            lucky([-3.6, 2.6, 0.0], -60, collar=True, anim={"tilt": [["w3", 24], ["w4+0.3", 0]]}, show="w3")],
     fx=[["w3", "sparkle", {"pos": [-3.6, 2.6, 1.8], "n": 6, "area": 1.0, "color": "#ffd23f", "size": 0.5}]],
     sfx=[["bark_0", "w4", 0.6], ["idea", "w3", 0.4]],
     shots=[cam(0.0, [2.5, 10.0, 5.0], [-4.6, 2.5, 2.6], 55, "push", 0.25)])
beat(LINES[11], set="jake_bedroom", look="room_warm",
     place={"max": [6.0, 4.0, 90], "max2": [-7.9, -4.6, 0]},
     do=[{"who": "max", "do": "walk", "to": [-3.0, 4.5], "at": 0.0}, {"who": "max", "do": "hide", "at": "w5"},
         {"who": "max2", "do": "hide", "at": 0.0}, {"who": "max2", "do": "show", "at": "w5"},
         {"who": "max2", "do": "sleep", "x": -7.9, "y": -4.6, "z": 3.1, "yaw": 0.0, "at": 0.0}],
     props=[lucky([9.0, 4.5, 0.0], 90, anim={"trot": [[0.0, "w4"]]}, path=[[0.0, 9.0, 4.5, 90], ["w4", -1.0, 4.8, 90]],
                  hide="w5"),
            lucky([-7.0, 0.1, 3.1], -90, anim={"sleep": [["w5", "w13+1.0"]]}, show="w5")],
     sfx=[["step_wood_1", 0.1, 0.4], ["bark_0", "w2", 0.4]],
     shots=[cam(0.0, [-6.0, 10.0, 5.0], [3.0, 4.5, 2.2], 55, "push", 0.2),
            cam("w5", [-7.9, 4.5, 10.0], [-7.9, -3.0, 3.2], 55, "push", 0.25)])
beat(LINES[12], set="jake_bedroom", look="room_warm",
     place={"max": [-1.0, 2.5, 0]},
     do=[{"who": "max", "do": "pose", "pose": "laugh", "face": "joy", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "laugh2", "face": "joy", "at": "w3"}],
     props=[lucky([1.5, 3.5, 0.0], -40, anim={"jump": [["w1", 1.3, 0.55]], "bark": ["w4"]})],
     sfx=[["bark_0", "w1", 0.6], ["laugh_family", 0.2, 0.25]],
     shots=[cam(0.0, [8.5, 10.0, 7.5], [0.0, 3.0, 2.0], 62, "push", 0.25)])
beat(LINES[13], set="maple_street", look="day", life=[3, 1],
     place={"max": [-14.0, -11.5, -90]},
     do=[{"who": "max", "do": "run", "to": [8.0, -11.5], "at": 0.0}],
     props=[lucky([-11.0, -11.0, 0.0], -90, anim={"run": [[0.0, "w8"]]},
                  path=[[0.0, -11.0, -11.0, -90], ["w8", 11.0, -11.0, -90]]),
            prop("soccer_ball", [-9.0, -10.5, 0.0], name="ball", path=[[0.0, -9.0, -10.5, 0], ["w8", 13.0, -10.5, 0]])],
     sfx=[["bark_0", "w2", 0.5], ["bark_1", "w6", 0.4]],
     shots=[cam(0.0, [-6.0, 2.0, 3.5], [-6.0, -11.0, 2.5], 55, "pull", 0.15),
            on("w5", "max", size="wide", height="chest", az=40, follow=True)])
beat(LINES[14], set="jake_bedroom", look="room_night",
     place={"max": [-3.0, 3.0, 0]},
     do=[{"who": "max", "do": "turn", "yaw": -35, "at": "w3"}, {"who": "max", "do": "face", "face": "sus", "at": "w3"}],
     props=[lucky([0.5, 3.0, 0.0], 0, anim={"look": [["w2", 70]], "growl": [["w3", "w4+0.6"]]})],
     sfx=[["dog_growl", "w3", 0.6], ["drone", 0.0, 0.4]],
     shots=[cam(0.0, [1.0, 9.0, 1.4], [0.5, 3.0, 1.2], 44, "push", 0.35),
            front("w3", [-3.0, 3.0], 0, 7.5, 5.8, ang=-20, fov=60)])

# ================================================================ 2 AM (41.6 - 72 s)
beat(LINES[15], set="living_room", look="room_night",
     place={},
     props=[lucky([12.5, 1.5, 0.0], -90, anim={"bark": ["w8", "w8+0.6", "w9+0.3", "w10+0.2", "w11"]})],
     texts=[["w3", "2:00 AM", 1.6]],
     sfx=[["clock_tick_0", 0.0, 0.5], ["bark_1", "w8", 0.7], ["bark_1", "w9+0.3", 0.7], ["bark_2", "w11", 0.7]],
     shots=[cam(0.0, [-6.0, 8.0, 7.0], [11.0, 0.0, 3.0], 55, "push", 0.2),
            cam("w8", [15.2, 5.2, 1.8], [13.2, 1.5, 1.3], 46, "push", 0.3)])
beat(LINES[16], set="living_room", look="room_night",
     place={"max": [4.0, 4.0, 90]},
     do=[{"who": "max", "do": "walk", "to": [9.5, 3.8], "at": 0.0}, {"who": "max", "do": "pose", "pose": "shrug",
                                                                        "face": "sleep", "at": "w4"}],
     props=[lucky([12.5, 1.5, 0.0], -90, anim={"bark": ["w1", "w6"], "look": [["w3", -60]]})],
     sfx=[["bark_1", "w1", 0.5], ["step_wood_2", 0.1, 0.4]],
     shots=[cam(0.0, [15.0, 7.5, 5.5], [7.0, 3.0, 3.5], 56, "push", 0.2)])
beat(LINES[17], set="living_room", look="room",
     place={"mom": [-6.0, 2.0, -90]},
     do=[{"who": "mom", "do": "walk", "to": [2.0, 2.5], "at": 0.0}, {"who": "mom", "do": "face", "face": "happy", "at": 0.2}],
     props=[lucky([4.0, 0.5, 0.0], 100, anim={"tilt": [["w3", 20]]})],
     sfx=[["step_wood_1", 0.1, 0.4]],
     shots=[cam(0.0, [10.0, 8.5, 7.0], [1.0, 1.0, 2.6], 60, "push", 0.2)])
beat(LINES[18], set="jake_bedroom", look="room_night",
     place={"dad": [9.0, 4.0, -90]},
     do=[{"who": "dad", "do": "walk", "to": [2.0, 1.0], "at": "w3"}, {"who": "dad", "do": "face", "face": "neutral", "at": 0.0}],
     props=[lucky([4.5, -1.0, 0.0], -60, anim={"run": [["w5", "w7"]], "shiver": [["w9", "w11+0.6"]]},
                  path=[["w5", 4.5, -1.0, 100], ["w7+0.2", -7.6, -1.5, -60]])],
     sfx=[["step_wood_3", "w3", 0.5], ["whimper", "w9", 0.6]],
     shots=[cam(0.0, [-4.0, 9.0, 5.5], [5.0, 1.5, 2.5], 62, "push", 0.2),
            cam("w8", [-5.0, 3.0, 0.9], [-7.6, -1.5, 0.7], 50, "push", 0.25)])
beat(LINES[19], set="jake_bedroom", look="room_night",
     place={"max": [-2.0, 4.0, 180]},
     do=[{"who": "max", "do": "walk", "to": [0.0, -4.6], "at": 0.0}],
     sfx=[["step_wood_1", 0.1, 0.4], ["clock_tick_1", 0.0, 0.3]],
     shots=[cam(0.0, [3.0, 7.5, 6.0], [0.0, -6.0, 4.5], 52, "push", 0.3)])
beat(LINES[20], set="jake_bedroom", look="room_night",
     place={"max": [0.0, -4.6, 180], "mayor": [-2.0, -30.0, 0]},
     raised={"mayor": -10.7},
     sfx=[["drone", 0.0, 0.5], ["wind", 0.0, 0.3]],
     shots=[cam(0.0, [1.6, -3.0, 5.4], [-2.0, -30.0, -5.5], 30, "push", 0.4)])
beat(LINES[21], set="maple_street", look="street_night",
     place={"mayor": [2.0, -14.0, 0]},
     do=[{"who": "mayor", "do": "pose", "pose": LOOKUP, "face": "neutral", "at": 0.0}],
     sfx=[["horror_hit", 0.0, 0.5]],
     shots=[cam(0.0, [3.2, -6.0, 2.4], [2.0, -14.0, 5.0], 46, "push", 0.35)])
beat(LINES[22], set="maple_street", look="street_night",
     place={"mayor": [2.0, -14.0, 0]},
     do=[{"who": "mayor", "do": "pose", "pose": LOOKUP, "at": 0.0}],
     sfx=[["wind", 0.0, 0.4]],
     shots=[cam(0.0, [16.0, 4.0, 4.0], [2.0, -16.0, 5.0], 52, "push", 0.15)])
beat(LINES[23], set="maple_street", look="street_night",
     place={"mayor": [2.0, -14.0, 180]},
     do=[{"who": "mayor", "do": "pose", "pose": LOOKUP, "at": 0.0}],
     sfx=[["heartbeat_0", 0.0, 0.5]],
     shots=[cam(0.0, [4.5, -6.0, 3.0], [0.0, -40.0, 16.0], 52, "push", 0.3)])
beat(LINES[24], set="jake_bedroom", look="room_night",
     place={"max": [0.0, -4.6, 180]},
     do=[{"who": "max", "do": "turn", "yaw": 130, "at": "w2"}],
     props=[lucky([2.6, -2.0, 0.0], 200, anim={"growl": [["w1", "w3+0.6"]]})],
     sfx=[["dog_growl", "w1", 0.8]],
     shots=[cam(0.0, [3.6, -6.6, 1.6], [2.9, -3.0, 1.3], 50, "push", 0.35)])
beat(LINES[25], set="maple_street", look="street_night",
     place={"mayor": [2.0, -14.0, 180]},
     do=[{"who": "mayor", "do": "turn", "yaw": 0, "at": 0.0},
         {"who": "mayor", "do": "face", "face": "creepy_smile2", "at": "w2"},
         {"who": "mayor", "do": "walk", "to": [-30.0, -13.0], "at": "w4+0.2"}],
     sfx=[["stinger", "w2", 0.5], ["step_concrete_2", "w4+0.3", 0.4]],
     shots=[front(0.0, [2.0, -14.0], 0, 4.5, 5.2, fov=42, move="push", amount=0.3),
            cam("w4", [10.0, 4.0, 4.0], [-6.0, -13.0, 3.0], 52, "hold")])
beat(LINES[26], set="maple_street", look="day", life=[3, 1],
     place={"max": [4.0, -12.0, 180]},
     do=[{"who": "max", "do": "walk", "to": [6.0, -14.2], "at": 0.0},
         {"who": "max", "do": "hold", "item": "letter_pet", "at": "w8"},
         {"who": "max", "do": "turn", "yaw": 10, "at": "w8"}, {"who": "max", "do": "face", "face": "worried", "at": "w8+0.3"}],
     props=[lucky([2.0, -11.0, 0.0], -150, anim={"tilt": [["w6", -18]]})],
     sfx=[["door_close_1", 0.0, 0.3], ["paper_rustle", "w8", 0.6]],
     shots=[cam(0.0, [19.0, -12.0, 5.0], [5.0, -13.5, 3.2], 52, "push", 0.2),
            cam("w8", [7.5, -5.5, 5.0], [6.0, -14.0, 4.3], 50)])
beat(LINES[27], set="maple_street", look="day", life=[2, 0],
     place={"max": [6.0, -14.4, 0]},
     do=[{"who": "max", "do": "pose", "pose": "hold_forward", "face": "terror", "at": 0.0}],
     props=[prop("poster", [6.0, -12.7, 2.05], 0, name="animal letter", opts={"image": "pet_letter", "w": 1.7, "h": 2.25})],
     sfx=[["horror_hit", 0.0, 0.6]],
     shots=[cam(0.0, [6.4, -7.6, 4.3], [6.0, -12.7, 3.9], 44, "push", 0.35)])

# ================================================================ THE RAID (72 - 104 s)
beat(LINES[28], set="maple_street", look="street_night",
     props=cops(3, arrive="w5"),
     sfx=[["siren", 0.0, 0.8], ["tyre_screech", "w5", 0.5]],
     shots=[cam(0.0, [-6.0, -6.5, 2.5], [-40.0, -1.0, 3.0], 45, "push", 0.2),
            cam("w5", [0.0, 30.0, 26.0], [0.0, -18.0, 2.0], 60, "push", 0.15)])
beat(LINES[29], set="jake_bedroom", look="raid_night",
     place={"max": [0.0, -4.6, 0]},
     do=[{"who": "max", "do": "face", "face": "terror", "at": 0.0}],
     props=[prop("police_glow", [0.0, -12.0, 2.0], name="lights", opts={"energy": 9000}),
            prop("police_glow", [0.0, -6.0, 7.0], name="glow", opts={"energy": 4000})],
     sfx=[["siren_far", 0.0, 0.6]],
     shots=[front(0.0, [0.0, -4.6], 0, 8.0, 6.2, ang=-15, fov=62, move="push", amount=0.3)])
beat(LINES[30], set="living_room", look="raid_night",
     place={"max": [4.0, 1.0, 80], "mom": [-0.3, -1.3, -55], "dad": [-4.0, -3.2, -45]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "mom", "do": "point", "xy": [9.0, 6.0], "face": "terror", "at": "w2"},
         {"who": "dad", "do": "pose", "pose": PLEAD, "face": "worried", "at": "w4"}],
     props=[*RAID_GLOW],
     sfx=[["siren_far", 0.0, 0.6], ["knock3", "w3", 0.7]],
     shots=[cam(0.0, [0.0, 8.5, 9.0], [0.0, -1.0, 2.8], 66, "push", 0.2)])
beat(LINES[31], set="living_room", look="raid_night",
     place={"max": [6.0, 3.0, 80], "dad": [-5.5, -1.0, -80]},
     do=[{"who": "max", "do": "shock", "at": "w2"}],
     props=[*RAID_GLOW,
            lucky([11.0, 3.0, 0.0], -90, anim={"run": [[0.0, "w5"]], "bark": ["w7", "w8", "w9+0.2", "w10+0.3"]},
                  path=[[0.0, 11.0, 3.0, -90], ["w5", -2.0, -0.5, -110]])],
     sfx=[["bark_2", "w7", 0.8], ["bark_1", "w9+0.2", 0.8], ["bark_2", "w10+0.3", 0.8]],
     shots=[cam(0.0, [-12.0, 8.5, 8.0], [3.0, 0.0, 2.0], 60, "push", 0.15),
            cam("w7", [-1.0, 4.0, 1.6], [-4.0, -0.8, 2.6], 62, "push", 0.25)])
beat(LINES[32], set="living_room", look="raid_night",
     place={"max": [6.0, 3.0, 80]},
     do=[{"who": "max", "do": "face", "face": "sus", "at": 0.0}, {"who": "max", "do": "pose", "pose": "headscrub", "at": 0.1}],
     props=[*RAID_GLOW],
     shots=[front(0.0, [6.0, 3.0], 80, 8.0, 5.4, ang=20, fov=50, move="push", amount=0.3)])
beat(LINES[33], set="living_room", look="raid_night",
     place={"dad": [-5.5, -1.0, -80], "max": [6.0, 3.0, 80]},
     do=[{"who": "dad", "do": "pose", "pose": HAND_OUT, "at": 0.0},
         {"who": "dad", "do": "face", "face": "pain", "at": "w3"}],
     props=[*RAID_GLOW,
            lucky([-2.0, -0.5, 0.0], -110, anim={"jump": [["w1", 1.6, 0.5]]},
                  path=[["w1", -2.0, -0.5, -100], ["w2+0.2", -3.4, -0.8, -95]])],
     sfx=[["bark_2", "w1", 0.8], ["punch_light_1", "w3", 0.6]],
     shots=[cam(0.0, [4.0, 8.5, 6.5], [-4.0, -0.8, 2.6], 56, "push", 0.3, punch="w3")])
beat(LINES[34], set="living_room", look="raid_night",
     place={"dad": [-5.5, -1.0, -80]},
     do=[{"who": "dad", "do": "pose", "pose": HAND_OUT, "at": 0.0}],
     props=[*RAID_GLOW],
     sfx=[["heartbeat_1", 0.0, 0.6]],
     shots=[cam(0.0, [-0.6, 5.0, 4.2], [-4.6, -0.9, 3.0], 48, "push", 0.4)])
beat(LINES[35], set="living_room", look="raid_night",
     place={"dad": [-5.5, -1.0, -80], "max": [6.0, 3.0, 80]},
     do=[{"who": "dad", "do": "pose", "pose": HAND_OUT, "at": 0.0}],
     props=[*RAID_GLOW,
            prop("black_drip", [-3.9, -0.9, 0.0], name="liquid", opts={"h": 3.0}, anim={"drip": ["w2"]})],
     sfx=[["drip", "w2", 0.9]],
     shots=[cam(0.0, [0.0, 4.2, 2.8], [-3.9, -0.9, 1.4], 50, "push", 0.3)])
beat(LINES[36], set="living_room", look="raid_night",
     place={"max": [6.0, 3.0, 80], "dad": [-5.5, -1.0, 100]},
     do=[{"who": "max", "do": "backwards", "dist": 3.0, "dur": 1.0, "at": "w1"},
         {"who": "max", "do": "face", "face": "terror", "at": 0.0}],
     props=[*RAID_GLOW,
            prop("black_drip", [-3.9, -0.9, 0.0], name="puddle", opts={"h": 3.0}, anim={"drip": [-2.0]})],
     shots=[cam(0.0, [-8.0, 8.5, 7.5], [6.0, 2.0, 3.0], 56, "push", 0.2)])
beat(LINES[37], set="living_room", look="raid_night",
     place={"dad": [-5.5, -1.0, 100], "max": [8.5, 4.0, 80]},
     do=[{"who": "dad", "do": "turn", "yaw": -80, "at": "w2"}],
     props=[*RAID_GLOW],
     sfx=[["stretch_creak", "w2", 0.4], ["drone", 0.0, 0.6]],
     shots=[cam(0.0, [4.0, 8.0, 5.0], [-5.5, -1.0, 4.2], 50, "push", 0.35, handheld=True)])
beat(LINES[38], set="living_room", look="raid_night",
     place={"dad": [-5.5, -1.0, -80]},
     do=[{"who": "dad", "do": "face", "face": "white_eyes", "at": "w1"},
         {"who": "dad", "do": "morph", "glow": 1.0, "arms": 1.4, "dur": 1.0, "at": "w1"}],
     props=[*RAID_GLOW],
     sfx=[["transform", "w1", 0.8], ["bone_crack", "w2", 0.6]],
     shots=[front(0.0, [-5.5, -1.0], -80, 4.6, 5.4, fov=42, move="push", amount=0.35, shake=["w2", "w3+0.4", 1.0])])
beat(LINES[39], set="living_room", look="raid_night",
     place={"dad": [-5.5, -1.0, -80], "impdad": [-5.5, -1.0, -80]},
     do=[{"who": "dad", "do": "hide", "at": "w1"}, {"who": "impdad", "do": "hide", "at": 0.0},
         {"who": "impdad", "do": "show", "at": "w1"},
         {"who": "impdad", "do": "pose", "pose": CREEP, "at": "w1"}],
     props=[*RAID_GLOW],
     fx=[["w1", "dust", {"pos": [-5.5, -1.0, 2.5], "n": 6, "size": 0.7, "spread": 2.2, "dur": 0.7}]],
     flashes=[["w1", 0.6, "#ffffff"]],
     sfx=[["horror_hit", "w1", 0.9], ["growl", "w2", 0.6]],
     shots=[cam(0.0, [1.0, 5.0, 2.2], [-5.5, -1.0, 4.6], 56, "push", 0.25)])
beat(LINES[40], set="living_room", look="raid_night",
     place={"impdad": [-5.5, -1.0, -80], "max": [8.5, 4.0, 80]},
     do=[{"who": "impdad", "do": "pose", "pose": CREEP, "at": 0.0},
         {"who": "impdad", "do": "walk", "to": [-2.5, 0.0], "at": "w2"},
         {"who": "max", "do": "face", "face": "scream", "at": "w3"}],
     props=[*RAID_GLOW],
     sfx=[["growl", 0.2, 0.7], ["heartbeat_0", 0.0, 0.6]],
     shots=[cam(0.0, [9.0, 6.5, 4.6], [-4.5, -0.5, 6.0], 52, "push", 0.25),
            front("w4", [8.5, 4.0], 80, 5.0, 5.0, ang=-30, fov=46)])
beat(LINES[41], set="living_room", look="raid_night",
     place={"impdad": [-2.5, 0.0, -80], "max": [8.5, 4.0, 80]},
     do=[{"who": "impdad", "do": "pose", "pose": CREEP, "at": 0.0}],
     props=[*RAID_GLOW,
            lucky([4.0, 2.0, 0.0], -110, anim={"jump": [["w1", 2.6, 0.6]], "bark": ["w1"]},
                  path=[["w1", 4.0, 2.0, -110], ["w2+0.3", -1.4, 0.3, -100]])],
     sfx=[["bark_2", "w1", 0.9], ["whoosh_1", "w1", 0.5]],
     shots=[cam(0.0, [8.0, 8.5, 7.0], [-1.0, 0.0, 2.5], 60, "push", 0.25)])
beat(LINES[42], set="living_room", look="raid_night",
     place={"impdad": [-2.5, 0.0, -80]},
     do=[{"who": "impdad", "do": "pose", "pose": "both_arms_up", "at": "w1"},
         {"who": "impdad", "do": "backwards", "dist": 2.5, "dur": 0.6, "at": "w1"}],
     props=[*RAID_GLOW,
            lucky([-1.4, 0.3, 0.0], -100, anim={"growl": [[0.0, 1.4]], "bark": ["w1+0.4"]})],
     flashes=[["w1", 0.4, "#ffffff"]],
     sfx=[["creature_scream", "w1", 1.0]],
     shots=[cam(0.0, [4.5, 8.0, 2.6], [-2.5, -0.5, 4.2], 58, "push", 0.3, shake=["w1", "w1+1.0", 2.2])])

# ================================================================ THE STREET (104.5 - 136.5 s)
STREET_C = {"c1": [-5.0, 1.0, 150], "c2": [5.0, 3.0, -160], "c3": [-8.0, 9.0, 120], "c4": [3.0, 10.0, 200],
            "c5": [8.0, 15.0, -120], "c6": [-3.0, 17.0, 170]}      # in depth in front of Max: the 9:16 frame is narrow
NIGHT_PROPS = cops(3)
RING = {"c1": 180, "c3": 146, "c4": 114, "c5": 72, "c2": 34, "c6": 2}       # where each creature stops round Max


def closer(c, r=8.5, mx=0.0, my=-8.0):
    a = math.radians(RING[c])
    return [round(mx + math.cos(a) * r, 2), round(my + math.sin(a) * r, 2)]
beat(LINES[43], set="maple_street", look="street_night",
     place={"max": [0.0, -22.0, 0]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "max", "do": "run", "to": [0.0, -8.0], "at": 0.0}],
     props=NIGHT_PROPS,
     sfx=[["door_slam", 0.0, 0.6], ["step_concrete_3", 0.2, 0.5], ["siren_far", 0.0, 0.5]],
     shots=[cam(0.0, [-6.0, 2.0, 5.0], [0.0, -14.0, 3.5], 52, "pull", 0.2)])
beat(LINES[44], set="maple_street", look="street_night",
     place=dict({"max": [0.0, -8.0, 0]}, **STREET_C),
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "max", "do": "shock", "at": "w3"}]
        + [{"who": c, "do": "pose", "pose": CREEP, "at": 0.1 * i} for i, c in enumerate(STREET_C)],
     props=NIGHT_PROPS,
     sfx=[["growl", "w3", 0.5], ["drone", 0.0, 0.5]],
     shots=[cam(0.0, [-4.0, -26.0, 15.0], [0.0, 6.0, 2.0], 58, "push", 0.25)])
beat(LINES[45], set="maple_street", look="street_night",
     place=dict(STREET_C),
     do=[{"who": c, "do": "pose", "pose": CREEP, "at": 0.0} for c in STREET_C],
     props=NIGHT_PROPS,
     sfx=[["wind", 0.0, 0.4]],
     shots=[cam(0.0, [-60.0, 30.0, 45.0], [0.0, -30.0, 0.0], 55, "push", 0.25),
            cam("w3", [-30.0, -3.0, 6.0], [10.0, -22.0, 6.0], 52, "push", 0.2)])
beat(LINES[46], set="maple_street", look="street_night",
     props=NIGHT_PROPS + [sign([-18.0, -12.6, 0.0], 0)],
     sfx=[["stinger", 0.0, 0.5]],
     shots=[cam(0.0, [-18.0, -6.5, 4.8], [-18.0, -12.6, 4.8], 40, "push", 0.4)])
beat(LINES[47], set="maple_street", look="street_night",
     place={"mayor": [0.0, 4.0, 180], "max": [0.0, -8.0, 0]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "mayor", "do": "face", "face": "neutral", "at": 0.0}],
     props=NIGHT_PROPS,
     sfx=[["horror_hit", "w3", 0.5]],
     shots=[cam(0.0, [-6.0, -22.0, 6.0], [0.0, 3.0, 4.0], 52, "push", 0.25),
            cam("w8", [3.0, -3.0, 2.0], [0.0, 4.0, 5.4], 50, "push", 0.25)])
beat(LINES[48], set="maple_street", look="street_night",
     place={"mayor": [0.0, -2.0, 180], "max": [0.0, -8.0, 0]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "mayor", "do": "walk", "to": [0.0, -4.0], "at": 0.0},
         {"who": "mayor", "do": "pose", "pose": {"head.nod": 22}, "at": "w3"}],
     props=NIGHT_PROPS,
     shots=[cam(0.0, [7.0, -12.0, 6.0], [0.0, -4.5, 4.0], 52, "push", 0.25)])
beat(LINES[49], set="maple_street", look="street_night",
     place={"mayor": [0.0, -4.0, 180], "max": [0.0, -8.0, 0]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0}],
     props=NIGHT_PROPS,
     shots=[front(0.0, [0.0, -4.0], 180, 7.0, 5.4, ang=25, fov=46, move="push", amount=0.25)])
beat(LINES[50], set="maple_street", look="street_night",
     place={"mayor": [0.0, -4.0, 180], "max": [0.0, -8.0, 0]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "max", "do": "face", "face": "worried", "at": 0.0}],
     props=NIGHT_PROPS,
     shots=[front(0.0, [0.0, -8.0], 0, 4.4, 5.0, ang=-20, fov=44)])
beat(LINES[51], set="maple_street", look="street_night",
     place={"mayor": [0.0, -4.0, 180], "max": [0.0, -8.0, 0]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "mayor", "do": "face", "face": "white_eyes", "at": "w5"},
         {"who": "mayor", "do": "morph", "glow": 1.0, "dur": 0.8, "at": "w5"}],
     props=NIGHT_PROPS,
     sfx=[["eyes_open", "w5", 0.7], ["drone", 0.0, 0.5]],
     shots=[cam(0.0, [8.0, -6.0, 4.6], [0.0, -6.0, 4.4], 50, "push", 0.2),
            front("w4", [0.0, -4.0], 180, 5.0, 5.4, ang=-20, fov=44, move="push", amount=0.35)])
beat(LINES[52], set="maple_street", look="street_night",
     place=dict({"max": [0.0, -8.0, 0]}, **{c: [p[0], p[1], 180 if p[1] > -8 else 0] for c, p in STREET_C.items()}),
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0}]
        + [{"who": c, "do": "turn", "yaw": math.degrees(math.atan2(-(0.0 - p[0]), (-8.0 - p[1]))) % 360,
            "at": "w3+%.1f" % (0.12 * i)} for i, (c, p) in enumerate(STREET_C.items())],
     props=NIGHT_PROPS,
     sfx=[["shriek_crowd", "w4", 0.5], ["whoosh_deep", "w3", 0.5]],
     shots=[cam(0.0, [0.0, -20.0, 12.0], [0.0, 2.0, 3.0], 60, "push", 0.3)])
beat(LINES[53], set="maple_street", look="street_night",
     place=dict({"max": [0.0, -8.0, 0]}, **{c: [p[0], p[1], math.degrees(math.atan2(-(0.0 - p[0]), (-8.0 - p[1]))) % 360]
                                             for c, p in STREET_C.items()}),
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0}, {"who": "max", "do": "face", "face": "terror", "at": 0.0}]
        + [{"who": c, "do": "run", "to": closer(c), "at": "w5+%.1f" % (0.1 * i)}
           for i, (c, p) in enumerate(STREET_C.items())],
     props=NIGHT_PROPS,
     sfx=[["shriek_crowd", "w5", 0.7], ["step_concrete_4", "w6", 0.5]],
     shots=[cam(0.0, [-3.0, -21.0, 7.0], [0.0, 2.0, 3.0], 58, "push", 0.25, shake=["w6", "w8+0.4", 0.8])])
beat(LINES[54], set="maple_street", look="street_night",
     place={"max": [90.0, -2.0, 90], "c1": [104.0, -1.0, 90], "c4": [108.0, 2.0, 90], "c2": [112.0, -4.0, 90]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "max", "do": "run", "to": [30.0, -2.0], "at": 0.0}]
        + [{"who": c, "do": "run", "to": [40.0 + 6 * i, -2.0 + (i - 1) * 2.5], "at": 0.3 * i} for i, c in
           enumerate(("c1", "c4", "c2"))]
        + [{"who": c, "do": "pose", "pose": CREEP, "at": 0.0} for c in ("c1", "c4", "c2")],
     sfx=[["heartbeat_1", 0.0, 0.7], ["step_concrete_1", 0.2, 0.5], ["growl", "w8", 0.5]],
     shots=[on(0.0, "max", size=0.36, height="chest", az=35, follow=True),
            cam("w8", [26.0, 6.0, 4.0], [50.0, -2.0, 4.0], 52, "hold")])
beat(LINES[55], set="maple_street", look="street_night",
     place={"max": [-40.0, -2.0, -90], "c3": [-24.0, 0.0, -90], "c5": [-20.0, -4.0, -90], "c6": [-16.0, 2.0, -90]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "max", "do": "run", "to": [-100.0, -2.0], "at": 0.0}]
        + [{"who": c, "do": "run", "to": [-84.0 + 5 * i, -2.0 + (i - 1) * 2.5], "at": 0.2 * i}
           for i, c in enumerate(("c3", "c5", "c6"))]
        + [{"who": c, "do": "pose", "pose": CREEP, "at": 0.0} for c in ("c3", "c5", "c6")],
     sfx=[["shriek_crowd", "w3", 0.5], ["heartbeat_0", 0.0, 0.6]],
     shots=[cam(0.0, [-50.0, 12.0, 6.0], [-30.0, -2.0, 4.0], 55, "push", 0.2),
            on("w7", "c3", size=0.38, height="chest", az=40, follow=True)])

# ================================================================ THE EDGE OF TOWN (136.8 s - end)
EDGE_C = {"c1": [-6.0, -40.0, 0], "c3": [4.0, -44.0, 0], "c4": [10.0, -38.0, 0], "c6": [-12.0, -46.0, 0]}
beat(LINES[56], set="town_edge", look="dawn_gold",
     place={"max": [0.0, -34.0, 0]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "max", "do": "run", "to": [0.0, -4.0], "at": 0.0}],
     sfx=[["step_grass_2", 0.1, 0.5], ["swell", 0.0, 0.4]],
     shots=[cam(0.0, [12.0, -14.0, 5.0], [2.0, -30.0, 4.0], 55, "pull", 0.15)])
beat(LINES[57], set="town_edge", look="dawn_gold",
     place={"max": [0.0, -4.0, 180]},
     do=[{"who": "max", "do": "hold", "item": "puppy_held", "at": 0.0},
         {"who": "max", "do": "pose", "pose": "hold_forward", "at": 0.0},
         {"who": "max", "do": "turn", "yaw": 180, "at": 0.0}],
     props=[prop("dog_pack", [0.0, 18.0, 0.0], 180, name="dogs", opts={"n": 150, "w": 60, "d": 34})],
     sfx=[["pack_barks", "w2", 0.6], ["riser", 0.0, 0.3]],
     shots=[cam(0.0, [6.0, -16.0, 3.0], [0.0, 10.0, 3.0], 55, "push", 0.25),
            cam("w4", [-30.0, -20.0, 32.0], [0.0, 14.0, 0.0], 55, "push", 0.2)])
beat(LINES[58], set="town_edge", look="dawn_gold",
     place={"max": [0.0, -4.0, 0]},
     do=[{"who": "max", "do": "face", "face": "shock", "at": 0.0}, {"who": "max", "do": "pose", "pose": "think", "at": "w2"}],
     props=[prop("dog_pack", [0.0, 18.0, 0.0], 180, name="dogs", opts={"n": 150, "w": 60, "d": 34}),
            lucky([2.2, -2.5, 0.0], 20, anim={"tilt": [["w1", 22]]})],
     shots=[front(0.0, [0.0, -4.0], 0, 7.5, 5.0, ang=20, fov=48, move="push", amount=0.25)])
beat(LINES[59], set="town_edge", look="dawn_gold",
     place={"max": [0.0, -4.0, 0]},
     props=[prop("dog_pack", [0.0, 18.0, 0.0], 180, name="dogs", opts={"n": 150, "w": 60, "d": 34}),
            lucky([2.2, -2.5, 0.0], 20, anim={"sit": [[0.0, 2.0]]})],
     sfx=[["pack_barks", 0.2, 0.4]],
     shots=[cam(0.0, [3.0, 0.5, 1.6], [0.0, 16.0, 1.8], 48, "push", 0.25)])
beat(LINES[60], set="town_edge", look="dawn_gold",
     place={"max": [0.0, -4.0, 0]},
     do=[{"who": "max", "do": "pose", "pose": CROUCH, "face": "happy", "at": 0.0}],
     props=[prop("dog_pack", [0.0, 18.0, 0.0], 180, name="dogs", opts={"n": 150, "w": 60, "d": 34}),
            lucky([1.4, -1.6, 0.0], 160, anim={"jump": [[0.2, 0.9, 0.45]], "tilt": [["w4", 18]]})],
     sfx=[["whimper", 0.3, 0.3], ["bark_0", "w4", 0.5]],
     shots=[cam(0.0, [-9.0, 8.0, 4.0], [0.5, -3.0, 2.5], 52, "push", 0.25)])
beat(LINES[61], set="town_edge", look="dawn_gold",
     place=dict({"max": [0.0, -4.0, 180]}, **EDGE_C),
     do=[{"who": "max", "do": "pose", "pose": "rest", "face": "happy", "at": 0.0},
         {"who": "max", "do": "turn", "yaw": 180, "at": 0.0}]
        + [{"who": c, "do": "pose", "pose": CREEP, "at": 0.0} for c in EDGE_C]
        + [{"who": c, "do": "shock", "at": "w5+%.1f" % (0.2 * i)} for i, c in enumerate(EDGE_C)]
        + [{"who": c, "do": "turn", "yaw": 180, "at": "w7+%.1f" % (0.15 * i)} for i, c in enumerate(EDGE_C)]
        + [{"who": c, "do": "run", "to": [p[0] * 1.2, -110.0], "at": "w8+%.1f" % (0.2 * i)} for i, (c, p) in
           enumerate(EDGE_C.items())],
     props=[prop("dog_pack", [0.0, 18.0, 0.0], 180, name="dogs", opts={"n": 150, "w": 60, "d": 34},
                 path=[["w2", 0.0, 18.0, 180], ["w8+6.0", 0.0, -60.0, 180]]),
            lucky([2.2, -2.5, 0.0], 180, anim={"bark": ["w3", "w8+1.2"], "trot": [["w4", "w8+1.0"]]},
                  path=[["w4", 2.2, -2.5, 180], ["w8+1.0", 2.6, -12.0, 180]])],
     sfx=[["pack_barks", "w2", 0.8], ["pack_barks", "w8+1.0", 0.7], ["shriek_crowd", "w7", 0.6], ["swell", "w5", 0.5]],
     shots=[cam(0.0, [-4.0, 10.0, 3.0], [0.0, -30.0, 4.0], 58, "push", 0.2),
            cam("w6", [14.0, 26.0, 18.0], [0.0, -40.0, 2.0], 55, "push", 0.25),
            cam("w8+0.6", [-3.0, 6.0, 2.2], [0.0, -60.0, 6.0], 55, "push", 0.2),
            cam("w8+3.2", [8.0, -8.0, 4.0], [0.0, -4.0, 3.5], 50, "push", 0.2),
            cam("w8+5.6", [-20.0, 30.0, 40.0], [0.0, -60.0, 0.0], 55, "push", 0.3),
            cam("w8+8.4", [6.0, 10.0, 6.0], [0.0, -30.0, 5.0], 52, "pull", 0.3)])

plan = {"fps": 30, "captions": "phrases", "tail": 10.0,
        "music_db": 10.5,        # brief: the signature track "slightly louder than before" (Episode 005: 12 dB under) "highlight": ["Lucky", "mayor", "pets", "creature"],
        "structure": {"hook": [0, 4], "conflict": [5, 27], "revelation": [28, 42], "twist": [43, 55],
                      "resolution": [56, 61]},
        "cast": CAST, "beats": B}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
print("wrote %d beats -> %s" % (len(B), os.path.join(CLIP, "plan.json")))
