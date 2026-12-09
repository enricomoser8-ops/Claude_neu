"""Textures of the "Caesar und die Piraten" world (prefix cp_): young Julius Caesar, his two companions, the
Cilician pirates (captain with an eye patch + 4 crew), Roman legionaries, townspeople, their faces, and the world
images (sea, shallows, sand, dry ground, three sails, the scutum, the ship's eye, the wax tablet, the plaza
slabs, a rug and a reed mat). Used by tools/blender/lib/caesar_pirates.py and caesar_people.py
(video videos/01-caesar).

    python3 tools/textures/make_textures_caesar.py             # everything
    python3 tools/textures/make_textures_caesar.py faces       # only some groups: outfits faces world

No flags, no brands. Faces: flat painted images, one per expression (faces.py + a few drawn here: sleepy, yawn,
and the captain's eye patch).
"""
import random
import sys
import time

from toolkit import (BC, Canvas, hx, mul, mula, finish, folds, buttons, stitch, text, body_parts, stripes_h,
                     FACE_W, FACE_H, OUT)
from faces import draw, eye_open, brows, closed_eyes, lids, blush, BLK, WHT, MOUTH, TONGUE, TEETH, E

P = "cp_"
WHITE = "#F1ECE0"                   # off-white (pure white burns out in full sun)
TOGA = "#F4F0E6"
PURPLE = "#6A2A7A"
RED = "#B8282E"
GOLD = "#E3B23C"
GOLD_D = "#A87A1E"
SKIN_C = "#EDC39C"

# expressions per character (caesar_people.py uses the same lists: keep them identical)
CAESAR_EXPRS = ["neutral", "smirk", "laugh", "proud", "determined", "angry", "talk", "smile", "closed", "sleepy",
                "shock", "deadpan"]
CAPT_EXPRS = ["neutral", "angry", "laugh", "smile", "determined", "shock", "suspicious", "worried", "closed", "talk",
              "sad"]
PIR_EXPRS = ["neutral", "angry", "laugh", "smile", "determined", "shock", "suspicious", "worried", "closed",
             "deadpan", "yawn", "sad", "talk"]
COMP_EXPRS = ["neutral", "shock", "worried", "smile", "closed", "determined", "scared"]
SOLD_EXPRS = ["neutral", "determined", "smile", "closed", "proud"]
CIT_EXPRS = ["neutral", "smile", "excited", "closed", "laugh"]


# =============================================================================== helpers
def leg_sandal(name, col, hem=0.02, skin=SKIN_C, strap="#7A4A26", hem_col=None, full=False, boots=None,
               stripe=None, seed=1):
    """Leg image <name>_leg.png (0.36 x 0.62): cloth from the top down to `hem` (tunic / trousers), bare skin
    below with crossed sandal straps; full=True: cloth down to the ankle (long dress, trousers); boots = colour
    of a boot shaft on the lower leg."""
    c = BC(0.36, 0.62, 420, hx(col))
    bottom = -0.31 if full else hem
    if not full:
        c.rect(-0.18, hem, 0.18, -0.31, hx(skin))
        c.rect(-0.18, hem + 0.035, 0.18, hem, hx(hem_col) if hem_col else mul(col, 0.82))
    if stripe:
        c.rect(-0.18, 0.31, -0.13, bottom, hx(stripe))
    c.line([(0.0, 0.31), (0.0, bottom)], mul(col, 0.8), 0.008)
    folds(c, [[(-0.12, 0.2), (0.1, 0.16)], [(-0.14, 0.1), (0.08, 0.08)]], col=(0, 0, 0, 45))
    if boots:
        c.rect(-0.18, -0.12, 0.18, -0.31, hx(boots))
        c.rect(-0.18, -0.1, 0.18, -0.14, mul(boots, 1.25))
    elif not full:
        for z in (-0.14, -0.2, -0.26):                                   # sandal straps crossing up the shin
            c.line([(-0.18, z - 0.03), (0.18, z + 0.03)], hx(strap), 0.018)
            c.line([(-0.18, z + 0.03), (0.18, z - 0.03)], hx(strap), 0.018)
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


def patch(c, x, z, w, h, col, thread="#3A2A1A"):
    """A sewn patch: a rectangle with dashed stitches around."""
    c.rect(x - w / 2, z + h / 2, x + w / 2, z - h / 2, hx(col))
    stitch(c, [(x - w / 2, z + h / 2), (x + w / 2, z + h / 2), (x + w / 2, z - h / 2), (x - w / 2, z - h / 2),
               (x - w / 2, z + h / 2)], hx(thread), dash=0.014, w=0.005)


def zigzag_hem(c, w, z, col, depth=0.03, step=0.05):
    """Torn hem: little triangles cut into the bottom edge."""
    x = -w / 2
    while x < w / 2:
        c.poly([(x, z), (x + step / 2, z + depth), (x + step, z), (x + step, z - 0.1), (x, z - 0.1)],
               col if isinstance(col, tuple) else hx(col))
        x += step


# =============================================================================== Caesar
def caesar():
    """Young Caesar (about 25): off-white wool tunic with the red senatorial stripes (clavi), the toga itself is
    3D (a diagonal drape with a purple border, caesar_people.toga); sandals with straps up the shin."""
    tun = "#E8E0CE"

    def clavi(c, w, xs):
        for x in xs:
            c.rect(x - 0.025, 0.37, x + 0.025, -0.37, hx(RED))

    def front(c, w):
        clavi(c, w, (-0.2, 0.2))
        c.rect(-0.1, 0.37, 0.1, 0.31, mul(tun, 0.88))                           # neck opening
        folds(c, [[(-0.3, 0.25), (-0.26, -0.33)], [(0.28, 0.2), (0.3, -0.33)], [(-0.05, -0.05), (0.02, -0.34)]],
              col=(0, 0, 0, 50))
        c.rect(-0.37, -0.3, 0.37, -0.37, mul(tun, 0.9))

    def back(c, w):
        clavi(c, w, (-0.2, 0.2))
        folds(c, [[(-0.2, 0.25), (-0.15, -0.33)], [(0.22, 0.2), (0.17, -0.33)]], col=(0, 0, 0, 45))

    def side(c, w):
        folds(c, [[(-0.05, 0.2), (0.03, -0.33)]], col=(0, 0, 0, 40))

    def sleeve(c, w):
        c.rect(-w / 2, -0.24, w / 2, -0.37, mul(tun, 0.9))                      # hem of the short sleeve
        c.rect(-w / 2, -0.27, w / 2, -0.31, hx(RED))
        folds(c, [[(-0.1, 0.3), (-0.05, -0.2)]], col=(0, 0, 0, 40))

    body_parts(f"{P}caesar", tun, front, back, side, sleeve, seed=501)
    leg_sandal(f"{P}caesar", tun, hem=0.04, skin=SKIN_C, hem_col=RED, seed=502)


# =============================================================================== companions
def companions():
    """Two companions in plain tunics: beige with brown hem bands, light blue with a darker hem."""
    for k, (col, band) in enumerate((("#D8C8A4", "#7A5A36"), ("#9EC0D8", "#4A6E90"))):
        def front(c, w, band=band, col=col):
            c.rect(-0.09, 0.37, 0.09, 0.3, mul(col, 0.85))
            c.rect(-0.37, -0.28, 0.37, -0.34, hx(band))
            folds(c, [[(-0.28, 0.25), (-0.24, -0.3)], [(0.26, 0.2), (0.28, -0.3)]], col=(0, 0, 0, 50))

        def back(c, w, band=band):
            c.rect(-0.37, -0.28, 0.37, -0.34, hx(band))
            folds(c, [[(-0.1, 0.25), (-0.06, -0.3)]], col=(0, 0, 0, 40))

        def side(c, w, band=band):
            c.rect(-w / 2, -0.28, w / 2, -0.34, hx(band))

        def sleeve(c, w, band=band):
            c.rect(-w / 2, -0.26, w / 2, -0.32, hx(band))

        body_parts(f"{P}comp{k}", col, front, back, side, sleeve, seed=511 + k * 3)
        leg_sandal(f"{P}comp{k}", col, hem=0.0, hem_col=band, seed=512 + k * 3)


# =============================================================================== pirates
def pirates():
    """Five Cilician pirates: 0 the captain (dark red tunic, black leather vest, baldric, gold buttons, baggy brown
    trousers, boots), 1 blue / white stripes, 2 patched green tunic with a torn hem, 3 orange / yellow vertical
    stripes with a sash, 4 old sailor: leather vest over a red-striped shirt."""
    # 0 captain
    red, vest = "#8A2A22", "#2A2024"

    def f0(c, w):
        for sx in (-1, 1):
            c.poly([(sx * 0.1, 0.37), (sx * 0.37, 0.37), (sx * 0.37, -0.37), (sx * 0.16, -0.37), (sx * 0.06, 0.1)],
                   hx(vest))
            c.line([(sx * 0.1, 0.37), (sx * 0.06, 0.1), (sx * 0.16, -0.37)], hx(GOLD), 0.012)
        buttons(c, 0.0, [0.25, 0.15, 0.05, -0.05], col=GOLD, r=0.014)
        c.line([(-0.33, 0.37), (0.3, -0.37)], hx("#5A3A20"), 0.07)                    # baldric
        c.rect(-0.05, -0.0, 0.05, -0.07, hx(GOLD), r=0.01)
        folds(c, [[(-0.28, 0.2), (-0.24, -0.3)], [(0.27, 0.18), (0.3, -0.3)]], col=(0, 0, 0, 55))

    def b0(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx(vest))
        c.line([(0.33, 0.37), (-0.3, -0.37)], hx("#5A3A20"), 0.07)
        stitch(c, [(-0.3, 0.3), (-0.3, -0.3)], hx("#5A4A44"))
        stitch(c, [(0.3, 0.3), (0.3, -0.3)], hx("#5A4A44"))

    def s0(c, w):
        c.rect(-w / 2, 0.37, w / 2, -0.37, hx(vest))
        stitch(c, [(0.0, 0.35), (0.0, -0.35)], hx("#5A4A44"))

    def sl0(c, w):
        c.rect(-w / 2, -0.26, w / 2, -0.37, mul(red, 0.75))                        # rolled cuffs
        folds(c, [[(-0.1, 0.3), (-0.05, -0.2)], [(0.08, 0.2), (0.1, -0.2)]], col=(0, 0, 0, 50))

    body_parts(f"{P}pir0", red, f0, b0, s0, sl0, seed=521)
    leg_sandal(f"{P}pir0", "#5A3A26", full=True, boots="#221A16", seed=522)

    # 1 stripes
    def f1(c, w):
        stripes_h(c, w, 0.74, "#2E5AA8", step=0.1, t=0.05)
        c.rect(-0.1, 0.37, 0.1, 0.3, hx("#F1ECE0"))
        folds(c, [[(-0.28, 0.2), (-0.24, -0.3)], [(0.27, 0.18), (0.3, -0.3)]], col=(0, 0, 0, 50))

    def b1(c, w):
        stripes_h(c, w, 0.74, "#2E5AA8", step=0.1, t=0.05)

    body_parts(f"{P}pir1", "#F1ECE0", f1, b1, b1, b1, seed=531)
    leg_sandal(f"{P}pir1", "#7A7C80", hem=-0.06, skin="#E8B48A", hem_col="#5A5C60", seed=532)

    # 2 patched green
    green = "#4A7A3A"

    def f2(c, w):
        patch(c, -0.18, 0.1, 0.14, 0.12, "#8A6A3A")
        patch(c, 0.2, -0.15, 0.12, 0.1, "#3A5A8A")
        c.poly([(-0.12, 0.37), (0.12, 0.37), (0.0, 0.2)], mul(green, 0.7))            # V neck
        zigzag_hem(c, 0.74, -0.31, mul(green, 0.85))
        folds(c, [[(-0.3, 0.2), (-0.26, -0.3)], [(0.26, 0.2), (0.3, -0.3)]], col=(0, 0, 0, 50))

    def b2(c, w):
        patch(c, 0.1, 0.05, 0.16, 0.14, "#8A6A3A")
        zigzag_hem(c, 0.74, -0.31, mul(green, 0.85))

    def s2(c, w):
        zigzag_hem(c, w, -0.31, mul(green, 0.85))

    def sl2(c, w):
        c.rect(-w / 2, -0.25, w / 2, -0.37, mul(green, 0.8))
        patch(c, 0.0, 0.1, 0.12, 0.1, "#B89A5A")

    body_parts(f"{P}pir2", green, f2, b2, s2, sl2, seed=541)
    leg_sandal(f"{P}pir2", "#6A4A2E", hem=-0.12, skin="#C88A62", hem_col="#4A3420", seed=542)

    # 3 orange / yellow vertical stripes + sash
    org = "#E8862A"

    def stripes_v(c, w, col, step=0.09, t=0.04):
        x = -w / 2
        while x < w / 2:
            c.rect(x, 0.37, x + t, -0.37, hx(col))
            x += step

    def f3(c, w):
        stripes_v(c, w, "#F6CE4A")
        c.rect(-0.37, -0.12, 0.37, -0.22, hx("#2E6AB8"))                            # sash
        c.poly([(0.12, -0.22), (0.2, -0.22), (0.24, -0.37), (0.14, -0.37)], hx("#2E6AB8"))
        folds(c, [[(-0.28, 0.2), (-0.24, -0.3)]], col=(0, 0, 0, 50))

    def b3(c, w):
        stripes_v(c, w, "#F6CE4A")
        c.rect(-w / 2, -0.12, w / 2, -0.22, hx("#2E6AB8"))

    body_parts(f"{P}pir3", org, f3, b3, b3, lambda c, w: stripes_v(c, w, "#F6CE4A"), seed=551)
    leg_sandal(f"{P}pir3", "#3A5A8A", hem=-0.04, skin="#F0C090", hem_col="#2A4470", seed=552)

    # 4 old sailor: leather vest over a red-striped shirt
    shirt = "#EDE6D6"

    def f4(c, w):
        stripes_h(c, w, 0.74, "#C8302A", step=0.09, t=0.03)
        for sx in (-1, 1):
            c.poly([(sx * 0.08, 0.37), (sx * 0.37, 0.37), (sx * 0.37, -0.37), (sx * 0.12, -0.37)], hx("#7A4A26"))
            stitch(c, [(sx * 0.08, 0.37), (sx * 0.12, -0.37)], hx("#E8C890"))
        c.rect(0.16, -0.05, 0.3, -0.18, hx("#6A3E20"), r=0.01)                      # vest pocket
        folds(c, [[(-0.28, 0.2), (-0.24, -0.3)], [(0.27, 0.18), (0.3, -0.3)]], col=(0, 0, 0, 50))

    def b4(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx("#7A4A26"))
        stitch(c, [(-0.37, 0.25), (0.37, 0.25)], hx("#E8C890"))

    def s4(c, w):
        c.rect(-w / 2, 0.37, w / 2, -0.37, hx("#7A4A26"))

    def sl4(c, w):
        stripes_h(c, w, 0.74, "#C8302A", step=0.09, t=0.03)

    body_parts(f"{P}pir4", shirt, f4, b4, s4, sl4, seed=561)
    leg_sandal(f"{P}pir4", "#4A4E58", full=True, boots="#3A2A1E", seed=562)


# =============================================================================== legionaries
def legionary():
    """Roman legionary of the Republic: mail shirt (lorica hamata) with doubled shoulders over a red tunic,
    leather straps (pteruges) at the hips; red tunic hem and caligae straps on the legs."""
    mail, red = "#8C9298", "#B0242A"

    def rings(c, w, z0, z1):
        z, row = z0, 0
        while z > z1:
            x = -w / 2 + (0.018 if row % 2 else 0.0)
            while x < w / 2:
                c.ell(x, z, 0.016, 0.011, None, outline=mul(mail, 0.62), width=0.005)
                x += 0.036
            z -= 0.022
            row += 1

    def front(c, w):
        rings(c, w, 0.37, -0.3)
        c.rect(-0.37, 0.37, 0.37, 0.22, mul(mail, 1.08))                             # doubled shoulders
        rings(c, w, 0.37, 0.22)
        c.line([(-0.37, 0.22), (0.37, 0.22)], mul(mail, 0.6), 0.01)
        c.rect(-0.37, -0.3, 0.37, -0.37, hx(red))
        for x in (-0.3, -0.18, -0.06, 0.06, 0.18, 0.3):                              # pteruges
            c.rect(x - 0.04, -0.28, x + 0.04, -0.37, hx("#6A3E20"), r=0.01)

    def back(c, w):
        rings(c, w, 0.37, -0.3)
        c.rect(-0.37, -0.3, 0.37, -0.37, hx(red))

    def side(c, w):
        rings(c, w, 0.37, -0.3)
        c.rect(-w / 2, -0.3, w / 2, -0.37, hx(red))

    def sleeve(c, w):
        c.rect(-w / 2, 0.37, w / 2, -0.37, hx(red))
        c.rect(-w / 2, -0.28, w / 2, -0.34, mul(red, 0.75))

    body_parts(f"{P}sold", mail, front, back, side, sleeve, seed=571)
    leg_sandal(f"{P}sold", red, hem=0.08, skin="#E2AC80", hem_col="#7A1A1E",
               strap="#4A2E1A", seed=572)


# =============================================================================== townspeople
def citizens():
    """Four townspeople: 0 man in a pale yellow tunic, 1 woman in a green stola with a darker palla, 2 man in a
    terracotta tunic with a white stripe, 3 woman in a sky-blue stola with a gold belt under the bust."""
    specs = [("#E8D890", "#8A6A3A", False), ("#8AC08A", "#3E7A4A", True), ("#C8643C", "#F1ECE0", False),
             ("#8EC4E8", GOLD, True)]
    for k, (col, acc, woman) in enumerate(specs):
        def front(c, w, col=col, acc=acc, woman=woman):
            if woman:
                c.line([(0.3, 0.42), (-0.32, -0.42)], mul(col, 0.72), 0.2)           # palla across the chest
                c.rect(-0.37, 0.12, 0.37, 0.07, hx(acc))
            else:
                c.rect(-0.03, 0.37, 0.03, -0.37, hx(acc))
                c.rect(-0.37, -0.3, 0.37, -0.36, mul(col, 0.8))
            c.rect(-0.09, 0.37, 0.09, 0.31, mul(col, 0.85))
            folds(c, [[(-0.28, 0.2), (-0.24, -0.33)], [(0.27, 0.18), (0.3, -0.33)]], col=(0, 0, 0, 50))

        def back(c, w, col=col, woman=woman):
            if woman:
                c.line([(-0.3, 0.42), (0.32, -0.42)], mul(col, 0.72), 0.2)
            folds(c, [[(-0.1, 0.25), (-0.06, -0.33)]], col=(0, 0, 0, 40))

        body_parts(f"{P}cit{k}", col, front, back, None, None, seed=581 + k * 3)
        if woman:
            leg_sandal(f"{P}cit{k}", col, full=True, seed=582 + k * 3)
        else:
            leg_sandal(f"{P}cit{k}", col, hem=0.0, skin="#E8B48A", hem_col="#7A5A36",
                       seed=582 + k * 3)


# =============================================================================== faces
def draw_extra(c, expr):
    """Expressions faces.py does not have: sleepy (heavy half-closed eyes, small 'o', 'z'), yawn."""
    if expr == "sleepy":
        for sx in (-1, 1):
            c.ell(sx * E, 0.025, 0.036, 0.04, BLK)
        lids(c, z=0.035)
        brows(c, 10, z=0.12)
        c.ell(0, -0.075, 0.018, 0.022, MOUTH, outline=BLK, width=0.006)
        text(c, 0.17, 0.13, "z", 0.06, hx("#3A5AA8"))
        return True
    if expr == "yawn":
        closed_eyes(c, 0.04, up=False, t=0.012, w=0.045)
        brows(c, 14, z=0.13)
        c.ell(0, -0.08, 0.05, 0.065, MOUTH, outline=BLK, width=0.008)
        c.ell(0, -0.115, 0.03, 0.022, TONGUE)
        return True
    return False


def face_png(name, expr, stache=None, patch_eye=False, stubble=None, cheeks=None, lashes=False, lips=None):
    """One face image (0.44 x 0.36 m): expression + painted moustache / stubble / eye patch."""
    c = Canvas(FACE_W, FACE_H, 1024)
    if cheeks:
        for sx in (-1, 1):
            c.ell(sx * 0.15, -0.04, 0.045, 0.026, hx(cheeks, 120))
    if stubble:
        r = random.Random(sum(map(ord, name)))
        for _ in range(160):
            x, z = r.uniform(-0.16, 0.16), r.uniform(-0.17, -0.02)
            if abs(x) < 0.07 and z > -0.11 and z < -0.03:
                continue
            c.ell(x, z, 0.004, 0.004, hx(stubble, 150))
    if not draw_extra(c, expr):
        draw(c, expr)
    if lashes and expr not in ("laugh", "closed", "proud"):
        for sx in (-1, 1):
            for k in range(3):
                c.line([(sx * (E + 0.02 + k * 0.012), 0.085), (sx * (E + 0.035 + k * 0.016), 0.11)], BLK, 0.007)
    if lips and expr in ("neutral", "closed", "proud", "smirk"):
        c.ell(0, -0.07, 0.045, 0.02, hx(lips, 200))
    if stache:
        col = hx(stache)
        for sx in (-1, 1):
            c.poly([(0, -0.028), (sx * 0.012, -0.022), (sx * 0.06, -0.032), (sx * 0.075, -0.05),
                    (sx * 0.045, -0.05), (0, -0.042)], col)
    if patch_eye:                                                    # eye patch over the right eye + its strap
        c.line([(-0.22, 0.13), (-E, 0.04), (0.22, -0.02)], hx("#141214"), 0.014)
        c.ell(-E, 0.035, 0.056, 0.064, hx("#141214"))
        c.ell(-E + 0.015, 0.06, 0.016, 0.012, hx("#5A5A60"))
    c.save(name)


def faces():
    for e in CAESAR_EXPRS:
        face_png(f"face_cp_caesar_{e}.png", e, cheeks="#F0A890")
    for e in CAPT_EXPRS:
        face_png(f"face_cp_capt_{e}.png", e, stache="#1A1410", patch_eye=True)
    for e in PIR_EXPRS:
        face_png(f"face_cp_pir_{e}.png", e, stubble="#3A2A1E")
        face_png(f"face_cp_pirst_{e}.png", e, stache="#4A2E1A")
        face_png(f"face_cp_pirgr_{e}.png", e, stache="#B8B4AC")
    for e in COMP_EXPRS:
        face_png(f"face_cp_comp_{e}.png", e)
    for e in SOLD_EXPRS:
        face_png(f"face_cp_sold_{e}.png", e, stubble="#4A3424")
    for e in CIT_EXPRS:
        face_png(f"face_cp_cit_{e}.png", e)
        face_png(f"face_cp_citw_{e}.png", e, lashes=True, lips="#C8506A", cheeks="#FF9AB0")


# =============================================================================== world
def sea():
    """Sea tile (24 x 24 m, seamless enough at this scale): deep blue with long darker and lighter swells and
    small white crests. Big shapes only (no moire on the huge surface)."""
    r = random.Random(21)
    c = BC(24.0, 24.0, 1024, hx("#2C86C6"))
    for _ in range(70):
        x, z = r.uniform(-12, 12), r.uniform(-12, 12)
        c.ell(x, z, r.uniform(1.5, 4.0), r.uniform(0.25, 0.6), mula("#2272B2", 1.0, 150))
    for _ in range(60):
        x, z = r.uniform(-12, 12), r.uniform(-12, 12)
        c.ell(x, z, r.uniform(1.0, 3.0), r.uniform(0.2, 0.45), mula("#4AA6DC", 1.0, 140))
    for _ in range(90):                                                  # white crests (little arcs)
        x, z = r.uniform(-11.5, 11.5), r.uniform(-11.5, 11.5)
        w = r.uniform(0.3, 0.9)
        c.line(c.arc_pts(x, z, w, 0.12, 20, 160, 10), hx("#EAF6FF", 200), 0.07)
    c.save(f"{P}sea.png")


def shallow():
    """Turquoise shallows around the island (60 x 44 m, transparent at the edge): laid over the sea."""
    c = Canvas(60.0, 44.0, 1024)
    n = 26
    for k in range(n):
        t = k / (n - 1)
        a = int(15 + 190 * t ** 0.7)
        c.ell(0, 0, 30.0 * (1 - 0.55 * t), 22.0 * (1 - 0.55 * t), mula("#3CC4C8", 1.0, a))
    c.save(f"{P}shallow.png")


def sand():
    """Beach sand (10 x 6 m): ripples, pebbles, a few shells."""
    r = random.Random(22)
    c = BC(10.0, 6.0, 1024, hx("#E6D2A0"))
    for _ in range(40):
        x, z = r.uniform(-5, 5), r.uniform(-3, 3)
        c.line(c.arc_pts(x, z, r.uniform(0.6, 1.6), 0.1, 200, 340, 10), mula("#D2BC86", 1.0, 160), 0.04)
    for _ in range(200):
        x, z = r.uniform(-5, 5), r.uniform(-3, 3)
        c.ell(x, z, r.uniform(0.02, 0.06), r.uniform(0.02, 0.05), hx(r.choice(["#B8A888", "#9A8E7A", "#F2E6C8"])))
    for _ in range(14):
        x, z = r.uniform(-4.8, 4.8), r.uniform(-2.8, 2.8)
        c.ell(x, z, 0.07, 0.05, hx("#F6EEE0"))
        c.line([(x - 0.05, z), (x + 0.05, z)], hx("#D8B8A0"), 0.01)
    finish(c, 5, 601, sides=False)
    c.save(f"{P}sand.png")


def ground():
    """Dry island ground (10 x 10 m): ochre earth, patches of dry yellow grass and grey-green scrub, pebbles."""
    r = random.Random(23)
    c = BC(10.0, 10.0, 1024, hx("#C8AE78"))
    for _ in range(80):
        x, z = r.uniform(-5, 5), r.uniform(-5, 5)
        c.ell(x, z, r.uniform(0.3, 1.0), r.uniform(0.2, 0.7), mula("#BCA45E", 1.0, 150))
    for _ in range(40):
        x, z = r.uniform(-5, 5), r.uniform(-5, 5)
        c.ell(x, z, r.uniform(0.2, 0.6), r.uniform(0.15, 0.4), mula("#8E9A5A", 1.0, 120))
    for _ in range(260):
        x, z = r.uniform(-5, 5), r.uniform(-5, 5)
        c.ell(x, z, r.uniform(0.02, 0.07), r.uniform(0.02, 0.05), hx(r.choice(["#A89878", "#8A7A62", "#E2D2AA"])))
    for _ in range(20):                                                   # cracks
        x, z = r.uniform(-4.5, 4.5), r.uniform(-4.5, 4.5)
        pts = [(x, z)]
        for _k in range(4):
            x, z = x + r.uniform(-0.25, 0.25), z + r.uniform(-0.25, 0.25)
            pts.append((x, z))
        c.line(pts, mula("#9A7E50", 1.0, 150), 0.015)
    finish(c, 5, 602, sides=False)
    c.save(f"{P}ground.png")


def sails():
    """Merchant sail (cream, two red stripes, seams), pirate sail (dirty, patched), Roman sail (red, gold border,
    gold wreath)."""
    c = BC(5.4, 4.4, 900, hx("#EADCB8"))
    for x in (-1.2, 1.2):
        c.rect(x - 0.35, 2.2, x + 0.35, -2.2, hx("#B8322E"))
    for z in (-1.4, -0.4, 0.6, 1.6):
        c.line([(-2.7, z), (2.7, z)], mula("#8A7A5A", 1.0, 120), 0.025)
    c.rect(-2.7, 2.2, 2.7, 1.98, mul("#EADCB8", 0.82))
    c.rect(-2.7, -1.98, 2.7, -2.2, mul("#EADCB8", 0.82))
    finish(c, 6, 611, sides=False)
    c.save(f"{P}sail_m.png")

    r = random.Random(24)
    c = BC(5.0, 4.0, 900, hx("#9A8A6E"))
    for _ in range(9):
        x, z = r.uniform(-2.1, 2.1), r.uniform(-1.6, 1.6)
        patch(c, x, z, r.uniform(0.4, 0.9), r.uniform(0.3, 0.7),
              r.choice(["#6E5E48", "#B8A47E", "#7A4A3A", "#5A6A7A", "#C8B890"]), thread="#2A1E14")
    for z in (-1.0, 0.0, 1.0):
        c.line([(-2.5, z), (2.5, z)], mula("#5A4A36", 1.0, 120), 0.025)
    c.poly([(1.6, -2.0), (2.1, -2.0), (1.9, -1.4)], hx("#3A2E22"))                   # a tear
    finish(c, 8, 612, sides=False)
    c.save(f"{P}sail_p.png")

    c = BC(6.0, 5.0, 900, hx("#B02A26"))
    c.rect(-3.0, 2.5, 3.0, -2.5, None, outline=hx(GOLD), width=0.18)
    for sx in (-1, 1):                                                   # laurel wreath
        pts = c.arc_pts(0, 0, 1.1, 1.1, 270 + sx * 25, 270 + sx * 160, 12)
        for (x, z) in pts:
            c.ell(x, z, 0.16, 0.09, hx(GOLD))
        c.line(pts, hx(GOLD_D), 0.04)
    c.ell(0, 0, 0.3, 0.3, hx(GOLD))
    finish(c, 6, 613, sides=False)
    c.save(f"{P}sail_r.png")


def shield():
    """Scutum front (0.7 x 1.1 m): red with a gold rim, a round gold boss and gold wings / lightning."""
    c = BC(0.7, 1.1, 512, hx("#B0242A"))
    c.rect(-0.35, 0.55, 0.35, -0.55, None, outline=hx(GOLD), width=0.04)
    for sx in (-1, 1):
        for sz in (-1, 1):
            c.line([(sx * 0.06, sz * 0.08), (sx * 0.16, sz * 0.2), (sx * 0.1, sz * 0.26), (sx * 0.22, sz * 0.44)],
                   hx(GOLD), 0.025)
            c.poly([(sx * 0.07, sz * 0.02), (sx * 0.28, sz * 0.1), (sx * 0.26, sz * 0.03)], hx(GOLD))
    c.ell(0, 0, 0.09, 0.09, hx(GOLD))
    c.ell(-0.02, 0.02, 0.03, 0.03, hx("#FFF0B0"))
    finish(c, 5, 621, sides=False)
    c.save(f"{P}shield.png")


def ship_eye():
    """The painted eye on a warship's bow (0.8 x 0.5, transparent)."""
    c = Canvas(0.8, 0.5, 512)
    c.poly(c.arc_pts(0, -0.05, 0.36, 0.25, 0, 180, 16) + c.arc_pts(0, 0.05, 0.36, 0.25, 180, 360, 16)[1:],
           hx("#F4F0E6"))
    c.ell(0.03, 0.0, 0.13, 0.13, hx("#1A1A22"))
    c.ell(0.07, 0.05, 0.04, 0.04, hx("#FFFFFF"))
    c.line(c.arc_pts(0, -0.05, 0.36, 0.25, 0, 180, 16), hx("#B0242A"), 0.035)
    c.save(f"{P}eye.png")


def tablet():
    """Wax tablet (0.4 x 0.3): wooden frame, dark wax, lines of scratched verse."""
    r = random.Random(25)
    c = BC(0.4, 0.3, 512, hx("#9A6A3A"))
    c.rect(-0.17, 0.12, 0.17, -0.12, hx("#3A2A1A"), r=0.01)
    for k in range(6):
        z = 0.09 - k * 0.035
        x = -0.15
        while x < 0.13:
            w = r.uniform(0.015, 0.05)
            c.line([(x, z), (x + w, z + r.uniform(-0.004, 0.004))], hx("#E8C890"), 0.006)
            x += w + 0.012
    finish(c, 4, 631, sides=False)
    c.save(f"{P}tablet.png")


def plaza():
    """Big stone slabs for the town plaza and the quay (10 x 10 m)."""
    r = random.Random(26)
    c = BC(10.0, 10.0, 1024, hx("#D8CCB4"))
    z, row = 5.0, 0
    while z > -5.0:
        x = -5.0 - (0.6 if row % 2 else 0.0)
        while x < 5.0:
            w = r.uniform(0.9, 1.5)
            c.rect(x + 0.03, z - 0.03, x + w - 0.03, z - 1.17, mula("#E2D8C2" if r.random() < 0.5 else "#CEC0A4",
                                                                     1.0, 255), r=0.04)
            x += w
        z -= 1.2
        row += 1
    finish(c, 5, 641, sides=False)
    c.save(f"{P}plaza.png")


def rug_mat():
    """Red rug with a gold border (under the silver heap) and a woven reed mat (Caesar's bed)."""
    c = BC(2.4, 1.6, 700, hx("#9A2A2A"))
    c.rect(-1.2, 0.8, 1.2, -0.8, None, outline=hx(GOLD), width=0.08)
    c.rect(-1.0, 0.6, 1.0, -0.6, None, outline=hx("#2A3A6A"), width=0.05)
    for k in range(5):
        x = -0.6 + k * 0.3
        c.poly([(x, 0.0), (x + 0.12, 0.15), (x + 0.24, 0.0), (x + 0.12, -0.15)], hx(GOLD))
    finish(c, 6, 651, sides=False)
    c.save(f"{P}rug.png")
    c = BC(1.2, 2.2, 600, hx("#D6BC7A"))
    for k in range(-11, 12):
        z = k * 0.1
        c.line([(-0.6, z), (0.6, z)], mul("#B89A5A", 1.0), 0.018)
    c.rect(-0.6, 1.1, 0.6, 0.98, hx("#8A5A30"))
    c.rect(-0.6, -0.98, 0.6, -1.1, hx("#8A5A30"))
    finish(c, 5, 652, sides=False)
    c.save(f"{P}mat.png")


def world():
    sea()
    shallow()
    sand()
    ground()
    sails()
    shield()
    ship_eye()
    tablet()
    plaza()
    rug_mat()


GROUPS = {"outfits": [caesar, companions, pirates, legionary, citizens], "faces": [faces], "world": [world]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
