"""alley: a narrow, dark brick alley off the main street (saved set; metadata in alley.json).

The alley runs along y. Actors stand around the origin; the camera comes from the street end (+y), which glows
cold and bright. Brick walls at x = +-ALLEY_W/2 (cutaways, so side angles work), a chain-link fence at the back,
a dumpster and trash bags on the left, crates and a fire escape on the right, pipes, a puddle and one warm wall
lamp over the actors.
"""
import math

import bpy

import sets as S
from sets import Batch, mat, emit_mat, plane

HALF = 4.6          # half width of the alley (walls inside faces at +-HALF)
H = 20.0            # wall height


def brick_mat(name, c1="#6b3328", c2="#7d3f30", mortar="#4a4540", axis="x"):
    """Brick texture on a wall whose face points along `axis` (x: side walls -> bricks on y/z; y: on x/z)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.9, 0.9, 0.9)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = S.hexcol(c1)
    br.inputs["Color2"].default_value = S.hexcol(c2)
    br.inputs["Mortar"].default_value = S.hexcol(mortar)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Brick Width"].default_value = 1.1
    br.inputs["Row Height"].default_value = 0.42
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Y" if axis == "x" else "X"], comb.inputs[0])
    nt.links.new(sep.outputs["Z"], comb.inputs[1])
    nt.links.new(comb.outputs[0], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def build(rng, lk):
    night = bool(lk.get("night"))
    ground = S.asphalt_mat("alley_ground")
    try:
        ground.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45   # damp
    except Exception:
        pass
    plane("alley_floor", -60, -80, 60, 80, 0.0, ground)
    brick_l, brick_r = brick_mat("alley_brick_l"), brick_mat("alley_brick_r", "#5d3a31", "#6e4536")
    brick_back = brick_mat("alley_brick_back", "#5d3a31", "#6e4536", axis="y")
    dark = mat("alley_dark", "#22262c", 0.8)
    metal = mat("alley_metal", "#3b4148", 0.45, spec=0.6)
    rust = mat("alley_rust", "#6a4a36", 0.7)
    green = mat("alley_dumpster", "#2f5d46", 0.55)
    bag = mat("alley_bag", "#15181d", 0.35, spec=0.7)
    wood = mat("alley_crate", "#8a6a45", 0.75)
    trim = mat("alley_trim", "#8d8a85", 0.8)
    puddle = mat("alley_puddle", "#0d1117", 0.05, spec=0.9)

    # side walls: one batch per side so each can be a cutaway
    for side, m in ((-1, brick_l), (1, brick_r)):
        B = Batch("alley_wall_%d" % side)
        x = side * (HALF + 1.0)
        B.box((x, -10.0, H / 2), (2.0, 90.0, H), m)
        B.box((side * (HALF + 0.05), -10.0, 0.35), (0.25, 90.0, 0.7), trim)         # kerb along the base
        for k in range(-5, 3):                                                        # dark windows up high
            y = k * 7.0
            for z in (9.0, 14.5):
                B.box((side * (HALF + 0.02), y, z), (0.12, 2.2, 3.0), trim)
                B.box((side * (HALF - 0.02), y, z), (0.08, 1.8, 2.6), dark)
        B.box((side * (HALF - 0.25), -3.0 + side * 6.0, H / 2), (0.3, 0.3, H), metal)   # drain pipe
        B.box((side * (HALF - 0.25), 4.0 - side * 9.0, 6.0), (0.25, 0.25, 12.0), rust)
        objs = B.build()
        S.cutaway(objs if isinstance(objs, list) else [objs], (side * HALF, 0.0, 0.0), (-side, 0.0, 0.0))

    D = Batch("alley_dressing")
    # back: chain-link fence and the next building's dark wall
    D.box((0, -30.0, 8.0), (2 * HALF + 2, 1.0, 16.0), brick_back)
    for k in range(-4, 5):
        D.box((k * 1.1, -26.0, 3.0), (0.08, 0.08, 6.0), metal)
    for z in (0.3, 3.0, 5.9):
        D.box((0, -26.0, z), (2 * HALF, 0.1, 0.1), metal)
    fence = bpy.data.materials.new("alley_fence")              # see-through wire: dark grid via alpha
    fence.use_nodes = True
    fb = fence.node_tree.nodes["Principled BSDF"]
    fb.inputs["Base Color"].default_value = S.hexcol("#5b636d")
    fb.inputs["Alpha"].default_value = 0.35
    D.box((0, -26.05, 3.0), (2 * HALF, 0.02, 5.8), fence)
    # left: dumpster + trash bags
    D.box((-HALF + 1.9, -9.0, 1.7), (3.4, 6.5, 3.2), green)
    D.box((-HALF + 1.9, -9.0, 3.45), (3.7, 6.8, 0.3), dark)
    for (x, y, s) in ((-HALF + 1.2, -4.2, 1.2), (-HALF + 1.9, -3.2, 1.0), (-HALF + 1.0, -14.0, 1.3),
                      (-HALF + 2.3, -13.2, 0.9), (-HALF + 1.1, 3.5, 0.9)):
        D.box((x, y, s * 0.5), (s * 1.1, s, s), bag)
    # right: stacked crates + a fire escape
    for (x, y, z) in ((HALF - 1.3, -6.0, 0.9), (HALF - 1.3, -8.0, 0.9), (HALF - 1.3, -7.0, 2.7),
                      (HALF - 1.4, 6.5, 0.9)):
        D.box((x, y, z), (1.8, 1.8, 1.8), wood)
    for z in (7.0, 12.0, 17.0):
        D.box((HALF - 1.2, -12.0, z), (2.4, 8.0, 0.2), metal)
        D.box((HALF - 2.35, -12.0, z + 1.1), (0.1, 8.0, 0.1), metal)
        for k in range(5):
            D.box((HALF - 2.35, -16.0 + k * 2.0, z + 0.55), (0.08, 0.08, 1.1), metal)
    for k in range(9):                                                                  # its ladder
        D.box((HALF - 0.6, -15.5, 2.5 + k * 0.5), (1.0, 0.1, 0.08), metal)
    D.box((HALF - 0.6, -15.5, 4.5), (0.08, 0.1, 4.5), metal)
    # puddle + litter
    D.box((1.5, -2.5, 0.015), (3.8, 2.6, 0.02), puddle)
    D.box((-1.8, 5.0, 0.015), (2.0, 1.4, 0.02), puddle)
    D.build()
    for o in bpy.data.objects:
        if o.name.startswith("alley_dressing"):
            for ms in o.material_slots:
                if ms.material and ms.material.name.startswith("alley_fence"):
                    try:
                        ms.material.surface_render_method = "DITHERED"
                    except Exception:
                        pass

    # the warm wall lamp over the actors + cold light spilling in from the street end
    L = Batch("alley_lamp")
    L.box((-HALF + 0.5, -1.5, 8.6), (1.0, 1.0, 0.9), emit_mat("alley_lamp_glow", "#ffcf7a", 7.0))
    L.box((-HALF + 0.5, -1.5, 9.2), (1.4, 1.4, 0.3), metal)
    L.box((-HALF + 0.25, -1.5, 8.0), (0.5, 0.3, 0.3), metal)
    L.build()
    for (loc, energy, col, size) in (((-HALF + 1.6, -1.5, 8.3), 900.0, (1.0, 0.76, 0.45), 0.9),
                                     ((0.0, 26.0, 6.0), 2600.0, (0.72, 0.8, 1.0), 6.0),
                                     ((0.0, -20.0, 10.0), 500.0, (0.55, 0.62, 0.9), 4.0)):
        lt = bpy.data.lights.new("alley_light", "POINT")
        lt.energy = energy
        lt.color = col
        lt.shadow_soft_size = size
        ob = bpy.data.objects.new("alley_light", lt)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = loc
