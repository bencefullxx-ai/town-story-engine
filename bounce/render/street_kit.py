"""Street kit: Roblox-style suburban houses, switchable street lamps and blocky cars (DanBloxStory, 2026-11-30).

Used by setlib/maple_street.py (Episode 001's neighbourhood), the town aerial and any future street set.

    house(B, x, y, facing, style, rng, night)   one house; facing +1 = front toward +y (the camera side)
    street_lamp(x, y, facing, idx, night)        a cobra-head lamp; at night a real light + glowing head, tagged
                                                 "switch_lamp" so the "lights" effect can turn it off / on
    car(x, y, yaw, color, kind="sedan")          a blocky car ("police": white/black with a light bar)

Lamps: objects carry custom properties switch_lamp=1, lamp_x (x position), lamp_on (energy / strength at night).
"""
import math

import bpy

import sets as S
from sets import Batch, mat, emit_mat

_M = {}


def m(name, color, rough=0.6, emit=0.0, spec=0.35):
    """cached material (one per colour) so a street of houses stays light."""
    key = (name, color, rough, emit, spec)
    if key not in _M:
        _M[key] = mat("%s_%s" % (name, color.strip("#")), color, rough, emit, spec)
    return _M[key]


def em(name, color, strength):
    key = ("em", name, color, strength)
    if key not in _M:
        _M[key] = emit_mat("%s_%s" % (name, color.strip("#")), color, strength)
    return _M[key]


SIDING = ["#f4a6b8", "#9ad1f5", "#f7d774", "#a8e6a3", "#c9b6f2", "#f6b98a", "#f2f2ec", "#8fd3c7"]
ROOFS = ["#4d4a57", "#6b3f35", "#3e4f6b", "#5c5c5c", "#7a4b3a"]
DOORS = ["#b3322f", "#2f5fb3", "#2f8f5b", "#6b3f2a", "#f2c230"]


def shade(hexc, k):
    """a darker (k < 1) or lighter (k > 1) version of a colour."""
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v * k))) for v in (r, g, b))


def _roof_x(name, x, yc, z, w, d, pitch_deg, material, overhang=1.0):
    """gable roof with the ridge along x (slopes face +-y): two slabs + two triangular ends."""
    p = math.radians(pitch_deg)
    rise = d / 2 * math.tan(p)
    slab = d / 2 / math.cos(p) + overhang
    for side in (-1, 1):
        r = S.box(name, (x, yc + side * (d / 4 + 0.15), z + rise / 2 + 0.3), (w + 2 * overhang, slab, 0.55),
                  material, bevel=0)
        r.rotation_euler[0] = -side * p
    for xx in (x - w / 2 + 0.02, x + w / 2 - 0.02):
        me = bpy.data.meshes.new(name + "_end")
        me.from_pydata([(xx, yc - d / 2, z), (xx, yc + d / 2, z), (xx, yc, z + rise)], [], [(0, 1, 2)])
        me.materials.append(material)
        S._link(bpy.data.objects.new(name + "_end", me))
    return rise


def window(B, x, y, z, w, h, facing, trim, glass, shutter=None):
    """a framed window in the wall plane y (facing +1: the glass faces +y)."""
    f = facing
    B.box((x, y + f * 0.12, z), (w + 0.7, 0.25, h + 0.7), trim)
    B.box((x, y + f * 0.26, z), (w, 0.08, h), glass)
    B.box((x, y + f * 0.32, z), (0.22, 0.1, h), trim)                  # muntins
    B.box((x, y + f * 0.32, z), (w, 0.1, 0.22), trim)
    B.box((x, y + f * 0.35, z - h / 2 - 0.45), (w + 1.1, 0.6, 0.3), trim)   # sill
    if shutter is not None:
        for sx in (-1, 1):
            B.box((x + sx * (w / 2 + 0.95), y + f * 0.2, z), (1.1, 0.2, h + 0.4), shutter)


def house(B, x, y, facing, style, rng, night, lit_share=0.65, tag=None):
    """A two-storey (or bungalow) house whose front wall is at y, facing +y (facing=1) or -y (-1).
    style: dict(siding, roof, door, storeys, garage(-1/0/1 side), w, d). Returns dict of anchor points."""
    f = facing
    w, d = style.get("w", 26.0), style.get("d", 22.0)
    storeys = style.get("storeys", 2)
    fh = 9.5                                                      # floor height (a Roblox kid is ~5 studs)
    h = fh * storeys
    yc = y - f * d / 2
    siding = m("siding", style["siding"], 0.75)
    trim = m("trim", "#fbfaf6", 0.55)
    found = m("foundation", "#9a958f", 0.9)
    roof = m("roof", style["roof"], 0.85)
    door = m("door", style["door"], 0.55)
    shutter = m("shutter", style.get("shutter", "#3f4a5c"), 0.6)
    dark_glass = m("glass_day", "#7fb2d6", 0.08, emit=0.08, spec=0.9) if not night else m("glass_dark", "#1a2238", 0.1, spec=0.9)
    lit_glass = em("glass_lit", "#ffcf7a", 3.2) if night else dark_glass
    B.box((x, yc, 0.6), (w + 0.6, d + 0.6, 1.2), found)
    B.box((x, yc, 1.2 + h / 2), (w, d, h), siding)
    for k in range(1, int(h / 1.6)):                             # siding boards: thin shadow lines
        B.box((x, y + f * 0.03, 1.2 + k * 1.6), (w + 0.02, 0.06, 0.12), m("siding_line", shade(style["siding"], 0.86), 0.8))
    for cx in (x - w / 2, x + w / 2):                            # corner boards
        B.box((cx, y - f * 0.2, 1.2 + h / 2), (0.6, 0.6, h), trim)
    # front: door in the middle, windows either side, upstairs windows
    door_x = x + style.get("door_dx", 0.0)
    B.box((door_x, y + f * 0.12, 1.2 + 3.6), (4.6, 0.3, 7.6), trim)
    B.box((door_x, y + f * 0.28, 1.2 + 3.5), (3.6, 0.2, 7.0), door)
    B.box((door_x + 1.1, y + f * 0.45, 1.2 + 3.4), (0.3, 0.3, 0.3), m("brass", "#d9b65a", 0.3, spec=0.8))
    anchors = dict(door=(door_x, y + f * 1.0), windows=[])
    win_glass = lambda: lit_glass if rng.random() < lit_share else dark_glass   # noqa: E731
    for wx in (x - w / 2 + 5.0, x + w / 2 - 5.0):
        if abs(wx - door_x) > 5.5:
            window(B, wx, y, 1.2 + 4.6, 4.2, 4.6, f, trim, win_glass(), shutter)
            anchors["windows"].append((wx, y, 1.2 + 4.6))
    if storeys >= 2:
        for wx in (x - w / 2 + 5.0, x, x + w / 2 - 5.0):
            g = win_glass()
            window(B, wx, y, 1.2 + fh + 4.4, 4.0, 4.4, f, trim, g, shutter)
            anchors["windows"].append((wx, y, 1.2 + fh + 4.4))
        anchors["bedroom_window"] = (x - w / 2 + 5.0, y, 1.2 + fh + 4.4)
    # porch: slab, steps, two posts, a little roof, a porch light
    pd = 5.0
    B.box((door_x, y + f * pd / 2, 0.75), (9.0, pd, 1.5), m("porch", "#c9c2b6", 0.85))
    B.box((door_x, y + f * (pd + 0.9), 0.4), (5.0, 1.8, 0.8), m("porch", "#c9c2b6", 0.85))
    for px in (door_x - 4.0, door_x + 4.0):
        B.box((px, y + f * (pd - 0.4), 1.5 + 3.9), (0.6, 0.6, 7.8), trim)
    B.box((door_x, y + f * pd / 2, 1.5 + 8.0), (10.0, pd + 0.8, 0.5), roof)
    B.box((door_x - 2.8, y + f * 0.4, 1.2 + 6.4), (0.6, 0.5, 0.9), em("porch_lamp", "#ffd9a0", 2.5) if night else trim)
    # garage on one side
    gs = style.get("garage", 0)
    if gs:
        gw = 13.0
        gx = x + gs * (w / 2 + gw / 2 - 0.2)
        B.box((gx, yc + f * 1.0, 1.2 + 5.0), (gw, d - 2.0, 10.0), siding)
        B.box((gx, y - f * 1.0 + f * 0.15, 1.2 + 3.6), (10.0, 0.3, 7.2), trim)
        for k in range(4):
            B.box((gx, y - f * 1.0 + f * 0.32, 1.2 + 1.0 + k * 1.75), (9.4, 0.12, 1.45), m("garage_door", "#f1efe9", 0.55))
        B.box((gx, yc + f * 1.0, 1.2 + 10.3), (gw + 1.0, d - 1.0, 0.6), roof)
        anchors["garage"] = (gx, y)
    # roof (ridge along x) + chimney
    rise = _roof_x("roof", x, yc, 1.2 + h, w, d, 32 if storeys == 2 else 28, roof, overhang=1.2)
    if style.get("chimney", True):
        B.box((x + w / 2 - 4.0, yc - f * 2.0, 1.2 + h + rise * 0.6), (2.6, 2.6, rise + 3.0), m("chimney", "#9b4f3c", 0.85))
    anchors["roof_top"] = 1.2 + h + rise
    if tag:
        anchors["tag"] = tag
    return anchors


def street_lamp(x, y, facing, idx, night, energy=7000.0):
    """cobra-head street lamp on the curb at (x, y); the arm reaches over the road (facing +1: toward +y)."""
    f = facing
    pole = m("lamp_pole", "#5b6068", 0.45, spec=0.6)
    B = Batch("lamp_%d" % idx)
    B.box((x, y, 0.4), (1.4, 1.4, 0.8), m("lamp_base", "#4c5058", 0.5))
    B.box((x, y, 9.0), (0.55, 0.55, 18.0), pole)
    B.box((x, y + f * 2.4, 17.6), (0.4, 5.2, 0.4), pole)
    B.box((x, y + f * 5.0, 17.4), (1.6, 2.6, 0.8), m("lamp_head", "#6f747c", 0.4, spec=0.6))
    objs = B.build()
    objs = objs if isinstance(objs, list) else [objs]
    glow = emit_mat("lamp_glow_%d" % idx, "#ffd59a", 9.0 if night else 0.0)
    head = S.box("lamp_bulb_%d" % idx, (x, y + f * 5.0, 16.95), (1.2, 2.0, 0.12), glow, bevel=0)
    head["switch_lamp"] = 1
    head["lamp_x"] = float(x)
    head["lamp_on"] = 9.0
    head["lamp_kind"] = "emit"
    S.occluder(objs + [head])                          # hidden on frames where it would block the shot's subject
    if night:
        L = bpy.data.lights.new("streetlamp_%d" % idx, "SPOT")
        L.energy = energy
        L.color = (1.0, 0.82, 0.56)
        L.spot_size = math.radians(118)
        L.spot_blend = 0.55
        L.shadow_soft_size = 0.6
        ob = bpy.data.objects.new("streetlamp_%d" % idx, L)
        S._link(ob)
        ob.location = (x, y + f * 5.0, 16.6)
        ob.rotation_euler = (0.0, 0.0, 0.0)                       # pointing straight down
        ob["switch_lamp"] = 1
        ob["lamp_x"] = float(x)
        ob["lamp_on"] = energy
        ob["lamp_kind"] = "light"
    return (x, y + f * 5.0)


def _wheel(B, x, y, z, r, w, tire, hub, along_x):
    """a blocky wheel: the tyre and a lighter hub, axle across the car."""
    if along_x:
        B.box((x, y, z), (2 * r, w, 2 * r), tire)
        B.box((x, y, z), (r * 1.1, w + 0.08, r * 1.1), hub)
    else:
        B.box((x, y, z), (w, 2 * r, 2 * r), tire)
        B.box((x, y, z), (w + 0.08, r * 1.1, r * 1.1), hub)


def car(x, y, yaw, color, kind="sedan", name="car", night=False):
    """Blocky Roblox car along x (yaw 0) or along y (yaw 90), centred at (x, y), wheels on the ground."""
    along_x = abs(math.sin(math.radians(yaw))) < 0.5
    L, Wd = 15.0, 7.0
    sx, sy = (L, Wd) if along_x else (Wd, L)
    B = Batch(name)
    body = m("car_body", color, 0.35, spec=0.7)
    if kind == "police":
        body = m("car_body", "#f4f4f2", 0.35, spec=0.7)
        lower = m("police_black", "#1d2026", 0.4, spec=0.6)
    glass = m("car_glass", "#24344d", 0.08, spec=0.95)
    tire = m("tire", "#1c1c1f", 0.8)
    hub = m("hub", "#c9ccd2", 0.35, spec=0.7)
    B.box((x, y, 2.1), (sx, sy, 2.4), body)
    if kind == "police":
        B.box((x, y, 1.4), (sx + 0.05, sy + 0.05, 1.0), lower)
    cx, cy = (sx * 0.62, sy * 0.92) if along_x else (sx * 0.92, sy * 0.62)
    B.box((x, y, 4.2), (cx, cy, 2.0), body)
    gx, gy = (cx + 0.06, cy * 0.9) if along_x else (cx * 0.9, cy + 0.06)
    B.box((x, y, 4.25), (gx, gy, 1.5), glass)
    gx, gy = (cx * 0.9, cy + 0.06) if along_x else (cx + 0.06, cy * 0.9)
    B.box((x, y, 4.25), (gx, gy, 1.5), glass)
    for a in (-1, 1):
        for b in (-1, 1):
            wx, wy = (x + a * sx * 0.32, y + b * sy * 0.5) if along_x else (x + b * sx * 0.5, y + a * sy * 0.32)
            _wheel(B, wx, wy, 1.15, 1.15, 0.9, tire, hub, along_x)
    lights_front = em("headlight", "#fff6d8", 6.0 if night else 0.6)
    lights_back = em("taillight", "#ff2a2a", 3.0 if night else 0.8)
    for b in (-1, 1):
        if along_x:
            B.box((x + sx / 2, y + b * sy * 0.33, 2.4), (0.15, 1.2, 0.6), lights_front)
            B.box((x - sx / 2, y + b * sy * 0.33, 2.4), (0.15, 1.2, 0.6), lights_back)
        else:
            B.box((x + b * sx * 0.33, y + sy / 2, 2.4), (1.2, 0.15, 0.6), lights_front)
            B.box((x + b * sx * 0.33, y - sy / 2, 2.4), (1.2, 0.15, 0.6), lights_back)
    objs = B.build()
    if kind == "police":
        bar = Batch(name + "_bar")
        bar.box((x, y, 5.45), (2.2 if along_x else 5.0, 5.0 if along_x else 2.2, 0.5), m("bar_base", "#2a2d33", 0.4))
        bar.build()
        for i, col in enumerate(("#ff2030", "#2050ff")):
            off = (-1.2 if i == 0 else 1.2)
            loc = (x, y + off, 5.9) if along_x else (x + off, y, 5.9)
            lamp = S.box(name + "_flash_%d" % i, loc, (1.6 if along_x else 2.2, 2.2 if along_x else 1.6, 0.5),
                         emit_mat(name + "_flash_%d" % i, col, 0.5), bevel=0.05)
            lamp["police_flash"] = i
    return objs
