"""Characters of the KOLUMBUS 1492 world (videos/10-kolumbus): KOLUMBUS (the hero, about 40: grey-white
shoulder-length hair, clean-shaven, light blue eyes, friendly; a red-brown long coat to the knee with a dark velvet
facing, white shirt collar, belt and pouch, dark hose, brown boots; NO hat: his face is always free), the SCHOLARS of
the Spanish university (k = 0 grey beard, black robe, round black cap; k = 1 black beard, navy robe, square cap;
k = 2 young, clean-shaven, dark brown robe, skullcap; k = 3 white beard, maroon robe, glasses frame), the WRITER of
1828 (dark blue tailcoat, buff waistcoat, cravat, brown curly hair with sideburns), the GREEK scholars (k = 0 old,
bald with a white ring of hair and a white beard; k = 1 young with dark curls; white togas, bare arms, sandals), the
SAILORS (k = 0 red vest and red knit cap, k = 1 blue-grey tunic and bare head, k = 2 leather jerkin, black beard
and a bandana), the STUDENT (short grey-brown robe, flat cap) and the TOWNSFOLK (k = 0 woman with a white
headscarf tied at the back, k = 1 merchant with a feathered beret, k = 2 bookseller with an apron).

    from lib import kolumbus_people as KP
    ko = KP.make_kolumbus((x, y, z), rot_z, face="smile")
    KP.act(ko, 1, n, seed=3, changes=[(12, "laugh")])        # alive + face changes + blinks that respect them
    sc = KP.make_scholar("Sc0", 0, ...)   wr = KP.make_writer(...)   gr = KP.make_greek("Gr0", 0, ...)
    sa = KP.make_sailor("Sa0", 0, ...)    st = KP.make_student(...)  lo = KP.make_local("Lo0", 0, ...)
    props: globe, ball, dividers, sheet (flat-earth drawing, hand map, page), quill, candle, page_stack, ship_model,
           barrel_open, bread_sack, pointer
    gestures: point_at, arm_down, present, hands_back, ponder, shrug (BOTH arms), laugh_back, nod_no, cheer_arm,
              wave_off, tap, scratch_head, beckon, write, hold_up_sheet, bow

Textures: tools/textures/make_textures_kolumbus.py (ko_kol_*, ko_sch0..3_*, ko_wri_*, ko_gre_*, ko_sai0..2_*,
ko_stu_*, ko_loc0..2_*, face_ko_*). Every hat is parented to the neck and sits ABOVE the eyebrows (never over the
face). No hand ever covers a face, nobody points into the lens. No weapons, no flags, no emblems.
Blender objects get no Python attributes (PC run 14.12.): lookups live in module dicts keyed by object name.
"""
import math
import random

from . import kit as K
from .core import box, cylinder, empty, sphere, mat, key, linear, smooth, key_visible
from .rig import body, nearest, short_hair, hair_long, shoes, frustum, bumpy, hexcol_mul, hold
from .tex import decal, image_mat

D = math.radians
P = "ko_"
# expressions drawn by make_textures_kolumbus.py: keep the lists identical
KOL_EXPRS = ["neutral", "smile", "determined", "proud", "talk", "closed", "worried", "curious", "laugh", "shock",
             "excited"]
GEN_EXPRS = ["neutral", "smile", "talk", "closed", "worried", "curious", "laugh", "determined", "proud", "smirk",
             "deadpan", "suspicious", "shock", "excited"]
KOL_S = 1.1                                  # Kolumbus' scale (face centre 1.73 * s above the feet)
SCH_S = [1.06, 1.08, 1.02, 1.04]
_FACE0 = {}                                  # character name -> first expression (Blocky is plain Python: ok)


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    e = nearest(ch, f)
    ch.set_face(0, e)
    _FACE0[ch.name] = e
    return ch


BLINKABLE = ("neutral", "smile", "worried", "determined", "talk", "curious", "proud", "smirk", "deadpan",
             "suspicious")


def act(ch, f0, f1, seed=5, look=True, changes=(), blink=True, idle=True):
    """Never frozen (kit.alive: breathing, weight shifts, glances) + face changes [(frame, expr), ...] + blinks
    that never undo a face change. idle=False for a character whose hips are animated otherwise (bowing, laughing,
    walking)."""
    K.alive([ch], f0, f1, seed=seed, look=look, blink=False, idle=idle)
    tl = [(0, _FACE0.get(ch.name, ch.current_face))] + sorted((max(1, f), nearest(ch, e)) for f, e in changes)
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
    """Keeps a SITTING character seated for the whole shot (kit.alive re-keys the hips at standing height every 24
    frames): hips at seat height with a light breath, legs forward. Call it after act(..., idle=False) + K.sit."""
    S = ch.s
    f, up = f0, True
    while f < f1 + 24:
        key(ch.hips, f, loc=(0, 0, seat_h + 0.02 * S + (0.008 * S if up else 0.0)), rot=(0, 0, 0))
        ch.pose(f, legL=(-90, 0, 0), legR=(-90, 0, 0))
        up = not up
        f += 24
    return ch


def head_top(loc, s):
    return (loc[0], loc[1], loc[2] + 2.17 * s / 1.1 * 1.1)


# =============================================================================== hair, beards, hats
def _neck_hat(ch, nm="hat", z=0.52):
    return empty(f"{ch.name}_{nm}", (0, 0, z * ch.s), ch.neck, ch.coll)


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


def kol_hair(ch, col="#DAD6CE"):
    """Kolumbus' hair: grey-white, shoulder length, parted in the middle, a few lighter locks; NO bangs over the
    eyes (the forehead stays free)."""
    S = ch.s
    hair_long(ch, col, length=0.36, bangs=False)
    m = mat(hexcol_mul(col, 0.9), rough=0.6, noise=0.1)
    r = random.Random(11)
    for k in range(6):                                            # locks over the shoulders and the back
        sx = -1 if k % 2 else 1
        box(f"{ch.name}_lock{k}", (0.11 * S, 0.12 * S, (0.36 + r.uniform(0, 0.1)) * S),
            (sx * (0.3 + 0.02 * (k // 2)) * S, (0.12 + 0.05 * (k // 2)) * S, 0.12 * S), m, ch.neck,
            rot=(D(r.uniform(-6, 6)), D(sx * 4), 0), bevel=0.03 * S, coll=ch.coll)
    for sx in (-1, 1):                                            # the middle parting: two soft waves on top
        box(f"{ch.name}_wave{sx}", (0.28 * S, 0.5 * S, 0.06 * S), (sx * 0.15 * S, 0.0, 0.6 * S),
            mat(hexcol_mul(col, 1.06), rough=0.55), ch.neck, rot=(0, D(-10 * sx), 0), bevel=0.025 * S, coll=ch.coll)


def round_cap(ch, col="#1E1A1E", h=0.16):
    """A soft round scholar's cap (pileus): a flat drum on top of the head, above the brows."""
    S = ch.s
    g = _neck_hat(ch)
    cylinder(f"{ch.name}_rcap", 0.31 * S, h * S, (0, 0.02 * S, h / 2 * S), mat(col, rough=0.8, noise=0.05), g,
             verts=20, coll=ch.coll)
    cylinder(f"{ch.name}_rcapt", 0.25 * S, 0.04 * S, (0, 0.02 * S, h * S), mat(hexcol_mul(col, 1.3), rough=0.8), g,
             verts=20, coll=ch.coll)
    return g


def square_cap(ch, col="#1E1A1E"):
    """A square scholar's cap with four soft ridges and a small tuft."""
    S = ch.s
    g = _neck_hat(ch)
    m = mat(col, rough=0.8, noise=0.05)
    box(f"{ch.name}_scap", (0.6 * S, 0.54 * S, 0.16 * S), (0, 0.01 * S, 0.08 * S), m, g, bevel=0.05 * S, coll=ch.coll)
    for k in range(2):
        box(f"{ch.name}_sridge{k}", (0.62 * S if k == 0 else 0.06 * S, 0.06 * S if k == 0 else 0.56 * S, 0.1 * S),
            (0, 0.01 * S, 0.19 * S), m, g, bevel=0.02 * S, coll=ch.coll)
    sphere(f"{ch.name}_stuft", 0.05 * S, (0, 0.01 * S, 0.26 * S), mat("#2A2A2E"), g, segs=8, coll=ch.coll)
    return g


def skullcap(ch, col="#3A2A22"):
    S = ch.s
    g = _neck_hat(ch, z=0.5)
    sp = sphere(f"{ch.name}_skull", 0.3 * S, (0, 0.04 * S, 0.02 * S), mat(col, rough=0.8), g, segs=14, coll=ch.coll)
    sp.scale = (1.0, 0.92, 0.42)
    return g


def flat_cap(ch, col="#4A3A30"):
    S = ch.s
    g = _neck_hat(ch)
    sp = sphere(f"{ch.name}_fcap", 0.36 * S, (0, 0.02 * S, 0.04 * S), mat(col, rough=0.85, noise=0.08), g, segs=14,
                coll=ch.coll)
    sp.scale = (1.0, 0.95, 0.28)
    return g


def knit_cap(ch, col="#B8302A"):
    """A sailor's red knit cap, flopping back."""
    S = ch.s
    g = _neck_hat(ch, z=0.5)
    m = mat(col, rough=0.9, noise=0.12)
    sp = sphere(f"{ch.name}_knit", 0.31 * S, (0, 0.03 * S, 0.02 * S), m, g, segs=14, coll=ch.coll)
    sp.scale = (1.0, 0.98, 0.5)
    b = box(f"{ch.name}_knitf", (0.26 * S, 0.3 * S, 0.14 * S), (0, 0.24 * S, 0.06 * S), m, g, rot=(D(-30), 0, 0),
            bevel=0.06 * S, coll=ch.coll)
    bumpy(b, 0.01 * S, 0.1)
    return g


def bandana(ch, col="#2E5A8A"):
    S = ch.s
    m = mat(col, rough=0.8)
    box(f"{ch.name}_band", (0.62 * S, 0.56 * S, 0.12 * S), (0, 0.02 * S, 0.55 * S), m, ch.neck, bevel=0.05 * S,
        coll=ch.coll)
    box(f"{ch.name}_bandknot", (0.16 * S, 0.1 * S, 0.2 * S), (0, 0.3 * S, 0.45 * S), m, ch.neck, bevel=0.03 * S,
        coll=ch.coll)


def beret(ch, col="#2A5A3A", feather="#F2EEE4"):
    """The merchant's flat beret with a feather lying back."""
    S = ch.s
    g = _neck_hat(ch)
    sp = sphere(f"{ch.name}_beret", 0.38 * S, (0, 0.03 * S, 0.06 * S), mat(col, rough=0.8), g, segs=16, coll=ch.coll)
    sp.scale = (1.0, 1.0, 0.22)
    box(f"{ch.name}_feather", (0.05 * S, 0.4 * S, 0.03 * S), (0.18 * S, 0.22 * S, 0.14 * S), mat(feather, rough=0.7), g,
        rot=(D(-24), 0, D(-12)), bevel=0.01 * S, coll=ch.coll)
    return g


def headscarf(ch, col="#F2EEE4"):
    """A white headscarf over the top, the back and the sides of the head (never the face), tied at the nape."""
    S = ch.s
    m = mat(col, rough=0.75, noise=0.06)
    box(f"{ch.name}_scarf_top", (0.66 * S, 0.58 * S, 0.14 * S), (0, 0.03 * S, 0.56 * S), m, ch.neck, bevel=0.06 * S,
        coll=ch.coll)
    box(f"{ch.name}_scarf_back", (0.66 * S, 0.14 * S, 0.56 * S), (0, 0.26 * S, 0.3 * S), m, ch.neck, bevel=0.05 * S,
        coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_scarf_side{sx}", (0.08 * S, 0.46 * S, 0.5 * S), (sx * 0.33 * S, 0.06 * S, 0.3 * S), m, ch.neck,
            bevel=0.03 * S, coll=ch.coll)


def glasses_frame(ch, col="#3A2A1A"):
    """Round rivet spectacles of the 1490s: two thin rings and a bridge, in front of the eyes (frame only)."""
    S = ch.s
    m = mat(col, rough=0.4, metal=0.4)
    for sx in (-1, 1):
        cylinder(f"{ch.name}_lens{sx}", 0.075 * S, 0.012 * S, (sx * 0.11 * S, -0.268 * S, 0.29 * S), m, ch.neck,
                 rot=(D(90), 0, 0), verts=16, coll=ch.coll).scale = (1.0, 1.0, 1.0)
    box(f"{ch.name}_bridge", (0.07 * S, 0.012 * S, 0.012 * S), (0, -0.27 * S, 0.31 * S), m, ch.neck, bevel=0,
        coll=ch.coll)


def bald_ring(ch, col="#ECE8E0"):
    """The old Greek: a bald top and a ring of white hair around the back and the sides."""
    S = ch.s
    m = mat(col, rough=0.75, noise=0.1)
    box(f"{ch.name}_ringback", (0.62 * S, 0.12 * S, 0.3 * S), (0, 0.23 * S, 0.36 * S), m, ch.neck, bevel=0.04 * S,
        coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_ringside{sx}", (0.08 * S, 0.4 * S, 0.24 * S), (sx * 0.31 * S, 0.06 * S, 0.36 * S), m, ch.neck,
            bevel=0.03 * S, coll=ch.coll)
        b = sphere(f"{ch.name}_tuft{sx}", 0.09 * S, (sx * 0.3 * S, 0.0, 0.5 * S), m, ch.neck, segs=10, coll=ch.coll)
        bumpy(b, 0.01 * S, 0.1)


def curls(ch, col="#2A1E16", n=14, seed=4):
    S = ch.s
    m = mat(col, rough=0.7, noise=0.1)
    short_hair(ch, col)
    r = random.Random(seed)
    for k in range(n):
        a = 2 * math.pi * k / n
        sphere(f"{ch.name}_curl{k}", r.uniform(0.07, 0.1) * S,
               (math.cos(a) * 0.26 * S, 0.04 * S + math.sin(a) * 0.22 * S, (0.56 + r.uniform(-0.02, 0.04)) * S), m,
               ch.neck, segs=8, coll=ch.coll)


def finger(ch, side="R"):
    """A pointing index finger on the hand (hidden; shown by point_at)."""
    S = ch.s
    f = box(f"{ch.name}_finger{side}", (0.08 * S, 0.22 * S, 0.08 * S), (0, -0.2 * S, -0.75 * S), ch.m_skin,
            ch.limbs["arm" + side], bevel=0.02 * S, coll=ch.coll)
    key_visible(f, 0, False)
    return f


def robe(ch, png, r_top=0.44, r_bot=0.58, depth=0.7, nm="robe"):
    """A long robe / coat skirt below the belt (painted cloth), on the hips."""
    S = ch.s
    m = image_mat(png, alpha=False, rough=0.8)
    return frustum(f"{ch.name}_{nm}", r_bot * S, r_top * S, depth * S, (0, 0, (0.06 - depth / 2) * S), m, ch.hips,
                   coll=ch.coll)


def sandals(ch):
    S = ch.s
    for side in ("L", "R"):
        hp = ch.limbs["leg" + side]
        box(f"{ch.name}_sandal{side}", (0.39 * S, 0.45 * S, 0.05 * S), (0, -0.03 * S, -0.725 * S),
            mat("#8A6438", rough=0.6), hp, bevel=0.015 * S, coll=ch.coll)
        for k in range(2):
            box(f"{ch.name}_strap{side}{k}", (0.38 * S, 0.05 * S, 0.03 * S), (0, (-0.1 + k * 0.14) * S, -0.6 * S),
                mat("#6A4428", rough=0.6), hp, bevel=0, coll=ch.coll)


# =============================================================================== characters
def make_kolumbus(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", name="Kol", s=KOL_S, coat=True):
    """Kolumbus, about 40: grey-white shoulder-length hair, clean-shaven, light blue eyes; the red-brown long coat
    (the skirt to the knee), the velvet collar, dark hose, brown boots. No hat."""
    ch = body(name, s, "#EFC29E", _torso("kol"), arm=f"{P}kol_sleeve.png", leg=f"{P}kol_leg.png", top="#8A3A24",
              pants_top="#3A3036", faces=(f"{P}kol", KOL_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    S = ch.s
    kol_hair(ch)
    box(f"{name}_collar", (0.7 * S, 0.4 * S, 0.1 * S), (0, 0.02 * S, 0.76 * S), mat("#3A1E1A", rough=0.75), ch.hips,
        bevel=0.04 * S, coll=coll)
    if coat:
        robe(ch, f"{P}kol_skirt.png", r_top=0.44, r_bot=0.5, depth=0.44, nm="coat")
    for side in ("L", "R"):                                          # puffed shoulder seams
        box(f"{name}_shpuff{side}", (0.4 * S, 0.41 * S, 0.08 * S), (0, 0, 0.0), mat("#7A3220", rough=0.75),
            ch.limbs["arm" + side], bevel=0.03 * S, coll=coll)
    shoes(ch, upper="#6A4428", sole="#2A1E14", lace="#6A4428", toe="#7E5634", boot=True)
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_scholar(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """A scholar of the university (same k = same man): long dark robe to the ankles, white collar band, cord belt,
    a cap; k = 0 grey beard + round cap, k = 1 black beard + square cap, k = 2 young + skullcap, k = 3 white beard +
    glasses + round cap."""
    k = k % 4
    ch = body(name, SCH_S[k], ["#E8B890", "#D8A07A", "#F0C4A0", "#EBC0A0"][k], _torso(f"sch{k}"),
              arm=f"{P}sch{k}_sleeve.png", leg=f"{P}sch{k}_leg.png", top=["#2A2630", "#26304A", "#3E2E26",
                                                                         "#4A2028"][k],
              pants_top="#2A2630", faces=(f"{P}sch{k}", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z,
              coll=coll)
    short_hair(ch, ["#8A8680", "#1E1A18", "#5A3A22", "#D8D4CC"][k])
    if k == 0:
        full_beard(ch, "#9A968E", big=True)
        round_cap(ch, "#1E1A1E")
    elif k == 1:
        full_beard(ch, "#2A2420", big=False)
        square_cap(ch, "#1E1A22")
    elif k == 2:
        skullcap(ch, "#3A2A22")
    else:
        full_beard(ch, "#E2DED6", big=True)
        glasses_frame(ch)
        round_cap(ch, "#4A2028", h=0.12)
    robe(ch, f"{P}sch{k}_robe.png", r_top=0.44, r_bot=0.56, depth=0.7)
    shoes(ch, upper="#1E1A1E", sole="#121014", lace="#1E1A1E", toe="#2A262A")
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_writer(loc=(0, 0, 0), rot_z=0.0, coll=None, face="excited", name="Wri"):
    """The writer of 1828: dark blue tailcoat (tails to the knee), buff waistcoat, white cravat, light trousers,
    brown curly hair with sideburns."""
    ch = body(name, 1.04, "#F0C8A4", _torso("wri"), arm=f"{P}wri_sleeve.png", leg=f"{P}wri_leg.png", top="#2A3A5A",
              pants_top="#C8B48A", faces=(f"{P}wri", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    S = ch.s
    curls(ch, "#5A3A22", n=12, seed=7)
    for sx in (-1, 1):
        box(f"{name}_sideburn{sx}", (0.06 * S, 0.16 * S, 0.24 * S), (sx * 0.295 * S, -0.06 * S, 0.22 * S),
            mat("#5A3A22", rough=0.7), ch.neck, bevel=0.02 * S, coll=coll)
    box(f"{name}_highcollar", (0.42 * S, 0.3 * S, 0.12 * S), (0, -0.02 * S, 0.78 * S), mat("#F4F0E6", rough=0.6),
        ch.hips, bevel=0.03 * S, coll=coll)
    robe(ch, f"{P}wri_tails.png", r_top=0.43, r_bot=0.47, depth=0.34, nm="tails")
    shoes(ch, upper="#1E1C20", sole="#121014", lace="#1E1C20", toe="#2A282C")
    return _start(ch, face)


def make_greek(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="proud"):
    """A Greek scholar: white toga with the blue key border, bare arms, a long chiton, sandals; k = 0 old (bald
    top, white ring of hair, white beard), k = 1 young (dark curls)."""
    k = k % 2
    ch = body(name, [1.06, 1.0][k], ["#E2B088", "#D8A07A"][k], _torso("gre"), arm=None, leg=f"{P}gre_leg.png",
              top="#EEE8DA", pants_top="#EEE8DA", faces=(f"{P}{'gre' if k == 0 else 'stu'}", GEN_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    if k == 0:
        bald_ring(ch)
        full_beard(ch, "#ECE8E0", big=True)
    else:
        curls(ch, "#2A1E16", n=14, seed=9)
    robe(ch, f"{P}gre_robe.png", r_top=0.44, r_bot=0.56, depth=0.74)
    S = ch.s
    box(f"{name}_drape", (0.3 * S, 0.42 * S, 0.5 * S), (0.24 * S, 0, 0.55 * S), mat("#E6E0D2", rough=0.8), ch.hips,
        bevel=0.08 * S, coll=coll)                                  # the toga over the left shoulder
    sandals(ch)
    finger(ch, "R")
    return _start(ch, face)


def make_sailor(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """A sailor of the caravel: k = 0 red vest + red knit cap, k = 1 blue-grey tunic, bare head, k = 2 leather
    jerkin, black beard, a blue bandana. Knee breeches, bare shins, simple shoes."""
    k = k % 3
    ch = body(name, [1.02, 0.98, 1.04][k], ["#D8A07A", "#C8906A", "#E8B890"][k], _torso(f"sai{k}"),
              arm=f"{P}sai{k}_sleeve.png", leg=f"{P}sai{k}_leg.png", top=["#E8E0CC", "#5A6E86", "#7A5232"][k],
              pants_top=["#5A4A38", "#3E4A5A", "#6A5A40"][k], faces=(f"{P}sai{k}", GEN_EXPRS), default="neutral",
              loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, ["#2A2018", "#8A4A22", "#1E1A18"][k])
    if k == 0:
        knit_cap(ch)
    elif k == 2:
        full_beard(ch, "#2A2018", big=False)
        bandana(ch)
    shoes(ch, upper="#5A3A22", sole="#2A1E14", lace="#5A3A22", toe="#4A3020")
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_student(loc=(0, 0, 0), rot_z=0.0, coll=None, face="curious", name="Stu"):
    """The young student at the book stall: a short grey-brown robe with a hood, a flat cap, brown hose."""
    ch = body(name, 0.96, "#F0C4A0", _torso("stu"), arm=f"{P}stu_sleeve.png", leg=f"{P}stu_leg.png", top="#6E6458",
              pants_top="#4A4038", faces=(f"{P}stu", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, "#4A3220")
    flat_cap(ch, "#3A3030")
    robe(ch, f"{P}sch2_robe.png", r_top=0.44, r_bot=0.5, depth=0.36)
    shoes(ch, upper="#3A2A1A", sole="#1E1610", lace="#3A2A1A", toe="#4A3424")
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_local(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile"):
    """Townsfolk: k = 0 woman (white headscarf, dark green dress, white apron), k = 1 merchant (mustard doublet,
    green beret with a feather), k = 2 bookseller (leather apron, grey moustache, bare head)."""
    k = k % 3
    S = [0.98, 1.04, 1.02][k]
    ch = body(name, S, ["#E8B890", "#E0AC84", "#D8A07A"][k], _torso(f"loc{k}"), arm=f"{P}loc{k}_sleeve.png",
              leg=f"{P}loc{k}_leg.png", top=["#2E5A3E", "#D8A838", "#7A5A3A"][k],
              pants_top=["#2E5A3E", "#5A3A2A", "#4A3A2A"][k], faces=(f"{P}loc{k}", GEN_EXPRS), default="neutral",
              loc=loc, rot_z=rot_z, coll=coll)
    if k == 0:
        headscarf(ch)
        robe(ch, f"{P}loc0_skirt.png", r_top=0.42, r_bot=0.54, depth=0.66, nm="skirt")
    elif k == 1:
        short_hair(ch, "#1E1A18")
        beret(ch)
    else:
        short_hair(ch, "#8A8680")
    shoes(ch, upper="#5A3A22", sole="#2A1E14", lace="#5A3A22", toe="#4A3020")
    return _start(ch, face)


# =============================================================================== props
def globe(name, r=0.26, stand=True, coll=None):
    """A globe of 1492 (no America): a blue ball with ochre and green land patches (Europe, Africa, Asia), a brass
    meridian ring and a wooden stand (stand=False: the ball alone). Root at the bottom; the ball turns on
    _PIV[root.name] (spin it with key(..., rot=(0, 0, a)))."""
    root = empty(name, (0, 0, 0), None, coll)
    h = 0.32 if stand else 0.0
    piv = empty(f"{name}_ball", (0, 0, h + r), root, coll)
    _PIV[name] = piv
    sphere(f"{name}_sea", r, (0, 0, 0), mat("#2E6AAE", rough=0.35, noise=0.06), piv, segs=24, coll=coll)
    rr = random.Random(sum(map(ord, name)))
    land = [(30, 40, 0.42, "#D8B878"), (20, 5, 0.5, "#C8A868"), (100, 35, 0.55, "#B8C878"), (120, 0, 0.38, "#D8B878"),
            (75, 55, 0.4, "#A8C068"), (140, 25, 0.3, "#D8B878")]
    for k, (lo, la, sz, col) in enumerate(land):                  # land patches (squashed balls on the surface)
        a, b = math.radians(lo), math.radians(la)
        p = (r * math.cos(b) * math.cos(a), r * math.cos(b) * math.sin(a), r * math.sin(b))
        sp = sphere(f"{name}_land{k}", sz * r, p, mat(col, rough=0.6), piv, segs=12, coll=coll)
        sp.scale = (1.0, 1.0, 0.25 + rr.uniform(0, 0.05))
        sp.rotation_euler = (0, math.pi / 2 - b, a)
    if stand:
        bm = mat("#C8A048", rough=0.3, metal=0.7)
        ring = cylinder(f"{name}_ring", r * 1.1, 0.02, (0, 0, h + r), bm, root, rot=(D(90), 0, D(20)), verts=28,
                        coll=coll)
        ring.scale = (1.0, 1.0, 1.0)
        cylinder(f"{name}_ringin", r * 1.04, 0.025, (0, 0, h + r), mat("#2E6AAE", rough=0.35), root,
                 rot=(D(90), 0, D(20)), verts=28, coll=coll)
        wm = mat("#6A4424", rough=0.6, noise=0.08)
        cylinder(f"{name}_foot", 0.2, 0.05, (0, 0, 0.025), wm, root, verts=18, coll=coll)
        cylinder(f"{name}_post", 0.03, h, (0, 0, h / 2), wm, root, verts=10, coll=coll)
    return root


_PIV = {}                                    # globe root name -> its turning ball pivot


def globe_ball(root):
    return _PIV.get(root.name)


def dividers(name, coll=None, s=1.0, spread=24):
    """Brass dividers (two legs on a hinge, the tips down along -Z of the root): measuring on the globe."""
    root = empty(name, (0, 0, 0), None, coll)
    m = mat("#C8A048", rough=0.3, metal=0.7)
    cylinder(f"{name}_hinge", 0.025 * s, 0.03 * s, (0, 0, 0), m, root, rot=(0, D(90), 0), verts=12, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_leg{sx}", (0.018 * s, 0.018 * s, 0.26 * s), (sx * math.sin(D(spread / 2)) * 0.13 * s, 0,
                                                                  -0.13 * s),
            m, root, rot=(0, D(sx * spread / 2), 0), bevel=0, coll=coll)
    return root


def sheet(name, png, size, coll=None, back="#D8C8A0", one_sided=True):
    """A sheet of paper / parchment with an image on its front (facing -Y), a thin backing; root at its centre."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (size[0], 0.006, size[1]), (0, 0.005, 0), mat(back, rough=0.85), root, bevel=0, coll=coll)
    d = decal(f"{name}_d", png, size, (0, -0.002, 0), root, coll=coll, rough=0.8)
    if one_sided:
        for sl in d.material_slots:
            if sl.material is not None:
                sl.material.use_backface_culling = True
    return root


def quill(name, coll=None):
    """A white goose quill (the tip at the root, the feather up along +Z)."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_shaft", (0.012, 0.012, 0.3), (0, 0, 0.15), mat("#F2EEE4", rough=0.5), root, bevel=0, coll=coll)
    for k in range(5):
        box(f"{name}_vane{k}", (0.06 - k * 0.006, 0.006, 0.05), (0.018, 0, 0.12 + k * 0.04), mat("#F8F6F0", rough=0.6),
            root, rot=(0, D(-12), 0), bevel=0.003, coll=coll)
    box(f"{name}_nib", (0.01, 0.01, 0.03), (0, 0, 0.0), mat("#2A2A3A"), root, bevel=0, coll=coll)
    return root


def candle(name, loc, coll=None, h=0.22, power=60):
    """A candle on a brass holder with a small flame and its light."""
    import bpy
    root = empty(name, loc, None, coll)
    cylinder(f"{name}_dish", 0.08, 0.02, (0, 0, 0.01), mat("#C8A048", rough=0.3, metal=0.7), root, verts=14,
             coll=coll)
    cylinder(f"{name}_wax", 0.035, h, (0, 0, 0.02 + h / 2), mat("#F2EAD6", rough=0.6), root, verts=12, coll=coll)
    fl = sphere(f"{name}_flame", 0.025, (0, 0, 0.05 + h), mat("#FFD890", emit="#FFC860", emit_strength=6.0), root,
                segs=10, coll=coll)
    fl.scale = (0.7, 0.7, 1.6)
    from . import core as C
    lt = C.point(f"{name}_light", (loc[0], loc[1], loc[2] + h + 0.12), power=power, color="#FFC880", radius=0.05)
    if coll is not None:
        for c in list(getattr(lt, "users_collection", None) or ()):
            c.objects.unlink(lt)
        coll.objects.link(lt)
    return root


def ship_model(name, coll=None, s=1.0):
    """A little wooden caravel model (0.24 m) with a cream sail: pinned on the sea chart (faces -Y, bow to -X)."""
    root = empty(name, (0, 0, 0), None, coll)
    wm = mat("#7A4A26", rough=0.6)
    box(f"{name}_hull", (0.22 * s, 0.05 * s, 0.06 * s), (0, -0.03 * s, 0), wm, root, bevel=0.02 * s, coll=coll)
    box(f"{name}_bow", (0.06 * s, 0.05 * s, 0.05 * s), (-0.11 * s, -0.03 * s, 0.01 * s), wm, root,
        rot=(0, D(30), 0), bevel=0.015 * s, coll=coll)
    box(f"{name}_mast", (0.01 * s, 0.01 * s, 0.18 * s), (0, -0.03 * s, 0.11 * s), mat("#4A2E18"), root, bevel=0,
        coll=coll)
    box(f"{name}_sail", (0.12 * s, 0.006 * s, 0.1 * s), (0, -0.045 * s, 0.11 * s), mat("#F2EAD6", rough=0.7), root,
        bevel=0.01 * s, coll=coll)
    return root


def barrel_open(name, loc, coll=None, fill=0.12, lid=True):
    """An opened barrel with only a little left at the bottom (fill = height of the rest), its lid (lid=True:
    a separate object name_lid lying on top, the shots lift it)."""
    root = empty(name, loc, None, coll)
    wm = mat("#8A5A30", rough=0.7, noise=0.1, pattern="planks", pscale=0.25)
    im = mat("#3A3A40", rough=0.4, metal=0.5)
    h, r = 1.1, 0.42
    cylinder(f"{name}_wall", r, h, (0, 0, h / 2), wm, root, verts=20, coll=coll)
    cylinder(f"{name}_dark", r - 0.04, h - 0.04, (0, 0, h / 2 + 0.03), mat("#1E140C", rough=0.9), root, verts=20,
             coll=coll)
    cylinder(f"{name}_rest", r - 0.05, fill, (0, 0, 0.06 + fill / 2), mat("#C8A060", rough=0.8, noise=0.2), root,
             verts=18, coll=coll)
    for z in (0.15, h - 0.15):
        cylinder(f"{name}_hoop{z:.2f}", r + 0.015, 0.05, (0, 0, z), im, root, verts=20, coll=coll)
    if lid:
        box(f"{name}_lid", (0.86, 0.86, 0.05), (0, 0, h + 0.03), wm, root, bevel=0.2, coll=coll)
    return root


def bread_sack(name, loc, coll=None, full=0.25):
    """A nearly empty bread sack slumped on the floor (a soft flat lump, the open mouth folded over)."""
    root = empty(name, loc, None, coll)
    m = mat("#C8B48A", rough=0.95, noise=0.15)
    sp = sphere(f"{name}_body", 0.42, (0, 0, 0.12), m, root, segs=14, coll=coll)
    sp.scale = (1.0, 0.8, full + 0.1)
    bumpy(sp, 0.03, 0.2)
    b = box(f"{name}_mouth", (0.5, 0.3, 0.1), (0.25, -0.15, 0.1), m, root, rot=(0, D(-10), D(20)), bevel=0.04,
            coll=coll)
    bumpy(b, 0.02, 0.2)
    box(f"{name}_crumb", (0.06, 0.05, 0.03), (0.45, -0.32, 0.015), mat("#B8803A", rough=0.8), root, bevel=0.01,
        coll=coll)
    return root


def pointer(name, coll=None, L=1.2):
    """A slim wooden pointer stick (the grip at the root, along -Z)."""
    root = empty(name, (0, 0, 0), None, coll)
    cylinder(f"{name}_s", 0.014, L, (0, 0, -L / 2), mat("#6A4424", rough=0.5), root, verts=8, coll=coll)
    return root


# =============================================================================== gestures (quick, plausible)
def _sg(side):
    return 1 if side == "L" else -1


def show_finger(ch, f, side="R", on=True):
    import bpy
    ob = bpy.data.objects.get(f"{ch.name}_finger{side}")
    if ob is not None:
        key_visible(ob, max(1, f), on)


def point_at(ch, f, side="R", up=0, out=0, hold_to=None, finger_=True):
    """Points (at the map, the land, someone): arm forward, index finger; up = degrees upwards, out = degrees
    outwards. Never call it on a character facing the camera straight on: turn him (out >= 30) so the finger points
    PAST the lens."""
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


def present(ch, f, side="L", hold_to=None, out=38, up=0):
    """Open-hand gesture towards something (the arm forward and out to the side)."""
    sg = _sg(side)
    ch.pose(f - 6, **{"arm" + side: (-20, 0, sg * 5)})
    ch.pose(f, **{"arm" + side: (-72 - up, 0, sg * out)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-76 - up, 0, sg * (out + 2))})


def hands_back(ch, f):
    ch.pose(f, armL=(24, 0, -14), armR=(24, 0, 14))


def ponder(ch, f, tilt=8, hold_to=None):
    """Thinking: arms crossed over the chest (below the face), head tilted."""
    ch.pose(f - 6, armL=(-30, 0, -10), armR=(-30, 0, 10))
    ch.pose(f, armL=(-72, 0, -52), armR=(-76, 0, 52), neck=(4, tilt, 0))
    if hold_to:
        ch.pose(hold_to, armL=(-74, 0, -50), armR=(-74, 0, 50), neck=(2, -tilt * 0.6, 0))


def shrug(ch, f, hold_=14):
    """A shrug with BOTH arms (open hands out to the sides), shoulders up a little."""
    ch.pose(f - 5, armL=(-10, 0, 5), armR=(-10, 0, -5))
    ch.pose(f, armL=(-48, 0, 48), armR=(-48, 0, -48), neck=(0, 0, 0))
    key(ch.hips, f, loc=(0, 0, 0.74 * ch.s))
    ch.pose(f + hold_, armL=(-46, 0, 46), armR=(-46, 0, -46), neck=(0, 10, 0))
    key(ch.hips, f + hold_, loc=(0, 0, 0.72 * ch.s))


def laugh_back(ch, f0, f1, amp=10, arms=True):
    """A hearty laugh: leans back and forward in small bounces (arms=True: hands on the belly). Use it with
    act(..., idle=False): it keys the hips."""
    if arms:
        ch.pose(f0, armL=(-34, 0, -30), armR=(-34, 0, 30))
    f, k = f0, 0
    while f <= f1:
        key(ch.hips, f, rot=(D(-amp if k % 2 == 0 else -amp * 0.3), 0, 0))
        f += 5
        k += 1
    if arms:
        ch.pose(f1, armL=(-30, 0, -28), armR=(-30, 0, 28))


def nod_no(ch, f, n=2, amp=16, dur=6):
    """A head shake (no)."""
    ch.pose(f, neck=(0, 0, 0))
    for k in range(n):
        ch.pose(f + dur * (2 * k) + dur // 2, neck=(0, 0, amp))
        ch.pose(f + dur * (2 * k + 1) + dur // 2, neck=(0, 0, -amp))
    ch.pose(f + dur * 2 * n + dur // 2, neck=(0, 0, 0))


def cheer_arm(ch, f, side="R", n=3):
    """One arm up in joy (a small wave at the top)."""
    sg = _sg(side)
    ch.pose(f - 5, **{"arm" + side: (-30, 0, sg * 8)})
    ch.pose(f, **{"arm" + side: (-158, 0, sg * 18)})
    for k in range(n):
        ch.pose(f + 5 + 6 * k, **{"arm" + side: (-158, 0, sg * (8 if k % 2 else 26))})


def wave_off(ch, f, side="R", n=2):
    """Waves the idea away: the forearm up in front of the chest (below the chin), the hand flicks outwards twice."""
    sg = _sg(side)
    ch.pose(f - 5, **{"arm" + side: (-30, 0, -sg * 6)})
    for k in range(n):
        ch.pose(f + 6 * k, **{"arm" + side: (-74, 0, -sg * 22)})
        ch.pose(f + 6 * k + 3, **{"arm" + side: (-66, 0, sg * 30)})
    ch.pose(f + 6 * n + 4, **{"arm" + side: (-20, 0, sg * 6)})


def tap(ch, f, side="R", n=3, up=0, out=0, every=5):
    """Taps firmly on something in front (the chart): the arm forward, small strokes in and out."""
    sg = _sg(side)
    ch.pose(f - 6, **{"arm" + side: (-40 - up, 0, sg * out)})
    show_finger(ch, f - 4, side)
    for k in range(n):
        ch.pose(f + every * k, **{"arm" + side: (-86 - up, 0, sg * out)})
        ch.pose(f + every * k + 2, **{"arm" + side: (-78 - up, 0, sg * out)})
    ch.pose(f + every * n + 2, **{"arm" + side: (-84 - up, 0, sg * out)})


def scratch_head(ch, f0, f1, side="R"):
    """Scratches the side of the head: the arm raised forward-up, the hand just beside / above the temple (never
    over the face), small strokes."""
    sg = _sg(side)
    ch.pose(f0 - 6, **{"arm" + side: (-60, 0, -sg * 4)})
    f, k = f0, 0
    while f <= f1:
        ch.pose(f, **{"arm" + side: (-158, 0, -sg * (14 if k % 2 else 19))})
        k += 1
        f += 4
    ch.pose(f1 + 8, **{"arm" + side: (-20, 0, sg * 4)})


def beckon(ch, f0, f1, side="L"):
    """Waves us over ("come here"): the arm forward-up at shoulder height, out to the side (past the lens), the
    hand beckons in and out."""
    sg = _sg(side)
    ch.pose(f0 - 5, **{"arm" + side: (-30, 0, sg * 10)})
    f, k = f0, 0
    while f <= f1:
        ch.pose(f, **{"arm" + side: ((-112 if k % 2 else -94), 0, sg * 34)})
        k += 1
        f += 5


def write(ch, f0, f1, side="R", base=(-62, 0, 14), every=4):
    """Small eager writing strokes of the hand (the arm wiggles a few degrees)."""
    sg = _sg(side)
    f, k = f0, 0
    while f <= f1:
        ch.pose(f, **{"arm" + side: (base[0] + (4 if k % 2 else -3), base[1], sg * (base[2] + (5 if k % 3 else 0)))})
        f += every
        k += 1


def bow(ch, f, depth=20, hold_to=None):
    key(ch.hips, f - 6, rot=(0, 0, 0))
    key(ch.hips, f, rot=(D(depth), 0, 0))
    if hold_to:
        key(ch.hips, hold_to, rot=(D(depth * 0.9), 0, 0))
        key(ch.hips, hold_to + 10, rot=(0, 0, 0))


def hold_sheet_up(ch, sh, f, size_z=0.5, armx=-96, both=True, side="R"):
    """Holds a sheet (root at its centre) up in front of the chest with both hands, the image towards where the
    character faces (-Y local): the bottom edge between the hands at shoulder height, below the chin."""
    S = ch.s
    ch.pose(f, armL=(armx, 0, 26), armR=(armx, 0, -26))
    a = D(-armx)
    hold(ch, sh, side, loc=(sg_x(side) * 0.0, -0.05 - (size_z / 2) * -math.sin(a) / S,
                            -0.82 + (size_z / 2) * math.cos(a) / S), rot=(a, 0, D(_sg(side) * 26)))
    return sh


def sg_x(side):
    return 1 if side == "L" else -1
