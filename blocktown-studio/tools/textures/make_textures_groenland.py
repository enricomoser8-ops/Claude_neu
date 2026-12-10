"""Textures of the GRÖNLAND world (prefix gr_): Erik der Rote (blue wool tunic with woven trim, leg wraps, red
hair and beard painted on his faces), the Icelandic men, women and kids, the old lawspeaker, the faces of every
figure (Erik: neutral angry shock smirk proud smile sad worried determined talk laugh closed excited wink), the
sheep, cow and seal faces, and the world images (arctic sea, shallows, ice cliff, snow, pebble beach, the green
fjord meadow, Icelandic grass, turf walls, striped sails, round shields, the GRÜNLAND sign in five carving
stages, the thought bubble).
Used by tools/blender/lib/groenland.py and groenland_people.py (video videos/03-groenland).

    python3 tools/textures/make_textures_groenland.py               # everything
    python3 tools/textures/make_textures_groenland.py faces         # only some groups: outfits faces world signs

No flags anywhere (shields and sails carry plain stripes, halves, spirals), no horned helmets, no brands.
"""
import math
import random
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

import faces as F
from toolkit import (BC, Canvas, hx, mul, mula, finish, folds, buttons, stitch, text, body_parts, FACE_W, FACE_H,
                     OUT)
from faces import draw, eye_open, brows, closed_eyes, blush, freckles, BLK, WHT, MOUTH, E

P = "gr_"
# expressions per figure (groenland_people.py uses the same lists: keep them identical)
ERIK_EXPRS = ["neutral", "angry", "shock", "smirk", "proud", "smile", "sad", "worried", "determined", "talk",
              "laugh", "closed", "excited", "wink"]
VIL_EXPRS = ["neutral", "smile", "excited", "laugh", "shock", "scared", "worried", "talk", "closed", "angry", "sad"]
KID_EXPRS = ["neutral", "smile", "excited", "laugh", "scared", "shock", "closed"]
OLD_EXPRS = ["neutral", "angry", "determined", "talk", "closed", "deadpan", "shock"]
SHEEP_EXPRS = ["calm", "happy", "chew", "shock", "closed"]
COW_EXPRS = ["calm", "happy", "chew", "shock", "closed"]
SEAL_EXPRS = ["calm", "curious", "shock", "closed"]

ERIK_BLUE = "#2E5E92"
ERIK_HAIR = "#C8501E"
TRIM_R, TRIM_Y = "#B8322E", "#E8B840"
LEATHER = "#6A3E1E"
BRASS = "#D8A840"
WOOL = "#E8DCC0"


# =============================================================================== shared pieces
def trim_band(c, x0, x1, z, h, base=TRIM_R, dots=TRIM_Y, step=0.05):
    """Tablet-woven band: a coloured strip with a row of small diamonds."""
    c.rect(x0, z + h / 2, x1, z - h / 2, hx(base))
    x = x0 + step / 2
    while x < x1:
        c.poly([(x, z + h * 0.32), (x + h * 0.32, z), (x, z - h * 0.32), (x - h * 0.32, z)], hx(dots))
        x += step


def keyhole(c, col, trim=TRIM_R, dots=TRIM_Y):
    """Viking tunic neck: a keyhole opening framed by the woven band."""
    c.poly([(-0.09, 0.37), (0.09, 0.37), (0.03, 0.22), (-0.03, 0.22)], mul(col, 0.62))
    for sx in (-1, 1):
        c.line([(sx * 0.1, 0.37), (sx * 0.035, 0.21)], hx(trim), 0.03)
    c.line([(-0.12, 0.365), (0.12, 0.365)], hx(trim), 0.03)
    for k in range(4):
        z = 0.34 - k * 0.04
        for sx in (-1, 1):
            c.ell(sx * (0.095 - k * 0.016), z, 0.007, 0.007, hx(dots))


def belt_band(c, w, z=-0.2, col=LEATHER, buckle=BRASS, knife=False, pouch=False):
    c.rect(-w / 2, z + 0.03, w / 2, z - 0.03, hx(col))
    c.rect(-0.035, z + 0.04, 0.035, z - 0.04, hx(buckle), r=0.006)
    c.rect(-0.018, z + 0.022, 0.018, z - 0.022, hx(col), r=0.004)
    if knife:                                              # seax in its sheath, hanging across the front
        c.poly([(0.08, z - 0.03), (0.3, z - 0.07), (0.3, z - 0.11), (0.08, z - 0.08)], hx("#4A2A14"))
        c.rect(0.04, z - 0.025, 0.1, z - 0.085, hx("#8A5A30"), r=0.008)
        for x in (0.14, 0.2, 0.26):
            c.ell(x, z - 0.075, 0.006, 0.006, hx(BRASS))
    if pouch:
        c.rect(-0.26, z - 0.03, -0.14, z - 0.15, hx("#7A5030"), r=0.02)
        c.line([(-0.26, z - 0.07), (-0.14, z - 0.07)], hx("#5A3418"), 0.008)


def legwraps(name, trouser, wrap, shoe="#5A3418", seed=1):
    """Leg image: wool trousers above the knee, crossed leg wraps (winingas) below, leather shoes."""
    c = BC(0.36, 0.62, 420, hx(trouser))
    c.line([(0.0, 0.31), (0.0, 0.02)], mul(trouser, 0.8), 0.008)
    c.rect(-0.18, 0.04, 0.18, -0.26, hx(wrap))
    z = 0.04
    while z > -0.26:                                        # the wound strips
        c.line([(-0.18, z), (0.18, z - 0.04)], mul(wrap, 0.72), 0.01)
        z -= 0.045
    c.line([(-0.18, 0.04), (0.18, 0.04)], mul(wrap, 0.6), 0.012)
    for x in (-0.1, 0.1):                                   # garter ties
        c.line([(x, 0.06), (x + 0.02, -0.02)], hx("#8A3A22"), 0.01)
    c.rect(-0.18, -0.26, 0.18, -0.31, hx(shoe))
    folds(c, [[(-0.12, 0.2), (0.1, 0.16)], [(-0.1, 0.12), (0.12, 0.1)]], col=(0, 0, 0, 50))
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


def dress_leg(name, col, hem, seed=1):
    """Women: the long under-dress reaches the shoes (the leg blocks read as a long skirt)."""
    c = BC(0.36, 0.62, 420, hx(col))
    c.line([(0.0, 0.31), (0.0, -0.22)], mul(col, 0.84), 0.01)
    trim_band(c, -0.18, 0.18, -0.235, 0.04, base=hem, dots="#F2E6C0", step=0.04)
    c.rect(-0.18, -0.27, 0.18, -0.31, hx("#4A2A14"))
    folds(c, [[(-0.08, 0.28), (-0.1, -0.2)], [(0.09, 0.26), (0.11, -0.2)]], col=(0, 0, 0, 45))
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


# =============================================================================== Erik
def erik():
    """Erik der Rote: blue wool tunic with a red-and-yellow woven band at the keyhole neck, the cuffs and the hem,
    a leather belt with a brass buckle, a seax in its sheath and a pouch; the cloak and its fur collar are 3D.
    Grey-brown trousers, cream leg wraps, brown leather shoes."""
    blue = ERIK_BLUE

    def front(c, w):
        keyhole(c, blue)
        belt_band(c, w, -0.19, knife=True, pouch=True)
        trim_band(c, -w / 2, w / 2, -0.33, 0.05)
        for sx in (-1, 1):                                  # the cloak straps over the shoulders
            c.rect(sx * 0.3, 0.37, sx * 0.37, 0.05, hx("#7A4426"))
        folds(c, [[(-0.26, 0.12), (-0.22, -0.15)], [(0.27, 0.1), (0.23, -0.15)], [(-0.1, -0.24), (-0.06, -0.36)],
                  [(0.12, -0.24), (0.08, -0.36)]], col=(0, 0, 0, 55))

    def back(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.12, hx("#7A4426"))     # the cloak hangs over the back
        c.line([(-0.37, -0.12), (0.37, -0.12)], hx("#5A2E16"), 0.02)
        belt_band(c, w, -0.19)
        trim_band(c, -w / 2, w / 2, -0.33, 0.05)
        folds(c, [[(-0.2, 0.3), (-0.16, -0.1)], [(0.18, 0.3), (0.14, -0.1)]], col=(0, 0, 0, 60))

    def side(c, w):
        belt_band(c, w, -0.19)
        trim_band(c, -w / 2, w / 2, -0.33, 0.05)
        c.rect(0.08, 0.37, w / 2, -0.12, hx("#7A4426"))

    def sleeve(c, w):
        trim_band(c, -w / 2, w / 2, -0.27, 0.05)
        c.rect(-w / 2, 0.37, w / 2, 0.26, hx("#7A4426"))       # the cloak on the shoulder
        folds(c, [[(-0.1, 0.1), (0.08, 0.06)], [(-0.08, -0.08), (0.1, -0.12)]], col=(0, 0, 0, 45))

    body_parts(f"{P}erik", blue, front, back, side, sleeve, seed=701)
    legwraps(f"{P}erik", "#6E6252", "#E2D6B8", seed=702)


# =============================================================================== Icelanders
MEN = [  # tunic, trim, trim dots, trousers, wraps
    ("#B0502A", "#E8B840", "#2E5E92", "#5A5048", "#C8BC9A"),
    ("#C89A3A", "#3E7A4A", "#F2E6C0", "#4A4A52", "#B8A888"),
    ("#6E8A6A", "#B8322E", "#F2E6C0", "#6A5440", "#D8CCAE"),
]
WOMEN = [  # apron dress, under-dress, hem, brooch
    ("#B8322E", "#E8DCC0", "#2E5E92", BRASS),
    ("#3E7A4A", "#B8D0E0", "#E8B840", "#C8C8D0"),
    ("#2E5E92", "#EADFC6", "#B8322E", BRASS),
]


def men():
    for k, (col, trim, dots, trous, wrap) in enumerate(MEN):
        def front(c, w, col=col, trim=trim, dots=dots, k=k):
            keyhole(c, col, trim, dots)
            belt_band(c, w, -0.17 - 0.02 * k, knife=k != 1, pouch=k == 1)
            trim_band(c, -w / 2, w / 2, -0.33, 0.045, base=trim, dots=dots)
            folds(c, [[(-0.26, 0.12), (-0.22, -0.12)], [(0.27, 0.1), (0.23, -0.12)]], col=(0, 0, 0, 50))

        def back(c, w, trim=trim, dots=dots, k=k):
            belt_band(c, w, -0.17 - 0.02 * k)
            trim_band(c, -w / 2, w / 2, -0.33, 0.045, base=trim, dots=dots)
            folds(c, [[(-0.2, 0.3), (-0.16, -0.1)], [(0.18, 0.3), (0.14, -0.1)]], col=(0, 0, 0, 50))

        def side(c, w, trim=trim, dots=dots, k=k):
            belt_band(c, w, -0.17 - 0.02 * k)
            trim_band(c, -w / 2, w / 2, -0.33, 0.045, base=trim, dots=dots)

        def sleeve(c, w, trim=trim, dots=dots):
            trim_band(c, -w / 2, w / 2, -0.27, 0.045, base=trim, dots=dots)

        body_parts(f"{P}man{k}", col, front, back, side, sleeve, seed=710 + k * 3)
        legwraps(f"{P}man{k}", trous, wrap, seed=711 + k * 3)


def women():
    """Apron dress (smokkr) on straps over a long under-dress, two oval brooches with a string of beads."""
    for k, (apron, under, hem, brooch) in enumerate(WOMEN):
        def front(c, w, apron=apron, under=under, hem=hem, brooch=brooch):
            c.rect(-w / 2, 0.37, w / 2, 0.16, hx(under))
            c.rect(-0.3, 0.2, 0.3, -0.37, hx(apron))
            for sx in (-1, 1):
                c.rect(sx * 0.2, 0.37, sx * 0.13, 0.18, hx(apron))                       # straps
                c.ell(sx * 0.17, 0.17, 0.05, 0.035, hx(brooch))                           # oval brooches
                c.ell(sx * 0.17, 0.175, 0.025, 0.015, mul(brooch, 0.75))
            for j in range(9):                                                          # beads
                a = math.radians(200 + j * 140 / 8)
                c.ell(math.cos(a) * 0.17, 0.12 + math.sin(a) * 0.08, 0.011, 0.011,
                      hx(["#E8B840", "#2E8AB8", "#B8322E"][j % 3]))
            trim_band(c, -0.3, 0.3, 0.19, 0.03, base=hem, dots="#F2E6C0", step=0.04)
            folds(c, [[(-0.18, 0.0), (-0.2, -0.36)], [(0.18, 0.0), (0.2, -0.36)], [(0.0, -0.05), (0.02, -0.36)]],
                  col=(0, 0, 0, 50))

        def back(c, w, apron=apron, under=under, hem=hem):
            c.rect(-w / 2, 0.37, w / 2, 0.16, hx(under))
            c.rect(-0.3, 0.2, 0.3, -0.37, hx(apron))
            for sx in (-1, 1):
                c.rect(sx * 0.2, 0.37, sx * 0.13, 0.18, hx(apron))
            trim_band(c, -0.3, 0.3, 0.19, 0.03, base=hem, dots="#F2E6C0", step=0.04)

        def side(c, w, apron=apron, under=under):
            c.rect(-w / 2, 0.37, w / 2, 0.16, hx(under))
            c.rect(-w / 2, 0.2, w / 2, -0.37, hx(apron))

        def sleeve(c, w, under=under, hem=hem):
            trim_band(c, -w / 2, w / 2, -0.28, 0.04, base=hem, dots="#F2E6C0", step=0.04)

        body_parts(f"{P}wom{k}", under, front, back, side, sleeve, seed=730 + k * 3)
        dress_leg(f"{P}wom{k}", apron, hem, seed=731 + k * 3)


def kids():
    """Kid 0: green tunic with a yellow band and a belt; kid 1: little apron dress (yellow over cream)."""
    def f0(c, w):
        keyhole(c, "#4A9A5A", "#E8B840", "#B8322E")
        belt_band(c, w, -0.2)
        trim_band(c, -w / 2, w / 2, -0.33, 0.045, base="#E8B840", dots="#B8322E")

    def b0(c, w):
        belt_band(c, w, -0.2)
        trim_band(c, -w / 2, w / 2, -0.33, 0.045, base="#E8B840", dots="#B8322E")

    body_parts(f"{P}kid0", "#4A9A5A", f0, b0, b0, None, seed=750)
    legwraps(f"{P}kid0", "#7A6A58", "#D8CCAE", seed=751)

    def f1(c, w):
        c.rect(-w / 2, 0.37, w / 2, 0.18, hx("#EADFC6"))
        c.rect(-0.3, 0.2, 0.3, -0.37, hx("#E8B840"))
        for sx in (-1, 1):
            c.rect(sx * 0.2, 0.37, sx * 0.13, 0.18, hx("#E8B840"))
            c.ell(sx * 0.17, 0.18, 0.04, 0.03, hx("#C8C8D0"))
        folds(c, [[(-0.15, 0.0), (-0.17, -0.36)], [(0.15, 0.0), (0.17, -0.36)]], col=(0, 0, 0, 45))

    def bk1(c, w):
        c.rect(-w / 2, 0.37, w / 2, 0.18, hx("#EADFC6"))
        c.rect(-0.3, 0.2, 0.3, -0.37, hx("#E8B840"))

    body_parts(f"{P}kid1", "#EADFC6", f1, bk1, bk1, None, seed=752)
    dress_leg(f"{P}kid1", "#E8B840", "#B8322E", seed=753)


def lawspeaker():
    """The old lawspeaker: long dark-blue tunic with a gold band, a heavy belt, a grey cloak over the back."""
    col = "#26406A"

    def front(c, w):
        keyhole(c, col, "#E8B840", "#B8322E")
        belt_band(c, w, -0.2, col="#3A2414", pouch=True)
        trim_band(c, -w / 2, w / 2, -0.33, 0.05, base="#E8B840", dots="#B8322E")
        for sx in (-1, 1):
            c.rect(sx * 0.3, 0.37, sx * 0.37, 0.0, hx("#8A8A90"))
        folds(c, [[(-0.24, 0.12), (-0.2, -0.15)], [(0.24, 0.1), (0.2, -0.15)]], col=(0, 0, 0, 55))

    def back(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.2, hx("#8A8A90"))
        trim_band(c, -w / 2, w / 2, -0.33, 0.05, base="#E8B840", dots="#B8322E")

    def side(c, w):
        belt_band(c, w, -0.2, col="#3A2414")
        trim_band(c, -w / 2, w / 2, -0.33, 0.05, base="#E8B840", dots="#B8322E")

    def sleeve(c, w):
        trim_band(c, -w / 2, w / 2, -0.27, 0.05, base="#E8B840", dots="#B8322E")
        c.rect(-w / 2, 0.37, w / 2, 0.24, hx("#8A8A90"))

    body_parts(f"{P}old", col, front, back, side, sleeve, seed=760)
    dress_leg(f"{P}old", col, "#E8B840", seed=761)


# =============================================================================== faces
_BROW = [BLK]


def _brow(c, x, z, ang, w=0.1, t=0.026):
    """faces.brow with a colour of our own (Erik's eyebrows are red, not black)."""
    dx, dz = math.cos(math.radians(ang)) * w / 2, math.sin(math.radians(ang)) * w / 2
    c.line([(x - dx, z - dz), (x + dx, z + dz)], _BROW[0], t * 1.15)


F.brow = _brow                       # faces.draw() / brows() look brow() up at call time


def draw_extra(c, expr):
    """Expressions faces.py does not have: wink (one eye shut, sly half smile)."""
    if expr == "wink":
        eye_open(c, -E, 0.035)
        c.line(c.arc_pts(E, 0.03, 0.045, 0.03, 20, 160), BLK, 0.016)
        F.brow(c, -E, 0.15, 8)
        F.brow(c, E, 0.11, -6)
        c.line([(-0.05, -0.07)] + c.arc_pts(0.03, -0.035, 0.055, 0.042, 200, 330)[2:], BLK, 0.016)
        blush(c, 70)
        return True
    return False


def face_png(name, expr, brow_col="#17151C", stache=None, beard=None, cheeks=None, lashes=False, lips=None,
             frk=False):
    """One face image (0.44 x 0.36 m): expression + painted eyebrows / moustache / beard fringe."""
    _BROW[0] = hx(brow_col)
    c = Canvas(FACE_W, FACE_H, 1024)
    if cheeks:
        for sx in (-1, 1):
            c.ell(sx * 0.15, -0.04, 0.045, 0.026, hx(cheeks, 120))
    if frk:
        freckles(c, seed=sum(map(ord, name)))
    if beard:                                                     # beard fringe along the jaw, joins the 3D beard
        col = hx(beard)
        c.poly([(-0.22, -0.02), (-0.17, -0.02), (-0.15, -0.12), (-0.08, -0.15), (0.08, -0.15), (0.15, -0.12),
                (0.17, -0.02), (0.22, -0.02), (0.22, -0.18), (-0.22, -0.18)], col)
        r = random.Random(sum(map(ord, name)))
        for _ in range(40):
            x = r.uniform(-0.2, 0.2)
            c.line([(x, -0.17), (x + r.uniform(-0.01, 0.01), -0.13 - 0.02 * (abs(x) > 0.15))], mul(beard, 0.78),
                   0.006)
    if not draw_extra(c, expr):
        draw(c, expr)
    if lashes and expr not in ("laugh", "closed", "proud"):
        for sx in (-1, 1):
            for k in range(3):
                c.line([(sx * (E + 0.02 + k * 0.012), 0.085), (sx * (E + 0.035 + k * 0.016), 0.11)], BLK, 0.007)
    if lips and expr in ("neutral", "closed", "proud", "sad", "worried"):
        c.ell(0, -0.07, 0.045, 0.02, hx(lips, 200))
    if stache:
        col = hx(stache)
        for sx in (-1, 1):
            c.poly([(0, -0.026), (sx * 0.014, -0.02), (sx * 0.068, -0.03), (sx * 0.09, -0.058),
                    (sx * 0.05, -0.05), (0, -0.04)], col)
    c.save(name)
    _BROW[0] = BLK


def faces():
    for e in ERIK_EXPRS:
        face_png(f"face_gr_erik_{e}.png", e, brow_col="#9A3A16", stache=ERIK_HAIR, beard=ERIK_HAIR,
                 cheeks="#F09878", frk=True)
    for e in VIL_EXPRS:
        face_png(f"face_gr_man_{e}.png", e, brow_col="#5A3A22", cheeks="#F0A890")
        face_png(f"face_gr_manb_{e}.png", e, brow_col="#3A2A1A", stache="#5A3A22", beard="#5A3A22")
        face_png(f"face_gr_manl_{e}.png", e, brow_col="#B88A40", stache="#D8B060")
        face_png(f"face_gr_wom_{e}.png", e, brow_col="#6A4426", lashes=True, lips="#C8506A", cheeks="#FF9AB0")
    for e in KID_EXPRS:
        face_png(f"face_gr_kid_{e}.png", e, brow_col="#B87A3A", frk=True, cheeks="#FF9AB0")
    for e in OLD_EXPRS:
        face_png(f"face_gr_old_{e}.png", e, brow_col="#D8D4CC", stache="#E8E4DC", beard="#E8E4DC")
    animal_faces()


def animal_faces():
    """Sheep, cow and seal faces (decals on the front of their heads): big shiny eyes, simple mouths."""
    def eye(c, x, z, k=1.0, look=(0.0, 0.0)):
        c.ell(x, z, 0.04 * k, 0.05 * k, BLK)
        c.ell(x + 0.013 * k + look[0], z + 0.02 * k + look[1], 0.014 * k, 0.016 * k, WHT)

    def arc_eye(c, x, z, up=True):
        pts = c.arc_pts(x, z, 0.04, 0.03, 20 if up else 200, 160 if up else 340)
        c.line(pts, BLK, 0.014)

    for kind, exprs, w, h in (("sheep", SHEEP_EXPRS, 0.3, 0.24), ("cow", COW_EXPRS, 0.4, 0.26),
                              ("seal", SEAL_EXPRS, 0.32, 0.24)):
        ex = 0.075 if kind != "cow" else 0.11
        for e in exprs:
            c = Canvas(w, h, 512)
            if e in ("calm", "chew", "curious"):
                for sx in (-1, 1):
                    eye(c, sx * ex, 0.03, k=1.1 if e == "curious" else 1.0)
            elif e == "happy":
                for sx in (-1, 1):
                    arc_eye(c, sx * ex, 0.03)
                    c.ell(sx * (ex + 0.04), -0.02, 0.028, 0.014, hx("#FF7A8A", 140))
            elif e == "shock":
                for sx in (-1, 1):
                    c.ell(sx * ex, 0.035, 0.05, 0.06, WHT, outline=BLK, width=0.008)
                    c.ell(sx * ex, 0.03, 0.016, 0.02, BLK)
            elif e == "closed":
                for sx in (-1, 1):
                    arc_eye(c, sx * ex, 0.04, up=False)
            if kind == "seal":                                                    # nose, whiskers, mouth
                c.ell(0, -0.04, 0.03, 0.02, BLK)
                for sx in (-1, 1):
                    for j in range(3):
                        c.line([(sx * 0.05, -0.05 - j * 0.012), (sx * 0.14, -0.04 - j * 0.03)], hx("#3A3A40"), 0.004)
                if e == "shock":
                    c.ell(0, -0.085, 0.018, 0.022, MOUTH)
                else:
                    c.line(c.arc_pts(0, -0.06, 0.03, 0.015, 200, 340), BLK, 0.008)
            elif e == "chew":                                                     # a blade of grass in the mouth
                c.line([(-0.02, -0.08), (0.1, -0.05), (0.14, -0.02)], hx("#5AB83A"), 0.012)
            elif e == "shock" and kind == "sheep":
                c.ell(0, -0.08, 0.02, 0.025, MOUTH)
            c.save(f"{P}{kind}_{e}.png")


# =============================================================================== world
def world():
    sea()
    shallow()
    ice()
    snow()
    beach()
    meadow()
    grass()
    turf()
    sails()
    shields()
    bubble()


def sea():
    """Arctic sea tile (30 x 30 m): deep teal blue, long swells, small white crests, a few slush flecks."""
    r = random.Random(81)
    c = BC(30.0, 30.0, 1024, hx("#1F6E9E"))
    for _ in range(80):
        c.ell(r.uniform(-15, 15), r.uniform(-15, 15), r.uniform(2.0, 5.0), r.uniform(0.3, 0.7), mula("#195E8C", 1, 150))
    for _ in range(60):
        c.ell(r.uniform(-15, 15), r.uniform(-15, 15), r.uniform(1.2, 3.5), r.uniform(0.25, 0.5), mula("#3A8CBC", 1, 140))
    for _ in range(110):
        x, z = r.uniform(-14.5, 14.5), r.uniform(-14.5, 14.5)
        c.line(c.arc_pts(x, z, r.uniform(0.4, 1.0), 0.14, 20, 160, 10), hx("#EAF6FF", 190), 0.08)
    for _ in range(40):
        c.ell(r.uniform(-15, 15), r.uniform(-15, 15), r.uniform(0.1, 0.3), r.uniform(0.08, 0.2), hx("#D8ECF6", 150))
    c.save(f"{P}sea.png")


def shallow():
    """Green-turquoise shallows in front of a beach (60 x 20 m, transparent at the edges)."""
    c = Canvas(60.0, 20.0, 1024)
    n = 24
    for k in range(n):
        t = k / (n - 1)
        c.ell(0, 4.0 * t, 30.0 * (1 - 0.3 * t), 10.0 * (1 - 0.6 * t), mula("#3AB0B8", 1.0, int(12 + 150 * t ** 0.8)))
    c.save(f"{P}shallow.png")


def ice():
    """Glacier cliff face (one image per side of an ice block): white top band with snow, blue-white ice with
    vertical crevasses and layered bands, deeper blue at the foot."""
    r = random.Random(83)
    c = BC(10.0, 12.0, 768, hx("#CFE6F4"))
    a = np.array(c.im).astype(np.float32)
    h = a.shape[0]
    t = np.linspace(0, 1, h)[:, None]
    top, bot = np.array(hx("#EEF7FC")[:3], np.float32), np.array(hx("#7EB8DC")[:3], np.float32)
    a[..., :3] = top * (1 - t[..., None] ** 1.3) + bot * (t[..., None] ** 1.3)
    c.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    c.d = ImageDraw.Draw(c.im, "RGBA")
    for k in range(9):                                                   # layered bands
        z = 5.0 - k * 1.25 + r.uniform(-0.2, 0.2)
        c.line([(-5, z), (-2, z + r.uniform(-0.3, 0.3)), (1, z + r.uniform(-0.3, 0.3)), (5, z)],
               hx("#A8D0EA", 120), 0.09)
    for _ in range(26):                                                  # crevasses
        x = r.uniform(-4.8, 4.8)
        z0 = r.uniform(1.0, 5.6)
        L = r.uniform(2.0, 6.0)
        pts = [(x, z0)]
        for j in range(4):
            pts.append((pts[-1][0] + r.uniform(-0.25, 0.25), z0 - L * (j + 1) / 4))
        c.line(pts, hx("#5A9CCC", 200), r.uniform(0.06, 0.16))
        c.line([(p[0] + 0.07, p[1]) for p in pts], hx("#FFFFFF", 150), 0.04)
    c.rect(-5, 6, 5, 5.5, hx("#F6FBFF"))                                  # snow cap
    for k in range(20):
        x = -5 + k * 0.52
        c.ell(x, 5.5, 0.3, r.uniform(0.1, 0.35), hx("#F6FBFF"))
    finish(c, 4, 84, sides=False, top=1.02, bottom=0.92)
    c.save(f"{P}ice.png")
    c = BC(8.0, 8.0, 512, hx("#EAF4FA"))                                   # top of the ice (seen from above)
    for _ in range(60):
        c.ell(r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(0.3, 1.2), r.uniform(0.1, 0.4), hx("#D2E6F2", 160))
    for _ in range(14):
        x, z = r.uniform(-3.5, 3.5), r.uniform(-3.5, 3.5)
        c.line([(x, z), (x + r.uniform(-1.5, 1.5), z + r.uniform(-0.3, 0.3))], hx("#A8CCE4", 170), 0.05)
    finish(c, 3, 85, sides=False, top=1.0, bottom=0.97)
    c.save(f"{P}icetop.png")


def snow():
    """Snow patch (12 x 12 m, transparent soft edge): blue-white with soft shadows (never pure white)."""
    r = random.Random(86)
    c = Canvas(12.0, 12.0, 768)
    for k in range(10):
        t = k / 9
        c.ell(0, 0, 6.0 * (1 - 0.25 * t), 5.4 * (1 - 0.25 * t), mula("#E4EEF6", 1.0, int(40 + 215 * t ** 0.5)))
    for _ in range(40):
        c.ell(r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(0.3, 1.0), r.uniform(0.15, 0.4), hx("#C8DAEA", 140))
    c.save(f"{P}snow.png")


def beach():
    """Dark pebble beach (10 x 6 m): grey and blue-grey stones, a wet band, a few shells and kelp."""
    r = random.Random(87)
    c = BC(10.0, 6.0, 1024, hx("#8A8C90"))
    for _ in range(520):
        x, z = r.uniform(-5, 5), r.uniform(-3, 3)
        c.ell(x, z, r.uniform(0.04, 0.12), r.uniform(0.03, 0.09),
              hx(r.choice(["#6E7076", "#9EA0A6", "#7A7E88", "#B4B2AE", "#5E6068"])))
    for _ in range(12):
        x, z = r.uniform(-4.5, 4.5), r.uniform(-2.5, 2.5)
        c.line([(x, z), (x + r.uniform(-0.4, 0.4), z + r.uniform(-0.2, 0.2))], hx("#4A5A2A"), 0.05)   # kelp
    finish(c, 5, 88, sides=False)
    c.save(f"{P}beach.png")


def meadow():
    """The green fjord meadow (16 x 10 m, soft transparent edge): lush grass strokes, white and yellow arctic
    flowers, purple saxifrage: the only green on the ice coast."""
    r = random.Random(89)
    c = Canvas(16.0, 10.0, 1024)
    for k in range(12):
        t = k / 11
        c.ell(0, 0, 8.0 * (1 - 0.22 * t), 5.0 * (1 - 0.22 * t), mula("#5AB040", 1.0, int(50 + 205 * t ** 0.5)))
    for _ in range(900):
        x, z = r.uniform(-6.5, 6.5), r.uniform(-3.8, 3.8)
        if (x / 7.0) ** 2 + (z / 4.2) ** 2 > 1:
            continue
        a = r.uniform(-0.4, 0.4)
        c.line([(x, z), (x + math.sin(a) * 0.15, z + 0.15)], hx(r.choice(["#3E9A34", "#6AC84A", "#4AA83A"])), 0.025)
    for _ in range(160):
        x, z = r.uniform(-6, 6), r.uniform(-3.5, 3.5)
        if (x / 6.6) ** 2 + (z / 4.0) ** 2 > 1:
            continue
        col = r.choice(["#FFFFFF", "#F6D84A", "#C87AD8", "#FFFFFF"])
        for j in range(5):
            a = math.radians(j * 72)
            c.ell(x + 0.05 * math.cos(a), z + 0.05 * math.sin(a), 0.035, 0.035, hx(col))
        c.ell(x, z, 0.025, 0.025, hx("#F6C83A"))
    c.save(f"{P}meadow.png")


def grass():
    """Icelandic home-field grass (12 x 12 m, tiles): bright green with darker tussocks and small flowers."""
    r = random.Random(90)
    c = BC(12.0, 12.0, 1024, hx("#5AA844"))
    for _ in range(170):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.2, 0.7), r.uniform(0.15, 0.5),
              mula(r.choice(["#4A9838", "#6AB850", "#7AC058"]), 1.0, 150))
    for _ in range(80):
        x, z = r.uniform(-6, 6), r.uniform(-6, 6)
        c.ell(x, z, 0.05, 0.05, hx(r.choice(["#FFFFFF", "#F6D84A"])))
    finish(c, 6, 91, sides=False)
    c.save(f"{P}grass.png")
    c = BC(3.0, 12.0, 512, hx("#9A8466"))                                   # trodden path
    for _ in range(160):
        c.ell(r.uniform(-1.5, 1.5), r.uniform(-6, 6), r.uniform(0.03, 0.1), r.uniform(0.02, 0.08),
              hx(r.choice(["#7A6A54", "#B4A288", "#8A7A60"])))
    for sx in (-1, 1):
        for _ in range(40):
            c.ell(sx * 1.45, r.uniform(-6, 6), r.uniform(0.08, 0.25), r.uniform(0.1, 0.3), hx("#5AA844"))
    finish(c, 5, 92, sides=False)
    c.save(f"{P}path.png")


def turf():
    """Turf wall of a longhouse (4 x 2 m): sod blocks laid in a herringbone, a thin grass line between rows."""
    r = random.Random(93)
    c = BC(4.0, 2.0, 512, hx("#6A5A3A"))
    z, row = 1.0, 0
    while z > -1.0:
        x = -2.0 - (0.2 if row % 2 else 0.0)
        while x < 2.0:
            sg = 1 if row % 2 else -1
            col = r.choice(["#7A6440", "#6A5636", "#84704A", "#5E4C30"])
            c.poly([(x, z), (x + 0.36, z), (x + 0.36 + sg * 0.12, z - 0.3), (x + sg * 0.12, z - 0.3)], hx(col))
            c.line([(x, z), (x + sg * 0.12, z - 0.3)], hx("#4A3A22"), 0.015)
            x += 0.4
        c.line([(-2, z - 0.31), (2, z - 0.31)], hx("#5A9A40"), 0.035)
        z -= 0.34
        row += 1
    finish(c, 5, 94, sides=False)
    c.save(f"{P}turf.png")


def sails():
    """Square wool sails (5.6 x 5 m): red-white vertical stripes (Erik's ship), blue-white, yellow-red; reef
    lines and seams. Plain stripes only: no emblem, no flag."""
    for nm, a, b in (("rw", "#B8322E", "#F2E8D2"), ("bw", "#2E5E92", "#F2E8D2"), ("yr", "#E8B840", "#B8322E")):
        c = BC(5.6, 5.0, 900, hx(b))
        n = 7
        for k in range(n):
            if k % 2 == 0:
                x0 = -2.8 + k * 5.6 / n
                c.rect(x0, 2.5, x0 + 5.6 / n, -2.5, hx(a))
        for z in (-1.5, -0.5, 0.5, 1.5):
            c.line([(-2.8, z), (2.8, z)], mula("#5A4A36", 1.0, 90), 0.025)
        c.rect(-2.8, 2.5, 2.8, 2.3, mul(b, 0.8))
        c.rect(-2.8, -2.3, 2.8, -2.5, mul(b, 0.8))
        finish(c, 6, 95, sides=False, top=1.04, bottom=0.92)
        c.save(f"{P}sail_{nm}.png")


def shields():
    """Round wooden shields (1 x 1 m, transparent outside): painted halves, quarters in two colours, a spiral, a
    plain one with a ring; iron rim and a central boss."""
    designs = [("#B8322E", "#E8B840", "half"), ("#2E5E92", "#F2E8D2", "quarter"), ("#3E7A4A", "#F2E8D2", "spiral"),
               ("#E8B840", "#2A2A2E", "ring")]
    for k, (a, b, kind) in enumerate(designs):
        c = Canvas(1.0, 1.0, 512)
        c.ell(0, 0, 0.48, 0.48, hx(a))
        if kind == "half":
            c.d.pieslice([c.p(-0.48, 0.48), c.p(0.48, -0.48)], 90, 270, fill=hx(b))
        elif kind == "quarter":
            c.d.pieslice([c.p(-0.48, 0.48), c.p(0.48, -0.48)], 0, 90, fill=hx(b))
            c.d.pieslice([c.p(-0.48, 0.48), c.p(0.48, -0.48)], 180, 270, fill=hx(b))
        elif kind == "spiral":
            pts = [(0.4 * (j / 60) * math.cos(j * 0.32), 0.4 * (j / 60) * math.sin(j * 0.32)) for j in range(61)]
            c.line(pts, hx(b), 0.05)
        else:
            c.ell(0, 0, 0.32, 0.32, None, outline=hx(b), width=0.07)
        for j in range(12):                                                  # planks
            x = -0.45 + j * 0.08
            c.line([(x, -0.45), (x, 0.45)], (0, 0, 0, 28), 0.006)
        c.ell(0, 0, 0.48, 0.48, None, outline=hx("#5A5A60"), width=0.04)
        c.ell(0, 0, 0.11, 0.11, hx("#8A8A92"))
        c.ell(-0.03, 0.03, 0.04, 0.04, hx("#C8CCD4"))
        a = np.array(c.im)                                                   # nothing outside the round rim
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        r0 = a.shape[1] / 2
        a[..., 3][(xx - r0 + 0.5) ** 2 + (yy - r0 + 0.5) ** 2 > (0.49 * a.shape[1]) ** 2] = 0
        c.im = Image.fromarray(a)
        c.save(f"{P}shield{k}.png")


def bubble():
    """Thought bubble (2 x 1.6 m): a white cloud with a soft grey outline, transparent around it."""
    c = Canvas(2.0, 1.6, 768)
    pts = [(-0.55, 0.15), (-0.25, 0.42), (0.2, 0.45), (0.58, 0.2), (0.6, -0.2), (0.25, -0.45), (-0.2, -0.45),
           (-0.6, -0.22)]
    for x, z in pts:
        c.ell(x, z, 0.4, 0.33, hx("#7A8090"))
    c.ell(0, 0, 0.7, 0.55, hx("#7A8090"))
    for x, z in pts:
        c.ell(x, z, 0.37, 0.3, hx("#FFFFFF"))
    c.ell(0, 0, 0.67, 0.52, hx("#FFFFFF"))
    c.save(f"{P}bubble.png")


# =============================================================================== the sign
SIGN_W, SIGN_H = 3.4, 1.3
WORD = "GRÜNLAND"


def _sign_canvas():
    """The board: three horizontal planks, nail heads, a painted green border."""
    r = random.Random(97)
    c = BC(SIGN_W, SIGN_H, 1400, hx("#A8743E"))
    for k in range(3):
        z = 0.65 - k * SIGN_H / 3
        c.rect(-1.7, z, 1.7, z - SIGN_H / 3 + 0.02, hx(r.choice(["#A8743E", "#B07C44", "#9C6A38"])))
        c.line([(-1.7, z - SIGN_H / 3 + 0.01), (1.7, z - SIGN_H / 3 + 0.01)], hx("#5A3818"), 0.02)
        for _ in range(10):                                                  # grain
            zz = z - r.uniform(0.04, SIGN_H / 3 - 0.04)
            c.line([(-1.7, zz), (r.uniform(-1, 0), zz + r.uniform(-0.02, 0.02)), (1.7, zz)], hx("#8A5A2C", 120),
                   0.008)
        for sx in (-1, 1):
            c.ell(sx * 1.55, z - SIGN_H / 6, 0.025, 0.025, hx("#4A4A50"))
    return c


def _sign_paint(c):
    """The painted face of the finished sign: GRÜNLAND in green letters with a light outline, little flowers and
    a sun in the corners (the promise of a green land)."""
    c.rect(-1.62, 0.58, 1.62, -0.58, None, r=0.06, outline=hx("#3E9A34"), width=0.05)
    text(c, 0, 0.02, WORD, 0.62, hx("#2E9A2E"), maxw=2.9, stroke=0.025, stroke_col=hx("#F2F6D8"))
    for x in (-1.38, 1.38):
        for j in range(5):
            a = math.radians(j * 72 + 18)
            c.ell(x + 0.07 * math.cos(a), -0.42 + 0.07 * math.sin(a), 0.05, 0.05, hx("#F2F0E6"))
        c.ell(x, -0.42, 0.04, 0.04, hx("#F6C83A"))
        c.line([(x, -0.47), (x, -0.56)], hx("#3E9A34"), 0.02)
    c.ell(-1.38, 0.38, 0.09, 0.09, hx("#F6C83A"))
    for j in range(8):
        a = math.radians(j * 45)
        c.line([(-1.38 + 0.12 * math.cos(a), 0.38 + 0.12 * math.sin(a)),
                (-1.38 + 0.17 * math.cos(a), 0.38 + 0.17 * math.sin(a))], hx("#F6C83A"), 0.02)


def signs():
    """gr_sign_blank / p1 / p2 / p3 / full: the same board while Erik paints it (GR, GRÜN, GRÜNLA, GRÜNLAND).
    The partial stages are the finished sign with the unpainted part covered by the bare board, so the letters
    never move between stages."""
    blank = _sign_canvas()
    blank.save(f"{P}sign_blank.png")
    full = _sign_canvas()
    _sign_paint(full)
    full.save(f"{P}sign_full.png")
    a_full = np.array(full.im.convert("RGBA"))
    a_blank = np.array(blank.im.convert("RGBA"))
    w = a_full.shape[1]
    # where the painted letters end at each stage (fraction of the width, measured on the word at 2.9 m)
    for nm, frac in (("p1", 0.34), ("p2", 0.55), ("p3", 0.72)):
        a = a_blank.copy()
        cut = int(w * frac)
        a[:, :cut] = a_full[:, :cut]
        stage = BC(SIGN_W, SIGN_H, 1400, hx("#A8743E"))
        stage.im = Image.fromarray(a)
        stage.d = ImageDraw.Draw(stage.im, "RGBA")
        stage.save(f"{P}sign_{nm}.png")


GROUPS = {"outfits": [erik, men, women, kids, lawspeaker], "faces": [faces], "world": [world], "signs": [signs]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
