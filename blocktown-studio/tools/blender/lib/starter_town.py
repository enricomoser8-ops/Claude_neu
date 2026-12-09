"""STARTER TOWN: a generic green American suburb, the world of the test clip (and the reference for the level of
detail expected from every new world).

Layout (x = east, y = north; a building's facade is its local -Y; 1 unit = 1 m):
- MAIN STREET along y (road x in [-4, 4], yellow dashes): curbs, grass strips with trees, lamp posts and hydrants,
  sidewalks (centre x = +-6.55), striped lawns, then the houses with their facade at |x| = 15.5 on lots of 18 m.
- 10 detailed houses (lots j = -2..2 on each side, y = 18 j), all different (colonial with portico, big porch,
  cape cod with dormers, craftsman, ranch with garage): steps, door on a hinge ("<house>_door_hinge"), shuttered
  windows that glow at night, chimney, porch lamp, house number; each with a walkway, a mailbox, a driveway (a car
  parked on some), and a yard (flower beds, gnome, bird bath, swing set, kiddie pool, dog house, bikes...).
- HERO_HOUSE = the house of lot (W, 0) (west side, y = 0): blue porch house, hero spots in HERO_SPOTS.
- Cross street (OAK AVE) at y = CROSS_Y with stop signs, crosswalks, street-name signs; then lighter houses on the
  rest of the main street, the cross street and two parallel streets; the OAKDALE water tower behind the houses.
- Far away: a green plain, farms (red barns, silos), rows of trees, wooded hills and a ring of snowy mountains:
  wherever the camera looks, there is never an empty horizon. Clouds, a flock of birds; moon and stars at night.
- LOC_home: a living room far away (x = 300), to show how interiors are kept out of the town shots.
Moods: mood("day") (bright morning, the default), "golden" (late afternoon), "night" (clear night, windows and
lamps lit), "inside_day" (for LOC_home).

    blender -b --factory-startup -P tools/blender/build_world.py -- --world starter_town --out assets/blender/starter_town.blend
"""
import math
import random

import bpy

from . import core as C
from . import kit as K
from . import props as PR
from .core import box, cone, cylinder, empty, mat, sphere, key
from .rig import frustum, bumpy
from .sets import wpos
from .tex import decal, image_mat

D = math.radians
P = "st_"                                  # prefix of every object and texture of this world
SLAB = 0.45                                # house slab height
STOOP_Z = 0.62                             # top of porches / stoops (where you stand at the front door)
FLOOR = 3.2
FRONT = 15.5                               # facades at |x| = 15.5
LOT = 18.0
WALK_X = 6.55                              # sidewalk centre (top at z = 0.14)
WALK_Z = 0.14
CROSS_Y = -54.0                            # the cross street (Oak Ave)
HERO_LOT = ("W", 0)
HERO_HOUSE = f"{P}hW0"
# useful spots around the hero house (world coordinates): on the sidewalk, on the walkway, on the porch
HERO_SPOTS = {"sidewalk": (-WALK_X, 0.0, WALK_Z), "walkway": (-10.0, 2.0, 0.125), "porch": (-13.8, 1.0, STOOP_Z),
              "hoop": (-8.6, -7.6, 0.14)}             # the hero's driveway, with the basketball hoop

MOODS = {
    # bright spring morning: deep blue sky, round clouds, soft sun from the south-east (facades facing the
    # street get light on both sides because the street runs north-south)
    "day": dict(ground="#5A9A3A", horizon="#8CCBF5", zenith="#1F6FE0", strength=1.05, sun=2.7, sun_col="#FFF0D8",
                sun_rot=(42, 60), fill=0.75, fill_col="#A8C8FF", haze=(260.0, 1400.0, 0.16, "#A8D4F4"),
                clouds=("#FFFFFF", 0.45)),
    # late afternoon: warm low sun, long shadows, pink-orange horizon
    "golden": dict(ground="#6A8A3A", horizon="#FFC890", zenith="#4A7AD0", strength=1.0, sun=3.2, sun_col="#FFC890",
                   sun_rot=(18, -35), fill=0.6, fill_col="#9AB0FF", haze=(200.0, 1200.0, 0.2, "#F8C8A0"),
                   clouds=("#FFE0C8", 0.5)),
    # clear night: deep blue, big moon, warm windows (everything stays readable)
    "night": dict(ground="#0A1428", horizon="#4A72C0", zenith="#0A1C4E", strength=1.3, sun=2.4, sun_col="#B8CCFF",
                  sun_rot=(40, 160), fill=1.0, fill_col="#6A8AE0", haze=(90.0, 620.0, 0.3, "#24386A"),
                  clouds=("#8C9CE0", 0.45), night=True),
    "inside_day": dict(ground="#8A8A8A", horizon="#BFE2FA", zenith="#6FB4F0", strength=0.7, sun=1.2,
                       sun_col="#FFF0D8", sun_rot=(42, 60), fill=0.55, fill_col="#FFE8C8", haze=None,
                       clouds=("#FFFFFF", 0.1)),
}
GLOW = {"day": 0.22, "golden": 0.35, "night": 2.1, "inside_day": 0.6}      # window glow per mood
LAMP = {"day": 0.25, "golden": 0.5, "night": 6.0, "inside_day": 0.8}       # lamp glow per mood

PASTEL = PR.PASTEL
ROOFS = PR.ROOFS
DOORS = ["#2F4858", "#7A2E2E", "#2E6B4F", "#F2C14E", "#3F6FB5", "#E86A5A", "#1E1E24"]
SHUTS = ["#2F4858", "#3E7C59", "#7A2E2E", "#3F6FB5", "#1E1E24", "#F4F1EA"]
FLOWERS = ["#FF5E8A", "#FFD24D", "#FF8A3D", "#B04DFF", "#FFFFFF", "#FF3D5A"]
TRIM = "#E6E2D8"                           # off-white: pure white trim burns out in full sun
CAR_COLS = ["#C8322E", "#2E5AA8", "#E8B23A", "#3A7A5A", "#8A8E98", "#F4F2EC", "#2A2A30", "#7A3A8A"]
# lots of the main street: (side, j) -> (house kind, yard items, wall, roof, door) ; None = picked by seed
LOTS = {
    ("W", -2): ("cape", ["beds", "bath"]), ("W", -1): ("ranch", ["pool", "bike"]), ("W", 0): ("porch", ["hero"]),
    ("W", 1): ("colonial", ["beds", "bushes"]), ("W", 2): ("craftsman", ["swing", "gnome"]),
    ("E", -2): ("porch", ["beds", "dog"]), ("E", -1): ("colonial", ["swing"]), ("E", 0): ("craftsman", ["bath", "gnome"]),
    ("E", 1): ("ranch", ["lemonade", "bike"]), ("E", 2): ("cape", ["bushes", "pool"]),
}
HERO_LOOK = dict(wall="#BFE0F5", roof="#3E5A7A", door="#C0392B")


# =============================================================================== materials and moods
def siding(col):
    return mat(col, rough=0.62, pattern="siding", pscale=0.9, noise=0.04)


def shingle(col):
    return mat(col, rough=0.72, pattern="shingles", pscale=0.6, noise=0.05)


def glow_mat(png, k=1.0):
    """Window material: the image glows by itself, more or less depending on the mood (GLOW)."""
    m = image_mat(png, emit_png=png, emit_strength=1.0, rough=0.25, name=f"{P}glow_{png}_{k}")
    m["k"] = k
    return m


def lamp_mat(col="#FFE0A0", k=1.0):
    """Lamp material: glows more or less depending on the mood (LAMP)."""
    m = mat(col, rough=0.3, emit=col, emit_strength=1.0, name=f"{P}lamp_{col}_{k}")
    m["k"] = k
    return m


def _bsdf(m):
    return m.node_tree.nodes.get("Principled BSDF") if m and m.node_tree else None


def mood(name="day"):
    """Sets the sky, sun and haze (kit.mood) + window and lamp glow; moon and stars only at night."""
    K.mood(MOODS, name)
    g, lp = GLOW.get(name, 1.0), LAMP.get(name, 1.0)
    for m in bpy.data.materials:
        b, s = None, 1.0
        if m.name.startswith(f"{P}glow_"):
            b, s = _bsdf(m), g
        elif m.name.startswith(f"{P}lamp_"):
            b, s = _bsdf(m), lp
        if b is not None and "Emission Strength" in b.inputs:
            b.inputs["Emission Strength"].default_value = s * m.get("k", 1.0)
    for ob in bpy.data.objects:
        if ob.parent is None and ob.name.startswith((f"{P}moon", f"{P}stars")):
            for o in [ob] + list(ob.children_recursive):
                o.hide_render = o.hide_viewport = name != "night"


# =============================================================================== houses
def window(parent, name, x, y, z, w, h, coll, seed=0):
    """Window: glowing drawn glass (st_win0-5), white jambs, lintel and sill."""
    g = empty(name, (x, y, z), parent, coll)
    png = f"{P}win{seed % 6}.png"
    gl = decal(f"{name}_gl", png, (w, h), (0, -0.03, 0), g, coll=coll)
    gl.data.materials[0] = glow_mat(png, 1.0)
    tm = mat(TRIM, rough=0.5)
    box(f"{name}_t", (w + 0.3, 0.16, 0.2), (0, -0.08, h / 2 + 0.1), mat("#D8D0C0", rough=0.7), g, bevel=0.02,
        coll=coll)
    box(f"{name}_s", (w + 0.3, 0.24, 0.1), (0, -0.12, -h / 2 - 0.05), tm, g, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_j{sx}", (0.1, 0.1, h), (sx * (w / 2 + 0.05), -0.05, 0), tm, g, bevel=0.0, coll=coll)
    return g


def _shutters(piv, name, x, fy, z, w, h, col, coll):
    sm = mat(col, rough=0.55, pattern="siding", pscale=0.12)
    for sx in (-1, 1):
        box(f"{name}_sh{sx}", (w * 0.42, 0.06, h + 0.06), (x + sx * (w / 2 + w * 0.24), fy - 0.06, z), sm, piv,
            bevel=0.01, coll=coll)


def house(name, x, y, west, kind, coll, seed=0, wall=None, roof=None, door_col=None, portico=True, number=None):
    """Complete American house seen from the street. Root at the foot of the facade (x, y), facing the street;
    pivot "<name>_piv" at the centre of the footprint (shake it), roof in "<name>_roofg" (lift it). Porch or stoop
    at STOOP_Z in front of the door, steps, door on a hinge ("<name>_door", "<name>_door_hinge": rotate Z to
    open), shuttered windows "<name>_w<floor><k>", chimney, porch lamp, number. kind: colonial | porch | cape |
    craftsman | ranch (ranch: attached garage)."""
    r = random.Random(seed)
    root = empty(name, (x, y, 0.0), coll=coll)
    root.rotation_euler = (0, 0, D(90) if west else D(-90))
    W, Dp = (12.0, 9.0) if kind != "ranch" else (13.0, 8.5)
    piv = empty(f"{name}_piv", (0, Dp / 2, 0), root, coll)
    fy = -Dp / 2
    wall = wall or PASTEL[seed % len(PASTEL)]
    roof = roof or ROOFS[seed % len(ROOFS)]
    door_col = door_col or DOORS[seed % len(DOORS)]
    sh = SHUTS[(seed * 3) % len(SHUTS)]
    wm, rm, tm = siding(wall), shingle(roof), mat(TRIM, rough=0.55)
    floors = {"colonial": 2, "porch": 2, "cape": 1, "craftsman": 1, "ranch": 1}[kind]
    H = floors * FLOOR
    box(f"{name}_slab", (W + 0.4, Dp + 0.4, SLAB), (0, 0, SLAB / 2), mat("#B5AFA4", rough=0.8), piv, bevel=0.03,
        coll=coll)
    box(f"{name}_body", (W, Dp, H), (0, 0, SLAB + H / 2), wm, piv, bevel=0.06, coll=coll)
    for sx in (-1, 1):                                            # corner boards
        box(f"{name}_corner{sx}", (0.22, 0.22, H), (sx * (W / 2 - 0.05), fy + 0.05, SLAB + H / 2), tm, piv,
            bevel=0.02, coll=coll)
    roofg = empty(f"{name}_roofg", (0, 0, 0), piv, coll)
    pitch = {"colonial": 3.0, "porch": 2.8, "cape": 3.6, "craftsman": 2.6, "ranch": 2.2}[kind]
    PR.gable_roof(f"{name}_roof", (W + 1.0, Dp + 1.2), pitch, (0, 0, SLAB + H), rm, roofg, coll)
    if kind in ("cape", "craftsman"):                             # dormers / front gable
        for k, dx in enumerate((-2.6, 2.6) if kind == "cape" else (0.0,)):
            dw = 2.2 if kind == "cape" else 5.0
            box(f"{name}_dorm{k}", (dw, 1.8, 1.5), (dx, fy + 1.2, SLAB + H + 0.9), wm, roofg, bevel=0.04, coll=coll)
            PR.gable_roof(f"{name}_dormr{k}", (dw + 0.5, 2.2), 1.0 if kind == "cape" else 1.6,
                          (dx, fy + 1.2, SLAB + H + 1.65), rm, roofg, coll)
            window(roofg, f"{name}_wd{k}", dx, fy + 0.28, SLAB + H + 0.95, 1.0 if kind == "cape" else 1.6, 1.05,
                   coll, seed=seed + 7 + k)
    cx = r.choice([-3.6, 3.6])
    box(f"{name}_chim", (1.0, 1.0, pitch + 1.6), (cx, 1.2, SLAB + H + (pitch + 1.6) / 2 - 0.4),
        mat(r.choice(["#9A4A32", "#8A8076", "#A8523E"]), rough=0.8, pattern="bricks", pscale=0.5), roofg,
        bevel=0.04, coll=coll)
    # door (centre, right or left), porch or stoop
    dx = {"colonial": 0.0, "porch": 2.0, "cape": 0.0, "craftsman": -1.6, "ranch": -2.8}[kind]
    door = empty(f"{name}_door", (dx, fy - 0.02, STOOP_Z), piv, coll)
    hinge = empty(f"{name}_door_hinge", (-0.55, 0, 0), door, coll)
    box(f"{name}_door_leaf", (1.1, 0.1, 2.25), (0.55, 0, 1.12), mat(door_col, rough=0.35), hinge, bevel=0.03,
        coll=coll)
    for zz in (0.55, 1.45):
        box(f"{name}_door_pan{zz}", (0.75, 0.04, 0.65), (0.55, -0.06, zz), mat(door_col, rough=0.4), hinge,
            bevel=0.02, coll=coll)
    box(f"{name}_door_glass", (0.45, 0.04, 0.35), (0.55, -0.065, 1.95), glow_mat(f"{P}win{seed % 6}.png", 0.8),
        hinge, bevel=0.01, coll=coll)
    sphere(f"{name}_door_knob", 0.06, (0.95, -0.1, 1.1), mat("#E3C06A", metal=0.85, rough=0.25), hinge, segs=8,
           coll=coll)
    box(f"{name}_door_dark", (1.1, 0.05, 2.25), (0, 0.15, 1.12), lamp_mat("#FFD89A", 0.22), door, bevel=0,
        coll=coll)                                                # warm hallway seen when the door opens
    box(f"{name}_door_frame", (1.55, 0.16, 0.2), (0, -0.05, 2.38), tm, door, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_door_jamb{sx}", (0.16, 0.16, 2.4), (sx * 0.66, -0.05, 1.2), tm, door, bevel=0.0, coll=coll)
        box(f"{name}_side{sx}", (0.32, 0.06, 1.9), (sx * 0.95, -0.03, 1.15),
            glow_mat(f"{P}win{(seed + 3) % 6}.png", 0.7), door, bevel=0.01, coll=coll)        # sidelights
    box(f"{name}_plamp", (0.22, 0.22, 0.34), (dx + 1.35, fy - 0.15, STOOP_Z + 2.05), lamp_mat("#FFE0A0", 1.4), piv,
        bevel=0.04, coll=coll)
    if kind in ("porch", "craftsman", "ranch"):                   # deep porch (3 m, you can stand on it)
        pw = W if kind == "porch" else 6.0
        pcx = 0.0 if kind == "porch" else dx
        box(f"{name}_porch", (pw, 3.0, STOOP_Z), (pcx, fy - 1.5, STOOP_Z / 2), mat("#B07A46", rough=0.7,
            pattern="planks", pscale=0.5), piv, bevel=0.03, coll=coll)
        ncol = 5 if kind == "porch" else 2
        for k in range(ncol):
            px = pcx - pw / 2 + 0.3 + k * (pw - 0.6) / max(1, ncol - 1)
            box(f"{name}_pcol{k}", (0.28, 0.28, 2.6), (px, fy - 2.85, STOOP_Z + 1.3), tm, piv, bevel=0.04, coll=coll)
        pr = box(f"{name}_proof", (pw + 0.4, 3.4, 0.2), (pcx, fy - 1.6, STOOP_Z + 2.75), rm, piv, bevel=0.04,
                 coll=coll)
        pr.rotation_euler = (D(-8), 0, 0)
        for k in range(int((pw - 2.6) / 0.28)):                    # balusters (not in front of the door)
            bx = pcx - pw / 2 + 0.4 + k * 0.28
            if abs(bx - dx) < 1.1:
                continue
            box(f"{name}_bal{k}", (0.06, 0.06, 0.8), (bx, fy - 2.85, STOOP_Z + 0.4), tm, piv, bevel=0, coll=coll)
        if kind == "porch":                                        # rocking chairs with cushions
            for k, (rx, c) in enumerate(((-3.6, "#E84A5F"), (-1.8, "#3FA9F5"))):
                ch = empty(f"{name}_rock{k}", (rx, fy - 1.6, STOOP_Z), piv, coll)
                box(f"{name}_rseat{k}", (0.7, 0.6, 0.08), (0, 0, 0.5), mat(TRIM), ch, bevel=0.02, coll=coll)
                box(f"{name}_rback{k}", (0.7, 0.08, 0.8), (0, 0.3, 0.9), mat(TRIM), ch, bevel=0.02, coll=coll)
                box(f"{name}_rcush{k}", (0.55, 0.45, 0.12), (0, 0, 0.6), mat(c, rough=0.8), ch, bevel=0.04, coll=coll)
                for sx in (-1, 1):
                    box(f"{name}_rleg{k}{sx}", (0.06, 0.6, 0.5), (sx * 0.3, 0, 0.25), mat(TRIM), ch, bevel=0.01,
                        coll=coll)
    else:                                                          # stoop (+ portico on colonials)
        box(f"{name}_stoop", (3.2, 3.0, STOOP_Z), (dx, fy - 1.5, STOOP_Z / 2), mat("#A8A096", rough=0.8), piv,
            bevel=0.03, coll=coll)
        if kind == "colonial" and portico:
            for sx in (-1, 1):
                cylinder(f"{name}_portcol{sx}", 0.15, 2.7, (dx + sx * 1.3, fy - 2.6, STOOP_Z + 1.35), tm, piv,
                         verts=14, coll=coll)
            box(f"{name}_portroof", (3.4, 3.0, 0.25), (dx, fy - 1.5, STOOP_Z + 2.8), tm, piv, bevel=0.04, coll=coll)
            PR.gable_roof(f"{name}_ped", (3.4, 0.6), 0.7, (dx, fy - 2.9, STOOP_Z + 2.92), tm, piv, coll)
    for k in range(3):                                             # steps down to the walkway
        box(f"{name}_step{k}", (1.8, 0.45, STOOP_Z / 3), (dx, fy - 3.2 - (2 - k) * 0.42, STOOP_Z / 6 + k * STOOP_Z / 3),
            mat("#A8A096", rough=0.8), piv, bevel=0.02, coll=coll)
    xs0 = [xx for xx in (-4.2, -1.9, 1.9, 4.2) if abs(xx - dx) > 1.4]
    if kind == "ranch":
        xs0 = [-0.2, 2.2, 4.6]
    for k, wx in enumerate(xs0[:3]):                               # ground floor windows (+ window boxes)
        window(piv, f"{name}_w0{k}", wx, fy - 0.02, SLAB + 1.65, 1.2, 1.6, coll, seed=seed + k)
        _shutters(piv, f"{name}_w0{k}", wx, fy, SLAB + 1.65, 1.2, 1.6, sh, coll)
        if r.random() < 0.6:
            box(f"{name}_wbox0{k}", (1.4, 0.32, 0.28), (wx, fy - 0.3, SLAB + 0.7), tm, piv, bevel=0.02, coll=coll)
            for j in range(4):
                sphere(f"{name}_wfl0{k}{j}", 0.12, (wx - 0.5 + j * 0.33, fy - 0.3, SLAB + 0.92),
                       mat(r.choice(FLOWERS), rough=0.7), piv, segs=8, coll=coll)
    if floors == 2:                                                # upstairs windows
        for k, wx in enumerate((-3.4, 0.0, 3.4) if kind == "colonial" else (-3.0, 3.0)):
            window(piv, f"{name}_w1{k}", wx, fy - 0.02, SLAB + FLOOR + 1.7, 1.2, 1.6, coll, seed=seed + 4 + k)
            _shutters(piv, f"{name}_w1{k}", wx, fy, SLAB + FLOOR + 1.7, 1.2, 1.6, sh, coll)
    for k in range(2):                                             # side windows (seen in 3/4 views)
        if kind == "ranch" and k == 0:
            continue                                               # that side is the garage
        window(piv, f"{name}_ws{k}", 0, 0, 0, 1.2, 1.6, coll, seed=seed + 9 + k)
        o = bpy.data.objects[f"{name}_ws{k}"]
        o.location = ((W / 2 + 0.02) * (1 if k else -1), -1.0, SLAB + 1.65)
        o.rotation_euler = (0, 0, D(90) if k else D(-90))
    if kind == "ranch":                                            # attached garage
        gx = -W / 2 - 3.2
        box(f"{name}_gar", (6.0, 8.0, 3.0), (gx, 0.2, SLAB + 1.5), wm, piv, bevel=0.05, coll=coll)
        PR.gable_roof(f"{name}_garr", (6.6, 8.8), 1.8, (gx, 0.2, SLAB + 3.0), rm, roofg, coll)
        box(f"{name}_gdoor", (4.6, 0.1, 2.4), (gx, fy + 0.2 - 0.05, SLAB + 1.2), mat("#F4F2EC", rough=0.5,
            pattern="planks", pscale=0.35), piv, bevel=0.02, coll=coll)
    num = empty(f"{name}_num", (dx + 1.2, fy - 0.08, STOOP_Z + 1.6), piv, coll)
    C.text(f"{name}_numt", str(number if number is not None else 100 + seed), 0.24, (0, 0, 0), mat("#2A2A30"), num,
           coll=coll)
    return root


def lite_house(name, loc, rot_z, coll, seed=0):
    """House of the back streets: volume + roof + porch + glowing windows, varied colours, few objects."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    w, d, h = r.uniform(9, 12), 8.0, r.choice([3.4, 6.4])
    box(f"{name}_b", (w, d, h), (0, d / 2, h / 2), siding(r.choice(PASTEL)), root, bevel=0.05, coll=coll)
    PR.gable_roof(f"{name}_r", (w + 0.8, d + 1.0), r.uniform(2.2, 3.2), (0, d / 2, h), shingle(r.choice(ROOFS)), root,
                  coll)
    for k in range(2 if h < 4 else 4):
        x = -w / 4 if k % 2 == 0 else w / 4
        z = 1.7 if k < 2 else 4.8
        d_ = decal(f"{name}_w{k}", f"{P}win{(seed + k) % 6}.png", (1.2, 1.6), (x, -0.03, z), root, coll=coll)
        d_.data.materials[0] = glow_mat(f"{P}win{(seed + k) % 6}.png", 1.0)
    box(f"{name}_d", (1.1, 0.1, 2.2), (0, -0.04, 1.1), mat(r.choice(DOORS)), root, bevel=0.02, coll=coll)
    if r.random() < 0.5:
        box(f"{name}_p", (w * 0.6, 2.2, 0.4), (0, -1.1, 0.2), mat("#B07A46", pattern="planks"), root, bevel=0.02,
            coll=coll)
    if r.random() < 0.6:
        PR.tree(f"{name}_t", (loc[0] + r.uniform(-5, 5), loc[1] + r.uniform(-5, 5), 0.1), coll,
                kind=r.choice(["oak", "oak", "birch"]), s=0.9, seed=seed)
    return root


# =============================================================================== the street
def _strip(name, x, w, h, y0, y1, m, coll):
    if y1 - y0 > 0.1:
        box(name, (w, y1 - y0, h), (x, (y0 + y1) / 2, h / 2), m, None, bevel=0, coll=coll)


def main_street(coll, y0=-150.0, y1=150.0):
    """Road (continuous), curbs / grass strips / sidewalks cut at the cross street, lawns."""
    road = mat("#3C4250", rough=0.85, noise=0.05)
    box(f"{P}road", (8.0, y1 - y0, 0.1), (0, (y0 + y1) / 2, 0.05), road, None, bevel=0, coll=coll)
    dash = mat("#F2C14E", rough=0.5)
    for k in range(int((y1 - y0) / 6)):
        yy = y0 + 3 + k * 6
        if abs(yy - CROSS_Y) < 7:
            continue
        box(f"{P}dash{k}", (0.16, 2.6, 0.02), (0, yy, 0.11), dash, None, bevel=0, coll=coll)
    gaps = ((y0, CROSS_Y - 4.4), (CROSS_Y + 4.4, y1))
    curb, grass = mat("#C8C4BC", rough=0.7), mat("#5CB043", rough=0.9, noise=0.08)
    walk = mat("#D8D6D0", rough=0.8, pattern="tiles", pscale=1.2, mortar="#B8B4AC")
    for g, (a, b) in enumerate(gaps):
        for sx in (-1, 1):
            _strip(f"{P}curb{g}{sx}", sx * 4.15, 0.3, 0.22, a, b, curb, coll)
            _strip(f"{P}strip{g}{sx}", sx * 4.95, 1.4, 0.12, a, b, grass, coll)
            _strip(f"{P}walk{g}{sx}", sx * WALK_X, 1.8, WALK_Z, a, b, walk, coll)
    for sx in (-1, 1):
        box(f"{P}lawn{sx}", (60.0, y1 - y0, 0.08), (sx * 37.45, (y0 + y1) / 2, 0.04), grass, None, bevel=0,
            coll=coll)


def cross_street(coll):
    """Oak Ave crossing the main street at CROSS_Y: road 1 cm lower than the main road (no flicker where they
    overlap), sidewalks, crosswalks, stop signs, street-name signs."""
    y = CROSS_Y
    box(f"{P}xroad", (300.0, 8.0, 0.09), (0, y, 0.045), mat("#3C4250", rough=0.85, noise=0.05), None, bevel=0,
        coll=coll)
    walk = mat("#D8D6D0", rough=0.8, pattern="tiles", pscale=1.2, mortar="#B8B4AC")
    curb = mat("#C8C4BC", rough=0.7)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = (4.0, 150.0) if sx > 0 else (-150.0, -4.0)
            box(f"{P}xcurb{sx}{sy}", (x1 - x0, 0.3, 0.22), ((x0 + x1) / 2, y + sy * 4.15, 0.11), curb, None, bevel=0,
                coll=coll)
            box(f"{P}xwalk{sx}{sy}", (x1 - x0 - 3.4, 2.9, WALK_Z), ((x0 + x1) / 2 + sx * 1.7, y + sy * 5.75,
                WALK_Z / 2), walk, None, bevel=0, coll=coll)
    white = mat("#F4F2EC", rough=0.6)
    for k in range(8):                                             # zebra crossings on the main road
        for sy in (-1, 1):
            box(f"{P}zebra{sy}{k}", (0.5, 2.4, 0.02), (-3.15 + k * 0.9, y + sy * 5.6, 0.11), white, None, bevel=0,
                coll=coll)
    for k in range(int(290 / 6)):                                  # dashes of the cross street
        xx = -145 + k * 6
        if abs(xx) < 8:
            continue
        box(f"{P}xdash{k}", (2.6, 0.16, 0.02), (xx, y, 0.1), mat("#F2C14E", rough=0.5), None, bevel=0, coll=coll)
    for k, (sx, sy) in enumerate(((1, -1), (-1, 1))):              # stop signs (facing the main road traffic)
        stop_sign(f"{P}stop{k}", (sx * 5.0, y + sy * 5.0, 0.12), D(0) if sy < 0 else D(180), coll)
    street_sign(f"{P}sname", (-5.0, y - 5.0, 0.12), "MAIN ST", "OAK AVE", coll)


def stop_sign(name, loc, rot_z, coll):
    """Red octagonal STOP sign on a grey pole; the text faces -Y of the root."""
    root = PR.root_of(name, loc, rot_z, coll=coll)
    cylinder(f"{name}_pole", 0.04, 2.6, (0, 0, 1.3), mat("#9AA0A8", metal=0.6), root, verts=8, coll=coll)
    cylinder(f"{name}_plate", 0.42, 0.04, (0, -0.06, 2.5), mat("#C8221E", rough=0.4), root, rot=(D(90), D(22.5), 0),
             verts=8, coll=coll)
    cylinder(f"{name}_rim", 0.36, 0.045, (0, -0.062, 2.5), mat("#F4F2EC"), root, rot=(D(90), D(22.5), 0), verts=8,
             coll=coll)
    cylinder(f"{name}_in", 0.33, 0.05, (0, -0.065, 2.5), mat("#C8221E", rough=0.4), root, rot=(D(90), D(22.5), 0),
             verts=8, coll=coll)
    C.text(f"{name}_txt", "STOP", 0.22, (0, -0.1, 2.5), mat("#FFFFFF"), root, extrude=0.005, coll=coll)
    return root


def street_sign(name, loc, a, b, coll):
    """Green street-name plates on a pole: plate a along Y (readable from the main street), plate b along X."""
    root = PR.root_of(name, loc, coll=coll)
    cylinder(f"{name}_pole", 0.04, 3.2, (0, 0, 1.6), mat("#9AA0A8", metal=0.6), root, verts=8, coll=coll)
    g = mat("#1E7A4A", rough=0.4)
    box(f"{name}_pa", (0.04, 1.3, 0.28), (0, 0, 3.1), g, root, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        C.text(f"{name}_ta{sx}", a, 0.16, (sx * 0.03, 0, 3.1), mat("#FFFFFF"), root, rot=(D(90), 0, D(90 * sx)),
               extrude=0.003, coll=coll)
    box(f"{name}_pb", (1.3, 0.04, 0.28), (0, 0, 3.42), g, root, bevel=0.01, coll=coll)
    for sy in (-1, 1):
        C.text(f"{name}_tb{sy}", b, 0.16, (0, sy * 0.03, 3.42), mat("#FFFFFF"), root,
               rot=(D(90), 0, 0 if sy < 0 else D(180)), extrude=0.003, coll=coll)
    return root


def street_furniture(coll):
    """Grass strips: maples / oaks / birches alternating with lamp posts, hydrants; nothing on the crossing."""
    r = random.Random(5)
    for sx in (-1, 1):
        for k, y in enumerate(range(-144, 145, 12)):
            if abs(y - CROSS_Y) < 9:
                continue
            side = "E" if sx > 0 else "W"
            if k % 2 == 0:
                PR.tree(f"{P}st{side}{k}", (sx * 4.95, y, 0.12), coll, kind=r.choice(["oak", "oak", "birch"]),
                        s=r.uniform(0.85, 1.05), seed=k * 3 + (sx > 0))
            else:
                PR.lamp_post(f"{P}lamp{side}{k}", (sx * 4.95, y, 0.12), coll, rot_z=D(-90 * sx))
                if abs(y) < 60:
                    K.night_light(f"{P}lampl{side}{k}", (sx * 4.95, y, 4.9), power=420, color="#FFC880", radius=0.4)
            if k % 5 == 2:
                PR.hydrant(f"{P}hyd{side}{k}", (sx * 5.3, y + 3.0, 0.12), coll)


# =============================================================================== lots and yards
def yard(name, sx, y, items, coll, seed=0):
    """Yard items of a lot (side sx = +-1, lot centred on y). The lawn runs from |x| = 7.5 to 14.5."""
    r = random.Random(seed)
    m = 1 if sx < 0 else -1
    X = lambda u: sx * u              # noqa: E731
    face = D(90) if sx < 0 else D(-90)
    for it in items:
        if it == "beds":
            PR.flower_bed(f"{name}_bedA", (X(13.4), y + m * 4.6, 0.09), (1.2, 3.2), coll, seed=seed)
            PR.flower_bed(f"{name}_bedB", (X(8.6), y - m * 4.5, 0.09), (1.0, 2.4), coll, seed=seed + 1)
        elif it == "gnome":
            PR.gnome(f"{name}_gnome", (X(9.0), y - m * 3.2, 0.1), face, coll, hat=r.choice(["#D7263D", "#3F6FB5"]))
        elif it == "bath":
            PR.bird_bath(f"{name}_bath", (X(11.5), y + m * 4.2, 0.09), coll)
        elif it == "swing":
            PR.swing_set(f"{name}_swing", (X(11.0), y + m * 4.6, 0.09), D(90), coll)
        elif it == "pool":
            PR.kiddie_pool(f"{name}_pool", (X(10.6), y + m * 4.4, 0.09), coll)
        elif it == "dog":
            PR.dog_house(f"{name}_dog", (X(12.6), y + m * 4.6, 0.09), face, coll)
        elif it == "bushes":
            for k in range(3):
                PR.bush(f"{name}_bush{k}", (X(14.2), y + m * (-5.5 + k * 1.6), 0.09), coll, s=r.uniform(0.9, 1.2),
                        seed=seed + k, flowers=FLOWERS if k == 1 else None)
        elif it == "lemonade":
            PR.lemonade_stand(f"{name}_lemon", (X(8.4), y + m * 4.4, 0.09), face, coll)
        elif it == "bike":
            b = PR.bike(f"{name}_bike", (X(9.4), y + m * 5.0, 0.09), D(20), r.choice(["#E84A5F", "#5CC98A"]), coll,
                        bow=False)
            b.rotation_euler = (D(12), 0, D(20))                   # leaning on its kickstand
        elif it == "hero":                                         # the hero's yard: hoop, ball, flower bed
            PR.flower_bed(f"{name}_bed", (X(13.6), y + m * 4.8, 0.09), (1.2, 3.0), coll, seed=4)
            hp = empty(f"{name}_hoop", (X(8.6), y - m * 7.6, 0.14), coll=coll)
            cylinder(f"{name}_hoop_p", 0.08, 3.4, (0, 0, 1.7), mat("#2A2A30", metal=0.4), hp, verts=10, coll=coll)
            box(f"{name}_hoop_b", (0.08, 1.2, 0.8), (0, 0, 3.4), mat("#F4F2EC"), hp, bevel=0.02, coll=coll)
            cylinder(f"{name}_hoop_r", 0.24, 0.03, (sx * 0.32, 0, 3.1), mat("#E8722A", metal=0.3), hp, verts=16,
                     coll=coll)
            ball = PR.basketball(f"{name}_ball", coll=coll)
            ball.location = (X(9.2), y - m * 6.4, 0.27)


def lots(coll):
    """The 10 detailed houses + lawns, walkways, driveways (+ parked cars), mailboxes, fences, yard trees."""
    k = 0
    for (side, j), (kind, items) in sorted(LOTS.items()):
        west = side == "W"
        sx = -1 if west else 1
        y = j * LOT
        name = f"{P}h{side}{j}"
        look = HERO_LOOK if (side, j) == HERO_LOT else {}
        h = house(name, sx * FRONT, y, west, kind, coll, seed=k * 5 + 3, wall=look.get("wall"),
                  roof=look.get("roof"), door_col=look.get("door"), number=100 + (j + 3) * 4 + (0 if west else 1))
        decal(f"{name}_lawnd", f"{P}lawn.png", (16.0, 7.4), (sx * 11.6, y, 0.09), rot=(D(-90), 0, D(90)),
              coll=coll, alpha=False)
        dx = bpy.data.objects[f"{name}_door"].location[0]
        py = y + (dx if west else -dx)                              # walkway from the door to the sidewalk
        box(f"{name}_path", (FRONT - 4.5 - 7.45, 1.3, 0.05), (sx * (7.45 + (FRONT - 4.5 - 7.45) / 2), py, 0.1),
            mat("#E6E1D6", pattern="tiles", pscale=0.6), None, bevel=0, coll=coll)
        PR.mailbox(f"{P}mb{side}{j}", (sx * 7.75, py + 1.2, 0.12), D(90) if west else D(-90), coll=coll,
                   color=["#D7263D", "#2F4858", "#2E6B4F"][k % 3], number=100 + (j + 3) * 4 + (0 if west else 1))
        # driveway on the house's local -X side (the garage side of ranches), from the sidewalk edge to beside
        # the house (top at 0.14 like the sidewalk, but they only touch: no overlapping coplanar faces);
        # yard items, the yard tree and the hedge go on the other side (m)
        m = 1 if west else -1
        lx = -9.7 if kind == "ranch" else -7.6
        box(f"{name}_drive", (3.4, 12.0, 0.06), (lx, -2.05, 0.11), mat("#B8B4AC", rough=0.85, noise=0.04), h,
            bevel=0, coll=coll)
        if (k % 2 == 0 or kind == "ranch") and "hero" not in items:
            PR.car(f"{name}_car", (0, 0, 0), 0.0, CAR_COLS[k % len(CAR_COLS)],
                   kind=["suv", "sedan", "hatch", "pickup", "van"][k % 5], coll=coll).parent = h
            car = bpy.data.objects[f"{name}_car"]
            car.location = (lx, -3.4, 0.14)
            car.rotation_euler = (0, 0, D(180))                     # nose towards the house
        yard(f"{P}yd{side}{j}", sx, y, items, coll, seed=k * 7)
        if "hero" not in items:
            if k % 2:
                PR.fence(f"{P}fence{side}{j}", (sx * 7.6, py + m * 1.8, 0.09), (sx * 7.6, y + m * 8.6, 0.09), None,
                         coll, h=0.9)
            PR.tree(f"{P}yt{side}{j}", (sx * 10.0, y + m * 7.0, 0.09), coll, kind=["oak", "birch", "oak", "pine"][k % 4],
                    s=0.95, seed=k + 40)
        nb = LOTS.get((side, j + m), ("", []))[0]
        for kk, xx in enumerate((16.5, 18.5, 20.5)):                # hedge between lots, beside the house
            if nb != "ranch":                                       # (not where the neighbour's garage is)
                PR.bush(f"{P}hedge{side}{j}{kk}", (sx * xx, y + m * 7.9, 0.09), coll, s=1.0, seed=k * 3 + kk)
        K.night_light(f"{name}_porchl", wpos(h, {"colonial": 0.0, "porch": 2.0, "cape": 0.0, "craftsman": -1.6,
                      "ranch": -2.8}[kind] + 1.35, -0.75, STOOP_Z + 2.0), power=160, color="#FFD090", radius=0.3)
        k += 1


def back_streets(coll):
    """Lighter houses: the rest of the main street, Oak Ave, two parallel streets; far houses on the hills."""
    k = 0
    for y in (54.0, 72.0, 90.0, 108.0, 126.0, -72.0, -90.0, -108.0, -126.0):
        for sx in (-1, 1):
            lite_house(f"{P}lm{k}", (sx * FRONT, y, 0.0), D(90) if sx < 0 else D(-90), coll, seed=k * 7 + 1)
            PR.mailbox(f"{P}lmb{k}", (sx * 7.75, y + 2.0, 0.12), D(90) if sx < 0 else D(-90), coll=coll,
                       color=["#D7263D", "#2F4858", "#2E6B4F"][k % 3])
            k += 1
    for x in (34.0, 52.0, 70.0, 88.0):
        for sx in (-1, 1):
            for sy in (-1, 1):
                lite_house(f"{P}lx{k}", (sx * x, CROSS_Y + sy * 15.5, 0.0), 0.0 if sy > 0 else D(180), coll,
                           seed=k * 5 + 2)
                k += 1
    for xc in (-62.0, 62.0):
        box(f"{P}sroad{int(xc)}", (7.0, 280.0, 0.1), (xc, 10.0, 0.05), mat("#3C4250", rough=0.85), None, bevel=0,
            coll=coll)
        for side in (-1, 1):
            for j in range(12):
                y = -110.0 + j * 18.0
                if abs(y - CROSS_Y) < 28:
                    continue
                lite_house(f"{P}s{int(xc)}{side}{j}", (xc + side * 12.0, y, 0.0), D(90) if side < 0 else D(-90), coll,
                           seed=j * 13 + (side > 0) + int(abs(xc)))
    for j in range(24):                                             # far houses on the hills
        a = D(j * 15 + 7)
        rad = 170.0 + (j % 3) * 30.0
        PR.far_house(f"{P}far{j}", (math.cos(a) * rad, math.sin(a) * rad, 0.0), a + D(90), coll, seed=j)


def countryside(coll):
    """Green plain, farms, rows of trees, wooded hills, then a ring of snowy mountains on the horizon."""
    r = random.Random(23)
    box(f"{P}land", (2400.0, 2400.0, 0.2), (0, 0, -0.1), mat("#5A9A3A", rough=0.95, noise=0.06), None, bevel=0,
        coll=coll)
    for k in range(9):                                              # farms
        a = D(k * 40 + 15)
        rad = r.uniform(250, 360)
        fm = empty(f"{P}farm{k}", (math.cos(a) * rad, math.sin(a) * rad, 0), coll=coll)
        fm.rotation_euler = (0, 0, r.uniform(0, 6.28))
        box(f"{P}farm{k}_barn", (12, 18, 7), (0, 0, 3.5), siding("#B8322A"), fm, bevel=0.05, coll=coll)
        PR.gable_roof(f"{P}farm{k}_roof", (13.0, 19.0), 5.0, (0, 0, 7.0), shingle("#3A3E48"), fm, coll)
        for j in range(2):
            cylinder(f"{P}farm{k}_silo{j}", 2.4, 16.0, (9.0 + j * 5.2, 4.0, 8.0), mat("#C8CCD4", metal=0.5), fm,
                     verts=20, coll=coll)
            sphere(f"{P}farm{k}_dome{j}", 2.4, (9.0 + j * 5.2, 4.0, 16.0), mat("#8A9098", metal=0.6), fm, segs=16,
                   coll=coll).scale = (1, 1, 0.6)
    for j in range(90):                                             # rows of trees between the fields
        x = r.uniform(-420, 420)
        y = r.choice([-170.0, 170.0, -290.0, 290.0]) + r.uniform(-3, 3)
        if abs(x) < 80 and abs(y) < 200:
            continue
        PR.tree_lo(f"{P}row{j}", (x, y, 0.0), coll, kind=r.choice(["round", "round", "pine"]),
                   s=r.uniform(1.6, 2.4), col=r.choice(["#4A8A3A", "#5A9A4A", "#3A7A3A"]))
    for k in range(12):                                             # wooded hills
        a = D(k * 30 + 10)
        PR.mountain(f"{P}hill{k}", (math.cos(a) * 470, math.sin(a) * 470, 0), r.uniform(110, 150),
                    r.uniform(26, 42), r.choice(["#5A8A40", "#4E7E3A", "#6A9A4A"]), coll, seed=k, snow=False)
    for k in range(22):                                             # the snowy mountain range
        a = D(k * (360 / 22) + r.uniform(-4, 4))
        rad = r.uniform(680, 820)
        PR.mountain(f"{P}mount{k}", (math.cos(a) * rad, math.sin(a) * rad, 0), r.uniform(170, 260),
                    r.uniform(150, 260), r.choice(["#6A84A8", "#7690B4", "#5E7898"]), coll, seed=40 + k, snow=True)


def sky_bits(coll):
    """Round clouds, a flock of birds, the moon and stars (shown only by mood("night"))."""
    K.clouds(coll, center=(0, 0), seed=5, n=20, rmin=240, rmax=520, zmin=70, zmax=140)
    PR.bird_flock(f"{P}birds", (-40.0, 60.0, 45.0), coll, n=7, seed=4, f_end=600)
    moon = empty(f"{P}moon", (-260.0, 520.0, 260.0), coll=coll)
    sphere(f"{P}moon_d", 22.0, (0, 0, 0), mat("#F6F2E0", emit="#F6F2E0", emit_strength=3.0), moon, segs=24, coll=coll)
    st = empty(f"{P}stars", (0, 0, 0), coll=coll)
    r = random.Random(9)
    sm = mat("#FFFFFF", emit="#FFFFFF", emit_strength=6.0)
    for k in range(160):
        a, el = r.uniform(0, 2 * math.pi), r.uniform(D(18), D(80))
        rad = 800.0
        sphere(f"{P}stars{k}", r.uniform(0.8, 1.8), (math.cos(a) * math.cos(el) * rad, math.sin(a) * math.cos(el) * rad,
                                                    math.sin(el) * rad), sm, st, segs=6, coll=coll)


def landmarks(coll):
    """The water tower at the end of the street (seen in the fly-in), parked cars along the curbs, a bus stop."""
    PR.water_tower(f"{P}wtower", (-34.0, 98.0), coll, label="OAKDALE", color="#3F6FB5")
    for k, (x, y) in enumerate(((2.9, -8.0), (-2.9, 22.0), (2.9, 30.0), (-2.9, -40.0), (2.9, 44.0), (-2.9, 70.0),
                                (2.9, -86.0), (-2.9, -100.0))):
        PR.car(f"{P}pcar{k}", (x, y, 0.1), D(180) if x > 0 else 0.0, CAR_COLS[(k + 3) % len(CAR_COLS)],
               kind=["sedan", "hatch", "suv", "pickup"][k % 4], coll=coll)
    PR.bench(f"{P}busbench", (6.9, CROSS_Y + 9.0, WALK_Z), D(-90), coll)
    cylinder(f"{P}buspole", 0.04, 2.8, (5.9, CROSS_Y + 10.5, 1.4 + WALK_Z), mat("#9AA0A8", metal=0.6), None,
                    verts=8, coll=coll)
    box(f"{P}busplate", (0.04, 0.5, 0.36), (5.9, CROSS_Y + 10.5, 2.75 + WALK_Z), mat("#2E5AA8"), None, bevel=0.01,
        coll=coll)
    for sx in (-1, 1):
        C.text(f"{P}bustxt{sx}", "BUS", 0.16, (5.9 + sx * 0.03, CROSS_Y + 10.5, 2.75 + WALK_Z), mat("#FFFFFF"), None,
               rot=(D(90), 0, D(90 * sx)), extrude=0.003, coll=coll)
    PR.bunting(f"{P}bunt", (-4.95, -36.0, 4.0), (4.95, -36.0, 4.0), coll, sag=0.9, n=20, seed=3)   # lamp to lamp


# =============================================================================== an interior far away
def living_room(coll, x0=300.0, y0=0.0):
    """LOC_home: a living room open towards -Y (the camera side): floor, walls with a window, sofa, TV, coffee
    table, rug, bookshelf, lamp, plants, frames. Use with K.only("LOC_home") + mood("inside_day")."""
    W, Dp, H = 7.0, 6.0, 3.0
    box(f"{P}lr_floor", (W, Dp, 0.1), (x0, y0, -0.05), mat("#B07A46", rough=0.5, pattern="planks", pscale=0.4),
        None, bevel=0, coll=coll)
    wallm = mat("#F2E6C8", rough=0.8, noise=0.03)
    box(f"{P}lr_back", (W, 0.2, H), (x0, y0 + Dp / 2, H / 2), wallm, None, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{P}lr_side{sx}", (0.2, Dp, H), (x0 + sx * W / 2, y0, H / 2), wallm, None, bevel=0, coll=coll)
    box(f"{P}lr_ceil", (W, Dp, 0.1), (x0, y0, H + 0.05), mat("#FFF1D8", rough=0.9), None, bevel=0, coll=coll)
    box(f"{P}lr_base", (W - 0.3, 0.04, 0.14), (x0, y0 + Dp / 2 - 0.12, 0.07), mat(TRIM), None, bevel=0, coll=coll)
    window(None, f"{P}lr_win", x0 - 1.8, y0 + Dp / 2 - 0.12, 1.6, 1.2, 1.6, coll, seed=2)
    PR.sofa(f"{P}lr_sofa", (x0 + 0.6, y0 + 1.8, 0.0), 0.0, "#2FA8A0", coll)
    PR.coffee_table(f"{P}lr_table", (x0 + 0.6, y0 + 0.4, 0.0), 0.0, coll)
    PR.rug(f"{P}lr_rug", (x0 + 0.6, y0 + 0.8, 0.0), (3.0, 2.2), coll=coll)
    PR.tv_set(f"{P}lr_tv", (x0 - 3.1, y0 + 0.6, 0.0), D(90), coll)             # on the left wall, facing +X
    PR.bookshelf(f"{P}lr_books", (x0 + 2.9, y0 + 2.6, 0.0), 0.0, w=1.2, h=2.0, coll=coll)
    PR.floor_lamp(f"{P}lr_lamp", (x0 + 2.4, y0 + 1.9, 0.0), coll)
    PR.plant_pot(f"{P}lr_plant", (x0 - 2.9, y0 + 2.5, 0.0), s=1.4, coll=coll, seed=3)
    for k in range(3):
        PR.picture_frame(f"{P}lr_pic{k}", (x0 + 0.0 + k * 0.9, y0 + Dp / 2 - 0.12, 2.0 + (k % 2) * 0.15), 0.0,
                         (0.6, 0.45), coll=coll, seed=k)
    C.area(f"{P}lr_light", (x0, y0 + 0.5, H - 0.2), (0, 0, 0), 300, "#FFE8C8", size=3.0)


# =============================================================================== build
def build(coll=None):
    """Builds the whole world (called by build_world.py --world starter_town)."""
    sc = bpy.context.scene
    K.sky(sc)
    coll = coll or C.collection("LOC_town")
    main_street(coll)
    cross_street(coll)
    street_furniture(coll)
    lots(coll)
    back_streets(coll)
    landmarks(coll)
    countryside(coll)
    sky_bits(coll)
    living_room(C.collection("LOC_home"))
    mood("day")
    K.only("LOC_town")
    print("STARTER TOWN:", len(LOTS), "detailed houses,", len(bpy.data.objects), "objects")
    return coll
