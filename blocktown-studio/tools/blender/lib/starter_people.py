"""Starter characters for the test clip: a kid hero, seeded random extras (adults and kids), and a pet dragon.

    from lib import starter_people as SPP
    hero = SPP.make_hero((x, y, z), rot_z, face="sad")
    folk = SPP.make_extra("Folk3", 3, (x, y, z), rot_z, face="smile")          # same k = same person
    kid = SPP.make_extra("Kid1", 1, (x, y, z), rot_z, kid=True)
    drg = SPP.pet_dragon("Drg1", (x, y, z), rot_z, color="#E84A5F")

Textures: tools/textures/make_textures_starter.py (st_*.png, face_sthero_*, face_stman_*, face_stwoman_*,
face_stkid_*). This is the LEVEL to match, not a cast to reuse: every real video gets its own hero look (from the
studio's style bible), its own extras and outfits drawn in a new make_textures_<world>.py.
"""
import math
import random

from .core import box, cone, cylinder, empty, sphere, mat, key, key_visible, linear, smooth
from .props import backpack, cyclic
from .rig import (body, face, nearest, bumpy, hair_spiky, hair_messy, hair_curly, hair_long, hair_flat, short_hair,
                  bun, hair_band, glasses, beard, stache3d, earrings, tee_collar, shirt_collar, hoodie_details, belt,
                  watch, skirt, shoes, cap, hexcol_mul, WHITE)

D = math.radians
P = "st_"
# expressions drawn by tools/textures/faces.py (EXPRESSIONS): keep both lists identical
FACE_EXPRS = ["neutral", "smile", "excited", "shock", "sad", "scared", "determined", "laugh", "angry", "closed",
              "curious", "proud", "talk", "worried", "deadpan", "smirk", "suspicious"]
SKINS = ["#F7CFAE", "#F2C49A", "#E8B48A", "#C68B5E", "#8D5A3B", "#6B4226"]
HAIRS = ["#2A1A10", "#5A3420", "#B0522A", "#E8C870", "#141414", "#8A8F98"]
SHOE_COLS = ["#FFFFFF", "#E84A5F", "#2B2B30", "#3FA9F5", "#FFD23F", "#6B4423"]
# adult outfits (texture name, top colour, female?) in an order that alternates men and women
ADULT = [("polo", "#2E4A7A", False), ("dress", "#F6D35A", True), ("flannel", "#C8322E", False),
         ("cardigan", "#B39DDB", True), ("stripes", "#F4F2EC", False), ("blouse", "#E85A8A", True),
         ("track", "#2E8A4A", False), ("hawaii", "#F2783A", False)]
SHORT_SLEEVES = ("polo", "stripes", "hawaii", "dress", "blouse")
KIDS = [("kstar", "#E84A5F"), ("kstripe", "#FFD23F"), ("kdino", "#5CB88A"), ("kdots", "#7AB8F0")]
LEGS = ["jeans", "darkjeans", "khaki", "black", "navy"]
LEG_TOP = {"jeans": "#3A5A8C", "darkjeans": "#2A3550", "khaki": "#C8B48A", "black": "#24252B", "navy": "#2A3A5C",
           "trackleg": "#2E8A4A", "hero": "#3A3F4A"}


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


# =============================================================================== the hero
HERO_TEAL = "#1FA39A"


def make_hero(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Hero", bag=False):
    """The starter hero (about 9): teal hoodie with a sun badge (hood down, white drawstrings, ribbed cuffs and
    hem, kangaroo pocket), charcoal cargo pants, big dark curls, freckles, yellow sneakers; optional backpack."""
    ch = body(name, 0.82, "#D9A07A", _torso("hero"), arm=f"{P}hero_sleeve.png", leg=f"{P}hero_leg.png",
              top=HERO_TEAL, pants_top="#3A3F4A", faces=("sthero", FACE_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    S = ch.s
    dark = mat("#137A73", rough=0.75)
    box(f"{name}_hood", (0.6 * S, 0.18 * S, 0.24 * S), (0, 0.21 * S, 0.76 * S), dark, ch.hips, bevel=0.07 * S,
        coll=coll)                                                   # hood down, resting on the back
    box(f"{name}_hoodrim", (0.5 * S, 0.12 * S, 0.08 * S), (0, 0.04 * S, 0.77 * S), dark, ch.hips, bevel=0.03 * S,
        coll=coll)
    for sx in (-1, 1):                                               # drawstrings with white tips
        box(f"{name}_string{sx}", (0.028 * S, 0.028 * S, 0.24 * S), (sx * 0.08 * S, -0.198 * S, 0.6 * S), mat(WHITE),
            ch.hips, bevel=0, coll=coll)
        box(f"{name}_stringtip{sx}", (0.04 * S, 0.04 * S, 0.055 * S), (sx * 0.08 * S, -0.2 * S, 0.465 * S),
            mat("#C8CCD4"), ch.hips, bevel=0, coll=coll)
    hoodie_details(ch, HERO_TEAL, pocket=False)                      # the pocket is painted on the texture
    for side, sx in (("L", 1), ("R", -1)):                           # cargo pockets on the legs
        box(f"{name}_cargo{side}", (0.03 * S, 0.2 * S, 0.17 * S), (sx * 0.19 * S, 0, -0.32 * S),
            mat("#4A505C", rough=0.7), ch.limbs["leg" + side], bevel=0.01 * S, coll=coll)
    hair_curly(ch, "#2A1A12", seed=17, big=1.05, n=42)
    shoes(ch, upper="#FFD23F", sole="#F4F4F4", lace="#FFFFFF", toe="#F4F4F4")
    if bag:
        b = backpack(f"{name}_bag", (0, 0.3 * S, 0.12 * S), D(180), col="#E84A5F", parent=ch.hips, coll=coll,
                     s=0.9 * S)
        ch.bag = b
    return _start(ch, face)


# =============================================================================== extras
def make_extra(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", kid=False):
    """A townsperson, fully determined by k (same k = same person in every shot): outfit, skin, hair, glasses,
    beard, earrings, watch, cap, shoes. Adults cycle men / women; kid=True gives a child (scale 0.74-0.84).
    Faces: stman / stwoman / stkid sets (all FACE_EXPRS)."""
    r = random.Random(k * 13 + 5 + (1000 if kid else 0))
    skin = SKINS[r.randrange(len(SKINS))]
    hc = HAIRS[r.randrange(len(HAIRS))]
    if kid:
        nm, top = KIDS[k % len(KIDS)]
        girl = k % 2 == 1
        lg = r.choice(["jeans", "khaki", "navy", "trackleg"])
        ch = body(name, r.uniform(0.74, 0.84), skin, _torso(nm), arm=None, leg=f"{P}{lg}_leg.png", top=top,
                  pants_top=LEG_TOP[lg], short_sleeve=f"{P}{nm}_sleeve.png", faces=("stkid", FACE_EXPRS),
                  default="neutral", loc=loc, rot_z=rot_z, coll=coll)
        tee_collar(ch, hexcol_mul(top, 0.8))
        if girl:
            hair_long(ch, hc, seed=k, length=r.uniform(0.15, 0.35), braid=r.random() < 0.4)
        else:
            [hair_spiky, hair_messy, hair_curly][r.randrange(3)](ch, hc, seed=k)
        shoes(ch, upper=r.choice(SHOE_COLS), sole="#F4F5FA", lace="#FFFFFF", toe="#F4F5FA")
        return _start(ch, face)
    nm, top, fem = ADULT[k % len(ADULT)]
    lg = "trackleg" if nm == "track" else r.choice(LEGS)
    short = nm in SHORT_SLEEVES
    dress = nm == "dress"
    ch = body(name, r.uniform(1.02, 1.14), skin, _torso(nm), arm=None if short else f"{P}{nm}_sleeve.png",
              leg=None if dress else f"{P}{lg}_leg.png", top=top, pants_top=LEG_TOP.get(lg, "#333333"),
              short_sleeve=f"{P}{nm}_sleeve.png" if short else None,
              faces=("stwoman" if fem else "stman", FACE_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    S = ch.s
    if dress:                                                        # bare legs + a flared skirt
        O = {o.name: o for o in ch.root.children_recursive}
        for side in ("L", "R"):
            O[f"{name}_leg{side}"].data.materials[0] = mat(skin, rough=0.45)
        skirt(ch, mat(top, rough=0.6, noise=0.05), r_top=0.42, r_bot=0.56, depth=0.55)
    if nm in ("polo", "stripes"):
        tee_collar(ch, hexcol_mul(top, 0.8)) if nm == "stripes" else shirt_collar(ch, hexcol_mul(top, 1.2))
    if nm in ("flannel", "hawaii"):
        shirt_collar(ch, hexcol_mul(top, 0.85), open_=True)
    if not fem and lg in ("khaki", "jeans", "darkjeans"):
        belt(ch, r.choice(["#3A2A1E", "#1C1C22"]))
    if fem:
        style = r.randrange(3)
        if style == 0:
            hair_long(ch, hc, seed=k, length=r.uniform(0.25, 0.5))
        elif style == 1:
            bun(ch, hc)
        else:
            hair_long(ch, hc, seed=k, length=0.3)
            hair_band(ch, r.choice(["#FFD23F", "#E84A5F", "#3FA9F5"]))
        earrings(ch, r.choice(["#F2C14E", "#FFFFFF"]))
    else:
        style = r.randrange(5)
        if style == 0:
            short_hair(ch, hc)
        elif style == 1:
            hair_flat(ch, hc, h=0.14)
        elif style == 2:
            hair_spiky(ch, hc, seed=k, n=10)
        elif style == 3:
            hair_curly(ch, hc, seed=k, n=26)
        else:                                                        # bald + shiny scalp, often a beard
            box(f"{name}_scalp", (0.585 * S, 0.505 * S, 0.06 * S), (0, 0, 0.5 * S), mat(skin, rough=0.2, spec=0.8),
                ch.neck, bevel=0.03 * S, coll=coll)
        if style == 4 or r.random() < 0.2:
            beard(ch, hexcol_mul(hc, 0.9))
        elif r.random() < 0.25:
            stache3d(ch, hc, w=0.18)
        if style in (0, 1) and r.random() < 0.3:
            cap(ch, r.choice(["#2E4A7A", "#C8322E", "#2E8A4A"]), backwards=False)
    if r.random() < 0.25:
        glasses(ch)
    if r.random() < 0.5:
        watch(ch, "L")
    shoes(ch, upper=r.choice(SHOE_COLS), sole=r.choice(["#F4F5FA", "#2B2B30"]), lace="#FFFFFF")
    return _start(ch, face)


def crowd(prefix, specs, coll=None, face="smile", kid_every=0):
    """Several extras at once: specs = [(k, loc, rot_z), ...]; every kid_every-th one is a kid (0 = none)."""
    out = []
    for j, (k, loc, rz) in enumerate(specs):
        out.append(make_extra(f"{prefix}{j}", k, loc, rz, coll, face=face, kid=bool(kid_every) and j % kid_every == 1))
    return out


# =============================================================================== the pet dragon (story prop)
def pet_dragon(name, loc=(0, 0, 0), rot_z=0.0, coll=None, color="#E84A5F", belly="#FFD9A0", s=1.0, flap=8):
    """A small blocky pet dragon (about 1 m long at s=1), facing -Y: body, belly plates, head with snout, big
    cartoon eyes, horns, back spikes, 3-part tail, 4 legs, two wings that flap in a loop (every `flap` frames).
    Pivots: "<name>_head" (nod / look), "<name>_tail0" (wag). Lift its root to make it fly (dragon_hover)."""
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    m = mat(color, rough=0.45, noise=0.06)
    dk = mat(hexcol_mul(color, 0.7), rough=0.5)
    bm = mat(belly, rough=0.6)
    box(f"{name}_body", (0.42 * s, 0.62 * s, 0.38 * s), (0, 0, 0.42 * s), m, root, bevel=0.12 * s, coll=coll)
    for j in range(3):                                               # belly plates
        box(f"{name}_belly{j}", (0.3 * s, 0.02 * s, 0.08 * s), (0, -0.315 * s, (0.32 + j * 0.1) * s), bm, root,
            bevel=0.02 * s, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_leg{sx}{sy}", (0.12 * s, 0.14 * s, 0.24 * s), (sx * 0.16 * s, sy * 0.2 * s, 0.12 * s), m,
                root, bevel=0.04 * s, coll=coll)
            for t in (-1, 0, 1):                                     # little white claws
                cone(f"{name}_claw{sx}{sy}{t}", 0.018 * s, 0.05 * s, (sx * 0.16 * s + t * 0.035 * s,
                     sy * 0.2 * s - 0.08 * s, 0.02 * s), mat("#F4F1EA"), root, rot=(D(-90), 0, 0), verts=4,
                     coll=coll)
    hd = empty(f"{name}_head", (0, -0.3 * s, 0.68 * s), root, coll)
    box(f"{name}_skull", (0.36 * s, 0.32 * s, 0.3 * s), (0, -0.05 * s, 0.05 * s), m, hd, bevel=0.1 * s, coll=coll)
    box(f"{name}_snout", (0.26 * s, 0.22 * s, 0.16 * s), (0, -0.25 * s, -0.01 * s), m, hd, bevel=0.06 * s,
        coll=coll)
    for sx in (-1, 1):
        sphere(f"{name}_nostril{sx}", 0.018 * s, (sx * 0.06 * s, -0.36 * s, 0.03 * s), dk, hd, segs=8, coll=coll)
        sphere(f"{name}_eyew{sx}", 0.075 * s, (sx * 0.1 * s, -0.17 * s, 0.12 * s), mat("#FFFFFF", rough=0.3), hd,
               segs=12, coll=coll)
        sphere(f"{name}_eyep{sx}", 0.042 * s, (sx * 0.1 * s, -0.235 * s, 0.13 * s), mat("#17151C", rough=0.1), hd,
               segs=10, coll=coll)
        sphere(f"{name}_eyeg{sx}", 0.014 * s, (sx * 0.1 * s + 0.015 * s, -0.27 * s, 0.15 * s),
               mat("#FFFFFF", emit="#FFFFFF", emit_strength=0.5), hd, segs=6, coll=coll)
        cone(f"{name}_horn{sx}", 0.04 * s, 0.16 * s, (sx * 0.11 * s, 0.05 * s, 0.25 * s), mat("#F4E8C8", rough=0.4),
             hd, rot=(D(-25), D(sx * 15), 0), verts=8, coll=coll)
    for j in range(4):                                               # back spikes
        cone(f"{name}_spike{j}", 0.05 * s, 0.12 * s, (0, (-0.18 + j * 0.13) * s, 0.65 * s), dk, root, verts=4,
             coll=coll)
    tail = empty(f"{name}_tail0", (0, 0.3 * s, 0.4 * s), root, coll)
    par = tail
    for j in range(3):                                               # tail: 3 shrinking segments
        w_ = (0.2 - j * 0.05) * s
        box(f"{name}_tailseg{j}", (w_, 0.24 * s, w_), (0, 0.12 * s, 0), m, par, bevel=0.04 * s, coll=coll)
        if j < 2:
            par = empty(f"{name}_tail{j + 1}", (0, 0.22 * s, 0.02 * s), par, coll)
    cone(f"{name}_tailtip", 0.08 * s, 0.14 * s, (0, 0.3 * s, 0), dk, par, rot=(D(-90), 0, 0), verts=4, coll=coll)
    for sx in (-1, 1):                                               # wings on pivots, flapping
        wp = empty(f"{name}_wing{sx}", (sx * 0.2 * s, 0.02 * s, 0.58 * s), root, coll)
        box(f"{name}_wingbone{sx}", (0.42 * s, 0.05 * s, 0.05 * s), (sx * 0.21 * s, 0, 0.06 * s), dk, wp,
            bevel=0.015 * s, coll=coll)
        for j in range(3):
            box(f"{name}_wingm{sx}{j}", (0.12 * s, 0.02 * s, 0.26 * s - j * 0.05 * s),
                (sx * (0.08 + j * 0.13) * s, 0, -0.06 * s + j * 0.02 * s), mat(hexcol_mul(color, 1.15), rough=0.5),
                wp, bevel=0.01 * s, coll=coll)
        for f, a in ((1, 25), (1 + flap // 2, -30), (1 + flap, 25)):
            key(wp, f, rot=(0, D(-a * sx), 0))
        cyclic(wp)
    for f in range(1, 241, 10):                                      # tail wag
        key(tail, f, rot=(0, 0, D(18 if (f // 10) % 2 else -18)))
    return root


def dragon_hover(drg, f0, f1, base, amp=0.12, period=16):
    """The dragon hovers at base (world position), bobbing up and down."""
    f, k = f0, 0
    while f <= f1 + 30:
        key(drg, f, loc=(base[0], base[1], base[2] + (amp if k % 2 else 0.0)))
        k += 1
        f += period // 2
    smooth(drg)
