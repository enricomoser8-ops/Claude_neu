"""EINSTEIN 1919-1922: the world of videos/05-einstein ("Einsteins Nobelpreis-Versprechen": Albert Einstein,
the divorce from Mileva in Zurich 1919, the promise of the Nobel Prize money, the telegram on the ship to Japan
in 1922, the prize for the light discovery, not for relativity).

Layout (x = east, y = north; 1 unit = 1 m; characters stand at GZ):
- LOC_zurich (origin): a Zurich street 1919 running east-west at y = 0 (cobbles, tram rails, sidewalks to
  y = +-6.2). NORTH ROW of houses (fronts at y = FN, facing south: the camera usually stands in the street and
  looks north): the CAFE (x = -24, awning, tables), the BAECKEREI (x = -16, bread in the window), Mileva's
  house no. 12 (x = 0, green door MIL_DOOR), the BANK (x = 18, columns, "BANK" on the frieze), the twin-tower
  church (x = 32, landmark, clock faces, no cross). South row, gas lamps, a blue-white tram (no logo), a closing
  tower house at the west end; at the east end the quay, the lake with a paddle steamer, green hills and the
  snowy Alps far away.
- LOC_study (x = 300): Einstein's study in Berlin (bookshelves, the desk with a green lamp, his chair, a prism
  on a little table by the window with the city view, a globe, the violin on the armchair, a small chalkboard on
  an easel, the door on the east wall where the postman comes in). The south wall is open (camera side).
- LOC_parlour (x = 350): a Zurich parlour (wallpaper, round table with a lace cloth and two chairs, piano,
  sideboard, sofa, window with the lake view). Open south wall.
- LOC_hall (x = 400): a lecture hall (the long chalkboard with three panels: light rays, E = mc2, clock + curved
  grid; the lecture bench with the plate "PROF. A. EINSTEIN"; the light experiment table: lamp, beam, metal
  plate; side tiers in a U open towards the camera). Open south side.
- LOC_ship (x = -600): a 1922 ocean liner steaming north on a bright sea: black hull, white deckhouses, two cream
  funnels, lifeboats, lifebelts, deck chairs on the east promenade (Einstein's railing spot EIN_RAIL), masts with
  rigging and NO flags; a snowy volcano on the horizon ahead (north), gulls.
Shot props built here: nobel_medal, medal_disc, thought_bubble, letter, letter_stack, telegram, paper,
money_bag, coins, pen, pipe, board_cross, light_beam.
Moods: "zurich" (sunny day, blue haze), "study", "parlour", "hall", "sea".
No flags anywhere (also none on the ship), no logos, no religious symbols: the church has plain domed towers.

    blender -b --factory-startup -P tools/blender/build_world.py -- --world einstein1920 --out assets/blender/einstein1920.blend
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
from .tex import decal

D = math.radians
P = "ae_"                                   # prefix of every object and texture of this world
GZ = 0.02                                   # where feet stand
# ---- Zurich street
FN, FS = 6.2, -6.2                          # house fronts: north row (faces south), south row (faces north)
CURB = 3.6                                  # carriageway |y| < CURB, sidewalks CURB..6.2
GF_H = 3.6                                  # ground floor height (shops, doors); the facade decal is above
FAC_H = 9.6                                 # upper floors (facade decal 8 x 9.6)
RAIL_Y = -1.2                               # tram track centre
MIL_DOOR = (0.0, FN, 0.0)                   # Mileva's front door (house no. 12)
MIL_SPOT = (0.5, 5.0, GZ)                   # where Mileva stands in front of her door
BAKERY = (-16.0, FN, 0.0)
BAKERY_SPOT = (-16.1, 4.9, GZ)
CAFE = (-24.0, FN, 0.0)
BANK = (18.0, FN, 0.0)                      # 12 m wide, columns forward to y = 5.3
BANK_STEP = (18.0, 4.7, GZ)
BANK_PLATE = (23.0, 5.0, 0.0)               # free-standing brass board 'BANK' beside the steps
CHURCH = (32.0, FN, 0.0)                    # twin towers at x = 27.5 and 36.5
TRAM = (40.0, RAIL_Y, 0.0)
QUAY_X = 60.0
# ---- interiors
STUDY = (300.0, 0.0, 0.0)
DESK = (301.5, 2.6, 0.0)                    # Einstein's desk (top at DESK_TOP), his chair behind it
DESK_TOP = 0.84
DESK_CHAIR = (301.5, 3.5, 0.0)              # seat height SEAT_H
SEAT_H = 0.5
PRISM = (296.6, 2.7, 0.0)                   # little table with the prism by the window
DOOR_E = (307.0, -1.0, 0.0)                 # doorway in the east wall of the study
EASEL = (305.0, 3.4, 0.0)
PARLOUR = (350.0, 0.0, 0.0)
TABLE = (350.0, 1.3, 0.0)                   # round table (top at TABLE_TOP), chairs SEAT_E / SEAT_M behind it
TABLE_TOP = 0.76
SEAT_E = (348.9, 2.05, 0.0)
SEAT_M = (351.1, 2.05, 0.0)
SEAT_P = 0.48
HALL = (400.0, 0.0, 0.0)
BOARD_Y = 8.8                               # chalkboard surface (north wall)
PANELS = {"light": 396.6, "emc": 400.0, "rel": 403.4}
PANEL_Z = 2.6
BENCH = (400.0, 6.3, 0.0)                   # lecture bench (top at BENCH_H), the speaker stands north of it
BENCH_H = 1.0
APP = (404.8, 7.0, 0.0)                     # light experiment table (top APP_H): lamp west, plate east
APP_H = 0.95
SPEAKER = (399.4, 7.55, GZ)                 # Einstein at the board, behind the bench
TIER_Y, TIER_L = 1.3, 7.8                   # side tiers: centre y and length (x 390.5..395 and 405..409.5)
# ---- ship
SX = -600.0                                 # ship centre line (x); the liner points north (+Y)
DECK_Z = 5.0                                # main deck
SGZ = DECK_Z + GZ
RAIL_X = SX + 7.65                          # east railing
PROM_X = SX + 6.4                           # middle of the east promenade (deckhouse wall at SX + 5)
EIN_RAIL = (SX + 7.05, 2.0, SGZ)            # Einstein at the railing
VOLCANO = (-420.0, 2300.0, 0.0)

MOODS = {
    # sunny Zurich morning: deep blue zenith, pale horizon, blue haze over the lake and the Alps
    "zurich": dict(ground="#8A8478", horizon="#DCE8F4", zenith="#2C74D8", strength=1.05, sun=3.3,
                   sun_col="#FFF2DC", sun_rot=(48, -32), fill=0.85, fill_col="#A8C4FF",
                   haze=(120.0, 1600.0, 0.3, "#C4D6EC"), clouds=("#FFFFFF", 0.45)),
    # the Berlin study: soft daylight from the open side, warm lamps
    "study": dict(exposure=-0.45, ground="#8A8478", horizon="#DCE8F4", zenith="#2C74D8", strength=0.9, sun=2.0,
                  sun_col="#FFEAD0", sun_rot=(35, -20), fill=0.85, fill_col="#B8CCFF",
                  haze=(140.0, 1000.0, 0.2, "#C4D6EC"), clouds=("#FFFFFF", 0.45)),
    "parlour": dict(exposure=-0.45, ground="#8A8478", horizon="#DCE8F4", zenith="#2C74D8", strength=0.9, sun=2.0,
                    sun_col="#FFEAD0", sun_rot=(35, -24), fill=0.85, fill_col="#B8CCFF",
                    haze=(140.0, 1000.0, 0.2, "#C4D6EC"), clouds=("#FFFFFF", 0.45)),
    "hall": dict(exposure=-0.45, ground="#8A8478", horizon="#DCE8F4", zenith="#2C74D8", strength=0.9, sun=2.1,
                 sun_col="#FFEAD0", sun_rot=(38, -18), fill=0.9, fill_col="#B8CCFF",
                 haze=(140.0, 1000.0, 0.2, "#C4D6EC"), clouds=("#FFFFFF", 0.45)),
    # open sea 1922: bright, sun from the east-south-east (lights faces turned to the east railing), far haze
    "sea": dict(exposure=-0.3, ground="#2E6A96", horizon="#D8E8F4", zenith="#2A70D0", strength=1.05, sun=3.4,
                sun_col="#FFF2DC", sun_rot=(46, 58), fill=0.9, fill_col="#A8C4FF",
                haze=(220.0, 3200.0, 0.26, "#C8DAEE"), clouds=("#FFFFFF", 0.45)),
}

WALLS = ["#E8C890", "#E8A88A", "#C8D8B8", "#F0E2C4", "#B8CCE0"]      # the five facade decals ae_fac0..4
ROOFS = ["#A85A3E", "#8E4A36", "#6A6E78"]
WOOD = "#7A4E2E"
WOOD_D = "#4E3020"
STONE = "#B8AE9A"
BRASS = "#C8A050"


def one_sided(ob):
    """A text decal (sign, plaque, poster, paper) readable from its front only: its material culls back faces, so
    a camera behind it never sees the text mirrored, and check_shots knows the back is invisible (no MIRROR)."""
    for sl in ob.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return ob


def mood(name="zurich"):
    """Sets the sky, sun and haze (kit.mood)."""
    K.mood(MOODS, name)


def wood(col=WOOD, rough=0.6, pscale=0.5):
    return mat(col, rough=rough, noise=0.1, pattern="planks", pscale=pscale)


def plaster(col, noise=0.08):
    return mat(col, rough=0.9, noise=noise)


def stone(col=STONE, pscale=1.0):
    return mat(col, rough=0.85, noise=0.12, pattern="bricks", pscale=pscale, mortar="#8A8274")


# =============================================================================== merged geometry
class Geo:
    """A mesh under construction (plain vertex / face lists): many small shapes merged into ONE object (roofs,
    books, posts, far hills): hundreds of pieces stay a few objects."""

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

    def box(self, cx, cy, cz, sx, sy, sz):
        """Axis-aligned block (centre, size)."""
        k = len(self.v)
        x0, x1, y0, y1, z0, z1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2
        self.v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1),
                   (x1, y1, z1), (x0, y1, z1)]
        for a, b, c, d in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            self.f.append((k + a, k + b, k + c, k + d))

    def gable(self, x0, x1, y0, y1, z0, h):
        """Gable roof: ridge along X (at the middle of y0..y1), h high above the eaves z0."""
        k = len(self.v)
        ym = (y0 + y1) / 2
        self.v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, ym, z0 + h), (x1, ym, z0 + h)]
        for fc in ((0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5), (0, 3, 2, 1)):
            self.f.append(tuple(k + i for i in fc))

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


def ring_geo(g, R, r, nu=18, nv=8, seg=None, axis="y"):
    """Torus (lifebelt) into Geo g, centred at the origin, ring in the XZ plane (axis = "y": it faces -Y).
    seg = (i0, i1): only the segments i0..i1-1 of nu (for two-colour belts)."""
    i0, i1 = seg or (0, nu)
    k = len(g.v)
    for i in range(i0, i1 + 1):
        a = 2 * math.pi * i / nu
        for j in range(nv):
            b = 2 * math.pi * j / nv
            rr = R + r * math.cos(b)
            g.v.append((rr * math.cos(a), r * math.sin(b), rr * math.sin(a)))
    for i in range(i1 - i0):
        for j in range(nv):
            j2 = (j + 1) % nv
            a0, a1 = k + i * nv, k + (i + 1) * nv
            g.f.append((a0 + j, a1 + j, a1 + j2, a0 + j2))


# =============================================================================== blockers
BLOCKERS = {"zurich": [], "study": [], "parlour": [], "hall": [], "ship": []}


def _blk(loc, name, x, y, r):
    if all(b[0] != name for b in BLOCKERS[loc]):
        BLOCKERS[loc].append((name, x, y, r))


def _static_blockers():
    """The same list as the builders register, computed from the constants alone: render_shot.py reopens the
    .blend and never runs build(), so the shots need it at import time."""
    for k, x in enumerate(range(-50, 60, 16)):
        _blk("zurich", f"{P}lampn{k}", x + 8.0, CURB + 0.5, 0.35)
        _blk("zurich", f"{P}lamps{k}", x - 4.0, -CURB - 0.5, 0.35)
    xc = CAFE[0]
    nm = f"{P}hn4"
    for k, tx in enumerate((-2.2, 1.6)):
        _blk("zurich", f"{nm}_tab{k}", xc + tx, 4.9, 0.55)
        _blk("zurich", f"{nm}_tab{k}_ch", xc + tx + 0.62, 4.9, 0.4)
    _blk("zurich", f"{P}hn5_basket", BAKERY[0] + 0.9, FN - 0.6, 0.45)
    _blk("zurich", f"{P}hn5_stand", BAKERY[0] - 1.2, FN - 0.62, 1.6)
    _blk("zurich", f"{P}hn7_plant", MIL_DOOR[0] - 1.45, FN - 0.45, 0.4)
    _blk("zurich", f"{P}bank_plate", BANK_PLATE[0], BANK_PLATE[1], 0.75)
    _blk("zurich", f"{P}tram", TRAM[0], TRAM[1], 5.4)
    ox, oy, _ = STUDY
    _blk("study", f"{P}st_prismt", PRISM[0], PRISM[1], 0.55)
    _blk("study", f"{P}st_globe", ox - 5.6, oy + 1.2, 0.4)
    _blk("study", f"{P}st_arm", ox + 5.6, oy + 0.6, 0.65)
    _blk("study", f"{P}st_easel", EASEL[0], EASEL[1], 0.7)
    _blk("study", f"{P}st_doorleaf", ox + 7.0 - 0.7, DOOR_E[1] - 0.55, 0.75)
    _blk("parlour", f"{P}pa_plant", PARLOUR[0] + 4.9, PARLOUR[1] + 5.0 - 0.6, 0.5)
    _blk("hall", f"{P}ha_app", APP[0], APP[1], 1.0)
    for k, y in enumerate((-10.0, -7.6, 6.0, 8.4, 13.5)):
        _blk("ship", f"{P}dchair{k}", SX + 5.75, y, 0.8)
    for k, (x, y) in enumerate(((SX - 4.0, 26.0), (SX + 4.0, 27.0), (SX - 4.0, -26.0), (SX + 4.0, -27.0))):
        _blk("ship", f"{P}vent{k}", x, y, 0.7)


def hide_blockers(cams, target, where, margin=0.3, extra=()):
    """Hides (for this shot) every listed prop of location `where` (lamp posts, cafe tables, tram, easel, globe,
    deck chairs, ventilators, lifeboats...) standing close to a line camera -> target, for each camera position
    in cams. 2D test: distance from the prop to the segment < radius + margin, between the two ends."""
    names = []
    tx, ty = target[0], target[1]
    for nm, x, y, rad in list(BLOCKERS.get(where, [])) + list(extra):
        for c in cams:
            cx, cy = c[0], c[1]
            dx, dy = tx - cx, ty - cy
            L2 = dx * dx + dy * dy
            if L2 < 1e-6:
                continue
            t = ((x - cx) * dx + (y - cy) * dy) / L2
            if t < -0.05 or t > 0.97:
                continue
            px, py = cx + t * dx, cy + t * dy
            if math.hypot(x - px, y - py) < rad + margin:
                names.append(nm)
                break
    K.hide(*names)
    return names


# =============================================================================== small reusable pieces
def gas_lamp(name, loc, coll, where="zurich"):
    """Cast-iron gas lamp: base, fluted post, a four-sided glass lantern with a little roof."""
    r = PR.root_of(name, loc, 0.0, coll=coll)
    iron = mat("#2E3A34", rough=0.45, metal=0.5)
    cylinder(f"{name}_base", 0.2, 0.6, (0, 0, 0.3), iron, r, verts=8, coll=coll)
    cylinder(f"{name}_post", 0.07, 3.4, (0, 0, 2.2), iron, r, verts=8, coll=coll)
    box(f"{name}_lantern", (0.36, 0.36, 0.5), (0, 0, 4.1), mat("#FFF0C8", emit="#FFD9A0", emit_strength=0.35,
                                                               rough=0.3), r, bevel=0.03, coll=coll)
    frustum(f"{name}_roof", 0.3, 0.06, 0.26, (0, 0, 4.48), iron, r, verts=4, coll=coll)
    _blk(where, name, loc[0], loc[1], 0.35)
    return r


def chair(name, loc, rot_z, coll, col=WOOD, seat=0.48, where=None, back=True):
    """Simple wooden chair (seat at `seat`), the backrest on the +Y side before rotation (sitter faces -Y)."""
    r = PR.root_of(name, loc, rot_z, coll=coll)
    w = mat(col, rough=0.5, noise=0.06)
    box(f"{name}_seat", (0.56, 0.52, 0.07), (0, 0, seat), w, r, bevel=0.02, coll=coll)
    if back:
        box(f"{name}_back", (0.56, 0.07, 0.62), (0, 0.24, seat + 0.36), w, r, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_leg{sx}{sy}", (0.05, 0.05, seat), (sx * 0.23, sy * 0.21, seat / 2), w, r, bevel=0,
                coll=coll)
    if where:
        _blk(where, name, loc[0], loc[1], 0.45)
    return r


BOOK_COLS = ["#8A2A2A", "#2E4A6A", "#3E5A3A", "#6A4A2A", "#C8A050", "#4A2E4A", "#B8B0A0"]


def book_geos():
    return {c: Geo() for c in BOOK_COLS}


def book_flush(prefix, gs, coll):
    for k, (c, g) in enumerate(gs.items()):
        g.obj(f"{prefix}_books{k}", mat(c, rough=0.6, noise=0.06), coll)


def shelf_unit(name, loc, rot_z, w, h, coll, gs, seed, depth=0.4, n=None):
    """Tall wooden bookcase (back to +Y before rotation) with shelves; the books go into the Geo dict gs
    (world coordinates: only rot_z in (0, +-90, 180) is supported for the books)."""
    r = PR.root_of(name, loc, rot_z, coll=coll)
    wd = wood("#6A4226", pscale=0.4)
    box(f"{name}_back", (w, 0.04, h), (0, depth / 2 - 0.02, h / 2), wd, r, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_side{sx}", (0.06, depth, h), (sx * w / 2, 0, h / 2), wd, r, bevel=0.01, coll=coll)
    n = n or max(3, int(h / 0.42))
    sh = Geo()
    for k in range(n + 1):
        sh.box(0, 0, k * h / n + 0.02, w, depth, 0.04)
    sh.box(0, -0.02, h + 0.06, w + 0.16, depth + 0.08, 0.1)
    so = sh.obj(f"{name}_shelves", wd, coll)
    so.parent = r
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    for k in range(n):
        z = loc[2] + k * h / n + 0.04
        rr = random.Random(seed * 13 + k)
        u = -w / 2 + 0.06
        keys = list(gs.keys())
        while u < w / 2 - 0.1:
            bw, bh = rr.uniform(0.04, 0.09), rr.uniform(0.22, min(0.34, h / n - 0.06))
            dd = depth * rr.uniform(0.7, 0.9)
            lx, ly = u + bw / 2, 0.0
            wx, wy = loc[0] + lx * ca - ly * sa, loc[1] + lx * sa + ly * ca
            sx_, sy_ = (bw, dd) if abs(sa) < 0.5 else (dd, bw)
            gs[rr.choice(keys)].box(wx, wy, z + bh / 2, sx_, sy_, bh)
            u += bw + 0.006
            if rr.random() < 0.07:
                u += 0.14
    return r


def window_relief(name, loc, rot_z, coll, w=1.2, h=1.6, glass="#5C88B8", frame="#F2EEE4", emit=0.0):
    """A ground-floor window in relief: frame, panes (blue sky reflection), cross bar, sill."""
    r = PR.root_of(name, loc, rot_z, coll=coll)
    fm = mat(frame, rough=0.5, noise=0.04)
    box(f"{name}_frame", (w + 0.16, 0.1, h + 0.16), (0, 0, 0), fm, r, bevel=0.02, coll=coll)
    gm = mat(glass, rough=0.12, spec=0.8, emit=glass if emit else None, emit_strength=emit)
    box(f"{name}_glass", (w, 0.1, h), (0, -0.02, 0), gm, r, bevel=0, coll=coll)
    box(f"{name}_bar", (0.06, 0.04, h), (0, -0.08, 0), fm, r, bevel=0, coll=coll)
    box(f"{name}_sill", (w + 0.3, 0.2, 0.08), (0, -0.1, -h / 2 - 0.1), fm, r, bevel=0.02, coll=coll)
    return r


# =============================================================================== Zurich street
def zurich(coll):
    """The street, the two rows of houses, shops, bank, church, lamps, tram, quay, lake, hills, Alps."""
    box(f"{P}z_ground", (184.0, 120.0, 0.1), (-28.0, 0.0, -0.05), mat("#8C8678", rough=0.95, noise=0.1), None,
        bevel=0, coll=coll)
    box(f"{P}z_street", (124.0, 2 * CURB, 0.02), (-2.0, 0.0, 0.0), mat("#8A847A", rough=0.9, noise=0.12,
                                                                     pattern="smalltiles", pscale=0.35,
                                                                     mortar="#5E5A52"), None, bevel=0, coll=coll)
    for sy in (-1, 1):
        box(f"{P}z_walk{sy}", (124.0, FN - CURB, 0.03), (-2.0, sy * (CURB + FN) / 2, 0.0),
            mat("#C4BEB2", rough=0.9, noise=0.08, pattern="tiles", pscale=0.55, mortar="#8E887C"), None, bevel=0,
            coll=coll)
        box(f"{P}z_curb{sy}", (124.0, 0.24, 0.06), (-2.0, sy * CURB, 0.0), mat("#9A968E", rough=0.8, noise=0.1),
            None, bevel=0.01, coll=coll)
    for k in range(15):                                              # detailed cobbles in the action zone
        x = -34.0 + k * 4.0
        for j, y in enumerate((-1.8, 1.8)):
            decal(f"{P}z_cob{k}_{j}", f"{P}cobble.png", (4.0, 3.6), (x, y, 0.014), rot=(D(-90), 0, 0), coll=coll,
                  rough=0.85)
        for j, sy in enumerate((-1, 1)):
            decal(f"{P}z_slab{k}_{j}", f"{P}slabs.png", (4.0, FN - CURB - 0.25),
                  (x, sy * ((CURB + FN) / 2 + 0.1), 0.019), rot=(D(-90), 0, 0), coll=coll, rough=0.85)
    rm = mat("#7A7C80", rough=0.3, metal=0.8)
    for sy in (-1, 1):                                               # tram rails (flush, a thin shine)
        box(f"{P}z_rail{sy}", (124.0, 0.08, 0.02), (-2.0, RAIL_Y + sy * 0.72, 0.016), rm, None, bevel=0,
            coll=coll)
    roofs = {c: Geo() for c in ROOFS}
    chim = Geo()
    north = [(-56, "h", 0), (-48, "h", 1), (-40, "h", 2), (-32, "h", 4), (-24, "cafe", 1), (-16, "baeck", 0),
             (-8, "h", 4), (0, "mil", 3), (8, "h", 2), (18, "bank", 0), (32, "church", 0), (44, "h", 1),
             (52, "h", 3)]
    for k, (xc, kind, fk) in enumerate(north):
        if kind == "bank":
            bank(coll, roofs)
        elif kind == "church":
            church(coll)
        else:
            house(f"{P}hn{k}", xc, 1, fk, coll, roofs, chim, kind, seed=k)
    for k, xc in enumerate(range(-56, 60, 8)):
        house(f"{P}hs{k}", float(xc), -1, (k * 3 + 2) % 5, coll, roofs, chim, "h", seed=40 + k)
    for k, c in enumerate(ROOFS):
        roofs[c].obj(f"{P}z_roofs{k}", mat(c, rough=0.8, noise=0.12, pattern="shingles", pscale=0.5), coll)
    chim.obj(f"{P}z_chimneys", mat("#8A5A44", rough=0.85, noise=0.1), coll)
    west_tower(coll)
    for k, x in enumerate(range(-50, 60, 16)):                       # gas lamps on both sidewalks
        gas_lamp(f"{P}lampn{k}", (x + 8.0, CURB + 0.5, 0.0), coll)
        gas_lamp(f"{P}lamps{k}", (x - 4.0, -CURB - 0.5, 0.0), coll)
    tram(f"{P}tram", TRAM, coll)
    quay_lake(coll)
    far_land(coll)
    K.clouds(coll, center=(200, 0), seed=7, n=20, rmin=260, rmax=620, zmin=90, zmax=170)
    PR.bird_flock(f"{P}z_birds", (10.0, 40.0, 26.0), coll, n=6, seed=4, f_end=600)


def house(name, xc, side, fk, coll, roofs, chim, kind="h", seed=0, w=8.0):
    """One town house: body, ground floor (door, windows or shop front), facade decal above (ae_fac<fk>),
    cornice, gable roof (into the merged roofs), chimneys. side = 1: north row (faces south), -1: south row."""
    r = random.Random(seed)
    F = FN if side > 0 else FS
    dep = 10.0
    H = GF_H + FAC_H
    wall = WALLS[fk]
    yc = F + side * dep / 2
    box(f"{name}_body", (w - 0.04, dep, H), (xc, yc, H / 2), plaster(wall), None, bevel=0, coll=coll)
    fy = F - side * 0.02                                              # just in front of the wall
    rot = (0, 0, 0) if side > 0 else (0, 0, D(180))
    decal(f"{name}_fac", f"{P}fac{fk}.png", (w - 0.06, FAC_H), (xc, fy, GF_H + FAC_H / 2), rot=rot, coll=coll,
          rough=0.85)
    dark = mat("#6E6658", rough=0.85, noise=0.1)
    box(f"{name}_plinth", (w - 0.04, 0.12, 0.5), (xc, F - side * 0.06, 0.25), dark, None, bevel=0.01, coll=coll)
    box(f"{name}_cornice", (w + 0.1, 0.5, 0.32), (xc, F - side * 0.2, H + 0.1), mat("#E8E0CE", rough=0.7), None,
        bevel=0.04, coll=coll)
    box(f"{name}_band", (w - 0.04, 0.16, 0.22), (xc, F - side * 0.08, GF_H), mat("#D8CCB4", rough=0.8), None,
        bevel=0.02, coll=coll)
    roofs[ROOFS[seed % len(ROOFS)]].gable(xc - w / 2, xc + w / 2, F - side * 0.3, F + side * (dep + 0.3), H + 0.2,
                                          r.uniform(3.2, 4.2)) if side > 0 else \
        roofs[ROOFS[seed % len(ROOFS)]].gable(xc - w / 2, xc + w / 2, F - dep - 0.3, F + 0.3, H + 0.2,
                                              r.uniform(3.2, 4.2))
    for k in range(r.randint(1, 2)):
        chim.box(xc + r.uniform(-2.5, 2.5), yc + side * r.uniform(-1, 2), H + 3.6, 0.6, 0.6, 2.2)
    if kind == "h":
        door_x = xc + r.choice((-2.2, 2.2))
        box(f"{name}_door", (1.2, 0.12, 2.5), (door_x, F - side * 0.05, 1.25), mat(r.choice(["#3E5A3A", "#5A3A2A",
                                                                                            "#2E4A6A"]), rough=0.5),
            None, bevel=0.02, coll=coll)
        wx = xc - (door_x - xc)
        window_relief(f"{name}_win", (wx, F - side * 0.04, 1.9), rot[2], coll)
    elif kind == "cafe":
        cafe(name, xc, coll)
    elif kind == "baeck":
        baeckerei(name, xc, coll)
    elif kind == "mil":
        mileva_house(name, xc, coll)


def shop_front(name, xc, coll, col, glass="#6E9AC4"):
    """Shop ground floor: dark wooden shop front, big window, glazed door."""
    F = FN
    wd = mat(col, rough=0.45, noise=0.05)
    box(f"{name}_sf", (7.0, 0.16, 3.2), (xc, F - 0.08, 1.7), wd, None, bevel=0.03, coll=coll)
    box(f"{name}_sfwin", (4.0, 0.1, 1.9), (xc - 1.2, F - 0.18, 1.75), mat(glass, rough=0.12, spec=0.8, emit="#F2E2C0",
                                                                           emit_strength=0.25), None, bevel=0,
        coll=coll)
    box(f"{name}_sfdoor", (1.2, 0.1, 2.5), (xc + 2.3, F - 0.18, 1.35), mat(glass, rough=0.12, spec=0.8), None,
        bevel=0, coll=coll)
    box(f"{name}_sfsill", (4.3, 0.36, 0.1), (xc - 1.2, F - 0.28, 0.76), wd, None, bevel=0.02, coll=coll)


def cafe(name, xc, coll):
    shop_front(name, xc, coll, "#6A2A2A")
    one_sided(decal(f"{name}_sign", f"{P}sign_cafe.png", (2.4, 0.56), (xc, FN - 0.2, 3.25), coll=coll, rough=0.6))
    aw = mat("#B83A34", rough=0.7, noise=0.06)
    box(f"{name}_awning", (6.4, 1.8, 0.06), (xc - 0.3, FN - 0.95, 2.95), aw, None, rot=(D(-14), 0, 0), bevel=0,
        coll=coll)
    for k in range(8):                                               # cream stripes
        box(f"{name}_aws{k}", (0.36, 1.82, 0.065), (xc - 3.2 + 0.4 + k * 0.8, FN - 0.95, 2.95), mat("#F2E8D2"),
            None, rot=(D(-14), 0, 0), bevel=0, coll=coll)
    box(f"{name}_awv", (6.4, 0.04, 0.3), (xc - 0.3, FN - 1.82, 2.6), aw, None, bevel=0, coll=coll)
    for k, tx in enumerate((-2.2, 1.6)):                             # tables on the sidewalk
        t = PR.root_of(f"{name}_tab{k}", (xc + tx, 4.9, 0.0), 0.0, coll=coll)
        cylinder(f"{name}_tab{k}_top", 0.42, 0.04, (0, 0, 0.74), mat("#F0EAE0", rough=0.5), t, verts=16, coll=coll)
        cylinder(f"{name}_tab{k}_leg", 0.04, 0.72, (0, 0, 0.36), mat("#2E2E30", metal=0.6, rough=0.4), t, verts=8,
                 coll=coll)
        cylinder(f"{name}_tab{k}_cup", 0.05, 0.07, (0.12, 0.05, 0.795), mat("#FFFFFF", rough=0.3), t, verts=10,
                 coll=coll)
        chair(f"{name}_tab{k}_ch", (xc + tx + 0.62, 4.9, 0.0), D(90), coll, col="#2E2E30", seat=0.46)
        _blk("zurich", f"{name}_tab{k}", xc + tx, 4.9, 0.55)
        _blk("zurich", f"{name}_tab{k}_ch", xc + tx + 0.62, 4.9, 0.4)


def baeckerei(name, xc, coll):
    shop_front(name, xc, coll, "#3E5A3A")
    one_sided(decal(f"{name}_sign", f"{P}sign_baeck.png", (2.8, 0.544), (xc, FN - 0.2, 3.25), coll=coll, rough=0.6))
    g = Geo()
    rr = random.Random(5)
    sy = FN - 0.62                                                  # bread stand in front of the shop window
    box(f"{name}_stand", (3.6, 0.5, 0.82), (xc - 1.2, sy, 0.41), wood("#8A5A34"), None, bevel=0.02, coll=coll)
    box(f"{name}_stand2", (3.4, 0.26, 0.3), (xc - 1.2, sy + 0.12, 0.97), wood("#8A5A34"), None, bevel=0.02,
        coll=coll)
    for k, (z, dy) in enumerate(((0.92, -0.12), (1.22, 0.12))):
        for j in range(6):
            g.blob(xc - 2.7 + j * 0.6, sy + dy, z, 0.2, 0.11, 0.09, nu=8, nv=5, rnd=rr, lump=0.06)
    g.obj(f"{name}_bread", mat("#C8863E", rough=0.6, noise=0.12), coll)
    _blk("zurich", f"{name}_stand", xc - 1.2, sy, 1.6)
    bk = PR.root_of(f"{name}_basket", (xc + 0.9, FN - 0.6, 0.0), 0.0, coll=coll)
    frustum(f"{name}_basket_b", 0.3, 0.38, 0.32, (0, 0, 0.66), mat("#A87A44", rough=0.8, noise=0.1), bk, verts=12,
            coll=coll)
    box(f"{name}_basket_st", (0.5, 0.5, 0.5), (0, 0, 0.25), wood("#6A4226"), bk, bevel=0.02, coll=coll)
    for j in range(4):
        sphere(f"{name}_basket_l{j}", 0.13, (-0.12 + (j % 2) * 0.24, -0.08 + (j // 2) * 0.16, 0.86),
               mat("#C8863E", rough=0.6, noise=0.12), bk, segs=10, coll=coll).scale = (1.3, 0.8, 0.7)
    _blk("zurich", f"{name}_basket", xc + 0.9, FN - 0.6, 0.45)


def mileva_house(name, xc, coll):
    """House no. 12: green door with a fanlight, brass knob, two stone steps, the number plate, two windows with
    red geraniums, a potted plant by the door."""
    F = FN
    fr = mat("#E8E0CE", rough=0.7)
    box(f"{name}_dframe", (1.7, 0.14, 2.9), (xc, F - 0.07, 1.45), fr, None, bevel=0.03, coll=coll)
    box(f"{name}_door", (1.3, 0.1, 2.5), (xc, F - 0.13, 1.37), mat("#2E5A3E", rough=0.45), None, bevel=0.02,
        coll=coll)
    for k in range(2):
        box(f"{name}_dpan{k}", (0.9, 0.03, 0.8), (xc, F - 0.19, 0.75 + k * 1.05), mat("#3A6A4A", rough=0.4), None,
            bevel=0.02, coll=coll)
    sphere(f"{name}_knob", 0.05, (xc + 0.45, F - 0.24, 1.2), mat(BRASS, metal=0.9, rough=0.25), None, segs=10,
           coll=coll)
    box(f"{name}_fan", (1.2, 0.06, 0.3), (xc, F - 0.15, 2.72), mat("#6E9AC4", rough=0.15, emit="#F2E2C0",
                                                                    emit_strength=0.2), None, bevel=0, coll=coll)
    for k in range(2):
        box(f"{name}_step{k}", (2.2 - k * 0.4, 0.5 - k * 0.2, 0.12), (xc, F - 0.4 + k * 0.1, 0.06 + k * 0.12),
            mat("#B0A898", rough=0.85, noise=0.1), None, bevel=0.02, coll=coll)
    one_sided(decal(f"{name}_no", f"{P}houseno.png", (0.4, 0.3), (xc + 1.25, F - 0.03, 2.2), coll=coll, rough=0.5))
    for k, sx in enumerate((-1, 1)):
        wx = xc + sx * 2.6
        window_relief(f"{name}_win{k}", (wx, F - 0.04, 1.95), 0.0, coll)
        box(f"{name}_wbox{k}", (1.4, 0.3, 0.22), (wx, F - 0.3, 0.88), mat("#8A5A34", rough=0.7), None, bevel=0.02,
            coll=coll)
        for j in range(5):
            sphere(f"{name}_ger{k}_{j}", 0.11, (wx - 0.5 + j * 0.25, F - 0.3, 1.06),
                   mat(("#E8302E", "#3E8A3A")[j % 2], rough=0.6), None, segs=8, coll=coll)
    PR.plant_pot(f"{name}_plant", (xc - 1.45, F - 0.45, 0.0), s=0.9, coll=coll, seed=3)
    _blk("zurich", f"{name}_plant", xc - 1.45, F - 0.45, 0.4)


def bank(coll, roofs):
    """The bank (12 m wide): rusticated stone, four columns on a stepped base, the frieze with 'BANK', a big
    bronze door, tall windows, flat roof with a balustrade."""
    xc = BANK[0]
    F = FN
    w, dep, H = 12.0, 12.0, 12.0
    st = stone("#C8BEA8", pscale=0.9)
    box(f"{P}bank_body", (w, dep, H), (xc, F + dep / 2, H / 2), st, None, bevel=0, coll=coll)
    lt = mat("#D8D0BC", rough=0.75, noise=0.08)
    for k in range(3):
        box(f"{P}bank_step{k}", (8.4 - k * 0.6, 1.2 - k * 0.3, 0.16), (xc, F - 0.6 + k * 0.15, 0.08 + k * 0.16), lt,
            None, bevel=0.02, coll=coll)
    for k, dx in enumerate((-3.0, -1.0, 1.0, 3.0)):
        cylinder(f"{P}bank_col{k}", 0.32, 5.6, (xc + dx, F - 0.75, 3.28), lt, None, verts=16, coll=coll)
        box(f"{P}bank_cap{k}", (0.85, 0.85, 0.24), (xc + dx, F - 0.75, 6.18), lt, None, bevel=0.03, coll=coll)
        box(f"{P}bank_base{k}", (0.8, 0.8, 0.2), (xc + dx, F - 0.75, 0.58), lt, None, bevel=0.03, coll=coll)
    box(f"{P}bank_frieze", (8.6, 1.4, 1.1), (xc, F - 0.6, 6.85), lt, None, bevel=0.04, coll=coll)
    one_sided(decal(f"{P}bank_sign", f"{P}sign_bank.png", (3.6, 0.81), (xc, F - 1.32, 6.85), coll=coll, rough=0.6))
    ped = Geo()
    ped.v += [(xc - 4.4, F - 1.3, 7.4), (xc + 4.4, F - 1.3, 7.4), (xc, F - 1.3, 8.9),
              (xc - 4.4, F + 0.1, 7.4), (xc + 4.4, F + 0.1, 7.4), (xc, F + 0.1, 8.9)]
    ped.f += [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    ped.obj(f"{P}bank_pediment", lt, coll)
    bp = PR.root_of(f"{P}bank_plate", BANK_PLATE, 0.0, coll=coll)        # brass name board beside the steps
    for sx in (-1, 1):
        cylinder(f"{P}bank_plate_p{sx}", 0.04, 1.5, (sx * 0.62, 0.04, 0.75), mat("#2E3A34", metal=0.5, rough=0.4),
                 bp, verts=8, coll=coll)
    box(f"{P}bank_plate_b", (1.4, 0.05, 0.4), (0, 0.0, 1.55), mat("#9A7A3E", metal=0.7, rough=0.3), bp, bevel=0.01,
        coll=coll)
    one_sided(decal(f"{P}bank_plate_t", f"{P}sign_bank.png", (1.3, 0.2925), (0, -0.032, 1.55), bp, coll=coll,
                    rough=0.5))
    _blk("zurich", f"{P}bank_plate", BANK_PLATE[0], BANK_PLATE[1], 0.75)
    box(f"{P}bank_door", (2.0, 0.12, 3.6), (xc, F - 0.06, 2.1), mat("#7A5A2E", metal=0.6, rough=0.35), None,
        bevel=0.03, coll=coll)
    for k in range(2):
        box(f"{P}bank_dpan{k}", (0.7, 0.04, 1.4), (xc - 0.45 + k * 0.9, F - 0.14, 2.3), mat("#9A7A3E", metal=0.7,
                                                                                              rough=0.3),
            None, bevel=0.02, coll=coll)
    for k, dx in enumerate((-5.0, 5.0)):
        window_relief(f"{P}bank_win{k}", (xc + dx, F - 0.04, 2.6), 0.0, coll, w=1.2, h=2.6)
        window_relief(f"{P}bank_winu{k}", (xc + dx, F - 0.04, 8.4), 0.0, coll, w=1.2, h=2.0)
    for k in range(4):
        window_relief(f"{P}bank_winm{k}", (xc - 3.0 + k * 2.0, F - 0.04, 9.8), 0.0, coll, w=1.0, h=1.6)
    box(f"{P}bank_cornice", (w + 0.4, 0.7, 0.4), (xc, F - 0.15, H + 0.2), lt, None, bevel=0.04, coll=coll)
    bal = Geo()
    for k in range(25):
        bal.prism(xc - 5.8 + k * 0.48, F - 0.1, H + 0.4, 0.08, 0.7, n=6)
    bal.box(xc, F - 0.1, H + 1.15, w, 0.3, 0.12)
    bal.obj(f"{P}bank_balustrade", lt, coll)


def church(coll):
    """Twin-tower church (landmark; generic, no cross): sandstone body, two square towers with clock faces and
    octagonal green copper domes, a big round window, an arched portal."""
    xc = CHURCH[0]
    F = FN
    st = stone("#D8C8A8", pscale=1.2)
    box(f"{P}ch_body", (16.0, 22.0, 15.0), (xc, F + 11.0, 7.5), st, None, bevel=0, coll=coll)
    rr = Geo()
    rr.v += [(xc - 8.0, F + 4, 15.0), (xc + 8.0, F + 4, 15.0), (xc + 8.0, F + 22, 15.0), (xc - 8.0, F + 22, 15.0),
             (xc, F + 4, 20.0), (xc, F + 22, 20.0)]
    rr.f += [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2)]
    rr.obj(f"{P}ch_roof", mat("#6A6E78", rough=0.7, noise=0.1, pattern="shingles", pscale=0.5), coll)
    cop = mat("#6AA890", rough=0.6, noise=0.12, metal=0.3)
    for k, dx in enumerate((-4.5, 4.5)):
        tx = xc + dx
        box(f"{P}ch_tower{k}", (5.0, 5.0, 30.0), (tx, F + 2.5, 15.0), st, None, bevel=0.05, coll=coll)
        box(f"{P}ch_tcorn{k}", (5.6, 5.6, 0.6), (tx, F + 2.5, 30.2), mat("#C8B898", rough=0.8), None, bevel=0.05,
            coll=coll)
        cylinder(f"{P}ch_drum{k}", 2.1, 4.0, (tx, F + 2.5, 32.5), st, None, verts=8, coll=coll)
        sphere(f"{P}ch_dome{k}", 2.3, (tx, F + 2.5, 34.5), cop, None, segs=16, coll=coll).scale = (1.0, 1.0, 1.3)
        cylinder(f"{P}ch_lant{k}", 0.4, 2.2, (tx, F + 2.5, 38.2), cop, None, verts=8, coll=coll)
        cylinder(f"{P}ch_cdisc{k}", 1.0, 0.1, (tx, F - 0.05, 24.0), mat("#F2EEE2", rough=0.6), None,
                 rot=(D(90), 0, 0), verts=24, coll=coll)
        one_sided(decal(f"{P}ch_clock{k}", f"{P}clock.png", (1.8, 1.8), (tx, F - 0.12, 24.0), coll=coll,
                        rough=0.5))
        for j in range(3):
            box(f"{P}ch_tw{k}_{j}", (0.9, 0.1, 2.0), (tx, F - 0.04, 8.0 + j * 5.5), mat("#3A4A6A", rough=0.2),
                None, bevel=0, coll=coll)
    cylinder(f"{P}ch_rose_f", 2.0, 0.2, (xc, F + 0.0, 10.5), mat("#C8B898", rough=0.8), None, rot=(D(90), 0, 0),
             verts=24, coll=coll)
    cylinder(f"{P}ch_rose", 1.7, 0.2, (xc, F - 0.06, 10.5), mat("#5A6AA8", rough=0.2, emit="#8A9AD8",
                                                                emit_strength=0.25), None, rot=(D(90), 0, 0),
             verts=24, coll=coll)
    box(f"{P}ch_portal", (3.2, 0.3, 4.6), (xc, F - 0.1, 2.3), mat("#4A3420", rough=0.5), None, bevel=0.04,
        coll=coll)
    cylinder(f"{P}ch_arch", 1.6, 0.3, (xc, F - 0.1, 4.6), mat("#4A3420", rough=0.5), None, rot=(D(90), 0, 0),
             verts=20, coll=coll)
    box(f"{P}ch_steps", (6.0, 1.2, 0.3), (xc, F - 0.6, 0.15), mat("#B0A898", rough=0.85), None, bevel=0.02,
        coll=coll)


def west_tower(coll):
    """The tall house closing the street at the west end (fronts the street towards +X)."""
    x = -62.0
    box(f"{P}wt_body", (6.0, 18.0, 16.0), (x, 0.0, 8.0), plaster("#E8D4A8"), None, bevel=0, coll=coll)
    for k, y in enumerate((-4.0, 4.0)):
        decal(f"{P}wt_fac{k}", f"{P}fac{(k + 2) % 5}.png", (8.0, 9.6), (x + 3.02, y, GF_H + 4.8),
              rot=(0, 0, D(90)), coll=coll, rough=0.85)
    box(f"{P}wt_tower", (5.0, 5.0, 8.0), (x, 0.0, 20.0), plaster("#E8D4A8"), None, bevel=0.04, coll=coll)
    cone(f"{P}wt_spire", 3.9, 6.0, (x, 0.0, 27.0), mat("#6A6E78", rough=0.7), None, rot=(0, 0, D(45)), verts=4,
         coll=coll)
    one_sided(decal(f"{P}wt_clock", f"{P}clock.png", (2.2, 2.2), (x + 2.53, 0.0, 20.5), rot=(0, 0, D(90)),
                    coll=coll, rough=0.5))
    box(f"{P}wt_arch", (0.3, 4.4, 4.2), (x + 3.0, 0.0, 2.1), mat("#5A4430", rough=0.6), None, bevel=0.03, coll=coll)


def tram(name, loc, coll):
    """1919 Zurich tram (blue and cream, no logo): body, window band, roof with the trolley pole, wheels."""
    r = PR.root_of(name, loc, 0.0, coll=coll)
    blue = mat("#2E5A9A", rough=0.4, noise=0.04)
    cream = mat("#F0E8D2", rough=0.45)
    box(f"{name}_low", (10.0, 2.3, 1.3), (0, 0, 0.95), blue, r, bevel=0.08, coll=coll)
    box(f"{name}_band", (10.0, 2.32, 1.1), (0, 0, 2.15), cream, r, bevel=0.06, coll=coll)
    box(f"{name}_win", (9.0, 2.36, 0.8), (0, 0, 2.18), mat("#4A6A8A", rough=0.15, spec=0.8), r, bevel=0.02,
        coll=coll)
    box(f"{name}_roof", (10.4, 2.2, 0.3), (0, 0, 2.85), mat("#3A3E44", rough=0.6), r, bevel=0.08, coll=coll)
    box(f"{name}_skirt", (9.4, 2.2, 0.4), (0, 0, 0.3), mat("#2A2A2E", rough=0.6), r, bevel=0.03, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_end{sx}", (0.3, 2.0, 1.8), (sx * 5.1, 0, 1.6), cream, r, bevel=0.1, coll=coll)
        sphere(f"{name}_head{sx}", 0.14, (sx * 5.28, 0, 1.2), mat("#FFF4D8", emit="#FFE8B0", emit_strength=0.4), r,
               segs=10, coll=coll)
    PR.tube(f"{name}_pole", (2.0, 0, 3.0), (-2.6, 0, 5.4), 0.04, mat("#2A2A2E", metal=0.5), r, coll, verts=6)
    _blk("zurich", name, loc[0], loc[1], 5.4)
    return r


def quay_lake(coll):
    """The quay at the east end of the street (stone edge, railing, a bench, a lamp), the lake (water tiles near,
    plain water far) and a white paddle steamer."""
    x0 = QUAY_X
    box(f"{P}q_pave", (6.0, 120.0, 0.05), (x0 + 1.0, 0.0, 0.0), mat("#B8B2A6", rough=0.9, noise=0.1,
                                                                    pattern="tiles", pscale=0.6), None, bevel=0,
        coll=coll)
    box(f"{P}q_edge", (0.6, 120.0, 1.2), (x0 + 4.0, 0.0, -0.5), stone("#A8A090"), None, bevel=0.03, coll=coll)
    rail = Geo()
    for k in range(-30, 31):
        rail.prism(x0 + 3.9, k * 2.0, 0.0, 0.05, 1.0, n=6)
    rail.box(x0 + 3.9, 0.0, 1.02, 0.08, 120.0, 0.06)
    rail.box(x0 + 3.9, 0.0, 0.55, 0.05, 120.0, 0.04)
    rail.obj(f"{P}q_rail", mat("#2E3A34", rough=0.45, metal=0.5), coll)
    box(f"{P}lake", (2600.0, 2600.0, 0.2), (x0 + 1304.5, 0.0, -0.5), mat("#3E7AA8", rough=0.15, spec=0.7, noise=0.06),
        None, bevel=0, coll=coll)
    for i in range(3):
        for j in range(4):
            decal(f"{P}lake_t{i}_{j}", f"{P}lake.png", (30.0, 30.0), (x0 + 19.6 + i * 30.0, -45.0 + j * 30.0, -0.38),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.15)
    st = PR.root_of(f"{P}steamer", (x0 + 70.0, 30.0, -0.4), D(80), coll=coll)
    wh = mat("#F2EEE4", rough=0.5)
    box(f"{P}steamer_hull", (24.0, 5.0, 2.2), (0, 0, 0.8), wh, st, bevel=0.3, coll=coll)
    box(f"{P}steamer_house", (14.0, 3.8, 2.0), (0, 0, 2.9), wh, st, bevel=0.1, coll=coll)
    box(f"{P}steamer_roof", (16.0, 4.6, 0.15), (0, 0, 4.0), mat("#8A5A34", rough=0.6), st, bevel=0.03, coll=coll)
    cylinder(f"{P}steamer_fun", 0.6, 3.4, (1.0, 0, 5.6), mat("#E8D8B0", rough=0.5), st, verts=12, coll=coll)
    cylinder(f"{P}steamer_wheel", 1.5, 0.5, (0, 2.7, 1.3), wh, st, rot=(D(90), 0, 0), verts=16, coll=coll)


def far_land(coll):
    """Green hills on the far shore of the lake and the snowy Alps behind them (merged meshes, bluer with
    distance), seen at the east end of the street."""
    r = random.Random(17)
    hills = Geo()
    for k in range(16):
        y = -700 + k * 95 + r.uniform(-20, 20)
        x = 900 + r.uniform(-40, 80)
        hills.blob(x, y, 0.0, r.uniform(140, 220), r.uniform(80, 140), r.uniform(50, 110), nu=10, nv=6, rnd=r)
    hills.obj(f"{P}hills", mat("#5E8A5E", rough=0.95, noise=0.15), coll)
    rock, snow = Geo(), Geo()
    for k in range(13):
        y = -900 + k * 150 + r.uniform(-40, 40)
        x = 1700 + r.uniform(-120, 200)
        h = r.uniform(420, 760)
        rad = r.uniform(260, 380)
        a0 = r.uniform(0, 1)
        rock.cone(x, y, -10.0, rad, h, n=7, a0=a0)
        f = 0.42
        snow.cone(x, y, h * (1 - f) - 10.0 + 2.0, rad * f * 1.04, h * f + 1.0, n=7, a0=a0)
    rock.obj(f"{P}alps", mat("#7890B4", rough=0.95, noise=0.1), coll)
    snow.obj(f"{P}alps_snow", mat("#EEF2F8", rough=0.8, noise=0.06), coll)


# =============================================================================== interiors (open south walls)
def room(pre, o, W, Dp, H, coll, floor, wall_png, wall_col, ceil="#E8DCC4", door_gap=None):
    """Floor, ceiling, back and side walls with wallpaper decals; door_gap = (y0, y1) leaves a doorway in the
    east wall (with a lintel)."""
    ox, oy, _ = o
    box(f"{pre}_floor", (W + 0.6, Dp + 0.6, 0.1), (ox, oy, -0.05), floor, None, bevel=0, coll=coll)
    box(f"{pre}_ceil", (W + 0.6, Dp + 0.6, 0.14), (ox, oy, H + 0.07), mat(ceil, rough=0.9), None, bevel=0,
        coll=coll)
    wm = plaster(wall_col)
    box(f"{pre}_back", (W + 0.6, 0.3, H), (ox, oy + Dp / 2 + 0.15, H / 2), wm, None, bevel=0, coll=coll)
    decal(f"{pre}_paper_b", wall_png, (W, H), (ox, oy + Dp / 2 - 0.015, H / 2), coll=coll, rough=0.85)
    box(f"{pre}_west", (0.3, Dp, H), (ox - W / 2 - 0.15, oy, H / 2), wm, None, bevel=0, coll=coll)
    decal(f"{pre}_paper_w", wall_png, (Dp, H), (ox - W / 2 + 0.015, oy, H / 2), rot=(0, 0, D(90)), coll=coll,
          rough=0.85)
    if door_gap:
        y0, y1 = door_gap
        segs = [(oy - Dp / 2, y0), (y1, oy + Dp / 2)]
        for k, (a, b) in enumerate(segs):
            box(f"{pre}_east{k}", (0.3, b - a, H), (ox + W / 2 + 0.15, (a + b) / 2, H / 2), wm, None, bevel=0,
                coll=coll)
            decal(f"{pre}_paper_e{k}", wall_png, (b - a, H), (ox + W / 2 - 0.015, (a + b) / 2, H / 2),
                  rot=(0, 0, D(-90)), coll=coll, rough=0.85)
        box(f"{pre}_lintel", (0.3, y1 - y0, H - 2.5), (ox + W / 2 + 0.15, (y0 + y1) / 2, 2.5 + (H - 2.5) / 2), wm,
            None, bevel=0, coll=coll)
        box(f"{pre}_corr", (3.0, 4.0, 3.0), (ox + W / 2 + 1.8, (y0 + y1) / 2, 1.5), plaster("#B8A888"), None,
            bevel=0, coll=coll)
    else:
        box(f"{pre}_east", (0.3, Dp, H), (ox + W / 2 + 0.15, oy, H / 2), wm, None, bevel=0, coll=coll)
        decal(f"{pre}_paper_e", wall_png, (Dp, H), (ox + W / 2 - 0.015, oy, H / 2), rot=(0, 0, D(-90)),
              coll=coll, rough=0.85)
    sk = mat("#5A3A26", rough=0.6)
    box(f"{pre}_skirt_b", (W, 0.04, 0.16), (ox, oy + Dp / 2 - 0.04, 0.08), sk, None, bevel=0, coll=coll)


def window_view(pre, x, y, z, w, h, png, coll, curtain="#8A3A3A"):
    """A window in a back wall with a painted view behind the panes, cross bars, sill and two curtains."""
    fm = mat("#F2EEE4", rough=0.5)
    box(f"{pre}_wf", (w + 0.24, 0.1, h + 0.24), (x, y - 0.03, z), fm, None, bevel=0.02, coll=coll)
    decal(f"{pre}_wview", png, (w, h), (x, y - 0.1, z), coll=coll, emit_strength=0.55, rough=0.3)
    box(f"{pre}_wbv", (0.06, 0.04, h), (x, y - 0.13, z), fm, None, bevel=0, coll=coll)
    box(f"{pre}_wbh", (w, 0.04, 0.06), (x, y - 0.13, z + h * 0.18), fm, None, bevel=0, coll=coll)
    box(f"{pre}_wsill", (w + 0.5, 0.26, 0.07), (x, y - 0.16, z - h / 2 - 0.12), fm, None, bevel=0.02, coll=coll)
    cm = mat(curtain, rough=0.85, noise=0.06)
    for sx in (-1, 1):
        box(f"{pre}_cur{sx}", (0.42, 0.12, h + 0.7), (x + sx * (w / 2 + 0.28), y - 0.2, z + 0.12), cm, None,
            bevel=0.05, coll=coll)
    box(f"{pre}_rod", (w + 1.6, 0.05, 0.05), (x, y - 0.22, z + h / 2 + 0.48), mat(BRASS, metal=0.8, rough=0.3),
        None, bevel=0, coll=coll)


def pendant(name, loc, coll, power=60, shade="#3E5A3A"):
    """Ceiling lamp: cord, shade, warm bulb + a small point light."""
    x, y, z = loc
    cylinder(f"{name}_cord", 0.015, 0.8, (x, y, z + 0.4), mat("#2A2A2A"), None, verts=6, coll=coll)
    frustum(f"{name}_shade", 0.32, 0.08, 0.26, (x, y, z), mat(shade, rough=0.4), None, verts=16, coll=coll)
    sphere(f"{name}_bulb", 0.07, (x, y, z - 0.12), mat("#FFF4D8", emit="#FFE2A8", emit_strength=2.0), None, segs=8,
           coll=coll)
    C.point(f"{name}_light", (x, y, z - 0.3), power, "#FFE2B8", radius=0.2)


def picture(name, png, loc, rot_z, size, coll):
    """A framed picture on a wall."""
    r = PR.root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_frame", (size[0] + 0.14, 0.05, size[1] + 0.14), (0, 0.0, 0), mat("#8A6A3A", metal=0.4, rough=0.4),
        r, bevel=0.02, coll=coll)
    one_sided(decal(f"{name}_img", png, size, (0, -0.03, 0), r, coll=coll, rough=0.5))
    return r


def study(coll):
    """Einstein's study in Berlin (LOC_study)."""
    ox, oy, _ = STUDY
    W, Dp, H = 14.0, 12.0, 4.2
    room(f"{P}st", STUDY, W, Dp, H, coll, wood("#7A5032", pscale=0.4), f"{P}wall_study.png", "#D8B880",
         door_gap=(DOOR_E[1] - 0.75, DOOR_E[1] + 0.75))
    by = oy + Dp / 2
    window_view(f"{P}st", ox - 3.4, by, 2.3, 1.7, 2.0, f"{P}view_berlin.png", coll, curtain="#7A3030")
    gs = book_geos()
    for k, (x, w) in enumerate(((ox - 0.9, 2.2), (ox + 1.4, 2.2), (ox + 4.4, 2.0))):     # back wall
        shelf_unit(f"{P}st_shelf{k}", (x, by - 0.25, 0.0), 0.0, w, 3.4, coll, gs, seed=k + 1)
    for k, y in enumerate((oy + 3.4, oy + 0.9)):                                          # west wall
        shelf_unit(f"{P}st_wshelf{k}", (ox - W / 2 + 0.25, y, 0.0), D(90), 2.2, 3.0, coll, gs, seed=k + 5)
    shelf_unit(f"{P}st_eshelf", (ox + W / 2 - 0.25, oy + 3.6, 0.0), D(-90), 2.2, 3.0, coll, gs, seed=9)
    book_flush(f"{P}st", gs, coll)
    # door leaf (open into the room) in the east doorway
    dl = PR.root_of(f"{P}st_doorleaf", (ox + W / 2 - 0.05, DOOR_E[1] - 0.72, 0.0), D(165), coll=coll)
    box(f"{P}st_doorleaf_b", (1.4, 0.07, 2.45), (0.7, 0, 1.23), mat("#6A4226", rough=0.45), dl, bevel=0.02, coll=coll)
    _blk("study", f"{P}st_doorleaf", ox + W / 2 - 0.7, DOOR_E[1] - 0.55, 0.75)
    sphere(f"{P}st_doorleaf_k", 0.045, (1.25, -0.06, 1.1), mat(BRASS, metal=0.9, rough=0.25), dl, segs=8, coll=coll)
    # the desk
    dx, dy, _ = DESK
    dk = PR.root_of(f"{P}st_desk", DESK, 0.0, coll=coll)
    dw = mat("#5A3420", rough=0.45, noise=0.06)
    box(f"{P}st_desk_top", (2.3, 1.1, 0.08), (0, 0, DESK_TOP - 0.04), dw, dk, bevel=0.02, coll=coll)
    box(f"{P}st_desk_felt", (1.6, 0.7, 0.01), (0, 0.05, DESK_TOP + 0.002), mat("#2E5A3E", rough=0.9), dk, bevel=0,
        coll=coll)
    for sx in (-1, 1):
        box(f"{P}st_desk_ped{sx}", (0.6, 1.0, DESK_TOP - 0.08), (sx * 0.8, 0, (DESK_TOP - 0.08) / 2), dw, dk,
            bevel=0.02, coll=coll)
        for j in range(3):
            box(f"{P}st_desk_dr{sx}{j}", (0.5, 0.03, 0.18), (sx * 0.8, -0.51, 0.18 + j * 0.24),
                mat("#6A4228", rough=0.4), dk, bevel=0.01, coll=coll)
    box(f"{P}st_desk_front", (1.0, 0.04, 0.6), (0, -0.48, 0.45), dw, dk, bevel=0.01, coll=coll)
    for k in range(4):                                                # papers with sketches, a book stack
        box(f"{P}st_paper{k}", (0.3, 0.4, 0.004), (-0.55 + k * 0.1, -0.15 + (k % 2) * 0.1, DESK_TOP + 0.01 + k * 0.004),
            mat("#F4F0E2", rough=0.7), dk, rot=(0, 0, D(-12 + 9 * k)), bevel=0, coll=coll)
    for k in range(3):
        box(f"{P}st_dbook{k}", (0.36 - k * 0.03, 0.26, 0.07), (0.75, 0.25, DESK_TOP + 0.04 + k * 0.075),
            mat(BOOK_COLS[k], rough=0.6), dk, rot=(0, 0, D(6 * k)), bevel=0.01, coll=coll)
    cylinder(f"{P}st_ink", 0.05, 0.07, (0.25, 0.3, DESK_TOP + 0.04), mat("#1A2A4A", rough=0.2), dk, verts=10,
             coll=coll)
    PR.tube(f"{P}st_quill", (0.25, 0.3, DESK_TOP + 0.08), (0.33, 0.38, DESK_TOP + 0.3), 0.008, mat("#F2EEE2"), dk,
            coll, verts=5)
    cylinder(f"{P}st_lampb", 0.1, 0.04, (-0.85, 0.32, DESK_TOP + 0.02), mat(BRASS, metal=0.8, rough=0.3), dk,
             verts=12, coll=coll)
    cylinder(f"{P}st_lamps", 0.015, 0.36, (-0.85, 0.32, DESK_TOP + 0.2), mat(BRASS, metal=0.8), dk, verts=6,
             coll=coll)
    box(f"{P}st_lamph", (0.42, 0.18, 0.1), (-0.85, 0.26, DESK_TOP + 0.4), mat("#2E7A4E", rough=0.2, spec=0.7), dk,
        rot=(D(-12), 0, 0), bevel=0.04, coll=coll)
    C.point(f"{P}st_lampl", (dx - 0.85, dy + 0.15, DESK_TOP + 0.3), 30, "#FFE2A8", radius=0.15)
    pipe_rack = PR.root_of(f"{P}st_pipes", (0.45, 0.35, DESK_TOP), 0.0, parent=dk, coll=coll)
    box(f"{P}st_pipes_b", (0.3, 0.1, 0.04), (0, 0, 0.02), dw, pipe_rack, bevel=0.01, coll=coll)
    chair(f"{P}st_chair", DESK_CHAIR, 0.0, coll, col="#4A2A1A", seat=SEAT_H)
    # prism table by the window, globe, armchair with the violin, easel with a small board
    px, py, _ = PRISM
    pt = PR.root_of(f"{P}st_prismt", PRISM, 0.0, coll=coll)
    cylinder(f"{P}st_prismt_top", 0.5, 0.05, (0, 0, 0.86), dw, pt, verts=20, coll=coll)
    cylinder(f"{P}st_prismt_leg", 0.06, 0.84, (0, 0, 0.42), dw, pt, verts=8, coll=coll)
    cylinder(f"{P}st_prism", 0.12, 0.2, (0.0, 0.05, 0.98), mat("#D8ECF8", rough=0.05, spec=1.0, alpha=0.75), pt,
             rot=(D(90), 0, D(20)), verts=3, coll=coll)
    one_sided(decal(f"{P}st_rainbow", f"{P}rainbow.png", (0.7, 0.42), (0.18, -0.12, 0.89), pt,
                    rot=(D(-90), 0, D(-15)), coll=coll, rough=0.4, emit_strength=0.25))
    _blk("study", f"{P}st_prismt", px, py, 0.55)
    gl = PR.root_of(f"{P}st_globe", (ox - 5.6, oy + 1.2, 0.0), 0.0, coll=coll)
    cylinder(f"{P}st_globe_st", 0.05, 0.9, (0, 0, 0.45), dw, gl, verts=8, coll=coll)
    cylinder(f"{P}st_globe_ft", 0.28, 0.04, (0, 0, 0.02), dw, gl, verts=12, coll=coll)
    sph = sphere(f"{P}st_globe_ball", 0.3, (0, 0, 1.18), mat("#4A8AB8", rough=0.4, noise=0.25), gl, segs=16,
                 coll=coll)
    sph.rotation_euler = (D(23), 0, 0)
    _blk("study", f"{P}st_globe", ox - 5.6, oy + 1.2, 0.4)
    ac = PR.root_of(f"{P}st_arm", (ox + 5.6, oy + 0.6, 0.0), D(-45), coll=coll)
    am = mat("#7A3A2E", rough=0.8, noise=0.08)
    box(f"{P}st_arm_seat", (0.9, 0.85, 0.45), (0, 0, 0.3), am, ac, bevel=0.1, coll=coll)
    box(f"{P}st_arm_back", (0.9, 0.25, 0.75), (0, 0.32, 0.85), am, ac, bevel=0.1, coll=coll)
    for sx in (-1, 1):
        box(f"{P}st_arm_side{sx}", (0.2, 0.85, 0.35), (sx * 0.45, 0, 0.62), am, ac, bevel=0.08, coll=coll)
    vio = PR.root_of(f"{P}st_violin", (0.0, -0.05, 0.56), 0.0, parent=ac, coll=coll)
    vm = mat("#A8522A", rough=0.3, spec=0.6)
    vb = sphere(f"{P}st_violin_b", 0.16, (0, 0, 0), vm, vio, segs=12, coll=coll)
    vb.scale = (1.0, 1.7, 0.3)
    box(f"{P}st_violin_n", (0.05, 0.36, 0.03), (0, 0.42, 0.02), mat("#2A1A10", rough=0.4), vio, bevel=0.01,
        coll=coll)
    vio.rotation_euler = (0, 0, D(30))
    _blk("study", f"{P}st_arm", ox + 5.6, oy + 0.6, 0.65)
    ez = PR.root_of(f"{P}st_easel", EASEL, D(-28), coll=coll)
    for sx in (-1, 1):
        PR.tube(f"{P}st_easel_l{sx}", (sx * 0.5, 0.0, 0.0), (sx * 0.3, 0.1, 2.1), 0.03, wood("#8A5A34"), ez, coll,
                verts=5)
    PR.tube(f"{P}st_easel_b", (0, 0.5, 0.0), (0, 0.15, 1.9), 0.03, wood("#8A5A34"), ez, coll, verts=5)
    box(f"{P}st_easel_bd", (1.5, 0.05, 1.1), (0, -0.02, 1.45), mat("#2E4A3A", rough=0.9), ez, rot=(D(-6), 0, 0),
        bevel=0.02, coll=coll)
    one_sided(decal(f"{P}st_easel_ch", f"{P}board_small.png", (1.4, 1.0), (0, -0.06, 1.45), ez, rot=(D(-6), 0, 0),
                    coll=coll, rough=0.9))
    _blk("study", f"{P}st_easel", EASEL[0], EASEL[1], 0.7)
    for k, (png, y) in enumerate(((f"{P}paint0.png", oy - 1.6), (f"{P}paint1.png", oy - 4.0))):
        picture(f"{P}st_pic{k}", png, (ox - W / 2 + 0.06, y, 2.2), D(90), (0.9, 0.7), coll)
    cyl = cylinder(f"{P}st_clockb", 0.36, 0.06, (ox + 3.0, by - 0.05, 3.75), mat("#5A3A20"), None,
                   rot=(D(90), 0, 0), verts=20, coll=coll)
    one_sided(decal(f"{P}st_clock", f"{P}clock.png", (0.6, 0.6), (ox + 3.0, by - 0.09, 3.75), coll=coll, rough=0.5))
    PR.rug(f"{P}st_rug", (ox + 1.0, oy + 0.6, 0.0), size=(4.4, 3.2), col="#8A2E2A", border="#D8B880", coll=coll)
    PR.plant_pot(f"{P}st_plant", (ox - 6.2, oy - 3.6, 0.0), s=1.1, coll=coll, seed=4)
    pendant(f"{P}st_pend", (ox + 0.5, oy + 1.0, 3.1), coll, power=60)
    C.area(f"{P}st_light", (ox, oy - 1.0, H - 0.3), (0, 0, 0), 380, "#FFE8C8", size=5.0)


def parlour(coll):
    """Mileva's parlour in Zurich (LOC_parlour)."""
    ox, oy, _ = PARLOUR
    W, Dp, H = 12.0, 10.0, 3.8
    room(f"{P}pa", PARLOUR, W, Dp, H, coll, wood("#8A5A34", pscale=0.35), f"{P}wall_parlour.png", "#9AB09A",
         ceil="#EDE4D0")
    by = oy + Dp / 2
    window_view(f"{P}pa", ox + 2.6, by, 2.1, 1.7, 2.0, f"{P}view_zurich.png", coll, curtain="#C8A050")
    tx, ty, _ = TABLE
    tb = PR.root_of(f"{P}pa_table", TABLE, 0.0, coll=coll)
    dw = mat("#5A3420", rough=0.45)
    cylinder(f"{P}pa_table_top", 0.78, 0.05, (0, 0, TABLE_TOP - 0.025), dw, tb, verts=28, coll=coll)
    frustum(f"{P}pa_cloth", 0.84, 0.8, 0.14, (0, 0, TABLE_TOP - 0.05), mat("#E6DECC", rough=0.8, noise=0.04), tb,
            verts=28, coll=coll)
    cylinder(f"{P}pa_table_leg", 0.08, TABLE_TOP - 0.05, (0, 0, (TABLE_TOP - 0.05) / 2), dw, tb, verts=10, coll=coll)
    cylinder(f"{P}pa_table_ft", 0.4, 0.05, (0, 0, 0.03), dw, tb, verts=16, coll=coll)
    cylinder(f"{P}pa_vase", 0.07, 0.24, (0.32, 0.3, TABLE_TOP + 0.13), mat("#3A6A9A", rough=0.2, spec=0.7), tb,
             verts=12, coll=coll)
    for j in range(5):
        sphere(f"{P}pa_fl{j}", 0.06, (0.32 + math.cos(j * 1.26) * 0.08, 0.3 + math.sin(j * 1.26) * 0.08,
                                      TABLE_TOP + 0.3), mat(("#E8C040", "#F2F0E8")[j % 2], rough=0.6), tb, segs=8,
               coll=coll)
    cylinder(f"{P}pa_cup", 0.05, 0.07, (-0.35, 0.25, TABLE_TOP + 0.035), mat("#F2EEE4", rough=0.3), tb, verts=10,
             coll=coll)
    chair(f"{P}pa_chairE", SEAT_E, D(12), coll, col="#5A3420", seat=SEAT_P)
    chair(f"{P}pa_chairM", SEAT_M, D(-12), coll, col="#5A3420", seat=SEAT_P)
    pi = PR.root_of(f"{P}pa_piano", (ox - 4.4, by - 0.45, 0.0), 0.0, coll=coll)
    pm = mat("#2A1A14", rough=0.2, spec=0.7)
    box(f"{P}pa_piano_b", (1.6, 0.6, 1.3), (0, 0, 0.65), pm, pi, bevel=0.03, coll=coll)
    box(f"{P}pa_piano_k", (1.4, 0.3, 0.06), (0, -0.4, 0.78), mat("#F2EEE2", rough=0.3), pi, bevel=0.01, coll=coll)
    box(f"{P}pa_piano_kb", (1.4, 0.3, 0.07), (0, -0.4, 0.73), pm, pi, bevel=0.01, coll=coll)
    for k in range(2):
        cylinder(f"{P}pa_candle{k}", 0.03, 0.18, (-0.5 + k * 1.0, 0.0, 1.4), mat("#F2EEE2"), pi, verts=8, coll=coll)
    picture(f"{P}pa_pic0", f"{P}paint0.png", (ox - 4.4, by - 0.06, 2.4), 0.0, (0.9, 0.7), coll)
    sb = PR.root_of(f"{P}pa_side", (ox + W / 2 - 0.4, oy + 2.0, 0.0), D(-90), coll=coll)
    box(f"{P}pa_side_b", (1.8, 0.5, 0.95), (0, 0, 0.475), mat("#6A4228", rough=0.45), sb, bevel=0.03, coll=coll)
    for k in range(3):
        cylinder(f"{P}pa_side_p{k}", 0.09, 0.03, (-0.5 + k * 0.5, 0, 0.99), mat("#F2EEE4"), sb, verts=12, coll=coll)
    picture(f"{P}pa_pic1", f"{P}paint1.png", (ox + W / 2 - 0.06, oy + 2.0, 2.2), D(-90), (0.9, 0.7), coll)
    so = PR.root_of(f"{P}pa_sofa", (ox - W / 2 + 0.5, oy + 0.4, 0.0), D(90), coll=coll)
    sm = mat("#8A3A4A", rough=0.85, noise=0.06)
    box(f"{P}pa_sofa_s", (2.2, 0.8, 0.45), (0, 0, 0.3), sm, so, bevel=0.08, coll=coll)
    box(f"{P}pa_sofa_b", (2.2, 0.25, 0.7), (0, 0.3, 0.75), sm, so, bevel=0.08, coll=coll)
    for sx in (-1, 1):
        box(f"{P}pa_sofa_a{sx}", (0.22, 0.8, 0.35), (sx * 1.1, 0, 0.6), sm, so, bevel=0.06, coll=coll)
    PR.plant_pot(f"{P}pa_plant", (ox + 4.9, by - 0.6, 0.0), s=1.2, coll=coll, seed=8)
    PR.rug(f"{P}pa_rug", (tx, ty - 0.2, 0.0), size=(3.6, 2.8), col="#3A4A7A", border="#C8A050", coll=coll)
    box(f"{P}pa_toys", (0.3, 0.3, 0.3), (ox + 4.0, oy - 1.0, 0.15), mat("#C8402A", rough=0.5), None, bevel=0.04,
        coll=coll)
    sphere(f"{P}pa_ball", 0.14, (ox + 4.5, oy - 1.4, 0.14), mat("#2E6AA8", rough=0.4), None, segs=12, coll=coll)
    cylinder(f"{P}pa_clockb", 0.3, 0.06, (ox - 1.2, by - 0.05, 2.9), mat("#5A3A20"), None, rot=(D(90), 0, 0),
             verts=20, coll=coll)
    one_sided(decal(f"{P}pa_clock", f"{P}clock.png", (0.5, 0.5), (ox - 1.2, by - 0.09, 2.9), coll=coll, rough=0.5))
    pendant(f"{P}pa_pend", (tx, ty, 2.9), coll, power=55, shade="#C8A050")
    C.area(f"{P}pa_light", (ox, oy - 0.5, H - 0.3), (0, 0, 0), 360, "#FFE8C8", size=4.5)
    _blk("parlour", f"{P}pa_plant", ox + 4.9, by - 0.6, 0.5)


def hall(coll):
    """The lecture hall (LOC_hall)."""
    ox, oy, _ = HALL
    W, Dp, H = 20.0, 18.0, 7.0
    room(f"{P}ha", HALL, W, Dp, H, coll, wood("#8A6040", pscale=0.4), f"{P}wall_study.png", "#C8B898",
         ceil="#E2DACA")
    by = oy + Dp / 2
    pan = wood("#6A4630", pscale=0.4)
    for k, (cx, sz) in enumerate(((ox, (W, 0.08, 1.4)),)):
        box(f"{P}ha_panel{k}", sz, (cx, by - 0.06, 0.7), pan, None, bevel=0, coll=coll)
    # the chalkboard
    box(f"{P}ha_bframe", (10.8, 0.14, 2.3), (ox, BOARD_Y + 0.08, PANEL_Z), wood("#4A2E1E"), None, bevel=0.03,
        coll=coll)
    box(f"{P}ha_board", (10.5, 0.06, 2.0), (ox, BOARD_Y + 0.02, PANEL_Z), mat("#2E4A3C", rough=0.95, noise=0.06),
        None, bevel=0, coll=coll)
    for nm, x in PANELS.items():
        one_sided(decal(f"{P}ha_chalk_{nm}", f"{P}board_{nm}.png", (3.0, 1.5), (x, BOARD_Y - 0.02, PANEL_Z),
                        coll=coll, rough=0.9))
    box(f"{P}ha_tray", (10.4, 0.2, 0.05), (ox, BOARD_Y - 0.06, PANEL_Z - 1.18), wood("#4A2E1E"), None, bevel=0.01,
        coll=coll)
    for k in range(3):
        box(f"{P}ha_chalkp{k}", (0.1, 0.025, 0.025), (ox - 2.0 + k * 1.3, BOARD_Y - 0.08, PANEL_Z - 1.14),
            mat("#F2EEE4", rough=0.8), None, rot=(0, 0, D(10 * k)), bevel=0, coll=coll)
    box(f"{P}ha_sponge", (0.2, 0.08, 0.06), (ox + 2.6, BOARD_Y - 0.08, PANEL_Z - 1.12), mat("#C8A050", rough=0.9),
        None, bevel=0.01, coll=coll)
    one_sided(decal(f"{P}ha_hall_sign", f"{P}sign_hall.png", (2.4, 0.45), (ox - 7.4, by - 0.03, 3.4), coll=coll,
                    rough=0.6))
    box(f"{P}ha_door", (1.6, 0.1, 2.6), (ox - 7.4, by - 0.06, 1.3), mat("#5A3A24", rough=0.45), None, bevel=0.03,
        coll=coll)
    picture(f"{P}ha_poster", f"{P}poster.png", (ox + 7.6, by - 0.05, 2.4), 0.0, (1.0, 1.4), coll)
    cylinder(f"{P}ha_clockb", 0.42, 0.06, (ox, by - 0.05, 4.8), mat("#5A3A20"), None, rot=(D(90), 0, 0), verts=20,
             coll=coll)
    one_sided(decal(f"{P}ha_clock", f"{P}clock.png", (0.72, 0.72), (ox, by - 0.09, 4.8), coll=coll, rough=0.5))
    # lecture bench with the name plate
    bx, bby, _ = BENCH
    bw = wood("#6A4226", pscale=0.4)
    box(f"{P}ha_bench", (4.4, 0.9, BENCH_H), (bx, bby, BENCH_H / 2), bw, None, bevel=0.03, coll=coll)
    box(f"{P}ha_bench_top", (4.6, 1.0, 0.06), (bx, bby, BENCH_H + 0.03), mat("#3A2618", rough=0.4), None,
        bevel=0.01, coll=coll)
    one_sided(decal(f"{P}ha_nameplate", f"{P}nameplate.png", (1.3, 0.276), (bx, bby - 0.47, 0.72), coll=coll,
                    rough=0.5))
    for k in range(3):
        box(f"{P}ha_bbook{k}", (0.32, 0.24, 0.06), (bx - 1.6, bby + 0.1, BENCH_H + 0.09 + k * 0.065),
            mat(BOOK_COLS[k + 2], rough=0.6), None, rot=(0, 0, D(8 * k)), bevel=0.01, coll=coll)
    cylinder(f"{P}ha_glass", 0.05, 0.14, (bx - 1.0, bby + 0.2, BENCH_H + 0.13), mat("#CFE4F4", rough=0.05,
                                                                                    alpha=0.5), None, verts=10,
             coll=coll)
    # light experiment table: lamp housing (west), metal plate (east); light_beam() turns the beam on per shot
    ax, ay, _ = APP
    box(f"{P}ha_app", (1.8, 0.8, APP_H), (ax, ay, APP_H / 2), bw, None, bevel=0.03, coll=coll)
    lm = mat("#3A3E44", rough=0.4, metal=0.6)
    box(f"{P}ha_lamp", (0.36, 0.3, 0.34), (ax - 0.62, ay, APP_H + 0.2), lm, None, bevel=0.04, coll=coll)
    cylinder(f"{P}ha_lamp_lens", 0.09, 0.08, (ax - 0.4, ay, APP_H + 0.22), mat("#FFF4D8", emit="#FFE8B0",
                                                                               emit_strength=0.6), None,
             rot=(0, D(90), 0), verts=12, coll=coll)
    cylinder(f"{P}ha_lamp_chim", 0.05, 0.2, (ax - 0.62, ay, APP_H + 0.47), lm, None, verts=8, coll=coll)
    box(f"{P}ha_plate", (0.04, 0.42, 0.42), (ax + 0.62, ay, APP_H + 0.24), mat("#C8CCD4", metal=0.9, rough=0.25),
        None, bevel=0.01, coll=coll)
    box(f"{P}ha_plate_st", (0.2, 0.2, 0.06), (ax + 0.62, ay, APP_H + 0.03), lm, None, bevel=0.01, coll=coll)
    for k in range(2):
        PR.tube(f"{P}ha_wire{k}", (ax + 0.62, ay - 0.1 + k * 0.2, APP_H + 0.05), (ax + 0.2, ay + 0.3, APP_H + 0.01),
                0.01, mat(("#C8302A", "#2A2A2E")[k]), None, coll, verts=4)
    box(f"{P}ha_meter", (0.3, 0.16, 0.24), (ax + 0.25, ay + 0.25, APP_H + 0.12), mat("#2A2A2E", rough=0.4), None,
        bevel=0.02, coll=coll)
    box(f"{P}ha_meter_f", (0.22, 0.01, 0.14), (ax + 0.25, ay + 0.165, APP_H + 0.14), mat("#F2EEE2"), None, bevel=0,
        coll=coll)
    _blk("hall", f"{P}ha_app", ax, ay, 1.0)
    # side tiers (a U open to the south): three steps, desks
    tm = wood("#7A5034", pscale=0.4)
    for side, (x_in, sgn) in enumerate(((ox - 5.0, -1), (ox + 5.0, 1))):
        for k in range(3):
            x0 = x_in + sgn * k * 1.5
            xc = x0 + sgn * 0.75
            h = 0.45 * (k + 1)
            box(f"{P}ha_tier{side}{k}", (1.5, TIER_L, h), (xc, TIER_Y, h / 2), tm, None, bevel=0.01, coll=coll)
    for side, wx in enumerate((ox - W / 2 + 0.02, ox + W / 2 - 0.02)):
        for k in range(3):
            box(f"{P}ha_hwin{side}{k}", (0.08, 2.0, 2.2), (wx, oy - 3.0 + k * 3.6, 4.9),
                mat("#CFE2F2", rough=0.2, emit="#DCEAF8", emit_strength=0.5), None, bevel=0, coll=coll)
    for k, (x, y) in enumerate(((ox - 4.0, oy + 3.0), (ox + 4.0, oy + 3.0), (ox, oy - 1.0))):
        pendant(f"{P}ha_pend{k}", (x, y, 5.2), coll, power=70, shade="#3E5A3A")
    C.area(f"{P}ha_light", (ox, oy + 1.0, H - 0.4), (0, 0, 0), 900, "#FFE8C8", size=8.0)
    cab = PR.root_of(f"{P}ha_cab", (ox + W / 2 - 0.45, oy + 6.6, 0.0), D(-90), coll=coll)
    box(f"{P}ha_cab_b", (2.0, 0.6, 2.2), (0, 0, 1.1), mat("#5A3A24", rough=0.45), cab, bevel=0.03, coll=coll)
    for k in range(4):
        cylinder(f"{P}ha_jar{k}", 0.1, 0.3, (-0.7 + k * 0.45, -0.32, 1.4), mat("#9ACCB8", rough=0.1, alpha=0.6), cab,
                 verts=10, coll=coll)


# =============================================================================== the ship
def ship(coll):
    """The 1922 liner steaming north (LOC_ship) on the open sea; a snowy volcano far ahead."""
    box(f"{P}sea", (4000.0, 4000.0, 0.2), (SX, 0.0, -0.1), mat("#1E6496", rough=0.12, spec=0.7, noise=0.08), None,
        bevel=0, coll=coll)
    for i in range(4):
        for j in range(5):
            decal(f"{P}sea_t{i}_{j}", f"{P}sea.png", (30.0, 30.0), (SX - 45.0 + i * 30.0, -60.0 + j * 30.0, 0.02),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.12)
    hull_m = mat("#22242A", rough=0.4)
    box(f"{P}hull", (16.0, 84.0, 8.1), (SX, 0.0, 0.85), hull_m, None, bevel=0.2, coll=coll)
    bow = Geo()                                                       # pointed bow (north), rounded stern
    bow.v += [(SX - 8, 42, -3.2), (SX + 8, 42, -3.2), (SX, 58, -3.2), (SX - 8, 42, 5.4), (SX + 8, 42, 5.4),
              (SX, 60, 5.6)]
    bow.f += [(0, 2, 5, 3), (2, 1, 4, 5), (3, 5, 4), (0, 1, 2)]
    bow.obj(f"{P}bow", hull_m, coll)
    st = cylinder(f"{P}stern", 8.0, 8.2, (SX, -42.0, 0.9), hull_m, None, verts=24, coll=coll)
    st.scale = (1.0, 0.7, 1.0)
    for side, sx in enumerate((-1, 1)):
        for k in range(5):
            decal(f"{P}hull_t{side}_{k}", f"{P}hull.png", (16.0, 6.0), (SX + sx * 8.02, -32.0 + k * 16.0, 2.0),
                  rot=(0, 0, D(90 * sx)), coll=coll, rough=0.4)
    dm = mat("#C89A62", rough=0.6, noise=0.06, pattern="planks", pscale=0.35)
    box(f"{P}deck", (15.8, 94.0, 0.1), (SX, 5.0, DECK_Z - 0.05), dm, None, bevel=0, coll=coll)
    for k in range(9):
        decal(f"{P}deck_t{k}", f"{P}deck.png", (3.0, 6.0), (PROM_X + 0.1, -24.0 + k * 6.0, DECK_Z + 0.012),
              rot=(D(-90), 0, 0), coll=coll, rough=0.6)
    # railings on both sides (posts merged, three rails) + white bulwark at bow and stern
    rail = Geo()
    for side, x in enumerate((SX - 7.65, RAIL_X)):
        for k in range(-20, 21):
            rail.prism(x, k * 2.0, DECK_Z, 0.04, 1.1, n=6)
        for z in (DECK_Z + 1.12, DECK_Z + 0.75, DECK_Z + 0.4):
            rail.box(x, 0.0, z, 0.06, 80.0, 0.05)
    rail.obj(f"{P}rails", mat("#F2F0EA", rough=0.45), coll)
    wm = mat("#F2F0EA", rough=0.5, noise=0.03)
    box(f"{P}bulw_bow", (14.0, 0.3, 1.2), (SX, 42.0, DECK_Z + 0.6), wm, None, bevel=0.03, coll=coll)
    box(f"{P}bulw_stern", (14.0, 0.3, 1.2), (SX, -40.5, DECK_Z + 0.6), wm, None, bevel=0.03, coll=coll)
    # deckhouses
    box(f"{P}house1", (10.0, 44.0, 3.0), (SX, 0.0, DECK_Z + 1.5), wm, None, bevel=0.05, coll=coll)
    for side, sx in enumerate((-1, 1)):
        for k in range(5):
            decal(f"{P}house1_t{side}_{k}", f"{P}deckhouse.png", (8.0, 3.0), (SX + sx * 5.02, -16.0 + k * 8.0,
                                                                             DECK_Z + 1.5),
                  rot=(0, 0, D(90 * sx)), coll=coll, rough=0.5)
    box(f"{P}deck2", (15.0, 46.0, 0.16), (SX, 0.0, DECK_Z + 3.08), mat("#E8E4DA", rough=0.6), None, bevel=0.02,
        coll=coll)
    rail2 = Geo()
    for x in (SX - 7.4, SX + 7.4):
        for k in range(-11, 12):
            rail2.prism(x, k * 2.0, DECK_Z + 3.16, 0.035, 0.95, n=6)
        rail2.box(x, 0.0, DECK_Z + 4.12, 0.05, 46.0, 0.05)
    rail2.obj(f"{P}rails2", mat("#F2F0EA", rough=0.45), coll)
    box(f"{P}house2", (7.0, 28.0, 2.6), (SX, -2.0, DECK_Z + 4.46), wm, None, bevel=0.05, coll=coll)
    win = Geo()
    for sx in (-1, 1):
        for k in range(12):
            win.box(SX + sx * 3.52, -14.0 + k * 2.2, DECK_Z + 4.6, 0.04, 1.2, 0.8)
    win.obj(f"{P}house2_win", mat("#4A7AAE", rough=0.15, spec=0.8), coll)
    box(f"{P}bridge", (12.0, 4.0, 3.0), (SX, 20.0, DECK_Z + 4.66), wm, None, bevel=0.05, coll=coll)
    box(f"{P}bridge_win", (11.0, 0.1, 0.9), (SX, 22.02, DECK_Z + 5.4), mat("#4A7AAE", rough=0.15, spec=0.8), None,
        bevel=0, coll=coll)
    box(f"{P}bridge_roof", (13.0, 4.6, 0.2), (SX, 20.0, DECK_Z + 6.25), mat("#E8E4DA"), None, bevel=0.03, coll=coll)
    # funnels (cream, black tops), slightly raked
    fm = mat("#E8D8B0", rough=0.45, noise=0.04)
    for k, y in enumerate((-8.0, 6.0)):
        fn = cylinder(f"{P}funnel{k}", 1.9, 9.0, (SX, y, DECK_Z + 10.2), fm, None, rot=(D(-6), 0, 0), verts=20,
                      coll=coll)
        fn.scale = (0.85, 1.25, 1.0)
        tp = cylinder(f"{P}funnel{k}_top", 1.94, 1.6, (SX, y - 0.42, DECK_Z + 14.0), mat("#22242A", rough=0.5), None,
                      rot=(D(-6), 0, 0), verts=20, coll=coll)
        tp.scale = (0.85, 1.25, 1.0)
    # masts and rigging (no flags)
    mm = mat("#C8A070", rough=0.5)
    rig = mat("#3A3A3E", rough=0.6)
    for k, y in enumerate((36.0, -36.0)):
        cylinder(f"{P}mast{k}", 0.22, 22.0, (SX, y, DECK_Z + 11.0), mm, None, verts=10, coll=coll)
        box(f"{P}mast{k}_yard", (6.0, 0.16, 0.16), (SX, y, DECK_Z + 16.0), mm, None, bevel=0, coll=coll)
        for j, end in enumerate(((SX - 7.5, y + (6 if y > 0 else -6) * 0.5, DECK_Z + 0.8),
                                 (SX + 7.5, y + (6 if y > 0 else -6) * 0.5, DECK_Z + 0.8),
                                 (SX, (55.0 if y > 0 else -46.0), DECK_Z + 0.9))):
            PR.tube(f"{P}mast{k}_stay{j}", (SX, y, DECK_Z + 21.5), end, 0.03, rig, None, coll, verts=4)
    PR.tube(f"{P}antenna", (SX, 36.0, DECK_Z + 21.0), (SX, -36.0, DECK_Z + 21.0), 0.025, rig, None, coll, verts=4)
    # lifeboats on davits (upper deck edges)
    for side, sx in enumerate((-1, 1)):
        for k, y in enumerate((-14.0, -6.0, 10.0, 16.0)):
            nm = f"{P}boat{side}{k}"
            bx = SX + sx * 6.6
            b = box(f"{nm}", (1.8, 6.0, 1.0), (bx, y, DECK_Z + 4.9), mat("#F2F0EA", rough=0.45), None, bevel=0.35,
                    coll=coll)
            box(f"{nm}_cover", (1.6, 5.4, 0.12), (bx, y, DECK_Z + 5.45), mat("#C8B898", rough=0.8), None, bevel=0.04,
                coll=coll)
            for j in (-1, 1):
                PR.tube(f"{nm}_dav{j}", (SX + sx * 7.2, y + j * 2.6, DECK_Z + 3.2), (bx, y + j * 2.6, DECK_Z + 6.4),
                        0.06, mat("#E8E4DA"), None, coll, verts=6)
    # lifebelts on the east railing and the deckhouse wall
    red, white = mat("#D8302A", rough=0.5), mat("#F2F0EA", rough=0.5)
    for k, (x, y, z, rz) in enumerate(((RAIL_X - 0.05, -13.0, DECK_Z + 0.75, D(90)),
                                       (RAIL_X - 0.05, 9.0, DECK_Z + 0.75, D(90)),
                                       (SX + 5.08, -4.6, DECK_Z + 1.7, D(90)),
                                       (RAIL_X - 0.05, 20.0, DECK_Z + 0.75, D(90)))):
        lifebelt(f"{P}belt{k}", (x, y, z), rz, coll, red, white)
    # deck chairs along the deckhouse wall (facing east), ventilators, bollards, rope coil
    for k, y in enumerate((-10.0, -7.6, 6.0, 8.4, 13.5)):
        deck_chair(f"{P}dchair{k}", (SX + 5.75, y, DECK_Z), D(90), coll)
        _blk("ship", f"{P}dchair{k}", SX + 5.75, y, 0.8)
    vm = mat("#E8E4DA", rough=0.45)
    vi = mat("#C8302A", rough=0.5)
    for k, (x, y) in enumerate(((SX - 4.0, 26.0), (SX + 4.0, 27.0), (SX - 4.0, -26.0), (SX + 4.0, -27.0))):
        cylinder(f"{P}vent{k}", 0.35, 2.4, (x, y, DECK_Z + 1.2), vm, None, verts=12, coll=coll)
        sp = sphere(f"{P}vent{k}_cowl", 0.6, (x, y - 0.2, DECK_Z + 2.6), vm, None, segs=12, coll=coll)
        sp.scale = (1.0, 0.8, 0.9)
        cylinder(f"{P}vent{k}_in", 0.42, 0.1, (x, y - 0.62, DECK_Z + 2.6), vi, None, rot=(D(90), 0, 0), verts=12,
                 coll=coll)
        _blk("ship", f"{P}vent{k}", x, y, 0.7)
    for k, y in enumerate((30.0, -30.0)):
        cylinder(f"{P}bollard{k}", 0.25, 0.6, (RAIL_X - 0.6, y, DECK_Z + 0.3), mat("#22242A"), None, verts=10,
                 coll=coll)
    rc = Geo()
    ring_geo(rc, 0.4, 0.08, nu=16, nv=6)
    ob = rc.obj(f"{P}rope", mat("#C8B080", rough=0.9), coll)
    ob.location = (RAIL_X - 0.8, 24.0, DECK_Z + 0.09)
    ob.rotation_euler = (D(90), 0, 0)
    # wake and bow wave, smoke, the volcano, gulls
    foam = Geo()
    rr = random.Random(23)
    for k in range(40):
        t = k / 39
        for sx in (-1, 1):
            foam.blob(SX + sx * (8.0 + t * 26.0) + rr.uniform(-1.5, 1.5), -48.0 - t * 170.0 + rr.uniform(-4, 4), 0.05,
                      rr.uniform(1.6, 3.6) * (1 + t), rr.uniform(2.0, 4.0), 0.15, nu=7, nv=3, rnd=rr)
    for k in range(10):
        for sx in (-1, 1):
            foam.blob(SX + sx * (7.0 + k * 1.2), 52.0 - k * 6.0, 0.08, 1.4, 3.0, 0.22, nu=7, nv=3, rnd=rr)
    for k in range(18):
        foam.blob(SX + rr.uniform(-6, 6), -50.0 - k * 9.0, 0.05, rr.uniform(2, 4), rr.uniform(3, 5), 0.12, nu=7, nv=3,
                  rnd=rr)
    foam.obj(f"{P}foam", mat("#EEF4F8", rough=0.7, noise=0.1), coll, shadow=False)
    vg, sg = Geo(), Geo()
    vx, vy, _ = VOLCANO
    vg.prism(vx, vy, -20.0, 1700.0, 560.0, n=24, r_top=260.0)
    vg.prism(vx, vy, 540.0, 260.0, 260.0, n=24, r_top=140.0)
    sg.prism(vx, vy, 548.0, 300.0 * 1.02, 120.0, n=24, r_top=205.0)
    sg.prism(vx, vy, 666.0, 210.0, 136.0, n=24, r_top=142.0)
    vg.obj(f"{P}volcano", mat("#6E84AC", rough=0.95, noise=0.1), coll)
    sg.obj(f"{P}volcano_snow", mat("#EEF2F8", rough=0.8, noise=0.06), coll)
    isl = Geo()
    for k in range(7):
        isl.blob(-200.0 + k * 140.0 + rr.uniform(-30, 30), 1500.0 + rr.uniform(-100, 200), 0.0, rr.uniform(80, 160),
                 rr.uniform(50, 90), rr.uniform(30, 70), nu=9, nv=5, rnd=rr)
    isl.obj(f"{P}islands", mat("#5E7A8A", rough=0.95, noise=0.1), coll)
    K.clouds(coll, center=(SX, 300.0), seed=11, n=22, rmin=300, rmax=700, zmin=100, zmax=180)
    PR.bird_flock(f"{P}gulls", (SX + 20.0, 20.0, 24.0), coll, n=5, seed=5, f_end=600)


def lifebelt(name, loc, rot_z, coll, red, white):
    """Red and white lifebelt (two merged meshes: four red and four white segments)."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    gr, gw = Geo(), Geo()
    for k in range(8):
        ring_geo(gr if k % 2 == 0 else gw, 0.34, 0.09, nu=24, nv=8, seg=(k * 3, k * 3 + 3))
    for g, m, nm in ((gr, red, "r"), (gw, white, "w")):
        ob = g.obj(f"{name}_{nm}", m, coll)
        ob.parent = root
    return root


def deck_chair(name, loc, rot_z, coll):
    """Wooden steamer chair (reclined back, leg rest), sitter facing -Y before rotation."""
    r = PR.root_of(name, loc, rot_z, coll=coll)
    w = wood("#A87A4A", pscale=0.3)
    box(f"{name}_seat", (0.6, 0.7, 0.06), (0, 0, 0.42), w, r, bevel=0.02, coll=coll)
    box(f"{name}_back", (0.6, 0.06, 0.85), (0, 0.42, 0.78), w, r, rot=(D(-30), 0, 0), bevel=0.02, coll=coll)
    box(f"{name}_rest", (0.6, 0.7, 0.05), (0, -0.62, 0.32), w, r, rot=(D(14), 0, 0), bevel=0.02, coll=coll)
    box(f"{name}_rug", (0.62, 0.5, 0.06), (0, -0.2, 0.47), mat("#3E5A8A", rough=0.9), r, bevel=0.03, coll=coll)
    return r


# =============================================================================== shot props
def medal_disc(name, parent=None, coll=None, s=1.0):
    """The golden prize medal (generic profile, no real design): a gold disc facing -Y, the medal picture on the
    front, a rim. Root at the centre."""
    root = empty(name, (0, 0, 0), parent, coll)
    gold = mat("#E2B23A", metal=0.9, rough=0.25)
    cylinder(f"{name}_disc", 0.4 * s, 0.06 * s, (0, 0.0, 0), gold, root, rot=(D(90), 0, 0), verts=32, coll=coll)
    one_sided(decal(f"{name}_face", f"{P}medal.png", (0.8 * s, 0.8 * s), (0, -0.035 * s, 0), root, coll=coll,
                    rough=0.3))
    return root


def nobel_medal(name, loc, rot_z=0.0, coll=None, s=1.0):
    """The medal on a little dark pedestal with the plaque 'NOBELPREIS' (one-sided), for the bench. Returns
    (root, medal pivot)."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_ped", (1.36 * s, 0.5 * s, 0.5 * s), (0, 0, 0.25 * s), mat("#3A2418", rough=0.35, spec=0.6), root,
        bevel=0.03, coll=coll)
    one_sided(decal(f"{name}_plaque", f"{P}plaque_nobel.png", (1.2 * s, 0.36 * s), (0, -0.26 * s, 0.25 * s), root,
                    coll=coll, rough=0.4))
    box(f"{name}_stand", (0.12 * s, 0.12 * s, 0.3 * s), (0, 0.05 * s, 0.62 * s), mat("#3A2418", rough=0.35), root,
        bevel=0.01, coll=coll)
    piv = empty(f"{name}_piv", (0, 0, 1.05 * s), root, coll)
    medal_disc(f"{name}_medal", piv, coll, s)
    return root, piv


def thought_bubble(name, loc, f0, coll=None, s=1.0, hold=None):
    """Thought bubble with the medal and NOBELPREIS (faces the camera via aim_all): three little puffs rise
    first, then the bubble pops in (small bounce). Returns the root."""
    root = empty(name, loc, None, coll)
    FX.FACING.append(root)
    piv = empty(f"{name}_piv", (0, 0, 0), root, coll)
    one_sided(decal(f"{name}_img", f"{P}bubble_medal.png", (2.0 * s, 1.6 * s), (0, 0, 0), piv, coll=coll,
                    rough=0.6, emit_strength=0.15))
    for o in (piv,):
        key(o, 0, scale=(0.01, 0.01, 0.01))
        key(o, f0, scale=(0.01, 0.01, 0.01))
        key(o, f0 + 4, scale=(1.15, 1.15, 1.15))
        key(o, f0 + 8, scale=(1.0, 1.0, 1.0))
        if hold:
            key(o, f0 + hold, scale=(1.02, 1.02, 1.02))
            key(o, f0 + hold + 5, scale=(0.01, 0.01, 0.01))
    return root


def paper(name, png, size=(0.3, 0.4), coll=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """A sheet of paper (thin cream block) with a one-sided picture on top (+Z): letters, notes, telegrams."""
    root = empty(name, loc, parent, coll)
    root.rotation_euler = rot
    box(f"{name}_sheet", (size[0], size[1], 0.006), (0, 0, 0), mat("#F4EEDC", rough=0.7), root, bevel=0, coll=coll)
    one_sided(decal(f"{name}_img", png, size, (0, 0, 0.0045), root, rot=(D(90), 0, 0), coll=coll, rough=0.6))
    return root


def held_paper(name, png, size=(0.3, 0.4), coll=None):
    """A sheet held upright in a hand, its picture facing -Y (towards whoever the holder faces... or the camera
    when the holder shows it)."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_sheet", (size[0], 0.006, size[1]), (0, 0, 0), mat("#F4EEDC", rough=0.7), root, bevel=0, coll=coll)
    one_sided(decal(f"{name}_img", png, size, (0, -0.0045, 0), root, coll=coll, rough=0.6))
    return root


def letter(name, loc, rot_z=0.0, coll=None, parent=None):
    """One envelope lying flat (address and stamp on top)."""
    return paper(name, f"{P}letter.png", (0.42, 0.27), coll, parent, loc, (0, 0, rot_z))


def letter_stack(name, loc, n=9, seed=1, coll=None, parent=None):
    """A messy pile of envelopes; the top one is the nomination letter. Returns the root."""
    r = random.Random(seed)
    root = empty(name, loc, parent, coll)
    for k in range(n):
        letter(f"{name}_l{k}", (r.uniform(-0.08, 0.08), r.uniform(-0.06, 0.06), 0.008 + k * 0.012),
               r.uniform(-0.5, 0.5), coll, root)
    paper(f"{name}_nom", f"{P}nomination.png", (0.3, 0.4), coll, root, (0.02, -0.02, 0.012 * n + 0.012), (0, 0, D(8)))
    return root


def money_bag(name, coll=None, s=1.0, tag=True):
    """A canvas money bag tied at the neck, with the card 'PREISGELD' on a string (one-sided, faces -Y)."""
    root = empty(name, (0, 0, 0), None, coll)
    cm = mat("#B89A6A", rough=0.9, noise=0.12)
    b = sphere(f"{name}_sack", 0.26 * s, (0, 0, -0.2 * s), cm, root, segs=14, coll=coll)
    b.scale = (1.0, 0.85, 1.05)
    bumpy(b, 0.02, 0.3)
    frustum(f"{name}_neck", 0.09 * s, 0.13 * s, 0.12 * s, (0, 0, 0.06 * s), cm, root, verts=10, coll=coll)
    cylinder(f"{name}_tie", 0.1 * s, 0.03 * s, (0, 0, 0.02 * s), mat("#6A2A1E", rough=0.6), root, verts=10, coll=coll)
    if tag:
        box(f"{name}_card", (0.4 * s, 0.01 * s, 0.21 * s), (0, -0.25 * s, -0.16 * s), mat("#F2EAD4", rough=0.7), root,
            bevel=0, coll=coll)
        one_sided(decal(f"{name}_tag", f"{P}tag.png", (0.4 * s, 0.21 * s), (0, -0.258 * s, -0.16 * s), root,
                        coll=coll, rough=0.6))
    return root


def coins(name, loc, n=5, coll=None, parent=None, seed=2):
    """A few coins (in a palm or on a table)."""
    r = random.Random(seed)
    root = empty(name, loc, parent, coll)
    cm = mat("#C8A050", metal=0.85, rough=0.3)
    for k in range(n):
        cylinder(f"{name}_c{k}", 0.035, 0.008, (r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05), k * 0.009), cm, root,
                 verts=12, coll=coll)
    return root


def pen(name, coll=None):
    """A dip pen (dark holder, gold nib), root at the grip."""
    root = empty(name, (0, 0, 0), None, coll)
    cylinder(f"{name}_h", 0.012, 0.18, (0, 0, 0.0), mat("#1A1A20", rough=0.3), root, verts=6, coll=coll)
    cone(f"{name}_nib", 0.012, 0.04, (0, 0, -0.11), mat("#E2B23A", metal=0.9, rough=0.2), root, rot=(D(180), 0, 0),
         verts=6, coll=coll)
    return root


def pipe(name, coll=None):
    """Einstein's tobacco pipe (bowl + stem), root at the mouthpiece."""
    root = empty(name, (0, 0, 0), None, coll)
    pm = mat("#5A3420", rough=0.4)
    cylinder(f"{name}_bowl", 0.04, 0.09, (0, -0.16, -0.02), pm, root, verts=10, coll=coll)
    PR.tube(f"{name}_stem", (0, 0, 0), (0, -0.14, -0.05), 0.012, mat("#1A1A1E", rough=0.3), root, coll, verts=5)
    return root


def board_cross(name, f0, dur=12, coll=None):
    """Crosses out the relativity panel gently: a chalk cross wipes in from its middle over dur frames (hidden
    before f0)."""
    x = PANELS["rel"]
    d = decal(name, f"{P}board_cross.png", (3.0, 1.5), (x, BOARD_Y - 0.035, PANEL_Z), coll=coll, rough=0.9)
    key_visible(d, 0, False)
    key_visible(d, max(1, f0), True)
    key(d, f0, scale=(0.02, 1.0, 0.02))
    key(d, f0 + dur, scale=(1.0, 1.0, 1.0))
    return d


def light_beam(name, f_on, coll=None):
    """Turns the experiment lamp on at f_on: a soft yellow beam (transparent, never a wall of light) from the lens
    to the metal plate, which glows a little. Returns the world point on the plate (for the sparks)."""
    ax, ay, _ = APP
    z = APP_H + 0.22
    x0, x1 = ax - 0.36, ax + 0.6
    bm = mat("#FFF2B0", emit="#FFE890", emit_strength=1.2, alpha=0.35, rough=0.5)
    b = frustum(name, 0.17, 0.08, x1 - x0, ((x0 + x1) / 2, ay, z), bm, None, rot=(0, D(-90), 0), verts=16, coll=coll)
    if hasattr(b, "visible_shadow"):
        b.visible_shadow = False
    key_visible(b, 0, False)
    key_visible(b, max(1, f_on), True)
    gl = box(f"{name}_glow", (0.01, 0.36, 0.36), (ax + 0.595, ay, z + 0.02), mat("#FFF4C8", emit="#FFE8A0",
                                                                                emit_strength=1.0), None,
             bevel=0, coll=coll)
    key_visible(gl, 0, False)
    key_visible(gl, max(1, f_on + 1), True)
    return (ax + 0.56, ay, z + 0.02)


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (called by build_world.py --world einstein1920)."""
    sc = bpy.context.scene
    K.sky(sc)
    coll = coll or C.collection("LOC_zurich")
    zurich(coll)
    study(C.collection("LOC_study"))
    parlour(C.collection("LOC_parlour"))
    hall(C.collection("LOC_hall"))
    ship(C.collection("LOC_ship"))
    mood("zurich")
    K.only("LOC_zurich")
    print("EINSTEIN 1920:", len(bpy.data.objects), "objects")
    return coll


_static_blockers()
