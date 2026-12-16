"""11-panama: "Der Panamahut kommt gar nicht aus Panama" (around 1850 thousands of gold diggers travel through Panama
to California and buy light straw hats there; the canal workers of 1906 wear them; President Theodore Roosevelt is
photographed in one at the construction site and the photo goes round the world; the hats are woven by hand in
Ecuador from the leaves of the toquilla palm). World: tools/blender/lib/panama1906.py, characters:
tools/blender/lib/panama_people.py, textures: tools/textures/make_textures_panama.py.

Shot list (placeholder timing 3.22 words/s, timing.json 46.3 s; re-run cue_timing.py on the real voice):
 1  Der Panamahut kommt gar nicht aus      globe hook: the red X on PANAMA (no other label: Ecuador stays hidden),
    Panama. Obwohl er genau so heißt.     the dive
 2  Denn früher wird er vor allem dort     the fall from the sky onto the harbour market, the camera tilts onto the
    verkauft.                              hat stall: the seller holds up a straw hat
 3  Vor über hundertfünfzig Jahren reisen  gold diggers (pickaxe, gold pan, bedrolls) come down the jungle path
    Tausende                               towards us, a long line of tiny diggers up the hill, "150 JAHRE"
 4  Goldsucher durch Panama nach           the hero digger at the signpost KALIFORNIEN shows the way, the others
    Kalifornien.                           walk past
 5  In der Hitze kaufen sie                the digger sweats at the hat stall and fans himself (sun, heat)
 6  leichte Strohhüte.                     he takes a straw hat from the seller and puts it on: big grin
 7  Und nehmen sie mit nach Hause.         men in straw hats go up the gangway of the paddle steamer, one waves from
                                           the deck
 8  Später bauen die USA in Panama einen   1906: the steam shovel digs into the face and dumps the clay into a car,
                                           a worker shovels
 9  riesigen Kanal,                        high wide view of the giant terraced cut, the little train
10  eine Wasserstraße quer durchs Land.    aerial: a steamship in the finished canal between the green hills
11  Viele Arbeiter tragen dieselben Hüte.  a row of workers, all in the same straw hat; the front one pushes his hat
                                           back and grins
12  Neunzehnhundertsechs besucht der       "1906": Roosevelt walks into the cut (white suit, straw hat), workers
    amerikanische                          wave
13  Präsident Theodore Roosevelt           close: Roosevelt grins and tips his hat, "ROOSEVELT"
14  die Baustelle.                         Roosevelt on the front deck of the steam shovel shows the whole site
15  Auf einem Foto trägt er so einen Hut.  the photographer behind his box camera on the tripod, Roosevelt proud on
                                           the shovel, the flash on "Hut", push in on the hat
16  Das Foto geht um die Welt.             a city street: the newsboy holds up the paper with the photo, papers fly
17  Also will bald jeder so einen          the hat shop PANAMAHUT: a young woman tries a hat on, people queue, the
    Panamahut.                             shopkeeper shows a hat in the door
18  Aber gemacht wird er ganz woanders.    the shopkeeper at the map board: the red route wipes in from Panama south
19  Weiter im Süden, in Ecuador.           aerial south over the green hills down to the village, "ECUADOR"
20  Dort flechten Menschen ihn von Hand,   the weaver bent over the hat on its wooden form weaves the brim, strands
                                           drying on the line behind her
21  aus den Blättern einer palmenartigen   the leaf cutter picks a young fan leaf from the toquilla plant and holds
    Pflanze.                               it up
22  Für einen besonders feinen Hut         close: the weaver lifts the hat and shows the fine weave (sparkle)
23  brauchen sie Monate.                   time-lapse: the sun races, night, day, night; she weaves on, the brim
                                           grows, "MONATE"
24  Der Panamahut ist also eigentlich      the weaver stands up and holds up the finished fine hat
25  ein Ecuadorhut.                        the tag ECUADORHUT on the hat (it pops), villagers cheer
26  Folge, um schlauer zu werden,          the weaver puts the hat on and tips it
27  und schreib in die Kommentare,         the old villager and the boy ponder, the weaver nods
28  welches Ding noch einen falschen       everybody: the weaver shrugs with both arms, "?"
    Namen trägt.
No flags anywhere; no weapons; Ecuador is named only from shot 19 on (the globe has no label for it).
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import globe as G
from lib import panama_people as PP
from lib import panama1906 as W
from lib.core import key, smooth, linear, empty, mat, box, key_visible, sphere
from lib.rig import hold, hold_up
from lib.tex import decal

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {1: 0.9, 2: 0.85, 4: 0.8, 6: 0.8, 7: 0.7, 8: 0.7, 12: 0.6, 13: 0.7, 15: 0.75, 16: 0.7, 17: 0.75,
            18: 0.8, 19: 0.75, 20: 0.6, 21: 0.75, 22: 0.7, 23: 0.1, 25: 0.7, 26: 0.8, 28: 0.7}
CHECK_OK = {1: ["NO_FACE"],                     # the globe
            2: ["NO_FACE"],                     # the fall from the sky (the seller's face comes at the end)
            7: ["BACK"],                        # the men going up the gangway are seen from behind (wanted)
            9: ["NO_FACE"], 10: ["NO_FACE"],    # aerials over the cut and the finished canal
            19: ["NO_FACE"]}                    # aerial over the hills of Ecuador
LR = C.look_rot
GZ = W.GZ
JX, CX, WX, SX, EX = W.JX, W.CX, W.WX, W.SX, W.EX
SR = PP.ROO_S
SW = PP.WEA_S
SEAT = W.STOOL_H


def POST_ENGINE(sc, quality):
    """Render settings of this video (same as 07-tuerkei / 09-edison, which rendered fine on the PC)."""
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
    ("Der Panamahut", 0.0),                     # 1  globe hook
    ("Denn", 0.15),                             # 2  the fall onto the market
    ("Vor über", 0.25),                         # 3  the diggers on the jungle path
    ("Goldsucher", -0.2),                       # 4  the signpost KALIFORNIEN
    ("In der Hitze", -0.25),                    # 5  sweating at the hat stall
    ("leichte Strohhüte", -0.2),                # 6  he puts the hat on
    ("Und nehmen", 0.3),                        # 7  up the gangway
    ("Später", 0.2),                            # 8  the steam shovel
    ("riesigen", -0.3),                         # 9  the giant cut
    ("Wasserstraße", 0.0),                      # 10 the finished canal
    ("Viele Arbeiter", 0.25),                   # 11 the workers' hats
    ("Neunzehnhundertsechs", 0.15),             # 12 Roosevelt arrives
    ("Präsident", -0.35),                        # 13 Roosevelt close
    ("die Baustelle", -0.3),                   # 14 on the shovel
    ("Auf einem", 0.2),                         # 15 the photo, the flash
    ("Das Foto", 0.2),                          # 16 the newspapers
    ("Also will", 0.2),                         # 17 the hat shop
    ("Aber gemacht", 0.25),                     # 18 the map board
    ("Weiter im", -0.2),                        # 19 aerial to Ecuador
    ("Dort flechten", 0.2),                     # 20 the weaver
    ("aus den Blättern", 0.2),                  # 21 the toquilla leaf
    ("Für einen", -0.3),                        # 22 the fine weave
    ("brauchen", -0.25),                        # 23 months (time-lapse)
    ("Der Panamahut ist", 0.0),               # 24 the finished hat
    ("ein Ecuadorhut", -0.25),                  # 25 the tag ECUADORHUT
    ("Folge", 0.25),                            # 26 CTA: hat on, tip
    ("und schreib", 0.05),                     # 27 villagers ponder
    ("welches Ding", -0.2),                     # 28 everybody, "?"
]


# ------------------------------------------------------------------------------ helpers
def setloc(loc, m):
    W.mood(m)
    K.only(loc)


def cam(x, keys, ease=True, hh=0.02):
    """Camera path + a light hand-held float (the camera never stands still)."""
    c, t = K.cam_path(x, keys, ease=ease)
    if hh:
        K.handheld(t, x.n, amp=hh)
    return c, t


def fill(name, src, dst, power=200):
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


def fwd(p, rz, d):
    """The point d metres in front of something at p turned rz."""
    return (p[0] + math.sin(rz) * d, p[1] - math.cos(rz) * d, p[2] if len(p) > 2 else 0.0)


def side(p, rz, d):
    """The point d metres to the local +X side (the character's left hand) of something at p turned rz."""
    return (p[0] + math.cos(rz) * d, p[1] + math.sin(rz) * d, p[2] if len(p) > 2 else 0.0)


def aimt(c, head, lens, yf=0.62, look=None):
    """Camera target that puts the face `head` at yf of the frame height (from the bottom) for a camera at c
    (vertical 9:16 frame, 36 mm sensor on the height); look = (x, y) to centre horizontally (default: the face)."""
    t = math.atan(18.0 / lens)
    d = math.hypot(head[0] - c[0], head[1] - c[1])
    p = math.atan2(head[2] - c[2], d) - math.atan((2.0 * yf - 1.0) * math.tan(t))
    lx, ly = (look[0], look[1]) if look else (head[0], head[1])
    d2 = math.hypot(lx - c[0], ly - c[1])
    return (lx, ly, c[2] + d2 * math.tan(p))


def ck(fr, c, head, lens, yf=0.6, look=None):
    return (fr, c, aimt(c, head, lens, yf, look), lens)


def clear(keys, target, keep=(), margin=0.6):
    """Hides the palms / stalls / crates / lamps standing near the line camera -> subject (all camera keys)."""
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


def pulse(ob, f, k=1.18):
    key(ob, max(1, f - 1), scale=(1.0, 1.0, 1.0))
    key(ob, f + 3, scale=(k, k, k))
    key(ob, f + 8, scale=(1.0, 1.0, 1.0))


def jz(x, y):
    return W.jungle_z(x, y)


def jp(y, dx=0.0):
    """A point on the jungle path at y (dx metres beside its middle), feet height."""
    x = W.path_x(y) + dx
    return (x, y, jz(x, y) + 0.05)                    # (the path ribbon lies 3 cm above the ground)


def pick_up(ch, name="Pick", side_="R"):
    """The pickaxe carried upright in the hand (the head beside the shoulder, never over the face)."""
    pk = PP.pickaxe(name)
    hold(ch, pk, side_, loc=(0.0, -0.02, -0.8), rot=(D(180), 0, 0))
    return pk


def pan_in(ch, name, f, side_="L", ax=-62):
    """The gold pan held forward, its face tilted up towards the viewer (the nugget shines)."""
    gp = PP.gold_pan(name)
    hold_up(ch, gp, side_, [(f, ax, 0, -52)], loc=(0.0, -0.1, -0.88))
    return gp


def lean_shovel(ch, f, name, side_="R"):
    """Leans on a shovel: the hand on the grip at chest height, the blade on the ground."""
    sh = PP.shovel(name)
    hold_up(ch, sh, side_, [(f, -66, 0, 0)], loc=(0.0, 0.0, -0.78))
    return sh


# ------------------------------------------------------------------------------ set helpers
def market(m="market"):
    setloc(W.LOC_MARKET, m)


def jungle():
    setloc(W.LOC_JUNGLE, "jungle")


def canal():
    setloc(W.LOC_CANAL, "canal")


def city():
    setloc(W.LOC_CITY, "city")                      # (the route is not on the map: only shot 18 wipes it in)


def ecuador():
    setloc(W.LOC_ECUADOR, "ecuador")


def seller(n, face_="smile", changes=(), seed=3):
    """The hat seller behind his table (faces -Y)."""
    se = PP.make_seller("Sel", 0, W.SELLER, 0.0, face=face_)
    PP.act(se, 1, n, seed=seed, look=False, changes=changes)
    return se


def weaver_seated(n, face_="smile", changes=(), seed=40, hat=False):
    """The weaver on her low stool for the whole shot (feet forward, re-seated every 24 frames)."""
    we = PP.make_weaver(W.WEAVER, 0.0, face=face_, hat=hat)
    K.sit(we, 1, seat_h=SEAT)
    PP.act(we, 1, n, seed=seed, look=False, idle=False, changes=changes)
    PP.seated(we, 1, n, SEAT)
    return we


def weave_stand(name, progress=0.6):
    """The wooden stand in front of the weaver with the hat on its form (the brim at FORM_Z, where her hands
    are)."""
    x, y = W.WEAVER[0], W.WEAVER[1] - 0.78
    root = empty(f"{name}_stand", (x, y, 0.0))
    wm = mat("#7A5434", rough=0.7)
    box(f"{name}_post", (0.07, 0.07, FORM_Z - 0.12), (0, 0, (FORM_Z - 0.12) / 2), wm, root, bevel=0.01)
    box(f"{name}_foot", (0.5, 0.5, 0.06), (0, 0, 0.03), wm, root, bevel=0.01)
    C.cylinder(f"{name}_form", 0.2, 0.22, (0, 0, FORM_Z - 0.01), mat("#9A6A40", rough=0.6), root, verts=16)
    hw = PP.hat_wip(f"{name}_hat", progress=progress, seed=3)
    hw.parent = root
    hw.location = (0, 0, FORM_Z)
    return root, hw


FORM_Z = 0.98


# ============================================================================== shots
def s01(x):  # Der Panamahut kommt gar nicht aus Panama. Obwohl er genau so heißt. — globe hook
    G.hook(x, lon=-80.0, lat=8.4, view_deg=12, label_txt="", patch="panama",      # 16.12.: closer, the map fills
           wrong=[dict(text="PANAMA", word="Panama", lon=-79.52, lat=8.98)])


def s02(x):  # Denn früher wird er vor allem dort verkauft. — the fall onto the market, the seller shows a hat
    market()
    n = x.n
    fv = x.fw("verkauft", d=0.75)
    sp = W.SELLER
    se = seller(n, "smile", changes=[(fv, "laugh")], seed=3)
    hat = PP.straw_hat("Hat2", se.s)
    PP.show_hat(se, hat, "R", max(6, fv - 10), n)
    se.pose(fv, neck=(0, 0, 8))
    # the market lives: a customer at the stall, the fruit seller, a digger walks by
    bu = PP.make_digger("D2b", 2, W.BUYER, toward(W.BUYER, sp, 25), face="curious", roll=True)
    PP.act(bu, 1, n, seed=4, look=False, changes=[(fv + 2, "smile")])
    fs = PP.make_seller("Sel2", 1, (-6.8, -2.3, GZ), 0.0, face="smile")
    PP.act(fs, 1, n, seed=5, look=False)
    fs.pose(x.f(0.5), armR=(-60, 0, 10))
    a0, a1 = (4.4, -4.6, GZ), (2.2, -4.7, GZ)
    wa = PP.make_digger("D1b", 1, a0, 0.0, face="smile", roll=True)
    wa.walk(1, n, a0, a1, step_frames=10)
    PP.act(wa, 1, n, seed=6, look=False, idle=False)
    lens = 30
    c2 = (0.9, -6.0, 1.95)
    keys = [(1, (0.6, -5.0, 70.0), (0.4, -3.0, 0.0), 24),                 # straight down (the globe dive goes on)
            (0.5, (0.8, -8.0, 16.0), (0.2, -1.2, 0.8), 26),
            ck(n, c2, face(sp, se.s), lens, yf=0.6, look=(0.15, -1.6))]
    clear(keys, sp)
    cam(x, keys, hh=0.0)
    fill("S2fill", (1.2, -4.6, 2.8), (0.0, -1.6, 1.9), power=160)
    FX.aim_all()


def s03(x):  # Vor über hundertfünfzig Jahren reisen Tausende — diggers on the jungle path, the long line uphill
    jungle()
    n = x.n
    out = []
    plan = [(0, 9.4, 0.0), (1, 11.2, -0.5), (2, 13.0, 0.4), (3, 14.9, -0.3)]
    for k, (kk, y0, dx) in enumerate(plan):
        p0, p1 = jp(y0, dx), jp(y0 - 2.4, dx)
        d = PP.make_digger(f"D{k}", kk, p0, 0.0, face="determined" if k == 0 else "neutral")
        d.walk(1, n, p0, p1, step_frames=10)
        PP.act(d, 1, n, seed=10 + k, look=False, idle=False, blink=k < 2,
               changes=[(x.f(0.5), "smile")] if k == 0 else ())
        out.append(d)
    pick_up(out[0], "Pick3")
    pan_in(out[1], "Pan3", 1)
    sh = PP.shovel("Shov3")
    hold(out[2], sh, "R", loc=(0.0, -0.02, -0.8), rot=(D(180), 0, 0))
    W.procession("Pro3_", 1, n, [26.0, 28.5, 31.0, 40.0, 42.4, 52.0, 55.0, 66.0, 69.0, 82.0, 86.0, 104.0, 108.0,
                                 126.0, 131.0], speed=1.3, seed=3)
    fh = x.fw("hundertfünfzig", d=0.3)
    top = jp(60.0)
    FX.say(None, "150 JAHRE", fh, anchor=(top[0] - 5.0, 60.0, top[2] + 9.0), size=2.4, hold=n, tilt=-6,
           col="#E8A020")
    lens = 30
    h0 = face(along(jp(9.4), jp(7.0), 1, n, 1), out[0].s)
    h1 = face(along(jp(9.4), jp(7.0), 1, n, n), out[0].s)
    c0, c1 = (W.path_x(3.0) + 1.3, 3.0, 1.85), (W.path_x(1.6) + 1.2, 1.6, 1.85)
    look = (W.path_x(10.0), 10.0)
    keys = [ck(1, c0, h0, lens, yf=0.55, look=look), ck(n, c1, h1, lens, yf=0.55, look=look)]
    clear(keys, (h1[0], h1[1]))
    cam(x, keys)
    fill("S3fill", (c1[0], c1[1] + 1.0, 2.6), h1, power=200)
    FX.aim_all()


def s04(x):  # Goldsucher durch Panama nach Kalifornien. — the signpost KALIFORNIEN, the hero shows the way
    jungle()
    n = x.n
    sx, sy = W.SIGN
    p = jp(-2.2, 0.4)
    c0, c1 = (sx - 1.0, sy - 6.6, 1.95), (sx - 0.8, sy - 6.0, 1.95)
    d0 = PP.make_digger("D0", 0, p, toward(p, c0, -18), face="smile")
    fk = x.fw("Kalifornien", d=0.7)
    PP.act(d0, 1, n, seed=20, look=False, changes=[(fk - 12, "excited"), (fk + 6, "laugh")])
    pick_up(d0, "Pick4")
    PP.point_at(d0, fk - 10, side="L", up=22, out=58, hold_to=n)
    d0.pose(fk - 10, neck=(0, -6, 34))                                   # looks at the arrow
    d0.pose(fk + 8, neck=(0, 0, 6))                                      # then grins at us
    # the others come down the path and walk on past the sign
    for k, (kk, y0, dx) in enumerate(((1, 2.6, -0.6), (2, 4.4, 0.3), (3, 6.4, -0.4))):
        a0, a1 = jp(y0, dx), jp(y0 - 3.0, dx + 0.6)
        d = PP.make_digger(f"D4_{k}", kk, a0, 0.0, face="smile")
        d.walk(1, n, a0, a1, step_frames=10)
        PP.act(d, 1, n, seed=21 + k, look=False, idle=False, blink=False)
        if k == 0:
            pan_in(d, "Pan4", 1)
    lens = 22
    look = ((p[0] + sx) / 2, (p[1] + sy) / 2)
    keys = [ck(1, c0, face(p, d0.s), lens, yf=0.58, look=look), ck(n, c1, face(p, d0.s), lens, yf=0.58, look=look)]
    clear(keys, p, keep=("pa_j_sign",))
    cam(x, keys)
    fill("S4fill", (sx - 1.0, sy - 3.0, 2.6), face(p, d0.s), power=200)
    FX.aim_all()


def s05(x):  # In der Hitze kaufen sie — the digger sweats at the hat stall and fans himself
    market()
    n = x.n
    sp = W.SELLER
    p = W.BUYER
    c0, c1 = (-2.9, -7.0, 1.9), (-2.6, -6.5, 1.92)
    # (PC 15.12.: body 34 deg + head 26 deg away from the lens showed the brown side of the head next to the face
    #  like a box over the eye: body and head turned less)
    d0 = PP.make_digger("D0", 0, p, toward(p, c0, 12), face="worried")
    PP.act(d0, 1, n, seed=30, look=False, changes=[(x.f(0.55), "curious")])
    PP.fan_face(d0, 2, n, side="L")
    d0.pose(x.f(0.5), neck=(4, 0, 18))                                   # looks at the hats
    FX.sweat(d0, 1, n, seed=3)
    se = seller(n, "smile", seed=31)
    hat = PP.straw_hat("Hat5", se.s)
    PP.show_hat(se, hat, "L", 4, n, az=30)
    K.motes((p[0], p[1], 0.5), n=30, spread=(3.0, 2.0, 2.5), color="#FFE8B0", seed=5, size=0.025, n_frames=n + 30,
            drift=0.4, strength=1.6)
    lens = 30
    look = mid(p, sp)
    keys = [ck(1, c0, face(p, d0.s), lens, yf=0.6, look=look), ck(n, c1, face(p, d0.s), lens, yf=0.6, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S5fill", (-2.0, -5.6, 2.6), face(p, d0.s), power=170)
    FX.aim_all()


def s06(x):  # leichte Strohhüte. — he takes a straw hat and puts it on: big grin
    market()
    n = x.n
    sp = W.SELLER
    p = (W.BUYER[0] + 0.2, W.BUYER[1] - 0.1, GZ)
    c0, c1 = (-1.8, -6.2, 1.95), (-1.4, -5.6, 1.98)
    d0 = PP.make_digger("D0", 0, p, toward(p, c0, 26), face="excited", hat=True)
    fon = max(10, x.f(0.45))
    PP.act(d0, 1, n, seed=32, look=False, changes=[(fon + 2, "laugh")])
    hh = PP.straw_hat("Hat6", d0.s)
    PP.put_on_hat(d0, hh, "R", 2, fon, ax0=-70)
    d0.pose(fon + 6, neck=(0, 6, -6))
    se = seller(n, "smile", changes=[(fon + 4, "laugh")], seed=33)
    cn = PP.coin("Coin6")
    hold_up(se, cn, "L", [(1, -64, 10, 0), (n, -60, 10, 0)], loc=(0.0, -0.1, -0.86))
    lens = 32
    look = mid(p, mid(p, sp))
    keys = [ck(1, c0, face(p, d0.s), lens, yf=0.6, look=look), ck(n, c1, face(p, d0.s), lens, yf=0.6, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S6fill", (-1.2, -5.2, 2.6), face(p, d0.s), power=170)
    FX.aim_all()


def s07(x):  # Und nehmen sie mit nach Hause. — men in straw hats go up the gangway, one waves from the deck
    market()
    n = x.n
    ax, ay, az = W.GANG_A
    bx, by, bz = W.GANG_B
    pd = (bx + 0.9, W.DECK_Y, bz + GZ)
    c0, c1 = (19.6, 6.2, 2.5), (19.2, 6.9, 2.6)
    wv = PP.make_digger("D7a", 2, pd, toward(pd, c0, -8), face="laugh", hat=True)
    PP.act(wv, 1, n, seed=40, look=False)
    PP.wave(wv, 4, n, side="R")
    # one goes up the gangway, one follows from the quay
    g0 = along(W.GANG_A, W.GANG_B, 0, 1, 0.3)
    g1 = along(W.GANG_A, W.GANG_B, 0, 1, 0.75)
    u = PP.make_digger("D7b", 1, (g0[0], g0[1], g0[2] + GZ), 0.0, face="smile", hat=True)
    u.walk(1, n, (g0[0], g0[1], g0[2] + GZ), (g1[0], g1[1], g1[2] + GZ), step_frames=10)
    PP.act(u, 1, n, seed=41, look=False, idle=False, blink=False)
    q0, q1 = (14.4, 4.6, GZ), (15.6, 6.7, GZ)
    v = PP.make_digger("D7c", 3, q0, 0.0, face="smile", hat=True)
    v.walk(1, n, q0, q1, step_frames=10)
    PP.act(v, 1, n, seed=42, look=False, idle=False, blink=False)
    K.smoke((W.STEAMER[0] - 2.0, W.STEAMER[1] + 0.6, 10.4), 1, n, n=6, color="#5A5660", seed=71, size=0.8,
            rise=7.0, alpha=0.45)
    K.smoke((W.STEAMER[0] + 2.0, W.STEAMER[1] + 0.6, 10.4), 1, n, n=6, color="#5A5660", seed=72, size=0.8,
            rise=7.0, alpha=0.45)
    lens = 30
    look = (16.6, 11.0)
    keys = [ck(1, c0, face(pd, wv.s), lens, yf=0.62, look=look), ck(n, c1, face(pd, wv.s), lens, yf=0.62, look=look)]
    clear(keys, pd)
    cam(x, keys)
    fill("S7fill", (18.4, 8.6, 3.6), face(pd, wv.s), power=220)
    FX.aim_all()


def s08(x):  # Später bauen die USA in Panama einen — the steam shovel digs and dumps into the car
    canal()
    n = x.n
    dumps = W.shovel_cycle(1, n, phase=10, period=50)
    fd = next((f for f in dumps if f >= 4), n)
    W.car_load(0, 1, 0.35)
    W.car_load(0, fd + 1, 0.35)
    W.car_load(0, fd + 9, 0.85)
    for k in range(5):                                                   # clay falls from the bucket into the car
        lump = sphere(f"S8_lump{k}", 0.22, (W.TRACK_X, W.CAR0_Y, 3.0), mat("#9A6A40", rough=0.95))
        key_visible(lump, 0, False)
        key_visible(lump, max(1, fd), True)
        key(lump, fd, loc=(W.TRACK_X + 0.3 * math.sin(k * 2.1), W.CAR0_Y + 0.3 * math.cos(k * 2.1), 3.0))
        key(lump, fd + 7, loc=(W.TRACK_X + 0.5 * math.sin(k * 2.1), W.CAR0_Y + 0.6 * math.cos(k * 2.1), 1.9))
        linear(lump)
        key_visible(lump, fd + 8, False)
    sx, sy = W.SHOVEL
    K.smoke((sx + 0.7, sy - 3.7, W.SHOVEL_DECK_Z + 5.4), 1, n, n=6, color="#4A4650", seed=81, size=0.6, rise=6.0,
            alpha=0.5)
    # a worker shovels clay into a wheelbarrow in front, another swings a pick by the track
    p = (CX + 9.6, 7.0, GZ)
    c0, c1 = (CX + 12.5, 3.0, 2.6), (CX + 12.2, 3.6, 2.6)
    w0 = PP.make_worker("W0", 0, p, toward(p, c0, 30), face="determined")
    PP.act(w0, 1, n, seed=50, look=False, idle=False)
    PP.dig(w0, PP.shovel("Shov8"), 1, n, period=26, seed=2)
    q = (CX + 5.2, 15.0, GZ)
    w1 = PP.make_worker("W1", 2, q, toward(q, c0, 50), face="determined")
    PP.act(w1, 1, n, seed=51, look=False, idle=False, blink=False)
    PP.swing_pick(w1, PP.pickaxe("Pick8"), 1, n, period=28, seed=3)
    lens = 22
    look = (CX + 3.5, 19.0)
    keys = [ck(1, c0, face(p, w0.s), lens, yf=0.55, look=look), ck(n, c1, face(p, w0.s), lens, yf=0.55, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S8fill", (CX + 11.4, 5.4, 3.0), face(p, w0.s), power=200)
    FX.aim_all()


def s09(x):  # riesigen Kanal, — the giant terraced cut from high up, the little train moves
    canal()
    n = x.n
    W.shovel_cycle(1, n, phase=30, period=60)
    move = 4.0
    for k in range(4):
        ob = bpy.data.objects[f"pa_car{k}"]
        key(ob, 1, loc=(W.TRACK_X, W.car_y(k), 0.0))
        key(ob, n + 20, loc=(W.TRACK_X, W.car_y(k) - move, 0.0))
        linear(ob)
    lo = bpy.data.objects["pa_loco"]
    y0 = lo.location[1]
    key(lo, 1, loc=(W.TRACK_X, y0, 0.0))
    key(lo, n + 20, loc=(W.TRACK_X, y0 - move, 0.0))
    linear(lo)
    K.smoke((W.TRACK_X, y0 - 3.4 - move * 0.5, 4.6), 1, n, n=8, color="#3A3640", seed=91, size=1.0, rise=10.0,
            alpha=0.5)
    sx, sy = W.SHOVEL
    K.smoke((sx + 0.7, sy - 3.7, W.SHOVEL_DECK_Z + 5.4), 1, n, n=6, color="#4A4650", seed=92, size=0.8, rise=8.0,
            alpha=0.5)
    for k in range(6):                                                   # tiny workers on the floor of the cut
        p0 = (CX - 8.0 + k * 2.6, -6.0 + 3.0 * (k % 3), GZ)
        wk = PP.make_worker(f"W9_{k}", k % 4, p0, D(180 if k % 2 else 0), face="neutral")
        PP.act(wk, 1, n, seed=93 + k, look=False, idle=False, blink=False)
        PP.dig(wk, PP.shovel(f"Shov9_{k}"), 1, n, period=24 + k, seed=k)
    lens = 22
    keys = [(1, (CX - 26.0, -70.0, 50.0), (CX + 2.0, 18.0, 2.0), lens),
            (n, (CX - 22.0, -58.0, 44.0), (CX + 2.0, 20.0, 2.0), lens)]
    cam(x, keys, hh=0.0)
    FX.aim_all()


def s10(x):  # eine Wasserstraße quer durchs Land. — aerial: a steamship in the finished canal between the hills
    setloc(W.LOC_WATER, "water")
    n = x.n
    W.ship_sail("pa_ship", 1, n, (WX - 8.0, -40.0), (WX - 8.0, -32.0))
    K.smoke((WX - 8.0, -40.0 - 2.4, 11.8), 1, n, n=7, color="#4A4650", seed=101, size=1.2, rise=9.0, alpha=0.45)
    lens = 24
    keys = [(1, (WX + 70.0, -150.0, 70.0), (WX - 6.0, -10.0, 0.0), lens),
            (n, (WX + 58.0, -128.0, 60.0), (WX - 6.0, -6.0, 0.0), lens)]
    cam(x, keys, hh=0.0)
    FX.aim_all()


def s11(x):  # Viele Arbeiter tragen dieselben Hüte. — a row of workers in the same straw hat
    canal()
    n = x.n
    W.shovel_cycle(1, n, phase=20, period=60)
    c0, c1 = (CX + 2.4, 5.4, 1.95), (CX + 1.6, 6.2, 1.95)
    row = [(CX - 0.4, 10.0), (CX - 2.5, 11.0), (CX - 4.6, 11.9), (CX - 6.7, 12.8), (CX - 8.8, 13.6)]
    ws = []
    for k, (px, py) in enumerate(row):
        p = (px, py, GZ)
        w = PP.make_worker(f"W{k}", k % 4, p, toward(p, c0, 10 + 6 * k), face="smile" if k == 0 else "neutral")
        if k == 0:
            PP.act(w, 1, n, seed=110, look=False, changes=[(x.f(0.5), "laugh")])
            lean_shovel(w, 1, "Shov11_0", side_="L")
            PP.tip_hat(w, x.f(0.35), side="R", hold_=10)
        else:
            PP.act(w, 1, n, seed=110 + k, look=False, idle=False, blink=k < 3)
            PP.dig(w, PP.shovel(f"Shov11_{k}"), 1, n, period=24 + 2 * k, seed=k)
        ws.append(w)
    lens = 28
    p0 = (row[0][0], row[0][1], GZ)
    look = (CX - 2.2, 11.0)
    keys = [ck(1, c0, face(p0, ws[0].s), lens, yf=0.6, look=look), ck(n, c1, face(p0, ws[0].s), lens, yf=0.6,
                                                                      look=look)]
    clear(keys, p0)
    cam(x, keys)
    fill("S11fill", (CX + 2.0, 7.0, 2.6), face(p0, ws[0].s), power=200)
    FX.aim_all()


def roo_walk_set(n, x):
    """The workers in the cut who greet Roosevelt (shots 12 and 13)."""
    out = []
    for k, (px, py, kk) in enumerate(((CX + 1.4, 9.6, 0), (CX - 6.6, 10.8, 2), (CX + 3.6, 12.4, 3))):
        p = (px, py, GZ)
        w = PP.make_worker(f"Wg{k}", kk, p, toward(p, (CX - 3.0, 4.0), 0), face="excited")
        PP.act(w, 1, n, seed=120 + k, look=False, blink=False, changes=[(x.f(0.3), "laugh")])
        PP.wave(w, x.f(0.15) + 3 * k, n, side="R" if k % 2 else "L")
        out.append(w)
    return out


def s12(x):  # Neunzehnhundertsechs besucht der amerikanische — "1906": Roosevelt walks into the cut
    canal()
    n = x.n
    W.shovel_cycle(1, n, phase=40, period=60)
    p0, p1 = (CX - 3.0, 7.8, GZ), (CX - 3.0, 5.6, GZ)
    ro = PP.make_roosevelt(p0, 0.0, face="smile")
    ro.walk(1, n, p0, p1, step_frames=10)
    PP.act(ro, 1, n, seed=130, look=False, idle=False, changes=[(x.f(0.45), "laugh")])
    a0, a1 = (CX - 4.4, 9.0, GZ), (CX - 4.4, 6.8, GZ)
    ai = PP.make_citizen("Aide", 1, a0, 0.0, face="smile")
    ai.walk(1, n, a0, a1, step_frames=10)
    PP.act(ai, 1, n, seed=131, look=False, idle=False, blink=False)
    roo_walk_set(n, x)
    f6 = x.fw("Neunzehnhundertsechs", d=0.1)
    FX.say(None, "1906", max(2, f6 + 2), anchor=(CX - 2.6, 6.4, 3.75), size=0.62, hold=n, tilt=-8, col="#E8A020")
    lens = 30
    h0, h1 = face(p0, SR), face(p1, SR)
    c0, c1 = (CX - 2.2, 1.6, 2.15), (CX - 2.3, 0.6, 2.15)
    keys = [ck(1, c0, h0, lens, yf=0.58), ck(n, c1, h1, lens, yf=0.58)]
    clear(keys, p1)
    cam(x, keys)
    fill("S12fill", (CX - 1.6, 2.4, 2.8), h1, power=170)
    FX.aim_all()


def s13(x):  # Präsident Theodore Roosevelt — close: Roosevelt grins and tips his hat, "ROOSEVELT"
    canal()
    n = x.n
    W.shovel_cycle(1, n, phase=0, period=60)
    p = (CX - 3.0, 5.6, GZ)
    c0, c1 = (CX - 1.6, 2.6, 2.3), (CX - 1.9, 3.2, 2.3)
    ro = PP.make_roosevelt(p, toward(p, c0, -14), face="laugh")
    fr = x.fw("Roosevelt", d=0.6)
    PP.act(ro, 1, n, seed=132, look=False, changes=[(fr - 4, "proud"), (fr + 8, "laugh")])
    PP.tip_hat(ro, max(5, fr - 8), side="R", hold_=10)
    roo_walk_set(n, x)
    FX.say(None, "ROOSEVELT", max(2, fr), anchor=(CX - 2.75, 5.5, 2.8), size=0.22, hold=n, tilt=-6,
           col="#2E7AD8")
    lens = 32
    keys = [ck(1, c0, face(p, SR), lens, yf=0.58), ck(n, c1, face(p, SR), lens, yf=0.58)]
    clear(keys, p)
    cam(x, keys)
    fill("S13fill", (CX - 1.4, 3.4, 2.8), face(p, SR), power=170)
    FX.aim_all()


def roo_on_deck(n, rz, face_="proud", changes=(), seed=140):
    p = (W.ROO_DECK[0], W.ROO_DECK[1], W.ROO_DECK[2] + GZ)
    ro = PP.make_roosevelt(p, rz, face=face_)
    PP.act(ro, 1, n, seed=seed, look=False, changes=changes)
    return ro, p


def s14(x):  # die Baustelle. — Roosevelt on the front deck of the steam shovel shows the whole site
    canal()
    n = x.n
    W.shovel_pose(1, 0.0, -10.0, load=False)
    c0, c1 = (CX + 5.6, 13.2, 2.4), (CX + 5.2, 13.8, 2.5)
    ro, p = roo_on_deck(n, toward(W.ROO_DECK, c0, -20), "excited", changes=[(x.f(0.4), "laugh")], seed=141)
    PP.present(ro, 4, side="L", hold_to=n)
    ro.pose(6, neck=(0, 0, 22))
    ro.pose(n, neck=(0, 0, 8))
    for k, (px, py, kk) in enumerate(((CX + 2.0, 16.4, 1), (CX + 3.8, 18.8, 0))):
        q = (px, py, GZ)
        w = PP.make_worker(f"W14_{k}", kk, q, toward(q, p, 0), face="excited")
        PP.act(w, 1, n, seed=142 + k, look=False, blink=False)
        PP.cheer_arm(w, 4 + 4 * k, side="R")
    sx, sy = W.SHOVEL
    K.smoke((sx + 0.7, sy - 3.7, W.SHOVEL_DECK_Z + 5.4), 1, n, n=6, color="#4A4650", seed=141, size=0.6, rise=6.0,
            alpha=0.5)
    lens = 24
    look = (CX - 0.4, 22.0)
    keys = [ck(1, c0, face(p, SR), lens, yf=0.6, look=look), ck(n, c1, face(p, SR), lens, yf=0.6, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S14fill", (CX + 4.0, 15.0, 4.0), face(p, SR), power=220)
    FX.aim_all()


def s15(x):  # Auf einem Foto trägt er so einen Hut. — the box camera, the flash, push in on the hat
    canal()
    n = x.n
    W.shovel_pose(1, 0.0, -10.0, load=False)
    ph_p = (CX + 3.4, 16.0, GZ)
    ro, p = roo_on_deck(n, toward(W.ROO_DECK, ph_p, -12), "proud", seed=150)
    fh = x.fw("Hut", d=0.7)
    PP.act(ro, 1, n, seed=150, look=False, changes=[(fh - 2, "proud"), (fh + 6, "laugh")])
    PP.hands_hips(ro, 3)
    ro.pose(fh - 2, neck=(-4, 0, 0))
    rzp = toward(ph_p, p)
    bc = fwd(ph_p, rzp, 0.75)
    PP.box_camera("BoxCam", bc, rzp, h=1.45)
    ph = PP.make_photographer(ph_p, rzp, face="curious")
    PP.act(ph, 1, n, seed=151, look=False, changes=[(fh + 4, "smile")])
    fp = PP.flash_pan("Flash")
    hold_up(ph, fp, "L", [(1, -110, 10, 0), (fh - 8, -150, 12, 0), (fh + 10, -150, 12, 0), (n, -140, 10, 0)],
            loc=(0.0, -0.1, -0.84))
    ph.pose(1, armR=(-62, 0, 8))                                          # the hand on the camera
    hand = side(ph_p, rzp, 0.555 * ph.s)
    hf = fwd(hand, rzp, 0.36 * ph.s)
    PP.flash_puff("Flash_p", (hf[0], hf[1], 1.42 * ph.s + 0.64 * ph.s + 0.4), fh, n=7, seed=3)
    lens0, lens1 = 30, 40
    c0, c1 = (CX + 7.0, 13.0, 1.7), (CX + 5.4, 14.6, 2.6)
    look = mid((p[0], p[1]), (bc[0], bc[1]))
    keys = [ck(1, c0, face(p, SR), lens0, yf=0.66, look=look), ck(n, c1, face(p, SR), lens1, yf=0.6)]
    clear(keys, p)
    cam(x, keys)
    fill("S15fill", (CX + 4.0, 14.0, 4.0), face(p, SR), power=200)
    FX.aim_all()


def s16(x):  # Das Foto geht um die Welt. — the newsboy holds up the paper with the photo, papers fly
    city()
    n = x.n
    nx, ny = W.NEWS
    p = (nx + 1.6, ny - 0.9, W.SIDE_Z + GZ)
    c0, c1 = (nx + 2.4, -0.4, 1.55), (nx + 2.1, 0.4, 1.55)
    nb = PP.make_citizen("News", 0, p, toward(p, c0, -10), face="excited")
    fw_ = x.fw("Welt", d=0.6)
    PP.act(nb, 1, n, seed=160, look=False, changes=[(x.f(0.3), "laugh")])
    pa = PP.newspaper("Paper16")
    hold_up(nb, pa, "R", [(1, -60, -10, 0), (4, -112, -30, 0), (n, -108, -30, 0)], loc=(0.0, -0.1, -0.86))
    FX.papers((nx + 0.6, ny - 0.8, 2.4), max(2, fw_ - 10), n=12, spread=3.5, up=2.6, seed=6, dur=30, size=0.45,
              dir_y=-1.0, png="pa_news.png")
    rp = (nx + 2.9, ny - 0.2, W.SIDE_Z + GZ)
    rd = PP.make_citizen("Read16", 1, rp, toward(rp, p, 30), face="curious")
    PP.act(rd, 1, n, seed=161, look=False, changes=[(x.f(0.5), "excited")])
    rpa = PP.newspaper("Paper16b", s=0.8)
    hold_up(rd, rpa, "L", [(1, -76, -20, 0)], loc=(0.0, -0.1, -0.8))
    rd.pose(1, neck=(10, 0, -10))
    w0, w1 = (nx - 2.0, ny - 0.6, W.SIDE_Z + GZ), (nx - 0.4, ny - 0.6, W.SIDE_Z + GZ)
    la = PP.make_citizen("Lady16", 2, w0, D(-90), face="curious")
    la.walk(1, n, w0, w1, step_frames=12)
    PP.act(la, 1, n, seed=162, look=False, idle=False, blink=False)
    lens = 30
    keys = [ck(1, c0, face(p, nb.s), lens, yf=0.58, look=(nx + 1.9, ny - 0.6)),
            ck(n, c1, face(p, nb.s), lens, yf=0.58, look=(nx + 1.9, ny - 0.6))]
    clear(keys, p)
    cam(x, keys)
    fill("S16fill", (nx + 2.4, 1.6, 2.4), face(p, nb.s), power=180)
    FX.aim_all()


def s17(x):  # Also will bald jeder so einen Panamahut. — the hat shop PANAMAHUT: a queue, a woman tries a hat on
    city()
    n = x.n
    sx, sy = W.SHOP
    zs = W.SIDE_Z + GZ
    p = (sx - 0.6, 5.2, zs)
    c0, c1 = (sx - 0.4, -0.4, 2.1), (sx - 0.2, 0.4, 2.1)
    yw = PP.make_citizen("Gent", 1, p, toward(p, c0, 18), face="excited", headwear=False)
    PP.hat_on(yw)
    fon = x.f(0.45)
    PP.act(yw, 1, n, seed=170, look=False, changes=[(fon + 2, "laugh")])
    hh = PP.straw_hat("Hat17", yw.s)
    PP.put_on_hat(yw, hh, "L", 4, fon, ax0=-70)
    # the shopkeeper in the door shows a hat, the queue
    kp = (sx + 3.0, 6.9, zs)
    kp_ = PP.make_citizen("Keeper", 3, kp, toward(kp, c0, -10), face="smile")
    PP.act(kp_, 1, n, seed=171, look=False)
    PP.show_hat(kp_, PP.straw_hat("Hat17b", kp_.s), "R", 6, n)
    for k, (dx, dy, kk) in enumerate(((1.2, 5.6, 2), (1.9, 5.0, 1), (2.6, 4.6, 0))):
        q = (sx + dx, dy, zs)
        c = PP.make_citizen(f"Q17_{k}", kk, q, toward(q, kp, 0), face="curious")
        PP.act(c, 1, n, seed=172 + k, look=False, blink=False, changes=[(x.f(0.5), "smile")])
    w0, w1 = (sx - 5.4, 4.7, zs), (sx - 3.4, 4.75, zs)
    wk = PP.make_worker("W17", 1, w0, D(-90), face="smile")
    wk.walk(1, n, w0, w1, step_frames=12)
    PP.act(wk, 1, n, seed=176, look=False, idle=False, blink=False)
    lens = 24
    look = (sx + 0.2, 6.0)
    keys = [ck(1, c0, face(p, yw.s), lens, yf=0.55, look=look), ck(n, c1, face(p, yw.s), lens, yf=0.55, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S17fill", (sx - 1.0, 2.0, 2.6), face(p, yw.s), power=180)
    FX.aim_all()


def s18(x):  # Aber gemacht wird er ganz woanders. — the shopkeeper at the map board: the route wipes in
    city()
    n = x.n
    mx, my, mz = W.MAP_C
    p = (mx - 1.1, my - 0.4, W.SIDE_Z + GZ)
    c0, c1 = (mx - 0.6, my - 4.7, 1.95), (mx - 0.5, my - 4.2, 1.95)
    kp = PP.make_citizen("Keeper", 3, p, toward(p, c0, 24), face="curious")
    f0, f1 = 4, max(10, n - 6)
    W.route_wipe(f0, f1)
    PP.act(kp, 1, n, seed=180, look=False, changes=[(x.f(0.5), "determined")])
    PP.point_at(kp, 6, side="L", up=4, out=46, hold_to=n)
    kp.pose(6, neck=(0, 0, 30))
    kp.pose(n, neck=(0, 0, 12))
    w0, w1 = (mx + 3.0, my - 1.4, W.SIDE_Z + GZ), (mx + 1.8, my - 1.4, W.SIDE_Z + GZ)
    la = PP.make_citizen("Lady18", 2, w0, D(90), face="curious")
    la.walk(1, n, w0, w1, step_frames=12)
    PP.act(la, 1, n, seed=181, look=False, idle=False, blink=False)
    lens = 24
    look = (mx - 0.45, my)
    keys = [ck(1, c0, face(p, kp.s), lens, yf=0.6, look=look), ck(n, c1, face(p, kp.s), lens, yf=0.6, look=look)]
    clear(keys, (mx, my), keep=("pa_s_easel",))
    cam(x, keys)
    fill("S18fill", (mx - 0.8, my - 2.6, 2.6), (mx - 0.5, my, 1.9), power=180)
    FX.aim_all()


def s19(x):  # Weiter im Süden, in Ecuador. — aerial south over the hills down to the village, "ECUADOR"
    ecuador()
    n = x.n
    we = weaver_seated(n, "smile", seed=190)
    PP.weave_hands(we, 1, n)
    weave_stand("WS19")
    for k, (a, b, kk) in enumerate((((EX - 6.0, -4.0, GZ), (EX - 3.6, -3.6, GZ), 1),
                                    ((EX + 7.0, -5.0, GZ), (EX + 5.0, -4.2, GZ), 2))):
        v = PP.make_villager(f"V19_{k}", kk, a, 0.0, face="smile")
        v.walk(1, n, a, b, step_frames=10)
        PP.act(v, 1, n, seed=191 + k, look=False, idle=False, blink=False)
    fe = x.fw("Ecuador", d=0.6)
    FX.say(None, "ECUADOR", max(2, fe), anchor=(EX + 1.0, 6.0, 15.0), size=3.0, hold=n, tilt=-5, col="#2EA868")
    lens = 26
    keys = [(1, (EX + 14.0, 230.0, 110.0), (EX + 2.0, 30.0, 10.0), lens),
            (0.55, (EX + 8.0, 110.0, 60.0), (EX + 1.0, 8.0, 4.0), lens),
            (n, (EX + 4.0, 44.0, 26.0), (EX, -2.0, 2.0), lens)]
    cam(x, keys, ease=True, hh=0.0)
    FX.aim_all()


def s20(x):  # Dort flechten Menschen ihn von Hand, — the weaver weaves the brim, strands drying behind
    ecuador()
    n = x.n
    we = weaver_seated(n, "smile", changes=[(x.f(0.5), "proud")], seed=200)
    PP.weave_hands(we, 1, n, period=8, lean_=10)
    weave_stand("WS20", progress=0.55)
    lens = 32
    fc = face_sit(W.WEAVER, SW, SEAT)
    c0, c1 = (EX - 1.9, -1.3, 1.35), (EX - 1.5, -0.9, 1.38)
    look = (EX - 0.1, 1.6)
    keys = [ck(1, c0, fc, lens, yf=0.64, look=look), ck(n, c1, fc, lens, yf=0.64, look=look)]
    clear(keys, W.WEAVER)
    cam(x, keys)
    fill("S20fill", (EX - 1.4, -0.6, 2.2), fc, power=150)
    FX.aim_all()


def s21(x):  # aus den Blättern einer palmenartigen Pflanze. — the leaf cutter picks a fan leaf and holds it up
    ecuador()
    n = x.n
    tx, ty = W.TOQ
    p = (tx - 1.05, ty - 0.75, GZ)
    c0, c1 = (tx - 3.6, ty - 3.1, 1.7), (tx - 2.6, ty - 3.7, 1.75)
    cu = PP.make_villager("Cutter", 2, p, toward(p, c0, 40), face="determined")
    fc_ = x.f(0.35)
    PP.act(cu, 1, n, seed=210, look=False, changes=[(fc_ + 2, "smile"), (x.f(0.7), "laugh")])
    cu.pose(1, neck=(0, 0, 30))
    cu.pose(fc_ + 4, neck=(0, 0, 6))
    lf = PP.leaf("Leaf21", s=1.0)
    key_visible(lf, 0, False)
    key_visible(lf, fc_, True)
    hold_up(cu, lf, "L", [(1, -96, -30, 0), (fc_, -100, -20, 0), (fc_ + 10, -128, 26, 0), (n, -124, 28, 0)],
            loc=(0.0, -0.06, -0.86))
    for nm in ("pa_e_toq0_st0", "pa_e_toq0_fan0"):                       # the young leaf leaves the plant
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            key_visible(ob, 0, True)
            key_visible(ob, fc_, False)
    lens = 28
    look = mid((tx, ty), (p[0], p[1]))
    keys = [ck(1, c0, face(p, cu.s), lens, yf=0.58, look=look), ck(n, c1, face(p, cu.s), lens, yf=0.58, look=look)]
    clear(keys, p, keep=("pa_e_toq0",))
    cam(x, keys)
    fill("S21fill", (tx - 2.6, ty - 2.4, 2.4), face(p, cu.s), power=170)
    FX.aim_all()


def s22(x):  # Für einen besonders feinen Hut — close: the weaver lifts the hat and shows the fine weave
    ecuador()
    n = x.n
    ff = x.fw("feinen", d=0.5)
    we = weaver_seated(n, "proud", changes=[(ff, "excited"), (ff + 10, "smile")], seed=220)
    st, hw0 = weave_stand("WS22", progress=0.8)
    key_visible(hw0, 0, False)                                           # the hat is in her hands, not on the form
    hw = PP.hat_wip("Wip22", progress=0.8, seed=3)
    hold_up(we, hw, "R", [(1, -60, 18, -20), (ff - 4, -70, 20, -40), (n, -68, 20, -40)], loc=(0.0, -0.1, -0.86))
    we.pose(1, armL=(-56, 0, -22))
    we.pose(ff - 4, armL=(-66, 0, -22))
    FX.sparkles((W.WEAVER[0] - 0.2, W.WEAVER[1] - 0.75, 0.85), ff, n=10, spread=0.3, seed=22, dur=18, size=0.035)
    lens = 32
    fc = face_sit(W.WEAVER, SW, SEAT)
    c0, c1 = (EX - 0.7, -1.2, 1.2), (EX - 0.6, -0.8, 1.2)
    look = (EX - 0.1, 1.8)
    keys = [ck(1, c0, fc, lens, yf=0.7, look=look), ck(n, c1, fc, lens, yf=0.7, look=look)]
    clear(keys, W.WEAVER)
    cam(x, keys)
    fill("S22fill", (EX - 0.6, 0.4, 2.0), fc, power=130)
    FX.aim_all()


def s23(x):  # brauchen sie Monate. — time-lapse: day, night, day; she weaves on, the brim grows, "MONATE"
    ecuador()
    n = x.n
    we = weaver_seated(n, "determined", changes=[(x.f(0.6), "smile")], seed=230)
    PP.weave_hands(we, 1, n, period=4, lean_=10)
    st, hw = weave_stand("WS23", progress=0.6)
    key(hw, 1, scale=(0.8, 0.8, 1.0))
    key(hw, n, scale=(1.08, 1.08, 1.0))
    lamp = C.point("S23lamp", (EX + 0.9, 1.3, 1.1), power=0.0, color="#FFB860", radius=0.2)
    box("S23lampbox", (0.18, 0.18, 0.26), (EX + 0.9, 1.3, 0.82), mat("#F2D8A0", emit="#FFC870", emit_strength=1.2))
    box("S23crate", (0.5, 0.5, 0.7), (EX + 0.9, 1.3, 0.35), mat("#8A6A44", rough=0.8))
    W.day_night(1, n, cycles=2.0, lamp=lamp)
    fm = x.fw("Monate", d=0.5)
    FX.say(None, "MONATE", max(2, fm), anchor=(EX - 0.1, 2.0, 2.25), size=0.36, hold=n, tilt=-6, col="#E8A020")
    lens = 30
    fc = face_sit(W.WEAVER, SW, SEAT)
    c0, c1 = (EX + 1.5, -1.6, 1.45), (EX + 1.2, -1.2, 1.45)
    look = (EX + 0.15, 1.6)
    keys = [ck(1, c0, fc, lens, yf=0.6, look=look), ck(n, c1, fc, lens, yf=0.6, look=look)]
    clear(keys, W.WEAVER)
    cam(x, keys)
    fill("S23fill", (EX + 1.2, -0.6, 2.2), fc, power=140)
    FX.aim_all()


def standing_weaver(n, x, face_="proud", changes=(), seed=240, p=None, rz=None):
    """The weaver stands beside her stool (shots 24-25)."""
    p = p or (EX - 0.6, 1.2, GZ)
    we = PP.make_weaver(p, rz if rz is not None else 0.0, face=face_)
    PP.act(we, 1, n, seed=seed, look=False, changes=changes)
    return we, p


def fine_hat(name, we, side_, f0, n, tag=False):
    """The finished fine hat (paler straw, a weave rosette on the crown) held up beside her face; tag: the
    ECUADORHUT tag hangs from the outer edge of the brim."""
    h = PP.straw_hat(name, we.s, fine=True)
    sg = 1 if side_ == "L" else -1
    tg = None
    if tag:
        tg = PP.finished_tag(f"{name}_tag")
        tg.parent = h
        tg.location = (0.0, -0.36 * we.s, 0.0)
    PP.show_hat(we, h, side_, f0, n, ax=-116, az=14, tilt=-20)
    return h, tg


def s24(x):  # Der Panamahut ist also eigentlich — the weaver stands up with the finished fine hat
    ecuador()
    n = x.n
    c0, c1 = (EX + 0.4, -2.2, 1.85), (EX + 0.2, -1.7, 1.85)
    we, p = standing_weaver(n, x, "proud", changes=[(x.f(0.45), "laugh")], seed=240)
    K.turn(we, 1, 8, toward(p, c0, 30), toward(p, c0, 8), loc=p)
    fine_hat("Fine24", we, "R", 6, n)
    st, hw = weave_stand("WS24", progress=1.0)
    key_visible(hw, 0, False)
    v = PP.make_villager("V24", 1, (EX + 1.6, 2.2, GZ), toward((EX + 1.6, 2.2), p, 20), face="excited")
    PP.act(v, 1, n, seed=241, look=False, changes=[(x.f(0.5), "laugh")])
    lens = 28
    look = (p[0] - 0.4, p[1])
    keys = [ck(1, c0, face(p, SW), lens, yf=0.6, look=look), ck(n, c1, face(p, SW), lens, yf=0.6, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S24fill", (EX + 0.2, -0.8, 2.4), face(p, SW), power=150)
    FX.aim_all()


def s25(x):  # ein Ecuadorhut. — the tag ECUADORHUT on the hat pops, villagers cheer
    ecuador()
    n = x.n
    c0, c1 = (EX - 0.6, -1.9, 1.85), (EX - 0.7, -1.5, 1.82)
    we, p = standing_weaver(n, x, "laugh", seed=250, rz=toward((EX - 0.6, 1.2), c0, 8))
    h, tg = fine_hat("Fine25", we, "R", 1, n, tag=True)
    fe = x.fw("Ecuadorhut", d=0.3)
    pulse(tg, max(3, fe), k=1.25)
    FX.sparkles((p[0] - 0.75, p[1] - 0.5, 1.55), max(3, fe), n=8, spread=0.3, seed=25, dur=16, size=0.04)
    # (PC 15.12.: at EX-2.2 the second villager stood right behind the raised hat, his face hidden all shot long)
    for k, (px, py, kk) in enumerate(((EX + 1.4, 2.6, 0), (EX + 0.1, 3.6, 1))):
        q = (px, py, GZ)
        v = PP.make_villager(f"V25_{k}", kk, q, toward(q, c0, -20 if k == 0 else 20), face="excited")
        PP.act(v, 1, n, seed=251 + k, look=False, blink=False, changes=[(fe + 2, "laugh")])
        PP.cheer_arm(v, fe + 2 + 3 * k, side="L" if k == 0 else "R")
    lens = 28
    look = (p[0] - 0.4, p[1])
    keys = [ck(1, c0, face(p, SW), lens, yf=0.62, look=look), ck(n, c1, face(p, SW), lens, yf=0.62, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S25fill", (EX - 0.2, -0.4, 2.4), face(p, SW), power=150)
    FX.aim_all()


def end_set(n, x, seed=260):
    """The village square for the end (shots 26-28): the weaver in front of her house and the drying line;
    returns her position."""
    return (EX - 0.6, 1.2, GZ)


def s26(x):  # Folge, um schlauer zu werden, — the weaver puts the hat on and tips it
    ecuador()
    n = x.n
    p = end_set(n, x, 260)
    c0, c1 = (EX - 0.4, -1.8, 1.8), (EX - 0.5, -1.3, 1.8)
    we = PP.make_weaver(p, toward(p, c0, 6), face="smile", hat=True)
    fon = max(8, x.f(0.4))
    PP.act(we, 1, n, seed=261, look=False, changes=[(fon + 2, "laugh")])
    hh = PP.straw_hat("Hat26", we.s, fine=True)
    PP.put_on_hat(we, hh, "R", 1, fon, ax0=-80)
    PP.tip_hat(we, min(n - 6, fon + 12), side="R", hold_=8)
    lens = 32
    keys = [ck(1, c0, face(p, SW), lens, yf=0.6), ck(n, c1, face(p, SW), lens, yf=0.6)]
    clear(keys, p)
    cam(x, keys)
    fill("S26fill", (EX - 0.3, -0.6, 2.4), face(p, SW), power=150)
    FX.aim_all()


def s27(x):  # und schreib in die Kommentare, — the old villager and the boy ponder, the weaver nods
    ecuador()
    n = x.n
    p = end_set(n, x, 270)
    c0, c1 = (EX - 0.5, -2.9, 1.75), (EX - 0.55, -2.3, 1.75)
    we = PP.make_weaver(p, toward(p, c0, 0), face="smile", hat=True)
    PP.act(we, 1, n, seed=271, look=False, changes=[(x.f(0.5), "curious")])
    K.nod(we, x.f(0.3), n=1, amp=10)
    op, bp = (EX - 1.5, 1.6, GZ), (EX + 0.35, 1.55, GZ)
    om = PP.make_villager("Old", 0, op, toward(op, c0, -14), face="curious")
    bo = PP.make_villager("Boy", 1, bp, toward(bp, c0, 16), face="curious")
    PP.act(om, 1, n, seed=272, look=False, changes=[(x.f(0.6), "smile")])
    PP.act(bo, 1, n, seed=273, look=False, changes=[(x.f(0.45), "worried"), (x.f(0.75), "curious")])
    PP.ponder(om, 5, tilt=10, hold_to=n)
    PP.hands_hips(bo, 6)
    bo.pose(x.f(0.45), neck=(-6, -8, -24))
    bo.pose(n, neck=(0, 6, 2))
    lens = 24
    fc = mid(face(op, om.s), face(p, SW), face(bp, bo.s))
    keys = [ck(1, c0, fc, lens, yf=0.58), ck(n, c1, fc, lens, yf=0.58)]
    clear(keys, p)
    cam(x, keys)
    fill("S27fill", (EX - 0.4, -1.2, 2.4), fc, power=160)
    FX.aim_all()


def s28(x):  # welches Ding noch einen falschen Namen trägt. — everybody: the weaver shrugs, "?"
    ecuador()
    n = x.n
    p = end_set(n, x, 280)
    c0, c1 = (EX - 0.5, -3.0, 1.85), (EX - 0.55, -2.2, 1.82)
    we = PP.make_weaver(p, toward(p, c0, 0), face="curious", hat=True)
    ff = x.fw("falschen", d=0.5)
    fs = max(6, ff - 10)
    PP.act(we, 1, n, seed=281, look=False, changes=[(fs, "curious"), (ff + 12, "smile"), (x.f(0.85), "laugh")])
    PP.shrug(we, fs, hold_=14)
    PP.arm_down(we, fs + 26, side="L")
    PP.tip_hat(we, min(n - 14, ff + 30), side="R", hold_=8)
    for k, (px, py, kk, rot) in enumerate(((EX - 1.35, 1.9, 0, -16), (EX + 0.35, 1.8, 1, 16),
                                           (EX + 1.1, 2.7, 2, 22))):
        q = (px, py, GZ)
        v = PP.make_villager(f"V28_{k}", kk, q, toward(q, c0, rot), face="curious")
        PP.act(v, 1, n, seed=282 + k, look=False, changes=[(ff + 6 + 2 * k, "smile")])
        if k == 0:
            PP.ponder(v, 8, tilt=8, hold_to=n)
        if k == 2:
            PP.hands_hips(v, 8)
    FX.say(None, "?", ff, anchor=(p[0] + 0.05, p[1] + 0.05, 2.55), size=0.6, hold=n, tilt=-8, col="#FF2E88")
    lens = 24
    keys = [ck(1, c0, face(p, SW), lens, yf=0.55, look=(EX - 0.4, 1.6)),
            ck(n, c1, face(p, SW), lens, yf=0.55, look=(EX - 0.4, 1.6))]
    clear(keys, p)
    cam(x, keys)
    fill("S28fill", (EX - 0.4, -1.4, 2.4), face(p, SW), power=160)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19,
                   s20, s21, s22, s23, s24, s25, s26, s27, s28], no_stop_cut=True)
