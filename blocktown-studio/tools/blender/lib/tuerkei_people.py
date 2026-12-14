"""Characters of the TÜRKEI 1923 world (videos/07-tuerkei): ATATÜRK (the hero, about 40: light combed-back hair, no
moustache, blue eyes; the grey-green general's tunic of the 1920s with brass buttons and a Sam Browne belt, riding
breeches, tall black boots, the grey fur kalpak), the SULTAN (a long red robe with gold borders, a white turban, a
grey beard), the COURTIERS (k = 0 young with a black moustache and a red fez, k = 1 older with a grey beard),
FOREIGN SOLDIERS of 1919 (k = 0 khaki with a flat steel helmet, k = 1 blue-grey with a round cap: plain, no badges,
no flags, NO weapons), Atatürk's OFFICERS (k = 0 with a peaked cap, k = 1 with a small kalpak), the LOCALS (k = 0
old man with a white beard and a knitted cap, k = 1 woman with a headscarf and a long flowered skirt, k = 2 boy
with a flat cap, k = 3 builder with a cap, k = 4 Istanbul merchant with a red fez), the DONKEY and its cart.

    from lib import tuerkei_people as TP
    at = TP.make_ataturk((x, y, z), rot_z, face="determined")
    TP.act(at, 1, n, seed=3, changes=[(12, "smile")])        # alive + face changes + blinks that respect them
    su = TP.make_sultan(...)     co = TP.make_courtier("Co0", 0, ...)     so = TP.make_soldier("So0", 0, ...)
    of = TP.make_officer("Of0", 1, ...)    lo = TP.make_local("Lo1", 1, ...)
    dk = TP.donkey("Dk", loc, rot_z)       TP.donkey_walk(dk, f0, f1, p0, p1)       ct = TP.cart("Ct", ...)
    gestures: point_at, present, proclaim, hands_back, ponder, shrug, bow, nod_no (head shake), cheer_arm, seated
    props: letter, marker, stone_block, pencil

Textures: tools/textures/make_textures_tuerkei.py (tk_ata_*, tk_sul_*, tk_court_*, tk_sol0..1_*, tk_off0..1_*,
tk_loc0..4_*, face_tk_*). Every hat is parented to the neck: it never floats. No hand ever covers a face. Atatürk is
always dignified: calm, confident gestures (pointing, presenting, looking into the distance with his hands behind
his back), never comic, never hurt.
"""
import math
import random

from . import kit as K
from .core import box, cylinder, empty, sphere, mat, key, linear, key_visible
from .rig import body, nearest, short_hair, shoes, frustum, bumpy, hexcol_mul
from .tex import decal, image_mat

D = math.radians
P = "tk_"
# expressions drawn by make_textures_tuerkei.py: keep the lists identical
ATA_EXPRS = ["neutral", "determined", "smile", "proud", "talk", "closed", "worried", "curious", "laugh"]
SUL_EXPRS = ["neutral", "sad", "worried", "shock", "talk", "closed", "proud", "smile", "curious"]
GEN_EXPRS = ["neutral", "smile", "talk", "closed", "worried", "curious", "shock", "excited", "laugh", "determined",
             "proud"]
ATA_S = 1.1                                  # Atatürk's scale (face centre 1.73 * s above the feet)


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


BLINKABLE = ("neutral", "smile", "worried", "determined", "talk", "curious", "proud", "sad")


def act(ch, f0, f1, seed=5, look=True, changes=(), blink=True, idle=True):
    """Never frozen (kit.alive: breathing, weight shifts, glances) + face changes [(frame, expr), ...] + blinks
    that never undo a face change. idle=False for a character whose hips are animated otherwise (bowing, walking)."""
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
    """Keeps a SITTING character seated for the whole shot (kit.alive keys the hips at standing height every 24
    frames): hips at seat height with a light breath, legs forward. Call it after act(..., idle=False) + K.sit."""
    S = ch.s
    f, up = f0, True
    while f < f1 + 24:
        key(ch.hips, f, loc=(0, 0, seat_h + 0.02 * S + (0.008 * S if up else 0.0)), rot=(0, 0, 0))
        ch.pose(f, legL=(-90, 0, 0), legR=(-90, 0, 0))
        up = not up
        f += 24
    return ch


# =============================================================================== hair, beards, hats
def _neck_hat(ch, nm="hat"):
    S = ch.s
    return empty(f"{ch.name}_{nm}", (0, 0, 0.52 * S), ch.neck, ch.coll)


def full_beard(ch, col, big=True):
    """Beard UNDER the mouth (the painted mouth stays visible): chin block, tufts, sideburns."""
    S = ch.s
    m = mat(col, rough=0.75, noise=0.12)
    w = 0.6 if big else 0.5
    b = box(f"{ch.name}_beard", (w * S, 0.3 * S, (0.3 if big else 0.22) * S),
            (0, -0.12 * S, (-0.02 if big else 0.03) * S), m, ch.neck, bevel=0.1 * S, coll=ch.coll)
    bumpy(b, 0.025 * S, 0.08)
    r = random.Random(sum(map(ord, ch.name)))
    for k in range(7 if big else 4):
        sphere(f"{ch.name}_beardtuft{k}", r.uniform(0.07, 0.1) * S,
               (r.uniform(-w / 2.4, w / 2.4) * S, -0.22 * S, r.uniform(-0.1 if big else -0.05, 0.03) * S), m,
               ch.neck, segs=10, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_sideburn{sx}", (0.06 * S, 0.24 * S, 0.3 * S), (sx * 0.295 * S, -0.03 * S, 0.24 * S), m,
            ch.neck, bevel=0.02 * S, coll=ch.coll)


def combed_hair(ch, col):
    """Light hair combed straight back (visible at the temples and the back of the head below the kalpak)."""
    S = ch.s
    short_hair(ch, col)
    m = mat(hexcol_mul(col, 1.12), rough=0.55, noise=0.06)
    for k in range(3):
        box(f"{ch.name}_comb{k}", (0.5 * S, 0.12 * S, 0.06 * S), (0, (-0.18 + k * 0.17) * S, 0.585 * S), m, ch.neck,
            rot=(D(-6), 0, 0), bevel=0.02 * S, coll=ch.coll)


def kalpak(ch, col="#7A7670", top="#5A5E4A", h=0.36):
    """The kalpak: a tall cylinder of grey astrakhan fur (curly, bumpy) with a cloth top, on the neck."""
    S = ch.s
    g = _neck_hat(ch)
    m = mat(col, rough=0.95, noise=0.35, pscale=0.4)
    c = cylinder(f"{ch.name}_kalpak", 0.31 * S, h * S, (0, 0.01 * S, (h / 2 + 0.0) * S), m, g, verts=20,
                 coll=ch.coll)
    bumpy(c, 0.018 * S, 0.05)
    cylinder(f"{ch.name}_kalpak_top", 0.27 * S, 0.03 * S, (0, 0.01 * S, (h + 0.0) * S), mat(top, rough=0.7), g,
             verts=20, coll=ch.coll)
    r = random.Random(sum(map(ord, ch.name)) + 3)
    for k in range(10):                                            # a few curls on the rim
        a = k * 2 * math.pi / 10
        sphere(f"{ch.name}_curl{k}", 0.05 * S, (math.cos(a) * 0.3 * S, math.sin(a) * 0.3 * S + 0.01 * S,
                                                r.uniform(0.04, 0.3) * S), m, g, segs=6, coll=ch.coll)
    ch.hat = g
    return g


def fez(ch, col="#B8202A"):
    """A red fez (a truncated cone, flat top) with a black tassel lying on the side."""
    S = ch.s
    g = _neck_hat(ch)
    frustum(f"{ch.name}_fez", 0.26 * S, 0.21 * S, 0.3 * S, (0, 0.02 * S, 0.12 * S), mat(col, rough=0.7, noise=0.05),
            g, verts=20, coll=ch.coll)
    box(f"{ch.name}_tassel", (0.04 * S, 0.04 * S, 0.24 * S), (0.2 * S, 0.06 * S, 0.12 * S), mat("#1A1A1E"), g,
        rot=(0, D(-14), 0), bevel=0.01 * S, coll=ch.coll)
    ch.hat = g
    return g


def turban(ch, col="#F2EEE2"):
    """The sultan's white turban: a big wrapped dome (three stacked rings) with a gold clasp at the front."""
    S = ch.s
    g = _neck_hat(ch)
    m = mat(col, rough=0.65, noise=0.08)
    for k, (r_, z) in enumerate(((0.36, 0.0), (0.34, 0.11), (0.29, 0.21))):
        sp = sphere(f"{ch.name}_turb{k}", r_ * S, (0, 0.02 * S, z * S), m, g, segs=16, coll=ch.coll)
        sp.scale = (1.0, 0.95, 0.42)
    sphere(f"{ch.name}_turbtop", 0.12 * S, (0, 0.02 * S, 0.3 * S), mat("#A8202A", rough=0.6), g, segs=12,
           coll=ch.coll)
    box(f"{ch.name}_clasp", (0.1 * S, 0.04 * S, 0.12 * S), (0, -0.33 * S, 0.08 * S), mat("#D8A838", metal=0.7,
                                                                                          rough=0.3),
        g, bevel=0.02 * S, coll=ch.coll)
    ch.hat = g
    return g


def peaked_cap(ch, col="#6E7458", visor="#2A2018"):
    S = ch.s
    g = _neck_hat(ch)
    cylinder(f"{ch.name}_capc", 0.34 * S, 0.12 * S, (0, 0.02 * S, 0.07 * S), mat(col, rough=0.6), g, verts=20,
             coll=ch.coll)
    cylinder(f"{ch.name}_capb", 0.31 * S, 0.08 * S, (0, 0.02 * S, -0.02 * S), mat(hexcol_mul(col, 0.8), rough=0.6), g,
             verts=20, coll=ch.coll)
    box(f"{ch.name}_capv", (0.4 * S, 0.2 * S, 0.03 * S), (0, -0.3 * S, -0.05 * S), mat(visor, rough=0.25), g,
        rot=(D(12), 0, 0), bevel=0.02 * S, coll=ch.coll)
    ch.hat = g
    return g


def flat_helmet(ch, col="#7A7458"):
    """A flat steel helmet of 1919 (a shallow dome with a wide brim), plain."""
    S = ch.s
    g = _neck_hat(ch)
    sp = sphere(f"{ch.name}_helm", 0.32 * S, (0, 0.01 * S, 0.02 * S), mat(col, rough=0.5, metal=0.3), g, segs=16,
                coll=ch.coll)
    sp.scale = (1.0, 1.0, 0.55)
    cylinder(f"{ch.name}_helmbrim", 0.46 * S, 0.025 * S, (0, 0.01 * S, -0.02 * S), mat(col, rough=0.5, metal=0.3), g,
             verts=24, coll=ch.coll)
    ch.hat = g
    return g


def round_cap(ch, col="#4A5A74"):
    """A soft round cap with a short visor (the blue-grey soldiers)."""
    S = ch.s
    g = _neck_hat(ch)
    cylinder(f"{ch.name}_rcap", 0.32 * S, 0.2 * S, (0, 0.03 * S, 0.06 * S), mat(col, rough=0.7), g, rot=(D(-6), 0, 0),
             verts=18, coll=ch.coll)
    box(f"{ch.name}_rcapv", (0.36 * S, 0.14 * S, 0.03 * S), (0, -0.3 * S, -0.04 * S), mat("#1E1E24", rough=0.3), g,
        rot=(D(14), 0, 0), bevel=0.01 * S, coll=ch.coll)
    ch.hat = g
    return g


def knit_cap(ch, col="#F2EEE2"):
    S = ch.s
    g = _neck_hat(ch)
    sp = sphere(f"{ch.name}_knit", 0.3 * S, (0, 0.02 * S, 0.0), mat(col, rough=0.9, noise=0.12), g, segs=14,
                coll=ch.coll)
    sp.scale = (1.0, 0.95, 0.5)
    ch.hat = g
    return g


def flat_cap(ch, col="#5A5048"):
    S = ch.s
    g = _neck_hat(ch)
    box(f"{ch.name}_fcap", (0.62 * S, 0.58 * S, 0.12 * S), (0, -0.01 * S, 0.04 * S), mat(col, rough=0.85, noise=0.1),
        g, rot=(D(-6), 0, 0), bevel=0.05 * S, coll=ch.coll)
    box(f"{ch.name}_fcapv", (0.5 * S, 0.16 * S, 0.03 * S), (0, -0.33 * S, -0.02 * S), mat(col, rough=0.85), g,
        rot=(D(10), 0, 0), bevel=0.015 * S, coll=ch.coll)
    ch.hat = g
    return g


def headscarf(ch, col="#C8402E", dots="#F2D04A"):
    """A headscarf: covers the top, the back and the sides of the head (never the face), tied at the nape."""
    S = ch.s
    m = mat(col, rough=0.75, noise=0.06)
    box(f"{ch.name}_scarf_top", (0.66 * S, 0.58 * S, 0.14 * S), (0, 0.03 * S, 0.56 * S), m, ch.neck, bevel=0.06 * S,
        coll=ch.coll)
    box(f"{ch.name}_scarf_back", (0.66 * S, 0.14 * S, 0.56 * S), (0, 0.26 * S, 0.3 * S), m, ch.neck, bevel=0.05 * S,
        coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_scarf_side{sx}", (0.08 * S, 0.46 * S, 0.5 * S), (sx * 0.33 * S, 0.06 * S, 0.3 * S), m, ch.neck,
            bevel=0.03 * S, coll=ch.coll)
    box(f"{ch.name}_scarf_knot", (0.24 * S, 0.12 * S, 0.3 * S), (0, 0.36 * S, 0.06 * S), m, ch.neck, bevel=0.04 * S,
        coll=ch.coll)
    dm = mat(dots, rough=0.7)
    for k in range(5):
        sphere(f"{ch.name}_scarf_dot{k}", 0.025 * S, ((-0.2 + k * 0.1) * S, -0.25 * S, 0.62 * S), dm, ch.neck, segs=6,
               coll=ch.coll)


def finger(ch, side="R"):
    """A pointing index finger on the hand (hidden; shown by point_at)."""
    S = ch.s
    f = box(f"{ch.name}_finger{side}", (0.08 * S, 0.22 * S, 0.08 * S), (0, -0.2 * S, -0.75 * S), ch.m_skin,
            ch.limbs["arm" + side], bevel=0.02 * S, coll=ch.coll)
    key_visible(f, 0, False)
    return f


def robe(ch, png, r_top=0.44, r_bot=0.6, depth=0.7):
    """A long robe / skirt down to the ankles (painted cloth), on the hips."""
    S = ch.s
    m = image_mat(png, alpha=False, rough=0.8)
    return frustum(f"{ch.name}_robe", r_bot * S, r_top * S, depth * S, (0, 0, (0.06 - depth / 2) * S), m, ch.hips,
                   coll=ch.coll)


# =============================================================================== characters
def make_ataturk(loc=(0, 0, 0), rot_z=0.0, coll=None, face="determined", name="Ata", s=ATA_S, hat=True):
    """Atatürk, about 40: light combed-back hair, no moustache, blue eyes; the grey-green general's tunic, the
    leather belt with the shoulder strap, riding breeches, tall black boots, the grey kalpak (hat=True)."""
    ch = body(name, s, "#F0C4A0", _torso("ata"), arm=f"{P}ata_sleeve.png", leg=f"{P}ata_leg.png", top="#6E7458",
              pants_top="#6E7458", faces=(f"{P}ata", ATA_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    combed_hair(ch, "#C8A46A")
    if hat:
        kalpak(ch)
    S = ch.s
    for sx in (-1, 1):                                               # shoulder boards (plain, no insignia)
        box(f"{name}_epaulet{sx}", (0.3 * S, 0.34 * S, 0.04 * S), (sx * 0.24 * S, 0, 0.75 * S),
            mat("#5A6046", rough=0.6), ch.hips, bevel=0.01 * S, coll=coll)
    shoes(ch, upper="#1C1A1E", sole="#121014", lace="#1C1A1E", toe="#26242A", boot=True)
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_sultan(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Sul", s=1.08):
    """The sultan, about 60: a grey beard (under the mouth), the white turban with a gold clasp, the red robe with
    gold borders down to the ankles, gold slippers."""
    ch = body(name, s, "#E8B890", _torso("sul"), arm=f"{P}sul_sleeve.png", leg=f"{P}sul_leg.png", top="#A8202A",
              pants_top="#A8202A", faces=(f"{P}sul", SUL_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    full_beard(ch, "#A8A49C", big=True)
    turban(ch)
    robe(ch, f"{P}sul_robe.png")
    shoes(ch, upper="#D8B048", sole="#8A6A2A", lace="#D8B048", toe="#E8C860")
    finger(ch, "L")
    return _start(ch, face)


def make_courtier(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """A palace courtier in the navy frock coat with a red fez: k = 0 young (black moustache), k = 1 older (grey
    beard)."""
    k = k % 2
    ch = body(name, [1.04, 1.02][k], ["#E8B890", "#E0AC84"][k], _torso("court"), arm=f"{P}court_sleeve.png",
              leg=f"{P}court_leg.png", top="#25304E", pants_top="#3A3C44", faces=(f"{P}court{k}", GEN_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, ["#1E1A18", "#8A8680"][k])
    if k == 1:
        full_beard(ch, "#7A766E", big=False)
    fez(ch)
    shoes(ch, upper="#1E1C20", sole="#141216", lace="#1E1C20", toe="#2A282C")
    return _start(ch, face)


def make_soldier(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """A foreign soldier of 1919, unarmed, plain: k = 0 khaki with a flat steel helmet, k = 1 blue-grey with a round
    cap. Puttees and brown boots."""
    k = k % 2
    ch = body(name, 1.04, ["#F0C4A0", "#E8B890"][k], _torso(f"sol{k}"), arm=f"{P}sol{k}_sleeve.png",
              leg=f"{P}sol{k}_leg.png", top=["#9A8A5E", "#5E7290"][k], pants_top=["#9A8A5E", "#5E7290"][k],
              faces=(f"{P}sol{k}", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, ["#6A4426", "#2A2420"][k])
    (flat_helmet if k == 0 else round_cap)(ch)
    shoes(ch, upper="#5A3A22", sole="#2A1E14", lace="#5A3A22", toe="#4A3020", boot=True)
    S = ch.s
    box(f"{name}_pack", (0.5 * S, 0.22 * S, 0.42 * S), (0, 0.29 * S, 0.44 * S),
        mat(["#8A7A50", "#4E5E78"][k], rough=0.7), ch.hips, bevel=0.06 * S, coll=coll)    # small field pack
    return _start(ch, face)


def make_officer(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """One of Atatürk's officers: k = 0 dark moustache and a peaked cap, k = 1 clean-shaven with a small kalpak."""
    k = k % 2
    ch = body(name, 1.06, ["#E8B890", "#F0C4A0"][k], _torso(f"off{k}"), arm=f"{P}off{k}_sleeve.png",
              leg=f"{P}off{k}_leg.png", top="#7A7856", pants_top="#7A7856", faces=(f"{P}off{k}", GEN_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, ["#2A2420", "#4A3220"][k])
    if k == 0:
        peaked_cap(ch, "#7A7856")
    else:
        kalpak(ch, col="#5A5650", top="#6A6A4A", h=0.28)
    shoes(ch, upper="#2A2018", sole="#141010", lace="#2A2018", toe="#3A2A20", boot=True)
    return _start(ch, face)


def make_local(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile"):
    """Townsfolk: k = 0 old man (white beard, knitted cap), k = 1 woman (headscarf, long flowered skirt), k = 2 boy
    (flat cap), k = 3 builder (flat cap), k = 4 Istanbul merchant (red fez, black moustache)."""
    k = k % 5
    S = [1.02, 0.98, 0.8, 1.06, 1.04][k]
    skin = ["#D8A07A", "#E8B890", "#E0AC84", "#C8906A", "#E8B890"][k]
    top = ["#3A3A50", "#2E6A8A", "#7A5A3A", "#3A6A9A", "#4A3A30"][k]
    ch = body(name, S, skin, _torso(f"loc{k}"), arm=f"{P}loc{k}_sleeve.png", leg=f"{P}loc{k}_leg.png", top=top,
              pants_top=["#2E2A30", "#2E6A8A", "#5A5048", "#6A5038", "#3A3640"][k],
              faces=(f"{P}loc{k}", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    if k == 0:
        short_hair(ch, "#D8D4CC")
        full_beard(ch, "#E2DED6", big=False)
        knit_cap(ch)
    elif k == 1:
        headscarf(ch)
        robe(ch, f"{P}loc1_skirt.png", r_top=0.42, r_bot=0.54, depth=0.66)
    elif k in (2, 3):
        short_hair(ch, ["#3A2A1A", "#2A2018"][k - 2])
        flat_cap(ch, ["#5A5048", "#6A6050"][k - 2])
    else:
        short_hair(ch, "#1E1A18")
        fez(ch)
    shoes(ch, upper="#5A3A22", sole="#2A1E14", lace="#5A3A22", toe="#4A3020")
    return _start(ch, face)


# =============================================================================== the donkey and the cart
_DONKEY_PIVOTS = {}


def donkey(name, loc=(0, 0, 0), rot_z=0.0, coll=None, s=1.0):
    """A small grey donkey (blocks): body, neck and head with long ears, a pale muzzle, a dark mane, four legs on
    pivots, a short tail; faces -Y. Returns the root; head and leg pivots are in _DONKEY_PIVOTS[root.name]."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    gm = mat("#8A847C", rough=0.85, noise=0.12)
    dm = mat("#4A4440", rough=0.85)
    pm = mat("#D8D0C4", rough=0.8)
    box(f"{name}_body", (0.62 * s, 1.3 * s, 0.6 * s), (0, 0, 0.95 * s), gm, root, bevel=0.14 * s, coll=coll)
    hp = empty(f"{name}_neckp", (0, -0.55 * s, 1.15 * s), root, coll)
    box(f"{name}_neck", (0.32 * s, 0.32 * s, 0.6 * s), (0, -0.12 * s, 0.22 * s), gm, hp, rot=(D(-30), 0, 0),
        bevel=0.08 * s, coll=coll)
    box(f"{name}_mane", (0.1 * s, 0.2 * s, 0.62 * s), (0, 0.02 * s, 0.3 * s), dm, hp, rot=(D(-30), 0, 0),
        bevel=0.03 * s, coll=coll)
    box(f"{name}_head", (0.34 * s, 0.62 * s, 0.34 * s), (0, -0.42 * s, 0.5 * s), gm, hp, rot=(D(18), 0, 0),
        bevel=0.08 * s, coll=coll)
    box(f"{name}_muzzle", (0.32 * s, 0.2 * s, 0.26 * s), (0, -0.72 * s, 0.4 * s), pm, hp, rot=(D(18), 0, 0),
        bevel=0.06 * s, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_ear{sx}", (0.08 * s, 0.08 * s, 0.4 * s), (sx * 0.12 * s, -0.25 * s, 0.82 * s), gm, hp,
            rot=(D(-12), D(14 * sx), 0), bevel=0.02 * s, coll=coll)
        box(f"{name}_eye{sx}", (0.03 * s, 0.07 * s, 0.07 * s), (sx * 0.175 * s, -0.5 * s, 0.6 * s),
            mat("#141216", rough=0.2), hp, bevel=0, coll=coll)
    legs = []
    _DONKEY_PIVOTS[root.name] = (hp, legs)      # Blender objects take no own Python attributes (PC run 14.12.)
    for k, (lx, ly) in enumerate(((-0.2, -0.45), (0.2, -0.45), (-0.2, 0.45), (0.2, 0.45))):
        lp = empty(f"{name}_leg{k}", (lx * s, ly * s, 0.75 * s), root, coll)
        box(f"{name}_legb{k}", (0.16 * s, 0.16 * s, 0.72 * s), (0, 0, -0.36 * s), gm, lp, bevel=0.04 * s, coll=coll)
        box(f"{name}_hoof{k}", (0.17 * s, 0.18 * s, 0.08 * s), (0, -0.01 * s, -0.72 * s), dm, lp, bevel=0.02 * s,
            coll=coll)
        legs.append(lp)
    box(f"{name}_tail", (0.06 * s, 0.06 * s, 0.5 * s), (0, 0.68 * s, 0.85 * s), dm, root, rot=(D(-20), 0, 0),
        bevel=0.02 * s, coll=coll)
    box(f"{name}_blanket", (0.66 * s, 0.6 * s, 0.08 * s), (0, -0.05 * s, 1.26 * s), mat("#B8302A", rough=0.8),
        root, bevel=0.03 * s, coll=coll)
    return root


def donkey_walk(d, f0, f1, p0, p1, step=10, nod=True):
    """The donkey walks from p0 to p1 (calm trot, diagonal legs together, the head nodding a little)."""
    rz = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
    key(d, f0, loc=p0, rot=(0, 0, rz))
    key(d, f1 + 40, loc=tuple(a + (b - a) * (f1 + 40 - f0) / max(1, f1 - f0) for a, b in zip(p0, p1)),
        rot=(0, 0, rz))
    linear(d)
    head, legs = _DONKEY_PIVOTS[d.name]
    f, sg = f0, 1
    while f <= f1 + 40:
        for k, lp in enumerate(legs):
            a = 22 * sg * (1 if k in (0, 3) else -1)
            key(lp, f, rot=(D(a), 0, 0))
        if nod:
            key(head, f, rot=(D(6 if sg > 0 else -3), 0, 0))
        sg = -sg
        f += step


def cart(name, loc=(0, 0, 0), rot_z=0.0, coll=None, load=True):
    """A two-wheeled wooden cart (faces -Y: the shafts point forward to the donkey), loaded with sacks."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    wm = mat("#8A6038", rough=0.8, noise=0.12, pattern="planks", pscale=0.4)
    box(f"{name}_bed", (1.3, 1.6, 0.12), (0, 0, 0.78), wm, root, bevel=0.03, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_side{sx}", (0.08, 1.6, 0.36), (sx * 0.62, 0, 0.98), wm, root, bevel=0.02, coll=coll)
        box(f"{name}_shaft{sx}", (0.07, 1.8, 0.07), (sx * 0.32, -1.5, 0.82), mat("#6A4424", rough=0.7), root,
            rot=(D(4), 0, 0), bevel=0.02, coll=coll)
        cylinder(f"{name}_wheel{sx}", 0.6, 0.1, (sx * 0.74, 0.1, 0.6), mat("#5A3A22", rough=0.7), root,
                     rot=(0, D(90), 0), verts=16, coll=coll)
        for j in range(4):
            box(f"{name}_spoke{sx}{j}", (0.12, 1.1, 0.06), (sx * 0.74, 0.1, 0.6), mat("#7A5232", rough=0.7), root,
                rot=(D(45 * j), 0, 0), bevel=0, coll=coll)
    box(f"{name}_back", (1.3, 0.08, 0.36), (0, 0.78, 0.98), wm, root, bevel=0.02, coll=coll)
    if load:
        r = random.Random(sum(map(ord, name)))
        for k in range(4):
            sp = sphere(f"{name}_sack{k}", 0.26, (r.uniform(-0.3, 0.3), -0.45 + k * 0.3, 1.08),
                        mat("#D8C49A", rough=0.9, noise=0.1), root, segs=10, coll=coll)
            sp.scale = (1.0, 0.8, 0.75)
    return root


# =============================================================================== props
def letter(name, coll=None):
    """The letter (0.3 x 0.4 m): paper facing -Y, held at the root."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.3, 0.008, 0.4), (0, 0.006, 0.16), mat("#E8DCC0", rough=0.8), root, bevel=0, coll=coll)
    decal(f"{name}_d", f"{P}letter.png", (0.29, 0.39), (0, -0.002, 0.16), root, coll=coll, rough=0.8)
    return root


def marker(name, coll=None, s=1.0):
    """The red wooden map marker: a round base and a short post with a round knob (no flag)."""
    root = empty(name, (0, 0, 0), None, coll)
    m = mat("#C8282A", rough=0.4, noise=0.04)
    cylinder(f"{name}_base", 0.06 * s, 0.025 * s, (0, 0, 0.0125 * s), m, root, verts=16, coll=coll)
    cylinder(f"{name}_post", 0.018 * s, 0.14 * s, (0, 0, 0.09 * s), m, root, verts=10, coll=coll)
    sphere(f"{name}_knob", 0.04 * s, (0, 0, 0.17 * s), m, root, segs=12, coll=coll)
    return root


def stone_block(name, size=(1.6, 1.0, 0.8), coll=None, col="#D8CCB0"):
    """A cut building block (the new capital's stone), bottom at the root."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", size, (0, 0, size[2] / 2), mat(col, rough=0.8, noise=0.12), root, bevel=0.04, coll=coll)
    return root


def pencil(name, coll=None):
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.03, 0.03, 0.2), (0, 0, 0.06), mat("#E8C030", rough=0.5), root, bevel=0, coll=coll)
    return root


# =============================================================================== gestures (calm, plausible)
def _sg(side):
    return 1 if side == "L" else -1


def show_finger(ch, f, side="R", on=True):
    import bpy
    ob = bpy.data.objects.get(f"{ch.name}_finger{side}")
    if ob is not None:
        key_visible(ob, max(1, f), on)


def point_at(ch, f, side="R", up=0, out=0, hold_to=None, finger_=True):
    """Points forward (at the viewer when he faces the camera, or at the map): the arm forward, the index finger
    shows; up = degrees upwards (negative = down at a table), out = degrees outwards."""
    sg = _sg(side)
    ch.pose(f - 7, **{"arm" + side: (-18, 0, sg * 4)})
    ch.pose(f, **{"arm" + side: (-82 - up, 0, sg * out)})
    ch.pose(f + 4, **{"arm" + side: (-78 - up, 0, sg * out)})
    if finger_:
        show_finger(ch, f - 4, side)
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-80 - up, 0, sg * out)})


def arm_down(ch, f, side="R"):
    ch.pose(f, **{"arm" + side: (-6, 0, _sg(side) * 4)})
    show_finger(ch, f, side, on=False)


def present(ch, f, side="L", hold_to=None):
    """Open-hand gesture towards something (the arm forward and out to the side)."""
    sg = _sg(side)
    ch.pose(f - 6, **{"arm" + side: (-20, 0, sg * 5)})
    ch.pose(f, **{"arm" + side: (-72, 0, sg * 38)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-76, 0, sg * 40)})


def proclaim(ch, f, side="R", hold_to=None):
    """A calm proclamation: the arm raised forward and up with the open hand (never above the face line)."""
    sg = _sg(side)
    ch.pose(f - 8, **{"arm" + side: (-30, 0, sg * 6)})
    ch.pose(f, **{"arm" + side: (-128, 0, sg * 22)})
    ch.pose(f + 4, **{"arm" + side: (-124, 0, sg * 20)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-126, 0, sg * 21)})


def hands_back(ch, f):
    """Hands clasped behind the back: the dignified look into the distance."""
    ch.pose(f, armL=(24, 0, -14), armR=(24, 0, 14))


def ponder(ch, f, tilt=8, hold_to=None):
    """Thinking: arms crossed over the chest (below the face), head tilted."""
    ch.pose(f - 6, armL=(-30, 0, -10), armR=(-30, 0, 10))
    ch.pose(f, armL=(-72, 0, -52), armR=(-76, 0, 52), neck=(4, tilt, 0))
    if hold_to:
        ch.pose(hold_to, armL=(-74, 0, -50), armR=(-74, 0, 50), neck=(2, -tilt * 0.6, 0))


def shrug(ch, f, hold_=14):
    ch.pose(f - 5, armL=(-10, 0, 5), armR=(-10, 0, -5))
    ch.pose(f, armL=(-48, 0, 48), armR=(-48, 0, -48), neck=(0, 0, 0))
    key(ch.hips, f, loc=(0, 0, 0.74 * ch.s))
    ch.pose(f + hold_, armL=(-46, 0, 46), armR=(-46, 0, -46), neck=(0, 10, 0))
    key(ch.hips, f + hold_, loc=(0, 0, 0.72 * ch.s))


def bow(ch, f, depth=24, hold_to=None):
    """A respectful bow from the hips (arms down along the body), then up again at hold_to."""
    key(ch.hips, f - 6, rot=(0, 0, 0))
    key(ch.hips, f, rot=(D(depth), 0, 0))
    ch.pose(f, armL=(10, 0, 4), armR=(10, 0, -4), neck=(6, 0, 0))
    if hold_to:
        key(ch.hips, hold_to, rot=(D(depth * 0.9), 0, 0))
        key(ch.hips, hold_to + 10, rot=(0, 0, 0))
        ch.pose(hold_to + 10, armL=(0, 0, 3), armR=(0, 0, -3), neck=(0, 0, 0))


def nod_no(ch, f, n=2, amp=16, dur=6):
    """A calm head shake (no): left-right turns of the head."""
    ch.pose(f, neck=(0, 0, 0))
    for k in range(n):
        ch.pose(f + dur * (2 * k) + dur // 2, neck=(0, 0, amp))
        ch.pose(f + dur * (2 * k + 1) + dur // 2, neck=(0, 0, -amp))
    ch.pose(f + dur * 2 * n + dur // 2, neck=(0, 0, 0))


def cheer_arm(ch, f, side="R", seed=1):
    """One arm up in joy (a small wave at the top), the other relaxed."""
    sg = _sg(side)
    ch.pose(f - 5, **{"arm" + side: (-30, 0, sg * 8)})
    ch.pose(f, **{"arm" + side: (-158, 0, sg * 18)})
    for k in range(3):
        ch.pose(f + 5 + 6 * k, **{"arm" + side: (-158, 0, sg * (8 if k % 2 else 26))})


def hands_hips(ch, f):
    ch.pose(f, armL=(8, 0, 30), armR=(8, 0, -30))


def guide(ch, f, hold_to=None):
    """A builder guides a load from below: both arms raised forward-up, open hands (well above the face)."""
    ch.pose(f - 6, armL=(-40, 0, 10), armR=(-40, 0, -10))
    ch.pose(f, armL=(-150, 0, 20), armR=(-150, 0, -20), neck=(-22, 0, 0))
    if hold_to:
        ch.pose((f + hold_to) // 2, armL=(-142, 0, 16), armR=(-146, 0, -16), neck=(-20, 0, 0))
        ch.pose(hold_to, armL=(-150, 0, 20), armR=(-150, 0, -20), neck=(-24, 0, 0))


def march(ch, f0, f1, p0, p1, step=9):
    """A calm march (short arm swing): walk() with a smaller swing."""
    ch.walk(f0, f1, p0, p1, step_frames=step, swing=22)
