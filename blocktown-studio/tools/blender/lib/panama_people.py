"""Characters of the PANAMA 1906 world (videos/11-panama "Der Panamahut kommt gar nicht aus Panama"):
THEODORE ROOSEVELT (the hero of the canal part, 48 in 1906: stocky, short light-brown hair, small ROUND glasses,
the thick moustache painted over the grin, the cream linen suit, brown shoes, the straw hat with a black band),
the GOLD DIGGERS of 1850 (k = 0 the hero digger: red flannel shirt, braces, bandana, brown beard; k = 1 blue shirt
and vest, stubble; k = 2 young, green checked shirt, blond; k = 3 old, grey shirt, leather vest, grey beard; a
bedroll on the back), the HAT SELLERS of the Panama market (k = 0 man with a red sash, k = 1 woman with a bun and a
red skirt), the CANAL WORKERS of 1906 (k = 0..3, all in the same straw hat), the PHOTOGRAPHER (bowler, waistcoat),
the CITY people of 1906 (k = 0 newsboy, k = 1 gentleman with a bowler, k = 2 lady, k = 3 hat shopkeeper with an
apron, k = 4 young woman), the WEAVER of Ecuador (the hero of the end: a long black braid, white blouse with an
embroidered collar, dark blue skirt) and the VILLAGERS (k = 0 old man in a poncho with a fine straw hat, k = 1 boy,
k = 2 leaf cutter).

    from lib import panama_people as PP
    ro = PP.make_roosevelt((x, y, z), rot_z, face="laugh")
    PP.act(ro, 1, n, seed=3, changes=[(12, "proud")])     # alive + face changes + blinks that respect them
    d = PP.make_digger("D0", 0, ...)   s = PP.make_seller("S0", 1, ...)   w = PP.make_worker("W0", 2, ...)
    ph = PP.make_photographer(...)     c = PP.make_citizen("C0", 0, ...)  we = PP.make_weaver(...)
    v = PP.make_villager("V0", 0, ...)
    props: straw_hat, pickaxe, shovel, gold_pan, coin, box_camera, flash_pan, flash_puff, newspaper, hat_wip
           (the hat being woven, with loose strands), finished_hat_tag, leaf (a toquilla fan leaf), strands
    gestures: point_at, arm_down, present, hands_back, hands_hips, ponder, shrug (both arms), nod_no, cheer_arm,
              wave, fan_face, tip_hat, show_hat, put_on_hat, dig, swing_pick, weave_hands, seated, lean

Textures: tools/textures/make_textures_panama.py (pa_roo_*, pa_dig0..3_*, pa_sel0..1_*, pa_wrk0..3_*, pa_pho_*,
pa_cit0..4_*, pa_wea_*, pa_vil0..2_*, face_pa_*). Every hat is parented to the neck (it never floats) and sits ABOVE
the brows: no hat covers a face. No hand ever covers a face. Blender objects never get Python attributes: per-object
data lives in module dicts keyed by the object's name (_HATS).
"""
import math
import random

import bpy

from . import core as C
from .core import box, cylinder, empty, sphere, mat, key, key_visible, smooth
from .rig import body, nearest, short_hair, shoes, frustum, bumpy, hexcol_mul, hold, hold_up, bun, hair_long, \
    hair_messy
from .tex import decal, image_mat

D = math.radians
P = "pa_"
# expressions drawn by make_textures_panama.py: keep the lists identical
ROO_EXPRS = ["neutral", "smile", "laugh", "talk", "proud", "excited", "closed", "curious", "determined"]
GEN_EXPRS = ["neutral", "smile", "talk", "closed", "worried", "curious", "shock", "excited", "laugh", "determined",
             "proud", "sad"]
ROO_S = 1.14                                 # Roosevelt's scale (face centre 1.73 * s above the feet)
DIG_S = 1.08                                 # the hero digger
WEA_S = 0.98                                 # the weaver
STRAW = "#E2CC8E"
STRAW_D = "#C8B070"
_HATS = {}                                   # character name -> its hat root (for tip_hat)


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


BLINKABLE = ("neutral", "smile", "worried", "determined", "talk", "curious", "proud", "sad")


def act(ch, f0, f1, seed=5, look=True, changes=(), blink=True, idle=True):
    """Never frozen (kit.alive: breathing, weight shifts, glances) + face changes [(frame, expr), ...] + blinks
    that never undo a face change. idle=False for a character whose hips are animated otherwise (sitting, walking)."""
    from . import kit as K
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


def seated(ch, f0, f1, seat_h, lean=0.0, legs=-90):
    """Keeps a SITTING character seated for the whole shot (kit.alive keys the hips at standing height every 24
    frames): hips at seat height with a light breath, legs forward. Call it after act(..., idle=False)."""
    S = ch.s
    f, up = f0, True
    while f < f1 + 24:
        key(ch.hips, f, loc=(0, 0, seat_h + 0.02 * S + (0.008 * S if up else 0.0)), rot=(D(lean), 0, 0))
        ch.pose(f, legL=(legs, 0, 0), legR=(legs, 0, 0))
        up = not up
        f += 24
    return ch


# =============================================================================== hats, hair, beards
def straw_hat(name, s=1.0, coll=None, parent=None, loc=(0, 0, 0), band="#2A2420", fine=False):
    """The Panama hat (toquilla straw): a wide flat brim, a pinched crown with a front dent, a black band. Root at
    the bottom centre of the crown (the brim's plane), crown along +Z. fine=True: the finest weave (paler, with a
    painted weave rosette on top, the end shots)."""
    root = empty(name, loc, parent, coll)
    m = mat("#EADCA8" if fine else STRAW, rough=0.72, noise=0.16)
    md = mat(STRAW_D, rough=0.75, noise=0.12)
    br = cylinder(f"{name}_brim", 0.44 * s, 0.028 * s, (0, 0, 0.014 * s), m, root, verts=32, coll=coll)
    cylinder(f"{name}_brimedge", 0.445 * s, 0.012 * s, (0, 0, 0.006 * s), md, root, verts=32, coll=coll)
    frustum(f"{name}_crown", 0.27 * s, 0.24 * s, 0.24 * s, (0, 0.01 * s, 0.145 * s), m, root, verts=24, coll=coll)
    box(f"{name}_pinch", (0.26 * s, 0.3 * s, 0.03 * s), (0, 0.02 * s, 0.262 * s), md, root, bevel=0.012 * s,
        coll=coll)
    cylinder(f"{name}_band", 0.275 * s, 0.06 * s, (0, 0.01 * s, 0.06 * s), mat(band, rough=0.5), root, verts=24,
             coll=coll)
    if fine:
        d = decal(f"{name}_rosette", f"{P}weave.png", (0.4 * s, 0.4 * s), (0, 0.02 * s, 0.279 * s), root,
                  rot=(D(-90), 0, 0), coll=coll, rough=0.75)
        d.rotation_euler = (D(-90), 0, 0)
    return root


def hat_on(ch, band="#2A2420", fine=False, tilt=0.0):
    """The straw hat on the head (parented to the neck, the brim above the brows: the face stays free)."""
    S = ch.s
    piv = empty(f"{ch.name}_hatpiv", (0, 0.02 * S, 0.47 * S), ch.neck, ch.coll)
    piv.rotation_euler = (D(tilt), 0, 0)
    h = straw_hat(f"{ch.name}_hat", S, ch.coll, parent=piv, band=band, fine=fine)
    _HATS[ch.name] = piv
    return piv


def bowler(ch, col="#1E1C20"):
    S = ch.s
    g = empty(f"{ch.name}_hat", (0, 0, 0.5 * S), ch.neck, ch.coll)
    sp = sphere(f"{ch.name}_bowl", 0.3 * S, (0, 0.01 * S, 0.06 * S), mat(col, rough=0.4), g, segs=16, coll=ch.coll)
    sp.scale = (1.0, 0.95, 0.72)
    cylinder(f"{ch.name}_bowlbrim", 0.38 * S, 0.025 * S, (0, 0.01 * S, 0.0), mat(col, rough=0.4), g, verts=24,
             coll=ch.coll)
    cylinder(f"{ch.name}_bowlband", 0.305 * S, 0.05 * S, (0, 0.01 * S, 0.035 * S), mat("#3A3640", rough=0.5), g,
             verts=24, coll=ch.coll)
    return g


def flat_cap(ch, col="#5A5048"):
    S = ch.s
    g = empty(f"{ch.name}_hat", (0, 0, 0.52 * S), ch.neck, ch.coll)
    box(f"{ch.name}_fcap", (0.62 * S, 0.58 * S, 0.12 * S), (0, -0.01 * S, 0.04 * S), mat(col, rough=0.85, noise=0.1),
        g, rot=(D(-6), 0, 0), bevel=0.05 * S, coll=ch.coll)
    box(f"{ch.name}_fcapv", (0.5 * S, 0.16 * S, 0.03 * S), (0, -0.33 * S, -0.02 * S), mat(col, rough=0.85), g,
        rot=(D(10), 0, 0), bevel=0.015 * S, coll=ch.coll)
    return g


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


def parted_hair(ch, col):
    """Short hair parted on the side, a little volume on top (visible under the hat at the temples)."""
    S = ch.s
    short_hair(ch, col)
    box(f"{ch.name}_hairvol", (0.5 * S, 0.46 * S, 0.08 * S), (0.02 * S, 0.02 * S, 0.57 * S),
        mat(hexcol_mul(col, 1.15), rough=0.6, noise=0.06), ch.neck, rot=(0, D(4), 0), bevel=0.03 * S, coll=ch.coll)


def round_glasses(ch, frame="#5A4A2A"):
    """Roosevelt's small round glasses: two thin round rims (ring of small blocks) around the painted eyes, a
    bridge and the side arms; the lenses are only a faint glass (never solid: the eyes stay visible)."""
    S = ch.s
    gm = mat(frame, rough=0.3, metal=0.6)
    n = 12
    rr = 0.078
    for sx in (-1, 1):
        cx, cz = sx * 0.11 * S, 0.31 * S
        for k in range(n):
            a = 2 * math.pi * k / n
            box(f"{ch.name}_rim{sx}_{k}", (0.044 * S, 0.016 * S, 0.014 * S),
                (cx + rr * S * math.cos(a), -0.262 * S, cz + rr * S * math.sin(a)), gm, ch.neck,
                rot=(0, -a + math.pi / 2, 0), bevel=0, coll=ch.coll)
        cylinder(f"{ch.name}_lens{sx}", rr * S, 0.004 * S, (cx, -0.258 * S, cz), mat("#DDEBFF", rough=0.05, alpha=0.18),
                 ch.neck, rot=(D(90), 0, 0), verts=16, coll=ch.coll)
        box(f"{ch.name}_temple{sx}", (0.012 * S, 0.26 * S, 0.012 * S), (sx * 0.292 * S, -0.13 * S, 0.33 * S), gm,
            ch.neck, bevel=0, coll=ch.coll)
        box(f"{ch.name}_hinge{sx}", (0.06 * S, 0.014 * S, 0.012 * S), (sx * 0.215 * S, -0.262 * S, 0.33 * S), gm,
            ch.neck, bevel=0, coll=ch.coll)
    box(f"{ch.name}_bridge", (0.07 * S, 0.014 * S, 0.012 * S), (0, -0.264 * S, 0.33 * S), gm, ch.neck, bevel=0,
        coll=ch.coll)


def finger(ch, side="R"):
    """A pointing index finger on the hand (hidden; shown by point_at)."""
    S = ch.s
    f = box(f"{ch.name}_finger{side}", (0.08 * S, 0.22 * S, 0.08 * S), (0, -0.2 * S, -0.75 * S), ch.m_skin,
            ch.limbs["arm" + side], bevel=0.02 * S, coll=ch.coll)
    key_visible(f, 0, False)
    return f


def robe(ch, png, r_top=0.44, r_bot=0.58, depth=0.66):
    """A long skirt down to the ankles (painted cloth), on the hips."""
    S = ch.s
    m = image_mat(png, alpha=False, rough=0.8)
    return frustum(f"{ch.name}_robe", r_bot * S, r_top * S, depth * S, (0, 0, (0.06 - depth / 2) * S), m, ch.hips,
                   coll=ch.coll)


def bedroll(ch, col="#7A6A4A"):
    """A rolled blanket tied across the back (a gold digger's whole household)."""
    S = ch.s
    cylinder(f"{ch.name}_bedroll", 0.15 * S, 0.7 * S, (0, 0.3 * S, 0.62 * S), mat(col, rough=0.9, noise=0.12),
             ch.hips, rot=(0, D(90), 0), verts=12, coll=ch.coll)
    for sx in (-1, 1):
        cylinder(f"{ch.name}_bedtie{sx}", 0.155 * S, 0.04 * S, (sx * 0.2 * S, 0.3 * S, 0.62 * S),
                 mat("#3A2A1A", rough=0.7), ch.hips, rot=(0, D(90), 0), verts=12, coll=ch.coll)


def belly(ch, png_col):
    """Roosevelt's stocky front: a low rounded block on the waistcoat (inside the arms: no clipping)."""
    S = ch.s
    b = box(f"{ch.name}_belly", (0.58 * S, 0.08 * S, 0.34 * S), (0, -0.2 * S, 0.24 * S), mat(png_col, rough=0.62,
                                                                                         noise=0.05),
            ch.hips, bevel=0.035 * S, coll=ch.coll)
    return b


# =============================================================================== characters
def make_roosevelt(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", name="Roo", s=ROO_S, hat=True):
    """Theodore Roosevelt in Panama, 1906: stocky, light-brown short hair, small round glasses, the thick
    moustache (painted), the cream linen suit, brown shoes, the straw hat (hat=True)."""
    ch = body(name, s, "#F0C4A4", _torso("roo"), arm=f"{P}roo_sleeve.png", leg=f"{P}roo_leg.png", top="#E2D8BE",
              pants_top="#E2D8BE", faces=(f"{P}roo", ROO_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    parted_hair(ch, "#7A5A3E")
    round_glasses(ch)
    belly(ch, "#DCD2B6")
    if hat:
        hat_on(ch)
    shoes(ch, upper="#5A3A22", sole="#2A1A10", lace="#5A3A22", toe="#6A4628")
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_digger(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", hat=False, roll=True):
    """A gold digger of 1850: k = 0 the hero (red flannel, braces, bandana, brown beard), k = 1 blue shirt and
    vest with stubble, k = 2 young blond in a green checked shirt, k = 3 old man with a grey beard. hat=True: the
    straw hat he bought; roll: the bedroll on the back."""
    k = k % 4
    S = [DIG_S, 1.06, 1.0, 1.04][k]
    ch = body(name, S, ["#E8B48C", "#D89A72", "#F0C4A0", "#E0AC84"][k], _torso(f"dig{k}"),
              arm=f"{P}dig{k}_sleeve.png", leg=f"{P}dig{k}_leg.png", top=["#B8322A", "#3A5A8A", "#4A7A4A", "#8A8A86"][k],
              pants_top=["#6A5038", "#5A4A3A", "#7A6248", "#4A4038"][k], faces=(f"{P}dig{k}", GEN_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    hc = ["#6A3A1E", "#2A2420", "#D8A848", "#B8B4AC"][k]
    hair_messy(ch, hc, seed=k + 3)
    if k == 0:
        full_beard(ch, "#6A3A1E", big=False)
    elif k == 3:
        full_beard(ch, "#B8B4AC", big=True)
    if roll:
        bedroll(ch, ["#7A6A4A", "#8A3A2A", "#4A5A7A", "#6A6A5A"][k])
    if hat:
        hat_on(ch)
        # (PC 15.12.: the messy hair tufts stuck out through the crown (shots 6, 7): under the hat they are hidden;
        #  put_on_hat shows them again until the hat lands)
        for i in range(7):
            tf = bpy.data.objects.get(f"{ch.name}_tuft{i}")
            if tf is not None:
                key_visible(tf, 0, False)
    shoes(ch, upper="#3A2A1A", sole="#1E140C", lace="#3A2A1A", toe="#4A3420", boot=True)
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_seller(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile"):
    """A hat seller of the Panama market: k = 0 man (black hair, red sash), k = 1 woman (black bun, red skirt)."""
    k = k % 2
    S = [1.04, 0.98][k]
    ch = body(name, S, ["#B87A50", "#A8724A"][k], _torso(f"sel{k}"), arm=f"{P}sel{k}_sleeve.png",
              leg=f"{P}sel{k}_leg.png", top=["#EEE8DA", "#E8B830"][k], pants_top=["#D8D0BC", "#C8302A"][k],
              faces=(f"{P}sel{k}", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    if k == 0:
        short_hair(ch, "#1A1614")
    else:
        short_hair(ch, "#1A1614")
        bun(ch, "#1A1614")
        robe(ch, f"{P}sel1_skirt.png")
    shoes(ch, upper="#6A4A2A", sole="#3A2A1A", lace="#6A4A2A", toe="#7A5A3A")
    finger(ch, "R")
    return _start(ch, face)


def make_worker(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """A canal worker of 1906 (k = 0 blue denim, 1 grey, 2 white undershirt with braces, 3 khaki): rolled
    sleeves, boots and the SAME straw hat as everybody else."""
    k = k % 4
    S = [1.06, 1.04, 1.08, 1.02][k]
    ch = body(name, S, ["#C8906A", "#E0A880", "#8A5A3A", "#D89A72"][k], _torso(f"wrk{k}"),
              arm=f"{P}wrk{k}_sleeve.png", leg=f"{P}wrk{k}_leg.png", top=["#4A6A9A", "#8A8A88", "#E4DED0", "#9A8A5E"][k],
              pants_top=["#3A4A6A", "#5A5048", "#4A4A52", "#6A5A40"][k], faces=(f"{P}wrk{k}", GEN_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, ["#2A2018", "#6A4426", "#141010", "#8A5A2A"][k])
    hat_on(ch, tilt=[0, -4, 3, 0][k])
    shoes(ch, upper="#4A3220", sole="#241810", lace="#4A3220", toe="#5A3A26", boot=True)
    return _start(ch, face)


def make_photographer(loc=(0, 0, 0), rot_z=0.0, coll=None, face="curious", name="Pho"):
    ch = body(name, 1.04, "#E8B890", _torso("pho"), arm=f"{P}pho_sleeve.png", leg=f"{P}pho_leg.png", top="#3A3436",
              pants_top="#2E2C32", faces=(f"{P}pho", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, "#2A2420")
    bowler(ch)
    shoes(ch, upper="#1E1C20", sole="#0E0C10", lace="#1E1C20", toe="#2A282C")
    return _start(ch, face)


def make_citizen(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", headwear=True):
    """City people of 1906: k = 0 newsboy (flat cap), k = 1 gentleman (bowler, moustache), k = 2 lady (bun, long
    navy skirt), k = 3 hat shopkeeper (apron, moustache, no hat), k = 4 young woman (bun, grey skirt). headwear=False: no cap / bowler (to try a straw hat on)."""
    k = k % 5
    S = [0.8, 1.08, 1.0, 1.06, 0.98][k]
    ch = body(name, S, ["#F0C4A0", "#E8B890", "#F2C8A8", "#E0AC84", "#F0C4A0"][k], _torso(f"cit{k}"),
              arm=f"{P}cit{k}_sleeve.png", leg=f"{P}cit{k}_leg.png",
              top=["#7A5A3A", "#4A4A52", "#2E3A6A", "#F2EEE4", "#D88A9A"][k],
              pants_top=["#5A5048", "#3A3A42", "#2E3A6A", "#3A3A42", "#6A6A78"][k],
              faces=(f"{P}cit{k}", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    hc = ["#7A4A22", "#3A3A3A", "#5A3A22", "#4A3220", "#8A5A2A"][k]
    short_hair(ch, hc)
    if k == 0 and headwear:
        flat_cap(ch)
    elif k == 1 and headwear:
        bowler(ch)
    elif k in (2, 4):
        bun(ch, hc)
        robe(ch, f"{P}cit{k}_skirt.png")
    shoes(ch, upper="#1E1C20", sole="#0E0C10", lace="#1E1C20", toe="#2A282C")
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_weaver(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", name="Wea", s=WEA_S, hat=False):
    """The weaver of Ecuador: a long black braid, white blouse with an embroidered collar, the dark blue skirt with
    bright stripes; hat=True: the finished fine straw hat on her head."""
    ch = body(name, s, "#B87A50", _torso("wea"), arm=f"{P}wea_sleeve.png", leg=f"{P}wea_leg.png", top="#F0EBE0",
              pants_top="#2A3A6A", faces=(f"{P}wea", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    hair_long(ch, "#16120F", seed=4, braid=True, length=0.5, bangs=False)
    robe(ch, f"{P}wea_skirt.png")
    if hat:
        hat_on(ch, band="#2A2420", fine=True)
    shoes(ch, upper="#5A3A22", sole="#2A1A10", lace="#5A3A22", toe="#6A4628")
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_villager(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile"):
    """Villagers of Ecuador: k = 0 old man (grey hair, a striped poncho, the fine straw hat), k = 1 boy, k = 2 the
    leaf cutter (bun, brown skirt)."""
    k = k % 3
    S = [1.02, 0.78, 0.98][k]
    ch = body(name, S, ["#A86A44", "#B87A50", "#A86A40"][k], _torso(f"vil{k}"), arm=f"{P}vil{k}_sleeve.png",
              leg=f"{P}vil{k}_leg.png", top=["#B8302A", "#3A7AB8", "#4A8A4A"][k],
              pants_top=["#E8E2D2", "#E8E2D2", "#6A4A2E"][k], faces=(f"{P}vil{k}", GEN_EXPRS), default="neutral",
              loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, ["#C8C4BC", "#16120F", "#16120F"][k])
    if k == 0:
        hat_on(ch, fine=True)
    elif k == 2:
        bun(ch, "#16120F")
        robe(ch, f"{P}vil2_skirt.png")
    shoes(ch, upper="#5A3A22", sole="#2A1A10", lace="#5A3A22", toe="#6A4628")
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


# =============================================================================== props
def pickaxe(name, coll=None, s=1.0):
    """A miner's pickaxe: a wooden handle along -Z from the root (the hand), the iron head at its end."""
    root = empty(name, (0, 0, 0), None, coll)
    cylinder(f"{name}_handle", 0.03 * s, 0.9 * s, (0, 0, -0.35 * s), mat("#8A6038", rough=0.7, noise=0.1), root,
             verts=8, coll=coll)
    box(f"{name}_head", (0.07 * s, 0.62 * s, 0.07 * s), (0, -0.02 * s, -0.78 * s), mat("#5A5E66", rough=0.4, metal=0.6),
        root, rot=(D(8), 0, 0), bevel=0.02 * s, coll=coll)
    return root


def shovel(name, coll=None, s=1.0):
    """A digging shovel: handle along -Z from the root (the hand), a D-grip, the steel blade at the end."""
    root = empty(name, (0, 0, 0), None, coll)
    cylinder(f"{name}_handle", 0.028 * s, 1.2 * s, (0, 0, -0.5 * s), mat("#9A7048", rough=0.7, noise=0.1), root,
             verts=8, coll=coll)
    box(f"{name}_blade", (0.26 * s, 0.03 * s, 0.32 * s), (0, -0.02 * s, -1.22 * s), mat("#6A6E76", rough=0.4,
                                                                                    metal=0.6),
        root, bevel=0.02 * s, coll=coll)
    box(f"{name}_grip", (0.16 * s, 0.03 * s, 0.03 * s), (0, 0, 0.12 * s), mat("#9A7048", rough=0.7), root, bevel=0.01,
        coll=coll)
    return root


def gold_pan(name, coll=None, s=1.0, nugget=True):
    """A flat round gold pan (dark iron) with gravel and a shining nugget; root at its centre, face along +Z."""
    root = empty(name, (0, 0, 0), None, coll)
    frustum(f"{name}_pan", 0.2 * s, 0.32 * s, 0.07 * s, (0, 0, 0.035 * s), mat("#3A3A40", rough=0.4, metal=0.6), root,
            verts=24, coll=coll)
    cylinder(f"{name}_gravel", 0.17 * s, 0.02 * s, (0, 0, 0.03 * s), mat("#8A7A62", rough=0.9, noise=0.25), root,
             verts=20, coll=coll)
    if nugget:
        sp = sphere(f"{name}_nugget", 0.045 * s, (0.04 * s, 0.02 * s, 0.05 * s),
                    mat("#F2C030", rough=0.15, metal=0.9, emit="#FFD860", emit_strength=0.6), root, segs=10, coll=coll)
        sp.scale = (1.2, 0.9, 0.7)
    return root


def coin(name, coll=None):
    root = empty(name, (0, 0, 0), None, coll)
    cylinder(f"{name}_c", 0.06, 0.012, (0, 0, 0), mat("#E8B830", rough=0.2, metal=0.9), root, rot=(D(90), 0, 0),
             verts=16, coll=coll)
    return root


def box_camera(name, loc=(0, 0, 0), rot_z=0.0, coll=None, h=1.45):
    """A big wooden box camera of 1906 on a wooden tripod: brass lens to the front (-Y), dark bellows, the black
    focusing cloth at the back. Returns the root (lens centre at height h)."""
    from .props import tube
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    wm = mat("#8A5A30", rough=0.6, pattern="planks", pscale=0.25)
    dm = mat("#4A3020", rough=0.6)
    for k in range(3):
        a = D(90 + k * 120)
        tube(f"{name}_leg{k}", (0.0, 0.0, h - 0.2), (math.cos(a) * 0.45, math.sin(a) * 0.45, 0.0), 0.025, wm, root,
             coll, verts=6)
    box(f"{name}_head", (0.32, 0.32, 0.08), (0, 0, h - 0.18), dm, root, bevel=0.02, coll=coll)
    box(f"{name}_box", (0.42, 0.42, 0.42), (0, 0.1, h), wm, root, bevel=0.03, coll=coll)
    box(f"{name}_bellows", (0.34, 0.24, 0.34), (0, -0.22, h), mat("#2A2224", rough=0.8, pattern="curtain",
                                                                pscale=0.2), root, bevel=0.02, coll=coll)
    box(f"{name}_front", (0.36, 0.06, 0.36), (0, -0.36, h), wm, root, bevel=0.02, coll=coll)
    cylinder(f"{name}_lens", 0.08, 0.16, (0, -0.44, h), mat("#C8A050", rough=0.3, metal=0.8), root,
             rot=(D(90), 0, 0), verts=16, coll=coll)
    cylinder(f"{name}_glass", 0.06, 0.01, (0, -0.525, h), mat("#1A2A3A", rough=0.05, spec=1.0), root,
             rot=(D(90), 0, 0), verts=16, coll=coll)
    box(f"{name}_cloth", (0.5, 0.06, 0.6), (0, 0.34, h - 0.12), mat("#141216", rough=0.9), root, bevel=0.03,
        coll=coll)
    return root


def flash_pan(name, coll=None):
    """The magnesium flash: a T-shaped metal tray on a short handle (held up; the powder puffs white)."""
    root = empty(name, (0, 0, 0), None, coll)
    m = mat("#8A8E96", rough=0.4, metal=0.7)
    box(f"{name}_handle", (0.04, 0.04, 0.3), (0, 0, 0.15), mat("#3A2A1E", rough=0.6), root, bevel=0.01, coll=coll)
    box(f"{name}_tray", (0.36, 0.1, 0.03), (0, 0, 0.31), m, root, bevel=0.01, coll=coll)
    box(f"{name}_powder", (0.3, 0.06, 0.015), (0, 0, 0.33), mat("#E8E8EE", rough=0.8), root, bevel=0, coll=coll)
    return root


def flash_puff(name, loc, f, coll=None, n=7, seed=1, power=2600.0):
    """The flash goes off at f: a white burst (a bright light for 3 frames) and a small white smoke cloud that
    rises and fades (spheres <= 0.12 m, alpha <= 0.4)."""
    r = random.Random(seed)
    lt = C.point(f"{name}_light", loc, power=0.0, color="#F4F6FF", radius=0.2)
    C.key_light_energy(lt, max(1, f - 1), 0.0)
    C.key_light_energy(lt, f, power)
    C.key_light_energy(lt, f + 3, 0.0)
    fl = sphere(f"{name}_burst", 0.12, loc, mat("#FFFFFF", emit="#FFFFFF", emit_strength=12.0, alpha=0.8,
                                                  name=f"{name}_burstm"), None, coll=coll, segs=10)
    key_visible(fl, 0, False)
    key_visible(fl, max(1, f), True)
    key_visible(fl, f + 3, False)
    sm = mat("#F2F2F4", rough=1.0, alpha=0.38, emit="#FFFFFF", emit_strength=0.3, name=f"{name}_smokem")
    for k in range(n):
        p = sphere(f"{name}_smoke{k}", r.uniform(0.07, 0.12), loc, sm, None, coll=coll, segs=8)
        if hasattr(p, "visible_shadow"):
            p.visible_shadow = False
        key_visible(p, 0, False)
        key_visible(p, max(1, f), True)
        key(p, f, loc=loc, scale=(0.4, 0.4, 0.4))
        key(p, f + 18, loc=(loc[0] + r.uniform(-0.3, 0.3), loc[1] + r.uniform(-0.2, 0.2), loc[2] + r.uniform(0.3, 0.7)),
            scale=(1.6, 1.6, 1.6))
        key(p, f + 30, loc=(loc[0] + r.uniform(-0.4, 0.4), loc[1] + r.uniform(-0.2, 0.2), loc[2] + r.uniform(0.7, 1.1)),
            scale=(0.2, 0.2, 0.2))
        key_visible(p, f + 31, False)


def one_sided(ob):
    """A text decal readable from its front only (back faces culled: never mirrored, check_shots knows it)."""
    for o in [ob] + list(getattr(ob, "children_recursive", [])):
        for sl in getattr(o, "material_slots", []):
            if sl.material is not None:
                sl.material.use_backface_culling = True
    return ob


def newspaper(name, coll=None, s=1.0):
    """The newspaper held open (0.6 x 0.8 m page towards -Y: ZEITUNG, DER PRÄSIDENT IN PANAMA and the photo),
    the back page plain."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.62 * s, 0.01, 0.8 * s), (0, 0.006, 0.4 * s), mat("#E2DAC4", rough=0.85), root, bevel=0,
        coll=coll)
    d = decal(f"{name}_page", f"{P}news.png", (0.6 * s, 0.8 * s), (0, -0.002, 0.4 * s), root, coll=coll, rough=0.85)
    one_sided(d)
    return root


def hat_wip(name, coll=None, s=1.0, progress=0.6, seed=1):
    """The hat being woven, crown up on its wooden form (the way the weavers of Ecuador work, bent over a stand):
    the woven crown (the weave rosette on top), a part of the brim (weave texture on its top face) and loose pale
    straw strands sticking out all around the edge. progress 0..1 = how much of the brim is done. Root at the
    brim's plane, crown along +Z."""
    root = empty(name, (0, 0, 0), None, coll)
    m = mat("#EADCA8", rough=0.72, noise=0.16)
    rb = 0.26 + 0.18 * progress
    cylinder(f"{name}_disc", rb * s, 0.02 * s, (0, 0, 0.0), m, root, verts=32, coll=coll)
    decal(f"{name}_weave", f"{P}weave.png", (2 * rb * s, 2 * rb * s), (0, 0, 0.012 * s), root,
          rot=(D(-90), 0, 0), coll=coll, rough=0.75)
    frustum(f"{name}_crown", 0.25 * s, 0.22 * s, 0.2 * s, (0, 0, 0.1 * s), m, root, verts=24, coll=coll)
    decal(f"{name}_top", f"{P}weave.png", (0.44 * s, 0.44 * s), (0, 0, 0.202 * s), root,
          rot=(D(-90), 0, 0), coll=coll, rough=0.75)
    r = random.Random(seed)
    sm = mat("#F2E6BE", rough=0.7, noise=0.1)
    n = 26
    for k in range(n):
        a = 2 * math.pi * k / n + r.uniform(-0.05, 0.05)
        L = r.uniform(0.12, 0.22) * s
        rr = rb * s + L / 2 - 0.01 * s
        box(f"{name}_strand{k}", (L, 0.008 * s, 0.006 * s), (math.cos(a) * rr, math.sin(a) * rr, 0.0), sm, root,
            rot=(0, D(r.uniform(4, 22)), a), bevel=0, coll=coll)
    return root


def finished_tag(name, coll=None):
    """The tag ECUADORHUT on a short string (card 0.5 x 0.22 m facing -Y, one-sided); root = top of the string."""
    root = empty(name, (0, 0, 0), None, coll)
    cylinder(f"{name}_string", 0.004, 0.16, (0, 0, -0.08), mat("#8A7A5A", rough=0.8), root, verts=6, coll=coll)
    box(f"{name}_card", (0.52, 0.006, 0.24), (0, 0.004, -0.28), mat("#F4ECD6", rough=0.8), root, bevel=0, coll=coll)
    d = decal(f"{name}_d", f"{P}tag_ecuadorhut.png", (0.5, 0.22), (0, -0.002, -0.28), root, coll=coll, rough=0.8)
    one_sided(d)
    return root


def leaf(name, coll=None, s=1.0, col="#4A9A3A"):
    """A young toquilla leaf (palm-like fan on a stalk) held at the stalk's end (root); the fan along -Z... the
    stalk goes up +Z from the root and the pleated fan opens at its top."""
    root = empty(name, (0, 0, 0), None, coll)
    cylinder(f"{name}_stalk", 0.015 * s, 0.7 * s, (0, 0, 0.35 * s), mat("#6A8A3A", rough=0.7), root, verts=6,
             coll=coll)
    m = mat(col, rough=0.6, noise=0.12)
    m2 = mat(hexcol_mul(col, 1.25), rough=0.6, noise=0.1)
    for k in range(11):
        a = D(-70 + k * 14)
        L = 0.55 * s
        box(f"{name}_blade{k}", (0.07 * s, 0.01 * s, L), (math.sin(a) * L / 2, 0, 0.7 * s + math.cos(a) * L / 2),
            m if k % 2 else m2, root, rot=(0, a, 0), bevel=0, coll=coll)
    return root


def strands(name, coll=None, s=1.0, n=14, seed=2):
    """A bundle of pale split straw strands (held in the middle at the root, hanging both ways)."""
    root = empty(name, (0, 0, 0), None, coll)
    r = random.Random(seed)
    m = mat("#F2E6BE", rough=0.7, noise=0.1)
    for k in range(n):
        box(f"{name}_s{k}", (0.008 * s, 0.008 * s, r.uniform(0.6, 0.8) * s),
            (r.uniform(-0.04, 0.04) * s, r.uniform(-0.02, 0.02) * s, -0.2 * s), m, root,
            rot=(D(r.uniform(-6, 6)), D(r.uniform(-6, 6)), 0), bevel=0, coll=coll)
    box(f"{name}_tie", (0.1 * s, 0.06 * s, 0.04 * s), (0, 0, 0.0), mat("#8A3A2A", rough=0.7), root, bevel=0.01,
        coll=coll)
    return root


# =============================================================================== gestures (calm, plausible)
def _sg(side):
    return 1 if side == "L" else -1


def show_finger(ch, f, side="R", on=True):
    ob = bpy.data.objects.get(f"{ch.name}_finger{side}")
    if ob is not None:
        key_visible(ob, max(1, f), on)


def point_at(ch, f, side="R", up=0, out=0, hold_to=None, finger_=True):
    """Points with the index finger: up = degrees upwards, out = degrees outwards (point PAST the camera or at
    something in the set: never straight into the lens)."""
    sg = _sg(side)
    ch.pose(max(1, f - 7), **{"arm" + side: (-18, 0, sg * 4)})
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
    ch.pose(max(1, f - 6), **{"arm" + side: (-20, 0, sg * 5)})
    ch.pose(f, **{"arm" + side: (-72, 0, sg * 38)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-76, 0, sg * 40)})


def hands_back(ch, f):
    ch.pose(f, armL=(24, 0, -14), armR=(24, 0, 14))


def hands_hips(ch, f):
    ch.pose(f, armL=(8, 0, 30), armR=(8, 0, -30))


def ponder(ch, f, tilt=8, hold_to=None):
    """Thinking: arms crossed over the chest (below the face), head tilted."""
    ch.pose(max(1, f - 6), armL=(-30, 0, -10), armR=(-30, 0, 10))
    ch.pose(f, armL=(-72, 0, -52), armR=(-76, 0, 52), neck=(4, tilt, 0))
    if hold_to:
        ch.pose(hold_to, armL=(-74, 0, -50), armR=(-74, 0, 50), neck=(2, -tilt * 0.6, 0))


def shrug(ch, f, hold_=14):
    """A shrug with BOTH arms (open hands out to the sides), shoulders up, head tilted."""
    ch.pose(max(1, f - 5), armL=(-10, 0, 5), armR=(-10, 0, -5))
    ch.pose(f, armL=(-48, 0, 48), armR=(-48, 0, -48), neck=(0, 0, 0))
    key(ch.hips, f, loc=(0, 0, 0.74 * ch.s))
    ch.pose(f + hold_, armL=(-46, 0, 46), armR=(-46, 0, -46), neck=(0, 10, 0))
    key(ch.hips, f + hold_, loc=(0, 0, 0.72 * ch.s))


def nod_no(ch, f, n=2, amp=16, dur=6):
    ch.pose(f, neck=(0, 0, 0))
    for k in range(n):
        ch.pose(f + dur * (2 * k) + dur // 2, neck=(0, 0, amp))
        ch.pose(f + dur * (2 * k + 1) + dur // 2, neck=(0, 0, -amp))
    ch.pose(f + dur * 2 * n + dur // 2, neck=(0, 0, 0))


def cheer_arm(ch, f, side="R"):
    """One arm up in joy (a small wave at the top)."""
    sg = _sg(side)
    ch.pose(max(1, f - 5), **{"arm" + side: (-30, 0, sg * 8)})
    ch.pose(f, **{"arm" + side: (-158, 0, sg * 18)})
    for k in range(3):
        ch.pose(f + 5 + 6 * k, **{"arm" + side: (-158, 0, sg * (8 if k % 2 else 26))})


def wave(ch, f0, f1, side="R", amp=22):
    """A friendly wave: the arm raised to the side of the head (never in front of the face), the hand swings."""
    sg = _sg(side)
    ch.pose(max(1, f0 - 5), **{"arm" + side: (-30, 0, sg * 10)})
    f, k = f0, 0
    while f < f1:
        ch.pose(f, **{"arm" + side: (-150, 0, sg * (14 + (amp if k % 2 else 0)))})
        k += 1
        f += 6
    ch.pose(f1, **{"arm" + side: (-148, 0, sg * 18)})


def fan_face(ch, f0, f1, side="R"):
    """Hot: the hand fans air BESIDE the face (outside the head's silhouette, never over the face)."""
    sg = _sg(side)
    f, k = f0, 0
    while f < f1:
        ch.pose(f, **{"arm" + side: (-104 - (12 if k % 2 else 0), 0, sg * (34 if k % 2 else 46))})
        k += 1
        f += 4


def tip_hat(ch, f, side="R", hold_=10):
    """Tips the hat: the hand rises to the brim at the side of the head, the hat tilts forward a little and comes
    back, the arm goes down again."""
    sg = _sg(side)
    piv = _HATS.get(ch.name)
    ch.pose(max(1, f - 7), **{"arm" + side: (-40, 0, sg * 6)})
    ch.pose(f, **{"arm" + side: (-156, 0, sg * -14)})
    ch.pose(f + hold_, **{"arm" + side: (-154, 0, sg * -12)})
    ch.pose(f + hold_ + 8, **{"arm" + side: (-20, 0, sg * 4)})
    if piv is not None:
        S = ch.s
        key(piv, max(1, f - 1), loc=(0, 0.02 * S, 0.47 * S), rot=(0, 0, 0))
        key(piv, f + 3, loc=(0, 0.0, 0.5 * S), rot=(D(14), D(-6 * sg), 0))
        key(piv, f + hold_, loc=(0, 0.0, 0.5 * S), rot=(D(12), D(-6 * sg), 0))
        key(piv, f + hold_ + 5, loc=(0, 0.02 * S, 0.47 * S), rot=(0, 0, 0))


def show_hat(ch, hat, side, f0, f1, ax=-118, az=20, tilt=-18, loc=(0.0, -0.12, -0.95)):
    """Holds a straw hat up BESIDE the face (the arm forward-up and out to the side: the brim never covers the
    face), the crown upright and turned a little towards the viewer (hold_up keeps it upright); a small bob."""
    a = _sg(side) * az
    keys = [(max(1, f0 - 8), -20, a * 0.3, 0), (f0, ax, a, tilt), (f0 + 6, ax + 6, a, tilt), (f0 + 12, ax - 2, a, tilt)]
    f = f0 + 20
    while f < f1:
        keys.append((f, ax + (4 if (f // 10) % 2 else -2), a, tilt))
        f += 10
    keys.append((f1, ax, a, tilt))
    hold_up(ch, hat, side, keys, loc=loc)


def put_on_hat(ch, hand_hat, side, f0, f1, ax0=-60):
    """Puts the straw hat on: the hand brings the hat (hand_hat, held upright) from the chest up over the head; at
    f1 the hand hat is hidden and the head hat (hat_on) appears in the same place; the arm comes down."""
    S = ch.s
    sg = _sg(side)
    hold_up(ch, hand_hat, side, [(f0, ax0, sg * 20, 0), (f0 + (f1 - f0) // 2, -130, sg * 10, 0),
                                 (f1, -160, sg * -12, 0)], loc=(0.0, -0.05, -0.9))
    ch.pose(f1 + 8, **{"arm" + side: (-60, 0, sg * 4)})
    ch.pose(f1 + 16, **{"arm" + side: (-8, 0, sg * 4)})
    key_visible(hand_hat, 0, True)
    key_visible(hand_hat, f1, False)
    piv = _HATS.get(ch.name)
    if piv is not None:
        key_visible(piv, 0, False)
        key_visible(piv, f1, True)
        key(piv, max(1, f1 - 1), loc=(sg * 0.42 * S, -0.1 * S, 0.66 * S), rot=(0, D(sg * 18), 0))
        key(piv, f1, loc=(sg * 0.4 * S, -0.1 * S, 0.66 * S), rot=(0, D(sg * 18), 0))
        key(piv, f1 + 7, loc=(0, 0.02 * S, 0.47 * S), rot=(0, 0, 0))
        for i in range(7):                          # messy hair tufts: seen until the hat lands, then under it
            tf = bpy.data.objects.get(f"{ch.name}_tuft{i}")
            if tf is not None:
                key_visible(tf, 0, True)
                key_visible(tf, f1, False)


def dig(ch, tool, f0, f1, period=24, seed=1):
    """Shovelling: both hands on the shovel (held in the right hand), the torso bends, the blade goes down into
    the ground and up again with a load (a steady, plausible rhythm)."""
    hold(ch, tool, "R", loc=(0.0, -0.05, -0.95), rot=(D(-60), 0, D(-20)))
    r = random.Random(seed)
    f = f0 + r.randint(0, period // 2)
    while f < f1 + period:
        key(ch.hips, f, rot=(D(24), 0, 0))
        ch.pose(f, armR=(-40, 0, 14), armL=(-60, 0, -14), neck=(-14, 0, 0))
        key(ch.hips, f + period // 2, rot=(D(6), 0, 0))
        ch.pose(f + period // 2, armR=(-70, 0, 10), armL=(-80, 0, -12), neck=(-4, 0, 0))
        f += period


def swing_pick(ch, tool, f0, f1, period=26, seed=2):
    """A pickaxe swing: raised over the shoulder (behind the head, never over the face), then down to the ground."""
    hold(ch, tool, "R", loc=(0.0, -0.05, -0.95), rot=(0, 0, 0))
    r = random.Random(seed)
    f = f0 + r.randint(0, period // 3)
    while f < f1 + period:
        ch.pose(f, armR=(-170, 0, 8), armL=(-150, 0, -8), neck=(-6, 0, 0))
        key(ch.hips, f, rot=(D(-4), 0, 0))
        ch.pose(f + period // 2, armR=(-40, 0, -10), armL=(-46, 0, 10), neck=(-14, 0, 0))
        key(ch.hips, f + period // 2, rot=(D(22), 0, 0))
        f += period


def weave_hands(ch, f0, f1, period=8, lean_=14):
    """Weaving at the stand: both hands forward at the brim (chest height of the seated weaver), small quick
    alternating moves, the head bent over the work."""
    f, k = f0, 0
    while f < f1 + period:
        a = -78 if k % 2 else -86
        b = -86 if k % 2 else -78
        ch.pose(f, armL=(a, 0, -22), armR=(b, 0, 22), neck=(lean_, 0, 0))
        k += 1
        f += period // 2


def lean(ch, f, deg=14):
    key(ch.hips, f, rot=(D(deg), 0, 0))
