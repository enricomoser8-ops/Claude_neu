"""Textures of the EDISON 1879 world (prefix ed_): EDISON (the hero, about 31: a dark charcoal-blue suit jacket over a
grey waistcoat with a gold watch chain, a white shirt with a black bow tie, dark trousers; dark brown hair, clean-
shaven, grey-blue eyes), JOSEPH SWAN (about 50, the English chemist: a long black frock coat, a wine-red waistcoat,
a dark-green cravat, grey checked trousers; a big grey-brown beard), the lab ASSISTANTS (k = 0 leather apron over a
blue work shirt with rolled sleeves, k = 1 brown waistcoat with sleeve garters, k = 2 a long grey dust coat), the
REPORTERS (k = 0 brown checked jacket, k = 1 long grey overcoat), the TOWNSFOLK (k = 0 lamplighter in a long navy coat
with brass buttons, k = 1 newsboy with a paper bag strap and knee breeches, k = 2 woman in a long green dress with a
white collar, k = 3 man in a tan waistcoat, k = 4 factory woman in a white blouse and grey apron, k = 5 old gentleman
in a black coat, k = 6 young worker with braces, k = 7 English lady in a plum dress), the JUDGE (black robe with red
facings and the white bands), and the world images: the dusty road, cobbles, the lab's clock face, the newspaper with
the bulb, the notepad, the lecture-hall board drawing, the box label, the moon, and the short German signs (LABOR,
BAHNHOF, EDISWAN, BILLIG).
Used by tools/blender/lib/edison1879.py and edison_people.py (video videos/09-edison).

    python3 tools/textures/make_textures_edison.py               # everything
    python3 tools/textures/make_textures_edison.py faces         # only some groups: outfits faces world signs

No flags (no stars and stripes, no Union Jack), no coats of arms, no logos, no brands. Text only in German, short.
The name EDISWAN exists only on ed_sign_ediswan.png (shots 22+), the name SWAN nowhere in the world.
"""
import random
import sys
import time

import numpy as np

import faces as F
from toolkit import (BC, Canvas, hx, mul, finish, folds, buttons, stitch, text, body_parts, soft, shine,
                     FACE_W, FACE_H, OUT)
from faces import draw, BLK, WHT, E

P = "ed_"
# expressions per figure (edison_people.py uses the same lists: keep them identical)
EDI_EXPRS = ["neutral", "smile", "proud", "talk", "closed", "determined", "curious", "sad", "worried", "excited",
             "laugh", "angry", "shock"]
SWAN_EXPRS = ["neutral", "smile", "proud", "talk", "closed", "determined", "curious", "angry", "worried",
              "excited", "laugh", "shock"]
GEN_EXPRS = ["neutral", "smile", "talk", "closed", "worried", "curious", "shock", "excited", "laugh", "determined",
             "proud", "sad"]
JUDGE_EXPRS = ["neutral", "angry", "talk", "closed", "curious", "determined", "smile", "shock"]

EDI = "#2E3446"                              # Edison's charcoal-blue jacket
EDI_V = "#7A7A84"                            # his grey waistcoat
SHIRT = "#F0EDE4"
TIE = "#18181E"
GOLD = "#D8B048"
SWAN = "#1E1E24"                             # Swan's black frock coat
SWAN_V = "#6E2430"                           # his wine-red waistcoat
CRAVAT = "#2E5A42"


# =============================================================================== helpers
def mh(h, k):
    """mul() as a hex string (buttons() wants hex)."""
    r, g, b = mul(h, k)[:3]
    return f"#{r:02X}{g:02X}{b:02X}"


def suit_front(c, w, jacket, vest=None, shirt=SHIRT, tie=TIE, bow=True, chain=True, lapel=None, seed=1,
               long_coat=False):
    """A jacket front of the 1870s: a V opening with lapels, the shirt and a bow tie (or a cravat), a waistcoat with
    small buttons and a gold watch chain, flap pockets, a breast pocket, folds."""
    lap = hx(lapel) if lapel else mul(jacket, 0.82)
    c.poly([(-0.16, 0.37), (0.16, 0.37), (0.0, -0.02)], hx(vest or shirt))              # the opening
    c.poly([(-0.07, 0.37), (0.07, 0.37), (0.0, 0.22)], hx(shirt))                        # shirt
    if bow:
        c.poly([(0.0, 0.3), (-0.07, 0.33), (-0.07, 0.27)], hx(tie))
        c.poly([(0.0, 0.3), (0.07, 0.33), (0.07, 0.27)], hx(tie))
        c.ell(0.0, 0.3, 0.018, 0.02, hx(tie))
    else:                                                                                  # cravat
        c.poly([(-0.05, 0.36), (0.05, 0.36), (0.035, 0.22), (0.0, 0.18), (-0.035, 0.22)], hx(tie))
        c.ell(0.0, 0.27, 0.012, 0.012, hx(GOLD))                                          # pin
    if vest:
        buttons(c, 0.0, [0.19, 0.12, 0.05], col=mh(vest, 0.6), r=0.011, hole=False)
        if chain:
            c.line([(0.0, 0.1), (0.05, 0.05), (0.11, 0.06)], hx(GOLD), 0.007, joint=None)
    for sx in (-1, 1):                                                                     # lapels
        c.poly([(sx * 0.16, 0.37), (sx * 0.24, 0.3), (sx * 0.16, 0.24), (sx * 0.02, -0.02), (sx * 0.0, -0.02)], lap)
        c.line([(sx * 0.16, 0.37), (sx * 0.24, 0.3), (sx * 0.16, 0.24), (sx * 0.02, -0.02)], mul(jacket, 0.65),
               0.006)
    c.line([(0.0, -0.02), (0.0, -0.37)], mul(jacket, 0.6), 0.008)
    buttons(c, 0.03, [-0.08, -0.2], col=mh(jacket, 0.55), r=0.014, hole=False)
    for sx in (-1, 1):                                                                     # flap pockets
        c.rect(sx * 0.1, -0.2, sx * 0.3, -0.25, mul(jacket, 0.82), r=0.008)
    c.line([(-0.28, 0.16), (-0.18, 0.16)], mul(jacket, 0.7), 0.012)                       # breast pocket
    c.rect(-0.27, 0.19, -0.2, 0.16, hx(SHIRT))                                              # handkerchief
    if long_coat:
        c.line([(-0.37, -0.12), (0.37, -0.12)], mul(jacket, 0.7), 0.006)
    folds(c, [[(-0.3, 0.1), (-0.26, -0.2)], [(0.3, 0.1), (0.27, -0.2)], [(-0.12, -0.28), (-0.06, -0.36)]],
          col=(0, 0, 0, 55))
    shine(c, [[(-0.32, 0.3), (-0.3, 0.05)]], col=(255, 255, 255, 30))


def suit_back(c, w, jacket, tails=False):
    c.line([(0.0, 0.32), (0.0, -0.37)], mul(jacket, 0.7), 0.007)                          # centre seam
    c.rect(-0.14, 0.37, 0.14, 0.33, mul(jacket, 0.82))                                     # collar
    if tails:
        buttons(c, -0.08, [-0.14], col=mh(jacket, 0.55), r=0.012, hole=False)
        buttons(c, 0.08, [-0.14], col=mh(jacket, 0.55), r=0.012, hole=False)
    folds(c, [[(-0.2, 0.25), (-0.12, -0.1)], [(0.2, 0.25), (0.12, -0.1)]], col=(0, 0, 0, 45))


def sleeve(c, w, base, cuff=SHIRT, rolled=None):
    """A jacket sleeve with the white shirt cuff (rolled = skin colour: sleeves rolled up to the elbow)."""
    if rolled:
        c.rect(-w / 2, -0.05, w / 2, -0.37, hx(rolled))
        c.rect(-w / 2, -0.02, w / 2, -0.09, mul(base, 0.85))
        folds(c, [[(-0.1, -0.05), (0.1, -0.06)]], col=(0, 0, 0, 40))
        return
    c.rect(-w / 2, -0.28, w / 2, -0.33, hx(cuff))
    stitch(c, [(-w / 2, -0.27), (w / 2, -0.27)], mul(base, 0.7), dash=0.02, w=0.004)
    folds(c, [[(-0.05, 0.12), (0.04, -0.04)], [(0.06, 0.22), (-0.02, 0.06)]], col=(0, 0, 0, 40))


def trousers(name, col, shoe="#18161A", seed=1, check=None, short=None, sock="#E8E2D2", stripe=None):
    """Trousers of the 1870s (straight, a crease, black boots); check = a fine check pattern colour; short = knee
    breeches with long socks below (the newsboy)."""
    c = BC(0.36, 0.62, 420, hx(col))
    if check:
        for x in np.arange(-0.18, 0.19, 0.045):
            c.line([(x, 0.31), (x, -0.31)], hx(check, 110), 0.006)
        for z in np.arange(-0.31, 0.32, 0.045):
            c.line([(-0.18, z), (0.18, z)], hx(check, 110), 0.006)
    c.line([(0.0, 0.31), (0.0, -0.31)], mul(col, 0.78), 0.007)
    if stripe:
        c.rect(0.15, 0.31, 0.18, -0.31, hx(stripe))
    folds(c, [[(-0.1, 0.05), (0.08, 0.02)], [(-0.08, -0.15), (0.1, -0.17)]], col=(0, 0, 0, 45))
    if short is not None:
        c.rect(-0.18, short, 0.18, -0.31, hx(sock))
        c.rect(-0.18, short, 0.18, short - 0.03, mul(col, 0.8))
    c.rect(-0.18, -0.25, 0.18, -0.31, hx(shoe))                                             # boot tops
    finish(c, 6, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


def skirt_png(name, col, seed=1, apron=None, hem=None, flowers=None):
    """A long skirt (2.0 x 0.7 m, wrapped round the hips by edison_people.robe): folds, a hem band, an apron."""
    c = BC(2.0, 0.7, 1024, hx(col))
    for x in np.arange(-1.0, 1.0, 0.16):
        c.line([(x, 0.35), (x + 0.02, -0.35)], mul(col, 0.86), 0.02)
    if flowers:
        r = random.Random(seed)
        for _ in range(160):
            x, z = r.uniform(-1, 1), r.uniform(-0.33, 0.33)
            c.ell(x, z, 0.012, 0.012, hx(r.choice(flowers)))
    if hem:
        c.rect(-1.0, -0.28, 1.0, -0.35, hx(hem))
    if apron:
        for x0 in (-0.6, 0.4):                                                             # the apron in front
            c.rect(x0, 0.35, x0 + 0.32, -0.2, hx(apron), r=0.03)
            c.line([(x0 + 0.04, 0.2), (x0 + 0.28, 0.2)], mul(apron, 0.8), 0.008)
    finish(c, 5, seed, sides=False)
    c.save(f"{name}_skirt.png")


# =============================================================================== outfits
def edison():
    """Edison: a charcoal-blue jacket over a grey waistcoat (gold watch chain), white shirt, black bow tie; dark
    trousers, black boots."""
    body_parts(f"{P}edi", EDI, lambda c, w: suit_front(c, w, EDI, vest=EDI_V, seed=1),
               lambda c, w: suit_back(c, w, EDI),
               lambda c, w: (c.line([(0.0, 0.37), (0.0, -0.37)], mul(EDI, 0.75), 0.006),
                             c.rect(-w / 2, -0.2, w / 2, -0.25, mul(EDI, 0.82))),
               lambda c, w: sleeve(c, w, EDI), seed=901)
    trousers(f"{P}edi", "#2A2A32", seed=902)


def swan():
    """Swan: a long black frock coat (the tails painted on the legs' top), wine-red waistcoat, dark-green cravat
    with a gold pin; grey checked trousers."""
    body_parts(f"{P}swan", SWAN, lambda c, w: suit_front(c, w, SWAN, vest=SWAN_V, tie=CRAVAT, bow=False,
                                                         lapel="#2A2A32", long_coat=True, seed=2),
               lambda c, w: suit_back(c, w, SWAN, tails=True),
               lambda c, w: c.line([(0.0, 0.37), (0.0, -0.37)], mul(SWAN, 1.6), 0.006),
               lambda c, w: sleeve(c, w, SWAN), seed=911)
    c = BC(0.36, 0.62, 420, hx("#6A6A72"))                                               # coat tails over the legs
    for x in np.arange(-0.18, 0.19, 0.045):
        c.line([(x, 0.31), (x, -0.31)], hx("#4E4E56", 120), 0.006)
    for z in np.arange(-0.31, 0.32, 0.045):
        c.line([(-0.18, z), (0.18, z)], hx("#4E4E56", 120), 0.006)
    c.rect(-0.18, 0.31, 0.18, 0.08, hx(SWAN))
    c.line([(-0.18, 0.08), (0.18, 0.08)], hx("#3A3A44"), 0.01)
    c.rect(-0.18, -0.25, 0.18, -0.31, hx("#141216"))
    finish(c, 6, 912, top=1.05, bottom=0.9)
    c.save(f"{P}swan_leg.png")


def assistants():
    """Lab assistants: k = 0 leather apron over a blue work shirt, sleeves rolled; k = 1 brown waistcoat over a
    white shirt with sleeve garters; k = 2 a long grey dust coat with big pockets."""
    def a0_front(c, w):
        c.poly([(-0.1, 0.37), (0.0, 0.26), (0.1, 0.37)], hx("#E8E2D2"))
        c.rect(-0.24, 0.24, 0.24, -0.37, hx("#7A4A2A"), r=0.03)                            # leather apron
        c.line([(-0.24, 0.24), (-0.3, 0.37)], hx("#5A3420"), 0.03, joint=None)
        c.line([(0.24, 0.24), (0.3, 0.37)], hx("#5A3420"), 0.03, joint=None)
        c.rect(-0.12, 0.0, 0.12, -0.14, mul("#7A4A2A", 0.85), r=0.02)                       # apron pocket
        stitch(c, [(-0.22, 0.22), (0.22, 0.22), (0.22, -0.35), (-0.22, -0.35), (-0.22, 0.22)], hx("#C8A070"),
               dash=0.02, w=0.004)
        soft(c, lambda L: L.ell(-0.1, 0.05, 0.08, 0.12, hx("#000000", 40)), 0.03)          # a burn mark
    body_parts(f"{P}ast0", "#4A6A9A", a0_front,
               lambda c, w: c.line([(-0.24, -0.12), (0.24, -0.12)], hx("#5A3420"), 0.03, joint=None),
               None, lambda c, w: sleeve(c, w, "#4A6A9A", rolled="#E8B890"), seed=921)
    trousers(f"{P}ast0", "#3A3A40", seed=922)

    def a1_front(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx(SHIRT))
        for sx in (-1, 1):
            c.poly([(sx * 0.06, 0.3), (sx * 0.37, 0.3), (sx * 0.37, -0.37), (sx * 0.02, -0.37)], hx("#7A5232"))
        buttons(c, 0.04, [0.2, 0.1, 0.0, -0.1, -0.2], col="#3A2A1A", r=0.012, hole=False)
        c.poly([(-0.06, 0.37), (0.06, 0.37), (0.0, 0.28)], hx("#3A3A44"))                   # string tie
        for sx in (-1, 1):
            c.rect(sx * 0.12, -0.1, sx * 0.3, -0.14, mul("#7A5232", 0.8))
        folds(c, [[(-0.28, 0.2), (-0.24, -0.2)], [(0.28, 0.2), (0.24, -0.2)]], col=(0, 0, 0, 50))
    body_parts(f"{P}ast1", "#7A5232", a1_front, lambda c, w: c.rect(-0.37, 0.37, 0.37, -0.37, hx("#5A3A22")),
               None, lambda c, w: (c.rect(-w / 2, 0.37, w / 2, -0.37, hx(SHIRT)),
                                    c.rect(-w / 2, 0.1, w / 2, 0.05, hx("#8A2A2A")),           # sleeve garter
                                    folds(c, [[(-0.05, 0.0), (0.04, -0.2)]], col=(0, 0, 0, 40))), seed=931)
    trousers(f"{P}ast1", "#4A4038", seed=932)

    def a2_front(c, w):
        c.poly([(-0.1, 0.37), (0.0, 0.24), (0.1, 0.37)], hx(SHIRT))
        c.poly([(-0.04, 0.36), (0.04, 0.36), (0.0, 0.2)], hx("#5A2A2A"))
        buttons(c, 0.03, [0.18, 0.04, -0.1, -0.24], col="#3A3A3E", r=0.014, hole=True)
        for sx in (-1, 1):
            c.rect(sx * 0.1, -0.12, sx * 0.3, -0.32, mul("#9A9A94", 0.9), r=0.015)            # big pockets
            c.line([(sx * 0.1, -0.12), (sx * 0.3, -0.12)], mul("#9A9A94", 0.7), 0.008)
        c.rect(0.14, 0.22, 0.26, 0.1, mul("#9A9A94", 0.9), r=0.01)
        c.line([(0.17, 0.26), (0.17, 0.16)], hx("#C8302A"), 0.012)                          # pencils
        c.line([(0.21, 0.26), (0.21, 0.16)], hx("#2A5AA8"), 0.012)
        folds(c, [[(-0.3, 0.2), (-0.26, -0.3)], [(0.3, 0.2), (0.27, -0.3)]], col=(0, 0, 0, 50))
    body_parts(f"{P}ast2", "#9A9A94", a2_front, lambda c, w: suit_back(c, w, "#9A9A94"), None,
               lambda c, w: sleeve(c, w, "#9A9A94"), seed=941)
    c = BC(0.36, 0.62, 420, hx("#3A3A40"))
    c.rect(-0.18, 0.31, 0.18, -0.02, hx("#9A9A94"))                                       # the coat's hem
    c.line([(0.0, 0.31), (0.0, -0.02)], hx("#7A7A74"), 0.008)
    c.rect(-0.18, -0.25, 0.18, -0.31, hx("#18161A"))
    finish(c, 6, 942, top=1.05, bottom=0.9)
    c.save(f"{P}ast2_leg.png")


def reporters():
    """Reporters: k = 0 brown checked jacket with a notebook in the breast pocket; k = 1 long grey overcoat."""
    def r0(c, w):
        for x in np.arange(-0.37, 0.38, 0.06):
            c.line([(x, 0.37), (x, -0.37)], hx("#5A4028", 120), 0.008)
        for z in np.arange(-0.37, 0.38, 0.06):
            c.line([(-0.37, z), (0.37, z)], hx("#5A4028", 120), 0.008)
        suit_front(c, w, "#8A6A48", vest=None, tie="#8A2A2A", bow=False, chain=False, seed=3)
        c.rect(0.18, 0.24, 0.26, 0.14, hx("#F2ECDC"))                                       # notebook
    body_parts(f"{P}rep0", "#8A6A48", r0, lambda c, w: suit_back(c, w, "#8A6A48"), None,
               lambda c, w: sleeve(c, w, "#8A6A48"), seed=951)
    trousers(f"{P}rep0", "#4A4440", check="#2A2420", seed=952)
    body_parts(f"{P}rep1", "#6A6E74", lambda c, w: suit_front(c, w, "#6A6E74", vest="#3A3A40", tie="#1A1A1E",
                                                              seed=4, long_coat=True),
               lambda c, w: suit_back(c, w, "#6A6E74"), None, lambda c, w: sleeve(c, w, "#6A6E74"), seed=961)
    c = BC(0.36, 0.62, 420, hx("#2E2E34"))
    c.rect(-0.18, 0.31, 0.18, 0.0, hx("#6A6E74"))
    c.rect(-0.18, -0.25, 0.18, -0.31, hx("#18161A"))
    finish(c, 6, 962, top=1.05, bottom=0.9)
    c.save(f"{P}rep1_leg.png")


def townsfolk():
    """k = 0 lamplighter, 1 newsboy, 2 woman (green dress), 3 man (tan waistcoat), 4 factory woman (blouse, apron),
    5 old gentleman (black coat), 6 young worker (braces), 7 English lady (plum dress)."""
    def l0(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx("#2A3A5A"))
        c.rect(-0.12, 0.37, 0.12, 0.3, hx("#1E2A44"))                                       # high collar
        for sx in (-1, 1):
            buttons(c, sx * 0.1, [0.2, 0.08, -0.04, -0.16, -0.28], col=GOLD, r=0.014, hole=False)
        c.rect(-0.37, -0.1, 0.37, -0.16, hx("#3A2A1A"))
        c.rect(-0.04, -0.09, 0.04, -0.17, hx(GOLD))
        folds(c, [[(-0.28, 0.2), (-0.25, -0.3)], [(0.28, 0.2), (0.25, -0.3)]], col=(0, 0, 0, 55))
    body_parts(f"{P}loc0", "#2A3A5A", l0, lambda c, w: suit_back(c, w, "#2A3A5A"),
               lambda c, w: c.rect(-w / 2, -0.1, w / 2, -0.16, hx("#3A2A1A")),
               lambda c, w: sleeve(c, w, "#2A3A5A", cuff="#1E2A44"), seed=971)
    c = BC(0.36, 0.62, 420, hx("#2A2A30"))
    c.rect(-0.18, 0.31, 0.18, 0.02, hx("#2A3A5A"))                                        # the long coat
    c.rect(-0.18, -0.25, 0.18, -0.31, hx("#18161A"))
    finish(c, 6, 972, top=1.05, bottom=0.9)
    c.save(f"{P}loc0_leg.png")

    def l1(c, w):
        for z in np.arange(0.37, -0.38, -0.06):                                             # striped shirt
            c.rect(-0.37, z, 0.37, z - 0.03, hx("#C8D0DA"))
        for sx in (-1, 1):
            c.poly([(sx * 0.08, 0.37), (sx * 0.37, 0.37), (sx * 0.37, -0.37), (sx * 0.12, -0.37)], hx("#7A5A3A"))
        c.line([(0.3, 0.37), (-0.3, -0.3)], hx("#5A3A22"), 0.05, joint=None)               # paper bag strap
        buttons(c, 0.1, [0.1, -0.1], col="#3A2A1A", r=0.014)
        folds(c, [[(-0.26, 0.2), (-0.22, -0.2)]], col=(0, 0, 0, 50))
    body_parts(f"{P}loc1", "#7A5A3A", l1, lambda c, w: c.line([(-0.3, 0.37), (0.3, -0.3)], hx("#5A3A22"), 0.05,
                                                                joint=None),
               None, lambda c, w: sleeve(c, w, "#7A5A3A", cuff="#C8D0DA"), seed=981)
    trousers(f"{P}loc1", "#5A5048", shoe="#3A2A1A", short=-0.02, seed=982)

    def l2(c, w):
        c.poly([(-0.14, 0.37), (0.14, 0.37), (0.1, 0.26), (-0.1, 0.26)], hx("#F2EEE4"))    # white collar
        buttons(c, 0.0, [0.2, 0.1, 0.0], col="#F2EEE4", r=0.011, hole=False)
        c.rect(-0.37, -0.14, 0.37, -0.2, mul("#2E5A42", 0.8))
        folds(c, [[(-0.24, 0.2), (-0.2, -0.3)], [(0.24, 0.2), (0.2, -0.3)]], col=(0, 0, 0, 45))
    body_parts(f"{P}loc2", "#2E5A42", l2, None, None, lambda c, w: sleeve(c, w, "#2E5A42", cuff="#F2EEE4"),
               seed=991)
    trousers(f"{P}loc2", "#2E5A42", shoe="#2A1E14", seed=992)
    skirt_png(f"{P}loc2", "#2E5A42", seed=993, hem="#24483A")

    def l3(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx(SHIRT))
        for sx in (-1, 1):
            c.poly([(sx * 0.05, 0.3), (sx * 0.37, 0.3), (sx * 0.37, -0.37), (sx * 0.02, -0.37)], hx("#B8925A"))
        buttons(c, 0.035, [0.2, 0.1, 0.0, -0.1, -0.2], col="#6A4A2A", r=0.012, hole=False)
        c.line([(0.035, 0.05), (0.1, 0.0), (0.2, 0.02)], hx(GOLD), 0.007)
        c.poly([(-0.06, 0.37), (0.06, 0.37), (0.0, 0.26)], hx("#2A4A7A"))
        folds(c, [[(-0.28, 0.2), (-0.24, -0.2)]], col=(0, 0, 0, 50))
    body_parts(f"{P}loc3", "#B8925A", l3, lambda c, w: c.rect(-0.37, 0.37, 0.37, -0.37, hx("#8A6A42")), None,
               lambda c, w: sleeve(c, w, SHIRT, cuff=SHIRT), seed=1001)
    trousers(f"{P}loc3", "#4A4A52", stripe="#3A3A42", seed=1002)

    def l4(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx("#F2EEE6"))
        c.rect(-0.2, 0.22, 0.2, -0.37, hx("#8A8C92"), r=0.03)                               # apron bib
        for sx in (-1, 1):
            c.line([(sx * 0.2, 0.22), (sx * 0.28, 0.37)], hx("#6A6C72"), 0.03, joint=None)
        c.rect(-0.37, -0.12, 0.37, -0.17, hx("#6A6C72"))
        buttons(c, 0.0, [0.3], col="#C8C0A8", r=0.011, hole=False)
        folds(c, [[(-0.3, 0.2), (-0.26, -0.3)], [(0.3, 0.2), (0.26, -0.3)]], col=(0, 0, 0, 40))
    body_parts(f"{P}loc4", "#F2EEE6", l4, lambda c, w: c.line([(-0.28, 0.37), (0.28, -0.12)], hx("#6A6C72"), 0.03,
                                                                joint=None),
               None, lambda c, w: sleeve(c, w, "#F2EEE6", rolled="#E8B890"), seed=1011)
    trousers(f"{P}loc4", "#5A5C66", shoe="#2A1E14", seed=1012)
    skirt_png(f"{P}loc4", "#5A5C66", seed=1013, apron="#8A8C92")

    body_parts(f"{P}loc5", "#1E1E26", lambda c, w: suit_front(c, w, "#1E1E26", vest="#4A4A52", tie="#1A1A1E",
                                                              seed=5, long_coat=True),
               lambda c, w: suit_back(c, w, "#1E1E26", tails=True), None, lambda c, w: sleeve(c, w, "#1E1E26"),
               seed=1021)
    trousers(f"{P}loc5", "#3A3A42", check="#24242C", seed=1022)

    def l6(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx("#D8C8A8"))
        c.poly([(-0.1, 0.37), (0.0, 0.27), (0.1, 0.37)], hx("#C8B898"))
        buttons(c, 0.0, [0.2, 0.1, 0.0], col="#E8E2D2", r=0.012)
        for sx in (-1, 1):
            c.rect(sx * 0.15, 0.37, sx * 0.21, -0.37, hx("#4A3A2A"))                       # braces
        folds(c, [[(-0.28, 0.1), (-0.25, -0.3)], [(0.28, 0.12), (0.26, -0.3)]], col=(0, 0, 0, 50))
    body_parts(f"{P}loc6", "#D8C8A8", l6, lambda c, w: (c.line([(-0.18, 0.37), (0.0, 0.1), (0.18, 0.37)],
                                                                 hx("#4A3A2A"), 0.05, joint=None),
                                                          c.rect(-0.03, 0.12, 0.03, -0.37, hx("#4A3A2A"))),
               None, lambda c, w: sleeve(c, w, "#D8C8A8", rolled="#D8A07A"), seed=1031)
    trousers(f"{P}loc6", "#4A4A5A", shoe="#2A1E14", seed=1032)

    def l7(c, w):
        c.poly([(-0.12, 0.37), (0.12, 0.37), (0.0, 0.24)], hx("#F2EEE4"))                  # lace collar
        for k in range(7):
            c.ell(-0.1 + k * 0.033, 0.3, 0.012, 0.012, hx("#FFFFFF"))
        buttons(c, 0.0, [0.16, 0.06, -0.04], col=GOLD, r=0.011, hole=False)
        c.rect(-0.37, -0.14, 0.37, -0.2, mul("#6A2A5A", 0.75))
        folds(c, [[(-0.24, 0.2), (-0.2, -0.3)], [(0.24, 0.2), (0.2, -0.3)]], col=(0, 0, 0, 45))
    body_parts(f"{P}loc7", "#6A2A5A", l7, None, None, lambda c, w: sleeve(c, w, "#6A2A5A", cuff="#F2EEE4"),
               seed=1041)
    trousers(f"{P}loc7", "#6A2A5A", shoe="#1E1416", seed=1042)
    skirt_png(f"{P}loc7", "#6A2A5A", seed=1043, hem="#4A1E40")


def judge():
    """The judge: a black robe with red facings, the white bands at the neck, wide sleeves with red cuffs."""
    def front(c, w):
        for sx in (-1, 1):
            c.rect(sx * 0.04, 0.37, sx * 0.14, -0.37, hx("#A8202A"))                       # red facings
        c.rect(-0.04, 0.37, 0.04, 0.3, hx(SHIRT))
        c.rect(-0.045, 0.3, -0.005, 0.16, hx("#F8F6F0"))                                    # the bands
        c.rect(0.005, 0.3, 0.045, 0.16, hx("#F8F6F0"))
        folds(c, [[(-0.26, 0.2), (-0.22, -0.3)], [(0.26, 0.2), (0.22, -0.3)]], col=(0, 0, 0, 70))
    body_parts(f"{P}judge", "#1A1A20", front, lambda c, w: folds(c, [[(-0.1, 0.3), (-0.12, -0.3)],
                                                                      [(0.1, 0.3), (0.12, -0.3)]],
                                                                 col=(255, 255, 255, 25)),
               None, lambda c, w: c.rect(-w / 2, -0.24, w / 2, -0.33, hx("#A8202A")), seed=1051)
    trousers(f"{P}judge", "#1A1A20", seed=1052)
    skirt_png(f"{P}judge", "#1A1A20", seed=1053, hem="#A8202A")


# =============================================================================== faces
_BROW = [BLK]
_EYE = [None]


def _brow(c, x, z, ang, w=0.1, t=0.026):
    dx, dz = np.cos(np.radians(ang)) * w / 2, np.sin(np.radians(ang)) * w / 2
    c.line([(x - dx, z - dz), (x + dx, z + dz)], _BROW[0], t * 1.1)


_EYE_OPEN = F.eye_open


def _col_eye(c, x, z, k=1.0, look=(0, 0)):
    """Coloured eyes (Edison's grey-blue): a dark ring, a lighter iris, a black pupil and the white glint."""
    c.ell(x, z, 0.038 * k, 0.062 * k, hx("#22303E"))
    c.ell(x + look[0], z - 0.004 * k + look[1], 0.03 * k, 0.05 * k, hx(_EYE[0]))
    c.ell(x + look[0], z - 0.004 * k + look[1], 0.014 * k, 0.024 * k, BLK)
    c.ell(x + 0.014 * k + look[0], z + 0.026 * k + look[1], 0.014 * k, 0.017 * k, WHT)
    c.ell(x - 0.012 * k + look[0], z - 0.024 * k + look[1], 0.006 * k, 0.007 * k, (255, 255, 255, 170))


def face_png(name, expr, brow_col="#17151C", stache=None, beard=None, cheeks=None, lashes=False, lips=None,
             eye=None, specs=False, mutton=None):
    """One face image (0.44 x 0.36 m): expression + painted brows / moustache / beard fringe; eye = iris colour;
    specs = round spectacles painted around the eyes; mutton = side whiskers colour."""
    _BROW[0] = hx(brow_col)
    F.brow = _brow
    if eye:
        _EYE[0] = eye
        F.eye_open = _col_eye
    c = Canvas(FACE_W, FACE_H, 1024)
    if cheeks:
        for sx in (-1, 1):
            c.ell(sx * 0.15, -0.04, 0.045, 0.026, hx(cheeks, 110))
    if mutton:
        for sx in (-1, 1):
            c.poly([(sx * 0.22, 0.12), (sx * 0.19, 0.12), (sx * 0.17, -0.06), (sx * 0.22, -0.12)], hx(mutton))
    if beard:                                                     # beard fringe along the jaw, joins the 3D beard
        col = hx(beard)
        c.poly([(-0.22, 0.04), (-0.18, 0.02), (-0.15, -0.1), (-0.08, -0.13), (0.08, -0.13), (0.15, -0.1),
                (0.18, 0.02), (0.22, 0.04), (0.22, -0.18), (-0.22, -0.18)], col)
        r = random.Random(sum(map(ord, name)))
        for _ in range(50):
            x = r.uniform(-0.2, 0.2)
            c.line([(x, -0.17), (x + r.uniform(-0.01, 0.01), -0.12 - 0.03 * (abs(x) > 0.15))], mul(beard, 0.78),
                   0.006)
    draw(c, expr)
    if specs:
        for sx in (-1, 1):
            c.ell(sx * E, 0.035, 0.062, 0.07, None, outline=hx("#3A3A40"), width=0.012)
        c.line([(-E + 0.062, 0.05), (E - 0.062, 0.05)], hx("#3A3A40"), 0.01)
    if lashes and expr not in ("laugh", "closed", "proud"):
        for sx in (-1, 1):
            for k in range(3):
                c.line([(sx * (E + 0.02 + k * 0.012), 0.085), (sx * (E + 0.035 + k * 0.016), 0.11)], BLK, 0.007)
    if lips and expr in ("neutral", "closed", "worried", "curious", "determined", "sad"):
        c.ell(0, -0.07, 0.045, 0.02, hx(lips, 200))
    if stache:
        col = hx(stache)
        for sx in (-1, 1):
            c.poly([(0, -0.026), (sx * 0.014, -0.02), (sx * 0.075, -0.03), (sx * 0.1, -0.062),
                    (sx * 0.05, -0.052), (0, -0.042)], col)
    c.save(name)
    F.eye_open = _EYE_OPEN
    _BROW[0] = BLK


def faces():
    """Edison: dark brows, grey-blue eyes, clean-shaven. Swan: grey brows, grey-brown moustache and beard fringe.
    Everyone else: black eyes, varied brows, moustaches, whiskers, spectacles."""
    for e in EDI_EXPRS:
        face_png(f"face_{P}edi_{e}.png", e, brow_col="#3A2618", cheeks="#E8A088", eye="#7A9AB8")
    for e in SWAN_EXPRS:
        face_png(f"face_{P}swan_{e}.png", e, brow_col="#8A7C6E", stache="#9A8C7C", beard="#9A8C7C",
                 cheeks="#E8A088")
    for e in JUDGE_EXPRS:
        face_png(f"face_{P}judge_{e}.png", e, brow_col="#C8C4BC", mutton="#D8D4CC", cheeks="#E8988A")
    for e in GEN_EXPRS:
        face_png(f"face_{P}ast0_{e}.png", e, brow_col="#5A3A22", beard="#5A3A22", stache="#5A3A22")
        face_png(f"face_{P}ast1_{e}.png", e, brow_col="#2A2420", stache="#2A2420", cheeks="#E0907A")
        face_png(f"face_{P}ast2_{e}.png", e, brow_col="#8A5A2A", specs=True, cheeks="#F0A090")
        face_png(f"face_{P}rep0_{e}.png", e, brow_col="#3A2A1A", mutton="#4A3220", cheeks="#E0907A")
        face_png(f"face_{P}rep1_{e}.png", e, brow_col="#1E1A18", stache="#1E1A18")
        face_png(f"face_{P}loc0_{e}.png", e, brow_col="#6A6660", stache="#7A766E", mutton="#7A766E")
        face_png(f"face_{P}loc1_{e}.png", e, brow_col="#8A4A1A", cheeks="#F0A090")
        face_png(f"face_{P}loc2_{e}.png", e, brow_col="#3A2A1A", lashes=True, lips="#B84A5A", cheeks="#F09AA0")
        face_png(f"face_{P}loc3_{e}.png", e, brow_col="#2A2018", stache="#2A2018", cheeks="#E0907A")
        face_png(f"face_{P}loc4_{e}.png", e, brow_col="#6A3A1A", lashes=True, lips="#C05A60", cheeks="#F0A0A0")
        face_png(f"face_{P}loc5_{e}.png", e, brow_col="#D8D4CC", stache="#E2DED6", beard="#E2DED6")
        face_png(f"face_{P}loc6_{e}.png", e, brow_col="#3A2A1A", cheeks="#F0A090")
        face_png(f"face_{P}loc7_{e}.png", e, brow_col="#2A1A14", lashes=True, lips="#A83A5A", cheeks="#F09AA0")


# =============================================================================== world
def world():
    dirt()
    cobbles()
    clock()
    moon()


def dirt():
    """The dusty country road at Menlo Park (8 x 8 m): pale brown, wheel ruts, hoof prints, small stones."""
    c = BC(8.0, 8.0, 1024, hx("#B89A70"))
    r = random.Random(1101)
    for z in (-1.1, 1.1):
        c.line([(-4.0, z), (4.0, z + 0.08)], hx("#9A7E58"), 0.3)
    for _ in range(420):
        x, z = r.uniform(-4, 4), r.uniform(-4, 4)
        c.ell(x, z, r.uniform(0.03, 0.1), r.uniform(0.02, 0.06), hx(r.choice(["#A88A60", "#CAB088", "#8A7050"]),
                                                                      200))
    for _ in range(30):
        x, z = r.uniform(-4, 4), r.uniform(-0.5, 0.5)
        c.ell(x, z, 0.06, 0.08, hx("#8A6E4A", 150))
    c.save(f"{P}dirt.png")


def cobbles():
    """The English street (6 x 6 m): rounded grey-brown cobbles in rows, dark joints."""
    c = BC(6.0, 6.0, 1024, hx("#4A4A50"))
    r = random.Random(1111)
    z, row = 3.0, 0
    while z > -3.0:
        x = -3.0 - (0.11 if row % 2 else 0.0)
        while x < 3.0:
            w = r.uniform(0.18, 0.26)
            c.rect(x + 0.015, z - 0.015, x + w - 0.015, z - 0.17, mul(r.choice(["#8A8478", "#7A7670", "#9A9284"]),
                                                                    r.uniform(0.9, 1.08)), r=0.05)
            x += w
        z -= 0.19
        row += 1
    c.save(f"{P}cobbles.png")


def clock():
    """The lab's wall clock face (1 x 1 m): a cream dial, a dark rim, twelve bold tick marks (no numbers)."""
    c = Canvas(1.0, 1.0, 768)
    c.ell(0, 0, 0.5, 0.5, hx("#4A2E1A"))
    c.ell(0, 0, 0.44, 0.44, hx("#F2EAD2"))
    for k in range(60):
        a = k * np.pi / 30
        big = k % 5 == 0
        r0 = 0.33 if big else 0.38
        c.line([(r0 * np.sin(a), r0 * np.cos(a)), (0.41 * np.sin(a), 0.41 * np.cos(a))], hx("#2A1E14"),
               0.03 if big else 0.008)
    c.ell(0, 0, 0.03, 0.03, hx("#2A1E14"))
    c.save(f"{P}clock.png")


def moon():
    c = Canvas(1.0, 1.0, 512)
    c.ell(0, 0, 0.48, 0.48, hx("#F4F0DC"))
    r = random.Random(1121)
    for _ in range(9):
        c.ell(r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), r.uniform(0.04, 0.1), r.uniform(0.04, 0.1),
              hx("#D8D2B8", 200))
    c.save(f"{P}moon.png")


# =============================================================================== signs and papers
def _bulb(c, x, z, s, glow=True, col="#2A1E14"):
    """A light bulb drawing: the round glass, the base with threads, a looped filament, rays."""
    if glow:
        for k in range(10):
            a = k * np.pi / 5
            c.line([(x + 0.5 * s * np.cos(a), z + 0.1 * s + 0.5 * s * np.sin(a)),
                    (x + 0.68 * s * np.cos(a), z + 0.1 * s + 0.68 * s * np.sin(a))], hx(col), 0.04 * s)
    c.ell(x, z + 0.1 * s, 0.36 * s, 0.36 * s, None, outline=hx(col), width=0.035 * s)
    c.poly([(x - 0.16 * s, z - 0.18 * s), (x + 0.16 * s, z - 0.18 * s), (x + 0.12 * s, z - 0.34 * s),
            (x - 0.12 * s, z - 0.34 * s)], hx(col))
    for k in range(3):
        c.line([(x - 0.13 * s, z - 0.22 * s - k * 0.04 * s), (x + 0.13 * s, z - 0.22 * s - k * 0.04 * s)],
               hx("#F2EAD6"), 0.01 * s)
    c.line([(x - 0.08 * s, z - 0.17 * s), (x - 0.08 * s, z + 0.08 * s), (x, z + 0.2 * s), (x + 0.08 * s,
                                                                                            z + 0.08 * s),
            (x + 0.08 * s, z - 0.17 * s)], hx(col), 0.025 * s)


def signs():
    news()
    notepad()
    hall_board()
    box_label()
    small_board(f"{P}sign_labor", ["LABOR"], "#2A3A5A", "#F2EAD6", 2.0, 0.5)
    small_board(f"{P}sign_bahnhof", ["BAHNHOF"], "#F2EAD6", "#3A2414", 2.2, 0.5)
    small_board(f"{P}sign_ediswan", ["EDISWAN"], "#1E3A2A", "#F2D27A", 3.6, 0.8, border="#C8A050")
    tag()


def news():
    """The newspaper (0.6 x 0.8 m page, held open): masthead line, big headline LICHT!, the bulb drawing, columns of
    grey lines. Only German, no paper name."""
    w, h = 0.6, 0.8
    c = BC(w, h, 900, hx("#EEE6D0"))
    c.rect(-0.28, 0.385, 0.28, 0.375, hx("#2A2A2E"))
    c.rect(-0.28, 0.25, 0.28, 0.245, hx("#2A2A2E"))
    text(c, 0, 0.31, "LICHT!", 0.08, hx("#141418"), maxw=0.52)
    _bulb(c, -0.1, 0.06, 0.28)
    r = random.Random(1131)
    for col_x in (0.08, 0.19):
        z = 0.2
        while z > -0.36:
            c.line([(col_x - 0.045, z), (col_x + r.uniform(0.02, 0.05), z)], hx("#6A6A70"), 0.006)
            z -= 0.022
    for col_x in (-0.19, -0.04):
        z = -0.14
        while z > -0.36:
            c.line([(col_x - 0.06, z), (col_x + r.uniform(0.03, 0.07), z)], hx("#6A6A70"), 0.006)
            z -= 0.022
    c.line([(0.0, 0.2), (0.0, -0.37)], hx("#9A9488"), 0.003)
    c.save(f"{P}news.png")


def notepad():
    """A reporter's notepad page (0.2 x 0.28 m): lined paper with quick pencil scribbles."""
    c = BC(0.2, 0.28, 400, hx("#F4F0E2"))
    for z in np.arange(0.11, -0.14, -0.02):
        c.line([(-0.1, z), (0.1, z)], hx("#A8C0D8"), 0.002)
    r = random.Random(1141)
    for z in np.arange(0.1, -0.12, -0.02):
        x = -0.085
        while x < 0.07:
            L = r.uniform(0.01, 0.03)
            c.line([(x, z + 0.004), (x + L * 0.5, z + 0.009), (x + L, z + 0.003)], hx("#4A4A58"), 0.003)
            x += L + 0.008
    c.save(f"{P}notepad.png")


def hall_board():
    """The lecture hall's big board (4 x 2.4 m): dark slate with a chalk bulb drawing and arrows (no words)."""
    c = BC(4.0, 2.4, 1024, hx("#2A3430"))
    c.rect(-2.0, 1.2, 2.0, -1.2, None, outline=hx("#6A4A2A"), width=0.08)
    _bulb(c, -0.9, 0.0, 1.5, col="#E8E8E0")
    for k in range(3):
        z = 0.5 - k * 0.5
        c.line([(0.4, z), (1.4, z)], hx("#E8E8E0", 200), 0.03)
        c.line([(1.25, z + 0.1), (1.4, z), (1.25, z - 0.1)], hx("#E8E8E0", 200), 0.03, joint=None)
        c.ell(1.65, z, 0.12, 0.12, None, outline=hx("#E8E8E0", 200), width=0.025)
    r = random.Random(1151)
    for _ in range(25):
        x, z = r.uniform(-1.9, 1.9), r.uniform(-1.1, 1.1)
        c.line([(x, z), (x + r.uniform(0.1, 0.4), z + r.uniform(-0.02, 0.02))], hx("#FFFFFF", 22), 0.02)
    c.save(f"{P}hallboard.png")


def box_label():
    """The bulb box label (0.3 x 0.2 m): cream with a blue border and a bulb drawing (no words)."""
    c = BC(0.3, 0.2, 400, hx("#F2EAD2"))
    c.rect(-0.15, 0.1, 0.15, -0.1, None, outline=hx("#2A4A7A"), width=0.012)
    _bulb(c, 0.0, -0.005, 0.18, col="#2A4A7A")
    c.save(f"{P}boxlabel.png")


def tag():
    """The price tag (0.5 x 0.28 m): a cream card with a punched hole on the left and the red word BILLIG."""
    c = Canvas(0.5, 0.28, 768)
    c.poly([(-0.25, 0.06), (-0.18, 0.14), (0.25, 0.14), (0.25, -0.14), (-0.18, -0.14), (-0.25, -0.06)],
           hx("#F4ECD2"))
    c.ell(-0.19, 0.0, 0.022, 0.022, hx("#8A7A5A"))
    c.rect(-0.14, 0.11, 0.22, -0.11, None, outline=hx("#C8302A"), width=0.01)
    text(c, 0.04, 0.0, "BILLIG", 0.12, hx("#C8302A"), maxw=0.33)
    c.save(f"{P}tag.png")


def small_board(name, lines, bg, fg, w, h, border=None):
    c = BC(w, h, 900, hx(bg))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx(border) if border else mul(bg, 0.7), width=0.04)
    n = len(lines)
    sz = h * (0.55 if n == 1 else 0.34)
    for i, t in enumerate(lines):
        z = (n - 1) / 2 * sz * 1.2 - i * sz * 1.2
        text(c, 0, z, t, sz, hx(fg), maxw=w * 0.86)
    c.save(f"{name}.png")


GROUPS = {"outfits": [edison, swan, assistants, reporters, townsfolk, judge], "faces": [faces],
          "world": [world], "signs": [signs]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
