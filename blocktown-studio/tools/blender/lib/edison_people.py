"""Characters of the EDISON 1879 world (videos/09-edison): EDISON (the hero, about 31: dark brown hair parted on the
side with a forelock, clean-shaven, grey-blue eyes; the charcoal-blue jacket, grey waistcoat with a gold watch chain,
white shirt, black bow tie), JOSEPH SWAN (about 50, the English chemist: a big grey-brown beard, receding grey-brown
hair, the long black frock coat, a wine-red waistcoat and a dark-green cravat), the lab ASSISTANTS (k = 0 bearded,
leather apron; k = 1 moustache, waistcoat, flat cap; k = 2 spectacles, grey dust coat), the REPORTERS (bowler hats:
k = 0 checked jacket and side whiskers, k = 1 grey overcoat and moustache), the TOWNSFOLK (k = 0 lamplighter with a
peaked cap, 1 newsboy (kid) with a flat cap, 2 woman with a bonnet and a long green dress, 3 man with a bowler, 4
factory woman with a mob cap and an apron, 5 old gentleman with a top hat and a white beard, 6 young worker with a
flat cap, 7 English lady with a small feathered hat), the JUDGE (white curled wig, black-and-red robe).

    from lib import edison_people as EP
    ed = EP.make_edison((x, y, z), rot_z, face="smile")
    EP.act(ed, 1, n, seed=3, changes=[(12, "proud")])      # alive + face changes + blinks that respect them
    sw = EP.make_swan(...)   a = EP.make_assistant("A0", 0, ...)   r = EP.make_reporter("R0", 1, ...)
    lo = EP.make_local("L0", 3, ...)   j = EP.make_judge(...)
    props: bulb (+ bulb_glow, bulb_flare), box_camera, flash_pan, notepad, newspaper, gavel, flask, price_tag,
           bulb_box, lamp_pole
    gestures: point_at, arm_down, present, hands_back, hands_hips, ponder, shrug, nod_no, cheer_arm, hold_bulb,
              write_pad, doze, handshake, gavel_hit, chest_tap, seated

Textures: tools/textures/make_textures_edison.py (ed_edi_*, ed_swan_*, ed_ast0..2_*, ed_rep0..1_*, ed_loc0..7_*,
ed_judge_*, face_ed_*). Every hat is parented to the neck: it never floats. No hand ever covers a face. Blender
objects never get Python attributes: per-object data lives in module dicts keyed by the object's name (_BULBS).
"""
import math
import random

from . import kit as K
from . import core as C
from .core import box, cylinder, empty, sphere, mat, key, key_visible
from .rig import body, nearest, short_hair, shoes, frustum, bumpy, hexcol_mul, hold_up, bun
from .tex import decal, image_mat

D = math.radians
P = "ed_"
# expressions drawn by make_textures_edison.py: keep the lists identical
EDI_EXPRS = ["neutral", "smile", "proud", "talk", "closed", "determined", "curious", "sad", "worried", "excited",
             "laugh", "angry", "shock"]
SWAN_EXPRS = ["neutral", "smile", "proud", "talk", "closed", "determined", "curious", "angry", "worried",
              "excited", "laugh", "shock"]
GEN_EXPRS = ["neutral", "smile", "talk", "closed", "worried", "curious", "shock", "excited", "laugh", "determined",
             "proud", "sad"]
JUDGE_EXPRS = ["neutral", "angry", "talk", "closed", "curious", "determined", "smile", "shock"]
EDI_S = 1.1                                  # Edison's scale (face centre 1.73 * s above the feet)
SWAN_S = 1.12


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


BLINKABLE = ("neutral", "smile", "worried", "determined", "talk", "curious", "proud", "sad")


def act(ch, f0, f1, seed=5, look=True, changes=(), blink=True, idle=True):
    """Never frozen (kit.alive: breathing, weight shifts, glances) + face changes [(frame, expr), ...] + blinks
    that never undo a face change. idle=False for a character whose hips are animated otherwise (sitting, walking)."""
    K.alive([ch], f0, f1, seed=seed, look=look, blink=False, idle=idle)
    tl = [(0, getattr(ch, "_face0", ch.current_face))] + sorted((max(1, f), nearest(ch, e)) for f, e in changes)
    for f, e in tl[1:]:
        ch.set_face(f, e)
    if not blink or "closed" not in ch.faces:
        return ch
    r = random.Random(seed * 7 + 1)
    f = f0 + r.randint(8, 26)
    while f < f1 - 4:
        cur = [e for fr, e in tl if fr <= f][-1]
        nxt = min([fr for fr, e in tl if fr > f] + [10 ** 6])
        if cur in BLINKABLE and f + 4 < nxt:
            ch.set_face(f, "closed")
            ch.set_face(f + 3, cur)
        f += r.randint(40, 75)
    return ch


def seated(ch, f0, f1, seat_h, lean=0.0):
    """Keeps a SITTING character seated for the whole shot (kit.alive keys the hips at standing height every 24
    frames): hips at seat height with a light breath, legs forward. Call it after act(..., idle=False) + K.sit."""
    S = ch.s
    f, up = f0, True
    while f < f1 + 24:
        key(ch.hips, f, loc=(0, 0, seat_h + 0.02 * S + (0.008 * S if up else 0.0)), rot=(D(lean), 0, 0))
        ch.pose(f, legL=(-90, 0, 0), legR=(-90, 0, 0))
        up = not up
        f += 24
    return ch


# =============================================================================== hair, beards, hats
def _neck_hat(ch, nm="hat"):
    S = ch.s
    return empty(f"{ch.name}_{nm}", (0, 0, 0.52 * S), ch.neck, ch.coll)


def full_beard(ch, col, big=True):
    """Beard UNDER the mouth (the painted mouth stays visible): chin block, tufts, sideburns."""
    S = ch.s
    m = mat(col, rough=0.75, noise=0.12)
    w = 0.62 if big else 0.5
    b = box(f"{ch.name}_beard", (w * S, 0.3 * S, (0.34 if big else 0.22) * S),
            (0, -0.12 * S, (-0.04 if big else 0.03) * S), m, ch.neck, bevel=0.1 * S, coll=ch.coll)
    bumpy(b, 0.025 * S, 0.08)
    r = random.Random(sum(map(ord, ch.name)))
    for k in range(8 if big else 4):
        sphere(f"{ch.name}_beardtuft{k}", r.uniform(0.07, 0.11) * S,
               (r.uniform(-w / 2.4, w / 2.4) * S, -0.22 * S, r.uniform(-0.16 if big else -0.05, 0.02) * S), m,
               ch.neck, segs=10, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_sideburn{sx}", (0.06 * S, 0.24 * S, 0.32 * S), (sx * 0.295 * S, -0.03 * S, 0.24 * S), m,
            ch.neck, bevel=0.02 * S, coll=ch.coll)


def parted_hair(ch, col):
    """Edison's hair: short at the back, a fuller top parted on his left with a forelock falling to the right."""
    S = ch.s
    short_hair(ch, col)
    m = mat(col, rough=0.6, noise=0.08)
    m2 = mat(hexcol_mul(col, 1.25), rough=0.55, noise=0.06)
    box(f"{ch.name}_hairvol", (0.44 * S, 0.5 * S, 0.12 * S), (-0.06 * S, 0.02 * S, 0.6 * S), m, ch.neck,
        rot=(0, D(-6), 0), bevel=0.04 * S, coll=ch.coll)
    box(f"{ch.name}_forelock", (0.3 * S, 0.12 * S, 0.1 * S), (-0.1 * S, -0.23 * S, 0.56 * S), m2, ch.neck,
        rot=(D(-14), D(-12), 0), bevel=0.03 * S, coll=ch.coll)
    box(f"{ch.name}_part", (0.02 * S, 0.4 * S, 0.03 * S), (0.17 * S, 0.0, 0.62 * S), mat(hexcol_mul(col, 0.6)),
        ch.neck, bevel=0, coll=ch.coll)
    for k in range(3):                                              # a few locks: he never combs it well
        box(f"{ch.name}_lock{k}", (0.12 * S, 0.14 * S, 0.08 * S), ((-0.22 + k * 0.12) * S, (0.06 + 0.05 * k) * S,
                                                                    0.66 * S), m2, ch.neck,
            rot=(D(10 * k), D(-15 + 12 * k), 0), bevel=0.02 * S, coll=ch.coll)


def receding_hair(ch, col):
    """Swan's receding hair: sides and back only, a little volume over the ears."""
    S = ch.s
    m = mat(col, rough=0.7, noise=0.1)
    box(f"{ch.name}_hairback", (0.6 * S, 0.12 * S, 0.34 * S), (0, 0.23 * S, 0.42 * S), m, ch.neck, bevel=0.03 * S,
        coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_hairside{sx}", (0.08 * S, 0.36 * S, 0.24 * S), (sx * 0.3 * S, 0.06 * S, 0.44 * S), m,
            ch.neck, bevel=0.03 * S, coll=ch.coll)
    box(f"{ch.name}_hairthin", (0.4 * S, 0.3 * S, 0.04 * S), (0, 0.1 * S, 0.53 * S), m, ch.neck, bevel=0.01 * S,
        coll=ch.coll)


def bowler(ch, col="#1E1C20"):
    S = ch.s
    g = _neck_hat(ch)
    m = mat(col, rough=0.5)
    sp = sphere(f"{ch.name}_bowler", 0.3 * S, (0, 0.01 * S, 0.06 * S), m, g, segs=16, coll=ch.coll)
    sp.scale = (1.0, 0.95, 0.85)
    cylinder(f"{ch.name}_bowlerbrim", 0.4 * S, 0.03 * S, (0, 0.01 * S, 0.0), m, g, verts=24, coll=ch.coll)
    cylinder(f"{ch.name}_bowlerband", 0.305 * S, 0.06 * S, (0, 0.01 * S, 0.05 * S), mat("#3A2A2A", rough=0.6), g,
             verts=24, coll=ch.coll)
    ch.hat = g
    return g


def top_hat(ch, col="#18161C"):
    S = ch.s
    g = _neck_hat(ch)
    m = mat(col, rough=0.4)
    cylinder(f"{ch.name}_tophat", 0.27 * S, 0.5 * S, (0, 0.01 * S, 0.27 * S), m, g, verts=20, coll=ch.coll)
    cylinder(f"{ch.name}_tophatbrim", 0.4 * S, 0.03 * S, (0, 0.01 * S, 0.02 * S), m, g, verts=24, coll=ch.coll)
    cylinder(f"{ch.name}_tophatband", 0.275 * S, 0.07 * S, (0, 0.01 * S, 0.08 * S), mat("#5A2A2A", rough=0.6), g,
             verts=20, coll=ch.coll)
    ch.hat = g
    return g


def flat_cap(ch, col="#5A5048"):
    S = ch.s
    g = _neck_hat(ch)
    box(f"{ch.name}_fcap", (0.64 * S, 0.6 * S, 0.12 * S), (0, -0.01 * S, 0.04 * S), mat(col, rough=0.85, noise=0.1),
        g, rot=(D(-6), 0, 0), bevel=0.05 * S, coll=ch.coll)
    box(f"{ch.name}_fcapv", (0.5 * S, 0.16 * S, 0.03 * S), (0, -0.34 * S, -0.02 * S), mat(col, rough=0.85), g,
        rot=(D(10), 0, 0), bevel=0.015 * S, coll=ch.coll)
    ch.hat = g
    return g


def peaked_cap(ch, col="#2A3A5A", visor="#141418"):
    S = ch.s
    g = _neck_hat(ch)
    cylinder(f"{ch.name}_capc", 0.33 * S, 0.14 * S, (0, 0.02 * S, 0.06 * S), mat(col, rough=0.6), g, verts=20,
             coll=ch.coll)
    cylinder(f"{ch.name}_capb", 0.31 * S, 0.05 * S, (0, 0.02 * S, -0.02 * S), mat("#D8B048", metal=0.6, rough=0.3),
             g, verts=20, coll=ch.coll)
    box(f"{ch.name}_capv", (0.4 * S, 0.2 * S, 0.03 * S), (0, -0.3 * S, -0.05 * S), mat(visor, rough=0.25), g,
        rot=(D(12), 0, 0), bevel=0.02 * S, coll=ch.coll)
    ch.hat = g
    return g


def bonnet(ch, col="#E8DCC0", ribbon="#2E5A42"):
    """A bonnet: a shell round the back and the top of the head (never the face), a ribbon under the chin."""
    S = ch.s
    m = mat(col, rough=0.75, noise=0.06)
    box(f"{ch.name}_bon_top", (0.7 * S, 0.5 * S, 0.14 * S), (0, 0.06 * S, 0.58 * S), m, ch.neck, bevel=0.06 * S,
        coll=ch.coll)
    box(f"{ch.name}_bon_back", (0.7 * S, 0.14 * S, 0.5 * S), (0, 0.3 * S, 0.38 * S), m, ch.neck, bevel=0.05 * S,
        coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_bon_side{sx}", (0.08 * S, 0.46 * S, 0.44 * S), (sx * 0.34 * S, 0.06 * S, 0.36 * S), m,
            ch.neck, bevel=0.03 * S, coll=ch.coll)
    box(f"{ch.name}_bon_rib", (0.66 * S, 0.06 * S, 0.06 * S), (0, 0.0, 0.06 * S), mat(ribbon, rough=0.5), ch.neck,
        bevel=0.02 * S, coll=ch.coll)


def mob_cap(ch, col="#F2EEE6"):
    S = ch.s
    g = _neck_hat(ch)
    sp = sphere(f"{ch.name}_mob", 0.36 * S, (0, 0.05 * S, 0.0), mat(col, rough=0.85, noise=0.06), g, segs=14,
                coll=ch.coll)
    sp.scale = (1.0, 0.95, 0.45)
    bumpy(sp, 0.012 * S, 0.12)
    ch.hat = g
    return g


def lady_hat(ch, col="#4A1E40", feather="#E8C8D8"):
    S = ch.s
    g = _neck_hat(ch)
    cylinder(f"{ch.name}_lhat", 0.2 * S, 0.14 * S, (0.06 * S, 0.0, 0.1 * S), mat(col, rough=0.6), g, verts=16,
             coll=ch.coll)
    cylinder(f"{ch.name}_lhatbrim", 0.28 * S, 0.025 * S, (0.06 * S, 0.0, 0.03 * S), mat(col, rough=0.6), g,
             verts=20, coll=ch.coll)
    box(f"{ch.name}_feather", (0.05 * S, 0.3 * S, 0.05 * S), (0.2 * S, 0.06 * S, 0.24 * S), mat(feather, rough=0.7),
        g, rot=(D(40), D(-20), 0), bevel=0.02 * S, coll=ch.coll)
    ch.hat = g
    return g


def judge_wig(ch):
    """The white curled wig: a cap, rows of curls over the ears and the back, a short tail."""
    S = ch.s
    m = mat("#ECE8DE", rough=0.85, noise=0.1)
    box(f"{ch.name}_wigtop", (0.66 * S, 0.58 * S, 0.16 * S), (0, 0.02 * S, 0.57 * S), m, ch.neck, bevel=0.07 * S,
        coll=ch.coll)
    box(f"{ch.name}_wigback", (0.66 * S, 0.16 * S, 0.44 * S), (0, 0.26 * S, 0.38 * S), m, ch.neck, bevel=0.06 * S,
        coll=ch.coll)
    k = 0
    for sx in (-1, 1):
        for row in range(3):
            for j in range(2):
                sphere(f"{ch.name}_curl{k}", 0.075 * S, (sx * 0.33 * S, (0.02 + j * 0.14) * S, (0.5 - row * 0.13) * S),
                       m, ch.neck, segs=8, coll=ch.coll)
                k += 1
    box(f"{ch.name}_wigtail", (0.12 * S, 0.1 * S, 0.3 * S), (0, 0.36 * S, 0.1 * S), m, ch.neck, bevel=0.04 * S,
        coll=ch.coll)


def finger(ch, side="R"):
    """A pointing index finger on the hand (hidden; shown by point_at): it continues the arm (the old sideways box
    stood UP from the hand of a forward-pointing arm and read as a raised finger / thumb)."""
    S = ch.s
    f = box(f"{ch.name}_finger{side}", (0.065 * S, 0.065 * S, 0.3 * S), (0, -0.1 * S, -0.95 * S), ch.m_skin,
            ch.limbs["arm" + side], bevel=0.02 * S, coll=ch.coll)
    key_visible(f, 0, False)
    return f


def robe(ch, png, r_top=0.44, r_bot=0.6, depth=0.7):
    """A long skirt / robe down to the ankles (painted cloth), on the hips."""
    S = ch.s
    m = image_mat(png, alpha=False, rough=0.8)
    return frustum(f"{ch.name}_robe", r_bot * S, r_top * S, depth * S, (0, 0, (0.06 - depth / 2) * S), m, ch.hips,
                   coll=ch.coll)


def collar(ch, col="#F0EDE4"):
    """The stiff white shirt collar points just under the chin."""
    S = ch.s
    for sx in (-1, 1):
        box(f"{ch.name}_collar{sx}", (0.12 * S, 0.08 * S, 0.08 * S), (sx * 0.08 * S, -0.17 * S, 0.74 * S),
            mat(col, rough=0.5), ch.hips, rot=(0, 0, D(sx * 20)), bevel=0.02 * S, coll=ch.coll)


def _darken_face(ch, mul):
    """Multiplies the colours of the painted face decals (the painted beard/brows of Swan's face images are a light
    grey-brown that renders as cream): own copies of the materials, the base colour times `mul`."""
    done = {}
    for d in ch.faces.values():
        for sl in d.material_slots:
            m = sl.material
            if m is None:
                continue
            if m.name not in done:
                m2 = m.copy()
                m2.name = m.name + "_dk"
                nt = m2.node_tree
                b = nt.nodes.get("Principled BSDF")
                src = b.inputs["Base Color"].links[0].from_socket if b and b.inputs["Base Color"].links else None
                if src is not None:
                    mx = nt.nodes.new("ShaderNodeMix")
                    mx.data_type = "RGBA"
                    mx.blend_type = "MULTIPLY"
                    mx.inputs["Factor"].default_value = 1.0
                    nt.links.new(src, mx.inputs["A"])
                    mx.inputs["B"].default_value = (mul[0], mul[1], mul[2], 1.0)
                    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
                done[m.name] = m2
            sl.material = done[m.name]


# =============================================================================== characters
def make_edison(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", name="Edi", s=EDI_S):
    """Edison, about 31: dark brown parted hair with a forelock, clean-shaven, grey-blue eyes; charcoal-blue jacket,
    grey waistcoat with a gold watch chain, white shirt and collar, black bow tie, dark trousers, black boots."""
    ch = body(name, s, "#F0C8A4", _torso("edi"), arm=f"{P}edi_sleeve.png", leg=f"{P}edi_leg.png", top="#2E3446",
              pants_top="#2A2A32", faces=(f"{P}edi", EDI_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    parted_hair(ch, "#3A2618")
    collar(ch)
    shoes(ch, upper="#18161A", sole="#0E0C10", lace="#18161A", toe="#24222A", boot=True)
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_swan(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Swan", s=SWAN_S, hat=False):
    """Joseph Swan, about 50: the big grey-brown beard (under the mouth), receding hair, the black frock coat, the
    wine-red waistcoat and green cravat; hat=True: a top hat (the street at night)."""
    ch = body(name, s, "#EEC0A0", _torso("swan"), arm=f"{P}swan_sleeve.png", leg=f"{P}swan_leg.png", top="#1E1E24",
              pants_top="#1E1E24", faces=(f"{P}swan", SWAN_EXPRS), default="neutral", loc=loc, rot_z=rot_z,
              coll=coll)
    receding_hair(ch, "#5E5246")
    full_beard(ch, "#4E4238", big=True)                # darker grey-brown: #9A8C7C rendered as a cream blob
    _darken_face(ch, (0.62, 0.56, 0.5))
    if hat:
        top_hat(ch)
    collar(ch)
    shoes(ch, upper="#141216", sole="#0C0A0E", lace="#141216", toe="#201E24", boot=True)
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_assistant(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """Lab assistants: k = 0 bearded, leather apron, rolled sleeves; k = 1 moustache, waistcoat, flat cap; k = 2
    spectacles (painted), grey dust coat."""
    k = k % 3
    ch = body(name, [1.06, 1.02, 1.04][k], ["#E8B890", "#F0C4A0", "#E0AC84"][k], _torso(f"ast{k}"),
              arm=f"{P}ast{k}_sleeve.png", leg=f"{P}ast{k}_leg.png", top=["#4A6A9A", "#7A5232", "#9A9A94"][k],
              pants_top=["#3A3A40", "#4A4038", "#9A9A94"][k], faces=(f"{P}ast{k}", GEN_EXPRS), default="neutral",
              loc=loc, rot_z=rot_z, coll=coll)
    if k == 0:
        short_hair(ch, "#5A3A22")
        full_beard(ch, "#5A3A22", big=False)
    elif k == 1:
        short_hair(ch, "#2A2420")
        flat_cap(ch, "#5A5048")
    else:
        parted_hair(ch, "#8A5A2A")
    shoes(ch, upper="#2A1E14", sole="#141010", lace="#2A1E14", toe="#3A2A20")
    return _start(ch, face)


def make_reporter(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="curious"):
    """Reporters with bowler hats: k = 0 checked jacket and side whiskers, k = 1 grey overcoat and moustache."""
    k = k % 2
    ch = body(name, 1.06, ["#E8B890", "#F0C4A0"][k], _torso(f"rep{k}"), arm=f"{P}rep{k}_sleeve.png",
              leg=f"{P}rep{k}_leg.png", top=["#8A6A48", "#6A6E74"][k], pants_top=["#4A4440", "#2E2E34"][k],
              faces=(f"{P}rep{k}", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, ["#4A3220", "#1E1A18"][k])
    bowler(ch, ["#3A2A1E", "#1E1C20"][k])
    collar(ch)
    shoes(ch, upper="#2A1E14", sole="#141010", lace="#2A1E14", toe="#3A2A20")
    return _start(ch, face)


LOC_SPEC = [  # scale, skin, top colour, pants top
    (1.04, "#E0AC84", "#2A3A5A", "#2A2A30"),     # 0 lamplighter
    (0.8, "#F0C4A0", "#7A5A3A", "#5A5048"),      # 1 newsboy
    (0.98, "#F0C8A8", "#2E5A42", "#2E5A42"),     # 2 woman, green dress
    (1.06, "#E8B890", "#B8925A", "#4A4A52"),     # 3 man, tan waistcoat
    (0.98, "#E8B890", "#F2EEE6", "#5A5C66"),     # 4 factory woman
    (1.04, "#F0C8A8", "#1E1E26", "#3A3A42"),     # 5 old gentleman
    (1.04, "#D8A07A", "#D8C8A8", "#4A4A5A"),     # 6 young worker
    (0.98, "#F2CCB0", "#6A2A5A", "#6A2A5A"),     # 7 English lady
]


def make_local(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", hat=True):
    """Townsfolk (see LOC_SPEC): women wear a long skirt (robe), hats on unless hat=False (indoors)."""
    k = k % 8
    S, skin, top, pants = LOC_SPEC[k]
    ch = body(name, S, skin, _torso(f"loc{k}"), arm=f"{P}loc{k}_sleeve.png", leg=f"{P}loc{k}_leg.png", top=top,
              pants_top=pants, faces=(f"{P}loc{k}", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    if k == 0:
        short_hair(ch, "#6A6660")
        peaked_cap(ch)
    elif k == 1:
        short_hair(ch, "#C86A2A")
        flat_cap(ch, "#6A5A4A")
    elif k == 2:
        bun(ch, "#4A2A18")
        if hat:
            bonnet(ch)
        robe(ch, f"{P}loc2_skirt.png", r_top=0.42, r_bot=0.56, depth=0.66)
    elif k == 3:
        short_hair(ch, "#2A2018")
        if hat:
            bowler(ch, "#2A2420")
    elif k == 4:
        bun(ch, "#7A3A1A")
        if hat:
            mob_cap(ch)
        robe(ch, f"{P}loc4_skirt.png", r_top=0.42, r_bot=0.54, depth=0.66)
    elif k == 5:
        short_hair(ch, "#D8D4CC")
        full_beard(ch, "#E2DED6", big=False)
        if hat:
            top_hat(ch)
    elif k == 6:
        short_hair(ch, "#3A2A1A")
        if hat:
            flat_cap(ch, "#4A4A52")
    else:
        bun(ch, "#2A1A14")
        if hat:
            lady_hat(ch)
        robe(ch, f"{P}loc7_skirt.png", r_top=0.42, r_bot=0.58, depth=0.66)
    if k in (3, 5):
        collar(ch)
    shoes(ch, upper="#2A1E14", sole="#141010", lace="#2A1E14", toe="#3A2A20")
    finger(ch, "R")
    return _start(ch, face)


def make_judge(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Judge"):
    """The judge, about 65: white curled wig, white side whiskers, black robe with red facings and white bands."""
    ch = body(name, 1.08, "#F0C4A8", _torso("judge"), arm=f"{P}judge_sleeve.png", leg=f"{P}judge_leg.png",
              top="#1A1A20", pants_top="#1A1A20", faces=(f"{P}judge", JUDGE_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    judge_wig(ch)
    robe(ch, f"{P}judge_skirt.png", r_top=0.44, r_bot=0.52, depth=0.6)
    shoes(ch, upper="#141216", sole="#0C0A0E", lace="#141216", toe="#201E24")
    return _start(ch, face)


# =============================================================================== props
_BULBS = {}                                  # bulb root name -> (filament material, halo, halo material, light)


def bulb(name, s=1.0, coll=None, glow=0.0, warm="#FFD27A"):
    """A light bulb of 1879 (about 0.3 m tall at s = 1, upright, bottom of the base at the root): the clear
    pear-shaped glass, a neck, the brass screw base with rings, two lead wires and the thin looped FILAMENT inside
    (its own emissive material), a soft halo (hidden until it glows) and a small point light. bulb_glow() keys it."""
    root = empty(name, (0, 0, 0), None, coll)
    glass = mat("#E8F2FA", rough=0.04, alpha=0.22, spec=0.9)
    brass = mat("#C8A050", rough=0.3, metal=0.8)
    cylinder(f"{name}_base", 0.035 * s, 0.07 * s, (0, 0, 0.035 * s), brass, root, verts=14, coll=coll)
    for k in range(3):
        cylinder(f"{name}_ring{k}", 0.039 * s, 0.008 * s, (0, 0, (0.015 + k * 0.022) * s), brass, root, verts=14,
                 coll=coll)
    cylinder(f"{name}_tip", 0.015 * s, 0.012 * s, (0, 0, -0.004 * s), mat("#3A3A3E", rough=0.4), root, verts=10,
             coll=coll)
    frustum(f"{name}_neck", 0.04 * s, 0.065 * s, 0.07 * s, (0, 0, 0.105 * s), glass, root, verts=16, coll=coll)
    g = sphere(f"{name}_glass", 0.11 * s, (0, 0, 0.2 * s), glass, root, segs=18, coll=coll)
    g.scale = (1.0, 1.0, 1.08)
    fm = mat("#3A2A1E", rough=0.5, emit=warm, emit_strength=0.0, name=f"{name}_film")
    wm = mat("#6A6A70", rough=0.4, metal=0.6)
    for sx in (-1, 1):                                              # lead wires up from the base
        box(f"{name}_lead{sx}", (0.006 * s, 0.006 * s, 0.1 * s), (sx * 0.022 * s, 0, 0.13 * s), wm, root, bevel=0,
            coll=coll)
    for sx in (-1, 1):                                              # the horseshoe filament
        box(f"{name}_fil{sx}", (0.005 * s, 0.005 * s, 0.07 * s), (sx * 0.022 * s, 0, 0.215 * s), fm, root,
            rot=(0, D(-sx * 6), 0), bevel=0, coll=coll)
    box(f"{name}_filtop", (0.048 * s, 0.005 * s, 0.005 * s), (0, 0, 0.252 * s), fm, root, bevel=0, coll=coll)
    hm = mat(warm, rough=0.9, alpha=0.3, emit=warm, emit_strength=0.0, name=f"{name}_halom")
    halo = sphere(f"{name}_halo", 0.065 * s, (0, 0, 0.215 * s), hm, root, segs=12, coll=coll)
    if hasattr(halo, "visible_shadow"):
        halo.visible_shadow = False
    lt = C.point(f"{name}_light", (0, 0, 0.22 * s), power=0.0, color=warm, radius=0.05, parent=root)
    _BULBS[root.name] = (fm, halo, hm, lt)
    if glow:
        bulb_glow(root, 1, glow)
    return root


def bulb_glow(b, f, strength, light=60.0):
    """Keys the bulb's glow at frame f: strength 0 = off, 6 = a steady warm glow, 30+ = a flare."""
    fm, halo, hm, lt = _BULBS[b.name]
    C.key_emission(fm, f, strength)
    C.key_emission(hm, f, strength * 0.35)
    C.key_light_energy(lt, f, light * strength / 6.0)


def bulb_flare(b, f, base=6.0, dur=7):
    """The filament flares very bright and dies (burns through) with a little dark puff: f = the flare."""
    bulb_glow(b, f - 3, base)
    bulb_glow(b, f, base * 6.0)
    bulb_glow(b, f + 3, base * 7.0)
    bulb_glow(b, f + dur, 0.0)


def box_camera(name, loc=(0, 0, 0), rot_z=0.0, coll=None, h=1.45):
    """A big wooden box camera of the 1870s on a wooden tripod: brass lens to the front (-Y), dark bellows, a black
    focusing cloth hanging at the back. Returns the root (lens centre at height h)."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    wm = mat("#8A5A30", rough=0.6, pattern="planks", pscale=0.25)
    dm = mat("#4A3020", rough=0.6)
    from .props import tube
    for k in range(3):                                                  # tripod legs
        a = D(90 + k * 120)
        tube(f"{name}_leg{k}", (0.0, 0.0, h - 0.2), (math.cos(a) * 0.45, math.sin(a) * 0.45, 0.0), 0.025, wm, root,
             coll, verts=6)
    box(f"{name}_head", (0.32, 0.32, 0.08), (0, 0, h - 0.18), dm, root, bevel=0.02, coll=coll)
    box(f"{name}_box", (0.42, 0.42, 0.42), (0, 0.1, h), wm, root, bevel=0.03, coll=coll)
    box(f"{name}_bellows", (0.34, 0.24, 0.34), (0, -0.22, h), mat("#2A2224", rough=0.8, pattern="curtain",
                                                                pscale=0.2), root, bevel=0.02, coll=coll)
    box(f"{name}_front", (0.36, 0.06, 0.36), (0, -0.36, h), wm, root, bevel=0.02, coll=coll)
    cylinder(f"{name}_lens", 0.08, 0.16, (0, -0.44, h), mat("#C8A050", rough=0.3, metal=0.8), root,
             rot=(D(90), 0, 0), verts=16, coll=coll)
    cylinder(f"{name}_glass", 0.06, 0.01, (0, -0.525, h), mat("#1A2A3A", rough=0.05, spec=1.0), root,
             rot=(D(90), 0, 0), verts=16, coll=coll)
    box(f"{name}_cloth", (0.5, 0.06, 0.6), (0, 0.34, h - 0.12), mat("#141216", rough=0.9), root, bevel=0.03,
        coll=coll)
    return root


def flash_pan(name, coll=None):
    """The magnesium flash: a T-shaped metal tray on a short handle (held up; the powder puffs white)."""
    root = empty(name, (0, 0, 0), None, coll)
    m = mat("#8A8E96", rough=0.4, metal=0.7)
    box(f"{name}_handle", (0.04, 0.04, 0.3), (0, 0, 0.15), mat("#3A2A1E", rough=0.6), root, bevel=0.01, coll=coll)
    box(f"{name}_tray", (0.36, 0.1, 0.03), (0, 0, 0.31), m, root, bevel=0.01, coll=coll)
    box(f"{name}_powder", (0.3, 0.06, 0.015), (0, 0, 0.33), mat("#E8E8EE", rough=0.8), root, bevel=0, coll=coll)
    return root


def flash_puff(name, loc, f, coll=None, n=7, seed=1):
    """The magnesium flash goes off at f: a white burst (a bright light for 3 frames) and a small white smoke
    cloud that rises and fades (spheres <= 0.12 m, alpha <= 0.4)."""
    r = random.Random(seed)
    lt = C.point(f"{name}_light", loc, power=0.0, color="#F4F6FF", radius=0.2)
    C.key_light_energy(lt, max(1, f - 1), 0.0)
    C.key_light_energy(lt, f, 2600.0)
    C.key_light_energy(lt, f + 3, 0.0)
    fl = sphere(f"{name}_burst", 0.12, loc, mat("#FFFFFF", emit="#FFFFFF", emit_strength=12.0, alpha=0.8,
                                                  name=f"{name}_burstm"), None, coll=coll, segs=10)
    key_visible(fl, 0, False)
    key_visible(fl, max(1, f), True)
    key_visible(fl, f + 3, False)
    sm = mat("#F2F2F4", rough=1.0, alpha=0.38, emit="#FFFFFF", emit_strength=0.3, name=f"{name}_smokem")
    for k in range(n):
        p = sphere(f"{name}_smoke{k}", r.uniform(0.07, 0.12), loc, sm, None, coll=coll, segs=8)
        if hasattr(p, "visible_shadow"):
            p.visible_shadow = False
        key_visible(p, 0, False)
        key_visible(p, max(1, f), True)
        key(p, f, loc=loc, scale=(0.4, 0.4, 0.4))
        key(p, f + 18, loc=(loc[0] + r.uniform(-0.3, 0.3), loc[1] + r.uniform(-0.2, 0.2), loc[2] + r.uniform(0.3, 0.7)),
            scale=(1.6, 1.6, 1.6))
        key(p, f + 30, loc=(loc[0] + r.uniform(-0.4, 0.4), loc[1] + r.uniform(-0.2, 0.2), loc[2] + r.uniform(0.7, 1.1)),
            scale=(0.2, 0.2, 0.2))
        key_visible(p, f + 31, False)


def notepad(name, coll=None):
    """A reporter's notepad (0.2 x 0.28 m), scribbled page towards -Y, held at the root."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.2, 0.012, 0.28), (0, 0.008, 0.14), mat("#3A2A22", rough=0.7), root, bevel=0.003, coll=coll)
    d = decal(f"{name}_page", f"{P}notepad.png", (0.19, 0.27), (0, -0.002, 0.14), root, coll=coll, rough=0.8)
    one_sided(d)
    return root


def newspaper(name, coll=None):
    """The newspaper held open (0.6 x 0.8 m page towards -Y: LICHT! and the bulb), the back page plain."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.62, 0.01, 0.8), (0, 0.006, 0.4), mat("#E2DAC4", rough=0.85), root, bevel=0, coll=coll)
    d = decal(f"{name}_page", f"{P}news.png", (0.6, 0.8), (0, -0.002, 0.4), root, coll=coll, rough=0.85)
    one_sided(d)
    return root


def gavel(name, coll=None):
    """The judge's wooden gavel: a handle along -Z from the root (the hand) and the head at its end."""
    root = empty(name, (0, 0, 0), None, coll)
    wm = mat("#5A3420", rough=0.45, noise=0.08)
    cylinder(f"{name}_handle", 0.025, 0.36, (0, 0, -0.1), wm, root, verts=10, coll=coll)
    cylinder(f"{name}_head", 0.07, 0.24, (0, 0, -0.3), wm, root, rot=(0, D(90), 0), verts=14, coll=coll)
    for sx in (-1, 1):
        cylinder(f"{name}_band{sx}", 0.074, 0.025, (sx * 0.08, 0, -0.3), mat("#C8A050", metal=0.8, rough=0.3), root,
                 rot=(0, D(90), 0), verts=14, coll=coll)
    return root


def flask(name, col="#3AA8D8", coll=None, s=1.0, kind="round"):
    """A glass flask with a coloured liquid (kind = round | cone), bottom at the root."""
    root = empty(name, (0, 0, 0), None, coll)
    glass = mat("#E8F2FA", rough=0.04, alpha=0.25, spec=0.9)
    lm = mat(col, rough=0.1, alpha=0.8, emit=col, emit_strength=0.3)
    if kind == "round":
        sphere(f"{name}_g", 0.11 * s, (0, 0, 0.11 * s), glass, root, segs=14, coll=coll)
        sp = sphere(f"{name}_l", 0.095 * s, (0, 0, 0.09 * s), lm, root, segs=12, coll=coll)
        sp.scale = (1.0, 1.0, 0.7)
        cylinder(f"{name}_n", 0.03 * s, 0.16 * s, (0, 0, 0.28 * s), glass, root, verts=10, coll=coll)
    else:
        frustum(f"{name}_g", 0.11 * s, 0.03 * s, 0.22 * s, (0, 0, 0.11 * s), glass, root, verts=14, coll=coll)
        frustum(f"{name}_l", 0.1 * s, 0.06 * s, 0.1 * s, (0, 0, 0.055 * s), lm, root, verts=12, coll=coll)
        cylinder(f"{name}_n", 0.03 * s, 0.1 * s, (0, 0, 0.27 * s), glass, root, verts=10, coll=coll)
    return root


def price_tag(name, coll=None):
    """The price tag (0.5 x 0.28 m, BILLIG on the front, -Y) on a short string from the root (top)."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_string", (0.008, 0.008, 0.18), (-0.19, 0, -0.09), mat("#C8B898"), root, bevel=0, coll=coll)
    box(f"{name}_card", (0.5, 0.006, 0.28), (0.0, 0.004, -0.32), mat("#E8DEC2", rough=0.8), root, bevel=0, coll=coll)
    d = decal(f"{name}_d", f"{P}tag.png", (0.5, 0.28), (0.0, -0.002, -0.32), root, coll=coll, rough=0.8)
    one_sided(d)
    return root


def bulb_box(name, coll=None, s=1.0, closed=True):
    """A small cardboard box for one bulb (the label with the bulb drawing towards -Y), bottom at the root."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.3 * s, 0.26 * s, 0.22 * s), (0, 0, 0.11 * s), mat("#C8A878", rough=0.85, noise=0.06), root,
        bevel=0.01, coll=coll)
    if closed:
        box(f"{name}_lid", (0.31 * s, 0.27 * s, 0.03 * s), (0, 0, 0.225 * s), mat("#B8986A", rough=0.85), root,
            bevel=0.008, coll=coll)
    d = decal(f"{name}_lbl", f"{P}boxlabel.png", (0.27 * s, 0.17 * s), (0, -0.135 * s, 0.11 * s), root, coll=coll,
              rough=0.8)
    one_sided(d)
    return root


def lamp_pole(name, coll=None):
    """The lamplighter's long pole (2.6 m) with a brass hook at the top, held at the root (lower third)."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_pole", (0.05, 0.05, 2.6), (0, 0, 0.8), mat("#7A5232", rough=0.6), root, bevel=0.01, coll=coll)
    box(f"{name}_hook", (0.05, 0.16, 0.05), (0, -0.06, 2.1), mat("#C8A050", metal=0.8, rough=0.3), root, bevel=0.01,
        coll=coll)
    box(f"{name}_hook2", (0.05, 0.05, 0.12), (0, -0.12, 2.05), mat("#C8A050", metal=0.8, rough=0.3), root,
        bevel=0.01, coll=coll)
    return root


def one_sided(ob):
    """A text decal readable from its front only (back faces culled: never mirrored, check_shots knows it)."""
    for sl in ob.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return ob


# =============================================================================== gestures (calm, plausible)
def _sg(side):
    return 1 if side == "L" else -1


def show_finger(ch, f, side="R", on=True):
    import bpy
    ob = bpy.data.objects.get(f"{ch.name}_finger{side}")
    if ob is not None:
        key_visible(ob, max(1, f), on)


def point_at(ch, f, side="R", up=0, out=0, hold_to=None, finger_=True):
    """Points forward (at the viewer when he faces the camera): the arm forward with the index finger;
    up = degrees upwards, out = degrees outwards."""
    sg = _sg(side)
    ch.pose(max(1, f - 7), **{"arm" + side: (-18, 0, sg * 4)})
    ch.pose(f, **{"arm" + side: (-82 - up, 0, sg * out)})
    ch.pose(f + 4, **{"arm" + side: (-78 - up, 0, sg * out)})
    if finger_:
        show_finger(ch, f - 4, side)
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-80 - up, 0, sg * out)})


def arm_down(ch, f, side="R"):
    ch.pose(f, **{"arm" + side: (-6, 0, _sg(side) * 4)})
    show_finger(ch, f, side, on=False)


def present(ch, f, side="L", hold_to=None):
    """Open-hand gesture towards something (the arm forward and out to the side)."""
    sg = _sg(side)
    ch.pose(max(1, f - 6), **{"arm" + side: (-20, 0, sg * 5)})
    ch.pose(f, **{"arm" + side: (-72, 0, sg * 38)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-76, 0, sg * 40)})


def hands_back(ch, f):
    ch.pose(f, armL=(24, 0, -14), armR=(24, 0, 14))


def hands_hips(ch, f):
    ch.pose(f, armL=(8, 0, 30), armR=(8, 0, -30))


def ponder(ch, f, tilt=8, hold_to=None):
    """Thinking: arms crossed over the chest (below the face), head tilted."""
    ch.pose(max(1, f - 6), armL=(-30, 0, -10), armR=(-30, 0, 10))
    ch.pose(f, armL=(-72, 0, -52), armR=(-76, 0, 52), neck=(4, tilt, 0))
    if hold_to:
        ch.pose(hold_to, armL=(-74, 0, -50), armR=(-74, 0, 50), neck=(2, -tilt * 0.6, 0))


def shrug(ch, f, hold_=14):
    ch.pose(max(1, f - 5), armL=(-10, 0, 5), armR=(-10, 0, -5))
    ch.pose(f, armL=(-48, 0, 48), armR=(-48, 0, -48), neck=(0, 0, 0))
    key(ch.hips, f, loc=(0, 0, 0.74 * ch.s))
    ch.pose(f + hold_, armL=(-46, 0, 46), armR=(-46, 0, -46), neck=(0, 10, 0))
    key(ch.hips, f + hold_, loc=(0, 0, 0.72 * ch.s))


def nod_no(ch, f, n=2, amp=16, dur=6):
    """A calm head shake (no)."""
    ch.pose(f, neck=(0, 0, 0))
    for k in range(n):
        ch.pose(f + dur * (2 * k) + dur // 2, neck=(0, 0, amp))
        ch.pose(f + dur * (2 * k + 1) + dur // 2, neck=(0, 0, -amp))
    ch.pose(f + dur * 2 * n + dur // 2, neck=(0, 0, 0))


def cheer_arm(ch, f, side="R"):
    """One arm up in joy (a small wave at the top)."""
    sg = _sg(side)
    ch.pose(max(1, f - 5), **{"arm" + side: (-30, 0, sg * 8)})
    ch.pose(f, **{"arm" + side: (-158, 0, sg * 18)})
    for k in range(3):
        ch.pose(f + 5 + 6 * k, **{"arm" + side: (-158, 0, sg * (8 if k % 2 else 26))})


def hold_bulb(ch, b, side, keys, loc=(0.0, -0.1, -0.98)):
    """The bulb in the hand, kept upright while the arm moves: keys = [(frame, arm X, arm Z)] (degrees)."""
    hold_up(ch, b, side, [(f, ax, az, 0) for f, ax, az in keys], loc=loc)


def write_pad(ch, f0, f1, pad_side="L", every=4):
    """Writing in a notepad held at chest height: the pad arm still, the pencil hand scribbling."""
    sp = "R" if pad_side == "L" else "L"
    sgp, sgw = _sg(pad_side), _sg(sp)
    ch.pose(f0, **{"arm" + pad_side: (-62, 0, sgp * -28)})
    f, k = f0, 0
    while f < f1:
        ch.pose(f, **{"arm" + sp: (-58 - (4 if k % 2 else 0), 0, sgw * (-30 - (6 if k % 2 else 0)))})
        k += 1
        f += every
    ch.pose(f1, **{"arm" + pad_side: (-62, 0, sgp * -28)}, neck=(10, 0, 0))


def doze(ch, f0, f1, seat_h, wake=None):
    """A seated assistant nods off (head drops forward, the torso slumps) and wakes with a start at `wake`."""
    S = ch.s
    key(ch.hips, f0, loc=(0, 0, seat_h + 0.02 * S), rot=(0, 0, 0))
    ch.pose(f0, neck=(0, 0, 0))
    fs = f0 + max(4, (min(f1, wake or f1) - f0) // 3)
    key(ch.hips, fs, loc=(0, 0, seat_h + 0.02 * S), rot=(D(12), 0, D(4)))
    ch.pose(fs, neck=(28, 0, 8), armL=(-20, 0, 6), armR=(-20, 0, -6))
    if wake:
        key(ch.hips, wake, loc=(0, 0, seat_h + 0.02 * S), rot=(D(10), 0, D(3)))
        ch.pose(wake, neck=(26, 0, 6))
        key(ch.hips, wake + 4, loc=(0, 0, seat_h + 0.05 * S), rot=(D(-4), 0, 0))
        ch.pose(wake + 4, neck=(-10, 0, 0), armL=(-40, 0, 20), armR=(-40, 0, -20))
        key(ch.hips, wake + 10, loc=(0, 0, seat_h + 0.02 * S), rot=(0, 0, 0))
        ch.pose(wake + 10, neck=(-4, 0, 0), armL=(-30, 0, 5), armR=(-30, 0, -5))
    for f in range(f0, f1 + 24, 24):                                    # legs stay forward (seated)
        ch.pose(f, legL=(-90, 0, 0), legR=(-90, 0, 0))


def handshake(a, b, f0, f1, pumps=3):
    """Two characters facing each other shake right hands: both right arms forward and slightly inward, three
    small pumps, then a held grip."""
    for ch in (a, b):
        ch.pose(max(1, f0 - 6), armR=(-20, 0, -4))
        ch.pose(f0, armR=(-62, 0, 14))
        for k in range(pumps):
            ch.pose(f0 + 4 + k * 6, armR=(-54, 0, 14))
            ch.pose(f0 + 7 + k * 6, armR=(-66, 0, 14))
        ch.pose(f1, armR=(-62, 0, 14))


def gavel_hit(ch, f, side="L", hit=-74):
    """The judge raises the gavel and brings it down: the head meets the block at frame f (one knock); hit = the arm
    angle at the knock (the gavel continues the arm, its head about 1.1 * s from the shoulder)."""
    sg = _sg(side)
    ch.pose(max(1, f - 12), **{"arm" + side: (hit + 6, 0, sg * -4)})
    ch.pose(max(2, f - 4), **{"arm" + side: (-128, 0, sg * -4)})
    ch.pose(f, **{"arm" + side: (hit, 0, sg * -4)})
    ch.pose(f + 2, **{"arm" + side: (hit + 4, 0, sg * -4)})
    ch.pose(f + 12, **{"arm" + side: (hit + 2, 0, sg * -4)})


def chest_tap(ch, f, side="R", hold_to=None):
    """'Mine!': the open hand flat on his own chest (below the face)."""
    sg = _sg(side)
    ch.pose(max(1, f - 6), **{"arm" + side: (-20, 0, sg * 4)})
    ch.pose(f, **{"arm" + side: (-62, 0, sg * -58)})
    ch.pose(f + 3, **{"arm" + side: (-58, 0, sg * -54)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-60, 0, sg * -56)})
