"""Characters of the EMU WAR 1932 world: MAJOR Meredith (the hero of this story), two SOLDIERS, three FARMERS,
the government OFFICIAL, the NEWSBOY, and the EMUS (tall, shaggy, cute, with big expressive eyes).

    from lib import emu_people as EP
    maj = EP.make_major((x, y, z), rot_z, face="proud")
    EP.act(maj, 1, n, seed=3, changes=[(12, "shock")])   # alive + faces + blinks that respect the face changes
    EP.binoculars_up(maj, f, hold_to=n)
    s = EP.make_soldier("Sold0", 0, (x, y, z), rot_z)     # k = 0 (moustache) or 1 (freckles)
    f = EP.make_farmer("Farm1", 1, (x, y, z), rot_z, face="worried")   # k = 0, 1, 2 (old)
    e = EP.emu("Emu3", (x, y, z), rot_z, seed=3, face="cheeky")
    EP.emu_run(e, f0, f1, p0, p1, step=5)          EP.emu_peck(e, f0, f1)
    EP.emu_scatter("Sc", 9, center, f0, f1)        EP.emu_herd("H", 12, center, spread, target, f0, f1)

Textures: tools/textures/make_textures_emu.py (em_major_*, em_sold_*, em_farm*_*, em_off_*, em_boy_*, face_em_*,
em_emu_*). No weapon ever hits anything: when the guns pop, the emus scatter unharmed.
"""
import math
import random

import bpy

from . import core as _core
from . import kit as K
from .core import box, cylinder, empty, sphere, mat, key, smooth, linear, key_visible
from .rig import body, nearest, short_hair, shoes, shirt_collar, hold, frustum, glasses, cap, hair_flat, bumpy
from .tex import decal
from . import props as PR

D = math.radians
P = "em_"
# expressions drawn by make_textures_emu.py: keep the lists identical
MAJOR_EXPRS = ["neutral", "proud", "determined", "shock", "sad", "worried", "angry", "closed", "deadpan", "smile"]
SOLD_EXPRS = ["neutral", "determined", "shock", "worried", "sad", "closed", "smile", "scared"]
FARM_EXPRS = ["neutral", "smile", "worried", "shock", "sad", "angry", "laugh", "closed", "scared"]
OFF_EXPRS = ["neutral", "determined", "talk", "angry", "laugh", "closed", "smile"]
BOY_EXPRS = ["neutral", "excited", "talk", "laugh", "smile", "closed"]
EMU_EXPRS = ["calm", "cheeky", "surprised", "happy", "wink", "closed", "proud", "determined"]
SKINS = ["#F0C8A4", "#E8B48A", "#E0A880", "#D89A70"]
FELT = "#8A7A52"                                  # slouch hat felt
STRAW = "#E2C27A"


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


BLINKABLE = ("neutral", "smile", "sad", "determined", "angry", "worried", "proud", "scared", "deadpan", "talk")


def act(ch, f0, f1, seed=5, look=True, changes=(), blink=True):
    """Never frozen (kit.alive: breathing, weight shifts, glances) + face changes [(frame, expr), ...] + blinks
    that never undo a face change (kit.alive's own blinks would bring the first face back)."""
    K.alive([ch], f0, f1, seed=seed, look=look, blink=False)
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


# =============================================================================== hats
def slouch_hat(ch, col=FELT):
    """Australian slouch hat: khaki felt crown with a pinched crease, a pleated puggaree band, a wide brim with
    the LEFT side (+X) turned up against the crown and a round brass badge on it. ch.hat = pivot (can fall)."""
    S, nm, co = ch.s, ch.name, ch.coll
    felt = mat(col, rough=0.8, noise=0.06)
    hat = empty(f"{nm}_hat", (0, 0.0, 0.5 * S), ch.neck, co)
    box(f"{nm}_hatcrown", (0.56 * S, 0.5 * S, 0.26 * S), (0, 0, 0.14 * S), felt, hat, bevel=0.07 * S, coll=co)
    box(f"{nm}_hatcrease", (0.07 * S, 0.38 * S, 0.05 * S), (0, 0, 0.27 * S), mat("#6A5A3A", rough=0.8), hat,
        bevel=0.02 * S, coll=co)
    pug = mat("#B8A878", rough=0.85)
    box(f"{nm}_hatband", (0.6 * S, 0.54 * S, 0.09 * S), (0, 0, 0.06 * S), pug, hat, bevel=0.02 * S, coll=co)
    box(f"{nm}_hatpleat", (0.61 * S, 0.55 * S, 0.012 * S), (0, 0, 0.07 * S), mat("#9A8A5A", rough=0.85), hat,
        bevel=0, coll=co)
    box(f"{nm}_hatbrim", (0.8 * S, 0.96 * S, 0.035 * S), (-0.1 * S, 0, 0.005 * S), felt, hat, bevel=0.015 * S,
        coll=co)
    up = empty(f"{nm}_hatup", (0.3 * S, 0, 0.0), hat, co)
    up.rotation_euler = (0, D(-78), 0)
    box(f"{nm}_hatupb", (0.24 * S, 0.96 * S, 0.035 * S), (0.12 * S, 0, 0), felt, up, bevel=0.015 * S, coll=co)
    cylinder(f"{nm}_hatbadge", 0.055 * S, 0.02 * S, (0.13 * S, -0.05 * S, -0.025 * S), mat("#D8B048", metal=0.8,
                                                                                            rough=0.3),
             up, verts=14, coll=co)
    ch.hat = hat
    return hat


def straw_hat(ch, band="#6A3A22"):
    """Farmer's wide straw hat: woven brim, round crown, dark band. ch.hat = pivot."""
    S, nm, co = ch.s, ch.name, ch.coll
    st = mat(STRAW, rough=0.85, noise=0.2, pattern="bricks", pscale=0.12)
    hat = empty(f"{nm}_hat", (0, 0.0, 0.5 * S), ch.neck, co)
    cylinder(f"{nm}_hatbrim", 0.58 * S, 0.035 * S, (0, 0, 0.0), st, hat, verts=28, coll=co)
    frustum(f"{nm}_hatcrown", 0.33 * S, 0.29 * S, 0.24 * S, (0, 0, 0.13 * S), st, hat, verts=20, coll=co)
    cylinder(f"{nm}_hatband", 0.335 * S, 0.07 * S, (0, 0, 0.06 * S), mat(band, rough=0.6), hat, verts=20, coll=co)
    ch.hat = hat
    return hat


# =============================================================================== the Major and the soldiers
def make_major(loc=(0, 0, 0), rot_z=0.0, coll=None, face="proud", name="Major"):
    """Major Meredith: khaki service dress with a Sam Browne belt, slouch hat with the left side up, grey-brown
    moustache (drawn), riding breeches with brown leather leggings, binoculars on the chest
    (<name>_bino_chest; <name>_bino_eyes appears when he raises them: binoculars_up)."""
    ch = body(name, 1.05, "#F0C8A4", _torso("major"), arm=f"{P}major_sleeve.png", leg=f"{P}major_leg.png",
              top="#A08C5C", pants_top="#A08C5C", faces=("em_major", MAJOR_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    S = ch.s
    short_hair(ch, "#7A6A5A")
    slouch_hat(ch)
    shirt_collar(ch, "#C8B888")
    shoes(ch, upper="#5A3418", sole="#2A1A10", lace="#5A3418", toe="#6A4020", boot=True)
    bc = PR.binoculars(f"{name}_bino_chest", ch.hips, (0.0, -0.3 * S, 0.5 * S), (D(-90), 0, 0), s=S * 0.9, coll=coll)
    for sx in (-1, 1):                                                # neck strap
        box(f"{name}_bstrap{sx}", (0.03 * S, 0.02 * S, 0.3 * S), (sx * 0.12 * S, -0.2 * S, 0.66 * S),
            mat("#4A2A16", rough=0.6), ch.hips, rot=(D(-20), D(sx * 20), 0), bevel=0, coll=coll)
    be = PR.binoculars(f"{name}_bino_eyes", ch.neck, (0.0, -0.42 * S, 0.3 * S), (0, 0, 0), s=S * 0.9, coll=coll)
    key_visible(be, 0, False)
    ch.bino = (bc, be)
    return _start(ch, face)


def binoculars_up(ch, f, hold_to=None, scan=0.0):
    """Raises the binoculars to the eyes (both arms up in front of the face); scan = degrees the head sweeps
    left-right while looking (hold_to = end)."""
    ch.pose(f - 6, armR=(-20, 0, 8), armL=(-20, 0, -8))
    ch.pose(f, armR=(-122, 0, 40), armL=(-122, 0, -40), neck=(-4, 0, 0))
    bc, be = getattr(ch, "bino", (None, None))
    if bc is not None:
        key_visible(bc, f - 2, False)
        key_visible(be, f - 2, True)
    if hold_to:
        if scan:
            ch.pose((f + hold_to) // 2, neck=(-4, 0, scan))
            ch.pose(hold_to, neck=(-4, 0, -scan))
        ch.pose(hold_to, armR=(-120, 0, 40), armL=(-120, 0, -40))


def binoculars_down(ch, f):
    ch.pose(f, armR=(-10, 0, -3), armL=(-10, 0, 3), neck=(0, 0, 0))
    bc, be = getattr(ch, "bino", (None, None))
    if bc is not None:
        key_visible(bc, f - 3, True)
        key_visible(be, f - 3, False)


def make_soldier(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="determined"):
    """Australian private, 1932 (k = 0: moustache, dark hair; k = 1: freckles, red hair): khaki tunic with pale
    webbing, slouch hat, puttees and boots."""
    r = random.Random(k * 7 + 3)
    ch = body(name, r.uniform(1.0, 1.06), SKINS[k % len(SKINS)], _torso("sold"), arm=f"{P}sold_sleeve.png",
              leg=f"{P}sold_leg.png", top="#A08C5C", pants_top="#A08C5C",
              faces=("em_solda" if k % 2 == 0 else "em_soldb", SOLD_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    short_hair(ch, "#3A2416" if k % 2 == 0 else "#B8602A")
    slouch_hat(ch)
    shirt_collar(ch, "#C8B888")
    shoes(ch, upper="#3A2416", sole="#1A1210", lace="#3A2416", toe="#4A3020", boot=True)
    return _start(ch, face)


def salute(ch, f, hold_to=None, side="R", slack=0.0):
    """Military salute (slack > 0: tired, defeated: lower hand, head down)."""
    sg = 1 if side == "R" else -1
    ch.pose(f - 6, **{"arm" + side: (-20, 0, -sg * 3)})
    ch.pose(f, **{"arm" + side: (-125 + slack * 25, 0, sg * (60 - slack * 15))}, neck=(-4 + slack * 22, 0, 0))
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-123 + slack * 25, 0, sg * (60 - slack * 15))},
                neck=(-3 + slack * 24, 0, 0))


# =============================================================================== civilians
def make_farmer(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """Wheat farmer (k = 0: blue check shirt, brown braces; 1: cream shirt with rolled sleeves, red braces,
    jeans; 2: the old farmer with a waistcoat, white moustache): straw hat, work boots."""
    k = k % 3
    tor = ("farm1", "farm2", "farm3")[k]
    s = (1.06, 1.02, 1.0)[k]
    ch = body(name, s, SKINS[(k + 1) % len(SKINS)], _torso(tor),
              arm=f"{P}{tor}_sleeve.png", leg=f"{P}{tor}_leg.png", top=("#4A78B8", "#EAE0C8", "#6A6A70")[k],
              pants_top=("#5A4A3A", "#2E4A78", "#4A4A50")[k],
              faces=("em_farmold" if k == 2 else "em_farm", FARM_EXPRS), default="neutral", loc=loc, rot_z=rot_z,
              coll=coll)
    short_hair(ch, ("#5A3A22", "#C8803A", "#D8D4CC")[k])
    straw_hat(ch, band=("#6A3A22", "#B8302A", "#2A2A2E")[k])
    if k != 2:
        shirt_collar(ch, ("#3A5A8A", "#EAE0C8", "#DCE4EC")[k], open_=True)
    shoes(ch, upper="#5A3A22", sole="#2A1A10", lace="#5A3A22", toe="#6A4428", boot=True)
    return _start(ch, face)


def tear_hair(ch, f0, f1, seed=1):
    """Despair: both hands on the head (arms up, rolled inwards), shaking, the body rocking."""
    r = random.Random(seed)
    ch.pose(f0 - 5, armR=(-30, 0, -6), armL=(-30, 0, 6))
    f, k = f0, 0
    while f <= f1 + 20:
        j = 6 if k % 2 else -6
        ch.pose(f, armR=(-166 + j, 28, 0), armL=(-166 - j, -28, 0), neck=(r.uniform(-10, 6), 0, r.uniform(-14, 14)))
        key(ch.hips, f, loc=(0, 0, 0.72 * ch.s + (0.02 * ch.s if k % 2 else 0)), rot=(0, D(3 if k % 2 else -3), 0))
        k += 1
        f += 4


def make_official(loc=(0, 0, 0), rot_z=0.0, coll=None, face="determined", name="Official"):
    """Government official in the capital: navy suit, red tie, round glasses, dark hair combed flat."""
    ch = body(name, 1.0, "#F0C8A4", _torso("off"),
              arm=f"{P}off_sleeve.png", leg=f"{P}off_leg.png", top="#26304A", pants_top="#26304A",
              faces=("em_off", OFF_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    hair_flat(ch, "#2A1E16", h=0.1)
    glasses(ch, "#2A2A2E")
    shirt_collar(ch, "#F4F2EC")
    shoes(ch, upper="#1A1A1E", sole="#0E0E10", lace="#1A1A1E", toe="#2A2A2E")
    return _start(ch, face)


def make_newsboy(loc=(0, 0, 0), rot_z=0.0, coll=None, face="excited", name="Newsboy"):
    """Newsboy: flat cap, freckles, waistcoat, paper bag, shorts and long socks; holds a newspaper in his right
    hand (ch.paper, see newspaper_prop)."""
    ch = body(name, 0.8, "#F0C8A4", _torso("boy"),
              arm=f"{P}boy_sleeve.png", leg=f"{P}boy_leg.png", top="#ECE2CC", pants_top="#6A4A2E",
              faces=("em_boy", BOY_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    S = ch.s
    short_hair(ch, "#B8602A")
    cap(ch, "#6A6A60", backwards=False)
    shoes(ch, upper="#3A2416", sole="#1A1210", lace="#3A2416")
    bag = box(f"{name}_bag", (0.16 * S, 0.5 * S, 0.42 * S), (-0.46 * S, 0.0, 0.2 * S), mat("#D8C89A", rough=0.9),
              ch.hips, bevel=0.04 * S, coll=coll)
    for k in range(3):
        box(f"{name}_bagp{k}", (0.1 * S, 0.4 * S, 0.02 * S), (-0.46 * S, 0.0, (0.43 + k * 0.025) * S),
            mat("#EEE6D2", rough=0.9), ch.hips, bevel=0, coll=coll)
    ch.paper = newspaper_prop(f"{name}_paper", coll)
    hold(ch, ch.paper, "R", loc=(0.0, 0.0, -0.8), rot=(0, 0, 0))
    return _start(ch, face)


def newspaper_prop(name, coll=None, s=1.0):
    """Unfolded newspaper (0.42 x 0.56 m): front page em_news.png facing -Y of the root, the grip at the bottom
    edge (the root): the paper rises above the hand. Turn the root (rot x) to counter the arm angle."""
    root = empty(name, (0, 0, 0), coll=coll)
    box(f"{name}_sheet", (0.42 * s, 0.012, 0.56 * s), (0, 0.0, 0.26 * s), mat("#EEE6D2", rough=0.9), root, bevel=0,
        coll=coll)
    decal(f"{name}_front", f"{P}news.png", (0.42 * s, 0.56 * s), (0, -0.009, 0.26 * s), root, coll=coll, rough=0.9)
    decal(f"{name}_back", f"{P}news.png", (0.42 * s, 0.56 * s), (0, 0.009, 0.26 * s), root, rot=(0, 0, D(180)),
          coll=coll, rough=0.9)
    return root


def paper_pose(ch, f, arm_x, side="R", arm_z=0.0):
    """Arm at arm_x degrees with the held paper kept upright and facing forward (counter-rotation)."""
    ch.pose(f, **{"arm" + side: (arm_x, 0, arm_z)})
    p = getattr(ch, "paper", None)
    if p is not None:
        key(p, f, rot=(D(-arm_x), 0, 0))


# =============================================================================== emus
EMU_COLS = [("#7A6A58", "#5A4C3E", "#948270"), ("#6E5E4E", "#4E4238", "#8A7864"), ("#857262", "#62523F", "#A08A74"),
            ("#706456", "#504436", "#8C7E6C")]


class Emu:
    """Handles of a built emu: root, body (pivot of the body: bob, tilt, jump), neck, head, jaw, legs, wings,
    faces. s = scale, coll; name; neck/s/coll also let fx helpers use it like a character."""
    pass


def emu(name, loc=(0, 0, 0), rot_z=0.0, coll=None, seed=0, s=0.95, face="calm", faces=None):
    """Tall blocky emu (faces local -Y, about 1.9 m to the top of the head at s = 0.95): shaggy grey-brown body
    with hanging feather tufts, tiny wings, long neck (feathered below, blue skin above), small head with a face
    decal (big brown eyes with lashes), dark beak with an opening lower jaw, side eyes, long grey legs with
    three toes. Returns an Emu (see emu_run, emu_peck, emu_idle, emu_flap, emu_face)."""
    r = random.Random(seed * 31 + 7)
    base, dark, light = EMU_COLS[r.randrange(len(EMU_COLS))]
    fm, fd, fl = mat(base, rough=0.9, noise=0.25), mat(dark, rough=0.9, noise=0.2), mat(light, rough=0.9, noise=0.2)
    skin = mat("#6A88B0", rough=0.55, noise=0.08)
    legm = mat("#6E7078", rough=0.6, noise=0.1)
    beak = mat("#3A3630", rough=0.4)
    e = Emu()
    e.name, e.s, e.coll = name, s, coll
    e.root = empty(name, loc, coll=coll)
    e.root.rotation_euler = (0, 0, rot_z)
    e.body = empty(f"{name}_bodyp", (0, 0, 1.0 * s), e.root, coll)
    b = box(f"{name}_body", (0.62 * s, 0.92 * s, 0.6 * s), (0, 0.05 * s, 0.0), fm, e.body, rot=(D(-8), 0, 0),
            bevel=0.2 * s, coll=coll)
    bumpy(b, 0.03 * s, 0.2)
    box(f"{name}_back", (0.5 * s, 0.7 * s, 0.14 * s), (0, 0.1 * s, 0.3 * s), fd, e.body, rot=(D(-10), 0, 0),
        bevel=0.06 * s, coll=coll)
    for k in range(14):                                               # hanging feather tufts around the body
        a = 2 * math.pi * k / 14
        x, y = math.cos(a) * 0.3 * s, 0.05 * s + math.sin(a) * 0.44 * s
        h = r.uniform(0.22, 0.34) * s
        box(f"{name}_tuft{k}", (0.13 * s, 0.13 * s, h), (x, y, -0.22 * s - h * 0.3), fd if k % 3 else fl, e.body,
            rot=(-math.sin(a) * D(16), math.cos(a) * D(16), r.uniform(-0.4, 0.4)), bevel=0.04 * s, coll=coll)
    for k in range(4):                                                # the drooping tail
        box(f"{name}_tail{k}", (0.16 * s, 0.14 * s, 0.34 * s), ((-0.18 + k * 0.12) * s, 0.5 * s, -0.08 * s),
            fd if k % 2 else fm, e.body, rot=(D(-30), 0, D(r.uniform(-8, 8))), bevel=0.04 * s, coll=coll)
    e.wings = {}
    for side, sx in (("L", 1), ("R", -1)):
        w = empty(f"{name}_wing{side}", (sx * 0.31 * s, -0.1 * s, 0.08 * s), e.body, coll)
        box(f"{name}_wingb{side}", (0.06 * s, 0.3 * s, 0.22 * s), (sx * 0.03 * s, 0.04 * s, -0.08 * s), fl, w,
            bevel=0.025 * s, coll=coll)
        e.wings[side] = w
    e.legs = {}
    for side, sx in (("L", 1), ("R", -1)):
        hp = empty(f"{name}_leg{side}", (sx * 0.15 * s, 0.06 * s, -0.2 * s), e.body, coll)
        box(f"{name}_thigh{side}", (0.17 * s, 0.2 * s, 0.26 * s), (0, 0, -0.06 * s), fd, hp, bevel=0.06 * s,
            coll=coll)
        box(f"{name}_shin{side}", (0.075 * s, 0.075 * s, 0.6 * s), (0, 0, -0.46 * s), legm, hp, bevel=0.02 * s,
            coll=coll)
        box(f"{name}_knee{side}", (0.1 * s, 0.1 * s, 0.08 * s), (0, 0.01 * s, -0.2 * s), legm, hp, bevel=0.03 * s,
            coll=coll)
        for t in (-1, 0, 1):
            box(f"{name}_toe{side}{t}", (0.045 * s, 0.17 * s, 0.035 * s),
                (t * 0.04 * s, -0.07 * s, -0.765 * s), legm, hp, rot=(0, 0, D(t * 24)), bevel=0.012 * s, coll=coll)
        e.legs[side] = hp
    e.neck = empty(f"{name}_neckp", (0, -0.36 * s, 0.2 * s), e.body, coll)
    box(f"{name}_neckf", (0.21 * s, 0.21 * s, 0.34 * s), (0, 0, 0.15 * s), fm, e.neck, bevel=0.06 * s, coll=coll)
    for k in range(3):
        box(f"{name}_neckt{k}", (0.24 * s, 0.24 * s, 0.07 * s), (0, 0, (0.05 + k * 0.1) * s), fd if k % 2 else fl,
            e.neck, rot=(0, 0, D(20 * k)), bevel=0.03 * s, coll=coll)
    box(f"{name}_neck", (0.14 * s, 0.14 * s, 0.36 * s), (0, -0.01 * s, 0.46 * s), skin, e.neck, bevel=0.04 * s,
        coll=coll)
    e.head = empty(f"{name}_headp", (0, -0.02 * s, 0.64 * s), e.neck, coll)
    box(f"{name}_skull", (0.26 * s, 0.3 * s, 0.24 * s), (0, -0.05 * s, 0.05 * s), fm, e.head, bevel=0.07 * s,
        coll=coll)
    for k in range(3):                                                # messy feathers on top
        box(f"{name}_crest{k}", (0.07 * s, 0.07 * s, 0.1 * s), ((k - 1) * 0.06 * s, 0.0, 0.2 * s), fd, e.head,
            rot=(D(-20), D((k - 1) * 18), 0), bevel=0.02 * s, coll=coll)
    box(f"{name}_beak", (0.12 * s, 0.18 * s, 0.05 * s), (0, -0.27 * s, -0.035 * s), beak, e.head, bevel=0.02 * s,
        coll=coll)
    e.jaw = empty(f"{name}_jaw", (0, -0.19 * s, -0.065 * s), e.head, coll)
    box(f"{name}_jawb", (0.1 * s, 0.16 * s, 0.03 * s), (0, -0.075 * s, 0.0), mat("#4A4440", rough=0.5), e.jaw,
        bevel=0.01 * s, coll=coll)
    for sx in (-1, 1):                                                # side eyes (profile)
        box(f"{name}_seye{sx}", (0.02 * s, 0.07 * s, 0.08 * s), (sx * 0.131 * s, -0.08 * s, 0.08 * s),
            mat("#2A1A12", rough=0.2), e.head, bevel=0.01 * s, coll=coll)
        box(f"{name}_sglint{sx}", (0.022 * s, 0.025 * s, 0.025 * s), (sx * 0.133 * s, -0.095 * s, 0.1 * s),
            mat("#FFFFFF", rough=0.2), e.head, bevel=0, coll=coll)
    e.faces = {}
    for ex in (faces or EMU_EXPRS):
        d = decal(f"{name}_face_{ex}", f"{P}emu_{ex}.png", (0.26 * s, 0.208 * s), (0, -0.206 * s, 0.075 * s), e.head,
                  coll=coll, rough=0.5)
        e.faces[ex] = d
        key_visible(d, 0, ex == face)
    e.face0 = face if face in e.faces else next(iter(e.faces))
    # default posture: neck slightly forward, head level
    e.neck.rotation_euler = (D(8), 0, 0)
    e.head.rotation_euler = (D(-8), 0, 0)
    return e


def emu_face(e, f, ex):
    """Shows face ex from frame f (closest one if this emu does not have it)."""
    if ex not in e.faces:
        ex = {"wink": "cheeky", "proud": "happy", "determined": "calm"}.get(ex, e.face0)
        if ex not in e.faces:
            ex = e.face0
    for k, d in e.faces.items():
        key_visible(d, max(0, f), k == ex)


def emu_faces(e, f0, f1, changes=(), seed=1, blink=True):
    """Face changes [(frame, expr)] + blinks that respect them."""
    tl = [(0, e.face0)] + sorted((max(1, f), x) for f, x in changes)
    for f, x in tl[1:]:
        emu_face(e, f, x)
    if not blink or "closed" not in e.faces:
        return
    r = random.Random(seed * 3 + 2)
    f = f0 + r.randint(6, 30)
    while f < f1 - 4:
        cur = [x for fr, x in tl if fr <= f][-1]
        nxt = min([fr for fr, x in tl if fr > f] + [10 ** 6])
        if cur in ("calm", "cheeky", "proud", "determined") and f + 4 < nxt:
            emu_face(e, f, "closed")
            emu_face(e, f + 3, cur)
        f += r.randint(36, 70)


def emu_beak(e, f, open_=True):
    """Opens (squawk, surprise) or closes the lower beak."""
    key(e.jaw, f, rot=(D(28) if open_ else 0, 0, 0))


def emu_idle(e, f0, f1, seed=1, look=True, amp=1.0, tail=20):
    """Standing emu: breathing bob, little weight shifts, head glances and tilts (curious bird jerks)."""
    r = random.Random(seed)
    s = e.s
    f, up = f0, True
    while f <= f1 + tail:
        key(e.body, f, loc=(0, 0, 1.0 * s + (0.015 * s if up else 0)), rot=(0, D(r.uniform(-2, 2)), 0))
        up = not up
        f += r.randint(14, 22)
    if look:
        f = f0
        while f <= f1 + tail:
            key(e.neck, f, rot=(D(8 + r.uniform(-4, 6) * amp), 0, D(r.uniform(-18, 18) * amp)))
            key(e.head, f, rot=(D(-8), D(r.uniform(-14, 14) * amp), D(r.uniform(-12, 12) * amp)))
            key(e.head, f + 2, rot=(D(-8), D(r.uniform(-14, 14) * amp), D(r.uniform(-12, 12) * amp)))
            f += r.randint(10, 20)
        _core.constant(e.head)


def emu_peck(e, f0, f1, every=14, seed=2):
    """Pecking at the wheat: the neck dives forward and down, the head jabs, then back up with a chewing nod."""
    r = random.Random(seed)
    f = f0 + r.randint(0, 6)
    while f <= f1 + 20:
        key(e.neck, f, rot=(D(10), 0, D(r.uniform(-8, 8))))
        key(e.head, f, rot=(D(-10), 0, 0))
        key(e.neck, f + 4, rot=(D(92), 0, D(r.uniform(-10, 10))))
        key(e.head, f + 4, rot=(D(-5), 0, 0))
        key(e.head, f + 6, rot=(D(18), 0, 0))
        key(e.head, f + 8, rot=(D(-5), 0, 0))
        key(e.neck, f + 10, rot=(D(14), 0, 0))
        key(e.head, f + 11, rot=(D(-16), 0, 0))
        key(e.jaw, f + 10, rot=(D(14), 0, 0))
        key(e.jaw, f + 12, rot=(0, 0, 0))
        f += every + r.randint(-2, 3)
    smooth(e.neck)


def _legs_cycle(e, f0, f1, step, swing, bob):
    s = e.s
    f, sg = f0, 1
    while f <= f1:
        key(e.legs["L"], f, rot=(D(-sg * swing), 0, 0))
        key(e.legs["R"], f, rot=(D(sg * swing), 0, 0))
        key(e.body, f, loc=(0, 0, 1.0 * s))
        if f + step // 2 <= f1 + step:
            key(e.body, f + step // 2, loc=(0, 0, 1.0 * s + bob * s))
        sg = -sg
        f += step


def emu_run(e, f0, f1, p0, p1, step=5, run=True, ext=30, lean=None, flap=True):
    """Walks (run=False, step 8-10) or sprints (step 4-6) from p0 to p1 (3-tuples), facing the way: long leg
    swings, body bob, neck stretched forward when running, wings flapping. Keeps going `ext` frames past the
    cut when it ends at the cut."""
    rz = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
    n_cut = getattr(_core, "SHOT_N", None)
    if n_cut and f1 >= n_cut - 2 and f1 > f0:
        p1 = tuple(b + (b - a) / (f1 - f0) * ext for a, b in zip(p0, p1))
        f1 = f1 + ext
    key(e.root, f0, loc=tuple(p0), rot=(0, 0, rz))
    key(e.root, f1, loc=tuple(p1), rot=(0, 0, rz))
    linear(e.root)
    swing = 42 if run else 24
    _legs_cycle(e, f0, f1, step, swing, 0.07 if run else 0.03)
    ln = lean if lean is not None else (38 if run else 14)
    key(e.neck, f0, rot=(D(ln), 0, 0))
    key(e.head, f0, rot=(D(-ln * 0.8), 0, 0))
    key(e.neck, f1, rot=(D(ln + 2), 0, 0))
    key(e.head, f1, rot=(D(-ln * 0.8), 0, 0))
    if run and flap:
        f, k = f0, 0
        while f <= f1:
            for side, sx in (("L", 1), ("R", -1)):
                key(e.wings[side], f, rot=(0, D(-sx * (55 if k % 2 else 15)), 0))
            k += 1
            f += 3
    return e


def emu_stand(e, f, loc, rot_z):
    """Pins the emu at loc / rot_z from frame f (after a run, or for a standing emu)."""
    key(e.root, f, loc=tuple(loc), rot=(0, 0, rot_z))


def emu_flap(e, f0, f1, hop=0.25, every=8):
    """Tries to fly: wings flapping wildly, little hops (body up and down), neck stretched up. Never takes off."""
    s = e.s
    f, k = f0, 0
    while f <= f1:
        for side, sx in (("L", 1), ("R", -1)):
            key(e.wings[side], f, rot=(0, D(-sx * (80 if k % 2 else 5)), 0))
        k += 1
        f += 2
    f = f0
    while f <= f1:
        key(e.body, f, loc=(0, 0, 1.0 * s))
        key(e.body, f + every // 2, loc=(0, 0, 1.0 * s + hop * s))
        key(e.legs["L"], f + every // 2, rot=(D(20), 0, 0))
        key(e.legs["R"], f + every // 2, rot=(D(20), 0, 0))
        key(e.legs["L"], f + every, rot=(0, 0, 0))
        key(e.legs["R"], f + every, rot=(0, 0, 0))
        f += every
    key(e.neck, f0, rot=(D(-6), 0, 0))
    key(e.head, f0, rot=(D(-14), 0, 0))
    smooth(e.body)


def emu_jump(e, f, h=0.35):
    """Startled jump straight up (on the spot), wings out."""
    s = e.s
    key(e.body, f, loc=(0, 0, 1.0 * s))
    key(e.body, f + 4, loc=(0, 0, 1.0 * s + h * s))
    key(e.body, f + 9, loc=(0, 0, 1.0 * s))
    for side, sx in (("L", 1), ("R", -1)):
        key(e.wings[side], f, rot=(0, 0, 0))
        key(e.wings[side], f + 4, rot=(0, D(-sx * 75), 0))
        key(e.wings[side], f + 10, rot=(0, D(-sx * 10), 0))
    key(e.neck, f + 4, rot=(D(-12), 0, 0))


def emu_bulb(e, f, hold_=30):
    """The idea bulb above the emu's head (the clever bird)."""
    from . import fx as FX

    class _Proxy:
        pass
    p = _Proxy()
    p.s, p.name, p.coll, p.neck = 0.55 * e.s, e.name, e.coll, e.head
    return FX.idea_bulb(p, f, hold_=hold_)


def emu_herd(prefix, n, center, spread, target, f0, f1, coll=None, seed=1, face="cheeky", step=8, run=False,
             stop=1.0, s=0.95):
    """n emus spread around center (spread = (dx, dy)), all walking / running towards target (each its own
    offset), out of phase. Returns the list of Emu."""
    r = random.Random(seed)
    out = []
    for k in range(n):
        p0 = (center[0] + r.uniform(-spread[0], spread[0]), center[1] + r.uniform(-spread[1], spread[1]), center[2])
        p1 = (p0[0] + (target[0] - center[0]) * stop + r.uniform(-0.8, 0.8),
              p0[1] + (target[1] - center[1]) * stop + r.uniform(-0.8, 0.8), center[2])
        em = emu(f"{prefix}{k}", p0, _core.look_rot(p0, p1), coll=coll, seed=seed * 100 + k,
                 s=s * r.uniform(0.9, 1.06), face=face)
        st = f0 - r.randint(0, step)
        emu_run(em, st, f1, p0, p1, step=step + r.choice((-1, 0, 1)), run=run)
        emu_faces(em, f0, f1, seed=seed * 10 + k)
        out.append(em)
    return out


def emu_scatter(prefix, n, center, f0, f1, coll=None, seed=1, r0=1.6, r1=14.0, a0=0.0, a1=2 * math.pi,
                jump=True, s=0.95, face="surprised"):
    """A small group standing calm around center, then (at f0) a startled jump and a sprint in ALL directions
    (angles a0..a1), r0 -> r1 metres from the centre by f1. Returns the list of Emu."""
    r = random.Random(seed)
    out = []
    for k in range(n):
        a = a0 + (a1 - a0) * (k + r.uniform(0.2, 0.8)) / n
        p0 = (center[0] + math.cos(a) * r0 * r.uniform(0.5, 1.0), center[1] + math.sin(a) * r0 * r.uniform(0.5, 1.0),
              center[2])
        p1 = (center[0] + math.cos(a) * r1 * r.uniform(0.85, 1.15), center[1] + math.sin(a) * r1 * r.uniform(0.85, 1.15),
              center[2])
        em = emu(f"{prefix}{k}", p0, r.uniform(0, 6.28), coll=coll, seed=seed * 50 + k, s=s * r.uniform(0.9, 1.06),
                 face="calm")
        emu_idle(em, 1, f0, seed=k, tail=0)
        fj = f0 + r.randint(0, 3)
        if jump:
            emu_jump(em, fj, h=0.3)
        emu_run(em, fj + (9 if jump else 0), f1, p0, p1, step=4 + r.randint(0, 1), run=True)
        emu_faces(em, 1, f1, changes=[(fj, face), (fj + 14, "determined")], seed=k)
        out.append(em)
    return out
