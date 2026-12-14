"""TÜRKEI 1923: the old capital on the sea (Istanbul, 1919), the sultan's throne hall, Atatürk's map room and the
small town in the dry steppe that becomes the new capital (1923). World of videos/07-tuerkei ("Die Hauptstadt der
Türkei ist nicht Istanbul").

Layout (x = east, y = north; 1 unit = 1 m; characters stand at GZ):
- LOC_tk_istanbul (around the origin): the QUAY runs along x at y = 0 (stone quay wall, the sea north of it at
  SEA_Z, small boats, bollards, crates and barrels, gas lamps, market stalls, the HAFEN board, the tea house with
  its TEE board). Behind the promenade (y < -9) a row of Ottoman wooden houses (stone ground floor, overhanging
  coloured wooden upper floor, hip roofs with red tiles), then the town climbs the hill (ground_z: flat for
  y > -14, rising to about 13 m), hundreds of merged far houses, cypresses. Landmarks: the sultan's PALACE on the
  hill (west: a big pale block on a terrace, an arcade, a big lead dome on a drum, four small domes, two slim towers
  with pointed caps; architecture only, no symbols, no writing), the round stone TOWER (east) and a domed hall
  (DOME2). The far shore across the strait (y = 520-900) with its hills and houses. Grey blocky foreign WARSHIPS
  tk_ws0..2 (no flags, no markings: a hull with a pointed bow, a bridge, two funnels, masts, gun turrets with
  barrels along the axis); movable roots, parked far away (ships_hide() hides them, ship_at() / ship_sail() move
  them). Gulls: gulls().
- LOC_tk_throne (x = TX): the sultan's throne hall: red carpet, tiled walls with arches, columns, the golden THRONE
  on a dais (north), hanging lanterns, the WALL MAP of the empire (no names) on the back wall.
- LOC_tk_maproom (x = MX): Atatürk's map room: wooden walls, the MAP TABLE with the parchment map (coastline, ONE
  dot at the strait, no names), a lamp, chairs, shelves, a window.
- LOC_tk_ankara (x = AX): the SMALL TOWN in the dry steppe, far from any water: the citadel hill (castle walls and
  towers on top) north of the town, low mud-brick houses with flat roofs along a dusty street, the little square
  with a well, a wooden PLATFORM and an old stone building, the TOWN BOARD at the entrance (blank planks: the name
  is only shown in the reveal shot, which adds it itself), poplars, dry grass, low hills all around. East of the
  square the CONSTRUCTION SITE (SITE: hidden by site_hide() in the 1923 shots): the crane (crane_carry() lifts a
  piece along a real path: slew, trolley and rope follow), two big blocky new buildings made of floor pieces
  (tk_new{b}_f{k}: home positions new_home(), waiting places on the ground new_wait()), stacks of cut stone,
  scaffolding.
Moods: "day" (Istanbul, bright, sea haze), "hall", "maproom", "steppe" (warm dry light, dusty haze), "build".
No flags anywhere, no symbols, no logos; text only on the short German boards of make_textures_tuerkei.py.

    blender -b --factory-startup -P tools/blender/build_world.py -- --world tuerkei1923 --out assets/blender/tuerkei1923.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, key, linear, smooth, _link
from .rig import frustum, bumpy
from .tex import decal

D = math.radians
P = "tk_"                                   # prefix of every object and texture of this world
GZ = 0.02                                   # where feet stand (just above the ground decals, all <= 0.016)
LOC_IST, LOC_THRONE, LOC_MAP, LOC_ANK = "LOC_tk_istanbul", "LOC_tk_throne", "LOC_tk_maproom", "LOC_tk_ankara"

# ------------------------------------------------------------------ Istanbul
SEA_Z = -0.7                                # the water (the quay top is z = 0)
QUAY_Y = 0.0                                # the quay edge (sea north of it)
HOUSE_Y = -10.0                             # front line of the first house row (faces north, the sea)
PALACE = (-44.0, -54.0)                     # centre of the sultan's palace (on the hill, z = PALACE_Z)
TOWER = (34.0, -36.0)                       # the round stone tower (east)
DOME2 = (66.0, -70.0)                       # a big domed hall on the east hill
ATA_QUAY = (4.0, -3.0, GZ)                  # where Atatürk stands on the quay (palace on the hill behind, south-west)
TEA = (14.0, HOUSE_Y)                       # the tea house (front with the TEE board)
STALLS = (-16.0, -6.0)                      # the market stalls on the promenade
DOCK = (24.0, 4.6)                          # where a warship docks (axis along x, hull side at y = 1.2)
SHIP_DECK_Z = 3.0                           # deck height of the warships (above z = 0)
SHIP_LANE_Y = 46.0                          # the warships sail west along this line

# ------------------------------------------------------------------ interiors
TX = 300.0                                  # throne hall (LOC_tk_throne)
THRONE = (TX, 5.0, 0.5)                     # the seat of the throne (on the dais, top at z = 0.5)
THRONE_SEAT_Z = 1.23                        # seat height above the floor (cushion top)
MAPWALL = (TX + 5.0, 6.86, 2.7)             # the wall map (2.4 x 1.6 m, faces south)
MX = 360.0                                  # map room (LOC_tk_maproom)
MTABLE = (MX, 0.8, 0.0)                     # the map table (top at MTABLE_Z, long side along x)
MTABLE_Z = 0.95
MAP_Z = MTABLE_Z + 0.016                    # the parchment map on it (2.0 x 1.4 m)
MAP_IST = (MX - 0.584, 0.8 + 0.377, MAP_Z)  # the one dot on the map (the old capital, at the strait)
MAP_CENTRE = (MX - 0.054, 0.8 + 0.066, MAP_Z)   # the middle of the land (no dot: the marker goes there)

# ------------------------------------------------------------------ the small town in the steppe
AX = -600.0
SQUARE = (AX, 2.0, GZ)                      # the little square (well east of it)
PLATFORM = (AX, 9.6, 0.0)                   # the wooden platform (top at PLATFORM_Z, 4 x 3 m, faces south)
PLATFORM_Z = 1.0
OLDHALL = (AX, 15.0)                        # the old stone building north of the square (front at y = 12.5)
TOWN_SIGN = (AX + 4.6, -19.0, 0.0)          # the town board on two posts (2.2 x 0.8 m, centre at z = 2.0, faces
TOWN_SIGN_Z = 2.0                           # south): blank planks in the world
CITADEL = (AX + 4.0, 52.0)                  # the citadel hill (top at about CITADEL_Z)
CITADEL_Z = 21.0
OUTCROP = (AX - 22.0, -30.0)                # a rocky outcrop at the edge of town (top at OUTCROP_Z) over the steppe
OUTCROP_Z = 2.4
BX, BY = AX + 36.0, 6.0                     # the construction site (east of the square)
CRANE = (BX + 2.0, BY + 13.0)               # crane tower (top of the tower at CRANE_H)
CRANE_H = 24.0
NEW_B = [((BX - 4.0, BY), (12.0, 8.0), 4), ((BX + 11.0, BY + 2.0), (9.0, 8.0), 3)]   # (centre, size, floors)
FLOOR_H = 3.0

MOODS = {
    # Istanbul: bright morning over the strait, deep blue sky, pale sea haze; the sun from the east (the cameras
    # mostly look along the quay or up at the hill, so faces get a side light)
    "day": dict(ground="#5A6E8A", horizon="#D8E6F2", zenith="#2A6CD0", strength=1.05, sun=3.1, sun_col="#FFF0D8",
                sun_rot=(42, 100), fill=0.85, fill_col="#9CBEFF", haze=(120.0, 1100.0, 0.3, "#D4E2EE"),
                clouds=("#FFFFFF", 0.45)),
    # the throne hall: warm lantern light, soft daylight from the open side
    "hall": dict(exposure=-0.15, ground="#5A6E8A", horizon="#D8E6F2", zenith="#2A6CD0", strength=0.9, sun=1.4, sun_col="#FFE8C8",
                 sun_rot=(34, -14), fill=0.9, fill_col="#C8C0FF", haze=(150.0, 1000.0, 0.15, "#D4E2EE"),
                 clouds=("#FFFFFF", 0.45)),
    # the map room: daylight through the window, a warm lamp
    "maproom": dict(exposure=-0.4, ground="#5A6E8A", horizon="#D8E6F2", zenith="#2A6CD0", strength=0.9, sun=1.5, sun_col="#FFF0DC",
                    sun_rot=(36, -20), fill=0.9, fill_col="#B8CCFF", haze=(150.0, 1000.0, 0.15, "#D4E2EE"),
                    clouds=("#FFFFFF", 0.45)),
    # the steppe: warm dry light, a dusty golden haze, still a blue sky; sun from the south
    "steppe": dict(ground="#7A6A5A", horizon="#F0DEC0", zenith="#3A78CC", strength=1.05, sun=3.2, sun_col="#FFE8C4",
                   sun_rot=(42, -18), fill=0.85, fill_col="#A8BCF4", haze=(110.0, 900.0, 0.32, "#EAD8BC"),
                   clouds=("#FFF6E8", 0.45)),
    # the building years: the same steppe, a little cleaner (the time-lapse moves the sun itself)
    "build": dict(ground="#7A6A5A", horizon="#EADCC4", zenith="#3274D0", strength=1.05, sun=3.2, sun_col="#FFEED4",
                  sun_rot=(48, -22), fill=0.85, fill_col="#A8BCF4", haze=(130.0, 1000.0, 0.26, "#E4D8C2"),
                  clouds=("#FFFFFF", 0.45)),
}

STONE = "#D8CCB2"
STONE_D = "#A89A80"
WOOD = "#8A6038"
WOOD_D = "#5E3E22"
TILE = "#B4523A"
LEAD = "#8A929E"
PALE = "#E6DCC8"                            # palace walls (off-white, never pure white)
MUD = ["#C8A478", "#BC9468", "#D2B488"]
GREY_SHIP = "#7C848C"

NEAR = []                                   # (name, x, y, radius): hideable things near the sets
SITE = []                                   # the construction site (hidden in the 1923 shots)
SHIPS = [f"{P}ws0", f"{P}ws1", f"{P}ws2"]


def mood(name="day"):
    K.mood(MOODS, name)


def _tag():
    """Writes the lists on the objects (custom properties are saved in the .blend): render_shot.py reopens the
    .blend for each shot without running build(), so the lists are read back from the objects (_lists)."""
    for nm, x, y, r in NEAR:
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob["tk_near"] = (float(x), float(y), float(r))
    for nm in SITE:
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob["tk_site"] = 1


def _lists():
    if NEAR and SITE:
        return
    NEAR.clear()
    SITE.clear()
    for ob in bpy.data.objects:
        try:
            nr = ob.get("tk_near")
            if nr is not None:
                NEAR.append((ob.name, float(nr[0]), float(nr[1]), float(nr[2])))
            if ob.get("tk_site"):
                SITE.append(ob.name)
        except Exception:
            pass


def _near(name, x, y, r):
    NEAR.append((name, x, y, r))


def site_hide():
    """1923: there is no construction site yet (crane, new buildings, stone stacks, scaffolding hidden)."""
    _lists()
    K.hide(*SITE)


def ships_hide():
    """Before the occupation (and in every shot without ships): the warships are not there."""
    K.hide(*SHIPS)


def hide_blockers(cams, target, margin=0.6, extra=()):
    """Hides (for this shot) every hideable thing (NEAR + extra (name, x, y, radius)) that stands close to a line
    camera -> target for one of the camera positions (2D test, blitz_ranger)."""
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


def ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def wood(col=WOOD, rough=0.85, pscale=0.5):
    return mat(col, rough=rough, noise=0.12, pattern="planks", pscale=pscale)


def stone(col=STONE, pscale=1.0):
    return mat(col, rough=0.9, noise=0.14, pattern="bricks", pscale=pscale, mortar="#8A8070")


# =============================================================================== merged geometry
class Geo:
    """A mesh under construction: many small shapes merged into ONE object (blitz_ranger.Geo)."""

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


def hip_roof(name, size, h, loc, m, parent=None, coll=None):
    g = Geo()
    g.hip(0, 0, 0, size[0], size[1], h)
    ob = g.obj(name, m, coll, parent=parent)
    ob.location = loc
    return ob


# =============================================================================== Istanbul
def ground_z(x, y):
    """Istanbul: flat waterfront for y > -14, the town climbs the hill to the south."""
    if y >= -14.0:
        return 0.0
    t = ss((-14.0 - y) / 32.0)
    return 12.0 * t + 2.5 * math.sin(x * 0.045 + 0.7) * t + 4.0 * ss((-46.0 - y) / 70.0)


def ist_ground(coll):
    grid(f"{P}land", -240.0, 240.0, -240.0, 0.0, 4.0, ground_z, mat("#9A9A6E", rough=0.95, noise=0.18), coll)
    # quay wall along the edge, the promenade stones (decals)
    box(f"{P}quaywall", (480.0, 1.2, 1.6), (0.0, -0.55, -0.8), stone("#B8AE98", 0.8), None, bevel=0.02, coll=coll)
    box(f"{P}quaycap", (480.0, 0.7, 0.14), (0.0, -0.3, 0.0), mat("#C8BEA8", rough=0.85, noise=0.1), None,
        bevel=0.02, coll=coll)
    for i in range(16):
        decal(f"{P}quay_d{i}", f"{P}quay.png", (8.0, 8.0), (-60.0 + i * 8.0, -4.6, 0.012), rot=(D(-90), 0, 0),
              coll=coll, rough=0.85)
        decal(f"{P}quay_e{i}", f"{P}quay.png", (8.0, 1.6), (-60.0 + i * 8.0, -9.4, 0.012), rot=(D(-90), 0, 0),
              coll=coll, rough=0.85)
    # the sea + tiles of waves near the quay
    box(f"{P}sea", (2600.0, 1300.0, 0.2), (0.0, 650.0, SEA_Z - 0.1), mat("#22709E", rough=0.14, spec=0.7, noise=0.08),
        None, bevel=0, coll=coll)
    for i in range(6):
        for j in range(3):
            decal(f"{P}sea_t{i}_{j}", f"{P}sea.png", (30.0, 30.0), (-75.0 + i * 30.0, 15.0 + j * 30.0, SEA_Z + 0.012),
                  rot=(D(-90), 0, 0), coll=coll, rough=0.14)
    # the far shore across the strait: low green-ochre hills and houses
    def far_z(x, y):
        return max(-1.5, 30.0 * ss((y - 540.0) / 260.0) + 8.0 * math.sin(x * 0.012) * ss((y - 520.0) / 80.0) - 1.5)
    grid(f"{P}farshore", -1200.0, 1200.0, 520.0, 900.0, 20.0, far_z, mat("#8E9A6E", rough=0.95, noise=0.15), coll)
    r = random.Random(41)
    walls = [Geo() for _ in range(3)]
    roofs = Geo()
    for k in range(260):
        x, y = r.uniform(-700, 700), r.uniform(545, 700)
        z = far_z(x, y)
        w, d, h = r.uniform(5, 9), r.uniform(5, 8), r.uniform(4, 8)
        walls[k % 3].box(x, y, z - 1.0, w, d, h + 1.0)
        roofs.hip(x, y, z + h, w + 0.8, d + 0.8, 2.0)
    for k, g in enumerate(walls):
        g.obj(f"{P}farhouses{k}", mat(["#E6DCC4", "#D8C4A0", "#C8B4A0"][k], rough=0.9), coll, shadow=False)
    roofs.obj(f"{P}farroofs", mat(TILE, rough=0.85), coll, shadow=False)


def konak(name, x, y, coll, k=0, w=4.6, d=7.0, z=None, rot=0.0):
    """An Ottoman wooden house (front at y facing north, the sea): stone ground floor, an overhanging coloured
    wooden upper floor with corbels (decal tk_house{k}), a hip roof with red tiles."""
    z = ground_z(x, y - d / 2) if z is None else z
    root = empty(name, (x, y, z), None, coll)
    root.rotation_euler = (0, 0, rot)
    box(f"{name}_base", (w, d, 3.0 + 2.0), (0, -d / 2, 1.5 - 1.0), stone("#CFC2A6", 0.7), root, bevel=0.03, coll=coll)
    box(f"{name}_up", (w + 0.4, d + 0.4, 3.0), (0, -d / 2 + 0.4, 4.5), wood(["#C8A474", "#B8C4A8", "#D8B8A0",
                                                                              "#A8B8C8"][k % 4]),
        root, bevel=0.03, coll=coll)
    decal(f"{name}_front", f"{P}house{k % 4}.png", (w + 0.3, 3.0), (0, 0.62, 4.5), root, rot=(0, 0, D(180)),
          coll=coll, rough=0.8)
    box(f"{name}_door", (1.1, 0.12, 2.1), (-w * 0.22, 0.02, 1.05), wood(WOOD_D), root, bevel=0.02, coll=coll)
    for sx in (1,):
        box(f"{name}_win{sx}", (1.0, 0.1, 0.9), (sx * w * 0.24, 0.02, 1.7), mat("#2A3440", rough=0.3), root,
            bevel=0.02, coll=coll)
        box(f"{name}_grill{sx}", (1.1, 0.06, 0.08), (sx * w * 0.24, 0.07, 1.25), wood(WOOD_D), root, bevel=0,
            coll=coll)
    for j in range(4):                                                       # corbels under the overhang
        box(f"{name}_corbel{j}", (0.18, 0.5, 0.3), (-w / 2 + 0.4 + j * (w - 0.8) / 3, 0.18, 2.88), wood(WOOD_D),
            root, rot=(D(-30), 0, 0), bevel=0.01, coll=coll)
    hip_roof(f"{name}_roof", (w + 1.4, d + 1.4), 1.9, (0, -d / 2 + 0.4, 6.0), mat(TILE, rough=0.8, noise=0.1,
                                                                                 pattern="tiles", pscale=0.5),
             root, coll)
    box(f"{name}_chimney", (0.5, 0.5, 1.4), (w * 0.25, -d * 0.7, 7.2), stone("#B8AE98"), root, bevel=0.02, coll=coll)
    return root


def lamp(name, loc, coll):
    """A gas lamp of 1920: a slim iron post and a glass lantern (lit only by the day)."""
    root = empty(name, loc, None, coll)
    im = mat("#2A2C30", rough=0.4, metal=0.5)
    cylinder(f"{name}_base", 0.16, 0.5, (0, 0, 0.25), im, root, verts=10, coll=coll)
    cylinder(f"{name}_post", 0.06, 3.4, (0, 0, 2.0), im, root, verts=8, coll=coll)
    box(f"{name}_lantern", (0.36, 0.36, 0.5), (0, 0, 3.9), mat("#F2E6C0", rough=0.2, emit="#FFE6A8", emit_strength=0.4),
        root, bevel=0.03, coll=coll)
    cone(f"{name}_cap", 0.32, 0.3, (0, 0, 4.3), im, root, rot=(0, 0, D(45)), coll=coll)
    return root


def boat(name, loc, rot_z, coll, col="#2E5A8A"):
    """A small wooden rowing boat on the water (bow towards -Y local... along local x)."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    m = wood(col, pscale=0.3)
    box(f"{name}_hull", (4.0, 1.5, 0.6), (0, 0, 0.1), m, root, bevel=0.15, coll=coll)
    box(f"{name}_bow", (1.1, 1.1, 0.6), (2.0, 0, 0.1), m, root, rot=(0, 0, D(45)), bevel=0.12, coll=coll)
    box(f"{name}_in", (3.6, 1.2, 0.1), (0, 0, 0.36), wood("#C89A62"), root, bevel=0.02, coll=coll)
    box(f"{name}_seat", (0.3, 1.3, 0.08), (0.4, 0, 0.42), wood(WOOD_D), root, bevel=0.01, coll=coll)
    return root


def crates(name, loc, coll, seed=0):
    root = empty(name, loc, None, coll)
    r = random.Random(seed)
    for k in range(r.randint(2, 4)):
        s = r.uniform(0.7, 1.0)
        box(f"{name}_c{k}", (s, s, s), (r.uniform(-0.8, 0.8), r.uniform(-0.6, 0.6), s / 2 + (0.9 if k == 3 else 0)),
            wood("#B08858", pscale=0.3), root, rot=(0, 0, r.uniform(-0.3, 0.3)), bevel=0.03, coll=coll)
    for k in range(2):
        cylinder(f"{name}_barrel{k}", 0.38, 1.0, (1.4 + k * 0.8, r.uniform(-0.3, 0.3), 0.5), wood("#8A5A30", pscale=0.3),
                 root, verts=14, coll=coll)
    return root


def stall(name, loc, coll, col="#C8402E", seed=0):
    """A market stall: a wooden table with fruit and a striped cloth roof on four poles."""
    root = empty(name, loc, None, coll)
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
    for k in range(10):
        sphere(f"{name}_fruit{k}", 0.1, (r.uniform(-1.1, 1.1), r.uniform(-0.45, 0.45), 1.02),
               mat(r.choice(["#E8742A", "#D83A2A", "#F2C83A", "#8AB83A"]), rough=0.5), root, segs=8, coll=coll)
    return root


def board_post(name, png, size, loc, rot_z, coll, h=2.4):
    """A small sign board on a wooden post (faces -Y before rot_z)."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    box(f"{name}_post", (0.12, 0.12, h), (0, 0.06, h / 2), wood(WOOD_D), root, bevel=0.01, coll=coll)
    box(f"{name}_b", (size[0] + 0.06, 0.05, size[1] + 0.06), (0, 0, h - size[1] / 2), wood(WOOD), root, bevel=0.01,
        coll=coll)
    d = decal(f"{name}_d", png, size, (0, -0.03, h - size[1] / 2), root, coll=coll, rough=0.7)
    for sl in d.material_slots:                     # readable from the front only (never mirrored from behind)
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return root


def cypress(name, loc, coll, s=1.0):
    root = empty(name, loc, None, coll)
    box(f"{name}_t", (0.3 * s, 0.3 * s, 1.0 * s), (0, 0, 0.5 * s), mat("#5A3A22", rough=0.9), root, bevel=0, coll=coll)
    c = cone(f"{name}_c", 1.1 * s, 9.0 * s, (0, 0, 5.2 * s), mat("#2E4A2A", rough=0.9, noise=0.15), root, verts=10,
             coll=coll)
    bumpy(c, 0.15 * s, 0.6)
    return root


def palace(coll):
    """The sultan's palace on the hill: a terrace, a big pale block with an arcade towards the sea, a lead dome on a
    drum with a plain gold knob, four small domes, two slim towers with pointed caps. No symbols, no writing."""
    x, y = PALACE
    z0 = max(ground_z(x + dx, y + dy) for dx in (-18, 0, 18) for dy in (-12, 0, 12)) + 0.5
    root = empty(f"{P}palace", (x, y, z0), None, coll)
    pm = mat(PALE, rough=0.8, noise=0.08)
    lm = mat(LEAD, rough=0.5, metal=0.3, noise=0.05)
    gm = mat("#D8A838", rough=0.3, metal=0.8)
    box(f"{P}palace_terrace", (40.0, 28.0, 14.0), (0, 0, -7.0), stone("#C8BCA2", 1.4), root, bevel=0.05, coll=coll)
    box(f"{P}palace_main", (28.0, 14.0, 7.0), (0, -1.0, 3.5), pm, root, bevel=0.05, coll=coll)
    box(f"{P}palace_cornice", (28.6, 14.6, 0.4), (0, -1.0, 7.1), mat("#D2C6AE", rough=0.8), root, bevel=0.03,
        coll=coll)
    win = Geo()
    for row, zz in enumerate((1.2, 4.2)):
        for k in range(10):
            win.box(-12.6 + k * 2.8, 6.04, zz, 1.0, 0.12, 1.8)
    win.obj(f"{P}palace_win", mat("#2E3A4A", rough=0.3), coll, parent=root)
    col = Geo()                                                     # the arcade towards the sea (north)
    for k in range(13):
        col.prism(-12.0 + k * 2.0, 8.6, 0.0, 0.32, 3.6, n=10)
    col.obj(f"{P}palace_cols", pm, coll, parent=root)
    box(f"{P}palace_arcroof", (26.0, 3.2, 0.5), (0, 8.2, 3.85), pm, root, bevel=0.04, coll=coll)
    box(f"{P}palace_arcroof2", (26.4, 3.6, 0.2), (0, 8.2, 4.2), lm, root, bevel=0.02, coll=coll)
    cylinder(f"{P}palace_drum", 4.6, 2.6, (0, -1.0, 8.6), pm, root, verts=32, coll=coll)
    d = sphere(f"{P}palace_dome", 4.7, (0, -1.0, 9.9), lm, root, segs=32, coll=coll)
    d.scale = (1.0, 1.0, 0.82)
    sphere(f"{P}palace_knob", 0.45, (0, -1.0, 14.0), gm, root, segs=12, coll=coll)
    cylinder(f"{P}palace_spike", 0.1, 1.4, (0, -1.0, 14.9), gm, root, verts=8, coll=coll)
    for k, (dx, dy) in enumerate(((-10, -5), (10, -5), (-10, 3), (10, 3))):
        cylinder(f"{P}palace_sdrum{k}", 1.7, 1.2, (dx, dy, 7.9), pm, root, verts=20, coll=coll)
        sd = sphere(f"{P}palace_sdome{k}", 1.75, (dx, dy, 8.5), lm, root, segs=20, coll=coll)
        sd.scale = (1.0, 1.0, 0.8)
        sphere(f"{P}palace_sknob{k}", 0.18, (dx, dy, 10.0), gm, root, segs=8, coll=coll)
    for k, dx in enumerate((-17.5, 17.5)):                          # two slim towers
        cylinder(f"{P}palace_tower{k}", 0.9, 26.0, (dx, 4.0, 13.0), pm, root, verts=16, coll=coll)
        cylinder(f"{P}palace_balc{k}", 1.4, 0.45, (dx, 4.0, 19.0), pm, root, verts=16, coll=coll)
        cylinder(f"{P}palace_balc2{k}", 1.4, 0.3, (dx, 4.0, 23.5), pm, root, verts=16, coll=coll)
        cone(f"{P}palace_cap{k}", 1.05, 5.5, (dx, 4.0, 28.75), lm, root, verts=16, coll=coll)
        sphere(f"{P}palace_tknob{k}", 0.2, (dx, 4.0, 31.6), gm, root, segs=8, coll=coll)
    box(f"{P}palace_wall", (40.0, 0.8, 1.4), (0, 13.6, 0.7), stone("#C8BCA2"), root, bevel=0.03, coll=coll)
    for k in range(9):
        cypress(f"{P}palace_cyp{k}", (x - 22.0 + k * 5.5, y + 16.0, ground_z(x - 22.0 + k * 5.5, y + 16.0) - 0.3),
                coll, s=1.0 + 0.15 * (k % 3))
    return root


def tower(coll):
    """The round stone tower on the east hill: a tall stone cylinder, a gallery and a pointed lead cap."""
    x, y = TOWER
    z0 = ground_z(x, y) - 0.5
    root = empty(f"{P}tower", (x, y, z0), None, coll)
    cylinder(f"{P}tower_body", 4.2, 26.0, (0, 0, 13.0), stone("#B8AC92", 0.8), root, verts=28, coll=coll)
    cylinder(f"{P}tower_gal", 4.9, 0.5, (0, 0, 24.0), mat("#C8BCA2", rough=0.8), root, verts=28, coll=coll)
    g = Geo()
    for k in range(20):
        a = 2 * math.pi * k / 20
        g.box(4.1 * math.cos(a), 4.1 * math.sin(a), 26.0, 0.9, 0.9, 2.6, ang=a)
    g.obj(f"{P}tower_arches", mat("#D8CCB2", rough=0.8), coll, parent=root)
    cone(f"{P}tower_cap", 4.8, 9.0, (0, 0, 33.1), mat(LEAD, rough=0.5, metal=0.3), root, verts=28, coll=coll)
    win = Geo()
    for k in range(4):
        for j in range(3):
            a = 2 * math.pi * k / 4 + 0.4
            win.box(4.18 * math.cos(a), 4.18 * math.sin(a), 6.0 + j * 6.0, 0.7, 0.2, 1.4, ang=a + math.pi / 2)
    win.obj(f"{P}tower_win", mat("#2E3A4A", rough=0.3), coll, parent=root)
    return root


def dome_hall(coll):
    x, y = DOME2
    z0 = ground_z(x, y) - 0.5
    root = empty(f"{P}dome2", (x, y, z0), None, coll)
    pm = mat("#E2D6BE", rough=0.8, noise=0.08)
    lm = mat(LEAD, rough=0.5, metal=0.3)
    box(f"{P}dome2_base", (20.0, 20.0, 8.0), (0, 0, 4.0), pm, root, bevel=0.05, coll=coll)
    cylinder(f"{P}dome2_drum", 6.5, 2.4, (0, 0, 9.2), pm, root, verts=32, coll=coll)
    d = sphere(f"{P}dome2_dome", 6.6, (0, 0, 10.4), lm, root, segs=32, coll=coll)
    d.scale = (1.0, 1.0, 0.7)
    for k, (dx, dy) in enumerate(((-7, -7), (7, -7), (-7, 7), (7, 7))):
        sd = sphere(f"{P}dome2_s{k}", 2.2, (dx, dy, 8.0), lm, root, segs=16, coll=coll)
        sd.scale = (1.0, 1.0, 0.7)
    return root


def ist_houses(coll):
    """The first row of wooden houses behind the promenade, the second row up the street, the merged far town."""
    r = random.Random(17)
    xs = []
    x = -78.0
    while x < 90.0:
        if abs(x - TEA[0]) < 4.0:
            x = TEA[0] + 4.5
            continue
        xs.append(x)
        x += r.uniform(5.2, 6.4) if r.random() > 0.15 else 9.0
    for k, x in enumerate(xs):
        nm = f"{P}house{k}"
        konak(nm, x, HOUSE_Y, coll, k=k, w=r.uniform(4.4, 5.2), d=r.uniform(6.5, 8.0))
    for k in range(16):
        x = -70.0 + k * 9.5 + r.uniform(-1.5, 1.5)
        if abs(x - TOWER[0]) < 8.0:
            continue
        konak(f"{P}house2_{k}", x, -21.5 + r.uniform(-1, 1), coll, k=k + 2, w=r.uniform(4.4, 5.4))
    walls = [Geo() for _ in range(4)]
    roofs = Geo()
    for k in range(420):
        x, y = r.uniform(-230, 230), r.uniform(-230, -30)
        if math.hypot(x - PALACE[0], y - PALACE[1]) < 30 or math.hypot(x - TOWER[0], y - TOWER[1]) < 9 or \
                math.hypot(x - DOME2[0], y - DOME2[1]) < 16:
            continue
        z = ground_z(x, y)
        w, d, h = r.uniform(5, 8), r.uniform(5, 8), r.uniform(5, 8)
        a = r.uniform(-0.15, 0.15)
        walls[k % 4].box(x, y, z - 1.5, w, d, h + 1.5, ang=a)
        roofs.hip(x, y, z + h, w + 1.0, d + 1.0, 1.8, ang=a)
    for k, g in enumerate(walls):
        g.obj(f"{P}town{k}", mat(["#E2D2B4", "#C8A878", "#D8C2A8", "#B8C0B0"][k], rough=0.9, noise=0.08), coll)
    roofs.obj(f"{P}townroofs", mat(TILE, rough=0.85, noise=0.1), coll)
    cy = Geo()
    for k in range(70):
        x, y = r.uniform(-200, 200), r.uniform(-200, -26)
        if math.hypot(x - PALACE[0], y - PALACE[1]) < 24:
            continue
        z = ground_z(x, y)
        cy.prism(x, y, z, 0.2, 1.0, n=5)
        cy.cone(x, y, z + 0.8, r.uniform(0.9, 1.3), r.uniform(6, 10), n=8)
    cy.obj(f"{P}cypresses", mat("#2E4A2A", rough=0.9, noise=0.12), coll)


def ist_quay(coll):
    """The promenade: bollards, crates and barrels, boats, lamps, market stalls, the HAFEN board, the tea house."""
    bm = mat("#3A3A40", rough=0.5, metal=0.4)
    for k in range(18):
        x = -70.0 + k * 8.0
        if abs(x - DOCK[0]) < 4:
            continue
        cylinder(f"{P}bollard{k}", 0.22, 0.6, (x, -0.7, 0.3), bm, None, verts=12, coll=coll)
    for k, (x, y) in enumerate(((-30.0, -3.2), (-4.0, -6.6), (40.0, -3.0), (-48.0, -5.5))):
        crates(f"{P}crates{k}", (x, y, 0.0), coll, seed=k)
        _near(f"{P}crates{k}", x, y, 2.0)
    for k, x in enumerate((-36.0, -20.0, -4.0, 12.0, 28.0, 44.0)):
        lamp(f"{P}lamp{k}", (x, -8.2, 0.0), coll)
        _near(f"{P}lamp{k}", x, -8.2, 0.4)
    for k in range(3):
        nm = f"{P}stall{k}"
        stall(nm, (STALLS[0] + k * 3.4, STALLS[1], 0.0), coll, col=["#C8402E", "#2E6A9A", "#E8A030"][k], seed=k)
        _near(nm, STALLS[0] + k * 3.4, STALLS[1], 1.6)
    board_post(f"{P}hafenboard", f"{P}sign_hafen.png", (1.2, 0.36), (-8.0, -1.6, 0.0), D(180), coll)
    _near(f"{P}hafenboard", -8.0, -1.6, 0.8)
    for k, (x, y, a, c) in enumerate(((-24.0, 4.0, 0.2, "#2E5A8A"), (-14.0, 3.0, -0.3, "#8A3A2A"),
                                      (8.0, 3.6, 0.1, "#3A7A5A"), (52.0, 4.2, -0.2, "#C8A040"))):
        boat(f"{P}boat{k}", (x, y, SEA_Z + 0.05), a, coll, col=c)
    # the tea house: an awning, two small tables with stools, the TEE board above the door
    tx, ty = TEA
    box(f"{P}tea_awn", (5.0, 2.4, 0.08), (tx, ty + 1.2, 2.9), mat("#C8402E", rough=0.8), None, rot=(D(-10), 0, 0),
        bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{P}tea_awnpole{sx}", (0.08, 0.08, 2.7), (tx + sx * 2.3, ty + 2.3, 1.35), wood(WOOD_D), None, bevel=0,
            coll=coll)
        cylinder(f"{P}tea_table{sx}", 0.4, 0.06, (tx + sx * 1.3, ty + 1.6, 0.75), wood("#A87A4A"), None, verts=14,
                 coll=coll)
        cylinder(f"{P}tea_tleg{sx}", 0.05, 0.75, (tx + sx * 1.3, ty + 1.6, 0.375), wood(WOOD_D), None, verts=8,
                 coll=coll)
    konak(f"{P}teahouse", tx, ty, coll, k=1, w=5.2, d=7.0)
    decal(f"{P}tea_sign", f"{P}sign_tee.png", (0.8, 0.3), (tx, ty + 0.66, 2.6), rot=(0, 0, D(180)), coll=coll,
          rough=0.7)
    for k, x in enumerate((-56.0, -10.0, 30.0, 62.0)):
        PR.tree(f"{P}plane{k}", (x, -8.6, 0.0), coll, kind="oak", s=0.9, seed=k)
        _near(f"{P}plane{k}", x, -8.6, 2.2)


def warship(name, loc, rot_z, coll, s=1.0):
    """A grey blocky warship of 1919 (no flag, no markings): hull with a pointed bow (towards local -X), deck at
    SHIP_DECK_Z, bridge, two funnels, two masts, two gun turrets with barrels along the axis. Root = waterline."""
    root = empty(name, loc, None, coll)
    root.rotation_euler = (0, 0, rot_z)
    hm = mat(GREY_SHIP, rough=0.5, noise=0.06)
    dm = mat("#5E666E", rough=0.6)
    L, W = 42.0 * s, 7.0 * s
    H0, H1 = -2.5, SHIP_DECK_Z - SEA_Z
    g = Geo()
    hw = W / 2
    xs = (-L / 2 + 8 * s, L / 2)
    g.v += [(xs[0], -hw, H0), (xs[1], -hw, H0), (xs[1], hw, H0), (xs[0], hw, H0),
            (xs[0], -hw, H1), (xs[1], -hw, H1), (xs[1], hw, H1), (xs[0], hw, H1),
            (-L / 2, 0, H0 + 1.0), (-L / 2 - 1.0 * s, 0, H1 + 0.4)]
    g.f += [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6),
            (0, 4, 9, 8), (3, 8, 9, 7), (4, 7, 9), (0, 8, 3)]
    g.obj(f"{name}_hull", hm, coll, parent=root)
    box(f"{name}_stripe", (L - 8 * s, W + 0.04, 0.3), (4 * s, 0, 0.0), mat("#4A4E54", rough=0.6), root, bevel=0,
        coll=coll)
    box(f"{name}_deck", (L - 8.4 * s, W - 0.3, 0.1), (4 * s, 0, H1 + 0.02), dm, root, bevel=0, coll=coll)
    box(f"{name}_bridge", (6.0 * s, 4.6 * s, 4.0 * s), (-6.0 * s, 0, H1 + 2.0 * s), hm, root, bevel=0.05, coll=coll)
    box(f"{name}_bridge2", (4.0 * s, 4.0 * s, 2.0 * s), (-6.5 * s, 0, H1 + 5.0 * s), hm, root, bevel=0.05, coll=coll)
    box(f"{name}_bwin", (0.1, 3.2 * s, 0.5 * s), (-8.52 * s, 0, H1 + 5.2 * s), mat("#1E242A", rough=0.2), root,
        bevel=0, coll=coll)
    for k, fx in enumerate((0.0, 5.0)):
        cylinder(f"{name}_funnel{k}", 1.1 * s, 6.0 * s, (fx * s, 0, H1 + 3.0 * s), hm, root, verts=16, coll=coll)
        cylinder(f"{name}_ftop{k}", 1.15 * s, 0.6 * s, (fx * s, 0, H1 + 5.8 * s), mat("#2A2C30", rough=0.6), root,
                 verts=16, coll=coll)
    for k, mx in enumerate((-9.0, 12.0)):
        cylinder(f"{name}_mast{k}", 0.18 * s, 14.0 * s, (mx * s, 0, H1 + 7.0 * s), dm, root, verts=8, coll=coll)
        box(f"{name}_yard{k}", (0.15, 4.0 * s, 0.15), (mx * s, 0, H1 + 11.0 * s), dm, root, bevel=0, coll=coll)
    for k, (tx, d) in enumerate(((-13.5, -1), (16.0, 1))):
        tr = empty(f"{name}_turret{k}", (tx * s, 0, H1 + 0.1), root, coll)
        cylinder(f"{name}_tbase{k}", 1.8 * s, 1.4 * s, (0, 0, 0.7 * s), hm, tr, verts=18, coll=coll)
        box(f"{name}_thouse{k}", (3.0 * s, 2.8 * s, 1.2 * s), (0, 0, 1.8 * s), hm, tr, bevel=0.15, coll=coll)
        for j in (-1, 1):
            box(f"{name}_barrel{k}{j}", (4.0 * s, 0.3 * s, 0.3 * s), (d * 3.2 * s, j * 0.6 * s, 1.8 * s), dm, tr,
                bevel=0.05, coll=coll)
    rail = Geo()
    for side in (-1, 1):
        for k in range(16):
            rail.prism(-12.0 * s + k * 2.0 * s, side * (W / 2 - 0.2), H1, 0.04, 1.0, n=5)
        rail.box(4 * s, side * (W / 2 - 0.2), H1 + 1.0, L - 9 * s, 0.05, 0.05)
    rail.obj(f"{name}_rail", dm, coll, parent=root)
    # a little bow wave and wake (white, low)
    for k, (wx, wy) in enumerate(((-L / 2 - 0.6, 0.0), (-L / 2 + 3.0, 2.0), (-L / 2 + 3.0, -2.0))):
        wv = sphere(f"{name}_foam{k}", 1.2, (wx, wy * s, 0.06), mat("#E8EEF2", rough=0.6), root, segs=10, coll=coll)
        wv.scale = (1.6, 0.8, 0.2)
    root["tk_foam"] = 1
    return root


def ship_at(name, f, loc, rot_z=0.0):
    """Puts a warship at loc (waterline: z = SEA_Z) from frame f on."""
    key(bpy.data.objects[name], f, loc=(loc[0], loc[1], SEA_Z), rot=(0, 0, rot_z))


def ship_sail(name, f0, f1, p0, p1, rot_z=0.0, bob=0.08):
    """A warship sails steadily from p0 to p1 (slow, a gentle bob and roll)."""
    ob = bpy.data.objects[name]
    n = max(1, f1 - f0)
    f = f0
    while f <= f1 + 30:
        t = (f - f0) / n
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        key(ob, f, loc=(x, y, SEA_Z + bob * math.sin(f * 0.12)), rot=(D(0.8) * math.sin(f * 0.09), 0, rot_z))
        f += 6
    smooth(ob)


def gulls(name, center, f0, f1, n=5, seed=3, r=6.0, coll=None):
    """White gulls circling slowly over the water (wings beating gently)."""
    rr = random.Random(seed)
    wm = mat("#F2F2EE", rough=0.6)
    gm = mat("#9AA0A8", rough=0.6)
    out = []
    for k in range(n):
        g = empty(f"{name}{k}", center, None, coll)
        box(f"{name}{k}_b", (0.5, 0.16, 0.14), (0, 0, 0), wm, g, bevel=0.04, coll=coll)
        wl = []
        for sy in (-1, 1):
            w = empty(f"{name}{k}_wp{sy}", (0, sy * 0.06, 0.02), g, coll)
            box(f"{name}{k}_w{sy}", (0.2, 0.55, 0.03), (0, sy * 0.28, 0), gm, w, bevel=0, coll=coll)
            wl.append((w, sy))
        rad = r * rr.uniform(0.6, 1.2)
        ph = rr.uniform(0, 2 * math.pi)
        h = rr.uniform(-1.5, 2.0)
        sp = rr.uniform(0.018, 0.03) * (1 if k % 2 else -1)
        f = f0
        while f <= f1 + 30:
            a = ph + sp * (f - f0)
            key(g, f, loc=(center[0] + math.cos(a) * rad, center[1] + math.sin(a) * rad,
                           center[2] + h + 0.4 * math.sin(f * 0.07 + k)),
                rot=(D(-14 if sp > 0 else 14), 0, a + (math.pi / 2 if sp > 0 else -math.pi / 2)))
            f += 4
        f = f0
        up = True
        while f <= f1 + 30:
            for w, sy in wl:
                key(w, f, rot=(D(sy * (24 if up else -14)), 0, 0))
            up = not up
            f += 7
        out.append(g)
    return out


def istanbul(coll):
    ist_ground(coll)
    ist_houses(coll)
    ist_quay(coll)
    palace(coll)
    tower(coll)
    dome_hall(coll)
    for k, nm in enumerate(SHIPS):
        warship(nm, (900.0 + k * 60.0, SHIP_LANE_Y + k * 18.0, SEA_Z), 0.0, coll, s=[1.0, 0.9, 1.1][k])
    # a gangway (stands ready on the quay at the dock; shots that need it show it)
    gw = empty(f"{P}gangway", (DOCK[0] + 2.0, -1.2, 0.0), None, coll)       # from the quay (y = -2.8) up to the
    box(f"{P}gangway_b", (1.2, 5.16, 0.12), (0, 0.5, 1.55), wood("#9A7448"), gw, rot=(D(35.5), 0, 0), bevel=0.02,
        coll=coll)                                                          # deck edge (y = 1.4, z = 3.05)
    for sx in (-1, 1):
        box(f"{P}gangway_r{sx}", (0.06, 5.16, 0.06), (sx * 0.58, -0.02, 2.28), wood(WOOD_D), gw,
            rot=(D(35.5), 0, 0), bevel=0, coll=coll)
    K.clouds(coll, center=(0.0, 0.0), seed=7, n=16, rmin=300, rmax=650, zmin=150, zmax=260)


# =============================================================================== the throne hall
def throne_hall(coll):
    """The sultan's throne hall (x = TX): carpet runner, tiled walls with arches, columns, the golden throne on a
    dais at the back (north), lanterns, the wall map (no names), the open side (south) for the camera."""
    x0 = TX
    box(f"{P}h_floor", (20.0, 16.0, 0.2), (x0, 0.0, -0.1), mat("#E2D8C4", rough=0.4, noise=0.06, pattern="tiles",
                                                                 pscale=1.4),
        None, bevel=0, coll=coll)
    decal(f"{P}h_carpet", f"{P}carpet.png", (11.0, 4.0), (x0, -1.0, 0.012), rot=(D(-90), 0, D(90)), coll=coll,
          rough=0.9)
    wm = mat("#ECE2CC", rough=0.8)
    box(f"{P}h_back", (20.0, 0.4, 6.4), (x0, 7.2, 3.2), wm, None, bevel=0, coll=coll)
    for i in range(3):
        decal(f"{P}h_backd{i}", f"{P}hallwall.png", (6.0, 4.0), (x0 - 6.0 + i * 6.0, 6.98, 2.0), coll=coll, rough=0.6)
    for sx in (-1, 1):
        box(f"{P}h_side{sx}", (0.4, 16.0, 6.4), (x0 + sx * 9.6, 0.0, 3.2), wm, None, bevel=0, coll=coll)
        for i in range(2):
            decal(f"{P}h_sided{sx}{i}", f"{P}hallwall.png", (6.0, 4.0), (x0 + sx * 9.38, 3.0 - i * 6.0, 2.0),
                  rot=(0, 0, D(90 * sx)), coll=coll, rough=0.6)
    box(f"{P}h_ceiling", (20.0, 16.0, 0.3), (x0, 0.0, 6.5), mat("#C8B898", rough=0.8, pattern="tiles", pscale=2.0),
        None, bevel=0, coll=coll)
    gm = mat("#D8A838", rough=0.3, metal=0.8)
    cm = mat("#F0E6D2", rough=0.5, noise=0.04)
    for k, (cx, cy) in enumerate(((-4.6, 2.6), (4.6, 2.6), (-4.6, -2.8), (4.6, -2.8))):
        col = cylinder(f"{P}h_col{k}", 0.38, 6.0, (x0 + cx, cy, 3.0), cm, None, verts=16, coll=coll)
        box(f"{P}h_cap{k}", (0.95, 0.95, 0.3), (0, 0, 3.15), gm, col, bevel=0.03, coll=coll)
        box(f"{P}h_foot{k}", (0.95, 0.95, 0.3), (0, 0, -2.85), cm, col, bevel=0.03, coll=coll)
        _near(f"{P}h_col{k}", x0 + cx, cy, 0.6)
    # the dais and the golden throne
    box(f"{P}h_dais", (7.0, 3.4, 0.5), (x0, 5.2, 0.25), mat("#8A1E26", rough=0.8), None, bevel=0.03, coll=coll)
    box(f"{P}h_step", (4.0, 0.7, 0.25), (x0, 3.2, 0.125), mat("#8A1E26", rough=0.8), None, bevel=0.03, coll=coll)
    tz = THRONE[2]
    box(f"{P}throne_seat", (1.6, 1.1, 0.6), (x0, THRONE[1], tz + 0.3), gm, None, bevel=0.05, coll=coll)
    box(f"{P}throne_cush", (1.4, 0.95, 0.14), (x0, THRONE[1] - 0.02, tz + 0.66), mat("#B8202A", rough=0.7), None,
        bevel=0.05, coll=coll)
    box(f"{P}throne_back", (1.8, 0.3, 2.6), (x0, THRONE[1] + 0.6, tz + 1.3), gm, None, bevel=0.06, coll=coll)
    box(f"{P}throne_backc", (1.3, 0.1, 1.7), (x0, THRONE[1] + 0.43, tz + 1.4), mat("#B8202A", rough=0.7), None,
        bevel=0.04, coll=coll)
    sphere(f"{P}throne_knob", 0.22, (x0, THRONE[1] + 0.6, tz + 2.75), gm, None, segs=12, coll=coll)
    for sx in (-1, 1):
        box(f"{P}throne_arm{sx}", (0.24, 1.1, 0.5), (x0 + sx * 0.82, THRONE[1], tz + 0.85), gm, None, bevel=0.05,
            coll=coll)
        cylinder(f"{P}h_vase{sx}", 0.3, 1.0, (x0 + sx * 2.6, 5.6, 1.0), mat("#2E5A9A", rough=0.3), None, verts=14,
                 coll=coll)
    # the wall map in a golden frame
    mx, my, mz = MAPWALL
    box(f"{P}h_mapframe", (2.6, 0.08, 1.8), (mx, my + 0.08, mz), gm, None, bevel=0.03, coll=coll)
    decal(f"{P}h_map", f"{P}map_wall.png", (2.4, 1.6), (mx, my + 0.02, mz), coll=coll, rough=0.7)
    # high windows (bright) + lanterns + lights
    skym = mat("#5E9CDA", emit="#7FB4EA", emit_strength=0.35)
    for k in range(4):
        wx = x0 - 6.6 + k * 4.4
        box(f"{P}h_win{k}", (1.2, 0.1, 1.6), (wx, 6.98, 5.2), skym, None, bevel=0, coll=coll)   # sky behind
        box(f"{P}h_winf{k}", (1.36, 0.06, 1.76), (wx, 6.99, 5.2), gm, None, bevel=0.02, coll=coll)
        box(f"{P}h_winv{k}", (0.07, 0.06, 1.6), (wx, 6.9, 5.2), gm, None, bevel=0, coll=coll)        # lattice
        box(f"{P}h_winh{k}", (1.2, 0.06, 0.07), (wx, 6.9, 5.35), gm, None, bevel=0, coll=coll)
    for k, (lx, ly) in enumerate(((-3.0, 0.0), (3.0, 0.0), (-3.0, 4.0), (3.0, 4.0))):
        cylinder(f"{P}h_chain{k}", 0.02, 1.4, (x0 + lx, ly, 5.6), gm, None, verts=6, coll=coll)
        box(f"{P}h_lantern{k}", (0.4, 0.4, 0.6), (x0 + lx, ly, 4.6), mat("#F2D890", emit="#FFD890", emit_strength=2.0),
            None, bevel=0.04, coll=coll)
        C.point(f"{P}h_light{k}", (x0 + lx, ly, 4.2), power=220, color="#FFD8A0", radius=0.4)
    C.point(f"{P}h_fill", (x0, -2.0, 3.5), power=500, color="#FFE8D0", radius=1.0)


# =============================================================================== the map room
def map_room(coll):
    """Atatürk's map room (x = MX): wooden walls, the map table with the blank map, a lamp, chairs, a shelf, a
    window with the sky."""
    x0 = MX
    box(f"{P}m_floor", (12.0, 10.0, 0.2), (x0, 0.0, -0.1), wood("#7A5232", pscale=0.6), None, bevel=0, coll=coll)
    wm = mat("#9A6A40", rough=0.8)
    box(f"{P}m_back", (12.0, 0.3, 4.4), (x0, 4.6, 2.2), wm, None, bevel=0, coll=coll)
    for i in range(3):
        decal(f"{P}m_backd{i}", f"{P}woodwall.png", (4.0, 3.0), (x0 - 4.0 + i * 4.0, 4.43, 1.5), coll=coll, rough=0.8)
    for sx in (-1, 1):
        box(f"{P}m_side{sx}", (0.3, 10.0, 4.4), (x0 + sx * 6.0, 0.0, 2.2), wm, None, bevel=0, coll=coll)
        for i in range(2):
            decal(f"{P}m_sided{sx}{i}", f"{P}woodwall.png", (4.0, 3.0), (x0 + sx * 5.83, 2.0 - i * 4.0, 1.5),
                  rot=(0, 0, D(90 * sx)), coll=coll, rough=0.8)
    box(f"{P}m_ceiling", (12.0, 10.0, 0.25), (x0, 0.0, 4.5), mat("#7A5232", rough=0.8), None, bevel=0, coll=coll)
    # the window (bright sky) on the back wall, left
    box(f"{P}m_window", (1.8, 0.1, 1.5), (x0 - 3.6, 4.42, 2.3), mat("#CFE2F4", emit="#DDEBFA", emit_strength=1.4),
        None, bevel=0, coll=coll)
    for k in range(3):
        box(f"{P}m_wbar{k}", (0.06 if k < 2 else 1.9, 0.08, 1.6 if k < 2 else 0.06),
            (x0 - 3.6 + (k - 0.5) * 0.6 if k < 2 else x0 - 3.6, 4.36, 2.3), wood(WOOD_D), None, bevel=0, coll=coll)
    box(f"{P}m_wframe", (2.0, 0.1, 1.7), (x0 - 3.6, 4.44, 2.3), wood(WOOD_D), None, bevel=0, coll=coll)
    # the map table
    tx, ty, _ = MTABLE
    tm = wood("#6A4424", pscale=0.4)
    box(f"{P}m_table", (2.5, 1.8, 0.1), (tx, ty, MTABLE_Z - 0.05), tm, None, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}m_tleg{sx}{sy}", (0.12, 0.12, MTABLE_Z - 0.1), (tx + sx * 1.1, ty + sy * 0.75,
                                                                      (MTABLE_Z - 0.1) / 2),
                tm, None, bevel=0.01, coll=coll)
    decal(f"{P}m_map", f"{P}map_table.png", (2.0, 1.4), (tx, ty, MAP_Z), rot=(D(-90), 0, 0), coll=coll, rough=0.8)
    # lamp over the table, shelf, chairs, a globe-less side table with papers
    cylinder(f"{P}m_lampcord", 0.015, 1.4, (tx, ty, 3.75), mat("#2A2A2E"), None, verts=6, coll=coll)
    frustum(f"{P}m_lampshade", 0.42, 0.14, 0.3, (tx, ty, 2.9), mat("#2E4A3A", rough=0.4), None, coll=coll)
    sphere(f"{P}m_bulb", 0.1, (tx, ty, 2.78), mat("#FFF0C8", emit="#FFE8B0", emit_strength=3.0), None, segs=10,
           coll=coll)
    C.point(f"{P}m_light", (tx, ty, 2.6), power=260, color="#FFDCA8", radius=0.3)
    C.point(f"{P}m_fill", (tx, ty - 4.0, 2.4), power=360, color="#FFEEDC", radius=1.0)
    PR.bookshelf(f"{P}m_shelf", (x0 + 3.2, 4.2, 0.0), 0.0, w=2.4, h=2.2, coll=coll)
    for k, (cx, cy, a) in enumerate(((tx - 1.6, ty + 0.2, D(-90)), (tx + 1.6, ty - 0.2, D(90)))):
        ch = empty(f"{P}m_chair{k}", (cx, cy, 0.0), None, coll)
        ch.rotation_euler = (0, 0, a)
        box(f"{P}m_chair{k}_s", (0.6, 0.6, 0.08), (0, 0, 0.62), tm, ch, bevel=0.02, coll=coll)
        box(f"{P}m_chair{k}_b", (0.6, 0.08, 0.8), (0, 0.28, 1.04), tm, ch, bevel=0.02, coll=coll)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(f"{P}m_chair{k}_l{sx}{sy}", (0.06, 0.06, 0.62), (sx * 0.26, sy * 0.26, 0.31), tm, ch, bevel=0,
                    coll=coll)
        _near(f"{P}m_chair{k}", cx, cy, 0.5)
    box(f"{P}m_papers", (0.4, 0.3, 0.03), (tx + 0.8, ty - 0.55, MTABLE_Z + 0.015), mat("#EEE6D2", rough=0.8), None,
        rot=(0, 0, D(12)), bevel=0, coll=coll)


# =============================================================================== the small town in the steppe
def ank_z(x, y):
    """The steppe: flat around the town, the citadel hill in the north, rolling dry hills further out."""
    u, v = x - AX, y
    r0 = math.hypot(u, v)
    rc = math.hypot(x - CITADEL[0], y - CITADEL[1])
    z = CITADEL_Z * ss((38.0 - rc) / 26.0)
    z += 5.0 * ss((r0 - 80.0) / 120.0) + 3.0 * math.sin(u * 0.03) * math.cos(v * 0.025) * ss((r0 - 60.0) / 60.0)
    z += 34.0 * ss((r0 - 280.0) / 240.0) * (0.7 + 0.3 * math.sin(math.atan2(v, u) * 3.0))
    return z


def mud_house(name, x, y, coll, k=0, rot=0.0, w=5.0, d=4.6, h=3.0, z=None):
    """A low mud-brick house with a flat roof (front faces -Y before rot): decal tk_mud{k}, a parapet, beam ends."""
    z = ank_z(x, y) - 0.3 if z is None else z
    root = empty(name, (x, y, z), None, coll)
    root.rotation_euler = (0, 0, rot)
    m = mat(MUD[k % 3], rough=0.95, noise=0.14)
    box(f"{name}_wall", (w, d, h + 0.3), (0, d / 2, (h + 0.3) / 2), m, root, bevel=0.08, coll=coll)
    decal(f"{name}_front", f"{P}mud{k % 3}.png", (w - 0.1, h), (0, -0.02, 0.3 + h / 2), root, coll=coll, rough=0.95)
    box(f"{name}_roof", (w + 0.3, d + 0.3, 0.22), (0, d / 2, h + 0.4), mat("#A8885E", rough=0.95, noise=0.1), root,
        bevel=0.05, coll=coll)
    for j in range(5):
        cylinder(f"{name}_beam{j}", 0.08, 0.5, (-w / 2 + 0.5 + j * (w - 1.0) / 4, -0.2, h + 0.15), wood(WOOD_D), root,
                 rot=(D(90), 0, 0), verts=8, coll=coll)
    return root


FINE = (AX - 92.0, AX + 92.0, -92.0, 112.0)        # the fine ground mesh around the town (4 m steps)


def ank_ground(coll):
    gm = mat("#B8A070", rough=0.97, noise=0.2)

    def coarse(x, y):                              # under the fine mesh: 8 cm lower (never two surfaces together)
        inside = FINE[0] + 1 < x < FINE[1] - 1 and FINE[2] + 1 < y < FINE[3] - 1
        return ank_z(x, y) - (0.08 if inside else 0.0)
    grid(f"{P}steppe", AX - 640.0, AX + 640.0, -640.0, 640.0, 16.0, coarse, gm, coll)
    grid(f"{P}steppe_fine", FINE[0], FINE[1], FINE[2], FINE[3], 4.0, ank_z, gm, coll)
    for i in range(3):
        for j in range(3):
            decal(f"{P}steppe_d{i}{j}", f"{P}steppe.png", (14.0, 14.0), (AX - 40.0 + i * 40.0, -40.0 + j * 28.0,
                                                                          0.008),
                  rot=(D(-90), 0, D(30 * (i + j))), coll=coll, rough=0.97)
    for k in range(4):
        decal(f"{P}street_d{k}", f"{P}dirt.png", (6.0, 14.0), (AX, -30.0 + k * 13.5, 0.012 + 0.001 * (k % 2)),
              rot=(D(-90), 0, 0), coll=coll, rough=0.97)
    for k in range(8):                                           # the dusty road from the south into the town
        decal(f"{P}road_d{k}", f"{P}dirt.png", (6.0, 14.0), (AX + 0.4 * math.sin(k * 0.9), -142.0 + k * 14.0,
                                                             ank_z(AX, -142.0 + k * 14.0) + 0.2),
              rot=(D(-90), 0, 0), coll=coll, rough=0.97)
    decal(f"{P}square_d", f"{P}dirt.png", (14.0, 14.0), (AX, 3.0, 0.014), rot=(D(-90), 0, D(90)), coll=coll,
          rough=0.97)
    # dry grass tufts (merged), stones
    r = random.Random(61)
    gr = Geo()
    st = Geo()
    for k in range(900):
        a, rad = r.uniform(0, 2 * math.pi), r.uniform(8, 200)
        x, y = AX + math.cos(a) * rad, math.sin(a) * rad
        if abs(x - AX) < 4.0 and -34 < y < 14:
            continue
        if abs(x - AX) < 14 and -14 < y < 16:
            continue
        z = ank_z(x, y)
        gr.cone(x, y, z - 0.05, r.uniform(0.15, 0.35), r.uniform(0.3, 0.7), n=5, a0=r.uniform(0, 1))
        if k % 6 == 0:
            st.prism(x + 0.6, y, z - 0.1, r.uniform(0.2, 0.5), r.uniform(0.15, 0.4), n=5)
    gr.obj(f"{P}grass", mat("#C8B060", rough=0.95, noise=0.2), coll, shadow=False)
    st.obj(f"{P}stones", mat("#A0968A", rough=0.95, noise=0.12), coll)


def citadel(coll):
    """The castle on the hill: a ring of stone walls with square towers and crenellations, a gate."""
    cx, cy = CITADEL
    z0 = CITADEL_Z - 1.0
    sm = stone("#B8A88A", 1.2)
    wall = Geo()
    cren = Geo()
    n = 10
    R = 15.0
    pts = [(cx + R * math.cos(2 * math.pi * k / n), cy + R * 0.8 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        (x1, y1), (x2, y2) = pts[k], pts[(k + 1) % n]
        L = math.hypot(x2 - x1, y2 - y1)
        a = math.atan2(y2 - y1, x2 - x1)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        wall.box(mx, my, z0 - 3.0, L, 1.6, 9.0, ang=a)
        for j in range(int(L / 1.4)):
            t = (j + 0.5) / int(L / 1.4)
            cren.box(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, z0 + 6.0, 0.7, 1.7, 0.8, ang=a)
    for k, (x, y) in enumerate(pts):
        wall.box(x, y, z0 - 3.0, 3.4, 3.4, 12.0)
        for j in range(4):
            a = j * math.pi / 2
            cren.box(x + 1.4 * math.cos(a), y + 1.4 * math.sin(a), z0 + 9.0, 0.9, 0.9, 0.9)
    wall.box(cx, cy + 2.0, z0 - 2.0, 8.0, 6.0, 14.0)          # the keep
    wall.obj(f"{P}citadel", sm, coll)
    cren.obj(f"{P}citadel_cren", mat("#C2B294", rough=0.9, noise=0.12), coll)
    box(f"{P}citadel_gate", (3.0, 0.4, 4.0), (cx, cy - R * 0.8 - 0.6, z0 + 1.0), mat("#4A3A2A", rough=0.8), None,
        bevel=0.05, coll=coll)
    # houses climbing the citadel hill (merged)
    r = random.Random(73)
    walls = [Geo() for _ in range(3)]
    roofs = Geo()
    for k in range(70):
        a = r.uniform(math.pi * 1.05, math.pi * 1.95)
        rad = r.uniform(17, 34)
        x, y = cx + math.cos(a) * rad, cy + math.sin(a) * rad * 0.9
        if y < 18 or (x > AX + 18 and y < 46):
            continue
        z = ank_z(x, y)
        w, d, h = r.uniform(4, 6), r.uniform(4, 5), r.uniform(2.6, 3.4)
        walls[k % 3].box(x, y, z - 1.0, w, d, h + 1.0)
        roofs.box(x, y, z + h, w + 0.3, d + 0.3, 0.22)
    for k, g in enumerate(walls):
        g.obj(f"{P}hillhouses{k}", mat(MUD[k], rough=0.95, noise=0.12), coll)
    roofs.obj(f"{P}hillroofs", mat("#A8885E", rough=0.95), coll)


def town(coll):
    """The street (N-S along x = AX), mud-brick houses on both sides, the square with the well, the platform and the
    old stone building, the tea house, poplars, the town board at the entrance, the rocky outcrop."""
    r = random.Random(29)
    k = 0
    for y in (-12.0, -6.4, 14.0, 19.6, 25.0):
        for side in (-1, 1):
            x = AX + side * 4.2
            nm = f"{P}mud{k}"
            mud_house(nm, x + side * 2.3, y, coll, k=k, rot=D(-90 * side), w=r.uniform(4.6, 5.4), d=4.6)
            _near(nm, x + side * 2.3, y, 2.4)
            k += 1
    for y in (-1.0, 5.0):                                        # the square: houses further out
        for side in (-1, 1):
            nm = f"{P}mud{k}"
            mud_house(nm, AX + side * 11.0, y, coll, k=k, rot=D(-90 * side), w=5.2)
            k += 1
    # more houses scattered behind (merged)
    walls = [Geo() for _ in range(3)]
    roofs = Geo()
    for j in range(60):
        x, y = AX + r.choice([-1, 1]) * r.uniform(14, 46), r.uniform(-24, 30)
        z = ank_z(x, y)
        w, d, h = r.uniform(4, 6), r.uniform(4, 5.5), r.uniform(2.6, 3.4)
        if x > AX + 18 and -16 < y < 42:                          # leave the construction site free
            continue
        walls[j % 3].box(x, y, z - 0.5, w, d, h + 0.5, ang=r.uniform(-0.1, 0.1))
        roofs.box(x, y, z + h, w + 0.3, d + 0.3, 0.22)
    for j, g in enumerate(walls):
        g.obj(f"{P}townhouses{j}", mat(MUD[j], rough=0.95, noise=0.12), coll)
    roofs.obj(f"{P}townroofs2", mat("#A8885E", rough=0.95), coll)
    # the old stone building north of the square
    ox, oy = OLDHALL
    root = empty(f"{P}oldhall", (ox, oy, 0.0), None, coll)
    box(f"{P}oldhall_b", (12.0, 6.0, 5.0), (0, 0, 2.5), stone("#C8B898", 0.9), root, bevel=0.05, coll=coll)
    hip_roof(f"{P}oldhall_roof", (12.8, 6.8), 2.0, (0, 0, 5.0), mat(TILE, rough=0.85, pattern="tiles", pscale=0.5),
             root, coll)
    for j in range(5):
        box(f"{P}oldhall_w{j}", (0.9, 0.12, 1.6), (-4.4 + j * 2.2, -3.02, 3.0), mat("#2E3440", rough=0.3), root,
            bevel=0.02, coll=coll)
    box(f"{P}oldhall_door", (1.6, 0.12, 2.6), (0, -3.02, 1.3), wood(WOOD_D), root, bevel=0.02, coll=coll)
    # the wooden platform (faces south) with steps and a plain rail
    px, py, _ = PLATFORM
    pw = wood("#A87A4A", pscale=0.4)
    box(f"{P}platform", (4.4, 3.0, PLATFORM_Z), (px, py, PLATFORM_Z / 2), pw, None, bevel=0.03, coll=coll)
    for j in range(3):
        box(f"{P}platform_step{j}", (1.4, 0.4, PLATFORM_Z * (j + 1) / 4), (px + 2.9, py - 1.0 + j * 0.4,
                                                                          PLATFORM_Z * (j + 1) / 8),
            pw, None, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        box(f"{P}platform_post{sx}", (0.1, 0.1, 1.0), (px + sx * 2.1, py + 1.4, PLATFORM_Z + 0.5), wood(WOOD_D), None,
            bevel=0, coll=coll)
    box(f"{P}platform_rail", (4.3, 0.08, 0.08), (px, py + 1.4, PLATFORM_Z + 0.95), wood(WOOD_D), None, bevel=0,
        coll=coll)
    # the well
    wx, wy = AX + 6.0, 2.6
    cylinder(f"{P}well", 0.9, 0.8, (wx, wy, 0.4), stone("#B8A88A", 0.5), None, verts=16, coll=coll)
    for sx in (-1, 1):
        box(f"{P}well_post{sx}", (0.12, 0.12, 1.8), (wx + sx * 0.8, wy, 1.3), wood(WOOD_D), None, bevel=0, coll=coll)
    box(f"{P}well_beam", (1.8, 0.12, 0.12), (wx, wy, 2.2), wood(WOOD_D), None, bevel=0, coll=coll)
    cylinder(f"{P}well_bucket", 0.18, 0.3, (wx, wy, 1.4), wood("#8A5A30"), None, verts=10, coll=coll)
    _near(f"{P}well", wx, wy, 1.2)
    # tea house (east side of the street) with its board
    board_post(f"{P}teaboard", f"{P}sign_tee.png", (0.8, 0.3), (AX + 4.0, -8.6, 0.0), 0.0, coll, h=2.2)
    _near(f"{P}teaboard", AX + 4.0, -8.6, 0.5)
    for j, (x, y) in enumerate(((AX + 3.2, -10.4), (AX + 3.2, -7.0))):
        box(f"{P}bench{j}", (0.5, 1.6, 0.45), (x, y, 0.225), wood("#9A6E40"), None, bevel=0.02, coll=coll)
    # the town board at the entrance: two posts and blank planks (the name comes only in the reveal shot)
    sx_, sy_, _ = TOWN_SIGN
    sr = empty(f"{P}townsign", (sx_, sy_, 0.0), None, coll)
    for s in (-1, 1):
        box(f"{P}townsign_post{s}", (0.16, 0.16, TOWN_SIGN_Z + 0.5), (s * 1.0, 0.06, (TOWN_SIGN_Z + 0.5) / 2),
            wood(WOOD_D), sr, bevel=0.01, coll=coll)
    box(f"{P}townsign_b", (2.3, 0.08, 0.9), (0, 0.0, TOWN_SIGN_Z), wood("#B8905A"), sr, bevel=0.02, coll=coll)
    decal(f"{P}townsign_d", f"{P}sign_blank.png", (2.2, 0.8), (0, -0.045, TOWN_SIGN_Z), sr, coll=coll, rough=0.8)
    # poplars along the street ends, a few dry bushes
    pg = Geo()
    for j, (x, y) in enumerate(((AX - 8, -24), (AX + 9, -26), (AX - 9, -16), (AX + 13, 22), (AX - 14, 26),
                                (AX - 20, -8), (AX + 18, -14), (AX - 26, 12))):
        z = ank_z(x, y)
        pg.prism(x, y, z, 0.25, 2.0, n=6)
        pg.cone(x, y, z + 1.6, 1.2, 9.0, n=10)
        _near(f"{P}poplars", x, y, 1.2)
    pg.obj(f"{P}poplars", mat("#7A9A44", rough=0.9, noise=0.15), coll)
    # the rocky outcrop at the edge of town (Atatürk looks over the steppe from there)
    ox_, oy_ = OUTCROP
    rk = Geo()
    rr = random.Random(5)
    rk.prism(ox_, oy_, -0.5, 3.4, OUTCROP_Z + 0.5, n=7, r_top=2.6)
    for j in range(6):
        a = rr.uniform(0, 2 * math.pi)
        rk.prism(ox_ + math.cos(a) * 3.4, oy_ + math.sin(a) * 3.4, -0.3, rr.uniform(0.8, 1.6), rr.uniform(0.6, 1.6),
                 n=6, r_top=0.6)
    rk.obj(f"{P}outcrop", mat("#9A8E7E", rough=0.95, noise=0.15), coll)


def site(coll):
    """The construction site east of the square: dirt, stacks of cut stone, scaffolding, the crane, the two new
    buildings made of floor pieces (tk_new{b}_f{k}), all listed in SITE (hidden in the 1923 shots)."""
    def S(ob):
        SITE.append(ob.name)
        return ob
    S(decal(f"{P}site_d0", f"{P}dirt.png", (14.0, 30.0), (BX + 3.0, BY + 4.0, 0.016), rot=(D(-90), 0, D(90)),
            coll=coll, rough=0.97))
    r = random.Random(81)
    stk = Geo()
    for k in range(4):
        x, y = BX - 10.0 + k * 4.0, BY - 8.6
        for j in range(3):
            stk.box(x + r.uniform(-0.1, 0.1), y, j * 0.8, 1.6, 1.0, 0.78)
    S(stk.obj(f"{P}site_stacks", mat("#D8CCB0", rough=0.85, noise=0.12), coll))
    # the crane: tower (lattice), slewing top with jib and counter-jib, trolley, rope, hook
    cx, cy = CRANE
    root = S(empty(f"{P}crane", (cx, cy, 0.0), None, coll))
    ym = mat("#E8B030", rough=0.5)
    lat = Geo()
    for sx in (-1, 1):
        for sy in (-1, 1):
            lat.box(sx * 0.8, sy * 0.8, 0.0, 0.16, 0.16, CRANE_H)
    for j in range(int(CRANE_H / 1.6)):
        z = j * 1.6
        for a in range(4):
            ang = a * math.pi / 2
            lat.box(0.8 * math.cos(ang), 0.8 * math.sin(ang), z, 0.1 if a % 2 else 1.6, 1.6 if a % 2 else 0.1, 0.1)
    lat.obj(f"{P}crane_tower", ym, coll, parent=root)
    S(bpy.data.objects[f"{P}crane_tower"])
    box(f"{P}crane_foot", (3.0, 3.0, 0.6), (0, 0, 0.3), mat("#9A968E", rough=0.9), root, bevel=0.03, coll=coll)
    slew = S(empty(f"{P}crane_slew", (0, 0, CRANE_H), root, coll))
    box(f"{P}crane_cab", (1.6, 1.6, 1.6), (0.4, -1.4, 0.4), ym, slew, bevel=0.05, coll=coll)
    box(f"{P}crane_cabwin", (0.05, 1.3, 0.8), (1.22, -1.4, 0.6), mat("#2A3440", rough=0.2), slew, bevel=0, coll=coll)
    jib = Geo()
    for sy in (-0.5, 0.5):
        jib.box(13.0, sy, 0.6, 28.0, 0.12, 0.12)
    jib.box(13.0, 0.0, 1.5, 28.0, 0.12, 0.12)
    for j in range(18):
        jib.box(-1.0 + j * 1.6, 0.0, 0.6, 0.1, 1.0, 0.1)
        jib.box(-1.0 + j * 1.6, 0.0, 0.6, 0.1, 0.1, 0.9)
    for sy in (-0.5, 0.5):
        jib.box(-5.0, sy, 0.6, 8.0, 0.12, 0.12)
    jib.box(0.0, 0.0, 0.6, 0.6, 0.6, 4.0)
    jib.obj(f"{P}crane_jib", ym, coll, parent=slew)
    box(f"{P}crane_weight", (2.0, 1.4, 1.6), (-8.0, 0, 0.0), mat("#8A8680", rough=0.9), slew, bevel=0.04, coll=coll)
    tr = S(empty(f"{P}crane_trolley", (14.0, 0, 0.5), slew, coll))
    box(f"{P}crane_trolley_b", (0.8, 1.1, 0.3), (0, 0, 0), mat("#4A4A50", rough=0.5), tr, bevel=0.02, coll=coll)
    rp = S(empty(f"{P}crane_ropep", (0, 0, -0.1), tr, coll))
    cylinder(f"{P}crane_rope", 0.04, 1.0, (0, 0, -0.5), mat("#2A2A2E", rough=0.5), rp, verts=6, coll=coll)
    rp.scale = (1.0, 1.0, 10.0)
    hk = S(empty(f"{P}crane_hook", (0, 0, -10.2), tr, coll))
    box(f"{P}crane_hook_b", (0.5, 0.4, 0.6), (0, 0, 0), mat("#C8402E", rough=0.5), hk, bevel=0.05, coll=coll)
    cylinder(f"{P}crane_hook_c", 0.12, 0.4, (0, 0, -0.5), mat("#4A4A50", rough=0.4, metal=0.5), hk, verts=8,
             coll=coll)
    # the new buildings: floor pieces (stone-coloured blocks with window rows and a cornice band)
    for b, ((x, y), (w, d), nf) in enumerate(NEW_B):
        for k in range(nf):
            fl = S(empty(f"{P}new{b}_f{k}", new_home(b, k), None, coll))
            box(f"{P}new{b}_f{k}_b", (w, d, FLOOR_H - 0.04), (0, 0, FLOOR_H / 2), mat(["#E2D2B0", "#D8C8B8"][b],
                                                                                       rough=0.85, noise=0.1),
                fl, bevel=0.04, coll=coll)
            wg = Geo()
            n = int(w / 2.2)
            for j in range(n):
                wx = -w / 2 + (j + 0.5) * w / n
                wg.box(wx, -d / 2 - 0.02, 0.8, 1.0, 0.1, 1.5)
                wg.box(wx, d / 2 + 0.02, 0.8, 1.0, 0.1, 1.5)
            wg.obj(f"{P}new{b}_f{k}_win", mat("#2E3A4A", rough=0.3), coll, parent=fl)
            box(f"{P}new{b}_f{k}_band", (w + 0.1, d + 0.1, 0.18), (0, 0, FLOOR_H - 0.09), mat("#C8B898", rough=0.85),
                fl, bevel=0.02, coll=coll)
    # scaffolding poles beside the first building
    sc = Geo()
    (x, y), (w, d), nf = NEW_B[0]
    for j in range(6):
        sc.box(x - w / 2 + j * w / 5, y - d / 2 - 1.2, 0.0, 0.1, 0.1, 12.0)
    for z in (3.0, 6.0, 9.0):
        sc.box(x, y - d / 2 - 1.2, z, w, 0.1, 0.1)
        sc.box(x, y - d / 2 - 0.9, z - 0.06, w, 0.8, 0.06)
    S(sc.obj(f"{P}scaffold", wood("#A87A4A"), coll))


def new_home(b, k):
    """Where floor piece k of new building b sits when it is built (its bottom centre)."""
    (x, y), _, _ = NEW_B[b]
    return (x, y, k * FLOOR_H)


WAIT = {(0, 2): (BX - 12.0, BY + 20.0), (0, 3): (BX + 2.0, BY + 31.0), (1, 1): (BX + 20.0, BY + 22.0),
        (1, 2): (BX + 22.5, BY + 8.0)}


def new_wait(b, k):
    """Where floor piece k of new building b waits on the ground before the crane lifts it (all within the
    crane's reach)."""
    x, y = WAIT.get((b, k), NEW_B[b][0])
    return (x, y, 0.0)


def _crane_polar(p):
    dx, dy = p[0] - CRANE[0], p[1] - CRANE[1]
    return math.atan2(dy, dx), max(4.0, min(26.0, math.hypot(dx, dy)))


def crane_carry(piece, f0, f1, p_from, p_to, lift=6.0, top=None, piece_h=FLOOR_H, slew0=None):
    """The crane carries piece (an object whose origin is its bottom centre) from p_from to p_to between f0 and f1:
    it rises straight up, swings (slew + trolley) and comes straight down; the rope and the hook follow the piece
    all the way (keys every 2 frames, so nothing slides). top = the highest bottom z of the piece."""
    sl = bpy.data.objects[f"{P}crane_slew"]
    tr = bpy.data.objects[f"{P}crane_trolley"]
    rp = bpy.data.objects[f"{P}crane_ropep"]
    hk = bpy.data.objects[f"{P}crane_hook"]
    a0, r0 = _crane_polar(p_from)
    a1, r1 = _crane_polar(p_to)
    while a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    while a0 - a1 > math.pi:
        a1 += 2 * math.pi
    zt = top if top is not None else max(p_from[2], p_to[2]) + lift
    n = max(6, f1 - f0)
    f = f0
    while True:
        t = min(1.0, (f - f0) / n)
        u1, u2 = 0.25, 0.75
        if t < u1:                                                     # up
            s = 0.0
            z = p_from[2] + (zt - p_from[2]) * ss(t / u1)
        elif t < u2:                                                   # swing
            s = ss((t - u1) / (u2 - u1))
            z = zt
        else:                                                          # down
            s = 1.0
            z = zt + (p_to[2] - zt) * ss((t - u2) / (1 - u2))
        a = a0 + (a1 - a0) * s
        rad = r0 + (r1 - r0) * s
        x, y = CRANE[0] + math.cos(a) * rad, CRANE[1] + math.sin(a) * rad
        key(piece, f, loc=(x, y, z))
        key(sl, f, rot=(0, 0, a))
        key(tr, f, loc=(rad, 0, 0.5))
        L = max(0.5, CRANE_H + 0.5 - 0.1 - (z + piece_h + 0.9))
        key(rp, f, scale=(1.0, 1.0, L))
        key(hk, f, loc=(0, 0, -0.1 - L - 0.2))
        if t >= 1.0:
            break
        f += 2
    for ob in (piece, sl, tr, rp, hk):
        linear(ob)


def crane_idle(f, p, piece_h=FLOOR_H, z=None):
    """Parks the crane with the hook above point p (at height z of the piece bottom, or empty high up)."""
    sl = bpy.data.objects[f"{P}crane_slew"]
    tr = bpy.data.objects[f"{P}crane_trolley"]
    rp = bpy.data.objects[f"{P}crane_ropep"]
    hk = bpy.data.objects[f"{P}crane_hook"]
    a, rad = _crane_polar(p)
    zz = (p[2] if z is None else z)
    L = max(0.5, CRANE_H + 0.5 - 0.1 - (zz + piece_h + 0.9))
    key(sl, f, rot=(0, 0, a))
    key(tr, f, loc=(rad, 0, 0.5))
    key(rp, f, scale=(1.0, 1.0, L))
    key(hk, f, loc=(0, 0, -0.1 - L - 0.2))


def ankara(coll):
    ank_ground(coll)
    citadel(coll)
    town(coll)
    site(coll)
    K.clouds(coll, center=(AX, 0.0), seed=11, n=16, rmin=300, rmax=650, zmin=150, zmax=260)
    PR.bird_flock(f"{P}ank_birds", (AX - 30.0, 70.0, 40.0), coll, n=5, seed=11, speed=(0.12, 0.04), f_end=600)


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (build_world.py --world tuerkei1923)."""
    sc = bpy.context.scene
    K.sky(sc)
    NEAR.clear()
    SITE.clear()
    coll = coll or C.collection(LOC_IST)
    istanbul(coll)
    throne_hall(C.collection(LOC_THRONE))
    map_room(C.collection(LOC_MAP))
    ankara(C.collection(LOC_ANK))
    _tag()
    mood("day")
    K.only(LOC_IST)
    print("TUERKEI 1923:", len(bpy.data.objects), "objects")
    return coll
