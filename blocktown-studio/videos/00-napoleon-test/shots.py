"""Test clip 00-napoleon-test: first sentence of the 08.12. Napoleon short (Tilsit 1807, the rabbit hunt).

    "Du bist der mächtigste Mann Europas, und dann jagen dich Kaninchen in die Flucht."

Shot 1  Du bist der mächtigste Mann Europas,  fly-in from high above the meadow, diving fast towards Napoleon
        standing proud (hand in the waistcoat) while Berthier and the soldiers salute.
Shot 2  und dann jagen dich Kaninchen          low among the rabbits: dozens hop out of the open cages towards
        Napoleon; on "Kaninchen" his face drops.
Shot 3  in die Flucht.                         fast push-in on his shocked face, then he spins round and runs to
        his carriage, rabbits at his boots (his hat jumps off).
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import tilsit_people as TP
from lib import tilsit1807 as W
from lib.core import key, smooth
from lib.rig import face

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {1: 0.97, 2: 0.8, 3: 0.3}       # preview stills: end of the dive, the swarm, the shocked face
CHECK_OK = {}
LR = C.look_rot
NORTH, SOUTH, EAST, WEST = D(180), 0.0, D(90), D(-90)
NP = W.NAPO_SPOT
GZ = W.GZ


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
    ("Du bist", 0.0),             # 1  fly-in, diving towards Napoleon (>= 1.7 s)
    ("und dann jagen", -0.25),    # 2  the rabbits charge (cut a little before the words)
    ("in die Flucht", -0.2),      # 3  push-in on the shocked face, he runs
]


# ------------------------------------------------------------------------------ helpers
def meadow(m="day"):
    W.mood(m)
    K.only("LOC_tilsit")


def court(n, saluting=True, berthier_face="proud", sold_face="determined"):
    """Berthier and the four soldiers around Napoleon (saluting from the start of the shot)."""
    b = TP.make_berthier(W.BERTHIER_SPOT, LR(W.BERTHIER_SPOT, (0.5, -6.0)), face=berthier_face)
    sold = []
    for k, p in enumerate(W.SOLDIER_SPOTS):
        s = TP.make_soldier(f"Sold{k}", k, p, LR(p, (p[0] * 0.4, -6.0)), face=sold_face, musket=k == 3)
        sold.append(s)
    K.alive([b] + sold, 1, n, seed=11, look=False)
    if saluting:
        for k, s in enumerate(sold[:3]):
            TP.salute(s, 1 + k * 2, hold_to=n)
        b.pose(1, armR=(-40, 0, 20))                                 # Berthier presents his emperor
        b.pose(n, armR=(-44, 0, 22))
    return b, sold


def napoleon(n, face_="proud", pose=True):
    napo = TP.make_napoleon(NP, SOUTH, face=face_)
    K.alive([napo], 1, n, seed=7, look=False)
    if pose:
        TP.hand_in_coat(napo, 1, hold_to=n)
    return napo


# ============================================================================== shots
def s01(x):  # Du bist der mächtigste Mann Europas, — fly-in from high above, diving onto the proud emperor
    meadow()
    n = x.n
    napo = napoleon(n, "proud")
    face(napo, x.fw("Europas", d=0.75), "smirk")
    b, sold = court(n)
    for k in range(10):                                               # rabbits nibbling in front of the cages
        TP.rabbit(f"S1rab{k}", (W.RABBIT_SRC[0] + (k % 5) * 0.9 - 1.8, W.RABBIT_SRC[1] + 3.0 + (k // 5) * 1.1, GZ),
                  D(160 + k * 23), seed=k, face="calm")
    K.cam_path(x, [(1, (5.0, -50.0, 20.0), (0.0, 8.0, 3.0), 24),          # lower start: farmland, not an empty plain
                   (0.55, (2.4, -20.0, 7.5), (0.0, 3.0, 2.0), 22),
                   (n, (0.7, -4.3, 1.85), (0.05, 0.0, 1.5), 26)], ease=False)
    K.fill_light("S1fill", (1.5, -4.0, 2.6), (0.0, 0.0, 1.6), power=220, size=3.0)
    FX.aim_all()


def s02(x):  # und dann jagen dich Kaninchen — low among the rabbits charging at him
    meadow()
    n = x.n
    napo = napoleon(n, "proud")
    f_k = x.fw("Kaninchen", d=0.75)
    face(napo, x.fw("jagen", d=0.4), "neutral")
    face(napo, f_k, "shock")
    napo.pose(f_k - 3, armR=(-30, 0, 24), armL=(10, 0, -3), neck=(-6, 0, 0))
    napo.pose(f_k + 4, armR=(-155, 0, -14), armL=(-155, 0, 14), neck=(10, 0, 0))   # panic: both arms up
    napo.pose(f_k + 9, armR=(-140, 0, -24), armL=(-165, 0, 8), neck=(12, 0, 4))
    napo.pose(f_k + 14, armR=(-165, 0, -8), armL=(-140, 0, 24), neck=(12, 0, -4))
    napo.pose(n, armR=(-150, 0, -16), armL=(-150, 0, 16), neck=(10, 0, 0))
    b, sold = court(n, saluting=False, berthier_face="neutral", sold_face="neutral")
    face(b, f_k + 2, "shock")
    for s in sold[:2]:
        face(s, f_k + 4, "shock")
    TP.swarm("S2a", 26, (-0.5, -6.5, GZ), (4.0, 1.6), NP, 1, n, seed=3,
             stop=0.78, hop_frames=8)
    TP.swarm("S2b", 8, (-6.5, -3.0, GZ), (1.2, 1.5), NP, 1, n, seed=5, stop=0.7, hop_frames=7)     # from the side
    TP.swarm("S2c", 8, (6.0, -4.0, GZ), (1.2, 1.5), NP, 1, n, seed=6, stop=0.7, hop_frames=7)
    TP.swarm("S2d", 6, (0.3, -8.2, GZ), (1.0, 0.4), NP, 1, n, seed=8, stop=0.55, hop_frames=8)       # near the lens
    K.cam_path(x, [(1, (1.4, -9.6, 0.5), (0.0, 0.0, 1.15), 25),
                   (n, (1.0, -6.6, 0.7), (0.0, 0.0, 1.3), 26)])
    K.handheld(bpy.data.objects.get("Cam_target"), n, amp=0.02)
    K.fill_light("S2fill", (2.0, -5.0, 2.4), (0.0, 0.0, 1.6), power=220, size=3.0)
    FX.aim_all()


def s03(x):  # in die Flucht. — fast push-in on the shocked face, he spins round and runs to the carriage
    meadow()
    n = x.n
    napo = napoleon(n, "scared", pose=False)
    napo.pose(1, armR=(-150, 0, -16), armL=(-150, 0, 16), neck=(10, 0, 0))     # same panic arms as shot 2
    f_turn, f_run = x.f(0.4), x.f(0.55)
    face(napo, f_turn, "shock")
    door = W.CARRIAGE_DOOR
    rz_run = LR(NP, door)
    K.turn(napo, f_turn, f_run, SOUTH, rz_run, loc=NP)
    run_to = (NP[0] + (door[0] - NP[0]) * 0.45, NP[1] + (door[1] - NP[1]) * 0.45, GZ)
    K.run(napo, f_run, n, NP, run_to, step=5)
    hat = getattr(napo, "hat", None)
    if hat is not None:                                               # the bicorne jumps off his head
        S = napo.s
        key(hat, f_turn, loc=(0, 0.01 * S, 0.5 * S), rot=(0, 0, 0))
        key(hat, f_turn + 6, loc=(0, 0.2 * S, 0.95 * S), rot=(D(-25), D(30), D(-20)))
        key(hat, n + 20, loc=(0, 0.9 * S, 0.7 * S), rot=(D(-60), D(70), D(-50)))
        smooth(hat)
    TP.swarm("S3a", 12, (NP[0], NP[1] - 1.6, GZ), (1.6, 0.6), NP, 1, f_run, seed=12, stop=0.55, hop_frames=7)
    TP.swarm("S3b", 8, (NP[0] - 0.8, NP[1] - 1.2, GZ), (1.0, 0.5), run_to, f_run, n, seed=13, stop=0.8,
             hop_frames=6)
    b = TP.make_berthier(W.BERTHIER_SPOT, LR(W.BERTHIER_SPOT, NP), face="shock")
    K.alive([b], 1, n, seed=4, look=False)
    K.cam_path(x, [(1, (0.55, -4.6, 1.8), (0.0, 0.0, 1.72), 30),          # pulled back: hat stays in frame
                   (f_turn, (0.3, -3.2, 1.78), (0.0, 0.0, 1.74), 32),
                   (n, (1.3, -3.8, 1.6), (2.4, 1.2, 1.3), 28)], ease=False)
    K.fill_light("S3fill", (0.8, -2.6, 2.2), (0.0, 0.0, 1.6), power=180, size=2.5)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03], no_stop_cut=True)
