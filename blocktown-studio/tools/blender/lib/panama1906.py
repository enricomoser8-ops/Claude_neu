"""PANAMA 1850 / 1906: the hot harbour market of Panama with its hat stalls (around 1850), the jungle path of the
gold diggers with the KALIFORNIEN signpost, the canal construction site (1906: the deep terraced cut, a steam
shovel, a small train, workers), the finished canal with a steamship between the hills, a city street of 1906 (the
newspapers, the hat shop PANAMAHUT, the map board) and the village in Ecuador on its green hillside (the weaver,
the toquilla plants, the strands drying on a line). World of videos/11-panama ("Der Panamahut kommt gar nicht aus
Panama").

Layout (x = east, y = north; 1 unit = 1 m; characters stand at GZ):
- LOC_pa_market (around the origin): the plaza (cobbles) south of the QUAY (y = QUAY_Y, the sea north of it at
  SEA_Z). The HAT STALL (HATSTALL, front to -Y: a table with stacks of straw hats, a rack full of hats behind the
  seller, the HÜTE board), fruit / cloth / pottery stalls, crates and barrels, palms. The PADDLE STEAMER pa_steamer
  lies at the quay (deck at STEAMER_DECK_Z, no flags), its GANGWAY from GANG_A (quay) to GANG_B (deck). Colonial
  houses with balconies south and west, the old stone TOWER (west, on the quay) and the twin-tower CHURCH front
  (south; no symbols); green jungle hills behind the town.
- LOC_pa_jungle (x = JX): the muddy path of the gold diggers coming down a green hill (PATH, from far in the
  north towards y = -14), dense palms, banana plants, big-leaf plants, ferns; the SIGNPOST with the KALIFORNIEN
  arrow (SIGN, board faces -Y, the arrow points east).
- LOC_pa_canal (x = CX): the CUT along y (floor z = 0 for |x - CX| < 14, terraces up both sides to 26 m), the
  unexcavated FACE (rises north of FACE_Y), the STEAM SHOVEL pa_shovel (SHOVEL, faces +Y, front deck at
  SHOVEL_DECK_Z, the boom swings: shovel_cycle()), the dump train on the track TRACK_X (cars pa_car0..3 with their
  loads, the small locomotive pa_loco), rails, a tool shed, a water tank, telegraph poles, Gold Hill (east).
- LOC_pa_water (x = WX): the finished canal: a wide channel of water between green jungle hills, concrete lock
  walls further north, the steamship pa_ship (no flags) that sails north (ship_sail()).
- LOC_pa_city (x = SX): a city street of 1906 along x (the street y -4..4, the sidewalk north of it at SIDE_Z,
  shop fronts at y = FRONT_Y facing -Y): the HAT SHOP (window with hats on stands, the PANAMAHUT sign), the
  newsstand (ZEITUNG), BÄCKEREI, HOTEL, gas lamps, telegraph poles, a streetcar pa_tram; the MAP BOARD on an easel
  (map of Central and South America without names, one red dot at Panama; route_wipe() wipes in the red route down
  to Ecuador).
- LOC_pa_ecuador (x = EX): the village on the green hillside: bamboo houses on stilts with thatched roofs, the
  WEAVER's place in front of a house (a low stool at WEAVER, seat STOOL_H), the drying line with pale strands
  behind her, toquilla plants (palm-like fans on long stalks), banana plants, terraced fields on the hill, a big
  tree, the snowy volcano far in the north-east.
Moods: "market", "jungle", "canal", "water", "city", "ecuador" (all warm and sunny, exposure slightly below 0 for
the white suits and the pale straw). No flags anywhere, no symbols, no logos; text only on the short German boards
of make_textures_panama.py (one-sided decals).

    blender -b --factory-startup -P tools/blender/build_world.py -- --world panama1906 --out assets/blender/panama1906.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, key, linear, smooth, key_visible, _link
from .rig import frustum, bumpy
from .tex import decal

D = math.radians
P = "pa_"                                   # prefix of every object and texture of this world
GZ = 0.02                                   # where feet stand (just above the ground decals, all <= 0.016)
LOC_MARKET, LOC_JUNGLE, LOC_CANAL = "LOC_pa_market", "LOC_pa_jungle", "LOC_pa_canal"
LOC_WATER, LOC_CITY, LOC_ECUADOR = "LOC_pa_water", "LOC_pa_city", "LOC_pa_ecuador"

# ------------------------------------------------------------------ the market (1850)
SEA_Z = -0.8
QUAY_Y = 10.0
HATSTALL = (0.0, -2.6)                      # centre of the hat stall's table (top at TABLE_Z, long side along x)
TABLE_Z = 0.92
SELLER = (0.0, -1.55, GZ)                   # where the seller stands (behind the table, faces -Y)
BUYER = (-0.9, -3.75, GZ)                   # where a customer stands in front of the table
STEAMER = (22.0, 14.0)                      # centre of the paddle steamer (hull along x, 24 x 5 m)
STEAMER_DECK_Z = 1.6
GANG_A = (16.0, 7.4, 0.0)                   # gangway: bottom on the quay ...
GANG_B = (16.0, 11.6, STEAMER_DECK_Z)       # ... top at the deck edge
DECK_Y = 12.3                               # people stand on the deck strip here (in front of the cabin)
TOWER = (-30.0, 5.0)                        # the old stone tower on the quay (west)
CHURCH = (6.0, -34.0)                       # the twin-tower church front (south, faces north)

# ------------------------------------------------------------------ the jungle path (1850)
JX = -400.0
PATH = [(JX + 1.0, -16.0), (JX + 0.6, -4.0), (JX + 0.0, 6.0), (JX - 2.0, 20.0), (JX + 1.5, 36.0), (JX - 3.0, 56.0),
        (JX + 2.0, 80.0), (JX - 2.0, 110.0), (JX + 3.0, 150.0), (JX - 1.0, 190.0)]
SIGN = (JX + 2.7, -1.2)                     # the KALIFORNIEN signpost (board 2.2 x 0.6 m, centre at SIGN_Z)
SIGN_Z = 2.35

# ------------------------------------------------------------------ the canal construction site (1906)
CX = 600.0
FACE_Y = 30.0                               # the unexcavated face rises north of here
SHOVEL = (CX - 1.0, FACE_Y - 11.0)          # root of the steam shovel (faces +Y)
SHOVEL_DECK_Z = 1.4                         # top of its car / the open front deck
ROO_DECK = (SHOVEL[0] + 0.95, SHOVEL[1] + 2.1, SHOVEL_DECK_Z)   # Roosevelt stands here on the front deck
TRACK_X = CX + 7.3                          # the dump train's track (the shovel swings its bucket over it)
CAR0_Y = FACE_Y - 6.4                       # the first dump car (loaded by the shovel)
CAR_STEP = 6.6
CAR_TOP = 2.0                               # top of the cars' sides

# ------------------------------------------------------------------ the finished canal
WX = 2000.0
WATER_Z = -1.0

# ------------------------------------------------------------------ the city street (1906)
SX = -1000.0
SIDE_Z = 0.14                               # the sidewalk (north of the street)
FRONT_Y = 7.6                               # shop fronts (face -Y)
SHOP = (SX, FRONT_Y)                        # the hat shop (8 m wide, window centre at x = SX)
NEWS = (SX - 9.6, 5.5)                      # the newsstand on the sidewalk
MAPBOARD = (SX + 5.4, 5.7, SIDE_Z)          # the easel with the map (faces -Y)
MAP_C = (SX + 5.4, 5.7 - 0.09, SIDE_Z + 1.78)   # centre of the map image (1.6 x 1.2 m) in the world
PANAMA_UV = (-0.029, 0.298)                 # the red Panama dot on the map (metres from the map centre)
ECUADOR_UV = (-0.076, -0.082)               # the end ring of the route (Ecuador)

# ------------------------------------------------------------------ Ecuador
EX = 1200.0
WEAVER = (EX, 2.0, 0.0)                     # the weaver's stool (faces -Y)
STOOL_H = 0.34
LINE_Y = 4.7                                # the drying line (strands) behind her
TOQ = (EX + 4.6, -0.8)                      # the toquilla plant the leaf cutter cuts from
VOLCANO = (EX + 180.0, 760.0)

MOODS = {
    # the harbour market: hot noon light, a deep blue tropical sky, a light sea haze; sun from the south (faces of
    # people facing the camera at -Y are lit)
    "market": dict(exposure=-0.2, ground="#5A6A5A", horizon="#DCEAF0", zenith="#2468C8", strength=1.0, sun=3.3,
                   sun_col="#FFF0D4", sun_rot=(54, -22), fill=0.85, fill_col="#A8C4FF",
                   haze=(120.0, 1000.0, 0.28, "#D8E6EC"), clouds=("#FFFFFF", 0.45)),
    # the jungle: green-gold light, humid haze
    "jungle": dict(exposure=-0.15, ground="#3A5A3A", horizon="#D4E8D4", zenith="#2A70C0", strength=1.0, sun=3.0,
                   sun_col="#FFEFC8", sun_rot=(48, -28), fill=0.9, fill_col="#B4D8B8",
                   haze=(50.0, 600.0, 0.36, "#CFE2C8"), clouds=("#FFFFFF", 0.45)),
    # the cut: dusty bright light, ochre haze
    "canal": dict(exposure=-0.25, ground="#7A6A5A", horizon="#EADCC4", zenith="#2E70C8", strength=1.0, sun=3.2,
                  sun_col="#FFEAC8", sun_rot=(50, -16), fill=0.85, fill_col="#A8BCF4",
                  haze=(110.0, 900.0, 0.3, "#E6D8BE"), clouds=("#FFFFFF", 0.45)),
    # the finished canal from the air
    "water": dict(exposure=-0.15, ground="#4A6A5A", horizon="#D8E8F0", zenith="#2468C8", strength=1.05, sun=3.2,
                  sun_col="#FFF0D8", sun_rot=(52, -30), fill=0.8, fill_col="#A8C4FF",
                  haze=(200.0, 1600.0, 0.3, "#D6E4EE"), clouds=("#FFFFFF", 0.45)),
    # the city street: warm afternoon
    "city": dict(exposure=-0.2, ground="#6A6A70", horizon="#E8E2D6", zenith="#3270C8", strength=1.0, sun=3.0,
                 sun_col="#FFE8C8", sun_rot=(40, -34), fill=0.9, fill_col="#B0C4FF",
                 haze=(120.0, 900.0, 0.22, "#E2DED4"), clouds=("#FFFFFF", 0.45)),
    # the village in Ecuador: soft warm morning light, mountain haze
    "ecuador": dict(exposure=-0.2, ground="#4A6A4A", horizon="#E0ECEE", zenith="#2C74CC", strength=1.0, sun=3.0,
                    sun_col="#FFEED4", sun_rot=(42, -18), fill=0.9, fill_col="#B4CCFF",
                    haze=(140.0, 1400.0, 0.3, "#DCE6EA"), clouds=("#FFFFFF", 0.45)),
}

WOOD = "#8A6038"
WOOD_D = "#5E3E22"
STONE = "#CFC4AA"
STONE_D = "#A89A80"
TILE = "#B4523A"
STRAW = "#E2CC8E"
THATCH = "#C2A25E"
PALM_G = ["#3E8A3A", "#4E9A3E", "#2E7A36"]
CLAY = "#B8885A"

NEAR = []                                   # (name, x, y, radius): hideable things near the sets


def mood(name="market"):
    K.mood(MOODS, name)


def _tag():
    """Writes the NEAR list on the objects (custom properties are saved in the .blend): render_shot.py reopens the
    .blend for each shot without running build(), so the list is read back from the objects (_lists)."""
    for nm, x, y, r in NEAR:
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob["pa_near"] = (float(x), float(y), float(r))


def _lists():
    if NEAR:
        return
    for ob in bpy.data.objects:
        try:
            nr = ob.get("pa_near")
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
    return mat(col, rough=0.9, noise=0.14, pattern="bricks", pscale=pscale, mortar="#8A8070")


def one_sided(ob):
    for sl in ob.material_slots:                    # readable from the front only (never mirrored from behind)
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


def grid(name, x0, x1, y0, y1, sx, sy, zf, m, coll):
    """A heightfield mesh z = zf(x, y) over a rectangle (steps sx, sy)."""
    nx, ny = int(round((x1 - x0) / sx)), int(round((y1 - y0) / sy))
    v, f = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + i * sx, y0 + j * sy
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


def hip_roof(name, size, h, loc, m, parent=None, coll=None):
    g = Geo()
    g.hip(0, 0, 0, size[0], size[1], h)
    ob = g.obj(name, m, coll, parent=parent)
    ob.location = loc
    return ob


def board_post(name, png, size, loc, rot_z, coll, h=2.4, plank=True):
    """A small sign board on a wooden post (faces -Y before rot_z); the text is one-sided."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    box(f"{name}_post", (0.12, 0.12, h), (0, 0.06, h / 2), wood(WOOD_D), root, bevel=0.01, coll=coll)
    if plank:
        box(f"{name}_b", (size[0] + 0.06, 0.05, size[1] + 0.06), (0, 0.0, h - size[1] / 2), wood(WOOD), root,
            bevel=0.01, coll=coll)
    d = decal(f"{name}_d", png, size, (0, -0.03, h - size[1] / 2), root, coll=coll, rough=0.7)
    one_sided(d)
    return root


# =============================================================================== plants
def palm(name, loc, coll, s=1.0, seed=0, lean=None, nuts=True):
    """A coconut palm: a slim curved trunk of rings, a crown of 9 long drooping fronds, coconuts."""
    r = random.Random(seed)
    root = empty(name, loc, None, coll)
    bark = mat("#8A7458", rough=0.9, noise=0.2)
    la = lean if lean is not None else r.uniform(0, 2 * math.pi)
    bend = r.uniform(0.05, 0.16)
    p = (0.0, 0.0, 0.0)
    pts = [p]
    n = 7
    for k in range(n):
        t = (k + 1) / n
        p = (math.cos(la) * bend * 7.0 * s * t * t, math.sin(la) * bend * 7.0 * s * t * t, 7.6 * s * t)
        pts.append(p)
    for k in range(n):
        PR.tube(f"{name}_tr{k}", pts[k], pts[k + 1], (0.2 - 0.012 * k) * s, bark, root, coll, verts=8)
    top = pts[-1]
    g = [mat(c, rough=0.75, noise=0.12) for c in PALM_G]
    for k in range(9):
        a = 2 * math.pi * k / 9 + r.uniform(-0.15, 0.15)
        fr = empty(f"{name}_fp{k}", top, root, coll)
        fr.rotation_euler = (0, 0, a)
        L = r.uniform(2.6, 3.2) * s
        box(f"{name}_f{k}a", (L * 0.55, 0.62 * s, 0.04 * s), (L * 0.27, 0, 0.18 * s), g[k % 3], fr,
            rot=(0, D(-14), 0), bevel=0, coll=coll)
        box(f"{name}_f{k}b", (L * 0.55, 0.5 * s, 0.04 * s), (L * 0.75, 0, -0.32 * s), g[(k + 1) % 3], fr,
            rot=(0, D(42), 0), bevel=0, coll=coll)
    if nuts:
        for k in range(3):
            a = 2 * math.pi * k / 3
            sphere(f"{name}_nut{k}", 0.15 * s, (top[0] + math.cos(a) * 0.22 * s, top[1] + math.sin(a) * 0.22 * s,
                                                top[2] - 0.2 * s), mat("#6A5A2A", rough=0.6), root, segs=8, coll=coll)
    return root


def banana(name, loc, coll, s=1.0, seed=0):
    """A banana plant: a green pseudo-stem and 6 long broad arching leaves."""
    r = random.Random(seed)
    root = empty(name, loc, None, coll)
    cylinder(f"{name}_stem", 0.18 * s, 2.2 * s, (0, 0, 1.1 * s), mat("#6A8A3A", rough=0.7, noise=0.12), root,
             verts=8, coll=coll)
    m = [mat("#4A9A3A", rough=0.6, noise=0.12), mat("#5CAA44", rough=0.6, noise=0.1)]
    for k in range(6):
        a = 2 * math.pi * k / 6 + r.uniform(-0.2, 0.2)
        fr = empty(f"{name}_lp{k}", (0, 0, 2.2 * s), root, coll)
        fr.rotation_euler = (0, 0, a)
        box(f"{name}_l{k}a", (1.3 * s, 0.55 * s, 0.03 * s), (0.6 * s, 0, 0.45 * s), m[k % 2], fr, rot=(0, D(-40), 0),
            bevel=0, coll=coll)
        box(f"{name}_l{k}b", (1.2 * s, 0.5 * s, 0.03 * s), (1.6 * s, 0, 0.55 * s), m[(k + 1) % 2], fr,
            rot=(0, D(18), 0), bevel=0, coll=coll)
    return root


def bigleaf(name, loc, coll, s=1.0, seed=0):
    """Elephant-ear plant: 5 big round leaves on stems."""
    r = random.Random(seed)
    root = empty(name, loc, None, coll)
    sm = mat("#5A8A3A", rough=0.7)
    lm = mat("#2E8A3A", rough=0.55, noise=0.1)
    for k in range(5):
        a = 2 * math.pi * k / 5 + r.uniform(-0.3, 0.3)
        h = r.uniform(0.8, 1.5) * s
        tip = (math.cos(a) * 0.5 * s, math.sin(a) * 0.5 * s, h)
        PR.tube(f"{name}_st{k}", (0, 0, 0), tip, 0.03 * s, sm, root, coll, verts=6)
        lf = sphere(f"{name}_lf{k}", 0.5 * s, (tip[0] + math.cos(a) * 0.4 * s, tip[1] + math.sin(a) * 0.4 * s, h),
                    lm, root, segs=10, coll=coll)
        lf.scale = (1.0, 0.8, 0.12)
        lf.rotation_euler = (D(r.uniform(-25, 25)), D(r.uniform(-30, 30)), a)
    return root


def fern(name, loc, coll, s=1.0, seed=0):
    r = random.Random(seed)
    root = empty(name, loc, None, coll)
    m = mat("#3A8A36", rough=0.7, noise=0.15)
    for k in range(8):
        a = 2 * math.pi * k / 8 + r.uniform(-0.2, 0.2)
        fr = empty(f"{name}_p{k}", (0, 0, 0.05), root, coll)
        fr.rotation_euler = (0, 0, a)
        box(f"{name}_b{k}", (1.0 * s, 0.2 * s, 0.02 * s), (0.45 * s, 0, 0.35 * s), m, fr, rot=(0, D(-38), 0),
            bevel=0, coll=coll)
    return root


def toquilla(name, loc, coll, s=1.0, seed=0, n=7, blades=13):
    """The toquilla palm (Carludovica palmata, the plant of the Panama hat): a clump of long thin stalks, each
    ending in a big pleated fan leaf (bright and dark green folds), the young leaves upright in the middle."""
    r = random.Random(seed)
    root = empty(name, loc, None, coll)
    sm = mat("#6A8A3A", rough=0.7, noise=0.08)
    m1 = mat("#3E8E36", rough=0.55, noise=0.1)
    m2 = mat("#5CAE46", rough=0.55, noise=0.1)
    for k in range(n):
        a = 2 * math.pi * k / n + r.uniform(-0.25, 0.25)
        out = 0.35 if k else 0.05
        L = r.uniform(1.5, 2.2) * s
        tip = (math.cos(a) * L * out, math.sin(a) * L * out, L)
        PR.tube(f"{name}_st{k}", (0, 0, 0), tip, 0.025 * s, sm, root, coll, verts=6)
        fan = empty(f"{name}_fan{k}", tip, root, coll)
        fan.rotation_euler = (D(r.uniform(-10, 10)) if not k else D(-28), 0, a + math.pi / 2)
        for j in range(blades):
            b = D(-78 + j * 156.0 / (blades - 1))
            bl = 0.95 * s
            box(f"{name}_b{k}_{j}", (0.09 * s, 0.012 * s, bl), (math.sin(b) * bl / 2, 0, math.cos(b) * bl / 2),
                m1 if j % 2 else m2, fan, rot=(0, b, 0), bevel=0, coll=coll)
    return root


# =============================================================================== the market (1850)
def market_z(x, y):
    if y >= -30.0:
        return 0.0
    return 16.0 * ss((-30.0 - y) / 60.0) + 2.0 * math.sin(x * 0.05 + 0.4) * ss((-36.0 - y) / 20.0) + \
        22.0 * ss((-90.0 - y) / 80.0)


def colonial(name, x, y, coll, k=0, rot=0.0, w=6.0, d=8.0):
    """A colonial house of old Panama (front decal pa_house{k}: two floors, a wooden balcony upstairs, shutters),
    a red tiled hip roof. Root at the middle of the front (faces -Y before rot)."""
    root = empty(name, (x, y, market_z(x, y)), None, coll)
    root.rotation_euler = (0, 0, rot)
    wall = ["#E8D8B0", "#D8B48A", "#E4C8C0", "#C8D4B8"][k % 4]
    box(f"{name}_body", (w, d, 7.6), (0, d / 2, 3.3), mat(wall, rough=0.9, noise=0.1), root, bevel=0.03, coll=coll)
    decal(f"{name}_front", f"{P}house{k % 4}.png", (w - 0.1, 6.0), (0, -0.02, 3.2), root, coll=coll, rough=0.85)
    box(f"{name}_balc", (w * 0.8, 0.9, 0.14), (0, -0.45, 3.4), wood(WOOD_D), root, bevel=0.02, coll=coll)
    for j in range(7):
        box(f"{name}_bal{j}", (0.06, 0.06, 0.9), (-w * 0.38 + j * w * 0.76 / 6, -0.86, 3.9), wood(WOOD_D), root,
            bevel=0, coll=coll)
    box(f"{name}_balr", (w * 0.8, 0.08, 0.08), (0, -0.86, 4.36), wood(WOOD_D), root, bevel=0, coll=coll)
    hip_roof(f"{name}_roof", (w + 0.8, d + 0.8), 1.8, (0, d / 2, 7.1),
             mat(TILE, rough=0.8, noise=0.1, pattern="tiles", pscale=0.5), root, coll)
    return root


def stall(name, loc, coll, col="#C8402E", kind="fruit", seed=0, rot=0.0):
    """A market stall (front to -Y): a wooden table, a striped cloth roof on four poles; kind = fruit | cloth |
    pots."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot)
    w = wood(WOOD)
    box(f"{name}_table", (2.6, 1.1, 0.1), (0, 0, 0.88), w, root, bevel=0.02, coll=coll)
    box(f"{name}_front", (2.6, 0.04, 0.7), (0, -0.53, 0.5), wood("#A07848"), root, bevel=0, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_pole{sx}{sy}", (0.07, 0.07, 2.6), (sx * 1.25, sy * 0.52, 1.3), w, root, bevel=0, coll=coll)
    for j in range(5):
        box(f"{name}_awn{j}", (0.56, 1.5, 0.05), (-1.12 + j * 0.56, 0, 2.62), mat(col if j % 2 else "#F2E8D4",
                                                                                 rough=0.8),
            root, rot=(D(8), 0, 0), bevel=0, coll=coll)
    r = random.Random(seed)
    if kind == "fruit":
        for k in range(14):
            sphere(f"{name}_fruit{k}", r.uniform(0.08, 0.12), (r.uniform(-1.1, 1.1), r.uniform(-0.4, 0.4), 1.0),
                   mat(r.choice(["#E8742A", "#D83A2A", "#F2C83A", "#8AB83A"]), rough=0.5), root, segs=8, coll=coll)
        for k in range(3):                                           # banana bunches
            box(f"{name}_ban{k}", (0.4, 0.2, 0.1), (-0.8 + k * 0.8, 0.2, 1.0), mat("#F2D040", rough=0.5), root,
                rot=(0, 0, r.uniform(-0.4, 0.4)), bevel=0.04, coll=coll)
    elif kind == "cloth":
        for k in range(6):
            cylinder(f"{name}_bolt{k}", 0.13, 0.9, (-1.0 + k * 0.4, 0.0, 1.06),
                     mat(r.choice(["#C83A3A", "#3A6AB8", "#E8B830", "#4A9A5A", "#E8E0D0", "#8A3A8A"]), rough=0.8),
                     root, rot=(D(90), 0, 0), verts=10, coll=coll)
    else:
        for k in range(7):
            frustum(f"{name}_pot{k}", 0.16, 0.1, r.uniform(0.25, 0.4), (-1.05 + k * 0.35, r.uniform(-0.2, 0.2), 1.08),
                    mat(r.choice(["#B4603A", "#A8502E", "#C8784A"]), rough=0.8), root, verts=10, coll=coll)
    return root


def crates(name, loc, coll, seed=0):
    root = empty(name, loc, None, coll)
    r = random.Random(seed)
    for k in range(r.randint(2, 4)):
        s = r.uniform(0.6, 0.9)
        box(f"{name}_c{k}", (s, s, s), (r.uniform(-0.8, 0.8), r.uniform(-0.6, 0.6), s / 2 + (0.85 if k == 3 else 0)),
            wood("#B08858", pscale=0.3), root, rot=(0, 0, r.uniform(-0.3, 0.3)), bevel=0.03, coll=coll)
    for k in range(2):
        cylinder(f"{name}_barrel{k}", 0.36, 0.95, (1.4 + k * 0.78, r.uniform(-0.3, 0.3), 0.48),
                 wood("#8A5A30", pscale=0.3), root, verts=14, coll=coll)
    return root


def world_hat(name, loc, coll, rot=(0, 0, 0), s=1.0, band="#2A2420", parent=None):
    """A straw hat as a world prop (crown along +Z of rot)."""
    root = empty(name, loc, parent, coll)
    root.rotation_euler = rot
    m = mat(STRAW, rough=0.72, noise=0.16)
    md = mat("#C8B070", rough=0.75, noise=0.12)
    cylinder(f"{name}_brim", 0.44 * s, 0.028 * s, (0, 0, 0.014 * s), m, root, verts=24, coll=coll)
    frustum(f"{name}_crown", 0.27 * s, 0.24 * s, 0.24 * s, (0, 0.01 * s, 0.145 * s), m, root, verts=16, coll=coll)
    box(f"{name}_pinch", (0.26 * s, 0.3 * s, 0.03 * s), (0, 0.02 * s, 0.262 * s), md, root, bevel=0.012 * s, coll=coll)
    cylinder(f"{name}_band", 0.275 * s, 0.06 * s, (0, 0.01 * s, 0.06 * s), mat(band, rough=0.5), root, verts=16,
             coll=coll)
    return root


def hat_stall(coll):
    """The hat stall: a long table with stacks of straw hats, a rack full of hats behind the seller, a striped
    cloth roof, the HÜTE board hanging at the front of the roof."""
    hx, hy = HATSTALL
    root = empty(f"{P}hatstall", (hx, hy, 0.0), None, coll)
    w = wood(WOOD)
    box(f"{P}hs_table", (3.2, 1.0, 0.1), (0, 0, TABLE_Z - 0.05), w, root, bevel=0.02, coll=coll)
    box(f"{P}hs_front", (3.2, 0.04, 0.78), (0, -0.48, 0.48), wood("#A07848"), root, bevel=0, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}hs_pole{sx}{sy}", (0.08, 0.08, 2.9), (sx * 1.55, sy * 0.5 + 0.6, 1.45), w, root, bevel=0,
                coll=coll)
    for j in range(7):
        box(f"{P}hs_awn{j}", (0.5, 2.2, 0.05), (-1.5 + j * 0.5, 0.55, 2.92), mat("#2E7AB8" if j % 2 else "#F4ECD8",
                                                                                 rough=0.8),
            root, rot=(D(7), 0, 0), bevel=0, coll=coll)
    # the hats on the table: 4 stacks of 3
    for k in range(4):
        for j in range(3):
            world_hat(f"{P}hs_hat{k}_{j}", (-1.2 + k * 0.8, 0.02 * (j % 2), TABLE_Z + j * 0.06), coll,
                      rot=(0, 0, D(17 * k + 8 * j)), s=0.92, parent=root,
                      band=["#2A2420", "#6A2A2A", "#2A2420", "#2A3A5A"][k])
    # the rack behind the seller: hats hanging, crowns towards the customers
    for sx in (-1, 1):
        box(f"{P}hs_rpost{sx}", (0.08, 0.08, 2.6), (sx * 1.4, 1.75, 1.3), w, root, bevel=0, coll=coll)
    for j in range(3):
        box(f"{P}hs_rbar{j}", (2.9, 0.06, 0.06), (0, 1.75, 1.0 + j * 0.62), w, root, bevel=0, coll=coll)
        for k in range(5):
            world_hat(f"{P}hs_rack{j}_{k}", (-1.1 + k * 0.55, 1.68, 1.0 + j * 0.62), coll, rot=(D(90), 0, 0),
                      s=0.74, parent=root, band=["#2A2420", "#6A2A2A", "#2A3A5A"][(j + k) % 3])
    # the HÜTE board at the front of the roof
    box(f"{P}hs_signb", (1.3, 0.04, 0.48), (0, -0.48, 2.58), wood(WOOD_D), root, bevel=0.01, coll=coll)
    d = decal(f"{P}hs_sign", f"{P}sign_hute.png", (1.2, 0.4), (0, -0.505, 2.58), root, coll=coll, rough=0.7)
    one_sided(d)
    return root


def steamer(coll):
    """The paddle steamer at the quay (hull along x): a dark hull, white cabin deck, two tall black funnels with a
    red band, the paddle boxes, a pilot house, railings, two masts (no flags). The gangway pa_gangway leads up
    from the quay."""
    sx, sy = STEAMER
    root = empty(f"{P}steamer", (sx, sy, 0.0), None, coll)
    hull = mat("#2A2C34", rough=0.5)
    white = mat("#E8E4DA", rough=0.7)
    red = mat("#A8322A", rough=0.6)
    box(f"{P}st_hull", (24.0, 5.0, 3.0), (0, 0, STEAMER_DECK_Z - 1.5), hull, root, bevel=0.15, coll=coll)
    box(f"{P}st_bow", (3.6, 3.6, 3.0), (12.0, 0, STEAMER_DECK_Z - 1.5), hull, root, rot=(0, 0, D(45)), bevel=0.15,
        coll=coll)
    box(f"{P}st_stripe", (24.2, 5.1, 0.2), (0, 0, STEAMER_DECK_Z - 0.2), red, root, bevel=0.02, coll=coll)
    box(f"{P}st_deck", (25.0, 4.9, 0.08), (0.4, 0, STEAMER_DECK_Z - 0.02), wood("#B89060", pscale=0.3), root, bevel=0,
        coll=coll)
    box(f"{P}st_cabin", (16.0, 3.0, 2.0), (0, 1.0, STEAMER_DECK_Z + 1.0), white, root, bevel=0.04, coll=coll)
    for k in range(12):
        box(f"{P}st_win{k}", (0.6, 0.06, 0.6), (-7.0 + k * 1.27, -0.52, STEAMER_DECK_Z + 1.2),
            mat("#2A3A4A", rough=0.2, spec=0.8), root, bevel=0.02, coll=coll)
    box(f"{P}st_roof", (18.0, 4.4, 0.14), (0, 0.6, STEAMER_DECK_Z + 2.08), white, root, bevel=0.02, coll=coll)
    box(f"{P}st_pilot", (2.4, 2.4, 1.8), (7.0, 0.8, STEAMER_DECK_Z + 3.05), white, root, bevel=0.04, coll=coll)
    box(f"{P}st_pilotr", (2.8, 2.8, 0.14), (7.0, 0.8, STEAMER_DECK_Z + 4.0), red, root, bevel=0.02, coll=coll)
    for k, fx in enumerate((-2.0, 2.0)):
        cylinder(f"{P}st_funnel{k}", 0.48, 6.4, (fx, 0.6, STEAMER_DECK_Z + 5.2), mat("#1E1E22", rough=0.5), root,
                 verts=16, coll=coll)
        cylinder(f"{P}st_fband{k}", 0.5, 0.5, (fx, 0.6, STEAMER_DECK_Z + 7.6), red, root, verts=16, coll=coll)
    for sy_ in (-1, 1):                                                  # the paddle boxes
        cylinder(f"{P}st_pbox{sy_}", 2.5, 1.0, (0.0, sy_ * 3.0, 0.6), white, root, rot=(D(90), 0, 0), verts=24,
                 coll=coll)
        box(f"{P}st_pboxr{sy_}", (5.2, 1.04, 0.24), (0.0, sy_ * 3.0, 0.4), red, root, bevel=0.02, coll=coll)
    for k, mx in enumerate((-10.0, 10.5)):
        cylinder(f"{P}st_mast{k}", 0.1, 9.0, (mx, 0.6, STEAMER_DECK_Z + 4.5), wood(WOOD_D), root, verts=8, coll=coll)
    # railing along the quay side (a gap at the gangway)
    rm = mat("#E8E4DA", rough=0.6)
    gx = GANG_B[0] - sx
    xs = [-11.5 + k * 1.0 for k in range(24)]
    for k, xx in enumerate(xs):
        if abs(xx - gx) < 0.75:
            continue
        box(f"{P}st_rp{k}", (0.06, 0.06, 1.0), (xx, -2.4, STEAMER_DECK_Z + 0.5), rm, root, bevel=0, coll=coll)
    box(f"{P}st_rtopL", (gx - 0.75 + 11.6, 0.07, 0.07), ((-11.6 + gx - 0.75) / 2, -2.4, STEAMER_DECK_Z + 1.0), rm,
        root, bevel=0, coll=coll)
    box(f"{P}st_rtopR", (12.4 - (gx + 0.75), 0.07, 0.07), ((12.4 + gx + 0.75) / 2, -2.4, STEAMER_DECK_Z + 1.0), rm,
        root, bevel=0, coll=coll)
    # the gangway (from the quay up to the deck edge)
    ax, ay, az = GANG_A
    bx, by, bz = GANG_B
    L = math.hypot(by - ay, bz - az)
    ang = math.atan2(bz - az, by - ay)
    g = empty(f"{P}gangway", ((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2), None, coll)
    g.rotation_euler = (ang, 0, 0)
    box(f"{P}gw_plank", (1.2, L, 0.08), (0, 0, -0.04), wood("#A07848", pscale=0.3), g, bevel=0, coll=coll)
    for k in range(7):
        box(f"{P}gw_cleat{k}", (1.1, 0.05, 0.04), (0, -L / 2 + 0.3 + k * (L - 0.6) / 6, 0.02), wood(WOOD_D), g,
            bevel=0, coll=coll)
    for sx_ in (-1, 1):
        box(f"{P}gw_rail{sx_}", (0.05, L, 0.05), (sx_ * 0.6, 0, 0.95), rm, g, bevel=0, coll=coll)
        for k in range(3):
            box(f"{P}gw_rp{sx_}{k}", (0.05, 0.05, 0.95), (sx_ * 0.6, -L / 2 + 0.2 + k * (L - 0.4) / 2, 0.47), rm, g,
                bevel=0, coll=coll)
    return root


def market_ground(coll):
    grid(f"{P}m_land", -200.0, 200.0, -220.0, QUAY_Y - 0.6, 4.0, 4.0, market_z,
         mat("#8A8A5A", rough=0.95, noise=0.18), coll)
    for i in range(6):
        for j in range(3):
            decal(f"{P}m_cob{i}_{j}", f"{P}cobble.png", (8.0, 8.0), (-20.0 + i * 8.0, -10.0 + j * 8.0, 0.012),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.85)
    box(f"{P}m_quaywall", (300.0, 1.2, 1.8), (0.0, QUAY_Y - 0.6, -0.9), stone("#B8AE98", 0.8), None, bevel=0.02,
        coll=coll)
    box(f"{P}m_quaycap", (300.0, 0.7, 0.14), (0.0, QUAY_Y - 0.35, 0.0), mat("#C8BEA8", rough=0.85, noise=0.1), None,
        bevel=0.02, coll=coll)
    box(f"{P}m_sea", (3000.0, 1500.0, 0.2), (0.0, 750.0, SEA_Z - 0.1), mat("#1E7AA0", rough=0.14, spec=0.7,
                                                                         noise=0.08),
        None, bevel=0, coll=coll)
    for i in range(6):
        for j in range(3):
            decal(f"{P}m_sea{i}_{j}", f"{P}sea.png", (30.0, 30.0), (-75.0 + i * 30.0, 25.0 + j * 30.0, SEA_Z + 0.012),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.14)
    # the far shore and islands
    for k, (x, y, rr, h) in enumerate(((-260.0, 420.0, 120.0, 40.0), (120.0, 520.0, 160.0, 60.0),
                                       (420.0, 380.0, 90.0, 30.0), (-520.0, 300.0, 140.0, 50.0))):
        PR.mountain(f"{P}m_isle{k}", (x, y, SEA_Z), rr, h, "#4E8A4A", coll, seed=k + 3)
    # the green jungle hills behind the town (merged far palms and trees)
    r = random.Random(7)
    tr, cr = Geo(), [Geo(), Geo()]
    for k in range(320):
        x, y = r.uniform(-200, 200), r.uniform(-210, -46)
        z = market_z(x, y)
        s = r.uniform(0.8, 1.4)
        tr.prism(x, y, z - 0.5, 0.25 * s, 6.0 * s, n=5, r_top=0.15 * s)
        cr[k % 2].cone(x, y, z + 5.0 * s, 2.6 * s, 1.6 * s, n=7)
        cr[(k + 1) % 2].prism(x + 1.0, y + 0.6, z - 0.3, 2.4 * s, 4.0 * s, n=7, r_top=1.2 * s)
    tr.obj(f"{P}m_fartrunks", mat("#7A6A4A", rough=0.9), coll, shadow=False)
    cr[0].obj(f"{P}m_farcrowns0", mat("#3E7A36", rough=0.9, noise=0.15), coll, shadow=False)
    cr[1].obj(f"{P}m_farcrowns1", mat("#4E8A3E", rough=0.9, noise=0.15), coll, shadow=False)


def market_town(coll):
    # colonial houses: the south row (faces north) and the west row (faces east)
    for k, x in enumerate((-21.0, -14.6, -8.2, 8.2, 14.6, 21.0)):
        nm = f"{P}m_hs{k}"
        colonial(nm, x, -16.0, coll, k=k, rot=D(180))
    for k, y in enumerate((-10.0, -3.6, 2.8)):
        nm = f"{P}m_hw{k}"
        colonial(nm, -27.0, y, coll, k=k + 2, rot=D(-90))
    for k, y in enumerate((-10.0, -3.6)):
        colonial(f"{P}m_he{k}", 27.0, y, coll, k=k + 1, rot=D(90))
    # far houses up the hill (merged)
    r = random.Random(11)
    walls = [Geo(), Geo(), Geo()]
    roofs = Geo()
    for k in range(120):
        x, y = r.uniform(-120, 120), r.uniform(-90, -26)
        if abs(x) < 30 and y > -40:
            continue
        z = market_z(x, y)
        w, d, h = r.uniform(5, 8), r.uniform(5, 8), r.uniform(4, 7)
        walls[k % 3].box(x, y, z - 1.0, w, d, h + 1.0)
        roofs.hip(x, y, z + h, w + 0.8, d + 0.8, 1.8)
    for k, g in enumerate(walls):
        g.obj(f"{P}m_farhouses{k}", mat(["#E8D8B0", "#D8B48A", "#E4C8C0"][k], rough=0.9), coll, shadow=False)
    roofs.obj(f"{P}m_farroofs", mat(TILE, rough=0.85), coll, shadow=False)
    # the old stone tower on the quay (landmark, west)
    tx, ty = TOWER
    t = empty(f"{P}m_tower", (tx, ty, 0.0), None, coll)
    box(f"{P}m_tw_body", (5.0, 5.0, 22.0), (0, 0, 11.0), stone("#B8AC94", 0.8), t, bevel=0.05, coll=coll)
    box(f"{P}m_tw_top", (5.6, 5.6, 0.6), (0, 0, 22.2), stone(STONE_D), t, bevel=0.05, coll=coll)
    for k in range(4):
        for j in range(3):
            a = D(90 * k)
            box(f"{P}m_tw_win{k}_{j}", (0.9, 0.2, 1.6), (math.sin(a) * 2.5, -math.cos(a) * 2.5, 6.0 + j * 5.5),
                mat("#2A2420", rough=0.9), t, rot=(0, 0, a), bevel=0.02, coll=coll)
    for k in range(4):
        for sx in (-1, 0, 1):
            a = D(90 * k)
            box(f"{P}m_tw_mer{k}_{sx}", (0.8, 0.5, 0.7), (math.cos(a) * sx * 1.9 + math.sin(a) * 2.5,
                                                         math.sin(a) * sx * 1.9 - math.cos(a) * 2.5, 22.8),
                stone(STONE_D), t, rot=(0, 0, a), bevel=0.03, coll=coll)
    _near(f"{P}m_tower", tx, ty, 3.6)
    # the church front with twin towers (south; architecture only)
    cx, cy = CHURCH
    ch = empty(f"{P}m_church", (cx, cy, market_z(cx, cy)), None, coll)
    ch.rotation_euler = (0, 0, D(180))
    box(f"{P}m_ch_nave", (12.0, 26.0, 13.0), (0, 13.0, 6.5), mat("#E6DCC4", rough=0.9, noise=0.1), ch, bevel=0.05,
        coll=coll)
    hip_roof(f"{P}m_ch_roof", (12.6, 26.6), 3.0, (0, 13.0, 13.0), mat(TILE, rough=0.85, pattern="tiles", pscale=0.6),
             ch, coll)
    box(f"{P}m_ch_front", (13.0, 1.0, 15.0), (0, -0.4, 7.5), stone("#D8CCB2", 0.9), ch, bevel=0.05, coll=coll)
    box(f"{P}m_ch_door", (2.4, 0.2, 4.0), (0, -0.95, 2.0), wood(WOOD_D), ch, bevel=0.03, coll=coll)
    cylinder(f"{P}m_ch_rose", 1.2, 0.2, (0, -0.95, 9.6), mat("#3A4A5A", rough=0.3), ch, rot=(D(90), 0, 0), verts=16,
             coll=coll)
    for sx in (-1, 1):
        box(f"{P}m_ch_tw{sx}", (3.6, 3.6, 22.0), (sx * 6.6, 0.4, 11.0), stone("#D8CCB2", 0.9), ch, bevel=0.05,
            coll=coll)
        for j in range(2):
            box(f"{P}m_ch_twin{sx}{j}", (0.9, 0.2, 1.8), (sx * 6.6, -1.42, 12.5 + j * 5.0), mat("#2A2420", rough=0.9),
                ch, bevel=0.02, coll=coll)
        sp = sphere(f"{P}m_ch_dome{sx}", 1.9, (sx * 6.6, 0.4, 22.2), mat("#B4523A", rough=0.6), ch, segs=14, coll=coll)
        sp.scale = (1, 1, 1.1)
        cylinder(f"{P}m_ch_drum{sx}", 1.7, 0.8, (sx * 6.6, 0.4, 22.0), stone("#D8CCB2"), ch, verts=14, coll=coll)
    # stalls, crates, palms, lamps on the plaza
    hat_stall(coll)
    _near(f"{P}hatstall", HATSTALL[0], HATSTALL[1] + 0.6, 1.8)
    for k, (x, y, col, kind, rot) in enumerate(((-6.8, -3.2, "#C8402E", "fruit", 0.0),
                                                 (6.6, -3.6, "#E8A020", "cloth", 0.0),
                                                 (-12.6, -6.4, "#3A8A5A", "pots", D(20)),
                                                 (12.4, -7.2, "#8A3A8A", "fruit", D(-18)),
                                                 (-4.0, -9.6, "#2E7AB8", "cloth", D(180)),
                                                 (4.6, -10.0, "#C8402E", "pots", D(180)))):
        nm = f"{P}m_stall{k}"
        stall(nm, (x, y, 0.0), coll, col=col, kind=kind, seed=k, rot=rot)
        _near(nm, x, y, 1.6)
    for k, (x, y) in enumerate(((-9.0, 5.6), (10.0, 6.4), (3.6, 7.0), (-17.0, 2.0), (20.0, 2.6), (-3.0, 6.6))):
        nm = f"{P}m_crates{k}"
        crates(nm, (x, y, 0.0), coll, seed=k + 3)
        _near(nm, x + 0.7, y, 1.6)
    for k, (x, y, s) in enumerate(((-15.0, -1.0, 1.0), (-11.0, 7.8, 1.1), (11.6, 0.4, 0.95), (17.0, -9.0, 1.05),
                                   (-19.6, -10.6, 1.1), (5.0, 7.6, 1.0), (-5.6, 8.2, 0.9), (24.0, 7.6, 1.1),
                                   (-24.0, 7.4, 1.0), (0.4, -13.0, 1.0))):
        nm = f"{P}m_palm{k}"
        palm(nm, (x, y, 0.0), coll, s=s, seed=k + 1)
        _near(nm, x, y, 1.0)
    board_post(f"{P}m_hafen", f"{P}sign_hafen.png", (1.2, 0.36), (12.6, 7.0, 0.0), 0.0, coll, h=2.3)
    _near(f"{P}m_hafen", 12.6, 7.0, 0.8)
    for k in range(6):                                                   # bollards on the quay
        cylinder(f"{P}m_bollard{k}", 0.2, 0.6, (-20.0 + k * 8.0, QUAY_Y - 0.6, 0.3), mat("#2A2A2E", rough=0.5), None,
                 verts=10, coll=coll)
    # small rowing boats on the water
    for k, (x, y) in enumerate(((-12.0, 14.0), (-4.0, 18.0), (40.0, 12.6))):
        b = empty(f"{P}m_boat{k}", (x, y, SEA_Z), None, coll)
        b.rotation_euler = (0, 0, D(10 + 40 * k))
        box(f"{P}m_boat{k}_h", (3.8, 1.4, 0.6), (0, 0, 0.1), wood(["#2E5A8A", "#A8322A", "#3A7A4A"][k], pscale=0.3),
            b, bevel=0.15, coll=coll)
        box(f"{P}m_boat{k}_in", (3.4, 1.1, 0.1), (0, 0, 0.36), wood("#C89A62"), b, bevel=0.02, coll=coll)


def market(coll):
    market_ground(coll)
    market_town(coll)
    steamer(coll)
    K.clouds(coll, center=(0.0, 100.0), seed=3, n=16, rmin=280, rmax=600, zmin=120, zmax=220)
    PR.bird_flock(f"{P}m_birds", (10.0, 40.0, 26.0), coll, n=5, seed=4, speed=(0.12, 0.04), f_end=600)


# =============================================================================== the jungle path (1850)
def path_x(y):
    """x of the path's middle at y (polyline PATH)."""
    for (x0, y0), (x1, y1) in zip(PATH, PATH[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            t = ss(t) * 0.5 + t * 0.5
            return x0 + (x1 - x0) * t
    return PATH[0][0] if y < PATH[0][1] else PATH[-1][0]


def jungle_z(x, y):
    """The path comes down a long green hill from the north; it is flat south of y = 4."""
    hill = 0.0 if y < 4.0 else 30.0 * ss((y - 4.0) / 190.0) + 6.0 * ss((y - 4.0) / 40.0)
    side = 7.0 * ss((abs(x - path_x(y)) - 9.0) / 50.0)
    return hill + side + 0.6 * math.sin(x * 0.21 + y * 0.13) * ss((abs(x - path_x(y)) - 4.0) / 6.0)


def jungle_ground(coll):
    grid(f"{P}j_land", JX - 160.0, JX + 160.0, -60.0, 220.0, 2.5, 2.5, jungle_z,
         mat("#4A7A36", rough=0.95, noise=0.22), coll)
    # the muddy path: a ribbon 2.6 m wide lying on the ground
    v, f = [], []
    y = PATH[0][1]
    k = 0
    while y <= PATH[-1][1]:
        x = path_x(y)
        w = 1.3 + 0.2 * math.sin(y * 0.3)
        for dx in (-w, 0.0, w):
            v.append((x + dx, y, jungle_z(x + dx, y) + 0.03))
        if k:
            a = (k - 1) * 3
            f.append((a, a + 1, a + 4, a + 3))
            f.append((a + 1, a + 2, a + 5, a + 4))
        k += 1
        y += 1.0
    me = bpy.data.meshes.new(f"{P}j_path")
    me.from_pydata(v, [], f)
    me.update()
    ob = bpy.data.objects.new(f"{P}j_path", me)
    me.materials.append(mat("#7A5A3A", rough=0.95, noise=0.25))
    _link(ob, coll)


def jungle_plants(coll):
    r = random.Random(17)
    # near plants along the path (both sides), the hero part at the bottom
    k = 0
    y = -14.0
    while y < 70.0:
        for side in (-1, 1):
            px = path_x(y)
            d = r.uniform(2.6, 6.5)
            x = px + side * d
            z = jungle_z(x, y)
            kind = r.random()
            nm = f"{P}j_pl{k}"
            if kind < 0.3:
                palm(nm, (x, y, z), coll, s=r.uniform(0.9, 1.25), seed=k, nuts=False)
                _near(nm, x, y, 1.0)
            elif kind < 0.55:
                banana(nm, (x, y, z), coll, s=r.uniform(0.9, 1.2), seed=k)
                _near(nm, x, y, 1.6)
            elif kind < 0.8:
                bigleaf(nm, (x, y, z), coll, s=r.uniform(0.9, 1.4), seed=k)
                _near(nm, x, y, 1.2)
            else:
                fern(nm, (x, y, z), coll, s=r.uniform(0.9, 1.3), seed=k)
                _near(nm, x, y, 1.0)
            k += 1
        y += r.uniform(3.0, 5.0) if y < 20 else r.uniform(5.0, 8.0)
    # the dense jungle behind (merged: trunks, crowns, palm stars)
    tr = Geo()
    cr = [Geo(), Geo(), Geo()]
    for j in range(900):
        y = r.uniform(-50, 215)
        side = r.choice([-1, 1])
        x = path_x(y) + side * r.uniform(7.0, 150.0)
        z = jungle_z(x, y)
        s = r.uniform(0.8, 1.6)
        if r.random() < 0.45:
            tr.prism(x, y, z - 0.5, 0.22 * s, 7.0 * s, n=5, r_top=0.14 * s)
            cr[j % 3].cone(x, y, z + 6.2 * s, 3.0 * s, 1.0 * s, n=7, a0=r.uniform(0, 1))
        else:
            tr.prism(x, y, z - 0.5, 0.35 * s, 5.0 * s, n=5, r_top=0.25 * s)
            cr[j % 3].prism(x, y, z + 3.6 * s, 3.2 * s, 3.4 * s, n=8, r_top=2.0 * s)
            cr[(j + 1) % 3].prism(x, y, z + 6.6 * s, 2.2 * s, 1.4 * s, n=8, r_top=0.6 * s)
    tr.obj(f"{P}j_trunks", mat("#6A5A40", rough=0.9), coll, shadow=False)
    for i, g in enumerate(cr):
        g.obj(f"{P}j_crowns{i}", mat(["#2E7032", "#3E8A3A", "#246028"][i], rough=0.9, noise=0.15), coll)
    # vines hanging from a few big trees near the path bottom, rocks
    for k, (dx, y) in enumerate(((-7.0, 4.0), (7.5, 10.0), (-8.0, 18.0), (8.0, -8.0))):
        x = path_x(y) + dx
        z = jungle_z(x, y)
        nm = f"{P}j_bigtree{k}"
        PR.tree(nm, (x, y, z), coll, kind="oak", s=1.5, seed=k + 2)
        _near(nm, x, y, 2.4)
        for j in range(4):
            PR.tube(f"{nm}_vine{j}", (x + r.uniform(-1.5, 1.5), y + r.uniform(-1.5, 1.5), z + 6.0),
                    (x + r.uniform(-1.8, 1.8), y + r.uniform(-1.8, 1.8), z + r.uniform(1.0, 3.0)), 0.035,
                    mat("#4A6A2A", rough=0.8), None, coll, verts=5)
    for k in range(10):
        y = r.uniform(-12, 30)
        x = path_x(y) + r.choice([-1, 1]) * r.uniform(1.8, 3.0)
        sp = sphere(f"{P}j_rock{k}", r.uniform(0.25, 0.5), (x, y, jungle_z(x, y)), mat("#8A8478", rough=0.9), None,
                    segs=8, coll=coll)
        sp.scale = (1.3, 1.0, 0.6)


def signpost(coll):
    """The KALIFORNIEN signpost: a rough wooden post, the arrow board (one-sided, points east), a smaller blank
    plank below."""
    x, y = SIGN
    root = empty(f"{P}j_sign", (x, y, jungle_z(x, y)), None, coll)
    box(f"{P}j_sign_post", (0.16, 0.16, 2.9), (0, 0.1, 1.45), wood(WOOD_D), root, bevel=0.01, coll=coll)
    d = decal(f"{P}j_sign_d", f"{P}sign_kalif.png", (2.2, 0.6), (0.0, -0.0, SIGN_Z), root, coll=coll, rough=0.75)
    one_sided(d)
    box(f"{P}j_sign_nail", (0.06, 0.04, 0.06), (0.0, -0.03, SIGN_Z), mat("#3A3A3E", metal=0.6), root, bevel=0,
        coll=coll)
    box(f"{P}j_sign_low", (0.9, 0.05, 0.22), (-0.35, 0.02, 1.55), wood("#9A7048"), root, rot=(0, D(6), 0), bevel=0.01,
        coll=coll)
    return root


def jungle(coll):
    jungle_ground(coll)
    jungle_plants(coll)
    signpost(coll)
    _near(f"{P}j_sign", SIGN[0], SIGN[1], 0.6)
    for k in range(6):
        PR.mountain(f"{P}j_mtn{k}", (JX + math.cos(k * 1.05) * 420.0, 120.0 + math.sin(k * 1.05) * 420.0, -4.0),
                    140.0, 90.0, "#3E7A3A", coll, seed=k + 20)
    K.clouds(coll, center=(JX, 60.0), seed=13, n=16, rmin=260, rmax=560, zmin=110, zmax=200)
    PR.bird_flock(f"{P}j_birds", (JX + 10.0, 60.0, 30.0), coll, n=5, seed=12, speed=(0.1, 0.05), f_end=600)


def procession(name, f0, f1, ys, speed=1.0, seed=1, coll=None):
    """Tiny far gold diggers walking down the hill path towards the camera (3 blocks each + a bedroll), for the
    long views: ys = their y positions at f0 (far up the path); they walk south at `speed` m/s."""
    r = random.Random(seed)
    out = []
    cols = ["#B8322A", "#3A5A8A", "#4A7A4A", "#8A8A86", "#C8A86A"]
    for k, y0 in enumerate(ys):
        g = empty(f"{name}{k}", (path_x(y0), y0, jungle_z(path_x(y0), y0)), None, coll)
        box(f"{name}{k}_legs", (0.36, 0.2, 0.7), (0, 0, 0.35), mat("#5A4A3A", rough=0.9), g, bevel=0.02, coll=coll)
        box(f"{name}{k}_body", (0.5, 0.3, 0.6), (0, 0, 1.0), mat(r.choice(cols), rough=0.85), g, bevel=0.03, coll=coll)
        box(f"{name}{k}_head", (0.34, 0.3, 0.32), (0, 0, 1.48), mat("#E0AC84", rough=0.6), g, bevel=0.04, coll=coll)
        cylinder(f"{name}{k}_roll", 0.1, 0.5, (0, 0.2, 1.2), mat("#7A6A4A", rough=0.9), g, rot=(0, D(90), 0), verts=8,
                 coll=coll)
        f = f0
        y = y0
        while f <= f1 + 30:
            x = path_x(y) + 0.5 * math.sin(k * 1.7)
            key(g, f, loc=(x, y, jungle_z(x, y) + 0.05 + (0.04 if (f // 6) % 2 else 0.0)), rot=(0, 0, 0))
            y -= speed * 6.0 / 24.0
            f += 6
        out.append(g)
    return out


# =============================================================================== the canal construction site (1906)
TERR = [(14.0, 0.0), (17.0, 5.0), (23.0, 5.0), (26.0, 10.0), (32.0, 10.0), (35.0, 15.0), (41.0, 15.0), (44.0, 20.0),
        (50.0, 20.0), (54.0, 26.0), (90.0, 30.0), (200.0, 44.0)]


def canal_z(x, y):
    d = abs(x - CX)
    z = 0.0
    if d > TERR[0][0]:
        z = TERR[-1][1]
        for (d0, z0), (d1, z1) in zip(TERR, TERR[1:]):
            if d0 <= d <= d1:
                z = z0 + (z1 - z0) * (d - d0) / (d1 - d0)
                break
    if y > FACE_Y:                                                       # the unexcavated face
        z = max(z, min(24.0, (y - FACE_Y) * 1.3))
    if y < -120.0:
        z = max(z, min(26.0, (-120.0 - y) * 0.5))
    return z


def canal_ground(coll):
    grid(f"{P}c_land", CX - 160.0, CX + 160.0, -170.0, 240.0, 1.5, 4.0, canal_z,
         mat(CLAY, rough=0.95, noise=0.25), coll)
    # green jungle on top of the cut (above the terraces)
    for sx in (-1, 1):
        x0, x1 = (CX + 56.0, CX + 160.0) if sx > 0 else (CX - 160.0, CX - 56.0)
        grid(f"{P}c_top{sx}", x0, x1, -170.0, 240.0, 4.0, 4.0, lambda x, y: canal_z(x, y) + 0.08,
             mat("#4E7E3A", rough=0.95, noise=0.2), coll)
    for i in range(3):
        for j in range(4):
            decal(f"{P}c_clay{i}_{j}", f"{P}clay.png", (12.0, 12.0), (CX - 12.0 + i * 12.0, FACE_Y - 18.0 - j * 12.0,
                                                                      0.012),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.95)
    # rails: the dump train's track and the shovel's track (merged sleepers)
    sl = Geo()
    rl = Geo()
    for tx_, y0, y1 in ((TRACK_X, -160.0, FACE_Y - 1.0), (SHOVEL[0], SHOVEL[1] - 20.0, SHOVEL[1] + 6.0)):
        y = y0
        while y < y1:
            sl.box(tx_, y, 0.0, 2.4, 0.24, 0.12)
            y += 0.8
        for dx in (-0.72, 0.72):
            rl.box(tx_ + dx, (y0 + y1) / 2, 0.12, 0.08, y1 - y0, 0.12)
    sl.obj(f"{P}c_sleepers", mat("#5A4630", rough=0.9), coll)
    rl.obj(f"{P}c_rails", mat("#6A6A70", rough=0.35, metal=0.7), coll)
    # far jungle on the rims (merged)
    r = random.Random(23)
    tr, cr = Geo(), [Geo(), Geo()]
    for k in range(500):
        sx = r.choice([-1, 1])
        x = CX + sx * r.uniform(60.0, 158.0)
        y = r.uniform(-160.0, 230.0)
        z = canal_z(x, y)
        s = r.uniform(0.8, 1.5)
        tr.prism(x, y, z - 0.4, 0.25 * s, 6.0 * s, n=5, r_top=0.15 * s)
        cr[k % 2].prism(x, y, z + 4.0 * s, 2.8 * s, 3.4 * s, n=7, r_top=1.4 * s)
    for k in range(160):                                                 # on the face (north)
        x = CX + r.uniform(-60.0, 60.0)
        y = r.uniform(FACE_Y + 22.0, 230.0)
        z = canal_z(x, y)
        s = r.uniform(0.8, 1.4)
        tr.prism(x, y, z - 0.4, 0.25 * s, 6.0 * s, n=5, r_top=0.15 * s)
        cr[k % 2].cone(x, y, z + 5.0 * s, 2.8 * s, 1.4 * s, n=7)
    tr.obj(f"{P}c_trunks", mat("#6A5A40", rough=0.9), coll, shadow=False)
    cr[0].obj(f"{P}c_crowns0", mat("#3E7A36", rough=0.9, noise=0.15), coll, shadow=False)
    cr[1].obj(f"{P}c_crowns1", mat("#4E8A3E", rough=0.9, noise=0.15), coll, shadow=False)


def shovel(coll):
    """The steam shovel (faces +Y): a car on rail trucks, the cab house with its stack, the open front deck, the
    A-frame, the boom on a swing pivot (pa_shovel_swing, rot z), the dipper stick (pa_shovel_stickpiv, rot x) and
    the bucket with its load (pa_shovel_load) and door (pa_shovel_door)."""
    sx, sy = SHOVEL
    root = empty(f"{P}shovel", (sx, sy, 0.0), None, coll)
    iron = mat("#3A3C42", rough=0.45, metal=0.5)
    body = mat("#4A4E58", rough=0.5, metal=0.3)
    house = mat("#6A5A48", rough=0.8, pattern="planks", pscale=0.4)
    for sy_ in (-3.0, 3.0):
        for sx_ in (-1.3, 1.3):
            box(f"{P}sh_truck{sy_}{sx_}", (0.4, 1.6, 0.7), (sx_, sy_, 0.4), iron, root, bevel=0.05, coll=coll)
            for j in (-0.5, 0.5):
                cylinder(f"{P}sh_wheel{sy_}{sx_}{j}", 0.36, 0.2, (sx_ * 1.12, sy_ + j, 0.38), iron, root,
                         rot=(0, D(90), 0), verts=14, coll=coll)
    box(f"{P}sh_car", (3.0, 9.6, 0.8), (0, 0, 0.9), body, root, bevel=0.06, coll=coll)
    box(f"{P}sh_deck", (3.3, 9.8, 0.1), (0, 0, SHOVEL_DECK_Z - 0.05), mat("#5A5A60", rough=0.6, metal=0.4), root,
        bevel=0.02, coll=coll)
    box(f"{P}sh_house", (3.0, 5.2, 2.6), (0, -1.9, SHOVEL_DECK_Z + 1.3), house, root, bevel=0.05, coll=coll)
    box(f"{P}sh_roof", (3.5, 5.7, 0.16), (0, -1.9, SHOVEL_DECK_Z + 2.66), mat("#3A3A3E", rough=0.6), root, bevel=0.03,
        coll=coll)
    for sx_ in (-1, 1):
        box(f"{P}sh_win{sx_}", (0.06, 1.6, 0.9), (sx_ * 1.52, -0.8, SHOVEL_DECK_Z + 1.6), mat("#1E2228", rough=0.3),
            root, bevel=0.02, coll=coll)
    box(f"{P}sh_door", (1.4, 0.06, 2.0), (0, 0.72, SHOVEL_DECK_Z + 1.0), mat("#1E2228", rough=0.5), root, bevel=0.02,
        coll=coll)
    cylinder(f"{P}sh_stack", 0.26, 2.8, (0.7, -3.7, SHOVEL_DECK_Z + 3.9), iron, root, verts=12, coll=coll)
    cylinder(f"{P}sh_tank", 0.9, 2.6, (0, -4.0, SHOVEL_DECK_Z + 1.3), iron, root, rot=(0, D(90), 0), verts=16,
             coll=coll)
    # the A-frame over the boom foot
    for sx_ in (-1, 1):
        PR.tube(f"{P}sh_aframe{sx_}", (sx_ * 1.3, 4.5, SHOVEL_DECK_Z), (0.0, 4.2, SHOVEL_DECK_Z + 4.6), 0.1, iron, root,
                coll, verts=8)
        PR.tube(f"{P}sh_stay{sx_}", (sx_ * 1.2, -1.0, SHOVEL_DECK_Z + 2.7), (0.0, 4.2, SHOVEL_DECK_Z + 4.6), 0.05, iron,
                root, coll, verts=6)
    # front deck rail (Roosevelt stands inside it)
    for k in range(4):
        box(f"{P}sh_rp{k}", (0.05, 0.05, 1.0), (1.6, 0.9 + k * 1.2, SHOVEL_DECK_Z + 0.5), iron, root, bevel=0,
            coll=coll)
    box(f"{P}sh_rtop", (0.05, 3.7, 0.05), (1.6, 2.7, SHOVEL_DECK_Z + 1.0), iron, root, bevel=0, coll=coll)
    # the boom, the stick, the bucket
    sw = empty(f"{P}shovel_swing", (0.0, 4.7, SHOVEL_DECK_Z + 0.1), root, coll)
    arm = empty(f"{P}shovel_arm", (0, 0, 0), sw, coll)
    arm.rotation_euler = (D(50), 0, 0)
    for sx_ in (-1, 1):
        box(f"{P}sh_boom{sx_}", (0.18, 8.8, 0.6), (sx_ * 0.22, 4.4, 0), mat("#4A4E58", rough=0.5, metal=0.3,
                                                                      pattern="punched", pscale=0.3),
            arm, bevel=0.03, coll=coll)
    cylinder(f"{P}sh_sheave", 0.4, 0.3, (0, 8.8, 0), iron, arm, rot=(0, D(90), 0), verts=14, coll=coll)
    stp = empty(f"{P}shovel_stickpiv", (0, 4.0, -0.3), arm, coll)
    stp.rotation_euler = (D(-20), 0, 0)
    box(f"{P}sh_stick", (0.3, 0.32, 5.8), (0, 0, -2.6), mat("#8A6A3A", rough=0.7), stp, bevel=0.03, coll=coll)
    bk = empty(f"{P}shovel_bucket", (0, 0, -5.6), stp, coll)
    box(f"{P}sh_bucket", (1.6, 1.3, 1.4), (0, 0.2, 0), iron, bk, bevel=0.08, coll=coll)
    for k in range(5):
        box(f"{P}sh_tooth{k}", (0.12, 0.3, 0.12), (-0.6 + k * 0.3, 0.9, -0.55), mat("#8A8A90", metal=0.7), bk,
            bevel=0.02, coll=coll)
    box(f"{P}shovel_door", (1.5, 1.2, 0.08), (0, 0.2, -0.72), iron, bk, bevel=0.02, coll=coll)
    box(f"{P}shovel_load", (1.3, 1.1, 0.5), (0, 0.2, 0.62), mat("#9A6A40", rough=0.95, noise=0.3), bk, bevel=0.15,
        coll=coll)
    return root


def car_y(k):
    return CAR0_Y - k * CAR_STEP


def dump_train(coll):
    """Four flat dump cars (side boards, loaded with clay heaps pa_car{k}_load) and a small tank locomotive at the
    south end (faces -Y)."""
    iron = mat("#2E3036", rough=0.45, metal=0.5)
    for k in range(4):
        y = car_y(k)
        c = empty(f"{P}car{k}", (TRACK_X, y, 0.0), None, coll)
        box(f"{P}car{k}_base", (2.6, 6.0, 0.4), (0, 0, 0.9), wood("#6A4A2E", pscale=0.4), c, bevel=0.03, coll=coll)
        for sx_ in (-1, 1):
            box(f"{P}car{k}_side{sx_}", (0.08, 6.0, 0.9), (sx_ * 1.3, 0, 1.55), wood("#7A5434", pscale=0.4), c,
                bevel=0.02, coll=coll)
            for sy_ in (-1, 1):
                cylinder(f"{P}car{k}_w{sx_}{sy_}", 0.36, 0.18, (sx_ * 0.72, sy_ * 2.0, 0.38), iron, c,
                         rot=(0, D(90), 0), verts=12, coll=coll)
        ld = box(f"{P}car{k}_load", (2.3, 5.4, 1.2), (0, 0, 1.4), mat("#A8784A", rough=0.95, noise=0.3), c,
                 bevel=0.4, coll=coll)
        _near(f"{P}car{k}", TRACK_X, y, 3.0)
    y = car_y(3) - CAR_STEP / 2 - 4.0
    lo = empty(f"{P}loco", (TRACK_X, y, 0.0), None, coll)
    blk = mat("#22242A", rough=0.4, metal=0.4)
    box(f"{P}lo_frame", (2.4, 8.0, 0.4), (0, 0, 0.9), blk, lo, bevel=0.03, coll=coll)
    cylinder(f"{P}lo_boiler", 0.95, 5.0, (0, -1.4, 2.0), blk, lo, rot=(D(90), 0, 0), verts=18, coll=coll)
    box(f"{P}lo_cab", (2.5, 2.6, 2.8), (0, 2.4, 2.5), mat("#3A3C44", rough=0.5), lo, bevel=0.05, coll=coll)
    box(f"{P}lo_cabroof", (2.8, 3.0, 0.15), (0, 2.4, 3.95), blk, lo, bevel=0.03, coll=coll)
    box(f"{P}lo_cabwin", (2.54, 1.0, 0.8), (0, 2.6, 3.0), mat("#1A1C20", rough=0.3), lo, bevel=0.02, coll=coll)
    cylinder(f"{P}lo_stack", 0.3, 1.4, (0, -3.4, 3.4), blk, lo, verts=12, coll=coll)
    cone(f"{P}lo_stacktop", 0.5, 0.4, (0, -3.4, 4.2), blk, lo, rot=(D(180), 0, 0), verts=12, coll=coll)
    sphere(f"{P}lo_dome", 0.42, (0, -0.8, 3.0), mat("#B8902A", rough=0.3, metal=0.8), lo, segs=10, coll=coll)
    box(f"{P}lo_tank", (2.4, 3.2, 1.2), (0, -1.2, 1.7), mat("#3A3C44", rough=0.5), lo, bevel=0.05, coll=coll)
    for sx_ in (-1, 1):
        for j in range(3):
            cylinder(f"{P}lo_w{sx_}{j}", 0.5, 0.18, (sx_ * 0.82, -2.4 + j * 1.9, 0.5), mat("#A8322A", rough=0.5), lo,
                     rot=(0, D(90), 0), verts=14, coll=coll)
    cone(f"{P}lo_cow", 1.2, 0.9, (0, -4.3, 0.55), mat("#A8322A", rough=0.5), lo, rot=(D(-90), 0, D(45)), verts=4,
         coll=coll)
    _near(f"{P}loco", TRACK_X, y, 4.0)


def canal_site(coll):
    shovel(coll)
    dump_train(coll)
    # the tool shed and a water tank on legs (west, on the floor of the cut)
    sh = empty(f"{P}c_shed", (CX - 9.0, FACE_Y - 26.0, 0.0), None, coll)
    box(f"{P}c_shed_b", (5.0, 4.0, 3.0), (0, 0, 1.5), wood("#8A6A48"), sh, bevel=0.04, coll=coll)
    hip_roof(f"{P}c_shed_r", (5.6, 4.6), 1.2, (0, 0, 3.0), mat("#6A6A70", rough=0.5, metal=0.4), sh, coll)
    box(f"{P}c_shed_door", (1.2, 0.1, 2.1), (0, -2.02, 1.05), wood(WOOD_D), sh, bevel=0.02, coll=coll)
    _near(f"{P}c_shed", CX - 9.0, FACE_Y - 26.0, 3.2)
    wt = empty(f"{P}c_wtank", (CX + 11.0, FACE_Y - 34.0, 0.0), None, coll)
    for k in range(4):
        a = D(45 + 90 * k)
        box(f"{P}c_wt_leg{k}", (0.24, 0.24, 6.0), (math.cos(a) * 1.4, math.sin(a) * 1.4, 3.0), wood(WOOD_D), wt, bevel=0,
            coll=coll)
    cylinder(f"{P}c_wt_tank", 1.9, 2.6, (0, 0, 7.3), wood("#7A5434", pscale=0.3), wt, verts=18, coll=coll)
    cone(f"{P}c_wt_cap", 2.1, 0.9, (0, 0, 9.05), mat("#4A4A50", rough=0.6), wt, verts=18, coll=coll)
    _near(f"{P}c_wtank", CX + 11.0, FACE_Y - 34.0, 2.4)
    # telegraph poles along the rims, tool piles, wheelbarrows
    for sx_ in (-1, 1):
        for k in range(8):
            y = -100.0 + k * 34.0
            x = CX + sx_ * 58.0
            z = canal_z(x, y)
            box(f"{P}c_pole{sx_}_{k}", (0.24, 0.24, 8.0), (x, y, z + 4.0), wood(WOOD_D), None, bevel=0, coll=coll)
            box(f"{P}c_polex{sx_}_{k}", (1.6, 0.14, 0.14), (x, y, z + 7.5), wood(WOOD_D), None, bevel=0, coll=coll)
    r = random.Random(31)
    for k in range(8):
        x = CX + r.uniform(-11.0, 4.0)
        y = r.uniform(FACE_Y - 40.0, FACE_Y - 16.0)
        b = empty(f"{P}c_barrow{k}", (x, y, 0.0), None, coll)
        b.rotation_euler = (0, 0, r.uniform(0, 6.28))
        box(f"{P}c_barrow{k}_t", (0.7, 1.0, 0.36), (0, 0, 0.55), mat("#5A5A60", metal=0.5, rough=0.5), b, bevel=0.06,
            coll=coll)
        cylinder(f"{P}c_barrow{k}_w", 0.2, 0.08, (0, -0.6, 0.2), mat("#2A2A2E"), b, rot=(0, D(90), 0), verts=10,
                 coll=coll)
        for sx_ in (-1, 1):
            box(f"{P}c_barrow{k}_h{sx_}", (0.05, 1.2, 0.05), (sx_ * 0.28, 0.5, 0.5), wood(WOOD), b, rot=(D(-12), 0, 0),
                bevel=0, coll=coll)
        _near(f"{P}c_barrow{k}", x, y, 0.8)
    # dirt heaps and rocks on the floor
    for k in range(10):
        x = CX + r.uniform(-12.0, 12.0)
        y = r.uniform(FACE_Y - 60.0, FACE_Y - 2.0)
        if abs(x - TRACK_X) < 2.0 or abs(x - SHOVEL[0]) < 2.6:
            continue
        sp = sphere(f"{P}c_heap{k}", r.uniform(0.6, 1.2), (x, y, 0.0), mat("#A8784A", rough=0.95, noise=0.3), None,
                    segs=10, coll=coll)
        sp.scale = (1.4, 1.2, 0.6)
        _near(f"{P}c_heap{k}", x, y, 1.2)
    # Gold Hill (east) and the hills around
    PR.mountain(f"{P}c_goldhill", (CX + 140.0, FACE_Y + 70.0, 20.0), 90.0, 70.0, "#4E7A3A", coll, seed=5)
    for k in range(7):
        a = k * 0.9
        PR.mountain(f"{P}c_mtn{k}", (CX + math.cos(a) * 460.0, math.sin(a) * 460.0, 0.0), 160.0, 110.0, "#3E7036",
                    coll, seed=k + 40)


def canal(coll):
    canal_ground(coll)
    canal_site(coll)
    K.clouds(coll, center=(CX, 0.0), seed=21, n=16, rmin=280, rmax=600, zmin=130, zmax=230)
    PR.bird_flock(f"{P}c_birds", (CX - 10.0, 10.0, 40.0), coll, n=4, seed=21, speed=(0.1, 0.05), f_end=600)


def shovel_pose(f, swing=0.0, stick=-10.0, door=False, load=True):
    """Keys the steam shovel at frame f: swing (deg, negative = towards the train on the east), stick (deg, the
    dipper stick: -10 the bucket at the foot of the face, +40 raised, +32 over the first car when swung -88), door
    open or not, load in the bucket or not."""
    O = bpy.data.objects
    key(O[f"{P}shovel_swing"], f, rot=(0, 0, D(swing)))
    key(O[f"{P}shovel_stickpiv"], f, rot=(D(stick), 0, 0))
    key(O[f"{P}shovel_door"], f, rot=(D(-70 if door else 0), 0, 0))
    key_visible(O[f"{P}shovel_load"], max(1, f), load)


def shovel_cycle(f0, f1, phase=0, period=72):
    """The shovel digs into the face, lifts the bucket full of clay, swings east over the first dump car, opens the
    door (the clay falls into the car: its heap grows), swings back. Returns the frames where the door opens."""
    dumps = []
    f = f0 - phase
    shovel_pose(max(1, f0 - 1), 0.0, -10.0, load=False)
    while f < f1 + period:
        pts = [(0, 0.0, -10.0, False, False), (int(period * 0.25), 0.0, 40.0, False, True),
               (int(period * 0.5), -88.0, 32.0, False, True), (int(period * 0.58), -88.0, 32.0, True, False),
               (int(period * 0.75), -88.0, 28.0, True, False), (period, 0.0, -10.0, False, False)]
        for df, swg, stk, door, ld in pts:
            if f + df >= 1:
                shovel_pose(f + df, swg, stk, door, ld)
        fd = f + int(period * 0.58)
        if fd >= 1:
            dumps.append(fd)
        f += period
    O = bpy.data.objects
    for ob in (O[f"{P}shovel_swing"], O[f"{P}shovel_stickpiv"]):
        smooth(ob)
    return dumps


def car_load(k, f, frac):
    """The clay heap of dump car k at frame f (frac 0 = empty, 1 = full)."""
    ob = bpy.data.objects[f"{P}car{k}_load"]
    key(ob, f, loc=(0, 0, 0.95 + 0.45 * frac), scale=(max(0.05, 0.6 + 0.4 * frac), max(0.05, 0.6 + 0.4 * frac),
                                                       max(0.02, frac)))
    key_visible(ob, max(1, f), frac > 0.02)


# =============================================================================== the finished canal
def water_z(x, y):
    d = abs(x - WX)
    if d < 34.0:
        return -3.0
    return 1.0 + 30.0 * ss((d - 40.0) / 90.0) + 8.0 * math.sin(y * 0.02 + x * 0.013) * ss((d - 50.0) / 40.0) + \
        40.0 * ss((d - 160.0) / 200.0)


def finished_canal(coll):
    grid(f"{P}w_land", WX - 420.0, WX + 420.0, -500.0, 700.0, 10.0, 10.0, water_z,
         mat("#4E8A3E", rough=0.95, noise=0.2), coll)
    box(f"{P}w_water", (80.0, 1300.0, 0.2), (WX, 100.0, WATER_Z - 0.1), mat("#2A7A8A", rough=0.12, spec=0.7,
                                                                         noise=0.06),
        None, bevel=0, coll=coll)
    for sx in (-1, 1):                                                   # the concrete banks
        box(f"{P}w_bank{sx}", (4.0, 1300.0, 3.0), (WX + sx * 34.0, 100.0, -1.0), mat("#C8C0B0", rough=0.9, noise=0.1),
            None, bevel=0.05, coll=coll)
    # the lock walls further north (two chambers), the gates
    lm = mat("#D4CCBC", rough=0.9, noise=0.1, pattern="bricks", pscale=2.0, mortar="#A89E8C")
    for k, dx in enumerate((-20.0, 0.0, 20.0)):
        box(f"{P}w_lockwall{k}", (4.0, 260.0, 8.0), (WX + dx, 330.0, 2.0), lm, None, bevel=0.05, coll=coll)
    for k, y in enumerate((200.0, 330.0, 460.0)):
        for sx in (-1, 1):
            box(f"{P}w_gate{k}{sx}", (16.0, 1.2, 7.0), (WX + sx * 10.0, y, 1.6), mat("#5A5A60", rough=0.5, metal=0.5),
                None, bevel=0.05, coll=coll)
    # palms and trees on the banks and hills (merged)
    r = random.Random(51)
    tr, cr = Geo(), [Geo(), Geo()]
    for k in range(900):
        sx = r.choice([-1, 1])
        x = WX + sx * r.uniform(40.0, 400.0)
        y = r.uniform(-480.0, 680.0)
        z = water_z(x, y)
        s = r.uniform(1.0, 2.0)
        tr.prism(x, y, z - 0.4, 0.3 * s, 6.0 * s, n=5, r_top=0.18 * s)
        cr[k % 2].prism(x, y, z + 4.0 * s, 3.4 * s, 3.4 * s, n=7, r_top=1.6 * s)
    tr.obj(f"{P}w_trunks", mat("#6A5A40", rough=0.9), coll, shadow=False)
    cr[0].obj(f"{P}w_crowns0", mat("#3E7A36", rough=0.9, noise=0.15), coll, shadow=False)
    cr[1].obj(f"{P}w_crowns1", mat("#4E8A3E", rough=0.9, noise=0.15), coll, shadow=False)
    steamship(f"{P}ship", (WX - 8.0, -60.0, WATER_Z), coll)
    for k in range(6):
        a = k * 1.1
        PR.mountain(f"{P}w_mtn{k}", (WX + math.cos(a) * 800.0, 100.0 + math.sin(a) * 800.0, 0.0), 260.0, 160.0,
                    "#3E7036", coll, seed=k + 60)
    K.clouds(coll, center=(WX, 100.0), seed=31, n=18, rmin=300, rmax=700, zmin=140, zmax=260)


def steamship(name, loc, coll):
    """A steamship of 1914 (bow towards +Y): a black hull, white superstructure, one tall buff funnel, two masts,
    no flags."""
    root = empty(name, loc, None, coll)
    hull = mat("#24262C", rough=0.5)
    white = mat("#E8E4DA", rough=0.7)
    box(f"{name}_hull", (7.0, 34.0, 4.0), (0, 0, 0.8), hull, root, bevel=0.3, coll=coll)
    box(f"{name}_bow", (5.0, 5.0, 4.0), (0, 17.0, 0.8), hull, root, rot=(0, 0, D(45)), bevel=0.3, coll=coll)
    box(f"{name}_red", (7.1, 34.1, 0.6), (0, 0, -0.9), mat("#A8322A", rough=0.6), root, bevel=0.05, coll=coll)
    box(f"{name}_deck", (6.6, 36.0, 0.1), (0, 0.6, 2.82), wood("#B89060", pscale=0.4), root, bevel=0, coll=coll)
    box(f"{name}_super", (5.0, 12.0, 2.6), (0, -2.0, 4.2), white, root, bevel=0.05, coll=coll)
    box(f"{name}_bridge", (6.0, 3.0, 2.0), (0, 3.4, 6.4), white, root, bevel=0.05, coll=coll)
    cylinder(f"{name}_funnel", 1.1, 6.0, (0, -2.4, 8.4), mat("#C89A50", rough=0.5), root, verts=16, coll=coll)
    cylinder(f"{name}_ftop", 1.12, 1.0, (0, -2.4, 11.0), mat("#1E1E22", rough=0.5), root, verts=16, coll=coll)
    for k, y in enumerate((12.0, -12.0)):
        cylinder(f"{name}_mast{k}", 0.16, 12.0, (0, y, 8.8), wood(WOOD_D), root, verts=8, coll=coll)
    for k in range(8):
        box(f"{name}_win{k}", (0.06, 0.7, 0.6), (2.52, -7.0 + k * 1.4, 4.3), mat("#2A3A4A", rough=0.2), root,
            bevel=0.02, coll=coll)
    return root


def ship_sail(name, f0, f1, p0, p1, z=WATER_Z, bob=0.06):
    """A ship sails steadily from p0 to p1 (x, y), a gentle bob."""
    ob = bpy.data.objects[name]
    n = max(1, f1 - f0)
    rz = math.atan2(-(p1[0] - p0[0]), p1[1] - p0[1])
    f = f0
    while f <= f1 + 30:
        t = (f - f0) / n
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        key(ob, f, loc=(x, y, z + bob * math.sin(f * 0.12)), rot=(D(0.6) * math.sin(f * 0.09), 0, rz))
        f += 6
    smooth(ob)


# =============================================================================== the city street (1906)
def shopfront(name, x, k, coll, sign=None, sign_size=(2.4, 0.5), awning="#2E6A4A"):
    """A city building of 1906 (8 m wide, front at FRONT_Y facing -Y): a ground floor shop front (big windows, a
    door, a fascia board with an optional one-sided sign), the brick facade above (decal pa_city{k})."""
    root = empty(name, (x, FRONT_Y, 0.0), None, coll)
    col = ["#B8643E", "#C8A47A", "#9A5A48", "#D8C4A0"][k % 4]
    box(f"{name}_body", (8.0, 12.0, 15.0), (0, 6.0, 7.5), mat(col, rough=0.9, noise=0.1), root, bevel=0.03, coll=coll)
    decal(f"{name}_facade", f"{P}city{k % 4}.png", (7.9, 10.0), (0, -0.02, 9.6), root, coll=coll, rough=0.85)
    box(f"{name}_cornice", (8.4, 0.8, 0.5), (0, -0.2, 14.8), mat("#D8CCB4", rough=0.8), root, bevel=0.04, coll=coll)
    box(f"{name}_fascia", (8.0, 0.3, 0.9), (0, -0.15, 4.15), mat("#2A3A34", rough=0.6), root, bevel=0.02, coll=coll)
    box(f"{name}_ground", (8.0, 0.2, 3.7), (0, -0.05, 1.85), mat("#3A3430", rough=0.6), root, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_win{sx}", (2.8, 0.1, 2.4), (sx * 2.2, -0.14, 1.9), mat("#3A4A58", rough=0.08, spec=0.9), root,
            bevel=0.02, coll=coll)
    box(f"{name}_door", (1.2, 0.1, 2.6), (0, -0.14, 1.3), wood(WOOD_D), root, bevel=0.02, coll=coll)
    for j in range(8):
        box(f"{name}_awn{j}", (1.0, 1.6, 0.05), (-3.5 + j * 1.0, -0.9, 3.4), mat(awning if j % 2 else "#F2ECDC",
                                                                               rough=0.8),
            root, rot=(D(-16), 0, 0), bevel=0, coll=coll)
    if sign:
        d = decal(f"{name}_sign", sign, sign_size, (0, -0.32, 4.15), root, coll=coll, rough=0.6)
        one_sided(d)
    return root


def hat_shop(coll):
    """The hat shop: one big lit display window with hats on stands (straw hats, a few bowlers), the PANAMAHUT sign
    on the fascia, a striped awning."""
    x, y = SHOP
    root = empty(f"{P}s_shop", (x, y, 0.0), None, coll)
    box(f"{P}s_shop_body", (8.0, 12.0, 15.0), (0, 6.0, 7.5), mat("#C8A47A", rough=0.9, noise=0.1), root, bevel=0.03,
        coll=coll)
    decal(f"{P}s_shop_facade", f"{P}city1.png", (7.9, 10.0), (0, -0.02, 9.6), root, coll=coll, rough=0.85)
    box(f"{P}s_shop_cornice", (8.4, 0.8, 0.5), (0, -0.2, 14.8), mat("#D8CCB4", rough=0.8), root, bevel=0.04,
        coll=coll)
    box(f"{P}s_shop_fascia", (8.0, 0.3, 0.9), (0, -0.15, 4.15), mat("#1E3A2E", rough=0.6), root, bevel=0.02,
        coll=coll)
    d = decal(f"{P}s_shop_sign", f"{P}sign_panamahut.png", (3.6, 0.7), (0, -0.32, 4.15), root, coll=coll, rough=0.6)
    one_sided(d)
    # the window frame, the room behind the glass (lit), stands with hats
    fm = mat("#2A2420", rough=0.5)
    box(f"{P}s_shop_frameL", (0.3, 0.3, 3.7), (-3.85, -0.1, 1.85), fm, root, bevel=0.02, coll=coll)
    box(f"{P}s_shop_frameR", (0.3, 0.3, 3.7), (3.85, -0.1, 1.85), fm, root, bevel=0.02, coll=coll)
    box(f"{P}s_shop_sill", (7.4, 0.5, 0.5), (-0.6, -0.1, 0.25), fm, root, bevel=0.02, coll=coll)
    box(f"{P}s_shop_door", (1.1, 0.12, 2.6), (3.0, 0.0, 1.3), wood(WOOD_D), root, bevel=0.02, coll=coll)
    box(f"{P}s_shop_room", (6.6, 2.4, 0.1), (-0.8, 1.2, 0.5), wood("#C8A070", pscale=0.4), root, bevel=0, coll=coll)
    box(f"{P}s_shop_back", (6.6, 0.1, 3.4), (-0.8, 2.4, 2.2), mat("#E8DCC0", rough=0.8, emit="#FFE8C0",
                                                                  emit_strength=0.25), root, bevel=0, coll=coll)
    box(f"{P}s_shop_glass", (6.6, 0.03, 3.1), (-0.8, -0.08, 2.05), mat("#C8DCE8", rough=0.02, alpha=0.14, spec=1.0),
        root, bevel=0, coll=coll)
    for k in range(5):
        hx = -3.4 + k * 1.3
        hh = 0.9 + (k % 2) * 0.45
        cylinder(f"{P}s_stand{k}", 0.03, hh, (hx, 0.8, 0.55 + hh / 2), mat("#3A2A1A", rough=0.5), root, verts=8,
                 coll=coll)
        sphere(f"{P}s_standhead{k}", 0.16, (hx, 0.8, 0.55 + hh), mat("#D8CCB4", rough=0.6), root, segs=10, coll=coll)
        world_hat(f"{P}s_hat{k}", (hx, 0.8, 0.62 + hh), coll, rot=(D(-8), 0, D(10 * k - 20)), s=0.92, parent=root,
                  band=["#2A2420", "#6A2A2A", "#2A3A5A", "#2A2420", "#4A3A2A"][k])
    for k in range(3):                                                   # more hats on a shelf at the back
        world_hat(f"{P}s_shelfhat{k}", (-2.6 + k * 1.8, 2.15, 2.6), coll, rot=(D(80), 0, 0), s=0.7, parent=root)
    box(f"{P}s_shelf", (6.0, 0.4, 0.06), (-0.8, 2.1, 2.2), wood(WOOD), root, bevel=0, coll=coll)
    for j in range(8):
        box(f"{P}s_awn{j}", (1.0, 1.6, 0.05), (-3.5 + j * 1.0, -0.9, 3.4), mat("#A8322A" if j % 2 else "#F2ECDC",
                                                                             rough=0.8),
            root, rot=(D(-16), 0, 0), bevel=0, coll=coll)
    return root


def map_board(coll):
    """The map board on an easel (faces -Y): the map of Central and South America (pa_map.png, no names, the red
    dot at Panama) and the red route down to Ecuador on a pivot (pa_s_routepiv: scale z 0 -> 1 wipes it in from
    the top: route_wipe())."""
    x, y, z = MAPBOARD
    root = empty(f"{P}s_easel", (x, y, z), None, coll)
    wm = mat("#6A4424", rough=0.8)
    for sx in (-1, 1):
        box(f"{P}s_easel_leg{sx}", (0.08, 0.08, 2.7), (sx * 0.75, 0.12, 1.3), wm, root, rot=(D(-6), D(sx * -4), 0),
            bevel=0.01, coll=coll)
    box(f"{P}s_easel_back", (0.08, 0.08, 2.5), (0, 0.5, 1.2), wm, root, rot=(D(20), 0, 0), bevel=0.01, coll=coll)
    box(f"{P}s_easel_tray", (1.9, 0.18, 0.06), (0, -0.04, 1.1), wm, root, bevel=0.01, coll=coll)
    box(f"{P}s_easel_board", (1.8, 0.05, 1.4), (0, 0.0, 1.78), wm, root, bevel=0.01, coll=coll)
    d = decal(f"{P}s_map", f"{P}map.png", (1.6, 1.2), (0, -0.04, 1.78), root, coll=coll, rough=0.7)
    one_sided(d)
    piv = empty(f"{P}s_routepiv", (0, -0.05, 1.78 + 0.6), root, coll)
    rd = decal(f"{P}s_route", f"{P}route.png", (1.6, 1.2), (0, 0, -0.6), piv, coll=coll, rough=0.7)
    one_sided(rd)
    piv.scale = (1.0, 1.0, 0.01)
    return root


def map_point(uv):
    """World point of a spot on the map image (uv in metres from the map centre)."""
    return (MAP_C[0] + uv[0], MAP_C[1] - 0.04, MAP_C[2] + uv[1])


def route_wipe(f0, f1):
    """The red route wipes in from the top of the map (the Panama dot) down to the ring at Ecuador."""
    piv = bpy.data.objects[f"{P}s_routepiv"]
    key(piv, 0, scale=(1.0, 1.0, 0.01))
    key(piv, max(1, f0), scale=(1.0, 1.0, 0.01))
    key(piv, f1, scale=(1.0, 1.0, 1.0))
    linear(piv)


def route_shown(f=1):
    piv = bpy.data.objects[f"{P}s_routepiv"]
    key(piv, max(0, f), scale=(1.0, 1.0, 1.0))


def tram(coll):
    """A streetcar of 1906 (along x): green and cream body, windows, a trolley pole to the overhead wire."""
    root = empty(f"{P}tram", (SX - 30.0, -1.6, 0.0), None, coll)
    box(f"{P}tr_body", (9.0, 2.4, 2.4), (0, 0, 1.7), mat("#2E6A4A", rough=0.5), root, bevel=0.08, coll=coll)
    box(f"{P}tr_top", (9.0, 2.42, 0.8), (0, 0, 2.6), mat("#E8DCC0", rough=0.6), root, bevel=0.05, coll=coll)
    box(f"{P}tr_roof", (9.4, 2.5, 0.2), (0, 0, 3.1), mat("#5A4A3A", rough=0.6), root, bevel=0.05, coll=coll)
    for k in range(7):
        for sy in (-1, 1):
            box(f"{P}tr_win{k}{sy}", (0.9, 0.05, 0.7), (-3.6 + k * 1.2, sy * 1.22, 2.55), mat("#2A3A4A", rough=0.2),
                root, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for j in (-1, 1):
            cylinder(f"{P}tr_w{sx}{j}", 0.36, 0.14, (sx * 3.0, j * 0.72, 0.36), mat("#2A2A2E", metal=0.5), root,
                     rot=(D(90), 0, 0), verts=12, coll=coll)
    PR.tube(f"{P}tr_pole", (2.5, 0, 3.2), (-1.5, 0, 6.0), 0.04, mat("#2A2A2E", metal=0.5), root, coll, verts=6)
    return root


def city_ground(coll):
    box(f"{P}s_ground", (400.0, 300.0, 0.2), (SX, 0.0, -0.1), mat("#7A7468", rough=0.95, noise=0.1), None, bevel=0,
        coll=coll)
    for i in range(10):
        decal(f"{P}s_cob{i}", f"{P}cobble.png", (8.0, 8.0), (SX - 36.0 + i * 8.0, 0.0, 0.012), rot=(D(-90), 0, 0),
              coll=coll, rough=0.85)
    box(f"{P}s_walk", (80.0, 3.6, SIDE_Z), (SX, 5.8, SIDE_Z / 2), mat("#B8B0A0", rough=0.9, noise=0.08,
                                                                      pattern="smalltiles", pscale=0.8),
        None, bevel=0.02, coll=coll)
    box(f"{P}s_walkS", (80.0, 3.6, SIDE_Z), (SX, -5.8, SIDE_Z / 2), mat("#B8B0A0", rough=0.9, noise=0.08,
                                                                        pattern="smalltiles", pscale=0.8),
        None, bevel=0.02, coll=coll)
    for dy in (-2.32, -0.88):                                            # the tram rails
        box(f"{P}s_rail{dy}", (80.0, 0.08, 0.02), (SX, dy, 0.014), mat("#8A8A90", metal=0.7, rough=0.3), None, bevel=0,
            coll=coll)


def city(coll):
    city_ground(coll)
    for k, (dx, kk, sign, size, aw) in enumerate(((-24.0, 0, None, None, "#3A5A8A"),
                                                  (-16.0, 2, f"{P}sign_baeckerei.png", (2.6, 0.5), "#A8322A"),
                                                  (-8.0, 3, None, None, "#2E6A4A"),
                                                  (8.0, 0, None, None, "#8A6A2A"),
                                                  (16.0, 2, f"{P}sign_hotel.png", (2.0, 0.5), "#3A5A8A"),
                                                  (24.0, 3, None, None, "#2E6A4A"),
                                                  (-32.0, 1, None, None, "#8A3A3A"),
                                                  (32.0, 1, None, None, "#8A3A3A"))):
        shopfront(f"{P}s_b{k}", SX + dx, kk, coll, sign=sign, sign_size=size or (2.4, 0.5), awning=aw)
    hat_shop(coll)
    map_board(coll)
    _near(f"{P}s_easel", MAPBOARD[0], MAPBOARD[1], 1.0)
    # the newsstand (kiosk with the ZEITUNG board, papers on the counter)
    nx, ny = NEWS
    ns = empty(f"{P}s_news", (nx, ny, SIDE_Z), None, coll)
    box(f"{P}s_news_b", (2.4, 1.4, 2.2), (0, 0.3, 1.1), wood("#2E5A3A"), ns, bevel=0.04, coll=coll)
    box(f"{P}s_news_counter", (2.6, 0.6, 0.1), (0, -0.6, 1.1), wood(WOOD), ns, bevel=0.02, coll=coll)
    box(f"{P}s_news_roof", (2.8, 2.0, 0.14), (0, 0.1, 2.6), mat("#2A2A2E", rough=0.6), ns, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        box(f"{P}s_news_pole{sx}", (0.08, 0.08, 1.5), (sx * 1.25, -0.8, 1.85), wood(WOOD_D), ns, bevel=0, coll=coll)
    box(f"{P}s_news_signb", (2.5, 0.05, 0.6), (0, -0.88, 2.95), wood("#E8DCC0"), ns, bevel=0.01, coll=coll)
    d = decal(f"{P}s_news_sign", f"{P}sign_zeitung.png", (2.4, 0.5), (0, -0.91, 2.95), ns, coll=coll, rough=0.6)
    one_sided(d)
    for k in range(5):
        pp = decal(f"{P}s_news_p{k}", f"{P}news.png", (0.36, 0.48), (-0.9 + k * 0.45, -0.62, 1.2), ns,
                   rot=(D(-70), 0, 0), coll=coll, rough=0.8)
        one_sided(pp)
    _near(f"{P}s_news", nx, ny, 1.6)
    # gas lamps on the curb, telegraph poles and wires on the south side
    for k in range(9):
        x = SX - 32.0 + k * 8.0
        nm = f"{P}s_lamp{k}"
        lm_ = empty(nm, (x + 2.0, 4.3, SIDE_Z), None, coll)
        im = mat("#2A2C30", rough=0.4, metal=0.5)
        cylinder(f"{nm}_base", 0.16, 0.5, (0, 0, 0.25), im, lm_, verts=10, coll=coll)
        cylinder(f"{nm}_post", 0.06, 3.4, (0, 0, 2.0), im, lm_, verts=8, coll=coll)
        box(f"{nm}_lantern", (0.36, 0.36, 0.5), (0, 0, 3.9), mat("#F2E6C0", rough=0.2), lm_, bevel=0.03, coll=coll)
        cone(f"{nm}_cap", 0.32, 0.3, (0, 0, 4.3), im, lm_, rot=(0, 0, D(45)), coll=coll)
        _near(nm, x + 2.0, 4.3, 0.5)
    pts = []
    for k in range(6):
        x = SX - 30.0 + k * 12.0
        box(f"{P}s_tpole{k}", (0.24, 0.24, 9.0), (x, -4.6, 4.5), wood(WOOD_D), None, bevel=0, coll=coll)
        box(f"{P}s_tpolex{k}", (0.14, 1.8, 0.14), (x, -4.6, 8.6), wood(WOOD_D), None, bevel=0, coll=coll)
        pts.append((x, -4.6, 8.7))
        _near(f"{P}s_tpole{k}", x, -4.6, 0.5)
    for k in range(len(pts) - 1):
        for dy in (-0.7, 0.7):
            a = (pts[k][0], pts[k][1] + dy, pts[k][2])
            b = (pts[k + 1][0], pts[k + 1][1] + dy, pts[k + 1][2])
            PR.wires(f"{P}s_wire{k}{dy}", a, b, coll, sag=0.5)
    PR.wires(f"{P}s_trolleywire", (SX - 40.0, -1.6, 6.0), (SX + 40.0, -1.6, 6.0), coll, sag=0.2)
    tram(coll)
    # the south side of the street (merged blocks + facades, seen in reverse shots)
    g = Geo()
    for k in range(10):
        g.box(SX - 36.0 + k * 8.0, -13.6, 0.0, 7.8, 12.0, 13.0 + (k % 3) * 2.0)
    g.obj(f"{P}s_south", mat("#B8907A", rough=0.9, noise=0.1), coll)
    for k in range(10):
        decal(f"{P}s_southf{k}", f"{P}city{k % 4}.png", (7.6, 10.0), (SX - 36.0 + k * 8.0, -7.58, 6.6),
              rot=(0, 0, D(180)), coll=coll, rough=0.85)
    # far city blocks
    r = random.Random(61)
    fg = [Geo(), Geo()]
    for k in range(80):
        x = SX + r.uniform(-160.0, 160.0)
        y = r.choice([r.uniform(22.0, 140.0), r.uniform(-140.0, -24.0)])
        fg[k % 2].box(x, y, 0.0, r.uniform(8, 14), r.uniform(8, 14), r.uniform(10, 26))
    fg[0].obj(f"{P}s_far0", mat("#B87A5A", rough=0.9), coll, shadow=False)
    fg[1].obj(f"{P}s_far1", mat("#C8B496", rough=0.9), coll, shadow=False)
    K.clouds(coll, center=(SX, 0.0), seed=41, n=14, rmin=260, rmax=560, zmin=120, zmax=220)
    PR.bird_flock(f"{P}s_birds", (SX, 30.0, 34.0), coll, n=4, seed=41, speed=(0.1, 0.05), f_end=600)


# =============================================================================== Ecuador
def ecu_z(x, y):
    """The village on a flat shoulder (y < 8), the hillside with terraces rising north, a valley to the south."""
    z = 0.0
    if y > 8.0:
        h = 16.0 * ss((y - 8.0) / 50.0) + 40.0 * ss((y - 50.0) / 160.0)
        z = round(h / 1.6) * 1.6 * 0.7 + h * 0.3                         # terraced fields
    if y < -22.0:
        z -= 10.0 * ss((-22.0 - y) / 80.0)
    d = abs(x - EX)
    if d > 40.0:
        z += 12.0 * ss((d - 40.0) / 120.0)
    return z + 0.4 * math.sin(x * 0.17) * ss((y - 12.0) / 10.0)


def stilt_house(name, x, y, coll, rot=0.0, w=5.0, d=4.4, h=2.5, floor=1.2, seed=0):
    """A bamboo house on stilts (front faces -Y before rot): stilts, a platform, bamboo walls (pa_bamboo), a dark
    doorway, a thatched hip roof with a deep overhang, a ladder."""
    root = empty(name, (x, y, ecu_z(x, y)), None, coll)
    root.rotation_euler = (0, 0, rot)
    bm = mat("#B8985A", rough=0.8, noise=0.12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder(f"{name}_stilt{sx}{sy}", 0.1, floor + 0.6, (sx * (w / 2 - 0.2), d / 2 + sy * (d / 2 - 0.2),
                                                                 (floor + 0.6) / 2 - 0.6),
                     bm, root, verts=8, coll=coll)
    box(f"{name}_floor", (w + 0.6, d + 0.6, 0.16), (0, d / 2, floor), wood("#8A6A3A", pscale=0.3), root, bevel=0.02,
        coll=coll)
    box(f"{name}_walls", (w, d, h), (0, d / 2, floor + h / 2), bm, root, bevel=0.03, coll=coll)
    decal(f"{name}_front", f"{P}bamboo.png", (w - 0.1, h - 0.1), (0, -0.02, floor + h / 2), root, coll=coll,
          rough=0.8)
    box(f"{name}_door", (1.0, 0.06, 1.8), (-w * 0.2, -0.06, floor + 0.95), mat("#2A2016", rough=0.9), root, bevel=0,
        coll=coll)
    box(f"{name}_win", (0.9, 0.06, 0.7), (w * 0.22, -0.06, floor + 1.5), mat("#2A2016", rough=0.9), root, bevel=0,
        coll=coll)
    hip_roof(f"{name}_roof", (w + 2.0, d + 2.0), 2.2, (0, d / 2, floor + h),
             mat(THATCH, rough=0.95, noise=0.3, pattern="shingles", pscale=0.4), root, coll)
    for k in range(5):                                                   # ladder
        box(f"{name}_rung{k}", (0.7, 0.06, 0.06), (-w * 0.2, -0.75 + k * 0.12, 0.2 + k * 0.24), bm, root, bevel=0,
            coll=coll)
    for sx in (-1, 1):
        box(f"{name}_lside{sx}", (0.06, 0.06, 1.5), (-w * 0.2 + sx * 0.36, -0.5, 0.65), bm, root, rot=(D(-26), 0, 0),
            bevel=0, coll=coll)
    return root


def drying_line(coll):
    """Two posts and a line behind the weaver, pale straw strands hanging over it to dry."""
    x0, x1 = EX - 2.8, EX + 2.8
    for k, x in enumerate((x0, x1)):
        box(f"{P}e_lpost{k}", (0.1, 0.1, 2.2), (x, LINE_Y, 1.1), wood(WOOD_D), None, bevel=0, coll=coll)
    box(f"{P}e_line", (x1 - x0, 0.02, 0.02), (EX, LINE_Y, 2.1), mat("#6A5A3A", rough=0.8), None, bevel=0, coll=coll)
    r = random.Random(71)
    sm = [mat("#F2E6BE", rough=0.7, noise=0.1), mat("#E8D8A8", rough=0.7, noise=0.1)]
    k = 0
    x = x0 + 0.3
    while x < x1 - 0.2:
        for j in range(r.randint(6, 9)):
            L = r.uniform(0.8, 1.3)
            box(f"{P}e_strand{k}_{j}", (0.012, 0.012, L), (x + r.uniform(-0.06, 0.06), LINE_Y + r.uniform(-0.03, 0.03),
                                                           2.1 - L / 2),
                sm[j % 2], None, rot=(D(r.uniform(-3, 3)), D(r.uniform(-4, 4)), 0), bevel=0, coll=coll)
        x += r.uniform(0.28, 0.4)
        k += 1


def ecuador(coll):
    grid(f"{P}e_land", EX - 200.0, EX + 200.0, -160.0, 300.0, 2.5, 2.5, ecu_z, mat("#5A8A3A", rough=0.95, noise=0.22),
         coll)
    box(f"{P}e_yard", (14.0, 10.0, 0.1), (EX, 1.0, -0.04), mat("#9A7A52", rough=0.95, noise=0.25), None, bevel=0,
        coll=coll)
    for i in range(2):
        for j in range(2):
            decal(f"{P}e_field{i}_{j}", f"{P}field.png", (10.0, 10.0), (EX - 28.0 + i * 52.0, -8.0 - j * 11.0, 0.014),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.9)
    # the weaver's stool, the house behind her, the drying line
    st = empty(f"{P}e_stool", WEAVER, None, coll)
    box(f"{P}e_stool_top", (0.46, 0.38, 0.06), (0, 0.06, STOOL_H - 0.03), wood("#8A5A30", pscale=0.3), st, bevel=0.01,
        coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}e_stool_leg{sx}{sy}", (0.05, 0.05, STOOL_H - 0.06), (sx * 0.18, 0.06 + sy * 0.14, (STOOL_H - 0.06) / 2),
                wood(WOOD_D), st, bevel=0, coll=coll)
    stilt_house(f"{P}e_house0", EX + 0.8, 7.0, coll, rot=0.0, seed=1)
    drying_line(coll)
    # a basket of strands beside her
    frustum(f"{P}e_basket", 0.26, 0.32, 0.36, (EX + 0.75, 1.75, 0.18), mat("#B8985A", rough=0.8, pattern="curtain",
                                                                          pscale=0.15), None, verts=14, coll=coll)
    for j in range(10):
        box(f"{P}e_bstrand{j}", (0.01, 0.01, 0.6), (EX + 0.75 + 0.03 * (j - 5), 1.75, 0.5), mat("#F2E6BE", rough=0.7),
            None, rot=(D(12 * (j % 3 - 1)), D(10 * (j % 4 - 1.5)), 0), bevel=0, coll=coll)
    # more houses of the village
    for k, (x, y, rot) in enumerate(((EX - 8.5, 6.0, D(12)), (EX + 9.5, 5.0, D(-10)), (EX - 17.0, -1.0, D(70)),
                                     (EX + 18.0, -2.0, D(-75)), (EX - 6.0, 17.0, 0.0), (EX + 11.0, 19.0, D(-6)),
                                     (EX - 22.0, 14.0, D(20)), (EX + 24.0, 12.0, D(-20)))):
        nm = f"{P}e_house{k + 1}"
        stilt_house(nm, x, y, coll, rot=rot, seed=k + 2)
        _near(nm, x, y + 2.2, 3.4)
    # toquilla plants, banana plants, the big tree
    r = random.Random(73)
    tq = [(TOQ[0], TOQ[1], 1.15), (EX - 3.8, 0.6, 1.0), (EX + 3.4, 3.4, 0.95), (EX - 4.6, 4.4, 1.05),
          (EX + 6.2, 2.0, 1.0), (EX - 6.6, -2.4, 1.1), (EX + 7.4, -4.0, 1.0), (EX - 9.0, 2.0, 0.9)]
    for k, (x, y, s) in enumerate(tq):
        nm = f"{P}e_toq{k}"
        toquilla(nm, (x, y, ecu_z(x, y)), coll, s=s, seed=k + 3)
        _near(nm, x, y, 1.4 * s)
    for k in range(14):                                                  # toquilla patches on the terraces
        x = EX + r.uniform(-40.0, 40.0)
        y = r.uniform(12.0, 46.0)
        if abs(x - EX) < 14 and y < 24:
            continue
        nm = f"{P}e_toqf{k}"
        toquilla(nm, (x, y, ecu_z(x, y)), coll, s=r.uniform(0.9, 1.2), seed=k + 30, n=4, blades=9)
        _near(nm, x, y, 1.4)
    for k, (x, y) in enumerate(((EX - 11.0, -6.0), (EX + 12.6, -7.0), (EX - 13.6, 8.0), (EX + 14.6, 8.6))):
        nm = f"{P}e_banana{k}"
        banana(nm, (x, y, ecu_z(x, y)), coll, s=1.2, seed=k + 5)
        _near(nm, x, y, 1.8)
    PR.tree(f"{P}e_bigtree", (EX - 13.0, 22.0, ecu_z(EX - 13.0, 22.0)), coll, kind="oak", s=2.2, seed=3)
    for k, (x, y) in enumerate(((EX - 26.0, -12.0), (EX + 28.0, -10.0), (EX - 34.0, 4.0), (EX + 34.0, 2.0))):
        palm(f"{P}e_palm{k}", (x, y, ecu_z(x, y)), coll, s=1.2, seed=k + 7)
    # crops on the terraces (merged little bushes), far trees
    cg = [Geo(), Geo()]
    for k in range(700):
        x = EX + r.uniform(-120.0, 120.0)
        y = r.uniform(14.0, 220.0)
        z = ecu_z(x, y)
        cg[k % 2].cone(x, y, z - 0.1, r.uniform(0.6, 1.2), r.uniform(0.8, 1.6), n=6)
    cg[0].obj(f"{P}e_crops0", mat("#4A8A36", rough=0.9, noise=0.15), coll, shadow=False)
    cg[1].obj(f"{P}e_crops1", mat("#6A9A3A", rough=0.9, noise=0.15), coll, shadow=False)
    tr, cr = Geo(), Geo()
    for k in range(260):
        x = EX + r.choice([-1, 1]) * r.uniform(30.0, 190.0)
        y = r.uniform(-150.0, 280.0)
        z = ecu_z(x, y)
        s = r.uniform(0.9, 1.6)
        tr.prism(x, y, z - 0.4, 0.3 * s, 5.0 * s, n=5, r_top=0.2 * s)
        cr.prism(x, y, z + 3.4 * s, 2.8 * s, 3.2 * s, n=7, r_top=1.4 * s)
    tr.obj(f"{P}e_trunks", mat("#6A5A40", rough=0.9), coll, shadow=False)
    cr.obj(f"{P}e_crowns", mat("#3E7A36", rough=0.9, noise=0.15), coll, shadow=False)
    # the snowy volcano and the green mountains around
    PR.mountain(f"{P}e_volcano", (VOLCANO[0], VOLCANO[1], 0.0), 380.0, 520.0, "#5A6A5A", coll, seed=9, snow=True)
    for k in range(7):
        a = k * 0.9 + 0.3
        PR.mountain(f"{P}e_mtn{k}", (EX + math.cos(a) * 560.0, 120.0 + math.sin(a) * 560.0, 0.0), 220.0, 180.0,
                    "#4E7A44", coll, seed=k + 80)
    K.clouds(coll, center=(EX, 100.0), seed=51, n=18, rmin=300, rmax=640, zmin=130, zmax=240)
    PR.bird_flock(f"{P}e_birds", (EX + 6.0, 30.0, 26.0), coll, n=4, seed=51, speed=(0.1, 0.05), f_end=600)


def day_night(f0, f1, cycles=1.0, lamp=None):
    """Time-lapse: the sun races across the sky and sets, a short blue night (the lamp `lamp` glows), the sun comes
    back, `cycles` times between f0 and f1 (keys on Sun, Fill and the sky strength)."""
    O = bpy.data.objects
    sun, fill = O.get("Sun"), O.get("Fill")
    nt = bpy.context.scene.world.node_tree if bpy.context.scene.world else None
    bg = nt.nodes.get("Background") if nt else None
    span = max(1, f1 - f0)
    n = max(8, int(span / 3))
    for i in range(n + 1):
        f = f0 + int(span * i / n)
        ph = (i / n) * cycles % 1.0                                      # 0..1: day (0-0.6), dusk, night, dawn
        if ph < 0.6:
            t = ph / 0.6
            el, az, e, fe, s = 12.0 + 50.0 * math.sin(math.pi * t), -90.0 + 180.0 * t, 3.0, 0.9, 1.0
        elif ph < 0.85:
            el, az, e, fe, s = 4.0, 90.0, 0.25, 0.35, 0.28
        else:
            el, az, e, fe, s = 8.0, -90.0, 1.6, 0.6, 0.6
        if sun is not None:
            key(sun, f, rot=(D(90 - el), 0, D(az)))
            try:
                sun.data.energy = e
                sun.data.keyframe_insert("energy", frame=f)
            except Exception:
                pass
        if fill is not None:
            try:
                fill.data.energy = fe
                fill.data.keyframe_insert("energy", frame=f)
            except Exception:
                pass
        if bg is not None:
            try:
                bg.inputs["Strength"].default_value = s
                bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
            except Exception:
                pass
        if lamp is not None:
            C.key_light_energy(lamp, f, 160.0 if 0.6 <= ph < 0.85 else 0.0)


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (build_world.py --world panama1906)."""
    sc = bpy.context.scene
    K.sky(sc)
    NEAR.clear()
    coll = coll or C.collection(LOC_MARKET)
    market(coll)
    jungle(C.collection(LOC_JUNGLE))
    canal(C.collection(LOC_CANAL))
    finished_canal(C.collection(LOC_WATER))
    city(C.collection(LOC_CITY))
    ecuador(C.collection(LOC_ECUADOR))
    _tag()
    mood("market")
    K.only(LOC_MARKET)
    print("PANAMA 1906:", len(bpy.data.objects), "objects")
    return coll
