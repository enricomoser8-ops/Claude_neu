"""Characters of the GRÖNLAND world: ERIK der Rote (the hero: red hair and beard, blue wool tunic, brown cloak
with a fur collar and a brass brooch, leg wraps; NO helmet, never horns), the Icelanders (men k = 0..2, women
k = 0..2, kids k = 0..1, sailors in round wool caps), the old LAWSPEAKER with his staff, and the animals: SHEEP,
COW, SEAL (blocky, with face decals).

    from lib import groenland_people as GP
    erik = GP.make_erik((x, y, z), rot_z, face="smirk")
    GP.act(erik, 1, n, seed=3, changes=[(12, "shock")])     # alive + face changes + blinks that respect them
    m = GP.make_man("M1", 1, (x, y, z), rot_z, face="smile", cap=True)
    w = GP.make_woman("W0", 0, (x, y, z), rot_z)            k = GP.make_kid("K0", 0, (x, y, z), rot_z)
    o = GP.make_old((x, y, z), rot_z)                       # the lawspeaker (holds o.staff)
    s = GP.sheep("Sh0", (x, y, z), rot_z, seed=1)           c = GP.cow("Cow", ...)       se = GP.seal("Seal", ...)
    GP.graze(s, f0, f1)   GP.animal_walk(s, f0, f1, p0, p1)   GP.animal_faces(s, f0, f1, changes=[(f, "shock")])
    GP.panic_run(ch, f0, f1, p0, p1)   GP.shiver(ch, f0, f1)   GP.scratch_head(ch, f0, f1)   GP.shade_eyes(ch, f)

Textures: tools/textures/make_textures_groenland.py (gr_erik_*, gr_man*_*, gr_wom*_*, gr_kid*_*, gr_old_*,
face_gr_*, gr_sheep_*, gr_cow_*, gr_seal_*). Every hat is parented to the neck: it never floats.
"""
import math
import random

from . import core as _core
from . import kit as K
from .core import box, cylinder, empty, sphere, mat, key, smooth, linear, key_visible
from .rig import body, nearest, short_hair, shoes, hold, frustum, hair_long, bumpy, hexcol_mul
from .tex import decal
from . import props as PR

D = math.radians
P = "gr_"
# expressions drawn by make_textures_groenland.py: keep the lists identical
ERIK_EXPRS = ["neutral", "angry", "shock", "smirk", "proud", "smile", "sad", "worried", "determined", "talk",
              "laugh", "closed", "excited", "wink"]
VIL_EXPRS = ["neutral", "smile", "excited", "laugh", "shock", "scared", "worried", "talk", "closed", "angry", "sad"]
KID_EXPRS = ["neutral", "smile", "excited", "laugh", "scared", "shock", "closed"]
OLD_EXPRS = ["neutral", "angry", "determined", "talk", "closed", "deadpan", "shock"]
SHEEP_EXPRS = ["calm", "happy", "chew", "shock", "closed"]
COW_EXPRS = ["calm", "happy", "chew", "shock", "closed"]
SEAL_EXPRS = ["calm", "curious", "shock", "closed"]
SKINS = ["#F4D0B4", "#F0C8A4", "#E8BC98", "#F2CCAE"]
ERIK_HAIR = "#C8501E"
ERIK_BLUE = "#2E5E92"
HAIRS = ["#6A4426", "#C8A050", "#3A2A1A", "#A8682E", "#D8B868"]
CAPS = ["#B8322E", "#3E7A4A", "#6E6252", "#2E5E92", "#C89A3A"]


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


BLINKABLE = ("neutral", "smile", "sad", "determined", "angry", "worried", "proud", "scared", "deadpan", "talk",
             "smirk")


def act(ch, f0, f1, seed=5, look=True, changes=(), blink=True, idle=True):
    """Never frozen (kit.alive: breathing, weight shifts, glances) + face changes [(frame, expr), ...] + blinks
    that never undo a face change. idle=False for a character whose hips are animated otherwise (sitting,
    crouching, falling): no breathing / weight-shift keys on the hips then."""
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


# =============================================================================== hair, beards, clothes in relief
def viking_hair(ch, col, seed=1, length=0.32):
    """Long loose hair to the shoulders, no fringe over the eyes (the face stays free), two locks at the temples."""
    S = ch.s
    hair_long(ch, col, seed=seed, length=length, bangs=False)
    m = _core.mat(hexcol_mul(col, 0.88), rough=0.55, noise=0.1)
    for sx in (-1, 1):
        box(f"{ch.name}_lock{sx}", (0.1 * S, 0.12 * S, 0.3 * S), (sx * 0.31 * S, -0.17 * S, 0.33 * S), m, ch.neck,
            rot=(0, D(6 * sx), 0), bevel=0.03 * S, coll=ch.coll)
    box(f"{ch.name}_part", (0.62 * S, 0.12 * S, 0.08 * S), (0, -0.2 * S, 0.55 * S), m, ch.neck, rot=(D(-20), 0, 0),
        bevel=0.03 * S, coll=ch.coll)


def chin_beard(ch, col, big=False, braids=False):
    """Beard UNDER the mouth (the painted mouth stays visible): chin block, tufts, sideburns; braids = two little
    braided tails with beads."""
    S = ch.s
    m = mat(col, rough=0.75, noise=0.12)
    w = 0.6 if big else 0.5
    b = box(f"{ch.name}_beard", (w * S, 0.3 * S, (0.3 if big else 0.22) * S),
            (0, -0.12 * S, (-0.02 if big else 0.03) * S), m, ch.neck, bevel=0.1 * S, coll=ch.coll)
    bumpy(b, 0.025 * S, 0.08)
    r = random.Random(sum(map(ord, ch.name)))
    for k in range(9 if big else 6):
        sphere(f"{ch.name}_beardtuft{k}", r.uniform(0.07, 0.11) * S,
               (r.uniform(-w / 2.4, w / 2.4) * S, -0.22 * S, r.uniform(-0.12 if big else -0.06, 0.03) * S), m,
               ch.neck, segs=10, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_sideburn{sx}", (0.06 * S, 0.24 * S, 0.3 * S), (sx * 0.295 * S, -0.03 * S, 0.24 * S), m,
            ch.neck, bevel=0.02 * S, coll=ch.coll)
    if braids:
        for sx in (-1, 1):
            for k in range(3):
                sphere(f"{ch.name}_braid{sx}{k}", (0.05 - 0.006 * k) * S, (sx * 0.09 * S, -0.24 * S,
                                                                           (-0.14 - 0.08 * k) * S), m, ch.neck,
                       segs=8, coll=ch.coll)
            cylinder(f"{ch.name}_bead{sx}", 0.032 * S, 0.04 * S, (sx * 0.09 * S, -0.24 * S, -0.38 * S),
                     mat("#D8A840", metal=0.6, rough=0.35), ch.neck, verts=10, coll=ch.coll)


def cloak(ch, col="#7A4426", fur="#D8C8A8", brooch="#D8A840", length=1.05):
    """Wool cloak over the back (from the shoulders to the knees), a fur collar around the shoulders (below the
    face), a round brass brooch on the right shoulder."""
    S = ch.s
    cm = mat(col, rough=0.9, noise=0.1)
    box(f"{ch.name}_cloak", (0.86 * S, 0.07 * S, length * S), (0, 0.23 * S, (0.74 - length / 2) * S), cm, ch.hips,
        rot=(D(-4), 0, 0), bevel=0.03 * S, coll=ch.coll)
    fm = mat(fur, rough=0.95, noise=0.25)
    c = box(f"{ch.name}_fur", (0.92 * S, 0.5 * S, 0.12 * S), (0, 0.03 * S, 0.74 * S), fm, ch.hips, bevel=0.05 * S,
            coll=ch.coll)
    bumpy(c, 0.02 * S, 0.1)
    cylinder(f"{ch.name}_brooch", 0.075 * S, 0.04 * S, (-0.26 * S, -0.2 * S, 0.66 * S),
             mat(brooch, metal=0.8, rough=0.3), ch.hips, rot=(D(90), 0, 0), verts=16, coll=ch.coll)


def wool_cap(ch, col="#B8322E"):
    """Round wool cap (sailors, farmers): parented to the neck (it never floats), ch.hat = pivot."""
    S = ch.s
    hat = empty(f"{ch.name}_hat", (0, 0.01 * S, 0.5 * S), ch.neck, ch.coll)
    m = mat(col, rough=0.9, noise=0.12)
    frustum(f"{ch.name}_hatb", 0.33 * S, 0.3 * S, 0.14 * S, (0, 0, 0.05 * S), m, hat, verts=16, coll=ch.coll)
    s = sphere(f"{ch.name}_hatt", 0.3 * S, (0, 0, 0.1 * S), m, hat, segs=14, coll=ch.coll)
    s.scale = (1.0, 0.92, 0.6)
    cylinder(f"{ch.name}_hatrim", 0.335 * S, 0.06 * S, (0, 0, 0.0), mat(hexcol_mul(col, 0.8), rough=0.9), hat,
             verts=16, coll=ch.coll)
    ch.hat = hat
    return hat


def kerchief(ch, col="#F2ECDC"):
    """A woman's white head cloth tied at the back (parented to the neck)."""
    S = ch.s
    m = mat(col, rough=0.9, noise=0.06)
    box(f"{ch.name}_scarf", (0.66 * S, 0.58 * S, 0.16 * S), (0, 0.02 * S, 0.56 * S), m, ch.neck, bevel=0.06 * S,
        coll=ch.coll)
    box(f"{ch.name}_scarfb", (0.62 * S, 0.12 * S, 0.4 * S), (0, 0.26 * S, 0.38 * S), m, ch.neck, bevel=0.04 * S,
        coll=ch.coll)
    box(f"{ch.name}_scarfk", (0.16 * S, 0.1 * S, 0.22 * S), (0, 0.33 * S, 0.24 * S), m, ch.neck, bevel=0.03 * S,
        coll=ch.coll)


def leather_shoes(ch, col="#5A3418"):
    shoes(ch, upper=col, sole="#3A2410", lace=col, toe=hexcol_mul(col, 1.15), boot=True)


# =============================================================================== Erik
def make_erik(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Erik", cloak_on=True):
    """Erik der Rote: tall, red loose hair and a red chin beard with two little braids, blue tunic (woven trim,
    belt, seax), brown cloak with a fur collar and a brass brooch, grey-brown trousers and cream leg wraps,
    leather shoes. NO helmet."""
    ch = body(name, 1.12, "#F4CCB0", _torso("erik"), arm=f"{P}erik_sleeve.png", leg=f"{P}erik_leg.png",
              top=ERIK_BLUE, pants_top="#6E6252", faces=("gr_erik", ERIK_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    viking_hair(ch, ERIK_HAIR, seed=3)
    chin_beard(ch, ERIK_HAIR, braids=True)
    if cloak_on:
        cloak(ch)
    leather_shoes(ch)
    return _start(ch, face)


# =============================================================================== Icelanders
def make_man(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", cap=None, seed=None):
    """Icelandic man (k = 0: rust tunic, clean-shaven; 1: ochre tunic, brown beard; 2: green tunic, blond
    moustache). cap = colour of a round wool cap (or True for a random one, None for bare head)."""
    k = k % 3
    r = random.Random(seed if seed is not None else sum(map(ord, name)))
    ch = body(name, r.uniform(1.03, 1.1), SKINS[r.randrange(4)], _torso(f"man{k}"), arm=f"{P}man{k}_sleeve.png",
              leg=f"{P}man{k}_leg.png", top=["#B0502A", "#C89A3A", "#6E8A6A"][k], pants_top="#5A5048",
              faces=(["gr_man", "gr_manb", "gr_manl"][k], VIL_EXPRS), default="neutral", loc=loc, rot_z=rot_z,
              coll=coll)
    hair = [HAIRS[0], HAIRS[2], HAIRS[4]][k]
    if cap:
        short_hair(ch, hair)
        wool_cap(ch, cap if isinstance(cap, str) else r.choice(CAPS))
    elif k == 1:
        viking_hair(ch, hair, seed=k, length=0.25)
    else:
        short_hair(ch, hair)
    if k == 1:
        chin_beard(ch, hair)
    leather_shoes(ch, r.choice(["#5A3418", "#4A2A14", "#6A4428"]))
    return _start(ch, face)


def make_woman(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", seed=None):
    """Icelandic woman: apron dress on straps with two oval brooches and beads over a long under-dress
    (k = 0 red, 1 green, 2 blue); hair in a bun (k 0), a braid (k 1), a white head cloth (k 2)."""
    k = k % 3
    r = random.Random(seed if seed is not None else sum(map(ord, name)))
    ch = body(name, r.uniform(0.98, 1.03), SKINS[r.randrange(4)], _torso(f"wom{k}"), arm=f"{P}wom{k}_sleeve.png",
              leg=f"{P}wom{k}_leg.png", top=["#E8DCC0", "#B8D0E0", "#EADFC6"][k],
              pants_top=["#B8322E", "#3E7A4A", "#2E5E92"][k], faces=("gr_wom", VIL_EXPRS), default="neutral",
              loc=loc, rot_z=rot_z, coll=coll)
    hair = [HAIRS[1], HAIRS[3], HAIRS[0]][k]
    S = ch.s
    if k == 0:
        from .rig import bun
        bun(ch, hair)
    elif k == 1:
        hair_long(ch, hair, seed=k, braid=True, length=0.3, bangs=False)
    else:
        short_hair(ch, hair)
        kerchief(ch)
    am = mat(["#B8322E", "#3E7A4A", "#2E5E92"][k], rough=0.9, noise=0.08)
    frustum(f"{name}_skirt", 0.5 * S, 0.43 * S, 0.5 * S, (0, 0, -0.2 * S), am, ch.hips, verts=16, coll=coll)
    leather_shoes(ch, "#4A2A14")
    return _start(ch, face)


def make_kid(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="excited", seed=None):
    """Kid (k = 0: boy in a green tunic, tousled hair; 1: girl in a yellow apron dress with two braids)."""
    k = k % 2
    r = random.Random(seed if seed is not None else sum(map(ord, name)))
    ch = body(name, r.uniform(0.76, 0.82), SKINS[r.randrange(4)], _torso(f"kid{k}"), arm=None,
              leg=f"{P}kid{k}_leg.png", top=["#4A9A5A", "#EADFC6"][k], pants_top=["#7A6A58", "#E8B840"][k],
              faces=("gr_kid", KID_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    S = ch.s
    for side in ("L", "R"):                                          # short sleeves in relief
        box(f"{name}_sleeve{side}", (0.39 * S, 0.395 * S, 0.3 * S), (0, 0, -0.13 * S),
            mat(["#4A9A5A", "#EADFC6"][k], rough=0.8), ch.limbs["arm" + side], bevel=0.04 * S, coll=coll)
    hair = [HAIRS[3], HAIRS[4]][k]
    if k == 0:
        short_hair(ch, hair)
        for j in range(4):
            box(f"{name}_tuft{j}", (0.14 * S, 0.14 * S, 0.12 * S), ((-0.2 + j * 0.13) * S, -0.05 * S, 0.6 * S),
                mat(hair, rough=0.7), ch.neck, rot=(0, D(-15 + 10 * j), 0), bevel=0.03 * S, coll=coll)
    else:
        short_hair(ch, hair)
        for sx in (-1, 1):
            for j in range(4):
                sphere(f"{name}_braid{sx}{j}", (0.07 - 0.006 * j) * S, (sx * 0.31 * S, 0.12 * S, (0.3 - 0.1 * j) * S),
                       mat(hair, rough=0.6), ch.neck, segs=10, coll=coll)
        frustum(f"{name}_skirt", 0.46 * S, 0.42 * S, 0.4 * S, (0, 0, -0.16 * S), mat("#E8B840", rough=0.9), ch.hips,
                verts=14, coll=coll)
    leather_shoes(ch, "#5A3418")
    return _start(ch, face)


def make_old(loc=(0, 0, 0), rot_z=0.0, coll=None, face="determined", name="Law", staff_on=True):
    """The lawspeaker: an old man with long grey hair and a big white beard, dark-blue tunic with a gold band,
    a grey cloak, a tall staff in his left hand (ch.staff)."""
    ch = body(name, 1.08, "#F0C8A4", _torso("old"), arm=f"{P}old_sleeve.png", leg=f"{P}old_leg.png", top="#26406A",
              pants_top="#26406A", faces=("gr_old", OLD_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    viking_hair(ch, "#D8D4CC", seed=5, length=0.4)
    chin_beard(ch, "#E8E4DC", big=True)
    cloak(ch, col="#8A8A90", fur="#B8B0A0", brooch="#D8A840", length=1.2)
    leather_shoes(ch, "#3A2414")
    if staff_on:
        st = staff(f"{name}_staff", coll)
        hold(ch, st, "L", loc=(0.0, -0.02, -0.76))
        ch.staff = st
    return _start(ch, face)


def sailor(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="determined"):
    """A sailor of Erik's crew: a man with a round wool cap."""
    return make_man(name, k, loc, rot_z, coll, face=face, cap=True)


def villager(name, seed, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", kids=True):
    """A random Icelander (man, woman, or kid) for crowds."""
    r = random.Random(seed)
    kind = r.choice(["m", "m", "w", "w", "k"] if kids else ["m", "w"])
    if kind == "m":
        return make_man(name, r.randrange(3), loc, rot_z, coll, face=face, cap=r.choice([None, True]), seed=seed)
    if kind == "w":
        return make_woman(name, r.randrange(3), loc, rot_z, coll, face=face, seed=seed)
    return make_kid(name, r.randrange(2), loc, rot_z, coll, face=face, seed=seed)


# =============================================================================== props
def staff(name, coll=None):
    """Tall walking staff (grip = root, at the hand), the top curled."""
    root = empty(name, (0, 0, 0), coll=coll)
    box(f"{name}_s", (0.06, 0.06, 2.0), (0, 0, 0.35), mat("#6A4A2E", rough=0.8), root, bevel=0, coll=coll)
    sphere(f"{name}_t", 0.08, (0, 0, 1.38), mat("#5A3A22", rough=0.7), root, segs=10, coll=coll)
    return root


def brush(name, coll=None, col="#2E9A2E"):
    """Paint brush (grip = root): wooden handle, bristles dipped in green paint, pointing forward."""
    root = empty(name, (0, 0, 0), coll=coll)
    box(f"{name}_h", (0.04, 0.04, 0.42), (0, 0, 0.1), mat("#8A6038", rough=0.7), root, bevel=0, coll=coll)
    box(f"{name}_b", (0.08, 0.04, 0.12), (0, 0, 0.36), mat("#D8C8A0", rough=0.9), root, bevel=0.01, coll=coll)
    box(f"{name}_p", (0.085, 0.045, 0.06), (0, 0, 0.42), mat(col, rough=0.3), root, bevel=0.01, coll=coll)
    return root


def paint_pot(name, loc, coll=None, col="#2E9A2E"):
    """A small wooden pot of green paint."""
    root = empty(name, loc, coll=coll)
    frustum(f"{name}_pot", 0.18, 0.2, 0.3, (0, 0, 0.15), mat("#8A6038", rough=0.8), root, verts=14, coll=coll)
    cylinder(f"{name}_paint", 0.185, 0.02, (0, 0, 0.29), mat(col, rough=0.25), root, verts=14, coll=coll)
    return root


def small_sign(name, coll=None, png=f"{P}sign_full.png", w=1.1):
    """A small GRÜNLAND board on a short handle (Erik shows it at the market). Grip = root, the board above it,
    its painted face towards -Y of the root."""
    h = w * 1.3 / 3.4
    root = empty(name, (0, 0, 0), coll=coll)
    box(f"{name}_stick", (0.05, 0.05, 0.6), (0, 0.03, 0.15), mat("#6A4A2E"), root, bevel=0, coll=coll)
    box(f"{name}_board", (w, 0.05, h), (0, 0.03, 0.45 + h / 2), mat("#A8743E", rough=0.8), root, bevel=0.01, coll=coll)
    decal(f"{name}_face", png, (w, h), (0, -0.0, 0.45 + h / 2), root, coll=coll, rough=0.7)
    return root


# =============================================================================== gestures
def panic_run(ch, f0, f1, p0, p1, step=5, seed=1):
    """Runs away in panic: a fast run with BOTH ARMS UP, waving (clearly above the head, never stiff and
    horizontal; calm enough to stay plausible)."""
    ch.walk(f0, f1, tuple(p0), tuple(p1), step_frames=step, swing=36, run=True)
    r = random.Random(seed)
    end = f1 + 50
    f, k = f0, 0
    while f <= end:
        j = 1 if k % 2 else -1
        ch.pose(f, armL=(-155 + 8 * j, 0, 22 + r.uniform(-3, 3)), armR=(-155 - 8 * j, 0, -22 + r.uniform(-3, 3)),
                neck=(-6, 0, r.uniform(-5, 5)))                       # waving above the head, not flailing
        k += 1
        f += max(4, step)


def shiver(ch, f0, f1, seed=2, base=None):
    """Freezing: arms hugging the chest, shoulders up, quick trembling of the body. base = height of the hips
    (relative to the root) when sitting or crouching (default: standing)."""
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


def scratch_head(ch, f0, f1, side="R"):
    """Puzzled: one hand up at the side of the head, scratching (small fast moves), head tilted."""
    sg = 1 if side == "R" else -1
    ch.pose(f0 - 5, **{"arm" + side: (-30, 0, -3 * sg)})
    f, k = f0, 0
    while f <= f1 + 20:
        ch.pose(f, **{"arm" + side: (-158 + (6 if k % 2 else 0), 0, sg * (36 + (8 if k % 2 else 0)))},
                neck=(4, 0, sg * -12))
        k += 1
        f += 3


def shade_eyes(ch, f, side="R", hold_to=None):
    """Hand flat over the eyes against the light, looking into the distance."""
    sg = 1 if side == "R" else -1
    ch.pose(f - 6, **{"arm" + side: (-40, 0, 0)})
    ch.pose(f, **{"arm" + side: (-150, 0, sg * 44)}, neck=(-8, 0, 0))
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-148, 0, sg * 42)}, neck=(-8, 0, sg * 8))


def present(ch, f, side="L", hold_to=None):
    """Open-hand gesture towards something (ta-daa): the arm forward and out to the side."""
    sg = 1 if side == "L" else -1
    ch.pose(f - 6, **{"arm" + side: (-20, 0, sg * 5)})
    ch.pose(f, **{"arm" + side: (-75, 0, sg * 38)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-80, 0, sg * 40)})


def shoo(ch, f0, f1, seed=3):
    """Shooing someone away: both hands flapping forward and down, again and again."""
    f, k = f0, 0
    while f <= f1 + 20:
        a = -95 if k % 2 else -55
        ch.pose(f, armL=(a, 0, -8), armR=(a + 10, 0, 8))
        k += 1
        f += 4


def hands_hips(ch, f):
    ch.pose(f, armL=(8, 0, 30), armR=(8, 0, -30))


def arms_crossed(ch, f):
    ch.pose(f, armL=(-72, 0, -52), armR=(-76, 0, 52))


def hug(ch, f, hold_to=None):
    """Arms around someone in front."""
    ch.pose(f, armL=(-84, 0, -34), armR=(-84, 0, 34))
    if hold_to:
        ch.pose(hold_to, armL=(-86, 0, -38), armR=(-86, 0, 38))


def jump(ch, f, h=0.25):
    """A little hop of joy."""
    S = ch.s
    key(ch.hips, f, loc=(0, 0, 0.72 * S))
    key(ch.hips, f + 4, loc=(0, 0, (0.72 + h) * S))
    key(ch.hips, f + 9, loc=(0, 0, 0.72 * S))


def carry(ch, obj, f=1, side="R"):
    """Carries something against the chest with both arms (a bundle, a sack)."""
    hold(ch, obj, side, loc=(0.0, -0.2, -0.65), rot=(D(70), 0, 0))
    ch.pose(f, armL=(-70, 0, -28), armR=(-70, 0, 28))


# =============================================================================== animals
class Animal:
    """Handles of an animal: root, body (pivot: bob), head (pivot: graze, look), legs (pivots), faces (decals),
    s, name, coll, neck (= head, so fx helpers can use it)."""
    pass


def _legs(a, name, pts, h, w, m, coll):
    a.legs = {}
    for k, (x, y) in enumerate(pts):
        hp = empty(f"{name}_leg{k}", (x, y, 0.0), a.body, coll)
        box(f"{name}_legb{k}", (w, w, h), (0, 0, -h / 2), m, hp, bevel=w * 0.2, coll=coll)
        a.legs[k] = hp


def _faces(a, name, kind, exprs, size, loc, face, coll):
    a.faces = {}
    for ex in exprs:
        d = decal(f"{name}_face_{ex}", f"{P}{kind}_{ex}.png", size, loc, a.head, coll=coll, rough=0.5)
        a.faces[ex] = d
        key_visible(d, 0, ex == face)
    a.face0 = face if face in a.faces else exprs[0]


def sheep(name, loc=(0, 0, 0), rot_z=0.0, coll=None, seed=0, face="calm", s=1.0):
    """Icelandic sheep: a bumpy wool body (white, cream, grey or brown), a cream face, dark legs, little ears."""
    r = random.Random(seed * 13 + 5)
    col = r.choice(["#EEE8DA", "#EEE8DA", "#E2D6BC", "#B8B0A4", "#8A6A4E"])
    a = Animal()
    a.name, a.s, a.coll, a.kind = name, s, coll, "sheep"
    a.root = empty(name, loc, coll=coll)
    a.root.rotation_euler = (0, 0, rot_z)
    a.body = empty(f"{name}_bodyp", (0, 0, 0.55 * s), a.root, coll)
    wm = mat(col, rough=0.95, noise=0.2)
    b = box(f"{name}_wool", (0.62 * s, 0.95 * s, 0.55 * s), (0, 0.02 * s, 0.1 * s), wm, a.body, bevel=0.2 * s,
            coll=coll)
    bumpy(b, 0.04 * s, 0.12)
    for k in range(6):
        sp = sphere(f"{name}_puff{k}", 0.17 * s, ((-0.18 + (k % 3) * 0.18) * s, (-0.25 + (k // 3) * 0.5) * s,
                                                   0.38 * s), wm, a.body, segs=10, coll=coll)
        sp.scale = (1, 1, 0.6)
    box(f"{name}_tail", (0.14 * s, 0.1 * s, 0.16 * s), (0, 0.5 * s, 0.18 * s), wm, a.body, bevel=0.04 * s, coll=coll)
    legm = mat("#3A3430", rough=0.7)
    _legs(a, name, [(sx * 0.18 * s, sy * 0.3 * s) for sy in (-1, 1) for sx in (-1, 1)], 0.5 * s, 0.11 * s, legm,
          coll)
    a.neck = a.head = empty(f"{name}_headp", (0, -0.46 * s, 0.22 * s), a.body, coll)
    hm = mat("#EADCC8", rough=0.7)
    box(f"{name}_skull", (0.3 * s, 0.34 * s, 0.32 * s), (0, -0.1 * s, 0.04 * s), hm, a.head, bevel=0.08 * s,
        coll=coll)
    box(f"{name}_cap", (0.33 * s, 0.24 * s, 0.12 * s), (0, -0.04 * s, 0.2 * s), wm, a.head, bevel=0.05 * s, coll=coll)
    box(f"{name}_nose", (0.12 * s, 0.03 * s, 0.07 * s), (0, -0.28 * s, -0.06 * s), mat("#C88A86", rough=0.5), a.head,
        bevel=0.01 * s, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_ear{sx}", (0.18 * s, 0.07 * s, 0.06 * s), (sx * 0.2 * s, -0.06 * s, 0.1 * s), hm, a.head,
            rot=(0, D(-20 * sx), 0), bevel=0.02 * s, coll=coll)
    _faces(a, name, "sheep", SHEEP_EXPRS, (0.3 * s, 0.24 * s), (0, -0.276 * s, 0.05 * s), face, coll)
    return a


def cow(name, loc=(0, 0, 0), rot_z=0.0, coll=None, seed=0, face="calm", s=1.0):
    """Hornless Icelandic cow: brown body with white patches, a light face, pink muzzle, swinging tail."""
    r = random.Random(seed * 17 + 3)
    base = r.choice(["#8A5A3A", "#6E4A30", "#A06A44"])
    a = Animal()
    a.name, a.s, a.coll, a.kind = name, s, coll, "cow"
    a.root = empty(name, loc, coll=coll)
    a.root.rotation_euler = (0, 0, rot_z)
    a.body = empty(f"{name}_bodyp", (0, 0, 0.95 * s), a.root, coll)
    bm = mat(base, rough=0.8, noise=0.12)
    box(f"{name}_body", (0.8 * s, 1.5 * s, 0.75 * s), (0, 0.05 * s, 0.05 * s), bm, a.body, bevel=0.15 * s, coll=coll)
    wm = mat("#F2ECE0", rough=0.8)
    for k, (size, pos) in enumerate((((0.02, 0.5, 0.4), (0.405, 0.2, 0.05)), ((0.02, 0.4, 0.36), (-0.405, -0.25, 0.1)),
                                     ((0.5, 0.45, 0.02), (0.0, 0.3, 0.425)))):
        box(f"{name}_patch{k}", tuple(v * s for v in size), tuple(v * s for v in pos), wm, a.body, bevel=0, coll=coll)
    a.tail = empty(f"{name}_tailp", (0, 0.8 * s, 0.3 * s), a.body, coll)
    box(f"{name}_tail", (0.06 * s, 0.06 * s, 0.6 * s), (0, 0, -0.3 * s), bm, a.tail, bevel=0, coll=coll)
    box(f"{name}_tuft", (0.1 * s, 0.1 * s, 0.14 * s), (0, 0, -0.62 * s), mat("#3A2A1E"), a.tail, bevel=0.03 * s,
        coll=coll)
    _legs(a, name, [(sx * 0.27 * s, sy * 0.52 * s) for sy in (-1, 1) for sx in (-1, 1)], 0.7 * s, 0.17 * s, bm, coll)
    a.neck = a.head = empty(f"{name}_headp", (0, -0.78 * s, 0.25 * s), a.body, coll)
    hm = mat("#E8DCCC", rough=0.7)
    box(f"{name}_skull", (0.46 * s, 0.46 * s, 0.46 * s), (0, -0.12 * s, 0.05 * s), hm, a.head, bevel=0.1 * s,
        coll=coll)
    box(f"{name}_muzzle", (0.4 * s, 0.16 * s, 0.2 * s), (0, -0.4 * s, -0.11 * s), mat("#E8A0A0", rough=0.5), a.head,
        bevel=0.05 * s, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_ear{sx}", (0.22 * s, 0.08 * s, 0.1 * s), (sx * 0.3 * s, -0.08 * s, 0.16 * s), bm, a.head,
            rot=(0, D(-15 * sx), 0), bevel=0.03 * s, coll=coll)
        box(f"{name}_nostril{sx}", (0.05 * s, 0.02 * s, 0.03 * s), (sx * 0.08 * s, -0.485 * s, -0.08 * s),
            mat("#5A2A2A"), a.head, bevel=0, coll=coll)
    _faces(a, name, "cow", COW_EXPRS, (0.4 * s, 0.26 * s), (0, -0.356 * s, 0.11 * s), face, coll)
    return a


def seal(name, loc=(0, 0, 0), rot_z=0.0, coll=None, seed=0, face="curious", s=1.0):
    """A grey harbour seal lying on a rock: long rounded body, head raised, flippers, whiskers on the face."""
    r = random.Random(seed)
    a = Animal()
    a.name, a.s, a.coll, a.kind = name, s, coll, "seal"
    a.root = empty(name, loc, coll=coll)
    a.root.rotation_euler = (0, 0, rot_z)
    a.body = empty(f"{name}_bodyp", (0, 0, 0.25 * s), a.root, coll)
    bm = mat(r.choice(["#8A8C92", "#7A7E86", "#9A9896"]), rough=0.4, noise=0.15)
    box(f"{name}_body", (0.62 * s, 1.3 * s, 0.5 * s), (0, 0.1 * s, 0.0), bm, a.body, bevel=0.22 * s, coll=coll)
    box(f"{name}_rear", (0.42 * s, 0.5 * s, 0.32 * s), (0, 0.9 * s, -0.08 * s), bm, a.body, bevel=0.14 * s,
        coll=coll)
    a.legs = {}
    for k, sx in enumerate((-1, 1)):
        fp = empty(f"{name}_flip{k}", (sx * 0.3 * s, -0.25 * s, -0.12 * s), a.body, coll)
        box(f"{name}_flipb{k}", (0.24 * s, 0.14 * s, 0.05 * s), (sx * 0.1 * s, 0, 0), bm, fp, bevel=0.02 * s,
            coll=coll)
        a.legs[k] = fp
    box(f"{name}_tailf", (0.4 * s, 0.22 * s, 0.05 * s), (0, 1.22 * s, -0.18 * s), bm, a.body, bevel=0.02 * s,
        coll=coll)
    a.neck = a.head = empty(f"{name}_headp", (0, -0.5 * s, 0.22 * s), a.body, coll)
    box(f"{name}_skull", (0.36 * s, 0.36 * s, 0.32 * s), (0, -0.05 * s, 0.05 * s), bm, a.head, bevel=0.12 * s,
        coll=coll)
    _faces(a, name, "seal", SEAL_EXPRS, (0.32 * s, 0.24 * s), (0, -0.235 * s, 0.05 * s), face, coll)
    return a


def animal_face(a, f, ex):
    """Shows face ex from frame f (the closest one this animal has)."""
    if ex not in a.faces:
        ex = {"wink": "happy", "proud": "happy", "curious": "calm", "excited": "happy",
              "scared": "shock"}.get(ex, a.face0)
        if ex not in a.faces:
            ex = a.face0
    for k, d in a.faces.items():
        key_visible(d, max(0, f), k == ex)


def animal_faces(a, f0, f1, changes=(), seed=1, blink=True):
    """Face changes [(frame, expr)] + blinks that respect them."""
    tl = [(0, a.face0)] + sorted((max(1, f), x) for f, x in changes)
    for f, x in tl[1:]:
        animal_face(a, f, x)
    if not blink or "closed" not in a.faces:
        return
    r = random.Random(seed * 3 + 2)
    f = f0 + r.randint(6, 30)
    while f < f1 - 4:
        cur = [x for fr, x in tl if fr <= f][-1]
        nxt = min([fr for fr, x in tl if fr > f] + [10 ** 6])
        if cur in ("calm", "curious", "chew") and f + 4 < nxt:
            animal_face(a, f, "closed")
            animal_face(a, f + 3, cur)
        f += r.randint(36, 70)


def animal_idle(a, f0, f1, seed=1, look=True, tail=30):
    """Breathing bob, head glances (never frozen)."""
    r = random.Random(seed)
    z0 = a.body.location[2]
    f, up = f0, True
    while f <= f1 + tail:
        key(a.body, f, loc=(0, 0, z0 + (0.012 if up else 0)))
        up = not up
        f += r.randint(16, 24)
    smooth(a.body)
    if look:
        f = f0
        while f <= f1 + tail:
            key(a.head, f, rot=(D(r.uniform(-6, 8)), 0, D(r.uniform(-22, 22))))
            f += r.randint(18, 30)
        smooth(a.head)
    if getattr(a, "tail", None) is not None:
        f, k = f0, 0
        while f <= f1 + tail:
            key(a.tail, f, rot=(D(10), D(18 if k % 2 else -18), 0))
            k += 1
            f += 9
        smooth(a.tail)


def graze(a, f0, f1, every=20, seed=2):
    """Grazing: the head goes down to the grass, chews (small nods), comes up again."""
    r = random.Random(seed)
    f = f0 + r.randint(0, 8)
    while f <= f1 + 30:
        key(a.head, f, rot=(D(4), 0, D(r.uniform(-10, 10))))
        key(a.head, f + 5, rot=(D(62), 0, D(r.uniform(-8, 8))))
        key(a.head, f + 9, rot=(D(54), 0, 0))
        key(a.head, f + 12, rot=(D(60), 0, 0))
        key(a.head, f + 16, rot=(D(6), 0, 0))
        f += every + r.randint(-2, 4)
    smooth(a.head)


def chew(a, f0, f1, every=6):
    """Chewing with the head up (little nods)."""
    f, k = f0, 0
    while f <= f1 + 30:
        key(a.head, f, rot=(D(4 if k % 2 else -2), 0, D(3 if k % 2 else -3)))
        k += 1
        f += every // 2
    smooth(a.head)


def animal_walk(a, f0, f1, p0, p1, step=8, run=False, ext=40):
    """Walks (or runs: step 4-5) from p0 to p1 (3-tuples), facing the way, legs swinging in pairs, body bobbing.
    Keeps going past the cut when it ends at the cut."""
    p0, p1 = tuple(p0), tuple(p1)
    rz = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
    n_cut = getattr(_core, "SHOT_N", None)
    if n_cut and f1 >= n_cut - 2 and f1 > f0:
        p1 = tuple(b + (b - q) / (f1 - f0) * ext for q, b in zip(p0, p1))
        f1 = f1 + ext
    key(a.root, f0, loc=p0, rot=(0, 0, rz))
    key(a.root, f1, loc=p1, rot=(0, 0, rz))
    linear(a.root)
    sw = 34 if run else 22
    z0 = a.body.location[2]
    f, sg = f0, 1
    while f <= f1:
        for k, lg in a.legs.items():
            key(lg, f, rot=(D(sg * sw * (1 if k in (0, 3) else -1)), 0, 0))
        key(a.body, f, loc=(0, 0, z0))
        key(a.body, f + step // 2, loc=(0, 0, z0 + (0.06 if run else 0.025) * a.s))
        sg = -sg
        f += step
    return a


def seal_flop(a, f0, f1, p0, p1, every=8):
    """The seal humps away (body bouncing, flippers slapping) from p0 to p1."""
    p0, p1 = tuple(p0), tuple(p1)
    rz = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
    key(a.root, f0, loc=p0, rot=(0, 0, rz))
    key(a.root, f1, loc=p1, rot=(0, 0, rz))
    linear(a.root)
    z0 = a.body.location[2]
    f, k = f0, 0
    while f <= f1 + 20:
        key(a.body, f, loc=(0, 0, z0), rot=(D(-4), 0, 0))
        key(a.body, f + every // 2, loc=(0, 0, z0 + 0.16 * a.s), rot=(D(8), 0, 0))
        for j, fp in a.legs.items():
            key(fp, f, rot=(0, D(25 if j else -25), 0))
            key(fp, f + every // 2, rot=(0, D(-25 if j else 25), 0))
        k += 1
        f += every


def flock(prefix, n, center, spread, coll=None, seed=1, kind="sheep", face="calm", n_frames=60, grazing=True):
    """n sheep (or cows) standing around center, grazing / chewing out of phase, blinking."""
    r = random.Random(seed)
    out = []
    for k in range(n):
        p = (center[0] + r.uniform(-spread[0], spread[0]), center[1] + r.uniform(-spread[1], spread[1]), center[2])
        mk = sheep if kind == "sheep" else cow
        a = mk(f"{prefix}{k}", p, r.uniform(0, 6.28), coll, seed=seed * 10 + k, face=face, s=r.uniform(0.9, 1.08))
        animal_idle(a, 1, n_frames, seed=k, look=not grazing)
        if grazing:
            graze(a, 1, n_frames, seed=seed + k)
        animal_faces(a, 1, n_frames, seed=seed + k)
        out.append(a)
    return out
