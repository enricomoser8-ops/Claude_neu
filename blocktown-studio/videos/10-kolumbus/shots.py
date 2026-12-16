"""10-kolumbus: "Kolumbus wollte nie beweisen, dass die Erde rund ist" (the flat-earth story about Kolumbus was
invented by a writer in 1828; educated people knew since the old Greeks that the earth is a ball; the real quarrel:
Kolumbus calculated the earth far too small, about 4,000 km to Asia instead of almost 20,000 km; an unknown
continent saved him). World: tools/blender/lib/kolumbus1492.py, characters: tools/blender/lib/kolumbus_people.py,
textures: tools/textures/make_textures_kolumbus.py.

Shot list (placeholder timing 3.46 words/s, timing.json 44.6 s; re-run cue_timing.py on the real voice):
 1  Kolumbus wollte nie beweisen, dass die    globe hook: Spain and the Atlantic, SPANIEN, the KOLUMBUS pin
    Erde rund ist. Obwohl das jeder erzählt.  (Palos), the dive
 2  Denn in vielen Büchern                    the dive goes on: straight down onto the plaza, tilt onto the student
                                              at the book stall who points at the big open book
 3  halten ihn die Gelehrten in Spanien       the book close: the picture of scholars laughing at Kolumbus, the
                                              student laughs and points at it
 4  für verrückt.                             the hall: three scholars laugh at Kolumbus (over his shoulder)
 5  Für sie ist die Erde eine Scheibe.        a scholar lifts a flat disc beside his head, "SCHEIBE?"
 6  Das hat aber ein Schriftsteller erfunden, 1828: the writer at his standing desk writes eagerly, grins at us
 7  vor fast zweihundert Jahren.              he throws finished pages onto the pile, "1828"
 8  Gebildete Leute wissen seit den           the hall: the scholars nod knowingly, one turns the globe
 9  alten Griechen, dass die Erde             the Greek terrace: the old Greek explains to a young Greek
10  eine Kugel ist.                           the old Greek lifts a ball, "KUGEL"
11  Auch Kolumbus.                            Kolumbus on the quay turns a globe, the caravel behind him
12  Der Streit geht um etwas anderes.         the hall: Kolumbus argues across the table, the scholars object
13  Kolumbus will nach Westen segeln,         at the sea chart: Kolumbus presents, a ship model sails west
14  bis nach Asien.                           the ship model reaches ASIEN, Kolumbus points at it
15  Er rechnet die Erde viel zu klein.        Kolumbus holds up a globe: it shrinks in his hand, "ZU KLEIN"
16  Für ihn sind es nur gut                   Kolumbus at the chart, confident, points at the short way
17  viertausend Kilometer.                    the short red arrow draws west (his finger follows), "4.000 KM"
18  Die Gelehrten halten das für Unsinn.      the scholars shake their heads and wave it off
19  Aber sie haben recht.                     a scholar taps the chart (the wide ocean), firm
20  Bis Asien sind es fast zwanzigtausend     the long blue arrow across the whole ocean, "20.000 KM", Kolumbus
    Kilometer.                                worried
21  Sein Essen hätte                          the hold: a sailor lifts a barrel lid: almost empty
22  nie gereicht.                             a sailor beside the limp empty bread sack shrugs (both arms)
23  Ihn rettet ein ganzer Erdteil,            the lookout in the crow's nest points, the camera swings round:
                                              a long green coast
24  von dem in Europa keiner weiß.            Kolumbus on deck with his map looks back at the land, puzzled
25  Amerika.                                  the caravel sails towards the coast, the crew cheers, "AMERIKA"
26  Kolumbus hat sich also verrechnet         on the beach: Kolumbus looks at his map, scratches his head
27  und Glück gehabt,                         he laughs, relieved; two sailors cheer behind him
28  und warum er bis zu seinem Tod dachte,    he holds up his map proudly, the caravel in the bay
29  er sei in Asien,                          he taps ASIEN on his map, "ASIEN?"
30  hörst du in unserer Folge                 he waves us over (arm out to the side, past the lens)
31  über die Entdeckung Amerikas, Link in     he presents the land, the camera rises over the beach; he stays in
    der Bio.                                  frame to the end
Respectful and harmless: no flags, no crosses on the sails, no weapons, no natives (the beach is empty), nobody is
hurt; the scholars laugh but nobody is mocked cruelly.
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import globe as G
from lib import kolumbus_people as KP
from lib import kolumbus1492 as W
from lib.core import key, smooth, linear, empty, mat, box, cylinder, sphere, key_visible
from lib.rig import hold
from lib.tex import decal

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {1: 0.9, 3: 0.7, 5: 0.75, 7: 0.75, 10: 0.7, 15: 0.75, 17: 0.8, 20: 0.85, 23: 0.8, 25: 0.6, 29: 0.7,
            31: 0.6}
CHECK_OK = {1: ["NO_FACE"],                     # the globe
            2: ["NO_FACE"],                     # the fall from the sky onto the plaza (the face comes at the end)
            3: ["NO_FACE"],                     # the book close (the student at the edge)
            4: ["BACK"],                        # over Kolumbus' shoulder: the scholars laugh at him
            23: ["BACK", "NO_FACE"],            # the camera swings behind the lookout to reveal the coast
            25: ["NO_FACE", "BACK"]}            # the caravel sails to the coast (the crew is small, from behind)
LR = C.look_rot
GZ = W.GZ
HX, SX, GRX, HOLDX, IX = W.HX, W.SX, W.GRX, W.HOLDX, W.IX
KS = KP.KOL_S
TX, TY = W.TABLE
CH = W.CHART
BY, BZ = W.BEACH_Y, W.BEACH_Z
SEA_SHIP = (IX, -70.0)                  # the sea caravel in shots 23 / 24 (bow north, towards the coast)
SEA_ROT = D(180)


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
    ("Kolumbus wollte", 0.0),                   # 1  globe hook
    ("Denn", 0.15),                             # 2  the fall onto the plaza
    ("die Gelehrten", -0.03),                   # 3  the book picture
    ("für verrückt", -0.09),                    # 4  the scholars laugh
    ("Für sie", 0.3),                           # 5  SCHEIBE?
    ("Das hat aber", 0.25),                     # 6  the writer
    ("vor fast", -0.2),                         # 7  1828
    ("Gebildete", 0.2),                         # 8  the scholars know
    ("alten Griechen", -0.05),                  # 9  the Greek terrace
    ("eine Kugel", -0.15),                      # 10 KUGEL
    ("Auch Kolumbus", 0.14),                    # 11 Kolumbus with the globe
    ("Streit", 0.26),                           # 12 the quarrel
    ("Kolumbus will", -0.04),                   # 13 the ship model sails west
    ("bis nach Asien", -0.16),                  # 14 ASIEN
    ("rechnet", 0.09),                          # 15 ZU KLEIN
    ("Für ihn", -0.05),                         # 16 confident
    ("viertausend", -0.2),                      # 17 4.000 KM
    ("Die Gelehrten halten", 0.2),              # 18 Unsinn
    ("Aber sie", 0.2),                          # 19 sie haben recht
    ("Bis Asien", 0.25),                        # 20 20.000 KM
    ("Sein Essen", -0.55),                      # 21 the barrel
    ("nie gereicht", -0.05),                    # 22 the bread sack
    ("Ihn rettet", 0.26),                       # 23 the lookout
    ("von dem", 0.0),                           # 24 Kolumbus on deck
    ("Amerika", -0.1),                          # 25 AMERIKA
    ("hat sich", 0.2),                          # 26 scratches his head
    ("und Glück", 0.1),                         # 27 relieved
    ("und warum", 0.25),                        # 28 the map, proudly
    ("er sei", -0.1),                           # 29 ASIEN?
    ("hörst du", 0.15),                         # 30 waves us over
    ("Entdeckung", 0.2),                        # 31 the land
]


# ------------------------------------------------------------------------------ helpers
def town(m="town"):
    W.mood(m)
    K.only(W.LOC_TOWN)


def indoor(loc, m):
    W.mood(m)
    K.only(loc)


def isle(m="tropic"):
    W.mood(m)
    K.only(W.LOC_ISLE)


def cam(x, keys, ease=True, hh=0.02):
    """Camera path + a light hand-held float (the camera never stands still)."""
    c, t = K.cam_path(x, keys, ease=ease)
    if hh:
        K.handheld(t, x.n, amp=hh)
    return c, t


def fill(name, src, dst, power=220):
    K.fill_light(name, src, dst, power=power, size=3.0)


def toward(src, dst, deg=0.0):
    """rot_z for something at src to face dst, turned by deg (positive: its front turns towards +X when it faces
    -Y)."""
    return LR(src[:2], dst[:2]) + D(deg)


def face(loc, s):
    """World point of the face centre of a character standing at loc (loc z = feet)."""
    return (loc[0], loc[1], loc[2] + 1.73 * s)


def mid(*ps):
    return tuple(sum(c) / len(ps) for c in zip(*ps))


def along(p0, p1, t):
    t = max(0.0, min(1.0, t))
    return tuple(a + (b - a) * t for a, b in zip(p0, p1))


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


def clear(keys, target, keep=(), margin=0.6):
    """Hides the trees / stalls / crates / chairs standing near the line camera -> subject (all camera keys)."""
    W._lists()
    tx, ty = target[0], target[1]
    out = []
    for nm, px, py, rad in W.NEAR:
        if nm in keep:
            continue
        for k in keys:
            cx, cy = k[1][0], k[1][1]
            dx, dy = tx - cx, ty - cy
            L2 = dx * dx + dy * dy
            if L2 < 1e-6:
                continue
            t = ((px - cx) * dx + (py - cy) * dy) / L2
            if t < -0.05 or t > 1.0:
                continue
            if math.hypot(px - (cx + t * dx), py - (cy + t * dy)) < rad + margin:
                out.append(nm)
                break
    K.hide(*out)
    return out


def show(obs, f, on=True):
    for ob in obs:
        key_visible(ob, 0, not on)
        key_visible(ob, max(1, f), on)


def hand_at(loc, rz, S, side, a, b, ext=0.0):
    """World point of the hand (+ ext metres further along the arm) of a character standing at loc, turned by rz,
    arm pose (a, 0, b) in degrees (kit convention: a < 0 forward, b > 0 outwards for L / inwards for R)."""
    sx = 1.0 if side == "L" else -1.0
    L = 0.74 * S + ext
    ar, br = D(a), D(b)
    vx, vy, vz = -L * math.sin(ar) * math.sin(br), L * math.sin(ar) * math.cos(br), -L * math.cos(ar)
    lx, ly, lz = sx * 0.555 * S + vx, vy, 1.42 * S + vz
    c, s = math.cos(rz), math.sin(rz)
    return (loc[0] + lx * c - ly * s, loc[1] + lx * s + ly * c, loc[2] + lz)


def arm_to(loc, rz, S, side, tgt):
    """Arm angles (a, b) that point the arm of a character (at loc, turned by rz) straight at the world point tgt."""
    sx = 1.0 if side == "L" else -1.0
    c, s = math.cos(rz), math.sin(rz)
    wx, wy = loc[0] + sx * 0.555 * S * c, loc[1] + sx * 0.555 * S * s
    vx, vy, vz = tgt[0] - wx, tgt[1] - wy, tgt[2] - (loc[2] + 1.42 * S)
    lx, ly = vx * c + vy * s, -vx * s + vy * c
    L = math.sqrt(lx * lx + ly * ly + vz * vz) or 1.0
    dx, dy, dz = lx / L, ly / L, vz / L
    a = -math.degrees(math.acos(max(-1.0, min(1.0, -dz))))
    sa = math.sin(D(a))
    b = 0.0 if abs(sa) < 1e-4 else math.degrees(math.atan2(-dx / sa, dy / sa))
    return a, b


def point_to(ch, loc, rz, side, tgt, f, finger=True, ramp=6):
    """Points the arm at a world point from frame f (raised over `ramp` frames)."""
    a, b = arm_to(loc, rz, ch.s, side, tgt)
    ch.pose(f - ramp, **{"arm" + side: (-24, 0, 6 if side == "L" else -6)})
    ch.pose(f, **{"arm" + side: (a, 0, b)})
    if finger:
        KP.show_finger(ch, f - ramp + 2, side)
    return a, b


def pulse(ob, f, k=1.18):
    key(ob, f - 1, scale=(1.0, 1.0, 1.0))
    key(ob, f + 3, scale=(k, k, k))
    key(ob, f + 8, scale=(1.0, 1.0, 1.0))


def chart_pt(u, v, dy=0.0):
    """World point on the sea chart: u, v in metres from its centre (u > 0 east = right), dy towards the room."""
    return (CH[0] + u, CH[1] - dy, CH[2] + v)


PORT_U, ROUTE_V, ASIA_U = 1.06, 0.12, -0.95


def arrow(name, u0, u1, v, col, f0, f1):
    """An arrow drawn on the chart from u0 (the port) westwards to u1 between f0 and f1: the shaft grows (a decal
    scaled from its right end) and the head (its tip = the arrow's end) moves with it. Hidden before f0."""
    piv = empty(f"{name}_piv", chart_pt(u0, v, 0.012))
    sh = decal(f"{name}_shaft", f"ko_arrow_{col}.png", (1.0, 0.1), (-0.5, 0, 0), piv, rough=0.6)
    hp = empty(f"{name}_hpiv", chart_pt(u0, v, 0.016))
    hd = decal(f"{name}_head", f"ko_arrowhead_{col}.png", (0.2, 0.2), (0.1, 0, 0), hp, rough=0.6)
    L = max(0.05, (u0 - u1) - 0.12)
    key(piv, f0, scale=(0.02, 1.0, 1.0))
    key(piv, f1, scale=(L, 1.0, 1.0))
    key(hp, f0, loc=chart_pt(u0 - 0.14, v, 0.016))
    key(hp, f1, loc=chart_pt(u1, v, 0.016))
    linear(piv)
    linear(hp)
    show([sh, hd], f0)
    return piv, hp


def arrow_tip(u0, u1, v, f0, f1, f):
    t = max(0.0, min(1.0, (f - f0) / float(max(1, f1 - f0))))
    return chart_pt(u0 - 0.14 + (u1 - (u0 - 0.14)) * t, v, 0.016)


def chart_ship(name, u0, u1, f0, f1):
    """The little caravel model on the chart sails west along the dashed route from u0 to u1."""
    sm = KP.ship_model(name, s=1.8)
    z = ROUTE_V + 0.08
    key(sm, 1, loc=chart_pt(u0, z, 0.05))
    key(sm, f0, loc=chart_pt(u0, z, 0.05))
    key(sm, f1, loc=chart_pt(u1, z, 0.05))
    smooth(sm)
    return sm


def scholars(n, faces=("smile", "smirk", "neutral"), ks=(0, 1, 3), seed=20, look_at=(HX - 2.2, -3.0)):
    """The three scholars behind the long table (north side), turned towards look_at."""
    out = []
    for k, dx in enumerate((-1.2, 0.0, 1.2)):
        p = (TX + dx, TY + 1.9 + (0.15 if k == 1 else 0.0), GZ)
        sc = KP.make_scholar(f"Sc{k}", ks[k], p, toward(p, look_at, 0), face=faces[k])
        out.append((sc, p))
    return out


def flat_disc(name):
    """The flat earth as a painted wooden disc: blue sea, green-ochre land in the middle, a brown rim."""
    root = empty(name, (0, 0, 0))
    cylinder(f"{name}_rim", 0.36, 0.05, (0, 0, 0), mat("#7A5230", rough=0.7), root, verts=28)
    cylinder(f"{name}_sea", 0.33, 0.052, (0, 0, 0.002), mat("#2E6AAE", rough=0.4), root, verts=28)
    cylinder(f"{name}_land", 0.15, 0.054, (0.03, 0.02, 0.004), mat("#8AA858", rough=0.6), root, verts=12)
    cylinder(f"{name}_land2", 0.07, 0.054, (-0.12, -0.08, 0.004), mat("#C8A868", rough=0.6), root, verts=10)
    return root


def held_sheet(name, png, size, ch, loc, rz, side, a, b, cam_pos, f_up, f_ready=None, up=None, toward_deg=0.0,
               one_sided=True):
    """A sheet / map held up beside the head (world placement, the arm keyed to (a, 0, b)); it rises with the arm
    from chest height between f_up - 6 and f_up and faces the camera (turned by toward_deg). Returns the sheet."""
    sh = KP.sheet(name, png, size, one_sided=one_sided)
    up = size[1] / 2 - 0.04 if up is None else up
    sx = 1.0 if side == "L" else -1.0
    out = (math.cos(rz) * sx, math.sin(rz) * sx)
    hp = hand_at(loc, rz, ch.s, side, a, b)
    p1 = (hp[0] + out[0] * (size[0] / 2 - 0.06), hp[1] + out[1] * (size[0] / 2 - 0.06), hp[2] + up)
    hp0 = hand_at(loc, rz, ch.s, side, -40, b * 0.5)
    p0 = (hp0[0] + out[0] * (size[0] / 2 - 0.06), hp0[1] + out[1] * (size[0] / 2 - 0.06), hp0[2] + up)
    rzs = LR(p1[:2], cam_pos[:2]) + D(toward_deg)
    f0 = max(1, f_up - 7)
    key(sh, 1, loc=p0, rot=(0, 0, rzs))
    key(sh, f0, loc=p0, rot=(0, 0, rzs))
    key(sh, f_up, loc=p1, rot=(0, 0, rzs))
    ch.pose(1, **{"arm" + side: (-40, 0, b * 0.5)})
    ch.pose(f0, **{"arm" + side: (-40, 0, b * 0.5)})
    ch.pose(f_up, **{"arm" + side: (a, 0, b)})
    ch.pose(f_up + 40, **{"arm" + side: (a + 2, 0, b)})
    key(sh, f_up + 40, loc=(p1[0], p1[1], p1[2] + 0.01), rot=(0, 0, rzs))
    return sh, p1


def on_ship(loc_local, root_loc=SEA_SHIP, rot=SEA_ROT):
    """World point (feet on the deck) of a local deck point of the sea caravel."""
    return W.ship_world((root_loc[0], root_loc[1], W.SEA_Z), rot, (loc_local[0], loc_local[1], W.DECK_Z + GZ))


def say_pop(txt, f, anchor, size, col=None, n=None, tilt=-6):
    FX.say(None, txt, f, anchor=anchor, size=size, hold=n or 200, tilt=tilt, col=col)


# ============================================================================== shots
def s01(x):  # Kolumbus wollte nie beweisen, dass die Erde rund ist. Obwohl das jeder erzählt. — globe hook
    G.hook(x, lon=-6.0, lat=38.5, view_deg=14, label_txt="", patch="kolumbus",
           pins=[dict(text="SPANIEN", lon=-3.7, lat=40.3, dot=False, off=(0.0, 0.0), size=0.085),
                 dict(text="KOLUMBUS", lon=-6.9, lat=37.2, word="Kolumbus", dot=True, off=(0.0, 0.07))])


def s02(x):  # Denn in vielen Büchern — the dive goes on: straight down onto the plaza, tilt onto the student
    town()
    n = x.n
    lx, ly = W.LECTERN
    stp = (lx - 0.95, ly - 0.15, GZ)
    c_end = (lx + 0.35, ly - 4.6, 1.85)
    rz = toward(stp, c_end, 30)
    st = KP.make_student(stp, rz, face="curious")
    KP.act(st, 1, n, seed=2, look=False, changes=[(x.f(0.7), "smile")])
    point_to(st, stp, rz, "L", (W.BOOK[0] + 0.2, W.BOOK[1], W.BOOK[2]), x.f(0.6))
    a, b = arm_to(stp, rz, st.s, "L", (W.BOOK[0] + 0.25, W.BOOK[1], W.BOOK[2] + 0.02))
    st.pose(n, armL=(a, 0, b))
    bp = (W.STALL[0], W.STALL[1] + 0.95, GZ)                          # the bookseller behind his table
    bs = KP.make_local("Bs2", 2, bp, D(10), face="smile")
    KP.act(bs, 1, n, seed=3)
    bs.pose(x.f(0.3), armR=(-48, 0, -10))
    bs.pose(x.f(0.7), armR=(-56, 0, -14))
    wp0, wp1 = (-1.5, 5.8, GZ), (1.6, 5.6, GZ)                         # a woman crosses in front of the university
    wo = KP.make_local("Wo2", 0, wp0, D(-90), face="smile")
    wo.walk(1, n, wp0, wp1, step_frames=9)
    KP.act(wo, 1, n, seed=4, look=False, idle=False)
    mp = (7.0, 1.2, GZ)                                                # the merchant at the fruit stall
    me = KP.make_local("Me2", 1, mp, D(-60), face="talk")
    KP.act(me, 1, n, seed=5)
    me.pose(x.f(0.4), armL=(-60, 0, 20))
    keys = [(1, (lx - 0.2, ly - 1.0, 72.0), (lx - 0.2, ly + 0.4, 0.0), 24),      # straight down from the sky
            (0.5, (lx + 0.1, ly - 3.2, 10.0), (lx - 0.4, ly + 0.6, 1.0), 26),
            ck(n, c_end, face(stp, st.s), 28, yf=0.6, look=mid(stp, W.BOOK))]
    clear(keys, stp)
    cam(x, keys, hh=0.0)
    fill("S2fill", (lx + 0.6, ly - 3.0, 2.8), (lx - 0.5, ly, 1.6), power=200)
    FX.aim_all()


def s03(x):  # halten ihn die Gelehrten in Spanien — the book close: the picture of scholars laughing at Kolumbus
    town()
    n = x.n
    lx, ly = W.LECTERN
    stp = (lx - 0.72, ly - 0.42, GZ)
    pic = (W.BOOK[0] + 0.25, W.BOOK[1] - 0.016, W.BOOK[2] + 0.011)
    c0, c1 = (lx - 0.35, ly - 2.3, 1.85), (lx - 0.28, ly - 2.0, 1.82)
    rz = toward(stp, c0, 40)
    st = KP.make_student(stp, rz, face="smile")
    KP.act(st, 1, n, seed=6, look=False, idle=False, changes=[(x.f(0.35), "laugh")])
    KP.laugh_back(st, x.f(0.35), n + 20, amp=5, arms=False)
    # (PC 15.12.: the pointing arm lay between the lens and the picture and hid it all shot long; the student now
    #  only looks down at the picture and laughs, the arm stays down)
    st.pose(x.f(0.3), neck=(14, 0, 30))                                # looks down at the picture
    st.pose(n, neck=(10, 0, 26))
    fs = face(stp, st.s)
    keys = [ck(1, c0, fs, 26, yf=0.72, look=mid(fs, pic)), ck(n, c1, fs, 26, yf=0.72, look=mid(fs, pic))]
    clear(keys, pic)
    cam(x, keys)
    fill("S3fill", (lx - 0.2, ly - 1.8, 2.4), pic, power=160)
    FX.aim_all()


def s04(x):  # für verrückt. — the hall: three scholars laugh at Kolumbus (over his shoulder)
    indoor(W.LOC_HALL, "hall")
    n = x.n
    kp = (TX + 0.6, TY - 1.3, GZ)
    sc = scholars(n, faces=("laugh", "laugh", "smirk"), look_at=kp)
    ko = KP.make_kolumbus(kp, toward(kp, (TX - 0.2, TY + 1.9), 0), face="worried")
    KP.act(ko, 1, n, seed=7, look=False)
    ko.pose(x.f(0.3), neck=(0, 0, 8))
    for k, (s, p) in enumerate(sc):
        KP.act(s, 1, n, seed=8 + k, look=False, idle=False, changes=[(x.f(0.1 + 0.1 * k), "laugh")])
        KP.laugh_back(s, 2 + 3 * k, n + 20, amp=9 - k, arms=(k != 1))
    a, b = arm_to(sc[1][1], toward(sc[1][1], kp), sc[1][0].s, "L", face(kp, KS))
    sc[1][0].pose(x.f(0.15), armL=(-30, 0, 6))
    sc[1][0].pose(x.f(0.35), armL=(a, 0, b))                          # points at him while laughing
    KP.show_finger(sc[1][0], x.f(0.3), "L")
    lens = 30
    c0, c1 = (TX + 3.0, TY - 3.6, 2.05), (TX + 2.75, TY - 3.25, 2.0)
    head = face(sc[1][1], sc[1][0].s)
    lk = mid(sc[0][1], sc[1][1], sc[1][1])
    keys = [ck(1, c0, head, lens, yf=0.62, look=lk), ck(n, c1, head, lens, yf=0.62, look=lk)]
    clear(keys, sc[1][1])
    cam(x, keys)
    fill("S4fill", (TX + 0.5, TY - 2.0, 3.2), head, power=260)
    FX.aim_all()


def s05(x):  # Für sie ist die Erde eine Scheibe. — a scholar lifts a flat disc beside his head, "SCHEIBE?"
    indoor(W.LOC_HALL, "hall")
    n = x.n
    p = (HX - 5.1, 4.3, GZ)
    c0, c1 = (HX - 4.5, 0.9, 1.95), (HX - 4.6, 1.5, 1.95)
    rz = toward(p, c0, -8)
    sc = KP.make_scholar("Sc5", 1, p, rz, face="smirk")
    fs = x.fw("Scheibe", d=0.6)
    fu = max(10, min(fs - 8, x.f(0.4)))
    KP.act(sc, 1, n, seed=11, look=False, changes=[(fu - 4, "proud"), (fs, "smirk")])
    a, b = -128, 30
    dsk = flat_disc("S5_disc")
    hp1 = hand_at(p, rz, sc.s, "L", a, b)
    hp0 = hand_at(p, rz, sc.s, "L", -40, 15)
    outv = (math.cos(rz), math.sin(rz))
    p1 = (hp1[0] + outv[0] * 0.06, hp1[1] + outv[1] * 0.06, hp1[2] + 0.3)
    p0 = (hp0[0] + outv[0] * 0.06, hp0[1] + outv[1] * 0.06, hp0[2] + 0.3)
    rzd = LR(p1[:2], c0[:2])
    key(dsk, 1, loc=p0, rot=(D(70), 0, rzd))
    key(dsk, fu - 7, loc=p0, rot=(D(70), 0, rzd))
    key(dsk, fu, loc=p1, rot=(D(70), 0, rzd))
    key(dsk, n + 30, loc=(p1[0], p1[1], p1[2] + 0.02), rot=(D(70), 0, rzd + D(8)))
    sc.pose(1, armL=(-40, 0, 15))
    sc.pose(fu - 7, armL=(-40, 0, 15))
    sc.pose(fu, armL=(a, 0, b))
    sc.pose(n + 30, armL=(a + 2, 0, b))
    sc.pose(fs - 4, armR=(-20, 0, -6))
    sc.pose(fs + 4, armR=(-62, 0, -30))                              # the other hand: "of course!"
    sc.pose(fu + 2, neck=(0, 0, 0))
    K.nod(sc, fs + 2, n=1, amp=10)
    for k, (q, kk, rzq) in enumerate((((HX - 6.1, 5.6, GZ), 0, D(20)), ((HX - 3.4, 5.5, GZ), 3, D(-25)))):
        bg = KP.make_scholar(f"Sb5{k}", kk, q, rzq, face="smile")
        KP.act(bg, 1, n, seed=12 + k)
        K.nod(bg, x.f(0.5 + 0.1 * k), n=1)
    say_pop("SCHEIBE?", fs, (p1[0] - 0.5, p1[1] - 0.1, p1[2] + 0.36), 0.28, col="#2E6AAE", tilt=-5)
    head = face(p, sc.s)
    lens = 28
    keys = [ck(1, c0, head, lens, yf=0.6, look=mid(head, p1)), ck(n, c1, head, lens, yf=0.6, look=mid(head, p1))]
    clear(keys, p)
    cam(x, keys)
    fill("S5fill", (HX - 4.0, 2.0, 3.0), head, power=260)
    FX.aim_all()


def writer_at(n, face_="excited", changes=(), seed=14):
    p = (W.DESK[0], W.DESK[1] + 0.78, GZ)
    wr = KP.make_writer(p, 0.0, face=face_)
    KP.act(wr, 1, n, seed=seed, look=False, changes=changes)
    return wr, p


def s06(x):  # Das hat aber ein Schriftsteller erfunden, — 1828: the writer writes eagerly, grins at us
    indoor(W.LOC_STUDY, "study")
    n = x.n
    fe = x.fw("erfunden", d=0.7)
    wr, p = writer_at(n, "excited", changes=[(fe, "smirk")])
    q = KP.quill("S6_quill")
    hold(wr, q, "R", loc=(0.0, -0.04, -0.78), rot=(D(40), 0, D(-10)))
    KP.write(wr, 1, fe - 4, side="R", base=(-58, 0, 12), every=3)
    wr.pose(1, neck=(16, 0, 0), armL=(-50, 0, -6))                     # looks down at his page, the hand on it
    wr.pose(fe - 4, neck=(14, 0, 4))
    wr.pose(fe + 2, neck=(-4, 0, -8), armR=(-90, 0, 10))               # looks up at us, grins, the quill up
    wr.pose(n + 20, neck=(-4, 0, -10), armR=(-94, 0, 12))
    head = face(p, wr.s)
    lens = 30
    c0, c1 = (SX - 0.1, -1.7, 1.95), (SX - 0.25, -1.25, 1.9)
    keys = [ck(1, c0, head, lens, yf=0.6), ck(n, c1, head, lens, yf=0.6)]
    clear(keys, p)
    cam(x, keys)
    fill("S6fill", (SX + 0.6, -0.6, 2.6), head, power=180)
    FX.aim_all()


def s07(x):  # vor fast zweihundert Jahren. — he throws finished pages onto the pile, "1828"
    indoor(W.LOC_STUDY, "study")
    n = x.n
    wr, p = writer_at(n, "excited", changes=[(x.f(0.5), "proud")], seed=15)
    px, py = W.PAGES
    pz = W.PAGES_Z
    box("S7_pile", (0.32, 0.42, 0.1), (px, py, pz + 0.05), mat("#EEE4CC", rough=0.85))      # pages already there
    decal("S7_piletop", "ko_page.png", (0.3, 0.4), (px, py, pz + 0.102), rot=(D(-90), 0, D(4)), rough=0.8)
    rz = 0.0
    fz = x.fw("zweihundert", d=0.45)
    for k in range(4):
        f0 = 3 + k * max(6, (n - 12) // 5)
        wr.pose(f0 - 4, armL=(-60, 0, 10))
        wr.pose(f0, armL=(-104, 0, 46))                                # a flick of the arm towards the pile
        wr.pose(f0 + 5, armL=(-70, 0, 26))
        hp = hand_at(p, rz, wr.s, "L", -104, 46)
        pg = KP.sheet(f"S7_page{k}", "ko_page.png", (0.3, 0.4), back="#F2EAD6", one_sided=False)
        land = (px + 0.02 * (k % 2), py - 0.01 * k, pz + 0.105 + 0.006 * (k + 1))
        K.fly(pg, f0, f0 + 9, hp, land, arc=0.35)
        key(pg, f0, rot=(D(-20), 0, D(10)))
        key(pg, f0 + 9, rot=(D(-90), 0, D(4 - 3 * k)))
    wr.pose(1, neck=(0, 0, 20))
    wr.pose(n, neck=(0, 0, 14))
    head = face(p, wr.s)
    say_pop("1828", fz, (px - 0.2, py - 0.2, 2.45), 0.36, col="#B8302A")
    lens = 26
    look = mid(head, (px, py, pz))
    c0, c1 = (SX + 1.4, -2.3, 2.0), (SX + 1.1, -1.9, 1.95)
    keys = [ck(1, c0, head, lens, yf=0.62, look=look), ck(n, c1, head, lens, yf=0.62, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S7fill", (SX + 1.0, -0.8, 2.6), head, power=180)
    FX.aim_all()


def s08(x):  # Gebildete Leute wissen seit den — the scholars nod knowingly, one turns the globe
    indoor(W.LOC_HALL, "hall")
    n = x.n
    c0, c1 = (TX - 0.4, TY - 3.6, 1.95), (TX - 0.1, TY - 3.1, 1.9)
    sc = scholars(n, faces=("smile", "proud", "smile"), ks=(3, 0, 2), seed=22, look_at=c0)
    for k, (s, p) in enumerate(sc):
        KP.act(s, 1, n, seed=22 + k, look=False)
        K.nod(s, x.f(0.25 + 0.15 * k), n=1, amp=12)
    gl = bpy.data.objects.get("ko_h_globe_ball")
    if gl is not None:
        key(gl, 1, rot=(0, 0, 0))
        key(gl, n + 20, rot=(0, 0, D(140)))
        linear(gl)
    s0, p0 = sc[0]
    gp = (TX - 1.0, TY - 0.1, W.TABLE_Z + 0.6)
    a, b = arm_to(p0, toward(p0, c0), s0.s, "L", gp)
    s0.pose(x.f(0.1), armL=(a, 0, b))                                  # his hand on the turning globe
    s0.pose(n, armL=(a - 3, 0, b + 4))
    s1, p1 = sc[1]
    s1.pose(x.f(0.2), armR=(-70, 0, 30))                               # holds a book to his chest
    bk = box("S8_book", (0.3, 0.08, 0.4), (0, 0, 0), mat("#7A2A22", rough=0.7))
    hold(s1, bk, "R", loc=(0.0, -0.1, -0.78), rot=(D(70), 0, 0))
    head = face(p1, s1.s)
    lens = 28
    keys = [ck(1, c0, head, lens, yf=0.62), ck(n, c1, head, lens, yf=0.62)]
    clear(keys, p1)
    cam(x, keys)
    fill("S8fill", (TX, TY - 2.0, 3.0), head, power=260)
    FX.aim_all()


def greek_pair(n, seed=30):
    op = (GRX - 0.7, 1.4, GZ)
    yp = (GRX + 1.0, 1.0, GZ)
    return op, yp


def s09(x):  # alten Griechen, dass die Erde — the old Greek explains to a young Greek
    indoor(W.LOC_GREEK, "greek")
    n = x.n
    op, yp = greek_pair(n)
    c0, c1 = (GRX + 0.9, -4.6, 1.95), (GRX + 0.5, -3.8, 1.9)
    ro = toward(op, c0, 34)
    old = KP.make_greek("Gr0", 0, op, ro, face="talk")
    yo = KP.make_greek("Gr1", 1, yp, toward(yp, op, -40), face="curious")
    KP.act(old, 1, n, seed=30, look=False, changes=[(x.f(0.6), "proud")])
    KP.act(yo, 1, n, seed=31, look=False, changes=[(x.f(0.65), "smile")])
    KP.present(old, x.f(0.2), side="L", hold_to=n, out=46, up=24)    # the open hand towards the sky / the sea
    old.pose(x.f(0.25), neck=(-6, 0, 10))
    K.nod(yo, x.f(0.6), n=2, amp=12)
    hl = mid(face(op, old.s), face(yp, yo.s))
    lens = 26
    keys = [ck(1, c0, face(op, old.s), lens, yf=0.62, look=hl), ck(n, c1, face(op, old.s), lens, yf=0.62, look=hl)]
    clear(keys, op)
    cam(x, keys)
    fill("S9fill", (GRX + 0.5, -2.0, 2.6), face(op, old.s), power=160)
    FX.aim_all()


def s10(x):  # eine Kugel ist. — the old Greek lifts a ball, "KUGEL"
    indoor(W.LOC_GREEK, "greek")
    n = x.n
    op, yp = greek_pair(n)
    c0, c1 = (GRX - 0.25, -1.45, 2.0), (GRX - 0.35, -1.15, 2.0)
    ro = toward(op, c0, 12)
    old = KP.make_greek("Gr0", 0, op, ro, face="proud")
    fk = x.fw("Kugel", d=0.3)
    fu = max(8, fk - 3)
    KP.act(old, 1, n, seed=32, look=False, changes=[(fk, "excited")])
    ball = KP.globe("S10_ball", r=0.17, stand=False)
    hold(old, ball, "L", loc=(0.0, 0.0, -0.74), rot=(D(180), 0, 0))
    a, b = -150, 24
    old.pose(1, armL=(-30, 0, 8))
    old.pose(fu - 6, armL=(-40, 0, 10))
    old.pose(fu, armL=(a, 0, b))
    old.pose(n + 20, armL=(a + 3, 0, b + 2))
    bl = bpy.data.objects.get("S10_ball_ball")
    if bl is not None:
        key(bl, 1, rot=(0, 0, 0))
        key(bl, n + 20, rot=(0, 0, D(120)))
        linear(bl)
    old.pose(fu, neck=(-6, 0, 12))                                     # looks up at his ball
    old.pose(fk + 10, neck=(0, 0, 0))                                  # then at us
    bp = hand_at(op, ro, old.s, "L", a, b, ext=0.17)
    say_pop("KUGEL", fk, (bp[0] - 0.45, bp[1] - 0.1, bp[2] + 0.48), 0.28, col="#2E8A4A")
    head = face(op, old.s)
    lens = 28
    keys = [ck(1, c0, head, lens, yf=0.56, look=mid(head, bp)), ck(n, c1, head, lens, yf=0.56, look=mid(head, bp))]
    clear(keys, op)
    cam(x, keys)
    fill("S10fill", (GRX - 0.2, -0.8, 2.6), head, power=150)
    FX.aim_all()


def s11(x):  # Auch Kolumbus. — Kolumbus on the quay turns a globe, the caravel behind him
    town()
    n = x.n
    kp = W.KOL_QUAY
    c0, c1 = (kp[0] - 1.7, kp[1] - 4.6, 2.05), (kp[0] - 1.35, kp[1] - 4.0, 2.0)
    rz = toward(kp, c0, 14)
    ko = KP.make_kolumbus(kp, rz, face="smile")
    KP.act(ko, 1, n, seed=40, look=False, changes=[(x.f(0.45), "proud")])
    gp = hand_at(kp, rz, KS, "L", -40, 20)
    W.barrel("S11_barrel", (gp[0] + 0.25, gp[1] - 0.1, 0.0), None)
    box("S11_crate", (0.62, 0.62, 0.4), (gp[0] + 0.25, gp[1] - 0.1, 1.22), W.wood("#B08858", pscale=0.3))
    gl = KP.globe("S11_globe", r=0.26, stand=True)                     # on a crate on a barrel: at face height
    gl.location = (gp[0] + 0.25, gp[1] - 0.1, 1.42)
    gc = (gp[0] + 0.25, gp[1] - 0.1, 1.42 + 0.32 + 0.26)
    a, b = arm_to(kp, rz, KS, "L", (gc[0], gc[1], gc[2] + 0.1))
    ko.pose(1, armL=(a, 0, b))
    ko.pose(x.f(0.5), armL=(a - 6, 0, b + 4))                          # gives the globe a turn
    ko.pose(n, armL=(a, 0, b))
    bl = bpy.data.objects.get("S11_globe_ball")
    if bl is not None:
        key(bl, 1, rot=(0, 0, 0))
        key(bl, x.f(0.5), rot=(0, 0, D(40)))
        key(bl, n + 20, rot=(0, 0, D(170)))
    ko.pose(1, neck=(6, 0, 18))
    ko.pose(x.f(0.45), neck=(0, 0, 0))
    K.nod(ko, x.f(0.5), n=1, amp=10)
    sp = (kp[0] + 3.2, kp[1] + 1.6, GZ)                               # a sailor coils a rope behind him
    sa = KP.make_sailor("Sa11", 0, sp, D(-150), face="neutral")
    KP.act(sa, 1, n, seed=41)
    KP.write(sa, 1, n, side="R", base=(-50, 0, 10), every=5)
    head = face(kp, KS)
    lens = 26
    keys = [ck(1, c0, head, lens, yf=0.6, look=mid(head, gc)), ck(n, c1, head, lens, yf=0.6, look=mid(head, gc))]
    clear(keys, kp)
    cam(x, keys)
    fill("S11fill", (kp[0] - 1.0, kp[1] - 3.0, 2.8), head, power=180)
    FX.aim_all()


def s12(x):  # Der Streit geht um etwas anderes. — Kolumbus argues across the table, the scholars object
    indoor(W.LOC_HALL, "hall")
    n = x.n
    kp = (TX + 2.5, TY - 0.95, GZ)
    c0, c1 = (TX + 1.5, TY - 4.6, 1.95), (TX + 1.3, TY - 4.1, 1.95)
    rz = toward(kp, (TX - 1.0, TY + 1.0), 40)
    ko = KP.make_kolumbus(kp, rz, face="determined")
    KP.act(ko, 1, n, seed=42, look=False, changes=[(x.f(0.5), "talk")])
    KP.tap(ko, x.f(0.3), side="R", n=3, up=-30, out=10)
    ko.pose(x.f(0.25), neck=(0, 0, 10))
    s0p = (TX + 1.0, TY + 1.5, GZ)
    s0 = KP.make_scholar("Sc12a", 0, s0p, toward(s0p, kp, -30), face="suspicious")
    KP.act(s0, 1, n, seed=43, look=False, changes=[(x.f(0.4), "talk")])
    KP.point_at(s0, x.f(0.35), side="L", up=30, out=10, hold_to=n)    # the raised finger: "no!"
    s1p = (TX - 0.2, TY + 1.75, GZ)
    s1 = KP.make_scholar("Sc12b", 1, s1p, toward(s1p, kp, -20), face="deadpan")
    KP.act(s1, 1, n, seed=44, look=False)
    KP.ponder(s1, x.f(0.2), tilt=6, hold_to=n)
    K.nod(s1, x.f(0.55), n=1, amp=8)
    hk, hs = face(kp, KS), face(s0p, s0.s)
    lens = 24
    keys = [ck(1, c0, hk, lens, yf=0.62, look=mid(hk, hs)), ck(n, c1, hk, lens, yf=0.62, look=mid(hk, hs))]
    clear(keys, kp)
    cam(x, keys)
    fill("S12fill", (TX + 1.2, TY - 2.2, 3.0), mid(hk, hs), power=260)
    FX.aim_all()


def kol_chart_right(n, face_="excited", changes=(), seed=50, dx=1.8):
    kp = (CH[0] + dx, CH[1] - 0.7, GZ)
    return kp


def s13(x):  # Kolumbus will nach Westen segeln, — at the sea chart: Kolumbus presents, a ship model sails west
    indoor(W.LOC_HALL, "hall")
    n = x.n
    kp = kol_chart_right(n)
    c0, c1 = (CH[0] + 0.85, CH[1] - 5.5, 2.15), (CH[0] + 0.7, CH[1] - 5.1, 2.1)
    rz = toward(kp, c0, -26)
    ko = KP.make_kolumbus(kp, rz, face="excited")
    KP.act(ko, 1, n, seed=50, look=False, changes=[(x.f(0.6), "determined")])
    fw = x.fw("Westen", d=0.4)
    sm = chart_ship("S13_ship", PORT_U - 0.06, 0.2, x.f(0.15), n + 12)
    a, b = arm_to(kp, rz, KS, "R", chart_pt(0.6, ROUTE_V + 0.1))
    ko.pose(x.f(0.1), armR=(-30, 0, -6))
    ko.pose(fw, armR=(a, 0, b))                                         # the open hand: westwards!
    ko.pose(n + 10, armR=(a + 2, 0, b + 4))
    ko.pose(x.f(0.2), neck=(0, 0, -26))                                 # looks at the chart, then at us
    ko.pose(x.f(0.7), neck=(0, 0, -6))
    head = face(kp, KS)
    lens = 22
    look = (CH[0] + 0.55, CH[1])
    keys = [ck(1, c0, head, lens, yf=0.55, look=look), ck(n, c1, head, lens, yf=0.55, look=look)]
    clear(keys, kp)
    cam(x, keys)
    fill("S13fill", (CH[0] + 1.0, CH[1] - 3.0, 3.0), head, power=240)
    FX.aim_all()


def s14(x):  # bis nach Asien. — the ship model reaches ASIEN, Kolumbus points at it
    indoor(W.LOC_HALL, "hall")
    n = x.n
    kp = (CH[0] - 2.05, CH[1] - 0.75, GZ)
    c0, c1 = (CH[0] - 1.0, CH[1] - 4.3, 2.1), (CH[0] - 1.25, CH[1] - 3.8, 2.1)
    rz = toward(kp, c0, 26)
    ko = KP.make_kolumbus(kp, rz, face="smile")
    fa = x.fw("Asien", d=0.55)
    KP.act(ko, 1, n, seed=51, look=False, changes=[(fa, "proud")])
    chart_ship("S14_ship", 0.2, ASIA_U + 0.14, 1, max(8, fa))
    asia = chart_pt(ASIA_U - 0.1, ROUTE_V)
    point_to(ko, kp, rz, "L", asia, max(7, fa - 4))
    a, b = arm_to(kp, rz, KS, "L", asia)
    ko.pose(n + 10, armL=(a - 2, 0, b))
    ko.pose(x.f(0.2), neck=(0, 0, 24))
    ko.pose(fa + 6, neck=(0, 0, 4))
    head = face(kp, KS)
    lens = 26
    look = mid(head, asia)
    keys = [ck(1, c0, head, lens, yf=0.58, look=look), ck(n, c1, head, lens, yf=0.58, look=look)]
    clear(keys, kp)
    cam(x, keys)
    fill("S14fill", (CH[0] - 1.2, CH[1] - 2.8, 3.0), head, power=240)
    FX.aim_all()


def s15(x):  # Er rechnet die Erde viel zu klein. — the globe shrinks in his hand, "ZU KLEIN"
    indoor(W.LOC_HALL, "hall")
    n = x.n
    kp = (TX + 1.0, TY - 1.9, GZ)
    c0, c1 = (TX + 0.5, TY - 4.7, 2.05), (TX + 0.55, TY - 4.35, 2.05)
    rz = toward(kp, c0, -6)
    ko = KP.make_kolumbus(kp, rz, face="determined")
    fk = x.fw("klein", d=0.7)
    fs = max(10, fk - 9)
    KP.act(ko, 1, n, seed=52, look=False, changes=[(fk + 2, "proud")])
    gl = KP.globe("S15_globe", r=0.24, stand=False)
    hold(ko, gl, "L", loc=(0.0, 0.0, -0.74), rot=(D(180), 0, 0))
    a, b = -124, 26
    ko.pose(1, armL=(a + 4, 0, b))
    ko.pose(n + 20, armL=(a, 0, b))
    dv = KP.dividers("S15_div", s=1.0, spread=34)
    piv = bpy.data.objects.get("S15_globe_ball")
    if piv is not None:
        dv.parent = piv
        dv.location = (0.0, -0.05, 0.24 + 0.17)
    key(gl, 1, scale=(1.0, 1.0, 1.0))
    key(gl, fs, scale=(1.0, 1.0, 1.0))
    key(gl, fs + 8, scale=(0.42, 0.42, 0.42))                          # shrinks: the earth far too small
    key(gl, n + 20, scale=(0.4, 0.4, 0.4))
    KP.write(ko, 1, fs, side="R", base=(-70, 0, 6), every=4)           # counts in the air
    ko.pose(fs + 4, armR=(-24, 0, -6))
    ko.pose(1, neck=(-4, 0, 18))                                       # looks at the globe
    ko.pose(fk, neck=(0, 0, 0))
    gp = hand_at(kp, rz, KS, "L", a, b, ext=0.2)
    say_pop("ZU KLEIN", fk, (gp[0] - 0.45, gp[1] - 0.1, gp[2] + 0.36), 0.26, col="#B8302A")
    head = face(kp, KS)
    lens = 28
    keys = [ck(1, c0, head, lens, yf=0.56, look=mid(head, gp)), ck(n, c1, head, lens, yf=0.56, look=mid(head, gp))]
    clear(keys, kp)
    cam(x, keys)
    fill("S15fill", (TX + 0.6, TY - 3.0, 3.0), head, power=240)
    FX.aim_all()


def s16(x):  # Für ihn sind es nur gut — Kolumbus at the chart, confident, points at the short way
    indoor(W.LOC_HALL, "hall")
    n = x.n
    kp = kol_chart_right(n, dx=1.75)
    c0, c1 = (CH[0] + 2.0, CH[1] - 3.2, 2.1), (CH[0] + 1.8, CH[1] - 2.85, 2.05)
    rz = toward(kp, c0, -30)
    ko = KP.make_kolumbus(kp, rz, face="proud")
    KP.act(ko, 1, n, seed=53, look=False, changes=[(x.f(0.5), "smile")])
    tgt = chart_pt(PORT_U - 0.25, ROUTE_V)
    point_to(ko, kp, rz, "R", tgt, x.f(0.25))
    a, b = arm_to(kp, rz, KS, "R", chart_pt(PORT_U - 0.4, ROUTE_V))
    ko.pose(x.f(0.6), armR=(a, 0, b))
    ko.pose(n + 10, armR=(a - 2, 0, b))
    K.nod(ko, x.f(0.55), n=1, amp=12)
    ko.pose(x.f(0.15), neck=(0, 0, -20))
    head = face(kp, KS)
    lens = 28
    look = mid(head, tgt)
    keys = [ck(1, c0, head, lens, yf=0.6, look=look), ck(n, c1, head, lens, yf=0.6, look=look)]
    clear(keys, kp)
    cam(x, keys)
    fill("S16fill", (CH[0] + 1.6, CH[1] - 2.4, 3.0), head, power=240)
    FX.aim_all()


def s17(x):  # viertausend Kilometer. — the short red arrow draws west (his finger follows), "4.000 KM"
    indoor(W.LOC_HALL, "hall")
    n = x.n
    kp = kol_chart_right(n, dx=1.75)
    c0, c1 = (CH[0] + 1.15, CH[1] - 3.3, 2.15), (CH[0] + 1.0, CH[1] - 3.0, 2.15)
    rz = toward(kp, c0, -32)
    ko = KP.make_kolumbus(kp, rz, face="proud")
    fv = x.fw("viertausend", d=0.25)
    KP.act(ko, 1, n, seed=54, look=False, changes=[(fv + 12, "smile")])
    v = ROUTE_V + 0.1
    f0, f1 = max(3, fv - 6), max(10, fv + 8)
    arrow("S17_red", PORT_U - 0.03, 0.61, v, "red", f0, f1)
    for f in range(1, n + 21, 3):                                     # his finger follows the arrow's tip
        tip = arrow_tip(PORT_U - 0.03, 0.61, v, f0, f1, f)
        a, b = arm_to(kp, rz, KS, "R", (tip[0], tip[1] - 0.15, tip[2]))
        ko.pose(f, armR=(a, 0, b))
    KP.show_finger(ko, 1, "R")
    ko.pose(1, neck=(0, 0, -24))
    ko.pose(f1 + 4, neck=(0, 0, -8))
    say_pop("4.000 KM", fv, chart_pt(0.82, v + 0.42, 0.25), 0.26, col="#B8302A")
    head = face(kp, KS)
    lens = 26
    look = mid(head, chart_pt(0.7, v))
    keys = [ck(1, c0, head, lens, yf=0.55, look=look), ck(n, c1, head, lens, yf=0.55, look=look)]
    clear(keys, kp)
    cam(x, keys)
    fill("S17fill", (CH[0] + 1.2, CH[1] - 2.4, 3.0), head, power=240)
    FX.aim_all()


def s18(x):  # Die Gelehrten halten das für Unsinn. — the scholars shake their heads and wave it off
    indoor(W.LOC_HALL, "hall")
    n = x.n
    c0, c1 = (TX - 0.2, TY - 3.5, 1.95), (TX + 0.1, TY - 2.9, 1.95)
    sc = scholars(n, faces=("deadpan", "smirk", "suspicious"), seed=60, look_at=c0)
    fu = x.fw("Unsinn", d=0.65)
    for k, (s, p) in enumerate(sc):
        KP.act(s, 1, n, seed=60 + k, look=False, changes=[(fu, "laugh" if k == 1 else "smirk")])
        KP.nod_no(s, x.f(0.12 + 0.1 * k), n=2, amp=14, dur=5)
    KP.wave_off(sc[1][0], fu - 2, side="R", n=2)
    KP.wave_off(sc[0][0], fu + 3, side="L", n=1)
    sc[2][0].pose(x.f(0.2), armL=(-72, 0, -50), armR=(-76, 0, 50))     # arms crossed
    head = face(sc[1][1], sc[1][0].s)
    lens = 26
    keys = [ck(1, c0, head, lens, yf=0.62), ck(n, c1, head, lens, yf=0.62)]
    clear(keys, sc[1][1])
    cam(x, keys)
    fill("S18fill", (TX, TY - 2.2, 3.0), head, power=260)
    FX.aim_all()


def s19(x):  # Aber sie haben recht. — a scholar taps the chart (the wide ocean), firm
    indoor(W.LOC_HALL, "hall")
    n = x.n
    sp = (CH[0] - 2.0, CH[1] - 0.72, GZ)
    c0, c1 = (CH[0] - 1.2, CH[1] - 3.6, 2.05), (CH[0] - 1.45, CH[1] - 3.2, 2.05)
    rz = toward(sp, c0, 30)
    sc = KP.make_scholar("Sc19", 1, sp, rz, face="determined")
    fr = x.fw("recht", d=0.6)
    KP.act(sc, 1, n, seed=62, look=False, changes=[(fr + 2, "proud")])
    tgt = chart_pt(-0.55, ROUTE_V - 0.05)
    a, b = arm_to(sp, rz, sc.s, "L", tgt)
    sc.pose(1, armL=(-30, 0, 8))
    KP.show_finger(sc, 3, "L")
    for k in range(3):                                                 # three firm taps on the ocean
        f = x.f(0.18) + k * 7
        sc.pose(f, armL=(a + 4, 0, b))
        sc.pose(f + 3, armL=(a - 4, 0, b))
    sc.pose(n + 10, armL=(a + 2, 0, b))
    sc.pose(x.f(0.15), neck=(0, 0, 22))
    sc.pose(fr, neck=(0, 0, 0))
    K.nod(sc, fr + 1, n=1, amp=12)
    head = face(sp, sc.s)
    lens = 26
    look = mid(head, head, tgt)
    keys = [ck(1, c0, head, lens, yf=0.58, look=look), ck(n, c1, head, lens, yf=0.58, look=look)]
    clear(keys, sp)
    cam(x, keys)
    fill("S19fill", (CH[0] - 1.2, CH[1] - 2.6, 3.0), head, power=240)
    FX.aim_all()


def s20(x):  # Bis Asien sind es fast zwanzigtausend Kilometer. — the long blue arrow, "20.000 KM"
    indoor(W.LOC_HALL, "hall")
    n = x.n
    kp = kol_chart_right(n, dx=1.85)
    c0, c1 = (CH[0] + 0.55, CH[1] - 5.6, 2.15), (CH[0] + 0.6, CH[1] - 5.2, 2.15)
    rz = toward(kp, c0, -14)
    ko = KP.make_kolumbus(kp, rz, face="smile")
    fz = x.fw("zwanzigtausend", d=0.55)
    KP.act(ko, 1, n, seed=64, look=False, changes=[(x.f(0.35), "curious"), (fz + 4, "shock"),
                                                    (fz + 18, "worried")])
    piv = empty("S20_redpiv", chart_pt(PORT_U - 0.03, ROUTE_V + 0.1, 0.012))      # the short red arrow stays
    decal("S20_redshaft", "ko_arrow_red.png", (1.0, 0.1), (-0.5, 0, 0), piv, rough=0.6)
    piv.scale = (PORT_U - 0.03 - 0.61 - 0.12, 1.0, 1.0)
    decal("S20_redhead", "ko_arrowhead_red.png", (0.2, 0.2), chart_pt(0.61 + 0.1, ROUTE_V + 0.1, 0.016), rough=0.6)
    v = ROUTE_V - 0.16
    f0, f1 = x.f(0.08), max(x.f(0.3), fz + 2)
    arrow("S20_blue", PORT_U - 0.03, ASIA_U + 0.02, v, "blue", f0, f1)
    ko.pose(1, neck=(0, 0, -20))
    ko.pose(f1, neck=(0, 0, -34))                                      # follows the arrow, then turns to us
    ko.pose(fz + 10, neck=(4, 0, -6))
    ko.pose(fz + 4, armL=(-30, 0, 8), armR=(-30, 0, -8))
    ko.pose(fz + 12, armL=(-60, 0, -26), armR=(-62, 0, 26))            # hands go up to his chest: oh no
    say_pop("20.000 KM", fz, chart_pt(-0.1, v + 0.62, 0.3), 0.3, col="#1E4A9A")
    head = face(kp, KS)
    lens = 22
    look = (CH[0] + 0.5, CH[1])
    keys = [ck(1, c0, head, lens, yf=0.55, look=look), ck(n, c1, head, lens, yf=0.55, look=look)]
    clear(keys, kp)
    cam(x, keys)
    fill("S20fill", (CH[0] + 1.0, CH[1] - 3.2, 3.0), head, power=260)
    FX.aim_all()


def s21(x):  # Sein Essen hätte — the hold: a sailor lifts a barrel lid: almost empty
    indoor(W.LOC_HOLD, "hold")
    n = x.n
    bp = (HOLDX - 0.9, 0.5, 0.0)
    KP.barrel_open("S21_barrel", bp, fill=0.1, lid=True)
    lid = bpy.data.objects.get("S21_barrel_lid")
    sp = (bp[0] + 0.1, bp[1] + 0.85, GZ)
    c0, c1 = (bp[0] + 0.35, bp[1] - 2.3, 2.7), (bp[0] + 0.2, bp[1] - 1.95, 2.65)
    rz = toward(sp, c0, 0)
    sa = KP.make_sailor("Sa21", 2, sp, rz, face="neutral")
    fl = x.f(0.22)
    KP.act(sa, 1, n, seed=70, look=False, changes=[(fl + 8, "worried")])
    lp = hand_at(sp, rz, sa.s, "L", -78, 52)
    if lid is not None:                                                # lid (local to the barrel) lifted aside
        key(lid, 1, loc=(0, 0, 1.13), rot=(0, 0, 0))
        key(lid, fl, loc=(0, 0, 1.13), rot=(0, 0, 0))
        key(lid, fl + 7, loc=(lp[0] - bp[0] + 0.25, lp[1] - bp[1], lp[2] - bp[2]), rot=(0, D(-78), 0))
        key(lid, n + 20, loc=(lp[0] - bp[0] + 0.26, lp[1] - bp[1], lp[2] - bp[2] + 0.01), rot=(0, D(-80), 0))
    a0, b0 = arm_to(sp, rz, sa.s, "L", (bp[0] + 0.3, bp[1], 1.15))
    sa.pose(1, armL=(-30, 0, 6))
    sa.pose(fl - 3, armL=(a0, 0, b0))
    sa.pose(fl + 7, armL=(-78, 0, 52))
    sa.pose(n + 20, armL=(-80, 0, 52))
    sa.pose(fl + 6, neck=(22, 0, 6))                                   # looks into the barrel
    sa.pose(n, neck=(12, 0, 0))
    bk = (bp[0] + 0.1, bp[1], 0.9)
    head = face(sp, sa.s)
    lens = 28
    keys = [ck(1, c0, head, lens, yf=0.7, look=mid(head, bk)), ck(n, c1, head, lens, yf=0.7, look=mid(head, bk))]
    clear(keys, sp)
    cam(x, keys)
    fill("S21fill", (bp[0] + 0.4, bp[1] - 1.4, 2.8), head, power=200)
    FX.aim_all()


def s22(x):  # nie gereicht. — a sailor beside the limp empty bread sack shrugs (both arms)
    indoor(W.LOC_HOLD, "hold")
    n = x.n
    sk = empty("S22_sack", (HOLDX + 1.0, 0.75, W.HOLD_H - 0.32))            # the limp empty sack on a hook
    cylinder("S22_rope", 0.015, 1.1, (0, 0, -0.55), mat("#C8B080", rough=0.9), sk, verts=6)
    sb = box("S22_sackb", (0.42, 0.14, 0.62), (0, 0, -1.5), mat("#C8B48A", rough=0.95, noise=0.15), sk, bevel=0.06)
    KP.bumpy(sb, 0.025, 0.2)
    box("S22_sackneck", (0.16, 0.1, 0.16), (0, 0, -1.15), mat("#B8A47A", rough=0.95), sk, bevel=0.03)
    key(sk, 1, rot=(0, D(-4), 0))
    key(sk, 20, rot=(0, D(4), 0))
    key(sk, 40, rot=(0, D(-4), 0))
    key(sk, 60, rot=(0, D(4), 0))
    KP.barrel_open("S22_barrel", (HOLDX + 2.4, 1.3, 0.0), fill=0.05, lid=False)
    sp = (HOLDX + 1.7, 1.25, GZ)
    c0, c1 = (HOLDX + 1.25, -1.7, 2.0), (HOLDX + 1.4, -1.3, 1.95)
    sa = KP.make_sailor("Sa22", 0, sp, toward(sp, c0, 0), face="worried")
    KP.act(sa, 1, n, seed=72, look=False, changes=[(x.f(0.3), "deadpan")])
    sa.pose(1, neck=(0, 0, 30))                                        # looks at the empty sack
    sa.pose(x.f(0.25), neck=(0, 0, 0))
    KP.shrug(sa, x.f(0.35), hold_=n)
    head = face(sp, sa.s)
    lens = 28
    keys = [ck(1, c0, head, lens, yf=0.62, look=mid(head, (HOLDX + 1.0, 0.75))),
            ck(n, c1, head, lens, yf=0.62, look=mid(head, (HOLDX + 1.0, 0.75)))]
    clear(keys, sp)
    cam(x, keys)
    fill("S22fill", (HOLDX + 1.3, -0.8, 2.8), head, power=200)
    FX.aim_all()


def s23(x):  # Ihn rettet ein ganzer Erdteil, — the lookout points, the camera swings round: a long green coast
    isle()
    n = x.n
    W.ship_at("ko_sc", 1, SEA_SHIP, SEA_ROT)
    lp = W.ship_world((SEA_SHIP[0], SEA_SHIP[1], W.SEA_Z), SEA_ROT, (0.0, W.MAIN_MAST[1] - 0.46, W.NEST_Z + GZ))
    lo = KP.make_sailor("Sa23", 1, lp, D(180), face="shock")
    KP.act(lo, 1, n, seed=74, look=False, changes=[(x.f(0.3), "excited")])
    KP.point_at(lo, x.f(0.15), side="R", up=8, out=-6, hold_to=n + 20)
    lo.pose(x.f(0.1), armL=(-30, 0, 20))
    head = face(lp, lo.s)
    keys = []
    for k, t in enumerate((0.0, 0.25, 0.5, 0.75, 1.0)):
        bdeg = -70.0 - 102.0 * t                                       # orbit: 3/4 front -> behind him
        r = 3.3 - 0.4 * t
        cp = (lp[0] + r * math.sin(D(bdeg)), lp[1] + r * math.cos(D(bdeg)), head[2] + 0.35 - 0.2 * t)
        fr = 1 if t == 0.0 else (n if t == 1.0 else t)
        keys.append((fr, cp, aimt(cp, head, 24, yf=0.6 - 0.06 * t), 24))
    cam(x, keys, hh=0.0)
    fill("S23fill", (lp[0] - 2.0, lp[1] - 1.5, head[2] + 0.5), head, power=160)
    FX.aim_all()


def s24(x):  # von dem in Europa keiner weiß. — Kolumbus on deck with his map looks back at the land, puzzled
    isle()
    n = x.n
    W.ship_at("ko_sc", 1, SEA_SHIP, SEA_ROT)
    kp = on_ship((-1.2, -3.6))
    c0 = on_ship((-0.9, -0.2))
    c0 = (c0[0], c0[1], c0[2] + 1.9)
    c1 = on_ship((-0.95, -0.6))
    c1 = (c1[0], c1[1], c1[2] + 1.9)
    rz = toward(kp, c0, 8)
    ko = KP.make_kolumbus(kp, rz, face="curious")
    fb = x.f(0.35)
    KP.act(ko, 1, n, seed=76, look=False, changes=[(fb + 2, "shock"), (x.f(0.8), "curious")])
    mp, mpos = held_sheet("S24_map", "ko_handmap.png", (0.7, 0.5), ko, kp, rz, "L", -104, 36, c0, 6)
    ko.pose(1, neck=(6, 0, 30))                                        # reads his map
    ko.pose(fb - 4, neck=(6, 0, 28))
    ko.pose(fb + 4, neck=(-4, 0, -64))                                 # looks back over his shoulder at the land
    ko.pose(x.f(0.72), neck=(-4, 0, -62))
    ko.pose(x.f(0.85), neck=(0, 0, 0))                                 # and back at us: what is that?
    for k, (pl, kk, rzl) in enumerate((((-0.6, 2.4), 0, D(150)), ((1.9, -3.9), 2, D(200)))):
        sp = on_ship(pl)
        sa = KP.make_sailor(f"Sa24{k}", kk, sp, rzl, face="excited")
        KP.act(sa, 1, n, seed=77 + k)
        KP.point_at(sa, x.f(0.3 + 0.1 * k), side="R", up=6, out=30, hold_to=n)
    head = face(kp, KS)
    lens = 26
    keys = [ck(1, c0, head, lens, yf=0.6, look=mid(head, mpos)), ck(n, c1, head, lens, yf=0.6, look=mid(head, mpos))]
    cam(x, keys)
    fill("S24fill", (c0[0] + 0.4, c0[1] + 0.6, c0[2] + 0.6), head, power=150)
    FX.aim_all()


def s25(x):  # Amerika. — the caravel sails towards the coast, the crew cheers, "AMERIKA"
    isle()
    n = x.n
    p0, p1 = (IX - 8.0, -64.0), (IX - 8.0, -54.0)
    W.ship_sail("ko_sc", 1, n, p0, p1, rot_z=SEA_ROT)
    shp = bpy.data.objects["ko_sc"]
    for k, (lx, ly, kk) in enumerate(((-1.4, -4.4, 0), (1.3, -3.6, 1), (0.2, -5.6, 2))):
        sa = KP.make_sailor(f"Sa25{k}", kk, (lx, ly, W.DECK_Z + GZ), 0.0, face="excited")
        sa.root.parent = shp
        KP.act(sa, 1, n, seed=80 + k, look=False)
        KP.cheer_arm(sa, x.f(0.2 + 0.12 * k), side="R" if k % 2 else "L", n=3)
    fa = x.fw("Amerika", d=0.25)
    # (PC 15.12.: at IX-6 the sail of the caravel hid "AME": the pop moved right, clear of the sail)
    say_pop("AMERIKA", fa, (IX + 6.0, -22.0, 22.0), 3.4, col="#2E8A4A", tilt=-4)
    c0, c1 = (IX - 1.0, -94.0, 4.8), (IX - 2.0, -86.0, 5.4)
    t0, t1 = (IX - 8.0, -40.0, 7.5), (IX - 7.5, -34.0, 8.5)
    cam(x, [(1, c0, t0, 26), (n, c1, t1, 26)], hh=0.03)
    FX.aim_all()


def beach_kol(n, face_="curious", changes=(), seed=90, p=None, cam_pos=None, deg=0.0, idle=True):
    kp = p or (IX + 1.0, BY + 3.5, BZ + GZ)
    rz = toward(kp, cam_pos, deg) if cam_pos else 0.0
    ko = KP.make_kolumbus(kp, rz, face=face_)
    KP.act(ko, 1, n, seed=seed, look=False, changes=changes, idle=idle)
    return ko, kp, rz


def s26(x):  # Kolumbus hat sich also verrechnet — on the beach: he looks at his map, scratches his head
    isle()
    n = x.n
    c0, c1 = (IX + 0.55, BY - 1.1, BZ + 2.0), (IX + 0.75, BY - 0.6, BZ + 1.98)
    ko, kp, rz = beach_kol(n, "curious", changes=[(x.f(0.4), "worried")], cam_pos=c0, deg=6)
    mp, mpos = held_sheet("S26_map", "ko_handmap.png", (0.7, 0.5), ko, kp, rz, "L", -100, 36, c0, 6)
    KP.scratch_head(ko, x.f(0.35), n + 20, side="R")
    ko.pose(1, neck=(8, 0, 28))
    ko.pose(x.f(0.45), neck=(4, 8, 14))                                # the head tilts: hm?
    head = face(kp, KS)
    lens = 28
    keys = [ck(1, c0, head, lens, yf=0.6, look=mid(head, mpos)), ck(n, c1, head, lens, yf=0.6, look=mid(head, mpos))]
    clear(keys, kp)
    cam(x, keys)
    fill("S26fill", (IX + 0.6, BY - 0.4, 2.6), head, power=140)
    FX.aim_all()


def s27(x):  # und Glück gehabt, — he laughs, relieved; two sailors cheer behind him
    isle()
    n = x.n
    c0, c1 = (IX + 1.6, BY - 1.6, BZ + 2.0), (IX + 1.3, BY - 1.0, BZ + 1.95)
    ko, kp, rz = beach_kol(n, "smile", changes=[(x.f(0.15), "laugh")], cam_pos=c0, deg=-6, idle=False)
    KP.laugh_back(ko, x.f(0.12), n + 20, amp=10, arms=True)
    for k, (sp, kk) in enumerate((((IX - 1.6, BY + 7.0, BZ + GZ), 0), ((IX + 3.6, BY + 7.6, BZ + GZ), 2))):
        sa = KP.make_sailor(f"Sa27{k}", kk, sp, toward(sp, c0, 10 - 20 * k), face="excited")
        KP.act(sa, 1, n, seed=92 + k, look=False)
        KP.cheer_arm(sa, x.f(0.15 + 0.15 * k), side="L" if k == 0 else "R", n=3)
    head = face(kp, KS)
    lens = 26
    keys = [ck(1, c0, head, lens, yf=0.6), ck(n, c1, head, lens, yf=0.6)]
    clear(keys, kp)
    cam(x, keys)
    fill("S27fill", (IX + 1.2, BY - 0.8, 2.6), head, power=140)
    FX.aim_all()


def s28(x):  # und warum er bis zu seinem Tod dachte, — he holds up his map proudly, the caravel in the bay
    isle()
    n = x.n
    kp = (IX - 0.4, BY + 1.6, BZ + GZ)
    c0, c1 = (IX - 1.4, BY + 5.6, BZ + 2.0), (IX - 1.15, BY + 5.0, BZ + 1.95)
    ko, kp, rz = beach_kol(n, "proud", changes=[(x.f(0.6), "smile")], p=kp, cam_pos=c0, deg=-4)
    mp, mpos = held_sheet("S28_map", "ko_handmap.png", (0.7, 0.5), ko, kp, rz, "L", -116, 34, c0, x.f(0.22))
    K.nod(ko, x.f(0.55), n=1, amp=12)
    ko.pose(x.f(0.3), neck=(0, 0, 22))
    ko.pose(x.f(0.5), neck=(0, 0, 0))
    ko.pose(x.f(0.3), armR=(-14, 0, -32))                              # the other hand on his hip
    head = face(kp, KS)
    lens = 26
    keys = [ck(1, c0, head, lens, yf=0.6, look=mid(head, mpos)), ck(n, c1, head, lens, yf=0.6, look=mid(head, mpos))]
    clear(keys, kp)
    cam(x, keys)
    fill("S28fill", (IX - 1.0, BY + 4.0, 2.6), head, power=140)
    FX.aim_all()


def s29(x):  # er sei in Asien, — he taps ASIEN on his map, "ASIEN?"
    isle()
    n = x.n
    kp = (IX - 0.4, BY + 1.6, BZ + GZ)
    c0, c1 = (IX - 1.25, BY + 5.0, BZ + 2.05), (IX - 1.15, BY + 4.6, BZ + 2.0)
    ko, kp, rz = beach_kol(n, "smile", changes=[(x.f(0.5), "proud")], p=kp, cam_pos=c0, deg=-4)
    mp, mpos = held_sheet("S29_map", "ko_handmap.png", (0.7, 0.5), ko, kp, rz, "L", -116, 34, c0, 4)
    fa = x.fw("Asien", d=0.5)
    ko.pose(1, armR=(-10, 0, -20))
    ko.pose(x.f(0.2), armR=(-14, 0, -32))                              # the other hand on his hip: sure!
    ko.pose(1, neck=(2, 0, 20))                                        # looks at his map, then at us
    ko.pose(fa + 2, neck=(0, 0, 0))
    K.nod(ko, fa + 4, n=2, amp=10)
    hm = mid(face(kp, KS), mpos)
    say_pop("ASIEN?", fa, (hm[0], hm[1], mpos[2] + 0.45), 0.22, col="#E8A020")
    head = face(kp, KS)
    lens = 28
    keys = [ck(1, c0, head, lens, yf=0.58, look=mid(head, mpos)), ck(n, c1, head, lens, yf=0.58,
                                                                     look=mid(head, mpos))]
    clear(keys, kp)
    cam(x, keys)
    fill("S29fill", (IX - 0.8, BY + 3.2, 2.6), head, power=140)
    FX.aim_all()


def s30(x):  # hörst du in unserer Folge — he waves us over (arm out to the side, past the lens)
    isle()
    n = x.n
    c0, c1 = (IX + 0.7, BY - 1.5, BZ + 2.0), (IX + 0.85, BY - 0.85, BZ + 1.98)
    ko, kp, rz = beach_kol(n, "excited", changes=[(x.f(0.4), "smile")], cam_pos=c0, deg=0)
    KP.beckon(ko, x.f(0.12), n + 20, side="L")
    ko.pose(x.f(0.1), neck=(0, 0, 0))
    for k, (sp, kk) in enumerate((((IX + 4.0, BY + 1.6, BZ + GZ), 1),)):   # a sailor pulls the boat up the sand
        sa = KP.make_sailor(f"Sa30{k}", kk, sp, D(-100), face="neutral")
        KP.act(sa, 1, n, seed=95)
        sa.pose(1, armL=(-70, 0, 10), armR=(-70, 0, -10))
    head = face(kp, KS)
    lens = 26
    keys = [ck(1, c0, head, lens, yf=0.6), ck(n, c1, head, lens, yf=0.6)]
    clear(keys, kp)
    cam(x, keys)
    fill("S30fill", (IX + 1.0, BY - 0.6, 2.6), head, power=140)
    FX.aim_all()


def s31(x):  # über die Entdeckung Amerikas, Link in der Bio. — he presents the land, the camera rises
    isle()
    n = x.n
    c0, c1 = (IX + 1.6, BY - 1.6, BZ + 1.95), (IX + 2.9, BY - 4.6, BZ + 4.4)
    ko, kp, rz = beach_kol(n, "smile", changes=[(x.f(0.45), "proud")], cam_pos=c0, deg=-22)
    KP.present(ko, x.f(0.15), side="R", hold_to=n + 30, out=58, up=18)  # the open hand: this whole land!
    ko.pose(x.f(0.15), neck=(-6, 0, -24))
    ko.pose(x.f(0.5), neck=(0, 0, 6))
    for k, (sp, kk, rzs) in enumerate((((IX - 2.4, BY + 6.0, BZ + GZ), 0, D(20)), ((IX + 4.2, BY + 1.8, BZ + GZ), 1,
                                                                                    D(-100)))):
        sa = KP.make_sailor(f"Sa31{k}", kk, sp, rzs, face="smile")
        KP.act(sa, 1, n, seed=97 + k)
        if k == 0:
            K.wave(sa, x.f(0.3), n, side="R")
    head = face(kp, KS)
    keys = [ck(1, c0, head, 26, yf=0.6), ck(0.5, mid(c0, c1), head, 25, yf=0.6), ck(n, c1, head, 24, yf=0.6)]
    clear(keys, kp)
    cam(x, keys)
    fill("S31fill", (IX + 1.4, BY - 1.0, 2.8), head, power=140)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19,
                   s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31], no_stop_cut=True)
