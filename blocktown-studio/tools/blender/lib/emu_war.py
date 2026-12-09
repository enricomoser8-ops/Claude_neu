"""EMU WAR 1932: the wheatbelt of Western Australia near Campion, November 1932. World of videos/02-emu
("Der Emu-Krieg").

Layout (x = east, y = north; 1 unit = 1 m; ground top at z = 0, characters stand at GZ):
- Two red dirt tracks cross at the JUNCTION (TRACK_X, ROAD_Y): the north-south track at x = TRACK_X, the
  east-west road at y = ROAD_Y.
- South-west of the junction: wheat FIELD A (golden blocks of wheat ~1 m high, rows on top, trampled patches
  where the emus feed, PECK_SPOT); south of it the STUBBLE paddock D with stooks (the shooting happens there,
  guns on the grass strip at GUN_SPOT, the emus in small groups at EMU_GROUPS).
- South-east: wheat FIELD B, and south of it the PLOUGHED paddock C (red furrows running east-west: the truck
  chase, CHASE_START -> south).
- Wire fences with timber posts around the fields; the emus come through a broken stretch (FENCE_GAP) of the
  fence between field A and the track.
- North-west: the FARM (weatherboard house with a corrugated iron roof and a veranda, rainwater tank on a
  stand, a shed), the farm gate with its sign "CAMPION · 1932" (FARM_GATE), the WINDMILL water pump (landmark,
  WINDMILL) with its tank and trough, the score board on the farm fence (BOARD), gum trees.
- North-west along the road: the general store with the NEWS STAND (NEWS_STAND).
- North-east: the ARMY CAMP (khaki ridge tents, crates, camp table, fuel drums); the open 1930s army truck
  "em_truck" waits at TRUCK_PARK (front to the south). Pivots: em_truck_body (bounce), em_truck_wh0..3
  (wheels, spin about X). truck_drive() / truck_stuck() animate it.
- Far away: gum tree lines, more farms and windmills, low red-olive hills in a ring at 300-650 m, round clouds.
- LOC_office (x = 320): the government office in the capital (wall map of Australia, desk, telegraph key).
Moods: mood("day") (hot bright November day, the default), "office".

    blender -b --factory-startup -P tools/blender/build_world.py -- --world emu_war --out assets/blender/emu_war.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, key, linear, smooth
from .rig import frustum, bumpy
from .tex import decal, box_tex_mat, image_mat

D = math.radians
P = "em_"                                   # prefix of every object and texture of this world
GZ = 0.02                                   # where feet stand (just above the ground decals)
TRACK_X = 8.0                               # north-south red track (4 m wide)
ROAD_Y = 10.0                               # east-west road (4 m wide)
JUNCTION = (TRACK_X, ROAD_Y, 0.0)
FIELD_A = (-40.0, 5.0, -24.0, 7.0)          # wheat (x0, x1, y0, y1)
FIELD_B = (11.0, 50.0, -20.0, 7.0)          # wheat
FIELD_C = (11.0, 50.0, -62.0, -23.0)        # ploughed, red furrows (truck chase)
FIELD_D = (-40.0, 5.0, -62.0, -27.0)        # stubble with stooks (shooting)
TILE = 3.0
TRAMPLE = [((-9.5, -6.5), 4.2), ((-23.0, -15.0), 3.6), ((21.0, -8.0), 3.6), ((-31.0, 0.0), 3.2),
           ((-2.0, -18.0), 3.0)]
PECK_SPOT = (-9.5, -6.5, GZ)                # centre of the big trampled patch in field A
FENCE_GAP = (5.6, -9.0, -3.0)               # x of the fence, y0, y1 of the broken stretch
FARM_HOUSE = (-15.0, 25.0, 0.0)
FARM_GATE = (-15.0, 12.6, 0.0)
WINDMILL = (-4.0, 19.0, 0.0)
TANK = (-9.0, 26.5, 0.0)
BOARD = (-8.0, 12.9, 0.0)                    # chalk score board on the farm fence (faces south)
STORE = (-31.0, 17.0, 0.0)
NEWS_STAND = (-28.5, 13.4, 0.0)
CAMP = (24.0, 19.0, 0.0)
TRUCK_PARK = (TRACK_X + 4.5, 17.0, 0.0)
MAJOR_SPOT = (20.0, 15.2, GZ)
GUN_SPOT = (-14.0, -25.4, GZ)               # the guns on the grass strip, aiming south over the stubble
EMU_GROUPS = [(-24.0, -38.0, GZ), (-12.0, -42.0, GZ), (-3.0, -36.0, GZ), (-18.0, -48.0, GZ), (-31.0, -45.0, GZ)]
CHASE_START = (16.0, -21.5, 0.0)
OFFICE = (320.0, 0.0, 0.0)

MOODS = {
    # hot bright spring day: deep blue zenith, pale hot horizon, warm haze, sun high from the south-east
    "day": dict(ground="#B89A60", horizon="#DCEAF0", zenith="#2C74D8", strength=1.05, sun=3.3, sun_col="#FFEFD0",
                sun_rot=(54, 32), fill=0.75, fill_col="#A8C4FF", haze=(140.0, 1000.0, 0.22, "#E2E2D6"),
                clouds=("#FFFFFF", 0.45)),
    # the office: softer sun through the open side, warm
    "office": dict(ground="#B89A60", horizon="#DCEAF0", zenith="#2C74D8", strength=0.9, sun=2.2, sun_col="#FFEAD0",
                   sun_rot=(35, 20), fill=0.8, fill_col="#B8CCFF", haze=(140.0, 1000.0, 0.22, "#E2E2D6"),
                   clouds=("#FFFFFF", 0.45)),
}

WHEAT = ["#E2B84A", "#D8AC40", "#E8C25A", "#D2A43C"]
EARS = ["#F2CF64", "#E8BE4A", "#D8A838", "#F6DC80"]
DIRT = "#B85E3A"
DIRT_D = "#9A4A2C"
GUM_LEAF = ["#7E9C6C", "#6E8E60", "#8AA878", "#66845A"]
KHAKI = "#A08C5C"
OLIVE = "#5E6A3A"
WOOD = "#8A6038"
WOOD_D = "#5E3E22"
IRON = "#AEB4B8"
CREAM = "#EADCBE"
TRIM = "#3E6A4A"


def mood(name="day"):
    """Sets the sky, sun and haze (kit.mood)."""
    K.mood(MOODS, name)


def wood(col=WOOD, rough=0.85):
    return mat(col, rough=rough, noise=0.12, pattern="planks", pscale=0.5)


def iron(col=IRON):
    """Corrugated iron (fine vertical ridges, slightly metallic)."""
    return mat(col, rough=0.45, metal=0.35, noise=0.06, pattern="siding", pscale=4.0)


def weatherboard(col=CREAM):
    return mat(col, rough=0.75, noise=0.06, pattern="siding", pscale=1.0)


def trampled_at(x, y):
    return any(math.hypot(x - cx, y - cy) < r for (cx, cy), r in TRAMPLE)


# =============================================================================== ground
def ground(coll):
    """Dry paddock land, paddock decals north of the road, the two red tracks, tussocks and dry grass."""
    box(f"{P}land", (2600.0, 2600.0, 0.2), (0, 0, -0.1), mat("#C2A868", rough=0.95, noise=0.1), None, bevel=0,
        coll=coll)
    for i in range(-4, 4):                                           # paddock tiles north of the road
        for j in range(3):
            decal(f"{P}pad{i}{j}", f"{P}paddock.png", (12.2, 12.2), (i * 12.0 + 6.0, 18.0 + j * 12.0,
                                                                      0.006 + 0.0004 * ((i + j) % 6)),
                  rot=(D(-90), 0, D(90 * ((i + j) % 4))), coll=coll, rough=0.92)
    for i in range(-4, 5):                                           # strips between the fields
        decal(f"{P}strip{i}", f"{P}paddock.png", (12.2, 3.6), (i * 12.0, -25.5, 0.007),
              rot=(D(-90), 0, 0), coll=coll, rough=0.92)
    for k in range(12):                                              # north-south track
        decal(f"{P}track{k}", f"{P}track.png", (4.0, 12.0), (TRACK_X, -100.0 + k * 12.0, 0.016),
              rot=(D(-90), 0, 0), coll=coll, rough=0.9)
    for k in range(12):                                              # east-west road
        decal(f"{P}road{k}", f"{P}track.png", (4.0, 12.0), (-64.0 + k * 12.0, ROAD_Y, 0.014),
              rot=(D(-90), 0, D(90)), coll=coll, rough=0.9)
    r = random.Random(31)
    tm = [mat(c, rough=0.85) for c in ("#C8B070", "#B8A060", "#D8C080", "#A89858")]
    n = 0
    while n < 220:                                                   # dry tussocks (spiky cones)
        x, y = r.uniform(-45, 55), r.uniform(-30, 40)
        if abs(x - TRACK_X) < 2.4 or abs(y - ROAD_Y) < 2.4:
            continue
        if (FIELD_A[0] - 0.5 < x < FIELD_A[1] + 0.5 and FIELD_A[2] - 0.5 < y < FIELD_A[3] + 0.5) or \
                (FIELD_B[0] - 0.5 < x < FIELD_B[1] + 0.5 and FIELD_B[2] - 0.5 < y < FIELD_B[3] + 0.5):
            continue
        t = empty(f"{P}tus{n}", (x, y, 0.0), coll=coll)
        m = tm[r.randrange(len(tm))]
        for b in range(4):
            h = r.uniform(0.25, 0.5)
            cone(f"{P}tus{n}_{b}", 0.05, h, (r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), h / 2), m, t,
                 rot=(r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), 0), verts=4, coll=coll)
        n += 1
    rock = mat("#9A6A4A", rough=0.9, noise=0.2)
    for k in range(40):                                              # red rocks along the tracks
        x = TRACK_X + r.choice((-1, 1)) * r.uniform(2.3, 3.0)
        y = r.uniform(-70, 40)
        if abs(y - ROAD_Y) < 3:
            continue
        s = r.uniform(0.15, 0.35)
        box(f"{P}rock{k}", (s * 1.3, s, s * 0.7), (x, y, s * 0.3), rock, None, rot=(0, 0, r.uniform(0, 3)),
            bevel=s * 0.3, coll=coll)


# =============================================================================== fields
def wheat_field(name, rect, coll, seed):
    """Wheat in blocks of 3 x 3 m (Roblox-like crop): textured sides (stalks + ears), an ear-crowded top decal,
    heights varying a little; trampled tiles (TRAMPLE) are low, flattened and show emu footprints."""
    x0, x1, y0, y1 = rect
    r = random.Random(seed)
    nx, ny = int((x1 - x0) / TILE), int((y1 - y0) / TILE)
    sides = {}
    for i in range(nx):
        for j in range(ny):
            cx, cy = x0 + TILE * (i + 0.5), y0 + TILE * (j + 0.5)
            low = trampled_at(cx, cy)
            h = r.uniform(0.18, 0.26) if low else r.uniform(0.9, 1.1)
            top = r.choice(WHEAT)
            mk = (top, low)
            if mk not in sides:
                sides[mk] = box_tex_mat(f"{P}wheat_side.png", f"{P}wheat_side.png", f"{P}wheat_side.png", top=top,
                                        rough=0.85, name=f"{P}wheat_{top}_{int(low)}")
            box(f"{name}_t{i}_{j}", (TILE, TILE, h), (cx, cy, h / 2), sides[mk], None, bevel=0, coll=coll)
            decal(f"{name}_top{i}_{j}", f"{P}trampled.png" if low else f"{P}wheat_top.png", (TILE, TILE),
                  (cx, cy, h + 0.012), rot=(D(-90), 0, D(90 * r.randint(0, 3))), coll=coll, rough=0.85)
    return nx, ny


def stalks(name, center, spread, n, coll, seed, h=(0.9, 1.25), avoid=None):
    """Loose wheat clumps (3 stalks with ears) for close-ups: edges of the blocks, around trampled patches."""
    r = random.Random(seed)
    stem = mat("#D2A848", rough=0.8)
    ears = [mat(c, rough=0.6, noise=0.1) for c in EARS]
    k = 0
    tries = 0
    while k < n and tries < n * 6:
        tries += 1
        x = center[0] + r.uniform(-spread[0], spread[0])
        y = center[1] + r.uniform(-spread[1], spread[1])
        if avoid and avoid(x, y):
            continue
        g = empty(f"{name}{k}", (x, y, 0.0), coll=coll)
        g.rotation_euler = (0, 0, r.uniform(0, 6.28))
        for b in range(3):
            hh = r.uniform(*h)
            ax, ay = r.uniform(-0.18, 0.18), r.uniform(-0.18, 0.18)
            bx, by = (b - 1) * 0.05, r.uniform(-0.04, 0.04)

            def at(t, ax=ax, ay=ay, bx=bx, by=by):              # point at height t along the tilted stalk
                return (bx + t * math.cos(ax) * math.sin(ay), by - t * math.sin(ax), t * math.cos(ax) * math.cos(ay))
            box(f"{name}{k}_{b}s", (0.022, 0.022, hh), at(hh / 2), stem, g, rot=(ax, ay, 0), bevel=0, coll=coll)
            box(f"{name}{k}_{b}e", (0.05, 0.05, 0.16), at(hh + 0.06), ears[r.randrange(len(ears))], g,
                rot=(ax, ay, 0), bevel=0.015, coll=coll)
        k += 1


def stubble_field(rect, coll, seed):
    """Harvested paddock: low stubble blocks with a row texture, stooks (sheaves leaning together)."""
    x0, x1, y0, y1 = rect
    r = random.Random(seed)
    m = box_tex_mat(f"{P}wheat_side.png", top="#C89A48", rough=0.9, name=f"{P}stubble_m")
    nx, ny = int((x1 - x0) / TILE), int((y1 - y0) / TILE)
    for i in range(nx):
        for j in range(ny):
            cx, cy = x0 + TILE * (i + 0.5), y0 + TILE * (j + 0.5)
            h = r.uniform(0.07, 0.11)
            box(f"{P}stub{i}_{j}", (TILE, TILE, h), (cx, cy, h / 2), m, None, bevel=0, coll=coll)
            decal(f"{P}stubt{i}_{j}", f"{P}stubble.png", (TILE, TILE), (cx, cy, h + 0.01),
                  rot=(D(-90), 0, D(90 * r.randint(0, 3))), coll=coll, rough=0.9)
    k = 0
    for i in range(7):                                               # stooks in loose rows
        for j in range(5):
            x = x0 + 4.0 + i * 6.0 + r.uniform(-1.0, 1.0)
            y = y0 + 4.0 + j * 7.0 + r.uniform(-1.0, 1.0)
            if any(math.hypot(x - g[0], y - g[1]) < 3.2 for g in EMU_GROUPS):
                continue
            stook(f"{P}stook{k}", (x, y, 0.08), coll, seed=k)
            k += 1


def stook(name, loc, coll, seed=0):
    """Sheaves of wheat leaning together (a little golden tent with a tied band and ears on top)."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, r.uniform(0, 3.14))
    gm = mat(r.choice(WHEAT), rough=0.85, noise=0.2)
    band = mat("#A07830", rough=0.8)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        sh = empty(f"{name}_s{k}", (math.cos(a) * 0.18, math.sin(a) * 0.18, 0.0), root, coll)
        sh.rotation_euler = (math.sin(a) * D(14), -math.cos(a) * D(14), 0)
        frustum(f"{name}_b{k}", 0.16, 0.12, 0.95, (0, 0, 0.47), gm, sh, verts=8, coll=coll)
        cylinder(f"{name}_band{k}", 0.135, 0.06, (0, 0, 0.55), band, sh, verts=8, coll=coll)
        cone(f"{name}_ear{k}", 0.17, 0.3, (0, 0, 1.08), mat(EARS[k % 4], rough=0.7), sh, verts=8, coll=coll)
    return root


def plough_field(rect, coll, seed):
    """Ploughed paddock: red soil with furrow ridges running east-west (the truck bounces across them)."""
    x0, x1, y0, y1 = rect
    r = random.Random(seed)
    box(f"{P}plough_base", (x1 - x0, y1 - y0, 0.06), ((x0 + x1) / 2, (y0 + y1) / 2, 0.03),
        mat("#A85434", rough=0.95, noise=0.18), None, bevel=0, coll=coll)
    rm = [mat(c, rough=0.95, noise=0.2) for c in ("#B85E3A", "#C8683E", "#A85030")]
    y = y0 + 0.4
    k = 0
    while y < y1 - 0.3:
        box(f"{P}furrow{k}", (x1 - x0 - 0.4, 0.42, 0.22), ((x0 + x1) / 2, y, 0.1), rm[k % 3], None,
            rot=(D(r.uniform(-3, 3)), 0, 0), bevel=0.08, coll=coll)
        y += 0.85
        k += 1
    for k in range(26):                                              # clods
        s = r.uniform(0.15, 0.3)
        box(f"{P}clod{k}", (s, s * 0.8, s * 0.6), (r.uniform(x0 + 1, x1 - 1), r.uniform(y0 + 1, y1 - 1), 0.24),
            rm[k % 3], None, rot=(r.uniform(0, 1), r.uniform(0, 1), r.uniform(0, 3)), bevel=s * 0.3, coll=coll)


def fields(coll):
    wheat_field(f"{P}A", FIELD_A, coll, 11)
    wheat_field(f"{P}B", FIELD_B, coll, 12)
    stubble_field(FIELD_D, coll, 13)
    plough_field(FIELD_C, coll, 14)
    # loose stalks where the camera comes close: field edges along the track, trampled patches, the strip
    stalks(f"{P}skA", (4.4, -8.5, 0.0), (0.8, 14.0), 70, coll, 21)
    stalks(f"{P}skB", (11.6, -6.5, 0.0), (0.8, 12.0), 40, coll, 22)
    for k, ((cx, cy), rad) in enumerate(TRAMPLE):
        stalks(f"{P}skT{k}_", (cx, cy, 0.0), (rad + 0.5, rad + 0.5), 34, coll, 30 + k, h=(0.25, 1.0),
               avoid=lambda x, y, cx=cx, cy=cy, rad=rad: math.hypot(x - cx, y - cy) < rad - 1.2)
    stalks(f"{P}skS", (-17.0, -24.3, 0.0), (14.0, 0.5), 60, coll, 40)
    stalks(f"{P}skN", (-17.0, 7.3, 0.0), (18.0, 0.4), 50, coll, 41)


# =============================================================================== fences
def wire_fence(name, p0, p1, coll, gap=None, step=3.0, h=1.15):
    """Timber posts every `step` m and three straight wires; gap = (t0, t1) along the fence (fractions) where
    the wires are broken and hang to the ground (the emus walked through)."""
    x0, y0, _ = p0
    x1, y1, _ = p1
    L = math.hypot(x1 - x0, y1 - y0)
    rz = math.atan2(y1 - y0, x1 - x0)
    n = max(1, int(L / step))
    root = empty(name, (x0, y0, 0.0), coll=coll)
    root.rotation_euler = (0, 0, rz)
    pm = mat("#7A5A3A", rough=0.95, noise=0.25)
    wm = mat("#8A8E92", rough=0.4, metal=0.6)
    for k in range(n + 1):
        lean = D(4) if gap and gap[0] * L < k * L / n < gap[1] * L else 0.0
        box(f"{name}_p{k}", (0.12, 0.12, h + 0.1), (k * L / n, 0, (h + 0.1) / 2), pm, root,
            rot=(lean, 0, 0), bevel=0.02, coll=coll)
    segs = [(0.0, L)] if not gap else [(0.0, gap[0] * L), (gap[1] * L, L)]
    for si, (a, b) in enumerate(segs):
        if b - a < 0.3:
            continue
        for wi, z in enumerate((0.45, 0.75, 1.05)):
            PR.tube(f"{name}_w{si}_{wi}", (a, 0.0, z * h / 1.15), (b, 0.0, z * h / 1.15), 0.009, wm, root, coll,
                    verts=5)
    if gap:                                                          # broken wires sagging to the ground
        for wi, z in enumerate((0.45, 0.75, 1.05)):
            a = gap[0] * L
            PR.tube(f"{name}_brk{wi}", (a, 0.0, z * h / 1.15), (a + 1.2 + wi * 0.4, -0.3 - wi * 0.2, 0.04), 0.009,
                    wm, root, coll, verts=5)
            b = gap[1] * L
            PR.tube(f"{name}_brkb{wi}", (b, 0.0, z * h / 1.15), (b - 1.0 - wi * 0.5, 0.35 + wi * 0.2, 0.04), 0.009,
                    wm, root, coll, verts=5)
    return root


def fences(coll):
    gy0, gy1 = FENCE_GAP[1], FENCE_GAP[2]
    x = FENCE_GAP[0]
    y0, y1 = FIELD_A[2] - 3.0, FIELD_A[3] + 0.8
    wire_fence(f"{P}fenA_e", (x, y0, 0.0), (x, y1, 0.0), coll, gap=((gy0 - y0) / (y1 - y0), (gy1 - y0) / (y1 - y0)))
    wire_fence(f"{P}fenB_w", (10.4, -62.0, 0.0), (10.4, 7.8, 0.0), coll)
    wire_fence(f"{P}fenA_d", (5.6, -62.0, 0.0), (5.6, y0, 0.0), coll)
    wire_fence(f"{P}fenN_a", (-44.0, 7.8, 0.0), (5.6, 7.8, 0.0), coll)
    wire_fence(f"{P}fenN_b", (10.4, 7.8, 0.0), (52.0, 7.8, 0.0), coll)
    wire_fence(f"{P}fenD_s", (-44.0, -63.0, 0.0), (5.6, -63.0, 0.0), coll)
    wire_fence(f"{P}fenC_s", (10.4, -63.0, 0.0), (52.0, -63.0, 0.0), coll)
    wire_fence(f"{P}fenW", (-44.0, -63.0, 0.0), (-44.0, 7.8, 0.0), coll)
    wire_fence(f"{P}fenE", (52.0, -63.0, 0.0), (52.0, 7.8, 0.0), coll)
    wire_fence(f"{P}fenFarm", (-36.0, 12.4, 0.0), (FARM_GATE[0] - 2.2, 12.4, 0.0), coll)
    wire_fence(f"{P}fenFarm2", (FARM_GATE[0] + 2.2, 12.4, 0.0), (5.6, 12.4, 0.0), coll)


# =============================================================================== trees and bush
def gum_tree(name, loc, coll, s=1.0, seed=0):
    """Eucalyptus: tall pale trunk with peeling bark, crooked branches, sparse grey-green leaf clumps."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    bark = image_mat(f"{P}bark.png", rough=0.8, alpha=False)
    H = r.uniform(5.5, 7.5) * s
    frustum(f"{name}_trunk", 0.32 * s, 0.18 * s, H, (0, 0, H / 2), bark, root, verts=10, coll=coll)
    lm = [mat(c, rough=0.85, noise=0.2) for c in GUM_LEAF]
    bm = mat("#D8CCB8", rough=0.8, noise=0.2)
    for k in range(4):
        a = k * 1.7 + r.uniform(-0.4, 0.4)
        z0 = H * r.uniform(0.55, 0.85)
        L = r.uniform(2.0, 3.2) * s
        p1 = (math.cos(a) * L * 0.7, math.sin(a) * L * 0.7, z0 + L * 0.75)
        PR.tube(f"{name}_br{k}", (0, 0, z0), p1, 0.09 * s, bm, root, coll, verts=6)
        for j in range(2):
            c = sphere(f"{name}_lf{k}_{j}", r.uniform(0.9, 1.4) * s,
                       (p1[0] + r.uniform(-0.6, 0.6) * s, p1[1] + r.uniform(-0.6, 0.6) * s, p1[2] + r.uniform(0.0, 0.6) * s),
                       lm[r.randrange(4)], root, segs=10, coll=coll)
            c.scale = (1.3, 1.1, 0.6)
            bumpy(c, 0.2 * s, 0.5)
    c = sphere(f"{name}_crown", 1.5 * s, (0, 0, H + 0.6 * s), lm[r.randrange(4)], root, segs=10, coll=coll)
    c.scale = (1.3, 1.2, 0.65)
    bumpy(c, 0.2 * s, 0.5)
    PR.contact_shadow(f"{name}_sh", (4.0 * s, 4.0 * s), (0, 0, 0.02), root, coll, strength=0.25)
    return root


def gum_lo(name, loc, coll, s=1.0, seed=0):
    """Cheap far gum tree: white trunk + two flattened grey-green balls."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    box(f"{name}_t", (0.35 * s, 0.35 * s, 5.0 * s), (0, 0, 2.5 * s), mat("#E0D8C8", rough=0.9), root, bevel=0,
        coll=coll)
    for k in range(2):
        c = sphere(f"{name}_c{k}", r.uniform(1.6, 2.2) * s, (r.uniform(-0.8, 0.8) * s, 0, (4.8 + k * 1.4) * s),
                   mat(r.choice(GUM_LEAF), rough=0.9, noise=0.2), root, segs=10, coll=coll)
        c.scale = (1.3, 1.2, 0.6)
    return root


def scrub(name, loc, coll, s=1.0, seed=0):
    """Dry bush: olive and dusty-green lumps with a few dead twigs."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    cols = ["#8A9A5A", "#9AA468", "#7A8A50", "#A8A870"]
    for k in range(3):
        sp = sphere(f"{name}_b{k}", r.uniform(0.4, 0.6) * s, (r.uniform(-0.4, 0.4) * s, r.uniform(-0.3, 0.3) * s,
                                                                0.3 * s), mat(r.choice(cols), rough=0.9, noise=0.2),
                    root, segs=10, coll=coll)
        sp.scale = (1, 1, 0.7)
        bumpy(sp, 0.1 * s, 0.25)
    for k in range(3):
        a = r.uniform(0, 6.28)
        PR.tube(f"{name}_tw{k}", (0, 0, 0.2 * s), (math.cos(a) * 0.7 * s, math.sin(a) * 0.7 * s, 0.9 * s), 0.015 * s,
                mat("#8A7A6A", rough=0.9), root, coll, verts=4)
    return root


def trees(coll):
    """Gum trees around the farm, along the road and the field edges; scrub; far tree lines."""
    r = random.Random(41)
    spots = [(-24.0, 30.0), (-20.0, 34.0), (-6.0, 31.0), (2.0, 27.0), (-30.0, 24.0), (-36.0, 30.0),
             (-1.0, 14.5), (13.5, 13.8), (31.0, 26.0), (36.0, 21.0), (17.0, 28.0), (-42.0, 14.0), (-46.0, -6.0),
             (-46.0, -30.0), (-47.0, -50.0), (55.0, -4.0), (56.0, -30.0), (55.0, -52.0), (2.5, -26.0),
             (-30.0, -26.5), (30.0, -21.5), (44.0, -21.8), (-8.0, 36.0), (8.0, 34.0), (-48.0, 22.0),
             (12.8, -24.0), (3.0, -66.0), (-22.0, -66.5), (24.0, -66.0), (44.0, -67.0)]
    for k, (x, y) in enumerate(spots):
        gum_tree(f"{P}gum{k}", (x, y, 0.0), coll, s=r.uniform(0.9, 1.25), seed=k)
    for k in range(36):                                              # scrub along fences and around the farm
        x, y = r.choice([(r.uniform(-44, 52), r.uniform(8.6, 11.4) + 3.2), (r.uniform(-47, -44.5), r.uniform(-62, 8)),
                         (r.uniform(52.5, 56), r.uniform(-62, 8)), (r.uniform(-40, 50), r.uniform(-66, -63.6)),
                         (r.uniform(-40, 50), r.uniform(28, 45))])
        if abs(x - TRACK_X) < 2.8 or abs(x - FARM_GATE[0]) < 3:
            continue
        scrub(f"{P}scrub{k}", (x, y, 0.0), coll, s=r.uniform(0.8, 1.3), seed=k)
    for k in range(260):                                             # the bush and far tree lines all around
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(75, 260)
        x, y = math.cos(a) * d, math.sin(a) * d * 0.9
        gum_lo(f"{P}far{k}", (x, y, 0.0), coll, s=r.uniform(1.0, 1.6), seed=k)
    for k in range(90):                                              # dense bush north of the farm
        gum_lo(f"{P}nb{k}", (r.uniform(-70, 70), r.uniform(42, 80), 0.0), coll, s=r.uniform(0.9, 1.4), seed=500 + k)


# =============================================================================== farm
def farmhouse(name, loc, coll):
    """Weatherboard farmhouse (cream boards, green trim), red corrugated iron roof, veranda on posts across the
    front (south), blue windows in thick white frames, brick chimney, front steps."""
    root = PR.root_of(name, loc, 0.0, coll=coll)
    W, Dp, H = 10.0, 7.0, 3.2
    box(f"{name}_stumps", (W + 0.1, Dp + 0.1, 0.5), (0, 0, 0.25), mat("#7A6A5A", rough=0.95), root, bevel=0, coll=coll)
    box(f"{name}_walls", (W, Dp, H), (0, 0, 0.5 + H / 2), weatherboard(), root, bevel=0.05, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_corner{sx}{sy}", (0.14, 0.14, H), (sx * W / 2, sy * Dp / 2, 0.5 + H / 2), mat(TRIM), root,
                bevel=0.02, coll=coll)
    roof = mat("#A8443A", rough=0.45, metal=0.3, pattern="siding", pscale=4.0)
    PR.gable_roof(f"{name}_roof", (W + 1.0, Dp + 0.8), 2.4, (0, 0, 0.5 + H), roof, root, coll)
    vr = mat("#B8504A", rough=0.45, metal=0.3, pattern="siding", pscale=4.0)
    box(f"{name}_ver_roof", (W + 0.6, 2.6, 0.08), (0, -Dp / 2 - 1.25, 0.5 + H - 0.25), vr, root,
        rot=(D(-10), 0, 0), bevel=0, coll=coll)
    box(f"{name}_ver_floor", (W + 0.4, 2.4, 0.12), (0, -Dp / 2 - 1.2, 0.44), wood("#9A7048"), root, bevel=0.01,
        coll=coll)
    for k in range(6):
        x = -W / 2 + k * W / 5
        box(f"{name}_post{k}", (0.12, 0.12, H - 0.2), (x, -Dp / 2 - 2.3, 0.5 + (H - 0.2) / 2), mat("#F2ECDC"),
            root, bevel=0.02, coll=coll)
        if k < 5:
            box(f"{name}_rail{k}", (W / 5 - 0.14, 0.06, 0.06), (x + W / 10, -Dp / 2 - 2.3, 1.3), mat("#F2ECDC"),
                root, bevel=0, coll=coll)
    box(f"{name}_steps", (1.4, 0.6, 0.3), (0, -Dp / 2 - 2.7, 0.15), wood("#8A6040"), root, bevel=0.01, coll=coll)
    glass = mat("#2F6FE0", rough=0.05, spec=1.0)
    for k, x in enumerate((-3.3, 3.3, -1.6)):
        if k == 2:
            box(f"{name}_door", (1.0, 0.08, 2.1), (0.0, -Dp / 2 - 0.02, 1.55), mat("#2E5A3A", rough=0.5), root,
                bevel=0.02, coll=coll)
            box(f"{name}_knob", (0.08, 0.08, 0.08), (0.35, -Dp / 2 - 0.08, 1.55), mat("#D8B048", metal=0.8), root,
                bevel=0, coll=coll)
            continue
        box(f"{name}_winf{k}", (1.6, 0.1, 1.5), (x, -Dp / 2 - 0.03, 2.1), mat("#F4F0E6", rough=0.5), root,
            bevel=0.03, coll=coll)
        box(f"{name}_win{k}", (1.3, 0.1, 1.2), (x, -Dp / 2 - 0.06, 2.1), glass, root, bevel=0.02, coll=coll)
        box(f"{name}_winx{k}", (0.06, 0.12, 1.2), (x, -Dp / 2 - 0.08, 2.1), mat("#F4F0E6"), root, bevel=0, coll=coll)
        for sx in (-1, 1):
            box(f"{name}_shut{k}{sx}", (0.45, 0.06, 1.5), (x + sx * 1.05, -Dp / 2 - 0.04, 2.1), mat(TRIM, rough=0.6),
                root, bevel=0.02, coll=coll)
    for sx in (-1, 1):                                               # side windows
        box(f"{name}_swin{sx}", (0.1, 1.3, 1.2), (sx * (W / 2 + 0.04), 0.5, 2.1), glass, root, bevel=0.02, coll=coll)
        box(f"{name}_swinf{sx}", (0.08, 1.6, 1.5), (sx * (W / 2 + 0.02), 0.5, 2.1), mat("#F4F0E6"), root, bevel=0.02,
            coll=coll)
    box(f"{name}_chim", (0.9, 0.9, 3.4), (3.0, 1.5, 0.5 + H + 1.4), mat("#A8483A", rough=0.85, pattern="bricks",
                                                                        pscale=1.5), root, bevel=0.04, coll=coll)
    for k, x in enumerate((-4.2, 4.0)):                              # pot plants and a bench on the veranda
        frustum(f"{name}_pot{k}", 0.22, 0.28, 0.4, (x, -Dp / 2 - 1.6, 0.7), mat("#B8603A"), root, verts=10, coll=coll)
        PR.bush(f"{name}_potp{k}", (x, -Dp / 2 - 1.6, 0.85), coll, s=0.4, seed=k, flowers=["#E84A5A"]).parent = root
    PR.bench(f"{name}_bench", (-2.0, -Dp / 2 - 0.9, 0.5), 0.0, coll).parent = root
    PR.contact_shadow(f"{name}_sh", (W + 3.0, Dp + 5.0), (0, -1.0, 0.02), root, coll, strength=0.3)
    return root


def water_tank(name, loc, coll, r=1.4, h=2.2, stand=1.6):
    """Corrugated iron rainwater tank on a timber stand, with a tap and a downpipe."""
    root = empty(name, loc, coll=coll)
    if stand:
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(f"{name}_leg{sx}{sy}", (0.16, 0.16, stand), (sx * r * 0.7, sy * r * 0.7, stand / 2), wood(WOOD_D),
                    root, bevel=0.02, coll=coll)
        box(f"{name}_deck", (r * 2.1, r * 2.1, 0.12), (0, 0, stand), wood("#8A6040"), root, bevel=0.02, coll=coll)
    cylinder(f"{name}_tank", r, h, (0, 0, stand + 0.06 + h / 2), iron("#B8BEC2"), root, verts=28, coll=coll)
    cone(f"{name}_cap", r + 0.06, 0.4, (0, 0, stand + 0.06 + h + 0.2), iron("#A8AEB2"), root, verts=28, coll=coll)
    for z in (0.3, h - 0.3):
        cylinder(f"{name}_ring{z:.1f}", r + 0.02, 0.06, (0, 0, stand + 0.06 + z), mat("#8A9094", metal=0.5), root,
                 verts=28, coll=coll)
    box(f"{name}_tap", (0.08, 0.2, 0.08), (0, -r - 0.08, stand + 0.3), mat("#C8A050", metal=0.8), root, bevel=0,
        coll=coll)
    return root


def windmill_pump(name, loc, coll):
    """Farm windmill water pump (landmark): steel lattice tower, wheel of 18 blades turning in the wind, tail
    vane, pump rod, a round tank and a trough beside it."""
    root = empty(name, loc, coll=coll)
    steel = mat("#7A8086", rough=0.45, metal=0.6)
    H = 11.0
    top = 0.55
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        PR.tube(f"{name}_leg{k}", (sx * 1.6, sy * 1.6, 0.0), (sx * top, sy * top, H), 0.06, steel, root, coll,
                verts=6)
    for j in range(5):                                               # cross braces
        z0, z1 = j * H / 5, (j + 1) * H / 5
        w0 = 1.6 + (top - 1.6) * j / 5
        w1 = 1.6 + (top - 1.6) * (j + 1) / 5
        for k, ((ax, ay), (bx, by)) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)),
                                                 ((-1, 1), (-1, -1)))):
            PR.tube(f"{name}_br{j}_{k}", (ax * w0, ay * w0, z0 + 0.1), (bx * w1, by * w1, z1), 0.025, steel, root, coll,
                    verts=4)
    box(f"{name}_plat", (1.5, 1.5, 0.08), (0, 0, H), wood("#8A6A4A"), root, bevel=0, coll=coll)
    head = empty(f"{name}_head", (0, 0, H + 0.4), root, coll)
    box(f"{name}_gear", (0.5, 1.0, 0.5), (0, 0.1, 0.1), mat("#5A6066", metal=0.5, rough=0.4), head, bevel=0.06,
        coll=coll)
    PR.tube(f"{name}_tailarm", (0, 0.5, 0.15), (0, 3.0, 0.4), 0.05, steel, head, coll, verts=6)
    box(f"{name}_vane", (0.05, 1.6, 1.0), (0, 3.6, 0.5), mat("#C8302A", rough=0.5), head, bevel=0.02, coll=coll)
    box(f"{name}_vanes", (0.06, 1.62, 0.18), (0, 3.6, 0.5), mat("#F2ECDC", rough=0.5), head, bevel=0, coll=coll)
    hub = empty(f"{name}_hub", (0, -0.6, 0.1), head, coll)
    bl = mat("#D8DCE0", rough=0.4, metal=0.5)
    for k in range(18):
        a = 2 * math.pi * k / 18
        arm = empty(f"{name}_arm{k}", (0, 0, 0), hub, coll)
        arm.rotation_euler = (0, a, 0)
        box(f"{name}_blade{k}", (0.32, 0.03, 1.3), (0, 0, 1.25), bl, arm, rot=(0, D(18), 0), bevel=0, coll=coll)
    cylinder(f"{name}_ring", 1.95, 0.04, (0, 0, 0), steel, hub, rot=(D(90), 0, 0), verts=32, coll=coll)
    cylinder(f"{name}_hubc", 0.22, 0.25, (0, -0.05, 0), mat("#C8302A", rough=0.4), hub, rot=(D(90), 0, 0), verts=12,
             coll=coll)
    key(hub, 1, rot=(0, 0, 0))
    key(hub, 240, rot=(0, D(-720), 0))
    linear(hub)
    PR.cyclic(hub)
    PR.tube(f"{name}_rod", (0, 0, 0.3), (0, 0, H), 0.03, steel, root, coll, verts=5)
    water_tank(f"{name}_tank", (3.2, 1.0, 0.0), coll, r=1.8, h=1.4, stand=0).parent = root
    tr = empty(f"{name}_trough", (-1.0, -2.6, 0.0), root, coll)
    box(f"{tr.name}_b", (2.8, 0.7, 0.5), (0, 0, 0.25), iron("#A0A6AA"), tr, bevel=0.05, coll=coll)
    box(f"{tr.name}_w", (2.6, 0.55, 0.02), (0, 0, 0.44), mat("#5A9AC8", rough=0.05, spec=1.0), tr, bevel=0, coll=coll)
    PR.contact_shadow(f"{name}_sh", (4.0, 4.0), (0, 0, 0.02), root, coll, strength=0.3)
    return root


def shed(name, loc, rot_z, coll):
    """Open-fronted corrugated iron machinery shed with a horse-drawn plough and a stack of bags."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    im = iron()
    box(f"{name}_back", (6.0, 0.08, 3.0), (0, 2.0, 1.5), im, root, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_side{sx}", (0.08, 4.0, 3.0), (sx * 3.0, 0, 1.5), im, root, bevel=0, coll=coll)
        box(f"{name}_post{sx}", (0.14, 0.14, 3.2), (sx * 2.95, -2.0, 1.6), wood(WOOD_D), root, bevel=0.02, coll=coll)
    box(f"{name}_roof", (6.6, 4.8, 0.08), (0, 0, 3.2), iron("#9AA0A4"), root, rot=(D(-6), 0, 0), bevel=0, coll=coll)
    for k in range(5):
        box(f"{name}_bag{k}", (0.7, 0.45, 0.35), (-1.8 + (k % 3) * 0.75, 1.4, 0.2 + (k // 3) * 0.36),
            mat("#D8C8A0", rough=0.95, noise=0.2), root, bevel=0.1, coll=coll)
    for k in range(3):
        box(f"{name}_pl{k}", (0.1, 1.6, 0.1), (0.8 + k * 0.4, 0.4, 0.6), mat("#4A4A50", metal=0.4), root,
            rot=(D(20), 0, 0), bevel=0, coll=coll)
    return root


def farm_gate(name, loc, coll):
    """Two tall posts, a crossbar with the arched sign 'CAMPION · 1932', a swung-open farm gate."""
    root = empty(name, loc, coll=coll)
    pm = wood("#6A4A2E")
    for sx in (-1, 1):
        box(f"{name}_post{sx}", (0.3, 0.3, 4.2), (sx * 2.1, 0, 2.1), pm, root, bevel=0.04, coll=coll)
    box(f"{name}_bar", (4.8, 0.25, 0.25), (0, 0, 3.9), pm, root, bevel=0.03, coll=coll)
    box(f"{name}_board", (3.2, 0.1, 0.86), (0, -0.02, 3.3), wood("#9A6A3A"), root, bevel=0.02, coll=coll)
    decal(f"{name}_sign", f"{P}gate.png", (3.0, 0.8), (0, -0.09, 3.3), root, coll=coll, rough=0.8)
    decal(f"{name}_signb", f"{P}gate.png", (3.0, 0.8), (0, 0.09, 3.3), root, rot=(0, 0, D(180)), coll=coll, rough=0.8)
    for sx in (-1, 1):                                               # chains holding the sign
        PR.tube(f"{name}_ch{sx}", (sx * 1.4, 0, 3.77), (sx * 1.4, 0, 3.72), 0.012, mat("#5A5A60", metal=0.7), root,
                coll, verts=4)
    gate = empty(f"{name}_gate", (-2.0, 0, 0.0), root, coll)
    gate.rotation_euler = (0, 0, D(-115))                            # swung open towards the farm
    gm = mat("#9AA0A6", metal=0.5, rough=0.4)
    for z in (0.3, 0.7, 1.1):
        box(f"{name}_g{z}", (3.6, 0.06, 0.06), (1.8, 0, z), gm, gate, bevel=0, coll=coll)
    for k in range(5):
        box(f"{name}_gv{k}", (0.06, 0.06, 0.9), (0.1 + k * 0.85, 0, 0.7), gm, gate, bevel=0, coll=coll)
    box(f"{name}_mail", (0.45, 0.35, 0.3), (2.6, -0.3, 1.1), mat("#C8302A", rough=0.4), root, bevel=0.05, coll=coll)
    box(f"{name}_mailp", (0.08, 0.08, 1.0), (2.6, -0.3, 0.5), pm, root, bevel=0, coll=coll)
    return root


def score_board(name, loc, coll):
    """Chalk board on two posts at the farm fence (faces south): 'WER GEWINNT?' EMUS | ARMEE."""
    root = PR.root_of(name, loc, 0.0, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_post{sx}", (0.12, 0.12, 2.3), (sx * 0.9, 0.05, 1.15), wood(WOOD_D), root, bevel=0.02, coll=coll)
    box(f"{name}_back", (1.75, 0.06, 1.22), (0, 0.0, 1.55), wood("#7A5230"), root, bevel=0.02, coll=coll)
    decal(f"{name}_face", f"{P}board.png", (1.6, 1.1), (0, -0.04, 1.55), root, coll=coll, rough=0.9)
    box(f"{name}_ledge", (1.6, 0.12, 0.04), (0, -0.06, 0.95), wood("#7A5230"), root, bevel=0, coll=coll)
    box(f"{name}_chalk", (0.1, 0.03, 0.03), (0.5, -0.08, 0.98), mat("#F2F0E8"), root, bevel=0, coll=coll)
    return root


def farm(coll):
    farmhouse(f"{P}house", FARM_HOUSE, coll)
    water_tank(f"{P}htank", TANK, coll)
    windmill_pump(f"{P}mill", WINDMILL, coll)
    shed(f"{P}shed", (-26.0, 27.0, 0.0), D(10), coll)
    farm_gate(f"{P}gate", FARM_GATE, coll)
    score_board(f"{P}board", BOARD, coll)
    r = random.Random(51)
    for k in range(6):                                               # a few sheep-proof posts, drums, a wheelbarrow
        x, y = r.uniform(-24, -6), r.uniform(15, 20)
        if abs(x - FARM_GATE[0]) < 2.5:
            continue
        cylinder(f"{P}drum{k}", 0.3, 0.9, (x, y, 0.45), mat(r.choice(["#8A3A2A", "#3A5A7A", "#6A6A50"]), metal=0.3,
                                                                rough=0.5), None, verts=14, coll=coll)
    PR.hay_bale(f"{P}hay0", (-19.0, 18.0, 0.0), D(20), coll)
    PR.hay_bale(f"{P}hay1", (-20.2, 18.6, 0.0), D(-10), coll)
    for k, (x, y) in enumerate(((-12.0, 16.5), (-17.5, 15.5), (-5.0, 15.0))):
        PR.bush(f"{P}gbush{k}", (x, y, 0.0), coll, s=0.8, seed=k, flowers=["#E8C84A"] if k % 2 else None)


# =============================================================================== store and news stand
def store(coll):
    """General store with a false front, the sign 'LADEN · POST · ZEITUNG', a veranda, and the news stand with
    the 'EXTRABLATT - EMUS BESIEGEN ARMEE!' poster and a pile of newspapers."""
    root = PR.root_of(f"{P}store", STORE, 0.0, coll=coll)
    box(f"{P}store_body", (8.0, 6.0, 3.4), (0, 1.0, 1.7), weatherboard("#D8C8A8"), root, bevel=0.05, coll=coll)
    box(f"{P}store_front", (8.4, 0.2, 5.0), (0, -2.05, 2.5), weatherboard("#E8DCC0"), root, bevel=0.03, coll=coll)
    decal(f"{P}store_sign", f"{P}store.png", (6.4, 1.4), (0, -2.17, 4.1), root, coll=coll, rough=0.6)
    box(f"{P}store_ver", (8.6, 2.6, 0.08), (0, -3.3, 3.0), iron("#9AA0A4"), root, rot=(D(-8), 0, 0), bevel=0,
        coll=coll)
    for sx in (-1, 0, 1):
        box(f"{P}store_post{sx}", (0.12, 0.12, 3.0), (sx * 4.0, -4.5, 1.5), mat("#F2ECDC"), root, bevel=0.02, coll=coll)
    glass = mat("#2F6FE0", rough=0.05, spec=1.0)
    for sx in (-1, 1):
        box(f"{P}store_win{sx}", (2.2, 0.1, 1.6), (sx * 2.4, -2.2, 1.5), glass, root, bevel=0.03, coll=coll)
        box(f"{P}store_winf{sx}", (2.4, 0.08, 1.8), (sx * 2.4, -2.18, 1.5), mat("#2E5A3A"), root, bevel=0.03, coll=coll)
    box(f"{P}store_door", (1.2, 0.1, 2.3), (0, -2.2, 1.15), mat("#2E5A3A", rough=0.5), root, bevel=0.02, coll=coll)
    for k in range(3):                                               # crates and sacks on the veranda
        TT_crate(f"{P}store_cr{k}", (-3.5 + k * 0.9, -3.2, 0.0), D(10 * k), coll, root)
    ns = PR.root_of(f"{P}news", NEWS_STAND, D(8), coll=coll)
    box(f"{P}news_table", (1.6, 0.8, 0.08), (0, 0, 0.85), wood("#9A6E40"), ns, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}news_leg{sx}{sy}", (0.06, 0.06, 0.84), (sx * 0.72, sy * 0.33, 0.42), wood(WOOD_D), ns, bevel=0,
                coll=coll)
    for k in range(3):                                               # paper piles (front page up)
        for j in range(4):
            box(f"{P}news_pile{k}_{j}", (0.42, 0.56, 0.02), (-0.5 + k * 0.5, 0.0, 0.9 + j * 0.025),
                mat("#EEE6D2", rough=0.9), ns, rot=(0, 0, D(3 * (j % 2))), bevel=0, coll=coll)
        decal(f"{P}news_top{k}", f"{P}news.png", (0.42, 0.56), (-0.5 + k * 0.5, 0.0, 1.0), ns,
              rot=(D(-90), 0, 0), coll=coll, rough=0.9)
    box(f"{P}news_board", (0.9, 0.06, 1.2), (0, 0.45, 1.6), wood("#6A4A2E"), ns, rot=(D(-8), 0, 0), bevel=0.02,
        coll=coll)
    decal(f"{P}news_poster", f"{P}poster.png", (0.8, 1.1), (0, 0.4, 1.61), ns, rot=(D(-8), 0, 0), coll=coll,
          rough=0.8)
    return root


def TT_crate(name, loc, rot_z, coll, parent=None, s=1.0, stencil=False):
    """Wooden crate with dark corner posts (army crates: olive paint and a white stencil band)."""
    root = PR.root_of(name, loc, rot_z, parent=parent, coll=coll)
    col = "#6A7040" if stencil else "#B08A58"
    box(f"{name}_b", (0.8 * s, 0.6 * s, 0.55 * s), (0, 0, 0.275 * s), wood(col), root, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_c{sx}{sy}", (0.06 * s, 0.06 * s, 0.56 * s), (sx * 0.38 * s, sy * 0.28 * s, 0.28 * s),
                mat(WOOD_D), root, bevel=0, coll=coll)
    if stencil:
        box(f"{name}_band", (0.5 * s, 0.01, 0.08 * s), (0, -0.305 * s, 0.3 * s), mat("#EDE6D6"), root, bevel=0,
            coll=coll)
    return root


# =============================================================================== army camp
def ridge_tent(name, loc, rot_z, coll, w=3.2, d=4.2, h=2.2, wall=0.8):
    """Khaki ridge tent: low walls, two sloping roof panels, front flaps tied open, guy ropes and pegs."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    cv = mat("#B8A878", rough=0.9, noise=0.08)
    cvd = mat("#A09060", rough=0.9, noise=0.08)
    for sx in (-1, 1):
        box(f"{name}_wall{sx}", (0.05, d, wall), (sx * w / 2, 0, wall / 2), cvd, root, bevel=0, coll=coll)
        ang = math.atan2(h - wall, w / 2)
        L = math.hypot(w / 2, h - wall) + 0.2
        box(f"{name}_roof{sx}", (L, d + 0.3, 0.05), (sx * w / 4, 0, (h + wall) / 2), cv, root,
            rot=(0, sx * ang, 0), bevel=0, coll=coll)
    box(f"{name}_back", (w, 0.05, wall), (0, d / 2, wall / 2), cvd, root, bevel=0, coll=coll)
    tri = cone(f"{name}_gable", w / 2 + 0.05, h - wall, (0, d / 2, wall + (h - wall) / 2), cvd, root,
               rot=(0, 0, D(45)), verts=4, coll=coll)
    tri.scale = (1.0, 0.03, 1.0)
    box(f"{name}_dark", (w - 0.4, 0.04, h - 0.3), (0, -d / 2 + 0.3, (h - 0.3) / 2), mat("#2A2620", rough=1.0), root,
        bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_flap{sx}", (0.5, 0.06, h - 0.4), (sx * (w / 2 - 0.2), -d / 2 - 0.05, (h - 0.4) / 2 + 0.1), cv,
            root, rot=(0, 0, D(sx * 25)), bevel=0.02, coll=coll)
    box(f"{name}_ridge", (0.08, d + 0.4, 0.08), (0, 0, h), mat(WOOD_D), root, bevel=0, coll=coll)
    for sy in (-1, 1):
        box(f"{name}_pole{sy}", (0.07, 0.07, h + 0.3), (0, sy * (d / 2 + 0.15), (h + 0.3) / 2), mat(WOOD_D), root,
            bevel=0, coll=coll)
    rope = mat("#D8CCB0", rough=0.9)
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        p0 = (sx * w / 2, sy * d / 3, wall)
        p1 = (sx * (w / 2 + 1.2), sy * d / 3, 0.05)
        PR.tube(f"{name}_rope{k}", p0, p1, 0.012, rope, root, coll, verts=5)
        box(f"{name}_peg{k}", (0.06, 0.06, 0.2), (p1[0], p1[1], 0.06), mat(WOOD_D), root, bevel=0, coll=coll)
    PR.contact_shadow(f"{name}_sh", (w + 1.5, d + 1.0), (0, 0, 0.022), root, coll, strength=0.3)
    return root


def camp(coll):
    """The army camp north-east of the junction: two ridge tents, a camp table with a map and a field telephone,
    stools, ammunition crates, fuel drums, a wash stand, the tent pole with the calendar (CAL_POS)."""
    ridge_tent(f"{P}tent0", (CAMP[0], CAMP[1] + 3.0, 0.0), 0.0, coll)
    ridge_tent(f"{P}tent1", (CAMP[0] + 5.0, CAMP[1] + 1.5, 0.0), D(-12), coll, w=2.8, d=3.6, h=2.0)
    tb = PR.root_of(f"{P}ctable", (CAMP[0] - 3.2, CAMP[1] - 0.5, 0.0), D(6), coll=coll)
    box(f"{P}ctable_top", (1.6, 0.9, 0.06), (0, 0, 0.78), wood("#9A6E40"), tb, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}ctable_l{sx}{sy}", (0.06, 0.06, 0.76), (sx * 0.7, sy * 0.36, 0.38), mat(WOOD_D), tb, bevel=0,
                coll=coll)
    box(f"{P}ctable_map", (1.0, 0.7, 0.01), (0.1, 0, 0.815), mat("#EADCB4", rough=0.9, noise=0.1), tb, bevel=0,
        rot=(0, 0, D(-6)), coll=coll)
    box(f"{P}ctable_phone", (0.3, 0.2, 0.2), (-0.55, 0.15, 0.91), mat("#3A4030", rough=0.5), tb, bevel=0.03, coll=coll)
    box(f"{P}ctable_handset", (0.28, 0.06, 0.06), (-0.55, 0.15, 1.04), mat("#1A1A1E", rough=0.4), tb, bevel=0.02,
        coll=coll)
    for k, (x, y, rz) in enumerate(((CAMP[0] - 1.0, CAMP[1] + 0.3, 10), (CAMP[0] - 0.4, CAMP[1] + 1.0, -20),
                                    (CAMP[0] - 1.2, CAMP[1] + 1.1, 35), (CAMP[0] + 2.6, CAMP[1] - 1.2, 5),
                                    (CAMP[0] + 3.3, CAMP[1] - 0.8, 50))):
        TT_crate(f"{P}acrate{k}", (x, y, 0.0), D(rz), coll, s=0.8 if k % 2 else 0.9, stencil=True)
    for k, (x, y) in enumerate(((CAMP[0] + 6.5, CAMP[1] - 1.5), (CAMP[0] + 7.2, CAMP[1] - 1.2),
                                (CAMP[0] + 6.8, CAMP[1] - 2.2))):
        cylinder(f"{P}fuel{k}", 0.3, 0.9, (x, y, 0.45), mat("#4A5A3A", metal=0.3, rough=0.5), None, verts=14,
                 coll=coll)
    for k, (x, y) in enumerate(((CAMP[0] - 4.2, CAMP[1] - 1.2), (CAMP[0] - 2.3, CAMP[1] - 1.3))):
        st = PR.root_of(f"{P}cstool{k}", (x, y, 0.0), D(25 * k), coll=coll)
        box(f"{P}cstool{k}_s", (0.42, 0.36, 0.05), (0, 0, 0.46), mat("#6A5A3A", rough=0.7), st, bevel=0.01, coll=coll)
        for sx in (-1, 1):
            box(f"{P}cstool{k}_x{sx}", (0.04, 0.04, 0.6), (sx * 0.16, 0, 0.23), mat(WOOD_D), st,
                rot=(D(30 * sx), 0, 0), bevel=0, coll=coll)
    box(f"{P}calpost", (0.14, 0.14, 2.4), (CAL_POS[0], CAL_POS[1] + 0.1, 1.2), wood(WOOD_D), None, bevel=0.02,
        coll=coll)
    PR.contact_shadow(f"{P}camp_sh", (14.0, 8.0), (CAMP[0] + 1.0, CAMP[1] + 1.0, 0.018), None, coll, strength=0.12)


CAL_POS = (21.5, 13.6, 1.55)                 # centre of the calendar on its post (faces south)


# =============================================================================== the truck
def truck(name, loc, rot_z, coll):
    """Open 1930s army truck (fictional, no logo): olive drab, long bonnet with louvres, upright radiator with a
    grille, round headlamps, curved mudguards, running boards, open cab with a bench seat and a windscreen, a
    flat tray with slatted wooden sides, spoked steel wheels. Faces local -Y. Pivots: <name>_body (bounce),
    <name>_wh0..3 (FL, FR, RL, RR; spin about X). Seats: TRUCK_SEATS (local positions on the body)."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    body = empty(f"{name}_body", (0, 0, 0), root, coll)
    od = mat(OLIVE, rough=0.55, noise=0.06)
    odl = mat("#6E7A46", rough=0.55, noise=0.06)
    blk = mat("#1C1C1E", rough=0.6)
    steel = mat("#9AA0A6", metal=0.8, rough=0.3)
    for sx in (-1, 1):
        box(f"{name}_rail{sx}", (0.14, 4.8, 0.18), (sx * 0.5, 0.0, 0.62), blk, body, bevel=0.02, coll=coll)
    box(f"{name}_bonnet", (1.0, 1.35, 0.6), (0, -1.78, 1.06), od, body, bevel=0.08, coll=coll)
    box(f"{name}_bonnet_top", (0.5, 1.37, 0.04), (0, -1.78, 1.37), odl, body, bevel=0, coll=coll)
    for sx in (-1, 1):
        for k in range(5):
            box(f"{name}_louvre{sx}{k}", (0.02, 0.06, 0.3), (sx * 0.505, -2.2 + k * 0.16, 1.06), blk, body, bevel=0,
                coll=coll)
    box(f"{name}_rad", (1.08, 0.14, 0.9), (0, -2.5, 1.06), steel, body, bevel=0.04, coll=coll)
    box(f"{name}_grille", (0.9, 0.06, 0.72), (0, -2.57, 1.04), blk, body, bevel=0, coll=coll)
    for k in range(7):
        box(f"{name}_slat{k}", (0.03, 0.08, 0.72), (-0.36 + k * 0.12, -2.59, 1.04), steel, body, bevel=0, coll=coll)
    cylinder(f"{name}_radcap", 0.06, 0.1, (0, -2.5, 1.56), steel, body, verts=10, coll=coll)
    box(f"{name}_lampbar", (1.5, 0.05, 0.05), (0, -2.55, 1.28), blk, body, bevel=0, coll=coll)
    for sx in (-1, 1):
        cylinder(f"{name}_lamp{sx}", 0.14, 0.18, (sx * 0.66, -2.62, 1.32), steel, body, rot=(D(90), 0, 0), verts=16,
                 coll=coll)
        cylinder(f"{name}_lampg{sx}", 0.11, 0.02, (sx * 0.66, -2.72, 1.32),
                 mat("#FFF4D0", emit="#FFE8B0", emit_strength=0.4), body, rot=(D(90), 0, 0), verts=16, coll=coll)
        g = empty(f"{name}_guard{sx}", (sx * 0.86, -1.65, 0.0), body, coll)           # front mudguard (3 pieces)
        box(f"{name}_guardt{sx}", (0.34, 0.7, 0.05), (0, 0.0, 1.0), od, g, bevel=0.02, coll=coll)
        box(f"{name}_guardf{sx}", (0.34, 0.45, 0.05), (0, -0.52, 0.86), od, g, rot=(D(38), 0, 0), bevel=0.02,
            coll=coll)
        box(f"{name}_guardb{sx}", (0.34, 0.5, 0.05), (0, 0.52, 0.84), od, g, rot=(D(-42), 0, 0), bevel=0.02,
            coll=coll)
        box(f"{name}_step{sx}", (0.32, 1.3, 0.05), (sx * 0.86, -0.4, 0.64), blk, body, bevel=0.01, coll=coll)
        box(f"{name}_cabside{sx}", (0.06, 1.0, 0.5), (sx * 0.86, -0.7, 1.05), od, body, bevel=0.02, coll=coll)
        box(f"{name}_rguard{sx}", (0.36, 1.2, 0.05), (sx * 0.88, 1.4, 1.02), od, body, bevel=0.02, coll=coll)
        box(f"{name}_wpost{sx}", (0.05, 0.05, 0.62), (sx * 0.8, -1.18, 1.62), blk, body, bevel=0, coll=coll)
    box(f"{name}_floor", (1.66, 1.0, 0.06), (0, -0.7, 0.78), blk, body, bevel=0, coll=coll)
    box(f"{name}_dash", (1.6, 0.1, 0.42), (0, -1.15, 1.18), od, body, bevel=0.02, coll=coll)
    box(f"{name}_wtop", (1.66, 0.05, 0.05), (0, -1.18, 1.93), blk, body, bevel=0, coll=coll)
    box(f"{name}_glass", (1.55, 0.02, 0.5), (0, -1.18, 1.66), mat("#BCD8F0", rough=0.05, spec=1.0, alpha=0.35), body,
        bevel=0, coll=coll)
    seat = mat("#5A3A22", rough=0.5)
    box(f"{name}_seat", (1.6, 0.5, 0.2), (0, -0.45, 0.98), seat, body, bevel=0.05, coll=coll)
    box(f"{name}_seatb", (1.6, 0.14, 0.55), (0, -0.16, 1.3), seat, body, bevel=0.05, coll=coll)
    sw = empty(f"{name}_steer", (-0.4, -0.95, 1.45), body, coll)                        # right-hand drive
    sw.rotation_euler = (D(55), 0, 0)
    cylinder(f"{name}_wheelring", 0.2, 0.04, (0, 0, 0), blk, sw, verts=20, coll=coll)
    PR.tube(f"{name}_column", (-0.4, -1.1, 1.0), (-0.4, -0.97, 1.42), 0.025, blk, body, coll, verts=6)
    tray = mat("#8A7048", rough=0.85, noise=0.1, pattern="planks", pscale=0.4)
    box(f"{name}_tray", (1.9, 2.6, 0.08), (0, 1.1, 1.06), tray, body, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        for k, z in enumerate((1.22, 1.42, 1.62)):
            box(f"{name}_side{sx}{k}", (0.05, 2.6, 0.13), (sx * 0.93, 1.1, z), wood("#7A6A44"), body, bevel=0.01,
                coll=coll)
        for k in range(4):
            box(f"{name}_stake{sx}{k}", (0.07, 0.07, 0.65), (sx * 0.95, -0.15 + k * 0.85, 1.38), od, body, bevel=0,
                coll=coll)
    for k, z in enumerate((1.22, 1.42, 1.62)):
        box(f"{name}_tail{k}", (1.9, 0.05, 0.13), (0, 2.4, z), wood("#7A6A44"), body, bevel=0.01, coll=coll)
        box(f"{name}_front{k}", (1.9, 0.05, 0.13), (0, -0.2, z + 0.06), wood("#7A6A44"), body, bevel=0.01, coll=coll)
    for k, (x, y) in enumerate(((-0.88, -1.62), (0.88, -1.62), (-0.88, 1.4), (0.88, 1.4))):
        wh = empty(f"{name}_wh{k}", (x, y, 0.46), root, coll)
        g = empty(f"{name}_whg{k}", (0, 0, 0), wh, coll)
        g.rotation_euler = (0, D(90), 0)
        cylinder(f"{name}_tyre{k}", 0.46, 0.24, (0, 0, 0), mat("#1A1A1C", rough=0.85), g, verts=24, coll=coll)
        cylinder(f"{name}_disc{k}", 0.3, 0.26, (0, 0, 0), od, g, verts=20, coll=coll)
        cylinder(f"{name}_hub{k}", 0.1, 0.32, (0, 0, 0), steel, g, verts=10, coll=coll)
        for j in range(6):
            a = 2 * math.pi * j / 6
            box(f"{name}_sp{k}_{j}", (0.05, 0.3, 0.05), (math.cos(a) * 0.17, math.sin(a) * 0.17, 0.12 if x > 0 else -0.12),
                odl, g, rot=(0, 0, a - math.pi / 2), bevel=0, coll=coll)
    box(f"{name}_axle", (1.7, 0.1, 0.1), (0, 1.4, 0.46), blk, root, bevel=0, coll=coll)
    PR.contact_shadow(f"{name}_sh", (2.4, 5.4), (0, -0.2, 0.024), root, coll, strength=0.4)
    return root


# local positions on <truck>_body: driver (right), passenger (left, the Major stands there), the tray
TRUCK_SEATS = {"driver": (-0.4, -0.45, 0.88), "front": (0.42, -0.45, 0.88), "stand": (0.42, -0.62, 0.81),
               "trayL": (0.5, 1.3, 1.1), "trayR": (-0.5, 1.6, 1.1), "gun": (0.0, 1.9, 1.1)}


def truck_drive(f0, f1, p0, p1, bounce=0.0, seed=1, name=f"{P}truck", ext=30):
    """Drives the truck from p0 to p1 (3-tuples) between f0 and f1, facing its way: wheels turn with the
    distance, the body rocks (bounce = 0 smooth road, 0.06 bumpy track, 0.15 furrows). Goes on `ext` frames past
    f1 when the move ends at the cut (no stop at the cut)."""
    root = bpy.data.objects.get(name)
    body = bpy.data.objects.get(f"{name}_body")
    if root is None:
        return None
    rz = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
    n_cut = getattr(C, "SHOT_N", None)
    if n_cut and f1 >= n_cut - 2 and f1 > f0:
        p1 = tuple(b + (b - a) / (f1 - f0) * ext for a, b in zip(p0, p1))
        f1 = f1 + ext
    key(root, f0, loc=tuple(p0), rot=(0, 0, rz))
    key(root, f1, loc=tuple(p1), rot=(0, 0, rz))
    linear(root)
    dist = math.dist(p0, p1)
    for k in range(4):
        wh = bpy.data.objects.get(f"{name}_wh{k}")
        if wh is not None:
            key(wh, f0, rot=(0, 0, 0))
            key(wh, f1, rot=(dist / 0.46, 0, 0))
            linear(wh)
    if body is not None:
        r = random.Random(seed)
        f = f0
        while f <= f1:
            b = bounce * r.uniform(0.3, 1.0)
            key(body, f, loc=(0, 0, b * 0.8), rot=(r.uniform(-b, b) * 0.9, r.uniform(-b, b) * 1.2, 0))
            f += 3 if bounce > 0.1 else 5
        smooth(body)
    return root


def truck_stuck(f0, f1, loc, rot_z, seed=2, name=f"{P}truck"):
    """The truck stuck in the furrows: in place, wheels spinning fast, the body shaking and tilting."""
    root = bpy.data.objects.get(name)
    body = bpy.data.objects.get(f"{name}_body")
    if root is None:
        return None
    key(root, f0, loc=tuple(loc), rot=(0, 0, rot_z))
    key(root, f1, loc=(loc[0], loc[1], loc[2] - 0.08), rot=(0, 0, rot_z))
    for k in range(4):
        wh = bpy.data.objects.get(f"{name}_wh{k}")
        if wh is not None:
            key(wh, f0, rot=(0, 0, 0))
            key(wh, f1 + 30, rot=(D(60) * (f1 + 30 - f0), 0, 0))
            linear(wh)
    if body is not None:
        r = random.Random(seed)
        f = f0
        while f <= f1 + 30:
            key(body, f, loc=(0, 0, r.uniform(0.0, 0.05)), rot=(D(-4) + r.uniform(-0.03, 0.03), r.uniform(-0.05, 0.05), 0))
            f += 2
    return root


def dirt_spray(prefix, src, f0, f1, back, n=24, seed=3, col="#A85434"):
    """Clods of red soil flying back from a spinning wheel: src = wheel bottom (world), back = (dx, dy) unit
    direction they fly to. Small boxes on arcs, hidden before and after."""
    r = random.Random(seed)
    m = mat(col, rough=0.95)
    for k in range(n):
        fs = f0 + int((f1 - f0) * k / n)
        s = r.uniform(0.05, 0.11)
        c = box(f"{prefix}{k}", (s, s, s * 0.8), tuple(src), m, None, bevel=0, coll=None)
        L = r.uniform(1.2, 2.6)
        p1 = (src[0] + back[0] * L + r.uniform(-0.5, 0.5), src[1] + back[1] * L + r.uniform(-0.5, 0.5), 0.05)
        K.fly(c, fs, fs + 10, tuple(src), p1, arc=r.uniform(0.6, 1.2))
        C.key_visible(c, fs + 11, False)


def dust_puffs(prefix, spots, f0, every=3, seed=4, size=0.11, col="#C89A6A"):
    """Soft dust puffs popping out of the ground one after the other (the shots go into the dirt, never into an
    emu): each puff = 4 small balls that grow, rise a little and vanish. spots = list of (x, y, z)."""
    r = random.Random(seed)
    m = mat(col, rough=1.0, alpha=0.38, emit=col, emit_strength=0.25, name=f"{prefix}_m")
    for k, p in enumerate(spots):
        fs = f0 + k * every + r.randint(0, 1)
        for j in range(4):
            q = (p[0] + r.uniform(-0.15, 0.15), p[1] + r.uniform(-0.15, 0.15), p[2] + 0.05)
            s = sphere(f"{prefix}{k}_{j}", size * r.uniform(0.7, 1.0), q, m, None, segs=8)
            if hasattr(s, "visible_shadow"):
                s.visible_shadow = False
            C.key_visible(s, 0, False)
            C.key_visible(s, max(1, fs), True)
            key(s, fs, loc=q, scale=(0.4, 0.4, 0.4))
            key(s, fs + 7, loc=(q[0] + r.uniform(-0.3, 0.3), q[1] + r.uniform(-0.3, 0.3), q[2] + r.uniform(0.3, 0.6)),
                scale=(1.6, 1.6, 1.4))
            C.key_visible(s, fs + 12, False)


# =============================================================================== machine gun, tank
def machine_gun(name, loc, rot_z, coll=None, parent=None, legs=True):
    """Toy-like light machine gun on a tripod (no hits are ever shown): dark green-grey receiver, fat finned
    barrel shroud, flat drum magazine on top, wooden stock. Faces local -Y. Pivot <name>_swivel (aim / recoil),
    muzzle at local (0, -1.15, 0.78) of the root."""
    root = PR.root_of(name, loc, rot_z, parent=parent, coll=coll)
    gm = mat("#3A4038", rough=0.45, metal=0.4)
    dk = mat("#22262A", rough=0.4, metal=0.5)
    H = 0.78
    if legs:
        for k, a in enumerate((D(90), D(210), D(330))):
            PR.tube(f"{name}_leg{k}", (0, 0, H - 0.05), (math.cos(a) * 0.6, math.sin(a) * 0.6 - 0.1, 0.02), 0.03, gm,
                    root, coll, verts=6)
    sw = empty(f"{name}_swivel", (0, 0, H), root, coll)
    box(f"{name}_recv", (0.14, 0.62, 0.17), (0, 0.05, 0.02), dk, sw, bevel=0.03, coll=coll)
    cylinder(f"{name}_shroud", 0.075, 0.62, (0, -0.55, 0.02), gm, sw, rot=(D(90), 0, 0), verts=14, coll=coll)
    for k in range(5):
        cylinder(f"{name}_fin{k}", 0.085, 0.025, (0, -0.32 - k * 0.11, 0.02), dk, sw, rot=(D(90), 0, 0), verts=14,
                 coll=coll)
    cylinder(f"{name}_muzzle", 0.035, 0.14, (0, -0.92, 0.02), dk, sw, rot=(D(90), 0, 0), verts=10, coll=coll)
    cylinder(f"{name}_drum", 0.17, 0.06, (0, -0.02, 0.15), dk, sw, verts=18, coll=coll)
    cylinder(f"{name}_drumc", 0.05, 0.08, (0, -0.02, 0.17), gm, sw, verts=10, coll=coll)
    box(f"{name}_stock", (0.07, 0.36, 0.13), (0, 0.5, -0.04), wood("#6A4424"), sw, rot=(D(-8), 0, 0), bevel=0.02,
        coll=coll)
    box(f"{name}_grip", (0.05, 0.06, 0.16), (0, 0.25, -0.1), wood("#6A4424"), sw, rot=(D(15), 0, 0), bevel=0.01,
        coll=coll)
    return root


def toy_tank(name, loc, rot_z, coll=None, s=1.0):
    """A toy-like little tank (thought bubble): green hull, chunky tracks with wheels, round turret, short
    barrel with a cork. Faces local -Y. Pivot <name>_turret."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    g = mat("#6A8A4A", rough=0.45)
    gd = mat("#4A6A34", rough=0.5)
    blk = mat("#2A2A2E", rough=0.7)
    box(f"{name}_hull", (1.1 * s, 1.6 * s, 0.4 * s), (0, 0, 0.45 * s), g, root, bevel=0.1 * s, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_track{sx}", (0.3 * s, 1.8 * s, 0.38 * s), (sx * 0.65 * s, 0, 0.22 * s), blk, root,
            bevel=0.14 * s, coll=coll)
        for k in range(4):
            cylinder(f"{name}_rw{sx}{k}", 0.11 * s, 0.32 * s, (sx * 0.65 * s, (-0.6 + k * 0.4) * s, 0.2 * s),
                     mat("#8A8A90", metal=0.5), root, rot=(0, D(90), 0), verts=12, coll=coll)
    tur = empty(f"{name}_turret", (0, 0.1 * s, 0.65 * s), root, coll)
    cylinder(f"{name}_tur", 0.38 * s, 0.32 * s, (0, 0, 0.12 * s), gd, tur, verts=20, coll=coll)
    cylinder(f"{name}_hatch", 0.18 * s, 0.06 * s, (0, 0.08 * s, 0.3 * s), g, tur, verts=14, coll=coll)
    cylinder(f"{name}_gun", 0.07 * s, 0.75 * s, (0, -0.65 * s, 0.14 * s), gd, tur, rot=(D(90), 0, 0), verts=12,
             coll=coll)
    cylinder(f"{name}_cork", 0.06 * s, 0.08 * s, (0, -1.04 * s, 0.14 * s), mat("#C8A070"), tur, rot=(D(90), 0, 0),
             verts=10, coll=coll)
    return root


# =============================================================================== the office (capital)
def office(coll):
    """Government office in the capital (LOC_office, x = 320): light blue-grey walls, warm floorboards, a
    ceiling, the big wall map of Australia, a desk with a telegraph key, papers, a lamp and a telephone, a filing
    cabinet, a bookshelf, a window with blue sky, a ceiling fan. The south wall (camera side) is open."""
    ox, oy, _ = OFFICE
    W, Dp, H = 9.0, 8.0, 4.0
    wall = mat("#C8D4E0", rough=0.85, noise=0.05)
    box(f"{P}of_floor", (W, Dp, 0.1), (ox, oy, -0.05 + 0.01), mat("#B07A48", rough=0.6, pattern="floors", pscale=1.0),
        None, bevel=0, coll=coll)
    box(f"{P}of_ceil", (W + 0.4, Dp + 0.4, 0.12), (ox, oy, H + 0.06), mat("#D8DCE2", rough=0.9), None, bevel=0,
        coll=coll)
    box(f"{P}of_back", (W, 0.2, H), (ox, oy + Dp / 2, H / 2), wall, None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{P}of_side{sx}", (0.2, Dp, H), (ox + sx * W / 2, oy, H / 2), wall, None, bevel=0, coll=coll)
    box(f"{P}of_skirt", (W, 0.06, 0.18), (ox, oy + Dp / 2 - 0.12, 0.09), mat("#6A4A2E"), None, bevel=0, coll=coll)
    box(f"{P}of_mapf", (3.3, 0.08, 2.5), (ox - 1.2, oy + Dp / 2 - 0.13, 2.25), wood("#6A4A2E"), None, bevel=0.03,
        coll=coll)
    decal(f"{P}of_map", f"{P}map.png", (3.2, 2.4), (ox - 1.2, oy + Dp / 2 - 0.2, 2.25), coll=coll, rough=0.8)
    win = mat("#9ACFF4", emit="#BFE4FF", emit_strength=1.2)
    box(f"{P}of_win", (0.06, 2.0, 1.8), (ox - W / 2 + 0.12, oy + 0.5, 2.2), win, None, bevel=0, coll=coll)
    box(f"{P}of_winf", (0.08, 2.2, 2.0), (ox - W / 2 + 0.1, oy + 0.5, 2.2), mat("#F2ECDC"), None, bevel=0.03, coll=coll)
    for k in range(7):                                               # blinds
        box(f"{P}of_blind{k}", (0.03, 2.0, 0.05), (ox - W / 2 + 0.17, oy + 0.5, 1.45 + k * 0.25),
            mat("#E8DCC0"), None, bevel=0, coll=coll)
    dk = PR.root_of(f"{P}of_desk", (ox + 1.6, oy + 1.2, 0.0), D(-8), coll=coll)
    box(f"{dk.name}_top", (2.2, 1.0, 0.08), (0, 0, 0.82), wood("#7A4A2A"), dk, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        box(f"{dk.name}_ped{sx}", (0.55, 0.9, 0.78), (sx * 0.78, 0, 0.39), wood("#6A3E22"), dk, bevel=0.02, coll=coll)
    box(f"{dk.name}_blotter", (0.8, 0.5, 0.01), (0.1, -0.05, 0.865), mat("#2E5A3A", rough=0.8), dk, bevel=0, coll=coll)
    tk = empty(f"{P}of_key", (-0.6, -0.2, 0.86), dk, coll)          # telegraph key
    box(f"{tk.name}_base", (0.3, 0.18, 0.04), (0, 0, 0.02), wood("#4A2A16"), tk, bevel=0.01, coll=coll)
    lever = empty(f"{P}of_lever", (0, 0.06, 0.07), tk, coll)
    box(f"{lever.name}_arm", (0.03, 0.2, 0.02), (0, -0.08, 0.0), mat("#C8A050", metal=0.8), lever, bevel=0, coll=coll)
    cylinder(f"{lever.name}_knob", 0.035, 0.03, (0, -0.17, 0.02), mat("#1A1A1E"), lever, verts=12, coll=coll)
    for k in range(3):
        box(f"{P}of_paper{k}", (0.3, 0.4, 0.004), (0.55 + k * 0.05, 0.15, 0.866 + k * 0.004), mat("#F4F0E6"), dk,
            rot=(0, 0, D(10 * k)), bevel=0, coll=coll)
    cylinder(f"{P}of_lampb", 0.1, 0.04, (0.85, 0.3, 0.88), mat("#C8A050", metal=0.8), dk, verts=12, coll=coll)
    box(f"{P}of_lampst", (0.03, 0.03, 0.35), (0.85, 0.3, 1.05), mat("#C8A050", metal=0.8), dk, bevel=0, coll=coll)
    cylinder(f"{P}of_lamps", 0.16, 0.12, (0.85, 0.25, 1.24), mat("#2E7A4A", rough=0.3), dk, rot=(D(-20), 0, 0), verts=12,
             coll=coll)
    cylinder(f"{P}of_phoneb", 0.08, 0.04, (-0.25, 0.3, 0.88), mat("#1A1A1E"), dk, verts=12, coll=coll)
    cylinder(f"{P}of_phones", 0.025, 0.3, (-0.25, 0.3, 1.04), mat("#1A1A1E"), dk, verts=8, coll=coll)
    cone(f"{P}of_phonem", 0.06, 0.08, (-0.25, 0.27, 1.22), mat("#1A1A1E"), dk, rot=(D(-70), 0, 0), verts=10, coll=coll)
    ch = PR.root_of(f"{P}of_chair", (ox + 1.7, oy + 2.1, 0.0), D(-8), coll=coll)
    box(f"{ch.name}_s", (0.6, 0.55, 0.08), (0, 0, 0.5), mat("#6A2A22", rough=0.5), ch, bevel=0.03, coll=coll)
    box(f"{ch.name}_b", (0.6, 0.08, 0.7), (0, 0.28, 0.9), mat("#6A2A22", rough=0.5), ch, bevel=0.03, coll=coll)
    box(f"{ch.name}_post", (0.06, 0.06, 0.46), (0, 0, 0.24), mat("#2A2A2E"), ch, bevel=0, coll=coll)
    fc = PR.root_of(f"{P}of_cab", (ox + 3.8, oy + 3.4, 0.0), 0.0, coll=coll)
    box(f"{fc.name}_b", (0.8, 0.7, 1.5), (0, 0, 0.75), mat("#6A7A6A", metal=0.3, rough=0.5), fc, bevel=0.03, coll=coll)
    for k in range(3):
        box(f"{fc.name}_d{k}", (0.7, 0.04, 0.4), (0, -0.36, 0.3 + k * 0.48), mat("#7A8A7A", metal=0.3), fc, bevel=0.02,
            coll=coll)
        box(f"{fc.name}_h{k}", (0.2, 0.04, 0.04), (0, -0.39, 0.42 + k * 0.48), mat("#C8A050", metal=0.8), fc, bevel=0,
            coll=coll)
    PR.bookshelf(f"{P}of_shelf", (ox + 2.4, oy + Dp / 2 - 0.4, 0.0), 0.0, w=1.6, h=1.8, coll=coll)
    PR.plant_pot(f"{P}of_plant", (ox - 3.8, oy + 3.2, 0.0), s=1.2, coll=coll, seed=3)
    fan = empty(f"{P}of_fan", (ox, oy, H - 0.5), coll=coll)
    cylinder(f"{P}of_fanrod", 0.03, 0.5, (0, 0, 0.25), mat("#C8A050", metal=0.8), fan, verts=8, coll=coll)
    hubf = empty(f"{P}of_fanhub", (0, 0, 0), fan, coll)
    cylinder(f"{P}of_fanm", 0.14, 0.14, (0, 0, 0), mat("#C8A050", metal=0.8), hubf, verts=14, coll=coll)
    for k in range(4):
        box(f"{P}of_fanb{k}", (0.9, 0.16, 0.02), (math.cos(k * math.pi / 2) * 0.55, math.sin(k * math.pi / 2) * 0.55, 0.0),
            wood("#6A4424"), hubf, rot=(0, 0, k * math.pi / 2), bevel=0, coll=coll)
    key(hubf, 1, rot=(0, 0, 0))
    key(hubf, 60, rot=(0, 0, D(360)))
    linear(hubf)
    PR.cyclic(hubf)
    C.area(f"{P}of_light", (ox, oy, H - 0.2), (0, 0, 0), 500, "#FFF0DA", size=4.0)
    C.point(f"{P}of_lampl", (ox + 2.4, oy + 1.4, 1.4), 60, "#FFD890", radius=0.2)


# =============================================================================== far away
def countryside(coll):
    """Low red-olive hills in a ring, far wheat and fallow paddocks, far farms with their windmills."""
    r = random.Random(61)
    for k in range(20):
        a = D(k * 18 + r.uniform(-6, 6))
        rad = r.uniform(320, 650)
        PR.mountain(f"{P}hill{k}", (math.cos(a) * rad, math.sin(a) * rad, 0.0), r.uniform(150, 240),
                    r.uniform(18, 40), r.choice(["#9A7A50", "#8A8A58", "#A8805A", "#7E8A56"]), coll, seed=k)
    cols = ["#E2B84A", "#D8A848", "#C89A50", "#B85E3A", "#C8B070", "#D8B860"]
    for k in range(46):                                              # far paddocks (flat patches)
        a = r.uniform(0, 6.28)
        d = r.uniform(80, 300)
        x, y = math.cos(a) * d, math.sin(a) * d
        if -70 < x < 70 and -75 < y < 50:
            continue
        box(f"{P}ff{k}", (r.uniform(30, 70), r.uniform(25, 55), 0.05), (x, y, 0.03 + 0.003 * (k % 7)),
            mat(r.choice(cols), rough=0.95, noise=0.15, pattern="planks", pscale=r.uniform(3.0, 6.0)), None, bevel=0,
            rot=(0, 0, r.uniform(-0.3, 0.3)), coll=coll)
    for k, (x, y) in enumerate(((-120.0, 90.0), (140.0, 60.0), (90.0, -150.0), (-150.0, -110.0), (40.0, 180.0))):
        PR.far_house(f"{P}farf{k}", (x, y, 0.0), r.uniform(0, 6.28), coll, seed=300 + k)
        m = empty(f"{P}farmill{k}", (x + 12.0, y + 4.0, 0.0), coll=coll)
        for j, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            PR.tube(f"{P}farmill{k}_l{j}", (sx * 1.4, sy * 1.4, 0.0), (sx * 0.4, sy * 0.4, 10.0), 0.08,
                    mat("#7A8086", metal=0.5), m, coll, verts=4)
        cylinder(f"{P}farmill{k}_w", 1.8, 0.1, (0, -0.5, 10.4), mat("#D8DCE0", metal=0.4), m, rot=(D(90), 0, 0),
                 verts=18, coll=coll)


def sky_bits(coll):
    K.clouds(coll, center=(0, 0), seed=7, n=24, rmin=220, rmax=520, zmin=70, zmax=140)
    PR.bird_flock(f"{P}birds", (-40.0, 60.0, 30.0), coll, n=6, seed=4, f_end=600)
    PR.bird_flock(f"{P}birds2", (70.0, 90.0, 42.0), coll, n=5, seed=9, f_end=600)


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (called by build_world.py --world emu_war)."""
    sc = bpy.context.scene
    K.sky(sc)
    coll = coll or C.collection("LOC_emu")
    ground(coll)
    fields(coll)
    fences(coll)
    trees(coll)
    farm(coll)
    store(coll)
    camp(coll)
    truck(f"{P}truck", TRUCK_PARK, 0.0, coll)
    countryside(coll)
    sky_bits(coll)
    oc = C.collection("LOC_office")
    office(oc)
    mood("day")
    K.only("LOC_emu")
    print("EMU WAR 1932:", len(bpy.data.objects), "objects")
    return coll
