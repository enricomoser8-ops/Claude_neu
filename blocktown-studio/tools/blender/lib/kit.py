"""Shot toolkit: timing on the voice, sky and moods, locations, camera moves and effects, gestures, particles.

- Timed on the voice WITHOUT knowing it in advance: each shot finds its moments from the WORDS
  (x.fw("bowl") = frame of this shot where "bowl" is heard), using words.json and timing.json of the video folder
  (written by the montage tools once the voice exists). Without those files: fallback to a fraction of the shot.
- Optional marks.json ([{"sound": "NAME", "t": start_s, "dur": s, "hits": [offsets_s] (optional)}], written by
  the voice tools) for inserted sounds that are not words (a bark, a buzz, a beat): x.fm(0, sound="BUZZ") =
  frames of its hits in this shot (hits default to [0.0] = the start of the sound).
- Moods (sky, sun, haze, clouds) by name: mood(MOODS, "day").
- Locations live in collections named "LOC_xxx": only("LOC_town") hides the others at render time.
- Camera (x.shot, cam_path), shakes, zoom punches, overlays, character gestures (talk, wave, point...).
Convention: a character faces -Y when rot_z = 0; C.look_rot(a, b) turns it towards b.
"""
import json
import math
import os
import random
import re

import bpy

from . import core as C
from . import fx as FX
from .core import box, cylinder, sphere, mat, emissive, flat, key, key_visible, smooth, linear, empty, hexcol
from .tex import decal, image_mat

D = math.radians
FPS = 30
LR = C.look_rot



def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower().replace("’", "'"))


# =============================================================================== voice -> frames
class Video:
    """Timing data of one video folder (words.json, timing.json, optional marks.json)."""

    def __init__(self, vdir):
        self.vdir = vdir
        self._t = self._w = self._m = None

    def _load(self, fn, default):
        p = os.path.join(self.vdir, fn)
        return json.load(open(p)) if os.path.exists(p) else default

    @property
    def timing(self):
        if self._t is None:
            t = self._load("timing.json", {"shots": {}})
            self._t = {int(k): v for k, v in t["shots"].items()}
        return self._t

    @property
    def words(self):
        if self._w is None:
            self._w = [dict(w, n=norm(w["w"])) for w in self._load("words.json", []) if "w" in w]
        return self._w

    @property
    def marks(self):
        if self._m is None:
            self._m = self._load("marks.json", [])
        return self._m

    def start(self, i):
        return self.timing.get(i, {}).get("start")

    def frame(self, i, t, n):
        s = self.start(i)
        if s is None:
            return None
        return max(1, min(n, int(round((t - s) * FPS)) + 1))


def ctx_class(V):
    class Ctx:
        def __init__(self, town=None, vign=None, n=60):
            self.n = n
            self.m = n // 2
            self.i = 0
            self.V = V

        # ---------------------------------------------------------------- moments
        def f(self, frac):
            """Frame at a fraction of the shot (0..1)."""
            return max(1, min(self.n, int(round(frac * (self.n - 1))) + 1))

        def fw(self, phrase, d=0.5, off=0.0, occ=1):
            """Frame of this shot where `phrase` (words) is heard; d = fallback fraction; off = offset (s);
            occ = which occurrence. Can return a frame up to 30 frames past the end (the word comes after the cut)."""
            tg = [norm(x) for x in phrase.split() if norm(x)]
            st = self.V.start(self.i)
            ww = self.V.words
            if st is None or not ww or not tg:
                return self.f(d)
            end = st + self.n / FPS
            found = 0
            for j in range(len(ww) - len(tg) + 1):
                if ww[j]["t0"] < st - 0.8 or ww[j]["t0"] > end + 0.8:
                    continue
                if [w["n"] for w in ww[j:j + len(tg)]] == tg:
                    found += 1
                    if found == occ:
                        return max(1, min(self.n + 30, int(round((ww[j]["t0"] + off - st) * FPS)) + 1))
            return self.f(d)

        def fm(self, k=0, d=0.3, sound=None):
            """Frames of the hits of the k-th sound mark (marks.json) that overlaps this shot, as a list;
            sound = only marks with that name. Fallback: [f(d)]."""
            st = self.V.start(self.i)
            if st is not None:
                end = st + self.n / FPS
                ms = [m for m in self.V.marks if m["t"] < end and m["t"] + m.get("dur", 0.5) > st and
                      (sound is None or m.get("sound") == sound)]
                if len(ms) > k:
                    m = ms[k]
                    return [int(round((m["t"] + a - st) * FPS)) + 1 for a in m.get("hits", [0.0])]
            return [self.f(d)]

        # ---------------------------------------------------------------- camera
        def cam(self, loc, target, lens=26):
            return C.camera("Cam", lens, loc, target)

        def shot(self, loc0, tgt0, lens0=26, loc1=None, tgt1=None, lens1=None, f0=1, f1=None, ease=True):
            """Camera from (loc0, tgt0, lens0) to (loc1, tgt1, lens1) between f0 and f1 (end of shot by default)."""
            cam, t = C.camera("Cam", lens0, loc0, tgt0)
            C.cam_move(cam, t, f0, f1 or self.n, loc0, loc1 or loc0, tgt0, tgt1 or tgt0, ease=ease, lens0=lens0,
                       lens1=lens1 or lens0)
            return cam, t

    return Ctx


def no_stop(n):
    """Nothing stops dead at the cut (a frozen last frame feels like a bug): every move that ends at the end of the
    shot keeps its speed up to the last frame (last segment linear, linear extrapolation). Camera: smooth curves
    without slow-down at the ends (AUTO handles + linear extrapolation)."""
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if not ad or not ad.action:
            continue
        for fc in C._fcurves(ad.action):
            if fc.data_path not in ("location", "rotation_euler", "scale"):
                continue
            kps = fc.keyframe_points
            if len(kps) < 2:
                continue
            last, prev = kps[-1], kps[-2]
            if not (n - 3 <= last.co[0] <= n + 2) or prev.interpolation == "CONSTANT":
                continue
            if abs(last.co[1] - prev.co[1]) < 1e-5:
                continue
            if ob.name.startswith("Cam"):
                for kp in kps:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO"
                    kp.handle_right_type = "AUTO"
            else:
                prev.interpolation = "LINEAR"
            fc.extrapolation = "LINEAR"
            fc.update()


def bind(V, funcs, no_stop_cut=False):
    """SHOTS = bind(V, [s01, s02, ...]): each shot knows its number (for x.fw / x.fm).
    no_stop_cut=True: walks are extended past the cut + no_stop() after each shot (recommended)."""
    out = []
    for i, fn in enumerate(funcs):
        def w(x, fn=fn, i=i):
            x.i = i + 1
            if not no_stop_cut:
                return fn(x)
            C.SHOT_N = x.n
            try:
                res = fn(x)
            finally:
                C.SHOT_N = None
            no_stop(x.n)
            return res
        w.__name__ = fn.__name__
        out.append(w)
    return out


def load_handles():
    """Called by render_shot.py after reopening the .blend for each shot: clears the image-material caches.
    Returns (handles, extra), passed to Ctx (unused by the kit, free for a world that needs lookup tables)."""
    from . import tex as T
    T._TMATS.clear()
    T._IMG.clear()
    return {}, {}


# =============================================================================== sky and moods
def sky(sc, name="Sky"):
    """Gradient world (ground / horizon / zenith) + a Sun and a Fill sun light; colours are set by mood()."""
    w = bpy.data.worlds.new(name)
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.name = "sky_ramp"
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    cr = ramp.color_ramp
    cr.elements[0].position = 0.47
    cr.elements[1].position = 0.75
    cr.elements.new(0.515)
    sun = C.sun("Sun", 3.0, "#FFF1DA", (D(50), 0, D(-30)), angle=3.0)
    fill = C.sun("Fill", 0.6, "#9CC4FF", (D(70), 0, D(150)), angle=10)
    if hasattr(fill.data, "use_shadow"):
        fill.data.use_shadow = False
    return w


def mood(moods, name):
    """Applies a mood: dict(ground, horizon, zenith, strength, sun, sun_col, sun_rot=(elevation, azimuth),
    fill, fill_col, haze=(start, depth, amount, color), clouds=(colour, emission), night=True (turns on the nl_*
    lamps), extra=function). Azimuth: sun_rot=(17, -25) = low sun from the south-west (lights faces turned to
    -X and -Y). Eevee: sun 2.5-4.5; a wall facing a low sun gets far more light than the ground, so light trim
    burns out first (use off-white)."""
    M = moods[name]
    sc = bpy.context.scene
    w = sc.world
    if w and w.node_tree:
        nt = w.node_tree
        ramp = nt.nodes.get("sky_ramp")
        if ramp is not None:
            els = sorted(ramp.color_ramp.elements, key=lambda e: e.position)
            for e, c in zip(els, (M["ground"], M["horizon"], M["zenith"])):
                e.color = (*hexcol(c), 1)
        bg = nt.nodes.get("Background")
        if bg is not None:
            bg.inputs["Strength"].default_value = M.get("strength", 1.2)
    O = bpy.data.objects
    s, f = O.get("Sun"), O.get("Fill")
    if s:
        s.data.energy = M.get("sun", 3.0)
        s.data.color = hexcol(M.get("sun_col", "#FFF1DA"))
        el, az = M.get("sun_rot", (50, -30))
        s.rotation_euler = (D(90 - el), 0, D(az))
    if f:
        f.data.energy = M.get("fill", 0.6)
        f.data.color = hexcol(M.get("fill_col", "#9CC4FF"))
    sc.view_settings.exposure = M.get("exposure", 0.0)     # interiors with white walls / shirts: below 0
    hz = M.get("haze")
    C.HAZE = dict(start=hz[0], depth=hz[1], amount=hz[2], color=hz[3]) if hz else None
    cl = M.get("clouds")
    if cl:
        cm = bpy.data.materials.get("cloud_m")
        if cm and cm.node_tree:
            b = cm.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = (*hexcol(cl[0]), 1)
            ek = "Emission Color" if "Emission Color" in b.inputs else "Emission"
            b.inputs[ek].default_value = (*hexcol(cl[0]), 1)
            b.inputs["Emission Strength"].default_value = cl[1]
    for ob in O:   # "night" lamps: on only when the mood says night=True
        if ob.type == "LIGHT" and ob.name.startswith("nl_"):
            ob.data.energy = ob.get("night_power", 300) if M.get("night") else 0.0
    if M.get("extra"):
        M["extra"]()


def only(*names):
    """Keeps only the named locations (LOC_... collections) visible at render time; hides the others.
    Interiors are built far from the town (x = 300-400) so they are never in the background."""
    for c in bpy.data.collections:
        if c.name.startswith("LOC_"):
            c.hide_render = c.name not in names
            c.hide_viewport = c.name not in names


def clouds(coll, center=(0, 0), seed=3, n=18, rmin=260, rmax=520, zmin=60, zmax=140, big=1.0):
    """Round cartoon clouds (5 flattened balls each) in a ring around center; colour set by mood(clouds=...)."""
    rr = random.Random(seed)
    m = mat("#FFFFFF", rough=0.9, emit="#FFFFFF", emit_strength=0.35, name="cloud_m")
    for k in range(n):
        a = rr.uniform(0, 2 * math.pi)
        rad = rr.uniform(rmin, rmax)
        root = empty(f"cloud{coll.name}{k}", (center[0] + math.cos(a) * rad, center[1] + math.sin(a) * rad,
                                              rr.uniform(zmin, zmax)), coll=coll)
        for j in range(5):
            sp = sphere(f"cloud{coll.name}{k}_{j}", rr.uniform(9, 16) * big,
                        (rr.uniform(-18, 18) * big, rr.uniform(-6, 6) * big, rr.uniform(-2, 5) * big), m, root,
                        coll=coll, segs=16)
            sp.scale = (1.3, 1.0, 0.7)
            if hasattr(sp, "visible_shadow"):
                sp.visible_shadow = False


def night_light(name, loc, power=300, color="#FFB25A", radius=0.4, coll=None):
    """Lamp that is on only in moods with night=True (see mood)."""
    l = C.point(name if name.startswith("nl_") else "nl_" + name, loc, 0, color, radius=radius)
    l["night_power"] = power
    return l


# =============================================================================== camera effects
def shake(tgt, f0, f1, amp=0.05, freq=6):
    """Shake: noise on the position of the aimed TARGET (the camera tracks it), between f0 and f1."""
    if not (tgt.animation_data and tgt.animation_data.action):
        key(tgt, f0, loc=tuple(tgt.location))
    for fc in C._fcurves(tgt.animation_data.action):
        if fc.data_path == "location":
            nz = fc.modifiers.new("NOISE")
            nz.strength = amp
            nz.scale = 30 / max(freq, 0.1)
            nz.phase = f0 * 7.3 + fc.array_index * 13
            nz.use_restricted_range = True
            nz.frame_start = f0
            nz.frame_end = f1
            nz.blend_in = min(2, (f1 - f0) / 3)
            nz.blend_out = min(4, (f1 - f0) / 3)


def handheld(tgt, n, amp=0.025):
    """Light hand-held float over the whole shot (life, not a shake)."""
    shake(tgt, 1, n, amp=amp, freq=0.8)


def punch(cam, frames, k=1.05):
    """Small zoom punch (the focal length jumps then comes back) on each given frame."""
    L0 = cam.data.lens
    for f in frames:
        cam.data.lens = L0
        cam.data.keyframe_insert("lens", frame=f - 1)
        cam.data.lens = L0 * k
        cam.data.keyframe_insert("lens", frame=f + 1)
        cam.data.lens = L0
        cam.data.keyframe_insert("lens", frame=f + 6)


def impact(cam, tgt, f, amp=0.07, k=1.05, lines=False):
    """A hit: zoom punch + short shake (+ speed lines)."""
    punch(cam, [f], k)
    shake(tgt, f, f + 8, amp=amp, freq=10)
    if lines:
        FX.speed_lines(cam, f - 1, f + 8, n=22, inner=0.42)


def beat_fx(cam, tgt, frames, k=1.05, amp=0.06, lines=True, n=26):
    """Rhythm effect on a series of beats (e.g. the frames from x.fm()): punch + shake on each beat, speed lines
    over the whole series."""
    punch(cam, frames, k)
    for f in frames:
        shake(tgt, f, f + 6, amp=amp, freq=10)
    if lines:
        FX.speed_lines(cam, frames[0] - 1, frames[-1] + 8, n=n, inner=0.42)


def cam_overlay(cam, png, dist=0.3, unlit=True):
    """Full-frame image stuck in front of the lens (binoculars mask, vignette, phone screen frame...)."""
    lens = cam.data.lens
    hh = dist * 18 / lens * 1.04
    hw = hh * 1080 / 1920 * 1.04
    d = decal("cam_overlay", png, (2 * hw, 2 * hh), (0, 0, -dist), cam, rot=(D(-90), 0, 0), unlit=unlit)
    return d


def fade(cam, f0, f1=None, color="#000000"):
    """Full frame of one colour (black = cut to black, white = flash): fades in from f0 to f1 (or at once)."""
    lens = cam.data.lens
    dist = 0.25
    hh = dist * 18 / lens * 1.1
    m = flat(color, alpha=0.999, name=f"fade_{color}")
    b = box("cam_fade", (2 * hh, 0.001, 2 * hh), (0, 0, -dist), m, cam, rot=(D(-90), 0, 0), bevel=0)
    key_visible(b, 0, False)
    key_visible(b, f0, True)
    if f1:
        C.key_flat(m, f0, alpha=0.0)
        C.key_flat(m, f1, alpha=1.0)
    return b


def fade_black(cam, f0, f1=None):
    return fade(cam, f0, f1)


# =============================================================================== gestures
def talk(ch, f0, f1, faces=("smile", "neutral"), every=7, amp=6, seed=1):
    """Talking: small head nods + alternating two faces (mouth open / closed)."""
    r = random.Random(seed)
    f, k = f0, 0
    while f < f1:
        ch.pose(f, neck=(r.uniform(-amp, amp * 0.5), 0, r.uniform(-amp, amp)))
        if faces and faces[k % len(faces)] in ch.faces:
            ch.set_face(f, faces[k % len(faces)])
        k += 1
        f += every + r.randint(-2, 2)


def nod(ch, f0, n=2, amp=14):
    """Nods n times from f0 (8 frames per nod)."""
    for k in range(n):
        ch.pose(f0 + k * 8, neck=(0, 0, 0))
        ch.pose(f0 + k * 8 + 4, neck=(amp, 0, 0))
    ch.pose(f0 + n * 8, neck=(0, 0, 0))


def wave(ch, f0, f1, side="L", amp=25):
    """Waves with one raised arm from f0 to f1."""
    sg = 1 if side == "L" else -1
    f, k = f0, 0
    while f < f1:
        ch.pose(f, **{"arm" + side: (-160, 0, sg * (amp if k % 2 else -5))})
        k += 1
        f += 6
    ch.pose(f1 + 6, **{"arm" + side: (0, 0, sg * 3)})


def point(ch, f0, side="R", up=0, hold_to=None):
    """Arm stretched forward (pointing), up = angle upwards (degrees); held until hold_to."""
    ch.pose(f0 - 5, **{"arm" + side: (0, 0, 0)})
    ch.pose(f0, **{"arm" + side: (-90 - up, 0, 0)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-88 - up, 0, 0)})


def arms(ch, f, L=(0, 0, 3), R=(0, 0, -3)):
    ch.pose(f, armL=L, armR=R)


def cheer(chs, f0, f1, seed=2):
    """Crowd cheer: both arms up and little jumps, out of phase."""
    r = random.Random(seed)
    for ch in chs:
        f = f0 + r.randint(0, 6)
        up = True
        while f < f1:
            a = -165 if up else -120
            ch.pose(f, armL=(a, 0, 18), armR=(a, 0, -18))
            key(ch.hips, f, loc=(0, 0, 0.72 * ch.s + (0.1 * ch.s if up else 0)))
            up = not up
            f += r.randint(6, 9)


def clap(chs, f0, f1, seed=3):
    """Clapping hands in front of the chest."""
    r = random.Random(seed)
    for ch in chs:
        f = f0 + r.randint(0, 5)
        k = 0
        while f < f1:
            ch.pose(f, armL=(-75, 0, -28 if k % 2 else -8), armR=(-75, 0, 28 if k % 2 else 8))
            k += 1
            f += 4


def laugh(chs, f0, f1, seed=3, face="laugh"):
    """Laughing: head thrown back, shoulders shaking, laugh face."""
    r = random.Random(seed)
    for ch in chs:
        if face in ch.faces:
            ch.set_face(f0, face)
        f = f0 + r.randint(0, 4)
        k = 0
        while f < f1:
            ch.pose(f, neck=(-18 if k % 2 else -8, 0, 0), armL=(-20, 0, 30 if k % 2 else 20),
                    armR=(-95 if r.random() < 0.3 else -20, 0, -20))
            key(ch.hips, f, loc=(0, 0, 0.72 * ch.s + (0.03 * ch.s if k % 2 else 0)))
            k += 1
            f += 4


def idle_all(chs, f0, f1, seed=5):
    """Breathing + small glances for a crowd (nobody is frozen). See also alive()."""
    r = random.Random(seed)
    for ch in chs:
        ch.idle(f0, f1)
        f = f0 + r.randint(0, 20)
        while f < f1:
            ch.pose(f, neck=(r.uniform(-6, 6), 0, r.uniform(-18, 18)))
            f += r.randint(20, 40)


def blink(ch, frames, base=None):
    """Blinks: the "closed" face for 3 frames at each given frame, then back."""
    if "closed" not in ch.faces:
        return
    for f in frames:
        cur = base or ch.current_face
        ch.set_face(f, "closed")
        ch.set_face(f + 3, cur)


def turn(ch, f0, f1, rz0, rz1, loc=None):
    """Turns on the spot from rz0 to rz1 (radians)."""
    p = tuple(loc) if loc else tuple(ch.root.location)
    key(ch.root, f0, loc=p, rot=(0, 0, rz0))
    key(ch.root, f1, loc=p, rot=(0, 0, rz1))
    smooth(ch.root)


def crouch(ch, f, depth=0.25, lean=20):
    """Crouching (rigid legs, so: hips low, legs forward, torso leaning)."""
    S = ch.s
    key(ch.hips, f, loc=(0, 0, (0.72 - depth) * S), rot=(D(lean), 0, 0))
    ch.pose(f, legL=(-70, 0, 0), legR=(-70, 0, 0))


def stand(ch, f):
    """Back to standing (after crouch / sit)."""
    key(ch.hips, f, loc=(0, 0, 0.72 * ch.s), rot=(0, 0, 0))
    ch.pose(f, legL=(0, 0, 0), legR=(0, 0, 0))


def sit(ch, f, seat_h=0.45):
    """Sitting on a seat of height seat_h: hips at seat level, legs horizontal."""
    S = ch.s
    key(ch.hips, f, loc=(0, 0, seat_h + 0.02 * S), rot=(0, 0, 0))
    ch.pose(f, legL=(-90, 0, 0), legR=(-90, 0, 0), armL=(-30, 0, 5), armR=(-30, 0, -5))


def run(ch, f0, f1, p0, p1, step=6):
    """Runs from p0 to p1 (bigger swing, faster steps)."""
    ch.walk(f0, f1, p0, p1, step_frames=step, swing=36, run=True)


def crawl(ch, f0, f1, p0, p1, period=12):
    """Crawling (under a fence...): lying on the belly, arms and legs alternating."""
    rz = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
    key(ch.root, f0, loc=p0, rot=(0, 0, rz))
    key(ch.root, f1, loc=p1, rot=(0, 0, rz))
    linear(ch.root)
    S = ch.s
    f, k = f0, 0
    while f <= f1:
        key(ch.hips, f, loc=(0, 0, 0.22 * S), rot=(D(-88), 0, 0))
        s = 1 if k % 2 else -1
        ch.pose(f, armL=(-170 + 25 * s, 0, 10), armR=(-170 - 25 * s, 0, -10), legL=(20 * s, 0, 0), legR=(-20 * s, 0, 0),
                neck=(60, 0, 0))
        k += 1
        f += period // 2


def climb(ch, f0, f1, p0, p1, period=10):
    """Climbing (a tree, a ladder, a bin): arms and legs alternating while going up."""
    key(ch.root, f0, loc=p0)
    key(ch.root, f1, loc=p1)
    linear(ch.root)
    f, k = f0, 0
    while f <= f1:
        s = 1 if k % 2 else -1
        ch.pose(f, armL=(-150 + 30 * s, 0, 8), armR=(-150 - 30 * s, 0, -8), legL=(-50 + 40 * s, 0, 0),
                legR=(-50 - 40 * s, 0, 0))
        k += 1
        f += period // 2


def aim(ch, f, bow=None):
    """Archery pose: left arm stretched (bow), right arm bent towards the cheek (string)."""
    ch.pose(f, armL=(-90, 0, -10), armR=(-90, 0, 50), neck=(0, 0, 0))


def release(ch, f):
    """Releases the bow string (after aim)."""
    ch.pose(f, armR=(-80, 0, 75))
    ch.pose(f + 6, armR=(-60, 0, 40))


def fly(ob, f0, f1, p0, p1, arc=0.0, spin=False):
    """Thrown object (ball, arrow, hat...) from p0 to p1, with an upward curve (arc); hidden before f0."""
    key_visible(ob, 0, False)
    key_visible(ob, f0, True)
    key(ob, f0, loc=p0)
    if arc:
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 + arc)
        key(ob, (f0 + f1) // 2, loc=mid)
    key(ob, f1, loc=p1)
    linear(ob)
    if spin:
        key(ob, f0, rot=(0, 0, 0))
        key(ob, f1, rot=(0, D(720), 0))


# =============================================================================== particles and crowds
def confetti(center, f0, n=70, spread=7.0, seed=5, dur=60, h=6.0, cols=None):
    """Confetti falling from h metres above center, starting around f0."""
    r = random.Random(seed)
    cols = cols or ["#FF4F7A", "#FFD23F", "#3FA9F5", "#5CC98A", "#B07CF0", "#FF9F43"]
    for k in range(n):
        x, y, z = center[0] + r.uniform(-spread, spread), center[1] + r.uniform(-spread, spread), center[2] + h
        c = box(f"conf{k}", (0.12, 0.06, 0.01), (x, y, z), flat(r.choice(cols), strength=1.2), bevel=0)
        fs = f0 + r.randint(-20, 10)
        key(c, fs, loc=(x, y, z + r.uniform(0, 2)), rot=(r.uniform(0, 6), r.uniform(0, 6), 0))
        key(c, fs + dur, loc=(x + r.uniform(-1.5, 1.5), y + r.uniform(-1.5, 1.5), center[2] + r.uniform(0, 1)),
            rot=(r.uniform(8, 20), r.uniform(8, 20), r.uniform(0, 6)))
        linear(c)


def motes(center, n=60, spread=(8, 8, 4), color="#FFE7C0", seed=6, size=0.03, n_frames=200, drift=0.6,
          strength=2.0):
    """Dust / pollen / embers floating in the light."""
    r = random.Random(seed)
    m = emissive(color, strength)
    for k in range(n):
        p = (center[0] + r.uniform(-spread[0], spread[0]), center[1] + r.uniform(-spread[1], spread[1]),
             center[2] + r.uniform(0, spread[2]))
        s = sphere(f"mote{k}", size * r.uniform(0.6, 1.4), p, m, segs=6)
        if hasattr(s, "visible_shadow"):
            s.visible_shadow = False
        key(s, 1, loc=p)
        key(s, n_frames, loc=(p[0] + r.uniform(-drift, drift), p[1] + r.uniform(-drift, drift),
                              p[2] + r.uniform(-drift, drift) * 0.5))
        linear(s)


def smoke(loc, f0, f1, n=8, color="#6E6A72", seed=1, size=0.6, rise=6.0, alpha=0.55):
    """Chimney smoke: balls that rise, grow and fade (looping over the shot)."""
    r = random.Random(seed)
    m = mat(color, rough=0.95, alpha=alpha)
    span = max(1, f1 - f0)
    for k in range(n):
        s = sphere(f"smoke{seed}_{k}", size, loc, m, segs=10)
        if hasattr(s, "visible_shadow"):
            s.visible_shadow = False
        ph = f0 - int(span * k / n)
        key(s, ph, loc=loc, scale=0.4)
        key(s, ph + span, loc=(loc[0] + r.uniform(-1.5, 1.5), loc[1] + r.uniform(0.5, 2.0), loc[2] + rise),
            scale=r.uniform(1.6, 2.4))
        linear(s)
        for fc in C._fcurves(s.animation_data.action):
            fc.modifiers.new("CYCLES")


def rows(builder, n, x0, x1, y_front, y_step, seed, cols=6, rot_z=math.pi, jitter=0.3, prefix="R"):
    """Crowd in rows: builder(name, seed, loc, rot_z) -> character (seen from behind when rot_z = pi and the
    stage is towards +Y)."""
    r = random.Random(seed)
    out = []
    for k in range(n):
        x = x0 + (k % cols + r.uniform(-jitter, jitter)) * (x1 - x0) / max(1, cols - 1)
        y = y_front - (k // cols) * y_step + r.uniform(-jitter, jitter)
        out.append(builder(f"{prefix}{seed}_{k}", seed * 97 + k, (x, y, 0.0), rot_z + r.uniform(-0.2, 0.2)))
    return out


# =============================================================================== shot helpers (used by every shots.py)
def cam_path(x, keys, ease=True):
    """Camera with several keys: keys = [(frame or fraction, loc, target, lens), ...]. A float frame is a fraction
    of the shot (0.5 = middle), an int is a frame. ease=False keeps a constant speed (fast push-ins, fly-ins)."""
    f0, loc0, tgt0, lens0 = keys[0]
    cam, t = C.camera("Cam", lens0, loc0, tgt0)
    for fr, loc, tgt, lens in keys:
        f = x.f(fr) if isinstance(fr, float) else fr
        key(cam, f, loc=loc)
        key(t, f, loc=tgt)
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
    (smooth if ease else linear)(cam)
    (smooth if ease else linear)(t)
    return cam, t


BLINKABLE = ("neutral", "smile", "sad", "determined", "angry", "worried", "curious", "proud", "scared")


def alive(chs, f0, f1, seed=5, look=True, blink=True, idle=True):
    """Nobody is frozen: breathing, glances, weight shifting from one leg to the other, blinks ("closed" face)."""
    r = random.Random(seed)
    for ch in chs:
        if idle:
            ch.idle(f0, f1)
        if look:
            f = f0 + r.randint(4, 18)
            while f < f1:
                ch.pose(f, neck=(r.uniform(-6, 6), 0, r.uniform(-16, 16)))
                f += r.randint(20, 38)
        if idle:
            f, k = f0, r.randint(0, 1)
            while f < f1 + 30:
                key(ch.hips, f, rot=(0, D(1.5 if k % 2 else -1.5), 0))
                k += 1
                f += r.randint(26, 40)
        if blink and "closed" in ch.faces:
            f = f0 + r.randint(10, 30)
            cur = getattr(ch, "_face0", ch.current_face)
            while f < f1 - 4:
                if cur in BLINKABLE:
                    ch.set_face(f, "closed")
                    ch.set_face(f + 3, cur)
                f += r.randint(45, 80)


def hide(*names):
    """Hides objects (and their children) for this shot only, e.g. a lamp post in front of the lens."""
    for nm in names:
        ob = bpy.data.objects.get(nm)
        if ob:
            for o in [ob] + list(ob.children_recursive):
                o.hide_render = True


def fill_light(name, src, dst, power=300, color="#FFE6C8", size=2.5):
    """Area fill light at src aimed at dst, on the camera side: faces are never in the dark. Outdoors in full sun,
    keep it low (150-400 W) or faces burn out."""
    dx, dy, dz = dst[0] - src[0], dst[1] - src[1], dst[2] - src[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    rot = (math.acos(max(-1.0, min(1.0, -dz / L))), 0.0, math.atan2(-dx, dy))
    return C.area(name, src, rot, power, color, size=size)
