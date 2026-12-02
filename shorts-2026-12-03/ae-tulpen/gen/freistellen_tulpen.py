# Ausgeschnittene Objekte (Sticker-Stil) fuer den Short 03.12.2026 Tulpen: Bilder aus archiv/roh/ mit rembg und/oder Polygon freistellen,
# Halo weg (Alpha hart + 1 px Erosion), weisse Kontur -> archiv/o-*.png (RGBA). Schatten/Animation macht AE.
# KEINE selbst gezeichneten Gegenstaende (enno 13.11./21.11.), KEINE KI-Bilder (0 Credits).
#   o-tulpe   Jacob Marrel, Tulpe "Joncker" (The Met 337769, CC0), rembg
#   o-tulpe2  Jacob Marrel, Tulpe "S. Petter" (Rijksmuseum RP-T-1967-86, CC0), rembg
#   o-haus    Isaac Gosschalk, Huis Bartolotti Amsterdam 1862 (Rijksmuseum RP-T-1942-164-5(R), CC0), Polygon nach Ansehen mit Raster
# Aufruf: python3 -I gen/freistellen_tulpen.py   (braucht rembg + onnxruntime; Modelle laedt rembg selbst). Vorher gen/bilder_tulpen.py.
import os, sys, json
ONLY = [a for a in sys.argv[1:] if not a.startswith('--')]
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from rembg import new_session, remove
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = os.path.join(ROOT, 'archiv')
def _fr(W, H, crop, pts): return [(fx * W - crop[0], fy * H - crop[1]) for fx, fy in pts]   # Bruchteile des ganzen Bilds -> Zuschnitt-Pixel
BW, BH = 3200, 2128; BC = (480, 64, 2342, 1940)   # Bartolotti: Fassade ohne schraffierte Nachbarwaende, Giebel mit Kuppel und Spitze
HAUS = _fr(BW, BH, BC, [(0.165, 0.905), (0.165, 0.158), (0.378, 0.158), (0.378, 0.118), (0.398, 0.112), (0.405, 0.085), (0.425, 0.072), (0.435, 0.063),
                        (0.437, 0.045), (0.452, 0.045), (0.455, 0.063), (0.468, 0.075), (0.485, 0.09), (0.49, 0.112), (0.505, 0.118), (0.505, 0.158),
                        (0.722, 0.158), (0.722, 0.905)])
# (Quelle, Ausgabe, Modell (None = nur Polygon), Zuschnitt (l,o,r,u) Quellpixel, Laengste Seite, Konturbreite, Zusatz-Polygone im Zuschnitt[, Aussen-Polygon])
JOBS = [('met-marrel-vier-tulpen.jpg', 'o-tulpe.png', 'isnet-general-use', (913, 277, 1740, 2470), 1000, 14, []),   # Joncker, gerader Stiel
        ('rk-marrel-tulpenboek.jpg', 'o-tulpe2.png', 'isnet-general-use', (1696, 440, 2352, 1925), 1000, 14, []),   # S. Petter, gelb-rot mit Blaettern
        ('rk-bartolotti.jpg', 'o-haus.png', None, BC, 1000, 14, [HAUS])]
VARIANTEN = {}

S = {}; CROPS = {}
for job in JOBS:
    src, dst, model, crop, lmax, rand, polys = job[:7]; clip = job[7] if len(job) > 7 else None
    if ONLY and dst not in ONLY: continue
    if model and model not in S: S[model] = new_session(model)
    im = Image.open(os.path.join(A, 'roh', src)).convert('RGB')
    if crop: im = im.crop(crop)
    if model:
        cut = remove(im, session=S[model], post_process_mask=True); m = np.array(cut.split()[3]) > 140
    else: m = np.zeros((im.height, im.width), bool)
    if polys:
        pm = Image.new('L', im.size, 0)
        for p in polys: ImageDraw.Draw(pm).polygon(p, fill=255)
        m = m | (np.array(pm) > 0)
    if clip:
        cm = Image.new('L', im.size, 0); ImageDraw.Draw(cm).polygon(clip, fill=255); m = m & (np.array(cm) > 0)
    m = ndimage.binary_closing(m, iterations=4)
    lab, n = ndimage.label(m)
    if n > 1:
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)); keep = 1 + int(np.argmax(sz)); m = lab == keep
    m = ndimage.binary_fill_holes(m)
    mI = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
    bb = mI.getbbox(); mg = 12
    bb = (max(0, bb[0] - mg), max(0, bb[1] - mg), min(im.width, bb[2] + mg), min(im.height, bb[3] + mg)); im = im.crop(bb); mI = mI.crop(bb)
    c0 = crop or (0, 0); CROPS[dst] = [bb[0] + c0[0], bb[1] + c0[1], bb[2] + c0[0], bb[3] + c0[1]]
    k = lmax / max(im.size); W, H = round(im.width * k), round(im.height * k)
    rgb = im.resize((W, H), Image.LANCZOS); mm = mI.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    pad = rand + 4; big = Image.new('L', (W + 2 * pad, H + 2 * pad), 0); big.paste(mm, (pad, pad))
    ring = big.point(lambda v: 255 if v > 100 else 0)
    for _ in range(rand // 2): ring = ring.filter(ImageFilter.MaxFilter(5))
    ring = ring.filter(ImageFilter.GaussianBlur(0.8))
    for name, fn in [(dst, None)] + VARIANTEN.get(dst, []):
        out = Image.new('RGBA', big.size, (0, 0, 0, 0))
        out.paste(Image.new('RGBA', big.size, (253, 250, 243, 255)), (0, 0), ring)   # Kontur PAPER #FDFAF3
        fg = Image.new('RGBA', big.size, (0, 0, 0, 0)); fg.paste((fn(rgb) if fn else rgb).convert('RGBA'), (pad, pad)); fg.putalpha(big)
        out = Image.alpha_composite(out, fg)
        out.save(os.path.join(A, name)); print(name, out.size)
        if fn: CROPS[name] = CROPS[dst]
os.makedirs(os.path.join(A, 'roh'), exist_ok=True)
_cj = os.path.join(A, 'roh', 'crops_freisteller.json'); _c = json.load(open(_cj)) if os.path.exists(_cj) else {}; _c.update(CROPS); json.dump(_c, open(_cj, 'w'), indent=1)
if '--nur-bilder' in sys.argv: sys.exit(0)
# ---------- Bildpunkte (Pixel der o-*.png, nach Ansehen notiert) + Bildnachweise ----------
PTS = {'o-tulpe.png': {'bluete': [0.50, 0.22], 'stiel': [0.40, 0.68], 'mitte': [0.50, 0.50]},   # Bruchteile der o-*.png, unten in Pixel umgerechnet
       'o-tulpe2.png': {'bluete': [0.46, 0.19], 'mitte': [0.50, 0.50]},
       'o-haus.png': {'giebel': [0.49, 0.12], 'tuer': [0.545, 0.85], 'mitte': [0.50, 0.54]}}
CRED = {'o-tulpe.png': 'met-marrel-vier-tulpen.jpg', 'o-tulpe2.png': 'rk-marrel-tulpenboek.jpg', 'o-haus.png': 'rk-bartolotti.jpg'}
MOTIV = {'o-tulpe.png': 'Jacob Marrel, Tulpe "Joncker" aus einem Tulpenbuch, um 1635 bis 1645 (freigestellt mit rembg, weisse Kontur)',
         'o-tulpe2.png': 'Jacob Marrel, Tulpe "S. Petter" aus einem Tulpenbuch, um 1640 (freigestellt mit rembg, weisse Kontur)',
         'o-haus.png': 'Isaac Gosschalk, Fassade des Huis Bartolotti (Kaufmannshaus von 1617), Herengracht Amsterdam, Aquarell 1862 (Polygon nach Ansehen, weisse Kontur)'}
import importlib.util
_sp = importlib.util.spec_from_file_location('bt', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilder_tulpen.py')); _bs = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_bs)
bj = os.path.join(ROOT, 'data', 'bilder.json'); B = json.load(open(bj, encoding='utf-8'))
for f, p in PTS.items():
    im = Image.open(os.path.join(A, f)); B[f] = {'size': list(im.size), 'pts': {k: [round(v[0] * im.width, 1), round(v[1] * im.height, 1)] for k, v in p.items()}, 'alpha': list(im.split()[3].getbbox())}
json.dump(B, open(bj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
cj = os.path.join(A, 'credits.json'); C = json.load(open(cj, encoding='utf-8'))
for f, roh in CRED.items():
    k, lz, q, mo = _bs.CRED[roh]; C[f] = {'kurz': k, 'lizenz': lz, 'quelle': q, 'motiv': MOTIV[f], 'roh': 'archiv/roh/' + roh, 'geprueft': 'angesehen 02.12.2026, Raender in voller Groesse'}
json.dump(C, open(cj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('bilder.json + credits.json: o-* eingetragen')
