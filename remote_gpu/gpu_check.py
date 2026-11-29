"""Runs inside Blender on the GPU server: can EEVEE / Cycles draw on the graphics card?

    blender -b --factory-startup --python remote_gpu/gpu_check.py -- eevee|cycles

Draws the factory start-up scene (cube, light, camera) once at 1080x1920 and prints one line:
    RESULT {"engine": "eevee", "ok": true, "seconds": 0.8, "renderer": "NVIDIA RTX PRO 4000/PCIe/SSE2", ...}
For EEVEE, "renderer" is the OpenGL/Vulkan device Blender drew with (llvmpipe = software, i.e. NOT the GPU).
For Cycles, "backend" is OPTIX / CUDA / ... (None = CPU) and "devices" lists the cards.
"""
import json
import os
import sys
import tempfile
import time

import bpy

mode = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv[:-1] else "eevee"
res = {"engine": mode, "ok": False}
scene = bpy.context.scene
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.resolution_percentage = 100
scene.render.filepath = os.path.join(tempfile.gettempdir(), "tse_gpu_check_%s.png" % mode)

if mode == "cycles":
    found = None
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
            except Exception:
                continue
            devs = [d.name for d in prefs.devices if d.type == kind]
            if devs:
                found = kind
                res["devices"] = devs
                for d in prefs.devices:
                    d.use = d.type == kind
                break
    except Exception as e:
        res["prefs_error"] = str(e)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU" if found else "CPU"
    scene.cycles.samples = 32
    res["backend"] = found
else:
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in ids else "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 16

t = time.time()
try:
    bpy.ops.render.render(write_still=True)
    res["ok"] = os.path.exists(scene.render.filepath)
except Exception as e:
    res["error"] = str(e)
res["seconds"] = round(time.time() - t, 2)

if mode == "eevee":
    try:
        import gpu
        res["renderer"] = gpu.platform.renderer_get()
        res["vendor"] = gpu.platform.vendor_get()
        res["backend"] = gpu.platform.backend_type_get()
    except Exception as e:
        res["renderer_error"] = str(e)

print("RESULT " + json.dumps(res), flush=True)
