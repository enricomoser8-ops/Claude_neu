"""Textures of the BLITZ world (prefix rs_): ranger Roy Sullivan and his colleagues (grey-green shirt, olive
trousers, gold badge, a generic pine-tree shoulder patch), the visitors of the park (1970s outfits), every face
(Roy's own strike faces: sootshock | dazed | sootgrin | grimace), the faces of the chasing thunder cloud, the
mountain road, forest floor, meadow, gravel and trail, the park signs (SHENANDOAH NATIONAL PARK, RANGER STATION,
LOOKOUT TOWER), the overlook panorama board, the park map, the museum (record book cover and page, plaque, poster,
pictures), the burn hole of the scorched hat and the rainy window.
Used by tools/blender/lib/blitz_ranger.py and blitz_people.py (video videos/04-blitz).

    python3 tools/textures/make_textures_blitz.py                # everything
    python3 tools/textures/make_textures_blitz.py faces          # only some groups: outfits faces world signs

No flags, no brand or agency logos (the shoulder patch is a plain pine-tree badge, the record book is a generic
"BUCH DER REKORDE").
"""
import math
import random
import sys
import time

from PIL import ImageDraw

from toolkit import (BC, Canvas, hx, mul, mula, finish, folds, shine, buttons, text, body_parts, check_big, stitch,
                     stripes_h, florals, leg, ribbing, FACE_W, FACE_H, OUT)
from faces import faceset, BLK, WHT, MOUTH, TEETH, TONGUE, E, eye_open, brows, open_mouth, blush

P = "rs_"
SHIRT = "#A9B28E"                    # ranger shirt: grey-green
SHIRT_D = "#8A9472"
OLIVE = "#57623C"                    # ranger trousers: olive
TIE = "#2F4A30"
GOLD = "#D8B048"
LEATHER = "#6E4424"
SKIN = "#E8B48A"
# expressions per character (blitz_people.py uses the same lists: keep them identical)
ROY_EXPRS = ["neutral", "smile", "proud", "shock", "scared", "worried", "suspicious", "determined", "sad", "closed",
             "talk", "laugh", "sootshock", "dazed", "sootgrin", "grimace"]
RNG_EXPRS = ["neutral", "smile", "shock", "scared", "worried", "laugh", "closed", "curious", "talk", "sad"]
VIS_EXPRS = ["neutral", "smile", "shock", "scared", "worried", "laugh", "closed", "curious", "talk", "sad",
             "excited"]
CLOUD_EXPRS = ["mean", "grin"]


# =============================================================================== the rangers
def _pocket(c, x, z, w, h, col, btn=GOLD):
    """Shirt chest pocket with a scalloped flap and one button."""
    c.rect(x - w / 2, z + h / 2, x + w / 2, z - h / 2, mul(col, 0.95), r=0.01)
    c.rect(x - w / 2, z + h / 2, x + w / 2, z - h / 2, None, r=0.01, outline=mul(col, 0.72), width=0.005)
    c.poly([(x - w / 2 - 0.006, z + h / 2 + 0.012), (x + w / 2 + 0.006, z + h / 2 + 0.012),
            (x + w / 2 + 0.006, z + h / 2 - 0.03), (x, z + h / 2 - 0.05), (x - w / 2 - 0.006, z + h / 2 - 0.03)],
           mul(col, 0.88))
    buttons(c, x, [z + h / 2 - 0.032], col=btn, r=0.01, hole=False)


def _badge(c, x, z, k=1.0):
    """Gold ranger badge: a shield with a darker rim and a little pine tree stamped in the middle (no real
    emblem)."""
    pts = [(x - 0.045 * k, z + 0.05 * k), (x, z + 0.062 * k), (x + 0.045 * k, z + 0.05 * k),
           (x + 0.042 * k, z - 0.01 * k), (x, z - 0.06 * k), (x - 0.042 * k, z - 0.01 * k)]
    c.poly(pts, hx("#8A6A20"))
    c.poly([(px * 0.82 + x * 0.18, pz * 0.82 + z * 0.18) for px, pz in pts], hx(GOLD))
    c.poly([(x, z + 0.03 * k), (x - 0.018 * k, z - 0.012 * k), (x + 0.018 * k, z - 0.012 * k)], hx("#8A6A20"))
    c.rect(x - 0.004 * k, z - 0.012 * k, x + 0.004 * k, z - 0.025 * k, hx("#8A6A20"))
    c.ell(x - 0.02 * k, z + 0.035 * k, 0.008 * k, 0.012 * k, (255, 255, 255, 150))


def _patch(c, x, z, r=0.07):
    """Generic park shoulder patch: a round badge with a pine tree in front of a mountain."""
    c.ell(x, z, r, r * 1.15, hx("#6A4A2A"))
    c.ell(x, z, r * 0.86, r * 1.0, hx("#E8DDB8"))
    c.poly([(x - r * 0.8, z - r * 0.35), (x - r * 0.1, z + r * 0.55), (x + r * 0.75, z - r * 0.35)], hx("#7AA0C8"))
    c.poly([(x - r * 0.25, z + r * 0.18), (x - r * 0.1, z + r * 0.55), (x + r * 0.05, z + r * 0.18)], hx("#F4F4F0"))
    c.poly([(x + r * 0.15, z + r * 0.45), (x - r * 0.12, z - r * 0.42), (x + r * 0.42, z - r * 0.42)], hx("#2E6A3A"))
    c.rect(x - r * 0.85, z - r * 0.38, x + r * 0.85, z - r * 0.75, hx("#4A7A3A"))


def ranger():
    """Ranger uniform (1940s-70s look): grey-green shirt with two flapped chest pockets, the gold badge over the
    left pocket, a blank brass name bar on the right one, a dark green tie, a brown leather belt with a brass
    buckle; shoulder patch on the sleeves; olive trousers with a side seam, brown boots."""
    def front(c, w):
        c.rect(-0.025, 0.37, 0.025, -0.37, mul(SHIRT, 0.93))                                # button placket
        buttons(c, 0.0, [0.12, 0.0, -0.12, -0.22], col="#D8D4C0", r=0.011)
        for sx in (-1, 1):
            _pocket(c, sx * 0.17, 0.14, 0.15, 0.15, SHIRT)
            c.poly([(sx * 0.02, 0.37), (sx * 0.15, 0.37), (sx * 0.07, 0.3)], mul(SHIRT, 1.06))   # collar points
            c.line([(sx * 0.02, 0.37), (sx * 0.07, 0.3), (sx * 0.15, 0.37)], mul(SHIRT, 0.7), 0.005)
        c.poly([(-0.028, 0.35), (0.028, 0.35), (0.036, 0.0), (0.0, -0.05), (-0.036, 0.0)], hx(TIE))     # tie
        c.poly([(-0.03, 0.37), (0.03, 0.37), (0.022, 0.33), (-0.022, 0.33)], mul(TIE, 0.8))           # knot
        c.line([(-0.02, 0.2), (0.02, 0.17)], mul(TIE, 1.25), 0.006)
        _badge(c, 0.17, 0.26)                                                               # badge (her left chest)
        c.rect(-0.23, 0.245, -0.11, 0.225, hx("#C8A050"), r=0.004)                           # name bar (blank)
        c.rect(-0.37, -0.25, 0.37, -0.31, hx(LEATHER))                                      # belt
        c.rect(-0.04, -0.24, 0.04, -0.32, hx(GOLD), r=0.008)
        c.rect(-0.025, -0.255, 0.025, -0.305, hx("#8A6A20"), r=0.006)
        c.rect(-0.37, -0.31, 0.37, -0.37, hx(OLIVE))                                        # trousers top
        folds(c, [[(-0.3, 0.05), (-0.26, -0.22)], [(0.3, 0.02), (0.27, -0.22)], [(-0.12, -0.05), (-0.05, -0.2)]],
              col=(0, 0, 0, 45))

    def back(c, w):
        c.line([(-0.37, 0.25), (0.37, 0.25)], mul(SHIRT, 0.78), 0.006)                      # yoke
        c.line([(0.0, 0.25), (0.0, -0.25)], mul(SHIRT, 0.86), 0.012)                        # box pleat
        c.rect(-0.37, -0.25, 0.37, -0.31, hx(LEATHER))
        c.rect(-0.37, -0.31, 0.37, -0.37, hx(OLIVE))
        folds(c, [[(-0.2, 0.15), (-0.14, -0.22)], [(0.22, 0.12), (0.15, -0.22)]], col=(0, 0, 0, 45))

    def side(c, w):
        c.line([(0, 0.37), (0, -0.25)], mul(SHIRT, 0.8), 0.008)
        c.rect(-w / 2, -0.25, w / 2, -0.31, hx(LEATHER))
        c.rect(-w / 2, -0.31, w / 2, -0.37, hx(OLIVE))

    def sleeve(c, w):
        c.rect(-w / 2, 0.37, w / 2, 0.3, mul(SHIRT, 0.9))                                   # shoulder strap
        c.ell(0, 0.335, 0.018, 0.018, hx("#D8D4C0"))
        _patch(c, 0.0, 0.16, r=0.075)
        c.rect(-w / 2, -0.28, w / 2, -0.33, mul(SHIRT, 0.86))                               # cuff
        buttons(c, 0.1, [-0.305], col="#D8D4C0", r=0.009)
        folds(c, [[(-0.12, -0.02), (0.1, -0.06)], [(-0.1, -0.16), (0.12, -0.2)]], col=(0, 0, 0, 40))

    body_parts(f"{P}rng", SHIRT, front, back, side, sleeve, seed=601)
    c = BC(0.36, 0.62, 420, hx(OLIVE))                                                       # trousers + boots
    c.line([(0.0, 0.31), (0.0, -0.31)], mul(OLIVE, 0.76), 0.008)
    stitch(c, [(-0.165, 0.31), (-0.165, -0.2)], mul(OLIVE, 0.7), w=0.004)
    c.rect(-0.16, 0.24, -0.04, 0.1, mul(OLIVE, 0.92), r=0.012)                              # cargo pocket
    c.rect(-0.16, 0.24, -0.04, 0.2, mul(OLIVE, 0.8))
    c.rect(-0.18, -0.2, 0.18, -0.31, hx("#5A3418"))                                         # boots
    c.rect(-0.18, -0.2, 0.18, -0.225, hx("#3A2010"))
    for z in (-0.24, -0.27):
        c.line([(-0.06, z), (0.06, z - 0.012)], hx("#C8B090"), 0.005)                      # laces
    folds(c, [[(-0.12, 0.0), (0.1, -0.05)], [(-0.14, 0.18), (0.08, 0.15)]], col=(0, 0, 0, 50))
    finish(c, 5, 602, top=1.05, bottom=0.9)
    c.save(f"{P}rng_leg.png")


# =============================================================================== visitors (1970s)
def visitors():
    """Six park visitors: 0 red plaid flannel + jeans; 1 yellow raincoat with toggles; 2 kid in a striped tee
    and shorts; 3 hiker in a teal windbreaker with backpack straps and khaki shorts; 4 floral summer dress;
    5 old man in a brown cardigan over a white shirt, grey slacks."""
    # 0: plaid
    red = "#B8322E"

    def v0(c, w):
        check_big(c, w, 0.74, red, "#3A1A1A", step=0.12)
        if w > 0.5:
            c.poly([(-0.1, 0.37), (0.0, 0.29), (0.1, 0.37)], hx("#F0E8D8"))
            buttons(c, 0.0, [0.22, 0.1, -0.02, -0.14], col="#F2ECDC", r=0.011)
            for sx in (-1, 1):
                c.rect(sx * 0.1, 0.22, sx * 0.24, 0.1, hx("#3A1A1A", 60), r=0.01)
        c.rect(-w / 2, -0.32, w / 2, -0.37, hx("#2E4A78"))

    body_parts(f"{P}vis0", red, v0, v0, v0, lambda c, w: check_big(c, w, 0.74, red, "#3A1A1A", step=0.12),
               seed=611)
    leg(f"{P}vis0", "#2E4A78", denim=True, cuff="#4A6A98", seed=612)

    # 1: yellow raincoat
    yel = "#F2C230"

    def v1(c, w):
        c.rect(-0.02, 0.37, 0.02, -0.37, mul(yel, 0.85))
        for z in (0.2, 0.05, -0.1, -0.25):
            c.rect(-0.05, z + 0.012, 0.05, z - 0.012, hx("#6A4A2A"), r=0.01)                 # toggles
        for sx in (-1, 1):
            c.rect(sx * 0.12, -0.08, sx * 0.28, -0.2, mul(yel, 0.88), r=0.02)
            c.rect(sx * 0.12, -0.08, sx * 0.28, -0.11, mul(yel, 0.78))
        shine(c, [[(-0.25, 0.3), (-0.2, -0.3)]], col=(255, 255, 255, 70))

    def v1b(c, w):
        c.line([(-w / 2, 0.3), (w / 2, 0.3)], mul(yel, 0.8), 0.008)
        shine(c, [[(-0.1, 0.3), (-0.05, -0.3)]], col=(255, 255, 255, 60))

    def v1s(c, w):
        c.rect(-w / 2, -0.27, w / 2, -0.33, mul(yel, 0.85))
        shine(c, [[(-0.05, 0.3), (-0.03, -0.25)]], col=(255, 255, 255, 60))

    body_parts(f"{P}vis1", yel, v1, v1b, v1b, v1s, seed=621)
    leg(f"{P}vis1", "#3A3E4A", seed=622)

    # 2: kid, striped tee, shorts
    def v2(c, w):
        stripes_h(c, w, 0.74, "#2E6AC8", step=0.09, t=0.04)
        if w > 0.5:
            c.ell(0, 0.37, 0.11, 0.05, mul("#F4F0E6", 0.9))
        c.rect(-w / 2, -0.33, w / 2, -0.37, hx("#8A6A3A"))

    body_parts(f"{P}vis2", "#F4F0E6", v2, v2, v2, lambda c, w: stripes_h(c, w, 0.74, "#2E6AC8", step=0.09, t=0.04),
               seed=631)
    leg(f"{P}vis2", "#8A6A3A", shorts=-0.02, skin=SKIN, seed=632)

    # 3: hiker, teal windbreaker
    teal = "#2E8A8A"

    def v3(c, w):
        c.line([(0.0, 0.37), (0.0, -0.37)], hx("#C8CCD0"), 0.012)                             # zip
        c.rect(-0.37, 0.12, 0.37, 0.02, mul(teal, 1.2))                                     # chest band
        for sx in (-1, 1):
            c.rect(sx * 0.14, 0.37, sx * 0.2, -0.37, hx("#3A3A40"))                          # backpack straps
            c.rect(sx * 0.13, 0.0, sx * 0.21, -0.03, hx("#C8A030"))
        ribbing(c, -0.37, 0.37, -0.31, -0.37, teal)

    def v3b(c, w):
        c.rect(-0.3, 0.33, 0.3, -0.3, hx("#B8502A"), r=0.04)                                 # backpack
        c.rect(-0.22, 0.05, 0.22, -0.2, mul("#B8502A", 0.85), r=0.03)
        c.line([(-0.22, 0.05), (0.22, 0.05)], hx("#3A3A40"), 0.012)

    body_parts(f"{P}vis3", teal, v3, v3b, None, lambda c, w: ribbing(c, -w / 2, w / 2, -0.29, -0.35, teal),
               seed=641)
    leg(f"{P}vis3", "#B8A070", shorts=0.0, skin="#D89A70", seed=642)

    # 4: floral dress
    dress = "#E86A8A"

    def v4(c, w):
        florals(c, w, 0.74, seed=7, cols=("#FFF2F6", "#F6D35A", "#7AC0E8"), leaf="#3A8A4A", step=0.1)
        if w > 0.5:
            c.ell(0, 0.37, 0.12, 0.06, hx("#F0C8A4"))
            c.rect(-0.37, -0.12, 0.37, -0.16, hx("#FFF2F6"))                                 # waist ribbon

    body_parts(f"{P}vis4", dress, v4, v4, v4, None, seed=651)
    c = BC(0.36, 0.62, 420, hx(dress))                                                       # skirt to the knee
    florals(c, 0.36, 0.62, seed=8, cols=("#FFF2F6", "#F6D35A", "#7AC0E8"), leaf="#3A8A4A", step=0.1)
    c.rect(-0.18, -0.05, 0.18, -0.31, hx("#F0C8A4"))
    c.rect(-0.18, -0.25, 0.18, -0.31, hx("#E8E2D8"))                                         # white sandals
    finish(c, 5, 652, top=1.05, bottom=0.9)
    c.save(f"{P}vis4_leg.png")

    # 5: old man, cardigan
    brown = "#8A5A3A"

    def v5(c, w):
        if w > 0.5:
            c.poly([(-0.12, 0.37), (0.12, 0.37), (0.0, 0.02)], hx("#F2F0EA"))
            c.poly([(-0.022, 0.33), (0.022, 0.33), (0.03, 0.12), (0.0, 0.08), (-0.03, 0.12)], hx("#2E4A78"))
            buttons(c, 0.0, [-0.02, -0.12, -0.22], col="#4A2E1E", r=0.012, hole=False)
            for sx in (-1, 1):
                c.rect(sx * 0.12, -0.12, sx * 0.26, -0.24, mul(brown, 0.9), r=0.01)
        ribbing(c, -w / 2, w / 2, -0.3, -0.37, brown)

    body_parts(f"{P}vis5", brown, v5, lambda c, w: ribbing(c, -w / 2, w / 2, -0.3, -0.37, brown), None,
               lambda c, w: ribbing(c, -w / 2, w / 2, -0.29, -0.35, brown), seed=661)
    leg(f"{P}vis5", "#7A7E86", pleats=True, seed=662)


# =============================================================================== faces
def faces():
    faceset("rs_roy", [e for e in ROY_EXPRS if e not in ("sootshock", "dazed", "sootgrin", "grimace")],
            cheeks="#F0A090")
    for e in ("sootshock", "dazed", "sootgrin", "grimace"):
        roy_special(e)
    faceset("rs_rngm", RNG_EXPRS, stache="#5A3A22")
    faceset("rs_rngf", RNG_EXPRS, lashes=True, lips="#C8506A", cheeks="#FF9AB0")
    faceset("rs_visa", VIS_EXPRS, cheeks="#F09080")
    faceset("rs_visb", VIS_EXPRS, lashes=True, lips="#C8506A", cheeks="#FF9AB0")
    faceset("rs_kid", VIS_EXPRS, frk=True)
    faceset("rs_old", VIS_EXPRS, stache="#E8E4DC", cheeks="#F09080")
    cloud_faces()


def _soot(c, seed=3, a=150):
    """Black soot smudges on the face (after a strike): blotches on the cheeks, forehead and nose."""
    r = random.Random(seed)
    for x, z, rx, rz in ((-0.15, -0.03, 0.05, 0.03), (0.16, 0.0, 0.045, 0.028), (0.03, 0.15, 0.07, 0.022),
                         (-0.06, -0.12, 0.035, 0.02), (0.1, -0.13, 0.03, 0.018)):
        c.ell(x + r.uniform(-0.01, 0.01), z + r.uniform(-0.01, 0.01), rx, rz, hx("#2A2624", a))
    for _ in range(14):
        c.ell(r.uniform(-0.2, 0.2), r.uniform(-0.15, 0.16), 0.008, 0.008, hx("#1A1614", a + 40))


def _spiral(c, x, z, r=0.05, turns=2.2):
    pts = []
    n = 40
    for i in range(n + 1):
        t = i / n
        a = t * turns * 2 * math.pi
        rr = r * (0.15 + 0.85 * t)
        pts.append((x + rr * math.cos(a), z + rr * math.sin(a) * 1.2))
    c.line(pts, BLK, 0.011, joint=None)


def roy_special(e):
    """Roy's strike faces: sootshock (white round eyes, open mouth, soot) | dazed (spiral eyes, wobbly smile,
    soot) | sootgrin (happy closed eyes, big grin with teeth, soot: 'all fine!') | grimace (eyes squeezed shut,
    clenched teeth: beating out the flames)."""
    c = Canvas(FACE_W, FACE_H, 1024)
    for sx in (-1, 1):
        c.ell(sx * 0.15, -0.04, 0.045, 0.026, hx("#F0A090", 120))
    if e != "grimace":
        _soot(c, seed={"sootshock": 3, "dazed": 4, "sootgrin": 5}[e])
    if e == "sootshock":
        for sx in (-1, 1):
            c.ell(sx * E, 0.04, 0.058, 0.074, WHT, outline=BLK, width=0.01)
            c.ell(sx * E, 0.04, 0.016, 0.019, BLK)
        brows(c, -6, z=0.165)
        c.ell(0, -0.085, 0.04, 0.055, MOUTH, outline=BLK, width=0.008)
    elif e == "dazed":
        for sx in (-1, 1):
            c.ell(sx * E, 0.035, 0.055, 0.065, WHT, outline=BLK, width=0.008)
            _spiral(c, sx * E, 0.035, r=0.045, turns=2.4 if sx > 0 else -2.4)
        brows(c, 14, z=0.15)
        pts = [(-0.07 + 0.14 * i / 10, -0.07 + 0.014 * math.sin(i * 1.4)) for i in range(11)]
        c.line(pts, BLK, 0.013, joint=None)
        c.ell(0.05, -0.095, 0.018, 0.022, TONGUE)                                          # tongue out a little
    elif e == "sootgrin":
        for sx in (-1, 1):
            c.line(c.arc_pts(sx * E, 0.02, 0.048, 0.042, 20, 160), BLK, 0.017)
        brows(c, 10, z=0.15)
        open_mouth(c, -0.045, 0.2, 0.1, teeth=True, tongue=True)
        blush(c, 70)
    elif e == "grimace":
        for sx in (-1, 1):
            c.line([(sx * E - 0.05, 0.065), (sx * E + 0.03 * sx, 0.035), (sx * E - 0.05, 0.005)] if sx < 0 else
                   [(sx * E + 0.05, 0.065), (sx * E - 0.03, 0.035), (sx * E + 0.05, 0.005)], BLK, 0.017)
        brows(c, -22, z=0.12, w=0.11, t=0.03)
        c.rect(-0.085, -0.045, 0.085, -0.11, MOUTH, r=0.012)
        c.rect(-0.078, -0.05, 0.078, -0.105, TEETH, r=0.01)
        c.line([(-0.078, -0.077), (0.078, -0.077)], BLK, 0.006)
        for k in range(5):
            x = -0.06 + k * 0.03
            c.line([(x, -0.05), (x, -0.105)], hx("#9A9AA0"), 0.004)
        c.rect(-0.085, -0.045, 0.085, -0.11, None, r=0.012, outline=BLK, width=0.008)
        c.poly([(0.19, 0.12), (0.17, 0.07), (0.175, 0.055), (0.205, 0.055), (0.21, 0.07)], hx("#8AD0FF", 230))
    c.save(f"face_rs_roy_{e}.png")


def cloud_faces():
    """Faces of the cheeky thunder cloud (1.6 x 1.0 m decal, transparent): big white eyes with black pupils
    looking down-left, heavy brows; mean = brows in a V, a sly grin; grin = a wide toothy grin."""
    for e in CLOUD_EXPRS:
        c = Canvas(1.6, 1.0, 768)
        for sx in (-1, 1):
            c.ell(sx * 0.32, 0.1, 0.2, 0.22, WHT, outline=BLK, width=0.03)
            c.ell(sx * 0.32 - 0.06, 0.05, 0.09, 0.11, BLK)
            c.ell(sx * 0.32 - 0.03, 0.1, 0.03, 0.035, WHT)
            ang = -24 * sx if e == "mean" else 10 * sx
            dx, dz = math.cos(math.radians(ang)) * 0.2, math.sin(math.radians(ang)) * 0.2
            c.line([(sx * 0.32 - dx, 0.36 - dz), (sx * 0.32 + dx, 0.36 + dz)], BLK, 0.07)
        if e == "mean":
            pts = c.arc_pts(0.05, -0.22, 0.28, 0.12, 200, 340)
            c.poly([pts[0]] + pts + [pts[-1]], MOUTH)
            c.line(pts, BLK, 0.03)
            c.rect(-0.12, -0.24, 0.22, -0.28, TEETH)
        else:
            pts = [(-0.36, -0.16)] + c.arc_pts(0, -0.16, 0.36, 0.22, 180, 360)[1:]
            c.poly(pts, MOUTH)
            c.rect(-0.3, -0.16, 0.3, -0.22, TEETH)
            c.line(pts + [pts[0]], BLK, 0.03)
        c.save(f"{P}cloud_{e}.png")


# =============================================================================== world
def world():
    road()
    forest_floor()
    meadow()
    gravel()
    trail()
    bark()


def road():
    """Mountain road (7 x 14 m, runs along the image height): grey asphalt, white edge lines, a double yellow
    centre line, patches and cracks."""
    r = random.Random(71)
    c = BC(7.0, 14.0, 512, hx("#555A62"))
    for _ in range(260):
        c.ell(r.uniform(-3.5, 3.5), r.uniform(-7, 7), r.uniform(0.05, 0.25), r.uniform(0.05, 0.2),
              mula(r.choice(["#4A4E56", "#62666E", "#5A5E66"]), 1.0, 160))
    for _ in range(6):
        x, z = r.uniform(-3, 3), r.uniform(-6, 6)
        c.rect(x - 0.6, z + 0.5, x + 0.6, z - 0.5, hx("#4C5058"), r=0.05)
    for sx in (-1, 1):
        c.rect(sx * 3.15, 7, sx * 3.0, -7, hx("#EEEDE6"))
        c.rect(sx * 0.12, 7, sx * 0.04, -7, hx("#E8B830"))
    for _ in range(5):
        x0, z0 = r.uniform(-3, 3), r.uniform(-6, 6)
        pts = [(x0, z0)]
        for k in range(5):
            pts.append((pts[-1][0] + r.uniform(-0.3, 0.3), pts[-1][1] + r.uniform(0.15, 0.4)))
        c.line(pts, hx("#3E4248"), 0.025)
    finish(c, 5, 72, sides=False)
    c.save(f"{P}road.png")


def forest_floor():
    """Forest floor (12 x 12 m): dark green grass, moss, brown leaf litter and pine needles, small stones."""
    r = random.Random(73)
    c = BC(12.0, 12.0, 1024, hx("#4E8A3A"))
    for _ in range(220):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.2, 0.8), r.uniform(0.15, 0.5),
              mula(r.choice(["#5E9A42", "#3E7A32", "#6AA048", "#7A6A3A"]), 1.0, 130))
    for _ in range(500):
        x, z = r.uniform(-6, 6), r.uniform(-6, 6)
        c.ell(x, z, 0.06, 0.035, mula(r.choice(["#9A6A2A", "#B8802A", "#7A4A22", "#C89A3A"]), 1.0, 170))
    for _ in range(60):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), 0.06, 0.05, hx("#8A8A86"))
    finish(c, 6, 74, sides=False)
    c.save(f"{P}forest.png")


def meadow():
    """Meadow grass (12 x 12 m) for clearings and yards: bright green patches, little white and yellow flowers."""
    r = random.Random(75)
    c = BC(12.0, 12.0, 1024, hx("#62B040"))
    for _ in range(200):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.2, 0.7), r.uniform(0.15, 0.45),
              mula(r.choice(["#72C04A", "#58A038", "#4E9434", "#7CC856"]), 1.0, 140))
    for _ in range(260):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), 0.035, 0.035, hx(r.choice(["#FFFFFF", "#F6D84A", "#F2F0E8"])))
    finish(c, 6, 76, sides=False)
    c.save(f"{P}meadow.png")


def gravel():
    """Gravel parking lot (12 x 12 m): warm grey with pebbles."""
    r = random.Random(77)
    c = BC(12.0, 12.0, 768, hx("#A8A294"))
    for _ in range(1600):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.02, 0.06), r.uniform(0.02, 0.05),
              hx(r.choice(["#8A8478", "#BCB6A8", "#9A9488", "#C8C2B4"])))
    finish(c, 6, 78, sides=False)
    c.save(f"{P}gravel.png")


def trail():
    """Dirt trail (2.4 x 10 m, along the image height): packed brown earth, roots, stones, grassy edges."""
    r = random.Random(79)
    c = BC(2.4, 10.0, 384, hx("#8A6A44"))
    for _ in range(200):
        c.ell(r.uniform(-1.2, 1.2), r.uniform(-5, 5), r.uniform(0.02, 0.06), r.uniform(0.02, 0.05),
              hx(r.choice(["#6A4E30", "#A08060", "#7A7A72"])))
    for sx in (-1, 1):
        for _ in range(60):
            c.ell(sx * 1.15, r.uniform(-5, 5), r.uniform(0.1, 0.25), r.uniform(0.1, 0.3), hx("#4E8A3A"))
    finish(c, 5, 80, sides=False)
    c.save(f"{P}trail.png")


def bark():
    """Tree bark (wraps a trunk): grey-brown with vertical furrows."""
    r = random.Random(81)
    c = BC(1.0, 2.0, 256, hx("#6A5444"))
    for _ in range(40):
        x = r.uniform(-0.5, 0.5)
        c.line([(x, -1.0), (x + r.uniform(-0.05, 0.05), 1.0)], hx("#4A3A2E"), r.uniform(0.01, 0.03))
    finish(c, 5, 82, sides=False)
    c.save(f"{P}bark.png")


# =============================================================================== signs and paper
def signs():
    wood_sign(f"{P}parksign", 4.2, 1.3, ["SHENANDOAH", "NATIONAL PARK"], [0.5, 0.26])
    wood_sign(f"{P}stationsign", 3.0, 0.9, ["RANGER STATION"], [0.42])
    wood_sign(f"{P}lookoutsign", 1.4, 0.5, ["LOOKOUT TOWER"], [0.2])
    wood_sign(f"{P}pondsign", 1.4, 0.5, ["FISHING POND"], [0.2])
    panorama()
    park_map()
    book()
    plaque()
    poster()
    pictures()
    burn()
    rain_window()


def wood_sign(name, w, h, lines, sizes):
    """Carved park sign: brown planks, a darker frame, cream letters with a dark outline."""
    c = BC(w, h, 1024, hx("#7A4E2A"))
    n = max(2, int(h / 0.22))
    for k in range(1, n):
        z = h / 2 - k * h / n
        c.line([(-w / 2, z), (w / 2, z)], hx("#5E3A1E"), 0.012)
    r = random.Random(sum(map(ord, name)))
    for _ in range(30):
        x, z = r.uniform(-w / 2, w / 2), r.uniform(-h / 2, h / 2)
        c.line([(x, z), (x + r.uniform(0.2, 0.6), z + r.uniform(-0.01, 0.01))], hx("#6A4224"), 0.006)
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#4A2C14"), width=0.06)
    tot = sum(sizes) * 1.25
    z = tot / 2
    for t, s in zip(lines, sizes):
        z -= s * 0.62
        text(c, 0, z, t, s, hx("#F2E6C4"), maxw=w * 0.86, stroke=0.012, stroke_col=hx("#3A2210"))
        z -= s * 0.63
    finish(c, 6, sum(map(ord, name)) % 97, sides=False)
    c.save(f"{name}.png")


def panorama():
    """Overlook info board (1.6 x 0.8 m): 'BLUE RIDGE' over a drawing of the layered ridges with little labels."""
    c = BC(1.6, 0.8, 1024, hx("#F2EAD6"))
    for k, (col, base) in enumerate((("#9AB4D8", 0.05), ("#7A9AC8", -0.06), ("#5A7AA8", -0.16), ("#3E6A4A", -0.26))):
        pts = [(-0.8, -0.4)]
        for i in range(17):
            x = -0.8 + i * 0.1
            pts.append((x, base + 0.06 * math.sin(i * 0.9 + k) + 0.04 * math.sin(i * 2.1 + k * 2)))
        pts.append((0.8, -0.4))
        c.poly(pts, hx(col))
    text(c, 0, 0.3, "BLUE RIDGE", 0.11, hx("#2A3A5A"), maxw=1.2)
    for x, z, t in ((-0.5, 0.12, "Hawksbill"), (0.1, 0.06, "Stony Man"), (0.5, 0.1, "Old Rag")):
        c.line([(x, z - 0.02), (x, z - 0.08)], hx("#2A3A5A"), 0.004)
        text(c, x, z, t, 0.035, hx("#2A3A5A"))
    c.rect(-0.8, 0.4, 0.8, -0.4, None, outline=hx("#5E3A1E"), width=0.03)
    finish(c, 4, 84, sides=False, top=1.02, bottom=0.95)
    c.save(f"{P}panorama.png")


def park_map():
    """Wall map of the park (1.6 x 1.1 m): green forest, the winding SKYLINE DRIVE in red, the lookout tower,
    the pond, little pine icons, 'SHENANDOAH' title and a red pin at the ranger station."""
    r = random.Random(85)
    c = BC(1.6, 1.1, 1024, hx("#EDE4CC"))
    c.rect(-0.75, 0.42, 0.75, -0.5, hx("#9AC878"))
    for _ in range(90):
        x, z = r.uniform(-0.72, 0.72), r.uniform(-0.47, 0.39)
        c.poly([(x, z + 0.03), (x - 0.015, z - 0.01), (x + 0.015, z - 0.01)], hx("#3E7A44"))
    pts = [(-0.75, -0.3 + 0.1 * math.sin(i * 0.8)) if i == 0 else (-0.75 + i * 0.1, -0.3 + 0.25 * i / 15 +
                                                                   0.08 * math.sin(i * 0.8)) for i in range(16)]
    c.line(pts, hx("#C8302A"), 0.018)
    c.ell(0.22, 0.25, 0.08, 0.05, hx("#5A9AD0"))                                                  # pond
    c.rect(-0.15, 0.3, -0.11, 0.2, hx("#6A4A2A"))                                                  # tower
    c.poly([(-0.17, 0.3), (-0.13, 0.35), (-0.09, 0.3)], hx("#6A4A2A"))
    c.ell(0.12, -0.12, 0.022, 0.022, hx("#D8201A"))
    text(c, 0, 0.48, "SHENANDOAH", 0.08, hx("#2A3A2A"))
    text(c, 0.35, -0.38, "SKYLINE DRIVE", 0.045, hx("#8A2A20"))
    c.rect(-0.8, 0.55, 0.8, -0.55, None, outline=hx("#6A4A2A"), width=0.03)
    finish(c, 4, 86, sides=False, top=1.02, bottom=0.95)
    c.save(f"{P}parkmap.png")


def book():
    """The generic record book: red cover 'BUCH DER REKORDE' with a gold star (1.0 x 1.3 m), and the open
    page spread (1.6 x 1.0 m): a drawing of a ranger with seven lightning bolts, '7 BLITZE', the years."""
    c = BC(1.0, 1.3, 768, hx("#B8201E"))
    c.rect(-0.46, 0.6, 0.46, -0.6, None, outline=hx("#E8C048"), width=0.02)
    text(c, 0, 0.36, "BUCH DER", 0.12, hx("#F6D35A"), maxw=0.8)
    text(c, 0, 0.2, "REKORDE", 0.16, hx("#F6D35A"), maxw=0.84)
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        rr = 0.2 if k % 2 == 0 else 0.08
        pts.append((math.cos(a) * rr, -0.2 + math.sin(a) * rr))
    c.poly(pts, hx("#F6D35A"))
    finish(c, 4, 88, sides=False)
    c.save(f"{P}book_cover.png")
    c = BC(1.6, 1.0, 1024, hx("#F6F0E0"))
    c.line([(0, 0.5), (0, -0.5)], hx("#C8BEA8"), 0.012)
    text(c, -0.4, 0.38, "7 BLITZE", 0.11, hx("#B8201E"), maxw=0.65)
    ink = hx("#2A2A2E")
    c.rect(-0.47, 0.1, -0.33, -0.25, hx("#A9B28E"))                                              # little ranger
    c.rect(-0.45, 0.22, -0.35, 0.1, hx("#E8B48A"))
    c.rect(-0.52, 0.25, -0.28, 0.225, hx("#8A6A3A"))
    c.poly([(-0.46, 0.25), (-0.4, 0.33), (-0.34, 0.25)], hx("#8A6A3A"))
    for k in range(7):
        a = math.radians(200 - k * 34)
        x, z = -0.4 + math.cos(a) * 0.27, 0.0 + math.sin(a) * 0.27 + 0.05
        c.line([(x, z + 0.05), (x - 0.02, z), (x + 0.015, z), (x - 0.01, z - 0.05)], hx("#E8B020"), 0.012)
    text(c, -0.4, -0.38, "1942 – 1977", 0.06, ink)
    r = random.Random(89)
    for k in range(16):
        z = 0.38 - k * 0.05
        c.line([(0.08, z), (0.08 + r.uniform(0.5, 0.65), z)], hx("#7A7A80"), 0.008)
    finish(c, 3, 90, sides=False, top=1.02, bottom=0.96)
    c.save(f"{P}book_page.png")


def plaque():
    """Brass plaque in the glass case (0.6 x 0.24 m)."""
    c = BC(0.6, 0.24, 768, hx("#C8A050"))
    c.rect(-0.29, 0.11, 0.29, -0.11, None, outline=hx("#8A6A20"), width=0.01)
    text(c, 0, 0.045, "RANGER-HÜTE", 0.06, hx("#3A2A10"), maxw=0.52)
    text(c, 0, -0.04, "7 BLITZE · 1942 – 1977", 0.04, hx("#3A2A10"), maxw=0.52)
    shine(c, [[(-0.25, 0.08), (-0.1, -0.08)]], col=(255, 255, 255, 80))
    c.save(f"{P}plaque.png")


def poster():
    """Museum wall poster (1.2 x 1.6 m): '7x' and seven yellow bolts on dark blue, 'ÜBERLEBT!'."""
    c = BC(1.2, 1.6, 768, hx("#22305A"))
    text(c, 0, 0.55, "7 x", 0.36, hx("#F6D35A"), maxw=1.0, stroke=0.01, stroke_col=hx("#101830"))
    for k in range(7):
        x = -0.42 + (k % 4) * 0.28 + (0.14 if k >= 4 else 0.0)
        z = 0.12 - (k // 4) * 0.36
        c.poly([(x + 0.03, z + 0.13), (x - 0.06, z - 0.01), (x, z - 0.01), (x - 0.04, z - 0.14),
                (x + 0.07, z + 0.03), (x + 0.01, z + 0.03), (x + 0.05, z + 0.13)], hx("#F6D35A"))
    text(c, 0, -0.62, "ÜBERLEBT!", 0.16, hx("#FFFFFF"), maxw=1.0)
    finish(c, 4, 92, sides=False)
    c.save(f"{P}poster.png")


def pictures():
    """Two framed drawings for the museum wall: the lookout tower under a bolt, the green park truck."""
    c = BC(0.8, 0.6, 512, hx("#DDE8F4"))
    c.rect(-0.4, -0.15, 0.4, -0.3, hx("#4E8A3A"))
    c.rect(-0.08, 0.1, 0.08, -0.15, hx("#7A5A3A"))
    c.rect(-0.12, 0.18, 0.12, 0.08, hx("#C8A070"))
    c.poly([(-0.15, 0.18), (0.0, 0.26), (0.15, 0.18)], hx("#6A3A2A"))
    c.line([(0.25, 0.3), (0.12, 0.2), (0.2, 0.2), (0.03, 0.27)], hx("#F6D35A"), 0.015)
    c.save(f"{P}pic_tower.png")
    c = BC(0.8, 0.6, 512, hx("#F2E8D0"))
    c.rect(-0.4, -0.18, 0.4, -0.3, hx("#6A6E76"))
    c.rect(-0.28, 0.02, 0.22, -0.16, hx("#3E6A3A"), r=0.03)
    c.rect(-0.1, 0.14, 0.14, 0.0, hx("#3E6A3A"), r=0.03)
    c.rect(-0.06, 0.12, 0.1, 0.03, hx("#9ACCE8"))
    for x in (-0.18, 0.12):
        c.ell(x, -0.17, 0.06, 0.06, hx("#1A1A1E"))
    c.save(f"{P}pic_truck.png")


def burn():
    """Burn hole of the scorched hat (transparent decal 0.2 x 0.2 m): black hole, charred ring, brown halo."""
    c = Canvas(0.2, 0.2, 256)
    c.ell(0, 0, 0.09, 0.08, hx("#5A3A1E", 150))
    c.ell(0, 0, 0.065, 0.058, hx("#2A1A10", 230))
    c.ell(0.005, -0.004, 0.035, 0.03, hx("#0A0806"))
    c.save(f"{P}burn.png")


def rain_window():
    """Window seen from inside during the storm (1.2 x 1.2 m): stormy blue-grey sky, dark tree tops, rain
    streaks and drops on the glass."""
    r = random.Random(93)
    c = BC(1.2, 1.2, 512, hx("#5A6A84"))
    for k in range(12):
        z = 0.6 - k * 0.05
        c.rect(-0.6, z, 0.6, z - 0.05, mula("#7A8AA4", 1.0 - k * 0.03))
    for k in range(9):
        x = -0.6 + k * 0.15
        c.poly([(x - 0.12, -0.6), (x, -0.05 + r.uniform(-0.08, 0.08)), (x + 0.12, -0.6)], hx("#2E4A3A"))
    for _ in range(90):
        x, z = r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6)
        c.line([(x, z), (x - 0.02, z - r.uniform(0.05, 0.15))], hx("#C8D8F0", 150), 0.005)
    for _ in range(40):
        c.ell(r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 0.012, 0.016, hx("#DDE8FF", 140))
    c.save(f"{P}rainwin.png")


GROUPS = {"outfits": [ranger, visitors], "faces": [faces], "world": [world], "signs": [signs]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
