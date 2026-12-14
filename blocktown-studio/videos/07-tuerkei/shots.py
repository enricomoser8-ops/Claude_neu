"""07-tuerkei: "Die Hauptstadt der Türkei ist nicht Istanbul" (for almost 500 years the sultans ruled their empire from
Istanbul; after the First World War foreign troops occupied the city; Mustafa Kemal, today called Atatürk, made the
small town of Ankara in the middle of Anatolia, far from the sea, the capital in 1923). World:
tools/blender/lib/tuerkei1923.py, characters: tools/blender/lib/tuerkei_people.py, textures:
tools/textures/make_textures_tuerkei.py.

Shot list (placeholder timing 3.28 words/s, timing.json 38.5 s; re-run cue_timing.py on the real voice):
 1  Die Hauptstadt der Türkei ist nicht   globe hook: TÜRKEI, the red X on ISTANBUL, "15 MIO." pin on "dreimal";
    Istanbul. Obwohl dort fast dreimal    the dive
    so viele Menschen leben.
 2  Denn fast fünfhundert Jahre lang      the dive goes on: top-down aerial falling onto Istanbul, the camera tilts
                                          up to the palace on the hill over the sea, "500 JAHRE"
 3  regieren Sultane von Istanbul aus     the throne hall: the sultan on his golden throne, two courtiers bow
 4  ein riesiges Reich.                   the sultan points at the wall map: the red empire wipes in over it
 5  Dann verliert das Reich den Ersten    the sultan reads a letter on his throne: shock, then sad, his head sinks;
    Weltkrieg,                            the messenger bows
 6  und fremde                            on the quay: two locals watch grey warships glide in (no flags)
 7  Soldaten besetzen die Stadt.          foreign soldiers (unarmed) march along the promenade towards us, a merchant
                                          steps aside, worried
 8  Ein General, den man heute Atatürk    Atatürk walks towards us on the quay, two officers behind him, the palace
    nennt,                                on the hill; "ATATÜRK" pops
 9  will ein neues Land gründen.          the map room: Atatürk leans over the map table and talks, the officers nod
10  Aber nicht in der Stadt des Sultans.  on the quay, the palace on the hill behind him: Atatürk shakes his head
11  Und nicht direkt am Meer,             at the quay edge, the sea and far warships behind him: he shows the sea
                                          and shakes his head
12  wo feindliche Kriegsschiffe           a grey warship comes in close along the quay, a boy watches, shocked
13  anlegen können.                       the ship lies at the quay, two sailors come down the gangway; Atatürk in
                                          front, worried
14  Also sucht er eine kleine Stadt       the map room: Atatürk pushes the red marker from the dot at the coast into
                                          the middle of the land (no names on the map)
15  mitten im Land, weit weg              aerial over the dry steppe onto a small town on a hill (a donkey cart on
                                          the road)
16  vom Wasser.                           Atatürk on a rocky outcrop, hands behind his back, looks over the steppe:
                                          no water anywhere
17  Dort leben damals nur ein paar        the dusty street: a boy leads a donkey cart towards us, an old man on a
                                          bench waves
18  zehntausend Menschen.                 high wide view: the tiny town under its castle hill, a few people
19  Neunzehnhundertdreiundzwanzig         "1923": Atatürk and two officers arrive on the little square
20  macht er sie zur Hauptstadt.          Atatürk on the wooden platform proclaims, "HAUPTSTADT!", people listen
21  Ihr Name ist Ankara.                  at the town entrance Atatürk pulls the cloth: the board says ANKARA; the
                                          people cheer, confetti
22  Eine Hauptstadt, fast aus dem         the crane lowers a floor onto a big new building, two builders guide it,
                                          Atatürk watches, proud
23  Nichts gebaut.                        time-lapse: the sun races, the crane sets the top floor (lifted from the
                                          ground, nothing grows out of it), builders hurry
24  Folge, um schlauer zu werden,         by the board ISTANBUL | ANKARA: Atatürk points at us, then at the board
25  und schreib in die Kommentare,        two locals ponder in front of the board (arms crossed)
26  ob du auch Istanbul getippt hättest.  everybody: Atatürk shrugs and shows the ISTANBUL card, "?"
Respectful: Atatürk is always dignified; no flags, no symbols, no violence, no weapons; the name ANKARA appears
only from shot 21 on (the town is just "eine kleine Stadt" before).
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import globe as G
from lib import tuerkei_people as TP
from lib import tuerkei1923 as W
from lib.core import key, smooth, linear, empty, mat, box, key_visible
from lib.rig import hold
from lib.tex import decal

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {1: 0.9, 2: 0.8, 4: 0.7, 5: 0.7, 8: 0.75, 13: 0.6, 14: 0.75, 19: 0.4, 20: 0.75, 21: 0.75, 22: 0.3,
            24: 0.8}                    # shot numbers after s22/s23 left (14.12.): 22-24 = s24-s26
CHECK_OK = {1: ["NO_FACE"],                     # the globe
            2: ["NO_FACE"],                     # aerial onto Istanbul
            6: ["BACK", "NO_FACE"],             # the two locals watch the ships (seen from behind, wanted)
            15: ["NO_FACE"], 18: ["NO_FACE"]}   # aerials over the steppe and the town
LR = C.look_rot
GZ = W.GZ
TX, MX, AX = W.TX, W.MX, W.AX
SA = TP.ATA_S                       # Atatürk's scale
SEAT = W.THRONE_SEAT_Z - W.THRONE[2]   # seat height above the dais


def POST_ENGINE(sc, quality):
    """Render settings of this video (same as 06-oetzi / 04-blitz, which rendered fine on the PC)."""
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
    ("Die Hauptstadt", 0.0),                    # 1  globe hook
    ("Denn", 0.15),                             # 2  aerial onto Istanbul
    ("regieren", -0.1),                         # 3  the throne hall
    ("ein riesiges", -0.1),                     # 4  the wall map
    ("Dann verliert", 0.25),                    # 5  the letter
    ("und fremde", -0.4),                       # 6  warships glide in
    ("Soldaten", 0.3),                          # 7  soldiers march
    ("Ein General", 0.25),                      # 8  Atatürk on the quay
    ("will ein", 0.15),                         # 9  the map room
    ("Aber nicht", 0.25),                       # 10 not the sultan's city
    ("Und nicht direkt", -0.25),                # 11 not by the sea
    ("wo feindliche", -0.2),                    # 12 a warship comes in
    ("anlegen", -0.25),                         # 13 the ship at the quay
    ("Also sucht", 0.2),                        # 14 the marker moves inland
    ("mitten im", -0.2),                        # 15 aerial over the steppe
    ("vom Wasser", -0.25),                      # 16 Atatürk on the outcrop
    ("Dort leben", 0.15),                       # 17 the dusty street
    ("zehntausend", -0.1),                      # 18 the tiny town
    ("Neunzehnhundertdreiundzwanzig", 0.1),     # 19 1923 on the square
    ("macht er", 0.25),                         # 20 the proclamation
    ("Ihr Name", -0.1),                         # 21 the reveal
    ("Folge", 0.1),                             # 24 CTA board
    ("und schreib", -0.15),                     # 25 locals ponder
    ("ob du", -0.2),                            # 26 everybody, "?"
]


# ------------------------------------------------------------------------------ helpers
def ist(m="day", ships=False, gangway=False):
    """Istanbul. ships=False: no warships (before the occupation, or not in view); gangway: the ship's gangway."""
    W.mood(m)
    K.only(W.LOC_IST)
    if not ships:
        W.ships_hide()
    if not gangway:
        K.hide("tk_gangway")


def ank(m="steppe", site=False):
    """The small town in the steppe. site=False: 1923, no construction site yet."""
    W.mood(m)
    K.only(W.LOC_ANK)
    if not site:
        W.site_hide()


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


def face_sit(loc, s, seat):
    """Face centre of a character sitting on a seat `seat` metres above loc."""
    return (loc[0], loc[1], loc[2] + seat + 0.02 * s + 1.01 * s)


def mid(*ps):
    return tuple(sum(c) / len(ps) for c in zip(*ps))


def along(p0, p1, f0, f1, f):
    t = max(0.0, min(1.0, (f - f0) / float(max(1, f1 - f0))))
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
    """Hides the lamps / trees / crates / houses standing near the line camera -> subject (all camera keys)."""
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


def sultan_on_throne(n, face_="neutral", changes=(), seed=3):
    """The sultan seated on his throne for the whole shot (feet on the dais)."""
    p = (TX, W.THRONE[1] - 0.12, W.THRONE[2])
    su = TP.make_sultan(p, 0.0, face=face_)
    K.sit(su, 1, seat_h=SEAT)
    TP.act(su, 1, n, seed=seed, look=False, idle=False, changes=changes)
    TP.seated(su, 1, n, SEAT)
    return su, p


def table_lean(ch, f, depth=18):
    """Leans over the map table, both hands flat on it."""
    key(ch.hips, f, rot=(D(depth), 0, 0))
    ch.pose(f, armL=(-52 + depth * 0.4, 0, 8), armR=(-52 + depth * 0.4, 0, -8), neck=(-depth * 0.6, 0, 0))


def board(name, loc, rot_z=0.0):
    """The end board on two legs (tk_board + the cards ISTANBUL | ANKARA): only after the reveal (shots 24-26)."""
    root = empty(name, loc)
    root.rotation_euler = (0, 0, rot_z)
    wm = mat("#6A4424", rough=0.8)
    for sx in (-1, 1):
        box(f"{name}_leg{sx}", (0.12, 0.12, 2.6), (sx * 1.2, 0.12, 1.3), wm, root, rot=(D(-6), 0, 0), bevel=0.01)
    box(f"{name}_frame", (2.8, 0.1, 1.8), (0, 0.04, 2.2), wm, root, bevel=0.02)
    decal(f"{name}_d", "tk_board.png", (2.6, 1.6), (0, -0.02, 2.2), root, rough=0.7)
    ci = decal(f"{name}_ist", "tk_card_istanbul.png", (1.1, 0.5), (-0.65, -0.035, 2.2), root, rough=0.6)
    ca = decal(f"{name}_ank", "tk_card_ankara.png", (1.1, 0.5), (0.65, -0.035, 2.2), root, rough=0.6)
    return root, ci, ca


def pulse(ob, f, k=1.18):
    key(ob, f - 1, scale=(1.0, 1.0, 1.0))
    key(ob, f + 3, scale=(k, k, k))
    key(ob, f + 8, scale=(1.0, 1.0, 1.0))


# ============================================================================== shots
def s01(x):  # Die Hauptstadt der Türkei ist nicht Istanbul. Obwohl dort fast dreimal so viele Menschen leben. — globe hook
    G.hook(x, lon=35.0, lat=39.0, view_deg=18, label_txt="TÜRKEI", patch="tuerkei",
           wrong=[dict(text="ISTANBUL", word="Istanbul", lon=28.98, lat=41.01)],
           pins=[dict(text="15 MIO.", lon=28.98, lat=41.01, word="dreimal", dot=False, off=(0.10, -0.07))])


def s02(x):  # Denn fast fünfhundert Jahre lang — the dive goes on: top-down onto Istanbul, tilt up to the palace
    ist("day")
    n = x.n
    px, py = W.PALACE
    # people on the promenade (small): two walk, a boatman rows
    a = TP.make_local("A1", 4, (-30.0, -5.0, GZ), D(-90))
    b = TP.make_local("A2", 1, (-26.0, -6.2, GZ), D(-90))
    a.walk(1, n, (-30.0, -5.0, GZ), (-27.0, -5.1, GZ), step_frames=9)
    b.walk(1, n, (-26.0, -6.2, GZ), (-23.4, -6.0, GZ), step_frames=9)
    TP.act(a, 1, n, seed=2, look=False, idle=False)
    TP.act(b, 1, n, seed=3, look=False, idle=False)
    bt = bpy.data.objects["tk_boat0"]
    key(bt, 1, loc=(-24.0, 4.0, W.SEA_Z + 0.05))
    key(bt, n + 20, loc=(-21.0, 5.0, W.SEA_Z + 0.05))
    linear(bt)
    fj = x.fw("fünfhundert", d=0.35)
    FX.say(None, "500 JAHRE", fj, anchor=(px, py + 4.0, 38.0), size=4.2, hold=n, tilt=-6, col="#E8A020")
    keys = [(1, (-34.0, -14.0, 118.0), (-34.0, -12.0, 0.0), 24),          # straight down (the globe dive goes on)
            (0.45, (-33.0, 4.0, 62.0), (-38.0, -26.0, 4.0), 26),
            (n, (-32.0, 17.0, 21.0), (px, py + 2.0, 15.0), 30)]
    c, t = cam(x, keys, hh=0.0)
    FX.aim_all()


def s03(x):  # regieren Sultane von Istanbul aus — the throne hall: the sultan on his throne, courtiers bow
    indoor(W.LOC_THRONE, "hall")
    n = x.n
    fb = x.f(0.2)
    su, sp = sultan_on_throne(n, "proud", changes=[(x.f(0.55), "smile")], seed=4)
    su.pose(x.f(0.3), armR=(-46, 0, -20))                     # a calm commanding gesture, open hand
    su.pose(x.f(0.5), armR=(-56, 0, -34))
    su.pose(n, armR=(-50, 0, -30))
    c0p, c1p = (TX - 1.8, 2.2, GZ), (TX + 1.8, 2.0, GZ)
    c0 = TP.make_courtier("Co0", 0, c0p, toward(c0p, sp, 34), face="neutral")
    c1 = TP.make_courtier("Co1", 1, c1p, toward(c1p, sp, -34), face="neutral")
    TP.act(c0, 1, n, seed=5, look=False, idle=False)
    TP.act(c1, 1, n, seed=6, look=False, idle=False)
    TP.bow(c0, fb, depth=24)
    TP.bow(c1, fb + 4, depth=22)
    lens = 28
    fc = face_sit(sp, su.s, SEAT)
    keys = [ck(1, (TX + 0.8, -4.2, 2.3), fc, lens, yf=0.6), ck(n, (TX + 0.5, -2.4, 2.25), fc, lens, yf=0.6)]
    clear(keys, sp)
    cam(x, keys)
    fill("S3fill", (TX + 1.2, -1.0, 3.0), (TX, 4.6, 2.0), power=260)
    FX.aim_all()


def s04(x):  # ein riesiges Reich. — the sultan points at the wall map: the red empire wipes in
    indoor(W.LOC_THRONE, "hall")
    n = x.n
    mx, my, mz = W.MAPWALL
    p = (TX + 2.7, 5.2, W.THRONE[2])
    c0, c1 = (TX + 3.5, 0.2, 2.5), (TX + 3.9, 0.9, 2.5)
    su = TP.make_sultan(p, toward(p, c0, 18), face="proud")
    fr = x.fw("riesiges", d=0.3)
    TP.act(su, 1, n, seed=7, look=False, changes=[(fr + 4, "smile")])
    TP.point_at(su, fr - 2, side="L", up=12, out=62, hold_to=n)
    su.pose(fr - 2, neck=(0, 0, 26))                           # looks at his map
    su.pose(fr + 14, neck=(0, 0, 6))                           # then proudly at us
    piv = empty("S4_reichpiv", (mx - 1.2, my - 0.04, mz))
    decal("S4_reich", "tk_map_reich.png", (2.4, 1.6), (1.2, 0, 0), piv, rough=0.7)
    key(piv, 1, scale=(0.01, 1.0, 1.0))
    key(piv, fr, scale=(0.01, 1.0, 1.0))
    key(piv, fr + 14, scale=(1.0, 1.0, 1.0))
    lens = 24
    look = (TX + 4.0, 6.0)
    keys = [ck(1, c0, face(p, su.s), lens, yf=0.55, look=look), ck(n, c1, face(p, su.s), lens, yf=0.55, look=look)]
    clear(keys, (mx, my))
    cam(x, keys)
    fill("S4fill", (TX + 3.0, 2.4, 3.0), (TX + 3.6, 5.6, 2.4), power=240)
    FX.aim_all()


def s05(x):  # Dann verliert das Reich den Ersten Weltkrieg, — the letter: shock, then sad
    indoor(W.LOC_THRONE, "hall")
    n = x.n
    fv = x.fw("verliert", d=0.25)
    su, sp = sultan_on_throne(n, "worried", changes=[(fv, "shock"), (fv + 14, "sad")], seed=8)
    lt = TP.letter("S5_letter")
    hold(su, lt, "R", loc=(0.0, -0.08, -0.86), rot=(D(60), 0, 0))
    su.pose(1, armR=(-62, 0, -12))
    su.pose(fv, armR=(-66, 0, -12), neck=(10, 0, 0))           # reads
    su.pose(fv + 14, armR=(-30, 0, -8), neck=(18, 0, 0))       # the hand sinks, the head too
    su.pose(n, armR=(-26, 0, -8), neck=(20, 0, 4))
    mp = (TX + 1.3, 2.6, GZ)
    me = TP.make_courtier("Me", 0, mp, toward(mp, sp, 30), face="worried")
    TP.act(me, 1, n, seed=9, look=False, idle=False)
    TP.bow(me, 6, depth=30)
    lens = 32
    fc = face_sit(sp, su.s, SEAT)
    keys = [ck(1, (TX - 1.0, 0.6, 2.25), fc, lens, yf=0.6), ck(n, (TX - 0.8, 1.3, 2.3), fc, lens, yf=0.6)]
    clear(keys, sp)
    cam(x, keys)
    fill("S5fill", (TX - 0.6, 1.8, 3.0), (TX, 4.8, 2.2), power=240)
    FX.aim_all()


def s06(x):  # und fremde — on the quay: two locals watch grey warships glide in
    ist("day", ships=True)
    n = x.n
    mp, wp = (-1.2, -2.0, GZ), (1.3, -2.5, GZ)
    me = TP.make_local("Me6", 4, mp, D(200), face="worried")
    wo = TP.make_local("Wo6", 1, wp, D(160), face="worried")
    TP.act(me, 1, n, seed=10, look=False, changes=[(x.f(0.5), "shock")])
    TP.act(wo, 1, n, seed=11, look=False)
    wo.pose(x.f(0.35), neck=(0, 0, 46))                         # turns to him, worried (profile)
    wo.pose(n, neck=(0, 0, 40))
    me.pose(x.f(0.45), armL=(-70, 0, 14))                       # shows the ships
    me.pose(n, armL=(-74, 0, 16))
    W.ship_sail("tk_ws0", 1, n, (46.0, 26.0), (30.0, 26.0))
    W.ship_sail("tk_ws1", 1, n, (78.0, 42.0), (64.0, 42.0))
    W.ship_sail("tk_ws2", 1, n, (110.0, 60.0), (97.0, 60.0))
    W.gulls("S6gull", (6.0, 12.0, 9.0), 1, n, n=4, seed=6, r=5.0)
    lens = 24
    keys = [(1, (-2.6, -7.4, 2.3), (8.0, 26.0, 0.2), lens), (n, (-2.2, -6.8, 2.35), (12.0, 26.0, 0.4), lens)]
    clear(keys, (0.0, -2.2))
    cam(x, keys)
    fill("S6fill", (-1.0, -5.6, 2.6), (0.0, -2.2, 1.8), power=180)
    FX.aim_all()


def s07(x):  # Soldaten besetzen die Stadt. — foreign soldiers march along the promenade, a merchant steps aside
    ist("day", ships=True)
    n = x.n
    W.ship_at("tk_ws0", 1, (10.0, 40.0))
    W.ship_at("tk_ws1", 1, (60.0, 64.0))
    W.ship_at("tk_ws2", 1, (-40.0, 80.0))
    sol = []
    for k, (sx, sy) in enumerate(((-4.4, -3.0), (-4.4, -4.4), (-6.2, -3.0), (-6.2, -4.4))):
        p0, p1 = (sx, sy, GZ), (sx + 3.4, sy, GZ)
        so = TP.make_soldier(f"So{k}", k % 2, p0, D(-90), face="neutral")
        TP.march(so, 1, n, p0, p1, step=9)
        TP.act(so, 1, n, seed=12 + k, look=False, idle=False, blink=k < 2)
        sol.append(so)
    mp0, mp1 = (1.8, -5.2, GZ), (2.4, -6.6, GZ)                    # steps aside towards the houses
    me = TP.make_local("Me7", 4, mp0, D(110), face="worried")
    fs = x.f(0.18)
    me.walk(fs, fs + 18, mp0, mp1, step_frames=9)
    K.turn(me, fs + 18, fs + 26, LR(mp0[:2], mp1[:2]), toward(mp1, (-2.0, -3.6), 0), loc=mp1)
    TP.act(me, fs + 18, n, seed=17, look=False, changes=[(fs + 20, "shock")])
    lens = 26
    head = mid(face(along((-4.4, -3.0, GZ), (-1.0, -3.0, GZ), 1, n, 1), 1.04),
               face(along((-4.4, -4.4, GZ), (-1.0, -4.4, GZ), 1, n, 1), 1.04))
    head2 = mid(face((-1.0, -3.0, GZ), 1.04), face((-1.0, -4.4, GZ), 1.04))
    keys = [ck(1, (6.6, -2.4, 1.6), head, lens, yf=0.6), ck(n, (7.4, -2.3, 1.62), head2, lens, yf=0.6)]
    clear(keys, (-3.0, -3.7))
    cam(x, keys)
    fill("S7fill", (5.0, -1.4, 2.6), (-2.0, -3.6, 1.8), power=200)
    FX.aim_all()


def s08(x):  # Ein General, den man heute Atatürk nennt, — Atatürk walks towards us on the quay, "ATATÜRK"
    ist("day")
    n = x.n
    fstop = x.f(0.55)
    p0, p1 = (-1.6, -4.6, GZ), (1.6, -4.3, GZ)
    c0, c1 = (6.8, -2.8, 1.95), (5.0, -3.3, 1.97)
    at = TP.make_ataturk(p0, D(-90), face="determined")
    at.walk(1, fstop, p0, p1, step_frames=10)
    K.turn(at, fstop, fstop + 8, LR(p0[:2], p1[:2]), toward(p1, c1, 8), loc=p1)
    fa = x.fw("Atatürk", d=0.5)
    TP.act(at, fstop, n, seed=18, look=False, changes=[(fa + 4, "proud")])
    of = []
    for k, (a0, a1) in enumerate((((-3.4, -3.5, GZ), (-0.4, -3.4, GZ)), ((-3.6, -5.7, GZ), (-0.6, -5.6, GZ)))):
        o = TP.make_officer(f"Of{k}", k, a0, D(-90), face="neutral")
        o.walk(1, fstop + 4, a0, a1, step_frames=10)
        TP.act(o, fstop + 4, n, seed=19 + k, look=False)
        of.append(o)
    FX.say(None, "ATATÜRK", fa, anchor=(p1[0] + 0.1, p1[1] + 0.2, 3.05), size=0.36, hold=n, tilt=-5, col="#D8302A")
    lens = 28
    keys = [ck(1, c0, face(p0, SA), lens), ck(fstop, mid(c0, c1), face(p1, SA), lens), ck(n, c1, face(p1, SA), lens)]
    clear(keys, p1)
    cam(x, keys)
    fill("S8fill", (4.6, -1.6, 2.7), (1.4, -4.3, 1.9), power=200)
    FX.aim_all()


def s09(x):  # will ein neues Land gründen. — the map room: Atatürk leans over the map table, the officers nod
    indoor(W.LOC_MAP, "maproom")
    K.hide("tk_m_chair0", "tk_m_chair1")
    n = x.n
    p = (MX - 0.2, -0.42, GZ)
    at = TP.make_ataturk(p, D(180), face="determined", hat=False)
    TP.act(at, 1, n, seed=21, look=False, idle=False, changes=[(x.f(0.25), "talk"), (x.f(0.7), "smile")])
    table_lean(at, 1, depth=14)
    table_lean(at, x.f(0.4), depth=18)
    at.pose(x.f(0.6), neck=(-14, 0, 0))                          # looks up at his officers
    o0p, o1p = (MX - 1.2, -0.55, GZ), (MX + 1.0, -0.5, GZ)
    o0 = TP.make_officer("Of0", 0, o0p, toward(o0p, (MX, 1.5), 0), face="curious")
    o1 = TP.make_officer("Of1", 1, o1p, toward(o1p, (MX, 1.5), 0), face="neutral")
    TP.act(o0, 1, n, seed=22, look=False, changes=[(x.f(0.6), "smile")])
    TP.act(o1, 1, n, seed=23, look=False, changes=[(x.f(0.5), "determined")])
    K.nod(o0, x.f(0.55), n=2, amp=10)
    K.nod(o1, x.f(0.45), n=2, amp=8)
    lens = 26
    fc = (p[0], p[1] + 0.34, GZ + 1.85)
    keys = [ck(1, (MX + 0.7, 3.4, 2.6), fc, lens, yf=0.62), ck(n, (MX + 0.5, 3.0, 2.5), fc, lens, yf=0.62)]
    cam(x, keys)
    fill("S9fill", (MX + 0.6, 2.6, 2.6), (MX - 0.2, -0.2, 1.8), power=200)
    FX.aim_all()


def s10(x):  # Aber nicht in der Stadt des Sultans. — the palace on the hill behind him: Atatürk shakes his head
    ist("day")
    n = x.n
    p = (-4.5, -1.8, GZ)
    c0, c1 = (-1.4, 3.6, 1.25), (-1.8, 3.2, 1.3)
    at = TP.make_ataturk(p, toward(p, c0, -6), face="neutral")
    fs = x.fw("Sultans", d=0.55)
    TP.act(at, 1, n, seed=24, look=False, changes=[(x.f(0.2), "worried"), (fs, "determined")])
    TP.present(at, x.f(0.15), side="R", hold_to=x.f(0.5))     # shows the palace behind him
    at.pose(x.f(0.15), neck=(0, 0, -30))
    at.pose(x.f(0.48), neck=(0, 0, 0))
    TP.arm_down(at, x.f(0.6), side="R")
    TP.nod_no(at, x.f(0.55), n=2, amp=16, dur=5)
    lens = 24
    look = (p[0] - 1.0, p[1] - 2.0)
    keys = [ck(1, c0, face(p, SA), lens, yf=0.55, look=look), ck(n, c1, face(p, SA), lens, yf=0.55, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S10fill", (-2.6, 1.4, 2.4), (-4.5, -1.8, 1.9), power=200)
    FX.aim_all()


def s11(x):  # Und nicht direkt am Meer, — the sea and far warships behind him: he shows the sea, shakes his head
    ist("day", ships=True)
    n = x.n
    W.ship_at("tk_ws0", 1, (40.0, 58.0))
    W.ship_sail("tk_ws1", 1, n, (-14.0, 84.0), (-20.0, 84.0))
    W.ship_at("tk_ws2", 1, (70.0, 110.0))
    p = (13.6, -1.7, GZ)
    c0, c1 = (14.8, -6.4, 1.95), (14.6, -5.8, 1.98)
    at = TP.make_ataturk(p, toward(p, c0, 10), face="determined")
    fm = x.fw("Meer", d=0.45)
    TP.act(at, 1, n, seed=25, look=False, changes=[(fm, "worried"), (fm + 14, "determined")])
    TP.present(at, x.f(0.12), side="L", hold_to=fm + 4)        # an open hand back towards the sea
    at.pose(x.f(0.12), neck=(0, 0, 34))
    at.pose(fm, neck=(0, 0, 8))
    TP.arm_down(at, fm + 8, side="L")
    TP.nod_no(at, fm + 4, n=2, amp=14, dur=5)
    W.gulls("S11gull", (16.0, 6.0, 7.5), 1, n, n=3, seed=11, r=4.0)
    lens = 26
    look = (p[0] + 0.6, p[1])
    keys = [ck(1, c0, face(p, SA), lens, yf=0.55, look=look), ck(n, c1, face(p, SA), lens, yf=0.55, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S11fill", (15.6, -4.6, 2.6), (13.6, -1.7, 1.9), power=200)
    FX.aim_all()


def s12(x):  # wo feindliche Kriegsschiffe — a grey warship comes in close along the quay, a boy watches
    ist("day", ships=True)
    K.hide("tk_boat3", "tk_crates2")                                 # moored where the ship comes in; by the lens
    n = x.n
    W.ship_sail("tk_ws0", 1, n, (82.0, 5.2), (58.0, 5.0), bob=0.05)
    W.ship_at("tk_ws1", 1, (30.0, 60.0))
    W.ship_at("tk_ws2", 1, (90.0, 90.0))
    bp = (31.0, -1.4, GZ)
    c0, c1 = (39.2, -4.6, 1.5), (38.6, -4.2, 1.55)
    boy = TP.make_local("Boy", 2, bp, toward(bp, c0, -38), face="curious")
    fk = x.fw("Kriegsschiffe", d=0.4)
    TP.act(boy, 1, n, seed=26, look=False, changes=[(fk, "shock")])
    boy.pose(1, neck=(-6, 0, -30))                               # looks at the ship
    boy.pose(fk, neck=(-8, 0, -38))
    boy.pose(fk + 2, armL=(-40, 0, 10), armR=(-40, 0, -10))       # hands up a little: shock
    boy.pose(n, armL=(-36, 0, 8), armR=(-36, 0, -8))
    lens = 24
    look = (30.0, 1.0)
    keys = [ck(1, c0, face(bp, boy.s), lens, yf=0.42, look=look), ck(n, c1, face(bp, boy.s), lens, yf=0.42, look=look)]
    clear(keys, bp)
    cam(x, keys)
    fill("S12fill", (36.4, -3.6, 2.4), (31.0, -1.4, 1.5), power=180)
    FX.aim_all()


def s13(x):  # anlegen können. — the ship at the quay, two sailors come down the gangway; Atatürk worried
    ist("day", ships=True, gangway=True)
    K.hide("tk_boat2")                                               # the ship lies where the boat was
    n = x.n
    W.ship_at("tk_ws0", 1, W.DOCK)
    W.ship_at("tk_ws1", 1, (-10.0, 60.0))
    W.ship_at("tk_ws2", 1, (70.0, 90.0))
    gx = W.DOCK[0] + 2.0
    sailors = []
    for k, (f0, a, b) in enumerate(((1, (gx, 1.3, 3.08), (gx, -3.2, GZ)), (12, (gx, 1.6, 3.08), (gx, -1.4, 0.9)))):
        so = TP.make_soldier(f"Sa{k}", 1 - k, a, 0.0, face="neutral")
        so.walk(f0, n + 6, a, b, step_frames=10)
        TP.act(so, 1, n, seed=27 + k, look=False, idle=False, blink=False)
        sailors.append(so)
    p = (21.2, -4.6, GZ)
    c0, c1 = (18.6, -7.4, 2.0), (18.9, -7.0, 2.05)
    at = TP.make_ataturk(p, toward(p, c0, 34), face="worried")
    TP.act(at, 1, n, seed=29, look=False, changes=[(x.f(0.6), "determined")])
    at.pose(1, neck=(-4, 0, -40))                                 # watches the sailors
    at.pose(x.f(0.55), neck=(0, 0, -6))                           # then looks at us
    TP.hands_back(at, 1)
    lens = 24
    look = (23.0, -1.5)
    keys = [ck(1, c0, face(p, SA), lens, yf=0.5, look=look), ck(n, c1, face(p, SA), lens, yf=0.5, look=look)]
    clear(keys, (23.0, -2.5))
    cam(x, keys)
    fill("S13fill", (19.6, -6.0, 2.6), (21.2, -4.6, 1.9), power=200)
    FX.aim_all()


def s14(x):  # Also sucht er eine kleine Stadt — the map room: the red marker moves inland (no names on the map)
    indoor(W.LOC_MAP, "maproom")
    K.hide("tk_m_chair0", "tk_m_chair1")
    n = x.n
    p = (MX - 0.42, -0.36, GZ)
    at = TP.make_ataturk(p, D(180), face="determined", hat=False)
    fs, fe = x.f(0.2), x.f(0.75)
    TP.act(at, 1, n, seed=30, look=False, idle=False, changes=[(fe + 2, "smile")])
    key(at.hips, 1, rot=(D(26), 0, 0))
    key(at.hips, n, rot=(D(28), 0, 0))
    at.pose(1, armL=(-78, 0, -6), armR=(-40, 0, -8), neck=(-6, 0, 0))
    at.pose(fs, armL=(-84, 0, -10))                               # the hand on the marker at the coast
    at.pose(fe, armL=(-62, 0, 10))                                # pushes it into the middle of the land
    at.pose(n, armL=(-60, 0, 10), neck=(-16, 0, 0))
    mk = TP.marker("S14_marker", s=1.3)
    ist_p = (W.MAP_IST[0], W.MAP_IST[1], W.MAP_Z + 0.004)
    cen_p = (W.MAP_CENTRE[0], W.MAP_CENTRE[1], W.MAP_Z + 0.004)
    key(mk, 1, loc=ist_p)
    key(mk, fs, loc=ist_p)
    key(mk, fe, loc=cen_p)
    smooth(mk)
    FX.sparkles((cen_p[0], cen_p[1], cen_p[2] + 0.25), fe + 1, n=8, spread=0.25, color="#FFE8A8", seed=4)
    lens = 26
    fc = (p[0], p[1] + 0.52, GZ + 1.78)
    look = (MX - 0.35, 0.55)
    keys = [ck(1, (MX - 0.1, 2.5, 2.2), fc, lens, yf=0.72, look=look),
            ck(n, (MX - 0.2, 2.25, 2.15), fc, lens, yf=0.72, look=look)]
    cam(x, keys)
    fill("S14fill", (MX + 0.4, 2.0, 2.4), (MX - 0.3, 0.4, 1.4), power=200)
    FX.aim_all()


def s15(x):  # mitten im Land, weit weg — aerial over the dry steppe onto the small town on its hill
    ank("steppe")
    n = x.n
    dp0, dp1 = (AX + 0.4, -92.0, W.ank_z(AX, -92.0) + 0.02), (AX + 0.4, -89.0, W.ank_z(AX, -89.0) + 0.02)
    dk = TP.donkey("Dk15", dp0, 0.0)
    TP.donkey_walk(dk, 1, n, dp0, dp1, step=10)
    ct = TP.cart("Ct15", (dp0[0], dp0[1] - 2.6, dp0[2]), D(180))
    key(ct, 1, loc=(dp0[0], dp0[1] - 2.7, dp0[2]))
    key(ct, n + 40, loc=(dp1[0], dp1[1] - 2.7 + 3.0 * 40 / max(1, n), dp1[2]))
    linear(ct)
    lens = 26
    keys = [(1, (AX + 70.0, -190.0, 96.0), (AX + 4.0, -40.0, 4.0), lens),
            (n, (AX + 22.0, -82.0, 30.0), (AX + 1.0, 14.0, 8.0), lens)]
    cam(x, keys, hh=0.0)
    FX.aim_all()


def s16(x):  # vom Wasser. — Atatürk on the rocky outcrop, hands behind his back, looks over the steppe
    ank("steppe")
    n = x.n
    ox, oy = W.OUTCROP
    p = (ox - 0.3, oy - 0.2, W.OUTCROP_Z + 0.02)
    c0, c1 = (ox + 1.2, oy - 4.0, 3.3), (ox + 1.5, oy - 3.5, 3.45)
    at = TP.make_ataturk(p, toward(p, (ox - 20.0, oy - 18.0)), face="curious")
    TP.act(at, 1, n, seed=31, look=False, changes=[(x.f(0.55), "determined")])
    TP.hands_back(at, 1)
    at.pose(1, neck=(0, 0, -18))                                   # scans the horizon
    at.pose(x.f(0.5), neck=(-2, 0, 14))
    at.pose(n, neck=(-2, 0, 22))
    lens = 26
    keys = [ck(1, c0, face(p, SA), lens, yf=0.58), ck(n, c1, face(p, SA), lens, yf=0.58)]
    cam(x, keys)
    fill("S16fill", (ox + 1.0, oy - 2.6, 4.6), p, power=220)
    FX.aim_all()


def s17(x):  # Dort leben damals nur ein paar — the dusty street: a boy leads a donkey cart towards us
    ank("steppe")
    n = x.n
    dp0, dp1 = (AX - 0.7, -6.6, GZ), (AX - 0.7, -9.2, GZ)
    dk = TP.donkey("Dk17", dp0, 0.0)
    TP.donkey_walk(dk, 1, n, dp0, dp1, step=10)
    ct = TP.cart("Ct17", (dp0[0], dp0[1] + 2.6, GZ), 0.0)
    key(ct, 1, loc=(dp0[0], dp0[1] + 2.6, GZ))
    key(ct, n + 40, loc=(dp1[0], dp1[1] + 2.6 - 2.6 * 40 / max(1, n), GZ))
    linear(ct)
    bp0, bp1 = (AX + 0.45, -7.2, GZ), (AX + 0.45, -9.8, GZ)
    boy = TP.make_local("Boy", 2, bp0, 0.0, face="smile")
    boy.walk(1, n, bp0, bp1, step_frames=9)
    TP.act(boy, 1, n, seed=32, look=False, idle=False, changes=[(x.f(0.5), "laugh")])
    op = (AX + 3.3, -10.2, GZ)
    om = TP.make_local("Old", 0, op, toward(op, (AX, -9.0), 0), face="smile")
    K.sit(om, 1, seat_h=0.45)
    TP.act(om, 1, n, seed=33, look=False, idle=False)
    TP.seated(om, 1, n, 0.45)
    TP.cheer_arm(om, x.f(0.3), side="R")                          # waves to the boy
    wp0, wp1 = (AX - 1.6, 4.0, GZ), (AX - 1.2, 1.6, GZ)
    wo = TP.make_local("Wo17", 1, wp0, 0.0, face="neutral")
    wo.walk(1, n, wp0, wp1, step_frames=9)
    TP.act(wo, 1, n, seed=34, look=False, idle=False)
    lens = 26
    keys = [ck(1, (AX + 2.0, -15.4, 1.7), face(along(bp0, bp1, 1, n, 1), boy.s), lens, yf=0.5, look=(AX, -6.0)),
            ck(n, (AX + 1.8, -14.6, 1.72), face(bp1, boy.s), lens, yf=0.5, look=(AX, -6.0))]
    clear(keys, (AX, -8.0))
    cam(x, keys)
    fill("S17fill", (AX + 1.6, -12.6, 2.4), (AX, -9.0, 1.4), power=200)
    FX.aim_all()


def s18(x):  # zehntausend Menschen. — high wide view: the tiny town under its castle hill, a few people
    ank("steppe")
    n = x.n
    for k, (a, b) in enumerate((((AX - 0.8, -4.0, GZ), (AX - 0.6, -1.0, GZ)), ((AX + 1.2, 3.0, GZ), (AX + 3.0, 1.0, GZ)),
                                ((AX - 4.0, 6.0, GZ), (AX - 1.4, 5.4, GZ)))):
        lo = TP.make_local(f"L18_{k}", k, a, 0.0, face="smile")
        lo.walk(1, n, a, b, step_frames=10)
        TP.act(lo, 1, n, seed=35 + k, look=False, idle=False, blink=False)
    lens = 24
    keys = [(1, (AX + 42.0, -48.0, 25.0), (AX - 2.0, 8.0, 5.0), lens), (n, (AX + 36.0, -42.0, 30.0), (AX - 2.0, 10.0, 6.0),
                                                                        lens)]
    cam(x, keys, hh=0.0)
    FX.aim_all()


def s19(x):  # Neunzehnhundertdreiundzwanzig — "1923": Atatürk and two officers arrive on the little square
    ank("steppe")
    n = x.n
    fstop = x.f(0.7)
    p0, p1 = (AX + 3.0, 6.4, GZ), (AX + 0.9, 1.8, GZ)
    c0, c1 = (AX - 1.0, -5.2, 1.95), (AX - 0.6, -4.4, 1.97)
    at = TP.make_ataturk(p0, 0.0, face="determined")
    at.walk(1, fstop, p0, p1, step_frames=10)
    K.turn(at, fstop, fstop + 8, LR(p0[:2], p1[:2]), toward(p1, c1, 4), loc=p1)
    TP.act(at, fstop, n, seed=38, look=False, changes=[(fstop + 4, "smile")])
    for k, (a, b) in enumerate((((AX + 4.6, 7.4, GZ), (AX + 2.6, 3.0, GZ)), ((AX + 1.8, 7.8, GZ), (AX - 0.4, 3.2, GZ)))):
        o = TP.make_officer(f"Of{k}", k, a, 0.0, face="neutral")
        o.walk(1, fstop + 2, a, b, step_frames=10)
        TP.act(o, fstop + 2, n, seed=39 + k, look=False)
    lp0, lp1 = (AX - 4.2, 0.4, GZ), (AX + 4.6, -0.8, GZ)
    l0 = TP.make_local("L19_0", 0, lp0, toward(lp0, p1, 20), face="curious")
    l1 = TP.make_local("L19_1", 1, lp1, toward(lp1, p1, -20), face="curious")
    TP.act(l0, 1, n, seed=41, look=False, changes=[(x.f(0.6), "smile")])
    TP.act(l1, 1, n, seed=42, look=False, changes=[(x.f(0.5), "excited")])
    FX.say(None, "1923", 4, anchor=(AX + 1.6, 3.6, 4.5), size=0.62, hold=n, tilt=-6, col="#1F9AE8")
    lens = 26
    keys = [ck(1, c0, face(along(p0, p1, 1, fstop, 1), SA), lens), ck(fstop, mid(c0, c1), face(p1, SA), lens),
            ck(n, c1, face(p1, SA), lens)]
    clear(keys, p1)
    cam(x, keys)
    fill("S19fill", (AX + 0.4, -3.0, 2.6), (AX + 0.9, 1.8, 1.9), power=200)
    FX.aim_all()


def s20(x):  # macht er sie zur Hauptstadt. — Atatürk on the platform proclaims, "HAUPTSTADT!"
    ank("steppe")
    n = x.n
    pz = W.PLATFORM_Z + 0.02
    p = (AX, 9.2, pz)
    c0, c1 = (AX + 0.7, 3.0, 1.6), (AX + 0.45, 3.9, 1.7)
    at = TP.make_ataturk(p, toward(p, c0, -4), face="determined")
    fh = x.fw("Hauptstadt", d=0.55)
    TP.act(at, 1, n, seed=43, look=False, changes=[(x.f(0.15), "talk"), (fh + 4, "proud")])
    TP.proclaim(at, x.f(0.25), side="R", hold_to=n)
    for k, (dx, dy) in enumerate(((-1.5, 10.4), (1.5, 10.4))):
        op = (AX + dx, dy, pz)
        o = TP.make_officer(f"Of{k}", k, op, toward(op, c0, 0), face="proud")
        TP.act(o, 1, n, seed=44 + k, look=False, changes=[(fh + 6, "smile")])
        TP.hands_back(o, 1)
    crowd = []
    for k, (cx, cy, kk) in enumerate(((AX - 2.7, 6.2, 0), (AX + 2.9, 6.0, 1), (AX - 4.1, 7.4, 3), (AX + 4.0, 7.6, 2))):
        cp = (cx, cy, GZ)
        lo = TP.make_local(f"L20_{k}", kk, cp, toward(cp, c0, 50 if cx < AX else -50), face="curious")
        TP.act(lo, 1, n, seed=46 + k, look=False, changes=[(fh + 4 + k, "excited")])
        lo.pose(1, neck=(-14, 0, 40 if cx > AX else -40))           # look up at him
        crowd.append(lo)
    FX.say(None, "HAUPTSTADT!", fh, anchor=(AX + 0.05, 9.0, 4.35), size=0.34, hold=n, tilt=-5, col="#D8302A")
    lens = 24
    keys = [ck(1, c0, face(p, SA), lens, yf=0.6), ck(n, c1, face(p, SA), lens, yf=0.6)]
    clear(keys, p)
    cam(x, keys)
    fill("S20fill", (AX + 1.0, 5.0, 3.0), (AX, 9.2, 2.9), power=220)
    FX.aim_all()


def s21(x):  # Ihr Name ist Ankara. — Atatürk pulls the cloth: the board says ANKARA, the people cheer
    ank("steppe")
    n = x.n
    sx, sy, _ = W.TOWN_SIGN
    sz = W.TOWN_SIGN_Z
    fr = x.fw("Ankara", d=0.5)
    # the name (shown only from the reveal on) and the cloth over the board
    nm = decal("S21_name", "tk_sign_ankara.png", (2.2, 0.8), (sx, sy - 0.06, sz), rough=0.8)
    show([nm], fr - 1)
    cl = box("S21_cloth", (2.5, 0.05, 1.04), (sx, sy - 0.12, sz), mat("#E8DECA", rough=0.85, noise=0.06), bevel=0.02)
    key(cl, 1, loc=(sx, sy - 0.12, sz), rot=(0, 0, 0), scale=(1.0, 1.0, 1.0))
    key(cl, fr - 1, loc=(sx, sy - 0.12, sz), rot=(0, 0, 0), scale=(1.0, 1.0, 1.0))
    key(cl, fr + 6, loc=(sx - 0.2, sy - 0.3, sz - 1.0), rot=(D(14), 0, D(-3)), scale=(1.0, 1.0, 0.55))
    key(cl, fr + 11, loc=(sx - 0.35, sy - 0.5, 0.1), rot=(D(30), 0, D(-4)), scale=(1.04, 1.4, 0.12))
    p = (sx - 1.9, sy - 0.7, GZ)
    c0, c1 = (sx - 0.5, sy - 6.6, 2.0), (sx - 0.4, sy - 5.8, 2.05)
    at = TP.make_ataturk(p, toward(p, c0, 14), face="smile")
    TP.act(at, 1, n, seed=50, look=False, changes=[(fr + 2, "proud"), (fr + 16, "laugh")])
    at.pose(1, armL=(-118, 0, 30))                                  # holds the cord at the board
    at.pose(fr - 3, armL=(-124, 0, 32))
    at.pose(fr + 3, armL=(-40, 0, 20))                              # pulls
    TP.present(at, fr + 12, side="L", hold_to=n)
    folk = []
    for k, (dx, dy, kk) in enumerate(((1.9, -1.2, 2), (2.9, -0.6, 1), (-3.3, -1.6, 0), (3.9, -1.8, 3))):
        lp = (sx + dx, sy + dy, GZ)
        lo = TP.make_local(f"L21_{k}", kk, lp, toward(lp, c0, 30 if dx < 0 else -30), face="curious")
        TP.act(lo, 1, fr + 2, seed=51 + k, look=False, changes=[(fr + 2, "excited"), (fr + 10, "laugh")])
        folk.append(lo)
    K.cheer(folk, fr + 3, n + 10, seed=5)
    K.confetti((sx, sy - 1.5, 0.0), fr + 2, n=60, spread=3.5, seed=21, dur=50, h=5.5)
    lens = 22
    look = (sx - 0.6, sy)
    keys = [ck(1, c0, face(p, SA), lens, yf=0.5, look=look), ck(n, c1, face(p, SA), lens, yf=0.5, look=look)]
    clear(keys, (sx, sy), keep=("tk_townsign",))
    cam(x, keys)
    fill("S21fill", (sx - 0.4, sy - 4.0, 2.8), (sx - 1.0, sy - 0.4, 1.9), power=220)
    FX.aim_all()


def site_state(done, skip=()):
    """Floor pieces: the ones in `done` at their home (built), the others waiting on the ground (skip: the piece
    the crane carries in this shot)."""
    for b, (_, _, nf) in enumerate(W.NEW_B):
        for k in range(nf):
            if (b, k) in skip:
                continue
            ob = bpy.data.objects[f"tk_new{b}_f{k}"]
            key(ob, 1, loc=W.new_home(b, k) if (b, k) in done else W.new_wait(b, k))


def s22(x):  # Eine Hauptstadt, fast aus dem — the crane lowers a floor onto a new building, builders guide it
    ank("build", site=True)
    n = x.n
    bx, by = W.BX, W.BY
    site_state({(0, 0), (0, 1), (1, 0)}, skip={(0, 2)})
    pc = bpy.data.objects["tk_new0_f2"]
    W.crane_carry(pc, -22, n + 4, W.new_wait(0, 2), W.new_home(0, 2), top=9.0)
    w0p, w1p = (bx - 11.2, by - 6.0, GZ), (bx + 3.4, by - 6.2, GZ)
    w0 = TP.make_local("B0", 3, w0p, toward(w0p, (bx - 8.0, by - 14.0), 0), face="determined")
    w1 = TP.make_local("B1", 3, w1p, toward(w1p, (bx - 8.0, by - 14.0), 0), face="talk")
    TP.act(w0, 1, n, seed=55, look=False)
    TP.act(w1, 1, n, seed=56, look=False, changes=[(x.f(0.6), "smile")])
    TP.guide(w0, 3, hold_to=n)
    TP.guide(w1, 6, hold_to=n)
    p = (bx - 6.2, by - 12.6, GZ)
    c0, c1 = (bx - 9.6, by - 18.4, 1.9), (bx - 9.1, by - 17.4, 2.3)
    at = TP.make_ataturk(p, toward(p, c0, 34), face="proud")
    TP.act(at, 1, n, seed=57, look=False, changes=[(x.f(0.5), "smile")])
    TP.hands_hips(at, 1)
    at.pose(1, neck=(-16, 0, -30))                                  # looks up at the building
    at.pose(x.f(0.6), neck=(-4, 0, -6))
    lens = 20
    look = (bx - 5.0, by - 4.0)
    keys = [ck(1, c0, face(p, SA), lens, yf=0.34, look=look), ck(n, c1, face(p, SA), lens, yf=0.34, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S22fill", (bx - 8.0, by - 15.6, 2.8), p, power=220)
    FX.aim_all()


def s23(x):  # Nichts gebaut. — time-lapse: the sun races, the crane sets the top floor
    ank("build", site=True)
    n = x.n
    bx, by = W.BX, W.BY
    site_state({(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)}, skip={(0, 3)})
    W.crane_carry(bpy.data.objects["tk_new0_f3"], -4, n + 2, W.new_wait(0, 3), W.new_home(0, 3), top=13.0)
    sun = bpy.data.objects.get("Sun")
    if sun is not None:                                             # the day races by
        key(sun, 1, rot=(D(90 - 24), 0, D(-80)))
        key(sun, n, rot=(D(90 - 52), 0, D(30)))
        linear(sun)
    for k, (a, b) in enumerate((((bx - 14.0, by - 10.0, GZ), (bx - 2.0, by - 9.0, GZ)),
                                ((bx + 6.0, by - 9.0, GZ), (bx - 6.0, by - 10.0, GZ)),
                                ((bx + 8.0, by + 12.0, GZ), (bx + 14.0, by + 6.0, GZ)))):
        wk = TP.make_local(f"B23_{k}", 3, a, 0.0, face="smile")
        K.run(wk, 1, n, a, b, step=5)                                # time-lapse: everybody hurries
        TP.act(wk, 1, n, seed=58 + k, look=False, idle=False, blink=False)
    lens = 22
    keys = [(1, (bx - 34.0, by - 34.0, 8.0), (bx + 2.0, by + 6.0, 7.0), lens),
            (n, (bx - 28.0, by - 30.0, 26.0), (bx + 2.0, by + 6.0, 6.0), lens)]
    cam(x, keys, hh=0.0)
    FX.aim_all()


def cta_set():
    """The square after the reveal (shots 24-26): the town built (crane parked), the board ISTANBUL | ANKARA."""
    ank("build", site=True)
    site_state({(b, k) for b, (_, _, nf) in enumerate(W.NEW_B) for k in range(nf)})
    W.crane_idle(1, W.new_home(1, 2), z=12.0)
    return board("Board", (AX - 3.4, 7.2, 0.0), 0.0)


def s24(x):  # Folge, um schlauer zu werden, — by the board: Atatürk points at us, then at the board
    bd, ci, ca = cta_set()
    n = x.n
    p = (AX - 1.3, 5.4, GZ)
    c0, c1 = (AX - 1.9, 1.2, 1.95), (AX - 1.85, 1.7, 1.95)
    at = TP.make_ataturk(p, toward(p, c0, -6), face="smile")
    fp = x.f(0.1)
    TP.act(at, 1, n, seed=61, look=False, changes=[(fp, "talk"), (x.f(0.55), "smile")])
    TP.point_at(at, fp, side="L", up=-2, hold_to=x.f(0.45))          # "you!"
    TP.arm_down(at, x.f(0.52), side="L")
    TP.present(at, x.f(0.6), side="R", hold_to=n)                    # the board
    at.pose(x.f(0.6), neck=(0, 0, -24))
    at.pose(n, neck=(0, 0, -8))
    K.nod(at, x.f(0.2), n=1, amp=8)
    lens = 24
    look = (AX - 2.2, 6.2)
    keys = [ck(1, c0, face(p, SA), lens, yf=0.52, look=look), ck(n, c1, face(p, SA), lens, yf=0.52, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S24fill", (AX - 1.0, 2.8, 2.6), (AX - 1.8, 6.0, 2.0), power=220)
    FX.aim_all()


def s25(x):  # und schreib in die Kommentare, — two locals ponder in front of the board
    bd, ci, ca = cta_set()
    n = x.n
    op, wp = (AX - 3.7, 5.2, GZ), (AX - 2.3, 5.0, GZ)
    c0, c1 = (AX - 2.7, 1.6, 1.85), (AX - 2.8, 2.0, 1.86)
    om = TP.make_local("Old", 0, op, toward(op, c0, -12), face="curious")
    wo = TP.make_local("Wo25", 1, wp, toward(wp, c0, 14), face="curious")
    fq = x.f(0.4)
    TP.act(om, 1, n, seed=62, look=False, changes=[(fq + 8, "smile")])
    TP.act(wo, 1, n, seed=63, look=False, changes=[(fq, "worried"), (fq + 16, "curious")])
    TP.ponder(om, 6, tilt=10, hold_to=n)
    TP.hands_hips(wo, 8)
    wo.pose(fq, neck=(-8, -6, 30))                                   # glances back at the board
    wo.pose(fq + 14, neck=(0, 6, 2))                                 # then at us
    om.pose(fq + 8, neck=(-6, -8, -24))
    lens = 26
    fc = mid(face(op, om.s), face(wp, wo.s))
    keys = [ck(1, c0, fc, lens, yf=0.5), ck(n, c1, fc, lens, yf=0.5)]
    clear(keys, fc)
    cam(x, keys)
    fill("S25fill", (AX - 2.0, 2.8, 2.6), (AX - 3.0, 5.1, 1.8), power=200)
    FX.aim_all()


def s26(x):  # ob du auch Istanbul getippt hättest. — everybody: Atatürk shrugs and shows the ISTANBUL card, "?"
    bd, ci, ca = cta_set()
    n = x.n
    pa = (AX - 1.6, 4.5, GZ)
    lp = [(AX - 3.9, 5.3, GZ, 0), (AX + 0.4, 5.4, GZ, 1), (AX - 5.0, 4.6, GZ, 2)]
    c0, c1 = (AX - 1.8, 0.6, 2.0), (AX - 1.8, 1.1, 2.0)
    at = TP.make_ataturk(pa, toward(pa, c0, 0), face="curious")
    fi = x.fw("Istanbul", d=0.3)
    fs = max(4, fi - 8)
    TP.act(at, 1, n, seed=64, look=False, changes=[(fs, "curious"), (x.f(0.7), "smile")])
    TP.shrug(at, fs, hold_=12)
    TP.present(at, fi + 4, side="R", hold_to=n)                       # the ISTANBUL card
    at.pose(fi + 4, neck=(0, 0, -22))
    at.pose(n, neck=(0, 0, -4))
    pulse(ci, fi + 4)
    for k, (lx, ly, lz, kk) in enumerate(lp):
        q = (lx, ly, lz)
        lo = TP.make_local(f"L26_{k}", kk, q, toward(q, c0, 12 if lx < pa[0] else -12), face="curious")
        TP.act(lo, 1, n, seed=65 + k, look=False, changes=[(fi + 6 + 2 * k, "smile")])
        if k == 0:
            TP.ponder(lo, 8, tilt=8, hold_to=n)
        lo.pose(fi + 6, neck=(0, 0, 18 if lx > pa[0] else -18))
    fq = x.fw("getippt", d=0.6)
    FX.say(None, "?", fq, anchor=(pa[0], pa[1] + 0.05, 3.25), size=0.66, hold=n, tilt=-8, col="#FF2E88")
    lens = 20
    look = (AX - 2.0, 5.6)
    keys = [ck(1, c0, face(pa, SA), lens, yf=0.5, look=look), ck(n, c1, face(pa, SA), lens, yf=0.5, look=look)]
    clear(keys, pa)
    cam(x, keys)
    fill("S26fill", (AX - 1.0, 2.2, 2.6), (AX - 2.0, 5.0, 1.9), power=220)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19,
                   s20, s21, s24, s25, s26], no_stop_cut=True)   # s22/s23 (the crane, "Eine Hauptstadt,
#                  fast aus dem Nichts gebaut.") are out: the voice of 14.12. has no such sentence
