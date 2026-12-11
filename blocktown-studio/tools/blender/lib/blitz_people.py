"""Characters of the BLITZ / RANGER world (videos/04-blitz): ROY the park ranger (the hero: struck by lightning
seven times, always fine), other RANGERS, park VISITORS (also the museum guests and the people who step away
from him in a storm) and the gestures of this story (zap, dazed, thumbs up, hat flying off, panic, umbrella,
fishing rod, beating out the flame on his hair).

    from lib import blitz_people as BP
    roy = BP.make_roy((x, y, z), rot_z, face="proud")              # hat=False indoors
    BP.act(roy, 1, n, seed=3, changes=[(12, "shock")])             # alive + faces + blinks that respect changes
    BP.zap(roy, f)            # struck: soot face, hair on end, hat hops, arms flung out and shaking, then dazed
    BP.dazed(roy, f0, f1)     # wobbling + little stars around the head
    BP.thumbs_up(roy, f)      BP.panic(ch, f0, f1)      BP.hat_off(roy, f, p_land)
    r = BP.make_ranger("Rng0", 0, (x, y, z), rot_z)               # k = 0 (man, moustache), 1 (woman, bun)
    v = BP.make_visitor("Vis3", 3, (x, y, z), rot_z, face="smile") # k = 0..5 (6 outfits)

Textures: tools/textures/make_textures_blitz.py (rs_rng_*, rs_vis0..5_*, face_rs_*). Nobody is ever hurt: a
strike gives a white flash, soot, hair standing on end and a dazed grin.
"""
import math
import random

import bpy

from . import core as _core
from . import kit as K
from .core import box, cylinder, cone, empty, sphere, mat, key, smooth, linear, key_visible
from .rig import body, nearest, short_hair, shoes, shirt_collar, hold, frustum, glasses, cap, hair_flat, hair_long, \
    bun, bumpy, hair_spiky
from .tex import decal
from .blitz_ranger import campaign_hat_geo, P

D = math.radians
# expressions drawn by make_textures_blitz.py: keep the lists identical
ROY_EXPRS = ["neutral", "smile", "proud", "shock", "scared", "worried", "suspicious", "determined", "sad", "closed",
             "talk", "laugh", "sootshock", "dazed", "sootgrin", "grimace"]
RNG_EXPRS = ["neutral", "smile", "shock", "scared", "worried", "laugh", "closed", "curious", "talk", "sad"]
VIS_EXPRS = ["neutral", "smile", "shock", "scared", "worried", "laugh", "closed", "curious", "talk", "sad",
             "excited"]
SKINS = ["#F0C8A4", "#E8B48A", "#D89A70", "#B87A52", "#8A5A3A", "#F4D0B0"]
SHIRT_TOP = "#A9B28E"
OLIVE = "#57623C"


def _torso(nm):
    return (f"{P}{nm}_front.png", f"{P}{nm}_back.png", f"{P}{nm}_side.png")


def _start(ch, f):
    ch.set_face(0, nearest(ch, f))
    ch._face0 = nearest(ch, f)
    return ch


BLINKABLE = ("neutral", "smile", "sad", "determined", "worried", "proud", "scared", "suspicious", "talk",
             "curious", "excited", "sootgrin")


def act(ch, f0, f1, seed=5, look=True, changes=(), blink=True):
    """Never frozen (kit.alive: breathing, weight shifts, glances) + face changes [(frame, expr), ...] + blinks
    that never undo a face change (kit.alive's own blinks would bring the first face back)."""
    K.alive([ch], f0, f1, seed=seed, look=look, blink=False)
    tl = [(0, getattr(ch, "_face0", ch.current_face))] + sorted((max(1, f), nearest(ch, e)) for f, e in changes)
    for f, e in tl[1:]:
        ch.set_face(f, e)
    if not blink or "closed" not in ch.faces:
        return ch
    r = random.Random(seed * 7 + 1)
    f = f0 + r.randint(8, 26)
    while f < f1 - 4:
        cur = [e for fr, e in tl if fr <= f][-1]
        nxt = min([fr for fr, e in tl if fr > f] + [10 ** 6])
        if cur in BLINKABLE and f + 4 < nxt:
            ch.set_face(f, "closed")
            ch.set_face(f + 3, cur)
        f += r.randint(40, 75)
    return ch


def seated(ch, f0, f1, seat_h):
    """Keeps a SITTING character seated for the whole shot: kit.alive's breathing keys the hips at standing height
    every 24 frames (a driver rose through the cab roof); re-keys those same frames at seat height (+ a light
    breath) and keeps the legs forward. Call it after act() and K.sit(), before zap()."""
    S = ch.s
    f, up = f0, True
    while f < f1:
        key(ch.hips, f, loc=(0, 0, seat_h + 0.02 * S + (0.008 * S if up else 0.0)))
        ch.pose(f, legL=(-90, 0, 0), legR=(-90, 0, 0))
        up = not up
        f += 24
    return ch


# =============================================================================== hats and details
def ranger_hat(ch, col="#B8925A"):
    """The flat-brimmed campaign hat, fixed on the head (pivot <name>_hat on the neck, brim at the top of the
    forehead, tilted a little up at the front). ch.hat = pivot (hat_off / zap make it fly)."""
    S = ch.s
    piv = empty(f"{ch.name}_hat", (0, 0.0, 0.5 * S), ch.neck, ch.coll)
    piv.rotation_euler = (D(-4), 0, 0)
    campaign_hat_geo(f"{ch.name}_hatg", S, piv, ch.coll, col=col)
    ch.hat = piv
    ch.hat_home = ((0, 0.0, 0.5 * S), (D(-4), 0, 0))
    return piv


def zap_hair(ch, color="#4A3020", n=13, seed=4):
    """Hair standing on end after a strike (hidden at first): straight spikes all over the head, charred tips.
    ch.zaphair = group (zap shows it)."""
    r = random.Random(seed)
    S = ch.s
    g = empty(f"{ch.name}_zaph", (0, 0, 0.5 * S), ch.neck, ch.coll)
    m1 = mat(color, rough=0.7, noise=0.1)
    m2 = mat("#2A2A2E", rough=0.8)
    for k in range(n):
        a = 2 * math.pi * k / n + r.uniform(-0.15, 0.15)
        rr = r.uniform(0.05, 0.24) * S
        x, y = math.cos(a) * rr, math.sin(a) * rr * 0.9
        h = r.uniform(0.2, 0.32) * S
        tilt = rr / S * 1.6
        c = cone(f"{ch.name}_zaph{k}", 0.06 * S, h, (x, y, h * 0.42), m1 if k % 3 else m2, g,
                 rot=(-math.sin(a) * tilt, math.cos(a) * tilt, 0), verts=5)
        c.name = f"{ch.name}_zaph{k}"
    key_visible(g, 0, False)
    ch.zaphair = g
    return g


def thumb(ch, side="R"):
    """A thumb on the hand (hidden; thumbs_up shows it): sticks up when the arm points forward."""
    S = ch.s
    t = box(f"{ch.name}_thumb{side}", (0.11 * S, 0.17 * S, 0.11 * S), (0, -0.25 * S, -0.72 * S), ch.m_skin,
            ch.limbs["arm" + side], bevel=0.03 * S, coll=ch.coll)
    key_visible(t, 0, False)
    return t


def badge(ch):
    """A little gold badge in relief on the left breast (catches the light: sparkle)."""
    S = ch.s
    return box(f"{ch.name}_badge3d", (0.09 * S, 0.02 * S, 0.11 * S), (0.17 * S, -0.19 * S, 0.62 * S),
               mat("#E2B23A", metal=0.85, rough=0.22), ch.hips, bevel=0.015 * S, coll=ch.coll)


# =============================================================================== Roy and the rangers
def make_roy(loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", name="Roy", hat=True, s=1.08):
    """Roy, the park ranger: grey-green uniform shirt with the gold badge and the pine-tree patch, dark tie, olive
    trousers, brown boots, the flat-brimmed campaign hat (hat=False: bare-headed, indoors), dark brown short hair,
    a hidden thumb (thumbs_up) and hidden hair-on-end (zap)."""
    ch = body(name, s, "#E8B48A", _torso("rng"), arm=f"{P}rng_sleeve.png", leg=f"{P}rng_leg.png", top=SHIRT_TOP,
              pants_top=OLIVE, faces=("rs_roy", ROY_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    short_hair(ch, "#4A3020")
    if hat:
        ranger_hat(ch)
    else:
        ch.hat = None
    shirt_collar(ch, SHIRT_TOP)
    shoes(ch, upper="#6E4424", sole="#2A1A10", lace="#6E4424", toe="#7A4E2A", boot=True)
    badge(ch)
    zap_hair(ch)
    thumb(ch, "R")
    thumb(ch, "L")
    return _start(ch, face)


def make_ranger(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral", hat=True):
    """Another ranger (k = 0: man with a moustache and glasses; k = 1: woman with a bun), same uniform."""
    k = k % 2
    ch = body(name, (1.04, 0.98)[k], SKINS[(k * 3 + 1) % len(SKINS)], _torso("rng"), arm=f"{P}rng_sleeve.png",
              leg=f"{P}rng_leg.png", top=SHIRT_TOP, pants_top=OLIVE, faces=(("rs_rngm", "rs_rngf")[k], RNG_EXPRS),
              default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    if k == 0:
        short_hair(ch, "#2A2420")
        glasses(ch, "#2A2A2E")
    else:
        bun(ch, "#6A3A1E")
    if hat and k == 0:
        ranger_hat(ch)
    else:
        ch.hat = None
    shirt_collar(ch, SHIRT_TOP)
    shoes(ch, upper="#6E4424", sole="#2A1A10", lace="#6E4424", toe="#7A4E2A", boot=True)
    badge(ch)
    return _start(ch, face)


# =============================================================================== visitors
VIS = [  # (torso, face set, scale, skin, top colour, pants top, hair)
    ("vis0", "rs_visa", 1.04, 0, "#B8302A", "#2E4A78", "brown"),      # red plaid shirt, jeans
    ("vis1", "rs_visb", 0.98, 5, "#F2C230", "#3A3A44", "long"),       # yellow raincoat
    ("vis2", "rs_kid", 0.78, 1, "#3A7AC8", "#6A5A3A", "kid"),         # kid, striped tee, shorts
    ("vis3", "rs_visa", 1.02, 3, "#2E8A8A", "#B8A070", "cap"),        # teal windbreaker, backpack, khaki shorts
    ("vis4", "rs_visb", 0.97, 2, "#E88AB0", "#E88AB0", "bun"),        # floral dress
    ("vis5", "rs_old", 1.0, 0, "#8A5A3A", "#7A7A80", "old"),          # old man, cardigan
]


def make_visitor(name, k, loc=(0, 0, 0), rot_z=0.0, coll=None, face="neutral"):
    """A park visitor / museum guest (k = 0..5, see VIS)."""
    tor, fs, s, sk, top, pt, hair = VIS[k % len(VIS)]
    ch = body(name, s, SKINS[sk], _torso(tor), arm=f"{P}{tor}_sleeve.png", leg=f"{P}{tor}_leg.png", top=top,
              pants_top=pt, faces=(fs, VIS_EXPRS), default="neutral", loc=loc, rot_z=rot_z, coll=coll)
    S = ch.s
    if hair == "brown":
        short_hair(ch, "#5A3A22")
    elif hair == "long":
        hair_long(ch, "#C8803A", seed=k, length=0.35)
    elif hair == "kid":
        hair_spiky(ch, "#B8602A", seed=k + 2, n=10)
    elif hair == "cap":
        short_hair(ch, "#2A2420")
        cap(ch, "#D8402A", backwards=False)
    elif hair == "bun":
        bun(ch, "#2A1E16")
    else:
        short_hair(ch, "#D8D4CC")
        glasses(ch, "#5A4A3A")
    if tor == "vis3":
        box(f"{name}_pack", (0.5 * S, 0.24 * S, 0.56 * S), (0, 0.3 * S, 0.4 * S), mat("#E8742A", rough=0.6),
            ch.hips, bevel=0.06 * S, coll=coll)
    shoes(ch, upper=("#3A2A20", "#2A2A30", "#E84A5F", "#5A5A60", "#F2E6C8", "#3A2A20")[k % 6], sole="#2A1A10",
          lace="#F2F2F2", boot=(k % 6) in (0, 5))
    ch.hat = None
    return _start(ch, face)


# =============================================================================== gestures
def thumbs_up(ch, f, side="R", hold_to=None):
    """Thumbs up: the arm comes forward and up (bent, never stiff horizontal), the thumb pops up."""
    sg = 1 if side == "L" else -1
    ch.pose(f - 5, **{"arm" + side: (-30, 0, sg * 4)})
    ch.pose(f, **{"arm" + side: (-112, 0, sg * -14)})
    ch.pose(f + 3, **{"arm" + side: (-104, 0, sg * -10)})
    t = bpy.data.objects.get(f"{ch.name}_thumb{side}")
    if t is not None:
        key_visible(t, max(1, f - 4), True)
    if hold_to:
        ch.pose(hold_to, **{"arm" + side: (-108, 0, sg * -12)})


def panic(ch, f0, f1, every=4, seed=1):
    """Panic: both arms clearly up and flailing (alternating, out of phase), head shaking."""
    r = random.Random(seed)
    f, k = f0, 0
    while f <= f1 + 20:
        j = 1 if k % 2 else -1
        ch.pose(f, armR=(-150 + 8 * j, 0, -14 - 6 * j), armL=(-150 - 8 * j, 0, 14 - 6 * j),
                neck=(r.uniform(-4, 3), 0, 8 * j))
        k += 1
        f += every


def zap(ch, f, hop=0.2, hat_hop=True, hair=True, dur=12, then="dazed", seat=None, arms="up"):
    """Struck by lightning at frame f: soot face (sootshock), whole body jolts up, arms and legs flung out
    sideways and trembling (Y rotation: a star shape; a small tremble every 3 frames, not wild flailing), hair
    standing on end; the hat hops a little off the head and drops back on (hat_hop, a tilt, no spin); after `dur`
    frames he lands, a bit lower, wobbling, face `then` (dazed / sootgrin).
    seat = seat height when sitting (in a car, on a chair): small jolt only, the legs stay forward.
    arms = "up" (flung up and out: a star, for a camera in front) or "out" (flung out sideways and DOWN: for a
    camera at his side, where arms flung up cross the face in profile)."""
    S = ch.s
    z0 = 0.72 * S if seat is None else seat + 0.02 * S
    if seat is not None:
        hop = min(hop, 0.04)                             # the cab roof is just above the hat
    ch.set_face(f, nearest(ch, "sootshock"))
    key(ch.hips, f - 1, loc=(0, 0, z0), rot=(0, 0, 0))
    k = 0
    fr = f
    while fr <= f + dur:
        j = 1 if k % 2 else -1
        key(ch.hips, fr, loc=(0, 0, z0 + hop * S * (1.0 if fr < f + dur - 3 else 0.3) + 0.015 * S * j),
            rot=(0, D(2 * j), D(2 * j)))
        if seat is None:
            ch.pose(fr, armL=(-10, -128 + 6 * j, 0), armR=(-10, 128 - 6 * j, 0), legL=(0, -18 - 4 * j, 0),
                    legR=(0, 18 + 4 * j, 0), neck=(-8, 0, 4 * j))
        else:
            ax, ay = (-10, 128) if arms == "up" else (-16, 80)
            ch.pose(fr, armL=(ax, -ay + 6 * j, 0), armR=(ax, ay - 6 * j, 0), legL=(-90, -10 - 3 * j, 0),
                    legR=(-90, 10 + 3 * j, 0), neck=(-8, 0, 4 * j))
        k += 1
        fr += 3
    key(ch.hips, f + dur + 3, loc=(0, 0, z0 - 0.02 * S), rot=(D(4), 0, 0))
    if seat is None:
        ch.pose(f + dur + 3, armL=(-8, 0, 20), armR=(-8, 0, -20), legL=(0, -6, 0), legR=(0, 6, 0), neck=(6, 0, 0))
    else:
        ch.pose(f + dur + 3, armL=(-40, 0, 20), armR=(-40, 0, -20), legL=(-90, 0, 0), legR=(-90, 0, 0),
                neck=(6, 0, 0))
    ch.set_face(f + dur + 2, nearest(ch, then))
    zh = getattr(ch, "zaphair", None)
    if hair and zh is not None:
        key_visible(zh, max(1, f), True)
        if hat_hop and getattr(ch, "hat", None) is not None:
            key_visible(zh, f + dur + 2, False)             # back under the hat when it lands
    if hat_hop and getattr(ch, "hat", None) is not None:
        hloc, hrot = ch.hat_home
        key(ch.hat, f - 1, loc=hloc, rot=hrot)
        key(ch.hat, f + 5, loc=(hloc[0], hloc[1], hloc[2] + 0.3 * S), rot=(hrot[0] + D(10), 0, D(14)))
        key(ch.hat, f + 10, loc=(hloc[0], hloc[1], hloc[2] + 0.2 * S), rot=(hrot[0] - D(6), 0, D(-8)))
        key(ch.hat, f + dur + 2, loc=hloc, rot=(hrot[0], 0, 0))
        key(ch.hat, f + dur + 5, loc=(hloc[0], hloc[1], hloc[2] - 0.02 * S), rot=(hrot[0], 0, D(-3)))
        key(ch.hat, f + dur + 8, loc=hloc, rot=hrot)
    return ch


def dazed(ch, f0, f1, stars=True, seed=1, amp=1.0):
    """Dazed after the strike: the body wobbles in slow circles, the head lolls, three little yellow stars
    circle above the head."""
    S = ch.s
    f, k = f0, 0
    while f <= f1 + 20:
        a = k * 1.2
        key(ch.hips, f, rot=(D(4 * amp * math.sin(a)), D(5 * amp * math.cos(a)), 0))
        ch.pose(f, neck=(8 * amp * math.cos(a), 0, 10 * amp * math.sin(a)))
        k += 1
        f += 6
    if stars:
        g = empty(f"{ch.name}_stars{f0}", (0, 0, 0.95 * S), ch.neck, ch.coll)
        sm = mat("#FFD23F", rough=0.3, emit="#FFD23F", emit_strength=2.0)
        for i in range(3):
            a = 2 * math.pi * i / 3
            st = _core.star_mesh(f"{ch.name}_star{f0}_{i}", 0.08 * S, 0.035 * S, 0.03 * S,
                                 (math.cos(a) * 0.38 * S, math.sin(a) * 0.38 * S, 0.0), sm, g, coll=ch.coll)
            if hasattr(st, "visible_shadow"):
                st.visible_shadow = False
        key_visible(g, 0, False)
        key_visible(g, max(1, f0), True)
        key(g, f0, rot=(0, 0, 0))
        key(g, f1 + 30, rot=(0, 0, D(360) * (f1 + 30 - f0) / 30.0))
        linear(g)
    return ch


def hat_off(ch, f, p_land, spin=0.6, arc=0.8, dur=18):
    """The hat flies off the head (from the head's place at f) and lands flat at p_land (world): the attached
    hat is hidden, a free copy flies (never floats above the head). Returns the free hat."""
    if getattr(ch, "hat", None) is None:
        return None
    S = ch.s
    key_visible(ch.hat, max(1, f), False)
    root = ch.root
    rz = root.rotation_euler[2]
    hx = root.location[0]
    hy = root.location[1]
    hz = root.location[2] + (0.72 + 0.74 + 0.5) * S
    free = campaign_hat_geo(f"{ch.name}_hatfree{f}", S, None, ch.coll)
    free.location = (hx, hy, hz)
    key_visible(free, 0, False)
    key_visible(free, max(1, f), True)
    key(free, f, loc=(hx, hy, hz), rot=(D(-4), 0, rz))
    mid = ((hx + p_land[0]) / 2, (hy + p_land[1]) / 2, max(hz, p_land[2]) + arc)
    key(free, f + dur // 2, loc=mid, rot=(D(40), D(20), rz + D(180 * spin)))
    key(free, f + dur, loc=tuple(p_land), rot=(0, 0, rz + D(360 * spin)))
    key(free, f + dur + 4, loc=(p_land[0], p_land[1], p_land[2] + 0.04), rot=(D(4), 0, rz + D(360 * spin + 5)))
    key(free, f + dur + 7, loc=tuple(p_land), rot=(0, 0, rz + D(360 * spin)))
    smooth(free)
    return free


def shuffle_away(ch, f0, f1, p0, p1, face_rz=None, step=8):
    """Sidesteps / backs away from p0 to p1 while still facing face_rz (afraid to turn their back): small steps,
    legs apart and together."""
    rz = face_rz if face_rz is not None else ch.root.rotation_euler[2]
    n_cut = getattr(_core, "SHOT_N", None)
    if n_cut and f1 >= n_cut - 2 and f1 > f0:
        ext = 30
        p1 = tuple(b + (b - a) / (f1 - f0) * ext for a, b in zip(p0, p1))
        f1 = f1 + ext
    key(ch.root, f0, loc=tuple(p0), rot=(0, 0, rz))
    key(ch.root, f1, loc=tuple(p1), rot=(0, 0, rz))
    linear(ch.root)
    f, k = f0, 0
    while f <= f1:
        j = 1 if k % 2 else -1
        ch.pose(f, legL=(10 * j, -8 if j > 0 else 0, 0), legR=(-10 * j, 8 if j < 0 else 0, 0))
        key(ch.hips, f, loc=(0, 0, 0.72 * ch.s + (0.03 * ch.s if j > 0 else 0)))
        k += 1
        f += step // 2


def shrug(ch, f, hold_=14):
    """Shrug: forearms out, palms up (arms bent outwards, shoulders up), head tilted."""
    ch.pose(f - 5, armL=(-10, 0, 5), armR=(-10, 0, -5))
    ch.pose(f, armL=(-48, 0, 48), armR=(-48, 0, -48), neck=(0, 0, 0))
    key(ch.hips, f, loc=(0, 0, 0.74 * ch.s))
    ch.pose(f + hold_, armL=(-46, 0, 46), armR=(-46, 0, -46), neck=(0, 12, 0))
    key(ch.hips, f + hold_, loc=(0, 0, 0.72 * ch.s))


def tip_hat(ch, f, side="R"):
    """Tips the hat: the hand comes up to the brim, the hat tilts forward, both come back."""
    sg = 1 if side == "L" else -1
    ch.pose(f - 6, **{"arm" + side: (-20, 0, sg * 4)})
    ch.pose(f, **{"arm" + side: (-158, 0, sg * -30)}, neck=(8, 0, 0))
    ch.pose(f + 10, **{"arm" + side: (-150, 0, sg * -28)}, neck=(4, 0, 0))
    ch.pose(f + 18, **{"arm" + side: (-20, 0, sg * 4)}, neck=(0, 0, 0))
    if getattr(ch, "hat", None) is not None:
        hloc, hrot = ch.hat_home
        key(ch.hat, f - 2, loc=hloc, rot=hrot)
        key(ch.hat, f + 3, loc=(hloc[0], hloc[1] - 0.03 * ch.s, hloc[2] + 0.06 * ch.s), rot=(D(14), 0, 0))
        key(ch.hat, f + 12, loc=(hloc[0], hloc[1] - 0.03 * ch.s, hloc[2] + 0.06 * ch.s), rot=(D(12), 0, 0))
        key(ch.hat, f + 18, loc=hloc, rot=hrot)


# =============================================================================== props in hand
def umbrella(name, col="#2E4A8A", coll=None, s=1.0):
    """Umbrella: the grip at the root, the shaft up, a domed 8-sided canopy at z = 1.2 (above a held head)."""
    root = empty(name, (0, 0, 0), coll=coll)
    blk = mat("#2A2A2E", rough=0.5)
    cylinder(f"{name}_shaft", 0.018 * s, 1.3 * s, (0, 0, 0.65 * s), blk, root, verts=6, coll=coll)
    box(f"{name}_grip", (0.05 * s, 0.05 * s, 0.14 * s), (0, 0, 0.02 * s), mat("#6A4224", rough=0.5), root,
        bevel=0.02 * s, coll=coll)
    c = cone(f"{name}_canopy", 0.72 * s, 0.32 * s, (0, 0, 1.2 * s), mat(col, rough=0.5, noise=0.04), root,
             verts=8, coll=coll)
    c.name = f"{name}_canopy"
    sphere(f"{name}_tip", 0.03 * s, (0, 0, 1.38 * s), blk, root, segs=6, coll=coll)
    return root


def umbrella_up(ch, obj, f0, f1, side="R", arm=-62.0):
    """Holds the umbrella over the head (arm forward-up, bent; the umbrella kept upright)."""
    sg = 1 if side == "L" else -1
    hold(ch, obj, side, loc=(0.0, -0.02, -0.8), rot=(D(-arm), 0, 0))
    ch.pose(f0, **{"arm" + side: (arm, 0, sg * -8)})
    ch.pose(f1, **{"arm" + side: (arm + 2, 0, sg * -8)})
    key(obj, f0, rot=(D(-arm), 0, 0))
    key(obj, f1, rot=(D(-arm - 2), 0, 0))


def fishing_rod(ch, name, arm_x=-50.0, drop=1.0, side="R", reach=3.2, tip_x=0.0):
    """Fishing rod in the hand, kept in the character's frame (counter-rotated against the arm): the rod points
    forward and up (reach m), the line hangs from the tip `drop` m below the hand + a red-white bobber.
    Returns the root (re-key its rotation with the arm: rot=(D(-arm_x), 0, 0))."""
    root = empty(name, (0, 0, 0), coll=ch.coll)
    wd = mat("#8A5A34", rough=0.5)
    tip = (tip_x, -reach, reach * 0.45)          # tip_x < 0: the rod leans to his right (screen left)
    from .props import tube
    tube(f"{name}_rod", (0.0, 0.25, -0.12), tip, 0.025, wd, root, ch.coll, verts=6)
    cylinder(f"{name}_reel", 0.06, 0.05, (0.06, 0.05, -0.05), mat("#9AA0A6", metal=0.6, rough=0.3), root,
             rot=(0, D(90), 0), verts=12, coll=ch.coll)
    bob = (tip[0], tip[1] - 0.3, -drop)
    tube(f"{name}_line", tip, bob, 0.004, mat("#F2F2F2", rough=0.4), root, ch.coll, verts=4)
    b = empty(f"{name}_bobber", bob, root, ch.coll)
    sphere(f"{name}_bob_r", 0.05, (0, 0, 0.03), mat("#D8302A", rough=0.4), b, segs=8, coll=ch.coll)
    sphere(f"{name}_bob_w", 0.045, (0, 0, -0.02), mat("#F4F2EC", rough=0.4), b, segs=8, coll=ch.coll)
    hold(ch, root, side, loc=(0.0, -0.02, -0.78), rot=(D(-arm_x), 0, 0))
    ch.pose(1, **{"arm" + side: (arm_x, 0, 6 if side == "R" else -6)})
    ch.rod, ch.rod_arm = root, side
    return root


def rod_pose(ch, f, arm_x, arm_z=0.0):
    """Arm at arm_x with the rod kept in the body's frame."""
    side = getattr(ch, "rod_arm", "R")
    ch.pose(f, **{"arm" + side: (arm_x, 0, arm_z)})
    if getattr(ch, "rod", None) is not None:
        key(ch.rod, f, rot=(D(-arm_x), 0, 0))


def fish(name, loc, coll=None, col="#D8A040", s=1.0):
    """A little cartoon fish (body, tail, eye): for the jump out of the pond."""
    root = empty(name, tuple(loc), coll=coll)
    m = mat(col, rough=0.35, spec=0.6)
    b = sphere(f"{name}_body", 0.16 * s, (0, 0, 0), m, root, segs=12, coll=coll)
    b.scale = (1.7, 0.6, 1.0)
    c = cone(f"{name}_tail", 0.14 * s, 0.18 * s, (0.33 * s, 0, 0), mat("#C88030", rough=0.35), root,
             rot=(0, D(-90), 0), verts=4, coll=coll)
    c.name = f"{name}_tail"
    for sy in (-1, 1):
        sphere(f"{name}_eye{sy}", 0.035 * s, (-0.17 * s, sy * 0.085 * s, 0.04 * s), mat("#FFFFFF", rough=0.3), root,
               segs=8, coll=coll)
        sphere(f"{name}_pupil{sy}", 0.02 * s, (-0.19 * s, sy * 0.1 * s, 0.04 * s), mat("#1A1A1E"), root, segs=6,
               coll=coll)
    return root


def jacket_prop(name, coll=None, col="#3E5A3A"):
    """The ranger jacket used to beat out the flame (a floppy block: collar, sleeves)."""
    root = empty(name, (0, 0, 0), coll=coll)
    m = mat(col, rough=0.8, noise=0.06)
    box(f"{name}_b", (0.5, 0.08, 0.62), (0, 0, -0.32), m, root, bevel=0.05, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_s{sx}", (0.14, 0.08, 0.5), (sx * 0.3, 0, -0.32), m, root, rot=(0, D(sx * 12), 0), bevel=0.04,
            coll=coll)
    box(f"{name}_c", (0.3, 0.1, 0.08), (0, 0, -0.03), mat("#2E4A2E", rough=0.8), root, bevel=0.02, coll=coll)
    return root


def beat_flame(ch, jacket, f0, f1, every=6):
    """Beats the flame on his head with the jacket: right arm swings over the head and down onto it, the left
    hand pats too, the head ducks."""
    hold(ch, jacket, "R", loc=(0.0, 0.0, -0.8), rot=(0, 0, 0))
    f, k = f0, 0
    while f <= f1 + 12:
        up = k % 2 == 0
        ch.pose(f, armR=(-178 if up else -150, 0, 40 if up else 58), armL=(-150 if not up else -165, 0, -36),
                neck=(10 if up else 18, 0, 6 if up else -6))
        key(jacket, f, rot=(D(30 if up else -50), 0, 0))
        k += 1
        f += every // 2 + (k % 2)
