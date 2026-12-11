"""05-einstein: "Einsteins Nobelpreis-Versprechen" (Albert Einstein, the divorce from Mileva in Zurich 1919, the
promise of the Nobel Prize money, the telegram on the ship to Japan 1922, the prize for the light discovery).
World: tools/blender/lib/einstein1920.py, characters: tools/blender/lib/einstein_people.py, textures:
tools/textures/make_textures_einstein.py.

Shot list (timing from the PLACEHOLDER words.json at 3.6 words/s, timing.json 41.0 s: re-run cue_timing.py on the
real voice):
 1  Nur ein Prozent der Leute weiß das über   hall: push-in onto Einstein at the chalkboard, he talks with the
                                              chalk, "1 %" pops above him, students listen in the U
 2  Albert Einstein. Einstein war             frontal: he straightens his lapels, proud, behind the bench with the
                                              plate "PROF. A. EINSTEIN"; the plate sparkles
 3  Physiker, also ein Forscher, der          he draws the light rays on the board (the drawing wipes in)
 4  herausfindet, wie die Welt funktioniert.  Berlin study: he spins the globe, curious, the prism rainbow behind
 5  1919 lässt er sich                        Zurich parlour, wide: Einstein and Mileva at the round table, calm,
                                              "1919" pops
 6  von seiner Frau Mileva scheiden.          close: Mileva signs the paper "SCHEIDUNG", Einstein nods (gentle)
 7  Sie braucht Geld für sich und             Zurich street: Mileva in front of the BÄCKEREI counts coins, worried
 8  die zwei Söhne. Also macht                Hans Albert and Eduard walk up to her, she puts an arm round Eduard
 9  er ihr ein seltsames Versprechen.         parlour: Einstein raises a finger, idea bulb, sly; Mileva curious
10  Wenn er eines Tages den                   close: Einstein thinking, a thought bubble with the medal pops
11  Nobelpreis gewinnt, den wichtigsten       hall: the golden medal on its pedestal ("NOBELPREIS" plaque) on the
    Preis der                                 bench, sparkling, Einstein beams and presents it
12  Wissenschaft, bekommt sie das ganze       parlour: he slides the note "NOBELPREIS-GELD → MILEVA" to her across
    Preisgeld.                                the table: surprised, then a smile
13  Dabei hat er den Preis noch gar nicht.    study: he pats his empty pockets, shrugs, sly grin
14  Warum ist er so sicher?                   parlour: Mileva, arms crossed, suspicious, "?"; the boys peek at the
                                              back
15  Er wurde schon oft dafür vorgeschlagen.   study: the postman walks in and drops a pile of letters on the desk,
                                              Einstein (seated) is surprised
16  vorgeschlagen. Drei Jahre später          he stands behind the pile and proudly shows the nomination letter,
                                              more letters flutter down
17  ist Einstein auf einer Schiffsreise       drone fly-in onto the liner on the bright sea, "1922" pops
18  nach Japan, als die Nachricht kommt.      Einstein at the railing; the telegram boy runs up waving the telegram
19  Er hat gewonnen. Aber nicht               he reads it, surprised, then turns it to us: "GEWONNEN!", happy,
                                              passengers clap
20  für seine berühmte Relativitätstheorie    hall: he presents the relativity panel (clock + curved grid)
21  über Zeit und Raum, sondern               a chalk cross wipes gently over it, he shrugs with a smile
22  für eine Entdeckung über das Licht.       the light experiment: the beam hits the metal plate, sparks, he
                                              points at it, excited
23  Und das Geld? Das bekommt                 Zurich: the bank messenger walks from the BANK with the money bag
                                              ("PREISGELD")
24  Mileva, genau wie versprochen.            at her door: he hands her the bag, she beams, the boys cheer
25  Was an dieser Theorie so                  hall: Einstein thinking at E = mc2, taps the board
26  besonders ist, hörst du in unserer        he turns to us and points at the viewer
27  Folge über Albert Einstein,               he holds the golden medal up beside his face, proud, sparkles
28  Link in der Bio.                          wink + points down at the link
No flags anywhere (not on the ship either), no logos. The divorce is shown gently: two calm people at a table.
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import einstein_people as EP
from lib import einstein1920 as W
from lib.core import key, smooth, linear, box, empty, mat, key_visible
from lib.rig import hold
from lib.tex import decal

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
# still frames (render_shot --still): after the pops / reveals, on a readable face
STILL_AT = {1: 0.85, 3: 0.8, 5: 0.6, 6: 0.6, 10: 0.75, 11: 0.6, 12: 0.8, 15: 0.85, 17: 0.8, 19: 0.8, 21: 0.8,
            22: 0.7, 24: 0.75, 27: 0.6}
CHECK_OK = {17: ["NO_FACE"]}            # drone fly-in onto the liner: Einstein is a small figure at the railing
LR = C.look_rot
GZ = W.GZ
SGZ = W.SGZ
SX = W.SX
ES = 1.08                               # Einstein's scale (face centre 1.73 * s above the feet)


def POST_ENGINE(sc, quality):
    """Render settings of this video (same as 04-blitz)."""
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
    ("Nur ein Prozent", 0.0),                  # 1  hall push-in, "1 %"
    ("Albert Einstein", 0.0),                  # 2  lapels, name plate
    ("Physiker", 0.0),                         # 3  draws light rays
    ("herausfindet", 0.0),                     # 4  globe in the study
    ("Neunzehnhundertneunzehn", -0.38),        # 5  parlour wide, "1919"
    ("sich von", 0.0),                         # 6  Mileva signs
    ("Sie braucht", -0.33),                    # 7  counts coins at the bakery
    ("die zwei", 0.0),                         # 8  the boys walk up
    ("macht er", 0.09),                        # 9  finger up, idea
    ("Wenn er", -0.32),                        # 10 thought bubble
    ("Nobelpreis", 0.0),                       # 11 the medal on the bench
    ("Wissenschaft", 0.0),                     # 12 the note slides to Mileva
    ("Dabei hat", -0.40),                      # 13 empty pockets
    ("nicht", 0.0),                            # 14 Mileva suspicious
    ("Er wurde", -0.41),                       # 15 postman, letters
    ("vorgeschlagen", 0.0),                    # 16 nomination letter
    ("später", 0.05),                          # 17 ship fly-in, "1922"
    ("nach Japan", 0.0),                       # 18 telegram boy runs up
    ("Er hat", -0.38),                         # 19 GEWONNEN
    ("nicht für", 0.03),                       # 20 relativity panel
    ("über Zeit", -0.37),                      # 21 crossed out gently
    ("sondern", 0.0),                          # 22 light experiment
    ("Und das", -0.37),                        # 23 bank messenger
    ("bekommt Mileva", 0.18),                  # 24 handover at the door
    ("Was an", -0.36),                         # 25 E = mc2, thinking
    ("besonders", 0.0),                        # 26 points at the viewer
    ("unserer", 0.08),                         # 27 holds up the medal
    ("Einstein Link", 0.16),                   # 28 wink, points down
]


# ------------------------------------------------------------------------------ helpers
def outdoor():
    W.mood("zurich")
    K.only("LOC_zurich")


def indoor(loc, m):
    W.mood(m)
    K.only(loc)


def at_sea():
    W.mood("sea")
    K.only("LOC_ship")


def cam(x, keys, ease=True, hh=0.02):
    """Camera path + a light hand-held float (the camera never stands still)."""
    c, t = K.cam_path(x, keys, ease=ease)
    if hh:
        K.handheld(t, x.n, amp=hh)
    return c, t


def face_pt(p, s, seat=None):
    """World centre of the face of a character standing at p (or sitting on a seat of height `seat`)."""
    return (p[0], p[1], p[2] + (1.73 * s if seat is None else seat + 1.03 * s))


def aim(loc, face, lens, frac=0.62, pan=0.0):
    """Camera target that puts `face` at `frac` of the frame height (9:16, 36 mm sensor on the long side).
    pan (degrees) turns the view about the camera: > 0 puts the face right of centre, < 0 left of centre (to fit
    a board or a medal beside him)."""
    d = math.hypot(face[0] - loc[0], face[1] - loc[1])
    a_face = math.atan2(face[2] - loc[2], d)
    a_axis = a_face - math.atan((frac - 0.5) * 36.0 / lens)
    dx, dy = face[0] - loc[0], face[1] - loc[1]
    ca, sa = math.cos(D(pan)), math.sin(D(pan))
    return (loc[0] + dx * ca - dy * sa, loc[1] + dx * sa + dy * ca, loc[2] + d * math.tan(a_axis))


def cam_face(x, face, keys, frac=0.62, ease=True, hh=0.02, pan=0.0):
    """keys = [(frame | fraction, camera position, lens[, face])]: each target keeps the face at `frac` height
    (and `pan` degrees off the horizontal centre)."""
    ks = []
    for k in keys:
        fr, loc, lens = k[0], k[1], k[2]
        fc = k[3] if len(k) > 3 else face
        ks.append((fr, loc, aim(loc, fc, lens, frac, pan), lens))
    c, t = cam(x, ks, ease=ease, hh=hh)
    return c, t, ks


def fill(name, src, dst, power=220):
    K.fill_light(name, src, dst, power=power, size=3.0)


def toward(src, dst, deg=0.0):
    """rot_z for something at src to face dst, turned by deg (three-quarter)."""
    return LR(src[:2], dst[:2]) + D(deg)


def clear(keys, target, where):
    """Hides the listed props (lamps, tables, chairs, easel...) standing between the camera positions and the
    subject."""
    return W.hide_blockers([k[1] for k in keys], target, where)


def chalk(ch, name, side="R"):
    """A stick of chalk in the hand."""
    c = box(name, (0.035, 0.035, 0.1), (0, 0, 0), mat("#F2EEE4", rough=0.8), None, bevel=0)
    hold(ch, c, side, loc=(0.0, -0.08, -0.84))
    return c


def students(prefix, n, f1, seed=1, spots=None, look_at=(400.0, 4.5)):
    """Students standing on the side tiers of the hall (a U open towards the camera), turned to look at a point
    between the board and the camera (never their backs)."""
    spots = spots or [(392.8, 4.4, 0.9), (407.2, 4.0, 0.9), (391.3, 2.4, 1.35), (408.7, 2.6, 1.35)]
    out = []
    for k, (sx_, sy_, sz_) in enumerate(spots[:n]):
        p = (sx_, sy_, sz_ + GZ)
        st = EP.make_student(f"{prefix}{k}", (k + seed) % 4, p, toward(p, look_at), face="curious")
        EP.act(st, 1, f1, seed=seed * 10 + k)
        out.append(st)
    return out


def hold_paper_out(ch, obj, side, ax, f, az=0.0, flip=False):
    """A sheet held in one hand in front of the chest, kept upright (counter-rotated against the arm) with its
    picture facing where the character faces (flip=True: facing the holder, he reads it)."""
    hold(ch, obj, side, loc=(0.0, -0.06, -0.8))
    ch.pose(f, **{"arm" + side: (ax, 0, az)})
    key(obj, f, rot=(D(-ax), 0, D(180) if flip else 0.0))


def two_hand_sheet(ch, obj, f, flip=True, dz=0.42, dy=-0.5):
    """A sheet held in both hands in front of the chest (parented to the hips: steady), below the face.
    flip=True: the text faces the holder (reading); flip=False: it faces where he faces (showing it)."""
    S = ch.s
    obj.parent = ch.hips
    obj.location = (0.0, dy * S, dz * S)
    key(obj, f, rot=(0, 0, D(180) if flip else 0.0))
    EP.read_pose(ch, f)


def board_reveal(name, panel, f0, dur=24):
    """The chalk drawing of a board panel wipes in from the left (the static panel is hidden this shot)."""
    K.hide(f"ae_ha_chalk_{panel}")
    x = W.PANELS[panel]
    d = decal(name, f"ae_board_{panel}.png", (3.0, 1.5), (x, W.BOARD_Y - 0.02, W.PANEL_Z), rough=0.9)
    key(d, 1, loc=(x - 1.48, W.BOARD_Y - 0.02, W.PANEL_Z), scale=(0.02, 1.0, 1.0))
    key(d, f0, loc=(x - 1.48, W.BOARD_Y - 0.02, W.PANEL_Z), scale=(0.02, 1.0, 1.0))
    key(d, f0 + dur, loc=(x, W.BOARD_Y - 0.02, W.PANEL_Z), scale=(1.0, 1.0, 1.0))
    linear(d)
    return d


def carry_walk(ch, side, f0, f1, arm=(-14, 0, 0), every=4):
    """Keeps the carrying arm still during a walk (the walk swings both arms)."""
    f = f0
    while f <= f1 + 45:
        ch.pose(f, **{"arm" + side: arm})
        f += every


def seat_ein(p, rot_z, face, seat, n, seed, changes=()):
    """Einstein sitting (chair at p) for the whole shot."""
    ein = EP.make_einstein(p, rot_z, face=face)
    EP.act(ein, 1, n, seed=seed, changes=changes, idle=False)
    K.sit(ein, 1, seat_h=seat)
    EP.seated(ein, 1, n + 30, seat)
    return ein


def seat_mil(p, rot_z, face, seat, n, seed, changes=()):
    mil = EP.make_mileva(p, rot_z, face=face)
    EP.act(mil, 1, n, seed=seed, changes=changes, idle=False)
    K.sit(mil, 1, seat_h=seat)
    EP.seated(mil, 1, n + 30, seat)
    return mil


SPK = W.SPEAKER
PILE = (301.95, 2.45, W.DESK_TOP + 0.015)        # the pile of letters on Einstein's desk


def falling_letters(prefix, spots, frames, z_land, seed=1, z_top=3.7):
    """Envelopes fluttering down from above the frame onto the desk (a gentle sway, a soft landing)."""
    import random as _r
    r = _r.Random(seed)
    for k, ((lx, ly), f) in enumerate(zip(spots, frames)):
        lt = W.letter(f"{prefix}{k}", (lx, ly, z_top), r.uniform(-0.6, 0.6))
        dur = r.randint(16, 22)
        key(lt, 1, loc=(lx + 0.3, ly, z_top), rot=(D(30), D(-20), r.uniform(0, 3)))
        key(lt, f, loc=(lx + 0.3, ly, z_top), rot=(D(30), D(-20), 0.5))
        key(lt, f + dur // 2, loc=(lx - 0.2, ly + 0.05, (z_top + z_land) / 2), rot=(D(-25), D(15), 0.9))
        key(lt, f + dur, loc=(lx, ly, z_land + k * 0.012), rot=(0, 0, 1.2))


# ============================================================================== shots
def s01(x):  # Nur ein Prozent der Leute weiß das über — hall push-in onto Einstein, "1 %"
    indoor("LOC_hall", "hall")
    n = x.n
    p = (399.7, 7.45, GZ)
    c0, c1 = (400.4, 1.6, 2.45), (400.0, 3.9, 2.2)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, 10), face="sly")
    fp = x.fw("Prozent", d=0.25)
    EP.act(ein, 1, n, seed=1, changes=[(fp, "talk"), (x.f(0.75), "sly")])
    chalk(ein, "S1chalk", "R")
    ein.pose(2, armR=(-60, 0, -14))
    ein.pose(fp, armR=(-80, 0, -26), armL=(-40, 0, 26))                  # explains, chalk hand up a little
    ein.pose(x.f(0.7), armR=(-74, 0, -22), armL=(-34, 0, 22))
    K.talk(ein, fp, x.f(0.75), faces=(), every=8, amp=5)
    FX.say(None, "1 %", fp + 2, anchor=(p[0] + 0.15, p[1] - 0.35, 2.95), size=0.42, hold=34, tilt=-6,
           col="#1F9AE8")
    students("S1st", 4, n, seed=1)
    c, t, keys = cam_face(x, fc, [(1, c0, 26), (n, c1, 30)], ease=False)
    clear(keys, p, "hall")
    fill("S1fill", (400.8, 4.6, 3.3), fc, power=240)
    FX.aim_all()


def s02(x):  # Albert Einstein. Einstein war — frontal: lapels, proud, the name plate on the bench
    indoor("LOC_hall", "hall")
    n = x.n
    p = (400.0, 7.25, GZ)
    c0, c1 = (400.2, 2.65, 1.72), (400.15, 2.95, 1.72)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, -8), face="proud")
    EP.act(ein, 1, n, seed=2, changes=[(x.f(0.55), "smile")])
    ein.pose(3, armL=(-48, 0, -34), armR=(-48, 0, 34))                    # both hands on the lapels
    ein.pose(x.f(0.45), armL=(-52, 0, -36), armR=(-52, 0, 36), neck=(-6, 0, 4))
    ein.pose(x.f(0.62), armL=(-14, 0, 6), armR=(-14, 0, -6))
    K.nod(ein, x.f(0.62), n=1, amp=8)
    FX.sparkles((400.0, 5.78, 0.74), x.fw("Einstein", d=0.3), n=12, spread=0.7, color="#FFF2B0", seed=2, dur=18,
                size=0.04)
    c, t, keys = cam_face(x, fc, [(1, c0, 32), (n, c1, 32)])
    fill("S2fill", (401.0, 4.0, 2.6), fc, power=220)
    FX.aim_all()


def s03(x):  # Physiker, also ein Forscher, der — he draws the light rays on the board (wipes in)
    indoor("LOC_hall", "hall")
    n = x.n
    p = (398.7, 7.65, GZ)
    c0, c1 = (397.45, 3.15, 2.0), (397.55, 3.5, 2.0)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, D(-29), face="curious")
    EP.act(ein, 1, n, seed=3, look=False, changes=[(x.f(0.6), "happy")])
    chalk(ein, "S3chalk", "R")
    ein.pose(1, armR=(-60, 0, -40), neck=(0, 0, 0))
    f = 4
    k = 0
    while f < n + 20:                                                      # chalk strokes to his right (the board)
        ein.pose(f, armR=(-108 + (6 if k % 2 else -4), 0, -72 + (6 if k % 2 else 0)), neck=(-4, 0, -10))
        k += 1
        f += 4
    board_reveal("S3draw", "light", 3, dur=int(n * 0.75))
    st = students("S3st", 1, n, seed=3, spots=[(407.2, 3.6, 0.9)], look_at=(398.0, 5.0))
    c, t, keys = cam_face(x, fc, [(1, c0, 26), (n, c1, 26)], pan=11)
    fill("S3fill", (398.2, 4.6, 3.0), fc, power=220)
    FX.aim_all()


def s04(x):  # herausfindet, wie die Welt funktioniert. — study: he spins the globe, the prism rainbow behind
    indoor("LOC_study", "study")
    n = x.n
    p = (295.25, 1.75, GZ)
    c0, c1 = (295.9, -1.7, 1.9), (295.75, -1.2, 1.88)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, 18), face="curious")
    fw_ = x.fw("Welt", d=0.6)
    EP.act(ein, 1, n, seed=4, look=False, changes=[(fw_, "excited")])
    ein.pose(1, armR=(-55, 0, -30), neck=(10, 0, -12))                    # hand on the globe, looks at it
    ein.pose(x.f(0.35), armR=(-58, 0, -36), neck=(12, 0, -16))
    ein.pose(fw_, armR=(-30, 0, -24), neck=(-2, 0, 4))                    # lets it spin, looks up at us
    ein.pose(n, armR=(-26, 0, -20), neck=(-4, 0, 6))
    ball = bpy.data.objects.get("ae_st_globe_ball")
    if ball is not None:
        key(ball, 1, rot=(D(23), 0, 0))
        key(ball, n + 20, rot=(D(23), 0, D(260)))
        linear(ball)
    FX.sparkles((296.75, 2.6, 0.95), x.f(0.3), n=10, spread=0.35, color="#FFE8F0", seed=4, dur=18, size=0.035)
    FX.sparkles((294.4, 1.2, 1.25), fw_, n=8, spread=0.35, color="#C8E8FF", seed=5, dur=16, size=0.035)
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)])
    fill("S4fill", (296.4, -0.6, 2.8), fc, power=230)
    FX.aim_all()


def s05(x):  # 1919 lässt er sich — parlour, wide: the two at the round table, "1919"
    indoor("LOC_parlour", "parlour")
    n = x.n
    c0, c1 = (349.75, -2.9, 1.8), (349.8, -2.2, 1.78)
    ein = seat_ein(W.SEAT_E, D(12), "neutral", W.SEAT_P, n, 5, changes=[(x.f(0.6), "sad")])
    mil = seat_mil(W.SEAT_M, D(-12), "neutral", W.SEAT_P, n, 6, changes=[(x.f(0.5), "sad")])
    ein.pose(1, armL=(-58, 0, -6), armR=(-58, 0, 6))                      # hands on the table
    mil.pose(1, armL=(-56, 0, -6), armR=(-56, 0, 6))
    K.nod(ein, x.f(0.4), n=1, amp=6)
    W.paper("S5paper", "ae_paper_div.png", (0.36, 0.48), loc=(350.25, 1.25, W.TABLE_TOP + 0.006),
            rot=(0, 0, D(-8)))
    fe = face_pt(W.SEAT_E, ES, W.SEAT_P)
    FX.say(None, "1919", x.f(0.12), anchor=(350.0, 1.4, 2.4), size=0.46, hold=40, tilt=-5, col="#E8302E")
    c, t, keys = cam_face(x, fe, [(1, c0, 28), (n, c1, 28)], frac=0.58)
    fill("S5fill", (350.0, -1.6, 2.8), (350.0, 2.0, 1.5), power=260)
    FX.aim_all()


def s06(x):  # von seiner Frau Mileva scheiden. — close: Mileva signs the paper, Einstein nods (gentle)
    indoor("LOC_parlour", "parlour")
    n = x.n
    c0, c1 = (351.45, -0.35, 2.0), (351.35, 0.05, 1.98)
    mil = seat_mil(W.SEAT_M, D(-12), "sad", W.SEAT_P, n, 7, changes=[(x.f(0.7), "neutral")])
    ein = seat_ein(W.SEAT_E, D(18), "sad", W.SEAT_P, n, 8)
    ein.pose(1, armL=(-58, 0, -6), armR=(-58, 0, 6))
    pn = W.pen("S6pen")
    hold(mil, pn, "R", loc=(0.0, -0.1, -0.86))
    EP.sign_paper(mil, 2, x.f(0.72), side="R")
    mil.pose(x.f(0.78), armR=(-40, 0, 4), neck=(-4, 0, -8))               # done: looks over to him
    mil.pose(1, armL=(-50, 0, -10))
    K.nod(ein, x.f(0.75), n=1, amp=7)
    W.paper("S6paper", "ae_paper_div.png", (0.36, 0.48), loc=(350.75, 1.45, W.TABLE_TOP + 0.006),
            rot=(0, 0, D(10)))
    fm = face_pt(W.SEAT_M, 0.98, W.SEAT_P)
    c, t, keys = cam_face(x, fm, [(1, c0, 30), (n, c1, 30)])
    fill("S6fill", (350.6, 0.2, 2.6), fm, power=220)
    FX.aim_all()


def s07(x):  # Sie braucht Geld für sich und — Zurich: Mileva counts coins in front of the BÄCKEREI, worried
    outdoor()
    n = x.n
    p = W.BAKERY_SPOT
    c0, c1 = (-15.95, 1.0, 1.85), (-16.0, 1.3, 1.83)
    fc = face_pt(p, 0.98)
    mil = EP.make_mileva(p, toward(p, c1, -10), face="worried")
    EP.act(mil, 1, n, seed=9, look=False, changes=[(x.f(0.62), "sad")])
    EP.count_coins(mil, 2, n)
    W.coins("S7coins", (0, 0, 0), n=4, coll=None)
    cn = bpy.data.objects.get("S7coins")
    hold(mil, cn, "L", loc=(0.0, -0.12, -0.8), rot=(D(62), 0, 0))
    loc = EP.make_local("S7loc", 1, (-11.8, 4.6, GZ), toward((-11.8, 4.6), (-20.0, 4.0)), face="smile")
    EP.act(loc, 1, n, seed=10, look=False, idle=False)
    loc.walk(1, n, (-11.8, 4.6, GZ), (-13.1, 4.5, GZ), step_frames=9)
    c, t, keys = cam_face(x, fc, [(1, c0, 28), (n, c1, 28)])
    clear(keys, p, "zurich")
    fill("S7fill", (-15.6, 2.2, 2.8), fc, power=170)
    FX.aim_all()


def s08(x):  # die zwei Söhne. Also macht — the boys walk up to her, she puts an arm round Eduard
    outdoor()
    n = x.n
    p = W.BAKERY_SPOT
    c0, c1 = (-15.5, 0.9, 1.75), (-15.6, 1.25, 1.73)
    fc = face_pt(p, 0.98)
    mil = EP.make_mileva(p, toward(p, c1, 6), face="sad")
    fa = x.f(0.45)
    EP.act(mil, 1, n, seed=11, changes=[(x.f(0.3), "smile")])
    e0, e1 = (-14.0, 4.15, GZ), (-15.35, 4.45, GZ)
    h0, h1 = (-13.5, 5.05, GZ), (-14.85, 5.2, GZ)
    edu = EP.make_edu(e0, 0.0, face="excited")
    hans = EP.make_hans(h0, 0.0, face="smile")
    EP.act(edu, 1, n, seed=12, look=False, idle=False)
    EP.act(hans, 1, n, seed=13, look=False, idle=False)
    edu.walk(1, fa, e0, e1, step_frames=7)
    hans.walk(1, fa + 3, h0, h1, step_frames=8)
    K.turn(edu, fa, fa + 8, LR(e0[:2], e1[:2]), toward(e1, c1, -20), loc=e1)
    K.turn(hans, fa + 3, fa + 11, LR(h0[:2], h1[:2]), toward(h1, c1, -14), loc=h1)
    EP.act(edu, fa + 8, n, seed=14, look=False)
    EP.act(hans, fa + 11, n, seed=15, look=False)
    EP.hug_side(mil, fa + 4, side="L", hold_to=n)
    edu.set_face(fa + 6, "laugh")
    c, t, keys = cam_face(x, fc, [(1, c0, 28), (n, c1, 28)])
    clear(keys, p, "zurich")
    clear(keys, e1, "zurich")
    fill("S8fill", (-15.2, 2.0, 2.8), fc, power=170)
    FX.aim_all()


def s09(x):  # er ihr ein seltsames Versprechen. — parlour: finger up, idea bulb, sly; Mileva curious
    indoor("LOC_parlour", "parlour")
    n = x.n
    p = (348.95, 0.25, GZ)
    c0, c1 = (348.55, -2.25, 1.95), (348.6, -1.9, 1.95)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, 22), face="thinking")
    fi = x.f(0.25)
    EP.act(ein, 1, n, seed=16, changes=[(fi, "sly")])
    EP.finger_up(ein, fi, side="R", hold_to=n)
    FX.idea_bulb(ein, fi + 2, hold_=n)
    mil = seat_mil(W.SEAT_M, D(-30), "curious", W.SEAT_P, n, 17, changes=[(x.f(0.7), "suspicious")])
    mil.pose(1, armL=(-56, 0, -6), armR=(-56, 0, 6))
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)], frac=0.58)
    clear(keys, p, "parlour")
    fill("S9fill", (349.4, -1.2, 2.8), fc, power=230)
    FX.aim_all()


def s10(x):  # Wenn er eines Tages den — close: Einstein thinking, the thought bubble with the medal pops
    indoor("LOC_parlour", "parlour")
    n = x.n
    p = (348.95, 0.25, GZ)
    c0, c1 = (349.15, -2.95, 1.95), (349.1, -2.6, 1.95)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, 14), face="thinking")
    fb = x.f(0.35)
    EP.act(ein, 1, n, seed=18, changes=[(fb + 6, "happy")])
    ein.pose(1, neck=(-8, 0, -10))                                         # eyes up to the bubble
    ein.pose(fb + 6, neck=(-10, 0, -14))
    EP.hands_hips(ein, 3)
    W.thought_bubble("S10bubble", (p[0] + 0.35, p[1] + 0.05, 2.95), fb, s=0.6)
    for k in range(3):
        b = C.sphere(f"S10puff{k}", 0.035 + 0.02 * k, (p[0] + 0.5 + k * 0.05, p[1] - 0.05, 2.2 + k * 0.1),
                     mat("#F6F2EA", rough=0.6, emit="#FFFFFF", emit_strength=0.2), None, segs=10)
        key_visible(b, 0, False)
        key_visible(b, max(1, fb - 6 + k * 2), True)
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)], frac=0.56)
    clear(keys, p, "parlour")
    fill("S10fill", (349.6, -1.8, 2.8), fc, power=230)
    FX.aim_all()


def s11(x):  # Nobelpreis gewinnt, den wichtigsten Preis der — the medal on its pedestal, Einstein beams
    indoor("LOC_hall", "hall")
    n = x.n
    p = (399.55, 7.5, GZ)
    c0, c1 = (400.45, 3.2, 2.0), (400.3, 3.65, 2.0)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, -6), face="excited")
    EP.act(ein, 1, n, seed=19, changes=[(x.f(0.5), "happy")])
    ein.pose(1, armL=(-20, 0, 6))
    ein.pose(6, armL=(-74, 0, 40))                                         # presents the medal (open hand)
    ein.pose(n, armL=(-78, 0, 42))
    root, piv = W.nobel_medal("S11medal", (400.75, 6.3, W.BENCH_H + 0.06), 0.0)
    key(piv, 1, rot=(0, 0, D(-12)))
    key(piv, n + 20, rot=(0, 0, D(14)))
    for k, f in enumerate((2, x.f(0.4), x.f(0.75))):
        FX.sparkles((400.75, 6.1, W.BENCH_H + 1.12), f, n=10, spread=0.5, color="#FFF2B0", seed=20 + k, dur=16,
                    size=0.045)
    sts = students("S11st", 2, n, seed=4, spots=[(392.8, 4.6, 0.9), (407.2, 4.2, 0.9)])
    K.clap(sts, 4, n)
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)], pan=-11)
    clear(keys, p, "hall")
    fill("S11fill", (400.9, 4.2, 3.0), fc, power=230)
    FX.aim_all()


def s12(x):  # Wissenschaft, bekommt sie das ganze Preisgeld. — the note slides across the table to Mileva
    indoor("LOC_parlour", "parlour")
    n = x.n
    p = (349.0, 0.5, GZ)
    c0, c1 = (349.95, -1.7, 2.15), (349.95, -1.35, 2.12)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, 32), face="sly")
    fs = x.f(0.15)
    fe = x.f(0.5)
    EP.act(ein, 1, n, seed=21, changes=[(fe + 4, "smile")])
    ein.pose(1, armL=(-30, 0, 10))
    ein.pose(fs, armL=(-62, 0, 35))                                        # hand on the note
    ein.pose(fe, armL=(-72, 0, 60))                                        # slides it over to her
    ein.pose(fe + 8, armL=(-24, 0, 8))
    nt = W.paper("S12note", "ae_note.png", (0.42, 0.3), loc=(349.75, 0.9, W.TABLE_TOP + 0.006), rot=(0, 0, D(5)))
    key(nt, 1, loc=(349.75, 0.9, W.TABLE_TOP + 0.006))
    key(nt, fs, loc=(349.75, 0.9, W.TABLE_TOP + 0.006))
    key(nt, fe, loc=(350.45, 1.3, W.TABLE_TOP + 0.006), rot=(0, 0, D(-10)))
    mil = seat_mil(W.SEAT_M, D(-25), "curious", W.SEAT_P, n, 22,
                   changes=[(x.fw("Preisgeld", d=0.72) - 6, "shock"), (x.fw("Preisgeld", d=0.72) + 6, "laugh")])
    mil.pose(1, armL=(-56, 0, -6), armR=(-56, 0, 6))
    FX.sparkles((350.45, 1.3, W.TABLE_TOP + 0.1), x.fw("Preisgeld", d=0.75), n=12, spread=0.3, color="#FFF2B0",
                seed=22, dur=18, size=0.04)
    c, t, keys = cam_face(x, fc, [(1, c0, 28), (n, c1, 28)])
    clear(keys, p, "parlour")
    fill("S12fill", (350.2, -0.8, 2.9), (350.0, 1.2, 1.5), power=250)
    FX.aim_all()


def s13(x):  # Dabei hat er den Preis noch gar nicht. — study: pats his empty pockets, shrugs, sly grin
    indoor("LOC_study", "study")
    n = x.n
    p = (300.9, 1.2, GZ)
    c0, c1 = (300.45, -2.0, 1.95), (300.55, -1.6, 1.95)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, 10), face="curious")
    fsh = x.f(0.58)
    EP.act(ein, 1, n, seed=23, changes=[(x.f(0.3), "worried"), (fsh, "sly")])
    EP.pat_pockets(ein, 2, fsh - 6)
    ein.pose(4, neck=(14, 0, 0))                                           # looks down at the pockets
    ein.pose(fsh - 6, neck=(10, 0, 0))
    EP.shrug(ein, fsh, hold_=n - fsh)
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)])
    clear(keys, p, "study")
    fill("S13fill", (301.2, -1.0, 2.8), fc, power=230)
    FX.aim_all()


def s14(x):  # Warum ist er so sicher? — parlour: Mileva, arms crossed, suspicious; the boys peek at the back
    indoor("LOC_parlour", "parlour")
    n = x.n
    p = (351.3, 0.35, GZ)
    c0, c1 = (350.85, -2.05, 1.8), (350.9, -1.7, 1.8)
    fc = face_pt(p, 0.98)
    mil = EP.make_mileva(p, toward(p, c1, -12), face="suspicious")
    EP.act(mil, 1, n, seed=24, changes=[(x.f(0.65), "curious")])
    EP.arms_crossed(mil, 3)
    mil.pose(x.f(0.4), neck=(0, 10, -6))                                   # tilts her head
    FX.say(None, "?", x.f(0.25), anchor=(p[0] + 0.25, p[1] - 0.2, 2.45), size=0.32, hold=30, tilt=8,
           col="#8A2BE2")
    hp, ep_ = (347.6, 3.7, GZ), (348.25, 3.95, GZ)
    hans = EP.make_hans(hp, toward(hp, c1, 10), face="curious")
    edu = EP.make_edu(ep_, toward(ep_, c1, 5), face="curious")
    EP.act(hans, 1, n, seed=25)
    EP.act(edu, 1, n, seed=26)
    key(hans.hips, 1, rot=(0, D(-10), 0))                                  # leaning in to listen
    key(edu.hips, 1, rot=(0, D(8), 0))
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)])
    clear(keys, p, "parlour")
    fill("S14fill", (351.6, -1.0, 2.7), fc, power=220)
    FX.aim_all()


def s15(x):  # Er wurde schon oft dafür vorgeschlagen. — the postman drops a pile of letters on the desk
    indoor("LOC_study", "study")
    n = x.n
    c0, c1 = (301.25, 0.15, 1.9), (301.3, 0.5, 1.88)
    fe = face_pt(W.DESK_CHAIR, ES, W.SEAT_H)
    fd = x.f(0.55)
    ein = seat_ein(W.DESK_CHAIR, 0.0, "neutral", W.SEAT_H, n, 27, changes=[(fd + 1, "surprised")])
    ein.pose(1, armL=(-60, 0, -6), armR=(-64, 0, 8))                      # writing
    ein.pose(fd + 2, armL=(-40, 0, 20), armR=(-40, 0, -20), neck=(-6, 0, 10))
    q0, q1 = (304.9, 1.3, GZ), (303.45, 3.05, GZ)
    post = EP.make_postman(q0, 0.0, face="smile")
    EP.act(post, 1, n, seed=28, look=False, idle=False)
    post.walk(1, fd - 8, q0, q1, step_frames=9)
    K.turn(post, fd - 8, fd - 2, LR(q0[:2], q1[:2]), toward(q1, (301.95, 2.45), 0), loc=q1)
    carried = W.letter_stack("S15carried", (0, 0, 0), n=7, seed=3)
    hold(post, carried, "L", loc=(0.0, -0.2, -0.78), rot=(D(70), 0, 0))
    carry_walk(post, "L", 1, fd - 8, arm=(-70, 0, -18))
    carry_walk(post, "R", 1, fd - 8, arm=(-70, 0, 18))
    post.pose(fd - 1, armL=(-82, 0, -10), armR=(-82, 0, 10))
    post.pose(fd + 6, armL=(-12, 0, 4), armR=(-12, 0, -4))
    key_visible(carried, 0, True)
    for o in [carried] + list(carried.children_recursive):
        key_visible(o, fd, False)
    pile = W.letter_stack("S15pile", PILE, n=9, seed=4)
    for o in [pile] + list(pile.children_recursive):
        key_visible(o, 0, False)
        key_visible(o, fd, True)
    key(pile, fd, loc=(PILE[0], PILE[1], PILE[2] + 0.12))
    key(pile, fd + 3, loc=PILE)
    key(pile, fd + 5, loc=(PILE[0], PILE[1], PILE[2] + 0.015))
    key(pile, fd + 7, loc=PILE)
    FX.puff((PILE[0], PILE[1] - 0.1, PILE[2] + 0.05), fd + 1, n=4, color="#F4EEDC", seed=5, size=0.03)
    c, t, keys = cam_face(x, fe, [(1, c0, 28), (n, c1, 28)])
    clear(keys, W.DESK_CHAIR, "study")
    fill("S15fill", (301.9, 0.9, 2.8), fe, power=230)
    FX.aim_all()


def s16(x):  # vorgeschlagen. Drei Jahre später — he stands behind the pile, proudly shows the nomination
    indoor("LOC_study", "study")
    n = x.n
    p = (301.35, 3.55, GZ)
    c0, c1 = (301.65, 0.75, 1.85), (301.6, 1.1, 1.85)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, 6), face="surprised")
    EP.act(ein, 1, n, seed=29, look=False, changes=[(x.f(0.3), "proud")])
    nom = W.held_paper("S16nom", "ae_nomination.png", (0.39, 0.52))
    two_hand_sheet(ein, nom, 1, flip=False, dz=0.46, dy=-0.55)
    ein.pose(n, armL=(-60, 0, -16), armR=(-60, 0, 16), neck=(-4, 0, 6))
    K.hide("ae_st_chair")                                                  # he stands where the chair was
    W.letter_stack("S16pile", PILE, n=9, seed=4)
    W.letter_stack("S16pile2", (300.85, 2.35, W.DESK_TOP + 0.03), n=7, seed=8)
    falling_letters("S16fall", [(302.0, 2.45), (300.9, 2.35), (302.3, 2.7), (300.6, 2.6), (301.75, 2.3)],
                    [3, 9, 15, 21, 27], W.DESK_TOP + 0.15, seed=6)
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)])
    clear(keys, p, "study")
    fill("S16fill", (302.0, 1.4, 2.8), fc, power=230)
    FX.aim_all()


def s17(x):  # ist Einstein auf einer Schiffsreise — drone fly-in onto the liner, "1922"
    at_sea()
    n = x.n
    p = W.EIN_RAIL
    ein = EP.make_einstein(p, D(70), face="happy")
    EP.act(ein, 1, n, seed=30)
    for k, (dy, kk) in enumerate(((3.4, 0), (-2.6, 1))):
        pp = (SX + 6.6, p[1] + dy, SGZ)
        v = EP.make_passenger(f"S17p{k}", kk, pp, D(90), face="smile")
        EP.act(v, 1, n, seed=31 + k)
    K.smoke((SX, -8.6, W.DECK_Z + 15.2), 1, n + 30, n=7, color="#B8B4AC", seed=2, size=2.2, rise=9.0, alpha=0.45)
    K.smoke((SX, 5.4, W.DECK_Z + 15.2), 1, n + 30, n=7, color="#B8B4AC", seed=3, size=2.2, rise=9.0, alpha=0.45)
    keys = [(1, (SX + 40.0, -64.0, 19.0), (SX + 2.0, 4.0, 9.0), 26),
            (0.55, (SX + 27.0, -38.0, 12.5), (SX + 4.0, 3.0, 7.5), 27),
            (n, (SX + 17.5, -20.0, 9.0), (SX + 6.0, 2.0, 6.6), 28)]
    c, t = cam(x, keys, ease=False, hh=0.01)
    FX.say(None, "1922", x.f(0.22), anchor=(SX + 4.0, 8.0, 19.0), size=4.5, hold=40, tilt=-5, col="#E8302E")
    FX.aim_all()


def s18(x):  # nach Japan, als die Nachricht kommt. — Einstein at the railing; the telegram boy runs up
    at_sea()
    n = x.n
    p = W.EIN_RAIL
    c0, c1 = (SX + 9.75, 4.6, W.DECK_Z + 1.9), (SX + 9.6, 4.2, W.DECK_Z + 1.9)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, -30), face="happy")
    fl = x.f(0.62)
    EP.act(ein, 1, n, seed=32, changes=[(fl, "curious")])
    ein.pose(1, armL=(-34, 0, -24), armR=(-34, 0, 24))                    # hands on the rail
    ein.pose(fl, armL=(-20, 0, 6), armR=(-34, 0, 24), neck=(0, 0, -30))    # turns his head to the shout
    b0, b1 = (SX + 7.1, -8.0, SGZ), (SX + 7.1, -0.9, SGZ)
    boy = EP.make_telegram_boy(b0, 0.0, face="excited")
    EP.act(boy, 1, n, seed=33, look=False, idle=False)
    EP.run_to(boy, 1, n, b0, b1, step=6)
    tg = W.held_paper("S18tele", "ae_telegram.png", (0.4, 0.3))
    hold(boy, tg, "R", loc=(0.0, -0.06, -0.84), rot=(D(150), 0, 0))
    carry_walk(boy, "R", 1, n, arm=(-150, 0, -26))                         # waves it beside his head
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)])
    clear(keys, p, "ship")
    fill("S18fill", (SX + 9.2, 3.0, W.DECK_Z + 2.6), fc, power=180)
    FX.aim_all()


def s19(x):  # Er hat gewonnen. Aber nicht — he reads the telegram, surprised, turns it to us: GEWONNEN!
    at_sea()
    n = x.n
    p = W.EIN_RAIL
    c0, c1 = (SX + 9.35, 3.55, W.DECK_Z + 1.9), (SX + 9.2, 3.25, W.DECK_Z + 1.88)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, -8), face="curious")
    fg = x.fw("gewonnen", d=0.4)
    fsw = fg + 4
    EP.act(ein, 1, n, seed=34, look=False, changes=[(fg - 8, "surprised"), (fsw + 4, "happy")])
    tg = W.held_paper("S19tele", "ae_telegram.png", (0.56, 0.42))
    two_hand_sheet(ein, tg, 1, flip=True, dz=0.44, dy=-0.55)
    key(tg, fsw, rot=(0, 0, D(180)))
    key(tg, fsw + 7, rot=(0, 0, 0))                                        # turns the telegram round to us
    ein.pose(fsw, neck=(10, 0, 0))
    ein.pose(fsw + 7, neck=(-6, 0, 4))
    EP.jump(ein, fsw + 10, h=0.08)
    FX.sparkles((p[0] - 0.4, p[1] - 0.3, p[2] + 1.4), fsw + 6, n=14, spread=0.5, color="#FFF2B0", seed=34, dur=18,
                size=0.045)
    ps = []
    for k, (pp, kk) in enumerate((((SX + 6.4, 4.4, SGZ), 0), ((SX + 5.85, 5.15, SGZ), 1))):
        v = EP.make_passenger(f"S19p{k}", kk, pp, toward(pp, c1, 0), face="excited")
        EP.act(v, 1, n, seed=35 + k, changes=[(fsw + 4, "laugh")])
        ps.append(v)
    K.clap(ps, fsw, n)
    boy = EP.make_telegram_boy((SX + 7.1, -0.4, SGZ), toward((SX + 7.1, -0.4), c1, 10), face="excited")
    EP.act(boy, 1, n, seed=37)
    EP.jump(boy, fsw + 6, h=0.15)
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)])
    clear(keys, p, "ship")
    fill("S19fill", (SX + 9.0, 2.4, W.DECK_Z + 2.6), fc, power=180)
    FX.aim_all()


def s20(x):  # für seine berühmte Relativitätstheorie — hall: he presents the relativity panel
    indoor("LOC_hall", "hall")
    n = x.n
    p = (401.55, 7.7, GZ)
    c0, c1 = (401.05, 2.6, 2.2), (401.0, 2.95, 2.2)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, -16), face="proud")
    EP.act(ein, 1, n, seed=38, changes=[(x.f(0.6), "smile")])
    ein.pose(1, armL=(-20, 0, 6))
    ein.pose(6, armL=(-96, 0, 60), neck=(0, 0, -10))                      # open hand towards the panel
    ein.pose(n, armL=(-100, 0, 62), neck=(-4, 0, 6))
    FX.sparkles((W.PANELS["rel"] - 0.6, W.BOARD_Y - 0.15, W.PANEL_Z + 0.3), x.f(0.3), n=10, spread=0.7,
                color="#F2F6FF", seed=38, dur=18, size=0.04)
    c, t, keys = cam_face(x, fc, [(1, c0, 28), (n, c1, 28)], frac=0.6, pan=-12)
    clear(keys, p, "hall")
    fill("S20fill", (402.6, 4.4, 3.0), fc, power=230)
    FX.aim_all()


def s21(x):  # über Zeit und Raum, sondern — a chalk cross wipes gently over it, he shrugs with a smile
    indoor("LOC_hall", "hall")
    n = x.n
    p = (401.55, 7.7, GZ)
    c0, c1 = (401.6, 3.85, 2.0), (401.6, 4.2, 2.0)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, -12), face="smile")
    fx_ = x.f(0.2)
    EP.act(ein, 1, n, seed=39, changes=[(fx_ + 14, "sly")])
    ein.pose(1, neck=(-4, 0, -24))                                        # glances back at the board
    ein.pose(fx_ + 10, neck=(0, 0, 4))
    W.board_cross("S21cross", fx_, dur=12)
    EP.shrug(ein, fx_ + 14, hold_=n - fx_ - 14)
    c, t, keys = cam_face(x, fc, [(1, c0, 28), (n, c1, 28)], pan=-11)
    clear(keys, p, "hall")
    fill("S21fill", (402.6, 5.4, 3.0), fc, power=220)
    FX.aim_all()


def s22(x):  # für eine Entdeckung über das Licht. — the beam hits the metal plate, sparks; he points, excited
    indoor("LOC_hall", "hall")
    n = x.n
    p = (404.35, 8.0, GZ)
    c0, c1 = (403.7, 4.45, 1.95), (403.75, 4.8, 1.95)
    fc = face_pt(p, ES)
    fo = x.f(0.22)
    ein = EP.make_einstein(p, toward(p, c1, -10), face="curious")
    EP.act(ein, 1, n, seed=40, changes=[(fo + 3, "surprised"), (fo + 14, "excited")])
    EP.point_at(ein, fo + 8, side="L", up=-20, out=30, hold_to=n)
    hit = W.light_beam("S22beam", fo)
    for k, f in enumerate(range(fo + 2, n + 1, 9)):
        FX.sparkles(hit, f, n=8, spread=0.18, color=("#FFF4A0", "#BFE6FF")[k % 2], seed=40 + k, dur=8, size=0.03)
    FX.sparkles((p[0], p[1] - 0.3, 2.7), fo + 14, n=10, spread=0.4, color="#FFF2B0", seed=49, dur=16, size=0.04)
    c, t, keys = cam_face(x, fc, [(1, c0, 28), (n, c1, 28)])
    fill("S22fill", (403.4, 5.6, 2.9), fc, power=220)
    FX.aim_all()


def s23(x):  # Und das Geld? Das bekommt — the bank messenger walks from the BANK with the money bag
    outdoor()
    n = x.n
    q0, q1 = (22.0, 4.35, GZ), (20.55, 3.05, GZ)
    c0, c1 = (18.9, -0.35, 1.8), (18.95, 0.0, 1.8)
    fc = face_pt(q1, 1.02)
    b = EP.make_bank_messenger(q0, 0.0, face="smile")
    EP.act(b, 1, n, seed=41, look=False, idle=False)
    b.walk(1, n, q0, q1, step_frames=9)
    bag = W.money_bag("S23bag", s=1.0)
    hold(b, bag, "L", loc=(0.0, -0.05, -0.82), rot=(0, 0, D(20)))
    carry_walk(b, "L", 1, n, arm=(-16, 0, 10))
    FX.sparkles((q1[0] + 0.3, q1[1] - 0.4, 0.75), x.fw("Geld", d=0.35), n=10, spread=0.4, color="#FFF2B0", seed=41,
                dur=16, size=0.04)
    loc = EP.make_local("S23loc", 0, (13.6, 4.9, GZ), toward((13.6, 4.9), c1, 30), face="curious")
    EP.act(loc, 1, n, seed=42)
    c, t, keys = cam_face(x, fc, [(1, c0, 28, face_pt(q0, 1.02)), (n, c1, 28)])
    clear(keys, q1, "zurich")
    clear(keys, q0, "zurich")
    K.hide("ae_tram")
    fill("S23fill", (19.6, 0.9, 2.8), fc, power=170)
    FX.aim_all()


def s24(x):  # Mileva, genau wie versprochen. — at her door: he hands her the bag, she beams, the boys cheer
    outdoor()
    n = x.n
    p = W.MIL_SPOT
    c0, c1 = (0.1, 1.45, 1.8), (0.15, 1.8, 1.78)
    fc = face_pt(p, 0.98)
    fh = x.f(0.35)
    mil = EP.make_mileva(p, toward(p, c1, 28), face="surprised")
    EP.act(mil, 1, n, seed=43, changes=[(fh - 4, "smile"), (fh + 8, "laugh")])
    bp = (1.7, 5.25, GZ)
    b = EP.make_bank_messenger(bp, toward(bp, p, -38), face="smile")
    EP.act(b, 1, n, seed=44)
    bag0 = W.money_bag("S24bag0", s=1.0)
    hold(b, bag0, "R", loc=(0.0, -0.05, -0.82), rot=(D(60), 0, D(-40)))
    EP.hold_out(b, 3, side="R", ang=-60, hold_to=fh, inward=10)
    b.pose(fh + 6, armR=(-14, 0, -4))
    K.nod(b, fh + 8, n=1, amp=8)
    for o in [bag0] + list(bag0.children_recursive):
        key_visible(o, 0, True)
        key_visible(o, fh, False)
    bag1 = W.money_bag("S24bag1", s=1.0)
    bag1.parent = mil.hips
    bag1.location = (0.0, -0.45 * mil.s, 0.42 * mil.s)
    bag1.rotation_euler = (0, 0, D(-20))
    for o in [bag1] + list(bag1.children_recursive):
        key_visible(o, 0, False)
        key_visible(o, fh, True)
    mil.pose(fh - 4, armL=(-50, 0, -10), armR=(-50, 0, 10))
    mil.pose(fh, armL=(-66, 0, -26), armR=(-66, 0, 26))                  # hugs the bag to her chest
    mil.pose(n, armL=(-68, 0, -28), armR=(-68, 0, 28))
    e, h = (-0.75, 4.75, GZ), (-1.45, 5.05, GZ)
    edu = EP.make_edu(e, toward(e, c1, 8), face="excited")
    hans = EP.make_hans(h, toward(h, c1, 12), face="smile")
    EP.act(edu, 1, fh + 6, seed=45)
    EP.act(hans, 1, n, seed=46, changes=[(fh + 8, "laugh")])
    K.cheer([edu], fh + 6, n + 10)
    FX.sparkles((p[0] + 0.1, p[1] - 0.5, 1.3), fh + 2, n=14, spread=0.45, color="#FFF2B0", seed=46, dur=18,
                size=0.045)
    c, t, keys = cam_face(x, fc, [(1, c0, 28), (n, c1, 28)])
    clear(keys, p, "zurich")
    clear(keys, e, "zurich")
    fill("S24fill", (0.9, 2.4, 2.8), fc, power=170)
    FX.aim_all()


def end_ein(x, p, cam1, face, seed, changes=(), deg=-8):
    ein = EP.make_einstein(p, toward(p, cam1, deg), face=face)
    EP.act(ein, 1, x.n, seed=seed, changes=changes)
    return ein


def s25(x):  # Was an dieser Theorie so — hall: Einstein thinking at E = mc2, taps the board
    indoor("LOC_hall", "hall")
    n = x.n
    p = (401.95, 7.75, GZ)
    c0, c1 = (401.25, 3.85, 2.05), (401.3, 4.2, 2.05)
    fc = face_pt(p, ES)
    ein = end_ein(x, p, c1, "thinking", 47, changes=[(x.f(0.6), "curious")], deg=-22)
    chalk(ein, "S25chalk", "R")
    ein.pose(1, armR=(-40, 0, -30))
    EP.tap_board(ein, x.f(0.3), side="R")
    ein.pose(x.f(0.3) + 14, armR=(-40, 0, -30))
    ein.pose(x.f(0.25), neck=(-8, 0, -18))
    FX.sparkles((400.0, W.BOARD_Y - 0.15, W.PANEL_Z), x.f(0.35), n=10, spread=0.8, color="#F2F6FF", seed=47,
                dur=18, size=0.04)
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)])
    clear(keys, p, "hall")
    fill("S25fill", (401.8, 4.8, 3.0), fc, power=220)
    FX.aim_all()


def s26(x):  # besonders ist, hörst du in unserer — he turns to us and points at the viewer
    indoor("LOC_hall", "hall")
    n = x.n
    p = (401.0, 7.6, GZ)
    c0, c1 = (400.55, 4.75, 1.95), (400.6, 5.1, 1.95)
    fc = face_pt(p, ES)
    ein = EP.make_einstein(p, toward(p, c1, -35), face="curious")
    ft = x.f(0.2)
    EP.act(ein, 1, n, seed=48, look=False, changes=[(ft + 4, "smile"), (x.fw("hörst", d=0.5), "excited")])
    K.turn(ein, ft, ft + 9, toward(p, c1, -35), toward(p, c1, 4), loc=p)
    EP.point_at(ein, x.fw("hörst", d=0.5), side="R", up=4, out=-6, hold_to=n)
    c, t, keys = cam_face(x, fc, [(1, c0, 32), (n, c1, 32)])
    fill("S26fill", (401.2, 5.4, 2.8), fc, power=220)
    FX.aim_all()


def s27(x):  # Folge über Albert Einstein, — he holds the golden medal up beside his face, proud
    indoor("LOC_hall", "hall")
    n = x.n
    p = (400.3, 7.55, GZ)
    c0, c1 = (400.25, 4.55, 1.95), (400.3, 4.9, 1.95)
    fc = face_pt(p, ES)
    ein = end_ein(x, p, c1, "proud", 50, changes=[(x.f(0.55), "happy")], deg=6)
    md = W.medal_disc("S27medal", s=0.6)
    hold(ein, md, "L", loc=(0.0, -0.06, -0.86), rot=(D(40), 0, D(10)))
    md.rotation_mode = "ZYX"                                              # undo the arm: X first, then Z
    ein.pose(1, armL=(-40, 0, -10))
    ein.pose(5, armL=(-72, 0, -24))                                        # shows it in front of his chest
    ein.pose(n, armL=(-74, 0, -25))
    key(md, 1, rot=(D(40), 0, D(10)))
    key(md, 5, rot=(D(72), 0, D(24)))
    key(md, n, rot=(D(74), 0, D(25)))
    for k, f in enumerate((6, x.f(0.5), x.f(0.85))):
        FX.sparkles((p[0] + 0.3, p[1] - 0.75, 1.3), f, n=10, spread=0.3, color="#FFF2B0", seed=50 + k, dur=14,
                    size=0.04)
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)])
    fill("S27fill", (400.6, 5.4, 2.8), fc, power=220)
    FX.aim_all()


def s28(x):  # Link in der Bio. — wink + points down at the link
    indoor("LOC_hall", "hall")
    n = x.n
    p = (400.3, 7.55, GZ)
    c0, c1 = (400.4, 4.85, 1.95), (400.35, 5.2, 1.93)
    fc = face_pt(p, ES)
    fl = x.fw("Link", d=0.15)
    ein = end_ein(x, p, c1, "smile", 53, changes=[(fl + 12, "happy")], deg=-4)
    EP.wink(ein, fl)
    EP.point_at(ein, fl + 2, side="R", up=-42, out=-8, hold_to=n)
    FX.sparkles((p[0] - 0.4, p[1] - 0.6, 1.1), fl + 6, n=10, spread=0.35, color="#FFF2B0", seed=53, dur=16,
                size=0.04)
    c, t, keys = cam_face(x, fc, [(1, c0, 30), (n, c1, 30)])
    fill("S28fill", (400.9, 5.4, 2.8), fc, power=220)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19,
                   s20, s21, s22, s23, s24, s25, s26, s27, s28], no_stop_cut=True)
