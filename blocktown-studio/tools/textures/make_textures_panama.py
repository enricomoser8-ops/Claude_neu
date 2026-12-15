"""Textures of the PANAMA 1906 world (prefix pa_): THEODORE ROOSEVELT (the hero of the middle part: the cream
linen suit of 1906 with wide lapels, a white shirt, a dark tie and a gold watch chain; round small glasses and a
thick moustache in 3D / painted, a big cheerful grin: neutral smile laugh talk proud excited closed curious
determined), the GOLD DIGGERS of 1850 (k = 0 the red flannel shirt with braces, k = 1 blue work shirt and a brown
vest, k = 2 green checked shirt, k = 3 grey shirt and a leather vest), the HAT SELLERS of the Panama market (k = 0
man in a white shirt with a red sash, k = 1 woman in a yellow blouse and a red skirt), the CANAL WORKERS of 1906
(k = 0 blue denim, k = 1 grey, k = 2 white undershirt with braces, k = 3 khaki), the PHOTOGRAPHER (waistcoat, bow
tie, sleeve garters), the CITY people of 1906 (k = 0 newsboy, k = 1 gentleman, k = 2 lady, k = 3 hat shopkeeper
with an apron, k = 4 young woman), the WEAVER of Ecuador (white blouse with an embroidered collar, a dark blue
skirt with bright stripes) and the VILLAGERS (k = 0 old man in a striped poncho, k = 1 boy, k = 2 leaf cutter),
and the world images: plaza cobbles, the tropical sea, colonial house fronts, the jungle floor and path, the
KALIFORNIEN signpost, city facades and shop signs (PANAMAHUT, ZEITUNG, BÄCKEREI, HOTEL), the map board (no names),
the red route, the newspaper with the photo, the weave of the hat brim, the tag ECUADORHUT, bamboo walls.
Used by tools/blender/lib/panama1906.py and panama_people.py (video videos/11-panama).

    python3 tools/textures/make_textures_panama.py               # everything
    python3 tools/textures/make_textures_panama.py faces         # only some groups: outfits faces world signs

No flags anywhere (no stars and stripes, no Panama or Ecuador flag), no coats of arms, no logos. Text only in short
German words. The name ECUADOR / ECUADORHUT exists only on pa_tag_ecuadorhut.png (shown from "Ecuadorhut" on);
the map has no names at all.
"""
import random
import sys
import time

import numpy as np

import faces as F
from toolkit import (BC, Canvas, hx, mul, finish, folds, buttons, stitch, text, body_parts, soft, FACE_W, FACE_H,
                     OUT)
from faces import draw, BLK, E

P = "pa_"
# expressions per figure (panama_people.py uses the same lists: keep them identical)
ROO_EXPRS = ["neutral", "smile", "laugh", "talk", "proud", "excited", "closed", "curious", "determined"]
GEN_EXPRS = ["neutral", "smile", "talk", "closed", "worried", "curious", "shock", "excited", "laugh", "determined",
             "proud", "sad"]

LINEN = "#E2D8BE"                            # Roosevelt's suit: cream linen (never pure white: it burns out)
SHIRT = "#F2EEE4"
STRAW = "#E2CC8E"
GOLDC = "#D8B048"
BOOT = "#3A2A1A"


# =============================================================================== helpers
def hmul(h, k):
    """A hex colour multiplied by k, as hex (for functions that take hex strings)."""
    r, g, b = mul(h, k)[:3]
    return "#%02X%02X%02X" % (r, g, b)


def lapels(c, base, shirt=SHIRT, tie="#2A2A3A", tie_w=0.05, vz=-0.02):
    """A jacket front: a shirt V with a tie, wide lapels, a row of three buttons, two flap pockets."""
    c.poly([(-0.13, 0.37), (0.0, vz), (0.13, 0.37)], hx(shirt))
    if tie:
        c.poly([(-tie_w / 2, 0.31), (tie_w / 2, 0.31), (tie_w * 0.7, vz + 0.04), (0.0, vz - 0.0),
                (-tie_w * 0.7, vz + 0.04)], hx(tie))
        c.poly([(-0.035, 0.37), (0.035, 0.37), (0.025, 0.31), (-0.025, 0.31)], mul(tie, 1.3))
    for sx in (-1, 1):                                                               # lapels
        c.poly([(sx * 0.13, 0.37), (sx * 0.2, 0.33), (sx * 0.12, 0.12), (sx * 0.025, vz)], mul(base, 0.9))
        c.line([(sx * 0.13, 0.37), (sx * 0.2, 0.33), (sx * 0.12, 0.12), (sx * 0.025, vz)], mul(base, 0.72), 0.008)
    c.line([(0.0, vz), (0.0, -0.37)], mul(base, 0.72), 0.008)
    buttons(c, 0.025, [-0.08, -0.17, -0.26], col=hmul(base, 0.62), r=0.014)
    for sx in (-1, 1):
        c.rect(sx * 0.12, -0.2, sx * 0.3, -0.24, mul(base, 0.8), r=0.006)            # pocket flaps
    folds(c, [[(-0.3, 0.1), (-0.26, -0.2)], [(0.3, 0.1), (0.27, -0.2)], [(-0.1, -0.3), (-0.04, -0.36)]],
          col=(0, 0, 0, 40))


def plain_back(c, w, base, belt=None):
    c.line([(0.0, 0.3), (0.0, -0.37)], mul(base, 0.8), 0.006)
    if belt:
        c.rect(-0.37, -0.16, 0.37, -0.21, hx(belt))
    folds(c, [[(-0.2, 0.25), (-0.12, -0.1)], [(0.2, 0.25), (0.12, -0.1)]], col=(0, 0, 0, 40))


def sleeve_cuff(c, w, base, cuff=None):
    c.rect(-w / 2, -0.25, w / 2, -0.31, hx(cuff) if cuff else mul(base, 0.85))
    stitch(c, [(-w / 2, -0.255), (w / 2, -0.255)], mul(base, 0.7), dash=0.02, w=0.004)
    folds(c, [[(-0.05, 0.1), (0.04, -0.05)], [(0.06, 0.2), (-0.02, 0.06)]], col=(0, 0, 0, 40))


def rolled_sleeve(c, w, base, skin):
    """Sleeves rolled up to the elbow: skin below, a thick rolled band."""
    c.rect(-w / 2, -0.08, w / 2, -0.37, hx(skin))
    c.rect(-w / 2, -0.04, w / 2, -0.12, mul(base, 0.85))
    c.line([(-w / 2, -0.08), (w / 2, -0.08)], mul(base, 0.65), 0.006)


def checks(c, w, h, base, line, step=0.08, t=0.014):
    """A flannel check: darker bands both ways."""
    x = -w / 2
    while x < w / 2:
        c.rect(x, h / 2, x + t, -h / 2, hx(line, 150))
        x += step
    z = h / 2
    while z > -h / 2:
        c.rect(-w / 2, z, w / 2, z - t, hx(line, 150))
        z -= step


def trousers(name, col, shoe="#3A2A1A", seed=1, boots=None, short=None, skirt=False):
    """Plain trousers: boots = colour of tall boots from below the knee (the diggers, the workers); short =
    knickerbockers with socks (the newsboy)."""
    c = BC(0.36, 0.62, 420, hx(col))
    c.line([(0.0, 0.31), (0.0, -0.31)], mul(col, 0.78), 0.007)
    folds(c, [[(-0.1, 0.05), (0.08, 0.02)], [(-0.08, -0.12), (0.1, -0.14)]], col=(0, 0, 0, 45))
    if boots:
        c.rect(-0.18, -0.06, 0.18, -0.31, hx(boots))
        c.rect(-0.18, -0.06, 0.18, -0.09, mul(boots, 1.4))
        soft(c, lambda L: L.line([(-0.08, -0.11), (-0.06, -0.29)], hx("#FFFFFF", 50), 0.03), 0.02)
    if short is not None:
        c.rect(-0.18, short, 0.18, -0.31, hx("#D8D2C4"))
        c.rect(-0.18, short, 0.18, short - 0.03, mul(col, 0.8))
        for z in np.arange(short - 0.06, -0.27, -0.035):
            c.line([(-0.18, z), (0.18, z)], hx("#B8B2A4"), 0.006)
    c.rect(-0.18, -0.27, 0.18, -0.31, hx(shoe))
    finish(c, 6, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


def skirt_png(name, col, hem=None, stripes=(), seed=1):
    """The 3D skirt band (2.0 x 0.7 m, wraps around a frustum): folds, a hem, bright stripes."""
    c = BC(2.0, 0.7, 1024, hx(col))
    for x in np.arange(-1.0, 1.0, 0.12):
        c.line([(x, 0.35), (x + 0.02, -0.35)], mul(col, 0.82), 0.012)
    for k, sc in enumerate(stripes):
        z = -0.18 - k * 0.05
        c.rect(-1.0, z, 1.0, z - 0.03, hx(sc))
    if hem:
        c.rect(-1.0, -0.31, 1.0, -0.35, hx(hem))
    finish(c, 5, seed, sides=False)
    c.save(f"{name}_skirt.png")


# =============================================================================== outfits
def roosevelt():
    """Theodore Roosevelt in Panama, November 1906: the cream linen suit, white shirt, dark tie, gold watch chain;
    cream trousers and brown shoes."""
    def front(c, w):
        lapels(c, LINEN)
        c.line([(0.07, -0.12), (0.17, -0.16), (0.26, -0.12)], hx(GOLDC), 0.008)          # watch chain
        c.rect(0.16, 0.2, 0.27, 0.17, mul(LINEN, 0.8), r=0.005)                           # breast pocket
        c.poly([(0.17, 0.2), (0.2, 0.25), (0.23, 0.2)], hx("#F4F0E6"))                    # handkerchief

    body_parts(f"{P}roo", LINEN, front, lambda c, w: plain_back(c, w, LINEN), None,
               lambda c, w: sleeve_cuff(c, w, LINEN), seed=1101)
    trousers(f"{P}roo", LINEN, shoe="#5A3A22", seed=1102)


DIG = [("#B8322A", "#7A1A18"), ("#3A5A8A", None), ("#4A7A4A", "#2A4A2A"), ("#8A8A86", None)]


def diggers():
    """Gold diggers of 1850: flannel or work shirts, braces or a vest, a bandana (k = 0), brown canvas trousers
    tucked into tall boots."""
    for k, (base, chk) in enumerate(DIG):
        def front(c, w, k=k, base=base, chk=chk):
            if chk:
                checks(c, w, 0.74, base, chk, step=0.09, t=0.016)
            c.poly([(-0.09, 0.37), (0.0, 0.24), (0.09, 0.37)], mul(base, 0.75))           # open collar
            buttons(c, 0.0, [0.18, 0.06, -0.06], col="#E8E2D2", r=0.012)
            if k in (0, 2):                                                             # braces
                for sx in (-1, 1):
                    c.rect(sx * 0.15, 0.37, sx * 0.21, -0.37, hx("#4A3420"))
                    c.rect(sx * 0.14, 0.12, sx * 0.22, 0.08, hx(GOLDC))
            else:                                                                       # a vest
                vc = "#6A4A2E" if k == 1 else "#5A3E2A"
                for sx in (-1, 1):
                    c.poly([(sx * 0.09, 0.37), (sx * 0.37, 0.37), (sx * 0.37, -0.37), (sx * 0.03, -0.37),
                            (sx * 0.03, 0.1)], hx(vc))
                    c.rect(sx * 0.14, -0.12, sx * 0.28, -0.15, mul(vc, 0.75))
                buttons(c, 0.05, [0.04, -0.08, -0.2], col="#C8A050", r=0.011, hole=False)
            if k == 0:                                                                  # red bandana knot
                c.poly([(-0.14, 0.37), (0.14, 0.37), (0.0, 0.2)], hx("#D83A2A"))
                for x in (-0.06, 0.0, 0.06):
                    c.ell(x, 0.32, 0.01, 0.01, hx("#F2EEE4"))
            folds(c, [[(-0.28, 0.1), (-0.24, -0.3)], [(0.28, 0.12), (0.25, -0.3)]], col=(0, 0, 0, 55))
            c.rect(-0.37, -0.3, 0.37, -0.37, hx("#3A2A1A"))                                  # belt

        def back(c, w, k=k, base=base, chk=chk):
            if chk:
                checks(c, w, 0.74, base, chk, step=0.09, t=0.016)
            if k in (0, 2):
                c.line([(-0.18, 0.37), (0.0, 0.08), (0.18, 0.37)], hx("#4A3420"), 0.05, joint=None)
                c.rect(-0.03, 0.1, 0.03, -0.37, hx("#4A3420"))
            else:
                c.rect(-0.37, 0.37, 0.37, -0.37, hx("#6A4A2E" if k == 1 else "#5A3E2A"))
            c.rect(-0.37, -0.3, 0.37, -0.37, hx("#3A2A1A"))

        def side(c, w, base=base, chk=chk):
            if chk:
                checks(c, w, 0.74, base, chk, step=0.09, t=0.016)
            c.rect(-w / 2, -0.3, w / 2, -0.37, hx("#3A2A1A"))

        def sleeve(c, w, base=base, chk=chk):
            if chk:
                checks(c, w, 0.74, base, chk, step=0.09, t=0.016)
            rolled_sleeve(c, w, base, ["#E0A880", "#D89A72", "#E8B890", "#C8906A"][k])

        body_parts(f"{P}dig{k}", base, front, back, side, sleeve, seed=1111 + k)
        trousers(f"{P}dig{k}", ["#6A5038", "#5A4A3A", "#7A6248", "#4A4038"][k], seed=1121 + k, boots=BOOT)


def sellers():
    """The hat sellers of the Panama market: k = 0 man (white shirt, red sash, rolled sleeves, light linen
    trousers), k = 1 woman (yellow blouse with a ruffled neckline, a red skirt with a white hem)."""
    def s0_front(c, w):
        c.poly([(-0.1, 0.37), (0.0, 0.22), (0.1, 0.37)], hx("#D8A880"))
        buttons(c, 0.0, [0.14, 0.02], col="#E8E2D2", r=0.012)
        c.rect(-0.37, -0.12, 0.37, -0.27, hx("#C8302A"))
        for z in (-0.16, -0.22):
            c.line([(-0.37, z), (0.37, z + 0.01)], hx("#8A2018"), 0.008)
        folds(c, [[(-0.28, 0.2), (-0.24, -0.1)], [(0.28, 0.2), (0.25, -0.1)]], col=(0, 0, 0, 40))

    body_parts(f"{P}sel0", "#EEE8DA", s0_front, lambda c, w: c.rect(-0.37, -0.12, 0.37, -0.27, hx("#C8302A")),
               lambda c, w: c.rect(-w / 2, -0.12, w / 2, -0.27, hx("#C8302A")),
               lambda c, w: rolled_sleeve(c, w, "#EEE8DA", "#B87A50"), seed=1131)
    trousers(f"{P}sel0", "#D8D0BC", shoe="#6A4A2A", seed=1132)

    def s1_front(c, w):
        c.ell(0.0, 0.37, 0.2, 0.09, hx("#A8724A"))
        for x in np.arange(-0.22, 0.24, 0.055):                                         # ruffle
            c.ell(x, 0.28, 0.03, 0.022, hx("#F2E6A0"))
        r = random.Random(1141)
        for _ in range(26):
            x, z = r.uniform(-0.34, 0.34), r.uniform(-0.3, 0.2)
            c.ell(x, z, 0.014, 0.014, hx(r.choice(["#E85A3A", "#F2F0E6", "#3A8AC8"])))
        c.rect(-0.37, -0.28, 0.37, -0.37, hx("#C8302A"))

    body_parts(f"{P}sel1", "#E8B830", s1_front, None, lambda c, w: c.rect(-w / 2, -0.28, w / 2, -0.37,
                                                                          hx("#C8302A")),
               lambda c, w: rolled_sleeve(c, w, "#E8B830", "#A8724A"), seed=1142)
    trousers(f"{P}sel1", "#C8302A", shoe="#6A4A2A", seed=1143)
    skirt_png(f"{P}sel1", "#C8302A", hem="#F2EEE4", stripes=("#E8B830",), seed=1144)


WRK = ["#4A6A9A", "#8A8A88", "#E4DED0", "#9A8A5E"]


def workers():
    """Canal workers of 1906: k = 0 blue denim shirt, k = 1 grey work shirt, k = 2 white undershirt with braces,
    k = 3 khaki shirt; rolled sleeves, work trousers and boots. They all wear the same straw hat (3D)."""
    for k, base in enumerate(WRK):
        def front(c, w, k=k, base=base):
            c.poly([(-0.09, 0.37), (0.0, 0.25), (0.09, 0.37)], mul(base, 0.72) if k != 2 else hx("#C89A78"))
            if k == 2:
                for sx in (-1, 1):
                    c.rect(sx * 0.15, 0.37, sx * 0.21, -0.37, hx("#3A3A44"))
            else:
                buttons(c, 0.0, [0.18, 0.06, -0.06, -0.18], col="#E8E2D2", r=0.011)
                for sx in (-1, 1):
                    c.rect(sx * 0.12, 0.22, sx * 0.25, 0.1, mul(base, 0.88), r=0.01)
                    c.rect(sx * 0.115, 0.225, sx * 0.255, 0.19, mul(base, 0.75), r=0.01)
            if k == 0:
                stitch(c, [(-0.25, 0.1), (-0.12, 0.1)], hx("#E6A84A"), w=0.004)
                stitch(c, [(0.12, 0.1), (0.25, 0.1)], hx("#E6A84A"), w=0.004)
            soft(c, lambda L: [L.ell(r_.uniform(-0.3, 0.3), r_.uniform(-0.3, 0.0), 0.06, 0.03, hx("#6A4A2A", 70))
                               for r_ in [random.Random(1150 + k)] for _ in range(5)], 0.02)        # dirt
            folds(c, [[(-0.28, 0.1), (-0.24, -0.3)], [(0.28, 0.12), (0.25, -0.3)]], col=(0, 0, 0, 50))
            c.rect(-0.37, -0.3, 0.37, -0.37, hx("#3A2A1A"))

        def back(c, w, k=k, base=base):
            if k == 2:
                c.line([(-0.18, 0.37), (0.0, 0.08), (0.18, 0.37)], hx("#3A3A44"), 0.05, joint=None)
                c.rect(-0.03, 0.1, 0.03, -0.37, hx("#3A3A44"))
            plain_back(c, w, base, belt="#3A2A1A")

        body_parts(f"{P}wrk{k}", base, front, back, lambda c, w: c.rect(-w / 2, -0.3, w / 2, -0.37, hx("#3A2A1A")),
                   lambda c, w, b=base, k=k: rolled_sleeve(c, w, b, ["#C8906A", "#E0A880", "#8A5A3A", "#D89A72"][k]),
                   seed=1151 + k)
        trousers(f"{P}wrk{k}", ["#3A4A6A", "#5A5048", "#4A4A52", "#6A5A40"][k], seed=1161 + k, boots="#4A3220")


def photographer():
    """The photographer of 1906: a dark waistcoat over a white shirt, a bow tie, sleeve garters, dark trousers."""
    def front(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx(SHIRT))
        for sx in (-1, 1):
            c.poly([(sx * 0.1, 0.37), (sx * 0.37, 0.37), (sx * 0.37, -0.37), (sx * 0.03, -0.37), (sx * 0.03, 0.12)],
                   hx("#3A3436"))
        c.poly([(-0.08, 0.34), (0.0, 0.31), (0.08, 0.34), (0.08, 0.27), (0.0, 0.3), (-0.08, 0.27)], hx("#1E1E26"))
        buttons(c, 0.055, [0.06, -0.06, -0.18], col="#8A8A92", r=0.011, hole=False)
        c.line([(0.06, -0.12), (0.16, -0.17), (0.26, -0.13)], hx(GOLDC), 0.007)

    def sleeve(c, w):
        c.rect(-w / 2, 0.05, w / 2, 0.0, hx("#6A2A3A"))
        sleeve_cuff(c, w, SHIRT)

    body_parts(f"{P}pho", "#3A3436", front, lambda c, w: c.rect(-0.37, 0.37, 0.37, -0.37, hx("#3A3436")), None,
               sleeve, seed=1171)
    trousers(f"{P}pho", "#2E2C32", shoe="#1E1C20", seed=1172)


CIT = ["#7A5A3A", "#4A4A52", "#2E3A6A", SHIRT, "#D88A9A"]


def citizens():
    """The city of 1906: k = 0 newsboy (brown jacket, knickerbockers), k = 1 gentleman (dark grey suit), k = 2 lady
    (navy dress with a white collar), k = 3 hat shopkeeper (white shirt, dark green apron), k = 4 young woman
    (pink blouse, grey skirt)."""
    def c0(c, w):
        c.poly([(-0.1, 0.37), (0.0, 0.25), (0.1, 0.37)], hx("#E8E2D2"))
        buttons(c, 0.04, [0.18, 0.04, -0.1], col="#3A2A1A", r=0.016)
        c.rect(-0.37, 0.12, -0.12, -0.08, hx("#E8DCC0"))                                    # papers in the bag
        c.line([(-0.37, 0.37), (0.3, -0.37)], hx("#5A3A22"), 0.04, joint=None)             # bag strap
        folds(c, [[(-0.26, 0.2), (-0.22, -0.2)]], col=(0, 0, 0, 50))

    body_parts(f"{P}cit0", CIT[0], c0, None, None, lambda c, w: sleeve_cuff(c, w, CIT[0]), seed=1181)
    trousers(f"{P}cit0", "#5A5048", shoe="#3A2A1A", short=-0.04, seed=1182)
    body_parts(f"{P}cit1", CIT[1], lambda c, w: lapels(c, CIT[1], tie="#7A1E2A"),
               lambda c, w: plain_back(c, w, CIT[1]), None, lambda c, w: sleeve_cuff(c, w, CIT[1]), seed=1183)
    trousers(f"{P}cit1", "#3A3A42", shoe="#1E1C20", seed=1184)

    def c2(c, w):
        c.poly([(-0.16, 0.37), (0.0, 0.2), (0.16, 0.37)], hx(SHIRT))
        buttons(c, 0.0, [0.14, 0.04, -0.06, -0.16], col="#E8E2D2", r=0.012, hole=False)
        c.rect(-0.37, -0.2, 0.37, -0.25, mul(CIT[2], 0.7))
        folds(c, [[(-0.28, 0.2), (-0.24, -0.1)], [(0.28, 0.2), (0.25, -0.1)]], col=(0, 0, 0, 50))

    body_parts(f"{P}cit2", CIT[2], c2, None, None, lambda c, w: sleeve_cuff(c, w, CIT[2], cuff=SHIRT), seed=1185)
    trousers(f"{P}cit2", CIT[2], shoe="#1E1C20", seed=1186)
    skirt_png(f"{P}cit2", CIT[2], hem=hmul(CIT[2], 0.7), seed=1187)

    def c3(c, w):
        c.poly([(-0.1, 0.37), (0.0, 0.24), (0.1, 0.37)], hx("#D8C8B0"))
        c.rect(-0.07, 0.31, 0.07, 0.27, hx("#1E1E26"))                                       # small bow tie
        c.rect(-0.27, 0.1, 0.27, -0.37, hx("#2E5A42"))                                       # apron
        c.line([(-0.27, 0.1), (-0.2, 0.37)], hx("#2E5A42"), 0.03)
        c.line([(0.27, 0.1), (0.2, 0.37)], hx("#2E5A42"), 0.03)
        c.rect(-0.12, -0.08, 0.12, -0.2, mul("#2E5A42", 0.8), r=0.01)                        # apron pocket
        c.line([(-0.37, -0.02), (-0.27, -0.02)], hx("#2E5A42"), 0.02)

    body_parts(f"{P}cit3", SHIRT, c3, lambda c, w: c.line([(-0.37, -0.02), (0.37, -0.02)], hx("#2E5A42"), 0.02),
               None, lambda c, w: (c.rect(-w / 2, 0.05, w / 2, 0.0, hx("#2A2A34")), sleeve_cuff(c, w, SHIRT)),
               seed=1188)
    trousers(f"{P}cit3", "#3A3A42", shoe="#1E1C20", seed=1189)

    def c4(c, w):
        for x in np.arange(-0.3, 0.32, 0.06):                                              # pin tucks
            c.line([(x, 0.3), (x, 0.0)], mul(CIT[4], 0.85), 0.006)
        c.poly([(-0.1, 0.37), (0.0, 0.3), (0.1, 0.37)], hx(SHIRT))
        c.rect(-0.37, -0.2, 0.37, -0.26, hx("#4A4A58"))

    body_parts(f"{P}cit4", CIT[4], c4, None, None, lambda c, w: sleeve_cuff(c, w, CIT[4], cuff=SHIRT), seed=1190)
    trousers(f"{P}cit4", "#6A6A78", shoe="#1E1C20", seed=1191)
    skirt_png(f"{P}cit4", "#6A6A78", hem="#4A4A58", seed=1192)


def ecuador():
    """The weaver: white blouse with an embroidered collar band (red, yellow, green zigzags), a dark blue skirt with
    bright stripes; the villagers: k = 0 old man in a striped red poncho with white trousers, k = 1 boy in a blue
    shirt, k = 2 leaf cutter in a green blouse and a brown skirt."""
    def emb(c, z0, w=0.74):
        c.rect(-w / 2, z0, w / 2, z0 - 0.07, hx("#C8302A"))
        x = -w / 2
        k = 0
        while x < w / 2:
            c.poly([(x, z0 - 0.01), (x + 0.03, z0 - 0.055), (x + 0.06, z0 - 0.01)],
                   hx(["#F2C830", "#3A9A4A", "#F2EEE4"][k % 3]))
            x += 0.06
            k += 1

    def wfront(c, w):
        c.ell(0.0, 0.37, 0.16, 0.08, hx("#B87A50"))
        emb(c, 0.3)
        r = random.Random(1201)
        for _ in range(12):
            x, z = r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.15)
            for a in range(5):
                c.ell(x + 0.012 * np.cos(a * 1.26), z + 0.012 * np.sin(a * 1.26), 0.006, 0.006, hx("#E85A6A"))
        folds(c, [[(-0.28, 0.2), (-0.24, -0.3)], [(0.28, 0.2), (0.25, -0.3)]], col=(0, 0, 0, 45))
        c.rect(-0.37, -0.3, 0.37, -0.37, hx("#2A3A6A"))

    body_parts(f"{P}wea", "#F0EBE0", wfront, lambda c, w: (emb(c, 0.3), c.rect(-0.37, -0.3, 0.37, -0.37,
                                                                                    hx("#2A3A6A"))),
               lambda c, w: emb(c, 0.3, w),
               lambda c, w: (c.rect(-w / 2, -0.2, w / 2, -0.37, hx("#B87A50")), emb(c, -0.14, w)), seed=1202)
    trousers(f"{P}wea", "#2A3A6A", shoe="#5A3A22", seed=1203)
    skirt_png(f"{P}wea", "#2A3A6A", hem="#C8302A", stripes=("#F2C830", "#3A9A4A"), seed=1204)

    def poncho(c, w):
        z = 0.37
        k = 0
        while z > -0.37:
            c.rect(-w / 2, z, w / 2, z - 0.08, hx(["#B8302A", "#8A1E1E", "#F2C830", "#B8302A", "#2A3A6A"][k % 5]))
            z -= 0.08
            k += 1
        if w > 0.5:
            c.poly([(-0.08, 0.37), (0.0, 0.28), (0.08, 0.37)], hx("#B87A50"))

    body_parts(f"{P}vil0", "#B8302A", poncho, poncho, poncho, poncho, seed=1211)
    trousers(f"{P}vil0", "#E8E2D2", shoe="#5A3A22", seed=1212)
    body_parts(f"{P}vil1", "#3A7AB8", lambda c, w: (c.poly([(-0.09, 0.37), (0.0, 0.26), (0.09, 0.37)],
                                                           hx("#B87A50")),
                                                    buttons(c, 0.0, [0.14, 0.0], col="#F2EEE4", r=0.014)),
               None, None, lambda c, w: rolled_sleeve(c, w, "#3A7AB8", "#B87A50"), seed=1213)
    trousers(f"{P}vil1", "#E8E2D2", shoe="#5A3A22", short=-0.02, seed=1214)
    body_parts(f"{P}vil2", "#4A8A4A", lambda c, w: (emb(c, 0.32), folds(c, [[(-0.26, 0.2), (-0.22, -0.2)]])),
               None, None, lambda c, w: rolled_sleeve(c, w, "#4A8A4A", "#A86A40"), seed=1215)
    trousers(f"{P}vil2", "#6A4A2E", shoe="#5A3A22", seed=1216)
    skirt_png(f"{P}vil2", "#6A4A2E", hem="#C8302A", stripes=("#F2C830",), seed=1217)


# =============================================================================== faces
_BROW = [BLK]


def _brow(c, x, z, ang, w=0.1, t=0.026):
    dx, dz = np.cos(np.radians(ang)) * w / 2, np.sin(np.radians(ang)) * w / 2
    c.line([(x - dx, z - dz), (x + dx, z + dz)], _BROW[0], t * 1.1)


def face_png(name, expr, brow_col="#17151C", stache=None, big_stache=False, beard=None, cheeks=None, lashes=False,
             lips=None, stubble=None):
    """One face image (0.44 x 0.36 m): expression + painted brows / moustache / beard fringe. big_stache: the
    thick walrus moustache of Roosevelt, painted ABOVE the open mouth (the grin with teeth stays visible)."""
    _BROW[0] = hx(brow_col)
    old = F.brow
    F.brow = _brow
    c = Canvas(FACE_W, FACE_H, 1024)
    if cheeks:
        for sx in (-1, 1):
            c.ell(sx * 0.15, -0.04, 0.045, 0.026, hx(cheeks, 110))
    if stubble:
        r = random.Random(sum(map(ord, name)))
        for _ in range(160):
            x, z = r.uniform(-0.19, 0.19), r.uniform(-0.17, -0.03)
            if abs(x) < 0.07 and z > -0.1:
                continue
            c.ell(x, z, 0.004, 0.004, hx(stubble, 150))
    if beard:
        col = hx(beard)
        c.poly([(-0.22, -0.02), (-0.17, -0.02), (-0.15, -0.12), (-0.08, -0.15), (0.08, -0.15), (0.15, -0.12),
                (0.17, -0.02), (0.22, -0.02), (0.22, -0.18), (-0.22, -0.18)], col)
    draw(c, expr)
    if lashes and expr not in ("laugh", "closed", "proud"):
        for sx in (-1, 1):
            for k in range(3):
                c.line([(sx * (E + 0.02 + k * 0.012), 0.085), (sx * (E + 0.035 + k * 0.016), 0.11)], BLK, 0.007)
    if lips and expr in ("neutral", "closed", "worried", "curious", "determined"):
        c.ell(0, -0.07, 0.045, 0.02, hx(lips, 200))
    if stache:
        col = hx(stache)
        if big_stache:
            # a thick bushy moustache that sits on the upper lip (z -0.005 .. -0.05), drooping at the ends
            for sx in (-1, 1):
                c.poly([(0, -0.004), (sx * 0.03, 0.0), (sx * 0.085, -0.012), (sx * 0.115, -0.04), (sx * 0.1, -0.058),
                        (sx * 0.05, -0.044), (0, -0.036)], col)
            r = random.Random(7)
            for _ in range(30):
                x = r.uniform(-0.1, 0.1)
                c.line([(x, -0.006), (x * 1.08, -0.04)], mul(stache, 0.78), 0.005)
        else:
            for sx in (-1, 1):
                c.poly([(0, -0.026), (sx * 0.014, -0.02), (sx * 0.068, -0.03), (sx * 0.09, -0.058),
                        (sx * 0.05, -0.05), (0, -0.04)], col)
    c.save(name)
    F.brow = old
    _BROW[0] = BLK


def faces():
    """Roosevelt: brown brows, the thick brown moustache, rosy cheeks. Everyone else: varied brows, moustaches,
    stubble; the women with lashes and lips."""
    for e in ROO_EXPRS:
        face_png(f"face_{P}roo_{e}.png", e, brow_col="#6A4A2E", stache="#7A5434", big_stache=True, cheeks="#E8907E")
    for e in GEN_EXPRS:
        face_png(f"face_{P}dig0_{e}.png", e, brow_col="#5A3A1E", stache="#6A3A1E", beard="#6A3A1E",
                 cheeks="#E8907E")
        face_png(f"face_{P}dig1_{e}.png", e, brow_col="#2A2420", stubble="#3A2A20")
        face_png(f"face_{P}dig2_{e}.png", e, brow_col="#C8903A", cheeks="#F0A090")
        face_png(f"face_{P}dig3_{e}.png", e, brow_col="#9A9690", stache="#B8B4AC", beard="#B8B4AC")
        face_png(f"face_{P}sel0_{e}.png", e, brow_col="#1E1A18", stache="#1E1A18")
        face_png(f"face_{P}sel1_{e}.png", e, brow_col="#2A1E18", lashes=True, lips="#B84A5A", cheeks="#E8807A")
        face_png(f"face_{P}wrk0_{e}.png", e, brow_col="#2A2018", stache="#2A2018")
        face_png(f"face_{P}wrk1_{e}.png", e, brow_col="#5A3A22", cheeks="#F0A090", stubble="#5A3A22")
        face_png(f"face_{P}wrk2_{e}.png", e, brow_col="#1E1A18")
        face_png(f"face_{P}wrk3_{e}.png", e, brow_col="#8A5A2A", stache="#8A5A2A", cheeks="#E8907E")
        face_png(f"face_{P}pho_{e}.png", e, brow_col="#2A2420", stache="#2A2420")
        face_png(f"face_{P}cit0_{e}.png", e, brow_col="#7A4A22", cheeks="#F0A090")
        face_png(f"face_{P}cit1_{e}.png", e, brow_col="#3A3A3A", stache="#4A4A4A")
        face_png(f"face_{P}cit2_{e}.png", e, brow_col="#5A3A22", lashes=True, lips="#B84A5A", cheeks="#F09AA0")
        face_png(f"face_{P}cit3_{e}.png", e, brow_col="#4A3220", stache="#4A3220", cheeks="#E8907E")
        face_png(f"face_{P}cit4_{e}.png", e, brow_col="#8A5A2A", lashes=True, lips="#C85A6A", cheeks="#F09AA0")
        face_png(f"face_{P}wea_{e}.png", e, brow_col="#1E1A18", lashes=True, lips="#A84A4A", cheeks="#D87A6A")
        face_png(f"face_{P}vil0_{e}.png", e, brow_col="#D8D4CC", stache="#D8D4CC")
        face_png(f"face_{P}vil1_{e}.png", e, brow_col="#1E1A18", cheeks="#D87A6A")
        face_png(f"face_{P}vil2_{e}.png", e, brow_col="#1E1A18", lashes=True, lips="#A84A4A", cheeks="#D87A6A")


# =============================================================================== world
def world():
    cobble()
    sea()
    colonial()
    jungle_floor()
    path()
    city_facades()
    bamboo()
    field()
    clay()


def cobble():
    """Plaza cobbles of the Panama market (8 x 8 m): warm sandy stones, dark joints, sand drifts."""
    c = BC(8.0, 8.0, 1024, hx("#B8A078"))
    r = random.Random(1301)
    z = 4.0
    row = 0
    while z > -4.0:
        h = r.uniform(0.32, 0.42)
        x = -4.0 - (0.2 if row % 2 else 0.0)
        while x < 4.0:
            w = r.uniform(0.34, 0.5)
            c.rect(x + 0.025, z - 0.025, x + w - 0.025, z - h + 0.025, mul("#C8B088", r.uniform(0.86, 1.08)), r=0.06)
            x += w
        z -= h
        row += 1
    for _ in range(30):
        c.ell(r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(0.3, 0.8), r.uniform(0.15, 0.4), hx("#D8C49A", 110))
    c.save(f"{P}cobble.png")


def sea():
    """The warm Pacific bay (30 x 30 m): turquoise to blue, light wave strokes and sparkles (big, no shimmer)."""
    c = BC(30.0, 30.0, 1024, hx("#1E8AA8"))
    r = random.Random(1311)
    for _ in range(260):
        x, z = r.uniform(-15, 15), r.uniform(-15, 15)
        L = r.uniform(0.8, 2.4)
        c.line([(x, z), (x + L * 0.5, z + 0.12), (x + L, z)], hx(r.choice(["#3AA8C0", "#62C2D2", "#16708E"]), 200),
               0.09)
    for _ in range(70):
        c.ell(r.uniform(-15, 15), r.uniform(-15, 15), 0.12, 0.05, hx("#DFF4F6", 200))
    c.save(f"{P}sea.png")


def colonial():
    """Colonial house fronts of Panama (6 x 6 m, two floors): coloured plaster, an arched door and two shuttered
    windows below, two tall balcony doors with green shutters above, a cornice, worn plaster patches."""
    for k, col in enumerate(("#E8C46A", "#7AB0C8", "#E89A8A", "#E6DCC4")):
        w, h = 6.0, 6.0
        c = BC(w, h, 900, hx(col))
        r = random.Random(1321 + k)
        for _ in range(8):
            c.ell(r.uniform(-2.6, 2.6), r.uniform(-2.6, 2.6), r.uniform(0.2, 0.6), r.uniform(0.1, 0.3),
                  mul(col, r.uniform(0.86, 0.94)))
        c.rect(-w / 2, -2.6, w / 2, -3.0, mul(col, 0.7))                                    # plinth
        c.rect(-w / 2, 0.05, w / 2, -0.15, hx("#F2EEE4"))                                   # floor band
        c.rect(-w / 2, 3.0, w / 2, 2.7, hx("#F2EEE4"))                                      # cornice
        # ground floor: arched door in the middle, two windows with bars
        c.rect(-0.7, -0.9, 0.7, -3.0, hx("#5A3A22"))
        c.ell(0.0, -0.9, 0.7, 0.55, hx("#5A3A22"))
        c.rect(-0.6, -0.9, 0.6, -3.0, hx("#7A4A2A"))
        c.ell(0.0, -0.9, 0.6, 0.45, hx("#7A4A2A"))
        c.line([(0.0, -0.5), (0.0, -3.0)], hx("#4A2A16"), 0.04)
        for x in (-2.0, 2.0):
            c.rect(x - 0.55, -0.7, x + 0.55, -2.1, hx("#F2EEE4"))
            c.rect(x - 0.45, -0.8, x + 0.45, -2.0, hx("#2E4A5E"))
            for j in range(5):
                c.line([(x - 0.36 + j * 0.18, -0.8), (x - 0.36 + j * 0.18, -2.0)], hx("#2A2A2E"), 0.03)
        # upper floor: tall balcony doors with green shutters
        for x in (-1.6, 1.6):
            c.rect(x - 0.6, 2.3, x + 0.6, 0.15, hx("#F2EEE4"))
            c.rect(x - 0.5, 2.2, x + 0.5, 0.15, hx("#3A5A6A"))
            for sx in (-1, 1):
                c.rect(x + sx * 0.5, 2.2, x + sx * 0.95, 0.15, hx("#3A7A4A"))
                for j in range(9):
                    zz = 2.1 - j * 0.22
                    c.line([(x + sx * 0.52, zz), (x + sx * 0.93, zz)], hx("#2A5A36"), 0.03)
        finish(c, 5, 1325 + k, sides=False, top=1.04, bottom=0.92)
        c.save(f"{P}house{k}.png")


def jungle_floor():
    """Jungle floor patch (14 x 14 m, transparent edge): dark soil, fallen leaves in several greens and browns."""
    c = Canvas(14.0, 14.0, 1024)
    c.ell(0, 0, 6.8, 6.8, hx("#4A5A2A", 220))
    r = random.Random(1331)
    for _ in range(700):
        x, z = r.uniform(-6.2, 6.2), r.uniform(-6.2, 6.2)
        if x * x + z * z > 38:
            continue
        a = r.uniform(0, np.pi)
        L = r.uniform(0.12, 0.3)
        c.line([(x, z), (x + L * np.cos(a), z + L * np.sin(a))],
               hx(r.choice(["#5A7A2A", "#3A5A22", "#8A6A3A", "#6A8A3A", "#A88A4A"]), 230), 0.06)
    c.save(f"{P}jfloor.png")


def path():
    """The muddy jungle path (3 x 12 m): brown earth, puddles, footprints, a few roots."""
    c = Canvas(3.0, 12.0, 512)
    c.rect(-1.3, 6.0, 1.3, -6.0, hx("#7A5A3A"), r=0.4)
    r = random.Random(1341)
    for _ in range(140):
        x, z = r.uniform(-1.1, 1.1), r.uniform(-5.8, 5.8)
        c.ell(x, z, 0.06, 0.1, hx(r.choice(["#5A4028", "#8A6A48", "#6A4A30"]), 200))
    for _ in range(4):
        c.ell(r.uniform(-0.6, 0.6), r.uniform(-5, 5), 0.3, 0.18, hx("#5A6A6A", 150))
    for _ in range(5):
        x, z = r.uniform(-1.2, 1.2), r.uniform(-5, 5)
        c.line([(x, z), (x + 0.5, z + 0.1)], hx("#4A3420", 220), 0.06)
    c.save(f"{P}path.png")


def city_facades():
    """City house fronts of 1906 (8 x 10 m, three floors above the shop): red or yellow brick, tall sash windows
    with white frames and lintels, a cornice; the ground floor is built in 3D."""
    for k, col in enumerate(("#A8503A", "#C8A06A", "#8A4A3A", "#B8784A")):
        w, h = 8.0, 10.0
        c = BC(w, h, 900, hx(col))
        r = random.Random(1351 + k)
        z = h / 2
        row = 0
        while z > -h / 2:
            x = -w / 2 - (0.13 if row % 2 else 0.0)
            while x < w / 2:
                c.rect(x + 0.012, z - 0.012, x + 0.25, z - 0.1, mul(col, r.uniform(0.88, 1.06)))
                x += 0.26
            z -= 0.11
            row += 1
        c.rect(-w / 2, h / 2, w / 2, h / 2 - 0.5, hx("#E2DAC4"))
        for x in np.arange(-w / 2 + 0.2, w / 2, 0.4):
            c.rect(x, h / 2 - 0.5, x + 0.2, h / 2 - 0.7, hx("#E2DAC4"))
        for fl in range(3):
            zc = 3.3 - fl * 3.0
            for x in (-2.6, -0.9, 0.9, 2.6):
                c.rect(x - 0.55, zc + 1.0, x + 0.55, zc - 1.0, hx("#F2EEE4"))
                c.rect(x - 0.45, zc + 0.9, x + 0.45, zc - 0.9, hx("#2E4A6A"))
                c.line([(x - 0.45, zc), (x + 0.45, zc)], hx("#F2EEE4"), 0.06)
                c.line([(x, zc + 0.9), (x, zc - 0.9)], hx("#F2EEE4"), 0.04)
                c.rect(x - 0.7, zc + 1.25, x + 0.7, zc + 1.0, hx("#E2DAC4"))
                c.rect(x - 0.6, zc - 1.0, x + 0.6, zc - 1.12, hx("#E2DAC4"))
                soft(c, lambda L, x=x, zc=zc: L.line([(x - 0.3, zc + 0.8), (x - 0.1, zc + 0.2)], hx("#FFFFFF", 60),
                                                     0.08), 0.03)
        finish(c, 4, 1355 + k, sides=False, top=1.03, bottom=0.93)
        c.save(f"{P}city{k}.png")


def bamboo():
    """Bamboo house wall of Ecuador (4 x 3 m): split bamboo canes side by side, nodes, a woven mat band."""
    w, h = 4.0, 3.0
    c = BC(w, h, 900, hx("#C8A86A"))
    r = random.Random(1361)
    x = -w / 2
    while x < w / 2:
        cw = r.uniform(0.09, 0.12)
        col = hmul("#C8A86A", r.uniform(0.82, 1.08))
        c.rect(x, h / 2, x + cw - 0.01, -h / 2, col)
        c.line([(x + cw * 0.3, h / 2), (x + cw * 0.3, -h / 2)], hx("#FFFFFF", 40), 0.012)
        for zz in np.arange(-h / 2 + r.uniform(0.2, 0.5), h / 2, r.uniform(0.6, 0.8)):
            c.rect(x, zz + 0.015, x + cw - 0.01, zz - 0.015, mul(col, 0.7))
        x += cw
    c.rect(-w / 2, 0.5, w / 2, 0.1, hx("#A8884A"))
    for xx in np.arange(-w / 2, w / 2, 0.08):
        c.line([(xx, 0.5), (xx + 0.08, 0.1)], hx("#8A6A3A"), 0.012)
    finish(c, 6, 1362, sides=False)
    c.save(f"{P}bamboo.png")


def field():
    """A green terrace field patch (10 x 10 m, transparent edge): crop rows."""
    c = Canvas(10.0, 10.0, 768)
    c.rect(-4.8, 4.8, 4.8, -4.8, hx("#5AA040", 230), r=0.8)
    z = 4.5
    while z > -4.5:
        c.line([(-4.5, z), (4.5, z)], hx("#3A7A2A", 230), 0.18)
        z -= 0.5
    c.save(f"{P}field.png")


def clay():
    """The red-brown clay of the canal cut (12 x 12 m): layers, rock lumps, tool marks."""
    c = BC(12.0, 12.0, 768, hx("#A8683E"))
    r = random.Random(1371)
    for z in np.arange(-6, 6, 0.7):
        c.line([(-6, z), (6, z + r.uniform(-0.2, 0.2))], mul("#A8683E", r.uniform(0.82, 1.1)), 0.25)
    for _ in range(90):
        c.ell(r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0.08, 0.3), r.uniform(0.06, 0.2),
              hx(r.choice(["#7A5A44", "#C8885A", "#8A7A6A"])))
    c.save(f"{P}clay.png")


# =============================================================================== signs, map, paper
def signs():
    arrow_sign()
    board(f"{P}sign_hute", ["HÜTE"], "#F2E6C4", "#7A2A1A", 1.2, 0.4)
    board(f"{P}sign_hafen", ["HAFEN"], "#2E5A7A", "#F2EEE4", 1.2, 0.36)
    board(f"{P}sign_panamahut", ["PANAMAHUT"], "#1E3A2E", "#F2D27A", 3.6, 0.7)
    board(f"{P}sign_zeitung", ["ZEITUNG"], "#7A1E1E", "#F2EEE4", 2.4, 0.5)
    board(f"{P}sign_baeckerei", ["BÄCKEREI"], "#F2E6C4", "#5A2A1A", 2.6, 0.5)
    board(f"{P}sign_hotel", ["HOTEL"], "#1E2A4A", "#F2EEE4", 2.0, 0.5)
    board(f"{P}sign_bahn", ["KANALBAHN"], "#2A2A2E", "#F2D27A", 1.6, 0.36)
    the_map()
    route()
    photo()
    news()
    tag()
    weave()


def board(name, lines, bg, fg, w, h):
    c = BC(w, h, 768, hx(bg))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=mul(bg, 0.6), width=0.025)
    n = len(lines)
    sz = h * (0.55 if n == 1 else 0.34)
    for i, t in enumerate(lines):
        z = (n - 1) / 2 * sz * 1.2 - i * sz * 1.2
        text(c, 0, z, t, sz, hx(fg), maxw=w * 0.88)
    c.save(f"{name}.png")


def arrow_sign():
    """The jungle signpost (2.2 x 0.6 m): a weathered plank cut as an arrow pointing to the right, KALIFORNIEN."""
    w, h = 2.2, 0.6
    c = Canvas(w, h, 1024)
    pts = [(-1.08, 0.24), (0.78, 0.24), (1.08, 0.0), (0.78, -0.24), (-1.08, -0.24)]
    c.poly(pts, hx("#B8905A"))
    r = random.Random(1381)
    for _ in range(26):
        x, z = r.uniform(-1.0, 0.6), r.uniform(-0.2, 0.2)
        c.line([(x, z), (x + r.uniform(0.2, 0.5), z + r.uniform(-0.01, 0.01))], hx("#9A7240"), 0.006)
    c.line(pts + [pts[0]], hx("#5A3A1E"), 0.025)
    c.ell(-0.95, 0.0, 0.03, 0.03, hx("#3A2A1A"))
    text(c, -0.12, -0.005, "KALIFORNIEN", 0.27, hx("#2A1A0E"), maxw=1.62)
    c.save(f"{P}sign_kalif.png")


# the map board (1.6 x 1.2 m): Central America and the north-west of South America (lon -92..-66, lat -14..16),
# NO names; the Panama dot (Panama City) and the spot in Ecuador (the hat coast near Montecristi), board metres
def LL(lon, lat):
    return ((lon + 79.0) * 0.0585, (lat - 1.0) * 0.0373)


PANAMA_DOT = LL(-79.5, 9.0)
ECUADOR_DOT = LL(-80.3, -1.2)
COAST = [(-100, 17), (-96, 15.8), (-92.5, 14.5), (-91, 13.9), (-88, 13.2), (-87.5, 12.9), (-86, 11.5),
         (-85.7, 10.5), (-84.7, 9.6), (-83.5, 8.4), (-82, 8.2), (-80.5, 7.4), (-80, 7.6), (-79.6, 8.9), (-78.5, 8.4),
         (-77.9, 7.2), (-77.5, 6.5), (-77.3, 4.0), (-78.2, 2.5), (-79.0, 1.4), (-80.1, 0.6), (-80.9, -2.2),
         (-81.3, -4.5), (-79.9, -6.5), (-78.5, -9.0), (-76.5, -13.0), (-72.0, -17.0), (-60, -17), (-60, 10),
         (-61, 10), (-64, 10.5), (-68, 10.6), (-70, 12), (-71.5, 11.8), (-72.5, 11.5), (-75, 10.8), (-76, 9.4),
         (-77.3, 8.6), (-78, 9.3), (-79.5, 9.6), (-80.5, 9.1), (-81.8, 9.0), (-82.5, 9.6), (-83.6, 10.9),
         (-83.6, 12.5), (-83.2, 14.9), (-85, 16), (-88, 15.8), (-88.3, 18.5), (-87, 21.5), (-100, 21.5)]


def _land(c, col, edge):
    pts = [LL(lo, la) for lo, la in COAST]
    c.poly(pts, hx(col))
    c.line(pts + [pts[0]], hx(edge), 0.008)


def the_map():
    w, h = 1.6, 1.2
    c = BC(w, h, 1024, hx("#E8D8B0"))
    c.rect(-0.76, 0.56, 0.76, -0.56, hx("#9EC6D6"))
    _land(c, "#C8D896", "#5A6A3A")
    c.rect(-0.8, 0.6, -0.76, -0.6, hx("#E8D8B0"))                                       # margins over the land
    c.rect(0.76, 0.6, 0.8, -0.6, hx("#E8D8B0"))
    c.rect(-0.8, -0.56, 0.8, -0.6, hx("#E8D8B0"))
    c.rect(-0.8, 0.6, 0.8, 0.56, hx("#E8D8B0"))
    r = random.Random(1391)
    for _ in range(40):                                                                # the Andes (hill strokes)
        t = r.uniform(0, 1)
        x, z = LL(-78.6 + 1.5 * t + r.uniform(-0.6, 0.6), 4.0 - 16 * t)
        c.line([(x - 0.02, z), (x, z + 0.02), (x + 0.02, z)], hx("#7A8A4A", 220), 0.006)
    for k in range(8):                                                                 # compass rose
        a = k * np.pi / 4
        L = 0.08 if k % 2 == 0 else 0.045
        c.line([(-0.6, -0.4), (-0.6 + L * np.sin(a), -0.4 + L * np.cos(a))], hx("#6A4A2A"), 0.007)
    c.ell(PANAMA_DOT[0], PANAMA_DOT[1], 0.022, 0.022, hx("#C8302A"))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#8A6A40"), width=0.035)
    finish(c, 5, 1392, sides=False, top=1.0, bottom=0.95)
    c.save(f"{P}map.png")


def route():
    """The red dotted route from the Panama dot to the spot in Ecuador, with an arrow head (alpha)."""
    w, h = 1.6, 1.2
    c = Canvas(w, h, 1024)
    (x0, z0), (x1, z1) = PANAMA_DOT, ECUADOR_DOT
    n = 9
    for k in range(1, n):
        t = k / n
        x = x0 + (x1 - x0) * t + 0.05 * np.sin(t * np.pi)
        z = z0 + (z1 - z0) * t
        c.ell(x, z, 0.016, 0.016, hx("#C8302A"))
    c.poly([(x1, z1 - 0.03), (x1 - 0.045, z1 + 0.05), (x1 + 0.05, z1 + 0.04)], hx("#C8302A"))
    c.ell(x1, z1, 0.03, 0.03, None, outline=hx("#C8302A"), width=0.012)
    c.save(f"{P}route.png")


def _roosevelt_photo(c, x0=0.0, z0=0.0, s=1.0, sepia=True):
    """The famous photo, drawn simply: the steam shovel's cab and boom, Roosevelt in the white suit and the straw
    hat, round glasses, moustache, the big grin (sepia)."""
    def P_(x, z):
        return (x0 + x * s, z0 + z * s)
    bg = "#D8C8A0" if sepia else "#C8D8E8"
    c.rect(x0 - 0.5 * s, z0 + 0.4 * s, x0 + 0.5 * s, z0 - 0.4 * s, hx(bg))
    c.poly([P_(-0.5, -0.4), P_(-0.5, -0.1), P_(0.5, -0.2), P_(0.5, -0.4)], hx("#A8946A"))     # ground
    c.rect(*P_(-0.5, 0.25), *P_(-0.05, -0.25), hx("#5A4A36"))                                 # the shovel cab
    c.rect(*P_(-0.42, 0.15), *P_(-0.2, -0.05), hx("#3A2E22"))
    c.line([P_(0.0, -0.1), P_(0.45, 0.38)], hx("#4A3A2A"), 0.05 * s)                           # the boom
    c.rect(*P_(-0.02, -0.0), *P_(0.26, -0.36), hx("#EEE6D2"))                                # the white suit
    c.line([P_(0.12, -0.02), P_(0.12, -0.36)], hx("#B8AE98"), 0.01 * s)
    c.rect(*P_(0.03, 0.2), *P_(0.21, 0.0), hx("#D8B898"))                                    # face
    c.rect(*P_(-0.03, 0.25), *P_(0.27, 0.21), hx("#E8D8A8"))                                 # hat brim
    c.rect(*P_(0.03, 0.33), *P_(0.21, 0.24), hx("#E8D8A8"))                                  # crown
    c.rect(*P_(0.03, 0.26), *P_(0.21, 0.24), hx("#2A2420"))                                  # band
    for sx in (0.08, 0.16):
        c.ell(*P_(sx, 0.13), 0.022 * s, 0.022 * s, None, outline=hx("#2A2420"), width=0.006 * s)
    c.rect(*P_(0.06, 0.07), *P_(0.18, 0.05), hx("#5A3A22"))                                  # moustache
    c.rect(*P_(0.08, 0.045), *P_(0.16, 0.025), hx("#F8F4EC"))                                # the grin


def photo():
    c = BC(1.0, 0.8, 768, hx("#D8C8A0"))
    _roosevelt_photo(c)
    c.rect(-0.5, 0.4, 0.5, -0.4, None, outline=hx("#F2EEE4"), width=0.05)
    c.save(f"{P}photo.png")


def news():
    """The newspaper page (0.6 x 0.8 m): masthead ZEITUNG, headline DER PRÄSIDENT IN PANAMA, the big photo,
    columns of grey text."""
    w, h = 0.6, 0.8
    c = BC(w, h, 768, hx("#EEE6D2"))
    text(c, 0, 0.34, "ZEITUNG", 0.075, hx("#1E1E24"), maxw=0.54)
    c.line([(-0.28, 0.295), (0.28, 0.295)], hx("#1E1E24"), 0.005)
    text(c, 0, 0.25, "DER PRÄSIDENT", 0.05, hx("#1E1E24"), maxw=0.54)
    text(c, 0, 0.195, "IN PANAMA", 0.05, hx("#1E1E24"), maxw=0.54)
    _roosevelt_photo(c, 0.0, -0.02, s=0.5)
    r = random.Random(1401)
    for col in (-0.2, 0.0, 0.2):
        z = -0.25
        while z > -0.37:
            c.line([(col - 0.08, z), (col + r.uniform(0.0, 0.08), z)], hx("#6A6A72"), 0.006)
            z -= 0.018
    c.save(f"{P}news.png")


def tag():
    """The tag of the finished hat (0.5 x 0.22 m): cream card, red border, ECUADORHUT, a string hole."""
    w, h = 0.5, 0.22
    c = BC(w, h, 768, hx("#F4ECD6"))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#C8302A"), width=0.012)
    c.ell(-0.21, 0.0, 0.014, 0.014, hx("#8A7A5A"))
    text(c, 0.02, 0.0, "ECUADORHUT", 0.085, hx("#1E1E24"), maxw=0.4)
    c.save(f"{P}tag_ecuadorhut.png")


def weave():
    """The fine weave seen from above (alpha disc, 1 x 1 m): concentric rings of tiny diagonal stitches from the
    crown's centre outwards (the 'rosette' every Panama hat starts with); and a square straw tile."""
    c = Canvas(1.0, 1.0, 1024)
    c.ell(0, 0, 0.49, 0.49, hx("#E6D29A"))
    r = random.Random(1411)
    for rad in np.arange(0.02, 0.49, 0.018):
        n = int(2 * np.pi * rad / 0.016)
        for k in range(n):
            a = 2 * np.pi * k / n + (0.5 if int(rad * 100) % 2 else 0.0) * 2 * np.pi / n
            x, z = rad * np.cos(a), rad * np.sin(a)
            c.line([(x, z), (x + 0.008 * np.cos(a + 0.9), z + 0.008 * np.sin(a + 0.9))],
                   hx(r.choice(["#C8B070", "#F2E2AA", "#D8C084"])), 0.004)
    c.ell(0, 0, 0.49, 0.49, None, outline=hx("#C8B070"), width=0.006)
    c.save(f"{P}weave.png")
    c = BC(1.0, 1.0, 512, hx("#E2CC8E"))
    for zz in np.arange(-0.5, 0.5, 0.025):
        for xx in np.arange(-0.5, 0.5, 0.05):
            o = 0.025 if int((zz + 0.5) / 0.025) % 2 else 0.0
            c.rect(xx + o, zz + 0.022, xx + o + 0.045, zz + 0.003, mul(STRAW, r.uniform(0.9, 1.06)), r=0.008)
    c.save(f"{P}straw.png")


GROUPS = {"outfits": [roosevelt, diggers, sellers, workers, photographer, citizens, ecuador], "faces": [faces],
          "world": [world], "signs": [signs]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
