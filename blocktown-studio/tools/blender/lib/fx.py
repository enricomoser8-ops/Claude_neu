"""Punchy effects, all made of emissive geometry so they render with the shot (nothing to add in the edit):
speed lines, shockwave, flying papers, sparkles, idea bulb, sweat drops, heart pop, vibration lines, puffs;
plus things that must FACE THE CAMERA (numbers above heads, comic words): call aim_all() at the end of the shot.
"""
import math
import random

import bpy

from .core import (_link, box, cone, cylinder, empty, flat, key, key_flat, key_visible, linear, mat, smooth, sphere,
                   star_mesh, text)
from .tex import decal

FACING = []          # objects that must face the camera (counters, words): aimed by aim_all()

D = math.radians


def speed_lines(cam, f0, f1, n=26, dist=1.2, color="#FFFFFF", alpha=0.75, seed=3, every=2, inner=0.32):
    """White radial streaks on the edges of the frame (manga style), flickering, parented to the camera.
    inner = free radius in the middle (fraction of the half-height of the frame)."""
    r = random.Random(seed)
    holder = empty("speed_holder", (0, 0, -dist), cam)
    lens = cam.data.lens
    half_h = dist * 18 / lens   # half-height of the frame at that distance (36 mm sensor)
    m = flat(color, alpha=alpha, strength=1.6)
    lines = []
    for k in range(n):
        a = r.uniform(0, 2 * math.pi)
        r0 = half_h * r.uniform(inner + 0.15, inner + 0.45)
        L = half_h * r.uniform(0.35, 0.9)
        w = half_h * r.uniform(0.004, 0.012)
        me = bpy.data.meshes.new(f"spd{k}")
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa, ca
        p0 = (ca * r0, sa * r0)
        p1 = (ca * (r0 + L), sa * (r0 + L))
        verts = [(p0[0] + px * w * 0.2, p0[1] + py * w * 0.2, 0), (p0[0] - px * w * 0.2, p0[1] - py * w * 0.2, 0),
                 (p1[0] - px * w, p1[1] - py * w, 0), (p1[0] + px * w, p1[1] + py * w, 0)]
        me.from_pydata(verts, [], [(0, 1, 2, 3)])
        ob = bpy.data.objects.new(f"spd{k}", me)
        me.materials.append(m)
        _link(ob)
        ob.parent = holder
        if hasattr(ob, "visible_shadow"):
            ob.visible_shadow = False
        lines.append(ob)
    for ob in lines:
        key_visible(ob, 0, False)
        f = f0
        while f < f1:
            key_visible(ob, f, r.random() < 0.55)
            f += every
        key_visible(ob, f1, False)
    return holder


def shockwave(loc, f0, dur=14, r_max=14.0, color="#BFF6FF", thick=0.35, rings=2, alpha=0.8):
    """Ring(s) spreading on the ground and fading (a blast, a sneeze, a stomp)."""
    out = []
    for i in range(rings):
        me = bpy.data.meshes.new(f"shock{i}")
        verts = []
        faces = []
        nseg = 64
        for k in range(nseg):
            a = 2 * math.pi * k / nseg
            verts.append((math.cos(a), math.sin(a), 0))
            verts.append((math.cos(a) * (1 + thick), math.sin(a) * (1 + thick), 0))
        for k in range(nseg):
            k2 = (k + 1) % nseg
            faces.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
        me.from_pydata(verts, [], faces)
        ob = bpy.data.objects.new(f"shock{i}", me)
        m = flat(color, alpha=alpha, strength=2.2, name=f"shock_m{i}_{f0}_{int(r_max)}")
        me.materials.append(m)
        _link(ob)
        ob.location = loc
        if hasattr(ob, "visible_shadow"):
            ob.visible_shadow = False
        fs = f0 + i * 3
        key_visible(ob, 0, False)
        key_visible(ob, fs, True)
        key(ob, fs, scale=(0.2, 0.2, 1))
        key(ob, fs + dur, scale=(r_max, r_max, 1))
        key_flat(m, fs, alpha=alpha)
        key_flat(m, fs + dur, alpha=0.0)
        key_visible(ob, fs + dur + 1, False)
        out.append(ob)
    return out


def papers(center, f0, n=14, spread=6.0, up=3.0, seed=5, dur=24, size=0.35, dir_y=1.0, png=None, color="#FBFAF5"):
    """Sheets of paper / flyers flying away while spinning (png = an image for the sheet, else plain colour)."""
    r = random.Random(seed)
    out = []
    pm = mat(color, rough=0.8)
    for k in range(n):
        if png:
            p = decal(f"paper{k}", png, (size, size), center, rot=(r.uniform(0, 3), r.uniform(0, 3), 0),
                      shadow=True, rough=0.8)
        else:
            p = box(f"paper{k}", (size, 0.004, size * 1.3), center, pm, rot=(r.uniform(0, 3), r.uniform(0, 3), 0),
                    bevel=0)
        key_visible(p, 0, False)
        key_visible(p, f0, True)
        x0, y0, z0 = center
        key(p, f0, loc=(x0 + r.uniform(-0.5, 0.5), y0 + r.uniform(-0.5, 0.5), z0 + r.uniform(0, 0.3)),
            rot=(r.uniform(0, 3), r.uniform(0, 3), 0))
        key(p, f0 + dur, loc=(x0 + r.uniform(-spread, spread), y0 + dir_y * r.uniform(1, spread),
                              z0 + r.uniform(0.5, up)), rot=(r.uniform(4, 12), r.uniform(4, 12), r.uniform(0, 6)))
        out.append(p)
    return out


def sparkles(center, f0, n=10, spread=0.6, color="#FFF6C8", seed=2, dur=16, size=0.05):
    """Small stars bursting out then vanishing (magic / cute moment)."""
    r = random.Random(seed)
    m = flat(color, strength=3.0)
    out = []
    for k in range(n):
        st = star_mesh(f"spark{k}", size, size * 0.4, size * 0.2, center, m)
        key_visible(st, 0, False)
        key_visible(st, f0, True)
        x, y, z = center
        key(st, f0, loc=center, scale=0.2)
        key(st, f0 + dur // 2, loc=(x + r.uniform(-spread, spread), y + r.uniform(-spread, spread),
                                    z + r.uniform(0.1, spread)), scale=1.0)
        key(st, f0 + dur, scale=0.01)
        key_visible(st, f0 + dur + 1, False)
        out.append(st)
    return out


# =============================================================================== little story effects
def sparkle_at(c, f, n=10, col="#FFF2A8", seed=2, spread=0.6, size=0.05):
    """Sparkles around a point (a smile that lights up, a magic object)."""
    return sparkles(c, f, n=n, spread=spread, color=col, seed=seed, dur=18, size=size)


def idea_bulb(ch, f, hold_=40):
    """The light bulb of an idea popping above the head (pop + rays), visible for hold_ frames."""
    S = ch.s
    g = empty(f"{ch.name}_bulb", (0, 0, 1.05 * S), ch.neck, ch.coll)
    sphere(f"{ch.name}_bulb_g", 0.16 * S, (0, 0, 0.1 * S), mat("#FFF4A0", emit="#FFE860", emit_strength=4.0), g,
           segs=14, coll=ch.coll)
    cylinder(f"{ch.name}_bulb_s", 0.07 * S, 0.1 * S, (0, 0, -0.06 * S), mat("#C8CCD4", metal=0.8), g, verts=10,
             coll=ch.coll)
    for k in range(8):
        a = k * math.tau / 8
        box(f"{ch.name}_bulb_r{k}", (0.03 * S, 0.02 * S, 0.12 * S), (math.cos(a) * 0.3 * S, 0, 0.1 * S +
            math.sin(a) * 0.3 * S), mat("#FFE860", emit="#FFE860", emit_strength=3.0), g, rot=(0, -a + math.radians(90), 0),
            bevel=0, coll=ch.coll)
    for o in [g] + list(g.children):
        key_visible(o, 0, False)
        key_visible(o, max(1, f), True)
        key_visible(o, f + hold_, False)
    key(g, f, scale=(0.05, 0.05, 0.05))
    key(g, f + 4, scale=(1.3, 1.3, 1.3))
    key(g, f + 8, scale=(1.0, 1.0, 1.0))
    return g


def sweat(ch, f0, f1, seed=3):
    """Sweat drops sliding down both sides of the head (panic, effort)."""
    S = ch.s
    r = random.Random(seed)
    m = mat("#A8D8F8", rough=0.05, alpha=0.8)
    f, k = f0, 0
    while f < f1:
        sx = r.choice([-1, 1])
        d = sphere(f"{ch.name}_sweat{k}", 0.04 * S, (sx * 0.3 * S, -0.2 * S, 0.45 * S), m, ch.neck, segs=8,
                   coll=ch.coll)
        d.scale = (0.8, 0.8, 1.4)
        key_visible(d, 0, False)
        key_visible(d, max(1, f), True)
        key(d, f, loc=(sx * 0.3 * S, -0.2 * S, 0.45 * S))
        key(d, f + 14, loc=(sx * 0.31 * S, -0.2 * S, 0.2 * S))
        key_visible(d, f + 15, False)
        f += r.randint(7, 12)
        k += 1


def heart_pop(name, c, f, coll=None, col="#FF5A8A", s=1.0):
    """A small heart that pops, rises and vanishes (faces the camera: call aim_all())."""
    g = empty(name, c, None, coll)
    for sx in (-1, 1):
        sphere(f"{name}_l{sx}", 0.09 * s, (sx * 0.065 * s, 0, 0.04 * s), mat(col, emit=col, emit_strength=1.0), g,
               segs=10, coll=coll)
    cc = cone(f"{name}_c", 0.15 * s, 0.18 * s, (0, 0, -0.06 * s), mat(col, emit=col, emit_strength=1.0), g,
              rot=(math.radians(180), 0, math.radians(45)), verts=4, coll=coll)
    cc.scale = (1.0, 0.5, 1.0)
    for o in [g] + list(g.children):
        key_visible(o, 0, False)
        key_visible(o, max(1, f), True)
        key_visible(o, f + 30, False)
    key(g, f, loc=c, scale=(0.1, 0.1, 0.1))
    key(g, f + 5, scale=(1.2, 1.2, 1.2))
    key(g, f + 30, loc=(c[0], c[1], c[2] + 0.9), scale=(0.8, 0.8, 0.8))
    FACING.append(g)
    return g


def puff(loc, f0, n=4, color="#FFFFFF", seed=1, size=0.025):
    """Tiny puff (breath, small pop): 3-4 vapour balls that vanish fast."""
    r = random.Random(seed)
    m = mat(color, rough=1.0, alpha=0.6, emit=color, emit_strength=0.4, name="puff_m")
    for k in range(n):
        p = sphere(f"puff{f0}_{k}", size, loc, m, segs=8)
        key_visible(p, 0, False)
        key_visible(p, f0, True)
        key(p, f0, loc=loc, scale=(0.5, 0.5, 0.5))
        key(p, f0 + 8, loc=(loc[0] + r.uniform(-0.12, 0.12), loc[1] - 0.15, loc[2] + r.uniform(0.0, 0.1)),
            scale=(1.4, 1.4, 1.4))
        key_visible(p, f0 + 10, False)


def buzz_lines(name, center, f0, f1, coll=None, n=3, r0=0.5, col="#FF5AA8", side=1, size=1.0):
    """Comic vibration lines (" ) ) ) ") on both sides of something that vibrates or rings: they flicker and
    tremble from f0 to f1. center = world point. side=0: right side only. Faces the camera (aim_all)."""
    root = empty(name, center, None, coll)
    FACING.append(root)
    m = mat(col, rough=0.4, emit=col, emit_strength=1.6, name=f"buzz_{col}")
    arcs = []
    for sx in (-1, 1):
        if side == 0 and sx < 0:
            continue
        for k in range(n):
            rad = (r0 + k * 0.18) * size
            for j in range(5):                                    # small arc in 5 segments
                a0 = math.radians(-40 + j * 20)
                a1 = math.radians(-40 + (j + 1) * 20)
                x0, z0 = sx * rad * math.cos(a0), rad * math.sin(a0)
                x1, z1 = sx * rad * math.cos(a1), rad * math.sin(a1)
                L = math.hypot(x1 - x0, z1 - z0)
                seg = box(f"{name}_a{sx}{k}{j}", (L, 0.03 * size, 0.045 * size), ((x0 + x1) / 2, 0, (z0 + z1) / 2),
                          m, root, rot=(0, -math.atan2(z1 - z0, x1 - x0), 0), bevel=0.0, coll=coll)
                arcs.append((seg, k))
    for seg, k in arcs:
        key_visible(seg, 0, False)
        f = f0 + k * 2
        on = True
        while f < f1:
            key_visible(seg, max(1, f), on)
            on = not on
            f += 3 if on else 5
        key_visible(seg, max(1, f1), False)
    for f in range(f0, f1 + 1, 2):
        key(root, f, loc=(center[0] + random.Random(f).uniform(-0.02, 0.02), center[1],
                          center[2] + random.Random(f + 1).uniform(-0.02, 0.02)))
    return root


# =============================================================================== things that face the camera
def _num_text(name, value, size, parent, coll, color="#FFD23F", gold=False):
    """Yellow number with a dark outline (2 texts: thick outline behind, digits in front)."""
    g = empty(name, (0, 0, 0), parent, coll)
    front = mat("#FFE45C" if not gold else "#FFD700", rough=0.3, metal=0.4 if gold else 0.0, emit=color,
                emit_strength=1.6 if not gold else 2.4, name=f"cnt_front_{gold}")
    back = mat("#1A1F3A", rough=0.5, name="cnt_back")
    t1 = text(f"{name}_b", value, size=size, loc=(0, 0.03, 0), material=back, parent=g, rot=(math.radians(90), 0, 0),
              extrude=0.04, coll=coll)
    t2 = text(f"{name}_f", value, size=size, loc=(0, -0.02, 0), material=front, parent=g,
              rot=(math.radians(90), 0, 0), extrude=0.03, coll=coll)
    try:
        t1.data.offset = size * 0.07
        t1.data.bevel_depth = size * 0.02
        t2.data.bevel_depth = size * 0.012
    except Exception:
        pass
    for t in (t1, t2):
        if hasattr(t, "visible_shadow"):
            t.visible_shadow = False
    return g


def fmt(n):
    """1000000 -> '1,000,000' (strings are kept as they are)."""
    return f"{n:,}" if isinstance(n, int) else str(n)


def counter(ch, value, f_pop=None, size=None, gold=False, height=None):
    """The rule shown on screen: a number above the head (age, price, score...). f_pop = frame where it pops in
    (small bounce), else visible from the start. ch.counter_piv can be animated (bounce, fall)."""
    S = ch.s
    root = empty(f"{ch.name}_cnt", (0, 0, (height if height is not None else 2.45) * S), ch.root, ch.coll)
    piv = empty(f"{ch.name}_cntpiv", (0, 0, 0), root, ch.coll)
    _num_text(f"{ch.name}_cntv", fmt(value), size or 0.32 * S, piv, ch.coll, gold=gold)
    if f_pop:
        key(piv, 0, scale=(0.001, 0.001, 0.001))
        key(piv, f_pop, scale=(0.001, 0.001, 0.001))
        key(piv, f_pop + 4, scale=(1.25, 1.25, 1.25))
        key(piv, f_pop + 8, scale=(1.0, 1.0, 1.0))
    FACING.append(root)
    ch.counter, ch.counter_piv = root, piv
    return root


def counter_seq(ch, steps, size=None, gold=False, height=None, grow=None):
    """steps = [(frame, value), ...]: the number changes at each frame (slot machine). grow = [(frame, scale)]."""
    S = ch.s
    root = empty(f"{ch.name}_cnt", (0, 0, (height if height is not None else 2.45) * S), ch.root, ch.coll)
    piv = empty(f"{ch.name}_cntpiv", (0, 0, 0), root, ch.coll)
    for k, (f, v) in enumerate(steps):
        g = _num_text(f"{ch.name}_cnts{k}", fmt(v), size or 0.32 * S, piv, ch.coll, gold=gold)
        for o in [g] + list(g.children_recursive):
            key_visible(o, 0, k == 0)
            if k:
                key_visible(o, f, True)
            if k + 1 < len(steps):
                key_visible(o, steps[k + 1][0], False)
    if grow:
        for f, s_ in grow:
            key(piv, f, scale=(s_, s_, s_))
    FACING.append(root)
    ch.counter, ch.counter_piv = root, piv
    return root


def free_counter(name, value, loc, size=1.0, gold=False, coll=None):
    """A number standing in the set (a giant price in the sky...). Returns (root, pivot)."""
    root = empty(name, loc, None, coll)
    piv = empty(f"{name}_piv", (0, 0, 0), root, coll)
    _num_text(f"{name}_v", fmt(value), size, piv, coll, gold=gold)
    FACING.append(root)
    return root, piv


SAY_COLS = ["#FF2E88", "#8A2BE2", "#FF8A1A", "#1F9AE8", "#E8302E", "#18B060"]
_SAY_N = [0]


def say(ch, txt, f0, col=None, side=1, hold=22, size=None, height=2.0, anchor=None, tilt=None, coll=None):
    """A word said, in big comic letters next to the mouth: white letters, thick coloured outline, dark shadow,
    tilted; it pops in (bounce) then vanishes after `hold` frames. Faces the camera (aim_all).
    In a vertical frame at 28-32 mm a word on the side (side=+-1) leaves the frame: prefer anchor=(x, y, z) just
    above the head and size <= 0.17 * scale."""
    _SAY_N[0] += 1
    n = _SAY_N[0]
    col = col or SAY_COLS[n % len(SAY_COLS)]
    S = ch.s if ch is not None else 1.0
    coll = coll or (ch.coll if ch is not None else None)
    if anchor is not None:
        root = empty(f"say{n}", anchor, None, coll)
    else:
        root = empty(f"say{n}", (side * 0.75 * S, 0, height * S), ch.root, coll)
    FACING.append(root)
    piv = empty(f"say{n}_piv", (0, 0, 0), root, coll)
    sz = size or 0.36 * S
    tl = tilt if tilt is not None else (-8 if side > 0 else 8)
    piv.rotation_euler = (0, math.radians(tl), 0)
    fill_m = mat("#FFFFFF", rough=0.3, emit="#FFFFFF", emit_strength=0.8, name="say_fill")
    edge_m = mat(col, rough=0.4, emit=col, emit_strength=0.6, name=f"say_{col}")
    shad_m = mat("#1A1020", rough=0.6, name="say_shadow")
    t3 = text(f"say{n}_s", txt, size=sz, loc=(sz * 0.06, 0.05, -sz * 0.06), material=shad_m, parent=piv,
              rot=(math.radians(90), 0, 0), extrude=0.02, coll=coll)
    t2 = text(f"say{n}_e", txt, size=sz, loc=(0, 0.02, 0), material=edge_m, parent=piv, rot=(math.radians(90), 0, 0),
              extrude=0.03, coll=coll)
    t1 = text(f"say{n}_f", txt, size=sz, loc=(0, -0.03, 0), material=fill_m, parent=piv, rot=(math.radians(90), 0, 0),
              extrude=0.02, coll=coll)
    try:
        t2.data.offset = sz * 0.09
        t3.data.offset = sz * 0.1
    except Exception:
        pass
    for tt in (t1, t2, t3):
        if hasattr(tt, "visible_shadow"):
            tt.visible_shadow = False
    for o in [root, piv, t1, t2, t3]:
        key_visible(o, 0, False)
        key_visible(o, max(1, f0), True)
        key_visible(o, f0 + hold + 6, False)
    key(piv, f0, scale=(0.01, 0.01, 0.01))
    key(piv, f0 + 3, scale=(1.3, 1.3, 1.3))
    key(piv, f0 + 6, scale=(0.95, 0.95, 0.95))
    key(piv, f0 + 8, scale=(1.0, 1.0, 1.0))
    key(piv, f0 + hold, scale=(1.05, 1.05, 1.05))
    key(piv, f0 + hold + 5, scale=(0.01, 0.01, 0.01))
    return root


def aim_all(cam=None):
    """Turns everything in FACING (counters, words, hearts, buzz lines) towards the camera. Call it at the END of
    each shot, once the camera exists. Objects left over from a previous shot are dropped first (render_shot.py
    reopens the .blend for every shot, so stale references would raise "StructRNA has been removed")."""
    cam = cam or bpy.context.scene.camera
    ok = []
    for o in FACING:
        try:
            if o.name in bpy.data.objects:
                ok.append(o)
        except ReferenceError:
            pass
    for ob in ok:
        c = ob.constraints.new("TRACK_TO")
        c.target = cam
        c.track_axis = "TRACK_NEGATIVE_Y"
        c.up_axis = "UP_Z"
    FACING.clear()
