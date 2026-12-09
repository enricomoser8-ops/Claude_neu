"""Blocky characters (Roblox R6 style): rigid blocks on pivots, 2D faces, clothes painted on images.

Skeleton (class Blocky): ch.root (position, rot_z) > ch.hips > torso, ch.neck > head, shoulders (ch.limbs["armL"],
["armR"]) > arm + hand, hips (ch.limbs["legL"], ["legR"]) > leg + shoe. ch.s = scale (adult 1.05-1.2 = about 2.3 m
tall, kid 0.75-0.86, toddler 0.52). The hand is at z = -0.74 * s under the shoulder.
Conventions: the character faces -Y when rot_z = 0; arm "L" is on the +X side; rotations in DEGREES in pose():
arm forward = negative X (-90 horizontal, -165 raised), positive Z on the right arm = towards the body.

How a character is made (see starter_people.py):
1. body(name, s, skin, (front, back, side), arm=, leg=, ...) : the Blocky + clothes images (box_tex_mat) + faces
   (one decal per expression: assets/textures/face_<prefix>_<expr>.png, swapped by ch.set_face(frame, expr));
2. relief only where it changes the silhouette: hair, collars, belt, cuffs, watch, real shoes, glasses frames,
   beard, cap...; everything parented to ch.neck / ch.hips / ch.limbs so it follows the animation.
A missing expression is an EMPTY face: use face(ch, f, expr), which falls back to the nearest expression.
"""
import math
import random

import bpy

from .core import box, cone, cylinder, empty, sphere, mat, emissive, key, key_visible, linear, smooth, _link
from .tex import box_tex_mat, decal, image_mat

D = math.radians
BLACK = "#15151B"
WHITE = "#F6F6F2"


# =============================================================================== the skeleton


class Blocky:
    """The rig. Use body() to build a dressed character with faces; Blocky alone gives plain colour blocks."""

    def __init__(self, name, s=1.0, skin="#FFCF9E", shirt="#FF7A1A", pants="#2B3A67", shoes="#F2F2F2",
                 loc=(0, 0, 0), rot_z=0.0, coll=None):
        self.name, self.s, self.coll = name, s, coll
        self.m_skin, self.m_shirt = mat(skin, rough=0.42), mat(shirt, rough=0.62, noise=0.06)
        self.m_pants, self.m_shoes = mat(pants, rough=0.65, noise=0.08), mat(shoes, rough=0.45)
        S = s
        self.root = empty(f"{name}", loc, coll=coll)
        self.root.rotation_euler = (0, 0, rot_z)
        self.hips = empty(f"{name}_hips", (0, 0, 0.72 * S), self.root, coll)
        self.torso = box(f"{name}_torso", (0.74 * S, 0.37 * S, 0.74 * S), (0, 0, 0.37 * S), self.m_shirt,
                         self.hips, coll=coll)
        self.neck = empty(f"{name}_neck", (0, 0, 0.74 * S), self.hips, coll)
        self.head = box(f"{name}_head", (0.58 * S, 0.5 * S, 0.5 * S), (0, 0, 0.27 * S), self.m_skin,
                        self.neck, bevel=0.08 * S, coll=coll)
        self.limbs = {}
        for side, sx in (("L", 1), ("R", -1)):
            sh = empty(f"{name}_shoulder{side}", (sx * 0.555 * S, 0, 0.7 * S), self.hips, coll)
            box(f"{name}_arm{side}", (0.36 * S, 0.37 * S, 0.74 * S), (0, 0, -0.33 * S), self.m_shirt, sh,
                coll=coll)
            box(f"{name}_hand{side}", (0.34 * S, 0.35 * S, 0.16 * S), (0, 0, -0.74 * S), self.m_skin, sh,
                coll=coll)
            hp = empty(f"{name}_hip{side}", (sx * 0.185 * S, 0, 0.0), self.hips, coll)
            box(f"{name}_leg{side}", (0.36 * S, 0.37 * S, 0.62 * S), (0, 0, -0.31 * S), self.m_pants, hp,
                coll=coll)
            box(f"{name}_shoe{side}", (0.37 * S, 0.42 * S, 0.14 * S), (0, -0.02 * S, -0.66 * S), self.m_shoes,
                hp, coll=coll)
            self.limbs["arm" + side] = sh
            self.limbs["leg" + side] = hp
        self.faces = {}
        self.current_face = None

    # ------------------------------------------------------------ face
    def set_face(self, frame, expr):
        """Shows expression expr from this frame on (hides the others). Prefer face(ch, f, e): safe fallback."""
        for n, g in self.faces.items():
            key_visible(g, frame, n == expr)
        self.current_face = expr

    # ------------------------------------------------------------ poses
    def pose(self, frame, **rots):
        """Keys rotations in degrees: armL=(x, y, z), armR, legL, legR, neck, hips."""
        targets = dict(self.limbs, neck=self.neck, hips=self.hips)
        for k, v in rots.items():
            ob = targets[k]
            key(ob, frame, rot=tuple(D(a) for a in v))

    def place(self, frame, loc, rot_z=None):
        """Keys the position (and heading) of the whole character."""
        key(self.root, frame, loc=loc, rot=(0, 0, rot_z) if rot_z is not None else None)

    def idle(self, f0, f1):
        """Light breathing, arms down (also resets the limbs at f0)."""
        self.pose(f0, armL=(0, 0, 3), armR=(0, 0, -3), legL=(0, 0, 0), legR=(0, 0, 0), neck=(0, 0, 0))
        f = f0
        up = True
        while f < f1:
            key(self.hips, f, loc=(0, 0, 0.72 * self.s + (0.012 * self.s if up else 0)))
            up = not up
            f += 24
        smooth(self.hips)

    def walk(self, f0, f1, p0, p1, step_frames=8, swing=32, run=False):
        """Walks (or runs) from p0 to p1 between f0 and f1, facing the direction of travel."""
        import math as _m
        from . import core as _core
        rz = _m.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
        key(self.root, f0, loc=p0, rot=(0, 0, rz))
        key(self.root, f1, loc=p1, rot=(0, 0, rz))
        # shot cut in the middle of the walk (bind(..., no_stop_cut=True)): keep walking past the cut, no stop
        n_cut = getattr(_core, "SHOT_N", None)
        settle = True
        if n_cut and f1 >= n_cut - 2 and f1 > f0:
            ext = 45
            p2 = tuple(b + (b - a) / (f1 - f0) * ext for a, b in zip(p0, p1))
            key(self.root, f1 + ext, loc=p2, rot=(0, 0, rz))
            f1 = f1 + ext
            settle = False
        linear(self.root)
        sw = swing * (1.5 if run else 1.0)
        f, sgn = f0, 1
        while f <= f1:
            self.pose(f, legL=(sgn * sw, 0, 0), legR=(-sgn * sw, 0, 0),
                      armL=(-sgn * sw * 0.8, 0, 3), armR=(sgn * sw * 0.8, 0, -3))
            key(self.hips, f, loc=(0, 0, 0.72 * self.s))
            if f + step_frames // 2 <= f1:
                key(self.hips, f + step_frames // 2, loc=(0, 0, 0.72 * self.s + 0.04 * self.s))
            sgn = -sgn
            f += step_frames
        if settle:
            self.pose(f1, legL=(0, 0, 0), legR=(0, 0, 0), armL=(0, 0, 3), armR=(0, 0, -3))


def hexcol_mul(h, k):
    """Hex colour multiplied by k (darker < 1 < lighter)."""
    h = h.lstrip("#")
    c = [min(255, int(int(h[i:i + 2], 16) * k)) for i in (0, 2, 4)]
    return "#%02X%02X%02X" % tuple(c)


# =============================================================================== body, clothes images, faces


def _dress(ch, torso_front, torso_back=None, torso_side=None, sleeve=None, leg=None, shirt_top=None,
           pants_top=None, sleeve_is_skin=False):
    """Puts clothes images on an existing Blocky (torso front/back/side, sleeves, legs)."""
    O = {o.name: o for o in ch.root.children_recursive}
    tm = box_tex_mat(torso_front, torso_back, torso_side, top=shirt_top or "#888888")
    O[f"{ch.name}_torso"].data.materials[0] = tm
    if sleeve:
        sm = box_tex_mat(sleeve, sleeve, sleeve, top=shirt_top or "#888888")
        for s in ("L", "R"):
            O[f"{ch.name}_arm{s}"].data.materials[0] = sm
    if leg:
        lm = box_tex_mat(leg, leg, leg, top=pants_top or "#333333")
        for s in ("L", "R"):
            O[f"{ch.name}_leg{s}"].data.materials[0] = lm


def face_decals(ch, prefix, exprs, default="neutral"):
    """One decal per expression on the front of the head (face_<prefix>_<expr>.png, 0.44 x 0.36 m at scale 1);
    ch.set_face(frame, expr) swaps them."""
    S = ch.s
    ch.faces = {}
    for e in exprs:
        d = decal(f"{ch.name}_face_{e}", f"face_{prefix}_{e}.png", (0.44 * S, 0.36 * S),
                  (0, -0.2585 * S, 0.27 * S), ch.neck, coll=ch.coll, rough=0.5)
        ch.faces[e] = d
        key_visible(d, 0, e == default)
    ch.current_face = default
    return ch


def add_faces(ch, prefix, exprs):
    """Adds expressions (from another set of face images) to a character that already has faces."""
    S = ch.s
    for e in exprs:
        if e in ch.faces:
            continue
        d = decal(f"{ch.name}_face_{e}", f"face_{prefix}_{e}.png", (0.44 * S, 0.36 * S),
                  (0, -0.2585 * S, 0.27 * S), ch.neck, coll=ch.coll, rough=0.5)
        ch.faces[e] = d
        key_visible(d, 0, False)
    return ch


def body(name, s, skin, torso, arm=None, leg=None, top="#888888", pants_top="#333333", short_sleeve=None,
         faces=("kid", ("neutral",)), default="neutral", loc=(0, 0, 0), rot_z=0.0, coll=None):
    """Dressed character with faces. torso = (front, back, side) images; arm = long-sleeve image (whole arm) or
    None (bare arms, skin); short_sleeve = short-sleeve image (block around the upper arm); leg = leg image;
    top / pants_top = colour of the top faces of torso / legs; faces = (prefix, [expressions]) for
    face_<prefix>_<expr>.png; default = first expression shown. ch.z0 = 0 (height of the soles)."""
    ch = Blocky(name, s, skin=skin, shirt=top, pants="#333333", shoes="#F2F2F2", loc=loc, rot_z=rot_z, coll=coll)
    O = {o.name: o for o in ch.root.children_recursive}
    f, b, sd = torso
    O[f"{name}_torso"].data.materials[0] = box_tex_mat(f, b, sd, top=top)
    skin_m = mat(skin, rough=0.45)
    for side in ("L", "R"):
        O[f"{name}_arm{side}"].data.materials[0] = (box_tex_mat(arm, arm, arm, top=top) if arm else skin_m)
        if leg:
            O[f"{name}_leg{side}"].data.materials[0] = box_tex_mat(leg, leg, leg, top=pants_top)
        if short_sleeve:
            S = s
            box(f"{name}_sleeve{side}", (0.39 * S, 0.395 * S, 0.27 * S), (0, 0, -0.12 * S),
                box_tex_mat(short_sleeve, short_sleeve, short_sleeve, top=top), ch.limbs["arm" + side],
                bevel=0.04 * S, coll=coll)
    face_decals(ch, faces[0], list(faces[1]), default=default)
    ch.z0 = 0.0
    return ch


def short_sleeves(ch, color, skin):
    """T-shirt: arms in skin colour + a short sleeve block in relief."""
    S = ch.s
    O = {o.name: o for o in ch.root.children_recursive}
    for sd in ("L", "R"):
        O[f"{ch.name}_arm{sd}"].data.materials[0] = mat(skin, rough=0.45)
        box(f"{ch.name}_sleeve{sd}", (0.38 * S, 0.39 * S, 0.26 * S), (0, 0, -0.12 * S), mat(color, rough=0.65),
            ch.limbs["arm" + sd], bevel=0.04 * S, coll=ch.coll)


ALT = {"angry": ["determined", "shock"], "determined": ["angry", "neutral"], "excited": ["smile", "laugh"],
       "laugh": ["smile", "excited"], "scared": ["shock", "sad"], "shock": ["scared", "excited"],
       "sad": ["neutral"], "worried": ["scared", "sad"], "proud": ["smile"], "curious": ["neutral"],
       "talk": ["smile"], "closed": ["neutral"], "smirk": ["smile"], "deadpan": ["neutral"]}


def nearest(ch, e):
    """The expression itself if the character has it, else the closest one it has (never an empty face)."""
    if e in ch.faces:
        return e
    for a in ALT.get(e, []) + ["neutral", "smile"]:
        if a in ch.faces:
            return a
    return next(iter(ch.faces))


def face(ch, f, e):
    """Sets expression e at frame f (or the nearest expression the character has)."""
    ch.set_face(max(0, f), nearest(ch, e))


# =============================================================================== shapes


def frustum(name, r1, r2, depth, loc=(0, 0, 0), material=None, parent=None, rot=(0, 0, 0), verts=24, coll=None):
    """Truncated cone (skirt, cake, hat, pot, lamp shade) with UVs; r1 = bottom radius, r2 = top radius."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r1, radius2=r2, depth=depth, calc_uvs=True)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    _link(ob, coll)
    if parent:
        ob.parent = parent
    if material:
        me.materials.append(material)
    return ob


def bumpy(ob, strength=0.04, scale=0.25):
    """Bumpy relief (curly hair, foliage, rocks): displacement by a "clouds" noise."""
    tex = bpy.data.textures.get(f"bumpy_{scale}") or bpy.data.textures.new(f"bumpy_{scale}", "CLOUDS")
    tex.noise_scale = scale
    mod = ob.modifiers.new("bumps", "DISPLACE")
    mod.texture = tex
    mod.strength = strength
    mod.mid_level = 0.5
    return ob


# =============================================================================== hair


def hair_spiky(ch, color="#6B3A1E", seed=3, n=16, cap=False):
    """Spiky hair (pyramid strands in relief, three tones). cap=True: only the base (to wear under a cap)."""
    r = random.Random(seed)
    S = ch.s
    m1 = mat(color, rough=0.55, noise=0.08)
    m2 = mat(hexcol_mul(color, 0.78), rough=0.55)
    m3 = mat(hexcol_mul(color, 1.25), rough=0.55)
    box(f"{ch.name}_hair_base", (0.62 * S, 0.54 * S, 0.12 * S), (0, 0.02 * S, 0.52 * S), m1, ch.neck, coll=ch.coll)
    box(f"{ch.name}_hair_back", (0.62 * S, 0.14 * S, 0.36 * S), (0, 0.22 * S, 0.38 * S), m1, ch.neck, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_hair_side{sx}", (0.08 * S, 0.42 * S, 0.2 * S), (sx * 0.3 * S, 0.06 * S, 0.44 * S), m1,
            ch.neck, coll=ch.coll)
    if cap:
        return
    # a row of spikes over the forehead (falling fringe) + spikes on top
    for i in range(6):
        x = (-0.25 + i * 0.1) * S
        cone(f"{ch.name}_fringe{i}", r.uniform(0.07, 0.09) * S, r.uniform(0.14, 0.2) * S,
             (x, -0.25 * S, 0.5 * S), r.choice([m1, m2]), ch.neck, rot=(D(115), r.uniform(-.2, .2), 0))
    for i in range(n):
        x = r.uniform(-0.25, 0.25) * S
        y = r.uniform(-0.2, 0.22) * S
        h = r.uniform(0.12, 0.22) * S
        tilt_x = D(-25) + (y / S) * 1.2
        cone(f"{ch.name}_spike{i}", r.uniform(0.08, 0.11) * S, h, (x, y, 0.58 * S + h * 0.3),
             r.choice([m1, m1, m2, m3]), ch.neck, rot=(tilt_x, (x / S) * 1.4, r.uniform(-.15, .15)))


def hair_messy(ch, color="#5A3415", seed=3):
    """Messy hair: a base + 7 random tufts + a fringe."""
    r = random.Random(seed)
    m = mat(color, rough=0.7)
    S = ch.s
    box(f"{ch.name}_hair_base", (0.6 * S, 0.54 * S, 0.14 * S), (0, 0.01 * S, 0.53 * S), m, ch.neck, coll=ch.coll)
    box(f"{ch.name}_hair_back", (0.6 * S, 0.12 * S, 0.34 * S), (0, 0.23 * S, 0.38 * S), m, ch.neck, coll=ch.coll)
    for i in range(7):
        x = r.uniform(-0.24, 0.24) * S
        y = r.uniform(-0.2, 0.18) * S
        box(f"{ch.name}_tuft{i}", (r.uniform(0.14, 0.22) * S, r.uniform(0.14, 0.22) * S, r.uniform(0.1, 0.18) * S),
            (x, y, (0.6 + r.uniform(0, 0.06)) * S), m, ch.neck, rot=(r.uniform(-.3, .3), r.uniform(-.3, .3), 0),
            coll=ch.coll)
    # fringe
    box(f"{ch.name}_fringe", (0.42 * S, 0.1 * S, 0.12 * S), (0.04 * S, -0.24 * S, 0.47 * S), m, ch.neck,
        rot=(0, D(-8), 0), coll=ch.coll)


def hair_curly(ch, color="#5A3420", seed=1, big=1.0, under_cap=False, n=40):
    """Curly hair in 3 tones (base, shadow, highlight), many bumpy curls of varied sizes. big > 1 = volume;
    under_cap=True keeps the top flat and the forehead free."""
    r = random.Random(seed)
    S = ch.s
    m = mat(color, rough=0.6, noise=0.12)
    m_dk = mat(hexcol_mul(color, 0.72), rough=0.62)
    m_lt = mat(hexcol_mul(color, 1.28), rough=0.5)
    if not under_cap:
        box(f"{ch.name}_hair_base", (0.62 * S, 0.54 * S, 0.12 * S), (0, 0.02 * S, 0.52 * S), m_dk, ch.neck,
            coll=ch.coll)
    box(f"{ch.name}_hair_back", (0.62 * S, 0.14 * S, 0.38 * S), (0, 0.22 * S, 0.37 * S), m_dk, ch.neck,
        coll=ch.coll)
    spots = []
    for k in range(n):
        a = r.uniform(0, 2 * math.pi)
        rad = r.uniform(0.05, 0.32)
        x, y = math.cos(a) * rad, math.sin(a) * rad * 0.9 + 0.03
        z = 0.55 + r.uniform(0.0, 0.1) * big - rad * 0.12
        if under_cap:
            if y < 0.02 and abs(x) < 0.25:
                continue
            z = r.uniform(0.28, 0.5)
            x = math.copysign(max(abs(x), 0.27), x) if y < 0.18 else x
            y = max(y, -0.05) if abs(x) < 0.27 else y
        spots.append((x, y, z, r.uniform(0.075, 0.12)))
    for sx in (-1, 1):                    # tufts above the ears
        for zz in (0.32, 0.42, 0.5):
            spots.append((sx * 0.3, r.uniform(-0.02, 0.14), zz, 0.085))
    for x in (-0.18, -0.06, 0.06, 0.18):  # nape
        spots.append((x, 0.28, 0.3, 0.08))
    if not under_cap:                     # curls falling on the forehead
        for x in (-0.22, -0.11, 0.0, 0.11, 0.22):
            spots.append((x, -0.22, 0.54 + r.uniform(-0.02, 0.02), 0.08))
    for k, (x, y, z, rr) in enumerate(spots):
        mm = r.choice([m, m, m, m_dk, m_lt]) if z > 0.5 else r.choice([m, m_dk])
        sp = sphere(f"{ch.name}_curl{k}", rr * S * big, (x * S, y * S, z * S), mm, ch.neck, coll=ch.coll, segs=12)
        bumpy(sp, 0.016 * S, 0.05)
    return ch


def hair_long(ch, color, seed=1, braid=False, length=0.55, bangs=True):
    """Long hair (shoulders or longer, `length` in m), middle parting; optional braid down the back."""
    S = ch.s
    m = mat(color, rough=0.55, noise=0.1)
    m2 = mat(hexcol_mul(color, 1.25), rough=0.55)
    box(f"{ch.name}_hair_base", (0.63 * S, 0.55 * S, 0.13 * S), (0, 0.02 * S, 0.53 * S), m, ch.neck, coll=ch.coll)
    box(f"{ch.name}_hair_back", (0.64 * S, 0.14 * S, (0.4 + length) * S), (0, 0.24 * S, (0.52 - (0.4 + length) / 2) * S),
        m, ch.neck, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_hair_side{sx}", (0.09 * S, 0.44 * S, (0.3 + length * 0.6) * S),
            (sx * 0.32 * S, 0.05 * S, (0.5 - (0.3 + length * 0.6) / 2) * S), m, ch.neck, coll=ch.coll)
        box(f"{ch.name}_hair_hl{sx}", (0.3 * S, 0.5 * S, 0.03 * S), (sx * 0.15 * S, 0.02 * S, 0.6 * S), m2, ch.neck,
            rot=(0, D(-8 * sx), 0), coll=ch.coll)
    if bangs:
        for sx in (-1, 1):
            box(f"{ch.name}_bang{sx}", (0.28 * S, 0.08 * S, 0.12 * S), (sx * 0.15 * S, -0.24 * S, 0.5 * S), m,
                ch.neck, rot=(0, D(10 * sx), 0), coll=ch.coll)
    if braid:
        for k in range(6):
            sphere(f"{ch.name}_braid{k}", (0.085 - k * 0.006) * S, (0, 0.33 * S, (0.2 - k * 0.12) * S),
                   m if k % 2 else m2, ch.neck, coll=ch.coll, segs=12)
        cylinder(f"{ch.name}_braidtie", 0.05 * S, 0.04 * S, (0, 0.33 * S, -0.52 * S), mat("#E84A5F"), ch.neck,
                 coll=ch.coll)
    return ch


def hair_flat(ch, color, h=0.22):
    """Flat-top cut (a block of height h)."""
    S = ch.s
    m = mat(color, rough=0.7, noise=0.08)
    box(f"{ch.name}_hair_top", (0.6 * S, 0.52 * S, h * S), (0, 0.01 * S, (0.52 + h / 2) * S), m, ch.neck, bevel=0.03,
        coll=ch.coll)
    box(f"{ch.name}_hair_back", (0.6 * S, 0.12 * S, 0.3 * S), (0, 0.22 * S, 0.4 * S), m, ch.neck, coll=ch.coll)


def hair_bowl(ch, color):
    """Bowl cut."""
    S = ch.s
    m = mat(color, rough=0.55, noise=0.08)
    box(f"{ch.name}_bowl", (0.66 * S, 0.58 * S, 0.24 * S), (0, 0.02 * S, 0.53 * S), m, ch.neck, bevel=0.1 * S,
        coll=ch.coll)
    box(f"{ch.name}_bowlfr", (0.62 * S, 0.06 * S, 0.1 * S), (0, -0.26 * S, 0.45 * S), m, ch.neck, bevel=0.02,
        coll=ch.coll)


def short_hair(ch, color="#1A1A1A"):
    """Very short hair (top, back, sides)."""
    S = ch.s
    m = mat(color, rough=0.75)
    box(f"{ch.name}_hairtop", (0.58 * S, 0.52 * S, 0.1 * S), (0, 0.01 * S, 0.53 * S), m, ch.neck, coll=ch.coll)
    box(f"{ch.name}_hairback", (0.58 * S, 0.1 * S, 0.26 * S), (0, 0.23 * S, 0.42 * S), m, ch.neck, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_hairside{sx}", (0.06 * S, 0.4 * S, 0.16 * S), (sx * 0.29 * S, 0.04 * S, 0.45 * S), m,
            ch.neck, bevel=0, coll=ch.coll)


def bun(ch, col, h=0.62, r=0.16):
    """Hair pulled back into a bun on top / at the back of the head."""
    S = ch.s
    hair_flat(ch, col, h=0.12)
    sp = sphere(f"{ch.name}_bun", r * S, (0, 0.12 * S, h * S + 0.06 * S), mat(col, rough=0.55, noise=0.08), ch.neck,
                segs=14, coll=ch.coll)
    bumpy(sp, 0.015, 0.3)
    box(f"{ch.name}_hairback", (0.62 * S, 0.12 * S, 0.3 * S), (0, 0.24 * S, 0.42 * S), mat(col, rough=0.55), ch.neck,
        bevel=0.04 * S, coll=ch.coll)


def hair_band(ch, band="#FFD23F"):
    """Hair band across the top of the head (wear with hair_long)."""
    S = ch.s
    box(f"{ch.name}_hairband", (0.65 * S, 0.1 * S, 0.06 * S), (0, -0.16 * S, 0.585 * S), mat(band, rough=0.4),
        ch.neck, rot=(D(-35), 0, 0), bevel=0.02 * S, coll=ch.coll)


# =============================================================================== face details


def stache3d(ch, color="#5A3420", w=0.16):
    """Small moustache in relief (on top of the drawn face), slightly off the face."""
    S = ch.s
    m = mat(color, rough=0.6)
    for sx in (-1, 1):
        box(f"{ch.name}_stache{sx}", (w * 0.55 * S, 0.035 * S, 0.04 * S), (sx * w * 0.25 * S, -0.27 * S, 0.21 * S), m,
            ch.neck, rot=(0, D(10 * sx), 0), bevel=0.012 * S, coll=ch.coll)


def beard(ch, color="#18140F"):
    """Big bushy beard (2 tones), sideburns, thick moustache and thick eyebrows in relief."""
    S = ch.s
    m = mat(color, rough=0.75, noise=0.12)
    m2 = mat("#2E241A", rough=0.75)
    b = box(f"{ch.name}_beard", (0.62 * S, 0.34 * S, 0.44 * S), (0, -0.1 * S, -0.01 * S), m, ch.neck, bevel=0.12 * S,
            coll=ch.coll)
    bumpy(b, 0.035 * S, 0.08)
    r = random.Random(4)
    for k in range(14):
        x = r.uniform(-0.26, 0.26)
        z = r.uniform(-0.3, 0.08)
        sp = sphere(f"{ch.name}_beardtuft{k}", r.uniform(0.11, 0.16) * S, (x * S, (-0.2 - r.uniform(0, 0.04)) * S,
                                                                            z * S), r.choice([m, m, m2]), ch.neck,
                    coll=ch.coll, segs=12)
        bumpy(sp, 0.02 * S, 0.05)
    for sx in (-1, 1):
        box(f"{ch.name}_sideburn{sx}", (0.07 * S, 0.24 * S, 0.32 * S), (sx * 0.295 * S, -0.03 * S, 0.24 * S), m,
            ch.neck, bevel=0.025 * S, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_stache{sx}", (0.19 * S, 0.07 * S, 0.075 * S), (sx * 0.085 * S, -0.275 * S, 0.215 * S), m,
            ch.neck, rot=(0, D(-12 * sx), 0), bevel=0.03 * S, coll=ch.coll)
    # thick eyebrows in relief
    for sx in (-1, 1):
        box(f"{ch.name}_brow3d{sx}", (0.15 * S, 0.03 * S, 0.045 * S), (sx * 0.11 * S, -0.262 * S, 0.43 * S), m,
            ch.neck, rot=(0, D(-6 * sx), 0), bevel=0.01 * S, coll=ch.coll)


def big_nose(ch, color):
    """Big nose in relief, under the eyes, above the mouth."""
    S = ch.s
    box(f"{ch.name}_nose", (0.13 * S, 0.12 * S, 0.12 * S), (0, -0.3 * S, 0.24 * S), mat(color, rough=0.4), ch.neck,
        bevel=0.04 * S, coll=ch.coll)


def glasses(ch, frame="#2B2B30"):
    """Glasses: frame + almost invisible lenses. Never solid lenses: they would hide the drawn eyes."""
    S = ch.s
    gm = mat(frame, metal=0.4, rough=0.3)
    for sx in (-1, 1):
        box(f"{ch.name}_lens{sx}", (0.15 * S, 0.02 * S, 0.12 * S), (sx * 0.11 * S, -0.27 * S, 0.31 * S),
            mat("#DDEBFF", rough=0.05, alpha=0.3), ch.neck, bevel=0, coll=ch.coll)
        box(f"{ch.name}_rimT{sx}", (0.17 * S, 0.03 * S, 0.025 * S), (sx * 0.11 * S, -0.272 * S, 0.375 * S), gm,
            ch.neck, bevel=0, coll=ch.coll)
        box(f"{ch.name}_rimB{sx}", (0.17 * S, 0.03 * S, 0.02 * S), (sx * 0.11 * S, -0.272 * S, 0.25 * S), gm,
            ch.neck, bevel=0, coll=ch.coll)
    box(f"{ch.name}_bridge", (0.06 * S, 0.03 * S, 0.02 * S), (0, -0.272 * S, 0.36 * S), gm, ch.neck, bevel=0,
        coll=ch.coll)


def shades(ch):
    """Dark sunglasses (one band)."""
    S = ch.s
    m = mat("#121216", rough=0.1, spec=0.9)
    box(f"{ch.name}_shades", (0.5 * S, 0.04 * S, 0.11 * S), (0, -0.275 * S, 0.31 * S), m, ch.neck, bevel=0.02,
        coll=ch.coll)


def earrings(ch, color="#F2C14E", drop=False):
    """Stud earrings (drop=True adds a pearl under each)."""
    S = ch.s
    for sx in (-1, 1):
        sphere(f"{ch.name}_earring{sx}", 0.035 * S, (sx * 0.3 * S, -0.04 * S, 0.14 * S), mat(color, metal=0.9, rough=0.2),
               ch.neck, segs=10, coll=ch.coll)
        if drop:
            sphere(f"{ch.name}_earringd{sx}", 0.03 * S, (sx * 0.3 * S, -0.04 * S, 0.07 * S),
                   mat("#FFFFFF", metal=0.3, rough=0.05, spec=1.0), ch.neck, segs=10, coll=ch.coll)


# =============================================================================== clothes in relief


def tee_collar(ch, color):
    """Round T-shirt collar ring."""
    S = ch.s
    frustum(f"{ch.name}_collar", 0.17 * S, 0.15 * S, 0.05 * S, (0, -0.01 * S, 0.745 * S), mat(color, rough=0.7),
            ch.hips, verts=20, coll=ch.coll)


def shirt_collar(ch, color, open_=False):
    """Shirt collar: a band and two points folded down on each side of the neck (open_=True: wider)."""
    S = ch.s
    m = mat(color, rough=0.6)
    box(f"{ch.name}_collarband", (0.4 * S, 0.3 * S, 0.06 * S), (0, 0.0, 0.76 * S), m, ch.hips, bevel=0.02 * S,
        coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_collarpt{sx}", (0.16 * S, 0.03 * S, 0.12 * S), (sx * 0.1 * S, -0.19 * S, 0.7 * S), m, ch.hips,
            rot=(D(-12), 0, D(-35 * sx if not open_ else -55 * sx)), bevel=0.01 * S, coll=ch.coll)


def hoodie_details(ch, color, pocket=True):
    """Hoodie details in relief: ribbed cuffs and hem (with rib lines), hood collar, kangaroo pocket.
    Add the hood itself and the drawstrings in the character maker (see starter_people.make_hero)."""
    S = ch.s
    rib = mat(hexcol_mul(color, 1.12), rough=0.7)
    line = mat(hexcol_mul(color, 0.85), rough=0.7)
    for side in ("L", "R"):
        arm = ch.limbs["arm" + side]
        box(f"{ch.name}_cuff{side}", (0.375 * S, 0.385 * S, 0.1 * S), (0, 0, -0.64 * S), rib, arm, bevel=0.02 * S,
            coll=ch.coll)
        for k in range(4):
            box(f"{ch.name}_cuffrib{side}{k}", (0.012 * S, 0.39 * S, 0.09 * S), ((-0.13 + k * 0.087) * S, 0,
                                                                                 -0.64 * S), line, arm, bevel=0,
                coll=ch.coll)
    box(f"{ch.name}_hem", (0.755 * S, 0.385 * S, 0.1 * S), (0, 0, 0.05 * S), rib, ch.hips, bevel=0.02 * S,
        coll=ch.coll)
    box(f"{ch.name}_collar", (0.46 * S, 0.3 * S, 0.08 * S), (0, -0.02 * S, 0.76 * S), rib, ch.hips, bevel=0.03 * S,
        coll=ch.coll)
    if pocket:
        box(f"{ch.name}_kpocket", (0.42 * S, 0.02 * S, 0.2 * S), (0, -0.192 * S, 0.22 * S), line, ch.hips, bevel=0,
            coll=ch.coll)
        box(f"{ch.name}_kpocket_in", (0.36 * S, 0.025 * S, 0.15 * S), (0, -0.194 * S, 0.21 * S),
            mat(color, rough=0.62, noise=0.06), ch.hips, bevel=0, coll=ch.coll)


def belt(ch, color="#1C1C22", buckle="#E3C06A"):
    """Belt with a metal buckle."""
    S = ch.s
    box(f"{ch.name}_belt", (0.765 * S, 0.385 * S, 0.075 * S), (0, 0, 0.035 * S), mat(color, rough=0.4), ch.hips,
        bevel=0.01 * S, coll=ch.coll)
    box(f"{ch.name}_buckle", (0.1 * S, 0.03 * S, 0.085 * S), (0, -0.195 * S, 0.035 * S),
        mat(buckle, metal=0.85, rough=0.25), ch.hips, bevel=0.01 * S, coll=ch.coll)


def cuffs(ch, color, z=-0.6, h=0.07):
    """Rolled-up sleeve cuff (a ring around the arm at height z)."""
    S = ch.s
    for side in ("L", "R"):
        box(f"{ch.name}_cuff{side}", (0.385 * S, 0.395 * S, h * S), (0, 0, z * S), mat(color, rough=0.6),
            ch.limbs["arm" + side], bevel=0.02 * S, coll=ch.coll)


def watch(ch, side="R", band="#2B2B30", face="#DDE6F0"):
    """Wrist watch (band + face on the outside of the wrist)."""
    S = ch.s
    arm = ch.limbs["arm" + side]
    box(f"{ch.name}_watchband", (0.375 * S, 0.385 * S, 0.05 * S), (0, 0, -0.62 * S), mat(band, rough=0.5), arm,
        bevel=0.01 * S, coll=ch.coll)
    sx = 1 if side == "L" else -1
    box(f"{ch.name}_watchface", (0.03 * S, 0.12 * S, 0.1 * S), (sx * 0.19 * S, 0, -0.62 * S),
        mat(face, metal=0.6, rough=0.2), arm, bevel=0.01 * S, coll=ch.coll)


def pants_seams(ch, color):
    """Front pocket seams on the legs (when the legs are plain colour, without an image)."""
    S = ch.s
    seam = mat(hexcol_mul(color, 0.75))
    for side, sx in (("L", 1), ("R", -1)):
        hp = ch.limbs["leg" + side]
        box(f"{ch.name}_pocketseam{side}", (0.012 * S, 0.02 * S, 0.16 * S), (sx * 0.1 * S, -0.186 * S, -0.1 * S),
            seam, hp, rot=(0, D(25) * sx, 0), bevel=0, coll=ch.coll)


def skirt(ch, material, r_top=0.42, r_bot=0.62, depth=0.55, tiers=None):
    """Flared skirt on the hips (or a tiered dress: tiers = list of colours)."""
    S = ch.s
    if tiers:
        for k, c in enumerate(tiers):
            frustum(f"{ch.name}_tier{k}", (r_bot - k * 0.08) * S, (r_bot - k * 0.08 - 0.02) * S, 0.2 * S,
                    (0, 0, (-0.08 - (len(tiers) - 1 - k) * 0.0 - k * 0.0 - 0.32 + k * 0.2) * S),
                    mat(c, rough=0.4, noise=0.05), ch.hips, coll=ch.coll)
            # trim at the edge of each tier
            frustum(f"{ch.name}_cream{k}", (r_bot - k * 0.08 + 0.02) * S, (r_bot - k * 0.08 + 0.02) * S, 0.05 * S,
                    (0, 0, (-0.42 + k * 0.2) * S), mat("#FFFFFF", rough=0.5), ch.hips, coll=ch.coll)
        return
    frustum(f"{ch.name}_skirt", r_bot * S, r_top * S, depth * S, (0, 0, (0.06 - depth / 2) * S), material, ch.hips,
            coll=ch.coll)


def shoes(ch, upper="#E84A5F", sole="#F4F5FA", lace="#FFFFFF", toe=None, boot=False):
    """Real shoes: coloured upper, thick sole, round toe cap, laces, heel tab (boot=True: taller)."""
    S = ch.s
    O = {o.name: o for o in ch.root.children_recursive}
    up = mat(upper, rough=0.45)
    for side in ("L", "R"):
        hp = ch.limbs["leg" + side]
        sh = O[f"{ch.name}_shoe{side}"]
        sh.data.materials[0] = up
        if boot:
            sh.scale = (1.0, 1.0, 1.5)
            sh.location[2] -= 0.0
        box(f"{ch.name}_sole{side}", (0.4 * S, 0.47 * S, 0.06 * S), (0, -0.035 * S, -0.72 * S), mat(sole, rough=0.6),
            hp, bevel=0.02 * S, coll=ch.coll)
        box(f"{ch.name}_toe{side}", (0.36 * S, 0.12 * S, 0.1 * S), (0, -0.2 * S, -0.67 * S),
            mat(toe or sole, rough=0.5), hp, bevel=0.035 * S, coll=ch.coll)
        lm = mat(lace, rough=0.6)
        for k in range(3):
            box(f"{ch.name}_lace{side}{k}", (0.16 * S, 0.03 * S, 0.018 * S), (0, (-0.1 + k * 0.055) * S,
                                                                              (-0.585 + k * 0.012) * S), lm, hp,
                rot=(D(18), 0, 0), bevel=0, coll=ch.coll)
        box(f"{ch.name}_heeltab{side}", (0.12 * S, 0.03 * S, 0.1 * S), (0, 0.2 * S, -0.6 * S),
            mat(hexcol_mul(upper, 0.7), rough=0.5), hp, bevel=0.01 * S, coll=ch.coll)


def sneakers(ch, sole="#F4F5FA", stripe="#B9BEC8"):
    """Simple sneakers: sole + two stripes (cheaper than shoes(), for far extras)."""
    S = ch.s
    for side in ("L", "R"):
        hp = ch.limbs["leg" + side]
        box(f"{ch.name}_sole{side}", (0.39 * S, 0.45 * S, 0.06 * S), (0, -0.03 * S, -0.72 * S), mat(sole), hp,
            bevel=0.02 * S, coll=ch.coll)
        for k in range(2):
            box(f"{ch.name}_stripe{side}{k}", (0.38 * S, 0.06 * S, 0.02 * S), (0, (-0.12 + k * 0.08) * S,
                                                                               -0.6 * S), mat(stripe), hp, bevel=0,
                coll=ch.coll)


# =============================================================================== hats


def cap(ch, color, backwards=True, logo=None):
    """Baseball cap (backwards by default: the visor points back). Wear it over hair_spiky(cap=True)."""
    S = ch.s
    m = mat(color, rough=0.6)
    box(f"{ch.name}_cap", (0.6 * S, 0.54 * S, 0.17 * S), (0, 0.01 * S, 0.55 * S), m, ch.neck, coll=ch.coll)
    vy = 0.36 if backwards else -0.36
    box(f"{ch.name}_capvisor", (0.46 * S, 0.24 * S, 0.04 * S), (0, vy * S, 0.48 * S), m, ch.neck, bevel=0.02 * S,
        coll=ch.coll)
    box(f"{ch.name}_capband", (0.62 * S, 0.56 * S, 0.04 * S), (0, 0.01 * S, 0.47 * S), mat("#FFFFFF", rough=0.6),
        ch.neck, bevel=0, coll=ch.coll)


def bucket_hat(ch, col="#7A8A5A"):
    """Fishing bucket hat with three flies pinned on it."""
    S = ch.s
    g = empty(f"{ch.name}_bob", (0, 0.0, 0.6 * S), ch.neck, ch.coll)
    frustum(f"{ch.name}_bob_top", 0.3 * S, 0.34 * S, 0.22 * S, (0, 0.02 * S, 0.1 * S), mat(col, rough=0.85), g,
            verts=20, coll=ch.coll)
    frustum(f"{ch.name}_bob_brim", 0.36 * S, 0.5 * S, 0.1 * S, (0, 0.02 * S, -0.04 * S), mat(col, rough=0.85), g,
            verts=20, coll=ch.coll)
    for k in range(3):                                            # fishing flies
        sphere(f"{ch.name}_fly{k}", 0.03 * S, (-0.2 * S + k * 0.2 * S, -0.3 * S, 0.08 * S),
               mat(["#E0463A", "#F2D04A", "#3A8AC8"][k]), g, segs=6, coll=ch.coll)
    return g


def helmet(ch, color="#F2F4F7"):
    """Round helmet with a dark visor (astronaut, guard, racer)."""
    S = ch.s
    m = mat(color, rough=0.25, spec=0.6)
    box(f"{ch.name}_helmet", (0.68 * S, 0.6 * S, 0.34 * S), (0, 0.02 * S, 0.5 * S), m, ch.neck, bevel=0.12 * S,
        coll=ch.coll)
    box(f"{ch.name}_visor", (0.6 * S, 0.06 * S, 0.17 * S), (0, -0.29 * S, 0.33 * S), mat("#14161C", rough=0.05, spec=1.0),
        ch.neck, bevel=0.04 * S, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_ear{sx}", (0.06 * S, 0.3 * S, 0.3 * S), (sx * 0.34 * S, 0.02 * S, 0.3 * S), m, ch.neck,
            bevel=0.04 * S, coll=ch.coll)


# =============================================================================== things in hand


def hold(ch, obj, side="R", loc=(0, 0, -0.78), rot=(0, 0, 0)):
    """Puts an object in the hand (parent = shoulder pivot; the hand is at z = -0.74 * s). loc is in units of
    ch.s. An object held with the arm raised (-165) needs rot=(D(165), 0, 0) to stay upright (or hold_up)."""
    obj.parent = ch.limbs["arm" + side]
    S = ch.s
    obj.location = (loc[0] * S, loc[1] * S, loc[2] * S)
    obj.rotation_euler = rot
    return obj


def hold_up(ch, obj, side, keys, loc=(0.0, -0.1, -0.98)):
    """Object in the hand that stays upright while the arm moves: keys = [(frame, arm X angle, arm Z angle,
    tilt)]; the object gets the inverse of the arm rotation (+ tilt: drinking, pouring)."""
    hold(ch, obj, side, loc=loc)
    for f, ax, az, tilt in keys:
        ch.pose(f, **{"arm" + side: (ax, 0, az)})
        key(obj, f, rot=(D(-ax - tilt), 0, 0))


def leash(name, a_obj, b_obj, coll=None, color="#E84A5F"):
    """Taut rope between two objects (a hand and a dog collar): it follows both on its own (constraints)."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.025, radius2=0.025, depth=1.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(D(90), 3, "X"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0.5, 0))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    me.materials.append(mat(color, rough=0.5))
    _link(ob, coll)
    c1 = ob.constraints.new("COPY_LOCATION")
    c1.target = a_obj
    c2 = ob.constraints.new("STRETCH_TO")
    c2.target = b_obj
    c2.rest_length = 1.0
    c2.volume = "NO_VOLUME"
    c2.keep_axis = "PLANE_X"
    return ob
