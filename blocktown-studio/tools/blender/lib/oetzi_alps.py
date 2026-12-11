"""ÖTZI / ALPS: the high pass in the Ötztal Alps between Austria and Italy (3210 m), September 1991, and 5300
years earlier (flashbacks), plus the Ötztal valley, the research lab (1991) and the X-ray room (2001). World of
videos/06-oetzi ("Ötzi wurde ermordet").

Layout (x = east, y = north; 1 unit = 1 m; the pass basin is flat at z = 0, characters stand at GZ):
- The basin of the pass (|x| < 38, -45 < y < 55): rock and scree with snow fields, the trail running north-south
  (x = trail_x(y)), cairns along it. Around it the ground rises into rocky ridges with snow on top (one heightfield
  mesh + a snow-cap mesh, ground_z(x, y)), two big snowy horns (landmarks: HORN_W in the north-west, HORN_E in the
  south-east) and a ring of far snowy peaks. North and south the land falls away into the valleys.
- The PASS (0, 0): the SIGNPOST (yellow arrow boards ÖSTERREICH / ITALIEN, a small JOCH 3210 m board, blank backs)
  and the plain granite BORDER_STONE (no symbols, no flags).
- The glacier on the east side: its ice front (seracs, a 3 m ice wall at x = 36) and the ice draping the slope up
  to the east horn, with crevasses.
- The FIND spot (west of the pass): a rocky gully with a sheet of ice and meltwater; what sticks out of the ice is
  only a brown fur hump (a shoulder in a fur coat) and a fur-and-grass shoe (objects oz_find_*). Never a body.
- The HELIPAD (south-east) where the red police helicopter lands: oz_heli (pivots oz_heli_body, oz_heli_rotor
  spin about Z, oz_heli_trotor; POLIZEI on both sides, no emblem). heli_fly() / heli_park() / rotor().
- The mountain hut (Schutzhütte, HUT, west): stone ground floor, wooden upper floor, green shutters, a terrace
  with benches and a table, the carved sign SCHUTZHÜTTE. No flag on the pole: there is no pole.
- The ARCHER rock (north-east, flat top at ARCHER_Z): where the shadowy archer stands in the flashbacks.
Modern things (MODERN) are hidden by past() in the Copper-Age flashbacks (signpost, stone, hut, heli, cairns,
trail, the finds).
- LOC_oz_valley (x = VX): the Ötztal: meadows, a road, the big carved sign ÖTZTAL (VALLEY_SIGN), Tyrolean chalets
  with flower balconies, larches, a river with a bridge, snowy mountains all around. No church, no crosses.
- LOC_oz_lab (x = LX): the 1991 research lab: the exam table with the finds laid out (fur coat, grass cape,
  leggings, shoes, the copper axe, the bow and the quiver), articulated lamps, shelves with jars, a microscope,
  a beige computer, the poster KUPFERZEIT, the cold-room door KÜHLRAUM -6 °C.
- LOC_oz_clinic (x = CX): the 2001 X-ray room: the X-ray machine (ceiling arm, tube head), the table with a folded
  blanket (nobody on it), the LIGHTBOX with the film (a cartoon of blocky bones and a small stone arrowhead in the
  shoulder; it lights up with lightbox_on()), the control window with its monitor, the RÖNTGEN sign.
Effects: snow() (a snowstorm, slow flakes), fog_bank(), arrow() (prop), lightbox_on(), ring_pop().
Moods: "day" (bright alpine day, deep blue sky, blue shadows), "past" (warm golden flashback), "storm" (bright
snowstorm, never dark), "fog" (bright warm fog for the end of the flashback), "valley", "lab", "clinic".

    blender -b --factory-startup -P tools/blender/build_world.py -- --world oetzi_alps --out assets/blender/oetzi_alps.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, key, linear, smooth, key_visible, _link
from .rig import frustum, bumpy
from .tex import decal, box_tex_mat

D = math.radians
P = "oz_"                                   # prefix of every object and texture of this world
GZ = 0.04                                   # where feet stand (just above the ground decals, all <= 0.036)
LOC_ALPS, LOC_VALLEY, LOC_LAB, LOC_CLINIC = "LOC_oz_alps", "LOC_oz_valley", "LOC_oz_lab", "LOC_oz_clinic"
BASIN_X = 38.0                              # the flat basin: |x| < BASIN_X
BASIN_Y = (-45.0, 55.0)
PASS = (0.0, 0.0, 0.0)
SIGNPOST = (-1.8, 2.4, 0.0)                 # signpost (boards face south, -Y)
BORDER_STONE = (2.1, 1.5, 0.0)              # plain granite pillar, 1.15 m
FIND = (-14.0, -9.0, 0.0)                   # centre of the ice sheet in the gully (4.2 x 3.4 m; the gully runs N-S)
FIND_HUMP = (-14.3, -9.0, 0.16)             # the brown fur hump in the ice
FIND_BOOT = (-13.4, -10.0, 0.16)            # the fur-and-grass shoe
MEMORIAL = (-9.9, -3.4, 0.0)                # a small memorial cairn by the find (flowers are laid on it)
HELIPAD = (16.0, -16.0, 0.0)
HUT = (-28.0, 28.0, 0.0)                    # mountain hut, front (south) at y = HUT[1] - 3.5
HUT_FRONT_Y = HUT[1] - 3.5
TERRACE = (-28.0, 22.4, 0.0)                # in front of the hut
ARCHER_ROCK = (12.0, 40.0, 0.0)
ARCHER_Z = 4.0                              # flat top of the archer rock
ARCHER_SPOT = (12.0, 40.0, ARCHER_Z + 0.02)
GLACIER_X = 36.0                            # the ice front (east)
HORN_W = (-150.0, 120.0, 0.0)
HORN_E = (190.0, -90.0, 0.0)
VX = -800.0                                 # the Ötztal (LOC_oz_valley)
VALLEY_SIGN = (VX, 6.0, 0.0)                # the ÖTZTAL sign (faces south)
LX = 340.0                                  # the lab (LOC_oz_lab)
TABLE = (LX, 1.2, 0.0)                      # exam table (top at TABLE_Z), long side along x
TABLE_Z = 0.95
CX = 400.0                                  # the X-ray room (LOC_oz_clinic)
LIGHTBOX = (CX - 3.2, 4.62, 1.75)           # centre of the film on the back wall (1.2 x 0.9 m, faces south)
XTABLE = (CX + 1.4, 1.6, 0.0)               # X-ray table (top at 0.85)
BOOTH = (CX + 4.4, 2.0, 0.0)                # the X-ray control corner (desk, lead wall with a window behind)
BOOTH_BTN = (CX + 4.07, 1.8, 0.97)          # the red exposure button on the desk
ARROWHEAD = (LIGHTBOX[0] + 0.235, LIGHTBOX[1] - 0.06, LIGHTBOX[2] + 0.10)   # on the film

MOODS = {
    # bright alpine day: deep blue zenith, pale horizon, cool blue shadows, sun from the south-west
    "day": dict(ground="#5A6E8A", horizon="#D4E4F4", zenith="#2264CE", strength=1.05, sun=3.1, sun_col="#FFF2DE",
                sun_rot=(44, -22), fill=0.85, fill_col="#9CBEFF", haze=(150.0, 1200.0, 0.26, "#CFE0F2"),
                clouds=("#FFFFFF", 0.45)),
    # the flashback 5300 years ago: warm golden light, a honey haze, still a blue sky
    "past": dict(ground="#6A6A80", horizon="#FFE2B6", zenith="#4A7ACA", strength=1.05, sun=3.0, sun_col="#FFD8A4",
                 sun_rot=(26, -24), fill=0.85, fill_col="#B4BCF0", haze=(110.0, 900.0, 0.32, "#F0D8B8"),
                 clouds=("#FFF0DC", 0.5)),
    # snowstorm (flashback): bright grey-blue, the far land vanishes, strong fill so the faces stay readable
    "storm": dict(ground="#8A94A8", horizon="#D0D8E4", zenith="#8C9EBA", strength=1.15, sun=1.9, sun_col="#F2F4FF",
                  sun_rot=(40, -20), fill=1.3, fill_col="#C4D2F2", haze=(14.0, 150.0, 0.7, "#D4DCE6"),
                  clouds=("#E8ECF2", 0.55)),
    # warm bright fog (the archer vanishes): luminous, never grey-dark
    "fog": dict(ground="#8A8478", horizon="#F0E4D0", zenith="#B8C0D4", strength=1.15, sun=2.3, sun_col="#FFE8C8",
                sun_rot=(30, -24), fill=1.05, fill_col="#D0D4F0", haze=(12.0, 130.0, 0.78, "#EADCC8"),
                clouds=("#F6F0E6", 0.6)),
    # the Ötztal: green valley, bright blue sky, snowy peaks around
    "valley": dict(ground="#4E6A44", horizon="#D8E8F6", zenith="#2A6CD4", strength=1.05, sun=3.2, sun_col="#FFF0D8",
                   sun_rot=(46, -24), fill=0.8, fill_col="#A4C4FF", haze=(140.0, 1100.0, 0.26, "#CCDEF0"),
                   clouds=("#FFFFFF", 0.45)),
    # the 1991 lab: soft daylight through the open side, cool lamps
    "lab": dict(ground="#5A6E8A", horizon="#D4E4F4", zenith="#2264CE", strength=0.9, sun=1.6, sun_col="#FFF0DC",
                sun_rot=(34, -20), fill=0.85, fill_col="#B8CCFF", haze=(150.0, 1000.0, 0.2, "#CFE0F2"),
                clouds=("#FFFFFF", 0.45)),
    # the 2001 X-ray room: dimmer room light, the lightbox glows (moderate)
    "clinic": dict(ground="#5A6E8A", horizon="#D4E4F4", zenith="#2264CE", strength=0.85, sun=1.3, sun_col="#FFF0DC",
                   sun_rot=(32, -20), fill=0.85, fill_col="#B8CCFF", haze=(150.0, 1000.0, 0.2, "#CFE0F2"),
                   clouds=("#FFFFFF", 0.45)),
}

ROCK = ["#857F76", "#7A766E", "#948E84", "#6E6A64"]
SNOW = "#D6DEEA"                            # never pure white (burns out)
ICE = "#BCD6EA"
WOOD = "#8A6038"
WOOD_D = "#5E3E22"
GRANITE = "#9A968E"

MODERN = []                                 # names hidden in the flashbacks (past())
NEAR = []                                   # (name, x, y, radius): hideable things near the sets


def one_sided(ob):
    """A text decal readable from its front only (backface culling): never seen mirrored (blitz_ranger)."""
    for sl in ob.material_slots:
        if sl.material is not None:
            sl.material.use_backface_culling = True
    return ob


def mood(name="day"):
    K.mood(MOODS, name)


def _tag():
    """Writes the lists on the objects (custom properties are saved in the .blend): render_shot.py reopens the
    .blend for each shot without running build(), so the lists are read back from the objects (_lists)."""
    for nm in MODERN:
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob["oz_modern"] = 1
    for nm, x, y, r in NEAR:
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob["oz_near"] = (float(x), float(y), float(r))
    for nm in FIND_PARTS:
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob["oz_findpart"] = 1


def _lists():
    """MODERN / NEAR / FIND_PARTS, read back from the objects when the world was not built in this process."""
    if MODERN and NEAR:
        return
    MODERN.clear()
    NEAR.clear()
    FIND_PARTS.clear()
    for ob in bpy.data.objects:
        try:
            if ob.get("oz_modern"):
                MODERN.append(ob.name)
            nr = ob.get("oz_near")
            if nr is not None:
                NEAR.append((ob.name, float(nr[0]), float(nr[1]), float(nr[2])))
            if ob.get("oz_findpart"):
                FIND_PARTS.append(ob.name)
        except Exception:
            pass


def past():
    """The Copper Age: hides everything modern of the pass (call it in the flashback shots)."""
    _lists()
    K.hide(*MODERN)


def recovered():
    """After the recovery (1991 lab / later at the pass): the hump and the shoe are gone from the ice."""
    _lists()
    K.hide(*FIND_PARTS)


def wood(col=WOOD, rough=0.85, pscale=0.5):
    return mat(col, rough=rough, noise=0.12, pattern="planks", pscale=pscale)


def stone(col="#9A948A", pscale=1.0):
    return mat(col, rough=0.9, noise=0.15, pattern="bricks", pscale=pscale, mortar="#6E6A62")


def rock_m(k=0):
    return mat(ROCK[k % len(ROCK)], rough=0.92, noise=0.16)


def _modern(*names):
    MODERN.extend(names)


def _near(name, x, y, r):
    NEAR.append((name, x, y, r))


def ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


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
        """An axis-aligned (then turned by ang) block from z0 up."""
        ca, sa = math.cos(ang), math.sin(ang)
        k = len(self.v)
        for zz in (z0, z0 + sz):
            for lx, ly in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)):
                self.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, zz))
        self.f += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4),
                   (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]

    def slab(self, cx, cy, z, L, W, ang, h=0.06):
        """A thin flat strip (crevasse, road line) of length L along angle ang, lying at height z."""
        ca, sa = math.cos(ang), math.sin(ang)
        k = len(self.v)
        for lx, ly in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)):
            self.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z + h))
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


# =============================================================================== terrain
def trail_x(y):
    """x of the trail at y (it winds a little through the basin)."""
    return 1.0 * math.sin(y / 15.0)


def ground_z(x, y):
    """Height of the ground: 0 in the basin of the pass; rocky ridges rising east and west (the east side is the
    glacier slope); north and south the land falls away into the valleys."""
    ex = max(0.0, abs(x) - BASIN_X)
    if x < 0:
        ridge = 150.0 * ss(ex / 150.0) * (0.86 + 0.14 * math.sin(y / 29.0 + 1.0))
    else:
        ridge = 175.0 * ss(ex / 190.0) * (0.9 + 0.1 * math.sin(y / 41.0 + 2.0))
    dn = max(0.0, y - BASIN_Y[1])
    ds = max(0.0, BASIN_Y[0] - y)
    drop = 46.0 * ss(dn / 220.0) + 40.0 * ss(ds / 220.0)
    bumps = (math.sin(x * 0.083 + 0.4) + math.cos(y * 0.071 - x * 0.02) + 0.6 * math.sin(x * 0.21 + y * 0.17)) * \
        2.2 * ss((ex + dn + ds) / 18.0)
    return ridge - drop * (1.0 - 0.5 * ss(ex / 90.0)) + bumps


def _axis(core_lo, core_hi):
    a = [float(v) for v in range(int(core_lo), int(core_hi) + 1, 6)]
    lo = [-720.0, -560.0, -440.0, -340.0, -270.0, -215.0, -175.0, -145.0, -122.0, -106.0]
    hi = [106.0, 122.0, 145.0, 175.0, 215.0, 270.0, 340.0, 440.0, 560.0, 720.0]
    return [v for v in lo if v < core_lo] + a + [v for v in hi if v > core_hi]


def terrain(coll):
    """The ground of the pass (one heightfield, rock colour), the snow on the ridges (the same grid above the
    snow line, lifted), and the ice draping the east slope (the glacier, from its front at GLACIER_X)."""
    xs = _axis(-96, 96)
    ys = _axis(-96, 96)
    nx = len(xs)
    zs = [[ground_z(x, y) for x in xs] for y in ys]
    g = Geo()
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            g.v.append((x, y, zs[j][i]))
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            a = j * nx + i
            g.f.append((a, a + 1, a + 1 + nx, a + nx))
    g.obj(f"{P}ground", mat("#857E74", rough=0.95, noise=0.2), coll)
    sn = Geo()                                                     # snow above the snow line (not on the glacier)
    ice = Geo()
    idx_s, idx_i = {}, {}

    def vid(store, geo, j, i, lift):
        k = (j, i)
        if k not in store:
            store[k] = len(geo.v)
            geo.v.append((xs[i], ys[j], zs[j][i] + lift(xs[i], ys[j], zs[j][i])))
        return store[k]

    def glacier_lift(x, y, z):
        return 0.4 + 2.6 * (1.0 - ss((x - GLACIER_X) / 14.0))

    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            quad = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            xq = [xs[q[1]] for q in quad]
            yq = [ys[q[0]] for q in quad]
            zq = [zs[q[0]][q[1]] for q in quad]
            on_glacier = min(xq) >= GLACIER_X and max(yq) <= 110.0 and min(yq) >= -150.0
            if on_glacier:
                ice.f.append(tuple(vid(idx_i, ice, q[0], q[1], glacier_lift) for q in quad))
            elif min(zq) > 26.0:
                sn.f.append(tuple(vid(idx_s, sn, q[0], q[1], lambda x, y, z: 0.45) for q in quad))
    sn.obj(f"{P}snowcap", mat(SNOW, rough=0.7, noise=0.06), coll)
    ice.obj(f"{P}glacier", mat(ICE, rough=0.3, noise=0.1, spec=0.55), coll)
    r = random.Random(31)
    cg = Geo()                                                     # crevasses on the glacier (deep blue strips)
    for k in range(26):
        x = r.uniform(GLACIER_X + 12, 92.0)
        y = r.uniform(-88.0, 88.0)
        z = ground_z(x, y) + 0.4
        cg.slab(x, y, z, r.uniform(8, 22), r.uniform(0.5, 1.1), D(90 + r.uniform(-25, 25)), h=0.15)
    cg.obj(f"{P}crevasses", mat("#3E6A9A", rough=0.4), coll)
    im = box_tex_mat(f"{P}icecliff.png", f"{P}icecliff.png", f"{P}icecliff.png", top="#D6E8F4", rough=0.35)
    y = -44.0
    k = 0
    while y < 58.0:                                                # the ice front: seracs, a 3 m ice wall
        w = r.uniform(4.0, 7.0)
        h = r.uniform(3.2, 5.6)
        box(f"{P}serac{k}", (r.uniform(3.0, 4.5), w, h), (GLACIER_X + r.uniform(0.4, 1.6), y + w / 2, h / 2 - 0.3),
            im, None, rot=(0, 0, r.uniform(-0.12, 0.12)), bevel=0.4, coll=coll)
        y += w * 0.85
        k += 1
    for j in range(10):                                            # ice blocks fallen at its foot
        b = box(f"{P}iceblk{j}", (r.uniform(0.6, 1.6),) * 2 + (r.uniform(0.5, 1.2),),
                (GLACIER_X - r.uniform(1.2, 3.5), r.uniform(-40, 52), 0.3), mat("#C8E0F0", rough=0.25, spec=0.6),
                None, rot=(r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), r.uniform(0, 3)), bevel=0.15, coll=coll)
        bumpy(b, 0.05, 0.4)


def ground_decals(coll):
    """Snow fields, scree and the trail on the basin floor (overlapping decals >= 3 mm apart in height)."""
    r = random.Random(37)
    spots = []
    for k in range(34):
        x, y = r.uniform(-34, 34), r.uniform(-42, 52)
        spots.append((x, y, "snow" if k % 3 else "scree"))
    spots += [(-14.0, -14.0, "scree"), (-20.0, -5.0, "scree"), (16.0, -16.0, "snow"), (5.0, 8.0, "snow"),
              (-4.0, -6.0, "snow"), (-28.0, 20.0, "scree"), (12.0, 36.0, "scree")]
    for k, (x, y, png) in enumerate(spots):
        s = r.uniform(0.8, 1.2)
        decal(f"{P}gd{k}", f"{P}{png}.png", (12.0 * s, 12.0 * s), (x, y, 0.003 + 0.003 * (k % 8)),
              rot=(D(-90), 0, r.uniform(0, 6.28)), coll=coll, rough=0.75 if png == "snow" else 0.92)
    for k in range(11):                                            # the trail
        y = -46.0 + k * 9.6
        nm = f"{P}trail{k}"
        decal(nm, f"{P}trail.png", (2.4, 10.0), (trail_x(y), y, 0.028 + 0.004 * (k % 2)),
              rot=(D(-90), 0, math.atan(math.cos(y / 15.0) / 15.0) * -1), coll=coll, rough=0.9)
        _modern(nm)
    pad = decal(f"{P}padsnow", f"{P}snow.png", (14.0, 14.0), (HELIPAD[0], HELIPAD[1], 0.03), rot=(D(-90), 0, 0.4),
                coll=coll, rough=0.75)
    pad.name = f"{P}padsnow"


def rock_geo(g, x, y, z, s, r):
    """A lumpy rock into a merged mesh (cheap: far and mid-distance rocks)."""
    n = 7
    k = len(g.v)
    rx, ry, rz = s * r.uniform(0.9, 1.4), s * r.uniform(0.8, 1.2), s * r.uniform(0.5, 0.9)
    g.v.append((x, y, z + rz))
    for ring, (hz, k_r) in enumerate(((0.55, 0.75), (0.05, 1.0), (-0.35, 0.8))):
        for i in range(n):
            a = 2 * math.pi * i / n + ring * 0.4
            q = r.uniform(0.82, 1.15)
            g.v.append((x + rx * k_r * q * math.cos(a), y + ry * k_r * q * math.sin(a), z + rz * hz))
    for i in range(n):
        g.f.append((k, k + 1 + i, k + 1 + (i + 1) % n))
    for ring in range(2):
        r0, r1 = k + 1 + ring * n, k + 1 + (ring + 1) * n
        for i in range(n):
            i2 = (i + 1) % n
            g.f.append((r0 + i, r1 + i, r1 + i2, r0 + i2))


def rock(name, loc, s, coll, seed=0, flat=1.0, parent=None):
    """A single bumpy rock (hideable)."""
    r = random.Random(seed)
    b = box(name, (s * r.uniform(1.0, 1.4), s * r.uniform(0.8, 1.2), s * r.uniform(0.5, 0.8) * flat), loc,
            rock_m(seed), parent, rot=(0, 0, r.uniform(0, 3.1)), bevel=s * 0.22 * min(1.0, flat), coll=coll)
    bumpy(b, s * 0.06, 0.5)
    return b


FREE = [(SIGNPOST[0], SIGNPOST[1], 3.2), (BORDER_STONE[0], BORDER_STONE[1], 3.0), (FIND[0], FIND[1], 7.5),
        (MEMORIAL[0], MEMORIAL[1], 2.5), (-7.8, -6.6, 3.0), (-7.4, -2.0, 3.0), (29.0, -8.0, 6.0), (-5.6, -2.0, 4.0),
        (HELIPAD[0], HELIPAD[1], 9.0), (HUT[0], HUT[1], 11.0), (ARCHER_ROCK[0], ARCHER_ROCK[1], 6.0)]


def _free(x, y, extra=0.0):
    if abs(x - trail_x(y)) < 4.5 + extra:
        return False
    return all(math.hypot(x - fx, y - fy) > fr + extra for fx, fy, fr in FREE)


def rocks(coll):
    """Boulders: single ones near the sets (hideable, NEAR), merged ones on the slopes."""
    r = random.Random(41)
    n = 0
    tries = 0
    while n < 34 and tries < 2000:
        tries += 1
        x, y = r.uniform(-36, 34), r.uniform(-44, 54)
        if not _free(x, y, 1.0) or x > GLACIER_X - 4.0:
            continue
        s = r.uniform(0.5, 1.6)
        nm = f"{P}rock{n}"
        rock(nm, (x, y, 0.1), s, coll, seed=n)
        _near(nm, x, y, s * 0.9)
        n += 1
    g = Geo()
    for k in range(320):
        r.uniform(0, 6.28)                                    # (keeps the seeded layout)
        x, y = r.uniform(-260, 260), r.uniform(-260, 260)
        if abs(x) < BASIN_X + 4 and BASIN_Y[0] - 4 < y < BASIN_Y[1] + 4:
            continue
        if x > GLACIER_X - 2 and -150 < y < 110:
            continue
        rock_geo(g, x, y, ground_z(x, y) - 0.4, r.uniform(1.2, 4.5), r)
    g.obj(f"{P}slope_rocks", rock_m(1), coll)


def horn(name, loc, rad, h, coll, seed=0, snow_from=0.42):
    """A big snowy horn (landmark): a jagged pyramid of rock, the top part covered with snow (a second mesh)."""
    r = random.Random(seed)
    nseg, nring = 14, 7
    cx, cy, cz = loc
    rings = []
    for j in range(nring + 1):
        t = j / nring                                              # 0 = base, 1 = tip
        rr = rad * (1.0 - t) ** 1.15
        z = h * t
        ring = []
        for i in range(nseg):
            a = 2 * math.pi * i / nseg + j * 0.21
            q = r.uniform(0.78, 1.18) if 0 < j < nring else 1.0
            ring.append((cx + rr * q * math.cos(a), cy + rr * q * math.sin(a), cz + z + r.uniform(-2, 2) * (0 < j < nring)))
        rings.append(ring)
    for lift, part, m in ((0.0, "rock", rock_m(seed)), (0.8, "snow", mat(SNOW, rough=0.7, noise=0.06))):
        g = Geo()
        j0 = 0 if part == "rock" else int(nring * snow_from)
        base = {}
        for j in range(j0, nring + 1):
            for i in range(nseg):
                x, y, z = rings[j][i]
                k = 1.0 + (0.012 if part == "snow" else 0.0)
                base[(j, i)] = len(g.v)
                g.v.append((cx + (x - cx) * k, cy + (y - cy) * k, z + lift))
        for j in range(j0, nring):
            for i in range(nseg):
                i2 = (i + 1) % nseg
                g.f.append((base[(j, i)], base[(j, i2)], base[(j + 1, i2)], base[(j + 1, i)]))
        g.obj(f"{name}_{part}", m, coll)


def mountains(coll):
    """The two horns near the pass and the ring of far snowy peaks (no empty horizon anywhere)."""
    horn(f"{P}hornw", (HORN_W[0], HORN_W[1], ground_z(*HORN_W[:2]) - 5.0), 120.0, 210.0, coll, seed=3)
    horn(f"{P}horne", (HORN_E[0], HORN_E[1], ground_z(*HORN_E[:2]) - 5.0), 140.0, 190.0, coll, seed=5)
    horn(f"{P}hornn", (-40.0, 330.0, ground_z(-40.0, 330.0) - 5.0), 130.0, 170.0, coll, seed=7, snow_from=0.35)
    horn(f"{P}horns", (40.0, -330.0, ground_z(40.0, -330.0) - 5.0), 140.0, 160.0, coll, seed=9, snow_from=0.35)
    r = random.Random(47)
    for k in range(16):
        a = D(k * 360 / 16 + r.uniform(-8, 8))
        rad = r.uniform(620, 900)
        x, y = math.cos(a) * rad, math.sin(a) * rad
        horn(f"{P}far{k}", (x, y, -60.0), r.uniform(170, 260), r.uniform(200, 330), coll, seed=100 + k,
             snow_from=0.3)


# =============================================================================== the pass
def signpost(coll):
    """Wooden post with two yellow arrow boards (ÖSTERREICH, ITALIEN) and a small JOCH 3210 m board, facing
    south; blank yellow backs facing north. Root oz_signpost."""
    x, y, _ = SIGNPOST
    root = PR.root_of(f"{P}signpost", (x, y, 0.0), 0.0, coll=coll)
    box(f"{P}sp_post", (0.14, 0.14, 2.5), (0, 0, 1.25), wood("#7A5A38"), root, bevel=0.02, coll=coll)
    box(f"{P}sp_cap", (0.2, 0.2, 0.06), (0, 0, 2.52), mat("#5E4630", rough=0.8), root, bevel=0.01, coll=coll)
    for k, (png, back, z, dx) in enumerate((("sign_at", "sign_back_r", 2.2, -0.55), ("sign_it", "sign_back_l", 1.84,
                                                                                     0.55))):
        box(f"{P}sp_board{k}", (1.0, 0.04, 0.3), (dx + (0.15 if dx < 0 else -0.15), 0.0, z),
            mat("#C89A28", rough=0.6), root, bevel=0.0, coll=coll)        # the arrow tip is decal only
        one_sided(decal(f"{P}sp_sign{k}", f"{P}{png}.png", (1.3, 0.3), (dx, -0.026, z), root, coll=coll, rough=0.6))
        one_sided(decal(f"{P}sp_back{k}", f"{P}{back}.png", (1.3, 0.3), (dx, 0.026, z), root, rot=(0, 0, D(180)),
                        coll=coll, rough=0.6))
    box(f"{P}sp_jochb", (0.72, 0.04, 0.38), (0, -0.09, 1.38), mat("#E8E4D8", rough=0.6), root, bevel=0.0, coll=coll)
    one_sided(decal(f"{P}sp_jochsign", f"{P}sign_joch.png", (0.7, 0.36), (0, -0.115, 1.38), root, coll=coll,
                    rough=0.6))
    for k in range(5):                                             # stones piled around the foot
        rock(f"{P}sp_stone{k}", (math.cos(k * 1.3) * 0.32, math.sin(k * 1.3) * 0.32, 0.08), 0.32, coll, seed=60 + k,
             flat=0.6, parent=root)
    _modern(f"{P}signpost")
    _near(f"{P}signpost", x, y, 1.2)


def border_stone(coll):
    """The border marker: a plain grey granite pillar with a rounded top (no symbols, no letters, no flags)."""
    x, y, _ = BORDER_STONE
    root = PR.root_of(f"{P}bstone", (x, y, 0.0), D(8), coll=coll)
    b = box(f"{P}bstone_b", (0.46, 0.32, 1.0), (0, 0, 0.5), mat(GRANITE, rough=0.85, noise=0.22), root, bevel=0.06,
            coll=coll)
    bumpy(b, 0.012, 0.15)
    s = cylinder(f"{P}bstone_top", 0.23, 0.32, (0, 0, 1.0), mat(GRANITE, rough=0.85, noise=0.22), root,
                 rot=(D(90), 0, 0), verts=16, coll=coll)
    s.scale = (1.0, 0.6, 1.0)
    for k in range(4):
        rock(f"{P}bstone_r{k}", (math.cos(k * 1.6 + 0.3) * 0.42, math.sin(k * 1.6 + 0.3) * 0.36, 0.06), 0.28, coll,
             seed=70 + k, flat=0.5, parent=root)
    _modern(f"{P}bstone")
    _near(f"{P}bstone", x, y, 0.6)


def cairns(coll):
    """Stone men along the trail (flat stones piled up)."""
    r = random.Random(43)
    for k, y in enumerate((-34.0, -20.0, 12.0, 26.0, 44.0)):
        x = trail_x(y) + (2.3 if k % 2 else -2.4)
        root = PR.root_of(f"{P}cairn{k}", (x, y, 0.0), r.uniform(0, 3), coll=coll)
        z = 0.0
        for j in range(4):
            s = 0.62 - j * 0.12
            h = 0.22 - j * 0.02
            b = box(f"{P}cairn{k}_{j}", (s, s * 0.85, h), (r.uniform(-0.04, 0.04), r.uniform(-0.04, 0.04), z + h / 2),
                    rock_m(j + k), root, rot=(0, 0, r.uniform(0, 3)), bevel=h * 0.3, coll=coll)
            bumpy(b, 0.015, 0.3)
            z += h * 0.92
        _modern(f"{P}cairn{k}")
        _near(f"{P}cairn{k}", x, y, 0.5)


def find_spot(coll):
    """The find in the gully (it runs north-south between two rock ridges): the ice sheet with meltwater around
    it, and sticking out of the ice only a brown fur hump (a shoulder in a striped fur coat, a few straw strands of
    the grass cape) and a fur shoe stuffed with grass. A thin clear ice crust lies over part of the hump ('in the
    ice'). The small memorial cairn stands at MEMORIAL."""
    fx, fy, _ = FIND
    for sx, k in ((-1, 0), (1, 1)):
        for j in range(3):
            nm = f"{P}find_ridge{k}{j}"
            x, y = fx + sx * 2.9, fy - 2.8 + j * 2.8
            b = box(nm, (1.5, 3.0, 1.3 - 0.25 * abs(j - 1) - 0.1 * j), (x, y, 0.5), rock_m(k + j), None,
                    rot=(0, 0, D(5 * sx * (j - 1))), bevel=0.35, coll=coll)
            bumpy(b, 0.08, 0.45)
            _near(nm, x, y, 1.6)
    box(f"{P}find_ice", (4.2, 3.4, 0.16), (fx, fy, 0.08), mat("#8EBEDE", rough=0.12, spec=0.8), None, bevel=0.05,
        coll=coll)
    decal(f"{P}find_icetop", f"{P}findice.png", (4.1, 3.3), (fx, fy, 0.167), rot=(D(-90), 0, 0), coll=coll,
          rough=0.1)
    cylinder(f"{P}find_melt", 0.5, 0.01, (fx + 1.2, fy - 2.3, 0.034), mat("#6A9ACA", rough=0.05, spec=0.9), None,
             verts=20, coll=coll).scale = (1.4, 0.8, 1.0)
    hx, hy, hz = FIND_HUMP
    fur = mat("#6A4A2E", rough=0.95, noise=0.3)
    furl = mat("#A88458", rough=0.95, noise=0.3)
    hump = sphere(f"{P}find_hump", 0.5, (hx, hy, hz), fur, None, segs=16, coll=coll)
    hump.scale = (1.15, 0.75, 0.42)
    bumpy(hump, 0.05, 0.12)
    for k in range(4):                                             # light fur strips on the coat
        b = box(f"{P}find_strip{k}", (0.1, 0.62, 0.08), (hx - 0.36 + k * 0.24, hy, hz + 0.14 + 0.03 * (k % 2)), furl,
                None, rot=(D(-8 + 5 * k), 0, D(4 * k)), bevel=0.03, coll=coll)
        bumpy(b, 0.015, 0.06)
    r = random.Random(53)
    straw = mat("#C8B060", rough=0.9, noise=0.2)
    for k in range(9):                                             # straw of the grass cape
        PR.tube(f"{P}find_straw{k}", (hx + r.uniform(-0.4, 0.3), hy + 0.3, hz + 0.08),
                (hx + r.uniform(-0.5, 0.4), hy + 0.55 + r.uniform(0, 0.15), hz + 0.02), 0.012, straw, None, coll,
                verts=4)
    bx, by, bz = FIND_BOOT
    boot = empty(f"{P}find_boot", (bx, by, bz), None, coll)
    boot.rotation_euler = (D(-70), D(10), D(-30))
    b = box(f"{P}find_boot_b", (0.24, 0.36, 0.2), (0, 0, 0.0), mat("#4A3020", rough=0.95, noise=0.3), boot,
            bevel=0.08, coll=coll)
    bumpy(b, 0.02, 0.05)
    box(f"{P}find_boot_sole", (0.26, 0.38, 0.05), (0, 0, -0.1), mat("#3A2414", rough=0.9), boot, bevel=0.02,
        coll=coll)
    for k in range(6):
        PR.tube(f"{P}find_hay{k}", (r.uniform(-0.06, 0.06), r.uniform(-0.1, 0.1), 0.08),
                (r.uniform(-0.12, 0.12), r.uniform(-0.15, 0.15), 0.22), 0.01, straw, boot, coll, verts=4)
    box(f"{P}find_crust", (1.6, 1.1, 0.05), (hx + 0.3, hy + 0.05, hz + 0.18), mat("#DDEEFF", rough=0.05, spec=0.9,
                                                                                  alpha=0.35),
        None, rot=(0, D(-6), 0), bevel=0.02, coll=coll)
    for k in range(6):                                             # ice chunks around
        b = box(f"{P}find_chunk{k}", (0.3, 0.26, 0.18), (fx + r.choice((-1.9, 1.9)), fy + r.uniform(-1.4, 1.4), 0.1),
                mat("#CCE2F2", rough=0.2, spec=0.6), None, rot=(0, 0, r.uniform(0, 3)), bevel=0.06, coll=coll)
        bumpy(b, 0.02, 0.2)
    mx, my, _ = MEMORIAL                                           # the memorial cairn (flowers are laid on it)
    root = PR.root_of(f"{P}memorial", (mx, my, 0.0), D(20), coll=coll)
    z = 0.0
    for j in range(4):
        s_ = 0.7 - j * 0.12
        h = 0.27 - j * 0.02
        b = box(f"{P}memorial_{j}", (s_, s_ * 0.85, h), (0, 0, z + h / 2), rock_m(j), root, rot=(0, 0, j * 0.5),
                bevel=h * 0.3, coll=coll)
        bumpy(b, 0.015, 0.3)
        z += h * 0.92
    _near(f"{P}memorial", mx, my, 0.5)
    FIND_PARTS.extend([f"{P}find_hump", f"{P}find_boot", f"{P}find_crust",
                       *[f"{P}find_strip{k}" for k in range(4)], *[f"{P}find_straw{k}" for k in range(9)]])
    _modern(f"{P}find_ice", f"{P}find_icetop", f"{P}find_melt", f"{P}memorial", *FIND_PARTS,
            *[f"{P}find_chunk{k}" for k in range(6)])


FIND_PARTS = []                             # the hump, the shoe and the crust (hidden once he is recovered)
MEMORIAL_TOP = (MEMORIAL[0], MEMORIAL[1], 0.9)


def archer_rock(coll):
    """The rock outcrop north-east of the pass: a flat top at ARCHER_Z where the archer stands."""
    x, y, _ = ARCHER_ROCK
    b = box(f"{P}arock", (7.0, 5.0, ARCHER_Z + 0.4), (x, y, (ARCHER_Z - 0.4) / 2), rock_m(2), None, rot=(0, 0, D(12)),
            bevel=0.9, coll=coll)
    bumpy(b, 0.25, 0.25)
    box(f"{P}arock_top", (3.4, 2.6, 0.3), (x, y, ARCHER_Z - 0.13), rock_m(0), None, rot=(0, 0, D(12)), bevel=0.1,
        coll=coll)
    for k, (dx, dy, s) in enumerate(((-4.2, -1.0, 2.2), (3.8, 1.6, 2.6), (-2.0, 3.0, 2.0), (2.4, -3.0, 1.8))):
        rock(f"{P}arock_s{k}", (x + dx, y + dy, 0.3), s, coll, seed=80 + k)


def hut(coll):
    """The mountain hut: a stone ground floor, a wooden upper floor with green shutters, a shallow dark roof with
    stones on it, the carved sign SCHUTZHÜTTE over the door, a wooden terrace with two benches and a table, a
    woodpile, a small antenna (no flag, no pole)."""
    x, y, _ = HUT
    root = PR.root_of(f"{P}hut", (x, y, 0.0), 0.0, coll=coll)
    W_, Dp = 10.0, 7.0
    box(f"{P}hut_ground", (W_, Dp, 2.8), (0, 0, 1.4), stone("#A49C90"), root, bevel=0.04, coll=coll)
    box(f"{P}hut_upper", (W_ + 0.2, Dp + 0.2, 2.4), (0, 0, 4.0), wood("#8A5A34", pscale=0.4), root, bevel=0.04,
        coll=coll)
    PR.gable_roof(f"{P}hut_roof", (W_ + 1.6, Dp + 1.4), 1.8, (0, 0, 5.2), mat("#4A4E56", rough=0.8, noise=0.1), root,
                  coll)
    for k in range(5):
        rock(f"{P}hut_rstone{k}", (-4.0 + k * 2.0, -1.6, 6.05), 0.32, coll, seed=90 + k, flat=0.6, parent=root)
    green = mat("#2E6A3E", rough=0.6)
    glass = mat("#3A5A7A", rough=0.05, spec=1.0)
    frame = mat("#EDE6D6", rough=0.6)
    for k, (wx, wz) in enumerate(((-3.4, 1.5), (3.4, 1.5), (-3.4, 4.0), (0.0, 4.0), (3.4, 4.0))):
        box(f"{P}hut_win{k}", (1.0, 0.08, 1.0), (wx, -Dp / 2 - 0.12, wz), glass, root, bevel=0.01, coll=coll)
        box(f"{P}hut_winf{k}", (1.12, 0.06, 1.12), (wx, -Dp / 2 - 0.09, wz), frame, root, bevel=0.01, coll=coll)
        for sx in (-1, 1):
            box(f"{P}hut_shut{k}{sx}", (0.5, 0.06, 1.1), (wx + sx * 0.82, -Dp / 2 - 0.13, wz), green, root,
                bevel=0.01, coll=coll)
        box(f"{P}hut_box{k}", (1.1, 0.25, 0.22), (wx, -Dp / 2 - 0.28, wz - 0.62), wood(WOOD_D), root, bevel=0.02,
            coll=coll)
        for j in range(4):
            sphere(f"{P}hut_flo{k}{j}", 0.1, (wx - 0.36 + j * 0.24, -Dp / 2 - 0.3, wz - 0.44),
                   mat(["#D8302E", "#E8508A", "#D8302E", "#F2F0E8"][j], rough=0.6), root, segs=8, coll=coll)
    box(f"{P}hut_door", (1.2, 0.1, 2.1), (-1.4, -Dp / 2 - 0.05, 1.05), wood("#5E3A1E", pscale=0.3), root, bevel=0.02,
        coll=coll)
    box(f"{P}hut_signb", (2.5, 0.1, 0.64), (0.6, -Dp / 2 - 0.12, 2.5), wood("#5A3A20"), root, bevel=0.02, coll=coll)
    one_sided(decal(f"{P}hut_sign", f"{P}hutsign.png", (2.4, 0.6), (0.6, -Dp / 2 - 0.18, 2.5), root, coll=coll,
                    rough=0.8))
    box(f"{P}hut_deck", (W_ + 1.0, 4.4, 0.2), (0, -Dp / 2 - 2.2, 0.1), wood("#9A6A3E", pscale=0.4), root, bevel=0.02,
        coll=coll)
    for k, bx in enumerate((-3.2, 2.6)):
        tb = PR.root_of(f"{P}hut_table{k}", (bx, -Dp / 2 - 2.4, 0.2), 0.0, parent=root, coll=coll)
        box(f"{P}hut_tabletop{k}", (2.0, 0.8, 0.08), (0, 0, 0.74), wood("#A07040"), tb, bevel=0.02, coll=coll)
        for sx in (-1, 1):
            box(f"{P}hut_tleg{k}{sx}", (0.1, 0.6, 0.7), (sx * 0.8, 0, 0.35), wood(WOOD_D), tb, bevel=0.01, coll=coll)
            box(f"{P}hut_bench{k}{sx}", (2.0, 0.32, 0.06), (0, sx * 0.7, 0.45), wood("#A07040"), tb, bevel=0.01,
                coll=coll)
            for sy in (-1, 1):
                box(f"{P}hut_bleg{k}{sx}{sy}", (0.08, 0.26, 0.42), (sy * 0.8, sx * 0.7, 0.21), wood(WOOD_D), tb,
                    bevel=0.01, coll=coll)
        cylinder(f"{P}hut_mug{k}", 0.06, 0.14, (0.3, 0.1, 0.85), mat("#E8E2D2", rough=0.4), tb, verts=10, coll=coll)
    wp = PR.root_of(f"{P}hut_wood", (W_ / 2 + 0.6, 1.0, 0.0), 0.0, parent=root, coll=coll)
    for j in range(3):
        for i in range(4):
            cylinder(f"{P}hut_log{j}{i}", 0.13, 1.4, (0, -0.9 + i * 0.28 + (0.14 if j % 2 else 0), 0.14 + j * 0.25),
                     wood("#8A6038"), wp, rot=(0, D(90), 0), verts=8, coll=coll)
    cylinder(f"{P}hut_ant", 0.03, 2.4, (3.6, 1.2, 7.0), mat("#9AA0A8", metal=0.6), root, verts=6, coll=coll)
    for k in range(3):
        box(f"{P}hut_antx{k}", (0.8 - k * 0.2, 0.03, 0.03), (3.6, 1.2, 7.6 + k * 0.35), mat("#9AA0A8", metal=0.6), root,
            bevel=0, coll=coll)
    PR.contact_shadow(f"{P}hut_sh", (W_ + 3.0, Dp + 6.0), (0, -1.6, 0.035), root, coll, strength=0.3)
    _modern(f"{P}hut")
    _near(f"{P}hut", x, y, 6.5)


# =============================================================================== the police helicopter
def heli(name, loc, rot_z, coll):
    """Red police helicopter (fictional, no emblem): rounded red body with a white band, big dark canopy, a tail
    boom to the back (+Y local), tail fin and rotor, skids, a four-blade main rotor with a faint disc. The plain
    word POLIZEI on both sides of the tail boom (one-sided). Faces local -Y. Pivots: <name>_body (tilt, bounce),
    <name>_rotor (spin about Z), <name>_trotor (spin about X)."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    body = empty(f"{name}_body", (0, 0, 0), root, coll)
    red = mat("#C8202A", rough=0.3, spec=0.6)
    wh = mat("#EEEDE6", rough=0.35)
    dark = mat("#1C2230", rough=0.05, spec=1.0)
    grey = mat("#5A5E66", metal=0.6, rough=0.35)
    box(f"{name}_cabin", (1.9, 3.4, 1.8), (0, 0.1, 1.55), red, body, bevel=0.5, coll=coll)
    box(f"{name}_band", (1.94, 3.0, 0.22), (0, 0.25, 1.25), wh, body, bevel=0.08, coll=coll)
    box(f"{name}_canopy", (1.7, 1.4, 1.2), (0, -1.25, 1.75), dark, body, rot=(D(-12), 0, 0), bevel=0.45, coll=coll)
    box(f"{name}_nose", (1.4, 0.6, 0.6), (0, -1.75, 1.15), red, body, bevel=0.25, coll=coll)
    box(f"{name}_engine", (1.1, 1.6, 0.6), (0, 0.6, 2.6), red, body, bevel=0.2, coll=coll)
    PR.tube(f"{name}_boom", (0, 1.6, 1.85), (0, 5.4, 2.25), 0.26, red, body, coll, verts=12)
    box(f"{name}_fin", (0.12, 0.8, 1.3), (0, 5.4, 2.7), red, body, rot=(D(-18), 0, 0), bevel=0.05, coll=coll)
    box(f"{name}_stab", (1.4, 0.4, 0.08), (0, 5.0, 2.25), red, body, bevel=0.03, coll=coll)
    for sx in (-1, 1):
        one_sided(decal(f"{name}_txt{sx}", f"{P}polizei.png", (1.9, 0.38), (sx * 0.3, 3.0, 2.02), body,
                        rot=(0, 0, D(90 * sx)), coll=coll, rough=0.4))
        for k, yy in enumerate((-0.9, 0.9)):
            PR.tube(f"{name}_strut{sx}{k}", (sx * 0.7, yy, 0.8), (sx * 0.95, yy, 0.12), 0.05, grey, body, coll,
                    verts=6)
        PR.tube(f"{name}_skid{sx}", (sx * 0.95, -1.7, 0.12), (sx * 0.95, 1.6, 0.12), 0.07, grey, body, coll, verts=8)
        box(f"{name}_door{sx}", (0.04, 1.0, 1.0), (sx * 0.96, 0.4, 1.7), mat("#26303E", rough=0.05, spec=1.0), body,
            bevel=0.02, coll=coll)
    cylinder(f"{name}_mast", 0.12, 0.5, (0, 0.1, 3.1), grey, body, verts=10, coll=coll)
    rot = empty(f"{name}_rotor", (0, 0.1, 3.35), body, coll)
    cylinder(f"{name}_hub", 0.22, 0.14, (0, 0, 0), grey, rot, verts=12, coll=coll)
    for k in range(4):
        a = k * math.pi / 2
        box(f"{name}_blade{k}", (4.6, 0.26, 0.04), (math.cos(a) * 2.4, math.sin(a) * 2.4, 0.02),
            mat("#2A2C32", rough=0.5), rot, rot=(0, 0, a), bevel=0, coll=coll)
    disc = cylinder(f"{name}_disc", 4.9, 0.02, (0, 0, 0.0), mat("#4A4E58", rough=0.6, alpha=0.18), rot, verts=32,
                    coll=coll)
    if hasattr(disc, "visible_shadow"):
        disc.visible_shadow = False
    tr = empty(f"{name}_trotor", (0.2, 5.5, 2.75), body, coll)
    for k in range(2):
        box(f"{name}_tblade{k}", (0.04, 0.14, 1.2), (0, 0, 0), mat("#2A2C32", rough=0.5), tr, rot=(D(90 * k), 0, 0),
            bevel=0, coll=coll)
    PR.contact_shadow(f"{name}_sh", (3.0, 5.0), (0, 0.4, 0.03), root, coll, strength=0.35)
    return root


def rotor(f0, f1, speed=37.0, name=f"{P}heli"):
    """Spins the main and tail rotors from f0 to f1 (+30 frames past the cut), speed in degrees per frame."""
    for nm, axis, k in ((f"{name}_rotor", 2, 1.0), (f"{name}_trotor", 0, 1.7)):
        ob = bpy.data.objects.get(nm)
        if ob is None:
            continue
        r0 = [0.0, 0.0, 0.0]
        r1 = [0.0, 0.0, 0.0]
        r1[axis] = D(speed * k * (f1 + 30 - f0))
        key(ob, f0, rot=tuple(r0))
        key(ob, f1 + 30, rot=tuple(r1))
        linear(ob)


def heli_park(loc, rot_z, name=f"{P}heli"):
    root = bpy.data.objects.get(name)
    if root is not None:
        root.location = tuple(loc)
        root.rotation_euler = (0, 0, rot_z)
    return root


def heli_fly(f0, f1, p0, p1, rot_z, name=f"{P}heli", tilt=6.0, seed=1):
    """Flies the helicopter from p0 to p1 (3-tuples) between f0 and f1 (smooth ease into the landing), nose a little
    down while moving, a soft settle on the skids at the end, gentle sway (never a wild spin)."""
    root = bpy.data.objects.get(name)
    body = bpy.data.objects.get(f"{name}_body")
    if root is None:
        return None
    key(root, f0, loc=tuple(p0), rot=(0, 0, rot_z))
    key(root, f1, loc=tuple(p1), rot=(0, 0, rot_z))
    smooth(root)
    if body is not None:
        r = random.Random(seed)
        f = f0
        while f < f1:
            k = 1.0 - (f - f0) / max(1, f1 - f0)
            key(body, f, loc=(0, 0, 0), rot=(D(-tilt * k + r.uniform(-0.6, 0.6)), D(r.uniform(-1.2, 1.2) * k), 0))
            f += 6
        key(body, f1, loc=(0, 0, 0), rot=(0, 0, 0))
        key(body, f1 + 4, loc=(0, 0, -0.05), rot=(0, 0, 0))
        key(body, f1 + 9, loc=(0, 0, 0), rot=(0, 0, 0))
        smooth(body)
    return root


# =============================================================================== sky, birds
def sky_bits(coll, center=(0.0, 0.0), seed=7):
    K.clouds(coll, center=center, seed=seed, n=16, rmin=300, rmax=650, zmin=150, zmax=260)
    PR.bird_flock(f"{coll.name}_birds", (center[0] - 30.0, center[1] + 70.0, 40.0), coll, n=5, seed=seed,
                  speed=(0.12, 0.04), f_end=600)


# =============================================================================== the Ötztal (valley)
def chalet(name, loc, rot_z, coll, seed=0, w=8.0, d=7.0):
    """A Tyrolean house: white plaster ground floor, dark wood upper floor, a wide shallow roof, a wooden balcony
    with red geraniums, green shutters, a few small windows."""
    r = random.Random(seed)
    root = PR.root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_base", (w, d, 3.0), (0, 0, 1.5), mat("#E8E2D4", rough=0.8, noise=0.05), root, bevel=0.05, coll=coll)
    box(f"{name}_up", (w + 0.1, d + 0.1, 2.6), (0, 0, 4.3), wood(r.choice(["#7A4A28", "#6A4024", "#8A5630"]),
                                                                pscale=0.35), root, bevel=0.04, coll=coll)
    PR.gable_roof(f"{name}_roof", (w + 2.4, d + 2.0), 2.0, (0, 0, 5.6), mat("#5A4A40", rough=0.8, noise=0.1), root,
                  coll)
    box(f"{name}_balc", (w + 0.6, 1.0, 0.9), (0, -d / 2 - 0.55, 3.6), wood("#5E3A1E", pscale=0.25), root, bevel=0.02,
        coll=coll)
    for j in range(6):
        sphere(f"{name}_ger{j}", 0.16, (-w / 2 + 0.6 + j * (w - 1.2) / 5, -d / 2 - 1.05, 4.12),
               mat("#D8202E", rough=0.6), root, segs=8, coll=coll)
    for k, wx in enumerate((-w / 4, w / 4)):
        for j, wz in enumerate((1.6, 4.5)):
            box(f"{name}_w{k}{j}", (0.9, 0.1, 0.9), (wx, -d / 2 - 0.04, wz), mat("#3A5A7A", rough=0.05, spec=1.0),
                root, bevel=0.01, coll=coll)
            for sx in (-1, 1):
                box(f"{name}_sh{k}{j}{sx}", (0.42, 0.06, 1.0), (wx + sx * 0.7, -d / 2 - 0.07, wz),
                    mat("#2E6A3E", rough=0.6), root, bevel=0.01, coll=coll)
    return root


def larch_geo(g_trunk, g_leaf, x, y, z, s):
    g_trunk.prism(x, y, z - 0.2, 0.2 * s, 2.0 * s, n=5, r_top=0.12 * s)
    for t in range(3):
        g_leaf.cone(x, y, z + (1.3 + t * 1.4) * s, (1.7 - t * 0.42) * s, 2.4 * s, n=7, a0=t * 0.5)


def valley(coll):
    """The Ötztal: green floor, meadows, the road (south-north), the ÖTZTAL sign, chalets, larches, a river with a
    bridge, fences, snowy mountains all around."""
    x0 = VX
    box(f"{P}v_floor", (1400.0, 1400.0, 1.0), (x0, 0.0, -0.5), mat("#4E8A3E", rough=0.95, noise=0.16), None, bevel=0,
        coll=coll)
    r = random.Random(61)
    for k in range(14):
        decal(f"{P}v_meadow{k}", f"{P}meadow.png", (12.0, 12.0), (x0 + (k % 7 - 3) * 11.0, -14.0 + (k // 7) * 34.0,
                                                                 0.004 + 0.003 * (k % 3)),
              rot=(D(-90), 0, D(90 * (k % 4))), coll=coll, rough=0.9)
    for k in range(8):
        decal(f"{P}v_road{k}", f"{P}road.png", (6.0, 14.0), (x0 + 6.5, -48.0 + k * 13.8, 0.014 + 0.003 * (k % 2)),
              rot=(D(-90), 0, 0), coll=coll, rough=0.85)
    sx_, sy_, _ = VALLEY_SIGN
    root = PR.root_of(f"{P}vsign", (sx_, sy_, 0.0), 0.0, coll=coll)
    for s in (-1, 1):
        box(f"{P}vsign_post{s}", (0.24, 0.24, 2.8), (s * 1.45, 0.0, 1.4), wood("#5A3A22"), root, bevel=0.03, coll=coll)
    box(f"{P}vsign_board", (3.3, 0.14, 1.5), (0, 0.0, 2.0), wood("#4A2E18"), root, bevel=0.03, coll=coll)
    one_sided(decal(f"{P}vsign_face", f"{P}valleysign.png", (3.2, 1.4), (0, -0.08, 2.0), root, coll=coll, rough=0.8))
    box(f"{P}vsign_roof", (3.9, 0.7, 0.12), (0, 0.0, 2.86), wood(WOOD_D), root, rot=(0, 0, 0), bevel=0.02, coll=coll)
    for k in range(9):
        sphere(f"{P}vsign_flo{k}", 0.13, (-1.6 + k * 0.4, -0.6, 0.15), mat(["#D8202E", "#F6D84A", "#F2F0E8"][k % 3],
                                                                          rough=0.6), root, segs=8, coll=coll)
    _near(f"{P}vsign", sx_, sy_, 1.8)
    for k, (dx, dy, rz) in enumerate(((-16.0, 18.0, 0.1), (-30.0, 28.0, -0.2), (18.0, 24.0, 0.15), (30.0, 40.0, -0.1),
                                      (-22.0, 52.0, 0.3), (10.0, 58.0, 0.0), (-44.0, 8.0, 0.4))):
        chalet(f"{P}v_house{k}", (x0 + dx, dy, 0.0), rz, coll, seed=k)
        _near(f"{P}v_house{k}", x0 + dx, dy, 6.0)
    gt, gl = Geo(), Geo()
    for k in range(140):
        x, y = x0 + r.uniform(-140, 140), r.uniform(-40, 200)
        if abs(x - (x0 + 6.5)) < 6 or (abs(x - x0) < 40 and y < 66):
            continue
        larch_geo(gt, gl, x, y, 0.0, r.uniform(1.4, 2.2))
    gt.obj(f"{P}v_trunks", mat("#6A4A30", rough=0.9, noise=0.15), coll)
    gl.obj(f"{P}v_larches", mat("#4E8A44", rough=0.85, noise=0.14), coll)
    for k, (dx, dy) in enumerate(((-6.0, 10.0), (-9.0, 4.0), (12.0, 12.0), (-4.0, -6.0))):
        nm = f"{P}v_tree{k}"
        g1, g2 = Geo(), Geo()
        larch_geo(g1, g2, 0.0, 0.0, 0.0, 1.25)
        t = g1.obj(f"{nm}_t", mat("#6A4A30", rough=0.9, noise=0.15), coll)
        lv = g2.obj(nm, mat("#4E8A44", rough=0.85, noise=0.14), coll)
        lv.location = (x0 + dx, dy, 0.0)
        t.parent = lv
        _near(nm, x0 + dx, dy, 2.2)
    rv = box(f"{P}v_river", (9.0, 600.0, 0.2), (x0 + 30.0, 0.0, 0.02), mat("#5A8CC8", rough=0.08, spec=0.9), None,
             bevel=0, coll=coll)
    rv.rotation_euler = (0, 0, D(4))
    box(f"{P}v_bridge", (12.0, 3.0, 0.3), (x0 + 30.0, 70.0, 0.9), wood("#7A5030"), None, bevel=0.04, coll=coll)
    fg = Geo()                                                     # wooden rail fences along the meadows
    for (ax, ay), (bx, by) in (((x0 - 14.0, -10.0), (x0 - 14.0, 40.0)), ((x0 + 12.0, -10.0), (x0 + 12.0, 2.0)),
                               ((x0 + 12.0, 10.0), (x0 + 12.0, 40.0))):
        L = math.hypot(bx - ax, by - ay)
        ang = math.atan2(by - ay, bx - ax)
        n = int(L / 2.5)
        for k in range(n + 1):
            t = k / n
            fg.box(ax + (bx - ax) * t, ay + (by - ay) * t, 0.0, 0.12, 0.12, 1.1)
        for zz in (0.45, 0.9):
            fg.box((ax + bx) / 2, (ay + by) / 2, zz, L, 0.06, 0.1, ang)
    fg.obj(f"{P}v_fences", wood("#7A5A38"), coll)
    for k in range(12):
        a = D(k * 30 + r.uniform(-8, 8))
        rad = r.uniform(380, 620)
        horn(f"{P}v_mtn{k}", (x0 + math.cos(a) * rad, math.sin(a) * rad, -10.0), r.uniform(160, 240),
             r.uniform(170, 300), coll, seed=200 + k, snow_from=0.4)
    sky_bits(coll, (x0, 0.0), seed=9)


# =============================================================================== the 1991 lab
def copper_axe_geo(name, parent, coll, s=1.0):
    """The copper axe lying on the table / in a hand: yew handle, copper blade bound with leather (grip = root)."""
    root = empty(name, (0, 0, 0), parent, coll)
    box(f"{name}_h", (0.05 * s, 0.05 * s, 0.62 * s), (0, 0, 0.18 * s), mat("#9A6A38", rough=0.6, noise=0.1), root,
        bevel=0.015 * s, coll=coll)
    box(f"{name}_head", (0.08 * s, 0.1 * s, 0.12 * s), (0, -0.02 * s, 0.46 * s), mat("#8A5A2E", rough=0.7), root,
        bevel=0.02 * s, coll=coll)
    box(f"{name}_blade", (0.03 * s, 0.13 * s, 0.09 * s), (0, -0.12 * s, 0.46 * s),
        mat("#C87533", metal=0.9, rough=0.25), root, bevel=0.01 * s, coll=coll)
    box(f"{name}_bind", (0.09 * s, 0.11 * s, 0.04 * s), (0, -0.02 * s, 0.41 * s), mat("#4A2E18", rough=0.8), root,
        bevel=0.01 * s, coll=coll)
    return root


def lab(coll):
    """The research lab (1991): light blue-grey walls, a grey-blue floor, a ceiling with panel lights; the exam
    table under two articulated lamps with the finds laid out; side bench with a microscope and the beige computer;
    shelves with jars; the cold-room door; the poster. The south wall (camera side) is open."""
    ox, oy = LX, 0.0
    W_, Dp, H = 14.0, 11.0, 4.2
    wall = mat("#AEBCCB", rough=0.9, noise=0.05)
    box(f"{P}lab_floor", (W_, Dp, 0.1), (ox, oy, -0.04), mat("#7A8696", rough=0.6, noise=0.06, pattern="tiles",
                                                             pscale=0.6), None, bevel=0, coll=coll)
    box(f"{P}lab_ceil", (W_ + 0.4, Dp + 0.4, 0.12), (ox, oy, H + 0.06), mat("#BCC2CC", rough=0.9), None, bevel=0,
        coll=coll)
    box(f"{P}lab_back", (W_, 0.3, H), (ox, oy + Dp / 2, H / 2), wall, None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{P}lab_side{sx}", (0.3, Dp, H), (ox + sx * W_ / 2, oy, H / 2), wall, None, bevel=0, coll=coll)
    box(f"{P}lab_band", (W_, 0.04, 0.4), (ox, oy + Dp / 2 - 0.17, 1.0), mat("#2E5A7A", rough=0.6), None, bevel=0,
        coll=coll)
    box(f"{P}lab_posterf", (1.32, 0.06, 1.72), (ox - 2.6, oy + Dp / 2 - 0.18, 2.3), mat("#3A3E48", rough=0.6), None,
        bevel=0.02, coll=coll)
    one_sided(decal(f"{P}lab_poster", f"{P}poster.png", (1.2, 1.6), (ox - 2.6, oy + Dp / 2 - 0.23, 2.3), coll=coll,
                    rough=0.8))
    dr = PR.root_of(f"{P}lab_cold", (ox + 3.4, oy + Dp / 2 - 0.2, 0.0), 0.0, coll=coll)
    box(f"{P}lab_cold_d", (1.6, 0.16, 2.4), (0, 0, 1.2), mat("#9AA4AE", metal=0.6, rough=0.35), dr, bevel=0.03,
        coll=coll)
    box(f"{P}lab_cold_h", (0.08, 0.1, 0.5), (0.6, -0.12, 1.2), mat("#3A3E48", metal=0.5), dr, bevel=0.01, coll=coll)
    box(f"{P}lab_cold_signb", (0.84, 0.04, 0.44), (0, -0.1, 2.0), mat("#2E5A8A"), dr, bevel=0, coll=coll)
    one_sided(decal(f"{P}lab_cold_sign", f"{P}kuehl.png", (0.8, 0.4), (0, -0.125, 2.0), dr, coll=coll, rough=0.6))
    jar_cols = ["#C8D8C0", "#D8C8A0", "#B8C8D8", "#E0D0B0"]
    for sh in range(2):
        sx0 = ox - 5.6 + sh * 9.6
        box(f"{P}lab_shelf{sh}", (2.4, 0.4, 2.2), (sx0, oy + Dp / 2 - 0.4, 1.1), wood("#9A7A58"), None, bevel=0.02,
            coll=coll)
        for j in range(3):
            for i in range(5):
                cylinder(f"{P}lab_jar{sh}{j}{i}", 0.09, 0.26, (sx0 - 0.9 + i * 0.45, oy + Dp / 2 - 0.62, 0.55 + j * 0.62),
                         mat(jar_cols[(i + j) % 4], rough=0.15, spec=0.7), None, verts=10, coll=coll)
    tx, ty, _ = TABLE
    tb = PR.root_of(f"{P}lab_table", (tx, ty, 0.0), 0.0, coll=coll)
    steel = mat("#B4BCC4", metal=0.7, rough=0.3)
    box(f"{P}lab_ttop", (2.8, 1.3, 0.08), (0, 0, TABLE_Z - 0.04), steel, tb, bevel=0.02, coll=coll)
    box(f"{P}lab_tcloth", (2.6, 1.15, 0.02), (0, 0, TABLE_Z + 0.01), mat("#8AA6BC", rough=0.9), tb, bevel=0, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{P}lab_tleg{sx}{sy}", (0.08, 0.08, TABLE_Z - 0.08), (sx * 1.3, sy * 0.55, (TABLE_Z - 0.08) / 2), steel,
                tb, bevel=0.01, coll=coll)
    z = TABLE_Z + 0.025
    decal(f"{P}lab_coat", f"{P}item_coat.png", (0.9, 1.0), (-0.75, 0.05, z), tb, rot=(D(-90), 0, D(180)), coll=coll,
          rough=0.9)
    decal(f"{P}lab_cape", f"{P}item_cape.png", (0.8, 0.72), (0.2, 0.15, z + 0.002), tb, rot=(D(-90), 0, D(180)),
          coll=coll, rough=0.9)
    decal(f"{P}lab_legs", f"{P}item_legs.png", (0.5, 0.75), (0.95, 0.1, z + 0.004), tb, rot=(D(-90), 0, D(180)),
          coll=coll, rough=0.9)
    for k, dx in enumerate((0.75, 1.05)):                          # the two shoes
        b = box(f"{P}lab_shoe{k}", (0.16, 0.3, 0.12), (dx, -0.42, z + 0.06), mat("#4A3020", rough=0.95, noise=0.3), tb,
                rot=(0, 0, D(10 - 20 * k)), bevel=0.05, coll=coll)
        bumpy(b, 0.012, 0.05)
    ax = copper_axe_geo(f"{P}lab_axe", tb, coll)                  # the axe lies flat (blade up, towards the camera)
    ax.location = (-0.15, -0.42, z + 0.035)
    ax.rotation_euler = (D(90), 0, D(-90))
    bow = box(f"{P}lab_bow", (2.2, 0.05, 0.05), (0.0, 0.48, z + 0.03), mat("#B0804A", rough=0.6), tb, bevel=0.015,
              coll=coll)
    bow.rotation_euler = (0, 0, D(2))
    q = cylinder(f"{P}lab_quiver", 0.08, 0.9, (-1.0, -0.38, z + 0.08), mat("#6A4426", rough=0.8, noise=0.15), tb,
                 rot=(0, D(90), D(8)), verts=10, coll=coll)
    q.name = f"{P}lab_quiver"
    for k in range(3):                                             # arrows next to it
        PR.tube(f"{P}lab_arrow{k}", (-1.25, -0.2 + k * 0.05, z + 0.02), (-0.45, -0.16 + k * 0.05, z + 0.02), 0.008,
                mat("#C8A070", rough=0.6), tb, coll, verts=4)
    for k, (dx, rz) in enumerate(((-1.6, D(-30)), (1.6, D(30)))):  # articulated lamps (clamped to the table)
        lp = PR.root_of(f"{P}lab_lamp{k}", (tx + dx, ty + 0.5, 0.0), rz, coll=coll)
        cylinder(f"{P}lab_lamp{k}_b", 0.16, 0.06, (0, 0, 0.03), mat("#2E3A4A", rough=0.4), lp, verts=12, coll=coll)
        PR.tube(f"{P}lab_lamp{k}_a1", (0, 0, 0.05), (0, 0, 1.55), 0.03, mat("#C8CCD2", metal=0.5), lp, coll, verts=6)
        PR.tube(f"{P}lab_lamp{k}_a2", (0, 0, 1.55), (0, -0.7, 1.75), 0.03, mat("#C8CCD2", metal=0.5), lp, coll, verts=6)
        frustum(f"{P}lab_lamp{k}_sh", 0.22, 0.1, 0.22, (0, -0.8, 1.66), mat("#2E5A8A", rough=0.4), lp, verts=14,
                coll=coll)
        cylinder(f"{P}lab_lamp{k}_g", 0.18, 0.02, (0, -0.8, 1.55), mat("#FFF4DC", emit="#FFF0D0", emit_strength=2.0),
                 lp, verts=14, coll=coll)
        C.spot(f"{P}lab_lamp{k}_l", (tx + dx * 0.6, ty + 0.1, 1.5), (0, 0, 0), 120, "#FFF2DC", size_deg=70, blend=0.6,
               shadow=False)
    bx = ox - 4.8                                                  # side bench: microscope, computer
    bb = PR.root_of(f"{P}lab_bench", (bx, oy + 2.4, 0.0), D(90), coll=coll)
    box(f"{P}lab_bench_t", (2.6, 0.9, 0.06), (0, 0, 0.92), mat("#E0DCD0", rough=0.5), bb, bevel=0.01, coll=coll)
    box(f"{P}lab_bench_c", (2.5, 0.8, 0.86), (0, 0, 0.44), mat("#5A7A9A", rough=0.6), bb, bevel=0.02, coll=coll)
    ms = PR.root_of(f"{P}lab_micro", (-0.7, 0.0, 0.95), 0.0, parent=bb, coll=coll)
    box(f"{P}lab_micro_b", (0.3, 0.36, 0.06), (0, 0, 0.03), mat("#2A2E36", rough=0.4), ms, bevel=0.01, coll=coll)
    box(f"{P}lab_micro_arm", (0.08, 0.1, 0.42), (0, 0.12, 0.25), mat("#E8E8E4", rough=0.4), ms, rot=(D(-15), 0, 0),
        bevel=0.02, coll=coll)
    cylinder(f"{P}lab_micro_t", 0.04, 0.3, (0, -0.02, 0.4), mat("#2A2E36", rough=0.3), ms, rot=(D(30), 0, 0), verts=10,
             coll=coll)
    pc = PR.root_of(f"{P}lab_pc", (0.6, 0.0, 0.95), 0.0, parent=bb, coll=coll)
    box(f"{P}lab_pc_case", (0.5, 0.5, 0.42), (0, 0.05, 0.21), mat("#D8D0B8", rough=0.5), pc, bevel=0.04, coll=coll)
    box(f"{P}lab_pc_bezel", (0.46, 0.04, 0.36), (0, -0.21, 0.23), mat("#CCC4AC", rough=0.5), pc, bevel=0.02, coll=coll)
    decal(f"{P}lab_pc_screen", f"{P}crt.png", (0.36, 0.27), (0, -0.235, 0.24), pc, coll=coll, unlit=True,
          unlit_strength=0.9)
    box(f"{P}lab_pc_kb", (0.5, 0.18, 0.03), (0, -0.4, 0.02), mat("#D8D0B8", rough=0.5), pc, bevel=0.01, coll=coll)
    PR.plant_pot(f"{P}lab_plant", (ox + 6.2, oy + 4.6, 0.0), s=1.2, coll=coll, seed=3)
    for k, (dx, dy, pw) in enumerate(((-3.0, 0.5, 220), (3.0, 0.5, 220), (0.0, -2.5, 200))):
        box(f"{P}lab_panel{k}", (1.4, 0.6, 0.04), (ox + dx, oy + dy, H - 0.03), mat("#F2F2EE", emit="#F2F4F8",
                                                                                   emit_strength=0.8),
            None, bevel=0, coll=coll)
        C.area(f"{P}lab_light{k}", (ox + dx, oy + dy, H - 0.15), (0, 0, 0), pw, "#F4F6FF", size=1.6)
    C.area(f"{P}lab_fillroom", (ox, oy - 3.5, H - 0.3), (0, 0, 0), 260, "#FFF4E8", size=6.0)


# =============================================================================== the 2001 X-ray room
def clinic(coll):
    """The X-ray room (2001): pale green-grey walls, a grey floor, the X-ray machine (a ceiling rail, the arm and
    the tube head over the table), the table with a folded blanket (nobody lies on it), the lightbox with the film
    on a dark wall panel (lightbox_on() lights it), the control window with the monitor, the RÖNTGEN sign over the
    door, a warning lamp, a plant. The south wall is open."""
    ox, oy = CX, 0.0
    W_, Dp, H = 12.0, 10.0, 3.6
    wall = mat("#A8BCB4", rough=0.9, noise=0.05)
    box(f"{P}cl_floor", (W_, Dp, 0.1), (ox, oy, -0.04), mat("#7A8088", rough=0.55, noise=0.06, pattern="tiles",
                                                            pscale=0.5), None, bevel=0, coll=coll)
    box(f"{P}cl_ceil", (W_ + 0.4, Dp + 0.4, 0.12), (ox, oy, H + 0.06), mat("#BCC2C6", rough=0.9), None, bevel=0,
        coll=coll)
    box(f"{P}cl_back", (W_, 0.3, H), (ox, oy + Dp / 2, H / 2), wall, None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{P}cl_side{sx}", (0.3, Dp, H), (ox + sx * W_ / 2, oy, H / 2), wall, None, bevel=0, coll=coll)
    lx, ly, lz = LIGHTBOX
    box(f"{P}cl_panel", (2.6, 0.06, 2.0), (lx, oy + Dp / 2 - 0.18, lz), mat("#3A4450", rough=0.7), None, bevel=0.02,
        coll=coll)                                                 # dark panel: the lit film never sits on a pale wall
    box(f"{P}cl_lbox", (1.4, 0.12, 1.08), (lx, ly + 0.1, lz), mat("#C8CCD2", rough=0.4), None, bevel=0.02, coll=coll)
    decal(f"{P}cl_film", f"{P}xray.png", (1.2, 0.9), (lx, ly, lz), coll=coll, unlit=True, unlit_strength=0.9)
    cov = box(f"{P}cl_cover", (1.24, 0.01, 0.94), (lx, ly - 0.012, lz), mat("#1A2230", rough=0.6), None, bevel=0,
              coll=coll)                                           # the lightbox switched off (lightbox_on hides it)
    cov.name = f"{P}cl_cover"
    ring = decal(f"{P}cl_ring", f"{P}xray_ring.png", (0.3, 0.3), (ARROWHEAD[0], ly - 0.03, ARROWHEAD[2]), coll=coll,
                 unlit=True, unlit_strength=1.0)
    key_visible(ring, 0, False)
    xt = XTABLE
    tb = PR.root_of(f"{P}cl_table", (xt[0], xt[1], 0.0), 0.0, coll=coll)
    box(f"{P}cl_ttop", (2.4, 0.9, 0.1), (0, 0, 0.82), mat("#D8DCE0", rough=0.4), tb, bevel=0.03, coll=coll)
    box(f"{P}cl_tbase", (0.8, 0.6, 0.78), (0, 0, 0.39), mat("#6A7A8A", rough=0.4), tb, bevel=0.04, coll=coll)
    box(f"{P}cl_blanket", (0.7, 0.6, 0.14), (0.7, 0.0, 0.94), mat("#5A8AB8", rough=0.9, noise=0.08), tb, bevel=0.04,
        coll=coll)
    box(f"{P}cl_pillow", (0.5, 0.36, 0.12), (-0.85, 0.0, 0.93), mat("#C8D4DE", rough=0.9), tb, bevel=0.05, coll=coll)
    grey = mat("#C8CCD0", metal=0.5, rough=0.3)
    box(f"{P}cl_rail", (0.2, 7.0, 0.12), (xt[0], oy + 0.5, H - 0.1), grey, None, bevel=0.02, coll=coll)
    arm = PR.root_of(f"{P}cl_arm", (xt[0], xt[1], H - 0.16), 0.0, coll=coll)
    box(f"{P}cl_arm_col", (0.22, 0.22, 1.75), (0, 0, -0.875), grey, arm, bevel=0.03, coll=coll)
    head = empty(f"{P}cl_head", (0, 0, -1.85), arm, coll)      # the tube head at z ~1.6: its handle at chest height
    box(f"{P}cl_tube", (0.6, 0.5, 0.36), (0, 0, 0), mat("#E4E6E8", rough=0.4), head, bevel=0.06, coll=coll)
    box(f"{P}cl_coll", (0.36, 0.36, 0.14), (0, 0, -0.24), mat("#4A5260", rough=0.4), head, bevel=0.03, coll=coll)
    box(f"{P}cl_handle", (0.5, 0.06, 0.06), (0, -0.3, 0.0), mat("#2A2E36"), head, bevel=0.01, coll=coll)
    box(f"{P}cl_lampx", (0.08, 0.02, 0.06), (0.15, -0.26, 0.1), mat("#E8A020", emit="#FFB030", emit_strength=1.0),
        head, bevel=0, coll=coll)
    cb = PR.root_of(f"{P}cl_booth", BOOTH[:2] + (0.0,), 0.0, coll=coll)   # the control corner: the doctor stands
    box(f"{P}cl_booth_w", (2.6, 0.2, 2.6), (0, 0.9, 1.3), mat("#B8C4C0", rough=0.8), cb, bevel=0.02, coll=coll)
    box(f"{P}cl_booth_g", (1.4, 0.06, 0.8), (0, 0.78, 1.6), mat("#9ABCD0", rough=0.05, spec=0.6, alpha=0.3), cb,
        bevel=0.01, coll=coll)                                     # between the desk and the lead wall, facing south
    box(f"{P}cl_desk", (1.6, 0.7, 0.06), (0, -0.4, 0.86), mat("#E0DCD0", rough=0.5), cb, bevel=0.01, coll=coll)
    box(f"{P}cl_desk_b", (1.5, 0.6, 0.84), (0, -0.4, 0.42), mat("#7A8A9A", rough=0.5), cb, bevel=0.02, coll=coll)
    box(f"{P}cl_mon", (0.56, 0.08, 0.42), (0.4, -0.4, 1.15), mat("#2A2E36", rough=0.4), cb, bevel=0.02, coll=coll)
    decal(f"{P}cl_monitor", f"{P}monitor.png", (0.5, 0.36), (0.4, -0.355, 1.15), cb, rot=(0, 0, D(180)), coll=coll,
          unlit=True, unlit_strength=0.9)                          # the screen faces the doctor (north)
    box(f"{P}cl_button", (0.2, 0.16, 0.08), (BOOTH_BTN[0] - BOOTH[0], BOOTH_BTN[1] - BOOTH[1], 0.92),
        mat("#2A2E36", rough=0.4), cb, bevel=0.02, coll=coll)
    cylinder(f"{P}cl_btn", 0.04, 0.04, (BOOTH_BTN[0] - BOOTH[0], BOOTH_BTN[1] - BOOTH[1], 0.97),
             mat("#D8302A", emit="#FF3A30", emit_strength=0.6), cb, verts=12, coll=coll)
    box(f"{P}cl_door", (1.2, 0.1, 2.2), (ox - 4.6, oy + Dp / 2 - 0.12, 1.1), mat("#8A9AA6", rough=0.5), None,
        bevel=0.02, coll=coll)
    box(f"{P}cl_signb", (1.04, 0.04, 0.34), (ox - 4.6, oy + Dp / 2 - 0.16, 2.55), mat("#B8302A"), None, bevel=0,
        coll=coll)
    one_sided(decal(f"{P}cl_sign", f"{P}rontgen.png", (1.0, 0.3), (ox - 4.6, oy + Dp / 2 - 0.19, 2.55), coll=coll,
                    rough=0.6))
    cylinder(f"{P}cl_warn", 0.1, 0.08, (ox - 4.6, oy + Dp / 2 - 0.18, 3.0), mat("#E8A020", emit="#FFB030",
                                                                                 emit_strength=0.8),
             None, rot=(D(90), 0, 0), verts=12, coll=coll)
    PR.plant_pot(f"{P}cl_plant", (ox - 5.2, oy + 1.0, 0.0), s=1.2, coll=coll, seed=6)
    for k, (dx, dy, pw) in enumerate(((-2.5, 0.5, 170), (2.5, 0.5, 170))):
        box(f"{P}cl_panel{k}", (1.2, 0.6, 0.04), (ox + dx, oy + dy, H - 0.03), mat("#F2F2EE", emit="#F2F4F8",
                                                                                  emit_strength=0.6),
            None, bevel=0, coll=coll)
        C.area(f"{P}cl_light{k}", (ox + dx, oy + dy, H - 0.15), (0, 0, 0), pw, "#F2F6FF", size=1.4)
    C.area(f"{P}cl_fillroom", (ox, oy - 3.0, H - 0.3), (0, 0, 0), 220, "#FFF4E8", size=5.0)


def lightbox_on(f):
    """The film lights up at frame f (the dark cover disappears)."""
    cov = bpy.data.objects.get(f"{P}cl_cover")
    if cov is not None:
        key_visible(cov, 0, True)
        key_visible(cov, max(1, f), False)


def ring_pop(f):
    """The red ring around the arrowhead pops in at frame f (small bounce)."""
    ring = bpy.data.objects.get(f"{P}cl_ring")
    if ring is None:
        return None
    key_visible(ring, 0, False)
    key_visible(ring, max(1, f), True)
    key(ring, f, scale=(0.2, 0.2, 0.2))
    key(ring, f + 4, scale=(1.25, 1.25, 1.25))
    key(ring, f + 8, scale=(1.0, 1.0, 1.0))
    return ring


# =============================================================================== effects for the shots
def snow(center, size=24.0, count=1400, f0=1, drift=0.6, name="snow", avoid=()):
    """Falling snow around center: small flat flakes in one mesh, falling slowly with a sideways drift in a loop
    (alpha 0.55: the shot check sees through them, no lens alarm). avoid = [(x, y, r), ...]: no flake column
    within r of these points (the camera path), so no flake ever passes right in front of the lens."""
    r = random.Random(7)
    holder = empty(f"{name}_holder", (center[0], center[1], 0.0))
    m = mat("#F4F6FC", rough=0.6, emit="#E8EEF8", emit_strength=0.5, alpha=0.55, name="snow_m")
    top = 9.0
    verts, faces = [], []
    for _ in range(min(count, 3000)):
        x, y = r.uniform(-size / 2, size / 2), r.uniform(-size / 2, size / 2)
        z = r.uniform(-top, 2 * top)
        if any(math.hypot(center[0] + x - ax, center[1] + y - ay) < ar for ax, ay, ar in avoid):
            continue
        s = r.uniform(0.018, 0.034)
        k = len(verts)
        verts += [(x - s, y, z - s), (x + s, y, z - s), (x + s, y, z + s), (x - s, y, z + s)]
        faces.append((k, k + 1, k + 2, k + 3))
        k = len(verts)
        verts += [(x, y - s, z - s), (x, y + s, z - s), (x, y + s, z + s), (x, y - s, z + s)]
        faces.append((k, k + 1, k + 2, k + 3))
    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    me.materials.append(m)
    _link(ob, None)
    ob.parent = holder
    if hasattr(ob, "visible_shadow"):
        ob.visible_shadow = False
    key(ob, 0, loc=(0, 0, 0))
    key(ob, 72, loc=(drift * 6, drift * 2, -top))
    linear(ob)
    for fc in C._fcurves(ob.animation_data.action):
        fc.modifiers.new("CYCLES")
    if f0 > 1:
        key_visible(ob, 0, False)
        key_visible(ob, f0, True)
    return holder


def fog_bank(name, loc, size=(10.0, 4.0, 2.0), f0=1, f1=60, drift=(1.5, 0.0, 0.0), alpha=0.35, col="#F2EADE"):
    """A bank of bright fog: a few flattened soft balls (alpha <= 0.4: see-through for the check) drifting."""
    r = random.Random(sum(map(ord, name)))
    root = empty(name, tuple(loc))
    m = mat(col, rough=1.0, emit=col, emit_strength=0.4, alpha=alpha, name=f"fog_{col}_{alpha}")
    for k in range(5):
        s = sphere(f"{name}_{k}", 1.0, (r.uniform(-size[0] / 3, size[0] / 3), r.uniform(-size[1] / 3, size[1] / 3),
                                        r.uniform(0, size[2] / 2)), m, root, segs=12)
        s.scale = (size[0] / 2.4, size[1] / 2.4, size[2] / 2.2)
        if hasattr(s, "visible_shadow"):
            s.visible_shadow = False
    key(root, f0, loc=tuple(loc))
    key(root, f1 + 30, loc=(loc[0] + drift[0], loc[1] + drift[1], loc[2] + drift[2]))
    linear(root)
    return root


def arrow(name, coll=None):
    """A Copper-Age arrow (tip = +Y local): a wooden shaft, a small grey stone tip, three feathers at the back."""
    root = empty(name, (0, 0, 0), None, coll)
    box(f"{name}_shaft", (0.025, 0.85, 0.025), (0, 0, 0), mat("#B08850", rough=0.6), root, bevel=0, coll=coll)
    cone(f"{name}_tip", 0.035, 0.09, (0, 0.47, 0), mat("#7A7A80", rough=0.5), root, rot=(D(-90), 0, 0), verts=4,
         coll=coll)
    for k in range(3):
        box(f"{name}_fe{k}", (0.004, 0.16, 0.05), (0, -0.36, 0), mat("#E8E2D2", rough=0.8), root,
            rot=(0, D(120 * k), 0), bevel=0, coll=coll)
    return root


def hide_blockers(cams, target, margin=0.6, extra=()):
    """Hides (for this shot) every hideable thing near the sets (NEAR, + extra (name, x, y, radius)) that stands
    close to a line camera -> target for one of the camera positions (2D test, blitz_ranger)."""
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


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (build_world.py --world oetzi_alps)."""
    sc = bpy.context.scene
    K.sky(sc)
    MODERN.clear()
    NEAR.clear()
    FIND_PARTS.clear()
    coll = coll or C.collection(LOC_ALPS)
    terrain(coll)
    ground_decals(coll)
    rocks(coll)
    mountains(coll)
    signpost(coll)
    border_stone(coll)
    cairns(coll)
    find_spot(coll)
    archer_rock(coll)
    hut(coll)
    heli(f"{P}heli", (HELIPAD[0], HELIPAD[1], 0.0), D(-30), coll)
    _modern(f"{P}heli", f"{P}padsnow")
    sky_bits(coll, (0.0, 0.0), seed=7)
    valley(C.collection(LOC_VALLEY))
    lab(C.collection(LOC_LAB))
    clinic(C.collection(LOC_CLINIC))
    _tag()
    mood("day")
    K.only(LOC_ALPS)
    print("OETZI ALPS:", len(bpy.data.objects), "objects")
    return coll
