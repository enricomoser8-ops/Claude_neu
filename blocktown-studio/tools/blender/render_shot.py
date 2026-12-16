"""Renders one or more shots of a video as PNG frames.

    blender -b assets/blender/<world>.blend -P tools/blender/render_shot.py -- \
        --video videos/00-test-clip --shots 1-3 --quality preview|final|hq --engine eevee|cycles \
        [--still]   (one still per shot, in the middle or at STILL_AT[shot] of shots.py; STILL_FRAC="0.2,0.8"
                     in the environment gives several stills per shot)

For each shot: reopens the world .blend, runs shots.SHOTS[i - 1](ctx), sets the engine (+ POST_ENGINE of shots.py),
renders frames 1..n. Lengths: videos/<v>/timing.json ("frames" of each shot), else 60 frames (2 s).
Output: renders/<video>/<quality>/shotNN/####.png (or shotNN.png with --still).
Environment: RESUME=1 renders only the missing frames (a shot started elsewhere or interrupted);
SPLIT=k/K renders one frame in K starting at frame k+1 (one shot shared by K processes).
"""
import importlib.util
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

from lib import core as C  # noqa: E402
from lib.sets import load_handles  # noqa: E402


def parse_range(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d  # noqa: E731
    video = arg("--video")
    shots = parse_range(arg("--shots", "1-57"))
    quality = arg("--quality", "preview")
    engine = arg("--engine", "eevee")
    still = "--still" in argv
    root = os.path.abspath(os.path.join(HERE, "..", ".."))
    vdir = os.path.join(root, video)
    spec = importlib.util.spec_from_file_location("shots", os.path.join(vdir, "shots.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    timing = {}
    tpath = os.path.join(vdir, "timing.json")
    if os.path.exists(tpath):
        timing = {int(k): v for k, v in json.load(open(tpath))["shots"].items()}
    blend = bpy.data.filepath
    vname = os.path.basename(video.rstrip("/"))
    if len(vname) == 2:                    # language version videos/NN-name/fr -> renders/NN-name-fr
        vname = os.path.basename(os.path.dirname(video.rstrip("/"))) + "-" + vname
    outbase = os.path.join(root, "renders", vname, quality)
    for i in shots:
        t0 = time.time()
        bpy.ops.wm.open_mainfile(filepath=blend)
        C._MATS.clear()
        C._BOX_MESH.clear()
        sc = bpy.context.scene
        n = int(timing.get(i, {}).get("frames", 60))
        town, vign = (getattr(mod, "load_handles", None) or load_handles)()
        ctx = mod.Ctx(town, vign, n)
        mod.SHOTS[i - 1](ctx)
        expo = sc.view_settings.exposure           # the mood's exposure (kit.mood): set_engine resets it to 0
        C.set_engine(sc, quality, engine=engine)
        if os.environ.get("KEEP_MOOD_EXPOSURE", "1") != "0":
            sc.view_settings.exposure = expo
        if getattr(mod, "POST_ENGINE", None):      # settings of this video (samples, fast GI...)
            mod.POST_ENGINE(sc, quality)
        sc.frame_start, sc.frame_end = 1, n
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGB"
        sc.render.image_settings.compression = 15
        if still:
            frac = getattr(mod, "STILL_AT", {}).get(i, 0.5)
            over = os.environ.get("STILL_FRAC")
            fracs = [float(v) for v in over.split(",")] if over else [frac]
            for fr in fracs[:-1]:
                sc.frame_set(max(1, int(n * fr)))
                sc.render.filepath = os.path.join(outbase, f"shot{i:02d}_{int(fr * 100):02d}.png")
                bpy.ops.render.render(write_still=True)
            frac = fracs[-1]
            sc.frame_set(max(1, int(n * frac)))
            sc.render.filepath = os.path.join(outbase, f"shot{i:02d}" + (f"_{int(frac * 100):02d}" if over else "")
                                              + ".png")
            bpy.ops.render.render(write_still=True)
        else:
            d = os.path.join(outbase, f"shot{i:02d}")
            os.makedirs(d, exist_ok=True)
            if os.environ.get("RESUME"):
                # resume: render only the missing frames (shot started on another machine / interrupted)
                done = set(os.listdir(d))
                missing = [f for f in range(1, n + 1) if f"{f:04d}.png" not in done]
                if missing:
                    # one continuous render from the first missing frame (much faster than frame by frame)
                    sc.frame_start = missing[0]
                    sc.frame_end = n
                    sc.render.filepath = os.path.join(d, "")
                    bpy.ops.render.render(animation=True)
            elif os.environ.get("SPLIT"):
                # SPLIT="k/K": this process renders one frame in K from frame k+1 (one shot shared by K
                # processes; the folder is not emptied, the other processes write into it too)
                k, K = (int(v) for v in os.environ["SPLIT"].split("/"))
                sc.frame_start, sc.frame_end, sc.frame_step = 1 + k, n, K
                sc.render.filepath = os.path.join(d, "")
                bpy.ops.render.render(animation=True)
            else:
                for f in os.listdir(d):
                    os.remove(os.path.join(d, f))
                sc.render.filepath = os.path.join(d, "")
                bpy.ops.render.render(animation=True)
        print(f"SHOT {i:02d} OK  {n} frames  {time.time() - t0:.1f}s", flush=True)


main()
