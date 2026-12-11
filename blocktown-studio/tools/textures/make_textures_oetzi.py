"""Textures of the ÖTZI world (prefix oz_): Ötzi the Copper Age man (coat of light and dark goat-fur strips sewn
with sinew, leather belt with a pouch, leather leggings; brown hair and beard painted on his faces: neutral alert
scared determined closed smile shock worried talk puzzled), the 1991 hikers Helmut and Erika (colour-block
windbreaker / fleece, knee breeches, red socks), the 1991 mountain police (navy jacket, "POLIZEI" in plain
letters, no emblem), the researchers in lab coats, the 2001 doctors in scrubs, the faceless archer silhouette, and
the world images (snow, scree, trail, glacier, ice cliff, the ice at the find spot, valley meadow and road, the
flashback vignette), the signs (ÖSTERREICH / ITALIEN arrow boards, JOCH, SCHUTZHÜTTE, ÖTZTAL, POLIZEI on the
helicopter, KÜHLRAUM, RÖNTGEN), the 1991 newspaper "ÖTZI", the X-ray film with the arrowhead and its red ring,
the thought bubble (a mountaineer), the lab poster, the screens and the finds laid out on the lab table.
Used by tools/blender/lib/oetzi_alps.py and oetzi_people.py (video videos/06-oetzi).

    python3 tools/textures/make_textures_oetzi.py               # everything
    python3 tools/textures/make_textures_oetzi.py faces         # only some groups: outfits faces world signs

No flags, no coats of arms, no police or brand logos (the police only carry the plain word POLIZEI), no
corpse anywhere: the find is a brown fur hump and a shoe in the ice; the X-ray is a cartoon of blocky bones.
"""
import math
import random
import sys
import time

import faces as F
from toolkit import (BC, Canvas, hx, mul, mula, finish, folds, buttons, stitch, text, body_parts, ribbing,
                     soft, FACE_W, FACE_H, OUT)
from faces import draw, eye_open, brows, freckles, BLK, WHT, MOUTH, E

P = "oz_"
# expressions per figure (oetzi_people.py uses the same lists: keep them identical)
OETZI_EXPRS = ["neutral", "alert", "scared", "determined", "closed", "smile", "shock", "worried", "talk", "puzzled"]
HIKER_EXPRS = ["neutral", "smile", "shock", "scared", "worried", "talk", "closed", "curious", "puzzled", "laugh",
               "excited"]
POL_EXPRS = ["neutral", "talk", "closed", "suspicious", "shock", "curious", "worried", "smile", "puzzled"]
RES_EXPRS = ["neutral", "curious", "shock", "excited", "talk", "closed", "smile", "puzzled", "worried",
             "determined"]

FUR_D, FUR_L = "#5A3A22", "#B08A5E"          # Ötzi's coat: dark and light goat-fur strips
LEATHER = "#6A4424"
LEGGING = "#9A6E44"
HAIR = "#5A3A22"                             # Ötzi's hair and beard
SKIN = "#E0AC80"


# =============================================================================== Ötzi
def _fur_strokes(c, x0, x1, z0, z1, col, seed, n=40):
    """Short slanted hair strokes inside a strip (fur that reads as fur on a phone, not noise)."""
    r = random.Random(seed)
    for _ in range(n):
        x, z = r.uniform(x0, x1), r.uniform(z1, z0)
        c.line([(x, z), (x + r.uniform(-0.008, 0.008), z - r.uniform(0.02, 0.035))], col, 0.004)


def _strips(c, w, h, seed=1, x_off=0.0, step=0.062):
    """Vertical strips of light and dark goat fur sewn together with pale sinew stitches."""
    x, k = -w / 2 - x_off, 0
    while x < w / 2:
        col = FUR_D if k % 2 == 0 else FUR_L
        c.rect(x, h / 2, x + step, -h / 2, hx(col))
        _fur_strokes(c, x + 0.004, x + step - 0.004, h / 2, -h / 2, mul(col, 0.78 if k % 2 else 1.3), seed + k,
                     n=int(55 * h))
        stitch(c, [(x + step, h / 2), (x + step, -h / 2)], hx("#E8D8B0"), dash=0.02, w=0.005)
        x += step
        k += 1


def oetzi():
    """Ötzi's coat (to the thighs): vertical strips of dark and light goat fur sewn with sinew, a leather belt with
    a pouch (scraper and flint inside), the front closed with two leather ties; sleeves of fur strips with a
    leather cuff. Leggings of leather with side seams and lacing straps; the bearskin shoes are 3D."""
    def front(c, w):
        _strips(c, w, 0.74, seed=11)
        c.rect(-0.02, 0.37, 0.02, -0.37, mul(LEATHER, 0.9))                              # front overlap
        for z in (0.2, 0.02):
            c.line([(-0.06, z + 0.02), (0.0, z), (0.06, z + 0.025)], hx("#3A2414"), 0.012)  # leather ties
        c.rect(-0.37, -0.17, 0.37, -0.24, hx(LEATHER))                                  # belt
        stitch(c, [(-0.37, -0.205), (0.37, -0.205)], hx("#C8A878"), dash=0.02, w=0.004)
        c.rect(0.1, -0.15, 0.26, -0.3, hx("#8A6440"), r=0.025)                          # belt pouch
        c.rect(0.1, -0.15, 0.26, -0.19, mul("#8A6440", 0.8), r=0.02)
        c.line([(0.18, -0.19), (0.18, -0.22)], hx("#3A2414"), 0.008)
        folds(c, [[(-0.28, 0.1), (-0.25, -0.16)], [(0.28, 0.12), (0.26, -0.16)], [(-0.14, -0.26), (-0.1, -0.36)]],
              col=(0, 0, 0, 50))

    def back(c, w):
        _strips(c, w, 0.74, seed=21, x_off=0.03)
        c.rect(-0.37, -0.17, 0.37, -0.24, hx(LEATHER))
        r = random.Random(23)                                                           # grass cape hem
        for _ in range(70):
            x = r.uniform(-0.37, 0.37)
            c.line([(x, 0.37), (x + r.uniform(-0.02, 0.02), r.uniform(0.0, 0.12))],
                   hx(r.choice(["#C8B060", "#A8903E", "#D8C478"])), 0.008)

    def side(c, w):
        _strips(c, w, 0.74, seed=31)
        c.rect(-w / 2, -0.17, w / 2, -0.24, hx(LEATHER))

    def sleeve(c, w):
        _strips(c, w, 0.74, seed=41, x_off=0.01)
        c.rect(-w / 2, -0.26, w / 2, -0.33, hx(LEATHER))                               # leather cuff
        stitch(c, [(-w / 2, -0.265), (w / 2, -0.265)], hx("#C8A878"), dash=0.02, w=0.004)

    body_parts(f"{P}oetzi", FUR_L, front, back, side, sleeve, seed=501)
    c = BC(0.36, 0.62, 420, hx(LEGGING))                                                # leggings + coat hem
    _strips(c, 0.36, 0.62, seed=51)
    c.rect(-0.18, 0.18, 0.18, -0.31, hx(LEGGING))
    for x in (-0.12, 0.0, 0.12):                                                         # patched leather pieces
        c.line([(x, 0.18), (x + 0.01, -0.31)], mul(LEGGING, 0.75), 0.005)
    stitch(c, [(-0.165, 0.18), (-0.165, -0.3)], hx("#E8D8B0"), dash=0.02, w=0.005)
    stitch(c, [(0.165, 0.18), (0.165, -0.3)], hx("#E8D8B0"), dash=0.02, w=0.005)
    for z in (-0.12, -0.2):                                                              # lacing straps
        c.line([(-0.18, z), (0.18, z - 0.02)], hx("#4A2E18"), 0.012)
    c.rect(-0.18, 0.2, 0.18, 0.17, mul(FUR_D, 0.9))
    folds(c, [[(-0.1, 0.05), (0.1, 0.0)], [(-0.12, -0.05), (0.08, -0.09)]], col=(0, 0, 0, 50))
    finish(c, 5, 502, top=1.05, bottom=0.9)
    c.save(f"{P}oetzi_leg.png")


# =============================================================================== 1991 hikers
def hikers():
    """Helmut: 1990s colour-block windbreaker (teal, a purple chest band, navy hem), zip, chest pockets, red
    rucksack straps; brown corduroy knee breeches, red knee socks, leather boots. Erika: magenta fleece with a
    royal-blue yoke and a turquoise zigzag, stand-up collar, blue straps; navy knee breeches, grey socks."""
    teal, purple, navy = "#1E8A8E", "#6A3A9A", "#22305A"

    def h_front(c, w):
        c.rect(-w / 2, 0.06, w / 2, -0.08, hx(purple))
        c.rect(-w / 2, -0.25, w / 2, -0.37, hx(navy))
        c.line([(0.0, 0.37), (0.0, -0.37)], hx("#C8CCD4"), 0.012)                          # zip
        for sx in (-1, 1):
            c.line([(sx * 0.08, 0.2), (sx * 0.24, 0.16)], hx("#C8CCD4"), 0.007)             # pocket zips
            c.rect(sx * 0.13, 0.37, sx * 0.21, -0.37, hx("#C8302A"))                       # rucksack straps
            c.rect(sx * 0.125, -0.02, sx * 0.215, -0.05, hx("#2A2A30"))
        c.rect(-0.13, 0.1, 0.13, 0.07, hx("#2A2A30"))                                       # sternum strap
        ribbing(c, -w / 2, w / 2, -0.32, -0.37, navy)
        folds(c, [[(-0.3, 0.3), (-0.26, -0.2)], [(0.3, 0.28), (0.25, -0.22)]], col=(0, 0, 0, 45))

    def h_back(c, w):
        c.rect(-w / 2, 0.06, w / 2, -0.08, hx(purple))
        c.rect(-w / 2, -0.25, w / 2, -0.37, hx(navy))
        ribbing(c, -w / 2, w / 2, -0.32, -0.37, navy)

    def h_side(c, w):
        c.rect(-w / 2, 0.06, w / 2, -0.08, hx(purple))
        c.rect(-w / 2, -0.25, w / 2, -0.37, hx(navy))

    def h_sleeve(c, w):
        c.rect(-w / 2, 0.06, w / 2, -0.05, hx(purple))
        ribbing(c, -w / 2, w / 2, -0.29, -0.35, navy)

    body_parts(f"{P}helmut", teal, h_front, h_back, h_side, h_sleeve, seed=511)
    breeches(f"{P}helmut", "#6A4A30", "#C83030", cord=True, seed=512)

    mag, blue, turq = "#D8357A", "#2E4AA8", "#3AC0B0"

    def zig(c, w, z):
        pts = []
        x, k = -w / 2, 0
        while x <= w / 2 + 0.05:
            pts.append((x, z + (0.025 if k % 2 else -0.025)))
            x += 0.05
            k += 1
        c.line(pts, hx(turq), 0.02, joint=None)

    def e_front(c, w):
        c.rect(-w / 2, 0.37, w / 2, 0.12, hx(blue))
        zig(c, w, 0.12)
        c.line([(0.0, 0.37), (0.0, -0.37)], hx("#E8E8EE"), 0.01)
        c.rect(-0.1, 0.37, 0.1, 0.32, mul(blue, 0.8))                                       # stand-up collar
        for sx in (-1, 1):
            c.rect(sx * 0.13, 0.37, sx * 0.2, -0.37, hx("#2A3A8A"))                        # rucksack straps
            c.line([(sx * 0.24, -0.14), (sx * 0.3, -0.26)], mul(mag, 0.7), 0.008)          # pocket openings
        ribbing(c, -w / 2, w / 2, -0.32, -0.37, mag)
        folds(c, [[(-0.28, 0.05), (-0.25, -0.25)], [(0.28, 0.05), (0.26, -0.25)]], col=(0, 0, 0, 45))

    def e_back(c, w):
        c.rect(-w / 2, 0.37, w / 2, 0.12, hx(blue))
        zig(c, w, 0.12)
        ribbing(c, -w / 2, w / 2, -0.32, -0.37, mag)

    def e_side(c, w):
        c.rect(-w / 2, 0.37, w / 2, 0.12, hx(blue))
        zig(c, w, 0.12)

    def e_sleeve(c, w):
        c.rect(-w / 2, 0.37, w / 2, 0.16, hx(blue))
        zig(c, w, 0.16)
        ribbing(c, -w / 2, w / 2, -0.29, -0.35, mag)

    body_parts(f"{P}erika", mag, e_front, e_back, e_side, e_sleeve, seed=521)
    breeches(f"{P}erika", "#2A3A6A", "#8A8A92", cord=False, seed=522, stripe="#C83030")


def breeches(name, col, sock, cord=False, seed=1, stripe=None):
    """Knee breeches (Kniebundhose) to the knee with a buckled band, knee socks, leather mountain boots."""
    c = BC(0.36, 0.62, 420, hx(col))
    if cord:
        x = -0.18
        while x < 0.18:
            c.line([(x, 0.31), (x, -0.02)], mul(col, 0.82), 0.006)
            x += 0.022
    c.line([(0.0, 0.31), (0.0, -0.02)], mul(col, 0.7), 0.008)
    c.rect(-0.16, 0.2, -0.04, 0.08, mul(col, 0.88), r=0.01)                                  # side pocket
    c.rect(-0.18, 0.0, 0.18, -0.04, mul(col, 0.75))                                          # knee band
    c.rect(0.05, 0.005, 0.1, -0.045, hx("#C8C0A8"), r=0.006)                                  # buckle
    c.rect(-0.18, -0.04, 0.18, -0.22, hx(sock))                                              # knee socks
    for k in range(9):
        x = -0.16 + k * 0.04
        c.line([(x, -0.045), (x, -0.215)], mul(sock, 0.8), 0.006)
    if stripe:
        c.rect(-0.18, -0.07, 0.18, -0.09, hx(stripe))
    c.rect(-0.18, -0.22, 0.18, -0.31, hx("#5A3A22"))                                         # boots
    c.rect(-0.18, -0.22, 0.18, -0.235, hx("#3A2414"))
    for z in (-0.25, -0.28):
        c.line([(-0.06, z), (0.06, z - 0.01)], hx("#C83030"), 0.006)
    folds(c, [[(-0.12, 0.14), (0.1, 0.1)], [(-0.12, 0.05), (0.06, 0.03)]], col=(0, 0, 0, 50))
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


# =============================================================================== police, researchers, doctors
def police():
    """1991 mountain police: navy jacket with two flapped chest pockets, a reflective silver band across the chest
    and the arms, the plain word POLIZEI on a dark patch (front) and in big letters across the back (no emblem);
    dark grey trousers, black boots."""
    navy = "#24345A"
    band = "#C8CCD2"

    def front(c, w):
        c.rect(-w / 2, 0.02, w / 2, -0.04, hx(band))
        c.line([(0.0, 0.37), (0.0, -0.37)], hx("#3A4870"), 0.012)
        for sx in (-1, 1):
            c.rect(sx * 0.07, 0.28, sx * 0.27, 0.08, mul(navy, 0.9), r=0.01)
            c.rect(sx * 0.07, 0.28, sx * 0.27, 0.22, mul(navy, 0.78), r=0.01)
            buttons(c, sx * 0.17, [0.24], col="#9AA0AA", r=0.009, hole=False)
        c.rect(-0.26, 0.355, -0.06, 0.3, hx("#1A2238"), r=0.006)
        text(c, -0.16, 0.327, "POLIZEI", 0.035, hx("#F2F2F2"), maxw=0.18)
        c.rect(-w / 2, -0.3, w / 2, -0.37, mul(navy, 0.85))
        folds(c, [[(-0.3, -0.06), (-0.26, -0.28)], [(0.3, -0.06), (0.26, -0.28)]], col=(0, 0, 0, 50))

    def back(c, w):
        c.rect(-w / 2, 0.02, w / 2, -0.04, hx(band))
        text(c, 0, 0.2, "POLIZEI", 0.11, hx("#F2F2F2"), maxw=0.64)
        c.rect(-w / 2, -0.3, w / 2, -0.37, mul(navy, 0.85))

    def side(c, w):
        c.rect(-w / 2, 0.02, w / 2, -0.04, hx(band))

    def sleeve(c, w):
        c.rect(-w / 2, 0.12, w / 2, 0.07, hx(band))
        ribbing(c, -w / 2, w / 2, -0.29, -0.35, navy)

    body_parts(f"{P}pol", navy, front, back, side, sleeve, seed=531)
    c = BC(0.36, 0.62, 420, hx("#3A3E48"))
    c.line([(0.0, 0.31), (0.0, -0.22)], hx("#2E323A"), 0.008)
    c.rect(-0.17, 0.12, -0.05, -0.02, hx("#343842"), r=0.01)
    c.rect(-0.18, -0.2, 0.18, -0.31, hx("#1E1E22"))
    finish(c, 5, 532, top=1.05, bottom=0.9)
    c.save(f"{P}pol_leg.png")


def lab():
    """Lab coat (pale blue-grey, never pure white): lapels over a blue shirt and a dark tie, three pockets, pens in
    the breast pocket, buttons, an ID clip; back seam and a belt tab. Trousers: grey (man), dark teal (woman)."""
    coat = "#E2E8EE"

    def front(c, w):
        c.poly([(-0.12, 0.37), (0.12, 0.37), (0.0, 0.08)], hx("#6A9AD0"))                  # shirt
        c.poly([(-0.025, 0.35), (0.025, 0.35), (0.03, 0.12), (0.0, 0.08), (-0.03, 0.12)], hx("#2A3A5A"))
        for sx in (-1, 1):
            c.poly([(sx * 0.12, 0.37), (sx * 0.2, 0.37), (sx * 0.04, 0.02), (sx * 0.0, 0.06)], mul(coat, 0.94))
            c.line([(sx * 0.2, 0.37), (sx * 0.04, 0.02)], mul(coat, 0.75), 0.005)
            c.rect(sx * 0.12, -0.12, sx * 0.3, -0.3, mul(coat, 0.96), r=0.01)
            c.rect(sx * 0.12, -0.12, sx * 0.3, -0.3, None, r=0.01, outline=mul(coat, 0.78), width=0.004)
        c.rect(0.13, 0.22, 0.28, 0.08, mul(coat, 0.96), r=0.008)                           # breast pocket
        c.rect(0.13, 0.22, 0.28, 0.08, None, r=0.008, outline=mul(coat, 0.78), width=0.004)
        for k, col in enumerate(("#2E5AC8", "#C82E2E", "#2A2A30")):
            c.rect(0.15 + k * 0.035, 0.27, 0.165 + k * 0.035, 0.2, hx(col), r=0.004)
        c.rect(-0.27, 0.2, -0.14, 0.12, hx("#F6F0D8"), r=0.006)                             # ID badge (blank)
        c.rect(-0.25, 0.185, -0.2, 0.135, hx("#9AB0C8"))
        buttons(c, 0.0, [-0.02, -0.14, -0.26], col="#F4F4F4", r=0.012)
        folds(c, [[(-0.3, 0.05), (-0.26, -0.33)], [(0.3, 0.05), (0.27, -0.33)]], col=(0, 0, 0, 40))

    def back(c, w):
        c.line([(0.0, 0.1), (0.0, -0.37)], mul(coat, 0.8), 0.006)
        c.rect(-0.2, -0.12, 0.2, -0.17, mul(coat, 0.92), r=0.01)
        buttons(c, -0.17, [-0.145], col="#F4F4F4", r=0.01)
        buttons(c, 0.17, [-0.145], col="#F4F4F4", r=0.01)

    def sleeve(c, w):
        c.rect(-w / 2, -0.27, w / 2, -0.33, mul(coat, 0.93))
        folds(c, [[(-0.1, 0.0), (0.1, -0.04)]], col=(0, 0, 0, 35))

    body_parts(f"{P}lab", coat, front, back, None, sleeve, seed=541)
    for nm, col, shoe in (("labm", "#5A5E68", "#4A2E1E"), ("labw", "#2E5A5A", "#2A2A30")):
        c = BC(0.36, 0.62, 420, hx(col))
        c.rect(-0.18, 0.31, 0.18, 0.12, hx(coat))                                            # the coat's hem
        c.line([(-0.18, 0.12), (0.18, 0.12)], mul(coat, 0.8), 0.006)
        c.line([(0.0, 0.12), (0.0, -0.22)], mul(col, 0.78), 0.008)
        c.rect(-0.18, -0.22, 0.18, -0.31, hx(shoe))
        finish(c, 5, 542 + len(nm), top=1.05, bottom=0.9)
        c.save(f"{P}{nm}_leg.png")


def scrubs():
    """2001 doctors: teal-blue scrubs (V-neck, chest pocket with a pen, a blank name tag), white clogs."""
    sc = "#3A8AA0"

    def front(c, w):
        c.poly([(-0.12, 0.37), (0.12, 0.37), (0.0, 0.18)], hx("#E8C8A8"))
        c.line([(-0.12, 0.37), (0.0, 0.18), (0.12, 0.37)], mul(sc, 0.7), 0.014)
        c.rect(0.12, 0.12, 0.28, -0.04, mul(sc, 0.92), r=0.008)
        c.rect(0.15, 0.16, 0.165, 0.08, hx("#F2F2F2"), r=0.004)
        c.rect(-0.27, 0.14, -0.12, 0.08, hx("#F6F6F2"), r=0.006)
        c.rect(-0.3, -0.18, -0.1, -0.3, mul(sc, 0.92), r=0.008)
        folds(c, [[(-0.3, 0.05), (-0.26, -0.33)], [(0.3, 0.05), (0.27, -0.33)]], col=(0, 0, 0, 40))

    def back(c, w):
        c.line([(-w / 2, 0.3), (w / 2, 0.3)], mul(sc, 0.85), 0.006)

    def sleeve(c, w):
        c.rect(-w / 2, -0.27, w / 2, -0.33, mul(sc, 0.88))

    body_parts(f"{P}scrub", sc, front, back, None, sleeve, seed=551)
    c = BC(0.36, 0.62, 420, hx(sc))
    c.line([(0.0, 0.31), (0.0, -0.22)], mul(sc, 0.8), 0.008)
    c.rect(-0.18, -0.22, 0.18, -0.31, hx("#E4E8EA"))
    c.rect(-0.18, -0.22, 0.18, -0.235, hx("#B8C0C4"))
    finish(c, 5, 552, top=1.05, bottom=0.9)
    c.save(f"{P}scrub_leg.png")


def shadow():
    """The archer seen from far away: a dark slate figure, fur strips only just visible, no face."""
    dk = "#2C2E36"

    def strip(c, w):
        x, k = -w / 2, 0
        while x < w / 2:
            c.rect(x, 0.37, x + 0.07, -0.37, hx("#343640" if k % 2 else dk))
            x += 0.07
            k += 1

    body_parts(f"{P}shadow", dk, strip, strip, strip, strip, seed=561, grain=3)
    c = BC(0.36, 0.62, 256, hx(dk))
    finish(c, 3, 562, top=1.03, bottom=0.92)
    c.save(f"{P}shadow_leg.png")
    Canvas(FACE_W, FACE_H, 64).save(f"face_{P}shadow_neutral.png")                 # no face: a dark head


# =============================================================================== faces
_BROW = [BLK]


def _brow(c, x, z, ang, w=0.1, t=0.026):
    """faces.brow with a colour of our own (Ötzi's eyebrows are brown, Helmut's grey)."""
    dx, dz = math.cos(math.radians(ang)) * w / 2, math.sin(math.radians(ang)) * w / 2
    c.line([(x - dx, z - dz), (x + dx, z + dz)], _BROW[0], t * 1.15)


F.brow = _brow                       # faces.draw() / brows() look brow() up at call time


def draw_extra(c, expr):
    """Expressions faces.py does not have: alert (wide eyes glancing to the side, brows up and flat, small tight
    mouth: he heard something) and puzzled (one brow up, one down, eyes up to the side, crooked mouth)."""
    if expr == "alert":
        for sx in (-1, 1):
            c.ell(sx * E, 0.04, 0.046, 0.066, WHT, outline=BLK, width=0.008)
            c.ell(sx * E - 0.02, 0.04, 0.022, 0.03, BLK)
            c.ell(sx * E - 0.012, 0.052, 0.008, 0.009, WHT)
        brows(c, 2, z=0.17)
        c.line([(-0.03, -0.075), (0.03, -0.072)], BLK, 0.014)
        return True
    if expr == "puzzled":
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.035, look=(0.008, 0.012))
        F.brow(c, -E, 0.115, -10)
        F.brow(c, E, 0.17, 14)
        c.line([(-0.05, -0.078), (-0.015, -0.07), (0.02, -0.082), (0.05, -0.068)], BLK, 0.013)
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
    if lips and expr in ("neutral", "closed", "worried", "puzzled", "determined"):
        c.ell(0, -0.07, 0.045, 0.02, hx(lips, 200))
    if stache:
        col = hx(stache)
        for sx in (-1, 1):
            c.poly([(0, -0.026), (sx * 0.014, -0.02), (sx * 0.068, -0.03), (sx * 0.09, -0.058),
                    (sx * 0.05, -0.05), (0, -0.04)], col)
    c.save(name)
    _BROW[0] = BLK


def faces():
    for e in OETZI_EXPRS:
        face_png(f"face_{P}oetzi_{e}.png", e, brow_col="#4A2E1A", stache=HAIR, beard=HAIR, cheeks="#D88A64")
    for e in HIKER_EXPRS:
        face_png(f"face_{P}helmut_{e}.png", e, brow_col="#5A5652", stache="#6E6A64", cheeks="#F0A090")
        face_png(f"face_{P}erika_{e}.png", e, brow_col="#6A4426", lashes=True, lips="#C8506A", cheeks="#FF9AB0")
    for e in POL_EXPRS:
        face_png(f"face_{P}polm_{e}.png", e, brow_col="#2A2420", stache="#3A2A1A", cheeks="#F09880")
        face_png(f"face_{P}polp_{e}.png", e, brow_col="#6A4426", cheeks="#F0A890", frk=True)
    for e in RES_EXPRS:
        face_png(f"face_{P}resw_{e}.png", e, brow_col="#3A2A1A", lashes=True, lips="#B8485A", cheeks="#FF9AB0")
        face_png(f"face_{P}resm_{e}.png", e, brow_col="#7A6A5A", stache="#8A7A6A", beard="#8A7A6A",
                 cheeks="#F0A090")
        face_png(f"face_{P}docw_{e}.png", e, brow_col="#8A4A22", lashes=True, lips="#C8506A", frk=True)
        face_png(f"face_{P}docm_{e}.png", e, brow_col="#1E1A18", stache="#2A2420", cheeks="#E8907A")


# =============================================================================== world
def world():
    snow()
    scree()
    trail()
    glacier()
    ice_cliff()
    find_ice()
    meadow()
    road()
    vignette()


def snow():
    """Snow field (12 x 12 m): blue-white, never pure white (#C8D2E2 base), wind ripples with blue shadows, a few
    glints and some blown rock grit."""
    r = random.Random(601)
    c = BC(12.0, 12.0, 1024, hx("#CCD6E6"))
    for _ in range(90):
        x, z = r.uniform(-6, 6), r.uniform(-6, 6)
        L = r.uniform(0.6, 1.6)
        pts = [(x + L * i / 6, z + 0.06 * math.sin(i * 1.3)) for i in range(7)]
        c.line(pts, hx("#AAB8D2", 130), 0.05)
        c.line([(p[0], p[1] + 0.05) for p in pts], hx("#E6EEF8", 150), 0.035)
    for _ in range(140):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.2, 0.6), r.uniform(0.15, 0.35),
              mula(r.choice(["#D6DEEC", "#C0CCE0", "#D2DCEA"]), 1.0, 120))
    for _ in range(60):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), 0.025, 0.025, hx("#7A7468", 150))
    for _ in range(120):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), 0.018, 0.018, hx("#F4F8FF"))
    finish(c, 5, 602, sides=False, top=1.02, bottom=0.97)
    c.save(f"{P}snow.png")


def scree():
    """Scree (12 x 12 m): grey-brown rock fragments, darker gaps, snow left in the hollows."""
    r = random.Random(603)
    c = BC(12.0, 12.0, 1024, hx("#857E72"))
    for _ in range(900):
        x, z = r.uniform(-6, 6), r.uniform(-6, 6)
        s = r.uniform(0.06, 0.22)
        pts = [(x + s * math.cos(a) * r.uniform(0.7, 1.1), z + s * math.sin(a) * r.uniform(0.6, 1.0))
               for a in [k * 2 * math.pi / 5 + r.uniform(-0.3, 0.3) for k in range(5)]]
        c.poly(pts, hx(r.choice(["#968E80", "#7A7468", "#A49C8C", "#6E685E", "#8C8478"])))
    for _ in range(40):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.2, 0.5), r.uniform(0.1, 0.25), hx("#C8D2E2", 200))
    finish(c, 6, 604, sides=False)
    c.save(f"{P}scree.png")


def trail():
    """The trail over the pass (2.4 x 10 m, along the image height): trodden snow and gravel, boot prints, stones,
    snow banks along the edges."""
    r = random.Random(605)
    c = BC(2.4, 10.0, 384, hx("#A69C8C"))
    for _ in range(260):
        c.ell(r.uniform(-1.2, 1.2), r.uniform(-5, 5), r.uniform(0.02, 0.06), r.uniform(0.02, 0.05),
              hx(r.choice(["#8A8274", "#BCB4A6", "#7A7468"])))
    for k in range(26):
        x = (-0.25 if k % 2 else 0.25) + r.uniform(-0.08, 0.08)
        z = -4.8 + k * 0.38
        c.ell(x, z, 0.07, 0.13, hx("#8C8476", 190))
        for j in range(3):
            c.line([(x - 0.05, z - 0.08 + j * 0.06), (x + 0.05, z - 0.08 + j * 0.06)], hx("#746C60", 170), 0.01)
    for sx in (-1, 1):
        for _ in range(50):
            c.ell(sx * 1.12, r.uniform(-5, 5), r.uniform(0.12, 0.3), r.uniform(0.15, 0.35), hx("#CCD6E6"))
    finish(c, 5, 606, sides=False)
    c.save(f"{P}trail.png")


def glacier():
    """Glacier surface (12 x 12 m): blue-white ice, long crevasses (deep blue with a light lip), moraine grit."""
    r = random.Random(607)
    c = BC(12.0, 12.0, 1024, hx("#C2D8EA"))
    for _ in range(80):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.4, 1.2), r.uniform(0.2, 0.5),
              mula(r.choice(["#CCE0EE", "#B4CCE2", "#D2E4F0"]), 1.0, 120))
    for _ in range(9):
        x, z = r.uniform(-5.5, 5.5), r.uniform(-5.5, 5.5)
        L = r.uniform(1.5, 3.5)
        pts = [(x + L * i / 8 - L / 2, z + 0.15 * math.sin(i * 0.9)) for i in range(9)]
        c.line(pts, hx("#3E6A9A"), 0.09)
        c.line([(p[0], p[1] + 0.06) for p in pts], hx("#E8F2FA"), 0.03)
    for _ in range(120):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), 0.03, 0.02, hx("#6E665A", 160))
    finish(c, 5, 608, sides=False, top=1.02, bottom=0.97)
    c.save(f"{P}glacier.png")


def ice_cliff():
    """Glacier front (4 x 4 m, wraps a block): vertical blue and white bands, horizontal layers, a few dark
    stones frozen in."""
    r = random.Random(609)
    c = BC(4.0, 4.0, 512, hx("#A6D0EC"))
    x = -2.0
    while x < 2.0:
        w = r.uniform(0.15, 0.45)
        c.rect(x, 2.0, x + w, -2.0, hx(r.choice(["#BEE0F4", "#8EC4E8", "#D8EEFA", "#A0CCEA"])))
        x += w
    for k in range(9):
        z = -1.8 + k * 0.42 + r.uniform(-0.05, 0.05)
        c.line([(-2.0, z), (2.0, z + r.uniform(-0.1, 0.1))], hx("#7AAED8", 150), 0.03)
    for _ in range(20):
        c.ell(r.uniform(-1.9, 1.9), r.uniform(-1.9, 1.9), 0.04, 0.03, hx("#5A5650"))
    finish(c, 4, 610, sides=False, top=1.05, bottom=0.88)
    c.save(f"{P}icecliff.png")


def find_ice():
    """The ice at the find spot (4 x 3 m): clear blue ice with bubbles and cracks, a darker meltwater rim, a few
    stones. Something brown is frozen in it (the 3D fur hump and the shoe stick out of it)."""
    r = random.Random(611)
    c = BC(4.0, 3.0, 768, hx("#94C2E0"))
    for _ in range(40):
        c.ell(r.uniform(-2, 2), r.uniform(-1.5, 1.5), r.uniform(0.2, 0.6), r.uniform(0.15, 0.4),
              mula(r.choice(["#A8D0EA", "#86B8DA", "#B8DCF0"]), 1.0, 140))
    c.ell(-0.3, 0.1, 0.8, 0.45, hx("#6A5A44", 90))                                  # the brown shape under the ice
    for _ in range(14):
        x, z = r.uniform(-1.8, 1.8), r.uniform(-1.3, 1.3)
        pts = [(x, z)]
        for k in range(4):
            pts.append((pts[-1][0] + r.uniform(-0.25, 0.25), pts[-1][1] + r.uniform(-0.2, 0.2)))
        c.line(pts, hx("#E6F4FC", 200), 0.012)
    for _ in range(90):
        c.ell(r.uniform(-2, 2), r.uniform(-1.5, 1.5), 0.015, 0.015, hx("#F2FAFF", 220))
    c.rect(-2.0, 1.5, 2.0, -1.5, None, outline=hx("#4E7EA6"), width=0.16)
    for _ in range(10):
        c.ell(r.uniform(-1.9, 1.9), r.choice([-1.4, 1.4]), 0.06, 0.05, hx("#6E685E"))
    finish(c, 3, 612, sides=False, top=1.03, bottom=0.97)
    c.save(f"{P}findice.png")


def meadow():
    """Valley meadow (12 x 12 m): fresh green, darker patches, little white, yellow and purple flowers."""
    r = random.Random(613)
    c = BC(12.0, 12.0, 1024, hx("#5CAA3E"))
    for _ in range(200):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.2, 0.7), r.uniform(0.15, 0.45),
              mula(r.choice(["#6ABA48", "#4E9A36", "#72C250", "#58A43C"]), 1.0, 140))
    for _ in range(300):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), 0.035, 0.035,
              hx(r.choice(["#FFFFFF", "#F6D84A", "#B87AD8", "#F2F0E8"])))
    finish(c, 6, 614, sides=False)
    c.save(f"{P}meadow.png")


def road():
    """Valley road (6 x 14 m, along the image height): asphalt, white edge lines, a dashed white centre line."""
    r = random.Random(615)
    c = BC(6.0, 14.0, 512, hx("#575C64"))
    for _ in range(220):
        c.ell(r.uniform(-3, 3), r.uniform(-7, 7), r.uniform(0.05, 0.22), r.uniform(0.05, 0.18),
              mula(r.choice(["#4C5058", "#62666E", "#5A5E66"]), 1.0, 150))
    for sx in (-1, 1):
        c.rect(sx * 2.75, 7, sx * 2.6, -7, hx("#EEEDE6"))
    for k in range(4):
        z = -6.5 + k * 3.6
        c.rect(-0.07, z + 1.5, 0.07, z, hx("#EEEDE6"))
    finish(c, 5, 616, sides=False)
    c.save(f"{P}road.png")


def vignette():
    """The flashback look (camera overlay, 9 x 16): a warm brown, soft vignette and faint film scratches; the
    middle stays fully clear (faces are never tinted)."""
    import numpy as np
    from PIL import Image
    W_, H_ = 540, 960
    yy, xx = np.mgrid[0:H_, 0:W_]
    dx = (xx - W_ / 2) / (W_ / 2)
    dy = (yy - H_ / 2) / (H_ / 2)
    d = np.sqrt((dx * 1.0) ** 2 + (dy * 0.8) ** 2)
    a = np.clip((d - 0.72) / 0.55, 0, 1) ** 1.6 * 150
    im = np.zeros((H_, W_, 4), np.uint8)
    im[..., 0], im[..., 1], im[..., 2] = 74, 46, 22
    im[..., 3] = a.astype(np.uint8)
    r = random.Random(617)
    for _ in range(7):                                                      # faint vertical scratches at the edges
        x = r.choice([r.randint(8, 70), r.randint(W_ - 70, W_ - 8)])
        y0 = r.randint(0, H_ - 300)
        im[y0:y0 + r.randint(120, 300), x, :3] = (210, 190, 150)
        im[y0:y0 + r.randint(120, 300), x, 3] = 70
    Image.fromarray(im, "RGBA").save(f"{OUT}/{P}vignette.png")


# =============================================================================== signs, paper, screens
def signs():
    arrow_board(f"{P}sign_at", "ÖSTERREICH", left=True)
    arrow_board(f"{P}sign_it", "ITALIEN", left=False)
    arrow_board(f"{P}sign_back_l", "", left=True)
    arrow_board(f"{P}sign_back_r", "", left=False)
    small_board(f"{P}sign_joch", ["JOCH", "3210 m"], "#F2F0E6", "#1E1E22", 0.7, 0.36)
    wood_sign(f"{P}hutsign", 2.4, 0.6, ["SCHUTZHÜTTE"], [0.34])
    valley_sign()
    polizei()
    newspaper()
    xray()
    xray_ring()
    thought()
    lab_poster()
    small_board(f"{P}kuehl", ["KÜHLRAUM", "−6 °C"], "#2E5A8A", "#FFFFFF", 0.8, 0.4)
    small_board(f"{P}rontgen", ["RÖNTGEN"], "#B8302A", "#FFFFFF", 1.0, 0.3)
    small_board(f"{P}labdoor", ["LABOR"], "#F2F0E6", "#22305A", 0.7, 0.24)
    crt()
    monitor01()
    finds()


def arrow_board(name, label, left=True, w=1.3, h=0.3):
    """Yellow hiking signpost board shaped like an arrow (transparent outside the arrow), black letters."""
    c = Canvas(w, h, 1024)
    tip = 0.16
    if left:
        pts = [(-w / 2, 0.0), (-w / 2 + tip, h / 2), (w / 2, h / 2), (w / 2, -h / 2), (-w / 2 + tip, -h / 2)]
    else:
        pts = [(w / 2, 0.0), (w / 2 - tip, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2 - tip, -h / 2)]
    c.poly(pts, hx("#F0C232"))
    c.line(pts + [pts[0]], hx("#B88A18"), 0.012)
    if label:
        text(c, (0.07 if left else -0.07), 0.0, label, 0.15, hx("#141418"), maxw=w - tip - 0.14)
    c.save(f"{name}.png")


def small_board(name, lines, bg, fg, w, h):
    c = BC(w, h, 768, hx(bg))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=mul(bg, 0.7), width=0.02)
    n = len(lines)
    sz = h * (0.5 if n == 1 else 0.34)
    for i, t in enumerate(lines):
        z = (n - 1) / 2 * sz * 1.2 - i * sz * 1.2
        text(c, 0, z, t, sz, hx(fg), maxw=w * 0.86)
    c.save(f"{name}.png")


def wood_sign(name, w, h, lines, sizes):
    """Carved wooden sign: brown planks, a darker frame, cream letters with a dark outline."""
    c = BC(w, h, 1024, hx("#7A4E2A"))
    n = max(2, int(h / 0.22))
    for k in range(1, n):
        z = h / 2 - k * h / n
        c.line([(-w / 2, z), (w / 2, z)], hx("#5E3A1E"), 0.012)
    r = random.Random(sum(map(ord, name)))
    for _ in range(30):
        x, z = r.uniform(-w / 2, w / 2), r.uniform(-h / 2, h / 2)
        c.line([(x, z), (x + r.uniform(0.2, 0.6), z + r.uniform(-0.01, 0.01))], hx("#6A4224"), 0.006)
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#4A2C14"), width=0.05)
    tot = sum(sizes) * 1.25
    z = tot / 2
    for t, s in zip(lines, sizes):
        z -= s * 0.62
        text(c, 0, z, t, s, hx("#F2E6C4"), maxw=w * 0.86, stroke=0.01, stroke_col=hx("#3A2210"))
        z -= s * 0.63
    finish(c, 6, sum(map(ord, name)) % 97, sides=False)
    c.save(f"{name}.png")


def valley_sign():
    """The big valley sign 'ÖTZTAL' (3.2 x 1.4 m): dark brown board, a white mountain line, huge cream letters."""
    w, h = 3.2, 1.4
    c = BC(w, h, 1024, hx("#5A3A22"))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#F2E6C4"), width=0.04)
    pts = [(-1.3, 0.36), (-0.9, 0.5), (-0.6, 0.4), (-0.2, 0.6), (0.2, 0.42), (0.5, 0.55), (0.9, 0.4), (1.3, 0.48)]
    c.line(pts, hx("#F2F4F8"), 0.035)
    text(c, 0, -0.12, "ÖTZTAL", 0.62, hx("#F2E6C4"), maxw=w * 0.84, stroke=0.012, stroke_col=hx("#2A1A0E"))
    finish(c, 5, 618, sides=False, top=1.04, bottom=0.94)
    c.save(f"{P}valleysign.png")


def polizei():
    """POLIZEI in plain white letters on transparent (the helicopter's tail boom, both sides)."""
    c = Canvas(2.0, 0.4, 1024)
    text(c, 0, 0, "POLIZEI", 0.3, hx("#FFFFFF"), maxw=1.9)
    c.save(f"{P}polizei.png")


def newspaper():
    """Front page of an invented 1991 daily (0.7 x 0.95 m): masthead ALPEN-ZEITUNG, the date, the huge headline
    ÖTZI, 'Der Mann aus dem Eis', a drawing of the glacier pass with a red X, columns of grey lines."""
    w, h = 0.7, 0.95
    c = BC(w, h, 900, hx("#F2EEE2"))
    text(c, 0, 0.42, "ALPEN-ZEITUNG", 0.06, hx("#1A1A1E"), maxw=0.64)
    c.line([(-0.33, 0.385), (0.33, 0.385)], hx("#1A1A1E"), 0.005)
    text(c, 0, 0.367, "Freitag, 20. September 1991", 0.022, hx("#3A3A40"), maxw=0.6)
    c.line([(-0.33, 0.35), (0.33, 0.35)], hx("#1A1A1E"), 0.003)
    text(c, 0, 0.26, "ÖTZI", 0.16, hx("#B8201E"), maxw=0.62)
    text(c, 0, 0.155, "Der Mann aus dem Eis", 0.05, hx("#1A1A1E"), maxw=0.62)
    c.rect(-0.31, 0.11, 0.31, -0.13, hx("#DCE6F0"))
    c.poly([(-0.31, -0.13), (-0.2, 0.05), (-0.08, -0.03), (0.05, 0.08), (0.18, -0.02), (0.31, 0.04), (0.31, -0.13)],
           hx("#8A8E96"))
    c.poly([(-0.18, 0.03), (-0.2, 0.05), (-0.22, 0.03)], hx("#FFFFFF"))
    c.poly([(0.03, 0.06), (0.05, 0.08), (0.07, 0.06)], hx("#FFFFFF"))
    c.poly([(-0.31, -0.13), (-0.1, -0.06), (0.12, -0.08), (0.31, -0.05), (0.31, -0.13)], hx("#E8F0F8"))
    c.line([(-0.02, -0.06), (0.02, -0.1)], hx("#D8201A"), 0.012)
    c.line([(0.02, -0.06), (-0.02, -0.1)], hx("#D8201A"), 0.012)
    c.rect(-0.31, 0.11, 0.31, -0.13, None, outline=hx("#1A1A1E"), width=0.004)
    r = random.Random(619)
    for col in range(3):
        x0 = -0.31 + col * 0.215
        for k in range(14):
            z = -0.16 - k * 0.022
            c.line([(x0, z), (x0 + r.uniform(0.15, 0.19), z)], hx("#8A8A90"), 0.006)
    finish(c, 3, 620, sides=False, top=1.02, bottom=0.95)
    c.save(f"{P}newspaper.png")


def xray():
    """X-ray film (1.2 x 0.9 m, seen on the lightbox): a cartoon of the blocky body's bones in pale blue on a dark
    blue film (square skull, spine, ribs, collarbones, shoulder blades, upper arms) and, in the left shoulder,
    a small bright stone arrowhead. Mild and toy-like, nothing gory."""
    w, h = 1.2, 0.9
    c = BC(w, h, 1024, hx("#101C30"))
    soft(c, lambda L: L.rect(-0.42, 0.38, 0.42, -0.45, hx("#2A3E5E", 200), r=0.12), blur=0.04)   # body glow
    bone, dim = hx("#C8DCF0"), hx("#8AA6C8")
    c.rect(-0.12, 0.44, 0.12, 0.26, None, r=0.04, outline=bone, width=0.018)                       # skull
    for k in range(8):                                                                             # spine
        c.rect(-0.022, 0.24 - k * 0.075, 0.022, 0.19 - k * 0.075, dim, r=0.008)
    for k in range(6):                                                                             # ribs
        z = 0.12 - k * 0.07
        wd = 0.22 - k * 0.008
        for sx in (-1, 1):
            c.line([(sx * 0.03, z), (sx * wd * 0.65, z + 0.02), (sx * wd, z - 0.035)], bone, 0.012)
    for sx in (-1, 1):
        c.line([(sx * 0.03, 0.2), (sx * 0.26, 0.23)], bone, 0.02)                                 # collarbones
        c.poly([(sx * 0.14, 0.2), (sx * 0.27, 0.19), (sx * 0.2, 0.02)], hx("#6E8CB0"))          # shoulder blades
        c.rect(sx * 0.3 - 0.035, 0.2, sx * 0.3 + 0.035, -0.18, None, r=0.02, outline=bone, width=0.016)   # arms
        c.ell(sx * 0.3, 0.2, 0.05, 0.04, bone)
    pts = [(0.235, 0.15), (0.195, 0.07), (0.275, 0.07)]                                            # arrowhead
    soft(c, lambda L: L.ell(0.235, 0.1, 0.07, 0.07, hx("#FFFFFF", 150)), blur=0.02)
    c.poly(pts, hx("#FFFFFF"))
    c.line([(0.235, 0.07), (0.235, 0.03)], hx("#E8F0FF"), 0.01)
    text(c, -0.5, 0.38, "L", 0.06, hx("#E8F0FF"))
    text(c, 0.44, -0.4, "2001", 0.04, hx("#8AA6C8"))
    c.save(f"{P}xray.png")


def xray_ring():
    """A red marker ring (0.3 x 0.3 m, transparent) that pops around the arrowhead."""
    c = Canvas(0.3, 0.3, 512)
    c.ell(0, 0, 0.13, 0.13, None, outline=hx("#FF2E2E"), width=0.022)
    c.save(f"{P}xray_ring.png")


def thought():
    """Thought bubble (1.6 x 1.2 m, transparent): a cloud with two small bubbles, and inside a cartoon mountaineer
    (red helmet, orange jacket, a rope over the shoulder, an ice axe) slipping on a steep icy slope."""
    w, h = 1.6, 1.2
    c = Canvas(w, h, 1024)
    blob = hx("#F6F8FB")
    edge = hx("#4A5470")
    for x, z, rx, rz in ((0.0, 0.12, 0.62, 0.42), (-0.45, 0.2, 0.3, 0.26), (0.45, 0.22, 0.3, 0.26),
                         (-0.2, 0.42, 0.3, 0.16), (0.22, 0.43, 0.28, 0.15), (0.0, -0.15, 0.4, 0.18)):
        c.ell(x, z, rx + 0.02, rz + 0.02, edge)
    for x, z, rx, rz in ((0.0, 0.12, 0.62, 0.42), (-0.45, 0.2, 0.3, 0.26), (0.45, 0.22, 0.3, 0.26),
                         (-0.2, 0.42, 0.3, 0.16), (0.22, 0.43, 0.28, 0.15), (0.0, -0.15, 0.4, 0.18)):
        c.ell(x, z, rx, rz, blob)
    for x, z, rr in ((-0.42, -0.36, 0.07), (-0.55, -0.5, 0.045)):
        c.ell(x, z, rr + 0.015, rr + 0.015, edge)
        c.ell(x, z, rr, rr, blob)
    c.poly([(-0.5, -0.12), (0.5, 0.3), (0.5, -0.12)], hx("#C8D8EC"))                   # icy slope
    c.line([(-0.5, -0.12), (0.5, 0.3)], hx("#8AB0D8"), 0.012)
    cx, cz = 0.05, 0.16                                                                  # the mountaineer, tilted
    c.rect(cx - 0.07, cz + 0.06, cx + 0.07, cz - 0.1, hx("#F08A2A"))                    # jacket
    c.rect(cx - 0.055, cz + 0.17, cx + 0.055, cz + 0.07, hx("#E8B48A"))                 # head
    c.ell(cx, cz + 0.17, 0.07, 0.04, hx("#D8302A"))                                     # helmet
    c.ell(cx - 0.022, cz + 0.125, 0.009, 0.013, BLK)
    c.ell(cx + 0.022, cz + 0.125, 0.009, 0.013, BLK)
    c.ell(cx, cz + 0.09, 0.012, 0.012, MOUTH)
    c.line([(cx - 0.07, cz + 0.02), (cx - 0.15, cz + 0.12)], hx("#F08A2A"), 0.035)        # arms up, flailing
    c.line([(cx + 0.07, cz + 0.02), (cx + 0.16, cz + 0.1)], hx("#F08A2A"), 0.035)
    c.line([(cx - 0.04, cz - 0.1), (cx - 0.1, cz - 0.2)], hx("#3A4A6A"), 0.04)            # legs sliding
    c.line([(cx + 0.04, cz - 0.1), (cx + 0.12, cz - 0.17)], hx("#3A4A6A"), 0.04)
    c.ell(cx - 0.02, cz - 0.01, 0.06, 0.05, None, outline=hx("#2E6AC8"), width=0.012)    # rope coil
    c.line([(cx + 0.16, cz + 0.1), (cx + 0.24, cz + 0.2)], hx("#6A4A2A"), 0.012)          # ice axe
    c.line([(cx + 0.21, cz + 0.22), (cx + 0.27, cz + 0.17)], hx("#9AA0A8"), 0.016)
    for k in range(3):
        c.line([(cx - 0.22 - k * 0.05, cz - 0.05 + k * 0.05), (cx - 0.3 - k * 0.05, cz - 0.08 + k * 0.05)],
               hx("#4A5470"), 0.01)
    c.save(f"{P}thought.png")


def lab_poster():
    """Lab wall poster (1.2 x 1.6 m): KUPFERZEIT, a drawing of the copper axe, a timeline of ages."""
    w, h = 1.2, 1.6
    c = BC(w, h, 768, hx("#F0E6CC"))
    text(c, 0, 0.66, "KUPFERZEIT", 0.14, hx("#7A3A18"), maxw=1.05)
    c.rect(-0.04, 0.45, 0.04, -0.15, hx("#8A5A30"))
    c.poly([(0.04, 0.42), (0.3, 0.48), (0.3, 0.26), (0.04, 0.32)], hx("#D0782E"))
    c.line([(0.3, 0.48), (0.3, 0.26)], hx("#F0A050"), 0.014)
    c.rect(-0.5, -0.38, 0.5, -0.42, hx("#3A3A40"))
    for k, (t, col) in enumerate((("STEIN", "#8A8A90"), ("KUPFER", "#D0782E"), ("BRONZE", "#B8902E"))):
        x = -0.36 + k * 0.36
        c.ell(x, -0.4, 0.04, 0.04, hx(col))
        text(c, x, -0.5, t, 0.055, hx("#2A2A30"), maxw=0.32)
    finish(c, 4, 622, sides=False, top=1.02, bottom=0.95)
    c.save(f"{P}poster.png")


def crt():
    """1991 computer screen (0.4 x 0.3 m, green text on black): PROBE, a bar chart, a blinking cursor."""
    c = BC(0.4, 0.3, 512, hx("#0C1A10"))
    g = hx("#5AF07A")
    text(c, -0.12, 0.11, "PROBE 1991", 0.028, g, anchor="lm")
    for k, hh in enumerate((0.05, 0.09, 0.14, 0.07, 0.11)):
        c.rect(-0.14 + k * 0.06, -0.11, -0.1 + k * 0.06, -0.11 + hh, g)
    c.rect(0.12, -0.1, 0.14, -0.12, g)
    c.save(f"{P}crt.png")


def monitor01():
    """2001 monitor (0.5 x 0.36 m): blue screen with a small X-ray preview and AUFNAHME OK."""
    c = BC(0.5, 0.36, 512, hx("#1E4A8A"))
    c.rect(-0.2, 0.14, 0.04, -0.12, hx("#101C30"))
    c.rect(-0.12, 0.08, -0.04, -0.06, None, outline=hx("#C8DCF0"), width=0.006)
    text(c, 0.13, 0.05, "AUFNAHME", 0.03, hx("#FFFFFF"), maxw=0.18)
    text(c, 0.13, -0.01, "OK", 0.05, hx("#7AF0A0"), maxw=0.18)
    c.save(f"{P}monitor.png")


def finds():
    """The finds laid out flat on the lab table (transparent decals): the striped fur coat (0.9 x 1.0 m), the
    grass cape (0.9 x 0.8 m), the leather leggings (0.6 x 0.9 m)."""
    c = Canvas(0.9, 1.0, 768)
    body = [(-0.3, 0.42), (-0.12, 0.46), (0.12, 0.46), (0.3, 0.42), (0.44, 0.2), (0.32, 0.12), (0.28, -0.46),
            (-0.28, -0.46), (-0.32, 0.12), (-0.44, 0.2)]
    c.poly(body, hx(FUR_D))
    x, k = -0.44, 0
    while x < 0.44:                                                                 # strips (clipped by the shape)
        if k % 2:
            c.rect(x, 0.45, x + 0.06, -0.45, hx(FUR_L))
        _fur_strokes(c, x + 0.004, x + 0.056, 0.45, -0.45, mul(FUR_L if k % 2 else FUR_D, 0.8 if k % 2 else 1.3),
                     700 + k, n=40)
        x += 0.06
        k += 1
    mask = Canvas(0.9, 1.0, 768)
    mask.poly(body, (255, 255, 255, 255))
    import numpy as np
    from PIL import Image
    a, m = np.array(c.im), np.array(mask.im)
    a[..., 3] = np.minimum(a[..., 3], m[..., 3])
    c.im = Image.fromarray(a)
    from PIL import ImageDraw
    c.d = ImageDraw.Draw(c.im, "RGBA")
    c.line(body + [body[0]], hx("#3A2414"), 0.012)
    c.save(f"{P}item_coat.png")
    r = random.Random(623)
    c = Canvas(0.9, 0.8, 768)
    for _ in range(420):
        x = r.uniform(-0.4, 0.4)
        top = 0.33 - abs(x) * 0.25
        c.line([(x, top), (x + r.uniform(-0.04, 0.04), -0.36 + r.uniform(0, 0.06))],
               hx(r.choice(["#C8B060", "#A8903E", "#D8C478", "#8A7A3A"])), 0.008)
    c.line([(-0.4, 0.24), (0.0, 0.33), (0.4, 0.24)], hx("#6A5A2A"), 0.02)              # the cord at the top
    c.save(f"{P}item_cape.png")
    c = Canvas(0.6, 0.9, 512)
    for sx in (-1, 1):
        c.rect(sx * 0.14 - 0.1, 0.42, sx * 0.14 + 0.1, -0.42, hx(LEGGING), r=0.03)
        stitch(c, [(sx * 0.14, 0.4), (sx * 0.14, -0.4)], hx("#E8D8B0"), dash=0.025, w=0.006)
        for z in (-0.2, -0.3):
            c.line([(sx * 0.14 - 0.1, z), (sx * 0.14 + 0.1, z - 0.02)], hx("#4A2E18"), 0.014)
    c.save(f"{P}item_legs.png")


GROUPS = {"outfits": [oetzi, hikers, police, lab, scrubs, shadow], "faces": [faces], "world": [world],
          "signs": [signs]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
