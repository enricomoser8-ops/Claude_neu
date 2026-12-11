"""04-blitz: "Siebenmal vom Blitz getroffen" (ranger Roy Sullivan, Shenandoah National Park, 1942-1977). World:
tools/blender/lib/blitz_ranger.py, characters: tools/blender/lib/blitz_people.py, textures:
tools/textures/make_textures_blitz.py.

Shot list (timing from the real voice, timing.json 47.2 s):
 1  Du wirst siebenmal vom Blitz        storm: fly-in up the trail into the lookout clearing onto Roy on his rock,
    getroffen                           the bolt hits him on "Blitz", his hat flies off
 2  und überlebst jedes Mal.            Roy, sooty, hair on end, dazed, then a sooty grin + thumbs up; the counter
                                        ticks 1..7 with little flashes
 3  Genau das passiert Roy Sullivan.    sunny: Roy walks up to the park sign "SHENANDOAH NATIONAL PARK", tips hat
 4  Er ist Ranger in Amerika,           close at the ranger station: he straightens his hat, the badge sparkles
 5  also Aufseher in einem              overlook: Roy explains the valley to a family, a kid at the coin viewer
    Nationalpark,
 6  einem riesigen Wald in den Bergen.  drone rising over the valley: the road, the endless forest, the lookout
                                        tower, the blue ridges; Roy's green truck drives along the road
 7  Zum ersten Mal trifft ihn           storm: Roy in the tower cabin scans the sky, worried (far lightning)
 8  der Blitz 1942,                     the bolt strikes the tower, "1942!", smoke on the roof
 9  oben in einem Aussichtsturm         inside the cabin: Roy jolts, sparks, his hat flies off
10  ohne Blitzableiter. Er überlebt.    at the foot of the tower (smoking roof, no rod): sooty Roy, thumbs up, "1"
11  Dann trifft es ihn im Auto.         rain: tracking beside the driving truck, the bolt hits the cab, "2"
12  Dann in seinem eigenen Garten.      his yard: laundry, the dog; the bolt hits him, hat hops, "3"
13  Dann in der Ranger-Station,         the bolt hits the station's radio mast, a colleague jumps and panics
14  und seine Haare fangen Feuer.       inside: Roy at the radio jolts, his hair catches fire, "4"
15  Er löscht sie mit seiner Jacke.     he beats the flame out with his jacket: smoke, grimace, sooty grin
16  Aber es wird noch seltsamer.        by the truck: Roy scratches his chin and eyes the sky, suspicious
17  Einmal sieht er eine Gewitterwolke  a thunder cloud WITH A FACE drifts in behind him; he looks round: shock
18  und fährt schnell davon. Er sagt    tracking beside the truck racing off, the cloud right behind, speed lines
19  später, die Wolke sei ihm gefolgt.  wider: the cloud chases the truck along the mountain road
20  Und sie erwischt ihn wieder.        Roy got out, shakes his fist at the cloud: it grins and strikes, "5"
21  Danach haben manche Leute Angst,    overlook: Roy waves hello, visitors back away from him
22  bei Gewitter neben ihm zu stehen.   rain: two visitors with umbrellas shuffle off, Roy alone, shrugs
23  Den siebten Blitz                   sunny pond: Roy fishing on his rock, a small grinning cloud drifts in
24  bekommt er beim Angeln ab.          the strike at the pond: splash, a fish jumps out, counter 6 -> 7
25  Heute steht er im Guinness-Buch     museum: proud Roy next to the big record book ("BUCH DER REKORDE")
    der Rekorde,
26  und zwei seiner Ranger-Hüte         the glass case with the two hats, an old visitor leans in
27  liegen im Museum.                   a kid points at the burn hole
28  Folge uns, um schlauer zu werden,   back on his rock in the sun: Roy waves, a tiny cloud above him
29  und schreib in die Kommentare:      a visitor walks up, sees the little cloud, hesitates
30  Würdest du dich neben ihn stellen?  Roy pats the rock next to him, the visitor leans away, sweating
Nobody is ever hurt: a strike is a white flash, soot, hair on end and a dazed grin. No flags, no logos.
"""
import math
import os
import random

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import blitz_people as BP
from lib import props as PR
from lib import blitz_ranger as W
from lib.core import key, smooth, linear, box, empty, mat, key_visible
from lib.rig import hold
from lib.tex import decal

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
# still frames (render_shot --still): never on a flash (a strike is a 4-frame pop from its frame), shortly after it
STILL_AT = {1: 0.95, 2: 0.8, 7: 0.75, 8: 0.35, 10: 0.8, 11: 0.75, 12: 0.85, 14: 0.8, 15: 0.4, 17: 0.75, 18: 0.6,
            20: 0.75, 24: 0.7, 26: 0.6, 30: 0.6}
# wanted alerts only: the bolt itself may cross the frame / a face for its 4 frames (strike shots). The white flash
# plane is transparent for the check (no LENS/BIG alert) and no mid-shot thumbnail falls on a flash (no BURNT).
BOLT_OK = ["BLOCKED:*bolt*", "BIG:*bolt*"]
CHECK_OK = {1: BOLT_OK + ["NO_FACE"],       # fly-in: Roy is far away (no readable face) for the first half
            6: ["NO_FACE"],                 # drone over the valley
            8: BOLT_OK + ["NO_FACE"],       # the tower from below: Roy is a small figure in the cabin
            11: BOLT_OK, 12: BOLT_OK, 13: BOLT_OK, 20: BOLT_OK, 24: BOLT_OK}
LR = C.look_rot
NORTH, SOUTH, EAST, WEST = D(180), 0.0, D(90), D(-90)
GZ = W.GZ
TRUCK = "rs_truck"
CZ = W.CABIN_Z
HOOK = W.HOOK_SPOT
# props near the sets that can stand in the lens path (name, x, y, radius): hidden per shot when they do
EXTRA = [("rs_ov_car0", -39.0, -5.6, 1.6), ("rs_ov_car1", -33.5, -5.6, 1.8), ("rs_ov_car2", -27.5, -5.6, 1.6),
         ("rs_ov_car3", -22.0, -5.6, 1.7), ("rs_ov_board", -36.5, -9.4, 1.0), ("rs_ov_viewer", -26.0, -9.5, 0.4),
         ("rs_ov_bench0", -40.0, -8.7, 1.0), ("rs_ov_bench1", -20.5, -8.7, 1.0), ("rs_lsign", 8.2, 58.5, 0.8),
         ("rs_fsign", 79.5, 62.1, 0.8), ("rs_mailbox", -54.6, 9.6, 0.4), ("rs_birdbath", -55.2, 18.0, 0.5),
         ("rs_doghouse", -71.5, 23.0, 0.8), ("rs_sboard", 36.6, 14.3, 1.1), ("rs_rowboat", 57.8, 50.0, 1.6)]


def POST_ENGINE(sc, quality):
    """Render settings of this video (same as 02-emu, which rendered fine on the PC)."""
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
    ("Du wirst siebenmal", 0.0),               # 1  fly-in, strike on "Blitz"
    ("und überlebst", -0.05),                  # 2  sooty thumbs up, counter 1..7
    ("Genau das", 0.2),                        # 3  park sign
    ("Er ist Ranger", 0.25),                   # 4  hat and badge
    ("Aufseher in", 0.2),                      # 5  overlook, family
    ("einem riesigen", 0.1),                   # 6  drone over the forest
    ("Zum ersten", 0.15),                      # 7  in the tower cabin
    ("Blitz neunzehnhundertzweiundvierzig", 0.2),   # 8  the tower is struck
    ("oben in einem", 0.15),                   # 9  inside: jolt, hat off
    ("ohne", 0.2),                             # 10 no rod, "1"
    ("Dann trifft es", 0.3),                   # 11 truck struck, "2"
    ("Dann in seinem", 0.25),                  # 12 garden, "3"
    ("Dann in der", 0.05),                     # 13 station mast
    ("und seine Haare", 0.2),                  # 14 hair on fire, "4"
    ("Er löscht", 0.2),                        # 15 jacket
    ("Aber es wird", 0.2),                     # 16 suspicious
    ("sieht er", 0.0),                         # 17 the cloud with a face
    ("fährt schnell", 0.1),                    # 18 racing off
    ("später", 0.25),                          # 19 the cloud follows
    ("Und sie", -0.3),                         # 20 struck again, "5"
    ("Danach haben", 0.2),                     # 21 people back away
    ("bei Gewitter", 0.2),                     # 22 umbrella crowd
    ("Den siebten", -0.25),                    # 23 fishing
    ("bekommt er", 0.36),                      # 24 strike at the pond, "7"
    ("Heute steht", 0.3),                      # 25 record book
    ("und zwei", -0.2),                        # 26 glass case
    ("liegen im", 0.0),                        # 27 burn hole
    ("Folge uns", 0.3),                        # 28 Roy waves
    ("schreib in", 0.2),                       # 29 visitor hesitates
    ("dich neben", 0.1),                       # 30 pats the rock
]


# ------------------------------------------------------------------------------ helpers
def outdoor(m="day", truck=True):
    W.mood(m)
    K.only("LOC_park")
    if not truck:
        K.hide(TRUCK)


def indoor(loc, m):
    W.mood(m)
    K.only(loc)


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
    return LR(src[:2], dst[:2]) + D(deg)


def clear(keys, target, extra=True):
    """Hides the single trees (and props) standing between the camera positions and the subject."""
    return W.hide_blockers([k[1] for k in keys], target, extra=EXTRA if extra else ())


def head(ch, top=True):
    """World point on top of the character's head (hat) at its build position: where a bolt hits."""
    r = ch.root.location
    z = (0.72 + 0.74 + (1.04 if getattr(ch, "hat", None) is not None and top else 0.58)) * ch.s
    return (r[0], r[1], r[2] + z)


def badge_pos(ch):
    r = ch.root.location
    rz = ch.root.rotation_euler[2]
    S = ch.s
    lx, ly = 0.17 * S, -0.21 * S
    return (r[0] + lx * math.cos(rz) - ly * math.sin(rz), r[1] + lx * math.sin(rz) + ly * math.cos(rz),
            r[2] + 1.34 * S)


def on_truck(ch, seat="driver"):
    """Puts a character in the truck cab (sitting, facing forward)."""
    ch.root.parent = bpy.data.objects.get(f"{TRUCK}_body")
    ch.root.location = W.TRUCK_SEATS[seat]
    ch.root.rotation_euler = (0, 0, 0)
    return ch


def roy_driving(n, face="neutral", seed=3, changes=()):
    """Roy at the wheel of the park truck (hat on, both hands on the wheel), seated the whole shot."""
    roy = BP.make_roy((0, 0, 0), 0.0, face=face)
    on_truck(roy, "driver")
    BP.act(roy, 1, n, seed=seed, look=False, changes=changes)
    K.sit(roy, 1, seat_h=0.22)
    BP.seated(roy, 1, n + 30, 0.22)
    roy.pose(1, armL=(-68, 0, -10), armR=(-68, 0, 10))
    return roy


def truck_x(f, f0, f1, x0, x1):
    return x0 + (x1 - x0) * (f - f0) / max(1, f1 - f0)


def storm_sky(center, seed=1, n=5, z=30.0, spread=40.0, rain=True, count=1800):
    """Dark clouds above a set + rain around it."""
    r = random.Random(seed)
    for k in range(n):
        W.storm_cloud(f"stormc{seed}_{k}", (center[0] + r.uniform(-spread, spread),
                                             center[1] + r.uniform(-spread * 0.3, spread),
                                             z + r.uniform(-4, 6)), s=r.uniform(2.0, 3.2), seed=seed * 10 + k)
    if rain:
        W.rain(center, size=34.0, count=count)


def far_bolt(name, cam_, loc, f, seed=5):
    """A distant strike (just the bolt and the whole sky lighting up)."""
    W.bolt(name, (loc[0] + 4, loc[1] + 8, 70.0), (loc[0], loc[1], loc[2]), f, seed=seed, width=0.6, light=False)
    W.sky_flash(f, k=1.7)
    W.flash(cam_, f, peak=0.2, dur=3)


def mini_counter_flashes(cam_, frames):
    for f in frames:
        W.flash(cam_, f, peak=0.12, dur=3)                          # a soft tick, not a strobe


# ============================================================================== shots
def s01(x):  # Du wirst siebenmal vom Blitz getroffen — fly-in up the trail onto Roy, the bolt hits him
    outdoor("storm")
    n = x.n
    fb = x.fw("Blitz", d=0.62)
    ce = (4.95, 63.7, 2.9)
    roy = BP.make_roy(HOOK, toward(HOOK, ce, 6), face="neutral")
    BP.act(roy, 1, fb - 2, seed=2, changes=[(fb - 16, "worried")])
    roy.pose(fb - 16, neck=(-24, 0, 8))                               # looks up at the black sky
    roy.pose(fb - 4, neck=(-28, 0, -6))
    hit = head(roy)
    BP.zap(roy, fb, hat_hop=False, then="sootshock", dur=12)
    BP.hat_off(roy, fb + 1, (6.0, 70.25, 0.43), spin=0.5, arc=0.6, dur=16)
    BP.dazed(roy, fb + 15, n, stars=True)
    storm_sky((6.0, 76.0), seed=1, z=30.0)
    cl = W.storm_cloud("S1cloud", (7.0, 78.0, 27.0), s=3.0, seed=4)
    W.cloud_rumble(cl, [6, 18, fb - 3])
    keys = [(1, (6.0, 36.0, 16.0), (5.0, 70.0, 3.0), 20),          # drone fly-in (about 25 m/s, no whip)
            (0.42, (5.3, 55.0, 5.4), (4.6, 69.5, 2.4), 22),
            (fb - 3, (4.9, 63.4, 2.95), (4.4, 69.5, 2.1), 24),
            (n, ce, (4.4, 69.5, 2.1), 24)]
    clear(keys, HOOK)
    c, t = cam(x, keys, hh=0)
    W.strike("S1bolt", c, hit, fb, top=(6.5, 76.0, 27.0), seed=3, shake=0.045)
    W.soot_puff("S1soot", (hit[0], hit[1], hit[2] - 0.4), fb + 4, n=6)
    fill("S1fill", (5.6, 65.6, 3.6), (4.4, 69.5, 2.4), power=320)
    FX.aim_all()


def s02(x):  # und überlebst jedes Mal. — sooty Roy, thumbs up, the counter ticks 1..7
    outdoor("storm")
    n = x.n
    c0 = (4.55, 66.3, 2.75)
    roy = BP.make_roy(HOOK, toward(HOOK, c0, 4), face="dazed", hat=False)
    key_visible(roy.zaphair, 0, True)
    hat = W.campaign_hat_geo("S2hat", roy.s)                         # the hat lies on the rock next to him
    hat.location = (6.0, 70.25, 0.43)
    hat.rotation_euler = (D(4), D(-6), D(40))
    fu = x.fw("jedes", d=0.5)                                          # grin + thumbs up on "jedes Mal"
    BP.act(roy, 1, n, seed=3, look=False, changes=[(fu - 2, "sootgrin")], blink=False)
    BP.dazed(roy, 1, fu - 4, stars=True, amp=0.8)
    key(roy.hips, fu - 4, rot=(0, 0, 0))
    BP.thumbs_up(roy, fu, side="R", hold_to=n)
    roy.pose(fu, neck=(-4, 0, 6))
    steps = [(1, 1)] + [(3 + k * 5, v) for k, v in enumerate(range(2, 8))]
    FX.counter_seq(roy, steps, height=2.65, grow=[(31, 1.0), (34, 1.35), (38, 1.1)])
    W.rain((6.0, 70.0), size=26.0, count=1200)
    storm_sky((6.0, 76.0), seed=2, z=32.0, rain=False)
    keys = [(1, c0, (4.4, 69.5, 2.25), 28), (n, (4.6, 66.8, 2.8), (4.4, 69.5, 2.3), 28)]
    clear(keys, HOOK)
    c, t = cam(x, keys)
    mini_counter_flashes(c, [s[0] for s in steps[1:]])
    for k, (f, v) in enumerate(steps[1:]):
        FX.sparkles((HOOK[0], HOOK[1], HOOK[2] + 2.9), f, n=6, spread=0.4, color="#E8FAFF", seed=k, dur=8,
                    size=0.04)
    FX.sparkles((HOOK[0], HOOK[1] - 0.3, HOOK[2] + 1.4), fu + 2, n=8, spread=0.3, seed=9)
    fill("S2fill", (5.2, 66.8, 3.2), (4.4, 69.5, 2.4), power=300)
    FX.aim_all()


def s03(x):  # Genau das passiert Roy Sullivan. — Roy walks up to the park sign and tips his hat
    outdoor("day")
    n = x.n
    sp = (-5.3, 4.6, GZ)
    c0, c1 = (-6.9, -1.6, 1.8), (-6.7, -1.0, 1.9)
    p0 = (-4.1, 5.2, GZ)                                              # in frame from frame 1, 3/4 front
    roy = BP.make_roy(p0, 0.0, face="smile")
    fw_ = x.f(0.45)
    BP.act(roy, fw_, n, seed=4, changes=[(fw_ + 4, "proud")])
    roy.walk(1, fw_, p0, sp, step_frames=9)
    K.turn(roy, fw_, fw_ + 8, LR(p0[:2], sp[:2]), toward(sp, c1, 12), loc=sp)
    BP.tip_hat(roy, max(x.fw("Roy", d=0.6, off=0.1), fw_ + 6), side="R")
    keys = [(1, c0, (-6.75, 6.0, 1.4), 20), (n, c1, (-6.7, 6.0, 1.42), 20)]
    clear(keys, (-6.5, 6.6))
    clear(keys, p0)
    cam(x, keys)
    fill("S3fill", (-5.8, 1.0, 2.6), (-5.0, 6.2, 1.7), power=180)
    FX.aim_all()


def s04(x):  # Er ist Ranger in Amerika, — at the station: he straightens his hat, the badge sparkles
    outdoor("day")
    n = x.n
    p = (25.6, 13.0, GZ)
    c0 = (25.2, 9.6, 1.95)
    roy = BP.make_roy(p, toward(p, c0, -14), face="proud")
    BP.act(roy, 1, n, seed=6, changes=[(x.f(0.55), "smile")])
    f1 = 4
    roy.pose(f1, armL=(-150, 0, -26), armR=(-150, 0, 26), neck=(-4, 0, 0))    # both hands on the brim
    roy.pose(f1 + 8, armL=(-152, 0, -24), armR=(-152, 0, 24), neck=(-2, 0, 4))
    key(roy.hat, f1 + 2, loc=roy.hat_home[0], rot=(D(-8), 0, D(-6)))
    key(roy.hat, f1 + 9, loc=roy.hat_home[0], rot=roy.hat_home[1])
    fb = x.f(0.52)
    roy.pose(fb - 6, armL=(-20, 0, 4), armR=(-20, 0, -4))
    roy.pose(fb, armL=(-58, 0, -38), neck=(10, 0, 8))                  # taps the badge, looks down at it
    roy.pose(fb + 8, armL=(-20, 0, 4), neck=(-4, 0, -4))
    FX.sparkles(badge_pos(roy), fb + 3, n=10, spread=0.22, color="#FFF2B0", seed=4, dur=16, size=0.05)
    K.nod(roy, fb + 14, n=1, amp=8)
    keys = [(1, c0, (25.5, 13.2, 1.55), 30), (n, (25.3, 10.2, 1.98), (25.5, 13.2, 1.58), 30)]
    clear(keys, p)
    cam(x, keys)
    fill("S4fill", (24.4, 10.4, 2.6), (25.6, 13.0, 1.8), power=180)
    FX.aim_all()


def s05(x):  # also Aufseher in einem Nationalpark, — overlook: Roy explains the valley to a family
    outdoor("day")
    n = x.n
    c0 = (-26.8, -3.4, 1.9)
    rp = (-27.6, -8.7, GZ)
    roy = BP.make_roy(rp, toward(rp, c0, -18), face="talk")
    BP.act(roy, 1, n, seed=7)
    K.talk(roy, 2, n, faces=("talk", "smile"), every=8)
    roy.pose(3, armL=(-62, 0, 48))                                    # open hand towards the valley
    roy.pose(x.f(0.5), armL=(-70, 0, 56))
    roy.pose(n, armL=(-66, 0, 52))
    kid = BP.make_visitor("S5kid", 2, (-26.0, -8.75, GZ), SOUTH, face="excited")
    BP.act(kid, 1, n, seed=8, look=False)
    kid.pose(1, armL=(-95, 0, -20), armR=(-95, 0, 20), neck=(4, 0, 0))   # hands on the coin viewer
    mom = BP.make_visitor("S5mom", 1, (-26.8, -9.7, GZ), toward((-26.8, -9.7), c0, 25), face="smile")
    BP.act(mom, 1, n, seed=9, changes=[(x.f(0.6), "laugh")])
    keys = [(1, c0, (-26.9, -8.6, 1.35), 26), (n, (-26.9, -3.9, 1.85), (-26.9, -8.6, 1.38), 26)]
    clear(keys, rp)
    clear(keys, (-26.0, -8.75))
    cam(x, keys)
    fill("S5fill", (-26.2, -4.8, 2.6), (-27.2, -8.6, 1.6), power=320)
    FX.aim_all()


def s06(x):  # einem riesigen Wald in den Bergen. — drone rising over the valley: forest, tower, ridges, truck
    outdoor("day")
    n = x.n
    roy = roy_driving(n, face="smile", seed=11)
    W.truck_drive(1, n, (14.0, 1.75, 0.0), (-8.0, 1.75, 0.0), bounce=0.01, seed=2)
    PR.bird_flock("S6birds", (-10.0, -20.0, 18.0), None, n=5, seed=6, speed=(0.12, 0.05), f_end=n + 30)
    keys = [(1, (-2.0, -60.0, 4.0), (4.0, 40.0, 8.0), 24),
            (n, (0.0, -44.0, 16.0), (4.0, 50.0, 6.0), 24)]
    cam(x, keys, hh=0.01)
    FX.aim_all()


def s07(x):  # Zum ersten Mal trifft ihn — storm: Roy in the tower cabin scans the sky, worried
    outdoor("storm")
    n = x.n
    rp = (6.0, 81.2, CZ)
    roy = BP.make_roy(rp, SOUTH, face="neutral")
    fbt = x.fw("trifft", d=0.42)                                      # the far bolt (thunder sfx on "trifft")
    BP.act(roy, 1, n, seed=12, changes=[(fbt + 1, "worried")])
    roy.pose(2, armR=(-148, 0, 38), neck=(-6, 0, 12))                 # shading the eyes, scanning
    roy.pose(min(x.f(0.3), fbt - 4), armR=(-150, 0, 36), neck=(-8, 0, -14))
    roy.pose(fbt + 2, armR=(-20, 0, -4), neck=(-22, 0, 0))            # the rumble: looks up
    roy.pose(n, neck=(-24, 0, 6))
    storm_sky((6.0, 100.0), seed=7, z=34.0)
    keys = [(1, (6.05, 78.5, 11.95), (6.0, 81.2, 11.55), 28), (n, (6.0, 78.9, 11.9), (6.0, 81.2, 11.58), 28)]
    c, t = cam(x, keys)
    far_bolt("S7far", c, (-26.0, 190.0, 0.0), fbt, seed=8)
    fill("S7fill", (6.6, 78.2, 12.6), (6.0, 81.2, 11.9), power=260)
    FX.aim_all()


def s08(x):  # der Blitz 1942, — the bolt strikes the lookout tower, "1942!", smoke on the roof
    outdoor("storm")
    n = x.n
    fb = x.f(0.18)
    rp = (6.0, 80.9, CZ)
    roy = BP.make_roy(rp, SOUTH, face="worried")
    BP.act(roy, 1, fb - 1, seed=13)
    BP.zap(roy, fb + 1, hat_hop=False, hair=False, then="sootshock", dur=14)
    storm_sky((6.0, 90.0), seed=8, z=36.0)
    keys = [(1, (10.0, 66.0, 1.7), (6.4, 80.5, 8.5), 20), (n, (9.6, 66.8, 2.0), (6.3, 80.5, 8.8), 20)]
    clear(keys, (6.0, 80.0))
    c, t = cam(x, keys)
    top = W.TOWER_TOP
    W.strike("S8bolt", c, top, fb, top=(9.0, 90.0, 48.0), seed=5, width=0.2, wave=False, shake=0.05)
    FX.shockwave((top[0], top[1], top[2] - 0.6), fb, dur=12, r_max=5.0, color="#CFF4FF")
    FX.sparkles((top[0], top[1], top[2]), fb, n=20, spread=1.6, color="#E8FAFF", seed=3, dur=16, size=0.1)
    W.soot_puff("S8smoke", top, fb + 5, n=10, col="#4A4A50", size=0.45, rise=4.0, seed=2)
    FX.say(None, "1942!", fb + 6, anchor=(2.6, 79.0, 15.6), size=1.5, hold=30, tilt=-6, col="#E8302E")
    fill("S8fill", (8.6, 70.0, 6.0), (6.0, 80.5, 11.0), power=400)
    FX.aim_all()


def s09(x):  # oben in einem Aussichtsturm — inside the cabin: Roy jolts, sparks, the hat flies off
    outdoor("storm")
    n = x.n
    rp = (6.0, 81.2, CZ)
    roy = BP.make_roy(rp, SOUTH, face="sootshock")
    BP.act(roy, 1, n, seed=14, look=False, blink=False)
    BP.zap(roy, 3, hop=0.16, hat_hop=False, then="sootshock", dur=16)
    BP.hat_off(roy, 4, (7.3, 82.5, CZ + 0.02), spin=0.4, arc=0.1, dur=14)
    BP.dazed(roy, 22, n, stars=False, amp=0.7)
    storm_sky((6.0, 100.0), seed=9, z=34.0)
    keys = [(1, (6.0, 78.6, 12.0), (6.0, 81.2, 11.6), 28), (n, (6.0, 79.1, 11.95), (6.0, 81.2, 11.62), 28)]
    c, t = cam(x, keys)
    W.flash(c, 3, peak=0.4, dur=4)
    W.sky_flash(3)
    FX.sparkles((6.0, 82.4, CZ + 1.15), 3, n=16, spread=0.5, color="#E8FAFF", seed=5, dur=14, size=0.05)
    FX.sparkles((6.0, 81.2, CZ + 1.6), 5, n=12, spread=0.7, color="#FFF6C8", seed=6, dur=14, size=0.05)
    K.shake(t, 3, 12, amp=0.03, freq=10)
    W.soot_puff("S9soot", (6.0, 81.2, CZ + 2.2), 8, n=6)
    fill("S9fill", (6.5, 78.4, 12.6), (6.0, 81.2, 11.9), power=260)
    FX.aim_all()


def s10(x):  # ohne Blitzableiter. Er überlebt. — foot of the tower, smoking roof, no rod: thumbs up, "1"
    outdoor("storm")
    n = x.n
    rp = (6.4, 76.6, GZ)
    c0 = (7.8, 73.0, 0.75)
    roy = BP.make_roy(rp, toward(rp, c0, 8), face="dazed", hat=False)
    key_visible(roy.zaphair, 0, True)
    fu = x.fw("überlebt", d=0.6)
    BP.act(roy, 1, n, seed=15, look=False, blink=False, changes=[(fu, "sootgrin")])
    BP.dazed(roy, 1, fu - 3, stars=True, amp=0.9)
    key(roy.hips, fu - 3, rot=(0, 0, 0))
    BP.thumbs_up(roy, fu, side="R", hold_to=n)
    FX.counter(roy, 1, f_pop=fu + 4, height=2.5)
    top = W.TOWER_TOP
    for k, f in enumerate((1, 12, 24, 36)):
        W.soot_puff(f"S10smoke{k}_", top, f, n=6, col="#55555C", size=0.4, rise=3.5, seed=k)
    W.rain((6.0, 76.0), size=24.0, count=1000)
    storm_sky((6.0, 90.0), seed=10, z=36.0, rain=False)
    dx, dy = rp[0] - c0[0], rp[1] - c0[1]
    L = math.hypot(dx, dy)
    tg = (c0[0] + dx / L * 4.0, c0[1] + dy / L * 4.0, c0[2] + 4.0 * math.tan(D(12)))
    keys = [(1, c0, tg, 18), (n, (7.7, 73.3, 0.8), (tg[0], tg[1], tg[2] - 0.1), 18)]
    clear(keys, rp)
    cam(x, keys)
    fill("S10fill", (7.8, 74.2, 2.2), (6.4, 76.6, 1.8), power=300)
    FX.aim_all()


def s11(x):  # Dann trifft es ihn im Auto. — rain: tracking beside the truck, the bolt hits the cab, "2"
    outdoor("storm")
    n = x.n
    x0, x1 = 84.0, 72.0
    roy = roy_driving(n, face="neutral", seed=16)
    roy.pose(1, neck=(0, 0, 32))                                       # he glances to his left, towards us
    W.truck_drive(1, n, (x0, 1.75, 0.0), (x1, 1.75, 0.0), bounce=0.012, seed=3)
    fs = x.fw("Auto", d=0.55)
    BP.zap(roy, fs, hat_hop=False, hair=False, seat=0.22, then="dazed", dur=12, arms="out")   # side view
    roy.pose(fs + 16, armL=(-68, 0, -10), armR=(-68, 0, 10), neck=(0, 0, 38))
    roy.set_face(fs + 20, "sootgrin")
    FX.counter(roy, 2, f_pop=fs + 12, height=2.4)
    W.rain(((x0 + x1) / 2, 0.0), size=40.0, count=2200)
    storm_sky(((x0 + x1) / 2, 30.0), seed=11, z=34.0, rain=False)
    keys = [(1, (x0 - 1.5, -1.7, 2.12), (x0 + 0.15, 1.45, 1.78), 26), (n, (x1 - 1.5, -1.7, 2.12), (x1 + 0.15, 1.45, 1.78), 26)]   # ahead of the cab: his face, not his profile
    c, t = cam(x, keys, ease=False, hh=0.02)
    xs = truck_x(fs, 1, n, x0, x1)
    W.strike("S11bolt", c, (xs, 1.75, 3.15), fs, top=(xs + 3.0, 8.0, 38.0), seed=6, shake=0.045)
    W.soot_puff("S11soot", (xs, 1.75, 3.2), fs + 3, n=6)
    fill("S11fill", ((x0 + x1) / 2, -2.0, 2.8), ((x0 + x1) / 2, 1.3, 2.0), power=260)
    FX.aim_all()


def s12(x):  # Dann in seinem eigenen Garten. — the yard, laundry, the dog: the bolt hits him, "3"
    outdoor("storm")
    n = x.n
    rp = (-62.0, 14.3, GZ)
    c0 = (-61.2, 9.6, 1.95)
    roy = BP.make_roy(rp, toward(rp, c0, -8), face="smile")
    fs = x.fw("Garten", d=0.5)
    BP.act(roy, 1, fs - 2, seed=17, changes=[(fs - 12, "suspicious")])
    roy.pose(2, armR=(-40, 0, -6))
    roy.pose(fs - 12, armR=(-10, 0, -4), neck=(-20, 0, 6))
    hit = head(roy)
    BP.zap(roy, fs, then="dazed", dur=12)
    BP.dazed(roy, fs + 15, n, stars=True)
    FX.counter(roy, 3, f_pop=fs + 12, height=2.65)
    W.laundry_flap(1, fs, amp=0.12, every=7, seed=2)
    W.laundry_flap(fs, n, amp=0.3, every=4, seed=3)
    dg = PR.dog("S12dog", (-63.6, 13.4, GZ), toward((-63.6, 13.4), c0, 20), None, col="#C8964E")
    key(dg, 1, loc=(-63.6, 13.4, GZ))                                 # the dog jumps once at the bang
    key(dg, fs + 1, loc=(-63.6, 13.4, GZ))
    key(dg, fs + 5, loc=(-63.6, 13.4, GZ + 0.22))
    key(dg, fs + 10, loc=(-63.6, 13.4, GZ))
    cl = W.storm_cloud("S12cloud", (-60.0, 24.0, 18.0), s=2.2, seed=12)
    storm_sky((-62.0, 20.0), seed=12, z=32.0, rain=False)
    W.rain((-62.0, 16.0), size=26.0, count=900)
    keys = [(1, c0, (-62.0, 14.4, 1.5), 26), (n, (-61.5, 10.3, 2.0), (-62.0, 14.4, 1.52), 26)]
    clear(keys, rp)
    c, t = cam(x, keys)
    W.strike("S12bolt", c, hit, fs, top=(-60.5, 23.0, 16.0), seed=7, shake=0.04)
    W.cloud_rumble(cl, [fs - 10, fs])
    W.soot_puff("S12soot", hit, fs + 4, n=6)
    fill("S12fill", (-61.0, 10.8, 3.0), (-62.0, 14.3, 1.8), power=300)
    FX.aim_all()


def s13(x):  # Dann in der Ranger-Station, — the bolt hits the radio mast, a colleague jumps and panics
    outdoor("storm")
    n = x.n
    gp = (24.0, 10.2, GZ)
    c0 = (23.4, 6.4, 1.2)
    col = BP.make_ranger("S13rng", 0, gp, toward(gp, c0, 10), face="neutral")
    fs = x.f(0.3)
    BP.act(col, 1, fs - 1, seed=18)
    umb = BP.umbrella("S13umb", col="#2E4A8A")
    BP.umbrella_up(col, umb, 1, fs, side="L", arm=-60)
    key(col.hips, fs, loc=(0, 0, 0.72 * col.s))                       # the startled jump
    key(col.hips, fs + 4, loc=(0, 0, 0.72 * col.s + 0.14))
    key(col.hips, fs + 9, loc=(0, 0, 0.72 * col.s - 0.02))
    key(col.hips, fs + 13, loc=(0, 0, 0.72 * col.s))
    hk = col.hat_home
    key(col.hat, fs, loc=hk[0], rot=hk[1])
    key(col.hat, fs + 4, loc=(hk[0][0], hk[0][1], hk[0][2] + 0.1), rot=(D(6), 0, D(8)))
    key(col.hat, fs + 9, loc=hk[0], rot=hk[1])
    key_visible(umb, fs + 2, False)                                   # he drops the umbrella ...
    um2 = BP.umbrella("S13umb2", col="#2E4A8A")
    fwd = (math.sin(col.root.rotation_euler[2]), -math.cos(col.root.rotation_euler[2]))
    a0 = (gp[0] + fwd[0] * 0.7 + 0.3, gp[1] + fwd[1] * 0.7, 1.05)
    a1 = (gp[0] + 1.3, gp[1] - 0.4, 0.12)
    K.fly(um2, fs + 2, fs + 14, a0, a1, arc=0.2)                      # it drops (no throw up)
    key(um2, fs + 2, rot=(0, 0, 0))
    key(um2, fs + 14, rot=(D(84), 0, D(50)))                          # ... it lands on its side
    BP.panic(col, fs + 9, n, every=6, seed=2)
    col.set_face(fs, "shock")
    col.set_face(fs + 9, "scared")
    FX.sweat(col, fs + 10, n)
    storm_sky((28.0, 30.0), seed=13, z=34.0)
    keys = [(1, c0, (24.4, 13.0, 1.75), 24), (n, (23.5, 6.9, 1.25), (24.4, 13.0, 1.78), 24)]
    clear(keys, gp)
    c, t = cam(x, keys)
    mast = (26.5, 22.0, 10.1)
    W.strike("S13bolt", c, mast, fs, top=(29.0, 30.0, 45.0), seed=8, width=0.16, shake=0.04, wave=False)
    FX.sparkles(mast, fs, n=18, spread=1.2, color="#E8FAFF", seed=8, dur=16, size=0.08)
    W.soot_puff("S13smoke", mast, fs + 4, n=8, size=0.3, rise=2.5)
    fill("S13fill", (23.0, 7.4, 2.6), (24.0, 10.2, 1.8), power=320)
    FX.aim_all()


def s14(x):  # und seine Haare fangen Feuer. — inside: Roy at the radio jolts, his hair catches fire, "4"
    indoor("LOC_station", "station")
    n = x.n
    ox, oy, _ = W.STATION_IN
    rp = (ox + 0.4, oy + 2.4, 0.0)
    roy = BP.make_roy(rp, SOUTH, face="talk", hat=False)
    BP.act(roy, 1, n, seed=19, look=False, blink=False)
    K.sit(roy, 1, seat_h=0.5)
    BP.seated(roy, 1, n + 30, 0.5)
    roy.pose(1, armL=(-70, 0, 14), armR=(-58, 0, -16))                 # mic in the hand, talking
    ff = x.fw("Feuer", d=0.55)
    BP.zap(roy, 3, seat=0.5, hat_hop=False, then="sootshock", dur=12)
    roy.set_face(ff, "scared")
    roy.pose(ff + 2, armL=(-150, 0, 30), armR=(-150, 0, -30), neck=(-6, 0, 0))   # hands up: fire!
    roy.pose(ff + 8, armL=(-160, 0, 20), armR=(-160, 0, -20))
    W.flame("S14flame", roy.neck, (0, 0.02 * roy.s, 0.62 * roy.s), ff - 6, n + 40, s=1.1, seed=3)
    FX.counter(roy, 4, f_pop=16, height=2.5)
    hat = W.campaign_hat_geo("S14hat", 1.08)                         # his hat lies on the desk
    hat.location = (ox + 1.0, oy + 1.1, 0.895)
    hat.rotation_euler = (0, 0, D(-25))
    keys = [(1, (ox + 0.7, oy - 2.4, 1.75), (ox + 0.4, oy + 2.3, 1.25), 26),
            (n, (ox + 0.6, oy - 1.9, 1.72), (ox + 0.4, oy + 2.3, 1.27), 26)]
    c, t = cam(x, keys)
    W.flash(c, 3, peak=0.4, dur=4)
    lt = C.point("S14win", (ox + 1.9, oy + 3.4, 2.0), 0, "#DDEEFF", radius=0.6)
    for f, e in ((2, 0), (3, 1200), (4, 300), (5, 700), (7, 0)):    # the window lights up: a pop, not a white-out
        C.key_light_energy(lt, f, e)
    FX.sparkles((ox - 0.2, oy + 1.65, 1.15), 3, n=14, spread=0.4, color="#E8FAFF", seed=7, dur=12, size=0.04)
    K.shake(t, 3, 11, amp=0.03, freq=10)
    fill("S14fill", (ox + 1.4, oy - 1.4, 2.4), (ox + 0.4, oy + 2.4, 1.5), power=180)
    FX.aim_all()


def s15(x):  # Er löscht sie mit seiner Jacke. — he beats the flame out: smoke, grimace, sooty grin
    indoor("LOC_station", "station")
    n = x.n
    ox, oy, _ = W.STATION_IN
    rp = (ox - 1.6, oy + 1.9, 0.0)
    c0 = (ox - 1.2, oy - 1.9, 1.95)
    roy = BP.make_roy(rp, toward(rp, c0, 6), face="grimace", hat=False)
    key_visible(roy.zaphair, 0, True)
    fo = x.f(0.62)
    BP.act(roy, 1, n, seed=20, look=False, blink=False, changes=[(fo + 2, "sootgrin")])
    jk = BP.jacket_prop("S15jacket")
    BP.beat_flame(roy, jk, 1, fo, every=7)
    roy.pose(fo + 4, armR=(-30, 0, -10), armL=(-20, 0, 6), neck=(-4, 0, 0))
    BP.thumbs_up(roy, fo + 10, side="L", hold_to=n)
    W.flame("S15flame", roy.neck, (0, 0.02 * roy.s, 0.62 * roy.s), 1, fo, s=1.0, seed=4)
    hz = (rp[0], rp[1], 2.25)
    for k, f in enumerate((4, 11, 18, fo - 4, fo)):
        W.soot_puff(f"S15soot{k}_", hz, f, n=4, size=0.1, seed=k)
    W.soot_puff("S15out", hz, fo + 1, n=8, col="#6A6A70", size=0.14, rise=1.4, seed=8)
    FX.sweat(roy, 2, fo)
    keys = [(1, c0, (ox - 1.5, oy + 1.9, 1.5), 26), (n, (ox - 1.3, oy - 1.4, 1.95), (ox - 1.5, oy + 1.9, 1.52), 26)]
    cam(x, keys)
    fill("S15fill", (ox - 0.4, oy - 1.0, 2.5), (rp[0], rp[1], 1.7), power=200)
    FX.aim_all()


def s16(x):  # Aber es wird noch seltsamer. — by the truck: Roy scratches his chin, eyes the sky
    outdoor("day")
    n = x.n
    rp = (36.3, 8.9, GZ)
    c0 = (36.0, 5.0, 1.85)
    roy = BP.make_roy(rp, toward(rp, c0, 10), face="suspicious")
    BP.act(roy, 1, n, seed=21, look=False)
    f1 = 6
    roy.pose(2, armR=(-12, 0, -6))                                    # anticipation: the arm dips back a little
    roy.pose(f1, armR=(-80, 0, 30), neck=(-16, 0, 14))               # fist UNDER the chin (never over the face),
    f = f1 + 6                                                        # eyes up at the sky
    while f < n + 20:                                                 # rubbing the chin
        roy.pose(f, armR=(-82, 0, 28))
        roy.pose(f + 4, armR=(-77, 0, 31))
        f += 8
    roy.pose(x.f(0.55), neck=(-20, 0, -18))
    roy.pose(n, neck=(-18, 0, -20))
    keys = [(1, c0, (36.6, 9.0, 1.5), 28), (n, (36.2, 5.5, 1.9), (36.6, 9.0, 1.52), 28)]
    clear(keys, rp)
    cam(x, keys)
    W.storm_cloud("S16dark", (60.0, 120.0, 30.0), s=4.0, seed=16)
    fill("S16fill", (35.4, 6.2, 2.6), (36.3, 8.9, 1.8), power=180)
    FX.aim_all()


def s17(x):  # Einmal sieht er eine Gewitterwolke — the cloud with a face rises behind him; he looks round
    outdoor("storm")
    n = x.n
    rp = (33.0, 4.4, GZ)
    c0 = (35.0, 9.4, 1.75)
    roy = BP.make_roy(rp, toward(rp, c0, 0), face="suspicious")
    ft, fb_ = x.f(0.38), x.f(0.62)
    BP.act(roy, 1, n, seed=22, look=False, changes=[(ft + 4, "shock"), (fb_, "scared")])
    roy.pose(1, neck=(-14, 0, 8))
    roy.pose(ft, neck=(-12, 0, 0))
    roy.pose(ft + 5, neck=(-22, 0, -62))                              # looks back over his shoulder ...
    key(roy.root, ft, rot=(0, 0, roy.root.rotation_euler[2]))
    key(roy.root, ft + 5, rot=(0, 0, roy.root.rotation_euler[2] - D(18)))
    key(roy.root, fb_, rot=(0, 0, roy.root.rotation_euler[2] - D(18)))
    key(roy.root, fb_ + 4, rot=(0, 0, roy.root.rotation_euler[2] - D(4)))
    roy.pose(fb_, neck=(-4, 0, -10))                                 # ... back to us, pointing behind him
    roy.pose(fb_ - 4, armL=(-20, 0, 6))
    roy.pose(fb_ + 2, armL=(-150, 0, 40))
    roy.pose(n, armL=(-152, 0, 44))
    key(roy.hips, fb_, loc=(0, 0, 0.72 * roy.s))
    key(roy.hips, fb_ + 3, loc=(0, 0, 0.72 * roy.s + 0.12))           # startled hop
    key(roy.hips, fb_ + 7, loc=(0, 0, 0.72 * roy.s))
    dx, dy = rp[0] - c0[0], rp[1] - c0[1]
    L = math.hypot(dx, dy)
    fx_, fy_ = dx / L, dy / L
    rx_, ry_ = fy_, -fx_                                              # screen right
    cx, cy = c0[0] + fx_ * 52 - rx_ * 13, c0[1] + fy_ * 52 - ry_ * 13
    sx_, sy_ = cx - rx_ * 14, cy - ry_ * 14                          # starts further out to the side, high in the
    cl = W.storm_cloud("S17cloud", (sx_, sy_, 16.0), s=2.6, seed=17, face="mean", rot_z=LR((cx, cy), c0[:2]))
    key(cl, 1, loc=(sx_, sy_, 16.0))                                  # sky (it never rises out of the ground) ...
    key(cl, ft + 6, loc=(cx, cy, 15.0))                               # ... drifts in behind him and settles
    key(cl, n, loc=(cx + rx_ * 1.0, cy + ry_ * 1.0, 14.5))
    smooth(cl)
    W.cloud_rumble(cl, [ft + 2, fb_ - 2, n - 6], power=12000)
    keys = [(1, c0, (32.9, 4.2, 1.35), 24), (n, (34.7, 8.8, 1.75), (32.9, 4.2, 1.38), 24)]
    clear(keys, rp)
    cam(x, keys)
    W.sky_flash(fb_ - 2, k=1.8)
    fill("S17fill", (34.4, 8.2, 2.6), (33.0, 4.4, 1.8), power=320)
    FX.aim_all()


def s18(x):  # und fährt schnell davon. Er sagt — tracking beside the truck racing off, the cloud behind
    outdoor("storm")
    n = x.n
    x0, x1 = 44.0, 24.0
    roy = roy_driving(n, face="scared", seed=23, changes=[(x.f(0.5), "determined")])
    W.truck_drive(1, n, (x0, 1.75, 0.0), (x1, 1.75, 0.0), bounce=0.02, seed=4)
    roy.pose(x.f(0.25), neck=(-4, 0, 55))                             # glance back over the left shoulder
    roy.pose(x.f(0.45), neck=(0, 0, 0))
    roy.pose(x.f(0.7), neck=(-2, 0, 40))
    roy.pose(n, neck=(0, 0, 10))
    cl = W.storm_cloud("S18cloud", (x0 + 14.0, 5.0, 9.0), s=1.7, seed=18, face="mean", rot_z=D(-60))
    key(cl, 1, loc=(x0 + 14.0, 5.0, 9.0))
    key(cl, n, loc=(x1 + 13.0, 5.0, 9.5))
    linear(cl)
    W.cloud_rumble(cl, [10, 30], power=10000)
    keys = [(1, (x0 - 0.6, -1.85, 2.2), (x0 + 0.1, 1.3, 1.8), 24), (n, (x1 - 0.6, -1.85, 2.2), (x1 + 0.1, 1.3, 1.8), 24)]
    c, t = cam(x, keys, ease=False, hh=0.03)
    FX.speed_lines(c, 1, n)
    fill("S18fill", ((x0 + x1) / 2, -2.4, 3.0), ((x0 + x1) / 2, 1.3, 2.0), power=300)
    FX.aim_all()


def s19(x):  # später, die Wolke sei ihm gefolgt. — wider: the cloud chases the truck along the road
    outdoor("storm")
    n = x.n
    x0, x1 = 18.0, -4.0
    roy = roy_driving(n, face="scared", seed=24)
    W.truck_drive(1, n, (x0, 1.75, 0.0), (x1, 1.75, 0.0), bounce=0.02, seed=5)
    roy.pose(1, neck=(-10, 0, 50))
    roy.pose(x.f(0.5), neck=(-14, 0, 62))                             # keeps looking back up at the cloud
    roy.pose(n, neck=(-12, 0, 55))
    cl = W.storm_cloud("S19cloud", (x0 + 1.0, 6.0, 8.5), s=1.5, seed=19, face="mean", rot_z=D(-20))
    key(cl, 1, loc=(x0 + 1.5, 6.0, 8.5))
    key(cl, n, loc=(x1 + 0.5, 6.0, 8.0))
    linear(cl)
    W.cloud_face(cl, x.f(0.6), "grin")
    W.cloud_rumble(cl, [8, x.f(0.6), n - 4], power=10000)
    W.rain(((x0 + x1) / 2, 4.0), size=30.0, count=900)
    keys = [(1, (x0 + 5.0, -5.5, 2.0), (x0 + 0.5, 1.4, 1.4), 22), (n, (x1 + 5.0, -5.5, 2.0), (x1 + 0.5, 1.4, 1.4), 22)]
    cam(x, keys, ease=False, hh=0.02)
    fill("S19fill", ((x0 + x1) / 2, -3.0, 3.0), ((x0 + x1) / 2, 1.3, 2.0), power=300)
    FX.aim_all()


def s20(x):  # Und sie erwischt ihn wieder. — Roy shakes his fist at the cloud: it grins and strikes, "5"
    outdoor("storm")
    n = x.n
    W.truck_park((-12.5, 1.75, 0.0), WEST)
    rp = (-13.0, -1.0, GZ)
    c0 = (-12.4, -4.6, 1.85)
    roy = BP.make_roy(rp, toward(rp, c0, -10), face="determined")
    fs = x.fw("erwischt", d=0.45)
    BP.act(roy, 1, fs - 2, seed=25, look=False)
    roy.pose(1, neck=(-26, 0, -10))
    f = 2
    while f < fs - 2:                                                 # shaking his fist at the cloud
        roy.pose(f, armR=(-160, 0, -12))
        roy.pose(f + 3, armR=(-146, 0, -18))
        f += 6
    hit = head(roy)
    BP.zap(roy, fs, then="dazed", dur=12)
    BP.dazed(roy, fs + 15, n, stars=True)
    FX.counter(roy, 5, f_pop=fs + 12, height=2.65)
    cl = W.storm_cloud("S20cloud", (-11.5, 12.0, 11.0), s=1.8, seed=20, face="mean", rot_z=D(-5))
    W.cloud_face(cl, fs - 6, "grin")
    W.rain((-12.0, 2.0), size=26.0, count=900)
    keys = [(1, c0, (-13.0, -1.0, 1.6), 20), (n, (-12.5, -4.2, 1.9), (-13.0, -1.0, 1.62), 20)]
    c, t = cam(x, keys)
    W.strike("S20bolt", c, hit, fs, top=(-11.6, 12.0, 9.0), seed=9, shake=0.04)
    W.soot_puff("S20soot", hit, fs + 4, n=6)
    fill("S20fill", (-12.0, -3.6, 2.8), (-13.0, -1.0, 1.8), power=320)
    FX.aim_all()


def s21(x):  # Danach haben manche Leute Angst, — overlook: Roy waves hello, the visitors back away
    outdoor("day")
    n = x.n
    rp = (-30.4, -7.4, GZ)
    c0 = (-30.3, -0.9, 1.85)
    roy = BP.make_roy(rp, toward(rp, c0, 0), face="smile")
    BP.act(roy, 1, n, seed=26, look=False, changes=[(x.f(0.6), "sad")])
    K.wave(roy, 3, x.f(0.55), side="L")
    a = BP.make_visitor("S21a", 0, (-29.4, -7.3, GZ), toward((-29.4, -7.3), rp, -30), face="scared")
    o = BP.make_visitor("S21o", 5, (-31.4, -7.7, GZ), toward((-31.4, -7.7), rp, 30), face="worried")
    for k, (ch, p1) in enumerate(((a, (-28.9, -7.0, GZ)), (o, (-31.9, -7.5, GZ)))):
        BP.act(ch, 1, n, seed=27 + k, look=False)
        BP.shuffle_away(ch, 4 + k * 3, n, tuple(ch.root.location), p1)
        ch.pose(6, armL=(-40, 0, -10), armR=(-40, 0, 10))             # hands up a little, defensive
    FX.sweat(a, 6, n)
    keys = [(1, c0, (-30.4, -7.4, 1.35), 22), (n, (-30.35, -1.3, 1.85), (-30.4, -7.4, 1.37), 22)]
    clear(keys, rp)
    clear(keys, (-28.5, -7.0))
    clear(keys, (-32.2, -7.4))
    cam(x, keys)
    fill("S21fill", (-29.6, -3.4, 2.6), (-30.4, -7.4, 1.7), power=320)
    FX.aim_all()


def s22(x):  # bei Gewitter neben ihm zu stehen. — rain: the umbrella crowd shuffles off, Roy shrugs
    outdoor("storm")
    n = x.n
    rp = (-30.2, -7.6, GZ)
    c0 = (-30.1, -1.0, 2.0)
    roy = BP.make_roy(rp, toward(rp, c0, 0), face="sad")
    BP.act(roy, 1, n, seed=30, look=False, changes=[(x.f(0.55), "smile")])
    BP.shrug(roy, x.f(0.4), hold_=12)
    for k, (kk, p0, p1, col) in enumerate(((1, (-29.2, -7.0), (-28.8, -6.8), "#E84A5F"),
                                           (3, (-31.2, -7.2), (-31.6, -7.0), "#2E8A8A"))):
        v = BP.make_visitor(f"S22v{k}", kk, (p0[0], p0[1], GZ), toward(p0, rp, (-35, 35)[k]), face="scared")
        BP.act(v, 1, n, seed=31 + k, look=False)
        u = BP.umbrella(f"S22umb{k}", col=col)
        BP.umbrella_up(v, u, 1, n, side="R", arm=-58)
        BP.shuffle_away(v, 2 + k * 2, n, (p0[0], p0[1], GZ), (p1[0], p1[1], GZ))
    W.rain((-30.0, -6.0), size=24.0, count=1400)
    storm_sky((-30.0, -20.0), seed=22, z=30.0, rain=False)
    keys = [(1, c0, (-30.2, -7.4, 1.45), 22), (n, (-30.15, -1.5, 2.0), (-30.2, -7.4, 1.47), 22)]
    clear(keys, rp)
    clear(keys, (-28.0, -7.2))
    clear(keys, (-32.6, -7.1))
    cam(x, keys)
    fill("S22fill", (-29.4, -3.6, 2.8), (-30.2, -7.6, 1.7), power=340)
    FX.aim_all()


def roy_fishing(n, face="neutral", seed=33):
    rp = (W.FISH_SPOT[0], W.FISH_SPOT[1], 0.36)
    roy = BP.make_roy(rp, SOUTH, face=face)
    BP.fishing_rod(roy, "Roy_rod", arm_x=-50.0, drop=1.24, side="R", reach=3.2, tip_x=-1.5)
    roy.pose(1, armL=(-45, 0, -30))                                   # the left hand on the rod too
    return roy, rp


def s23(x):  # Den siebten Blitz — sunny pond: Roy fishing, a small grinning cloud drifts in
    outdoor("day")
    n = x.n
    roy, rp = roy_fishing(n, face="smile")
    BP.act(roy, 1, n, seed=33, look=False, changes=[(x.f(0.45), "suspicious"), (x.f(0.8), "worried")])
    roy.pose(1, armL=(-45, 0, -30))
    BP.rod_pose(roy, 1, -50.0)
    BP.rod_pose(roy, x.f(0.3), -54.0)
    BP.rod_pose(roy, x.f(0.4), -48.0)
    roy.pose(x.f(0.45), neck=(-22, 0, 14))
    roy.pose(n, neck=(-26, 0, 18))
    cl = W.storm_cloud("S23cloud", (50.0, 78.0, 12.0), s=1.4, seed=23, face="grin", rot_z=D(-15))
    key(cl, 1, loc=(50.0, 78.0, 12.0))
    key(cl, n, loc=(60.0, 76.0, 12.0))
    linear(cl)
    W.cloud_rumble(cl, [x.f(0.7)], power=6000)
    PR.bird_flock("S23birds", (74.0, 70.0, 9.0), None, n=4, seed=7, speed=(0.12, -0.02), f_end=n + 30)
    keys = [(1, (66.9, 55.0, 1.55), (66.2, 60.5, 1.65), 24), (n, (66.8, 55.6, 1.6), (66.2, 60.5, 1.68), 24)]
    clear(keys, rp)
    cam(x, keys)
    fill("S23fill", (67.4, 56.4, 2.6), (66.0, 60.6, 2.0), power=220)
    FX.aim_all()


def s24(x):  # bekommt er beim Angeln ab. — the strike at the pond: splash, a fish jumps out, 6 -> 7
    outdoor("storm")
    n = x.n
    roy, rp = roy_fishing(n, face="worried")
    fs = x.fw("Angeln", d=0.4)
    BP.act(roy, 1, fs - 2, seed=34, look=False)
    roy.pose(1, armL=(-45, 0, -30))                                   # (act reset the arms: left hand back on the rod)
    BP.rod_pose(roy, 1, -50.0)
    BP.rod_pose(roy, fs - 1, -52.0)
    hit = head(roy)
    BP.zap(roy, fs, then="dazed", dur=12)
    BP.rod_pose(roy, fs + 15, -40.0)
    BP.dazed(roy, fs + 15, n, stars=True)
    FX.counter_seq(roy, [(1, 6), (fs + 8, 7)], height=2.65, grow=[(fs + 8, 1.0), (fs + 11, 1.4), (fs + 16, 1.15)])
    bob = (rp[0] - 1.5, rp[1] - 3.75, 0.1)
    FX.puff(bob, fs + 1, n=6, color="#DDEEFF", size=0.08)
    FX.sparkles((bob[0], bob[1], 0.3), fs + 1, n=12, spread=0.6, color="#CFF4FF", seed=4, dur=12, size=0.05)
    fsh = BP.fish("S24fish", (bob[0] + 0.4, bob[1] + 0.3, -0.1))
    f0_, f1_ = fs + 3, fs + 21                                        # the fish leaps out of the water and back in:
    a_, b_ = (bob[0] + 0.4, bob[1] + 0.3, -0.1), (bob[0] + 1.8, bob[1] - 0.6, -0.1)   # a parabola, head first,
    yaw = math.atan2(-(b_[1] - a_[1]), -(b_[0] - a_[0]))              # nose up then down (no 720 spin)
    key_visible(fsh, 0, False)
    key_visible(fsh, f0_, True)
    for k in range(5):
        t_ = k / 4
        key(fsh, round(f0_ + (f1_ - f0_) * t_), loc=(a_[0] + (b_[0] - a_[0]) * t_, a_[1] + (b_[1] - a_[1]) * t_,
                                                     -0.1 + 4 * 0.9 * t_ * (1 - t_)),
            rot=(0, D(40 - 80 * t_), yaw))
    key_visible(fsh, f1_ + 1, False)
    FX.puff((bob[0] + 1.8, bob[1] - 0.6, 0.1), fs + 21, n=5, color="#DDEEFF", size=0.06, seed=3)
    cl = W.storm_cloud("S24cloud", (62.0, 72.0, 11.0), s=1.4, seed=24, face="grin", rot_z=D(-20))
    W.rain((66.0, 58.0), size=22.0, count=800)
    keys = [(1, (67.2, 54.2, 1.75), (66.2, 60.4, 1.75), 24), (n, (67.0, 55.0, 1.7), (66.2, 60.4, 1.77), 24)]
    clear(keys, rp)
    c, t = cam(x, keys)
    W.strike("S24bolt", c, hit, fs, top=(62.0, 72.0, 9.0), seed=10, shake=0.04, ground=0.12)   # ring on the water
    W.cloud_rumble(cl, [fs - 8, fs])
    W.soot_puff("S24soot", hit, fs + 4, n=6)
    fill("S24fill", (67.4, 56.0, 2.8), (66.0, 60.6, 2.0), power=320)
    FX.aim_all()


def s25(x):  # Heute steht er im Guinness-Buch der Rekorde, — museum: proud Roy next to the record book
    indoor("LOC_museum", "museum")
    n = x.n
    rp = (397.4, 3.0, 0.0)
    c0 = (397.0, -1.0, 1.85)
    roy = BP.make_roy(rp, toward(rp, c0, -20), face="proud")
    BP.act(roy, 1, n, seed=35, changes=[(x.f(0.6), "smile")])
    roy.pose(3, armR=(-56, 0, -36))                                   # presenting the book
    roy.pose(x.f(0.45), armR=(-62, 0, -40))
    BP.tip_hat(roy, x.f(0.55), side="L")
    g = BP.make_visitor("S25g", 4, (396.0, 5.1, 0.0), NORTH + D(20), face="smile")
    BP.act(g, 1, n, seed=36)
    FX.sparkles((396.0, 3.4, 1.25), x.f(0.3), n=12, spread=0.4, color="#FFF2B0", seed=5, dur=18, size=0.04)
    keys = [(1, c0, (396.8, 3.0, 1.35), 26), (n, (397.1, -0.5, 1.8), (396.8, 3.0, 1.37), 26)]
    cam(x, keys)
    fill("S25fill", (397.8, 0.2, 2.6), (397.2, 3.0, 1.7), power=160)
    FX.aim_all()


def s26(x):  # und zwei seiner Ranger-Hüte — the glass case with the two hats, an old visitor leans in
    indoor("LOC_museum", "museum")
    n = x.n
    gp = (401.9, 3.05, 0.0)                                           # clear of the rope post at (401.6, 2.6)
    c0 = (400.6, -1.8, 1.75)
    old = BP.make_visitor("S26old", 5, gp, toward(gp, (400.3, 1.0), -10), face="curious")
    BP.act(old, 1, n, seed=37, changes=[(x.f(0.6), "shock")])
    key(old.hips, 1, rot=(D(4), 0, 0))
    key(old.hips, x.f(0.4), rot=(D(14), 0, 0))                        # leans in
    key(old.hips, n, rot=(D(15), 0, 0))
    old.pose(x.f(0.25), armR=(-150, 0, 24))                           # adjusts his glasses
    old.pose(x.f(0.45), armR=(-20, 0, -4))
    K.point(old, x.f(0.62), side="R", up=-10, hold_to=n)
    FX.sparkles((400.42, 1.6, 1.85), x.f(0.35), n=10, spread=0.3, color="#FFF6C8", seed=6, dur=16, size=0.04)
    keys = [(1, c0, (400.6, 1.6, 1.4), 22), (n, (400.6, -1.3, 1.72), (400.6, 1.6, 1.42), 22)]
    cam(x, keys)
    fill("S26fill", (401.2, -0.6, 2.6), (401.0, 1.6, 1.7), power=160)
    FX.aim_all()


def s27(x):  # liegen im Museum. — a kid points at the burn hole
    indoor("LOC_museum", "museum")
    n = x.n
    kp = (402.0, 1.3, 0.0)
    hat = (400.42, 1.6)
    kid = BP.make_visitor("S27kid", 2, kp, toward(kp, hat, 30), face="excited")
    BP.act(kid, 1, n, seed=38, changes=[(x.f(0.5), "laugh")])
    kid.pose(1, armR=(-20, 0, -4))
    kid.pose(4, armR=(-104, 0, -26))                                  # points at the burn hole
    kid.pose(n, armR=(-106, 0, -28))
    key(kid.hips, x.f(0.5), loc=(0, 0, 0.72 * kid.s))
    key(kid.hips, x.f(0.5) + 4, loc=(0, 0, 0.72 * kid.s + 0.08))
    key(kid.hips, x.f(0.5) + 8, loc=(0, 0, 0.72 * kid.s))
    c0 = (399.0, -1.4, 1.3)
    a = D(38)
    tg = (c0[0] + math.sin(a) * 3.3, c0[1] + math.cos(a) * 3.3, 1.05)
    keys = [(1, c0, tg, 22), (n, (399.2, -1.0, 1.28), (tg[0], tg[1], 1.06), 22)]
    cam(x, keys)
    FX.sparkles((400.48, 1.4, 1.85), x.f(0.3), n=8, spread=0.12, color="#FFD090", seed=8, dur=14, size=0.035)
    fill("S27fill", (401.8, -0.4, 2.2), (401.6, 1.4, 1.3), power=150)
    FX.aim_all()


def end_set(n, seed=40):
    """The closing scene: Roy on his rock in the sunshine, a tiny grinning cloud right above him."""
    roy = BP.make_roy(HOOK, toward(HOOK, (5.0, 64.3), 4), face="smile")
    cl = W.storm_cloud("Endcloud", (HOOK[0] + 0.2, HOOK[1] + 0.3, HOOK[2] + 3.85), s=0.3, seed=seed,
                       face="grin", rot_z=toward(HOOK, (5.0, 64.3), 0))
    for k, f in enumerate(range(3, n + 30, 14)):                     # it bobs a little
        key(cl, f, loc=(HOOK[0] + 0.2, HOOK[1] + 0.3, HOOK[2] + 3.85 + (0.08 if k % 2 else 0.0)))
    smooth(cl)
    W.rain((HOOK[0], HOOK[1], 0.0), size=1.4, count=60)
    return roy, cl


def s28(x):  # Folge uns, um schlauer zu werden, — Roy waves on his rock, a tiny cloud above him
    outdoor("day")
    n = x.n
    roy, cl = end_set(n)
    BP.act(roy, 1, n, seed=41, changes=[(x.f(0.55), "laugh")])
    K.wave(roy, 2, n - 4, side="L", amp=28)
    W.cloud_rumble(cl, [x.f(0.7)], power=1500)
    keys = [(1, (4.9, 64.3, 2.55), (4.4, 69.5, 2.05), 26), (n, (4.8, 65.0, 2.6), (4.4, 69.5, 2.07), 26)]
    clear(keys, HOOK)
    cam(x, keys)
    fill("S28fill", (5.4, 65.6, 3.2), (4.4, 69.5, 2.5), power=200)
    FX.aim_all()


def s29(x):  # und schreib in die Kommentare: — a visitor walks up, sees the little cloud, hesitates
    outdoor("day")
    n = x.n
    roy, cl = end_set(n, seed=41)
    vs = (6.3, 68.4, GZ)
    v = BP.make_visitor("S29v", 0, (9.4, 67.6, GZ), 0.0, face="smile")
    fh = x.f(0.45)
    BP.act(v, fh, n, seed=42, look=False, changes=[(fh + 2, "worried"), (x.f(0.75), "scared")])
    v.walk(1, fh, (9.4, 67.6, GZ), vs, step_frames=9)
    K.turn(v, fh, fh + 6, LR((9.4, 67.6), vs[:2]), toward(vs, (5.4, 64.0), 0), loc=vs)
    v.pose(fh + 2, neck=(-24, 0, -20))                                # looks up at the cloud
    key(v.hips, fh + 4, rot=(D(-8), 0, 0))                            # leans back
    key(v.hips, n, rot=(D(-10), 0, 0))
    BP.act(roy, 1, n, seed=43, changes=[(x.f(0.3), "talk")])
    roy.pose(x.f(0.25), armL=(-80, 0, 20))                            # beckons him over (he is on Roy's left)
    roy.pose(x.f(0.35), armL=(-110, 0, 40))
    roy.pose(x.f(0.45), armL=(-80, 0, 20))
    roy.pose(x.f(0.55), armL=(-110, 0, 40))
    roy.pose(x.f(0.65), armL=(-20, 0, 4))
    keys = [(1, (5.4, 63.4, 1.9), (5.4, 69.2, 1.4), 24), (n, (5.4, 64.0, 1.9), (5.4, 69.2, 1.42), 24)]
    clear(keys, HOOK)
    clear(keys, vs)
    cam(x, keys)
    fill("S29fill", (6.4, 65.0, 3.0), (5.6, 69.0, 2.2), power=200)
    FX.aim_all()


def s30(x):  # Würdest du dich neben ihn stellen? — Roy pats the rock next to him, the visitor leans away
    outdoor("day")
    n = x.n
    roy, cl = end_set(n, seed=42)
    vs = (6.3, 68.4, GZ)
    v = BP.make_visitor("S30v", 0, vs, toward(vs, (5.4, 64.0), 10), face="scared")
    BP.act(v, 1, n, seed=44, look=False, changes=[(x.f(0.7), "worried")])
    key(v.hips, 1, rot=(D(-8), D(-6), 0))
    key(v.hips, x.f(0.4), rot=(D(-14), D(-10), 0))                    # leans further away
    key(v.hips, n, rot=(D(-15), D(-11), 0))
    v.pose(4, armL=(-60, 0, -20), armR=(-60, 0, 20), neck=(-12, 0, -16))
    FX.sweat(v, 4, n)
    BP.act(roy, 1, n, seed=45, changes=[(x.f(0.6), "laugh")])
    fp = 3
    while fp < x.f(0.6):                                              # pats the rock beside him
        roy.pose(fp, armL=(-20, 0, 40), neck=(6, 0, 12))
        roy.pose(fp + 4, armL=(-34, 0, 52))
        fp += 8
    roy.pose(x.f(0.6) + 2, armL=(-20, 0, 6), neck=(-4, 0, 0))
    W.cloud_rumble(cl, [x.f(0.5), x.f(0.8)], power=1800)
    keys = [(1, (5.35, 64.0, 1.9), (5.35, 69.3, 1.45), 24), (n, (5.35, 64.6, 1.9), (5.35, 69.3, 1.47), 24)]
    clear(keys, HOOK)
    clear(keys, vs)
    cam(x, keys)
    fill("S30fill", (6.2, 65.6, 3.0), (5.6, 69.0, 2.2), power=200)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19,
                   s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30], no_stop_cut=True)
