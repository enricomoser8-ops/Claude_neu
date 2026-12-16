"""KOLUMBUS 1492: a Spanish port town around 1490 with its university, the harbour with the caravel, the vaulted
hall of the scholars, the small study of a writer in 1828, a Greek terrace by the sea, the hold of the caravel and
the tropical island beach. World of videos/10-kolumbus ("Kolumbus wollte nie beweisen, dass die Erde rund ist").

Layout (x = east, y = north; 1 unit = 1 m; characters stand at GZ):
- LOC_ko_town (around the origin): the PLAZA (cobbles, x -16..16, y -18..10) with the FOUNTAIN, the BOOK STALL
  (BÜCHER board) and the LECTERN with the open old book (ko_book: picture of scholars laughing at Kolumbus) facing
  south, orange trees in planters, fruit stalls, benches, barrels. The UNIVERSITY closes the plaza in the north
  (front at y = UNI_Y facing south: arcade, portal, the UNIVERSITÄT board over it, the carved upper front with a
  rose window, a red tiled roof). The BELL TOWER (landmark, TOWER, about 34 m, belfry, no cross) stands north-east
  of the plaza. Whitewashed houses with balconies and shutters line the plaza (west row faces east, east row
  faces west, south row faces north). The HARBOUR lies north-east: the quay edge along x at y = QUAY_Y (the sea
  north of it at SEA_Z), warehouses facing the water, crates, barrels, bollards, rowing boats, the HAFEN board,
  the CARAVEL ko_car moored along the quay (bow east) and a second smaller ship further out. South of the town the
  hills climb (far houses, windmills); across the bay the far shore. Clouds.
- LOC_ko_hall (x = HX): the vaulted university hall: tiled floor, pilasters and ribs, tall bright windows in the
  west wall, bookshelves, the long TABLE (globe, plain map, books, candles, chairs) and the big SEA CHART in a
  wooden frame on the north wall (ko_chart: SPANIEN right = east, ASIEN left = west, a dashed route westwards).
- LOC_ko_study (x = SX): the writer's study of 1828: green striped wallpaper, a standing DESK with candle, ink and
  paper, a side table for the finished pages, a bookshelf, an evening window.
- LOC_ko_greek (x = GRX): the marble terrace of the old Greeks high above a blue sea: a colonnade with an
  architrave, an olive tree, a stone bench, islands on the horizon.
- LOC_ko_hold (x = HOLDX): the hold of the caravel: curved plank walls, beams, the bright hatch, barrels, crates,
  rope, a hammock, a swinging lantern (the shots add the opened barrel and the bread sack).
- LOC_ko_isle (x = IX): the tropical coast: turquoise shallows, a long white beach, palms, jungle and green hills
  that go on and on (a whole continent), rocks, a rowing boat on the sand; the sea caravel ko_sc (movable: ship_at,
  ship_sail).
Moods: "town", "hall", "study", "greek", "hold", "tropic". No flags, no banners, no crosses on sails, no weapons,
no symbols; text only on the short German boards of make_textures_kolumbus.py (one-sided).

    blender -b --factory-startup -P tools/blender/build_world.py -- --world kolumbus1492 --out assets/blender/kolumbus1492.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, key, smooth, linear, _link
from .rig import frustum, bumpy
from .tex import decal

D = math.radians
P = "ko_"                                   # prefix of every object and texture of this world
GZ = 0.02                                   # where feet stand (just above the ground decals, all <= 0.016)
LOC_TOWN, LOC_HALL, LOC_STUDY = "LOC_ko_town", "LOC_ko_hall", "LOC_ko_study"
LOC_GREEK, LOC_HOLD, LOC_ISLE = "LOC_ko_greek", "LOC_ko_hold", "LOC_ko_isle"

# ------------------------------------------------------------------ the town
SEA_Z = -0.7                                # the water (the quay and the plaza are at z = 0)
QUAY_Y = 34.0                               # the quay edge (the sea north of it)
UNI_Y = 10.0                                # the university front (faces south), x -9..9
TOWER = (13.0, 15.0)                        # the bell tower (5 x 5 m, TOWER_H high)
TOWER_H = 34.0
FOUNTAIN = (2.5, -3.0)
STALL = (-7.4, 2.4)                         # the book stall (front faces south)
LECTERN = (-4.9, 1.2)                       # the lectern with the open book (faces south)
BOOK_TILT = 35.0                            # the book's face leans back by this many degrees
BOOK = (LECTERN[0], LECTERN[1] - 0.06, 1.34)  # centre of the open book (1.0 x 0.66 m)
CARAVEL = (40.0, 40.4)                      # the caravel at the quay (bow east, hull side at y = 37.4)
CARAVEL_ROT = D(90)
KOL_QUAY = (40.0, 31.2, GZ)                 # where Kolumbus stands on the quay (the caravel behind him)
# ------------------------------------------------------------------ the caravel (local: bow towards -Y)
DECK_Z = 2.2                                # deck height above the waterline (the ship root sits at SEA_Z)
MAIN_MAST = (0.0, 0.8)                      # main mast (local x, y)
NEST_Z = DECK_Z + 13.6                      # floor of the crow's nest (local z)
SHIP_LEN = 22.0

# ------------------------------------------------------------------ interiors
HX = 300.0                                  # the university hall (LOC_ko_hall): x HX-9..HX+9, y -7..7
HALL_H = 7.0
CHART = (HX + 3.4, 6.85, 2.2)               # centre of the sea chart decal (3.0 x 2.0 m, faces south)
CHART_SIZE = (3.0, 2.0)
CHART_PORT = (CHART[0] + 1.06, CHART[1], CHART[2] + 0.12)   # the Spanish port dot on the chart
CHART_ASIA_X = CHART[0] - 0.95              # where the dashed route meets the Asian coast
TABLE = (HX - 2.6, 1.6)                     # the long table (4.4 x 1.5 m, long side along x)
TABLE_Z = 0.95
SX = 360.0                                  # the writer's study (LOC_ko_study): x SX-5..SX+5, y -4.5..4.5
DESK = (SX - 0.4, 1.2)                      # the standing desk (the writer stands north of it, faces south)
DESK_Z = 1.16                               # the slanted desk top (middle height)
PAGES = (SX + 1.3, 1.0)                     # the side table for the finished pages
PAGES_Z = 1.25                              # top of the tall page cabinet (pages pile up there)
GRX = 420.0                                 # the Greek terrace (LOC_ko_greek): floor at z = 0
HOLDX = 480.0                               # the hold (LOC_ko_hold): x HOLDX-5..HOLDX+5, y -4..4, deck above
HOLD_H = 3.6
IX = -600.0                                 # the tropical coast (LOC_ko_isle)
BEACH_Y = 14.0                              # where the beach reaches its flat height (the water ends ~2 m south)
BEACH_Z = 0.12                              # the flat beach (feet at BEACH_Z + GZ)
ISLE_SHIP = (IX + 16.0, -46.0)              # the sea caravel's anchor place off the beach
ISLE_SHIP_ROT = D(70)

MOODS = {
    # the Spanish port town: a warm clear morning, deep blue sky, light sea haze; sun from the south
    "town": dict(ground="#6A6A5A", horizon="#E2E8EE", zenith="#2A6CD0", strength=1.05, sun=3.2, sun_col="#FFEED6",
                 sun_rot=(42, -20), fill=0.85, fill_col="#A4C2FF", haze=(130.0, 1100.0, 0.28, "#DCE4EC"),
                 clouds=("#FFFFFF", 0.45)),
    # the scholars' hall: daylight through the tall windows, warm candles
    "hall": dict(exposure=-0.5, ground="#6A6A5A", horizon="#E2E8EE", zenith="#2A6CD0", strength=0.9, sun=1.4,
                 sun_col="#FFE8C8", sun_rot=(34, -60), fill=0.9, fill_col="#C8C4FF", haze=(150.0, 1000.0, 0.12,
                                                                                        "#DCE4EC"),
                 clouds=("#FFFFFF", 0.45)),
    # the study of 1828: evening, candle light, a dusky window
    "study": dict(exposure=-0.35, ground="#3A3A4A", horizon="#8A8AAE", zenith="#2A3A6A", strength=0.7, sun=0.6,
                  sun_col="#FFD8B0", sun_rot=(14, -30), fill=0.7, fill_col="#A8A8E8", haze=(150.0, 1000.0, 0.1,
                                                                                         "#8A8AAE"),
                  clouds=("#C8C8E0", 0.2)),
    # the Greek terrace: bright Mediterranean light (white togas and marble: keep exposure a little low)
    "greek": dict(exposure=-0.6, ground="#5A6E8A", horizon="#DCEAF4", zenith="#2466C8", strength=1.05, sun=3.0,
                  sun_col="#FFF0DA", sun_rot=(44, -24), fill=0.85, fill_col="#A0C0FF",
                  haze=(160.0, 1400.0, 0.26, "#D8E6F0"), clouds=("#FFFFFF", 0.45)),
    # the hold: dim, warm lantern, a shaft of daylight from the hatch
    "hold": dict(exposure=-0.3, ground="#5A6E8A", horizon="#D8E6F2", zenith="#2A6CD0", strength=0.8, sun=1.2,
                 sun_col="#FFF0DC", sun_rot=(60, -20), fill=0.8, fill_col="#B8CCFF", haze=(150.0, 1000.0, 0.1,
                                                                                         "#D4E2EE"),
                 clouds=("#FFFFFF", 0.45)),
    # the tropical coast and the open sea: strong sun, turquoise haze, white clouds
    "tropic": dict(ground="#4A7A8A", horizon="#D6F0F4", zenith="#1E62CC", strength=1.1, sun=3.3, sun_col="#FFF2DC",
                   sun_rot=(46, -22), fill=0.85, fill_col="#9CC8FF", haze=(150.0, 1300.0, 0.26, "#CDEAF0"),
                   clouds=("#FFFFFF", 0.5)),
}

STONE = "#D8CCB0"
SAND_ST = "#E2D2B0"                          # sandstone of the university and the tower
PLASTER = ["#F0EBE0", "#F0E4CC", "#EEDDCC", "#ECE6D6"]
WOOD = "#8A6038"
WOOD_D = "#5E3E22"
TILE = "#B4523A"
SAIL = "#EDE4CC"

NEAR = []                                   # (name, x, y, radius): hideable things near the sets
SHIPS = [f"{P}car", f"{P}ship2", f"{P}sc"]


def mood(name="town"):
    K.mood(MOODS, name)


def _tag():
    """Writes NEAR on the objects (custom properties are saved in the .blend): render_shot.py reopens the .blend
    for each shot without running build(), so the list is read back from the objects (_lists)."""
    for nm, x, y, r in NEAR:
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob["ko_near"] = (float(x), float(y), float(r))


def _lists():
    if NEAR:
        return
    for ob in bpy.data.objects:
        try:
            nr = ob.get("ko_near")
            if nr is not None:
                NEAR.append((ob.name, float(nr[0]), float(nr[1]), float(nr[2])))
        except Exception:
            pass


def _near(name, x, y, r):
    NEAR.append((name, x, y, r))


def ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def wood(col=WOOD, rough=0.85, pscale=0.5):
    return mat(col, rough=rough, noise=0.12, pattern="planks", pscale=pscale)


def stone(col=STONE, pscale=1.0):
    return mat(col, rough=0.9, noise=0.14, pattern="bricks", pscale=pscale, mortar="#9A9078")


def one_sided(ob):
    """A text decal readable from its front only (back faces culled: never mirrored from behind)."""
    for sl in ob.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return ob


# =============================================================================== merged geometry
class Geo:
    """A mesh under construction: many small shapes merged into ONE object."""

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

    def box(self, cx, cy, z0, sx, sy, sz, ang=0.0):
        ca, sa = math.cos(ang), math.sin(ang)
        k = len(self.v)
        for zz in (z0, z0 + sz):
            for lx, ly in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)):
                self.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, zz))
        self.f += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4),
                   (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]

    def hip(self, cx, cy, z0, sx, sy, h, ang=0.0):
        """A hip roof (four sloped faces, a short ridge along the long side)."""
        ca, sa = math.cos(ang), math.sin(ang)
        k = len(self.v)
        for lx, ly in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)):
            self.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0))
        r = max(0.0, (sx - sy) / 2) if sx >= sy else 0.0
        q = max(0.0, (sy - sx) / 2) if sy > sx else 0.0
        for lx, ly in ((-r, -q), (r, q)):
            self.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0 + h))
        if sx >= sy:
            self.f += [(k, k + 1, k + 5, k + 4), (k + 2, k + 3, k + 4, k + 5), (k + 3, k, k + 4), (k + 1, k + 2, k + 5)]
        else:
            self.f += [(k + 1, k + 2, k + 5, k + 4), (k + 3, k, k + 4, k + 5), (k, k + 1, k + 4), (k + 2, k + 3, k + 5)]
        self.f.append((k + 3, k + 2, k + 1, k))

    def poly_prism(self, pts, z0, z1):
        """A vertical prism over a convex 2D outline pts [(x, y), ...] (counter-clockwise)."""
        k = len(self.v)
        n = len(pts)
        for zz in (z0, z1):
            for x, y in pts:
                self.v.append((x, y, zz))
        self.f.append(tuple(k + i for i in reversed(range(n))))
        self.f.append(tuple(k + n + i for i in range(n)))
        for i in range(n):
            j = (i + 1) % n
            self.f.append((k + i, k + j, k + n + j, k + n + i))

    def tri(self, a, b, c, thick=0.06):
        """A thin triangular plate (a lateen sail) from three 3D points, thickness along the plate normal ~ x."""
        k = len(self.v)
        for dx in (-thick / 2, thick / 2):
            for p in (a, b, c):
                self.v.append((p[0] + dx, p[1], p[2]))
        self.f += [(k, k + 1, k + 2), (k + 5, k + 4, k + 3), (k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2),
                   (k + 2, k + 5, k + 3, k)]

    def obj(self, name, m, coll, shadow=True, parent=None):
        if not self.v:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.update()
        ob = bpy.data.objects.new(name, me)
        me.materials.append(m)
        _link(ob, coll)
        if parent is not None:
            ob.parent = parent
        if not shadow and hasattr(ob, "visible_shadow"):
            ob.visible_shadow = False
        return ob


def grid(name, x0, x1, y0, y1, step, zf, m, coll):
    """A heightfield mesh z = zf(x, y) over a rectangle."""
    nx, ny = int(round((x1 - x0) / step)), int(round((y1 - y0) / step))
    v, f = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + i * step, y0 + j * step
            v.append((x, y, zf(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            f.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    me.materials.append(m)
    _link(ob, coll)
    return ob


def hip_roof(name, size, h, loc, m, parent=None, coll=None):
    g = Geo()
    g.hip(0, 0, 0, size[0], size[1], h)
    ob = g.obj(name, m, coll, parent=parent)
    ob.location = loc
    return ob


def board_post(name, png, size, loc, rot_z, coll, h=2.4):
    """A small sign board on a wooden post (faces -Y before rot_z), readable from the front only."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    box(f"{name}_post", (0.12, 0.12, h), (0, 0.06, h / 2), wood(WOOD_D), root, bevel=0.01, coll=coll)
    box(f"{name}_b", (size[0] + 0.06, 0.05, size[1] + 0.06), (0, 0, h - size[1] / 2), wood(WOOD), root, bevel=0.01,
        coll=coll)
    one_sided(decal(f"{name}_d", png, size, (0, -0.03, h - size[1] / 2), root, coll=coll, rough=0.7))
    return root


def tile_mat(col=TILE):
    return mat(col, rough=0.8, noise=0.1, pattern="tiles", pscale=0.5)


# =============================================================================== small props
def orange_tree(name, loc, coll, s=1.0, seed=0, planter=True):
    """A little orange tree (round crown with oranges), optionally in a square stone planter."""
    root = empty(name, loc, None, coll)
    r = random.Random(seed)
    if planter:
        box(f"{name}_pl", (1.3 * s, 1.3 * s, 0.6), (0, 0, 0.3), stone("#CDBFA2", 0.5), root, bevel=0.04, coll=coll)
        box(f"{name}_soil", (1.1 * s, 1.1 * s, 0.05), (0, 0, 0.6), mat("#5A3E26", rough=0.95), root, bevel=0,
            coll=coll)
    z0 = 0.6 if planter else 0.0
    cylinder(f"{name}_trunk", 0.1 * s, 1.5 * s, (0, 0, z0 + 0.75 * s), mat("#5A3E26", rough=0.9), root, verts=8,
             coll=coll)
    cr = sphere(f"{name}_crown", 1.05 * s, (0, 0, z0 + 2.1 * s), mat("#2E6A32", rough=0.85, noise=0.2), root, segs=14,
                coll=coll)
    cr.scale = (1.0, 1.0, 0.9)
    bumpy(cr, 0.12 * s, 0.4)
    om = mat("#F08A1E", rough=0.5)
    for k in range(12):
        a, b = r.uniform(0, 2 * math.pi), r.uniform(-0.5, 0.9)
        sphere(f"{name}_or{k}", 0.08 * s, (math.cos(a) * math.cos(b) * 1.0 * s, math.sin(a) * math.cos(b) * 1.0 * s,
                                           z0 + 2.1 * s + math.sin(b) * 0.9 * s), om, root, segs=8, coll=coll)
    return root


def barrel(name, loc, coll, s=1.0, col="#8A5A30"):
    root = empty(name, loc, None, coll)
    cylinder(f"{name}_w", 0.38 * s, 1.0 * s, (0, 0, 0.5 * s), wood(col, pscale=0.3), root, verts=16, coll=coll)
    im = mat("#3A3A40", rough=0.4, metal=0.5)
    for z in (0.15, 0.85):
        cylinder(f"{name}_h{z}", 0.395 * s, 0.05 * s, (0, 0, z * s), im, root, verts=16, coll=coll)
    return root


def crates(name, loc, coll, seed=0):
    root = empty(name, loc, None, coll)
    r = random.Random(seed)
    for k in range(r.randint(2, 4)):
        s = r.uniform(0.7, 1.0)
        box(f"{name}_c{k}", (s, s, s), (r.uniform(-0.8, 0.8), r.uniform(-0.6, 0.6), s / 2 + (0.9 if k == 3 else 0)),
            wood("#B08858", pscale=0.3), root, rot=(0, 0, r.uniform(-0.3, 0.3)), bevel=0.03, coll=coll)
    for k in range(2):
        barrel(f"{name}_barrel{k}", (1.4 + k * 0.8, r.uniform(-0.3, 0.3), 0.0), coll, s=1.0).parent = root
    return root


def fruit_stall(name, loc, coll, col="#C8402E", seed=0, rot=0.0):
    """A market stall: a wooden table with fruit (oranges, lemons, grapes) under a striped cloth roof."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot)
    w = wood(WOOD)
    box(f"{name}_table", (2.6, 1.2, 0.1), (0, 0, 0.9), w, root, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_leg{sx}{sy}", (0.08, 0.08, 0.9), (sx * 1.2, sy * 0.5, 0.45), w, root, bevel=0, coll=coll)
            box(f"{name}_pole{sx}{sy}", (0.07, 0.07, 2.5), (sx * 1.25, sy * 0.55, 1.25), w, root, bevel=0, coll=coll)
    for j in range(5):
        box(f"{name}_awn{j}", (0.56, 1.5, 0.05), (-1.12 + j * 0.56, 0, 2.52), mat(col if j % 2 else "#F2E8D4",
                                                                                 rough=0.8),
            root, rot=(D(8), 0, 0), bevel=0, coll=coll)
    r = random.Random(seed)
    for k in range(14):
        sphere(f"{name}_fruit{k}", 0.1, (r.uniform(-1.1, 1.1), r.uniform(-0.45, 0.45), 1.02),
               mat(r.choice(["#F08A1E", "#F2C83A", "#7A2A5A", "#8AB83A", "#D83A2A"]), rough=0.5), root, segs=8,
               coll=coll)
    for k in range(2):
        box(f"{name}_basket{k}", (0.6, 0.45, 0.3), (-0.8 + k * 1.6, -0.9, 0.15), wood("#C89A5A", pscale=0.2), root,
            bevel=0.04, coll=coll)
    return root


def bench(name, loc, rot_z, coll):
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    sm = stone("#CFC2A6", 0.5)
    box(f"{name}_seat", (2.0, 0.55, 0.12), (0, 0, 0.46), sm, root, bevel=0.03, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_foot{sx}", (0.2, 0.45, 0.42), (sx * 0.8, 0, 0.2), sm, root, bevel=0.02, coll=coll)
    return root


def bollard(name, loc, coll):
    root = empty(name, loc, None, coll)
    m = mat("#3A3A3E", rough=0.5, metal=0.4)
    cylinder(f"{name}_p", 0.2, 0.6, (0, 0, 0.3), m, root, verts=12, coll=coll)
    cylinder(f"{name}_t", 0.27, 0.1, (0, 0, 0.62), m, root, verts=12, coll=coll)
    return root


def rowboat(name, loc, rot_z, coll, col="#5A7A9A"):
    """A small wooden rowing boat (along local x)."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    m = wood(col, pscale=0.3)
    box(f"{name}_hull", (4.0, 1.5, 0.6), (0, 0, 0.1), m, root, bevel=0.15, coll=coll)
    box(f"{name}_bow", (1.1, 1.1, 0.6), (2.0, 0, 0.1), m, root, rot=(0, 0, D(45)), bevel=0.12, coll=coll)
    box(f"{name}_in", (3.6, 1.2, 0.1), (0, 0, 0.36), wood("#C89A62"), root, bevel=0.02, coll=coll)
    box(f"{name}_seat", (0.3, 1.3, 0.08), (0.4, 0, 0.42), wood(WOOD_D), root, bevel=0.01, coll=coll)
    for sy in (-1, 1):
        box(f"{name}_oar{sy}", (2.6, 0.08, 0.05), (-0.2, sy * 0.55, 0.5), wood("#C8A070"), root, rot=(0, 0, D(sy * 6)),
            bevel=0.01, coll=coll)
    return root


def rope_coil(name, loc, coll, r=0.35):
    root = empty(name, loc, None, coll)
    m = mat("#C8B080", rough=0.9, noise=0.1)
    for k in range(3):
        cylinder(f"{name}_r{k}", r - k * 0.08, 0.08, (0, 0, 0.04 + k * 0.08), m, root, verts=18, coll=coll)
    return root


def windmill(name, loc, coll):
    root = empty(name, loc, None, coll)
    cylinder(f"{name}_body", 2.2, 7.0, (0, 0, 3.5), mat("#F0EBE0", rough=0.85, noise=0.08), root, verts=16, coll=coll)
    cone(f"{name}_cap", 2.5, 2.2, (0, 0, 8.1), mat("#6A4A30", rough=0.8), root, verts=16, coll=coll)
    hub = empty(f"{name}_hub", (0, -2.4, 7.0), root, coll)
    for k in range(4):
        box(f"{name}_blade{k}", (0.5, 0.08, 5.6), (0, 0, 2.9), mat("#E8DCC4", rough=0.8), hub,
            rot=(0, D(45 + 90 * k), 0), bevel=0.02, coll=coll).location = (math.sin(D(45 + 90 * k)) * 2.9, 0,
                                                                         math.cos(D(45 + 90 * k)) * 2.9)
    key(hub, 1, rot=(0, 0, 0))
    key(hub, 600, rot=(0, D(360), 0))
    linear(hub)
    return root


def palm(name, loc, coll, h=7.0, lean=12.0, ang=0.0, seed=0):
    """A coconut palm: a curved ringed trunk, a crown of drooping green fronds, coconuts."""
    r = random.Random(seed)
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, ang)
    tm = mat("#8A6A48", rough=0.9, noise=0.15)
    n = 7
    pts = []
    for k in range(n + 1):
        t = k / n
        pts.append((math.sin(D(lean)) * h * t * t, 0.0, h * t))
    for k in range(n):
        PR.tube(f"{name}_t{k}", pts[k], pts[k + 1], 0.22 - 0.012 * k, tm, root, coll, verts=8)
    top = pts[-1]
    fm = mat("#3A8A3A", rough=0.8, noise=0.15)
    fm2 = mat("#2E7230", rough=0.8, noise=0.15)
    for k in range(9):
        a = 2 * math.pi * k / 9 + r.uniform(-0.2, 0.2)
        piv = empty(f"{name}_fp{k}", top, root, coll)
        piv.rotation_euler = (0, 0, a)
        f = box(f"{name}_frond{k}", (0.7, 3.2, 0.06), (0, 1.5, -0.35), fm if k % 2 else fm2, piv,
                rot=(D(-24 - r.uniform(0, 14)), 0, 0), bevel=0.02, coll=coll)
        f.scale = (1.0, 1.0, 1.0)
    for k in range(4):
        a = 2 * math.pi * k / 4
        sphere(f"{name}_coco{k}", 0.16, (top[0] + 0.28 * math.cos(a), 0.28 * math.sin(a), top[2] - 0.3),
               mat("#5A4A2A", rough=0.7), root, segs=8, coll=coll)
    return root


def jungle_bush(name, loc, coll, s=1.0, seed=0):
    r = random.Random(seed)
    root = empty(name, loc, None, coll)
    for k in range(3):
        sp = sphere(f"{name}_b{k}", r.uniform(0.9, 1.4) * s, (r.uniform(-0.8, 0.8) * s, r.uniform(-0.6, 0.6) * s,
                                                               0.6 * s),
                    mat(r.choice(["#2E7A36", "#3A8A3E", "#24682E"]), rough=0.85, noise=0.2), root, segs=12, coll=coll)
        sp.scale = (1.0, 1.0, 0.8)
        bumpy(sp, 0.15 * s, 0.4)
    if r.random() < 0.5:
        for k in range(5):
            sphere(f"{name}_fl{k}", 0.1 * s, (r.uniform(-1, 1) * s, r.uniform(-1, 1) * s, r.uniform(0.8, 1.5) * s),
                   mat(r.choice(["#E83A6A", "#F2A23A", "#F2E23A"]), rough=0.5), root, segs=6, coll=coll)
    return root


# =============================================================================== the caravel
def caravel(name, loc, rot_z, coll, s=1.0, sails=True):
    """A caravel of 1492 (Santa Maria type, about 22 m): a round wooden hull with a darker wale, a forecastle and
    a high sterncastle, three masts, plain cream square sails on the fore and main mast (NO cross, no emblem, no
    flag), a lateen sail on the mizzen, a crow's nest on the main mast (floor at NEST_Z), rigging, a bowsprit.
    Local frame: bow towards -Y, deck at DECK_Z, the root at the waterline. Returns the root."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    root.scale = (s, s, s)
    hm = wood("#7A4E2A", pscale=0.4)
    hd = wood("#4E321C", pscale=0.4)
    dm = wood("#B08A5A", pscale=0.35)
    # the hull: a wide box, a narrower keel part, the pointed bow and the round stern (merged prisms)
    g = Geo()
    g.poly_prism([(-2.9, -7.0), (2.9, -7.0), (2.9, 7.6), (2.4, 9.4), (-2.4, 9.4), (-2.9, 7.6)], -0.4, 2.1)
    g.poly_prism([(-2.9, -7.0), (0.0, -11.0), (2.9, -7.0)], -0.2, 2.6)
    g.poly_prism([(-2.2, -6.8), (2.2, -6.8), (2.2, 8.6), (-2.2, 8.6)], -1.3, -0.3)
    g.poly_prism([(-2.2, -6.8), (0.0, -9.6), (2.2, -6.8)], -1.3, -0.1)
    g.obj(f"{name}_hull", hm, coll, parent=root)
    w = Geo()
    w.poly_prism([(-3.0, -7.0), (3.0, -7.0), (3.0, 7.6), (2.5, 9.5), (-2.5, 9.5), (-3.0, 7.6)], 0.9, 1.25)
    w.obj(f"{name}_wale", hd, coll, parent=root)
    box(f"{name}_deck", (5.4, 14.4, 0.12), (0, 0.2, DECK_Z - 0.06), dm, root, bevel=0, coll=coll)
    for sx in (-1, 1):                                                     # bulwarks
        box(f"{name}_bulw{sx}", (0.18, 14.6, 0.9), (sx * 2.82, 0.3, DECK_Z + 0.35), hm, root, bevel=0.03, coll=coll)
        box(f"{name}_rail{sx}", (0.26, 14.6, 0.1), (sx * 2.82, 0.3, DECK_Z + 0.82), hd, root, bevel=0.02, coll=coll)
        for k in range(5):                                                 # shield-free gunwale posts (plain)
            box(f"{name}_post{sx}{k}", (0.14, 0.14, 0.9), (sx * 2.72, -5.0 + k * 2.6, DECK_Z + 0.4), hd, root,
                bevel=0.01, coll=coll)
    # forecastle (bow) and sterncastle
    box(f"{name}_fore", (5.4, 3.0, 1.6), (0, -6.0, DECK_Z + 0.8), hm, root, bevel=0.04, coll=coll)
    box(f"{name}_foretop", (5.5, 3.1, 0.1), (0, -6.0, DECK_Z + 1.65), dm, root, bevel=0.01, coll=coll)
    box(f"{name}_stern", (5.6, 4.6, 2.4), (0, 7.2, DECK_Z + 1.2), hm, root, bevel=0.05, coll=coll)
    box(f"{name}_sterntop", (5.7, 4.7, 0.1), (0, 7.2, DECK_Z + 2.45), dm, root, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_srail{sx}", (0.14, 4.6, 0.7), (sx * 2.8, 7.2, DECK_Z + 2.8), hd, root, bevel=0.02, coll=coll)
        box(f"{name}_frail{sx}", (0.14, 3.0, 0.6), (sx * 2.7, -6.0, DECK_Z + 1.95), hd, root, bevel=0.02, coll=coll)
    box(f"{name}_srailb", (5.6, 0.14, 0.7), (0, 9.45, DECK_Z + 2.8), hd, root, bevel=0.02, coll=coll)
    box(f"{name}_door", (1.0, 0.1, 1.7), (0, 4.88, DECK_Z + 0.85), hd, root, bevel=0.02, coll=coll)
    for k in range(3):                                                     # stern windows
        box(f"{name}_swin{k}", (0.6, 0.1, 0.5), (-1.4 + k * 1.4, 9.52, DECK_Z + 1.4),
            mat("#2A3440", rough=0.3), root, bevel=0.02, coll=coll)
    box(f"{name}_hatch", (1.6, 1.6, 0.2), (0, -2.0, DECK_Z + 0.08), hd, root, bevel=0.03, coll=coll)
    box(f"{name}_lantern", (0.4, 0.4, 0.6), (0, 9.6, DECK_Z + 3.6), mat("#F2D890", emit="#FFD890", emit_strength=0.6),
        root, bevel=0.05, coll=coll)
    # masts, yards, sails, the crow's nest
    mm = mat("#6A4426", rough=0.7, noise=0.08)
    sm = mat(SAIL, rough=0.85, noise=0.06)
    mx, my = MAIN_MAST
    cylinder(f"{name}_mainmast", 0.2, 18.0, (mx, my, DECK_Z + 9.0), mm, root, verts=12, coll=coll)
    cylinder(f"{name}_foremast", 0.16, 13.0, (0, -4.8, DECK_Z + 6.5), mm, root, verts=10, coll=coll)
    cylinder(f"{name}_mizzen", 0.13, 9.0, (0, 6.6, DECK_Z + 2.5 + 4.5), mm, root, verts=10, coll=coll)
    cylinder(f"{name}_bowsprit", 0.12, 6.0, (0, -11.4, DECK_Z + 1.6), mm, root, rot=(D(70), 0, 0), verts=8, coll=coll)
    nest = cylinder(f"{name}_nest", 0.85, 1.0, (mx, my, NEST_Z + 0.5), wood("#7A4E2A", pscale=0.3), root, verts=16,
                    coll=coll)
    box(f"{name}_nestfloor", (1.5, 1.5, 0.08), (mx, my, NEST_Z - 0.04), hd, root, bevel=0.02, coll=coll)
    cylinder(f"{name}_nestrim", 0.9, 0.1, (mx, my, NEST_Z + 1.02), hd, root, verts=16, coll=coll)
    nest.scale = (1.0, 1.0, 1.0)
    if sails:
        for nm, y, w, z0, z1 in (("main", my - 0.25, 8.6, DECK_Z + 3.6, DECK_Z + 11.4),
                                 ("fore", -5.05, 6.4, DECK_Z + 3.4, DECK_Z + 9.4)):
            cylinder(f"{name}_{nm}yard", 0.1, w + 0.8, (0, y + 0.25, z1 + 0.15), mm, root, rot=(0, D(90), 0), verts=8,
                     coll=coll)
            cylinder(f"{name}_{nm}boom", 0.08, w + 0.4, (0, y + 0.25, z0 - 0.1), mm, root, rot=(0, D(90), 0), verts=8,
                     coll=coll)
            sl = box(f"{name}_{nm}sail", (w, 0.3, z1 - z0), (0, y - 0.15, (z0 + z1) / 2), sm, root, bevel=0.14,
                     coll=coll)
            bumpy(sl, 0.12, 1.2)
        lg = Geo()                                                         # the lateen sail on the mizzen
        lg.tri((0.0, 3.0, DECK_Z + 3.4), (0.0, 10.4, DECK_Z + 3.6), (0.0, 6.0, DECK_Z + 11.0), thick=0.08)
        lg.obj(f"{name}_lateen", sm, coll, parent=root).location = (0.25, 0, 0)
        PR.tube(f"{name}_lateenyard", (0.3, 2.6, DECK_Z + 3.2), (0.3, 6.1, DECK_Z + 11.4), 0.07, mm, root, coll,
                verts=6)
    rm = mat("#3A3026", rough=0.9)
    for sx in (-1, 1):                                                     # shrouds (rigging)
        for k in range(3):
            PR.tube(f"{name}_shroud{sx}{k}", (sx * 2.85, my - 1.2 + k * 1.2, DECK_Z + 0.85),
                    (sx * 0.2, my, NEST_Z - 0.1), 0.025, rm, root, coll, verts=4)
        PR.tube(f"{name}_fshroud{sx}", (sx * 2.7, -5.6, DECK_Z + 1.7), (sx * 0.15, -4.8, DECK_Z + 11.0), 0.025, rm,
                root, coll, verts=4)
    PR.tube(f"{name}_stay", (0, -13.6, DECK_Z + 2.6), (mx, my, DECK_Z + 17.0), 0.03, rm, root, coll, verts=4)
    PR.tube(f"{name}_stay2", (0, -4.8, DECK_Z + 12.6), (mx, my, NEST_Z + 1.6), 0.025, rm, root, coll, verts=4)
    return root


def ship_world(root_loc, rot_z, p):
    """World point of the local ship point p (x, y, z) for a ship root at root_loc turned by rot_z."""
    c, s = math.cos(rot_z), math.sin(rot_z)
    return (root_loc[0] + p[0] * c - p[1] * s, root_loc[1] + p[0] * s + p[1] * c, root_loc[2] + p[2])


def ship_at(name, f, loc, rot_z=0.0):
    """Puts a ship (ko_car, ko_ship2, ko_sc) at loc (waterline: z = SEA_Z) from frame f on."""
    key(bpy.data.objects[name], f, loc=(loc[0], loc[1], SEA_Z), rot=(0, 0, rot_z))


def ship_sail(name, f0, f1, p0, p1, rot_z=0.0, bob=0.06, ease=False):
    """A ship sails steadily from p0 to p1 (a gentle bob and roll; constant speed unless ease)."""
    ob = bpy.data.objects[name]
    n = max(1, f1 - f0)
    f = f0
    while f <= f1 + 30:
        t = (f - f0) / n
        if ease:
            t = ss(t)
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        key(ob, f, loc=(x, y, SEA_Z + bob * math.sin(f * 0.12)), rot=(0, D(0.8) * math.sin(f * 0.09), rot_z))
        f += 6
    smooth(ob)


def ships_hide(*keep):
    K.hide(*[s for s in SHIPS if s not in keep])


# =============================================================================== the town
def ground_z(x, y):
    """Town: flat for y > -24 (plaza, harbour); the hills climb to the south."""
    if y >= -24.0:
        return 0.0
    t = ss((-24.0 - y) / 40.0)
    return 10.0 * t + 3.0 * math.sin(x * 0.04 + 0.5) * t + 12.0 * ss((-70.0 - y) / 120.0)


def casa(name, x, y, coll, k=0, w=6.2, d=8.0, rot=0.0, floors=2):
    """A whitewashed town house (front faces -Y before rot): a plain ground floor with an arched door and a
    window, an upper floor with shutters and balconies (decal ko_house{k}), a red tiled hip roof."""
    z = ground_z(x, y)
    root = empty(name, (x, y, z), None, coll)
    root.rotation_euler = (0, 0, rot)
    wm = mat(PLASTER[k % 4], rough=0.85, noise=0.08)
    hgt = 3.4 + 3.0 * (floors - 1)
    box(f"{name}_body", (w, d, hgt + 1.0), (0, d / 2, (hgt - 1.0) / 2), wm, root, bevel=0.04, coll=coll)
    box(f"{name}_plinth", (w + 0.06, 0.1, 0.5), (0, -0.02, 0.25), mat("#B8AA8E", rough=0.9), root, bevel=0.01,
        coll=coll)
    for fl in range(1, floors):
        decal(f"{name}_front{fl}", f"{P}house{(k + fl - 1) % 4}.png", (w - 0.2, 3.0), (0, -0.02, 3.4 + 1.5 + 3.0 * (fl - 1)),
              root, coll=coll, rough=0.8)
    box(f"{name}_door", (1.2, 0.12, 2.3), (-w * 0.2, -0.02, 1.15), wood(["#5E3E22", "#2E5A4A", "#3A4A6A",
                                                                        "#6A2E26"][k % 4]),
        root, bevel=0.02, coll=coll)
    cylinder(f"{name}_doorarch", 0.6, 0.12, (-w * 0.2, -0.02, 2.3), wood(WOOD_D), root, rot=(D(90), 0, 0), verts=14,
             coll=coll)
    box(f"{name}_win", (1.0, 0.1, 1.1), (w * 0.22, -0.02, 1.7), mat("#2A3440", rough=0.3), root, bevel=0.02,
        coll=coll)
    box(f"{name}_grill", (1.12, 0.08, 0.08), (w * 0.22, -0.06, 1.25), mat("#2A2A2E", rough=0.5, metal=0.3), root,
        bevel=0, coll=coll)
    box(f"{name}_eave", (w + 0.5, 0.5, 0.18), (0, -0.15, hgt - 0.05), mat("#E6DCC8", rough=0.8), root, bevel=0.03,
        coll=coll)
    hip_roof(f"{name}_roof", (w + 0.9, d + 0.9), 1.8, (0, d / 2, hgt + 0.02), tile_mat(), root, coll)
    if k % 2 == 0:
        box(f"{name}_chim", (0.5, 0.5, 1.4), (w * 0.28, d * 0.62, hgt + 1.3), wm, root, bevel=0.02, coll=coll)
    if k % 3 == 1:                                                        # potted plants by the door
        for j, dx in enumerate((-0.9, 0.5)):
            cylinder(f"{name}_pot{j}", 0.22, 0.4, (-w * 0.2 + dx * 1.3, -0.4, 0.2), mat("#B4523A", rough=0.8), root,
                     verts=10, coll=coll)
            sp = sphere(f"{name}_plant{j}", 0.32, (-w * 0.2 + dx * 1.3, -0.4, 0.62), mat("#3A7A36", rough=0.85), root,
                        segs=10, coll=coll)
            bumpy(sp, 0.05, 0.3)
    return root


def university(coll):
    """The university (front at y = UNI_Y, x -9..9, faces south): an arcade of five round arches on the ground
    floor, the portal in the middle with the UNIVERSITÄT board, the carved upper front (ko_uni_front, rose window),
    a cornice and a red tiled roof."""
    sm = stone(SAND_ST, 0.9)
    y0 = UNI_Y
    root = empty(f"{P}uni", (0, y0, 0), None, coll)
    box(f"{P}uni_body", (18.0, 14.0, 12.0), (0, 7.0 + 1.2, 6.0), sm, root, bevel=0.05, coll=coll)
    # the arcade: a gallery 1.2 m deep in front of the body
    cm = mat("#E8DCC0", rough=0.8, noise=0.08)
    for k in range(6):
        x = -9.0 + k * 3.6
        box(f"{P}uni_pier{k}", (0.7, 0.7, 4.2), (x, 0.0, 2.1), cm, root, bevel=0.04, coll=coll)
    box(f"{P}uni_arcbeam", (18.4, 0.8, 0.9), (0, 0.0, 4.65), cm, root, bevel=0.04, coll=coll)
    for k in range(5):                                                      # corbels under the beam
        x = -9.0 + (k + 0.5) * 3.6
        for sx in (-1, 1):
            box(f"{P}uni_corb{k}{sx}", (0.5, 0.6, 0.5), (x + sx * 1.2, 0.0, 3.95), cm, root,
                rot=(0, D(sx * 40), 0), bevel=0.03, coll=coll)
    box(f"{P}uni_galleryback", (18.0, 0.1, 4.2), (0, 1.15, 2.1), mat("#CDBB96", rough=0.9), root, bevel=0,
        coll=coll)
    box(f"{P}uni_portal", (2.2, 0.14, 3.0), (0, 1.08, 1.5), wood("#4E321C", pscale=0.3), root, bevel=0.03, coll=coll)
    for k in (-1, 1):
        box(f"{P}uni_gwin{k}", (1.1, 0.1, 1.4), (k * 5.4, 1.08, 2.0), mat("#2A3440", rough=0.3), root, bevel=0.02,
            coll=coll)
    one_sided(decal(f"{P}uni_sign", f"{P}sign_uni.png", (4.0, 0.6), (0, -0.42, 4.65), root, coll=coll, rough=0.7))
    decal(f"{P}uni_front", f"{P}uni_front.png", (18.0, 5.0), (0, 1.17, 8.0), root, coll=coll, rough=0.85)
    box(f"{P}uni_cornice", (18.6, 1.0, 0.4), (0, 1.0, 11.0), cm, root, bevel=0.04, coll=coll)
    hip_roof(f"{P}uni_roof", (19.0, 15.0), 3.2, (0, 8.2, 12.0), tile_mat(), root, coll)
    for k, dx in enumerate((-7.0, 7.0)):                                   # two small corner pinnacles (plain)
        cylinder(f"{P}uni_pin{k}", 0.4, 1.6, (dx, 1.2, 12.0), cm, root, verts=8, coll=coll)
        cone(f"{P}uni_pincap{k}", 0.5, 1.0, (dx, 1.2, 13.3), tile_mat(), root, verts=8, coll=coll)
    for k in range(3):                                                     # steps in front of the arcade
        box(f"{P}uni_step{k}", (18.6, 0.5, 0.12), (0, -0.7 - k * 0.5, 0.18 - k * 0.06), mat("#D2C4A6", rough=0.85),
            root, bevel=0.01, coll=coll)
    return root


def bell_tower(coll):
    """The bell tower (landmark): a square sandstone shaft with string courses, the open belfry with a bell, a
    tiled pyramid roof with a plain ball on top (no cross, no symbol)."""
    x, y = TOWER
    root = empty(f"{P}tower", (x, y, 0), None, coll)
    sm = stone(SAND_ST, 1.0)
    cm = mat("#E8DCC0", rough=0.8, noise=0.08)
    H = TOWER_H - 8.0
    box(f"{P}tower_shaft", (5.0, 5.0, H), (0, 0, H / 2), sm, root, bevel=0.05, coll=coll)
    for k, z in enumerate((8.0, 16.0, H)):
        box(f"{P}tower_band{k}", (5.4, 5.4, 0.35), (0, 0, z), cm, root, bevel=0.03, coll=coll)
    for k, z in enumerate((5.0, 12.0, 20.0)):
        box(f"{P}tower_slit{k}", (0.5, 0.1, 1.6), (0, -2.53, z), mat("#2A2A30", rough=0.9), root, bevel=0,
            coll=coll)
    # the belfry: four corner piers and arches, the bell inside
    for k, (dx, dy) in enumerate(((-2.1, -2.1), (2.1, -2.1), (-2.1, 2.1), (2.1, 2.1))):
        box(f"{P}tower_bpier{k}", (0.8, 0.8, 4.4), (dx, dy, H + 2.2), sm, root, bevel=0.03, coll=coll)
    box(f"{P}tower_btop", (5.2, 5.2, 0.8), (0, 0, H + 4.8), cm, root, bevel=0.04, coll=coll)
    box(f"{P}tower_bfloor", (4.6, 4.6, 0.2), (0, 0, H + 0.2), cm, root, bevel=0.02, coll=coll)
    bell = cone(f"{P}tower_bell", 0.9, 1.4, (0, 0, H + 2.8), mat("#B8862E", rough=0.3, metal=0.8), root, verts=16,
                coll=coll)
    bell.scale = (1.0, 1.0, 1.0)
    cone(f"{P}tower_roof", 3.6, 4.0, (0, 0, H + 7.2), tile_mat(), root, rot=(0, 0, D(45)), coll=coll)
    sphere(f"{P}tower_ball", 0.35, (0, 0, H + 9.4), mat("#C8A048", rough=0.3, metal=0.7), root, segs=10, coll=coll)
    return root


def fountain(coll):
    x, y = FOUNTAIN
    root = empty(f"{P}fountain", (x, y, 0), None, coll)
    sm = stone("#D2C4A6", 0.4)
    cylinder(f"{P}fountain_basin", 1.8, 0.6, (0, 0, 0.3), sm, root, verts=8, coll=coll)
    cylinder(f"{P}fountain_water", 1.6, 0.04, (0, 0, 0.54), mat("#4A8AB0", rough=0.1, spec=0.8), root, verts=16,
             coll=coll)
    cylinder(f"{P}fountain_col", 0.25, 1.6, (0, 0, 1.0), sm, root, verts=10, coll=coll)
    cylinder(f"{P}fountain_bowl", 0.7, 0.2, (0, 0, 1.8), sm, root, verts=12, coll=coll)
    sphere(f"{P}fountain_knob", 0.2, (0, 0, 2.1), sm, root, segs=10, coll=coll)
    wm = mat("#BFE0F2", rough=0.05, alpha=0.6, emit="#DDF0FA", emit_strength=0.3)
    for k in range(4):
        a = k * math.pi / 2
        PR.tube(f"{P}fountain_jet{k}", (0.6 * math.cos(a), 0.6 * math.sin(a), 1.8),
                (1.2 * math.cos(a), 1.2 * math.sin(a), 0.56), 0.04, wm, root, coll, verts=6)
    _near(f"{P}fountain", x, y, 2.0)
    return root


def book_stall(coll):
    """The book stall (front faces south): a table with stacks of old books, an awning, the BÜCHER board, and the
    lectern beside it with the big open book (ko_book) facing the plaza."""
    x, y = STALL
    root = empty(f"{P}stall", (x, y, 0), None, coll)
    w = wood(WOOD)
    box(f"{P}stall_table", (2.8, 1.2, 0.1), (0, 0, 0.9), w, root, bevel=0.02, coll=coll)
    box(f"{P}stall_front", (2.8, 0.06, 0.8), (0, -0.58, 0.46), wood("#6A4426"), root, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{P}stall_pole{sx}", (0.1, 0.1, 2.9), (sx * 1.35, 0.5, 1.45), w, root, bevel=0, coll=coll)
        box(f"{P}stall_polef{sx}", (0.1, 0.1, 2.5), (sx * 1.35, -0.5, 1.25), w, root, bevel=0, coll=coll)
    for j in range(5):
        box(f"{P}stall_awn{j}", (0.6, 1.7, 0.05), (-1.2 + j * 0.6, -0.05, 2.7), mat("#2E4A7A" if j % 2 else "#F2E8D4",
                                                                                  rough=0.8),
            root, rot=(D(10), 0, 0), bevel=0, coll=coll)
    box(f"{P}stall_signb", (1.5, 0.05, 0.5), (0, -0.92, 2.38), w, root, bevel=0.01, coll=coll)
    one_sided(decal(f"{P}stall_sign", f"{P}sign_buecher.png", (1.4, 0.4), (0, -0.955, 2.38), root, coll=coll,
                    rough=0.7))
    r = random.Random(77)
    cols = ["#7A2A22", "#2E4A6A", "#5A3A22", "#2E5A3A", "#8A6A2A", "#3A2A3A"]
    for k in range(9):                                                      # stacks of books
        bx, by = -1.15 + (k % 5) * 0.55, -0.25 + (k // 5) * 0.45
        z = 0.95
        for j in range(r.randint(2, 4)):
            bh = r.uniform(0.06, 0.1)
            box(f"{P}stall_book{k}_{j}", (r.uniform(0.34, 0.42), r.uniform(0.26, 0.32), bh), (bx, by, z + bh / 2),
                mat(r.choice(cols), rough=0.7), root, rot=(0, 0, r.uniform(-0.2, 0.2)), bevel=0.01, coll=coll)
            z += bh + 0.004
    # the lectern with the open book (faces south, leans back by BOOK_TILT)
    lx, ly = LECTERN
    lr = empty(f"{P}lectern", (lx, ly, 0), None, coll)
    box(f"{P}lectern_foot", (0.6, 0.6, 0.08), (0, 0, 0.04), wood("#5E3E22"), lr, bevel=0.02, coll=coll)
    box(f"{P}lectern_post", (0.14, 0.14, 1.1), (0, 0.06, 0.6), wood("#5E3E22"), lr, bevel=0.01, coll=coll)
    top = empty(f"{P}lectern_top", (0, BOOK[1] - ly, BOOK[2]), lr, coll)
    top.rotation_euler = (D(-BOOK_TILT), 0, 0)
    box(f"{P}lectern_board", (1.1, 0.06, 0.74), (0, 0.06, 0), wood("#5E3E22"), top, bevel=0.01, coll=coll)
    box(f"{P}lectern_ledge", (1.1, 0.1, 0.05), (0, -0.04, -0.37), wood("#4E321C"), top, bevel=0.01, coll=coll)
    box(f"{P}book_block", (1.02, 0.05, 0.68), (0, 0.01, 0), mat("#7A4A2A", rough=0.7), top, bevel=0.01, coll=coll)
    one_sided(decal(f"{P}book_d", f"{P}book.png", (1.0, 0.66), (0, -0.02, 0), top, coll=coll, rough=0.8))
    return root


def town(coll):
    # the ground: a big flat plaza / street level, cobbles on the plaza, the hills to the south
    grid(f"{P}land", -260.0, 260.0, -260.0, -20.0, 5.0, ground_z, mat("#9A8E6A", rough=0.95, noise=0.18), coll)
    box(f"{P}street", (520.0, 56.0, 0.4), (0.0, 6.0, -0.2), mat("#B8AC94", rough=0.92, noise=0.12), None, bevel=0,
        coll=coll)
    for i in range(5):
        for j in range(4):
            decal(f"{P}cob{i}_{j}", f"{P}cobbles.png", (8.0, 8.0), (-16.0 + i * 8.0, -14.0 + j * 8.0, 0.012),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.85)
    for i in range(10):                                                    # the quay stones
        decal(f"{P}quayd{i}", f"{P}quay.png", (8.0, 8.0), (20.0 + i * 8.0, 30.0, 0.012), rot=(D(-90), 0, 0),
              coll=coll, rough=0.85)
    box(f"{P}quaywall", (520.0, 1.2, 1.6), (0.0, QUAY_Y - 0.6, -0.8), stone("#B8AE98", 0.8), None, bevel=0.02,
        coll=coll)
    box(f"{P}quaycap", (520.0, 0.7, 0.14), (0.0, QUAY_Y - 0.35, 0.0), mat("#C8BEA8", rough=0.85, noise=0.1), None,
        bevel=0.02, coll=coll)
    box(f"{P}sea", (2600.0, 1300.0, 0.2), (0.0, QUAY_Y + 650.0, SEA_Z - 0.1),
        mat("#2470A0", rough=0.14, spec=0.7, noise=0.08), None, bevel=0, coll=coll)
    for i in range(6):
        for j in range(3):
            decal(f"{P}seat{i}_{j}", f"{P}sea.png", (30.0, 30.0), (-30.0 + i * 30.0, QUAY_Y + 15.0 + j * 30.0,
                                                                   SEA_Z + 0.012),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.14)
    university(coll)
    bell_tower(coll)
    fountain(coll)
    book_stall(coll)
    # the houses around the plaza
    k = 0
    for y in (-13.4, -7.0, -0.6, 5.8):                                     # west row (faces east)
        casa(f"{P}hw{k}", -16.0, y, coll, k=k, rot=D(90), floors=2 + (k % 2))
        k += 1
    for y in (-13.4, -7.0, -0.6, 5.8):                                     # east row (faces west)
        casa(f"{P}he{k}", 16.0, y, coll, k=k, rot=D(-90), floors=2 + ((k + 1) % 2))
        k += 1
    for x in (-13.0, -6.6, 6.6, 13.0):                                     # south row (faces north)
        casa(f"{P}hs{k}", x, -18.0, coll, k=k, rot=D(180), floors=2 + (k % 2))
        k += 1
    for x, y, rot in ((-24.0, 14.0, D(180)), (-24.0, 22.0, D(90)), (24.0, -18.0, D(180)), (-24.0, -18.0, D(180))):
        casa(f"{P}hx{k}", x, y, coll, k=k, rot=rot, floors=2)
        k += 1
    # the harbour: warehouses facing the water, crates, barrels, bollards, boats, the HAFEN board
    for j, x in enumerate((24.0, 33.0, 52.0, 61.0, 70.0)):
        wx = empty(f"{P}wh{j}", (x, 24.0, 0), None, coll)
        wx.rotation_euler = (0, 0, D(180))
        box(f"{P}wh{j}_b", (8.4, 9.0, 6.0), (0, 4.5, 3.0), stone(["#D8C8A8", "#CDBB9A", "#E0D0B0"][j % 3], 0.8), wx,
            bevel=0.04, coll=coll)
        box(f"{P}wh{j}_door", (2.6, 0.12, 3.2), (0, -0.02, 1.6), wood(WOOD_D), wx, bevel=0.03, coll=coll)
        for sx in (-1, 1):
            box(f"{P}wh{j}_win{sx}", (0.9, 0.1, 0.9), (sx * 2.6, -0.02, 4.4), mat("#2A3440", rough=0.3), wx,
                bevel=0.02, coll=coll)
        hip_roof(f"{P}wh{j}_roof", (9.0, 9.6), 2.4, (0, 4.5, 6.02), tile_mat(), wx, coll)
    for j, (x, y) in enumerate(((30.0, 31.5), (35.0, 28.0), (47.0, 29.0), (55.0, 31.8), (63.0, 28.5))):
        crates(f"{P}crates{j}", (x, y, 0.0), coll, seed=j + 3)
        _near(f"{P}crates{j}", x + 0.6, y, 1.8)
    for j in range(9):
        bollard(f"{P}boll{j}", (22.0 + j * 7.0, QUAY_Y - 0.9, 0.0), coll)
    rope_coil(f"{P}rope0", (37.0, 32.6, 0.0), coll)
    rope_coil(f"{P}rope1", (45.0, 33.0, 0.0), coll, r=0.3)
    board_post(f"{P}hafen", f"{P}sign_hafen.png", (1.4, 0.42), (21.0, 24.6, 0.0), D(-20), coll)
    _near(f"{P}hafen", 21.0, 24.6, 0.9)
    for j, (x, y, rz) in enumerate(((14.0, 38.0, D(10)), (60.0, 37.5, D(-8)), (-6.0, 39.0, D(4)))):
        rowboat(f"{P}boat{j}", (x, y, SEA_Z + 0.05), rz, coll, col=["#5A7A9A", "#8A4A2A", "#4A6A4A"][j])
    caravel(f"{P}car", (CARAVEL[0], CARAVEL[1], SEA_Z), CARAVEL_ROT, coll)
    caravel(f"{P}ship2", (88.0, 62.0, SEA_Z), D(76), coll, s=0.85)
    # plaza furniture
    for j, (x, y) in enumerate(((-10.5, -8.5), (10.5, -8.5), (-10.5, 6.2), (10.0, 4.0), (6.0, -12.5))):
        orange_tree(f"{P}otree{j}", (x, y, 0.0), coll, s=1.0, seed=j)
        _near(f"{P}otree{j}", x, y, 1.4)
    fruit_stall(f"{P}fstall0", (8.0, 1.0, 0.0), coll, col="#C8402E", seed=1, rot=D(-90))
    fruit_stall(f"{P}fstall1", (-9.6, -4.0, 0.0), coll, col="#D8A020", seed=2, rot=D(90))
    _near(f"{P}fstall0", 8.0, 1.0, 1.8)
    _near(f"{P}fstall1", -9.6, -4.0, 1.8)
    for j, (x, y, rz) in enumerate(((-3.0, -9.0, 0.0), (6.0, -6.0, D(90)), (-12.4, 1.6, D(90)))):
        bench(f"{P}bench{j}", (x, y, 0.0), rz, coll)
        _near(f"{P}bench{j}", x, y, 1.1)
    for j, (x, y) in enumerate(((-12.8, -10.6), (12.6, 8.4), (-8.4, 8.6), (12.8, -15.0))):
        barrel(f"{P}barrel{j}", (x, y, 0.0), coll)
        _near(f"{P}barrel{j}", x, y, 0.6)
    # the hills to the south: far houses, windmills, trees
    r = random.Random(29)
    walls = [Geo() for _ in range(3)]
    roofs = Geo()
    for k2 in range(160):
        x, y = r.uniform(-200, 200), r.uniform(-150, -32)
        z = ground_z(x, y)
        w, d, h = r.uniform(5, 8), r.uniform(5, 7), r.uniform(3.5, 7)
        walls[k2 % 3].box(x, y, z - 1.0, w, d, h + 1.0)
        roofs.hip(x, y, z + h, w + 0.8, d + 0.8, 1.8)
    for k2, g in enumerate(walls):
        g.obj(f"{P}farhouses{k2}", mat(PLASTER[k2], rough=0.9), coll, shadow=False)
    roofs.obj(f"{P}farroofs", mat(TILE, rough=0.85), coll, shadow=False)
    trees = Geo()
    for k2 in range(140):
        x, y = r.uniform(-250, 250), r.uniform(-240, -40)
        z = ground_z(x, y)
        trees.prism(x, y, z, 1.6, 3.0, n=6, r_top=0.4)
    trees.obj(f"{P}hilltrees", mat("#4A6A34", rough=0.9, noise=0.15), coll, shadow=False)
    for j, (x, y) in enumerate(((-60.0, -150.0), (-20.0, -170.0), (40.0, -160.0))):
        windmill(f"{P}mill{j}", (x, y, ground_z(x, y) - 0.3), coll)
    # the far shore across the bay
    def far_z(x, y):
        return max(-1.5, 26.0 * ss((y - 460.0) / 240.0) + 7.0 * math.sin(x * 0.013) * ss((y - 440.0) / 80.0) - 1.5)
    grid(f"{P}farshore", -1200.0, 1200.0, 440.0, 860.0, 20.0, far_z, mat("#9AA270", rough=0.95, noise=0.15), coll)
    fw = Geo()
    for k2 in range(120):
        x, y = r.uniform(-600, 600), r.uniform(470, 620)
        fw.box(x, y, far_z(x, y) - 1.0, r.uniform(5, 9), r.uniform(5, 8), r.uniform(4, 8))
    fw.obj(f"{P}farshorehouses", mat("#E8E0CC", rough=0.9), coll, shadow=False)
    K.clouds(coll, center=(0, 0), seed=7, n=18)


# =============================================================================== the scholars' hall
def hall(coll):
    """The vaulted hall of the university (x = HX): tiled floor, pilasters and transverse ribs, tall windows in
    the west wall, bookshelves, the long table and the sea chart on the north wall."""
    x0 = HX
    box(f"{P}h_floor", (18.0, 14.0, 0.2), (x0, 0.0, -0.1), mat("#B86A48", rough=0.6), None, bevel=0, coll=coll)
    for i in range(3):
        for j in range(2):
            decal(f"{P}h_tiles{i}_{j}", f"{P}hallfloor.png", (6.0, 7.0), (x0 - 6.0 + i * 6.0, -3.5 + j * 7.0, 0.012),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.55)
    wm = mat("#E6DAC0", rough=0.85, noise=0.06)
    box(f"{P}h_back", (18.0, 0.4, HALL_H), (x0, 7.2, HALL_H / 2), wm, None, bevel=0, coll=coll)
    box(f"{P}h_front", (18.0, 0.4, HALL_H), (x0, -7.6, HALL_H / 2), wm, None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{P}h_side{sx}", (0.4, 15.0, HALL_H), (x0 + sx * 9.2, 0.0, HALL_H / 2), wm, None, bevel=0, coll=coll)
    box(f"{P}h_wainscot", (18.0, 0.06, 1.1), (x0, 6.97, 0.55), wood("#6A4426", pscale=0.4), None, bevel=0, coll=coll)
    box(f"{P}h_ceiling", (18.6, 15.0, 0.3), (x0, 0.0, HALL_H + 0.15), mat("#CDBB96", rough=0.85), None, bevel=0,
        coll=coll)
    cm = mat("#D8C8A4", rough=0.8, noise=0.06)
    for k, y in enumerate((-4.6, -1.0, 2.6)):                              # pilasters + transverse ribs (arches)
        for sx in (-1, 1):
            box(f"{P}h_pil{k}{sx}", (0.6, 0.7, HALL_H), (x0 + sx * 8.7, y, HALL_H / 2), cm, None, bevel=0.03,
                coll=coll)
        g = Geo()
        for j in range(13):                                                 # a pointed rib from wall to wall
            t0, t1 = j / 13.0, (j + 1) / 13.0
            for t in (t0,):
                xa = -8.7 + 17.4 * t
                xb = -8.7 + 17.4 * t1
                za = 5.0 + 1.9 * math.sin(math.pi * t)
                zb = 5.0 + 1.9 * math.sin(math.pi * t1)
                g.box((xa + xb) / 2, 0.0, min(za, zb) - 0.18, abs(xb - xa) + 0.12, 0.5, 0.36 + abs(zb - za))
        ob = g.obj(f"{P}h_rib{k}", cm, coll)
        ob.location = (x0, y, 0.0)
    # the tall windows in the west wall (bright sky) + light from them
    skym = mat("#BFD8F2", emit="#D8E8FA", emit_strength=1.6)
    fm = wood("#5E3E22", pscale=0.3)
    for k, y in enumerate((-2.8, 0.8, 4.4)):
        box(f"{P}h_win{k}", (0.1, 1.4, 3.4), (x0 - 8.98, y, 3.4), skym, None, bevel=0, coll=coll)
        box(f"{P}h_winf{k}", (0.08, 1.56, 3.56), (x0 - 8.99, y, 3.4), fm, None, bevel=0.01, coll=coll)
        box(f"{P}h_winv{k}", (0.06, 0.06, 3.4), (x0 - 8.9, y, 3.4), fm, None, bevel=0, coll=coll)
        for z in (2.6, 3.6, 4.4):
            box(f"{P}h_winh{k}_{z}", (0.06, 1.4, 0.05), (x0 - 8.9, y, z), fm, None, bevel=0, coll=coll)
        _rel(C.area(f"{P}h_winlight{k}", (x0 - 8.4, y, 3.6), (0, D(-90), 0), power=260, color="#E8F0FF", size=2.0),
             coll)
    # bookshelves on the east wall and beside the chart
    for k, y in enumerate((-4.0, -1.8, 0.4)):
        PR.bookshelf(f"{P}h_shelf{k}", (x0 + 8.7, y, 0.0), D(90), w=2.0, h=2.8, coll=coll)
    PR.bookshelf(f"{P}h_shelf3", (x0 - 3.4, 6.75, 0.0), 0.0, w=2.0, h=2.8, coll=coll)
    PR.bookshelf(f"{P}h_shelf4", (x0 - 6.4, 6.75, 0.0), 0.0, w=2.0, h=2.8, coll=coll)
    # the sea chart in a wooden frame on the north wall
    cx, cy, cz = CHART
    box(f"{P}h_chartframe", (3.24, 0.1, 2.24), (cx, cy + 0.07, cz), wood("#4E321C", pscale=0.3), None, bevel=0.02,
        coll=coll)
    one_sided(decal(f"{P}h_chart", f"{P}chart.png", CHART_SIZE, (cx, cy, cz), coll=coll, rough=0.75))
    _rel(C.area(f"{P}h_chartlight", (cx, cy - 3.5, cz + 2.6), (D(50), 0, 0), power=240, color="#FFF0DA", size=2.5),
         coll)
    # the long table: plain map, books, candles, chairs, the globe
    tx, ty = TABLE
    tm = wood("#6A4426", pscale=0.4)
    box(f"{P}h_table", (4.4, 1.5, 0.1), (tx, ty, TABLE_Z - 0.05), tm, None, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}h_tleg{sx}{sy}", (0.14, 0.14, TABLE_Z - 0.1), (tx + sx * 2.0, ty + sy * 0.6, (TABLE_Z - 0.1) / 2),
                tm, None, bevel=0.01, coll=coll)
    decal(f"{P}h_tablemap", f"{P}tablemap.png", (1.4, 0.9), (tx + 0.3, ty - 0.05, TABLE_Z + 0.012),
          rot=(D(-90), 0, 0), coll=coll, rough=0.8)
    r = random.Random(5)
    for k, (bx, by) in enumerate(((-1.7, 0.3), (-1.4, -0.35), (1.5, 0.35), (1.8, -0.3))):
        z = TABLE_Z
        for j in range(r.randint(2, 3)):
            bh = r.uniform(0.07, 0.1)
            box(f"{P}h_book{k}_{j}", (0.36, 0.28, bh), (tx + bx, ty + by, z + bh / 2),
                mat(r.choice(["#7A2A22", "#2E4A6A", "#5A3A22", "#2E5A3A"]), rough=0.7), None,
                rot=(0, 0, r.uniform(-0.3, 0.3)), bevel=0.01, coll=coll)
            z += bh + 0.004
    from . import kolumbus_people as KP
    for k, (cx2, cy2) in enumerate(((tx - 0.9, ty + 0.45), (tx + 1.1, ty + 0.5))):
        KP.candle(f"{P}h_candle{k}", (cx2, cy2, TABLE_Z), coll, power=40)
    gl = KP.globe(f"{P}h_globe", r=0.28, stand=True, coll=coll)
    gl.location = (tx - 1.0, ty - 0.1, TABLE_Z)
    for k, (dx, dy, rz) in enumerate(((-2.3, 1.3, 0.0), (2.1, 1.3, 0.0), (-2.9, 0.0, D(90)))):
        ch = empty(f"{P}h_chair{k}", (tx + dx, ty + dy, 0.0), None, coll)
        ch.rotation_euler = (0, 0, rz)
        box(f"{P}h_chair{k}_seat", (0.6, 0.6, 0.08), (0, 0, 0.5), tm, ch, bevel=0.02, coll=coll)
        box(f"{P}h_chair{k}_back", (0.6, 0.08, 1.0), (0, 0.28, 1.0), tm, ch, bevel=0.02, coll=coll)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(f"{P}h_chair{k}_l{sx}{sy}", (0.06, 0.06, 0.5), (sx * 0.25, sy * 0.25, 0.25), tm, ch, bevel=0,
                    coll=coll)
        _near(f"{P}h_chair{k}", tx + dx, ty + dy, 0.5)
    # hanging iron candle rings + warm lights, a general fill
    im = mat("#2A2A2E", rough=0.5, metal=0.4)
    for k, (lx, ly) in enumerate(((-3.0, -1.0), (3.0, -1.0), (0.0, 3.6))):
        cylinder(f"{P}h_chain{k}", 0.02, 1.6, (x0 + lx, ly, HALL_H - 0.8), im, None, verts=6, coll=coll)
        cylinder(f"{P}h_ring{k}", 0.6, 0.06, (x0 + lx, ly, HALL_H - 1.6), im, None, verts=16, coll=coll)
        for j in range(4):
            a = j * math.pi / 2
            sphere(f"{P}h_rflame{k}_{j}", 0.04, (x0 + lx + 0.6 * math.cos(a), ly + 0.6 * math.sin(a), HALL_H - 1.45),
                   mat("#FFD890", emit="#FFC860", emit_strength=6.0), None, segs=8, coll=coll)
        _light(f"{P}h_light{k}", (x0 + lx, ly, HALL_H - 1.8), 260, "#FFD8A0", 0.5, coll)
    _light(f"{P}h_fill", (x0, -3.0, 3.6), 600, "#FFE8D0", 1.2, coll)


def _rel(ob, coll):
    """Moves a light into the location's collection (hidden with it by kit.only)."""
    if coll is not None and ob is not None:
        for c in list(getattr(ob, "users_collection", None) or ()):
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return ob


def _light(name, loc, power, color, radius, coll):
    return _rel(C.point(name, loc, power=power, color=color, radius=radius), coll)


# =============================================================================== the writer's study (1828)
def study(coll):
    x0 = SX
    box(f"{P}s_floor", (10.0, 9.0, 0.2), (x0, 0.0, -0.1), wood("#7A5232", pscale=0.6), None, bevel=0, coll=coll)
    wm = mat("#3E5E4A", rough=0.85)
    box(f"{P}s_back", (10.0, 0.3, 4.0), (x0, 4.6, 2.0), wm, None, bevel=0, coll=coll)
    for i in range(3):
        decal(f"{P}s_backd{i}", f"{P}wallpaper.png", (4.0, 3.0), (x0 - 4.0 + i * 4.0, 4.43, 1.5), coll=coll, rough=0.8)
    for sx in (-1, 1):
        box(f"{P}s_side{sx}", (0.3, 9.0, 4.0), (x0 + sx * 5.0, 0.0, 2.0), wm, None, bevel=0, coll=coll)
        for i in range(2):
            decal(f"{P}s_sided{sx}{i}", f"{P}wallpaper.png", (4.0, 3.0), (x0 + sx * 4.83, 2.0 - i * 4.0, 1.5),
                  rot=(0, 0, D(90 * sx)), coll=coll, rough=0.8)
    box(f"{P}s_ceiling", (10.0, 9.0, 0.25), (x0, 0.0, 4.1), mat("#E6DCC8", rough=0.85), None, bevel=0, coll=coll)
    box(f"{P}s_cornice", (10.0, 0.2, 0.2), (x0, 4.4, 3.9), mat("#E6DCC8", rough=0.8), None, bevel=0.02, coll=coll)
    # the evening window (dusky blue, a few roofs) right of the desk
    box(f"{P}s_window", (1.6, 0.1, 2.0), (x0 + 2.6, 4.42, 2.1), mat("#4A5A8A", emit="#5A6A9A", emit_strength=0.8),
        None, bevel=0, coll=coll)
    fm = mat("#F0EADC", rough=0.6)
    box(f"{P}s_winframe", (1.76, 0.08, 2.16), (x0 + 2.6, 4.44, 2.1), fm, None, bevel=0.02, coll=coll)
    box(f"{P}s_winv", (0.06, 0.06, 2.0), (x0 + 2.6, 4.36, 2.1), fm, None, bevel=0, coll=coll)
    box(f"{P}s_winh", (1.6, 0.06, 0.06), (x0 + 2.6, 4.36, 2.4), fm, None, bevel=0, coll=coll)
    for k in range(2):
        box(f"{P}s_curtain{k}", (0.5, 0.1, 2.5), (x0 + 2.6 + (k * 2 - 1) * 1.05, 4.36, 2.0), mat("#8A2E36", rough=0.9),
            None, bevel=0.04, coll=coll)
    # the standing desk (slanted top facing the writer north of it)
    dx, dy = DESK
    dm = wood("#5A3A20", pscale=0.4)
    box(f"{P}s_desk", (1.4, 0.7, 1.0), (dx, dy, 0.5), dm, None, bevel=0.02, coll=coll)
    top = empty(f"{P}s_desktop", (dx, dy, DESK_Z), None, coll)
    top.rotation_euler = (D(-14), 0, 0)
    box(f"{P}s_desktopb", (1.5, 0.8, 0.06), (0, 0, 0), dm, top, bevel=0.01, coll=coll)
    for k in range(3):
        decal(f"{P}s_deskpage{k}", f"{P}page.png", (0.3, 0.4), (-0.35 + k * 0.34, 0.02, 0.035), top,
              rot=(D(-90), 0, D(-4 + 4 * k)), coll=coll, rough=0.8)
    cylinder(f"{P}s_ink", 0.05, 0.08, (dx + 0.6, dy - 0.25, DESK_Z + 0.1), mat("#1A1A22", rough=0.2), None, verts=10,
             coll=coll)
    from . import kolumbus_people as KP
    KP.candle(f"{P}s_candle", (dx - 0.62, dy - 0.28, DESK_Z + 0.09), coll, h=0.24, power=55)
    # the tall cabinet for the finished pages (the shots pile pages on top)
    px, py = PAGES
    box(f"{P}s_ptable", (1.0, 0.7, 0.06), (px, py, PAGES_Z - 0.03), dm, None, bevel=0.01, coll=coll)
    box(f"{P}s_pcab", (0.9, 0.6, PAGES_Z - 0.06), (px, py, (PAGES_Z - 0.06) / 2), dm, None, bevel=0.02, coll=coll)
    for k in range(2):
        box(f"{P}s_pdrawer{k}", (0.8, 0.04, 0.4), (px, py - 0.31, 0.35 + k * 0.5), wood("#6A4426", pscale=0.3), None,
            bevel=0.01, coll=coll)
        sphere(f"{P}s_pknob{k}", 0.03, (px, py - 0.34, 0.35 + k * 0.5), mat("#C8A048", rough=0.3, metal=0.7), None,
               segs=8, coll=coll)
    PR.bookshelf(f"{P}s_shelf", (x0 - 2.8, 4.25, 0.0), 0.0, w=2.2, h=2.6, coll=coll)
    PR.bookshelf(f"{P}s_shelf2", (x0 + 4.65, 1.0, 0.0), D(90), w=2.0, h=2.6, coll=coll)
    box(f"{P}s_chair", (0.6, 0.6, 0.5), (x0 - 2.0, 1.0, 0.25), mat("#6A2A2E", rough=0.8), None, bevel=0.08,
        coll=coll)
    _near(f"{P}s_chair", x0 - 2.0, 1.0, 0.5)
    _light(f"{P}s_lamp", (x0 - 0.8, -0.6, 2.6), 160, "#FFC880", 0.6, coll)
    _light(f"{P}s_fill", (x0, -2.5, 2.8), 260, "#FFE0C0", 1.0, coll)


# =============================================================================== the Greek terrace
def greek(coll):
    x0 = GRX
    box(f"{P}g_floor", (24.0, 16.0, 0.4), (x0, 0.0, -0.2), mat("#E2DCD0", rough=0.6, noise=0.06), None, bevel=0,
        coll=coll)
    for i in range(3):
        for j in range(2):
            decal(f"{P}g_marble{i}_{j}", f"{P}marble.png", (8.0, 8.0), (x0 - 8.0 + i * 8.0, -4.0 + j * 8.0, 0.012),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.5)
    box(f"{P}g_cliff", (30.0, 22.0, 40.0), (x0, 0.0, -20.4), mat("#C8B08A", rough=0.95, noise=0.15), None, bevel=0.5,
        coll=coll)
    cm = mat("#ECE6DA", rough=0.6, noise=0.05)
    for k in range(6):                                                    # the colonnade (north edge)
        cx = x0 - 7.5 + k * 3.0
        g = Geo()
        g.prism(0, 0, 0.3, 0.42, 5.4, n=16, r_top=0.36)
        g.obj(f"{P}g_col{k}", cm, coll).location = (cx, 5.6, 0.0)
        box(f"{P}g_colbase{k}", (1.1, 1.1, 0.3), (cx, 5.6, 0.15), cm, None, bevel=0.03, coll=coll)
        box(f"{P}g_colcap{k}", (1.1, 1.1, 0.3), (cx, 5.6, 5.85), cm, None, bevel=0.04, coll=coll)
    box(f"{P}g_architrave", (17.0, 1.3, 0.9), (x0, 5.6, 6.45), cm, None, bevel=0.04, coll=coll)
    box(f"{P}g_frieze", (17.2, 1.4, 0.5), (x0, 5.6, 7.1), mat("#D8D0C2", rough=0.6), None, bevel=0.03, coll=coll)
    for sx in (-1, 1):                                                    # low walls at the sides
        box(f"{P}g_wall{sx}", (0.5, 10.0, 1.0), (x0 + sx * 11.6, 0.0, 0.5), cm, None, bevel=0.04, coll=coll)
    box(f"{P}g_bench", (3.0, 0.6, 0.5), (x0 + 5.0, 3.2, 0.25), cm, None, bevel=0.06, coll=coll)
    _near(f"{P}g_bench", x0 + 5.0, 3.2, 1.6)
    # an olive tree
    ot = empty(f"{P}g_olive", (x0 - 8.5, 2.0, 0.0), None, coll)
    PR.tube(f"{P}g_olive_t0", (0, 0, 0), (0.4, 0.2, 1.8), 0.22, mat("#7A6A5A", rough=0.9), ot, coll, verts=8)
    PR.tube(f"{P}g_olive_t1", (0.4, 0.2, 1.8), (0.1, 0.4, 3.0), 0.16, mat("#7A6A5A", rough=0.9), ot, coll, verts=8)
    r = random.Random(3)
    for k in range(6):
        sp = sphere(f"{P}g_olive_c{k}", r.uniform(0.9, 1.3), (r.uniform(-1.2, 1.4), r.uniform(-1.0, 1.2),
                                                              r.uniform(3.0, 3.9)),
                    mat("#7A8A5A", rough=0.85, noise=0.2), ot, segs=12, coll=coll)
        sp.scale = (1.0, 1.0, 0.7)
        bumpy(sp, 0.12, 0.4)
    _near(f"{P}g_olive", x0 - 8.5, 2.0, 2.0)
    # amphorae
    for k, (ax, ay) in enumerate(((x0 + 9.0, 4.0), (x0 + 9.7, 3.4))):
        a = sphere(f"{P}g_amph{k}", 0.35, (ax, ay, 0.45), mat("#C8703A", rough=0.6), None, segs=14, coll=coll)
        a.scale = (1.0, 1.0, 1.4)
        cylinder(f"{P}g_amphn{k}", 0.12, 0.3, (ax, ay, 1.05), mat("#C8703A", rough=0.6), None, verts=10, coll=coll)
    # the sea far below and islands on the horizon
    box(f"{P}g_sea", (3000.0, 3000.0, 0.2), (x0, 0.0, -30.0), mat("#2068A8", rough=0.12, spec=0.7, noise=0.06), None,
        bevel=0, coll=coll)
    for k, (ix, iy, rad, h) in enumerate(((x0 - 260.0, 520.0, 160.0, 60.0), (x0 + 200.0, 640.0, 220.0, 80.0),
                                          (x0 + 520.0, 420.0, 120.0, 40.0), (x0 - 600.0, 300.0, 140.0, 50.0),
                                          (x0 + 80.0, -560.0, 200.0, 70.0))):
        PR.mountain(f"{P}g_isle{k}", (ix, iy, -31.0), rad, h, "#8A9A6A", coll, seed=k + 4)
    K.clouds(coll, center=(x0, 0), seed=9, n=14)


# =============================================================================== the hold of the caravel
def hold_room(coll):
    x0 = HOLDX
    pm = wood("#6A4426", pscale=0.4)
    pd = wood("#4E321C", pscale=0.4)
    box(f"{P}o_floor", (10.0, 8.0, 0.2), (x0, 0.0, -0.1), wood("#7A5230", pscale=0.4), None, bevel=0, coll=coll)
    for sx in (-1, 1):                                                    # the curved hull sides (3 slanted bands)
        for k, (yoff, h, z, tilt) in enumerate(((3.6, 1.3, 0.6, 30), (3.9, 1.4, 1.9, 12), (4.0, 1.4, 3.1, -4))):
            box(f"{P}o_hull{sx}{k}", (10.0, 0.25, h), (x0, sx * yoff, z), pm, None, rot=(D(sx * tilt), 0, 0),
                bevel=0.02, coll=coll)
    box(f"{P}o_bulk0", (0.3, 8.6, HOLD_H), (x0 - 5.0, 0.0, HOLD_H / 2), pm, None, bevel=0, coll=coll)
    box(f"{P}o_bulk1", (0.3, 8.6, HOLD_H), (x0 + 5.0, 0.0, HOLD_H / 2), pm, None, bevel=0, coll=coll)
    box(f"{P}o_deck", (10.4, 8.6, 0.2), (x0, 0.0, HOLD_H + 0.1), pd, None, bevel=0, coll=coll)
    for k in range(6):                                                    # deck beams + ribs
        bx = x0 - 4.2 + k * 1.7
        box(f"{P}o_beam{k}", (0.3, 8.0, 0.3), (bx, 0.0, HOLD_H - 0.15), pd, None, bevel=0.02, coll=coll)
        for sx in (-1, 1):
            box(f"{P}o_rib{k}{sx}", (0.25, 0.25, 3.4), (bx, sx * 3.55, 1.7), pd, None, rot=(D(sx * 12), 0, 0),
                bevel=0.02, coll=coll)
    # the hatch: a bright square in the deck, a shaft of daylight
    box(f"{P}o_hatch", (1.6, 1.6, 0.05), (x0 + 1.2, 0.6, HOLD_H + 0.22), mat("#DDEBFA", emit="#F2F6FF",
                                                                              emit_strength=3.0),
        None, bevel=0, coll=coll)
    C.spot(f"{P}o_hatchlight", (x0 + 1.2, 0.6, HOLD_H + 0.6), (0, 0, 0), power=900, color="#F2F4FF", size_deg=55,
           blend=0.5)
    _rel(bpy.data.objects.get(f"{P}o_hatchlight"), coll)
    PR.tube(f"{P}o_ladder0", (x0 + 0.5, 0.0, 0.0), (x0 + 0.8, 0.0, HOLD_H + 0.2), 0.05, pd, None, coll, verts=6)
    PR.tube(f"{P}o_ladder1", (x0 + 0.5, 1.0, 0.0), (x0 + 0.8, 1.0, HOLD_H + 0.2), 0.05, pd, None, coll, verts=6)
    for k in range(7):
        t = (k + 0.6) / 7.6
        PR.tube(f"{P}o_rung{k}", (x0 + 0.5 + 0.3 * t, 0.0, t * (HOLD_H + 0.2)),
                (x0 + 0.5 + 0.3 * t, 1.0, t * (HOLD_H + 0.2)), 0.03, pd, None, coll, verts=6)
    _near(f"{P}o_ladder0", x0 + 0.65, 0.5, 0.8)
    # barrels and crates along the walls (the shots add the opened barrel and the bread sack)
    for k, (bx, by) in enumerate(((x0 - 3.8, 2.6), (x0 - 3.0, 2.9), (x0 + 3.6, 2.7), (x0 + 2.8, 3.0),
                                  (x0 - 3.6, -2.7), (x0 + 3.8, -2.6))):
        barrel(f"{P}o_barrel{k}", (bx, by, 0.0), coll, col="#7A4E2A")
    for k, (bx, by) in enumerate(((x0 - 4.2, 0.8), (x0 + 4.2, -0.8))):
        crates(f"{P}o_crates{k}", (bx, by, 0.0), coll, seed=k + 21)
        _near(f"{P}o_crates{k}", bx + 0.6, by, 1.8)
    rope_coil(f"{P}o_rope", (x0 + 2.2, -2.4, 0.0), coll, r=0.45)
    hm = mat("#D8C8A0", rough=0.95)                                       # a hammock between two ribs
    PR.tube(f"{P}o_hammock", (x0 - 2.5, 3.3, 2.4), (x0 + 0.9, 3.3, 2.4), 0.25, hm, None, coll, verts=8)
    lan = empty(f"{P}o_lantern", (x0 - 0.8, -0.4, HOLD_H - 0.3), None, coll)
    cylinder(f"{P}o_lanchain", 0.015, 0.5, (0, 0, -0.25), mat("#2A2A2E"), lan, verts=6, coll=coll)
    box(f"{P}o_lanbox", (0.28, 0.28, 0.4), (0, 0, -0.7), mat("#F2D890", emit="#FFD890", emit_strength=3.0), lan,
        bevel=0.03, coll=coll)
    key(lan, 1, rot=(D(4), 0, 0))
    key(lan, 40, rot=(D(-4), 0, 0))
    key(lan, 80, rot=(D(4), 0, 0))
    if lan.animation_data and lan.animation_data.action:
        PR.cyclic(lan)
    _light(f"{P}o_lanlight", (x0 - 0.8, -0.4, HOLD_H - 1.2), 140, "#FFC880", 0.3, coll)
    _light(f"{P}o_fill", (x0, -2.0, 2.4), 200, "#FFE0C0", 1.0, coll)


# =============================================================================== the tropical coast
def isle_z(x, y):
    """The coast: the sea floor rises to the waterline at y = BEACH_Y, a wide flat beach, then green hills climb."""
    u = y - BEACH_Y
    if u < 0:
        return max(-3.0, 0.16 * u) - 0.6 + 0.6 * ss((u + 4.0) / 4.0)
    z = BEACH_Z * ss(u / 3.0)
    z += 22.0 * ss((u - 18.0) / 70.0) + 5.0 * math.sin((x - IX) * 0.03 + 1.0) * ss((u - 20.0) / 40.0)
    z += 30.0 * ss((u - 90.0) / 120.0)
    return z


def isle(coll):
    x0 = IX
    box(f"{P}i_sea", (3200.0, 3000.0, 0.2), (x0, -1400.0, SEA_Z - 0.1), mat("#1A7AAE", rough=0.12, spec=0.7,
                                                                              noise=0.08),
        None, bevel=0, coll=coll)
    for i in range(8):
        for j in range(4):
            decal(f"{P}i_seat{i}_{j}", f"{P}sea.png", (30.0, 30.0), (x0 - 105.0 + i * 30.0, -90.0 + j * 30.0,
                                                                     SEA_Z + 0.012),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.12)
    for i in range(8):
        decal(f"{P}i_shal{i}", f"{P}shallow.png", (30.0, 16.0), (x0 - 105.0 + i * 30.0, BEACH_Y - 9.0, SEA_Z + 0.014),
              rot=(D(-90), 0, 0), coll=coll, rough=0.1)
    grid(f"{P}i_sand", x0 - 400.0, x0 + 400.0, BEACH_Y - 40.0, BEACH_Y + 26.0, 2.0, isle_z,
         mat("#EAD8B0", rough=0.95, noise=0.1), coll)
    for i in range(6):
        decal(f"{P}i_sandd{i}", f"{P}sand.png", (10.0, 10.0), (x0 - 25.0 + i * 10.0, BEACH_Y + 8.5, BEACH_Z + 0.012),
              rot=(D(-90), 0, 0), coll=coll, rough=0.9)
    grid(f"{P}i_green", x0 - 400.0, x0 + 400.0, BEACH_Y + 24.0, BEACH_Y + 300.0, 6.0,
         lambda x, y: isle_z(x, y) + 0.08, mat("#3E8A3A", rough=0.9, noise=0.2), coll)
    # palms along the beach, jungle behind, rocks, the rowing boat
    r = random.Random(61)
    k = 0
    for x in range(-140, 141, 7):
        if -7 < x < 7:
            continue
        y = BEACH_Y + 15.0 + r.uniform(-2.5, 4.0)
        palm(f"{P}i_palm{k}", (x0 + x + r.uniform(-2, 2), y, isle_z(x0 + x, y) - 0.1), coll, h=r.uniform(6.0, 9.0),
             lean=r.uniform(6, 20), ang=r.uniform(0, 2 * math.pi), seed=k)
        _near(f"{P}i_palm{k}", x0 + x, y, 1.4)
        k += 1
    for x, y, h, ang in ((-9.0, 21.0, 7.6, D(200)), (8.5, 20.0, 8.2, D(-30)), (13.0, 24.0, 7.0, D(40))):
        palm(f"{P}i_palm{k}", (x0 + x, y, isle_z(x0 + x, y) - 0.1), coll, h=h, lean=16, ang=ang, seed=k)
        _near(f"{P}i_palm{k}", x0 + x, y, 1.4)
        k += 1
    for j in range(60):
        x = r.uniform(-150, 150)
        y = BEACH_Y + r.uniform(22, 40)
        jungle_bush(f"{P}i_bush{j}", (x0 + x, y, isle_z(x0 + x, y)), coll, s=r.uniform(1.0, 1.8), seed=j)
    jt = Geo()
    for j in range(700):
        x = r.uniform(-400, 400)
        y = BEACH_Y + r.uniform(36, 290)
        z = isle_z(x0 + x, y)
        jt.cone(x0 + x, y, z - 0.5, r.uniform(2.6, 4.2), r.uniform(5.0, 9.0), n=7)
    jt.obj(f"{P}i_jungle", mat("#2E7232", rough=0.9, noise=0.2), coll, shadow=False)
    jt2 = Geo()
    for j in range(500):
        x = r.uniform(-400, 400)
        y = BEACH_Y + r.uniform(34, 290)
        z = isle_z(x0 + x, y)
        jt2.prism(x0 + x, y, z - 0.5, r.uniform(2.0, 3.6), r.uniform(3.0, 6.0), n=7, r_top=r.uniform(1.4, 2.6))
    jt2.obj(f"{P}i_jungle2", mat("#3E8A3A", rough=0.9, noise=0.2), coll, shadow=False)
    rm = mat("#8A8478", rough=0.9, noise=0.15)
    for j, (x, y, s) in enumerate(((-20.0, 12.5, 1.4), (-17.5, 11.0, 0.9), (22.0, 13.0, 1.2), (30.0, 10.5, 1.8),
                                   (-34.0, 9.0, 2.2))):
        sp = sphere(f"{P}i_rock{j}", s, (x0 + x, y, isle_z(x0 + x, y) + s * 0.2), rm, None, segs=10, coll=coll)
        sp.scale = (1.3, 1.0, 0.7)
        bumpy(sp, 0.15 * s, 0.6)
        _near(f"{P}i_rock{j}", x0 + x, y, s * 1.3)
    rowboat(f"{P}i_boat", (x0 + 4.5, BEACH_Y + 1.2, 0.05), D(80), coll, col="#8A4A2A")
    _near(f"{P}i_boat", x0 + 4.5, BEACH_Y + 1.2, 2.2)
    # the far coast continues: low hills left and right along the horizon
    for k2, (hx, hy, rad, h) in enumerate(((x0 - 520.0, 220.0, 200.0, 70.0), (x0 + 560.0, 260.0, 240.0, 90.0),
                                           (x0 - 900.0, 120.0, 260.0, 60.0), (x0 + 950.0, 140.0, 260.0, 70.0),
                                           (x0, 520.0, 300.0, 120.0))):
        PR.mountain(f"{P}i_hill{k2}", (hx, hy, -1.0), rad, h, "#3E7A3A", coll, seed=k2 + 11)
    caravel(f"{P}sc", (ISLE_SHIP[0], ISLE_SHIP[1], SEA_Z), ISLE_SHIP_ROT, coll)
    K.clouds(coll, center=(x0, 0), seed=13, n=18)


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (build_world.py --world kolumbus1492)."""
    sc = bpy.context.scene
    K.sky(sc)
    NEAR.clear()
    coll = coll or C.collection(LOC_TOWN)
    town(coll)
    hall(C.collection(LOC_HALL))
    study(C.collection(LOC_STUDY))
    greek(C.collection(LOC_GREEK))
    hold_room(C.collection(LOC_HOLD))
    isle(C.collection(LOC_ISLE))
    _tag()
    mood("town")
    K.only(LOC_TOWN)
    print("KOLUMBUS 1492:", len(bpy.data.objects), "objects")
    return coll
