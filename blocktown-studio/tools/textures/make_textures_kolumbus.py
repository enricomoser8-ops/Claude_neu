"""Textures of the KOLUMBUS 1492 world (prefix ko_): KOLUMBUS (the hero: a red-brown long coat of the 1490s with a
dark velvet facing, a white shirt collar, a dark belt with a leather pouch, dark hose and brown boots; grey-white
shoulder-length hair, friendly face, light blue eyes: neutral smile determined proud talk closed worried curious
laugh shock excited), the SCHOLARS of the Spanish university (k = 0..3: long dark robes in black, navy, dark brown and
maroon with a white collar band, a cord belt and wide sleeves; beards of different colours), the WRITER of 1828 (a
dark blue tailcoat, a buff waistcoat, a high white collar with a cravat, light trousers), the old GREEK scholar (a
white toga with a blue key border, bare arms, sandals), the SAILORS of the caravel (k = 0..2: a loose shirt with a
red vest, a blue-grey tunic with a rope belt, a brown jerkin; knee breeches), the STUDENT (a grey-brown short robe)
and the TOWNSFOLK (k = 0 woman with an apron, k = 1 merchant in a mustard doublet, k = 2 bookseller with an apron);
and the world images: cobbles, quay stones, the sea, shallow turquoise water, sand, whitewashed house fronts with
balconies, the university front, hall floor tiles, the study wallpaper, Greek marble, the open BOOK (its picture:
scholars laughing at Kolumbus), the FLAT EARTH drawing, the writer's handwritten pages, the SEA CHART (SPANIEN on the
right, the empty ocean, ASIEN on the left, a dashed line, WESTEN with an arrow), the red arrow pieces, Kolumbus's
hand map with ASIEN, and the short German signs (UNIVERSITÄT, BÜCHER, HAFEN).
Used by tools/blender/lib/kolumbus1492.py and kolumbus_people.py (video videos/10-kolumbus).

    python3 tools/textures/make_textures_kolumbus.py               # everything
    python3 tools/textures/make_textures_kolumbus.py faces         # only some groups: outfits faces world signs

No flags, no coats of arms, no crosses on sails, no emblems, no logos; text only in short German words.
"""
import random
import sys
import time

import numpy as np

import faces as F
from toolkit import (BC, Canvas, hx, mul, finish, folds, buttons, stitch, text, body_parts, soft, leg,
                     FACE_W, FACE_H)
from faces import draw, BLK, WHT, E

P = "ko_"
# expressions per figure (kolumbus_people.py uses the same lists: keep them identical)
KOL_EXPRS = ["neutral", "smile", "determined", "proud", "talk", "closed", "worried", "curious", "laugh", "shock",
             "excited"]
GEN_EXPRS = ["neutral", "smile", "talk", "closed", "worried", "curious", "laugh", "determined", "proud", "smirk",
             "deadpan", "suspicious", "shock", "excited"]

COAT = "#8A3A24"                             # Kolumbus: red-brown coat
COAT_D = "#5E2416"
VELVET = "#3A1E1A"
SCH = ["#2A2630", "#26304A", "#3E2E26", "#4A2028"]    # scholars' robes
WRI = "#2A3A5A"                              # the writer's tailcoat
TOGA = "#EEE8DA"
TOGA_B = "#2E5A9A"
SAI = ["#E8E0CC", "#5A6E86", "#7A5232"]      # sailors' tops
STU = "#6E6458"


# =============================================================================== outfits
def coat_front(c, w, base, dark, facing, shirt="#F2EEE4"):
    """A long open coat seen from the front: dark velvet facing down the opening, the shirt collar, a belt with a
    pouch, two seams and soft folds."""
    c.poly([(-0.12, 0.37), (0.0, 0.25), (0.12, 0.37)], hx(shirt))                 # shirt collar (V)
    c.line([(-0.12, 0.37), (0.0, 0.25), (0.12, 0.37)], mul(shirt, 0.8), 0.008)
    for sx in (-1, 1):                                                            # velvet facing
        c.poly([(sx * 0.12, 0.37), (sx * 0.2, 0.37), (sx * 0.08, -0.37), (sx * 0.015, -0.37), (sx * 0.015, 0.22)],
               hx(facing))
    c.rect(-0.37, -0.1, 0.37, -0.16, hx("#2A1E16"))                               # belt
    c.rect(-0.04, -0.095, 0.04, -0.165, hx("#C8A048"), r=0.008)                  # buckle
    c.rect(0.12, -0.16, 0.26, -0.3, hx("#6A4428"), r=0.02)                       # pouch
    c.rect(0.12, -0.16, 0.26, -0.2, hx("#55361E"), r=0.01)
    stitch(c, [(0.13, -0.29), (0.25, -0.29)], hx("#9A7048"), dash=0.015, w=0.004)
    for sx in (-1, 1):
        c.line([(sx * 0.3, 0.3), (sx * 0.27, -0.37)], mul(base, 0.82), 0.006)
    folds(c, [[(-0.26, 0.05), (-0.22, -0.08)], [(0.27, 0.1), (0.24, -0.05)], [(-0.2, -0.22), (-0.16, -0.37)]],
          col=(0, 0, 0, 55))


def kolumbus():
    """Kolumbus: the red-brown long coat with the dark velvet facing, shirt collar, belt and pouch; sleeves with a
    darker turned-back cuff; dark hose and brown boots."""
    def back(c, w):
        c.rect(-0.37, -0.1, 0.37, -0.16, hx("#2A1E16"))
        c.line([(0.0, 0.3), (0.0, -0.37)], mul(COAT, 0.78), 0.008)
        c.rect(-0.16, 0.37, 0.16, 0.3, hx(VELVET), r=0.02)                       # collar at the back
        folds(c, [[(-0.18, 0.25), (-0.12, -0.08)], [(0.18, 0.25), (0.12, -0.08)], [(-0.1, -0.2), (-0.08, -0.37)]],
              col=(0, 0, 0, 50))

    def side(c, w):
        c.rect(-w / 2, -0.1, w / 2, -0.16, hx("#2A1E16"))
        folds(c, [[(-0.05, 0.25), (0.02, -0.08)], [(0.04, -0.2), (0.0, -0.37)]], col=(0, 0, 0, 45))

    def sleeve(c, w):
        c.rect(-w / 2, -0.22, w / 2, -0.31, hx(VELVET))                          # turned-back cuff
        c.rect(-w / 2, -0.31, w / 2, -0.37, hx("#F2EEE4"))                       # the shirt cuff
        stitch(c, [(-w / 2, -0.225), (w / 2, -0.225)], mul(VELVET, 1.6), dash=0.02, w=0.004)
        folds(c, [[(-0.05, 0.12), (0.05, -0.04)], [(0.06, 0.24), (-0.02, 0.1)]], col=(0, 0, 0, 45))

    body_parts(f"{P}kol", COAT, lambda c, w: coat_front(c, w, COAT, COAT_D, VELVET), back, side, sleeve, seed=1001)
    c = BC(0.36, 0.62, 420, hx("#3A3036"))                                      # hose + boots
    c.line([(0.0, 0.31), (0.0, -0.05)], mul("#3A3036", 0.75), 0.008)
    c.rect(-0.18, -0.04, 0.18, -0.31, hx("#6A4428"))
    c.rect(-0.18, -0.04, 0.18, -0.08, hx("#7E5634"))
    soft(c, lambda L: L.line([(-0.08, -0.1), (-0.06, -0.29)], hx("#FFFFFF", 50), 0.03), 0.02)
    finish(c, 5, 1005, top=1.05, bottom=0.9)
    c.save(f"{P}kol_leg.png")
    # the coat skirt (the frustum below the belt: wraps around, 2.0 x 0.7 m), opening at the front (middle)
    c = BC(2.0, 0.7, 1024, hx(COAT))
    for x in (-0.6, -0.25, 0.25, 0.6):
        c.line([(x, 0.35), (x * 1.08, -0.35)], mul(COAT, 0.8), 0.012)
    c.rect(-0.04, 0.35, 0.04, -0.35, hx(VELVET))                                 # the opening seen from the front
    c.rect(-1.0, -0.3, 1.0, -0.35, hx(COAT_D))                                   # hem
    finish(c, 5, 1006, sides=False)
    c.save(f"{P}kol_skirt.png")


def robe_front(c, w, base, collar="#F2EEE4", seed=1):
    """A scholar's long robe: a white collar band, a row of small dark buttons, a cord belt with tassels, a hood
    edge on the shoulders, long soft folds."""
    c.rect(-0.16, 0.37, 0.16, 0.32, hx(collar), r=0.015)
    c.rect(-0.37, 0.37, -0.18, 0.3, mul(base, 1.25), r=0.03)                     # hood edge
    c.rect(0.18, 0.37, 0.37, 0.3, mul(base, 1.25), r=0.03)
    buttons(c, 0.0, [0.26, 0.18, 0.1, 0.02], col="#8A8478", r=0.013, hole=False)
    c.line([(-0.37, -0.12), (0.37, -0.14)], hx("#C8B890"), 0.018)                # cord belt
    c.line([(0.1, -0.14), (0.12, -0.32)], hx("#C8B890"), 0.012)
    c.ell(0.12, -0.33, 0.02, 0.025, hx("#B8A878"))
    folds(c, [[(-0.25, 0.2), (-0.22, -0.37)], [(0.24, 0.22), (0.2, -0.37)], [(-0.08, -0.16), (-0.1, -0.37)]],
          col=(0, 0, 0, 60))


def scholars():
    """The four scholars of the university: long dark robes, white collar band, cord belt, wide sleeves with a
    lighter lining at the cuff; the robe skirt image for the frustum."""
    for k, base in enumerate(SCH):
        def back(c, w, b=base):
            c.poly([(-0.3, 0.37), (0.3, 0.37), (0.16, 0.05), (-0.16, 0.05)], mul(b, 1.3))   # the hood on the back
            c.line([(-0.16, 0.05), (0.16, 0.05)], mul(b, 0.7), 0.01)
            c.line([(-0.37, -0.12), (0.37, -0.14)], hx("#C8B890"), 0.018)
            folds(c, [[(-0.2, 0.0), (-0.18, -0.37)], [(0.2, 0.0), (0.18, -0.37)]], col=(0, 0, 0, 55))

        def sleeve(c, w, b=base):
            c.rect(-w / 2, -0.24, w / 2, -0.37, mul(b, 1.45))                    # wide cuff with the lining
            c.line([(-w / 2, -0.24), (w / 2, -0.24)], mul(b, 0.7), 0.01)
            folds(c, [[(-0.06, 0.2), (0.04, -0.2)], [(0.07, 0.3), (0.02, 0.0)]], col=(0, 0, 0, 50))

        body_parts(f"{P}sch{k}", base, lambda c, w, b=base: robe_front(c, w, b, seed=k), back,
                   lambda c, w, b=base: (c.line([(-w / 2, -0.12), (w / 2, -0.13)], hx("#C8B890"), 0.018),
                                         folds(c, [[(0.0, 0.25), (0.02, -0.37)]], col=(0, 0, 0, 50))),
                   sleeve, seed=1011 + k)
        leg(f"{P}sch{k}", base, seed=1015 + k)
        c = BC(2.0, 0.7, 1024, hx(base))
        for x in (-0.8, -0.45, -0.15, 0.15, 0.45, 0.8):
            c.line([(x, 0.35), (x * 1.1, -0.35)], mul(base, 0.72), 0.016)
        c.rect(-1.0, -0.3, 1.0, -0.35, mul(base, 0.8))
        finish(c, 5, 1019 + k, sides=False)
        c.save(f"{P}sch{k}_robe.png")


def writer():
    """The writer of 1828: a dark blue tailcoat with brass buttons, a buff waistcoat, a high white collar and a
    white cravat; light trousers and black shoes."""
    def front(c, w):
        c.poly([(-0.13, 0.37), (0.13, 0.37), (0.1, -0.2), (-0.1, -0.2)], hx("#D8C08A"))          # waistcoat
        buttons(c, 0.0, [0.12, 0.04, -0.04, -0.12], col="#8A6A3A", r=0.011, hole=False)
        c.poly([(-0.09, 0.37), (0.09, 0.37), (0.06, 0.22), (-0.06, 0.22)], hx("#F4F0E6"))       # cravat
        c.ell(0.0, 0.24, 0.05, 0.035, hx("#F4F0E6"))
        c.line([(-0.06, 0.24), (0.06, 0.24)], hx("#D8D2C4"), 0.006)
        for sx in (-1, 1):
            c.poly([(sx * 0.13, 0.37), (sx * 0.28, 0.37), (sx * 0.15, 0.05), (sx * 0.1, -0.2)], mul(WRI, 1.25))  # lapels
            buttons(c, sx * 0.2, [-0.05, -0.15, -0.25], col="#D8B048", r=0.013, hole=False)
        folds(c, [[(-0.27, 0.1), (-0.24, -0.3)], [(0.27, 0.1), (0.24, -0.3)]], col=(0, 0, 0, 55))

    def back(c, w):
        c.line([(0.0, 0.3), (0.0, -0.37)], mul(WRI, 0.7), 0.008)
        buttons(c, -0.06, [-0.12], col="#D8B048", r=0.013, hole=False)
        buttons(c, 0.06, [-0.12], col="#D8B048", r=0.013, hole=False)
        c.rect(-0.2, 0.37, 0.2, 0.31, mul(WRI, 1.25), r=0.02)

    def sleeve(c, w):
        c.rect(-w / 2, -0.28, w / 2, -0.33, mul(WRI, 1.2))
        c.rect(-w / 2, -0.33, w / 2, -0.37, hx("#F4F0E6"))
        buttons(c, 0.08, [-0.305], col="#D8B048", r=0.01, hole=False)
        folds(c, [[(-0.05, 0.12), (0.05, -0.04)]], col=(0, 0, 0, 45))

    body_parts(f"{P}wri", WRI, front, back, None, sleeve, seed=1031)
    leg(f"{P}wri", "#C8B48A", cuff="#1E1C20", seed=1032)
    c = BC(2.0, 0.5, 1024, hx(WRI))                                             # the tails
    c.rect(-0.12, 0.25, 0.12, -0.25, hx("#C8B48A"))                              # open at the front
    for x in (-0.7, -0.35, 0.35, 0.7):
        c.line([(x, 0.25), (x * 1.05, -0.25)], mul(WRI, 0.72), 0.012)
    finish(c, 5, 1033, sides=False)
    c.save(f"{P}wri_tails.png")


def _meander(c, x0, x1, z, h, col):
    """A simple Greek key border band (geometric)."""
    c.rect(x0, z + h / 2, x1, z - h / 2, hx(col))
    x = x0 + 0.01
    s = h * 0.7
    while x < x1 - s:
        c.line([(x, z - s / 2), (x, z + s / 2), (x + s, z + s / 2), (x + s, z - s / 4), (x + s / 2, z - s / 4)],
               hx("#F2ECDC"), h * 0.14, joint=None)
        x += s * 1.25


def greek():
    """The old Greek scholar: a white toga draped from the left shoulder (a diagonal fold band with the blue key
    border), the chiton below; skirt image for the long frustum."""
    def front(c, w):
        c.poly([(0.37, 0.37), (0.12, 0.37), (-0.37, -0.25), (-0.37, -0.37), (-0.15, -0.37)], mul(TOGA, 0.94))
        c.line([(0.12, 0.37), (-0.37, -0.25)], hx(TOGA_B), 0.03)
        c.line([(0.37, 0.25), (-0.15, -0.37)], mul(TOGA, 0.78), 0.012)
        c.poly([(-0.1, 0.37), (0.0, 0.28), (0.1, 0.37)], mul(TOGA, 0.82))
        folds(c, [[(0.25, 0.3), (-0.2, -0.3)], [(0.3, 0.1), (0.0, -0.3)], [(-0.2, 0.25), (-0.25, 0.0)]],
              col=(0, 0, 0, 45))

    def back(c, w):
        c.poly([(-0.37, 0.37), (-0.12, 0.37), (0.37, -0.25), (0.37, -0.37), (0.15, -0.37)], mul(TOGA, 0.94))
        c.line([(-0.12, 0.37), (0.37, -0.25)], hx(TOGA_B), 0.03)
        folds(c, [[(-0.25, 0.3), (0.2, -0.3)]], col=(0, 0, 0, 45))

    body_parts(f"{P}gre", TOGA, front, back, lambda c, w: folds(c, [[(0.0, 0.3), (0.02, -0.3)]], col=(0, 0, 0, 40)),
               None, seed=1041)
    leg(f"{P}gre", TOGA, seed=1042)
    c = BC(2.0, 0.8, 1024, hx(TOGA))
    for x in (-0.85, -0.5, -0.2, 0.15, 0.45, 0.8):
        c.line([(x, 0.4), (x + 0.04, -0.4)], mul(TOGA, 0.82), 0.014)
    _meander(c, -1.0, 1.0, -0.33, 0.07, TOGA_B)
    finish(c, 4, 1043, sides=False)
    c.save(f"{P}gre_robe.png")


def sailors():
    """Sailors of the caravel: k = 0 loose off-white shirt with a red vest, k = 1 blue-grey tunic with a rope belt,
    k = 2 brown leather jerkin over a shirt; knee breeches, bare shins, simple shoes."""
    def f0(c, w):
        for sx in (-1, 1):
            c.poly([(sx * 0.1, 0.37), (sx * 0.37, 0.37), (sx * 0.37, -0.37), (sx * 0.08, -0.37)], hx("#B8302A"))
        c.poly([(-0.08, 0.37), (0.0, 0.22), (0.08, 0.37)], mul(SAI[0], 0.85))
        folds(c, [[(-0.02, 0.15), (0.02, -0.3)]], col=(0, 0, 0, 40))

    def f1(c, w):
        c.poly([(-0.1, 0.37), (0.0, 0.25), (0.1, 0.37)], mul(SAI[1], 0.7))
        c.line([(-0.37, -0.12), (0.37, -0.1)], hx("#C8B080"), 0.022)
        for x in (-0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3):
            c.line([(x, -0.105), (x + 0.03, -0.125)], hx("#9A8050"), 0.006)
        folds(c, [[(-0.2, 0.2), (-0.15, -0.3)], [(0.2, 0.2), (0.16, -0.3)]], col=(0, 0, 0, 50))

    def f2(c, w):
        c.poly([(-0.12, 0.37), (0.0, 0.2), (0.12, 0.37)], hx("#E8E0CC"))
        for z in (0.15, 0.05, -0.05, -0.15):
            c.line([(-0.03, z), (0.03, z - 0.02)], hx("#3A2416"), 0.008)
            c.line([(0.03, z), (-0.03, z - 0.02)], hx("#3A2416"), 0.008)
        stitch(c, [(-0.3, 0.3), (-0.3, -0.35)], mul(SAI[2], 1.4), w=0.004)
        stitch(c, [(0.3, 0.3), (0.3, -0.35)], mul(SAI[2], 1.4), w=0.004)

    fronts = [f0, f1, f2]
    sleeves = ["#E8E0CC", SAI[1], "#E8E0CC"]
    for k in range(3):
        body_parts(f"{P}sai{k}", SAI[k], fronts[k], lambda c, w, b=SAI[k]: folds(c, [[(-0.2, 0.2), (0.2, -0.3)]],
                                                                                  col=(0, 0, 0, 40)),
                   None, lambda c, w, s=sleeves[k]: (c.rect(-w / 2, 0.37, w / 2, -0.37, hx(s)),
                                                     c.rect(-w / 2, -0.28, w / 2, -0.33, mul(s, 0.85)),
                                                     folds(c, [[(-0.06, 0.2), (0.05, -0.1)]], col=(0, 0, 0, 45))),
                   seed=1051 + k)
        leg(f"{P}sai{k}", ["#5A4A38", "#3E4A5A", "#6A5A40"][k], shorts=-0.05, skin=["#D8A07A", "#C8906A",
                                                                                    "#E8B890"][k], seed=1055 + k)


def student_and_town():
    """The student (grey-brown short robe with a hood), the townsfolk: k = 0 woman (dark green dress, white apron),
    k = 1 merchant (mustard doublet with slashes), k = 2 bookseller (brown shirt, leather apron)."""
    body_parts(f"{P}stu", STU, lambda c, w: robe_front(c, w, STU, collar="#E8E2D2"),
               lambda c, w: c.poly([(-0.3, 0.37), (0.3, 0.37), (0.16, 0.08), (-0.16, 0.08)], mul(STU, 1.3)),
               None, lambda c, w: c.rect(-w / 2, -0.28, w / 2, -0.37, mul(STU, 1.3)), seed=1061)
    leg(f"{P}stu", "#4A4038", cuff="#3A2A1A", seed=1062)

    def w_front(c, w):
        c.rect(-0.2, 0.05, 0.2, -0.37, hx("#F2EEE4"), r=0.02)                    # apron
        c.line([(-0.2, 0.06), (0.2, 0.06)], hx("#D8D2C4"), 0.012)
        c.poly([(-0.12, 0.37), (0.0, 0.26), (0.12, 0.37)], hx("#F2EEE4"))
        c.line([(-0.37, 0.07), (0.37, 0.07)], hx("#C8A048"), 0.01)

    body_parts(f"{P}loc0", "#2E5A3E", w_front, None, None, None, seed=1071)
    leg(f"{P}loc0", "#2E5A3E", seed=1072)
    c = BC(2.0, 0.7, 1024, hx("#2E5A3E"))
    c.rect(-0.22, 0.35, 0.22, -0.3, hx("#F2EEE4"))                               # apron front on the skirt
    for x in (-0.7, -0.4, 0.4, 0.7):
        c.line([(x, 0.35), (x * 1.08, -0.35)], mul("#2E5A3E", 0.75), 0.014)
    finish(c, 5, 1073, sides=False)
    c.save(f"{P}loc0_skirt.png")

    def m_front(c, w):
        for x in (-0.24, -0.12, 0.12, 0.24):                                      # slashes
            c.rect(x - 0.025, 0.25, x + 0.025, 0.0, hx("#B8302A"), r=0.02)
        buttons(c, 0.0, [0.27, 0.17, 0.07, -0.03], col="#3A2A1A", r=0.013, hole=False)
        c.rect(-0.37, -0.12, 0.37, -0.18, hx("#3A2A1A"))

    body_parts(f"{P}loc1", "#D8A838", m_front, None, None, lambda c, w: c.rect(-w / 2, -0.28, w / 2, -0.37,
                                                                               hx("#B8302A")), seed=1081)
    leg(f"{P}loc1", "#5A3A2A", seed=1082)

    def b_front(c, w):
        c.rect(-0.24, 0.2, 0.24, -0.37, hx("#6A4428"), r=0.03)                   # leather apron
        c.line([(-0.24, 0.2), (-0.3, 0.37)], hx("#6A4428"), 0.02)
        c.line([(0.24, 0.2), (0.3, 0.37)], hx("#6A4428"), 0.02)
        c.rect(-0.12, -0.05, 0.12, -0.2, hx("#55361E"), r=0.02)                  # pocket
        c.rect(-0.06, -0.02, -0.04, -0.12, hx("#E8D8B0"))                        # a quill in the pocket

    body_parts(f"{P}loc2", "#7A5A3A", b_front, None, None, None, seed=1091)
    leg(f"{P}loc2", "#4A3A2A", seed=1092)


# =============================================================================== faces
_BROW = [BLK]
_EYE = [None]
_EYE_OPEN = F.eye_open


def _brow(c, x, z, ang, w=0.1, t=0.026):
    dx, dz = np.cos(np.radians(ang)) * w / 2, np.sin(np.radians(ang)) * w / 2
    c.line([(x - dx, z - dz), (x + dx, z + dz)], _BROW[0], t * 1.1)


def _blue_eye(c, x, z, k=1.0, look=(0, 0)):
    c.ell(x, z, 0.038 * k, 0.062 * k, hx("#1A3A5A"))
    c.ell(x + look[0], z - 0.004 * k + look[1], 0.03 * k, 0.05 * k, hx(_EYE[0]))
    c.ell(x + look[0], z - 0.004 * k + look[1], 0.014 * k, 0.024 * k, BLK)
    c.ell(x + 0.014 * k + look[0], z + 0.026 * k + look[1], 0.014 * k, 0.017 * k, WHT)
    c.ell(x - 0.012 * k + look[0], z - 0.024 * k + look[1], 0.006 * k, 0.007 * k, (255, 255, 255, 170))


def face_png(name, expr, brow_col="#17151C", stache=None, beard=None, cheeks=None, lashes=False, lips=None,
             eye=None, wrinkles=False):
    """One face image (0.44 x 0.36 m): expression + painted brows / moustache / beard fringe; eye = iris colour."""
    _BROW[0] = hx(brow_col)
    F.brow = _brow
    if eye:
        _EYE[0] = eye
        F.eye_open = _blue_eye
    c = Canvas(FACE_W, FACE_H, 1024)
    if cheeks:
        for sx in (-1, 1):
            c.ell(sx * 0.15, -0.04, 0.045, 0.026, hx(cheeks, 110))
    if wrinkles:                                                  # an older face: smile lines at the eye corners
        for sx in (-1, 1):
            for k in range(2):
                c.line([(sx * 0.165, 0.045 - k * 0.022), (sx * 0.19, 0.055 - k * 0.03)], hx("#B07A5A", 150), 0.005)
    if beard:
        col = hx(beard)
        c.poly([(-0.22, -0.02), (-0.17, -0.02), (-0.15, -0.12), (-0.08, -0.15), (0.08, -0.15), (0.15, -0.12),
                (0.17, -0.02), (0.22, -0.02), (0.22, -0.18), (-0.22, -0.18)], col)
        r = random.Random(sum(map(ord, name)))
        for _ in range(40):
            x = r.uniform(-0.2, 0.2)
            c.line([(x, -0.17), (x + r.uniform(-0.01, 0.01), -0.13 - 0.02 * (abs(x) > 0.15))], mul(beard, 0.78),
                   0.006)
    draw(c, expr)
    if lashes and expr not in ("laugh", "closed", "proud"):
        for sx in (-1, 1):
            for k in range(3):
                c.line([(sx * (E + 0.02 + k * 0.012), 0.085), (sx * (E + 0.035 + k * 0.016), 0.11)], BLK, 0.007)
    if lips and expr in ("neutral", "closed", "worried", "curious", "determined"):
        c.ell(0, -0.07, 0.045, 0.02, hx(lips, 200))
    if stache:
        col = hx(stache)
        for sx in (-1, 1):
            c.poly([(0, -0.026), (sx * 0.014, -0.02), (sx * 0.068, -0.03), (sx * 0.09, -0.058),
                    (sx * 0.05, -0.05), (0, -0.04)], col)
    c.save(name)
    F.eye_open = _EYE_OPEN
    _BROW[0] = BLK


def faces():
    """Kolumbus: grey-white brows, light blue eyes, clean-shaven, warm cheeks, small smile lines. Scholars: grey,
    black, brown and white beards and brows. Writer: brown brows, sideburns. Greek: white beard. Sailors, student,
    townsfolk: varied."""
    for e in KOL_EXPRS:
        face_png(f"face_{P}kol_{e}.png", e, brow_col="#C8C4BC", cheeks="#E8987E", eye="#6AA8E0", wrinkles=True)
    for e in GEN_EXPRS:
        face_png(f"face_{P}sch0_{e}.png", e, brow_col="#8A8680", stache="#9A968E", beard="#9A968E", wrinkles=True)
        face_png(f"face_{P}sch1_{e}.png", e, brow_col="#1E1A18", stache="#2A2420", beard="#2A2420")
        face_png(f"face_{P}sch2_{e}.png", e, brow_col="#6A4426", cheeks="#E0907A")
        face_png(f"face_{P}sch3_{e}.png", e, brow_col="#D8D4CC", stache="#E2DED6", beard="#E2DED6", wrinkles=True)
        face_png(f"face_{P}wri_{e}.png", e, brow_col="#5A3A22", cheeks="#E8987E")
        face_png(f"face_{P}gre_{e}.png", e, brow_col="#D8D4CC", stache="#ECE8E0", beard="#ECE8E0", wrinkles=True)
        face_png(f"face_{P}sai0_{e}.png", e, brow_col="#2A2018", stache="#2A2018", cheeks="#E0907A")
        face_png(f"face_{P}sai1_{e}.png", e, brow_col="#8A4A22", cheeks="#F0A090")
        face_png(f"face_{P}sai2_{e}.png", e, brow_col="#1E1A18", stache="#3A2A1A", beard="#3A2A1A")
        face_png(f"face_{P}stu_{e}.png", e, brow_col="#4A3220", cheeks="#F0A090")
        face_png(f"face_{P}loc0_{e}.png", e, brow_col="#3A2A1A", lashes=True, lips="#B84A5A", cheeks="#F09AA0")
        face_png(f"face_{P}loc1_{e}.png", e, brow_col="#1E1A18", stache="#1E1A18", cheeks="#E0907A")
        face_png(f"face_{P}loc2_{e}.png", e, brow_col="#6A6660", stache="#7A766E", wrinkles=True)


# =============================================================================== world
def cobbles():
    """The plaza (8 x 8 m): rounded grey-beige cobbles in rows, big enough not to shimmer, a few darker ones."""
    c = BC(8.0, 8.0, 1024, hx("#8A8274"))
    r = random.Random(1101)
    z = 4.0
    row = 0
    while z > -4.0:
        x = -4.0 - (0.2 if row % 2 else 0.0)
        while x < 4.0:
            w = r.uniform(0.32, 0.46)
            c.rect(x + 0.03, z - 0.03, x + w - 0.03, z - 0.36, mul("#C8BEA8", r.uniform(0.85, 1.08)), r=0.09)
            x += w
        z -= 0.4
        row += 1
    finish(c, 5, 1102, sides=False, top=1.0, bottom=1.0)
    c.save(f"{P}cobbles.png")


def quay():
    c = BC(8.0, 8.0, 1024, hx("#B0A690"))
    r = random.Random(1111)
    z, row = 4.0, 0
    while z > -4.0:
        h = r.uniform(0.8, 1.2)
        x = -4.0 - (0.5 if row % 2 else 0.0)
        while x < 4.0:
            w = r.uniform(1.0, 1.6)
            c.rect(x + 0.03, z - 0.03, x + w - 0.03, z - h + 0.03, mul("#B8AE98", r.uniform(0.88, 1.08)), r=0.05)
            x += w
        z -= h
        row += 1
    finish(c, 5, 1112, sides=False, top=1.0, bottom=1.0)
    c.save(f"{P}quay.png")


def water():
    """The sea (30 x 30 m) and the shallow turquoise water at the beach (20 x 20 m)."""
    for name, base, strokes, seed in (("sea", "#1E6A9A", ["#3A8ABA", "#5AA6D0", "#16587E"], 1121),
                                      ("shallow", "#2AB0B8", ["#5ACCD0", "#8AE0DA", "#1E96A6"], 1122)):
        c = BC(30.0, 30.0, 1024, hx(base))
        r = random.Random(seed)
        for _ in range(260):
            x, z = r.uniform(-15, 15), r.uniform(-15, 15)
            L = r.uniform(0.8, 2.4)
            c.line([(x, z), (x + L * 0.5, z + 0.12), (x + L, z)], hx(r.choice(strokes), 200), 0.09)
        for _ in range(60):
            x, z = r.uniform(-15, 15), r.uniform(-15, 15)
            c.ell(x, z, 0.12, 0.05, hx("#E8F6F8", 200))
        c.save(f"{P}{name}.png")


def sand():
    c = BC(10.0, 10.0, 1024, hx("#E8D4A0"))
    r = random.Random(1131)
    for _ in range(900):
        x, z = r.uniform(-5, 5), r.uniform(-5, 5)
        c.ell(x, z, 0.03, 0.03, mul("#E8D4A0", r.uniform(0.86, 1.08)))
    for _ in range(30):
        x, z = r.uniform(-5, 5), r.uniform(-5, 5)
        c.line([(x, z), (x + r.uniform(0.6, 1.4), z + r.uniform(-0.05, 0.05))], hx("#D2BC88", 160), 0.04)
    for _ in range(14):                                                        # shells
        x, z = r.uniform(-5, 5), r.uniform(-5, 5)
        c.ell(x, z, 0.06, 0.045, hx(r.choice(["#F4E8DC", "#F0C8B8", "#E8E0D0"])))
    c.save(f"{P}sand.png")


def house_fronts():
    """Upper floors of the whitewashed town houses (w 6 x h 3 m): two windows with green / blue / red shutters, a
    small wrought-iron balcony, flower pots, plaster patches."""
    cols = [("#F2EDE2", "#2E6A4A"), ("#F2E6CC", "#2A5A8A"), ("#F0E0D0", "#8A2E26"), ("#EEE8D8", "#3A6A8A")]
    for k, (wall, sh) in enumerate(cols):
        c = BC(6.0, 3.0, 1024, hx(wall))
        r = random.Random(1141 + k)
        for _ in range(8):
            x, z = r.uniform(-2.8, 2.8), r.uniform(-1.3, 1.3)
            c.ell(x, z, r.uniform(0.2, 0.5), r.uniform(0.1, 0.25), mul(wall, 0.93))
        for wx in (-1.5, 1.5):
            c.rect(wx - 0.55, 0.9, wx + 0.55, -0.9, hx("#2A3440"))                 # window
            c.rect(wx - 0.6, 0.95, wx + 0.6, 0.85, hx("#D8CDB8"))
            for sx in (-1, 1):                                                     # shutters
                c.rect(wx + sx * 0.58, 0.9, wx + sx * 1.0, -0.9, hx(sh))
                for z in np.arange(0.8, -0.85, -0.12):
                    c.line([(wx + sx * 0.6, z), (wx + sx * 0.98, z)], mul(sh, 0.75), 0.02)
            c.rect(wx - 0.75, -0.9, wx + 0.75, -1.0, hx("#3A3A3E"))                # balcony slab
            for x in np.arange(wx - 0.7, wx + 0.75, 0.14):                         # railings
                c.line([(x, -0.95), (x, -0.45)], hx("#2A2A2E"), 0.025)
            c.line([(wx - 0.75, -0.45), (wx + 0.75, -0.45)], hx("#2A2A2E"), 0.04)
            for x in (wx - 0.45, wx + 0.4):                                        # flower pots
                c.rect(x - 0.1, -0.45, x + 0.1, -0.3, hx("#B4523A"))
                for _ in range(5):
                    c.ell(x + r.uniform(-0.12, 0.12), -0.25 + r.uniform(-0.05, 0.08), 0.06, 0.05,
                          hx(r.choice(["#D83A4A", "#E85A8A", "#3A8A3A", "#F2C83A"])))
        finish(c, 5, 1145 + k, sides=False, top=1.04, bottom=0.94)
        c.save(f"{P}house{k}.png")


def uni_front():
    """The university front (18 x 5 m, upper part above the arcade): pale sandstone, three pointed windows with
    tracery, a carved band, a round rose window over the middle."""
    w, h = 18.0, 5.0
    c = BC(w, h, 1600, hx("#E2D2B0"))
    for z in np.arange(2.5, -2.5, -0.5):
        c.line([(-9, z), (9, z)], hx("#CDBB96"), 0.02)
    c.rect(-9, -2.1, 9, -2.5, hx("#C8B48C"))
    for x in (-6.0, 6.0):
        c.rect(x - 0.7, 1.6, x + 0.7, -1.6, hx("#2A3440"))
        c.poly([(x - 0.7, 1.6), (x, 2.3), (x + 0.7, 1.6)], hx("#2A3440"))
        c.line([(x, 2.2), (x, -1.6)], hx("#D8C8A4"), 0.08)
        c.line([(x - 0.7, 0.2), (x + 0.7, 0.2)], hx("#D8C8A4"), 0.06)
        c.line([(x - 0.75, -1.6), (x - 0.75, 1.6), (x, 2.35), (x + 0.75, 1.6), (x + 0.75, -1.6)], hx("#B8A47C"), 0.1)
    c.ell(0, 0.6, 1.4, 1.4, hx("#B8A47C"))
    c.ell(0, 0.6, 1.2, 1.2, hx("#2A3440"))
    for k in range(8):
        a = k * np.pi / 4
        c.line([(0, 0.6), (1.2 * np.cos(a), 0.6 + 1.2 * np.sin(a))], hx("#D8C8A4"), 0.07)
    c.ell(0, 0.6, 0.3, 0.3, hx("#D8C8A4"))
    finish(c, 4, 1151, sides=False, top=1.04, bottom=0.94)
    c.save(f"{P}uni_front.png")


def interiors():
    """Hall floor (8 x 8 m: terracotta and cream tiles), the study wallpaper (4 x 3 m: dark green stripes), Greek
    marble (8 x 8 m), the hull planks of the hold (4 x 3 m)."""
    c = BC(8.0, 8.0, 1024, hx("#B86A48"))
    for i in range(16):
        for j in range(16):
            if (i + j) % 2 == 0:
                c.rect(-4 + i * 0.5 + 0.02, 4 - j * 0.5 - 0.02, -4 + i * 0.5 + 0.48, 4 - j * 0.5 - 0.48, hx("#E2D2B0"))
    finish(c, 4, 1161, sides=False, top=1.0, bottom=1.0)
    c.save(f"{P}hallfloor.png")
    c = BC(4.0, 3.0, 1024, hx("#3E5E4A"))
    for x in np.arange(-2.0, 2.0, 0.3):
        c.rect(x, 1.5, x + 0.12, -1.5, hx("#4E7258"))
    r = random.Random(1162)
    for x in np.arange(-1.85, 2.0, 0.3):
        for z in np.arange(1.3, -1.5, 0.45):
            c.ell(x, z, 0.03, 0.05, hx("#C8A858", 180))
    c.rect(-2.0, -1.1, 2.0, -1.5, hx("#5A3A22"))                                  # wainscot
    finish(c, 4, 1163, sides=False)
    c.save(f"{P}wallpaper.png")
    c = BC(8.0, 8.0, 1024, hx("#E8E2D6"))
    for i in range(8):
        for j in range(8):
            c.rect(-4 + i + 0.02, 4 - j - 0.02, -4 + i + 0.98, 4 - j - 0.98, mul("#ECE6DA", r.uniform(0.92, 1.04)))
            for _ in range(2):
                x0, z0 = -4 + i + r.uniform(0.1, 0.9), 4 - j - r.uniform(0.1, 0.9)
                c.line([(x0, z0), (x0 + r.uniform(-0.3, 0.3), z0 + r.uniform(-0.3, 0.3))], hx("#C8C0B4", 160), 0.012)
    finish(c, 3, 1164, sides=False, top=1.0, bottom=1.0)
    c.save(f"{P}marble.png")


def world():
    cobbles()
    quay()
    water()
    sand()
    house_fronts()
    uni_front()
    interiors()


# =============================================================================== story images (signs)
def parchment(w, h, px=1400, seed=1):
    c = BC(w, h, px, hx("#E8D8B0"))
    r = random.Random(seed)
    for _ in range(int(30 * w * h)):
        x, z = r.uniform(-w / 2, w / 2), r.uniform(-h / 2, h / 2)
        c.ell(x, z, r.uniform(0.05, 0.2) * w / 2, r.uniform(0.03, 0.1) * h / 2, hx("#D8C498", 60))
    return c


def scribble(c, x0, x1, z0, z1, step, seed, col="#3A3030", w=0.004):
    """Lines of handwriting (unreadable squiggles: no real words)."""
    r = random.Random(seed)
    z = z0
    while z > z1:
        x = x0
        while x < x1:
            L = r.uniform(0.02, 0.06) * (x1 - x0) / 0.3
            pts = [(x + L * t / 6, z + r.uniform(-0.25, 0.25) * step * 0.35) for t in range(7)]
            c.line(pts, hx(col), w)
            x += L + 0.012 * (x1 - x0) / 0.3
        z -= step


def mini_fig(c, x, z, s, robe, face_col="#F0C8A4", laugh=True, beard=None, hair=None, arm=None):
    """A small blocky figure for the book picture (head, robe body, arms)."""
    c.rect(x - 0.22 * s, z, x + 0.22 * s, z - 0.75 * s, hx(robe), r=0.03 * s)             # body + robe
    c.rect(x - 0.17 * s, z + 0.42 * s, x + 0.17 * s, z + 0.02 * s, hx(face_col), r=0.04 * s)  # head
    if hair:
        c.rect(x - 0.19 * s, z + 0.44 * s, x + 0.19 * s, z + 0.33 * s, hx(hair), r=0.03 * s)
        c.rect(x - 0.2 * s, z + 0.38 * s, x - 0.13 * s, z + 0.0 * s, hx(hair))
        c.rect(x + 0.13 * s, z + 0.38 * s, x + 0.2 * s, z + 0.0 * s, hx(hair))
    else:
        c.rect(x - 0.18 * s, z + 0.47 * s, x + 0.18 * s, z + 0.38 * s, hx("#1E1A1E"), r=0.03 * s)    # cap
    for sx in (-1, 1):
        c.ell(x + sx * 0.07 * s, z + 0.26 * s, 0.025 * s, 0.035 * s, BLK)
    if beard:
        c.rect(x - 0.15 * s, z + 0.12 * s, x + 0.15 * s, z - 0.02 * s, hx(beard), r=0.04 * s)
    if laugh:
        c.ell(x, z + 0.13 * s, 0.07 * s, 0.06 * s, hx("#5C1A22"))
    else:
        c.line(c.arc_pts(x, z + 0.16 * s, 0.06 * s, 0.03 * s, 200, 340), BLK, 0.012 * s)
    if arm:                                                                                 # a pointing arm
        c.line([(x + arm[0] * 0.2 * s, z - 0.1 * s), (x + arm[0] * 0.55 * s, z + arm[1] * s)], hx(robe), 0.1 * s)


def book():
    """The open old book (1.0 x 0.66 m): left page lines of writing with a red initial, right page a framed
    coloured picture: three scholars in dark robes laughing and pointing at Kolumbus in his red coat."""
    w, h = 1.0, 0.66
    c = BC(w, h, 1400, hx("#7A4A2A"))
    for sx in (-1, 1):
        c.rect(sx * 0.005, 0.31, sx * 0.48, -0.31, hx("#F0E4C4"), r=0.01)
    soft(c, lambda L: L.rect(-0.04, 0.31, 0.04, -0.31, hx("#8A7050", 120)), 0.02)
    c.rect(-0.43, 0.25, -0.35, 0.17, hx("#B8302A"))                                        # initial
    scribble(c, -0.33, -0.06, 0.24, 0.17, 0.035, 1201)
    scribble(c, -0.43, -0.06, 0.13, -0.27, 0.035, 1202)
    c.rect(0.05, 0.27, 0.45, -0.27, hx("#BFD8E8"))                                         # the picture
    c.rect(0.05, -0.12, 0.45, -0.27, hx("#C8A47A"))
    c.rect(0.05, 0.27, 0.45, -0.27, None, outline=hx("#B8302A"), width=0.012)
    mini_fig(c, 0.36, -0.02, 0.26, COAT, laugh=False, hair="#DAD6CE")                      # Kolumbus (right)
    mini_fig(c, 0.12, 0.0, 0.24, SCH[0], beard="#9A968E", arm=(1, 0.05))
    mini_fig(c, 0.22, 0.05, 0.22, SCH[1], beard="#2A2420")
    mini_fig(c, 0.1, -0.1, 0.18, SCH[3], beard="#E2DED6")
    c.save(f"{P}book.png")


def flat_earth():
    """The scholar's drawing of the FLAT EARTH (0.9 x 0.7 m parchment): a round disc seen at an angle, land in the
    middle, the sea around it, water pouring over the edge."""
    w, h = 0.9, 0.7
    c = parchment(w, h, 1024, 1211)
    c.ell(0, 0.02, 0.38, 0.17, hx("#2E6A9A"))                                              # the sea disc
    c.ell(0, -0.02, 0.38, 0.17, None, outline=hx("#6A4A2A"), width=0.01)
    c.rect(-0.38, 0.0, 0.38, -0.08, hx("#8A6A42"))                                         # the disc's edge
    c.ell(0, -0.08, 0.38, 0.17, hx("#8A6A42"))
    c.ell(0, 0.0, 0.38, 0.17, hx("#2E6A9A"))
    c.poly([(-0.18, 0.05), (-0.1, 0.1), (0.05, 0.11), (0.16, 0.06), (0.12, -0.03), (-0.05, -0.05),
            (-0.16, -0.02)], hx("#8AA858"))
    for sx in (-1, 1):                                                                      # water falling off
        for k in range(4):
            x = sx * (0.3 + k * 0.025)
            c.line([(x, -0.06 - k * 0.01), (x + sx * 0.02, -0.28)], hx("#5AA6D0"), 0.012)
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#8A6A40"), width=0.025)
    c.save(f"{P}flat.png")


def pages():
    """The writer's handwritten page (0.3 x 0.4 m) and a page with a big drawn title flourish."""
    c = BC(0.3, 0.4, 512, hx("#F2EAD6"))
    scribble(c, -0.12, 0.12, 0.17, -0.17, 0.022, 1221, col="#2A2A3A", w=0.003)
    c.save(f"{P}page.png")


def chart():
    """The SEA CHART (3.0 x 2.0 m): parchment, the ocean in the middle, SPANIEN with the coast of Europe on the
    RIGHT (east), ASIEN with its coast and islands on the LEFT (west), nothing in between (America is unknown), a
    dashed line from the Spanish port westwards, a compass rose, WESTEN with an arrow pointing left."""
    w, h = 3.0, 2.0
    c = parchment(w, h, 1800, 1231)
    c.rect(-1.42, 0.92, 1.42, -0.92, hx("#A8C8D4"))
    spain = [(1.42, 0.92), (1.0, 0.92), (0.98, 0.6), (1.06, 0.42), (1.02, 0.22), (1.12, 0.05), (1.08, -0.12),
             (1.18, -0.2), (1.2, -0.4), (1.1, -0.55), (1.12, -0.92), (1.42, -0.92)]
    c.poly(spain, hx("#E2CC96"))
    c.line(spain[1:-1], hx("#6A4A2A"), 0.012)
    asia = [(-1.42, 0.92), (-1.0, 0.92), (-0.92, 0.6), (-1.02, 0.4), (-0.95, 0.15), (-1.05, -0.05),
            (-0.98, -0.35), (-1.08, -0.6), (-1.0, -0.92), (-1.42, -0.92)]
    c.poly(asia, hx("#E2CC96"))
    c.line(asia[1:-1], hx("#6A4A2A"), 0.012)
    r = random.Random(1232)
    for k, (ix, iz, ir) in enumerate(((-0.8, 0.3, 0.07), (-0.74, -0.2, 0.05), (-0.85, -0.5, 0.06))):
        c.ell(ix, iz, ir, ir * 0.7, hx("#E2CC96"), outline=hx("#6A4A2A"), width=0.008)
    for _ in range(26):                                                                    # hills on the land
        for xs in ((1.15, 1.38), (-1.38, -1.12)):
            x, z = r.uniform(*xs), r.uniform(-0.8, 0.8)
            c.line([(x - 0.03, z), (x, z + 0.025), (x + 0.03, z)], hx("#A8885A", 180), 0.007)
    for _ in range(18):                                                                    # wave marks
        x, z = r.uniform(-0.7, 0.85), r.uniform(-0.8, 0.8)
        c.line(c.arc_pts(x, z, 0.04, 0.012, 200, 340), hx("#6A90A8", 200), 0.008)
    port = (1.06, 0.12)
    c.ell(port[0], port[1], 0.03, 0.03, hx("#1A1A1E"))
    x = port[0] - 0.06                                                                     # dashed route westwards
    while x > -0.92:
        c.line([(x, port[1]), (max(-0.92, x - 0.07), port[1])], hx("#5A3A22"), 0.012)
        x -= 0.12
    text(c, 1.27, 0.1, "SPANIEN", 0.11, hx("#3A2416"), maxw=0.36)
    text(c, -1.24, 0.1, "ASIEN", 0.13, hx("#3A2416"), maxw=0.34)
    text(c, 0.05, 0.76, "WESTEN", 0.13, hx("#3A2416"))
    c.line([(-0.32, 0.76), (-0.62, 0.76)], hx("#3A2416"), 0.025)
    c.poly([(-0.66, 0.76), (-0.58, 0.81), (-0.58, 0.71)], hx("#3A2416"))
    cx, cz = 0.62, -0.62
    for k in range(8):                                                                     # compass rose
        import math
        a = k * math.pi / 4
        L = 0.16 if k % 2 == 0 else 0.09
        c.line([(cx, cz), (cx + L * math.sin(a), cz + L * math.cos(a))], hx("#6A4A2A"), 0.012)
    c.ell(cx, cz, 0.03, 0.03, hx("#B8302A"))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#8A6A40"), width=0.05)
    c.save(f"{P}chart.png")


def arrows():
    """The red arrow on the chart: a shaft (1.0 x 0.1 m, scaled in length by the shots) and its head (0.2 x 0.2 m)
    that the shots move with the tip; the blue arrow for the scholars' true distance."""
    for name, col in (("red", "#C8282A"), ("blue", "#1E4A9A")):
        c = Canvas(1.0, 0.1, 1024)
        c.rect(-0.5, 0.035, 0.5, -0.035, hx(col), r=0.02)
        c.save(f"{P}arrow_{name}.png")
        c = Canvas(0.2, 0.2, 512)
        c.poly([(-0.1, 0.0), (0.09, 0.085), (0.09, -0.085)], hx(col))                       # points left (-x)
        c.save(f"{P}arrowhead_{name}.png")


def hand_map():
    """Kolumbus's own map (0.7 x 0.5 m): his short way, a coast with islands labelled ASIEN close to the left of the
    ocean, a little ship in the middle."""
    w, h = 0.7, 0.5
    c = parchment(w, h, 1024, 1241)
    c.rect(-0.32, 0.22, 0.32, -0.22, hx("#A8C8D4"))
    land = [(-0.32, 0.22), (-0.14, 0.22), (-0.12, 0.1), (-0.16, -0.02), (-0.11, -0.12), (-0.15, -0.22),
            (-0.32, -0.22)]
    c.poly(land, hx("#E2CC96"))
    c.line(land[1:-1], hx("#6A4A2A"), 0.006)
    c.ell(-0.06, 0.08, 0.025, 0.018, hx("#E2CC96"), outline=hx("#6A4A2A"), width=0.004)
    c.poly([(0.32, 0.22), (0.24, 0.22), (0.26, 0.0), (0.23, -0.22), (0.32, -0.22)], hx("#E2CC96"))
    text(c, -0.235, 0.0, "ASIEN", 0.055, hx("#3A2416"), maxw=0.16)
    c.poly([(0.06, -0.06), (0.14, -0.06), (0.12, -0.09), (0.08, -0.09)], hx("#6A4428"))     # little ship
    c.line([(0.1, -0.06), (0.1, 0.0)], hx("#3A2416"), 0.004)
    c.poly([(0.07, -0.01), (0.13, -0.01), (0.12, -0.05), (0.08, -0.05)], hx("#F2EEE4"))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#8A6A40"), width=0.015)
    c.save(f"{P}handmap.png")


def table_map():
    """A plain map for the hall table (1.4 x 0.9 m): coasts and the ocean, no names."""
    w, h = 1.4, 0.9
    c = parchment(w, h, 1024, 1251)
    c.rect(-0.66, 0.41, 0.66, -0.41, hx("#A8C8D4"))
    c.poly([(0.66, 0.41), (0.4, 0.41), (0.44, 0.1), (0.38, -0.12), (0.46, -0.41), (0.66, -0.41)], hx("#E2CC96"))
    c.poly([(-0.66, 0.41), (-0.48, 0.41), (-0.42, 0.05), (-0.5, -0.41), (-0.66, -0.41)], hx("#E2CC96"))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#8A6A40"), width=0.02)
    c.save(f"{P}tablemap.png")


def small_board(name, lines, bg, fg, w, h):
    c = BC(w, h, 768, hx(bg))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=mul(bg, 0.7), width=0.02)
    n = len(lines)
    sz = h * (0.5 if n == 1 else 0.34)
    for i, t in enumerate(lines):
        z = (n - 1) / 2 * sz * 1.2 - i * sz * 1.2
        text(c, 0, z, t, sz, hx(fg), maxw=w * 0.86)
    c.save(f"{name}.png")


def signs():
    book()
    flat_earth()
    pages()
    chart()
    arrows()
    hand_map()
    table_map()
    small_board(f"{P}sign_uni", ["UNIVERSITÄT"], "#E2D2B0", "#3A2416", 4.0, 0.6)
    small_board(f"{P}sign_buecher", ["BÜCHER"], "#2E4A7A", "#F2EEE4", 1.4, 0.4)
    small_board(f"{P}sign_hafen", ["HAFEN"], "#7A2A22", "#F2E6C4", 1.4, 0.42)


GROUPS = {"outfits": [kolumbus, scholars, writer, greek, sailors, student_and_town], "faces": [faces],
          "world": [world], "signs": [signs]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("done")
