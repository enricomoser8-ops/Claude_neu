"""TILSIT 1807: a sunny meadow at a forest edge near Tilsit (East Prussia), July 1807, set up for the imperial
rabbit hunt after the peace of Tilsit. World of the test clip videos/00-napoleon-test.

Layout (x = east, y = north; 1 unit = 1 m; ground top at z = 0, characters stand at GZ):
- NAPO_SPOT (0, 0): where Napoleon stands, on the meadow in front of the IMPERIAL TENT (big striped marquee,
  y = 8). The camp: 5 striped white / blue marquees with tricolour pennants west of him (x -7..-18), a flag mast,
  a rifle rack, crates, baskets, a camp table with a map.
- The DIRT TRACK runs north-south at x = TRACK_X; the dark-green IMPERIAL CARRIAGE (gold trim, crest "N",
  two blocky bay horses) waits on it at CARRIAGE_POS, horses to the south (its west door faces Napoleon).
- The HUNT: rabbit cages (doors open) and baskets south-west at y -8..-12 (the beaters let the rabbits out
  there), a split-rail fence along the south of the meadow (y = -16), the swarm comes from RABBIT_SRC.
- The FOREST EDGE to the north (y 16..30): detailed oaks, pines and birches with bushes in front, then dense
  cheap trees up to y = 140; isolated trees and bushes on the meadow.
- Far away: a village with a red-brick CHURCH TOWER (landmark seen in the fly-in) at VILLAGE, rolling green
  hills in a ring at 380-650 m, round clouds, a flock of birds.
Moods: mood("day") (bright summer morning, the default), "golden" (late afternoon).

    blender -b --factory-startup -P tools/blender/build_world.py -- --world tilsit1807 --out assets/blender/tilsit1807.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere
from .rig import frustum
from .tex import decal

D = math.radians
P = "ti_"                                   # prefix of every object and texture of this world
GZ = 0.02                                   # where feet stand (just above the meadow decals)
NAPO_SPOT = (0.0, 0.0, GZ)
TENT_POS = (0.0, 8.0, 0.0)                  # the imperial tent, behind Napoleon
TRACK_X = 7.5                               # centre of the dirt track (runs along y)
CARRIAGE_POS = (TRACK_X, 3.0, 0.0)          # centre of the carriage body; horses to the north
CARRIAGE_DOOR = (TRACK_X - 1.3, 3.0, GZ)    # where you reach the door (west side)
RABBIT_SRC = (-3.0, -11.0, GZ)              # the open cages: where the swarm comes from
BERTHIER_SPOT = (-1.7, 0.9, GZ)
SOLDIER_SPOTS = [(2.0, 1.6, GZ), (3.1, 1.9, GZ), (4.2, 2.2, GZ), (-3.3, 2.4, GZ)]
VILLAGE = (-70.0, 250.0, 0.0)
CHURCH_TOWER = (VILLAGE[0] + 18.0, VILLAGE[1] + 10.0, 0.0)

MOODS = {
    # bright summer morning: deep blue sky, round clouds, sun from the south-east (lights faces turned south)
    "day": dict(ground="#5E9A3A", horizon="#9CD2F5", zenith="#2470DC", strength=1.05, sun=2.8, sun_col="#FFF0D6",
                sun_rot=(44, 35), fill=0.75, fill_col="#A8C4FF", haze=(160.0, 1100.0, 0.18, "#B4D8F2"),
                clouds=("#FFFFFF", 0.45)),
    # late afternoon: warm low sun from the south-west, long shadows, peach horizon
    "golden": dict(ground="#6A8A3A", horizon="#FFC890", zenith="#4A78CE", strength=1.0, sun=3.2, sun_col="#FFC48A",
                   sun_rot=(17, -30), fill=0.6, fill_col="#9AB0FF", haze=(140.0, 1000.0, 0.22, "#F6C8A0"),
                   clouds=("#FFE0C6", 0.5)),
}

GRASS = ["#5E9C3A", "#6FAE45", "#4E8A32", "#7CBA4E"]
FLOWERS = ["#F6F2E6", "#F6D24A", "#B88AE0", "#E8505A", "#F6F2E6", "#6A9AE8"]
WOOD = "#8A6038"
WOOD_D = "#5E3E22"
GOLD = "#E3B23C"
CANVAS = "#F2EEE4"                          # off-white canvas
BLUE = "#2E5AA8"
CARRIAGE_GREEN = "#1E4A30"


def mood(name="day"):
    """Sets the sky, sun and haze (kit.mood)."""
    K.mood(MOODS, name)


def wood(col=WOOD, rough=0.85):
    return mat(col, rough=rough, noise=0.12, pattern="planks", pscale=0.5)


# =============================================================================== ground
def ground(coll):
    """Green land, meadow decals around the scene, the dirt track, grass tufts and wildflowers."""
    box(f"{P}land", (2600.0, 2600.0, 0.2), (0, 0, -0.1), mat("#5E9A3A", rough=0.95, noise=0.08), None, bevel=0,
        coll=coll)
    for i in range(-2, 3):                                           # 5 x 5 meadow tiles of 12 m (no seams: overlap)
        for j in range(-2, 3):
            decal(f"{P}meadow{i}{j}", f"{P}meadow.png", (12.2, 12.2), (i * 12.0, j * 12.0 + 2.0, 0.008 + 0.0004 * (i + j + 4)),
                  rot=(D(-90), 0, D(90 * ((i + j) % 4))), coll=coll, rough=0.9)
    for k in range(7):                                               # the track, north-south
        decal(f"{P}track{k}", f"{P}track.png", (3.0, 12.0), (TRACK_X, -36.0 + k * 12.0, 0.016),
              rot=(D(-90), 0, 0), coll=coll, rough=0.9)
    r = random.Random(31)
    tuft_m = [mat(c, rough=0.8) for c in GRASS]
    n = 0
    while n < 260:                                                   # grass tufts (3 blades each)
        x, y = r.uniform(-26, 26), r.uniform(-20, 16)
        if abs(x - TRACK_X) < 1.8 or (abs(x) < 1.2 and abs(y) < 1.2):
            continue
        t = empty(f"{P}tuft{n}", (x, y, 0.0), coll=coll)
        t.rotation_euler = (0, 0, r.uniform(0, 6.28))
        m = tuft_m[r.randrange(len(tuft_m))]
        for b in range(3):
            h = r.uniform(0.18, 0.34)
            box(f"{P}tuft{n}_{b}", (0.035, 0.02, h), ((b - 1) * 0.04, 0, h / 2), m, t,
                rot=(0, D((b - 1) * 18), 0), bevel=0, coll=coll)
        n += 1
    stem = mat("#4E8A32", rough=0.8)
    heads = [mat(c, rough=0.5) for c in FLOWERS]
    n = 0
    while n < 180:                                                   # wildflowers
        x, y = r.uniform(-24, 24), r.uniform(-18, 15)
        if abs(x - TRACK_X) < 1.8 or (abs(x) < 1.0 and abs(y) < 1.0):
            continue
        h = r.uniform(0.14, 0.3)
        f = empty(f"{P}fl{n}", (x, y, 0.0), coll=coll)
        box(f"{P}fl{n}_s", (0.02, 0.02, h), (0, 0, h / 2), stem, f, bevel=0, coll=coll)
        box(f"{P}fl{n}_h", (0.07, 0.07, 0.04), (0, 0, h + 0.02), heads[r.randrange(len(heads))], f, bevel=0.015,
            coll=coll)
        n += 1


# =============================================================================== forest
def forest_edge(coll):
    """Dense forest edge to the north: detailed trees in front, bushes, then hundreds of cheap trees."""
    r = random.Random(41)
    kinds = ["oak", "oak", "pine", "birch", "oak", "pine"]
    k = 0
    x = -40.0
    while x < 44.0:                                                  # front row (seen behind Napoleon)
        y = r.uniform(17.0, 21.0)
        PR.tree(f"{P}ftree{k}", (x, y, 0.0), coll, kind=kinds[k % len(kinds)], s=r.uniform(1.3, 1.9), seed=k)
        k += 1
        x += r.uniform(2.8, 4.2)
    x = -38.0
    while x < 42.0:                                                  # second row, staggered
        PR.tree(f"{P}ftree{k}", (x, r.uniform(23.0, 27.0), 0.0), coll, kind=kinds[(k + 2) % len(kinds)],
                s=r.uniform(1.6, 2.2), seed=k)
        k += 1
        x += r.uniform(3.5, 5.0)
    for j in range(26):                                              # bushes along the edge
        PR.bush(f"{P}fbush{j}", (r.uniform(-36, 40), r.uniform(14.5, 17.0), 0.0), coll, s=r.uniform(1.0, 1.6),
                seed=j, flowers=["#F6F2E6"] if j % 4 == 0 else None)
    cols = ["#3E7A34", "#4A8A3A", "#356A2E", "#58923F"]
    for j in range(240):                                             # the deep forest (cheap trees)
        x, y = r.uniform(-120, 130), r.uniform(29, 150)
        PR.tree_lo(f"{P}fdeep{j}", (x, y, 0.0), coll, kind=r.choice(["round", "pine", "round"]),
                   s=r.uniform(2.0, 3.2), col=r.choice(cols))
    for j in range(60):                                              # forest strips around the meadow (sides)
        sx = r.choice((-1, 1))
        x, y = sx * r.uniform(38, 90), r.uniform(-60, 20)
        PR.tree_lo(f"{P}fside{j}", (x, y, 0.0), coll, kind=r.choice(["round", "pine"]), s=r.uniform(1.8, 2.8),
                   col=r.choice(cols))
    for j, (x, y, kd) in enumerate(((-14.0, -4.0, "oak"), (16.0, -9.0, "oak"), (-22.0, 9.0, "birch"),
                                    (20.0, 10.0, "pine"), (-9.0, -20.0, "oak"))):   # lone trees on the meadow
        PR.tree(f"{P}lone{j}", (x, y, 0.0), coll, kind=kd, s=1.5, seed=60 + j)
        PR.contact_shadow(f"{P}lone{j}_sh", (5.0, 5.0), (x, y, 0.02), coll=coll, strength=0.25)
    for j, (x, y) in enumerate(((-6.0, -3.0), (5.0, -6.5), (-11.0, 4.0), (11.5, -2.0), (-4.5, 12.0),
                                (13.0, 6.0))):
        PR.bush(f"{P}mbush{j}", (x, y, 0.0), coll, s=0.9, seed=80 + j, flowers=["#F6D24A", "#E8505A"])


# =============================================================================== the camp
def flag_on_pole(name, loc, coll, h=2.2, pennant=True, s=1.0, rot_z=0.0):
    """Wooden pole with a gold ball and a tricolour (swallow-tail pennant or square flag), facing -Y."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    cylinder(f"{name}_pole", 0.035 * s, h, (0, 0, h / 2), mat(WOOD_D, rough=0.7), root, verts=8, coll=coll)
    sphere(f"{name}_ball", 0.07 * s, (0, 0, h + 0.05), mat(GOLD, metal=0.8, rough=0.3), root, segs=10, coll=coll)
    if pennant:
        w, hh = 1.0 * s, 0.5 * s
        decal(f"{name}_flag", f"{P}tricolore.png", (w, hh), (w / 2 + 0.04, 0, h - hh / 2 - 0.05), root, coll=coll,
              rough=0.7)
        decal(f"{name}_flagb", f"{P}tricolore.png", (w, hh), (w / 2 + 0.04, 0.01, h - hh / 2 - 0.05), root,
              rot=(0, 0, D(180)), coll=coll, rough=0.7)
    else:
        w, hh = 1.5 * s, 1.0 * s
        for k, yy in enumerate((-0.006, 0.006)):
            decal(f"{name}_flag{k}", f"{P}flag.png", (w, hh), (w / 2 + 0.05, yy, h - hh / 2 - 0.1), root,
                  rot=(0, 0, D(180 * k)), coll=coll, rough=0.7)
    return root


def tent(name, loc, rot_z, coll, w=4.0, d=4.0, h=2.0, roof=1.6, seed=0):
    """Striped campaign marquee: walls of white / blue vertical stripes, pyramid roof with a scalloped blue
    valance, the entrance (front, local -Y) with tied-back flaps, guy ropes and pegs, a pennant on top."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    white = mat(CANVAS, rough=0.85, noise=0.05)
    blue = mat(BLUE, rough=0.85, noise=0.05)
    n = 8
    for side, (ax, ay, L, rz) in enumerate(((0, -d / 2, w, 0), (0, d / 2, w, 0), (-w / 2, 0, d, 90),
                                            (w / 2, 0, d, 90))):
        sw = L / n
        for k in range(n):
            off = -L / 2 + sw * (k + 0.5)
            if side == 0 and abs(off) < 0.6:                         # the entrance gap
                continue
            px, py = (ax + off, ay) if rz == 0 else (ax, ay + off)
            sz = (sw + 0.005, 0.05, h) if rz == 0 else (0.05, sw + 0.005, h)
            box(f"{name}_w{side}_{k}", sz, (px, py, h / 2), blue if k % 2 else white, root, bevel=0, coll=coll)
    box(f"{name}_dark", (1.2, 0.04, h - 0.1), (0, -d / 2 + 0.25, (h - 0.1) / 2), mat("#2A2420", rough=1.0), root,
        bevel=0, coll=coll)                                          # dark inside the entrance
    for sx in (-1, 1):                                               # flaps tied back
        box(f"{name}_flap{sx}", (0.35, 0.06, h - 0.2), (sx * 0.78, -d / 2 - 0.06, h / 2 + 0.05), white, root,
            rot=(0, 0, D(sx * 20)), bevel=0.02, coll=coll)
        box(f"{name}_tie{sx}", (0.4, 0.08, 0.05), (sx * 0.78, -d / 2 - 0.08, h * 0.55), mat(GOLD, rough=0.4), root,
            bevel=0, coll=coll)
    rf = cone(f"{name}_roof", math.hypot(w, d) / 2 + 0.15, roof, (0, 0, h + roof / 2), white, root,
              rot=(0, 0, D(45)), verts=4, coll=coll)
    rf.scale = (w / d if w > d else 1.0, d / w if d > w else 1.0, 1.0)
    for side, (ax, ay, L, rz) in enumerate(((0, -d / 2 - 0.1, w, 0), (0, d / 2 + 0.1, w, 0),
                                            (-w / 2 - 0.1, 0, d, 90), (w / 2 + 0.1, 0, d, 90))):
        box(f"{name}_val{side}", (L + 0.2, 0.04, 0.12) if rz == 0 else (0.04, L + 0.2, 0.12),
            (ax, ay, h - 0.02), blue, root, bevel=0, coll=coll)
        for k in range(int(L / 0.4)):                                # scallops
            off = -L / 2 + 0.2 + k * 0.4
            px, py = (off, ay) if rz == 0 else (ax, off)
            sphere(f"{name}_sc{side}_{k}", 0.13, (px, py, h - 0.1), blue, root, segs=8, coll=coll).scale = \
                (1.0, 0.25, 0.7) if rz == 0 else (0.25, 1.0, 0.7)
    rope = mat("#D8CCB0", rough=0.9)
    for k, (cx, cy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):   # guy ropes + pegs
        p0 = (cx * w / 2, cy * d / 2, h)
        p1 = (cx * (w / 2 + 1.1), cy * (d / 2 + 1.1), 0.05)
        PR.tube(f"{name}_rope{k}", p0, p1, 0.012, rope, root, coll=coll, verts=5)
        box(f"{name}_peg{k}", (0.06, 0.06, 0.2), (p1[0], p1[1], 0.06), mat(WOOD_D), root, bevel=0, coll=coll)
    flag_on_pole(f"{name}_pen", (0, 0, h + roof - 0.1), coll, h=1.0, pennant=True, s=0.7).parent = root
    PR.contact_shadow(f"{name}_sh", (w + 1.5, d + 1.5), (0, 0, 0.022), root, coll, strength=0.3)
    return root


def camp(coll):
    """The imperial tent behind Napoleon, 5 marquees to the west, the flag mast, table, rack, crates, barrels."""
    tent(f"{P}imptent", TENT_POS, 0.0, coll, w=6.0, d=4.6, h=2.6, roof=2.0)
    flag_on_pole(f"{P}impflag", (3.8, 6.0, 0.0), coll, h=5.5, pennant=False, s=1.0)
    for k, (x, y, rz) in enumerate(((-8.0, 5.0, 10), (-13.0, 7.0, -5), (-18.0, 4.5, 15), (-11.0, 13.0, 0),
                                    (-17.0, 12.0, 8))):
        tent(f"{P}tent{k}", (x, y, 0.0), D(rz), coll, w=3.6, d=3.6, h=1.9, roof=1.5, seed=k)
    # camp table with a map, two folding stools
    tb = PR.root_of(f"{P}table", (-2.6, 5.2, 0.0), D(8), coll=coll)
    box(f"{P}table_top", (1.6, 0.9, 0.06), (0, 0, 0.78), wood("#9A6E40"), tb, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}table_l{sx}{sy}", (0.06, 0.06, 0.76), (sx * 0.7, sy * 0.36, 0.38), mat(WOOD_D), tb, bevel=0,
                coll=coll)
    box(f"{P}table_map", (1.0, 0.7, 0.01), (0.1, 0, 0.815), mat("#EADCB4", rough=0.9, noise=0.1), tb, bevel=0,
        rot=(0, 0, D(-6)), coll=coll)
    box(f"{P}table_ink", (0.08, 0.08, 0.08), (-0.55, 0.25, 0.86), mat("#1A1A22", rough=0.2), tb, bevel=0.01,
        coll=coll)
    for k, (x, y) in enumerate(((-3.6, 4.9), (-1.6, 4.8))):
        st = PR.root_of(f"{P}stool{k}", (x, y, 0.0), D(30 * k), coll=coll)
        box(f"{P}stool{k}_s", (0.42, 0.36, 0.05), (0, 0, 0.46), mat("#7A2A22", rough=0.7), st, bevel=0.01, coll=coll)
        for sx in (-1, 1):
            box(f"{P}stool{k}_x{sx}", (0.04, 0.04, 0.6), (sx * 0.16, 0, 0.23), mat(WOOD_D), st,
                rot=(D(30 * sx), 0, 0), bevel=0, coll=coll)
    rifle_rack(f"{P}rack", (-4.8, 3.2, 0.0), D(15), coll)
    for k, (x, y, rz) in enumerate(((-5.6, 6.5, 10), (-6.2, 7.3, -20), (-5.5, 7.6, 40), (4.8, 8.6, 5))):
        crate(f"{P}crate{k}", (x, y, 0.0), D(rz), coll, s=0.9 if k % 2 else 1.0)
    for k, (x, y) in enumerate(((-6.9, 5.8), (5.6, 7.8), (6.2, 8.4))):
        barrel(f"{P}barrel{k}", (x, y, 0.0), coll)


def rifle_rack(name, loc, rot_z, coll, n=8):
    """A-frame rack with muskets leaning on it (dark wood stocks, steel barrels, bayonets)."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    wm, steel, stock = mat(WOOD), mat("#9AA2AC", metal=0.8, rough=0.3), mat("#5A3A20", rough=0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_leg{sx}{sy}", (0.06, 0.06, 1.5), (sx * 1.0, sy * 0.25, 0.72), wm, root,
                rot=(D(-sy * 12), 0, 0), bevel=0, coll=coll)
    box(f"{name}_bar", (2.2, 0.08, 0.08), (0, 0, 1.38), wm, root, bevel=0.01, coll=coll)
    box(f"{name}_foot", (2.2, 0.9, 0.05), (0, 0, 0.03), wm, root, bevel=0, coll=coll)
    for k in range(n):
        x = -0.85 + k * (1.7 / (n - 1))
        side = -1 if k % 2 else 1
        g = empty(f"{name}_gun{k}", (x, side * 0.3, 0.05), root, coll)
        g.rotation_euler = (D(side * 14), 0, 0)
        box(f"{name}_gun{k}_stock", (0.06, 0.09, 0.45), (0, 0, 0.22), stock, g, bevel=0.01, coll=coll)
        box(f"{name}_gun{k}_barrel", (0.03, 0.03, 1.0), (0, 0, 0.95), steel, g, bevel=0, coll=coll)
        box(f"{name}_gun{k}_bay", (0.015, 0.015, 0.38), (0.02, 0, 1.62), steel, g, bevel=0, coll=coll)
    return root


def crate(name, loc, rot_z, coll, s=1.0):
    """Wooden crate with planks, dark corner posts and a stencilled lid."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_b", (0.8 * s, 0.6 * s, 0.55 * s), (0, 0, 0.275 * s), wood("#B08A58"), root, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_c{sx}{sy}", (0.06 * s, 0.06 * s, 0.56 * s), (sx * 0.38 * s, sy * 0.28 * s, 0.28 * s),
                mat(WOOD_D), root, bevel=0, coll=coll)
    box(f"{name}_lid", (0.82 * s, 0.62 * s, 0.04 * s), (0, 0, 0.57 * s), wood("#9A7448"), root, bevel=0.01,
        coll=coll)
    return root


def barrel(name, loc, coll):
    root = empty(name, loc, coll=coll)
    frustum(f"{name}_b", 0.32, 0.32, 0.9, (0, 0, 0.45), wood("#8A5A30"), root, verts=16, coll=coll)
    for z in (0.12, 0.78):
        cylinder(f"{name}_hoop{z}", 0.335, 0.05, (0, 0, z), mat("#3A3A40", metal=0.6, rough=0.4), root, verts=16,
                 coll=coll)
    return root


# =============================================================================== the hunt
def basket(name, loc, coll, s=1.0, lid=False):
    """Wicker basket (woven pattern, darker rim), optional lid on its side."""
    root = empty(name, loc, coll=coll)
    wk = mat("#C89A5A", rough=0.9, noise=0.25, pattern="bricks", pscale=0.25)
    frustum(f"{name}_b", 0.28 * s, 0.36 * s, 0.42 * s, (0, 0, 0.21 * s), wk, root, verts=14, coll=coll)
    cylinder(f"{name}_rim", 0.37 * s, 0.05 * s, (0, 0, 0.43 * s), mat("#8A6034", rough=0.8), root, verts=14,
             coll=coll)
    if lid:
        cylinder(f"{name}_lid", 0.37 * s, 0.04 * s, (0.45 * s, 0, 0.2 * s), wk, root, rot=(0, D(80), 0), verts=14,
                 coll=coll)
    return root


def cage(name, loc, rot_z, coll, open_=True):
    """Wooden rabbit cage: frame, vertical bars, straw on the floor, door hanging open at the front."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    wm = mat(WOOD, rough=0.8)
    W, Dp, H = 1.0, 0.6, 0.55
    box(f"{name}_floor", (W, Dp, 0.05), (0, 0, 0.08), wood("#9A7448"), root, bevel=0, coll=coll)
    box(f"{name}_straw", (W - 0.1, Dp - 0.1, 0.03), (0, 0, 0.12), mat("#E8C86A", rough=1.0, noise=0.3), root,
        bevel=0, coll=coll)
    box(f"{name}_top", (W + 0.06, Dp + 0.06, 0.05), (0, 0, H + 0.08), wood("#9A7448"), root, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_post{sx}{sy}", (0.05, 0.05, H), (sx * W / 2, sy * Dp / 2, H / 2 + 0.08), wm, root, bevel=0,
                coll=coll)
    bars = mat("#6A4A2A", rough=0.8)
    for k in range(9):
        x = -W / 2 + 0.1 + k * 0.1
        box(f"{name}_bb{k}", (0.02, 0.02, H), (x, Dp / 2, H / 2 + 0.08), bars, root, bevel=0, coll=coll)
    for sx in (-1, 1):
        for k in range(5):
            box(f"{name}_bs{sx}{k}", (0.02, 0.02, H), (sx * W / 2, -Dp / 2 + 0.1 + k * 0.1, H / 2 + 0.08), bars,
                root, bevel=0, coll=coll)
    door = empty(f"{name}_door_hinge", (-W / 2, -Dp / 2, 0.08), root, coll)
    for k in range(9):
        box(f"{name}_db{k}", (0.02, 0.02, H), (0.1 + k * 0.1, 0, H / 2), bars, door, bevel=0, coll=coll)
    box(f"{name}_dframe", (W, 0.03, 0.04), (W / 2, 0, H - 0.02), wm, door, bevel=0, coll=coll)
    door.rotation_euler = (0, 0, D(-110 if open_ else 0))
    PR.contact_shadow(f"{name}_sh", (1.3, 0.9), (0, 0, 0.022), root, coll, strength=0.3)
    return root


def rail_fence(name, p0, p1, coll, h=1.0, step=2.4):
    """Rustic split-rail fence from p0 to p1: rough posts every `step` m, two rails between them."""
    x0, y0, _ = p0
    x1, y1, _ = p1
    L = math.hypot(x1 - x0, y1 - y0)
    rz = math.atan2(y1 - y0, x1 - x0)
    n = max(1, int(L / step))
    pm, rm = mat("#7A5A3A", rough=0.95, noise=0.2), mat("#9A7A52", rough=0.95, noise=0.2)
    root = empty(name, (x0, y0, 0.0), coll=coll)
    root.rotation_euler = (0, 0, rz)
    for k in range(n + 1):
        box(f"{name}_p{k}", (0.14, 0.14, h + 0.1), (k * L / n, 0, (h + 0.1) / 2), pm, root, bevel=0.02, coll=coll)
    for k in range(n):
        for z in (0.45 * h, 0.88 * h):
            box(f"{name}_r{k}_{z:.2f}", (L / n + 0.1, 0.08, 0.1), ((k + 0.5) * L / n, 0.0, z), rm, root,
                rot=(D(4 * (k % 2 * 2 - 1)), 0, 0), bevel=0.02, coll=coll)
    return root


def hunt(coll):
    """The rabbit hunt set: cages with their doors open, baskets, the beaters' sticks, the fence."""
    for k, (x, y, rz) in enumerate(((-3.2, -10.5, 20), (-1.6, -11.6, 5), (-4.6, -9.2, 35), (-0.2, -12.4, -10),
                                    (-5.6, -11.4, 25))):
        cage(f"{P}cage{k}", (x, y, 0.0), D(rz), coll)
    for k, (x, y, lid) in enumerate(((-6.4, -10.0, True), (-2.4, -13.2, False), (1.0, -11.0, True),
                                     (-6.8, -12.6, False), (1.8, -12.2, False))):
        basket(f"{P}basket{k}", (x, y, 0.0), coll, s=1.0 if k % 2 else 0.85, lid=lid)
    for k, (x, y) in enumerate(((-7.6, -8.2), (2.6, -9.4))):          # beaters' sticks stuck in the ground
        box(f"{P}stick{k}", (0.04, 0.04, 1.6), (x, y, 0.75), mat("#6A4A2A", rough=0.9), None,
            rot=(D(8), D(-6), 0), bevel=0, coll=coll)
    rail_fence(f"{P}fenceS", (-30.0, -16.0, 0.0), (TRACK_X - 2.2, -16.0, 0.0), coll)
    rail_fence(f"{P}fenceS2", (TRACK_X + 2.2, -16.0, 0.0), (30.0, -16.0, 0.0), coll)
    rail_fence(f"{P}fenceW", (-30.0, -16.0, 0.0), (-30.0, 14.0, 0.0), coll)
    rail_fence(f"{P}fenceE", (30.0, -16.0, 0.0), (30.0, 14.0, 0.0), coll)
    for k, (x, y) in enumerate(((-2.0, -6.0), (-3.8, -7.0), (-0.9, -7.6))):    # a few hay bales as seats
        PR.hay_bale(f"{P}hay{k}", (x - 9.0, y + 2.0, 0.0), D(30 * k), coll)


# =============================================================================== the carriage
def carriage(name, loc, rot_z, coll):
    """Dark-green imperial berline: rounded body with gold trim, glass windows, crest 'N' on both doors, a
    coachman's seat, luggage rail on the roof, 4 spoked wheels (big at the back), shafts and two bay horses.
    The carriage faces local -Y (the horses are in front); its left door (local -X) is CARRIAGE_DOOR."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    green = mat(CARRIAGE_GREEN, rough=0.3, spec=0.6)
    gold = mat(GOLD, metal=0.85, rough=0.3)
    glass = mat("#1C2A3A", rough=0.05, spec=1.0)
    black = mat("#18181C", rough=0.5)
    box(f"{name}_body", (1.7, 2.4, 1.5), (0, 0.3, 1.55), green, root, bevel=0.22, coll=coll)
    box(f"{name}_belly", (1.5, 1.8, 0.4), (0, 0.3, 0.85), green, root, bevel=0.15, coll=coll)
    box(f"{name}_roof", (1.8, 2.5, 0.12), (0, 0.3, 2.34), black, root, bevel=0.05, coll=coll)
    for k, (yy) in enumerate((-0.6, 1.2)):                            # roof rail posts
        for sx in (-1, 1):
            box(f"{name}_rp{k}{sx}", (0.04, 0.04, 0.18), (sx * 0.8, yy, 2.48), gold, root, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_rail{sx}", (0.04, 1.9, 0.04), (sx * 0.8, 0.3, 2.57), gold, root, bevel=0, coll=coll)
    box(f"{name}_trunk", (1.3, 1.4, 0.35), (0, 0.5, 2.58), mat("#3A2A1E", rough=0.6), root, bevel=0.04, coll=coll)
    for sx in (-1, 1):                                               # gold trim on the sides
        for z in (0.95, 2.2):
            box(f"{name}_trim{sx}_{z}", (0.03, 2.3, 0.05), (sx * 0.86, 0.3, z), gold, root, bevel=0, coll=coll)
        box(f"{name}_win{sx}", (0.03, 0.75, 0.55), (sx * 0.86, 0.3, 1.85), glass, root, bevel=0.02, coll=coll)
        box(f"{name}_winfr{sx}", (0.02, 0.85, 0.65), (sx * 0.855, 0.3, 1.85), gold, root, bevel=0.01, coll=coll)
        for yy in (-0.55, 1.15):
            box(f"{name}_swin{sx}{yy}", (0.03, 0.4, 0.45), (sx * 0.86, yy, 1.85), glass, root, bevel=0.02,
                coll=coll)
        decal(f"{name}_crest{sx}", f"{P}crest.png", (0.42, 0.42), (sx * 0.875, 0.3, 1.25), root,
              rot=(0, 0, D(-90 * sx)), coll=coll, rough=0.35)
        box(f"{name}_step{sx}", (0.3, 0.5, 0.04), (sx * 0.95, 0.3, 0.55), black, root, bevel=0.01, coll=coll)
        box(f"{name}_handle{sx}", (0.04, 0.12, 0.04), (sx * 0.88, -0.05, 1.5), gold, root, bevel=0, coll=coll)
    box(f"{name}_front", (1.75, 0.03, 0.5), (0, -0.92, 1.85), glass, root, bevel=0.02, coll=coll)
    box(f"{name}_seat", (1.4, 0.7, 0.2), (0, -1.55, 1.55), green, root, bevel=0.06, coll=coll)   # coachman's box
    box(f"{name}_seatcush", (1.2, 0.5, 0.1), (0, -1.55, 1.7), mat("#8A1E22", rough=0.7), root, bevel=0.04,
        coll=coll)
    box(f"{name}_footb", (1.2, 0.4, 0.06), (0, -2.0, 1.15), black, root, rot=(D(30), 0, 0), bevel=0.01, coll=coll)
    box(f"{name}_chassis", (0.2, 4.6, 0.15), (0, -0.2, 0.7), black, root, bevel=0.03, coll=coll)
    for sx in (-1, 1):                                               # lanterns
        box(f"{name}_lamp{sx}", (0.14, 0.14, 0.22), (sx * 0.78, -1.25, 1.8), gold, root, bevel=0.03, coll=coll)
        box(f"{name}_lampg{sx}", (0.1, 0.02, 0.14), (sx * 0.78, -1.33, 1.8), mat("#FFE8B0", emit="#FFD890",
                                                                                     emit_strength=0.4),
            root, bevel=0, coll=coll)
    for k, (yy, r) in enumerate(((-1.4, 0.5), (1.4, 0.7))):           # wheels: small front, big back
        for sx in (-1, 1):
            wheel(f"{name}_wh{k}{sx}", (sx * 1.0, yy, r + 0.02), root, r, coll)
        box(f"{name}_axle{k}", (2.1, 0.1, 0.1), (0, yy, r + 0.02), black, root, bevel=0, coll=coll)
    for sx in (-1, 1):                                               # shafts to the horses
        box(f"{name}_shaft{sx}", (0.07, 2.8, 0.07), (sx * 0.45, -3.1, 0.95), mat(WOOD_D), root, bevel=0, coll=coll)
    box(f"{name}_bar", (1.6, 0.08, 0.08), (0, -2.0, 0.95), mat(WOOD_D), root, bevel=0, coll=coll)
    horses = [horse(f"{name}_horse{sx}", (sx * 0.62, -3.6, 0.0), root, coll, col="#7A4A28" if sx < 0 else "#6A3E20",
                    seed=sx + 2) for sx in (-1, 1)]
    PR.contact_shadow(f"{name}_sh", (2.6, 5.0), (0, -0.4, 0.022), root, coll, strength=0.35)
    return root, horses


def wheel(name, loc, root, r, coll, spokes=10):
    """Carriage wheel (axis along X): black iron tyre, gold felloe, gold spokes and hub."""
    w = empty(name, loc, root, coll)
    w.rotation_euler = (0, D(90), 0)
    cylinder(f"{name}_tyre", r, 0.1, (0, 0, 0), mat("#1C1C20", rough=0.6), w, verts=28, coll=coll)
    cylinder(f"{name}_fel", r - 0.05, 0.11, (0, 0, 0), mat(GOLD, metal=0.7, rough=0.35), w, verts=28, coll=coll)
    cylinder(f"{name}_in", r - 0.1, 0.12, (0, 0, 0), mat(CARRIAGE_GREEN, rough=0.4), w, verts=28, coll=coll)
    cylinder(f"{name}_hub", 0.1, 0.24, (0, 0, 0), mat(GOLD, metal=0.85, rough=0.3), w, verts=12, coll=coll)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        box(f"{name}_sp{k}", (0.04, r - 0.12, 0.04), (math.cos(a) * (r - 0.06) / 2, math.sin(a) * (r - 0.06) / 2, 0),
            mat(GOLD, metal=0.7, rough=0.35), w, rot=(0, 0, a - math.pi / 2), bevel=0, coll=coll)
    return w


def horse(name, loc, parent, coll, col="#7A4A28", seed=0):
    """Blocky horse (faces local -Y): body, 4 legs with dark socks and hooves, neck, head (pivot "<name>_head"
    for nods), blaze, ears, dark mane and tail, red-and-gold harness and blinkers."""
    root = empty(name, loc, parent, coll)
    m = mat(col, rough=0.6, noise=0.06)
    dark = mat("#2A1A12", rough=0.7)
    harness = mat("#8A1E22", rough=0.5)
    gold = mat(GOLD, metal=0.8, rough=0.3)
    box(f"{name}_body", (0.75, 1.9, 0.75), (0, 0.1, 1.35), m, root, bevel=0.2, coll=coll)
    legs = {}
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        hp = empty(f"{name}_leg{k}", (sx * 0.24, 0.1 + sy * 0.68, 1.1), root, coll)
        box(f"{name}_leg{k}_u", (0.22, 0.24, 0.8), (0, 0, -0.4), m, hp, bevel=0.06, coll=coll)
        box(f"{name}_leg{k}_s", (0.23, 0.25, 0.18), (0, 0, -0.85), mat("#F0EAE0", rough=0.6) if seed == k else dark,
            hp, bevel=0.04, coll=coll)
        box(f"{name}_leg{k}_h", (0.25, 0.27, 0.12), (0, -0.01, -1.02), mat("#1A1614", rough=0.5), hp, bevel=0.03,
            coll=coll)
        legs[k] = hp
    neck = empty(f"{name}_neckp", (0, -0.7, 1.55), root, coll)
    box(f"{name}_neck", (0.42, 0.5, 0.95), (0, -0.2, 0.35), m, neck, rot=(D(-32), 0, 0), bevel=0.12, coll=coll)
    box(f"{name}_mane", (0.12, 0.3, 0.95), (0, 0.0, 0.42), dark, neck, rot=(D(-32), 0, 0), bevel=0.04, coll=coll)
    head = empty(f"{name}_head", (0, -0.5, 0.8), neck, coll)
    box(f"{name}_skull", (0.4, 0.62, 0.42), (0, -0.15, 0.0), m, head, bevel=0.1, coll=coll)
    box(f"{name}_muzzle", (0.34, 0.36, 0.3), (0, -0.55, -0.08), m, head, bevel=0.1, coll=coll)
    box(f"{name}_nose", (0.3, 0.06, 0.2), (0, -0.74, -0.1), mat("#3A2620", rough=0.5), head, bevel=0.03, coll=coll)
    box(f"{name}_blaze", (0.1, 0.5, 0.02), (0, -0.4, 0.215), mat("#F0EAE0", rough=0.6), head, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_ear{sx}", (0.08, 0.08, 0.2), (sx * 0.13, 0.05, 0.3), m, head, rot=(0, D(sx * 10), 0), bevel=0.02,
            coll=coll)
        box(f"{name}_eye{sx}", (0.02, 0.08, 0.08), (sx * 0.205, -0.2, 0.06), mat("#141014", rough=0.2), head,
            bevel=0.01, coll=coll)
        box(f"{name}_blink{sx}", (0.03, 0.16, 0.14), (sx * 0.24, -0.18, 0.08), harness, head, bevel=0.01, coll=coll)
        box(f"{name}_strap{sx}", (0.02, 0.04, 0.42), (sx * 0.21, -0.38, -0.02), harness, head, bevel=0, coll=coll)
    box(f"{name}_noseband", (0.36, 0.38, 0.05), (0, -0.52, 0.04), harness, head, bevel=0.01, coll=coll)
    box(f"{name}_plume", (0.06, 0.06, 0.25), (0, 0.02, 0.38), mat("#C8302A", rough=0.8), head, bevel=0.02, coll=coll)
    box(f"{name}_collar", (0.6, 0.2, 0.75), (0, -0.62, 1.45), harness, root, rot=(D(-20), 0, 0), bevel=0.1, coll=coll)
    box(f"{name}_saddle", (0.78, 0.45, 0.06), (0, 0.15, 1.74), harness, root, bevel=0.02, coll=coll)
    box(f"{name}_girth", (0.8, 0.12, 0.8), (0, 0.15, 1.35), harness, root, bevel=0.04, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_stud{sx}", (0.02, 0.08, 0.08), (sx * 0.4, 0.15, 1.4), gold, root, bevel=0, coll=coll)
    tail = empty(f"{name}_tailp", (0, 1.05, 1.55), root, coll)
    box(f"{name}_tail", (0.16, 0.16, 0.8), (0, 0.15, -0.35), dark, tail, rot=(D(18), 0, 0), bevel=0.05, coll=coll)
    return root


# =============================================================================== far away
def village(coll):
    """The village on the horizon: a red-brick church with a tall tower and a pointed spire (the landmark of the
    fly-in), and a dozen houses with red tile roofs around it."""
    r = random.Random(51)
    vx, vy, _ = VILLAGE
    ch = empty(f"{P}church", CHURCH_TOWER, coll=coll)
    brick = mat("#A8483A", rough=0.85, noise=0.12, pattern="bricks", pscale=2.0)
    box(f"{P}church_nave", (22.0, 10.0, 11.0), (14.0, 0, 5.5), brick, ch, bevel=0.1, coll=coll)   # nave to the east
    PR.gable_roof(f"{P}church_roof", (22.6, 10.6), 7.0, (14.0, 0, 11.0), mat("#6A2A22", rough=0.8, pattern="shingles"),
                  ch, coll)
    box(f"{P}church_tower", (6.0, 6.0, 30.0), (0, 0, 15.0), brick, ch, bevel=0.1, coll=coll)
    for k in range(4):                                               # belfry openings
        a = D(90 * k)
        box(f"{P}church_bell{k}", (1.4, 0.2, 2.6), (math.sin(a) * 3.02, -math.cos(a) * 3.02, 25.0),
            mat("#2A1A16", rough=1.0), ch, rot=(0, 0, a), bevel=0, coll=coll)
        box(f"{P}church_clock{k}", (1.6, 0.15, 1.6), (math.sin(a) * 3.05, -math.cos(a) * 3.05, 20.0),
            mat("#F0E8D0", rough=0.5), ch, rot=(0, 0, a), bevel=0.3, coll=coll)
    cone(f"{P}church_spire", 4.6, 16.0, (0, 0, 38.0), mat("#2E4A44", rough=0.4, metal=0.3), ch, rot=(0, 0, D(45)),
         verts=4, coll=coll)
    box(f"{P}church_cross_v", (0.3, 0.3, 3.0), (0, 0, 47.5), mat(GOLD, metal=0.8, rough=0.3), ch, bevel=0, coll=coll)
    box(f"{P}church_cross_h", (1.6, 0.3, 0.3), (0, 0, 48.2), mat(GOLD, metal=0.8, rough=0.3), ch, bevel=0, coll=coll)
    for k in range(16):
        a = r.uniform(0, 6.28)
        d = r.uniform(18, 70)
        PR.far_house(f"{P}vh{k}", (vx + math.cos(a) * d, vy + math.sin(a) * d * 0.6, 0.0), r.uniform(0, 6.28), coll,
                     seed=k)
    for k in range(30):
        a = r.uniform(0, 6.28)
        d = r.uniform(30, 110)
        PR.tree_lo(f"{P}vtree{k}", (vx + math.cos(a) * d, vy + math.sin(a) * d * 0.6, 0.0), coll, kind="round",
                   s=r.uniform(1.8, 2.6), col=r.choice(["#4A8A3A", "#5A9A4A"]))


def south_fields(coll):
    """Farmland around the fenced meadow (fly-in of shot 1 saw an empty plain): striped fields, hedgerows,
    trees, hay bales and a farm. Cheap objects only."""
    r = random.Random(73)
    cols = ["#D8C060", "#C8A848", "#8AB84A", "#B8C858", "#A8C858", "#C09A50"]
    tiles = []
    for gx in range(-4, 4):                                           # 8 x 4 field grid south of the meadow
        for gy in range(4):
            x0, y0, w = gx * 20.0 + 10.0, -34.0 - gy * 18.0, 18.5
            if abs(x0 - TRACK_X) < 10:                                # keep the dirt track free
                x0, w = 16.5, 13.0
            tiles.append((x0, y0, w, 16.5))
    for side in (-1, 1):                                              # fields left and right of the meadow
        for gy in range(2):
            tiles.append((side * 44.0, -14.0 + gy * 18.0, 22.0, 16.5))
    for k, (x0, y0, w, d) in enumerate(tiles):
        box(f"{P}sfield{k}", (w, d, 0.05), (x0, y0, 0.03 + 0.002 * (k % 5)),
            mat(r.choice(cols), rough=0.95, noise=0.15, pattern="planks", pscale=r.uniform(1.2, 2.4)), None,
            bevel=0, coll=coll)
    n = 0
    for x0, y0, w, d in tiles:                                        # hedgerows on the north edge of each field
        if r.random() < 0.35:
            continue
        for t in range(int(w // 2.4)):
            PR.bush(f"{P}hedge{n}", (x0 - w / 2 + 1.2 + t * 2.4, y0 + d / 2 + 0.4, 0.0), coll, s=r.uniform(1.0, 1.4),
                    seed=n)
            n += 1
    for j in range(38):                                               # single trees in the hedges and fields
        x, y = r.uniform(-80, 80), r.uniform(-100, -24)
        if abs(x - TRACK_X) < 3 or (abs(x) < 33 and y > -27):
            continue
        PR.tree_lo(f"{P}stree{j}", (x, y, 0.0), coll, kind=r.choice(["round", "round", "pine"]),
                   s=r.uniform(0.9, 1.4), col=r.choice(["#4A8A3A", "#5A9A4A", "#3E8A40", "#62A84A"]))
    for j in range(16):                                               # hay bales on the fields
        x0, y0, w, d = tiles[r.randrange(len(tiles))]
        PR.hay_bale(f"{P}shay{j}", (x0 + r.uniform(-w / 3, w / 3), y0 + r.uniform(-d / 3, d / 3), 0.05),
                    r.uniform(0, 3.14), coll)
    for j, (x, y) in enumerate([(-28.0, -40.0), (-33.0, -46.0), (-22.0, -47.0), (30.0, -58.0), (36.0, -52.0)]):
        PR.far_house(f"{P}farm{j}", (x, y, 0.0), r.uniform(-0.3, 0.3), coll, seed=200 + j)


def countryside(coll):
    """Rolling green hills in a ring (East Prussia is flat: no mountains), fields, windmill, far tree rows."""
    r = random.Random(61)
    for k in range(18):
        a = D(k * 20 + r.uniform(-6, 6))
        rad = r.uniform(380, 650)
        PR.mountain(f"{P}hill{k}", (math.cos(a) * rad, math.sin(a) * rad, 0.0), r.uniform(140, 220),
                    r.uniform(22, 48), r.choice(["#5E8E42", "#6A9A4A", "#567E3C", "#74A452"]), coll, seed=k)
    fields = ["#D8C060", "#C8A848", "#8AB84A", "#B8C858"]
    for k in range(14):                                              # fields (flat coloured patches)
        a = r.uniform(0, 6.28)
        d = r.uniform(120, 330)
        x, y = math.cos(a) * d, math.sin(a) * d
        if y > 20 and abs(x) < 140:
            continue                                                 # behind the forest
        box(f"{P}field{k}", (r.uniform(40, 90), r.uniform(30, 70), 0.04), (x, y, 0.03),
            mat(r.choice(fields), rough=0.95, noise=0.15, pattern="planks", pscale=6.0), None, bevel=0,
            rot=(0, 0, r.uniform(0, 3.14)), coll=coll)
    windmill(f"{P}mill", (140.0, 190.0, 0.0), coll)
    for j in range(80):                                              # far tree rows
        x = r.uniform(-360, 360)
        y = r.choice([-120.0, -220.0, 200.0, 320.0]) + r.uniform(-4, 4)
        if abs(x) < 60 and y < 0 and y > -130:
            continue
        PR.tree_lo(f"{P}row{j}", (x, y, 0.0), coll, kind=r.choice(["round", "pine"]), s=r.uniform(1.8, 2.6),
                   col=r.choice(["#4A8A3A", "#5A9A4A", "#3A7A3A"]))


def windmill(name, loc, coll):
    """A post windmill on the horizon (wooden body, four sails), turning slowly."""
    root = empty(name, loc, coll=coll)
    box(f"{name}_base", (5.0, 5.0, 6.0), (0, 0, 3.0), mat("#8A8E92", rough=0.9, pattern="bricks", pscale=2.0), root,
        bevel=0.1, coll=coll)
    box(f"{name}_body", (5.0, 6.0, 7.0), (0, 0, 9.5), wood("#8A5A34"), root, bevel=0.1, coll=coll)
    PR.gable_roof(f"{name}_roof", (5.6, 6.4), 3.0, (0, 0, 13.0), mat("#5A3A26", rough=0.8), root, coll)
    hub = empty(f"{name}_hub", (0, -3.2, 10.5), root, coll)
    for k in range(4):
        sail = empty(f"{name}_arm{k}", (0, 0, 0), hub, coll)
        sail.rotation_euler = (0, D(90 * k), 0)
        box(f"{name}_sail{k}", (1.6, 0.1, 7.0), (0, 0, 4.2), mat("#EDE6D6", rough=0.9), sail, bevel=0, coll=coll)
    C.key(hub, 1, rot=(0, 0, 0))
    C.key(hub, 600, rot=(0, D(360), 0))
    C.linear(hub)
    return root


def sky_bits(coll):
    """Round clouds and two flocks of birds."""
    K.clouds(coll, center=(0, 0), seed=7, n=22, rmin=220, rmax=520, zmin=70, zmax=140)
    PR.bird_flock(f"{P}birds", (-30.0, 70.0, 38.0), coll, n=7, seed=4, f_end=600)
    PR.bird_flock(f"{P}birds2", (60.0, 120.0, 52.0), coll, n=5, seed=9, f_end=600)


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (called by build_world.py --world tilsit1807)."""
    sc = bpy.context.scene
    K.sky(sc)
    coll = coll or C.collection("LOC_tilsit")
    ground(coll)
    forest_edge(coll)
    camp(coll)
    hunt(coll)
    carriage(f"{P}carriage", CARRIAGE_POS, 0.0, coll)                 # horses to the south (-Y)
    village(coll)
    south_fields(coll)
    countryside(coll)
    sky_bits(coll)
    mood("day")
    K.only("LOC_tilsit")
    print("TILSIT 1807:", len(bpy.data.objects), "objects")
    return coll
