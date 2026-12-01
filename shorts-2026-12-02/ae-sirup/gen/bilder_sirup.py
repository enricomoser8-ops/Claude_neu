# Bilder fuer den Short 02.12.2026 "Die Flutwelle aus Sirup" (key sirup). KEINE KI-Bilder.
# Echte gemeinfreie Fotos der Sirupflut Boston 15.01.1919 (Rohdateien archiv/roh/):
#   loc-anrc-14968.jpg     Library of Congress, American National Red Cross Collection, "Boston, Mass. Boston molasses explosion"
#                          (https://www.loc.gov/item/2017679979/, "No known restrictions on publication", Master-TIFF 10026 x 7253)
#   bca-9800-018-054.jpg   City of Boston Archives 9800-018-054 "The Boston Elevated Railway after the Molasses Flood, January 1919",
#                          ueber archive.org historic-boston-early-photographs (Public Domain Mark)
#   enr-1919-974/975.jpg   Engineering News-Record Bd. 82 Nr. 20, 15.05.1919, S. 974-975, Burtis S. Brown "Details of the Failure of a
#                          90-Foot Molasses Tank" (Fig. 1-6), Scan Boston Public Library auf archive.org (engineeringnewsr1919brow);
#                          US-Veroeffentlichung von 1919 = gemeinfrei
# Eigene Vektorgrafiken (PIL): Tank (grau / mit Lecks / braun angemalt, gleiche Silhouette fuer den Wisch), Farbeimer mit Pinsel,
# Schwimmbecken (Draufsicht), Sirupwelle, Haus, Bauplan, Stempel.
# Ausgang: archiv/p-*.jpg (Abzuege), archiv/f-*.png (eigene Grafiken, Sticker), archiv/g-*.png (Graustufen-Collage),
# archiv/b-schwarz|weiss.jpg, archiv/t-grunge-hell|dunkel.jpg, data/bilder.json, archiv/credits.json.
# Freisteller aus den Fotos (o-*.png, rembg) macht gen/freistellen_sirup.py DANACH.
import json, os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bilder_lib as L
R = lambda f: os.path.join(L.ROH, f)
Image.MAX_IMAGE_PIXELS = None

def ab(name, src, crop, w, pts=None, **kw):
    """Abzug mit Punkten in Bruchteilen des ganzen Rohbilds"""
    c = crop or (0, 0, 1, 1); P = {}
    for k, (fx, fy) in (pts or {}).items(): P[k] = ((fx - c[0]) / (c[2] - c[0]), (fy - c[1]) / (c[3] - c[1]))
    return L.abzug(name, src, crop=crop, w=w, pts=P, **kw)

def grau_schicht(name, src, crop=None, w=1500, seed=1):
    """Collage-Ebene fuer den Tint-Hintergrund: Graustufen, Kontrast auf 1..99 % gestreckt, heller Papierrand mit Riss"""
    im = Image.open(src).convert('L')
    if crop: W0, H0 = im.size; im = im.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
    if im.width < w: w = im.width   # nie hochskalieren
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); lo, hi = np.percentile(a, 1), np.percentile(a, 99)
    a = np.clip((a - lo) / max(1, hi - lo), 0, 1) * 255
    t = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    pad = 14; big = Image.new('RGBA', (t.width + 2 * pad, t.height + 2 * pad), (225, 225, 225, 255)); big.paste(t, (pad, pad)); t = big
    t.putalpha(L.riss(t.width, t.height, 9, seed))
    fn = 'g-%s.png' % name; t.save(os.path.join(L.OUT, fn)); L.META[fn] = {'size': list(t.size)}

def platten_und_grunge(w=1300, h=2300):
    """Grundplatten b-schwarz.jpg / b-weiss.jpg (Papierfaser) und Grunge-Texturen aus dem Kreidetafel-Scan tex/lensfx216.jpg"""
    pap = Image.open(os.path.join(L.ROOT, 'tex', 'paper338.jpg')).convert('L').rotate(90, expand=True).resize((w, h), Image.LANCZOS)
    f = np.asarray(pap).astype(np.float32) / 255; f = f - ndimage.gaussian_filter(f, 40); f = f / max(1e-6, np.abs(f).max())
    for nm, base, amp in (('schwarz', (17, 17, 17), 7.0), ('weiss', (244, 241, 234), 6.0)):
        a = np.array(base, np.float32)[None, None, :] + amp * f[..., None]
        fn = 'b-%s.jpg' % nm; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(L.OUT, fn), quality=92); L.META[fn] = {'size': [w, h]}
    g = Image.open(os.path.join(L.ROOT, 'tex', 'lensfx216.jpg')).convert('L')
    sw = round(g.height * 1080 / 1920); x0 = g.width - sw - 40; g = g.crop((x0, 0, x0 + sw, g.height)).resize((1080, 1920), Image.LANCZOS)
    a = np.asarray(g).astype(np.float32); lo, hi = np.percentile(a, 35), np.percentile(a, 99.7)
    a = np.clip((a - lo) / max(1, hi - lo), 0, 1) ** 1.2 * 255
    for nm, arr in (('hell', a), ('dunkel', 255 - a)):
        fn = 't-grunge-%s.jpg' % nm; Image.fromarray(arr.astype(np.uint8)).convert('RGB').save(os.path.join(L.OUT, fn), quality=90); L.META[fn] = {'size': [1080, 1920]}

# ===================== eigene Vektorgrafiken =====================
SS = 2   # Supersampling
def _fertig(name, im, P, rand=10, extra=None):
    """runterrechnen, Sticker-Kontur, speichern, Punkte (in Zeichen-Pixeln) auf Sticker-Pixel umrechnen"""
    im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
    stk, pad = L.sticker(im, rand); stk.save(os.path.join(L.OUT, name + '.png'))
    Q = {k: [round(v[0] / SS + pad, 1), round(v[1] / SS + pad, 1)] for k, v in P.items()}; Q.setdefault('mitte', [stk.width / 2, stk.height / 2])
    L.META[name + '.png'] = dict({'size': list(stk.size), 'pts': Q, 'alpha': list(stk.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())}, **(extra or {}))
    return stk

def _zyl_schatten(W, x0, x1, hl=-0.42):
    """Helligkeit eines Zylinders ueber x (Licht von links vorn)"""
    x = np.arange(W, dtype=np.float32); u = np.clip((x - (x0 + x1) / 2) / ((x1 - x0) / 2), -1, 1)
    return 0.62 + 0.38 * np.sqrt(1 - u ** 2) - 0.20 * np.clip(u, 0, 1) + 0.22 * np.exp(-((u - hl) / 0.16) ** 2)

TANK_GRAU = (128, 132, 134); TANK_BRAUN = (112, 64, 32); SIRUP = (74, 36, 12)
def tank(name, art='grau', w=900):
    """Sirup-Tank (90 ft breit, 50 ft hoch -> breit und gedrungen) in Seitenansicht, leicht von oben: Zylinder aus genieteten Blechringen,
    flaches Kegeldach. art: grau | leck (Sirup laeuft aus den Naehten) | braun (braun angemalt, Lecks verdeckt). Alle drei gleiche Silhouette."""
    W = w * SS; x0, x1 = 30 * SS, (w - 30) * SS; xc, r = (x0 + x1) / 2, (x1 - x0) / 2; ry = r * 0.16
    top = 150 * SS; bot = top + int(r * 1.05); H = int(bot + ry + 30 * SS)
    base = np.array(TANK_BRAUN if art == 'braun' else TANK_GRAU, np.float32)
    sh = _zyl_schatten(W, x0, x1)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    inx = (X >= x0) & (X <= x1); ell_b = ((X - xc) / r) ** 2 + ((Y - bot) / ry) ** 2 <= 1
    body = inx & (((Y >= top) & (Y <= bot)) | ell_b)
    col = base[None, None, :] * sh[None, :, None] * np.ones((H, 1, 1), np.float32)
    if art == 'braun':   # Pinselstriche quer (Farbe frisch, leicht ungleichmaessig)
        rng = np.random.default_rng(7); streak = ndimage.gaussian_filter(rng.normal(0, 1, (H // 6 + 1, W // 60 + 1)), (0.8, 2.5))
        streak = np.kron(streak, np.ones((6, 60)))[:H, :W]; col = col * (1 + 0.06 * streak[..., None])
    rgba = np.zeros((H, W, 4), np.float32); rgba[..., :3] = col; rgba[..., 3] = body * 255
    im = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
    dark = tuple(int(v * 0.55) for v in base); lite = tuple(min(255, int(v * 1.25)) for v in base)
    apex = (xc, top - r * 0.28)
    roof = [(xc + r * math.cos(a), top + ry * math.sin(a)) for a in np.linspace(math.pi, 0, 60)]
    d.polygon([apex] + roof, fill=tuple(min(255, int(v * 1.08)) for v in base) + (255,))
    d.polygon([apex, (x0, top), (xc - r * 0.2, top + ry * 0.98)], fill=lite + (255,))
    d.ellipse([x0, top - ry, x1, top + ry], outline=dark + (255,), width=4 * SS)
    d.line([apex, (x0, top)], fill=dark + (255,), width=4 * SS); d.line([apex, (x1, top)], fill=dark + (255,), width=4 * SS)
    rings = 5; P = {'dach': [apex[0], apex[1] + 40 * SS], 'mitte': [xc, (top + bot) / 2], 'boden': [xc, bot + ry * 0.7],
                    'links': [x0 + 40 * SS, (top + bot) / 2], 'rechts': [x1 - 40 * SS, (top + bot) / 2], 'oben': [xc, top]}
    naht_y = []
    for i in range(1, rings):
        yy = top + (bot - top) * i / rings; naht_y.append(yy)
        arc = [(xc + r * math.cos(a), yy + ry * math.sin(a)) for a in np.linspace(0, math.pi, 80)]
        d.line(arc, fill=dark + (255,), width=3 * SS)
        for a in np.linspace(0.08, math.pi - 0.08, 46):
            px, py = xc + r * math.cos(a), yy + ry * math.sin(a) - 7 * SS; rr = 2.6 * SS * (0.55 + 0.45 * math.sin(a))
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=dark + (255,))
    for i in range(rings):
        y0 = top + (bot - top) * i / rings; y1 = top + (bot - top) * (i + 1) / rings
        for a in (np.linspace(0.35, math.pi - 0.35, 5) + (0.18 if i % 2 else 0)):
            px = xc + r * math.cos(a); yo = ry * math.sin(a)
            d.line([(px, y0 + yo + 4 * SS), (px, y1 + yo - 4 * SS)], fill=dark + (255,), width=2 * SS)
            for yy in np.linspace(y0 + yo + 14 * SS, y1 + yo - 14 * SS, 6): d.ellipse([px + 4 * SS, yy - 2.2 * SS, px + 8.4 * SS, yy + 2.2 * SS], fill=dark + (255,))
    d.arc([x0, bot - ry, x1, bot + ry], 0, 180, fill=dark + (255,), width=5 * SS)
    d.line([(x0, top), (x0, bot)], fill=dark + (255,), width=4 * SS); d.line([(x1, top), (x1, bot)], fill=dark + (255,), width=4 * SS)
    # Lecks: Sirup quillt an Nahtstellen raus und laeuft runter (bleibt innerhalb der Silhouette -> gleiche Form wie braun)
    LECK = [(0.30, 1, 0.95), (0.58, 2, 0.75), (0.80, 1, 1.25), (0.44, 3, 0.55)]
    for j, (fx, ri, lang) in enumerate(LECK):
        a = math.pi * (1 - fx); px = xc + r * math.cos(a); py = naht_y[ri] + ry * math.sin(a)
        P['leck%d' % (j + 1)] = [px, py + 20 * SS]
        if art == 'leck':
            ly = min(bot + ry * math.sin(a) - 22 * SS, py + lang * (bot - top) * 0.42); ww = 15 * SS
            d.rounded_rectangle([px - ww / 2, py - 4 * SS, px + ww / 2, ly], radius=ww / 2, fill=SIRUP + (255,))
            d.ellipse([px - ww * 0.95, ly - ww * 1.1, px + ww * 0.95, ly + ww * 0.6], fill=SIRUP + (255,))
            d.ellipse([px - 36 * SS, py - 12 * SS, px + 36 * SS, py + 12 * SS], fill=SIRUP + (255,))
            d.line([(px - ww * 0.2, py + 8 * SS), (px - ww * 0.2, ly - 8 * SS)], fill=(176, 116, 64, 255), width=3 * SS)
            for k in (-1, 1):
                qx = px + k * 22 * SS; d.rounded_rectangle([qx - 5 * SS, py, qx + 5 * SS, py + (34 + 18 * (j % 2)) * SS], radius=5 * SS, fill=SIRUP + (255,))
        elif art == 'braun':
            d.ellipse([px - 30 * SS, py - 10 * SS, px + 30 * SS, py + 26 * SS], fill=tuple(int(v * 0.90) for v in TANK_BRAUN) + (255,))
    return _fertig(name, im, P, rand=10)

def eimer(name='f-eimer', h=560):
    """Farbeimer (Blech, braune Farbe, uebergelaufen) mit Pinsel (Holzstiel, Zwinge, braune Borsten) schraeg drin"""
    W, H = int(h * 0.92) * SS, h * SS; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bx0, bx1, by0, by1 = W * 0.08, W * 0.78, H * 0.42, H * 0.95; ery = (bx1 - bx0) * 0.14; bxc = (bx0 + bx1) / 2
    ang = math.radians(28); L0 = H * 0.66
    cx, cy = bxc + W * 0.06, by0 + ery * 0.2
    def rot(px, py): return (cx + (px - cx) * math.cos(ang) - (py - cy) * math.sin(ang), cy + (px - cx) * math.sin(ang) + (py - cy) * math.cos(ang))
    def rect(xa, ya, xb, yb): return [rot(x, y) for x, y in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))]
    def pinsel():
        d.polygon(rect(cx - 15 * SS, cy - L0, cx + 15 * SS, cy - L0 * 0.40), fill=(176, 122, 70, 255), outline=(90, 58, 30, 255))
        d.polygon(rect(cx - 21 * SS, cy - L0 * 0.40, cx + 21 * SS, cy - L0 * 0.24), fill=(170, 172, 170, 255), outline=(80, 80, 80, 255))
        d.polygon(rect(cx - 24 * SS, cy - L0 * 0.24, cx + 24 * SS, cy + 10 * SS), fill=TANK_BRAUN + (255,), outline=(60, 32, 14, 255))
    pinsel()
    sh = _zyl_schatten(W, bx0, bx1); Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    body = (X >= bx0) & (X <= bx1) & (((Y >= by0) & (Y <= by1)) | (((X - bxc) / ((bx1 - bx0) / 2)) ** 2 + ((Y - by1) / ery) ** 2 <= 1))
    col = np.array([186, 190, 192], np.float32)[None, None, :] * sh[None, :, None] * np.ones((H, 1, 1), np.float32)
    lay = np.zeros((H, W, 4), np.float32); lay[..., :3] = col; lay[..., 3] = body * 255
    im.alpha_composite(Image.fromarray(np.clip(lay, 0, 255).astype(np.uint8), 'RGBA')); d = ImageDraw.Draw(im)
    d.ellipse([bx0, by0 - ery, bx1, by0 + ery], fill=(96, 56, 26, 255), outline=(70, 70, 70, 255), width=4 * SS)
    d.ellipse([bx0 + 30 * SS, by0 - ery * 0.55, bxc + 10 * SS, by0 + ery * 0.05], fill=(140, 84, 44, 255))
    # sichtbarer Teil des Pinsels ueber der Farbe (Stiel + Zwinge), Borsten stecken in der Farbe
    d.polygon(rect(cx - 15 * SS, cy - L0, cx + 15 * SS, cy - L0 * 0.40), fill=(176, 122, 70, 255), outline=(90, 58, 30, 255))
    d.polygon(rect(cx - 21 * SS, cy - L0 * 0.40, cx + 21 * SS, cy - L0 * 0.24), fill=(170, 172, 170, 255), outline=(80, 80, 80, 255))
    d.polygon(rect(cx - 24 * SS, cy - L0 * 0.24, cx + 24 * SS, cy - L0 * 0.10), fill=TANK_BRAUN + (255,), outline=(60, 32, 14, 255))
    for fx, l in ((0.18, 0.20), (0.36, 0.34), (0.63, 0.14)):
        px = bx0 + (bx1 - bx0) * fx; uu = (px - bxc) / ((bx1 - bx0) / 2); py = by0 + ery * math.sqrt(max(0, 1 - uu * uu)) - 4 * SS
        d.rounded_rectangle([px - 8 * SS, py, px + 8 * SS, py + (by1 - by0) * l], radius=8 * SS, fill=(96, 56, 26, 255))
        d.ellipse([px - 11 * SS, py + (by1 - by0) * l - 14 * SS, px + 11 * SS, py + (by1 - by0) * l + 8 * SS], fill=(96, 56, 26, 255))
    for f in (0.30, 0.75):
        yy = by0 + (by1 - by0) * f; d.arc([bx0, yy - ery, bx1, yy + ery], 0, 180, fill=(120, 122, 124, 255), width=3 * SS)
    d.arc([bx0, by1 - ery, bx1, by1 + ery], 0, 180, fill=(90, 92, 94, 255), width=4 * SS)
    P = {'pinsel': list(rot(cx, cy - L0 * 0.85)), 'borsten': list(rot(cx, cy - L0 * 0.17)), 'eimer': [bxc, (by0 + by1) / 2], 'farbe': [bxc, by0]}
    return _fertig(name, im, P, rand=10)

def becken(name='f-becken', w=760):
    """olympisches Schwimmbecken von oben (50 m x 25 m = 2:1), Wasser hellblau mit Wellenlicht, 8 Bahnen"""
    W, H = w * SS, int(w * 0.5) * SS + 60 * SS; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    m = 30 * SS; d.rounded_rectangle([0, 0, W - 1, H - 1], radius=18 * SS, fill=(236, 234, 228, 255), outline=(150, 150, 150, 255), width=3 * SS)
    x0, y0, x1, y1 = m, m, W - m, H - m
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    wv = 0.5 + 0.5 * np.sin(X / (23 * SS) + np.sin(Y / (31 * SS)) * 2.2) * np.sin(Y / (19 * SS) + X / (57 * SS))
    wasser = np.dstack([60 + 40 * wv, 168 + 35 * wv, 214 + 25 * wv, np.full_like(wv, 255)])
    wi = Image.fromarray(np.clip(wasser, 0, 255).astype(np.uint8), 'RGBA').crop((x0, y0, x1, y1)); im.paste(wi, (x0, y0)); d = ImageDraw.Draw(im)
    for i in range(8):
        yy = y0 + (y1 - y0) * (i + 0.5) / 8; d.line([(x0 + 70 * SS, yy), (x1 - 70 * SS, yy)], fill=(30, 60, 90, 255), width=4 * SS)
        d.line([(x0 + 70 * SS, yy - 12 * SS), (x0 + 70 * SS, yy + 12 * SS)], fill=(30, 60, 90, 255), width=4 * SS); d.line([(x1 - 70 * SS, yy - 12 * SS), (x1 - 70 * SS, yy + 12 * SS)], fill=(30, 60, 90, 255), width=4 * SS)
        d.rectangle([x0 - 24 * SS, yy - 9 * SS, x0 - 6 * SS, yy + 9 * SS], fill=(250, 250, 250, 255), outline=(120, 120, 120, 255))
    for i in range(1, 8):
        yy = y0 + (y1 - y0) * i / 8
        for k, xx in enumerate(np.arange(x0 + 10 * SS, x1 - 10 * SS, 18 * SS)):
            d.ellipse([xx - 5 * SS, yy - 5 * SS, xx + 5 * SS, yy + 5 * SS], fill=(214, 60, 52, 255) if (k // 3) % 2 else (250, 250, 250, 255))
    d.rectangle([x0, y0, x1, y1], outline=(40, 110, 150, 255), width=4 * SS)
    return _fertig(name, im, {'mitte': [W / 2, H / 2], 'rand_r': [x1, H / 2], 'rand_o': [W / 2, y0]}, rand=8)

def _spline(P, n=24):
    """Catmull-Rom durch die Punkte P (geschlossen)"""
    out = []; m = len(P)
    for i in range(m):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    return out

def welle(name='f-welle', w=900):
    """Sirupwelle (Seitenansicht): hoher dunkelbrauner Wellenberg, der sich nach rechts ueberschlaegt (Roehre), glaenzend, mit Tropfen"""
    W, H = w * SS, int(w * 0.80) * SS
    K = [(0.00, 1.00), (0.00, 0.93), (0.20, 0.78), (0.40, 0.52), (0.56, 0.26), (0.68, 0.11), (0.80, 0.07), (0.90, 0.11), (0.97, 0.22),
         (0.985, 0.33), (0.95, 0.40), (0.90, 0.34), (0.86, 0.33), (0.83, 0.40), (0.84, 0.55), (0.89, 0.72), (0.96, 0.88), (1.00, 1.00)]
    P = [(x * (W - 8 * SS) + 4 * SS, y * (H - 8 * SS) + 4 * SS) for x, y in K]
    # Ecken unten nicht verrunden: Spline nur ueber die Kurve, unten gerade Kante
    kurve = _spline(P, 30)
    mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).polygon(kurve, fill=255)
    m = np.asarray(mk).astype(np.float32) / 255
    dist = ndimage.distance_transform_edt(m > 0.5)   # Abstand zur Kante: Rand hell (Glanz), innen dunkel
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    rim = np.exp(-dist / (18 * SS)); tief = np.clip(dist / (160 * SS), 0, 1)
    shade = 0.85 + 0.9 * rim * (Y < H * 0.75) - 0.45 * tief + 0.06 * np.sin(X / (35 * SS) - Y / (22 * SS))
    col = np.array(SIRUP, np.float32)[None, None, :] * shade[..., None]
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255), m * 255]).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
    gl = [q for q in _spline(P, 30)[30 * 2:30 * 9]]   # Glanzlinie auf dem Ruecken bis in die Lippe
    d.line([(x + 6 * SS, y + 12 * SS) for x, y in gl], fill=(206, 146, 84, 235), width=5 * SS)
    for fx, fy, r in ((0.93, 0.05, 13), (0.99, 0.14, 9), (0.74, 0.03, 8), (0.97, 0.47, 11), (0.92, 0.52, 7)):
        cx, cy = fx * (W - 30 * SS) + 15 * SS, fy * (H - 30 * SS) + 15 * SS
        d.ellipse([cx - r * SS, cy - r * SS, cx + r * SS, cy + r * SS], fill=SIRUP + (255,))
        d.ellipse([cx - r * SS * 0.55, cy - r * SS * 0.6, cx - r * SS * 0.05, cy - r * SS * 0.15], fill=(206, 146, 84, 255))
    Q = {'kamm': [0.80 * W, 0.07 * H], 'fuss': [0.50 * W, 0.98 * H], 'mitte': [0.55 * W, 0.62 * H], 'front': [0.90 * W, 0.70 * H],
         'roehre': [0.88 * W, 0.45 * H], 'oben_mitte': [0.50 * W, 0.40 * H]}
    return _fertig(name, im, Q, rand=10)

def haus(name='f-haus', h=620):
    """dreistoeckiges Holzhaus (Boston North End): Satteldach, Schindeln, Fenster, Tuer"""
    W, H = int(h * 0.62) * SS, h * SS; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    roof = H * 0.24
    d.rectangle([W * 0.68, H * 0.06, W * 0.78, roof * 0.9], fill=(130, 70, 50, 255), outline=(60, 34, 24, 255))
    d.polygon([(0, roof), (W / 2, H * 0.02), (W, roof)], fill=(92, 84, 80, 255), outline=(40, 36, 34, 255))
    d.rectangle([W * 0.05, roof, W * 0.95, H - 1], fill=(214, 200, 172, 255), outline=(60, 52, 44, 255), width=3 * SS)
    for yy in np.arange(roof + 8 * SS, H, 14 * SS): d.line([(W * 0.05 + 3 * SS, yy), (W * 0.95 - 3 * SS, yy)], fill=(190, 174, 146, 255), width=SS)
    for r_ in range(3):
        for c_ in range(3):
            if r_ == 2 and c_ == 1: continue
            x = W * (0.16 + 0.27 * c_); y = roof + (H - roof) * (0.08 + 0.31 * r_)
            d.rectangle([x, y, x + W * 0.17, y + (H - roof) * 0.19], fill=(70, 86, 98, 255), outline=(250, 248, 242, 255), width=4 * SS)
            d.line([(x + W * 0.085, y), (x + W * 0.085, y + (H - roof) * 0.19)], fill=(250, 248, 242, 255), width=3 * SS)
    d.rectangle([W * 0.42, H * 0.80, W * 0.58, H - 1], fill=(104, 62, 36, 255), outline=(50, 30, 16, 255), width=3 * SS)
    return _fertig(name, im, {'dach': [W / 2, H * 0.02], 'boden': [W / 2, H - 1], 'mitte': [W / 2, H * 0.55]}, rand=8)

def bauplan(name='f-bauplan', w=820):
    """Bauplan (Blaupause): Tank in Ansicht + Draufsicht, Bemassung, Rechnungs-Zeilen (Schlangenlinien statt Schrift), Unterschrift, leeres Stempelfeld"""
    W, H = w * SS, int(w * 1.18) * SS; im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    rng = np.random.default_rng(3)
    n = ndimage.gaussian_filter(rng.normal(0, 1, (H // 8 + 1, W // 8 + 1)), 2); n = np.kron(n, np.ones((8, 8)))[:H, :W]
    bg = np.dstack([28 + 6 * n, 74 + 8 * n, 140 + 10 * n, np.full((H, W), 255.0)])
    im.paste(Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), 'RGBA')); d = ImageDraw.Draw(im)
    Wl = (232, 240, 250, 255); lw = 3 * SS
    d.rectangle([22 * SS, 22 * SS, W - 22 * SS, H - 22 * SS], outline=Wl, width=lw)
    d.line([(22 * SS, H * 0.80), (W - 22 * SS, H * 0.80)], fill=Wl, width=lw); d.line([(W * 0.55, H * 0.80), (W * 0.55, H - 22 * SS)], fill=Wl, width=lw)
    tx0, tx1, ty0, ty1 = W * 0.12, W * 0.62, H * 0.16, H * 0.40; ry = (tx1 - tx0) * 0.08
    d.line([(tx0, ty0), (tx0, ty1)], fill=Wl, width=lw); d.line([(tx1, ty0), (tx1, ty1)], fill=Wl, width=lw)
    d.ellipse([tx0, ty0 - ry, tx1, ty0 + ry], outline=Wl, width=lw); d.arc([tx0, ty1 - ry, tx1, ty1 + ry], 0, 180, fill=Wl, width=lw)
    d.line([(tx0, ty0), ((tx0 + tx1) / 2, ty0 - (tx1 - tx0) * 0.14), (tx1, ty0)], fill=Wl, width=lw)
    for f in (0.2, 0.4, 0.6, 0.8): yy = ty0 + (ty1 - ty0) * f; d.arc([tx0, yy - ry, tx1, yy + ry], 0, 180, fill=Wl, width=SS)
    d.line([(tx0, ty1 + 40 * SS), (tx1, ty1 + 40 * SS)], fill=Wl, width=2 * SS)
    for x in (tx0, tx1): d.line([(x, ty1 + 28 * SS), (x, ty1 + 52 * SS)], fill=Wl, width=2 * SS)
    d.line([(tx1 + 30 * SS, ty0), (tx1 + 30 * SS, ty1)], fill=Wl, width=2 * SS)
    for y in (ty0, ty1): d.line([(tx1 + 18 * SS, y), (tx1 + 42 * SS, y)], fill=Wl, width=2 * SS)
    cx, cy, cr = W * 0.81, H * 0.28, W * 0.11
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], outline=Wl, width=lw); d.line([(cx - cr, cy), (cx + cr, cy)], fill=Wl, width=SS); d.line([(cx, cy - cr), (cx, cy + cr)], fill=Wl, width=SS)
    ry0 = H * 0.52
    for i in range(6):
        y = ry0 + i * 30 * SS; x = W * 0.10; ln = W * (0.50 + 0.25 * rng.random())
        d.line([(x + t, y + math.sin(t / (6.5 * SS) + i) * 4 * SS) for t in np.arange(0, ln, 3 * SS)], fill=Wl, width=2 * SS)
        e = x + ln * 0.62; d.line([(e, y - 5 * SS), (e + 16 * SS, y - 5 * SS)], fill=Wl, width=2 * SS); d.line([(e, y + 4 * SS), (e + 16 * SS, y + 4 * SS)], fill=Wl, width=2 * SS)
    d.line([(W * 0.10, ry0 + 6 * 30 * SS - 8 * SS), (W * 0.80, ry0 + 6 * 30 * SS - 8 * SS)], fill=Wl, width=lw)
    sx, sy = W * 0.60, H * 0.90
    d.line([(sx + t * W * 0.30, sy + math.sin(t * 18) * 14 * SS * (1 - t * 0.6) - t * 18 * SS) for t in np.linspace(0, 1, 120)], fill=Wl, width=3 * SS)
    d.line([(W * 0.59, H * 0.935), (W * 0.93, H * 0.935)], fill=Wl, width=2 * SS)
    P = {'tank': [(tx0 + tx1) / 2, (ty0 + ty1) / 2], 'rechnung': [W * 0.44, ry0 + 75 * SS], 'unterschrift': [W * 0.75, H * 0.89],
         'stempelfeld': [W * 0.28, H * 0.895], 'mitte': [W / 2, H / 2], 'ergebnis': [W * 0.44, ry0 + 6 * 30 * SS - 8 * SS]}
    return _fertig(name, im, P, rand=10)

def stempel(name='f-stempel', d0=300):
    """Pruefstempel (rot, doppelter Ring, Stern + zwei Balken, KEINE Schrift), leicht unregelmaessig gedrueckt"""
    W = d0 * SS; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = W / 2; RED = (196, 40, 36, 255)
    d.ellipse([8 * SS, 8 * SS, W - 8 * SS, W - 8 * SS], outline=RED, width=12 * SS); d.ellipse([34 * SS, 34 * SS, W - 34 * SS, W - 34 * SS], outline=RED, width=5 * SS)
    st = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = W * (0.20 if i % 2 == 0 else 0.085); st.append((c + rr * math.cos(a), c - 22 * SS + rr * math.sin(a)))
    d.polygon(st, fill=RED)
    d.rectangle([c - W * 0.26, c + 40 * SS, c + W * 0.26, c + 52 * SS], fill=RED); d.rectangle([c - W * 0.18, c + 66 * SS, c + W * 0.18, c + 76 * SS], fill=RED)
    a = np.asarray(im).astype(np.float32); rng = np.random.default_rng(5)
    holes = ndimage.gaussian_filter(rng.random(a.shape[:2]), 2.2); a[..., 3] *= np.clip((holes - 0.44) * 12 + 0.6, 0, 1)
    im = Image.fromarray(a.astype(np.uint8), 'RGBA')
    return _fertig(name, im, {'mitte': [c, c]}, rand=8)

LOC = 'Library of Congress, Prints & Photographs Division, American National Red Cross Collection; "No known restrictions on publication" (gemeinfrei)'
BCA = 'City of Boston Archives 9800-018-054, ueber archive.org (historic-boston-early-photographs), Public Domain Mark'
ENR = 'Engineering News-Record Bd. 82 (15.05.1919) S. 974-975, B. S. Brown; Scan Boston Public Library / archive.org (engineeringnewsr1919brow); US-Veroeffentlichung 1919, gemeinfrei'
CRED = {   # Rohdatei -> (kurz, lizenz, quelle, motiv)
    'loc-anrc-14968.jpg': ('Foto: Library of Congress', LOC, 'https://www.loc.gov/item/2017679979/', 'Boston nach der Sirupflut, Januar 1919: Commercial Street, Truemmer, Rotkreuz-Wagen, Hochbahn'),
    'bca-9800-018-054.jpg': ('Foto: City of Boston Archives', BCA, 'https://archive.org/details/historic-boston-early-photographs', 'Hochbahn (Boston Elevated Railway) nach der Sirupflut, Januar 1919, Tankbleche unter den Traegern'),
    'enr-1919-975.jpg': ('Foto: Engineering News-Record 1919', ENR, 'https://archive.org/details/engineeringnewsr1919brow/page/n1196', 'Fig. 3-6: abgescherte Hochbahn-Stuetze, Tankdach und Tankboden, Tankbleche um die Stuetzen'),
    'enr-1919-974.jpg': ('Zeichnung: Engineering News-Record 1919', ENR, 'https://archive.org/details/engineeringnewsr1919brow/page/n1195', 'Fig. 1 Lageplan, Fig. 2 Nietverbindungen des Tanks'),
}
USE = {}
def merk(out, roh): USE[out] = roh
F3, F4, F5, F6 = (0.055, 0.087, 0.48, 0.26), (0.055, 0.622, 0.48, 0.815), (0.513, 0.343, 0.94, 0.558), (0.517, 0.81, 0.94, 0.935)
FIG1, FIG2 = (0.07, 0.585, 0.505, 0.885), (0.525, 0.405, 0.975, 0.657)
LOCF = (0.128, 0.07, 0.918, 0.93)   # Foto ohne Karton

def alles():
    # ---------- Abzuege (Punkte in Bruchteilen des GANZEN Rohbilds, nach Ansehen mit Raster notiert) ----------
    ab('strasse', R('loc-anrc-14968.jpg'), (0.37, 0.19, 0.918, 0.62), 860, {'truemmer': (0.62, 0.43), 'sirup': (0.72, 0.36), 'wagen': (0.56, 0.48), 'mitte': (0.62, 0.41)}, warm=0.4); merk('p-strasse.jpg', 'loc-anrc-14968.jpg')
    ab('hochbahn', R('bca-9800-018-054.jpg'), (0.0, 0.0, 0.915, 1.0), 680, {'bleche': (0.63, 0.65), 'mitte': (0.45, 0.5)}, warm=0.4); merk('p-hochbahn.jpg', 'bca-9800-018-054.jpg')
    ab('wrack', R('enr-1919-975.jpg'), F4, 560, {'dach': (0.20, 0.70), 'mitte': (0.27, 0.72)}, warm=0.3); merk('p-wrack.jpg', 'enr-1919-975.jpg')
    ab('nieten', R('enr-1919-974.jpg'), FIG2, 560, {'naht': (0.64, 0.55), 'mitte': (0.75, 0.53)}, warm=0.2); merk('p-nieten.jpg', 'enr-1919-974.jpg')
    # ---------- eigene Grafiken ----------
    for art in ('grau', 'leck', 'braun'): tank('f-tank' if art == 'grau' else 'f-tank-' + art, art)
    eimer(); becken(); welle(); haus(); bauplan()   # kein Stempel: rote Stempel sind seit enno nicht mehr erlaubt (aemock VOX)
    lg = Image.open(os.path.join(L.OUT, 'logo.png')); L.META['logo.png'] = {'size': list(lg.size), 'pts': {'mitte': [lg.width / 2, lg.height / 2]}}
    # ---------- Hintergrund (Chris Moran TikTok 13): Graustufen-Collage + Tint im Build, Schwarz/Weiss je 2 Szenen ----------
    G = lambda n, f, **k: (grau_schicht(n, R(f), **k), merk('g-%s.png' % n, f))
    G('strasse', 'loc-anrc-14968.jpg', crop=LOCF, w=1200, seed=1)
    G('truemmer', 'loc-anrc-14968.jpg', crop=(0.45, 0.22, 0.918, 0.58), w=1100, seed=2)
    G('wagen', 'loc-anrc-14968.jpg', crop=(0.14, 0.50, 0.70, 0.93), w=1100, seed=3)
    G('gleise', 'loc-anrc-14968.jpg', crop=(0.13, 0.07, 0.55, 0.50), w=1000, seed=4)
    G('hochbahn', 'bca-9800-018-054.jpg', crop=(0.0, 0.0, 0.915, 1.0), w=1100, seed=5)
    G('stuetze', 'enr-1919-975.jpg', crop=F3, seed=6)
    G('dach', 'enr-1919-975.jpg', crop=F4, seed=7)
    G('mantel', 'enr-1919-975.jpg', crop=F5, seed=8)
    G('bleche', 'enr-1919-975.jpg', crop=F6, seed=9)
    G('lageplan', 'enr-1919-974.jpg', crop=FIG1, seed=10)
    G('nieten', 'enr-1919-974.jpg', crop=FIG2, seed=11)
    platten_und_grunge()
    json.dump(L.META, open(os.path.join(L.ROOT, 'data', 'bilder.json'), 'w'), indent=1)
    cj = os.path.join(L.OUT, 'credits.json'); alt = json.load(open(cj, encoding='utf-8'))
    C = {k: alt[k] for k in ('logo.png', 'logo-ecke.png') if k in alt}
    for out, roh in USE.items():
        k, lz, q, mo = CRED[roh]; C[out] = {'kurz': k, 'lizenz': lz, 'quelle': q, 'motiv': mo, 'roh': 'archiv/roh/' + roh, 'geprueft': 'angesehen 01.12.2026'}
    for f, mo in (('f-tank.png', 'Sirup-Tank, Seitenansicht'), ('f-tank-leck.png', 'Sirup-Tank mit Lecks an den Naehten'), ('f-tank-braun.png', 'Sirup-Tank braun angemalt'),
                  ('f-eimer.png', 'Farbeimer mit Pinsel'), ('f-becken.png', 'Olympisches Schwimmbecken von oben'), ('f-welle.png', 'Sirupwelle'),
                  ('f-haus.png', 'Dreistoeckiges Holzhaus'), ('f-bauplan.png', 'Bauplan (Blaupause) mit Berechnung und Unterschrift')):
        C[f] = {'kurz': '', 'lizenz': 'eigene Grafik', 'quelle': 'gen/bilder_sirup.py', 'motiv': mo + ' (eigene Vektorgrafik)', 'geprueft': 'angesehen 01.12.2026'}
    json.dump(C, open(cj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(len(L.META), 'Bilder:', ', '.join(sorted(L.META)))

if __name__ == '__main__':
    alles()
