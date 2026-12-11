"""03-groenland: "Warum Grönland Grünland heißt" (Erik der Rote, around 982). World:
tools/blender/lib/groenland.py, characters: tools/blender/lib/groenland_people.py, textures:
tools/textures/make_textures_groenland.py.

Shot list (times from the PLACEHOLDER words.json, 3.6 words/s; re-run cue_timing.py on the real voice):
 1  Das ist der Grund, warum Grönland     fly-in over the icy fjord onto Erik next to his GRÜNLAND sign
 2  Grünland heißt.                       closer: Erik pats the sign and grins
 3  vor über tausend Jahren wird ein      Iceland: the harbour village, "982" in the sky, kids chase a sheep
 4  Wikinger aus Island verbannt.         the assembly: the lawspeaker on the law rock, "VERBANNT!", Erik furious
 5  Wikinger, das waren Seefahrer ...     a longship at sea: rowers pull, two men hoist the striped sail
 6  Sein Name ist Erik der Rote.          Erik on the jetty, proud, hands on hips, "ERIK DER ROTE"
 7  Drei Jahre lang darf er               Erik stomps along the jetty towards the lens, "3 JAHRE" over his head
 8  nicht nach Hause.                     his ship pulls away, villagers shoo him off, Erik looks back, sad
 9  Also segelt er nach Westen und        at sea, Iceland behind: Erik at the bow points west
10  findet die größte Insel der Welt.     the fjord: Erik turns to us in awe, the huge glacier wall behind him
11  Aber da ist ein Problem.              an ice floe bumps the hull, Erik grabs the rail, scratches his head
12  Sie ist fast komplett mit Eis         Erik slips on the ice and lands on his bottom under the ice wall
13  Und Erik will dort nicht              Erik alone by the fire, shivering, snow falling
14  allein leben.                         Erik chats to a seal; the seal flops off into the sea
15  Er braucht Siedler, also              thought bubble over Erik: a tiny family with a cow
16  Familien, die mit ihm dorthin         the dream: a family with a cow and sheep walks up the beach, Erik welcomes
17  Doch wer zieht schon                  a snow gust hits the family: shock, the kid shivers
18  freiwillig aufs Eis?                  the family runs back to the ship, arms up in panic; Erik's arms drop
19  Also gibt er dem Land einen schönen   idea bulb; Erik paints the sign: GR.. GRÜN.. GRÜNLA..
    Namen:
20  Grünland. Das klingt                  the finished GRÜNLAND sign, Erik presents it with a wink
21  nach Wiesen und nach                  Erik crouches in the meadow and sniffs a flower
22  Futter für die Tiere.                 a cow and sheep graze, Erik pats the cow
23  Zurück in Island erzählt er           Iceland market: Erik on a barrel with a little GRÜNLAND board, crowd
24  Und der Trick klappt.                 the crowd cheers, a couple hugs, Erik winks
25  Fünfundzwanzig Schiffe fahren mit     the fleet leaves Iceland, "25", Erik waving at the lead bow
26  vierzehn kommen an.                   bright fog in the fjord: ships arrive, others turn back into the fog, "14"
27  Wie weit die Wikinger noch            Greenland settled: Erik shades his eyes by the sign, settlers at work
28  sogar bis nach Amerika,               a longship heads for a forested coast, "AMERIKA!"
29  hörst du in unserer                   the crew cheers at the bow
30  Folge über die Wikinger,              Erik at the bow, the forest behind him, points at the viewer
31  Link in der Bio.                      Erik points down to the link and winks
No sinking, no drowning, no weapons used: ships that do not arrive simply turn back into the fog. No flags,
no horned helmets.
"""
import math
import os
import random

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import groenland_people as GP
from lib import props as PR
from lib import groenland as W
from lib.core import key, smooth, linear, box, empty, mat, key_visible, sphere
from lib.rig import hold, hold_up
from lib.tex import decal

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {1: 0.95, 4: 0.6, 10: 0.8, 12: 0.6, 15: 0.7, 18: 0.6, 19: 0.9, 20: 0.7, 23: 0.6, 25: 0.7, 26: 0.7,
            27: 0.3, 30: 0.6}
CHECK_OK = {1: ["NO_FACE"],          # establishing fly-in: Erik only reads at the end
            28: ["NO_FACE"]}         # wide reveal of the American coast over Erik's shoulder (insert)
LR = C.look_rot
NORTH, SOUTH, EAST, WEST = D(180), 0.0, D(90), D(-90)
GZ = W.GZ
JZ = W.JETTY_Z + 0.02
KN = "gr_knarr"
IX, VX, VY = W.IX, W.VX, W.VIN_Y


def POST_ENGINE(sc, quality):
    """Render settings of this video (same as the Napoleon test that rendered fine on the PC)."""
    ee = sc.eevee
    hq = quality == "hq"
    for attr, val in (("taa_render_samples", 48 if hq else 16), ("shadow_ray_count", 2 if hq else 1),
                      ("shadow_step_count", 8 if hq else 6), ("use_fast_gi", True),
                      ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("fast_gi_resolution", "2"),
                      ("fast_gi_distance", 6.0), ("gtao_distance", 1.5)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass


# ------------------------------------------------------------------------------ CUES (one per shot, in order)
CUES = [
    ("Das ist der Grund", 0.0),                # 1  fly-in (>= 1.7 s)
    ("Grünland heißt", 0.15),                  # 2  pats the sign
    ("Jahren wird ein", -0.3),                 # 3  Iceland, 982
    ("Island verbannt", -0.25),                # 4  banished
    ("Wikinger das waren", 0.25),              # 5  seafarers
    ("Sein Name ist", -0.3),                   # 6  Erik der Rote
    ("Drei Jahre lang", -0.24),                # 7  3 years
    ("nicht nach Hause", -0.1),                # 8  ship leaves
    ("Also segelt er", 0.3),                   # 9  sailing west
    ("größte Insel", -0.15),                   # 10 the glacier
    ("Aber da ist", 0.32),                     # 11 the floe
    ("Sie ist fast", 0.25),                    # 12 slip on the ice
    ("Und Erik will", -0.55),                   # 13 alone by the fire
    ("allein leben", -0.32),                   # 14 the seal
    ("braucht Siedler", 0.14),                 # 15 thought bubble
    ("Familien die mit", 0.2),                # 16 the dream
    ("Doch wer zieht", -0.22),                  # 17 snow gust
    ("freiwillig aufs Eis", 0.05),            # 18 panic run
    ("Also gibt er", 0.3),                     # 19 painting
    ("Grünland Das klingt", -0.42),            # 20 the finished sign
    ("Das klingt", 0.31),                      # 21 flowers
    ("für die Tiere", -0.12),                  # 22 cow and sheep
    ("Zurück in Island", 0.25),                # 23 market speech
    ("Und der Trick", -0.3),                   # 24 cheering
    ("Fünfundzwanzig Schiffe", 0.25),          # 25 fleet 25
    ("vierzehn kommen an", -0.2),              # 26 fog, 14
    ("Wie weit die", 0.3),                     # 27 settled
    ("sogar bis nach", -0.3),                  # 28 Amerika
    ("hörst du", -0.25),                       # 29 crew cheers
    ("Folge über die", 0.33),                  # 30 points at the viewer
    ("Link in der Bio", 0.13),                 # 31 points down
]


# ------------------------------------------------------------------------------ helpers
def at_ice(m="day", beached=True):
    """Greenland (the sea is always there). beached: Erik's ship at its beach with the oars stowed."""
    W.mood(m)
    K.only(W.LOC_SEA, W.LOC_ICE)
    if beached:
        stow(KN)


def at_isl(m="iceland"):
    W.mood(m)
    K.only(W.LOC_SEA, W.LOC_ISL)


def at_vin():
    W.mood("vin")
    K.only(W.LOC_SEA, W.LOC_VIN)


def stow(ship, n=4):
    """Hides the oars of a ship (moored, beached, or under sail)."""
    K.hide(*[f"{ship}_oar{s}{k}" for s in "LR" for k in range(n)])


def cam(x, keys, ease=True, hh=0.02):
    """Camera path + a light hand-held float (the camera never stands still)."""
    c, t = K.cam_path(x, keys, ease=ease)
    if hh:
        K.handheld(t, x.n, amp=hh)
    return c, t


def fill(name, src, dst, power=200):
    K.fill_light(name, src, dst, power=power, size=3.0)


def toward(src, dst, deg=0.0):
    """rot_z for something at src to face dst, turned by deg (three-quarter)."""
    return LR(src, dst) + D(deg)


def lw(c, rz, lx, ly, z):
    """World point of the local point (lx, ly) of a ship whose root is at c (x, y) turned by rz, at height z."""
    cs, sn = math.cos(rz), math.sin(rz)
    return (c[0] + lx * cs - ly * sn, c[1] + lx * sn + ly * cs, z)


def lerp(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def face_z(ch, base):
    """Height of a standing character's face above the world, base = height of its feet."""
    return base + 1.73 * ch.s


def sailor(name, k, ship, lx, ly, rel, face="determined", seed=1, n=60):
    s = GP.sailor(name, k, (0, 0, 0), 0.0, face=face)
    W.on_deck(s, ship, lx, ly, rel)
    GP.act(s, 1, n, seed=seed)
    return s


def snowfall(prefix, center, n_frames, n=40, spread=(6.0, 6.0), h=5.0, seed=3, wind=(0.0, 0.0), size=0.05):
    """Snowflakes drifting down (looped past the cut)."""
    r = random.Random(seed)
    m = mat("#F6FAFF", rough=0.6, emit="#FFFFFF", emit_strength=0.4)
    for k in range(n):
        x, y = center[0] + r.uniform(-spread[0], spread[0]), center[1] + r.uniform(-spread[1], spread[1])
        z0 = center[2] + r.uniform(0.5, h)
        s = sphere(f"{prefix}{k}", size * r.uniform(0.7, 1.3), (x, y, z0), m, segs=6)
        if hasattr(s, "visible_shadow"):
            s.visible_shadow = False
        dur = n_frames + 40
        key(s, 1, loc=(x, y, z0))
        key(s, dur, loc=(x + wind[0] * dur + r.uniform(-0.5, 0.5), y + wind[1] * dur, z0 - 0.025 * dur))
        linear(s)


def gust(prefix, y_span, z_span, x0, x1, f0, n=50, seed=4):
    """A gust of snow: flakes racing across the frame from x0 to x1 (west to east) from f0."""
    r = random.Random(seed)
    m = mat("#F6FAFF", rough=0.6, emit="#FFFFFF", emit_strength=0.6)
    for k in range(n):
        y, z = r.uniform(*y_span), r.uniform(*z_span)
        s = box(f"{prefix}{k}", (0.22, 0.03, 0.03), (x0, y, z), m, bevel=0)
        if hasattr(s, "visible_shadow"):
            s.visible_shadow = False
        fs = f0 + r.randint(-4, 10)
        key_visible(s, 0, False)
        key_visible(s, fs, True)
        key(s, fs, loc=(x0 + r.uniform(-2, 0), y, z))
        key(s, fs + r.randint(10, 16), loc=(x1 + r.uniform(0, 3), y + r.uniform(-1, 1), z - r.uniform(0, 0.6)))
        linear(s)


def bubble(name, loc, f, n):
    """Thought bubble (gr_bubble.png on a pivot that faces the camera) popping in at f; returns the pivot, on which
    tiny figures can stand (local -Y = towards the camera)."""
    root = empty(name, loc)
    FX.FACING.append(root)
    piv = empty(f"{name}_piv", (0, 0, 0), root)
    decal(f"{name}_img", "gr_bubble.png", (2.0, 1.6), (0, 0.05, 0), piv, rough=0.6, unlit=True)
    key(piv, 0, scale=(0.001, 0.001, 0.001))
    key(piv, f, scale=(0.001, 0.001, 0.001))
    key(piv, f + 4, scale=(1.15, 1.15, 1.15))
    key(piv, f + 8, scale=(1.0, 1.0, 1.0))
    return piv


def stage_sign(prefix, steps):
    """The painted face of the sign in stages [(frame, png), ...] (hides the finished face of the world)."""
    K.hide("gr_sign_face")
    sx, sy, sz = W.SIGN
    out = []
    for k, (f, png) in enumerate(steps):
        d = decal(f"{prefix}{k}", png, (W.SIGN_W, W.SIGN_H), (sx, sy - 0.066 - 0.001 * k, sz + W.SIGN_Z), rough=0.7)
        key_visible(d, 0, k == 0)
        if k:
            key_visible(d, f, True)
        if k + 1 < len(steps):
            key_visible(d, steps[k + 1][0], False)
        out.append(d)
    return out


def family(prefix, n, spots, faces=("smile", "smile", "excited"), rots=None, cow_spot=None, seed=1):
    """Man (k 1), woman (k 0), kid (k 1) at spots [(x, y, z)], + optionally a cow. Returns (man, woman, kid, cow)."""
    rots = rots or [0.0, 0.0, 0.0, 0.0]
    m = GP.make_man(f"{prefix}m", 1, spots[0], rots[0], face=faces[0], seed=seed)
    w = GP.make_woman(f"{prefix}w", 0, spots[1], rots[1], face=faces[1], seed=seed + 1)
    k = GP.make_kid(f"{prefix}k", 1, spots[2], rots[2], face=faces[2], seed=seed + 2)
    c = None
    if cow_spot:
        c = GP.cow(f"{prefix}cow", cow_spot, rots[3], seed=seed, face="calm")
    return m, w, k, c


def crowd(prefix, spots, n, faces=("excited", "talk", "smile"), seed=1):
    """Villagers at spots [(x, y, rot_z)] (feet at GZ), alive. Returns the list."""
    out = []
    for k, (x, y, rz) in enumerate(spots):
        v = GP.villager(f"{prefix}{k}", seed * 31 + k, (x, y, GZ), rz, face=faces[k % len(faces)])
        GP.act(v, 1, n, seed=seed + k)
        out.append(v)
    return out


# ============================================================================== shots
def s01(x):  # Das ist der Grund, warum Grönland — fly-in over the icy fjord onto Erik and his GRÜNLAND sign
    at_ice()
    n = x.n
    endc = (3.6, 0.6, 2.4)
    erik = GP.make_erik(W.ERIK_SIGN, toward(W.ERIK_SIGN, endc, -10), face="smirk")
    GP.act(erik, 1, n, seed=1, changes=[(x.f(0.78), "wink")])
    GP.present(erik, x.f(0.55), side="R", hold_to=n)
    se = GP.seal("S1seal", (W.SEAL_SPOT[0], W.SEAL_SPOT[1], 0.7), D(40), face="calm")
    GP.animal_idle(se, 1, n, seed=2)
    GP.animal_faces(se, 1, n, seed=2)
    GP.flock("S1sh", 3, (5.0, 12.8, W.LAND_Z), (1.8, 1.0), seed=3, n_frames=n)
    cam(x, [(1, (-22.0, -78.0, 26.0), (-3.0, 15.0, 8.0), 22),          # calm fly-in (no whip): ~1.3 m per frame
            (0.6, (-6.0, -30.0, 9.0), (1.5, 6.0, 3.0), 22),
            (n, endc, (2.4, 7.0, 2.05), 24)], ease=False, hh=0)
    fill("S1fill", (3.0, 2.5, 3.5), (3.9, 6.7, 2.2), power=250)
    FX.aim_all()


def s02(x):  # Grünland heißt. — closer: Erik pats the top of the sign and grins
    at_ice()
    n = x.n
    ep = W.ERIK_SIGN                                                  # right of the board's end (same spot as shot 1)
    c0 = (5.5, 3.2, 1.45)
    erik = GP.make_erik(ep, toward(ep, c0, 5), face="smirk")
    GP.act(erik, 1, n, seed=2, changes=[(x.f(0.5), "wink"), (x.f(0.85), "laugh")])
    f = 2
    while f < n + 30:                                                 # pat, pat, pat on the board's edge
        erik.pose(f, armR=(-12, 0, -118))
        erik.pose(f + 4, armR=(-12, 0, -100))
        f += 8
    erik.pose(1, armL=(8, 0, 30))                                     # left hand on the hip
    FX.sparkles((3.0, 7.0, 2.7), x.f(0.3), n=10, spread=0.6, seed=2)
    GP.flock("S2sh", 2, (5.0, 12.6, W.LAND_Z), (1.2, 0.8), seed=4, n_frames=n)
    # the whole board (x -0.1..3.3, z 1.3..2.6) stays inside the frame, Erik's face at ~62 % height
    cam(x, [(1, c0, (2.6, 7.0, 1.6), 24),
            (n, (5.35, 3.45, 1.5), (2.65, 7.0, 1.64), 24)])
    fill("S2fill", (5.4, 4.2, 3.0), (3.95, 6.7, 2.3), power=200)
    FX.aim_all()


def s03(x):  # vor über tausend Jahren wird ein — Iceland: the harbour village, "982", kids chase a sheep
    at_isl()
    n = x.n
    c0 = (IX + 5.0, -3.4, 2.5)
    s0, s1 = (IX + 5.0, 5.0, W.LAND_Z), (IX + 0.2, 0.8, W.LAND_Z)     # the sheep runs diagonally towards the lens
    sh = GP.sheep("S3sheep", s0, toward(s0, s1), seed=5, face="shock")
    GP.animal_walk(sh, 1, n, s0, s1, step=5, run=True)
    GP.animal_faces(sh, 1, n, seed=3, blink=False)
    a0, a1 = (IX + 6.4, 6.0, GZ), (IX + 1.8, 1.6, GZ)
    k0 = GP.make_kid("S3k0", 0, a0, toward(a0, a1), face="laugh")
    GP.act(k0, 1, n, seed=3, look=False)
    K.run(k0, 1, n, a0, a1, step=6)
    b0, b1 = (IX + 7.4, 7.0, GZ), (IX + 3.4, 2.8, GZ)
    k1 = GP.make_kid("S3k1", 1, b0, toward(b0, b1), face="excited")
    GP.act(k1, 1, n, seed=4, look=False)
    K.run(k1, 3, n, b0, b1, step=6)
    wp = (IX + 2.6, 4.8, GZ)                                          # laughing woman: the readable face at frame 1
    w = GP.make_woman("S3w", 2, wp, toward(wp, c0, 25), face="laugh")
    GP.act(w, 1, n, seed=5)
    K.laugh([w], x.f(0.4), n)
    m = GP.make_man("S3m", 0, (IX - 9.0, 6.6, GZ), toward((IX - 9.0, 6.6), (IX + 3, 0), 0), face="smile")
    GP.act(m, 1, n, seed=6)
    K.wave(m, 4, n, side="L")
    mc = GP.make_man("S3mc", 2, (IX - 4.0, 0.6, GZ), EAST, face="neutral", cap=True)
    GP.act(mc, 1, n, seed=7, look=False)
    mc.walk(1, n, (IX - 4.0, 0.6, GZ), (IX - 2.2, 0.8, GZ), step_frames=9)
    bnd = W.bundle("S3bundle", (0, 0, 0), None, s=0.8, seed=2)
    GP.carry(mc, bnd)
    GP.flock("S3fl", 3, (IX - 14.0, 12.0, W.LAND_Z), (2.5, 1.5), seed=6, n_frames=n)
    _r, piv = FX.free_counter("S3year", 982, (IX + 1.0, 24.0, 7.2), size=2.4)
    key(piv, 0, scale=(0.001, 0.001, 0.001))
    key(piv, x.f(0.15), scale=(0.001, 0.001, 0.001))
    key(piv, x.f(0.15) + 4, scale=(1.2, 1.2, 1.2))
    key(piv, x.f(0.15) + 8, scale=(1.0, 1.0, 1.0))
    cam(x, [(1, c0, (IX + 4.0, 4.0, 1.1), 28),                         # looks slightly down: faces at 56-63 %
            (n, (IX + 4.4, -3.0, 2.5), (IX + 2.8, 3.0, 1.15), 28)])
    fill("S3fill", (IX + 5.0, -1.0, 3.0), (IX + 3.5, 3.5, 1.6), power=250)
    FX.aim_all()


def s04(x):  # Wikinger aus Island verbannt. — the lawspeaker on the law rock: "VERBANNT!", Erik furious
    at_isl()
    n = x.n
    tx, ty, _ = W.THING
    top = W.LAND_Z + W.THING_H + 0.02
    c1 = (tx - 1.8, ty - 9.4, 2.45)
    old = GP.make_old((tx, ty + 0.2, top), toward((tx, ty), (tx - 1.0, ty - 9.0), 0), face="angry")
    GP.act(old, 1, n, seed=8, changes=[(x.f(0.3), "determined")])
    K.point(old, x.f(0.25), side="R", up=18, hold_to=n)
    ep = (tx - 0.8, ty - 3.6, GZ)
    erik = GP.make_erik(ep, toward(ep, c1, 8), face="shock")
    f_a = x.f(0.4)
    GP.act(erik, 1, n, seed=9, changes=[(f_a, "angry")])
    erik.pose(1, neck=(0, 0, 25))                                     # looking back up at the rock...
    erik.pose(f_a, neck=(0, 0, 0), armL=(-20, 0, 12), armR=(-20, 0, -12))
    f = f_a + 2
    while f < n + 30:                                                 # ...then fists shaking at his sides
        erik.pose(f, armL=(-148, 0, 22), armR=(-148, 0, -22))
        erik.pose(f + 5, armL=(-140, 0, 28), armR=(-140, 0, -28))
        f += 10
    spots = [(tx - 4.8, ty - 4.0, toward((tx - 4.8, ty - 4.0), (tx, ty), 25)),
             (tx + 3.6, ty - 4.6, toward((tx + 3.6, ty - 4.6), (tx, ty), -25)),
             (tx - 5.6, ty - 1.4, toward((tx - 5.6, ty - 1.4), (tx, ty), 10)),
             (tx + 4.8, ty - 2.0, toward((tx + 4.8, ty - 2.0), (tx, ty), -10)),
             (tx + 1.6, ty - 5.2, toward((tx + 1.6, ty - 5.2), (tx, ty), -40)),
             (tx - 3.6, ty - 7.6, toward((tx - 3.6, ty - 7.6), (tx, ty), 40))]
    cr = crowd("S4c", spots, n, faces=("shock", "angry", "talk"), seed=4)
    for v in cr[:2]:
        K.point(v, x.f(0.5), side="R", up=5, hold_to=n)
    FX.say(old, "VERBANNT!", x.f(0.3), anchor=(tx, ty + 0.2, 5.0), size=0.5, hold=n)
    cam(x, [(1, (tx - 2.6, ty - 10.5, 2.3), (tx - 0.4, ty - 1.5, 1.4), 26),     # Erik's face at ~58 %
            (n, c1, (tx - 0.4, ty - 1.5, 1.45), 26)])
    fill("S4fill", (tx - 2.0, ty - 8.0, 3.2), (tx - 0.8, ty - 3.6, 2.3), power=220)
    FX.aim_all()


def s05(x):  # Wikinger, das waren Seefahrer aus dem Norden. — rowers pull, two men hoist the striped sail
    at_ice(beached=False)
    n = x.n
    rz = WEST
    p0, p1 = (64.0, -112.0, 0.0), (61.0, -112.0, 0.0)
    W.voyage(KN, 1, n, p0, p1, rot_z=rz)
    W.bob(KN, 1, n, amp=1.0, seed=5)
    W.row(KN, 1, n, n=4, period=18)
    W.raise_sail(KN, 1, n + 20, up=True)
    W.wake("S5wake", KN)
    ys = [-3.7, -2.6, -1.5, -0.4]
    for k, y in enumerate(ys):
        sx = 1 if k % 2 == 0 else -1
        s = GP.sailor(f"S5row{k}", k, (0, 0, 0), 0.0, face=["determined", "smile", "talk", "determined"][k])
        W.on_deck(s, KN, sx * 1.15, y + 0.25, D(180))
        W.crate(f"S5seat{k}", (sx * 1.15, y + 0.25, W.LONG[2]), 0.0, None, s=0.75,
                parent=bpy.data.objects.get(f"{KN}_bob"))
        GP.act(s, 1, n, seed=10 + k, look=False, idle=False)
        K.sit(s, 1, seat_h=0.4)
        f, j = 1 + (k % 2), 0
        while f < n + 40:                                             # pulling the oar, in time with row()
            a = -62 if j % 2 == 0 else -100
            s.pose(f, armL=(a, 0, -6), armR=(a, 0, 6), neck=(-6 if j % 2 else 4, 0, 0))
            key(s.hips, f, rot=(D(-14 if j % 2 == 0 else 12), 0, 0))
            j += 1
            f += 9
    for k, (lx, ly) in enumerate(((0.6, 0.75), (-0.6, 0.85))):
        h = GP.sailor(f"S5hoist{k}", k + 1, (0, 0, 0), 0.0, face="determined")
        W.on_deck(h, KN, lx, ly, D(120 if k else 90))                  # turned to the camera side (+x, stern)
        GP.act(h, 1, n, seed=20 + k, look=False)
        f, j = 1 + 3 * k, 0
        while f < n + 40:                                             # hand over hand on the halyard
            h.pose(f, armL=(-165 if j % 2 else -115, 0, 8), armR=(-115 if j % 2 else -165, 0, -8), neck=(-14, 0, 0))
            j += 1
            f += 6
    c0, c1 = lw(p0, rz, 7.0, 9.0, 3.4), lw(p1, rz, 6.6, 8.4, 3.6)
    t0, t1 = lw(p0, rz, 0.0, -1.8, 2.3), lw(p1, rz, 0.0, -2.0, 2.4)
    cam(x, [(1, c0, t0, 28), (n, c1, t1, 28)])
    fill("S5fill", lw(p0, rz, 4.0, 3.0, 4.0), lw(p0, rz, 0.0, -2.0, 2.4), power=300)
    FX.aim_all()


def s06(x):  # Sein Name ist Erik der Rote. — Erik on the jetty, proud, hands on hips, "ERIK DER ROTE"
    at_isl()
    n = x.n
    ep = (IX, -6.0, JZ)
    erik = GP.make_erik(ep, toward(ep, (IX + 0.8, -12.0), 0), face="proud")
    GP.act(erik, 1, n, seed=11, changes=[(x.f(0.55), "smile")])
    GP.hands_hips(erik, 1)
    erik.pose(x.f(0.5), neck=(-12, 0, 0), armR=(-55, 0, 48))          # chin up, thumb to the chest
    erik.pose(x.f(0.5) + 8, neck=(-10, 0, 4), armR=(-58, 0, 52))
    FX.say(None, "ERIK DER ROTE", x.f(0.28), anchor=(IX, -6.0, 4.35), size=0.26, hold=n, col="#E8302E")
    vs = crowd("S6v", [(IX - 3.0, 2.2, toward((IX - 3.0, 2.2), (IX, -6), 0)),
                        (IX + 2.6, 1.6, toward((IX + 2.6, 1.6), (IX, -6), 0)),
                        (IX + 5.0, 3.2, toward((IX + 5.0, 3.2), (IX, -6), 10))], n, faces=("smile", "talk"), seed=6)
    K.wave(vs[1], 3, n, side="R")
    cam(x, [(1, (IX + 0.9, -12.5, 2.75), (IX, -6.0, 2.95), 26),
            (n, (IX + 0.5, -10.4, 2.9), (IX, -6.0, 2.98), 28)])
    fill("S6fill", (IX + 1.2, -10.0, 3.6), (IX, -6.0, 3.0), power=220)
    FX.aim_all()


def s07(x):  # Drei Jahre lang darf er — Erik stomps along the jetty towards the lens, "3 JAHRE" over his head
    at_isl()
    n = x.n
    p0, p1 = (IX + 0.1, -2.4, JZ), (IX - 0.1, -6.0, JZ)
    erik = GP.make_erik(p0, SOUTH, face="angry")
    GP.act(erik, 1, n, seed=12, look=False, changes=[(x.f(0.6), "determined")])
    erik.walk(1, n, p0, p1, step_frames=8, swing=40)
    f = 1
    while f < n + 50:                                                 # fists pumping with the stomps
        erik.pose(f, armL=(-48, 0, 10), armR=(30, 0, -10), neck=(8, 0, 0))
        erik.pose(f + 4, armL=(30, 0, 10), armR=(-48, 0, -10), neck=(10, 0, 0))
        f += 8
    FX.counter(erik, "3 JAHRE", f_pop=x.f(0.25), size=0.34, height=2.45)
    vs = crowd("S7v", [(IX - 1.8, 1.6, toward((IX - 1.8, 1.6), (IX, -5), 0)),
                        (IX + 2.0, 2.2, toward((IX + 2.0, 2.2), (IX, -5), 0))], n, faces=("angry",), seed=7)
    for v in vs:
        v.pose(2, armR=(-150, 0, -10))
        v.pose(6, armR=(-140, 0, -20))
        v.pose(10, armR=(-150, 0, -10))
    za = face_z(erik, JZ)
    cam(x, [(1, (IX + 0.6, -9.6, 2.85), (IX + 0.05, -3.0, za - 0.1), 26),
            (n, (IX + 0.6, -12.4, 2.85), (IX - 0.1, -6.6, za - 0.1), 26)], ease=False)
    fill("S7fill", (IX + 1.0, -9.0, 3.4), (IX, -4.0, 2.9), power=220)
    FX.aim_all()


def s08(x):  # nicht nach Hause. — his ship pulls away, villagers shoo him off, Erik looks back, sad
    at_isl()
    n = x.n
    sh = "gr_ship1"
    p0, p1 = W.SHIP_I[sh], (W.SHIP_I[sh][0], W.SHIP_I[sh][1] - 3.0, 0.0)
    W.voyage(sh, 1, n, p0, p1, rot_z=0.0)
    W.bob(sh, 1, n, amp=0.8, seed=8)
    K.hide("gr_moor0")
    erik = GP.make_erik((0, 0, 0), 0.0, face="sad")
    W.on_deck(erik, sh, 0.7, 3.9, D(180))
    GP.act(erik, 1, n, seed=13, changes=[(x.f(0.5), "worried")])
    erik.pose(1, armL=(-30, 0, 4), armR=(-8, 0, -3))
    erik.pose(x.f(0.45), armL=(-120, 0, 14))                           # a small, sad wave
    erik.pose(x.f(0.7), armL=(-112, 0, 30))
    erik.pose(x.f(0.95), armL=(-118, 0, 14))
    st = sailor("S8steer", 0, sh, -0.9, 5.0, D(180), face="neutral", seed=3, n=n)
    vs = crowd("S8v", [(IX - 0.5, -5.0, toward((IX - 0.5, -5.0), (IX - 5.2, -12.0), 0)),
                        (IX + 0.3, -7.6, toward((IX + 0.3, -7.6), (IX - 5.2, -13.0), 0)),
                        (IX - 1.6, -0.2, toward((IX - 1.6, -0.2), (IX - 5.2, -12.0), 10))], n,
               faces=("angry", "talk", "angry"), seed=8)
    for v in vs[:2]:
        v.root.location[2] = JZ
        GP.shoo(v, 2, n)
    e0 = lw(p0, 0.0, 0.7, 3.9, face_z(erik, erik.root.location[2]))
    e1 = lw(p1, 0.0, 0.7, 3.9, face_z(erik, erik.root.location[2]))
    cam(x, [(1, (IX - 2.4, -2.2, 3.3), e0, 28),
            (n, (IX - 2.7, -3.4, 3.4), e1, 28)])
    fill("S8fill", (IX - 3.0, -5.0, 4.0), e0, power=250)
    FX.aim_all()


def s09(x):  # Also segelt er nach Westen und — at sea, Iceland behind: Erik at the bow points west
    at_isl("day")
    stow(KN)
    n = x.n
    rz = WEST
    p0, p1 = (IX - 60.0, -80.0, 0.0), (IX - 64.0, -80.0, 0.0)
    W.voyage(KN, 1, n, p0, p1, rot_z=rz)
    W.bob(KN, 1, n, amp=1.2, seed=9)
    W.billow(KN, 1, n)
    W.wake("S9wake", KN)
    erik = GP.make_erik((0, 0, 0), 0.0, face="determined")
    W.on_deck(erik, KN, 0.0, -5.0, D(30))
    GP.act(erik, 1, n, seed=14, changes=[(x.f(0.5), "excited")])
    K.point(erik, x.f(0.25), side="R", up=22, hold_to=n)
    erik.pose(1, armL=(8, 0, 28))
    for k, (lx, ly, rel) in enumerate(((1.1, -2.2, D(60)), (-1.0, -1.2, D(-150)))):
        sailor(f"S9s{k}", k, KN, lx, ly, rel, face="smile", seed=30 + k, n=n)
    zf = face_z(erik, erik.root.location[2])
    cam(x, [(1, (IX - 72.5, -85.6, 3.9), lw(p0, rz, 0.0, -5.0, zf - 1.0), 28),   # closer: face readable, at ~58 %
            (n, (IX - 76.2, -85.2, 3.8), lw(p1, rz, 0.0, -5.0, zf - 1.0), 28)])
    fill("S9fill", (IX - 72.0, -85.0, 4.5), lw(p0, rz, 0.0, -5.0, zf), power=300)
    FX.aim_all()


def s10(x):  # findet die größte Insel der Welt. — Erik turns to us in awe, the huge glacier wall behind him
    at_ice(beached=False)
    stow(KN)
    n = x.n
    rz = NORTH
    p0, p1 = (-4.0, -20.0, 0.0), (-4.0, -18.5, 0.0)
    W.voyage(KN, 1, n, p0, p1, rot_z=rz)
    W.bob(KN, 1, n, amp=0.8, seed=10)
    W.wake("S10wake", KN)
    erik = GP.make_erik((0, 0, 0), 0.0, face="shock")
    W.on_deck(erik, KN, 0.6, -5.0, D(-60))
    f_t = x.f(0.3)
    GP.act(erik, 1, n, seed=15, look=False, changes=[(x.f(0.6), "excited")])
    K.turn(erik, 1, f_t, D(-60), D(-129), loc=(0.6, -5.0, W.deck_z(-5.0) + 0.02))     # 3/4 -> to us
    erik.pose(1, neck=(-18, 0, 0))                                    # staring up at the ice
    erik.pose(f_t, neck=(-10, 0, 20))
    erik.pose(x.f(0.6), armL=(-160, 0, 26), armR=(-160, 0, -26), neck=(-8, 0, 0))    # WOW, both arms up
    erik.pose(x.f(0.6) + 5, armL=(-148, 0, 34), armR=(-148, 0, -34))
    erik.pose(x.f(0.6) + 10, armL=(-160, 0, 24), armR=(-160, 0, -24))
    s = sailor("S10s", 2, KN, -0.9, 0.7, D(-150), face="shock", seed=4, n=n)
    s.pose(x.f(0.5), armL=(-40, 0, 30), armR=(-40, 0, -30))
    zf = face_z(erik, erik.root.location[2])
    e0, e1 = lw(p0, rz, 0.6, -5.0, zf), lw(p1, rz, 0.6, -5.0, zf)
    # low and close beside the hull, looking up: Erik's face at ~60 %, the ice wall towering behind him
    cam(x, [(1, (-0.3, -18.7, 2.1), (e0[0], e0[1], zf - 0.95), 22),
            (n, (0.1, -17.3, 1.9), (e1[0], e1[1], zf - 0.8), 22)])
    fill("S10fill", (2.0, -20.0, 3.5), e1, power=300)
    FX.aim_all()


def s11(x):  # Aber da ist ein Problem. — an ice floe bumps the hull, Erik grabs the rail, scratches his head
    at_ice(beached=False)
    stow(KN)
    n = x.n
    rz = NORTH
    c = (-4.0, -19.0, 0.0)
    W.place_ship(KN, c, rz)
    W.bob(KN, 1, n, amp=0.6, seed=11)
    f_b = x.f(0.3)
    _root, pv = W.ship_parts(KN)
    key(pv, f_b, rot=(D(1.0), D(-1.0), 0))                             # the bump: a sudden roll
    key(pv, f_b + 4, rot=(D(-1.0), D(3.0), 0))
    key(pv, f_b + 12, rot=(D(0.4), D(-1.2), 0))
    smooth(pv)
    floe = W.iceberg("S11floe", (1.4, -21.0, 0.0), 1.4, None, seed=5, floe=True)
    key(floe, 1, loc=(1.4, -21.0, 0.0))
    key(floe, f_b, loc=(-0.95, -21.2, 0.0))
    key(floe, n + 20, loc=(0.6, -21.8, 0.0))
    smooth(floe)
    erik = GP.make_erik((0, 0, 0), 0.0, face="neutral")
    W.on_deck(erik, KN, -1.25, 2.5, D(-75))
    GP.act(erik, 1, n, seed=16, look=False, changes=[(f_b, "shock"), (f_b + 10, "worried")])
    erik.pose(1, armL=(-40, 0, -8), armR=(-40, 0, 8), neck=(18, 0, 0))      # looking down over the rail
    erik.pose(f_b, armL=(-60, 0, 30), armR=(-60, 0, -30), neck=(4, 0, 0))   # grabbing for balance
    GP.scratch_head(erik, f_b + 10, n, side="R")
    FX.puff((-1.9, -21.2, 0.3), f_b, n=5, color="#EEF6FF", seed=3, size=0.04)
    zf = face_z(erik, erik.root.location[2])
    ef = lw(c, rz, -1.25, 2.5, zf)
    c0, c1 = (3.0, -20.5, 2.5), (2.6, -20.9, 2.6)
    _c, t = cam(x, [(1, c0, (ef[0], ef[1], ef[2] - 0.35), 26), (n, c1, (ef[0], ef[1], ef[2] - 0.25), 28)])
    K.shake(t, f_b, f_b + 10, amp=0.04, freq=6)
    fill("S11fill", (2.0, -21.5, 3.5), ef, power=260)
    FX.aim_all()


def s12(x):  # Sie ist fast komplett mit Eis bedeckt. — Erik slips on the ice under the towering ice wall
    at_ice()
    n = x.n
    iz = W.LAND_Z + 0.14                                              # on the world's ice patch
    p0, p1 = (-10.6, 11.8, iz), (-9.5, 10.9, iz)
    erik = GP.make_erik(p0, toward(p0, p1, 0), face="neutral")
    f_s = x.f(0.3)
    f_l = x.f(0.55)
    GP.act(erik, 1, n, seed=17, look=False, idle=False, changes=[(f_s, "shock"), (f_l + 8, "worried")])
    erik.walk(1, f_s, p0, p1, step_frames=9)
    S = erik.s
    key(erik.hips, f_s, loc=(0, 0, 0.72 * S), rot=(0, 0, 0))
    key(erik.hips, f_s + 5, loc=(0, 0, 0.8 * S), rot=(D(-24), 0, 0))          # feet fly forward
    key(erik.hips, f_l, loc=(0, 0, 0.1 * S), rot=(D(-10), 0, 0))              # bump: on his bottom
    key(erik.hips, f_l + 4, loc=(0, 0, 0.14 * S), rot=(D(-6), 0, 0))
    smooth(erik.hips)
    erik.pose(f_s + 4, legL=(-70, 0, 0), legR=(-50, 0, 0))
    erik.pose(f_l, legL=(-84, 0, 4), legR=(-80, 0, -4))
    f, k = f_s, 0
    while f < n + 30:                                                 # arms up, waving for balance (calm)
        j = 1 if k % 2 else -1
        if f < f_l + 6:
            erik.pose(f, armL=(-150 + 12 * j, 0, 32), armR=(-150 - 12 * j, 0, -32))
        else:
            erik.pose(f, armL=(-25, 0, 40), armR=(-25, 0, -40))           # propped up on the hands
        k += 1
        f += 5
    FX.puff((p1[0], p1[1], iz + 0.1), f_l, n=6, color="#F2F8FF", seed=5, size=0.05)
    snowfall("S12sn", (-8.0, 9.5, W.LAND_Z), n, n=30, spread=(4.0, 4.0), seed=12)
    cam(x, [(1, (-5.4, 6.8, 1.25), (-10.2, 12.0, 1.75), 22),            # the aim follows him down: face >= 56 %
            (n, (-4.9, 6.3, 1.6), (-11.0, 13.0, 0.6), 22)])
    fill("S12fill", (-6.0, 7.5, 2.5), (-9.5, 10.9, 1.6), power=250)
    FX.aim_all()


def s13(x):  # Und Erik will dort nicht — alone by the fire, shivering, snow falling
    at_ice()
    n = x.n
    fx_, fy, _ = W.FIRE
    seat = (fx_ + 1.4, fy - 1.6, GZ)
    erik = GP.make_erik(seat, toward(seat, (8.0, 8.4), 0), face="sad")
    GP.act(erik, 1, n, seed=18, look=False, idle=False, changes=[(x.f(0.55), "worried")])
    K.sit(erik, 1, seat_h=0.46)
    GP.shiver(erik, 1, n, seed=3, base=0.46 + 0.02 * erik.s)
    erik.pose(1, legL=(-90, 0, 0), legR=(-90, 0, 0))
    K.smoke((fx_, fy, W.LAND_Z + 1.6), 1, n + 30, n=6, color="#B8B8C0", seed=2, size=0.35, rise=4.0, alpha=0.4)
    snowfall("S13sn", (9.5, 10.5, W.LAND_Z), n, n=45, spread=(4.0, 4.0), seed=13, wind=(0.01, 0.0))
    cam(x, [(1, (7.2, 7.3, 2.3), (10.3, 10.5, 1.95), 28),
            (n, (7.7, 7.8, 2.25), (10.3, 10.5, 1.95), 30)])
    fill("S13fill", (8.0, 8.0, 3.0), (10.3, 10.4, 1.9), power=200)
    FX.aim_all()


def s14(x):  # allein leben. — Erik chats to a seal; the seal flops off into the sea
    at_ice()
    n = x.n
    rk = (W.SEAL_SPOT[0], W.SEAL_SPOT[1], 0.7)
    ep = (-2.1, 0.9, GZ)
    se = GP.seal("S14seal", rk, toward(rk, ep, 0), face="curious")
    f_g = x.f(0.5)
    GP.animal_idle(se, 1, f_g, seed=4, tail=0)
    GP.animal_faces(se, 1, n, changes=[(f_g - 4, "shock")], seed=4, blink=False)
    key(se.root, f_g, loc=rk, rot=(0, 0, toward(rk, ep, 0)))
    key(se.root, f_g + 6, loc=rk, rot=(0, 0, toward(rk, (-5.6, -4.0), 0)))
    GP.seal_flop(se, f_g + 6, n + 10, rk, (-5.4, -4.4, -0.05))
    erik = GP.make_erik(ep, toward(ep, (0.6, -3.6), -30), face="talk")
    GP.act(erik, 1, n, seed=19, changes=[(f_g, "shock"), (f_g + 8, "sad")])
    K.talk(erik, 1, f_g, faces=("talk", "smile"), every=5)
    GP.present(erik, 4, side="R", hold_to=f_g)
    erik.pose(f_g + 6, armR=(-60, 0, -30), armL=(-10, 0, 6))           # "wait!" — then the arm drops
    erik.pose(n, armR=(-8, 0, -4))
    cam(x, [(1, (0.6, -4.2, 1.6), (-2.9, 0.0, 1.75), 26),
            (n, (0.3, -3.6, 1.7), (-3.2, -0.3, 1.7), 26)])
    fill("S14fill", (0.0, -2.5, 2.6), (-2.1, 0.9, 2.2), power=220)
    FX.aim_all()


def s15(x):  # Er braucht Siedler, also — thought bubble over Erik: a tiny family with a cow
    at_ice()
    n = x.n
    ep = (6.0, 8.5, GZ)
    c0 = (7.0, 3.6, 2.5)
    erik = GP.make_erik(ep, toward(ep, c0, 0), face="worried")
    f_b = x.f(0.25)
    GP.act(erik, 1, n, seed=20, look=False, changes=[(f_b + 4, "excited")])
    GP.arms_crossed(erik, 1)
    erik.pose(1, neck=(-14, 0, 10))                                   # looking up into his thought
    erik.pose(f_b + 6, neck=(-10, 0, -6), armL=(-20, 0, 10), armR=(-20, 0, -10))
    erik.pose(f_b + 12, armL=(-60, 0, 30), armR=(-60, 0, -30))          # hands open: "that's it!"
    piv = bubble("S15bub", (5.75, 8.6, 3.8), f_b, n)
    for k, (bx, bz, r_) in enumerate(((5.9, 2.78, 0.09), (5.82, 2.96, 0.13))):
        b = sphere(f"S15dot{k}", r_, (bx, 8.56, bz), mat("#FFFFFF", rough=0.5, emit="#FFFFFF", emit_strength=0.3),
                   segs=12)
        key_visible(b, 0, False)
        key_visible(b, f_b - 3 + 2 * k, True)
    tiny = []
    for k, (mk, lx) in enumerate(((lambda nm: GP.make_man(nm, 1, (0, 0, 0), 0.0, face="smile"), -0.45),
                                  (lambda nm: GP.make_woman(nm, 0, (0, 0, 0), 0.0, face="smile"), -0.08),
                                  (lambda nm: GP.make_kid(nm, 1, (0, 0, 0), 0.0, face="excited"), 0.22))):
        ch = mk(f"S15t{k}")
        ch.root.parent = piv
        ch.root.location = (lx, -0.06, -0.5)
        ch.root.scale = (0.24, 0.24, 0.24)
        GP.act(ch, 1, n, seed=40 + k, look=False)
        tiny.append(ch)
    K.wave(tiny[2], f_b + 4, n, side="L")
    cw = GP.cow("S15cow", (0.55, -0.06, -0.5), 0.0, seed=2, face="happy", s=0.22)
    cw.root.parent = piv
    GP.animal_idle(cw, 1, n, seed=2)
    cam(x, [(1, c0, (5.9, 8.5, 1.85), 24), (n, (6.85, 4.1, 2.55), (5.9, 8.5, 1.9), 24)])   # face ~57 %, bubble in
    fill("S15fill", (7.0, 5.0, 3.4), (6.0, 8.5, 2.3), power=220)
    FX.aim_all()


def s16(x):  # Familien, die mit ihm dorthin — the dream: a family with a cow walks up the beach, Erik welcomes
    at_ice()
    n = x.n
    ep = (-0.5, 3.0, GZ)
    c0 = (9.0, 6.0, 2.6)
    erik = GP.make_erik(ep, toward(ep, (6.0, -1.0), 30), face="excited")
    GP.act(erik, 1, n, seed=21, changes=[(x.f(0.5), "laugh")])
    f = 1
    while f < n + 30:                                                 # arms wide open, welcoming
        erik.pose(f, armL=(-70, 0, 46), armR=(-70, 0, -46))
        erik.pose(f + 6, armL=(-84, 0, 38), armR=(-84, 0, -38))
        f += 12
    m, w, k, cw = family("S16", n, [(6.2, -1.0, GZ), (7.2, -0.4, GZ), (6.6, -1.8, GZ)],
                         faces=("smile", "excited", "laugh"), cow_spot=(7.8, -1.6, GZ), seed=3)
    for ch, sd in ((m, 4), (w, 5), (k, 6)):
        GP.act(ch, 1, n, seed=sd, look=False)
    m.walk(1, n, (6.2, -1.0, GZ), (3.8, 1.3, GZ), step_frames=9)
    w.walk(1, n, (7.2, -0.4, GZ), (4.7, 2.1, GZ), step_frames=9)
    K.run(k, 1, n, (6.6, -1.8, GZ), (4.0, 0.4, GZ), step=6)
    K.wave(w, 4, n, side="L")
    GP.animal_walk(cw, 1, n, (7.8, -1.6, GZ), (5.6, 0.4, GZ), step=9)
    GP.animal_faces(cw, 1, n, changes=[(x.f(0.4), "happy")], seed=3)
    for j, (a, b_) in enumerate((((8.6, -0.6), (6.6, 1.4)), ((8.2, -2.2), (6.4, -0.4)))):
        sh = GP.sheep(f"S16sh{j}", (a[0], a[1], GZ), 0.0, seed=7 + j, face="happy")
        GP.animal_walk(sh, 1, n, (a[0], a[1], GZ), (b_[0], b_[1], GZ), step=6)
        GP.animal_faces(sh, 1, n, seed=7 + j)
    for j, p in enumerate(((4.6, 1.4, 2.6), (2.2, 2.8, 2.8), (6.0, 0.4, 2.4))):
        FX.sparkles(p, 3 + j * 9, n=8, spread=0.9, seed=j)
    cam(x, [(1, c0, (2.0, 1.8, 1.2), 24), (n, (8.4, 5.6, 2.5), (1.8, 2.0, 1.25), 24)])    # faces at 56-60 %
    fill("S16fill", (6.0, 4.5, 3.5), (2.5, 2.0, 1.8), power=260)
    FX.aim_all()


def s17(x):  # Doch wer zieht schon — a snow gust hits the family: shock, the kid shivers
    at_ice()
    n = x.n
    c0 = (6.2, 6.4, 2.1)
    spots = [(3.4, 1.6, GZ), (4.3, 2.4, GZ), (3.9, 0.9, GZ)]
    rots = [toward(p, c0, d) for p, d in zip(spots, (-10, 10, 0))] + [toward((5.3, 0.6), c0, 40)]
    m, w, k, cw = family("S17", n, spots, faces=("smile", "smile", "smile"), rots=rots, cow_spot=(5.3, 0.6, GZ),
                         seed=3)
    f_g = x.f(0.25)
    for ch, sd in ((m, 7), (w, 8), (k, 9)):
        GP.act(ch, 1, n, seed=sd, look=False, changes=[(f_g + 2, "shock"), (f_g + 14, "scared")])
    GP.shiver(k, f_g + 4, n, seed=4)
    GP.hug(w, f_g + 6, hold_to=n)
    m.pose(f_g + 3, armL=(-120, 0, -20), armR=(-120, 0, 20), neck=(10, 0, 0))     # arms up against the snow
    GP.shiver(m, f_g + 10, n, seed=6)
    GP.animal_idle(cw, 1, n, seed=5)
    GP.animal_faces(cw, 1, n, changes=[(f_g + 2, "shock")], seed=5, blink=False)
    erik = GP.make_erik((1.2, 3.8, GZ), toward((1.2, 3.8), (3.8, 1.6), 30), face="smile")
    GP.act(erik, 1, n, seed=22, changes=[(f_g + 6, "worried")])
    gust("S17g", (-1.5, 5.0), (0.6, 3.4), -4.0, 12.0, f_g, n=60, seed=4)
    snowfall("S17sn", (4.0, 2.0, W.LAND_Z), n, n=30, spread=(3.5, 3.0), seed=17, wind=(0.08, 0.0))
    _c, t = cam(x, [(1, c0, (3.9, 1.7, 1.95), 28), (n, (5.9, 6.0, 2.1), (3.9, 1.7, 1.95), 28)])
    K.shake(t, f_g, f_g + 12, amp=0.03, freq=6)
    fill("S17fill", (5.5, 5.0, 3.0), (3.9, 1.7, 1.8), power=240)
    FX.aim_all()


def s18(x):  # freiwillig aufs Eis? — the family says no: the man waves it off, the woman shakes her head, the kid shivers
    at_ice()
    n = x.n
    c0, c1 = (2.0, -2.7, 1.62), (2.6, -2.5, 1.68)
    tg = (3.1, 2.4, 1.12)
    spots = [(2.35, 2.45, GZ), (3.85, 2.8, GZ), (3.05, 1.85, GZ)]
    rots = [toward(spots[0], c0, 12), toward(spots[1], c0, -14), toward(spots[2], c0, 0)]
    m, w, k, cw = family("S18", n, spots, faces=("worried", "worried", "scared"), rots=rots + [D(200)],
                         cow_spot=(5.4, 2.6, GZ), seed=3)
    GP.act(m, 1, n, seed=10, look=False, blink=True, changes=[(x.f(0.35), "angry")])
    GP.act(w, 1, n, seed=11, look=False, blink=True)
    GP.act(k, 1, n, seed=12, look=False, blink=False, idle=False)   # hips belong to shiver()
    f_s = x.f(0.25)
    m.pose(1, armL=(-20, 0, 10), armR=(-20, 0, -10))
    GP.shoo(m, f_s, n, seed=4)                                         # "no way!" - hands flap forward and down
    GP.arms_crossed(w, 1)
    f, j = x.f(0.15), 1
    while f < n + 20:                                                  # the woman slowly shakes her head
        w.pose(f, neck=(4, 0, 16 * j))
        j = -j
        f += 7
    GP.shiver(k, 1, n, seed=5)
    GP.animal_idle(cw, 1, n, seed=6)
    ep = (0.9, 5.2, GZ)
    erik = GP.make_erik(ep, toward(ep, c0, 10), face="shock")
    f_d = x.f(0.45)
    GP.act(erik, 1, n, seed=23, changes=[(f_d, "sad")])
    erik.pose(1, armL=(-70, 0, 34), armR=(-70, 0, -34))
    erik.pose(f_d + 10, armL=(-4, 0, 6), armR=(-4, 0, -6), neck=(14, 0, 0))   # arms drop, head hangs
    cam(x, [(1, c0, tg, 35), (n, c1, (3.2, 2.4, 1.14), 35)])
    fill("S18fill", (2.2, -1.5, 3.0), (3.1, 2.4, 1.4), power=220)
    FX.aim_all()


def s19(x):  # Also gibt er dem Land einen schönen Namen: — idea bulb, Erik paints GR.. GRÜN.. GRÜNLA..
    at_ice()
    n = x.n
    ep = (-0.7, 6.45, GZ)
    c0 = (4.4, 2.4, 2.3)
    f1, f2, f3 = x.f(0.38), x.f(0.6), x.f(0.82)
    stage_sign("S19st", [(1, "gr_sign_blank.png"), (f1, "gr_sign_p1.png"), (f2, "gr_sign_p2.png"),
                         (f3, "gr_sign_p3.png")])
    erik = GP.make_erik(ep, toward(ep, c0, 0), face="smirk")
    f_t = x.f(0.2)
    GP.act(erik, 1, n, seed=24, look=False, changes=[(f_t, "determined"), (f3 - 2, "smirk")])
    FX.idea_bulb(erik, 2, hold_=f_t)
    K.turn(erik, f_t - 4, f_t + 2, toward(ep, c0, 0), toward(ep, (0.6, 7.2), 0), loc=ep)
    br = GP.brush("S19brush")
    hold(erik, br, "R", loc=(0.0, -0.05, -0.8), rot=(D(80), 0, 0))
    f, k = f_t + 2, 0
    while f < n + 30:                                                 # brush strokes on the board
        erik.pose(f, armR=(-108 if k % 2 else -90, 0, -10 if k % 2 else 4))
        k += 1
        f += 5
    erik.pose(f3 - 2, neck=(0, 0, -38))                                # a sly look to us
    GP.paint_pot("S19pot", (-0.15, 6.2, W.LAND_Z))
    for j, (fr, px) in enumerate(((f1, 0.4), (f2, 1.1), (f3, 1.9))):
        FX.sparkles((px, 7.0, 2.0), fr, n=8, spread=0.4, seed=j, color="#C8FFB0")
    cam(x, [(1, c0, (0.9, 7.0, 2.05), 24), (n, (3.9, 2.9, 2.35), (0.8, 7.0, 2.1), 24)])
    fill("S19fill", (3.0, 3.5, 3.2), (0.0, 6.6, 2.1), power=240)
    FX.aim_all()


def s20(x):  # Grünland. Das klingt — the finished GRÜNLAND sign, Erik presents it with a wink
    at_ice()
    n = x.n
    c0 = (2.2, 1.4, 1.55)
    erik = GP.make_erik(W.ERIK_SIGN, toward(W.ERIK_SIGN, c0, -12), face="proud")
    GP.act(erik, 1, n, seed=25, changes=[(x.f(0.55), "wink"), (x.f(0.85), "smile")])
    GP.present(erik, 5, side="R", hold_to=n)
    erik.pose(1, armL=(8, 0, 30))
    for j in range(5):
        FX.sparkles((-0.1 + j * 0.8, 7.0, 1.6 + 0.35 * (j % 2) + 0.2), 2 + j * 4, n=8, spread=0.5, seed=j,
                    color="#C8FFB0")
    GP.flock("S20sh", 2, (5.8, 9.6, W.LAND_Z), (1.0, 0.6), seed=9, n_frames=n)
    cam(x, [(1, c0, (2.15, 7.0, 2.15), 24), (n, (2.2, 2.0, 1.6), (2.15, 7.0, 2.15), 24)])
    fill("S20fill", (2.5, 3.0, 2.8), (2.6, 7.0, 2.1), power=200)
    FX.aim_all()


def s21(x):  # nach Wiesen und nach — Erik crouches in the meadow and sniffs a flower
    at_ice()
    n = x.n
    ep = (2.2, 11.6, GZ)
    c0 = (5.6, 10.4, 1.45)          # from the east: the low south-east sun lights his face from the side, not head-on
    erik = GP.make_erik(ep, toward(ep, c0, 0), face="smile")
    GP.act(erik, 1, n, seed=26, look=False, idle=False, changes=[(x.f(0.35), "closed"), (x.f(0.75), "laugh")])
    K.crouch(erik, 1, depth=0.3, lean=10)
    fl = W.flower("S21fl", (0, 0, 0), None, col="#F6D84A")
    hold(erik, fl, "R", loc=(0.0, -0.05, -0.8), rot=(D(100), 0, 0))
    erik.pose(1, armR=(-70, 0, 26), armL=(-30, 0, -10))
    erik.pose(x.f(0.35), armR=(-100, 0, 32), neck=(-4, 0, 0))          # sniff... (flower under the chin)
    erik.pose(x.f(0.75), armR=(-92, 0, 28), neck=(-8, 0, 6))           # chin only a little up (no face into the sun)
    r = random.Random(21)
    for j in range(10):
        W.flower(f"S21f{j}", (ep[0] + r.uniform(-1.6, 1.8), ep[1] + r.uniform(-1.8, 1.0), W.LAND_Z), None,
                 col=r.choice(["#FFFFFF", "#F6D84A", "#C87AD8"]))
    FX.sparkles((2.1, 11.5, 2.75), x.f(0.4), n=8, spread=0.45, seed=3, color="#FFF2A8")   # above the head
    cam(x, [(1, c0, (2.2, 11.6, 1.55), 26), (n, (5.1, 10.6, 1.5), (2.2, 11.6, 1.57), 28)])
    fill("S21fill", (4.2, 13.4, 2.4), (2.2, 11.6, 1.9), power=110)    # soft fill on the shadow side
    FX.aim_all()


def s22(x):  # Futter für die Tiere. — a cow and sheep graze, Erik pats the cow
    at_ice()
    n = x.n
    cp = (6.8, 13.4, W.LAND_Z)
    cw = GP.cow("S22cow", cp, D(-120), seed=4, face="chew")
    GP.animal_idle(cw, 1, n, seed=6, look=False)
    GP.graze(cw, 1, n, every=22, seed=3)
    GP.animal_faces(cw, 1, n, changes=[(x.f(0.6), "happy")], seed=6)
    ep = (5.6, 12.6, GZ)
    c0 = (6.0, 7.4, 1.9)
    erik = GP.make_erik(ep, toward(ep, c0, 15), face="smile")
    GP.act(erik, 1, n, seed=27, changes=[(x.f(0.55), "laugh")])
    f = 1
    while f < n + 30:                                                 # pat, pat on the cow's back
        erik.pose(f, armL=(-52, 0, 38))
        erik.pose(f + 4, armL=(-40, 0, 30))
        f += 8
    sh = GP.sheep("S22sh", (4.6, 10.4, W.LAND_Z), toward((4.6, 10.4), c0, 0), seed=8, face="chew")
    GP.animal_idle(sh, 1, n, seed=8, look=False)
    GP.chew(sh, 1, n)
    GP.animal_faces(sh, 1, n, seed=8)
    GP.flock("S22fl", 4, (4.0, 15.5, W.LAND_Z), (2.5, 1.5), seed=10, n_frames=n)
    cam(x, [(1, c0, (5.9, 12.6, 1.8), 26), (n, (5.7, 8.0, 1.95), (5.9, 12.8, 1.85), 26)])
    fill("S22fill", (6.0, 9.0, 3.0), (5.8, 12.6, 1.8), power=220)
    FX.aim_all()


def market_crowd(prefix, n, spots, seed, faces=("excited", "talk", "smile")):
    return crowd(prefix, spots, n, faces=faces, seed=seed)


def s23(x):  # Zurück in Island erzählt er überall davon. — Erik on a barrel with a little GRÜNLAND board
    at_isl()
    n = x.n
    bx, by, _ = W.BARREL_SPOT
    top = W.LAND_Z + W.BARREL_H + 0.02
    erik = GP.make_erik((bx, by, top), SOUTH, face="talk")
    GP.act(erik, 1, n, seed=28, look=False, changes=[(x.f(0.6), "excited")])
    K.talk(erik, 1, n, faces=("talk", "excited"), every=6)
    sg = GP.small_sign("S23sign")
    hold_up(erik, sg, "R", [(1, -150, -16, 0), (x.f(0.4), -158, -12, 0), (x.f(0.8), -150, -18, 0),
                            (n + 20, -156, -14, 0)], loc=(0.0, -0.08, -0.82))
    f, k = 3, 0
    while f < n + 30:                                                 # the other hand talks
        erik.pose(f, armL=(-70 if k % 2 else -95, 0, 30))
        k += 1
        f += 7
    tgt = (bx, by)
    # the crowd stands in a U around the barrel, open towards the lens: nobody between the camera and Erik
    # (no backs, no bigger face in front of him), the ones beside / behind him face us three-quarter
    spots = [(bx - 2.3, 3.4), (bx - 2.2, 6.6), (bx + 2.4, 3.3), (bx + 3.4, 4.2), (bx - 3.0, 5.1), (bx + 1.9, 6.9),
             (bx - 4.6, 2.6), (bx + 4.8, 2.4)]
    vs = market_crowd("S23c", n, [(sx, sy, toward((sx, sy), tgt, 0)) for sx, sy in spots], seed=23)
    K.clap([vs[1], vs[5]], x.f(0.5), n)
    c0 = (bx + 0.7, 0.0, 2.7)
    cam(x, [(1, c0, (bx + 0.05, by, 2.6), 28),                         # Erik's face at ~62 % the whole shot
            (n, (bx + 0.45, 0.8, 2.8), (bx + 0.05, by, 2.68), 28)])
    fill("S23fill", (bx + 1.4, 1.2, 3.8), (bx, by, 3.2), power=200)
    FX.aim_all()


def s24(x):  # Und der Trick klappt. — the crowd cheers, a couple hugs, Erik winks
    at_isl()
    n = x.n
    bx, by, _ = W.BARREL_SPOT
    top = W.LAND_Z + W.BARREL_H + 0.02
    c0 = (bx + 2.6, 0.5, 2.75)
    erik = GP.make_erik((bx, by, top), toward((bx, by), c0, 0), face="excited")
    GP.act(erik, 1, n, seed=29, look=False, changes=[(x.f(0.55), "wink"), (x.f(0.8), "laugh")])
    sg = GP.small_sign("S24sign")
    hold_up(erik, sg, "R", [(1, -150, -16, 0), (x.f(0.3), -165, -8, 0), (x.f(0.5), -150, -20, 0),
                            (x.f(0.7), -165, -8, 0), (n + 20, -150, -20, 0)], loc=(0.0, -0.08, -0.82))
    erik.pose(1, armL=(-150, 0, 26))
    erik.pose(x.f(0.5), armL=(-160, 0, 20))
    # around and behind the barrel, never between the lens and Erik (he stays the biggest face, at ~62 %)
    spots = [(bx - 2.4, 3.4), (bx - 3.4, 5.6), (bx + 4.4, 8.4), (bx + 0.6, 8.6), (bx + 3.2, 6.8), (bx - 4.6, 2.4),
             (bx + 4.0, 2.6)]
    rz = [toward(p, c0, -40 if k % 2 else 30) for k, p in enumerate(spots)]
    vs = market_crowd("S24c", n, [(p[0], p[1], r_) for p, r_ in zip(spots, rz)], seed=24,
                      faces=("laugh", "excited", "smile"))
    K.cheer(vs, 2, n + 20, seed=4)
    hp, wp = (bx - 2.3, 5.3), (bx - 1.8, 5.8)                       # the couple hugs side-on to the lens (profiles)
    hm = GP.make_man("S24hm", 1, (hp[0], hp[1], GZ), toward(hp, wp, 0), face="laugh")
    hw = GP.make_woman("S24hw", 0, (wp[0], wp[1], GZ), toward(wp, hp, 0), face="laugh")
    for ch, sd in ((hm, 30), (hw, 31)):
        GP.act(ch, 1, n, seed=sd, look=False)
        GP.hug(ch, 3, hold_to=n)
    kp = (bx + 0.85, 5.6)                                             # beside the barrel, behind Erik's raised arm
    kd = GP.make_kid("S24k", 0, (kp[0], kp[1], GZ), toward(kp, c0, 0), face="excited")
    GP.act(kd, 1, n, seed=32, look=False, idle=False)
    for f in range(3, n + 20, 14):                                    # small happy hops
        GP.jump(kd, f, h=0.15)
    K.cheer([kd], 3, n + 20, seed=5)
    K.confetti((bx, by, W.LAND_Z), x.f(0.3), n=40, spread=3.0, seed=6, dur=50, h=5.0,
               cols=["#B8322E", "#2E5E92", "#E8B840", "#3E7A4A", "#F2ECDC"])
    cam(x, [(1, c0, (bx + 0.1, by, 2.55), 26), (n, (bx + 1.9, 0.9, 2.85), (bx + 0.05, by, 2.62), 26)])
    fill("S24fill", (bx + 2.6, 1.6, 3.6), (bx, by, 3.2), power=220)
    FX.aim_all()


def s25(x):  # Fünfundzwanzig Schiffe fahren mit ihm los, — the fleet leaves Iceland, "25", Erik waving
    at_isl("day")
    n = x.n
    rz = WEST
    p0, p1 = (IX - 25.0, -40.0, 0.0), (IX - 28.5, -40.0, 0.0)
    stow(KN)
    W.voyage(KN, 1, n, p0, p1, rot_z=rz)
    W.bob(KN, 1, n, amp=1.0, seed=25)
    W.billow(KN, 1, n)
    W.wake("S25wake", KN)
    erik = GP.make_erik((0, 0, 0), 0.0, face="excited")
    W.on_deck(erik, KN, 0.5, -5.0, D(-28))                           # turned to the camera ahead of the bow
    GP.act(erik, 1, n, seed=33, changes=[(x.f(0.5), "laugh")])
    K.wave(erik, 2, n + 20, side="R", amp=30)
    sailor("S25s", 1, KN, -0.9, -2.0, D(160), face="smile", seed=5, n=n)
    big = [("gr_ship1", (IX - 12.0, -50.0, 0.0)), ("gr_ship2", (IX - 8.0, -34.0, 0.0)),
           ("gr_ship3", (IX + 2.0, -62.0, 0.0))]
    for j, (nm, p) in enumerate(big):
        stow(nm)
        W.voyage(nm, 1, n, p, (p[0] - 3.5, p[1], 0.0), rot_z=rz)
        W.bob(nm, 1, n, amp=1.0, seed=40 + j)
    K.hide("gr_moor0", "gr_moor1")
    r = random.Random(25)
    k = 0
    for row in range(4):
        for col in range(6):
            if k >= 21:
                break
            p = (IX - 4.0 + row * 15.0 + r.uniform(-3, 3), -72.0 + col * 7.0 + r.uniform(-2, 2) + row * 1.5, 0.0)
            if any(math.hypot(p[0] - q[0], p[1] - q[1]) < 8.0 for _nm, q in big):
                p = (p[0] + 8.0, p[1], 0.0)
            nm = f"S25lo{k}"
            W.ship_lo(nm, p, rz, None, sail=r.choice(["rw", "bw", "yr"]), seed=k)
            W.voyage(nm, 1, n, p, (p[0] - 3.5, p[1], 0.0), rot_z=rz)
            W.bob(nm, 1, n, amp=1.2, seed=50 + k)
            k += 1
    # the "25" sails along with the fleet (same speed as the camera), in the clear sky right of the knarr's
    # sail: it stays at the same place in the frame and nothing passes in front of it
    nr, piv = FX.free_counter("S25n", 25, (IX - 21.8, -48.5, 7.4), size=3.0)
    key(nr, 1, loc=(IX - 21.8, -48.5, 7.4))
    key(nr, n, loc=(IX - 25.3, -48.5, 7.4))
    linear(nr)
    key(piv, 0, scale=(0.001, 0.001, 0.001))
    key(piv, x.f(0.3), scale=(0.001, 0.001, 0.001))
    key(piv, x.f(0.3) + 4, scale=(1.2, 1.2, 1.2))
    key(piv, x.f(0.3) + 8, scale=(1.0, 1.0, 1.0))
    zf = face_z(erik, erik.root.location[2])
    # tracking shot ahead of the bow, moving with the ship (linear like voyage()): Erik's face readable from
    # frame 1 at ~62 %, the knarr's sail upper left, the fleet following behind, "25" upper right
    cam(x, [(1, (IX - 37.4, -36.5, 4.3), lw(p0, rz, 0.5, -5.0, zf - 1.3), 28),
            (n, (IX - 40.9, -36.5, 4.3), lw(p1, rz, 0.5, -5.0, zf - 1.3), 28)], ease=False)
    fill("S25fill", (IX - 35.0, -37.0, 5.0), lw(p0, rz, 0.5, -5.0, zf), power=300)
    FX.aim_all()


def s26(x):  # vierzehn kommen an. — bright fog in the fjord: ships arrive, others turn back into the fog, "14"
    at_ice("fog", beached=False)
    stow(KN)
    n = x.n
    rz = NORTH
    p0, p1 = (7.0, -26.0, 0.0), (7.0, -22.5, 0.0)
    W.voyage(KN, 1, n, p0, p1, rot_z=rz)
    W.bob(KN, 1, n, amp=0.8, seed=26)
    W.wake("S26wake", KN)
    W.raise_sail(KN, 1, x.f(0.22), up=False)                          # arriving: the crew takes in the sail
    erik = GP.make_erik((0, 0, 0), 0.0, face="smile")
    W.on_deck(erik, KN, 1.0, -5.0, D(25))
    GP.act(erik, 1, n, seed=34, changes=[(x.f(0.5), "proud")])
    K.wave(erik, 3, n + 20, side="L", amp=25)
    r = random.Random(26)
    spots = [(-12, -34), (20, -38), (-26, -48), (32, -52), (2, -50), (-8, -62), (16, -66), (-30, -70), (40, -74),
             (4, -80), (-18, -86), (26, -90), (-38, -96)]
    for k, (sx, sy) in enumerate(spots):
        nm = f"S26lo{k}"
        p = (sx + r.uniform(-2, 2), sy + r.uniform(-2, 2), 0.0)
        W.ship_lo(nm, p, rz, None, sail=r.choice(["rw", "bw", "yr"]), seed=k)
        W.voyage(nm, 1, n, p, (p[0], p[1] + 3.5, 0.0), rot_z=rz)
        W.bob(nm, 1, n, amp=1.0, seed=60 + k)
    for k, (sx, sy) in enumerate(((-6, -108), (22, -116), (-28, -124), (44, -112))):   # turning back
        nm = f"S26back{k}"
        p = (float(sx), float(sy), 0.0)
        W.ship_lo(nm, p, rz, None, sail=r.choice(["rw", "bw", "yr"]), seed=20 + k)
        root, _pv = W.ship_parts(nm)
        f_t = 2 + k * 5
        key(root, 1, loc=p, rot=(0, 0, rz))
        key(root, f_t, loc=p, rot=(0, 0, rz))
        key(root, f_t + 18, loc=(p[0] + 3.0, p[1] - 2.0, 0.0), rot=(0, 0, rz - D(180)))
        key(root, n + 40, loc=(p[0] + 3.0, p[1] - 14.0, 0.0), rot=(0, 0, rz - D(180)))
        smooth(root)
        W.bob(nm, 1, n, amp=1.0, seed=70 + k)
    _r, piv = FX.free_counter("S26n", 14, (14.0, -40.0, 10.0), size=4.0)
    key(piv, 0, scale=(0.001, 0.001, 0.001))
    key(piv, x.f(0.25), scale=(0.001, 0.001, 0.001))
    key(piv, x.f(0.25) + 4, scale=(1.2, 1.2, 1.2))
    key(piv, x.f(0.25) + 8, scale=(1.0, 1.0, 1.0))
    zf = face_z(erik, erik.root.location[2])
    cam(x, [(1, (2.0, -14.6, 3.6), lw(p0, rz, 1.0, -5.0, zf - 0.9), 30),       # ahead of the bow: face ~60 %
            (n, (2.2, -11.2, 3.5), lw(p1, rz, 1.0, -5.0, zf - 0.9), 30)])
    fill("S26fill", (3.0, -15.6, 4.6), lw(p0, rz, 1.0, -5.0, zf), power=250)
    FX.aim_all()


def s27(x):  # Wie weit die Wikinger noch gesegelt sind, — Greenland settled: Erik shades his eyes by the sign
    at_ice()
    n = x.n
    ep = (4.4, 6.2, GZ)
    c0 = (6.0, 3.5, 1.8)
    erik = GP.make_erik(ep, toward(ep, c0, -20), face="determined")
    GP.act(erik, 1, n, seed=35, changes=[(x.f(0.6), "smile")])
    GP.shade_eyes(erik, 4, side="R", hold_to=n)
    erik.pose(1, armL=(8, 0, 30))
    W.turf_house("S27house", (6.0, 19.5, W.LAND_Z), D(-6), None, seed=5)
    # the settlers work just behind Erik, to the right: revealed by the pan in the second half
    m = GP.make_man("S27m", 0, (5.2, 8.6, GZ), toward((5.2, 8.6), (6.0, 8.9)), face="smile", cap=True)
    GP.act(m, 1, n, seed=36, look=False)
    m.walk(1, n, (5.2, 8.6, GZ), (6.0, 8.9, GZ), step_frames=10)
    turf = box("S27turf", (0.5, 0.3, 0.25), (0, 0, 0), mat("#6A5A3A", rough=0.95, noise=0.15), bevel=0.04)
    GP.carry(m, turf)
    w = GP.make_woman("S27w", 1, (5.2, 11.8, GZ), toward((5.2, 11.8), (6.4, 3.3), 0), face="smile")
    GP.act(w, 1, n, seed=37)
    K.wave(w, 3, n, side="R")
    GP.flock("S27fl", 4, (5.0, 14.5, W.LAND_Z), (1.8, 1.0), seed=11, n_frames=n)
    kd = GP.make_kid("S27k", 0, (4.9, 9.8, GZ), toward((4.9, 9.8), (6.0, 10.2)), face="laugh")
    GP.act(kd, 1, n, seed=38, look=False)
    K.run(kd, 1, n, (4.9, 9.8, GZ), (6.0, 10.2, GZ), step=6)
    # first half: the whole GRÜNLAND sign + Erik (face ~62 %); then a calm pan right onto the settlers
    a_ = (c0, (2.8, 7.0, 1.8), 24)
    cam(x, [(1, *a_), (0.45, *a_), (n, (6.4, 3.3, 1.9), (4.0, 9.0, 1.85), 24)])
    fill("S27fill", (5.6, 4.0, 3.0), (4.4, 6.2, 2.3), power=220)
    FX.aim_all()


def s28(x):  # sogar bis nach Amerika, — a longship heads for a forested coast, "AMERIKA!"
    at_vin()
    stow(KN)
    n = x.n
    p0, p1 = (VX + 3.0, VY - 48.0, 0.0), (VX + 0.5, VY - 45.5, 0.0)
    W.voyage(KN, 1, n, p0, p1)
    W.bob(KN, 1, n, amp=1.2, seed=28)
    W.billow(KN, 1, n)
    W.wake("S28wake", KN)
    rz = LR(p0, p1)
    erik = GP.make_erik((0, 0, 0), 0.0, face="excited")
    W.on_deck(erik, KN, 0.4, -5.0, D(10))
    GP.act(erik, 1, n, seed=39)
    K.point(erik, 3, side="R", up=20, hold_to=n)
    for k, (lx, ly) in enumerate(((-1.0, -3.4), (1.1, -2.2))):
        s = sailor(f"S28s{k}", k, KN, lx, ly, D(10), face="excited", seed=50 + k, n=n)
        K.cheer([s], 4 + 3 * k, n + 20, seed=k)
    FX.say(None, "AMERIKA!", x.f(0.2), anchor=(VX - 6.0, VY - 24.0, 9.0), size=1.8, hold=n, col="#18B060")
    cam(x, [(1, (VX + 17.0, VY - 50.0, 6.5), (VX - 4.0, VY - 30.0, 4.0), 24),
            (n, (VX + 15.0, VY - 48.5, 6.2), (VX - 5.0, VY - 28.0, 4.2), 24)])
    fill("S28fill", (VX + 10.0, VY - 46.0, 6.0), lw(p0, rz, 0.4, -5.0, 3.2), power=350)
    FX.aim_all()


def s29(x):  # hörst du in unserer — the crew cheers at the bow
    at_vin()
    stow(KN)
    n = x.n
    p0, p1 = (VX + 1.0, VY - 40.0, 0.0), (VX - 0.5, VY - 38.5, 0.0)
    W.voyage(KN, 1, n, p0, p1)
    W.bob(KN, 1, n, amp=1.2, seed=29)
    W.wake("S29wake", KN)
    rz = LR(p0, p1)
    crew = []
    for k, (lx, ly) in enumerate(((0.9, -4.6), (-0.9, -4.2), (0.2, -3.2), (-1.2, -2.6))):
        if k == 0:
            ch = GP.make_erik((0, 0, 0), 0.0, face="laugh")
            W.on_deck(ch, KN, lx, ly, D(45))
            GP.act(ch, 1, n, seed=40)
        else:
            ch = sailor(f"S29s{k}", k, KN, lx, ly, D(45), face=["laugh", "excited", "smile"][k - 1], seed=60 + k, n=n)
        crew.append(ch)
    K.cheer(crew, 2, n + 20, seed=6)
    zf = face_z(crew[0], crew[0].root.location[2])
    cam(x, [(1, lw(p0, rz, 6.5, -11.0, 3.6), lw(p0, rz, 0.0, -4.0, zf - 0.2), 26),
            (n, lw(p1, rz, 6.0, -10.4, 3.5), lw(p1, rz, 0.0, -4.0, zf - 0.15), 26)])
    fill("S29fill", lw(p0, rz, 5.0, -8.0, 4.0), lw(p0, rz, 0.0, -4.0, zf), power=300)
    FX.aim_all()


def s30(x):  # Folge über die Wikinger, — Erik at the bow, the forest behind him, points at the viewer
    at_vin()
    stow(KN)
    n = x.n
    rz = NORTH
    p0, p1 = (VX, VY - 30.0, 0.0), (VX, VY - 28.6, 0.0)
    W.voyage(KN, 1, n, p0, p1, rot_z=rz)
    W.bob(KN, 1, n, amp=0.8, seed=30)
    W.wake("S30wake", KN)
    erik = GP.make_erik((0, 0, 0), 0.0, face="smile")
    W.on_deck(erik, KN, 0.5, -5.0, D(-125))
    GP.act(erik, 1, n, seed=41, changes=[(x.f(0.45), "excited")])
    K.point(erik, x.f(0.3), side="R", up=8, hold_to=n)
    erik.pose(1, armL=(8, 0, 30))
    zf = face_z(erik, erik.root.location[2])
    e0, e1 = lw(p0, rz, 0.5, -5.0, zf), lw(p1, rz, 0.5, -5.0, zf)
    cam(x, [(1, (VX + 4.6, VY - 28.6, 3.5), (e0[0], e0[1], zf - 0.15), 32),
            (n, (VX + 4.0, VY - 27.4, 3.4), (e1[0], e1[1], zf - 0.1), 32)])
    fill("S30fill", (VX + 3.5, VY - 27.0, 4.2), e0, power=250)
    FX.aim_all()


def s31(x):  # Link in der Bio. — Erik points down to the link and winks
    at_vin()
    stow(KN)
    n = x.n
    rz = NORTH
    p0, p1 = (VX, VY - 28.6, 0.0), (VX, VY - 27.2, 0.0)
    W.voyage(KN, 1, n, p0, p1, rot_z=rz)
    W.bob(KN, 1, n, amp=0.8, seed=31)
    W.wake("S31wake", KN)
    erik = GP.make_erik((0, 0, 0), 0.0, face="proud")
    W.on_deck(erik, KN, 0.5, -5.0, D(-135))
    GP.act(erik, 1, n, seed=42, changes=[(x.f(0.5), "wink"), (x.f(0.8), "laugh")])
    f, k = 3, 0
    while f < n + 30:                                                 # pointing down, tapping the air
        erik.pose(f, armR=(-38 if k % 2 else -50, 0, 6))
        k += 1
        f += 6
    erik.pose(1, armL=(8, 0, 30), neck=(8, 0, 0))
    zf = face_z(erik, erik.root.location[2])
    e0, e1 = lw(p0, rz, 0.5, -5.0, zf), lw(p1, rz, 0.5, -5.0, zf)
    cam(x, [(1, (VX + 3.6, VY - 27.6, 3.0), (e0[0], e0[1], zf - 0.2), 30),
            (n, (VX + 3.1, VY - 26.4, 3.05), (e1[0], e1[1], zf - 0.15), 30)])
    fill("S31fill", (VX + 3.0, VY - 26.0, 4.0), e0, power=250)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19,
                   s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31], no_stop_cut=True)
