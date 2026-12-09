"""Textures of the EMU WAR world (prefix em_): Major Meredith, the two soldiers, the farmers, the government
official, the newsboy, the emus' faces, wheat fields (sides, tops, trampled patches, stubble), red dirt tracks,
dry paddock, the newspaper with its headline, the wall map, the farm gate sign, the chalk score board, the
calendar pages, the telegram and the thought bubble.
Used by tools/blender/lib/emu_war.py and emu_people.py (video videos/02-emu).

    python3 tools/textures/make_textures_emu.py                # everything
    python3 tools/textures/make_textures_emu.py faces          # only some groups: outfits faces world signs

No brands, no real newspaper names, no real army badges (a plain brass disc stands for the hat badge).
"""
import math
import random
import sys
import time

from toolkit import (BC, Canvas, hx, mul, mula, finish, folds, buttons, text, body_parts, check_big, stitch,
                     OUT)
from faces import faceset, BLK, WHT

P = "em_"
KHAKI = "#A08C5C"                    # 1930s Australian service dress (olive-brown khaki)
KHAKI_D = "#7A6A44"
BRASS = "#D8B048"
LEATHER = "#7A4A26"
WHITE = "#F1ECE0"
# expressions per character (emu_people.py uses the same lists: keep them identical)
MAJOR_EXPRS = ["neutral", "proud", "determined", "shock", "sad", "worried", "angry", "closed", "deadpan", "smile"]
SOLD_EXPRS = ["neutral", "determined", "shock", "worried", "sad", "closed", "smile", "scared"]
FARM_EXPRS = ["neutral", "smile", "worried", "shock", "sad", "angry", "laugh", "closed", "scared"]
OFF_EXPRS = ["neutral", "determined", "talk", "angry", "laugh", "closed", "smile"]
BOY_EXPRS = ["neutral", "excited", "talk", "laugh", "smile", "closed"]
EMU_EXPRS = ["calm", "cheeky", "surprised", "happy", "wink", "closed", "proud", "determined"]


# =============================================================================== soldiers and the Major
def _pocket(c, x, z, w, h, col, flap=True):
    """Patch pocket with a pointed flap and a brass button."""
    c.rect(x - w / 2, z + h / 2, x + w / 2, z - h / 2, mul(col, 0.94), r=0.008)
    c.rect(x - w / 2, z + h / 2, x + w / 2, z - h / 2, None, r=0.008, outline=mul(col, 0.7), width=0.005)
    if flap:
        c.poly([(x - w / 2 - 0.005, z + h / 2 + 0.01), (x + w / 2 + 0.005, z + h / 2 + 0.01),
                (x + w / 2 + 0.005, z + h / 2 - 0.035), (x, z + h / 2 - 0.055),
                (x - w / 2 - 0.005, z + h / 2 - 0.035)], mul(col, 0.88))
        buttons(c, x, [z + h / 2 - 0.035], col=BRASS, r=0.011, hole=False)


def major():
    """Service dress of an Australian major, 1932: khaki tunic with four patch pockets, brass buttons, red
    collar patches and a row of ribbons, brown Sam Browne belt (waist belt + strap over the right shoulder);
    khaki riding breeches, brown leather leggings and boots."""
    def front(c, w):
        c.rect(-0.03, 0.37, 0.03, -0.37, mul(KHAKI, 0.92))                             # front opening
        buttons(c, 0.0, [0.25, 0.13, 0.01, -0.12, -0.26], col=BRASS, r=0.014)
        for sx in (-1, 1):
            _pocket(c, sx * 0.17, 0.17, 0.15, 0.14, KHAKI)
            _pocket(c, sx * 0.2, -0.24, 0.2, 0.18, KHAKI)
            c.poly([(sx * 0.03, 0.37), (sx * 0.16, 0.37), (sx * 0.06, 0.27)], mul(KHAKI, 1.08))    # lapel
            c.rect(sx * 0.07, 0.36, sx * 0.13, 0.31, hx("#C8302A"), r=0.006)                  # collar patches
        for k, col in enumerate(("#C8302A", "#2E5AA8", "#E8C848", "#3A8A4A")):             # ribbon bar
            c.rect(-0.25 + k * 0.035, 0.3, -0.22 + k * 0.035, 0.27, hx(col))
        c.rect(-0.37, -0.08, 0.37, -0.14, hx(LEATHER))                                     # Sam Browne belt
        c.rect(-0.035, -0.07, 0.035, -0.15, hx(BRASS), r=0.006)
        c.line([(-0.28, 0.37), (0.22, -0.1)], hx(LEATHER), 0.045)                          # cross strap
        c.ell(-0.12, 0.22, 0.012, 0.012, hx(BRASS))
        folds(c, [[(-0.3, 0.05), (-0.26, -0.34)], [(0.3, 0.02), (0.27, -0.34)]], col=(0, 0, 0, 45))

    def back(c, w):
        c.rect(-0.37, -0.08, 0.37, -0.14, hx(LEATHER))
        c.line([(-0.25, 0.37), (0.28, -0.1)], hx(LEATHER), 0.045)
        c.line([(0, -0.14), (0, -0.37)], mul(KHAKI, 0.75), 0.01)                           # vent
        folds(c, [[(-0.2, 0.2), (-0.12, -0.35)], [(0.22, 0.18), (0.14, -0.35)]], col=(0, 0, 0, 45))

    def side(c, w):
        c.rect(-w / 2, -0.08, w / 2, -0.14, hx(LEATHER))
        c.line([(0, 0.37), (0, -0.37)], mul(KHAKI, 0.8), 0.008)

    def sleeve(c, w):
        c.rect(-w / 2, 0.37, w / 2, 0.29, mul(KHAKI, 0.9))                                 # shoulder strap
        c.ell(0, 0.33, 0.02, 0.02, hx(BRASS))
        c.rect(-w / 2, -0.25, w / 2, -0.3, mul(KHAKI, 0.85))                               # cuff band
        c.line([(-w / 2, -0.275), (w / 2, -0.275)], hx("#C8A050"), 0.006)
        folds(c, [[(-0.1, 0.1), (0.08, 0.06)], [(-0.08, -0.08), (0.1, -0.12)]], col=(0, 0, 0, 40))

    body_parts(f"{P}major", KHAKI, front, back, side, sleeve, seed=501)
    _leg_boots(f"{P}major", KHAKI, LEATHER, breeches=True, seed=502)


def soldier():
    """Private soldier: khaki tunic, pale webbing belt with ammunition pouches and braces, puttees and boots."""
    web = "#C8B88A"

    def front(c, w):
        buttons(c, 0.0, [0.27, 0.15, 0.03, -0.09], col=BRASS, r=0.013)
        for sx in (-1, 1):
            _pocket(c, sx * 0.17, 0.17, 0.14, 0.13, KHAKI)
            c.rect(sx * 0.13, 0.37, sx * 0.19, -0.13, hx(web))                             # webbing braces
            for k in range(2):                                                          # pouches
                c.rect(sx * (0.12 + k * 0.12), -0.13, sx * (0.22 + k * 0.12), -0.24, mul(web, 0.92), r=0.01)
                c.line([(sx * (0.12 + k * 0.12), -0.15), (sx * (0.22 + k * 0.12), -0.15)], mul(web, 0.7), 0.006)
        c.rect(-0.37, -0.12, 0.37, -0.17, hx(web))                                          # webbing belt
        c.rect(-0.04, -0.11, 0.04, -0.18, hx(BRASS), r=0.008)
        folds(c, [[(-0.3, 0.05), (-0.26, -0.34)], [(0.3, 0.02), (0.27, -0.34)]], col=(0, 0, 0, 45))

    def back(c, w):
        c.line([(-0.19, 0.37), (0.19, -0.12)], hx(web), 0.05)
        c.line([(0.19, 0.37), (-0.19, -0.12)], hx(web), 0.05)
        c.rect(-0.37, -0.12, 0.37, -0.17, hx(web))
        c.rect(-0.12, 0.2, 0.12, -0.02, mul(KHAKI_D, 1.0), r=0.02)                           # small pack
        folds(c, [[(-0.2, -0.2), (-0.12, -0.35)], [(0.22, -0.2), (0.14, -0.35)]], col=(0, 0, 0, 45))

    def side(c, w):
        c.rect(-w / 2, -0.12, w / 2, -0.17, hx(web))
        c.rect(-0.08, -0.17, 0.08, -0.3, mul(web, 0.9), r=0.01)                            # bayonet frog

    def sleeve(c, w):
        c.rect(-w / 2, 0.37, w / 2, 0.29, mul(KHAKI, 0.9))
        c.ell(0, 0.33, 0.02, 0.02, hx(BRASS))
        c.rect(-w / 2, -0.25, w / 2, -0.3, mul(KHAKI, 0.85))

    body_parts(f"{P}sold", KHAKI, front, back, side, sleeve, seed=511)
    _leg_boots(f"{P}sold", KHAKI, "#8A7A54", puttees=True, seed=512)


def _leg_boots(name, col, low, breeches=False, puttees=False, seed=1):
    """Leg image: trousers or breeches above the knee, leather leggings or wound puttees below, boots."""
    c = BC(0.36, 0.62, 420, hx(col))
    c.line([(0.0, 0.31), (0.0, 0.02)], mul(col, 0.78), 0.008)
    if breeches:
        c.ell(0.13, 0.12, 0.08, 0.1, mul(col, 1.06))
        c.rect(-0.18, 0.02, 0.18, -0.31, hx(low))                                          # leather legging
        c.line([(-0.18, 0.0), (0.18, 0.0)], mul(low, 0.65), 0.01)
        for z in (-0.06, -0.16):
            c.rect(-0.18, z, 0.18, z - 0.025, mul(low, 0.72))                              # straps
            c.rect(0.06, z + 0.005, 0.1, z - 0.03, hx(BRASS))
        folds(c, [[(-0.12, -0.2), (0.12, -0.25)]], col=(255, 255, 255, 40))
    if puttees:
        c.rect(-0.18, 0.0, 0.18, -0.31, hx(low))
        z = 0.0
        while z > -0.31:                                                                    # wound strips
            c.line([(-0.18, z), (0.18, z - 0.035)], mul(low, 0.75), 0.008)
            z -= 0.04
    c.rect(-0.18, -0.26, 0.18, -0.31, hx("#3A2416"))                                       # boot tops
    folds(c, [[(-0.12, 0.2), (0.1, 0.16)]], col=(0, 0, 0, 50))
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


# =============================================================================== civilians
def farmers():
    """Three wheat farmers: blue check shirt + brown braces; cream shirt with rolled sleeves + red braces;
    the old farmer's grey waistcoat over a striped shirt."""
    def braces(c, col, back=False):
        for sx in (-1, 1):
            if back:
                c.line([(sx * 0.15, 0.37), (0.0, 0.0)], hx(col), 0.04)
                c.line([(0.0, 0.0), (sx * 0.12, -0.37)], hx(col), 0.04)
            else:
                c.rect(sx * 0.12, 0.37, sx * 0.17, -0.37, hx(col))
                c.rect(sx * 0.115, -0.3, sx * 0.175, -0.34, hx(BRASS), r=0.006)

    # 1: blue check shirt
    blue = "#4A78B8"

    def f1_front(c, w):
        check_big(c, w, 0.74, blue, "#24406E", step=0.12)
        c.poly([(-0.1, 0.37), (0.0, 0.29), (0.1, 0.37)], hx("#F0E8D8"))                     # open collar (vest)
        buttons(c, 0.0, [0.22, 0.1, -0.02, -0.14], col="#F2ECDC", r=0.011)
        braces(c, "#6A3E1E")
        c.rect(-0.37, -0.31, 0.37, -0.37, hx("#5A4A3A"))                                    # trousers top

    def f1_back(c, w):
        check_big(c, w, 0.74, blue, "#24406E", step=0.12)
        braces(c, "#6A3E1E", back=True)
        c.rect(-0.37, -0.31, 0.37, -0.37, hx("#5A4A3A"))

    def f1_side(c, w):
        check_big(c, w, 0.74, blue, "#24406E", step=0.12)

    def f1_sleeve(c, w):
        check_big(c, w, 0.74, blue, "#24406E", step=0.12)
        c.rect(-w / 2, -0.26, w / 2, -0.32, mul(blue, 0.8))

    body_parts(f"{P}farm1", blue, f1_front, f1_back, f1_side, f1_sleeve, seed=521)
    _trousers(f"{P}farm1", "#5A4A3A", seed=522)

    # 2: cream shirt, sleeves rolled to the elbow (the sleeve image shows skin below), red braces
    cream = "#EAE0C8"

    def f2_front(c, w):
        c.rect(-0.03, 0.37, 0.03, -0.37, mul(cream, 0.94))
        buttons(c, 0.0, [0.25, 0.12, -0.01, -0.14], col="#D8D0C0", r=0.011)
        c.rect(-0.1, 0.37, 0.1, 0.33, mul(cream, 0.9))
        braces(c, "#B8302A")
        c.rect(-0.37, -0.31, 0.37, -0.37, hx("#2E4A78"))
        folds(c, [[(-0.3, 0.1), (-0.25, -0.3)], [(0.3, 0.05), (0.26, -0.3)]], col=(0, 0, 0, 50))

    def f2_back(c, w):
        braces(c, "#B8302A", back=True)
        c.rect(-0.37, -0.31, 0.37, -0.37, hx("#2E4A78"))
        folds(c, [[(-0.2, 0.2), (-0.1, -0.3)]], col=(0, 0, 0, 45))

    def f2_sleeve(c, w):
        c.rect(-w / 2, -0.02, w / 2, -0.37, hx("#E0A880"))                                  # forearm skin
        c.rect(-w / 2, 0.04, w / 2, -0.03, mul(cream, 0.88))                                # rolled cuff
        c.line([(-w / 2, 0.005), (w / 2, 0.005)], mul(cream, 0.7), 0.006)

    body_parts(f"{P}farm2", cream, f2_front, f2_back, None, f2_sleeve, seed=531)
    _trousers(f"{P}farm2", "#2E4A78", denim=True, seed=532)

    # 3: old farmer, grey waistcoat over a pale striped shirt
    shirt, vest = "#DCE4EC", "#6A6A70"

    def stripes_v(c, w):
        x = -w / 2
        while x < w / 2:
            c.line([(x, 0.37), (x, -0.37)], hx("#8AA0C8"), 0.007)
            x += 0.045

    def f3_front(c, w):
        stripes_v(c, w)
        for sx in (-1, 1):
            c.poly([(sx * 0.05, 0.3), (sx * 0.3, 0.37), (sx * 0.3, -0.37), (sx * 0.02, -0.37), (sx * 0.02, 0.18)],
                   hx(vest))
            c.rect(sx * 0.1, -0.08, sx * 0.22, -0.12, mul(vest, 0.8))                       # welt pockets
        buttons(c, 0.035, [0.12, 0.02, -0.08, -0.18, -0.28], col="#2A2A2E", r=0.011, hole=False)
        c.line([(0.035, -0.06), (0.16, -0.1)], hx(BRASS), 0.006)                            # watch chain
        c.rect(-0.37, -0.33, 0.37, -0.37, hx("#4A4A50"))

    def f3_back(c, w):
        stripes_v(c, w)
        c.rect(-0.3, 0.37, 0.3, -0.37, mul(vest, 0.9))
        c.rect(-0.2, -0.1, 0.2, -0.14, mul(vest, 0.7))

    def f3_side(c, w):
        stripes_v(c, w)
        c.rect(-w / 2, 0.2, w / 2, -0.37, hx(vest))

    def f3_sleeve(c, w):
        stripes_v(c, w)
        c.rect(-w / 2, -0.27, w / 2, -0.32, hx("#C8D0DC"))

    body_parts(f"{P}farm3", shirt, f3_front, f3_back, f3_side, f3_sleeve, seed=541)
    _trousers(f"{P}farm3", "#4A4A50", seed=542)


def _trousers(name, col, denim=False, seed=1):
    c = BC(0.36, 0.62, 420, hx(col))
    c.line([(0.0, 0.31), (0.0, -0.31)], mul(col, 0.78), 0.008)
    if denim:
        stitch(c, [(-0.165, 0.31), (-0.165, -0.31)], hx("#E6A84A"), w=0.004)
    c.rect(-0.18, -0.24, 0.18, -0.31, mul(col, 0.85))                                       # turned-up hem
    c.rect(-0.18, -0.275, 0.18, -0.31, hx("#3A2A1E"))                                       # boots
    folds(c, [[(-0.12, -0.12), (0.1, -0.16)], [(-0.14, 0.12), (0.08, 0.1)]], col=(0, 0, 0, 50))
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


def official():
    """Government official in the capital: navy suit, white shirt, red tie, white pocket square."""
    navy = "#26304A"

    def front(c, w):
        c.poly([(-0.12, 0.37), (0.12, 0.37), (0.0, 0.05)], hx("#F4F2EC"))                    # shirt
        c.poly([(-0.025, 0.33), (0.025, 0.33), (0.035, 0.12), (0.0, 0.07), (-0.035, 0.12)], hx("#B8302A"))  # tie
        for sx in (-1, 1):
            c.poly([(sx * 0.12, 0.37), (sx * 0.2, 0.37), (sx * 0.02, 0.0), (sx * 0.0, 0.04)], mul(navy, 1.25))
        buttons(c, 0.0, [-0.06, -0.18], col="#14161E", r=0.013, hole=False)
        c.rect(0.14, 0.2, 0.26, 0.18, mul(navy, 0.8))
        c.poly([(0.16, 0.2), (0.19, 0.24), (0.22, 0.2)], hx("#F4F2EC"))                       # pocket square
        for sx in (-1, 1):
            c.rect(sx * 0.14, -0.14, sx * 0.28, -0.17, mul(navy, 0.8))
        folds(c, [[(-0.3, 0.1), (-0.25, -0.3)], [(0.3, 0.05), (0.26, -0.3)]], col=(0, 0, 0, 60))

    def back(c, w):
        c.line([(0, 0.0), (0, -0.37)], mul(navy, 0.7), 0.01)

    def sleeve(c, w):
        c.rect(-w / 2, -0.3, w / 2, -0.37, hx("#F4F2EC"))                                   # shirt cuff
        buttons(c, 0.1, [-0.24], col="#14161E", r=0.01, hole=False)

    body_parts(f"{P}off", navy, front, back, None, sleeve, seed=551)
    _trousers(f"{P}off", navy, seed=552)


def newsboy():
    """Newsboy: cream shirt, brown waistcoat, canvas paper bag strap, brown shorts, long grey socks."""
    cream, vest = "#ECE2CC", "#7A5232"

    def front(c, w):
        for sx in (-1, 1):
            c.poly([(sx * 0.06, 0.3), (sx * 0.3, 0.37), (sx * 0.3, -0.37), (sx * 0.02, -0.37), (sx * 0.02, 0.2)],
                   hx(vest))
        buttons(c, 0.035, [0.1, -0.02, -0.14], col="#2A2A2E", r=0.011, hole=False)
        c.line([(-0.3, 0.37), (0.3, -0.3)], hx("#D8C89A"), 0.05)                            # bag strap
        c.rect(-0.37, -0.31, 0.37, -0.37, hx("#6A4A2E"))

    def back(c, w):
        c.rect(-0.3, 0.37, 0.3, -0.37, hx(vest))
        c.line([(0.3, 0.37), (-0.3, -0.3)], hx("#D8C89A"), 0.05)

    def sleeve(c, w):
        c.rect(-w / 2, -0.27, w / 2, -0.32, mul(cream, 0.88))

    body_parts(f"{P}boy", cream, front, back, None, sleeve, seed=561)
    c = BC(0.36, 0.62, 420, hx("#6A4A2E"))                                                   # shorts + socks
    c.rect(-0.18, 0.06, 0.18, -0.31, hx("#E8B48A"))
    c.rect(-0.18, -0.02, 0.18, -0.26, hx("#8A8A90"))
    c.rect(-0.18, -0.02, 0.18, -0.05, hx("#6A6A72"))
    c.rect(-0.18, -0.26, 0.18, -0.31, hx("#3A2A1E"))
    finish(c, 5, 563, top=1.05, bottom=0.9)
    c.save(f"{P}boy_leg.png")


# =============================================================================== faces
def faces():
    faceset("em_major", MAJOR_EXPRS, stache="#8A7A66")
    faceset("em_solda", SOLD_EXPRS, stache="#4A3020")
    faceset("em_soldb", SOLD_EXPRS, frk=True)
    faceset("em_farm", FARM_EXPRS, cheeks="#F09080")
    faceset("em_farmold", FARM_EXPRS, stache="#E8E4DC", cheeks="#F09080")
    faceset("em_off", OFF_EXPRS)
    faceset("em_boy", BOY_EXPRS, frk=True)
    emu_faces()


def emu_faces():
    """Emu face decals (0.3 x 0.24 m on the front of the small head, the beak sits below them): huge eyes with
    long lashes and a glint, expressive brows. calm | cheeky | surprised | happy | wink | closed | proud |
    determined."""
    def eye(c, x, z, k=1.0, look=(0.0, 0.0)):
        c.ell(x, z, 0.06 * k, 0.07 * k, WHT)
        c.ell(x + look[0], z - 0.005 + look[1], 0.038 * k, 0.05 * k, hx("#4A2A16"))           # brown iris
        c.ell(x + look[0], z - 0.005 + look[1], 0.022 * k, 0.03 * k, BLK)
        c.ell(x + look[0] + 0.012, z + 0.018 + look[1], 0.01 * k, 0.012 * k, WHT)
        c.ell(x, z, 0.06 * k, 0.07 * k, None, outline=BLK, width=0.007)
        for j in range(3):                                                                     # lashes
            sx = 1 if x > 0 else -1
            c.line([(x + sx * (0.02 + j * 0.018), z + 0.06 * k), (x + sx * (0.035 + j * 0.024), z + 0.085 * k)],
                   BLK, 0.007)

    def brow(x, z, ang, c, w=0.07):
        dx, dz = math.cos(math.radians(ang)) * w / 2, math.sin(math.radians(ang)) * w / 2
        c.line([(x - dx, z - dz), (x + dx, z + dz)], hx("#2A1E16"), 0.016)

    def arc_eye(c, x, z, up=True):
        pts = c.arc_pts(x, z - (0.0 if up else 0.03), 0.05, 0.035, 20 if up else 200, 160 if up else 340)
        c.line(pts, BLK, 0.014)

    E2 = 0.075
    for e in EMU_EXPRS:
        c = Canvas(0.3, 0.24, 512)
        if e == "calm":
            for sx in (-1, 1):
                eye(c, sx * E2, 0.0)
                c.rect(sx * E2 - 0.065, 0.075, sx * E2 + 0.065, 0.03, hx("#5A5048"))               # sleepy lids
                c.line([(sx * E2 - 0.06, 0.03), (sx * E2 + 0.06, 0.03)], BLK, 0.008)
        elif e == "cheeky":
            eye(c, -E2, 0.0, look=(0.01, 0.0))
            eye(c, E2, 0.0, k=1.08, look=(0.01, 0.0))
            c.rect(-E2 - 0.065, 0.075, -E2 + 0.065, 0.025, hx("#5A5048"))
            c.line([(-E2 - 0.06, 0.025), (-E2 + 0.06, 0.025)], BLK, 0.008)
            brow(-E2, 0.085, -8, c)
            brow(E2, 0.105, 16, c)
        elif e == "surprised":
            for sx in (-1, 1):
                c.ell(sx * E2, 0.005, 0.068, 0.08, WHT, outline=BLK, width=0.008)
                c.ell(sx * E2, 0.0, 0.018, 0.022, BLK)
                brow(sx * E2, 0.105, sx * -10, c)
        elif e == "happy":
            for sx in (-1, 1):
                arc_eye(c, sx * E2, 0.0)
                c.ell(sx * 0.12, -0.06, 0.03, 0.016, hx("#FF7A8A", 140))
        elif e == "wink":
            eye(c, -E2, 0.0)
            arc_eye(c, E2, 0.0)
            brow(-E2, 0.095, -6, c)
            brow(E2, 0.06, 8, c)
            c.ell(0.12, -0.06, 0.03, 0.016, hx("#FF7A8A", 140))
        elif e == "closed":
            for sx in (-1, 1):
                arc_eye(c, sx * E2, 0.02, up=False)
        elif e == "proud":
            for sx in (-1, 1):
                eye(c, sx * E2, 0.0, k=0.95, look=(0.0, 0.006))
                c.rect(sx * E2 - 0.065, 0.075, sx * E2 + 0.065, 0.015, hx("#5A5048"))
                c.line([(sx * E2 - 0.06, 0.015), (sx * E2 + 0.06, 0.015)], BLK, 0.008)
                brow(sx * E2, 0.1, sx * 12, c)
                c.ell(sx * 0.12, -0.06, 0.03, 0.016, hx("#FF7A8A", 140))
        elif e == "determined":
            for sx in (-1, 1):
                eye(c, sx * E2, -0.005, k=0.92, look=(0.0, 0.0))
                brow(sx * E2, 0.07, sx * -22, c, w=0.08)
        c.save(f"{P}emu_{e}.png")


# =============================================================================== world
def world():
    wheat_side()
    wheat_top()
    trampled()
    stubble()
    track()
    paddock()
    bark()


EARS = ["#F2CF64", "#E8BE4A", "#D8A838", "#F6DC80"]


def wheat_side():
    """Side of a wheat block (3 x 1 m): golden stalks with ears and awns on top, darker at the foot."""
    r = random.Random(21)
    c = BC(3.0, 1.0, 1024, hx("#C89A3A"))
    for _ in range(420):                                                                       # stalks
        x = r.uniform(-1.5, 1.5)
        c.line([(x, -0.5), (x + r.uniform(-0.03, 0.03), r.uniform(0.25, 0.4))], mula("#D8B050", r.uniform(0.8, 1.1)),
               0.008)
    for _ in range(520):                                                                       # ears
        x, z = r.uniform(-1.5, 1.5), r.uniform(0.28, 0.46)
        col = r.choice(EARS)
        c.ell(x, z, 0.018, 0.05, hx(col))
        c.line([(x, z + 0.04), (x + r.uniform(-0.02, 0.02), z + 0.1)], mula(col, 0.85), 0.004)
    c.rect(-1.5, -0.38, 1.5, -0.5, mula("#7A5A24", 1.0, 120))
    finish(c, 5, 22, top=1.08, bottom=0.78, sides=False)
    c.save(f"{P}wheat_side.png")


def wheat_top():
    """Top of a wheat block (3 x 3 m seen from above): crowded ears in loose rows."""
    r = random.Random(23)
    c = BC(3.0, 3.0, 1024, hx("#D6AC42"))
    for k in range(12):                                                                        # faint rows
        z = -1.5 + k * 0.25
        c.rect(-1.5, z + 0.03, 1.5, z - 0.03, mula("#B88E30", 1.0, 90))
    for _ in range(2600):
        x, z = r.uniform(-1.55, 1.55), r.uniform(-1.55, 1.55)
        a = r.uniform(0, math.pi)
        L = r.uniform(0.04, 0.07)
        col = r.choice(EARS)
        c.line([(x - math.cos(a) * L, z - math.sin(a) * L), (x + math.cos(a) * L, z + math.sin(a) * L)], hx(col),
               0.022)
    finish(c, 6, 24, sides=False, top=1.0, bottom=0.96)
    c.save(f"{P}wheat_top.png")


def trampled():
    """A patch the emus flattened (3 x 3 m): stalks lying every way, bare red soil, three-toed emu footprints."""
    r = random.Random(25)
    c = BC(3.0, 3.0, 1024, hx("#A8603C"))
    for _ in range(700):
        x, z = r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5)
        a = r.uniform(0, math.pi)
        L = r.uniform(0.15, 0.4)
        c.line([(x, z), (x + math.cos(a) * L, z + math.sin(a) * L)], hx(r.choice(["#D8B050", "#C8A040", "#E8C868"])),
               0.014)
    for _ in range(18):                                                                        # footprints
        x, z = r.uniform(-1.3, 1.3), r.uniform(-1.3, 1.3)
        a = r.uniform(0, 2 * math.pi)
        for da in (-0.45, 0.0, 0.45):
            c.line([(x, z), (x + math.cos(a + da) * 0.14, z + math.sin(a + da) * 0.14)], hx("#6A3420"), 0.025)
    finish(c, 6, 26, sides=False, top=1.0, bottom=0.96)
    c.save(f"{P}trampled.png")


def stubble():
    """Harvested paddock (3 x 3 m): short golden stubble in rows on dry soil."""
    r = random.Random(27)
    c = BC(3.0, 3.0, 768, hx("#B8904A"))
    for k in range(15):
        z = -1.5 + k * 0.2
        x = -1.5
        while x < 1.5:
            c.ell(x + r.uniform(-0.02, 0.02), z + r.uniform(-0.02, 0.02), 0.015, 0.015, hx(r.choice(EARS)))
            x += r.uniform(0.04, 0.08)
    finish(c, 6, 28, sides=False, top=1.0, bottom=0.96)
    c.save(f"{P}stubble.png")


def track():
    """Red dirt track (4 x 12 m, runs along the image height): two wheel ruts, a dry grass strip, pebbles."""
    r = random.Random(29)
    c = BC(4.0, 12.0, 512, hx("#B85E3A"))
    for sx in (-1, 1):
        c.rect(sx * 0.75, 6, sx * 1.1, -6, hx("#9A4A2C"))
    c.rect(-0.25, 6, 0.25, -6, hx("#B8A060"))
    for _ in range(500):
        c.ell(r.uniform(-2, 2), r.uniform(-6, 6), r.uniform(0.01, 0.04), r.uniform(0.01, 0.03),
              mula("#7A3A22", 1.0, 170))
    for sx in (-1, 1):
        for _ in range(70):
            c.ell(sx * 2.0, r.uniform(-6, 6), r.uniform(0.1, 0.35), r.uniform(0.1, 0.3), hx("#C8B070"))
    finish(c, 5, 30, sides=False)
    c.save(f"{P}track.png")


def paddock():
    """Dry paddock grass (12 x 12 m): straw-yellow and olive patches, red soil showing through."""
    r = random.Random(31)
    c = BC(12.0, 12.0, 1024, hx("#C8B070"))
    for _ in range(160):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.2, 0.8), r.uniform(0.15, 0.5),
              mula(r.choice(["#A8A060", "#D8C080", "#B89058"]), 1.0, 130))
    for _ in range(60):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.1, 0.3), r.uniform(0.08, 0.2), mula("#B85E3A", 1.0, 120))
    finish(c, 6, 32, sides=False)
    c.save(f"{P}paddock.png")


def bark():
    """Gum tree bark (wraps a trunk): pale cream with grey and salmon peeling patches."""
    r = random.Random(33)
    c = BC(1.0, 2.0, 256, hx("#E8E0D0"))
    for _ in range(40):
        c.ell(r.uniform(-0.5, 0.5), r.uniform(-1, 1), r.uniform(0.05, 0.12), r.uniform(0.1, 0.3),
              mula(r.choice(["#B8B0A4", "#D8A890", "#A8A49A"]), 1.0, 200))
    finish(c, 5, 34, sides=False)
    c.save(f"{P}bark.png")


# =============================================================================== signs and paper
def signs():
    newspaper()
    wall_map()
    gate_sign()
    board()
    calendar()
    telegram()
    bubble()
    store_sign()


def newspaper():
    """Front page (0.6 x 0.8 m): masthead, the huge headline 'EMUS BESIEGEN ARMEE!', a drawing of a proud emu
    next to a soldier with his hat falling off, columns of text lines. No real newspaper name."""
    r = random.Random(41)
    c = BC(0.6, 0.8, 900, hx("#EEE6D2"))
    text(c, 0, 0.35, "DER WEIZENBOTE", 0.06, hx("#1A1A1E"), maxw=0.54)
    c.line([(-0.28, 0.31), (0.28, 0.31)], hx("#1A1A1E"), 0.004)
    text(c, 0, 0.295, "Western Australia · November 1932 · 2 Pence", 0.018, hx("#3A3A3E"), maxw=0.54)
    c.line([(-0.28, 0.28), (0.28, 0.28)], hx("#1A1A1E"), 0.004)
    text(c, 0, 0.225, "EMUS BESIEGEN", 0.07, hx("#B8201A"), maxw=0.56)
    text(c, 0, 0.15, "ARMEE!", 0.085, hx("#B8201A"), maxw=0.56)
    c.rect(-0.27, 0.1, 0.05, -0.17, hx("#D8D0BC"))                                                # picture
    c.rect(-0.27, 0.1, 0.05, -0.17, None, outline=hx("#1A1A1E"), width=0.004)
    ink = hx("#2A2A2E")
    c.ell(-0.17, -0.06, 0.06, 0.045, ink)                                                           # emu body
    c.line([(-0.12, -0.04), (-0.08, 0.05)], ink, 0.014)                                            # neck
    c.ell(-0.075, 0.06, 0.02, 0.016, ink)
    c.line([(-0.06, 0.055), (-0.04, 0.05)], ink, 0.007)
    c.ell(-0.072, 0.065, 0.006, 0.006, hx("#EEE6D2"))
    for dx in (-0.02, 0.02):
        c.line([(-0.17 + dx, -0.1), (-0.17 + dx * 2, -0.16)], ink, 0.007)
    c.rect(-0.02, -0.02, 0.03, -0.12, hx("#6A6A5A"))                                                 # soldier
    c.rect(-0.012, 0.02, 0.022, -0.02, hx("#C8A880"))
    c.ell(0.03, 0.07, 0.03, 0.01, hx("#4A4A3A"))                                                     # hat flying off
    c.line([(0.0, 0.035), (0.02, 0.055)], ink, 0.003)
    for k in range(14):                                                                              # columns
        for x0 in (0.08, 0.19):
            z = 0.09 - k * 0.018
            c.line([(x0, z), (x0 + r.uniform(0.07, 0.09), z)], hx("#6A6A6E"), 0.005)
    for k in range(6):
        for x0 in (-0.27, -0.13, 0.0, 0.14):
            z = -0.2 - k * 0.025
            c.line([(x0, z), (x0 + r.uniform(0.09, 0.12), z)], hx("#6A6A6E"), 0.005)
    finish(c, 4, 42, sides=False, top=1.02, bottom=0.94)
    c.save(f"{P}news.png")


AUSTRALIA = [(-0.42, 0.06), (-0.34, 0.2), (-0.18, 0.28), (-0.08, 0.36), (0.0, 0.3), (0.06, 0.36), (0.12, 0.44),
             (0.16, 0.3), (0.26, 0.24), (0.34, 0.08), (0.42, -0.06), (0.4, -0.2), (0.3, -0.32), (0.18, -0.36),
             (0.1, -0.26), (0.02, -0.2), (-0.06, -0.14), (-0.18, -0.18), (-0.32, -0.2), (-0.42, -0.12)]


def wall_map():
    """Wall map of Australia (1.6 x 1.2 m) on cream paper: ocean blue, the continent in ochre, Tasmania, a red X
    and the word 'EMUS!' in the wheatbelt of Western Australia, pins and a compass rose."""
    c = BC(1.6, 1.2, 1024, hx("#8AB8D8"))
    c.rect(-0.8, 0.6, 0.8, -0.6, None, outline=hx("#6A4A2A"), width=0.04)
    c.poly([(x * 1.6, z * 1.2) for x, z in AUSTRALIA], hx("#E0B870"))
    c.line([(x * 1.6, z * 1.2) for x, z in AUSTRALIA + AUSTRALIA[:1]], hx("#8A6A3A"), 0.008)
    c.ell(0.48, -0.53, 0.05, 0.035, hx("#E0B870"))                                                   # Tasmania
    x, z = -0.52, -0.08
    c.line([(x - 0.06, z - 0.06), (x + 0.06, z + 0.06)], hx("#C8201A"), 0.03)
    c.line([(x - 0.06, z + 0.06), (x + 0.06, z - 0.06)], hx("#C8201A"), 0.03)
    text(c, x + 0.08, z + 0.12, "EMUS!", 0.09, hx("#C8201A"), stroke=0.006, stroke_col=hx("#FFF6E0"))
    text(c, 0.0, 0.47, "AUSTRALIEN", 0.08, hx("#2A3A5A"))
    for k, (px, pz) in enumerate(((0.45, -0.2), (0.5, -0.3), (0.62, 0.0))):                         # city pins
        c.ell(px, pz, 0.018, 0.018, hx("#2A3A8A"))
    for a in range(4):                                                                                # compass
        ang = math.radians(a * 90)
        c.poly([(0.65 + math.cos(ang) * 0.08, 0.42 + math.sin(ang) * 0.08),
                (0.65 + math.cos(ang + 0.5) * 0.02, 0.42 + math.sin(ang + 0.5) * 0.02),
                (0.65 + math.cos(ang - 0.5) * 0.02, 0.42 + math.sin(ang - 0.5) * 0.02)], hx("#2A3A5A"))
    finish(c, 4, 44, sides=False, top=1.03, bottom=0.94)
    c.save(f"{P}map.png")


def gate_sign():
    """Arched farm gate sign (3 x 0.8 m): 'CAMPION · 1932' burnt into a plank."""
    c = BC(3.0, 0.8, 1024, hx("#9A6A3A"))
    for k in range(4):
        c.line([(-1.5, 0.3 - k * 0.2), (1.5, 0.3 - k * 0.2)], hx("#7A4E26"), 0.012)
    c.rect(-1.5, 0.4, 1.5, -0.4, None, outline=hx("#5A3618"), width=0.05)
    text(c, 0, 0.02, "CAMPION · 1932", 0.42, hx("#2A1608"), maxw=2.7, stroke=0.01, stroke_col=hx("#E8C88A"))
    finish(c, 6, 46, sides=False)
    c.save(f"{P}gate.png")


def board():
    """Chalk score board (1.6 x 1.1 m): 'WER GEWINNT?' and two columns EMUS | ARMEE (tally marks are separate
    decals that appear while the emu writes)."""
    c = BC(1.6, 1.1, 1024, hx("#2E3A34"))
    chalk = hx("#F2F0E8", 235)
    text(c, 0, 0.38, "WER GEWINNT?", 0.17, chalk, maxw=1.4)
    c.line([(-0.7, 0.25), (0.7, 0.25)], chalk, 0.012)
    c.line([(0.0, 0.22), (0.0, -0.48)], chalk, 0.012)
    text(c, -0.38, 0.13, "EMUS", 0.14, hx("#F6D35A"), maxw=0.6)
    text(c, 0.38, 0.13, "ARMEE", 0.14, hx("#9AD0F0"), maxw=0.6)
    text(c, 0.38, -0.2, "0", 0.3, chalk)
    c.rect(-0.8, 0.55, 0.8, -0.55, None, outline=hx("#8A5A30"), width=0.05)
    finish(c, 8, 48, sides=False, top=1.04, bottom=0.92)
    c.save(f"{P}board.png")
    c = Canvas(0.1, 0.4, 128)                                                                        # one tally mark
    c.line([(0.0, 0.17), (0.005, -0.17)], hx("#F2F0E8", 240), 0.03)
    c.save(f"{P}tally.png")


def calendar():
    """Tear-off calendar pages (0.5 x 0.6 m): 'NOVEMBER 1932' and the day 2..8 (the first week of the campaign)."""
    for d in range(2, 9):
        c = BC(0.5, 0.6, 384, hx("#F4F0E6"))
        c.rect(-0.25, 0.3, 0.25, 0.16, hx("#B8201A"))
        text(c, 0, 0.23, "NOVEMBER 1932", 0.06, hx("#FFFFFF"), maxw=0.44)
        text(c, 0, -0.05, str(d), 0.32, hx("#1A1A1E"))
        for k in range(6):
            c.ell(-0.2 + k * 0.08, 0.28, 0.012, 0.012, hx("#4A4A4E"))
        finish(c, 3, 50 + d, sides=False, top=1.02, bottom=0.95)
        c.save(f"{P}cal{d}.png")


def telegram():
    """Telegram form (0.3 x 0.22 m): 'TELEGRAMM' header, pasted strips 'SOLDATEN ZURUECK STOP'."""
    c = BC(0.3, 0.22, 512, hx("#F2E8C8"))
    text(c, 0, 0.08, "TELEGRAMM", 0.04, hx("#1A1A1E"), maxw=0.26)
    for k, t in enumerate(("SOLDATEN SOFORT", "ZURUECK STOP")):
        c.rect(-0.13, 0.02 - k * 0.05, 0.13, -0.02 - k * 0.05, hx("#FFFDF4"))
        text(c, 0, 0.0 - k * 0.05, t, 0.026, hx("#2A2A2E"), maxw=0.24)
    finish(c, 3, 60, sides=False)
    c.save(f"{P}telegram.png")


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


def store_sign():
    c = BC(3.2, 0.7, 1024, hx("#2E5A3A"))
    c.rect(-1.6, 0.35, 1.6, -0.35, None, outline=hx("#E8D8A8"), width=0.04)
    text(c, 0, 0.0, "LADEN · POST · ZEITUNG", 0.3, hx("#F2E6C0"), maxw=2.9)
    finish(c, 4, 62, sides=False)
    c.save(f"{P}store.png")
    c = BC(0.8, 1.1, 512, hx("#F2EAD6"))                                                             # stand poster
    c.rect(-0.4, 0.55, 0.4, 0.38, hx("#1A1A1E"))
    text(c, 0, 0.465, "EXTRABLATT", 0.11, hx("#F2EAD6"), maxw=0.72)
    text(c, 0, 0.18, "EMUS", 0.2, hx("#B8201A"), maxw=0.72)
    text(c, 0, -0.04, "BESIEGEN", 0.15, hx("#B8201A"), maxw=0.72)
    text(c, 0, -0.24, "ARMEE!", 0.2, hx("#B8201A"), maxw=0.72)
    finish(c, 4, 63, sides=False)
    c.save(f"{P}poster.png")


GROUPS = {"outfits": [major, soldier, farmers, official, newsboy], "faces": [faces], "world": [world],
          "signs": [signs]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
