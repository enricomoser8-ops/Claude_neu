"""Cartoon faces: one PNG per expression, face_<prefix>_<expr>.png (0.44 x 0.36 m decal on the front of the head).

    faceset("w1hero", ["neutral", "smile", "shock"], frk=True)          # freckles
    faceset("w1mom", EXPRESSIONS, lashes=True, lips="#C8506A", cheeks="#FF9AB0")
    faceset("w1dad", EXPRESSIONS, stache="#5A3A22")

Big black eyes with a white glint, thick eyebrows, simple mouths: readable on a phone from far away. Landmarks
(m, origin in the middle of the decal): eyes at x = +-0.11, z = 0.035; mouth around z = -0.07.
Each character needs every expression its shots use: a missing one is an EMPTY face on screen (rig.face() falls
back to the nearest one, but draw what the story needs). "closed" is used for blinks (kit.alive).
To add an expression: a new branch in draw() + its name in EXPRESSIONS.
"""
import math
import random

from PIL import ImageDraw

from toolkit import Canvas, hx, mul, FACE_W, FACE_H

BLK = hx("#17151C")
WHT = hx("#FFFFFF")
MOUTH = hx("#5C1A22")
TONGUE = hx("#E85A6E")
TEETH = hx("#FBFBF7")
E = 0.11                    # eye x

EXPRESSIONS = ["neutral", "smile", "excited", "shock", "sad", "scared", "determined", "laugh", "angry", "closed",
               "curious", "proud", "talk", "worried", "deadpan", "smirk", "suspicious"]


# =============================================================================== pieces
def eye_open(c, x, z, k=1.0, look=(0, 0)):
    """Big black oval eye with a white glint (k = size, look = pupil shift)."""
    c.ell(x, z, 0.038 * k, 0.062 * k, BLK)
    c.ell(x + 0.014 * k + look[0], z + 0.026 * k + look[1], 0.014 * k, 0.017 * k, WHT)
    c.ell(x - 0.012 * k + look[0], z - 0.024 * k + look[1], 0.006 * k, 0.007 * k, (255, 255, 255, 170))


def brow(c, x, z, ang, w=0.1, t=0.026):
    """Eyebrow centred on (x, z), tilted by ang degrees."""
    dx, dz = math.cos(math.radians(ang)) * w / 2, math.sin(math.radians(ang)) * w / 2
    c.line([(x - dx, z - dz), (x + dx, z + dz)], BLK, t)


def brows(c, ang, z=0.13, w=0.1, t=0.024):
    """Both eyebrows, mirrored: ang > 0 = raised in the middle (worried), < 0 = frowning."""
    for sx in (-1, 1):
        brow(c, sx * E, z, -ang * sx, w=w, t=t)


def open_mouth(c, z, w, h, teeth=True, tongue=True, smile=True):
    """Open mouth shaped like a "D" on its back (flat top, round bottom), with teeth and tongue."""
    if smile:
        pts = [(-w / 2, z)] + c.arc_pts(0, z, w / 2, h, 180, 360)[1:]
    else:
        pts = c.arc_pts(0, z - h / 2, w / 2, h / 2, 0, 360)
    c.poly(pts, MOUTH)
    if tongue:
        c.ell(0, z - h * 0.72, w * 0.26, h * 0.32, TONGUE)
    if teeth:
        c.rect(-w * 0.4, z, w * 0.4, z - h * 0.24, TEETH, r=0.006)
    c.line(pts + [pts[0]], BLK, 0.008)


def closed_eyes(c, z, up=True, t=0.016, w=0.05):
    """Closed eyes: happy arcs (up=True) or tight "v" lines."""
    for sx in (-1, 1):
        if up:
            c.line(c.arc_pts(sx * E, z + 0.01, w, 0.024, 200, 340), BLK, t)
        else:
            c.line([(sx * E - w, z + 0.012), (sx * E, z - 0.008), (sx * E + w, z + 0.012)], BLK, t * 1.3)


def lids(c, z=0.05, sides=(-1, 1)):
    """Heavy lids: erases the top of the eyes and draws a thick lid line."""
    eraser = ImageDraw.Draw(c.im)                 # replace mode: really clears the pixels (c.d blends)
    for sx in sides:
        eraser.rectangle([c.p(sx * E - 0.06, 0.12), c.p(sx * E + 0.06, z)], fill=(0, 0, 0, 0))
        c.line([(sx * E - 0.045, z), (sx * E + 0.045, z)], BLK, 0.016)


def blush(c, a=70, col="#FF6E6E"):
    for sx in (-1, 1):
        c.ell(sx * 0.15, -0.045, 0.04, 0.022, hx(col, a))


def freckles(c, seed=7):
    r = random.Random(seed)
    for _ in range(22):
        c.ell(r.uniform(0.07, 0.19) * r.choice([-1, 1]), r.uniform(-0.05, 0.0), 0.006, 0.006, hx("#B0603A", 170))


# =============================================================================== expressions
def draw(c, expr):
    if expr == "neutral":
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.035)
        brows(c, 6, z=0.135)
        c.line(c.arc_pts(0, -0.06, 0.05, 0.015, 200, 340), BLK, 0.014)
    elif expr == "smile":
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.04)
        brows(c, 8, z=0.145)
        open_mouth(c, -0.065, 0.15, 0.075)
        blush(c, 60)
    elif expr == "excited":         # huge shiny eyes, eyebrows high, big open smile
        for sx in (-1, 1):
            c.ell(sx * E, 0.04, 0.05, 0.072, BLK)
            c.ell(sx * E + 0.018, 0.07, 0.018, 0.021, WHT)
            c.ell(sx * E - 0.016, 0.012, 0.009, 0.01, WHT)
            c.ell(sx * E + 0.022, 0.012, 0.005, 0.005, WHT)
        brows(c, 14, z=0.15)
        open_mouth(c, -0.06, 0.19, 0.1)
        blush(c, 85)
    elif expr == "shock":           # white round eyes, tiny pupils, round open mouth
        for sx in (-1, 1):
            c.ell(sx * E, 0.04, 0.055, 0.07, WHT, outline=BLK, width=0.01)
            c.ell(sx * E, 0.04, 0.017, 0.02, BLK)
        brows(c, 0, z=0.16)
        c.ell(0, -0.08, 0.035, 0.05, MOUTH, outline=BLK, width=0.008)
    elif expr == "sad":
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.03, k=0.9, look=(0, -0.01))
        brows(c, 18, z=0.13)
        c.line(c.arc_pts(0, -0.1, 0.05, 0.025, 20, 160), BLK, 0.014)
    elif expr == "scared":          # wide eyes, worried brows, trembling mouth, sweat drop
        for sx in (-1, 1):
            c.ell(sx * E, 0.04, 0.048, 0.06, WHT, outline=BLK, width=0.009)
            c.ell(sx * E, 0.03, 0.015, 0.018, BLK)
        brows(c, 16, z=0.145)
        pts = [(-0.06 + 0.12 * i / 8, -0.07 + 0.012 * (1 if i % 2 else -1)) for i in range(9)]
        c.line(pts, BLK, 0.012, joint=None)
        c.poly([(0.19, 0.12), (0.17, 0.07), (0.175, 0.055), (0.205, 0.055), (0.21, 0.07)], hx("#8AD0FF", 230))
    elif expr == "determined":      # brows in a V, steady eyes, tight mouth
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.03, k=0.92)
        brows(c, -20, z=0.115, w=0.11, t=0.03)
        c.line([(-0.05, -0.07), (0.05, -0.072)], BLK, 0.016)
    elif expr == "laugh":           # happy closed eyes, wide open mouth
        for sx in (-1, 1):
            c.line(c.arc_pts(sx * E, 0.02, 0.045, 0.04, 20, 160), BLK, 0.016)
        open_mouth(c, -0.045, 0.2, 0.11)
        blush(c, 90)
    elif expr == "angry":           # steep V brows, narrowed eyes, teeth showing in a flat shout
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.025, k=0.85)
        lids(c, z=0.045)
        brows(c, -30, z=0.1, w=0.12, t=0.034)
        c.rect(-0.07, -0.055, 0.07, -0.1, MOUTH, r=0.012)
        c.rect(-0.06, -0.058, 0.06, -0.072, TEETH, r=0.004)
        c.rect(-0.07, -0.055, 0.07, -0.1, None, r=0.012, outline=BLK, width=0.008)
        blush(c, 60, col="#FF3A3A")
    elif expr == "closed":          # blink
        closed_eyes(c, 0.045, up=True, t=0.014)
        brows(c, 4)
        c.line([(-0.04, -0.075), (0.04, -0.075)], BLK, 0.012)
    elif expr == "curious":         # big round eyes, small "o"
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.04, k=1.12, look=(0.004, 0.004))
        brows(c, 4, z=0.16)
        c.ell(0, -0.075, 0.022, 0.026, MOUTH, outline=BLK, width=0.007)
    elif expr == "proud":           # closed-mouth smile, half-closed eyes
        for sx in (-1, 1):
            c.line(c.arc_pts(sx * E, 0.03, 0.045, 0.035, 20, 160), BLK, 0.016)
        brows(c, 10, z=0.14)
        c.line(c.arc_pts(0, -0.04, 0.075, 0.04, 200, 340), BLK, 0.016)
        blush(c, 80)
    elif expr == "talk":            # mid-sentence: open mouth without tongue
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.035)
        brows(c, 10)
        open_mouth(c, -0.045, 0.1, 0.07, teeth=True, tongue=False)
    elif expr == "worried":         # brows up in the middle, wavy mouth
        for sx in (-1, 1):
            eye_open(c, sx * E, 0.03)
        brows(c, 22, z=0.135)
        c.line([(-0.05, -0.085), (-0.02, -0.075), (0.02, -0.088), (0.05, -0.078)], BLK, 0.012)
    elif expr == "deadpan":         # heavy lids, flat mouth
        for sx in (-1, 1):
            c.ell(sx * E, 0.03, 0.04, 0.045, BLK)
        lids(c, z=0.043)
        brows(c, 0, z=0.105)
        c.line([(-0.045, -0.07), (0.045, -0.07)], BLK, 0.014)
    elif expr == "smirk":           # half smile, one eyebrow up
        c.ell(-E, 0.03, 0.038, 0.05, BLK)
        c.ell(E, 0.035, 0.038, 0.06, BLK)
        for sx in (-1, 1):
            c.ell(sx * E + 0.014, 0.055, 0.013, 0.015, WHT)
        lids(c, z=0.05, sides=(-1,))
        brow(c, -E, 0.11, 4)
        brow(c, E, 0.155, 14)
        c.line([(-0.04, -0.07)] + c.arc_pts(0.035, -0.035, 0.05, 0.04, 200, 330)[2:], BLK, 0.015)
    elif expr == "suspicious":      # narrowed eyes, one brow low, mouth to the side
        for sx in (-1, 1):
            c.ell(sx * E, 0.03, 0.04, 0.04, BLK)
            c.ell(sx * E + 0.012, 0.035, 0.009, 0.009, WHT)
        lids(c, z=0.05)
        brow(c, -E, 0.1, -12)
        brow(c, E, 0.135, 10)
        c.line([(-0.03, -0.075), (0.05, -0.06)], BLK, 0.014)
    else:
        raise ValueError(f"unknown expression {expr!r} (add it to faces.draw)")


def draw_face(name, expr, frk=False, stache=None, lashes=False, lips=None, cheeks=None):
    """Draws one face PNG. frk = freckles; stache = moustache colour; lashes = eyelashes; lips = lip colour;
    cheeks = blush colour."""
    c = Canvas(FACE_W, FACE_H, 1024)
    if cheeks:
        for sx in (-1, 1):
            c.ell(sx * 0.15, -0.04, 0.045, 0.026, hx(cheeks, 120))
    if frk:
        freckles(c)
    draw(c, expr)
    if lashes and expr not in ("laugh", "closed", "proud"):
        for sx in (-1, 1):
            for k in range(3):
                c.line([(sx * (E + 0.02 + k * 0.012), 0.085), (sx * (E + 0.035 + k * 0.016), 0.11)], BLK, 0.007)
    if lips:
        if expr in ("smile", "laugh", "excited", "talk"):
            c.line(c.arc_pts(0, -0.05, 0.06, 0.012, 200, 340), hx(lips), 0.012)
        elif expr in ("neutral", "determined", "deadpan", "proud", "worried", "suspicious", "smirk", "sad",
                      "closed"):
            c.ell(0, -0.07, 0.045, 0.02, hx(lips, 200))
    if stache:
        col = hx(stache)
        for sx in (-1, 1):
            c.poly([(0, -0.028), (sx * 0.012, -0.022), (sx * 0.06, -0.032), (sx * 0.075, -0.05),
                    (sx * 0.045, -0.05), (0, -0.042)], col)
        c.line([(-0.05, -0.042), (0.05, -0.042)], mul(stache, 0.75), 0.004)
    c.save(name)


def faceset(prefix, exprs=EXPRESSIONS, **kw):
    """Draws face_<prefix>_<expr>.png for every expression in exprs (kw: see draw_face)."""
    for e in exprs:
        draw_face(f"face_{prefix}_{e}.png", e, **kw)
