"""TEMPLATE of a video's shots.py: copy it to videos/NN-name/shots.py, then
- replace `starter_town as W` / `starter_people as PPL` by the modules of the new world and its characters
  (same helper names expected: mood, MOODS, make_hero, make_extra...);
- write the CUES (one per shot: the first words of the passage the shot shows + an offset in seconds, or
  "@SOUND:k" for the k-th inserted sound of marks.json);
- write one function per shot, sNN(x), then SHOTS = K.bind(V, [...], no_stop_cut=True).

Inside a shot, x is the shot context:
  x.n             number of frames of the shot (from timing.json)
  x.f(0.4)        frame at 40 % of the shot
  x.fw("dragon")  frame where the word is heard (falls back to x.f(d) without a voice); off=, occ=, d=
  x.fm(0, sound="BUZZ")  frames of an inserted sound (marks.json)
Rules that keep shots clean (see the skill's shots.md):
- a face, lit, ABOVE the subtitle line (60 % from the top): aim the camera a little below the face;
- nothing between the lens and the face; the camera always moves a little (K.handheld at least);
- nobody is frozen (K.alive) and nothing stops at the cut (bind(..., no_stop_cut=True) extends walks);
- call FX.aim_all() at the END of a shot that has counters, comic words, hearts or buzz lines.
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import props as PR
from lib import starter_people as PPL        # <- the characters of this video
from lib import starter_town as W            # <- the world of this video
from lib.core import box, cylinder, sphere, cone, empty, mat, key, key_visible, smooth, linear
from lib.rig import face, hold, hold_up

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {}                    # {shot: fraction} where the preview still is taken (default 0.5)
CHECK_OK = {}                    # {shot: ["CODE" or "CODE:object*"]}: alerts of check_shots.py that are wanted
LR = C.look_rot                  # LR(src, dst) = rot_z for something at src to face dst
NORTH, SOUTH, EAST, WEST = D(180), 0.0, D(90), D(-90)      # rot_z to FACE north / south / east / west


def POST_ENGINE(sc, quality):
    """Render settings of this video, applied after core.set_engine (more samples in hq, fast GI)."""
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
    ("In this town", 0.0),        # 1  fly-in from a little high, diving fast towards the place of the story
    ("everyone", 0.25),           # 2  SAME AXIS, closer: characters showing the rule in action
    ("Except", -0.15),            # 3  fast push-in from the front on the hero
]


# ------------------------------------------------------------------------------ helpers
def town(m="day"):
    """Outdoor shot: mood + only the town visible."""
    W.mood(m)
    K.only("LOC_town")


def home(m="inside_day"):
    """Indoor shot (the interior is built far away from the town)."""
    W.mood(m)
    K.only("LOC_home")


# ============================================================================== shots
def s01(x):  # In this town... — fly-in: high above the street, diving fast along its axis
    town()
    n = x.n
    for j in range(4):                                     # life in the street (seen small)
        p0 = (-6.6 if j % 2 else 6.6, -20.0 + j * 9.0, W.WALK_Z)
        p1 = (p0[0], p0[1] + 5.0, W.WALK_Z)
        PPL.make_extra(f"S1w{j}", j, p0, LR(p0, p1), face="smile").walk(1, n, p0, p1, step_frames=12)
    K.cam_path(x, [(1, (3.0, -110.0, 45.0), (-2.0, 30.0, 6.0), 22),
                   (0.55, (1.0, -50.0, 18.0), (-3.0, 12.0, 3.0), 22),
                   (n, (-2.0, -17.0, 6.5), (-5.0, 6.0, 2.0), 24)], ease=False)
    FX.aim_all()


def s02(x):  # ...everyone... — same axis, closer: the rule in action, faces towards the camera
    town()
    n = x.n
    a = PPL.make_extra("S2a", 1, (-6.4, 4.6, W.WALK_Z), SOUTH, face="smile")
    a.walk(1, n, (-6.4, 4.6, W.WALK_Z), (-6.4, 1.6, W.WALK_Z), step_frames=12)
    b = PPL.make_extra("S2b", 4, (-7.2, 7.0, 0.1), SOUTH, face="laugh")
    b.walk(1, n, (-7.2, 7.0, 0.1), (-7.2, 4.2, 0.1), step_frames=12)
    K.alive([a, b], 1, n, seed=3, idle=False)
    K.wave(a, x.fw("everyone", d=0.4), n, side="L", amp=30)
    K.cam_path(x, [(1, (-3.9, -6.8, 2.45), (-6.4, 4.0, 1.75), 30), (n, (-4.4, -3.6, 2.35), (-6.5, 4.5, 1.75), 32)])
    K.handheld(bpy.data.objects.get("Cam_target"), n, amp=0.02)
    K.fill_light("S2fill", (-3.0, -4.0, 4.0), (-6.5, 3.0, 2.0), power=250, size=4.0)
    FX.aim_all()


def s03(x):  # Except me. — fast push-in from the front on the hero
    town()
    n = x.n
    p = W.HERO_SPOTS["walkway"]
    hero = PPL.make_hero(p, LR(p, (-4.0, 1.8)), face="worried")
    K.alive([hero], 1, n, seed=7)
    face(hero, x.fw("me", d=0.55), "sad")
    K.cam_path(x, [(1, (-3.8, 1.5, 2.15), (p[0], p[1], 1.32), 30), (n, (-7.6, 1.85, 1.75), (p[0], p[1], 1.36), 34)],
               ease=False)
    K.fill_light("S3fill", (-6.0, 1.0, 2.6), (p[0], p[1], 1.5), power=200, size=2.5)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03], no_stop_cut=True)
