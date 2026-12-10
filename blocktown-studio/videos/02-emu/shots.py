"""02-emu: "Der Emu-Krieg" (Western Australia, November 1932). World: tools/blender/lib/emu_war.py, characters:
tools/blender/lib/emu_people.py, textures: tools/textures/make_textures_emu.py.

Shot list (times from the PLACEHOLDER words.json, 3.3 words/s; re-run cue_timing.py on the real voice):
 1  Das wusstest du ... einen            fly-in over the wheatbelt, diving onto emus feasting in the wheat
 2  einen Krieg gegen Vögel verloren     an emu chews and stares into the lens; behind it the Major and a
                                         soldier waving a white flag
 3  Denn 1932 fallen dort                a farmer walks out under the gate sign "CAMPION · 1932", an emu peeks
 4  Tausende Emus über                   dozens of emus run across the track and through the broken fence
 5  die Weizenfelder der Bauern her      close, low: emus pecking the wheat, one chews proudly
 6  sind Laufvögel, die nicht            tracking shot: an emu sprints along the track, legs pumping
 7  fliegen können,                      an emu flaps its tiny wings under the windmill: hop, hop, nothing
 8  so groß sind wie ein Mensch          a farmer measures himself against an emu standing on tiptoe
 9  Die Bauern sind verzweifelt          the old farmer tears his hair among feasting emus
10  Also schickt die Regierung           office in the capital: the official points at the red X on the map
11  die Armee: einen Major,              the army truck races down the track, the Major standing in the cab
12  zwei Soldaten und zwei MGs           two soldiers set up the guns, the Major raises his binoculars
13  Aber die Emus sind schlauer          an emu winks into the lens, an idea bulb pops; the army behind it
14  Sie laufen nicht in einer            the Major scans the stubble with his binoculars
15  großen Herde, sondern in kleinen     high wide shot: emus in small groups all over the stubble
    Gruppen,
16  und sobald es knallt,                a soft pop: dust puffs in the dirt, a group of emus jumps
17  rennen sie in alle Richtungen davon  emus sprint in every direction
18  fast fünfzig Kilometer pro Stunde    camera racing backwards in front of a sprinting emu, "50 km/h!"
19  Die Soldaten jagen ihnen sogar       the soldiers jump onto the truck, the Major points: go!
20  mit einem Lastwagen hinterher.       the truck chases emus across the ploughed paddock
21  Vergeblich. Auf dem holprigen Feld   the truck bounces wildly over the furrows, emus run off laughing
22  kommt der Lastwagen nicht mit.       a wheel spins in a furrow, a soldier pushes, emus stroll past
23  Nach nur einer Woche                 the calendar flips 2..8 November, the Major reads a telegram
24  holt die Regierung die Soldaten      soldiers load crates and a gun onto the truck; emus wave goodbye
    zurück,
25  und die Zeitungen                    a newsboy waves the paper: "EMUS BESIEGEN ARMEE!"
26  lachen über die Armee.               farmers (and an emu) laugh over their newspapers
27  Der Major sagt später, die           the Major salutes with a defeated face, an emu struts past
28  Emus seien so unverwundbar wie       thought bubble: a toy tank with an emu on it; the Major sighs
    Panzer.
29  Folge uns, um schlauer zu werden,    emus march in single file towards the lens
30  und schreib in die Kommentare:       an emu writes a tally mark under EMUS on the chalk board
31  Wer hätte bei dir gewonnen?          the champion emu flaps and squawks in front of the field, confetti
No hits, no injured animal, no blood: the guns only make dust puffs in the dirt, the emus run off unharmed.
"""
import math
import os
import random

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import emu_people as EP
from lib import props as PR
from lib import emu_war as W
from lib.core import key, smooth, linear, box, empty, mat, key_visible
from lib.rig import hold
from lib.tex import decal

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {1: 0.95, 4: 0.6, 7: 0.5, 16: 0.6, 17: 0.6, 21: 0.5, 25: 0.7, 28: 0.6, 31: 0.6}
CHECK_OK = {}
LR = C.look_rot
NORTH, SOUTH, EAST, WEST = D(180), 0.0, D(90), D(-90)
GZ = W.GZ
TRUCK = "em_truck"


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
    ("Das wusstest du", 0.0),                  # 1  fly-in (>= 1.7 s)
    ("einen Krieg", -0.2),                     # 2  emu stares, white flag
    ("Denn neunzehnhundertzweiunddreißig", -0.3),   # 3  gate 1932
    ("Tausende Emus", -0.25),                  # 4  emus pour in
    ("Weizenfelder der Bauern", -0.1),         # 5  pecking
    ("sind Laufvögel", -0.2),                  # 6  sprint, tracking
    ("fliegen können", -0.2),                  # 7  flap, no flight
    ("so groß sind", -0.2),                    # 8  as tall as a man
    ("Die Bauern sind verzweifelt", -0.4),     # 9  despair
    ("Also schickt", -0.3),                    # 10 office
    ("die Armee", -0.25),                      # 11 truck arrives
    ("zwei Soldaten", -0.3),                   # 12 guns set up
    ("Aber die Emus", -0.35),                  # 13 clever emu
    ("Sie laufen", -0.25),                     # 14 binoculars
    ("großen Herde", -0.25),                   # 15 small groups
    ("und sobald es knallt", -0.3),            # 16 pop, dust
    ("rennen sie", -0.2),                      # 17 scatter
    ("fast fünfzig", -0.3),                    # 18 50 km/h
    ("Die Soldaten jagen", -0.35),             # 19 onto the truck
    ("mit einem Lastwagen", -0.35),            # 20 chase
    ("Vergeblich", -0.3),                      # 21 bumpy
    ("kommt der Lastwagen", -0.2),             # 22 stuck
    ("Nach nur einer Woche", -0.35),           # 23 calendar, telegram
    ("holt die Regierung", -0.2),              # 24 packing up
    ("und die Zeitungen", -0.3),               # 25 newsboy
    ("lachen über", -0.1),                     # 26 laughing readers
    ("Der Major sagt", -0.35),                 # 27 defeated salute
    ("Emus seien", -0.3),                      # 28 tank bubble
    ("Folge, um", -0.3),                       # 29 single file
    ("Und schreib", -0.3),                     # 30 chalk board
    ("deine Meinung", -0.3),                       # 31 champion emu
]


# ------------------------------------------------------------------------------ helpers
def outdoor(m="day", truck=True):
    W.mood(m)
    K.only("LOC_emu")
    if not truck:
        K.hide(TRUCK)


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


def wheat_bunch(name, loc, n=5, seed=1, h=1.0):
    """A few tall stalks with ears (what an emu pecks at in a close-up)."""
    r = random.Random(seed)
    g = empty(name, tuple(loc))
    for k in range(n):
        hh = h * r.uniform(0.85, 1.15)
        ax, ay = r.uniform(-0.25, 0.25), r.uniform(-0.25, 0.25)
        bx, by = r.uniform(-0.15, 0.15), r.uniform(-0.15, 0.15)
        tip = (bx + hh * math.sin(ay), by - hh * math.sin(ax), hh)
        box(f"{name}_s{k}", (0.025, 0.025, hh), ((bx + tip[0]) / 2, (by + tip[1]) / 2, hh / 2), mat("#D2A848"), g,
            rot=(ax, ay, 0), bevel=0)
        box(f"{name}_e{k}", (0.055, 0.055, 0.17), (tip[0], tip[1], hh + 0.07), mat(r.choice(W.EARS), rough=0.6), g,
            rot=(ax, ay, 0), bevel=0.015)
    return g


def ear_in_beak(e, name):
    """A wheat ear held crosswise in the emu's beak (parented to the head)."""
    s = e.s
    g = empty(name, (0, -0.3 * s, -0.04 * s), e.head)
    box(f"{name}_st", (0.34 * s, 0.02, 0.02), (0.1 * s, 0, 0), mat("#D2A848"), g, rot=(0, 0, D(15)), bevel=0)
    box(f"{name}_ear", (0.16 * s, 0.05, 0.05), (0.3 * s, 0.04 * s, 0), mat("#F2CF64", rough=0.6), g,
        rot=(0, 0, D(15)), bevel=0.015)
    return g


def sheet(ch, name, png, w, h, side="R", arm_x=-70.0, arm_z=0.0):
    """A sheet of paper (telegram, newspaper) in the hand, kept upright and facing forward; the grip is at its
    bottom edge. Returns its root (set ch.paper = root to use EP.paper_pose)."""
    root = empty(name, (0, 0, 0))
    box(f"{name}_b", (w, 0.008, h), (0, 0, h / 2), mat("#EEE6D2", rough=0.9), root, bevel=0)
    decal(f"{name}_f", png, (w, h), (0, -0.007, h / 2), root, rough=0.9)
    hold(ch, root, side, loc=(0.0, -0.02, -0.8), rot=(D(-arm_x), 0, 0))
    ch.pose(1, **{"arm" + side: (arm_x, 0, arm_z)})
    return root


def white_flag(ch, name):
    """A stick with a white rag, held up in the right hand (surrender)."""
    g = empty(name, (0, 0, 0))
    box(f"{name}_stick", (0.04, 0.04, 1.3), (0, 0, 0.5), mat("#7A5A3A"), g, bevel=0)
    box(f"{name}_rag", (0.5, 0.02, 0.36), (0.27, 0, 0.95), mat("#F4F2EC", rough=0.9), g, bevel=0.01)
    hold(ch, g, "R", loc=(0.0, 0.0, -0.8), rot=(D(150), 0, 0))
    return g


def on_truck(ch, seat):
    """Puts a character on the truck body at one of W.TRUCK_SEATS (facing forward)."""
    ch.root.parent = bpy.data.objects.get(f"{TRUCK}_body")
    ch.root.location = W.TRUCK_SEATS[seat]
    ch.root.rotation_euler = (0, 0, 0)
    return ch


def truck_crew(n, major_face="determined", seed=3, tray="trayL"):
    """The Major standing in the cab (hands on the windscreen), a soldier driving, a soldier in the tray."""
    maj = EP.make_major((0, 0, 0), 0.0, face=major_face)
    on_truck(maj, "stand")
    drv = EP.make_soldier("Drv", 0, (0, 0, 0), 0.0, face="determined")
    on_truck(drv, "driver")
    tr = EP.make_soldier("Tray", 1, (0, 0, 0), 0.0, face="worried")
    on_truck(tr, tray)
    EP.act(maj, 1, n, seed=seed, look=False)
    EP.act(drv, 1, n, seed=seed + 1, look=False)
    EP.act(tr, 1, n, seed=seed + 2)
    K.sit(drv, 1, seat_h=0.27)
    drv.pose(1, armL=(-70, 0, -12), armR=(-70, 0, 12))
    maj.pose(1, armL=(-78, 0, -8), armR=(-78, 0, 8))                     # hands on the windscreen frame
    tr.pose(1, armL=(-30, 0, 30), armR=(-30, 0, -30))                     # holding the side planks
    return maj, drv, tr


def emus_feeding(prefix, spots, n_frames, seed=1, faces=("calm", "happy", "cheeky")):
    """Emus pecking at given spots [(x, y, rot_z)], out of phase, faces varied, blinking."""
    out = []
    for k, (x, y, rz) in enumerate(spots):
        e = EP.emu(f"{prefix}{k}", (x, y, GZ), rz, seed=seed * 20 + k, face=faces[k % len(faces)])
        EP.emu_peck(e, 1, n_frames, every=13 + k % 4, seed=seed + k)
        EP.emu_idle(e, 1, n_frames, seed=seed + k, look=False)
        EP.emu_faces(e, 1, n_frames, seed=seed + k)
        out.append(e)
    return out


# ============================================================================== shots
def s01(x):  # Das wusstest du bestimmt nicht: Australien hat einen — fly-in over the wheatbelt onto the feast
    outdoor(truck=False)
    K.hide("em_gum18")                                               # PC 10.12.: fly-in went through this tree crown
    n = x.n
    pk = W.PECK_SPOT
    spots = [(pk[0] + math.cos(a) * rr, pk[1] + math.sin(a) * rr, a + D(90))
             for a, rr in ((0.3, 1.6), (1.4, 2.4), (2.6, 1.8), (3.5, 2.8), (4.4, 1.5), (5.4, 2.6), (0.9, 3.2),
                           (2.0, 3.3))]
    emus_feeding("S1f", spots, n, seed=1)
    EP.emu_herd("S1w", 6, (-18.0, -4.0, GZ), (3.0, 3.0), (pk[0] - 1.0, pk[1], GZ), 1, n, seed=2, step=9,
                face="calm", stop=0.5)
    EP.emu_herd("S1g", 5, (8.0, -6.0, GZ), (1.2, 2.0), (2.0, -6.0, GZ), 1, n, seed=3, step=8, face="cheeky")
    cam(x, [(1, (34.0, -78.0, 30.0), (-6.0, 4.0, 2.0), 22),
            (0.55, (8.0, -38.0, 11.0), (-8.0, -3.0, 1.5), 24),
            (n, (-6.2, -18.8, 3.3), (-9.6, -6.4, 1.2), 26)], ease=False, hh=0)
    fill("S1fill", (-6.0, -14.0, 4.0), (-9.5, -6.5, 1.5), power=300)
    FX.aim_all()


def s02(x):  # einen Krieg gegen Vögel verloren. — emu chews and stares into the lens, the army surrenders behind
    outdoor(truck=False)
    n = x.n
    camp0 = (-8.1, -11.3, 1.95)
    e = EP.emu("S2emu", (-8.0, -8.4, GZ), toward((-8.0, -8.4), camp0, 0), seed=7, face="cheeky")
    EP.emu_idle(e, 1, n, seed=3, amp=0.4)
    ear_in_beak(e, "S2ear")
    f_w = x.f(0.55)
    EP.emu_faces(e, 1, n, changes=[(f_w, "wink"), (f_w + 8, "cheeky")], seed=2)
    for f in range(1, n + 30, 6):                                     # chewing
        EP.emu_beak(e, f, open_=True)
        EP.emu_beak(e, f + 3, open_=False)
    key(e.head, f_w, rot=(D(-8), D(14), 0))                          # cheeky head tilt on the wink
    maj = EP.make_major((-9.7, -3.2, GZ), toward((-9.7, -3.2), camp0, 10), face="sad")
    EP.act(maj, 1, n, seed=4, changes=[(x.f(0.5), "worried")])
    maj.pose(1, neck=(16, 0, 0))                                      # head hanging
    sol = EP.make_soldier("S2sol", 1, (-6.6, -3.4, GZ), toward((-6.6, -3.4), camp0, -10), face="sad")
    EP.act(sol, 1, n, seed=5)
    white_flag(sol, "S2flag")
    f = 1
    while f < n + 30:                                                 # waving the white flag
        sol.pose(f, armR=(-150, 0, -10))
        sol.pose(f + 6, armR=(-150, 0, 20))
        f += 12
    emus_feeding("S2f", [(-11.9, -4.6, D(140)), (-6.6, -5.2, D(-120)), (-12.5, -8.6, D(60))], n, seed=4)
    cam(x, [(1, camp0, (-8.0, -8.4, 1.5), 26),
            (n, (-8.0, -10.8, 1.9), (-8.1, -8.3, 1.5), 28)])
    fill("S2fill", (-7.0, -10.6, 2.4), (-8.0, -8.4, 1.6), power=150)
    FX.aim_all()


def s03(x):  # Denn neunzehnhundertzweiunddreißig fallen dort — the farmer walks out under the 1932 gate sign
    outdoor(truck=False)
    n = x.n
    gx, gy, _ = W.FARM_GATE
    far = EP.make_farmer("S3farm", 0, (gx + 0.1, gy + 2.0, GZ), SOUTH, face="smile")
    f_sh = x.f(0.72)
    EP.act(far, 1, n, seed=6, changes=[(f_sh, "shock")])
    far.walk(1, f_sh, (gx + 0.1, gy + 2.0, GZ), (gx + 0.3, gy - 1.0, GZ), step_frames=9)
    far.pose(f_sh, armL=(-20, 0, 20), armR=(-20, 0, -20), neck=(-6, 0, 0))
    far.pose(f_sh + 5, armL=(-40, 0, 40), armR=(-40, 0, -40), neck=(-10, 0, 0))
    e = EP.emu("S3peek", (gx - 2.5, gy + 0.5, GZ), toward((gx - 2.5, gy + 0.5), (gx + 0.5, gy - 6.0), 0), seed=11,
               face="cheeky")
    EP.emu_idle(e, 1, n, seed=8)
    key(e.root, 1, loc=(gx - 2.9, gy + 0.6, GZ))                     # leans out from behind the gate post
    key(e.root, x.f(0.5), loc=(gx - 2.45, gy + 0.4, GZ))
    smooth(e.root)
    EP.emu_faces(e, 1, n, changes=[(x.f(0.5), "wink")], seed=3)
    EP.emu_herd("S3far", 3, (gx + 3.0, gy - 1.0, GZ), (1.0, 0.6), (gx + 6.0, gy - 1.5, GZ), 1, n, seed=9,
                step=9, face="calm")
    cam(x, [(1, (gx + 0.6, gy - 6.6, 1.6), (gx + 0.1, gy + 0.8, 2.2), 24),
            (n, (gx + 0.8, gy - 7.6, 1.75), (gx + 0.2, gy - 0.4, 2.1), 24)])
    fill("S3fill", (gx + 1.5, gy - 5.0, 2.6), (gx, gy, 1.8), power=220)
    FX.aim_all()


def s04(x):  # Tausende Emus über — dozens run across the track and through the broken fence into the wheat
    outdoor(truck=False)
    n = x.n
    EP.emu_herd("S4a", 14, (11.0, -6.0, GZ), (2.2, 2.8), (-1.0, -6.0, GZ), 1, n, seed=21, step=6, run=True,
                face="determined")
    EP.emu_herd("S4b", 8, (14.5, -11.0, GZ), (1.5, 2.0), (3.0, -6.5, GZ), 1, n, seed=22, step=6, run=True,
                face="happy")
    EP.emu_herd("S4c", 6, (3.0, -5.5, GZ), (1.6, 2.0), (-6.0, -6.0, GZ), 1, n, seed=23, step=7, run=True,
                face="cheeky")
    for k, (px, py) in enumerate(((13.0, -1.0), (17.5, -8.5))):      # more coming from field B (heads over wheat)
        EP.emu_herd(f"S4d{k}_", 4, (px, py, GZ), (1.5, 1.5), (px - 6.0, py, GZ), 1, n, seed=24 + k, step=7,
                    run=True, face="calm")
    cam(x, [(1, (13.5, -17.5, 2.2), (5.0, -5.0, 1.0), 24),
            (n, (11.5, -16.0, 3.4), (4.0, -4.5, 1.2), 24)])
    fill("S4fill", (11.0, -13.0, 4.0), (6.0, -6.0, 1.4), power=300)
    FX.aim_all()


def s05(x):  # die Weizenfelder der Bauern her. — close and low: emus pecking the wheat, one chews proudly
    outdoor(truck=False)
    n = x.n
    e1 = EP.emu("S5a", (-9.8, -5.2, GZ), D(-12), seed=31, face="happy")
    e2 = EP.emu("S5b", (-10.9, -4.5, GZ), D(25), seed=32, face="calm")
    e3 = EP.emu("S5c", (-8.1, -4.0, GZ), D(-35), seed=33, face="cheeky")
    for k, (e, (bx, by)) in enumerate(((e1, (-9.7, -5.95)), (e2, (-10.6, -5.2)), (e3, (-7.7, -4.6)))):
        wheat_bunch(f"S5bunch{k}", (bx, by, 0.0), n=6, seed=k, h=0.9)
        EP.emu_idle(e, 1, n, seed=k, look=False)
    EP.emu_peck(e2, 1, n, every=12, seed=2)
    EP.emu_peck(e3, 1, n, every=15, seed=3)
    f_up = x.f(0.45)
    EP.emu_peck(e1, 1, f_up - 12, every=12, seed=1)
    key(e1.neck, f_up, rot=(D(4), 0, 0))
    key(e1.head, f_up, rot=(D(-12), D(10), 0))
    ear_in_beak(e1, "S5ear")
    for f in range(f_up, n + 30, 6):
        EP.emu_beak(e1, f, open_=True)
        EP.emu_beak(e1, f + 3, open_=False)
    EP.emu_faces(e1, 1, n, changes=[(f_up, "proud")], seed=1)
    for k, e in enumerate((e2, e3)):
        EP.emu_faces(e, 1, n, seed=5 + k)
    cam(x, [(1, (-9.2, -9.9, 1.15), (-9.8, -4.9, 1.45), 28),
            (n, (-9.5, -9.0, 1.25), (-9.8, -4.8, 1.5), 28)])
    fill("S5fill", (-8.5, -8.6, 2.2), (-9.8, -5.0, 1.6), power=160)
    FX.aim_all()


def s06(x):  # sind Laufvögel, die nicht — tracking shot: an emu sprints along the track
    outdoor(truck=False)
    n = x.n
    p0, p1 = (8.0, -34.0, GZ), (8.0, -20.0, GZ)
    e = EP.emu("S6run", p0, NORTH, seed=41, face="determined")
    EP.emu_run(e, 1, n, p0, p1, step=5, run=True)
    key(e.neck, x.f(0.45), rot=(D(30), 0, D(-45)))                   # a glance at the camera while running
    key(e.neck, n, rot=(D(32), 0, D(-50)))
    EP.emu_faces(e, 1, n, changes=[(x.f(0.45), "cheeky")], seed=4)
    for k, (dx, dy) in enumerate(((-0.7, -3.4), (-1.2, -6.0))):
        b = EP.emu(f"S6b{k}", (8.0 + dx, -34.0 + dy, GZ), NORTH, seed=42 + k, face="happy")
        EP.emu_run(b, 1, n, (8.0 + dx, -34.0 + dy, GZ), (8.0 + dx, -20.0 + dy, GZ), step=5, run=True)
    cam(x, [(1, (10.0, -36.2, 1.45), (7.9, -33.0, 1.3), 22),
            (n, (10.0, -22.0, 1.5), (7.9, -18.8, 1.3), 22)], ease=False, hh=0.03)
    fill("S6fill", (11.5, -28.0, 2.4), (8.0, -27.0, 1.5), power=250)
    FX.aim_all()


def s07(x):  # fliegen können, — an emu flaps its tiny wings under the windmill: hop, hop, nothing
    outdoor(truck=False)
    n = x.n
    p = (-2.0, 14.8, GZ)
    e = EP.emu("S7flap", p, toward(p, (-1.6, 10.3), 0), seed=51, face="determined")
    f_fail = x.f(0.7)
    EP.emu_flap(e, 1, f_fail, hop=0.3, every=8)
    key(e.body, f_fail + 3, loc=(0, 0, 0.92 * e.s), rot=(D(6), 0, 0))     # lands with a thud
    key(e.body, f_fail + 9, loc=(0, 0, 0.95 * e.s), rot=(D(4), 0, 0))
    for side, sx in (("L", 1), ("R", -1)):
        key(e.wings[side], f_fail + 3, rot=(0, D(-sx * 10), 0))
    key(e.neck, f_fail + 3, rot=(D(24), 0, 0))
    key(e.head, f_fail + 3, rot=(D(-10), 0, D(-12)))
    EP.emu_faces(e, 1, n, changes=[(f_fail + 2, "surprised"), (f_fail + 10, "calm")], seed=2, blink=False)
    FX.puff((p[0], p[1] - 0.2, 0.15), f_fail + 2, n=5, color="#C8B080", size=0.08)
    PR.bird_flock("S7birds", (-9.0, 20.0, 7.0), None, n=3, seed=5, speed=(0.15, -0.02), f_end=n + 30)
    cam(x, [(1, (-1.4, 10.2, 0.95), (-2.0, 14.8, 1.55), 26),
            (n, (-1.0, 10.8, 0.9), (-2.0, 14.8, 1.6), 26)])
    fill("S7fill", (-1.0, 11.5, 2.2), (-2.0, 14.8, 1.5), power=180)
    FX.aim_all()


def s08(x):  # so groß sind wie ein Mensch. — a farmer measures himself against an emu on tiptoe
    outdoor(truck=False)
    K.hide("em_board")                                               # PC 10.12.: board in front of the lens
    n = x.n
    fp, ep = (-9.1, 16.0, GZ), (-7.9, 16.1, GZ)
    cp = (-8.5, 11.6)
    far = EP.make_farmer("S8farm", 1, fp, toward(fp, cp, 38), face="worried")
    f_m = x.f(0.3)
    EP.act(far, 1, n, seed=8, look=False, changes=[(x.f(0.65), "shock")])
    far.pose(f_m - 6, armL=(-30, 0, 4))
    far.pose(f_m, armL=(-176, 30, 0), neck=(-4, 0, -20))                # flat hand on his head ...
    far.pose(x.f(0.6), armL=(-168, 62, 0), neck=(-8, 0, -30))          # ... slid across towards the emu
    far.pose(n, armL=(-166, 64, 0), neck=(-8, 0, -30))
    e = EP.emu("S8emu", ep, toward(ep, cp, -42), seed=61, face="proud")
    EP.emu_idle(e, 1, x.f(0.4), seed=5, amp=0.4, tail=0)
    key(e.body, x.f(0.45), loc=(0, 0, 1.0 * e.s))
    key(e.body, x.f(0.6), loc=(0, 0, 1.12 * e.s))                     # stands on tiptoe
    key(e.body, n, loc=(0, 0, 1.13 * e.s))
    key(e.neck, x.f(0.45), rot=(D(6), 0, D(30)))
    key(e.neck, x.f(0.6), rot=(D(-6), 0, D(36)))                      # stretches up, looks at the farmer
    key(e.head, x.f(0.6), rot=(D(-14), 0, 0))
    for side in ("L", "R"):
        key(e.legs[side], x.f(0.6), rot=(D(-6), 0, 0))
    EP.emu_faces(e, 1, n, changes=[(x.f(0.62), "happy")], seed=3)
    cam(x, [(1, (-8.3, 11.4, 1.75), (-8.5, 16.0, 1.55), 28),
            (n, (-8.6, 12.3, 1.8), (-8.5, 16.0, 1.6), 28)])
    fill("S8fill", (-7.5, 12.6, 2.6), (-8.5, 16.0, 1.7), power=200)
    FX.aim_all()


def s09(x):  # Die Bauern sind verzweifelt. — the old farmer tears his hair among feasting emus
    outdoor(truck=False)
    n = x.n
    fp = (-22.6, -15.0, GZ)
    old = EP.make_farmer("S9old", 2, fp, toward(fp, (-22.6, -20.0), 0), face="worried")
    EP.act(old, 1, n, seed=9, look=False, changes=[(x.f(0.35), "angry"), (x.f(0.7), "sad")])
    EP.tear_hair(old, 6, n, seed=2)
    fp2 = (-24.2, -13.0, GZ)
    f2 = EP.make_farmer("S9farm", 0, fp2, toward(fp2, (-22.6, -20.0), 20), face="angry")
    EP.act(f2, 1, n, seed=10, changes=[(x.f(0.6), "worried")])
    f = 4
    while f < n + 30:                                                 # shaking his fists
        f2.pose(f, armL=(-150, 0, 18), armR=(-150, 0, -18))
        f2.pose(f + 4, armL=(-135, 0, 24), armR=(-135, 0, -24))
        f += 8
    emus_feeding("S9e", [(-20.8, -14.4, D(60)), (-21.3, -12.4, D(-150)), (-20.5, -16.3, D(-30)),
                         (-25.8, -15.2, D(110))], n, seed=9, faces=("happy", "calm", "cheeky"))
    cam(x, [(1, (-22.4, -20.2, 1.95), (-22.7, -15.0, 1.6), 26),
            (n, (-22.6, -19.0, 2.0), (-22.8, -15.0, 1.65), 28)])
    fill("S9fill", (-21.5, -18.5, 2.8), (-22.6, -15.0, 1.8), power=200)
    FX.aim_all()


def s10(x):  # Also schickt die Regierung — in the capital the official points at the red X on the map
    W.mood("office")
    K.only("LOC_office")
    n = x.n
    ox, oy, _ = W.OFFICE
    cp = (ox + 1.2, oy - 2.2)
    op = (ox + 0.9, oy + 2.8, GZ)
    off = EP.make_official(op, toward(op, cp, -38), face="determined")
    f_p = x.f(0.25)
    EP.act(off, 1, n, seed=11, look=False, changes=[(x.f(0.5), "talk"), (x.f(0.75), "angry")])
    off.pose(f_p - 6, armR=(-30, 0, -6))
    off.pose(f_p, armR=(-112, 0, -62), neck=(-6, 0, 24))               # points at the X behind him
    off.pose(n, armR=(-110, 0, -64), neck=(-6, 0, 26))
    f = x.f(0.5)
    while f < n + 20:                                                 # thumps the desk with his left fist
        off.pose(f, armL=(-55, 0, -6))
        off.pose(f + 4, armL=(-30, 0, -3))
        f += 8
    FX.say(None, "ARMEE!", x.f(0.55), anchor=(ox + 1.6, oy + 2.6, 2.75), size=0.3, hold=20)
    cam(x, [(1, (ox + 1.2, oy - 2.2, 1.9), (ox + 0.1, oy + 2.9, 1.95), 24),
            (n, (ox + 1.0, oy - 1.4, 1.95), (ox + 0.2, oy + 2.9, 1.95), 24)])
    fill("S10fill", (ox + 1.5, oy - 1.0, 2.6), (ox + 0.9, oy + 2.8, 1.9), power=200)
    FX.aim_all()


def s11(x):  # die Armee: einen Major, — the army truck races down the track, the Major standing in the cab
    outdoor()
    n = x.n
    p0, p1 = (W.TRACK_X, 18.0, 0.0), (W.TRACK_X, 3.0, 0.0)
    W.truck_drive(1, n, p0, p1, bounce=0.05, seed=3)
    maj, drv, tr = truck_crew(n)
    K.point(maj, x.f(0.45), side="R", up=10, hold_to=n)
    tr2 = EP.make_soldier("S11tr", 0, (0, 0, 0), 0.0, face="determined")
    on_truck(tr2, "trayR")
    EP.act(tr2, 1, n, seed=12)
    tr2.pose(1, armL=(-30, 0, 30), armR=(-30, 0, -30))
    pts = [(W.TRACK_X + random.Random(k).uniform(-1.2, 1.2), 20.0 - k * 1.1, 0.05) for k in range(12)]
    W.dust_puffs("S11dust", pts, 1, every=3, seed=3, size=0.12)
    cam(x, [(1, (9.6, -4.0, 1.1), (8.0, 8.0, 2.1), 26),
            (n, (9.5, -5.2, 1.2), (8.0, 4.5, 2.0), 26)])
    fill("S11fill", (9.0, -1.0, 3.0), (8.0, 4.0, 2.2), power=300)
    FX.aim_all()


def s12(x):  # zwei Soldaten und zwei Maschinengewehre. — the guns go up, the Major raises his binoculars
    outdoor()
    n = x.n
    g1, g2 = (-14.5, -26.2, 0.0), (-11.0, -26.2, 0.0)
    aim = (-18.0, -42.0)
    gun1 = W.machine_gun("S12gun1", g1, toward(g1, aim))
    W.machine_gun("S12gun2", g2, toward(g2, aim))
    sw1 = bpy.data.objects.get("S12gun1_swivel")
    if sw1 is not None:                                               # soldier A swings his gun round
        key(sw1, 1, rot=(0, 0, D(-35)))
        key(sw1, x.f(0.6), rot=(0, 0, D(3)))
        key(sw1, n, rot=(0, 0, 0))
    drum = bpy.data.objects.get("S12gun2_drum")
    sa_p = (-14.2, -25.3, GZ)
    sa = EP.make_soldier("S12a", 0, sa_p, toward(sa_p, aim), face="determined")
    EP.act(sa, 1, n, seed=13, look=False)
    sa.pose(1, armL=(-62, 0, -14), armR=(-62, 0, 14), neck=(8, 0, 0))   # hands on the grips
    sb_p = (-10.6, -25.2, GZ)
    sb = EP.make_soldier("S12b", 1, sb_p, toward(sb_p, aim, 20), face="determined")
    f_d = x.f(0.55)
    EP.act(sb, 1, n, seed=14, look=False, changes=[(f_d + 4, "smile")])
    sb.pose(1, armL=(-150, 0, -18), armR=(-150, 0, 18))                # the drum magazine above his head ...
    sb.pose(f_d, armL=(-80, 0, -18), armR=(-80, 0, 18))                # ... slapped onto the gun
    sb.pose(n, armL=(-40, 0, -8), armR=(-40, 0, 8))
    if drum is not None:
        key(drum, 1, loc=(0.25, 0.65, 1.35))
        key(drum, f_d, loc=(0, -0.02, 0.15))
        smooth(drum)
    maj_p = (-12.6, -24.5, GZ)
    maj = EP.make_major(maj_p, toward(maj_p, (-12.6, -32.0), 0), face="proud")
    EP.act(maj, 1, n, seed=15, look=False)
    EP.binoculars_up(maj, x.f(0.4), hold_to=n, scan=10)
    cam(x, [(1, (-8.6, -31.2, 1.6), (-12.4, -25.0, 1.55), 24),
            (n, (-9.6, -30.6, 1.75), (-12.4, -25.0, 1.6), 24)])
    fill("S12fill", (-9.0, -29.0, 3.0), (-12.6, -25.4, 1.6), power=300)
    FX.aim_all()
    return gun1


def s13(x):  # Aber die Emus sind schlauer. — an emu winks into the lens, idea bulb; the army behind it
    outdoor()
    n = x.n
    ep = (-13.6, -31.6, GZ)
    cp = (-13.9, -34.6)
    e = EP.emu("S13emu", ep, toward(ep, cp, 0), seed=71, face="proud")
    EP.emu_idle(e, 1, n, seed=6, amp=0.3)
    f_w = x.f(0.45)
    EP.emu_faces(e, 1, n, changes=[(f_w, "wink"), (f_w + 10, "cheeky")], seed=5)
    key(e.head, f_w, rot=(D(-8), D(-16), 0))
    EP.emu_bulb(e, f_w - 2, hold_=40)
    for k, gp in enumerate(((-14.3, -26.2, 0.0), (-11.9, -26.2, 0.0))):
        W.machine_gun(f"S13gun{k}", gp, toward(gp, (-18.0, -42.0)))
    for k, (px, py) in enumerate(((-14.0, -25.3), (-11.6, -25.2))):
        s = EP.make_soldier(f"S13s{k}", k, (px, py, GZ), toward((px, py), (-18.0, -42.0)), face="determined")
        EP.act(s, 1, n, seed=16 + k)
        s.pose(1, armL=(-62, 0, -14), armR=(-62, 0, 14))
    maj = EP.make_major((-12.6, -24.5, GZ), SOUTH, face="proud")
    EP.act(maj, 1, n, seed=18, look=False)
    EP.binoculars_up(maj, 6, hold_to=n, scan=14)
    cam(x, [(1, (-13.75, -34.9, 2.0), (-13.6, -31.5, 1.6), 30),
            (n, (-13.7, -34.3, 2.0), (-13.6, -31.5, 1.6), 32)])
    fill("S13fill", (-13.0, -33.8, 2.4), (-13.6, -31.6, 1.8), power=140)
    FX.aim_all()


def s14(x):  # Sie laufen nicht in einer — the Major scans the stubble with his binoculars
    outdoor()
    n = x.n
    mp = (-12.6, -24.5, GZ)
    maj = EP.make_major(mp, SOUTH, face="determined")
    EP.act(maj, 1, n, seed=19, look=False, changes=[(x.f(0.75), "worried")])
    EP.binoculars_up(maj, 6, hold_to=n, scan=26)
    for k, (px, py) in enumerate(((-14.2, -25.3), (-10.6, -25.2))):
        W.machine_gun(f"S14gun{k}", (px - 0.3, py - 0.9, 0.0), toward((px, py), (-18.0, -42.0)))
        s = EP.make_soldier(f"S14s{k}", k, (px, py, GZ), toward((px, py), (-18.0, -42.0)), face="neutral")
        EP.act(s, 1, n, seed=20 + k, changes=[(x.f(0.6), "worried")])
    cam(x, [(1, (-11.6, -28.4, 1.85), (-12.5, -24.6, 1.8), 28),
            (n, (-13.4, -28.3, 1.95), (-12.6, -24.6, 1.85), 28)])
    fill("S14fill", (-12.0, -27.4, 2.6), (-12.6, -24.5, 1.9), power=180)
    FX.aim_all()


def s15(x):  # großen Herde, sondern in kleinen Gruppen, — high wide shot: small groups all over the stubble
    outdoor()
    n = x.n
    for gi, g in enumerate(W.EMU_GROUPS):
        r = random.Random(gi)
        k_n = 3 + gi % 2
        spots = [(g[0] + math.cos(a) * 1.3, g[1] + math.sin(a) * 1.3, r.uniform(0, 6.28))
                 for a in [2 * math.pi * k / k_n + r.uniform(-0.3, 0.3) for k in range(k_n)]]
        emus_feeding(f"S15g{gi}_", spots, n, seed=30 + gi)
    EP.emu_herd("S15w", 3, (-34.0, -33.0, GZ), (1.2, 1.0), (-28.0, -36.0, GZ), 1, n, seed=35, step=9)
    for k, gp in enumerate(((-14.5, -26.2, 0.0), (-11.0, -26.2, 0.0))):
        W.machine_gun(f"S15gun{k}", gp, toward(gp, (-18.0, -42.0)))
    maj = EP.make_major((-12.6, -24.5, GZ), SOUTH, face="worried")
    EP.act(maj, 1, n, seed=21, look=False)
    EP.binoculars_up(maj, 4, hold_to=n, scan=20)
    for k, (px, py) in enumerate(((-14.2, -25.3), (-10.6, -25.2))):
        s = EP.make_soldier(f"S15s{k}", k, (px, py, GZ), SOUTH, face="worried")
        EP.act(s, 1, n, seed=22 + k)
    cam(x, [(1, (-12.0, -68.0, 17.0), (-17.0, -45.0, 0.0), 22),
            (n, (-13.5, -64.5, 14.5), (-17.0, -44.0, 0.0), 22)], hh=0)
    FX.aim_all()


def s16(x):  # und sobald es knallt, — a soft pop from far away: dust puffs in the dirt, the emus jump
    outdoor()
    n = x.n
    gc = W.EMU_GROUPS[0]
    f_k = x.fw("knallt", d=0.6)
    grp = []
    for k, (dx, dy, rz) in enumerate(((-0.9, 0.3, 160), (0.8, 0.6, 210), (0.1, -0.7, 10), (1.6, -0.5, 300))):
        e = EP.emu(f"S16e{k}", (gc[0] + dx, gc[1] + dy, GZ), D(rz), seed=80 + k, face="calm")
        EP.emu_peck(e, 1, f_k - 4, every=12, seed=k)
        EP.emu_jump(e, f_k + 1 + k, h=0.4)
        key(e.neck, f_k + 1 + k, rot=(D(-14), 0, 0))
        key(e.head, f_k + 1 + k, rot=(D(-6), 0, 0))
        EP.emu_beak(e, f_k + 1 + k, open_=True)
        EP.emu_faces(e, 1, n, changes=[(f_k + 1 + k, "surprised")], seed=k, blink=False)
        grp.append(e)
    spots = [(gc[0] + 2.6, gc[1] + 2.4, 0.08), (gc[0] - 3.0, gc[1] + 3.2, 0.08), (gc[0] + 3.4, gc[1] - 1.2, 0.08),
             (gc[0] - 3.4, gc[1] - 1.8, 0.08), (gc[0] + 0.6, gc[1] + 4.0, 0.08)]
    W.dust_puffs("S16dust", spots, f_k, every=2, seed=6)
    for k, gp in enumerate(((-14.5, -26.2, 0.0), (-11.0, -26.2, 0.0))):
        W.machine_gun(f"S16gun{k}", gp, toward(gp, gc))
    FX.puff((-14.5 + 0.3, -27.3, 0.85), f_k - 2, n=4, color="#F2EEE4", size=0.1)   # soft smoke at the muzzle
    for k, (px, py) in enumerate(((-14.2, -25.3), (-10.6, -25.2))):
        s = EP.make_soldier(f"S16s{k}", k, (px, py, GZ), toward((px, py), gc), face="determined")
        EP.act(s, 1, n, seed=24 + k)
        s.pose(1, armL=(-62, 0, -14), armR=(-62, 0, 14))
    cam(x, [(1, (-22.4, -44.2, 1.3), (-23.6, -37.0, 1.35), 26),
            (n, (-22.9, -43.4, 1.45), (-23.7, -37.0, 1.45), 26)])
    if f_k + 2 < n:
        K.shake(bpy.data.objects.get("Cam_target"), f_k, min(n, f_k + 8), amp=0.04)
    fill("S16fill", (-22.0, -42.0, 2.6), (-24.0, -38.0, 1.5), power=250)
    FX.aim_all()


def s17(x):  # rennen sie in alle Richtungen davon, — emus sprint in every direction
    outdoor()
    n = x.n
    g2, g3 = W.EMU_GROUPS[1], W.EMU_GROUPS[2]
    EP.emu_scatter("S17a", 9, g2, 2, n, seed=5, r0=1.8, r1=13.0)
    EP.emu_scatter("S17b", 5, g3, 4, n, seed=6, r0=1.4, r1=10.0)
    W.dust_puffs("S17dust", [(g2[0] + 2.8, g2[1] + 3.0, 0.08), (g2[0] - 3.5, g2[1] + 1.0, 0.08),
                             (g3[0] - 2.5, g3[1] - 2.8, 0.08)], 1, every=3, seed=7)
    cam(x, [(1, (-9.8, -52.5, 4.8), (-11.0, -42.0, 0.8), 24),
            (n, (-10.4, -51.0, 6.0), (-11.0, -41.5, 0.6), 22)])
    fill("S17fill", (-10.0, -48.0, 4.0), (-12.0, -42.0, 1.2), power=300)
    FX.aim_all()


def s18(x):  # fast fünfzig Kilometer pro Stunde schnell. — racing backwards in front of a sprinting emu
    outdoor()
    n = x.n
    p0, p1 = (8.0, -30.0, GZ), (8.0, -52.0, GZ)
    e = EP.emu("S18run", p0, SOUTH, seed=91, face="determined")
    EP.emu_run(e, 1, n, p0, p1, step=4, run=True, lean=44)
    EP.emu_faces(e, 1, n, changes=[(x.f(0.6), "happy")], seed=6)
    for k, (dx, dy) in enumerate(((-1.6, 4.0), (1.5, 6.5), (-0.6, 9.0))):
        b = EP.emu(f"S18b{k}", (8.0 + dx, -30.0 + dy, GZ), SOUTH, seed=92 + k, face="happy")
        EP.emu_run(b, 1, n, (8.0 + dx, -30.0 + dy, GZ), (8.0 + dx, -52.0 + dy, GZ), step=4, run=True)
    c, t = cam(x, [(1, (8.5, -34.6, 1.45), (8.0, -29.4, 1.35), 26),
                   (n, (8.5, -56.6, 1.5), (8.0, -51.4, 1.4), 26)], ease=False, hh=0.03)
    FX.speed_lines(c, 1, n)
    FX.say(None, "50 km/h!", x.f(0.3), anchor=(8.0, -40.2, 2.75), size=0.36, hold=int(n * 0.6))
    key(bpy.data.objects.get(f"say{FX._SAY_N[0]}"), x.f(0.3), loc=(8.0, -36.6, 2.75))
    key(bpy.data.objects.get(f"say{FX._SAY_N[0]}"), n, loc=(8.0, -51.5, 2.75))
    linear(bpy.data.objects.get(f"say{FX._SAY_N[0]}"))
    fill("S18fill", (8.5, -38.0, 2.4), (8.0, -36.0, 1.5), power=220)
    FX.aim_all()


def s19(x):  # Die Soldaten jagen ihnen sogar — the soldiers jump onto the truck, the Major points: go!
    outdoor()
    n = x.n
    tp, tp1 = (W.TRACK_X, -21.0, 0.0), (W.TRACK_X, -24.5, 0.0)
    f_go = x.f(0.75)
    W.truck_drive(f_go, n, tp, tp1, bounce=0.04, seed=4)
    key(bpy.data.objects.get(TRUCK), 1, loc=tp, rot=(0, 0, 0))
    maj, drv, tr = truck_crew(n, major_face="angry", tray="trayR")
    K.point(maj, x.f(0.35), side="R", up=15, hold_to=n)
    FX.say(maj, "LOS!", x.f(0.4), anchor=(W.TRACK_X - 0.6, -22.4, 3.45), size=0.24, hold=18)
    sx, sy, sz = W.TRUCK_SEATS["trayL"]
    seat = (tp[0] + sx, tp[1] + sy, tp[2] + sz)
    jp = EP.make_soldier("S19jump", 0, (W.TRACK_X + 1.7, -19.0, GZ), D(-90), face="determined")
    EP.act(jp, 1, n, seed=27)
    f_j = x.f(0.3)
    K.climb(jp, 1, f_j, (W.TRACK_X + 1.7, -19.0, GZ), (W.TRACK_X + 1.4, -19.3, 0.7))
    key(jp.root, f_j + 6, loc=seat, rot=(0, 0, D(-90)))               # over the side planks into the tray
    key(jp.root, f_go, loc=seat, rot=(0, 0, 0))
    ext = 30                                                          # then rides along with the truck (same
    v = (tp1[1] - tp[1]) / max(1, n - f_go)                           # straight move as truck_drive, past the cut)
    key(jp.root, n + ext, loc=(seat[0], seat[1] + v * (n + ext - f_go), seat[2]), rot=(0, 0, 0))
    linear(jp.root)
    jp.pose(f_j + 6, armL=(-30, 0, 30), armR=(-30, 0, -30))
    tray_gun = W.machine_gun("S19gun", W.TRUCK_SEATS["gun"], D(90), parent=bpy.data.objects.get(f"{TRUCK}_body"))
    EP.emu_herd("S19e", 4, (W.TRACK_X + 3.0, -34.0, GZ), (2.0, 1.5), (W.TRACK_X + 6.0, -44.0, GZ), 1, n, seed=40,
                step=5, run=True, face="cheeky")
    cam(x, [(1, (11.6, -28.4, 2.3), (8.2, -21.2, 1.9), 24),
            (n, (12.2, -30.2, 2.4), (8.0, -23.6, 1.9), 24)])
    fill("S19fill", (10.6, -26.0, 3.2), (8.4, -21.5, 2.0), power=300)
    FX.aim_all()
    return tray_gun


def s20(x):  # mit einem Lastwagen hinterher. — the truck chases emus across the ploughed paddock
    outdoor()
    n = x.n
    p0, p1 = (15.5, -25.0, 0.0), (17.0, -38.0, 0.0)
    W.truck_drive(1, n, p0, p1, bounce=0.1, seed=5)
    maj, drv, tr = truck_crew(n, major_face="determined")
    K.point(maj, 3, side="R", up=8, hold_to=n)
    W.machine_gun("S20gun", W.TRUCK_SEATS["gun"], D(90), parent=bpy.data.objects.get(f"{TRUCK}_body"))
    for k in range(6):
        r = random.Random(k)
        a = (16.5 + r.uniform(-3, 3), -31.0 - r.uniform(0, 4), GZ)
        b = (a[0] + r.uniform(-4, 4), a[1] - 16.0, GZ)
        e = EP.emu(f"S20e{k}", a, SOUTH, seed=100 + k, face="happy")
        EP.emu_run(e, 1, n, a, b, step=4, run=True)
        EP.emu_faces(e, 1, n, seed=k)
    W.dirt_spray("S20dirt", (16.5, -24.0, 0.1), 1, n, (0.0, 1.0), n=18, seed=2)
    cam(x, [(1, (22.5, -33.0, 1.4), (16.0, -27.5, 1.5), 24),
            (n, (22.6, -42.5, 1.6), (17.0, -38.4, 1.7), 24)], hh=0.03)
    fill("S20fill", (21.0, -32.0, 3.0), (16.2, -30.0, 1.8), power=300)
    FX.aim_all()


def s21(x):  # Vergeblich. Auf dem holprigen Feld — the truck bounces wildly over the furrows
    outdoor()
    n = x.n
    p0, p1 = (20.0, -36.5, 0.0), (20.6, -45.0, 0.0)
    W.truck_drive(1, n, p0, p1, bounce=0.2, seed=6)
    maj, drv, tr = truck_crew(n, major_face="shock")
    EP.act(maj, 1, n, seed=30, look=False, changes=[(x.f(0.5), "angry")])
    f = 1
    while f < n + 30:                                                 # everyone thrown about
        for ch, a in ((maj, 8), (tr, 12)):
            key(ch.hips, f, loc=(0, 0, 0.72 * ch.s + (0.06 if (f // 3) % 2 else 0.0)), rot=(D(a * ((f // 3) % 2 - 0.5)),
                                                                                           0, 0))
        f += 3
    for k, (sx, dy) in enumerate(((-1, 0.0), (1, 1.2), (-1, 2.5), (1, -1.0))):
        a = (20.3 + sx * 2.5, -44.0 - dy, GZ)
        b = (a[0] + sx * 9.0, a[1] - 4.0, GZ)
        e = EP.emu(f"S21e{k}", a, SOUTH, seed=110 + k, face="happy")
        EP.emu_run(e, 1, n, a, b, step=4, run=True)
        key(e.neck, x.f(0.5), rot=(D(30), 0, D(sx * 50)))            # looking back at the truck, laughing
        EP.emu_beak(e, x.f(0.5), True)
        EP.emu_faces(e, 1, n, seed=k)
    cam(x, [(1, (21.4, -50.5, 1.1), (20.2, -41.0, 2.0), 26),
            (n, (21.8, -52.0, 1.2), (20.6, -46.0, 1.9), 26)], hh=0.04)
    fill("S21fill", (21.0, -47.0, 3.0), (20.4, -42.0, 2.0), power=300)
    FX.aim_all()


def s22(x):  # kommt der Lastwagen nicht mit. — a wheel spins in a furrow, a soldier pushes, emus stroll past
    outdoor()
    n = x.n
    tp = (21.5, -44.0, 0.0)
    W.truck_stuck(1, n, tp, 0.0, seed=7)
    maj, drv, tr = truck_crew(n, major_face="angry")
    EP.act(maj, 1, n, seed=31, look=False, changes=[(x.f(0.55), "sad")])
    maj.pose(x.f(0.55), armL=(-90, 0, -40), armR=(-90, 0, 40), neck=(14, 0, 0))   # gives up, head down
    W.dirt_spray("S22dirt", (21.5 - 0.88, -44.0 + 1.4, 0.1), 1, n, (0.0, 1.0), n=26, seed=3)
    W.dirt_spray("S22dirtb", (21.5 + 0.88, -44.0 + 1.4, 0.1), 2, n, (0.2, 1.0), n=20, seed=4)
    pp = (21.6, -40.7, GZ)
    pu = EP.make_soldier("S22push", 1, pp, SOUTH, face="worried")
    EP.act(pu, 1, n, seed=32, look=False)
    key(pu.hips, 1, rot=(D(24), 0, 0))
    pu.pose(1, armL=(-85, 0, -6), armR=(-85, 0, 6), legL=(-20, 0, 0), legR=(22, 0, 0))
    FX.sweat(pu, 4, n, seed=2)
    for k, (ax, ay, bx, by, fc) in enumerate(((25.2, -40.0, 24.6, -48.5, "cheeky"), (18.2, -40.5, 18.6, -48.0, "wink"),
                                             (24.0, -38.5, 23.8, -47.0, "happy"))):
        e = EP.emu(f"S22e{k}", (ax, ay, GZ), SOUTH, seed=120 + k, face=fc)
        EP.emu_run(e, 1, n, (ax, ay, GZ), (bx, by, GZ), step=9, run=False)
        key(e.neck, x.f(0.5), rot=(D(14), 0, D(60 if ax < 21 else -60)))  # a look at the stuck truck
        EP.emu_faces(e, 1, n, seed=k)
    cam(x, [(1, (28.2, -45.6, 2.1), (22.0, -43.3, 1.8), 24),
            (n, (27.6, -46.6, 2.2), (22.0, -43.7, 1.8), 24)])
    fill("S22fill", (26.0, -44.0, 3.0), (21.8, -44.0, 1.8), power=300)
    FX.aim_all()


def s23(x):  # Nach nur einer Woche — the calendar flips 2..8 November, the Major reads a telegram
    outdoor()
    n = x.n
    cx, cy, cz = W.CAL_POS
    pages = [decal(f"S23cal{d}", f"em_cal{d}.png", (0.5, 0.6), (cx, cy + 0.02, cz), rough=0.8) for d in range(2, 9)]
    step = max(3, int(n * 0.55) // 7)
    for k, pg in enumerate(pages):
        key_visible(pg, 0, k == 0)
        if k:
            key_visible(pages[k - 1], 1 + k * step, False)
            key_visible(pg, 1 + k * step, True)
            fl = decal(f"S23fly{k}", f"em_cal{k + 1}.png", (0.5, 0.6), (cx, cy - 0.01, cz))
            key_visible(fl, 0, False)
            key_visible(fl, 1 + k * step, True)
            K.fly(fl, 1 + k * step, 1 + k * step + 14, (cx, cy - 0.01, cz), (cx + 1.2, cy - 1.4, 0.05), arc=0.6)
            key(fl, 1 + k * step, rot=(0, 0, 0))
            key(fl, 1 + k * step + 14, rot=(D(-80), D(40), D(60)))
    mp = (20.0, 15.4, GZ)
    maj = EP.make_major(mp, toward(mp, (21.0, 10.8), 10), face="neutral")
    f_r = x.f(0.6)
    EP.act(maj, 1, n, seed=33, look=False, changes=[(f_r, "shock"), (f_r + 10, "sad")])
    tg = sheet(maj, "S23tel", "em_telegram.png", 0.3, 0.22, side="R", arm_x=-62, arm_z=18)
    maj.pose(f_r, armR=(-66, 0, 20), neck=(12, 0, 0))
    sp = (18.6, 14.6, GZ)
    s = EP.make_soldier("S23msg", 1, sp, toward(sp, mp), face="worried")
    EP.act(s, 1, n, seed=34)
    EP.salute(s, 6, hold_to=n)
    cam(x, [(1, (21.0, 10.8, 1.9), (20.5, 14.8, 1.75), 28),
            (n, (20.8, 11.6, 1.95), (20.3, 15.0, 1.8), 30)])
    fill("S23fill", (21.4, 12.0, 2.8), (20.2, 15.0, 1.8), power=200)
    FX.aim_all()
    return tg


def s24(x):  # holt die Regierung die Soldaten zurück, — loading up the truck; emus wave goodbye
    outdoor()
    n = x.n
    tp = W.TRUCK_PARK
    ap0, ap1 = (15.8, 18.6, GZ), (13.4, 20.6, GZ)
    a = EP.make_soldier("S24a", 0, ap0, LR(ap0, ap1), face="sad")
    EP.act(a, 1, n, seed=35, look=False)
    a.walk(1, int(n * 0.8), ap0, ap1, step_frames=9)
    crate = W.TT_crate("S24crate", (0, 0, 0), 0.0, None, s=0.7)
    hold(a, crate, "L", loc=(0.35, -0.3, -0.7), rot=(D(60), 0, D(-10)))
    for f in range(1, n + 40, 4):
        a.pose(f, armL=(-60, 0, -30), armR=(-60, 0, 30))
    b_p = (11.6, 20.6, GZ)
    b = EP.make_soldier("S24b", 1, b_p, D(-120), face="sad")
    EP.act(b, 1, n, seed=36, look=False)
    gun = W.machine_gun("S24gun", (0, 0, 0), 0.0, legs=False)
    hold(b, gun, "R", loc=(0.3, 0.0, -0.95), rot=(D(150), 0, D(90)))
    b.pose(1, armL=(-100, 0, -30), armR=(-100, 0, 30))
    b.pose(x.f(0.7), armL=(-150, 0, -30), armR=(-150, 0, 30))        # lifts it into the tray
    b.pose(n, armL=(-152, 0, -30), armR=(-152, 0, 30))
    for k, (ex, ey, fc) in enumerate(((15.2, 12.9, "cheeky"), (16.0, 13.9, "happy"), (14.0, 13.4, "proud"))):
        e = EP.emu(f"S24e{k}", (ex, ey, GZ), toward((ex, ey), (13.0, 19.0), 0), seed=130 + k, face=fc)
        EP.emu_idle(e, 1, n, seed=k)
        EP.emu_faces(e, 1, n, seed=k)
        if k == 1:                                                    # waves goodbye with one wing
            f = 3
            while f < n + 20:
                key(e.wings["R"], f, rot=(0, D(70), 0))
                key(e.wings["R"], f + 4, rot=(0, D(30), 0))
                f += 8
    cam(x, [(1, (17.4, 9.6, 2.1), (13.8, 16.2, 1.6), 26),
            (n, (16.6, 9.9, 2.2), (13.6, 16.6, 1.6), 26)])
    fill("S24fill", (16.0, 12.0, 3.0), (13.5, 17.5, 1.8), power=300)
    FX.aim_all()
    return tp


def s25(x):  # und die Zeitungen — the newsboy waves the paper: EMUS BESIEGEN ARMEE!
    outdoor()
    n = x.n
    bp = (-27.4, 12.6, GZ)
    boy = EP.make_newsboy(bp, toward(bp, (-27.8, 9.6), -12), face="excited")
    EP.act(boy, 1, n, seed=37, look=False, changes=[(x.f(0.3), "talk"), (x.f(0.55), "excited")])
    f = 1
    k = 0
    while f < n + 30:                                                 # waves the paper up and down
        EP.paper_pose(boy, f, -118 if k % 2 else -126, arm_z=-8)
        k += 1
        f += 5
    FX.say(boy, "EXTRABLATT!", x.f(0.15), anchor=(-26.9, 12.2, 2.05), size=0.16, hold=24)
    cam(x, [(1, (-27.6, 9.4, 1.5), (-27.45, 12.4, 1.2), 30),
            (n, (-27.6, 10.2, 1.55), (-27.45, 12.4, 1.2), 33)], hh=0.015)
    fill("S25fill", (-27.0, 10.4, 2.2), (-27.4, 12.6, 1.5), power=140)
    FX.aim_all()


def s26(x):  # lachen über die Armee. — farmers (and an emu) laugh over their newspapers
    outdoor()
    n = x.n
    cp = (-30.6, 9.2)
    readers = []
    for k, (px, py, kk, side) in enumerate(((-31.55, 13.1, 0, "L"), (-29.65, 12.9, 1, "R"))):
        f = EP.make_farmer(f"S26f{k}", kk, (px, py, GZ), toward((px, py), cp, 15 if k == 0 else -15), face="smile")
        EP.act(f, 1, n, seed=38 + k, look=False, changes=[(3 + k * 2, "laugh")], blink=False)
        f.paper = sheet(f, f"S26p{k}", "em_news.png", 0.42, 0.56, side=side, arm_x=-62,
                        arm_z=(-25 if side == "L" else 25))
        fr = 2 + k
        j = 0
        while fr < n + 30:                                            # laughing: head back, shoulders shaking
            f.pose(fr, neck=(-18 if j % 2 else -8, 0, 0))
            key(f.hips, fr, loc=(0, 0, 0.72 * f.s + (0.035 * f.s if j % 2 else 0.0)))
            free = "R" if side == "L" else "L"
            f.pose(fr, **{"arm" + free: (-35 if j % 2 else -15, 0, 24 if free == "R" else -24)})
            j += 1
            fr += 4
        readers.append(f)
    ep = (-30.6, 13.6, GZ)
    e = EP.emu("S26emu", ep, toward(ep, cp, 0), seed=141, face="happy")
    EP.emu_idle(e, 1, n, seed=3, look=False)
    f = 2
    while f < n + 30:                                                 # the emu laughs along, beak flapping
        key(e.neck, f, rot=(D(-6), 0, 0))
        key(e.neck, f + 3, rot=(D(6), 0, 0))
        EP.emu_beak(e, f, True)
        EP.emu_beak(e, f + 3, False)
        f += 6
    cam(x, [(1, (-30.4, 9.0, 1.9), (-30.6, 13.1, 1.65), 22),
            (n, (-30.75, 9.4, 1.95), (-30.6, 13.1, 1.7), 22)])
    fill("S26fill", (-30.0, 10.0, 2.8), (-30.6, 13.0, 1.8), power=220)
    FX.aim_all()


def s27(x):  # Der Major sagt später, die — the Major salutes with a defeated face, an emu struts past
    outdoor()
    n = x.n
    mp = (24.0, 18.4, GZ)
    cp = (24.2, 15.0)
    maj = EP.make_major(mp, toward(mp, cp, 0), face="sad")
    EP.act(maj, 1, n, seed=39, look=False, changes=[(x.f(0.5), "deadpan")])
    EP.salute(maj, 8, hold_to=n, slack=0.6)
    for k, (px, py) in enumerate(((23.0, 19.0), (25.0, 19.0))):
        s = EP.make_soldier(f"S27s{k}", k, (px, py, GZ), toward((px, py), cp, 0), face="sad")
        EP.act(s, 1, n, seed=40 + k)
        EP.salute(s, 10 + k * 2, hold_to=n, slack=0.8)
    e0, e1 = (27.6, 20.3, GZ), (20.0, 20.3, GZ)
    e = EP.emu("S27emu", e0, WEST, seed=151, face="proud")
    EP.emu_run(e, 1, n, e0, e1, step=9, run=False)
    EP.emu_faces(e, 1, n, changes=[(x.f(0.5), "cheeky")], seed=2)
    key(e.neck, x.f(0.5), rot=(D(4), 0, D(55)))                       # glances at the camera while strutting
    cam(x, [(1, (24.3, 14.6, 2.0), (24.0, 18.4, 1.8), 28),
            (n, (24.2, 15.4, 2.05), (24.0, 18.4, 1.85), 30)])
    fill("S27fill", (25.0, 15.6, 2.8), (24.0, 18.4, 1.9), power=200)
    FX.aim_all()


def s28(x):  # Emus seien so unverwundbar wie Panzer. — thought bubble: a toy tank with an emu on it
    outdoor()
    n = x.n
    mp = (24.0, 18.4, GZ)
    cp = (24.5, 15.2, 2.2)
    maj = EP.make_major(mp, toward(mp, cp, 0), face="worried")
    EP.act(maj, 1, n, seed=42, look=False, changes=[(x.f(0.55), "sad")])
    maj.pose(1, armR=(-60, 0, 30), neck=(-10, 0, 10))                 # hand on the chin, thinking ...
    maj.pose(n, armR=(-62, 0, 32), neck=(-12, 0, 14))
    bc = (25.15, 18.2, 2.85)                                          # the bubble, up to the right of his hat
    rz = toward(bc, cp)
    bub = decal("S28bub", "em_bubble.png", (1.1, 0.88), bc, rot=(0, 0, rz), rough=0.9)
    for k, (dot, r) in enumerate((((24.36, 18.25, 2.24), 0.04), ((24.5, 18.25, 2.35), 0.055))):
        C.sphere(f"S28dot{k}", r, dot, mat("#FFFFFF", rough=0.8))
    f_b = x.f(0.15)
    for o in [bub] + [bpy.data.objects.get(f"S28dot{k}") for k in range(2)]:
        key_visible(o, 0, False)
        key_visible(o, f_b, True)
    key(bub, f_b, scale=(0.05, 0.05, 0.05))
    key(bub, f_b + 5, scale=(1.1, 1.1, 1.1))
    key(bub, f_b + 8, scale=(1.0, 1.0, 1.0))
    tk_p = (bc[0] - math.sin(rz) * 0.12, bc[1] + math.cos(rz) * 0.12 - 0.3, bc[2] - 0.32)
    tank = W.toy_tank("S28tank", tk_p, rz + D(-30), s=0.36)
    mini = EP.emu("S28mini", (0, 0, 0.0), 0.0, seed=161, s=0.3, face="proud")
    tur = bpy.data.objects.get("S28tank_turret")
    mini.root.parent = tur if tur is not None else tank                # sticks out of the hatch, turns with it
    mini.root.location = (0.0, 0.03, -0.12)
    EP.emu_idle(mini, 1, n, seed=4)
    if tur is not None:
        key(tur, 1, rot=(0, 0, D(-25)))
        key(tur, n, rot=(0, 0, D(25)))
    for o in [tank] + list(tank.children_recursive):
        key_visible(o, 0, False)
        key_visible(o, f_b + 3, True)
    key(tank, f_b + 3, loc=(tk_p[0], tk_p[1], tk_p[2] + 0.3), scale=(0.05, 0.05, 0.05))
    key(tank, f_b + 9, loc=tk_p, scale=(1.0, 1.0, 1.0))
    sparks = FX.sparkles((tk_p[0], tk_p[1] - 0.2, tk_p[2] + 0.3), x.f(0.6), n=8, spread=0.3, size=0.03)
    cam(x, [(1, (24.75, 14.2, 2.0), (24.5, 18.3, 2.05), 26),
            (n, (24.65, 14.7, 2.05), (24.5, 18.3, 2.05), 26)])
    fill("S28fill", (25.0, 16.0, 3.0), (24.0, 18.4, 2.2), power=200)
    FX.aim_all()
    return sparks


def s29(x):  # Folge uns, um schlauer zu werden, — emus march in single file towards the lens
    outdoor()
    n = x.n
    line = []
    for k in range(7):
        p0 = (W.TRACK_X + (0.25 if k % 2 else -0.25), 3.0 + k * 1.9, GZ)
        p1 = (p0[0], p0[1] - 6.5, GZ)
        e = EP.emu(f"S29e{k}", p0, SOUTH, seed=170 + k, face="proud" if k == 0 else ("happy", "calm", "cheeky")[k % 3])
        EP.emu_run(e, 1 - k * 2, n, p0, p1, step=10, run=False, lean=4)
        EP.emu_faces(e, 1, n, seed=k)
        line.append(e)
    lead = line[0]
    f = x.f(0.4)
    while f < n + 20:                                                 # the leader beckons with its wing
        key(lead.wings["L"], f, rot=(0, D(-80), 0))
        key(lead.wings["L"], f + 5, rot=(0, D(-30), 0))
        f += 10
    EP.emu_faces(lead, 1, n, changes=[(x.f(0.45), "wink"), (x.f(0.6), "proud")], seed=9)
    cam(x, [(1, (8.4, -4.2, 1.75), (8.0, 1.8, 1.45), 26),
            (n, (8.4, -7.6, 1.8), (8.0, -2.0, 1.45), 26)])
    fill("S29fill", (9.0, -3.0, 2.6), (8.0, 1.0, 1.6), power=250)
    FX.aim_all()


def s30(x):  # und schreib in die Kommentare: — an emu writes a tally mark under EMUS on the chalk board
    outdoor()
    n = x.n
    bx, by, _ = W.BOARD
    ep = (bx + 0.85, by - 0.62, GZ)
    tgt = (bx - 0.38, by - 0.04)
    e = EP.emu("S30emu", ep, toward(ep, tgt, 0), seed=181, face="determined")
    EP.emu_idle(e, 1, n, seed=5, look=False)
    chalk = box("S30chalk", (0.03, 0.12, 0.03), (0.02, -0.33 * e.s, -0.04 * e.s), mat("#F2F0E8"), e.head, bevel=0)
    marks = []
    f = 3
    for k in range(5):
        key(e.neck, f, rot=(D(20), 0, 0))
        key(e.neck, f + 4, rot=(D(52), 0, D(4)))                     # beak to the board, a stroke
        key(e.head, f + 4, rot=(D(-38), 0, 0))
        key(e.neck, f + 7, rot=(D(48), 0, D(-4)))
        key(e.neck, f + 10, rot=(D(18), 0, 0))
        key(e.head, f + 10, rot=(D(-10), 0, 0))
        rot = (0, D(55), 0) if k == 4 else (0, 0, 0)
        loc = (bx - 0.5 + k * 0.07 if k < 4 else bx - 0.395, by - 0.055, 1.25)
        m = decal(f"S30tally{k}", "em_tally.png", (0.06, 0.24) if k < 4 else (0.06, 0.38), loc, rot=rot)
        key_visible(m, 0, False)
        key_visible(m, f + 6, True)
        marks.append(m)
        f += max(5, int(n * 0.55) // 5)
    f_t = min(n - 6, f + 2)
    key(e.neck, f_t, rot=(D(6), 0, D(-50)))                           # turns to the lens: your turn!
    key(e.head, f_t, rot=(D(-8), D(12), 0))
    EP.emu_faces(e, 1, n, changes=[(f_t, "wink")], seed=3, blink=False)
    cam(x, [(1, (bx + 0.45, by - 3.9, 1.75), (bx + 0.15, by - 0.3, 1.5), 26),
            (n, (bx + 0.35, by - 3.3, 1.8), (bx + 0.15, by - 0.3, 1.5), 26)])
    fill("S30fill", (bx + 1.0, by - 2.6, 2.6), (bx, by, 1.6), power=180)
    FX.aim_all()
    return chalk


def s31(x):  # Wer hätte bei dir gewonnen? — the champion emu flaps and squawks in front of the field
    outdoor()
    n = x.n
    ep = (7.2, -5.0, GZ)
    cp = (9.4, -9.8)
    e = EP.emu("S31champ", ep, toward(ep, cp, 0), seed=201, face="proud")
    EP.emu_flap(e, 4, n + 20, hop=0.18, every=10)
    key(e.neck, 4, rot=(D(-14), 0, 0))
    key(e.head, 4, rot=(D(-20), 0, 0))
    f = 6
    while f < n + 20:                                                 # squawks of triumph
        EP.emu_beak(e, f, True)
        EP.emu_beak(e, f + 5, False)
        f += 14
    EP.emu_faces(e, 1, n, changes=[(x.f(0.35), "happy"), (x.f(0.7), "wink")], seed=4, blink=False)
    for k, (dx, dy) in enumerate(((-2.4, 2.2), (1.4, 2.4), (-1.0, 4.4), (1.2, 5.6), (-3.2, 5.0))):
        c = EP.emu(f"S31fan{k}", (ep[0] + dx, ep[1] + dy, GZ), toward((ep[0] + dx, ep[1] + dy), cp, 0),
                   seed=210 + k, face="happy")
        f2 = 2 + k * 2
        while f2 < n + 20:
            EP.emu_jump(c, f2, h=0.3)
            f2 += 11
    maj = EP.make_major((10.4, 1.0, GZ), toward((10.4, 1.0), cp, -20), face="sad")
    EP.act(maj, 1, n, seed=44, look=False)
    maj.pose(1, neck=(18, 0, 0))
    K.confetti((ep[0], ep[1] + 1.0, 0.0), x.f(0.3), n=50, spread=3.0, seed=4, dur=50, h=4.0,
               cols=["#F2CF64", "#E8BE4A", "#F6DC80", "#D8A838", "#FFFFFF"])
    cam(x, [(1, (9.2, -9.6, 0.9), (7.3, -5.0, 1.7), 26),
            (n, (9.6, -10.6, 1.55), (7.3, -5.0, 1.75), 26)])
    fill("S31fill", (8.8, -8.6, 2.6), (7.2, -5.0, 1.8), power=220)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19,
                   s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31], no_stop_cut=True)
