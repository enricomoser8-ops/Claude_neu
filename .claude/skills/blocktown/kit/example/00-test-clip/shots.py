"""Test clip "In this town, everyone has a pet dragon. Except me." (3 shots, about 4.7 s) in STARTER TOWN.

words.json and timing.json in this folder are PLACEHOLDERS (a plausible voice at about 3.5 words/s) so the clip
can be checked and rendered before any voice exists. Once the real voice is recorded, the voice tools rewrite
words.json and cue_timing.py rewrites timing.json from the CUES below: the shots follow automatically, because
every moment is found from the words (x.fw("dragon")), never typed as a frame number.

1. Fly-in from high above, along the street, diving fast towards the hero's block: neighbours on the sidewalks,
   pet dragons hovering over yards, one crossing the street, a car driving by.
2. Same axis, closer: three neighbours walk towards the camera with their dragons flying at their shoulders
   (the rule in action, readable at a glance); a kid runs past with a tiny dragon.
3. "Except me.": fast push-in from the front on the hero, alone on his walkway, holding a leash tied to a pet
   ROCK with googly eyes; a dragon flies past behind him; he goes from worried to sad on "me".
Check: python3 tools/blender/mock_check.py --world starter_town --video videos/00-test-clip --shots 1-3
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import props as PR
from lib import starter_people as SPP
from lib import starter_town as W
from lib.core import box, sphere, mat, key, linear, smooth
from lib.rig import face, hold, leash, bumpy

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {1: 0.6, 2: 0.6, 3: 0.75}             # where the preview still is taken (fraction of the shot)
CHECK_OK = {1: ["NO_FACE"]}                       # the fly-in is a wide shot: faces are too small on purpose
LR = C.look_rot
NORTH, SOUTH, EAST, WEST = D(180), 0.0, D(90), D(-90)
WZ = W.WALK_Z


def POST_ENGINE(sc, quality):
    """Render settings of this video (applied after core.set_engine)."""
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
    ("In this town", 0.0),          # 1  fly-in over the street, dragons over the yards
    ("pet dragon", -0.3),           # 2  same axis, closer: neighbours walking with their dragons
    ("Except", -0.15),              # 3  fast push-in on the hero and his pet rock
]
DRAGON_COLS = ["#E84A5F", "#3FA9F5", "#8A4AD8", "#5CB88A", "#F2B530", "#FF7A1A"]


# ------------------------------------------------------------------------------ helpers
def town(m="day"):
    W.mood(m)
    K.only("LOC_town")


def walker_with_dragon(name, k, p0, p1, n, col, face_="smile", side=1, kid=False, step=12):
    """A neighbour walking from p0 to p1 with a pet dragon hovering at shoulder height on one side."""
    ch = SPP.make_extra(name, k, p0, LR(p0, p1), face=face_, kid=kid)
    ch.walk(1, n, p0, p1, step_frames=step)
    S = ch.s
    rz = LR(p0, p1)
    ox, oy = side * 0.95 * S * math.cos(rz), side * 0.95 * S * math.sin(rz)       # to the side of the walker
    drg = SPP.pet_dragon(f"{name}_drg", p0, rz, color=col, s=0.75 if not kid else 0.5)
    z = p0[2] + (1.75 if not kid else 1.2) * S
    f = 1
    while f <= n + 30:                                    # follows its owner, bobbing (keys past the cut too)
        t = (f - 1) / max(1, n - 1)
        x = p0[0] + (p1[0] - p0[0]) * t + ox
        y = p0[1] + (p1[1] - p0[1]) * t + oy
        key(drg, f, loc=(x, y, z + (0.12 if (f // 8) % 2 else 0.0)), rot=(0, 0, rz))
        f += 8
    smooth(drg)
    return ch, drg


def flying_dragon(name, p0, p1, f0, f1, col, s=1.0):
    """A dragon crossing the frame (sky, street) from p0 to p1, facing its direction of flight."""
    drg = SPP.pet_dragon(name, p0, LR(p0, p1), color=col, s=s, flap=6)
    key(drg, f0, loc=p0)
    key(drg, f1, loc=p1)
    linear(drg)
    return drg


def pet_rock(name, loc):
    """The hero's pet: a grey rock with googly eyes and a tiny red collar."""
    r = PR.root_of(name, loc)
    rock = sphere(f"{name}_body", 0.22, (0, 0, 0.16), mat("#8A8680", rough=0.85, noise=0.15), r, segs=14)
    rock.scale = (1.2, 1.0, 0.75)
    bumpy(rock, 0.03, 0.3)
    for sx in (-1, 1):
        sphere(f"{name}_eyew{sx}", 0.07, (sx * 0.08, -0.19, 0.24), mat("#FFFFFF", rough=0.3), r, segs=10)
        sphere(f"{name}_eyep{sx}", 0.035, (sx * 0.08 + 0.015, -0.25, 0.22), mat("#17151C"), r, segs=8)
    box(f"{name}_collar", (0.34, 0.3, 0.04), (0, 0.02, 0.3), mat("#E84A5F"), r, bevel=0.01)
    return r


# ============================================================================== shots
def s01(x):  # In this town, everyone has... — fly-in from high above, diving along the street
    town()
    n = x.n
    for j, (k, p0, p1, col) in enumerate((
            (0, (-6.6, 14.0, WZ), (-6.6, 8.0, WZ), 0), (1, (6.6, 4.0, WZ), (6.6, 10.0, WZ), 1),
            (2, (-6.5, -16.0, WZ), (-6.5, -10.0, WZ), 2), (3, (6.5, -26.0, WZ), (6.5, -32.0, WZ), 3))):
        walker_with_dragon(f"S1w{j}", k, p0, p1, n, DRAGON_COLS[col], side=1 if p0[0] < 0 else -1)
    for j, (x_, y_) in enumerate(((-11.0, 30.0), (12.5, -20.0), (-12.0, -30.0), (11.0, 22.0))):   # over the yards
        d = SPP.pet_dragon(f"S1yd{j}", (x_, y_, 3.0), D(40 * j), color=DRAGON_COLS[(j + 2) % 6], s=0.9)
        SPP.dragon_hover(d, 1, n, (x_, y_, 3.0 + j * 0.4), amp=0.25)
    flying_dragon("S1fly", (-22.0, 6.0, 9.0), (18.0, 14.0, 10.5), 1, n + 30, DRAGON_COLS[5], s=1.4)
    car = PR.car("S1car", (2.0, -40.0, 0.1), D(180), "#3FA9F5", kind="hatch")
    key(car, 1, loc=(2.0, -40.0, 0.1))
    key(car, n, loc=(2.0, -22.0, 0.1))
    linear(car)
    K.cam_path(x, [(1, (3.0, -112.0, 46.0), (-2.0, 30.0, 6.0), 22),
                   (0.55, (1.0, -52.0, 19.0), (-3.0, 12.0, 3.0), 22),
                   (n, (-2.0, -17.0, 6.5), (-5.2, 6.0, 2.0), 24)], ease=False)
    FX.aim_all()


def s02(x):  # ...a pet dragon. — same axis, closer: neighbours walk towards the camera with their dragons
    town()
    n = x.n
    a, _ = walker_with_dragon("S2a", 1, (-6.4, 4.6, WZ), (-6.4, 1.4, WZ), n, DRAGON_COLS[0], face_="smile", side=1)
    b, _ = walker_with_dragon("S2b", 0, (-7.3, 6.8, 0.1), (-7.3, 3.9, 0.1), n, DRAGON_COLS[1], face_="laugh",
                              side=-1)
    c, _ = walker_with_dragon("S2c", 5, (-5.9, 9.5, WZ), (-6.0, 6.6, WZ), n, DRAGON_COLS[2], face_="excited",
                              side=1)
    kid, _ = walker_with_dragon("S2k", 2, (-6.9, 12.0, WZ), (-6.6, 7.0, WZ), n, DRAGON_COLS[4], face_="excited",
                                side=1, kid=True, step=7)
    K.alive([a, b, c], 1, n, seed=3, idle=False)          # glances and blinks while walking
    K.wave(a, x.fw("dragon", d=0.5) - 4, n, side="L", amp=30)
    face(b, x.fw("dragon", d=0.5), "proud")
    for j, (x_, y_) in enumerate(((7.0, 6.0), (12.0, 12.0))):  # across the street, out of focus
        SPP.make_extra(f"S2bg{j}", 6 + j, (x_, y_, WZ), LR((x_, y_), (-4.0, -6.0)), face="smile")
    flying_dragon("S2fly", (6.0, 22.0, 7.5), (-14.0, 14.0, 6.0), 1, n + 30, DRAGON_COLS[3], s=1.2)
    K.cam_path(x, [(1, (-3.9, -6.8, 2.45), (-6.4, 4.0, 1.75), 30), (n, (-4.4, -3.6, 2.35), (-6.5, 4.5, 1.75), 32)])
    K.handheld(bpy.data.objects.get("Cam_target"), n, amp=0.02)
    K.fill_light("S2fill", (-3.0, -4.0, 4.0), (-6.5, 3.0, 2.0), power=250, size=4.0)
    FX.aim_all()


def s03(x):  # Except me. — fast push-in from the front: the hero alone with his pet rock
    town()
    n = x.n
    p = (-10.1, 2.0, 0.125)
    hero = SPP.make_hero(p, LR(p, (-4.0, 1.8)), face="worried")
    K.alive([hero], 1, n, seed=7, look=False)
    rock = pet_rock("S3rock", (-9.4, 1.1, 0.125))
    hand = C.empty("S3hand", (0, 0, 0))
    hold(hero, hand, "R", loc=(0.0, -0.05, -0.82))
    hero.pose(1, armR=(-25, 0, -6))
    leash("S3leash", hand, rock, color="#E84A5F")
    f_me = x.fw("me", d=0.55)
    face(hero, f_me, "sad")
    hero.pose(1, neck=(0, 0, 0))
    hero.pose(f_me, neck=(8, 0, -6))                       # head drops a little on "me"
    hero.pose(f_me + 14, neck=(12, 0, -8))
    flying_dragon("S3fly", (-14.0, 12.0, 6.0), (-14.0, -10.0, 5.2), 1, n + 30, DRAGON_COLS[0], s=1.0)
    K.cam_path(x, [(1, (-3.8, 1.5, 2.15), (-10.1, 2.0, 1.32), 30), (n, (-7.6, 1.85, 1.75), (-10.1, 2.0, 1.36), 34)],
               ease=False)
    K.fill_light("S3fill", (-6.0, 1.0, 2.6), (-10.1, 2.0, 1.5), power=200, size=2.5)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03], no_stop_cut=True)
