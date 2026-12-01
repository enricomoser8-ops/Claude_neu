# Bilder fuer den Short 02.12.2026 "Die Flutwelle aus Sirup" (key sirup). KI-Bilder nur fuer Tank und Welle (gen/freistellen_sirup.py).
# Echte gemeinfreie Fotos der Sirupflut Boston 15.01.1919 (Rohdateien archiv/roh/):
#   loc-anrc-14968.jpg     Library of Congress, American National Red Cross Collection, "Boston, Mass. Boston molasses explosion"
#                          (https://www.loc.gov/item/2017679979/, "No known restrictions on publication", Master-TIFF 10026 x 7253)
#   bca-9800-018-054.jpg   City of Boston Archives 9800-018-054 "The Boston Elevated Railway after the Molasses Flood, January 1919",
#                          ueber archive.org historic-boston-early-photographs (Public Domain Mark)
#   enr-1919-974/975.jpg   Engineering News-Record Bd. 82 Nr. 20, 15.05.1919, S. 974-975, Burtis S. Brown "Details of the Failure of a
#                          90-Foot Molasses Tank" (Fig. 1-6), Scan Boston Public Library auf archive.org (engineeringnewsr1919brow);
#                          US-Veroeffentlichung von 1919 = gemeinfrei
# KEINE selbst gezeichneten Gegenstaende (enno 13.11./21.11.; die Vektorgrafiken vom 01.12. sind am selben Tag rausgeflogen).
# Papier-Sticker o-plan/o-rechnung/o-name: ausgeschnittene Stuecke der ENR-Seiten. Tank, Welle, Haus, Becken: gen/freistellen_sirup.py.
# Ausgang: archiv/p-*.jpg (Abzuege), archiv/o-plan|rechnung|name.png (Papier-Sticker), archiv/g-*.png (Graustufen-Collage),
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

# ===================== Papier-Sticker (ausgeschnittene Zeitschriften-Stuecke, KEINE eigenen Zeichnungen) =====================
def papier(name, src, crop, w, pts=None, seed=1, rand=10):
    """Stueck einer gescannten Seite mit leicht gerissenen Kanten + weisser Sticker-Kontur -> archiv/o-<name>.png;
    Punkte in Bruchteilen der GANZEN Seite"""
    im = Image.open(src).convert('RGB'); W0, H0 = im.size
    box = (int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)); im = im.crop(box)
    w = min(w, im.width); k = w / im.width; im = im.resize((w, round(im.height * k)), Image.LANCZOS)   # nie hochskalieren
    c = im.convert('RGBA'); c.putalpha(L.riss(c.width, c.height, 6, seed))
    stk, pad = L.sticker(c, rand); fn = 'o-%s.png' % name; stk.save(os.path.join(L.OUT, fn))
    P = {kk: [round((fx * W0 - box[0]) * k + pad, 1), round((fy * H0 - box[1]) * k + pad, 1)] for kk, (fx, fy) in (pts or {}).items()}
    P.setdefault('mitte', [stk.width / 2, stk.height / 2])
    L.META[fn] = {'size': list(stk.size), 'pts': P, 'alpha': list(stk.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())}

LOC = 'Library of Congress, Prints & Photographs Division, American National Red Cross Collection; "No known restrictions on publication" (gemeinfrei)'
BCA = 'City of Boston Archives 9800-018-054, ueber archive.org (historic-boston-early-photographs), Public Domain Mark'
ENR = 'Engineering News-Record Bd. 82 (15.05.1919) S. 974-975, B. S. Brown; Scan Boston Public Library / archive.org (engineeringnewsr1919brow); US-Veroeffentlichung 1919, gemeinfrei'
HABS = 'Library of Congress, Prints & Photographs Division, Historic American Buildings Survey; "No known restrictions on images made by the U.S. Government" (gemeinfrei)'
KI = 'KI-Bild (ElevenLabs, Modell gpt-image-2.5-sunburst, 01.12.2026, 190 Credits); kein historisches Foto'
CRED = {   # Rohdatei -> (kurz, lizenz, quelle, motiv)
    'loc-anrc-14968.jpg': ('Foto: Library of Congress', LOC, 'https://www.loc.gov/item/2017679979/', 'Boston nach der Sirupflut, Januar 1919: Commercial Street, Truemmer, Rotkreuz-Wagen, Hochbahn'),
    'bca-9800-018-054.jpg': ('Foto: City of Boston Archives', BCA, 'https://archive.org/details/historic-boston-early-photographs', 'Hochbahn (Boston Elevated Railway) nach der Sirupflut, Januar 1919, Tankbleche unter den Traegern'),
    'enr-1919-975.jpg': ('Foto: Engineering News-Record 1919', ENR, 'https://archive.org/details/engineeringnewsr1919brow/page/n1196', 'Fig. 3-6: abgescherte Hochbahn-Stuetze, Tankdach und Tankboden, Tankbleche um die Stuetzen'),
    'enr-1919-974.jpg': ('Zeichnung: Engineering News-Record 1919', ENR, 'https://archive.org/details/engineeringnewsr1919brow/page/n1195', 'Fig. 1 Lageplan, Fig. 2 Nietverbindungen des Tanks'),
    'habs-ma0258-079997.jpg': ('Foto: Library of Congress (HABS)', HABS, 'https://www.loc.gov/item/ma0258/', 'Historic American Buildings Survey MA-879: Mietshaus 1667 Cambridge Street, Cambridge MA, Rueckseite mit Laubengaengen'),
    'habs-hi0523-333615.jpg': ('Foto: Library of Congress (HABS)', HABS, 'https://www.loc.gov/item/hi0523/', 'Historic American Buildings Survey HI-340: Freibad der U.S. Naval Base Pearl Harbor, leeres Becken mit Leiter'),
    'habs-md0917-084422.jpg': ('Foto: Library of Congress (HABS)', HABS, 'https://www.loc.gov/item/md0917/', 'Historic American Buildings Survey MD-329-3: Schwimmhalle der U.S. Naval Academy (McDonough Hall, Annapolis), Becken mit Bahnen und Schwimmern'),
    'ki-elevenlabs-tank.png': ('KI-Bild (ElevenLabs)', KI, 'ElevenLabs Flow D4K0L0AvzFMKmJlVBKPI, Generation BxIp9EjFnc4yAVPxSvDz', 'Genieteter Stahltank im Stil von 1919 (Symbolbild, nicht der echte Tank)'),
    'ki-elevenlabs-welle.png': ('KI-Bild (ElevenLabs)', KI, 'ElevenLabs Flow D4K0L0AvzFMKmJlVBKPI, Generation 6SlwUhsDEVZcWPuK8gHR', 'Welle aus dunklem Sirup (Symbolbild)'),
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
    ab('becken', R('habs-md0917-084422.jpg'), (0.01, 0.53, 0.76, 0.955), 760, {'bahnen': (0.30, 0.78), 'mitte': (0.38, 0.75)}, warm=0.3); merk('p-becken.jpg', 'habs-md0917-084422.jpg')   # 3x gestaffelt in menge
    # ---------- Papier-Sticker aus ENR 1919 (Regeln-Szene): Lageplan Fig. 1, Rechnung S. 975, Verfasserzeile S. 974 ----------
    papier('plan', R('enr-1919-974.jpg'), (0.07, 0.594, 0.505, 0.902), 760, {'tank': (0.2825, 0.80)}, seed=12); merk('o-plan.png', 'enr-1919-974.jpg')
    papier('rechnung', R('enr-1919-975.jpg'), (0.045, 0.862, 0.495, 0.906), 820, {'rechnung': (0.355, 0.8735)}, seed=13); merk('o-rechnung.png', 'enr-1919-975.jpg')
    papier('name', R('enr-1919-974.jpg'), (0.155, 0.338, 0.42, 0.368), 640, {'name': (0.29, 0.3475)}, seed=14); merk('o-name.png', 'enr-1919-974.jpg')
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
    json.dump(C, open(cj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(len(L.META), 'Bilder:', ', '.join(sorted(L.META)))

if __name__ == '__main__':
    alles()
