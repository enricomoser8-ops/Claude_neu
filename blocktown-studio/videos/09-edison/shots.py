"""09-edison: "Edison hat die Glühbirne nicht erfunden" (Edison was America's most famous inventor; in 1878 he
promised a small electric lamp for every house, without gas; he tried hundreds of materials for the thin
filament, almost all burnt through; a year later one glowed for half a day and the papers cheered. But Joseph
Swan, an English chemist, had shown his bulb to more than 700 people months before. They went to court, then
founded a company together (Ediswan). Edison made the bulb durable and cheap). World:
tools/blender/lib/edison1879.py, characters: tools/blender/lib/edison_people.py, textures:
tools/textures/make_textures_edison.py.

Shot list (placeholder timing 3.25 words/s, timing.json 43.8 s; re-run cue_timing.py on the real voice):
 1  Die Glühbirne hat nicht Thomas       globe hook: USA, the red X on EDISON (Menlo Park, New Jersey), the dive
    Edison erfunden. Obwohl ihn dafür
    alle feiern.
 2  Denn Edison ist damals der           the dive goes on: falling onto Menlo Park, tilt onto the long white lab:
    berühmteste                          the door opens, Edison steps out
 3  Erfinder Amerikas.                   reporters with a box camera on a tripod, the magnesium flash puffs
 4  Achtzehnhundertachtundsiebzig        "1878": Edison talks to the reporters, one writes in his notepad
    verspricht er
 5  eine kleine Lampe für jedes          Edison holds up a little glass bulb and shows it
 6  Haus, die mit Strom leuchtet.        the row of little houses: the windows light up one after the other, a
                                         woman on her porch is delighted
 7  Ohne Gas.                            the lamplighter reaches up with his pole: the gas flame goes out
 8  Also probiert er Hunderte Stoffe     the lab table full of jars: an assistant hands Edison a bamboo strip,
    für den                              "HUNDERTE"
 9  dünnen Faden in der Birne aus,       Edison holds the bulb up beside his face and looks at the thin filament
10  der durch Strom glüht.               he closes the knife switch: the filament glows
11  Fast alle brennen sofort durch.      it flares and dies with a little puff; Edison sighs, the assistant puts
                                         another dead bulb on the pile
12  Ein Jahr später glüht endlich einer, "1879": the bulb glows and stays on, the team is thrilled
13  einen halben Tag lang.               time lapse: the clock hands race, the assistant on his stool nods off and
                                         wakes with a start: the bulb still glows
14  Die Zeitungen jubeln.                the newsboy waves the paper (LICHT! and a bulb), people cheer
15  Aber ein anderer war schneller.      England at night: a bearded man in a top hat hurries along the street
16  Joseph Swan, ein Chemiker aus        Swan in his lab with flasks, "JOSEPH SWAN"
    England.
17  Monate vorher hat er                 the packed lecture hall: Swan steps up on the stage with his bulb
18  seine Glühbirne schon vor über       Swan holds his bulb up: it glows
19  siebenhundert Leuten gezeigt.        the audience gasps, "700"
20  Die beiden streiten vor Gericht,     the courtroom: Edison and Swan argue, the judge brings down the gavel
21  wem die Erfindung gehört.            close: each taps his own chest: mine!
22  Und am Ende?                         an English street by day: they face each other, Edison offers his hand
23  Gründen sie zusammen eine Firma.     they shake hands while two workers lift the EDISWAN sign over the shop
24  Edison hat die Glühbirne also nicht  the bulb factory: Edison with a bulb shakes his head, Swan beside him
    erfunden.
25  Er hat sie haltbar und               Edison proudly holds up a glowing bulb by the test rack, "HALTBAR"
26  billig gemacht.                      the packing table: a worker packs a bulb, the BILLIG price tag drops in
27  Folge, um schlauer zu werden,        Menlo Park, the lab behind: Edison points at us, Swan smiles
28  und schreib in die Kommentare,       Swan writes in a notepad, Edison peeks
29  ob du Joseph Swan schon kanntest.    Swan shrugs, "?"; Edison presents him
Respectful: no flags, no weapons, no violence; text only German and short; the name Swan appears only from shot 16
on (shot 15 shows just "a man in England").
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import globe as G
from lib import edison_people as EP
from lib import edison1879 as W
from lib.core import key, linear, empty, mat, box, key_visible
from lib.rig import hold
from lib.tex import decal

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {1: 0.9, 2: 0.85, 3: 0.5, 6: 0.85, 7: 0.6, 10: 0.8, 11: 0.35, 13: 0.6, 14: 0.6, 17: 0.7, 19: 0.6,
            20: 0.85, 23: 0.8, 26: 0.7, 29: 0.7}
CHECK_OK = {1: ["NO_FACE"],                         # the globe
            2: ["NO_FACE"],                         # the fall from the sky onto Menlo Park (the face comes at the end)
            3: ["BACK"],                            # the reporters seen from behind (they face Edison)
            17: ["BACK"],                           # the front rows of the audience seen from behind (wanted)
            23: ["BACK"]}                           # the two workers on the ladders face the shop wall
LR = C.look_rot
GZ = W.GZ
LX, SX, HX, CX, FXX, EX = W.LX, W.SX, W.HX, W.CX, W.FX_, W.EX
SE = EP.EDI_S                       # Edison's scale
SS = EP.SWAN_S                      # Swan's scale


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
    ("Die Glühbirne", 0.0),                     # 1  globe hook
    ("Denn", 0.15),                             # 2  aerial fall onto Menlo Park, Edison steps out
    ("Erfinder", -0.15),                        # 3  reporters, box cameras, the flash
    ("Achtzehnhundertachtundsiebzig", 0.3),     # 4  1878: Edison promises, a reporter writes
    ("eine kleine", -0.2),                      # 5  Edison holds up the little lamp
    ("Haus", -0.3),                             # 6  the windows of the little houses light up
    ("Ohne", -0.25),                            # 7  the lamplighter puts out the gas lamp
    ("Also", 0.35),                             # 8  the lab table: hundreds of materials
    ("dünnen", -0.1),                           # 9  the thin filament in the bulb
    ("der durch", -0.1),                        # 10 the switch: the filament glows
    ("Fast", 0.2),                              # 11 it burns through, the pile of dead bulbs grows
    ("Ein Jahr", 0.3),                          # 12 1879: one keeps glowing
    ("einen halben", -0.15),                    # 13 time lapse: the clock races, it still glows
    ("Die Zeitungen", 0.3),                     # 14 the newsboy, people cheer
    ("anderer", 0.0),                           # 15 England at night: a man hurries home
    ("Joseph", 0.2),                            # 16 Swan in his lab, JOSEPH SWAN
    ("Monate", -0.1),                           # 17 the lecture hall: Swan steps up with his bulb
    ("seine", -0.05),                             # 18 Swan holds up his bulb: it glows
    ("siebenhundert", 0.0),                   # 19 the audience gasps, 700
    ("Die beiden", -0.25),                      # 20 the courtroom, the gavel
    ("wem", -0.1),                              # 21 Edison and Swan: mine!
    ("Und am", 0.0),                            # 22 they turn to each other, the handshake
    ("zusammen", 0.0),                          # 23 the EDISWAN sign goes up
    ("Edison", 0.3),                            # 24 the factory: Edison shakes his head
    ("Er hat", -0.35),                           # 25 the test rack: haltbar
    ("billig", -0.15),                          # 26 the packing table, the price tag
    ("Folge", 0.25),                            # 27 CTA: Edison points at us
    ("schreib", -0.25),                         # 28 Swan writes
    ("Joseph", -0.1),                           # 29 Swan shrugs, "?"
]


# ------------------------------------------------------------------------------ helpers
def menlo(m="menlo"):
    W.mood(m)
    K.only(W.LOC_MENLO)


def indoor(loc, m):
    W.mood(m)
    K.only(loc)


def eng(m="london_day"):
    W.mood(m)
    K.only(W.LOC_ENG)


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
    """Hides the lamps / trees / posts standing near the line camera -> subject (all camera keys)."""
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


def pulse(ob, f, k=1.18):
    key(ob, max(1, f - 1), scale=(1.0, 1.0, 1.0))
    key(ob, f + 3, scale=(k, k, k))
    key(ob, f + 8, scale=(1.0, 1.0, 1.0))


def fwd(p, rz, d):
    """The point d metres in front of something at p turned rz."""
    return (p[0] + math.sin(rz) * d, p[1] - math.cos(rz) * d, p[2] if len(p) > 2 else 0.0)


def side(p, rz, d):
    """The point d metres to the local +X side (the character's left hand) of something at p turned rz."""
    return (p[0] + math.cos(rz) * d, p[1] + math.sin(rz) * d, p[2] if len(p) > 2 else 0.0)


def seated_in(ch, n, seat, seed, changes=(), look=False):
    """A character sitting for the whole shot (kit.sit + re-seat every 24 frames: kit.alive does not lift him)."""
    K.sit(ch, 1, seat_h=seat)
    EP.act(ch, 1, n, seed=seed, look=look, idle=False, changes=changes)
    EP.seated(ch, 1, n, seat)
    return ch


def between(src, a, b, w=0.5):
    """rot_z for something at src facing between the points a (w = 0) and b (w = 1)."""
    ra, rb = LR(src[:2], a[:2]), LR(src[:2], b[:2])
    d = (rb - ra + math.pi) % (2 * math.pi) - math.pi
    return ra + w * d


def hold_start():
    """kit.no_stop() gives the curves that end at the cut a LINEAR extrapolation, which also extrapolates BACKWARDS
    before their first key (T-pose-like arms at frame 1 in s24 / s27). A flat key at frame 0 with the first key's
    value keeps everything still until its first key."""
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


def write(ch, f0, f1, name, every=3):
    """Writing in a notepad held in the LEFT hand (EP.notepad + rig.hold): a yellow pencil in the right hand and a
    clearly visible scribbling motion (the hand runs along the lines and jumps back)."""
    pc = empty(name, (0, 0, 0))
    box(f"{name}_b", (0.032, 0.032, 0.44), (0, 0, 0.0), mat("#E8B830", rough=0.5), pc, bevel=0.005)
    box(f"{name}_tip", (0.018, 0.018, 0.05), (0, 0, -0.245), mat("#3A3030", rough=0.5), pc, bevel=0.002)
    hold(ch, pc, "R", loc=(0.0, -0.1, -0.86), rot=(D(-75), 0, 0))
    ch.pose(f0, armL=(-74, 0, -28))
    f, k = f0, 0
    while f < f1:
        ph = k % 4                                                      # three strokes along a line, one jump back
        ch.pose(f, armR=(-76 - 5 * (k % 2), 0, (58 - 10 * ph) if ph < 3 else 62))
        k += 1
        f += every
    ch.pose(f1, armL=(-74, 0, -28))
    return pc


def smoky():
    return mat("#2E2A28", rough=0.25, alpha=0.82, spec=0.6, name="ed_smokyglass")


def blacken(b):
    """A burnt-out bulb: blackened, smoky glass (own material; the clear glass material is shared by all bulbs)."""
    for ob in b.children_recursive:
        if ob.name.endswith(("_glass", "_neck")):
            ob.material_slots[0].material = smoky()
        if ob.name.endswith("_halo"):                                   # the warm halo sphere would glow orange
            ob.scale = (0.001, 0.001, 0.001)                            # (visibility is keyed by handed())
    return b


def lab_set(x, edison_spot=None, rz=None):
    indoor(W.LOC_LAB, "lab")
    # no white globe lamps hanging in the 1878 lab (they read as electric light and blow out): the gas pipes and
    # globes are hidden, their warm light stays
    K.hide(*[f"{W.P}l_gas{k}_{p}" for k in (0, 1) for p in ("globe", "pipe")])
    db = bpy.data.objects.get(f"{W.P}l_deadbulbs_glass")              # the dead bulbs on the tray: dark glass
    if db is not None:
        db.material_slots[0].material = smoky()


def test_bulb(name="TB", glow=0.0):
    """The test bulb on its stand on the lab table."""
    b = EP.bulb(name, s=1.0)
    b.location = W.TEST
    if glow:
        EP.bulb_glow(b, 1, glow)
    return b


def dead_bulb(name, loc, f_on):
    """A dead bulb (dark filament, grey glass) that appears on the tray at f_on (set down by a hand)."""
    b = blacken(EP.bulb(name, s=0.8))
    b.location = loc
    key_visible(b, 0, False)
    key_visible(b, max(1, f_on), True)
    for ob in b.children_recursive:
        key_visible(ob, 0, False)
        key_visible(ob, max(1, f_on), True)
    return b


def handed(b, f_off):
    """A prop in a hand that is set down (its twin appears) at f_off."""
    for ob in [b] + list(b.children_recursive):
        key_visible(ob, 0, True)
        key_visible(ob, max(1, f_off), False)


# ============================================================================== shots
def s01(x):  # Die Glühbirne hat nicht Thomas Edison erfunden. Obwohl ihn dafür alle feiern. — globe hook
    # USA as a pin on the land itself (the default label sits 0.52 frame widths north = in Canada)
    # centred further east (and a little wider) so Menlo Park, the EDISON label and its red X stay in the frame
    # during the drift until the X fades (review 15.12.: they slid out at 2.3 s)
    G.hook(x, lon=-82.0, lat=39.0, view_deg=26, label_txt="", patch="edison",
           wrong=[dict(text="EDISON", word="Edison", lon=-74.34, lat=40.56)],
           pins=[dict(text="USA", lon=-87.0, lat=38.6, dot=False, off=(0.0, 0.0), size=0.11)])


def s02(x):  # Denn Edison ist damals der berühmteste — falling onto Menlo Park, Edison steps out of his lab
    menlo()
    n = x.n
    door = bpy.data.objects["ed_labdoor"]
    key(door, 1, rot=(0, 0, 0))
    key(door, 10, rot=(0, 0, D(-88)))
    p0, p1 = (0.0, W.LAB_Y + 0.7, GZ), (0.0, W.LAB_Y - 1.7, GZ)
    ed = EP.make_edison(p0, 0.0, face="smile")
    fe = 9
    ed.walk(fe, n, p0, p1, step_frames=10)
    EP.act(ed, 1, n, seed=2, look=False, idle=False, changes=[(x.f(0.7), "proud")])
    # life on the road: a man walks by, a woman with a basket
    a0, a1 = (-7.0, -1.2, GZ), (-4.8, -1.2, GZ)
    m = EP.make_local("L2a", 3, a0, D(90), face="smile")
    m.walk(1, n, a0, a1, step_frames=10)
    EP.act(m, 1, n, seed=3, look=False, idle=False)
    b0, b1 = (5.6, 1.4, GZ), (3.6, 1.4, GZ)
    w = EP.make_local("L2b", 2, b0, D(-90), face="smile")
    w.walk(1, n, b0, b1, step_frames=10)
    EP.act(w, 1, n, seed=4, look=False, idle=False)
    K.smoke(W.CHIMNEY, 1, n, n=6, color="#8A8690", seed=2, size=0.9, rise=8.0, alpha=0.45)
    lens = 30
    c2 = (1.5, 2.4, 3.0)
    keys = [(1, (1.0, 4.0, 74.0), (0.6, 6.0, 0.0), 24),                 # straight down (the dive goes on)
            (0.5, (1.6, -1.0, 21.0), (0.2, 9.0, 1.0), 26),
            ck(n, c2, face(p1, SE), lens, yf=0.6)]
    clear(keys, p1, keep=("ed_porch_post-1", "ed_porch_post1"))
    cam(x, keys, hh=0.0)
    fill("S2fill", (1.2, 4.6, 2.8), (0.0, 8.8, 1.9), power=180)
    FX.aim_all()


def s03(x):  # Erfinder Amerikas. — reporters with a box camera, the magnesium flash
    menlo()
    n = x.n
    pe = (0.3, 8.3, GZ)
    # seen from the side (east): the photographer and his box camera on the tripod read in profile, Edison in
    # front of the lens; the flash man stands on the far side (review 15.12.: his back filled the right third)
    r1p = (-2.1, 6.9, GZ)
    c0, c1 = (3.3, 5.0, 1.85), (3.0, 5.35, 1.85)
    bc = (-1.0, 5.85, 0.0)
    ed = EP.make_edison(pe, between(pe, bc, c1, 0.45), face="smile")
    ff = x.f(0.42)
    EP.act(ed, 1, n, seed=5, look=False, changes=[(ff + 3, "proud")])
    EP.hands_back(ed, 1)
    ed.pose(ff + 4, neck=(-4, 0, -8))
    # the photographer behind his box camera, the second reporter lifts the flash pan
    EP.box_camera("BoxCam", bc, toward(bc, pe), h=1.45)
    r0 = EP.make_reporter("R0", 0, fwd(bc, toward(bc, pe), -0.7), toward(bc, pe), face="curious")
    EP.act(r0, 1, n, seed=6, look=False, changes=[(ff + 4, "smile")])
    r0.pose(1, armL=(-50, 0, 10), armR=(-50, 0, -10), neck=(8, 0, 0))     # hands on the camera
    rz1 = toward(r1p, pe, -10)
    r1 = EP.make_reporter("R1", 1, r1p, rz1, face="excited")
    EP.act(r1, 1, n, seed=7, look=False, changes=[(ff + 4, "laugh")])
    fp = EP.flash_pan("Flash")
    EP.hold_bulb(r1, fp, "L", [(1, -120, 0), (ff - 6, -150, 0), (ff + 10, -150, 0), (n, -140, 0)],
                 loc=(0.0, -0.1, -0.84))
    hand = side(r1p, rz1, 0.555 * r1.s)
    puff_at = (hand[0], hand[1], 1.42 * r1.s + 0.78 * r1.s + 0.36)
    EP.flash_puff("Flash_p", puff_at, ff, n=7, seed=3)
    lens = 24
    look = mid((pe[0], pe[1]), (bc[0], bc[1]))
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.6, look=look), ck(n, c1, face(pe, SE), lens, yf=0.6, look=look)]
    clear(keys, pe, keep=("ed_porch_post-1", "ed_porch_post1"))
    clear(keys, bc, keep=("ed_porch_post-1", "ed_porch_post1"))
    cam(x, keys)
    fill("S3fill", (2.6, 5.6, 2.6), (0.0, 7.0, 1.9), power=160)
    FX.aim_all()


def s04(x):  # Achtzehnhundertachtundsiebzig verspricht er — "1878": Edison talks, a reporter writes
    menlo()
    n = x.n
    pe = (0.3, 8.3, GZ)
    # wider, the reporter in the frame (review 15.12.: only Edison; the scribble SFX needs the writing)
    c0, c1 = (0.2, 3.7, 1.95), (0.15, 4.0, 1.95)
    rp = (1.25, 7.7, GZ)
    ed = EP.make_edison(pe, toward(pe, c0, -14), face="talk")
    EP.act(ed, 1, n, seed=8, look=False, changes=[(x.f(0.35), "determined"), (x.f(0.7), "talk")])
    K.talk(ed, 4, n, faces=("talk", "determined"), every=7, amp=6, seed=2)
    EP.present(ed, 6, side="R", hold_to=n)
    r0 = EP.make_reporter("R0", 0, rp, between(rp, pe, c1, 0.75), face="curious")
    EP.act(r0, 1, n, seed=9, look=False, changes=[(x.f(0.5), "excited")])
    pad = EP.notepad("Pad4")
    hold(r0, pad, "L", loc=(0.0, -0.12, -0.84), rot=(D(74), 0, D(-10)))
    write(r0, 1, n, "Pencil4")
    r0.pose(1, neck=(16, 0, 0))                                         # looks down at his notes
    r0.pose(x.f(0.5), neck=(4, 0, 18))                                  # up at Edison
    r0.pose(x.f(0.75), neck=(16, 0, 0))
    FX.say(None, "1878", 3, anchor=(pe[0] - 0.2, pe[1] - 0.2, 2.75), size=0.36, hold=n, tilt=-6, col="#E8A020")
    lens = 28
    look = mid((pe[0], pe[1]), (rp[0], rp[1]))
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.6, look=look), ck(n, c1, face(pe, SE), lens, yf=0.6, look=look)]
    clear(keys, pe, keep=("ed_porch_post-1", "ed_porch_post1"))
    cam(x, keys)
    fill("S4fill", (1.6, 6.0, 2.6), (0.3, 8.3, 1.9), power=160)
    FX.aim_all()


def s05(x):  # eine kleine Lampe für jedes — Edison holds up a little glass bulb
    menlo()
    n = x.n
    pe = (0.3, 8.3, GZ)
    # wider, the bulb held up at face height beside his head (review 15.12.: the hand was cropped, no bulb seen)
    c0, c1 = (0.95, 5.35, 1.95), (0.85, 5.6, 1.97)
    ed = EP.make_edison(pe, toward(pe, c0, -8), face="smile")
    fl = x.fw("Lampe", d=0.4)
    EP.act(ed, 1, n, seed=10, look=False, changes=[(fl, "proud")])
    b = EP.bulb("Bulb5", s=1.0)
    EP.hold_bulb(ed, b, "R", [(1, -40, 4), (max(4, fl - 10), -100, 14), (n, -104, 14)])
    EP.bulb_glow(b, 1, 0.0)
    EP.bulb_glow(b, max(4, fl - 4), 0.0)
    EP.bulb_glow(b, fl + 2, 2.5)                                       # it lights up softly: a lamp
    EP.bulb_glow(b, n, 2.5)
    ed.pose(fl, neck=(0, 0, -14))                                      # looks at his bulb
    ed.pose(fl + 14, neck=(0, 0, -2))                                  # then at us
    rz5 = toward(pe, c0, -8)
    bs = fwd(side(pe, rz5, -0.555 * SE), rz5, 0.3)
    FX.sparkles((bs[0], bs[1], 2.25), fl + 2, n=8, spread=0.18, color="#FFF2C0", seed=5)
    lens = 30
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.6), ck(n, c1, face(pe, SE), lens, yf=0.6)]
    clear(keys, pe, keep=("ed_porch_post-1", "ed_porch_post1"))
    cam(x, keys)
    fill("S5fill", (0.9, 6.4, 2.4), (0.3, 8.3, 1.9), power=150)
    FX.aim_all()


def s06(x):  # Haus, die mit Strom leuchtet. — the windows of the little houses light up one after the other
    menlo()
    n = x.n
    pw = (0.5, -8.2, 0.27)
    # looking down the row: several houses light up one after the other, warm yellow (review 15.12.: one window,
    # burnt out to white at 4.5)
    c0, c1 = (4.6, -2.6, 2.3), (4.2, -2.9, 2.25)
    wo = EP.make_local("Wo6", 2, pw, toward(pw, c0, 0), face="curious")
    fs = x.fw("Strom", d=0.6)
    for j, k in enumerate((3, 2, 1, 0, 4, 5, 6)):
        m = bpy.data.materials.get(f"ed_hwin{k}")
        f_on = max(2, fs - 14 + 3 * j)
        C.key_emission(m, max(1, f_on - 1), 0.0)
        C.key_emission(m, f_on + 2, 1.3)
    EP.act(wo, 1, n, seed=11, look=False, changes=[(fs, "excited"), (fs + 10, "laugh")])
    wo.pose(fs - 6, neck=(-6, 0, -42))                                 # looks at her window
    wo.pose(fs + 6, neck=(-4, 0, -36))
    wo.pose(fs + 12, neck=(0, 0, -4))                                  # then at us, delighted
    K.clap([wo], fs + 8, n, seed=3)
    lens = 22
    look = (-4.2, -8.8)
    keys = [ck(1, c0, face(pw, wo.s), lens, yf=0.55, look=look), ck(n, c1, face(pw, wo.s), lens, yf=0.55, look=look)]
    clear(keys, pw)
    cam(x, keys)
    fill("S6fill", (2.0, -3.6, 2.6), (0.5, -8.2, 2.0), power=150)
    FX.aim_all()


def s07(x):  # Ohne Gas. — the lamplighter puts out the gas lamp
    menlo()
    n = x.n
    gx, gy = W.GAS[2]
    pl = (gx + 0.7, gy - 0.3, GZ)
    rz = toward(pl, (gx, gy), 0)
    c0, c1 = (gx - 2.6, gy + 4.7, 2.3), (gx - 2.2, gy + 4.5, 2.35)
    lo = EP.make_local("Lamp7", 0, pl, rz, face="neutral")
    fo = x.fw("Gas", d=0.5)
    EP.act(lo, 1, n, seed=12, look=False, changes=[(fo + 6, "smile")])
    pole = EP.lamp_pole("Pole7")
    EP.hold_bulb(lo, pole, "R", [(1, -60, 14), (fo - 8, -118, 18), (fo + 8, -118, 18), (n, -104, 16)],
                 loc=(0.0, -0.1, -0.8))
    lo.pose(fo - 8, neck=(-20, 0, 0))                                  # looks up at the lantern
    lo.pose(fo + 10, neck=(-14, 0, 20))                                # then down at us
    fl = bpy.data.objects["ed_gas2_flame"]
    fm = bpy.data.materials.get("ed_gasflame2")
    C.key_emission(fm, 1, 8.0)
    C.key_emission(fm, fo, 8.0)
    C.key_emission(fm, fo + 5, 0.0)
    key(fl, 1, scale=(1.0, 1.0, 1.0))
    key(fl, fo, scale=(1.0, 1.0, 1.0))
    key(fl, fo + 5, scale=(0.05, 0.05, 0.05))
    FX.puff((gx, gy, W.GAS_LANTERN_Z + 0.25), fo + 4, n=4, color="#B8B4B0", seed=7, size=0.04)
    lens = 28
    keys = [ck(1, c0, face(pl, lo.s), lens, yf=0.55), ck(n, c1, face(pl, lo.s), lens, yf=0.55)]
    clear(keys, pl, keep=("ed_gas2",))
    cam(x, keys)
    fill("S7fill", (gx - 1.6, gy + 3.2, 2.6), (pl[0], pl[1], 1.9), power=170)
    FX.aim_all()


def s08(x):  # Also probiert er Hunderte Stoffe — the lab table, an assistant hands Edison a bamboo strip
    lab_set(x)
    n = x.n
    pe, pa, pb = (LX - 0.5, 2.05, GZ), (LX - 1.45, 1.75, GZ), (LX + 1.05, 2.1, GZ)
    c0, c1 = (LX - 0.2, -2.5, 2.15), (LX - 0.5, -2.2, 2.12)
    ed = EP.make_edison(pe, toward(pe, c0, 12), face="curious")
    a0 = EP.make_assistant("A0", 0, pa, toward(pa, pe, -20), face="smile")
    a1 = EP.make_assistant("A1", 1, pb, toward(pb, c0, -18), face="curious")
    fh = x.fw("Hunderte", d=0.35)
    EP.act(ed, 1, n, seed=13, look=False, changes=[(fh + 8, "determined")])
    EP.act(a0, 1, n, seed=14, look=False)
    EP.act(a1, 1, n, seed=15, look=False, changes=[(fh, "excited")])
    sm8 = mat("#D8B060", rough=0.7, noise=0.08)                         # a wider, lighter strip: readable
    s0 = box("S8strip0", (0.04, 0.012, 0.42), (0, 0, 0), sm8, None, bevel=0)
    s1 = box("S8strip1", (0.04, 0.012, 0.42), (0, 0, 0), sm8, None, bevel=0)
    # the hand-over reads (review 15.12.): the assistant reaches out with the strip in his near (right) hand,
    # Edison's right hand meets it at fh and takes it up to look at it
    EP.hold_bulb(a0, s0, "R", [(1, -40, 0), (fh - 6, -66, -36), (fh + 2, -66, -36), (n, -30, 0)],
                 loc=(0.0, -0.1, -0.86))
    EP.hold_bulb(ed, s1, "R", [(1, -30, -4), (fh - 4, -56, -24), (fh + 1, -56, -24), (fh + 10, -92, 6), (n, -94, 6)],
                 loc=(0.0, -0.1, -0.86))
    key_visible(s0, 0, True)
    key_visible(s0, fh, False)
    key_visible(s1, 0, False)
    key_visible(s1, fh, True)
    ed.pose(fh + 6, neck=(8, 0, -10))                                  # looks at the strip
    jar = EP.flask("S8jar", col="#E8DCC0", kind="cone", s=0.9)
    EP.hold_bulb(a1, jar, "R", [(1, -40, 0), (fh - 4, -88, 10), (n, -92, 12)], loc=(0.0, -0.1, -0.86))
    FX.say(None, "HUNDERTE", fh, anchor=(LX - 0.6, 1.9, 3.05), size=0.3, hold=n, tilt=-5, col="#E8302E")
    lens = 28
    lk8 = (pe[0] - 0.4, pe[1])
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.6, look=lk8), ck(n, c1, face(pe, SE), lens, yf=0.6, look=lk8)]
    clear(keys, pe)
    cam(x, keys)
    fill("S8fill", (LX, -1.0, 2.8), (LX - 0.5, 2.0, 1.9), power=220)
    FX.aim_all()


def s09(x):  # dünnen Faden in der Birne aus, — Edison holds the bulb up beside his face: the thin filament
    lab_set(x)
    n = x.n
    pe = (LX - 0.2, 2.05, GZ)
    c0, c1 = (LX - 1.45, -0.4, 1.95), (LX - 1.3, -0.15, 1.93)
    ed = EP.make_edison(pe, toward(pe, c0, 10), face="curious")
    fd = x.fw("dünnen", d=0.15)
    EP.act(ed, 1, n, seed=16, look=False, changes=[(x.f(0.55), "determined")])
    b = EP.bulb("Bulb9", s=1.0)
    EP.hold_bulb(ed, b, "R", [(1, -84, 46), (x.f(0.5), -90, 48), (n, -92, 50)])
    ed.pose(1, neck=(4, 0, -22))                                       # studies the filament
    ed.pose(n, neck=(6, 0, -26))
    EP.bulb_glow(b, 1, 2.8, light=8.0)                                 # a faint orange filament: readable
    rz = toward(pe, c0, 10)
    sh = side(pe, rz, -0.555 * SE)
    bp = fwd((sh[0], sh[1], 0.0), rz, 0.76)
    FX.sparkles((bp[0], bp[1], 1.42 * SE + 0.32), fd + 2, n=6, spread=0.08, color="#FFF2C0", seed=6, size=0.03)
    a2p = (LX + 1.2, 2.2, GZ)
    a2 = EP.make_assistant("A2", 2, a2p, toward(a2p, pe, -30), face="curious")
    EP.act(a2, 1, n, seed=17, look=False)
    EP.ponder(a2, 4, tilt=8, hold_to=n)
    lens = 34
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.62), ck(n, c1, face(pe, SE), lens, yf=0.62)]
    clear(keys, pe)
    cam(x, keys)
    fill("S9fill", (LX - 0.6, 0.8, 2.4), (LX - 0.2, 2.0, 1.9), power=90)
    FX.aim_all()


def s10(x):  # der durch Strom glüht. — Edison closes the knife switch: the filament glows
    lab_set(x)
    n = x.n
    sx, sy, sz = W.SWITCH
    pe = (sx + 0.72, 2.0, GZ)
    c0, c1 = (LX - 0.1, -1.0, 1.7), (LX + 0.05, -0.8, 1.72)
    ed = EP.make_edison(pe, toward(pe, c0, 4), face="curious")
    fg = x.fw("glüht", d=0.6)
    fsw = max(6, fg - 7)
    EP.act(ed, 1, n, seed=18, look=False, changes=[(fg + 2, "excited")])
    ed.pose(1, armR=(-30, 0, 12))
    ed.pose(fsw - 5, armR=(-58, 0, 22))
    ed.pose(fsw, armR=(-44, 0, 22))                                    # pushes the blade down
    ed.pose(fsw + 10, armR=(-40, 0, 18))
    ed.pose(fsw - 3, neck=(12, 0, 26))                                 # watches the bulb
    ed.pose(fg + 8, neck=(4, 0, 10))
    piv = bpy.data.objects["ed_l_switch"]
    key(piv, 1, rot=(0, D(-70), 0))
    key(piv, fsw - 4, rot=(0, D(-62), 0))
    key(piv, fsw, rot=(0, 0, 0))
    b = test_bulb("TB10")
    EP.bulb_glow(b, 1, 0.0)
    EP.bulb_glow(b, fsw, 0.0)
    EP.bulb_glow(b, fsw + 3, 1.5)
    EP.bulb_glow(b, fg, 6.0)
    FX.sparkles((W.TEST[0], W.TEST[1], W.TEST[2] + 0.22), fg, n=8, spread=0.12, color="#FFE8A8", seed=8, size=0.03)
    a1p = (LX - 0.9, 2.15, GZ)
    a1 = EP.make_assistant("A1", 1, a1p, toward(a1p, W.TEST, -10), face="curious")
    EP.act(a1, 1, n, seed=19, look=False, changes=[(fg + 3, "excited")])
    lens = 32
    look = mid((pe[0], pe[1]), (W.TEST[0], W.TEST[1]))
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.62, look=look), ck(n, c1, face(pe, SE), lens, yf=0.62, look=look)]
    clear(keys, pe)
    cam(x, keys)
    fill("S10fill", (LX + 0.4, -0.4, 2.4), (pe[0], pe[1], 1.9), power=170)
    FX.aim_all()


def s11(x):  # Fast alle brennen sofort durch. — it flares and dies; the pile of dead bulbs grows
    lab_set(x)
    n = x.n
    pe, pa = (LX + 0.45, 2.0, GZ), (LX + 1.75, 1.95, GZ)
    c0, c1 = (LX + 1.2, -1.7, 1.85), (LX + 1.0, -1.45, 1.85)
    ed = EP.make_edison(pe, toward(pe, c0, 0), face="excited")
    fb = x.fw("brennen", d=0.2)
    EP.act(ed, 1, n, seed=20, look=False, changes=[(fb + 1, "shock"), (fb + 10, "sad")])
    b = test_bulb("TB11", glow=6.0)
    EP.bulb_flare(b, fb, base=6.0, dur=6)
    FX.puff((W.TEST[0], W.TEST[1], W.TEST[2] + 0.24), fb + 4, n=4, color="#5A5658", seed=9, size=0.03)
    FX.sparkles((W.TEST[0], W.TEST[1], W.TEST[2] + 0.22), fb, n=6, spread=0.1, color="#FFF6C8", seed=10, size=0.03)
    ed.pose(fb + 10, neck=(18, 0, 6), armL=(-8, 0, 6), armR=(-8, 0, -6))   # a sigh: head and shoulders down
    key(ed.hips, fb + 10, loc=(0, 0, 0.7 * SE))
    key(ed.hips, fb + 22, loc=(0, 0, 0.72 * SE))
    # the assistant puts one more dead bulb on the tray, Edison another one
    rx, ry, rz = W.TRAY
    a1 = EP.make_assistant("A1", 1, pa, toward(pa, (rx, ry), 0), face="worried")
    EP.act(a1, 1, n, seed=21, look=False, changes=[(fb + 4, "sad")])
    fd1 = min(n - 6, fb + 16)
    h1 = blacken(EP.bulb("DB11a_h", s=0.8))
    EP.hold_bulb(a1, h1, "R", [(1, -40, 0), (fd1 - 8, -62, 6), (fd1, -50, 8), (n, -30, 0)], loc=(0.0, -0.1, -0.86))
    handed(h1, fd1)
    dead_bulb("DB11a", (rx - 0.1, ry + 0.05, rz + 0.12), fd1)
    fd2 = min(n - 3, fd1 + 12)
    h2 = blacken(EP.bulb("DB11b_h", s=0.8))
    EP.hold_bulb(ed, h2, "L", [(1, -30, 0), (fd2 - 8, -60, -18), (fd2, -52, -20), (n, -30, -6)],
                 loc=(0.0, -0.1, -0.86))
    handed(h2, fd2)
    dead_bulb("DB11b", (rx + 0.12, ry - 0.04, rz + 0.12), fd2)
    lens = 30
    look = mid((pe[0], pe[1]), (rx, ry))
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.62, look=look), ck(n, c1, face(pe, SE), lens, yf=0.62, look=look)]
    clear(keys, pe)
    cam(x, keys)
    fill("S11fill", (LX + 1.0, -0.8, 2.5), (pe[0], pe[1], 1.9), power=180)
    FX.aim_all()


def s12(x):  # Ein Jahr später glüht endlich einer, — "1879": it glows and stays on, the team is thrilled
    lab_set(x)
    n = x.n
    pe, pa, pb = (LX + 0.05, 2.1, GZ), (LX - 1.25, 2.0, GZ), (LX + 1.35, 2.05, GZ)
    c0, c1 = (LX + 0.35, -1.3, 1.3), (LX + 0.25, -1.05, 1.32)       # low: the bulb rises above the subtitles
    ed = EP.make_edison(pe, toward(pe, c0, 0), face="curious")
    fg = x.fw("glüht", d=0.35)
    EP.act(ed, 1, n, seed=22, look=False, changes=[(fg, "excited"), (fg + 12, "laugh")])
    b = test_bulb("TB12", glow=0.0)
    EP.bulb_glow(b, 1, 1.0)
    EP.bulb_glow(b, fg, 6.0)
    EP.bulb_glow(b, n, 6.5)
    a0 = EP.make_assistant("A0", 0, pa, toward(pa, c0, 18), face="curious")
    a1 = EP.make_assistant("A1", 1, pb, toward(pb, c0, -18), face="curious")
    EP.act(a0, 1, n, seed=23, look=False, changes=[(fg + 4, "excited")])
    EP.act(a1, 1, n, seed=24, look=False, changes=[(fg + 6, "laugh")])
    EP.cheer_arm(a0, fg + 6, side="L")
    EP.cheer_arm(a1, fg + 8, side="R")
    ed.pose(fg + 4, armL=(-62, 0, 34), armR=(-62, 0, -34))             # open arms: yes!
    FX.say(None, "1879", 3, anchor=(LX + 0.6, 2.0, 2.55), size=0.3, hold=n, tilt=-6, col="#E8A020")
    FX.sparkles((W.TEST[0], W.TEST[1], W.TEST[2] + 0.22), fg + 1, n=10, spread=0.16, color="#FFE8A8", seed=11,
                size=0.035)
    lens = 30
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.72), ck(n, c1, face(pe, SE), lens, yf=0.72)]
    clear(keys, pe)
    cam(x, keys)
    fill("S12fill", (LX + 0.3, -0.6, 2.4), (pe[0], pe[1], 1.9), power=170)
    FX.aim_all()


def s13(x):  # einen halben Tag lang. — time lapse: the clock races, the assistant dozes and wakes, still glowing
    lab_set(x)
    n = x.n
    sp = (W.STOOLS[0][0], W.STOOLS[0][1], 0.0)
    c0, c1 = (LX - 1.55, -1.5, 1.75), (LX - 1.75, -1.25, 1.78)
    a1 = EP.make_assistant("A1", 1, sp, toward(sp, c0, 0), face="neutral")
    K.sit(a1, 1, seat_h=W.STOOL_H)
    fw_ = x.f(0.72)
    EP.act(a1, 1, n, seed=25, look=False, idle=False, blink=False,
           changes=[(x.f(0.2), "closed"), (fw_, "shock"), (fw_ + 8, "smile")])
    EP.doze(a1, 1, n, W.STOOL_H, wake=fw_)
    hh, mh = bpy.data.objects["ed_l_hhand"], bpy.data.objects["ed_l_mhand"]
    key(mh, 1, rot=(0, 0, 0))
    key(mh, n, rot=(0, D(360 * 6), 0))
    key(hh, 1, rot=(0, D(300), 0))
    key(hh, n, rot=(0, D(300 + 180), 0))
    linear(mh)
    linear(hh)
    b = test_bulb("TB13", glow=6.0)
    EP.bulb_glow(b, n, 6.0)
    pe = (LX + 0.6, 2.25, GZ)                                          # Edison watches over the bulb, proud
    ed = EP.make_edison(pe, toward(pe, c0, -10), face="proud")
    EP.act(ed, 1, n, seed=26, look=False)
    EP.hands_back(ed, 1)
    lens = 28
    fc = face_sit(sp, a1.s, W.STOOL_H)
    look = (LX - 2.3, 3.0)
    keys = [ck(1, c0, fc, lens, yf=0.65, look=look), ck(n, c1, fc, lens, yf=0.65, look=look)]
    clear(keys, sp)
    cam(x, keys)
    fill("S13fill", (LX - 1.8, -0.4, 2.4), (sp[0], sp[1], 1.8), power=180)
    FX.aim_all()


def s14(x):  # Die Zeitungen jubeln. — the newsboy waves the paper, people cheer
    menlo()
    n = x.n
    pk = (1.5, -1.2, GZ)
    c0, c1 = (1.9, -4.9, 1.4), (1.75, -4.5, 1.42)
    kid = EP.make_local("Kid", 1, pk, toward(pk, c0, 0), face="excited")
    fj = x.fw("jubeln", d=0.4)
    EP.act(kid, 1, n, seed=27, look=False, changes=[(fj, "laugh")])
    pa = EP.newspaper("News14")
    keys_ = [(1, -150, -6)]
    f, k = 4, 0
    while f < n + 10:
        keys_.append((f, -158 if k % 2 else -146, -10 if k % 2 else 4))
        f += 6
        k += 1
    EP.hold_bulb(kid, pa, "R", keys_, loc=(0.0, -0.1, -0.84))
    folk = []
    for j, (q, kk) in enumerate((((0.0, 0.7, GZ), 3), ((3.0, 0.9, GZ), 2), ((-1.3, 1.6, GZ), 5),
                                  ((4.0, 1.9, GZ), 6))):
        lo = EP.make_local(f"L14_{j}", kk, q, toward(q, c0, 10 if q[0] < pk[0] else -10), face="curious")
        EP.act(lo, 1, n, seed=28 + j, look=False, changes=[(fj - 4 + 2 * j, "excited"), (fj + 8, "laugh")])
        folk.append(lo)
    K.cheer(folk, fj - 2, n + 10, seed=6)
    lens = 28
    keys = [ck(1, c0, face(pk, kid.s), lens, yf=0.55), ck(n, c1, face(pk, kid.s), lens, yf=0.55)]
    clear(keys, pk)
    cam(x, keys)
    fill("S14fill", (1.8, -3.4, 2.0), (pk[0], pk[1], 1.4), power=150)
    FX.aim_all()


def s15(x):  # Aber ein anderer war schneller. — England at night: a bearded man in a top hat hurries along
    eng("london_night")
    n = x.n
    p0, p1 = (EX - 15.0, 1.4, GZ), (EX - 10.6, 1.5, GZ)
    sw = EP.make_swan(p0, D(90), face="determined", hat=True)
    sw.walk(1, n, p0, p1, step_frames=7)
    EP.act(sw, 1, n, seed=32, look=False, idle=False)
    lp = (EX - 9.2, 4.7, GZ)
    la = EP.make_local("L15", 7, lp, toward(lp, (EX - 12.0, 1.4), 0), face="curious")
    EP.act(la, 1, n, seed=33, look=False, changes=[(x.f(0.6), "shock")])
    la.pose(x.f(0.5), neck=(0, 0, -30))
    c0, c1 = (EX - 6.8, 0.9, 1.95), (EX - 5.4, 0.95, 1.95)
    lens = 32
    keys = [ck(1, c0, face(p0, SS), lens, yf=0.6), ck(n, c1, face(p1, SS), lens, yf=0.6)]
    clear(keys, p1)
    cam(x, keys)
    fill("S15fill", (EX - 6.0, 0.2, 2.6), (EX - 11.0, 1.4, 1.9), power=200)
    FX.aim_all()


def s16(x):  # Joseph Swan, ein Chemiker aus England. — Swan in his lab with a flask, "JOSEPH SWAN"
    indoor(W.LOC_SWAN, "swanlab")
    n = x.n
    ps = W.SWAN_SPOT
    c0, c1 = (SX + 0.55, -1.7, 2.05), (SX + 0.35, -1.4, 2.05)
    sw = EP.make_swan(ps, toward(ps, c0, 6), face="curious")
    EP.act(sw, 1, n, seed=34, look=False, changes=[(x.f(0.5), "proud")])
    fl = EP.flask("Fl16", col="#3AA8D8", kind="round")
    keys_ = [(1, -84, -16, 0)]
    for k in range(5):
        keys_.append((4 + k * 6, -86, -16, 12 if k % 2 else -12))      # swirls the flask
    keys_.append((n, -84, -16, 0))
    EP.hold_up(sw, fl, "R", keys_, loc=(0.0, -0.1, -0.86))
    sw.pose(1, neck=(2, 0, -18))                                        # looks at his flask
    sw.pose(x.f(0.55), neck=(0, 0, -2))                                 # then at us
    fj = max(3, x.fw("Joseph", d=0.05) + 2)
    FX.say(None, "JOSEPH SWAN", fj, anchor=(ps[0] + 0.1, ps[1] - 0.1, 3.0), size=0.24, hold=n, tilt=-5,
           col="#1F9AE8")
    lens = 30
    keys = [ck(1, c0, face(ps, SS), lens, yf=0.6), ck(n, c1, face(ps, SS), lens, yf=0.6)]
    clear(keys, ps)
    cam(x, keys)
    fill("S16fill", (SX + 0.5, -0.6, 2.6), (ps[0], ps[1], 1.9), power=45)    # less fill: Swan's face burnt out
    FX.aim_all()


def hall_audience(n, front_only=False, seed=40, changes=()):
    """The rigged audience of rows 0-1 (seated, facing the stage, +Y)."""
    out = []
    spots = [(0, -3.3, 2), (0, -1.6, 3), (0, 0.3, 4), (0, 2.1, 5), (0, 3.9, 7),
             (1, -2.5, 6), (1, -0.8, 0), (1, 1.2, 3), (1, 3.0, 2)]
    for j, (row, dx, kk) in enumerate(spots):
        if front_only and row != 0:
            continue
        y, z = W.hall_row(row)
        p = (HX + dx, y + 0.05, z)
        lo = EP.make_local(f"Au{j}", kk, p, math.pi, face="curious", hat=False)
        seated_in(lo, n, W.ROW_SEAT, seed + j, changes=[(f + j % 3, e) for f, e in changes])
        out.append((lo, p))
    return out


def s17(x):  # Monate vorher hat er — the lecture hall: Swan steps onto the stage with his bulb
    indoor(W.LOC_HALL, "hall")
    n = x.n
    p0, p1 = (HX - 2.6, 5.6, W.STAGE_Z), (HX - 0.4, 5.45, W.STAGE_Z)
    sw = EP.make_swan(p0, D(90), face="smile")
    fst = x.f(0.6)
    sw.walk(1, fst, p0, p1, step_frames=9)
    c0, c1 = (HX + 0.4, -0.95, 2.15), (HX + 0.2, -0.7, 2.2)
    K.turn(sw, fst, fst + 8, D(90), toward(p1, c1, 0), loc=p1)
    EP.act(sw, fst, n, seed=35, look=False, changes=[(fst + 4, "proud")])
    b = EP.bulb("Bulb17", s=1.0)
    EP.hold_bulb(sw, b, "L", [(f, -24, 0) for f in range(1, fst + 1, 3)] + [(fst + 8, -60, -10), (n, -70, -10)])
    hall_audience(n, seed=40)
    lens = 30
    keys = [ck(1, c0, face(p0, SS), lens, yf=0.62, look=(HX - 1.4, 5.4)),
            ck(n, c1, face(p1, SS), lens, yf=0.62, look=(HX - 0.4, 5.3))]
    cam(x, keys)
    fill("S17fill", (HX, 1.5, 3.4), (p1[0], p1[1], W.STAGE_Z + 1.9), power=240)
    FX.aim_all()


def s18(x):  # seine Glühbirne schon vor über — Swan holds his bulb up: it glows
    indoor(W.LOC_HALL, "hall")
    n = x.n
    ps = (HX - 0.4, 5.45, W.STAGE_Z)
    c0, c1 = (HX + 0.3, 2.1, 2.55), (HX + 0.15, 2.45, 2.58)
    sw = EP.make_swan(ps, toward(ps, c0, -6), face="proud")
    fg = x.fw("Glühbirne", d=0.3)
    EP.act(sw, 1, n, seed=36, look=False, changes=[(fg + 4, "smile")])
    b = EP.bulb("Bulb18", s=1.3)                                      # bigger: the key prop
    # the arm out to the side (review 15.12.: the raised forearm crossed his face), the bulb clearly glowing
    EP.hold_bulb(sw, b, "L", [(1, -70, 4), (fg - 4, -140, 6), (n, -144, 6)], loc=(0.0, -0.1, -0.7))
    EP.bulb_glow(b, 1, 0.0)
    EP.bulb_glow(b, fg, 0.0)
    EP.bulb_glow(b, fg + 4, 22.0, light=60.0)
    EP.bulb_glow(b, n, 22.0, light=60.0)
    sw.pose(fg, neck=(-8, 0, 12))                                       # looks up at the light
    sw.pose(fg + 14, neck=(0, 0, 2))
    rz = toward(ps, c0, -6)
    sh = side(ps, rz, 0.555 * SS)
    FX.sparkles((sh[0], sh[1] - 0.3, W.STAGE_Z + 2.4), fg + 4, n=10, spread=0.2, color="#FFE8A8", seed=12, size=0.035)
    lens = 30
    keys = [ck(1, c0, face(ps, SS), lens, yf=0.56), ck(n, c1, face(ps, SS), lens, yf=0.56)]
    cam(x, keys)
    fill("S18fill", (HX + 0.3, 3.0, 3.0), (ps[0], ps[1], W.STAGE_Z + 1.9), power=120)
    FX.aim_all()


def s19(x):  # siebenhundert Leuten gezeigt. — the audience gasps, "700"
    indoor(W.LOC_HALL, "hall")
    n = x.n
    f7 = x.fw("siebenhundert", d=0.15)
    aud = hall_audience(n, seed=50, changes=[(f7, "shock"), (f7 + 14, "excited")])
    main, mp = aud[2]                                                   # the woman in the middle of the front row
    for lo, p in aud:
        lo.pose(f7, armL=(-40, 0, 6), armR=(-40, 0, -6))
    K.clap([lo for lo, p in aud], f7 + 16, n + 10, seed=7)
    FX.say(None, "700", f7, anchor=(HX + 0.4, -2.0, 4.6), size=0.7, hold=n, tilt=-6, col="#E8A020")
    c0, c1 = (HX + 0.8, 3.7, 2.55), (HX + 0.6, 3.9, 2.6)
    lens = 24
    fc = face_sit(mp, main.s, W.ROW_SEAT)
    keys = [ck(1, c0, fc, lens, yf=0.6, look=(HX + 0.3, -1.0)), ck(n, c1, fc, lens, yf=0.6, look=(HX + 0.2, -1.0))]
    cam(x, keys)
    fill("S19fill", (HX + 0.6, 3.2, 3.4), (HX, 0.0, 1.8), power=260)
    FX.aim_all()


def s20(x):  # Die beiden streiten vor Gericht, — the courtroom: they argue, the judge brings down the gavel
    indoor(W.LOC_COURT, "court")
    n = x.n
    jp = W.JUDGE
    ju = EP.make_judge(jp, 0.0, face="neutral")
    fgv = x.fw("Gericht", d=0.82)
    seated_in(ju, n, W.JUDGE_SEAT, 60, changes=[(fgv - 14, "angry"), (fgv + 6, "determined")])
    gv = EP.gavel("Gavel20")
    hold(ju, gv, "L", loc=(0.0, 0.0, -0.8))
    EP.gavel_hit(ju, fgv, side="L")
    pe, ps = (CX - 1.15, 1.75, GZ), (CX + 1.15, 1.75, GZ)
    c0, c1 = (CX + 0.5, -2.0, 2.6), (CX + 0.3, -1.6, 2.6)
    ed = EP.make_edison(pe, toward(pe, ps, -40), face="angry")
    sw = EP.make_swan(ps, toward(ps, pe, 40), face="angry")
    EP.act(ed, 1, n, seed=61, look=False, changes=[(fgv + 1, "shock"), (fgv + 6, "worried")])
    EP.act(sw, 1, n, seed=62, look=False, changes=[(fgv + 2, "shock"), (fgv + 7, "worried")])
    K.talk(ed, 2, fgv - 4, faces=("angry", "talk"), every=6, amp=6, seed=3)
    # a real argument, no touching (review 15.12.: thumbs-up / high-five look): Edison jabs his finger at Swan,
    # Swan crosses his arms and shakes his head
    sgn = 1 if (side(pe, toward(pe, ps, -40), 1.0)[0] - pe[0]) > 0 else -1    # which hand is on Swan's side
    hs = "L" if sgn > 0 else "R"
    EP.point_at(ed, 6, side=hs, up=2, out=34, hold_to=fgv - 2)          # out: he is turned 40 deg to us
    for k in range(3):                                                  # jabs
        ed.pose(10 + k * 7, **{"arm" + hs: (-86, 0, (1 if hs == "L" else -1) * 34)})
        ed.pose(13 + k * 7, **{"arm" + hs: (-76, 0, (1 if hs == "L" else -1) * 34)})
    EP.arm_down(ed, fgv + 2, side=hs)
    EP.ponder(sw, 8, tilt=-6, hold_to=fgv - 2)                          # arms crossed
    EP.nod_no(sw, 14, n=1, amp=14, dur=4)
    sw.pose(fgv + 2, armL=(-20, 0, 6), armR=(-20, 0, -6))
    for ch in (ed, sw):                                                 # both jump at the knock and look up
        ch.pose(fgv + 2, neck=(-10, 0, 0))
    lens = 26
    head = mid(face(pe, SE), face(ps, SS))
    keys = [ck(1, c0, head, lens, yf=0.52, look=(CX, 2.6)), ck(n, c1, head, lens, yf=0.52, look=(CX, 2.6))]
    cam(x, keys)
    fill("S20fill", (CX + 0.4, -0.8, 3.0), (CX, 2.0, 2.0), power=240)
    FX.aim_all()


def s21(x):  # wem die Erfindung gehört. — close: each taps his own chest: mine!
    indoor(W.LOC_COURT, "court")
    n = x.n
    pe, ps = (CX - 0.85, 1.7, GZ), (CX + 0.85, 1.7, GZ)
    c0, c1 = (CX - 0.55, 3.45, 2.05), (CX + 0.4, 3.45, 2.05)
    ed = EP.make_edison(pe, toward(pe, ps, 40), face="angry")
    sw = EP.make_swan(ps, toward(ps, pe, -40), face="angry")
    fe = x.fw("Erfindung", d=0.4)
    fg = x.fw("gehört", d=0.75)
    EP.act(ed, 1, n, seed=63, look=False, changes=[(fe - 2, "determined"), (fg, "angry")])
    EP.act(sw, 1, n, seed=64, look=False, changes=[(fg - 2, "determined")])
    EP.chest_tap(ed, max(4, fe - 6), side="R", hold_to=fe + 8)
    EP.arm_down(ed, fe + 12, side="R")
    EP.chest_tap(sw, fg - 4, side="L", hold_to=n)
    ju = EP.make_judge((CX, W.JUDGE[1], W.DAIS_Z), 0.0, face="angry")      # behind the camera (keeps the room alive)
    seated_in(ju, n, W.JUDGE_SEAT, 65)
    lens = 28
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.6), ck(x.f(0.45), mid(c0, c1), face(pe, SE), lens, yf=0.6),
            ck(n, c1, face(ps, SS), lens, yf=0.6)]
    cam(x, keys)
    fill("S21fill", (CX, 3.0, 2.8), (CX, 1.7, 1.9), power=220)
    FX.aim_all()


def shop_scene(n, sign_lift=None):
    """The English street by day in front of the shop. sign_lift = (f0, f1): the EDISWAN sign is lifted from
    z 2.5 to its place by two workers on ladders; None: no sign yet."""
    eng("london_day")
    if sign_lift is None:
        return None
    sx, sy, sz = W.SIGN_SPOT
    root = empty("Sign23", (sx, sy - 0.12, 2.5))
    box("Sign23_b", (3.8, 0.06, 0.95), (0, 0.04, 0), mat("#1E3A2A", rough=0.5), root, bevel=0.02)
    d = decal("Sign23_ediswan", "ed_sign_ediswan.png", (3.6, 0.8), (0, 0.0, 0), root, rough=0.6)
    W.one_sided(d)
    f0, f1 = sign_lift
    key(root, 1, loc=(sx, sy - 0.14, 2.5))
    key(root, f0, loc=(sx, sy - 0.14, 2.5))
    key(root, f1, loc=(sx, sy - 0.14, sz))
    key(root, f1 + 3, loc=(sx, sy - 0.12, sz))
    wk = []
    for j, (dx, kk) in enumerate(((-2.3, 6), (2.3, 3))):
        lx = sx + dx
        lr = empty(f"Ladder23_{j}", (lx, sy - 0.75, 0.0))
        for s_ in (-1, 1):
            box(f"Ladder23_{j}_r{s_}", (0.06, 0.06, 2.6), (s_ * 0.25, 0.25, 1.25), mat("#8A6038", rough=0.8), lr,
                rot=(D(-12), 0, 0), bevel=0)
        for k in range(6):
            box(f"Ladder23_{j}_s{k}", (0.5, 0.05, 0.05), (0, 0.04 + k * 0.08 + 0.0, 0.3 + k * 0.4),
                mat("#8A6038", rough=0.8), lr, bevel=0)
        w = EP.make_local(f"Wk{j}", kk, (lx, sy - 0.55, 1.1), math.pi, face="determined", hat=True)
        EP.act(w, 1, n, seed=70 + j, look=False)
        w.pose(1, armL=(-120, 0, 10), armR=(-120, 0, -10))
        w.pose(f0, armL=(-122, 0, 10), armR=(-122, 0, -10))
        w.pose(f1, armL=(-160, 0, 12), armR=(-160, 0, -12))
        w.pose(f1 + 8, armL=(-150, 0, 10), armR=(-150, 0, -10))
        wk.append(w)
    return root


def s22(x):  # Und am Ende? — the street by day: they face each other, Edison offers his hand
    shop_scene(x.n)
    n = x.n
    sx, sy, sz = W.SIGN_SPOT
    pe, ps = (sx - 0.8, 3.4, GZ), (sx + 0.8, 3.5, GZ)
    c0, c1 = (sx + 0.1, 0.4, 1.95), (sx + 0.05, 0.75, 1.95)
    ed = EP.make_edison(pe, toward(pe, ps, -30), face="worried")
    sw = EP.make_swan(ps, toward(ps, pe, 30), face="worried", hat=True)
    fe = x.fw("Ende", d=0.4)
    EP.act(ed, 1, n, seed=72, look=False, changes=[(fe, "curious"), (fe + 14, "smile")])
    EP.act(sw, 1, n, seed=73, look=False, changes=[(fe + 8, "curious"), (fe + 20, "smile")])
    ed.pose(max(2, fe - 8), armR=(-22, 0, -4))
    ed.pose(fe + 2, armR=(-62, 0, 14))                                  # offers his hand
    ed.pose(n, armR=(-64, 0, 14))
    sw.pose(fe + 10, armR=(-30, 0, 4))
    sw.pose(n, armR=(-58, 0, 14))                                       # and Swan takes it
    sw.pose(fe + 2, neck=(4, 0, 0))
    lens = 30
    head = mid(face(pe, SE), face(ps, SS))
    keys = [ck(1, c0, head, lens, yf=0.6), ck(n, c1, head, lens, yf=0.6)]
    clear(keys, head)
    cam(x, keys)
    fill("S22fill", (sx, 1.2, 2.6), (sx, 3.4, 1.9), power=180)
    FX.aim_all()


def s23(x):  # Gründen sie zusammen eine Firma. — the handshake while the EDISWAN sign goes up over the shop
    n = x.n
    fz = x.fw("zusammen", d=0.05)
    f0, f1 = max(2, fz - 2), min(n - 6, fz + 20)
    shop_scene(n, sign_lift=(f0, f1))
    sx, sy, sz = W.SIGN_SPOT
    pe, ps = (sx - 0.62, 2.6, GZ), (sx + 0.62, 2.65, GZ)
    c0, c1 = (sx + 0.2, -2.3, 2.7), (sx + 0.1, -1.9, 2.7)             # higher: the sign clear of Swan's top hat
    ed = EP.make_edison(pe, toward(pe, ps, -24), face="smile")
    sw = EP.make_swan(ps, toward(ps, pe, 24), face="smile", hat=True)
    EP.act(ed, 1, n, seed=74, look=False, changes=[(f1, "laugh")])
    EP.act(sw, 1, n, seed=75, look=False, changes=[(f1 + 2, "proud")])
    EP.handshake(ed, sw, 2, n, pumps=3)
    for ch in (ed, sw):
        ch.pose(f1 - 6, neck=(-22, 0, 0))                               # both look up at the new sign
        ch.pose(f1 + 10, neck=(-6, 0, 0))
    lens = 24
    head = mid(face(pe, SE), face(ps, SS))
    keys = [ck(1, c0, head, lens, yf=0.55), ck(n, c1, head, lens, yf=0.55)]
    clear(keys, head)
    clear(keys, (sx, sy), margin=0.9)                                   # nothing in front of the sign
    cam(x, keys)
    fill("S23fill", (sx, 0.0, 2.4), (sx, 2.6, 1.9), power=180)
    FX.aim_all()


def factory_workers(n, seed=80):
    out = []
    for j, (dx, kk) in enumerate(((1.25, 4), (2.2, 6))):
        p = (FXX + dx, 1.6, GZ)
        w = EP.make_local(f"Fw{j}", kk, p, toward(p, (FXX + dx - 0.3, -3.0), 0), face="smile", hat=(kk == 4))
        EP.act(w, 1, n, seed=seed + j, look=False)
        w.pose(1, armL=(-52, 0, 8), armR=(-52, 0, -8), neck=(18, 0, 0))   # working at the table
        for f in range(1, n + 20, 10):
            w.pose(f, armR=(-52 - (8 if (f // 10) % 2 else 0), 0, -8))
        out.append(w)
    return out


def s24(x):  # Edison hat die Glühbirne also nicht erfunden. — the factory: Edison shakes his head, Swan beside him
    indoor(W.LOC_FACTORY, "factory")
    n = x.n
    pe, ps = (FXX - 2.4, 3.4, GZ), (FXX - 1.1, 3.55, GZ)
    c0, c1 = (FXX - 1.35, -0.6, 2.05), (FXX - 1.5, -0.25, 2.05)
    ed = EP.make_edison(pe, toward(pe, c0, -4), face="smile")
    sw = EP.make_swan(ps, toward(ps, c0, 8), face="smile")
    fn = x.fw("nicht", d=0.6)
    EP.act(ed, 1, n, seed=82, look=False, changes=[(fn - 2, "neutral"), (fn + 14, "smile")])
    EP.act(sw, 1, n, seed=83, look=False, changes=[(fn + 6, "laugh")])
    b = EP.bulb("Bulb24", s=1.0)
    # the bulb in front of his chest, inside the frame; a clear, wide head shake (review 15.12.)
    EP.hold_bulb(ed, b, "R", [(1, -66, 30), (n, -68, 32)])
    EP.bulb_glow(b, 1, 1.5, light=20.0)
    EP.nod_no(ed, max(2, fn - 6), n=3, amp=26, dur=4)
    sw.pose(1, armL=(-6, 0, 4), armR=(-6, 0, -4))                       # arms relaxed at his sides
    K.nod(sw, fn + 8, n=2, amp=10)
    factory_workers(n)
    lens = 28
    lk = (mid(pe, ps)[0] - 0.1, mid(pe, ps)[1])
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.6, look=lk), ck(n, c1, face(pe, SE), lens, yf=0.6, look=lk)]
    clear(keys, pe)
    cam(x, keys)
    fill("S24fill", (FXX - 1.4, 0.8, 2.8), (FXX - 1.8, 3.4, 1.9), power=220)
    FX.aim_all()


def s25(x):  # Er hat sie haltbar und — Edison proudly holds up a glowing bulb by the test rack, "HALTBAR"
    indoor(W.LOC_FACTORY, "factory")
    n = x.n
    pe = (FXX - 2.7, 4.15, GZ)
    c0, c1 = (FXX - 2.05, 1.9, 1.95), (FXX - 2.15, 2.2, 1.95)
    ed = EP.make_edison(pe, toward(pe, c0, -8), face="proud")
    fh = x.fw("haltbar", d=0.5)
    EP.act(ed, 1, n, seed=84, look=False, changes=[(fh + 4, "smile")])
    b = EP.bulb("Bulb25", s=1.0)
    # the bulb held up beside his head inside the frame, a soft glow, HALTBAR above them (review 15.12.: a burnt-out
    # white blob cut at the left edge, the label missing)
    EP.hold_bulb(ed, b, "R", [(1, -60, 6), (max(3, fh - 8), -100, 12), (n, -104, 12)])
    EP.bulb_glow(b, 1, 1.2, light=20.0)
    fh = min(fh, n - 12)
    FX.say(None, "HALTBAR", fh, anchor=(pe[0] - 0.2, pe[1] - 0.35, 2.55), size=0.2, hold=n, tilt=-5, col="#18B060")
    lens = 27
    lk = (pe[0] - 0.45, pe[1])
    keys = [ck(1, c0, face(pe, SE), lens, yf=0.56, look=lk), ck(n, c1, face(pe, SE), lens, yf=0.56, look=lk)]
    clear(keys, pe)
    cam(x, keys)
    fill("S25fill", (FXX - 2.0, 2.6, 2.6), (pe[0], pe[1], 1.9), power=110)
    FX.aim_all()


def s26(x):  # billig gemacht. — the packing table: a worker packs a bulb, the BILLIG price tag drops in
    indoor(W.LOC_FACTORY, "factory")
    n = x.n
    pw = (FXX + 0.55, 1.75, GZ)
    c0, c1 = (FXX + 0.3, -1.85, 1.8), (FXX + 0.2, -1.6, 1.8)
    wo = EP.make_local("Fw26", 4, pw, toward(pw, c0, 0), face="smile")
    fb = x.fw("billig", d=0.12)
    EP.act(wo, 1, n, seed=86, look=False, changes=[(fb + 10, "laugh")])
    bx = EP.bulb_box("Box26", closed=False)
    bx.location = (FXX + 0.75, 0.75, W.PT_Z)
    b = EP.bulb("Bulb26", s=0.8)
    fset = min(n - 4, fb + 14)
    EP.hold_bulb(wo, b, "R", [(1, -60, 14), (fset - 6, -54, 20), (fset, -46, 22), (n, -40, 10)],
                 loc=(0.0, -0.1, -0.86))
    handed(b, fset)
    tg = EP.price_tag("Tag26")
    tx, ty = FXX - 0.25, 0.55
    box("Tag26_string2", (0.008, 0.008, 3.0), (-0.19, 0, 1.5), mat("#C8B898"), tg, bevel=0)
    key(tg, 1, loc=(tx, ty, 4.8))                                      # above the frame
    key(tg, fb, loc=(tx, ty, 4.8))
    key(tg, fb + 6, loc=(tx, ty, 2.2))
    key(tg, fb + 10, loc=(tx, ty, 2.34))
    key(tg, fb + 14, loc=(tx, ty, 2.27))
    key(tg, n, loc=(tx, ty, 2.29))
    key(tg, 1, rot=(0, 0, 0))
    key(tg, fb + 6, rot=(0, D(-8), 0))
    key(tg, fb + 12, rot=(0, D(5), 0))
    key(tg, n, rot=(0, 0, 0))
    wo.pose(fb + 8, neck=(-6, 0, 24))                                   # glances at the tag
    wo.pose(fb + 18, neck=(0, 0, 2))
    lens = 30
    keys = [ck(1, c0, face(pw, wo.s), lens, yf=0.6, look=(FXX + 0.1, 1.4)),
            ck(n, c1, face(pw, wo.s), lens, yf=0.6, look=(FXX + 0.1, 1.4))]
    clear(keys, pw)
    cam(x, keys)
    fill("S26fill", (FXX + 0.4, -0.4, 2.6), (pw[0], pw[1], 1.8), power=110)
    FX.aim_all()


def cta_pair(n, seed=90, swan_face="smile", edi_face="smile", c=None, edi_deg=10, gap=0.0):
    pe, ps = (-0.7 - gap, 4.9, GZ), (0.75 + gap, 5.05, GZ)
    c = c or (0.0, 1.4, 1.95)
    ed = EP.make_edison(pe, toward(pe, c, edi_deg), face=edi_face)
    sw = EP.make_swan(ps, toward(ps, c, -10), face=swan_face)
    return ed, sw, pe, ps


def s27(x):  # Folge, um schlauer zu werden, — Menlo Park, the lab behind: Edison points at us
    menlo()
    n = x.n
    c0, c1 = (0.15, 1.3, 1.95), (0.05, 1.65, 1.95)
    ed, sw, pe, ps = cta_pair(n, c=c0, edi_deg=0, gap=0.3)
    head_dx = 0.0                                                       # Edison fully in frame (they stand apart)
    ff = max(3, x.fw("Folge", d=0.1))
    EP.act(ed, 1, n, seed=90, look=False, changes=[(ff + 4, "laugh")])
    EP.act(sw, 1, n, seed=91, look=False, changes=[(ff + 8, "proud")])
    # at us, a little diagonal across his body (review 15.12.: the arm went out to the side, cut at the frame edge;
    # straight into the lens the finger is seen end-on and can read like a raised finger): the finger in profile
    fp27 = max(10, ff + 2)
    EP.point_at(ed, fp27, side="L", up=2, out=9, hold_to=n, finger_=False)   # the raise over 7 frames
    EP.show_finger(ed, fp27 - 1, "L")                                  # the finger only once the arm is up
    sw.pose(1, armL=(-6, 0, 4), armR=(-6, 0, -4))
    lens = 22
    head = mid(face(pe, SE), face(ps, SS))
    head = (head[0] + head_dx, head[1], head[2])
    keys = [ck(1, c0, head, lens, yf=0.6), ck(n, c1, head, lens, yf=0.6)]
    clear(keys, head, keep=("ed_gatepost-1", "ed_gatepost1"))
    cam(x, keys)
    fill("S27fill", (0.0, 2.4, 2.6), (0.0, 5.0, 1.9), power=170)
    FX.aim_all()


def s28(x):  # und schreib in die Kommentare, — Swan writes in a notepad, Edison peeks
    menlo()
    n = x.n
    c0, c1 = (1.05, 2.45, 1.95), (0.9, 2.7, 1.95)
    ed, sw, pe, ps = cta_pair(n, c=c0, swan_face="determined", edi_face="curious")
    EP.act(sw, 1, n, seed=92, look=False, changes=[(x.f(0.6), "smile")])
    EP.act(ed, 1, n, seed=93, look=False, changes=[(x.f(0.5), "smile")])
    pad = EP.notepad("Pad28")
    hold(sw, pad, "L", loc=(0.0, -0.12, -0.84), rot=(D(74), 0, D(-10)))
    write(sw, 1, x.f(0.62), "Pencil28")                                # a pencil and a real writing motion
    sw.pose(x.f(0.62) + 4, armR=(-50, 0, 22))                           # pauses, pencil up
    sw.pose(1, neck=(14, 0, 0))
    sw.pose(x.f(0.65), neck=(2, 0, 0))                                  # looks up at us
    ed.pose(4, neck=(10, 0, -34))                                       # peeks at the pad
    ed.pose(x.f(0.6), neck=(2, 0, -6))
    key(ed.hips, 4, rot=(0, D(-6), 0))
    lens = 26
    keys = [ck(1, c0, face(ps, SS), lens, yf=0.68), ck(n, c1, face(ps, SS), lens, yf=0.68)]
    clear(keys, ps, keep=("ed_gatepost-1", "ed_gatepost1"))
    cam(x, keys)
    fill("S28fill", (0.9, 3.2, 2.6), (ps[0], ps[1], 1.9), power=170)
    FX.aim_all()


def s29(x):  # ob du Joseph Swan schon kanntest. — Swan shrugs, "?"; Edison presents him
    menlo()
    n = x.n
    c0, c1 = (0.1, 0.75, 1.95), (0.08, 1.1, 1.95)
    ed, sw, pe, ps = cta_pair(n, c=c0, swan_face="curious", edi_face="smile", gap=0.15)
    fj = max(3, x.fw("Joseph", d=0.05))
    fk = x.fw("kanntest", d=0.55)
    EP.act(ed, 1, n, seed=94, look=False, changes=[(fj + 6, "laugh")])
    EP.act(sw, 1, n, seed=95, look=False, changes=[(fk - 4, "curious"), (fk + 14, "smile")])
    # the presenting hand stays in front of Swan, never in his beard (review 15.12.): a lower, shorter gesture
    ed.pose(max(1, fj - 4), armL=(-20, 0, 5))
    ed.pose(fj + 2, armL=(-42, 0, 22))                                  # this is Joseph Swan!
    ed.pose(fj + 12, armL=(-44, 0, 22))
    ed.pose(fj + 2, neck=(0, 0, 18))
    ed.pose(fj + 18, neck=(0, 0, 2))
    # a clear two-arm shrug: both arms out to the sides with open hands, shoulders up, head tilted
    fs = max(4, fk - 6)
    ed.pose(max(fj + 14, fs - 6), armL=(-10, 0, 4))                     # his hand down before the shrug
    sw.pose(max(1, fs - 5), armL=(-8, 0, 5), armR=(-8, 0, -5), neck=(0, 0, 0))
    sw.pose(fs, armL=(-40, 0, 62), armR=(-40, 0, -62), neck=(0, 14, 0))
    key(sw.hips, max(1, fs - 5), loc=(0, 0, 0.72 * SS))
    key(sw.hips, fs, loc=(0, 0, 0.75 * SS))
    sw.pose(fs + 14, armL=(-38, 0, 60), armR=(-38, 0, -60), neck=(0, 12, 0))
    key(sw.hips, fs + 14, loc=(0, 0, 0.74 * SS))
    sw.pose(min(n, fs + 24), armL=(-34, 0, 56), armR=(-34, 0, -56), neck=(0, 8, 0))
    FX.say(None, "?", fk, anchor=(ps[0] + 0.05, ps[1] - 0.05, 3.2), size=0.5, hold=n, tilt=-8, col="#FF2E88")
    lens = 22
    head = mid(face(pe, SE), face(ps, SS))
    keys = [ck(1, c0, head, lens, yf=0.58), ck(n, c1, head, lens, yf=0.58)]
    clear(keys, head, keep=("ed_gatepost-1", "ed_gatepost1"))
    cam(x, keys)
    fill("S29fill", (0.0, 2.4, 2.6), (0.0, 5.0, 1.9), power=170)
    FX.aim_all()


def _held(fn):
    def w(x):
        res = fn(x)
        hold_start()
        bpy.context.scene.frame_set(1)
        return res
    return w


SHOTS = [f if i == 0 else _held(f) for i, f in enumerate(K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19,
                   s20, s21, s22, s23, s24, s25, s26, s27, s28, s29], no_stop_cut=True))]   # s01 = the globe (untouched)
