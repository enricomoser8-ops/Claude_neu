# Bilder fuer den Short 03.12.2026 "Die Tulpe, so teuer wie ein Haus" (key tulpen). KEINE KI-Bilder, 0 Credits.
# Alle Rohbilder echt und gemeinfrei (archiv/roh/, angesehen 02.12.2026):
#   Rijksmuseum (CC0, Linked-Art-API, Bilder ueber iiif.micr.io): Marrel Tulpenbuch-Blatt RP-T-1967-86, Gosschalk Huis Bartolotti
#   RP-T-1942-164-5(R), Luyken "Timmerman" RP-P-1936-458, Ostade "Twee rokers en drinker in herberg" RP-P-OB-12.662, Avercamp
#   "Winterlandschap met schaatsers" SK-A-1718, "Flora's Mallewagen, 1637" RP-P-OB-77.710 + Tekstblad RP-P-OB-77.710A,
#   "Floraes Gecks-kap, 1637" RP-P-OB-81.404, "In 't Jaar 1637" RP-T-00-1720, Notarielle Akte Anna van der Does 1677 RP-D-2017-2291.
#   The Met (CC0, Open Access API): Jacob Marrel "Four Tulips" 337769 (Freisteller o-tulpe, gen/freistellen_tulpen.py).
#   archive.org hortusfloridusin00pass (Getty Research Institute): Crispijn de Passe d. J., Hortus Floridus 1614, gemeinfrei.
# Wikimedia Commons ist aus der Cloud gesperrt und wird nicht benutzt.
# KEINE selbst gezeichneten Gegenstaende (enno 13.11./21.11.). Gezeichnet werden nur Vox-Geraete (Kreis, Pfeil, Haken, Lupe) in AE.
# Ausgang: archiv/p-*.jpg (Abzuege), archiv/o-zettel|zwiebel.png (Papier-Sticker), archiv/g-*.png (Graustufen-Collage),
# archiv/b-schwarz|weiss.jpg, archiv/t-grunge-hell|dunkel.jpg, data/bilder.json, archiv/credits.json.
# Freisteller o-tulpe, o-tulpe2, o-haus macht gen/freistellen_tulpen.py DANACH.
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

# ===================== Papier-Sticker (ausgeschnittene Stuecke alter Drucke, KEINE eigenen Zeichnungen) =====================
def papier(name, src, crop, w, pts=None, seed=1, rand=10, rot=0):
    """Stueck einer gescannten Seite mit leicht gerissenen Kanten + weisser Sticker-Kontur -> archiv/o-<name>.png;
    Punkte in Bruchteilen der GANZEN Seite"""
    im = Image.open(src).convert('RGB'); W0, H0 = im.size
    box = (int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)); im = im.crop(box)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC); pts = None   # gedreht: nur Mitte
    w = min(w, im.width); k = w / im.width; im = im.resize((w, round(im.height * k)), Image.LANCZOS)   # nie hochskalieren
    c = im.convert('RGBA'); c.putalpha(L.riss(c.width, c.height, 6, seed))
    stk, pad = L.sticker(c, rand); fn = 'o-%s.png' % name; stk.save(os.path.join(L.OUT, fn))
    P = {kk: [round((fx * W0 - box[0]) * k + pad, 1), round((fy * H0 - box[1]) * k + pad, 1)] for kk, (fx, fy) in (pts or {}).items()}
    P.setdefault('mitte', [stk.width / 2, stk.height / 2])
    L.META[fn] = {'size': list(stk.size), 'pts': P, 'alpha': list(stk.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())}

RK = 'Rijksmuseum Amsterdam, Public Domain / CC0 (Linked Art API data.rijksmuseum.nl)'
MET = 'The Metropolitan Museum of Art, Open Access, CC0 (Public Domain)'
IA = 'Crispijn de Passe d. J., Hortus Floridus, Arnhem 1614; Scan Getty Research Institute ueber archive.org (hortusfloridusin00pass), gemeinfrei'
CRED = {   # Rohdatei -> (kurz, lizenz, quelle, motiv)
    'met-marrel-vier-tulpen.jpg': ('Bild: The Met', MET, 'https://www.metmuseum.org/art/collection/search/337769', 'Jacob Marrel, Vier Tulpen (Boter man, Joncker, Grote geplumaceerde, Voorwint), um 1635 bis 1645, Aquarell auf Pergament'),
    'rk-marrel-tulpenboek.jpg': ('Bild: Rijksmuseum', RK, 'https://id.rijksmuseum.nl/200142727', 'Jacob Marrel, Blatt aus einem Tulpenbuch, um 1640 (RP-T-1967-86)'),
    'rk-bartolotti.jpg': ('Bild: Rijksmuseum', RK, 'https://id.rijksmuseum.nl/200603871', 'Isaac Gosschalk, Huis Bartolotti an der Herengracht 170-172, Amsterdam, 1862 (RP-T-1942-164-5(R))'),
    'rk-luyken-timmerman.jpg': ('Bild: Rijksmuseum', RK, 'https://id.rijksmuseum.nl/200223584', 'Jan Luyken, Der Zimmermann (Het Menselyk Bedryf), Amsterdam 1694 (RP-P-1936-458)'),
    'rk-ostade-herberg.jpg': ('Bild: Rijksmuseum', RK, 'https://id.rijksmuseum.nl/200127809', 'Adriaen van Ostade, Zwei Raucher und ein Trinker im Wirtshaus, Haarlem 1647 (RP-P-OB-12.662)'),
    'rk-avercamp-winter.jpg': ('Bild: Rijksmuseum', RK, 'https://id.rijksmuseum.nl/200108163', 'Hendrick Avercamp, Winterlandschaft mit Eislaeufern, um 1608 (SK-A-1718)'),
    'rk-mallewagen.jpg': ('Bild: Rijksmuseum', RK, 'https://id.rijksmuseum.nl/200475627', "Flora's Mallewagen, 1637, Spottblatt auf den Tulpenhandel, zugeschrieben Crispijn van de Passe d. J. (RP-P-OB-77.710)"),
    'rk-mallewagen-tekst.jpg': ('Bild: Rijksmuseum', RK, 'https://id.rijksmuseum.nl/200499436', "Textblatt zu Flora's Mallewagen, 1637, anonym (RP-P-OB-77.710A)"),
    'rk-gecks-kap.jpg': ('Bild: Rijksmuseum', RK, 'https://id.rijksmuseum.nl/200499435', 'Floraes Gecks-kap, 1637, Spottblatt: Tulpenhaendler unter einer Narrenkappe, anonym (RP-P-OB-81.404)'),
    'rk-jaar1637.jpg': ('Bild: Rijksmuseum', RK, 'https://id.rijksmuseum.nl/200309132', "In 't Jaar 1637, Tulpenhaendler vor Haeusern, anonym, um 1789 bis 1810 (RP-T-00-1720)"),
    'rk-akte-anna.jpg': ('Bild: Rijksmuseum', RK, 'https://id.rijksmuseum.nl/200688986', 'Notarielle Akte zum Nachlass von Anna van der Does, Amsterdam, 16.12.1677 (RP-D-2017-2291)'),
    'ia-passe-hortus-n66.jpg': ('Bild: Hortus Floridus 1614', IA, 'https://archive.org/details/hortusfloridusin00pass/page/n66', 'Tulipa Bononiensis mit Zwiebel, Kupferstich'),
    'ia-passe-hortus-n68.jpg': ('Bild: Hortus Floridus 1614', IA, 'https://archive.org/details/hortusfloridusin00pass/page/n68', 'Tulpe, Kupferstich'),
}
USE = {}
def merk(out, roh): USE[out] = roh

def alles():
    # ---------- Abzuege (Punkte in Bruchteilen des GANZEN Rohbilds, nach Ansehen mit Raster notiert) ----------
    ab('tulpenbuch', R('rk-marrel-tulpenboek.jpg'), (0.13, 0.12, 0.87, 0.84), 1800, {'petter': (0.63, 0.31), 'weiss': (0.38, 0.31), 'rot': (0.235, 0.31), 'mitte': (0.50, 0.45)}, warm=0.5); merk('p-tulpenbuch.jpg', 'rk-marrel-tulpenboek.jpg')
    ab('timmerman', R('rk-luyken-timmerman.jpg'), (0.095, 0.165, 0.905, 0.745), 620, {'mann': (0.40, 0.45), 'mitte': (0.50, 0.46)}, warm=0.3); merk('p-timmerman.jpg', 'rk-luyken-timmerman.jpg')
    ab('herberg', R('rk-ostade-herberg.jpg'), (0.05, 0.04, 0.94, 0.94), 780, {'trinker': (0.44, 0.39), 'raucher': (0.27, 0.52), 'mitte': (0.5, 0.5)}, warm=0.35); merk('p-herberg.jpg', 'rk-ostade-herberg.jpg')
    ab('winter', R('rk-avercamp-winter.jpg'), (0.0, 0.0, 1.0, 1.0), 980, {'eis': (0.5, 0.72), 'mitte': (0.5, 0.5)}, warm=0.5); merk('p-winter.jpg', 'rk-avercamp-winter.jpg')
    ab('malle', R('rk-mallewagen.jpg'), (0.03, 0.02, 0.98, 0.615), 960, {'flora': (0.30, 0.23), 'wagen': (0.55, 0.45), 'segel': (0.58, 0.20), 'haarlem': (0.14, 0.57), 'mitte': (0.5, 0.32)}, warm=0.3); merk('p-malle.jpg', 'rk-mallewagen.jpg')
    ab('gecks', R('rk-gecks-kap.jpg'), (0.0, 0.0, 1.0, 0.86), 980, {'kappe': (0.43, 0.38), 'compagnie': (0.47, 0.51), 'mitte': (0.5, 0.45)}, warm=0.3); merk('p-gecks.jpg', 'rk-gecks-kap.jpg')
    ab('akte', R('rk-akte-anna.jpg'), (0.0, 0.02, 0.955, 0.84), 1300, {'anna': (0.53, 0.40), 'notar': (0.62, 0.22), 'mitte': (0.5, 0.42)}, warm=0.6); merk('p-akte.jpg', 'rk-akte-anna.jpg')
    ab('jaar', R('rk-jaar1637.jpg'), (0.03, 0.0, 1.0, 0.82), 820, {'haendler': (0.37, 0.50), 'mitte': (0.5, 0.45)}, warm=0.4); merk('p-jaar.jpg', 'rk-jaar1637.jpg')
    # ---------- Papier-Sticker: Kopf des Textblatts 1637 (Zettel) und die Zwiebel aus dem Hortus Floridus 1614 (gedreht, Hals nach oben) ----------
    papier('zettel', R('rk-mallewagen-tekst.jpg'), (0.075, 0.065, 0.39, 0.36), 820, {'titel': (0.22, 0.095)}, seed=12); merk('o-zettel.png', 'rk-mallewagen-tekst.jpg')
    papier('zwiebel', R('ia-passe-hortus-n66.jpg'), (0.738, 0.185, 0.905, 0.345), 560, seed=13, rot=-90); merk('o-zwiebel.png', 'ia-passe-hortus-n66.jpg')
    lg = Image.open(os.path.join(L.OUT, 'logo.png')); L.META['logo.png'] = {'size': list(lg.size), 'pts': {'mitte': [lg.width / 2, lg.height / 2]}}
    # ---------- Hintergrund (Chris Moran TikTok 13): Graustufen-Collage + Tint im Build, Schwarz/Weiss je 2 Szenen ----------
    G = lambda n, f, **k: (grau_schicht(n, R(f), **k), merk('g-%s.png' % n, f))
    G('gecks', 'rk-gecks-kap.jpg', crop=(0.0, 0.0, 1.0, 0.86), w=1200, seed=1)
    G('malle', 'rk-mallewagen.jpg', crop=(0.03, 0.02, 0.98, 0.615), w=1200, seed=2)
    G('tekst', 'rk-mallewagen-tekst.jpg', crop=(0.02, 0.04, 0.98, 0.79), w=1100, seed=3)
    G('herberg', 'rk-ostade-herberg.jpg', crop=(0.05, 0.04, 0.94, 0.94), w=1000, seed=4)
    G('winter', 'rk-avercamp-winter.jpg', w=1200, seed=5)
    G('jaar', 'rk-jaar1637.jpg', crop=(0.03, 0.0, 1.0, 0.82), w=1000, seed=6)
    G('hortus', 'ia-passe-hortus-n68.jpg', w=1100, seed=7)
    G('akte', 'rk-akte-anna.jpg', crop=(0.0, 0.02, 0.955, 0.84), w=900, seed=8)
    G('timmerman', 'rk-luyken-timmerman.jpg', crop=(0.05, 0.05, 0.95, 0.95), w=900, seed=9)
    G('tulpenbuch', 'rk-marrel-tulpenboek.jpg', crop=(0.13, 0.12, 0.87, 0.84), w=1100, seed=10)
    G('bartolotti', 'rk-bartolotti.jpg', crop=(0.05, 0.0, 0.85, 1.0), w=1100, seed=11)
    platten_und_grunge()
    json.dump(L.META, open(os.path.join(L.ROOT, 'data', 'bilder.json'), 'w'), indent=1)
    cj = os.path.join(L.OUT, 'credits.json'); alt = json.load(open(cj, encoding='utf-8'))
    C = {k: alt[k] for k in ('logo.png', 'logo-ecke.png') if k in alt}
    for out, roh in USE.items():
        k, lz, q, mo = CRED[roh]; C[out] = {'kurz': k, 'lizenz': lz, 'quelle': q, 'motiv': mo, 'roh': 'archiv/roh/' + roh, 'geprueft': 'angesehen 02.12.2026'}
    json.dump(C, open(cj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(len(L.META), 'Bilder:', ', '.join(sorted(L.META)))

if __name__ == '__main__':
    alles()
