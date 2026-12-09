"""CAESAR UND DIE PIRATEN: the Aegean Sea around 75 BC. The small rocky island of PHARMAKUSSA with the pirates'
camp, Caesar's Roman merchant ship, the pirates' galley, Roman warships, and far away a Roman harbour town with
a temple for the last shots. World of the video videos/01-caesar.

Layout (x = east, y = north; 1 unit = 1 m; the sea surface is z = 0):
- The ISLAND around (0, 0): a sandy BEACH (top BEACH_Z, its south edge at y = BEACH_FRONT_Y) around a flat camp
  PLATEAU (top CAMP_Z, x -21..21, y -8..16). Behind it to the north a rocky HILL with the LIGHTHOUSE (square
  stone tower with a fire on top, the landmark: seen in every camp shot that looks north).
- The CAMP (feet at GZ): CAMPFIRE (0, 3) with log seats (FIRE_SEATS), driftwood HUTS along y 8..11 (the tally
  wall is the front of the hut at TALLY), lean-to tents, Caesar's reed MAT under an awning (MAT_SPOT), the
  pirates' DICE crate (DICE_SPOT), the flat POET_ROCK, the SILVER heap on a red rug (SILVER_SPOT), amphoras,
  crates, barrels, nets, a weapon rack, olive trees, stone pines, scrub, dry grass, rocks.
- The JETTY (x = JETTY_X, y -12.5..-29, top JETTY_Z) with the PIRATE GALLEY moored east of it (PIRATE_DOCK, bow
  south); the companions' ROWBOAT in the shallows (ROWBOAT_BEACH); Caesar's MERCHANT ship at anchor offshore
  (MERCH_SEA, bow south).
- The ROMAN WARSHIPS moored at the town quay (ROMAN_DOCK, ROMAN_DOCK2); shots move ships with sail() / bob().
- The TOWN far to the north-east (TOWN, ground TOWN_Z): quay with steps (QUAY_Y), a paved PLAZA, the TEMPLE on
  its podium (steps up to TEMPLE_TOP), white houses with red roofs climbing a hill, an aqueduct, cypresses.
- Far away: islets all around, mainland hills, distant sails, round clouds, gulls. Never an empty horizon.
Ships face local -Y (bow) at rot_z = 0. Each ship has a root (position, heading) > "<name>_bob" pivot (roll,
pitch, heave) > the hull. Put people on a deck by parenting them to the bob pivot: on_deck(ch, ship, x, y).
Moods: mood("day") (bright Mediterranean morning, default), "golden" (late afternoon), "night" (clear night,
moon, the campfire and lamps lit).

    blender -b --factory-startup -P tools/blender/build_world.py -- --world caesar_pirates --out assets/blender/caesar_pirates.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, key, linear, smooth
from .rig import frustum, bumpy
from .tex import decal

D = math.radians
P = "cp_"                                   # prefix of every object and texture of this world
LOC = "LOC_cp"
SEA_Z = 0.0
BEACH_Z = 0.30
CAMP_Z = 0.60
GZ = CAMP_Z + 0.02                          # feet in the camp
BZ = BEACH_Z + 0.02                         # feet on the beach
BEACH_FRONT_Y = -14.0
CAMPFIRE = (0.0, 3.0, CAMP_Z)
FIRE_R = 2.4
FIRE_SEAT_ANGLES = [90, 140, 40, 205, 335]  # log seats around the fire (degrees, 90 = north of the fire)
SEAT_H = 0.46                               # top of a log seat above CAMP_Z
DICE_SPOT = (-5.0, -1.0, CAMP_Z)            # the crate used as a dice table
POET_ROCK = (4.0, -3.2, CAMP_Z)             # flat rock, top POET_H above CAMP_Z
POET_H = 0.45
MAT_SPOT = (-10.0, 1.5, CAMP_Z)             # centre of Caesar's reed mat (2.2 m long, north-south)
MAT_Z = CAMP_Z + 0.05                       # top of the mat
SILVER_SPOT = (7.5, 2.0, CAMP_Z)
TALLY_HUT = (-3.5, 9.5, CAMP_Z)             # hut whose front wall gets the tally marks
TALLY_WALL_Y = TALLY_HUT[1] - 1.5 - 0.06    # front face of that wall (marks go 1-2 cm in front of it)
JETTY_X = 9.0
JETTY_Z = 0.95
PIRATE_DOCK = (12.6, -22.0, 0.0)
ROWBOAT_BEACH = (-3.0, -16.4, 0.0)
MERCH_SEA = (-18.0, -60.0, 0.0)
LIGHTHOUSE = (-6.0, 36.0, 0.0)
TOWN = (300.0, 250.0, 0.0)
TOWN_Z = 1.2
QUAY_Y = 236.0                              # quay edge (water to the south)
PLAZA = (300.0, 262.0, TOWN_Z)
TEMPLE = (300.0, 292.0, TOWN_Z)             # centre of the podium
TEMPLE_Z = 4.2                              # top of the podium
TEMPLE_TOP = (300.0, 281.5, TEMPLE_Z + 0.025)  # where Caesar stands at the top of the steps (on the podium cap)
ROMAN_DOCK = (284.0, 233.6, 0.0)            # warship moored along the quay (heading east)
ROMAN_DOCK2 = (318.0, 233.6, 0.0)
SHIPS = {  # name: (length, width, deck height)
    "merchant": (12.0, 3.6, 1.3), "pirate": (14.0, 3.0, 1.0), "roman": (18.0, 3.6, 1.5), "boat": (4.2, 1.5, 0.45)}

MOODS = {
    # bright Mediterranean morning: deep blue sky, round clouds, sun from the south-east (faces turned south lit)
    "day": dict(ground="#3A7AB0", horizon="#A6DAF6", zenith="#1E6FD8", strength=1.05, sun=3.0, sun_col="#FFF2DC",
                sun_rot=(48, 30), fill=0.8, fill_col="#A8C8FF", haze=(180.0, 1400.0, 0.2, "#BCE0F6"),
                clouds=("#FFFFFF", 0.45)),
    # late afternoon: warm low sun from the south-west, peach horizon
    "golden": dict(ground="#3A6A98", horizon="#FFC88A", zenith="#3E70C8", strength=1.0, sun=3.3,
                   sun_col="#FFC27E", sun_rot=(18, -35), fill=0.65, fill_col="#9AB0FF",
                   haze=(150.0, 1200.0, 0.24, "#F4C8A0"), clouds=("#FFE0C0", 0.5)),
    # CLEAR night: deep blue sky, strong moon, fire and lamps lit (never a dark dusk)
    "night": dict(ground="#10244A", horizon="#3A5A9E", zenith="#0E1E52", strength=1.1, sun=1.6, sun_col="#BCD0FF",
                  sun_rot=(40, 25), fill=1.0, fill_col="#6A8AE0", haze=(160.0, 1000.0, 0.22, "#2E4A86"),
                  clouds=("#8A9ACA", 0.3), night=True),
}

WOOD = "#8A6038"
WOOD_D = "#5E3E22"
DRIFT = "#A89A86"                           # sun-bleached driftwood
TERRACOTTA = "#B8643A"
SAILCLOTH = "#D8CCAE"
ROCK = ["#B9AC92", "#A89C84", "#C8BCA2", "#9A8E78"]
OLIVE = ["#7A8F5A", "#8FA06A", "#6E8450"]
SCRUB = ["#6A7E44", "#7E8C4E", "#5A6E3A"]
MARBLE = "#ECE4D2"
PLASTER = ["#F2EEE4", "#EEE2C8", "#F2E2D2", "#E8DCC0", "#F4F0E8"]
ROOF = "#B8482E"
GOLD = "#E3B23C"
BRONZE = "#C8963E"


def mood(name="day"):
    """Sets the sky, sun and haze (kit.mood)."""
    K.mood(MOODS, name)


def wood(col=WOOD, rough=0.85, pscale=0.5):
    return mat(col, rough=rough, noise=0.12, pattern="planks", pscale=pscale)


def strakes(col, rough=0.6):
    """Hull planking (horizontal strakes on vertical sides)."""
    return mat(col, rough=rough, noise=0.08, pattern="siding", pscale=0.8)


def stone(col="#C8BCA2", pscale=1.4):
    return mat(col, rough=0.85, noise=0.08, pattern="bricks", pscale=pscale)


# =============================================================================== small props
def rock(name, loc, s, coll, seed=0, col=None, parent=None):
    """A rounded bumpy rock (flattened block)."""
    r = random.Random(seed)
    b = box(name, (s * r.uniform(0.9, 1.4), s * r.uniform(0.8, 1.2), s * r.uniform(0.5, 0.8)), loc,
            mat(col or r.choice(ROCK), rough=0.9, noise=0.12), parent, rot=(0, 0, r.uniform(0, 3.1)), bevel=s * 0.25,
            coll=coll)
    bumpy(b, s * 0.06, 0.5)
    return b


def amphora(name, loc, coll, s=1.0, col=TERRACOTTA, rot=(0, 0, 0), parent=None):
    """Terracotta amphora: pointed foot, round belly, neck, two handles (origin at the foot tip)."""
    root = empty(name, loc, parent, coll)
    root.rotation_euler = rot
    m = mat(col, rough=0.6, noise=0.08)
    cone(f"{name}_foot", 0.09 * s, 0.18 * s, (0, 0, 0.12 * s), m, root, rot=(D(180), 0, 0), verts=10, coll=coll)
    sp = sphere(f"{name}_belly", 0.24 * s, (0, 0, 0.42 * s), m, root, segs=14, coll=coll)
    sp.scale = (1.0, 1.0, 1.35)
    cylinder(f"{name}_neck", 0.08 * s, 0.26 * s, (0, 0, 0.82 * s), m, root, verts=12, coll=coll)
    cylinder(f"{name}_lip", 0.1 * s, 0.05 * s, (0, 0, 0.96 * s), mat("#9A5030", rough=0.6), root, verts=12, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_h{sx}", (0.05 * s, 0.05 * s, 0.24 * s), (sx * 0.13 * s, 0, 0.8 * s), m, root,
            rot=(0, D(sx * 20), 0), bevel=0.01, coll=coll)
    box(f"{name}_band", (0.36 * s, 0.36 * s, 0.03 * s), (0, 0, 0.62 * s), mat("#7A3A22", rough=0.6), root, bevel=0.01,
        coll=coll)
    return root


def crate(name, loc, rot_z, coll, s=1.0, parent=None):
    """Wooden crate: planks, dark corner posts, lid."""
    root = PR.root_of(name, loc, rot_z, parent=parent, coll=coll)
    box(f"{name}_b", (0.8 * s, 0.6 * s, 0.55 * s), (0, 0, 0.275 * s), wood("#B08A58"), root, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_c{sx}{sy}", (0.06 * s, 0.06 * s, 0.56 * s), (sx * 0.38 * s, sy * 0.28 * s, 0.28 * s),
                mat(WOOD_D), root, bevel=0, coll=coll)
    box(f"{name}_lid", (0.82 * s, 0.62 * s, 0.04 * s), (0, 0, 0.57 * s), wood("#9A7448"), root, bevel=0.01, coll=coll)
    return root


def barrel(name, loc, coll, s=1.0, parent=None):
    root = empty(name, loc, parent, coll)
    frustum(f"{name}_b", 0.3 * s, 0.3 * s, 0.85 * s, (0, 0, 0.425 * s), wood("#8A5A30"), root, verts=16, coll=coll)
    for z in (0.12, 0.73):
        cylinder(f"{name}_hoop{z}", 0.315 * s, 0.05 * s, (0, 0, z * s), mat("#3A3A40", metal=0.6, rough=0.4), root,
                 verts=16, coll=coll)
    cylinder(f"{name}_top", 0.27 * s, 0.02 * s, (0, 0, 0.855 * s), wood("#9A6A3A"), root, verts=16, coll=coll)
    return root


def sack(name, loc, coll, s=1.0, rot_z=0.0, parent=None):
    root = PR.root_of(name, loc, rot_z, parent=parent, coll=coll)
    b = box(f"{name}_b", (0.5 * s, 0.38 * s, 0.42 * s), (0, 0, 0.21 * s), mat("#C8B486", rough=0.95, noise=0.15), root,
            bevel=0.14 * s, coll=coll)
    bumpy(b, 0.02 * s, 0.2)
    box(f"{name}_tie", (0.14 * s, 0.14 * s, 0.1 * s), (0, 0, 0.45 * s), mat("#9A8458"), root, bevel=0.03 * s,
        coll=coll)
    return root


def coil(name, loc, coll, parent=None, r=0.35):
    """A coil of rope lying on the ground / deck."""
    root = empty(name, loc, parent, coll)
    for k in range(3):
        cylinder(f"{name}_{k}", r - k * 0.08, 0.06, (0, 0, 0.03 + k * 0.05), mat("#C8B080", rough=0.9), root,
                 verts=16, coll=coll)
    cylinder(f"{name}_hole", r - 0.26, 0.2, (0, 0, 0.06), mat("#5A4A30", rough=0.9), root, verts=10, coll=coll)
    return root


def chest(name, loc, rot_z, coll, open_=True, full=True, parent=None, s=1.0):
    """Treasure chest: dark wood with iron bands and a lock; open lid tilted back; filled with silver ingots and
    coins (full=True)."""
    root = PR.root_of(name, loc, rot_z, parent=parent, coll=coll)
    wm = wood("#6A4226", pscale=0.4)
    iron = mat("#3A3A42", metal=0.7, rough=0.4)
    W, Dp, H = 0.9 * s, 0.55 * s, 0.5 * s
    box(f"{name}_b", (W, Dp, H), (0, 0, H / 2), wm, root, bevel=0.03, coll=coll)
    for x in (-0.3, 0.3):
        box(f"{name}_band{x}", (0.06 * s, Dp + 0.02, H + 0.02), (x * s, 0, H / 2), iron, root, bevel=0.01, coll=coll)
    box(f"{name}_lock", (0.1 * s, 0.03, 0.12 * s), (0, -Dp / 2 - 0.015, H * 0.75), mat(GOLD, metal=0.8, rough=0.3),
        root, bevel=0.01, coll=coll)
    hinge = empty(f"{name}_hinge", (0, Dp / 2, H), root, coll)
    lid = box(f"{name}_lid", (W + 0.02, Dp + 0.02, 0.14 * s), (0, -Dp / 2, 0.07 * s), wm, hinge, bevel=0.04,
              coll=coll)
    for x in (-0.3, 0.3):
        box(f"{name}_lidband{x}", (0.06 * s, Dp + 0.04, 0.16 * s), (x * s, -Dp / 2, 0.07 * s), iron, hinge,
            bevel=0.01, coll=coll)
    hinge.rotation_euler = (D(-105) if open_ else 0, 0, 0)
    if full:
        sv = mat("#D6DCE4", metal=0.9, rough=0.22)
        r = random.Random(sum(map(ord, name)))
        for k in range(9):
            box(f"{name}_bar{k}", (0.26 * s, 0.11 * s, 0.07 * s),
                ((-0.28 + (k % 3) * 0.28) * s, (-0.12 + (k // 3) * 0.12) * s, H + 0.02 + r.uniform(0, 0.05)), sv, root,
                rot=(0, D(r.uniform(-8, 8)), D(r.uniform(-12, 12))), bevel=0.015, coll=coll)
        for k in range(8):
            cylinder(f"{name}_coin{k}", 0.05 * s, 0.012, (r.uniform(-0.35, 0.35) * s, r.uniform(-0.2, 0.2) * s,
                                                          H + 0.1), sv, root,
                     rot=(D(r.uniform(-30, 30)), D(r.uniform(-30, 30)), 0), verts=12, coll=coll)
    PR.contact_shadow(f"{name}_sh", (1.1 * s, 0.75 * s), (0, 0, 0.012), root, coll, strength=0.35)
    return root


def olive_tree(name, loc, coll, s=1.0, seed=0):
    """Gnarled olive tree: twisted trunk in three tilted pieces, silver-green round canopy clusters."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    bark = mat("#7A6A58", rough=0.9, noise=0.2)
    lean = r.uniform(-12, 12)
    box(f"{name}_t0", (0.42 * s, 0.38 * s, 1.2 * s), (0, 0, 0.6 * s), bark, root, rot=(0, D(lean), 0), bevel=0.1 * s,
        coll=coll)
    box(f"{name}_t1", (0.32 * s, 0.3 * s, 1.1 * s), (math.sin(D(lean)) * 1.0 * s - 0.15 * s, 0, 1.55 * s), bark,
        root, rot=(0, D(-lean - 18), 0), bevel=0.08 * s, coll=coll)
    box(f"{name}_t2", (0.26 * s, 0.24 * s, 1.0 * s), (math.sin(D(lean)) * 1.0 * s + 0.35 * s, 0.1 * s, 1.6 * s), bark,
        root, rot=(D(10), D(28), 0), bevel=0.07 * s, coll=coll)
    ms = [mat(c, rough=0.8, noise=0.2) for c in OLIVE]
    for k in range(7):
        a = r.uniform(0, 2 * math.pi)
        d_ = r.uniform(0.3, 1.2)
        sp = sphere(f"{name}_c{k}", r.uniform(0.75, 1.05) * s, (math.cos(a) * d_ * s, math.sin(a) * d_ * s,
                                                               r.uniform(2.3, 3.0) * s), ms[k % 3], root, segs=12,
                    coll=coll)
        sp.scale = (1.0, 1.0, 0.72)
        bumpy(sp, 0.12 * s, 0.35)
    PR.contact_shadow(f"{name}_sh", (3.2 * s, 3.2 * s), (0, 0, 0.012), root, coll, strength=0.25)
    return root


def stone_pine(name, loc, coll, s=1.0, seed=0):
    """Mediterranean umbrella pine: tall bare leaning trunk, wide flat dark-green crown."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    bark = mat("#8A5A3A", rough=0.9, noise=0.2)
    tilt = r.uniform(-8, 8)
    box(f"{name}_trunk", (0.4 * s, 0.4 * s, 6.0 * s), (math.sin(D(tilt)) * 3.0 * s, 0, 3.0 * s), bark, root,
        rot=(0, D(tilt), 0), bevel=0.1 * s, coll=coll)
    cx = math.sin(D(tilt)) * 6.0 * s
    ms = [mat("#3E6A34", rough=0.8, noise=0.15), mat("#4A7A3A", rough=0.8), mat("#355E2E", rough=0.8)]
    for k in range(6):
        a = k * 1.05 + r.uniform(-0.2, 0.2)
        d_ = 0 if k == 0 else r.uniform(1.2, 2.0)
        sp = sphere(f"{name}_c{k}", r.uniform(1.4, 1.9) * s, (cx + math.cos(a) * d_ * s, math.sin(a) * d_ * s,
                                                            r.uniform(6.2, 6.8) * s), ms[k % 3], root, segs=14,
                    coll=coll)
        sp.scale = (1.0, 1.0, 0.42)
        bumpy(sp, 0.12 * s, 0.4)
    return root


def cypress(name, loc, coll, s=1.0):
    """Slim dark cypress (a tall bumpy cone)."""
    root = empty(name, loc, coll=coll)
    box(f"{name}_t", (0.25 * s, 0.25 * s, 1.0 * s), (0, 0, 0.5 * s), mat("#5A3A22", rough=0.9), root, bevel=0, coll=coll)
    c = cone(f"{name}_c", 0.9 * s, 7.0 * s, (0, 0, 4.2 * s), mat("#2E5A30", rough=0.85, noise=0.15), root, verts=10,
             coll=coll)
    bumpy(c, 0.1 * s, 0.4)
    sp = sphere(f"{name}_b", 0.85 * s, (0, 0, 1.4 * s), mat("#2E5A30", rough=0.85), root, segs=12, coll=coll)
    sp.scale = (1.0, 1.0, 1.3)
    return root


def scrub(name, loc, coll, s=1.0, seed=0):
    """Low macchia bush (grey-green, two or three lumps)."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    for k in range(r.randint(2, 3)):
        sp = sphere(f"{name}_{k}", r.uniform(0.35, 0.55) * s, (r.uniform(-0.35, 0.35) * s, r.uniform(-0.3, 0.3) * s,
                                                              0.25 * s), mat(r.choice(SCRUB), rough=0.85, noise=0.2),
                    root, segs=10, coll=coll)
        sp.scale = (1.0, 1.0, 0.7)
        bumpy(sp, 0.06 * s, 0.25)
    return root


def tuft(name, loc, coll, h=0.3, seed=0, col="#C8B060"):
    """Dry grass tuft (4 thin blades)."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, r.uniform(0, 6.28))
    m = mat(col, rough=0.8)
    for b in range(4):
        hh = h * r.uniform(0.7, 1.2)
        box(f"{name}_{b}", (0.03, 0.02, hh), ((b - 1.5) * 0.035, 0, hh / 2), m, root, rot=(0, D((b - 1.5) * 14), 0),
            bevel=0, coll=coll)
    return root


# =============================================================================== sea and island
def sea(coll):
    """The sea: a huge blue base, painted wave tiles around the island and in the harbour, turquoise shallows
    and a line of surf along the beach."""
    box(f"{P}seabase", (5000.0, 5000.0, 2.0), (0, 0, -1.04), mat("#2A80C0", rough=0.25, spec=0.6), None, bevel=0,
        coll=coll)
    for i in range(-4, 5):
        for j in range(-4, 5):
            decal(f"{P}sea{i}_{j}", f"{P}sea.png", (24.2, 24.2), (i * 24.0, -10.0 + j * 24.0,
                                                                   0.003 + 0.0007 * ((i * 3 + j) % 5)),
                  rot=(D(-90), 0, D(180 * ((i + j) % 2))), coll=coll, rough=0.2)
    for i in range(-3, 4):
        for j in range(-2, 2):
            decal(f"{P}hsea{i}_{j}", f"{P}sea.png", (24.2, 24.2), (TOWN[0] + i * 24.0, QUAY_Y - 12.0 + j * 24.0,
                                                                   0.003 + 0.0007 * ((i * 3 + j) % 5)),
                  rot=(D(-90), 0, D(180 * ((i + j) % 2))), coll=coll, rough=0.2)
    decal(f"{P}shallow", f"{P}shallow.png", (64.0, 46.0), (1.0, 3.0, 0.012), rot=(D(-90), 0, 0), coll=coll, rough=0.2)
    r = random.Random(5)
    foam = mat("#F2F8FA", rough=0.6)
    x = -29.0
    k = 0
    while x < 31.0:                                                   # surf along the beach front
        sp = sphere(f"{P}surf{k}", r.uniform(0.5, 0.9), (x, BEACH_FRONT_Y - 0.25 + r.uniform(-0.15, 0.15), 0.02),
                    foam, None, segs=10, coll=coll)
        sp.scale = (2.2, 0.6, 0.06)
        x += r.uniform(1.4, 2.2)
        k += 1


def island(coll):
    """Beach sand, the camp plateau with ground decals, edge rocks, the hill with its lighthouse."""
    box(f"{P}beach", (60.0, 36.0, 0.6), (1.0, 4.0, 0.0), mat("#E2CC96", rough=0.9, noise=0.06), None, bevel=0.3,
        coll=coll)
    for k in range(6):
        decal(f"{P}sand{k}", f"{P}sand.png", (10.2, 6.0), (-25.0 + k * 10.0, -11.0, BEACH_Z + 0.006 + 0.0007 * (k % 2)),
              rot=(D(-90), 0, 0), coll=coll, rough=0.9)
    box(f"{P}plateau", (42.0, 24.0, 0.6), (0, 4.0, CAMP_Z - 0.3), mat("#C8AE78", rough=0.95, noise=0.06), None,
        bevel=0.2, coll=coll)
    for k, (x, y, w, d) in enumerate(((-22.0, 10.0, 10.0, 14.0), (22.0, 9.0, 8.0, 12.0), (0.0, 17.0, 30.0, 6.0))):
        box(f"{P}lobe{k}", (w, d, 0.58), (x, y, CAMP_Z - 0.31), mat("#C2A872", rough=0.95, noise=0.06), None,
            bevel=0.2, coll=coll)
    for i in range(4):
        for j in range(3):
            decal(f"{P}grd{i}{j}", f"{P}ground.png", (10.5, 8.0), (-15.75 + i * 10.5, -4.0 + j * 8.0,
                                                                  CAMP_Z + 0.006 + 0.0006 * ((i * 2 + j) % 3)),
                  rot=(D(-90), 0, D(180 * ((i + j) % 2))), coll=coll, rough=0.95)
    r = random.Random(11)
    x = -21.0
    k = 0
    while x < 21.0:                                                    # rocks along the plateau's front step
        if abs(x - JETTY_X) > 1.6 and abs(x - ROWBOAT_BEACH[0]) > 2.0:
            rock(f"{P}erock{k}", (x, -8.1 + r.uniform(-0.2, 0.2), CAMP_Z - 0.15), r.uniform(0.45, 0.8), coll, seed=k)
            k += 1
        x += r.uniform(1.6, 3.0)
    for sx in (-1, 1):                                                 # rocks along the sides
        for j in range(8):
            rock(f"{P}srock{sx}{j}", (sx * r.uniform(21.0, 23.0), -7.0 + j * 3.2, CAMP_Z - 0.2),
                 r.uniform(0.6, 1.2), coll, seed=40 + j + (sx + 1) * 10)
    for j in range(16):                                                # boulders on the beach and in the water
        a = r.uniform(0, 2 * math.pi)
        x, y = 1.0 + math.cos(a) * r.uniform(30, 36), 4.0 + math.sin(a) * r.uniform(19, 24)
        if y < -10 and abs(x) < 26:
            continue
        rock(f"{P}brock{j}", (x, y, 0.1), r.uniform(0.8, 1.8), coll, seed=80 + j)
    for j, (x, y, s) in enumerate(((-27.0, -15.5, 1.6), (26.0, -16.5, 1.3), (29.0, -10.0, 2.0), (-30.0, -8.0, 1.4))):
        rock(f"{P}srock_w{j}", (x, y, 0.2), s, coll, seed=120 + j)
    hill(coll)


def hill(coll):
    """The rocky hill north of the camp with scrub, pines and the lighthouse on its top."""
    PR.mountain(f"{P}hill0", (LIGHTHOUSE[0], LIGHTHOUSE[1], 0.0), 24.0, 18.0, "#B9A784", coll, seed=3)
    PR.mountain(f"{P}hill1", (16.0, 34.0, 0.0), 17.0, 11.0, "#A8986E", coll, seed=4)
    PR.mountain(f"{P}hill2", (-26.0, 26.0, 0.0), 12.0, 8.0, "#B0A07C", coll, seed=5)
    r = random.Random(12)
    for j in range(26):                                                # scrub and rocks on the slopes
        a = r.uniform(0, 2 * math.pi)
        d_ = r.uniform(7, 18)
        x, y = LIGHTHOUSE[0] + math.cos(a) * d_, LIGHTHOUSE[1] + math.sin(a) * d_
        if y < 19:
            continue
        z = (18.0 - 8.5 * d_ / 12.0 if d_ < 12 else 9.5 * max(0.0, 24.0 - d_) / 12.0) - 0.5
        if j % 3:
            scrub(f"{P}hscrub{j}", (x, y, z), coll, s=r.uniform(1.0, 1.6), seed=j)
        else:
            rock(f"{P}hrock{j}", (x, y, z), r.uniform(0.9, 1.6), coll, seed=200 + j)
    lighthouse(f"{P}lighthouse", (LIGHTHOUSE[0], LIGHTHOUSE[1], 16.0), coll)


def lighthouse(name, loc, coll):
    """Square stone lighthouse in three tiers on a rock plinth, a fire basket burning on top (the landmark)."""
    root = empty(name, loc, coll=coll)
    st = stone("#D8CCB0", 1.2)
    box(f"{name}_plinth", (9.0, 9.0, 4.0), (0, 0, 0.5), mat("#B0A27E", rough=0.9, noise=0.1), root, bevel=0.6,
        coll=coll)
    box(f"{name}_t1", (5.6, 5.6, 7.0), (0, 0, 6.0), st, root, bevel=0.15, coll=coll)
    box(f"{name}_c1", (6.2, 6.2, 0.4), (0, 0, 9.7), stone("#C8BCA0", 1.0), root, bevel=0.08, coll=coll)
    box(f"{name}_t2", (4.4, 4.4, 5.0), (0, 0, 12.4), st, root, bevel=0.12, coll=coll)
    box(f"{name}_c2", (5.0, 5.0, 0.4), (0, 0, 15.1), stone("#C8BCA0", 1.0), root, bevel=0.08, coll=coll)
    box(f"{name}_t3", (3.2, 3.2, 2.6), (0, 0, 16.6), st, root, bevel=0.1, coll=coll)
    for k in range(4):                                                 # dark windows on each side
        a = D(90 * k)
        for z, half in ((6.5, 2.82), (12.8, 2.22)):
            box(f"{name}_win{k}_{z}", (0.7, 0.12, 1.2), (math.sin(a) * half, -math.cos(a) * half, z),
                mat("#2A2420", rough=1.0), root, rot=(0, 0, a), bevel=0.05, coll=coll)
    for k in range(4):                                                 # posts around the fire platform
        a = D(45 + 90 * k)
        box(f"{name}_post{k}", (0.25, 0.25, 2.2), (math.cos(a) * 1.9, math.sin(a) * 1.9, 19.0), st, root, bevel=0.03,
            coll=coll)
    box(f"{name}_roof", (3.8, 3.8, 0.3), (0, 0, 20.25), mat("#8A3A26", rough=0.7), root, bevel=0.05, coll=coll)
    frustum(f"{name}_basket", 0.9, 1.2, 0.6, (0, 0, 18.2), mat("#3A3030", metal=0.5, rough=0.5), root, verts=12,
            coll=coll)
    fl = [mat("#FFB23A", emit="#FF9A2A", emit_strength=6.0), mat("#FFE07A", emit="#FFD860", emit_strength=8.0)]
    for k in range(5):
        a = k * 1.26
        cone(f"{name}_flame{k}", 0.38 - (k % 2) * 0.1, 1.1 + (k % 3) * 0.3,
             (math.cos(a) * 0.35, math.sin(a) * 0.35, 18.9), fl[k % 2], root, verts=6, coll=coll)
    K.night_light("nl_cp_lighthouse", (loc[0], loc[1] - 2.5, loc[2] + 19.0), power=2500, color="#FFB25A", coll=coll)
    return root


# =============================================================================== the camp
def campfire(name, loc, coll):
    """Stone ring, crossed logs, flames (emissive), a tripod with a pot, a lamp lit at night."""
    root = empty(name, loc, coll=coll)
    for k in range(10):
        a = k * 2 * math.pi / 10
        rock(f"{name}_st{k}", (math.cos(a) * 0.75, math.sin(a) * 0.75, 0.08), 0.32, coll, seed=300 + k,
             col="#8A8478", parent=root)
    cylinder(f"{name}_ash", 0.62, 0.04, (0, 0, 0.02), mat("#3A3430", rough=1.0), root, verts=16, coll=coll)
    for k in range(3):
        cylinder(f"{name}_log{k}", 0.09, 1.1, (0, 0, 0.14), mat("#5A3A22", rough=0.9), root,
                 rot=(0, D(80), D(60 * k)), verts=8, coll=coll)
    fl = [mat("#FF8A2A", emit="#FF7A1A", emit_strength=5.0), mat("#FFD860", emit="#FFD040", emit_strength=7.0)]
    for k in range(5):
        a = k * 1.26
        cone(f"{name}_flame{k}", 0.2 - (k % 2) * 0.05, 0.55 + (k % 3) * 0.18, (math.cos(a) * 0.15, math.sin(a) * 0.15,
                                                                            0.42), fl[k % 2], root, verts=6,
             coll=coll)
    iron = mat("#2A2A30", metal=0.6, rough=0.5)
    for k in range(3):
        a = k * 2 * math.pi / 3
        box(f"{name}_tri{k}", (0.05, 0.05, 1.9), (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.85), iron, root,
            rot=(D(-14) * math.sin(a), D(14) * math.cos(a), 0), bevel=0, coll=coll)
    sphere(f"{name}_pot", 0.26, (0, 0, 1.05), mat("#3A3430", metal=0.4, rough=0.5), root, segs=12, coll=coll)
    box(f"{name}_chain", (0.02, 0.02, 0.5), (0, 0, 1.5), iron, root, bevel=0, coll=coll)
    K.night_light(f"nl_{name}", (loc[0], loc[1], loc[2] + 1.2), power=900, color="#FF9A3A", radius=0.5, coll=coll)
    return root


def fire_seat(k):
    """(x, y, z_top) of log seat k around the campfire and the rot_z that faces the fire."""
    a = D(FIRE_SEAT_ANGLES[k % len(FIRE_SEAT_ANGLES)])
    x, y = CAMPFIRE[0] + math.cos(a) * FIRE_R, CAMPFIRE[1] + math.sin(a) * FIRE_R
    return (x, y, CAMP_Z + SEAT_H), C.look_rot((x, y), CAMPFIRE)


def log_seats(coll):
    m = mat("#7A5A3A", rough=0.9, noise=0.15)
    for k, adeg in enumerate(FIRE_SEAT_ANGLES):
        a = D(adeg)
        x, y = CAMPFIRE[0] + math.cos(a) * FIRE_R, CAMPFIRE[1] + math.sin(a) * FIRE_R
        cylinder(f"{P}seat{k}", 0.23, 1.8, (x, y, CAMP_Z + 0.23), m, None, rot=(0, D(90), a + D(90)), verts=12,
                 coll=coll)
        for sx in (-1, 1):                                             # end rings (cut wood)
            cylinder(f"{P}seat{k}_e{sx}", 0.2, 0.02, (x + sx * math.cos(a + D(90)) * 0.91,
                                                      y + sx * math.sin(a + D(90)) * 0.91, CAMP_Z + 0.23),
                     mat("#C8A070", rough=0.8), None, rot=(0, D(90), a + D(90)), verts=12, coll=coll)


def hut(name, loc, rot_z, coll, w=3.4, d=3.0, h=2.3, seed=0):
    """Driftwood hut: corner posts, walls of bleached planks of varied tones and heights, a door gap in the front
    (local -Y), a sloping roof of planks and patched sailcloth, a net hanging on one side."""
    r = random.Random(seed)
    root = PR.root_of(name, loc, rot_z, coll=coll)
    tones = ["#A89A86", "#9A8A74", "#B8AA94", "#8A7A66", "#A08A6A"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_post{sx}{sy}", (0.16, 0.16, h + (0.3 if sy > 0 else 0.0)), (sx * w / 2, sy * d / 2,
                                                                                    (h + (0.3 if sy > 0 else 0)) / 2),
                mat("#7A6A56", rough=0.9), root, bevel=0.03, coll=coll)
    pw = 0.22
    for side, (ax, ay, L, rz) in enumerate(((0, -d / 2, w, 0), (0, d / 2, w, 0), (-w / 2, 0, d, 90), (w / 2, 0, d, 90))):
        n = int(L / pw)
        for k in range(n):
            off = -L / 2 + pw * (k + 0.5)
            if side == 0 and abs(off) < 0.5:
                continue                                              # the door gap
            hh = h * r.uniform(0.86, 1.0) + (0.3 * (off + L / 2) / L if side >= 2 else (0.3 if side == 1 else 0.0))
            px, py = (ax + off, ay) if rz == 0 else (ax, ay + off)
            sz = (pw - 0.015, 0.08, hh) if rz == 0 else (0.08, pw - 0.015, hh)
            box(f"{name}_pl{side}_{k}", sz, (px, py, hh / 2), mat(r.choice(tones), rough=0.9, noise=0.15), root,
                bevel=0.01, coll=coll)
    box(f"{name}_dark", (1.0, 0.05, h - 0.2), (0, -d / 2 + 0.3, (h - 0.2) / 2), mat("#2A2420", rough=1.0), root,
        bevel=0, coll=coll)
    slope = math.atan2(0.3, d)
    box(f"{name}_roof", (w + 0.6, d + 0.7, 0.1), (0, 0, h + 0.2), wood("#8A7A62", pscale=0.4), root,
        rot=(slope, 0, 0), bevel=0.02, coll=coll)
    for k in range(2):                                                # sailcloth patches on the roof
        box(f"{name}_cloth{k}", (r.uniform(1.0, 1.6), r.uniform(0.8, 1.4), 0.04),
            (r.uniform(-0.8, 0.8), r.uniform(-0.6, 0.6), h + 0.28), mat(r.choice([SAILCLOTH, "#B8A27E", "#9A6A4A"]),
                                                                        rough=0.9), root,
            rot=(slope, 0, r.uniform(-0.2, 0.2)), bevel=0.01, coll=coll)
    for k in range(3):                                                # stones holding the roof down
        sphere(f"{name}_rst{k}", 0.13, (-w / 3 + k * w / 3, -d / 2 + 0.2, h + 0.2), mat("#8A8478", rough=0.9), root,
               segs=8, coll=coll)
    net = mat("#6A5A3A", rough=0.9, alpha=0.75)
    box(f"{name}_net", (0.04, 1.6, 1.3), (w / 2 + 0.08, 0.1, 1.3), net, root, bevel=0, coll=coll)
    for k in range(4):                                                # cork floats on the net
        sphere(f"{name}_float{k}", 0.07, (w / 2 + 0.12, -0.6 + k * 0.4, 1.95), mat("#E8C060", rough=0.7), root,
               segs=8, coll=coll)
    PR.contact_shadow(f"{name}_sh", (w + 1.0, d + 1.0), (0, 0, 0.012), root, coll, strength=0.3)
    return root


def lean_to(name, loc, rot_z, coll, w=3.0, d=2.4, h=1.9, cloth=SAILCLOTH):
    """Lean-to tent: two front poles, a sloping patched sailcloth down to the ground at the back, a bedroll."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_pole{sx}", (0.1, 0.1, h), (sx * w / 2, -d / 2, h / 2), mat(DRIFT, rough=0.9), root, bevel=0.02,
            coll=coll)
    L = math.hypot(d, h)
    ang = math.atan2(h, d)
    box(f"{name}_cloth", (w + 0.2, L, 0.05), (0, 0, h / 2), mat(cloth, rough=0.9, noise=0.08), root,
        rot=(ang, 0, 0), bevel=0.01, coll=coll)
    box(f"{name}_patch", (0.7, 0.6, 0.06), (0.5, 0.1, h / 2 + 0.03), mat("#9A6A4A", rough=0.9), root, rot=(ang, 0, 0),
        bevel=0.01, coll=coll)
    box(f"{name}_roll", (1.6, 0.4, 0.22), (0, 0.1, 0.11), mat("#6A4A6A", rough=0.9), root, bevel=0.08, coll=coll)
    return root


def awning(name, loc, coll):
    """Caesar's corner: the reed mat with a pillow under a sailcloth awning on four poles, a small table with a
    lamp and his scrolls."""
    root = empty(name, loc, coll=coll)
    box(f"{name}_matb", (1.2, 2.2, 0.04), (0, 0, 0.026), mat("#C8AE6A", rough=0.9), root, bevel=0, coll=coll)
    decal(f"{name}_mat", f"{P}mat.png", (1.18, 2.18), (0, 0, 0.049), root, rot=(D(-90), 0, 0), coll=coll, rough=0.9)
    box(f"{name}_pillow", (0.8, 0.4, 0.16), (0, 0.85, 0.13), mat("#B8322E", rough=0.8), root, bevel=0.06, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_pole{sx}{sy}", (0.08, 0.08, 2.6), (sx * 1.1, sy * 1.5, 1.3), mat(DRIFT, rough=0.9), root,
                bevel=0.02, coll=coll)
    box(f"{name}_roof", (2.6, 3.4, 0.05), (0, 0, 2.62), mat("#E8DCC0", rough=0.9, noise=0.06), root, bevel=0.01,
        coll=coll)
    for k in range(3):
        box(f"{name}_stripe{k}", (2.62, 0.3, 0.055), (0, -1.0 + k * 1.0, 2.625), mat("#B8322E", rough=0.9), root,
            bevel=0, coll=coll)
    t = empty(f"{name}_table", (1.0, 0.4, 0.0), root, coll)
    box(f"{name}_tablet", (0.6, 0.5, 0.05), (0, 0, 0.5), wood("#9A6E40"), t, bevel=0.01, coll=coll)
    box(f"{name}_tablel", (0.08, 0.08, 0.48), (0, 0, 0.24), mat(WOOD_D), t, bevel=0, coll=coll)
    for k in range(3):
        cylinder(f"{name}_scroll{k}", 0.04, 0.4, (-0.15 + k * 0.1, 0.0, 0.57), mat("#EADCB4", rough=0.8), t,
                 rot=(0, D(90), D(10 * k)), verts=10, coll=coll)
    box(f"{name}_lamp", (0.14, 0.08, 0.06), (0.18, 0.12, 0.56), mat(TERRACOTTA, rough=0.6), t, bevel=0.02, coll=coll)
    sphere(f"{name}_lampfl", 0.03, (0.24, 0.12, 0.62), mat("#FFD060", emit="#FFC040", emit_strength=6.0), t, segs=6,
           coll=coll)
    K.night_light(f"nl_{name}", (loc[0] + 1.0, loc[1] + 0.4, loc[2] + 0.9), power=60, color="#FFB25A", radius=0.1,
                  coll=coll)
    return root


def poet_rock(name, loc, coll):
    """The flat rock where Caesar stands to read his poems (top POET_H above the ground)."""
    root = empty(name, loc, coll=coll)
    b = box(f"{name}_b", (1.8, 1.4, POET_H), (0, 0, POET_H / 2), mat("#B0A488", rough=0.9, noise=0.12), root,
            bevel=0.12, coll=coll)
    bumpy(b, 0.02, 0.6)
    for k, (x, y) in enumerate(((-0.95, 0.4), (0.9, -0.5), (0.5, 0.75))):
        rock(f"{name}_r{k}", (x, y, 0.1), 0.45, coll, seed=400 + k, parent=root)
    return root


def silver_heap(coll):
    """The pirates' loot on a red rug: three chests (two open, full of silver), stacked ingots, coins, amphoras."""
    x, y, z = SILVER_SPOT
    root = empty(f"{P}silver", SILVER_SPOT, coll=coll)
    box(f"{P}rugb", (2.4, 1.6, 0.02), (0, 0, 0.016), mat("#9A2A2A", rough=0.9), root, bevel=0, coll=coll)
    decal(f"{P}rug", f"{P}rug.png", (2.38, 1.58), (0, 0, 0.028), root, rot=(D(-90), 0, 0), coll=coll, rough=0.9)
    chest(f"{P}chestA", (-0.6, 0.25, 0.03), D(8), coll, open_=True, full=True, parent=root)
    chest(f"{P}chestB", (0.65, 0.35, 0.03), D(-12), coll, open_=True, full=True, parent=root)
    chest(f"{P}chestC", (1.6, 1.3, 0.0), D(20), coll, open_=False, full=False, parent=root)
    sv = mat("#D6DCE4", metal=0.9, rough=0.22)
    for k in range(12):                                                # a pyramid of ingots in front
        row = 0 if k < 6 else (1 if k < 10 else 2)
        i = k if row == 0 else (k - 6 if row == 1 else k - 10)
        box(f"{P}ingot{k}", (0.3, 0.12, 0.08), (-0.45 + i * 0.16 + row * 0.08, -0.45, 0.07 + row * 0.085), sv, root,
            rot=(0, 0, D(90)), bevel=0.015, coll=coll)
    r = random.Random(9)
    for k in range(18):
        cylinder(f"{P}lcoin{k}", 0.05, 0.012, (r.uniform(-1.0, 1.0), r.uniform(-0.7, -0.2), 0.04), sv, root,
                 rot=(D(r.uniform(-10, 10)), D(r.uniform(-10, 10)), 0), verts=12, coll=coll)
    for k, (ax, ay) in enumerate(((-1.6, 0.6), (-1.5, 1.1), (1.8, -0.3))):
        amphora(f"{P}samph{k}", (ax, ay, 0.0), coll, s=1.0, parent=root)


def camp_props(coll):
    """Amphoras, crates, barrels, sacks, coils, the dice crate, a weapon rack, a drying net, oars, a boat upside
    down, stools, pots."""
    for k, (x, y) in enumerate(((13.0, 5.5), (13.6, 5.9), (13.2, 6.5), (14.2, 5.2), (-13.5, 2.5), (-13.0, 3.1),
                                (6.0, 8.2), (6.6, 8.0), (-1.2, 8.3))):
        amphora(f"{P}amph{k}", (x, y, CAMP_Z), coll, s=1.0 + 0.1 * (k % 2))
    for k, (x, y, rz, s) in enumerate(((10.5, 5.0, 10, 1.0), (11.2, 5.6, -20, 0.9), (10.8, 5.3, 5, 0.8),
                                       (-12.5, 7.0, 25, 1.0), (2.5, 8.6, 0, 1.0), (16.0, -2.0, 15, 1.0),
                                       (-16.0, -3.0, -10, 1.1))):
        crate(f"{P}crate{k}", (x, y, CAMP_Z), D(rz), coll, s=s)
    for k, (x, y) in enumerate(((9.8, 6.4), (-14.5, 5.0), (15.0, 1.0), (-6.5, 8.6))):
        barrel(f"{P}barrel{k}", (x, y, CAMP_Z), coll)
    for k, (x, y, rz) in enumerate(((-12.0, 4.4, 10), (-11.6, 5.0, 70), (12.0, 3.6, 30))):
        sack(f"{P}sack{k}", (x, y, CAMP_Z), coll, rot_z=D(rz))
    for k, (x, y) in enumerate(((-7.5, 7.6), (15.5, 3.0))):
        coil(f"{P}coil{k}", (x, y, CAMP_Z + 0.005), coll)
    # the dice crate (a table) with stools and cups
    crate(f"{P}dicecrate", DICE_SPOT, D(5), coll, s=1.15)
    for k, (dx, dy) in enumerate(((-1.0, 0.1), (1.0, 0.2), (0.0, 0.95))):
        barrel(f"{P}stool{k}", (DICE_SPOT[0] + dx, DICE_SPOT[1] + dy, CAMP_Z), coll, s=0.6)
    # weapon rack: spears and round shields leaning on a bar
    wr = PR.root_of(f"{P}rack", (15.5, 7.5, CAMP_Z), D(-25), coll=coll)
    for sx in (-1, 1):
        box(f"{P}rack_leg{sx}", (0.1, 0.1, 1.5), (sx * 1.1, 0, 0.75), mat(DRIFT, rough=0.9), wr, bevel=0.02, coll=coll)
    box(f"{P}rack_bar", (2.4, 0.1, 0.1), (0, 0, 1.4), mat(DRIFT, rough=0.9), wr, bevel=0.02, coll=coll)
    for k in range(5):
        box(f"{P}rack_sp{k}", (0.05, 0.05, 2.2), (-0.9 + k * 0.45, 0.12, 1.05), mat("#7A5230"), wr,
            rot=(D(-10), 0, 0), bevel=0, coll=coll)
        cone(f"{P}rack_tip{k}", 0.05, 0.25, (-0.9 + k * 0.45, -0.07, 2.2), mat("#B8C0CA", metal=0.85, rough=0.25), wr,
             rot=(D(-10), 0, 0), verts=4, coll=coll)
    for k, col in enumerate(("#8A3A26", "#3A5A8A")):
        cylinder(f"{P}rack_shield{k}", 0.42, 0.06, (-0.5 + k * 1.0, -0.2, 0.55), mat(col, rough=0.6), wr,
                 rot=(D(75), 0, 0), verts=20, coll=coll)
        cylinder(f"{P}rack_boss{k}", 0.1, 0.1, (-0.5 + k * 1.0, -0.24, 0.55), mat(BRONZE, metal=0.8, rough=0.3), wr,
                 rot=(D(75), 0, 0), verts=12, coll=coll)
    # drying net between two poles on the beach
    for k, x in enumerate((-14.0, -10.0)):
        box(f"{P}netpole{k}", (0.1, 0.1, 2.2), (x, -10.5, BEACH_Z + 1.1), mat(DRIFT, rough=0.9), None, bevel=0.02,
            coll=coll)
    box(f"{P}dryingnet", (4.0, 0.04, 1.4), (-12.0, -10.5, BEACH_Z + 1.3), mat("#5A4A32", rough=0.9, alpha=0.7), None,
        bevel=0, coll=coll)
    for k in range(6):
        sphere(f"{P}dnfloat{k}", 0.08, (-13.7 + k * 0.7, -10.45, BEACH_Z + 2.0), mat("#E8C060"), None, segs=8,
               coll=coll)
    # an old boat upside down on the beach, oars leaning on it
    ub = PR.root_of(f"{P}oldboat", (17.0, -10.5, BEACH_Z), D(70), coll=coll)
    box(f"{P}oldboat_h", (1.4, 3.6, 0.6), (0, 0, 0.3), strakes("#6A8AA0"), ub, bevel=0.25, coll=coll)
    box(f"{P}oldboat_k", (0.12, 3.6, 0.1), (0, 0, 0.62), mat(WOOD_D), ub, bevel=0.02, coll=coll)
    for k in range(2):
        box(f"{P}oar_l{k}", (0.06, 0.06, 2.6), (0.85, -0.6 + k * 0.5, 0.6), mat("#9A7A50"), ub,
            rot=(0, D(-35), 0), bevel=0, coll=coll)
    for k, (x, y) in enumerate(((-17.0, -11.5), (20.0, -12.0), (5.0, -12.6))):
        coil(f"{P}bcoil{k}", (x, y, BEACH_Z + 0.005), coll, r=0.3)


def tally_marks(prefix, n, f0=None, f_step=2, coll=None, start=0):
    """Tally marks scratched in white on the tally hut wall: groups of five (four strokes + one across). Creates
    marks number start..n-1 (the world already has the first 15: call it with start=15 in a shot); with f0 they
    appear one by one from f0, every f_step frames. Returns the list of marks."""
    out = []
    x0 = TALLY_HUT[0] + 0.62
    for k in range(start, n):
        g, i = divmod(k, 5)
        row, col = divmod(g, 4)
        x = x0 + col * 0.26 + (i * 0.04 if i < 4 else 0.06)
        z = TALLY_HUT[2] + 1.75 - row * 0.3
        if i < 4:
            m = box(f"{prefix}{k}", (0.025, 0.02, 0.22), (x, TALLY_WALL_Y - 0.012, z), mat("#F4F0E6", rough=0.6), None,
                    bevel=0, coll=coll)
        else:
            m = box(f"{prefix}{k}", (0.24, 0.02, 0.025), (x, TALLY_WALL_Y - 0.02, z), mat("#F4F0E6", rough=0.6), None,
                    rot=(0, D(-35), 0), bevel=0, coll=coll)
        if f0 is not None:
            C.key_visible(m, 0, False)
            C.key_visible(m, max(1, f0 + (k - start) * f_step), True)
        out.append(m)
    return out


def camp(coll):
    campfire(f"{P}fire", CAMPFIRE, coll)
    log_seats(coll)
    for k, (x, y, rz, w, d) in enumerate(((-9.5, 10.0, 4, 3.4, 3.0), (TALLY_HUT[0], TALLY_HUT[1], 0, 3.2, 3.0),
                                          (4.5, 10.6, -8, 3.6, 3.0), (11.8, 9.4, -22, 3.0, 2.8))):
        hut(f"{P}hut{k}", (x, y, CAMP_Z), D(rz), coll, w=w, d=d, seed=k)
    lean_to(f"{P}tentA", (-15.0, 7.5, CAMP_Z), D(20), coll)
    lean_to(f"{P}tentB", (16.5, 11.0, CAMP_Z), D(-30), coll, cloth="#C8B48E")
    awning(f"{P}awning", MAT_SPOT, coll)
    poet_rock(f"{P}poetrock", POET_ROCK, coll)
    silver_heap(coll)
    camp_props(coll)
    tally_marks(f"{P}oldtally", 15, coll=coll)


def vegetation(coll):
    """Olive trees, stone pines, a cypress, scrub and dry grass on the island."""
    for k, (x, y, s) in enumerate(((-17.5, -2.5, 1.1), (-16.0, 12.5, 1.2), (18.5, -3.5, 1.0), (18.0, 4.5, 1.2),
                                   (-6.8, 14.0, 1.1), (8.6, 13.8, 1.0), (-20.0, 5.0, 1.0), (20.5, 13.0, 1.1),
                                   (1.2, 15.0, 1.2))):
        olive_tree(f"{P}olive{k}", (x, y, CAMP_Z), coll, s=s, seed=k)
    for k, (x, y, s) in enumerate(((-13.5, -6.0, 1.0), (15.0, -6.5, 0.9), (-24.0, 14.0, 1.1), (23.0, 6.0, 1.0))):
        stone_pine(f"{P}pine{k}", (x, y, CAMP_Z if abs(x) < 21 else CAMP_Z - 0.02), coll, s=s, seed=k)
    cypress(f"{P}cyp0", (20.0, -6.0, CAMP_Z), coll, s=1.0)
    cypress(f"{P}cyp1", (-20.0, -6.5, CAMP_Z), coll, s=0.9)
    r = random.Random(13)
    keep_out = [CAMPFIRE, DICE_SPOT, POET_ROCK, MAT_SPOT, SILVER_SPOT, (0.0, -4.0, 0.0), (-4.0, -5.0, 0.0)]
    n = j = 0
    while n < 22 and j < 400:                                          # scrub around the edges
        j += 1
        x, y = r.uniform(-20, 20), r.uniform(-7, 15)
        if abs(x) < 13 and y < 7:
            continue
        scrub(f"{P}scrub{n}", (x, y, CAMP_Z), coll, s=r.uniform(0.8, 1.3), seed=n)
        n += 1
    n = j = 0
    while n < 180 and j < 2000:                                        # dry grass tufts
        j += 1
        x, y = r.uniform(-20.5, 20.5), r.uniform(-7.6, 15.5)
        if any(math.hypot(x - p[0], y - p[1]) < 2.6 for p in keep_out):
            continue
        tuft(f"{P}tuft{n}", (x, y, CAMP_Z), coll, h=r.uniform(0.2, 0.42), seed=n,
             col=r.choice(["#C8B060", "#B8A050", "#A8A860", "#D2BE70"]))
        n += 1
    for j in range(40):                                                # beach grass and shells
        x, y = r.uniform(-28, 30), r.uniform(-13.5, -8.6)
        if abs(x - JETTY_X) < 1.5:
            continue
        tuft(f"{P}btuft{j}", (x, y, BEACH_Z), coll, h=r.uniform(0.15, 0.3), seed=500 + j, col="#A8B060")


# =============================================================================== ships
def _hull(name, bob, L, W, deck, col, band, coll, bow_up=0.6, stern_up=1.0, rail=0.5, deck_col="#B89468",
          rail_col=None):
    """Blocky hull along Y (bow at -Y): main block, three rising tiers at each end (the sheer), deck planks,
    bulwarks with a capping rail, a coloured band along the sides."""
    hm = strakes(col)
    main = L * 0.62
    box(f"{name}_hull", (W, main, deck + 0.4), (0, 0, (deck - 0.03 - 0.4) / 2 + 0.0), hm, bob, bevel=0.22, coll=coll)
    for end, up, sgn in (("bow", bow_up, -1), ("stern", stern_up, 1)):
        for k in range(3):
            w = W * (0.84 - k * 0.22)
            seg = (L - main) / 2 / 3
            y = sgn * (main / 2 + seg * (k + 0.5))
            top = deck + up * (k + 1) / 3
            bot = -0.32 + 0.22 * (k + 1)
            box(f"{name}_{end}{k}", (w, seg + 0.2, top - bot), (0, y, (top + bot) / 2), hm, bob, bevel=min(0.2, w * 0.2),
                coll=coll)
    box(f"{name}_deck", (W - 0.28, main - 0.2, 0.06), (0, 0, deck - 0.03), mat(deck_col, rough=0.8, noise=0.1,
                                                                             pattern="planks", pscale=0.45),
        bob, bevel=0, coll=coll)
    rm = mat(rail_col or col, rough=0.6)
    for sx in (-1, 1):
        box(f"{name}_bulw{sx}", (0.1, main, rail), (sx * (W / 2 - 0.06), 0, deck + rail / 2), hm, bob, bevel=0.02,
            coll=coll)
        box(f"{name}_cap{sx}", (0.18, main + 0.1, 0.07), (sx * (W / 2 - 0.06), 0, deck + rail + 0.02), rm, bob,
            bevel=0.02, coll=coll)
        box(f"{name}_band{sx}", (0.04, main + 0.2, 0.22), (sx * (W / 2 + 0.005), 0, deck - 0.35),
            mat(band, rough=0.5), bob, bevel=0.01, coll=coll)
    return main


def _mast(name, bob, y, h, deck, coll, sail_png, sail_w, sail_h, sail_col, yard_col="#6A4A2A"):
    """Mast, yard and a square sail (body + painted decal on both faces) facing the bow."""
    mm = mat("#7A5A3A", rough=0.7)
    cylinder(f"{name}_mast", 0.14, h, (0, y, deck + h / 2), mm, bob, verts=10, coll=coll)
    top = deck + h - 0.4
    cylinder(f"{name}_yard", 0.09, sail_w + 0.8, (0, y - 0.18, top), mat(yard_col, rough=0.7), bob, rot=(0, D(90), 0),
             verts=8, coll=coll)
    sp = empty(f"{name}_sail", (0, y - 0.28, top - sail_h / 2 - 0.1), bob, coll)
    sp.rotation_euler = (D(-6), 0, 0)
    box(f"{name}_sailb", (sail_w, 0.04, sail_h), (0, 0, 0), mat(sail_col, rough=0.9), sp, bevel=0, coll=coll)
    decal(f"{name}_sailf", sail_png, (sail_w, sail_h), (0, -0.03, 0), sp, coll=coll, rough=0.9)
    decal(f"{name}_sailk", sail_png, (sail_w, sail_h), (0, 0.03, 0), sp, rot=(0, 0, D(180)), coll=coll, rough=0.9)
    rope = mat("#5A4A32", rough=0.9)
    PR.tube(f"{name}_stay0", (0, y, deck + h), (0, -4.0 if y > -4 else y - 3, deck + 0.6), 0.025, rope, bob, coll,
            verts=5)
    PR.tube(f"{name}_stay1", (0, y, deck + h), (0, 4.5, deck + 0.8), 0.025, rope, bob, coll, verts=5)
    return sp


def _oars(name, bob, n, W, deck, y0, y1, coll, length=4.6):
    """n oars per side (pivots "<name>_oar{L|R}{k}"), resting at an angle into the water; row() animates them."""
    m = mat("#9A7A50", rough=0.7)
    for side, sx in (("L", 1), ("R", -1)):
        for k in range(n):
            y = y0 + (y1 - y0) * k / max(1, n - 1)
            pv = empty(f"{name}_oar{side}{k}", (sx * (W / 2 + 0.05), y, deck - 0.15), bob, coll)
            pv.rotation_euler = (0, D(-72 * sx), 0)
            box(f"{name}_oars{side}{k}", (0.07, 0.07, length), (0, 0, -length / 2 + 0.3), m, pv, bevel=0, coll=coll)
            box(f"{name}_oarb{side}{k}", (0.05, 0.3, 0.7), (0, 0, -length + 0.4), m, pv, bevel=0.01, coll=coll)


def merchant(name, loc, rot_z, coll):
    """Caesar's Roman merchant ship (corbita): round hull with blue and red bands, big cream sail with red
    stripes, a small foresail on a slanted mast, the swan neck at the stern, a deck cabin, cargo of amphoras and
    sacks, two steering oars. Deck at SHIPS["merchant"][2]."""
    L, W, deck = SHIPS["merchant"]
    root = PR.root_of(name, loc, rot_z, coll=coll)
    bob = empty(f"{name}_bob", (0, 0, 0), root, coll)
    main = _hull(name, bob, L, W, deck, "#8A5A34", "#2E6AB8", coll, bow_up=0.5, stern_up=1.1, rail=0.5,
                 rail_col="#B8322E")
    _mast(name, bob, -0.6, 8.5, deck, coll, f"{P}sail_m.png", 5.4, 4.4, "#EADCB8")
    fm = empty(f"{name}_fore", (0, -L / 2 + 1.0, deck + 0.5), bob, coll)               # artemon (foresail)
    fm.rotation_euler = (D(35), 0, 0)
    cylinder(f"{name}_foremast", 0.08, 3.4, (0, 0, 1.7), mat("#7A5A3A"), fm, verts=8, coll=coll)
    box(f"{name}_foresail", (1.6, 0.04, 1.2), (0, -0.08, 2.6), mat("#EADCB8", rough=0.9), fm, rot=(D(-35), 0, 0),
        bevel=0, coll=coll)
    ys = L / 2 - 0.4                                                  # swan neck at the stern
    sn = mat("#8A5A34", rough=0.6)
    for k in range(5):
        a = D(-18 * k)
        box(f"{name}_swan{k}", (0.3, 0.32, 0.55), (0, ys + 0.25 - k * 0.12 - 0.02 * k * k, deck + 1.3 + k * 0.42), sn, bob,
            rot=(a, 0, 0), bevel=0.06, coll=coll)
    box(f"{name}_swanhead", (0.28, 0.5, 0.26), (0, ys - 0.62, deck + 3.4), mat(GOLD, metal=0.8, rough=0.3), bob,
        bevel=0.08, coll=coll)
    cone(f"{name}_swanbeak", 0.08, 0.3, (0, ys - 0.95, deck + 3.37), mat("#E8862A"), bob, rot=(D(90), 0, 0), verts=4,
         coll=coll)
    cab = (W - 0.9, 1.7, 1.3)
    box(f"{name}_cabin", cab, (0, main / 2 - 1.1, deck + cab[2] / 2), wood("#A07A4E"), bob, bevel=0.06, coll=coll)
    box(f"{name}_cabroof", (cab[0] + 0.3, cab[1] + 0.3, 0.12), (0, main / 2 - 1.1, deck + cab[2] + 0.06),
        mat("#B8322E", rough=0.6), bob, bevel=0.03, coll=coll)
    box(f"{name}_cabdoor", (0.6, 0.05, 0.95), (0, main / 2 - 1.1 - cab[1] / 2 - 0.02, deck + 0.5),
        mat("#4A2E1A", rough=0.8), bob, bevel=0.01, coll=coll)
    for sx in (-1, 1):                                                # steering oars
        so = empty(f"{name}_steer{sx}", (sx * (W / 2 + 0.15), L / 2 - 1.3, deck + 0.6), bob, coll)
        so.rotation_euler = (D(-25), D(-12 * sx), 0)
        box(f"{name}_steers{sx}", (0.1, 0.1, 3.0), (0, 0, -1.0), mat("#6A4A2A"), so, bevel=0, coll=coll)
        box(f"{name}_steerb{sx}", (0.06, 0.5, 1.0), (0, 0, -2.4), mat("#6A4A2A"), so, bevel=0.01, coll=coll)
    for k, (x, y) in enumerate(((1.15, -2.7), (1.15, -2.1), (-1.15, -2.7), (-1.15, -2.1), (1.2, 0.6), (1.2, 1.2))):
        amphora(f"{name}_amph{k}", (x, y, deck), coll, s=0.9, parent=bob)
    for k, (x, y) in enumerate(((-1.15, 0.6), (-1.1, 1.15))):
        sack(f"{name}_sack{k}", (x, y, deck), coll, s=0.9, rot_z=D(20 * k), parent=bob)
    coil(f"{name}_coil", (0.9, -3.4, deck + 0.005), coll, parent=bob, r=0.28)
    return root


def pirate_galley(name, loc, rot_z, coll):
    """The pirates' galley: long low dark hull with a red band, a bronze ram, a curling bow post, 8 oars a side,
    a patched sail, barrels and a rope ladder. Deck at SHIPS["pirate"][2]."""
    L, W, deck = SHIPS["pirate"]
    root = PR.root_of(name, loc, rot_z, coll=coll)
    bob = empty(f"{name}_bob", (0, 0, 0), root, coll)
    main = _hull(name, bob, L, W, deck, "#4A3626", "#A8281E", coll, bow_up=0.9, stern_up=0.9, rail=0.42,
                 deck_col="#9A7A52", rail_col="#2A1E16")
    cone(f"{name}_ram", 0.32, 1.4, (0, -L / 2 - 0.5, 0.05), mat(BRONZE, metal=0.85, rough=0.3), bob, rot=(D(90), 0, 0),
         verts=4, coll=coll)
    for k in range(4):                                                # bow post curling back
        box(f"{name}_bowpost{k}", (0.24, 0.26, 0.5), (0, -L / 2 + 0.6 + k * 0.1 + 0.03 * k * k, deck + 1.2 + k * 0.38),
            mat("#3A2A1E"), bob, rot=(D(16 * k), 0, 0), bevel=0.05, coll=coll)
    for k in range(3):
        box(f"{name}_sternpost{k}", (0.22, 0.24, 0.5), (0, L / 2 - 0.5 - k * 0.12, deck + 1.1 + k * 0.4),
            mat("#3A2A1E"), bob, rot=(D(-18 * k), 0, 0), bevel=0.05, coll=coll)
    _mast(name, bob, 0.4, 7.0, deck, coll, f"{P}sail_p.png", 5.0, 4.0, "#9A8A6E", yard_col="#4A3626")
    _oars(name, bob, 8, W, deck, -main / 2 + 0.6, main / 2 - 0.6, coll)
    for k, (x, y) in enumerate(((0.85, 2.6), (-0.85, 3.1), (0.8, 3.4))):
        barrel(f"{name}_barrel{k}", (x, y, deck), coll, s=0.7, parent=bob)
    coil(f"{name}_coil", (-0.8, -3.2, deck + 0.005), coll, parent=bob, r=0.3)
    for k in range(2):                                                # boarding ropes from the yard
        PR.tube(f"{name}_rope{k}", (-1.6 + k * 3.2, 0.2, deck + 6.6), (-1.0 + k * 2.0, -1.4, deck + 0.3), 0.03,
                mat("#5A4A32", rough=0.9), bob, coll, verts=5)
    return root


def roman_warship(name, loc, rot_z, coll):
    """Roman warship: long hull with a red top band, a row of red shields along the rails, the painted eye at the
    bow, a bronze ram, the fan-shaped stern (aplustre), 10 oars a side, a red sail with a gold wreath, a small
    fighting tower at the bow. Deck at SHIPS["roman"][2]."""
    L, W, deck = SHIPS["roman"]
    root = PR.root_of(name, loc, rot_z, coll=coll)
    bob = empty(f"{name}_bob", (0, 0, 0), root, coll)
    main = _hull(name, bob, L, W, deck, "#5A3A2A", "#C8242A", coll, bow_up=0.7, stern_up=1.4, rail=0.55,
                 deck_col="#B89468", rail_col="#C8242A")
    cone(f"{name}_ram", 0.38, 1.8, (0, -L / 2 - 0.7, 0.05), mat(BRONZE, metal=0.85, rough=0.3), bob, rot=(D(90), 0, 0),
         verts=4, coll=coll)
    for sx in (-1, 1):
        decal(f"{name}_eye{sx}", f"{P}eye.png", (0.9, 0.56), (sx * (W * 0.84 / 2 + 0.03), -main / 2 - 0.7, deck - 0.2),
              bob, rot=(0, 0, D(90 if sx > 0 else -90)), coll=coll, rough=0.5)
        n = 12
        for k in range(n):                                            # shields on the bulwark (outside)
            y = -main / 2 + 0.5 + k * (main - 1.0) / (n - 1)
            decal(f"{name}_shd{sx}_{k}", f"{P}shield.png", (0.5, 0.78), (sx * (W / 2 + 0.06), y, deck + 0.1), bob,
                  rot=(0, 0, D(90 if sx > 0 else -90)), coll=coll, rough=0.45)
    ys = L / 2 - 0.4                                                  # the aplustre
    for k in range(5):
        a = D(-30 + 15 * k)
        box(f"{name}_apl{k}", (0.16, 0.18, 2.2), (math.sin(a) * 0.4, ys, deck + 2.4), mat("#5A3A2A", rough=0.6), bob,
            rot=(D(-28), a, 0), bevel=0.04, coll=coll)
        sphere(f"{name}_aplt{k}", 0.1, (math.sin(a) * 1.4, ys - 0.5, deck + 3.4), mat(GOLD, metal=0.8, rough=0.3), bob,
               segs=8, coll=coll)
    _mast(name, bob, 0.3, 9.0, deck, coll, f"{P}sail_r.png", 6.0, 5.0, "#B02A26", yard_col="#5A3A2A")
    _oars(name, bob, 10, W, deck, -main / 2 + 0.6, main / 2 - 0.6, coll, length=5.0)
    for k, (x, y) in enumerate(((1.2, 3.6), (-1.2, 4.2))):
        barrel(f"{name}_barrel{k}", (x, y, deck), coll, s=0.7, parent=bob)
    return root


def rowboat(name, loc, rot_z, coll):
    """The companions' rowboat: blue-green hull, two thwarts, two oars (pivots "<name>_oarL0", "<name>_oarR0")."""
    L, W, seat = SHIPS["boat"]
    root = PR.root_of(name, loc, rot_z, coll=coll)
    bob = empty(f"{name}_bob", (0, 0, 0), root, coll)
    hm = strakes("#3A7A8A")
    box(f"{name}_bottom", (W - 0.3, L - 0.8, 0.25), (0, 0, 0.02), hm, bob, bevel=0.1, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_side{sx}", (0.08, L - 0.6, 0.5), (sx * (W / 2 - 0.05), 0, 0.3), hm, bob, rot=(0, D(-8 * sx), 0),
            bevel=0.02, coll=coll)
        box(f"{name}_gun{sx}", (0.12, L - 0.5, 0.06), (sx * (W / 2 - 0.02), 0, 0.57), mat("#E8DCC0"), bob, bevel=0.02,
            coll=coll)
    for sy in (-1, 1):
        box(f"{name}_end{sy}", (W * 0.6, 0.5, 0.55), (0, sy * (L / 2 - 0.3), 0.3), hm, bob, bevel=0.12, coll=coll)
    for k, y in enumerate((-0.7, 0.7)):
        box(f"{name}_thwart{k}", (W - 0.2, 0.3, 0.06), (0, y, seat), wood("#B8946A"), bob, bevel=0.01, coll=coll)
    _oars(name, bob, 1, W, 0.75, 0.0, 0.0, coll, length=2.6)
    return root


def ship_parts(name):
    """(root, bob pivot) of a ship built in the world."""
    return bpy.data.objects.get(name), bpy.data.objects.get(f"{name}_bob")


def on_deck(ch, ship, x, y, deck, rot_z=0.0):
    """Puts a character on a ship's deck: parented to its bob pivot, at local (x, y), facing rot_z (relative to the
    ship; 0 = towards the bow)."""
    _root, bob = ship_parts(ship)
    ch.root.parent = bob
    ch.root.location = (x, y, deck + 0.02)
    ch.root.rotation_euler = (0, 0, rot_z)
    return ch


def bob(ship, f0, f1, amp=1.0, seed=1, period=34):
    """Gentle rocking of a ship: roll, pitch and heave of its bob pivot (keeps going past the cut)."""
    r = random.Random(seed)
    _root, pv = ship_parts(ship)
    if pv is None:
        return
    f, k = f0, 0
    while f <= f1 + 40:
        s = 1 if k % 2 else -1
        key(pv, f, loc=(0, 0, s * 0.05 * amp), rot=(D(s * 0.9 * amp + r.uniform(-0.3, 0.3)), D(-s * 1.4 * amp), 0))
        k += 1
        f += period // 2 + r.randint(-3, 3)
    smooth(pv)


def sail(ship, f0, f1, p0, p1, rot_z=None):
    """Moves a ship from p0 to p1 (constant speed, keeps going past the cut), facing its direction of travel
    unless rot_z is given."""
    root, _pv = ship_parts(ship)
    if root is None:
        return
    rz = rot_z if rot_z is not None else math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
    p0 = tuple(p0)
    p1 = tuple(p1)
    key(root, f0, loc=p0, rot=(0, 0, rz))
    key(root, f1, loc=p1, rot=(0, 0, rz))
    linear(root)


def place_ship(ship, loc, rot_z):
    """Puts a ship somewhere else for this shot (static)."""
    root, _pv = ship_parts(ship)
    if root is not None:
        root.location = tuple(loc)
        root.rotation_euler = (0, 0, rot_z)


def row(ship, f0, f1, n, period=18, sides=("L", "R")):
    """Rowing: every oar of the ship sweeps fore and aft (blade in the water on the power stroke, lifted on the
    way back)."""
    for side in sides:
        sx = 1 if side == "L" else -1
        for k in range(n):
            pv = bpy.data.objects.get(f"{ship}_oar{side}{k}")
            if pv is None:
                continue
            f, j = f0, 0
            while f <= f1 + 40:
                if j % 2 == 0:
                    key(pv, f, rot=(0, D(-72 * sx), D(-24 * sx)))
                else:
                    key(pv, f, rot=(0, D(-62 * sx), D(22 * sx)))
                j += 1
                f += period // 2
            smooth(pv)


def wake(name, ship, coll=None):
    """White foam at the bow and along the sides of a sailing ship (parented to its root, not its bob)."""
    root, _pv = ship_parts(ship)
    kind = "merchant" if "merchant" in ship else ("pirate" if "pirate" in ship else
                                                   ("roman" if "roman" in ship else "boat"))
    L, W, _d = SHIPS[kind]
    foam = mat("#F2F8FA", rough=0.6)
    out = []
    for k, (x, y, sx, sy) in enumerate(((0, -L / 2 - 0.3, 1.4, 0.9), (W / 2 + 0.3, -L / 4, 0.5, L * 0.3),
                                        (-W / 2 - 0.3, -L / 4, 0.5, L * 0.3), (W / 2 + 0.6, L / 4, 0.4, L * 0.35),
                                        (-W / 2 - 0.6, L / 4, 0.4, L * 0.35), (0, L / 2 + 1.5, W * 0.5, 2.5))):
        sp = sphere(f"{name}{k}", 1.0, (x, y, 0.03), foam, root, segs=12, coll=coll)
        sp.scale = (sx, sy, 0.05)
        out.append(sp)
    return out


def ships(coll):
    merchant(f"{P}merchant", MERCH_SEA, 0.0, coll)
    pirate_galley(f"{P}pirate", PIRATE_DOCK, 0.0, coll)
    roman_warship(f"{P}roman1", ROMAN_DOCK, D(90), coll)
    roman_warship(f"{P}roman2", ROMAN_DOCK2, D(90), coll)
    rowboat(f"{P}boat", ROWBOAT_BEACH, D(20), coll)


def jetty(coll):
    """Wooden jetty from the beach out to the galley: posts in pairs, a plank deck, bollards, a few crates."""
    y0, y1 = -12.5, -29.0
    L = y0 - y1
    box(f"{P}jetty_deck", (2.0, L, 0.1), (JETTY_X, (y0 + y1) / 2, JETTY_Z - 0.05), wood("#9A7A52", pscale=0.4), None,
        bevel=0.02, coll=coll)
    pm = mat("#6A5240", rough=0.9, noise=0.15)
    y = y0
    while y >= y1:
        for sx in (-1, 1):
            box(f"{P}jpost{sx}_{y:.0f}", (0.2, 0.2, 2.0), (JETTY_X + sx * 0.95, y, JETTY_Z - 0.75), pm, None,
                bevel=0.03, coll=coll)
        y -= 2.2
    for sx in (-1, 1):
        box(f"{P}jbeam{sx}", (0.14, L, 0.16), (JETTY_X + sx * 0.95, (y0 + y1) / 2, JETTY_Z - 0.16), pm, None,
            bevel=0.02, coll=coll)
    for k, yy in enumerate((-18.0, -24.0)):
        cylinder(f"{P}bollard{k}", 0.14, 0.4, (JETTY_X + 0.75, yy, JETTY_Z + 0.2), mat("#4A3A2A"), None, verts=10,
                 coll=coll)
    box(f"{P}jramp", (2.0, 2.6, 0.1), (JETTY_X, -11.4, (JETTY_Z + BEACH_Z) / 2), wood("#9A7A52", pscale=0.4), None,
        rot=(D(14), 0, 0), bevel=0.02, coll=coll)
    crate(f"{P}jcrate0", (JETTY_X - 0.4, -26.0, JETTY_Z), D(10), coll, s=0.9)
    barrel(f"{P}jbarrel0", (JETTY_X - 0.5, -27.2, JETTY_Z), coll, s=0.8)
    PR.tube(f"{P}moor0", (JETTY_X + 0.75, -18.0, JETTY_Z + 0.35), (PIRATE_DOCK[0] - 1.3, -18.8, 1.4), 0.03,
            mat("#5A4A32"), None, coll, verts=5)
    PR.tube(f"{P}moor1", (JETTY_X + 0.75, -24.0, JETTY_Z + 0.35), (PIRATE_DOCK[0] - 1.3, -25.0, 1.4), 0.03,
            mat("#5A4A32"), None, coll, verts=5)


# =============================================================================== the town
def roman_house(name, loc, rot_z, coll, seed=0, w=None, d=None, h=None):
    """White / cream house with a red tile roof, small dark windows, a door, sometimes a second floor, a balcony
    or a pergola with a vine. Front = local -Y."""
    r = random.Random(seed)
    w = w or r.uniform(6, 9)
    d = d or r.uniform(5, 7.5)
    h = h or r.choice([3.4, 3.4, 6.2])
    root = PR.root_of(name, loc, rot_z, coll=coll)
    wall = mat(r.choice(PLASTER), rough=0.8, noise=0.06)
    box(f"{name}_b", (w, d, h + 1.0), (0, 0, (h - 1.0) / 2), wall, root, bevel=0.06, coll=coll)
    box(f"{name}_base", (w + 0.1, d + 0.1, 0.5), (0, 0, 0.2), mat("#C8B898", rough=0.9), root, bevel=0.04, coll=coll)
    PR.gable_roof(f"{name}_r", (w + 0.8, d + 0.8), r.uniform(1.4, 2.0), (0, 0, h),
                  mat(ROOF, rough=0.7, pattern="shingles", pscale=0.6), root, coll)
    dark = mat("#3A2A24", rough=0.9)
    for k in range(3):
        x = -w / 3 + k * w / 3
        if k == 1:
            box(f"{name}_door", (1.1, 0.1, 2.1), (x, -d / 2 - 0.02, 1.05), mat("#6A3A22", rough=0.7), root, bevel=0.02,
                coll=coll)
        else:
            box(f"{name}_w{k}", (0.7, 0.1, 0.8), (x, -d / 2 - 0.02, 2.1), dark, root, bevel=0.02, coll=coll)
        if h > 4:
            box(f"{name}_u{k}", (0.7, 0.1, 0.8), (x, -d / 2 - 0.02, 4.8), dark, root, bevel=0.02, coll=coll)
    if h > 4 and r.random() < 0.5:
        box(f"{name}_balc", (w * 0.5, 0.8, 0.12), (0, -d / 2 - 0.4, 3.6), wood("#8A6A44"), root, bevel=0.02, coll=coll)
        for k in range(5):
            box(f"{name}_balp{k}", (0.06, 0.06, 0.6), (-w * 0.23 + k * w * 0.115, -d / 2 - 0.75, 3.95), mat(WOOD_D),
                root, bevel=0, coll=coll)
    elif r.random() < 0.6:
        for sx in (-1, 1):
            box(f"{name}_perp{sx}", (0.14, 0.14, 2.4), (sx * w * 0.3, -d / 2 - 1.4, 1.2), mat(WOOD_D), root,
                bevel=0.02, coll=coll)
        box(f"{name}_perr", (w * 0.7, 1.6, 0.1), (0, -d / 2 - 0.7, 2.45), wood("#8A6A44"), root, bevel=0.02, coll=coll)
        for k in range(4):
            sp = sphere(f"{name}_vine{k}", 0.45, (-w * 0.25 + k * w * 0.17, -d / 2 - 0.8, 2.6),
                        mat("#4A8A3A", rough=0.8, noise=0.2), root, segs=10, coll=coll)
            sp.scale = (1.4, 1.0, 0.5)
    for sx in (-1, 1):                                                 # flower pots by the door
        if r.random() < 0.6:
            frustum(f"{name}_pot{sx}", 0.22, 0.28, 0.45, (sx * 0.95, -d / 2 - 0.4, 0.22), mat(TERRACOTTA, rough=0.6),
                    root, verts=10, coll=coll)
            sphere(f"{name}_potp{sx}", 0.3, (sx * 0.95, -d / 2 - 0.4, 0.6), mat("#4A8A3A", rough=0.8), root, segs=10,
                   coll=coll)
    return root


def temple(name, loc, coll):
    """The temple: a podium (top TEMPLE_Z) with wide steps on its south side, 6 columns in front and 4 on each
    side, an entablature with a gold band, a stepped pediment, a red tile roof, gold statues on the corners."""
    root = empty(name, loc, coll=coll)
    marb = mat(MARBLE, rough=0.5, noise=0.04)
    pw, pd = 16.0, 22.0
    hz = TEMPLE_Z - TOWN_Z
    box(f"{name}_podium", (pw, pd, hz), (0, 0, hz / 2), stone("#E2D8C2", 1.6), root, bevel=0.08, coll=coll)
    box(f"{name}_podcap", (pw + 0.3, pd + 0.3, 0.25), (0, 0, hz - 0.1), marb, root, bevel=0.05, coll=coll)
    nst = 10
    for k in range(nst):                                               # the steps (south side)
        sh = hz * (k + 1) / nst
        box(f"{name}_step{k}", (pw - 2.0, 1.0 + 0.0, sh), (0, -pd / 2 - (nst - k) * 1.0 + 0.5, sh / 2), marb, root,
            bevel=0.03, coll=coll)
    colh = 8.0
    cm = mat("#F2ECDE", rough=0.45, noise=0.03)
    cols = [(-pw / 2 + 1.3 + k * (pw - 2.6) / 5, -pd / 2 + 1.6) for k in range(6)]
    cols += [(sx * (pw / 2 - 1.3), -pd / 2 + 1.6 + k * 4.2) for sx in (-1, 1) for k in range(1, 5)]
    for k, (x, y) in enumerate(cols):
        cylinder(f"{name}_col{k}", 0.55, colh, (x, y, hz + colh / 2), cm, root, verts=16, coll=coll)
        box(f"{name}_cap{k}", (1.4, 1.4, 0.35), (x, y, hz + colh + 0.17), marb, root, bevel=0.05, coll=coll)
        box(f"{name}_bas{k}", (1.3, 1.3, 0.3), (x, y, hz + 0.15), marb, root, bevel=0.05, coll=coll)
    box(f"{name}_cella", (pw - 5.0, pd - 7.0, colh), (0, 2.0, hz + colh / 2), mat("#E8DECA", rough=0.6, noise=0.04),
        root, bevel=0.05, coll=coll)
    box(f"{name}_door", (2.4, 0.1, 4.5), (0, 2.0 - (pd - 7.0) / 2 - 0.05, hz + 2.25), mat("#6A4426", rough=0.6), root,
        bevel=0.03, coll=coll)
    eh = hz + colh + 0.35
    box(f"{name}_arch", (pw + 0.2, pd + 0.2, 1.0), (0, 0, eh + 0.5), marb, root, bevel=0.05, coll=coll)
    box(f"{name}_frieze", (pw + 0.25, pd + 0.25, 0.25), (0, 0, eh + 0.55), mat(GOLD, metal=0.6, rough=0.35), root,
        bevel=0.02, coll=coll)
    box(f"{name}_corn", (pw + 0.8, pd + 0.8, 0.3), (0, 0, eh + 1.15), marb, root, bevel=0.05, coll=coll)
    rz = eh + 1.3
    roof = PR.gable_roof(f"{name}_roof", (pd + 0.8, pw + 0.8), 3.4, (0, 0, rz),
                         mat(ROOF, rough=0.7, pattern="shingles", pscale=0.7), root, coll)
    roof.rotation_euler = (0, 0, D(90))
    for k in range(6):                                                 # stepped pediment in front of the roof end
        w = (pw + 0.6) * (1 - k / 6)
        box(f"{name}_ped{k}", (w, 0.3, 0.57), (0, -pd / 2 - 0.55, rz + 0.28 + k * 0.56), marb, root, bevel=0.03,
            coll=coll)
    sphere(f"{name}_pedorn", 0.5, (0, -pd / 2 - 0.62, rz + 1.6), mat(GOLD, metal=0.8, rough=0.3), root, segs=12,
           coll=coll)
    for sx in (-1, 1):                                                 # gold figures on the corners
        st = empty(f"{name}_statue{sx}", (sx * (pw / 2 - 0.2), -pd / 2 - 0.4, rz + 0.1), root, coll)
        g = mat(GOLD, metal=0.8, rough=0.3)
        box(f"{name}_stb{sx}", (0.5, 0.4, 1.2), (0, 0, 0.6), g, st, bevel=0.06, coll=coll)
        box(f"{name}_sth{sx}", (0.36, 0.34, 0.36), (0, 0, 1.4), g, st, bevel=0.06, coll=coll)
        box(f"{name}_sta{sx}", (0.16, 0.16, 0.8), (-sx * 0.3, 0, 1.4), g, st, rot=(0, D(-sx * 30), 0), bevel=0.03,
            coll=coll)
    for sx in (-1, 1):                                                 # bronze braziers on the podium
        frustum(f"{name}_braz{sx}", 0.3, 0.55, 0.5, (sx * 5.5, -pd / 2 + 0.6, hz + 1.2), mat(BRONZE, metal=0.8,
                                                                                         rough=0.3),
                root, verts=12, coll=coll)
        box(f"{name}_brazl{sx}", (0.12, 0.12, 1.0), (sx * 5.5, -pd / 2 + 0.6, hz + 0.5), mat(BRONZE, metal=0.8,
                                                                                         rough=0.3),
            root, bevel=0.02, coll=coll)
        cone(f"{name}_brazf{sx}", 0.3, 0.7, (sx * 5.5, -pd / 2 + 0.6, hz + 1.75), mat("#FFB23A", emit="#FF9A2A",
                                                                                   emit_strength=5.0),
             root, verts=6, coll=coll)
    return root


def aqueduct(name, x0, x1, y, coll, h=16.0, base_z=0.0):
    """Two tiers of arches (piers + lintels, blocky) from x0 to x1 along y, with the water channel on top."""
    root = empty(name, (0, y, base_z), coll=coll)
    st = stone("#D2C2A0", 1.6)
    n = int((x1 - x0) / 6.0)
    for k in range(n + 1):
        x = x0 + k * 6.0
        box(f"{name}_p{k}", (1.6, 2.4, h * 0.55), (x, 0, h * 0.275), st, root, bevel=0.05, coll=coll)
        box(f"{name}_q{k}", (1.2, 2.0, h * 0.38), (x, 0, h * 0.55 + 0.9 + h * 0.19), st, root, bevel=0.05, coll=coll)
    for k in range(n):
        x = x0 + k * 6.0 + 3.0
        box(f"{name}_l{k}", (6.0, 2.4, 1.6), (x, 0, h * 0.55 + 0.1), st, root, bevel=0.04, coll=coll)
        box(f"{name}_m{k}", (6.0, 2.0, 1.4), (x, 0, h * 0.93 + 0.7), st, root, bevel=0.04, coll=coll)
        for j, dx in enumerate((-1.8, 1.8)):                           # rounded corners of the arches
            box(f"{name}_a{k}_{j}", (1.0, 2.38, 1.0), (x + dx, 0, h * 0.55 - 0.9), st, root, rot=(0, D(45), 0),
                bevel=0.04, coll=coll)
    box(f"{name}_chan", (x1 - x0 + 1.6, 2.2, 0.8), ((x0 + x1) / 2, 0, h * 0.93 + 1.8), stone("#C8B898", 1.6), root,
        bevel=0.05, coll=coll)
    return root


def market_stall(name, loc, rot_z, coll, col="#B8322E", seed=0):
    """A stall with a striped awning, a counter, baskets of fruit and amphoras."""
    r = random.Random(seed)
    root = PR.root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_counter", (2.4, 0.8, 0.9), (0, 0, 0.45), wood("#9A6E40"), root, bevel=0.03, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_pole{sx}", (0.08, 0.08, 2.4), (sx * 1.15, -0.4, 1.2), mat(WOOD_D), root, bevel=0, coll=coll)
        box(f"{name}_poleb{sx}", (0.08, 0.08, 2.6), (sx * 1.15, 0.6, 1.3), mat(WOOD_D), root, bevel=0, coll=coll)
    for k in range(5):
        box(f"{name}_aw{k}", (0.5, 1.4, 0.05), (-1.0 + k * 0.5, 0.1, 2.5), mat(col if k % 2 else "#F2EEE4", rough=0.8),
            root, rot=(D(-10), 0, 0), bevel=0, coll=coll)
    fruit = ["#E8862A", "#C8302A", "#F6CE4A", "#6A2A6A", "#5A9A3A"]
    for k in range(3):
        frustum(f"{name}_bask{k}", 0.22, 0.28, 0.18, (-0.7 + k * 0.7, 0, 0.99), mat("#C89A5A", rough=0.9), root,
                verts=12, coll=coll)
        for j in range(5):
            sphere(f"{name}_fr{k}{j}", 0.07, (-0.7 + k * 0.7 + r.uniform(-0.14, 0.14), r.uniform(-0.14, 0.14), 1.12),
                   mat(fruit[(k + seed) % len(fruit)], rough=0.4), root, segs=8, coll=coll)
    amphora(f"{name}_amph", (1.5, 0.2, 0.0), coll, s=0.9, parent=root)
    return root


def statue(name, loc, rot_z, coll, col="#ECE4D2"):
    """A marble statue of a robed orator on a pedestal (arm raised): blocky, no face."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    st = mat(col, rough=0.5, noise=0.04)
    box(f"{name}_ped", (1.6, 1.6, 2.2), (0, 0, 1.1), stone("#D8CCB4", 1.0), root, bevel=0.05, coll=coll)
    box(f"{name}_legs", (0.8, 0.6, 1.4), (0, 0, 2.9), st, root, bevel=0.08, coll=coll)
    box(f"{name}_body", (0.9, 0.55, 1.0), (0, 0, 4.1), st, root, bevel=0.08, coll=coll)
    box(f"{name}_head", (0.5, 0.48, 0.5), (0, 0, 4.9), st, root, bevel=0.1, coll=coll)
    box(f"{name}_arm", (0.28, 0.28, 1.1), (-0.55, -0.2, 4.7), st, root, rot=(D(-35), D(-15), 0), bevel=0.05,
        coll=coll)
    box(f"{name}_drape", (0.35, 0.6, 1.2), (0.55, 0, 3.9), st, root, bevel=0.06, coll=coll)
    return root


def fountain(name, loc, coll):
    root = empty(name, loc, coll=coll)
    cylinder(f"{name}_basin", 2.0, 0.6, (0, 0, 0.3), stone("#D8CCB4", 0.8), root, verts=24, coll=coll)
    cylinder(f"{name}_water", 1.85, 0.05, (0, 0, 0.56), mat("#4AA6DC", rough=0.1, spec=0.8), root, verts=24, coll=coll)
    cylinder(f"{name}_col", 0.3, 1.6, (0, 0, 1.2), mat(MARBLE, rough=0.5), root, verts=12, coll=coll)
    cylinder(f"{name}_bowl", 0.7, 0.2, (0, 0, 2.0), mat(MARBLE, rough=0.5), root, verts=16, coll=coll)
    for k in range(4):
        a = k * math.pi / 2
        box(f"{name}_jet{k}", (0.08, 0.08, 1.2), (math.cos(a) * 0.9, math.sin(a) * 0.9, 1.4),
            mat("#BFE6FF", rough=0.1, alpha=0.6, emit="#BFE6FF", emit_strength=0.3), root,
            rot=(D(30) * math.sin(a), D(-30) * math.cos(a), 0), bevel=0, coll=coll)
    return root


def town(coll):
    """The harbour town: ground and quay with steps and mooring posts, the paved plaza with a fountain, stalls and
    a statue, the temple, rows of houses climbing the hill, an aqueduct, cypresses and stone pines, hills."""
    tx, ty, _ = TOWN
    box(f"{P}town_land", (260.0, 220.0, TOWN_Z + 1.0), (tx, QUAY_Y + 110.0, (TOWN_Z - 1.0) / 2),
        mat("#C8B890", rough=0.9, noise=0.05), None, bevel=0.1, coll=coll)
    box(f"{P}quay_edge", (90.0, 1.2, TOWN_Z + 1.2), (tx, QUAY_Y + 0.4, (TOWN_Z - 1.2) / 2 + 0.02),
        stone("#B8AC94", 1.2), None, bevel=0.05, coll=coll)
    for i in range(-4, 5):                                             # paved quay and plaza
        for j in range(0, 4):
            decal(f"{P}pave{i}_{j}", f"{P}plaza.png", (10.1, 10.1),
                  (tx + i * 10.0, QUAY_Y + 6.0 + j * 10.0, TOWN_Z + 0.006 + 0.0006 * ((i + j * 2) % 3)),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.8)
    for k, x in enumerate((tx - 6.0, tx + 6.0)):                       # steps down to the water
        for j in range(4):
            box(f"{P}qstep{k}_{j}", (3.0, 0.7, 0.3), (x, QUAY_Y - 0.25 - j * 0.6, TOWN_Z - 0.3 * (j + 1) + 0.15),
                stone("#B8AC94", 1.0), None, bevel=0.03, coll=coll)
    for k in range(12):                                                # mooring posts
        x = tx - 42.0 + k * 7.6
        if abs(x - tx) < 9:
            continue
        cylinder(f"{P}qpost{k}", 0.2, 0.7, (x, QUAY_Y + 0.6, TOWN_Z + 0.35), mat("#5A4A3A"), None, verts=10,
                 coll=coll)
    temple(f"{P}temple", (TEMPLE[0], TEMPLE[1], TOWN_Z), coll)
    fountain(f"{P}fountain", (tx - 12.0, PLAZA[1] + 4.0, TOWN_Z), coll)
    statue(f"{P}statue0", (tx + 12.5, PLAZA[1] + 6.0, TOWN_Z), D(-15), coll)
    for k, (dx, dy, rz, col) in enumerate(((-20.0, 4.0, 90, "#B8322E"), (-20.0, 10.0, 90, "#2E6AB8"),
                                           (20.0, 3.0, -90, "#E8862A"), (20.0, 9.0, -90, "#3A8A4A"))):
        market_stall(f"{P}stall{k}", (tx + dx, PLAZA[1] + dy, TOWN_Z), D(rz), coll, col=col, seed=k)
    r = random.Random(17)
    n = 0
    for sx in (-1, 1):                                                 # houses along the plaza (facing it)
        for j in range(4):
            x = tx + sx * 31.0
            y = QUAY_Y + 8.0 + j * 10.0
            roman_house(f"{P}house{n}", (x, y, TOWN_Z), D(-90 * sx), coll, seed=n, w=9.0, d=7.0)
            n += 1
    for j in range(5):                                                 # the waterfront row east and west
        for sx in (-1, 1):
            x = tx + sx * (42.0 + j * 10.0)
            roman_house(f"{P}house{n}", (x, QUAY_Y + 8.0 + r.uniform(0, 3), TOWN_Z), 0.0, coll, seed=n)
            n += 1
    for row_ in range(5):                                              # rows up the hill behind the temple
        y = TEMPLE[1] + 18.0 + row_ * 12.0
        z = TOWN_Z + row_ * 2.6
        if row_:
            box(f"{P}terrace{row_}", (200.0, 12.2, 2.6 * row_ + 0.02), (tx, y + 1.0, TOWN_Z + 1.3 * row_ - 0.01),
                mat("#C2B288", rough=0.9, noise=0.05), None, bevel=0.1, coll=coll)
        x = tx - 80.0 + r.uniform(0, 5)
        while x < tx + 80.0:
            if not (row_ == 0 and abs(x - tx) < 14):
                roman_house(f"{P}house{n}", (x, y, z), r.choice([0.0, 0.0, D(4), D(-4)]), coll, seed=n)
                n += 1
            x += r.uniform(9.5, 13.0)
        for k in range(4):
            cypress(f"{P}tcyp{row_}_{k}", (tx - 70.0 + k * 45.0 + r.uniform(-4, 4), y - 5.0, z), coll,
                    s=r.uniform(0.9, 1.3))
    aqueduct(f"{P}aqueduct", tx - 110.0, tx + 110.0, TEMPLE[1] + 82.0, coll, h=30.0, base_z=TOWN_Z)
    for k, (dx, dy) in enumerate(((-16.0, 18.0), (17.0, 22.0), (-36.0, 0.0), (38.0, 2.0))):
        cypress(f"{P}pcyp{k}", (tx + dx, PLAZA[1] + dy, TOWN_Z), coll, s=1.1)
    for k, (dx, dy) in enumerate(((-55.0, 30.0), (60.0, 26.0))):
        stone_pine(f"{P}tpine{k}", (tx + dx, PLAZA[1] + dy, TOWN_Z), coll, s=1.4, seed=10 + k)
    for k in range(7):                                                 # hills behind the town
        PR.mountain(f"{P}thill{k}", (tx - 180.0 + k * 60.0, QUAY_Y + 230.0 + r.uniform(-20, 30), 0.0),
                    r.uniform(70, 110), r.uniform(45, 80), r.choice(["#8AA05A", "#9AAA66", "#7E9452"]), coll, seed=60 + k)
    for k in range(10):                                                # boats in the harbour
        x = tx - 70.0 + k * 15.0 + r.uniform(-3, 3)
        if abs(x - ROMAN_DOCK[0]) < 12 or abs(x - ROMAN_DOCK2[0]) < 12:
            continue
        fishing_boat(f"{P}hboat{k}", (x, QUAY_Y - 4.0 - r.uniform(0, 3), 0.0), r.uniform(-0.3, 0.3) + D(90), coll,
                     seed=k)
    K.night_light("nl_cp_temple", (TEMPLE[0], TEMPLE[1] - 14.0, TEMPLE_Z + 4.0), power=3000, color="#FFC070",
                  coll=coll)


def fishing_boat(name, loc, rot_z, coll, seed=0):
    """A small harbour boat with a tiny triangular sail (cheap)."""
    r = random.Random(seed)
    root = PR.root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_h", (1.6, 5.0, 0.8), (0, 0, 0.15), strakes(r.choice(["#3A7A8A", "#B8643A", "#5A8A4A", "#E8DCC0"])),
        root, bevel=0.3, coll=coll)
    cylinder(f"{name}_m", 0.06, 3.6, (0, -0.4, 2.2), mat("#7A5A3A"), root, verts=6, coll=coll)
    box(f"{name}_s", (0.04, 2.0, 2.6), (0, 0.4, 2.2), mat("#EADCB8", rough=0.9), root, rot=(D(-12), 0, 0), bevel=0,
        coll=coll)
    return root


# =============================================================================== far away
def far_sea(coll):
    """Islets all around the island, mainland hills far away, distant sails, clouds, gulls."""
    r = random.Random(61)
    for k in range(14):
        a = D(k * 360 / 14 + r.uniform(-8, 8))
        rad = r.uniform(160, 420)
        x, y = math.cos(a) * rad, math.sin(a) * rad
        if math.hypot(x - TOWN[0], y - TOWN[1]) < 170:
            continue
        PR.mountain(f"{P}islet{k}", (x, y, -1.0), r.uniform(30, 70), r.uniform(12, 30),
                    r.choice(["#B9A784", "#A8A070", "#9AA266", "#B0A27E"]), coll, seed=k)
        for j in range(3):
            PR.tree_lo(f"{P}isletree{k}_{j}", (x + r.uniform(-12, 12), y + r.uniform(-12, 12), r.uniform(3, 7)), coll,
                       kind="round", s=r.uniform(1.0, 1.6), col=r.choice(["#6E8450", "#5A7A44"]))
    for k in range(20):
        a = D(k * 18 + r.uniform(-6, 6))
        rad = r.uniform(750, 1150)
        PR.mountain(f"{P}far{k}", (math.cos(a) * rad, math.sin(a) * rad, -2.0), r.uniform(180, 300),
                    r.uniform(50, 120), r.choice(["#8E9E70", "#9AA27A", "#A8A486", "#8A9A6A"]), coll, seed=100 + k)
    for k in range(7):                                                 # distant sails
        a = r.uniform(0, 2 * math.pi)
        rad = r.uniform(110, 260)
        fishing_boat(f"{P}farboat{k}", (math.cos(a) * rad, math.sin(a) * rad, 0.0), r.uniform(0, 6.28), coll, seed=k)
    K.clouds(coll, center=(0, 0), seed=7, n=24, rmin=260, rmax=620, zmin=70, zmax=150)
    gulls(f"{P}gulls0", (-10.0, -20.0, 22.0), coll, n=6, seed=2)
    gulls(f"{P}gulls1", (20.0, 10.0, 30.0), coll, n=4, seed=5)
    gulls(f"{P}gulls2", (TOWN[0] - 20.0, TOWN[1] - 10.0, 26.0), coll, n=5, seed=8)


def gulls(name, center, coll, n=5, seed=3, f_end=600):
    """White gulls circling (wings flapping in a loop)."""
    r = random.Random(seed)
    root = empty(name, center, coll=coll)
    m = mat("#F4F4F0", rough=0.7)
    tip = mat("#3A3A40", rough=0.7)
    for k in range(n):
        b = empty(f"{name}_b{k}", (r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(-2, 2)), root, coll)
        box(f"{name}_body{k}", (0.14, 0.45, 0.12), (0, 0, 0), m, b, bevel=0.04, coll=coll)
        for sx in (-1, 1):
            w = empty(f"{name}_w{k}{sx}", (sx * 0.06, 0, 0), b, coll)
            box(f"{name}_wing{k}{sx}", (0.6, 0.2, 0.02), (sx * 0.3, 0, 0), m, w, bevel=0, coll=coll)
            box(f"{name}_tip{k}{sx}", (0.15, 0.18, 0.025), (sx * 0.6, 0, 0), tip, w, bevel=0, coll=coll)
            ph = r.randint(0, 8)
            key(w, 1 + ph, rot=(0, D(-25 * sx), 0))
            key(w, 8 + ph, rot=(0, D(22 * sx), 0))
            key(w, 15 + ph, rot=(0, D(-25 * sx), 0))
            PR.cyclic(w)
    key(root, 1, rot=(0, 0, 0))
    key(root, f_end, rot=(0, 0, D(360 * f_end / 400)))
    linear(root)
    return root


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (called by build_world.py --world caesar_pirates)."""
    sc = bpy.context.scene
    K.sky(sc)
    coll = coll or C.collection(LOC)
    sea(coll)
    island(coll)
    camp(coll)
    vegetation(coll)
    jetty(coll)
    ships(coll)
    town(coll)
    far_sea(coll)
    mood("day")
    K.only(LOC)
    print("CAESAR UND DIE PIRATEN:", len(bpy.data.objects), "objects")
    return coll
