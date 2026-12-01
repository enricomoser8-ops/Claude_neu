# Ausgeschnittene Objekte (Sticker-Stil): Bilder aus archiv/roh/ mit rembg und/oder Polygon freistellen, Halo weg (Alpha hart + 1 px Erosion),
# weisse Kontur -> archiv/o-*.png (RGBA). Schatten/Animation macht AE. KEINE selbst gezeichneten Gegenstaende (enno 13.11./21.11.).
# Echte Fotos: Rotkreuz-Wagen (LOC 1919), Haus (HABS MA-879, Cambridge MA), Schwimmbecken (HABS HI-340, Pearl Harbor).
# KI-Bilder (ElevenLabs gpt-image-2.5-sunburst, je 190 Credits, 01.12.): Tank (braun; grau = entsaettigte Kopie) und Sirupwelle -
# vom echten Purity-Tank gibt es kein gemeinfrei erreichbares Foto, von der Welle gar keins. Nachweis "KI-Bild (ElevenLabs)".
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
def _hb(pts): return [(x * 3593 - 467, y * 5000 - 195) for x, y in pts]   # Bruchteile des ganzen HABS-Fotos -> Zuschnitt-Pixel
# Dachkanten links + rechts (Rinne vor hellem Himmel, rembg franst dort aus) und Ziegelsockel links (dunkel vor dunklem Asphalt) per Helligkeitsprofil vermessen -> Polygon-Kante
HAUS_IN = _hb([(0.16, 0.20), (0.21, 0.18), (0.2269, 0.166), (0.2753, 0.126), (0.33, 0.086), (0.385, 0.045), (0.578, 0.045), (0.65, 0.112), (0.742, 0.197), (0.826, 0.275), (0.862, 0.309), (0.855, 0.33), (0.855, 0.755),
               (0.733, 0.755), (0.72, 0.815), (0.30, 0.826), (0.29, 0.831), (0.144, 0.8205), (0.144, 0.79)])   # Laubengaenge sind durchsichtig -> innen voll
HAUS_AUSSEN = _hb([(0.1375, 0.186), (0.158, 0.189), (0.184, 0.181), (0.2094, 0.1745), (0.2269, 0.1615), (0.2753, 0.1215), (0.3282, 0.0815), (0.3786, 0.041), (0.5755, 0.041), (0.87, 0.3146), (0.876, 0.320), (0.866, 0.326), (0.866, 0.767),
                   (0.733, 0.767), (0.733, 0.832), (0.48, 0.86), (0.30, 0.8355), (0.29, 0.8345), (0.1415, 0.8236), (0.1415, 0.79), (0.1375, 0.776)])   # oben Filmrand-Beschriftung, rechts Nachbarhaus, unten rechts Muelltonnen weg
def _pb(pts): return [(x * 5000 - 200, y * 4053 - 1820) for x, y in pts]   # Bruchteile des HABS-Fotos HI-340 -> Zuschnitt-Pixel
BECKEN = _pb([(0.0486, 0.581), (0.0536, 0.5475), (0.6893, 0.4611), (0.9536, 0.4629), (0.9607, 0.4805), (0.8036, 0.6708), (0.7843, 0.7352), (0.7557, 0.7792), (0.6464, 0.803), (0.6157, 0.8259), (0.6036, 0.8241)])   # Becken + Beckenrand + Leiter, rein von Hand (rembg trennt Beton nicht vom Beton)
# (Quelle, Ausgabe, Modell (None = nur Polygon), Zuschnitt (l,o,r,u) Quellpixel, Laengste Seite, Konturbreite, Zusatz-Polygone im Zuschnitt[, Aussen-Polygon])
JOBS = [('loc-anrc-14968.jpg', 'o-rotkreuz.png', 'isnet-general-use', (4200, 5480, 6230, 6430), 1000, 14, [DACH]),   # Rotkreuz-Wagen mit Helferin und Helfer
        ('habs-ma0258-079997.jpg', 'o-haus.png', 'isnet-general-use', (467, 195, 3162, 4250), 1000, 14, [HAUS_IN], HAUS_AUSSEN),   # Dreifamilienhaus (Triple Decker) Cambridge MA
        ('habs-hi0523-333615.jpg', 'o-becken.png', None, (200, 1820, 4850, 3400), 1000, 12, [BECKEN]),   # leeres Freibad-Becken mit Leiter
        ('ki-elevenlabs-tank.png', 'o-tank-braun.png', 'isnet-general-use', None, 1000, 14, []),   # KI-Bild (ElevenLabs): braun gestrichener Nietentank
        ('ki-elevenlabs-welle.png', 'o-welle.png', 'isnet-general-use', None, 1000, 14, [])]   # KI-Bild (ElevenLabs): Welle aus dunklem Sirup
def _grau(rgb):   # gleicher Tank vor dem Anstrich: entsaettigt, aufgehellt, leicht kalt (Stahl) -> identische Silhouette fuer den Wisch
    g = np.array(rgb.convert('L')).astype(np.float32); g = 58 + 0.95 * g
    return Image.fromarray(np.clip(np.dstack([g * 0.97, g * 0.99, g * 1.03]), 0, 255).astype(np.uint8))
VARIANTEN = {'o-tank-braun.png': [('o-tank.png', _grau)]}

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
PTS = {'o-rotkreuz.png': {'kreuz': [548, 160], 'dach': [560, 60], 'helfer': [915, 280], 'rad': [75, 330], 'mitte': [500, 250]},
       'o-haus.png': {'dach': [322, 21], 'boden': [324, 1022], 'mitte': [343, 518]},
       'o-becken.png': {'mitte': [516, 180], 'leiter': [740, 215]},
       'o-tank.png': {'leck1': [392, 354], 'leck2': [769, 271], 'leck3': [585, 398], 'mitte': [518, 271], 'dach': [518, 36], 'boden': [518, 444]},
       'o-tank-braun.png': {'mitte': [518, 271], 'dach': [518, 36], 'boden': [518, 444]},
       'o-welle.png': {'kamm': [726, 42], 'mitte': [518, 311], 'fuss': [77, 442]}}
CRED = {'o-rotkreuz.png': 'loc-anrc-14968.jpg', 'o-haus.png': 'habs-ma0258-079997.jpg', 'o-becken.png': 'habs-hi0523-333615.jpg',
        'o-tank.png': 'ki-elevenlabs-tank.png', 'o-tank-braun.png': 'ki-elevenlabs-tank.png', 'o-welle.png': 'ki-elevenlabs-welle.png'}
MOTIV = {'o-rotkreuz.png': 'Rotkreuz-Krankenwagen mit Helferin und Helfer auf der Commercial Street (freigestellt mit rembg, Dach von Hand ergaenzt, weisse Kontur)',
         'o-haus.png': 'Dreistoeckiges Holz-Mietshaus (Triple Decker), 1667 Cambridge Street, Cambridge MA (rembg + Polygon, Dachkanten vermessen, ohne Nachbarhaus und Muelltonnen)',
         'o-becken.png': 'Leeres Freibad-Becken mit Leiter, U.S. Naval Base Pearl Harbor (Polygon von Hand, mit Beckenrand)',
         'o-tank.png': 'Stahltank vor dem Anstrich: dasselbe KI-Bild wie o-tank-braun, entsaettigt (gleiche Silhouette fuer den Wisch); Lecks sind gezeichnete Tropfen-Geraete in AE',
         'o-tank-braun.png': 'Braun gestrichener genieteter Stahltank im Stil von 1919 (KI-Bild, kein Foto des echten Tanks), freigestellt mit rembg',
         'o-welle.png': 'Welle aus dunklem Sirup (KI-Bild, Symbolbild), freigestellt mit rembg'}
import importlib.util
_sp = importlib.util.spec_from_file_location('bs', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilder_sirup.py')); _bs = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_bs)
bj = os.path.join(ROOT, 'data', 'bilder.json'); B = json.load(open(bj, encoding='utf-8'))
for f, p in PTS.items():
    im = Image.open(os.path.join(A, f)); B[f] = {'size': list(im.size), 'pts': p, 'alpha': list(im.split()[3].getbbox())}
json.dump(B, open(bj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
cj = os.path.join(A, 'credits.json'); C = json.load(open(cj, encoding='utf-8'))
for f, roh in CRED.items():
    k, lz, q, mo = _bs.CRED[roh]; C[f] = {'kurz': k, 'lizenz': lz, 'quelle': q, 'motiv': MOTIV[f], 'roh': 'archiv/roh/' + roh, 'geprueft': 'angesehen 01.12.2026, Raender in voller Groesse'}
json.dump(C, open(cj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('bilder.json + credits.json: o-* eingetragen')
