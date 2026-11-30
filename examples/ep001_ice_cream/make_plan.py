"""Episode 001 staging: writes bounce/clips/ep001_ice_cream/plan.json from the storyboard (STORYBOARD.md).

    python examples/ep001_ice_cream/make_plan.py

One beat per narration sentence (two sentences are split where the place changes). Coordinates (studs):
maple_street / pine_street: road along x (|y| < 9), far houses' fronts at y = -36 (Jake's house x = 0, Oliver's
x = -36), lamps on the far sidewalk at x = +-18; actors stay on the road or the lawns (the sidewalks are raised).
The present-day truck parks at (14, -2) yaw -90: serving window (11.5, -7.2), the driver inside (11.5, -4.4) on the
truck floor ("raised" 2.6), Jake at the window (11.5, -8.4), the menu (5.4, -7.0), the freezer's front at x = -1.4,
the speaker horn at (18.5, -2, 12.4). Bedrooms: bedroom_kit maps the street into the room (to_room).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLIP = os.path.join(ROOT, "bounce", "clips", "ep001_ice_cream")
T = json.load(open(os.path.join(CLIP, "timings.json")))
LINES = [ln["text"] for ln in T["lines"]]

FLAVOURS = ["VANILLA", "CHOCOLATE", "STRAWBERRY", "MINT", "COOKIE", "BANANA", "CHERRY"]
TRUCK_NOW = [14.0, -2.0, 0.0]                      # present day, by Jake's house, under the lamp at x = 18
WIN = [11.5, -7.2]
DRIVER_IN = [11.5, -4.4, 180]
JAKE_AT_WIN = [11.5, -8.4, 0]
MENU = [5.4, -7.0]
FREEZER = [-1.4, -2.0]
TRUCK_ROOM_JAKE = [-14.0, -42.0, -10.7]            # the same truck seen from Jake's bedroom
TRUCK_ROOM_OLIVER = [-24.0, -42.0, -10.7]


def truck(pos=None, yaw=-90, lit=True, menu=None, jake=False, anim=None, name="truck", path=None, show=None,
          hide=None):
    p = {"prop": "icecream_truck", "name": name, "pos": list(pos or TRUCK_NOW), "yaw": yaw,
         "opts": {"lit": lit, "jake": jake}}
    if menu is not None:
        p["opts"]["menu"] = menu
    if anim:
        p["anim"] = anim
    if path:
        p["path"] = path
    if show is not None:
        p["show"] = show
    if hide is not None:
        p["hide"] = hide
    return p


def cam(at, pos, target, fov=45, move="hold", amount=None, punch=None):
    s = {"at": at, "cam": list(pos), "target": list(target), "fov": fov, "move": move}
    if amount is not None:
        s["amount"] = amount
    if punch:
        s["punch"] = punch
    return s


def on(at, who, size="medium", height="chest", az=0, **kw):
    s = {"at": at, "on": who, "size": size, "height": height, "az": az}
    s.update(kw)
    return s


FB = {"grade": "flashback"}
B = []


def beat(text, **kw):
    kw["text"] = text
    kw.setdefault("life", [0, 0])
    B.append(kw)


# ============================================================ A. The rule (present day, sunset)
beat(LINES[0], set="maple_street", look="dusk", life=[0, 2],
     place={"kid": [6.0, 4.0, 90], "gran": [12.0, 6.5, 90]},
     props=[truck([-70.0, -2.0, 0.0], yaw=-90, lit=True, menu=FLAVOURS),
            {"prop": "rule_sign", "name": "sign", "pos": [-4.0, 15.6, 0.0], "yaw": 180, "opts": {"rusty": True, "lawn": True}}],
     do=[{"who": "kid", "do": "run", "to": [-14.0, 3.0], "at": 0.0},
         {"who": "gran", "do": "run", "to": [-9.6, 4.6], "at": "w2"},
         {"who": "kid", "do": "turn", "yaw": -20, "at": "w6"},
         {"who": "gran", "do": "turn", "yaw": 55, "at": "w6"},
         {"who": "gran", "do": "pose", "pose": "hold_forward", "face": "angry", "at": "w6+0.15"},
         {"who": "kid", "do": "face", "face": "shock", "at": "w6+0.1"}],
     shots=[on(0.0, "kid", "medium", "chest", 35, follow=True, amount=0.2),
            cam("w5", [-12.0, 13.5, 4.6], [-12.4, 3.3, 3.6], fov=42)],
     sfx=[["melody_far", 0.0, 0.35, 4.2], ["whoosh", "w5", 0.3]])

beat(LINES[1], set="maple_street", look="dusk", life=[0, 0],
     place={"k1": [-7.0, -4.0, 0], "k2": [-2.0, -3.0, 0]},
     props=[{"prop": "rule_sign", "name": "sign", "pos": [-4.0, 15.6, 0.0], "yaw": 180, "opts": {"rusty": True}}],
     do=[{"who": "k1", "do": "hold", "item": "cone", "until": "w3", "at": 0.0},
         {"who": "k2", "do": "hold", "item": "cone", "until": "w3", "at": 0.0},
         {"who": "k1", "do": "face", "face": "worried", "at": "w1"},
         {"who": "k1", "do": "run", "to": [-9.0, 17.0], "at": "w3"},
         {"who": "k2", "do": "run", "to": [-1.0, 17.5], "at": "w3+0.15"}],
     shots=[cam(0.0, [-4.0, 7.0, 6.6], [-4.0, 15.6, 6.4], fov=34, move="push", amount=0.25),
            cam("w3", [6.0, 26.0, 5.0], [-4.5, 8.0, 3.4], fov=46)],
     sfx=[["metal_0", 0.1, 0.3], ["door_close", "w5", 0.5]])

beat(LINES[2], set="maple_street", look="dusk", life=[0, 0],
     props=[{"prop": "paper", "name": "newspaper", "pos": [6.0, 3.0, 0.0], "opts": {"image": "newspaper_old"},
             "path": [[0.0, 14.0, 6.0, 30, 3.2, 70], ["w2", 9.0, 4.0, 200, 2.0, 200], ["w4", 6.0, 3.0, 360, 0.0, 360]]}],
     shots=[cam(0.0, [2.0, 12.0, 3.5], [10.0, 4.5, 1.8], fov=48),
            cam("w4", [6.0, 4.6, 4.6], [6.0, 2.85, 0.1], fov=40, move="push", amount=0.18)],
     sfx=[["wind", 0.0, 0.5, 2.6], ["newspaper_flap", 0.0, 0.6], ["swell", "w5", 0.35]])

# ============================================================ B. The truck (twenty years ago)
beat(LINES[3], set="maple_street", look="day", life=[0, 2], **FB,
     place={"t1": [-10.0, -16.5, 0], "t2": [-5.0, -16.8, -10]},
     props=[truck([-120.0, -2.0, 0.0], yaw=-90, lit=False, menu=FLAVOURS,
                  path=[[0.0, -120.0, -2.0, -90], ["w9", -52.0, -2.0, -90], ["w12+0.4", -40.0, -2.0, -90]])],
     do=[{"who": "t1", "do": "turn", "yaw": 45, "at": "w8"}, {"who": "t2", "do": "turn", "yaw": 40, "at": "w8+0.2"},
         {"who": "t1", "do": "face", "face": "worried", "at": "w9"}],
     shots=[cam(0.0, [30.0, 10.0, 6.0], [-30.0, -2.0, 4.0], fov=40),
            cam("w7", [-6.0, 8.0, 4.6], [-7.5, -16.6, 3.6], fov=40)],
     sfx=[["engine_drive", 0.0, 0.5, 4.0], ["melody_truck", "w4", 0.32, 7.0]])

beat(LINES[4], set="maple_street", look="day", life=[0, 1], **FB,
     place={"n1": [-12.0, 16.5, -60], "n2": [-8.5, 16.5, 60]},
     props=[truck([-12.0, -2.0, 0.0], yaw=-90, lit=False, menu=FLAVOURS)],
     do=[{"who": "n1", "do": "pose", "pose": "shrug", "at": "w2"},
         {"who": "n2", "do": "pose", "pose": "shrug", "at": "w6"},
         {"who": "n2", "do": "face", "face": "worried", "at": "w1"}],
     shots=[cam(0.0, [-10.25, 27.0, 5.0], [-10.25, 16.5, 3.8], fov=40),
            cam("w5", [-4.0, -14.0, 7.0], [-14.0, -6.5, 7.0], fov=40, move="push", amount=0.15)],
     sfx=[["crowd_murmur", 0.0, 0.25, 2.6]])

# sentence 5 split: the clock in Oliver's room (11 PM), then the truck gliding down the dark street
beat("Every night, at exactly 11 PM,", set="oliver_bedroom", look="street_night", **FB,
     props=[{"prop": "bedside_clock", "name": "clock", "pos": [-4.2, -6.9, 2.5], "anim": {"flip": ["w4"]}}],
     shots=[cam(0.0, [-4.2, -3.6, 3.3], [-4.2, -6.9, 2.8], fov=34, move="push", amount=0.2)],
     sfx=[["clock_tick", 0.0, 0.4], ["clock_tick", "w2", 0.4], ["clock_flip", "w4", 0.6], ["clock_bell", "w4+0.1", 0.35]])
beat("it drove through the streets, playing the same strange melody.", set="maple_street", look="street_night", **FB,
     props=[truck([-60.0, -2.0, 0.0], yaw=-90, lit=True, menu=FLAVOURS,
                  path=[[0.0, -60.0, -2.0, -90], ["w9+0.8", 20.0, -2.0, -90]])],
     shots=[cam(0.0, [-8.0, 14.0, 4.0], [-30.0, -2.0, 4.0], fov=50),
            cam("w5", [20.0, 10.0, 5.0], [0.0, -2.0, 5.0], fov=44)],
     sfx=[["engine_drive", 0.0, 0.45, 4.8], ["melody_truck", 0.0, 0.45, 5.0]])

beat(LINES[6], set="maple_street", look="dusk", life=[0, 0], **FB,
     place={"driver": [2.5, 0.5, 0], "q1": [2.5, 4.8, 180], "q2": [2.5, 6.6, 180], "q3": [3.0, 8.3, 170]},
     raised={"driver": 2.6},
     props=[truck([0.0, -2.0, 0.0], yaw=90, lit=True, menu=FLAVOURS)],
     do=[{"who": "driver", "do": "hold", "item": "cone", "at": "w2"},
         {"who": "q1", "do": "face", "face": "happy", "at": 0.0}],
     shots=[cam(0.0, [7.4, 6.6, 4.5], [2.2, 2.85, 4.3], fov=32, move="push", amount=0.2),
            cam("w3", [5.2, 11.0, 4.8], [2.5, 0.5, 6.0], fov=42)],
     sfx=[["melody_truck", 0.0, 0.25, 1.9], ["ui_pop", "w5", 0.2]])

# ============================================================ C. Oliver
beat(LINES[7], set="oliver_bedroom", look="street_night", **FB,
     place={"oliver": [-1.0, -5.8, 180]},
     props=[truck(TRUCK_ROOM_OLIVER, yaw=90, lit=True, menu=FLAVOURS)],
     do=[{"who": "oliver", "do": "hide", "at": "w6"}],
     shots=[cam(0.0, [3.0, 1.0, 6.4], [-8.0, -40.0, -6.0], fov=38),
            cam("w6", [2.0, 14.0, 6.5], [-6.0, -3.5, 2.8], fov=52, move="push", amount=0.15)],
     sfx=[["melody_far", 0.0, 0.4, 2.4], ["wind", "w6", 0.45, 1.5]])

beat(LINES[8], set="maple_street", look="day", life=[0, 0], **FB,
     place={"o_mom": [-33.5, -25.5, -150], "o_dad": [-30.0, -26.0, 165]},
     props=[{"prop": "cone", "name": "cone", "pos": [-31.0, -29.5, 0.0], "opts": {"melted": True}}],
     do=[{"who": "o_mom", "do": "face", "face": "shock", "at": "w2"},
         {"who": "o_mom", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": "w7"},
         {"who": "o_dad", "do": "face", "face": "worried", "at": "w3"}],
     shots=[cam(0.0, [-26.0, -31.0, 4.6], [-32.0, -25.8, 4.0], fov=44),
            cam("w4", [-28.4, -28.2, 1.5], [-31.0, -29.5, 0.5], fov=36, move="push", amount=0.2),
            cam("w8", [-39.0, -20.5, 3.0], [-36.0, -36.0, 14.0], fov=44)],
     not_shown={"bedroom": "outside his bedroom window: the window is in the last shot, seen from the garden"},
     sfx=[["gasp", "w2", 0.6]])

beat(LINES[9], set="maple_street", look="day", life=[0, 0], **FB,
     place={"officer": [-10.0, 3.0, 90], "cop2": [6.0, -20.0, 30], "cop3": [24.0, 20.0, 200]},
     props=[{"prop": "police_car", "name": "police car", "pos": [-24.0, 4.0, 0.0], "opts": {"night": False}},
            {"prop": "police_car", "name": "police car 2", "pos": [30.0, -4.0, 0.0], "yaw": 180, "opts": {"night": False}},
            {"prop": "poster", "name": "poster", "pos": [-18.0, -10.3, 3.0], "opts": {"image": "missing_oliver"}}],
     do=[{"who": "officer", "do": "walk", "to": [-2.0, 3.0], "at": 0.0},
         {"who": "cop2", "do": "walk", "to": [10.0, -24.0], "at": 0.2}],
     shots=[cam(0.0, [60.0, 150.0, 120.0], [0.0, -6.0, 0.0], fov=46),
            cam("w6", [-18.0, -4.2, 4.3], [-18.0, -10.3, 4.2], fov=34, move="push", amount=0.15)],
     sfx=[["radio", 0.2, 0.4], ["siren_far", 0.0, 0.3, 2.7]])

POSTERS = [{"prop": "poster", "name": "poster oliver", "pos": [18.3, -35.8, 3.5], "opts": {"image": "missing_oliver"}},
           {"prop": "poster", "name": "poster mia", "pos": [20.3, -35.8, 3.5], "opts": {"image": "missing_mia"}},
           {"prop": "poster", "name": "poster lucas", "pos": [19.3, -35.8, 0.8], "opts": {"image": "missing_lucas"}}]
beat(LINES[10], set="maple_street", look="day", life=[0, 0], **FB,
     props=[POSTERS[0], dict(POSTERS[1], show="w4")],
     flashes=[["w0", 0.5, "#ffffff"], ["w1", 0.5, "#0b1030"], ["w2", 0.5, "#ffffff"]],
     shots=[cam(0.0, [19.3, -27.0, 3.6], [19.3, -35.8, 3.4], fov=50, move="push", amount=0.12)],
     sfx=[["clock_tick", 0.0, 0.4], ["clock_tick", "w1", 0.4], ["clock_tick", "w2", 0.4], ["staple", "w4", 0.8]])

beat(LINES[11], set="maple_street", look="day", life=[0, 0], **FB,
     props=[POSTERS[0], POSTERS[1], dict(POSTERS[2], show="w1")],
     shots=[cam(0.0, [19.3, -27.6, 3.4], [19.3, -35.8, 3.2], fov=50, move="hold", punch="w1")],
     sfx=[["staple", "w1", 0.9], ["hit_soft", "w1", 0.6]])

beat(LINES[12], set="police_station", look="room_night", **FB,
     seated={"officer": "desk_chair"},
     props=[{"prop": "cassette", "name": "cassette recorder", "pos": [1.0, -6.4, 3.0]}],
     do=[{"who": "officer", "do": "look", "turn": 25, "nod": -14, "at": "w3"},
         {"who": "officer", "do": "face", "face": "worried", "at": "w4"}],
     shots=[cam(0.0, [-1.0, 10.0, 6.0], [-1.0, -9.0, 5.6], fov=46, move="push", amount=0.35)],
     sfx=[["radio", 0.3, 0.2], ["clock_tick", "w2", 0.3], ["clock_tick", "w5", 0.3]])

beat(LINES[13], set="police_station", look="room_night", **FB,
     seated={"officer": "desk_chair"},
     props=[{"prop": "cassette", "name": "cassette recorder", "pos": [1.0, -6.4, 3.0], "anim": {"spin": [[0.0, 3.6]]}}],
     do=[{"who": "officer", "do": "face", "face": "worried", "at": "w4"}],
     shots=[cam(0.0, [1.0, -3.6, 4.6], [1.0, -6.4, 3.2], fov=36, move="push", amount=0.15),
            cam("w4", [-1.0, -6.6, 6.6], [-1.0, -11.7, 6.9], fov=42),
            on("w7", "officer", "close", "chest", 10, top_y=0.5)],
     sfx=[["ui_toggle", 0.0, 0.5], ["melody_tape_1", 0.1, 0.45, 1.2], ["melody_tape_2", "w3", 0.45, 1.1],
          ["melody_tape_3", "w6", 0.5, 1.5]])

# ============================================================ D. The raid
RAID_TRUCK = [0.0, -2.0, 0.0]
CARS = [{"prop": "police_car", "name": "police car", "pos": [-26.0, 4.0, 0.0], "path": [[0.0, -70.0, 4.0, 0], ["w4", -26.0, 4.0, 0]]},
        {"prop": "police_car", "name": "police car 2", "pos": [28.0, -3.0, 0.0], "yaw": 180,
         "path": [[0.0, 70.0, -3.0, 180], ["w4+0.2", 28.0, -3.0, 180]]},
        {"prop": "police_car", "name": "police car 3", "pos": [-9.0, 7.2, 0.0], "yaw": 15}]
beat(LINES[14], set="maple_street", look="street_night", **FB,
     props=[truck(RAID_TRUCK, lit=True, menu=FLAVOURS)] + CARS,
     shots=[on(0.0, ["prop:truck", "prop:police car", "prop:police car 2"], "wide", "high", 20, amount=0.15),
            cam("w4", [-12.0, 24.0, 2.0], [0.0, -2.0, 4.5], fov=56)],
     sfx=[["siren", 0.0, 0.55, 2.4], ["tyre_screech", "w3", 0.6], ["car_door", "w5", 0.6], ["car_door", "w5+0.3", 0.5]])

CARS_PARKED = [{"prop": c["prop"], "name": c["name"], "pos": c["pos"], "yaw": c.get("yaw", 0)} for c in CARS]
beat(LINES[15], set="maple_street", look="street_night", **FB,
     place={"officer": [8.6, 5.2, 180], "cop2": [5.0, 7.0, 200]},
     props=[truck(RAID_TRUCK, lit=True, menu=FLAVOURS, anim={"door": [["w2", 0], ["w3", 80]]})] + CARS_PARKED,
     do=[{"who": "officer", "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": "officer", "do": "face", "face": "shock", "at": "w6"}],
     shots=[cam(0.0, [11.4, 10.6, 6.6], [7.4, 2.0, 5.4], fov=48),
            cam("w4", [10.2, 7.2, 6.8], [6.0, -1.0, 6.0], fov=46, move="push", amount=0.2)],
     sfx=[["door_open", "w2", 0.7], ["stinger", "w6", 0.3]])

beat(LINES[16], set="maple_street", look="street_night", **FB,
     not_shown={"running": "the engine is running: dashboard lights on, the idling engine heard"},
     place={"officer": [8.6, 5.2, 170]},
     props=[truck(RAID_TRUCK, lit=True, menu=FLAVOURS, anim={"door": [[0.0, 80]]})] + CARS_PARKED,
     do=[{"who": "officer", "do": "hold", "item": "flashlight", "at": 0.0}],
     shots=[cam(0.0, [7.2, 2.6, 6.6], [10.0, -0.6, 5.7], fov=44, move="push", amount=0.15)],
     sfx=[["engine_idle", 0.0, 0.7, 1.6]])

beat(LINES[17], set="maple_street", look="street_night", **FB,
     place={"officer": [-19.0, 0.5, -70], "cop2": [-19.5, -4.5, -100]},
     props=[truck(RAID_TRUCK, lit=True, menu=FLAVOURS, anim={"freezer_shake": [["w3", "w5+0.6"]]})] + CARS_PARKED,
     do=[{"who": "officer", "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": "cop2", "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": "officer", "do": "face", "face": "shock", "at": "w4"},
         {"who": "cop2", "do": "backwards", "dist": 2.0, "dur": 0.6, "at": "w4"}],
     shots=[on(0.0, "prop:truck", "medium", "chest", -60),
            cam("w3", [-21.5, -7.6, 4.6], [-15.4, -2.0, 4.4], fov=42, move="push", amount=0.2)],
     sfx=[["freezer_rattle", "w3", 0.7], ["heartbeat", "w4", 0.5], ["frost_crackle", "w3", 0.35]])

beat(LINES[18], set="maple_street", look="street_night", **FB,
     not_shown={"crying": "heard, not seen: muffled crying from inside the freezer"},
     place={"officer": [-17.6, 1.0, -117]},
     props=[truck(RAID_TRUCK, lit=True, menu=FLAVOURS)] + CARS_PARKED,
     do=[{"who": "officer", "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": "officer", "do": "look", "turn": 15, "nod": 8, "at": "w0"},
         {"who": "officer", "do": "face", "face": "worried", "at": "w2"},
         {"who": "officer", "do": "backwards", "dist": 1.6, "dur": 0.5, "at": "w5"},
         {"who": "officer", "do": "face", "face": "shock", "at": "w5"}],
     shots=[cam(0.0, [-15.0, 3.0, 4.9], [-17.6, 1.0, 4.4], fov=38, move="push", amount=0.15)],
     sfx=[["cry_muffled", "w1", 0.5], ["heartbeat", "w3", 0.5]])

beat(LINES[19], set="maple_street", look="street_night", **FB,
     place={"officer": [-19.0, 2.5, 0], "cop2": [-23.5, 0.5, 20]},
     props=[truck(RAID_TRUCK, lit=True, menu=FLAVOURS)] + CARS_PARKED,
     lights=[["w5", "off", 0.14, "right"]],
     do=[{"who": "officer", "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": "cop2", "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": "officer", "do": "look", "turn": -30, "at": "w6"}, {"who": "cop2", "do": "shock", "at": "w7"}],
     shots=[cam(0.0, [60.0, 6.0, 6.0], [-30.0, -2.0, 5.0], fov=44),
            cam("w6", [-14.0, 12.0, 5.0], [-21.0, 1.5, 4.0], fov=44)],
     sfx=[["buzz", "w3", 0.3], ["lamp_off", "w5", 0.5], ["lamp_off", "w5+0.3", 0.45], ["lamp_off", "w6", 0.5],
          ["lamp_off", "w7", 0.55], ["heartbeat", "w7", 0.5]])

beat(LINES[20], set="maple_street", look="street_night", **FB, lamps="off",
     place={"officer": [-19.0, 2.5, -80], "cop2": [-23.5, 0.5, -60]},
     props=[{"prop": "frost_marks", "name": "frost", "pos": [0.0, -2.0, 0.0]}] + CARS_PARKED,
     lights=[["w3", "on", 0.1, "all"]],
     do=[{"who": "officer", "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": "officer", "do": "face", "face": "shock", "at": "w6"},
         {"who": "cop2", "do": "face", "face": "shock", "at": "w7"}],
     shots=[cam(0.0, [-30.0, 14.0, 7.5], [2.0, -2.0, 1.5], fov=50)],
     sfx=[["lamp_on", "w3", 0.5], ["wind", "w5", 0.4, 2.0]])

# ============================================================ E. Emma
beat(LINES[21], set="maple_street", look="fog_dawn", **FB,
     place={"emma": [70.0, 0.5, 90]},
     do=[{"who": "emma", "do": "walk", "to": [46.0, 0.5], "at": 0.0},
         {"who": "emma", "do": "face", "face": "blank", "at": 0.0}],
     shots=[cam(0.0, [24.0, 1.0, 3.6], [52.0, 0.5, 2.8], fov=28)],
     sfx=[["wind", 0.0, 0.5, 2.0]])

beat(LINES[22], set="maple_street", look="fog_dawn", **FB,
     place={"emma": [46.0, 0.5, 90]},
     do=[{"who": "emma", "do": "face", "face": "blank", "at": 0.0}],
     shots=[on(0.0, "emma", "close", "chest", 0, top_y=0.45, amount=0.15)])

beat(LINES[23], set="police_station", look="room", **FB,
     place={"officer": [13.4, 1.4, 60], "nurse": [4.6, 1.2, -60]},
     seated={"emma": "emma_chair"},
     do=[{"who": "emma", "do": "face", "face": "blank", "at": 0.0},
         {"who": "officer", "do": "pose", "pose": "shrug", "at": "w1"},
         {"who": "nurse", "do": "face", "face": "worried", "at": "w3"}],
     flashes=[["w3", 0.35, "#fff1d6"], ["w5", 0.35, "#fff1d6"]],
     shots=[cam(0.0, [4.0, 14.0, 6.0], [9.0, 0.5, 3.4], fov=44)],
     sfx=[["clock_tick", 0.0, 0.4], ["clock_tick", "w2", 0.4], ["clock_tick", "w4", 0.4], ["clock_tick", "w6", 0.4]])

beat(LINES[24], set="police_station", look="room", **FB,
     place={"officer": [13.2, 1.6, 75]},
     seated={"emma": "emma_chair"},
     do=[{"who": "emma", "do": "face", "face": "blank", "at": 0.0},
         {"who": "emma", "do": "look", "turn": -32, "at": "w5"},
         {"who": "emma", "do": "face", "face": "worried", "at": "w8"},
         {"who": "officer", "do": "face", "face": "worried", "at": "w6"}],
     shots=[cam(0.0, [12.0, 8.6, 4.6], [9.6, 0.6, 3.4], fov=42),
            cam("w7", [10.8, 5.2, 4.7], [9.0, 0.6, 4.0], fov=34)],
     sfx=[["heartbeat", "w5", 0.45], ["drone", "w7", 0.3, 2.0]])

beat(LINES[25], set="police_station", look="room", **FB,
     place={"officer": [13.2, 1.6, 75]},
     seated={"emma": "emma_chair"},
     props=[{"prop": "paper", "name": "crayon drawing", "pos": [9.0, 2.0, 2.78], "opts": {"image": "crayon_drawing", "w": 2.0},
             "path": [[0.0, 9.0, 2.0, 0, 2.78], ["w2", 9.0, 3.4, 0, 2.78]]}],
     do=[{"who": "emma", "do": "face", "face": "blank", "at": 0.0}],
     shots=[cam(0.0, [9.0, 5.6, 7.4], [9.0, 3.0, 2.8], fov=40, move="push", amount=0.2)],
     sfx=[["paper_rustle", 0.0, 0.5], ["drone", "w1", 0.45, 1.6], ["stinger", "w3", 0.25]])

# ============================================================ F. The rule
CROWD = {"c1": [-6.0, 4.0, 180], "c2": [-2.0, 5.0, 180], "c3": [3.0, 4.5, 180], "c4": [7.0, 5.0, 180],
         "c5": [-4.0, 8.0, 180], "c6": [1.0, 8.5, 180], "c7": [5.0, 9.0, 180], "c8": [-8.0, 8.5, 170]}
beat(LINES[26], set="town_hall", look="day", **FB,
     place=dict({"mayor": [0.0, -7.4, 0]}, **CROWD),
     props=[{"prop": "podium", "name": "podium", "pos": [0.0, -5.5, 0.0]}],
     do=[{"who": "mayor", "do": "pose", "pose": "point", "at": "w5"}],
     shots=[cam(0.0, [3.0, 4.0, 2.2], [0.0, -7.2, 5.2], fov=40, move="push", amount=0.15),
            cam("w6", [0.0, -12.0, 7.0], [0.0, 6.0, 3.5], fov=55)],
     sfx=[["crowd_murmur", 0.0, 0.3, 2.6], ["mic_feedback", "w3", 0.25]])

beat(LINES[27], set="town_hall", look="day", **FB,
     place=dict({"mayor": [0.0, -7.4, 0]}, **CROWD),
     props=[{"prop": "podium", "name": "podium", "pos": [0.0, -5.5, 0.0]},
            {"prop": "banner", "name": "banner", "pos": [0.0, -12.0, 2.4], "anim": {"unroll": [[0.0, "w2"]]}}],
     do=[{"who": "c3", "do": "face", "face": "shock", "at": "w5"}],
     shots=[cam(0.0, [0.0, 10.0, 6.0], [0.0, -12.0, 8.0], fov=44, move="push", amount=0.15),
            cam("w5", [0.0, -12.0, 7.0], [0.0, 6.0, 3.5], fov=55)],
     sfx=[["whoosh", 0.0, 0.4], ["crowd_murmur", "w4", 0.35, 2.0]])

SIGNS = [{"prop": "rule_sign", "name": "sign", "pos": [-20.0, -19.0, 0.0], "opts": {"lawn": True}},
         {"prop": "rule_sign", "name": "sign 2", "pos": [-50.0, -19.5, 0.0], "opts": {"lawn": True}},
         {"prop": "rule_sign", "name": "sign 3", "pos": [-40.0, 19.0, 0.0], "yaw": 180, "opts": {"lawn": True}}]
beat(LINES[28], set="maple_street", look="day", life=[0, 1], **FB,
     props=[dict(SIGNS[0], show="w1"), dict(SIGNS[1], show="w2"), dict(SIGNS[2], show="w3"),
            {"prop": "rule_sign", "name": "big sign", "pos": [-4.0, 15.6, 0.0], "yaw": 180, "show": "w4"}],
     shots=[cam(0.0, [-20.0, -12.0, 3.0], [-20.0, -19.0, 2.6], fov=40),
            cam("w2", [-50.0, -12.5, 3.0], [-50.0, -19.5, 2.6], fov=40),
            on("w3", "prop:sign 3", "medium", "chest", 0),
            cam("w4", [-4.0, 6.0, 6.5], [-4.0, 15.6, 6.4], fov=36)],
     sfx=[["hammer", "w1", 0.6], ["hammer", "w2", 0.6], ["hammer", "w3", 0.6], ["hammer", "w4", 0.7]])

beat(LINES[29], set="maple_street", look="street_night", life=[0, 0], **FB,
     place={"p1": [-6.0, -16.0, 180], "k1": [-2.0, -15.5, 180], "p2": [30.0, -16.0, 180]},
     do=[{"who": "p1", "do": "walk", "to": [-2.0, -28.5], "at": 0.0},
         {"who": "k1", "do": "run", "to": [2.6, -28.0], "at": 0.1},
         {"who": "p2", "do": "walk", "to": [36.0, -28.5], "at": 0.3},
         {"who": "p1", "do": "hide", "at": "w5"}, {"who": "k1", "do": "hide", "at": "w5"},
         {"who": "p2", "do": "hide", "at": "w7"}],
     shots=[cam(0.0, [6.0, 10.0, 8.0], [6.0, -30.0, 5.0], fov=50)],
     sfx=[["door_close", "w2", 0.6], ["lock_click", "w2+0.4", 0.7], ["window_shut", "w5", 0.5],
          ["lock_click", "w6", 0.7]])

beat(LINES[30], set="maple_street", look="dusk", life=[0, 0],
     props=[{"prop": "rule_sign", "name": "sign", "pos": [-4.0, 15.6, 0.0], "yaw": 180, "hide": "w3"},
            {"prop": "rule_sign", "name": "rusty sign", "pos": [-4.0, 15.6, 0.0], "yaw": 180, "opts": {"rusty": True},
             "show": "w3"}],
     flashes=[["w1", 0.4, "#ffffff"], ["w3", 0.6, "#ffffff"], ["w5", 0.4, "#ffffff"]],
     shots=[cam(0.0, [-4.0, 5.0, 5.0], [-4.0, 15.6, 6.0], fov=40, move="push", amount=0.2)],
     sfx=[["clock_tick", 0.0, 0.4], ["clock_tick", 0.25, 0.4], ["clock_tick", 0.5, 0.45], ["clock_tick", 0.75, 0.45],
          ["clock_tick", 1.0, 0.5], ["clock_tick", 1.2, 0.5], ["whoosh", "w3", 0.5]])

beat(LINES[31], set="maple_street", look="dusk", life=[0, 1],
     place={"jake": [-18.0, 6.0, -90]},
     props=[{"prop": "rule_sign", "name": "rusty sign", "pos": [-4.0, 15.6, 0.0], "yaw": 180, "opts": {"rusty": True}}],
     do=[{"who": "jake", "do": "walk", "to": [8.0, 6.0], "at": 0.0},
         {"who": "jake", "do": "face", "face": "smug", "at": "w4"}],
     shots=[on(0.0, "jake", "medium", "chest", 40, follow=True)],
     sfx=[["bike_tick", 0.0, 0.3]])

# ============================================================ G. Jake (present day)
beat(LINES[32], set="jake_bedroom", look="street_night",
     place={"jake": [-7.9, -3.0, 0]},
     props=[{"prop": "bedside_clock", "name": "clock", "pos": [-4.2, -6.9, 2.5], "anim": {"flip": ["w2"]}}],
     do=[{"who": "jake", "do": "lie", "x": -7.9, "y": -3.2, "z": 3.25, "yaw": 0, "at": 0.0},
         {"who": "jake", "do": "face", "face": "worried", "at": "w3"}],
     shots=[cam(0.0, [-7.9, -4.6, 8.6], [-7.9, -5.9, 3.6], fov=40, move="push", amount=0.15),
            cam("w2", [-4.2, -4.4, 3.2], [-4.2, -6.9, 2.8], fov=30),
            cam("w5", [-7.6, -4.2, 8.0], [-7.9, -5.9, 3.6], fov=34)],
     sfx=[["clock_flip", "w2", 0.6], ["melody_far", "w4", 0.35, 9.0]])

beat(LINES[33], set="jake_bedroom", look="street_night",
     place={"jake": [-1.2, -5.8, 190]},
     props=[truck(TRUCK_ROOM_JAKE, yaw=90, lit=True, menu=FLAVOURS)],
     do=[{"who": "jake", "do": "look", "nod": 12, "at": "w5"}],
     shots=[cam(0.0, [0.6, -17.0, 5.2], [-1.2, -5.8, 4.6], fov=38),
            cam("w4", [3.2, 0.5, 7.4], [-12.0, -42.0, -5.0], fov=36, move="push", amount=0.15)],
     sfx=[["melody_truck", "w5", 0.3, 4.0]])

beat("Jake grabbed five dollars", set="jake_bedroom", look="street_night",
     place={"jake": [7.6, -4.4, 180]},
     props=[{"prop": "piggy_bank", "name": "piggy bank", "pos": [6.2, -6.6, 3.03]},
            {"prop": "poster", "name": "newspaper", "pos": [8.6, -7.75, 4.6], "opts": {"image": "newspaper_old", "w": 1.5, "h": 2.0}}],
     do=[{"who": "jake", "do": "hold", "item": "money", "at": "w1"}],
     shots=[cam(0.0, [3.0, -5.2, 5.4], [7.4, -5.8, 4.0], fov=46)],
     sfx=[["metal_1", "w1", 0.3], ["money_flutter", "w1+0.1", 0.3]])
beat("and went outside.", set="maple_street", look="street_night",
     place={"jake": [0.0, -29.0, 0]},
     props=[truck(lit=True, menu=FLAVOURS)],
     do=[{"who": "jake", "do": "walk", "to": [5.0, -8.6], "at": 0.0},
         {"who": "jake", "do": "hold", "item": "money", "at": 0.0}],
     shots=[cam(0.0, [-6.0, -4.0, 6.0], [1.0, -24.0, 3.0], fov=46)],
     sfx=[["door_close", 0.0, 0.3]])

beat(LINES[35], set="maple_street", look="street_night",
     place={"jake": JAKE_AT_WIN, "driver": DRIVER_IN},
     raised={"driver": 2.6},
     props=[truck(lit=True, menu=FLAVOURS),
            {"prop": "paper", "name": "newspaper", "pos": [30.0, 7.0, 0.0], "opts": {"image": "newspaper_old"}}],
     do=[{"who": "jake", "do": "hold", "item": "money", "at": 0.0}],
     shots=[cam(0.0, [4.0, -9.2, 4.8], [11.0, -6.4, 5.8], fov=46),
            cam("w6", [30.0, 8.4, 4.2], [30.0, 6.3, 0.1], fov=36, move="push", amount=0.25),
            cam("w9+0.2", [11.5, -9.0, 7.2], [11.5, -4.4, 7.4], fov=38)],
     sfx=[["melody_truck", 0.0, 0.3, 7.6], ["paper_rustle", "w6", 0.5], ["stinger", "w9", 0.35]])

beat(LINES[36], set="maple_street", look="street_night",
     place={"jake": JAKE_AT_WIN, "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True, menu=FLAVOURS)],
     do=[{"who": "driver", "do": "face", "face": "neutral", "at": 0.0}],
     shots=[cam(0.0, [11.5, -9.6, 7.0], [11.5, -4.4, 7.4], fov=34, move="push", amount=0.15)])

beat(LINES[37], set="maple_street", look="street_night",
     place={"jake": JAKE_AT_WIN, "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True, menu=FLAVOURS)],
     do=[{"who": "jake", "do": "hold", "item": "money", "at": 0.0},
         {"who": "jake", "do": "pose", "pose": "hold_forward", "at": "w2"},
         {"who": "driver", "do": "face", "face": "creepy_smile1", "at": "w7"}],
     shots=[cam(0.0, [4.2, -9.4, 4.8], [11.0, -6.4, 5.8], fov=46),
            cam("w6", [11.5, -9.4, 6.8], [11.5, -4.4, 7.4], fov=34, move="push", amount=0.15)],
     sfx=[["heartbeat", "w7", 0.3]])

beat(LINES[38], set="maple_street", look="street_night",
     place={"jake": JAKE_AT_WIN, "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True, menu=FLAVOURS)],
     do=[{"who": "driver", "do": "face", "face": "creepy_smile1", "at": 0.0},
         {"who": "driver", "do": "look", "nod": 10, "at": "w1"}],
     shots=[cam(0.0, [11.5, -9.8, 6.6], [11.5, -4.4, 7.4], fov=36, move="push", amount=0.3)],
     sfx=[["heartbeat", 0.0, 0.35], ["heartbeat", "w4", 0.38]])

beat(LINES[39], set="maple_street", look="street_night",
     place={"jake": [11.5, -8.4, -40], "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True, menu=FLAVOURS)],
     do=[{"who": "jake", "do": "face", "face": "shock", "at": 0.0}, {"who": "jake", "do": "freeze", "at": "w1"}],
     shots=[cam(0.0, [17.4, -7.4, 4.8], [11.5, -8.4, 4.7], fov=24, punch="w1")],
     sfx=[["heartbeat", 0.0, 0.45], ["stinger", "w1", 0.25]])

beat(LINES[40], set="maple_street", look="street_night",
     place={"jake": [11.5, -8.4, -40], "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True, menu=FLAVOURS)],
     do=[{"who": "jake", "do": "face", "face": "worried", "at": 0.0}],
     shots=[cam(0.0, [17.6, -7.4, 4.7], [11.5, -8.4, 4.7], fov=28, move="push", amount=0.12)],
     sfx=[["breathing", 0.0, 0.35, 1.8]])

beat(LINES[41], set="maple_street", look="street_night",
     place={"jake": [11.5, -8.4, 0], "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True)],
     do=[{"who": "jake", "do": "face", "face": "worried", "at": 0.0},
         {"who": "jake", "do": "turn", "yaw": 40, "at": "w2"},
         {"who": "jake", "do": "look", "nod": -10, "at": "w2"}],
     shots=[cam(0.0, [5.6, -7.4, 4.7], [11.5, -8.4, 4.7], fov=28)],
     sfx=[["breathing", 0.0, 0.3, 1.5]])

beat(LINES[42], set="maple_street", look="street_night",
     place={"jake": JAKE_AT_WIN, "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True)],
     shots=[cam(0.0, [5.4, -13.5, 7.0], [5.4, -7.0, 6.8], fov=34, move="push", amount=0.3),
            cam("w6", [5.4, -11.6, 6.8], [5.4, -7.0, 6.6], fov=30, move="push", amount=0.2)],
     sfx=[["drone", "w1", 0.4, 3.0]])

beat(LINES[43], set="maple_street", look="street_night",
     place={"driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True)],
     shots=[cam(0.0, [5.4, -11.2, 8.8], [5.4, -7.0, 8.75], fov=26, move="push", amount=0.2)],
     sfx=[["drone", 0.0, 0.4, 1.9], ["hit_soft_light", "w0", 0.3]])

beat(LINES[44], set="maple_street", look="street_night",
     place={"driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True, anim={"jake": [["w4", "w8"]]})],
     shots=[cam(0.0, [5.4, -11.4, 5.0], [5.4, -7.0, 4.9], fov=28, move="push", amount=0.2)],
     sfx=[["ui_scratch", "w4", 0.5], ["ui_scratch", "w5+0.2", 0.5], ["ui_scratch", "w6+0.2", 0.5], ["ui_scratch", "w7+0.3", 0.5],
          ["drone", 0.0, 0.4, 2.5]])

beat(LINES[45], set="maple_street", look="street_night",
     place={"jake": [3.0, -8.4, 60], "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True, jake=True, anim={"lid_jump": ["w2", "w2+0.45", "w2+0.9"]})],
     do=[{"who": "jake", "do": "shock", "at": "w2"}],
     shots=[cam(0.0, [-8.0, -6.5, 4.6], [-1.4, -2.0, 4.6], fov=40),
            on("w4", "jake", "close", "chest", 20)],
     sfx=[["knock3", "w2", 0.8]])

beat(LINES[46], set="maple_street", look="street_night",
     place={"jake": [-3.6, -3.2, -90]},
     props=[truck(lit=True, jake=True)],
     do=[{"who": "jake", "do": "face", "face": "worried", "at": 0.0},
         {"who": "jake", "do": "look", "turn": -15, "nod": 10, "at": "w1"}],
     shots=[cam(0.0, [-5.0, 1.8, 5.2], [-2.0, -3.0, 4.2], fov=42, move="push", amount=0.2)],
     sfx=[["frost_crackle", 0.0, 0.3]])

beat(LINES[47], set="maple_street", look="street_night",
     props=[truck(lit=True, jake=True, anim={"show": [["w1", "handprint", 1]]})],
     shots=[cam(0.0, [-5.6, -3.6, 3.8], [-1.4, -3.6, 3.6], fov=30, move="push", amount=0.2)],
     sfx=[["whisper", 0.0, 0.55], ["frost_crackle", "w1", 0.4]])

# ============================================================ the transformation
beat(LINES[48], set="maple_street", look="street_night",
     place={"jake": JAKE_AT_WIN, "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True, jake=True)],
     do=[{"who": "driver", "do": "face", "face": "creepy_smile1", "at": 0.0},
         {"who": "driver", "do": "face", "face": "creepy_smile2", "at": "w3"},
         {"who": "driver", "do": "face", "face": "creepy_smile3", "at": "w6"}],
     shots=[cam(0.0, [11.5, -9.8, 7.0], [11.5, -4.4, 7.4], fov=34, move="push", amount=0.35)],
     sfx=[["stretch_creak", "w2", 0.5], ["growl", "w5", 0.35]])

beat(LINES[49], set="maple_street", look="street_night",
     place={"jake": JAKE_AT_WIN, "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True, jake=True)],
     do=[{"who": "driver", "do": "face", "face": "creepy_smile3", "at": 0.0},
         {"who": "driver", "do": "pose", "pose": "hold_forward", "keep": True, "at": 0.0},
         {"who": "driver", "do": "morph", "arms": 1.9, "dur": 0.9, "at": "w1"}],
     shots=[cam(0.0, [18.5, -9.0, 5.0], [11.5, -7.5, 6.2], fov=44)],
     sfx=[["bone_crack", "w1", 0.6], ["growl", "w2", 0.4]])

beat(LINES[50], set="maple_street", look="street_night",
     place={"jake": JAKE_AT_WIN, "driver": DRIVER_IN}, raised={"driver": 2.6},
     props=[truck(lit=True, jake=True)],
     do=[{"who": "driver", "do": "face", "face": "creepy_smile3", "at": 0.0},
         {"who": "driver", "do": "morph", "arms": 1.9, "dur": 0.01, "at": 0.0},
         {"who": "driver", "do": "pose", "pose": "hold_forward", "keep": True, "at": 0.0},
         {"who": "driver", "do": "face", "face": "white_eyes", "at": "w2"},
         {"who": "driver", "do": "morph", "glow": 1.0, "dur": 0.25, "at": "w2"}],
     shots=[cam(0.0, [11.5, -8.6, 7.6], [11.5, -4.4, 7.6], fov=26, move="push", amount=0.2)],
     sfx=[["buzz", "w2", 0.45], ["growl", "w2", 0.4]])

beat(LINES[51], set="maple_street", look="street_night",
     place={"jake": [13.2, -8.6, 90], "driver": DRIVER_IN, "monster": [8.2, -8.0, 180]},
     raised={"driver": 2.6},
     props=[truck(lit=True, jake=True)],
     lights=[["w2", "off", 0.03, "all"], ["w3+0.2", "on", 0.03, "all"]],
     flashes=[["w3", 0.5, "#dfe8ff"]],
     do=[{"who": "driver", "do": "face", "face": "white_eyes", "at": 0.0},
         {"who": "driver", "do": "pose", "pose": "hold_forward", "keep": True, "at": 0.0},
         {"who": "driver", "do": "morph", "arms": 1.9, "glow": 1.0, "dur": 0.01, "at": 0.0},
         {"who": "driver", "do": "hide", "at": "w3"},
         {"who": "monster", "do": "show", "at": "w3"},
         {"who": "monster", "do": "face", "face": "white_eyes", "at": 0.0},
         {"who": "monster", "do": "morph", "glow": 1.0, "dur": 0.01, "at": 0.0},
         {"who": "monster", "do": "pose", "pose": "hold_forward", "keep": True, "at": "w5"},
         {"who": "jake", "do": "face", "face": "terror", "at": "w4"}],
     shots=[cam(0.0, [10.5, -15.0, 2.0], [11.0, -6.8, 6.4], fov=52),
            cam("w4", [8.2, -14.8, 1.1], [8.2, -8.0, 7.4], fov=54)],
     sfx=[["transform", "w1", 0.7], ["roar", "w5", 0.7]])

# ============================================================ H. Escape
beat(LINES[52], set="maple_street", look="street_night",
     place={"jake": [13.2, -8.6, 90], "monster": [8.2, -8.0, 180]},
     props=[truck(lit=True, jake=True),
            {"prop": "money", "name": "money", "pos": [12.8, -9.0, 3.2], "path": [[0.0, 12.8, -9.0, 0, 3.2, 0],
                                                                              ["w3", 13.2, -8.7, 70, 0.12, 0]]}],
     do=[{"who": "jake", "do": "face", "face": "terror", "at": 0.0},
         {"who": "monster", "do": "face", "face": "white_eyes", "at": 0.0},
         {"who": "monster", "do": "morph", "glow": 1.0, "dur": 0.01, "at": 0.0},
         {"who": "monster", "do": "pose", "pose": "hold_forward", "keep": True, "at": 0.0},
         {"who": "jake", "do": "run", "to": [1.0, -28.5], "at": "w4"}],
     shots=[cam(0.0, [16.4, -9.0, 3.0], [13.0, -8.8, 1.5], fov=44),
            cam("w4", [-2.0, -22.0, 4.2], [8.0, -12.0, 3.6], fov=52)],
     not_shown={"home": "he runs to his own house (it fills the background of the run)"},
     sfx=[["money_flutter", "w1", 0.5], ["breathing", "w4", 0.4, 2.0], ["growl", "w4", 0.3]])

beat(LINES[53], set="jake_bedroom", look="street_night",
     place={"jake": [9.0, 6.0, 90]},
     do=[{"who": "jake", "do": "face", "face": "terror", "at": 0.0},
         {"who": "jake", "do": "run", "to": [0.8, -5.6], "at": "w2"},
         {"who": "jake", "do": "run", "to": [-4.0, -1.6], "at": "w7"},
         {"who": "jake", "do": "lie", "x": -7.9, "y": -3.0, "z": 0.0, "yaw": 0, "at": "w9"}],
     shots=[cam(0.0, [6.0, 10.0, 5.0], [10.5, 7.0, 4.0], fov=40),
            cam("w4", [3.0, 2.0, 5.0], [0.0, -8.0, 4.6], fov=46),
            cam("w8", [-3.4, -1.2, 0.9], [-7.9, -3.4, 0.6], fov=56)],
     sfx=[["door_close", 0.0, 0.7], ["lock_click", "w1", 0.7], ["lock_click", "w2+0.2", 0.6],
          ["window_shut", "w5", 0.7], ["bodyfall", "w9", 0.4], ["breathing", "w9", 0.4, 2.5]])

UNDER = cam(0.0, [-3.2, -4.8, 0.9], [-7.6, -5.0, 0.6], fov=50)
beat(LINES[54], set="jake_bedroom", look="street_night",
     place={"jake": [-7.9, -3.0, 0]},
     do=[{"who": "jake", "do": "lie", "x": -7.9, "y": -3.0, "z": 0.0, "yaw": 0, "at": 0.0},
         {"who": "jake", "do": "look", "turn": -80, "at": 0.5},
         {"who": "jake", "do": "face", "face": "terror", "at": 0.0}],
     shots=[dict(UNDER, move="push", amount=0.15)],
     sfx=[["melody_far", 0.0, 0.3, 0.9], ["breathing", 0.0, 0.35, 1.9]])

beat(LINES[55], set="jake_bedroom", look="street_night",
     place={"jake": [-7.9, -3.0, 0]},
     do=[{"who": "jake", "do": "lie", "x": -7.9, "y": -3.0, "z": 0.0, "yaw": 0, "at": 0.0},
         {"who": "jake", "do": "look", "turn": -80, "at": 0.5},
         {"who": "jake", "do": "face", "face": "neutral", "at": "w1"}],
     shots=[UNDER],
     sfx=[["breath_out", 0.0, 0.5]])

beat(LINES[56], set="jake_bedroom", look="street_night",
     place={"jake": [-7.9, -3.0, 0]},
     do=[{"who": "jake", "do": "lie", "x": -7.9, "y": -3.0, "z": 0.0, "yaw": 0, "at": 0.0},
         {"who": "jake", "do": "look", "turn": -80, "at": 0.5},
         {"who": "jake", "do": "face", "face": "worried", "at": "w3"}],
     shots=[UNDER, cam("w5", [-5.0, -2.0, 4.6], [-7.9, -6.35, 3.6], fov=40, move="push", amount=0.3)],
     sfx=[["melody_muffled", "w4", 0.55, 5.0]])

beat(LINES[57], set="jake_bedroom", look="street_night",
     props=[{"prop": "music_note", "name": "note", "pos": [-6.6, -6.2, 3.5], "opts": {"kid": "jake", "glow": 2.0}, "scale": 0.5,
             "path": [[0.0, -6.6, -6.2, 0, 3.5], ["w4+0.4", -6.4, -6.0, 0, 4.2]]}],
     shots=[cam(0.0, [-5.0, -3.6, 5.2], [-6.6, -6.2, 3.7], fov=30, move="push", amount=0.3)])

# ============================================================ I. Morning
beat(LINES[58], set="jake_bedroom", look="day",
     place={"jake_mom": [9.8, 7.5, 90]},
     do=[{"who": "jake_mom", "do": "walk", "to": [5.0, 4.0], "at": "w1"},
         {"who": "jake_mom", "do": "face", "face": "worried", "at": "w6"}],
     shots=[cam(0.0, [9.6, 11.5, 6.0], [-3.0, -3.0, 3.0], fov=56),
            cam("w6", [0.4, -1.2, 5.2], [5.0, 4.0, 4.4], fov=42)],
     sfx=[["door_open", 0.0, 0.6], ["bird", "w2", 0.3], ["wind", "w6", 0.35, 1.5]])

beat(LINES[59], set="jake_bedroom", look="day",
     place={"jake_mom": [-4.0, -1.0, 140]},
     props=[{"prop": "cone", "name": "ice cream cone", "pos": [-7.4, -6.3, 3.75], "opts": {"melted": True}}],
     do=[{"who": "jake_mom", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": "w8"}],
     shots=[cam(0.0, [-5.6, -3.4, 5.2], [-7.4, -6.3, 4.1], fov=30, move="push", amount=0.2),
            on("w8", "jake_mom", "close", "chest", -30)],
     sfx=[["gasp", "w8", 0.6]])

# ============================================================ J. Revelation
beat(LINES[60], set="maple_street", look="street_night",
     props=[truck([-70.0, -2.0, 0.0], lit=True, jake=True, path=[[0.0, -70.0, -2.0, -90], ["w4+0.6", -10.0, -2.0, -90]])],
     shots=[cam(0.0, [30.0, 12.0, 5.0], [-30.0, -2.0, 4.0], fov=44)],
     sfx=[["engine_drive", 0.0, 0.45, 1.6], ["melody_jake", 0.2, 0.45, 11.5]])

beat(LINES[61], set="maple_street", look="street_night",
     place={"n1": [-26.0, -18.0, 0], "n2": [6.0, -19.0, 0], "n3": [-40.0, 18.0, 180]},
     props=[truck([-10.0, -2.0, 0.0], lit=True, jake=True, path=[[0.0, -10.0, -2.0, -90], ["w8", 20.0, -2.0, -90]])],
     do=[{"who": "n1", "do": "face", "face": "worried", "at": "w2"}, {"who": "n2", "do": "shock", "at": "w7"},
         {"who": "n3", "do": "face", "face": "shock", "at": "w5"}],
     shots=[cam(0.0, [-28.0, -17.0, 4.5], [0.0, -1.0, 4.5], fov=48), on("w5", "n2", "medium", "chest", 10)])

beat(LINES[62], set="jake_bedroom", look="street_night",
     place={"jake_mom": [0.0, -6.0, 180]},
     do=[{"who": "jake_mom", "do": "face", "face": "sad", "at": 0.0}],
     shots=[cam(0.0, [0.0, -17.0, 4.8], [0.0, -6.0, 4.4], fov=36, move="push", amount=0.15)])

beat(LINES[63], set="maple_street", look="street_night", life=[0, 0],
     place={"officer_old": [-15.6, -7.6, 20], "r1": [-8.0, -6.0, 200], "r2": [-4.0, 5.0, 160], "r3": [-12.0, 4.0, 190]},
     props=[{"prop": "poster", "name": "poster jake", "pos": [-18.0, -10.3, 3.0], "opts": {"image": "missing_jake"}},
            {"prop": "poster", "name": "poster old", "pos": [-18.0, -10.3, 5.7], "opts": {"image": "missing_oliver_old"}}],
     do=[{"who": "r1", "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": "r2", "do": "hold", "item": "flashlight", "at": 0.0},
         {"who": "officer_old", "do": "face", "face": "sad", "at": "w3"}],
     shots=[cam(0.0, [-2.0, 9.0, 5.5], [-12.0, -9.0, 4.0], fov=50),
            cam("w3", [-14.0, 2.0, 5.0], [-16.6, -9.5, 4.6], fov=40, move="push", amount=0.15)],
     sfx=[["crowd_murmur", 0.0, 0.25, 2.0]])

beat(LINES[64], set="maple_street", look="street_night",
     props=[truck(lit=True, jake=True, anim={"sign_off": ["w4"]})],
     shots=[cam(0.0, [2.0, -24.0, 6.5], [14.0, -2.0, 6.0], fov=46),
            cam("w3", [11.5, -14.5, 4.6], [11.5, -6.9, 4.3], fov=40, move="push", amount=0.2)],
     sfx=[["sign_off", "w4", 0.6]])

beat(LINES[65], set="maple_street", look="street_night",
     props=[truck(lit=True, jake=True)],
     shots=[cam(0.0, [5.4, -13.8, 7.0], [5.4, -7.0, 6.8], fov=36, move="push", amount=0.25)],
     sfx=[["drone", 0.0, 0.45, 1.6]])

NOTE = lambda kid, x0, z0, x1, z1, t1: {"prop": "music_note", "name": "note", "pos": [x0, -2.0, z0],  # noqa: E731
                                         "opts": {"kid": kid}, "path": [[0.0, x0, -2.0, 0, z0], [t1, x1, -2.0, 0, z1]]}
beat(LINES[66], set="maple_street", look="street_night",
     props=[truck(lit=True, jake=True), NOTE("oliver", 19.5, 12.0, 30.0, 22.0, "w9+0.3"),
            NOTE("mia", 19.5, 12.0, 27.0, 18.0, "w9+0.3"), NOTE("lucas", 19.5, 12.4, 24.0, 15.0, "w9+0.3"),
            NOTE("jake", 19.5, 12.2, 22.0, 13.4, "w9+0.3")],
     shots=[cam(0.0, [26.0, 12.0, 11.0], [21.0, -2.0, 14.0], fov=48, move="push", amount=0.2),
            cam("w5", [34.0, 6.0, 14.0], [25.0, -2.0, 17.0], fov=44, move="push", amount=0.15)],
     sfx=[["melody_voices", 0.0, 0.55, 7.2]])

# ============================================================ K. Ending
beat(LINES[67], set="pine_street", look="street_night",
     not_shown={"spotted": "spotted = seen: the truck is seen from above in the new neighbourhood"},
     props=[truck([-40.0, -2.0, 0.0], lit=True, jake=True, path=[[0.0, -40.0, -2.0, -90], ["w8+0.4", 20.0, -2.0, -90]])],
     shots=[cam(0.0, [-40.0, 140.0, 110.0], [10.0, -10.0, 0.0], fov=50, move="push", amount=0.15)],
     sfx=[["melody_voices_far", 0.0, 0.45, 3.4]])

beat(LINES[68], set="pine_street", look="street_night",
     shots=[cam(0.0, [6.0, -10.0, 5.8], [8.0, -35.7, 5.8], fov=36, move="push", amount=0.35)],
     sfx=[["melody_far", 0.0, 0.35, 1.2]])

beat(LINES[69], set="window_room", look="street_night",
     props=[truck([60.0, -42.0, -1.2], yaw=90, lit=True, jake=True,
                  path=[[0.0, 60.0, -42.0, 90, -1.2], ["w7", 2.0, -42.0, 90, -1.2]])],
     shots=[cam(0.0, [-4.2, 4.0, 5.2], [1.0, -30.0, 2.0], fov=46, move="push", amount=0.2)],
     sfx=[["engine_drive", 0.0, 0.4, 1.8], ["engine_idle", "w7", 0.4, 1.0], ["melody_truck", 0.0, 0.4, 2.2]])

beat(LINES[70], set="window_room", look="street_night",
     place={"monster": [0.0, -11.6, 0]}, raised={"monster": -1.2},
     props=[truck([2.0, -42.0, -1.2], yaw=90, lit=True, jake=True)],
     do=[{"who": "monster", "do": "show", "at": "w1"},
         {"who": "monster", "do": "face", "face": "white_eyes", "at": 0.0},
         {"who": "monster", "do": "morph", "glow": 1.0, "dur": 0.01, "at": 0.0}],
     shots=[cam(0.0, [0.0, 2.6, 4.9], [0.0, -11.0, 5.6], fov=46, move="push", amount=0.35)],
     sfx=[["swell", 0.0, 0.5], ["horror_hit", "w1", 0.9]])

PLAN = {
    "title": "Never Buy Ice Cream After Sunset",
    "episode": "DanBloxStory Episode 001",
    "fps": 30,
    "captions": "reference",
    "grade": "cinematic",
    "ambience": True,
    "tail": 1.5,
    "structure": {"hook": 0, "conflict": 8, "revelation": 26, "twist": 57, "resolution": 64, "ending": 72},
    "highlight": ["rule", "sunset", "free", "oliver", "melody", "strange", "nobody", "running", "shaking", "gone",
                  "emma", "human", "jake", "smiled", "froze", "names", "top", "bottom", "white", "monster", "safe",
                  "pillow", "empty", "voice", "children", "yours", "outside"],
    "cast": {"jake": "remy", "oliver": "oliver", "emma": "emma", "driver": "driver", "monster": "driver_monster",
             "officer": "officer", "officer_old": "officer_old", "cop2": "officer2", "cop3": "officer3",
             "mayor": "mayor", "jake_mom": "rosa", "o_mom": "mom", "o_dad": "dad", "kid": "ben", "gran": "grandma",
             "k1": "zoe", "k2": "kai", "t1": "theo", "t2": "mia", "n1": "gary", "n2": "teacher", "n3": "nora",
             "q1": "ivy", "q2": "jax", "q3": "dex", "nurse": "lunchlady", "p1": "doctor", "p2": "pizza_guy",
             "r1": "gary", "r2": "teacher", "r3": "skye", "c1": "gary", "c2": "teacher", "c3": "nora",
             "c4": "doctor", "c5": "pizza_guy", "c6": "kai", "c7": "zoe", "c8": "grandma",
             "_milo": "milo", "_lily": "lily"},
    "beats": B,
}

if __name__ == "__main__":
    json.dump(PLAN, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
    words = " ".join(b["text"] for b in B).split()
    print(len(B), "beats;", len(words), "words (narration has %d)" % len(T["words"]))
