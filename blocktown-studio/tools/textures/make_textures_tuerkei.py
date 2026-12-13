"""Textures of the TÜRKEI 1923 world (prefix tk_): ATATÜRK (the hero: the grey-green general's tunic of the 1920s with
stand collar, brass buttons, four pockets and a brown leather belt with a shoulder strap, riding breeches and tall
black boots; light hair, no moustache, BLUE eyes on his faces: neutral determined smile proud talk closed worried
curious laugh), the SULTAN (a red robe with gold borders and a gold sash, a grey beard), the COURTIERS of the palace
(dark navy frock coats with a row of buttons), the FOREIGN SOLDIERS of 1919 (k = 0 khaki, k = 1 blue-grey; plain
uniforms, no badges, no flags), Atatürk's OFFICERS, the LOCALS (k = 0 old man in a striped vest with a red sash,
k = 1 woman in a flowered dress, k = 2 boy, k = 3 builder, k = 4 Istanbul merchant), and the world images: the sea,
the quay stones, the dry steppe and the dusty road, wooden and mud-brick house fronts, the palace tiles, the
carpet, the parchment maps (wall map of the old empire, the table map with a coastline and one dot, NO names), the
red empire area, the letter, the blank town board and its "?", the signs that are allowed (German words only) and
the cards of the end board.
Used by tools/blender/lib/tuerkei1923.py and tuerkei_people.py (video videos/07-tuerkei).

    python3 tools/textures/make_textures_tuerkei.py               # everything
    python3 tools/textures/make_textures_tuerkei.py faces         # only some groups: outfits faces world signs

No flags (no Turkish flag, no foreign flags), no coats of arms, no crescents, no badges, no writing on buildings.
The name ANKARA exists only on tk_sign_ankara.png and tk_card_ankara.png, which the shots use from the reveal on.
"""
import random
import sys
import time

import numpy as np

import faces as F
from toolkit import (BC, Canvas, hx, mul, finish, folds, buttons, stitch, text, body_parts, soft,
                     FACE_W, FACE_H, OUT)
from faces import draw, BLK, WHT, E

P = "tk_"
# expressions per figure (tuerkei_people.py uses the same lists: keep them identical)
ATA_EXPRS = ["neutral", "determined", "smile", "proud", "talk", "closed", "worried", "curious", "laugh"]
SUL_EXPRS = ["neutral", "sad", "worried", "shock", "talk", "closed", "proud", "smile", "curious"]
GEN_EXPRS = ["neutral", "smile", "talk", "closed", "worried", "curious", "shock", "excited", "laugh", "determined",
             "proud"]

ATA = "#6E7458"                              # Atatürk's grey-green uniform
ATA_D = "#565C44"
LEATHER = "#7A4A26"
BRASS = "#D8B048"
BOOT = "#1C1A1E"
OFF = "#7A7856"                              # the officers' khaki-olive
SOL0 = "#9A8A5E"                             # foreign soldiers: khaki
SOL1 = "#5E7290"                             # foreign soldiers: blue-grey
SUL = "#A8202A"                              # the sultan's red robe
GOLD = "#D8A838"
NAVY = "#25304E"                             # courtiers' frock coats


# =============================================================================== helpers
def tunic(c, w, base, pockets=True, strap=False, collar="#8A2A2A", seed=1, front=True):
    """A 1920s field tunic: stand collar with small coloured tabs, a row of five brass buttons, two breast pockets
    and two lower pockets with flaps, a brown leather belt (and the shoulder strap of a Sam Browne belt)."""
    if front:
        c.rect(-0.14, 0.37, 0.14, 0.31, mul(base, 0.85))                                  # stand collar
        for sx in (-1, 1):
            c.rect(sx * 0.13, 0.365, sx * 0.07, 0.315, hx(collar))                     # collar tabs (no badge)
        c.line([(0.0, 0.31), (0.0, -0.37)], mul(base, 0.72), 0.008)
        buttons(c, 0.0, [0.27, 0.15, 0.03, -0.09], col=BRASS, r=0.016, hole=False)
        if pockets:
            for sx in (-1, 1):
                c.rect(sx * 0.07, 0.24, sx * 0.25, 0.08, mul(base, 0.93), r=0.012)        # breast pockets
                c.rect(sx * 0.065, 0.25, sx * 0.255, 0.2, mul(base, 0.82), r=0.012)       # flaps
                buttons(c, sx * 0.16, [0.215], col=BRASS, r=0.012, hole=False)
                c.rect(sx * 0.07, -0.22, sx * 0.29, -0.36, mul(base, 0.93), r=0.012)      # lower pockets
                c.rect(sx * 0.065, -0.21, sx * 0.295, -0.255, mul(base, 0.82), r=0.012)
        c.rect(-0.37, -0.14, 0.37, -0.2, hx(LEATHER))                                     # belt
        c.rect(-0.05, -0.135, 0.05, -0.205, hx(BRASS), r=0.01)                           # buckle
        c.rect(-0.035, -0.15, 0.035, -0.19, hx(LEATHER), r=0.006)
        stitch(c, [(-0.37, -0.145), (0.37, -0.145)], mul(LEATHER, 1.4), dash=0.02, w=0.004)
        if strap:                                                                        # shoulder strap
            c.line([(0.26, 0.37), (-0.2, -0.15)], hx(LEATHER), 0.045, joint=None)
            stitch(c, [(0.255, 0.37), (-0.205, -0.15)], mul(LEATHER, 1.4), dash=0.02, w=0.004)
        folds(c, [[(-0.3, 0.05), (-0.27, -0.12)], [(0.3, 0.05), (0.28, -0.12)], [(-0.15, -0.25), (-0.1, -0.36)]],
              col=(0, 0, 0, 45))
    else:
        c.rect(-0.14, 0.37, 0.14, 0.31, mul(base, 0.85))
        c.line([(0.0, 0.3), (0.0, -0.13)], mul(base, 0.8), 0.006)                          # back seam
        c.rect(-0.37, -0.14, 0.37, -0.2, hx(LEATHER))
        if strap:
            c.line([(-0.26, 0.37), (0.2, -0.15)], hx(LEATHER), 0.045, joint=None)
        folds(c, [[(-0.2, 0.25), (-0.12, -0.1)], [(0.2, 0.25), (0.12, -0.1)]], col=(0, 0, 0, 40))


def sleeve_cuff(c, w, base, cuff=None):
    c.rect(-w / 2, -0.25, w / 2, -0.31, hx(cuff) if cuff else mul(base, 0.85))
    stitch(c, [(-w / 2, -0.255), (w / 2, -0.255)], mul(base, 0.7), dash=0.02, w=0.004)
    folds(c, [[(-0.05, 0.1), (0.04, -0.05)], [(0.06, 0.2), (-0.02, 0.06)]], col=(0, 0, 0, 40))


def breeches_boots(name, col, boot=BOOT, boot_z=-0.02, seed=1, puttees=None):
    """Riding breeches (wider at the thigh) and tall black riding boots from boot_z down; puttees = colour of
    wrapped leg bands instead of boots (the foreign soldiers)."""
    c = BC(0.36, 0.62, 420, hx(col))
    c.line([(0.0, 0.31), (0.0, boot_z)], mul(col, 0.75), 0.008)
    soft(c, lambda L: L.ell(0.0, 0.14, 0.15, 0.1, hx("#FFFFFF", 30)), 0.03)
    folds(c, [[(-0.12, 0.2), (-0.06, 0.06)], [(0.12, 0.22), (0.07, 0.08)]], col=(0, 0, 0, 50))
    if puttees:
        c.rect(-0.18, boot_z, 0.18, -0.31, hx(puttees))
        z = boot_z
        while z > -0.31:
            c.line([(-0.18, z), (0.18, z - 0.035)], mul(puttees, 0.75), 0.008)
            z -= 0.045
    else:
        c.rect(-0.18, boot_z, 0.18, -0.31, hx(boot))
        c.rect(-0.18, boot_z, 0.18, boot_z - 0.03, mul(boot, 1.6))                       # boot top edge
        soft(c, lambda L: L.line([(-0.08, boot_z - 0.05), (-0.06, -0.29)], hx("#FFFFFF", 60), 0.03), 0.02)
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


def trousers(name, col, shoe="#1E1C20", seed=1, baggy=False, stripe=None, short=None, skin="#D8A07A"):
    """Plain trousers (baggy = the wide şalvar of the old men, gathered at the ankle); short = knee breeches
    with socks below (the boy)."""
    c = BC(0.36, 0.62, 420, hx(col))
    if baggy:
        for x in (-0.11, -0.03, 0.06, 0.13):
            c.line([(x, 0.3), (x * 0.6, -0.22)], mul(col, 0.78), 0.01)
        c.rect(-0.18, -0.22, 0.18, -0.26, mul(col, 0.7))                                  # gathered ankle band
    else:
        c.line([(0.0, 0.31), (0.0, -0.31)], mul(col, 0.78), 0.007)
        folds(c, [[(-0.1, 0.05), (0.08, 0.02)], [(-0.08, -0.15), (0.1, -0.17)]], col=(0, 0, 0, 45))
    if stripe:
        c.rect(0.15, 0.31, 0.18, -0.31, hx(stripe))
    if short is not None:
        c.rect(-0.18, short, 0.18, -0.31, hx("#E8E2D2"))                                   # knee socks
        c.rect(-0.18, short, 0.18, short - 0.03, mul(col, 0.8))
    c.rect(-0.18, -0.27, 0.18, -0.31, hx(shoe))
    finish(c, 6, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


# =============================================================================== outfits
def ataturk():
    """Atatürk: grey-green general's tunic (stand collar with dark red tabs, five brass buttons, four pockets),
    brown Sam Browne belt with the shoulder strap, plain sleeves with a darker cuff; breeches and tall boots."""
    body_parts(f"{P}ata", ATA, lambda c, w: tunic(c, w, ATA, strap=True, seed=1),
               lambda c, w: tunic(c, w, ATA, strap=True, front=False),
               lambda c, w: (c.rect(-w / 2, -0.14, w / 2, -0.2, hx(LEATHER)),
                             folds(c, [[(-0.05, 0.25), (0.02, -0.1)]], col=(0, 0, 0, 40))),
               lambda c, w: sleeve_cuff(c, w, ATA, cuff=ATA_D), seed=701)
    breeches_boots(f"{P}ata", ATA, seed=702)


def officers():
    """Atatürk's officers: khaki-olive tunics, k = 0 with the shoulder strap and green collar tabs, k = 1 plain;
    breeches and boots."""
    for k, (strap, tab) in enumerate(((True, "#3A5A3A"), (False, "#6A4A2A"))):
        body_parts(f"{P}off{k}", OFF, lambda c, w, s=strap, t=tab: tunic(c, w, OFF, strap=s, collar=t),
                   lambda c, w, s=strap: tunic(c, w, OFF, strap=s, front=False),
                   lambda c, w: c.rect(-w / 2, -0.14, w / 2, -0.2, hx(LEATHER)),
                   lambda c, w: sleeve_cuff(c, w, OFF), seed=711 + k)
        breeches_boots(f"{P}off{k}", OFF, boot="#2A2018", seed=713 + k)


def soldiers():
    """Foreign soldiers of 1919: k = 0 khaki tunic with puttees, k = 1 blue-grey coat with puttees. Plain: no badge,
    no flag, no number; webbing belts only."""
    for k, (base, put) in enumerate(((SOL0, "#7A6A46"), (SOL1, "#4A5A74"))):
        def front(c, w, b=base):
            tunic(c, w, b, strap=False, collar="#5A5040" if b == SOL0 else "#3A4A64")
            for sx in (-1, 1):                                                              # webbing braces
                c.line([(sx * 0.2, 0.37), (sx * 0.22, -0.14)], hx("#C8B890" if b == SOL0 else "#8A96A8"), 0.03,
                       joint=None)

        def back(c, w, b=base):
            tunic(c, w, b, front=False)
            c.line([(-0.2, 0.37), (0.2, -0.14)], hx("#C8B890" if b == SOL0 else "#8A96A8"), 0.03, joint=None)
            c.line([(0.2, 0.37), (-0.2, -0.14)], hx("#C8B890" if b == SOL0 else "#8A96A8"), 0.03, joint=None)

        body_parts(f"{P}sol{k}", base, front, back, lambda c, w: c.rect(-w / 2, -0.14, w / 2, -0.2, hx(LEATHER)),
                   lambda c, w, b=base: sleeve_cuff(c, w, b), seed=721 + k)
        breeches_boots(f"{P}sol{k}", base, seed=723 + k, puttees=put, boot_z=0.0)


def _gold_border(c, x0, z0, x1, z1, w=0.03):
    c.rect(x0, z0, x1, z1, hx(GOLD))
    c.rect(x0 + w * 0.3, z0, x0 + w * 0.5, z1, mul(GOLD, 0.75))
    z = z0 - 0.03
    while z > z1:
        c.ell((x0 + x1) / 2, z, 0.008, 0.008, mul(GOLD, 0.7))
        z -= 0.06


def sultan():
    """The sultan's robe: deep red with gold borders down the front opening, a wide gold sash, small gold
    diamonds (geometric, no symbols), a white collar of the shirt below; wide sleeves with gold cuffs."""
    def pattern(c, w, h=0.74):
        r = random.Random(731)
        for _ in range(int(40 * w)):
            x, z = r.uniform(-w / 2, w / 2), r.uniform(-h / 2, h / 2)
            c.poly([(x, z + 0.018), (x + 0.012, z), (x, z - 0.018), (x - 0.012, z)], hx(GOLD, 150))

    def front(c, w):
        pattern(c, w)
        c.poly([(-0.1, 0.37), (0.0, 0.24), (0.1, 0.37)], hx("#F2EEE2"))                       # shirt collar
        _gold_border(c, -0.06, 0.32, -0.02, -0.37)
        _gold_border(c, 0.02, 0.32, 0.06, -0.37)
        c.rect(-0.37, -0.1, 0.37, -0.2, hx(GOLD))                                           # gold sash
        for x in np.arange(-0.34, 0.36, 0.08):
            c.line([(x, -0.1), (x + 0.04, -0.2)], mul(GOLD, 0.75), 0.008)
        c.rect(-0.04, -0.09, 0.04, -0.21, hx("#2A7A5A"), r=0.012)                            # a green stone clasp
        folds(c, [[(-0.25, 0.3), (-0.22, -0.08)], [(0.25, 0.3), (0.23, -0.08)]], col=(0, 0, 0, 55))

    def back(c, w):
        pattern(c, w)
        c.rect(-0.37, -0.1, 0.37, -0.2, hx(GOLD))
        folds(c, [[(-0.1, 0.3), (-0.05, -0.08)], [(0.12, 0.3), (0.06, -0.08)]], col=(0, 0, 0, 50))

    def side(c, w):
        pattern(c, w)
        c.rect(-w / 2, -0.1, w / 2, -0.2, hx(GOLD))

    def sleeve(c, w):
        pattern(c, w)
        c.rect(-w / 2, -0.22, w / 2, -0.31, hx(GOLD))
        c.rect(-w / 2, -0.24, w / 2, -0.25, mul(GOLD, 0.7))

    body_parts(f"{P}sul", SUL, front, back, side, sleeve, seed=732)
    c = BC(0.36, 0.62, 420, hx(SUL))                                                       # legs under the robe
    pattern(c, 0.36, 0.62)
    c.rect(-0.18, -0.27, 0.18, -0.31, hx("#E8C860"))                                       # gold slippers
    finish(c, 5, 733)
    c.save(f"{P}sul_leg.png")
    c = BC(2.0, 0.7, 1024, hx(SUL))                                                         # the robe's 3D skirt
    r = random.Random(734)
    for _ in range(160):
        x, z = r.uniform(-1.0, 1.0), r.uniform(-0.35, 0.35)
        c.poly([(x, z + 0.02), (x + 0.013, z), (x, z - 0.02), (x - 0.013, z)], hx(GOLD, 150))
    c.rect(-1.0, -0.28, 1.0, -0.35, hx(GOLD))                                               # gold hem
    for x in (-0.06, 0.06):                                                                 # the front opening
        c.rect(x - 0.02, 0.35, x + 0.02, -0.35, hx(GOLD))
    finish(c, 5, 735, sides=False)
    c.save(f"{P}sul_robe.png")


def courtiers():
    """Palace courtiers: a dark navy frock coat (stambouline) buttoned high with a row of small buttons, a white
    shirt collar; dark grey trousers."""
    def front(c, w):
        c.poly([(-0.09, 0.37), (0.0, 0.3), (0.09, 0.37)], hx("#F2EEE4"))
        c.line([(0.0, 0.3), (0.0, -0.37)], mul(NAVY, 0.6), 0.01)
        buttons(c, 0.03, [0.26, 0.18, 0.1, 0.02, -0.06, -0.14], col="#C8C8D0", r=0.011, hole=False)
        for sx in (-1, 1):
            c.line([(sx * 0.12, -0.12), (sx * 0.26, -0.13)], mul(NAVY, 0.6), 0.008)          # pocket slits
        folds(c, [[(-0.28, 0.2), (-0.24, -0.3)], [(0.28, 0.2), (0.25, -0.3)]], col=(0, 0, 0, 55))

    body_parts(f"{P}court", NAVY, front, lambda c, w: c.line([(0.0, 0.0), (0.0, -0.37)], mul(NAVY, 0.6), 0.008),
               None, lambda c, w: sleeve_cuff(c, w, NAVY, cuff="#1A2238"), seed=741)
    trousers(f"{P}court", "#3A3C44", seed=742)


def locals_():
    """Townsfolk: k = 0 old man (white shirt, striped dark vest, red sash), k = 1 woman (flowered long dress),
    k = 2 boy (brown jacket, knee breeches), k = 3 builder (blue work shirt, rolled sleeves, braces), k = 4
    Istanbul merchant (cream shirt, dark waistcoat with a watch chain)."""
    def l0_front(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx("#EDE6D6"))
        for sx in (-1, 1):                                                                 # the striped vest
            x0 = sx * 0.07
            c.rect(x0, 0.32, sx * 0.37, -0.37, hx("#3A3A50"))
            x = 0.09
            while x < 0.37:
                c.line([(sx * x, 0.32), (sx * x, -0.37)], hx("#5A5A78"), 0.01)
                x += 0.05
        buttons(c, 0.0, [0.22, 0.12, 0.02], col="#C8C0A8", r=0.012, hole=False)
        c.rect(-0.37, -0.12, 0.37, -0.26, hx("#B8302A"))                                    # red sash
        for z in (-0.16, -0.21):
            c.line([(-0.37, z), (0.37, z + 0.01)], hx("#8A2420"), 0.008)

    def l0_back(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx("#3A3A50"))
        c.rect(-0.37, -0.12, 0.37, -0.26, hx("#B8302A"))

    body_parts(f"{P}loc0", "#3A3A50", l0_front, l0_back, lambda c, w: c.rect(-w / 2, -0.12, w / 2, -0.26,
                                                                              hx("#B8302A")),
               lambda c, w: sleeve_cuff(c, w, "#EDE6D6"), seed=751)
    trousers(f"{P}loc0", "#2E2A30", shoe="#5A3A22", baggy=True, seed=752)

    def flowers(c, w, h=0.74, seed=1):
        r = random.Random(seed)
        for _ in range(int(55 * w)):
            x, z = r.uniform(-w / 2, w / 2), r.uniform(-h / 2, h / 2)
            col = r.choice(["#F2D04A", "#F2F0E6", "#E85A6A"])
            for a in range(5):
                c.ell(x + 0.012 * np.cos(a * 1.26), z + 0.012 * np.sin(a * 1.26), 0.007, 0.007, hx(col))
            c.ell(x, z, 0.005, 0.005, hx("#8A3A20"))

    body_parts(f"{P}loc1", "#2E6A8A", lambda c, w: (flowers(c, w, seed=761),
                                                     c.rect(-0.37, -0.15, 0.37, -0.22, hx("#B8302A"))),
               lambda c, w: flowers(c, w, seed=762), lambda c, w: flowers(c, w, seed=763),
               lambda c, w: flowers(c, w, seed=764), seed=765)
    c = BC(0.36, 0.62, 420, hx("#2E6A8A"))
    flowers(c, 0.36, 0.62, seed=766)
    c.rect(-0.18, -0.27, 0.18, -0.31, hx("#5A3A22"))
    finish(c, 5, 767)
    c.save(f"{P}loc1_leg.png")
    c = BC(2.0, 0.7, 1024, hx("#2E6A8A"))                                                   # the long skirt
    flowers(c, 2.0, 0.7, seed=768)
    c.rect(-1.0, -0.3, 1.0, -0.35, hx("#B8302A"))
    finish(c, 5, 769, sides=False)
    c.save(f"{P}loc1_skirt.png")

    def l2_front(c, w):
        c.poly([(-0.1, 0.37), (0.0, 0.25), (0.1, 0.37)], hx("#E8E2D2"))
        buttons(c, 0.04, [0.2, 0.06, -0.08], col="#3A2A1A", r=0.016)
        for sx in (-1, 1):
            c.rect(sx * 0.12, -0.12, sx * 0.3, -0.3, mul("#7A5A3A", 0.9), r=0.02)
        folds(c, [[(-0.26, 0.2), (-0.22, -0.2)]], col=(0, 0, 0, 50))

    body_parts(f"{P}loc2", "#7A5A3A", l2_front, None, None, lambda c, w: sleeve_cuff(c, w, "#7A5A3A"), seed=771)
    trousers(f"{P}loc2", "#5A5048", shoe="#3A2A1A", short=-0.02, seed=772)

    def l3_front(c, w):
        c.poly([(-0.1, 0.37), (0.0, 0.27), (0.1, 0.37)], hx("#F2E6D0"))
        buttons(c, 0.0, [0.22, 0.1, -0.02], col="#E8E2D2", r=0.012)
        for sx in (-1, 1):
            c.rect(sx * 0.16, 0.37, sx * 0.22, -0.37, hx("#4A3A2A"))                       # braces
            c.rect(sx * 0.13, 0.22, sx * 0.25, 0.1, mul("#3A6A9A", 0.9), r=0.01)
        folds(c, [[(-0.28, 0.1), (-0.25, -0.3)], [(0.28, 0.12), (0.26, -0.3)]], col=(0, 0, 0, 50))

    def l3_back(c, w):
        c.line([(-0.18, 0.37), (0.0, 0.1), (0.18, 0.37)], hx("#4A3A2A"), 0.05, joint=None)
        c.rect(-0.03, 0.12, 0.03, -0.37, hx("#4A3A2A"))

    def l3_sleeve(c, w):
        c.rect(-w / 2, -0.12, w / 2, -0.37, hx("#D8A07A"))                                   # rolled-up sleeves
        c.rect(-w / 2, -0.1, w / 2, -0.16, mul("#3A6A9A", 0.85))

    body_parts(f"{P}loc3", "#3A6A9A", l3_front, l3_back, None, l3_sleeve, seed=781)
    trousers(f"{P}loc3", "#6A5038", shoe="#3A2A1A", seed=782)

    def l4_front(c, w):
        c.rect(-0.37, 0.37, 0.37, -0.37, hx("#EDE4CC"))
        for sx in (-1, 1):
            c.rect(sx * 0.06, 0.3, sx * 0.37, -0.37, hx("#4A3A30"))
        buttons(c, 0.1, [0.18, 0.06, -0.06, -0.18], col="#C8A050", r=0.012, hole=False)
        c.line([(0.1, -0.02), (0.2, -0.08), (0.28, -0.04)], hx(BRASS), 0.008)              # watch chain

    body_parts(f"{P}loc4", "#4A3A30", l4_front, None, None, lambda c, w: sleeve_cuff(c, w, "#EDE4CC"), seed=791)
    trousers(f"{P}loc4", "#3A3640", shoe="#2A1E14", seed=792)


# =============================================================================== faces
_BROW = [BLK]
_EYE = [None]


def _brow(c, x, z, ang, w=0.1, t=0.026):
    """faces.brow with a colour of our own (Atatürk's eyebrows are light brown, the sultan's grey)."""
    dx, dz = np.cos(np.radians(ang)) * w / 2, np.sin(np.radians(ang)) * w / 2
    c.line([(x - dx, z - dz), (x + dx, z + dz)], _BROW[0], t * 1.1)


_EYE_OPEN = F.eye_open


def _blue_eye(c, x, z, k=1.0, look=(0, 0)):
    """Atatürk's blue eyes: a dark-blue oval with a lighter blue iris, a black pupil and the white glint."""
    c.ell(x, z, 0.038 * k, 0.062 * k, hx("#1A3A6A"))
    c.ell(x + look[0], z - 0.004 * k + look[1], 0.03 * k, 0.05 * k, hx(_EYE[0]))
    c.ell(x + look[0], z - 0.004 * k + look[1], 0.014 * k, 0.024 * k, BLK)
    c.ell(x + 0.014 * k + look[0], z + 0.026 * k + look[1], 0.014 * k, 0.017 * k, WHT)
    c.ell(x - 0.012 * k + look[0], z - 0.024 * k + look[1], 0.006 * k, 0.007 * k, (255, 255, 255, 170))


def face_png(name, expr, brow_col="#17151C", stache=None, beard=None, cheeks=None, lashes=False, lips=None,
             eye=None):
    """One face image (0.44 x 0.36 m): expression + painted eyebrows / moustache / beard fringe; eye = iris colour
    (blue eyes) or None (the usual black eyes)."""
    _BROW[0] = hx(brow_col)
    F.brow = _brow
    if eye:
        _EYE[0] = eye
        F.eye_open = _blue_eye
    c = Canvas(FACE_W, FACE_H, 1024)
    if cheeks:
        for sx in (-1, 1):
            c.ell(sx * 0.15, -0.04, 0.045, 0.026, hx(cheeks, 110))
    if beard:                                                     # beard fringe along the jaw, joins the 3D beard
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
    """Atatürk: light brown brows, blue eyes, no moustache, a little warmth on the cheeks. The sultan: grey brows,
    grey moustache and beard fringe. Everyone else: black eyes, varied brows and moustaches."""
    for e in ATA_EXPRS:
        face_png(f"face_{P}ata_{e}.png", e, brow_col="#9A7A4A", cheeks="#E8A088", eye="#4A8AD8")
    for e in SUL_EXPRS:
        face_png(f"face_{P}sul_{e}.png", e, brow_col="#8A8680", stache="#A8A49C", beard="#A8A49C",
                 cheeks="#E8A088")
    for e in GEN_EXPRS:
        face_png(f"face_{P}court0_{e}.png", e, brow_col="#1E1A18", stache="#2A2420", cheeks="#E0907A")
        face_png(f"face_{P}court1_{e}.png", e, brow_col="#6A6660", stache="#7A766E", beard="#7A766E")
        face_png(f"face_{P}sol0_{e}.png", e, brow_col="#6A4426", cheeks="#F0A090")
        face_png(f"face_{P}sol1_{e}.png", e, brow_col="#2A2420", stache="#3A2A1A")
        face_png(f"face_{P}off0_{e}.png", e, brow_col="#2A2420", stache="#2A2018", cheeks="#E0907A")
        face_png(f"face_{P}off1_{e}.png", e, brow_col="#4A3220", cheeks="#E8987E")
        face_png(f"face_{P}loc0_{e}.png", e, brow_col="#C8C4BC", stache="#E2DED6", beard="#E2DED6")
        face_png(f"face_{P}loc1_{e}.png", e, brow_col="#3A2A1A", lashes=True, lips="#B84A5A", cheeks="#F09AA0")
        face_png(f"face_{P}loc2_{e}.png", e, brow_col="#3A2A1A", cheeks="#F0A090")
        face_png(f"face_{P}loc3_{e}.png", e, brow_col="#2A2018", stache="#2A2018")
        face_png(f"face_{P}loc4_{e}.png", e, brow_col="#1E1A18", stache="#1E1A18", cheeks="#E0907A")


# =============================================================================== world
def world():
    sea()
    quay()
    steppe()
    dirt()
    houses()
    mud()
    hall()
    carpet()
    wood_wall()


def sea():
    """The Bosphorus (30 x 30 m tile): deep teal-blue with lighter wave strokes and sparkles (big, no shimmer)."""
    c = BC(30.0, 30.0, 1024, hx("#1E6A9A"))
    r = random.Random(801)
    for _ in range(260):
        x, z = r.uniform(-15, 15), r.uniform(-15, 15)
        L = r.uniform(0.8, 2.4)
        c.line([(x, z), (x + L * 0.5, z + 0.12), (x + L, z)], hx(r.choice(["#3A8ABA", "#5AA6D0", "#16587E"]), 200),
               0.09)
    for _ in range(60):
        x, z = r.uniform(-15, 15), r.uniform(-15, 15)
        c.ell(x, z, 0.12, 0.05, hx("#CFE8F4", 200))
    c.save(f"{P}sea.png")


def quay():
    """Quay paving (8 x 8 m): big grey-beige limestone slabs, dark joints, a few worn spots."""
    c = BC(8.0, 8.0, 1024, hx("#B8AE98"))
    r = random.Random(811)
    z = 4.0
    row = 0
    while z > -4.0:
        h = r.uniform(0.8, 1.2)
        x = -4.0 - (0.5 if row % 2 else 0.0)
        while x < 4.0:
            w = r.uniform(1.0, 1.6)
            c.rect(x + 0.03, z - 0.03, x + w - 0.03, z - h + 0.03, mul("#B8AE98", r.uniform(0.88, 1.08)), r=0.05)
            x += w
        z -= h
        row += 1
    for _ in range(40):
        c.ell(r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(0.1, 0.3), r.uniform(0.05, 0.15), hx("#8A8070", 70))
    c.save(f"{P}quay.png")


def steppe():
    """Dry steppe patch (14 x 14 m, transparent edge): yellow-brown earth, dry grass strokes, small stones."""
    c = Canvas(14.0, 14.0, 1024)
    c.ell(0, 0, 6.8, 6.8, hx("#C8A866", 210))
    r = random.Random(821)
    for _ in range(900):
        x, z = r.uniform(-6.2, 6.2), r.uniform(-6.2, 6.2)
        if x * x + z * z > 38:
            continue
        c.line([(x, z), (x + r.uniform(-0.08, 0.08), z + r.uniform(0.12, 0.3))],
               hx(r.choice(["#D8BC78", "#A8884A", "#B89A58", "#E2CC8A"]), 220), 0.03)
    for _ in range(120):
        x, z = r.uniform(-6, 6), r.uniform(-6, 6)
        if x * x + z * z < 36:
            c.ell(x, z, r.uniform(0.04, 0.1), r.uniform(0.03, 0.07), hx("#8A7A62", 230))
    c.save(f"{P}steppe.png")


def dirt():
    """The dusty road (6 x 14 m): pale brown with cart ruts and hoof prints."""
    c = BC(6.0, 14.0, 768, hx("#B89A6E"))
    r = random.Random(831)
    for x in (-1.0, 1.0):
        c.line([(x, 7.0), (x + 0.1, -7.0)], hx("#9A7E58"), 0.25)
    for _ in range(300):
        x, z = r.uniform(-3, 3), r.uniform(-7, 7)
        c.ell(x, z, r.uniform(0.03, 0.09), r.uniform(0.02, 0.06), hx(r.choice(["#A88A60", "#CAB088", "#8A7050"]),
                                                                       200))
    c.rect(-3.0, 7.0, -2.6, -7.0, hx("#A88A5A", 120))
    c.rect(2.6, 7.0, 3.0, -7.0, hx("#A88A5A", 120))
    c.save(f"{P}dirt.png")


def houses():
    """Istanbul wooden house fronts (4 x 3 m, upper floor): coloured clapboard, two tall windows with white frames
    and wooden lattice shutters, a carved eave line. Four colours."""
    for k, col in enumerate(("#C8784A", "#E2C478", "#8AA8C0", "#A8463A")):
        w, h = 4.0, 3.0
        c = BC(w, h, 768, hx(col))
        z = h / 2
        while z > -h / 2:
            c.line([(-w / 2, z), (w / 2, z)], mul(col, 0.8), 0.025)
            z -= 0.22
        for x in (-0.95, 0.95):
            c.rect(x - 0.48, 0.85, x + 0.48, -0.95, hx("#F2EEE4"))
            c.rect(x - 0.38, 0.75, x + 0.38, -0.85, hx("#3A5A7A"))
            c.line([(x, 0.75), (x, -0.85)], hx("#F2EEE4"), 0.05)
            c.line([(x - 0.38, -0.05), (x + 0.38, -0.05)], hx("#F2EEE4"), 0.05)
            c.rect(x - 0.38, -0.25, x + 0.38, -0.85, hx("#7A5A3A"))                          # lattice shutter
            for j in range(9):
                c.line([(x - 0.38 + j * 0.095, -0.25), (x - 0.38 + j * 0.095, -0.85)], hx("#5A3E24"), 0.012)
        c.rect(-w / 2, h / 2, w / 2, h / 2 - 0.16, hx("#F2EEE4"))                            # carved eave
        for x in np.arange(-1.9, 2.0, 0.2):
            c.ell(x, h / 2 - 0.2, 0.06, 0.05, hx("#F2EEE4"))
        finish(c, 5, 841 + k, sides=False)
        c.save(f"{P}house{k}.png")


def mud():
    """Ankara mud-brick house fronts (5 x 3 m): plastered clay wall (ochre / beige), some bare bricks showing, a
    small window with a wooden frame, a wooden door, a timber beam. Three variants."""
    for k, col in enumerate(("#C8A06E", "#D8BC8A", "#B8885A")):
        w, h = 5.0, 3.0
        c = BC(w, h, 768, hx(col))
        r = random.Random(851 + k)
        for _ in range(5):                                                                 # bare brick patches
            x0, z0 = r.uniform(-2.2, 1.6), r.uniform(-1.2, 1.0)
            for j in range(4):
                for i in range(4):
                    c.rect(x0 + i * 0.16 + (0.08 if j % 2 else 0), z0 - j * 0.09, x0 + i * 0.16 + 0.14 +
                           (0.08 if j % 2 else 0), z0 - j * 0.09 - 0.07, mul(col, 0.8), r=0.01)
        c.rect(-w / 2, 0.55, w / 2, 0.45, hx("#6A4A2E"))                                     # timber beam
        dx = (-1.4, 0.4, 1.2)[k]
        c.rect(dx - 0.45, -0.1, dx + 0.45, -1.5, hx("#6A4428"))                              # door
        c.rect(dx - 0.38, -0.18, dx + 0.38, -1.5, hx("#7A5232"))
        for j in range(4):
            c.line([(dx - 0.38 + j * 0.25, -0.18), (dx - 0.38 + j * 0.25, -1.5)], hx("#5A3A22"), 0.015)
        wx = (1.2, -1.4, -1.0)[k]
        c.rect(wx - 0.42, 0.25, wx + 0.42, -0.5, hx("#6A4A2E"))                              # window
        c.rect(wx - 0.34, 0.17, wx + 0.34, -0.42, hx("#34506A"))
        c.line([(wx, 0.17), (wx, -0.42)], hx("#6A4A2E"), 0.04)
        for _ in range(30):
            c.ell(r.uniform(-2.5, 2.5), r.uniform(-1.5, -1.2), r.uniform(0.1, 0.4), 0.06, hx("#8A6A44", 60))
        finish(c, 6, 855 + k, sides=False, top=1.04, bottom=0.92)
        c.save(f"{P}mud{k}.png")


def hall():
    """The throne hall wall (6 x 4 m): blue-white geometric tiles (stars of lines and diamonds, NO writing, no
    symbols) below, a red band, cream plaster with painted arches above."""
    w, h = 6.0, 4.0
    c = BC(w, h, 1024, hx("#ECE2CC"))
    z0 = 0.4
    c.rect(-w / 2, z0, w / 2, -h / 2, hx("#F2F0EA"))
    t = 0.4
    for i in range(int(w / t) + 1):
        for j in range(int((z0 + h / 2) / t) + 1):
            cx, cz = -w / 2 + t / 2 + i * t, z0 - t / 2 - j * t
            c.poly([(cx, cz + t * 0.42), (cx + t * 0.42, cz), (cx, cz - t * 0.42), (cx - t * 0.42, cz)],
                   hx("#2A5AA8"))
            c.poly([(cx, cz + t * 0.2), (cx + t * 0.2, cz), (cx, cz - t * 0.2), (cx - t * 0.2, cz)], hx("#3AA8B8"))
            c.ell(cx, cz, t * 0.06, t * 0.06, hx("#F2F0EA"))
    c.rect(-w / 2, z0 + 0.14, w / 2, z0, hx("#A8282E"))
    for x in np.arange(-w / 2 + 1.0, w / 2, 2.0):                                          # painted arches
        pts = [(x - 0.7, z0 + 0.3)] + c.arc_pts(x, z0 + 0.9, 0.7, 0.6, 180, 0) + [(x + 0.7, z0 + 0.3)]
        c.line(pts, hx("#C8A050"), 0.06)
    finish(c, 4, 861, sides=False, top=1.03, bottom=0.94)
    c.save(f"{P}hallwall.png")


def carpet():
    """The palace carpet (6 x 4 m): deep red field, dark blue border with a gold zigzag, a large central diamond
    medallion (geometric only)."""
    w, h = 6.0, 4.0
    c = BC(w, h, 1024, hx("#9A1E26"))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#1E2E5A"), width=0.45)
    pts = []
    x, k = -w / 2 + 0.25, 0
    while x < w / 2 - 0.2:
        pts.append((x, h / 2 - 0.22 + (0.08 if k % 2 else -0.08)))
        x += 0.16
        k += 1
    c.line(pts, hx(GOLD), 0.04, joint=None)
    c.line([(px, -pz) for px, pz in pts], hx(GOLD), 0.04, joint=None)
    for s, col in ((1.4, "#1E2E5A"), (1.05, "#D8A838"), (0.7, "#B8282E"), (0.35, "#F2E6C8")):
        c.poly([(0, s * 0.85), (s * 1.2, 0), (0, -s * 0.85), (-s * 1.2, 0)], hx(col))
    r = random.Random(871)
    for _ in range(40):
        x, z = r.uniform(-2.4, 2.4), r.uniform(-1.4, 1.4)
        if abs(x) / 1.7 + abs(z) / 1.2 > 1.05:
            c.poly([(x, z + 0.08), (x + 0.06, z), (x, z - 0.08), (x - 0.06, z)], hx("#D8A838", 200))
    finish(c, 7, 872, sides=False)
    c.save(f"{P}carpet.png")


def wood_wall():
    """Map room wall (4 x 3 m): warm wooden panelling, a lighter rail, darker skirting."""
    w, h = 4.0, 3.0
    c = BC(w, h, 768, hx("#9A6A40"))
    for x in np.arange(-w / 2, w / 2, 0.5):
        c.rect(x + 0.04, h / 2 - 0.9, x + 0.46, -h / 2 + 0.3, mul("#9A6A40", 1.08), r=0.02)
        c.rect(x + 0.04, h / 2 - 0.05, x + 0.46, h / 2 - 0.8, mul("#9A6A40", 1.04), r=0.02)
    c.rect(-w / 2, h / 2 - 0.82, w / 2, h / 2 - 0.9, hx("#C89A62"))
    c.rect(-w / 2, -h / 2 + 0.3, w / 2, -h / 2, hx("#5A3A22"))
    finish(c, 6, 881, sides=False)
    c.save(f"{P}woodwall.png")


# =============================================================================== maps, signs, papers
def signs():
    maps()
    letter()
    town_boards()
    cards()
    small_board(f"{P}sign_hafen", ["HAFEN"], "#2E4A7A", "#F2EEE4", 1.2, 0.36)
    small_board(f"{P}sign_tee", ["TEE"], "#F2E6C4", "#5A2A1A", 0.8, 0.3)
    small_board(f"{P}sign_markt", ["MARKT"], "#7A2A22", "#F2E6C4", 1.0, 0.32)
    small_board(f"{P}sign_bau", ["BAUSTELLE"], "#E8C030", "#1E1E22", 1.4, 0.36)


def _anatolia(c, sx=1.0, sz=1.0, ox=0.0, oz=0.0):
    """A simplified coastline of the peninsula (Asia Minor) in map units: a rough rectangle with a bumpy north
    coast, the narrow strait in the north-west, the south coast; returns the points (no names anywhere)."""
    pts = [(-1.0, 0.38), (-0.86, 0.42), (-0.82, 0.5), (-0.74, 0.47), (-0.6, 0.52), (-0.35, 0.56), (-0.1, 0.6),
           (0.15, 0.62), (0.4, 0.58), (0.62, 0.6), (0.85, 0.55), (1.0, 0.5), (1.0, -0.46), (0.7, -0.42),
           (0.5, -0.5), (0.32, -0.4), (0.12, -0.5), (-0.1, -0.56), (-0.32, -0.52), (-0.52, -0.58),
           (-0.72, -0.5), (-0.86, -0.36), (-0.96, -0.1), (-0.9, 0.06), (-1.0, 0.2)]
    return [(ox + x * sx, oz + z * sz) for x, z in pts]


ISTANBUL_DOT = (-0.8, 0.46)                  # the only dot on the table map (north-west, at the strait)
CENTRE_DOT = (-0.12, 0.08)                   # where the marker goes (no dot, no name before the reveal)


def maps():
    """tk_map_table.png (2.0 x 1.4 m): old parchment, a blue sea, the land in pale ochre with a brown coastline,
    a few faint hill strokes, a compass rose, ONE black dot at the strait (the old capital) and no names.
    tk_map_wall.png (2.4 x 1.6 m): the sultan's wall map, a wider region with more land around the sea.
    tk_map_reich.png: the empire area in translucent red, laid over the wall map (it wipes in on "riesiges Reich")."""
    w, h = 2.0, 1.4
    c = BC(w, h, 1400, hx("#E8D8B0"))
    c.rect(-0.92, 0.62, 0.92, -0.62, hx("#9EC0CE"))
    land = _anatolia(c, 0.78, 0.82, 0.04, 0.0)
    c.poly(land, hx("#E2CC96"))
    c.line(land + [land[0]], hx("#6A4A2A"), 0.012)
    c.poly([(-0.92, 0.62), (-0.92, 0.42), (-0.7, 0.36), (-0.6, 0.48), (-0.5, 0.62)], hx("#E2CC96"))  # Europe tip
    c.line([(-0.92, 0.42), (-0.7, 0.36), (-0.6, 0.48), (-0.5, 0.62)], hx("#6A4A2A"), 0.012)
    r = random.Random(891)
    for _ in range(40):                                                                    # hills
        x, z = r.uniform(-0.6, 0.75), r.uniform(-0.35, 0.4)
        c.line([(x - 0.03, z), (x, z + 0.025), (x + 0.03, z)], hx("#A8885A", 180), 0.006)
    for k in range(8):                                                                     # compass rose
        a = k * np.pi / 4
        L = 0.11 if k % 2 == 0 else 0.06
        c.line([(0.72, -0.48), (0.72 + L * np.sin(a), -0.48 + L * np.cos(a))], hx("#6A4A2A"), 0.008)
    dx, dz = ISTANBUL_DOT
    c.ell(dx * 0.78 + 0.04, dz * 0.82, 0.022, 0.022, hx("#1A1A1E"))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#8A6A40"), width=0.04)
    finish(c, 6, 892, sides=False, top=1.0, bottom=0.95)
    c.save(f"{P}map_table.png")

    w, h = 2.4, 1.6
    c = BC(w, h, 1400, hx("#E8D8B0"))
    c.rect(-1.12, 0.72, 1.12, -0.72, hx("#9EC0CE"))
    regions = [
        [(-1.12, 0.72), (-1.12, 0.3), (-0.8, 0.25), (-0.6, 0.4), (-0.4, 0.72)],
        [(-0.3, 0.72), (-0.2, 0.5), (0.1, 0.55), (0.5, 0.5), (1.12, 0.6), (1.12, 0.72)],
        _anatolia(c, 0.5, 0.42, 0.05, 0.08),
        [(0.55, 0.0), (1.12, 0.1), (1.12, -0.72), (0.4, -0.72), (0.5, -0.3)],
        [(-1.12, -0.35), (-0.4, -0.45), (0.1, -0.6), (0.3, -0.72), (-1.12, -0.72)],
    ]
    for reg in regions:
        c.poly(reg, hx("#E2CC96"))
        c.line(reg + [reg[0]], hx("#6A4A2A"), 0.012)
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#8A6A40"), width=0.05)
    finish(c, 6, 893, sides=False, top=1.0, bottom=0.95)
    c.save(f"{P}map_wall.png")
    c = Canvas(w, h, 1024)
    for reg in regions[:5]:
        c.poly(reg, hx("#C8302A", 120))
    c.save(f"{P}map_reich.png")


def letter():
    """The letter the messenger brings (0.3 x 0.4 m): cream paper, lines of grey script, a red wax seal (plain)."""
    c = BC(0.3, 0.4, 512, hx("#F2EAD6"))
    r = random.Random(901)
    z = 0.15
    while z > -0.12:
        x = -0.12
        while x < 0.12:
            L = r.uniform(0.02, 0.05)
            c.line([(x, z), (x + L, z + r.uniform(-0.003, 0.003))], hx("#4A4A58"), 0.004)
            x += L + 0.01
        z -= 0.025
    c.ell(0.0, -0.16, 0.028, 0.028, hx("#A8202A"))
    c.save(f"{P}letter.png")


def town_boards():
    """The plain wooden town board of the small town (2.2 x 0.8 m): blank planks (tk_sign_blank) or with a big
    '?' (tk_sign_q); and the reveal board ANKARA (used only by the shots from 'Ihr Name ist Ankara' on)."""
    for name, txt in (("blank", None), ("q", "?"), ("ankara", "ANKARA")):
        w, h = 2.2, 0.8
        c = BC(w, h, 1024, hx("#C89A62"))
        for z in (0.2, -0.05, -0.3):
            c.line([(-w / 2, z), (w / 2, z)], hx("#9A6E40"), 0.012)
        rr = random.Random(911)
        for _ in range(30):
            x, z = rr.uniform(-w / 2, w / 2), rr.uniform(-h / 2, h / 2)
            c.line([(x, z), (x + rr.uniform(0.2, 0.5), z + rr.uniform(-0.01, 0.01))], hx("#B08A58"), 0.006)
        c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=hx("#6A4424"), width=0.05)
        if txt:
            text(c, 0, -0.01, txt, 0.5, hx("#2A1A0E"), maxw=w * 0.86, stroke=0.008, stroke_col=hx("#F2E6C4"))
        finish(c, 5, 912, sides=False)
        c.save(f"{P}sign_{name}.png")


def cards():
    """The end board: a dark green board (2.6 x 1.6 m) and two white cards ISTANBUL / ANKARA (1.1 x 0.5 m)."""
    c = BC(2.6, 1.6, 1024, hx("#2A4A3A"))
    c.rect(-1.3, 0.8, 1.3, -0.8, None, outline=hx("#8A6440"), width=0.08)
    r = random.Random(921)
    for _ in range(40):
        x, z = r.uniform(-1.2, 1.2), r.uniform(-0.7, 0.7)
        c.line([(x, z), (x + r.uniform(0.1, 0.3), z + r.uniform(-0.02, 0.02))], hx("#FFFFFF", 25), 0.01)
    c.save(f"{P}board.png")
    for name, txt, col in (("istanbul", "ISTANBUL", "#C8302A"), ("ankara", "ANKARA", "#2A6AC8")):
        c = BC(1.1, 0.5, 768, hx("#F4F0E6"))
        c.rect(-0.55, 0.25, 0.55, -0.25, None, outline=hx(col), width=0.03)
        text(c, 0, 0, txt, 0.24, hx("#1E1E24"), maxw=0.98)
        c.save(f"{P}card_{name}.png")


def small_board(name, lines, bg, fg, w, h):
    c = BC(w, h, 768, hx(bg))
    c.rect(-w / 2, h / 2, w / 2, -h / 2, None, outline=mul(bg, 0.7), width=0.02)
    n = len(lines)
    sz = h * (0.5 if n == 1 else 0.34)
    for i, t in enumerate(lines):
        z = (n - 1) / 2 * sz * 1.2 - i * sz * 1.2
        text(c, 0, z, t, sz, hx(fg), maxw=w * 0.86)
    c.save(f"{name}.png")


GROUPS = {"outfits": [ataturk, officers, soldiers, sultan, courtiers, locals_], "faces": [faces],
          "world": [world], "signs": [signs]}


if __name__ == "__main__":
    t0 = time.time()
    for g in sys.argv[1:] or list(GROUPS):
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures in", OUT)
