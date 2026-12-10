"""01-caesar: "Caesar und die Piraten" (45 s Short, world caesar_pirates, prefix cp_).

Shot  Text                                   What happens
 1  Nur ein Prozent der Leute                fly-in over the sea onto the merchant ship, Caesar proud at the bow, "1 %"
 2  weiß das über Julius Caesar.             closer: he flips a coin, catches it, hand on the chest
 3  Denn als junger Mann                     Caesar lounging on deck eating grapes, the companions haul the ropes
 4  segelt er übers Mittelmeer,              wide low shot from the water: the ship sails east, Caesar waves
 5  und Piraten überfallen sein Schiff.      the galley comes alongside, two pirates swing over on ropes
 6  Sie wollen Lösegeld.                     the captain rubs his fingers ("GELD!") in front of a bored Caesar
 7  Zwanzig Talente Silber, das              the captain shows ten fingers twice, "20" pops
 8  ist über eine halbe Tonne.               two pirates fail to lift a silver chest, "500 KG"
 9  Aber Caesar lacht nur.                   on the galley: Caesar laughs out loud, the pirates frown
10  Er sagt, er sei                          Caesar, hand on the chest, talking
11  viel mehr wert, und                      he pushes the captain's hands down, shakes his head
12  verlangt, dass sie fünfzig fordern.      he shows five fingers, "50" pops in gold, the captain is shocked
13  Seine Begleiter holen das Silber,        the companions row away, Caesar waves from the beach
14  und Caesar bleibt fast                   Caesar sits bored on a rock while the pirates work
15  vierzig Tage allein bei den Piraten.     tally marks fill the hut wall (time-lapse sun), counter 15 -> 40
16  Dann wird es seltsam.                    the pirates at the fire turn their heads, suspicious (push-in)
17  Er spielt mit ihnen,                     dice on a crate: Caesar wins, the pirates groan
18  schreibt Gedichte,                       Caesar reads a poem from the rock, the pirates yawn and sleep
19  und wenn er schlafen will,               night: Caesar on his mat, pirates drumming; he sits up and points
20  befiehlt er ihnen, leise zu sein.        night: "PSST!", the pirates freeze
21  Und immer wieder                         golden: Caesar wags his finger, laughing
22  sagt er lachend, dass                    Caesar on a barrel points at one pirate after the other
23  er sie alle bestrafen wird.              close: smirk -> determined, fist in the palm, "ALLE!"
24  Die Piraten finden das witzig.           the pirates roar with laughter, one falls off his log
25  Ein Fehler. Denn                         fast push-in on Caesar's face
26  kaum ist er frei,                        the beach: silver chests, Caesar walks to the boat waving, pirates wave
27  holt er sich Schiffe,                    Roman warships race north, Caesar at the bow pointing
28  fängt die ganze Bande                    the pirates tied in a row on the beach, Caesar inspects them
29  und nimmt sich sein Silber zurück.       Caesar lifts a silver chest over his head, sparkles, legionaries cheer
30  Wie aus diesem frechen                   on a Roman ship's bow, the harbour town behind him
31  jungen Mann der                          he steps onto the quay, citizens cheer, petals
32  mächtigste Mann Roms wurde, hörst du     on the plaza, the crowd cheers, the temple behind him
33  in unserer Folge über das                at the top of the temple steps, arms up, crane up over the city
34  alte Rom, Link in der Bio.               close: Caesar points down to the link, smirk, nod
"""
import math
import os

import bpy

from lib import core as C
from lib import fx as FX
from lib import kit as K
from lib import caesar_people as CP
from lib import caesar_pirates as W
from lib.core import key, smooth, linear
from lib.rig import face, hold, hold_up

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
V = K.Video(HERE)
Ctx = K.ctx_class(V)
STILL_AT = {1: 0.95, 2: 0.45, 3: 0.6, 4: 0.6, 5: 0.6, 6: 0.6, 7: 0.75, 8: 0.45, 9: 0.6, 10: 0.6, 11: 0.6,
            12: 0.75, 13: 0.6, 14: 0.6, 15: 0.85, 16: 0.8, 17: 0.75, 18: 0.6, 19: 0.8, 20: 0.6, 21: 0.6, 22: 0.6,
            23: 0.7, 24: 0.6, 25: 0.9, 26: 0.7, 27: 0.7, 28: 0.7, 29: 0.8, 30: 0.6, 31: 0.6, 32: 0.6, 33: 0.5,
            34: 0.5}
CHECK_OK = {}
LR = C.look_rot
NORTH, SOUTH, EAST, WEST = D(180), 0.0, D(90), D(-90)

GZ, BZ, CZ = W.GZ, W.BZ, W.CAMP_Z
MX, MY = W.MERCH_SEA[0], W.MERCH_SEA[1]
MDECK = W.SHIPS["merchant"][2]                 # merchant deck (local z); feet at MDECK + 0.02
MF = MDECK + 0.02
GX, GY = W.PIRATE_DOCK[0], W.PIRATE_DOCK[1]
GDECK = W.SHIPS["pirate"][2]
GF = GDECK + 0.02
RDECK = W.SHIPS["roman"][2]
RF = RDECK + 0.02
TZ = W.TOWN_Z + 0.02                           # feet on the quay / plaza


def POST_ENGINE(sc, quality):
    """Render settings of this video, applied after core.set_engine (more samples in hq, fast GI)."""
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
    ("Nur ein", 0.0),              # 1  fly-in onto the merchant ship
    ("weiß das", -0.15),           # 2  coin flip
    ("Denn als", -0.3),            # 3  grapes on deck
    ("segelt er", -0.2),           # 4  the ship sails past
    ("und Piraten", -0.15),        # 5  pirates swing over
    ("Sie wollen", -0.4),          # 6  money rub
    ("Zwanzig Talente", -0.2),     # 7  "20"
    ("ist über", -0.1),            # 8  "500 KG"
    ("Aber Caesar", -0.35),        # 9  Caesar laughs
    ("Er sagt", -0.3),             # 10 hand on chest
    ("viel mehr wert", -0.1),      # 11 pushes the hands down
    ("verlangt dass", -0.1),       # 12 "50"
    ("Seine Begleiter", -0.4),     # 13 the rowboat leaves
    ("und Caesar bleibt", -0.15),  # 14 bored on the rock
    ("vierzig Tage", -0.1),        # 15 tally marks
    ("Dann wird", -0.3),           # 16 heads turn
    ("Er spielt", -0.25),          # 17 dice
    ("schreibt Gedichte", -0.15),  # 18 poem
    ("schlafen will", -0.3),       # 19 night, mat
    ("ihnen leise", -0.1),         # 20 PSST
    ("Und immer", -0.2),           # 21 finger wag
    ("sagt er lachend", 0.0),      # 22 pointing from the barrel
    ("er sie alle", 0.0),          # 23 ALLE!
    ("Die Piraten finden", -0.3),  # 24 the pirates laugh
    ("Ein Fehler", -0.45),         # 25 push-in
    ("kaum ist er", -0.1),         # 26 free
    ("holt er sich", -0.1),        # 27 warships
    ("fängt die", -0.1),           # 28 tied pirates
    ("und nimmt", -0.1),           # 29 the silver back
    ("Wie aus", -0.35),            # 30 ship to the town
    ("jungen Mann", -0.1),         # 31 quay
    ("Mann Roms", -0.1),           # 32 plaza
    ("in unserer", -0.1),          # 33 temple, crane up
    ("alte Rom", -0.1),            # 34 points down
]


# ------------------------------------------------------------------------------ helpers
def setup(m="day"):
    W.mood(m)
    K.only(W.LOC)


def lerp(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def mw(x, y, z):
    """World point above the merchant ship's local deck point (ship at its home spot, heading south)."""
    return (MX + x, MY + y, z)


def gw(x, y, z):
    """World point above the pirate galley's local deck point (moored at the jetty, heading south)."""
    return (GX + x, GY + y, z)


def caesar(face_="smirk", loc=(0.0, 0.0, 0.0), rz=SOUTH):
    return CP.make_caesar(loc, rz, face=face_)


def capt(face_="neutral", loc=(0.0, 0.0, 0.0), rz=SOUTH, weapon=None):
    return CP.make_pirate("Capt", 0, loc, rz, face=face_, weapon=weapon)


def pirate(k, face_="neutral", loc=(0.0, 0.0, 0.0), rz=SOUTH, weapon=None, name=None):
    return CP.make_pirate(name or f"Pir{k}", k, loc, rz, face=face_, weapon=weapon)


def turn_head(ch, f, pt, rz_body, limit=75):
    """Neck turn so that the face looks at the point pt (x, y), within +-limit degrees."""
    a = LR(tuple(ch.root.location)[:2], pt) - rz_body
    a = (a + math.pi) % (2 * math.pi) - math.pi
    a = max(-D(limit), min(D(limit), a))
    ch.pose(f, neck=(0, 0, math.degrees(a)))


def haul(ch, f0, f1, period=10, seed=0):
    """Hauling a rope hand over hand above the head."""
    f, k = f0 + seed % 4, 0
    while f < f1 + 25:
        up, dn = (-168, 0, 6), (-118, 0, 10)
        ch.pose(f, armL=up if k % 2 else dn, armR=(dn[0], 0, -dn[2]) if k % 2 else (up[0], 0, -up[2]))
        key(ch.hips, f, loc=(0, 0, 0.72 * ch.s - (0.03 * ch.s if k % 2 else 0)))
        k += 1
        f += period // 2


def rope_to_hands(name, ship, p_top, p_hand):
    """A rope from the yard down to a hauling sailor's hands (bob local coordinates)."""
    _r, bob = W.ship_parts(ship)
    from lib import props as PR
    PR.tube(name, p_top, p_hand, 0.025, C.mat("#5A4A32", rough=0.9), bob, None, verts=5)


def merchant_crew(n, haulers=True):
    """The two companions on the merchant deck: Comp0 hauling a rope by the mast, Comp1 coiling / looking out."""
    W.bob("cp_merchant", 1, n, amp=0.8, seed=1)
    c0 = CP.make_companion("Comp0", 0, face="determined")
    W.on_deck(c0, "cp_merchant", -0.55, -1.25, MDECK, D(-15))
    c1 = CP.make_companion("Comp1", 1, face="smile")
    W.on_deck(c1, "cp_merchant", 0.5, -0.05, MDECK, D(25))
    K.alive([c0, c1], 1, n, seed=21, look=False)
    if haulers:
        haul(c0, 1, n, period=12)
        rope_to_hands("Crope0", "cp_merchant", (0.0, -0.8, MDECK + 8.0), (-0.55, -1.45, MF + 2.35))
        haul(c1, 3, n, period=14, seed=1)
        rope_to_hands("Crope1", "cp_merchant", (0.0, -0.6, MDECK + 7.6), (0.5, -0.3, MF + 2.4))
    return c0, c1


def trim_sail(ship, deg):
    """Turns the yard and the sail of a ship around the mast (a sail seen broadside, not edge-on)."""
    y = bpy.data.objects.get(f"{ship}_yard")
    s = bpy.data.objects.get(f"{ship}_sail")
    if y is not None:
        y.rotation_euler = (0, D(90), D(deg))
    if s is not None:
        s.rotation_euler = (D(-6), 0, D(deg))


def hide_oars(ship, side, n):
    K.hide(*[f"{ship}_oar{side}{k}" for k in range(n)])


def galley_scene(n, caesar_face="smirk", capt_face="suspicious", crew=True):
    """Caesar and the pirates on the galley's deck (moored at the jetty): Caesar mid-deck facing the bow (south),
    the captain to his right (west) facing him, three pirates behind."""
    W.bob("cp_pirate", 1, n, amp=0.5, seed=4)
    hide_oars("cp_pirate", "R", 8)                                    # oars shipped at the jetty
    hide_oars("cp_pirate", "L", 8)
    ca = caesar(caesar_face)
    W.on_deck(ca, "cp_pirate", 0.0, -1.6, GDECK, D(12))
    cp = capt(capt_face)
    W.on_deck(cp, "cp_pirate", -0.95, -2.2, GDECK, D(-95))
    out = [ca, cp]
    if crew:
        p2 = pirate(2, "suspicious", weapon="cutlass")
        W.on_deck(p2, "cp_pirate", 0.95, -0.45, GDECK, D(-30))
        p1 = pirate(1, "suspicious")
        W.on_deck(p1, "cp_pirate", -0.9, -0.15, GDECK, D(-150))
        p3 = pirate(3, "suspicious", weapon="knife")
        W.on_deck(p3, "cp_pirate", 0.75, 1.3, GDECK, D(-20))
        out += [p2, p1, p3]
    return out


def sit_on(ch, f, seat_h, lean=0.0):
    """Sitting on a seat seat_h above the character's root (hips on the seat, legs forward)."""
    S = ch.s
    key(ch.hips, f, loc=(0, 0, seat_h + 0.02 * S), rot=(D(lean), 0, 0))
    ch.pose(f, legL=(-88, 0, 2), legR=(-88, 0, -2))


def seat_laugh(ch, f0, f1, seat_h, seed=1):
    """Laughing while sitting: head back, slapping the thighs, small bounces on the seat."""
    import random
    r = random.Random(seed)
    face(ch, f0, "laugh")
    S = ch.s
    f, k = f0 + r.randint(0, 3), 0
    while f < f1 + 25:
        ch.pose(f, neck=(-20 if k % 2 else -10, 0, r.uniform(-6, 6)),
                armL=(-35 if k % 2 else -55, 0, -8), armR=(-35 if k % 2 else -55, 0, 8))
        key(ch.hips, f, loc=(0, 0, seat_h + 0.02 * S + (0.03 * S if k % 2 else 0)), rot=(D(-6 if k % 2 else -2), 0, 0))
        k += 1
        f += 4


def at_seat(ch, k):
    """Puts a character on log seat k around the campfire, facing the fire. Returns the body rot_z."""
    (x, y, _z), rz = W.fire_seat(k)
    ch.root.location = (x, y, CZ)
    ch.root.rotation_euler = (0, 0, rz)
    return rz


def fire_circle(n, faces=("suspicious",) * 5, seats=(0, 1, 2, 3, 4)):
    """The five pirates on the log seats around the campfire (sitting). Returns [(ch, rz), ...]."""
    out = []
    for i, k in enumerate(seats):
        ch = capt(faces[i]) if i == 0 else pirate(i, faces[i])
        rz = at_seat(ch, k)
        K.alive([ch], 1, n, seed=30 + i, look=False, idle=False)
        sit_on(ch, 1, W.SEAT_H)
        ch.pose(1, armL=(-35, 0, -6), armR=(-35, 0, 6))
        out.append((ch, rz))
    return out


def fire_fx(n):
    K.smoke((W.CAMPFIRE[0], W.CAMPFIRE[1], CZ + 1.6), 1, n + 40, n=7, color="#7A7682", size=0.35, rise=5.0,
            alpha=0.45)
    K.motes((W.CAMPFIRE[0], W.CAMPFIRE[1], CZ + 0.8), n=24, spread=(1.2, 1.2, 2.5), color="#FFB25A", seed=4,
            size=0.025, drift=1.2)


def chest_lift(ch, chest_root, keys):
    """Chest carried with both hands, parented to the right arm: keys = [(frame, arm X angle)], both arms move
    together and the chest stays level (its local X rotation is the inverse of the arm's)."""
    S = ch.s
    chest_root.parent = ch.limbs["armR"]
    chest_root.location = (0.555 * S, -0.05 * S, -0.82 * S)
    for f, ax in keys:
        ch.pose(f, armL=(ax, 0, -2), armR=(ax, 0, 2))
        key(chest_root, f, rot=(D(-ax), 0, 0))


# ============================================================================== shots
def s01(x):  # Nur ein Prozent der Leute — fly-in over the sea onto the merchant ship, Caesar proud at the bow
    setup()
    K.hide("cp_merchant_fore")                                       # PC 10.12.: fore sail filled the frame
    n = x.n
    merchant_crew(n)
    ca = caesar("proud")
    W.on_deck(ca, "cp_merchant", 0.0, -2.95, MDECK, 0.0)
    K.alive([ca], 1, n, seed=3, look=False)
    CP.hands_hips(ca, 1, hold_to=n)
    ca.pose(1, neck=(-4, 0, -12))
    ca.pose(x.f(0.6), neck=(-6, 0, 6))
    ca.pose(n, neck=(-2, 0, 0))
    face(ca, x.f(0.62), "smirk")
    FX.counter(ca, "1 %", f_pop=x.f(0.55), size=0.42, height=2.5)
    K.cam_path(x, [(1, mw(12.0, -48.0, 18.0), mw(0.0, -3.0, 3.0), 24),
                   (0.55, mw(3.5, -16.0, 6.5), mw(0.0, -3.0, 2.6), 26),
                   (n, mw(0.7, -7.6, 3.1), mw(0.0, -3.0, 2.25), 30)], ease=False)
    K.fill_light("S1fill", mw(1.5, -6.5, 3.6), mw(0.0, -3.0, 2.6), power=200, size=3.0)
    FX.aim_all()


def s02(x):  # weiß das über Julius Caesar. — coin flip, catch, hand on the chest
    setup()
    n = x.n
    merchant_crew(n)
    ca = caesar("smirk")
    W.on_deck(ca, "cp_merchant", 0.0, -2.95, MDECK, 0.0)
    K.alive([ca], 1, n, seed=4, look=False)
    ca.pose(1, armL=(4, 0, -4), armR=(-48, 0, 6), neck=(0, 0, 0))
    _r, bob = W.ship_parts("cp_merchant")
    S = ca.s
    hand = (-0.555 * S, -2.95 - math.sin(D(48)) * 0.74 * S, MF + 1.42 * S - math.cos(D(48)) * 0.74 * S + 0.1)
    coin = CP.coin("S2coin", hand, parent=bob)
    f_up, f_catch = 3, x.f(0.5)
    K.fly(coin, f_up, f_catch, hand, hand, arc=1.15, spin=True)
    ca.pose(f_up - 2, armR=(-40, 0, 6))
    ca.pose(f_up, armR=(-56, 0, 6), neck=(-10, 0, 0))                 # the flick
    ca.pose(f_up + 4, armR=(-48, 0, 6))
    ca.pose(x.f(0.3), neck=(-22, 0, 0))                               # eyes on the coin
    ca.pose(f_catch, armR=(-50, 0, 6), neck=(-4, 0, 0))
    face(ca, f_catch, "smile")
    f_c = min(n - 6, max(f_catch + 4, x.fw("Caesar", d=0.75)))
    C.key_visible(coin, f_c - 2, False)                               # pocketed
    ca.pose(f_c - 3, armR=(-45, 0, 30))
    CP.hand_chest(ca, f_c)
    ca.pose(n, armR=(-62, 0, 58), neck=(-6, 0, 6))
    face(ca, f_c, "proud")
    K.cam_path(x, [(1, mw(-0.9, -7.0, 3.0), mw(-0.15, -3.0, 2.56), 34),
                   (n, mw(-0.4, -6.3, 3.05), mw(-0.1, -3.0, 2.58), 36)])
    K.fill_light("S2fill", mw(-1.0, -6.0, 3.6), mw(0.0, -3.0, 2.8), power=180, size=2.5)
    FX.aim_all()


def s03(x):  # Denn als junger Mann — Caesar lounging on deck with grapes, the companions haul the ropes
    setup()
    n = x.n
    merchant_crew(n)
    ca = caesar("smile")
    W.on_deck(ca, "cp_merchant", 0.0, -2.4, MDECK, 0.0)
    K.alive([ca], 1, n, seed=5, look=False, idle=False)
    CP.sit_ground(ca, 1, MDECK, lean=-12)
    ca.pose(1, armR=(-12, 0, -24), neck=(-14, 0, 0))
    g = CP.grapes("S3grapes")
    keys, f, k = [], 1, 0
    while f < n + 30:
        keys.append((f, -152 if k % 2 else -164, -22 if k % 2 else -28, 0))
        k += 1
        f += 8
    hold_up(ca, g, "L", keys, loc=(0.0, -0.05, -0.84))
    face(ca, x.f(0.35), "closed")
    face(ca, x.f(0.55), "smirk")
    K.cam_path(x, [(1, mw(3.4, -5.6, 2.7), mw(0.1, -2.3, 1.68), 30),
                   (n, mw(2.8, -5.0, 2.6), mw(0.05, -2.2, 1.7), 30)])
    K.fill_light("S3fill", mw(2.6, -4.6, 3.2), mw(0.0, -2.2, 2.2), power=200, size=2.5)
    FX.aim_all()


def s04(x):  # segelt er übers Mittelmeer, — wide low shot: the ship sails east past the island, Caesar waves
    setup()
    n = x.n
    p0, p1 = (-16.0, -40.0, 0.0), (-10.0, -40.0, 0.0)
    W.sail("cp_merchant", 1, n, p0, p1)
    W.wake("S4wake", "cp_merchant")
    W.bob("cp_merchant", 1, n, amp=1.2, seed=2)
    trim_sail("cp_merchant", -35)
    ca = caesar("smile")
    W.on_deck(ca, "cp_merchant", -1.25, -1.4, MDECK, D(-90))
    c0 = CP.make_companion("Comp0", 0, face="smile")
    W.on_deck(c0, "cp_merchant", -1.2, -0.35, MDECK, D(-80))
    c1 = CP.make_companion("Comp1", 1, face="smile")
    W.on_deck(c1, "cp_merchant", -0.2, 0.9, MDECK, D(-110))
    K.alive([ca, c0, c1], 1, n, seed=6, look=False)
    K.wave(ca, 3, n + 20, side="L", amp=28)
    face(ca, x.f(0.4), "laugh")
    K.wave(c1, 6, n + 20, side="R", amp=22)
    c0.pose(1, armR=(-150, 0, -10))                                   # shading the eyes / looking out
    c0.pose(n, armR=(-146, 0, -8))
    K.cam_path(x, [(1, (-13.5, -53.0, 1.6), (-12.0, -40.0, 1.0), 26),
                   (n, (-9.8, -52.0, 1.45), (-8.6, -40.5, 0.95), 27)], ease=False)
    FX.aim_all()


def s05(x):  # und Piraten überfallen sein Schiff. — the galley comes alongside, two pirates swing across
    setup()
    n = x.n
    W.bob("cp_merchant", 1, n, amp=0.8, seed=1)
    gp0, gp1 = (-23.6, -51.5, 0.0), (-21.8, -58.6, 0.0)
    W.sail("cp_pirate", 1, n, gp0, gp1, rot_z=0.0)
    W.wake("S5wake", "cp_pirate")
    hide_oars("cp_pirate", "L", 8)                                    # the side next to the merchant ship
    W.row("cp_pirate", 1, n, 8, period=14, sides=("R",))
    c0 = CP.make_companion("Comp0", 0, face="shock")
    W.on_deck(c0, "cp_merchant", 0.3, -3.0, MDECK, D(-50))
    c1 = CP.make_companion("Comp1", 1, face="scared")
    W.on_deck(c1, "cp_merchant", 0.6, -1.0, MDECK, D(-70))
    ca = caesar("deadpan")
    W.on_deck(ca, "cp_merchant", 0.0, 1.0, MDECK, D(-20))
    K.alive([c0, c1, ca], 1, n, seed=7, look=False)
    f_s = x.f(0.3)
    for c in (c0, c1):
        c.pose(f_s, armL=(-150, 0, 22), armR=(-150, 0, -22))
        c.pose(n, armL=(-160, 0, 16), armR=(-158, 0, -16))
    CP.arms_crossed(ca, 1, hold_to=n)
    jumps = [(pirate(1, "laugh", weapon="cutlass"), (-0.6, -3.0), mw(-0.9, -1.75, MF), x.f(0.18), x.f(0.62)),
             (pirate(3, "angry", weapon="knife"), (-0.4, -0.6), mw(-0.85, 0.15, MF), x.f(0.3), x.f(0.78))]
    for k, (p, off, land, fj, fl) in enumerate(jumps):
        S = p.s
        def gpos(f):
            g = lerp(gp0, gp1, (f - 1) / max(1, n - 1))
            return (g[0] + off[0], g[1] + off[1], GF + 0.42)
        key(p.root, 1, loc=gpos(1), rot=(0, 0, D(-110)))
        key(p.root, fj, loc=gpos(fj), rot=(0, 0, D(-110)))
        a = gpos(fj)
        mid = ((a[0] + land[0]) / 2, (a[1] + land[1]) / 2, max(a[2], land[2]) + 2.0)
        key(p.root, (fj + fl) // 2, loc=mid, rot=(0, 0, D(-130)))
        key(p.root, fl, loc=land, rot=(0, 0, D(-150)))
        smooth(p.root)
        p.pose(1, armL=(-172, 0, -4), legL=(0, 0, 0), legR=(0, 0, 0))
        p.pose(fj + 3, legL=(-40, 0, 0), legR=(-10, 0, 0))
        p.pose(fl - 2, legL=(-20, 0, 0), legR=(-5, 0, 0))
        p.pose(fl + 2, armL=(-172, 0, -4), legL=(0, 0, 0), legR=(0, 0, 0))
        p.pose(fl + 6, armL=(-30, 0, 4), armR=(-80, 0, 10))
        rope = C.box(f"S5rope{k}", (0.04, 0.04, 5.0), (0, 0, -0.74 * S - 2.5), C.mat("#5A4A32", rough=0.9),
                     p.limbs["armL"], bevel=0)
        C.key_visible(rope, fl + 3, False)
        face(p, fl + 2, "angry" if k else "laugh")
    K.cam_path(x, [(1, (-13.0, -72.0, 5.2), (-20.2, -58.8, 1.2), 26),
                   (n, (-14.4, -69.4, 4.4), (-19.8, -59.6, 1.0), 27)])
    K.fill_light("S5fill", (-15.0, -66.0, 4.0), mw(0.0, -2.0, 2.4), power=260, size=3.0)
    FX.aim_all()


def s06(x):  # Sie wollen Lösegeld. — the captain rubs his fingers in front of a bored Caesar
    setup()
    n = x.n
    W.bob("cp_merchant", 1, n, amp=0.6, seed=3)
    ca = caesar("deadpan")
    W.on_deck(ca, "cp_merchant", 0.4, -1.75, MDECK, D(-20))
    cp = capt("smile")
    W.on_deck(cp, "cp_merchant", -0.45, -2.75, MDECK, D(-50))
    p2 = pirate(2, "laugh", weapon="cutlass")
    W.on_deck(p2, "cp_merchant", -0.95, -0.45, MDECK, D(-30))
    p1 = pirate(1, "smile", weapon="cutlass")
    W.on_deck(p1, "cp_merchant", 0.95, -0.35, MDECK, D(-10))
    K.alive([ca, cp, p2, p1], 1, n, seed=8, look=False)
    CP.arms_crossed(ca, 1, hold_to=n)
    ca.pose(1, neck=(0, 0, 18))
    ca.pose(x.f(0.5), neck=(-12, 0, 24))                               # rolls his eyes upwards
    ca.pose(n, neck=(-10, 0, 20))
    face(ca, x.f(0.45), "sleepy")
    CP.money_rub(cp, 4, n)
    cp.pose(1, neck=(0, 0, -30))
    cp.pose(x.f(0.4), neck=(6, 0, -42))
    face(cp, x.fw("Lösegeld", d=0.55), "laugh")
    FX.say(cp, "GELD!", x.fw("Lösegeld", d=0.55), hold=24, size=0.22, anchor=mw(-0.55, -3.0, MF + 3.05))
    K.cam_path(x, [(1, mw(1.3, -7.6, 3.4), mw(0.05, -2.2, 2.25), 30),
                   (n, mw(0.9, -7.0, 3.3), mw(0.0, -2.2, 2.25), 31)])
    K.fill_light("S6fill", mw(1.0, -6.5, 3.8), mw(0.0, -2.2, 2.6), power=200, size=3.0)
    FX.aim_all()


def s07(x):  # Zwanzig Talente Silber, das — the captain shows ten fingers twice, "20"
    setup()
    K.hide("cp_merchant_fore")                                       # PC 10.12.: fore sail in front of the lens
    n = x.n
    W.bob("cp_merchant", 1, n, amp=0.6, seed=3)
    cp = capt("laugh")
    W.on_deck(cp, "cp_merchant", 0.4, -2.7, MDECK, D(8))
    CP.fingers(cp, "L", 5)
    CP.fingers(cp, "R", 5)
    p2 = pirate(2, "laugh", weapon="cutlass")
    W.on_deck(p2, "cp_merchant", -0.75, -1.0, MDECK, D(-15))
    ca = caesar("deadpan")
    W.on_deck(ca, "cp_merchant", 1.0, -0.6, MDECK, D(-30))
    K.alive([cp, p2, ca], 1, n, seed=9, look=False)
    CP.arms_crossed(ca, 1, hold_to=n)
    f_z = max(7, x.fw("Zwanzig", d=0.15))
    CP.show_hand(cp, f_z, "L", up=150)
    CP.show_hand(cp, f_z, "R", up=150)
    cp.pose(f_z + 7, armL=(-120, 0, 14), armR=(-120, 0, -14))         # ten ... and ten again
    cp.pose(f_z + 11, armL=(-152, 0, 16), armR=(-152, 0, -16))
    cp.pose(n, armL=(-148, 0, 14), armR=(-148, 0, -14))
    cp.pose(1, neck=(0, 0, 0))
    cp.pose(n, neck=(-8, 0, 6))
    face(cp, f_z, "talk")
    face(cp, f_z + 10, "laugh")
    FX.counter(cp, 20, f_pop=min(n - 8, max(f_z + 6, x.fw("Talente", d=0.4))), size=0.44, height=2.25)
    K.laugh([p2], x.f(0.5), n)
    K.cam_path(x, [(1, mw(0.2, -7.0, 3.4), mw(0.35, -2.7, 2.66), 30),
                   (n, mw(0.5, -6.8, 3.45), mw(0.4, -2.7, 2.7), 31)])
    K.fill_light("S7fill", mw(0.6, -6.2, 3.8), mw(0.4, -2.7, 3.2), power=200, size=3.0)
    FX.aim_all()


def s08(x):  # ist über eine halbe Tonne. — two pirates fail to lift a silver chest, "500 KG"
    setup()
    n = x.n
    cx, cy = W.SILVER_SPOT[0], W.SILVER_SPOT[1] - 2.6
    ch_ = W.chest("S8chest", (cx, cy, CZ), D(4), None, open_=True, full=True, s=1.1)
    p2 = pirate(2, "determined", loc=(cx - 0.62, cy + 0.6, GZ), rz=D(12))
    p4 = pirate(4, "determined", loc=(cx + 0.62, cy + 0.6, GZ), rz=D(-12))
    K.alive([p2, p4], 1, n, seed=10, look=False, idle=False)
    f_l, f_d = x.f(0.3), x.f(0.68)
    for p in (p2, p4):
        K.crouch(p, 1, depth=0.28, lean=24)
        p.pose(1, armL=(-42, 0, -6), armR=(-42, 0, 6), neck=(-10, 0, 0))
        key(p.hips, f_l, loc=(0, 0, (0.72 - 0.16) * p.s), rot=(D(14), 0, 0))
        p.pose(f_l, armL=(-36, 0, -6), armR=(-36, 0, 6), neck=(-14, 0, 0))
        key(p.hips, f_d, loc=(0, 0, (0.72 - 0.3) * p.s), rot=(D(28), 0, 0))
        p.pose(f_d, armL=(-48, 0, -6), armR=(-48, 0, 6), neck=(-4, 0, 0))
        face(p, f_l, "angry")
        face(p, f_d, "shock")
        face(p, f_d + 10, "worried")
        FX.sweat(p, f_l, n, seed=3 if p is p2 else 5)
    key(ch_, 1, loc=(cx, cy, CZ), rot=(0, 0, D(4)))
    key(ch_, f_l, loc=(cx, cy, CZ + 0.16), rot=(D(-3), 0, D(4)))
    key(ch_, (f_l + f_d) // 2, loc=(cx, cy, CZ + 0.12), rot=(D(4), 0, D(4)))
    key(ch_, f_d - 2, loc=(cx, cy, CZ + 0.14), rot=(0, 0, D(4)))
    key(ch_, f_d + 2, loc=(cx, cy, CZ), rot=(0, 0, D(4)))             # thud: back on the ground
    key(ch_, f_d + 4, loc=(cx, cy, CZ + 0.03), rot=(0, 0, D(4)))
    key(ch_, f_d + 6, loc=(cx, cy, CZ), rot=(0, 0, D(4)))
    linear(ch_)
    FX.puff((cx, cy - 0.3, CZ + 0.05), f_d + 2, n=5, color="#E2CC96", size=0.04)
    root, piv = FX.free_counter("S8kg", "500 KG", (cx, cy, CZ + 2.75), size=0.5)
    f_p = min(n - 8, max(3, x.fw("halbe", d=0.45)))
    key(piv, 0, scale=(0.001, 0.001, 0.001))
    key(piv, f_p, scale=(0.001, 0.001, 0.001))
    key(piv, f_p + 4, scale=(1.25, 1.25, 1.25))
    key(piv, f_p + 8, scale=(1.0, 1.0, 1.0))
    K.cam_path(x, [(1, (cx + 0.6, cy - 5.6, 2.3), (cx, cy + 0.1, 1.3), 30),
                   (n, (cx + 0.3, cy - 5.0, 2.2), (cx, cy + 0.1, 1.35), 31)])
    K.handheld(bpy.data.objects.get("Cam_target"), n, amp=0.02)
    K.fill_light("S8fill", (cx + 0.5, cy - 4.0, 3.0), (cx, cy + 0.5, 1.8), power=180, size=3.0)
    FX.aim_all()


def s09(x):  # Aber Caesar lacht nur. — on the galley: Caesar laughs out loud, the pirates frown
    setup()
    n = x.n
    ca, cp, p2, p1, p3 = galley_scene(n, "smirk", "suspicious")
    K.alive([cp, p2, p1, p3], 1, n, seed=11, look=False)
    K.alive([ca], 1, n, seed=12, look=False, idle=False)
    CP.arms_crossed(cp, 1, hold_to=n)
    f_l = max(3, x.fw("lacht", d=0.35) - 4)
    CP.rest_arms(ca, 1)
    CP.laugh_belly(ca, f_l, n)
    cp.pose(1, neck=(0, 0, 0))
    cp.pose(f_l + 6, neck=(10, 0, -8))
    face(cp, f_l + 6, "angry")
    for k, p in enumerate((p2, p1, p3)):
        p.pose(f_l + 4 + 2 * k, neck=(8, 0, 10 * (1 - k)))
    K.cam_path(x, [(1, gw(3.9, -6.5, 2.7), gw(0.0, -1.6, 1.77), 30),
                   (n, gw(3.4, -5.9, 2.6), gw(0.0, -1.6, 1.8), 31)])
    K.fill_light("S9fill", gw(3.0, -5.0, 3.4), gw(0.0, -1.6, 2.4), power=200, size=3.0)
    FX.aim_all()


def s10(x):  # Er sagt, er sei — Caesar, hand on the chest, talking
    setup()
    n = x.n
    ca, cp, p2, p1, p3 = galley_scene(n, "talk", "suspicious")
    K.alive([cp, p2, p1, p3], 1, n, seed=13, look=False)
    K.alive([ca], 1, n, seed=14, look=False)
    CP.arms_crossed(cp, 1, hold_to=n)
    CP.hand_chest(ca, 3)
    ca.pose(1, armL=(-10, 0, 6))
    ca.pose(x.f(0.4), armL=(-38, 0, 24))
    ca.pose(x.f(0.7), armL=(-30, 0, 18))
    ca.pose(n, armL=(-40, 0, 26), armR=(-64, 0, 58))
    K.talk(ca, 3, n, faces=("talk", "smirk"), every=6, amp=7, seed=2)
    K.cam_path(x, [(1, gw(2.3, -4.7, 3.0), gw(0.05, -1.6, 2.25), 34),
                   (n, gw(1.9, -4.3, 2.95), gw(0.05, -1.6, 2.27), 35)])
    K.fill_light("S10fill", gw(2.0, -4.2, 3.4), gw(0.0, -1.6, 2.7), power=180, size=2.5)
    FX.aim_all()


def s11(x):  # viel mehr wert, und — Caesar pushes the captain's hands down and shakes his head
    setup()
    n = x.n
    ca, cp, p2, p1, p3 = galley_scene(n, "smirk", "talk")
    ca.root.rotation_euler = (0, 0, LR((0.0, -1.6), (-0.95, -2.2)) + D(25))
    CP.fingers(cp, "L", 5)
    CP.fingers(cp, "R", 5)
    K.alive([p2, p1, p3], 1, n, seed=15, look=False)
    K.alive([ca, cp], 1, n, seed=16, look=False)
    CP.show_hand(cp, 6, "L", up=140)
    CP.show_hand(cp, 6, "R", up=140)
    f_p = x.f(0.4)
    cp.pose(f_p, armL=(-136, 0, 12), armR=(-136, 0, -12))
    cp.pose(f_p + 5, armL=(-40, 0, 6), armR=(-40, 0, -6))
    cp.pose(n, armL=(-30, 0, 4), armR=(-30, 0, -4))
    face(cp, f_p + 5, "shock")
    ca.pose(1, armL=(4, 0, -4), armR=(-6, 0, 4))
    ca.pose(f_p - 5, armL=(-120, 0, -10))
    ca.pose(f_p, armL=(-112, 0, -12))
    ca.pose(f_p + 5, armL=(-55, 0, -8))                               # hands down
    ca.pose(f_p + 10, armL=(-10, 0, 0))
    f, k = f_p + 6, 0
    while f < n + 20:                                                 # "no, no"
        ca.pose(f, neck=(0, 0, 16 if k % 2 else -16))
        k += 1
        f += 5
    face(ca, f_p + 5, "deadpan")
    face(ca, x.fw("wert", d=0.75), "smirk")
    K.cam_path(x, [(1, gw(-2.6, -6.6, 2.9), gw(-0.45, -1.9, 2.15), 32),
                   (n, gw(-2.2, -6.0, 2.85), gw(-0.4, -1.9, 2.15), 33)])
    K.fill_light("S11fill", gw(-2.0, -5.5, 3.4), gw(-0.2, -1.8, 2.6), power=200, size=2.5)
    FX.aim_all()


def s12(x):  # verlangt, dass sie fünfzig fordern. — five fingers, "50" in gold, the captain is shocked
    setup()
    n = x.n
    ca, cp, p2, p1, p3 = galley_scene(n, "smirk", "neutral")
    CP.fingers(ca, "R", 5)
    K.alive([cp, p2, p1, p3], 1, n, seed=17, look=False)
    K.alive([ca], 1, n, seed=18, look=False)
    f_5 = max(7, min(n - 10, x.fw("fünfzig", d=0.6) - 3))
    ca.pose(1, armL=(-10, 0, 6))
    CP.show_hand(ca, f_5, "R", hold_to=n, up=150)
    ca.pose(f_5, neck=(-6, 0, -8))
    face(ca, f_5, "proud")
    FX.counter(ca, 50, f_pop=f_5 + 2, size=0.42, gold=True, height=2.35)
    FX.sparkles((GX - 0.1, GY - 1.6, GF + 2.9), f_5 + 3, n=10, spread=0.5)
    CP.arms_crossed(cp, 1)
    cp.pose(f_5 + 3, armL=(-150, 0, 24), armR=(-150, 0, -24), neck=(-8, 0, 0))
    cp.pose(n, armL=(-156, 0, 20), armR=(-156, 0, -20))
    face(cp, f_5 + 3, "shock")
    for k, p in enumerate((p2, p1, p3)):
        face(p, f_5 + 5 + 2 * k, "shock")
        p.pose(f_5 + 5 + 2 * k, neck=(-10, 0, 0))
    K.cam_path(x, [(1, gw(3.2, -5.6, 2.9), gw(-0.1, -1.7, 2.05), 30),
                   (n, gw(2.6, -5.0, 2.9), gw(-0.15, -1.7, 2.1), 31)])
    K.fill_light("S12fill", gw(2.6, -4.6, 3.4), gw(0.0, -1.6, 2.6), power=200, size=3.0)
    FX.aim_all()


def s13(x):  # Seine Begleiter holen das Silber, — the companions row away, Caesar waves from the beach
    setup()
    n = x.n
    b0, b1 = W.ROWBOAT_BEACH, (-2.4, -20.6, 0.0)
    W.sail("cp_boat", 1, n, b0, b1, rot_z=D(8))
    W.bob("cp_boat", 1, n, amp=1.5, seed=5, period=24)
    W.row("cp_boat", 1, n, 1, period=16)
    seat = 0.48 - 0.145
    c1 = CP.make_companion("Comp1", 1, face="worried")
    W.on_deck(c1, "cp_boat", 0.0, -0.7, 0.125, 0.0)
    c0 = CP.make_companion("Comp0", 0, face="determined")
    W.on_deck(c0, "cp_boat", 0.0, 0.75, 0.125, NORTH)
    K.alive([c0, c1], 1, n, seed=19, look=False, idle=False)
    for c in (c0, c1):
        sit_on(c, 1, seat)
    c1.pose(1, armL=(-35, 0, -6), armR=(-35, 0, 6))
    f, k = 1, 0
    while f < n + 30:                                                 # rowing
        c0.pose(f, armL=(-95 if k % 2 else -55, 0, -8), armR=(-95 if k % 2 else -55, 0, 8),
                neck=(6 if k % 2 else -4, 0, 0))
        k += 1
        f += 8
    ca = caesar("smile", loc=(-2.0, -12.6, BZ))
    cp = capt("laugh", loc=(-3.7, -12.1, BZ), rz=D(10))
    p2 = pirate(2, "smile", loc=(-0.2, -11.9, BZ), rz=D(-15), weapon="cutlass")
    p3 = pirate(3, "laugh", loc=(1.2, -11.2, BZ), rz=D(-25))
    K.alive([ca, cp, p2, p3], 1, n, seed=20, look=False)
    K.wave(ca, 2, n + 20, side="R", amp=26)
    face(ca, x.f(0.5), "smirk")
    CP.arms_crossed(cp, 1, hold_to=n)
    K.wave(p3, 6, n + 20, side="L", amp=22)
    CP.hands_hips(p2, 1, hold_to=n)
    K.cam_path(x, [(1, (-1.6, -29.0, 2.7), (-2.3, -16.5, 0.4), 30),
                   (n, (-2.0, -27.0, 2.6), (-2.2, -16.0, 0.4), 30)])
    K.fill_light("S13fill", (-2.0, -18.0, 3.5), (-2.0, -12.6, 1.8), power=300, size=4.0)
    FX.aim_all()


def s14(x):  # und Caesar bleibt fast — Caesar sits bored on a rock while the pirates work behind him
    setup()
    n = x.n
    rx, ry = W.POET_ROCK[0], W.POET_ROCK[1]
    ca = caesar("deadpan", loc=(rx, ry + 0.1, CZ))
    K.alive([ca], 1, n, seed=21, look=False, idle=False)
    CP.sit_ground(ca, 1, CZ + W.POET_H, lean=6)
    CP.arms_crossed(ca, 1, hold_to=n)
    ca.pose(1, neck=(8, 0, 10))
    ca.pose(x.f(0.5), neck=(12, 0, -6))
    ca.pose(n, neck=(10, 0, 4))
    face(ca, x.f(0.55), "sleepy")
    # pirates busy behind him
    p3 = pirate(3, "determined")
    W.sack("S14sack", (0, 0, 0.5 * p3.s), None, s=0.9, parent=p3.neck)
    p3.walk(1, n, (rx - 3.2, ry + 2.6, GZ), (rx + 2.6, ry + 2.9, GZ), step_frames=8)
    f = 1
    while f < n + 60:
        p3.pose(f, armL=(-168, 0, -18), armR=(-168, 0, 18))
        f += 8
    p1 = pirate(1, "smile")
    am = W.amphora("S14amph", (0, 0, 0), None, s=0.8, rot=(D(90), 0, 0))
    hold(p1, am, "R", loc=(0.0, -0.1, -0.9), rot=(D(20), 0, 0))
    p1.walk(1, n, (rx + 3.0, ry + 5.2, GZ), (rx - 2.0, ry + 5.0, GZ), step_frames=9)
    p2 = pirate(2, "neutral", weapon="cutlass", loc=(rx - 2.6, ry + 1.4, GZ), rz=D(25))
    K.alive([p2], 1, n, seed=22, look=False)
    f, k = 1, 0
    while f < n + 20:                                                 # sharpening the blade on a stone
        p2.pose(f, armR=(-60 if k % 2 else -48, 0, 30), armL=(-50, 0, -36), neck=(18, 0, 0))
        k += 1
        f += 5
    K.cam_path(x, [(1, (rx + 1.6, ry - 5.0, 1.95), (rx + 0.1, ry + 0.4, 1.4), 30),
                   (n, (rx - 0.4, ry - 5.0, 1.95), (rx - 0.1, ry + 0.4, 1.4), 30)])
    K.fill_light("S14fill", (rx + 0.5, ry - 4.0, 2.8), (rx, ry, 1.9), power=200, size=3.0)
    FX.aim_all()


def s15(x):  # vierzig Tage allein bei den Piraten. — tally marks fill the wall, time-lapse sun, 15 -> 40
    setup()
    n = x.n
    sun = bpy.data.objects.get("Sun")
    if sun is not None:
        key(sun, 1, rot=(D(48), 0, D(40)))
        key(sun, n, rot=(D(62), 0, D(-80)))
        linear(sun)
    ca = caesar("deadpan", loc=(-1.25, 7.25, GZ), rz=D(-8))
    K.alive([ca], 1, n, seed=23, look=False)
    kn = CP.knife("S15knife")
    hold(ca, kn, "R", loc=(0.0, -0.02, -0.8), rot=(D(150), 0, 0))
    f0, step = 4, 1
    marks = W.tally_marks("S15tally", 40, f0=f0, f_step=step, start=15)
    f_end = f0 + (len(marks) - 1) * step
    f, k = 1, 0
    while f < n + 20:                                                 # scratching
        if f <= f_end + 2:
            ca.pose(f, armR=(30 if k % 2 else 22, 100 if k % 2 else 92, 0))
        k += 1
        f += 3
    ca.pose(f_end + 6, armR=(-6, 0, 4))
    ca.pose(1, neck=(0, 0, -24))
    ca.pose(f_end, neck=(0, 0, -30))
    ca.pose(f_end + 8, neck=(0, 0, 0))
    face(ca, x.f(0.3), "sleepy")
    face(ca, f_end + 6, "smirk")
    steps = [(1, 15)] + [(f0 + i * step, 16 + i) for i in range(len(marks))]
    FX.counter_seq(ca, steps, size=0.36, height=2.4, grow=[(f_end, 1.0), (f_end + 4, 1.3), (f_end + 8, 1.1)])
    p4 = pirate(4, "closed", loc=(W.TALLY_HUT[0] - 0.1, 7.35, GZ), rz=D(10))
    K.alive([p4], 1, n, seed=24, look=False, idle=False, blink=False)
    CP.sit_ground(p4, 1, CZ, lean=-8)
    p4.pose(1, neck=(22, 0, 8), armL=(-20, 0, -10), armR=(-20, 0, 10))
    K.cam_path(x, [(1, (-1.2, 2.4, 1.9), (-2.0, 7.6, 1.47), 30),
                   (n, (-1.6, 2.9, 1.95), (-2.0, 7.6, 1.5), 31)])
    K.fill_light("S15fill", (-1.4, 3.5, 2.8), (-1.6, 7.3, 2.0), power=180, size=3.0)
    FX.aim_all()


def s16(x):  # Dann wird es seltsam. — the pirates at the fire turn their heads, suspicious (push-in)
    setup("golden")
    n = x.n
    circle = fire_circle(n, faces=("laugh", "smile", "laugh", "smile", "talk"))
    fire_fx(n)
    pt = (6.0, -1.5)                                                  # where Caesar does something odd
    for i, (ch, rz) in enumerate(circle):
        f = x.f(0.25) + 3 * i
        ch.pose(1, neck=(-6, 0, 0))
        ch.pose(f - 3, neck=(0, 0, 0))
        turn_head(ch, f, pt, rz)
        turn_head(ch, n, pt, rz)
        face(ch, f, "suspicious")
        ch.pose(f, armL=(-30, 0, -4), armR=(-30, 0, 4))
    K.cam_path(x, [(1, (0.5, -5.5, 2.6), (0.0, 4.4, 0.6), 28),
                   (n, (0.3, -2.6, 2.3), (0.0, 4.6, 0.9), 32)])
    K.fill_light("S16fill", (0.5, -1.5, 3.0), (0.0, 4.0, 1.8), power=220, color="#FFD0A0", size=3.0)
    FX.aim_all()


def s17(x):  # Er spielt mit ihnen, — dice: Caesar wins, the pirates groan
    setup("golden")
    n = x.n
    dx, dy = W.DICE_SPOT[0], W.DICE_SPOT[1]
    top = CZ + 0.59 * 1.15
    K.hide("cp_stool2")
    ca = caesar("smirk", loc=(dx, dy + 0.75, GZ))
    K.alive([ca], 1, n, seed=25, look=False)
    sh = 0.86 * 0.6
    pa = pirate(1, "determined", loc=(dx - 1.0, dy + 0.1, CZ), rz=D(-20))
    pb = pirate(4, "suspicious", loc=(dx + 1.0, dy + 0.2, CZ), rz=D(20))
    K.alive([pa, pb], 1, n, seed=26, look=False, idle=False)
    for p, sx in ((pa, 1), (pb, -1)):
        sit_on(p, 1, sh)
        p.pose(1, armL=(-35, 0, -6), armR=(-35, 0, 6), neck=(6, 0, 30 * sx))
    f_t, f_l = x.f(0.2), x.f(0.45)
    ca.pose(1, armR=(-60, 0, 14), neck=(10, 0, 0))
    ca.pose(f_t - 4, armR=(-120, 0, 10))
    ca.pose(f_t, armR=(-55, 0, 6))                                    # the throw
    hand = (dx - 0.58, dy + 0.75 - 0.55, GZ + 1.42 * ca.s - 0.45)
    for k, (ex, ey) in enumerate(((-0.12, -0.15), (0.18, 0.02))):
        d_ = CP.die(f"S17die{k}", hand)
        K.fly(d_, f_t, f_l - k * 2, hand, (dx + ex, dy + ey, top + 0.06), arc=0.35, spin=True)
    FX.sparkles((dx, dy - 0.05, top + 0.2), f_l + 1, n=8, spread=0.35)
    face(ca, f_l + 2, "laugh")
    K.cheer([ca], f_l + 3, n)
    CP.groan([pa, pb], f_l + 4, n)
    for p in (pa, pb):
        face(p, f_l + 4, "angry")
    face(pb, f_l + 10, "sad")
    K.cam_path(x, [(1, (dx + 0.7, dy - 4.0, 2.3), (dx, dy + 0.3, 1.7), 28),
                   (n, (dx + 0.3, dy - 3.4, 2.2), (dx, dy + 0.3, 1.7), 28)])
    K.fill_light("S17fill", (dx + 0.6, dy - 3.0, 3.0), (dx, dy + 0.4, 1.8), power=200, color="#FFD8B0", size=3.0)
    FX.aim_all()


def s18(x):  # schreibt Gedichte, — Caesar reads a poem from the rock, the pirates yawn and sleep
    setup()
    n = x.n
    rx, ry = W.POET_ROCK[0], W.POET_ROCK[1]
    ca = caesar("talk", loc=(rx, ry + 0.1, CZ + W.POET_H + 0.02))
    K.alive([ca], 1, n, seed=27, look=False)
    tb = CP.wax_tablet("S18tablet")
    hold_up(ca, tb, "L", [(1, -72, -18, 0), (n, -76, -20, 0)], loc=(0.05, -0.12, -0.86))
    st = CP.stylus("S18stylus")
    hold(ca, st, "R", loc=(0.0, -0.02, -0.82), rot=(D(160), 0, 0))
    f, k = 1, 0
    while f < n + 20:                                                 # declaiming
        ca.pose(f, armR=(-120 if k % 2 else -70, 0, -12 if k % 2 else 4))
        k += 1
        f += 7
    K.talk(ca, 1, n, faces=("talk", "proud"), every=6, amp=8, seed=3)
    p4 = pirate(4, "yawn", loc=(rx - 1.1, ry - 1.15, GZ))
    p4.root.rotation_euler = (0, 0, LR((rx - 1.1, ry - 1.15), (rx, ry)) - D(50))
    p3 = pirate(3, "closed", loc=(rx + 1.1, ry - 1.3, GZ))
    p3.root.rotation_euler = (0, 0, LR((rx + 1.1, ry - 1.3), (rx, ry)) + D(50))
    cp = capt("suspicious", loc=(rx - 1.7, ry + 1.3, GZ), rz=D(-40))
    K.alive([p4, p3], 1, n, seed=28, look=False, idle=False, blink=False)
    K.alive([cp], 1, n, seed=29, look=False)
    for p in (p4, p3):
        CP.sit_ground(p, 1, CZ, lean=-6)
    p4.pose(1, armL=(-20, 0, -8), armR=(-150, 0, 30), neck=(-14, 0, 0))   # yawning, hand to the mouth
    p4.pose(n, armR=(-146, 0, 32), neck=(-18, 0, 0))
    p3.pose(1, neck=(26, 0, -12), armL=(-15, 0, -8), armR=(-15, 0, 8))
    p3.pose(n, neck=(30, 0, -16))
    CP.arms_crossed(cp, 1, hold_to=n)
    face(cp, x.f(0.5), "deadpan")
    K.cam_path(x, [(1, (rx + 0.6, ry - 6.2, 2.2), (rx, ry + 0.1, 1.9), 30),
                   (n, (rx + 0.3, ry - 5.5, 2.3), (rx, ry + 0.1, 1.95), 30)])
    K.fill_light("S18fill", (rx + 0.8, ry - 4.0, 3.0), (rx, ry, 2.4), power=200, size=3.0)
    FX.aim_all()


def s19(x):  # und wenn er schlafen will, — night: Caesar on his mat, pirates drumming; he sits up and points
    setup("night")
    n = x.n
    mx, my = W.MAT_SPOT[0], W.MAT_SPOT[1]
    ca = caesar("sleepy", loc=(mx, my - 0.15, W.MAT_Z))
    K.alive([ca], 1, n, seed=30, look=False, idle=False, blink=False)
    CP.lie_back(ca, 1, W.MAT_Z)
    f_up = max(8, min(n - 10, x.fw("will", d=0.5) - 4))
    CP.lie_back(ca, f_up - 4, W.MAT_Z)
    S = ca.s
    key(ca.hips, f_up + 2, loc=(0, 0, 0.19 * S), rot=(D(-4), 0, 0))
    ca.pose(f_up + 2, legL=(-86, 0, 2), legR=(-86, 0, -2), neck=(0, 0, 20))
    ca.pose(f_up + 3, armL=(-40, 0, -4))
    ca.pose(f_up + 7, armL=(0, -95, 0))                               # pointing at the noisy pirates
    ca.pose(n, armL=(0, -97, 0), neck=(-2, 0, 26))
    face(ca, f_up, "angry")
    drummers = []
    for k, (px, py, kk) in enumerate(((mx + 1.75, my + 0.9, 1), (mx + 1.85, my - 1.2, 3))):
        p = pirate(kk, "laugh", loc=(px, py, GZ))
        p.root.rotation_euler = (0, 0, LR((px, py), (mx - 0.5, my - 4.0)))
        K.alive([p], 1, n, seed=31 + k, look=False, idle=False)
        CP.sit_ground(p, 1, CZ)
        dr = CP.drum(f"S19drum{k}")
        hold(p, dr, "L", loc=(0.05, -0.15, -0.86), rot=(D(70), 0, 0))
        p.pose(1, armL=(-80, 0, -30))
        f, j = 1 + 2 * k, 0
        while f < n + 25:
            p.pose(f, armR=(-100 if j % 2 else -55, 0, 34), neck=(-14 if j % 2 else -6, 0, 0))
            j += 1
            f += 4
        drummers.append(p)
    cp = capt("laugh", loc=(mx + 2.6, my - 0.1, GZ))
    cp.root.rotation_euler = (0, 0, LR((mx + 2.6, my - 0.1), (mx - 0.5, my - 4.5)))
    K.alive([cp], 1, n, seed=33, look=False)
    cu = CP.cup("S19cup")
    hold_up(cp, cu, "R", [(1, -150, -10, 0), (n, -158, -14, 0)], loc=(0.0, -0.06, -0.84))
    K.talk(cp, 1, n, faces=("laugh", "talk"), every=5, amp=10, seed=4)
    K.cam_path(x, [(1, (mx + 1.4, my - 6.0, 2.6), (mx + 0.2, my + 0.2, 0.7), 28),
                   (n, (mx + 1.1, my - 5.6, 2.3), (mx + 0.2, my + 0.1, 0.8), 28)])
    K.fill_light("S19fill", (mx + 1.2, my - 4.0, 3.2), (mx + 0.6, my, 1.0), power=320, color="#FFC890", size=3.0)
    K.fill_light("S19moon", (mx - 3.0, my - 5.0, 6.0), (mx, my, 1.0), power=260, color="#A8C0FF", size=5.0)
    FX.aim_all()


def s20(x):  # befiehlt er ihnen, leise zu sein. — night: "PSST!", the pirates freeze
    setup("night")
    n = x.n
    mx, my = W.MAT_SPOT[0], W.MAT_SPOT[1]
    cx, cy = mx + 0.1, my - 1.1
    ca = caesar("angry", loc=(cx, cy, GZ))
    K.alive([ca], 1, n, seed=34, look=False)
    f_s = max(6, min(n - 12, x.fw("leise", d=0.35) - 2))
    CP.shush(ca, f_s, hold_to=n)
    face(ca, f_s, "determined")
    FX.say(ca, "PSST!", f_s + 1, hold=26, size=0.2, anchor=(cx + 0.15, cy - 0.2, GZ + 2.4))
    ps = []
    for k, (px, py, kk) in enumerate(((cx - 0.75, cy - 2.6, 1), (cx + 0.75, cy - 2.8, 3))):
        p = pirate(kk, "laugh", loc=(px, py, GZ))
        rz = LR((px, py), (cx, cy))
        p.root.rotation_euler = (0, 0, rz)
        K.alive([p], 1, n, seed=35 + k, look=False, idle=False)
        CP.sit_ground(p, 1, CZ)
        dr = CP.drum(f"S20drum{k}")
        hold(p, dr, "L", loc=(0.05, -0.15, -0.86), rot=(D(70), 0, 0))
        p.pose(1, armL=(-80, 0, -30), armR=(-55, 0, 34), neck=(-8, 0, 0))
        p.pose(f_s - 4, armR=(-60, 0, 34))
        p.pose(f_s, armR=(-104, 0, 34), neck=(-4, 0, 0))              # frozen mid-beat
        p.pose(n, armR=(-104, 0, 34), neck=(2, 0, 0))
        face(p, f_s + 1, "shock")
        face(p, f_s + 12, "worried")
        ps.append(p)
    K.cam_path(x, [(1, (cx + 0.3, cy - 6.0, 1.9), (cx, cy, 1.4), 32),
                   (n, (cx + 0.1, cy - 5.4, 1.95), (cx, cy, 1.45), 33)])
    K.handheld(bpy.data.objects.get("Cam_target"), n, amp=0.015)
    K.fill_light("S20fill", (cx + 0.6, cy - 3.6, 3.0), (cx, cy, 2.0), power=320, color="#FFC890", size=3.0)
    K.fill_light("S20moon", (cx - 3.0, cy - 4.0, 6.0), (cx, cy, 1.2), power=260, color="#A8C0FF", size=5.0)
    FX.aim_all()


def s21(x):  # Und immer wieder — golden: Caesar wags his finger, laughing
    setup("golden")
    n = x.n
    circle = fire_circle(n, faces=("smile", "laugh", "smile", "laugh", "smile"), seats=(0, 1, 2, 3, 4))
    fire_fx(n)
    for i, (ch, rz) in enumerate(circle):
        seat_laugh(ch, 2 + 2 * i, n, W.SEAT_H, seed=i) if i % 2 else turn_head(ch, 1, (0.9, 0.3), rz)
    ca = caesar("laugh", loc=(0.9, 0.3, GZ), rz=D(-6))
    K.alive([ca], 1, n, seed=36, look=False)
    CP.wag_finger(ca, 3, n, "R")
    ca.pose(1, armL=(-14, 0, 8))
    K.talk(ca, 1, n, faces=("laugh", "smirk"), every=7, amp=6, seed=5)
    K.cam_path(x, [(1, (1.6, -4.0, 2.4), (0.8, 0.3, 1.65), 30),
                   (n, (1.3, -3.4, 2.35), (0.8, 0.3, 1.68), 31)])
    K.fill_light("S21fill", (1.4, -3.0, 3.0), (0.9, 0.3, 2.2), power=200, color="#FFD0A0", size=3.0)
    FX.aim_all()


def s22(x):  # sagt er lachend, dass — Caesar on a barrel points at one pirate after the other
    setup("golden")
    n = x.n
    bx, by = 0.0, -1.2
    W.barrel("S22barrel", (bx, by, CZ), None, s=0.8)
    btop = CZ + 0.855 * 0.8 + 0.01
    ca = caesar("laugh", loc=(bx, by, btop + 0.02))
    K.alive([ca], 1, n, seed=37, look=False)
    seats = [(-1.4, -3.1, 1), (-0.5, -3.6, 2), (0.5, -3.6, 0), (1.4, -3.1, 4)]
    ps = []
    for k, (px, py, kk) in enumerate(seats):
        p = capt("laugh", loc=(px, py, GZ)) if kk == 0 else pirate(kk, "laugh", loc=(px, py, GZ))
        rz = LR((px, py), (bx, by))
        p.root.rotation_euler = (0, 0, rz)
        K.alive([p], 1, n, seed=38 + k, look=False, idle=False)
        CP.sit_ground(p, 1, CZ, lean=-6)
        p.pose(1, armL=(-30, 0, -8), armR=(-30, 0, 8))
        ps.append((p, rz))
    f0 = 3
    step = max(6, (n - f0) // 4)
    for k, (p, rz) in enumerate(ps):
        f = f0 + k * step
        tx, ty = seats[k][0], seats[k][1]
        rz_c = LR((bx, by), (tx, ty))
        key(ca.root, f, rot=(0, 0, rz_c))
        key(ca.root, f + step - 2, rot=(0, 0, rz_c))
        ca.pose(f, armR=(-62, 0, 0))
        ca.pose(f + 3, armR=(-70, 0, 4))
        ca.pose(f + step - 2, armR=(-66, 0, 0))
        p.pose(f + 1, neck=(-14, 0, 0))                               # the one pointed at laughs harder
        face(p, f + 1, "laugh")
        seat_laugh(p, f + 1, f + step + 2, 0.19 * p.s - 0.02 * p.s, seed=k)
    smooth(ca.root)
    K.talk(ca, 1, n, faces=("laugh", "smirk"), every=6, amp=5, seed=6)
    K.cam_path(x, [(1, (0.3, -7.6, 1.3), (bx, by, 1.82), 26),
                   (n, (-0.3, -7.0, 1.35), (bx, by, 1.85), 26)])
    K.fill_light("S22fill", (0.3, -5.5, 2.6), (bx, by, 2.6), power=240, color="#FFD0A0", size=3.0)
    FX.aim_all()


def s23(x):  # er sie alle bestrafen wird. — close: smirk -> determined, fist in the palm, "ALLE!"
    setup("golden")
    n = x.n
    bx, by = 0.0, -1.2
    W.barrel("S23barrel", (bx, by, CZ), None, s=0.8)
    btop = CZ + 0.855 * 0.8 + 0.01
    ca = caesar("smirk", loc=(bx, by, btop + 0.02))
    K.alive([ca], 1, n, seed=39, look=False)
    f_a = max(6, min(n - 10, x.fw("alle", d=0.3)))
    ca.pose(1, armL=(-20, 0, 4), armR=(-20, 0, -4), neck=(0, 0, 0))
    ca.pose(f_a - 4, armL=(-70, 0, -30), armR=(-55, 0, 45))
    for k in range(3):                                                # fist into the palm
        ca.pose(f_a + k * 8, armR=(-78, 0, 30), armL=(-74, 0, -30))
        ca.pose(f_a + k * 8 + 4, armR=(-60, 0, 44), armL=(-72, 0, -30))
    ca.pose(f_a, neck=(8, 0, 0))
    ca.pose(n, neck=(10, 0, 0))
    face(ca, f_a - 2, "determined")
    FX.say(ca, "ALLE!", f_a, hold=24, size=0.16, anchor=(bx, by - 0.15, btop + 2.38), col="#E8302E")
    fire_fx(n)
    K.cam_path(x, [(1, (0.45, -4.2, 2.85), (bx, by, 2.62), 32),
                   (n, (0.2, -3.9, 2.85), (bx, by, 2.64), 33)])
    K.fill_light("S23fill", (0.6, -3.2, 3.4), (bx, by, 3.0), power=160, color="#FFD0A0", size=2.5)
    FX.aim_all()


def s24(x):  # Die Piraten finden das witzig. — the pirates roar with laughter, one falls off his log
    setup("golden")
    n = x.n
    circle = fire_circle(n, faces=("laugh",) * 5)
    fire_fx(n)
    for i, (ch, rz) in enumerate(circle):
        if i == 3:
            continue
        seat_laugh(ch, 1 + 2 * i, n, W.SEAT_H, seed=10 + i)
    p3, _rz = circle[3]
    seat_laugh(p3, 1, x.f(0.4), W.SEAT_H, seed=20)
    f_f = x.f(0.45)
    S = p3.s
    key(p3.hips, f_f, loc=(0, 0, W.SEAT_H + 0.02 * S), rot=(D(-15), 0, 0))
    key(p3.hips, f_f + 6, loc=(0, 0, 0.5 * W.SEAT_H), rot=(D(-70), 0, 0))
    key(p3.hips, f_f + 9, loc=(0, 0, 0.19 * S), rot=(D(-84), 0, 0))       # lands on his back
    key(p3.hips, f_f + 11, loc=(0, 0, 0.22 * S), rot=(D(-80), 0, 0))
    key(p3.hips, f_f + 13, loc=(0, 0, 0.19 * S), rot=(D(-84), 0, 0))
    key(p3.hips, n, loc=(0, 0, 0.19 * S), rot=(D(-84), 0, 0))
    p3.pose(f_f + 6, legL=(-110, 0, 8), legR=(-100, 0, -8), armL=(-150, 0, -20), armR=(-150, 0, 20))
    p3.pose(n, legL=(-120, 0, 10), legR=(-96, 0, -10), armL=(-40, 0, -30), armR=(-40, 0, 30))
    FX.puff((W.fire_seat(3)[0][0], W.fire_seat(3)[0][1], CZ + 0.1), f_f + 9, n=5, color="#D8C8A0", size=0.04)
    K.cam_path(x, [(1, (0.4, -5.0, 2.6), (0.0, 4.0, 0.9), 26),
                   (n, (0.2, -3.2, 2.3), (0.0, 4.0, 1.0), 30)])
    K.fill_light("S24fill", (0.4, -1.5, 3.0), (0.0, 4.0, 1.6), power=220, color="#FFD0A0", size=3.0)
    FX.aim_all()


def s25(x):  # Ein Fehler. Denn — fast push-in on Caesar's face
    setup("golden")
    n = x.n
    circle = fire_circle(n, faces=("laugh",) * 5)
    fire_fx(n)
    for i, (ch, rz) in enumerate(circle):
        seat_laugh(ch, 1 + i, n, W.SEAT_H, seed=30 + i)
    ca = caesar("determined", loc=(0.9, 0.3, GZ), rz=D(-4))
    K.alive([ca], 1, n, seed=40, look=False)
    CP.arms_crossed(ca, 1, hold_to=n)
    ca.pose(1, neck=(0, 0, 0))
    ca.pose(n, neck=(6, 0, 0))
    face(ca, x.f(0.55), "smirk")
    K.cam_path(x, [(1, (1.2, -4.8, 2.5), (0.9, 0.3, 1.5), 30),
                   (n, (0.95, -1.95, 2.5), (0.9, 0.3, 2.1), 38)], ease=False)
    K.fill_light("S25fill", (1.3, -2.5, 3.0), (0.9, 0.3, 2.4), power=150, color="#FFC890", size=2.5)
    FX.aim_all()


def s26(x):  # kaum ist er frei, — the beach: silver chests, Caesar walks to the boat waving, the pirates wave
    setup()
    n = x.n
    W.bob("cp_boat", 1, n, amp=0.8, seed=6, period=26)
    W.chest("S26chestA", (-5.4, -12.4, W.BEACH_Z), D(15), None, open_=True, full=True)
    W.chest("S26chestB", (-4.4, -11.3, W.BEACH_Z), D(-10), None, open_=True, full=True)
    ca = caesar("smile")
    ca.walk(1, n, (-3.2, -10.6, BZ), (-2.7, -13.2, BZ), step_frames=10)
    f, k = 1, 0
    while f < n + 60:                                                 # waving back while walking
        ca.pose(f, armL=(-160, 0, 26 if k % 2 else -4))
        k += 1
        f += 5
    ca.pose(1, neck=(0, 0, 0))
    ca.pose(x.f(0.4), neck=(0, 0, 30))
    face(ca, x.f(0.45), "smirk")
    c0 = CP.make_companion("Comp0", 0, face="smile", loc=(-1.6, -13.5, BZ), rot_z=D(160))
    c1 = CP.make_companion("Comp1", 1, face="smile")
    W.on_deck(c1, "cp_boat", 0.0, -0.7, 0.125, NORTH)
    K.alive([c0], 1, n, seed=41, look=False)
    K.alive([c1], 1, n, seed=42, look=False, idle=False)
    sit_on(c1, 1, 0.48 - 0.145)
    c1.pose(1, armL=(-40, 0, -6), armR=(-40, 0, 6))
    c0.pose(1, armL=(-30, 0, -10), armR=(-30, 0, 10))
    K.wave(c0, 6, n + 20, side="R", amp=20)
    cp = capt("laugh", loc=(-5.6, -9.6, BZ), rz=D(15))
    p2 = pirate(2, "smile", loc=(-0.9, -9.4, BZ), rz=D(-10))
    p1 = pirate(1, "laugh", loc=(-4.6, -10.3, BZ), rz=D(20))
    K.alive([cp, p2], 1, n, seed=43, look=False)
    K.alive([p1], 1, n, seed=44, look=False, idle=False)
    K.wave(cp, 2, n + 20, side="L", amp=30)
    K.wave(p2, 5, n + 20, side="R", amp=24)
    K.crouch(p1, 1, depth=0.3, lean=26)                               # already admiring the silver
    p1.pose(1, armL=(-50, 0, -10), armR=(-50, 0, 10))
    FX.sparkles((-4.4, -11.3, W.BEACH_Z + 0.65), 4, n=8, spread=0.45)
    K.cam_path(x, [(1, (-1.8, -21.0, 2.2), (-2.8, -12.5, 0.95), 30),
                   (n, (-2.2, -19.8, 2.1), (-2.8, -12.5, 0.95), 30)])
    K.fill_light("S26fill", (-2.0, -17.0, 3.4), (-2.8, -12.5, 1.8), power=280, size=4.0)
    FX.aim_all()


def s27(x):  # holt er sich Schiffe, — Roman warships race north, Caesar at the bow pointing
    setup()
    n = x.n
    p0, p1 = (-30.0, -75.0, 0.0), (-30.0, -68.0, 0.0)
    W.sail("cp_roman1", 1, n, p0, p1)
    W.wake("S27wake1", "cp_roman1")
    W.bob("cp_roman1", 1, n, amp=1.2, seed=7, period=26)
    W.row("cp_roman1", 1, n, 10, period=12)
    W.sail("cp_roman2", 1, n, (-21.0, -83.0, 0.0), (-21.0, -76.0, 0.0))
    W.wake("S27wake2", "cp_roman2")
    W.row("cp_roman2", 1, n, 10, period=12)
    ca = caesar("determined")
    W.on_deck(ca, "cp_roman1", 0.0, -4.6, RDECK, 0.0)
    K.alive([ca], 1, n, seed=45, look=False)
    K.point(ca, 4, side="R", up=12, hold_to=n)
    ca.pose(1, armL=(-6, 0, 4))
    legs = []
    for k, (lx, ly) in enumerate(((-0.9, -3.3), (0.9, -2.9), (0.0, -1.7))):
        lg = CP.make_legionary(f"Leg{k}", k)
        W.on_deck(lg, "cp_roman1", lx, ly, RDECK, 0.0)
        legs.append(lg)
    K.alive(legs, 1, n, seed=46, look=False)
    for lg in legs:
        lg.pose(1, armL=(-8, 0, -4))
    face(ca, x.f(0.5), "smirk")
    yc0, yc1 = p0[1] + 4.6, p1[1] + 4.6
    K.cam_path(x, [(1, (-28.2, -63.0, 3.6), (-30.0, yc0, 1.95), 30),
                   (n, (-28.6, -58.3, 3.5), (-30.0, yc1, 2.37), 30)], ease=False)
    K.fill_light("S27fill", (-28.0, -60.0, 4.5), (-30.0, yc1, 2.8), power=300, size=3.0)
    FX.aim_all()


def s28(x):  # fängt die ganze Bande — the pirates tied in a row on the beach, Caesar inspects them
    setup()
    n = x.n
    row = [(-3.0, 0, "angry"), (-1.6, 1, "sad"), (-0.2, 2, "worried"), (1.2, 3, "sad"), (2.6, 4, "worried")]
    for k, (px, kk, fc) in enumerate(row):
        p = capt(fc, loc=(px, -11.0, BZ)) if kk == 0 else pirate(kk, fc, loc=(px, -11.0, BZ))
        K.alive([p], 1, n, seed=50 + k, look=False, idle=False)
        CP.sit_ground(p, 1, W.BEACH_Z, lean=-4)
        CP.tied(p, 1)
        p.pose(1, neck=(12, 0, 0))
        p.pose(n, neck=(10, 0, 0))
    legs = []
    for k, (lx, ly) in enumerate(((-2.3, -9.4), (0.5, -9.2), (2.0, -9.5))):
        lg = CP.make_legionary(f"Leg{k}", k, loc=(lx, ly, BZ), rot_z=D(-5 + 5 * k))
        legs.append(lg)
    K.alive(legs, 1, n, seed=55, look=False)
    for lg in legs:
        lg.pose(1, armL=(-8, 0, -4))
    ca = caesar("smirk")
    ca.walk(1, n, (-3.6, -12.6, BZ), (-0.9, -12.6, BZ), step_frames=10, swing=22)
    f = 1
    while f < n + 50:
        ca.pose(f, armL=(24, 0, -10), armR=(24, 0, 10), neck=(0, 0, -55))   # hands behind the back, face to us
        f += 10
    K.cam_path(x, [(1, (-2.6, -18.4, 1.9), (-2.2, -11.5, 1.05), 28),
                   (n, (-0.6, -18.0, 1.9), (-0.4, -11.4, 1.05), 28)])
    K.fill_light("S28fill", (-1.0, -15.5, 3.0), (-1.0, -11.5, 1.6), power=280, size=4.0)
    FX.aim_all()


def s29(x):  # und nimmt sich sein Silber zurück. — Caesar lifts a silver chest overhead, sparkles
    setup()
    n = x.n
    cx, cy = W.SILVER_SPOT[0], W.SILVER_SPOT[1] - 2.4
    ca = caesar("determined", loc=(cx, cy, GZ))
    K.alive([ca], 1, n, seed=56, look=False)
    chs = W.chest("S29chest", (0, 0, 0), 0.0, None, open_=False, full=False, s=0.8)
    K.hide("S29chest_sh")
    f_up = x.f(0.4)
    chest_lift(ca, chs, [(1, -38), (6, -45), (f_up, -174), (n, -176)])
    K.crouch(ca, 1, depth=0.12, lean=8)
    K.stand(ca, f_up - 4)
    face(ca, f_up, "proud")
    face(ca, f_up + 10, "laugh")
    FX.sparkles((cx, cy - 0.1, GZ + 3.3), f_up + 1, n=14, spread=0.8)
    FX.sparkles((cx, cy - 0.1, GZ + 3.1), f_up + 9, n=10, spread=0.9, seed=5)
    legs = []
    for k, (lx, ly) in enumerate(((cx - 1.9, cy + 0.9), (cx + 1.9, cy + 1.0))):
        lg = CP.make_legionary(f"Leg{k}", k, loc=(lx, ly, GZ), rot_z=D(25 if k == 0 else -25))
        legs.append(lg)
    K.alive(legs, 1, n, seed=57, look=False)
    K.cheer(legs, f_up + 2, n)
    K.cam_path(x, [(1, (cx + 0.6, cy - 5.4, 2.2), (cx, cy, 1.72), 28),
                   (n, (cx + 0.3, cy - 4.6, 2.3), (cx, cy, 1.72), 28)])
    K.fill_light("S29fill", (cx + 0.6, cy - 4.0, 3.2), (cx, cy, 2.6), power=200, size=3.0)
    FX.aim_all()


def s30(x):  # Wie aus diesem frechen — on a Roman ship's bow, the harbour town behind him
    setup()
    n = x.n
    p0, p1 = (290.0, 200.0, 0.0), (290.0, 206.0, 0.0)
    W.sail("cp_roman1", 1, n, p0, p1)
    W.wake("S30wake", "cp_roman1")
    W.bob("cp_roman1", 1, n, amp=0.8, seed=8, period=30)
    W.row("cp_roman1", 1, n, 10, period=16)
    ca = caesar("proud")
    W.on_deck(ca, "cp_roman1", 0.0, -4.8, RDECK, NORTH)               # at the bow, facing the crew (south)
    K.alive([ca], 1, n, seed=58, look=False)
    CP.hands_hips(ca, 1)
    f_p = x.f(0.45)
    ca.pose(f_p - 4, armR=(-60, 0, -10))
    ca.pose(f_p, armR=(-150, 0, -6))                                  # arm up: "this way!"
    ca.pose(n, armR=(-154, 0, -6), armL=(-12, 0, 30))
    face(ca, f_p, "smirk")
    legs = []
    for k, (lx, ly) in enumerate(((1.6, -3.6), (1.15, -2.3))):
        lg = CP.make_legionary(f"Leg{k}", k)
        W.on_deck(lg, "cp_roman1", lx, ly, RDECK, D(-15 if k == 0 else 15))
        legs.append(lg)
    K.alive(legs, 1, n, seed=59, look=False)
    K.cheer(legs, f_p + 2, n)
    def cpos(f, off):
        t = (f - 1) / max(1, n - 1)
        y = p0[1] + (p1[1] - p0[1]) * t
        return (p0[0] + off[0], y + off[1], off[2])
    K.cam_path(x, [(1, cpos(1, (1.4, -1.0, 3.4)), cpos(1, (0.0, 4.8, 2.2)), 28),
                   (n, cpos(n, (1.2, 0.4, 3.3)), cpos(n, (0.0, 4.8, 2.25)), 28)], ease=False)
    K.fill_light("S30fill", cpos(n, (1.0, 1.5, 4.0)), cpos(n, (0.0, 4.8, 3.0)), power=280, size=3.0)
    FX.aim_all()


def s31(x):  # jungen Mann der — he steps onto the quay, citizens cheer, petals
    setup()
    n = x.n
    qy = W.QUAY_Y
    ca = caesar("smile")
    ca.walk(1, n, (300.0, qy + 1.4, TZ), (300.0, qy + 4.2, TZ), step_frames=10)
    f, k = 1, 0
    while f < n + 60:
        ca.pose(f, armR=(-150, 0, -26 if k % 2 else 4))
        k += 1
        f += 5
    face(ca, x.f(0.5), "laugh")
    cits = []
    for k, (cx, cy) in enumerate(((297.3, qy + 5.6), (302.7, qy + 5.4), (296.4, qy + 7.6), (303.6, qy + 7.3),
                                  (298.2, qy + 8.8), (301.9, qy + 9.0))):
        c = CP.make_citizen(f"Cit{k}", k, loc=(cx, cy, TZ), face="excited")
        c.root.rotation_euler = (0, 0, LR((cx, cy), (300.0, qy + 2.5)))
        cits.append(c)
    K.alive(cits, 1, n, seed=60, look=False)
    K.cheer(cits, 2, n, seed=4)
    K.confetti((300.0, qy + 4.0, TZ), 1, n=45, spread=3.5, seed=7, dur=50, h=4.5,
               cols=["#FF5A8A", "#FFFFFF", "#FFD23F", "#E84A5F"])
    K.cam_path(x, [(1, (300.8, qy + 10.4, 2.6), (300.0, qy + 4.0, 1.95), 30),
                   (n, (300.6, qy + 9.8, 2.55), (300.0, qy + 4.0, 1.95), 31)])
    K.fill_light("S31fill", (300.6, qy + 8.0, 3.6), (300.0, qy + 4.0, 2.6), power=280, size=3.0)
    FX.aim_all()


def s32(x):  # mächtigste Mann Roms wurde, hörst du — on the plaza, the crowd cheers, the temple behind him
    setup()
    n = x.n
    py = W.PLAZA[1]
    ca = caesar("proud")
    ca.walk(1, n, (300.0, py + 4.8, TZ), (300.0, py + 3.0, TZ), step_frames=10, swing=24)
    f, k = 1, 0
    f_sw = 1 + 10 * ((n // 2) // 10)                                  # switch arms on a step frame
    while f < n + 60:
        side = "R" if f < f_sw else "L"
        ca.pose(f, **{"arm" + side: (-150, 0, (-1 if side == "R" else 1) * (24 if k % 2 else 2))})
        if f >= f_sw:
            ca.pose(f, armR=(-12, 0, -4))
        k += 1
        f += 5
    face(ca, x.f(0.4), "smile")
    cits = []
    for k, (cx, cy) in enumerate(((296.6, py + 1.0), (303.4, py + 1.2), (296.0, py + 3.4), (304.0, py + 3.6),
                                  (297.2, py + 6.0), (302.8, py + 6.2), (295.4, py + 6.8), (304.6, py + 6.4))):
        c = CP.make_citizen(f"Cit{k}", k + 2, loc=(cx, cy, TZ), face="excited")
        c.root.rotation_euler = (0, 0, LR((cx, cy), (300.0, py + 3.5)))
        cits.append(c)
    K.alive(cits, 1, n, seed=61, look=False)
    K.cheer(cits[:4], 2, n, seed=5)
    K.clap(cits[4:], 3, n, seed=6)
    legs = []
    for k, lx in enumerate((298.3, 301.7)):
        lg = CP.make_legionary(f"Leg{k}", k, loc=(lx, py + 8.4, TZ))
        legs.append(lg)
    K.alive(legs, 1, n, seed=62, look=False)
    for lg in legs:
        lg.pose(1, armL=(-8, 0, -4))
    K.confetti((300.0, py + 4.0, TZ), 1, n=40, spread=4.0, seed=9, dur=60, h=5.0,
               cols=["#FF5A8A", "#FFFFFF", "#FFD23F", "#E84A5F"])
    K.cam_path(x, [(1, (300.6, py - 4.0, 2.4), (300.0, py + 4.0, 1.85), 30),
                   (n, (300.3, py - 3.0, 2.6), (300.0, py + 3.0, 1.9), 30)])
    K.fill_light("S32fill", (300.6, py - 1.0, 3.6), (300.0, py + 3.0, 2.6), power=280, size=3.0)
    FX.aim_all()


def s33(x):  # in unserer Folge über das — at the top of the temple steps, arms up, crane up over the city
    setup()
    n = x.n
    tx, ty, tz = W.TEMPLE_TOP
    ca = caesar("proud", loc=(tx, ty, tz))
    K.alive([ca], 1, n, seed=63, look=False)
    ca.pose(1, armL=(-20, 0, 6), armR=(-20, 0, -6))
    ca.pose(6, armL=(-160, 0, 24), armR=(-160, 0, -24))
    ca.pose(n, armL=(-164, 0, 22), armR=(-164, 0, -22))
    face(ca, 8, "laugh")
    cits = []
    for k in range(10):
        cx = 293.0 + k * 1.55
        cy = 268.6 - (k % 2) * 1.4
        c = CP.make_citizen(f"Cit{k}", k + 4, loc=(cx, cy, TZ))
        c.root.rotation_euler = (0, 0, LR((cx, cy), (tx, ty)))
        cits.append(c)
    K.alive(cits, 1, n, seed=64, look=False)
    K.cheer(cits, 2, n, seed=7)
    K.cam_path(x, [(1, (tx + 0.6, ty - 5.3, tz + 1.8), (tx, ty, tz + 0.88), 30),
                   (0.45, (tx + 1.4, ty - 10.0, tz + 4.0), (tx, ty - 1.0, tz + 0.2), 28),
                   (n, (tx + 2.5, ty - 19.5, tz + 8.8), (tx, ty - 2.5, tz - 0.8), 26)])
    K.fill_light("S33fill", (tx + 0.8, ty - 4.0, tz + 3.0), (tx, ty, tz + 1.8), power=300, size=3.0)
    FX.aim_all()


def s34(x):  # alte Rom, Link in der Bio. — close: Caesar points down to the link, smirk, nod
    setup()
    n = x.n
    tx, ty, tz = W.TEMPLE_TOP
    ca = caesar("smirk", loc=(tx, ty, tz))
    K.alive([ca], 1, n, seed=65, look=False)
    f_l = max(6, min(n - 20, x.fw("Link", d=0.3) - 2))
    ca.pose(1, armL=(-160, 0, 22), armR=(-160, 0, -22))
    ca.pose(f_l - 6, armL=(-20, 0, 6), armR=(-70, 0, 0))
    ca.pose(f_l, armR=(-42, 0, 8))                                    # pointing down at the link
    for k in range(3):
        ca.pose(f_l + 4 + k * 8, armR=(-36, 0, 8))
        ca.pose(f_l + 8 + k * 8, armR=(-44, 0, 8))
    ca.pose(n, armR=(-40, 0, 8), armL=(-12, 0, 6))
    ca.pose(f_l, neck=(10, 0, 0))
    K.nod(ca, f_l + 6, n=2, amp=10)
    face(ca, 4, "smile")
    face(ca, f_l, "smirk")
    K.blink(ca, [f_l + 26])
    K.cam_path(x, [(1, (tx + 0.3, ty - 3.9, tz + 2.1), (tx, ty, tz + 1.42), 32),
                   (n, (tx + 0.1, ty - 3.4, tz + 2.05), (tx, ty, tz + 1.45), 33)])
    K.fill_light("S34fill", (tx + 0.6, ty - 3.0, tz + 3.0), (tx, ty, tz + 1.8), power=200, size=2.5)
    FX.aim_all()


SHOTS = K.bind(V, [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19,
                   s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31, s32, s33, s34], no_stop_cut=True)
