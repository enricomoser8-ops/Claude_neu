"""08-napoleon: "Napoleon war nicht klein" (the English newspapers drew him as a tiny furious dwarf, his soldiers
called him "le petit caporal" out of affection, his guards were giants; the doctor measured 5 pieds 2 pouces after
his death = 1,68 m, the English read it as 5 feet 2 inches = 1,57 m). World: tools/blender/lib/napoleon_klein.py,
characters: tools/blender/lib/napoleon_people.py, textures: tools/textures/make_textures_napoleon.py.

Shot list (placeholder timing 3.39 words/s, timing.json 43.4 s; re-run cue_timing.py on the real voice):
 1  Napoleon war gar nicht klein. Trotzdem  globe hook: FRANKREICH, "KLEIN?" struck out on "klein", the dive
    hält ihn fast jeder dafür.
 2  Denn als er Frankreich regiert,          the dive goes on: straight down onto the palace courtyard, the camera
                                             tilts up to Napoleon on the terrace between his guards (a calm gesture)
 3  Krieg gegen England.                     the map room: Napoleon points at the map, a general pushes the blue
                                             pieces from FRANKREICH across the water towards ENGLAND
 4  In englischen Zeitungen ist er deshalb   a London street: the newsboy waves the newspaper, a gentleman laughs
 5  ein winziger, wütender Zwerg.            the print shop: the cartoonist holds up his drawing of a tiny stamping
                                             Napoleon and laughs
 6  Immer wieder.                            the printer pulls the press twice, the stack of prints grows
 7  Dazu nennen ihn seine Soldaten den       the camp on the cliffs: Napoleon comes to the campfire, the soldiers
    kleinen Korporal,                        cheer, "KLEINER KORPORAL"
 8  das ist ein einfacher Dienstgrad.        a corporal shows the two plain stripes on his sleeve
 9  Ein Kosename.                            Napoleon smiles and nods at the fire, a soldier raises his mug, a heart
10  Mit Größe hat das nichts zu tun.         a soldier shrugs, a red X pops over a measuring rod
11  Und um ihn herum steht oft seine         Napoleon walks across the courtyard, four very tall guards around him
    Leibwache.
12  Dafür nimmt er nur riesige Männer.       a giant recruit steps to the measuring board (far above its top),
                                             Napoleon nods, pleased
13  Neben denen wirkt jeder klein.           Napoleon and a soldier in the line of giants; the camera rises
14  Also bleibt das Bild vom kleinen         London: two people laugh in front of the print shop window full of
                                             caricatures
15  Napoleon hängen.                         the printer hangs the big framed caricature in the window
16  Nach seinem Tod misst ihn sein Arzt.     the island room (candles): the doctor lays a measuring rod along
                                             Napoleon's coat on the table (no body, no bed)
17  Fünf Fuß und zwei Zoll,                  the doctor writes in his notebook, "5 FUSS 2 ZOLL"
18  das sind alte Längenmaße.                the doctor holds up the old rod with its foot and inch ticks
19  In England wären das nur                 the print shop: the cartoonist sets the English rod against the wall
20  einen Meter siebenundfünfzig.            close: the rod's top at the chalk mark "1,57 m"
21  Winzig.                                  the cartoonist laughs, "WINZIG!"
22  Aber in Frankreich sind Fuß und Zoll     a general sets the French rod next to the English one: longer
    länger.                                  (plates ENGLAND / FRANKREICH)
23  Napoleon ist also                        Paris: Napoleon walks to the measuring board and stands straight
24  einen Meter achtundsechzig groß,         he lowers the head slider onto his head: "1,68 m"
25  sogar etwas größer als ein normaler      an ordinary Frenchman steps to the board next to him: a little smaller
26  Franzose damals,                         the two look at each other, the Frenchman shrugs, Napoleon smirks
27  und wie er Kaiser wurde, hörst du        on the terrace Napoleon puts the golden laurel wreath on his head,
                                             the guards salute, "KAISER"
28  in unserer Folge über Napoleon,          Napoleon points at us
29  Link in der Bio.                         Napoleon, hand in his coat, proud, the palace behind; the camera rises
Respectful: Napoleon is always dignified (the tiny furious dwarf exists only as the English drawing); no flags, no
tricolour, no Union Jack, no weapons, nobody dead or lying anywhere (the doctor measures the coat on the table).
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import globe as G
from lib import napoleon_people as NP
from lib import napoleon_klein as W
from lib.core import key, smooth, empty, mat, box, key_visible
from lib.rig import hold
from lib.tex import decal

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {2: 0.9, 3: 0.6, 5: 0.6, 7: 0.75, 10: 0.7, 12: 0.75, 13: 0.7, 16: 0.6, 17: 0.6, 20: 0.75, 22: 0.75,
            24: 0.75, 25: 0.8, 27: 0.6}
CHECK_OK = {1: ["NO_FACE"],                     # the globe
            2: ["NO_FACE", "MIRROR"]}           # the fall from the sky onto the courtyard (the face comes at the end);
                                                # MIRROR = the London flagstone tiles nk_l_flag* (no text, not in view)
LR = C.look_rot
GZ = W.GZ
TZ = W.ENTRY[2]                     # feet on the terrace
LZ = W.SIDE_Z + GZ                  # feet on the London pavement
CX, LX, PX, MX, HX = W.CX, W.LX, W.PX, W.MX, W.HX
SN = NP.NAPO_S
SG = NP.GUARD_S


def POST_ENGINE(sc, quality):
    """Render settings of this video (same as 07-tuerkei / 06-oetzi, which rendered fine on the PC)."""
    ee = sc.eevee
    hq = quality == "hq"
    for attr, val in (("taa_render_samples", 48 if hq else 16), ("shadow_ray_count", 2 if hq else 1),
                      ("shadow_step_count", 8 if hq else 6), ("use_fast_gi", True),
                      ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("fast_gi_resolution", "2"),
                      ("fast_gi_distance", 6.0), ("gtao_distance", 1.5)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass


# ------------------------------------------------------------------------------ CUES (one per shot, in order)
CUES = [
    ("Napoleon war", 0.0),                      # 1  globe hook
    ("Denn", 0.15),                             # 2  the fall onto the palace
    ("Krieg", -0.2),                            # 3  the map room
    ("In englischen", 0.2),                     # 4  the newsboy
    ("ein winziger", -0.2),                     # 5  the cartoonist's drawing
    ("Immer wieder", -0.1),                     # 6  the press
    ("Dazu nennen", 0.3),                       # 7  the campfire cheer
    ("das ist", -0.25),                         # 8  the corporal's stripes
    ("Ein Kosename", -0.3),                     # 9  Napoleon smiles
    ("Mit Größe", 0.25),                        # 10 the shrug, the X over the rod
    ("Und um", 0.2),                            # 11 the guards walk with him
    ("Dafür nimmt", -0.35),                     # 12 the giant recruit
    ("Neben denen", -0.3),                      # 13 the line of giants
    ("Also bleibt", -0.25),                     # 14 the shop window
    ("Napoleon hängen", -0.15),                 # 15 the framed caricature
    ("Nach seinem", 0.2),                       # 16 the doctor and the coat
    ("Fünf Fuß", -0.25),                        # 17 the notebook
    ("das sind", -0.25),                        # 18 the old rod
    ("In England", -0.3),                       # 19 the English rod at the wall
    ("einen Meter", -0.1),                      # 20 the chalk mark 1,57 m
    ("Winzig", -0.3),                           # 21 the cartoonist laughs
    ("Aber in", 0.35),                          # 22 the French rod
    ("Napoleon ist", -0.3),                     # 23 to the measuring board
    ("achtundsechzig", -0.3),                   # 24 1,68 m
    ("größer als", -0.4),                       # 25 the ordinary Frenchman
    ("Franzose", -0.3),                         # 26 the two look at each other
    ("und wie", -0.1),                          # 27 the wreath
    ("in unserer", -0.2),                       # 28 CTA: points at us
    ("Link", -0.3),                             # 29 hand in the coat
]


# ------------------------------------------------------------------------------ helpers
def paris(m="paris"):
    W.mood(m)
    K.only(W.LOC_PARIS)


def camp():
    W.mood("camp")
    K.only(W.LOC_CAMP)


def london():
    W.mood("london")
    K.only(W.LOC_LONDON)


def indoor(loc, m):
    W.mood(m)
    K.only(loc)


def cam(x, keys, ease=True, hh=0.02):
    """Camera path + a light hand-held float (the camera never stands still)."""
    c, t = K.cam_path(x, keys, ease=ease)
    if hh:
        K.handheld(t, x.n, amp=hh)
    return c, t


def fill(name, src, dst, power=220):
    K.fill_light(name, src, dst, power=power, size=3.0)


def toward(src, dst, deg=0.0):
    """rot_z for something at src to face dst, turned by deg (three-quarter)."""
    return LR(src[:2], dst[:2]) + D(deg)


def face(loc, s):
    """World point of the face centre of a character standing at loc (loc z = feet)."""
    return (loc[0], loc[1], loc[2] + 1.73 * s)


def mid(*ps):
    return tuple(sum(c) / len(ps) for c in zip(*ps))


def aimt(c, head, lens, yf=0.62, look=None):
    """Camera target that puts the face `head` at yf of the frame height (from the bottom) for a camera at c
    (vertical 9:16 frame, 36 mm sensor on the height); look = (x, y) to centre horizontally (default: the face)."""
    t = math.atan(18.0 / lens)
    d = math.hypot(head[0] - c[0], head[1] - c[1])
    p = math.atan2(head[2] - c[2], d) - math.atan((2.0 * yf - 1.0) * math.tan(t))
    lx, ly = (look[0], look[1]) if look else (head[0], head[1])
    d2 = math.hypot(lx - c[0], ly - c[1])
    return (lx, ly, c[2] + d2 * math.tan(p))


def ck(fr, c, head, lens, yf=0.62, look=None):
    return (fr, c, aimt(c, head, lens, yf, look), lens)


def clear(keys, target, margin=0.6):
    """Hides the lamps / trees / tents / logs standing near the line camera -> subject (all camera keys)."""
    return W.hide_blockers([k[1] for k in keys], target, margin=margin)


def show(obs, f, on=True):
    for ob in obs:
        key_visible(ob, 0, not on)
        key_visible(ob, max(1, f), on)


def pulse(ob, f, k=1.18):
    key(ob, f - 1, scale=(1.0, 1.0, 1.0))
    key(ob, f + 3, scale=(k, k, k))
    key(ob, f + 8, scale=(1.0, 1.0, 1.0))


def pop_in(ob, f, s=1.0):
    """A sign that pops into view (scale 0 -> overshoot -> 1)."""
    key_visible(ob, 0, False)
    key_visible(ob, max(1, f), True)
    key(ob, max(1, f), scale=(0.05, 0.05, 0.05))
    key(ob, f + 4, scale=(1.2 * s, 1.2 * s, 1.2 * s))
    key(ob, f + 8, scale=(s, s, s))


def hold_front(ch, obj, side, armx, loc, f=1, armz=0.0, tilt=0.0):
    """Holds obj in front with the arm at armx degrees (obj stays upright, facing the character's front;
    tilt > 0 leans its top back, so it faces up a little)."""
    sg = 1 if side == "L" else -1
    ch.pose(f, **{"arm" + side: (armx, 0, sg * armz)})
    hold(ch, obj, side, loc=loc, rot=(D(-armx - tilt), 0, 0))
    return obj


def guards_pair(y, x=2.3, z=TZ, n=1, prefix="G", face_="neutral", seed=40, salute_at=None):
    """Two guards standing at attention left and right (looking south)."""
    out = []
    for k, sx in enumerate((-1, 1)):
        g = NP.make_guard(f"{prefix}{k}", k, (sx * x, y, z), D(sx * -6), face=face_)
        NP.act(g, 1, n, seed=seed + k, look=False)
        if salute_at:
            NP.salute(g, salute_at + 3 * k, hold_to=n)
        out.append(g)
    return out


def slider(name, loc_xy, z, coll=None, plate=False):
    """The head slider of the measuring board: a bar along the board front, an arm reaching over the head (to +X)
    (plate=True: the red plate "1,68 m" on the left part; off since 15.12.: the pop text "1,68 m" in s24 is the only
    label, so the number is never shown twice). Root = the bar's centre; animate its z."""
    root = empty(name, (loc_xy[0], loc_xy[1], z), None, coll)
    wm = mat("#6A4424", rough=0.6)
    box(f"{name}_bar", (0.9, 0.1, 0.06), (0.0, 0.0, 0.0), wm, root, bevel=0.01, coll=coll)
    box(f"{name}_arm", (0.62, 0.46, 0.04), (0.62, -0.2, -0.01), mat("#7A4E2C", rough=0.6), root, bevel=0.01,
        coll=coll)
    if plate:
        d = decal(f"{name}_plate", "nk_mark168.png", (0.5, 0.16), (-0.2, -0.056, -0.12), root, coll=coll, rough=0.6)
        W.one_sided(d)
    return root


def hand_at(ch, side, f, off=(0.0, -0.05, -0.8)):
    """World position of the hand (arm-local offset, like rig.hold) of ch at frame f (evaluates the scene)."""
    from mathutils import Vector
    sc = bpy.context.scene
    sc.frame_set(int(f))
    bpy.context.view_layer.update()
    arm = ch.limbs["arm" + side]
    if not hasattr(arm, "matrix_world"):            # mock check without Blender: no matrices, a plausible spot
        lo = tuple(getattr(arm, "location", (0.0, 0.0, 1.0)))
        return Vector((lo[0] + off[0], lo[1] + off[1], lo[2] + off[2]))
    return arm.matrix_world @ Vector(off)


def between(src, a, b, w=0.5):
    """rot_z for something at src facing between the points a (w = 0) and b (w = 1)."""
    ra, rb = LR(src[:2], a[:2]), LR(src[:2], b[:2])
    d = (rb - ra + math.pi) % (2 * math.pi) - math.pi
    return ra + w * d


def hold_start():
    """kit.no_stop() gives the curves that end at the cut a LINEAR extrapolation, which also extrapolates BACKWARDS
    before their first key (s14: the gentleman tilted 70 deg back at frame 1, s10: flailing arms). A flat key at
    frame 0 with the first key's value keeps everything still until its first key."""
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if not ad or not ad.action or ob.name.startswith("Cam"):
            continue
        for fc in C._fcurves(ad.action):
            kps = fc.keyframe_points
            if fc.extrapolation != "LINEAR" or len(kps) < 2 or kps[0].co[0] <= 0.5:
                continue
            kp = kps.insert(0.0, kps[0].co[1], options={"FAST"})
            kp.interpolation = "BEZIER"
            fc.update()


# ============================================================================== shots
def s01(x):  # Napoleon war gar nicht klein. Trotzdem hält ihn fast jeder dafür. — globe hook
    # FRANKREICH as a pin on the land itself (the default label sits 0.52 frame widths north = over England)
    G.hook(x, lon=2.5, lat=45.6, view_deg=9, label_txt="", patch="napoleon",
           wrong=[dict(text="KLEIN?", word="klein")],
           pins=[dict(text="FRANKREICH", lon=2.4, lat=49.4, dot=False, off=(0.0, 0.0), size=0.085)])


def s02(x):  # Denn als er Frankreich regiert, — the fall onto the courtyard, tilt up to Napoleon on the terrace
    paris()
    n = x.n
    p = W.ENTRY
    c1 = (0.9, 14.4, 2.4)
    na = NP.make_napoleon(p, toward(p, c1, -6), face="proud")
    NP.act(na, 1, n, seed=3, look=False, changes=[(x.f(0.55), "determined")])
    NP.present(na, x.f(0.5), side="R", hold_to=n)                 # a calm commanding gesture over the courtyard
    na.pose(x.f(0.5), neck=(-4, 0, -8))
    guards_pair(p[1] + 0.7, n=n, seed=41)
    # soldiers in two blocks on the sides of the courtyard, at attention, facing the terrace
    for k in range(6):
        sx = -1 if k < 3 else 1
        sp = (sx * (4.2 + (k % 3) * 0.95), 13.0 + (k % 2) * 1.2, GZ)
        so = NP.make_soldier(f"So{k}", k, sp, toward(sp, p), face="neutral")
        NP.act(so, 1, n, seed=50 + k, look=False, blink=False)
    keys = [(1, (0.0, 10.0, 80.0), (0.0, 12.0, 0.0), 24),                 # straight down (the globe dive goes on)
            (0.5, (0.4, 11.2, 15.0), (0.0, 17.5, 1.8), 26),
            ck(n, c1, face(p, SN), 32, yf=0.62)]
    clear(keys, p)
    cam(x, keys, hh=0.0)
    fill("S2fill", (1.2, 15.5, 3.0), (0.0, 19.4, 2.2), power=180)
    FX.aim_all()


def s03(x):  # Krieg gegen England. — the map room: Napoleon points, a general pushes the pieces towards ENGLAND
    indoor(W.LOC_MAP, "maproom")
    n = x.n
    tx, ty, _ = W.MTABLE
    p = (MX + 0.25, ty + 1.4, GZ)
    c0, c1 = (MX + 0.45, ty - 2.3, 3.0), (MX + 0.35, ty - 2.0, 2.95)   # high: the map above the subtitles
    na = NP.make_napoleon(p, toward(p, c1, -10), face="determined")
    fp = x.f(0.25)
    NP.act(na, 1, n, seed=5, look=False, changes=[(x.f(0.7), "proud")])
    NP.point_at(na, fp, side="R", up=-38, out=4, hold_to=n)
    na.pose(fp, neck=(10, 0, 0))                                  # looks down at the map
    na.pose(x.f(0.7), neck=(0, 0, -6))                            # then up at us
    # the general at the west end of the table, three-quarter to us, pushes the blue pieces with his hand from
    # FRANKREICH across the water towards ENGLAND (the pieces follow his hand: no floating)
    gp = (tx - 1.15, ty + 0.5, GZ)
    ge = NP.make_general("Gen0", 0, gp, between(gp, (tx + 1.0, ty), c1, 0.25), face="determined")
    NP.act(ge, 1, n, seed=6, look=False, changes=[(x.f(0.6), "smile")])
    f0, f1 = x.f(0.15), x.f(0.75)
    sw = 1

    def arm(sw):
        ge.pose(1, armR=(-52, 0, sw * -40), neck=(16, 0, 0))
        ge.pose(f0, armR=(-60, 0, sw * -40))
        ge.pose(f1, armR=(-62, 0, sw * 30))                       # the hand slides the pieces north
        ge.pose(n, armR=(-60, 0, sw * 32))
    arm(sw)
    if hand_at(ge, "R", f1)[1] < hand_at(ge, "R", f0)[1]:          # make sure the hand moves north (+Y)
        sw = -1
        arm(sw)
    zz = W.MAP_Z + 0.002
    lead = [(0.0, 0.07), (0.1, 0.05), (-0.02, 0.17), (0.09, 0.15)]
    pcs = [NP.piece(f"S3_piece{i}", "#2A4A9A") for i in range(4)]
    fr = sorted(set([1, f0] + list(range(f0, f1 + 1, 2)) + [f1]))
    for f in fr:
        h = hand_at(ge, "R", f)
        for pc, (dx, dy) in zip(pcs, lead):
            key(pc, f, loc=(h[0] + dx, h[1] + dy, zz))
    for pc in pcs:
        key(pc, n, loc=tuple(pc.location))
    bpy.context.scene.frame_set(1)
    for i in range(3):                                            # grey pieces waiting on the English side
        pc = NP.piece(f"S3_grey{i}", "#8A8A92")
        pc.location = (tx + 0.1 + i * 0.16, ty + 0.5, zz)
    lens = 26
    look = (tx - 0.62, ty + 0.4)
    keys = [ck(1, c0, face(p, SN), lens, yf=0.8, look=look), ck(n, c1, face(p, SN), lens, yf=0.8, look=look)]
    cam(x, keys)
    fill("S3fill", (MX + 0.8, -1.0, 2.8), (MX + 0.2, ty + 1.4, 1.7), power=240)
    FX.aim_all()


def s04(x):  # In englischen Zeitungen ist er deshalb — the newsboy waves the paper, a gentleman laughs
    london()
    n = x.n
    bp = (W.NEWS[0], W.NEWS[1] - 0.1, LZ)
    c0, c1 = (LX - 7.0, 2.0, 1.5), (LX - 7.4, 2.3, 1.52)
    bo = NP.make_londoner("Boy", 2, bp, toward(bp, c1, 8), face="excited")
    NP.act(bo, 1, n, seed=8, look=False, changes=[(x.f(0.5), "talk"), (x.f(0.75), "excited")])
    paper = NP.newspaper("S4_paper", s=0.8)
    hold_front(bo, paper, "R", -140, (0.0, 0.0, -0.85), f=1, armz=-6)
    f = 1
    k = 0
    while f < n + 8:                                               # waves the paper over his head
        bo.pose(f, armR=(-140 if k % 2 else -150, 0, -6 if k % 2 else -12))
        f += 7
        k += 1
    gp = (LX - 10.4, 4.9, LZ)
    ge = NP.make_londoner("Gent", 0, gp, toward(gp, c1, -18), face="curious")
    NP.act(ge, 1, n, seed=9, look=False, idle=False, changes=[(x.f(0.45), "laugh")])
    NP.point_at(ge, x.f(0.4), side="L", up=24, out=30, hold_to=n)
    NP.laugh_back(ge, x.f(0.5), n, amp=7, arms=False)
    lp = (LX - 7.8, 5.9, LZ)
    la = NP.make_londoner("Lady", 1, lp, toward(lp, bp, 20), face="smile")
    NP.act(la, 1, n, seed=10, look=False, changes=[(x.f(0.6), "laugh")])
    lens = 28
    keys = [ck(1, c0, face(bp, 0.78), lens, yf=0.6, look=(LX - 9.3, 5.2)),
            ck(n, c1, face(bp, 0.78), lens, yf=0.6, look=(LX - 9.4, 5.2))]
    clear(keys, bp)
    cam(x, keys)
    fill("S4fill", (LX - 7.2, 2.8, 2.4), (LX - 9.0, 5.2, 1.5), power=160)
    FX.aim_all()


def s05(x):  # ein winziger, wütender Zwerg. — the cartoonist holds up his drawing of the tiny furious Napoleon
    indoor(W.LOC_PRINT, "print")
    n = x.n
    p = (PX - 2.0, 1.2, GZ)
    c0, c1 = (PX - 0.55, -1.25, 1.78), (PX - 0.75, -1.0, 1.75)
    ca = NP.make_cartoonist(p, toward(p, c1, -8), face="smirk")
    NP.act(ca, 1, n, seed=11, look=False, changes=[(x.fw("wütender", d=0.6), "laugh")])
    # the drawing (bigger) held up BESIDE his face, high above the subtitle line for the whole shot
    dr = NP.sheet("S5_drawing", s=1.35, png="nk_drawing.png")
    armx = -100
    a = D(-armx)
    up_y, up_z = -math.sin(a), math.cos(a)                        # world up in the arm's frame
    lift = 0.32                                                   # sheet centre above the hand (grips its bottom)
    ca.pose(1, armR=(armx, 0, 0))
    hold(ca, dr, "R", loc=(-0.02, -0.05 + lift * up_y, -0.8 + lift * up_z), rot=(a, 0, 0))
    ca.pose(1, armL=(-20, 0, -8))
    fu = x.f(0.3)
    ca.pose(fu - 8, armR=(armx, 0, 0))
    ca.pose(fu, armR=(armx - 8, 0, 0))                            # lifts the drawing a little: here he is!
    ca.pose(n, armR=(armx - 9, 0, 0))
    ca.pose(fu, armL=(-34, 0, -30))                               # the other hand on the belly (laughing)
    ca.pose(n, armL=(-34, 0, -30))
    ca.pose(fu, neck=(4, 0, 18))                                  # looks at it ...
    ca.pose(x.f(0.6), neck=(-6, 0, 4))                            # ... then at us, laughing
    lens = 28
    fc = face(p, 1.0)
    look = (p[0] - 0.5, p[1] - 0.45)
    keys = [ck(1, c0, fc, lens, yf=0.66, look=look), ck(n, c1, fc, lens, yf=0.66, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S5fill",(PX - 0.4, -0.6, 2.4), (PX - 2.0, 1.2, 1.5), power=200)
    FX.aim_all()


def s06(x):  # Immer wieder. — the printer pulls the press twice, the stack grows
    indoor(W.LOC_PRINT, "print")
    n = x.n
    px, py = W.PRESS
    p = (PX + 3.75, 1.6, GZ)                                      # between the press rail and the stack table
    c0, c1 = (PX + 2.6, -1.3, 1.95), (PX + 2.45, -1.0, 1.95)
    # 15.12.: the bar FOLLOWS the printer's hand (its angle is set from the hand position every 2 frames), so the
    # hand always grips the bar; two clear pulls (the arm swings across, the body leans into it)
    pr = NP.make_printer(p, between(p, (px, py), c1, 0.35), face="determined")
    NP.act(pr, 1, n, seed=12, look=False, idle=False, changes=[(x.f(0.55), "smile")])
    bar = bpy.data.objects["nk_press_bar"]
    pl = bpy.data.objects["nk_press_platen"]
    st = bpy.data.objects["nk_stack"]
    up, down = W.BED_Z + 0.36, W.BED_Z + 0.13
    frames = ((1, x.f(0.22), x.f(0.42)), (x.f(0.48), x.f(0.7), x.f(0.92)))
    key(pl, 1, loc=(px, py, up))
    key(st, 1, scale=(1.0, 1.0, 1.0))
    for k, (a, b, c) in enumerate(frames):
        key(pl, a, loc=(px, py, up))
        key(pl, b, loc=(px, py, down))                            # the platen presses the sheet
        key(pl, c, loc=(px, py, up))
        pr.pose(a, armR=(-68, 0, -30), armL=(2, 0, 6))            # the hand at the bar's height (1.25)
        pr.pose(b, armR=(-68, 0, 22), armL=(4, 0, 8))             # the pull (free arm relaxed at his side)
        pr.pose(c, armR=(-68, 0, -28))
        key(pr.hips, a, rot=(0, 0, 0))
        key(pr.hips, b, rot=(D(-5), 0, D(-6)))                    # leans back, turns only a little
        pr.pose(b, neck=(0, 0, 10))                               # the face stays towards us
        pr.pose(c, neck=(0, 0, 2))
        key(pr.hips, c, rot=(0, 0, 0))
        key(st, b + 2, scale=(1.0, 1.0, 1.6 + 0.9 * k))           # one more print on the stack
        if k == 0:
            key(st, b, scale=(1.0, 1.0, 1.0))
        else:
            key(st, b, scale=(1.0, 1.0, 1.6))
    for f in range(1, n + 3, 2):
        h = hand_at(pr, "R", f)
        key(bar, f, rot=(0, 0, math.atan2(h[0] - px, -(h[1] - py))))
    bpy.context.scene.frame_set(1)
    lens = 28
    fc = face(p, pr.s)
    look = (0.75 * p[0] + 0.25 * px, 0.75 * p[1] + 0.25 * py)
    keys = [ck(1, c0, fc, lens, yf=0.62, look=look), ck(n, c1, fc, lens, yf=0.62, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S6fill", (PX + 1.6, 0.2, 2.6), (PX + 3.6, 1.8, 1.6), power=200)
    FX.aim_all()


def campfire_people(n, napo_at=None, seed=60):
    """Three soldiers standing on the north side of the fire (looking towards the camera side)."""
    fx, fy, _ = W.FIRE
    out = []
    for k, (dx, dy) in enumerate(((-1.25, 2.0), (0.05, 2.35), (-2.35, 1.15))):
        sp = (fx + dx, fy + dy, GZ)
        so = NP.make_soldier(f"Sf{k}", k, sp, toward(sp, napo_at or (fx + 2.0, fy - 3.0), 0), face="smile")
        out.append(so)
    return out


def s07(x):  # Dazu nennen ihn seine Soldaten den kleinen Korporal, — Napoleon comes to the fire, the soldiers cheer
    camp()
    n = x.n
    fx, fy, _ = W.FIRE
    fstop = x.f(0.4)
    p0, p1 = (fx + 4.0, fy + 0.6, GZ), (fx + 1.75, fy + 0.95, GZ)
    c0, c1 = (fx + 2.6, fy - 4.4, 2.15), (fx + 2.3, fy - 3.9, 2.15)
    na = NP.make_napoleon(p0, D(90), face="smile")
    na.walk(1, fstop, p0, p1, step_frames=10)
    K.turn(na, fstop, fstop + 8, LR(p0[:2], p1[:2]), toward(p1, c1, -45), loc=p1)
    NP.act(na, fstop, n, seed=13, look=False, changes=[(fstop + 10, "proud")])
    sol = campfire_people(n, napo_at=p1)
    fc = x.f(0.3)
    for k, so in enumerate(sol):
        NP.act(so, 1, n, seed=61 + k, look=False, idle=k == 2, changes=[(fc, "excited")])
    K.cheer(sol[:2], fc, n + 10, seed=3)
    NP.cheer_arm(sol[2], fc + 4, side="R", n=4)
    fk = x.fw("kleinen", d=0.7)
    FX.say(None, "KLEINER KORPORAL", fk, anchor=(fx - 0.3, fy + 2.1, 3.15), size=0.27, hold=n, tilt=-5,
           col="#2A4A9A")
    K.hide("nk_fire_tri0", "nk_fire_tri1", "nk_fire_tri2", "nk_fire_pot")
    lens = 28
    head = face((fx - 0.4, fy + 2.1, GZ), 1.03)
    look = (fx + 0.2, fy + 1.6)
    keys = [ck(1, c0, head, lens, yf=0.62, look=look), ck(n, c1, head, lens, yf=0.62, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S7fill", (fx + 2.4, fy - 2.6, 2.8), (fx, fy + 2.0, 1.7), power=200)
    FX.aim_all()


def s08(x):  # das ist ein einfacher Dienstgrad. — the corporal shows the two plain stripes on his sleeve
    camp()
    n = x.n
    fx, fy, _ = W.FIRE
    p = (fx - 3.1, fy - 1.9, GZ)
    c0, c1 = (fx - 2.2, fy - 4.6, 1.82), (fx - 2.45, fy - 4.3, 1.82)
    co = NP.make_soldier("Cpl", 2, p, toward(p, c1, 12), face="proud", corporal=True)
    fs = x.f(0.25)
    NP.act(co, 1, n, seed=14, look=False, changes=[(x.f(0.6), "smile")])
    co.pose(fs - 6, armL=(-10, 0, 4))
    co.pose(fs, armL=(-52, 0, 34), armR=(-70, 0, 42))              # shows his left sleeve, taps the stripes
    NP.show_finger(co, fs - 3, "R")
    for k in range(3):
        co.pose(fs + 5 + 6 * k, armR=(-66 if k % 2 else -72, 0, 44))
    co.pose(n, armL=(-50, 0, 34), armR=(-68, 0, 44))
    co.pose(fs, neck=(8, 0, 12))                                  # glances at the stripes
    co.pose(x.f(0.6), neck=(0, 0, 0))                             # then at us
    sol = campfire_people(n)
    for k, so in enumerate(sol):
        NP.act(so, 1, n, seed=64 + k, look=True)
    K.hide("nk_fire_tri0", "nk_fire_tri1", "nk_fire_tri2", "nk_fire_pot")
    lens = 32
    keys = [ck(1, c0, face(p, co.s), lens, yf=0.63), ck(n, c1, face(p, co.s), lens, yf=0.63)]
    clear(keys, p)
    cam(x, keys)
    fill("S8fill", (fx - 2.0, fy - 3.6, 2.6), (fx - 3.1, fy - 1.9, 1.7), power=180)
    FX.aim_all()


def s09(x):  # Ein Kosename. — Napoleon smiles and nods at the fire, a soldier raises his mug, a heart
    camp()
    n = x.n
    fx, fy, _ = W.FIRE
    p = (fx + 1.75, fy + 0.95, GZ)
    c0, c1 = (fx + 2.9, fy - 1.45, 1.85), (fx + 2.7, fy - 1.15, 1.85)
    na = NP.make_napoleon(p, toward(p, c1, -28), face="smile")
    NP.act(na, 1, n, seed=15, look=False, changes=[(x.f(0.5), "laugh"), (x.f(0.8), "smile")])
    K.nod(na, x.f(0.3), n=2, amp=10)
    NP.hands_back(na, 1)
    sol = campfire_people(n, napo_at=p)
    for k, so in enumerate(sol):
        NP.act(so, 1, n, seed=67 + k, look=False, changes=[(x.f(0.25), "laugh")])
    mg = NP.mug("S9_mug")
    hold(sol[0], mg, "R", loc=(0.0, -0.12, -0.84), rot=(D(128), 0, 0))
    sol[0].pose(1, armR=(-100, 0, -10))
    NP.cheer_arm(sol[0], x.f(0.2), side="R", n=2)
    hp = (fx + 0.55, fy + 1.9, 2.1)                              # 15.12.: right/lower: it rises clear of the logo
    FX.heart_pop("S9_heart", hp, x.f(0.35), s=1.3)
    K.hide("nk_fire_tri0", "nk_fire_tri1", "nk_fire_tri2", "nk_fire_pot")
    lens = 30
    keys = [ck(1, c0, face(p, SN), lens, yf=0.62, look=(fx + 1.2, fy + 1.4)),
            ck(n, c1, face(p, SN), lens, yf=0.62, look=(fx + 1.15, fy + 1.4))]
    clear(keys, p)
    cam(x, keys)
    fill("S9fill", (fx + 3.2, fy - 0.6, 2.6), p, power=180)
    FX.aim_all()


def s10(x):  # Mit Größe hat das nichts zu tun. — a soldier shrugs, a red X pops over a measuring rod
    camp()
    n = x.n
    fx, fy, _ = W.FIRE
    p = (fx - 3.2, fy + 2.9, GZ)
    c0, c1 = (fx - 3.0, fy - 0.7, 1.85), (fx - 2.85, fy - 0.45, 1.85)
    so = NP.make_soldier("Sh", 1, p, toward(p, c1, 0), face="neutral")
    fsh = x.f(0.3)
    NP.act(so, 1, n, seed=16, look=False, idle=False, changes=[(fsh, "smirk"), (x.f(0.7), "smile")])
    # a clear, calm two-arm shrug (review 15.12.: read as one diagonal arm): both arms low and out to the sides
    so.pose(max(1, fsh - 8), armL=(-8, 0, 5), armR=(-8, 0, -5), neck=(0, 0, 0))
    so.pose(fsh, armL=(-40, 0, 40), armR=(-40, 0, -40), neck=(0, 12, 0))
    key(so.hips, max(1, fsh - 8), loc=(0, 0, 0.72 * so.s))
    key(so.hips, fsh, loc=(0, 0, 0.75 * so.s))
    so.pose(fsh + 16, armL=(-38, 0, 38), armR=(-38, 0, -38), neck=(0, 8, 0))
    key(so.hips, fsh + 16, loc=(0, 0, 0.73 * so.s))
    so.pose(n, armL=(-36, 0, 36), armR=(-36, 0, -36), neck=(0, 10, 0))
    rd = NP.rod("S10_rod", W.ROD_FR)
    rd.location = (fx - 2.2, fy + 2.75, GZ)
    rd.rotation_euler = (0, 0, toward((fx - 2.2, fy + 2.75), c1))
    xc = decal("S10_cross", "nk_cross.png", (0.9, 0.9), (fx - 2.2, fy + 2.55, 1.05), rough=0.5)
    W.one_sided(xc)
    xc.rotation_euler = (0, 0, toward((fx - 2.2, fy + 2.55), c1))
    pop_in(xc, x.fw("nichts", d=0.45, off=-0.05))
    lens = 30
    look = (fx - 2.75, fy + 2.8)
    keys = [ck(1, c0, face(p, so.s), lens, yf=0.63, look=look), ck(n, c1, face(p, so.s), lens, yf=0.63, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S10fill", (fx - 2.6, fy + 0.2, 2.6), (fx - 3.0, fy + 2.9, 1.6), power=180)
    FX.aim_all()


def s11(x):  # Und um ihn herum steht oft seine Leibwache. — Napoleon walks across the courtyard, guards around him
    paris()
    n = x.n
    p0, p1 = (0.0, 13.2, GZ), (0.0, 11.0, GZ)
    na = NP.make_napoleon(p0, 0.0, face="determined")
    na.walk(1, n, p0, p1, step_frames=10)
    NP.act(na, 1, n, seed=17, look=False, idle=False, changes=[(x.f(0.6), "proud")])
    for k, (dx, dy) in enumerate(((-1.35, 0.35), (1.35, 0.35), (-0.75, 1.7), (0.75, 1.7))):
        a0, a1 = (p0[0] + dx, p0[1] + dy, GZ), (p1[0] + dx, p1[1] + dy, GZ)
        g = NP.make_guard(f"G{k}", k, a0, 0.0, face="neutral")
        g.walk(1, n, a0, a1, step_frames=12)
        NP.act(g, 1, n, seed=70 + k, look=False, idle=False, blink=k < 2)
    c0, c1 = (0.8, 6.3, 1.95), (0.7, 5.0, 1.95)
    lens = 26
    keys = [ck(1, c0, face(p0, SN), lens, yf=0.58), ck(n, c1, face(p1, SN), lens, yf=0.58)]
    clear(keys, p1)
    cam(x, keys, ease=False)
    fill("S11fill", (1.0, 6.5, 2.8), (0.0, 12.0, 1.8), power=160)
    FX.aim_all()


def s12(x):  # Dafür nimmt er nur riesige Männer. — a giant recruit steps to the measuring board, Napoleon nods
    paris()
    n = x.n
    mx, my = W.MEASURE
    # 15.12.: the recruit stands BESIDE the board (not in front of it) and is a real giant here (scale 1.4: his
    # head far above the board top); Napoleon in the foreground left, three-quarter (face to us)
    gp0, gp1 = (mx + 2.0, my - 0.5, GZ), (mx + 0.95, my - 0.4, GZ)
    fstop = x.f(0.45)
    gr = NP.make_guard("Rec", 1, gp0, D(-90), face="neutral", s=1.4)
    gr.walk(1, fstop, gp0, gp1, step_frames=12)
    K.turn(gr, fstop, fstop + 14, LR(gp0[:2], gp1[:2]), D(-4), loc=gp1)
    NP.act(gr, fstop, n, seed=18, look=False, changes=[(fstop + 12, "proud")])
    NP.stand_tall(gr, fstop + 14, hold_to=n)
    np_ = (mx - 0.75, my - 1.7, GZ)
    c0, c1 = (mx - 0.9, my - 6.4, 2.05), (mx - 1.0, my - 6.0, 2.05)
    na = NP.make_napoleon(np_, between(np_, c1, gp1, 0.35), face="curious")
    fn = x.fw("riesige", d=0.6)
    NP.act(na, 1, n, seed=19, look=False, changes=[(fn, "smile"), (x.f(0.85), "proud")])
    NP.hands_back(na, 1)
    na.pose(fstop, neck=(-14, 0, 8))                              # looks up at the giant
    K.nod(na, fn, n=2, amp=10)
    lens = 26
    head = face(np_, SN)
    look = (mx + 0.05, my - 0.9)
    keys = [ck(1, c0, head, lens, yf=0.53, look=look), ck(n, c1, head, lens, yf=0.53, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S12fill", (mx - 0.6, my - 4.0, 3.0), (mx - 0.2, my - 0.8, 2.0), power=200)
    FX.aim_all()


def s13(x):  # Neben denen wirkt jeder klein. — Napoleon and a soldier in the line of giants; the camera rises
    paris()
    n = x.n
    y = 15.3
    line = [(-3.3, "G"), (-2.2, "G"), (-1.1, "G"), (0.0, "N"), (1.1, "G"), (2.2, "S"), (3.3, "G")]
    na = None
    k = 0
    for xx, kind in line:
        sp = (xx, y, GZ)
        if kind == "N":
            na = NP.make_napoleon(sp, D(-4), face="neutral")
            NP.act(na, 1, n, seed=20, look=False, changes=[(x.f(0.4), "smirk")])
            NP.hands_back(na, 1)
            na.pose(x.f(0.2), neck=(-12, 0, 24))                  # looks up left ...
            na.pose(x.f(0.45), neck=(-12, 0, -24))                # ... and right at the giants
            na.pose(x.f(0.7), neck=(0, 0, 0))
        elif kind == "S":
            so = NP.make_soldier("Sm", 3, sp, D(6), face="worried")
            NP.act(so, 1, n, seed=21, look=False, changes=[(x.f(0.55), "smirk")])
            so.pose(x.f(0.3), neck=(-14, 0, 20))
            NP.shrug(so, x.f(0.6), hold_=12)
        else:
            g = NP.make_guard(f"G{k}", k, sp, D(4 - 8 * (k % 2)), face="neutral")
            NP.act(g, 1, n, seed=80 + k, look=False, blink=k % 2 == 0)
            NP.stand_tall(g, 1, hold_to=n)
            k += 1
    c0, c1 = (0.6, 10.6, 1.7), (0.6, 10.1, 2.5)
    lens = 24
    head = face((0.0, y, GZ), SN)
    look = (0.5, y)
    keys = [ck(1, c0, head, lens, yf=0.55, look=look), ck(n, c1, head, lens, yf=0.55, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S13fill", (0.8, 11.5, 3.0), (0.0, y, 2.0), power=200)
    FX.aim_all()


def s14(x):  # Also bleibt das Bild vom kleinen — two Londoners laugh in front of the print shop window
    london()
    n = x.n
    wx = LX + 0.5
    gp, lp = (LX - 0.2, 6.05, LZ), (LX + 1.35, 5.95, LZ)
    c0, c1 = (LX + 0.65, 1.9, 1.62), (LX + 0.5, 2.3, 1.64)        # level, a little wider: both faces whole
    ge = NP.make_londoner("Gent", 0, gp, toward(gp, c1, 25), face="laugh")
    la = NP.make_londoner("Lady", 1, lp, toward(lp, c1, -25), face="smile")
    NP.act(ge, 1, n, seed=22, look=False, idle=False, changes=[(x.f(0.55), "excited")])
    NP.act(la, 1, n, seed=23, look=False, idle=False, changes=[(x.f(0.3), "laugh")])
    NP.point_at(ge, x.f(0.2), side="L", up=30, out=70, hold_to=x.f(0.6))   # points back at the window
    NP.laugh_back(ge, x.f(0.6), n, amp=8, arms=False)
    NP.laugh_back(la, x.f(0.3), n, amp=10)
    wo = NP.make_londoner("Wkr", 3, (LX + 2.9, 6.4, LZ), D(150), face="curious")
    NP.act(wo, 1, n, seed=24, look=False, changes=[(x.f(0.6), "smile")])
    wo.pose(1, neck=(-6, 0, 0))
    lens = 27
    head = face(gp, 1.04)
    look = (wx + 0.05, 6.4)
    keys = [ck(1, c0, head, lens, yf=0.55, look=look), ck(n, c1, head, lens, yf=0.55, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S14fill", (LX + 0.6, 3.4, 2.6), (LX + 0.5, 6.0, 1.7), power=160)
    FX.aim_all()


def s15(x):  # Napoleon hängen. — the printer hangs the big framed caricature in the shop window
    london()
    n = x.n
    # 15.12.: the printer stands BESIDE the frame, three-quarter to us (face free: only the arm on the frame's
    # side goes up); the frame hangs high, above the subtitle line
    p = (LX - 0.5, 6.45, LZ)
    c0, c1 = (LX + 0.25, 3.2, 1.85), (LX + 0.1, 3.5, 1.85)
    fr = NP.framed("S15_frame", s=0.75)
    fh = x.f(0.35)
    nail = (LX + 0.6, 7.1, 2.78)
    key(fr, 1, loc=(LX + 0.5, 6.9, 2.55))
    key(fr, fh, loc=nail)
    smooth(fr)
    r0 = between(p, nail, c1, 0.55)
    pr = NP.make_printer(p, r0, face="determined")
    NP.act(pr, 1, n, seed=25, look=False, idle=False, changes=[(fh + 4, "smile")])
    pr.pose(1, armL=(-150, 0, 22), armR=(-12, 0, -4), neck=(-8, 0, 12))
    pr.pose(fh, armL=(-160, 0, 22), neck=(-10, 0, 16))
    pr.pose(fh + 10, armL=(-20, 0, 4), neck=(0, 0, 0))            # the arm comes down over 0.33 s
    K.turn(pr, fh + 8, fh + 18, r0, toward(p, c1, 20), loc=p)
    NP.present(pr, fh + 20, side="L", hold_to=n)
    ge = NP.make_londoner("Gent", 0, (LX + 2.2, 6.0, LZ), D(-150), face="curious")
    NP.act(ge, 1, n, seed=26, look=False, changes=[(fh + 4, "laugh")])
    K.laugh([ge], fh + 4, n, seed=6)
    lens = 28
    head = face(p, 1.06)
    look = (LX - 0.1, 6.8)
    keys = [ck(1, c0, head, lens, yf=0.53, look=look), ck(n, c1, head, lens, yf=0.56, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S15fill", (LX + 0.4, 4.4, 2.8), (LX + 0.3, 6.8, 1.9), power=70)
    FX.aim_all()


def island_doctor(n, seed=27, face_="neutral", changes=(), idle=True):
    tx, ty, _ = W.TABLE
    p = (tx - 0.1, ty + 1.15, GZ)
    do = NP.make_doctor(p, 0.0, face=face_)
    NP.act(do, 1, n, seed=seed, look=False, changes=changes, idle=idle)
    return do, p


def s16(x):  # Nach seinem Tod misst ihn sein Arzt. — the doctor lays the rod along the coat on the table
    indoor(W.LOC_ISLAND, "island")
    n = x.n
    tx, ty, _ = W.TABLE
    do, p = island_doctor(n, seed=27, face_="worried", changes=[(x.f(0.55), "determined")], idle=False)
    rd = NP.rod("S16_rod", W.ROD_FR)
    fl = x.f(0.45)
    z0, z1 = W.TABLE_Z + 0.32, W.TABLE_Z + 0.036
    key(rd, 1, loc=(tx - 1.0, ty + 0.78, z0), rot=(0, D(90), 0))
    key(rd, fl, loc=(tx - 1.0, ty + 0.62, z1), rot=(0, D(90), 0))
    smooth(rd)
    do.pose(1, armL=(-46, 0, 10), armR=(-46, 0, -10), neck=(16, 0, 0))
    key(do.hips, 1, rot=(D(10), 0, 0))
    do.pose(fl, armL=(-36, 0, 8), armR=(-36, 0, -8), neck=(22, 0, 0))
    key(do.hips, fl, rot=(D(18), 0, 0))
    do.pose(x.f(0.7), armL=(-20, 0, 4), armR=(-46, 0, -20), neck=(8, 0, 0))
    key(do.hips, x.f(0.7), rot=(D(8), 0, 0))
    NP.show_finger(do, x.f(0.68), "R")
    c0, c1 = (tx + 0.5, -1.2, 2.3), (tx + 0.4, -0.7, 2.3)
    lens = 30
    keys = [ck(1, c0, face(p, do.s), lens, yf=0.68), ck(n, c1, face(p, do.s), lens, yf=0.68)]
    cam(x, keys)
    fill("S16fill", (tx + 0.4, -0.6, 2.8), (tx, ty + 0.6, 1.4), power=200)
    FX.aim_all()


def s17(x):  # Fünf Fuß und zwei Zoll, — the doctor writes in his notebook, "5 FUSS 2 ZOLL"
    indoor(W.LOC_ISLAND, "island")
    n = x.n
    tx, ty, _ = W.TABLE
    do, p = island_doctor(n, seed=28, face_="determined", changes=[(x.f(0.5), "talk"), (x.f(0.8), "neutral")])
    nb = NP.notebook("S17_note")
    hold_front(do, nb, "L", -62, (-0.36, 0.0, -0.86), f=1, armz=-26, tilt=45)
    qu = NP.quill("S17_quill")
    hold(do, qu, "R", loc=(0.0, -0.1, -0.8), rot=(D(40), 0, 0))
    NP.write(do, 1, n, side="R", base=(-58, 0, 30), every=4)
    do.pose(1, neck=(14, 0, 8))
    do.pose(x.f(0.55), neck=(0, 0, 0))                            # looks up at us
    rd = NP.rod("S17_rod", W.ROD_FR)
    rd.location = (tx - 1.0, ty + 0.62, W.TABLE_Z + 0.036)
    rd.rotation_euler = (0, D(90), 0)
    ff = x.fw("Fünf", d=0.25)
    FX.say(None, "5 FUSS 2 ZOLL", ff, anchor=(p[0] + 0.08, p[1] - 0.2, 2.3), size=0.14, hold=n, tilt=-4,
           col="#7A2A2A")
    c0, c1 = (tx + 0.85, 0.15, 2.0), (tx + 0.7, 0.4, 2.0)
    lens = 32
    keys = [ck(1, c0, face(p, do.s), lens, yf=0.62), ck(n, c1, face(p, do.s), lens, yf=0.62)]
    cam(x, keys)
    fill("S17fill", (tx + 0.6, 0.4, 2.6), (p[0], p[1], 1.6), power=200)
    FX.aim_all()


def s18(x):  # das sind alte Längenmaße. — the doctor holds up the old rod with its foot and inch ticks
    indoor(W.LOC_ISLAND, "island")
    n = x.n
    tx, ty, _ = W.TABLE
    do, p = island_doctor(n, seed=29, face_="neutral", changes=[(x.f(0.3), "talk"), (x.f(0.75), "smile")])
    rd = NP.rod("S18_rod", W.ROD_FR)
    NP.hold_rod(do, rd, "R", -50, 0.95, f=1)
    do.pose(x.f(0.3), armR=(-52, 0, 0))
    do.pose(n, armR=(-52, 0, 0))
    NP.point_at(do, x.f(0.35), side="L", up=-10, out=-38, hold_to=n)
    K.talk(do, x.f(0.3), n, faces=("talk", "smile"), every=8, amp=4, seed=3)
    c0, c1 = (tx - 0.2, -0.2, 1.75), (tx - 0.35, 0.15, 1.75)
    lens = 30
    look = (p[0] - 0.4, p[1])
    keys = [ck(1, c0, face(p, do.s), lens, yf=0.64, look=look), ck(n, c1, face(p, do.s), lens, yf=0.64, look=look)]
    cam(x, keys)
    fill("S18fill", (tx - 0.2, 0.4, 2.4), (p[0] - 0.3, p[1], 1.5), power=200)
    FX.aim_all()


def wall_rods(fr=False, fr_from=None):
    """The English rod at the chalk mark (+ the French one beside it): roots at the floor."""
    cx, cy = W.CHALK
    en = NP.rod("S_rod_en", W.ROD_EN, plate_png="nk_plate_en.png")
    en.location = (cx - 0.3, 5.86, GZ - 0.02)
    out = [en]
    if fr:
        frd = NP.rod("S_rod_fr", W.ROD_FR, plate_png="nk_plate_fr.png")
        frd.location = (cx + 0.26, 5.86, GZ - 0.02)
        out.append(frd)
    return out


def cart_at_wall(n, face_="smirk", changes=(), seed=30):
    cx, cy = W.CHALK
    p = (cx - 0.95, 5.66, GZ)
    ca = NP.make_cartoonist(p, D(8), face=face_)
    NP.act(ca, 1, n, seed=seed, look=False, changes=changes)
    return ca, p


def s19(x):  # In England wären das nur — the cartoonist sets the English rod against the wall
    indoor(W.LOC_PRINT, "print")
    n = x.n
    cx, cy = W.CHALK
    ca, p = cart_at_wall(n, "determined", changes=[(x.f(0.45), "smirk")], seed=30)
    en, = wall_rods()
    fd = x.f(0.35)
    key(en, 1, loc=(cx - 0.3, 5.82, 0.24))
    key(en, fd, loc=(cx - 0.3, 5.86, GZ - 0.02))                   # set down on the floor (a knock)
    smooth(en)
    ca.pose(1, armL=(-16, 0, 8))
    ca.pose(fd, armL=(-8, 0, 6))
    ca.pose(n, armL=(-8, 0, 6))
    ca.pose(x.f(0.5), neck=(-16, 0, 26))                          # looks up at the top of the rod
    ca.pose(x.f(0.85), neck=(-4, 0, 6))
    c0, c1 = (cx - 0.7, 2.4, 1.6), (cx - 0.65, 2.9, 1.65)
    lens = 28
    look = (cx - 0.6, 5.7)
    keys = [ck(1, c0, face(p, 1.0), lens, yf=0.6, look=look), ck(n, c1, face(p, 1.0), lens, yf=0.6, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S19fill", (cx - 0.6, 3.2, 2.6), (cx - 0.6, 5.7, 1.6), power=200)
    FX.aim_all()


def s20(x):  # einen Meter siebenundfünfzig. — close: the rod's top at the chalk mark "1,57 m"
    indoor(W.LOC_PRINT, "print")
    n = x.n
    cx, cy = W.CHALK
    ca, p = cart_at_wall(n, "smirk", changes=[(x.f(0.6), "smile")], seed=31)
    wall_rods()
    ca.pose(1, armL=(-8, 0, 6), neck=(-10, 0, 22))
    ca.pose(x.f(0.55), neck=(-2, 0, 4))
    fp = x.f(0.4)
    ca.pose(fp - 6, armL=(-8, 0, 6))                              # no pointing arm: any raised arm crossed his
    ca.pose(fp, armL=(-8, 0, 6))                                  # face in this angle; he looks at the mark
    fs = x.fw("siebenundfünfzig", d=0.55)
    # 15.12.: no "1,57 m" pop: the chalk label on the wall already says it (no duplicate, like 1,68 m)
    c0, c1 = (cx - 0.4, 2.95, 1.85), (cx - 0.35, 3.15, 1.86)
    lens = 26
    look = (cx - 0.35, 5.8)
    keys = [ck(1, c0, face(p, 1.0), lens, yf=0.6, look=look), ck(n, c1, face(p, 1.0), lens, yf=0.6, look=look)]
    cam(x, keys)
    fill("S20fill", (cx - 0.4, 4.2, 2.4), (cx - 0.5, 5.7, 1.8), power=180)
    FX.aim_all()


def s21(x):  # Winzig. — the cartoonist laughs, "WINZIG!"
    indoor(W.LOC_PRINT, "print")
    n = x.n
    cx, cy = W.CHALK
    ca, p = cart_at_wall(n, "smile", changes=[(x.f(0.2), "laugh")], seed=32)
    wall_rods()
    NP.laugh_back(ca, x.f(0.2), n, amp=9)
    fw = x.fw("Winzig", d=0.3)
    FX.say(None, "WINZIG!", fw, anchor=(p[0] + 0.15, p[1] - 0.3, 2.28), size=0.2, hold=n, tilt=-6, col="#C8302A")
    c0, c1 = (cx - 0.6, 3.6, 1.85), (cx - 0.7, 3.85, 1.87)
    lens = 30
    keys = [ck(1, c0, face(p, 1.0), lens, yf=0.6), ck(n, c1, face(p, 1.0), lens, yf=0.6)]
    cam(x, keys)
    fill("S21fill", (cx - 0.6, 4.0, 2.5), (p[0], p[1], 1.7), power=180)
    FX.aim_all()


def s22(x):  # Aber in Frankreich sind Fuß und Zoll länger. — a general sets the French rod next to the English one
    indoor(W.LOC_PRINT, "print")
    n = x.n
    cx, cy = W.CHALK
    # 15.12.: the two rods side by side in the clear (nobody in front of them), the plates ENGLAND / FRANKREICH
    # high on the rods (above the subtitles), the camera closer: the French rod is clearly longer (its top above
    # the chalk line); the cartoonist reacts (shock, hands up a little, stares at the French rod)
    p = (cx - 0.78, 5.0, GZ)
    ca = NP.make_cartoonist(p, D(14), face="smirk")
    NP.act(ca, 1, n, seed=33, look=False, changes=[(x.f(0.45), "shock")])
    en, frd = wall_rods(fr=True)
    xe, xf = cx + 0.42, cx + 0.86                                 # right of the chalk text
    en.location = (xe, 5.86, GZ - 0.02)
    for rd, L in ((en, W.ROD_EN), (frd, W.ROD_FR)):
        pl = bpy.data.objects.get(f"{rd.name}_plate")
        if pl is not None:
            pl.location.z = L * (0.6 if rd is en else 0.78)          # staggered: the plates never overlap
            pl.scale = (1.1, 1.1, 1.1)
    fd = x.f(0.35)
    key(frd, 1, loc=(xf, 5.8, 0.3))
    key(frd, fd, loc=(xf, 5.86, GZ - 0.02))
    smooth(frd)
    gp = (cx + 1.75, 5.0, GZ)
    ge = NP.make_general("Gen1", 1, gp, D(-14), face="determined")
    NP.act(ge, 1, n, seed=34, look=False, changes=[(fd + 6, "proud")])
    ge.pose(1, armR=(-24, 0, -6))
    ge.pose(fd, armR=(-10, 0, -6))
    ge.pose(fd + 12, armR=(-4, 0, -4))
    ge.pose(fd + 6, neck=(-10, 0, -20))                           # looks at the two rods
    ge.pose(x.f(0.85), neck=(0, 0, 0))
    fs = x.f(0.45)
    ca.pose(fs - 10, armL=(-6, 0, 4), armR=(-6, 0, -4), neck=(0, 0, 0))
    ca.pose(fs, armL=(-16, 0, 10), armR=(-16, 0, -14), neck=(-10, 0, 26))    # shock: stares at it, arms open
    key(ca.hips, fs - 10, rot=(0, 0, 0))
    key(ca.hips, fs, rot=(D(-6), 0, 0))                           # leans back a little
    ca.pose(n, armL=(-14, 0, 9), armR=(-14, 0, -12), neck=(-8, 0, 22))
    c0, c1 = (cx + 0.35, 2.3, 1.62), (cx + 0.32, 2.5, 1.63)
    lens = 20
    head = face(p, 1.0)
    look = (cx + 0.4, 5.7)
    keys = [ck(1, c0, head, lens, yf=0.6, look=look), ck(n, c1, head, lens, yf=0.6, look=look)]
    cam(x, keys)
    fill("S22fill", (cx, 3.8, 2.6), (cx, 5.7, 1.5), power=110)
    FX.aim_all()


def napo_at_board(n, face_="proud", changes=(), seed=35):
    p = W.MEASURE_SPOT
    na = NP.make_napoleon(p, 0.0, face=face_, hat=False)
    NP.act(na, 1, n, seed=seed, look=False, changes=changes)
    return na, p


HEAD_TOP = GZ + 2.04 * SN          # top of Napoleon's hair (where the head slider rests)


def s23(x):  # Napoleon ist also — Napoleon walks to the measuring board and stands straight
    paris()
    n = x.n
    p0, p1 = (W.MEASURE_SPOT[0] + 1.5, W.MEASURE_SPOT[1] + 0.1, GZ), W.MEASURE_SPOT
    fstop = x.f(0.62)
    na = NP.make_napoleon(p0, LR(p0[:2], p1[:2]), face="determined", hat=False)
    na.walk(1, fstop, p0, p1, step_frames=10)
    K.turn(na, fstop, fstop + 8, LR(p0[:2], p1[:2]), 0.0, loc=p1)
    NP.act(na, fstop, n, seed=36, look=False, changes=[(fstop + 6, "proud")])
    NP.stand_tall(na, fstop + 8, hold_to=n)
    mx, my = W.MEASURE
    slider("S23_slider", (mx, my - 0.1), 2.45)
    c0, c1 = (mx - 0.9, my - 4.4, 2.0), (mx - 0.6, my - 3.9, 2.0)  # at head-top height: the scale reads true
    lens = 28
    head = face(p1, SN)
    look = (mx + 0.25, my - 0.4)
    keys = [ck(1, c0, face(p0, SN), lens, yf=0.6, look=look), ck(n, c1, head, lens, yf=0.6, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S23fill", (mx + 1.0, my - 3.2, 2.6), (mx + 0.5, my - 0.4, 1.8), power=180)
    FX.aim_all()


def s24(x):  # einen Meter achtundsechzig groß, — he lowers the head slider onto his head: "1,68 m"
    paris()
    n = x.n
    na, p = napo_at_board(n, "determined", changes=[(x.f(0.45), "proud")], seed=37)
    mx, my = W.MEASURE
    fl = x.f(0.3)
    sl = slider("S24_slider", (mx, my - 0.1), 2.45)
    key(sl, 1, loc=(mx, my - 0.1, 2.45))
    key(sl, fl, loc=(mx, my - 0.1, HEAD_TOP + 0.03))
    smooth(sl)
    na.pose(1, armL=(-160, -22, 0))                               # pushes the slider down onto his head
    na.pose(fl, armL=(-170, -22, 0))
    na.pose(fl + 7, armL=(2, 0, 2))
    NP.stand_tall(na, fl + 8, hold_to=n)
    na.pose(fl + 8, neck=(-5, 0, 0))                              # chin up
    fa = x.fw("achtundsechzig", d=0.3)
    # the only "1,68 m": on the board itself, between its 1,60 and 1,70 marks, next to the slider on his head
    FX.say(None, "1,68 m", fa, anchor=(mx - 0.06, my - 0.42, HEAD_TOP - 0.06), size=0.14, hold=n, tilt=0,
           col="#C8302A")
    c0, c1 = (mx + 0.2, my - 3.2, 2.0), (mx + 0.15, my - 2.85, 2.0)
    lens = 30
    look = (mx + 0.3, my - 0.3)
    keys = [ck(1, c0, face(p, SN), lens, yf=0.6, look=look), ck(n, c1, face(p, SN), lens, yf=0.6, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S24fill", (mx + 0.3, my - 2.4, 2.6), (p[0], p[1], 1.8), power=90)
    FX.aim_all()


def frenchman_steps_in(n, fstop, seed=38, face_="smile"):
    p1 = W.MEASURE_SPOT2
    p0 = (p1[0] - 1.25, p1[1] - 0.6, GZ)
    fr = NP.make_frenchman(p0, LR(p0[:2], p1[:2]), face=face_)
    if fstop > 1:
        fr.walk(1, fstop, p0, p1, step_frames=10)
        K.turn(fr, fstop, fstop + 8, LR(p0[:2], p1[:2]), 0.0, loc=p1)
        NP.act(fr, fstop, n, seed=seed, look=False)
    else:
        fr.root.location = p1
        fr.root.rotation_euler = (0, 0, 0.0)
        NP.act(fr, 1, n, seed=seed, look=False)
    return fr, p1


def s25(x):  # sogar etwas größer als ein normaler — an ordinary Frenchman steps to the board: a little smaller
    paris()
    n = x.n
    na, p = napo_at_board(n, "proud", changes=[(x.f(0.7), "smirk")], seed=39)
    mx, my = W.MEASURE
    slider("S25_slider", (mx, my - 0.1), HEAD_TOP + 0.03)
    NP.stand_tall(na, 1, hold_to=n)
    fstop = x.f(0.55)
    fr, fp = frenchman_steps_in(n, fstop, seed=40)
    NP.stand_tall(fr, fstop + 8, hold_to=n)
    na.pose(x.f(0.6), neck=(4, 0, -22))                           # a glance down at him
    c0, c1 = (mx - 0.1, my - 4.1, 1.98), (mx - 0.05, my - 3.7, 1.98)   # at head height: the difference reads
    lens = 28
    head = mid(face(p, SN), face(fp, NP.FRA_S))
    look = (mx, my - 0.4)
    keys = [ck(1, c0, head, lens, yf=0.6, look=look), ck(n, c1, head, lens, yf=0.6, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S25fill", (mx, my - 3.0, 2.6), (mx, my - 0.4, 1.8), power=180)
    FX.aim_all()


def s26(x):  # Franzose damals, — the two look at each other, the Frenchman shrugs, Napoleon smirks
    paris()
    n = x.n
    na, p = napo_at_board(n, "smirk", changes=[(x.f(0.6), "smile")], seed=41)
    mx, my = W.MEASURE
    slider("S26_slider", (mx, my - 0.1), HEAD_TOP + 0.03)
    fr, fp = frenchman_steps_in(n, 0, seed=42, face_="smile")
    na.pose(1, neck=(4, 0, -26))
    na.pose(x.f(0.7), neck=(0, 0, -8))
    fr.pose(1, neck=(-6, 0, 24))
    # a two-arm shrug that stays clear of Napoleon (his left arm, on Napoleon's side, opens less)
    fs = x.f(0.3)
    fr.pose(fs - 8, armL=(-8, 0, 4), armR=(-8, 0, -4))
    fr.pose(fs, armL=(-72, 0, 10), armR=(-40, 0, -50), neck=(-2, 10, 14))
    key(fr.hips, fs - 8, loc=(0, 0, 0.72 * fr.s))
    key(fr.hips, fs, loc=(0, 0, 0.74 * fr.s))
    fr.pose(fs + 14, armL=(-70, 0, 10), armR=(-38, 0, -48), neck=(0, 8, 10))
    key(fr.hips, fs + 14, loc=(0, 0, 0.72 * fr.s))
    c0, c1 = (mx - 0.15, my - 3.6, 1.96), (mx - 0.22, my - 3.35, 1.96)    # wider: both faces whole
    lens = 25
    head = mid(face(p, SN), face(fp, NP.FRA_S))
    look = (mx - 0.2, my - 0.4)
    keys = [ck(1, c0, head, lens, yf=0.6, look=look), ck(n, c1, head, lens, yf=0.6, look=look)]
    clear(keys, look)
    cam(x, keys)
    fill("S26fill", (mx, my - 2.2, 2.4), (mx, my - 0.4, 1.8), power=90)
    FX.aim_all()


END_P = (1.7, W.ENTRY[1], W.ENTRY[2])  # 15.12.: the ending stands in front of the pavilion's window bay (x = 2), not
                                      # the dark door: seen from the south-west the palace (windows, columns) is
                                      # behind him instead of a flat brown wall


def end_guards(c, n, seed, salute_at=None):
    """Two guards a little behind Napoleon at END_P, turned towards the camera c (whole, readable)."""
    out = []
    for k, (dx, dy) in enumerate(((-1.15, 0.8), (1.25, 0.55))):
        gp = (END_P[0] + dx, END_P[1] + dy, END_P[2])
        g = NP.make_guard(f"G{k}", k, gp, toward(gp, c, 0), face="neutral")
        NP.act(g, 1, n, seed=seed + k, look=False)
        if salute_at:
            NP.salute(g, salute_at + 3 * k, hold_to=n)
        out.append(g)
    return out


def s27(x):  # und wie er Kaiser wurde, hörst du — Napoleon puts the golden laurel wreath on his head, "KAISER"
    paris()
    n = x.n
    p = END_P
    c0, c1 = (0.45, 15.7, 2.05), (0.6, 16.1, 2.1)
    na = NP.make_napoleon(p, toward(p, c1, -4), face="determined", hat=False)
    fw_ = x.f(0.4)
    NP.act(na, 1, n, seed=43, look=False, changes=[(fw_ + 4, "proud")])
    wr = NP.wreath("S27_wreath", r=0.38)
    top = p[2] + 2.04 * SN
    fwd = C.look_rot(p[:2], c1[:2])
    key(wr, 1, loc=(p[0] + 0.42 * math.sin(fwd), p[1] - 0.42 * math.cos(fwd), top + 0.06))
    key(wr, fw_, loc=(p[0], p[1], top - 0.04))
    smooth(wr)
    na.pose(1, armL=(-150, -18, 0), armR=(-150, 18, 0), neck=(-6, 0, 0))
    na.pose(fw_, armL=(-162, -20, 0), armR=(-162, 20, 0))
    na.pose(fw_ + 3, armL=(-160, -20, 0), armR=(-160, 20, 0))     # lets go of the wreath ...
    na.pose(fw_ + 9, armL=(-80, -6, 0), armR=(-80, 6, 0))       # ... down in front of him (no wide swing)
    na.pose(fw_ + 15, armL=(-8, 0, 4), armR=(-8, 0, -4), neck=(-4, 0, 0))   # ... arms down over 0.4 s
    NP.hand_in_coat(na, fw_ + 22, hold_to=n)
    end_guards(c1, n, seed=44, salute_at=fw_ + 2)
    fk = x.fw("Kaiser", d=0.45)
    FX.say(None, "KAISER", fk, anchor=(p[0], p[1] - 0.5, 2.95), size=0.3, hold=n, tilt=-5, col="#D8A838")
    FX.sparkles((p[0], p[1], top + 0.1), fw_, n=10, spread=0.5)
    lens = 26
    keys = [ck(1, c0, face(p, SN), lens, yf=0.6), ck(n, c1, face(p, SN), lens, yf=0.6)]
    clear(keys, p)
    cam(x, keys)
    fill("S27fill", (0.9, 16.6, 3.0), (p[0], p[1], 2.2), power=180)
    FX.aim_all()


def s28(x):  # in unserer Folge über Napoleon, — Napoleon presents the palace with an open hand
    paris()
    n = x.n
    p = END_P
    c0, c1 = (0.75, 16.3, 2.15), (0.85, 16.55, 2.15)
    na = NP.make_napoleon(p, toward(p, c1, -16), face="smile")
    NP.act(na, 1, n, seed=45, look=False, changes=[(x.f(0.6), "proud")])
    NP.hands_back(na, 1)
    na.pose(1, armR=(-10, 0, -4))
    # an open-hand gesture out to the side towards the palace (enno 15.12.: never point straight into the lens)
    NP.present(na, x.f(0.2), side="R", hold_to=n)
    na.pose(x.f(0.2), neck=(-2, 0, 12))
    end_guards(c1, n, seed=46)
    lens = 28
    keys = [ck(1, c0, face(p, SN), lens, yf=0.62), ck(n, c1, face(p, SN), lens, yf=0.62)]
    clear(keys, p)
    cam(x, keys)
    fill("S28fill", (1.0, 17.0, 3.0), (p[0], p[1], 2.2), power=180)
    FX.aim_all()


def s29(x):  # Link in der Bio. — Napoleon, hand in his coat, proud, the palace behind; the camera rises
    paris()
    n = x.n
    p = END_P
    c0, c1 = (0.3, 15.6, 1.55), (0.55, 16.1, 2.8)
    na = NP.make_napoleon(p, toward(p, c1, -10), face="proud")
    NP.act(na, 1, n, seed=47, look=False, changes=[(x.f(0.5), "smile")])
    NP.hand_in_coat(na, 1, hold_to=n)
    na.pose(x.f(0.4), neck=(-6, 0, 4))
    end_guards(c1, n, seed=48)
    lens = 26
    keys = [ck(1, c0, face(p, SN), lens, yf=0.6), ck(n, c1, face(p, SN), lens, yf=0.6)]
    clear(keys, p)
    cam(x, keys)
    fill("S29fill", (0.9, 16.4, 3.0), (p[0], p[1], 2.2), power=180)
    FX.aim_all()


def _held(fn):
    def w(x):
        res = fn(x)
        hold_start()
        bpy.context.scene.frame_set(1)
        return res
    return w


SHOTS = [f if i == 0 else _held(f) for i, f in enumerate(K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16,
                                       s17, s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29],
                                  no_stop_cut=True))]          # s01 = the globe (its own curves, untouched)
