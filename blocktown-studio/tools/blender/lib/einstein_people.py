"""Characters of the EINSTEIN 1919-1922 world (videos/05-einstein): ALBERT EINSTEIN (the hero: wild grey-white
hair, bushy grey moustache, rumpled grey suit with a waistcoat and a chalk smudge), MILEVA (dark hair in a bun,
cream blouse, long dark skirt), their sons HANS ALBERT (about 15, tweed jacket, knickerbockers) and EDUARD
(about 9, sailor suit), STUDENTS (k = 0..3), the POSTMAN, the TELEGRAM BOY of the ship, the BANK MESSENGER,
ship CREW, PASSENGERS (k = 0..1) and ZURICH people (k = 0..1); the gestures of this story (finger up, shrug, pat
the empty pockets, sign a paper, count coins, read and show a paper, point at the viewer, wink, chalk writing).

    from lib import einstein_people as EP
    ein = EP.make_einstein((x, y, z), rot_z, face="sly")
    EP.act(ein, 1, n, seed=3, changes=[(12, "surprised")])   # alive + faces + blinks that respect the changes
    EP.seated(ein, 1, n + 30, seat_h)                          # after act(..., idle=False) and K.sit()
    mil = EP.make_mileva((x, y, z), rot_z, face="smile")
    hans, edu = EP.make_hans(...), EP.make_edu(...)
    s = EP.make_student("St0", 0, (x, y, z), rot_z)            p = EP.make_postman(...)
    t = EP.make_telegram_boy(...)   b = EP.make_bank_messenger(...)   c = EP.make_crew(...)
    v = EP.make_passenger("Pa0", 0, ...)                        z = EP.make_local("Zu0", 1, ...)

Textures: tools/textures/make_textures_einstein.py (ae_ein_*, ae_mil_*, ae_hans_*, ae_edu_*, ae_stu0..3_*,
ae_post_*, ae_tele_*, ae_bank_*, ae_crew_*, ae_pas0..1_*, ae_zur0..1_*, face_ae_*). Every hat is parented to the
neck: it never floats. Every prop is held in a hand (rig.hold) or lies on something.
"""
import math
import random

import bpy

from . import kit as K
from .core import box, cylinder, cone, empty, sphere, mat, key, smooth, linear, key_visible
from .rig import body, nearest, short_hair, shoes, hold, frustum, bumpy, bun, hair_bowl, glasses, shirt_collar
from .tex import decal, image_mat

D = math.radians
P = "ae_"
# expressions drawn by make_textures_einstein.py: keep the lists identical
EIN_EXPRS = ["neutral", "smile", "happy", "laugh", "thinking", "sly", "surprised", "wink", "talk", "closed",
             "curious", "proud", "sad", "worried", "excited"]
MIL_EXPRS = ["neutral", "smile", "laugh", "sad", "worried", "suspicious", "shock", "curious", "talk", "closed",
             "excited", "proud"]
KID_EXPRS = ["neutral", "smile", "excited", "laugh", "shock", "curious", "closed", "sad", "worried", "suspicious"]
GEN_EXPRS = ["neutral", "smile", "excited", "laugh", "shock", "curious", "talk", "closed", "worried", "suspicious"]
SKINS = ["#F4D0B4", "#F0C8A4", "#E8BC98", "#F2CCAE", "#E0B08A"]
HAIR_W = ("#E6E4DE", "#C8C6C0", "#D8D6D0")          # Einstein's hair: off-white and greys (never pure white)
EIN_GREY = "#8C8E96"


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


BLINKABLE = ("neutral", "smile", "sad", "worried", "proud", "suspicious", "talk", "curious", "thinking", "sly",
             "happy", "excited")


def act(ch, f0, f1, seed=5, look=True, changes=(), blink=True, idle=True):
    """Never frozen (kit.alive: breathing, weight shifts, glances) + face changes [(frame, expr), ...] + blinks
    that never undo a face change. idle=False for a character whose hips are animated otherwise (sitting): no
    breathing / weight-shift keys on the hips then (use seated() for a light breath)."""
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
    while f < f1:
        key(ch.hips, f, loc=(0, 0, seat_h + 0.02 * S + (0.008 * S if up else 0.0)), rot=(0, 0, 0))
        ch.pose(f, legL=(-90, 0, 0), legR=(-90, 0, 0))
        up = not up
        f += 24
    return ch


def sit_down(ch, f, seat_h):
    """Sits at frame f for the rest of the shot: K.sit + arms resting forward."""
    K.sit(ch, f, seat_h=seat_h)
    return ch


# =============================================================================== hair, moustache, details
def einstein_hair(ch, seed=3):
    """The famous wild hair: a grey-white cap on top and fluffy lumps standing out at the sides, the top and the
    back (bumpy spheres), a few wisps; the forehead and the face stay free."""
    r = random.Random(seed)
    S = ch.s
    ms = [mat(c, rough=0.85, noise=0.12) for c in HAIR_W]
    box(f"{ch.name}_hcap", (0.62 * S, 0.54 * S, 0.12 * S), (0, 0.03 * S, 0.55 * S), ms[0], ch.neck, bevel=0.05 * S,
        coll=ch.coll)
    lumps = [(-0.33, 0.0, 0.4, 0.13), (0.33, 0.0, 0.4, 0.13), (-0.36, 0.12, 0.28, 0.12), (0.36, 0.12, 0.28, 0.12),
             (-0.3, -0.08, 0.52, 0.11), (0.3, -0.08, 0.52, 0.11), (-0.16, -0.08, 0.63, 0.13),
             (0.14, -0.04, 0.65, 0.14), (0.0, 0.12, 0.66, 0.14), (-0.18, 0.24, 0.5, 0.13), (0.18, 0.24, 0.5, 0.13),
             (0.0, 0.3, 0.36, 0.13), (-0.02, -0.14, 0.61, 0.1)]
    for k, (x, y, z, rad) in enumerate(lumps):
        sp = sphere(f"{ch.name}_hl{k}", rad * S, (x * S, y * S, z * S), ms[k % 3], ch.neck, segs=12, coll=ch.coll)
        sp.scale = (1.0 + r.uniform(-0.1, 0.15), 1.0 + r.uniform(-0.1, 0.1), 0.85 + r.uniform(-0.1, 0.1))
        bumpy(sp, 0.025, 0.25)
    for k, (x, y, z, rx, ry) in enumerate(((-0.42, 0.05, 0.36, 0, -50), (0.42, 0.05, 0.36, 0, 50),
                                           (-0.2, 0.05, 0.72, -10, -25), (0.22, 0.1, 0.72, 8, 28),
                                           (0.0, 0.25, 0.7, 30, 0))):
        c = cone(f"{ch.name}_hw{k}", 0.05 * S, 0.16 * S, (x * S, y * S, z * S), ms[(k + 1) % 3], ch.neck,
                 rot=(D(rx), D(ry), 0), verts=5, coll=ch.coll)
        c.name = f"{ch.name}_hw{k}"
    return ch


def moustache3d(ch, col="#B0B2B8"):
    """The bushy grey moustache in relief, over the drawn one (under the nose, above the mouth)."""
    S = ch.s
    m = mat(col, rough=0.8, noise=0.12)
    box(f"{ch.name}_must", (0.24 * S, 0.045 * S, 0.05 * S), (0, -0.272 * S, 0.232 * S), m, ch.neck, bevel=0.018 * S,
        coll=ch.coll)
    for sx in (-1, 1):
        box(f"{ch.name}_must{sx}", (0.07 * S, 0.04 * S, 0.045 * S), (sx * 0.125 * S, -0.268 * S, 0.218 * S), m,
            ch.neck, rot=(0, D(-22 * sx), 0), bevel=0.014 * S, coll=ch.coll)


def finger(ch, side="R"):
    """An index finger on the hand (hidden; point_at / finger_up show it): sticks out along the arm."""
    S = ch.s
    f = box(f"{ch.name}_finger{side}", (0.09 * S, 0.09 * S, 0.2 * S), (0, -0.04 * S, -0.88 * S), ch.m_skin,
            ch.limbs["arm" + side], bevel=0.03 * S, coll=ch.coll)
    key_visible(f, 0, False)
    return f


def skirt3d(ch, png, r_top=0.44, r_bot=0.54, depth=0.66):
    """A long skirt down to the ankles (painted cloth), on the hips."""
    S = ch.s
    m = image_mat(png, alpha=False, rough=0.8)
    return frustum(f"{ch.name}_skirt", r_bot * S, r_top * S, depth * S, (0, 0, (0.06 - depth / 2) * S), m, ch.hips,
                   coll=ch.coll)


def _neck_hat(ch, nm):
    S = ch.s
    return empty(f"{ch.name}_{nm}", (0, 0, 0.52 * S), ch.neck, ch.coll)


def boater(ch, col="#E8D49A", band="#2E3A5A"):
    S = ch.s
    g = _neck_hat(ch, "hat")
    cylinder(f"{ch.name}_hat_crown", 0.3 * S, 0.16 * S, (0, 0, 0.08 * S), mat(col, rough=0.8, noise=0.1), g,
             verts=20, coll=ch.coll)
    cylinder(f"{ch.name}_hat_band", 0.305 * S, 0.05 * S, (0, 0, 0.04 * S), mat(band, rough=0.6), g, verts=20,
             coll=ch.coll)
    cylinder(f"{ch.name}_hat_brim", 0.45 * S, 0.025 * S, (0, 0, 0.005 * S), mat(col, rough=0.8, noise=0.1), g,
             verts=24, coll=ch.coll)
    ch.hat = g
    return g


def cloche(ch, col="#C87A8A", band="#5A2A3A"):
    S = ch.s
    g = _neck_hat(ch, "hat")
    sp = sphere(f"{ch.name}_hat_dome", 0.33 * S, (0, 0.02 * S, 0.0), mat(col, rough=0.7), g, segs=16, coll=ch.coll)
    sp.scale = (1.0, 1.0, 0.7)
    frustum(f"{ch.name}_hat_brim", 0.36 * S, 0.33 * S, 0.06 * S, (0, 0.02 * S, -0.06 * S), mat(col, rough=0.7), g,
            verts=20, coll=ch.coll)
    cylinder(f"{ch.name}_hat_band", 0.335 * S, 0.04 * S, (0, 0.02 * S, 0.0), mat(band, rough=0.6), g, verts=20,
             coll=ch.coll)
    ch.hat = g
    return g


def peaked_cap(ch, col="#2A3E6E", band=None, visor="#1A1A1E"):
    """Uniform cap (postman, crew, messenger): round flat crown, band, shiny visor at the front."""
    S = ch.s
    g = _neck_hat(ch, "hat")
    cylinder(f"{ch.name}_hat_crown", 0.34 * S, 0.12 * S, (0, 0.02 * S, 0.06 * S), mat(col, rough=0.6), g, verts=20,
             coll=ch.coll)
    cylinder(f"{ch.name}_hat_band", 0.31 * S, 0.08 * S, (0, 0.02 * S, -0.02 * S), mat(band or col, rough=0.6), g,
             verts=20, coll=ch.coll)
    box(f"{ch.name}_hat_visor", (0.4 * S, 0.2 * S, 0.03 * S), (0, -0.3 * S, -0.05 * S), mat(visor, rough=0.2), g,
        rot=(D(12), 0, 0), bevel=0.02 * S, coll=ch.coll)
    ch.hat = g
    return g


def pillbox(ch, col="#A8282E", trim="#D8B048"):
    S = ch.s
    g = _neck_hat(ch, "hat")
    cylinder(f"{ch.name}_hat_box", 0.2 * S, 0.16 * S, (0.06 * S, 0.0, 0.06 * S), mat(col, rough=0.5), g,
             rot=(0, D(10), 0), verts=16, coll=ch.coll)
    cylinder(f"{ch.name}_hat_trim", 0.205 * S, 0.035 * S, (0.06 * S, 0.0, 0.0), mat(trim, metal=0.6, rough=0.3), g,
             rot=(0, D(10), 0), verts=16, coll=ch.coll)
    ch.hat = g
    return g


def flat_cap(ch, col="#5A5048"):
    S = ch.s
    g = _neck_hat(ch, "hat")
    box(f"{ch.name}_hat_top", (0.62 * S, 0.58 * S, 0.12 * S), (0, -0.01 * S, 0.04 * S), mat(col, rough=0.85,
                                                                                         noise=0.1), g,
        rot=(D(-6), 0, 0), bevel=0.05 * S, coll=ch.coll)
    box(f"{ch.name}_hat_visor", (0.5 * S, 0.16 * S, 0.03 * S), (0, -0.33 * S, -0.02 * S), mat(col, rough=0.85), g,
        rot=(D(10), 0, 0), bevel=0.015 * S, coll=ch.coll)
    ch.hat = g
    return g


def bowler(ch, col="#2A2A2E"):
    S = ch.s
    g = _neck_hat(ch, "hat")
    sp = sphere(f"{ch.name}_hat_dome", 0.28 * S, (0, 0.01 * S, 0.06 * S), mat(col, rough=0.4), g, segs=16,
                coll=ch.coll)
    sp.scale = (1.0, 1.0, 0.85)
    cylinder(f"{ch.name}_hat_brim", 0.4 * S, 0.025 * S, (0, 0.01 * S, 0.0), mat(col, rough=0.4), g, verts=20,
             coll=ch.coll)
    ch.hat = g
    return g


# =============================================================================== the family
def make_einstein(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Ein", s=1.08, hat=False):
    """Albert Einstein, about 42: the wild grey-white hair, the bushy grey moustache, a rumpled grey suit with a
    waistcoat (chalk smudge, a pencil in the breast pocket), white shirt collar, dark tie (painted), brown shoes.
    Hidden index fingers on both hands (point_at, finger_up). hat=True: a dark bowler (outdoors, on the ship)."""
    ch = body(name, s, "#F0C8A4", _torso("ein"), arm=f"{P}ein_sleeve.png", leg=f"{P}ein_leg.png", top=EIN_GREY,
              pants_top="#82848C", faces=(f"{P}ein", EIN_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    einstein_hair(ch)
    moustache3d(ch)
    shirt_collar(ch, "#F2EEE4")
    shoes(ch, upper="#4A3020", sole="#1E1610", lace="#4A3020", toe="#5A3A26")
    finger(ch, "R")
    finger(ch, "L")
    ch.hat = None
    if hat:
        bowler(ch, "#3A3A40")
    return _start(ch, face)


def make_mileva(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Mil", s=0.98):
    """Mileva Maric, about 44: dark hair pulled back into a bun, cream high-collared blouse with a brooch, the long
    dark skirt down to the ankles (3D), dark boots."""
    ch = body(name, s, "#F0C8A4", _torso("mil"), arm=f"{P}mil_sleeve.png", leg=f"{P}mil_leg.png", top="#EDE6D8",
              pants_top="#2E3444", faces=(f"{P}mil", MIL_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    bun(ch, "#2A1E16", h=0.6, r=0.15)
    skirt3d(ch, f"{P}mil_skirt.png")
    shoes(ch, upper="#1E1C20", sole="#141216", lace="#1E1C20", toe="#2A282C")
    ch.hat = None
    return _start(ch, face)


def make_hans(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", name="Hans", s=0.92):
    """Hans Albert, about 15: brown tweed jacket, knickerbockers, long socks, short brown hair."""
    ch = body(name, s, "#F2CCAE", _torso("hans"), arm=f"{P}hans_sleeve.png", leg=f"{P}hans_leg.png",
              top="#7A5A3E", pants_top="#6A6A60", faces=(f"{P}hans", KID_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    short_hair(ch, "#5A3A22")
    box(f"{name}_fringe", (0.5 * s, 0.08 * s, 0.07 * s), (0.04 * s, -0.24 * s, 0.5 * s), mat("#5A3A22", rough=0.7),
        ch.neck, rot=(0, D(6), 0), bevel=0.02 * s, coll=coll)
    shoes(ch, upper="#3A2418", sole="#1E1610", lace="#3A2418")
    ch.hat = None
    return _start(ch, face)


def make_edu(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", name="Edu", s=0.78):
    """Eduard, about 9: navy sailor suit (big collar, white stripes), shorts, white socks, a brown bowl cut."""
    ch = body(name, s, "#F4D0B4", _torso("edu"), arm=f"{P}edu_sleeve.png", leg=f"{P}edu_leg.png", top="#2C3E6A",
              pants_top="#2C3E6A", faces=(f"{P}edu", KID_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    hair_bowl(ch, "#7A5230")
    shoes(ch, upper="#1E1C20", sole="#141216", lace="#1E1C20")
    ch.hat = None
    return _start(ch, face)


# =============================================================================== other people
STU = [  # (torso, face set, scale, skin, top, pants top, hair, extra)
    ("stu0", "mana", 1.04, 1, "#6E5440", "#6A5038", "#4A3020", None),
    ("stu1", "manb", 1.0, 3, "#2E3A5A", "#2E3A5A", "#2A2420", "glasses"),
    ("stu2", "wom", 0.97, 0, "#3E6A4E", "#6E7078", "#6A3A1E", "bun"),
    ("stu3", "manb", 1.02, 2, "#6C6E74", "#6C6E74", "#C8A050", None),
]


def make_student(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="curious"):
    """A student in the lecture hall (k = 0..3: tweed suit; navy with a bow tie and glasses; woman in a green
    cardigan with a bun and a long grey skirt; grey suit with an argyle vest)."""
    tor, fs, s, sk, top, pt, hair, extra = STU[k % len(STU)]
    ch = body(name, s, SKINS[sk], _torso(tor), arm=f"{P}{tor}_sleeve.png", leg=f"{P}{tor}_leg.png", top=top,
              pants_top=pt, faces=(f"{P}{fs}", GEN_EXPRS if fs != "wom" else GEN_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    if extra == "bun":
        bun(ch, hair, h=0.6, r=0.14)
        skirt3d(ch, f"{P}mil_skirt.png", r_bot=0.52)
    else:
        short_hair(ch, hair)
    if extra == "glasses":
        glasses(ch, "#2A2A2E")
    shoes(ch, upper="#3A2418", sole="#1E1610", lace="#3A2418")
    ch.hat = None
    return _start(ch, face)


def make_postman(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", name="Post"):
    """Berlin postman: dark blue uniform with orange piping, a peaked cap, a leather mail bag on a strap."""
    ch = body(name, 1.02, SKINS[2], _torso("post"), arm=f"{P}post_sleeve.png", leg=f"{P}post_leg.png",
              top="#2A3E6E", pants_top="#2A3E6E", faces=(f"{P}mana", GEN_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    S = ch.s
    short_hair(ch, "#3A2A1A")
    peaked_cap(ch, "#2A3E6E", band="#E8822A")
    box(f"{name}_bag", (0.2 * S, 0.5 * S, 0.42 * S), (0.42 * S, 0.0, 0.18 * S), mat("#6A4224", rough=0.6), ch.hips,
        bevel=0.05 * S, coll=coll)
    shoes(ch, upper="#1E1C20", sole="#141216", lace="#1E1C20", boot=True)
    return _start(ch, face)


def make_telegram_boy(loc=(0, 0, 0), rot_z=0.0, coll=None, face="excited", name="Tele"):
    """Ship's telegram boy (bellboy): red jacket with three rows of gold buttons, a little red pillbox hat."""
    ch = body(name, 0.84, SKINS[0], _torso("tele"), arm=f"{P}tele_sleeve.png", leg=f"{P}tele_leg.png",
              top="#A8282E", pants_top="#2A2A32", faces=(f"{P}edu", KID_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    short_hair(ch, "#2A1E16")
    pillbox(ch)
    shoes(ch, upper="#1E1C20", sole="#141216", lace="#1E1C20")
    return _start(ch, face)


def make_bank_messenger(loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile", name="Bank"):
    """Bank messenger: dark green coat, a leather strap, a peaked cap, white moustache (older man)."""
    ch = body(name, 1.02, SKINS[1], _torso("bank"), arm=f"{P}bank_sleeve.png", leg=f"{P}bank_leg.png",
              top="#3E4A40", pants_top="#2E3430", faces=(f"{P}manc", GEN_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    short_hair(ch, "#C8C6C0")
    peaked_cap(ch, "#3E4A40", band="#2A322C")
    shoes(ch, upper="#1E1C20", sole="#141216", lace="#1E1C20")
    return _start(ch, face)


def make_crew(name, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile"):
    """Ship's officer / steward: white jacket, navy trousers, white peaked cap."""
    ch = body(name, 1.04, SKINS[3], _torso("crew"), arm=f"{P}crew_sleeve.png", leg=f"{P}crew_leg.png",
              top="#F2F0EA", pants_top="#26304A", faces=(f"{P}mana", GEN_EXPRS), default="neutral", loc=loc,
              rot_z=rot_z, coll=coll)
    short_hair(ch, "#2A2420")
    peaked_cap(ch, "#EEEAE0", band="#26304A")
    shoes(ch, upper="#1E1C20", sole="#141216", lace="#1E1C20")
    return _start(ch, face)


def make_passenger(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile"):
    """A ship passenger (k = 0: lady in a pale blue dress and a cloche hat; 1: gentleman in a white linen suit
    and a straw boater)."""
    k = k % 2
    if k == 0:
        ch = body(name, 0.97, SKINS[0], _torso("pas0"), arm=f"{P}pas0_sleeve.png", leg=f"{P}pas0_leg.png",
                  top="#9EC4E2", pants_top="#9EC4E2", faces=(f"{P}wom", GEN_EXPRS), default="neutral", loc=loc,
                  rot_z=rot_z, coll=coll)
        bun(ch, "#8A5A2A", h=0.55, r=0.12)
        cloche(ch)
        frustum(f"{name}_dress", 0.5 * ch.s, 0.42 * ch.s, 0.5 * ch.s, (0, 0, -0.19 * ch.s),
                mat("#9EC4E2", rough=0.7, noise=0.05), ch.hips, coll=coll)
        shoes(ch, upper="#F2EEE4", sole="#8A7A6A", lace="#F2EEE4")
    else:
        ch = body(name, 1.04, SKINS[4], _torso("pas1"), arm=f"{P}pas1_sleeve.png", leg=f"{P}pas1_leg.png",
                  top="#EDE8DA", pants_top="#EDE8DA", faces=(f"{P}manb", GEN_EXPRS), default="neutral", loc=loc,
                  rot_z=rot_z, coll=coll)
        short_hair(ch, "#4A3020")
        boater(ch)
        shoes(ch, upper="#6A4224", sole="#2A1A10", lace="#6A4224")
    return _start(ch, face)


def make_local(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="smile"):
    """A Zurich passer-by (k = 0: woman in a green dress, apron and shawl; 1: man in a striped shirt, waistcoat
    and flat cap)."""
    k = k % 2
    if k == 0:
        ch = body(name, 0.96, SKINS[1], _torso("zur0"), arm=f"{P}zur0_sleeve.png", leg=f"{P}zur0_leg.png",
                  top="#3E6A4E", pants_top="#3E6A4E", faces=(f"{P}wom", GEN_EXPRS), default="neutral", loc=loc,
                  rot_z=rot_z, coll=coll)
        bun(ch, "#5A3A22", h=0.58, r=0.13)
        frustum(f"{name}_dress", 0.52 * ch.s, 0.43 * ch.s, 0.62 * ch.s, (0, 0, -0.25 * ch.s),
                mat("#3E6A4E", rough=0.8, noise=0.06), ch.hips, coll=coll)
        shoes(ch, upper="#2A1E16", sole="#141216", lace="#2A1E16")
    else:
        ch = body(name, 1.02, SKINS[2], _torso("zur1"), arm=f"{P}zur1_sleeve.png", leg=f"{P}zur1_leg.png",
                  top="#9AB0C8", pants_top="#4A4A52", faces=(f"{P}manc", GEN_EXPRS), default="neutral", loc=loc,
                  rot_z=rot_z, coll=coll)
        short_hair(ch, "#C8C6C0")
        flat_cap(ch)
        shoes(ch, upper="#3A2418", sole="#1E1610", lace="#3A2418")
    return _start(ch, face)


# =============================================================================== gestures
def _sg(side):
    """Sign for an outward arm rotation: the left arm goes out with +Z, the right arm with -Z."""
    return 1 if side == "L" else -1


def show_finger(ch, f, side="R", on=True):
    """Shows (or hides) the index finger of that hand from frame f."""
    ob = bpy.data.objects.get(f"{ch.name}_finger{side}")
    if ob is not None:
        key_visible(ob, max(1, f), on)


def finger_up(ch, f, side="R", hold_to=None):
    """Idea! The index finger up beside the head (the arm bent up and a little OUT: never in front of the face)."""
    sg = _sg(side)
    ch.pose(f - 6, **{"arm" + side: (-30, 0, sg * 4)})
    ch.pose(f, **{"arm" + side: (-150, 0, sg * 14)})
    ch.pose(f + 3, **{"arm" + side: (-144, 0, sg * 12)})
    show_finger(ch, f - 3, side)
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-146, 0, sg * 13)})


def point_at(ch, f, side="R", up=0, out=0, hold_to=None, finger=True):
    """Points forward (at the viewer when he faces the camera): the arm forward at chest height (up = degrees
    upwards, out = degrees outwards), the index finger shows."""
    sg = _sg(side)
    ch.pose(f - 6, **{"arm" + side: (-20, 0, sg * 4)})
    ch.pose(f, **{"arm" + side: (-82 - up, 0, sg * out)})
    ch.pose(f + 3, **{"arm" + side: (-78 - up, 0, sg * out)})
    if finger:
        show_finger(ch, f - 4, side)
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-80 - up, 0, sg * out)})


def arm_down(ch, f, side="R", finger_off=True):
    sg = _sg(side)
    ch.pose(f, **{"arm" + side: (-6, 0, sg * 4)})
    if finger_off:
        show_finger(ch, f, side, on=False)


def shrug(ch, f, hold_=14):
    """Shrug: forearms out, palms up (arms bent outwards), shoulders up a little, head tilted."""
    ch.pose(f - 5, armL=(-10, 0, 5), armR=(-10, 0, -5))
    ch.pose(f, armL=(-48, 0, 48), armR=(-48, 0, -48), neck=(0, 0, 0))
    key(ch.hips, f, loc=(0, 0, 0.74 * ch.s))
    ch.pose(f + hold_, armL=(-46, 0, 46), armR=(-46, 0, -46), neck=(0, 12, 0))
    key(ch.hips, f + hold_, loc=(0, 0, 0.72 * ch.s))


def pat_pockets(ch, f0, f1, every=4):
    """Pats his jacket pockets (nothing in them): both hands at the hips, small quick pats, alternating."""
    f, k = f0, 0
    while f <= f1:
        j = k % 2
        ch.pose(f, armL=(-8 - 10 * j, 0, 22), armR=(-8 - 10 * (1 - j), 0, -22))
        k += 1
        f += every


def sign_paper(ch, f0, f1, side="R"):
    """Writes / signs on the table in front: the arm forward and down, little writing moves, head down."""
    sg = _sg(side)
    f, k = f0, 0
    while f <= f1:
        ch.pose(f, **{"arm" + side: (-52 - (4 if k % 2 else 0), 0, sg * (-8 + (5 if k % 2 else 0)))},
                neck=(14, 0, 0))
        k += 1
        f += 3


def count_coins(ch, f0, f1):
    """Counts coins in her open left hand with the right: both hands forward at waist height, the right taps."""
    f, k = f0, 0
    while f <= f1:
        ch.pose(f, armL=(-62, 0, -14), armR=(-58 - (10 if k % 2 else 0), 0, 18), neck=(16, 0, 0))
        k += 1
        f += 4


def hold_out(ch, f, side="R", ang=-70, hold_to=None, inward=8):
    """Holds something out in front (giving, showing): the arm forward at chest height."""
    sg = _sg(side)
    ch.pose(f - 6, **{"arm" + side: (-25, 0, sg * 2)})
    ch.pose(f, **{"arm" + side: (ang, 0, -sg * inward)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (ang + 2, 0, -sg * inward)})


def read_pose(ch, f, hold_to=None):
    """Holds a paper in both hands at chest height (below the face), head bent a little down to read."""
    ch.pose(f, armL=(-58, 0, -16), armR=(-58, 0, 16), neck=(10, 0, 0))
    if hold_to:
        ch.pose(hold_to, armL=(-60, 0, -16), armR=(-60, 0, 16), neck=(8, 0, 0))


def chalk_write(ch, f0, f1, side="R", reach=-118):
    """Writes on the board beside him: the arm up and out to the side, small chalk strokes (the body stays
    turned three-quarter to the camera, the face never in profile)."""
    sg = _sg(side)
    f, k = f0, 0
    while f <= f1:
        ch.pose(f, **{"arm" + side: (reach + (6 if k % 2 else -4), 0, sg * (36 + (6 if k % 2 else 0)))})
        k += 1
        f += 4


def tap_board(ch, f, side="R"):
    """Taps the board beside him twice with the chalk hand."""
    sg = _sg(side)
    for k, a in enumerate((-112, -104, -114, -106)):
        ch.pose(f + k * 3, **{"arm" + side: (a, 0, sg * 44)})


def wink(ch, f, dur=12):
    """Wink + a little tilt of the head."""
    ch.set_face(f, nearest(ch, "wink"))
    ch.pose(f, neck=(2, 0, 0))
    ch.pose(f + 3, neck=(4, 10, 6))
    ch.pose(f + dur, neck=(2, 6, 4))


def hands_hips(ch, f):
    ch.pose(f, armL=(8, 0, 30), armR=(8, 0, -30))


def arms_crossed(ch, f):
    ch.pose(f, armL=(-72, 0, -52), armR=(-76, 0, 52))


def jump(ch, f, h=0.18):
    """A little hop of joy (soft landing)."""
    S = ch.s
    key(ch.hips, f, loc=(0, 0, 0.72 * S))
    key(ch.hips, f + 4, loc=(0, 0, (0.72 + h) * S))
    key(ch.hips, f + 9, loc=(0, 0, 0.72 * S))
    key(ch.hips, f + 11, loc=(0, 0, 0.7 * S))
    key(ch.hips, f + 14, loc=(0, 0, 0.72 * S))


def hug_side(ch, f, side="L", hold_to=None):
    """An arm around the shoulders of someone (shorter) standing beside: the arm goes out sideways and down
    (rotation about Y), never across a face."""
    sg = _sg(side)
    ch.pose(f - 6, **{"arm" + side: (-10, 0, 0)})
    ch.pose(f, **{"arm" + side: (-15, -sg * 55, 0)})
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-16, -sg * 53, 0)})


def run_to(ch, f0, f1, p0, p1, step=6):
    """Runs from p0 to p1 (kit walk with run=True, faster steps), kept going past the cut."""
    ch.walk(f0, f1, p0, p1, step_frames=step, run=True)


def carry_bag(ch, obj, side="R"):
    """Carries a bag hanging from the hand at his side."""
    hold(ch, obj, side, loc=(0.0, -0.06, -0.86), rot=(0, 0, 0))
    return obj
