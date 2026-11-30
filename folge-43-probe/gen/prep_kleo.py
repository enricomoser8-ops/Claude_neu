# Archivbilder Folge 43 Probe: archiv/roh/* (Wikimedia Commons, Lizenzen in archiv/roh/alle_info.json) -> archiv/p-*.jpg (Abzuege mit Papierrand)
# und archiv/o-*.png (rembg-Freisteller mit Papierkontur, wie freistellen_hubble.py). KEINE Bilder mit Nacktheit oder Toten:
# Gerome 1866 nur als Ausschnitt Caesar + Teppich (Kleopatra selbst ist im Bild halbnackt -> NICHT gezeigt).
# Aufruf: python3 -I gen/prep_kleo.py [ausgabe ...]   (nur vorhandene Rohbilder werden verarbeitet)
import os, sys, json
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = os.path.join(ROOT, 'archiv'); ROH = os.path.join(A, 'roh')
ONLY = [a for a in sys.argv[1:] if not a.startswith('--')]
# Abzuege: (roh, ausgabe, Zuschnitt (l,o,r,u) in Rohpixeln oder None, Breite)
PRINTS = [('g-gerome.jpg', 'p-gerome.jpg', (0, 690, 455, 1321), 455),
          ('g-actium.jpg', 'p-actium.jpg', None, 1600),
          ('g-nilmosaik.jpg', 'p-nilmosaik.jpg', None, 1920),
          ('g-plan.jpg', 'p-alexandria-plan.jpg', None, 1710),
          ('g-waterhouse.jpg', 'p-waterhouse.jpg', (60, 60, 1860, 2200), 1100)]
# Freisteller: (roh, ausgabe, Modell, Zuschnitt, laengste Seite, Konturbreite)
JOBS = [('k-caesar.jpg', 'o-caesar.png', 'isnet-general-use', (0, 0, 1920, 2700), 1100, 14),   # ohne Sockelkante
        ('k-buste.jpg', 'o-buste.png', 'isnet-general-use', None, 1200, 14),
        ('k-antonius.jpg', 'o-antonius.png', 'isnet-general-use', None, 1100, 14),
        # o-muenze.png: Kreis-Freisteller (rembg nahm Hintergrund mit), gebaut 30.11. per Kreis aus der rembg-Maske (oben/unten/rechts)
        ('k-augustus.jpg', 'o-augustus.png', 'isnet-general-use', (0, 0, 1280, 1340), 1200, 12),   # nur bis ueber die Knie (Amor-Figur unten nicht im Bild)
        ('k-sack2.jpg', 'o-buendel.png', 'isnet-general-use', (0, 160, 960, 1280), 1100, 14),   # Hanfsack ohne die haltende Hand
        ('k-buecher.jpg', 'o-buecher.png', 'isnet-general-use', None, 1100, 14)]
def druck(src, dst, crop, w, rand=18):
    im = Image.open(os.path.join(ROH, src)).convert('RGB')
    if crop: im = im.crop(crop)
    w = min(w, im.width); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.05)
    a = np.asarray(im).astype(np.float32); a[..., 0] *= 1.02; a[..., 2] *= 0.97
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    big = Image.new('RGB', (im.width + 2 * rand, im.height + 2 * rand), (246, 243, 236)); big.paste(im, (rand, rand))
    big.save(os.path.join(A, dst), quality=92); print(dst, big.size)
def frei(src, dst, model, crop, lmax, rand, S={}):
    from rembg import new_session, remove
    from scipy import ndimage
    if model not in S: S[model] = new_session(model)
    im = Image.open(os.path.join(ROH, src)).convert('RGB')
    if crop: im = im.crop(crop)
    cut = remove(im, session=S[model], post_process_mask=True)
    m = (np.array(cut.split()[3]) > 140)
    lab, n = ndimage.label(m)
    if n > 1:
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)); m = lab == 1 + int(np.argmax(sz))
    m = ndimage.binary_fill_holes(m); mI = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
    bb = mI.getbbox(); mg = 12
    bb = (max(0, bb[0] - mg), max(0, bb[1] - mg), min(im.width, bb[2] + mg), min(im.height, bb[3] + mg)); im = im.crop(bb); mI = mI.crop(bb)
    k = min(1.0, lmax / max(im.size)); W, H = round(im.width * k), round(im.height * k)
    rgb = im.resize((W, H), Image.LANCZOS); mm = mI.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    pad = rand + 4; big = Image.new('L', (W + 2 * pad, H + 2 * pad), 0); big.paste(mm, (pad, pad))
    ring = big.point(lambda v: 255 if v > 100 else 0)
    for _ in range(rand // 2): ring = ring.filter(ImageFilter.MaxFilter(5))
    ring = ring.filter(ImageFilter.GaussianBlur(0.8))
    out = Image.new('RGBA', big.size, (0, 0, 0, 0)); out.paste(Image.new('RGBA', big.size, (253, 250, 243, 255)), (0, 0), ring)
    fg = Image.new('RGBA', big.size, (0, 0, 0, 0)); fg.paste(rgb.convert('RGBA'), (pad, pad)); fg.putalpha(big)
    out = Image.alpha_composite(out, fg); out.save(os.path.join(A, dst)); print(dst, out.size)
done = []
for src, dst, crop, w in PRINTS:
    if (not ONLY or dst in ONLY) and os.path.exists(os.path.join(ROH, src)): druck(src, dst, crop, w); done.append(dst)
for src, dst, model, crop, lmax, rand in JOBS:
    if (not ONLY or dst in ONLY) and os.path.exists(os.path.join(ROH, src)): frei(src, dst, model, crop, lmax, rand); done.append(dst)
# fertige Dateien sind keine Platzhalter mehr
pj = os.path.join(ROOT, 'data', 'platzhalter.json'); P = json.load(open(pj)); P = [f for f in P if f not in done]; json.dump(P, open(pj, 'w'), indent=1)
print('fertig:', done)
