"""06-oetzi: "Ötzi wurde ermordet" (the Iceman, found 1991 on the Tisenjoch between Austria and Italy; the arrowhead
in his shoulder found on an X-ray in 2001). World: tools/blender/lib/oetzi_alps.py, characters:
tools/blender/lib/oetzi_people.py, textures: tools/textures/make_textures_oetzi.py.

Shot list (placeholder timing 3.6 words/s, timing.json 43.2 s; re-run cue_timing.py on the real voice):
 1  Du wusstest bestimmt nicht, dass    flashback (golden, vignette): fly-in over the pass onto Ötzi, ALIVE, walking
                                        down the valley with his copper axe, bow and quiver
 2  Ötzi ermordet wurde.                Ötzi stops, alert, glances back: a dark archer stands far away on the rock
                                        ridge; Ötzi turns scared
 3  Neunzehnhunderteinundneunzig        1991, bright day: Helmut and Erika hike down the trail towards us, "1991"
    wandert
 4  ein Ehepaar durch die Alpen,        wide at the glacier front (seracs, ice wall): they stop, Helmut points at
                                        the ice
 5  die hohen Berge                     rising camera at the pass: the couple, the snowy horns behind; Helmut
                                        points out the peaks
 6  zwischen Österreich und Italien.    the signpost (ÖSTERREICH / ITALIEN boards) and the plain border stone:
                                        Helmut shows Austria, Erika pats the stone (no flags, no symbols)
 7  Plötzlich sehen sie einen Körper,   by the rocky gully: Erika spots something, points, both shocked
 8  der aus dem Eis ragt.               low in the gully: a brown fur shoulder and a grass-stuffed shoe stick out
                                        of the ice (never a body or face); the couple behind, shocked
 9  Sie denken an einen verunglückten   a thought bubble over them (a mountaineer slipping), worried
    Bergsteiger.
10  Auch die Polizei glaubt das.        the red police helicopter (plain POLIZEI, no emblem) lands behind an
                                        officer, who writes and nods
11  Aber dann wird es seltsam.          the officer lifts a copper axe found by the ice: puzzled; the pilot leans in
12  Der Mann trägt Kleidung             flashback: Ötzi shows his coat of fur strips and his grass cape
13  aus Fell und Gras,                  the lab 1991: the finds laid out on the table, a researcher points at the
                                        fur coat with her magnifier
14  dazu ein Beil aus Kupfer.           the bearded researcher lifts the copper axe, the blade glints
15  Forscher untersuchen ihn.           both examine the finds: magnifier, he swings the lamp over
16  Er ist über fünftausend Jahre alt.  the counter races up to "5000" over the researcher: shock, "Jahre!"
17  Man nennt ihn Ötzi,                 in the Ötztal: Helmut holds up the newspaper "ÖTZI", Erika beams
18  nach dem Ötztal, dem Tal,           Ötzi (our host) presents the big carved sign ÖTZTAL
19  in dessen Nähe er lag.              today at the find spot: Erika lays flowers on the small memorial cairn
20  Lange glauben alle, er sei im       flashback snowstorm (bright): Ötzi trudges through the snow towards us
    Schnee
21  erfroren.                           close: Ötzi shivers in the storm
22  Doch zehn Jahre später machen       the X-ray room 2001, "2001": a doctor pulls the X-ray tube into place
    Ärzte
23  ein Röntgenbild,                    a doctor presses the exposure button: a soft 3-frame glow
24  also ein Foto ins Innere des        the lightbox lights up: blocky bones; the doctor explains
    Körpers.
25  In seiner Schulter steckt eine      push-in on the film: a red ring pops around the small stone arrowhead in the
                                        shoulder, the doctor points
26  Pfeilspitze. Jemand hat ihn         flashback: Ötzi walks on, unaware; far behind him the archer draws his bow
27  von hinten erschossen.              the arrow flies in from behind (hidden at his back), Ötzi jolts, stumbles,
                                        drops his axe: CUT on the stumble (no blood, no fall, no death)
28  Wer es war, weiß bis heute          warm fog: the archer walks away into the fog, a big "?"
    niemand.
29  Folge uns, um schlauer zu werden,   today, by the mountain hut: Ötzi looks at us, points at the viewer, beckons
30  und schreib in die Kommentare,      the couple ponder (arms crossed), puzzled
31  wer es deiner Meinung nach war.     everybody in a U: Ötzi in front shrugs, "?"
Mystery, never gory: no corpse, no mummy, no blood; the archer is a far, faceless silhouette. No flags, no logos.
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import oetzi_people as OP
from lib import oetzi_alps as W
from lib.core import key, smooth, empty, mat, sphere, key_visible
from lib.rig import hold
from lib.tex import decal

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {1: 0.9, 2: 0.7, 8: 0.6, 9: 0.6, 10: 0.85, 16: 0.6, 23: 0.45, 25: 0.8, 27: 0.4, 28: 0.6, 31: 0.6}
# the flashback vignette sits in front of the lens: a BLENDED transparent decal (the rays pass through it); listed
# here in case a Blender version reads it as opaque
VIG = ["LENS:cam_overlay", "BIG:cam_overlay", "BLOCKED:cam_overlay"]
CHECK_OK = {1: VIG + ["NO_FACE"],          # fly-in: Ötzi is small for the first half
            2: VIG, 12: VIG, 20: VIG, 21: VIG, 26: VIG, 27: VIG,
            28: VIG + ["NO_FACE", "BACK"]}   # the faceless archer walks away into the fog (wanted)
LR = C.look_rot
GZ = W.GZ
HELI = "oz_heli"
HELI_ROT = D(-117)                  # the heli shows its left side (POLIZEI) to cameras in the south-west
HELI_PARK = (W.HELIPAD[0] + 1.5, W.HELIPAD[1] + 2.6, 0.0)


def POST_ENGINE(sc, quality):
    """Render settings of this video (same as 04-blitz / 02-emu, which rendered fine on the PC)."""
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
    ("Du wusstest", 0.0),                      # 1  fly-in onto Ötzi (flashback)
    ("Ötzi ermordet", 0.2),                    # 2  the archer on the ridge
    ("Neunzehnhunderteinundneunzig", 0.45),    # 3  1991, the couple hikes
    ("Ehepaar", 0.2),                          # 4  glacier front
    ("die hohen", 0.35),                       # 5  rising camera, peaks
    ("Österreich", 0.45),                      # 6  signpost and border stone
    ("sehen sie", 0.2),                        # 7  Erika spots it
    ("der aus", 0.3),                          # 8  fur shoulder and shoe in the ice
    ("denken", 0.25),                          # 9  thought bubble
    ("Auch die", -0.3),                        # 10 police helicopter
    ("Aber dann", -0.25),                      # 11 the copper axe
    ("Der Mann", -0.2),                        # 12 flashback: his clothes
    ("aus Fell", 0.03),                        # 13 lab: fur and grass
    ("ein Beil", 0.11),                        # 14 the axe in the lab
    ("Forscher", 0.3),                         # 15 researchers examine
    ("Er ist", 0.3),                           # 16 counter 5000
    ("Man nennt", 0.25),                       # 17 the newspaper
    ("Ötztal", 0.1),                           # 18 the ÖTZTAL sign
    ("Nähe", 0.05),                            # 19 flowers on the memorial
    ("Lange", 0.55),                           # 20 snowstorm (flashback)
    ("erfroren", 0.04),                        # 21 shivering
    ("zehn", 0.5),                             # 22 X-ray room 2001
    ("ein Röntgenbild", 0.3),                  # 23 the exposure
    ("ins Innere", 0.15),                      # 24 the lightbox
    ("In seiner", 0.26),                       # 25 the arrowhead
    ("Pfeilspitze", 0.17),                     # 26 the archer draws (flashback)
    ("ihn von", 0.19),                         # 27 the arrow, the stumble
    ("Wer es", 0.4),                           # 28 into the fog
    ("Folge uns", 0.3),                        # 29 Ötzi at the hut
    ("und schreib", 0.3),                      # 30 the couple ponders
    ("wer es deiner", 0.2),                    # 31 the group, "?"
]


# ------------------------------------------------------------------------------ helpers
def outdoor(m="day", modern=True, heli=False, memorial=False):
    """The pass. modern=False: the Copper Age (flashback: everything modern hidden). heli / memorial: the
    helicopter (only once the police came) and the memorial cairn (only today)."""
    W.mood(m)
    K.only(W.LOC_ALPS)
    if not modern:
        W.past()
        return
    if not heli:
        K.hide(HELI)
    if not memorial:
        K.hide("oz_memorial")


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
    """World point of the face centre of a character standing at loc (loc z = GZ)."""
    return (loc[0], loc[1], loc[2] + 1.73 * s)


def mid(*ps):
    return tuple(sum(c) / len(ps) for c in zip(*ps))


def along(p0, p1, f0, f1, f):
    """Position on a straight walk p0 -> p1 (frames f0..f1) at frame f."""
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
    """A camera key whose target keeps the face at yf."""
    return (fr, c, aimt(c, head, lens, yf, look), lens)


def clear(keys, target, keep=(), margin=0.6):
    """Hides the single rocks / trees / props standing near the line camera -> subject (all camera keys), except
    the ones in keep (the set the shot is about)."""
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


def vignette(c):
    """The flashback look: warm brown edges (oz_vignette.png) stuck in front of the lens. The lens must stay
    constant in the shot (cam_overlay sizes it once). BLENDED: transparent for the shot check."""
    d = K.cam_overlay(c, "oz_vignette.png")
    for sl in d.material_slots:
        m = sl.material
        if m is None:
            continue
        if hasattr(m, "surface_render_method"):
            try:
                m.surface_render_method = "BLENDED"
            except Exception:
                pass
        if hasattr(m, "blend_method"):
            try:
                m.blend_method = "BLEND"
            except Exception:
                pass
    if hasattr(d, "visible_shadow"):
        d.visible_shadow = False
    return d


def show(obs, f, on=True):
    """Keys the visibility of objects (and their children) from frame f."""
    for ob in obs:
        key_visible(ob, 0, not on)
        key_visible(ob, max(1, f), on)


def bubble(name, loc, f, frm, size=(1.6, 1.2)):
    """A thought bubble (oz_thought.png) that pops in at f above loc, facing the camera, with two small dots
    rising from frm (between the heads)."""
    root = empty(name, loc)
    FX.FACING.append(root)
    piv = empty(f"{name}_piv", (0, 0, 0), root)
    img = decal(f"{name}_img", "oz_thought.png", size, (0, 0, 0), piv, unlit=True, unlit_strength=0.85)
    for o in (root, piv, img):
        key_visible(o, 0, False)
        key_visible(o, f, True)
    key(piv, f, scale=(0.05, 0.05, 0.05))
    key(piv, f + 4, scale=(1.12, 1.12, 1.12))
    key(piv, f + 8, scale=(1.0, 1.0, 1.0))
    key(piv, f + 30, scale=(1.03, 1.03, 1.03))
    m = mat("#F4F2EC", rough=0.5, emit="#F4F2EC", emit_strength=0.5, name="oz_dot")
    for k, (tt, r) in enumerate(((0.3, 0.05), (0.62, 0.08))):
        p = tuple(a + (b - a) * tt for a, b in zip(frm, (loc[0], loc[1], loc[2] - size[1] * 0.45)))
        s = sphere(f"{name}_dot{k}", r, p, m, segs=10)
        key_visible(s, 0, False)
        key_visible(s, f - 6 + 3 * k, True)
    return root


def arrow_rot(d):
    """Euler rotation that points a W.arrow (tip +Y local) along direction d."""
    h = math.hypot(d[0], d[1])
    return (math.atan2(d[2], h), 0.0, math.atan2(-d[0], d[1]))


def trudge(ch, f0, f1, step=12, seed=3):
    """After ch.walk(): arms hugging the chest against the cold, head down (re-keys the walk's arm keys)."""
    f, k = f0, 0
    while f <= f1:
        j = 1 if k % 2 else -1
        ch.pose(f, armL=(-58 + 4 * j, 0, -40), armR=(-58 - 4 * j, 0, 40), neck=(12, 0, 3 * j))
        k += 1
        f += step


# ============================================================================== shots
def s01(x):  # Du wusstest bestimmt nicht, dass — flashback fly-in onto Ötzi walking down the pass
    outdoor("past", modern=False)
    n = x.n
    p0, p1 = (0.3, 14.8, GZ), (0.1, 12.5, GZ)
    oe = OP.make_oetzi(p0, 0.0, face="neutral")
    oe.walk(1, n, p0, p1, step_frames=10)
    OP.act(oe, 1, n, seed=2, look=False, idle=False, changes=[(x.f(0.62), "determined")])
    lens = 24
    fm = x.f(0.55)
    keys = [ck(1, (1.4, -4.5, 6.4), face(along(p0, p1, 1, n, 1), oe.s), lens),
            ck(fm, (0.8, 4.4, 3.0), face(along(p0, p1, 1, n, fm), oe.s), lens),
            ck(n, (0.45, 8.7, 1.98), face(p1, oe.s), lens)]
    clear(keys, p1)
    c, t = cam(x, keys, hh=0.0)
    vignette(c)
    fill("S1fill", (0.9, 9.4, 2.6), (0.2, 12.6, 1.8), power=200)
    FX.aim_all()


def s02(x):  # Ötzi ermordet wurde. — Ötzi stops, glances back at the archer on the ridge, turns scared
    outdoor("past", modern=False)
    n = x.n
    p = (0.2, 12.2, GZ)
    c0, c1 = (-3.0, 7.9, 1.86), (-2.75, 8.3, 1.88)
    oe = OP.make_oetzi(p, toward(p, c0, 18), face="alert")
    fg = x.f(0.2)
    fs = x.f(0.48)
    OP.act(oe, 1, n, seed=3, look=False, changes=[(fs, "scared")])
    oe.pose(fg - 4, neck=(0, 0, 0))
    oe.pose(fg + 3, neck=(-6, 0, -38))                     # a glance over his right shoulder, up to the ridge
    oe.pose(fs - 2, neck=(-4, 0, -34))
    oe.pose(fs + 5, neck=(4, 0, 4))                          # back to us: scared
    oe.pose(n, neck=(3, 0, -4))
    oe.pose(fs + 2, armL=(-40, 0, 18))                       # a small defensive step of the free hand
    oe.pose(n, armL=(-44, 0, 20))
    sh = OP.make_shadow(W.ARCHER_SPOT, toward(W.ARCHER_SPOT, p))
    OP.act(sh, 1, n, seed=4, look=False)
    sh.pose(x.f(0.4), neck=(6, 0, 0))
    lens = 26
    keys = [ck(1, c0, face(p, oe.s), lens), ck(n, c1, face(p, oe.s), lens)]
    clear(keys, p)
    clear(keys, W.ARCHER_SPOT)
    c, t = cam(x, keys)
    vignette(c)
    fill("S2fill", (-1.6, 8.6, 2.6), (0.2, 12.2, 1.8), power=200)
    FX.aim_all()


def s03(x):  # Neunzehnhunderteinundneunzig wandert — 1991: the couple hikes down the trail towards us
    outdoor("day")
    n = x.n
    hp0, hp1 = (-0.55, 19.4, GZ), (-0.6, 17.0, GZ)
    ep0, ep1 = (0.62, 19.1, GZ), (0.57, 16.7, GZ)
    he = OP.make_helmut(hp0, 0.0, face="talk", iceaxe=True)
    er = OP.make_erika(ep0, 0.0, face="smile")
    he.walk(1, n, hp0, hp1, step_frames=9)
    er.walk(1, n, ep0, ep1, step_frames=8)
    OP.act(he, 1, n, seed=5, look=False, idle=False, changes=[(x.f(0.3), "smile"), (x.f(0.6), "talk")])
    OP.act(er, 1, n, seed=6, look=False, idle=False, changes=[(x.f(0.5), "laugh")])
    er.pose(x.f(0.45), neck=(0, 0, -14))                     # looks at him
    er.pose(n, neck=(0, 0, -6))
    FX.say(None, "1991", 3, anchor=(0.0, 19.2, 2.95), size=0.55, hold=34, tilt=-6, col="#1F9AE8")
    lens = 28
    keys = [ck(1, (0.12, 12.7, 1.8), mid(face(hp0, he.s), face(ep0, er.s)), lens),
            ck(n, (0.08, 12.1, 1.82), mid(face(hp1, he.s), face(ep1, er.s)), lens)]
    clear(keys, (0.0, 18.0))
    cam(x, keys)
    fill("S3fill", (0.8, 13.4, 2.6), (0.0, 17.8, 1.8), power=180)
    FX.aim_all()


def s04(x):  # ein Ehepaar durch die Alpen, — at the glacier front: they stop, Helmut points at the ice
    outdoor("day")
    n = x.n
    fstop = x.f(0.45)
    hp0, hp1 = (30.3, -2.4, GZ), (30.2, -4.6, GZ)
    ep0, ep1 = (29.0, -2.1, GZ), (28.9, -4.3, GZ)
    c0, c1 = (25.5, -12.6, 2.0), (25.9, -11.9, 2.05)
    he = OP.make_helmut(hp0, 0.0, face="smile", iceaxe=True)
    er = OP.make_erika(ep0, 0.0, face="smile")
    he.walk(1, fstop, hp0, hp1, step_frames=9)
    er.walk(1, fstop, ep0, ep1, step_frames=8)
    K.turn(he, fstop, fstop + 8, LR(hp0[:2], hp1[:2]), toward(hp1, c1, 22), loc=hp1)
    K.turn(er, fstop, fstop + 8, LR(ep0[:2], ep1[:2]), toward(ep1, c1, -10), loc=ep1)
    OP.act(he, fstop, n, seed=7, look=False, changes=[(fstop + 6, "excited")])
    OP.act(er, fstop, n, seed=8, look=False, changes=[(fstop + 10, "curious")])
    fp = fstop + 6
    he.pose(fp - 5, armL=(-20, 0, 10))
    he.pose(fp, armL=(-96, 0, 78), neck=(0, 0, 18))          # points out east at the ice wall
    he.pose(n, armL=(-98, 0, 80), neck=(0, 0, 14))
    er.pose(fp + 4, neck=(0, 0, 22))                          # looks where he points
    er.pose(n, neck=(-4, 0, 18))
    lens = 30
    keys = [ck(1, c0, mid(face(hp0, he.s), face(ep0, er.s)), lens),
            ck(fstop, mid(c0, c1), mid(face(hp1, he.s), face(ep1, er.s)), lens),
            ck(n, c1, mid(face(hp1, he.s), face(ep1, er.s)), lens)]
    clear(keys, (29.6, -4.0))
    cam(x, keys)
    fill("S4fill", (26.6, -9.6, 2.8), (29.6, -4.4, 1.8), power=200)
    FX.aim_all()


def s05(x):  # die hohen Berge — rising camera: the couple at the pass, the snowy horns behind them
    outdoor("day")
    n = x.n
    hp, ep = (-5.6, -2.0, GZ), (-4.4, -2.3, GZ)
    c0, c1 = (-6.3, -7.6, 1.3), (-6.6, -8.4, 3.0)
    he = OP.make_helmut(hp, toward(hp, c0, -16), face="talk")
    er = OP.make_erika(ep, toward(ep, c0, 14), face="smile")
    OP.act(he, 1, n, seed=9, look=False, changes=[(x.f(0.55), "smile")])
    OP.act(er, 1, n, seed=10, look=False, changes=[(x.f(0.4), "excited")])
    fp = x.f(0.3)
    he.pose(fp - 6, armR=(-20, 0, -8))
    he.pose(fp, armR=(-112, 0, -72), neck=(-10, 0, -16))     # points up at the horn, his arm out to the side
    he.pose(n, armR=(-114, 0, -74), neck=(-12, 0, -12))
    er.pose(fp + 3, neck=(-12, 0, -20))
    er.pose(n, neck=(-8, 0, -8))
    lens = 22
    fc = mid(face(hp, he.s), face(ep, er.s))
    keys = [ck(1, c0, fc, lens), ck(n, c1, fc, lens)]
    clear(keys, (-5.0, -2.2))
    cam(x, keys, hh=0.015)
    fill("S5fill", (-5.4, -6.2, 2.8), (-5.0, -2.2, 1.8), power=200)
    FX.aim_all()


def s06(x):  # zwischen Österreich und Italien. — the signpost and the border stone (no flags, no symbols)
    outdoor("day")
    n = x.n
    hp, ep = (0.3, -0.05, GZ), (1.3, 0.75, GZ)                # Helmut in front, Erika by the stone
    c0, c1 = (-0.2, -6.1, 1.72), (-0.15, -5.8, 1.74)
    he = OP.make_helmut(hp, toward(hp, c0, -8), face="talk")
    er = OP.make_erika(ep, toward(ep, c0, 12), face="smile")
    fa = x.f(0.12)
    fi = max(x.fw("Italien", d=0.4), fa + 10)
    OP.act(he, 1, n, seed=11, look=False, changes=[(fi + 4, "smile")])
    OP.act(er, 1, n, seed=12, look=False, changes=[(fi + 2, "laugh")])
    OP.present(he, fa, side="R", hold_to=fi - 2)              # Austria: the boards on his right
    he.pose(fa, neck=(0, 0, -16))
    he.pose(fi, armR=(-14, 0, -6), neck=(0, 0, 4))
    er.pose(fi - 8, armL=(20, 0, -10))
    er.pose(fi, armL=(70, 0, -33), neck=(6, 0, 14))           # pats the stone behind her on the left: Italy
    er.pose(fi + 5, armL=(66, 0, -31))
    er.pose(fi + 10, armL=(70, 0, -33))
    er.pose(n, armL=(68, 0, -32))
    K.nod(he, fi + 6, n=1, amp=8)
    lens = 22
    look = (-0.2, 1.5)
    keys = [ck(1, c0, face(hp, he.s), lens, look=look), ck(n, c1, face(hp, he.s), lens, look=look)]
    clear(keys, hp, keep=("oz_signpost", "oz_bstone"))
    cam(x, keys)
    fill("S6fill", (0.6, -4.4, 2.6), (0.8, 0.8, 1.8), power=220)
    FX.aim_all()


def s07(x):  # Plötzlich sehen sie einen Körper, — by the gully: Erika spots something, points, both shocked
    outdoor("day")
    n = x.n
    ep0, ep1 = (-9.3, -4.2, GZ), (-9.7, -4.9, GZ)
    hp0, hp1 = (-7.7, -3.9, GZ), (-8.0, -4.55, GZ)
    c0, c1 = (-8.7, -10.6, 1.6), (-8.9, -10.1, 1.62)
    fw_ = x.f(0.35)
    er = OP.make_erika(ep0, 0.0, face="smile")
    he = OP.make_helmut(hp0, 0.0, face="neutral", iceaxe=True)
    er.walk(1, fw_, ep0, ep1, step_frames=8)
    he.walk(1, fw_ + 2, hp0, hp1, step_frames=9)
    fk = max(x.fw("Körper", d=0.5), fw_ + 4)
    rz_e = toward(ep1, W.FIND, 22)                            # between the find and the camera
    K.turn(er, fw_, fw_ + 6, LR(ep0[:2], ep1[:2]), rz_e, loc=ep1)
    K.turn(he, fw_ + 2, fw_ + 9, LR(hp0[:2], hp1[:2]), toward(hp1, c1, -24), loc=hp1)
    OP.act(er, fw_, n, seed=13, look=False, changes=[(fk - 6, "curious"), (fk, "shock")])
    OP.act(he, fw_ + 2, n, seed=14, look=False, changes=[(fk + 4, "shock")])
    K.point(er, fk + 2, side="R", up=-14, hold_to=n)          # points down at the ice
    er.pose(fk + 2, neck=(8, 0, 6))
    he.pose(fk + 5, neck=(6, 0, -24))                         # looks where she points
    he.pose(n, neck=(8, 0, -26))
    lens = 28
    fc0 = mid(face(ep0, er.s), face(hp0, he.s))
    fc1 = mid(face(ep1, er.s), face(hp1, he.s))
    keys = [ck(1, c0, fc0, lens), ck(n, c1, fc1, lens)]
    clear(keys, (-8.9, -4.7))
    cam(x, keys)
    fill("S7fill", (-8.0, -8.8, 2.6), (-8.9, -4.7, 1.8), power=220)
    FX.aim_all()


def s08(x):  # der aus dem Eis ragt. — low in the gully: the fur shoulder and the shoe in the ice, the couple behind
    outdoor("day")
    n = x.n
    hp, ep = (-14.85, -6.55, GZ), (-13.35, -6.7, GZ)
    c0, c1 = (-14.0, -12.35, 0.55), (-14.02, -12.0, 0.6)
    he = OP.make_helmut(hp, toward(hp, c0, 14), face="shock")
    er = OP.make_erika(ep, toward(ep, c0, -14), face="shock")
    OP.act(he, 1, n, seed=15, look=False, changes=[(x.f(0.5), "scared")])
    OP.act(er, 1, n, seed=16, look=False, changes=[(x.f(0.42), "worried")])
    he.pose(2, neck=(16, 0, 4))                               # looking down at the ice
    he.pose(n, neck=(14, 0, -4))
    er.pose(2, neck=(18, 0, -4), armL=(-50, 0, -30), armR=(-50, 0, 30))   # hands together at the chest
    er.pose(x.f(0.5), neck=(14, 0, 6), armL=(-56, 0, -34), armR=(-56, 0, 34))
    er.pose(n, neck=(14, 0, 2), armL=(-54, 0, -32), armR=(-54, 0, 32))
    hp2 = (hp[0], hp[1] + 0.22, GZ)                           # Helmut takes half a step back
    key(he.root, 6, loc=hp)
    key(he.root, 16, loc=hp2)
    smooth(he.root)
    he.pose(8, legR=(18, 0, 0))
    he.pose(15, legR=(0, 0, 0))
    lens = 30
    keys = [ck(1, c0, mid(face(hp, he.s), face(ep, er.s)), lens),
            ck(n, c1, mid(face(hp2, he.s), face(ep, er.s)), lens)]
    clear(keys, (-14.1, -6.6))
    cam(x, keys, hh=0.012)
    fill("S8fill", (-13.4, -11.0, 1.6), (-14.1, -6.6, 1.7), power=260)
    FX.aim_all()


def s09(x):  # Sie denken an einen verunglückten Bergsteiger. — a thought bubble over the worried couple
    outdoor("day")
    n = x.n
    hp, ep = (-14.8, -6.5, GZ), (-13.4, -6.65, GZ)
    c0, c1 = (-12.9, -11.0, 1.7), (-13.0, -10.6, 1.72)
    he = OP.make_helmut(hp, toward(hp, c0, 10), face="worried")
    er = OP.make_erika(ep, toward(ep, c0, -16), face="worried")
    fb = x.f(0.25)
    OP.act(he, 1, n, seed=17, look=False, changes=[(fb - 6, "talk"), (fb + 10, "worried")])
    OP.act(er, 1, n, seed=18, look=False, changes=[(fb + 14, "scared")])
    K.talk(he, fb - 6, fb + 8, faces=("talk", "worried"), every=6)
    OP.ponder(he, fb + 12, tilt=8, hold_to=n)
    er.pose(fb, neck=(-8, 0, -14))                            # looks at him, then down at the ice
    er.pose(fb + 16, neck=(12, 0, -4))
    K.nod(er, fb + 20, n=1, amp=8)
    bubble("S9bubble", (-14.05, -6.6, 3.05), fb, (-14.1, -6.6, 2.3))
    lens = 24
    fc = mid(face(hp, he.s), face(ep, er.s))
    keys = [ck(1, c0, fc, lens, yf=0.6), ck(n, c1, fc, lens, yf=0.6)]
    clear(keys, (-14.1, -6.6))
    cam(x, keys)
    fill("S9fill", (-12.6, -9.6, 2.4), (-14.1, -6.6, 1.8), power=240)
    FX.aim_all()


def s10(x):  # Auch die Polizei glaubt das. — the red helicopter lands behind an officer who writes and nods
    outdoor("day", heli=True)
    n = x.n
    p = (12.9, -19.9, GZ)
    c0, c1 = (12.0, -23.5, 1.75), (12.25, -23.0, 1.78)
    po = OP.make_police("Pol", 0, p, toward(p, c0, 16), face="talk")
    fl = x.f(0.62)
    W.heli_fly(1, fl, (HELI_PARK[0] + 1.6, HELI_PARK[1] + 1.4, 9.5), HELI_PARK, HELI_ROT, tilt=5.0, seed=2)
    W.rotor(1, n)
    fg = x.fw("glaubt", d=0.72)
    OP.act(po, 1, n, seed=19, look=False, changes=[(fg - 10, "neutral"), (fg + 2, "talk")])
    pad = OP.notepad("Pol_pad")
    hold(po, pad, "L", loc=(0.0, -0.06, -0.82), rot=(D(62), 0, 0))
    po.pose(1, armL=(-62, 0, -22), armR=(-52, 0, 22))
    for k, f in enumerate(range(4, fg - 6, 5)):               # writes on the pad
        po.pose(f, armR=(-54 - 4 * (k % 2), 0, 20 + 5 * (k % 2)), armL=(-62, 0, -22), neck=(16, 0, 0))
    po.pose(fg - 6, armR=(-30, 0, 8), neck=(4, 0, 6))
    K.nod(po, fg, n=2, amp=10)
    po.pose(n, armL=(-60, 0, -20), armR=(-28, 0, 8))
    lens = 26
    look = (14.9, -17.4)
    keys = [ck(1, c0, face(p, po.s), lens, look=look), ck(n, c1, face(p, po.s), lens, look=look)]
    clear(keys, p)
    clear(keys, HELI_PARK)
    cam(x, keys)
    fill("S10fill", (11.4, -21.8, 2.6), (12.9, -19.9, 1.8), power=220)
    FX.aim_all()


def s11(x):  # Aber dann wird es seltsam. — the officer lifts a copper axe found by the ice: puzzled
    outdoor("day", heli=True)
    W.heli_park(HELI_PARK, HELI_ROT)
    W.rotor(1, x.n, speed=12.0)                               # the rotor winding down
    n = x.n
    p, pp = (-13.3, -7.0, GZ), (-14.75, -6.45, GZ)
    c0, c1 = (-13.6, -10.9, 1.55), (-13.5, -10.5, 1.6)
    po = OP.make_police("Pol", 0, p, toward(p, c0, -8), face="neutral")
    pi = OP.make_police("Pil", 1, pp, toward(pp, c0, 26), face="curious")
    ax = OP.copper_axe("Pol_axe")
    hold(po, ax, "R", loc=(0.0, -0.05, -0.8))
    fl0, fl1 = 3, x.f(0.35)
    OP.lift_to(po, ax, "R", fl0, fl1, ax0=-12.0, ax1=-50.0, keep_up=True)
    fs = x.fw("seltsam", d=0.78)
    OP.act(po, 1, n, seed=21, look=False, changes=[(fl1 + 2, "suspicious"), (fs - 4, "puzzled")])
    OP.act(pi, 1, n, seed=22, look=False, changes=[(fs, "puzzled")])
    po.pose(fl1, neck=(14, 0, -10))                           # looks at the axe in his hand
    key(ax, fl1 + 6, rot=(D(50), 0, D(28)))                  # turns it: the copper blade glints
    key(ax, fl1 + 16, rot=(D(50), 0, D(-12)))
    po.pose(fs - 2, neck=(4, 0, 2))                           # looks up at us: strange...
    po.pose(n, neck=(2, 8, 0))
    FX.sparkles((p[0] - 0.62, p[1] - 0.45, 1.5), fl1 + 8, n=8, spread=0.18, color="#FFD8A0", seed=3, dur=12,
                size=0.035)
    pi.pose(fl1, neck=(10, 0, -18))
    pi.pose(n, neck=(6, 0, -10))
    lens = 28
    fc = mid(face(p, po.s), face(p, po.s), face(pp, pi.s))
    keys = [ck(1, c0, fc, lens), ck(n, c1, fc, lens)]
    clear(keys, p)
    cam(x, keys)
    fill("S11fill", (-12.8, -9.6, 2.4), (-13.6, -6.8, 1.7), power=240)
    FX.aim_all()


def s12(x):  # Der Mann trägt Kleidung — flashback: Ötzi shows his fur coat and his grass cape
    outdoor("past", modern=False)
    n = x.n
    p = (-4.8, 20.2, GZ)
    c0, c1 = (-4.3, 16.8, 1.95), (-4.45, 17.3, 1.95)
    oe = OP.make_oetzi(p, toward(p, c0, -18), face="determined")
    OP.act(oe, 1, n, seed=23, look=False, changes=[(x.f(0.35), "smile")])
    fp = x.f(0.18)
    oe.pose(fp - 6, armL=(-16, 0, 6), neck=(0, 0, 0))
    oe.pose(fp, armL=(-64, 0, -12), neck=(14, 0, 6))         # his hand on the fur coat, looks down at it
    oe.pose(fp + 10, armL=(-60, 0, -8), neck=(12, 0, 10))
    OP.present(oe, fp + 18, side="L", hold_to=n)               # and shows us
    oe.pose(fp + 18, neck=(0, 0, -2))
    K.turn(oe, fp + 8, fp + 18, toward(p, c0, -18), toward(p, c0, -30), loc=p)   # the cape and the quiver
    oe.pose(n, armR=(-24, 0, -6))                              # lifts the axe a little
    lens = 28
    keys = [ck(1, c0, face(p, oe.s), lens), ck(n, c1, face(p, oe.s), lens)]
    clear(keys, p)
    c, t = cam(x, keys)
    vignette(c)
    fill("S12fill", (-3.8, 17.6, 2.6), (-4.8, 20.2, 1.8), power=200)
    FX.aim_all()


def lab_table():
    return W.TABLE[0], W.TABLE[1]


def s13(x):  # aus Fell und Gras, — the lab: a researcher points at the fur coat with her magnifier
    indoor(W.LOC_LAB, "lab")
    n = x.n
    tx, ty = lab_table()
    p, p2 = (tx - 0.35, ty + 1.05, GZ), (tx + 0.95, ty + 2.4, GZ)
    c0, c1 = (tx - 0.25, ty - 3.4, 1.9), (tx - 0.32, ty - 3.0, 1.9)
    rw = OP.make_researcher("R0", 0, p, toward(p, c0, 10), face="curious")
    rm = OP.make_researcher("R1", 1, p2, toward(p2, (tx, ty), 10), face="curious")
    mg = OP.magnifier("R0_mag")
    hold(rw, mg, "R", loc=(0.0, -0.05, -0.82))
    fg = x.fw("Gras", d=0.5)
    OP.act(rw, 1, n, seed=24, look=False, changes=[(fg, "talk"), (fg + 10, "excited")])
    OP.act(rm, 1, n, seed=25, look=False, changes=[(fg + 4, "smile")])
    OP.lift_to(rw, mg, "R", 2, 10, ax0=-30.0, ax1=-60.0, keep_up=True)   # the magnifier over the fur coat
    rw.pose(10, neck=(18, 0, -10))
    rw.pose(fg - 2, armR=(-60, 0, 6), neck=(18, 0, -4))
    rw.pose(fg + 4, armR=(-58, 0, -10), neck=(6, 0, 0))       # on to the grass cape, then up to us
    rw.pose(n, armR=(-56, 0, -12), neck=(2, 0, 4))
    rm.pose(4, neck=(16, 0, 0))
    rm.pose(n, neck=(10, 0, 8))
    lens = 28
    keys = [ck(1, c0, face(p, rw.s), lens), ck(n, c1, face(p, rw.s), lens)]
    cam(x, keys)
    fill("S13fill", (tx - 1.2, ty - 2.2, 2.4), (p[0], p[1], 1.6), power=160)
    FX.aim_all()


def s14(x):  # dazu ein Beil aus Kupfer. — the bearded researcher lifts the copper axe, the blade glints
    indoor(W.LOC_LAB, "lab")
    K.hide("oz_lab_axe")
    n = x.n
    tx, ty = lab_table()
    p, p2 = (tx + 0.25, ty + 1.0, GZ), (tx - 0.75, ty + 1.6, GZ)
    c0, c1 = (tx + 0.5, ty - 2.6, 1.85), (tx + 0.38, ty - 2.2, 1.86)
    rm = OP.make_researcher("R1", 1, p, toward(p, c0, -6), face="curious")
    rw = OP.make_researcher("R0", 0, p2, toward(p2, c0, 30), face="curious")   # turned towards him
    ax = OP.copper_axe("R1_axe")
    hold(rm, ax, "R", loc=(0.0, -0.05, -0.8))
    fl1 = x.f(0.32)
    OP.lift_to(rm, ax, "R", 2, fl1, ax0=-22.0, ax1=-52.0, keep_up=True)
    fk = x.fw("Kupfer", d=0.45)
    key(ax, fk - 6, rot=(D(52), 0, D(-14)))
    key(ax, fk + 2, rot=(D(52), 0, D(22)))                   # turns it: the copper catches the light
    key(ax, n, rot=(D(52), 0, D(12)))
    OP.act(rm, 1, n, seed=26, look=False, changes=[(fk - 2, "excited")])
    OP.act(rw, 1, n, seed=27, look=False, changes=[(fk + 2, "excited")])
    rm.pose(fl1, neck=(16, 0, -10))
    rm.pose(fk + 6, neck=(2, 0, 2))
    rw.pose(fl1 + 4, neck=(12, 0, 10))
    hx = p[0] - 0.6 * rm.s                                       # where the blade is (his right hand)
    FX.sparkles((hx, p[1] - 0.62, 1.5), fk, n=12, spread=0.16, color="#FFD8A0", seed=4, dur=14, size=0.035)
    lens = 28
    look = (tx - 0.1, ty + 1.3)
    keys = [ck(1, c0, face(p, rm.s), lens, look=look), ck(n, c1, face(p, rm.s), lens, look=look)]
    cam(x, keys)
    fill("S14fill", (tx + 1.2, ty - 1.8, 2.4), (p[0], p[1], 1.6), power=160)
    FX.aim_all()


def s15(x):  # Forscher untersuchen ihn. — both examine the finds: the magnifier, he swings the lamp over
    indoor(W.LOC_LAB, "lab")
    n = x.n
    tx, ty = lab_table()
    pw, pm = (tx - 0.45, ty + 1.05, GZ), (tx + 1.0, ty + 1.15, GZ)
    c0, c1 = (tx - 0.45, ty - 2.9, 1.95), (tx + 0.35, ty - 2.95, 1.95)
    rw = OP.make_researcher("R0", 0, pw, toward(pw, c0, 4), face="curious")
    rm = OP.make_researcher("R1", 1, pm, toward(pm, c0, -8), face="determined")
    mg = OP.magnifier("R0_mag")
    hold(rw, mg, "R", loc=(0.0, -0.05, -0.82))
    OP.lift_to(rw, mg, "R", 1, 6, ax0=-56.0, ax1=-60.0, keep_up=True)
    OP.act(rw, 1, n, seed=28, look=False, changes=[(x.f(0.6), "talk")])
    OP.act(rm, 1, n, seed=29, look=False, changes=[(x.f(0.5), "curious")])
    for k, f in enumerate(range(6, n, 10)):                    # slowly sweeps the magnifier over the coat
        rw.pose(f, armR=(-60, 0, 8 - 12 * (k % 2)), neck=(18, 0, -6 + 8 * (k % 2)))
    lamp = bpy.data.objects.get("oz_lab_lamp1")
    fl = x.f(0.25)
    rm.pose(fl - 6, armL=(-20, 0, 8))
    rm.pose(fl, armL=(-86, 0, 20), neck=(10, 0, 18))         # reaches out to the lamp arm on his left
    if lamp is not None:
        r0 = tuple(lamp.rotation_euler)
        key(lamp, fl, rot=r0)
        key(lamp, fl + 12, rot=(r0[0], r0[1], r0[2] - D(12)))
        smooth(lamp)
    rm.pose(fl + 12, armL=(-84, 0, 14))
    rm.pose(fl + 18, armL=(-20, 0, 6), neck=(14, 0, -6))
    rm.pose(n, neck=(12, 0, -10))
    lens = 26
    fc = mid(face(pw, rw.s), face(pm, rm.s))
    keys = [ck(1, c0, fc, lens), ck(n, c1, fc, lens)]
    cam(x, keys)
    fill("S15fill", (tx, ty - 2.0, 2.4), (tx + 0.3, ty + 1.1, 1.6), power=160)
    FX.aim_all()


def s16(x):  # Er ist über fünftausend Jahre alt. — the counter races to 5000 over the researcher: shock
    indoor(W.LOC_LAB, "lab")
    n = x.n
    tx, ty = lab_table()
    pw, pm = (tx + 0.0, ty + 1.05, GZ), (tx + 0.85, ty + 1.45, GZ)
    c0, c1 = (tx + 0.1, ty - 2.6, 1.9), (tx + 0.05, ty - 2.1, 1.9)
    rw = OP.make_researcher("R0", 0, pw, toward(pw, c0, 4), face="curious")
    rm = OP.make_researcher("R1", 1, pm, toward(pm, c0, -14), face="curious")
    fk = max(x.fw("fünftausend", d=0.25), 9)
    fj = max(x.fw("Jahre", d=0.5), fk + 10)
    OP.act(rw, 1, n, seed=30, look=False, changes=[(fk, "shock"), (fj + 8, "excited")])
    OP.act(rm, 1, n, seed=31, look=False, changes=[(fk + 3, "shock"), (fj + 4, "excited")])
    steps = [(1, "100"), (max(2, fk - 6), "1000"), (max(3, fk - 4), "2000"), (max(4, fk - 2), "3500"), (fk, "5000")]
    FX.counter_seq(rw, steps, height=2.3, grow=[(fk, 1.0), (fk + 3, 1.35), (fk + 7, 1.12)])
    FX.sparkles((pw[0], pw[1], 2.5), fk, n=12, spread=0.5, seed=6, dur=14, size=0.05)
    FX.say(None, "Jahre!", fj, anchor=(pw[0] - 0.72, pw[1] - 0.1, 2.2), size=0.2, hold=24, tilt=8, col="#E8302E")
    rw.pose(fk, armL=(-34, 0, 26), armR=(-34, 0, -26), neck=(-6, 0, 0))   # hands up in surprise (low)
    key(rw.hips, fk, loc=(0, 0, 0.735 * rw.s))
    rw.pose(fk + 10, armL=(-20, 0, 12), armR=(-20, 0, -12), neck=(0, 0, 4))
    rm.pose(fk + 3, neck=(-8, 0, 10))
    K.nod(rm, fj, n=1, amp=8)
    lens = 26
    keys = [ck(1, c0, face(pw, rw.s), lens), ck(n, c1, face(pw, rw.s), lens)]
    cam(x, keys)
    fill("S16fill", (tx + 0.9, ty - 1.6, 2.4), (pw[0], pw[1], 1.6), power=160)
    FX.aim_all()


def s17(x):  # Man nennt ihn Ötzi, — in the Ötztal: Helmut shows the newspaper "ÖTZI", Erika beams
    indoor(W.LOC_VALLEY, "valley")
    n = x.n
    vx = W.VX
    hp, ep = (vx + 3.2, -8.0, GZ), (vx + 4.35, -8.2, GZ)
    c0, c1 = (vx + 3.6, -12.0, 1.75), (vx + 3.7, -11.6, 1.77)
    he = OP.make_helmut(hp, toward(hp, c0, -8), face="smile", pack=False)
    er = OP.make_erika(ep, toward(ep, hp, 40), face="excited", pack=False, camera=False)
    paper = OP.newspaper("Helmut_paper")
    hold(he, paper, "R", loc=(0.06, -0.08, -0.8))
    OP.lift_to(he, paper, "R", 2, 12, ax0=-20.0, ax1=-45.0, keep_up=True)
    fo = x.fw("Ötzi", d=0.45)
    OP.act(he, 1, n, seed=32, look=False, changes=[(fo, "laugh")])
    OP.act(er, 1, n, seed=33, look=False, changes=[(fo + 4, "laugh")])
    he.pose(12, neck=(10, 0, -8))                             # glances at the paper, then at us
    he.pose(fo, neck=(0, 0, 0))
    er.pose(6, neck=(10, 0, -16))
    K.nod(er, fo + 4, n=2, amp=8)
    er.pose(fo, armL=(-34, 0, 20))
    er.pose(n, armL=(-30, 0, 18))
    lens = 26
    fc = mid(face(hp, he.s), face(ep, er.s))
    keys = [ck(1, c0, fc, lens), ck(n, c1, fc, lens)]
    clear(keys, (vx + 3.7, -8.1))
    cam(x, keys)
    fill("S17fill", (vx + 2.6, -10.4, 2.6), (vx + 3.7, -8.1, 1.6), power=200)
    FX.aim_all()


def s18(x):  # nach dem Ötztal, dem Tal, — Ötzi presents the big carved sign ÖTZTAL
    indoor(W.LOC_VALLEY, "valley")
    n = x.n
    vx = W.VX
    p = (vx - 2.45, 5.1, GZ)                                  # left of the sign: his free left hand shows it
    c0, c1 = (vx - 0.55, -1.65, 1.9), (vx - 0.62, -1.45, 1.92)
    oe = OP.make_oetzi(p, toward(p, c0, -12), face="smile")
    fp = 3
    OP.act(oe, 1, n, seed=34, look=False, changes=[(x.f(0.5), "talk"), (x.f(0.75), "smile")])
    OP.present(oe, fp + 4, side="L", hold_to=n - 6)            # his open left hand towards the sign
    oe.pose(fp + 4, neck=(0, 0, 20))
    oe.pose(x.f(0.5), neck=(0, 0, 4))
    K.nod(oe, x.f(0.55), n=1, amp=8)
    lens = 22
    look = (vx - 0.6, 5.6)
    keys = [ck(1, c0, face(p, oe.s), lens, look=look), ck(n, c1, face(p, oe.s), lens, look=look)]
    clear(keys, p, keep=("oz_vsign",))
    cam(x, keys)
    fill("S18fill", (vx - 1.6, 0.4, 2.6), (vx - 1.2, 5.3, 1.9), power=220)
    FX.aim_all()


def s19(x):  # in dessen Nähe er lag. — today at the find spot: Erika lays flowers on the memorial cairn
    outdoor("day", memorial=True)
    W.recovered()
    n = x.n
    ep, hp = (-9.38, -2.6, GZ), (-8.25, -2.4, GZ)
    c0, c1 = (-9.0, -8.0, 1.55), (-9.1, -7.6, 1.58)
    er = OP.make_erika(ep, 0.0, face="smile", camera=False)
    he = OP.make_helmut(hp, toward(hp, c0, -16), face="neutral")
    bq = OP.bouquet("Erika_flowers")
    hold(er, bq, "R", loc=(0.0, -0.05, -0.8))
    fl = x.f(0.45)
    OP.lift_to(er, bq, "R", 2, fl - 4, ax0=-30.0, ax1=-50.0, keep_up=True)
    er.pose(fl, armR=(-48, 0, 0), neck=(20, 0, 0))             # lays them down
    show([bq], fl + 1, on=False)
    lay = OP.bouquet("Erika_flowers2")                         # the flowers lying on top of the cairn
    lay.location = (W.MEMORIAL_TOP[0], W.MEMORIAL_TOP[1] + 0.05, W.MEMORIAL_TOP[2] + 0.04)
    lay.rotation_euler = (D(-84), 0, D(12))
    show([lay], fl + 1, on=True)
    er.pose(fl + 8, armR=(-18, 0, -4), neck=(4, 0, 0))
    OP.act(er, 1, n, seed=35, look=False, changes=[(fl + 6, "neutral"), (fl + 16, "smile")])
    OP.act(he, 1, n, seed=36, look=False, changes=[(fl + 10, "smile")])
    he.pose(4, armL=(-30, 0, -20), armR=(-30, 0, 20), neck=(12, 0, -10))   # hands folded, looking at the cairn
    he.pose(n, armL=(-32, 0, -22), armR=(-32, 0, 22), neck=(6, 0, -4))
    lens = 28
    fc = mid(face(ep, er.s), face(hp, he.s))
    keys = [ck(1, c0, fc, lens), ck(n, c1, fc, lens)]
    clear(keys, fc, keep=("oz_memorial",))
    cam(x, keys)
    fill("S19fill", (-8.4, -6.4, 2.4), (-9.0, -2.8, 1.6), power=220)
    FX.aim_all()


def s20(x):  # Lange glauben alle, er sei im Schnee — flashback snowstorm: Ötzi trudges through the snow
    outdoor("storm", modern=False)
    n = x.n
    p0, p1 = (2.5, -16.9, GZ), (2.6, -18.3, GZ)
    c0, c1 = (2.9, -21.9, 1.9), (2.95, -21.5, 1.9)
    oe = OP.make_oetzi(p0, 0.0, face="determined")
    oe.walk(1, n, p0, p1, step_frames=12)
    trudge(oe, 1, n + 45, step=12)
    OP.act(oe, 1, n, seed=37, look=False, idle=False, changes=[(x.f(0.55), "worried")])
    W.snow((2.6, -19.0), size=18.0, count=1600, drift=0.2, name="S20snow",
           avoid=[(c0[0], c0[1], 1.4), (c1[0], c1[1], 1.4)])
    lens = 26
    keys = [ck(1, c0, face(p0, oe.s), lens), ck(n, c1, face(p1, oe.s), lens)]
    clear(keys, p1)
    c, t = cam(x, keys)
    vignette(c)
    fill("S20fill", (2.0, -20.6, 2.6), (2.6, -18.0, 1.8), power=260)
    FX.aim_all()


def s21(x):  # erfroren. — close: Ötzi shivers in the storm
    outdoor("storm", modern=False)
    n = x.n
    p = (2.6, -18.6, GZ)
    c0, c1 = (2.78, -21.0, 1.95), (2.72, -20.8, 1.95)
    oe = OP.make_oetzi(p, toward(p, c0, 10), face="worried")
    OP.act(oe, 1, n, seed=38, look=False, idle=False, changes=[(x.f(0.5), "scared")])
    OP.shiver(oe, 1, n, seed=5)
    W.snow((2.6, -19.0), size=14.0, count=1300, drift=0.2, name="S21snow",
           avoid=[(c0[0], c0[1], 1.4), (c1[0], c1[1], 1.4)])
    lens = 30
    keys = [ck(1, c0, face(p, oe.s), lens), ck(n, c1, face(p, oe.s), lens)]
    clear(keys, p)
    c, t = cam(x, keys)
    vignette(c)
    fill("S21fill", (2.2, -20.0, 2.5), (2.6, -18.6, 1.9), power=240)
    FX.aim_all()


def s22(x):  # Doch zehn Jahre später machen Ärzte — X-ray room 2001: a doctor pulls the tube into place
    indoor(W.LOC_CLINIC, "clinic")
    n = x.n
    xt = W.XTABLE
    p = (xt[0] + 1.1, xt[1] - 1.0, GZ)                       # south of the table's end, clear of it
    c0, c1 = (xt[0] - 1.7, xt[1] - 3.5, 1.72), (xt[0] - 1.5, xt[1] - 3.2, 1.74)
    dw = OP.make_doctor("D0", 0, p, D(-100), face="determined")   # facing the machine (west), 3/4 to us
    arm = bpy.data.objects.get("oz_cl_arm")
    fg = 4
    dw.pose(1, armR=(-60, 0, 0))
    dw.pose(fg, armR=(-95, 0, 0))                              # her hand on the tube head
    fpull = x.f(0.6)
    if arm is not None:
        a0 = tuple(arm.location)
        key(arm, fg + 2, loc=a0)
        key(arm, fpull, loc=(a0[0], a0[1] - 0.3, a0[2]))       # pulls it along the ceiling rail
        smooth(arm)
    dw.pose(fpull, armR=(-95, 0, 22))
    dw.pose(fpull + 8, armR=(-30, 0, 0))
    OP.act(dw, 1, n, seed=39, look=False, changes=[(fpull + 6, "smile")])
    dw.pose(fpull + 6, neck=(0, 0, 28))                        # turns her head to us
    dw.pose(n, neck=(0, 0, 32))
    FX.say(None, "2001", 4, anchor=(xt[0] + 0.3, xt[1] - 0.4, 2.62), size=0.42, hold=30, tilt=6, col="#1F9AE8")
    lens = 26
    look = (xt[0] + 0.6, xt[1] - 0.6)
    keys = [ck(1, c0, face(p, dw.s), lens, look=look), ck(n, c1, face(p, dw.s), lens, look=look)]
    cam(x, keys)
    fill("S22fill", (xt[0] - 0.6, xt[1] - 2.6, 2.4), (p[0], p[1], 1.6), power=150)
    FX.aim_all()


def s23(x):  # ein Röntgenbild, — the doctor presses the exposure button: a soft short glow
    indoor(W.LOC_CLINIC, "clinic")
    n = x.n
    bx, by, _ = W.BOOTH
    p = (W.BOOTH_BTN[0] + 0.58, W.BOOTH_BTN[1] + 0.55, GZ)
    c0, c1 = (bx - 0.6, by - 3.9, 1.75), (bx - 0.4, by - 3.6, 1.76)
    dm = OP.make_doctor("D1", 1, p, 0.0, face="determined")
    fp = x.f(0.4)
    dm.pose(1, armR=(-26, 0, -4))
    dm.pose(fp - 6, armR=(-36, 0, -2))
    dm.pose(fp, armR=(-46, 0, 0), neck=(16, 0, -6))           # presses the red button
    dm.pose(fp + 6, armR=(-40, 0, 0))
    dm.pose(fp + 14, armR=(-20, 0, -4), neck=(0, 0, 0))
    OP.act(dm, 1, n, seed=40, look=False, changes=[(fp + 8, "smile")])
    K.nod(dm, fp + 12, n=1, amp=8)
    pulse = C.point("S23pulse", (bx - 1.4, by - 0.6, 2.4), power=0.0, color="#FFD8A8", radius=0.4)
    for f, e in ((fp, 0.0), (fp + 1, 70.0), (fp + 3, 70.0), (fp + 4, 0.0)):   # 3 frames, moderate
        C.key_light_energy(pulse, f, e)
    btn = bpy.data.objects.get("oz_cl_btn")
    if btn is not None:
        z0 = btn.location[2]
        key(btn, fp - 1, loc=(btn.location[0], btn.location[1], z0))
        key(btn, fp + 1, loc=(btn.location[0], btn.location[1], z0 - 0.015))
        key(btn, fp + 5, loc=(btn.location[0], btn.location[1], z0))
    lens = 28
    keys = [ck(1, c0, face(p, dm.s), lens), ck(n, c1, face(p, dm.s), lens)]
    cam(x, keys)
    fill("S23fill", (bx - 1.2, by - 2.6, 2.4), (p[0], p[1], 1.6), power=150)
    FX.aim_all()


def s24(x):  # also ein Foto ins Innere des Körpers. — the lightbox lights up, the doctor explains
    indoor(W.LOC_CLINIC, "clinic")
    n = x.n
    lx, ly, lz = W.LIGHTBOX
    p = (lx + 1.1, ly - 0.62, GZ)
    c0, c1 = (lx + 0.45, ly - 4.0, 1.72), (lx + 0.5, ly - 3.65, 1.74)
    dw = OP.make_doctor("D0", 0, p, toward(p, c0, 14), face="talk")
    fon = x.f(0.15)
    W.lightbox_on(fon)
    OP.act(dw, 1, n, seed=41, look=False, changes=[(x.f(0.7), "smile")])
    OP.present(dw, fon + 2, side="R", hold_to=n - 4)          # her open hand towards the film
    dw.pose(fon + 2, neck=(0, 0, -24))
    dw.pose(x.f(0.55), neck=(0, 0, 0))
    K.talk(dw, x.f(0.55), n, faces=("talk", "smile"), every=7)
    lens = 26
    look = (lx + 0.45, ly - 0.3)
    keys = [ck(1, c0, face(p, dw.s), lens, look=look), ck(n, c1, face(p, dw.s), lens, look=look)]
    cam(x, keys)
    fill("S24fill", (lx + 1.4, ly - 3.0, 2.3), (p[0], p[1], 1.6), power=140)
    FX.aim_all()


def s25(x):  # In seiner Schulter steckt eine Pfeilspitze. — push-in: a red ring pops around the arrowhead
    indoor(W.LOC_CLINIC, "clinic")
    W.lightbox_on(0)
    n = x.n
    lx, ly, lz = W.LIGHTBOX
    p = (lx + 1.15, ly - 0.32, GZ)                            # right of the lightbox, close to the wall
    c0, c1 = (lx + 0.65, ly - 3.4, 1.75), (lx + 0.75, ly - 2.87, 1.78)
    dw = OP.make_doctor("D0", 0, p, toward(p, c0, 10), face="talk")
    fr = max(x.fw("steckt", d=0.5), 8)
    W.ring_pop(fr)
    OP.act(dw, 1, n, seed=42, look=False, changes=[(fr + 2, "determined")])
    dw.pose(fr - 8, armR=(-20, 0, -10))
    dw.pose(fr, armR=(-90, 0, -80), neck=(-4, 0, -26))        # points along the film to the ring (hand below it)
    dw.pose(fr + 12, armR=(-92, 0, -80), neck=(0, 0, -4))     # and looks back at us
    dw.pose(n, armR=(-90, 0, -78), neck=(0, 0, 2))
    lens = 26
    look = (lx + 0.9, ly - 0.2)
    keys = [ck(1, c0, face(p, dw.s), lens, look=look), ck(n, c1, face(p, dw.s), lens, look=look)]
    cam(x, keys, hh=0.012)
    fill("S25fill", (lx + 1.5, ly - 2.4, 2.3), (p[0], p[1], 1.6), power=140)
    FX.aim_all()


def s26(x):  # Pfeilspitze. Jemand hat ihn — flashback: Ötzi walks on, far behind him the archer draws his bow
    outdoor("past", modern=False)
    n = x.n
    p0, p1 = (4.7, 26.4, GZ), (4.5, 24.6, GZ)
    c0, c1 = (4.0, 20.7, 1.6), (4.05, 21.0, 1.62)
    oe = OP.make_oetzi(p0, 0.0, face="determined")
    oe.walk(1, n, p0, p1, step_frames=10)
    OP.act(oe, 1, n, seed=43, look=False, idle=False)
    sp = W.ARCHER_SPOT
    dx, dy = p1[0] - sp[0], p1[1] - sp[1]
    sh = OP.make_shadow(sp, math.atan2(dy, dx))               # side-on, his bow side towards Ötzi (a silhouette)
    fa = x.f(0.3)
    OP.act(sh, 1, n, seed=44, look=False)
    sh.pose(fa - 8, armL=(-30, 0, 20), armR=(-20, 0, 10), neck=(0, 0, 50))
    sh.pose(fa, armL=(-90, 0, 86), armR=(-86, 0, 64), neck=(0, 0, 70))   # bow arm out to Ötzi, draws
    sh.pose(n, armL=(-90, 0, 88), armR=(-84, 0, 70), neck=(0, 0, 72))
    if getattr(sh, "bow", None) is not None:                   # the stave stays upright in the raised hand
        key(sh.bow, fa - 8, rot=(D(30), 0, 0))
        key(sh.bow, fa, rot=(D(90), 0, 0))
    lens = 26
    bc = math.atan2(p1[0] - c0[0], p1[1] - c0[1])
    ba = math.atan2(sp[0] - c0[0], sp[1] - c0[1])
    b = (bc + ba) / 2
    look = (c0[0] + 6.0 * math.sin(b), c0[1] + 6.0 * math.cos(b))
    keys = [ck(1, c0, face(p0, oe.s), lens, look=look), ck(n, c1, face(p1, oe.s), lens, look=look)]
    clear(keys, p1)
    clear(keys, sp)
    c, t = cam(x, keys)
    vignette(c)
    fill("S26fill", (3.4, 21.8, 2.4), (4.5, 25.0, 1.8), power=200)
    FX.aim_all()


def s27(x):  # von hinten erschossen. — the arrow from behind, Ötzi jolts, stumbles, drops the axe: CUT
    outdoor("past", modern=False)
    n = x.n
    p0 = (4.5, 24.4, GZ)
    fh = min(max(x.fw("erschossen", d=0.35), 12), n - 18)
    p1 = (4.45, 24.4 - 0.05 * (fh - 1), GZ)                   # walking on at the pace of shot 26
    c0, c1 = (4.15, 20.2, 1.75), (4.2, 20.0, 1.7)
    oe = OP.make_oetzi(p0, 0.0, face="determined")
    oe.walk(1, fh, p0, p1, step_frames=10)
    p2 = (p1[0], p1[1] - 0.42, GZ)                             # the stumbling step forward
    key(oe.root, fh, loc=p1)
    key(oe.root, fh + 12, loc=p2)
    smooth(oe.root)
    OP.stumble(oe, fh, n_after=n - fh + 12)
    OP.act(oe, 1, n, seed=45, look=False, idle=False, changes=[(fh + 1, "shock"), (fh + 12, "scared")])
    S = oe.s
    hit = (p1[0] + 0.3 * S, p1[1] + 0.22 * S, GZ + 1.32 * S)  # his back, by the left shoulder blade
    src = W.ARCHER_SPOT
    d = (hit[0] - src[0], hit[1] - src[1], hit[2] - (src[2] + 1.5))
    L = math.sqrt(sum(v * v for v in d))
    u = tuple(v / L for v in d)
    a0 = tuple(h - 9.0 * v for h, v in zip(hit, u))
    ar = W.arrow("S27arrow")
    ar.rotation_euler = arrow_rot(u)
    K.fly(ar, fh - 8, fh, a0, hit)
    key_visible(ar, fh, False)                                 # hidden as it reaches him (never shown in him)
    fd = fh + 6                                                # the axe slips from his hand
    if oe.axe is not None:
        show([oe.axe], fd, on=False)
    drop = OP.copper_axe("Oetzi_axe2")
    hand = (p2[0] - 0.62 * S, p2[1] - 0.42 * S, GZ + 0.78 * S)
    K.fly(drop, fd, fd + 9, hand, (hand[0] - 0.25, hand[1] - 0.35, GZ + 0.03), arc=0.08)
    key(drop, fd, rot=(D(80), 0, D(10)))
    key(drop, fd + 9, rot=(D(90), 0, D(64)))
    lens = 26
    head_hit = face(p1, S)
    head_end = (p2[0], p2[1] - 0.62 * S, GZ + 1.556 * S)
    keys = [ck(1, c0, face(p0, S), lens), ck(fh, mid(c0, c1), head_hit, lens),
            ck(fh + 16, c1, head_end, lens), ck(n, (c1[0], c1[1] - 0.15, c1[2]), head_end, lens)]
    clear(keys, p1)
    c, t = cam(x, keys, hh=0.015)
    vignette(c)
    fill("S27fill", (3.6, 21.4, 2.4), (4.4, 24.0, 1.7), power=220)
    FX.aim_all()


def s28(x):  # Wer es war, weiß bis heute niemand. — warm fog: the archer walks away into the fog, a big "?"
    outdoor("fog", modern=False)
    n = x.n
    p0, p1 = (7.5, 41.2, GZ), (7.1, 45.4, GZ)
    c0, c1 = (6.0, 33.2, 2.5), (6.2, 34.0, 2.6)
    sh = OP.make_shadow(p0, 0.0, name="Shadow")
    sh.walk(1, n, p0, p1, step_frames=12)
    OP.act(sh, 1, n, seed=46, look=False, idle=False)
    W.fog_bank("S28fog0", (8.6, 45.0, 0.2), size=(12.0, 4.0, 3.0), f0=1, f1=n, drift=(-2.4, 0.0, 0.0))
    W.fog_bank("S28fog1", (4.6, 40.5, 0.0), size=(8.0, 3.0, 2.4), f0=1, f1=n, drift=(1.6, 0.3, 0.0))
    W.fog_bank("S28fog2", (10.5, 49.0, 0.4), size=(14.0, 5.0, 4.0), f0=1, f1=n, drift=(-1.8, 0.0, 0.0))
    fq = x.fw("niemand", d=0.55)
    FX.say(None, "?", max(4, fq - 2), anchor=(7.6, 43.0, 4.25), size=1.5, hold=n, tilt=-6, col="#8A2BE2")
    lens = 30
    keys = [ck(1, c0, face(p0, sh.s), lens, yf=0.56), ck(n, c1, face(p1, sh.s), lens, yf=0.56)]
    clear(keys, p0)
    c, t = cam(x, keys)
    vignette(c)
    FX.aim_all()


def hut_spot(dx, dy):
    """A point in front of the mountain hut terrace (the deck starts at y = HUT_FRONT_Y - 4.4)."""
    return (W.HUT[0] + dx, W.HUT_FRONT_Y - 4.4 + dy, GZ)


def s29(x):  # Folge uns, um schlauer zu werden, — today by the hut: Ötzi points at us and beckons
    outdoor("day")
    n = x.n
    p = hut_spot(-1.2, -0.9)
    c0, c1 = (p[0] + 0.5, p[1] - 3.4, 1.95), (p[0] + 0.35, p[1] - 2.9, 1.95)
    oe = OP.make_oetzi(p, toward(p, c0, -10), face="smile")
    fpt = x.f(0.12)
    OP.act(oe, 1, n, seed=47, look=False, changes=[(fpt, "talk"), (x.f(0.5), "smile")])
    K.point(oe, fpt, side="L", up=-4, hold_to=fpt + 12)        # "you!"
    oe.pose(fpt + 18, armL=(-20, 0, 6))
    fb = x.f(0.55)
    OP.present(oe, fb, side="L")                               # "come along"
    oe.pose(fb + 6, armL=(-60, 0, 18))
    oe.pose(fb + 12, armL=(-76, 0, 36))
    oe.pose(fb + 18, armL=(-60, 0, 18))
    oe.pose(n, armL=(-70, 0, 30))
    K.nod(oe, fb + 2, n=1, amp=9)
    lens = 26
    look = (p[0] + 0.3, p[1] + 1.2)
    keys = [ck(1, c0, face(p, oe.s), lens, look=look), ck(n, c1, face(p, oe.s), lens, look=look)]
    clear(keys, p)
    cam(x, keys)
    fill("S29fill", (p[0] + 1.4, p[1] - 2.4, 2.6), (p[0], p[1], 1.8), power=200)
    FX.aim_all()


def s30(x):  # und schreib in die Kommentare, — the couple ponder, puzzled
    outdoor("day")
    n = x.n
    hp, ep = hut_spot(-1.6, -0.7), hut_spot(-0.4, -0.9)
    c0, c1 = (hp[0] + 0.7, hp[1] - 3.6, 1.85), (hp[0] + 0.55, hp[1] - 3.35, 1.86)
    he = OP.make_helmut(hp, toward(hp, c0, -14), face="puzzled", pack=False)
    er = OP.make_erika(ep, toward(ep, c0, 16), face="curious", pack=False, camera=False)
    fq = x.f(0.4)
    OP.act(he, 1, n, seed=48, look=False, changes=[(fq + 8, "curious")])
    OP.act(er, 1, n, seed=49, look=False, changes=[(fq, "puzzled")])
    OP.ponder(he, 6, tilt=10, hold_to=n)
    OP.hands_hips(er, 8)
    er.pose(fq, neck=(0, -8, -16))                            # looks at him
    er.pose(fq + 14, neck=(0, 6, 4))                           # then at us
    he.pose(fq + 8, neck=(2, -8, 12))
    lens = 26
    fc = mid(face(hp, he.s), face(ep, er.s))
    keys = [ck(1, c0, fc, lens), ck(n, c1, fc, lens)]
    clear(keys, fc)
    cam(x, keys)
    fill("S30fill", (fc[0] + 0.8, fc[1] - 2.6, 2.6), (fc[0], fc[1], 1.8), power=200)
    FX.aim_all()


def s31(x):  # wer es deiner Meinung nach war. — everybody in a U: Ötzi in front shrugs, "?"
    outdoor("day")
    n = x.n
    po = hut_spot(-0.5, -1.4)                                 # Ötzi in front, the others behind on the sides
    hp, ep = hut_spot(-2.0, -0.7), hut_spot(1.0, -0.7)
    rp = (W.HUT[0] + 0.45, W.HUT_FRONT_Y - 4.4 + 0.9, 0.24)  # the researcher on the terrace deck
    c0, c1 = (po[0] + 0.15, po[1] - 4.0, 2.0), (po[0] + 0.1, po[1] - 3.6, 2.0)
    oe = OP.make_oetzi(po, toward(po, c0, 4), face="puzzled")
    he = OP.make_helmut(hp, toward(hp, c0, 12), face="puzzled", pack=False)
    er = OP.make_erika(ep, toward(ep, c0, -12), face="curious", pack=False, camera=False)
    rm = OP.make_researcher("R1", 1, rp, toward(rp, c0, -10), face="puzzled")
    fs = x.f(0.3)
    OP.act(oe, 1, n, seed=50, look=False, changes=[(fs, "puzzled"), (x.f(0.7), "smile")])
    OP.act(he, 1, n, seed=51, look=False, changes=[(fs + 10, "curious")])
    OP.act(er, 1, n, seed=52, look=False, changes=[(fs + 6, "puzzled")])
    OP.act(rm, 1, n, seed=53, look=False, changes=[(fs + 12, "curious")])
    OP.shrug(oe, fs, hold_=16)
    oe.pose(fs + 22, armL=(-12, 0, 6), armR=(-12, 0, -6))
    OP.ponder(he, 8, tilt=8, hold_to=n)
    er.pose(fs + 2, neck=(0, 8, -10))
    OP.hands_hips(rm, 10)
    rm.pose(fs + 8, neck=(4, -8, 8))
    fq = x.fw("Meinung", d=0.3)
    FX.say(None, "?", fq, anchor=(po[0], po[1] + 0.05, 2.85), size=0.68, hold=n, tilt=-8, col="#FF2E88")
    lens = 20
    keys = [ck(1, c0, face(po, oe.s), lens, look=(po[0] + 0.05, po[1] + 1.0)),
            ck(n, c1, face(po, oe.s), lens, look=(po[0] + 0.05, po[1] + 1.0))]
    clear(keys, po)
    cam(x, keys)
    fill("S31fill", (po[0] + 0.9, po[1] - 2.8, 2.6), (po[0], po[1] + 0.5, 1.8), power=220)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19,
                   s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31], no_stop_cut=True)
