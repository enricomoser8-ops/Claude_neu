"""Drawing toolkit for the 2D textures (faces, clothes, windows, signs, lawns), with Pillow + numpy.

Every texture is drawn in METRES on a Canvas the size of the surface it goes on (origin in the middle, z up),
drawn at 2x then reduced (smooth edges), and saved to assets/textures/. Sizes used by the rig (scale 1):
  torso front / back 0.74 x 0.74, torso side and sleeve 0.37 x 0.74, leg 0.36 x 0.62, face 0.44 x 0.36.
Clothes are FLAT COLOURS with big readable shapes (a logo, stripes, a pocket), then finish() adds the volume
(light from the top, darker edges) and a soft fabric grain. No photo textures, no tiny details.

    from toolkit import *            # in a make_textures_<world>.py next to this file
    c = BC(0.74, 0.74, 900, hx("#2FA8A0"))
    c.rect(-0.2, 0.1, 0.2, -0.1, hx("#FFFFFF"), r=0.02)
    finish(c, 7, seed=1)
    c.save("w1_hero_front.png")
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))   # the studio (tools/textures/..)
OUT = os.path.join(ROOT, "assets", "textures")
FONT_DIR = os.path.join(ROOT, "assets", "fonts")
os.makedirs(OUT, exist_ok=True)
SS = 2                      # supersampling
FACE_W, FACE_H = 0.44, 0.36


# =============================================================================== colours
def hx(h, a=255):
    """'#RRGGBB' -> (r, g, b, a)."""
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def mul(h, k):
    """Hex colour multiplied by k (darker < 1 < lighter), as an (r, g, b, 255) tuple."""
    c = hx(h)
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


def mula(h, k, a=255):
    """mul() with an alpha."""
    return mul(h, k)[:3] + (a,)


# =============================================================================== fonts
_SYSTEM_FONTS = ["/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf",
                 "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                 "C:/Windows/Fonts/arialbd.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def font_file():
    """assets/fonts/FredokaOne-Regular.ttf (or any font there), else a common system font, else None."""
    if os.path.isdir(FONT_DIR):
        names = sorted(os.listdir(FONT_DIR))
        for pref in ("FredokaOne-Regular.ttf", "Fredoka-Bold.ttf"):
            if pref in names:
                return os.path.join(FONT_DIR, pref)
        for nm in names:
            if nm.lower().endswith((".ttf", ".otf")):
                return os.path.join(FONT_DIR, nm)
    for f in _SYSTEM_FONTS:
        if os.path.exists(f):
            return f
    return None


def font(px):
    """A bold rounded font at px pixels (falls back to Pillow's default font)."""
    f = font_file()
    if f:
        return ImageFont.truetype(f, max(6, int(px)))
    try:
        return ImageFont.load_default(size=max(6, int(px)))
    except TypeError:                                   # old Pillow
        return ImageFont.load_default()


# =============================================================================== the canvas
class Canvas:
    """Canvas in metres: (x, z) with the origin in the middle, z up. px_w = output width in pixels."""

    def __init__(self, w_m, h_m, px_w, bg=(0, 0, 0, 0)):
        self.wm, self.hm = w_m, h_m
        self.W = px_w * SS
        self.H = int(round(px_w * h_m / w_m)) * SS
        self.im = Image.new("RGBA", (self.W, self.H), bg)
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.opaque = False

    def p(self, x, z):
        return ((x / self.wm + 0.5) * self.W, (0.5 - z / self.hm) * self.H)

    def s(self, v):
        return v / self.wm * self.W

    def ell(self, x, z, rx, rz, fill, outline=None, width=0):
        """Ellipse centred on (x, z) with radii rx, rz."""
        a, b = self.p(x - rx, z + rz), self.p(x + rx, z - rz)
        self.d.ellipse([a, b], fill=fill, outline=outline, width=int(self.s(width)) if width else 0)

    def rect(self, x0, z0, x1, z1, fill, r=0.0, outline=None, width=0):
        """Rectangle between two corners given in any order; r = corner radius."""
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), max(z0, z1), min(z0, z1)
        a, b = self.p(x0, z0), self.p(x1, z1)
        if r:
            self.d.rounded_rectangle([a, b], radius=self.s(r), fill=fill, outline=outline,
                                     width=int(self.s(width)) if width else 0)
        else:
            self.d.rectangle([a, b], fill=fill, outline=outline, width=int(self.s(width)) if width else 0)

    def line(self, pts, fill, width, joint="curve"):
        """Polyline with round ends, width in metres."""
        self.d.line([self.p(*q) for q in pts], fill=fill, width=max(1, int(self.s(width))), joint=joint)
        for q in (pts[0], pts[-1]):
            self.ell(q[0], q[1], width / 2, width / 2, fill)

    def poly(self, pts, fill):
        self.d.polygon([self.p(*q) for q in pts], fill=fill)

    def arc_pts(self, cx, cz, rx, rz, a0, a1, n=24):
        """Points of an elliptic arc from angle a0 to a1 (degrees, 0 = +x, 90 = up)."""
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                 cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    def save(self, name):
        """Saves assets/textures/<name> at the final size (opaque canvases lose their alpha)."""
        im = self.im
        if self.opaque:
            a = np.array(im.convert("RGBA"))
            a[..., 3] = 255
            im = Image.fromarray(a)
        im.resize((self.W // SS, self.H // SS), Image.LANCZOS).save(os.path.join(OUT, name))


def BC(w, h, px, bg):
    """Opaque canvas (clothes, windows, lawns): semi-transparent strokes BLEND with the background."""
    c = Canvas(w, h, px, bg)
    c.opaque = True
    return c


# =============================================================================== finishing touches
def fabric_noise(im, amt=10, seed=1):
    """Soft fabric grain: low-frequency noise (computed small then enlarged), never pixel "snow"."""
    a = np.array(im).astype(np.int16)
    r = np.random.default_rng(seed)
    h, w = a.shape[:2]
    small = r.normal(0, amt * 0.5, (max(2, h // 6), max(2, w // 6)))
    n = np.array(Image.fromarray(np.uint8(np.clip(small + 128, 0, 255))).resize((w, h), Image.BICUBIC)) - 128.0
    for k in range(3):
        a[..., k] = np.clip(a[..., k] + n, 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def shade(c, top=1.07, bottom=0.86, edge=0.84, edge_w=0.12, sides=True):
    """Painted volume: vertical gradient (light from above) + darker edges, multiplied into the image."""
    a = np.array(c.im).astype(np.float32)
    h, w = a.shape[:2]
    v = np.linspace(top, bottom, h)[:, None]
    m = np.ones((h, w), np.float32) * v
    if sides:
        x = np.linspace(-1, 1, w)[None, :]
        e = np.clip((np.abs(x) - (1 - edge_w * 2)) / (edge_w * 2), 0, 1)
        m = m * (1 - (1 - edge) * e ** 1.6)
    for k in range(3):
        a[..., k] = np.clip(a[..., k] * m, 0, 255)
    c.im = Image.fromarray(a.astype(np.uint8))
    c.d = ImageDraw.Draw(c.im, "RGBA")


def finish(c, grain=7, seed=1, **kw):
    """shade() + fabric grain. Call it last on every clothes / wall texture."""
    shade(c, **kw)
    c.im = fabric_noise(c.im, grain, seed)
    c.d = ImageDraw.Draw(c.im, "RGBA")


def soft(c, draw_fn, blur=0.012, alpha=1.0):
    """Draws on a separate layer (folds, shadows, highlights), blurs it, then lays it on top."""
    layer = Canvas(c.wm, c.hm, c.W // SS)
    draw_fn(layer)
    im = layer.im.filter(ImageFilter.GaussianBlur(layer.s(blur)))
    if alpha < 1:
        arr = np.array(im)
        arr[..., 3] = (arr[..., 3] * alpha).astype(np.uint8)
        im = Image.fromarray(arr)
    c.im = Image.alpha_composite(c.im.convert("RGBA"), im)
    c.d = ImageDraw.Draw(c.im, "RGBA")


def folds(c, lines, col=(0, 0, 0, 70), w=0.016, blur=0.012):
    """Soft fold shadows along polylines."""
    soft(c, lambda L: [L.line(p, col, w) for p in lines], blur)


def shine(c, lines, col=(255, 255, 255, 60), w=0.02, blur=0.015):
    """Soft highlights along polylines (glass, satin, plastic)."""
    soft(c, lambda L: [L.line(p, col, w) for p in lines], blur)


def stitch(c, pts, col, dash=0.018, w=0.006):
    """Top-stitching: small dashes along a polyline."""
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        n = max(1, int(L / (dash * 1.8)))
        for i in range(n):
            t0, t1 = i / n, (i + 0.55) / n
            c.line([(x0 + (x1 - x0) * t0, z0 + (z1 - z0) * t0), (x0 + (x1 - x0) * t1, z0 + (z1 - z0) * t1)], col, w)


def ribbing(c, x0, x1, z0, z1, base, k=0.85, step=0.022):
    """Ribbed band (cuffs, hems, collars)."""
    c.rect(x0, z0, x1, z1, mul(base, 1.06))
    x = x0 + step / 2
    while x < x1:
        c.line([(x, z0 - 0.004), (x, z1 + 0.004)], mul(base, k), 0.005)
        x += step


def buttons(c, x, zs, col="#F2ECDC", r=0.016, hole=True):
    """A column of buttons at x, heights zs."""
    for z in zs:
        c.ell(x, z, r, r, hx(col))
        c.ell(x - r * 0.3, z + r * 0.3, r * 0.35, r * 0.35, (255, 255, 255, 120))
        if hole:
            c.ell(x, z, r * 0.25, r * 0.25, mul(col, 0.55))


def text(c, x, z, t, size, col, anchor="mm", maxw=None, stroke=0, stroke_col=None):
    """Text of height `size` (m) at (x, z); maxw shrinks it until it fits that width."""
    px = c.s(size)
    f = font(px)
    if maxw:
        while f.getlength(t) > c.s(maxw) and px > 8:
            px *= 0.94
            f = font(px)
    c.d.text(c.p(x, z), t, font=f, fill=col, anchor=anchor, stroke_width=int(c.s(stroke)) if stroke else 0,
             stroke_fill=stroke_col)


def gradient(c, top, bottom):
    """Fills the canvas with a vertical gradient between two hex colours."""
    a = np.array(c.im).astype(np.float32)
    h = a.shape[0]
    t = np.linspace(0, 1, h)[:, None]
    ct, cb = np.array(hx(top)[:3], np.float32), np.array(hx(bottom)[:3], np.float32)
    a[..., :3] = ct * (1 - t[..., None]) + cb * t[..., None]
    c.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    c.d = ImageDraw.Draw(c.im, "RGBA")


# =============================================================================== patterns
def stripes_h(c, w, h, col, step=0.07, t=0.03, z0=0.37):
    """Horizontal stripes from z0 down."""
    z = z0
    while z > -h / 2:
        c.rect(-w / 2, z, w / 2, z - t, hx(col))
        z -= step


def check_big(c, w, h, base, dark, step=0.12):
    """Big "buffalo" checks (flannel shirt)."""
    x, k = -w / 2, 0
    while x < w / 2:
        if k % 2 == 0:
            c.rect(x, h / 2, x + step / 2, -h / 2, hx(dark, 150))
        x += step / 2
        k += 1
    z, k = -h / 2, 0
    while z < h / 2:
        if k % 2 == 0:
            c.rect(-w / 2, z + step / 2, w / 2, z, hx(dark, 130))
        z += step / 2
        k += 1


def florals(c, w, h, seed=5, cols=("#E85A7A", "#F2A23A", "#F2ECDC"), leaf="#4A8A4A", step=0.09, big=0.018):
    """Small flowers in staggered rows (dresses, shirts)."""
    r = random.Random(seed)
    z, row = h / 2 - 0.03, 0
    while z > -h / 2:
        x = -w / 2 + (step / 2 if row % 2 else 0.0)
        while x < w / 2 + 0.03:
            xx, zz = x + r.uniform(-0.015, 0.015), z + r.uniform(-0.015, 0.015)
            col = r.choice(cols)
            c.ell(xx + 0.018, zz - 0.01, 0.012, 0.006, hx(leaf, 230))
            for j in range(5):
                a = math.radians(j * 72 + r.uniform(0, 30))
                c.ell(xx + big * 0.8 * math.cos(a), zz + big * 0.8 * math.sin(a), big * 0.6, big * 0.6, hx(col))
            c.ell(xx, zz, big * 0.45, big * 0.45, hx("#F6D35A"))
            x += step
        z -= step * 0.85
        row += 1


def dots(c, w, h, col, step=0.09, r=0.016, seed=1):
    """Polka dots in staggered rows."""
    z, row = h / 2 - 0.03, 0
    while z > -h / 2 - r:
        x = -w / 2 + (step / 2 if row % 2 else 0.0)
        while x < w / 2 + r:
            c.ell(x, z, r, r, hx(col))
            x += step
        z -= step * 0.8
        row += 1


# =============================================================================== clothes sets
def body_parts(prefix, base, front_fn, back_fn=None, side_fn=None, sleeve_fn=None, grain=7, seed=1, px=900):
    """Saves <prefix>_front / _back / _side / _sleeve.png on a common base colour, each finished (volume + grain).
    Each fn(c, w) draws on its canvas (w = canvas width: 0.74 front/back, 0.37 side/sleeve)."""
    for part, w in (("front", 0.74), ("back", 0.74), ("side", 0.37), ("sleeve", 0.37)):
        c = BC(w, 0.74, px if w > 0.5 else px // 2, hx(base))
        fn = {"front": front_fn, "back": back_fn, "side": side_fn, "sleeve": sleeve_fn}[part]
        if fn:
            fn(c, w)
        finish(c, grain, seed + len(part))
        c.save(f"{prefix}_{part}.png")


def leg(name, col, seam=None, cuff=None, shorts=None, skin="#E8B48A", belt=None, stripe=None, pleats=False,
        pocket=False, seed=1, px=420, denim=False):
    """Leg image <name>_leg.png (0.36 x 0.62). shorts = height where the shorts / skirt end (skin below);
    cuff = rolled hem colour; stripe = side stripe colour (track pants); denim = diagonal weave + stitching."""
    c = BC(0.36, 0.62, px, hx(col))
    bottom = shorts if shorts is not None else -0.31
    if denim:
        a = np.array(c.im).astype(np.int16)
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        tw = ((xx + yy) // 5 % 2) * 4 - 2
        for k in range(3):
            a[..., k] = np.clip(a[..., k] + tw, 0, 255)
        c.im = Image.fromarray(a.astype(np.uint8))
        c.d = ImageDraw.Draw(c.im, "RGBA")
        stitch(c, [(-0.165, 0.31), (-0.165, bottom)], hx("#E6A84A"), w=0.004)
        stitch(c, [(0.165, 0.285), (0.065, 0.19)], hx("#E6A84A"), w=0.004)
        soft(c, lambda L: L.ell(0.02, -0.02, 0.09, 0.07, hx("#FFFFFF", 45)), 0.03)
    if shorts is not None:
        c.rect(-0.18, shorts, 0.18, -0.31, hx(skin))
        c.rect(-0.18, shorts + 0.03, 0.18, shorts, mul(col, 0.85))
    c.line([(0.0, 0.31), (0.0, bottom)], hx(seam) if seam else mul(col, 0.8), 0.008)
    if pleats:
        for k in range(5):
            x = -0.15 + k * 0.075
            c.line([(x, 0.28), (x + 0.01, bottom)], mul(col, 0.78), 0.01)
    if pocket:
        c.rect(-0.16, 0.08, -0.02, -0.08, mul(col, 0.9), r=0.01)
        c.rect(-0.16, 0.08, -0.02, 0.05, mul(col, 0.78))
    if stripe:
        c.rect(-0.18, 0.31, -0.15, bottom, hx(stripe))
    if belt:
        c.rect(-0.18, 0.31, 0.18, 0.26, hx(belt))
        c.rect(-0.03, 0.31, 0.03, 0.26, hx("#E3C06A"))
    if cuff:
        c.rect(-0.18, -0.25, 0.18, -0.31, hx(cuff))
    folds(c, [[(-0.12, -0.12), (0.1, -0.16)], [(-0.14, 0.12), (0.08, 0.1)]], col=(0, 0, 0, 50))
    finish(c, 5, seed, top=1.05, bottom=0.9)
    c.save(f"{name}_leg.png")


# =============================================================================== signs
def sign(name, text_lines, bg, fg, w=3.0, h=1.0, px=1024, border=None, sizes=None):
    """Sign image sign_<name>.png: lines of text centred, each shrunk to fit; sizes = heights as a fraction of h."""
    c = Canvas(w, h, px, hx(bg))
    if border:
        c.rect(-w / 2 + 0.05, h / 2 - 0.05, w / 2 - 0.05, -h / 2 + 0.05, None, outline=hx(border), width=0.05)
    n = len(text_lines)
    for i, t in enumerate(text_lines):
        sz = (sizes[i] if sizes else 0.55 / max(1, n * 0.8)) * h
        z = (n - 1) / 2 * sz * 1.25 - i * sz * 1.25
        text(c, 0, z, t, sz, hx(fg), maxw=w * 0.86)
    c.save(f"sign_{name}.png")
