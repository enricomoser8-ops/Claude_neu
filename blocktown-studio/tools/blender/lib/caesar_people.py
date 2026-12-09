"""Characters of the "Caesar und die Piraten" world (video videos/01-caesar): young JULIUS CAESAR (about 25,
the hero of this story), his two COMPANIONS, five Cilician PIRATES (k = 0 is the big captain with an eye patch),
Roman LEGIONARIES and TOWNSPEOPLE, plus the props they hold and their story gestures.

    from lib import caesar_people as CP
    c = CP.make_caesar((x, y, z), rot_z, face="smirk")
    p = CP.make_pirate("Pir1", 1, (x, y, z), rot_z, face="laugh", weapon="cutlass")   # same k = same pirate
    s = CP.make_legionary("Leg0", 0, (x, y, z), rot_z)                                # shield + spear
    CP.laugh_belly(c, f0, f1)          # head back, hand on the belly
    CP.fingers(c, "R"); CP.show_hand(c, f, "R")    # spread fingers, hand raised ("fünfzig")

Textures: tools/textures/make_textures_caesar.py (cp_caesar_*, cp_comp*, cp_pir*, cp_sold_*, cp_cit*, face_cp_*).
Expression lists below = the ones drawn there: keep them identical. Arms in rest poses stay close to the body
(lesson of the test clip: never horizontal arms at rest).
"""
import math
import random

from . import core as _core
from .core import box, cylinder, cone, empty, sphere, mat, key, smooth
from .rig import body, nearest, short_hair, hair_messy, hair_curly, hair_long, bun, belt, skirt, hold, earrings, \
    bumpy, hexcol_mul
from .tex import decal

D = math.radians
P = "cp_"
CAESAR_EXPRS = ["neutral", "smirk", "laugh", "proud", "determined", "angry", "talk", "smile", "closed", "sleepy",
                "shock", "deadpan"]
CAPT_EXPRS = ["neutral", "angry", "laugh", "smile", "determined", "shock", "suspicious", "worried", "closed", "talk",
              "sad"]
PIR_EXPRS = ["neutral", "angry", "laugh", "smile", "determined", "shock", "suspicious", "worried", "closed",
             "deadpan", "yawn", "sad", "talk"]
COMP_EXPRS = ["neutral", "shock", "worried", "smile", "closed", "determined", "scared"]
SOLD_EXPRS = ["neutral", "determined", "smile", "closed", "proud"]
CIT_EXPRS = ["neutral", "smile", "excited", "closed", "laugh"]
SKIN_C = "#EDC39C"
TOGA = "#F6F2EA"
PURPLE = "#6A2A7A"
RED = "#B8282E"
GOLD = "#E3B23C"
SILVER = "#D6DCE4"
STEEL = "#B8C0CA"
ROPE = "#C8B080"


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


# =============================================================================== relief details
def roman_hair(ch, color="#2A1C14"):
    """Short Roman cut combed forward: a cap of hair and a row of little locks over the forehead."""
    S = ch.s
    short_hair(ch, color)
    m = mat(color, rough=0.7)
    m2 = mat(hexcol_mul(color, 1.35), rough=0.6)
    for k in range(6):
        x = (-0.24 + k * 0.096) * S
        box(f"{ch.name}_lock{k}", (0.1 * S, 0.07 * S, 0.1 * S), (x, -0.25 * S, 0.5 * S), m if k % 2 else m2, ch.neck,
            rot=(D(-20), D(12 if k % 2 else -12), 0), bevel=0.025 * S, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_temple{sx}", (0.05 * S, 0.12 * S, 0.16 * S), (sx * 0.29 * S, -0.16 * S, 0.43 * S), m, ch.neck,
            bevel=0.01 * S, coll=ch.coll)


def toga(ch, col=TOGA, border=PURPLE):
    """The toga in relief: a broad drape across the body from the left shoulder to the right hip (front and back)
    with a purple border, and the end hanging over the left upper arm."""
    S = ch.s
    tm = mat(col, rough=0.75, noise=0.06)
    bm = mat(border, rough=0.6)
    sash = box(f"{ch.name}_toga", (0.28 * S, 0.42 * S, 1.02 * S), (0.02 * S, 0, 0.42 * S), tm, ch.hips,
               rot=(0, D(38), 0), bevel=0.05 * S, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_togab{sx}", (0.04 * S, 0.425 * S, 1.0 * S), (sx * 0.125 * S, 0, 0), bm, sash,
            bevel=0.01 * S, coll=ch.coll)
    for k, z in enumerate((-0.25, 0.0, 0.25)):                                  # fold ridges
        box(f"{ch.name}_togaf{k}", (0.03 * S, 0.43 * S, 0.12 * S), (-0.02 * S, 0, z * S), mat(hexcol_mul(col, 0.88)),
            sash, rot=(0, D(-30), 0), bevel=0.01 * S, coll=ch.coll)
    arm = ch.limbs["armL"]
    box(f"{ch.name}_togaarm", (0.41 * S, 0.42 * S, 0.5 * S), (0.01 * S, 0, -0.2 * S), tm, arm, bevel=0.06 * S,
        coll=ch.coll)
    box(f"{ch.name}_togaarmb", (0.415 * S, 0.425 * S, 0.05 * S), (0.01 * S, 0, -0.44 * S), bm, arm, bevel=0.01 * S,
        coll=ch.coll)


def sandals(ch, skin=SKIN_C, strap="#7A4A26", sole="#5A3A22"):
    """Bare feet in leather sandals: skin-coloured foot, thin sole, straps across the foot and the ankle."""
    S = ch.s
    O = {o.name: o for o in ch.root.children_recursive}
    for side in ("L", "R"):
        hp = ch.limbs["leg" + side]
        O[f"{ch.name}_shoe{side}"].data.materials[0] = mat(skin, rough=0.45)
        box(f"{ch.name}_sole{side}", (0.39 * S, 0.45 * S, 0.05 * S), (0, -0.03 * S, -0.725 * S), mat(sole, rough=0.7),
            hp, bevel=0.015 * S, coll=ch.coll)
        sm = mat(strap, rough=0.6)
        for k, y in enumerate((-0.16, -0.02)):
            box(f"{ch.name}_strap{side}{k}", (0.385 * S, 0.06 * S, 0.15 * S), (0, y * S, -0.66 * S), sm, hp,
                bevel=0.01 * S, coll=ch.coll)
        box(f"{ch.name}_ankle{side}", (0.375 * S, 0.385 * S, 0.05 * S), (0, 0, -0.55 * S), sm, hp, bevel=0.01 * S,
            coll=ch.coll)


def bare_feet(ch, skin):
    """Bare feet (pirates on deck): skin-coloured foot blocks with darker soles."""
    S = ch.s
    O = {o.name: o for o in ch.root.children_recursive}
    for side in ("L", "R"):
        O[f"{ch.name}_shoe{side}"].data.materials[0] = mat(skin, rough=0.45)
        box(f"{ch.name}_sole{side}", (0.38 * S, 0.43 * S, 0.03 * S), (0, -0.02 * S, -0.72 * S),
            mat(hexcol_mul(skin, 0.7), rough=0.7), ch.limbs["leg" + side], bevel=0.01 * S, coll=ch.coll)


def boots(ch, col="#221A16"):
    """Soft leather boots (the captain, the old sailor)."""
    S = ch.s
    O = {o.name: o for o in ch.root.children_recursive}
    for side in ("L", "R"):
        hp = ch.limbs["leg" + side]
        O[f"{ch.name}_shoe{side}"].data.materials[0] = mat(col, rough=0.5)
        box(f"{ch.name}_sole{side}", (0.4 * S, 0.47 * S, 0.06 * S), (0, -0.035 * S, -0.72 * S),
            mat("#141010", rough=0.6), hp, bevel=0.02 * S, coll=ch.coll)
        box(f"{ch.name}_bootcuff{side}", (0.4 * S, 0.41 * S, 0.07 * S), (0, 0, -0.38 * S),
            mat(hexcol_mul(col, 1.3), rough=0.5), hp, bevel=0.02 * S, coll=ch.coll)


def bandana(ch, col, knot=True):
    """Pirate bandana: a cloth cap on the head, a band over the forehead, a knot and two tails at the back."""
    S = ch.s
    m = mat(col, rough=0.7, noise=0.06)
    box(f"{ch.name}_band_cap", (0.62 * S, 0.56 * S, 0.15 * S), (0, 0.015 * S, 0.53 * S), m, ch.neck,
        bevel=0.06 * S, coll=ch.coll)
    box(f"{ch.name}_band_fore", (0.64 * S, 0.56 * S, 0.07 * S), (0, 0.01 * S, 0.465 * S),
        mat(hexcol_mul(col, 0.85), rough=0.7), ch.neck, bevel=0.02 * S, coll=ch.coll)
    for k in range(3):                                                         # white dots on the cloth
        box(f"{ch.name}_band_dot{k}", (0.06 * S, 0.02 * S, 0.06 * S), ((-0.18 + k * 0.18) * S, -0.29 * S, 0.54 * S),
            mat("#F1ECE0", rough=0.7), ch.neck, bevel=0.01 * S, coll=ch.coll)
    if knot:
        sphere(f"{ch.name}_band_knot", 0.08 * S, (0, 0.3 * S, 0.47 * S), m, ch.neck, segs=10, coll=ch.coll)
        for sx in (-1, 1):
            box(f"{ch.name}_band_tail{sx}", (0.08 * S, 0.04 * S, 0.24 * S), (sx * 0.05 * S, 0.32 * S, 0.34 * S), m,
                ch.neck, rot=(D(-14), D(sx * 14), 0), bevel=0.015 * S, coll=ch.coll)


def headband(ch, col):
    """A thin cloth band around the head (over hair)."""
    S = ch.s
    box(f"{ch.name}_headband", (0.66 * S, 0.58 * S, 0.06 * S), (0, 0.01 * S, 0.47 * S), mat(col, rough=0.6), ch.neck,
        bevel=0.02 * S, coll=ch.coll)
    box(f"{ch.name}_headband_t", (0.06 * S, 0.04 * S, 0.22 * S), (0.08 * S, 0.32 * S, 0.36 * S), mat(col, rough=0.6),
        ch.neck, rot=(D(-18), 0, 0), bevel=0.01 * S, coll=ch.coll)


def chin_beard(ch, col, big=False):
    """Beard UNDER the mouth (the painted mouth stays visible for laughs): chin block, tufts, sideburns."""
    S = ch.s
    m = mat(col, rough=0.75, noise=0.12)
    w = 0.6 if big else 0.46
    b = box(f"{ch.name}_beard", (w * S, 0.3 * S, (0.3 if big else 0.2) * S),
            (0, -0.12 * S, (-0.02 if big else 0.04) * S), m, ch.neck, bevel=0.1 * S, coll=ch.coll)
    bumpy(b, 0.025 * S, 0.08)
    r = random.Random(sum(map(ord, ch.name)))
    for k in range(9 if big else 5):
        sphere(f"{ch.name}_beardtuft{k}", r.uniform(0.07, 0.11) * S,
               (r.uniform(-w / 2.4, w / 2.4) * S, -0.22 * S, r.uniform(-0.12 if big else -0.02, 0.1) * S), m, ch.neck,
               segs=10, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_sideburn{sx}", (0.06 * S, 0.24 * S, 0.3 * S), (sx * 0.295 * S, -0.03 * S, 0.24 * S), m,
            ch.neck, bevel=0.02 * S, coll=ch.coll)


def eye_patch_strap(ch):
    """The 3D strap of the captain's eye patch, slanted around the head."""
    S = ch.s
    box(f"{ch.name}_patchstrap", (0.66 * S, 0.6 * S, 0.035 * S), (0, 0.0, 0.38 * S), mat("#141214", rough=0.5),
        ch.neck, rot=(0, D(-12), 0), bevel=0.01 * S, coll=ch.coll)


def sash(ch, col):
    """A cloth sash around the waist with a hanging end."""
    S = ch.s
    m = mat(col, rough=0.7)
    box(f"{ch.name}_sash", (0.77 * S, 0.39 * S, 0.11 * S), (0, 0, 0.05 * S), m, ch.hips, bevel=0.02 * S, coll=ch.coll)
    box(f"{ch.name}_sashend", (0.1 * S, 0.04 * S, 0.3 * S), (0.24 * S, -0.2 * S, -0.08 * S), m, ch.hips,
        rot=(0, D(-8), 0), bevel=0.015 * S, coll=ch.coll)


def fingers(ch, side="R", n=5, col=None):
    """Spread fingers on a hand (for counting gestures): n small blocks fanning out past the hand."""
    S = ch.s
    m = ch.m_skin if col is None else mat(col, rough=0.45)
    arm = ch.limbs["arm" + side]
    for k in range(n):
        t = (k - (n - 1) / 2) / max(1, (n - 1) / 2)
        g = empty(f"{ch.name}_fing{side}{k}", (t * 0.12 * S, 0, -0.8 * S), arm, ch.coll)
        g.rotation_euler = (0, D(-t * 22), 0)
        box(f"{ch.name}_fingb{side}{k}", (0.065 * S, 0.1 * S, 0.17 * S), (0, 0, -0.07 * S), m, g,
            bevel=0.025 * S, coll=ch.coll)


# =============================================================================== Caesar
def make_caesar(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smirk", name="Caesar"):
    """Julius Caesar at about 25: slim, clean-shaven, short dark hair combed forward (no laurel), off-white tunic
    with red stripes, white toga with a purple border over the left shoulder, red cord belt, leather sandals."""
    ch = body(name, 1.04, SKIN_C, _torso("caesar"), arm=None, leg=f"{P}caesar_leg.png", top="#E8E0CE",
              pants_top="#E8E0CE", short_sleeve=f"{P}caesar_sleeve.png", faces=("cp_caesar", CAESAR_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    roman_hair(ch, "#2A1C14")
    toga(ch)
    S = ch.s
    box(f"{name}_cord", (0.765 * S, 0.385 * S, 0.04 * S), (0, 0, 0.12 * S), mat(RED, rough=0.5), ch.hips,
        bevel=0.01 * S, coll=coll)
    box(f"{name}_cordend", (0.04 * S, 0.03 * S, 0.22 * S), (-0.2 * S, -0.2 * S, 0.02 * S), mat(RED, rough=0.5),
        ch.hips, bevel=0.01 * S, coll=coll)
    box(f"{name}_ring", (0.05 * S, 0.06 * S, 0.05 * S), (-0.17 * S, -0.01 * S, -0.76 * S),
        mat(GOLD, metal=0.85, rough=0.3), ch.limbs["armR"], bevel=0.01 * S, coll=coll)        # signet ring
    sandals(ch)
    return _start(ch, face)


# =============================================================================== companions
def make_companion(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """Caesar's companions in plain tunics (k = 0 beige, short brown hair; k = 1 light blue, curly black hair)."""
    k = k % 2
    skin = ["#E8B48A", "#D9A07A"][k]
    ch = body(name, [1.0, 1.04][k], skin, _torso(f"comp{k}"), arm=None, leg=f"{P}comp{k}_leg.png",
              top=["#D8C8A4", "#9EC0D8"][k], pants_top=["#D8C8A4", "#9EC0D8"][k],
              short_sleeve=f"{P}comp{k}_sleeve.png", faces=("cp_comp", COMP_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    if k == 0:
        short_hair(ch, "#5A3A22")
    else:
        hair_curly(ch, "#1E1612", seed=5, big=0.9, n=26)
    belt(ch, "#5A3A22", buckle="#B88A4A")
    sandals(ch, skin=skin)
    return _start(ch, face)


# =============================================================================== pirates
PIRATES = [
    # k: scale, skin, faces prefix, hair / headgear, beard
    dict(s=1.22, skin="#D9A07A", faces="cp_capt", exprs=CAPT_EXPRS, bandana="#1E1A1E", beard="#1A1410", big=True),
    dict(s=1.06, skin="#E8B48A", faces="cp_pirst", exprs=PIR_EXPRS, bandana="#C8302A", beard=None),
    dict(s=1.12, skin="#C88A62", faces="cp_pir", exprs=PIR_EXPRS, bald=True, beard="#5A3A22"),
    dict(s=0.98, skin="#F0C090", faces="cp_pir", exprs=PIR_EXPRS, messy="#8A5A30", band="#2E6AB8", beard=None),
    dict(s=1.04, skin="#E0A880", faces="cp_pirgr", exprs=PIR_EXPRS, bandana="#2E5AA8", beard="#B8B4AC"),
]


def make_pirate(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", weapon=None):
    """Pirate k (0 = the captain: big, black bandana, black chin beard, eye patch, gold earring, boots; 1 = striped
    shirt, red bandana, moustache, barefoot; 2 = bald, patched green tunic, brown beard, earrings; 3 = young, messy
    hair, blue headband, orange stripes; 4 = old sailor, grey beard, blue bandana, leather vest, boots).
    weapon = "cutlass" | "knife" | None (held in the right hand, pointing down-forward: only held, never used)."""
    k = k % len(PIRATES)
    d = PIRATES[k]
    ch = body(name, d["s"], d["skin"], _torso(f"pir{k}"), arm=f"{P}pir{k}_sleeve.png" if k in (0, 1, 3, 4) else None,
              leg=f"{P}pir{k}_leg.png", top="#5A3A26", pants_top="#5A3A26",
              short_sleeve=f"{P}pir{k}_sleeve.png" if k == 2 else None, faces=(d["faces"], d["exprs"]),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    if d.get("bandana"):
        short_hair(ch, "#2A1E16")
        bandana(ch, d["bandana"])
    if d.get("messy"):
        hair_messy(ch, d["messy"], seed=k + 3)
        headband(ch, d["band"])
    if d.get("beard"):
        chin_beard(ch, d["beard"], big=d.get("big", False))
    if k == 0:
        eye_patch_strap(ch)
        earrings(ch, GOLD)
        belt(ch, "#3A2418", buckle=GOLD)
        boots(ch)
    elif k == 1:
        sash(ch, "#C8302A")
        bare_feet(ch, d["skin"])
    elif k == 2:
        earrings(ch, GOLD)
        belt(ch, "#3A2A1A", buckle="#9A9AA0")
        bare_feet(ch, d["skin"])
    elif k == 3:
        bare_feet(ch, d["skin"])
    else:
        belt(ch, "#3A2418", buckle="#9A9AA0")
        boots(ch, "#3A2A1E")
    if weapon:
        w = cutlass(f"{name}_{weapon}", coll) if weapon == "cutlass" else knife(f"{name}_{weapon}", coll)
        hold(ch, w, "R", loc=(0.0, -0.02, -0.8), rot=(D(150), 0, 0))
        ch.weapon = w
    return _start(ch, face)


# =============================================================================== legionaries
def make_legionary(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="determined", shield=True, spear=True):
    """Roman legionary (same k = same man): bronze helmet with cheek guards and a red crest, mail shirt over a
    red tunic, belt, caligae; a red scutum on the left arm and a spear in the right hand."""
    r = random.Random(k * 11 + 7)
    skin = ["#E2AC80", "#E8B48A", "#D9A07A", "#F0C090"][k % 4]
    ch = body(name, r.uniform(1.04, 1.12), skin, _torso("sold"), arm=None, leg=f"{P}sold_leg.png", top="#8C9298",
              pants_top="#B0242A", short_sleeve=f"{P}sold_sleeve.png", faces=("cp_sold", SOLD_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    S = ch.s
    bronze = mat("#C8963E", metal=0.8, rough=0.3)
    short_hair(ch, ["#2A1E16", "#4A3020", "#1A1A1A"][k % 3])
    box(f"{name}_helm", (0.66 * S, 0.6 * S, 0.24 * S), (0, 0.01 * S, 0.56 * S), bronze, ch.neck, bevel=0.1 * S,
        coll=coll)
    box(f"{name}_helmrim", (0.68 * S, 0.62 * S, 0.05 * S), (0, 0.01 * S, 0.46 * S), bronze, ch.neck, bevel=0.02 * S,
        coll=coll)
    box(f"{name}_neckguard", (0.62 * S, 0.16 * S, 0.06 * S), (0, 0.34 * S, 0.44 * S), bronze, ch.neck,
        rot=(D(-18), 0, 0), bevel=0.02 * S, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_cheek{sx}", (0.05 * S, 0.2 * S, 0.26 * S), (sx * 0.315 * S, -0.08 * S, 0.3 * S), bronze, ch.neck,
            bevel=0.02 * S, coll=coll)
    box(f"{name}_crest", (0.1 * S, 0.5 * S, 0.2 * S), (0, 0.02 * S, 0.76 * S), mat("#C8242A", rough=0.8), ch.neck,
        bevel=0.04 * S, coll=coll)
    box(f"{name}_crestk", (0.06 * S, 0.06 * S, 0.1 * S), (0, 0.02 * S, 0.66 * S), bronze, ch.neck, bevel=0.01 * S,
        coll=coll)
    belt(ch, "#4A2E1A", buckle="#C8963E")
    sandals(ch, skin=skin, strap="#4A2E1A", sole="#3A2414")
    if shield:
        sh = empty(f"{name}_shield", (0, 0, 0), coll=coll)
        box(f"{name}_shieldb", (0.72 * S, 0.08 * S, 1.1 * S), (0, 0, 0), mat("#B0242A", rough=0.5), sh,
            bevel=0.03 * S, coll=coll)
        decal(f"{name}_shieldf", f"{P}shield.png", (0.7 * S, 1.08 * S), (0, -0.045 * S, 0), sh, coll=coll, rough=0.45)
        hold(ch, sh, "L", loc=(0.12, -0.3, -0.5), rot=(0, 0, D(-6)))
        ch.shield = sh
        ch.pose(1, armL=(-8, 0, -4))
    if spear:
        sp = empty(f"{name}_spear", (0, 0, 0), coll=coll)
        box(f"{name}_spshaft", (0.05, 0.05, 2.0), (0, 0, 0.45), mat("#7A5230", rough=0.6), sp, bevel=0.01, coll=coll)
        box(f"{name}_sphead", (0.03, 0.03, 0.42), (0, 0, 1.6), mat(STEEL, metal=0.85, rough=0.25), sp, bevel=0.005,
            coll=coll)
        cone(f"{name}_sptip", 0.045, 0.14, (0, 0, 1.87), mat(STEEL, metal=0.85, rough=0.25), sp, verts=4, coll=coll)
        hold(ch, sp, "R", loc=(0.0, -0.04, -0.78), rot=(D(-8), 0, 0))
        ch.spear = sp
    return _start(ch, face)


# =============================================================================== townspeople
def make_citizen(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile"):
    """Townsperson (same k = same person): 4 outfits (men in tunics, women in long stolas with a palla), varied
    skins and hair."""
    r = random.Random(k * 13 + 5)
    o = k % 4
    woman = o in (1, 3)
    skin = ["#F2C9A6", "#E8B48A", "#D9A07A", "#C88A62", "#F0C090"][r.randrange(5)]
    cols = ["#E8D890", "#8AC08A", "#C8643C", "#8EC4E8"]
    ch = body(name, r.uniform(0.94, 1.08), skin, _torso(f"cit{o}"), arm=None, leg=f"{P}cit{o}_leg.png", top=cols[o],
              pants_top=cols[o], short_sleeve=f"{P}cit{o}_sleeve.png", faces=("cp_citw" if woman else "cp_cit",
                                                                              CIT_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    hc = ["#2A1A10", "#5A3420", "#141414", "#8A5A30", "#3A2A20"][r.randrange(5)]
    if woman:
        if r.random() < 0.5:
            bun(ch, hc)
        else:
            hair_long(ch, hc, seed=k, length=0.35, bangs=False)
        skirt(ch, mat(cols[o], rough=0.7, noise=0.05), r_top=0.42, r_bot=0.52, depth=0.78)
    else:
        if r.random() < 0.7:
            short_hair(ch, hc)
        else:
            hair_curly(ch, hc, seed=k, big=0.8, n=22)
        belt(ch, "#5A3A22", buckle="#B88A4A")
    sandals(ch, skin=skin)
    return _start(ch, face)


# =============================================================================== props in hand
def cutlass(name, coll=None):
    """Curved sword (origin at the grip, blade along +Z): grip, brass guard, three blade pieces bending back."""
    root = empty(name, (0, 0, 0), coll=coll)
    box(f"{name}_grip", (0.05, 0.06, 0.2), (0, 0, -0.04), mat("#3A2418", rough=0.6), root, bevel=0.01, coll=coll)
    sphere(f"{name}_pommel", 0.04, (0, 0, -0.15), mat(GOLD, metal=0.8, rough=0.3), root, segs=8, coll=coll)
    box(f"{name}_guard", (0.06, 0.2, 0.04), (0, 0, 0.08), mat(GOLD, metal=0.8, rough=0.3), root, bevel=0.01,
        coll=coll)
    steel = mat(STEEL, metal=0.85, rough=0.22)
    for k, (z, y, a) in enumerate(((0.26, 0.0, 0), (0.5, 0.02, -8), (0.72, 0.06, -18))):
        box(f"{name}_blade{k}", (0.02, 0.08, 0.26), (0, y, z), steel, root, rot=(D(a), 0, 0), bevel=0.005, coll=coll)
    return root


def knife(name, coll=None):
    """Short knife (origin at the grip, blade along +Z)."""
    root = empty(name, (0, 0, 0), coll=coll)
    box(f"{name}_grip", (0.04, 0.05, 0.14), (0, 0, -0.02), mat("#5A3A22", rough=0.6), root, bevel=0.01, coll=coll)
    box(f"{name}_blade", (0.02, 0.06, 0.22), (0, 0, 0.16), mat(STEEL, metal=0.85, rough=0.22), root, bevel=0.005,
        coll=coll)
    return root


def wax_tablet(name, coll=None):
    """Open diptych wax tablet (origin at its centre, leaves in the XZ plane, verse painted on both faces)."""
    root = empty(name, (0, 0, 0), coll=coll)
    box(f"{name}_wood", (0.42, 0.035, 0.32), (0, 0, 0), mat("#9A6A3A", rough=0.6), root, bevel=0.01, coll=coll)
    decal(f"{name}_f", f"{P}tablet.png", (0.4, 0.3), (0, -0.02, 0), root, coll=coll, rough=0.5)
    decal(f"{name}_b", f"{P}tablet.png", (0.4, 0.3), (0, 0.02, 0), root, rot=(0, 0, D(180)), coll=coll, rough=0.5)
    return root


def stylus(name, coll=None):
    root = empty(name, (0, 0, 0), coll=coll)
    box(f"{name}_s", (0.025, 0.025, 0.26), (0, 0, 0.08), mat("#C8A060", metal=0.6, rough=0.35), root, bevel=0.005,
        coll=coll)
    return root


def die(name, loc=(0, 0, 0), coll=None):
    """A little bone die with black pips on its faces."""
    root = empty(name, loc, coll=coll)
    box(f"{name}_c", (0.12, 0.12, 0.12), (0, 0, 0), mat("#F1E8D2", rough=0.4), root, bevel=0.02, coll=coll)
    pip = mat("#1A1418", rough=0.4)
    for k, (x, y, z) in enumerate(((0, -0.061, 0), (0.061, 0, 0.03), (0.061, 0, -0.03), (0, 0, 0.061),
                                   (-0.061, 0.03, 0.03), (-0.061, -0.03, -0.03), (0, 0.061, 0))):
        box(f"{name}_p{k}", (0.025, 0.025, 0.025), (x, y, z), pip, root, bevel=0.008, coll=coll)
    return root


def coin(name, loc=(0, 0, 0), coll=None, parent=None):
    """A silver coin (flat cylinder)."""
    return cylinder(name, 0.06, 0.012, loc, mat(SILVER, metal=0.9, rough=0.22), parent, verts=16, coll=coll)


def silver_bar(name, loc=(0, 0, 0), rot_z=0.0, coll=None, parent=None):
    """A silver ingot."""
    b = box(name, (0.34, 0.14, 0.09), loc, mat(SILVER, metal=0.9, rough=0.25), parent, rot=(0, 0, rot_z), bevel=0.02,
            coll=coll)
    return b


def grapes(name, coll=None):
    """A bunch of purple grapes (origin at the stem: the bunch hangs below it)."""
    root = empty(name, (0, 0, 0), coll=coll)
    m = mat("#6A2A6A", rough=0.3, spec=0.6)
    r = random.Random(7)
    for k in range(12):
        z = -0.04 - (k // 4) * 0.05
        w = 0.06 - (k // 4) * 0.012
        sphere(f"{name}_g{k}", 0.03, (r.uniform(-w, w), r.uniform(-w, w), z), m, root, segs=8, coll=coll)
    box(f"{name}_stem", (0.015, 0.015, 0.06), (0, 0, 0.0), mat("#5A7A2A"), root, bevel=0, coll=coll)
    return root


def drum(name, coll=None):
    """A frame drum (tambourine) held up: wooden ring + light skin (axis along Y)."""
    root = empty(name, (0, 0, 0), coll=coll)
    cylinder(f"{name}_ring", 0.24, 0.08, (0, 0, 0), mat("#8A5A30", rough=0.6), root, rot=(D(90), 0, 0), verts=20,
             coll=coll)
    cylinder(f"{name}_skin", 0.22, 0.085, (0, 0, 0), mat("#E8D8B0", rough=0.7), root, rot=(D(90), 0, 0), verts=20,
             coll=coll)
    return root


def cup(name, coll=None):
    """Clay cup (origin at the hand: cup above it)."""
    root = empty(name, (0, 0, 0), coll=coll)
    cylinder(f"{name}_c", 0.07, 0.14, (0, 0, 0.07), mat("#B8643A", rough=0.6), root, verts=12, coll=coll)
    cylinder(f"{name}_w", 0.06, 0.01, (0, 0, 0.135), mat("#6A1A2A", rough=0.2), root, verts=12, coll=coll)
    return root


# =============================================================================== gestures
def rest_arms(ch, f):
    """Natural arms at rest: small angles, hands close to the body (never horizontal)."""
    ch.pose(f, armL=(4, 0, -4), armR=(-6, 0, 4))


def hands_hips(ch, f, hold_to=None):
    """Hands on the hips (cocky)."""
    ch.pose(f, armL=(-12, 0, 32), armR=(-12, 0, -32))
    if hold_to:
        ch.pose(hold_to, armL=(-10, 0, 30), armR=(-10, 0, -30))


def arms_crossed(ch, f, hold_to=None):
    """Arms folded over the chest."""
    ch.pose(f, armL=(-62, 0, -58), armR=(-58, 0, 58))
    if hold_to:
        ch.pose(hold_to, armL=(-60, 0, -56), armR=(-56, 0, 56))


def hand_chest(ch, f, side="R"):
    """Hand flat on the chest ("ich!")."""
    if side == "R":
        ch.pose(f, armR=(-63, 0, 58))
    else:
        ch.pose(f, armL=(-63, 0, -58))


def laugh_belly(ch, f0, f1, face="laugh", seed=3):
    """Big laugh: head thrown back and shaking, one hand on the belly, the other arm loose."""
    r = random.Random(seed)
    if face in ch.faces:
        ch.set_face(f0, face)
    f, k = f0, 0
    while f < f1 + 30:
        ch.pose(f, neck=(-20 if k % 2 else -12, 0, r.uniform(-4, 4)), armR=(-48, 0, 58),
                armL=(-14 if k % 2 else -6, 0, 10))
        key(ch.hips, f, loc=(0, 0, 0.72 * ch.s + (0.025 * ch.s if k % 2 else 0)), rot=(D(-5 if k % 2 else -2), 0, 0))
        k += 1
        f += 4


def show_hand(ch, f, side="R", hold_to=None, up=140):
    """Hand raised beside the head, palm to the front (counting on fingers)."""
    sg = 1 if side == "L" else -1
    ch.pose(f - 5, **{"arm" + side: (-30, 0, sg * 4)})
    ch.pose(f, **{"arm" + side: (-up, 0, sg * 14)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-up + 4, 0, sg * 12)})


def shush(ch, f, hold_to=None):
    """Finger on the lips: right hand up to the mouth."""
    ch.pose(f - 5, armR=(-40, 0, 20))
    ch.pose(f, armR=(-108, 0, 58), neck=(4, 0, 0))
    if hold_to:
        ch.pose(hold_to, armR=(-106, 0, 57))


def wag_finger(ch, f0, f1, side="R"):
    """Raised index finger wagging (a warning, half a joke)."""
    sg = 1 if side == "L" else -1
    f, k = f0, 0
    while f < f1 + 20:
        ch.pose(f, **{"arm" + side: (-128, 0, sg * (8 if k % 2 else 24))})
        k += 1
        f += 5


def point_at(ch, f, side="R", up=0, hold_to=None, inward=0):
    """Arm stretched towards something (slightly up / inwards)."""
    sg = 1 if side == "L" else -1
    ch.pose(f - 5, **{"arm" + side: (-30, 0, sg * 4)})
    ch.pose(f, **{"arm" + side: (-90 - up, 0, -sg * inward)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-88 - up, 0, -sg * inward)})


def money_rub(ch, f0, f1):
    """Rubbing thumb and fingers ('Geld!'): right hand forward at chest height, little shakes."""
    f, k = f0, 0
    while f < f1 + 20:
        ch.pose(f, armR=(-75, 0, 18 if k % 2 else 26), armL=(-8, 0, -6))
        k += 1
        f += 3


def groan(chs, f0, f1, seed=4):
    """Losers' groan: head down, hands to the head."""
    r = random.Random(seed)
    for ch in chs:
        f = f0 + r.randint(0, 3)
        ch.pose(f, neck=(16, 0, 0), armL=(-150, 0, -40), armR=(-150, 0, 40))
        ch.pose(f1, neck=(20, 0, r.uniform(-8, 8)), armL=(-145, 0, -42), armR=(-148, 0, 42))


def tied(ch, f=0):
    """Hands tied behind the back with a rope ring around the chest."""
    S = ch.s
    ch.pose(max(0, f), armL=(22, 0, -10), armR=(22, 0, 10))
    box(f"{ch.name}_ropering", (0.79 * S, 0.41 * S, 0.07 * S), (0, 0, 0.42 * S), mat(ROPE, rough=0.9), ch.hips,
        bevel=0.02 * S, coll=ch.coll)
    box(f"{ch.name}_ropering2", (0.79 * S, 0.41 * S, 0.07 * S), (0, 0, 0.22 * S), mat(ROPE, rough=0.9), ch.hips,
        bevel=0.02 * S, coll=ch.coll)


def sit_ground(ch, f, ground_z, lean=0.0):
    """Sitting on the ground (legs stretched forward): hips one leg-thickness above the ground."""
    S = ch.s
    key(ch.hips, f, loc=(0, 0, ground_z - ch.root.location[2] + 0.19 * S), rot=(D(lean), 0, 0))
    ch.pose(f, legL=(-86, 0, 3), legR=(-86, 0, -3))


def lie_back(ch, f, ground_z):
    """Lying on the back (on a mat): the body tips back around the hips, legs along the ground."""
    S = ch.s
    key(ch.hips, f, loc=(0, 0, ground_z - ch.root.location[2] + 0.19 * S), rot=(D(-90), 0, 0))
    ch.pose(f, legL=(0, 0, 2), legR=(0, 0, -2), armL=(2, 0, -2), armR=(2, 0, 2), neck=(0, 0, 0))
