"""NAPOLEON KLEIN: the world of videos/08-napoleon ("Napoleon war nicht klein"). Paris around 1805 (the palace
courtyard with the guards and the measuring board), the army camp on the Channel cliffs (England's white cliffs
across the water), a London street with the print shop window full of caricatures, the print shop inside (the
cartoonist's desk, the hand press), the map room, and the candle-lit room on the small island (1821).

Layout (x = east, y = north; 1 unit = 1 m; characters stand at GZ):
- LOC_nk_paris (around the origin): the palace courtyard. The PALACE facade runs along x at y = PAL_Y (faces
  south): pale stone bays with tall windows and pediments, a slate mansard roof with dormers, the central PAVILION
  (x = -8..8) with a clock and a tall square dome with a gold knob, the TERRACE with a step in front of it (Napoleon's
  spot ENTRY), two sentry boxes. Side wings west and east (faces inside), plane trees, lanterns, a round fountain
  (FOUNTAIN), a parked coach, the guardhouse (WACHE). South: the triumphal ARCH in the iron railing with gilded
  tips, then a row of Paris houses (shops, iron balconies, shutters), a merged far town all around and a golden
  dome far away (DOME). The MEASURING BOARD (nk_measure.png, marks at MS units per metre) is fixed on the facade
  at MEASURE; a person measured stands at MEASURE_SPOT (right of the board), a second one at MEASURE_SPOT2.
- LOC_nk_camp (x = CX): the camp on the cliffs: grass, the cliff edge at y = CLIFF_Y (chalk face, the sea at
  SEA_Z below), the white cliffs of ENGLAND far across, two sailing ships (no flags). Rows of white tents, wooden
  huts, the CAMPFIRE (FIRE, logs to sit on: LOGS), stacked drums, wagons with barrels, the road along MARCH_Y,
  an old stone TOWER near the edge, hills with trees behind.
- LOC_nk_london (x = LX): a London street along x: cobbles, raised flagstone pavements (top at SIDE_Z), brick
  terraces with sash windows and fanlit doors (north row faces south, south row faces north), the PRINT SHOP
  (DRUCKEREI, window full of prints: nk_shopwin) at x = LX on the north side, a tea shop (TEE), a bakery
  (BÄCKER), lanterns, a pump, barrels, a handcart; a big dome at the end of the street (DOME_L), a spire.
- LOC_nk_print (x = PX): the print shop: plaster walls with bricks, a window, the cartoonist's slanted DESK with
  the drawing (nk_drawing), ink, a candle, the wooden HAND PRESS (moving parts nk_press_platen, nk_press_bar,
  nk_press_sheet), the STACK table (nk_stack grows), drying lines with prints, shelves of paper, the CHALK mark
  "1,57 m" on the back wall (CHALK; the line at z = ROD_EN).
- LOC_nk_map (x = MX): the map room: panelled walls, the MAP TABLE with the Channel map (FRANKREICH towards -Y,
  ENGLAND towards +Y), a chandelier, a bookcase, a window.
- LOC_nk_island (x = HX): the room on the island (candles, green wallpaper, the window with the sea and the rocky
  island, a fireplace with a clock, an armchair, a bookcase) and the TABLE with Napoleon's grey coat and his black
  hat laid out on it (no bed, nobody lying anywhere).
Moods: "paris", "camp" (golden afternoon), "london", "print", "maproom", "island" (interiors: exposure < 0).
No flags anywhere, no tricolour, no Union Jack, no coats of arms; text only short German signs.

    blender -b --factory-startup -P tools/blender/build_world.py -- --world napoleon_klein --out assets/blender/napoleon_klein.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, _link
from .rig import frustum, bumpy
from .tex import decal, image_mat

D = math.radians
P = "nk_"
GZ = 0.02                                   # where feet stand (above every ground decal, all <= 0.016)
MS = 1.155                                  # world units per metre on the measuring board / rods
ROD_EN = 1.575 * MS                         # 5 Fuß 2 Zoll in England (1,57 m) in world units
ROD_FR = 1.68 * MS                          # 5 Fuß 2 Zoll in France (1,68 m)
LOC_PARIS, LOC_CAMP, LOC_LONDON = "LOC_nk_paris", "LOC_nk_camp", "LOC_nk_london"
LOC_PRINT, LOC_MAP, LOC_ISLAND = "LOC_nk_print", "LOC_nk_map", "LOC_nk_island"

# ------------------------------------------------------------------ Paris
PAL_Y = 22.0                                # the palace facade (faces south)
ENTRY = (0.0, PAL_Y - 2.6, 0.52)            # top of the terrace in front of the pavilion (feet z)
TERRACE_Z = 0.5
FOUNTAIN = (0.0, -10.0)
ARCH = (0.0, -27.0)
RAIL_Y = -30.0
MEASURE = (-14.0, PAL_Y - 0.2)              # the measuring board (front face at y = PAL_Y - 0.24)
MEASURE_SPOT = (-14.0 + 0.66, PAL_Y - 0.5, GZ)      # someone measured (right of the board, seen from the south)
MEASURE_SPOT2 = (-14.0 - 0.66, PAL_Y - 0.5, GZ)     # a second person (left of the board)
MEASURE_LIFT = GZ + 2.04 * 0.98 - 1.68 * MS          # scale offset: Napoleon's hair top (NAPO_S 0.98) = 1,68
DOME = (130.0, -260.0)                      # the golden dome far away (south-east)

# ------------------------------------------------------------------ the camp on the cliffs
CX = -600.0
CLIFF_Y = 34.0                              # the cliff edge (the sea north of it, far below)
SEA_Z = -24.0
FIRE = (CX, -4.0, 0.0)                      # the campfire
LOGS = [(CX + 2.3 * math.cos(a), -4.0 + 2.3 * math.sin(a), a) for a in (D(-150), D(-30), D(90), D(200))]
LOG_Z = 0.42                                # seat height of the logs
MARCH_Y = 14.0                              # the road along the cliff (soldiers march along x)
TOWER = (CX + 30.0, 27.0)

# ------------------------------------------------------------------ London
LX = 600.0
SIDE_Z = 0.15                               # top of the pavements (feet at SIDE_Z + GZ)
FRONT_N, FRONT_S = 7.5, -7.5                # house fronts (north row faces south, south row faces north)
SHOP = (LX, FRONT_N)                        # the print shop (window centre x = LX + 0.5)
NEWS = (LX - 9.0, 5.4)                      # where the newsboy stands (north pavement)
DOME_L = (LX + 170.0, 14.0)                 # the big dome at the east end of the street

# ------------------------------------------------------------------ interiors (far from everything)
PX = 300.0                                  # print shop
DESK = (PX - 3.2, 2.4)                      # the slanted drawing desk (the board faces -Y)
DESK_Z = 1.18                               # middle of the drawing board
PRESS = (PX + 2.4, 2.8)                     # the hand press (bed along x, the bar on the -Y side)
BED_Z = 0.98                                # top of the press bed (the sheet lies on it)
STACK = (PX + 4.5, 2.0)                     # the table with the growing stack of prints
CHALK = (PX - 5.0, 5.88)                    # the chalk mark on the back wall (line at z = ROD_EN)
MX = 360.0                                  # map room
MTABLE = (MX, 0.6, 0.0)                     # map table (top at MTABLE_Z)
MTABLE_Z = 0.95
MAP_Z = MTABLE_Z + 0.016
HX = 420.0                                  # the island room
TABLE = (HX, 1.4, 0.0)                      # the table with the coat (top at TABLE_Z, 2.6 x 1.3)
TABLE_Z = 0.9

MOODS = {
    # Paris: a clear bright morning, the sun from the south-east lights the palace facade and the faces
    "paris": dict(ground="#6A7A90", horizon="#DCE8F2", zenith="#2C70D4", strength=1.05, sun=3.2, sun_col="#FFF2DC",
                  sun_rot=(46, -28), fill=0.85, fill_col="#9CBEFF", haze=(140.0, 1100.0, 0.28, "#D8E4F0"),
                  clouds=("#FFFFFF", 0.45)),
    # the camp: a golden afternoon over the Channel, a warm low sun from the south-west
    "camp": dict(ground="#6A6A70", horizon="#F4DCB8", zenith="#3A72C8", strength=1.0, sun=3.0, sun_col="#FFE2B4",
                 sun_rot=(30, -36), fill=0.8, fill_col="#A8B8F0", haze=(120.0, 1000.0, 0.32, "#EAD8C0"),
                 clouds=("#FFF4E4", 0.45)),
    # London: a bright, slightly cooler day
    "london": dict(ground="#606A78", horizon="#D6E0EA", zenith="#3A74C8", strength=1.05, sun=3.0, sun_col="#FFF0DE",
                   sun_rot=(42, -30), fill=0.9, fill_col="#A4BCF0", haze=(90.0, 900.0, 0.32, "#D4DEE8"),
                   clouds=("#FFFFFF", 0.45)),
    # the print shop: daylight through the window, a candle on the desk, lamps
    "print": dict(exposure=-0.3, ground="#606A78", horizon="#D6E0EA", zenith="#3A74C8", strength=0.9, sun=1.2,
                  sun_col="#FFF0DC", sun_rot=(36, -20), fill=0.8, fill_col="#B8CCFF",
                  haze=(150.0, 1000.0, 0.12, "#D4DEE8"), clouds=("#FFFFFF", 0.45)),
    "maproom": dict(exposure=-0.35, ground="#606A78", horizon="#DCE8F2", zenith="#2C70D4", strength=0.9, sun=1.2,
                    sun_col="#FFF0DC", sun_rot=(36, -20), fill=0.8, fill_col="#B8CCFF",
                    haze=(150.0, 1000.0, 0.12, "#D8E4F0"), clouds=("#FFFFFF", 0.45)),
    # the island room: warm candle light, the evening sea in the window
    "island": dict(exposure=-0.35, ground="#5A6070", horizon="#F2D8B8", zenith="#4A6AB0", strength=0.8, sun=1.0,
                   sun_col="#FFE0B8", sun_rot=(20, -40), fill=0.7, fill_col="#B0B8E8",
                   haze=(150.0, 1000.0, 0.12, "#E8D8C8"), clouds=("#FFF0E0", 0.4)),
}

STONE = "#E6DCC4"
STONE_D = "#C8BC9E"
SLATE = "#5A6478"
GOLD = "#D8A838"
IRON = "#24262C"
WOOD = "#8A6038"
WOOD_D = "#5E3E22"
BRICK = ["#A8503A", "#8E4A3A", "#B4643E", "#94523E"]

NEAR = []                                   # (name, x, y, radius): hideable things near the sets


def mood(name="paris"):
    K.mood(MOODS, name)


def _tag():
    """Writes the NEAR list on the objects (ID properties are saved in the .blend): render_shot.py reopens the
    .blend for each shot without running build(), so the list is read back from the objects (_lists)."""
    for nm, x, y, r in NEAR:
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob["nk_near"] = (float(x), float(y), float(r))


def _lists():
    if NEAR:
        return
    for ob in bpy.data.objects:
        try:
            nr = ob.get("nk_near")
            if nr is not None:
                NEAR.append((ob.name, float(nr[0]), float(nr[1]), float(nr[2])))
        except Exception:
            pass


def _near(name, x, y, r):
    NEAR.append((name, x, y, r))


def one_sided(ob):
    """A text decal readable from its front only (never mirrored from behind)."""
    for sl in ob.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return ob


def sign(name, png, size, loc, parent=None, rot=(0, 0, 0), coll=None, rough=0.7):
    return one_sided(decal(name, png, size, loc, parent, rot=rot, coll=coll, rough=rough))


def ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def wood(col=WOOD, rough=0.85, pscale=0.5):
    return mat(col, rough=rough, noise=0.12, pattern="planks", pscale=pscale)


def stone(col=STONE, pscale=1.0):
    return mat(col, rough=0.85, noise=0.1, pattern="bricks", pscale=pscale, mortar="#B8AC90")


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

    def hip(self, cx, cy, z0, sx, sy, h, ang=0.0, top=0.0):
        """A hip roof (four sloped faces); top > 0 = a flat top that wide (a mansard / a square dome)."""
        ca, sa = math.cos(ang), math.sin(ang)
        k = len(self.v)
        for lx, ly in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)):
            self.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0))
        if top > 0:
            tx, ty = max(0.05, sx / 2 - (sy / 2 - top / 2)), top / 2
            if sx < sy:
                tx, ty = top / 2, max(0.05, sy / 2 - (sx / 2 - top / 2))
        else:
            tx = max(0.0, (sx - sy) / 2) if sx >= sy else 0.02
            ty = max(0.0, (sy - sx) / 2) if sy > sx else 0.02
        for lx, ly in ((-tx, -ty), (tx, -ty), (tx, ty), (-tx, ty)):
            self.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0 + h))
        self.f += [(k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6),
                   (k + 3, k, k + 4, k + 7), (k + 4, k + 5, k + 6, k + 7), (k + 3, k + 2, k + 1, k)]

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
    ob = bpy.data.objects.new(name, me)
    me.materials.append(m)
    _link(ob, coll)
    return ob


def tiles(prefix, png, size, x0, x1, y0, y1, z, coll, rough=0.9, skip=None):
    """Ground decals (size x size) over a rectangle, alternating 1 mm in height (never two at the same z)."""
    k = 0
    x = x0 + size / 2
    while x < x1:
        y = y0 + size / 2
        while y < y1:
            if not (skip and skip(x, y)):
                decal(f"{prefix}{k}", png, (size, size), (x, y, z + 0.001 * (k % 2)), rot=(D(-90), 0, 0), coll=coll,
                      rough=rough)
                k += 1
            y += size
        x += size


def far_town(name, coll, xr, yr, n, seed, avoid=(), cols=("#E6DCC4", "#D8CCB0", "#E2D2B4", "#C8BCA8"),
             roof=SLATE, hmin=8.0, hmax=16.0, zf=None):
    """Hundreds of merged houses (walls in 4 tones + hip roofs) for the horizon."""
    r = random.Random(seed)
    walls = [Geo() for _ in range(len(cols))]
    roofs = Geo()
    for k in range(n):
        x, y = r.uniform(*xr), r.uniform(*yr)
        if any(math.hypot(x - a, y - b) < rad for a, b, rad in avoid):
            continue
        z = zf(x, y) if zf else 0.0
        w, d, h = r.uniform(8, 16), r.uniform(8, 14), r.uniform(hmin, hmax)
        a = r.choice((0.0, 0.0, r.uniform(-0.2, 0.2)))
        walls[k % len(cols)].box(x, y, z - 1.0, w, d, h + 1.0, ang=a)
        roofs.hip(x, y, z + h, w + 0.6, d + 0.6, r.uniform(2.5, 4.0), ang=a, top=r.choice((0.0, 2.0)))
    for k, g in enumerate(walls):
        g.obj(f"{name}{k}", mat(cols[k], rough=0.9, noise=0.08), coll, shadow=False)
    roofs.obj(f"{name}_roofs", mat(roof, rough=0.75, noise=0.08), coll, shadow=False)


# =============================================================================== shared pieces
def lantern(name, loc, coll, h=3.6):
    """A lantern of 1800 on an iron post (lit faintly by day)."""
    root = empty(name, loc, None, coll)
    im = mat(IRON, rough=0.4, metal=0.5)
    cylinder(f"{name}_base", 0.17, 0.45, (0, 0, 0.22), im, root, verts=10, coll=coll)
    cylinder(f"{name}_post", 0.06, h, (0, 0, h / 2 + 0.2), im, root, verts=8, coll=coll)
    frustum(f"{name}_lamp", 0.16, 0.26, 0.55, (0, 0, h + 0.5), mat("#F2E6C0", rough=0.2, emit="#FFE2A0",
                                                                    emit_strength=0.5), root, verts=6, coll=coll)
    cone(f"{name}_cap", 0.3, 0.3, (0, 0, h + 0.92), im, root, verts=6, coll=coll)
    sphere(f"{name}_knob", 0.06, (0, 0, h + 1.1), mat(GOLD, metal=0.8, rough=0.3), root, segs=8, coll=coll)
    return root


def barrel(name, loc, coll, r=0.38, h=0.95):
    root = empty(name, loc, None, coll)
    cylinder(f"{name}_b", r, h, (0, 0, h / 2), wood("#8A5A30", pscale=0.3), root, verts=14, coll=coll)
    for z in (0.15, h - 0.15):
        cylinder(f"{name}_hoop{z:.2f}", r + 0.02, 0.05, (0, 0, z), mat("#3A3A40", rough=0.5, metal=0.4), root,
                 verts=14, coll=coll)
    return root


def crates(name, loc, coll, seed=0):
    root = empty(name, loc, None, coll)
    r = random.Random(seed)
    for k in range(r.randint(2, 3)):
        s = r.uniform(0.6, 0.9)
        box(f"{name}_c{k}", (s, s, s), (r.uniform(-0.6, 0.6), r.uniform(-0.4, 0.4), s / 2 + (0.8 if k == 2 else 0)),
            wood("#B08858", pscale=0.3), root, rot=(0, 0, r.uniform(-0.3, 0.3)), bevel=0.03, coll=coll)
    return root


def window_light(name, loc, size, coll, rot=(0, 0, 0)):
    """A bright window pane (daylight behind it) with a dark frame and bars, facing -Y before rot."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = rot
    box(f"{name}_glass", (size[0], 0.06, size[1]), (0, 0.02, 0), mat("#DDEBFA", emit="#E4EEFA", emit_strength=1.3),
        root, bevel=0, coll=coll)
    fm = wood("#F0EAE0", pscale=0.4)
    box(f"{name}_frame", (size[0] + 0.24, 0.1, 0.12), (0, -0.03, size[1] / 2 + 0.06), fm, root, bevel=0.01, coll=coll)
    box(f"{name}_sill", (size[0] + 0.4, 0.3, 0.1), (0, -0.12, -size[1] / 2 - 0.05), fm, root, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_side{sx}", (0.12, 0.1, size[1]), (sx * (size[0] / 2 + 0.06), -0.03, 0), fm, root, bevel=0.01,
            coll=coll)
    box(f"{name}_mv", (0.05, 0.08, size[1]), (0, -0.02, 0), fm, root, bevel=0, coll=coll)
    for k in (1, 2):
        box(f"{name}_mh{k}", (size[0], 0.08, 0.05), (0, -0.02, -size[1] / 2 + k * size[1] / 3), fm, root, bevel=0,
            coll=coll)
    return root


def room(name, x0, coll, w=14.0, d=12.0, h=4.4, wall_png=None, floor="#8A5E36", ceil="#B8A88C", wall="#C8BCA4",
         panel=4.0):
    """A closed interior (four walls, floor, ceiling) around (x0, 0): walls dressed with wall_png decals 1.5 cm in
    front of them; the room's lights are added by the caller."""
    box(f"{name}_floor", (w, d, 0.2), (x0, 0.0, -0.1), wood(floor, pscale=0.7), None, bevel=0, coll=coll)
    box(f"{name}_ceil", (w, d, 0.2), (x0, 0.0, h + 0.1), mat(ceil, rough=0.85), None, bevel=0, coll=coll)
    wm = mat(wall, rough=0.85)
    box(f"{name}_wN", (w, 0.3, h), (x0, d / 2 + 0.15, h / 2), wm, None, bevel=0, coll=coll)
    box(f"{name}_wS", (w, 0.3, h), (x0, -d / 2 - 0.15, h / 2), wm, None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_w{sx}", (0.3, d, h), (x0 + sx * (w / 2 + 0.15), 0.0, h / 2), wm, None, bevel=0, coll=coll)
    if wall_png:
        ph = panel * 0.75
        for i in range(int(w / panel)):
            x = x0 - w / 2 + panel / 2 + i * panel
            decal(f"{name}_dN{i}", wall_png, (panel, ph), (x, d / 2 - 0.015, ph / 2), coll=coll, rough=0.8)
            decal(f"{name}_dS{i}", wall_png, (panel, ph), (x, -d / 2 + 0.015, ph / 2), rot=(0, 0, D(180)), coll=coll,
                  rough=0.8)
        for i in range(int(d / panel)):
            y = -d / 2 + panel / 2 + i * panel
            decal(f"{name}_dW{i}", wall_png, (panel, ph), (x0 - w / 2 + 0.015, y, ph / 2), rot=(0, 0, D(-90)),
                  coll=coll, rough=0.8)
            decal(f"{name}_dE{i}", wall_png, (panel, ph), (x0 + w / 2 - 0.015, y, ph / 2), rot=(0, 0, D(90)),
                  coll=coll, rough=0.8)
        box(f"{name}_cornice", (w - 0.1, d - 0.1, 0.16), (x0, 0.0, h - 0.08), mat("#E8E0CC", rough=0.8), None,
            bevel=0.02, coll=coll)


def candle(name, loc, coll, light=True, power=60, h=0.24):
    """A brass candlestick with a lit candle (flame = emissive cone + a small warm point light)."""
    root = empty(name, loc, None, coll)
    bm = mat("#C8A048", rough=0.3, metal=0.8)
    cylinder(f"{name}_foot", 0.09, 0.03, (0, 0, 0.015), bm, root, verts=12, coll=coll)
    cylinder(f"{name}_stem", 0.025, 0.16, (0, 0, 0.11), bm, root, verts=8, coll=coll)
    cylinder(f"{name}_cup", 0.05, 0.03, (0, 0, 0.2), bm, root, verts=10, coll=coll)
    cylinder(f"{name}_wax", 0.03, h, (0, 0, 0.2 + h / 2), mat("#F4EEDC", rough=0.5), root, verts=10, coll=coll)
    fl = cone(f"{name}_flame", 0.022, 0.07, (0, 0, 0.2 + h + 0.04), mat("#FFD27A", emit="#FFB84A",
                                                                        emit_strength=8.0), root, verts=8, coll=coll)
    if light:
        C.point(f"{name}_light", (loc[0], loc[1], loc[2] + 0.2 + h + 0.12), power=power, color="#FFB870",
                radius=0.1)
    return fl


# =============================================================================== PARIS
def paris_ground(coll):
    box(f"{P}p_ground", (1600.0, 1600.0, 0.2), (0.0, 0.0, -0.1), mat("#B8AE94", rough=0.95, noise=0.12), None,
        bevel=0, coll=coll)
    tiles(f"{P}p_gravel", f"{P}gravel.png", 8.0, -40.0, 40.0, -30.0, 18.0, 0.012, coll,
          skip=lambda x, y: math.hypot(x - FOUNTAIN[0], y - FOUNTAIN[1]) < 3.0)
    tiles(f"{P}p_street", f"{P}cobble.png", 4.0, -72.0, 72.0, -38.0, -30.0, 0.012, coll)
    # flagstone band along the facade
    for k in range(30):
        decal(f"{P}p_flag{k}", f"{P}flags.png", (4.0, 4.0), (-58.0 + k * 4.0, PAL_Y - 2.0, 0.014),
              rot=(D(-90), 0, 0), coll=coll, rough=0.85)


def palace(coll):
    """The palace: the long main block with bays, the slate mansard with dormers and chimneys, the pavilion with
    the clock and the square dome, the terrace and its step, sentry boxes."""
    pm = mat(STONE, rough=0.85, noise=0.06)
    sm = mat(SLATE, rough=0.6, noise=0.06, pattern="shingles", pscale=0.7)
    gm = mat(GOLD, rough=0.3, metal=0.8)
    box(f"{P}pal_main", (120.0, 14.0, 9.0), (0.0, PAL_Y + 7.0, 4.5), pm, None, bevel=0.05, coll=coll)
    for k in range(30):
        x = -58.0 + k * 4.0
        if abs(x) < 9.0:
            continue
        decal(f"{P}pal_bay{k}", f"{P}palace_bay.png", (4.0, 8.0), (x, PAL_Y - 0.015, 4.0), coll=coll, rough=0.8)
    box(f"{P}pal_cornice", (120.6, 14.6, 0.5), (0.0, PAL_Y + 7.0, 9.1), mat("#D8CCB0", rough=0.8), None, bevel=0.04,
        coll=coll)
    g = Geo()
    g.hip(0.0, PAL_Y + 7.0, 9.35, 120.0, 14.0, 5.0, top=4.0)
    g.obj(f"{P}pal_roof", sm, coll)
    dm = Geo()
    win = Geo()
    for k in range(28):
        x = -56.0 + k * 4.0
        if abs(x) < 10.0:
            continue
        dm.box(x, PAL_Y + 1.6, 10.0, 1.4, 1.2, 1.9)
        dm.hip(x, PAL_Y + 1.6, 11.9, 1.6, 1.4, 0.8)
        win.box(x, PAL_Y + 0.98, 10.25, 0.8, 0.08, 1.2)
    dm.obj(f"{P}pal_dormers", pm, coll)
    win.obj(f"{P}pal_dwin", mat("#2E3E5A", rough=0.3), coll)
    ch = Geo()
    for x in (-50.0, -34.0, -18.0, 18.0, 34.0, 50.0):
        ch.box(x, PAL_Y + 7.0, 11.0, 1.2, 2.4, 4.6)
    ch.obj(f"{P}pal_chimneys", stone("#D8CCB0"), coll)
    # the pavilion with the clock and the square dome
    box(f"{P}pav", (16.0, 18.0, 13.0), (0.0, PAL_Y + 7.5, 6.5), pm, None, bevel=0.05, coll=coll)
    for k, x in enumerate((-6.0, -2.0, 2.0, 6.0)):
        decal(f"{P}pav_bay{k}", f"{P}palace_bay.png", (4.0, 8.0), (x, PAL_Y - 1.515, 4.0), coll=coll, rough=0.8)
    for sx in (-1, 1):
        cylinder(f"{P}pav_col{sx}", 0.45, 8.0, (sx * 4.0, PAL_Y - 2.05, 4.0), mat("#EDE4CE", rough=0.7), None,
                 verts=16, coll=coll)
        cylinder(f"{P}pav_colb{sx}", 0.45, 8.0, (sx * 8.0 - sx * 0.2, PAL_Y - 2.05, 4.0), mat("#EDE4CE", rough=0.7),
                 None, verts=16, coll=coll)
    box(f"{P}pav_ent", (16.6, 1.2, 0.6), (0.0, PAL_Y - 2.0, 8.3), mat("#D8CCB0", rough=0.8), None, bevel=0.04,
        coll=coll)
    box(f"{P}pav_door", (3.0, 0.2, 4.4), (0.0, PAL_Y - 1.55, 2.2 + TERRACE_Z), mat("#3A2E26", rough=0.6), None,
        bevel=0.03, coll=coll)
    box(f"{P}pav_doorf", (3.5, 0.16, 4.8), (0.0, PAL_Y - 1.52, 2.4 + TERRACE_Z), gm, None, bevel=0.03, coll=coll)
    box(f"{P}pav_clockb", (3.2, 0.3, 3.2), (0.0, PAL_Y - 1.6, 10.6), mat("#D8CCB0", rough=0.8), None, bevel=0.06,
        coll=coll)
    decal(f"{P}pav_clock", f"{P}clock.png", (2.6, 2.6), (0.0, PAL_Y - 1.77, 10.6), coll=coll, rough=0.5)
    box(f"{P}pav_cornice", (16.6, 18.6, 0.5), (0.0, PAL_Y + 7.5, 13.1), mat("#D8CCB0", rough=0.8), None, bevel=0.04,
        coll=coll)
    g = Geo()
    g.hip(0.0, PAL_Y + 7.5, 13.35, 15.6, 17.6, 9.0, top=3.0)
    g.obj(f"{P}pav_dome", sm, coll)
    box(f"{P}pav_lant", (2.4, 2.4, 2.0), (0.0, PAL_Y + 7.5, 23.3), pm, None, bevel=0.05, coll=coll)
    cone(f"{P}pav_lcap", 1.7, 1.6, (0.0, PAL_Y + 7.5, 25.1), sm, None, verts=4, rot=(0, 0, D(45)), coll=coll)
    sphere(f"{P}pav_knob", 0.5, (0.0, PAL_Y + 7.5, 26.3), gm, None, segs=12, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            sphere(f"{P}pav_urn{sx}{sy}", 0.45, (sx * 7.6, PAL_Y + 7.5 + sy * 8.6, 13.8), gm, None, segs=10,
                   coll=coll)
    # the terrace with its step, sentry boxes
    box(f"{P}terrace", (12.0, 3.6, TERRACE_Z), (0.0, PAL_Y - 3.3, TERRACE_Z / 2), stone("#D8CCB0", 0.6), None,
        bevel=0.03, coll=coll)
    box(f"{P}terrace_step", (10.0, 0.8, 0.25), (0.0, PAL_Y - 5.5, 0.125), stone("#D8CCB0", 0.6), None, bevel=0.03,
        coll=coll)
    for sx in (-1, 1):
        nm = f"{P}sentry{sx}"
        root = empty(nm, (sx * 7.6, PAL_Y - 4.2, 0.0), None, coll)
        box(f"{nm}_b", (1.3, 1.2, 2.7), (0, 0.1, 1.35), wood("#E8DCC4", pscale=0.4), root, bevel=0.04, coll=coll)
        box(f"{nm}_in", (0.9, 0.1, 2.2), (0, -0.51, 1.15), mat("#3A3430", rough=0.8), root, bevel=0, coll=coll)
        g = Geo()
        g.hip(0, 0.1, 2.7, 1.6, 1.5, 0.9)
        g.obj(f"{nm}_roof", sm, coll, parent=root)
        _near(nm, sx * 7.6, PAL_Y - 4.2, 1.0)
    # the measuring board on the facade
    mx, my = MEASURE
    box(f"{P}measure_b", (0.7, 0.08, 2.5), (mx, my, 1.25), wood("#8A6038"), None, bevel=0.02, coll=coll)
    # 15.12.: the scale sits MEASURE_LIFT higher, so the top of Napoleon's hair (GZ + 2.04 * NAPO_S = 2.019) is
    # exactly at the 1,68 mark (1.68 * MS = 1.940 above the image bottom); before, his head read 1,75
    sign(f"{P}measure", f"{P}measure.png", (0.6, 2.4), (mx, my - 0.05, 1.2 + MEASURE_LIFT), coll=coll)


def wings(coll):
    """The two side wings (west faces +X, east faces -X) with bays and mansards."""
    pm = mat(STONE, rough=0.85, noise=0.06)
    sm = mat(SLATE, rough=0.6, noise=0.06, pattern="shingles", pscale=0.7)
    for sx in (-1, 1):
        xf = sx * 42.0
        box(f"{P}wing{sx}", (12.0, 40.0, 9.0), (xf + sx * 6.0, PAL_Y - 20.0, 4.5), pm, None, bevel=0.05, coll=coll)
        for k in range(10):
            y = PAL_Y - 2.0 - k * 4.0
            decal(f"{P}wing{sx}_bay{k}", f"{P}palace_bay.png", (4.0, 8.0), (xf - sx * 0.015, y, 4.0),
                  rot=(0, 0, D(90 if sx < 0 else -90)), coll=coll, rough=0.8)
        box(f"{P}wing{sx}_cor", (12.6, 40.6, 0.5), (xf + sx * 6.0, PAL_Y - 20.0, 9.1), mat("#D8CCB0", rough=0.8),
            None, bevel=0.04, coll=coll)
        g = Geo()
        g.hip(xf + sx * 6.0, PAL_Y - 20.0, 9.35, 12.0, 40.0, 5.0, top=3.0)
        g.obj(f"{P}wing{sx}_roof", sm, coll)


def arch(coll):
    """The triumphal arch in the railing: pink and white marble, three openings, columns, a gold frieze (no
    statues, no flags, no inscription)."""
    ax, ay = ARCH
    root = empty(f"{P}arch", (ax, ay, 0.0), None, coll)
    pk = mat("#E8C8C0", rough=0.6, noise=0.06)
    wm = mat("#F2ECE0", rough=0.5)
    gm = mat(GOLD, rough=0.3, metal=0.8)
    for k, (x, w) in enumerate(((-6.0, 3.0), (-1.9, 0.0), (1.9, 0.0), (6.0, 3.0))):
        if w:
            box(f"{P}arch_pier{k}", (w, 3.4, 9.0), (x, 0, 4.5), pk, root, bevel=0.05, coll=coll)
    for k, x in enumerate((-3.15, 3.15)):
        box(f"{P}arch_mid{k}", (1.6, 3.4, 9.0), (x, 0, 4.5), pk, root, bevel=0.05, coll=coll)
    for k, (x, w, z) in enumerate(((0.0, 4.7, 7.5), (-5.6, 2.2, 6.2), (5.6, 2.2, 6.2))):
        box(f"{P}arch_lint{k}", (w, 3.4, 9.0 - z), (x, 0, (9.0 + z) / 2), pk, root, bevel=0.04, coll=coll)
    for k, x in enumerate((-7.4, -4.0, 4.0, 7.4)):
        cylinder(f"{P}arch_col{k}", 0.38, 8.6, (x, -1.95, 4.3), wm, root, verts=16, coll=coll)
        box(f"{P}arch_cap{k}", (0.9, 0.9, 0.3), (x, -1.95, 8.75), gm, root, bevel=0.03, coll=coll)
    box(f"{P}arch_top", (15.6, 4.4, 1.0), (0, 0, 9.5), wm, root, bevel=0.05, coll=coll)
    box(f"{P}arch_frieze", (15.0, 4.46, 0.35), (0, 0, 9.3), gm, root, bevel=0.02, coll=coll)
    box(f"{P}arch_attic", (13.0, 3.6, 2.0), (0, 0, 11.0), pk, root, bevel=0.05, coll=coll)
    box(f"{P}arch_crown", (13.4, 3.9, 0.3), (0, 0, 12.15), wm, root, bevel=0.03, coll=coll)
    _near(f"{P}arch", ax, ay, 8.0)


def railing(coll):
    """The iron railing with gilded spear tips along RAIL_Y (the arch is the gate)."""
    im = mat(IRON, rough=0.4, metal=0.5)
    gm = mat(GOLD, rough=0.3, metal=0.8)
    bars, tips = Geo(), Geo()
    for sx in (-1, 1):
        x = sx * 8.2
        while abs(x) < 54.0:
            bars.prism(x, RAIL_Y, 0.0, 0.035, 2.6, n=4)
            tips.cone(x, RAIL_Y, 2.6, 0.07, 0.22, n=4)
            x += sx * 0.32
        bars.box(sx * 31.0, RAIL_Y, 0.3, 45.6, 0.06, 0.08)
        bars.box(sx * 31.0, RAIL_Y, 2.3, 45.6, 0.06, 0.08)
        for k in range(6):
            bars.box(sx * (10.0 + k * 8.5), RAIL_Y, 0.0, 0.6, 0.6, 2.9)
            tips.cone(sx * (10.0 + k * 8.5), RAIL_Y, 2.9, 0.35, 0.5, n=4)
    bars.obj(f"{P}rail", im, coll)
    tips.obj(f"{P}rail_tips", gm, coll)


def fountain(coll):
    fx, fy = FOUNTAIN
    root = empty(f"{P}fountain", (fx, fy, 0.0), None, coll)
    sm = stone("#DCD0B6", 0.5)
    cylinder(f"{P}fnt_basin", 3.0, 0.6, (0, 0, 0.3), sm, root, verts=32, coll=coll)
    cylinder(f"{P}fnt_water", 2.75, 0.1, (0, 0, 0.52), mat("#3A88B8", rough=0.1, spec=0.8), root, verts=32,
             coll=coll)
    cylinder(f"{P}fnt_stem", 0.35, 1.8, (0, 0, 1.4), sm, root, verts=14, coll=coll)
    cylinder(f"{P}fnt_bowl", 1.1, 0.25, (0, 0, 2.35), sm, root, verts=24, coll=coll)
    sphere(f"{P}fnt_top", 0.3, (0, 0, 2.75), mat(GOLD, rough=0.3, metal=0.8), root, segs=12, coll=coll)
    for k in range(8):
        a = k * math.pi / 4
        jet = cone(f"{P}fnt_jet{k}", 0.09, 1.0, (math.cos(a) * 0.7, math.sin(a) * 0.7, 2.1),
                   mat("#CFE8F6", rough=0.1, alpha=0.55, emit="#CFE8F6", emit_strength=0.3), root, verts=6,
                   coll=coll)
        jet.rotation_euler = (-math.sin(a) * D(150), math.cos(a) * D(150), 0)
    _near(f"{P}fountain", fx, fy, 3.4)


def coach(name, loc, rot_z, coll, col="#2A3A5A"):
    """A parked coach (no horses): a rounded body with windows, gold trim, four big wheels, the coachman's seat."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    bm = mat(col, rough=0.35, spec=0.6)
    gm = mat(GOLD, rough=0.3, metal=0.8)
    box(f"{name}_body", (1.7, 2.4, 1.6), (0, 0, 1.75), bm, root, bevel=0.2, coll=coll)
    box(f"{name}_roof", (1.8, 2.5, 0.12), (0, 0, 2.6), mat("#1E1E24", rough=0.5), root, bevel=0.04, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_win{sx}", (0.04, 0.8, 0.6), (sx * 0.86, 0, 2.0), mat("#2E3E5A", rough=0.2), root, bevel=0,
            coll=coll)
        box(f"{name}_trim{sx}", (0.04, 2.3, 0.06), (sx * 0.87, 0, 1.6), gm, root, bevel=0, coll=coll)
    box(f"{name}_seat", (1.4, 0.6, 0.5), (0, -1.6, 2.3), mat("#3A2A1E", rough=0.7), root, bevel=0.05, coll=coll)
    for k, (wy, r) in enumerate(((-0.9, 0.55), (0.95, 0.75))):
        for sx in (-1, 1):
            cylinder(f"{name}_wheel{k}{sx}", r, 0.12, (sx * 1.0, wy, r), mat("#A8382A", rough=0.5), root,
                         rot=(0, D(90), 0), verts=18, coll=coll)
            cylinder(f"{name}_hub{k}{sx}", 0.12, 0.16, (sx * 1.02, wy, r), gm, root, rot=(0, D(90), 0), verts=10,
                     coll=coll)
            for j in range(4):
                box(f"{name}_spoke{k}{sx}{j}", (0.05, 0.06, 2 * r - 0.1), (sx * 1.0, wy, r), mat("#3A2A1E"),
                    root, rot=(D(45 * j), 0, 0), bevel=0, coll=coll)
    box(f"{name}_pole", (0.1, 2.6, 0.1), (0, -2.6, 0.6), wood(WOOD_D), root, rot=(D(-8), 0, 0), bevel=0, coll=coll)
    return root


def paris_trees(coll):
    for sx in (-1, 1):
        for k in range(5):
            x, y = sx * 33.5, -18.0 + k * 7.0
            nm = f"{P}ptree{sx}_{k}"
            PR.tree(nm, (x, y, 0.0), coll, kind="oak", s=1.45, seed=k + (5 if sx > 0 else 0))
            _near(nm, x, y, 1.6)
            box(f"{nm}_grate", (1.6, 1.6, 0.05), (x, y, 0.02), mat(IRON, rough=0.5), None, bevel=0, coll=coll)
    for k, (x, y) in enumerate(((-12.0, -4.0), (12.0, -4.0), (-12.0, 10.0), (12.0, 10.0), (-24.0, 16.0),
                                (24.0, 16.0), (-5.0, -28.0), (5.0, -28.0))):
        nm = f"{P}plamp{k}"
        lantern(nm, (x, y, 0.0), coll)
        _near(nm, x, y, 0.4)


def guardhouse(coll):
    """A small guardhouse by the west wing (WACHE sign), benches and stacked drums in front (no weapons)."""
    x, y = -36.0, 6.0
    root = empty(f"{P}guardh", (x, y, 0.0), None, coll)
    root.rotation_euler = (0, 0, D(90))                     # faces +X (into the courtyard)
    box(f"{P}guardh_b", (6.0, 4.0, 3.6), (0, 2.0, 1.8), stone("#E2D6BC", 0.6), root, bevel=0.04, coll=coll)
    box(f"{P}guardh_door", (1.2, 0.1, 2.2), (-1.2, -0.03, 1.1), mat("#3A2E26", rough=0.6), root, bevel=0.02,
        coll=coll)
    box(f"{P}guardh_win", (1.2, 0.1, 1.0), (1.4, -0.03, 1.8), mat("#2E3E5A", rough=0.3), root, bevel=0.02, coll=coll)
    g = Geo()
    g.hip(0, 2.0, 3.6, 6.6, 4.6, 1.6)
    g.obj(f"{P}guardh_roof", mat(SLATE, rough=0.6, pattern="shingles", pscale=0.6), coll, parent=root)
    sign(f"{P}guardh_sign", f"{P}sign_wache.png", (1.2, 0.36), (0, -0.03, 3.05), root, coll=coll)
    PR.bench(f"{P}guardh_bench", (x + 0.8, y + 2.0, 0.0), D(-90), coll=coll)
    for k in range(3):
        dr = empty(f"{P}drum{k}", (x + 1.0 + 0.0 * k, y - 2.4 + k * 0.7, 0.0), None, coll)
        cylinder(f"{P}drum{k}_b", 0.3, 0.45, (0, 0, 0.23), mat("#E8DCC0", rough=0.6), dr, verts=16, coll=coll)
        for z in (0.04, 0.42):
            cylinder(f"{P}drum{k}_r{z}", 0.32, 0.06, (0, 0, z), mat("#2A3A6A", rough=0.5), dr, verts=16, coll=coll)
    _near(f"{P}guardh_bench", x + 0.8, y + 2.0, 1.2)


def paris_houses(coll):
    """The row of Paris houses south of the railing (faces north) + the merged far town + the golden dome."""
    r = random.Random(77)
    sm = mat(SLATE, rough=0.6, noise=0.06, pattern="shingles", pscale=0.7)
    x = -68.0
    k = 0
    while x < 68.0:
        nm = f"{P}phouse{k}"
        w = 8.0
        h = r.choice((10.0, 10.0, 12.0))
        root = empty(nm, (x + w / 2, -40.0, 0.0), None, coll)
        root.rotation_euler = (0, 0, D(180))                 # front faces north (+Y)
        box(f"{nm}_b", (w, 10.0, h), (0, 5.0, h / 2), mat(["#EAE0C8", "#E2D2B4", "#EDE6D6"][k % 3], rough=0.9), root,
            bevel=0.04, coll=coll)
        decal(f"{nm}_front", f"{P}paris{k % 3}.png", (w - 0.1, 10.0), (0, -0.02, 5.0), root, coll=coll, rough=0.85)
        g = Geo()
        g.hip(0, 5.0, h, w + 0.4, 10.4, 3.2, top=1.5)
        g.obj(f"{nm}_roof", sm, coll, parent=root)
        for j in range(2):
            box(f"{nm}_chim{j}", (0.8, 1.6, 2.0), (-w * 0.3 + j * w * 0.6, 6.0, h + 2.4), stone("#D8C8B0"), root,
                bevel=0.02, coll=coll)
        x += w
        k += 1
    far_town(f"{P}pfar_s", coll, (-500, 500), (-520, -60), 700, 81, avoid=((DOME[0], DOME[1], 40),))
    far_town(f"{P}pfar_n", coll, (-500, 500), (60, 520), 600, 82)
    far_town(f"{P}pfar_w", coll, (-500, -70), (-60, 60), 160, 83)
    far_town(f"{P}pfar_e", coll, (70, 500), (-60, 60), 160, 84)
    dx, dy = DOME
    root = empty(f"{P}dome", (dx, dy, 0.0), None, coll)
    pm = mat(STONE, rough=0.8)
    gm = mat(GOLD, rough=0.25, metal=0.85)
    box(f"{P}dome_base", (50.0, 50.0, 18.0), (0, 0, 9.0), pm, root, bevel=0.1, coll=coll)
    cylinder(f"{P}dome_drum", 15.0, 14.0, (0, 0, 25.0), pm, root, verts=32, coll=coll)
    g = Geo()
    for k in range(24):
        a = 2 * math.pi * k / 24
        g.prism(15.6 * math.cos(a), 15.6 * math.sin(a), 18.0, 0.7, 12.0, n=8)
    g.obj(f"{P}dome_cols", mat("#F2ECE0", rough=0.6), coll, parent=root)
    d = sphere(f"{P}dome_cap", 14.5, (0, 0, 32.0), gm, root, segs=32, coll=coll)
    d.scale = (1.0, 1.0, 1.15)
    cylinder(f"{P}dome_lant", 2.5, 6.0, (0, 0, 51.0), gm, root, verts=16, coll=coll)
    cone(f"{P}dome_spire", 2.0, 9.0, (0, 0, 58.5), gm, root, verts=16, coll=coll)


def paris(coll):
    paris_ground(coll)
    palace(coll)
    wings(coll)
    arch(coll)
    railing(coll)
    fountain(coll)
    coach(f"{P}coach", (-27.0, -10.0, 0.0), D(20), coll)
    _near(f"{P}coach", -27.0, -10.0, 2.4)
    paris_trees(coll)
    guardhouse(coll)
    paris_houses(coll)
    for k, (x, y) in enumerate(((-20.0, PAL_Y - 2.2), (20.0, PAL_Y - 2.2), (-30.0, PAL_Y - 2.2), (30.0, PAL_Y - 2.2))):
        PR.plant_pot(f"{P}ppot{k}", (x, y, 0.0), s=1.6, coll=coll, seed=k)
        _near(f"{P}ppot{k}", x, y, 0.6)
    K.clouds(coll, center=(0.0, 0.0), seed=11, n=16, rmin=320, rmax=700, zmin=150, zmax=260)


# =============================================================================== THE CAMP ON THE CLIFFS
def camp_z(x, y):
    """Gentle rolling grass, the hills rising to the south, the cliff edge in the north (the face is a box)."""
    u = x - CX
    flat = ss((max(abs(u) - 50.0, -50.0 - y, 0.0)) / 20.0)    # flat in the camp itself (the grass tiles lie at 0)
    z = 0.25 * math.sin(u * 0.07) * math.cos(y * 0.05) * flat
    z += 18.0 * ss((-70.0 - y) / 120.0) * (0.8 + 0.2 * math.sin(u * 0.02))
    if y > CLIFF_Y:
        z -= 30.0 * ss((y - CLIFF_Y) / 3.0)
    return z


def camp_ground(coll):
    gm = mat("#5E9E40", rough=0.95, noise=0.18)
    grid(f"{P}c_land", CX - 400.0, CX + 400.0, -400.0, CLIFF_Y + 1.0, 8.0,
         lambda x, y: camp_z(x, y) - (0.06 if (abs(x - CX) < 79 and -79 < y < 31) else 0.0), gm, coll)
    grid(f"{P}c_land_fine", CX - 80.0, CX + 80.0, -80.0, 32.0, 4.0,
         lambda x, y: camp_z(x, y) - (0.03 if (abs(x - CX) < 53 and -53 < y < 33) else 0.0), gm, coll)
    tiles(f"{P}c_grass", f"{P}grass.png", 8.0, CX - 48.0, CX + 48.0, -48.0, 30.0, 0.0, coll, rough=0.95)
    box(f"{P}c_cliff", (800.0, 3.0, 40.0), (CX, CLIFF_Y + 2.4, -19.0), mat("#E8E4D6", rough=0.9, noise=0.12), None,
        bevel=0.3, coll=coll)
    box(f"{P}c_sea", (3000.0, 1600.0, 0.2), (CX, CLIFF_Y + 800.0, SEA_Z), mat("#2A78A8", rough=0.12, spec=0.7,
                                                                             noise=0.06), None, bevel=0, coll=coll)
    for i in range(6):
        for j in range(3):
            decal(f"{P}c_sea_t{i}_{j}", f"{P}sea.png", (30.0, 30.0), (CX - 75.0 + i * 30.0, CLIFF_Y + 20.0 + j * 30.0,
                                                                      SEA_Z + 0.12),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.12)
    # the dirt road along the cliff
    for k in range(20):
        decal(f"{P}c_road{k}", f"{P}gravel.png", (8.0, 4.0), (CX - 76.0 + k * 8.0, MARCH_Y, 0.014 + 0.001 * (k % 2)
                                                            + camp_z(CX - 76.0 + k * 8.0, MARCH_Y)),
              rot=(D(-90), 0, 0), coll=coll, rough=0.95)
    # England: the white cliffs far across the water, green on top
    box(f"{P}c_england", (2400.0, 40.0, 60.0), (CX, 470.0, SEA_Z + 20.0), mat("#EEEAE0", rough=0.9, noise=0.1), None,
        bevel=2.0, coll=coll)
    grid(f"{P}c_england_top", CX - 1200.0, CX + 1200.0, 488.0, 700.0, 40.0,
         lambda x, y: SEA_Z + 49.5 + 8.0 * math.sin(x * 0.01) * ss((y - 490.0) / 60.0), mat("#6A9A50", rough=0.95),
         coll)
    for k, (x, y) in enumerate(((CX - 120.0, 200.0), (CX + 160.0, 280.0))):
        ship = empty(f"{P}c_ship{k}", (x, y, SEA_Z), None, coll)
        box(f"{P}c_ship{k}_hull", (16.0, 4.0, 3.0), (0, 0, 1.0), wood("#5A3A22"), ship, bevel=0.6, coll=coll)
        for j, mx in enumerate((-4.0, 3.0)):
            cylinder(f"{P}c_ship{k}_m{j}", 0.2, 14.0, (mx, 0, 9.0), wood(WOOD_D), ship, verts=8, coll=coll)
            for h in (6.0, 11.0):
                box(f"{P}c_ship{k}_s{j}{h:.0f}", (0.2, 6.0 - h * 0.25, 4.0), (mx + 0.3, 0, h), mat("#F2EEE2",
                                                                                                   rough=0.8),
                    ship, bevel=0.1, coll=coll)


def tent(name, loc, rot_z, coll, s=1.0):
    """A white ridge tent (canvas, a dark doorway, two poles, guy ropes)."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    cm = image_mat(f"{P}tent.png", alpha=False, rough=0.85)
    L, W, H = 3.2 * s, 2.6 * s, 2.2 * s
    g = Geo()
    g.v += [(-W / 2, -L / 2, 0), (W / 2, -L / 2, 0), (W / 2, L / 2, 0), (-W / 2, L / 2, 0), (0, -L / 2, H), (0, L / 2, H)]
    g.f += [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2)]
    t = g.obj(f"{name}_c", cm, coll, parent=root)
    d = Geo()
    d.v += [(-0.45 * s, -L / 2 - 0.02, 0), (0.45 * s, -L / 2 - 0.02, 0), (0, -L / 2 - 0.02, 1.5 * s)]
    d.f += [(0, 1, 2)]
    d.obj(f"{name}_door", mat("#4A3E32", rough=0.9), coll, parent=root)
    for sy in (-1, 1):
        cylinder(f"{name}_pole{sy}", 0.04, H + 0.3, (0, sy * (L / 2 + 0.05), (H + 0.3) / 2), wood(WOOD_D), root,
                 verts=6, coll=coll)
    return t


def campfire(coll):
    fx, fy, fz = FIRE
    root = empty(f"{P}fire", (fx, fy, fz), None, coll)
    sm = mat("#8A8680", rough=0.9, noise=0.15)
    for k in range(10):
        a = 2 * math.pi * k / 10
        s = sphere(f"{P}fire_st{k}", 0.2, (0.75 * math.cos(a), 0.75 * math.sin(a), 0.08), sm, root, segs=8, coll=coll)
        s.scale = (1.2, 1.0, 0.7)
    for k in range(5):
        a = k * math.pi / 5
        box(f"{P}fire_log{k}", (1.0, 0.14, 0.14), (0, 0, 0.14), wood("#5A3A22"), root, rot=(0, D(-14), a), bevel=0.03,
            coll=coll)
    for k, (s, col, em) in enumerate(((0.42, "#FF7A1A", 6.0), (0.3, "#FFB030", 8.0), (0.17, "#FFE27A", 10.0))):
        fl = cone(f"{P}fire_fl{k}", s, 1.1 - k * 0.25, (0.05 * k, 0.0, 0.62 - k * 0.1), mat(col, emit=col,
                                                                                        emit_strength=em, rough=0.4),
                  root, verts=7, coll=coll)
        bumpy(fl, 0.03, 0.2)
        if hasattr(fl, "visible_shadow"):
            fl.visible_shadow = False
    C.point(f"{P}fire_light", (fx, fy, fz + 1.2), power=420, color="#FF9A40", radius=0.5)
    # a cooking tripod with a pot
    for k in range(3):
        a = 2 * math.pi * k / 3
        box(f"{P}fire_tri{k}", (0.05, 0.05, 2.0), (0.5 * math.cos(a), 0.5 * math.sin(a), 0.95), wood(WOOD_D), root,
            rot=(D(14) * math.sin(a), D(-14) * math.cos(a), 0), bevel=0, coll=coll)
    cylinder(f"{P}fire_pot", 0.24, 0.3, (0, 0, 1.2), mat("#2A2A2E", rough=0.4, metal=0.5), root, verts=14, coll=coll)
    for k, (x, y, a) in enumerate(LOGS):
        lg = empty(f"{P}seatlog{k}", (x, y, 0.0), None, coll)
        lg.rotation_euler = (0, 0, a + D(90))
        cylinder(f"{P}seatlog{k}_b", 0.22, 1.8, (0, 0, 0.2), wood("#6E4A2C", pscale=0.3), lg, rot=(0, D(90), 0),
                 verts=12, coll=coll)
        _near(f"{P}seatlog{k}", x, y, 1.0)


def hut(name, loc, rot_z, coll, k=0):
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    box(f"{name}_b", (5.0, 4.0, 2.6), (0, 2.0, 1.3), wood(["#9A7048", "#8A6440", "#A87A50"][k % 3], pscale=0.4),
        root, bevel=0.04, coll=coll)
    box(f"{name}_door", (1.0, 0.1, 2.0), (-1.2, -0.03, 1.0), wood(WOOD_D), root, bevel=0.02, coll=coll)
    box(f"{name}_win", (0.9, 0.1, 0.7), (1.2, -0.03, 1.6), mat("#2E3E5A", rough=0.3), root, bevel=0.02, coll=coll)
    g = Geo()
    g.hip(0, 2.0, 2.6, 5.6, 4.6, 1.5)
    g.obj(f"{name}_roof", mat("#C8A458", rough=0.95, noise=0.2), coll, parent=root)
    return root


def wagon(name, loc, rot_z, coll):
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    box(f"{name}_bed", (1.6, 3.0, 0.6), (0, 0, 0.95), wood("#8A6440", pscale=0.3), root, bevel=0.04, coll=coll)
    g = Geo()
    for k in range(6):
        g.box(0, -1.2 + k * 0.48, 1.2, 1.5, 0.06, 0.06)
    for sy in (-1, 1):
        for sx in (-1, 1):
            cylinder(f"{name}_w{sx}{sy}", 0.5, 0.1, (sx * 0.88, sy * 1.0, 0.5), mat("#5A3A22", rough=0.7), root,
                     rot=(0, D(90), 0), verts=16, coll=coll)
    frustum(f"{name}_hood", 0.85, 0.85, 2.8, (0, 0, 1.4), mat("#EEE6D2", rough=0.85), root, verts=10,
                   rot=(D(90), 0, 0), coll=coll)
    for j in range(2):
        barrel(f"{name}_bar{j}", (loc[0] + 1.6 + j * 0.8, loc[1] + 0.4, loc[2]), coll)
    return root


def tower_old(coll):
    x, y = TOWER
    root = empty(f"{P}tower", (x, y, camp_z(x, y) - 0.3), None, coll)
    st = stone("#B8AC92", 0.8)
    frustum(f"{P}tower_body", 4.2, 3.4, 18.0, (0, 0, 9.0), st, root, verts=20, coll=coll)
    cylinder(f"{P}tower_gal", 4.0, 0.5, (0, 0, 18.2), mat("#C8BCA2", rough=0.8), root, verts=20, coll=coll)
    g = Geo()
    for k in range(12):
        a = 2 * math.pi * k / 12
        g.box(3.7 * math.cos(a), 3.7 * math.sin(a), 18.4, 0.8, 0.8, 1.0, ang=a)
    g.obj(f"{P}tower_crown", mat("#C8BCA2", rough=0.8), coll, parent=root)
    cylinder(f"{P}tower_lamp", 1.6, 2.4, (0, 0, 19.6), mat("#F2E6C0", emit="#FFE2A0", emit_strength=0.6, rough=0.2),
             root, verts=12, coll=coll)
    cone(f"{P}tower_cap", 2.2, 2.6, (0, 0, 22.1), mat("#5A6478", rough=0.5), root, verts=12, coll=coll)
    win = Geo()
    for k in range(3):
        win.box(0.0, -3.9 + k * 0.15, 4.0 + k * 5.0, 0.7, 0.3, 1.4)
    win.obj(f"{P}tower_win", mat("#2E3A4A", rough=0.3), coll, parent=root)


def camp(coll):
    camp_ground(coll)
    campfire(coll)
    tower_old(coll)
    r = random.Random(91)
    k = 0
    for row, y in enumerate((-14.0, -22.0, -30.0, -38.0)):
        for i in range(10):
            x = CX - 36.0 + i * 8.0 + (4.0 if row % 2 else 0.0)
            if abs(x - CX) < 7.0 and y > -16.0:
                continue
            nm = f"{P}tent{k}"
            tent(nm, (x, y, camp_z(x, y) - 0.05), r.uniform(-0.15, 0.15), coll, s=r.uniform(0.95, 1.1))
            _near(nm, x, y, 2.2)
            k += 1
    for i, x in enumerate((-20.0, -9.0, 9.0, 20.0)):           # tents around the fire
        nm = f"{P}tent_f{i}"
        y = -9.0 - (2.0 if abs(x) > 15 else 0.0)
        tent(nm, (CX + x, y, camp_z(CX + x, y) - 0.05), D(10 if x < 0 else -10), coll)
        _near(nm, CX + x, y, 2.2)
    for i in range(6):
        x = CX - 45.0 + i * 18.0
        hut(f"{P}hut{i}", (x, -52.0, camp_z(x, -52.0) - 0.1), 0.0, coll, k=i)
    for i, (x, y, a) in enumerate(((CX + 10.0, 3.0, D(70)), (CX - 14.0, 4.0, D(-60)), (CX + 26.0, -2.0, D(10)))):
        wagon(f"{P}wagon{i}", (x, y, camp_z(x, y)), a, coll)
        _near(f"{P}wagon{i}", x, y, 2.4)
    for i, (x, y) in enumerate(((CX + 5.0, -1.0), (CX - 6.5, 1.0))):     # stacked drums (no weapons anywhere)
        for j in range(3):
            dr = empty(f"{P}cdrum{i}_{j}", (x + (j % 2) * 0.62, y, 0.45 * (j // 2) + camp_z(x, y)), None, coll)
            cylinder(f"{P}cdrum{i}_{j}_b", 0.3, 0.45, (0, 0, 0.23), mat("#E8DCC0", rough=0.6), dr, verts=16,
                     coll=coll)
            for z in (0.04, 0.42):
                cylinder(f"{P}cdrum{i}_{j}_r{z}", 0.32, 0.06, (0, 0, z), mat("#2A3A6A", rough=0.5), dr, verts=16,
                         coll=coll)
        _near(f"{P}cdrum{i}_0", x, y, 1.0)
    for i in range(3):                                             # hay for the horses
        x, y = CX + 34.0 + i * 1.6, -6.0
        PR.hay_bale(f"{P}hay{i}", (x, y, camp_z(x, y)), D(10 * i), coll=coll)
    g = Geo()                                                      # a fence along the road (cliff side)
    for i in range(40):
        x = CX - 78.0 + i * 4.0
        g.box(x, MARCH_Y + 4.5, camp_z(x, MARCH_Y + 4.5) - 0.1, 0.14, 0.14, 1.2)
        g.box(x + 2.0, MARCH_Y + 4.5, camp_z(x, MARCH_Y + 4.5) + 0.8, 4.0, 0.08, 0.12)
    g.obj(f"{P}c_fence", wood("#8A6440"), coll)
    for i in range(70):                                            # trees on the hills behind
        x, y = CX + r.uniform(-300, 300), r.uniform(-260, -70)
        PR.tree_lo(f"{P}ctree{i}", (x, y, camp_z(x, y) - 0.2), coll, kind="round", s=r.uniform(1.6, 2.4))
    for i in range(8):
        x, y = CX + r.uniform(-60, 60), r.uniform(-75, -58)
        PR.bush(f"{P}cbush{i}", (x, y, camp_z(x, y)), coll, s=1.2, seed=i)
    far_town(f"{P}cvillage", coll, (CX + 120, CX + 300), (-140, -60), 40, 93, cols=("#E8E0D0", "#D8C8B0"),
             roof="#8A4A3A", hmin=5.0, hmax=8.0, zf=camp_z)
    K.clouds(coll, center=(CX, 100.0), seed=13, n=16, rmin=300, rmax=650, zmin=140, zmax=240)


# =============================================================================== LONDON
def london_ground(coll):
    box(f"{P}l_ground", (900.0, 900.0, 0.2), (LX, 0.0, -0.1), mat("#6E6A66", rough=0.95, noise=0.1), None, bevel=0,
        coll=coll)
    tiles(f"{P}l_cob", f"{P}cobble.png", 4.0, LX - 60.0, LX + 60.0, -4.0, 4.0, 0.012, coll)
    for sy in (-1, 1):
        box(f"{P}l_pave{sy}", (124.0, 3.6, SIDE_Z), (LX, sy * 5.8, SIDE_Z / 2), mat("#A8A49A", rough=0.9), None,
            bevel=0.02, coll=coll)
        box(f"{P}l_curb{sy}", (124.0, 0.25, SIDE_Z + 0.02), (LX, sy * 4.1, SIDE_Z / 2), mat("#8A8680", rough=0.9),
            None, bevel=0.02, coll=coll)
        tiles(f"{P}l_flag{sy}_", f"{P}flags.png", 4.0, LX - 60.0, LX + 60.0, sy * 5.8 - 2.0, sy * 5.8 + 2.0,
              SIDE_Z + 0.01, coll, rough=0.9)


def terrace(name, x, front_y, coll, k, south=False, w=6.0, h=9.0, shop=None):
    """A brick terrace house of London (3 floors) with a white cornice and a chimney stack; shop = (png, sign_png,
    sign_w): a shop front on the ground floor."""
    root = empty(name, (x, front_y, SIDE_Z - 0.02), None, coll)
    root.rotation_euler = (0, 0, D(180) if south else 0.0)          # faces -Y (north row) or +Y (south row)
    box(f"{name}_b", (w, 9.0, h), (0, 4.5, h / 2), mat(BRICK[k % 4], rough=0.9, noise=0.08), root, bevel=0.03,
        coll=coll)
    decal(f"{name}_front", f"{P}london{k % 4}.png", (w - 0.05, h), (0, -0.015, h / 2), root, coll=coll, rough=0.85)
    box(f"{name}_cor", (w + 0.1, 0.5, 0.35), (0, 0.1, h + 0.1), mat("#E8E0D0", rough=0.8), root, bevel=0.03,
        coll=coll)
    box(f"{name}_roof", (w, 8.0, 1.6), (0, 4.5, h + 0.8), mat(SLATE, rough=0.6, pattern="shingles", pscale=0.6),
        root, bevel=0.1, coll=coll)
    box(f"{name}_chim", (w * 0.6, 0.9, 1.8), (0, 6.0, h + 2.4), stone("#9A5A42", 0.4), root, bevel=0.02, coll=coll)
    for j in range(4):
        cylinder(f"{name}_pot{j}", 0.16, 0.5, (-w * 0.22 + j * w * 0.15, 6.0, h + 3.5), mat("#B8603A", rough=0.8),
                 root, verts=8, coll=coll)
    if shop:
        png, spng, sw = shop
        sf = mat("#1E3A2E", rough=0.4, spec=0.6)
        box(f"{name}_shop", (w - 0.2, 0.3, 3.4), (0, -0.12, 1.7), sf, root, bevel=0.04, coll=coll)
        decal(f"{name}_shopwin", png, (3.2, 2.2), (0.5, -0.3, 1.6), root, coll=coll, rough=0.3)
        box(f"{name}_shopdoor", (1.0, 0.08, 2.4), (-2.0, -0.3, 1.2), mat("#2A2420", rough=0.5), root, bevel=0.02,
            coll=coll)
        box(f"{name}_fascia", (w - 0.1, 0.4, 0.7), (0, -0.25, 3.25), sf, root, bevel=0.03, coll=coll)
        sign(f"{name}_sign", spng, (sw, sw * 0.19 if sw > 2 else 0.36), (0, -0.47, 3.25), root, coll=coll)
    return root


def london(coll):
    london_ground(coll)
    k = 0
    x = LX - 42.0
    while x < LX + 42.0:
        if abs(x - SHOP[0]) < 0.5:
            terrace(f"{P}lhouseN{k}", x, FRONT_N, coll, 1, shop=(f"{P}shopwin.png", f"{P}sign_druck.png", 2.6))
        elif abs(x - (LX + 12.0)) < 0.5:
            terrace(f"{P}lhouseN{k}", x, FRONT_N, coll, 2, shop=(f"{P}shopwin.png", f"{P}sign_tee.png", 1.0))
        else:
            terrace(f"{P}lhouseN{k}", x, FRONT_N, coll, k, h=9.0 + (k % 3) * 0.8)
        if abs(x - (LX - 18.0)) < 0.5:
            terrace(f"{P}lhouseS{k}", x, FRONT_S, coll, 3, south=True,
                    shop=(f"{P}shopwin.png", f"{P}sign_baecker.png", 1.4))
        else:
            terrace(f"{P}lhouseS{k}", x, FRONT_S, coll, k + 2, south=True, h=9.0 + ((k + 1) % 3) * 0.8)
        x += 6.0
        k += 1
    for i in range(9):                                            # lanterns on both pavements
        for sy in (-1, 1):
            x = LX - 40.0 + i * 10.0 + (5.0 if sy > 0 else 0.0)
            nm = f"{P}llamp{i}{sy}"
            lantern(nm, (x, sy * 4.6, SIDE_Z), coll, h=3.2)
            _near(nm, x, sy * 4.6, 0.4)
    for i, (x, y) in enumerate(((LX - 4.5, 6.9), (LX + 16.0, -6.9), (LX - 22.0, 6.8))):
        barrel(f"{P}lbarrel{i}", (x, y, SIDE_Z), coll)
        _near(f"{P}lbarrel{i}", x, y, 0.6)
    for i, (x, y) in enumerate(((LX + 7.0, 6.6), (LX - 28.0, -6.6))):
        crates(f"{P}lcrates{i}", (x, y, SIDE_Z), coll, seed=i + 3)
        _near(f"{P}lcrates{i}", x, y, 1.2)
    pump = empty(f"{P}lpump", (LX - 14.0, -5.0, SIDE_Z), None, coll)        # a cast iron water pump
    im = mat("#2A3A34", rough=0.4, metal=0.4)
    cylinder(f"{P}lpump_b", 0.22, 1.5, (0, 0, 0.75), im, pump, verts=12, coll=coll)
    sphere(f"{P}lpump_t", 0.24, (0, 0, 1.55), im, pump, segs=10, coll=coll)
    box(f"{P}lpump_h", (0.06, 0.7, 0.06), (0, -0.3, 1.3), im, pump, rot=(D(20), 0, 0), bevel=0, coll=coll)
    box(f"{P}lpump_s", (0.1, 0.4, 0.1), (0, -0.25, 0.9), im, pump, bevel=0, coll=coll)
    _near(f"{P}lpump", LX - 14.0, -5.0, 0.6)
    cart = empty(f"{P}lcart", (LX + 22.0, 2.6, 0.0), None, coll)            # a handcart in the street
    cart.rotation_euler = (0, 0, D(80))
    box(f"{P}lcart_bed", (1.4, 2.2, 0.4), (0, 0, 0.75), wood("#9A7048", pscale=0.3), cart, bevel=0.04, coll=coll)
    for sx in (-1, 1):
        cylinder(f"{P}lcart_w{sx}", 0.55, 0.08, (sx * 0.78, 0.2, 0.55), mat("#5A3A22", rough=0.7), cart,
                 rot=(0, D(90), 0), verts=16, coll=coll)
        box(f"{P}lcart_h{sx}", (0.06, 1.6, 0.06), (sx * 0.5, -1.8, 0.7), wood(WOOD_D), cart, bevel=0, coll=coll)
    for j in range(5):
        box(f"{P}lcart_sack{j}", (0.5, 0.7, 0.35), (-0.35 + (j % 2) * 0.7, -0.6 + (j // 2) * 0.7, 1.1),
            mat("#C8B48A", rough=0.95), cart, bevel=0.12, coll=coll)
    _near(f"{P}lcart", LX + 22.0, 2.6, 1.8)
    for i, x in enumerate((LX - 33.0, LX + 30.0)):                # little front gardens with railings
        g = Geo()
        for j in range(16):
            g.prism(x - 2.4 + j * 0.32, FRONT_N - 0.6, SIDE_Z, 0.025, 1.1, n=4)
        g.box(x, FRONT_N - 0.6, SIDE_Z + 1.0, 5.0, 0.05, 0.05)
        g.obj(f"{P}lrail{i}", mat(IRON, rough=0.4, metal=0.5), coll)
        PR.plant_pot(f"{P}lpot{i}", (x + 1.6, FRONT_N - 0.3, SIDE_Z), s=1.0, coll=coll, seed=i)
    # the dome at the east end of the street, a spire in the west, the merged city around
    dx, dy = DOME_L
    root = empty(f"{P}ldome", (dx, dy, 0.0), None, coll)
    pm = mat("#E8E0CE", rough=0.8)
    lm = mat("#7A8A96", rough=0.5, metal=0.3)
    box(f"{P}ldome_base", (46.0, 40.0, 22.0), (0, 0, 11.0), pm, root, bevel=0.1, coll=coll)
    cylinder(f"{P}ldome_drum", 14.0, 14.0, (0, 0, 29.0), pm, root, verts=32, coll=coll)
    g = Geo()
    for k in range(24):
        a = 2 * math.pi * k / 24
        g.prism(14.6 * math.cos(a), 14.6 * math.sin(a), 22.0, 0.6, 13.0, n=8)
    g.obj(f"{P}ldome_cols", mat("#F2ECE0", rough=0.6), coll, parent=root)
    d = sphere(f"{P}ldome_cap", 13.6, (0, 0, 36.0), lm, root, segs=32, coll=coll)
    d.scale = (1.0, 1.0, 1.1)
    cylinder(f"{P}ldome_lant", 2.4, 7.0, (0, 0, 54.0), pm, root, verts=16, coll=coll)
    sphere(f"{P}ldome_ball", 1.2, (0, 0, 58.5), mat(GOLD, rough=0.3, metal=0.8), root, segs=12, coll=coll)
    for sx in (-1, 1):
        cylinder(f"{P}ldome_tw{sx}", 3.5, 30.0, (sx * 18.0, -18.0, 15.0), pm, root, verts=16, coll=coll)
        cone(f"{P}ldome_twc{sx}", 3.8, 8.0, (sx * 18.0, -18.0, 34.0), lm, root, verts=16, coll=coll)
    sp = empty(f"{P}lspire", (LX - 150.0, -8.0, 0.0), None, coll)
    box(f"{P}lspire_b", (8.0, 8.0, 24.0), (0, 0, 12.0), mat("#D8CCB4", rough=0.8), sp, bevel=0.05, coll=coll)
    cone(f"{P}lspire_c", 5.0, 30.0, (0, 0, 39.0), mat("#7A8A96", rough=0.5), sp, verts=8, coll=coll)
    far_town(f"{P}lfar_n", coll, (LX - 400, LX + 400), (25, 400), 520, 101,
             cols=("#A8503A", "#8E4A3A", "#C8B8A0", "#B4643E"), hmin=9.0, hmax=15.0,
             avoid=((DOME_L[0], DOME_L[1], 45),))
    far_town(f"{P}lfar_s", coll, (LX - 400, LX + 400), (-400, -25), 520, 102,
             cols=("#A8503A", "#8E4A3A", "#C8B8A0", "#B4643E"), hmin=9.0, hmax=15.0)
    far_town(f"{P}lfar_e", coll, (LX + 60, LX + 400), (-20, 20), 40, 103,
             cols=("#A8503A", "#C8B8A0"), hmin=9.0, hmax=14.0, avoid=((DOME_L[0], DOME_L[1], 45),))
    far_town(f"{P}lfar_w", coll, (LX - 400, LX - 60), (-20, 20), 40, 104,
             cols=("#A8503A", "#C8B8A0"), hmin=9.0, hmax=14.0, avoid=((LX - 150.0, -8.0, 12),))
    PR.bird_flock(f"{P}lbirds", (LX + 20.0, 30.0, 30.0), coll=coll, n=7, seed=4)
    K.clouds(coll, center=(LX, 0.0), seed=17, n=16, rmin=300, rmax=650, zmin=140, zmax=240)


# =============================================================================== THE PRINT SHOP
def print_shop(coll):
    room(f"{P}pr", PX, coll, wall_png=f"{P}plaster.png", floor="#7A5232", ceil="#A8987C", wall="#D8CCB4")
    for k in range(5):                                            # ceiling beams
        box(f"{P}pr_beam{k}", (0.3, 12.0, 0.3), (PX - 6.0 + k * 3.0, 0.0, 4.25), wood(WOOD_D), None, bevel=0.02,
            coll=coll)
    window_light(f"{P}pr_win", (PX + 0.0, 5.95, 2.2), (2.2, 1.8), coll)
    window_light(f"{P}pr_win2", (PX + 6.95, -1.0, 2.2), (1.8, 1.6), coll, rot=(0, 0, D(90)))
    # the cartoonist's slanted desk: legs, a board tilted 30 degrees facing -Y with the drawing, ink and a candle
    dx, dy = DESK
    root = empty(f"{P}desk", (dx, dy, 0.0), None, coll)
    wm = wood("#7A4E2C", pscale=0.3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}desk_leg{sx}{sy}", (0.08, 0.08, 1.0), (sx * 0.6, sy * 0.35, 0.5), wm, root, bevel=0.01,
                coll=coll)
    box(f"{P}desk_shelf", (1.3, 0.8, 0.05), (0, 0, 0.3), wm, root, bevel=0.01, coll=coll)
    bd = empty(f"{P}desk_boardp", (0, 0, DESK_Z), root, coll)
    bd.rotation_euler = (D(-60), 0, 0)                            # tilted back: the face looks up-forward
    box(f"{P}desk_board", (1.4, 0.06, 1.0), (0, 0.04, 0), wm, bd, bevel=0.01, coll=coll)
    decal(f"{P}desk_drawing", f"{P}drawing.png", (0.7, 0.91), (0, -0.002, 0), bd, coll=coll, rough=0.8)
    box(f"{P}desk_ledge", (1.2, 0.05, 0.05), (0, -0.04, -0.52), wm, bd, bevel=0.005, coll=coll)
    box(f"{P}desk_side", (0.5, 0.5, 0.05), (0.95, 0.0, 1.0), wm, root, bevel=0.01, coll=coll)
    box(f"{P}desk_sideleg", (0.06, 0.06, 1.0), (0.95, 0.0, 0.5), wm, root, bevel=0.0, coll=coll)
    cylinder(f"{P}desk_ink", 0.05, 0.08, (0.85, -0.1, 1.07), mat("#1A1A24", rough=0.2), root, verts=10, coll=coll)
    candle(f"{P}desk_candle", (dx + 1.05, dy + 0.12, 1.025), coll, power=40)
    stool = empty(f"{P}stool", (dx + 0.1, dy - 1.0, 0.0), None, coll)
    cylinder(f"{P}stool_s", 0.25, 0.06, (0, 0, 0.7), wm, stool, verts=14, coll=coll)
    for k in range(3):
        a = 2 * math.pi * k / 3
        box(f"{P}stool_l{k}", (0.05, 0.05, 0.7), (0.17 * math.cos(a), 0.17 * math.sin(a), 0.35), wm, stool,
            bevel=0, coll=coll)
    _near(f"{P}stool", dx + 0.1, dy - 1.0, 0.4)
    # the wooden hand press: two uprights, the head, the screw, the platen (moves), the bed with the sheet, the bar
    px, py = PRESS
    pr = empty(f"{P}press", (px, py, 0.0), None, coll)
    pw = wood("#6A4424", pscale=0.3)
    for sx in (-1, 1):
        box(f"{P}press_up{sx}", (0.26, 0.4, 2.5), (sx * 0.7, 0, 1.25), pw, pr, bevel=0.03, coll=coll)
    box(f"{P}press_head", (1.8, 0.44, 0.36), (0, 0, 2.05), pw, pr, bevel=0.03, coll=coll)
    box(f"{P}press_top", (1.9, 0.5, 0.2), (0, 0, 2.55), pw, pr, bevel=0.03, coll=coll)
    box(f"{P}press_bedb", (1.2, 1.6, 0.12), (0, -0.2, BED_Z - 0.06), pw, pr, bevel=0.02, coll=coll)
    box(f"{P}press_rail", (1.4, 2.2, 0.1), (0, -0.1, BED_Z - 0.2), pw, pr, bevel=0.02, coll=coll)
    for sy in (-1, 1):
        box(f"{P}press_rl{sy}", (0.12, 0.12, BED_Z - 0.2), (0, sy * 1.0 - 0.1, (BED_Z - 0.2) / 2), pw, pr, bevel=0,
            coll=coll)
    cylinder(f"{P}press_screw", 0.07, 0.7, (0, 0, 1.6), mat("#5A5A62", rough=0.3, metal=0.8), pr, verts=10,
             coll=coll)
    pl = empty(f"{P}press_platen", (px, py, BED_Z + 0.36), None, coll)          # its own root (animated)
    box(f"{P}press_platen_b", (0.9, 0.7, 0.14), (0, 0, 0), mat("#4A4A52", rough=0.4, metal=0.6), pl, bevel=0.02,
        coll=coll)
    box(f"{P}press_platen_s", (0.16, 0.16, 0.5), (0, 0, 0.3), mat("#5A5A62", rough=0.3, metal=0.8), pl, bevel=0,
        coll=coll)
    bar = empty(f"{P}press_bar", (px, py, 1.25), None, coll)                    # the lever (turns around z)
    bar.rotation_euler = (0, 0, D(70))                                         # at rest: points east-south-east
    box(f"{P}press_bar_b", (0.06, 1.1, 0.06), (0.0, -0.55, 0.0), mat("#3A3A42", rough=0.3, metal=0.8), bar,
        bevel=0, coll=coll)
    sphere(f"{P}press_bar_k", 0.07, (0.0, -1.1, 0.0), wood(WOOD_D), bar, segs=8, coll=coll)
    decal(f"{P}press_sheet", f"{P}caric.png", (0.5, 0.65), (px, py - 0.15, BED_Z + 0.012), rot=(D(-90), 0, 0),
               coll=coll, rough=0.8)
    _near(f"{P}press", px, py, 1.2)
    # the stack table
    sx_, sy_ = STACK
    box(f"{P}stack_t", (1.2, 0.9, 0.08), (sx_, sy_, 0.86), wood("#7A4E2C", pscale=0.3), None, bevel=0.02, coll=coll)
    for a in (-1, 1):
        for b in (-1, 1):
            box(f"{P}stack_l{a}{b}", (0.07, 0.07, 0.82), (sx_ + a * 0.52, sy_ + b * 0.38, 0.41),
                wood("#7A4E2C", pscale=0.3), None, bevel=0, coll=coll)
    st = empty(f"{P}stack", (sx_, sy_, 0.9), None, coll)                       # scale z grows (shots)
    box(f"{P}stack_b", (0.52, 0.66, 0.1), (0, 0, 0.05), mat("#F2EAD4", rough=0.85), st, bevel=0.005, coll=coll)
    decal(f"{P}stack_top", f"{P}caric.png", (0.5, 0.65), (0, 0, 0.102), st, rot=(D(-90), 0, 0), coll=coll,
          rough=0.8)
    _near(f"{P}stack_t", sx_, sy_, 0.8)
    # drying lines with prints, shelves of paper, crates
    for j, y in enumerate((-1.6, 0.4)):
        cylinder(f"{P}pr_line{j}", 0.01, 13.0, (PX, y, 3.4), mat("#8A7A60"), None, rot=(0, D(90), 0), verts=6,
                 coll=coll)
        for k in range(9):
            x = PX - 5.6 + k * 1.4 + j * 0.5
            d = decal(f"{P}pr_print{j}_{k}", f"{P}caric.png", (0.46, 0.6), (x, y - 0.01, 3.08), coll=coll, rough=0.8)
            one_sided(d)
            box(f"{P}pr_pback{j}_{k}", (0.46, 0.006, 0.6), (x, y + 0.004, 3.08), mat("#E8DEC4", rough=0.85), None,
                bevel=0, coll=coll)
    PR.bookshelf(f"{P}pr_shelf", (PX + 5.6, 5.6, 0.0), 0.0, w=2.0, h=2.2, coll=coll)
    for k in range(4):
        box(f"{P}pr_ream{k}", (0.6, 0.45, 0.25), (PX + 3.2 + (k % 2) * 0.65, 5.4, 0.125 + (k // 2) * 0.26),
            mat("#F2EAD4", rough=0.85), None, bevel=0.01, coll=coll)
    crates(f"{P}pr_crates", (PX - 5.6, -3.6, 0.0), coll, seed=9)
    _near(f"{P}pr_crates", PX - 5.6, -3.6, 1.2)
    # the chalk height mark on the back wall (the line at z = ROD_EN): a light plaster patch behind it
    cx, cy = CHALK
    box(f"{P}pr_chalkpatch", (1.3, 0.05, 2.6), (cx, 5.98, 1.4), mat("#5A4A3E", rough=0.95), None, bevel=0,
        coll=coll)
    d = decal(f"{P}pr_chalk", f"{P}chalk157.png", (1.0, 0.4), (cx, cy + 0.06, ROD_EN - 0.1), coll=coll, rough=0.9)
    one_sided(d)
    for k, z in enumerate((1.2, 1.45, 2.05)):                     # older faint marks
        box(f"{P}pr_oldmark{k}", (0.3, 0.01, 0.02), (cx - 0.2, 5.945, z), mat("#C8C0B4", rough=0.9), None, bevel=0,
            coll=coll)
    for k, (x, y) in enumerate(((PX - 3.0, 0.0), (PX + 3.0, 0.0))):
        C.point(f"{P}pr_light{k}", (x, y, 3.6), power=420, color="#FFE6C8", radius=0.8)
    C.point(f"{P}pr_fill", (PX, -4.0, 2.6), power=380, color="#FFF0E0", radius=1.0)


# =============================================================================== THE MAP ROOM
def map_room(coll):
    room(f"{P}mr", MX, coll, wall_png=f"{P}panel.png", floor="#6A4A2E", ceil="#D8CCB4", wall="#7A8EA0")
    window_light(f"{P}mr_win", (MX - 3.5, 5.95, 2.3), (1.8, 2.0), coll)
    window_light(f"{P}mr_win2", (MX + 3.5, 5.95, 2.3), (1.8, 2.0), coll)
    tx, ty, _ = MTABLE
    tm = wood("#5A3A20", pscale=0.4)
    box(f"{P}mr_table", (2.6, 1.9, 0.1), (tx, ty, MTABLE_Z - 0.05), tm, None, bevel=0.02, coll=coll)
    box(f"{P}mr_tskirt", (2.4, 1.7, 0.18), (tx, ty, MTABLE_Z - 0.19), tm, None, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder(f"{P}mr_tleg{sx}{sy}", 0.07, MTABLE_Z - 0.2, (tx + sx * 1.1, ty + sy * 0.75,
                                                                     (MTABLE_Z - 0.2) / 2),
                     tm, None, verts=10, coll=coll)
    sign(f"{P}mr_map", f"{P}map.png", (2.0, 1.4), (tx, ty, MAP_Z), rot=(D(-90), 0, 0), coll=coll, rough=0.8)
    # the chandelier with candles
    gm = mat(GOLD, rough=0.3, metal=0.8)
    cylinder(f"{P}mr_chain", 0.02, 1.4, (tx, ty, 3.7), gm, None, verts=6, coll=coll)
    cylinder(f"{P}mr_ring", 0.6, 0.06, (tx, ty, 3.0), gm, None, verts=20, coll=coll)
    for k in range(6):
        a = 2 * math.pi * k / 6
        candle(f"{P}mr_cand{k}", (tx + 0.6 * math.cos(a), ty + 0.6 * math.sin(a), 3.03), coll, light=k % 2 == 0,
               power=60)
    PR.bookshelf(f"{P}mr_shelf", (MX + 5.0, 5.6, 0.0), 0.0, w=2.4, h=2.4, coll=coll)
    PR.bookshelf(f"{P}mr_shelf2", (MX - 5.6, -2.0, 0.0), D(-90), w=2.4, h=2.4, coll=coll)
    for k, (x, y) in enumerate(((MX - 5.0, 4.6), (MX + 5.6, -1.0))):
        PR.plant_pot(f"{P}mr_pot{k}", (x, y, 0.0), s=1.2, coll=coll, seed=k + 4)
    PR.rug(f"{P}mr_rug", (tx, ty, 0.0), size=(5.0, 4.0), col="#7A2A2A", border="#D8B860", coll=coll)
    C.point(f"{P}mr_light", (tx, ty - 0.5, 3.4), power=380, color="#FFE2B8", radius=0.8)
    C.point(f"{P}mr_fill", (tx, ty - 4.5, 2.6), power=360, color="#FFF0E0", radius=1.0)


# =============================================================================== THE ISLAND ROOM
def coat_on_table(coll):
    """Napoleon's grey coat laid out flat on the table (sleeves spread) and his black hat beside it."""
    tx, ty, _ = TABLE
    z = TABLE_Z + 0.02
    root = empty(f"{P}coat", (tx - 0.25, ty, z), None, coll)
    gm = mat("#8A8C90", rough=0.75, noise=0.05)
    box(f"{P}coat_body", (0.8, 1.15, 0.05), (0, 0.0, 0.025), gm, root, bevel=0.02, coll=coll)
    decal(f"{P}coat_front", "ti_napo_back.png", (0.74, 0.74), (0, 0.2, 0.052), root, rot=(D(-90), 0, 0), coll=coll,
          rough=0.8)
    for sx in (-1, 1):
        box(f"{P}coat_sleeve{sx}", (0.75, 0.28, 0.06), (sx * 0.65, 0.3, 0.03), gm, root, rot=(0, 0, D(sx * 12)),
            bevel=0.02, coll=coll)
        box(f"{P}coat_cuff{sx}", (0.16, 0.3, 0.07), (sx * 1.0, 0.38, 0.035), mat("#9A9CA0", rough=0.75), root,
            rot=(0, 0, D(sx * 12)), bevel=0.02, coll=coll)
    box(f"{P}coat_collar", (0.5, 0.14, 0.07), (0, 0.56, 0.035), mat("#9A9CA0", rough=0.75), root, bevel=0.02,
        coll=coll)
    hat = empty(f"{P}hat", (tx + 0.85, ty + 0.15, z), None, coll)
    hat.rotation_euler = (0, 0, D(-15))
    felt = mat("#141418", rough=0.55)
    box(f"{P}hat_crown", (0.55, 0.42, 0.16), (0, 0, 0.08), felt, hat, bevel=0.06, coll=coll)
    for sy in (-1, 1):
        box(f"{P}hat_flap{sy}", (0.9, 0.05, 0.28), (0, sy * 0.13, 0.16), felt, hat, rot=(D(-sy * 14), 0, 0),
            bevel=0.025, coll=coll)
    box(f"{P}hat_loop", (0.03, 0.01, 0.14), (0.28, -0.18, 0.24), mat(GOLD, metal=0.8, rough=0.3), hat, bevel=0,
        coll=coll)


def island_room(coll):
    room(f"{P}is", HX, coll, wall_png=f"{P}wallpaper.png", floor="#6A4A2E", ceil="#C8BCA4", wall="#5E7A5A")
    # the window with the sea and the rocky island behind
    wx = HX - 2.4
    box(f"{P}is_view", (3.0, 0.05, 2.0), (wx, 6.2, 2.3), image_mat(f"{P}island.png", alpha=False, unlit=True,
                                                                   unlit_strength=1.0), None, bevel=0, coll=coll)
    box(f"{P}is_hole", (2.2, 0.35, 1.8), (wx, 6.1, 2.3), mat("#1E1E24"), None, bevel=0, coll=coll)
    fm = wood("#EDE6D8", pscale=0.4)
    for sx in (-1, 1):
        box(f"{P}is_wf{sx}", (0.12, 0.12, 1.9), (wx + sx * 1.1, 5.95, 2.3), fm, None, bevel=0.01, coll=coll)
    for z in (1.4, 3.2):
        box(f"{P}is_wfh{z}", (2.3, 0.12, 0.12), (wx, 5.95, z), fm, None, bevel=0.01, coll=coll)
    box(f"{P}is_wmv", (0.05, 0.08, 1.8), (wx, 5.95, 2.3), fm, None, bevel=0, coll=coll)
    box(f"{P}is_wmh", (2.2, 0.08, 0.05), (wx, 5.95, 2.6), fm, None, bevel=0, coll=coll)
    for sx in (-1, 1):                                            # curtains
        c = box(f"{P}is_curt{sx}", (0.5, 0.12, 2.6), (wx + sx * 1.45, 5.85, 2.2), mat("#8A2A2A", rough=0.85,
                                                                                    noise=0.08),
                None, bevel=0.05, coll=coll)
        bumpy(c, 0.02, 0.1)
    C.point(f"{P}is_winlight", (wx, 4.6, 2.4), power=160, color="#C8D4F0", radius=1.0)
    # the table with the coat and the hat, candles
    tx, ty, _ = TABLE
    tm = wood("#5A3A20", pscale=0.4)
    box(f"{P}is_table", (2.8, 1.4, 0.08), (tx, ty, TABLE_Z - 0.04), tm, None, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder(f"{P}is_tleg{sx}{sy}", 0.06, TABLE_Z - 0.08, (tx + sx * 1.25, ty + sy * 0.6,
                                                                     (TABLE_Z - 0.08) / 2),
                     tm, None, verts=10, coll=coll)
    coat_on_table(coll)
    candle(f"{P}is_cand0", (tx - 1.2, ty + 0.5, TABLE_Z), coll, power=70)
    candle(f"{P}is_cand1", (tx + 1.25, ty + 0.5, TABLE_Z), coll, power=70)
    # the fireplace with a clock on the west wall (faces +X)
    fx = HX - 6.85
    box(f"{P}is_fire", (0.5, 2.2, 1.4), (fx, 0.0, 0.7), mat("#E8E0D0", rough=0.6), None, bevel=0.03, coll=coll)
    box(f"{P}is_firehole", (0.1, 1.2, 0.9), (fx + 0.22, 0.0, 0.45), mat("#1A1418", rough=0.9), None, bevel=0,
        coll=coll)
    box(f"{P}is_mantel", (0.7, 2.5, 0.1), (fx + 0.05, 0.0, 1.45), mat("#E8E0D0", rough=0.6), None, bevel=0.02,
        coll=coll)
    for k in range(3):
        fl = cone(f"{P}is_ember{k}", 0.12 - k * 0.02, 0.4, (fx + 0.15, -0.3 + k * 0.3, 0.2),
                  mat("#FF8A2A", emit="#FF7A1A", emit_strength=5.0), None, verts=6, coll=coll)
        if hasattr(fl, "visible_shadow"):
            fl.visible_shadow = False
    C.point(f"{P}is_firelight", (fx + 0.8, 0.0, 0.6), power=160, color="#FF9A50", radius=0.4)
    box(f"{P}is_clock", (0.25, 0.5, 0.6), (fx + 0.05, 0.0, 1.8), mat("#C8A048", rough=0.3, metal=0.7), None,
        bevel=0.05, coll=coll)
    candle(f"{P}is_cand2", (fx + 0.05, -0.9, 1.5), coll, power=50)
    candle(f"{P}is_cand3", (fx + 0.05, 0.9, 1.5), coll, light=False)
    PR.armchair(f"{P}is_chair", (HX - 4.4, -2.2, 0.0), D(-60), coll=coll)
    _near(f"{P}is_chair", HX - 4.4, -2.2, 1.0)
    PR.bookshelf(f"{P}is_shelf", (HX + 4.6, 5.6, 0.0), 0.0, w=2.4, h=2.4, coll=coll)
    PR.rug(f"{P}is_rug", (tx, ty - 0.6, 0.0), size=(4.4, 3.2), col="#6A3A2A", border="#C8A860", coll=coll)
    for k, (x, y) in enumerate(((HX + 6.2, 2.0), (HX - 6.2, 4.8))):
        PR.plant_pot(f"{P}is_pot{k}", (x, y, 0.0), s=1.1, coll=coll, seed=k + 7)
    C.point(f"{P}is_fill", (tx, ty - 4.0, 2.6), power=260, color="#FFD8B0", radius=1.0)
    C.point(f"{P}is_top", (tx, ty, 3.4), power=200, color="#FFD0A0", radius=0.8)


# =============================================================================== build
def hide_blockers(cams, target, margin=0.6, extra=()):
    """Hides (for this shot) every NEAR thing standing close to a line camera -> target."""
    _lists()
    names = []
    tx, ty = target[0], target[1]
    for nm, x, y, rad in list(NEAR) + list(extra):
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


def build(coll=None):
    """Builds the whole world (build_world.py --world napoleon_klein)."""
    sc = bpy.context.scene
    K.sky(sc)
    NEAR.clear()
    coll = coll or C.collection(LOC_PARIS)
    paris(coll)
    camp(C.collection(LOC_CAMP))
    london(C.collection(LOC_LONDON))
    print_shop(C.collection(LOC_PRINT))
    map_room(C.collection(LOC_MAP))
    island_room(C.collection(LOC_ISLAND))
    _tag()
    mood("paris")
    K.only(LOC_PARIS)
    print("NAPOLEON KLEIN:", len(bpy.data.objects), "objects")
    return coll
