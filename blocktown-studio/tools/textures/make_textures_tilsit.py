"""Textures of the Tilsit 1807 world (prefix ti_): Napoleon, Marshal Berthier, French line soldiers, the rabbits'
faces, striped army tents, tricolour pennants, the imperial crest on the carriage, meadow and dirt track.
Used by tools/blender/lib/tilsit1807.py and tilsit_people.py (test clip videos/00-napoleon-test).

    python3 tools/textures/make_textures_tilsit.py             # everything
    python3 tools/textures/make_textures_tilsit.py faces       # only some groups: outfits faces world

Flags: the French tricolour is historically right for 1807. NEVER a historic German flag (style bible).
"""
import random
import sys
import time

from toolkit import (BC, Canvas, hx, mul, mula, finish, folds, buttons, text,
                     body_parts, leg, OUT)
from faces import faceset

P = "ti_"
GOLD = "#E3B23C"
GOLD_D = "#A87A1E"
WHITE = "#F1ECE0"                   # off-white (pure white burns out in full sun)
# expressions per character (tilsit_people.py uses the same lists)
NAPO_EXPRS = ["neutral", "proud", "smirk", "shock", "scared", "determined", "closed", "smile"]
BERTH_EXPRS = ["neutral", "proud", "smile", "shock", "determined", "closed"]
SOLD_EXPRS = ["neutral", "determined", "smile", "shock", "closed"]


# =============================================================================== Napoleon
def napoleon():
    """Grey redingote (open) over the green colonel-of-chasseurs coat with its red collar and red lapel piping,
    white waistcoat with gold buttons; white breeches and black riding boots up to the knee."""
    grey, grey_d = "#8A8C90", "#5E6064"
    green, red = "#1F5A3A", "#C8302A"

    def front(c, w):
        # the open grey coat on both sides, the green coat in the middle
        c.rect(-0.2, 0.37, 0.2, -0.37, hx(green))
        c.rect(-0.1, 0.3, 0.1, -0.2, hx(WHITE))                                   # waistcoat
        buttons(c, 0.0, [0.22, 0.12, 0.02, -0.08], col=GOLD, r=0.012)
        for sx in (-1, 1):
            c.poly([(sx * 0.1, 0.3), (sx * 0.2, 0.3), (sx * 0.2, -0.05), (sx * 0.1, -0.2)], mul(green, 0.92))
            c.line([(sx * 0.1, 0.3), (sx * 0.1, -0.2)], hx(red), 0.012)              # red piping of the lapels
            c.poly([(sx * 0.2, 0.37), (sx * 0.37, 0.37), (sx * 0.37, -0.37), (sx * 0.24, -0.37),
                    (sx * 0.2, 0.2)], hx(grey))                                       # redingote panels
            c.line([(sx * 0.2, 0.37), (sx * 0.2, 0.2), (sx * 0.24, -0.37)], hx(grey_d), 0.012)
            c.poly([(sx * 0.2, 0.37), (sx * 0.3, 0.37), (sx * 0.22, 0.2)], mul(grey, 1.12))   # turned-down collar
            buttons(c, sx * 0.3, [0.12, -0.02, -0.16], col="#3A3C40", r=0.012, hole=False)
        c.rect(-0.12, 0.37, 0.12, 0.31, hx(red))                                     # red standing collar
        c.ell(-0.07, 0.17, 0.035, 0.035, hx("#E8E2D4"))                              # Legion of Honour star
        c.ell(-0.07, 0.17, 0.018, 0.018, hx(red))
        c.rect(-0.2, -0.2, 0.2, -0.26, hx(WHITE))                                     # breeches top
        folds(c, [[(-0.32, 0.2), (-0.28, -0.3)], [(0.31, 0.15), (0.28, -0.3)]], col=(0, 0, 0, 45))

    def back(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx(grey))
        c.rect(-0.2, 0.37, 0.2, 0.28, mul(grey, 1.12))                               # cape collar
        c.line([(0, 0.05), (0, -0.37)], hx(grey_d), 0.012)                           # coat vent
        buttons(c, 0.0, [0.04], col="#3A3C40", r=0.014, hole=False)
        for sx in (-1, 1):
            buttons(c, sx * 0.08, [0.04], col="#3A3C40", r=0.012, hole=False)
        folds(c, [[(-0.2, 0.2), (-0.12, -0.35)], [(0.22, 0.18), (0.14, -0.35)]], col=(0, 0, 0, 45))

    def side(c, w):
        c.rect(-w / 2, 0.37, w / 2, -0.37, hx(grey))
        c.rect(-w / 2, -0.05, -0.04, -0.12, mul(grey, 0.85), r=0.01)               # pocket flap
        c.line([(0, 0.37), (0, -0.37)], hx(grey_d), 0.008)

    def sleeve(c, w):
        c.rect(-w / 2, 0.37, w / 2, -0.37, hx(grey))
        c.rect(-w / 2, -0.2, w / 2, -0.31, mul(grey, 1.1))                          # turned-back cuff
        c.rect(-w / 2, -0.31, w / 2, -0.37, hx(green))                              # green sleeve under it
        c.rect(-w / 2, -0.33, w / 2, -0.35, hx(red))
        c.line([(0, 0.37), (0, -0.2)], hx(grey_d), 0.006)

    body_parts(f"{P}napo", grey, front, back, side, sleeve, seed=301)
    leg(f"{P}napo", "#ECE6D8", shorts=-0.06, skin="#18181C", seam="#D8D0C0", seed=302)


# =============================================================================== Berthier
def berthier():
    """Marshal's dark blue coat with heavy gold oak-leaf embroidery on collar, front and cuffs; white waistcoat,
    white breeches, black boots."""
    blue = "#1C2A5A"

    def leaves(c, pts, s=0.022):
        for k, (x, z) in enumerate(pts):
            c.ell(x, z, s, s * 0.6, hx(GOLD))
            c.ell(x + s * 0.4, z + s * 0.2, s * 0.35, s * 0.2, hx(GOLD_D))

    def front(c, w):
        c.rect(-0.09, 0.3, 0.09, -0.2, hx(WHITE))
        buttons(c, 0.0, [0.2, 0.1, 0.0, -0.1], col=GOLD, r=0.011)
        c.rect(-0.14, 0.37, 0.14, 0.3, hx(blue))
        c.line([(-0.14, 0.31), (0.14, 0.31)], hx(GOLD), 0.012)                       # gold collar edge
        for sx in (-1, 1):
            c.line([(sx * 0.09, 0.3), (sx * 0.12, -0.37)], hx(GOLD), 0.016)          # embroidered front edges
            leaves(c, [(sx * 0.14, 0.2), (sx * 0.15, 0.06), (sx * 0.15, -0.08), (sx * 0.16, -0.22)])
            buttons(c, sx * 0.22, [0.18, 0.04, -0.1], col=GOLD, r=0.012)
        c.rect(-0.37, -0.2, -0.12, -0.27, hx("#F2F0EA"))                             # white sash (marshal)
        c.rect(0.12, -0.2, 0.37, -0.27, hx("#F2F0EA"))
        c.rect(-0.08, 0.37, 0.08, 0.33, hx(GOLD))
        c.ell(0.2, 0.22, 0.03, 0.03, hx("#E8E2D4"))                                  # order star
        folds(c, [[(-0.3, 0.2), (-0.26, -0.3)], [(0.3, 0.15), (0.27, -0.3)]], col=(0, 0, 0, 45))

    def back(c, w):
        c.line([(0, 0.0), (0, -0.37)], mul(blue, 0.75), 0.012)
        for sx in (-1, 1):
            c.line([(sx * 0.1, 0.0), (sx * 0.06, -0.37)], hx(GOLD), 0.012)
            buttons(c, sx * 0.08, [0.0], col=GOLD, r=0.014)
        c.rect(-0.37, -0.2, 0.37, -0.27, hx("#F2F0EA"))

    def side(c, w):
        c.rect(-w / 2, -0.2, w / 2, -0.27, hx("#F2F0EA"))
        leaves(c, [(-0.06, 0.1), (0.04, -0.06)], 0.018)

    def sleeve(c, w):
        c.rect(-w / 2, -0.22, w / 2, -0.37, mul(blue, 0.9))
        c.line([(-w / 2, -0.22), (w / 2, -0.22)], hx(GOLD), 0.016)
        leaves(c, [(-0.1, -0.29), (0.0, -0.3), (0.1, -0.29)], 0.02)

    body_parts(f"{P}berth", blue, front, back, side, sleeve, seed=311)
    leg(f"{P}berth", "#ECE6D8", shorts=-0.06, skin="#18181C", seam="#D8D0C0", seed=312)


# =============================================================================== line soldiers
def soldier():
    """French line infantry 1807: blue coat with white lapels and red collar, two white crossbelts (an X),
    white breeches and black gaiters."""
    blue, red = "#24407A", "#C8302A"

    def belts(c):
        c.line([(-0.33, 0.37), (0.33, -0.37)], hx(WHITE), 0.06)
        c.line([(0.33, 0.37), (-0.33, -0.37)], hx(WHITE), 0.06)
        c.rect(-0.04, 0.04, 0.04, -0.04, hx("#C8A050"), r=0.01)                    # brass plate

    def front(c, w):
        for sx in (-1, 1):
            c.poly([(sx * 0.03, 0.33), (sx * 0.16, 0.33), (sx * 0.14, -0.15), (sx * 0.03, -0.15)], hx(WHITE))
            buttons(c, sx * 0.13, [0.25, 0.15, 0.05, -0.05], col="#D8D8D0", r=0.01)
        c.rect(-0.16, 0.37, 0.16, 0.32, hx(red))
        belts(c)
        c.rect(-0.37, -0.3, 0.37, -0.37, mul(blue, 0.85))
        folds(c, [[(-0.3, 0.2), (-0.26, -0.3)], [(0.3, 0.15), (0.27, -0.3)]], col=(0, 0, 0, 45))

    def back(c, w):
        belts(c)
        c.rect(-0.2, -0.37, 0.2, -0.1, mul(blue, 0.9))
        c.line([(0, -0.1), (0, -0.37)], hx(red), 0.012)                              # coat tails

    def side(c, w):
        c.rect(-w / 2, 0.37, -0.04, -0.37, hx(WHITE))
        c.line([(0.0, 0.37), (0.0, -0.37)], mul(blue, 0.8), 0.008)

    def sleeve(c, w):
        c.rect(-w / 2, -0.24, w / 2, -0.37, hx(red))                                 # red cuffs
        c.rect(-w / 2, -0.24, w / 2, -0.26, hx(WHITE))
        c.rect(-w / 2, 0.37, w / 2, 0.27, hx(red))                                   # epaulette strap

    body_parts(f"{P}sold", blue, front, back, side, sleeve, seed=321)
    leg(f"{P}sold", "#ECE6D8", shorts=-0.1, skin="#1C1C22", seam="#D8D0C0", seed=322)


# =============================================================================== faces
def faces():
    faceset("ti_napo", NAPO_EXPRS)
    faceset("ti_berth", BERTH_EXPRS, cheeks="#F0A090")
    faceset("ti_sold", SOLD_EXPRS, stache="#3A2416")
    rabbit_faces()


def rabbit_faces():
    """Rabbit face decals (0.3 x 0.24 m): calm (big round eyes) and charge (angry little brows: the joke)."""
    for nm, brows in (("calm", False), ("charge", True)):
        c = Canvas(0.3, 0.24, 512)
        for sx in (-1, 1):
            c.ell(sx * 0.065, 0.025, 0.034, 0.04, hx("#17151C"))
            c.ell(sx * 0.065 + 0.012, 0.04, 0.011, 0.013, hx("#FFFFFF"))
            if brows:
                c.line([(sx * 0.03, 0.06), (sx * 0.1, 0.09)], hx("#3A2A20"), 0.014)
            for k in (-1, 0, 1):                                                     # whiskers
                c.line([(sx * 0.045, -0.04 + k * 0.012), (sx * 0.14, -0.03 + k * 0.03)], hx("#FFFFFF", 200),
                       0.004)
        c.poly([(-0.02, -0.02), (0.02, -0.02), (0.0, -0.045)], hx("#F08AA0"))         # nose
        c.line([(0, -0.045), (0, -0.06), (-0.02, -0.07)], hx("#3A2A20"), 0.006)
        c.line([(0, -0.06), (0.02, -0.07)], hx("#3A2A20"), 0.006)
        if brows:
            c.rect(-0.012, -0.07, 0.012, -0.09, hx("#FBFAF5"))                         # buck teeth
        c.save(f"{P}rabbit_{nm}.png")


# =============================================================================== world
def world():
    tent()
    tricolore()
    crest()
    meadow()
    track()


def tent():
    """Wide white / blue canvas stripes for the tents (repeats horizontally)."""
    c = BC(4.0, 3.0, 800, hx("#F2EEE4"))
    for k in range(8):
        if k % 2:
            c.rect(-2.0 + k * 0.5, 1.5, -1.5 + k * 0.5, -1.5, hx("#2E5AA8"))
    for k in range(9):
        c.line([(-2.0 + k * 0.5, 1.5), (-2.0 + k * 0.5, -1.5)], mula("#000000", 0, 40), 0.01)
    finish(c, 5, 401, sides=False)
    c.save(f"{P}tent.png")


def tricolore():
    """Swallow-tail pennant in blue / white / red (France, 1807), on a transparent canvas."""
    c = Canvas(1.2, 0.6, 512)
    cols = ["#24408E", "#F4F2EC", "#D8302A"]
    for k, col in enumerate(cols):
        x0 = -0.6 + k * 0.4
        x1 = x0 + 0.4
        if k < 2:
            c.rect(x0, 0.3, x1, -0.3, hx(col))
        else:
            c.poly([(x0, 0.3), (x1, 0.3), (x1 - 0.18, 0.0), (x1, -0.3), (x0, -0.3)], hx(col))
    c.save(f"{P}tricolore.png")
    c = BC(1.5, 1.0, 512, hx("#24408E"))                                             # square flag for the mast
    c.rect(-0.25, 0.5, 0.25, -0.5, hx("#F4F2EC"))
    c.rect(0.25, 0.5, 0.75, -0.5, hx("#D8302A"))
    finish(c, 4, 402, sides=False)
    c.save(f"{P}flag.png")


def crest():
    """The imperial 'N' in a laurel wreath (gold on transparent), for the carriage doors."""
    c = Canvas(0.6, 0.6, 512)
    for sx in (-1, 1):
        pts = c.arc_pts(0, 0, 0.22, 0.22, 270 + sx * 20, 270 + sx * 160, 14)
        for (x, z) in pts:
            c.ell(x, z, 0.032, 0.018, hx(GOLD))
        c.line(pts, hx(GOLD_D), 0.008)
    text(c, 0, 0.01, "N", 0.26, hx(GOLD), stroke=0.012, stroke_col=hx(GOLD_D))
    c.save(f"{P}crest.png")


def meadow():
    """Meadow decal (big scale): grass in two greens, clover patches, tiny flowers (white, yellow, violet)."""
    r = random.Random(11)
    c = BC(12.0, 12.0, 1024, hx("#6FAE45"))
    for _ in range(140):
        x, z = r.uniform(-6, 6), r.uniform(-6, 6)
        c.ell(x, z, r.uniform(0.2, 0.7), r.uniform(0.15, 0.5), mula("#5E9C3A", 1.0, 120))
    for _ in range(90):
        x, z = r.uniform(-6, 6), r.uniform(-6, 6)
        c.ell(x, z, r.uniform(0.1, 0.4), r.uniform(0.08, 0.3), mula("#86C25A", 1.0, 110))
    for _ in range(900):
        x, z = r.uniform(-6, 6), r.uniform(-6, 6)
        c.ell(x, z, 0.03, 0.03, hx(r.choice(["#F6F2E6", "#F6D24A", "#B88AE0", "#F6F2E6"])))
    finish(c, 6, 403, sides=False)
    c.save(f"{P}meadow.png")


def track():
    """Dirt track with two wheel ruts and a grass strip in the middle (runs along the image height)."""
    r = random.Random(12)
    c = BC(3.0, 12.0, 512, hx("#A8875A"))
    for sx in (-1, 1):
        c.rect(sx * 0.55, 6, sx * 0.85, -6, hx("#8E6E46"))
    c.rect(-0.25, 6, 0.25, -6, hx("#7AAE4A"))
    for _ in range(400):
        x, z = r.uniform(-1.5, 1.5), r.uniform(-6, 6)
        c.ell(x, z, r.uniform(0.01, 0.04), r.uniform(0.01, 0.03), mula("#6A5236", 1.0, 160))
    for sx in (-1, 1):                                                               # grass eats the edges
        for _ in range(60):
            c.ell(sx * 1.5, r.uniform(-6, 6), r.uniform(0.1, 0.3), r.uniform(0.1, 0.3), hx("#6FAE45"))
    finish(c, 5, 404, sides=False)
    c.save(f"{P}track.png")


GROUPS = {"outfits": [napoleon, berthier, soldier], "faces": [faces], "world": [world]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
