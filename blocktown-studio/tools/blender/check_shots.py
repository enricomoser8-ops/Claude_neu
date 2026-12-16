"""Shot checker: run it in real Blender BEFORE rendering (it renders nothing but one small thumbnail per shot).

    blender -b assets/blender/<world>.blend -P tools/blender/check_shots.py -- --video videos/00-test-clip --shots 1-3 [--no-light]
    (on a pod, in parallel: bash tools/pod/check_all.sh videos/00-test-clip assets/blender/<world>.blend)

For each shot, prepares the scene exactly like render_shot.py, then at 5 moments of the shot computes (rays cast
from the camera, no render):
  BLOCKED      a set object between the camera and a face
  BIG          an object covering a big part of the frame in front of the subject
  LENS         an object closer than LENS_DIST m to the lens
  CAM_INSIDE   the camera is inside an object (wall, house, car, furniture, head)
  BACK         the main character turns their back to the camera
  SUBTITLES    the main face is at or below the subtitle line (60 % of the height from the top)
  NO_FACE      no readable face in the shot
  MIRROR       text / sign seen mirrored          UPSIDE_DOWN   text / sign upside down
Then on a 270 x 480 thumbnail rendered in the middle of the shot (it is also the preview image):
  DARK / BURNT                 image too dark / large pure-white areas
  FACE_DARK / FACE_BURNT       the main face in the dark / burnt out
The thumbnail (renders/<video>/check/shotNN.png) gets a thin yellow-green line at the subtitle height: the face
must be clearly ABOVE it.

Output (stdout): "CHECK NN  50%  CODE  message" for each alert, then "CHECKSHOT NN <k> alert(s) <time>" per shot
(read by tools/pod/check_all.sh). Zero unexplained alert before a render.
A wanted alert (an insert without a face, an object passing in front on purpose): in shots.py,
CHECK_OK = {12: ["BLOCKED:tree*"], 1: ["NO_FACE"]}  ("CODE" or "CODE:object_name_pattern", "*" = any alert).

Not computable, check by eye on the thumbnails and the clips: a shot you can't understand without sound, a
character walking out of frame (put camera keys on their path), a hand on a handle hiding the face (use an
insert), comic words cut by the frame edge (anchor them above the head), a move that stops dead at the cut,
an empty or broken town seen from the sky, a pink blossom tree behind a character read as an effect cloud.
Every flaw found AFTER this check becomes a new test here or a line in the studio's quality rules.
"""
import fnmatch
import importlib.util
import json
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

from lib import core as C  # noqa: E402
from lib.sets import load_handles  # noqa: E402

# ------------------------------------------------------------------------------------------------ settings
MOMENTS = (0.05, 0.30, 0.50, 0.70, 0.95)   # moments of the shot that are checked
SUB_Y = 1.0 - 0.60                         # subtitle line (60 % from the top), height counted from the BOTTOM
FACE_MIN_Y = 0.50                          # the centre of the main face must be above this height
HEAD_MIN = 0.04                            # minimum screen height of a "readable" head (4 % of the frame)
HEAD_MAIN_BACK = 0.05                      # above this, a turned back counts (main character)
HEAD_ANY_BACK = 0.10                       # above this, a turned back counts for anyone
BACK_ANGLE = 105                           # degrees between the face direction and the camera
BLOCKED_MIN = 2                            # blocked rays (out of 5) to report a hidden face
LENS_DIST = 0.8                            # m
GRID = (9, 16)                             # rays through the frame (width, height)
BIG_FRAC = 0.25                            # part of the frame covered in front of the subject
TEXT_WORDS = re.compile(r"sign|poster|banner|label|board|card|letter|news|paper|menu|plate|logo|text|word|title|"
                        r"affiche|panneau|bulletin|report|screen|tag|flag|missing|book|map|badge|clock|font",
                        re.I)
TEXT_SKIP = re.compile(r"tile|wall|ground|grass|lawn|brick|road|floor|wood|sky|roof|siding|stone|asphalt|sand",
                       re.I)
LIGHT_PCT = 25                             # thumbnail: 25 % of 1080 x 1920 = 270 x 480
DARK_MEAN, BURN_FRAC = 0.10, 0.10
FACE_DARK, FACE_BURN = 0.12, 0.50

_transp = {}


def transparent(ob):
    """Glass, ghosts, light beams: rays go through."""
    if ob.name in _transp:
        return _transp[ob.name]
    t = False
    for slot in ob.material_slots:
        m = slot.material
        if not m:
            continue
        if getattr(m, "blend_method", "OPAQUE") in ("BLEND", "HASHED") or getattr(m, "surface_render_method",
                                                                                   "") == "BLENDED":
            t = True
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    a = n.inputs.get("Alpha")
                    tr = n.inputs.get("Transmission Weight") or n.inputs.get("Transmission")
                    if (a and not a.is_linked and a.default_value < 0.6) or (tr and tr.default_value > 0.5):
                        t = True
                elif n.type in ("BSDF_GLASS", "BSDF_TRANSPARENT"):
                    t = True
    _transp[ob.name] = t
    return t


def cast(sc, dg, origin, d, dist):
    """First VISIBLE object hit (skips objects hidden at render time and transparent ones)."""
    d = d.normalized()
    o, left = origin.copy(), dist
    for _ in range(40):
        hit, loc, nor, _idx, ob, _m = sc.ray_cast(dg, o, d, distance=left)
        if not hit:
            return None
        if ob.hide_render or transparent(ob):
            step = (loc - o).length + 0.002
            o, left = loc + d * 0.002, left - step
            if left <= 0:
                return None
            continue
        return ob, loc, nor, (loc - origin).length
    return None


def screen(sc, cam, p):
    v = world_to_camera_view(sc, cam, p)
    return v.x, v.y, v.z


def head_info(sc, cam, h):
    """Position and size of a head on screen (None if out of frame or behind the camera)."""
    pts = [h.matrix_world @ Vector(c) for c in h.bound_box]
    sp = [screen(sc, cam, p) for p in pts]
    if any(z <= 0 for _, _, z in sp):
        return None
    xs, ys = [s[0] for s in sp], [s[1] for s in sp]
    if max(xs) < 0 or min(xs) > 1 or max(ys) < 0 or min(ys) > 1:
        return None
    bb = h.bound_box
    lx = [c[0] for c in bb]
    ly = [c[1] for c in bb]
    lz = [c[2] for c in bb]
    cx, cz, fy = (min(lx) + max(lx)) / 2, (min(lz) + max(lz)) / 2, min(ly)   # front face = -Y side (Blocky)
    w, hgt = max(lx) - min(lx), max(lz) - min(lz)
    face_pts = [h.matrix_world @ Vector((cx + dx * w, fy - 0.01, cz + dz * hgt))
                for dx, dz in ((0, 0), (-0.3, 0.2), (0.3, 0.2), (-0.3, -0.25), (0.3, -0.25))]
    centre = face_pts[0]
    fwd = (h.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    cy = screen(sc, cam, centre)[1]
    return {"h": max(ys) - min(ys), "x": (min(xs) + max(xs)) / 2, "y": cy, "pts": face_pts, "centre": centre,
            "fwd": fwd}


def frame_dirs(sc, cam):
    """Directions of the rays through the frame (GRID)."""
    tr, br, bl, tl = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]
    o = cam.matrix_world.translation
    out = []
    for j in range(GRID[1]):
        for i in range(GRID[0]):
            u, v = (i + 0.5) / GRID[0], (j + 0.5) / GRID[1]
            p = bl.lerp(br, u).lerp(tl.lerp(tr, u), v)
            out.append((p - o).normalized())
    return out


def text_orientation(sc, cam, ob, dg):
    """Returns 'MIRROR', 'UPSIDE_DOWN' or None for a 3D text or a textured sign seen by the camera."""
    o = ob.matrix_world.translation
    if ob.type == "FONT":
        mw = ob.matrix_world
        a, b = mw @ Vector((1, 0, 0)), mw @ Vector((0, 1, 0))
    else:
        me = ob.data
        if not me.uv_layers.active or not me.polygons:
            return None
        poly = max(me.polygons, key=lambda p: p.area)
        if len(poly.loop_indices) < 3:
            return None
        li = list(poly.loop_indices)[:3]
        uv = me.uv_layers.active.data
        P = [ob.matrix_world @ me.vertices[me.loops[k].vertex_index].co for k in li]
        U = [uv[k].uv for k in li]
        e1, e2 = P[1] - P[0], P[2] - P[0]
        du1, dv1 = U[1].x - U[0].x, U[1].y - U[0].y
        du2, dv2 = U[2].x - U[0].x, U[2].y - U[0].y
        det = du1 * dv2 - du2 * dv1
        if abs(det) < 1e-9:
            return None
        tang = (e1 * dv2 - e2 * dv1) / det
        bit = (e2 * du1 - e1 * du2) / det
        o = sum(P, Vector()) / 3
        if abs(e1.cross(e2).normalized().z) > 0.8:      # on the floor / ceiling: not judged
            return None
        a, b = o + tang.normalized() * 0.3, o + bit.normalized() * 0.3
    so, sa, sb = (Vector(screen(sc, cam, p)[:2]) for p in (o, a, b))
    du, dv = sa - so, sb - so
    if du.length < 1e-4 or dv.length < 1e-4:
        return None
    if du.x * dv.y - du.y * dv.x < 0:
        return "MIRROR"
    if dv.y < -0.5 * dv.length:
        return "UPSIDE_DOWN"
    return None


def text_candidates():
    out = []
    for ob in bpy.data.objects:
        if ob.type == "FONT":
            out.append(ob)
        elif ob.type == "MESH" and len(ob.data.polygons) <= 12:
            names = []
            for slot in ob.material_slots:
                m = slot.material
                if m and m.use_nodes:
                    names += [n.image.name for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
            if any(TEXT_WORDS.search(nm) and not TEXT_SKIP.search(nm) for nm in names):
                out.append(ob)
    return out


def check_moment(sc, cam, dg, heads, texts, add, pct):
    co = cam.matrix_world.translation
    # --- camera inside an object: rays in 6 directions hitting back faces
    inside = {}
    for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)),
              Vector((0, 0, -1))):
        r = cast(sc, dg, co, d, 60.0)
        if r and r[2].dot(d) > 0:
            inside[r[0].name] = inside.get(r[0].name, 0) + 1
    for nm, k in inside.items():
        if k >= 3:
            add(pct, "CAM_INSIDE", f"camera inside {nm}", nm)

    # --- heads on screen
    infos = []
    for prefix, h in heads:
        if h.hide_render:
            continue
        hi = head_info(sc, cam, h)
        if hi and hi["h"] >= HEAD_MIN * 0.5:
            hi["who"] = prefix
            infos.append(hi)
    readable = []
    for hi in infos:
        blocked, by = 0, {}
        for p in hi["pts"]:
            d = p - co
            r = cast(sc, dg, co, d, d.length + 0.02)
            if r and not (r[0].name == hi["who"] or r[0].name.startswith(hi["who"] + "_")) and r[3] < d.length - 0.05:
                blocked += 1
                by[r[0].name] = by.get(r[0].name, 0) + 1
        hi["blocked"] = blocked
        if hi["h"] >= HEAD_MIN and blocked >= BLOCKED_MIN:
            nm = max(by, key=by.get)
            add(pct, "BLOCKED", f"{nm} in front of the face of {hi['who']} ({blocked}/5 rays)", nm)
        if hi["h"] >= HEAD_MIN and blocked < 3:
            readable.append(hi)
    main = max(readable, key=lambda hi: hi["h"]) if readable else None
    if not readable:
        add(pct, "NO_FACE", "no readable face (head >= 4 % of the frame, not hidden)", "")
    for hi in readable:
        to_cam = (co - hi["centre"]).normalized()
        ang = math.degrees(math.acos(max(-1.0, min(1.0, hi["fwd"].dot(to_cam)))))
        lim = HEAD_MAIN_BACK if hi is main else HEAD_ANY_BACK
        if hi["h"] >= lim and ang > BACK_ANGLE:
            add(pct, "BACK", f"{hi['who']} turns their back to the camera ({ang:.0f} deg)", hi["who"])
    if main and main["y"] < FACE_MIN_Y:
        add(pct, "SUBTITLES", f"face of {main['who']} at {main['y'] * 100:.0f} % of the height from the bottom "
                              f"(subtitles at {SUB_Y * 100:.0f} %: aim the camera lower than the face)", main["who"])

    # --- objects stuck to the lens / big object in front of the subject
    subj_d = (main["centre"] - co).length if main else None
    near, big, dirs = {}, {}, frame_dirs(sc, cam)
    for d in dirs:
        r = cast(sc, dg, co, d, 500.0)
        if not r:
            continue
        ob, _loc, nor, dist = r
        if dist < LENS_DIST:
            near[ob.name] = near.get(ob.name, 0) + 1
        if subj_d and dist < subj_d * 0.6 and abs(nor.z) < 0.7 and not (
                main and (ob.name == main["who"] or ob.name.startswith(main["who"] + "_"))):
            big[ob.name] = big.get(ob.name, 0) + 1
    for nm, k in near.items():
        if k >= 2:
            add(pct, "LENS", f"{nm} closer than {LENS_DIST} m to the lens ({k} rays)", nm)
    for nm, k in big.items():
        if k / len(dirs) >= BIG_FRAC:
            add(pct, "BIG", f"{nm} covers {k * 100 // len(dirs)} % of the frame in front of the subject", nm)

    # --- texts and signs
    for ob in texts:
        if ob.hide_render:
            continue
        x, y, z = screen(sc, cam, ob.matrix_world.translation)
        if z <= 0 or not (0 <= x <= 1 and 0 <= y <= 1) or z > 40:
            continue
        r = cast(sc, dg, co, ob.matrix_world.translation - co, z + 0.05)
        if r and r[0] is not ob and r[3] < z - 0.1:
            continue
        k = text_orientation(sc, cam, ob, dg)
        if k == "MIRROR" and ob.material_slots and all(sl.material is not None and
                                                       getattr(sl.material, "use_backface_culling", False)
                                                       for sl in ob.material_slots):
            k = None                                            # back face, invisible at render
        if k:
            add(pct, k, f"{ob.name}: text read {'mirrored' if k == 'MIRROR' else 'upside down'}", ob.name)
    return main


def light_check(sc, i, outdir, main, add):
    import numpy as np
    r = sc.render
    r.resolution_percentage = LIGHT_PCT
    if r.engine == "CYCLES":
        sc.cycles.samples = min(sc.cycles.samples, 16)
    elif hasattr(sc, "eevee"):
        try:
            sc.eevee.taa_render_samples = 8
        except Exception:
            pass
    path = os.path.join(outdir, f"shot{i:02d}.png")
    r.filepath = path
    r.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[..., :3]
    lum = px[..., 0] * 0.2126 + px[..., 1] * 0.7152 + px[..., 2] * 0.0722
    burn = float((px.min(axis=2) > 0.97).mean())
    if lum.mean() < DARK_MEAN:
        add(50, "DARK", f"image too dark (mean {lum.mean():.2f})", "")
    if burn > BURN_FRAC:
        add(50, "BURNT", f"{burn * 100:.0f} % of the image burnt out (pure white)", "")
    if main:
        cx, cy, rad = int(main["x"] * w), int(main["y"] * h), max(2, int(main["h"] * h * 0.35))
        zone = px[max(0, cy - rad):cy + rad, max(0, cx - rad):cx + rad]
        if zone.size:
            zl = zone[..., 0] * 0.2126 + zone[..., 1] * 0.7152 + zone[..., 2] * 0.0722
            if zl.mean() < FACE_DARK:
                add(50, "FACE_DARK", f"face of {main['who']} in the dark ({zl.mean():.2f})", main["who"])
            if float((zone.min(axis=2) > 0.97).mean()) > FACE_BURN:
                add(50, "FACE_BURNT", f"face of {main['who']} burnt out", main["who"])
    bpy.data.images.remove(img)
    try:
        write_png(path, mark_subtitles(px))
    except Exception as e:                             # the line is a help, never a reason to stop
        print(f"note: subtitle line not drawn on {path}: {e}", flush=True)


def mark_subtitles(px):
    """Copy of the thumbnail (float RGB, rows from the BOTTOM) with a thin yellow-green line at the subtitle height."""
    import numpy as np
    img = np.clip(px, 0, 1).copy()
    h = img.shape[0]
    y = int(round(SUB_Y * h))
    img[max(0, y - 1):y + 1, :, :] = (0.84, 1.0, 0.23)
    return img


def write_png(path, px):
    """Writes float RGB pixels (rows from the bottom, Blender order) as an 8-bit PNG (pure Python: zlib)."""
    import struct
    import zlib
    import numpy as np
    # pixels of a loaded 8-bit PNG are already display (sRGB) values in 0..1: no gamma here
    a = (np.clip(px[::-1], 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    raw = b"".join(b"\x00" + a[r].tobytes() for r in range(h))

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    data += chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)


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
    quality, engine = arg("--quality", "hq"), arg("--engine", "eevee")
    light = "--no-light" not in argv
    root = os.path.abspath(os.path.join(HERE, "..", ".."))
    vdir = os.path.join(root, video)
    spec = importlib.util.spec_from_file_location("shots", os.path.join(vdir, "shots.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    timing = {}
    tpath = os.path.join(vdir, "timing.json")
    if os.path.exists(tpath):
        timing = {int(k): v for k, v in json.load(open(tpath))["shots"].items()}
    ok_all = getattr(mod, "CHECK_OK", {})
    blend = bpy.data.filepath
    vname = os.path.basename(video.rstrip("/"))
    if len(vname) == 2:
        vname = os.path.basename(os.path.dirname(video.rstrip("/"))) + "-" + vname
    outdir = os.path.join(root, "renders", vname, "check")
    os.makedirs(outdir, exist_ok=True)

    for i in shots:
        t0 = time.time()
        bpy.ops.wm.open_mainfile(filepath=blend)
        C._MATS.clear()
        C._BOX_MESH.clear()
        _transp.clear()
        sc = bpy.context.scene
        n = int(timing.get(i, {}).get("frames", 60))
        handles, extra = (getattr(mod, "load_handles", None) or load_handles)()
        ctx = mod.Ctx(handles, extra, n)
        mod.SHOTS[i - 1](ctx)
        expo = sc.view_settings.exposure           # the mood's exposure (kit.mood): set_engine resets it to 0
        C.set_engine(sc, quality, engine=engine)
        if os.environ.get("KEEP_MOOD_EXPOSURE", "1") != "0":
            sc.view_settings.exposure = expo
        if getattr(mod, "POST_ENGINE", None):
            mod.POST_ENGINE(sc, quality)
        sc.frame_start, sc.frame_end = 1, n
        oks = ok_all.get(i, [])
        seen, count = set(), [0]

        def add(pct, code, msg, objname, i=i, oks=oks, seen=seen, count=count):
            for pat in oks:
                c, _, o = pat.partition(":")
                if c == "*" or (c == code and (not o or fnmatch.fnmatch(objname, o))):
                    return
            key = (code, objname)
            if key in seen:
                return
            seen.add(key)
            count[0] += 1
            print(f"CHECK {i:02d} {pct:3d}%  {code:<12} {msg}", flush=True)

        cam = sc.camera
        if cam is None:
            add(0, "CAMERA", "no camera in the scene", "")
            print(f"CHECKSHOT {i:02d} {count[0]} alert(s)  {time.time() - t0:.1f}s", flush=True)
            continue
        heads = [(ob.name[:-5], ob) for ob in bpy.data.objects if ob.type == "MESH" and ob.name.endswith("_head")
                 and bpy.data.objects.get(ob.name[:-5] + "_torso") is not None]     # characters only
        texts = text_candidates()
        main_mid = None
        for frac in MOMENTS:
            sc.frame_set(max(1, min(n, round(n * frac))))
            dg = bpy.context.evaluated_depsgraph_get()
            m = check_moment(sc, cam, dg, heads, texts, add, int(frac * 100))
            if frac == 0.50:
                main_mid = m
        if light:
            sc.frame_set(max(1, n // 2))
            try:
                light_check(sc, i, outdir, main_mid, add)
            except Exception as e:  # the thumbnail must never block the check
                print(f"CHECK {i:02d}  50%  LIGHT?       thumbnail failed: {e}", flush=True)
        print(f"CHECKSHOT {i:02d} {count[0]} alert(s)  {time.time() - t0:.1f}s", flush=True)


main()
