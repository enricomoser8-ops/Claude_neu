"""Builds a world (module tools/blender/lib/<world>.py, function build()) and saves it as a .blend.

    blender -b --factory-startup -P tools/blender/build_world.py -- --world starter_town --out assets/blender/starter_town.blend

Every shot then reopens this .blend (render_shot.py, check_shots.py) and adds its characters and camera.
Rebuild it after any change to the world module (the shots never rebuild the world themselves).
"""
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from lib import core as C  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
world = argv[argv.index("--world") + 1]
out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(HERE, "..", "..", "assets", "blender",
                                                                          f"{world}.blend")
t0 = time.time()
C.reset_scene()
importlib.import_module(f"lib.{world}").build()
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True)
print("OK", world, "saved:", os.path.abspath(out), len(bpy.data.objects), f"objects, {time.time() - t0:.0f} s")
