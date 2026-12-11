"""Characters of the ÖTZI world: ÖTZI (the hero, a Copper-Age man of about 45: brown shoulder-length hair and a
full beard, a bearskin cap, a coat of light and dark goat-fur strips, a grass cape over the shoulders, leather
leggings, fur shoes stuffed with grass, the copper axe with its yew handle, the bow and the quiver), the hikers
of 1991 HELMUT and ERIKA (colour-block windbreaker / magenta fleece, knee breeches, red socks, rucksacks, her
camera, his ice axe), the mountain POLICE of 1991 (k = 0 officer with a peaked cap, k = 1 helicopter pilot with a
white helmet, visor up), the RESEARCHERS in lab coats (k = 0 woman, k = 1 man with a grey beard), the DOCTORS of
2001 in scrubs (k = 0 woman, k = 1 man) and the SHADOW archer (a dark figure without a face, seen from far away).

    from lib import oetzi_people as OP
    oe = OP.make_oetzi((x, y, z), rot_z, face="alert")       # ch.axe (in his belt), ch.bow / ch.quiver
    OP.act(oe, 1, n, seed=3, changes=[(12, "scared")])       # alive + face changes + blinks that respect them
    h = OP.make_helmut(...)   e = OP.make_erika(...)   p = OP.make_police("P0", 0, ...)
    r = OP.make_researcher("R0", 0, ...)   d = OP.make_doctor("D1", 1, ...)   s = OP.make_shadow(...)
    OP.shrug(ch, f)   OP.ponder(ch, f)   OP.shiver(ch, f0, f1)   OP.stumble(ch, f)   OP.present(ch, f, "L")
    props: copper_axe, bow, magnifier, notepad, newspaper, bouquet, photo_camera, ice_axe

Textures: tools/textures/make_textures_oetzi.py (oz_oetzi_*, oz_helmut_*, oz_erika_*, oz_pol_*, oz_lab_*,
oz_scrub_*, oz_shadow_*, face_oz_*). Every hat is parented to the neck: it never floats. No hand ever covers a
face: pondering is arms crossed and a tilted head, never a hand at the chin.
"""
import math
import random

from . import core as _core
from . import kit as K
from .core import box, cylinder, empty, sphere, mat, key, smooth, key_visible
from .rig import body, nearest, short_hair, shoes, hold, frustum, hair_long, bumpy, hexcol_mul, glasses, bun
from .tex import decal

D = math.radians
P = "oz_"
# expressions drawn by make_textures_oetzi.py: keep the lists identical
OETZI_EXPRS = ["neutral", "alert", "scared", "determined", "closed", "smile", "shock", "worried", "talk", "puzzled"]
HIKER_EXPRS = ["neutral", "smile", "shock", "scared", "worried", "talk", "closed", "curious", "puzzled", "laugh",
               "excited"]
POL_EXPRS = ["neutral", "talk", "closed", "suspicious", "shock", "curious", "worried", "smile", "puzzled"]
RES_EXPRS = ["neutral", "curious", "shock", "excited", "talk", "closed", "smile", "puzzled", "worried",
             "determined"]
HAIR = "#5A3A22"
FUR_D, FUR_L = "#5A3A22", "#B08A5E"
STRAW = "#C8B060"


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


BLINKABLE = ("neutral", "smile", "worried", "determined", "talk", "curious", "puzzled", "alert", "scared",
             "suspicious")


def act(ch, f0, f1, seed=5, look=True, changes=(), blink=True, idle=True):
    """Never frozen (kit.alive: breathing, weight shifts, glances) + face changes [(frame, expr), ...] + blinks
    that never undo a face change. idle=False for a character whose hips are animated otherwise (sitting,
    crouching, stumbling): no breathing / weight-shift keys on the hips then (groenland_people.act)."""
    K.alive([ch], f0, f1, seed=seed, look=look, blink=False, idle=idle)
    tl = [(0, getattr(ch, "_face0", ch.current_face))] + sorted((max(1, f), nearest(ch, e)) for f, e in changes)
    for f, e in tl[1:]:
        ch.set_face(f, e)
    if not blink or "closed" not in ch.faces:
        return ch
    r = random.Random(seed * 7 + 1)
    f = f0 + r.randint(8, 26)
    while f < f1 - 4:
        cur = [e for fr, e in tl if fr <= f][-1]
        nxt = min([fr for fr, e in tl if fr > f] + [10 ** 6])
        if cur in BLINKABLE and f + 4 < nxt:
            ch.set_face(f, "closed")
            ch.set_face(f + 3, cur)
        f += r.randint(40, 75)
    return ch


def seated(ch, f0, f1, seat_h):
    """Keeps a sitting / crouching character down for the whole shot (kit.alive keys the hips at standing height
    every 24 frames): re-keys the same frames at seat height (blitz_people.seated)."""
    S = ch.s
    f, up = f0, True
    while f < f1:
        key(ch.hips, f, loc=(0, 0, seat_h + 0.02 * S + (0.008 * S if up else 0.0)))
        ch.pose(f, legL=(-90, 0, 0), legR=(-90, 0, 0))
        up = not up
        f += 24
    return ch


# =============================================================================== hair, beard, hats, clothes in relief
def full_beard(ch, col, big=True):
    """Beard UNDER the mouth (the painted mouth stays visible): chin block, tufts, sideburns (groenland)."""
    S = ch.s
    m = mat(col, rough=0.75, noise=0.12)
    w = 0.6 if big else 0.5
    b = box(f"{ch.name}_beard", (w * S, 0.3 * S, (0.3 if big else 0.22) * S),
            (0, -0.12 * S, (-0.02 if big else 0.03) * S), m, ch.neck, bevel=0.1 * S, coll=ch.coll)
    bumpy(b, 0.025 * S, 0.08)
    r = random.Random(sum(map(ord, ch.name)))
    for k in range(8 if big else 5):
        sphere(f"{ch.name}_beardtuft{k}", r.uniform(0.07, 0.1) * S,
               (r.uniform(-w / 2.4, w / 2.4) * S, -0.22 * S, r.uniform(-0.1 if big else -0.05, 0.03) * S), m,
               ch.neck, segs=10, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_sideburn{sx}", (0.06 * S, 0.24 * S, 0.3 * S), (sx * 0.295 * S, -0.03 * S, 0.24 * S), m,
            ch.neck, bevel=0.02 * S, coll=ch.coll)


def fur_cap(ch, col="#4A3020"):
    """Ötzi's bearskin cap: a round fur cap with a brim of fur, two chin straps (parented to the neck)."""
    S = ch.s
    hat = empty(f"{ch.name}_hat", (0, 0.01 * S, 0.5 * S), ch.neck, ch.coll)
    m = mat(col, rough=0.95, noise=0.3)
    frustum(f"{ch.name}_hatb", 0.35 * S, 0.31 * S, 0.16 * S, (0, 0, 0.05 * S), m, hat, verts=16, coll=ch.coll)
    s = sphere(f"{ch.name}_hatt", 0.31 * S, (0, 0, 0.12 * S), m, hat, segs=14, coll=ch.coll)
    s.scale = (1.0, 0.94, 0.62)
    bumpy(s, 0.02 * S, 0.06)
    rim = cylinder(f"{ch.name}_hatrim", 0.36 * S, 0.07 * S, (0, 0, -0.01 * S), mat(hexcol_mul(col, 1.25), rough=0.95,
                                                                                    noise=0.3),
                   hat, verts=18, coll=ch.coll)
    bumpy(rim, 0.015 * S, 0.05)
    for sx in (-1, 1):
        box(f"{ch.name}_strap{sx}", (0.03 * S, 0.05 * S, 0.34 * S), (sx * 0.31 * S, 0.02 * S, -0.2 * S),
            mat("#3A2414", rough=0.8), hat, bevel=0.005 * S, coll=ch.coll)
    ch.hat = hat
    return hat


def grass_cape(ch):
    """The grass cape: woven straw over the shoulders (a collar below the face) and down the back to the hips,
    with a fringe of loose straw."""
    S = ch.s
    m = mat(STRAW, rough=0.95, noise=0.25)
    md = mat("#A8903E", rough=0.95, noise=0.25)
    c = box(f"{ch.name}_cape", (0.9 * S, 0.08 * S, 0.78 * S), (0, 0.24 * S, 0.36 * S), m, ch.hips,
            rot=(D(-3), 0, 0), bevel=0.03 * S, coll=ch.coll)
    bumpy(c, 0.02 * S, 0.05)
    col_ = box(f"{ch.name}_capecol", (0.9 * S, 0.46 * S, 0.1 * S), (0, 0.04 * S, 0.76 * S), m, ch.hips,
               bevel=0.04 * S, coll=ch.coll)
    bumpy(col_, 0.02 * S, 0.06)
    for k in range(9):
        x = (-0.4 + k * 0.1) * S
        box(f"{ch.name}_fringe{k}", (0.06 * S, 0.06 * S, 0.22 * S), (x, 0.26 * S, -0.1 * S), md if k % 2 else m,
            ch.hips, rot=(D(-4), D((k % 3 - 1) * 5), 0), bevel=0.01 * S, coll=ch.coll)


def quiver(ch):
    """The quiver on the back (fur-trimmed leather), three arrow ends sticking out above the right shoulder,
    behind the head."""
    S = ch.s
    q = empty(f"{ch.name}_quiver", (-0.16 * S, 0.33 * S, 0.42 * S), ch.hips, ch.coll)
    q.rotation_euler = (0, D(-22), 0)
    cylinder(f"{ch.name}_quiverb", 0.09 * S, 0.84 * S, (0, 0, 0), mat("#6A4426", rough=0.8, noise=0.15), q, verts=10,
             coll=ch.coll)
    for k in range(3):
        cylinder(f"{ch.name}_qarrow{k}", 0.012 * S, 0.3 * S, ((k - 1) * 0.04 * S, 0, 0.55 * S),
                 mat("#B08850", rough=0.6), q, verts=5, coll=ch.coll)
        box(f"{ch.name}_qfeather{k}", (0.03 * S, 0.012 * S, 0.1 * S), ((k - 1) * 0.04 * S, 0, 0.7 * S),
            mat("#E8E2D2", rough=0.8), q, bevel=0, coll=ch.coll)
    ch.quiver = q
    return q


def fur_shoes(ch):
    """Bearskin-soled shoes stuffed with grass: dark fur uppers, a few straw strands at the ankle."""
    shoes(ch, upper="#4A3020", sole="#2E1E12", lace="#6A4A2E", toe="#5A3A24", boot=True)
    S = ch.s
    for side in ("L", "R"):
        hp = ch.limbs["leg" + side]
        for k in range(3):
            box(f"{ch.name}_hay{side}{k}", (0.03 * S, 0.03 * S, 0.12 * S), ((-0.1 + k * 0.1) * S, -0.17 * S,
                                                                          -0.5 * S),
                mat(STRAW, rough=0.9), hp, rot=(D(-15), D(10 * (k - 1)), 0), bevel=0, coll=ch.coll)


def peaked_cap(ch, col="#22305A"):
    """Police peaked cap (no badge, a plain band)."""
    S = ch.s
    hat = empty(f"{ch.name}_hat", (0, 0.0, 0.52 * S), ch.neck, ch.coll)
    m = mat(col, rough=0.6)
    box(f"{ch.name}_capt", (0.66 * S, 0.62 * S, 0.12 * S), (0, 0.02 * S, 0.1 * S), m, hat, bevel=0.04 * S, coll=ch.coll)
    box(f"{ch.name}_capband", (0.62 * S, 0.56 * S, 0.1 * S), (0, 0.01 * S, 0.0), mat("#1A1E2A", rough=0.6), hat,
        bevel=0.02 * S, coll=ch.coll)
    box(f"{ch.name}_capvisor", (0.5 * S, 0.2 * S, 0.03 * S), (0, -0.34 * S, -0.02 * S), mat("#14161C", rough=0.3),
        hat, rot=(D(12), 0, 0), bevel=0.01 * S, coll=ch.coll)
    ch.hat = hat
    return hat


def pilot_helmet(ch, col="#E8EAEE"):
    """White flight helmet, the dark visor folded UP above the forehead (the face stays free), ear cups."""
    S = ch.s
    hat = empty(f"{ch.name}_hat", (0, 0.0, 0.0), ch.neck, ch.coll)
    m = mat(col, rough=0.25, spec=0.6)
    box(f"{ch.name}_helm", (0.68 * S, 0.62 * S, 0.3 * S), (0, 0.03 * S, 0.53 * S), m, hat, bevel=0.12 * S,
        coll=ch.coll)
    box(f"{ch.name}_visor", (0.56 * S, 0.12 * S, 0.1 * S), (0, -0.25 * S, 0.62 * S), mat("#1C2230", rough=0.05,
                                                                                         spec=1.0),
        hat, rot=(D(-30), 0, 0), bevel=0.03 * S, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_cup{sx}", (0.08 * S, 0.24 * S, 0.24 * S), (sx * 0.33 * S, 0.02 * S, 0.27 * S), m, hat,
            bevel=0.05 * S, coll=ch.coll)
    box(f"{ch.name}_mic", (0.03 * S, 0.2 * S, 0.03 * S), (0.3 * S, -0.16 * S, 0.17 * S), mat("#2A2C32"), hat,
        rot=(0, 0, D(-25)), bevel=0, coll=ch.coll)
    ch.hat = hat
    return hat


def headband(ch, col="#3AC0B0"):
    S = ch.s
    box(f"{ch.name}_band", (0.66 * S, 0.58 * S, 0.07 * S), (0, 0.01 * S, 0.47 * S), mat(col, rough=0.6), ch.neck,
        bevel=0.02 * S, coll=ch.coll)


def rucksack(ch, col="#C8302A", big=True):
    """A 1990s mountain rucksack on the back (flap, side pockets, a rolled mat on top)."""
    S = ch.s
    r = empty(f"{ch.name}_ruck", (0, 0.34 * S, 0.42 * S), ch.hips, ch.coll)
    m = mat(col, rough=0.6, noise=0.05)
    h = 0.72 if big else 0.55
    box(f"{ch.name}_ruckb", (0.56 * S, 0.3 * S, h * S), (0, 0, 0), m, r, bevel=0.08 * S, coll=ch.coll)
    box(f"{ch.name}_ruckflap", (0.58 * S, 0.32 * S, 0.14 * S), (0, 0.01 * S, h / 2 * S), mat(hexcol_mul(col, 0.8),
                                                                                             rough=0.6),
        r, bevel=0.05 * S, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_ruckp{sx}", (0.08 * S, 0.22 * S, 0.3 * S), (sx * 0.31 * S, 0, -0.12 * S), mat("#2A2E3A"),
            r, bevel=0.03 * S, coll=ch.coll)
    if big:
        cylinder(f"{ch.name}_ruckmat", 0.09 * S, 0.62 * S, (0, 0.04 * S, (h / 2 + 0.16) * S), mat("#3A8AC8",
                                                                                                    rough=0.7),
                 r, rot=(0, D(90), 0), verts=10, coll=ch.coll)
    return r


# =============================================================================== props in hand
def copper_axe(name, coll=None, s=1.0):
    """The copper axe: a yew handle (grip = root, handle along +Z), the knee-shaped head, a shining copper blade
    pointing -Y, bound with leather."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_h", (0.05 * s, 0.05 * s, 0.62 * s), (0, 0, 0.18 * s), mat("#9A6A38", rough=0.6, noise=0.1), root,
        bevel=0.015 * s, coll=coll)
    box(f"{name}_head", (0.08 * s, 0.1 * s, 0.13 * s), (0, -0.02 * s, 0.47 * s), mat("#8A5A2E", rough=0.7), root,
        bevel=0.02 * s, coll=coll)
    box(f"{name}_blade", (0.035 * s, 0.14 * s, 0.1 * s), (0, -0.13 * s, 0.47 * s),
        mat("#C87533", metal=0.9, rough=0.25), root, bevel=0.012 * s, coll=coll)
    box(f"{name}_bind", (0.09 * s, 0.11 * s, 0.04 * s), (0, -0.02 * s, 0.415 * s), mat("#4A2E18", rough=0.8), root,
        bevel=0.01 * s, coll=coll)
    return root


def bow(name, coll=None, dark=False, s=1.0):
    """Ötzi's yew longbow (1.8 m, grip = root, a third from the bottom)."""
    root = empty(name, (0, 0, 0), None, coll)
    m = mat("#2A2C34" if dark else "#B0804A", rough=0.6)
    box(f"{name}_stave", (0.045 * s, 0.045 * s, 1.8 * s), (0, 0, 0.32 * s), m, root, bevel=0.012 * s, coll=coll)
    box(f"{name}_grip", (0.06 * s, 0.06 * s, 0.12 * s), (0, 0, 0), mat("#3A2414" if not dark else "#1E2028"), root,
        bevel=0.01 * s, coll=coll)
    return root


def magnifier(name, coll=None):
    """Magnifying glass (grip = root, the lens up along +Z, facing -Y)."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_h", (0.04, 0.04, 0.16), (0, 0, 0.0), mat("#2A2A30", rough=0.5), root, bevel=0.01, coll=coll)
    r = cylinder(f"{name}_ring", 0.08, 0.02, (0, 0, 0.17), mat("#C8CCD2", metal=0.8, rough=0.2), root,
                 rot=(D(90), 0, 0), verts=18, coll=coll)
    r.name = f"{name}_ring"
    cylinder(f"{name}_glass", 0.072, 0.024, (0, 0, 0.17), mat("#DDEEFF", rough=0.02, alpha=0.25), root,
             rot=(D(90), 0, 0), verts=18, coll=coll)
    return root


def notepad(name, coll=None):
    """A small notepad (grip = root, the page facing -Y)."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.16, 0.02, 0.22), (0, 0, 0.08), mat("#22305A", rough=0.6), root, bevel=0.005, coll=coll)
    box(f"{name}_p", (0.14, 0.01, 0.2), (0, -0.012, 0.08), mat("#F2EEE2", rough=0.8), root, bevel=0, coll=coll)
    return root


def newspaper(name, coll=None, s=0.55):
    """The newspaper of 1991 held open (grip = root at its bottom edge; the front page faces -Y)."""
    root = empty(name, (0, 0, 0), None, coll)
    w, h = 0.7 * s, 0.95 * s
    box(f"{name}_b", (w, 0.01, h), (0, 0, h / 2), mat("#E8E4D8", rough=0.85), root, bevel=0, coll=coll)
    decal(f"{name}_front", f"{P}newspaper.png", (w * 0.98, h * 0.98), (0, -0.008, h / 2), root, coll=coll, rough=0.85)
    return root


def bouquet(name, coll=None):
    """A small bunch of alpine flowers (grip = root): green stems, white edelweiss-like stars, blue and pink."""
    root = empty(name, (0, 0, 0), None, coll)
    r = random.Random(sum(map(ord, name)))
    for k in range(7):
        a = k * 0.9
        tip = (math.cos(a) * 0.05, math.sin(a) * 0.05, 0.22 + r.uniform(0, 0.05))
        box(f"{name}_st{k}", (0.012, 0.012, 0.26), (tip[0] / 2, tip[1] / 2, 0.1), mat("#3E8A3E", rough=0.7), root,
            rot=(0, 0, a), bevel=0, coll=coll)
        sphere(f"{name}_fl{k}", 0.035, tip, mat(["#F2F0E8", "#4A6AD8", "#E86AA8", "#F2F0E8"][k % 4], rough=0.6), root,
               segs=8, coll=coll)
    return root


def photo_camera(name, coll=None):
    """A 1990s compact camera (grip = root; the lens faces -Y), a wrist strap."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.16, 0.06, 0.09), (0, 0, 0.05), mat("#2A2C32", rough=0.4), root, bevel=0.015, coll=coll)
    cylinder(f"{name}_lens", 0.03, 0.04, (0.02, -0.045, 0.05), mat("#14161C", rough=0.1, spec=0.9), root,
             rot=(D(90), 0, 0), verts=14, coll=coll)
    box(f"{name}_flash", (0.04, 0.01, 0.02), (-0.05, -0.032, 0.08), mat("#E8EAEE", rough=0.3), root, bevel=0,
        coll=coll)
    return root


def ice_axe(name, coll=None):
    """Helmut's ice axe (grip = root at the top of the shaft; the shaft points down, the pick on top)."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_shaft", (0.035, 0.035, 0.72), (0, 0, -0.3), mat("#C8302A", rough=0.4), root, bevel=0.01, coll=coll)
    box(f"{name}_head", (0.03, 0.34, 0.05), (0, 0, 0.06), mat("#B8BCC4", metal=0.8, rough=0.3), root, bevel=0.01,
        coll=coll)
    box(f"{name}_spike", (0.02, 0.02, 0.08), (0, 0, -0.7), mat("#B8BCC4", metal=0.8), root, bevel=0, coll=coll)
    return root


# =============================================================================== the characters
def make_oetzi(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Oetzi", cap=True, cape=True,
               quiver_on=True, axe=True, s=1.08):
    """Ötzi: brown shoulder-length hair (no fringe over the eyes) and a full brown beard under the mouth, the
    bearskin cap, the striped fur coat with belt and pouch, the grass cape, the quiver on his back, leather
    leggings, fur shoes. axe=True: the copper axe in his right hand, carried like a hammer (the handle forward,
    the head up, below the face); ch.axe (None without it)."""
    ch = body(name, s, "#E0AC80", _torso("oetzi"), arm=f"{P}oetzi_sleeve.png", leg=f"{P}oetzi_leg.png", top=FUR_D,
              pants_top="#9A6E44", faces=("oz_oetzi", OETZI_EXPRS), default="neutral", loc=loc, rot_z=rot_z,
              coll=coll)
    hair_long(ch, HAIR, seed=2, length=0.18, bangs=False)
    full_beard(ch, HAIR, big=True)
    if cap:
        fur_cap(ch)
    if cape:
        grass_cape(ch)
    if quiver_on:
        quiver(ch)
    fur_shoes(ch)
    ch.axe = None
    if axe:
        ax = copper_axe(f"{name}_axe", coll)
        hold(ch, ax, "R", loc=AXE_GRIP, rot=AXE_ROT)
        ch.axe = ax
    return _start(ch, face)


AXE_GRIP = (0.0, -0.03, -0.8)              # in units of ch.s, on the right shoulder pivot
AXE_ROT = (D(90), D(180), 0.0)             # arm down: the handle points forward, the head and blade up


def make_helmut(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Helmut", pack=True, iceaxe=False):
    """Helmut (about 50): short grey hair, a grey moustache (painted), the teal windbreaker with a purple band,
    brown corduroy knee breeches, red socks, leather boots, a red rucksack; iceaxe=True: the ice axe in his right
    hand (ch.iceaxe)."""
    ch = body(name, 1.06, "#F0C4A0", _torso("helmut"), arm=f"{P}helmut_sleeve.png", leg=f"{P}helmut_leg.png",
              top="#1E8A8E", pants_top="#6A4A30", faces=("oz_helmut", HIKER_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    short_hair(ch, "#8A8680")
    shoes(ch, upper="#6A4428", sole="#2A2A2E", lace="#C83030", toe="#5A3A22", boot=True)
    if pack:
        rucksack(ch, "#C8302A")
    if iceaxe:
        ia = ice_axe(f"{name}_iceaxe", coll)
        hold(ch, ia, "R", loc=(0.0, -0.02, -0.8))
        ch.iceaxe = ia
    return _start(ch, face)


def make_erika(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Erika", pack=True, camera=True):
    """Erika (about 50): brown shoulder-length hair with a turquoise headband, the magenta fleece with a blue
    yoke, navy knee breeches, grey socks, boots, a small blue rucksack; the compact camera hangs at her chest
    (ch.camera; hold() moves it into a hand)."""
    ch = body(name, 1.0, "#F2CCAE", _torso("erika"), arm=f"{P}erika_sleeve.png", leg=f"{P}erika_leg.png",
              top="#D8357A", pants_top="#2A3A6A", faces=("oz_erika", HIKER_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    hair_long(ch, "#7A4A2A", seed=4, length=0.16, bangs=False)
    headband(ch)
    shoes(ch, upper="#6A4428", sole="#2A2A2E", lace="#2E4AA8", toe="#5A3A22", boot=True)
    if pack:
        rucksack(ch, "#2E4AA8", big=False)
    if camera:
        cm = photo_camera(f"{name}_camera", coll)
        cm.parent = ch.hips
        cm.location = (0.08, -0.22, 0.48)
        ch.camera = cm
    return _start(ch, face)


def make_police(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """Mountain police 1991: k = 0 the officer (dark moustache, peaked cap), k = 1 the helicopter pilot (freckles,
    white flight helmet with the visor up). Navy jacket with a reflective band and the plain word POLIZEI."""
    k = k % 2
    ch = body(name, [1.06, 1.02][k], ["#F0C0A0", "#F2CCAE"][k], _torso("pol"), arm=f"{P}pol_sleeve.png",
              leg=f"{P}pol_leg.png", top="#24345A", pants_top="#3A3E48", faces=(["oz_polm", "oz_polp"][k], POL_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    if k == 0:
        short_hair(ch, "#2A2420")
        peaked_cap(ch)
    else:
        short_hair(ch, "#6A4426")
        pilot_helmet(ch)
    shoes(ch, upper="#1E1E22", sole="#121214", lace="#1E1E22", toe="#2A2A2E", boot=True)
    return _start(ch, face)


def make_researcher(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """Researcher 1991 in a lab coat: k = 0 a woman (dark hair in a bun, glasses), k = 1 a man (grey hair, a short
    grey beard, glasses)."""
    k = k % 2
    ch = body(name, [1.0, 1.05][k], ["#F2CCAE", "#EEC4A0"][k], _torso("lab"), arm=f"{P}lab_sleeve.png",
              leg=f"{P}{['labw', 'labm'][k]}_leg.png", top="#E2E8EE", pants_top="#E2E8EE",
              faces=(["oz_resw", "oz_resm"][k], RES_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    if k == 0:
        bun(ch, "#3A2A1A")
    else:
        short_hair(ch, "#8A7A6A")
        full_beard(ch, "#8A7A6A", big=False)
    glasses(ch, "#3A2A22" if k == 0 else "#6A6A72")
    shoes(ch, upper=["#2A2A30", "#4A2E1E"][k], sole="#1A1A1E", lace="#2A2A30", toe=None)
    return _start(ch, face)


def make_doctor(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """Doctor 2001 in teal scrubs and white clogs: k = 0 a woman (red-brown hair in a bun, freckles), k = 1 a man
    (short black hair, a dark moustache)."""
    k = k % 2
    ch = body(name, [1.0, 1.05][k], ["#F2CCAE", "#D8A47C"][k], _torso("scrub"), arm=None,
              leg=f"{P}scrub_leg.png", top="#3A8AA0", pants_top="#3A8AA0", faces=(["oz_docw", "oz_docm"][k], RES_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    S = ch.s
    for side in ("L", "R"):                                          # short sleeves in relief
        box(f"{name}_sleeve{side}", (0.39 * S, 0.395 * S, 0.3 * S), (0, 0, -0.13 * S), mat("#3A8AA0", rough=0.8),
            ch.limbs["arm" + side], bevel=0.04 * S, coll=coll)
    if k == 0:
        bun(ch, "#8A4A22")
    else:
        short_hair(ch, "#1E1A18")
    shoes(ch, upper="#E4E8EA", sole="#B8C0C4", lace="#E4E8EA", toe="#E4E8EA")
    return _start(ch, face)


def make_shadow(loc=(0, 0, 0), rot_z=0.0, coll=None, name="Shadow", bow_in_hand=True):
    """The unknown archer: a dark slate figure (fur strips barely visible), a dark fur cap, a bow, a quiver; NO
    face (a dark head). Only ever seen far away, on a ridge or in the fog."""
    ch = body(name, 1.06, "#2E3038", _torso("shadow"), arm=f"{P}shadow_sleeve.png", leg=f"{P}shadow_leg.png",
              top="#2C2E36", pants_top="#2C2E36", faces=("oz_shadow", ["neutral"]), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    hair_long(ch, "#1E2028", seed=9, length=0.16, bangs=False)
    fur_cap(ch, "#24262E")
    q = quiver(ch)
    for o in q.children_recursive:
        if o.type == "MESH" and o.data.materials:
            o.data.materials[0] = mat("#24262E", rough=0.9)
    shoes(ch, upper="#24262E", sole="#18181E", lace="#24262E", toe="#24262E", boot=True)
    if bow_in_hand:
        b = bow(f"{name}_bow", coll, dark=True)
        hold(ch, b, "L", loc=(0.0, -0.04, -0.78))
        ch.bow = b
    return _start(ch, "neutral")


# =============================================================================== gestures
def shrug(ch, f, hold_=14):
    """Shrug: forearms out, palms up, shoulders up, head tilted (blitz_people)."""
    ch.pose(f - 5, armL=(-10, 0, 5), armR=(-10, 0, -5))
    ch.pose(f, armL=(-48, 0, 48), armR=(-48, 0, -48), neck=(0, 0, 0))
    key(ch.hips, f, loc=(0, 0, 0.74 * ch.s))
    ch.pose(f + hold_, armL=(-46, 0, 46), armR=(-46, 0, -46), neck=(0, 12, 0))
    key(ch.hips, f + hold_, loc=(0, 0, 0.72 * ch.s))


def ponder(ch, f, tilt=10, hold_to=None):
    """Thinking: arms crossed over the chest (well below the face), head tilted, a slow sway."""
    ch.pose(f - 6, armL=(-30, 0, -10), armR=(-30, 0, 10))
    ch.pose(f, armL=(-72, 0, -52), armR=(-76, 0, 52), neck=(4, tilt, 0))
    if hold_to:
        ch.pose(hold_to, armL=(-74, 0, -50), armR=(-74, 0, 50), neck=(2, -tilt * 0.6, 0))


def shiver(ch, f0, f1, seed=2, base=None):
    """Freezing: arms hugging the chest, quick trembling (groenland_people.shiver; base = hips height)."""
    r = random.Random(seed)
    z0 = base if base is not None else 0.72 * ch.s
    ch.pose(f0, armL=(-62, 0, -42), armR=(-62, 0, 42), neck=(10, 0, 0))
    f, k = f0, 0
    while f <= f1 + 30:
        j = 1 if k % 2 else -1
        key(ch.hips, f, loc=(0, 0, z0 + (0.012 * ch.s if k % 2 else 0)), rot=(0, D(2.2 * j), D(1.5 * j)))
        ch.pose(f, armL=(-62 + 4 * j, 0, -42), armR=(-62 - 4 * j, 0, 42), neck=(10, 0, r.uniform(-4, 4)))
        k += 1
        f += 2


def present(ch, f, side="L", hold_to=None):
    """Open-hand gesture towards something (the arm forward and out to the side)."""
    sg = 1 if side == "L" else -1
    ch.pose(f - 6, **{"arm" + side: (-20, 0, sg * 5)})
    ch.pose(f, **{"arm" + side: (-75, 0, sg * 38)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-80, 0, sg * 40)})


def hands_hips(ch, f):
    ch.pose(f, armL=(8, 0, 30), armR=(8, 0, -30))


def stumble(ch, f, n_after=40):
    """A hit in the back: a jolt (shoulders up), then a soft stumble forward (hips pitch forward, a step, arms out
    to catch himself). No fall, no wild move: the shot cuts on the stumble."""
    S = ch.s
    key(ch.hips, f - 1, loc=(0, 0, 0.72 * S), rot=(0, 0, 0))
    key(ch.hips, f + 2, loc=(0, -0.04 * S, 0.74 * S), rot=(D(-6), 0, 0))
    ch.pose(f + 2, armL=(-24, 0, 18), armR=(-24, 0, -18), neck=(-10, 0, 0))
    key(ch.hips, f + 9, loc=(0, -0.16 * S, 0.66 * S), rot=(D(16), 0, D(4)))
    ch.pose(f + 9, armL=(-58, 0, 22), armR=(-52, 0, -26), legL=(-26, 0, 0), legR=(16, 0, 0), neck=(-6, 0, 4))
    key(ch.hips, f + 16, loc=(0, -0.24 * S, 0.62 * S), rot=(D(22), 0, D(6)))
    ch.pose(f + 16, armL=(-66, 0, 26), armR=(-62, 0, -28), legL=(-20, 0, 0), legR=(22, 0, 0), neck=(-12, 0, 6))
    key(ch.hips, f + n_after, loc=(0, -0.3 * S, 0.6 * S), rot=(D(25), 0, D(7)))
    smooth(ch.hips)


def lift_to(ch, obj, side, f0, f1, ax0=-20.0, ax1=-70.0, keep_up=True):
    """Raises the held object from ax0 to ax1 (arm X angle) between f0 and f1; keep_up turns the object so it
    stays upright (the counter-rotation of hold_up)."""
    for f, ax in ((f0, ax0), (f1, ax1)):
        ch.pose(f, **{"arm" + side: (ax, 0, 0)})
        if keep_up:
            key(obj, f, rot=(D(-ax), 0, 0))


def show_item(ch, obj, f, side="R"):
    """Holds an object up at chest height towards the camera (below the face)."""
    ch.pose(f - 6, **{"arm" + side: (-30, 0, 0)})
    ch.pose(f, **{"arm" + side: (-70, 0, 0)})
    key(obj, f - 6, rot=(D(30), 0, 0))
    key(obj, f, rot=(D(70), 0, 0))
