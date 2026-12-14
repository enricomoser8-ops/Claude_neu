"""EDISON 1879: Menlo Park (New Jersey) with Edison's long white wooden laboratory, his lab inside, Joseph Swan's
little lab in England at night, the packed lecture hall of Swan's demonstration, the courtroom, the bulb factory
and an English street. World of videos/09-edison ("Edison hat die Glühbirne nicht erfunden").

Layout (x = east, y = north; 1 unit = 1 m; characters stand at GZ):
- LOC_ed_menlo (around the origin): a dirt ROAD along x (y = -3 .. 3). North of it, behind a white picket fence
  (y = 6.5, a gap at the gate), the landmark: the LAB, a long white two-storey clapboard building (x = -16 .. 16,
  front at LAB_Y = 10.5, gable roof, rows of windows, a small entrance PORCH with the LABOR sign over it and a
  DOOR that opens outwards: the pivot ed_labdoor, rot z 0 = shut, -88 deg = open; a dark hallway behind it). Next
  to it the brick machine shop with a tall chimney (CHIMNEY: top of it, for K.smoke) and the brick office. South of
  the road a row of little HOUSES (front at HOUSE_Y = -9, facing north): house k has its two front windows in the
  material ed_hwin{k} (key_emission lights them), a porch, a door. Gas LAMPS along the south side of the road
  (ed_gas{k}: the flame ed_gas{k}_flame with the material ed_gasflame{k}, a point light ed_gas{k}_light),
  telegraph poles and wires along the north side, trees, a small railway with the station (BAHNHOF sign), fields,
  hay, farms and low hills all around.
- LOC_ed_lab (x = LX): Edison's lab upstairs: the long LAB TABLE (materials in jars, the bulb stand TEST, the knife
  switch with the blade ed_l_blade on the pivot ed_l_switch (rot y -70 deg = open, 0 = closed), the battery jars,
  the tray of dead bulbs TRAY), shelves full of bottles, the WALL CLOCK with the hand pivots ed_l_hhand and
  ed_l_mhand (they turn about y: + = clockwise), the little pipe organ, two STOOLS, windows (day), gas lamps.
- LOC_ed_swanlab (x = SX): Swan's small lab in England at night: a bench with flasks, a bell jar on a vacuum pump,
  an oil lamp, shelves of bottles, a night window with the moon.
- LOC_ed_hall (x = HX): the lecture hall: a stage (top STAGE_Z) with a demonstration table and a lectern, the chalk
  board with a drawn bulb, raked benches (row k at hall_row(k)); rows 2-6 are packed with simple seated figures,
  rows 0-1 are left for the rigged audience of the shots. Night windows, gas chandeliers.
- LOC_ed_court (x = CX): the courtroom: the judge's high bench (JUDGE seat, the gavel block), two tables (EDT for
  Edison, SWT for Swan), spectator benches with simple figures, dark wood panelling, high windows. No flags.
- LOC_ed_factory (x = FX): the bulb factory: the long packing table with rows of bulbs and boxes, the glowing test
  RACK on the back wall, stacks of bulb boxes, hanging bulb lamps, brick walls, big windows.
- LOC_ed_england (x = EX): an English street: cobbles, brick terraces on both sides (windows glow in the night
  mood), gas lamps (night lights), Swan's house, the SHOP (north row, the EDISWAN sign goes to SIGN_SPOT; the shot
  brings the sign), the clock tower at the west end of the street, the moon (night).
Moods: "menlo" (bright spring day), "lab", "swanlab", "hall", "court", "factory" (interiors, exposure < 0),
"london_night" (clear blue night, windows and lamps lit), "london_day".
No flags anywhere, no symbols, no logos; text only on the short German signs of make_textures_edison.py, all one
sided (backface culling).

    blender -b --factory-startup -P tools/blender/build_world.py -- --world edison1879 --out assets/blender/edison1879.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, _link
from .rig import frustum
from .tex import decal

D = math.radians
P = "ed_"                                   # prefix of every object and texture of this world
GZ = 0.02                                   # where feet stand (above the ground decals, all <= 0.016)

LOC_MENLO = "LOC_ed_menlo"
LOC_LAB = "LOC_ed_lab"
LOC_SWAN = "LOC_ed_swanlab"
LOC_HALL = "LOC_ed_hall"
LOC_COURT = "LOC_ed_court"
LOC_FACTORY = "LOC_ed_factory"
LOC_ENG = "LOC_ed_england"

# ---------------------------------------------------------------- Menlo Park
ROAD_Y = 0.0                                # the dirt road along x (6 m wide)
LAB = (0.0, 15.0)                           # centre of the lab building (32 x 9 m)
LAB_Y = 10.5                                # its front (faces south, -Y)
LAB_H = 8.0                                 # wall height (two storeys), the roof ridge at LAB_H + 3.2
DOOR = (0.0, LAB_Y, 0.0)                    # the lab door (1.4 x 2.6 m), the pivot ed_labdoor at its west edge
DOOR_IN = (0.0, LAB_Y + 0.9, GZ)            # a point inside the doorway (Edison comes out from here)
PORCH = (0.0, LAB_Y - 1.0, GZ)              # in front of the door under the porch roof
SIGN_LABOR = (0.0, LAB_Y - 0.04, 4.15)      # the LABOR sign (2.0 x 0.5, faces south)
FENCE_Y = 6.5
GATE = (0.0, FENCE_Y, GZ)                   # the gap in the fence (2.4 m)
HOUSE_Y = -9.0                              # front line of the little houses (they face north, +Y)
HOUSES = [-36.0, -24.0, -12.0, 0.0, 12.0, 24.0, 36.0]   # their centres (x); house k: window material ed_hwin{k}
HOUSE_W = 7.0
GAS = [(-30.0, -4.6), (-14.0, -4.6), (6.0, -4.6), (22.0, -4.6), (38.0, -4.6)]   # gas lamps ed_gas{k}
GAS_LANTERN_Z = 3.7                         # centre of the lantern (the flame at about GAS_LANTERN_Z - 0.05)
CHIMNEY = (25.5, 19.5, 13.2)                # top of the machine shop chimney (K.smoke)
STATION = (-34.0, 33.5)                     # the little station (front faces south), the rails at RAIL_Y
RAIL_Y = 38.0

# ---------------------------------------------------------------- interiors
LX = 300.0                                  # Edison's lab (LOC_ed_lab)
TABLE = (LX, 1.0)                           # centre of the lab table (3.6 x 1.3 m, long side along x)
TOP = 0.95                                  # its top
TEST = (LX + 0.1, 0.9, TOP + 0.07)          # where the test bulb stands (root of an EP.bulb: bottom of its base)
SWITCH = (LX + 0.75, 1.2, TOP + 0.07)       # the knife switch hinge (the blade points +x, handle at +0.31)
TRAY = (LX + 1.35, 0.62, TOP)               # the tray of dead bulbs (0.6 x 0.42 m, inner floor at TOP + 0.03)
JARS = [(LX - 1.55 + 0.27 * k, 1.25) for k in range(5)]   # the material jars (thread, bamboo, paper, hair, wire)
CLOCK = (LX - 3.0, 5.82, 2.9)               # the wall clock centre (0.9 m face, faces south)
STOOLS = [(LX - 2.75, 2.2), (LX + 2.75, 2.3)]
STOOL_H = 0.72                              # seat height of the stools
LAB_BACK = 6.0                              # the back wall (y)

SX = 360.0                                  # Swan's lab (LOC_ed_swanlab)
BENCH = (SX, 1.4)                           # the bench (3.0 x 1.0 m), top at BENCH_Z
BENCH_Z = 0.95
SWAN_SPOT = (SX - 0.2, 2.35, GZ)            # where Swan stands behind the bench (faces south)
SWAN_WIN = (SX + 2.6, 3.9, 2.2)             # the night window (1.6 x 1.4)

HX = 420.0                                  # the lecture hall (LOC_ed_hall)
STAGE_Y = 3.0                               # front edge of the stage
STAGE_Z = 0.8
DEMO = (HX, 4.6)                            # the demonstration table on the stage, top at DEMO_Z
DEMO_Z = STAGE_Z + 0.9
LECTERN = (HX + 2.4, 4.4)
HALLBOARD = (HX, 7.84, STAGE_Z + 2.7)       # the chalk board (4.0 x 2.4, faces south)
ROWS = 7
ROW_SEAT = 0.5                              # bench seat height above the row floor
RIGGED_ROWS = (0, 1)                        # rows left empty for the shots

CX = 480.0                                  # the courtroom (LOC_ed_court)
DAIS_Z = 1.0
JUDGE = (CX, 5.1, DAIS_Z)                   # the judge's chair (on the dais), seat JUDGE_SEAT above it
JUDGE_SEAT = 0.75
DESK_Z = 2.15                               # top of the judge's bench (desk)
GAVEL_BLOCK = (CX + 0.75, 3.95, DESK_Z)     # the sound block for the gavel
EDT = (CX - 2.6, 0.6)                       # Edison's table (2.2 x 0.9), top at CT_Z
SWT = (CX + 2.6, 0.6)                       # Swan's table
CT_Z = 0.85

FX_ = 540.0                                 # the factory (LOC_ed_factory)
PTABLE = (FX_, 0.6)                         # the packing table (5.0 x 1.3), top at PT_Z
PT_Z = 0.9
RACK = (FX_ - 3.2, 5.55, 1.2)               # the test rack (bottom centre; 4.0 wide, 3 rows of 10 glowing bulbs)
FACT_BACK = 6.0

EX = -600.0                                 # the English street (LOC_ed_england)
STREET_HALF = 4.0                           # cobbles y = -4 .. 4, pavements to +-6
ROW_N = 6.0                                 # front of the north row (faces south)
ROW_S = -6.0                                # front of the south row (faces north)
SWAN_HOUSE = (EX - 6.0, ROW_N)              # Swan's house (north row), its door at x = EX - 6
SHOP = (EX + 12.0, ROW_N)                   # the shop (north row): display window, door, the fascia board
SIGN_SPOT = (EX + 12.0, ROW_N - 0.08, 3.55) # where the EDISWAN sign hangs (3.6 x 0.8, faces south)
TOWER = (EX - 92.0, 0.0)                    # the clock tower at the west end of the street
ENG_LAMPS = [(EX + x, sy * 5.2) for x in (-42.0, -24.0, -6.0, 12.0, 30.0, 48.0) for sy in (-1, 1)]

MOODS = {
    # Menlo Park: bright spring day, deep blue sky, fresh green; the sun from the south-east (faces turned to the
    # road get a warm side light)
    "menlo": dict(ground="#5A6E4A", horizon="#DCEAF4", zenith="#2C70D2", strength=1.05, sun=3.2, sun_col="#FFF0D8",
                  sun_rot=(44, -30), fill=0.85, fill_col="#A4C2FF", haze=(130.0, 1000.0, 0.26, "#D6E4EE"),
                  clouds=("#FFFFFF", 0.45)),
    # Edison's lab: daylight through the windows, warm gas lamps (white shirts: below 0)
    "lab": dict(exposure=-0.3, ground="#5A6E4A", horizon="#DCEAF4", zenith="#2C70D2", strength=0.9, sun=1.4,
                sun_col="#FFF0DC", sun_rot=(36, -20), fill=0.85, fill_col="#C8D4FF", haze=(150.0, 1000.0, 0.12,
                                                                                        "#D6E4EE"),
                clouds=("#FFFFFF", 0.45)),
    # Swan's lab at night: an oil lamp, a cool moonlit window
    "swanlab": dict(exposure=-0.3, ground="#10244A", horizon="#3A5A9E", zenith="#0E1E52", strength=0.8, sun=0.9,
                    sun_col="#BCD0FF", sun_rot=(40, -20), fill=0.9, fill_col="#7A90E0", haze=None,
                    clouds=("#8A9ACA", 0.3), night=True),
    # the lecture hall in the evening: gas chandeliers
    "hall": dict(exposure=-0.3, ground="#10244A", horizon="#3A5A9E", zenith="#0E1E52", strength=0.8, sun=1.1,
                 sun_col="#FFE8C8", sun_rot=(38, -18), fill=0.95, fill_col="#C8C0FF", haze=None,
                 clouds=("#8A9ACA", 0.3), night=True),
    # the courtroom: grey daylight from high windows
    "court": dict(exposure=-0.3, ground="#5A6E8A", horizon="#D8E2EC", zenith="#4A7AC0", strength=0.9, sun=1.4,
                  sun_col="#FFF2E0", sun_rot=(40, -16), fill=0.95, fill_col="#C0CCFF", haze=None,
                  clouds=("#FFFFFF", 0.45)),
    # the factory: daylight + hundreds of warm bulbs
    "factory": dict(exposure=-0.3, ground="#5A6E8A", horizon="#DCEAF4", zenith="#2C70D2", strength=0.9, sun=1.5,
                    sun_col="#FFF0DC", sun_rot=(40, -18), fill=0.9, fill_col="#C8D4FF", haze=None,
                    clouds=("#FFFFFF", 0.45)),
    # the English street at night: CLEAR night, deep blue sky, moon, warm windows and gas lamps (never murky)
    "london_night": dict(ground="#0A1428", horizon="#4A72C0", zenith="#0A1C4E", strength=1.3, sun=2.2,
                         sun_col="#B8CCFF", sun_rot=(40, 70), fill=1.0, fill_col="#6A8AE0",
                         haze=(90.0, 620.0, 0.3, "#24386A"), clouds=("#8C9CE0", 0.45), night=True),
    # the English street by day: soft bright overcast-blue
    "london_day": dict(ground="#5A6470", horizon="#E2E8EE", zenith="#5A88CC", strength=1.05, sun=2.8,
                       sun_col="#FFF2E0", sun_rot=(46, -24), fill=0.95, fill_col="#B0C4F0",
                       haze=(110.0, 900.0, 0.28, "#DCE2EA"), clouds=("#FFFFFF", 0.45)),
}

WHITE = "#ECE6D8"                           # the lab's clapboard (off-white, never pure white)
TRIM = "#F2EEE4"
WOOD = "#8A6038"
WOOD_D = "#5E3E22"
BRICK = ["#9A4A36", "#8A4232", "#A85A3E", "#7E3E30", "#94503A"]
GRASS = "#6E9A4A"

NEAR = []                                   # (name, x, y, radius): hideable things near the sets


def mood(name="menlo"):
    K.mood(MOODS, name)


def _night_windows():
    """mood extra: the English windows glow at night, the moon shows only at night."""
    m = bpy.data.materials.get(f"{P}e_win")
    night = _cur_night()
    if m is not None and m.node_tree:
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is not None:
            b.inputs["Emission Strength"].default_value = 2.6 if night else 0.0
    moon = bpy.data.objects.get(f"{P}e_moon")
    if moon is not None:
        moon.hide_render = not night
        moon.hide_viewport = not night


_STATE = {"night": False}


def _cur_night():
    return _STATE["night"]


def _set_night():
    _STATE["night"] = True
    _night_windows()


def _set_day():
    _STATE["night"] = False
    _night_windows()


MOODS["london_night"]["extra"] = _set_night
MOODS["london_day"]["extra"] = _set_day
MOODS["menlo"]["extra"] = _set_day


def _tag():
    """Writes NEAR on the objects (custom properties are saved in the .blend): render_shot.py reopens the .blend
    for each shot without running build(), so the list is read back from the objects (_lists)."""
    for nm, x, y, r in NEAR:
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob["ed_near"] = (float(x), float(y), float(r))


def _lists():
    if NEAR:
        return
    for ob in bpy.data.objects:
        try:
            nr = ob.get("ed_near")
            if nr is not None:
                NEAR.append((ob.name, float(nr[0]), float(nr[1]), float(nr[2])))
        except Exception:
            pass


def _near(name, x, y, r):
    NEAR.append((name, x, y, r))


def one_sided(ob):
    """A text decal readable from its front only (back faces culled: never mirrored from behind)."""
    for sl in ob.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return ob


def wood(col=WOOD, rough=0.85, pscale=0.5):
    return mat(col, rough=rough, noise=0.12, pattern="planks", pscale=pscale)


def brick(col=BRICK[0], pscale=1.0):
    return mat(col, rough=0.9, noise=0.12, pattern="bricks", pscale=pscale, mortar="#C8BCA8")


def siding(col=WHITE):
    return mat(col, rough=0.8, noise=0.05, pattern="siding")


def flatd(name, png, size, loc, coll, rot_z=0.0, rough=0.9):
    """A ground decal lying flat (z = loc z)."""
    return decal(name, png, size, loc, rot=(D(-90), 0, rot_z), coll=coll, rough=rough)


# =============================================================================== merged geometry
class Geo:
    """A mesh under construction: many small shapes merged into ONE object."""

    def __init__(self):
        self.v, self.f = [], []

    def box(self, cx, cy, z0, sx, sy, sz, ang=0.0):
        ca, sa = math.cos(ang), math.sin(ang)
        k = len(self.v)
        for zz in (z0, z0 + sz):
            for lx, ly in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)):
                self.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, zz))
        self.f += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4),
                   (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]

    def prism(self, x, y, z0, r, h, n=8, r_top=None):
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
        self.f.append(tuple(k + i for i in reversed(range(n))))

    def cone(self, x, y, z0, r, h, n=8):
        k = len(self.v)
        for i in range(n):
            a = 2 * math.pi * i / n
            self.v.append((x + r * math.cos(a), y + r * math.sin(a), z0))
        self.v.append((x, y, z0 + h))
        for i in range(n):
            self.f.append((k + i, k + (i + 1) % n, k + n))
        self.f.append(tuple(k + i for i in reversed(range(n))))

    def gable(self, cx, cy, z0, sx, sy, h, over=0.35):
        """A gable roof over sx x sy (ridge along x), with an overhang."""
        k = len(self.v)
        w, d = sx / 2 + over, sy / 2 + over
        self.v += [(cx - w, cy - d, z0), (cx + w, cy - d, z0), (cx + w, cy + d, z0), (cx - w, cy + d, z0),
                   (cx - w, cy, z0 + h), (cx + w, cy, z0 + h)]
        self.f += [(k, k + 1, k + 5, k + 4), (k + 2, k + 3, k + 4, k + 5), (k + 3, k, k + 4), (k + 1, k + 2, k + 5),
                   (k + 3, k + 2, k + 1, k)]

    def gable_y(self, cx, cy, z0, sx, sy, h, over=0.3):
        """A gable roof with the ridge along y."""
        k = len(self.v)
        w, d = sx / 2 + over, sy / 2 + over
        self.v += [(cx - w, cy - d, z0), (cx + w, cy - d, z0), (cx + w, cy + d, z0), (cx - w, cy + d, z0),
                   (cx, cy - d, z0 + h), (cx, cy + d, z0 + h)]
        self.f += [(k + 1, k + 2, k + 5, k + 4), (k + 3, k, k + 4, k + 5), (k, k + 1, k + 4), (k + 2, k + 3, k + 5),
                   (k + 3, k + 2, k + 1, k)]

    def gable_end(self, cx, y, z0, w, h):
        """The triangle of a gable wall (in the plane y)."""
        k = len(self.v)
        self.v += [(cx - w / 2, y, z0), (cx + w / 2, y, z0), (cx, y, z0 + h)]
        self.f.append((k, k + 1, k + 2))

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


class Geos:
    """Several merged meshes, one per material key."""

    def __init__(self):
        self.g = {}

    def __call__(self, key):
        if key not in self.g:
            self.g[key] = Geo()
        return self.g[key]

    def done(self, prefix, mats, coll, shadow=True):
        for k, g in self.g.items():
            g.obj(f"{prefix}_{k}", mats[k], coll, shadow=shadow)


# =============================================================================== small pieces
def window(g, cx, y, zc, w, h, face=-1, frame=0.08, bars=True):
    """A window (glass + frame + cross bars) in the plane y on a wall facing face (-1 = south, +1 = north):
    adds to the merged meshes g("glass") and g("frame")."""
    yo = y + face * 0.02
    g("glass").box(cx, y + face * 0.005, zc - h / 2, w, 0.04, h)
    gf = g("frame")
    gf.box(cx, yo, zc + h / 2 - frame / 2, w + 2 * frame, 0.06, frame)
    gf.box(cx, yo, zc - h / 2 - frame / 2, w + 2 * frame, 0.08, frame)
    for sx in (-1, 1):
        gf.box(cx + sx * (w / 2 + frame / 2), yo, zc - h / 2, frame, 0.06, h)
    if bars:
        gf.box(cx, yo, zc - h / 2, frame * 0.6, 0.05, h)
        gf.box(cx, yo, zc - frame * 0.3, w, 0.05, frame * 0.6)


def window_x(g, x, cy, zc, w, h, face=-1, frame=0.08):
    """A window in the plane x (side walls; face -1 = towards -X)."""
    xo = x + face * 0.02
    g("glass").box(x + face * 0.005, cy, zc - h / 2, 0.04, w, h)
    gf = g("frame")
    gf.box(xo, cy, zc + h / 2 - frame / 2, 0.06, w + 2 * frame, frame)
    gf.box(xo, cy, zc - h / 2 - frame / 2, 0.08, w + 2 * frame, frame)
    for sy in (-1, 1):
        gf.box(xo, cy + sy * (w / 2 + frame / 2), zc - h / 2, 0.06, frame, h)
    gf.box(xo, cy, zc - h / 2, 0.05, frame * 0.6, h)


def gas_lamp(name, loc, coll, k=None, lit=True):
    """A gas street lamp of the 1870s: an iron post with a ladder bar, a four-sided glass lantern with a small gas
    FLAME inside (its own material, k: ed_gasflame{k}), a cap. Returns the root."""
    root = empty(name, loc, None, coll)
    im = mat("#2A2C30", rough=0.4, metal=0.5)
    cylinder(f"{name}_base", 0.16, 0.5, (0, 0, 0.25), im, root, verts=10, coll=coll)
    cylinder(f"{name}_post", 0.06, 3.2, (0, 0, 1.9), im, root, verts=8, coll=coll)
    box(f"{name}_bar", (0.7, 0.05, 0.05), (0, 0, 3.05), im, root, bevel=0.01, coll=coll)
    z = GAS_LANTERN_Z
    frustum(f"{name}_glass", 0.16, 0.24, 0.5, (0, 0, z), mat("#F2EEDC", rough=0.08, alpha=0.3, spec=0.8), root,
            verts=4, rot=(0, 0, D(45)), coll=coll)
    box(f"{name}_floor", (0.26, 0.26, 0.04), (0, 0, z - 0.26), im, root, bevel=0.01, coll=coll)
    cone(f"{name}_cap", 0.36, 0.32, (0, 0, z + 0.41), im, root, rot=(0, 0, D(45)), coll=coll)
    sphere(f"{name}_knob", 0.05, (0, 0, z + 0.6), im, root, segs=8, coll=coll)
    fm = mat("#FFB040", emit="#FFB040", emit_strength=8.0 if lit else 0.0, name=f"{P}gasflame{k}" if k is not None
             else None)
    fl = cone(f"{name}_flame", 0.06, 0.18, (0, 0, z - 0.1), fm, root, verts=8, coll=coll)
    if hasattr(fl, "visible_shadow"):
        fl.visible_shadow = False
    return root


def tele_pole(name, loc, coll):
    """A wooden telegraph pole with a cross arm and glass insulators (top of the insulators at z = 7.5)."""
    root = empty(name, loc, None, coll)
    wm = mat("#6E4A2C", rough=0.85, noise=0.15)
    cylinder(f"{name}_p", 0.12, 8.0, (0, 0, 4.0), wm, root, verts=8, coll=coll)
    box(f"{name}_arm", (1.6, 0.12, 0.12), (0, 0, 7.3), wm, root, bevel=0.02, coll=coll)
    for k, sx in enumerate((-0.65, -0.22, 0.22, 0.65)):
        cylinder(f"{name}_ins{k}", 0.045, 0.14, (sx, 0, 7.43), mat("#5AA0B8", rough=0.15, spec=0.8), root, verts=8,
                 coll=coll)
    return root


def cheap_bulb(g, x, y, z, s=1.0):
    """A cheap bulb for rows and piles (glass ball + brass base, merged): base at z."""
    g("brass").prism(x, y, z, 0.035 * s, 0.07 * s, n=8)
    g("glass").prism(x, y, z + 0.07 * s, 0.05 * s, 0.05 * s, n=8, r_top=0.09 * s)
    g("glass").prism(x, y, z + 0.12 * s, 0.09 * s, 0.1 * s, n=8, r_top=0.03 * s)


def sitter(gs, faces, name, x, y, z_seat, k, coll, rot_face=math.pi, seed=0):
    """A simple seated figure for the back rows (merged blocks + a painted face decal): torso, head, legs
    forward, sometimes a hat. Faces +Y for rot_face = pi (the hall's stage), -Y for 0."""
    r = random.Random(seed)
    fy = -1.0 if rot_face == 0.0 else 1.0                      # the side the figure looks to
    S = r.uniform(0.95, 1.05)
    col = r.choice(["c0", "c1", "c2", "c3", "c4", "c5"])
    gs(col).box(x, y, z_seat, 0.74 * S, 0.4 * S, 0.74 * S)                                  # torso
    gs(col).box(x - 0.42 * S, y, z_seat + 0.04, 0.2 * S, 0.22 * S, 0.6 * S)               # arms
    gs(col).box(x + 0.42 * S, y, z_seat + 0.04, 0.2 * S, 0.22 * S, 0.6 * S)
    gs("legs").box(x, y + fy * 0.3 * S, z_seat - 0.02, 0.6 * S, 0.62 * S, 0.24 * S)          # thighs forward
    gs("skin").box(x, y, z_seat + 0.76 * S, 0.62 * S, 0.62 * S, 0.62 * S)                     # head
    hz = z_seat + 1.4 * S
    kind = r.random()
    if kind < 0.3:
        gs("hat").box(x, y, hz, 0.66 * S, 0.66 * S, 0.06)
        gs("hat").box(x, y, hz, 0.44 * S, 0.44 * S, 0.4 * S)
    elif kind < 0.55:
        gs("hair").box(x, y + fy * -0.05, hz - 0.04, 0.66 * S, 0.62 * S, 0.12)
    elif kind < 0.75:
        gs("bonnet").box(x, y + fy * -0.08, hz - 0.12, 0.7 * S, 0.5 * S, 0.24)
    else:
        gs("hair").box(x, y + fy * -0.05, hz - 0.04, 0.66 * S, 0.62 * S, 0.1)
    if faces:
        e = r.choice(["neutral", "curious", "smile", "neutral"])
        d = decal(f"{name}_face", f"face_{P}loc{k}_{e}.png", (0.56 * S, 0.56 * S),
                  (x, y + fy * (0.31 * S + 0.006), z_seat + 1.07 * S), rot=(0, 0, rot_face), coll=coll, rough=0.6)
        one_sided(d)


def sitter_mats():
    return {"c0": mat("#2E3446", rough=0.8), "c1": mat("#5A4232", rough=0.8), "c2": mat("#2E5A42", rough=0.8),
            "c3": mat("#6A2A3A", rough=0.8), "c4": mat("#4A4A52", rough=0.8), "c5": mat("#7A6A52", rough=0.8),
            "legs": mat("#2A2A30", rough=0.8), "skin": mat("#EEC4A2", rough=0.5), "hat": mat("#1E1C20", rough=0.5),
            "hair": mat("#4A3222", rough=0.7), "bonnet": mat("#E2D6BC", rough=0.8)}


# =============================================================================== Menlo Park
def menlo_ground(coll):
    box(f"{P}grass", (1600.0, 1600.0, 0.2), (0.0, 0.0, -0.1), mat(GRASS, rough=0.95, noise=0.2), None, bevel=0,
        coll=coll)
    box(f"{P}road", (400.0, 6.0, 0.02), (0.0, ROAD_Y, 0.002), mat("#A88A62", rough=0.95, noise=0.2), None, bevel=0,
        coll=coll)
    for i in range(14):
        flatd(f"{P}roadd{i}", f"{P}dirt.png", (8.0, 6.0), (-52.0 + i * 8.0, ROAD_Y, 0.008), coll)
    # the path from the road to the lab door, and the yard in front of the lab
    box(f"{P}path", (2.4, LAB_Y - 3.0, 0.02), (0.0, (LAB_Y + 3.0) / 2, 0.006), mat("#B49A72", rough=0.95,
                                                                                    noise=0.2),
        None, bevel=0, coll=coll)
    box(f"{P}yard", (36.0, 3.2, 0.02), (0.0, LAB_Y - 1.7, 0.004), mat("#9C8A64", rough=0.95, noise=0.25), None,
        bevel=0, coll=coll)
    # fields (patches of other greens and wheat) further out
    r = random.Random(4)
    for k in range(14):
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(70, 220)
        x, y = math.cos(a) * d, math.sin(a) * d + 30
        if abs(y) < 14:
            y += 30
        box(f"{P}field{k}", (r.uniform(30, 60), r.uniform(20, 40), 0.02), (x, y, 0.003),
            mat(r.choice(["#8AAA52", "#C8B462", "#7A9A42", "#B0A458"]), rough=0.95, noise=0.25), None,
            rot=(0, 0, r.uniform(-0.3, 0.3)), bevel=0, coll=coll)


def lab_building(coll):
    """The long white two-storey clapboard laboratory (the landmark)."""
    x0, yc = LAB
    yf = LAB_Y
    W, Dp, H = 32.0, 9.0, LAB_H
    sm = siding()
    # the front wall around the door opening (1.4 x 2.6)
    box(f"{P}lab_fl", (W / 2 - 0.7, 0.3, H), (x0 - (W / 4 + 0.35), yf + 0.15, H / 2), sm, None, bevel=0, coll=coll)
    box(f"{P}lab_fr", (W / 2 - 0.7, 0.3, H), (x0 + (W / 4 + 0.35), yf + 0.15, H / 2), sm, None, bevel=0, coll=coll)
    box(f"{P}lab_fm", (1.4, 0.3, H - 2.6), (x0, yf + 0.15, 2.6 + (H - 2.6) / 2), sm, None, bevel=0, coll=coll)
    # the body behind (the hallway behind the door stays open: dark walls)
    box(f"{P}lab_body", (W, Dp - 1.6, H), (x0, yf + 1.6 + (Dp - 1.6) / 2, H / 2), sm, None, bevel=0, coll=coll)
    for sx in (-1, 1):                                          # the wall mass beside the hallway (|x| > 0.8)
        box(f"{P}lab_side{sx}", (W / 2 - 0.8, 1.3, H), (x0 + sx * (0.8 + (W / 2 - 0.8) / 2), yf + 0.3 + 0.65, H / 2),
            sm, None, bevel=0, coll=coll)
    dm = mat("#2A2420", rough=0.9)
    box(f"{P}lab_hallback", (1.6, 0.05, 2.8), (x0, yf + 1.57, 1.4), dm, None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{P}lab_hallside{sx}", (0.05, 1.4, 2.8), (x0 + sx * 0.72, yf + 0.9, 1.4), dm, None, bevel=0, coll=coll)
    box(f"{P}lab_hallfloor", (1.4, 1.4, 0.03), (x0, yf + 0.9, 0.015), wood("#5A3E28"), None, bevel=0, coll=coll)
    # the door (opens outwards, rot z -88 deg: pivot ed_labdoor at its west edge)
    piv = empty(f"{P}labdoor", (x0 - 0.7, yf + 0.32, 0.0), None, coll)
    box(f"{P}labdoor_p", (1.38, 0.06, 2.56), (0.69, 0.0, 1.29), mat("#2E4A3A", rough=0.6), piv, bevel=0.02,
        coll=coll)
    sphere(f"{P}labdoor_knob", 0.05, (1.2, -0.05, 1.2), mat("#C8A050", metal=0.8, rough=0.3), piv, segs=8, coll=coll)
    tm = mat(TRIM, rough=0.6)
    box(f"{P}lab_doorframe", (1.7, 0.12, 0.14), (x0, yf - 0.04, 2.67), tm, None, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{P}lab_doorjamb{sx}", (0.14, 0.12, 2.6), (x0 + sx * 0.78, yf - 0.04, 1.3), tm, None, bevel=0.01,
            coll=coll)
    # corner boards, floor band, eaves board
    for sx in (-1, 1):
        box(f"{P}lab_corner{sx}", (0.22, 0.22, H), (x0 + sx * W / 2, yf + 0.05, H / 2), tm, None, bevel=0.01,
            coll=coll)
    box(f"{P}lab_band", (W + 0.1, 0.1, 0.22), (x0, yf - 0.03, 3.95), tm, None, bevel=0.01, coll=coll)
    box(f"{P}lab_eaves", (W + 0.3, 0.14, 0.3), (x0, yf - 0.05, H - 0.15), tm, None, bevel=0.01, coll=coll)
    # windows: two rows on the front, glass reflecting the sky
    gs = Geos()
    for k in range(12):
        wx = x0 - 14.3 + k * 2.6
        if abs(wx) > 2.0:
            window(gs, wx, yf - 0.01, 1.85, 1.0, 1.6)
        window(gs, wx, yf - 0.01, 5.45, 1.0, 1.6)
    for sx in (-1, 1):                                          # windows on the side walls
        for j in range(3):
            window_x(gs, x0 + sx * (W / 2 + 0.01), yf + 1.6 + j * 2.6, 5.45, 1.0, 1.6, face=sx)
            window_x(gs, x0 + sx * (W / 2 + 0.01), yf + 1.6 + j * 2.6, 1.85, 1.0, 1.6, face=sx)
    gs.done(f"{P}lab_win", {"glass": mat("#3A4E66", rough=0.08, spec=0.9), "frame": tm}, coll)
    # the roof
    g = Geo()
    g.gable(x0, yc, H, W, Dp, 3.2, over=0.45)
    g.obj(f"{P}lab_roof", mat("#4E525A", rough=0.8, pattern="shingles", noise=0.1), coll)
    ge = Geo()
    for sx in (-1, 1):                                          # the gable walls (west and east)
        k = len(ge.v)
        xx = x0 + sx * W / 2
        ge.v += [(xx, yc - Dp / 2, H), (xx, yc + Dp / 2, H), (xx, yc, H + 3.2)]
        ge.f.append((k, k + 1, k + 2))
    ge.obj(f"{P}lab_gables", sm, coll)
    # a small chimney and a roof lantern
    box(f"{P}lab_chim", (0.8, 0.8, 2.6), (x0 + 9.0, yc + 1.4, H + 2.6), brick(BRICK[1]), None, bevel=0.02,
        coll=coll)
    # the entrance porch: posts, a small gable roof
    pm = mat(TRIM, rough=0.6)
    for sx in (-1, 1):
        box(f"{P}porch_post{sx}", (0.18, 0.18, 3.1), (x0 + sx * 1.55, yf - 1.85, 1.55), pm, None, bevel=0.02,
            coll=coll)
    box(f"{P}porch_beam", (3.5, 0.22, 0.22), (x0, yf - 1.85, 3.15), pm, None, bevel=0.02, coll=coll)
    g = Geo()
    g.gable_y(x0, yf - 0.95, 3.26, 3.4, 1.9, 0.9, over=0.2)
    g.obj(f"{P}porch_roof", mat("#4E525A", rough=0.8, pattern="shingles", noise=0.1), coll)
    box(f"{P}porch_slab", (3.6, 2.0, 0.016), (x0, yf - 0.95, 0.008), mat("#B8B0A0", rough=0.9, noise=0.1), None,
        bevel=0, coll=coll)
    _near(f"{P}porch_post-1", x0 - 1.55, yf - 1.85, 0.2)
    _near(f"{P}porch_post1", x0 + 1.55, yf - 1.85, 0.2)
    # the LABOR sign over the porch (one sided)
    sx_, sy_, sz_ = SIGN_LABOR
    box(f"{P}sign_labor_b", (2.12, 0.05, 0.6), (sx_, sy_ + 0.02, sz_), wood("#3A2A1E"), None, bevel=0.01, coll=coll)
    one_sided(decal(f"{P}sign_labor", f"{P}sign_labor.png", (2.0, 0.5), (sx_, sy_ - 0.01, sz_), coll=coll,
                    rough=0.7))


def other_buildings(coll):
    """The brick machine shop (chimney) and the brick office / library next to the lab."""
    # machine shop (east)
    x0, y0 = 26.0, 17.0
    box(f"{P}shop_b", (11.0, 8.0, 5.2), (x0, y0, 2.6), brick(BRICK[0]), None, bevel=0, coll=coll)
    g = Geo()
    g.gable(x0, y0, 5.2, 11.0, 8.0, 2.2, over=0.3)
    g.obj(f"{P}shop_roof", mat("#5A5048", rough=0.85, pattern="shingles"), coll)
    gs = Geos()
    for k in range(4):
        window(gs, x0 - 3.9 + k * 2.6, y0 - 4.01, 2.6, 1.2, 1.8)
    gs.done(f"{P}shop_win", {"glass": mat("#2E3A4A", rough=0.1, spec=0.9), "frame": mat("#E2DACA", rough=0.6)},
            coll)
    cx, cy, ch = CHIMNEY
    cylinder(f"{P}shop_chim", 0.55, ch, (cx, cy, ch / 2), brick(BRICK[3], pscale=0.6), None, verts=12, coll=coll)
    cylinder(f"{P}shop_chimtop", 0.68, 0.4, (cx, cy, ch - 0.2), mat("#3A302A", rough=0.8), None, verts=12, coll=coll)
    # the office / library (west)
    x0, y0 = -26.0, 16.0
    box(f"{P}off_b", (10.0, 8.0, 7.0), (x0, y0, 3.5), brick(BRICK[2]), None, bevel=0, coll=coll)
    g = Geo()
    g.gable(x0, y0, 7.0, 10.0, 8.0, 2.6, over=0.3)
    g.obj(f"{P}off_roof", mat("#3E4048", rough=0.85, pattern="shingles"), coll)
    gs = Geos()
    for k in range(3):
        window(gs, x0 - 3.0 + k * 3.0, y0 - 4.01, 2.0, 1.1, 1.7)
        window(gs, x0 - 3.0 + k * 3.0, y0 - 4.01, 5.2, 1.1, 1.7)
    gs.done(f"{P}off_win", {"glass": mat("#2E3A4A", rough=0.1, spec=0.9), "frame": mat("#E2DACA", rough=0.6)},
            coll)
    box(f"{P}off_door", (1.2, 0.08, 2.3), (x0 + 4.0, y0 - 4.02, 1.15), mat("#4A2A1E", rough=0.6), None, bevel=0.01,
        coll=coll)


def houses(coll):
    """The row of little wooden houses south of the road (front at HOUSE_Y, facing north): porch, door, two front
    windows with their own glow material ed_hwin{k}, gable roofs, chimneys."""
    cols = ["#E8D8B0", "#C8DCE8", "#E8C8B8", "#D8E4C8", "#F0E0C4", "#D4CCE4", "#E4D4BC"]
    roofs = ["#6A4A3A", "#4A5262", "#5A3E34", "#4E5A4A", "#6A4A3A", "#4A4A58", "#5A4A3A"]
    gs = Geos()
    for k, hx in enumerate(HOUSES):
        yf = HOUSE_Y
        yc = yf - 3.0
        sm = mat(cols[k], rough=0.8, noise=0.06, pattern="siding")
        box(f"{P}house{k}", (HOUSE_W, 6.0, 3.4), (hx, yc, 1.7), sm, None, bevel=0, coll=coll)
        g = Geo()
        g.gable(hx, yc, 3.4, HOUSE_W, 6.0, 2.2, over=0.35)
        g.obj(f"{P}house{k}_roof", mat(roofs[k], rough=0.85, pattern="shingles", noise=0.1), coll)
        ge = Geo()
        for sx in (-1, 1):
            kk = len(ge.v)
            xx = hx + sx * HOUSE_W / 2
            ge.v += [(xx, yc - 3.0, 3.4), (xx, yc + 3.0, 3.4), (xx, yc, 5.6)]
            ge.f.append((kk, kk + 1, kk + 2))
        ge.obj(f"{P}house{k}_gab", sm, coll)
        box(f"{P}house{k}_chim", (0.6, 0.6, 1.8), (hx + 1.8, yc + 0.8, 5.0), brick(BRICK[k % 5]), None, bevel=0.02,
            coll=coll)
        # door + porch
        box(f"{P}house{k}_door", (1.0, 0.06, 2.1), (hx, yf + 0.03, 1.05 + 0.25), mat("#5A3A2A", rough=0.6), None,
            bevel=0.01, coll=coll)
        box(f"{P}house{k}_deck", (3.0, 1.6, 0.25), (hx, yf + 0.8, 0.125), wood("#9A7450"), None, bevel=0.02,
            coll=coll)
        box(f"{P}house{k}_step", (1.2, 0.4, 0.12), (hx, yf + 1.8, 0.06), wood("#9A7450"), None, bevel=0.01,
            coll=coll)
        for sx in (-1, 1):
            box(f"{P}house{k}_post{sx}", (0.12, 0.12, 2.5), (hx + sx * 1.4, yf + 1.5, 1.5), mat(TRIM, rough=0.6),
                None, bevel=0.01, coll=coll)
        box(f"{P}house{k}_proof", (3.2, 1.9, 0.12), (hx, yf + 0.85, 2.8), mat(roofs[k], rough=0.85), None,
            rot=(D(-10), 0, 0), bevel=0.02, coll=coll)
        # the two front windows: glass with its own glow material (key_emission ed_hwin{k})
        wm = mat("#3A4658", rough=0.1, spec=0.8, emit="#FFD27A", emit_strength=0.0, name=f"{P}hwin{k}")
        for j, sx in enumerate((-1, 1)):
            box(f"{P}house{k}_win{j}", (1.0, 0.04, 1.3), (hx + sx * 2.3, yf + 0.01, 1.9), wm, None, bevel=0,
                coll=coll)
            gf = gs("frame")
            wx = hx + sx * 2.3
            gf.box(wx, yf + 0.03, 2.55, 1.16, 0.06, 0.08)
            gf.box(wx, yf + 0.03, 1.17, 1.2, 0.1, 0.08)
            for ex in (-1, 1):
                gf.box(wx + ex * 0.54, yf + 0.03, 1.25, 0.08, 0.06, 1.3)
            gf.box(wx, yf + 0.04, 1.25, 0.05, 0.05, 1.3)
            gf.box(wx, yf + 0.04, 1.88, 1.0, 0.05, 0.05)
        # a small picket fence in front of each garden
        PR.fence(f"{P}house{k}_fence", (hx - 3.4, yf + 2.6, 0.0), (hx - 0.8, yf + 2.6, 0.0), None, coll, h=0.9)
        PR.fence(f"{P}house{k}_fence2", (hx + 0.8, yf + 2.6, 0.0), (hx + 3.4, yf + 2.6, 0.0), None, coll, h=0.9)
    gs.done(f"{P}house_frames", {"frame": mat(TRIM, rough=0.6)}, coll)


def street_things(coll):
    """Gas lamps (south side), telegraph poles with wires (north side), the picket fence of the lab yard."""
    for k, (gx, gy) in enumerate(GAS):
        gas_lamp(f"{P}gas{k}", (gx, gy, 0.0), coll, k=k, lit=True)
        C.point(f"{P}gas{k}_light", (gx, gy, GAS_LANTERN_Z), power=0.0, color="#FFB060", radius=0.1)
        _near(f"{P}gas{k}", gx, gy, 0.35)
    tops = []
    for k in range(8):
        px = -56.0 + k * 16.0
        tele_pole(f"{P}tpole{k}", (px, 4.4, 0.0), coll)
        _near(f"{P}tpole{k}", px, 4.4, 0.3)
        tops.append((px, 4.4, 7.5))
    for k in range(len(tops) - 1):
        for j, ox in enumerate((-0.65, 0.65)):
            a = (tops[k][0] + ox, tops[k][1], tops[k][2])
            b = (tops[k + 1][0] + ox, tops[k + 1][1], tops[k + 1][2])
            PR.wires(f"{P}wire{k}_{j}", a, b, coll, sag=0.5, n=6)
    # the fence of the lab yard (a gate gap at x = 0)
    PR.fence(f"{P}labfence_w", (-18.0, FENCE_Y, 0.0), (-1.2, FENCE_Y, 0.0), None, coll, h=1.0)
    PR.fence(f"{P}labfence_e", (1.2, FENCE_Y, 0.0), (18.0, FENCE_Y, 0.0), None, coll, h=1.0)
    for sx in (-1, 1):
        box(f"{P}gatepost{sx}", (0.22, 0.22, 1.4), (sx * 1.3, FENCE_Y, 0.7), mat(TRIM, rough=0.6), None, bevel=0.02,
            coll=coll)
        _near(f"{P}gatepost{sx}", sx * 1.3, FENCE_Y, 0.2)
    # a hitching rail, a cart, barrels and crates by the machine shop
    wm = wood(WOOD_D)
    box(f"{P}hitch", (3.0, 0.1, 0.1), (8.0, FENCE_Y - 1.0, 1.0), wm, None, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{P}hitch_p{sx}", (0.12, 0.12, 1.05), (8.0 + sx * 1.4, FENCE_Y - 1.0, 0.52), wm, None, bevel=0,
            coll=coll)
    for k in range(3):
        cylinder(f"{P}barrel{k}", 0.36, 0.95, (19.0 + k * 0.8, 11.6 + (k % 2) * 0.5, 0.475),
                 wood("#8A5A30", pscale=0.3), None, verts=14, coll=coll)
    for k in range(3):
        box(f"{P}crate{k}", (0.8, 0.8, 0.8), (21.8 + (k % 2) * 0.9, 11.4, 0.4 + (0.8 if k == 2 else 0)),
            wood("#B08858", pscale=0.3), None, rot=(0, 0, 0.2 * k), bevel=0.03, coll=coll)
    # a horse cart (no horse) on the road side
    cr = empty(f"{P}cart", (-13.0, 3.9, 0.0), None, coll)
    box(f"{P}cart_bed", (2.6, 1.4, 0.3), (0, 0, 0.9), wood("#9A6A3A"), cr, bevel=0.03, coll=coll)
    for sy in (-1, 1):
        box(f"{P}cart_side{sy}", (2.6, 0.08, 0.4), (0, sy * 0.68, 1.25), wood("#9A6A3A"), cr, bevel=0.01, coll=coll)
        cylinder(f"{P}cart_wheel{sy}", 0.6, 0.1, (0.3, sy * 0.8, 0.6), wood(WOOD_D), cr, rot=(D(90), 0, 0), verts=16,
                 coll=coll)
    box(f"{P}cart_shaft", (2.2, 0.08, 0.08), (-2.2, 0, 0.8), wood(WOOD_D), cr, bevel=0, coll=coll)
    _near(f"{P}cart", -13.0, 3.9, 1.8)


def railway(coll):
    """The railway along y = RAIL_Y (two rails on sleepers) and the little wooden station (BAHNHOF)."""
    g = Geo()
    for k in range(140):
        g.box(-210.0 + k * 3.0, RAIL_Y, 0.0, 0.3, 2.6, 0.12)
    g.obj(f"{P}sleepers", mat("#5A4632", rough=0.9), coll)
    g = Geo()
    for sy in (-0.72, 0.72):
        g.box(0.0, RAIL_Y + sy, 0.12, 420.0, 0.08, 0.12)
    g.obj(f"{P}rails", mat("#6A6A70", rough=0.4, metal=0.7), coll)
    box(f"{P}ballast", (420.0, 3.6, 0.06), (0.0, RAIL_Y, 0.01), mat("#8A8478", rough=0.95, noise=0.3), None, bevel=0,
        coll=coll)
    sx, sy = STATION
    box(f"{P}st_platform", (16.0, 3.0, 0.5), (sx, RAIL_Y - 3.1, 0.25), wood("#8A6A48"), None, bevel=0.02, coll=coll)
    box(f"{P}st_b", (9.0, 4.4, 3.6), (sx, sy, 1.8), mat("#C8A070", rough=0.8, pattern="siding"), None, bevel=0,
        coll=coll)
    g = Geo()
    g.gable(sx, sy, 3.6, 9.0, 4.4, 1.8, over=0.9)
    g.obj(f"{P}st_roof", mat("#6A3A2E", rough=0.85, pattern="shingles"), coll)
    ge = Geo()
    for ex in (-1, 1):
        k = len(ge.v)
        xx = sx + ex * 4.5
        ge.v += [(xx, sy - 2.2, 3.6), (xx, sy + 2.2, 3.6), (xx, sy, 5.4)]
        ge.f.append((k, k + 1, k + 2))
    ge.obj(f"{P}st_gab", mat("#C8A070", rough=0.8, pattern="siding"), coll)
    box(f"{P}st_door", (1.2, 0.06, 2.2), (sx - 1.5, sy - 2.23, 1.1), mat("#3A5A3A", rough=0.6), None, bevel=0.01,
        coll=coll)
    gs = Geos()
    window(gs, sx + 1.6, sy - 2.21, 1.8, 1.2, 1.4)
    gs.done(f"{P}st_win", {"glass": mat("#2E3A4A", rough=0.1), "frame": mat(TRIM, rough=0.6)}, coll)
    box(f"{P}st_sign_b", (2.32, 0.05, 0.62), (sx, sy - 2.26, 3.1), wood("#3A2A1E"), None, bevel=0.01, coll=coll)
    one_sided(decal(f"{P}st_sign", f"{P}sign_bahnhof.png", (2.2, 0.5), (sx, sy - 2.29, 3.1), coll=coll, rough=0.7))


def nature(coll):
    """Trees (detailed near the lab and the road, cheap far away), bushes, hay, far farms, low hills, clouds."""
    r = random.Random(7)
    near = [(-20.0, 8.0), (20.0, 8.6), (-40.0, 10.0), (40.0, 12.0), (-44.0, -16.0), (-30.0, -20.0), (-6.0, -20.0),
            (18.0, -19.0), (44.0, -18.0), (-12.0, 26.0), (12.0, 28.0), (34.0, 28.0), (-50.0, 26.0), (52.0, 7.0),
            (-56.0, -6.0), (6.0, -21.0)]
    for k, (tx, ty) in enumerate(near):
        PR.tree(f"{P}tree{k}", (tx, ty, 0.0), coll, kind="oak", s=r.uniform(1.0, 1.35), seed=k)
        _near(f"{P}tree{k}", tx, ty, 2.6)
    for k in range(60):
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(70, 260)
        tx, ty = math.cos(a) * d, math.sin(a) * d
        PR.tree_lo(f"{P}ftree{k}", (tx, ty, 0.0), coll, kind=r.choice(["round", "round", "pine"]),
                   s=r.uniform(1.4, 2.4))
    for k in range(10):
        bx, by = r.uniform(-50, 50), r.uniform(-24, -17)
        PR.bush(f"{P}bush{k}", (bx, by, 0.0), coll, s=r.uniform(0.8, 1.2), seed=k)
    for k in range(8):
        PR.hay_bale(f"{P}hay{k}", (r.uniform(60, 110), r.uniform(-60, -30), 0.0), r.uniform(0, 3), coll)
    for k in range(18):
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(120, 300)
        PR.far_house(f"{P}farm{k}", (math.cos(a) * d, math.sin(a) * d, 0.0), r.uniform(0, 6.28), coll, seed=k)
    for k in range(16):
        a = 2 * math.pi * k / 16 + r.uniform(-0.1, 0.1)
        d = r.uniform(480, 720)
        PR.mountain(f"{P}hill{k}", (math.cos(a) * d, math.sin(a) * d, 0.0), r.uniform(120, 220),
                    r.uniform(28, 60), r.choice(["#6A8A52", "#5E7E4A", "#7A9258"]), coll, seed=k)
    K.clouds(coll, center=(0.0, 0.0), seed=9, n=16, rmin=280, rmax=640, zmin=120, zmax=220)
    PR.bird_flock(f"{P}birds", (-30.0, 60.0, 34.0), coll, n=5, seed=4, speed=(0.12, 0.04), f_end=600)


def menlo(coll):
    menlo_ground(coll)
    lab_building(coll)
    other_buildings(coll)
    houses(coll)
    street_things(coll)
    railway(coll)
    nature(coll)


# =============================================================================== interiors (shared pieces)
def room(pfx, x0, w, d, h, coll, floor, wall, ceil, back_y=None, wall_png=None):
    """A room open to the south: floor, back wall (north), two side walls, ceiling. Returns back_y."""
    by = back_y if back_y is not None else d / 2
    box(f"{pfx}_floor", (w, d + 6.0, 0.2), (x0, by - (d + 6.0) / 2, -0.1), floor, None, bevel=0, coll=coll)
    box(f"{pfx}_back", (w, 0.3, h), (x0, by + 0.15, h / 2), wall, None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{pfx}_side{sx}", (0.3, d + 6.0, h), (x0 + sx * (w / 2 + 0.15), by - (d + 6.0) / 2, h / 2), wall, None,
            bevel=0, coll=coll)
    box(f"{pfx}_ceil", (w + 0.6, d + 6.0, 0.25), (x0, by - (d + 6.0) / 2, h + 0.12), ceil, None, bevel=0,
        coll=coll)
    box(f"{pfx}_skirt", (w, 0.06, 0.2), (x0, by - 0.03, 0.1), mat(WOOD_D, rough=0.7), None, bevel=0, coll=coll)
    return by


def shelf_bottles(name, x0, y, z0, w, coll, rows=3, seed=0, face=-1):
    """A wall shelf with rows of glass bottles and jars (merged by colour), against a wall at y (faces -Y)."""
    r = random.Random(seed)
    wm = wood("#6A4424", pscale=0.4)
    yo = y + face * 0.22
    for j in range(rows):
        box(f"{name}_b{j}", (w, 0.36, 0.05), (x0, yo, z0 + j * 0.6), wm, None, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_s{sx}", (0.05, 0.38, rows * 0.6), (x0 + sx * w / 2, yo, z0 - 0.02 + rows * 0.3), wm, None,
            bevel=0, coll=coll)
    gs = Geos()
    for j in range(rows):
        xx = x0 - w / 2 + 0.12
        while xx < x0 + w / 2 - 0.12:
            kind = r.choice(["g", "b", "a", "c", "w"])
            h = r.uniform(0.18, 0.4)
            rr = r.uniform(0.05, 0.09)
            gs(kind).prism(xx, yo + r.uniform(-0.06, 0.06), z0 + j * 0.6 + 0.025, rr, h, n=8)
            gs(kind).prism(xx, yo, z0 + j * 0.6 + 0.025 + h, rr * 0.4, 0.07, n=6)
            xx += rr * 2 + r.uniform(0.03, 0.08)
    gs.done(name, {"g": mat("#4A8A5A", rough=0.1, alpha=0.75, spec=0.8), "b": mat("#3A5A8A", rough=0.1, alpha=0.75),
                   "a": mat("#A86A2A", rough=0.1, alpha=0.8), "c": mat("#D8E8EE", rough=0.05, alpha=0.4),
                   "w": mat("#E8E2D2", rough=0.6)}, coll)


def gas_globe(name, loc, coll, power=160):
    """A hanging gas lamp with a glowing glass globe and a warm light."""
    x, y, z = loc
    cylinder(f"{name}_pipe", 0.02, 1.0, (x, y, z + 0.5), mat("#8A6A3A", metal=0.7, rough=0.4), None, verts=6,
             coll=coll)
    sphere(f"{name}_globe", 0.16, (x, y, z - 0.1), mat("#FFF0D0", emit="#FFE0A0", emit_strength=2.5), None, segs=12,
           coll=coll)
    C.point(f"{name}_light", (x, y, z - 0.3), power=power, color="#FFD8A0", radius=0.3)


def stool(name, loc, h, coll):
    root = empty(name, loc, None, coll)
    wm = wood("#6A4424", pscale=0.4)
    cylinder(f"{name}_seat", 0.24, 0.06, (0, 0, h - 0.03), wm, root, verts=14, coll=coll)
    for k in range(3):
        a = D(90 + k * 120)
        box(f"{name}_leg{k}", (0.05, 0.05, h - 0.06), (math.cos(a) * 0.16, math.sin(a) * 0.16, (h - 0.06) / 2), wm,
            root, bevel=0, coll=coll)
    return root


def chair(name, loc, rot_z, coll, h=0.5, col="#5A3A22"):
    """A wooden chair (seat at h, the back on +Y before rot_z: someone sitting on it faces -Y)."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    wm = wood(col, pscale=0.4)
    box(f"{name}_s", (0.6, 0.6, 0.07), (0, 0, h - 0.035), wm, root, bevel=0.02, coll=coll)
    box(f"{name}_b", (0.6, 0.07, 0.8), (0, 0.27, h + 0.4), wm, root, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_l{sx}{sy}", (0.06, 0.06, h - 0.07), (sx * 0.26, sy * 0.26, (h - 0.07) / 2), wm, root,
                bevel=0, coll=coll)
    return root


def table(name, loc, size, top_z, coll, col="#6A4424"):
    x, y = loc
    tm = wood(col, pscale=0.4)
    box(f"{name}_top", (size[0], size[1], 0.08), (x, y, top_z - 0.04), tm, None, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_leg{sx}{sy}", (0.1, 0.1, top_z - 0.08), (x + sx * (size[0] / 2 - 0.12),
                                                                    y + sy * (size[1] / 2 - 0.1), (top_z - 0.08) / 2),
                tm, None, bevel=0.01, coll=coll)


# =============================================================================== Edison's lab
def edison_lab(coll):
    x0 = LX
    pfx = f"{P}l"
    room(pfx, x0, 18.0, 12.0, 4.5, coll, wood("#7A5838", pscale=0.6), mat("#D8CCB4", rough=0.85, noise=0.06,
                                                                           pattern="siding"),
         mat("#B8A888", rough=0.85, pattern="planks", pscale=0.8), back_y=LAB_BACK)
    # ceiling beams and posts (the long lab upstairs)
    for k in range(5):
        box(f"{pfx}_beam{k}", (0.25, 18.0, 0.3), (x0 - 8.0 + k * 4.0, 0.0, 4.3), wood(WOOD_D), None, bevel=0.02,
            coll=coll)
    for k, px in enumerate((x0 - 6.0, x0 + 6.0)):
        box(f"{pfx}_post{k}", (0.22, 0.22, 4.3), (px, 3.4, 2.15), wood(WOOD_D), None, bevel=0.02, coll=coll)
        _near(f"{pfx}_post{k}", px, 3.4, 0.25)
    # windows on the back wall (bright daylight)
    sky = mat("#CFE2F4", emit="#DDEBFA", emit_strength=1.3)
    gs = Geos()
    for k, wx in enumerate((x0 - 7.2, x0 + 2.8)):
        box(f"{pfx}_win{k}", (1.3, 0.06, 1.8), (wx, LAB_BACK - 0.02, 2.5), sky, None, bevel=0, coll=coll)
        gf = gs("frame")
        gf.box(wx, LAB_BACK - 0.06, 3.4, 1.5, 0.08, 0.1)
        gf.box(wx, LAB_BACK - 0.08, 1.5, 1.5, 0.14, 0.1)
        for ex in (-1, 1):
            gf.box(wx + ex * 0.7, LAB_BACK - 0.06, 1.6, 0.1, 0.08, 1.8)
        gf.box(wx, LAB_BACK - 0.07, 1.6, 0.06, 0.06, 1.8)
        gf.box(wx, LAB_BACK - 0.07, 2.47, 1.3, 0.06, 0.06)
    for sx in (-1, 1):
        for j, wy in enumerate((3.0, -1.0)):
            box(f"{pfx}_swin{sx}{j}", (0.06, 1.3, 1.8), (x0 + sx * 8.98, wy, 2.5), sky, None, bevel=0, coll=coll)
    gs.done(f"{pfx}_winf", {"frame": mat("#EAE2D2", rough=0.6)}, coll)
    # the lab table
    tx, ty = TABLE
    table(f"{pfx}_table", (tx, ty), (3.6, 1.3), TOP, coll, col="#5A3A22")
    box(f"{pfx}_tableshelf", (3.3, 1.0, 0.05), (tx, ty, 0.3), wood("#5A3A22"), None, bevel=0.01, coll=coll)
    # the material jars (thread, bamboo, paper, hair, wire)
    glass = mat("#E8F2FA", rough=0.05, alpha=0.3, spec=0.9)
    fill_m = [mat("#F0E6D0", rough=0.8), mat("#C8A060", rough=0.7), mat("#F4F0E4", rough=0.9),
              mat("#2A1E18", rough=0.8), mat("#B87A40", rough=0.35, metal=0.8)]
    for k, (jx, jy) in enumerate(JARS):
        cylinder(f"{pfx}_jar{k}", 0.1, 0.3, (jx, jy, TOP + 0.15), glass, None, verts=14, coll=coll)
        cylinder(f"{pfx}_jarlid{k}", 0.105, 0.03, (jx, jy, TOP + 0.315), mat("#6A6A70", metal=0.6, rough=0.4),
                 None, verts=14, coll=coll)
        if k == 1:                                            # bamboo strips standing up
            for j in range(5):
                box(f"{pfx}_bamboo{j}", (0.02, 0.008, 0.42), (jx - 0.04 + j * 0.02, jy, TOP + 0.22), fill_m[1], None,
                    rot=(0, D(-8 + 4 * j), 0), bevel=0, coll=coll)
        elif k == 4:                                          # a coil of wire
            for j in range(6):
                cylinder(f"{pfx}_coil{j}", 0.07, 0.012, (jx, jy, TOP + 0.04 + j * 0.03), fill_m[4], None, verts=12,
                         coll=coll)
        else:
            cylinder(f"{pfx}_jarfill{k}", 0.085, 0.14, (jx, jy, TOP + 0.08), fill_m[k], None, verts=12, coll=coll)
    # loose samples on the table: a spool of thread, paper strips, carbon sticks
    cylinder(f"{pfx}_spool", 0.05, 0.1, (tx - 1.4, ty - 0.35, TOP + 0.05), mat("#E8DCC0", rough=0.8), None,
             rot=(D(90), 0, 0), verts=12, coll=coll)
    for j in range(4):
        box(f"{pfx}_strip{j}", (0.3, 0.03, 0.004), (tx - 0.75 + j * 0.03, ty - 0.3 + j * 0.05, TOP + 0.004),
            mat("#F2EEE0", rough=0.9), None, rot=(0, 0, D(10 * j)), bevel=0, coll=coll)
    for j in range(3):
        box(f"{pfx}_carbon{j}", (0.22, 0.012, 0.012), (tx - 0.45, ty - 0.42 + j * 0.05, TOP + 0.008),
            mat("#1A1A1C", rough=0.5), None, rot=(0, 0, D(5 * j)), bevel=0, coll=coll)
    # the bulb stand (the test bulb goes on it)
    bx, by, bz = TEST
    box(f"{pfx}_stand", (0.26, 0.26, 0.07), (bx, by, TOP + 0.035), wood("#3A2A1E"), None, bevel=0.01, coll=coll)
    cylinder(f"{pfx}_socket", 0.045, 0.05, (bx, by, bz - 0.01), mat("#C8A050", metal=0.8, rough=0.3), None, verts=12,
             coll=coll)
    # the knife switch (slate base, the blade on its pivot)
    sx, sy, sz = SWITCH
    box(f"{pfx}_slate", (0.46, 0.2, 0.04), (sx + 0.15, sy, TOP + 0.02), mat("#2E3036", rough=0.6), None, bevel=0.005,
        coll=coll)
    for j, px in enumerate((sx, sx + 0.32)):
        box(f"{pfx}_clip{j}", (0.04, 0.06, 0.07), (px, sy, TOP + 0.065), mat("#C88A4A", metal=0.8, rough=0.3), None,
            bevel=0.005, coll=coll)
    piv = empty(f"{P}l_switch", (sx, sy, sz), None, coll)
    piv.rotation_euler = (0, D(-70), 0)                       # open at rest
    box(f"{P}l_blade", (0.32, 0.03, 0.012), (0.16, 0, 0), mat("#C88A4A", metal=0.8, rough=0.3), piv, bevel=0,
        coll=coll)
    box(f"{P}l_handle", (0.03, 0.03, 0.1), (0.31, 0, 0.05), mat("#1A1A1C", rough=0.5), piv, bevel=0.005, coll=coll)
    # wires from the switch to the stand and the batteries
    wm = mat("#8A3A2A", rough=0.5)
    PR.tube(f"{pfx}_wire0", (sx - 0.02, sy, TOP + 0.02), (bx + 0.1, by, TOP + 0.02), 0.008, wm, None, coll)
    PR.tube(f"{pfx}_wire1", (sx + 0.34, sy, TOP + 0.02), (tx + 0.95, ty + 0.42, TOP + 0.02), 0.008, wm, None, coll)
    # the battery jars
    for k in range(4):
        jx = tx + 0.95 + k * 0.2
        cylinder(f"{pfx}_cell{k}", 0.08, 0.26, (jx, ty + 0.46, TOP + 0.13), mat("#C8DCD8", rough=0.1, alpha=0.5),
                 None, verts=12, coll=coll)
        box(f"{pfx}_plate{k}", (0.1, 0.012, 0.3), (jx, ty + 0.46, TOP + 0.16), mat("#3A3A40", rough=0.5), None,
            bevel=0, coll=coll)
    # the tray of dead bulbs (a few already in it)
    rx, ry, rz = TRAY
    box(f"{pfx}_tray", (0.6, 0.42, 0.03), (rx, ry, rz + 0.015), wood("#8A6038"), None, bevel=0.005, coll=coll)
    for sx_ in (-1, 1):
        box(f"{pfx}_trayx{sx_}", (0.03, 0.42, 0.09), (rx + sx_ * 0.3, ry, rz + 0.045), wood("#8A6038"), None, bevel=0,
            coll=coll)
        box(f"{pfx}_trayy{sx_}", (0.6, 0.03, 0.09), (rx, ry + sx_ * 0.21, rz + 0.045), wood("#8A6038"), None,
            bevel=0, coll=coll)
    gs = Geos()
    r = random.Random(3)
    for k in range(5):
        x_ = rx - 0.2 + (k % 3) * 0.2 + r.uniform(-0.03, 0.03)
        y_ = ry - 0.09 + (k // 3) * 0.18
        cheap_bulb(gs, x_, y_, rz + 0.03, s=0.8)
    gs.done(f"{pfx}_deadbulbs", {"brass": mat("#A88A50", metal=0.7, rough=0.4),
                                 "glass": mat("#B8B4A8", rough=0.15, alpha=0.5, spec=0.8)}, coll)
    # the shelves of bottles on the back wall + a cabinet
    shelf_bottles(f"{pfx}_shelfA", x0 - 0.6, LAB_BACK, 1.0, 2.8, coll, rows=4, seed=2)
    shelf_bottles(f"{pfx}_shelfB", x0 + 4.6, LAB_BACK, 1.0, 1.6, coll, rows=4, seed=5)
    shelf_bottles(f"{pfx}_shelfC", x0 - 4.6, LAB_BACK, 1.0, 1.8, coll, rows=2, seed=8)
    # the wall clock (hands on pivots)
    cx, cy, cz = CLOCK
    cylinder(f"{pfx}_clockcase", 0.55, 0.12, (cx, cy + 0.08, cz), wood("#5A3A22"), None, rot=(D(90), 0, 0), verts=24,
             coll=coll)
    one_sided(decal(f"{pfx}_clockface", f"{P}clock.png", (0.9, 0.9), (cx, cy, cz), coll=coll, rough=0.6))
    hm = mat("#141418", rough=0.4)
    hh = empty(f"{P}l_hhand", (cx, cy - 0.02, cz), None, coll)
    hh.rotation_euler = (0, D(300), 0)                         # 10 o'clock
    box(f"{P}l_hhand_b", (0.045, 0.012, 0.24), (0, 0, 0.1), hm, hh, bevel=0, coll=coll)
    mh = empty(f"{P}l_mhand", (cx, cy - 0.035, cz), None, coll)
    box(f"{P}l_mhand_b", (0.03, 0.012, 0.36), (0, 0, 0.16), hm, mh, bevel=0, coll=coll)
    sphere(f"{pfx}_clockpin", 0.03, (cx, cy - 0.05, cz), mat("#C8A050", metal=0.8, rough=0.3), None, segs=8,
           coll=coll)
    # the little pipe organ at the back (Edison's lab had one)
    ox = x0 + 6.7
    box(f"{pfx}_organ", (1.8, 0.8, 1.2), (ox, LAB_BACK - 0.5, 0.6), wood("#5A3A22", pscale=0.4), None, bevel=0.02,
        coll=coll)
    g = Geo()
    for j in range(9):
        g.prism(ox - 0.8 + j * 0.2, LAB_BACK - 0.6, 1.2, 0.06, 1.0 + 0.9 * math.sin(j / 8.0 * math.pi), n=10)
    g.obj(f"{pfx}_pipes", mat("#C8A860", metal=0.75, rough=0.3), coll)
    # a side bench with tools, a battery cabinet, chairs, the stools
    table(f"{pfx}_bench2", (x0 - 6.4, 1.6), (2.4, 0.9), 0.9, coll, col="#6A4424")
    for j in range(4):
        cylinder(f"{pfx}_bottle{j}", 0.06, 0.24, (x0 - 7.2 + j * 0.4, 1.7, 1.02), mat("#4A8A5A", rough=0.1,
                                                                                    alpha=0.7),
                 None, verts=10, coll=coll)
    box(f"{pfx}_cabinet", (1.4, 0.6, 1.8), (x0 + 6.6, 1.0, 0.9), wood("#5A3A22"), None, bevel=0.02, coll=coll)
    for k, (sx_, sy_) in enumerate(STOOLS):
        stool(f"{pfx}_stool{k}", (sx_, sy_, 0.0), STOOL_H, coll)
    # gas lamps over the table + daylight fill
    for k, gx in enumerate((tx - 1.2, tx + 1.2)):
        gas_globe(f"{pfx}_gas{k}", (gx, ty + 0.2, 3.1), coll, power=140)
    C.point(f"{pfx}_fill", (tx, ty - 4.0, 2.6), power=420, color="#FFEEDC", radius=1.2)
    C.point(f"{pfx}_back", (x0 - 4.0, 4.0, 3.0), power=200, color="#DDEBFA", radius=1.0)


# =============================================================================== Swan's lab (England, night)
def swan_lab(coll):
    x0 = SX
    pfx = f"{P}s"
    by = room(pfx, x0, 10.0, 8.0, 3.6, coll, wood("#5A3E28", pscale=0.6), mat("#7A5A42", rough=0.85,
                                                                              pattern="planks", pscale=0.7),
              mat("#4A3626", rough=0.85), back_y=4.0)
    # the night window with the moon
    wx, wy, wz = SWAN_WIN
    box(f"{pfx}_night", (1.6, 0.06, 1.4), (wx, by - 0.02, wz), mat("#1A2A5A", emit="#2A3E7A", emit_strength=0.8),
        None, bevel=0, coll=coll)
    sphere(f"{pfx}_moon", 0.16, (wx + 0.35, by - 0.06, wz + 0.3), mat("#F4F0DC", emit="#F4F0DC", emit_strength=2.0),
           None, segs=12, coll=coll)
    gs = Geos()
    gf = gs("frame")
    gf.box(wx, by - 0.08, wz + 0.72, 1.8, 0.1, 0.1)
    gf.box(wx, by - 0.1, wz - 0.8, 1.8, 0.16, 0.1)
    for ex in (-1, 1):
        gf.box(wx + ex * 0.85, by - 0.08, wz - 0.75, 0.1, 0.1, 1.5)
    gf.box(wx, by - 0.09, wz - 0.7, 0.06, 0.06, 1.4)
    gf.box(wx, by - 0.09, wz, 1.6, 0.06, 0.06)
    gs.done(f"{pfx}_winf", {"frame": wood("#3A2A1E")}, coll)
    shelf_bottles(f"{pfx}_shelfA", x0 - 1.6, by, 1.0, 2.4, coll, rows=4, seed=11)
    shelf_bottles(f"{pfx}_shelfB", x0 - 4.0, by, 1.0, 1.4, coll, rows=3, seed=12)
    # the bench with flasks, a retort stand, a burner, a bell jar on a pump
    bx, byy = BENCH
    table(f"{pfx}_bench", (bx, byy), (3.0, 1.0), BENCH_Z, coll, col="#4A3020")
    glass = mat("#E8F2FA", rough=0.04, alpha=0.25, spec=0.9)
    cols = ["#3AA8D8", "#7AD85A", "#E8A030", "#C84AA8"]
    for k, (fx, fy) in enumerate(((bx - 1.1, byy + 0.2), (bx - 0.8, byy + 0.3), (bx + 0.9, byy + 0.25),
                                  (bx + 1.2, byy + 0.1))):
        sphere(f"{pfx}_flask{k}", 0.1, (fx, fy, BENCH_Z + 0.1), glass, None, segs=12, coll=coll)
        sp = sphere(f"{pfx}_liq{k}", 0.085, (fx, fy, BENCH_Z + 0.08), mat(cols[k], rough=0.1, alpha=0.8,
                                                                         emit=cols[k], emit_strength=0.4),
                    None, segs=10, coll=coll)
        sp.scale = (1.0, 1.0, 0.7)
        cylinder(f"{pfx}_neck{k}", 0.025, 0.14, (fx, fy, BENCH_Z + 0.26), glass, None, verts=8, coll=coll)
    im = mat("#2A2C30", rough=0.4, metal=0.5)
    cylinder(f"{pfx}_rod", 0.012, 0.7, (bx - 0.4, byy + 0.35, BENCH_Z + 0.35), im, None, verts=6, coll=coll)
    box(f"{pfx}_rodbase", (0.2, 0.14, 0.02), (bx - 0.4, byy + 0.35, BENCH_Z + 0.01), im, None, bevel=0, coll=coll)
    box(f"{pfx}_clamp", (0.16, 0.02, 0.02), (bx - 0.33, byy + 0.35, BENCH_Z + 0.55), im, None, bevel=0, coll=coll)
    sphere(f"{pfx}_retort", 0.09, (bx - 0.26, byy + 0.35, BENCH_Z + 0.48), glass, None, segs=10, coll=coll)
    px = bx + 0.4
    cylinder(f"{pfx}_pumpplate", 0.2, 0.03, (px, byy + 0.3, BENCH_Z + 0.015), im, None, verts=16, coll=coll)
    sp = sphere(f"{pfx}_belljar", 0.18, (px, byy + 0.3, BENCH_Z + 0.03), glass, None, segs=14, coll=coll)
    sp.scale = (1.0, 1.0, 1.4)
    cylinder(f"{pfx}_pump", 0.06, 0.6, (px + 0.35, byy + 0.38, BENCH_Z + 0.3), mat("#6A6E74", metal=0.7, rough=0.3),
             None, verts=10, coll=coll)
    box(f"{pfx}_pumph", (0.3, 0.03, 0.03), (px + 0.35, byy + 0.38, BENCH_Z + 0.62), im, None, bevel=0, coll=coll)
    # the oil lamp (warm light) and papers
    lx = bx - 0.3
    cylinder(f"{pfx}_lampb", 0.07, 0.1, (lx, byy + 0.05, BENCH_Z + 0.05), mat("#C8A050", metal=0.8, rough=0.3), None,
             verts=12, coll=coll)
    cylinder(f"{pfx}_lampg", 0.05, 0.18, (lx, byy + 0.05, BENCH_Z + 0.2), mat("#FFE8B0", emit="#FFD890",
                                                                              emit_strength=3.0, alpha=0.8),
             None, verts=12, coll=coll)
    C.point(f"{pfx}_lamp", (lx, byy - 0.2, BENCH_Z + 0.5), power=160, color="#FFC880", radius=0.2)
    for j in range(3):
        box(f"{pfx}_paper{j}", (0.21, 0.29, 0.003), (bx + 0.2 + j * 0.06, byy - 0.25, BENCH_Z + 0.003 + j * 0.002),
            mat("#EEE6D2", rough=0.8), None, rot=(0, 0, D(-8 + 9 * j)), bevel=0, coll=coll)
    chair(f"{pfx}_chair", (x0 + 3.2, 1.6, 0.0), D(-30), coll)
    PR.bookshelf(f"{pfx}_books", (x0 + 4.3, by - 0.3, 0.0), 0.0, w=1.2, h=2.0, coll=coll)
    C.point(f"{pfx}_fill", (bx, byy - 3.6, 2.2), power=300, color="#FFE2C0", radius=1.0)
    C.point(f"{pfx}_moonl", (wx, by - 1.0, wz), power=60, color="#9AB0FF", radius=0.6)


# =============================================================================== the lecture hall
def hall_row(k):
    """(y of the bench row k (its front-to-back centre), floor z of row k); row 0 is nearest the stage."""
    return (STAGE_Y - 2.0 - 1.4 * k, 0.4 * k)


def hall_hide_rows(*rows):
    """Hides the simple seated figures of these rows of the lecture hall (a camera between the rows)."""
    names = []
    for ob in bpy.data.objects:
        for k in rows:
            if ob.name.startswith(f"{P}h_crowd{k}_") or ob.name.startswith(f"{P}h_sit{k}_"):
                names.append(ob.name)
    K.hide(*names)
    return names


def lecture_hall(coll):
    x0 = HX
    pfx = f"{P}h"
    wallm = mat("#D8C8A8", rough=0.85, noise=0.06)
    by = room(pfx, x0, 18.0, 18.0, 7.2, coll, wood("#6A4A30", pscale=0.6), wallm, mat("#C8B898", rough=0.85,
                                                                                      pattern="tiles", pscale=2.0),
              back_y=8.0)
    box(f"{pfx}_dado", (18.0, 0.06, 1.2), (x0, by - 0.03, 0.6 + STAGE_Z), wood("#5A3A22"), None, bevel=0, coll=coll)
    # the stage
    box(f"{pfx}_stage", (16.0, by - STAGE_Y, STAGE_Z), (x0, (by + STAGE_Y) / 2, STAGE_Z / 2), wood("#7A5232",
                                                                                                 pscale=0.6),
        None, bevel=0.02, coll=coll)
    box(f"{pfx}_stageedge", (16.0, 0.1, 0.12), (x0, STAGE_Y - 0.02, STAGE_Z - 0.06), wood("#4A3020"), None,
        bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{pfx}_steps{sx}", (1.2, 1.0, STAGE_Z / 2), (x0 + sx * 7.2, STAGE_Y - 0.5, STAGE_Z / 4),
            wood("#7A5232"), None, bevel=0.01, coll=coll)
    # the demonstration table (cloth) and the lectern
    dx, dy = DEMO
    box(f"{pfx}_demo", (2.4, 1.0, 0.9), (dx, dy, STAGE_Z + 0.45), mat("#3A5A4A", rough=0.85, noise=0.05), None,
        bevel=0.02, coll=coll)
    box(f"{pfx}_demotop", (2.5, 1.1, 0.04), (dx, dy, DEMO_Z - 0.02), wood("#5A3A22"), None, bevel=0.01, coll=coll)
    for k in range(3):
        cylinder(f"{pfx}_democell{k}", 0.07, 0.22, (dx - 0.9 + k * 0.17, dy + 0.25, DEMO_Z + 0.11),
                 mat("#C8DCD8", rough=0.1, alpha=0.5), None, verts=12, coll=coll)
    sphere(f"{pfx}_demoflask", 0.1, (dx + 0.9, dy + 0.25, DEMO_Z + 0.1), mat("#E8F2FA", rough=0.04, alpha=0.25),
           None, segs=12, coll=coll)
    lx, ly = LECTERN
    box(f"{pfx}_lectern", (0.8, 0.6, 1.15), (lx, ly, STAGE_Z + 0.575), wood("#5A3A22"), None, bevel=0.02, coll=coll)
    box(f"{pfx}_lecterntop", (0.9, 0.7, 0.06), (lx, ly - 0.05, STAGE_Z + 1.2), wood("#4A3020"), None,
        rot=(D(-14), 0, 0), bevel=0.01, coll=coll)
    # the chalk board with the drawn bulb
    hx_, hy_, hz_ = HALLBOARD
    box(f"{pfx}_boardframe", (4.2, 0.08, 2.6), (hx_, hy_ + 0.06, hz_), wood("#4A3020"), None, bevel=0.02, coll=coll)
    one_sided(decal(f"{pfx}_hallboard", f"{P}hallboard.png", (4.0, 2.4), (hx_, hy_, hz_), coll=coll, rough=0.8))
    # tall night windows on the side walls
    nm = mat("#1A2A5A", emit="#2A3E7A", emit_strength=0.7)
    for sx in (-1, 1):
        for j, wy in enumerate((5.0, 0.0, -5.0)):
            box(f"{pfx}_win{sx}{j}", (0.06, 1.4, 3.0), (x0 + sx * 8.98, wy, 4.2), nm, None, bevel=0, coll=coll)
            box(f"{pfx}_winf{sx}{j}", (0.08, 1.6, 0.12), (x0 + sx * 8.95, wy, 5.76), wood("#4A3020"), None, bevel=0,
                coll=coll)
    # raked rows: platforms and benches; rows 2.. packed with simple seated figures
    fmats = sitter_mats()
    r = random.Random(17)
    for k in range(ROWS):
        y, z = hall_row(k)
        if k > 0:
            box(f"{pfx}_riser{k}", (16.0, 1.4, z), (x0, y, z / 2), wood("#6A4A30", pscale=0.6), None, bevel=0,
                coll=coll)
        box(f"{pfx}_bench{k}", (14.0, 0.45, 0.08), (x0, y + 0.05, z + ROW_SEAT - 0.04), wood("#5A3A22"), None,
            bevel=0.01, coll=coll)
        box(f"{pfx}_benchback{k}", (14.0, 0.08, 0.5), (x0, y - 0.22, z + ROW_SEAT + 0.3), wood("#5A3A22"), None,
            bevel=0.01, coll=coll)
        for sx in (-6.6, 0.0, 6.6):
            box(f"{pfx}_benchleg{k}_{sx}", (0.08, 0.4, ROW_SEAT - 0.08), (x0 + sx, y + 0.05, z + (ROW_SEAT - 0.08) / 2),
                wood("#5A3A22"), None, bevel=0, coll=coll)
        if k in RIGGED_ROWS:
            continue
        gs = Geos()
        n = 12
        for j in range(n):
            px = x0 - 6.3 + j * (12.6 / (n - 1)) + r.uniform(-0.12, 0.12)
            sitter(gs, True, f"{pfx}_sit{k}_{j}", px, y + 0.05, z + ROW_SEAT, r.randint(0, 7), coll,
                   rot_face=math.pi, seed=k * 31 + j)
        gs.done(f"{pfx}_crowd{k}", fmats, coll)
    # gas chandeliers and lights
    for k, (gx, gy) in enumerate(((x0 - 4.0, 1.0), (x0 + 4.0, 1.0), (x0 - 4.0, -6.0), (x0 + 4.0, -6.0))):
        gas_globe(f"{pfx}_gas{k}", (gx, gy, 5.6), coll, power=260)
    C.point(f"{pfx}_stagel", (x0, STAGE_Y + 0.4, 4.4), power=520, color="#FFE2B8", radius=1.0)
    C.point(f"{pfx}_fill", (x0, -4.0, 4.0), power=600, color="#FFE8D0", radius=1.6)


# =============================================================================== the courtroom
def courtroom(coll):
    x0 = CX
    pfx = f"{P}c"
    pan = mat("#6A4428", rough=0.7, pattern="tiles", pscale=1.6, noise=0.06)
    by = room(pfx, x0, 16.0, 14.0, 6.4, coll, wood("#5A3A22", pscale=0.6), pan, mat("#D8CCB4", rough=0.85),
              back_y=7.0)
    box(f"{pfx}_upper", (16.0, 0.06, 2.4), (x0, by - 0.04, 5.2), mat("#D8CCB4", rough=0.85), None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{pfx}_upperside{sx}", (0.06, 20.0, 2.4), (x0 + sx * 7.97, by - 10.0, 5.2), mat("#D8CCB4", rough=0.85),
            None, bevel=0, coll=coll)
        for j, wy in enumerate((3.0, -2.0)):
            box(f"{pfx}_win{sx}{j}", (0.06, 1.6, 1.8), (x0 + sx * 7.94, wy, 5.0), mat("#CFE2F4", emit="#DDEBFA",
                                                                                     emit_strength=1.0),
                None, bevel=0, coll=coll)
    # the judge's dais and high bench
    box(f"{pfx}_dais", (6.4, by - 4.0, DAIS_Z), (x0, (by + 4.0) / 2, DAIS_Z / 2), wood("#4A2E1A", pscale=0.6), None,
        bevel=0.02, coll=coll)
    box(f"{pfx}_benchfront", (5.6, 0.5, DESK_Z - 0.05), (x0, 3.95, (DESK_Z - 0.05) / 2), mat("#5A361E", rough=0.6,
                                                                                            pattern="tiles",
                                                                                            pscale=1.0),
        None, bevel=0.03, coll=coll)
    box(f"{pfx}_desk", (5.9, 0.9, 0.08), (x0, 4.05, DESK_Z), wood("#3E2614"), None, bevel=0.02, coll=coll)
    gx, gy, gz = GAVEL_BLOCK
    cylinder(f"{pfx}_block", 0.13, 0.06, (gx, gy, gz + 0.07), wood("#3A2214"), None, verts=16, coll=coll)
    # the judge's chair (high back)
    jx, jy, jz = JUDGE
    box(f"{pfx}_jseat", (0.9, 0.8, 0.12), (jx, jy, jz + JUDGE_SEAT - 0.06), mat("#7A1E22", rough=0.7), None,
        bevel=0.03, coll=coll)
    box(f"{pfx}_jback", (1.0, 0.16, 1.9), (jx, jy + 0.46, jz + 1.3), mat("#7A1E22", rough=0.7), None, bevel=0.04,
        coll=coll)
    box(f"{pfx}_jbackf", (1.1, 0.14, 2.0), (jx, jy + 0.56, jz + 1.3), wood("#3E2614"), None, bevel=0.03, coll=coll)
    for sx in (-1, 1):
        box(f"{pfx}_jleg{sx}", (0.1, 0.7, JUDGE_SEAT - 0.12), (jx + sx * 0.4, jy, jz + (JUDGE_SEAT - 0.12) / 2),
            wood("#3E2614"), None, bevel=0, coll=coll)
    # papers, an ink stand and books on the desk
    for j in range(2):
        box(f"{pfx}_jpaper{j}", (0.3, 0.22, 0.004), (x0 - 0.9 + j * 0.2, 3.95, DESK_Z + 0.044), mat("#EEE6D2",
                                                                                                   rough=0.8),
            None, rot=(0, 0, D(-6 + 10 * j)), bevel=0, coll=coll)
    box(f"{pfx}_jbooks", (0.4, 0.3, 0.2), (x0 - 2.2, 4.1, DESK_Z + 0.14), mat("#6A2A2A", rough=0.6), None,
        bevel=0.01, coll=coll)
    # the two tables, chairs behind them (facing the judge), papers
    for nm, (tx, ty) in (("edt", EDT), ("swt", SWT)):
        table(f"{pfx}_{nm}", (tx, ty), (2.2, 0.9), CT_Z, coll, col="#5A3A22")
        for j in range(3):
            box(f"{pfx}_{nm}_paper{j}", (0.21, 0.29, 0.004), (tx - 0.5 + j * 0.4, ty - 0.05, CT_Z + 0.004 + j * 0.001),
                mat("#EEE6D2", rough=0.8), None, rot=(0, 0, D(-10 + 8 * j)), bevel=0, coll=coll)
    # a witness stand and the clerk's desk
    box(f"{pfx}_witness", (1.2, 1.0, 1.2), (x0 + 5.0, 3.6, 0.6), wood("#4A2E1A"), None, bevel=0.02, coll=coll)
    box(f"{pfx}_clerk", (2.0, 0.8, 0.9), (x0 - 5.0, 3.4, 0.45), wood("#4A2E1A"), None, bevel=0.02, coll=coll)
    # the rail between the court and the public + spectator benches with simple figures (facing north)
    box(f"{pfx}_rail", (14.0, 0.1, 0.1), (x0, -1.3, 1.0), wood("#3E2614"), None, bevel=0.01, coll=coll)
    for k in range(8):
        box(f"{pfx}_railp{k}", (0.08, 0.08, 1.0), (x0 - 6.8 + k * 1.95, -1.3, 0.5), wood("#3E2614"), None, bevel=0,
            coll=coll)
    gs = Geos()
    r = random.Random(23)
    for k, yb in enumerate((-2.6, -4.2, -5.8)):
        box(f"{pfx}_pbench{k}", (12.0, 0.45, 0.08), (x0, yb, 0.46), wood("#5A3A22"), None, bevel=0.01, coll=coll)
        box(f"{pfx}_pbenchb{k}", (12.0, 0.08, 0.5), (x0, yb - 0.24, 0.8), wood("#5A3A22"), None, bevel=0.01, coll=coll)
        for j in range(9):
            if r.random() < 0.25:
                continue
            px = x0 - 5.4 + j * 1.35 + r.uniform(-0.1, 0.1)
            sitter(gs, True, f"{pfx}_sit{k}_{j}", px, yb, 0.5, r.randint(0, 7), coll, rot_face=math.pi,
                   seed=100 + k * 17 + j)
    gs.done(f"{pfx}_crowd", sitter_mats(), coll)
    for k, (lx, ly) in enumerate(((x0 - 3.0, 2.0), (x0 + 3.0, 2.0), (x0, -3.0))):
        gas_globe(f"{pfx}_gas{k}", (lx, ly, 4.8), coll, power=200)
    C.point(f"{pfx}_fill", (x0, -3.0, 3.6), power=520, color="#FFEEDC", radius=1.4)
    C.point(f"{pfx}_judgel", (x0, 2.0, 4.2), power=260, color="#FFE8D0", radius=0.8)


# =============================================================================== the factory
def factory(coll):
    x0 = FX_
    pfx = f"{P}f"
    by = room(pfx, x0, 20.0, 12.0, 5.0, coll, mat("#8A8478", rough=0.9, noise=0.12, pattern="tiles", pscale=1.4),
              brick(BRICK[2], pscale=1.0), mat("#9A8A74", rough=0.85, pattern="planks", pscale=1.0), back_y=FACT_BACK)
    # big windows high on the back wall
    sky = mat("#CFE2F4", emit="#DDEBFA", emit_strength=1.2)
    for k, wx in enumerate((x0 + 1.6, x0 + 5.2, x0 + 8.0)):
        box(f"{pfx}_win{k}", (2.2, 0.06, 2.0), (wx, by - 0.02, 3.4), sky, None, bevel=0, coll=coll)
        for j in range(3):
            box(f"{pfx}_winb{k}{j}", (0.06, 0.08, 2.0), (wx - 0.55 + j * 0.55, by - 0.06, 3.4), mat("#3A3A40"),
                None, bevel=0, coll=coll)
        box(f"{pfx}_winh{k}", (2.2, 0.08, 0.06), (wx, by - 0.06, 3.4), mat("#3A3A40"), None, bevel=0, coll=coll)
    # the packing table with rows of bulbs and open boxes
    tx, ty = PTABLE
    table(f"{pfx}_ptable", (tx, ty), (5.0, 1.3), PT_Z, coll, col="#7A5838")
    gs = Geos()
    for i in range(12):
        for j in range(2):
            cheap_bulb(gs, tx - 2.2 + i * 0.22, ty + 0.25 + j * 0.24, PT_Z, s=0.85)
    gs.done(f"{pfx}_bulbs", {"brass": mat("#C8A050", metal=0.8, rough=0.3),
                             "glass": mat("#E8F2FA", rough=0.04, alpha=0.3, spec=0.9)}, coll)
    for k in range(4):
        bx_ = tx - 1.8 + k * 1.2
        box(f"{pfx}_obox{k}", (0.3, 0.26, 0.2), (bx_, ty - 0.35, PT_Z + 0.1), mat("#C8A878", rough=0.85, noise=0.06),
            None, bevel=0.01, coll=coll)
    # the glowing test rack on the back wall
    rx, ry, rz = RACK
    box(f"{pfx}_rack", (4.2, 0.3, 2.0), (rx, ry, rz + 1.0), wood("#5A3A22"), None, bevel=0.02, coll=coll)
    gm = mat("#FFE6A0", emit="#FFD27A", emit_strength=5.0, name=f"{P}f_rackglow")
    g = Geo()
    gb = Geo()
    for j in range(3):
        for i in range(10):
            bx_, bz_ = rx - 1.8 + i * 0.4, rz + 0.35 + j * 0.6
            gb.prism(bx_, ry - 0.2, bz_, 0.035, 0.07, n=8)
            g.prism(bx_, ry - 0.2, bz_ + 0.07, 0.05, 0.05, n=8, r_top=0.09)
            g.prism(bx_, ry - 0.2, bz_ + 0.12, 0.09, 0.1, n=8, r_top=0.03)
    g.obj(f"{pfx}_rackbulbs", gm, coll, shadow=False)
    gb.obj(f"{pfx}_rackbases", mat("#C8A050", metal=0.8, rough=0.3), coll)
    C.point(f"{pfx}_rackl", (rx, ry - 1.0, rz + 1.0), power=380, color="#FFD8A0", radius=1.2)
    # stacks of bulb boxes (labels on the fronts) on both sides
    lab_i = 0
    for sx, bx0 in ((-1, x0 - 7.6), (1, x0 + 6.0)):
        for i in range(3):
            for j in range(4):
                nm = f"{pfx}_box{lab_i}"
                box(nm, (0.6, 0.5, 0.4), (bx0 + i * 0.62, 2.6, 0.2 + j * 0.41), mat("#C8A878", rough=0.85,
                                                                                    noise=0.06),
                    None, bevel=0.01, coll=coll)
                if j < 3:
                    one_sided(decal(f"{nm}_lbl", f"{P}boxlabel.png", (0.3, 0.2), (bx0 + i * 0.62, 2.34, 0.2 + j * 0.41),
                                    coll=coll, rough=0.8))
                lab_i += 1
    # hanging bulb lamps from the ceiling (glowing)
    hm = mat("#FFE6A0", emit="#FFD27A", emit_strength=6.0, name=f"{P}f_lampglow")
    for k, (lx, ly) in enumerate(((x0 - 6.0, 0.0), (x0 - 2.0, 1.4), (x0 + 2.0, 1.4), (x0 + 6.0, 0.0),
                                  (x0 - 4.0, -3.0), (x0 + 4.0, -3.0))):
        cylinder(f"{pfx}_cord{k}", 0.01, 1.6, (lx, ly, 4.2), mat("#1A1A1E"), None, verts=6, coll=coll)
        frustum(f"{pfx}_shade{k}", 0.3, 0.08, 0.2, (lx, ly, 3.35), mat("#2E4A3A", rough=0.4), None, coll=coll)
        sphere(f"{pfx}_hb{k}", 0.08, (lx, ly, 3.2), hm, None, segs=10, coll=coll)
        C.point(f"{pfx}_hl{k}", (lx, ly, 3.0), power=120, color="#FFD8A0", radius=0.2)
    C.point(f"{pfx}_fill", (tx, ty - 4.0, 2.8), power=520, color="#FFEEDC", radius=1.4)
    # pillars
    for k, px in enumerate((x0 - 4.8, x0 + 4.8)):
        box(f"{pfx}_pillar{k}", (0.4, 0.4, 5.0), (px, 4.0, 2.5), brick(BRICK[1]), None, bevel=0, coll=coll)
        _near(f"{pfx}_pillar{k}", px, 4.0, 0.3)


# =============================================================================== the English street
def england(coll):
    x0 = EX
    pfx = f"{P}e"
    box(f"{pfx}_ground", (900.0, 900.0, 0.2), (x0, 0.0, -0.1), mat("#5A6A4A", rough=0.95, noise=0.2), None, bevel=0,
        coll=coll)
    box(f"{pfx}_street", (220.0, 2 * STREET_HALF, 0.02), (x0, 0.0, 0.004), mat("#6E6A66", rough=0.9, noise=0.2,
                                                                               pattern="smalltiles", pscale=0.4),
        None, bevel=0, coll=coll)
    for i in range(12):
        flatd(f"{pfx}_cob{i}", f"{P}cobbles.png", (6.0, 8.0), (x0 - 33.0 + i * 6.0, 0.0, 0.01), coll)
    for sy in (-1, 1):
        box(f"{pfx}_pave{sy}", (220.0, 2.0, 0.03), (x0, sy * (STREET_HALF + 1.0), 0.008), mat("#A8A49C", rough=0.9,
                                                                                            noise=0.1,
                                                                                            pattern="tiles",
                                                                                            pscale=0.8),
            None, bevel=0, coll=coll)
        box(f"{pfx}_kerb{sy}", (220.0, 0.2, 0.06), (x0, sy * STREET_HALF, 0.02), mat("#8A8680", rough=0.8), None,
            bevel=0, coll=coll)
    # the terraced brick houses (both rows); windows in one shared material ed_e_win (glow at night)
    gs = Geos()
    r = random.Random(31)
    for sy, yf in ((1, ROW_N), (-1, ROW_S)):
        face = -sy                                             # the north row faces south (-1)
        for i in range(30):
            hx = x0 - 90.0 + i * 6.0
            h = r.choice([7.2, 7.6, 8.0])
            dep = 8.0
            yc = yf + sy * dep / 2
            bc = r.choice(BRICK)
            box(f"{pfx}_h{sy}_{i}", (6.0, dep, h), (hx, yc, h / 2), brick(bc), None, bevel=0, coll=coll)
            g = Geo()
            g.gable(hx, yc, h, 6.0, dep, 2.4, over=0.12)
            g.obj(f"{pfx}_r{sy}_{i}", mat(r.choice(["#3E4048", "#4A4E58", "#545058"]), rough=0.85,
                                         pattern="shingles"), coll)
            gs("chim").box(hx + 2.6, yc, h + 0.6, 0.9, 1.4, 2.4)
            for c in range(3):
                gs("pot").prism(hx + 2.6, yc - 0.4 + c * 0.4, h + 3.0, 0.12, 0.4, n=8)
            shop = (sy == 1 and abs(hx - SHOP[0]) < 0.1)
            door_x = hx - 1.6 if not shop else hx + 1.9
            gs("door%d" % (i % 3)).box(door_x, yf + face * 0.03, 0.0, 1.0, 0.08, 2.3)
            gs("trim").box(door_x, yf + face * 0.05, 2.3, 1.3, 0.1, 0.25)
            gs("step").box(door_x, yf + face * 0.35, 0.0, 1.4, 0.6, 0.16)
            if shop:
                continue
            for wx in (hx + 0.2, hx + 1.9):
                window(gs, wx, yf + face * 0.01, 1.6, 1.0, 1.5, face=face)
            for wx in (hx - 1.6, hx + 0.2, hx + 1.9):
                window(gs, wx, yf + face * 0.01, 4.6, 1.0, 1.6, face=face)
    gs.done(f"{pfx}_terr", {"glass": mat("#2A3448", rough=0.1, spec=0.8, emit="#FFC870", emit_strength=0.0,
                                         name=f"{P}e_win"),
                            "frame": mat("#E8E2D4", rough=0.6), "chim": brick(BRICK[3]),
                            "pot": mat("#B8643A", rough=0.8), "door0": mat("#2A3A5A", rough=0.5),
                            "door1": mat("#5A1E22", rough=0.5), "door2": mat("#1E3A2A", rough=0.5),
                            "trim": mat("#E8E2D4", rough=0.6), "step": mat("#A8A49C", rough=0.9)}, coll)
    # the shop front (north row): a big display window, the fascia board where the sign goes
    sx_, sy_ = SHOP
    box(f"{pfx}_shopwin", (3.2, 0.06, 2.0), (sx_ - 0.9, sy_ - 0.02, 1.5), mat("#3A4458", rough=0.05, spec=0.9,
                                                                             emit="#FFE0A0", emit_strength=0.6),
        None, bevel=0, coll=coll)
    box(f"{pfx}_shopframe", (3.5, 0.12, 0.16), (sx_ - 0.9, sy_ - 0.06, 2.55), wood("#1E3A2A"), None, bevel=0.01,
        coll=coll)
    box(f"{pfx}_shopsill", (3.5, 0.2, 0.5), (sx_ - 0.9, sy_ - 0.1, 0.25), wood("#1E3A2A"), None, bevel=0.01,
        coll=coll)
    box(f"{pfx}_fascia", (5.8, 0.1, 1.0), (sx_, sy_ - 0.05, SIGN_SPOT[2]), wood("#1E3A2A"), None, bevel=0.02,
        coll=coll)
    gs2 = Geos()
    for k in range(6):
        cheap_bulb(gs2, sx_ - 2.2 + k * 0.26, sy_ + 0.25, 0.55, s=0.9)
    gs2.done(f"{pfx}_shopbulbs", {"brass": mat("#C8A050", metal=0.8, rough=0.3),
                                  "glass": mat("#FFE6A0", emit="#FFD27A", emit_strength=3.0)}, coll)
    # gas lamps (night lights)
    for k, (lx, ly) in enumerate(ENG_LAMPS):
        gas_lamp(f"{pfx}_lamp{k}", (lx, ly, 0.0), coll, k=None, lit=True)
        K.night_light(f"nl_{pfx}_lamp{k}", (lx, ly, GAS_LANTERN_Z - 0.3), power=260, color="#FFB860", radius=0.3)
        _near(f"{pfx}_lamp{k}", lx, ly, 0.35)
    # the clock tower at the west end
    tx, ty = TOWER
    box(f"{pfx}_tower", (8.0, 8.0, 30.0), (tx, ty, 15.0), mat("#C8B898", rough=0.9, noise=0.1, pattern="bricks",
                                                              pscale=1.6, mortar="#A89878"),
        None, bevel=0, coll=coll)
    box(f"{pfx}_towertop", (9.0, 9.0, 1.0), (tx, ty, 30.5), mat("#B8A888", rough=0.9), None, bevel=0.05, coll=coll)
    box(f"{pfx}_belfry", (6.4, 6.4, 5.0), (tx, ty, 33.5), mat("#C8B898", rough=0.9), None, bevel=0, coll=coll)
    cone(f"{pfx}_spire", 4.8, 9.0, (tx, ty, 40.5), mat("#4A5A52", rough=0.6, metal=0.3), None, rot=(0, 0, D(45)),
         coll=coll)
    for k, (dx, dy, rz) in enumerate(((0, -4.02, 0.0), (4.02, 0, D(90)), (0, 4.02, D(180)), (-4.02, 0, D(-90)))):
        one_sided(decal(f"{pfx}_clock{k}", f"{P}clock.png", (4.0, 4.0), (tx + dx, ty + dy, 25.0), rot=(0, 0, rz),
                        coll=coll, rough=0.6))
    # more houses behind the rows, far chimneys
    for k in range(24):
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(40, 160)
        hx, hy = x0 + math.cos(a) * d, math.sin(a) * d
        if abs(hy) < 16:
            hy += 20 * (1 if hy >= 0 else -1)
        PR.far_house(f"{pfx}_far{k}", (hx, hy, 0.0), r.choice([0.0, math.pi / 2]), coll, seed=k)
    for k in range(10):
        a = 2 * math.pi * k / 10
        d = r.uniform(450, 650)
        PR.mountain(f"{pfx}_hill{k}", (x0 + math.cos(a) * d, math.sin(a) * d, 0.0), r.uniform(120, 200),
                    r.uniform(25, 45), "#5E7A52", coll, seed=40 + k)
    # the moon (night only, mood extra) in the west over the tower
    one_sided(decal(f"{P}e_moon", f"{P}moon.png", (26.0, 26.0), (x0 - 420.0, 40.0, 120.0), rot=(0, 0, D(90)),
                    coll=coll, unlit=True))
    K.clouds(coll, center=(x0, 0.0), seed=19, n=12, rmin=260, rmax=560, zmin=120, zmax=200)


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (build_world.py --world edison1879)."""
    sc = bpy.context.scene
    K.sky(sc)
    NEAR.clear()
    coll = coll or C.collection(LOC_MENLO)
    menlo(coll)
    edison_lab(C.collection(LOC_LAB))
    swan_lab(C.collection(LOC_SWAN))
    lecture_hall(C.collection(LOC_HALL))
    courtroom(C.collection(LOC_COURT))
    factory(C.collection(LOC_FACTORY))
    england(C.collection(LOC_ENG))
    _tag()
    mood("menlo")
    K.only(LOC_MENLO)
    print("EDISON 1879:", len(bpy.data.objects), "objects")
    return coll
