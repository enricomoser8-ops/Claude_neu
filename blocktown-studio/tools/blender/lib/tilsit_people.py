"""Characters of the Tilsit 1807 world: NAPOLEON (the hero of this story), Marshal BERTHIER, French line
SOLDIERS, and the RABBITS of the hunt (with a hop helper).

    from lib import tilsit_people as TP
    napo = TP.make_napoleon((x, y, z), rot_z, face="proud")
    TP.hand_in_coat(napo, f)                    # the famous pose (right hand in the waistcoat)
    b = TP.make_berthier((x, y, z), rot_z, face="smile")
    s = TP.make_soldier("Sold1", 1, (x, y, z), rot_z, musket=True)      # same k = same soldier
    TP.salute(s, f)                              # right hand to the shako
    rab = TP.rabbit("Rab3", (x, y, z), rot_z, seed=3, face="charge")
    TP.hop(rab, f0, f1, p0, p1, hop_frames=8)

Textures: tools/textures/make_textures_tilsit.py (ti_napo_*, ti_berth_*, ti_sold_*, face_ti_*, ti_rabbit_*).
There is no fixed hero in this studio: the historic main person of each story is the blocky hero.
"""
import math
import random

from . import core as _core
from .core import box, cylinder, empty, sphere, mat, key, smooth
from .rig import body, nearest, short_hair, shoes, belt, shirt_collar, hold
from .tex import decal

D = math.radians
P = "ti_"
# expressions drawn by make_textures_tilsit.py: keep both lists identical
NAPO_EXPRS = ["neutral", "proud", "smirk", "shock", "scared", "determined", "closed", "smile"]
BERTH_EXPRS = ["neutral", "proud", "smile", "shock", "determined", "closed"]
SOLD_EXPRS = ["neutral", "determined", "smile", "shock", "closed"]
SKINS = ["#F2C9A6", "#E8B48A", "#F0C090", "#D9A07A"]
HAIRS = ["#2A1A10", "#5A3420", "#8A5A30", "#141414"]
GOLD = "#E3B23C"
BLACK = "#16161A"


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


def _boots(ch, cuff=True):
    """Black riding boots: glossy shoes (tall) + a turned-down cuff ring below the knee."""
    shoes(ch, upper=BLACK, sole="#0E0E10", lace=BLACK, toe="#202026", boot=True)
    if cuff:
        S = ch.s
        for side in ("L", "R"):
            box(f"{ch.name}_bootcuff{side}", (0.4 * S, 0.41 * S, 0.08 * S), (0, 0, -0.3 * S),
                mat("#2A2A30", rough=0.25, spec=0.7), ch.limbs["leg" + side], bevel=0.02 * S, coll=ch.coll)


def cockade(name, loc, parent, coll, s, rot=(0, 0, 0)):
    """French cockade (blue centre, white, red ring) with a gold loop, facing -Y of its parent."""
    c = empty(name, loc, parent, coll)
    c.rotation_euler = rot
    for k, (col, r) in enumerate((("#D8302A", 0.085), ("#F4F2EC", 0.06), ("#24408E", 0.035))):
        cylinder(f"{name}_{k}", r * s, 0.012 * s, (0, -0.006 * k * s, 0), mat(col, rough=0.6), c,
                 rot=(D(90), 0, 0), verts=16, coll=coll)
    box(f"{name}_loop", (0.03 * s, 0.01 * s, 0.16 * s), (0, -0.02 * s, 0.06 * s), mat(GOLD, metal=0.8, rough=0.3),
        c, bevel=0, coll=coll)
    return c


def bicorne(ch, sideways=True, plume=False, gold_edge=False):
    """Black felt bicorne in 3D: a crown, two upturned flaps meeting in points, a cockade. sideways=True: worn
    'en bataille' with the points over the shoulders (Napoleon); False: front to back (Berthier)."""
    S = ch.s
    nm = ch.name
    felt = mat("#141418", rough=0.55)
    hat = empty(f"{nm}_hat", (0, 0.01 * S, 0.5 * S), ch.neck, ch.coll)
    hat.rotation_euler = (0, 0, 0 if sideways else D(90))
    box(f"{nm}_hatcrown", (0.6 * S, 0.5 * S, 0.16 * S), (0, 0, 0.05 * S), felt, hat, bevel=0.06 * S, coll=ch.coll)
    if not sideways:                                                 # front to back: fill the gap between the
        box(f"{nm}_hatfill", (0.9 * S, 0.38 * S, 0.33 * S), (0, 0, 0.19 * S), felt, hat,  # flaps (seen edge-on
            bevel=0.04 * S, coll=ch.coll)                            # they read as two antennae otherwise)
    for sy in (-1, 1):                                               # the two flaps, front and back
        box(f"{nm}_hatflap{sy}", (0.98 * S, 0.06 * S, 0.3 * S), (0, sy * 0.15 * S, 0.17 * S), felt, hat,
            rot=(D(-sy * 14), 0, 0), bevel=0.025 * S, coll=ch.coll)
        for sx in (-1, 1):                                           # the points
            box(f"{nm}_hatpt{sy}{sx}", (0.2 * S, 0.07 * S, 0.16 * S), (sx * 0.5 * S, sy * 0.13 * S, 0.11 * S), felt,
                hat, rot=(D(-sy * 14), D(sx * 32), 0), bevel=0.02 * S, coll=ch.coll)
        box(f"{nm}_hattop{sy}", (0.6 * S, 0.07 * S, 0.1 * S), (0, sy * 0.1 * S, 0.33 * S), felt, hat,
            rot=(D(-sy * 30), 0, 0), bevel=0.03 * S, coll=ch.coll)
        if gold_edge:
            box(f"{nm}_hatgold{sy}", (0.98 * S, 0.065 * S, 0.035 * S), (0, sy * 0.19 * S, 0.31 * S),
                mat(GOLD, metal=0.8, rough=0.3), hat, rot=(D(-sy * 14), 0, 0), bevel=0, coll=ch.coll)
        if plume:                                                    # marshal's white feather trim
            for k in range(7):
                sphere(f"{nm}_hatplume{sy}{k}", 0.055 * S, ((-0.42 + k * 0.14) * S, sy * 0.2 * S, 0.33 * S),
                       mat("#F4F2EC", rough=0.9), hat, segs=8, coll=ch.coll)
    cockade(f"{nm}_cockade", (0.3 * S, -0.2 * S, 0.24 * S), hat, ch.coll, S, rot=(D(14), 0, 0))
    ch.hat = hat
    return hat


# =============================================================================== Napoleon
def make_napoleon(loc=(0, 0, 0), rot_z=0.0, coll=None, face="proud", name="Napoleon"):
    """Napoleon in 1807: grey redingote over the green chasseur uniform (red collar), white waistcoat and
    breeches, black riding boots, black bicorne worn sideways, dark short hair with a forelock, clean-shaven."""
    ch = body(name, 0.96, "#F0C8A4", _torso("napo"), arm=f"{P}napo_sleeve.png", leg=f"{P}napo_leg.png",
              top="#8A8C90", pants_top="#ECE6D8", faces=("ti_napo", NAPO_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    S = ch.s
    grey = mat("#8A8C90", rough=0.7, noise=0.05)
    short_hair(ch, "#2A1E16")
    box(f"{name}_forelock", (0.16 * S, 0.06 * S, 0.1 * S), (-0.06 * S, -0.255 * S, 0.47 * S), mat("#2A1E16", rough=0.7),
        ch.neck, rot=(0, D(-20), 0), bevel=0.02 * S, coll=coll)
    bicorne(ch, sideways=True)
    box(f"{name}_coatcollar", (0.66 * S, 0.34 * S, 0.12 * S), (0, 0.04 * S, 0.76 * S), grey, ch.hips,
        bevel=0.04 * S, coll=coll)                                   # turned-down collar of the redingote
    box(f"{name}_redcollar", (0.36 * S, 0.24 * S, 0.1 * S), (0, -0.04 * S, 0.8 * S), mat("#C8302A", rough=0.6),
        ch.hips, bevel=0.03 * S, coll=coll)
    for sx in (-1, 1):                                               # coat skirts over the breeches
        box(f"{name}_skirt{sx}", (0.36 * S, 0.4 * S, 0.34 * S), (sx * 0.2 * S, 0.02 * S, -0.12 * S), grey, ch.hips,
            bevel=0.04 * S, coll=coll)
    for side in ("L", "R"):                                          # epaulette-less shoulders: a seam band
        box(f"{name}_shband{side}", (0.37 * S, 0.38 * S, 0.06 * S), (0, 0, 0.02 * S), mat("#7A7C80", rough=0.7),
            ch.limbs["arm" + side], bevel=0.02 * S, coll=coll)
    _boots(ch)
    return _start(ch, face)


def hand_in_coat(ch, f, hold_to=None):
    """Napoleon's pose: right hand slipped into the waistcoat, left arm behind the back, chin up."""
    ch.pose(f, armR=(-30, 0, 24), armL=(10, 0, -3), neck=(-6, 0, 0))     # hand flat on the chest, not sticking out
    if hold_to:
        ch.pose(hold_to, armR=(-28, 0, 24), armL=(8, 0, -3), neck=(-5, 0, 3))


# =============================================================================== Berthier
def make_berthier(loc=(0, 0, 0), rot_z=0.0, coll=None, face="proud", name="Berthier"):
    """Marshal Berthier: dark blue coat with gold embroidery, white sash, white breeches, black boots,
    bicorne worn front to back with white feather trim and a gold edge, curly brown hair at the sides."""
    ch = body(name, 1.0, "#E8B48A", _torso("berth"), arm=f"{P}berth_sleeve.png", leg=f"{P}berth_leg.png",
              top="#1C2A5A", pants_top="#ECE6D8", faces=("ti_berth", BERTH_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    S = ch.s
    hair = mat("#5A3A22", rough=0.8)
    short_hair(ch, "#5A3A22")
    for sx in (-1, 1):                                               # side curls
        sphere(f"{name}_curl{sx}", 0.09 * S, (sx * 0.3 * S, 0.02 * S, 0.36 * S), hair, ch.neck, segs=10, coll=coll)
    bicorne(ch, sideways=False, plume=True, gold_edge=True)
    shirt_collar(ch, "#F4F2EC")
    gold = mat(GOLD, metal=0.8, rough=0.3)
    for side, sx in (("L", 1), ("R", -1)):                           # gold epaulettes with fringes
        ep = ch.limbs["arm" + side]
        box(f"{name}_epau{side}", (0.42 * S, 0.42 * S, 0.06 * S), (0, 0, 0.05 * S), gold, ep, bevel=0.02 * S,
            coll=coll)
        for k in range(5):
            box(f"{name}_fringe{side}{k}", (0.05 * S, 0.05 * S, 0.12 * S),
                (sx * 0.19 * S, (-0.16 + k * 0.08) * S, -0.03 * S), gold, ep, bevel=0, coll=coll)
    bt = box(f"{name}_baton", (0.06 * S, 0.06 * S, 0.4 * S), (0, 0, 0), mat("#24408E", rough=0.4), None,
             bevel=0.02 * S, coll=coll)                              # marshal's baton (blue, gold ends)
    for z in (-0.2, 0.2):
        box(f"{name}_baton{z}", (0.07 * S, 0.07 * S, 0.04 * S), (0, 0, z * S), mat(GOLD, metal=0.8, rough=0.3), bt,
            bevel=0.01 * S, coll=coll)
    hold(ch, bt, "L", loc=(0.0, -0.05, -0.85), rot=(D(80), 0, 0))
    _boots(ch)
    return _start(ch, face)


# =============================================================================== soldiers
def make_soldier(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="determined", musket=False):
    """French line infantryman (same k = same man): blue coat, white crossbelts, black shako with a brass plate
    and a red pompom, white breeches, black gaiters, a moustache; musket=True: musket on the left shoulder."""
    r = random.Random(k * 7 + 3)
    ch = body(name, r.uniform(1.0, 1.08), SKINS[k % len(SKINS)], _torso("sold"), arm=f"{P}sold_sleeve.png",
              leg=f"{P}sold_leg.png", top="#24407A", pants_top="#ECE6D8", faces=("ti_sold", SOLD_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    S = ch.s
    short_hair(ch, HAIRS[r.randrange(len(HAIRS))])
    shako = empty(f"{name}_shako", (0, 0.0, 0.5 * S), ch.neck, coll)
    box(f"{name}_shakob", (0.6 * S, 0.54 * S, 0.44 * S), (0, 0, 0.2 * S), mat(BLACK, rough=0.45), shako,
        bevel=0.04 * S, coll=coll)
    box(f"{name}_shakotop", (0.64 * S, 0.58 * S, 0.06 * S), (0, 0, 0.43 * S), mat("#24242A", rough=0.3, spec=0.6),
        shako, bevel=0.02 * S, coll=coll)
    box(f"{name}_visor", (0.56 * S, 0.18 * S, 0.04 * S), (0, -0.33 * S, 0.0), mat(BLACK, rough=0.15, spec=0.8),
        shako, rot=(D(-12), 0, 0), bevel=0.02 * S, coll=coll)
    box(f"{name}_plate", (0.22 * S, 0.02 * S, 0.2 * S), (0, -0.28 * S, 0.2 * S), mat("#D8A848", metal=0.85, rough=0.3),
        shako, bevel=0.03 * S, coll=coll)
    box(f"{name}_band", (0.62 * S, 0.56 * S, 0.05 * S), (0, 0, 0.36 * S), mat("#C8302A", rough=0.6), shako,
        bevel=0.01 * S, coll=coll)
    sphere(f"{name}_pompom", 0.08 * S, (0, -0.22 * S, 0.53 * S), mat("#D8302A", rough=0.9), shako, segs=10, coll=coll)
    cockade(f"{name}_cockade", (0, -0.29 * S, 0.37 * S), shako, coll, S * 0.6)
    for sx in (-1, 1):                                               # chinscales
        box(f"{name}_chin{sx}", (0.03 * S, 0.06 * S, 0.3 * S), (sx * 0.3 * S, -0.08 * S, -0.08 * S),
            mat("#C8A050", metal=0.8, rough=0.35), shako, bevel=0, coll=coll)
    belt(ch, "#F1ECE0", buckle="#C8A050")
    box(f"{name}_pouch", (0.4 * S, 0.12 * S, 0.24 * S), (0.1 * S, 0.24 * S, 0.12 * S), mat(BLACK, rough=0.4),
        ch.hips, bevel=0.03 * S, coll=coll)                          # cartridge box on the back
    for side in ("L", "R"):
        box(f"{name}_gaiter{side}", (0.39 * S, 0.4 * S, 0.06 * S), (0, 0, -0.36 * S), mat(BLACK, rough=0.5),
            ch.limbs["leg" + side], bevel=0.01 * S, coll=coll)
    shoes(ch, upper=BLACK, sole="#0E0E10", lace=BLACK, toe="#202026")
    if musket:
        m = make_musket(f"{name}_musket", coll)
        hold(ch, m, "L", loc=(0.0, 0.05, -0.8), rot=(D(-8), 0, 0))
        ch.pose(1, armL=(-12, 0, 4))
        ch.musket = m
    return _start(ch, face)


def make_musket(name, coll=None):
    """Musket with bayonet (origin at the hand: stock below, barrel up)."""
    root = empty(name, (0, 0, 0), coll=coll)
    box(f"{name}_stock", (0.07, 0.12, 0.5), (0, 0.02, -0.18), mat("#5A3A20", rough=0.6), root, bevel=0.015,
        coll=coll)
    box(f"{name}_barrel", (0.035, 0.035, 1.15), (0, 0, 0.62), mat("#9AA2AC", metal=0.8, rough=0.3), root, bevel=0,
        coll=coll)
    box(f"{name}_bay", (0.018, 0.018, 0.42), (0.02, 0, 1.38), mat("#C8CED6", metal=0.9, rough=0.2), root, bevel=0,
        coll=coll)
    box(f"{name}_sling", (0.012, 0.02, 0.9), (0, 0.07, 0.35), mat("#F1ECE0", rough=0.8), root, bevel=0, coll=coll)
    return root


def salute(ch, f, hold_to=None, side="R"):
    """Military salute: hand to the temple (rigid arm), back straight, chin up."""
    sg = 1 if side == "R" else -1
    ch.pose(f - 5, **{"arm" + side: (-20, 0, -sg * 3)})
    ch.pose(f, **{"arm" + side: (-125, 0, sg * 60)}, neck=(-4, 0, 0))
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-124, 0, sg * 60)})


# =============================================================================== rabbits
RABBIT_COLS = ["#8A7A66", "#9A8670", "#7A6A58", "#A89480", "#6E5E4E", "#B4A48E"]


def rabbit(name, loc=(0, 0, 0), rot_z=0.0, coll=None, seed=0, s=0.8, face="calm"):
    """Small blocky rabbit (faces local -Y): body, white belly, head with a face decal (calm | charge), long
    ears with pink insides (one sometimes bent), front paws, long hind feet, round white tail. Pivots
    "<name>_head" and "<name>_ear{L,R}" for small motions. Returns the root."""
    r = random.Random(seed * 17 + 1)
    col = RABBIT_COLS[r.randrange(len(RABBIT_COLS))]
    fur = mat(col, rough=0.85, noise=0.12)
    light = mat("#F1ECE0", rough=0.85)
    pink = mat("#F0A0B0", rough=0.7)
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    b = empty(f"{name}_bodyp", (0, 0, 0), root, coll)
    box(f"{name}_body", (0.3 * s, 0.42 * s, 0.28 * s), (0, 0.04 * s, 0.2 * s), fur, b, bevel=0.08 * s, coll=coll)
    box(f"{name}_belly", (0.2 * s, 0.3 * s, 0.05 * s), (0, 0.0, 0.065 * s), light, b, bevel=0.02 * s, coll=coll)
    sphere(f"{name}_tail", 0.07 * s, (0, 0.27 * s, 0.24 * s), light, b, segs=10, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_hind{sx}", (0.09 * s, 0.24 * s, 0.07 * s), (sx * 0.1 * s, 0.1 * s, 0.035 * s), fur, b,
            bevel=0.03 * s, coll=coll)
        box(f"{name}_paw{sx}", (0.07 * s, 0.08 * s, 0.12 * s), (sx * 0.08 * s, -0.15 * s, 0.06 * s), fur, b,
            bevel=0.025 * s, coll=coll)
    head = empty(f"{name}_head", (0, -0.15 * s, 0.32 * s), b, coll)
    box(f"{name}_skull", (0.28 * s, 0.24 * s, 0.24 * s), (0, -0.04 * s, 0.06 * s), fur, head, bevel=0.07 * s,
        coll=coll)
    box(f"{name}_cheeks", (0.2 * s, 0.06 * s, 0.1 * s), (0, -0.155 * s, 0.0), light, head, bevel=0.03 * s, coll=coll)
    faces = {}
    for e in ("calm", "charge"):
        d = decal(f"{name}_face_{e}", f"{P}rabbit_{e}.png", (0.26 * s, 0.208 * s), (0, -0.168 * s, 0.07 * s), head,
                  coll=coll, rough=0.5)
        faces[e] = d
        _core.key_visible(d, 0, e == face)
    bent = r.random() < 0.35
    for side, sx in (("L", 1), ("R", -1)):
        ep = empty(f"{name}_ear{side}", (sx * 0.07 * s, 0.0, 0.17 * s), head, coll)
        ep.rotation_euler = (D(-8), D(sx * 12), 0)
        box(f"{name}_ear{side}_o", (0.07 * s, 0.035 * s, 0.26 * s), (0, 0, 0.13 * s), fur, ep, bevel=0.02 * s,
            coll=coll)
        box(f"{name}_ear{side}_i", (0.04 * s, 0.01 * s, 0.2 * s), (0, -0.019 * s, 0.13 * s), pink, ep, bevel=0,
            coll=coll)
        if bent and side == "R":
            ep.rotation_euler = (D(50), D(-30), 0)                   # one floppy ear (variety)
    return root


def rabbit_face(rab, f, e):
    """Shows the rabbit face e ("calm" or "charge") from frame f on."""
    import bpy
    for k in ("calm", "charge"):
        d = bpy.data.objects.get(f"{rab.name}_face_{k}")
        if d is not None:
            _core.key_visible(d, f, k == e)


def hop(rab, f0, f1, p0, p1, hop_frames=8, h=0.22, ears=True):
    """The rabbit hops from p0 to p1 between f0 and f1 (facing its direction of travel): little arcs of height
    h, nose down on landing, ears trailing back in the air. Goes on 30 frames past the cut (no stop at the cut)."""
    rz = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
    n_cut = getattr(_core, "SHOT_N", None)
    if n_cut and f1 >= n_cut - 2 and f1 > f0:
        ext = 30
        p1 = tuple(b + (b - a) / (f1 - f0) * ext for a, b in zip(p0, p1))
        f1 = f1 + ext
    body_p = None
    for ch in rab.children:
        if ch.name.endswith("_bodyp"):
            body_p = ch
    f = f0
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0)
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t
        key(rab, f, loc=(x, y, z), rot=(0, 0, rz))
        fm = f + hop_frames // 2
        if fm <= f1:
            tm = (fm - f0) / max(1, f1 - f0)
            key(rab, fm, loc=(p0[0] + (p1[0] - p0[0]) * tm, p0[1] + (p1[1] - p0[1]) * tm, z + h), rot=(0, 0, rz))
        if body_p is not None:
            key(body_p, f, rot=(D(8), 0, 0))
            if fm <= f1:
                key(body_p, fm, rot=(D(-14), 0, 0))
        f += hop_frames
    smooth(rab)
    if ears:
        import bpy
        for side, sx in (("L", 1), ("R", -1)):
            ep = bpy.data.objects.get(f"{rab.name}_ear{side}")
            if ep is None:
                continue
            f = f0
            while f <= f1:
                key(ep, f, rot=(D(-8), D(sx * 12), 0))
                key(ep, f + hop_frames // 2, rot=(D(35), D(sx * 18), 0))
                f += hop_frames
    return rab


def swarm(prefix, n, center, spread, target, f0, f1, coll=None, seed=1, face="charge", s=0.8, stop=0.9,
          hop_frames=8):
    """n rabbits scattered around center (spread = (dx, dy)), all hopping towards target and stopping at
    `stop` of the way (so they gather around it), out of phase. Returns the list of roots."""
    r = random.Random(seed)
    out = []
    for k in range(n):
        p0 = (center[0] + r.uniform(-spread[0], spread[0]), center[1] + r.uniform(-spread[1], spread[1]), center[2])
        ang = r.uniform(0, 2 * math.pi)
        rad = r.uniform(0.5, 1.6)
        tgt = (target[0] + math.cos(ang) * rad, target[1] + math.sin(ang) * rad, target[2])
        p1 = tuple(a + (b - a) * stop for a, b in zip(p0, tgt))
        rab = rabbit(f"{prefix}{k}", p0, _core.look_rot(p0, p1), coll=coll, seed=seed * 100 + k,
                     s=s * r.uniform(0.85, 1.15), face=face)
        st = f0 + r.randint(0, hop_frames - 1)
        hop(rab, st, f1, p0, p1, hop_frames=hop_frames + r.choice((-1, 0, 0, 1)), h=r.uniform(0.16, 0.28))
        out.append(rab)
    return out
