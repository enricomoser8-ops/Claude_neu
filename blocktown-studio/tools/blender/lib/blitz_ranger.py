"""BLITZ / RANGER: a ranger district of Shenandoah National Park on the Blue Ridge (Virginia), 1942-1977. World of
videos/04-blitz ("Siebenmal vom Blitz getroffen", ranger Roy Sullivan).

Layout (x = east, y = north; 1 unit = 1 m; ground top at z = 0 north of EDGE_Y, characters stand at GZ):
- The mountain road (Skyline Drive) runs east-west at y = ROAD_Y (7 m wide, double yellow line); south of it the
  ridge falls away at EDGE_Y into the Shenandoah valley (VALLEY_D m lower: wooded slope, fields, a river, far
  blue ridges). Stone guard posts along the edge; the OVERLOOK bay (stone wall, panorama board, coin binocular
  viewer, benches, parked cars) at x = -30.
- North of the road: the forest (mixed pines and round broadleaf trees, merged into a few big meshes per 80 m
  cell; trees near the sets are single objects listed in NEAR_TREES so the shots can hide them: hide_blockers()).
- The park entrance sign "SHENANDOAH NATIONAL PARK" (PARK_SIGN), the dirt TRAIL (x = TRAIL_X) up to the
  lookout clearing with the wooden fire LOOKOUT tower (landmark, TOWER, cabin floor at CABIN_Z, no lightning rod)
  and Roy's rock HOOK_SPOT.
- The RANGER STATION (log cabin, green roof, radio mast, the sign "RANGER STATION" on log posts at
  STATION_SIGN, gravel lot, the green park truck "rs_truck" at TRUCK_PARK). Pivots: rs_truck_body (bounce),
  rs_truck_wh0..3 (wheels, spin about X); TRUCK_SEATS (local positions on the body); truck_drive() animates it.
- ROY'S HOUSE (small white clapboard house, picket fence, flower beds, vegetable rows, the washing line LINE with
  laundry, a dog, the mailbox).
- The fishing POND (lily pads, reeds, a dock, a rowboat), Roy's spot FISH_SPOT on the north shore.
- LOC_station (x = 340): inside the ranger station (desk, radio, park map, rainy window, stove, coat rack).
- LOC_museum (x = 400): the museum (glass case with two ranger hats, one with a burn hole, plaque, the big
  record book on a lectern, poster, pictures, rope barrier, bench).
Storm effects (bolt, flash, sky_flash, strike, storm_cloud, rain, soot_puff, flame) live here too.
Moods: mood("day") (bright summer day, blue haze, the default), "storm", "station", "museum".
No flags anywhere, no logos: the signs are carved wood, the record book is a generic red book.

    blender -b --factory-startup -P tools/blender/build_world.py -- --world blitz_ranger --out assets/blender/blitz_ranger.blend
"""
import math
import random

import bpy

from . import core as C
from . import fx as FX
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, key, linear, smooth, key_visible, _link
from .rig import frustum, bumpy
from .tex import decal, image_mat

D = math.radians
P = "rs_"                                   # prefix of every object and texture of this world
GZ = 0.02                                   # where feet stand (just above the ground decals)
ROAD_Y = 0.0                                # mountain road (east-west), 7 m wide
ROAD_W = 7.0
EDGE_Y = -11.0                              # the ridge edge: the valley slope starts here
VALLEY_D = 70.0                             # depth of the valley floor below the road
TRAIL_X = 6.0                               # dirt trail north to the lookout (fly-in corridor)
TOWER = (6.0, 82.0, 0.0)                    # fire lookout tower (landmark)
TOWER_H = 10.0                              # height of the cabin floor
CABIN_Z = TOWER_H + 0.16                    # where feet stand in the cabin
CABIN_H = 2.9                               # cabin height (floor to ceiling): a ranger with his hat fits
TOWER_TOP = (6.0, 82.0, TOWER_H + 0.14 + CABIN_H + 1.33)   # tip of the roof (where the bolt hits)
CLEARING = (6.0, 77.0)                      # lookout clearing centre (radius 19)
HOOK_ROCK = (4.4, 69.5, 0.0)                # big flat rock in the clearing (opening shots)
HOOK_SPOT = (4.4, 69.5, 0.62)               # Roy stands on it
PARK_SIGN = (-8.0, 7.2, 0.0)                # entrance sign (faces south)
OVERLOOK = (-30.0, -6.8, 0.0)               # centre of the overlook bay
OV_WALL_Y = -10.3                           # stone wall of the overlook
STATION = (30.0, 21.0, 0.0)                 # ranger station (log cabin, front faces south at y = 17.5)
STATION_FRONT_Y = 17.5
STATION_SIGN = (21.0, 10.6, 0.0)            # "RANGER STATION" sign (faces south)
TRUCK_PARK = (38.5, 11.0, 0.0)              # the park truck, front to the south
HOUSE = (-62.0, 25.0, 0.0)                  # Roy's house (front faces south at y = 21.5)
FENCE_Y = 11.2                              # picket fence along the front of the yard
LINE = ((-68.5, 15.5), (-57.0, 15.5))       # washing line between two T-posts
MAILBOX = (-54.6, 9.6, 0.0)
POND = (70.0, 52.0, 0.0)                    # pond centre, semi-axes POND_R
POND_R = (11.0, 7.5)
FISH_SPOT = (66.0, 60.6, 0.0)               # Roy fishes from the north shore, facing south over the water
STATION_IN = (340.0, 0.0, 0.0)              # interior of the station (LOC_station)
MUSEUM = (400.0, 0.0, 0.0)                  # museum hall (LOC_museum)
CASE = (400.0, 1.6, 0.0)                    # glass case with the two hats
LECTERN = (396.0, 3.4, 0.0)                 # the record book

MOODS = {
    # bright summer day on the Blue Ridge: deep blue zenith, pale blue horizon, blue haze over the far ridges
    "day": dict(ground="#4E6A44", horizon="#DCE8F4", zenith="#2C74D8", strength=1.05, sun=3.4, sun_col="#FFF2DC",
                sun_rot=(50, -22), fill=0.8, fill_col="#A8C4FF", haze=(110.0, 900.0, 0.32, "#C4D6EC"),
                clouds=("#FFFFFF", 0.45)),
    # thunderstorm: slate sky, cool low sun, strong blue fill so the faces stay readable, dark clouds
    "storm": dict(ground="#3E4A3E", horizon="#8C9AB2", zenith="#34425E", strength=0.95, sun=1.9, sun_col="#D8E2FF",
                  sun_rot=(42, -22), fill=1.25, fill_col="#A8BCF0", haze=(70.0, 650.0, 0.38, "#8A98B0"),
                  clouds=("#5E687C", 0.18)),
    # inside the ranger station during the storm (no sun through the open side, lamp light)
    "station": dict(ground="#3E4A3E", horizon="#8C9AB2", zenith="#34425E", strength=0.8, sun=1.2,
                    sun_col="#D8E2FF", sun_rot=(30, -20), fill=0.9, fill_col="#A8BCF0",
                    haze=(140.0, 900.0, 0.2, "#8A98B0"), clouds=("#5E687C", 0.18)),
    # the museum hall: soft daylight, warm lamps
    "museum": dict(ground="#4E6A44", horizon="#DCE8F4", zenith="#2C74D8", strength=0.9, sun=2.0, sun_col="#FFEAD0",
                   sun_rot=(35, -20), fill=0.8, fill_col="#B8CCFF", haze=(140.0, 1000.0, 0.2, "#C4D6EC"),
                   clouds=("#FFFFFF", 0.45)),
}

PINES = ["#2E6E3C", "#2A6238", "#367A42", "#3E7E40"]
LEAVES = ["#4E9A3E", "#5EA844", "#468A38", "#6AAE4A"]
TRUNK = "#6A4A30"
WOOD = "#8A6038"
WOOD_D = "#5E3E22"
LOG = "#8A5A34"
STONE = "#A8A49A"
PARK_GREEN = "#3E6A44"


def one_sided(ob):
    """A text decal (sign, poster, map, plaque, book cover) readable from its front only: its material culls back
    faces, so a camera behind it never sees the text mirrored (a double-sided sign has one decal per side, each
    seen from its own side only), and check_shots knows the back is invisible (no false MIRROR)."""
    for sl in ob.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return ob


def mood(name="day"):
    """Sets the sky, sun and haze (kit.mood)."""
    K.mood(MOODS, name)


def wood(col=WOOD, rough=0.85, pscale=0.5):
    return mat(col, rough=rough, noise=0.12, pattern="planks", pscale=pscale)


def stone(col=STONE, pscale=1.2):
    return mat(col, rough=0.9, noise=0.15, pattern="bricks", pscale=pscale, mortar="#6E6A62")


def logs(col=LOG):
    """Log-cabin wall: big horizontal logs (siding pattern, coarse)."""
    return mat(col, rough=0.8, noise=0.12, pattern="siding", pscale=0.32)


# =============================================================================== merged geometry
class Geo:
    """A mesh under construction (plain vertex / face lists): many small shapes merged into ONE object (forests,
    reeds, far trees): thousands of trees stay a few dozen objects."""

    def __init__(self):
        self.v, self.f = [], []

    def cone(self, x, y, z0, r, h, n=8, a0=0.0):
        k = len(self.v)
        for i in range(n):
            a = a0 + 2 * math.pi * i / n
            self.v.append((x + r * math.cos(a), y + r * math.sin(a), z0))
        self.v.append((x, y, z0 + h))
        for i in range(n):
            self.f.append((k + i, k + (i + 1) % n, k + n))
        self.f.append(tuple(k + i for i in reversed(range(n))))

    def prism(self, x, y, z0, r, h, n=6, r_top=None):
        k = len(self.v)
        rt = r if r_top is None else r_top
        for i in range(n):
            a = 2 * math.pi * i / n
            self.v.append((x + r * math.cos(a), y + r * math.sin(a), z0))
        for i in range(n):
            a = 2 * math.pi * i / n
            self.v.append((x + rt * math.cos(a), y + rt * math.sin(a), z0 + h))
        for i in range(n):
            j = (i + 1) % n
            self.f.append((k + i, k + j, k + n + j, k + n + i))
        self.f.append(tuple(k + n + i for i in range(n)))

    def blob(self, x, y, z, rx, ry, rz, nu=8, nv=5, rnd=None, lump=0.12):
        k = len(self.v)
        self.v.append((x, y, z + rz))
        for j in range(1, nv):
            ph = math.pi * j / nv
            for i in range(nu):
                a = 2 * math.pi * i / nu + (0.3 if j % 2 else 0.0)
                q = 1.0 + (rnd.uniform(-lump, lump) if rnd else 0.0)
                self.v.append((x + rx * q * math.sin(ph) * math.cos(a), y + ry * q * math.sin(ph) * math.sin(a),
                               z + rz * math.cos(ph)))
        self.v.append((x, y, z - rz))
        bot = len(self.v) - 1
        for i in range(nu):
            self.f.append((k, k + 1 + i, k + 1 + (i + 1) % nu))
        for j in range(nv - 2):
            r0, r1 = k + 1 + j * nu, k + 1 + (j + 1) * nu
            for i in range(nu):
                i2 = (i + 1) % nu
                self.f.append((r0 + i, r1 + i, r1 + i2, r0 + i2))
        rl = k + 1 + (nv - 2) * nu
        for i in range(nu):
            self.f.append((bot, rl + (i + 1) % nu, rl + i))

    def quad(self, a, b, c, d):
        k = len(self.v)
        self.v += [a, b, c, d]
        self.f.append((k, k + 1, k + 2, k + 3))

    def obj(self, name, m, coll, shadow=True):
        if not self.v:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.update()
        ob = bpy.data.objects.new(name, me)
        me.materials.append(m)
        _link(ob, coll)
        if not shadow and hasattr(ob, "visible_shadow"):
            ob.visible_shadow = False
        return ob


def tree_geo(g_by, x, y, z, s, r, kind):
    """One tree into the merged geometry dict g_by (material key -> Geo): kind 'pine' (trunk + 3 tiers of
    8-sided cones) or 'leaf' (trunk + 2-3 lumpy balls)."""
    if kind == "pine":
        g_by["trunk"].prism(x, y, z - 0.3, 0.22 * s, 2.0 * s, n=5, r_top=0.14 * s)
        g = g_by[f"pine{r.randrange(len(PINES))}"]
        for t in range(3):
            g.cone(x, y, z + (1.5 + t * 1.6) * s, (2.0 - t * 0.5) * s, 2.6 * s, n=8, a0=r.uniform(0, 1))
    else:
        g_by["trunk"].prism(x, y, z - 0.3, 0.26 * s, 3.2 * s, n=5, r_top=0.16 * s)
        g = g_by[f"leaf{r.randrange(len(LEAVES))}"]
        g.blob(x, y, z + 4.4 * s, 2.3 * s, 2.3 * s, 1.9 * s, rnd=r)
        for k in range(r.randint(1, 2)):
            a = r.uniform(0, 6.28)
            g.blob(x + math.cos(a) * 1.3 * s, y + math.sin(a) * 1.3 * s, z + (3.6 + k * 1.3) * s, 1.5 * s, 1.5 * s,
                   1.2 * s, nu=7, nv=4, rnd=r)


def geo_set():
    d = {"trunk": Geo()}
    for k in range(len(PINES)):
        d[f"pine{k}"] = Geo()
    for k in range(len(LEAVES)):
        d[f"leaf{k}"] = Geo()
    return d


def geo_flush(prefix, d, coll):
    mats = {"trunk": mat(TRUNK, rough=0.9, noise=0.15)}
    for k, c in enumerate(PINES):
        mats[f"pine{k}"] = mat(c, rough=0.85, noise=0.12)
    for k, c in enumerate(LEAVES):
        mats[f"leaf{k}"] = mat(c, rough=0.85, noise=0.15)
    for nm, g in d.items():
        g.obj(f"{prefix}_{nm}", mats[nm], coll)


# =============================================================================== terrain
def river_y(x):
    return -262.0 + 38.0 * math.sin(x / 150.0) + 12.0 * math.sin(x / 47.0)


def valley_z(x, y):
    """Height of the ground south of the ridge edge (0 at EDGE_Y, down to -VALLEY_D on the valley floor), with
    a gentle roll that fades out near the river (flat fields there)."""
    if y >= EDGE_Y:
        return 0.0
    t = min(1.0, (EDGE_Y - y) / 115.0)
    s = t * t * (3 - 2 * t)
    flat = min(1.0, max(0.0, (abs(y - river_y(x)) - 60.0) / 80.0))
    roll = (math.sin(x * 0.031) + math.sin(x * 0.013 + y * 0.021) + math.cos(y * 0.027 - x * 0.007)) * 1.6
    return -VALLEY_D * s + roll * s * flat


def free_zone(x, y):
    """True where the merged forest must leave room (road, trail, clearings, sets, pond, valley edge)."""
    if y < EDGE_Y:
        return y > -40.0 or (-75.0 < x < 15.0 and y > -60.0)
    if abs(y - ROAD_Y) < 9.0:
        return True
    if abs(x - TRAIL_X) < 7.0 and y < 66.0:
        return True
    if math.hypot(x - CLEARING[0], y - CLEARING[1]) < 20.0:
        return True
    if 12.0 < x < 50.0 and y < 34.0:
        return True
    if -82.0 < x < -42.0 and y < 39.0:
        return True
    if ((x - POND[0]) / POND_R[0]) ** 2 + ((y - POND[1]) / POND_R[1]) ** 2 < 2.9:
        return True
    if math.hypot(x - PARK_SIGN[0], y - PARK_SIGN[1]) < 9.0:
        return True
    return False


def terrain(coll):
    """North: flat land (forest floor colour) with decals near the sets; south: the valley mesh (slope, floor)
    and the winding river with fields along it."""
    box(f"{P}land", (2800.0, 1400.0 - EDGE_Y, 0.4), (0.0, (1400.0 + EDGE_Y) / 2, -0.2),
        mat("#4A8238", rough=0.95, noise=0.14), None, bevel=0, coll=coll)
    xs = [-1400.0 + 70.0 * i for i in range(41)]
    ys = sorted([-1400.0, -1000.0, -700.0, -520.0, -420.0, -340.0, -300.0, -280.0, -262.0, -244.0, -220.0,
                 -190.0, -160.0, -135.0, -115.0, -98.0, -84.0, -72.0, -61.0, -51.0, -42.0, -34.0, -27.0, -21.0,
                 -16.0, EDGE_Y])
    g = Geo()
    for y in ys:
        for x in xs:
            g.v.append((x, y, valley_z(x, y) - (0.15 if y == EDGE_Y else 0.0)))
    nx = len(xs)
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            a = j * nx + i
            g.f.append((a, a + 1, a + 1 + nx, a + nx))
    g.obj(f"{P}valley", mat("#4E8A3E", rough=0.95, noise=0.18), coll)
    rv = Geo()                                                       # the river: a ribbon on the valley floor
    for i in range(121):
        x = -600.0 + i * 10.0
        y = river_y(x)
        z = -VALLEY_D + 0.35
        rv.v += [(x, y - 7.0, z), (x, y + 7.0, z)]
    for i in range(120):
        a = 2 * i
        rv.f.append((a, a + 2, a + 3, a + 1))
    rv.obj(f"{P}river", mat("#5A8CC8", rough=0.08, spec=0.9), coll)
    r = random.Random(13)
    cols = ["#9AB85A", "#C8B860", "#7AA848", "#B8A060", "#8AB050"]
    for k in range(34):                                              # fields along the river
        x = r.uniform(-420, 420)
        y = river_y(x) + r.choice((-1, 1)) * r.uniform(20, 52)
        box(f"{P}field{k}", (r.uniform(26, 48), r.uniform(18, 30), 0.3), (x, y, -VALLEY_D + 0.12 + 0.01 * (k % 5)),
            mat(r.choice(cols), rough=0.95, noise=0.12, pattern="planks", pscale=r.uniform(3.0, 5.0)), None,
            rot=(0, 0, r.uniform(-0.25, 0.25)), bevel=0, coll=coll)
    for k in range(7):                                               # a few farms in the valley
        x = -360.0 + k * 115.0 + r.uniform(-20, 20)
        y = river_y(x) + r.choice((-1, 1)) * r.uniform(60, 80)
        PR.far_house(f"{P}farm{k}", (x, y, valley_z(x, y) - 0.5), r.uniform(0, 6.28), coll, seed=200 + k)
    # ground decals near the sets: meadow in the clearing and the yard, forest floor around, gravel lots
    for k, (cx, cy, png, sz) in enumerate(((6.0, 74.0, "meadow", 12.2), (6.0, 86.0, "meadow", 12.2),
                                           (-6.0, 78.0, "meadow", 12.2), (18.0, 78.0, "meadow", 12.2),
                                           (6.0, 62.0, "forest", 12.2), (-62.0, 15.0, "meadow", 12.2),
                                           (-50.0, 15.0, "meadow", 12.2), (-74.0, 15.0, "meadow", 12.2),
                                           (30.0, 11.0, "gravel", 12.2), (42.0, 11.0, "gravel", 12.2),
                                           (18.0, 11.0, "gravel", 12.2), (-30.0, -6.6, "gravel", 12.2),
                                           (-18.0, -6.6, "gravel", 12.2), (-42.0, -6.6, "gravel", 12.2),
                                           (70.0, 63.0, "meadow", 12.2), (58.0, 50.0, "forest", 12.2),
                                           (82.0, 50.0, "forest", 12.2), (70.0, 41.0, "forest", 12.2),
                                           (-8.0, 12.0, "meadow", 12.2), (4.0, 12.0, "forest", 12.2))):
        # overlapping neighbours sit >= 3 mm apart (levels from a colouring of the overlaps: no z-fighting strips)
        lv = (0, 1, 2, 2, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1)[k]
        decal(f"{P}gd{k}", f"{P}{png}.png", (sz, sz), (cx, cy, (0.003, 0.0063, 0.0096)[lv]),
              rot=(D(-90), 0, D(90 * (k % 4))), coll=coll, rough=0.92)
    for k in range(6):                                               # the trail up to the clearing
        decal(f"{P}trail{k}", f"{P}trail.png", (2.4, 10.0), (TRAIL_X + 0.4 * math.sin(k), 9.0 + k * 10.0,
                                                             0.0125 + 0.0025 * (k % 2)),   # overlapping ends apart
              rot=(D(-90), 0, D(4 * math.sin(k * 1.3))), coll=coll, rough=0.9)


# =============================================================================== forest
def forest(coll):
    """The forest north of the road and in the valley, merged per 80 m cell (pines and broadleaf trees)."""
    r = random.Random(17)
    cells = {}
    step = 5.6
    y = 9.0
    while y < 300.0:
        x = -260.0
        while x < 260.0:
            px, py = x + r.uniform(-2.2, 2.2), y + r.uniform(-2.2, 2.2)
            if not free_zone(px, py):
                ck = ("n", int((px + 400) // 80), int(py // 80))
                d = cells.setdefault(ck, geo_set())
                s = r.uniform(0.85, 1.35) * (1.0 + max(0.0, py - 120) / 400.0)
                tree_geo(d, px, py, 0.0, s, r, "pine" if r.random() < 0.55 else "leaf")
            x += step
        y += step
    y = -40.0
    while y > -440.0:
        step = 6.5 if y > -130 else 10.0
        x = -340.0
        while x < 340.0:
            px, py = x + r.uniform(-2.5, 2.5), y + r.uniform(-2.5, 2.5)
            if not free_zone(px, py) and abs(py - river_y(px)) > 62.0:
                ck = ("v", int((px + 400) // 90), int(-py // 90))
                d = cells.setdefault(ck, geo_set())
                s = r.uniform(1.0, 1.5) * (1.0 + (-py - 40) / 300.0)
                tree_geo(d, px, py, valley_z(px, py), s, r, "pine" if r.random() < 0.4 else "leaf")
            x += step
        y -= step
    for ck in sorted(cells):
        geo_flush(f"{P}fo_{ck[0]}{ck[1]}_{ck[2]}", cells[ck], coll)


def _near_spots():
    """Single (hideable) trees around the sets: (name, x, y, kind, scale). Deterministic (shots use it too)."""
    r = random.Random(23)
    out = []
    groups = {
        "cl": [(CLEARING[0] + math.cos(a) * rr, CLEARING[1] + math.sin(a) * rr)
               for a, rr in [(D(k * 360 / 22 + r.uniform(-6, 6)), r.uniform(16.5, 19.0)) for k in range(22)]],
        "tr": [(TRAIL_X + sx * r.uniform(7.6, 9.5), 12.0 + k * 6.0 + r.uniform(-1.5, 1.5)) for k in range(9)
               for sx in (-1, 1)],
        "st": [(13.5, 16.0), (14.0, 24.0), (16.0, 31.0), (24.0, 32.5), (33.0, 33.0), (41.0, 32.0), (47.5, 27.0),
               (48.5, 19.0), (48.0, 11.5), (20.0, 33.5)],
        "ho": [(-79.0, 13.0), (-80.0, 22.0), (-78.0, 31.0), (-70.0, 36.0), (-60.0, 37.5), (-50.0, 36.0),
               (-44.5, 29.0), (-44.0, 18.0), (-45.5, 11.5)],
        "po": [(POND[0] + math.cos(a) * POND_R[0] * 1.55, POND[1] + math.sin(a) * POND_R[1] * 1.6)
               for a in [D(k * 360 / 14 + 8) for k in range(14)]],
        "ps": [(-15.5, 11.0), (-1.5, 12.5), (-14.0, 15.5)],
        "ov": [(-46.0, 6.5), (-38.0, 9.5), (-22.0, 10.0), (-14.0, 6.0)],
    }
    for g, pts in groups.items():
        for k, (x, y) in enumerate(pts):
            if g == "po" and abs(x - FISH_SPOT[0]) < 3.5 and y > POND[1]:
                continue                                             # Roy's fishing spot stays open
            out.append((f"{P}t{g}{k}", x, y, "pine" if r.random() < 0.5 else "leaf", r.uniform(0.85, 1.2)))
    return out


NEAR_TREES = _near_spots()


def pine(name, loc, coll, s=1.0, seed=0):
    """Single pine for close views: tapered trunk, three tiers of bumpy cones in three greens."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    frustum(f"{name}_trunk", 0.24 * s, 0.13 * s, 2.4 * s, (0, 0, 1.1 * s), mat(TRUNK, rough=0.9, noise=0.2), root,
            verts=8, coll=coll)
    for t in range(3):
        c = cone(f"{name}_t{t}", (2.0 - t * 0.5) * s, 2.7 * s, (0, 0, (2.9 + t * 1.6) * s),
                 mat(PINES[(seed + t) % len(PINES)], rough=0.85, noise=0.12), root, verts=10, coll=coll)
        c.rotation_euler = (0, 0, r.uniform(0, 1))
        bumpy(c, 0.12 * s, 0.4)
    return root


def broadleaf(name, loc, coll, s=1.0, seed=0):
    """Single round broadleaf tree (oak / maple of the Blue Ridge): trunk, two branches, three lumpy crowns."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    bark = mat(TRUNK, rough=0.9, noise=0.2)
    frustum(f"{name}_trunk", 0.3 * s, 0.18 * s, 3.6 * s, (0, 0, 1.8 * s), bark, root, verts=8, coll=coll)
    for k in range(2):
        a = r.uniform(0, 6.28)
        PR.tube(f"{name}_br{k}", (0, 0, 2.6 * s), (math.cos(a) * 1.1 * s, math.sin(a) * 1.1 * s, 3.6 * s), 0.09 * s,
                bark, root, coll, verts=6)
    for k, (dx, dy, dz, rr) in enumerate(((0, 0, 4.6, 2.2), (1.1, 0.5, 3.9, 1.5), (-1.0, -0.6, 4.0, 1.6))):
        sp = sphere(f"{name}_c{k}", rr * s, (dx * s, dy * s, dz * s), mat(LEAVES[(seed + k) % len(LEAVES)],
                                                                          rough=0.85, noise=0.15),
                    root, segs=12, coll=coll)
        sp.scale = (1.0, 1.0, 0.85)
        bumpy(sp, 0.2 * s, 0.5)
    return root


def near_trees(coll):
    for k, (nm, x, y, kind, s) in enumerate(NEAR_TREES):
        (pine if kind == "pine" else broadleaf)(nm, (x, y, 0.0), coll, s=s, seed=k)


def hide_blockers(cams, target, margin=0.6, extra=()):
    """Hides (for this shot) every single tree near the sets, and the named props in `extra` ((name, x, y,
    radius) tuples), that stands close to a line camera -> target, for each camera position in cams. 2D test:
    distance from the trunk to the segment < crown radius + margin, between the two ends."""
    names = []
    items = [(nm, x, y, (2.1 if kind == "pine" else 2.4) * s) for nm, x, y, kind, s in NEAR_TREES] + list(extra)
    tx, ty = target[0], target[1]
    for nm, x, y, rad in items:
        for c in cams:
            cx, cy = c[0], c[1]
            dx, dy = tx - cx, ty - cy
            L2 = dx * dx + dy * dy
            if L2 < 1e-6:
                continue
            t = ((x - cx) * dx + (y - cy) * dy) / L2
            if t < -0.05 or t > 1.0:
                continue
            px, py = cx + t * dx, cy + t * dy
            if math.hypot(x - px, y - py) < rad + margin:
                names.append(nm)
                break
    K.hide(*names)
    return names


def shrubs(coll):
    """Rhododendron and laurel bushes and grey boulders along the edges of the sets."""
    r = random.Random(29)
    spots = [(-13.0, 8.5), (-3.0, 9.0), (2.5, 9.5), (10.5, 9.5), (14.0, 14.0), (19.0, 30.0), (46.0, 30.0),
             (-48.0, 33.0), (-75.0, 35.0), (-1.0, 62.0), (13.0, 62.5), (-8.0, 72.0), (21.0, 80.0), (60.0, 45.0),
             (79.0, 46.0), (58.0, 56.0), (82.0, 58.0), (-20.0, 6.5), (-40.0, 6.8), (24.0, 6.5), (44.0, 6.5),
             (-46.0, 15.0), (-44.0, 24.0)]
    for k, (x, y) in enumerate(spots):
        PR.bush(f"{P}bush{k}", (x, y, 0.0), coll, s=r.uniform(0.8, 1.3), seed=k,
                flowers=["#E88AB8", "#F2F0F6"] if k % 3 == 0 else None)
    rk = mat("#8E8C86", rough=0.9, noise=0.25)
    for k in range(26):
        a = r.uniform(0, 6.28)
        rr = r.uniform(9, 18)
        x, y = CLEARING[0] + math.cos(a) * rr, CLEARING[1] + math.sin(a) * rr
        if abs(x - TRAIL_X) < 2.5 and y < CLEARING[1]:
            continue
        s = r.uniform(0.3, 0.9)
        b = box(f"{P}boulder{k}", (s * 1.4, s * 1.1, s * 0.8), (x, y, s * 0.3), rk, None,
                rot=(0, 0, r.uniform(0, 3)), bevel=s * 0.3, coll=coll)
        bumpy(b, 0.06 * s, 0.4)


# =============================================================================== road and overlook
def road(coll):
    """The mountain road (decals with lines), a grass shoulder, stone guard posts along the valley side and the
    overlook bay with its stone wall, the panorama board, a coin binocular viewer, benches and parked cars."""
    for k in range(-28, 29):
        decal(f"{P}road{k}", f"{P}road.png", (ROAD_W, 14.0), (k * 14.0, ROAD_Y, 0.016), rot=(D(-90), 0, D(90)),
              coll=coll, rough=0.85)
    sm = stone()
    x = -150.0
    k = 0
    while x < 150.0:                                                # guard posts on the valley side
        if not (-45.0 < x < -15.0):
            box(f"{P}gpost{k}", (0.5, 0.5, 0.7), (x, -5.2, 0.35), sm, None, bevel=0.06, coll=coll)
        x += 4.0
        k += 1
    ox, oy, _ = OVERLOOK
    box(f"{P}ov_pave", (26.0, 6.4, 0.06), (ox, -6.9, 0.03), mat("#8A8A86", rough=0.9, noise=0.15), None, bevel=0,
        coll=coll)
    box(f"{P}ov_wall", (26.0, 0.6, 0.9), (ox, OV_WALL_Y, 0.45), sm, None, bevel=0.05, coll=coll)
    box(f"{P}ov_cap", (26.4, 0.75, 0.12), (ox, OV_WALL_Y, 0.96), mat("#B8B4AA", rough=0.8, noise=0.1), None,
        bevel=0.03, coll=coll)
    for sx in (-1, 1):
        box(f"{P}ov_end{sx}", (0.7, 3.6, 0.9), (ox + sx * 13.2, OV_WALL_Y + 1.5, 0.45), sm, None, bevel=0.05,
            coll=coll)
    pb = PR.root_of(f"{P}ov_board", (ox - 6.5, OV_WALL_Y + 0.9, 0.0), D(180), coll=coll)   # faces north (road)
    for sx in (-1, 1):
        box(f"{P}ov_board_p{sx}", (0.12, 0.12, 1.3), (sx * 0.7, 0.08, 0.65), wood(WOOD_D), pb, bevel=0.02, coll=coll)
    box(f"{P}ov_board_b", (1.7, 0.08, 0.9), (0, 0.0, 1.3), wood("#7A5230"), pb, rot=(D(-20), 0, 0), bevel=0.02,
        coll=coll)
    one_sided(decal(f"{P}ov_board_face", f"{P}panorama.png", (1.6, 0.8), (0, -0.05, 1.31), pb, rot=(D(-20), 0, 0),
                    coll=coll, rough=0.8))
    vw = PR.root_of(f"{P}ov_viewer", (ox + 4.0, OV_WALL_Y + 0.8, 0.0), D(180), coll=coll)   # coin binoculars
    gm = mat("#3E6A8A", rough=0.4, metal=0.4)
    cylinder(f"{P}ov_viewer_post", 0.07, 1.2, (0, 0, 0.6), gm, vw, verts=10, coll=coll)
    box(f"{P}ov_viewer_head", (0.5, 0.36, 0.3), (0, 0, 1.35), gm, vw, bevel=0.08, coll=coll)
    for sx in (-1, 1):
        cylinder(f"{P}ov_viewer_e{sx}", 0.06, 0.12, (sx * 0.12, -0.22, 1.38), mat("#1A1A1E"), vw, rot=(D(90), 0, 0),
                 verts=10, coll=coll)
    for k, dx in enumerate((-10.0, 9.5)):
        PR.bench(f"{P}ov_bench{k}", (ox + dx, OV_WALL_Y + 1.6, 0.0), D(180), coll)
    for k, (dx, col, kind) in enumerate(((-9.0, "#C8A040", "sedan"), (-3.5, "#8AB8D0", "van"),
                                         (2.5, "#B8503A", "sedan"), (8.0, "#6A8A5A", "suv"))):
        PR.car(f"{P}ov_car{k}", (ox + dx, -5.6, 0.0), 0.0, col, kind=kind, coll=coll, plate="")
    PR.contact_shadow(f"{P}ov_sh", (26.0, 2.0), (ox, OV_WALL_Y + 0.9, 0.065), None, coll, strength=0.12)


def park_sign(coll):
    """Entrance sign: two stone pillars, a carved board 'SHENANDOAH NATIONAL PARK' (faces south to the road),
    a flower bed in front."""
    x, y, _ = PARK_SIGN
    root = PR.root_of(f"{P}psign", (x, y, 0.0), 0.0, coll=coll)
    for sx in (-1, 1):
        box(f"{P}psign_pil{sx}", (0.8, 0.8, 2.2), (sx * 2.5, 0.25, 1.1), stone(), root, bevel=0.06, coll=coll)
        box(f"{P}psign_cap{sx}", (0.95, 0.95, 0.15), (sx * 2.5, 0.25, 2.27), mat("#B8B4AA", rough=0.8), root,
            bevel=0.03, coll=coll)
    box(f"{P}psign_board", (4.4, 0.2, 1.45), (0, 0.25, 1.45), wood("#6A4224"), root, bevel=0.04, coll=coll)
    one_sided(decal(f"{P}psign_face", f"{P}parksign.png", (4.2, 1.3), (0, 0.13, 1.45), root, coll=coll, rough=0.8))
    one_sided(decal(f"{P}psign_back", f"{P}parksign.png", (4.2, 1.3), (0, 0.37, 1.45), root, rot=(0, 0, D(180)),
                    coll=coll, rough=0.8))
    box(f"{P}psign_roof", (5.8, 1.1, 0.14), (0, 0.25, 2.45), wood(WOOD_D), root, bevel=0.03, coll=coll)
    PR.flower_bed(f"{P}psign_bed", (0.0, -1.2, 0.0), (4.6, 0.9), coll, seed=3,
                  cols=["#E84A5A", "#F6D35A", "#FFFFFF", "#B04DFF"]).parent = root


# =============================================================================== lookout tower
def lookout(coll):
    """Wooden fire lookout tower (landmark): four timber legs with X braces, zig-zag stairs, a square cabin with
    a window band all around (open frames: one sees inside), a catwalk with a railing and a pyramid roof: NO
    lightning rod. Inside: the round fire-finder table, a stool, a cot, a shelf. A trail sign 'LOOKOUT TOWER'."""
    tx, ty, _ = TOWER
    root = empty(f"{P}tower", (tx, ty, 0.0), coll=coll)
    tm = wood("#7A5434", pscale=0.4)
    td = mat(WOOD_D, rough=0.85, noise=0.12)
    H = TOWER_H
    b, t = 2.8, 1.9
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        PR.tube(f"{P}tower_leg{k}", (sx * b, sy * b, 0.0), (sx * t, sy * t, H), 0.16, tm, root, coll, verts=6)
        box(f"{P}tower_foot{k}", (0.7, 0.7, 0.3), (sx * b, sy * b, 0.15), mat("#9A968C", rough=0.9), root,
            bevel=0.04, coll=coll)
    for j in range(4):                                               # X braces and girts per level
        z0, z1 = j * H / 4, (j + 1) * H / 4
        w0, w1 = b + (t - b) * j / 4, b + (t - b) * (j + 1) / 4
        sides = (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))
        for k, ((ax, ay), (bx, by)) in enumerate(sides):
            PR.tube(f"{P}tower_x{j}{k}a", (ax * w0, ay * w0, z0 + 0.3), (bx * w1, by * w1, z1 - 0.1), 0.06, td, root,
                    coll, verts=5)
            PR.tube(f"{P}tower_x{j}{k}b", (bx * w0, by * w0, z0 + 0.3), (ax * w1, ay * w1, z1 - 0.1), 0.06, td, root,
                    coll, verts=5)
            PR.tube(f"{P}tower_g{j}{k}", (ax * w1, ay * w1, z1), (bx * w1, by * w1, z1), 0.08, tm, root, coll, verts=5)
    for j in range(4):                                               # zig-zag stair flights + landings
        z0, z1 = j * H / 4, (j + 1) * H / 4
        x0, x1 = (-1.2, 1.2) if j % 2 == 0 else (1.2, -1.2)
        L = math.hypot(x1 - x0, z1 - z0)
        ang = math.atan2(z1 - z0, x1 - x0)
        st = empty(f"{P}tower_st{j}", ((x0 + x1) / 2, -0.6 + 0.0 * j, (z0 + z1) / 2), root, coll)
        st.rotation_euler = (0, -ang, 0)
        box(f"{P}tower_stb{j}", (L, 0.9, 0.08), (0, 0, 0), wood("#9A7048"), st, bevel=0.01, coll=coll)
        box(f"{P}tower_str{j}", (L, 0.05, 0.06), (0, 0.45, 0.9), td, st, bevel=0, coll=coll)
        box(f"{P}tower_lnd{j}", (1.0, 1.0, 0.08), (x1 + (0.5 if x1 > 0 else -0.5), -0.6, z1), wood("#9A7048"), root,
            bevel=0.01, coll=coll)
    box(f"{P}tower_deck", (5.6, 5.6, 0.14), (0, 0, H + 0.07), wood("#9A7048", pscale=0.35), root, bevel=0.02,
        coll=coll)
    for k in range(16):                                              # catwalk railing
        side, i = divmod(k, 4)
        a = side * math.pi / 2
        u = -2.7 + i * 1.8
        px, py = 2.7 * math.cos(a) - u * math.sin(a), 2.7 * math.sin(a) + u * math.cos(a)
        box(f"{P}tower_rp{k}", (0.1, 0.1, 1.1), (px, py, H + 0.65), td, root, bevel=0.01, coll=coll)
    for k in range(4):
        a = k * math.pi / 2
        for z in (0.55, 1.1):
            box(f"{P}tower_rr{k}{z}", (5.5, 0.07, 0.07), (2.72 * math.cos(a), 2.72 * math.sin(a), H + 0.14 + z), td,
                root, rot=(0, 0, a + math.pi / 2), bevel=0, coll=coll)
    W, hw = 4.0, 2.0                                                 # the cabin
    cz = H + 0.14
    for k in range(4):
        a = k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        box(f"{P}tower_low{k}", (W, 0.12, 1.0), (hw * ca, hw * sa, cz + 0.5), wood("#C8A070", pscale=0.3), root,
            rot=(0, 0, a + math.pi / 2), bevel=0.02, coll=coll)
        # the sill is stained wood, not white trim: in the cabin shots (7, 9) it crosses the lower frame 1.4 m from
        # the lens, right in the fill light, and a white sill burnt out into a white stripe
        box(f"{P}tower_sill{k}", (W + 0.1, 0.22, 0.08), (hw * ca, hw * sa, cz + 1.02), mat("#7A5434", rough=0.75,
                                                                                         noise=0.1), root,
            rot=(0, 0, a + math.pi / 2), bevel=0.01, coll=coll)
        box(f"{P}tower_head{k}", (W + 0.1, 0.16, 0.22), (hw * ca, hw * sa, cz + CABIN_H - 0.25), mat("#F2ECDC", rough=0.6),
            root, rot=(0, 0, a + math.pi / 2), bevel=0.01, coll=coll)
        for i in range(4):                                           # mullions (open window frames)
            u = -1.95 + i * 1.3
            box(f"{P}tower_mul{k}{i}", (0.1, 0.1, CABIN_H - 1.4), (hw * ca - u * sa, hw * sa + u * ca,
                                                                 cz + 1.06 + (CABIN_H - 1.4) / 2),
                mat("#F2ECDC", rough=0.6), root, bevel=0.01, coll=coll)
    box(f"{P}tower_door", (0.9, 0.06, 1.0), (1.0, -hw - 0.05, cz + 0.5), mat("#3E6A44", rough=0.5), root, bevel=0.01,
        coll=coll)
    box(f"{P}tower_ceil", (W, W, 0.08), (0, 0, cz + CABIN_H), wood("#B08A58", pscale=0.3), root, bevel=0, coll=coll)
    rf = cone(f"{P}tower_roof", 3.55, 1.35, (0, 0, cz + CABIN_H - 0.02 + 0.675), mat("#5A3A2A", rough=0.6, noise=0.08,
                                                                          pattern="shingles", pscale=0.6),
              root, rot=(0, 0, D(45)), verts=4, coll=coll)
    rf.name = f"{P}tower_roof"
    box(f"{P}tower_cap", (0.3, 0.3, 0.2), (0, 0, cz + CABIN_H + 1.3), mat("#5A3A2A", rough=0.6), root, bevel=0.05,
        coll=coll)
    ff = empty(f"{P}tower_finder", (0.0, 0.4, cz), root, coll)        # fire finder table
    cylinder(f"{P}tower_ff_post", 0.14, 1.0, (0, 0, 0.5), td, ff, verts=10, coll=coll)
    cylinder(f"{P}tower_ff_top", 0.5, 0.08, (0, 0, 1.04), wood("#9A7048"), ff, verts=24, coll=coll)
    cylinder(f"{P}tower_ff_map", 0.44, 0.02, (0, 0, 1.09), mat("#E8DCB8", rough=0.8, noise=0.1), ff, verts=24,
             coll=coll)
    box(f"{P}tower_ff_arm", (0.9, 0.05, 0.04), (0, 0, 1.12), mat("#C8A050", metal=0.7), ff, rot=(0, 0, D(30)),
        bevel=0, coll=coll)
    box(f"{P}tower_cot", (0.9, 2.0, 0.45), (-1.4, 0.8, cz + 0.22), mat("#6A7A4A", rough=0.8), root, bevel=0.06,
        coll=coll)
    box(f"{P}tower_shelf", (1.2, 0.35, 0.06), (1.4, 1.75, cz + 1.0), wood(), root, bevel=0, coll=coll)
    cylinder(f"{P}tower_lantern", 0.1, 0.25, (1.2, 1.75, cz + 1.17), mat("#C8302A", rough=0.4), root, verts=10,
             coll=coll)
    PR.contact_shadow(f"{P}tower_sh", (7.0, 7.0), (0, 0, 0.012), root, coll, strength=0.25)
    rock = mat("#8E8C86", rough=0.9, noise=0.25)                     # the big flat rock of the opening shots
    hx_, hy_, _ = HOOK_ROCK
    b1 = box(f"{P}hookrock", (2.6, 2.0, 0.6), (hx_, hy_, 0.3), rock, None, rot=(0, 0, D(12)), bevel=0.22, coll=coll)
    bumpy(b1, 0.04, 0.5)
    box(f"{P}hookrock2", (1.2, 1.0, 0.4), (hx_ + 1.6, hy_ + 0.8, 0.2), rock, None, rot=(0, 0, D(-20)), bevel=0.15,
        coll=coll)
    sg = PR.root_of(f"{P}lsign", (TRAIL_X + 2.2, 58.5, 0.0), D(0), coll=coll)
    box(f"{P}lsign_post", (0.14, 0.14, 1.6), (0, 0.12, 0.8), wood(WOOD_D), sg, bevel=0.02, coll=coll)
    box(f"{P}lsign_board", (1.5, 0.1, 0.55), (0, 0.0, 1.45), wood("#7A4E2A"), sg, bevel=0.02, coll=coll)
    one_sided(decal(f"{P}lsign_face", f"{P}lookoutsign.png", (1.4, 0.5), (0, -0.06, 1.45), sg, coll=coll, rough=0.8))


# =============================================================================== ranger station
def station(coll):
    """Log-cabin ranger station: log walls with crossed corner logs, a green metal gable roof, a porch on log
    posts, blue windows in white frames, a green door, a stone chimney, a radio mast on the roof; the carved sign
    'RANGER STATION' on two log posts by the lot, a bulletin board with the park map, firewood, a rain barrel,
    a bench. No flag pole."""
    sx0, sy0, _ = STATION
    W, Dp, H = 10.0, 7.0, 3.2
    root = PR.root_of(f"{P}station", (sx0, sy0, 0.0), 0.0, coll=coll)
    lw = logs()
    box(f"{P}station_base", (W + 0.3, Dp + 0.3, 0.4), (0, 0, 0.2), stone(), root, bevel=0.03, coll=coll)
    box(f"{P}station_walls", (W, Dp, H), (0, 0, 0.4 + H / 2), lw, root, bevel=0.04, coll=coll)
    lm = mat(LOG, rough=0.8, noise=0.15)
    for cx in (-1, 1):
        for cy in (-1, 1):
            for k in range(8):
                z = 0.6 + k * 0.4
                cylinder(f"{P}station_cl{cx}{cy}{k}", 0.17, 0.9, (cx * W / 2, cy * Dp / 2 + cy * 0.15, z), lm, root,
                         rot=(D(90), 0, 0) if k % 2 else (0, D(90), 0), verts=10, coll=coll)
    roof = mat("#3E6A44", rough=0.45, metal=0.3, pattern="siding", pscale=3.0)
    PR.gable_roof(f"{P}station_roof", (W + 1.2, Dp + 1.0), 2.3, (0, 0, 0.4 + H), roof, root, coll)
    box(f"{P}station_proof", (W + 0.8, 2.8, 0.1), (0, -Dp / 2 - 1.35, 0.4 + H - 0.25), roof, root,
        rot=(D(-10), 0, 0), bevel=0, coll=coll)
    box(f"{P}station_deck", (W + 0.6, 2.6, 0.14), (0, -Dp / 2 - 1.3, 0.37), wood("#8A6040"), root, bevel=0.01,
        coll=coll)
    for k in range(4):
        x = -W / 2 + 0.3 + k * (W - 0.6) / 3
        cylinder(f"{P}station_post{k}", 0.13, H - 0.35, (x, -Dp / 2 - 2.45, 0.44 + (H - 0.35) / 2), lm, root, verts=10,
                 coll=coll)
    for k in range(3):
        x = -W / 2 + 0.3 + (k + 0.5) * (W - 0.6) / 3
        if k == 1:
            continue
        box(f"{P}station_rail{k}", ((W - 0.6) / 3 - 0.2, 0.08, 0.08), (x, -Dp / 2 - 2.45, 1.3), lm, root, bevel=0,
            coll=coll)
    box(f"{P}station_steps", (1.6, 0.7, 0.24), (0, -Dp / 2 - 2.9, 0.12), stone(), root, bevel=0.03, coll=coll)
    glass = mat("#2F6FE0", rough=0.05, spec=1.0)
    frame = mat("#F2ECDC", rough=0.5)
    for k, x in enumerate((-3.0, 3.0)):
        box(f"{P}station_winf{k}", (1.7, 0.1, 1.4), (x, -Dp / 2 - 0.03, 2.0), frame, root, bevel=0.03, coll=coll)
        box(f"{P}station_win{k}", (1.4, 0.1, 1.1), (x, -Dp / 2 - 0.06, 2.0), glass, root, bevel=0.02, coll=coll)
        box(f"{P}station_winx{k}", (0.06, 0.12, 1.1), (x, -Dp / 2 - 0.08, 2.0), frame, root, bevel=0, coll=coll)
        box(f"{P}station_winbox{k}", (1.6, 0.35, 0.25), (x, -Dp / 2 - 0.2, 1.22), wood("#6A4224"), root, bevel=0.02,
            coll=coll)
        for j in range(5):
            sphere(f"{P}station_fl{k}{j}", 0.1, (x - 0.6 + j * 0.3, -Dp / 2 - 0.22, 1.42),
                   mat(["#E84A5A", "#F6D35A", "#FFFFFF"][j % 3], rough=0.5), root, segs=8, coll=coll)
    box(f"{P}station_doorf", (1.3, 0.1, 2.3), (0, -Dp / 2 - 0.03, 0.4 + 1.15), frame, root, bevel=0.02, coll=coll)
    box(f"{P}station_door", (1.05, 0.1, 2.1), (0, -Dp / 2 - 0.06, 0.4 + 1.05), mat("#2E5A3A", rough=0.5), root,
        bevel=0.02, coll=coll)
    box(f"{P}station_knob", (0.08, 0.08, 0.08), (0.38, -Dp / 2 - 0.12, 1.45), mat("#D8B048", metal=0.8), root,
        bevel=0, coll=coll)
    box(f"{P}station_chim", (1.0, 1.0, 4.6), (W / 2 - 1.0, 1.4, 0.4 + H + 0.8), stone(), root, bevel=0.04, coll=coll)
    steel = mat("#9AA0A6", metal=0.7, rough=0.35)
    PR.tube(f"{P}station_mast", (-W / 2 + 1.5, 1.0, 0.4 + H + 1.0), (-W / 2 + 1.5, 1.0, 0.4 + H + 6.5), 0.05, steel,
            root, coll, verts=6)
    for k, z in enumerate((5.8, 6.6, 7.4)):
        box(f"{P}station_mastx{k}", (1.4 - k * 0.3, 0.04, 0.04), (-W / 2 + 1.5, 1.0, 0.4 + H + z - 2.6), steel, root,
            bevel=0, coll=coll)
    for k in range(3):                                               # firewood and a rain barrel by the porch
        for j in range(4 - k):
            cylinder(f"{P}station_wood{k}{j}", 0.13, 1.2, (W / 2 + 0.6, -1.0 - 0.27 * j - 0.13 * k, 0.15 + k * 0.24),
                     mat("#9A7048", rough=0.8, noise=0.2), root, rot=(0, D(90), D(90)), verts=8, coll=coll)
    cylinder(f"{P}station_barrel", 0.4, 1.0, (-W / 2 - 0.6, -Dp / 2 + 0.6, 0.5), wood("#6A4A2E"), root, verts=16,
             coll=coll)
    PR.bench(f"{P}station_bench", (-3.0, -Dp / 2 - 0.8, 0.44), 0.0, coll).parent = root
    PR.contact_shadow(f"{P}station_sh", (W + 3.0, Dp + 5.0), (0, -1.0, 0.012), root, coll, strength=0.3)
    sg = PR.root_of(f"{P}ssign", STATION_SIGN, 0.0, coll=coll)       # the sign (faces south, posts behind)
    for sx in (-1, 1):
        cylinder(f"{P}ssign_post{sx}", 0.16, 2.6, (sx * 1.6, 0.18, 1.3), lm, sg, verts=10, coll=coll)
    box(f"{P}ssign_board", (3.2, 0.16, 1.0), (0, 0.0, 1.75), wood("#6A4224"), sg, bevel=0.03, coll=coll)
    one_sided(decal(f"{P}ssign_face", f"{P}stationsign.png", (3.0, 0.9), (0, -0.1, 1.75), sg, coll=coll, rough=0.8))
    one_sided(decal(f"{P}ssign_back", f"{P}stationsign.png", (3.0, 0.9), (0, 0.1, 1.75), sg, rot=(0, 0, D(180)),
                    coll=coll, rough=0.8))
    box(f"{P}ssign_top", (3.6, 0.4, 0.12), (0, 0.0, 2.36), wood(WOOD_D), sg, bevel=0.03, coll=coll)
    bb = PR.root_of(f"{P}sboard", (sx0 + 6.6, STATION_FRONT_Y - 3.2, 0.0), D(-20), coll=coll)   # bulletin board
    for sx in (-1, 1):
        box(f"{P}sboard_p{sx}", (0.12, 0.12, 2.1), (sx * 0.85, 0.08, 1.05), wood(WOOD_D), bb, bevel=0.02, coll=coll)
    box(f"{P}sboard_b", (1.9, 0.08, 1.3), (0, 0.0, 1.45), wood("#7A5230"), bb, bevel=0.02, coll=coll)
    one_sided(decal(f"{P}sboard_map", f"{P}parkmap.png", (1.6, 1.1), (0, -0.05, 1.45), bb, coll=coll, rough=0.8))
    box(f"{P}sboard_roof", (2.2, 0.5, 0.08), (0, -0.05, 2.15), wood(WOOD_D), bb, rot=(D(-12), 0, 0), bevel=0,
        coll=coll)


# =============================================================================== the park truck
def truck(name, loc, rot_z, coll):
    """Green 1969 park pickup (fictional, no logo; chunky, tall cab so a blocky ranger with his hat fits): white
    roof, round headlamps, chrome grille and bumpers, open side windows (one sees the driver), windscreen, a bench
    seat, a steering wheel on the left (+X), an open bed. Faces local -Y. Pivots: <name>_body (bounce),
    <name>_wh0..3 (FL, FR, RL, RR: spin about X)."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    body = empty(f"{name}_body", (0, 0, 0), root, coll)
    g = mat(PARK_GREEN, rough=0.3, spec=0.6)
    gl = mat("#4E7E52", rough=0.3, spec=0.6)
    wh = mat("#EEEDE6", rough=0.35)
    blk = mat("#1C1C1E", rough=0.6)
    chrome = mat("#DDE2EA", metal=0.9, rough=0.15)
    box(f"{name}_lower", (2.1, 5.4, 0.7), (0, 0, 0.95), g, body, bevel=0.12, coll=coll)
    box(f"{name}_hood", (2.0, 1.7, 0.3), (0, -1.75, 1.42), g, body, bevel=0.1, coll=coll)
    box(f"{name}_stripe", (2.12, 5.0, 0.1), (0, 0.1, 1.05), wh, body, bevel=0.02, coll=coll)
    for sx in (-1, 1):                                               # cab pillars and doors
        for k, y in enumerate((-0.9, 0.55)):
            box(f"{name}_pil{sx}{k}", (0.1, 0.14, 1.75), (sx * 0.98, y, 2.15), g, body, rot=(D(-14) if k == 0 else 0,
                                                                                            0, 0), bevel=0.02,
                coll=coll)
        box(f"{name}_door{sx}", (0.08, 1.4, 0.42), (sx * 1.02, -0.15, 1.45), gl, body, bevel=0.03, coll=coll)
        box(f"{name}_handle{sx}", (0.04, 0.2, 0.05), (sx * 1.07, 0.25, 1.48), chrome, body, bevel=0, coll=coll)
        box(f"{name}_mirror{sx}", (0.22, 0.08, 0.16), (sx * 1.2, -0.95, 1.95), chrome, body, bevel=0.02, coll=coll)
    box(f"{name}_roof", (2.0, 1.75, 0.14), (0, -0.15, 3.05), wh, body, bevel=0.05, coll=coll)
    box(f"{name}_back", (2.0, 0.1, 1.75), (0, 0.6, 2.12), g, body, bevel=0.02, coll=coll)
    box(f"{name}_backwin", (1.3, 0.12, 0.55), (0, 0.6, 2.45), mat("#24364F", rough=0.03, spec=1.0), body, bevel=0.02,
        coll=coll)
    box(f"{name}_wind", (1.85, 0.03, 1.55), (0, -1.05, 2.2), mat("#BCD8F0", rough=0.05, spec=1.0, alpha=0.28), body,
        rot=(D(-14), 0, 0), bevel=0, coll=coll)
    box(f"{name}_dash", (1.9, 0.4, 0.3), (0, -0.95, 1.4), blk, body, bevel=0.04, coll=coll)
    seat = mat("#7A5A3A", rough=0.5)
    box(f"{name}_seat", (1.85, 0.6, 0.22), (0, 0.05, 0.95), seat, body, bevel=0.06, coll=coll)
    box(f"{name}_seatb", (1.85, 0.16, 0.85), (0, 0.43, 1.45), seat, body, bevel=0.06, coll=coll)
    sw = empty(f"{name}_steer", (0.28, -0.6, 1.72), body, coll)      # left-hand drive: driver on the +X side
    sw.rotation_euler = (D(60), 0, 0)
    cylinder(f"{name}_wheelring", 0.24, 0.05, (0, 0, 0), blk, sw, verts=20, coll=coll)
    PR.tube(f"{name}_column", (0.28, -0.9, 1.4), (0.28, -0.64, 1.68), 0.03, blk, body, coll, verts=6)
    box(f"{name}_grille", (1.7, 0.08, 0.5), (0, -2.71, 1.2), chrome, body, bevel=0.03, coll=coll)
    for k in range(4):
        box(f"{name}_gbar{k}", (1.6, 0.1, 0.04), (0, -2.74, 1.02 + k * 0.12), blk, body, bevel=0, coll=coll)
    for sx in (-1, 1):
        cylinder(f"{name}_lamp{sx}", 0.17, 0.1, (sx * 0.72, -2.72, 1.3), chrome, body, rot=(D(90), 0, 0), verts=18,
                 coll=coll)
        cylinder(f"{name}_lampg{sx}", 0.13, 0.04, (sx * 0.72, -2.78, 1.3), mat("#FFF4D0", emit="#FFE8B0",
                                                                                emit_strength=0.6),
                 body, rot=(D(90), 0, 0), verts=18, coll=coll)
        box(f"{name}_tl{sx}", (0.22, 0.06, 0.3), (sx * 0.85, 2.72, 1.15), mat("#D6283B", emit="#FF2A2A",
                                                                             emit_strength=0.8),
            body, bevel=0.02, coll=coll)
    for sy, nm in ((-1, "f"), (1, "r")):
        box(f"{name}_bump{nm}", (2.2, 0.2, 0.22), (0, sy * 2.78, 0.72), chrome, body, bevel=0.06, coll=coll)
    box(f"{name}_bed", (1.9, 2.0, 0.08), (0, 1.65, 1.32), mat("#4A4A50", rough=0.7), body, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_bedside{sx}", (0.1, 2.05, 0.5), (sx * 1.0, 1.65, 1.55), g, body, bevel=0.03, coll=coll)
    box(f"{name}_tailgate", (2.0, 0.1, 0.5), (0, 2.68, 1.55), g, body, bevel=0.03, coll=coll)
    box(f"{name}_spare", (0.9, 0.9, 0.25), (0.2, 1.8, 1.48), blk, body, bevel=0.1, coll=coll)
    box(f"{name}_toolbox", (1.6, 0.4, 0.35), (0, 0.85, 1.52), mat("#B8BCC0", metal=0.5, rough=0.4), body, bevel=0.03,
        coll=coll)
    for k, (x, y) in enumerate(((0.98, -1.6), (-0.98, -1.6), (0.98, 1.65), (-0.98, 1.65))):
        wp = empty(f"{name}_wh{k}", (x, y, 0.5), root, coll)
        gg = empty(f"{name}_whg{k}", (0, 0, 0), wp, coll)
        gg.rotation_euler = (0, D(90), 0)
        cylinder(f"{name}_tyre{k}", 0.5, 0.34, (0, 0, 0), mat("#1A1A1C", rough=0.85), gg, verts=24, coll=coll)
        cylinder(f"{name}_rim{k}", 0.3, 0.36, (0, 0, 0), wh, gg, verts=20, coll=coll)
        cylinder(f"{name}_hub{k}", 0.1, 0.4, (0, 0, 0), chrome, gg, verts=10, coll=coll)
        for j in range(5):
            a = 2 * math.pi * j / 5
            box(f"{name}_nut{k}_{j}", (0.05, 0.05, 0.05), (math.cos(a) * 0.17, math.sin(a) * 0.17,
                                                           0.19 if x > 0 else -0.19), chrome, gg, bevel=0, coll=coll)
    PR.contact_shadow(f"{name}_sh", (2.6, 6.0), (0, 0, 0.022), root, coll, strength=0.4)
    return root


# local positions on <truck>_body for a character root (sitting: K.sit(ch, f, seat_h=0.3))
# (driver at x = 0.28: a blocky ranger is 1.6 m wide at the shoulders; at 0.45 his left arm stuck out through the
# door panel in the side views 11, 18, 19)
TRUCK_SEATS = {"driver": (0.28, 0.02, 0.75), "passenger": (-0.45, 0.02, 0.75)}


def truck_drive(f0, f1, p0, p1, bounce=0.0, seed=1, name=f"{P}truck", ext=30):
    """Drives the truck from p0 to p1 (3-tuples) between f0 and f1, facing its way: wheels turn with the
    distance, the body rocks (bounce = 0 smooth road, 0.05 gravel). Goes on `ext` frames past f1 when the move
    ends at the cut (no stop at the cut)."""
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
        w = bpy.data.objects.get(f"{name}_wh{k}")
        if w is not None:
            key(w, f0, rot=(0, 0, 0))
            key(w, f1, rot=(-dist / 0.5, 0, 0))
            linear(w)
    if body is not None:
        r = random.Random(seed)
        f = f0
        while f <= f1:
            b = bounce * r.uniform(0.3, 1.0)
            key(body, f, loc=(0, 0, b * 0.6), rot=(r.uniform(-b, b) * 0.6, r.uniform(-b, b) * 0.8, 0))
            f += 4
        smooth(body)
    return root


def truck_park(loc, rot_z, name=f"{P}truck"):
    """Puts the truck at loc / rot_z for the whole shot."""
    root = bpy.data.objects.get(name)
    if root is not None:
        root.location = tuple(loc)
        root.rotation_euler = (0, 0, rot_z)
    return root


# =============================================================================== Roy's house and garden
def house(coll):
    """Roy's small white clapboard house: grey shingle roof, green shutters, a red door, a porch with a rocking
    chair, a stone chimney; the front yard: picket fence with a gate, flower beds, a vegetable patch, the washing
    line with laundry (a ranger shirt among it), a bird bath, the dog house, the mailbox by the road."""
    hx_, hy_, _ = HOUSE
    W, Dp, H = 9.0, 7.0, 2.9
    root = PR.root_of(f"{P}house", (hx_, hy_, 0.0), 0.0, coll=coll)
    box(f"{P}house_base", (W + 0.2, Dp + 0.2, 0.45), (0, 0, 0.22), stone("#9A968C"), root, bevel=0.03, coll=coll)
    box(f"{P}house_walls", (W, Dp, H), (0, 0, 0.45 + H / 2), mat("#ECEDE6", rough=0.7, noise=0.05, pattern="siding",
                                                                pscale=1.0),
        root, bevel=0.04, coll=coll)
    PR.gable_roof(f"{P}house_roof", (W + 1.0, Dp + 1.0), 2.6, (0, 0, 0.45 + H), mat("#5A5E66", rough=0.7,
                                                                                    pattern="shingles", pscale=0.8),
                  root, coll)
    box(f"{P}house_proof", (4.2, 2.4, 0.1), (-1.2, -Dp / 2 - 1.15, 0.45 + H - 0.3), mat("#5A5E66", rough=0.7), root,
        rot=(D(-10), 0, 0), bevel=0, coll=coll)
    box(f"{P}house_deck", (4.2, 2.2, 0.12), (-1.2, -Dp / 2 - 1.1, 0.42), wood("#9A7A58"), root, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{P}house_ppost{sx}", (0.14, 0.14, H - 0.4), (-1.2 + sx * 1.95, -Dp / 2 - 2.1, 0.48 + (H - 0.4) / 2),
            mat("#F4F2EC"), root, bevel=0.02, coll=coll)
    box(f"{P}house_steps", (1.4, 0.6, 0.26), (-1.2, -Dp / 2 - 2.5, 0.13), stone("#9A968C"), root, bevel=0.02,
        coll=coll)
    box(f"{P}house_door", (1.0, 0.08, 2.05), (-1.2, -Dp / 2 - 0.04, 0.45 + 1.03), mat("#B8302A", rough=0.4), root,
        bevel=0.02, coll=coll)
    box(f"{P}house_knob", (0.08, 0.08, 0.08), (-0.85, -Dp / 2 - 0.1, 1.45), mat("#D8B048", metal=0.8), root, bevel=0,
        coll=coll)
    glass = mat("#2F6FE0", rough=0.05, spec=1.0)
    for k, x in enumerate((-3.4, 1.4, 3.3)):
        box(f"{P}house_winf{k}", (1.4, 0.1, 1.4), (x, -Dp / 2 - 0.03, 1.95), mat("#F4F2EC"), root, bevel=0.03,
            coll=coll)
        box(f"{P}house_win{k}", (1.1, 0.1, 1.1), (x, -Dp / 2 - 0.06, 1.95), glass, root, bevel=0.02, coll=coll)
        box(f"{P}house_winx{k}", (0.05, 0.12, 1.1), (x, -Dp / 2 - 0.08, 1.95), mat("#F4F2EC"), root, bevel=0, coll=coll)
        for sx in (-1, 1):
            box(f"{P}house_shut{k}{sx}", (0.4, 0.06, 1.4), (x + sx * 0.92, -Dp / 2 - 0.04, 1.95),
                mat("#2E6A3A", rough=0.6), root, bevel=0.02, coll=coll)
    box(f"{P}house_chim", (0.9, 0.9, 4.2), (2.6, 1.0, 0.45 + H + 0.9), stone("#A8705A"), root, bevel=0.04, coll=coll)
    ch = PR.root_of(f"{P}house_rocker", (0.3, -Dp / 2 - 1.0, 0.48), D(-15), parent=root, coll=coll)
    box(f"{P}house_rk_s", (0.6, 0.55, 0.08), (0, 0, 0.45), wood("#8A5A34"), ch, bevel=0.02, coll=coll)
    box(f"{P}house_rk_b", (0.6, 0.08, 0.75), (0, 0.26, 0.85), wood("#8A5A34"), ch, bevel=0.02, coll=coll)
    PR.contact_shadow(f"{P}house_sh", (W + 3.0, Dp + 5.0), (0, -1.0, 0.012), root, coll, strength=0.3)
    # the yard
    x0, x1 = hx_ - 12.0, hx_ + 9.0
    PR.fence(f"{P}fence_a", (x0, FENCE_Y, 0.0), (hx_ - 2.6, FENCE_Y, 0.0), None, coll, h=1.0)
    PR.fence(f"{P}fence_b", (hx_ - 0.6, FENCE_Y, 0.0), (x1, FENCE_Y, 0.0), None, coll, h=1.0)
    PR.fence(f"{P}fence_w", (x0, FENCE_Y, 0.0), (x0, hy_ + 5.0, 0.0), None, coll, h=1.0)
    PR.fence(f"{P}fence_e", (x1, FENCE_Y, 0.0), (x1, hy_ + 5.0, 0.0), None, coll, h=1.0)
    PR.flower_bed(f"{P}bed0", (hx_ - 6.5, hy_ - 4.2, 0.0), (3.0, 0.8), coll, seed=1)
    PR.flower_bed(f"{P}bed1", (hx_ + 3.5, hy_ - 4.2, 0.0), (3.4, 0.8), coll, seed=2)
    PR.flower_bed(f"{P}bed2", (hx_ + 6.0, FENCE_Y + 1.0, 0.0), (3.0, 0.8), coll, seed=4)
    vg = empty(f"{P}veg", (hx_ + 5.5, hy_ - 9.5, 0.0), coll=coll)    # vegetable rows (soil + green tufts)
    soil = mat("#5A3A22", rough=0.95, noise=0.2)
    leaf = mat("#4EA83E", rough=0.8)
    for k in range(4):
        box(f"{P}veg_row{k}", (4.0, 0.5, 0.16), (0, k * 0.9, 0.08), soil, vg, bevel=0.05, coll=coll)
        for j in range(6):
            sp = sphere(f"{P}veg_p{k}{j}", 0.2, (-1.7 + j * 0.68, k * 0.9, 0.22), leaf, vg, segs=8, coll=coll)
            sp.scale = (1, 1, 0.7)
    for k, (lx, ly) in enumerate(LINE):                              # washing line posts (T) and the line
        box(f"{P}line_post{k}", (0.12, 0.12, 2.3), (lx, ly, 1.15), mat("#E8E6DE", rough=0.6), None, bevel=0.02,
            coll=coll)
        box(f"{P}line_t{k}", (0.1, 1.0, 0.1), (lx, ly, 2.25), mat("#E8E6DE", rough=0.6), None, bevel=0.02, coll=coll)
    rope = mat("#D8D4CC", rough=0.8)
    for k, dy in enumerate((-0.35, 0.35)):
        PR.tube(f"{P}line_rope{k}", (LINE[0][0], LINE[0][1] + dy, 2.2), (LINE[1][0], LINE[1][1] + dy, 2.2), 0.012,
                rope, None, coll, verts=5)
    laundry(coll)
    PR.bird_bath(f"{P}birdbath", (hx_ + 6.8, hy_ - 7.0, 0.0), coll)
    dh = PR.dog_house(f"{P}doghouse", (hx_ - 9.5, hy_ - 2.0, 0.0), D(20), coll)
    mb = PR.mailbox(f"{P}mailbox", MAILBOX, 0.0, coll, color="#2E4A78")
    box(f"{P}house_path", (1.4, 7.6, 0.02), (hx_ - 1.6, (FENCE_Y + hy_ - Dp / 2 - 2.8) / 2, 0.02),
        mat("#B8B0A0", rough=0.9, noise=0.2, pattern="tiles", pscale=0.8), None, bevel=0, coll=coll)
    return root, dh, mb


LAUNDRY = [("shirt", "#A9B28E"), ("towel", "#E86A5A"), ("shirt", "#F2F0EA"), ("sock", "#3A3A40"),
           ("towel", "#5A9AD0"), ("shirt", "#F2C230"), ("sock", "#F2F0EA"), ("towel", "#F2E6C0")]


def laundry(coll):
    """Laundry on the front line (pegged, hanging): shirts with sleeves, towels over the edge, socks."""
    (ax, ay), (bx, by) = LINE
    y = ay - 0.35
    peg = mat("#C8A070", rough=0.7)
    for k, (kind, col) in enumerate(LAUNDRY):
        x = ax + 1.0 + k * (bx - ax - 2.0) / (len(LAUNDRY) - 1)
        g = empty(f"{P}wash{k}", (x, y, 2.2), coll=coll)
        m = mat(col, rough=0.8, noise=0.05)
        if kind == "shirt":
            box(f"{P}wash{k}_b", (0.62, 0.05, 0.7), (0, 0, -0.38), m, g, bevel=0.03, coll=coll)
            for sx in (-1, 1):
                box(f"{P}wash{k}_s{sx}", (0.2, 0.05, 0.42), (sx * 0.38, 0, -0.26), m, g, rot=(0, D(sx * 20), 0),
                    bevel=0.02, coll=coll)
            box(f"{P}wash{k}_c", (0.3, 0.06, 0.06), (0, 0, -0.04), mat(col, rough=0.8), g, bevel=0.01, coll=coll)
        elif kind == "towel":
            box(f"{P}wash{k}_b", (0.55, 0.05, 0.8), (0, 0, -0.41), m, g, bevel=0.02, coll=coll)
            box(f"{P}wash{k}_st", (0.55, 0.06, 0.06), (0, 0, -0.62), mat("#FFFFFF", rough=0.8), g, bevel=0, coll=coll)
        else:
            box(f"{P}wash{k}_b", (0.14, 0.05, 0.4), (0, 0, -0.2), m, g, bevel=0.02, coll=coll)
            box(f"{P}wash{k}_f", (0.14, 0.05, 0.16), (0.06, 0, -0.38), m, g, rot=(0, D(-40), 0), bevel=0.02,
                coll=coll)
        for sx in (-1, 1):
            box(f"{P}wash{k}_peg{sx}", (0.03, 0.04, 0.12), (sx * 0.2, 0, 0.0), peg, g, bevel=0, coll=coll)


def laundry_flap(f0, f1, amp=0.3, every=5, seed=1):
    """Wind in the laundry (swings about the line)."""
    r = random.Random(seed)
    for k in range(len(LAUNDRY)):
        g = bpy.data.objects.get(f"{P}wash{k}")
        if g is None:
            continue
        f, s = f0 + r.randint(0, 3), 1
        while f < f1 + 30:
            key(g, f, rot=(s * amp * r.uniform(0.6, 1.0), 0, 0))
            s = -s
            f += every


# =============================================================================== pond
def pond(coll):
    """Fishing pond: water ellipse, a mud rim with stones, reeds and cattails (merged), lily pads with pink
    flowers, a little dock, a rowboat on the shore, Roy's flat rock at FISH_SPOT, a sign 'FISHING POND'."""
    px, py, _ = POND
    a, b = POND_R
    w = cylinder(f"{P}pond_water", 1.0, 0.04, (px, py, 0.06), mat("#3E7AB0", rough=0.06, spec=0.9), None, verts=48,
                 coll=coll)
    w.scale = (a, b, 1)
    rim = cylinder(f"{P}pond_rim", 1.0, 0.03, (px, py, 0.025), mat("#6A5A40", rough=0.95, noise=0.2), None, verts=48,
                   coll=coll)
    rim.scale = (a + 1.0, b + 1.0, 1)
    r = random.Random(37)
    rk = mat("#8E8C86", rough=0.9, noise=0.25)
    for k in range(30):
        t = 2 * math.pi * k / 30 + r.uniform(-0.05, 0.05)
        x, y = px + math.cos(t) * (a + 0.7), py + math.sin(t) * (b + 0.7)
        if abs(x - FISH_SPOT[0]) < 1.6 and y > py:
            continue
        s = r.uniform(0.25, 0.5)
        box(f"{P}pond_st{k}", (s * 1.3, s, s * 0.6), (x, y, s * 0.25), rk, None, rot=(0, 0, r.uniform(0, 3)),
            bevel=s * 0.3, coll=coll)
    reeds = Geo()
    tops = Geo()
    for k in range(120):
        t = r.uniform(D(-40), D(120)) if k % 2 else r.uniform(D(150), D(230))
        rr = r.uniform(0.85, 1.05)
        x, y = px + math.cos(t) * a * rr, py + math.sin(t) * b * rr
        if abs(x - FISH_SPOT[0]) < 2.5 and y > py:
            continue
        h = r.uniform(0.9, 1.6)
        lx, ly = r.uniform(-0.08, 0.08), r.uniform(-0.08, 0.08)
        reeds.quad((x - 0.02, y, 0.0), (x + 0.02, y, 0.0), (x + 0.02 + lx, y + ly, h), (x - 0.02 + lx, y + ly, h))
        reeds.quad((x, y - 0.02, 0.0), (x, y + 0.02, 0.0), (x + lx, y + 0.02 + ly, h), (x + lx, y - 0.02 + ly, h))
        if k % 3 == 0:
            tops.prism(x + lx * 0.8, y + ly * 0.8, h * 0.78, 0.045, 0.22, n=6)
    reeds.obj(f"{P}pond_reeds", mat("#5A9A3A", rough=0.8), coll)
    tops.obj(f"{P}pond_cattails", mat("#6A4228", rough=0.8), coll)
    pad = mat("#3E8A3A", rough=0.6)
    for k in range(16):
        t = r.uniform(0, 6.28)
        rr = r.uniform(0.3, 0.8)
        x, y = px + math.cos(t) * a * rr, py + math.sin(t) * b * rr
        if y < py - 1.0 and abs(x - FISH_SPOT[0]) < 4.0:
            continue
        cylinder(f"{P}pad{k}", r.uniform(0.25, 0.4), 0.02, (x, y, 0.09), pad, None, verts=14, coll=coll)
        if k % 4 == 0:
            sphere(f"{P}padfl{k}", 0.09, (x + 0.05, y, 0.13), mat("#F28AB8", rough=0.5), None, segs=8, coll=coll)
    dk = PR.root_of(f"{P}dock", (px + 5.5, py - b - 1.6, 0.0), 0.0, coll=coll)
    for k in range(7):
        box(f"{P}dock_pl{k}", (1.4, 0.36, 0.08), (0, 0.4 * k, 0.32), wood("#9A7A58"), dk, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        for sy in (0, 1):
            box(f"{P}dock_post{sx}{sy}", (0.14, 0.14, 0.7), (sx * 0.62, sy * 2.4, 0.2), wood(WOOD_D), dk, bevel=0.02,
                coll=coll)
    bt = PR.root_of(f"{P}rowboat", (px - a - 1.2, py - 2.0, 0.0), D(70), coll=coll)
    box(f"{P}rowboat_hull", (1.2, 3.0, 0.45), (0, 0, 0.22), mat("#E8E2D2", rough=0.5), bt, bevel=0.18, coll=coll)
    box(f"{P}rowboat_in", (0.95, 2.6, 0.1), (0, 0, 0.42), wood("#9A7048"), bt, bevel=0.03, coll=coll)
    box(f"{P}rowboat_band", (1.24, 3.04, 0.08), (0, 0, 0.38), mat("#2E6AA8", rough=0.5), bt, bevel=0.03, coll=coll)
    fx_, fy_, _ = FISH_SPOT
    b1 = box(f"{P}fishrock", (1.6, 1.3, 0.34), (fx_, fy_, 0.17), rk, None, rot=(0, 0, D(8)), bevel=0.12, coll=coll)
    bumpy(b1, 0.02, 0.5)
    sg = PR.root_of(f"{P}fsign", (px + 9.5, py + b + 2.6, 0.0), D(-30), coll=coll)
    box(f"{P}fsign_post", (0.14, 0.14, 1.5), (0, 0.12, 0.75), wood(WOOD_D), sg, bevel=0.02, coll=coll)
    box(f"{P}fsign_board", (1.5, 0.1, 0.55), (0, 0.0, 1.35), wood("#7A4E2A"), sg, bevel=0.02, coll=coll)
    one_sided(decal(f"{P}fsign_face", f"{P}pondsign.png", (1.4, 0.5), (0, -0.06, 1.35), sg, coll=coll, rough=0.8))


# =============================================================================== interiors
def station_inside(coll):
    """Inside the ranger station (LOC_station): log walls, plank floor, a ceiling with a lamp, the back wall with
    the park map and a rainy window, the desk (radio set with dials, papers, a mug, a lamp), a chair, the wood
    stove with its pipe, a coat rack with a green jacket, a shelf. The south wall (camera side) is open."""
    ox, oy, _ = STATION_IN
    W, Dp, H = 10.0, 8.0, 3.6
    lw = logs("#9A6A40")
    box(f"{P}si_floor", (W, Dp, 0.1), (ox, oy, -0.04), wood("#A0703E", pscale=0.6), None, bevel=0, coll=coll)
    box(f"{P}si_ceil", (W + 0.4, Dp + 0.4, 0.12), (ox, oy, H + 0.06), wood("#B08A58", pscale=0.5), None, bevel=0,
        coll=coll)
    box(f"{P}si_back", (W, 0.3, H), (ox, oy + Dp / 2, H / 2), lw, None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{P}si_side{sx}", (0.3, Dp, H), (ox + sx * W / 2, oy, H / 2), lw, None, bevel=0, coll=coll)
    for k in range(3):
        box(f"{P}si_beam{k}", (W, 0.25, 0.25), (ox, oy - 2.5 + k * 2.5, H - 0.13), mat(WOOD_D, rough=0.8), None,
            bevel=0.03, coll=coll)
    box(f"{P}si_mapf", (2.0, 0.08, 1.4), (ox - 1.6, oy + Dp / 2 - 0.19, 2.15), wood(WOOD_D), None, bevel=0.03,
        coll=coll)
    one_sided(decal(f"{P}si_map", f"{P}parkmap.png", (1.84, 1.26), (ox - 1.6, oy + Dp / 2 - 0.25, 2.15), coll=coll,
                    rough=0.8))
    box(f"{P}si_winf", (1.5, 0.12, 1.5), (ox + 1.9, oy + Dp / 2 - 0.17, 2.0), mat("#F2ECDC", rough=0.5), None,
        bevel=0.03, coll=coll)
    decal(f"{P}si_window", f"{P}rainwin.png", (1.3, 1.3), (ox + 1.9, oy + Dp / 2 - 0.25, 2.0), coll=coll,
          emit_strength=0.8, rough=0.2)
    box(f"{P}si_winx", (0.06, 0.06, 1.3), (ox + 1.9, oy + Dp / 2 - 0.28, 2.0), mat("#F2ECDC"), None, bevel=0,
        coll=coll)
    dk = PR.root_of(f"{P}si_desk", (ox + 0.4, oy + 1.4, 0.0), 0.0, coll=coll)
    box(f"{P}si_desk_top", (2.4, 1.1, 0.08), (0, 0, 0.84), wood("#7A4A2A"), dk, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        box(f"{P}si_desk_ped{sx}", (0.55, 1.0, 0.8), (sx * 0.9, 0, 0.4), wood("#6A3E22"), dk, bevel=0.02, coll=coll)
    rd = PR.root_of(f"{P}si_radio", (-0.6, 0.25, 0.88), 0.0, parent=dk, coll=coll)
    box(f"{P}si_radio_b", (0.7, 0.4, 0.42), (0, 0, 0.21), mat("#5A6A5A", rough=0.5, metal=0.3), rd, bevel=0.03,
        coll=coll)
    box(f"{P}si_radio_f", (0.6, 0.02, 0.3), (0, -0.2, 0.22), mat("#2A2E2A", rough=0.5), rd, bevel=0, coll=coll)
    for k in range(3):
        cylinder(f"{P}si_radio_d{k}", 0.045, 0.04, (-0.18 + k * 0.18, -0.22, 0.14), mat("#C8C4B8", metal=0.6), rd,
                 rot=(D(90), 0, 0), verts=12, coll=coll)
    box(f"{P}si_radio_s", (0.4, 0.02, 0.08), (0, -0.215, 0.3), mat("#E8D890", emit="#F2E08A", emit_strength=0.8), rd,
        bevel=0, coll=coll)
    box(f"{P}si_mic", (0.08, 0.08, 0.16), (0.45, -0.05, 0.08), mat("#1A1A1E"), rd, bevel=0.02, coll=coll)
    for k in range(3):
        box(f"{P}si_paper{k}", (0.3, 0.4, 0.004), (0.35 + k * 0.05, -0.1, 0.885 + k * 0.004), mat("#F4F0E6"), dk,
            rot=(0, 0, D(8 * k)), bevel=0, coll=coll)
    cylinder(f"{P}si_mug", 0.06, 0.12, (0.85, -0.25, 0.94), mat("#E8E2D2", rough=0.4), dk, verts=12, coll=coll)
    cylinder(f"{P}si_lampb", 0.1, 0.04, (0.95, 0.3, 0.9), mat("#2E5A3A", rough=0.4), dk, verts=12, coll=coll)
    box(f"{P}si_lamps", (0.03, 0.03, 0.4), (0.95, 0.3, 1.1), mat("#C8A050", metal=0.8), dk, bevel=0, coll=coll)
    cylinder(f"{P}si_lamph", 0.16, 0.12, (0.95, 0.25, 1.3), mat("#2E5A3A", rough=0.4), dk, rot=(D(-20), 0, 0),
             verts=12, coll=coll)
    chair = PR.root_of(f"{P}si_chair", (ox + 0.4, oy + 2.4, 0.0), 0.0, coll=coll)
    box(f"{P}si_chair_s", (0.6, 0.55, 0.08), (0, 0, 0.5), wood("#8A5A34"), chair, bevel=0.02, coll=coll)
    box(f"{P}si_chair_b", (0.6, 0.08, 0.7), (0, 0.28, 0.9), wood("#8A5A34"), chair, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}si_chair_l{sx}{sy}", (0.06, 0.06, 0.5), (sx * 0.25, sy * 0.22, 0.25), mat(WOOD_D), chair,
                bevel=0, coll=coll)
    st = PR.root_of(f"{P}si_stove", (ox - 3.8, oy + 2.6, 0.0), 0.0, coll=coll)
    box(f"{P}si_stove_b", (0.9, 0.8, 0.9), (0, 0, 0.5), mat("#2A2A2E", rough=0.5, metal=0.4), st, bevel=0.04,
        coll=coll)
    box(f"{P}si_stove_door", (0.45, 0.03, 0.35), (0, -0.41, 0.5), mat("#E87A2A", emit="#FF8A30", emit_strength=1.2),
        st, bevel=0.01, coll=coll)
    cylinder(f"{P}si_stove_pipe", 0.11, 2.6, (0, 0.1, 2.25), mat("#2A2A2E", rough=0.5, metal=0.4), st, verts=12,
             coll=coll)
    rack = PR.root_of(f"{P}si_rack", (ox + 3.9, oy + 2.8, 0.0), 0.0, coll=coll)
    cylinder(f"{P}si_rack_p", 0.05, 1.9, (0, 0, 0.95), mat(WOOD_D), rack, verts=8, coll=coll)
    for k in range(4):
        a = k * math.pi / 2
        PR.tube(f"{P}si_rack_h{k}", (0, 0, 1.75), (math.cos(a) * 0.25, math.sin(a) * 0.25, 1.85), 0.025,
                mat(WOOD_D), rack, coll, verts=5)
        PR.tube(f"{P}si_rack_f{k}", (0, 0, 0.1), (math.cos(a) * 0.35, math.sin(a) * 0.35, 0.0), 0.04, mat(WOOD_D),
                rack, coll, verts=5)
    box(f"{P}si_rack_coat", (0.55, 0.25, 0.9), (0.1, -0.1, 1.3), mat("#3E5A3A", rough=0.8), rack, bevel=0.08,
        coll=coll)
    sh = PR.root_of(f"{P}si_shelf", (ox - 3.2, oy + Dp / 2 - 0.35, 0.0), 0.0, coll=coll)
    for k in range(3):
        box(f"{P}si_shelf_b{k}", (1.6, 0.35, 0.05), (0, 0, 0.6 + k * 0.6), wood("#8A5A34"), sh, bevel=0, coll=coll)
    PR.binoculars(f"{P}si_bino", sh, (-0.4, 0.0, 1.32), (0, 0, D(20)), s=1.0, coll=coll)
    box(f"{P}si_aid", (0.35, 0.22, 0.25), (0.3, 0.0, 0.75), mat("#E8E2D2", rough=0.4), sh, bevel=0.03, coll=coll)
    box(f"{P}si_aidx", (0.12, 0.01, 0.04), (0.3, -0.115, 0.75), mat("#C8302A"), sh, bevel=0, coll=coll)
    for k in range(4):
        box(f"{P}si_book{k}", (0.08, 0.25, 0.3), (-0.6 + k * 0.1, 0.0, 1.97), mat(["#B8302A", "#2E5A8A", "#E8C048",
                                                                                   "#3E6A44"][k]),
            sh, bevel=0.01, coll=coll)
    box(f"{P}si_rug", (3.0, 2.0, 0.02), (ox + 0.4, oy - 0.4, 0.02), mat("#8A3A2A", rough=0.9, noise=0.1), None,
        bevel=0, coll=coll)
    C.area(f"{P}si_light", (ox, oy, H - 0.3), (0, 0, 0), 420, "#FFE8C8", size=4.0)
    C.point(f"{P}si_lampl", (ox + 1.35, oy + 1.6, 1.4), 40, "#FFD890", radius=0.2)


def campaign_hat_geo(name, S=1.0, parent=None, coll=None, col="#B8925A", band="#5A3A1E", burnt=False):
    """The ranger's flat-brimmed 'campaign' hat (Montana peak): wide flat round brim, a crown rising to a
    four-dented peak, a leather band with a little buckle. Its origin is the centre of the brim (put it at the
    top of the forehead). burnt = a black burn hole with a charred ring on the crown (the museum hat)."""
    root = empty(name, (0, 0, 0), parent, coll)
    felt = mat(col, rough=0.75, noise=0.08)
    dark = mat("#8A6A3E", rough=0.8)
    brim = cylinder(f"{name}_brim", 0.54 * S, 0.03 * S, (0, 0, 0.0), felt, root, verts=32, coll=coll)
    brim.scale = (1.0, 1.06, 1.0)
    cylinder(f"{name}_brimedge", 0.545 * S, 0.012 * S, (0, 0, -0.014 * S), dark, root, verts=32, coll=coll).scale = \
        (1.0, 1.06, 1.0)
    box(f"{name}_band", (0.64 * S, 0.6 * S, 0.09 * S), (0, 0, 0.06 * S), mat(band, rough=0.6), root, bevel=0.02 * S,
        coll=coll)
    box(f"{name}_buckle", (0.06 * S, 0.02 * S, 0.06 * S), (0.18 * S, -0.305 * S, 0.06 * S), mat("#C8A050", metal=0.7),
        root, bevel=0, coll=coll)
    box(f"{name}_crownlow", (0.62 * S, 0.58 * S, 0.12 * S), (0, 0, 0.15 * S), felt, root, bevel=0.03 * S, coll=coll)
    pk = cone(f"{name}_peak", 0.43 * S, 0.3 * S, (0, 0, 0.36 * S), felt, root, rot=(0, 0, D(45)), verts=4, coll=coll)
    pk.scale = (1.0, 0.94, 1.0)
    for k in range(4):                                               # the four dents (darker creases)
        a = k * math.pi / 2
        box(f"{name}_dent{k}", (0.03 * S, 0.12 * S, 0.16 * S), (math.cos(a) * 0.15 * S, math.sin(a) * 0.15 * S,
                                                                 0.33 * S), dark, root,
            rot=(math.sin(a) * D(32), -math.cos(a) * D(32), a + math.pi / 2), bevel=0, coll=coll)
    if burnt:
        decal(f"{name}_burn", f"{P}burn.png", (0.2 * S, 0.2 * S), (0.06 * S, -0.205 * S, 0.33 * S), root,
              rot=(D(-45), 0, 0), coll=coll)
    return root


def museum(coll):
    """The museum hall (LOC_museum): light blue-grey walls, a warm wooden floor, a ceiling with spot lights; the
    glass case (wooden pedestal, glass, brass corners) with the two ranger hats on stands, one with a burn hole,
    the brass plaque; the big red record book open on a lectern; the '7x' poster and two framed pictures on the
    back wall; a rope barrier on brass posts; a bench. The south wall (camera side) is open."""
    ox, oy, _ = MUSEUM
    W, Dp, H = 16.0, 12.0, 4.6
    wall = mat("#AEBCCB", rough=0.9, noise=0.05)                     # mid blue-grey: a lighter wall burnt out
    box(f"{P}mu_floor", (W, Dp, 0.1), (ox, oy, -0.04), wood("#B07A48", pscale=0.7), None, bevel=0, coll=coll)
    box(f"{P}mu_ceil", (W + 0.4, Dp + 0.4, 0.12), (ox, oy, H + 0.06), mat("#BCC2CC", rough=0.9), None, bevel=0,
        coll=coll)
    box(f"{P}mu_back", (W, 0.3, H), (ox, oy + Dp / 2, H / 2), wall, None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{P}mu_side{sx}", (0.3, Dp, H), (ox + sx * W / 2, oy, H / 2), wall, None, bevel=0, coll=coll)
    box(f"{P}mu_skirt", (W, 0.06, 0.2), (ox, oy + Dp / 2 - 0.18, 0.1), mat("#6A4A2E"), None, bevel=0, coll=coll)
    box(f"{P}mu_band", (W, 0.04, 0.5), (ox, oy + Dp / 2 - 0.17, 3.4), mat("#2E4A6A", rough=0.6), None, bevel=0,
        coll=coll)
    box(f"{P}mu_posterf", (1.4, 0.08, 1.8), (ox + 3.2, oy + Dp / 2 - 0.19, 2.0), wood(WOOD_D), None, bevel=0.03,
        coll=coll)
    one_sided(decal(f"{P}mu_poster", f"{P}poster.png", (1.2, 1.6), (ox + 3.2, oy + Dp / 2 - 0.25, 2.0), coll=coll,
                    rough=0.8))
    for k, (dx, png) in enumerate(((-3.6, "pic_tower"), (-1.6, "pic_truck"))):
        box(f"{P}mu_picf{k}", (0.95, 0.08, 0.75), (ox + dx, oy + Dp / 2 - 0.19, 2.2), mat("#C8A050", metal=0.5,
                                                                                         rough=0.4),
            None, bevel=0.02, coll=coll)
        one_sided(decal(f"{P}mu_pic{k}", f"{P}{png}.png", (0.8, 0.6), (ox + dx, oy + Dp / 2 - 0.25, 2.2), coll=coll,
                        rough=0.8))
    cx, cy, _ = CASE                                                 # the glass case
    cs = PR.root_of(f"{P}case", (cx, cy, 0.0), 0.0, coll=coll)
    box(f"{P}case_ped", (1.8, 1.0, 1.0), (0, 0, 0.5), wood("#5E3A22", pscale=0.4), cs, bevel=0.04, coll=coll)
    box(f"{P}case_top", (1.9, 1.1, 0.08), (0, 0, 1.04), wood("#4A2E1A"), cs, bevel=0.02, coll=coll)
    box(f"{P}case_floor", (1.7, 0.9, 0.04), (0, 0, 1.09), mat("#2E3A5A", rough=0.9), cs, bevel=0, coll=coll)
    gls = mat("#DDEEFF", rough=0.08, spec=0.4, alpha=0.1)            # faint glass: no glare from the lamps
    box(f"{P}case_glass", (1.76, 0.96, 0.86), (0, 0, 1.52), gls, cs, bevel=0.01, coll=coll)
    brass = mat("#C8A050", metal=0.7, rough=0.3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}case_edge{sx}{sy}", (0.04, 0.04, 0.88), (sx * 0.88, sy * 0.48, 1.52), brass, cs, bevel=0,
                coll=coll)
    for k, (dx, burnt) in enumerate(((-0.42, False), (0.42, True))):
        cylinder(f"{P}case_stand{k}", 0.06, 0.32, (dx, 0.0, 1.27), brass, cs, verts=10, coll=coll)
        cylinder(f"{P}case_head{k}", 0.17, 0.1, (dx, 0.0, 1.45), mat("#2E3A5A", rough=0.8), cs, verts=16, coll=coll)
        h = campaign_hat_geo(f"{P}case_hat{k}", 0.62, cs, coll, burnt=burnt)
        h.location = (dx, 0.0, 1.5)
        h.rotation_euler = (D(-6), 0, D(-12 if k == 0 else 14))
    one_sided(decal(f"{P}case_plaque", f"{P}plaque.png", (0.6, 0.24), (0, -0.52, 0.72), cs, coll=coll, rough=0.5))
    for k, (dx, dy) in enumerate(((-1.6, -1.3), (1.6, -1.3), (-1.6, 1.0), (1.6, 1.0))):   # rope barrier
        cylinder(f"{P}rope_post{k}", 0.05, 0.95, (cx + dx, cy + dy, 0.47), brass, None, verts=10, coll=coll)
        sphere(f"{P}rope_ball{k}", 0.07, (cx + dx, cy + dy, 0.98), brass, None, segs=10, coll=coll)
        cylinder(f"{P}rope_foot{k}", 0.18, 0.05, (cx + dx, cy + dy, 0.03), brass, None, verts=14, coll=coll)
    rope = mat("#B8202A", rough=0.6)
    PR.tube(f"{P}rope_f", (cx - 1.6, cy - 1.3, 0.9), (cx + 1.6, cy - 1.3, 0.9), 0.025, rope, None, coll, verts=6)
    for sx in (-1, 1):
        PR.tube(f"{P}rope_s{sx}", (cx + sx * 1.6, cy - 1.3, 0.9), (cx + sx * 1.6, cy + 1.0, 0.9), 0.025, rope, None,
                coll, verts=6)
    lx, ly, _ = LECTERN                                              # the record book on its lectern
    lc = PR.root_of(f"{P}lect", (lx, ly, 0.0), D(-10), coll=coll)
    box(f"{P}lect_post", (0.3, 0.3, 1.05), (0, 0, 0.52), wood("#5E3A22"), lc, bevel=0.03, coll=coll)
    box(f"{P}lect_foot", (0.8, 0.6, 0.08), (0, 0, 0.04), wood("#4A2E1A"), lc, bevel=0.02, coll=coll)
    tp = empty(f"{P}lect_top", (0, 0, 1.1), lc, coll)
    tp.rotation_euler = (D(24), 0, 0)                               # back edge up: the page faces the reader
    box(f"{P}lect_board", (1.1, 0.75, 0.06), (0, 0, 0), wood("#6A4224"), tp, bevel=0.02, coll=coll)
    box(f"{P}book_cov", (1.0, 0.66, 0.03), (0, 0, 0.05), mat("#B8201E", rough=0.5), tp, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{P}book_pages{sx}", (0.47, 0.62, 0.06), (sx * 0.245, 0, 0.09), mat("#F6F0E0", rough=0.8), tp,
            bevel=0.01, coll=coll)                       # flat: tilted page blocks poked up through the page image
    decal(f"{P}book_page", f"{P}book_page.png", (0.94, 0.59), (0, 0, 0.132), tp, rot=(D(-90), 0, 0), coll=coll,
          rough=0.8)                                     # 1.2 cm above the pages (no z-fighting)
    bk = PR.root_of(f"{P}bigbook", (lx - 0.8, ly + 1.0, 0.0), D(12), coll=coll)    # a closed copy standing up
    box(f"{P}bigbook_b", (0.8, 0.22, 1.05), (0, 0, 0.53), mat("#B8201E", rough=0.5), bk, bevel=0.03, coll=coll)
    box(f"{P}bigbook_pg", (0.74, 0.2, 1.0), (0, 0.02, 0.53), mat("#F6F0E0", rough=0.8), bk, bevel=0.01, coll=coll)
    one_sided(decal(f"{P}bigbook_cover", f"{P}book_cover.png", (0.76, 0.99), (0, -0.125, 0.53), bk, coll=coll,
                    rough=0.5))
    PR.bench(f"{P}mu_bench", (ox + 4.6, oy - 1.0, 0.0), D(-90), coll)
    PR.plant_pot(f"{P}mu_plant", (ox - 6.8, oy + 4.8, 0.0), s=1.3, coll=coll, seed=4)
    PR.plant_pot(f"{P}mu_plant2", (ox + 6.8, oy + 4.8, 0.0), s=1.1, coll=coll, seed=5)
    # ceiling lamps (area lights pointing down). The back pair hung 0.85 m from the back wall at 260 W and burnt its
    # upper half to pure white (shots 25, 26: 11-13 % of the image); now 3.35 m from the wall, weaker.
    for k, (dx, dy, pw) in enumerate(((-3.0, 1.0, 200), (1.5, 1.0, 200), (-3.0, 2.5, 160), (3.5, 2.5, 160))):
        C.area(f"{P}mu_spot{k}", (ox + dx, oy + dy, H - 0.2), (0, 0, 0), pw, "#FFF0DC", size=2.0)
    C.area(f"{P}mu_light", (ox, oy - 1.0, H - 0.3), (0, 0, 0), 260, "#FFF4E8", size=6.0)


# =============================================================================== storm effects (for the shots)
def bolt(name, top, bottom, f0, seed=1, width=0.12, branches=2, segs=9, flicker=True, light=True, glow=True,
         light_w=1500.0):
    """A lightning bolt: a bright zig-zag of white emissive tubes with a pale blue glow sleeve and side branches,
    from `top` (in the cloud) to `bottom` (the hit), visible from f0 for 4 frames with a double flicker (on, on,
    off, on, on); a point light 2 m above the hit for the same 4 frames (light: kept moderate, a 60 kW lamp 2 m above
    Roy's hat burnt the whole frame white for 8 frames). Returns the root (hidden before and after)."""
    r = random.Random(seed)
    root = empty(name, tuple(bottom))
    core = mat("#FFFFFF", rough=0.5, emit="#EAF6FF", emit_strength=40.0, name="bolt_core")
    halo = C.flat("#A8DCFF", alpha=0.35, strength=4.0, name="bolt_glow")
    L = math.dist(top, bottom)
    pts = [tuple(top)]
    for k in range(1, segs):
        t = k / segs
        p = [top[i] + (bottom[i] - top[i]) * t for i in range(3)]
        j = L * 0.07 * (1.0 if k % 2 else -1.0) * r.uniform(0.5, 1.2)
        pts.append((p[0] + j * r.uniform(0.4, 1.0), p[1] + j * r.uniform(-0.6, 0.6), p[2]))
    pts.append(tuple(bottom))
    rel = [(p[0] - bottom[0], p[1] - bottom[1], p[2] - bottom[2]) for p in pts]
    for k in range(len(rel) - 1):
        w = width * (1.0 + 0.6 * (1 - k / len(rel)))
        PR.tube(f"{name}_c{k}", rel[k], rel[k + 1], w, core, root, None, verts=6)
        if glow:
            PR.tube(f"{name}_g{k}", rel[k], rel[k + 1], w * 3.2, halo, root, None, verts=8)
    for b in range(branches):
        k0 = r.randint(2, max(2, len(rel) - 4))
        p = rel[k0]
        side = r.choice((-1, 1))
        for j in range(3):
            q = (p[0] + side * L * 0.06 * r.uniform(0.6, 1.2), p[1] + r.uniform(-1, 1) * L * 0.03,
                 p[2] - L * 0.07 * r.uniform(0.6, 1.0))
            PR.tube(f"{name}_b{b}{j}", p, q, width * 0.55, core, root, None, verts=5)
            p = q
    for o in [root] + list(root.children):
        if hasattr(o, "visible_shadow"):
            o.visible_shadow = False
    key_visible(root, 0, False)
    key_visible(root, max(1, f0), True)
    if flicker:
        key_visible(root, f0 + 2, False)
        key_visible(root, f0 + 3, True)
    key_visible(root, f0 + 5, False)
    if light:
        lt = C.point(f"{name}_light", tuple(bottom[:2]) + (bottom[2] + 2.0,), 0, "#DDEEFF", radius=1.0)
        for f, e in ((f0 - 1, 0), (f0, light_w), (f0 + 1, light_w * 0.3), (f0 + 2, light_w * 0.15),
                     (f0 + 3, light_w * 0.6), (f0 + 4, light_w * 0.2), (f0 + 5, 0)):
            C.key_light_energy(lt, max(0, f), e)
    return root


def flash(cam, f0, peak=0.45, dur=4, color="#FFFFFF"):
    """White pop over the whole frame (a plane just in front of the lens): peak on f0, a dip, a second smaller peak,
    gone after `dur` frames (3-4: a pop, not a white-out; peak <= 0.5 so the figure stays visible through it)."""
    lens = cam.data.lens
    dist = 0.25
    hh = dist * 18 / lens * 1.15
    dur = max(3, int(dur))
    m = C.flat(color, alpha=0.999, strength=1.0, name=f"flash_{f0}_{peak}")
    b = box(f"flash{f0}", (2 * hh, 0.001, 2 * hh), (0, 0, -dist), m, cam, rot=(D(-90), 0, 0), bevel=0, shadow=False)
    key_visible(b, 0, False)
    key_visible(b, max(1, f0 - 1), True)
    C.key_flat(m, max(1, f0 - 1), alpha=0.0)
    C.key_flat(m, max(1, f0), alpha=peak)
    C.key_flat(m, f0 + 1, alpha=peak * 0.25)
    C.key_flat(m, f0 + 2, alpha=peak * 0.55)
    C.key_flat(m, f0 + dur, alpha=0.0)
    key_visible(b, f0 + dur + 1, False)
    return b


def sky_flash(f0, k=2.0):
    """The whole scene lights up: sun, fill and sky strength jump (twice, on f0 and f0 + 2) and are back on f0 + 4
    (k = sun / fill factor; the sky gets half of the jump)."""
    O = bpy.data.objects
    for nm in ("Sun", "Fill"):
        lt = O.get(nm)
        if lt is None:
            continue
        e0 = float(lt.data.energy)
        for f, kk in ((f0 - 1, 1.0), (f0, k), (f0 + 1, 1.2), (f0 + 2, 1.0 + (k - 1.0) * 0.6), (f0 + 4, 1.0)):
            C.key_light_energy(lt, max(0, f), e0 * kk)
    w = bpy.context.scene.world
    if w is not None and w.node_tree is not None:
        bg = w.node_tree.nodes.get("Background")
        if bg is not None:
            s = bg.inputs["Strength"]
            s0 = float(s.default_value)
            ks = 1.0 + (k - 1.0) * 0.5
            for f, kk in ((f0 - 1, 1.0), (f0, ks), (f0 + 1, 1.1), (f0 + 2, 1.0 + (ks - 1.0) * 0.6), (f0 + 4, 1.0)):
                s.default_value = s0 * kk
                s.keyframe_insert("default_value", frame=max(0, f))


def strike(name, cam, hit, f0, top=None, seed=1, width=0.12, wave=True, shake=0.06, peak=0.45, sparks=True,
           ground=0.06):
    """A full lightning strike on `hit` (world point) at frame f0: the bolt from the cloud (top, default 34 m
    above), a short white pop on the lens (4 frames), the whole sky lighting up, a shockwave ring ON THE GROUND
    (z = ground; a ring in mid-air at chest height read as a white stripe across the frame), sparkles and a camera
    shake. Call it AFTER the camera exists. Returns the bolt root."""
    top = top or (hit[0] + 3.0, hit[1] + 6.0, hit[2] + 34.0)
    b = bolt(name, top, hit, f0, seed=seed, width=width)
    flash(cam, f0, peak=peak)
    sky_flash(f0)
    if wave:
        FX.shockwave((hit[0], hit[1], ground), f0, dur=10, r_max=5.0, color="#CFF4FF", rings=2, alpha=0.45)
    if sparks:
        FX.sparkles((hit[0], hit[1], hit[2] + 0.2), f0, n=14, spread=1.0, color="#E8FAFF", seed=seed, dur=14,
                    size=0.07)
    tg = bpy.data.objects.get("Cam_target")
    if tg is not None and shake:
        K.shake(tg, f0, f0 + 9, amp=shake, freq=12)
    return b


def storm_cloud(name, loc, s=1.0, seed=0, face=None, col="#4A5266", rot_z=0.0):
    """Dark thunder cloud: lumpy flattened balls (light emission so it never turns black), optionally with a
    cartoon face (face = 'mean' or 'grin'; decals rs_cloud_<expr>.png on the -Y side, both kept: switch with
    cloud_face()). Returns the root; root['faces'] holds the face decal names."""
    r = random.Random(seed)
    root = empty(name, tuple(loc))
    root.rotation_euler = (0, 0, rot_z)
    m = mat(col, rough=0.95, emit=col, emit_strength=0.25, name=f"storm_{col}")
    md = mat("#3A4052", rough=0.95, emit="#3A4052", emit_strength=0.15, name="storm_dark")
    for k, (dx, dy, dz, rr) in enumerate(((0, 0, 0, 3.2), (2.8, 0.4, -0.4, 2.4), (-2.9, 0.3, -0.5, 2.5),
                                          (1.2, 0.8, 1.6, 2.3), (-1.4, 0.6, 1.4, 2.2), (4.6, 0.6, -1.0, 1.7),
                                          (-4.7, 0.5, -1.1, 1.7), (0.2, -0.2, -1.6, 2.6))):
        sp = sphere(f"{name}_b{k}", rr * s * r.uniform(0.9, 1.1), (dx * s, dy * s, dz * s), md if k == 7 else m, root,
                    segs=14)
        sp.scale = (1.15, 0.85, 0.78)
        bumpy(sp, 0.25 * s, 0.8)
        if hasattr(sp, "visible_shadow"):
            sp.visible_shadow = False
    root["faces"] = ""
    if face:
        names = []
        for e in ("mean", "grin"):
            d = decal(f"{name}_face_{e}", f"{P}cloud_{e}.png", (4.0 * s, 2.5 * s), (0.0, -2.75 * s, 0.3 * s), root,
                      rough=0.6, emit_strength=0.3)
            key_visible(d, 0, e == face)
            names.append(d.name)
        root["faces"] = ",".join(names)
    return root


def cloud_face(cloud, f, expr):
    """Switches the cloud's face (mean | grin) from frame f."""
    for nm in (cloud.get("faces", "") or "").split(","):
        d = bpy.data.objects.get(nm)
        if d is not None:
            key_visible(d, max(1, f), nm.endswith(expr))


def cloud_rumble(cloud, frames, power=8000):
    """Lightning flickering inside the cloud: a point light that pulses on the given frames."""
    lt = C.point(f"{cloud.name}_rumble", (0, 0, 0), 0, "#DDEEFF", radius=2.0, parent=cloud)
    C.key_light_energy(lt, 0, 0)
    for f in frames:
        C.key_light_energy(lt, max(1, f - 1), 0)
        C.key_light_energy(lt, max(1, f), power)
        C.key_light_energy(lt, f + 3, 0)
    return lt


def rain(center, size=30.0, count=1600, f0=1):
    """Light rain around center (thin streaks falling in a loop, kit core.rain)."""
    return C.rain(center=(center[0], center[1], 0.0), size=size, count=count, f_start=f0, slant=0.2)


def soot_puff(prefix, loc, f0, n=7, col="#4A4A50", size=0.11, rise=1.1, seed=1):
    """Dark smoke balls (alpha 0.4, <= 0.12 m) popping, rising and vanishing: after a strike, the burnt hair."""
    r = random.Random(seed)
    m = mat(col, rough=1.0, alpha=0.4, emit=col, emit_strength=0.2, name=f"soot_{col}")
    out = []
    for k in range(n):
        fs = f0 + k
        q = (loc[0] + r.uniform(-0.15, 0.15), loc[1] + r.uniform(-0.15, 0.15), loc[2])
        s = sphere(f"{prefix}{k}", size * r.uniform(0.7, 1.0), q, m, None, segs=8)
        if hasattr(s, "visible_shadow"):
            s.visible_shadow = False
        key_visible(s, 0, False)
        key_visible(s, max(1, fs), True)
        key(s, fs, loc=q, scale=(0.5, 0.5, 0.5))
        key(s, fs + 14, loc=(q[0] + r.uniform(-0.3, 0.3), q[1] + r.uniform(-0.3, 0.3), q[2] + rise * r.uniform(0.7, 1.2)),
            scale=(1.5, 1.5, 1.5))
        key_visible(s, fs + 16, False)
        out.append(s)
    return out


def flame(name, parent, loc, f0, f1, s=1.0, seed=1):
    """A small cartoon flame (three emissive cones: red, orange, yellow) flickering from f0 to f1, then gone."""
    r = random.Random(seed)
    root = empty(name, tuple(loc), parent)
    for k, (col, rr, h, dx) in enumerate((("#E8401E", 0.12, 0.42, 0.0), ("#FF8A1E", 0.1, 0.34, 0.04),
                                          ("#FFE04A", 0.06, 0.24, -0.02))):
        c = cone(f"{name}_c{k}", rr * s, h * s, (dx * s, -0.01 * k, h * s / 2), mat(col, emit=col,
                                                                                    emit_strength=6.0),
                 root, verts=8)
        if hasattr(c, "visible_shadow"):
            c.visible_shadow = False
    lt = C.point(f"{name}_light", (0, -0.2, 0.2), 0, "#FF9A40", radius=0.2, parent=root)
    key_visible(root, 0, False)
    key_visible(root, max(1, f0), True)
    key_visible(root, f1, False)
    f = f0
    while f <= f1:
        k = r.uniform(0.8, 1.25)
        key(root, f, scale=(k * 0.95, k * 0.95, k * r.uniform(0.9, 1.3)), rot=(0, r.uniform(-0.15, 0.15), 0))
        C.key_light_energy(lt, f, 60 * k)
        f += 2
    C.key_light_energy(lt, f1, 0)
    return root


# =============================================================================== far away and sky
def ridges(coll):
    """Rings of forested ridges (the Blue Ridge and the far valley walls): heightfield meshes, greener and
    covered with little trees when near, bluer when far."""
    r = random.Random(41)
    specs = []
    for k in range(7):                                               # north, behind the lookout
        specs.append((D(45 + k * 15 + r.uniform(-5, 5)), r.uniform(360, 620), 0.0, r.uniform(55, 110)))
    for k, a in enumerate((-12.0, 6.0, 174.0, 192.0)):               # the ridge continuing east and west
        specs.append((D(a + r.uniform(-4, 4)), r.uniform(300, 420), -VALLEY_D * 0.3, r.uniform(60, 95)))
    for k in range(9):                                               # across the valley (south)
        specs.append((D(200 + k * 17.5 + r.uniform(-5, 5)), r.uniform(560, 880), -VALLEY_D, r.uniform(140, 230)))
    trees = Geo()
    tm = mat("#2E5E40", rough=0.9, noise=0.12)
    for k, (a, rad, base, h) in enumerate(specs):
        cx, cy = math.cos(a) * rad, math.sin(a) * rad
        L, Wd = r.uniform(340, 560), r.uniform(150, 230)
        ang = a + math.pi / 2 + r.uniform(-0.25, 0.25)
        col = "#3E6E4E" if rad < 450 else ("#557A88" if rad < 680 else "#7890B4")
        ph = r.uniform(0, 6.28)

        def hgt(u, v, h=h, ph=ph):
            env = max(0.0, 1.0 - abs(u) ** 3)
            return h * max(0.0, 1.0 - v * v) ** 1.3 * env * (0.78 + 0.22 * math.cos(u * 3.1 + ph)) * \
                (1.0 + 0.1 * math.sin(u * 9.0 + ph * 2))
        g = Geo()
        nu, nv = 26, 10
        ca, sa = math.cos(ang), math.sin(ang)
        for j in range(nv + 1):
            v = -1.0 + 2.0 * j / nv
            for i in range(nu + 1):
                u = -1.0 + 2.0 * i / nu
                lx, ly = u * L / 2, v * Wd / 2
                g.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, base - 4.0 + hgt(u, v)))
        for j in range(nv):
            for i in range(nu):
                a0 = j * (nu + 1) + i
                g.f.append((a0, a0 + 1, a0 + 1 + nu + 1, a0 + nu + 1))
        g.obj(f"{P}ridge{k}", mat(col, rough=0.95, noise=0.18), coll)
        if rad < 560:
            for t in range(170):
                u, v = r.uniform(-0.9, 0.9), r.uniform(-0.85, 0.85)
                z = base - 4.0 + hgt(u, v)
                if z < base + 2:
                    continue
                lx, ly = u * L / 2, v * Wd / 2
                s = r.uniform(4.0, 6.5)
                trees.cone(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z - 1.0, s * 0.8, s * 1.8, n=6)
    trees.obj(f"{P}ridge_trees", tm, coll)


def sky_bits(coll):
    K.clouds(coll, center=(0, 0), seed=7, n=22, rmin=240, rmax=560, zmin=90, zmax=160)
    PR.bird_flock(f"{P}birds", (-40.0, 60.0, 34.0), coll, n=6, seed=4, f_end=600)
    PR.bird_flock(f"{P}birds2", (80.0, -60.0, 26.0), coll, n=5, seed=9, f_end=600)


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (called by build_world.py --world blitz_ranger)."""
    sc = bpy.context.scene
    K.sky(sc)
    coll = coll or C.collection("LOC_park")
    terrain(coll)
    forest(coll)
    near_trees(coll)
    shrubs(coll)
    road(coll)
    park_sign(coll)
    lookout(coll)
    station(coll)
    truck(f"{P}truck", TRUCK_PARK, 0.0, coll)
    house(coll)
    pond(coll)
    ridges(coll)
    sky_bits(coll)
    station_inside(C.collection("LOC_station"))
    museum(C.collection("LOC_museum"))
    mood("day")
    K.only("LOC_park")
    print("BLITZ RANGER:", len(bpy.data.objects), "objects")
    return coll
