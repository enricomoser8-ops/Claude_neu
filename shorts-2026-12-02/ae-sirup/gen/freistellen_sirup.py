# Ausgeschnittene Objekte (Sticker-Stil): echte Archivfotos aus archiv/roh/ mit rembg freistellen, Halo weg (Alpha hart + 1 px Erosion),
# weisse Kontur -> archiv/o-*.png (RGBA). Schatten/Animation macht AE.
# Aufruf: python3 -I gen/freistellen_sirup.py   (braucht rembg + onnxruntime; Modelle laedt rembg selbst)
# 01.12.: Rotkreuz-Wagen (LOC): rembg verliert das graue Planendach vor dem grauen Schlamm -> Dach-Polygon (von Hand nach Ansehen) dazu.
#         Tankdach aus Engineering News-Record Fig. 4 (Rasterdruck) laesst sich nicht freistellen -> dort Rechteck-Abzug p-wrack.
import os, sys, json
ONLY = [a for a in sys.argv[1:] if not a.startswith('--')]
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from rembg import new_session, remove
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = os.path.join(ROOT, 'archiv')
def _rk(pts): return [(4010 + x * 1.103 - 4200, 5367 + y * 1.103 - 5480) for x, y in pts]   # Ansichtspunkte (2000er-Vorschau des Ausschnitts) -> Ausschnitt-Pixel
DACH = _rk([(680, 215), (930, 138), (1645, 222), (1682, 238), (1668, 320), (1580, 330), (900, 268), (700, 262), (640, 300)])
# (Quelle, Ausgabe, Modell, Zuschnitt (l,o,r,u) Quellpixel, Laengste Seite, Konturbreite, Zusatz-Polygone im Zuschnitt)
JOBS = [('loc-anrc-14968.jpg', 'o-rotkreuz.png', 'isnet-general-use', (4200, 5480, 6230, 6430), 1000, 14, [DACH])]   # Rotkreuz-Wagen mit Helferin und Helfer
S = {}; CROPS = {}
for src, dst, model, crop, lmax, rand, polys in JOBS:
    if ONLY and dst not in ONLY: continue
    if model not in S: S[model] = new_session(model)
    im = Image.open(os.path.join(A, 'roh', src)).convert('RGB')
    if crop: im = im.crop(crop)
    cut = remove(im, session=S[model], post_process_mask=True)
    a = np.array(cut.split()[3]).astype(np.float32)
    m = (a > 140)
    if polys:
        pm = Image.new('L', im.size, 0)
        for p in polys: ImageDraw.Draw(pm).polygon(p, fill=255)
        m = m | (np.array(pm) > 0)
    m = ndimage.binary_closing(m, iterations=4)
    lab, n = ndimage.label(m)
    if n > 1:
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)); keep = 1 + int(np.argmax(sz)); m = lab == keep
    m = ndimage.binary_fill_holes(m)
    mI = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
    bb = mI.getbbox(); mg = 12
    bb = (max(0, bb[0] - mg), max(0, bb[1] - mg), min(im.width, bb[2] + mg), min(im.height, bb[3] + mg)); im = im.crop(bb); mI = mI.crop(bb)
    CROPS[dst] = [bb[0] + crop[0], bb[1] + crop[1], bb[2] + crop[0], bb[3] + crop[1]]
    k = lmax / max(im.size); W, H = round(im.width * k), round(im.height * k)
    rgb = im.resize((W, H), Image.LANCZOS); mm = mI.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    pad = rand + 4; big = Image.new('L', (W + 2 * pad, H + 2 * pad), 0); big.paste(mm, (pad, pad))
    ring = big.point(lambda v: 255 if v > 100 else 0)
    for _ in range(rand // 2): ring = ring.filter(ImageFilter.MaxFilter(5))
    ring = ring.filter(ImageFilter.GaussianBlur(0.8))
    out = Image.new('RGBA', big.size, (0, 0, 0, 0))
    out.paste(Image.new('RGBA', big.size, (253, 250, 243, 255)), (0, 0), ring)   # Kontur PAPER #FDFAF3
    fg = Image.new('RGBA', big.size, (0, 0, 0, 0)); fg.paste(rgb.convert('RGBA'), (pad, pad)); fg.putalpha(big)
    out = Image.alpha_composite(out, fg)
    out.save(os.path.join(A, dst)); print(dst, out.size)
os.makedirs(os.path.join(A, 'roh'), exist_ok=True)
_cj = os.path.join(A, 'roh', 'crops_freisteller.json'); _c = json.load(open(_cj)) if os.path.exists(_cj) else {}; _c.update(CROPS); json.dump(_c, open(_cj, 'w'), indent=1)
if '--nur-bilder' in sys.argv: sys.exit(0)
# ---------- Bildpunkte (Pixel der o-*.png, nach Ansehen notiert) + Bildnachweise ----------
PTS = {'o-rotkreuz.png': {'kreuz': [548, 160], 'dach': [560, 60], 'helfer': [915, 280], 'rad': [75, 330], 'mitte': [500, 250]}}
CRED = {'o-rotkreuz.png': 'loc-anrc-14968.jpg'}
import importlib.util
_sp = importlib.util.spec_from_file_location('bs', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilder_sirup.py')); _bs = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_bs)
bj = os.path.join(ROOT, 'data', 'bilder.json'); B = json.load(open(bj, encoding='utf-8'))
for f, p in PTS.items():
    im = Image.open(os.path.join(A, f)); B[f] = {'size': list(im.size), 'pts': p, 'alpha': list(im.split()[3].getbbox())}
json.dump(B, open(bj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
cj = os.path.join(A, 'credits.json'); C = json.load(open(cj, encoding='utf-8'))
for f, roh in CRED.items():
    k, lz, q, mo = _bs.CRED[roh]; C[f] = {'kurz': k, 'lizenz': lz, 'quelle': q, 'motiv': 'Rotkreuz-Krankenwagen mit Helferin und Helfer auf der Commercial Street (freigestellt mit rembg, Dach von Hand ergaenzt, weisse Kontur)', 'roh': 'archiv/roh/' + roh, 'geprueft': 'angesehen 01.12.2026, Raender in voller Groesse'}
json.dump(C, open(cj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('bilder.json + credits.json: o-* eingetragen')
