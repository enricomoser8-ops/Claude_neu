"""Textures of the NAPOLEON KLEIN world (prefix nk_), video videos/08-napoleon ("Napoleon war nicht klein").

People (napoleon_people.py): NAPOLEON wears his Tilsit outfit (ti_napo_* of make_textures_tilsit.py: grey
redingote, green coat, white breeches, black boots); his faces are drawn here again with more expressions
(face_nk_napo_*, same style as face_ti_napo_*). New outfits: two GENERALS (k = 0 dark blue with gold embroidery,
k = 1 bottle green with gold), the line SOLDIERS (blue coat, white lapels, white crossbelts; nk_sold_cpl_sleeve =
the corporal's sleeve with two plain red-orange stripes), the GUARDS (the very tall grenadiers: dark blue coat,
white lapels, red cuffs), the English CARTOONIST (brown tailcoat, mustard waistcoat, white cravat), the PRINTER
(shirt with rolled sleeves, leather apron with ink stains), the LONDONERS (k = 0 gentleman in a green tailcoat,
k = 1 lady in a high-waisted light blue dress, k = 2 newsboy, k = 3 worker), the DOCTOR (black coat, white
cravat) and an ordinary FRENCHMAN of 1820 (brown coat, ochre waistcoat).

World: gravel of the palace courtyard, cobbles and flagstones of London, cliff grass, chalk, the sea, tent canvas,
the palace bays and Paris house fronts, London brick fronts, the print shop window full of prints, the green
wallpaper of the island room, plaster, the window view of the island, the map of the Channel (FRANKREICH /
ENGLAND, nothing else), the CARICATURE (a tiny furious Napoleon with a huge hat stamping his feet: no words), the
newspaper (masthead ZEITUNG), the measuring board (marks 1,40 ... 1,90 at the world scale MS of napoleon_klein.py),
the chalk mark "1,57 m", the plate "1,68 m", the rod scale (5 Fuß 2 Zoll: one image stretched on the shorter
English rod and on the longer French rod), the rod plates ENGLAND / FRANKREICH, the notebook page "5 Fuß 2 Zoll",
the red cross, the clock face, shop signs (DRUCKEREI, TEE, BÄCKER, WACHE).

    python3 tools/textures/make_textures_napoleon.py               # everything
    python3 tools/textures/make_textures_napoleon.py faces         # groups: outfits faces world signs

No flags of any country, no tricolour, no Union Jack, no coats of arms; text only short and German.
"""
import random
import sys
import time

import numpy as np

import faces as F
from toolkit import (BC, Canvas, hx, mul, finish, folds, buttons, stitch, text, body_parts, soft, gradient, OUT)

P = "nk_"
# expressions per figure (napoleon_people.py uses the same lists: keep them identical)
NAPO_EXPRS = ["neutral", "proud", "smirk", "shock", "determined", "closed", "smile", "talk", "laugh", "curious"]
GEN_EXPRS = ["neutral", "smile", "talk", "closed", "laugh", "excited", "determined", "proud", "curious", "shock",
             "smirk", "worried"]
MS = 1.155                                   # world units per metre on the measuring boards (napoleon_klein.MS)

GOLD = "#D8A838"
WHITE = "#ECE6D8"
NAVY = "#1E2C5A"
BOOT = "#16161A"


# =============================================================================== helpers
def _c(v):
    """A hex string or an (r, g, b, a) tuple (from mul) -> a fill colour."""
    return hx(v) if isinstance(v, str) else v


def coat_front(c, w, base, lapel=None, lapel_w=0.1, belts=None, gold=False, buttons_col=GOLD, collar=None,
               waist=WHITE, open_coat=False):
    """A coat of 1800 seen from the front: standing collar, lapels (or an open coat showing the waistcoat), a row
    of buttons, crossbelts (white X) or gold embroidery along the edges."""
    c.rect(-w / 2, 0.37, w / 2, -0.37, hx(base))
    c.rect(-0.14, 0.37, 0.14, 0.31, _c(collar or mul(base, 0.8)))                       # standing collar
    if open_coat:
        c.poly([(-0.12, 0.31), (0.12, 0.31), (0.09, -0.22), (-0.09, -0.22)], hx(waist))  # waistcoat
        buttons(c, 0.0, [0.22, 0.12, 0.02, -0.08], col=buttons_col, r=0.012, hole=False)
        for sx in (-1, 1):
            c.line([(sx * 0.12, 0.31), (sx * 0.09, -0.22), (sx * 0.2, -0.37)], mul(base, 0.7), 0.012)
    elif lapel:
        for sx in (-1, 1):
            c.poly([(sx * 0.02, 0.31), (sx * (0.02 + lapel_w), 0.31), (sx * (0.02 + lapel_w), -0.1),
                    (sx * 0.02, -0.14)], hx(lapel))
            buttons(c, sx * (0.02 + lapel_w * 0.6), [0.26, 0.17, 0.08, -0.01, -0.09], col=buttons_col, r=0.011,
                    hole=False)
        c.line([(0.0, 0.31), (0.0, -0.37)], mul(base, 0.7), 0.008)
    else:
        c.line([(0.0, 0.31), (0.0, -0.37)], mul(base, 0.7), 0.008)
        buttons(c, 0.03, [0.25, 0.15, 0.05, -0.05, -0.15], col=buttons_col, r=0.013, hole=False)
    if gold:                                                                          # oak-leaf embroidery
        c.rect(-0.14, 0.37, 0.14, 0.31, hx(GOLD))
        r = random.Random(17)
        for sx in (-1, 1):
            for k in range(9):
                z = 0.3 - k * 0.075
                x = sx * (0.035 + 0.01 * np.sin(k))
                c.ell(x, z, 0.022, 0.012, hx(GOLD))
                c.ell(x + sx * 0.025, z - 0.02, 0.014, 0.01, mul(GOLD, 0.85))
            c.line([(sx * 0.02, 0.31), (sx * 0.02, -0.37)], hx(GOLD), 0.008)
            for k in range(6):
                c.ell(sx * r.uniform(0.25, 0.32), r.uniform(-0.3, 0.25), 0.012, 0.008, hx(GOLD, 150))
    if belts:                                                                         # white crossbelts
        c.line([(-0.3, 0.37), (0.24, -0.37)], hx(belts), 0.07, joint=None)
        c.line([(0.3, 0.37), (-0.24, -0.37)], hx(belts), 0.07, joint=None)
        stitch(c, [(-0.3, 0.37), (0.24, -0.37)], mul(belts, 0.85), dash=0.02, w=0.004)
        c.ell(0.0, -0.02, 0.04, 0.04, hx("#D8B048"))                                    # brass plate
    folds(c, [[(-0.3, 0.1), (-0.26, -0.3)], [(0.3, 0.1), (0.27, -0.3)]], col=(0, 0, 0, 45))


def coat_back(c, w, base, belts=None, tails=None):
    c.rect(-w / 2, 0.37, w / 2, -0.37, hx(base))
    c.rect(-0.14, 0.37, 0.14, 0.31, mul(base, 0.8))
    c.line([(0.0, 0.0), (0.0, -0.37)], mul(base, 0.7), 0.01)                              # vent of the tails
    buttons(c, 0.0, [0.0], col="#3A3A40", r=0.012, hole=False)
    if tails:
        for sx in (-1, 1):
            c.poly([(sx * 0.01, -0.12), (sx * 0.16, -0.12), (sx * 0.12, -0.37), (sx * 0.01, -0.37)], _c(tails))
    if belts:
        c.line([(-0.3, 0.37), (0.24, -0.37)], hx(belts), 0.07, joint=None)
        c.line([(0.3, 0.37), (-0.24, -0.37)], hx(belts), 0.07, joint=None)
    folds(c, [[(-0.2, 0.25), (-0.12, -0.3)], [(0.2, 0.25), (0.12, -0.3)]], col=(0, 0, 0, 40))


def coat_side(c, w, base, belts=None):
    c.rect(-w / 2, 0.37, w / 2, -0.37, hx(base))
    c.line([(0, 0.37), (0, -0.37)], mul(base, 0.75), 0.008)
    c.rect(-w / 2, -0.05, -0.02, -0.12, mul(base, 0.85), r=0.01)                         # pocket flap
    if belts:
        c.rect(-w / 2, 0.37, w / 2, 0.3, hx(belts))


def sleeve(c, w, base, cuff=None, chevrons=None, gold=False):
    c.rect(-w / 2, 0.37, w / 2, -0.37, hx(base))
    c.line([(0, 0.37), (0, -0.2)], mul(base, 0.8), 0.006)
    if cuff:
        c.rect(-w / 2, -0.22, w / 2, -0.33, hx(cuff))
        stitch(c, [(-w / 2, -0.225), (w / 2, -0.225)], mul(cuff, 0.7), dash=0.02, w=0.004)
        buttons(c, 0.08, [-0.27], col=GOLD, r=0.01, hole=False)
    if gold:
        c.rect(-w / 2, -0.2, w / 2, -0.24, hx(GOLD))
        for k in range(5):
            c.ell(-0.14 + k * 0.07, -0.27, 0.02, 0.012, hx(GOLD))
    if chevrons:                                                    # the corporal's two plain stripes
        for k in range(2):
            z = -0.05 - k * 0.085
            c.poly([(-w / 2, z + 0.03), (w / 2, z + 0.09), (w / 2, z + 0.045), (-w / 2, z - 0.015)], hx(chevrons))
            c.line([(-w / 2, z - 0.015), (w / 2, z + 0.045)], mul(chevrons, 0.7), 0.006)
    folds(c, [[(-0.05, 0.12), (0.04, -0.04)], [(0.06, 0.24), (-0.02, 0.1)]], col=(0, 0, 0, 40))


def breeches(name, col, boot=BOOT, top=-0.06, seed=1, gaiter=None, stock=None):
    """Breeches with tall boots below `top` (gaiter = black cloth gaiters with buttons instead; stock = stockings
    colour with shoes: the newsboy)."""
    c = BC(0.36, 0.62, 420, hx(col))
    c.line([(0.0, 0.31), (0.0, top)], mul(col, 0.8), 0.008)
    soft(c, lambda L: L.ell(0.0, 0.14, 0.15, 0.1, hx("#FFFFFF", 30)), 0.03)
    folds(c, [[(-0.12, 0.2), (-0.06, 0.06)], [(0.12, 0.22), (0.07, 0.08)]], col=(0, 0, 0, 50))
    if stock:
        c.rect(-0.18, top, 0.18, -0.31, hx(stock))
        c.rect(-0.18, top + 0.025, 0.18, top, mul(col, 0.8))
    elif gaiter:
        c.rect(-0.18, top, 0.18, -0.31, hx(gaiter))
        for z in np.arange(top - 0.03, -0.3, -0.05):
            c.ell(0.13, z, 0.012, 0.012, hx("#3A3A40"))
    else:
        c.rect(-0.18, top, 0.18, -0.31, hx(boot))
        c.rect(-0.18, top, 0.18, top - 0.04, mul(boot, 1.8) if boot == BOOT else mul(boot, 1.25))   # boot top
        soft(c, lambda L: L.line([(-0.08, top - 0.06), (-0.06, -0.29)], hx("#FFFFFF", 60), 0.03), 0.02)
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


def trousers(name, col, seed=1, shoe="#1E1C20"):
    c = BC(0.36, 0.62, 420, hx(col))
    c.line([(0.0, 0.31), (0.0, -0.31)], mul(col, 0.78), 0.008)
    c.rect(-0.18, -0.27, 0.18, -0.31, hx(shoe))
    folds(c, [[(-0.12, -0.12), (0.1, -0.16)], [(-0.14, 0.12), (0.08, 0.1)]], col=(0, 0, 0, 50))
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


def cravat(c, col="#F4F0E6", z=0.31):
    c.poly([(-0.1, 0.37), (0.1, 0.37), (0.07, z - 0.03), (0.0, z - 0.1), (-0.07, z - 0.03)], hx(col))
    c.line([(-0.04, z - 0.02), (0.0, z - 0.08), (0.04, z - 0.02)], mul(col, 0.8), 0.006)


# =============================================================================== outfits
def generals():
    """k = 0: dark blue coat, gold embroidery (collar, front edges, cuffs), white waistcoat; k = 1 bottle green
    with gold collar and cuffs. White breeches, black boots."""
    for k, base in enumerate((NAVY, "#24483A")):
        body_parts(f"{P}gen{k}", base,
                   lambda c, w, b=base: coat_front(c, w, b, open_coat=True, gold=True, waist=WHITE),
                   lambda c, w, b=base: coat_back(c, w, b, tails=mul(b, 0.85)),
                   lambda c, w, b=base: coat_side(c, w, b),
                   lambda c, w, b=base: sleeve(c, w, b, gold=True), seed=801 + k)
        breeches(f"{P}gen{k}", WHITE, seed=803 + k)


def soldiers():
    """Line infantry: blue coat with white lapels, red collar piping, white crossbelts with a brass plate; the
    corporal's sleeve has two plain red-orange stripes. White breeches and black gaiters."""
    base = "#26408A"
    body_parts(f"{P}sold", base, lambda c, w: coat_front(c, w, base, lapel="#EEE8DC", belts="#F2EEE4",
                                                          collar="#B8302A"),
               lambda c, w: coat_back(c, w, base, belts="#F2EEE4", tails="#EEE8DC"),
               lambda c, w: coat_side(c, w, base, belts="#F2EEE4"),
               lambda c, w: sleeve(c, w, base, cuff="#B8302A"), seed=811)
    c = BC(0.37, 0.74, 450, hx(base))
    sleeve(c, 0.37, base, cuff="#B8302A", chevrons="#E8602A")
    finish(c, 7, 812)
    c.save(f"{P}sold_cpl_sleeve.png")
    breeches(f"{P}sold", "#EEE8DC", seed=813, gaiter="#1E1E24", top=-0.02)


def guards():
    """The guards (very tall grenadiers): dark blue coat, broad white lapels, red cuffs, white crossbelts."""
    base = "#1C2A58"
    body_parts(f"{P}guard", base, lambda c, w: coat_front(c, w, base, lapel="#F2EEE4", lapel_w=0.12,
                                                           belts=None, collar=base),
               lambda c, w: coat_back(c, w, base, belts="#F2EEE4", tails="#B8302A"),
               lambda c, w: coat_side(c, w, base, belts="#F2EEE4"),
               lambda c, w: sleeve(c, w, base, cuff="#B8302A"), seed=821)
    breeches(f"{P}guard", "#EEE8DC", seed=822, gaiter="#16161A", top=0.0)


def cartoonist():
    """The English cartoonist: an open brown tailcoat, mustard waistcoat, white cravat; buff breeches, brown
    top boots with a light top."""
    base = "#6A4428"
    body_parts(f"{P}cart", base, lambda c, w: (coat_front(c, w, base, open_coat=True, waist="#D8A838",
                                                            buttons_col="#8A5A20"), cravat(c)),
               lambda c, w: coat_back(c, w, base, tails=mul(base, 0.85)),
               lambda c, w: coat_side(c, w, base),
               lambda c, w: (sleeve(c, w, base), c.ell(0.05, -0.2, 0.03, 0.02, hx("#2A2A40", 160)),   # ink spot
                             c.rect(-w / 2, -0.32, w / 2, -0.37, hx("#F4F0E6"))), seed=831)
    breeches(f"{P}cart", "#D8C49A", boot="#5A3420", seed=832, top=-0.04)


def printer():
    """The printer: white shirt with rolled sleeves, a brown leather apron with ink stains; grey trousers."""
    base = "#EEE8DA"

    def front(c, w):
        c.rect(-w / 2, 0.37, w / 2, -0.37, hx(base))
        c.rect(-0.08, 0.37, 0.08, 0.3, mul(base, 0.9))
        c.rect(-0.24, 0.24, 0.24, -0.37, hx("#7A5232"), r=0.02)                            # apron
        c.line([(-0.24, 0.24), (-0.3, 0.37)], hx("#7A5232"), 0.02)
        c.line([(0.24, 0.24), (0.3, 0.37)], hx("#7A5232"), 0.02)
        stitch(c, [(-0.22, 0.22), (0.22, 0.22)], hx("#A87A50"), dash=0.02, w=0.004)
        r = random.Random(841)
        for _ in range(9):
            c.ell(r.uniform(-0.2, 0.2), r.uniform(-0.3, 0.15), r.uniform(0.01, 0.03), r.uniform(0.008, 0.02),
                  hx("#1A1A24", 200))
        folds(c, [[(-0.1, 0.1), (-0.08, -0.3)], [(0.12, 0.05), (0.1, -0.3)]], col=(0, 0, 0, 45))

    def back(c, w):
        c.rect(-w / 2, 0.37, w / 2, -0.37, hx(base))
        c.line([(-0.3, 0.37), (0.3, -0.05)], hx("#7A5232"), 0.02)
        c.line([(0.3, 0.37), (-0.3, -0.05)], hx("#7A5232"), 0.02)
        c.rect(-0.37, -0.05, 0.37, -0.09, hx("#7A5232"))
        folds(c, [[(-0.2, 0.25), (-0.12, -0.3)]], col=(0, 0, 0, 40))

    def slv(c, w):
        c.rect(-w / 2, 0.37, w / 2, -0.37, hx(base))
        c.rect(-w / 2, 0.0, w / 2, -0.37, hx("#E8B890"))                                   # rolled up: bare
        c.rect(-w / 2, 0.06, w / 2, -0.02, mul(base, 0.88), r=0.01)
        c.ell(0.04, -0.3, 0.03, 0.02, hx("#1A1A24", 170))
        folds(c, [[(-0.1, 0.3), (0.08, 0.12)]], col=(0, 0, 0, 40))

    body_parts(f"{P}print", base, front, back, lambda c, w: c.rect(-w / 2, -0.05, w / 2, -0.09, hx("#7A5232")),
               slv, seed=841)
    trousers(f"{P}print", "#6A6A70", seed=842)


def londoners():
    """k = 0 gentleman (green tailcoat, striped waistcoat, cravat), k = 1 lady (high-waisted light blue dress with a
    white bodice trim and a shawl; the skirt is nk_lon1_skirt.png), k = 2 newsboy (patched brown jacket, red
    scarf, knee breeches, grey stockings), k = 3 worker (grey waistcoat over a shirt, red neckerchief)."""
    g = "#2E5A3A"

    def g_front(c, w):
        coat_front(c, w, g, open_coat=True, waist="#E8D8A8", buttons_col="#B08A3A")
        for x in np.arange(-0.1, 0.1, 0.03):
            c.line([(x, 0.3), (x * 0.8, -0.2)], hx("#C8A060", 140), 0.006)
        cravat(c)
    body_parts(f"{P}lon0", g, g_front, lambda c, w: coat_back(c, w, g, tails=mul(g, 0.85)),
               lambda c, w: coat_side(c, w, g), lambda c, w: sleeve(c, w, g), seed=851)
    trousers(f"{P}lon0", "#C8B48A", seed=852, shoe="#141416")

    b = "#8AB0D8"

    def l_front(c, w):
        c.rect(-w / 2, 0.37, w / 2, -0.37, hx(b))
        c.rect(-w / 2, 0.37, w / 2, 0.3, hx("#E8C8A8"))                                     # neckline (skin)
        c.poly([(-0.2, 0.3), (0.2, 0.3), (0.12, 0.2), (-0.12, 0.2)], hx("#F4F0E6"))
        c.rect(-w / 2, 0.06, w / 2, 0.0, hx("#F4F0E6"))                                     # high waist band
        for sx in (-1, 1):                                                                  # the shawl
            c.poly([(sx * 0.37, 0.37), (sx * 0.2, 0.3), (sx * 0.1, -0.1), (sx * 0.37, -0.1)], hx("#C85A6A"))
        folds(c, [[(-0.05, -0.05), (-0.08, -0.35)], [(0.06, -0.05), (0.1, -0.35)]], col=(0, 0, 0, 40))

    body_parts(f"{P}lon1", b, l_front, lambda c, w: (c.rect(-w / 2, 0.37, w / 2, -0.37, hx("#C85A6A")),
                                                      c.rect(-w / 2, 0.06, w / 2, 0.0, hx("#F4F0E6"))),
               lambda c, w: c.rect(-w / 2, 0.06, w / 2, 0.0, hx("#F4F0E6")),
               lambda c, w: (c.rect(-w / 2, 0.37, w / 2, 0.15, hx("#C85A6A")),
                             c.rect(-w / 2, 0.15, w / 2, -0.37, hx("#E8C8A8"))), seed=853)
    trousers(f"{P}lon1", b, seed=854)
    c = BC(1.2, 0.7, 700, hx(b))
    for x in np.arange(-0.6, 0.6, 0.12):
        c.line([(x, 0.35), (x * 1.2, -0.35)], mul(b, 0.88), 0.012)
    c.rect(-0.6, -0.28, 0.6, -0.33, hx("#F4F0E6"))
    finish(c, 5, 855, sides=False)
    c.save(f"{P}lon1_skirt.png")

    j = "#7A5A3A"

    def n_front(c, w):
        coat_front(c, w, j, buttons_col="#3A2A1A")
        c.rect(-0.25, -0.1, -0.1, -0.25, hx("#6A4A2E"), r=0.01)                            # a patch
        stitch(c, [(-0.25, -0.1), (-0.1, -0.1), (-0.1, -0.25)], hx("#C8A878"), dash=0.015, w=0.004)
        c.poly([(-0.16, 0.37), (0.16, 0.37), (0.1, 0.26), (-0.1, 0.26)], hx("#C83A2E"))       # scarf
        c.rect(0.06, 0.3, 0.13, 0.08, hx("#C83A2E"))
    body_parts(f"{P}lon2", j, n_front, lambda c, w: coat_back(c, w, j), lambda c, w: coat_side(c, w, j),
               lambda c, w: (sleeve(c, w, j), c.rect(-w / 2, 0.1, 0.0, -0.05, hx("#6A4A2E"))), seed=856)
    breeches(f"{P}lon2", "#5A5048", seed=857, stock="#8A8A90", top=0.02)

    v = "#5A5E66"

    def w_front(c, w):
        c.rect(-w / 2, 0.37, w / 2, -0.37, hx("#EEE6D4"))
        c.poly([(-0.3, 0.3), (-0.06, 0.3), (-0.02, -0.37), (-0.3, -0.37)], hx(v))
        c.poly([(0.3, 0.3), (0.06, 0.3), (0.02, -0.37), (0.3, -0.37)], hx(v))
        buttons(c, 0.06, [0.15, 0.05, -0.05, -0.15], col="#3A3A40", r=0.012, hole=False)
        c.poly([(-0.14, 0.37), (0.14, 0.37), (0.0, 0.24)], hx("#C83A2E"))
        folds(c, [[(-0.2, 0.1), (-0.18, -0.3)]], col=(0, 0, 0, 45))
    body_parts(f"{P}lon3", "#EEE6D4", w_front, lambda c, w: c.rect(-w / 2, 0.37, w / 2, -0.37, hx(v)),
               lambda c, w: c.rect(-w / 2, 0.37, w / 2, -0.37, hx(v)),
               lambda c, w: (c.rect(-w / 2, 0.0, w / 2, -0.37, hx("#C89470")),
                             c.rect(-w / 2, 0.05, w / 2, -0.02, hx("#DCD2BE"))), seed=858)
    trousers(f"{P}lon3", "#4A4038", seed=859)


def doctor():
    """The doctor: a black tailcoat, grey waistcoat, white cravat; black trousers."""
    base = "#22222A"
    body_parts(f"{P}doc", base, lambda c, w: (coat_front(c, w, base, open_coat=True, waist="#7A7A80",
                                                           buttons_col="#C8C8C8"), cravat(c)),
               lambda c, w: coat_back(c, w, base, tails=mul(base, 0.8)),
               lambda c, w: coat_side(c, w, base),
               lambda c, w: (sleeve(c, w, base), c.rect(-w / 2, -0.32, w / 2, -0.37, hx("#F4F0E6"))), seed=861)
    trousers(f"{P}doc", "#1E1E24", seed=862, shoe="#0E0E10")


def frenchman():
    """An ordinary Frenchman of the time: brown coat, ochre waistcoat, neckerchief; grey-brown trousers."""
    base = "#6A5038"
    body_parts(f"{P}fra", base, lambda c, w: (coat_front(c, w, base, open_coat=True, waist="#C8963A",
                                                           buttons_col="#5A3A1E"), cravat(c, "#E8DCC0")),
               lambda c, w: coat_back(c, w, base), lambda c, w: coat_side(c, w, base),
               lambda c, w: sleeve(c, w, base), seed=871)
    trousers(f"{P}fra", "#5E5A50", seed=872)


# =============================================================================== faces
def faces():
    F.faceset(f"{P}napo", NAPO_EXPRS)                              # same style as face_ti_napo (clean-shaven)
    F.faceset(f"{P}gen0", GEN_EXPRS, cheeks="#E8A088")
    F.faceset(f"{P}gen1", GEN_EXPRS, stache="#4A3020")
    for k, (st, ch) in enumerate((("#2A1E16", None), (None, "#F0A090"), ("#5A3420", None), ("#141414", None))):
        F.faceset(f"{P}sold{k}", GEN_EXPRS, stache=st, cheeks=ch)
    F.faceset(f"{P}guard0", GEN_EXPRS, stache="#141414")
    F.faceset(f"{P}guard1", GEN_EXPRS, stache="#4A2A18")
    F.faceset(f"{P}cart", GEN_EXPRS, cheeks="#F0A090", frk=True)
    F.faceset(f"{P}print", GEN_EXPRS, stache="#5A4A3A")
    F.faceset(f"{P}lon0", GEN_EXPRS, stache="#8A8680")
    F.faceset(f"{P}lon1", GEN_EXPRS, lashes=True, lips="#B84A5A", cheeks="#F09AA0")
    F.faceset(f"{P}lon2", GEN_EXPRS, frk=True, cheeks="#F0A090")
    F.faceset(f"{P}lon3", GEN_EXPRS, stache="#3A2A1A")
    F.faceset(f"{P}doc", GEN_EXPRS, cheeks="#E8A088")
    F.faceset(f"{P}fra", GEN_EXPRS, stache="#3A2A1A", cheeks="#E8A088")


# =============================================================================== world
def world():
    grounds()
    fronts()
    interiors()


def grounds():
    """Courtyard gravel, London cobbles and flagstones, cliff grass, the chalk cliff face, the sea."""
    c = BC(8.0, 8.0, 1024, hx("#D8CCAE"))
    r = random.Random(901)
    for _ in range(2600):
        x, z = r.uniform(-4, 4), r.uniform(-4, 4)
        c.ell(x, z, r.uniform(0.02, 0.05), r.uniform(0.015, 0.04), hx(r.choice(["#C8BC9E", "#E6DCC2", "#BEB294"])))
    finish(c, 6, 902, sides=False, top=1.0, bottom=1.0)
    c.save(f"{P}gravel.png")
    c = BC(4.0, 4.0, 1024, hx("#6E6A66"))
    r = random.Random(903)
    for j in range(16):
        for i in range(10):
            x = -2.0 + i * 0.4 + (0.2 if j % 2 else 0.0)
            z = -2.0 + j * 0.25
            col = hx(r.choice(["#8A8680", "#7E7A74", "#96928A", "#86807A"]))
            c.rect(x + 0.02, z + 0.02, x + 0.38, z + 0.23, col, r=0.06)
    finish(c, 5, 904, sides=False, top=1.0, bottom=1.0)
    c.save(f"{P}cobble.png")
    c = BC(4.0, 4.0, 768, hx("#9A968E"))
    for j in range(5):
        for i in range(4):
            c.rect(-2.0 + i * 1.0 + 0.02, -2.0 + j * 0.8 + 0.02, -2.0 + i * 1.0 + 0.98, -2.0 + j * 0.8 + 0.78,
                   hx(["#B8B4AA", "#AEAAA0", "#C0BCB2"][(i + j) % 3]), r=0.03)
    finish(c, 5, 905, sides=False, top=1.0, bottom=1.0)
    c.save(f"{P}flags.png")
    c = BC(8.0, 8.0, 1024, hx("#62A644"))
    r = random.Random(906)
    for _ in range(1800):
        x, z = r.uniform(-4, 4), r.uniform(-4, 4)
        c.line([(x, z), (x + r.uniform(-0.03, 0.03), z + r.uniform(0.06, 0.12))],
               hx(r.choice(["#4E9236", "#78BC52", "#5A9E3E", "#8AC45E"])), 0.018)
    finish(c, 6, 907, sides=False, top=1.0, bottom=1.0)
    c.save(f"{P}grass.png")
    c = BC(8.0, 8.0, 768, hx("#E8E4D6"))
    r = random.Random(908)
    for z in np.arange(-4, 4, 0.5):
        c.line([(-4, z), (4, z + r.uniform(-0.1, 0.1))], hx("#CFC8B6"), 0.04)
    for _ in range(60):
        x, z = r.uniform(-4, 4), r.uniform(-4, 4)
        c.ell(x, z, r.uniform(0.05, 0.15), r.uniform(0.04, 0.1), hx("#3A3A40", 180))           # flints
    finish(c, 6, 909, sides=False)
    c.save(f"{P}chalk.png")
    c = BC(30.0, 30.0, 1024, hx("#2A78A8"))
    r = random.Random(910)
    for _ in range(260):
        x, z = r.uniform(-15, 15), r.uniform(-15, 15)
        L = r.uniform(0.6, 1.6)
        c.line(c.arc_pts(x, z, L, 0.12, 200, 340, n=8), hx("#7ABCE0", 170), 0.08)
    c.save(f"{P}sea.png")
    c = BC(2.0, 2.0, 512, hx("#EEE6D2"))
    for x in np.arange(-1.0, 1.0, 0.25):
        c.line([(x, 1.0), (x, -1.0)], hx("#DCD2BA"), 0.02)
    finish(c, 5, 911, sides=False)
    c.save(f"{P}tent.png")


def _window(c, x, z, w, h, frame="#F2ECE0", glass="#3A6AA8", bars=True, shut=None):
    if shut:
        for sx in (-1, 1):
            c.rect(x + sx * (w / 2 + 0.02), z + h / 2, x + sx * (w / 2 + w * 0.45), z - h / 2, hx(shut))
            for k in range(6):
                zz = z + h / 2 - (k + 0.5) * h / 6
                c.line([(x + sx * (w / 2 + 0.05), zz), (x + sx * (w / 2 + w * 0.42), zz)], mul(shut, 0.8), 0.01)
    c.rect(x - w / 2 - 0.06, z + h / 2 + 0.06, x + w / 2 + 0.06, z - h / 2 - 0.06, hx(frame))
    c.rect(x - w / 2, z + h / 2, x + w / 2, z - h / 2, hx(glass))
    soft(c, lambda L: L.line([(x - w * 0.3, z + h * 0.35), (x + w * 0.1, z - h * 0.1)], hx("#FFFFFF", 90),
                             w * 0.18), 0.02)
    if bars:
        c.line([(x, z + h / 2), (x, z - h / 2)], hx(frame), 0.035)
        for k in (1, 2):
            zz = z + h / 2 - k * h / 3
            c.line([(x - w / 2, zz), (x + w / 2, zz)], hx(frame), 0.03)


def fronts():
    """Palace bay (4 x 8 m), Paris house fronts (8 x 10 m), London brick fronts (6 x 9 m), the print shop window."""
    c = BC(4.0, 8.0, 900, hx("#E6DCC4"))
    for z in np.arange(-4.0, 4.0, 0.45):
        c.line([(-2, z), (2, z)], hx("#D2C6AA"), 0.02)                                       # rustication
    c.rect(-2, -3.95, 2, -2.9, hx("#D8CCB0"))
    _window(c, 0, -1.2, 1.2, 2.3, frame="#EDE6D6", glass="#3E5E8A")
    c.poly([(-0.9, 0.2), (0.0, 0.62), (0.9, 0.2)], hx("#D8CCAE"))                             # pediment
    c.line([(-0.9, 0.2), (0.0, 0.62), (0.9, 0.2), (-0.9, 0.2)], hx("#BEB294"), 0.04)
    _window(c, 0, 2.0, 1.1, 2.0, frame="#EDE6D6", glass="#3E5E8A")
    c.rect(-0.75, 3.1, 0.75, 3.2, hx("#BEB294"))
    for sx in (-1, 1):                                                                       # pilasters
        c.rect(sx * 1.6, 4.0, sx * 1.95, -4.0, hx("#EDE4CE"))
        c.line([(sx * 1.6, 4.0), (sx * 1.6, -4.0)], hx("#C8BC9E"), 0.02)
    c.rect(-2, 0.95, 2, 0.75, hx("#D2C6AA"))                                                  # cornice band
    finish(c, 5, 921, sides=False, top=1.04, bottom=0.92)
    c.save(f"{P}palace_bay.png")

    for k, (wall, shut) in enumerate((("#EAE0C8", "#6A7E92"), ("#E2D2B4", "#7A8A6A"), ("#EDE6D6", "#5E6E86"))):
        c = BC(8.0, 10.0, 900, hx(wall))
        for z in np.arange(-5.0, -2.2, 0.4):
            c.line([(-4, z), (4, z)], mul(wall, 0.9), 0.02)
        for fl, z in enumerate((1.0, 3.8)):
            for x in (-2.6, 0.0, 2.6):
                _window(c, x, z, 1.0, 1.9, glass="#3A5A80", shut=shut)
                c.rect(x - 0.75, z - 1.0, x + 0.75, z - 1.12, hx("#2A2A30"))                  # iron balcony rail
                for bx in np.arange(x - 0.7, x + 0.71, 0.14):
                    c.line([(bx, z - 1.0), (bx, z - 1.4)], hx("#2A2A30"), 0.02)
                c.rect(x - 0.75, z - 1.4, x + 0.75, z - 1.48, hx("#2A2A30"))
        c.rect(-1.2, -2.2, 1.2, -5.0, hx("#3A2A22"))                                          # carriage door
        c.rect(-1.1, -2.3, 1.1, -4.95, hx("#4A3428"))
        c.line([(0, -2.3), (0, -4.95)], hx("#2A1E16"), 0.03)
        for x in (-3.0, 3.0):
            c.rect(x - 0.8, -2.6, x + 0.8, -4.6, hx(["#7A2A22", "#2A4A6A", "#3A5A3A"][k]))        # shop front
            _window(c, x, -3.4, 1.2, 1.2, frame="#EDE6D6", glass="#5A7AA0", bars=False)
        c.rect(-4, -2.0, 4, -2.2, mul(wall, 0.85))
        finish(c, 5, 931 + k, sides=False, top=1.04, bottom=0.92)
        c.save(f"{P}paris{k}.png")

    for k, brick in enumerate(("#A8503A", "#8E4A3A", "#B4643E", "#94523E")):
        c = BC(6.0, 9.0, 900, hx(brick))
        r = random.Random(941 + k)
        for j, z in enumerate(np.arange(-4.5, 4.5, 0.22)):
            c.line([(-3, z), (3, z)], hx("#C8BCA8", 150), 0.015)
            for x in np.arange(-3 + (0.2 if j % 2 else 0.0), 3, 0.4):
                c.line([(x, z), (x, z + 0.22)], hx("#C8BCA8", 110), 0.012)
            for _ in range(4):
                x = r.uniform(-3, 3)
                c.rect(x, z + 0.02, x + 0.36, z + 0.2, mul(brick, r.uniform(0.82, 1.12)))
        for z in (0.6, 3.2):
            for x in (-1.6, 1.6):
                c.rect(x - 0.7, z + 1.1, x + 0.7, z + 1.25, hx("#E8E0D0"))                  # lintel
                _window(c, x, z, 1.1, 1.8, frame="#F2ECE0", glass="#2E4A70")
        c.rect(-3, 4.5, 3, 4.2, hx("#E8E0D0"))
        if k != 1:
            door = ["#1E2A22", "#2A2A3A", "#5A1E22", "#1E2A22"][k]
            c.rect(-2.4, -1.4, -0.8, -4.5, hx("#E8E0D0"))
            c.rect(-2.25, -1.55, -0.95, -4.5, hx(door))
            c.ell(-1.6, -1.6, 0.6, 0.35, hx("#F2ECE0"))                                         # fanlight
            c.ell(-1.6, -1.6, 0.5, 0.28, hx("#3A5A80"))
            c.rect(-2.25, -1.6, -0.95, -1.65, hx("#E8E0D0"))
            c.ell(-1.25, -3.0, 0.05, 0.05, hx(GOLD))
            _window(c, 1.4, -2.6, 1.6, 1.8, frame="#F2ECE0", glass="#2E4A70")
        finish(c, 5, 945 + k, sides=False, top=1.04, bottom=0.92)
        c.save(f"{P}london{k}.png")

    # the print shop window: small panes full of hanging prints (the caricature among them)
    w, h = 3.2, 2.2
    c = BC(w, h, 1024, hx("#2A3A34"))
    c.rect(-w / 2 + 0.05, h / 2 - 0.05, w / 2 - 0.05, -h / 2 + 0.05, hx("#B8C4C8"))
    r = random.Random(951)
    for j in range(2):
        for i in range(5):
            x, z = -1.24 + i * 0.62, 0.48 - j * 0.98
            c.rect(x - 0.25, z + 0.38, x + 0.25, z - 0.38, hx("#F2EAD4"))
            _mini_caric(c, x, z - 0.02, 0.4 if (i + j) % 2 == 0 else 0.3, r)
    for x in np.arange(-w / 2, w / 2 + 0.01, 0.32):
        c.line([(x, h / 2), (x, -h / 2)], hx("#2A3A34"), 0.03)
    for z in np.arange(-h / 2, h / 2 + 0.01, 0.44):
        c.line([(-w / 2, z), (w / 2, z)], hx("#2A3A34"), 0.03)
    soft(c, lambda L: L.line([(-1.2, 0.9), (0.2, -0.8)], hx("#FFFFFF", 60), 0.3), 0.05)
    c.save(f"{P}shopwin.png")


def interiors():
    """Green Regency wallpaper (island room), plaster with bricks (print shop), blue-grey panelling (map room),
    the window view of the island (sea, a rocky island, sky)."""
    c = BC(4.0, 3.0, 900, hx("#5E7A5A"))
    for x in np.arange(-2.0, 2.0, 0.4):
        c.rect(x, 1.5, x + 0.16, -1.5, hx("#6A8866"))
        for z in np.arange(-1.4, 1.5, 0.4):
            c.ell(x + 0.28, z, 0.035, 0.05, hx("#C8B870", 150))
    c.rect(-2, -0.9, 2, -1.5, hx("#4A3A2A"))                                                  # dado
    c.rect(-2, -0.86, 2, -0.92, hx("#8A6A40"))
    finish(c, 5, 961, sides=False)
    c.save(f"{P}wallpaper.png")
    c = BC(4.0, 3.0, 900, hx("#D8CCB4"))
    r = random.Random(962)
    for _ in range(14):
        x, z = r.uniform(-1.8, 1.8), r.uniform(-1.3, 1.3)
        for j in range(3):
            c.rect(x + (0.1 if j % 2 else 0), z - j * 0.1, x + 0.3 + (0.1 if j % 2 else 0), z - j * 0.1 - 0.08,
                   hx("#A8604A"))
    c.rect(-2, -1.1, 2, -1.5, hx("#6A4A2E"))
    finish(c, 6, 963, sides=False)
    c.save(f"{P}plaster.png")
    c = BC(4.0, 3.0, 900, hx("#7A8EA0"))
    for x in np.arange(-2.0, 2.0, 0.8):
        c.rect(x + 0.08, 1.3, x + 0.72, -0.2, mul("#7A8EA0", 1.08), r=0.02)
        c.rect(x + 0.08, -0.4, x + 0.72, -1.3, mul("#7A8EA0", 1.05), r=0.02)
        c.rect(x + 0.08, 1.3, x + 0.72, -0.2, None, outline=hx(GOLD), width=0.02)
    c.rect(-2, -0.25, 2, -0.35, hx(GOLD))
    finish(c, 5, 964, sides=False)
    c.save(f"{P}panel.png")
    c = BC(3.0, 2.0, 900, hx("#9CC8EC"))
    gradient(c, "#5A9AD8", "#D8EAF4")
    c.rect(-1.5, -0.15, 1.5, -1.0, hx("#2A6E9A"))                                              # the sea
    for k in range(30):
        x = -1.4 + (k * 0.37) % 2.8
        c.line([(x, -0.3 - (k % 5) * 0.13), (x + 0.16, -0.3 - (k % 5) * 0.13)], hx("#8AC4E4", 180), 0.012)
    c.poly([(-0.2, -0.15), (0.0, 0.32), (0.3, 0.42), (0.55, 0.2), (0.9, 0.12), (1.2, -0.15)], hx("#6A5A4E"))
    c.poly([(0.0, 0.32), (0.3, 0.42), (0.55, 0.2), (0.3, 0.15)], hx("#5E8A4A"))                 # green top
    c.poly([(-1.5, -0.15), (-1.5, 0.05), (-1.1, 0.12), (-0.8, -0.15)], hx("#7A6A5A"))
    for k, (x, z) in enumerate(((-0.9, 0.7), (0.6, 0.78), (1.2, 0.6))):
        for j in range(3):
            c.ell(x + j * 0.14 - 0.14, z + (0.05 if j == 1 else 0), 0.14, 0.08, hx("#FFFFFF"))
    c.save(f"{P}island.png")


# =============================================================================== the story pictures and signs
def _tiny_napo(c, x, z, s, r, steam=True):
    """The caricature figure: a TINY furious Napoleon with a HUGE bicorne, stamping one foot, fists clenched,
    angry eyebrows, steam puffs over the hat. Drawn in ink with a pale wash. s = height of the whole figure."""
    ink = hx("#1E1A1E")
    k = s / 1.0
    c.ell(x, z - 0.48 * k, 0.32 * k, 0.04 * k, hx("#C8BCA0"))                              # floor shadow
    # legs (one stamping, raised) and boots
    c.line([(x - 0.06 * k, z - 0.2 * k), (x - 0.08 * k, z - 0.44 * k)], hx("#F2EEE4"), 0.07 * k)
    c.rect(x - 0.13 * k, z - 0.38 * k, x - 0.03 * k, z - 0.47 * k, ink)
    c.line([(x + 0.06 * k, z - 0.2 * k), (x + 0.12 * k, z - 0.32 * k)], hx("#F2EEE4"), 0.07 * k)
    c.rect(x + 0.08 * k, z - 0.29 * k, x + 0.2 * k, z - 0.38 * k, ink)
    for j in range(3):                                                                   # stamp lines
        c.line([(x + 0.12 * k + j * 0.05 * k, z - 0.42 * k), (x + 0.16 * k + j * 0.06 * k, z - 0.48 * k)], ink,
               0.01 * k)
    # body: a round tummy in the green coat, grey coat tails
    c.ell(x, z - 0.08 * k, 0.17 * k, 0.17 * k, hx("#7E8084"))
    c.ell(x, z - 0.08 * k, 0.11 * k, 0.15 * k, hx("#2E6A44"))
    c.ell(x, z - 0.1 * k, 0.05 * k, 0.1 * k, hx("#F2EEE4"))
    # arms: fists up, shaking
    for sx in (-1, 1):
        c.line([(x + sx * 0.14 * k, z + 0.0 * k), (x + sx * 0.26 * k, z + 0.12 * k)], hx("#7E8084"), 0.06 * k)
        c.ell(x + sx * 0.28 * k, z + 0.15 * k, 0.04 * k, 0.04 * k, hx("#F0C8A4"))
        for j in range(2):
            c.line([(x + sx * (0.33 + j * 0.03) * k, z + (0.2 + j * 0.02) * k),
                    (x + sx * (0.38 + j * 0.03) * k, z + (0.24 + j * 0.03) * k)], ink, 0.01 * k)
    # head: red with anger, angry brows, shouting mouth
    c.ell(x, z + 0.16 * k, 0.11 * k, 0.1 * k, hx("#F08A70"))
    for sx in (-1, 1):
        c.line([(x + sx * 0.02 * k, z + 0.19 * k), (x + sx * 0.08 * k, z + 0.22 * k)], ink, 0.016 * k)
        c.ell(x + sx * 0.045 * k, z + 0.165 * k, 0.012 * k, 0.012 * k, ink)
    c.ell(x, z + 0.1 * k, 0.04 * k, 0.03 * k, hx("#5C1A22"))
    # the HUGE bicorne
    c.poly([(x - 0.42 * k, z + 0.24 * k), (x - 0.2 * k, z + 0.42 * k), (x, z + 0.47 * k), (x + 0.2 * k, z + 0.42 * k),
            (x + 0.42 * k, z + 0.24 * k), (x + 0.2 * k, z + 0.28 * k), (x - 0.2 * k, z + 0.28 * k)], ink)
    if steam:
        for sx in (-1, 1):
            for j in range(3):
                c.ell(x + sx * (0.22 + 0.06 * j) * k, z + (0.55 + 0.07 * j) * k, (0.04 + 0.01 * j) * k,
                      (0.03 + 0.008 * j) * k, hx("#B8B4AC"))


def _mini_caric(c, x, z, s, r):
    c.rect(x - s * 0.55, z + s * 0.75, x + s * 0.55, z - s * 0.75, hx("#F6F0DE"))
    _tiny_napo(c, x, z - s * 0.05, s * 0.9, r)


def caricature():
    """nk_caric.png (1.0 x 1.3 m): the cartoon print, cream paper, a hatched border, the tiny furious Napoleon and
    two giant boots of a laughing English figure at the edge (only the boots: he is tiny next to them). No words."""
    w, h = 1.0, 1.3
    c = BC(w, h, 1024, hx("#F4ECD6"))
    r = random.Random(971)
    c.rect(-0.46, 0.61, 0.46, -0.61, None, outline=hx("#2A2428"), width=0.012)
    for k in range(40):
        x = -0.46 + k * 0.023
        c.line([(x, 0.61), (x + 0.012, 0.635)], hx("#2A2428"), 0.004)
    c.rect(-0.44, -0.3, 0.44, -0.59, hx("#E8DCB8"))                                          # floor wash
    for k in range(18):
        c.line([(-0.44 + k * 0.05, -0.3), (-0.4 + k * 0.05, -0.59)], hx("#C8B890", 150), 0.004)
    _tiny_napo(c, -0.02, -0.02, 0.62, r)
    c.rect(0.3, -0.05, 0.44, -0.55, hx("#3A3A44"))                                           # a giant boot
    c.rect(0.22, -0.48, 0.44, -0.58, hx("#1E1A1E"))
    finish(c, 4, 972, sides=False, top=1.0, bottom=0.97)
    c.save(f"{P}caric.png")
    # the drawing on the cartoonist's board, half finished (only ink lines, no colour on the right part)
    c = BC(w, h, 1024, hx("#F6F0DE"))
    _tiny_napo(c, -0.02, -0.02, 0.62, r, steam=False)
    c.rect(0.12, 0.6, 0.5, -0.65, hx("#F6F0DE"))
    c.line([(0.12, 0.3), (0.2, 0.3), (0.22, 0.24)], hx("#1E1A1E"), 0.008)
    c.save(f"{P}drawing.png")


def newspaper():
    """nk_paper.png (0.6 x 0.8 m): a newspaper page, masthead ZEITUNG, columns of grey lines, the caricature boxed
    in the middle."""
    w, h = 0.6, 0.8
    c = BC(w, h, 900, hx("#EEE8D8"))
    text(c, 0, 0.33, "ZEITUNG", 0.085, hx("#1E1A1E"), maxw=0.5)
    c.line([(-0.27, 0.27), (0.27, 0.27)], hx("#1E1A1E"), 0.006)
    c.line([(-0.27, 0.26), (0.27, 0.26)], hx("#1E1A1E"), 0.002)
    r = random.Random(981)
    for col in range(3):
        x0 = -0.27 + col * 0.185
        z = 0.24
        while z > -0.37:
            if -0.12 < z < 0.2 and col >= 1:
                z -= 0.02
                continue
            c.line([(x0, z), (x0 + r.uniform(0.12, 0.16), z)], hx("#6A6670"), 0.006)
            z -= 0.02
    c.rect(-0.07, 0.19, 0.27, -0.11, hx("#F6F0DE"), outline=hx("#1E1A1E"), width=0.004)
    _tiny_napo(c, 0.1, 0.02, 0.24, r)
    c.save(f"{P}paper.png")


def measures():
    """nk_measure.png (0.6 x 2.4 m, bottom = the ground): the measuring board, ticks every 2 cm, numbers 1,40 ...
    1,90 at MS world units per metre; nk_mark168.png (0.62 x 0.2 m) the red marker plate "1,68 m";
    nk_chalk157.png (1.0 x 0.4 m) a chalk line with "1,57 m" on plaster (transparent);
    nk_rod.png (0.08 x 1.0 m) the rod scale: 5 Fuß 2 Zoll (big tick per foot, small per inch, numbers 1-5);
    nk_plate_en / nk_plate_fr (0.9 x 0.22 m) ENGLAND / FRANKREICH; nk_note.png the notebook page;
    nk_cross.png the red X; nk_clock.png the palace clock face."""
    w, h = 0.6, 2.4
    c = BC(w, h, 600, hx("#D8B884"))
    for x in np.arange(-0.3, 0.3, 0.05):
        c.line([(x, 1.2), (x + 0.01, -1.2)], hx("#C8A472", 120), 0.006)
    for cm in range(100, 205, 2):
        zz = cm / 100.0 * MS - h / 2
        if zz > h / 2 - 0.02:
            break
        big = cm % 10 == 0
        c.line([(0.3, zz), (0.3 - (0.18 if big else 0.08 if cm % 5 == 0 else 0.05), zz)], hx("#2A1E14"),
               0.012 if big else 0.006)
        if big and 140 <= cm <= 190:
            text(c, -0.08, zz, f"{cm // 100},{cm % 100:02d}", 0.11, hx("#2A1E14"), maxw=0.34)
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#6A4A2A"), width=0.03)
    finish(c, 4, 991, sides=False)
    c.save(f"{P}measure.png")
    c = Canvas(0.62, 0.2, 600)
    c.poly([(-0.31, 0.0), (-0.22, 0.1), (0.31, 0.1), (0.31, -0.1), (-0.22, -0.1)], hx("#C8302A"))
    text(c, 0.04, 0.0, "1,68 m", 0.13, hx("#FFFFFF"), maxw=0.46)
    c.save(f"{P}mark168.png")
    c = Canvas(1.0, 0.4, 800)
    r = random.Random(992)
    for k in range(3):
        c.line([(-0.48, 0.1 + r.uniform(-0.01, 0.01)), (0.12, 0.1 + r.uniform(-0.01, 0.01))], hx("#FFFFFF", 200),
               0.014)
    text(c, 0.12, -0.07, "1,57 m", 0.16, hx("#FFFFFF", 230), maxw=0.7)
    c.save(f"{P}chalk157.png")
    c = BC(0.08, 1.0, 120, hx("#D8B07A"))
    for inch in range(0, 63):
        zz = -0.5 + inch / 62.0
        big = inch % 12 == 0
        c.line([(-0.04, zz), (-0.04 + (0.06 if big else 0.025), zz)], hx("#2A1E14"), 0.006 if big else 0.003)
    for ft in range(1, 6):
        text(c, 0.02, -0.5 + ft * 12 / 62.0 - 0.025, str(ft), 0.035, hx("#2A1E14"))
    c.save(f"{P}rod.png")
    for nm, txt, col in (("en", "ENGLAND", "#2A4A7A"), ("fr", "FRANKREICH", "#7A2A2A")):
        c = BC(0.9, 0.22, 700, hx("#F2EAD4"))
        c.rect(-0.45, 0.11, 0.45, -0.11, None, outline=hx(col), width=0.02)
        text(c, 0, 0, txt, 0.12, hx("#1E1A1E"), maxw=0.8)
        c.save(f"{P}plate_{nm}.png")
    c = BC(0.3, 0.4, 600, hx("#F4EEDC"))
    for z in np.arange(-0.18, 0.18, 0.04):
        c.line([(-0.14, z), (0.14, z)], hx("#B8C4D8"), 0.003)
    text(c, 0, 0.07, "5 Fuß", 0.07, hx("#1E2A5A"), maxw=0.26)
    text(c, 0, -0.03, "2 Zoll", 0.07, hx("#1E2A5A"), maxw=0.26)
    c.line([(-0.1, -0.09), (0.1, -0.09)], hx("#1E2A5A"), 0.005)
    c.save(f"{P}note.png")
    c = Canvas(1.0, 1.0, 600)
    c.line([(-0.42, 0.42), (0.42, -0.42)], hx("#E8282A"), 0.12)
    c.line([(-0.42, -0.42), (0.42, 0.42)], hx("#E8282A"), 0.12)
    c.save(f"{P}cross.png")
    c = Canvas(1.0, 1.0, 600)
    c.ell(0, 0, 0.48, 0.48, hx("#F4EEDC"))
    c.ell(0, 0, 0.48, 0.48, None, outline=hx(GOLD), width=0.04)
    for k in range(12):
        a = k * np.pi / 6
        c.line([(0.36 * np.sin(a), 0.36 * np.cos(a)), (0.42 * np.sin(a), 0.42 * np.cos(a))], hx("#1E1A1E"),
               0.03 if k % 3 == 0 else 0.015)
    c.line([(0, 0), (0.0, 0.3)], hx("#1E1A1E"), 0.03)
    c.line([(0, 0), (0.2, -0.08)], hx("#1E1A1E"), 0.035)
    c.save(f"{P}clock.png")


def maps():
    """nk_map.png (2.0 x 1.4 m): the Channel: ENGLAND at the top, FRANKREICH at the bottom, the sea between, a
    compass rose. No other names, no flags."""
    w, h = 2.0, 1.4
    c = BC(w, h, 1400, hx("#E8D8B0"))
    c.rect(-0.94, 0.64, 0.94, -0.64, hx("#9EC0CE"))
    eng = [(-0.94, 0.64), (-0.94, 0.3), (-0.7, 0.22), (-0.4, 0.26), (-0.1, 0.18), (0.2, 0.22), (0.4, 0.14),
           (0.6, 0.2), (0.75, 0.34), (0.94, 0.4), (0.94, 0.64)]
    fra = [(-0.94, -0.64), (-0.94, -0.12), (-0.8, -0.06), (-0.62, -0.14), (-0.5, -0.02), (-0.36, -0.1),
           (-0.1, -0.16), (0.2, -0.1), (0.45, -0.02), (0.6, 0.06), (0.94, 0.1), (0.94, -0.64)]
    for reg in (eng, fra):
        c.poly(reg, hx("#E2CC96"))
        c.line(reg, hx("#6A4A2A"), 0.012)
    r = random.Random(1001)
    for _ in range(50):
        x, z = r.uniform(-0.85, 0.85), r.choice([r.uniform(0.32, 0.58), r.uniform(-0.58, -0.22)])
        c.line([(x - 0.03, z), (x, z + 0.025), (x + 0.03, z)], hx("#A8885A", 170), 0.006)
    for k in range(18):
        x = -0.8 + k * 0.09
        c.line([(x, 0.05 + 0.03 * np.sin(k)), (x + 0.05, 0.05 + 0.03 * np.sin(k))], hx("#7AA6BC"), 0.006)
    text(c, 0, 0.47, "ENGLAND", 0.13, hx("#4A2A1A"), maxw=0.8)
    text(c, 0, -0.42, "FRANKREICH", 0.13, hx("#4A2A1A"), maxw=0.9)
    for k in range(8):
        a = k * np.pi / 4
        L = 0.1 if k % 2 == 0 else 0.055
        c.line([(0.78, -0.48), (0.78 + L * np.sin(a), -0.48 + L * np.cos(a))], hx("#6A4A2A"), 0.008)
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#8A6A40"), width=0.04)
    finish(c, 6, 1002, sides=False, top=1.0, bottom=0.95)
    c.save(f"{P}map.png")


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
    caricature()
    newspaper()
    measures()
    maps()
    small_board(f"{P}sign_druck", ["DRUCKEREI"], "#1E3A2E", "#E8C860", 2.6, 0.5)
    small_board(f"{P}sign_tee", ["TEE"], "#5A1E22", "#F2E6C4", 1.0, 0.36)
    small_board(f"{P}sign_baecker", ["BÄCKER"], "#2A3A5A", "#F2E6C4", 1.4, 0.4)
    small_board(f"{P}sign_wache", ["WACHE"], "#E8DCC0", "#2A2A30", 1.2, 0.36)


GROUPS = {"outfits": [generals, soldiers, guards, cartoonist, printer, londoners, doctor, frenchman],
          "faces": [faces], "world": [world], "signs": [signs]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
