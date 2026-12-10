"""GRÖNLAND, around 982: the world of videos/03-groenland ("Warum Grönland Grünland heißt").

Three places far apart on one sea (x = east, y = north; 1 unit = 1 m; sea surface at z = 0):
- GREENLAND (LOC_gr_ice, around the origin): a fjord coast. The land top is at LAND_Z, its front (the pebble
  beach) runs along y = -2 facing the sea to the south. Landmarks: the huge GLACIER FRONT (blue-white ice cliff,
  24-34 m high, x -100..-15, its face at y = -3.5 in the water), the ICE SHEET rising behind everything (white
  domes 30-110 m, y 60-500), snowy mountains east (x 40-220) and across the fjord to the south (y -260..-420),
  icebergs and floes in the fjord. Erik's longship "gr_knarr" is beached at SHIP_G (bow north, on the pebbles).
  A small green MEADOW (flowers, grass) around MEADOW, Erik's camp (fire at FIRE, wool tent at TENT, a wood pile,
  a fish rack), the big wooden sign "GRÜNLAND" at SIGN (faces south, readable from the sea side), a rock ridge
  with snow behind the camp (y 18-55). SEAL_SPOT: a flat rock at the water's edge.
- ICELAND (LOC_gr_isl, x around IX = 700): the harbour village. Wooden jetty along x = IX from the beach to
  y = -26 (deck at JETTY_Z), three longships at their berths (gr_ship1..3), market stalls along y ~ 5 (BARREL_SPOT:
  the barrel Erik stands on), turf longhouses with grass roofs (y 16-36, ERIK_HOUSE), the law rock of the
  assembly (THING), a stone sheep pen, fish racks, birches, green hills and snowy mountains to the north.
- AMERICA (LOC_gr_vin, x around VX = -700): a far, forested coast (pines, a beach, green hills) at y ~ 110.
The sea, its painted wave tiles and the four big ships are in LOC_gr_sea (always shown): a shot moves a ship
with place_ship() / voyage() (each shot reopens the .blend, so it never affects the next shot).
Moods: mood("day") (bright arctic day, blue shadows, the default), "iceland", "fog" (bright sea fog), "vin"
(warm golden light over the forest coast).
No flags anywhere; no horned helmets.

    blender -b --factory-startup -P tools/blender/build_world.py -- --world groenland --out assets/blender/groenland.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, key, linear, smooth
from .rig import frustum, bumpy
from .tex import decal, box_tex_mat

D = math.radians
P = "gr_"                                   # prefix of every object and texture of this world
LOC_SEA, LOC_ICE, LOC_ISL, LOC_VIN = "LOC_gr_sea", "LOC_gr_ice", "LOC_gr_isl", "LOC_gr_vin"
LAND_Z = 0.40                               # top of the land (Greenland and Iceland)
GZ = LAND_Z + 0.02                          # where feet stand on land
SHORE_Y = -2.0                              # front edge of the land (Greenland and Iceland)
# ---- Greenland
SHIP_G = (9.0, -10.0, 0.0)                  # Erik's longship beached, bow to the north (rot_z = pi)
SIGN = (1.6, 7.2, LAND_Z)                   # centre of the sign (faces south)
SIGN_W, SIGN_H, SIGN_Z = 3.4, 1.3, 1.55     # board size, height of its centre above the ground
ERIK_SIGN = (3.95, 6.7, GZ)                 # where Erik stands next to the sign
MEADOW = (3.0, 10.0, LAND_Z)
FIRE = (9.0, 12.0, LAND_Z)
TENT = (13.5, 15.0, LAND_Z)
SEAL_SPOT = (-4.0, -1.2, LAND_Z)            # flat rock at the water's edge
ICE_PATCH = (-10.5, 12.5, 9.0, 9.0)         # a sheet of bare ice on the land by the glacier (x, y, w, d)
GLACIER_X = (-100.0, -15.0)
GLACIER_FACE_Y = -3.5
# ---- Iceland
IX = 700.0
JETTY_Z = 1.05
JETTY_Y = (-1.5, -26.0)
SHIP_I = {"gr_ship1": (IX - 5.2, -15.0, 0.0), "gr_ship2": (IX + 5.4, -17.0, 0.0), "gr_ship3": (IX + 18.0, -9.0, 0.0)}
STALLS = [(IX - 15.0, 5.0), (IX - 9.0, 5.5), (IX + 9.5, 5.2), (IX + 15.5, 5.6)]
BARREL_SPOT = (IX + 1.5, 4.5, LAND_Z)       # the barrel Erik climbs on (top at LAND_Z + BARREL_H)
BARREL_H = 0.95
ERIK_HOUSE = (IX - 6.0, 19.0, LAND_Z)
THING = (IX + 34.0, 12.0, LAND_Z)           # the law rock (top at LAND_Z + 1.3)
THING_H = 1.3
PEN = (IX - 34.0, 30.0, LAND_Z)
# ---- America
VX = -700.0
VIN_Y = 110.0                               # the forest coast (beach front)

LONG = (15.0, 4.0, 1.2)                     # longship: length, width, deck height (the four big ships)
LO = (11.0, 3.2, 0.9)                       # cheap far ship of the fleet

MOODS = {
    # bright arctic day: deep blue zenith, pale icy horizon, cool blue shadows, sun from the south-east
    "day": dict(ground="#2E6A94", horizon="#D2EAF6", zenith="#2A72D6", strength=1.05, sun=3.2, sun_col="#FFF3E0",
                sun_rot=(36, 30), fill=0.85, fill_col="#9CBEFF", haze=(170.0, 1300.0, 0.24, "#D4E8F4"),
                clouds=("#FFFFFF", 0.45)),
    # Iceland: a touch warmer, green land
    "iceland": dict(ground="#2E6A94", horizon="#DAEEF4", zenith="#3478D8", strength=1.05, sun=3.2,
                    sun_col="#FFF0D8", sun_rot=(40, 28), fill=0.8, fill_col="#A4C4FF",
                    haze=(160.0, 1100.0, 0.22, "#DCEAF0"), clouds=("#FFFFFF", 0.45)),
    # bright sea fog (the fleet): pale and luminous, never grey-dark; far things vanish
    "fog": dict(ground="#6A8AA6", horizon="#E2EAF0", zenith="#9CB8D6", strength=1.15, sun=2.4, sun_col="#FFF6E8",
                sun_rot=(40, 30), fill=1.0, fill_col="#C4D6F2", haze=(18.0, 160.0, 0.82, "#E0E8EE"),
                clouds=("#F4F6F8", 0.6)),
    # the forest coast far in the west: warm golden afternoon light from the south-east
    "vin": dict(ground="#2E6A94", horizon="#FFE2B8", zenith="#3A78D2", strength=1.05, sun=3.3, sun_col="#FFDCA8",
                sun_rot=(24, 30), fill=0.75, fill_col="#A8B8FF", haze=(150.0, 1100.0, 0.24, "#F2DCC0"),
                clouds=("#FFF0DC", 0.5)),
}

WOOD = "#8A6038"
WOOD_D = "#5E3E22"
OAK = "#6E4A2C"                             # ship timber (tarred oak)
ROCK = ["#7E7A74", "#8E8A82", "#6E6C68", "#9A948A"]
ICE = ["#EAF4FA", "#DCEEF8", "#F2F8FC"]
ICE_B = "#8EC8EC"
GRASS = ["#5AA844", "#6AB850", "#4E9A3C"]
WOOLS = ["#B8322E", "#2E5E92", "#E8B840", "#3E7A4A", "#E8DCC0"]


def mood(name="day"):
    """Sets the sky, sun and haze (kit.mood)."""
    K.mood(MOODS, name)


def wood(col=WOOD, rough=0.85, pscale=0.5):
    return mat(col, rough=rough, noise=0.12, pattern="planks", pscale=pscale)


def strakes(col=OAK, rough=0.6):
    """Clinker hull planking (horizontal strakes)."""
    return mat(col, rough=rough, noise=0.1, pattern="siding", pscale=0.8)


def ice_m(k=0):
    return mat(ICE[k % len(ICE)], rough=0.3, noise=0.08, spec=0.55)


# =============================================================================== small props
def rock(name, loc, s, coll, seed=0, col=None, parent=None, flat=1.0):
    """A rounded bumpy rock (flattened block)."""
    r = random.Random(seed)
    b = box(name, (s * r.uniform(0.9, 1.4), s * r.uniform(0.8, 1.2), s * r.uniform(0.5, 0.8) * flat), loc,
            mat(col or r.choice(ROCK), rough=0.9, noise=0.12), parent, rot=(0, 0, r.uniform(0, 3.1)),
            bevel=s * 0.22 * min(1.0, flat), coll=coll)
    bumpy(b, s * 0.06, 0.5)
    return b


def barrel(name, loc, coll, s=1.0, parent=None):
    root = empty(name, loc, parent, coll)
    cylinder(f"{name}_b", 0.3 * s, 0.9 * s, (0, 0, 0.45 * s), wood("#8A6038", pscale=0.3), root, verts=14, coll=coll)
    for k, z in enumerate((0.15, 0.75)):
        cylinder(f"{name}_h{k}", 0.31 * s, 0.06 * s, (0, 0, z * s), mat("#3A3430", metal=0.3, rough=0.6), root,
                 verts=14, coll=coll)
    return root


def crate(name, loc, rot_z, coll, s=1.0, parent=None):
    root = PR.root_of(name, loc, rot_z, parent, coll)
    box(f"{name}_b", (0.7 * s, 0.55 * s, 0.5 * s), (0, 0, 0.25 * s), wood("#A07A4E", pscale=0.35), root, bevel=0.03,
        coll=coll)
    return root


def sack(name, loc, coll, s=1.0, rot_z=0.0, parent=None, col="#C8B48A"):
    b = box(name, (0.5 * s, 0.38 * s, 0.42 * s), (loc[0], loc[1], loc[2] + 0.2 * s), mat(col, rough=0.95, noise=0.1),
            parent, rot=(0, 0, rot_z), bevel=0.12 * s, coll=coll)
    bumpy(b, 0.02 * s, 0.2)
    return b


def bundle(name, loc, coll, s=1.0, rot_z=0.0, parent=None, col=None, seed=0):
    """A rolled wool bundle tied with a cord (cargo, the settlers' belongings)."""
    r = random.Random(seed)
    root = PR.root_of(name, loc, rot_z, parent, coll)
    cylinder(f"{name}_r", 0.2 * s, 0.75 * s, (0, 0, 0.2 * s), mat(col or r.choice(WOOLS), rough=0.95, noise=0.1),
             root, rot=(0, D(90), 0), verts=12, coll=coll)
    for k in (-1, 1):
        cylinder(f"{name}_c{k}", 0.205 * s, 0.04 * s, (k * 0.2 * s, 0, 0.2 * s), mat("#5A4A32"), root,
                 rot=(0, D(90), 0), verts=12, coll=coll)
    return root


def prism(name, w, d, h, loc, m, parent=None, coll=None):
    """Gable prism: ridge along X, base w x d at loc (centre of the base), height h."""
    vs = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0),
          (-w / 2, 0, h), (w / 2, 0, h)]
    fs = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if parent:
        ob.parent = parent
    ob.location = loc
    me.materials.append(m)
    return ob


def tuft(name, loc, coll, h=0.3, seed=0, col=None, parent=None):
    """A grass tuft (three thin blades)."""
    r = random.Random(seed)
    root = empty(name, loc, parent, coll)
    m = mat(col or r.choice(GRASS), rough=0.8)
    for k in range(3):
        cone(f"{name}_{k}", 0.05, h * r.uniform(0.7, 1.2), (r.uniform(-0.06, 0.06), r.uniform(-0.06, 0.06), h * 0.45),
             m, root, rot=(r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), 0), verts=3, coll=coll)
    return root


def flower(name, loc, coll, col="#FFFFFF", parent=None):
    """Arctic flower: a stem and a little ball of petals."""
    root = empty(name, loc, parent, coll)
    box(f"{name}_s", (0.02, 0.02, 0.22), (0, 0, 0.11), mat("#3E9A34"), root, bevel=0, coll=coll)
    sphere(f"{name}_h", 0.06, (0, 0, 0.24), mat(col, rough=0.6), root, segs=8, coll=coll)
    return root


def birch(name, loc, coll, s=1.0, seed=0):
    """Small Icelandic birch: white trunk with dark marks, two light green crowns."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    box(f"{name}_t", (0.22 * s, 0.22 * s, 2.4 * s), (0, 0, 1.2 * s), mat("#E8E4DC", rough=0.8, noise=0.2), root,
        bevel=0.03, coll=coll)
    for k in range(2):
        sp = sphere(f"{name}_c{k}", (1.1 - 0.25 * k) * s, (r.uniform(-0.3, 0.3) * s, r.uniform(-0.3, 0.3) * s,
                                                         (2.4 + 0.9 * k) * s),
                    mat(r.choice(["#7AB04A", "#8CC05A", "#6AA040"]), rough=0.85, noise=0.2), root, segs=12, coll=coll)
        sp.scale = (1, 1, 0.85)
    return root


def campfire(name, loc, coll):
    """Stone ring, crossed logs, flames (emissive), a tripod with a cauldron."""
    root = empty(name, loc, coll=coll)
    for k in range(9):
        a = k * 2 * math.pi / 9
        rock(f"{name}_st{k}", (math.cos(a) * 0.72, math.sin(a) * 0.72, 0.08), 0.3, coll, seed=300 + k,
             col="#6E6A64", parent=root)
    cylinder(f"{name}_ash", 0.6, 0.04, (0, 0, 0.02), mat("#3A3430", rough=1.0), root, verts=14, coll=coll)
    for k in range(3):
        cylinder(f"{name}_log{k}", 0.09, 1.1, (0, 0, 0.14), mat("#5A3A22", rough=0.9), root,
                 rot=(0, D(80), D(60 * k)), verts=8, coll=coll)
    fl = [mat("#FF8A2A", emit="#FF7A1A", emit_strength=5.0), mat("#FFD860", emit="#FFD040", emit_strength=7.0)]
    for k in range(5):
        a = k * 1.26
        cone(f"{name}_flame{k}", 0.2 - (k % 2) * 0.05, 0.55 + (k % 3) * 0.18,
             (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.42), fl[k % 2], root, verts=6, coll=coll)
    iron = mat("#2A2A30", metal=0.6, rough=0.5)
    for k in range(3):
        a = k * 2 * math.pi / 3
        box(f"{name}_tri{k}", (0.05, 0.05, 1.9), (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.85), iron, root,
            rot=(D(-14) * math.sin(a), D(14) * math.cos(a), 0), bevel=0, coll=coll)
    sphere(f"{name}_pot", 0.26, (0, 0, 1.05), mat("#3A3430", metal=0.4, rough=0.5), root, segs=12, coll=coll)
    return root


def tent(name, loc, rot_z, coll):
    """Viking A-frame tent: striped wool cloth over crossed boards carved at the ends (door to the front)."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    cl = prism(f"{name}_cloth", 3.2, 2.6, 2.2, (0, 0, 0), mat("#D8C8A4", rough=0.95, noise=0.12), root, coll)
    cl.rotation_euler = (0, 0, D(90))                                 # ridge along Y (door end at -Y)
    for sy in (-1, 1):
        for sx in (-1, 1):
            box(f"{name}_board{sy}{sx}", (0.1, 0.12, 3.0), (sx * 0.45, sy * 1.35, 1.3), wood(WOOD_D), root,
                rot=(0, D(-32 * sx), 0), bevel=0.02, coll=coll)
            sphere(f"{name}_head{sy}{sx}", 0.13, (-0.36 * sx, sy * 1.35, 2.62), mat("#5E3E22"), root, segs=8,
                   coll=coll)
    box(f"{name}_door", (0.9, 0.04, 1.2), (0, -1.6, 0.6), mat("#3A2A1E", rough=0.95), root, bevel=0, coll=coll)
    return root


def fish_rack(name, loc, rot_z, coll, n=6, seed=0):
    """Drying rack: two A-frames, a pole, split fish hanging in pairs."""
    r = random.Random(seed)
    root = PR.root_of(name, loc, rot_z, coll=coll)
    wm = mat("#7A5A3A", rough=0.85)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_leg{sx}{sy}", (0.08, 0.08, 2.0), (sx * 1.5, sy * 0.3, 0.95), wm, root,
                rot=(D(16 * sy), 0, 0), bevel=0, coll=coll)
    cylinder(f"{name}_pole", 0.05, 3.3, (0, 0, 1.9), wm, root, rot=(0, D(90), 0), verts=8, coll=coll)
    fm = [mat("#C8BCA2", rough=0.6), mat("#B8A88A", rough=0.6), mat("#D8CCB0", rough=0.6)]
    for k in range(n):
        x = -1.3 + k * 2.6 / max(1, n - 1)
        for sy in (-1, 1):
            box(f"{name}_fish{k}{sy}", (0.16, 0.04, 0.6), (x, sy * 0.06, 1.55), r.choice(fm), root,
                rot=(D(8 * sy), 0, 0), bevel=0.02, coll=coll)
    return root


def woodpile(name, loc, rot_z, coll, n=9, seed=0):
    r = random.Random(seed)
    root = PR.root_of(name, loc, rot_z, coll=coll)
    k = 0
    for row in range(3):
        for j in range(4 - row):
            cylinder(f"{name}_l{k}", 0.13, 1.4, ((j - (3 - row) / 2) * 0.27, 0, 0.13 + row * 0.23),
                     mat(r.choice(["#8A6A48", "#7A5A3A", "#9A7A52"]), rough=0.9), root, rot=(D(90), 0, 0), verts=8,
                     coll=coll)
            k += 1
    return root


# =============================================================================== ships
def _hull(name, bob, L, W, deck, coll, col=OAK, rail_col="#4A3220"):
    """Longship hull along Y (bow at -Y): main block, three rising tiers at each end (the sheer), deck planks,
    a low rail with a capping, and the tall stem and stern posts curling at the top (a plain scroll, no head)."""
    hm = strakes(col)
    main = L * 0.6
    box(f"{name}_hull", (W, main, deck + 0.35), (0, 0, (deck - 0.03 - 0.35) / 2), hm, bob, bevel=0.22, coll=coll)
    seg = (L - main) / 2 / 3
    for end, sgn in (("bow", -1), ("stern", 1)):
        for k in range(3):
            w = W * (0.82 - k * 0.24)
            y = sgn * (main / 2 + seg * (k + 0.5))
            top = deck + 0.25 * (k + 1)
            bot = -0.3 + 0.24 * (k + 1)
            box(f"{name}_{end}{k}", (w, seg + 0.2, top - bot), (0, y, (top + bot) / 2), hm, bob,
                bevel=min(0.18, w * 0.2), coll=coll)
        y0 = sgn * (L / 2 - 0.25)
        for k in range(6):                                            # the post rising and curling inwards
            a = D(-sgn * (8 + 26 * max(0, k - 2)))
            box(f"{name}_{end}post{k}", (0.24, 0.26, 0.48),
                (0, y0 - sgn * (0.05 * max(0, k - 2) ** 2), deck + 0.75 + k * 0.42 - 0.04 * max(0, k - 3) ** 2),
                hm, bob, rot=(a, 0, 0), bevel=0.05, coll=coll)
    box(f"{name}_deck", (W - 0.3, main - 0.2, 0.06), (0, 0, deck - 0.03),
        mat("#B08A5E", rough=0.8, noise=0.1, pattern="planks", pscale=0.45), bob, bevel=0, coll=coll)
    rm = mat(rail_col, rough=0.6)
    for sx in (-1, 1):
        box(f"{name}_bulw{sx}", (0.1, main, 0.36), (sx * (W / 2 - 0.06), 0, deck + 0.18), hm, bob, bevel=0.02,
            coll=coll)
        box(f"{name}_cap{sx}", (0.16, main + 0.1, 0.06), (sx * (W / 2 - 0.06), 0, deck + 0.38), rm, bob, bevel=0.02,
            coll=coll)
    return main


def _mast(name, bob, h, deck, coll, sail_png, sail_w=5.6, sail_h=5.0, sail_col="#E8DCC0"):
    """Mast, yard and the square striped sail. The sail hangs from the yard: pivot "<name>_sail" at the yard
    (scale z 0.15 = furled, 1 = set; raise_sail() animates it)."""
    mm = mat("#7A5A3A", rough=0.7)
    cylinder(f"{name}_mast", 0.14, h, (0, 0, deck + h / 2), mm, bob, verts=10, coll=coll)
    top = deck + h - 0.5
    cylinder(f"{name}_yard", 0.09, sail_w + 0.8, (0, -0.18, top), mat("#6A4A2A", rough=0.7), bob, rot=(0, D(90), 0),
             verts=8, coll=coll)
    sp = empty(f"{name}_sail", (0, -0.28, top - 0.08), bob, coll)
    box(f"{name}_sailb", (sail_w, 0.04, sail_h), (0, 0, -sail_h / 2), mat(sail_col, rough=0.9), sp, bevel=0,
        coll=coll)
    decal(f"{name}_sailf", sail_png, (sail_w, sail_h), (0, -0.03, -sail_h / 2), sp, coll=coll, rough=0.9)
    decal(f"{name}_sailk", sail_png, (sail_w, sail_h), (0, 0.03, -sail_h / 2), sp, rot=(0, 0, D(180)), coll=coll,
          rough=0.9)
    rope = mat("#5A4A32", rough=0.9)
    PR.tube(f"{name}_stay0", (0, 0, deck + h), (0, -7.0, deck + 2.6), 0.025, rope, bob, coll, verts=5)
    PR.tube(f"{name}_stay1", (0, 0, deck + h), (0, 7.0, deck + 2.6), 0.025, rope, bob, coll, verts=5)
    return sp


def _oars(name, bob, n, W, deck, y0, y1, coll, length=4.4):
    """n oars per side (pivots "<name>_oar{L|R}{k}") resting at an angle into the water; row() animates them."""
    m = mat("#9A7A50", rough=0.7)
    for side, sx in (("L", 1), ("R", -1)):
        for k in range(n):
            y = y0 + (y1 - y0) * k / max(1, n - 1)
            pv = empty(f"{name}_oar{side}{k}", (sx * (W / 2 + 0.05), y, deck + 0.2), bob, coll)
            pv.rotation_euler = (0, D(-72 * sx), 0)
            box(f"{name}_oars{side}{k}", (0.07, 0.07, length), (0, 0, -length / 2 + 0.3), m, pv, bevel=0, coll=coll)
            box(f"{name}_oarb{side}{k}", (0.05, 0.28, 0.6), (0, 0, -length + 0.4), m, pv, bevel=0.01, coll=coll)


def longship(name, loc, rot_z, coll, sail="rw", shields=0, cargo=True, oars=4, seed=0):
    """A Viking ship (knarr): tarred clinker hull, curling stem and stern posts, round painted shields along the
    rail, the striped square sail, a steering oar on the starboard side (local -X, at the stern), oars, cargo
    (barrels, bundles, sacks, a covered pile). Bow at local -Y. Pivots: <name>_bob (rocking), <name>_sail.
    Deck at LONG[2]."""
    r = random.Random(seed)
    L, W, deck = LONG
    root = PR.root_of(name, loc, rot_z, coll=coll)
    root["ship_L"], root["ship_W"] = L, W
    bob = empty(f"{name}_bob", (0, 0, 0), root, coll)
    main = _hull(name, bob, L, W, deck, coll)
    _mast(name, bob, 9.5, deck, coll, f"{P}sail_{sail}.png")
    for sx in (-1, 1):                                                # shields on the rail (outside)
        for k in range(shields):
            y = -main / 2 + 0.6 + k * (main - 1.2) / max(1, shields - 1)
            decal(f"{name}_shd{sx}_{k}", f"{P}shield{(k + seed + (sx > 0)) % 4}.png", (0.78, 0.78),
                  (sx * (W / 2 + 0.07), y, deck + 0.2), bob, rot=(0, 0, D(90 if sx > 0 else -90)), coll=coll,
                  rough=0.5)
    so = empty(f"{name}_steer", (-(W / 2 + 0.15), L / 2 - 2.2, deck + 0.5), bob, coll)
    so.rotation_euler = (D(-20), D(10), 0)
    box(f"{name}_steers", (0.12, 0.12, 3.2), (0, 0, -1.0), mat("#6A4A2A"), so, bevel=0, coll=coll)
    box(f"{name}_steerb", (0.07, 0.55, 1.2), (0, 0, -2.4), mat("#6A4A2A"), so, bevel=0.01, coll=coll)
    box(f"{name}_tiller", (0.06, 0.9, 0.06), (0.4, 0.2, 0.55), mat("#6A4A2A"), so, rot=(0, 0, D(-60)), bevel=0,
        coll=coll)
    if oars:
        _oars(name, bob, oars, W, deck, -main / 2 + 0.8, -main / 2 + 0.8 + (oars - 1) * 1.1, coll)
    if cargo:                                                         # cargo amidships, behind the mast
        for k, (x, y) in enumerate(((1.05, 1.4), (-1.05, 1.6), (1.1, 2.3))):
            barrel(f"{name}_barrel{k}", (x, y, deck), coll, s=0.75, parent=bob)
        for k, (x, y) in enumerate(((-1.0, 2.6), (0.2, 3.0))):
            bundle(f"{name}_bundle{k}", (x, y, deck), coll, s=0.9, rot_z=D(90 + 20 * k), parent=bob, seed=seed + k)
        for k, (x, y) in enumerate(((1.15, 3.2), (-1.15, 3.5))):
            sack(f"{name}_sack{k}", (x, y, deck), coll, s=0.85, rot_z=r.uniform(-0.5, 0.5), parent=bob)
        b = box(f"{name}_cover", (2.2, 1.6, 0.7), (0, 4.4, deck + 0.35), mat("#B8A880", rough=0.95, noise=0.12), bob,
                bevel=0.25, coll=coll)
        bumpy(b, 0.04, 0.3)
    return root


def ship_lo(name, loc, rot_z, coll=None, sail="rw", seed=0):
    """Cheap ship for the fleet (9 objects): hull + two ends, both posts, mast, sail with its stripes."""
    L, W, deck = LO
    root = PR.root_of(name, loc, rot_z, coll=coll)
    bob = empty(f"{name}_bob", (0, 0, 0), root, coll)
    hm = mat(OAK, rough=0.6, noise=0.08)
    box(f"{name}_hull", (W, L * 0.66, deck + 0.3), (0, 0, (deck - 0.3) / 2), hm, bob, bevel=0.2, coll=coll)
    for sgn in (-1, 1):
        box(f"{name}_end{sgn}", (W * 0.55, L * 0.2, deck + 0.6), (0, sgn * L * 0.38, deck / 2), hm, bob, bevel=0.2,
            coll=coll)
        box(f"{name}_post{sgn}", (0.22, 0.3, 1.6), (0, sgn * (L / 2 - 0.2), deck + 0.9), hm, bob,
            rot=(D(-14 * sgn), 0, 0), bevel=0.05, coll=coll)
    cylinder(f"{name}_mast", 0.12, 7.5, (0, 0, deck + 3.75), mat("#7A5A3A"), bob, verts=8, coll=coll)
    sp = empty(f"{name}_sail", (0, -0.25, deck + 7.0), bob, coll)
    decal(f"{name}_sailf", f"{P}sail_{sail}.png", (4.6, 4.0), (0, 0, -2.0), sp, coll=coll, rough=0.9)
    decal(f"{name}_sailk", f"{P}sail_{sail}.png", (4.6, 4.0), (0, 0.03, -2.0), sp, rot=(0, 0, D(180)), coll=coll,
          rough=0.9)
    return root


def ship_parts(name):
    """(root, bob pivot) of a ship."""
    return bpy.data.objects.get(name), bpy.data.objects.get(f"{name}_bob")


def deck_z(y, deck=None):
    """Height of the floor at local y of a longship: the deck amidships, the raised tiers at bow and stern."""
    L = LONG[0]
    main = L * 0.6
    d = deck if deck is not None else LONG[2]
    if abs(y) <= main / 2 - 0.25:
        return d
    k = min(2, int(max(0.0, abs(y) - main / 2) / ((L - main) / 6)))
    return d + 0.25 * (k + 1)


def on_deck(ch, ship, x, y, rot_z=0.0, deck=None):
    """Puts a character on a ship's deck: parented to its bob pivot, at local (x, y), facing rot_z (relative to
    the ship; 0 = towards the bow). At the bow and the stern it stands on the raised tiers."""
    _root, bv = ship_parts(ship)
    ch.root.parent = bv
    ch.root.location = (x, y, deck_z(y, deck) + 0.02)
    ch.root.rotation_euler = (0, 0, rot_z)
    return ch


def bob(ship, f0, f1, amp=1.0, seed=1, period=34):
    """Gentle rocking of a ship: roll, pitch and heave of its bob pivot (keeps going past the cut)."""
    r = random.Random(seed)
    _root, pv = ship_parts(ship)
    if pv is None:
        return
    f, k = f0, 0
    while f <= f1 + 40:
        s = 1 if k % 2 else -1
        key(pv, f, loc=(0, 0, s * 0.05 * amp), rot=(D(s * 0.9 * amp + r.uniform(-0.3, 0.3)), D(-s * 1.4 * amp), 0))
        k += 1
        f += period // 2 + r.randint(-3, 3)
    smooth(pv)


def voyage(ship, f0, f1, p0, p1, rot_z=None):
    """Moves a ship from p0 to p1 (3-tuples, constant speed), facing its direction of travel (bow first) unless
    rot_z is given."""
    root, _pv = ship_parts(ship)
    if root is None:
        return
    p0, p1 = tuple(p0), tuple(p1)
    rz = rot_z if rot_z is not None else math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
    key(root, f0, loc=p0, rot=(0, 0, rz))
    key(root, f1, loc=p1, rot=(0, 0, rz))
    linear(root)


def place_ship(ship, loc, rot_z):
    """Puts a ship somewhere else for this shot (static)."""
    root, _pv = ship_parts(ship)
    if root is not None:
        root.location = tuple(loc)
        root.rotation_euler = (0, 0, rot_z)


def raise_sail(ship, f0, f1, up=True):
    """Hoists (up=True) or lowers the sail between f0 and f1 (scale of the sail pivot under the yard)."""
    sp = bpy.data.objects.get(f"{ship}_sail")
    if sp is None:
        return
    a, b = (0.15, 1.0) if up else (1.0, 0.15)
    key(sp, f0, scale=(1.0, 1.0, a))
    key(sp, f1, scale=(1.0, 1.0, b))
    smooth(sp)


def billow(ship, f0, f1, amp=4.0, period=24):
    """The sail fills and slackens in the wind (small swing of its pivot)."""
    sp = bpy.data.objects.get(f"{ship}_sail")
    if sp is None:
        return
    f, k = f0, 0
    while f <= f1 + 30:
        key(sp, f, rot=(D(-amp if k % 2 else -amp * 0.3), 0, 0))
        k += 1
        f += period // 2
    smooth(sp)


def row(ship, f0, f1, n=4, period=18, sides=("L", "R")):
    """Rowing: every oar sweeps fore and aft."""
    for side in sides:
        sx = 1 if side == "L" else -1
        for k in range(n):
            pv = bpy.data.objects.get(f"{ship}_oar{side}{k}")
            if pv is None:
                continue
            f, j = f0, 0
            while f <= f1 + 40:
                key(pv, f, rot=(0, D(-72 * sx), D((-24 if j % 2 == 0 else 22) * sx)))
                j += 1
                f += period // 2
            smooth(pv)


def wake(name, ship, coll=None, L=None, W=None):
    """White foam at the bow and along the sides of a moving ship (parented to its root, not its bob)."""
    root, _pv = ship_parts(ship)
    L = L or LONG[0]
    W = W or LONG[1]
    foam = mat("#F2F8FA", rough=0.6)
    out = []
    for k, (x, y, sx, sy) in enumerate(((0, -L / 2 - 0.3, 1.4, 0.9), (W / 2 + 0.3, -L / 4, 0.5, L * 0.3),
                                        (-W / 2 - 0.3, -L / 4, 0.5, L * 0.3), (W / 2 + 0.6, L / 4, 0.4, L * 0.35),
                                        (-W / 2 - 0.6, L / 4, 0.4, L * 0.35), (0, L / 2 + 1.5, W * 0.5, 2.5))):
        sp = sphere(f"{name}{k}", 1.0, (x, y, 0.03), foam, root, segs=12, coll=coll)
        sp.scale = (sx, sy, 0.05)
        out.append(sp)
    return out


def iceberg(name, loc, s, coll, seed=0, floe=False):
    """An iceberg: 2-4 bevelled ice blocks, bumpy, a blue band at the waterline (floe=True: one flat slab)."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    if floe:
        b = box(f"{name}_b", (s * r.uniform(1.2, 1.8), s * r.uniform(0.9, 1.3), 0.35 * s), (0, 0, 0.08 * s),
                ice_m(seed), root, rot=(0, 0, r.uniform(0, 3)), bevel=0.12 * s, coll=coll)
        bumpy(b, 0.03 * s, 0.4)
        return root
    for k in range(r.randint(2, 4)):
        h = s * r.uniform(0.8, 2.2) * (1.0 if k == 0 else 0.6)
        b = box(f"{name}_b{k}", (s * r.uniform(0.9, 1.5), s * r.uniform(0.8, 1.3), h),
                (r.uniform(-0.5, 0.5) * s, r.uniform(-0.4, 0.4) * s, h / 2 - 0.15 * s), ice_m(seed + k), root,
                rot=(r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), r.uniform(0, 3)), bevel=0.25 * s, coll=coll)
        bumpy(b, 0.06 * s, 0.4)
    ring = cylinder(f"{name}_w", s * 1.1, 0.04, (0, 0, 0.01), mat(ICE_B, rough=0.3, alpha=0.75), root, verts=12,
                    coll=coll)
    ring.scale = (1.2, 1.0, 1.0)
    return root


# =============================================================================== the sea (shared)
def sea(coll):
    """A huge blue base and painted wave tiles around the three places (and along the sailing route)."""
    box(f"{P}seabase", (6000.0, 6000.0, 2.0), (0, 0, -1.04), mat("#22709E", rough=0.25, spec=0.6), None, bevel=0,
        coll=coll)
    T = 30.0
    for cx, cy, ni, nj in ((0.0, -75.0, 5, 4), (IX, -60.0, 4, 3), (VX, 60.0, 4, 3), (350.0, -70.0, 2, 2)):
        for i in range(-ni, ni + 1):
            for j in range(-nj, nj + 1):
                decal(f"{P}sea{int(cx)}_{i}_{j}", f"{P}sea.png", (T + 0.2, T + 0.2),
                      (cx + i * T, cy + j * T, 0.003 + 0.0007 * ((i * 3 + j) % 5)),
                      rot=(D(-90), 0, D(180 * ((i + j) % 2))), coll=coll, rough=0.2)


def surf(prefix, x0, x1, y, coll, seed=1):
    """A line of white surf along a beach front."""
    r = random.Random(seed)
    foam = mat("#F2F8FA", rough=0.6)
    x, k = x0, 0
    while x < x1:
        sp = sphere(f"{prefix}{k}", r.uniform(0.5, 0.9), (x, y - 0.3 + r.uniform(-0.15, 0.15), 0.02), foam, None,
                    segs=8, coll=coll)
        sp.scale = (2.2, 0.6, 0.06)
        x += r.uniform(1.8, 2.8)
        k += 1


def clouds_at(coll, center, seed):
    K.clouds(coll, center=center, seed=seed, n=16, rmin=280, rmax=620, zmin=80, zmax=160)


# =============================================================================== GREENLAND
def g_land(coll):
    """The coast: land block, pebble beach, the meadow decals, snow patches, rocks, grass and flowers."""
    box(f"{P}gland", (300.0, 140.0, LAND_Z + 1.0), (20.0, SHORE_Y + 70.0, (LAND_Z - 1.0) / 2),
        mat("#7E7468", rough=0.95, noise=0.14), None, bevel=0.3, coll=coll)
    for i in range(-3, 6):                                            # pebble beach along the front
        decal(f"{P}gbeach{i}", f"{P}beach.png", (10.2, 6.2), (i * 10.0, SHORE_Y + 3.0, LAND_Z + 0.006 + 0.0004 * (i % 3)),
              rot=(D(-90), 0, D(180 * (i % 2))), coll=coll, rough=0.9)
    decal(f"{P}gshallow", f"{P}shallow.png", (70.0, 22.0), (8.0, SHORE_Y - 10.0, 0.012), rot=(D(-90), 0, 0),
          coll=coll, rough=0.2)
    mx, my, _ = MEADOW
    for k, (dx, dy, rz) in enumerate(((0.0, 0.0, 0), (9.0, 3.0, 180), (-6.0, 3.0, 0), (4.0, 9.0, 180),
                                      (14.0, 8.0, 0))):
        decal(f"{P}gmeadow{k}", f"{P}meadow.png", (16.0, 10.0), (mx + dx, my + dy, LAND_Z + 0.01 + 0.0006 * k),
              rot=(D(-90), 0, D(rz)), coll=coll, rough=0.85)
    r = random.Random(11)
    for k in range(14):                                               # snow patches on the land around
        x, y = r.uniform(-14, 60), r.uniform(18, 64)
        decal(f"{P}gsnow{k}", f"{P}snow.png", (12.0 * r.uniform(0.8, 1.4), 12.0 * r.uniform(0.6, 1.0)),
              (x, y, LAND_Z + 0.02 + 0.0005 * k), rot=(D(-90), 0, r.uniform(0, 3)), coll=coll, rough=0.6)
    n = 0
    while n < 60:                                                     # grass tufts in the meadow
        x, y = mx + r.uniform(-8, 18), my + r.uniform(-4, 12)
        if math.hypot(x - SIGN[0], y - SIGN[1]) < 2.4 or math.hypot(x - FIRE[0], y - FIRE[1]) < 1.6:
            continue
        if math.hypot(x - ERIK_SIGN[0], y - ERIK_SIGN[1]) < 1.2:
            continue
        tuft(f"{P}gtuft{n}", (x, y, LAND_Z), coll, h=r.uniform(0.25, 0.45), seed=n)
        n += 1
    n = 0
    while n < 40:                                                     # arctic flowers
        x, y = mx + r.uniform(-8, 16), my + r.uniform(-3, 10)
        if math.hypot(x - SIGN[0], y - SIGN[1]) < 2.2 or math.hypot(x - FIRE[0], y - FIRE[1]) < 1.6:
            continue
        flower(f"{P}gflower{n}", (x, y, LAND_Z), coll, col=r.choice(["#FFFFFF", "#F6D84A", "#C87AD8", "#FFFFFF"]))
        n += 1
    for k in range(26):                                               # rocks around (never where the action is)
        x = r.uniform(-14, 40)
        y = r.uniform(SHORE_Y + 0.5, 30)
        if -6.0 < x < 22.0 and y < 24.0:                              # beach, sign, meadow and camp stay clear
            continue
        ix, iy, iw, idp = ICE_PATCH
        if abs(x - ix) < iw / 2 + 1.0 and abs(y - iy) < idp / 2 + 1.0:
            continue
        rock(f"{P}grock{k}", (x, y, LAND_Z + 0.05), r.uniform(0.4, 1.3), coll, seed=k)
    ix, iy, iw, idp = ICE_PATCH
    box(f"{P}icepatch", (iw, idp, 0.12), (ix, iy, LAND_Z + 0.07), mat("#E2EEF6", rough=0.15, spec=0.7), None,
        bevel=0.04, coll=coll)
    rock(f"{P}sealrock", SEAL_SPOT, 2.2, coll, seed=77, col="#6E6C68", flat=0.4)


def g_ridge(coll):
    """Rock ridge with snow behind the camp (backdrop of the camp shots), and rocky hills to the east."""
    r = random.Random(13)
    for k in range(12):
        x = -14.0 + k * 7.0 + r.uniform(-2, 2)
        y = r.uniform(26, 40)
        h = r.uniform(5, 12)
        b = box(f"{P}ridge{k}", (r.uniform(9, 14), r.uniform(9, 14), h), (x, y, LAND_Z + h / 2 - 0.5),
                mat(r.choice(ROCK), rough=0.92, noise=0.14), None, rot=(0, 0, r.uniform(-0.4, 0.4)), bevel=2.0,
                coll=coll)
        bumpy(b, 0.5, 0.15)
        c = box(f"{P}ridgesnow{k}", (r.uniform(5, 9), r.uniform(5, 9), 1.2), (x + r.uniform(-1, 1), y + 1.0,
                                                                              LAND_Z + h - 0.2),
                mat("#EEF4FA", rough=0.6, noise=0.06), None, rot=(0, 0, r.uniform(0, 3)), bevel=0.5, coll=coll)
        bumpy(c, 0.2, 0.3)
    for k in range(8):
        PR.mountain(f"{P}geast{k}", (60.0 + k * 22.0, 20.0 + r.uniform(-30, 60), 0.0), r.uniform(40, 70),
                    r.uniform(22, 50), r.choice(["#7A746C", "#86807A", "#6E6A66"]), coll, seed=k + 20, snow=True)


def g_glacier(coll):
    """The glacier front: blue-white ice cliffs at GLACIER_FACE_Y, ice chunks floating at its foot, the ice
    tongue's top; then the ice sheet: huge white domes behind everything."""
    r = random.Random(17)
    im = box_tex_mat(f"{P}ice.png", f"{P}ice.png", f"{P}ice.png", top="#EEF6FB", rough=0.35)
    x = GLACIER_X[0]
    k = 0
    while x < GLACIER_X[1]:
        w = r.uniform(10, 14)
        h = r.uniform(24, 34)
        d = 80.0
        y0 = GLACIER_FACE_Y + r.uniform(-1.5, 0.5)
        box(f"{P}glac{k}", (w + 0.5, d, h), (x + w / 2, y0 + d / 2, h / 2 - 1.0), im, None,
            rot=(0, 0, r.uniform(-0.05, 0.05)), bevel=0.8, coll=coll)
        if r.random() < 0.6:                                          # seracs standing out of the front
            sw = r.uniform(3, 5)
            box(f"{P}serac{k}", (sw, 4.0, h * r.uniform(0.6, 0.9)), (x + r.uniform(1, w - 1), y0 + 1.0,
                                                                     h * 0.35), im, None,
                rot=(0, 0, r.uniform(-0.2, 0.2)), bevel=0.6, coll=coll)
        x += w
        k += 1
    for j in range(16):                                               # calved ice at the foot
        iceberg(f"{P}gchunk{j}", (r.uniform(GLACIER_X[0] + 5, GLACIER_X[1] - 2), GLACIER_FACE_Y - r.uniform(2, 14),
                                  0.0), r.uniform(0.6, 2.0), coll, seed=200 + j, floe=j % 3 == 0)
    for j in range(10):                                               # the ice sheet behind
        x = -260.0 + j * 60.0 + r.uniform(-15, 15)
        y = r.uniform(150, 420)
        PR.mountain(f"{P}sheet{j}", (x, y, 0.0), r.uniform(120, 200), r.uniform(40, 110),
                    r.choice(["#EAF2F8", "#E2EEF6", "#F0F6FA"]), coll, seed=40 + j)
    for j in range(6):                                                # domes closer, behind the ridge
        PR.mountain(f"{P}dome{j}", (-60.0 + j * 30.0, r.uniform(70, 100), 0.0), r.uniform(40, 60),
                    r.uniform(26, 40), r.choice(["#EAF2F8", "#E4EEF6"]), coll, seed=60 + j)
    for j in range(9):                                                # snowy mountains across the fjord (south)
        x = -300.0 + j * 75.0 + r.uniform(-20, 20)
        PR.mountain(f"{P}south{j}", (x, r.uniform(-420, -280), 0.0), r.uniform(80, 130), r.uniform(50, 110),
                    r.choice(["#8A8A8E", "#9A9AA0", "#7E7E86"]), coll, seed=80 + j, snow=True)


def g_icebergs(coll):
    """Icebergs and floes in the fjord, clear of Erik's ship and the camera paths (x -6..20, y -60..-2)."""
    r = random.Random(19)
    spots = [(-28, -40, 4.0), (36, -55, 5.0), (-12, -95, 6.0), (62, -30, 3.5), (25, -130, 7.0), (-55, -70, 5.0),
             (92, -80, 6.5), (-5, -170, 8.0), (48, -18, 2.4), (-36, -16, 2.0), (70, -140, 5.0), (-90, -120, 7.0),
             (130, -60, 6.0), (10, -220, 9.0)]
    for k, (x, y, s) in enumerate(spots):
        iceberg(f"{P}berg{k}", (x, y, 0.0), s, coll, seed=k)
    for k in range(18):
        x, y = r.uniform(-40, 70), r.uniform(-80, -6)
        if -8 < x < 22 and y > -62:
            continue
        iceberg(f"{P}floe{k}", (x, y, 0.0), r.uniform(1.0, 2.4), coll, seed=100 + k, floe=True)


def sign(coll):
    """The GRÜNLAND sign: two posts, a board of three planks, the painted face (decal gr_sign_face, texture
    gr_sign_full.png; a shot hides it and puts gr_sign_blank / p1 / p2 / p3 instead while Erik paints), a plain
    back. Faces south (-Y): read from the sea side, never mirrored."""
    root = PR.root_of(f"{P}sign", SIGN, 0.0, coll=coll)
    pm = mat("#6A4A2E", rough=0.85, noise=0.12)
    for sx in (-1, 1):
        box(f"{P}sign_post{sx}", (0.2, 0.2, SIGN_Z + SIGN_H / 2 + 0.3), (sx * 1.35, 0.06, (SIGN_Z + SIGN_H / 2 + 0.3) / 2),
            pm, root, bevel=0.03, coll=coll)
        rock(f"{P}sign_stone{sx}", (sx * 1.35, 0.06, 0.08), 0.45, coll, seed=90 + sx, parent=root)
    box(f"{P}sign_board", (SIGN_W, 0.1, SIGN_H), (0, 0, SIGN_Z), wood("#A8743E", pscale=0.35), root, bevel=0.02,
        coll=coll)
    decal(f"{P}sign_face", f"{P}sign_full.png", (SIGN_W, SIGN_H), (0, -0.065, SIGN_Z), root, coll=coll, rough=0.7)
    return root


def camp(coll):
    """Erik's camp: fire, wool tent, wood pile, fish rack, barrels, a chest, a hand cart, sea chest by the fire."""
    campfire(f"{P}fire", FIRE, coll)
    tent(f"{P}tent", TENT, D(-20), coll)
    woodpile(f"{P}woodpile", (FIRE[0] + 3.0, FIRE[1] - 0.5, LAND_Z), D(10), coll)
    fish_rack(f"{P}gfish", (17.0, 11.0, LAND_Z), D(-15), coll, n=5, seed=3)
    for k, (dx, dy) in enumerate(((-2.3, 1.6), (-2.9, 2.3))):
        barrel(f"{P}gbarrel{k}", (FIRE[0] + dx, FIRE[1] + dy, LAND_Z), coll, s=0.85)
    crate(f"{P}gchest", (FIRE[0] + 1.8, FIRE[1] + 1.7, LAND_Z), D(25), coll)
    for k in range(2):                                                # log seats by the fire
        cylinder(f"{P}gseat{k}", 0.24, 1.5, (FIRE[0] + (-1.9 if k else 1.4), FIRE[1] - 1.6 + k * 0.4, LAND_Z + 0.24),
                 mat("#6A4A2E", rough=0.9), None, rot=(0, D(90), D(25 - 50 * k)), verts=10, coll=coll)
    bundle(f"{P}gbundle0", (TENT[0] - 2.0, TENT[1] - 2.0, LAND_Z), coll, rot_z=D(30), seed=4)
    PR.bird_flock(f"{P}gbirds", (-40.0, 30.0, 40.0), coll, n=6, seed=5, speed=(0.2, -0.05), f_end=300)


# =============================================================================== ICELAND
def turf_house(name, loc, rot_z, coll, w=9.0, d=5.6, h=1.9, seed=0, door=True):
    """Icelandic longhouse: thick turf walls (herringbone sods), a grass roof, a timber gable with a door at the
    front (-Y) and a smoke hole."""
    r = random.Random(seed)
    root = PR.root_of(name, loc, rot_z, coll=coll)
    tm = box_tex_mat(f"{P}turf.png", f"{P}turf.png", f"{P}turf.png", top="#5A9A40", rough=0.95)
    box(f"{name}_walls", (w, d, h), (0, 0, h / 2), tm, root, bevel=0.35, coll=coll)
    gm = mat(r.choice(["#6AAA48", "#5E9E40", "#74B04E"]), rough=0.9, noise=0.16)
    prism(f"{name}_roof", w + 0.4, d + 0.7, 2.1, (0, 0, h - 0.1), gm, root, coll)      # ridge along X
    for sx in (-1, 1):                                                # timber gable boards at both ends
        box(f"{name}_gable{sx}", (0.12, 2.4, 1.3), (sx * (w / 2 + 0.05), 0, h + 0.55), wood("#8A6038", pscale=0.3),
            root, bevel=0.02, coll=coll)
    if door:                                                          # door in the long front wall (-Y)
        box(f"{name}_door", (1.0, 0.1, 1.6), (-w * 0.18, -d / 2 - 0.04, 0.8), wood("#5E3E22", pscale=0.25), root,
            bevel=0.02, coll=coll)
        box(f"{name}_lintel", (1.5, 0.16, 0.18), (-w * 0.18, -d / 2 - 0.06, 1.7), wood("#4A3220"), root, bevel=0.02,
            coll=coll)
    box(f"{name}_smoke", (0.6, 0.6, 0.4), (0, d * 0.15, h + 1.9), mat("#4A3A2A", rough=0.9), root, bevel=0.05,
        coll=coll)
    return root


def market_stall(name, loc, rot_z, coll, col="#B8322E", seed=0, goods="fish"):
    """A stall with a striped wool awning, a counter, goods (fish, wool skeins, pots, cheeses)."""
    r = random.Random(seed)
    root = PR.root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_counter", (2.4, 0.8, 0.9), (0, 0, 0.45), wood("#9A6E40"), root, bevel=0.03, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_pole{sx}", (0.08, 0.08, 2.4), (sx * 1.15, -0.4, 1.2), mat(WOOD_D), root, bevel=0, coll=coll)
        box(f"{name}_poleb{sx}", (0.08, 0.08, 2.6), (sx * 1.15, 0.6, 1.3), mat(WOOD_D), root, bevel=0, coll=coll)
    for k in range(5):
        box(f"{name}_aw{k}", (0.5, 1.4, 0.05), (-1.0 + k * 0.5, 0.1, 2.5),
            mat(col if k % 2 else "#EEE6D2", rough=0.9), root, rot=(D(-10), 0, 0), bevel=0, coll=coll)
    if goods == "fish":
        for k in range(6):
            box(f"{name}_fish{k}", (0.12, 0.5, 0.08), (-0.9 + k * 0.36, r.uniform(-0.15, 0.15), 0.95),
                mat(r.choice(["#A8B4BC", "#8A9AA6", "#C8C0A8"]), rough=0.4), root, rot=(0, 0, r.uniform(-0.3, 0.3)),
                bevel=0.03, coll=coll)
    elif goods == "wool":
        for k in range(6):
            cylinder(f"{name}_wool{k}", 0.13, 0.3, (-0.9 + k * 0.36, 0.0, 1.03), mat(WOOLS[(k + seed) % 5],
                                                                                     rough=0.95, noise=0.1),
                     root, rot=(D(90), 0, 0), verts=10, coll=coll)
    else:
        for k in range(4):
            frustum(f"{name}_pot{k}", 0.16, 0.12, 0.28, (-0.8 + k * 0.53, 0, 1.04),
                    mat(r.choice(["#8A6A4A", "#6A5A4A", "#E8D8A8"]), rough=0.6), root, verts=12, coll=coll)
    return root


def i_land(coll):
    """Iceland: green land block, grass and paths, the beach, rocks, birches, hills and snowy mountains."""
    box(f"{P}iland", (300.0, 170.0, LAND_Z + 1.0), (IX, SHORE_Y + 85.0, (LAND_Z - 1.0) / 2),
        mat("#5AA844", rough=0.95, noise=0.16), None, bevel=0.3, coll=coll)
    for i in range(-4, 4):
        for j in range(4):
            decal(f"{P}igrass{i}_{j}", f"{P}grass.png", (12.2, 12.2), (IX + 6.0 + i * 12.0, 8.0 + j * 12.0,
                                                                         LAND_Z + 0.006 + 0.0004 * ((i + j) % 4)),
                  rot=(D(-90), 0, D(90 * ((i + j) % 4))), coll=coll, rough=0.92)
    for i in range(-5, 6):
        decal(f"{P}ibeach{i}", f"{P}beach.png", (10.2, 6.2), (IX + i * 10.0, SHORE_Y + 3.0,
                                                               LAND_Z + 0.012 + 0.0004 * (i % 3)),
              rot=(D(-90), 0, D(180 * (i % 2))), coll=coll, rough=0.9)
    for k, (x, y, L, rz) in enumerate(((IX, 10.0, 12.0, 0), (IX, 22.0, 12.0, 0), (IX - 12.0, 12.0, 24.0, 90),
                                       (IX + 18.0, 12.0, 30.0, 90))):
        decal(f"{P}ipath{k}", f"{P}path.png", (3.0, L), (x, y, LAND_Z + 0.016 + 0.0005 * k), rot=(D(-90), 0, D(rz)),
              coll=coll, rough=0.9)
    decal(f"{P}ishallow", f"{P}shallow.png", (80.0, 22.0), (IX, SHORE_Y - 10.0, 0.012), rot=(D(-90), 0, 0),
          coll=coll, rough=0.2)
    r = random.Random(23)
    for k in range(12):
        x, y = IX + r.uniform(-60, 60), r.uniform(42, 70)
        birch(f"{P}birch{k}", (x, y, LAND_Z), coll, s=r.uniform(0.9, 1.3), seed=k)
    for k, (x, y) in enumerate(((IX - 24, 14), (IX + 26, 24), (IX - 40, 8), (IX + 44, 30))):
        birch(f"{P}birchn{k}", (x, y, LAND_Z), coll, s=r.uniform(0.9, 1.2), seed=50 + k)
    for k in range(18):
        x, y = IX + r.uniform(-60, 60), r.uniform(SHORE_Y + 0.6, 40)
        if abs(x - IX) < 22 and y < 12:                               # keep the market and jetty clear
            continue
        if math.hypot(x - THING[0], y - THING[1]) < 13.0 or math.hypot(x - PEN[0], y - PEN[1]) < 7.0:
            continue
        rock(f"{P}irock{k}", (x, y, LAND_Z + 0.05), r.uniform(0.4, 1.1), coll, seed=k + 40)
    for k in range(9):                                                # green hills, snowy mountains to the north
        PR.mountain(f"{P}ihill{k}", (IX - 200.0 + k * 50.0 + r.uniform(-10, 10), r.uniform(110, 160), 0.0),
                    r.uniform(50, 80), r.uniform(14, 30), r.choice(["#6AA04A", "#5E9442", "#78AA54"]), coll,
                    seed=120 + k)
    for k in range(9):
        PR.mountain(f"{P}imount{k}", (IX - 320.0 + k * 80.0 + r.uniform(-20, 20), r.uniform(260, 380), 0.0),
                    r.uniform(90, 140), r.uniform(60, 120), r.choice(["#7A7E86", "#86888E", "#6E7480"]), coll,
                    seed=140 + k, snow=True)
    for k in range(5):                                                # headlands left and right of the bay
        sx = -1 if k % 2 else 1
        PR.mountain(f"{P}ihead{k}", (IX + sx * r.uniform(110, 170), r.uniform(-40, 10), -1.0), r.uniform(30, 50),
                    r.uniform(12, 26), r.choice(["#6E8A50", "#7A8E5A"]), coll, seed=160 + k)


def i_jetty(coll):
    """The wooden jetty: plank deck on paired posts, a ramp up from the beach, bollards, crates and barrels."""
    y0, y1 = JETTY_Y
    L = y0 - y1
    box(f"{P}jetty_deck", (2.2, L, 0.1), (IX, (y0 + y1) / 2, JETTY_Z - 0.05), wood("#9A7A52", pscale=0.4), None,
        bevel=0.02, coll=coll)
    pm = mat("#6A5240", rough=0.9, noise=0.15)
    y, k = y0 - 0.5, 0
    while y >= y1:
        for sx in (-1, 1):
            box(f"{P}jpost{k}_{sx}", (0.22, 0.22, 2.2), (IX + sx * 1.05, y, JETTY_Z - 0.85), pm, None, bevel=0.03,
                coll=coll)
        y -= 2.6
        k += 1
    for k, yy in enumerate((-12.0, -20.0)):
        cylinder(f"{P}bollard{k}", 0.15, 0.42, (IX + 0.85, yy, JETTY_Z + 0.21), mat("#4A3A2A"), None, verts=10,
                 coll=coll)
        cylinder(f"{P}bollardw{k}", 0.15, 0.42, (IX - 0.85, yy - 2.0, JETTY_Z + 0.21), mat("#4A3A2A"), None,
                 verts=10, coll=coll)
    crate(f"{P}jcrate0", (IX - 0.5, -24.0, JETTY_Z), D(10), coll, s=0.9)
    barrel(f"{P}jbarrel0", (IX + 0.55, -24.6, JETTY_Z), coll, s=0.8)
    sack(f"{P}jsack0", (IX + 0.5, -8.0, JETTY_Z), coll)
    PR.tube(f"{P}moor0", (IX - 0.85, -14.0, JETTY_Z + 0.35), (SHIP_I["gr_ship1"][0] + 1.6, -13.0, 1.5), 0.03,
            mat("#5A4A32"), None, coll, verts=5)
    PR.tube(f"{P}moor1", (IX + 0.85, -20.0, JETTY_Z + 0.35), (SHIP_I["gr_ship2"][0] - 1.6, -19.0, 1.5), 0.03,
            mat("#5A4A32"), None, coll, verts=5)


def i_village(coll):
    """Market stalls, the barrel Erik climbs on, turf houses, the law rock, the sheep pen, fish racks, carts."""
    goods = ["fish", "wool", "pots", "fish"]
    cols = ["#B8322E", "#2E5E92", "#E8B840", "#3E7A4A"]
    for k, (x, y) in enumerate(STALLS):
        market_stall(f"{P}stall{k}", (x, y, LAND_Z), 0.0, coll, col=cols[k], seed=k, goods=goods[k])
    barrel(f"{P}soapbarrel", BARREL_SPOT, coll, s=BARREL_H / 0.9)
    for k, (dx, dy) in enumerate(((-3.0, 1.2), (3.6, 1.5), (-5.5, 0.6), (5.8, 0.4))):
        if k % 2:
            barrel(f"{P}mk{k}", (IX + dx, 4.0 + dy, LAND_Z), coll)
        else:
            crate(f"{P}mk{k}", (IX + dx, 4.0 + dy, LAND_Z), D(20 * k), coll)
    houses = [(ERIK_HOUSE[0], ERIK_HOUSE[1], 0.0), (IX + 8.0, 20.0, D(6)), (IX - 20.0, 22.0, D(-8)),
              (IX + 22.0, 33.0, D(4)), (IX - 8.0, 34.0, D(10)), (IX + 40.0, 26.0, D(-6)), (IX - 36.0, 18.0, D(12))]
    for k, (x, y, rz) in enumerate(houses):
        turf_house(f"{P}house{k}", (x, y, LAND_Z), rz, coll, seed=k, w=9.0 + (k % 3), d=5.6)
    tx, ty, _ = THING                                                 # the law rock + benches of turf around
    b = box(f"{P}lawrock", (3.0, 2.4, THING_H + 0.4), (tx, ty, LAND_Z + (THING_H + 0.4) / 2 - 0.4),
            mat("#7A766E", rough=0.92, noise=0.12), None, bevel=0.4, coll=coll)
    bumpy(b, 0.06, 0.4)
    box(f"{P}lawstep", (1.2, 0.8, 0.6), (tx + 1.0, ty - 1.4, LAND_Z + 0.3), mat("#86827A", rough=0.9), None,
        bevel=0.15, coll=coll)
    for k in range(5):
        a = D(200 + k * 35)
        box(f"{P}thingbench{k}", (2.6, 0.7, 0.45), (tx + math.cos(a) * 7.0, ty + math.sin(a) * 7.0, LAND_Z + 0.22),
            mat("#5E9A40", rough=0.9, noise=0.15), None, rot=(0, 0, a + D(90)), bevel=0.15, coll=coll)
    px, py, _ = PEN                                                   # stone sheep pen
    for k in range(16):
        a = k * 2 * math.pi / 16
        if k in (4,):
            continue
        box(f"{P}pen{k}", (2.3, 0.6, 0.8), (px + math.cos(a) * 5.0, py + math.sin(a) * 5.0, LAND_Z + 0.4),
            mat(ROCK[k % 4], rough=0.9, noise=0.15), None, rot=(0, 0, a + D(90)), bevel=0.2, coll=coll)
    fish_rack(f"{P}ifish0", (IX + 13.0, 0.8, LAND_Z), D(0), coll, seed=1)
    fish_rack(f"{P}ifish1", (IX - 22.0, 2.0, LAND_Z), D(10), coll, seed=2)
    woodpile(f"{P}iwood", (IX - 2.0, 14.5, LAND_Z), D(90), coll)
    for k, (dx, dy) in enumerate(((1.0, 12.0), (-14.0, 15.0), (12.0, 15.5))):
        bundle(f"{P}ibundle{k}", (IX + dx, dy, LAND_Z), coll, rot_z=D(30 * k), seed=k)
    PR.bird_flock(f"{P}ibirds", (IX - 40.0, 40.0, 34.0), coll, n=5, seed=8, speed=(0.25, -0.05), f_end=300)


# =============================================================================== AMERICA
def v_coast(coll):
    """The forested coast: land, beach decals, rocks, a pine forest, green hills behind."""
    box(f"{P}vland", (400.0, 300.0, 1.6), (VX, VIN_Y + 150.0, -0.2), mat("#4E8A3A", rough=0.95, noise=0.16), None,
        bevel=0.4, coll=coll)
    for i in range(-6, 7):
        decal(f"{P}vbeach{i}", f"{P}beach.png", (10.2, 6.2), (VX + i * 10.0, VIN_Y + 3.0, 0.61 + 0.0004 * (i % 3)),
              rot=(D(-90), 0, D(180 * (i % 2))), coll=coll, rough=0.9)
    r = random.Random(29)
    n = 0
    while n < 110:
        x = VX + r.uniform(-120, 120)
        y = VIN_Y + r.uniform(8, 70)
        PR.tree_lo(f"{P}pine{n}", (x, y, 0.6), coll, kind="pine", s=r.uniform(1.0, 1.9),
                   col=r.choice(["#2E7A40", "#26703A", "#3A8A48", "#2A6A3A"]))
        n += 1
    for k in range(10):
        PR.mountain(f"{P}vhill{k}", (VX - 260.0 + k * 55.0, VIN_Y + r.uniform(120, 200), 0.0), r.uniform(60, 90),
                    r.uniform(26, 48), r.choice(["#3E7A40", "#4A8A48", "#356E3A"]), coll, seed=180 + k)
    for k in range(10):
        rock(f"{P}vrock{k}", (VX + r.uniform(-60, 60), VIN_Y + r.uniform(0.5, 5), 0.62), r.uniform(0.6, 1.6), coll,
             seed=k + 70)
    surf(f"{P}vsurf", VX - 70.0, VX + 70.0, VIN_Y, coll, seed=4)


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (build_world.py --world groenland)."""
    sc = bpy.context.scene
    K.sky(sc)
    cs = C.collection(LOC_SEA)
    sea(cs)
    longship(f"{P}knarr", SHIP_G, D(180), cs, sail="rw", shields=7, seed=1)
    for k, (nm, loc) in enumerate(sorted(SHIP_I.items())):      # moored: no oars out
        longship(nm, loc, 0.0 if k < 2 else D(-30), cs, sail=["bw", "yr", "rw"][k], shields=6, seed=k + 2,
                 cargo=k != 2, oars=0)
    ci = C.collection(LOC_ICE)
    g_land(ci)
    g_ridge(ci)
    g_glacier(ci)
    g_icebergs(ci)
    sign(ci)
    camp(ci)
    surf(f"{P}gsurf", -14.0, 40.0, SHORE_Y, ci, seed=2)
    clouds_at(ci, (0.0, 0.0), 7)
    cl = C.collection(LOC_ISL)
    i_land(cl)
    i_jetty(cl)
    i_village(cl)
    surf(f"{P}isurf", IX - 50.0, IX + 50.0, SHORE_Y, cl, seed=3)
    clouds_at(cl, (IX, 0.0), 9)
    cv = C.collection(LOC_VIN)
    v_coast(cv)
    clouds_at(cv, (VX, VIN_Y), 11)
    mood("day")
    K.only(LOC_SEA, LOC_ICE)
    print("GRÖNLAND:", len(bpy.data.objects), "objects")
    return ci
