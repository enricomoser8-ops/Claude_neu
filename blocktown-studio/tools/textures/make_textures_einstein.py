"""Textures of the EINSTEIN 1920 world (prefix ae_): Albert Einstein in his rumpled grey suit (chalk dust, a pencil
in the breast pocket), Mileva in a cream blouse and a long dark skirt, their sons Hans Albert (15, tweed Norfolk
jacket, knickerbockers) and Eduard (9, sailor suit), students of the 1920s, the postman, the telegram boy of the
liner, the bank messenger, ship passengers and crew, Zurich people; every face (Einstein's own set with the wild
grey eyebrows and the bushy moustache: neutral smile happy laugh thinking sly surprised wink talk closed curious
proud sad worried excited), the chalkboard drawings (E = mc2, light rays on a metal plate, the clock with the curved
grid, the gentle chalk cross-out), the props with text (NOBELPREIS plaque and medal, the promise note, the divorce
paper, the letters, the telegram, the PREISGELD tag, the BANK / CAFE / BÄCKEREI signs) and the world surfaces
(cobbles, slabs, Zurich facades, lake and sea waves, ship deck and hull, wallpaper, the window views of Berlin
and Zurich).
Used by tools/blender/lib/einstein1920.py and einstein_people.py (video videos/05-einstein).

    python3 tools/textures/make_textures_einstein.py                # everything
    python3 tools/textures/make_textures_einstein.py faces          # only some groups: outfits faces world props

No flags of any country, no brand or shipping-line logos, no real medal design (the medal shows a generic profile).
"""
import math
import random
import sys
import time

import faces as F
from toolkit import (BC, Canvas, hx, mul, mula, finish, folds, shine, buttons, text, body_parts, stitch, ribbing,
                     stripes_h, check_big, soft, gradient, leg, FACE_W, FACE_H, OUT)
from faces import draw, eye_open, brows, closed_eyes, blush, open_mouth, BLK, WHT, MOUTH, TEETH, TONGUE, E

P = "ae_"
# expressions per character (einstein_people.py uses the same lists: keep them identical)
EIN_EXPRS = ["neutral", "smile", "happy", "laugh", "thinking", "sly", "surprised", "wink", "talk", "closed",
             "curious", "proud", "sad", "worried", "excited"]
MIL_EXPRS = ["neutral", "smile", "laugh", "sad", "worried", "suspicious", "shock", "curious", "talk", "closed",
             "excited", "proud"]
KID_EXPRS = ["neutral", "smile", "excited", "laugh", "shock", "curious", "closed", "sad", "worried", "suspicious"]
GEN_EXPRS = ["neutral", "smile", "excited", "laugh", "shock", "curious", "talk", "closed", "worried", "suspicious"]

GREY = "#8C8E96"                     # Einstein's suit
GREY_D = "#6C6E76"
SHIRT = "#F2EEE4"
TIE = "#3A3F4E"
CHALK = "#F4F4EC"


# =============================================================================== shared clothes pieces
def suit_front(c, col, shirt=SHIRT, tie=TIE, vest=None, bow=False, chalk=0, pencil=False, rumple=1.0,
               lapel_k=0.82, pocket_sq=None, seed=1):
    """Jacket front (0.74 x 0.74): open lapels over a shirt V with collar points and a tie (or bow tie), an
    optional waistcoat with buttons, flap pockets, a breast pocket (a pencil / a pocket square), the jacket edges
    with two buttons, wrinkles (rumple) and chalk smudges (chalk = how many)."""
    r = random.Random(seed)
    c.poly([(-0.16, 0.37), (0.16, 0.37), (0.0, 0.02)], hx(shirt))                           # shirt V
    if vest:
        c.poly([(-0.16, 0.2), (0.16, 0.2), (0.12, -0.3), (-0.12, -0.3)], hx(vest))
        c.poly([(-0.1, 0.2), (0.1, 0.2), (0.0, 0.06)], hx(shirt))
        buttons(c, 0.0, [0.02, -0.08, -0.18], col="#3A3A40", r=0.012, hole=False)
        c.line([(-0.12, -0.3), (0.0, -0.25), (0.12, -0.3)], mul(vest, 0.7), 0.006)
    for sx in (-1, 1):                                                                       # shirt collar
        c.poly([(sx * 0.015, 0.37), (sx * 0.1, 0.37), (sx * 0.06, 0.29)], mul(shirt, 0.94))
        c.line([(sx * 0.015, 0.37), (sx * 0.06, 0.29), (sx * 0.1, 0.37)], mul(shirt, 0.72), 0.004)
    if bow:
        c.poly([(0, 0.33), (-0.06, 0.36), (-0.06, 0.3)], hx(tie))
        c.poly([(0, 0.33), (0.06, 0.36), (0.06, 0.3)], hx(tie))
        c.ell(0, 0.33, 0.014, 0.016, mul(tie, 0.8))
    elif tie:
        c.poly([(-0.022, 0.35), (0.022, 0.35), (0.03, 0.06 if vest else -0.02), (0.0, 0.02 if vest else -0.06),
                (-0.03, 0.06 if vest else -0.02)], hx(tie))
        c.poly([(-0.026, 0.37), (0.026, 0.37), (0.018, 0.335), (-0.018, 0.335)], mul(tie, 0.8))
    lap = mul(col, lapel_k)
    for sx in (-1, 1):                                                                       # lapels
        c.poly([(sx * 0.16, 0.37), (sx * 0.24, 0.37), (sx * 0.26, 0.3), (sx * 0.2, 0.22), (sx * 0.24, 0.17),
                (sx * 0.02, -0.06), (sx * 0.0, 0.0), (sx * 0.12, 0.2)], lap)
        c.line([(sx * 0.2, 0.22), (sx * 0.24, 0.17)], mul(col, 0.6), 0.005)
        c.line([(sx * 0.24, 0.17), (sx * 0.02, -0.06)], mul(col, 0.62), 0.006)
    c.line([(0.0, -0.02), (-0.04, -0.37)], mul(col, 0.6), 0.008)                             # jacket front edge
    buttons(c, -0.03, [-0.12, -0.24], col="#2E2E34", r=0.014, hole=True)
    for sx in (-1, 1):                                                                       # flap pockets
        c.rect(sx * 0.13, -0.17, sx * 0.3, -0.21, mul(col, 0.86), r=0.006)
        c.line([(sx * 0.13, -0.21), (sx * 0.3, -0.21)], mul(col, 0.62), 0.005)
    c.line([(0.15, 0.13), (0.28, 0.13)], mul(col, 0.62), 0.006)                              # breast pocket
    if pencil:
        c.rect(0.19, 0.2, 0.205, 0.13, hx("#E8B830"))
        c.poly([(0.19, 0.2), (0.205, 0.2), (0.1975, 0.22)], hx("#F0D8B0"))
        c.rect(0.22, 0.17, 0.26, 0.13, hx("#F6F2E8"))                                       # a folded note
    if pocket_sq:
        c.poly([(0.17, 0.13), (0.2, 0.17), (0.23, 0.14), (0.26, 0.17), (0.27, 0.13)], hx(pocket_sq))
    rl = [[(-0.3, 0.1), (-0.22, -0.05)], [(0.3, 0.05), (0.23, -0.1)], [(-0.25, -0.26), (-0.12, -0.3)],
          [(0.2, -0.27), (0.32, -0.32)], [(-0.34, -0.1), (-0.3, -0.2)], [(0.08, -0.28), (0.14, -0.35)]]
    folds(c, rl[: int(3 + 3 * rumple)], col=(0, 0, 0, int(55 * rumple)), w=0.02, blur=0.016)
    shine(c, [[(-0.28, 0.0), (-0.2, -0.12)], [(0.26, -0.02), (0.2, -0.15)]], col=(255, 255, 255, int(28 * rumple)))
    for _ in range(chalk):
        x, z = r.uniform(-0.32, 0.32), r.uniform(-0.3, 0.1)
        soft(c, lambda L, x=x, z=z: L.ell(x, z, r.uniform(0.02, 0.045), r.uniform(0.012, 0.03),
                                          hx(CHALK, 120)), 0.01)


def suit_back(c, col, rumple=1.0, vent=True):
    c.line([(0.0, 0.37), (0.0, -0.37 if not vent else -0.2)], mul(col, 0.8), 0.006)
    if vent:
        c.line([(0.0, -0.2), (0.02, -0.37)], mul(col, 0.66), 0.006)
    c.ell(0, 0.37, 0.12, 0.03, mul(col, 0.85))
    folds(c, [[(-0.25, 0.2), (-0.1, 0.05)], [(0.24, 0.18), (0.12, 0.04)], [(-0.2, -0.15), (-0.05, -0.25)],
              [(0.15, -0.1), (0.28, -0.25)]][: int(2 + 2 * rumple)], col=(0, 0, 0, int(50 * rumple)), w=0.02)


def suit_side(c, col, w):
    c.line([(0.0, 0.37), (0.0, -0.37)], mul(col, 0.8), 0.006)
    c.rect(-w / 2, -0.17, w / 2, -0.21, mul(col, 0.88))
    folds(c, [[(-0.1, 0.1), (0.08, -0.05)]], col=(0, 0, 0, 40))


def suit_sleeve(c, w, col, shirt=SHIRT, chalk=False, rumple=1.0):
    c.rect(-w / 2, -0.33, w / 2, -0.37, hx(shirt))                                          # shirt cuff
    c.line([(-w / 2, -0.33), (w / 2, -0.33)], mul(col, 0.6), 0.006)
    buttons(c, 0.1, [-0.29, -0.31], col="#2E2E34", r=0.008, hole=False)
    folds(c, [[(-0.14, 0.02), (0.12, -0.03)], [(-0.12, -0.06), (0.1, -0.12)], [(-0.1, 0.2), (0.12, 0.16)]][
        : int(1 + 2 * rumple)], col=(0, 0, 0, int(55 * rumple)), w=0.018)
    if chalk:
        soft(c, lambda L: [L.ell(0.02, -0.26, 0.09, 0.04, hx(CHALK, 110)), L.ell(-0.06, -0.18, 0.04, 0.03,
                                                                                  hx(CHALK, 80))], 0.012)


def trousers(name, col, cuff=True, crease=True, rumple=1.0, stripe=None, seed=1, socks=None, knicker=None,
             shoe="#1E1C20"):
    """Leg image: trousers with a crease, knee wrinkles, turn-ups; knicker = height of the knee band (socks
    below); socks = sock colour (patterned argyle-ish diamonds); shoe = a dark band at the bottom (the 3D shoe
    covers most of it)."""
    c = BC(0.36, 0.62, 420, hx(col))
    if knicker is not None:
        c.rect(-0.18, knicker, 0.18, -0.31, hx(socks or "#5A5A62"))
        for k in range(4):                                                                  # diamonds
            z = knicker - 0.05 - k * 0.06
            c.poly([(0, z + 0.03), (0.04, z), (0, z - 0.03), (-0.04, z)], mul(socks or "#5A5A62", 0.75))
        c.rect(-0.18, knicker + 0.04, 0.18, knicker, mul(col, 0.8))                         # knee band
        folds(c, [[(-0.14, knicker + 0.12), (0.12, knicker + 0.08)], [(-0.12, knicker + 0.2), (0.1, knicker + 0.24)]],
              col=(0, 0, 0, 60))
    else:
        if crease:
            c.line([(0.0, 0.31), (0.0, -0.31)], mul(col, 0.82), 0.006)
        if stripe:
            c.rect(-0.18, 0.31, -0.155, -0.31, hx(stripe))
        folds(c, [[(-0.13, 0.02), (0.11, -0.03)], [(-0.12, -0.08), (0.1, -0.12)], [(-0.14, 0.16), (0.1, 0.12)]][
            : int(1 + 2 * rumple)], col=(0, 0, 0, int(55 * rumple)))
        if cuff:
            c.rect(-0.18, -0.23, 0.18, -0.27, mul(col, 0.9))
            c.line([(-0.18, -0.23), (0.18, -0.23)], mul(col, 0.7), 0.005)
    c.rect(-0.18, -0.27, 0.18, -0.31, hx(shoe))
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


def skirt_leg(name, col, hem=None, seed=1, pleats=True, shoe="#1E1C20"):
    """Leg image of a long skirt (the 3D skirt covers the hips; the legs show the fabric down to the shoes)."""
    c = BC(0.36, 0.62, 420, hx(col))
    if pleats:
        for k in range(5):
            x = -0.15 + k * 0.075
            c.line([(x, 0.31), (x + 0.01, -0.25)], mul(col, 0.78), 0.008)
    if hem:
        c.rect(-0.18, -0.2, 0.18, -0.24, hx(hem))
    folds(c, [[(-0.12, 0.1), (-0.06, -0.2)], [(0.1, 0.12), (0.12, -0.2)]], col=(0, 0, 0, 50))
    c.rect(-0.18, -0.26, 0.18, -0.31, hx(shoe))
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


# =============================================================================== Einstein
def einstein():
    """The rumpled grey suit of 1919-1922: open jacket, waistcoat, white shirt, dark loose tie, a pencil and a
    folded note in the breast pocket, chalk dust on the front and on the right cuff, wrinkles everywhere."""
    body_parts(f"{P}ein", GREY,
               lambda c, w: suit_front(c, GREY, vest="#7A7C84", chalk=5, pencil=True, rumple=1.0, seed=3),
               lambda c, w: suit_back(c, GREY, rumple=1.0),
               lambda c, w: suit_side(c, GREY, w),
               lambda c, w: suit_sleeve(c, w, GREY, chalk=True, rumple=1.0), seed=301)
    trousers(f"{P}ein", "#82848C", rumple=1.0, seed=302)


def mileva():
    """Mileva: cream high-collar blouse with pin tucks, a cameo brooch, a dark sash at the waist; the dark
    navy-charcoal skirt (long, 3D) and its fabric on the legs."""
    bl, sk = "#EDE6D8", "#2E3444"

    def front(c, w):
        c.rect(-0.08, 0.37, 0.08, 0.3, mul(bl, 0.95), r=0.01)                                 # high collar
        c.ell(0, 0.29, 0.032, 0.036, hx("#C8A050"))                                         # cameo brooch
        c.ell(0, 0.29, 0.022, 0.026, hx("#F2E2D0"))
        c.ell(0.004, 0.296, 0.01, 0.012, hx("#C89A80"))
        for k in range(6):                                                                  # pin tucks
            x = -0.15 + k * 0.06
            c.line([(x, 0.25), (x, -0.18)], mul(bl, 0.86), 0.005)
        buttons(c, 0.0, [0.2, 0.1, 0.0, -0.1], col="#F6F2EA", r=0.01, hole=False)
        c.rect(-0.37, -0.2, 0.37, -0.26, hx("#4A2E3E"))                                      # sash
        c.rect(-0.37, -0.26, 0.37, -0.37, hx(sk))
        folds(c, [[(-0.28, 0.1), (-0.2, -0.15)], [(0.28, 0.08), (0.2, -0.16)]], col=(0, 0, 0, 40))

    def back(c, w):
        c.rect(-0.08, 0.37, 0.08, 0.3, mul(bl, 0.95), r=0.01)
        c.rect(-0.37, -0.2, 0.37, -0.26, hx("#4A2E3E"))
        c.rect(-0.37, -0.26, 0.37, -0.37, hx(sk))
        folds(c, [[(-0.2, 0.15), (-0.12, -0.15)], [(0.2, 0.15), (0.12, -0.15)]], col=(0, 0, 0, 40))

    def side(c, w):
        c.rect(-w / 2, -0.2, w / 2, -0.26, hx("#4A2E3E"))
        c.rect(-w / 2, -0.26, w / 2, -0.37, hx(sk))

    def sleeve(c, w):
        c.rect(-w / 2, -0.27, w / 2, -0.35, mul(bl, 0.94))
        buttons(c, 0.0, [-0.31], col="#F6F2EA", r=0.008, hole=False)
        folds(c, [[(-0.12, 0.1), (0.1, 0.05)], [(-0.12, -0.08), (0.1, -0.14)]], col=(0, 0, 0, 40))

    body_parts(f"{P}mil", bl, front, back, side, sleeve, seed=311)
    skirt_leg(f"{P}mil", sk, seed=312)
    c = BC(1.0, 1.0, 256, hx(sk))                                                            # the 3D skirt cloth
    for k in range(12):
        x = -0.5 + k * 0.09
        c.line([(x, 0.5), (x + 0.02, -0.5)], mul(sk, 0.75), 0.012)
    finish(c, 5, 313, sides=False)
    c.save(f"{P}mil_skirt.png")


def sons():
    """Hans Albert (15): brown tweed Norfolk jacket with a belt and box pleats, white collar, tie, knickerbockers
    and long patterned socks. Eduard (9): navy sailor suit with the big striped collar, white lanyard, shorts,
    white knee socks."""
    tw = "#7A5A3E"

    def hfront(c, w):
        check_big(c, w, 0.74, tw, "#5A3E28", step=0.05)
        for sx in (-1, 1):
            c.rect(sx * 0.13, 0.3, sx * 0.19, -0.37, mul(tw, 0.85))                         # box pleats
        suit_front(c, tw, tie="#2E5A3A", rumple=0.4, lapel_k=0.86, seed=5)
        c.rect(-0.37, -0.12, 0.37, -0.17, mul(tw, 0.78))                                     # belt
        c.rect(-0.03, -0.11, 0.03, -0.18, hx("#C8A050"))
        c.rect(-0.37, -0.32, 0.37, -0.37, hx("#6A6A60"))

    def hback(c, w):
        check_big(c, w, 0.74, tw, "#5A3E28", step=0.05)
        for x in (-0.12, 0.12):
            c.rect(x - 0.03, 0.3, x + 0.03, -0.37, mul(tw, 0.85))
        c.rect(-0.37, -0.12, 0.37, -0.17, mul(tw, 0.78))

    def hside(c, w):
        check_big(c, w, 0.74, tw, "#5A3E28", step=0.05)
        c.rect(-w / 2, -0.12, w / 2, -0.17, mul(tw, 0.78))

    def hsleeve(c, w):
        check_big(c, w, 0.74, tw, "#5A3E28", step=0.05)
        suit_sleeve(c, w, tw, rumple=0.4)

    body_parts(f"{P}hans", tw, hfront, hback, hside, hsleeve, seed=321)
    trousers(f"{P}hans", "#6A6A60", knicker=-0.06, socks="#7A6A5A", seed=322, shoe="#3A2418")
    nv, wt = "#2C3E6A", "#F4F2EC"

    def efront(c, w):
        c.poly([(-0.3, 0.37), (0.3, 0.37), (0.0, -0.05)], hx(nv))
        c.poly([(-0.22, 0.37), (0.22, 0.37), (0.0, 0.05)], hx(wt))                           # vest V
        for k in range(3):                                                                  # striped V tie
            c.line([(-0.24 + k * 0.02, 0.37), (-0.01, 0.0 + k * 0.02)], hx("#E8E4D8"), 0.006)
            c.line([(0.24 - k * 0.02, 0.37), (0.01, 0.0 + k * 0.02)], hx("#E8E4D8"), 0.006)
        c.poly([(-0.04, 0.02), (0.04, 0.02), (0.06, -0.08), (0.0, -0.05), (-0.06, -0.08)], hx("#1A2440"))
        for k in range(3):
            c.line([(-0.12 + k * 0.012, 0.3), (-0.0, 0.05)], hx(wt), 0.004)
        c.line([(0.1, 0.25), (0.06, -0.1)], hx(wt), 0.006)                                  # lanyard
        c.rect(-0.37, -0.3, 0.37, -0.37, mul(nv, 0.9))
        folds(c, [[(-0.25, 0.0), (-0.2, -0.25)], [(0.25, 0.0), (0.2, -0.25)]], col=(0, 0, 0, 45))

    def eback(c, w):
        c.rect(-0.3, 0.37, 0.3, 0.1, hx(nv))                                                # square sailor collar
        for k in range(3):
            z = 0.12 + k * 0.025
            c.line([(-0.28, z), (0.28, z)], hx(wt), 0.008)
            c.line([(-0.28 + k * 0.025, 0.37), (-0.28 + k * 0.025, 0.12)], hx(wt), 0.008)
            c.line([(0.28 - k * 0.025, 0.37), (0.28 - k * 0.025, 0.12)], hx(wt), 0.008)
        c.rect(-0.37, -0.3, 0.37, -0.37, mul(nv, 0.9))

    def esleeve(c, w):
        for k in range(3):
            c.line([(-w / 2, -0.26 - k * 0.025), (w / 2, -0.26 - k * 0.025)], hx(wt), 0.008)
        folds(c, [[(-0.12, 0.05), (0.1, 0.0)]], col=(0, 0, 0, 40))

    body_parts(f"{P}edu", nv, efront, eback, lambda c, w: c.rect(-w / 2, -0.3, w / 2, -0.37, mul(nv, 0.9)),
               esleeve, seed=331)
    c = BC(0.36, 0.62, 420, hx(nv))                                                          # shorts, knees, socks
    c.rect(-0.18, 0.08, 0.18, -0.31, hx("#F2C8A4"))
    c.rect(-0.18, 0.11, 0.18, 0.08, mul(nv, 0.85))
    c.rect(-0.18, -0.08, 0.18, -0.27, hx(wt))
    c.rect(-0.18, -0.08, 0.18, -0.11, hx("#C8C4BA"))
    c.rect(-0.18, -0.27, 0.18, -0.31, hx("#1E1C20"))
    finish(c, 5, 332, top=1.05, bottom=0.9)
    c.save(f"{P}edu_leg.png")


# =============================================================================== everybody else
def students():
    """0 brown tweed three-piece with tie; 1 dark navy suit with a bow tie; 2 woman student: white blouse with
    a dark bow, dark green cardigan, long grey skirt; 3 grey suit with an argyle sweater vest."""
    c0 = "#7A5E44"
    body_parts(f"{P}stu0", c0, lambda c, w: suit_front(c, c0, vest="#6A5038", tie="#8A2A2A", rumple=0.5, seed=7),
               lambda c, w: suit_back(c, c0, 0.5), lambda c, w: suit_side(c, c0, w),
               lambda c, w: suit_sleeve(c, w, c0, rumple=0.5), seed=341)
    trousers(f"{P}stu0", "#6A5038", rumple=0.5, seed=342)
    c1 = "#2E3550"
    body_parts(f"{P}stu1", c1, lambda c, w: suit_front(c, c1, tie="#C8302A", bow=True, rumple=0.3,
                                                        pocket_sq="#F2F0E8", seed=8),
               lambda c, w: suit_back(c, c1, 0.3), lambda c, w: suit_side(c, c1, w),
               lambda c, w: suit_sleeve(c, w, c1, rumple=0.3), seed=351)
    trousers(f"{P}stu1", c1, rumple=0.3, seed=352)
    cg = "#3E6A4E"

    def s2f(c, w):
        c.rect(-0.12, 0.37, 0.12, -0.2, hx("#F4F0E6"))
        c.poly([(0, 0.31), (-0.07, 0.35), (-0.07, 0.26)], hx("#2A2A40"))
        c.poly([(0, 0.31), (0.07, 0.35), (0.07, 0.26)], hx("#2A2A40"))
        c.poly([(-0.02, 0.3), (0.02, 0.3), (0.04, 0.18), (-0.04, 0.18)], hx("#2A2A40"))
        for sx in (-1, 1):
            c.line([(sx * 0.12, 0.37), (sx * 0.12, -0.3)], mul(cg, 0.75), 0.008)
        buttons(c, -0.14, [0.1, -0.02, -0.14], col="#E8DCC0", r=0.011)
        ribbing(c, -0.37, 0.37, -0.28, -0.32, cg)
        c.rect(-0.37, -0.32, 0.37, -0.37, hx("#6E7078"))

    body_parts(f"{P}stu2", cg, s2f, lambda c, w: ribbing(c, -w / 2, w / 2, -0.28, -0.32, cg), None,
               lambda c, w: ribbing(c, -w / 2, w / 2, -0.28, -0.35, cg), seed=361)
    skirt_leg(f"{P}stu2", "#6E7078", seed=362)
    c3 = "#7C7E84"

    def s3f(c, w):
        suit_front(c, c3, vest=None, tie="#2A3A5A", rumple=0.4, seed=9)
        for k in range(3):                                                                  # argyle vest in the V
            z = 0.12 - k * 0.09
            c.poly([(0, z + 0.04), (0.05, z), (0, z - 0.04), (-0.05, z)], hx("#B8862E"))

    body_parts(f"{P}stu3", c3, s3f, lambda c, w: suit_back(c, c3, 0.4), lambda c, w: suit_side(c, c3, w),
               lambda c, w: suit_sleeve(c, w, c3, rumple=0.4), seed=371)
    trousers(f"{P}stu3", "#6C6E74", rumple=0.4, seed=372)


def uniform(name, col, trim, btn="#D8B048", rows=2, collar=None, strap=None, stripe=None, legcol=None, seed=1,
            px=900):
    """A uniform tunic (postman, telegram boy, bank messenger, steward): standing collar, rows of brass buttons,
    a belt, trim on collar and cuffs, an optional leather strap across the chest."""
    def front(c, w):
        c.rect(-0.37, 0.37, 0.37, 0.3, hx(collar or trim))
        if rows == 3:
            xs = (-0.13, 0.0, 0.13)
        elif rows == 2:
            xs = (-0.1, 0.1)
        else:
            xs = (0.0,)
        for x in xs:
            buttons(c, x, [0.2, 0.08, -0.04, -0.16], col=btn, r=0.016, hole=False)
        if rows != 3:
            c.line([(0.02, 0.3), (0.02, -0.37)], mul(col, 0.72), 0.006)
        if strap:
            c.line([(-0.3, 0.37), (0.3, -0.3)], hx(strap), 0.045)
            c.rect(0.05, 0.0, 0.11, -0.06, hx("#C8A050"), r=0.006)
        c.rect(-0.37, -0.24, 0.37, -0.29, mul(col, 0.75))
        c.rect(-0.03, -0.235, 0.03, -0.295, hx(btn))
        c.rect(-0.37, -0.29, 0.37, -0.37, hx(legcol or col))
        folds(c, [[(-0.28, 0.1), (-0.22, -0.15)], [(0.28, 0.08), (0.22, -0.16)]], col=(0, 0, 0, 40))

    def back(c, w):
        c.rect(-0.37, 0.37, 0.37, 0.3, hx(collar or trim))
        if strap:
            c.line([(0.3, 0.37), (-0.3, -0.3)], hx(strap), 0.045)
        c.rect(-0.37, -0.24, 0.37, -0.29, mul(col, 0.75))
        c.rect(-0.37, -0.29, 0.37, -0.37, hx(legcol or col))

    def side(c, w):
        c.rect(-w / 2, 0.37, w / 2, 0.3, hx(collar or trim))
        c.rect(-w / 2, -0.24, w / 2, -0.29, mul(col, 0.75))
        c.rect(-w / 2, -0.29, w / 2, -0.37, hx(legcol or col))

    def sleeve(c, w):
        c.rect(-w / 2, -0.27, w / 2, -0.34, hx(trim))
        buttons(c, 0.08, [-0.305], col=btn, r=0.01, hole=False)
        folds(c, [[(-0.12, 0.05), (0.1, 0.0)]], col=(0, 0, 0, 40))

    body_parts(name, col, front, back, side, sleeve, seed=seed, px=px)
    trousers(name, legcol or col, cuff=False, stripe=stripe, rumple=0.3, seed=seed + 1)


def others():
    uniform(f"{P}post", "#2A3E6E", "#E8822A", rows=2, strap="#6A4224", stripe="#E8822A", seed=381)
    uniform(f"{P}tele", "#A8282E", "#1E1C24", rows=3, collar="#A8282E", stripe="#D8B048", legcol="#2A2A32",
            seed=391)
    uniform(f"{P}bank", "#3E4A40", "#2A322C", rows=1, strap="#4A2E1E", legcol="#2E3430", seed=401)
    uniform(f"{P}crew", "#F2F0EA", "#F2F0EA", rows=2, legcol="#26304A", seed=411)
    # passengers: 0 pale blue drop-waist summer dress with a sash low on the hips; 1 white linen suit
    pb = "#9EC4E2"

    def p0f(c, w):
        c.poly([(-0.12, 0.37), (0.12, 0.37), (0.0, 0.22)], hx("#F2D8C0"))
        c.poly([(-0.2, 0.37), (-0.12, 0.37), (0.0, 0.2), (0.12, 0.37), (0.2, 0.37), (0.0, 0.12)], hx("#F4F2EC"))
        c.rect(-0.37, -0.22, 0.37, -0.29, hx("#2E4A7A"))
        c.poly([(-0.05, -0.22), (0.05, -0.22), (0.08, -0.37), (0.0, -0.3), (-0.08, -0.37)], hx("#2E4A7A"))
        folds(c, [[(-0.25, 0.1), (-0.2, -0.2)], [(0.25, 0.1), (0.2, -0.2)]], col=(0, 0, 0, 35))

    body_parts(f"{P}pas0", pb, p0f, lambda c, w: c.rect(-w / 2, -0.22, w / 2, -0.29, hx("#2E4A7A")),
               lambda c, w: c.rect(-w / 2, -0.22, w / 2, -0.29, hx("#2E4A7A")), None, seed=421)
    c = BC(0.36, 0.62, 420, hx(pb))                                                          # dress to mid-calf
    c.rect(-0.18, -0.12, 0.18, -0.31, hx("#E8D2BC"))
    c.rect(-0.18, -0.12, 0.18, -0.15, mul(pb, 0.85))
    c.rect(-0.18, -0.26, 0.18, -0.31, hx("#F2EEE4"))
    finish(c, 5, 422, top=1.05, bottom=0.9)
    c.save(f"{P}pas0_leg.png")
    li = "#EDE8DA"
    body_parts(f"{P}pas1", li, lambda c, w: suit_front(c, li, tie="#2E4A7A", rumple=0.3, lapel_k=0.9, seed=10),
               lambda c, w: suit_back(c, li, 0.3), lambda c, w: suit_side(c, li, w),
               lambda c, w: suit_sleeve(c, w, li, rumple=0.3), seed=431)
    trousers(f"{P}pas1", li, rumple=0.3, seed=432, shoe="#6A4224")
    # Zurich people: 0 woman in a dark green dress, apron and shawl; 1 man in a waistcoat over a striped shirt
    gd = "#3E5A44"

    def z0f(c, w):
        c.poly([(-0.37, 0.37), (0.37, 0.37), (0.37, 0.15), (0.0, -0.05), (-0.37, 0.15)], hx("#B8603A"))   # shawl
        for k in range(5):
            c.line([(-0.3 + k * 0.15, 0.2 - abs(-0.3 + k * 0.15) * 0.5), (-0.3 + k * 0.15, 0.14 -
                                                                         abs(-0.3 + k * 0.15) * 0.5)],
                   hx("#8A3A22"), 0.01)
        c.rect(-0.2, -0.05, 0.2, -0.37, hx("#E8E2D2"))                                       # apron
        c.rect(-0.37, -0.05, 0.37, -0.09, hx("#E8E2D2"))

    body_parts(f"{P}zur0", gd, z0f, lambda c, w: c.poly([(-0.37, 0.37), (0.37, 0.37), (0.0, 0.05)],
                                                         hx("#B8603A")), None, None, seed=441)
    skirt_leg(f"{P}zur0", gd, hem="#E8E2D2", seed=442)
    st = "#DCE4EC"

    def z1f(c, w):
        stripes_h(c, w, 0.74, "#9AB0C8", step=0.05, t=0.012)
        c.rect(-0.27, 0.32, 0.27, -0.3, hx("#4A3A30"))                                       # waistcoat
        c.poly([(-0.1, 0.32), (0.1, 0.32), (0.0, 0.12)], hx(st))
        buttons(c, 0.0, [0.08, -0.04, -0.16], col="#C8A050", r=0.012, hole=False)
        c.line([(0.06, 0.0), (0.22, -0.05)], hx("#C8A050"), 0.006)                          # watch chain
        c.rect(-0.37, -0.3, 0.37, -0.37, hx("#4A4A52"))

    body_parts(f"{P}zur1", st, z1f, lambda c, w: [stripes_h(c, w, 0.74, "#9AB0C8", step=0.05, t=0.012),
                                                   c.rect(-0.27, 0.32, 0.27, -0.3, hx("#3A2E26"))],
               lambda c, w: stripes_h(c, w, 0.74, "#9AB0C8", step=0.05, t=0.012),
               lambda c, w: stripes_h(c, w, 0.74, "#9AB0C8", step=0.05, t=0.012), seed=451)
    trousers(f"{P}zur1", "#4A4A52", rumple=0.6, seed=452, shoe="#3A2418")


# =============================================================================== faces
_GREYBROW = ["#8E9098", "#D8DADE", "#5E6068"]


def shaggy_brow(c, x, z, ang, w=0.12, t=0.03, seed=1):
    """Einstein's wild grey eyebrow: a mid-grey base, light hairs sticking out up and sideways, a dark edge so it
    reads on the skin."""
    r = random.Random(seed)
    dx, dz = math.cos(math.radians(ang)) * w / 2, math.sin(math.radians(ang)) * w / 2
    c.line([(x - dx, z - dz - 0.004), (x + dx, z + dz - 0.004)], hx(_GREYBROW[2]), t * 1.25)
    c.line([(x - dx, z - dz), (x + dx, z + dz)], hx(_GREYBROW[0]), t)
    for k in range(9):
        u = -0.5 + k / 8
        px, pz = x + 2 * dx * u, z + 2 * dz * u
        c.line([(px, pz), (px + r.uniform(-0.02, 0.02) + 0.012 * u, pz + r.uniform(0.012, 0.03))],
               hx(_GREYBROW[1]), 0.006)


def ebrows(c, ang, z=0.125, w=0.12, t=0.03, one=None):
    """Both shaggy brows (ang > 0 = raised in the middle, < 0 = frown); one = (side, extra_z, extra_ang)."""
    for sx in (-1, 1):
        zz, aa = z, -ang * sx
        if one and one[0] == sx:
            zz += one[1]
            aa += one[2]
        shaggy_brow(c, sx * E, zz, aa, w=w, t=t, seed=7 + sx)


def moustache(c, droop=0.0):
    """The bushy grey moustache under the nose (z -0.01 .. -0.07): overlapping clumps in three greys with a dark
    edge, a few light strands, drooping ends (the mouth is drawn under it, or peeks out below)."""
    r = random.Random(11)
    clumps = [(-0.085, -0.045 - droop * 0.6, 0.032, 0.026), (-0.05, -0.036, 0.036, 0.026),
              (-0.016, -0.033, 0.03, 0.024), (0.016, -0.033, 0.03, 0.024), (0.05, -0.036, 0.036, 0.026),
              (0.085, -0.045 - droop * 0.6, 0.032, 0.026), (-0.105, -0.06 - droop, 0.016, 0.018),
              (0.105, -0.06 - droop, 0.016, 0.018)]
    for x, z, rx, rz in clumps:
        c.ell(x, z - 0.005, rx + 0.004, rz + 0.004, hx("#5E6068"))
    for k, (x, z, rx, rz) in enumerate(clumps):
        c.ell(x, z, rx, rz, hx(("#A8AAB2", "#B8BAC2", "#9A9CA4")[k % 3]))
    for k in range(18):
        x = r.uniform(-0.1, 0.1)
        z0 = -0.02 - abs(x) * 0.15
        c.line([(x, z0), (x * 1.1 + r.uniform(-0.01, 0.01), z0 - r.uniform(0.015, 0.03) - abs(x) * 0.12)],
               hx(r.choice(["#E2E4E8", "#D0D2D8", "#888A92"])), 0.0045)
    for x, z, rx, rz in clumps[:6]:
        c.ell(x - rx * 0.3, z + rz * 0.35, rx * 0.45, rz * 0.3, hx("#E8EAEE", 120))


def nose_and_lines(c):
    """A soft nose shadow, warm cheeks, two light forehead lines and little bags under the eyes."""
    soft(c, lambda L: L.ell(0.0, 0.0, 0.032, 0.024, hx("#C8906A", 110)), 0.012)
    for sx in (-1, 1):
        c.ell(sx * 0.16, -0.035, 0.045, 0.026, hx("#F09A80", 90))
        c.line(c.arc_pts(sx * E, -0.018, 0.03, 0.01, 200, 340), hx("#C89474", 160), 0.004)
    for z, w in ((0.168, 0.11), (0.155, 0.08)):
        c.line(c.arc_pts(0, z - 0.02, w, 0.02, 30, 150), hx("#D8A888", 150), 0.004)


def ein_face(expr):
    """One Einstein face (0.44 x 0.36 m): the eyes, the shaggy grey brows, the mouth, then the moustache on top."""
    c = Canvas(FACE_W, FACE_H, 1024)
    nose_and_lines(c)
    if expr == "neutral":
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.035)
        ebrows(c, 8)
        c.line(c.arc_pts(0, -0.06, 0.04, 0.012, 200, 340), BLK, 0.012)
    elif expr == "smile":
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.038)
        ebrows(c, 10, z=0.13)
        open_mouth(c, -0.062, 0.13, 0.06, tongue=False)
    elif expr in ("happy", "laugh"):
        for sx in (-1, 1):
            c.line(c.arc_pts(sx * E, 0.025, 0.045, 0.04, 20, 160), BLK, 0.016)
        ebrows(c, 12, z=0.135)
        open_mouth(c, -0.058, 0.17 if expr == "happy" else 0.2, 0.09 if expr == "happy" else 0.11)
        blush(c, 80)
    elif expr == "thinking":                     # eyes up to one side, one brow up, mouth pushed to the side
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.04, look=(0.012, 0.012))
        ebrows(c, 4, z=0.125, one=(1, 0.025, 10))
        c.ell(0.045, -0.078, 0.02, 0.016, MOUTH, outline=BLK, width=0.006)
    elif expr == "sly":                          # narrowed eyes, one brow up, half smile
        for sx in (-1, 1):
            c.ell(sx * E, 0.03, 0.04, 0.045, BLK)
            c.ell(sx * E + 0.014, 0.04, 0.012, 0.013, WHT)
        F.lids(c, z=0.048)
        ebrows(c, -6, z=0.105, one=(1, 0.035, 14))
        c.line([(-0.05, -0.072)] + c.arc_pts(0.035, -0.045, 0.055, 0.035, 200, 330)[2:], BLK, 0.014)
    elif expr == "surprised":                    # white round eyes, brows high, round O mouth
        for sx in (-1, 1):
            c.ell(sx * E, 0.04, 0.056, 0.072, WHT, outline=BLK, width=0.01)
            c.ell(sx * E, 0.04, 0.018, 0.021, BLK)
        ebrows(c, 4, z=0.155)
        c.ell(0, -0.088, 0.034, 0.042, MOUTH, outline=BLK, width=0.008)
    elif expr == "wink":
        eye_open(c, -E, 0.035)
        c.line(c.arc_pts(E, 0.03, 0.045, 0.03, 20, 160), BLK, 0.016)
        shaggy_brow(c, -E, 0.135, -8, seed=3)
        shaggy_brow(c, E, 0.1, 6, seed=4)
        c.line([(-0.05, -0.075)] + c.arc_pts(0.03, -0.045, 0.055, 0.04, 200, 330)[2:], BLK, 0.016)
        blush(c, 70)
    elif expr == "talk":
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.035)
        ebrows(c, 10)
        open_mouth(c, -0.05, 0.1, 0.07, teeth=True, tongue=False)
    elif expr == "closed":
        closed_eyes(c, 0.045, up=True, t=0.014)
        ebrows(c, 4, z=0.115)
    elif expr == "curious":
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.04, k=1.12, look=(0.004, 0.004))
        ebrows(c, 6, z=0.145)
        c.ell(0, -0.08, 0.02, 0.024, MOUTH, outline=BLK, width=0.006)
    elif expr == "proud":
        for sx in (-1, 1):
            c.line(c.arc_pts(sx * E, 0.03, 0.045, 0.035, 20, 160), BLK, 0.016)
        ebrows(c, 10, z=0.125)
        c.line(c.arc_pts(0, -0.05, 0.08, 0.035, 200, 340), BLK, 0.014)
        blush(c, 80)
    elif expr == "sad":
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.03, k=0.9, look=(0, -0.01))
        ebrows(c, 20, z=0.115)
        c.line(c.arc_pts(0, -0.11, 0.045, 0.022, 20, 160), BLK, 0.012)
    elif expr == "worried":
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.03)
        ebrows(c, 22, z=0.12)
        c.line([(-0.045, -0.085), (-0.015, -0.078), (0.015, -0.09), (0.045, -0.08)], BLK, 0.011)
    elif expr == "excited":
        for sx in (-1, 1):
            c.ell(sx * E, 0.04, 0.05, 0.072, BLK)
            c.ell(sx * E + 0.018, 0.07, 0.018, 0.021, WHT)
            c.ell(sx * E - 0.016, 0.012, 0.009, 0.01, WHT)
        ebrows(c, 14, z=0.145)
        open_mouth(c, -0.056, 0.17, 0.1)
        blush(c, 85)
    else:
        raise ValueError(expr)
    moustache(c, droop=0.01 if expr in ("sad", "worried") else 0.0)
    c.save(f"face_{P}ein_{expr}.png")


def faces():
    for e in EIN_EXPRS:
        ein_face(e)
    F.faceset(f"{P}mil", MIL_EXPRS, lashes=True, lips="#B8506A", cheeks="#F2A0A0")
    F.faceset(f"{P}hans", KID_EXPRS, cheeks="#F0A090")
    F.faceset(f"{P}edu", KID_EXPRS, frk=True)
    F.faceset(f"{P}mana", GEN_EXPRS, stache="#4A3A2A", cheeks="#F0A090")
    F.faceset(f"{P}manb", GEN_EXPRS, cheeks="#F0A090")
    F.faceset(f"{P}manc", GEN_EXPRS, stache="#D8D4CC")
    F.faceset(f"{P}wom", GEN_EXPRS, lashes=True, lips="#C8506A", cheeks="#FF9AB0")


# =============================================================================== world surfaces
def world():
    r = random.Random(501)
    c = BC(4.0, 4.0, 768, hx("#8A8478"))                                                     # cobbles (4 x 4 m)
    for j in range(20):
        z = 2.0 - j * 0.2 - 0.1
        off = 0.1 if j % 2 else 0.0
        for i in range(21):
            x = -2.0 + i * 0.2 + off
            col = r.choice(["#9A948A", "#8C867C", "#A8A296", "#7E786E", "#B0A898"])
            c.rect(x - 0.088, z + 0.088, x + 0.088, z - 0.088, hx(col), r=0.03)
            c.ell(x - 0.03, z + 0.03, 0.03, 0.02, hx("#FFFFFF", 30))
    finish(c, 5, 502, sides=False)
    c.save(f"{P}cobble.png")
    c = BC(4.0, 4.0, 512, hx("#C8C2B6"))                                                     # sidewalk slabs
    for i in range(5):
        for j in range(5):
            x0, z0 = -2.0 + i * 0.8, 2.0 - j * 0.8
            c.rect(x0 + 0.01, z0 - 0.01, x0 + 0.79, z0 - 0.79, hx(r.choice(["#CCC6BA", "#C2BCB0", "#D2CCC0"])))
    finish(c, 5, 503, sides=False)
    c.save(f"{P}slabs.png")
    for k, (wall, shut) in enumerate((("#E8C890", "#3E6A44"), ("#E8A88A", "#2E4A6A"), ("#C8D8B8", "#6A4A2A"),
                                      ("#F0E2C4", "#8A3A2A"), ("#B8CCE0", "#3E5A3A"))):
        facade(k, wall, shut)
    c = BC(30.0, 30.0, 512, hx("#3E7AA8"))                                                   # lake water
    for _ in range(140):
        x, z = r.uniform(-15, 15), r.uniform(-15, 15)
        c.line([(x, z), (x + r.uniform(0.6, 1.6), z + r.uniform(-0.05, 0.05))], hx("#8AC0E0", 150), 0.1)
    for _ in range(80):
        c.ell(r.uniform(-15, 15), r.uniform(-15, 15), r.uniform(0.6, 1.6), 0.2, hx("#2E6890", 120))
    c.save(f"{P}lake.png")
    c = BC(30.0, 30.0, 512, hx("#1E6496"))                                                   # open sea
    for _ in range(200):
        x, z = r.uniform(-15, 15), r.uniform(-15, 15)
        c.line([(x, z), (x + r.uniform(0.8, 2.2), z + r.uniform(-0.1, 0.1))], hx("#9ACCEA", 160), 0.12)
    for _ in range(90):
        c.ell(r.uniform(-15, 15), r.uniform(-15, 15), r.uniform(0.8, 2.0), 0.25, hx("#164E7A", 130))
    c.save(f"{P}sea.png")
    c = BC(6.0, 6.0, 512, hx("#C89A62"))                                                     # teak deck planks
    for k in range(40):
        x = -3.0 + k * 0.15
        c.line([(x, 3.0), (x, -3.0)], hx("#3A2A1E"), 0.012)
        for j in range(3):
            z = r.uniform(-3, 3)
            c.line([(x, z), (x + 0.15, z)], hx("#4A3624"), 0.008)
        c.rect(x + 0.01, 3.0, x + 0.14, -3.0, hx(r.choice(["#C89A62", "#BC8E58", "#D2A46C"]), 120))
    finish(c, 5, 504, sides=False)
    c.save(f"{P}deck.png")
    hull()
    deckhouse()
    wallpaper()
    views()


def facade(k, wall, shut):
    """Zurich house front, upper floors (8 x 9.6 m, three floors of four windows): plaster with a little grain,
    tall windows in white frames with blue panes and a cross bar, wooden shutters, window boxes of red flowers on
    one floor, a cornice line between floors."""
    r = random.Random(510 + k)
    c = BC(8.0, 9.6, 640, hx(wall))
    for _ in range(60):
        c.ell(r.uniform(-4, 4), r.uniform(-4.8, 4.8), r.uniform(0.2, 0.6), r.uniform(0.1, 0.3),
              mula(wall, r.uniform(0.94, 1.04), 120))
    for f in range(3):
        zc = -3.2 + f * 3.2 + 0.2
        c.rect(-4.0, zc - 1.62, 4.0, zc - 1.7, mul(wall, 0.85))                               # floor band
        for i in range(4):
            x = -3.0 + i * 2.0
            c.rect(x - 0.62, zc + 0.95, x + 0.62, zc - 0.95, hx("#F4F2EC"))                    # frame
            c.rect(x - 0.5, zc + 0.83, x + 0.5, zc - 0.83, hx("#3C78C8"))
            c.rect(x - 0.5, zc + 0.83, x + 0.5, zc + 0.2, hx("#5C98DC"))
            c.line([(x, zc + 0.83), (x, zc - 0.83)], hx("#F4F2EC"), 0.07)
            c.line([(x - 0.5, zc + 0.15), (x + 0.5, zc + 0.15)], hx("#F4F2EC"), 0.07)
            shine(c, [[(x - 0.35, zc + 0.7), (x - 0.1, zc + 0.3)]], col=(255, 255, 255, 70), w=0.08)
            for sx in (-1, 1):                                                                # shutters
                c.rect(x + sx * 0.64, zc + 0.95, x + sx * 1.0, zc - 0.95, hx(shut))
                for j in range(7):
                    zz = zc + 0.8 - j * 0.25
                    c.line([(x + sx * 0.66, zz), (x + sx * 0.98, zz)], mul(shut, 0.7), 0.03)
            c.rect(x - 0.7, zc - 0.95, x + 0.7, zc - 1.05, hx("#E8E2D4"))                     # sill
            if (f == 0 and k % 2 == 0) or (f == 1 and k % 2 == 1):
                c.rect(x - 0.6, zc - 0.9, x + 0.6, zc - 1.15, hx("#8A5A34"))                  # flower box
                for j in range(6):
                    c.ell(x - 0.5 + j * 0.2, zc - 0.85, 0.1, 0.09, hx(r.choice(["#E8302E", "#F05A6A",
                                                                              "#FFFFFF"])))
                    c.ell(x - 0.4 + j * 0.2, zc - 0.92, 0.08, 0.06, hx("#3E8A3A"))
    finish(c, 4, 520 + k, sides=False, top=1.03, bottom=0.95)
    c.save(f"{P}fac{k}.png")


def hull():
    """Liner hull side panel (16 x 6 m): black hull, a white sheer strake at the top, two rows of portholes, rivet
    lines; and the boot-topping red band at the waterline."""
    c = BC(16.0, 6.0, 1024, hx("#22242A"))
    c.rect(-8.0, 3.0, 8.0, 2.2, hx("#F2F0EA"))
    c.rect(-8.0, -2.4, 8.0, -3.0, hx("#B8322E"))
    for row, z in enumerate((1.3, 0.2)):
        for i in range(16):
            x = -7.5 + i * 1.0 + (0.5 if row else 0.0)
            c.ell(x, z, 0.17, 0.17, hx("#C8A050"))
            c.ell(x, z, 0.12, 0.12, hx("#5A8AB8"))
            c.ell(x - 0.04, z + 0.04, 0.04, 0.04, hx("#FFFFFF", 160))
    for z in (1.8, 0.75, -0.4, -1.4):
        c.line([(-8.0, z), (8.0, z)], hx("#34363E"), 0.02)
    finish(c, 3, 531, sides=False, top=1.04, bottom=0.92)
    c.save(f"{P}hull.png")


def deckhouse():
    """Deckhouse wall panel (8 x 3 m): white steel, big rectangular windows with brass frames and rounded
    corners, a varnished door with a porthole, rivets."""
    c = BC(8.0, 3.0, 768, hx("#F2F0EA"))
    for i in range(3):
        x = -2.7 + i * 2.7
        if i == 1:
            c.rect(x - 0.5, 1.0, x + 0.5, -1.5, hx("#8A5A34"), r=0.06)
            c.ell(x, 0.4, 0.22, 0.22, hx("#C8A050"))
            c.ell(x, 0.4, 0.17, 0.17, hx("#5A8AB8"))
            c.rect(x + 0.3, -0.3, x + 0.38, -0.45, hx("#C8A050"))
        else:
            c.rect(x - 0.95, 1.0, x + 0.95, -0.4, hx("#C8A050"), r=0.15)
            c.rect(x - 0.85, 0.9, x + 0.85, -0.3, hx("#4A7AAE"), r=0.12)
            c.rect(x - 0.85, 0.9, x + 0.85, 0.35, hx("#6A9ACA"), r=0.12)
            shine(c, [[(x - 0.6, 0.8), (x - 0.2, 0.0)]], col=(255, 255, 255, 80), w=0.08)
    c.line([(-4.0, -1.45), (4.0, -1.45)], hx("#C8C4B8"), 0.05)
    finish(c, 3, 541, sides=False, top=1.03, bottom=0.94)
    c.save(f"{P}deckhouse.png")


def wallpaper():
    """Wallpapers: the Zurich parlour (12 x 3.8 m: sage green with cream lily motifs in big stripes, a dark
    dado) and the Berlin study (14 x 4.2 m: warm ochre with a faint damask grid)."""
    c = BC(12.0, 3.8, 1024, hx("#9AB09A"))
    for i in range(16):
        x = -6.0 + i * 0.75
        c.rect(x, 1.9, x + 0.36, -1.9, hx("#A8BEA6"))
        for j in range(6):
            z = 1.6 - j * 0.6
            c.ell(x + 0.18, z, 0.07, 0.1, hx("#E8E2C8", 170))
            c.ell(x + 0.18, z - 0.14, 0.03, 0.05, hx("#6E8A6A", 170))
    c.rect(-6.0, -1.0, 6.0, -1.9, hx("#5A4030"))
    c.rect(-6.0, -0.95, 6.0, -1.05, hx("#7A5A40"))
    finish(c, 3, 551, sides=False, top=1.03, bottom=0.95)
    c.save(f"{P}wall_parlour.png")
    c = BC(14.0, 4.2, 1024, hx("#D8B880"))
    for i in range(28):
        for j in range(9):
            x, z = -7.0 + i * 0.5 + (0.25 if j % 2 else 0), 2.0 - j * 0.48
            c.poly([(x, z + 0.12), (x + 0.08, z), (x, z - 0.12), (x - 0.08, z)], hx("#C8A46A", 140))
    c.rect(-7.0, -1.1, 7.0, -2.1, hx("#6A4A30"))
    c.rect(-7.0, -1.05, 7.0, -1.15, hx("#8A6A48"))
    finish(c, 3, 552, sides=False, top=1.03, bottom=0.95)
    c.save(f"{P}wall_study.png")


def skyline(c, w, base, cols, r, dome=None, towers=None):
    """A row of roofs (gables, chimneys) along the bottom of a window view."""
    x = -w / 2
    while x < w / 2:
        bw = r.uniform(0.25, 0.45)
        h = r.uniform(0.2, 0.45)
        col = r.choice(cols)
        c.rect(x, base + h, x + bw, base - 1.0, hx(col))
        c.poly([(x - 0.02, base + h), (x + bw / 2, base + h + r.uniform(0.08, 0.18)), (x + bw + 0.02, base + h)],
               hx(r.choice(["#A8503A", "#8A4A3A", "#6E5A50"])))
        for k in range(2):
            c.rect(x + 0.05 + k * bw * 0.45, base + h - 0.06, x + 0.1 + k * bw * 0.45, base + h - 0.14,
                   hx("#F2E8C8"))
        if r.random() < 0.4:
            c.rect(x + bw * 0.7, base + h + 0.16, x + bw * 0.78, base + h + 0.04, hx("#7A5A4A"))
        x += bw


def views():
    """The window views: Berlin (2.4 x 2.4 m: roofs, chimneys, a green copper dome, a blue sky with round
    clouds) and Zurich (2.0 x 2.2 m: old-town roofs, the twin towers, the lake, the white Alps)."""
    r = random.Random(561)
    c = BC(2.4, 2.4, 768, hx("#7AB4EA"))
    gradient(c, "#4A8EE0", "#CFE4F6")
    for x, z in ((-0.6, 0.8), (0.5, 0.95), (0.1, 0.6)):
        for k in range(4):
            c.ell(x + k * 0.12 - 0.18, z + (0.05 if k % 2 else 0), 0.14, 0.1, hx("#FFFFFF"))
    c.ell(0.5, -0.15, 0.32, 0.3, hx("#5AA890"))                                             # copper dome
    c.rect(0.2, -0.15, 0.8, -0.5, hx("#C8B490"))
    c.rect(0.47, 0.2, 0.53, 0.1, hx("#C8A050"))
    skyline(c, 2.4, -0.55, ["#D8C8A8", "#C8A890", "#B8B0A0", "#E0D0B0"], r)
    finish(c, 2, 562, sides=False)
    c.save(f"{P}view_berlin.png")
    c = BC(2.0, 2.2, 768, hx("#7AB4EA"))
    gradient(c, "#4A8EE0", "#D8E8F4")
    pts = [(-1.0, 0.1)]
    for i in range(11):
        pts.append((-1.0 + i * 0.2, 0.1 + r.uniform(0.1, 0.35)))
    pts.append((1.0, 0.1))
    c.poly(pts, hx("#B8C8DC"))
    for x0, z0 in pts[1:-1]:
        c.poly([(x0 - 0.07, z0 - 0.06), (x0, z0), (x0 + 0.07, z0 - 0.06)], hx("#F4F8FC"))
    c.rect(-1.0, 0.1, 1.0, -0.3, hx("#4A8AC0"))                                             # the lake
    for _ in range(14):
        x = r.uniform(-0.9, 0.8)
        c.line([(x, r.uniform(-0.25, 0.05)), (x + 0.15, r.uniform(-0.25, 0.05))], hx("#9ACCEE"), 0.01)
    for sx in (-1, 1):                                                                       # the twin towers
        x = 0.35 + sx * 0.1
        c.rect(x - 0.05, 0.5, x + 0.05, -0.4, hx("#D8CCB0"))
        c.poly([(x - 0.06, 0.5), (x, 0.62), (x + 0.06, 0.5)], hx("#6A7A70"))
        c.rect(x - 0.02, 0.36, x + 0.02, 0.28, hx("#3A3A40"))
    skyline(c, 2.0, -0.4, ["#E8C890", "#E8A88A", "#C8D8B8", "#F0E2C4"], r)
    finish(c, 2, 563, sides=False)
    c.save(f"{P}view_zurich.png")


# =============================================================================== props with text
def chalk_line(c, pts, w=0.03, a=235):
    c.line(pts, hx(CHALK, a), w)


def board(name, w, h, fn):
    c = Canvas(w, h, 1024)
    fn(c)
    c.save(name)


def props():
    def light(c):                                # the lamp, wavy rays, the metal plate, little sparks
        c.rect(-1.3, 0.25, -0.8, -0.15, None, outline=hx(CHALK, 230), width=0.03)
        c.poly([(-0.8, 0.15), (-0.6, 0.3), (-0.6, -0.2), (-0.8, -0.05)], hx(CHALK, 60))
        for k in range(3):
            z = 0.2 - k * 0.2
            pts = [(-0.55 + i * 0.05, z - 0.06 * i / 16 + 0.04 * math.sin(i * 1.4)) for i in range(17)]
            chalk_line(c, pts, 0.022)
            chalk_line(c, [(0.25, pts[-1][1] + 0.06), (0.3, pts[-1][1]), (0.25, pts[-1][1] - 0.06)], 0.022)
        c.rect(0.4, 0.45, 0.55, -0.55, None, outline=hx(CHALK, 230), width=0.03)
        for k in range(6):
            a = math.radians(-60 + k * 24)
            chalk_line(c, [(0.62 + math.cos(a) * 0.05, -0.1 + math.sin(a) * 0.3),
                           (0.62 + math.cos(a) * 0.3, -0.1 + math.sin(a) * 0.45)], 0.018)
        text(c, 0.95, 0.35, "e-", 0.18, hx(CHALK, 235))
        text(c, -1.05, -0.45, "LICHT", 0.16, hx(CHALK, 235))
    board(f"{P}board_light.png", 3.0, 1.5, light)

    def emc(c):                                  # E = mc2 big, the 2 raised by hand
        text(c, -0.15, 0.08, "E = mc", 0.62, hx(CHALK, 240))
        text(c, 0.97, 0.36, "2", 0.3, hx(CHALK, 240))
        chalk_line(c, [(-1.15, -0.42), (1.1, -0.48)], 0.03)
        chalk_line(c, [(-1.1, -0.55), (1.0, -0.58)], 0.02, a=180)
    board(f"{P}board_emc.png", 3.0, 1.5, emc)

    def rel(c):                                  # a clock and a curved grid (space bending around a ball)
        c.ell(-0.85, 0.15, 0.42, 0.42, None, outline=hx(CHALK, 235), width=0.03)
        for k in range(12):
            a = math.radians(k * 30)
            chalk_line(c, [(-0.85 + math.cos(a) * 0.36, 0.15 + math.sin(a) * 0.36),
                           (-0.85 + math.cos(a) * 0.4, 0.15 + math.sin(a) * 0.4)], 0.02)
        chalk_line(c, [(-0.85, 0.15), (-0.85, 0.45)], 0.03)
        chalk_line(c, [(-0.85, 0.15), (-0.65, 0.05)], 0.03)
        for j in range(6):                       # curved grid
            z0 = -0.45 + j * 0.16
            pts = [(0.05 + i * 0.1, z0 - 0.22 * math.exp(-((0.05 + i * 0.1 - 0.75) ** 2) / 0.08) *
                    (1 - abs(j - 2.5) / 4)) for i in range(15)]
            chalk_line(c, pts, 0.018)
        for i in range(8):
            x = 0.1 + i * 0.18
            pts = [(x, -0.45 + j * 0.16 - 0.22 * math.exp(-((x - 0.75) ** 2) / 0.08) * (1 - abs(j - 2.5) / 4))
                   for j in range(6)]
            chalk_line(c, pts, 0.018)
        c.ell(0.75, -0.12, 0.09, 0.09, hx(CHALK, 200))
        text(c, -0.85, -0.5, "ZEIT", 0.15, hx(CHALK, 235))
        text(c, 0.75, 0.45, "RAUM", 0.15, hx(CHALK, 235))
    board(f"{P}board_rel.png", 3.0, 1.5, rel)

    def cross(c):                                # a gentle, wobbly cross-out (two soft strokes)
        chalk_line(c, [(-1.3, 0.55), (-0.4, 0.15), (0.5, -0.2), (1.3, -0.55)], 0.06, a=245)
        chalk_line(c, [(-1.3, -0.55), (-0.3, -0.18), (0.6, 0.2), (1.3, 0.55)], 0.06, a=245)
    board(f"{P}board_cross.png", 3.0, 1.5, cross)

    def small(c):                                # the study's easel board
        text(c, 0, 0.25, "E = mc", 0.3, hx(CHALK, 235))
        text(c, 0.52, 0.38, "2", 0.15, hx(CHALK, 235))
        chalk_line(c, [(-0.6, -0.05), (0.6, -0.08)], 0.02)
        for k in range(3):
            chalk_line(c, [(-0.55, -0.2 - k * 0.12), (0.4 - k * 0.15, -0.2 - k * 0.12)], 0.015, a=170)
    board(f"{P}board_small.png", 1.4, 1.0, small)

    plate(f"{P}nameplate.png", 1.6, 0.34, ["PROF. A. EINSTEIN"], "#2A3A2E", "#F2E6C4", [0.17])
    plate(f"{P}plaque_nobel.png", 1.2, 0.36, ["NOBELPREIS"], "#3A2410", "#F6D35A", [0.22], border="#C8A050")
    sign_board(f"{P}sign_bank.png", 4.0, 0.9, "BANK", "#2A3A5A", "#F2E6C4")
    sign_board(f"{P}sign_cafe.png", 3.0, 0.7, "CAFÉ", "#7A2A2A", "#F6E8C8")
    sign_board(f"{P}sign_baeck.png", 3.6, 0.7, "BÄCKEREI", "#3E5A3A", "#F6E8C8")
    sign_board(f"{P}sign_hall.png", 3.2, 0.6, "HÖRSAAL 1", "#2A3A2E", "#F2E6C4")
    plate(f"{P}houseno.png", 0.4, 0.3, ["12"], "#2A4A7A", "#FFFFFF", [0.2])
    medal()
    papers()
    misc()


def plate(name, w, h, lines, bg, fg, sizes, border=None):
    c = BC(w, h, 768, hx(bg))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx(border or fg), width=min(w, h) * 0.06)
    z = (len(lines) - 1) / 2 * sizes[0] * 1.2
    for t, s in zip(lines, sizes):
        text(c, 0, z, t, s, hx(fg), maxw=w * 0.86)
        z -= s * 1.2
    shine(c, [[(-w * 0.4, h * 0.3), (-w * 0.2, -h * 0.3)]], col=(255, 255, 255, 50))
    c.save(name)


def sign_board(name, w, h, t, bg, fg):
    c = BC(w, h, 1024, hx(bg))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#C8A050"), width=0.05)
    text(c, 0, -0.01, t, h * 0.62, hx(fg), maxw=w * 0.84, stroke=0.012, stroke_col=hx("#1A1A1E"))
    finish(c, 3, sum(map(ord, name)) % 97, sides=False, top=1.04, bottom=0.94)
    c.save(name)


def medal():
    """The golden medal face (0.8 x 0.8 m, transparent corners): a raised rim, a laurel wreath and a GENERIC
    profile of a bearded man facing left (nobody in particular)."""
    c = Canvas(0.8, 0.8, 768)
    c.ell(0, 0, 0.4, 0.4, hx("#A8801E"))
    c.ell(0, 0, 0.37, 0.37, hx("#E8BC3A"))
    c.ell(0, 0, 0.3, 0.3, hx("#F2CC4A"))
    for k in range(18):                                                                     # laurel leaves
        a = math.radians(200 + k * 8.2)
        for sx in (-1, 1):
            x, z = math.cos(a) * 0.335 * sx, math.sin(a) * 0.335
            c.ell(x, z, 0.022, 0.012, hx("#C8962A"))
    head = [(-0.02, 0.2), (0.06, 0.2), (0.12, 0.15), (0.14, 0.06), (0.12, -0.02), (0.1, -0.1), (0.06, -0.16),
            (-0.02, -0.18), (-0.06, -0.14), (-0.08, -0.08), (-0.11, -0.06), (-0.09, -0.02), (-0.12, 0.02),
            (-0.1, 0.05), (-0.1, 0.12)]
    c.poly([(x + 0.012, z - 0.012) for x, z in head], hx("#B88A22"))
    c.poly(head, hx("#F8D864"))
    c.poly([(-0.08, -0.06), (-0.04, -0.2), (0.04, -0.22), (0.1, -0.12)], hx("#E8BC3A"))     # beard
    c.ell(-0.02, 0.06, 0.012, 0.012, hx("#B88A22"))
    shine(c, [[(-0.25, 0.2), (-0.1, 0.3)]], col=(255, 255, 255, 110), w=0.03)
    c.save(f"{P}medal.png")
    c = Canvas(2.0, 1.6, 768)                                                                # thought bubble
    for x, z, rx, rz in ((0, 0.1, 0.85, 0.6), (-0.6, 0.35, 0.4, 0.3), (0.6, 0.38, 0.4, 0.3),
                         (-0.55, -0.25, 0.35, 0.28), (0.55, -0.22, 0.38, 0.28)):
        c.ell(x, z, rx, rz, hx("#FFFFFF"), outline=hx("#2A2A30"), width=0.025)
    for x, z, rx, rz in ((0, 0.1, 0.83, 0.58), (-0.6, 0.35, 0.38, 0.28), (0.6, 0.38, 0.38, 0.28),
                         (-0.55, -0.25, 0.33, 0.26), (0.55, -0.22, 0.36, 0.26)):
        c.ell(x, z, rx, rz, hx("#FFFFFF"))
    for k, (x, z, r_) in enumerate(((-0.35, -0.62, 0.09), (-0.5, -0.74, 0.055))):
        c.ell(x, z, r_, r_, hx("#FFFFFF"), outline=hx("#2A2A30"), width=0.02)
    c.ell(0, 0.18, 0.38, 0.38, hx("#A8801E"))
    c.ell(0, 0.18, 0.35, 0.35, hx("#F2CC4A"))
    c.poly([(x * 0.9, z * 0.9 + 0.18) for x, z in head], hx("#F8D864"))
    c.ell(0, 0.18, 0.35, 0.35, None, outline=hx("#C8962A"), width=0.02)
    c.rect(-0.55, -0.22, 0.55, -0.42, hx("#3A2410"), r=0.03)
    text(c, 0, -0.32, "NOBELPREIS", 0.14, hx("#F6D35A"), maxw=1.0)
    c.save(f"{P}bubble_medal.png")


def papers():
    """Paper props: the divorce paper, the promise note, a letter (envelope), the nomination letter he reads,
    the telegram, the PREISGELD tag."""
    ink = hx("#22263A")
    c = BC(0.6, 0.8, 512, hx("#F4EEDC"))
    text(c, 0, 0.3, "SCHEIDUNG", 0.075, ink, maxw=0.5)
    text(c, 0, 0.21, "Zürich 1919", 0.045, ink)
    r = random.Random(571)
    for k in range(6):
        z = 0.1 - k * 0.06
        c.line([(-0.22, z), (-0.22 + r.uniform(0.3, 0.44), z)], hx("#8A8A94"), 0.008)
    for sx in (-1, 1):
        c.line([(sx * 0.15 - 0.08, -0.3), (sx * 0.15 + 0.08, -0.3)], ink, 0.004)
        pts = [(sx * 0.15 - 0.08 + i * 0.016, -0.27 + 0.02 * math.sin(i * 1.3 + sx)) for i in range(11)]
        c.line(pts, hx("#2A3A8A"), 0.006)
    finish(c, 2, 572, sides=False, top=1.02, bottom=0.96)
    c.save(f"{P}paper_div.png")
    c = BC(0.7, 0.5, 512, hx("#F8F4E8"))                                                     # the promise note
    for k in range(5):
        c.line([(-0.33, 0.18 - k * 0.09), (0.33, 0.18 - k * 0.09)], hx("#B8C8E0"), 0.004)
    text(c, 0, 0.1, "NOBELPREIS-GELD", 0.07, hx("#1E2E7A"), maxw=0.62)
    text(c, 0, -0.02, "→ MILEVA", 0.09, hx("#1E2E7A"), maxw=0.6)
    c.line([(0.0, -0.16), (0.08, -0.13), (0.16, -0.17), (0.25, -0.13)], hx("#1E2E7A"), 0.008)
    c.save(f"{P}note.png")
    c = BC(0.5, 0.32, 384, hx("#EFE4CC"))                                                    # envelope
    c.poly([(-0.25, 0.16), (0.0, -0.02), (0.25, 0.16)], hx("#E2D6BA"))
    c.line([(-0.25, 0.16), (0.0, -0.02), (0.25, 0.16)], hx("#C8B898"), 0.005)
    c.rect(0.14, 0.12, 0.21, 0.04, hx("#C8402E"))
    c.rect(0.155, 0.105, 0.195, 0.055, hx("#E8A060"))
    for k in range(3):
        c.line([(-0.12, -0.05 - k * 0.04), (0.08, -0.05 - k * 0.04)], hx("#4A4A60"), 0.006)
    c.save(f"{P}letter.png")
    c = BC(0.6, 0.8, 512, hx("#F6F0E0"))                                                     # nomination letter
    text(c, 0, 0.3, "VORSCHLAG", 0.08, ink, maxw=0.52)
    text(c, 0, 0.18, "NOBELPREIS", 0.065, hx("#8A2A2A"), maxw=0.52)
    text(c, 0, 0.06, "A. EINSTEIN", 0.06, ink, maxw=0.52)
    for k in range(6):
        z = -0.06 - k * 0.055
        c.line([(-0.22, z), (-0.22 + r.uniform(0.3, 0.44), z)], hx("#8A8A94"), 0.007)
    c.save(f"{P}nomination.png")
    c = BC(0.8, 0.6, 512, hx("#F2E8C8"))                                                     # telegram
    c.rect(-0.4, 0.3, 0.4, 0.16, hx("#C8402E"))
    text(c, 0, 0.23, "TELEGRAMM", 0.09, hx("#FFFFFF"), maxw=0.7)
    for k, t in enumerate(("NOBELPREIS PHYSIK", "AN EINSTEIN", "GEWONNEN!")):
        text(c, 0, 0.06 - k * 0.11, t, 0.075, ink, maxw=0.7)
    c.save(f"{P}telegram.png")
    c = BC(0.5, 0.26, 384, hx("#F4E6B8"))                                                    # PREISGELD tag
    c.rect(-0.25, 0.13, 0.25, -0.13, None, outline=hx("#8A6A20"), width=0.015)
    text(c, 0, 0.0, "PREISGELD", 0.09, hx("#3A2410"), maxw=0.44)
    c.save(f"{P}tag.png")


def misc():
    """The prism's rainbow fan (transparent), a wall clock face, two little landscape paintings, the lecture
    poster."""
    c = Canvas(1.0, 0.6, 512)
    cols = ["#E8302E", "#F2822A", "#F6D34A", "#4AB84A", "#3A7AE0", "#7A4AD8"]
    for k, col in enumerate(cols):
        a0, a1 = -0.28 + k * 0.1, -0.18 + k * 0.1
        c.poly([(-0.5, 0.0), (0.5, a0 * 1.8), (0.5, a1 * 1.8)], hx(col, 200))
    c.save(f"{P}rainbow.png")
    c = Canvas(0.6, 0.6, 384)
    c.ell(0, 0, 0.3, 0.3, hx("#6A4224"))
    c.ell(0, 0, 0.26, 0.26, hx("#F6F0DC"))
    for k in range(12):
        a = math.radians(k * 30)
        c.line([(math.cos(a) * 0.2, math.sin(a) * 0.2), (math.cos(a) * 0.24, math.sin(a) * 0.24)], BLK, 0.012)
    c.line([(0, 0), (0, 0.17)], BLK, 0.016)
    c.line([(0, 0), (0.12, -0.05)], BLK, 0.02)
    c.save(f"{P}clock.png")
    for k, (sky, land) in enumerate((("#8AC0EA", "#5A9A4A"), ("#F2C890", "#4A7A8A"))):
        c = BC(0.9, 0.7, 384, hx(sky))
        c.poly([(-0.45, -0.05), (-0.1, 0.18), (0.2, 0.0), (0.45, 0.12), (0.45, -0.35), (-0.45, -0.35)], hx(land))
        c.poly([(-0.2, 0.1), (-0.1, 0.18), (0.0, 0.1)], hx("#F4F8FC"))
        c.rect(-0.45, 0.35, 0.45, -0.35, None, outline=hx("#B8862E"), width=0.05)
        c.save(f"{P}paint{k}.png")
    c = BC(1.0, 1.4, 512, hx("#F2EAD2"))
    text(c, 0, 0.5, "VORLESUNG", 0.12, hx("#2A3A5A"), maxw=0.86)
    text(c, 0, 0.32, "PHYSIK", 0.16, hx("#8A2A2A"), maxw=0.86)
    c.ell(0, -0.1, 0.22, 0.22, None, outline=hx("#2A3A5A"), width=0.02)
    c.ell(0, -0.1, 0.22, 0.08, None, outline=hx("#2A3A5A"), width=0.012)
    c.ell(0, -0.1, 0.08, 0.22, None, outline=hx("#2A3A5A"), width=0.012)
    text(c, 0, -0.5, "Mo · Mi · Fr", 0.07, hx("#2A3A5A"))
    c.save(f"{P}poster.png")


GROUPS = {"outfits": [einstein, mileva, sons, students, others], "faces": [faces], "world": [world],
          "props": [props]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
