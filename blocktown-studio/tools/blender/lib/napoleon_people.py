"""Characters of the NAPOLEON KLEIN world (videos/08-napoleon "Napoleon war nicht klein"):

NAPOLEON (the hero: his Tilsit outfit, ti_napo_* textures: grey redingote over the green coat with the red
collar, white breeches, black boots, the black bicorne worn sideways; normal height, scale NAPO_S; faces
face_nk_napo_*), two GENERALS (k = 0 dark blue with gold, bicorne front to back with a white plume, grey hair;
k = 1 bottle green, brown moustache), the line SOLDIERS (blue coat, white crossbelts, shako with a plain brass plate
and a red pompom; corporal=True: the sleeve with two plain stripes), the GUARDS (the very tall grenadiers, scale
GUARD_S = 1.25: tall black bearskin hats, red epaulettes, big moustaches), the English CARTOONIST (curly ginger
hair, brown tailcoat), the PRINTER (apron, a folded paper hat), the LONDONERS (k = 0 gentleman with a top hat, k = 1
lady with a bonnet and a long dress, k = 2 newsboy with a flat cap, k = 3 worker), the DOCTOR (black coat, dark curly
hair) and an ordinary FRENCHMAN (brown coat, round hat, scale FRA_S, a little smaller than Napoleon).

    from lib import napoleon_people as NP
    na = NP.make_napoleon((x, y, z), rot_z, face="proud")
    NP.act(na, 1, n, seed=3, changes=[(12, "smile")])      # alive + face changes + blinks that respect them
    gestures: point_at, arm_down, present, hands_back, hand_in_coat, shrug, cheer_arm, laugh_back, salute, write,
              nod_no, seated
    props: rod (5 Fuß 2 Zoll: length ROD_EN or ROD_FR), plate, notebook, quill, newspaper, framed, wreath, piece,
           mug, sheet

No flags, no tricolour (the cockades are plain black with a gold loop), no weapons. Every hat is parented to the
neck. Napoleon is dignified: proud, smiling, determined; the caricature is the only "tiny angry" Napoleon.
Textures: tools/textures/make_textures_napoleon.py (nk_*), tools/textures/make_textures_tilsit.py (ti_napo_*).
"""
import math
import random

from . import kit as K
from .core import box, cylinder, cone, empty, sphere, mat, key, key_visible
from .rig import body, nearest, short_hair, shoes, frustum, bumpy, hexcol_mul, hair_curly, hold
from .tex import decal, image_mat

D = math.radians
P = "nk_"
# expressions drawn by make_textures_napoleon.py: keep the lists identical
NAPO_EXPRS = ["neutral", "proud", "smirk", "shock", "determined", "closed", "smile", "talk", "laugh", "curious"]
GEN_EXPRS = ["neutral", "smile", "talk", "closed", "laugh", "excited", "determined", "proud", "curious", "shock",
             "smirk", "worried"]
NAPO_S = 0.98                                # Napoleon (head top at 1.98 * s = 1,68 m on the board)
GUARD_S = 1.25                               # the guards: everybody next to them looks small
FRA_S = 0.88                                 # an ordinary Frenchman (about 1,51 m on the board; 15.12.: was
                                             # 0.955 = only 3 cm less than Napoleon, not visible; 0.94 still read
                                             # as the same height: now about half a head-block smaller)
GOLD = "#E3B23C"
BLACK = "#16161A"
SKINS = ["#F2C9A6", "#E8B48A", "#F0C090", "#D9A07A"]
HAIRS = ["#2A1A10", "#5A3420", "#8A5A30", "#141414"]


def _torso(nm, pre=P):
    return (f"{pre}{nm}_front.png", f"{pre}{nm}_back.png", f"{pre}{nm}_side.png")


def _plain(png, col):
    """A copy of a ti_napo_* texture with every green and red pixel replaced by `col` (registered in the texture
    cache under "nk_plain_<png>" and packed into the blend). The Tilsit green coat with red piping next to the
    white waistcoat reads as a tricolour: in this video Napoleon wears a plain cream front and grey cuffs."""
    import bpy
    import numpy as np
    from . import tex as T
    nm = "nk_plain_" + png
    if nm in T._IMG and T._IMG[nm].name in bpy.data.images:
        return nm
    src = T.img(png)
    size = tuple(getattr(src, "size", ()) or ())
    if len(size) < 2 or not size[0]:                 # no pixels (mock check without Blender): keep the original
        return png
    w, h = size
    px = np.empty(w * h * 4, dtype=np.float32)
    src.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    r, g, b = px[:, 0], px[:, 1], px[:, 2]
    hit = ((g > r + 0.08) & (g > b + 0.02)) | ((r > g + 0.2) & (r > b + 0.2))
    px[hit, 0], px[hit, 1], px[hit, 2] = col
    im = bpy.data.images.new(nm, w, h, alpha=True)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    T._IMG[nm] = im
    return nm


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


def head_top(loc, s):
    """World height of the top of the head (no hat) of a character standing at loc."""
    return loc[2] + 1.98 * s


BLINKABLE = ("neutral", "smile", "worried", "determined", "talk", "curious", "proud")


def act(ch, f0, f1, seed=5, look=True, changes=(), blink=True, idle=True):
    """Never frozen (kit.alive: breathing, weight shifts, glances) + face changes [(frame, expr), ...] + blinks
    that never undo a face change. idle=False for a character whose hips are animated otherwise (walk, bow)."""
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


# =============================================================================== hats and hair
def _neck_hat(ch, nm="hat", z=0.5):
    return empty(f"{ch.name}_{nm}", (0, 0.01 * ch.s, z * ch.s), ch.neck, ch.coll)


def black_cockade(name, loc, parent, coll, s, rot=(0, 0, 0)):
    """A plain black cockade with a gold loop (no national colours)."""
    c = empty(name, loc, parent, coll)
    c.rotation_euler = rot
    cylinder(f"{name}_r", 0.08 * s, 0.014 * s, (0, 0, 0), mat("#222228", rough=0.7), c, rot=(D(90), 0, 0), verts=16,
             coll=coll)
    box(f"{name}_loop", (0.03 * s, 0.01 * s, 0.16 * s), (0, -0.012 * s, 0.05 * s), mat(GOLD, metal=0.8, rough=0.3), c,
        bevel=0, coll=coll)
    return c


def bicorne(ch, sideways=True, plume=False, gold_edge=False):
    """The black felt bicorne in 3D: a crown, two upturned flaps meeting in points, a black cockade. sideways=True:
    points over the shoulders (Napoleon); False: front to back (the generals)."""
    S = ch.s
    nm = ch.name
    felt = mat("#141418", rough=0.55)
    hat = _neck_hat(ch)
    hat.rotation_euler = (0, 0, 0 if sideways else D(90))
    box(f"{nm}_hatcrown", (0.6 * S, 0.5 * S, 0.16 * S), (0, 0, 0.05 * S), felt, hat, bevel=0.06 * S, coll=ch.coll)
    if not sideways:
        box(f"{nm}_hatfill", (0.9 * S, 0.38 * S, 0.33 * S), (0, 0, 0.19 * S), felt, hat, bevel=0.04 * S, coll=ch.coll)
    for sy in (-1, 1):
        box(f"{nm}_hatflap{sy}", (0.98 * S, 0.06 * S, 0.3 * S), (0, sy * 0.15 * S, 0.17 * S), felt, hat,
            rot=(D(-sy * 14), 0, 0), bevel=0.025 * S, coll=ch.coll)
        for sx in (-1, 1):
            box(f"{nm}_hatpt{sy}{sx}", (0.2 * S, 0.07 * S, 0.16 * S), (sx * 0.5 * S, sy * 0.13 * S, 0.11 * S), felt,
                hat, rot=(D(-sy * 14), D(sx * 32), 0), bevel=0.02 * S, coll=ch.coll)
        box(f"{nm}_hattop{sy}", (0.6 * S, 0.07 * S, 0.1 * S), (0, sy * 0.1 * S, 0.33 * S), felt, hat,
            rot=(D(-sy * 30), 0, 0), bevel=0.03 * S, coll=ch.coll)
        if gold_edge:
            box(f"{nm}_hatgold{sy}", (0.98 * S, 0.065 * S, 0.035 * S), (0, sy * 0.19 * S, 0.31 * S),
                mat(GOLD, metal=0.8, rough=0.3), hat, rot=(D(-sy * 14), 0, 0), bevel=0, coll=ch.coll)
        if plume:
            for k in range(7):
                sphere(f"{nm}_hatplume{sy}{k}", 0.055 * S, ((-0.42 + k * 0.14) * S, sy * 0.2 * S, 0.33 * S),
                       mat("#F4F2EC", rough=0.9), hat, segs=8, coll=ch.coll)
    black_cockade(f"{nm}_cockade", (0.3 * S, -0.2 * S, 0.24 * S), hat, ch.coll, S, rot=(D(14), 0, 0))
    ch.hat = hat
    return hat


def shako(ch):
    """The line infantry shako: black body, a plain brass lozenge plate, a red pompom, chinscales, no cockade."""
    S = ch.s
    nm = ch.name
    g = _neck_hat(ch, "shako", 0.5)
    box(f"{nm}_shakob", (0.6 * S, 0.54 * S, 0.44 * S), (0, 0, 0.2 * S), mat(BLACK, rough=0.45), g, bevel=0.04 * S,
        coll=ch.coll)
    box(f"{nm}_shakotop", (0.64 * S, 0.58 * S, 0.06 * S), (0, 0, 0.43 * S), mat("#24242A", rough=0.3, spec=0.6), g,
        bevel=0.02 * S, coll=ch.coll)
    box(f"{nm}_visor", (0.56 * S, 0.18 * S, 0.04 * S), (0, -0.33 * S, 0.0), mat(BLACK, rough=0.15, spec=0.8), g,
        rot=(D(-12), 0, 0), bevel=0.02 * S, coll=ch.coll)
    box(f"{nm}_plate", (0.16 * S, 0.02 * S, 0.16 * S), (0, -0.28 * S, 0.2 * S), mat("#D8A848", metal=0.85, rough=0.3),
        g, rot=(0, D(45), 0), bevel=0.02 * S, coll=ch.coll)
    box(f"{nm}_band", (0.62 * S, 0.56 * S, 0.05 * S), (0, 0, 0.36 * S), mat("#B8302A", rough=0.6), g, bevel=0.01 * S,
        coll=ch.coll)
    sphere(f"{nm}_pompom", 0.08 * S, (0, -0.22 * S, 0.53 * S), mat("#D8302A", rough=0.9), g, segs=10, coll=ch.coll)
    for sx in (-1, 1):
        box(f"{nm}_chin{sx}", (0.03 * S, 0.06 * S, 0.3 * S), (sx * 0.3 * S, -0.08 * S, -0.08 * S),
            mat("#C8A050", metal=0.8, rough=0.35), g, bevel=0, coll=ch.coll)
    ch.hat = g
    return g


def bearskin(ch):
    """The guard's tall black bearskin: a bumpy fur column wider at the top, a red patch at the back, white cords,
    a red plume on the left side, a plain brass plate in front."""
    S = ch.s
    nm = ch.name
    g = _neck_hat(ch, "bear", 0.48)
    fur = mat("#141216", rough=0.95, noise=0.3, pscale=0.3)
    b = frustum(f"{nm}_bear", 0.31 * S, 0.36 * S, 0.74 * S, (0, 0.0, 0.37 * S), fur, g, verts=18, coll=ch.coll)
    bumpy(b, 0.02 * S, 0.06)
    top = sphere(f"{nm}_beartop", 0.36 * S, (0, 0, 0.74 * S), fur, g, segs=14, coll=ch.coll)
    top.scale = (1.0, 1.0, 0.45)
    bumpy(top, 0.02 * S, 0.06)
    box(f"{nm}_bearpatch", (0.22 * S, 0.04 * S, 0.22 * S), (0, 0.35 * S, 0.62 * S), mat("#B8302A", rough=0.7), g,
        rot=(D(-6), 0, 0), bevel=0.02 * S, coll=ch.coll)
    box(f"{nm}_bearplate", (0.26 * S, 0.03 * S, 0.2 * S), (0, -0.3 * S, 0.14 * S), mat("#D8A848", metal=0.85,
                                                                                     rough=0.3),
        g, rot=(D(4), 0, 0), bevel=0.03 * S, coll=ch.coll)
    for k in range(3):
        box(f"{nm}_bearcord{k}", (0.66 * S, 0.66 * S, 0.025 * S), (0, 0, (0.28 + k * 0.05) * S), mat("#F2EEE4",
                                                                                                rough=0.7),
            g, rot=(D(6), 0, 0), bevel=0.01 * S, coll=ch.coll)
    p = cone(f"{nm}_plume", 0.06 * S, 0.5 * S, (0.33 * S, 0.0, 0.74 * S), mat("#C8282A", rough=0.8), g, verts=8,
             coll=ch.coll)
    bumpy(p, 0.012 * S, 0.1)
    box(f"{nm}_bearchin", (0.66 * S, 0.06 * S, 0.04 * S), (0, -0.06 * S, -0.18 * S), mat("#C8A050", metal=0.8,
                                                                                       rough=0.35),
        g, rot=(D(-20), 0, 0), bevel=0.01 * S, coll=ch.coll)
    ch.hat = g
    return g


def epaulettes(ch, col="#C8282A", fringe=True):
    S = ch.s
    for side, sx in (("L", 1), ("R", -1)):
        ep = ch.limbs["arm" + side]
        box(f"{ch.name}_epau{side}", (0.42 * S, 0.42 * S, 0.07 * S), (0, 0, 0.05 * S), mat(col, rough=0.6), ep,
            bevel=0.02 * S, coll=ch.coll)
        if fringe:
            for k in range(5):
                box(f"{ch.name}_fringe{side}{k}", (0.05 * S, 0.05 * S, 0.14 * S),
                    (sx * 0.19 * S, (-0.16 + k * 0.08) * S, -0.04 * S), mat(col, rough=0.6), ep, bevel=0, coll=ch.coll)


def top_hat(ch, col="#1C1C22"):
    S = ch.s
    g = _neck_hat(ch, "tophat", 0.5)
    cylinder(f"{ch.name}_tophat_b", 0.27 * S, 0.5 * S, (0, 0, 0.27 * S), mat(col, rough=0.4, spec=0.6), g, verts=20,
             coll=ch.coll)
    cylinder(f"{ch.name}_tophat_br", 0.42 * S, 0.04 * S, (0, 0, 0.03 * S), mat(col, rough=0.4), g, verts=20,
             coll=ch.coll)
    cylinder(f"{ch.name}_tophat_band", 0.275 * S, 0.07 * S, (0, 0, 0.1 * S), mat("#5A3A22", rough=0.6), g, verts=20,
             coll=ch.coll)
    ch.hat = g
    return g


def round_hat(ch, col="#3A3028"):
    S = ch.s
    g = _neck_hat(ch, "roundhat", 0.5)
    cylinder(f"{ch.name}_rhat_b", 0.29 * S, 0.24 * S, (0, 0, 0.12 * S), mat(col, rough=0.7), g, verts=20,
             coll=ch.coll)
    cylinder(f"{ch.name}_rhat_br", 0.46 * S, 0.04 * S, (0, 0, 0.02 * S), mat(col, rough=0.7), g, verts=20,
             coll=ch.coll)
    ch.hat = g
    return g


def flat_cap(ch, col="#5A5048"):
    S = ch.s
    g = _neck_hat(ch, "cap", 0.5)
    box(f"{ch.name}_capb", (0.62 * S, 0.56 * S, 0.12 * S), (0, 0.02 * S, 0.05 * S), mat(col, rough=0.8), g,
        bevel=0.05 * S, coll=ch.coll)
    box(f"{ch.name}_capv", (0.5 * S, 0.2 * S, 0.04 * S), (0, -0.34 * S, 0.0), mat(hexcol_mul(col, 0.8), rough=0.8), g,
        rot=(D(-8), 0, 0), bevel=0.02 * S, coll=ch.coll)
    ch.hat = g
    return g


def bonnet(ch, col="#F2E8D2", ribbon="#C85A6A"):
    S = ch.s
    # 15.12.: smaller and set back on the head (the old brim hung over the face like a giant white box)
    g = _neck_hat(ch, "bonnet", 0.46)
    box(f"{ch.name}_bonb", (0.58 * S, 0.5 * S, 0.22 * S), (0, 0.1 * S, 0.1 * S), mat(col, rough=0.8), g,
        bevel=0.08 * S, coll=ch.coll)
    box(f"{ch.name}_bonbrim", (0.64 * S, 0.08 * S, 0.3 * S), (0, -0.14 * S, 0.12 * S), mat(col, rough=0.8), g,
        rot=(D(-35), 0, 0), bevel=0.03 * S, coll=ch.coll)
    box(f"{ch.name}_bonrib", (0.6 * S, 0.52 * S, 0.05 * S), (0, 0.1 * S, 0.02 * S), mat(ribbon, rough=0.6), g,
        bevel=0.02 * S, coll=ch.coll)
    ch.hat = g
    return g


def paper_hat(ch):
    S = ch.s
    g = _neck_hat(ch, "phat", 0.52)
    pm = mat("#F2EEE2", rough=0.8)
    for sy in (-1, 1):
        box(f"{ch.name}_phat{sy}", (0.62 * S, 0.04 * S, 0.3 * S), (0, sy * 0.08 * S, 0.1 * S), pm, g,
            rot=(D(-sy * 18), 0, 0), bevel=0.01 * S, coll=ch.coll)
    ch.hat = g
    return g


def finger(ch, side="R"):
    """A pointing index finger on the hand (hidden; shown by point_at). 15.12.: it continues the arm (along -Z of
    the arm, out of the front of the fist); before it stuck out sideways and read as a raised thumb / a single digit
    up when the arm pointed forward."""
    S = ch.s
    f = box(f"{ch.name}_finger{side}", (0.065 * S, 0.065 * S, 0.3 * S), (0, -0.1 * S, -0.95 * S), ch.m_skin,
            ch.limbs["arm" + side], bevel=0.02 * S, coll=ch.coll)
    key_visible(f, 0, False)
    return f


def robe(ch, png, r_top=0.42, r_bot=0.56, depth=0.68):
    S = ch.s
    m = image_mat(png, alpha=False, rough=0.8)
    return frustum(f"{ch.name}_robe", r_bot * S, r_top * S, depth * S, (0, 0, (0.06 - depth / 2) * S), m, ch.hips,
                   coll=ch.coll)


def _boots(ch, col=BLACK):
    shoes(ch, upper=col, sole="#0E0E10", lace=col, toe=hexcol_mul(col, 1.3) if col != BLACK else "#202026",
          boot=True)


# =============================================================================== the characters
def make_napoleon(loc=(0, 0, 0), rot_z=0.0, coll=None, face="proud", name="Napo", hat=True, s=NAPO_S):
    """Napoleon: grey redingote over the green coat (red collar), white breeches, black riding boots, dark short
    hair with a forelock, clean-shaven, the black bicorne worn sideways (hat=False: bareheaded)."""
    cream, grey_ = (0.93, 0.90, 0.83), (0.52, 0.53, 0.55)
    ch = body(name, s, "#F0C8A4", (_plain("ti_napo_front.png", cream), "ti_napo_back.png", "ti_napo_side.png"),
              arm=_plain("ti_napo_sleeve.png", grey_), leg="ti_napo_leg.png",
              top="#8A8C90", pants_top="#ECE6D8", faces=(f"{P}napo", NAPO_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    S = ch.s
    grey = mat("#8A8C90", rough=0.7, noise=0.05)
    short_hair(ch, "#2A1E16")
    box(f"{name}_forelock", (0.16 * S, 0.06 * S, 0.1 * S), (-0.06 * S, -0.255 * S, 0.47 * S), mat("#2A1E16", rough=0.7),
        ch.neck, rot=(0, D(-20), 0), bevel=0.02 * S, coll=coll)
    if hat:
        bicorne(ch, sideways=True)
    box(f"{name}_coatcollar", (0.66 * S, 0.34 * S, 0.12 * S), (0, 0.04 * S, 0.76 * S), grey, ch.hips, bevel=0.04 * S,
        coll=coll)
    box(f"{name}_redcollar", (0.36 * S, 0.24 * S, 0.1 * S), (0, -0.04 * S, 0.8 * S), mat("#C8302A", rough=0.6),
        ch.hips, bevel=0.03 * S, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_skirt{sx}", (0.36 * S, 0.4 * S, 0.34 * S), (sx * 0.2 * S, 0.02 * S, -0.12 * S), grey, ch.hips,
            bevel=0.04 * S, coll=coll)
    for side in ("L", "R"):
        box(f"{name}_shband{side}", (0.37 * S, 0.38 * S, 0.06 * S), (0, 0, 0.02 * S), mat("#7A7C80", rough=0.7),
            ch.limbs["arm" + side], bevel=0.02 * S, coll=coll)
    _boots(ch)
    for side in ("L", "R"):
        box(f"{name}_bootcuff{side}", (0.4 * S, 0.41 * S, 0.08 * S), (0, 0, -0.3 * S),
            mat("#2A2A30", rough=0.25, spec=0.7), ch.limbs["leg" + side], bevel=0.02 * S, coll=coll)
    finger(ch, "R")
    finger(ch, "L")
    return _start(ch, face)


def make_general(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """k = 0: dark blue coat with gold, grey hair, bicorne front to back with a white plume and a gold edge;
    k = 1: bottle green, brown hair and moustache, plain bicorne front to back. Gold epaulettes."""
    k = k % 2
    ch = body(name, [1.04, 1.02][k], ["#E8B48A", "#F0C4A0"][k], _torso(f"gen{k}"), arm=f"{P}gen{k}_sleeve.png",
              leg=f"{P}gen{k}_leg.png", top=["#1E2C5A", "#24483A"][k], pants_top="#ECE6D8",
              faces=(f"{P}gen{k}", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, ["#B8B4AC", "#5A3A22"][k])
    bicorne(ch, sideways=False, plume=k == 0, gold_edge=k == 0)
    epaulettes(ch, GOLD)
    _boots(ch)
    finger(ch, "R")
    return _start(ch, face)


def make_soldier(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", corporal=False):
    """A line infantryman (same k = same man): blue coat, white crossbelts, the shako, a small pack; no musket.
    corporal=True: the sleeves with two plain stripes."""
    r = random.Random(k * 7 + 3)
    arm = f"{P}sold_cpl_sleeve.png" if corporal else f"{P}sold_sleeve.png"
    ch = body(name, r.uniform(1.0, 1.06), SKINS[k % len(SKINS)], _torso("sold"), arm=arm, leg=f"{P}sold_leg.png",
              top="#26408A", pants_top="#EEE8DC", faces=(f"{P}sold{k % 4}", GEN_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    S = ch.s
    short_hair(ch, HAIRS[r.randrange(len(HAIRS))])
    shako(ch)
    box(f"{name}_pack", (0.5 * S, 0.22 * S, 0.4 * S), (0, 0.29 * S, 0.46 * S), mat("#6A5038", rough=0.85, noise=0.1),
        ch.hips, bevel=0.06 * S, coll=coll)
    cylinder(f"{name}_roll", 0.08 * S, 0.5 * S, (0, 0.3 * S, 0.72 * S), mat("#8A8A90", rough=0.9), ch.hips,
             rot=(0, D(90), 0), verts=10, coll=coll)
    shoes(ch, upper=BLACK, sole="#0E0E10", lace=BLACK, toe="#202026")
    finger(ch, "R")
    return _start(ch, face)


def make_guard(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", s=GUARD_S):
    """A guard: very tall (s = 1.25), the bearskin, red epaulettes with fringes, big moustache (painted)."""
    k = k % 2
    ch = body(name, s, SKINS[(k + 1) % len(SKINS)], _torso("guard"), arm=f"{P}guard_sleeve.png",
              leg=f"{P}guard_leg.png", top="#1C2A58", pants_top="#EEE8DC", faces=(f"{P}guard{k}", GEN_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, ["#141414", "#4A2A18"][k])
    bearskin(ch)
    epaulettes(ch, "#C8282A")
    S = ch.s
    box(f"{name}_belt", (0.765 * S, 0.385 * S, 0.07 * S), (0, 0, 0.04 * S), mat("#F2EEE4", rough=0.6), ch.hips,
        bevel=0.01 * S, coll=coll)
    shoes(ch, upper=BLACK, sole="#0E0E10", lace=BLACK, toe="#202026")
    return _start(ch, face)


def make_cartoonist(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smirk", name="Cart"):
    """The English cartoonist: curly ginger hair, freckles, brown tailcoat, mustard waistcoat, white cravat."""
    ch = body(name, 1.0, "#F2C9A6", _torso("cart"), arm=f"{P}cart_sleeve.png", leg=f"{P}cart_leg.png",
              top="#6A4428", pants_top="#D8C49A", faces=(f"{P}cart", GEN_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    hair_curly(ch, "#C8602A", seed=3, big=1.05)
    shoes(ch, upper="#5A3420", sole="#2A1A10", lace="#5A3420", toe="#6A4028", boot=True)
    finger(ch, "R")
    return _start(ch, face)


def make_printer(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Printer"):
    ch = body(name, 1.06, "#E8B890", _torso("print"), arm=f"{P}print_sleeve.png", leg=f"{P}print_leg.png",
              top="#EEE8DA", pants_top="#6A6A70", faces=(f"{P}print", GEN_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    short_hair(ch, "#5A4A3A")
    paper_hat(ch)
    shoes(ch, upper="#2A1E14", sole="#1A1410", lace="#2A1E14", toe="#3A2A1A")
    return _start(ch, face)


def make_londoner(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile"):
    """k = 0 gentleman (top hat), k = 1 lady (bonnet, long dress), k = 2 newsboy (flat cap), k = 3 worker (cap)."""
    k = k % 4
    S = [1.04, 0.98, 0.78, 1.04][k]
    skin = ["#F0C8A4", "#F2C9A6", "#E8B48A", "#D9A07A"][k]
    top = ["#2E5A3A", "#8AB0D8", "#7A5A3A", "#EEE6D4"][k]
    pants = ["#C8B48A", "#8AB0D8", "#5A5048", "#4A4038"][k]
    ch = body(name, S, skin, _torso(f"lon{k}"), arm=f"{P}lon{k}_sleeve.png", leg=f"{P}lon{k}_leg.png", top=top,
              pants_top=pants, faces=(f"{P}lon{k}", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    if k == 0:
        short_hair(ch, "#8A8680")
        top_hat(ch)
        shoes(ch, upper=BLACK, sole="#0E0E10", lace=BLACK, toe="#202026", boot=True)
    elif k == 1:
        hair_curly(ch, "#6A3A1E", seed=5, big=0.95)
        bonnet(ch)
        robe(ch, f"{P}lon1_skirt.png")
        shoes(ch, upper="#5A2A3A", sole="#2A1A1E", lace="#5A2A3A", toe="#6A3A4A")
    else:
        short_hair(ch, ["#3A2A1A", "#2A2018"][k - 2])
        flat_cap(ch, ["#5A5048", "#4A4A52"][k - 2])
        shoes(ch, upper="#3A2A1A", sole="#1A1410", lace="#3A2A1A", toe="#4A3420")
    finger(ch, "R")
    return _start(ch, face)


def make_doctor(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Doc"):
    """The doctor (1821): black tailcoat, grey waistcoat, white cravat, dark curly hair."""
    ch = body(name, 1.02, "#E8B48A", _torso("doc"), arm=f"{P}doc_sleeve.png", leg=f"{P}doc_leg.png", top="#22222A",
              pants_top="#1E1E24", faces=(f"{P}doc", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    hair_curly(ch, "#2A1E18", seed=7, big=0.95)
    shoes(ch, upper=BLACK, sole="#0E0E10", lace=BLACK, toe="#202026")
    finger(ch, "R")
    return _start(ch, face)


def make_frenchman(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", name="Fra", hat=False):
    """An ordinary Frenchman of the time (a little smaller than Napoleon): brown coat, ochre waistcoat, moustache;
    hat=True: a round hat (off for the measuring board)."""
    ch = body(name, FRA_S, "#E8B48A", _torso("fra"), arm=f"{P}fra_sleeve.png", leg=f"{P}fra_leg.png", top="#6A5038",
              pants_top="#5E5A50", faces=(f"{P}fra", GEN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, "#3A2A1A")
    if hat:
        round_hat(ch)
    shoes(ch, upper="#3A2A1A", sole="#1A1410", lace="#3A2A1A", toe="#4A3420")
    return _start(ch, face)


# =============================================================================== props
def rod(name, length, coll=None, plate_png=None):
    """A wooden measuring rod 5 Fuß 2 Zoll long (length = ROD_EN or ROD_FR of the world): the scale image
    nk_rod.png stretched on its front (-Y), brass ends. Origin at the BOTTOM end, the rod along +Z."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.07, 0.05, length), (0, 0, length / 2), mat("#C89A5A", rough=0.6, noise=0.08), root,
        bevel=0.008, coll=coll)
    d = decal(f"{name}_scale", f"{P}rod.png", (0.066, length - 0.02), (0, -0.027, length / 2), root, coll=coll,
              rough=0.6)
    for sl in d.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    for z in (0.015, length - 0.015):
        box(f"{name}_end{z:.2f}", (0.08, 0.06, 0.03), (0, 0, z), mat("#C8A048", rough=0.3, metal=0.8), root, bevel=0.005,
            coll=coll)
    if plate_png:
        d = decal(f"{name}_plate", plate_png, (0.5, 0.12), (0, -0.03, length * 0.45), root, coll=coll, rough=0.6)
        for sl in d.material_slots:
            if sl.material is not None:
                sl.material.use_backface_culling = True
    return root


def plate(name, png, loc, rot_z=0.0, size=(0.9, 0.22), coll=None):
    """A small plate (ENGLAND / FRANKREICH) on a wooden backing, facing -Y before rot_z."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    box(f"{name}_b", (size[0] + 0.06, 0.04, size[1] + 0.06), (0, 0.02, 0), mat("#6A4424", rough=0.7), root,
        bevel=0.01, coll=coll)
    d = decal(f"{name}_d", png, size, (0, -0.005, 0), root, coll=coll, rough=0.6)
    for sl in d.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return root


def notebook(name, coll=None):
    """An open notebook (0.3 x 0.4 m, page nk_note.png facing -Y), held at its bottom edge."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_cover", (0.32, 0.02, 0.42), (0, 0.012, 0.2), mat("#5A2A22", rough=0.6), root, bevel=0.005, coll=coll)
    d = decal(f"{name}_page", f"{P}note.png", (0.3, 0.4), (0, -0.001, 0.2), root, coll=coll, rough=0.8)
    for sl in d.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return root


def quill(name, coll=None):
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_shaft", (0.012, 0.012, 0.28), (0, 0, 0.1), mat("#F2EEE4", rough=0.6), root, bevel=0, coll=coll)
    box(f"{name}_vane", (0.05, 0.006, 0.18), (0.015, 0, 0.16), mat("#F4F2EC", rough=0.8), root, rot=(0, D(-8), 0),
        bevel=0, coll=coll)
    return root


def newspaper(name, coll=None, s=1.0):
    """A newspaper sheet (0.6 x 0.8 m x s, nk_paper.png facing -Y, plain back), held at its bottom middle."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.6 * s, 0.006, 0.8 * s), (0, 0.006, 0.4 * s), mat("#E8E2D2", rough=0.85), root, bevel=0,
        coll=coll)
    d = decal(f"{name}_d", f"{P}paper.png", (0.6 * s, 0.8 * s), (0, -0.0, 0.4 * s), root, coll=coll, rough=0.85)
    for sl in d.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return root


def sheet(name, coll=None, s=1.0, png=None):
    """A printed caricature sheet (0.5 x 0.65 m x s) facing -Y, origin at its middle."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_b", (0.5 * s, 0.006, 0.65 * s), (0, 0.006, 0), mat("#E8E2D2", rough=0.85), root, bevel=0, coll=coll)
    d = decal(f"{name}_d", png or f"{P}caric.png", (0.5 * s, 0.65 * s), (0, -0.0, 0), root, coll=coll, rough=0.85)
    for sl in d.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return root


def framed(name, coll=None, s=1.0):
    """The big caricature in a black frame (1.0 x 1.3 m x s) with a hanging cord, origin at the top middle (the
    nail)."""
    root = empty(name, (0, 0, 0), None, coll)
    fm = mat("#1E1A1E", rough=0.4)
    box(f"{name}_frame", (1.12 * s, 0.06, 1.42 * s), (0, 0.03, -0.71 * s - 0.12), fm, root, bevel=0.02, coll=coll)
    d = decal(f"{name}_d", f"{P}caric.png", (1.0 * s, 1.3 * s), (0, -0.005, -0.71 * s - 0.12), root, coll=coll,
              rough=0.6)
    for sl in d.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    for sx in (-1, 1):
        box(f"{name}_cord{sx}", (0.012, 0.012, 0.32), (sx * 0.2 * s, 0.03, -0.1), mat("#8A7A60"), root,
            rot=(0, D(sx * 55), 0), bevel=0, coll=coll)
    return root


def wreath(name, coll=None, r=0.34):
    """A golden laurel wreath (a ring of small leaves), origin at its centre, lying flat."""
    root = empty(name, (0, 0, 0), None, coll)
    gm = mat("#E3B23C", rough=0.3, metal=0.85)
    for k in range(18):
        a = 2 * math.pi * k / 18
        if abs(math.cos(a) + 1.0) < 0.15:
            continue                                          # open at the back
        lf = box(f"{name}_leaf{k}", (0.1, 0.05, 0.03), (r * math.cos(a), r * math.sin(a), 0.0), gm, root,
                 rot=(D(25), 0, a + D(90)), bevel=0.012, coll=coll)
        lf.scale = (1.0, 1.0, 1.0)
    return root


def piece(name, col="#2A4A9A", coll=None, s=1.0):
    """A wooden army piece for the map table (a small block with a rounded top)."""
    root = empty(name, (0, 0, 0), None, coll)
    m = mat(col, rough=0.4, noise=0.04)
    box(f"{name}_b", (0.09 * s, 0.06 * s, 0.07 * s), (0, 0, 0.035 * s), m, root, bevel=0.012 * s, coll=coll)
    sphere(f"{name}_k", 0.03 * s, (0, 0, 0.085 * s), m, root, segs=10, coll=coll)
    return root


def mug(name, coll=None):
    root = empty(name, (0, 0, 0), None, coll)
    cylinder(f"{name}_b", 0.06, 0.14, (0, 0, 0.07), mat("#9A9EA6", rough=0.35, metal=0.6), root, verts=12, coll=coll)
    box(f"{name}_h", (0.02, 0.06, 0.08), (0.07, 0, 0.07), mat("#9A9EA6", rough=0.35, metal=0.6), root, bevel=0,
        coll=coll)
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
    """Points forward (at the viewer when he faces the camera): arm forward, the index finger shows."""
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


def hands_back(ch, f):
    ch.pose(f, armL=(24, 0, -14), armR=(24, 0, 14))


def hand_in_coat(ch, f, hold_to=None):
    """Napoleon's pose: right hand flat in the waistcoat, left arm behind the back, chin up."""
    ch.pose(f, armR=(-30, 0, 24), armL=(10, 0, -3), neck=(-6, 0, 0))
    if hold_to:
        ch.pose(hold_to, armR=(-28, 0, 24), armL=(8, 0, -3), neck=(-5, 0, 3))


def shrug(ch, f, hold_=14):
    ch.pose(f - 5, armL=(-10, 0, 5), armR=(-10, 0, -5))
    ch.pose(f, armL=(-48, 0, 48), armR=(-48, 0, -48), neck=(0, 0, 0))
    key(ch.hips, f, loc=(0, 0, 0.74 * ch.s))
    ch.pose(f + hold_, armL=(-46, 0, 46), armR=(-46, 0, -46), neck=(0, 10, 0))
    key(ch.hips, f + hold_, loc=(0, 0, 0.72 * ch.s))


def cheer_arm(ch, f, side="R", n=3):
    """One arm up in joy (a small wave at the top)."""
    sg = _sg(side)
    ch.pose(f - 5, **{"arm" + side: (-30, 0, sg * 8)})
    ch.pose(f, **{"arm" + side: (-158, 0, sg * 18)})
    for k in range(n):
        ch.pose(f + 5 + 6 * k, **{"arm" + side: (-158, 0, sg * (8 if k % 2 else 26))})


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


def hold_rod(ch, rd, side, armx, grip, f=1):
    """Holds a rod (origin at its bottom end, along +Z) upright in the hand, gripped `grip` metres above its
    bottom; the arm forward at armx degrees (the bottom must not go below the floor: armx about -50)."""
    S = ch.s
    ch.pose(f, **{"arm" + side: (armx, 0, 0)})
    a = D(-armx)                                    # up in the arm's frame = Rx(-armx) (0, 0, 1)
    up_y, up_z = -math.sin(a), math.cos(a)
    hold(ch, rd, side, loc=(0.0, -0.05 - grip * up_y / S, -0.8 - grip * up_z / S), rot=(a, 0, 0))
    return rd


def salute(ch, f, hold_to=None, side="R"):
    sg = 1 if side == "R" else -1
    ch.pose(f - 5, **{"arm" + side: (-20, 0, -sg * 3)})
    ch.pose(f, **{"arm" + side: (-125, 0, sg * 60)}, neck=(-4, 0, 0))
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-124, 0, sg * 60)})


def write(ch, f0, f1, side="R", base=(-62, 0, 14), every=4):
    """Small writing / drawing strokes of the hand (the arm wiggles a few degrees)."""
    sg = _sg(side)
    f, k = f0, 0
    while f <= f1:
        ch.pose(f, **{"arm" + side: (base[0] + (3 if k % 2 else -2), base[1], sg * (base[2] + (4 if k % 3 else 0)))})
        f += every
        k += 1


def nod_no(ch, f, n=2, amp=16, dur=6):
    ch.pose(f, neck=(0, 0, 0))
    for k in range(n):
        ch.pose(f + dur * (2 * k) + dur // 2, neck=(0, 0, amp))
        ch.pose(f + dur * (2 * k + 1) + dur // 2, neck=(0, 0, -amp))
    ch.pose(f + dur * 2 * n + dur // 2, neck=(0, 0, 0))


def stand_tall(ch, f, hold_to=None):
    """Standing straight at attention (measured): arms down along the body, chin level."""
    ch.pose(f, armL=(2, 0, 2), armR=(2, 0, -2), neck=(0, 0, 0))
    if hold_to:
        ch.pose(hold_to, armL=(2, 0, 2), armR=(2, 0, -2), neck=(0, 0, 0))
