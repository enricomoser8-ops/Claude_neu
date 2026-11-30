# Bilder fuer den Short 29.11.2026 "Das kurzsichtige Teleskop" (key hubble): NASA-Bilder (gemeinfrei, images.nasa.gov, NASA-Medienrichtlinie),
# Hubble-Aufnahmen von NASA/STScI (bzw. NASA/ESA, CC BY 4.0) und eigene Vektorgrafiken (Sehtafel, Haar). KEINE KI-Bilder.
# Rohdateien archiv/roh/nasa-*.jpg (NASA-ID im Namen). Ausgang: archiv/p-*.jpg (Abzuege), archiv/f-*.png (eigene Grafiken),
# archiv/g-*.png (Graustufen-Collage), archiv/b-schwarz|weiss.jpg, archiv/t-grunge-hell|dunkel.jpg, data/bilder.json, archiv/credits.json.
# Freisteller (o-*.png, rembg) macht gen/freistellen_hubble.py DANACH (es traegt sich in bilder.json + credits.json ein).
# Punkte (pts) stehen als Bruchteile des GANZEN Rohbilds (mit Raster notiert) und werden auf den Ausschnitt umgerechnet.
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bilder_lib as L
R = lambda f: os.path.join(L.ROH, f)

def ab(name, src, crop, w, pts=None, **kw):
    """Abzug mit Punkten in Bruchteilen des ganzen Rohbilds"""
    c = crop or (0, 0, 1, 1); P = {}
    for k, (fx, fy) in (pts or {}).items(): P[k] = ((fx - c[0]) / (c[2] - c[0]), (fy - c[1]) / (c[3] - c[1]))
    return L.abzug(name, src, crop=crop, w=w, pts=P, **kw)

def frei_scheibe(name, src, h, schwelle=24, pts=None, rand=10):
    """Mond/Erde vor schwarzem All: hellste zusammenhaengende Flaeche, Kreis drumherum (Erde ist nur teils beleuchtet)"""
    im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(np.float32); g = a.mean(axis=2)
    m = ndimage.binary_closing(g > schwelle, iterations=6); lab, n = ndimage.label(m)
    big = 1 + int(np.argmax(ndimage.sum(m, lab, range(1, n + 1)))); ys, xs = np.nonzero(lab == big)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2; r = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2 + 3
    mk = Image.new('L', im.size, 0); ImageDraw.Draw(mk).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    o = im.convert('RGBA'); o.putalpha(mk.filter(ImageFilter.GaussianBlur(1.5)))
    o = o.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r)))
    o = ImageEnhance.Brightness(o).enhance(1.08)
    s = h / o.height; o = o.resize((round(o.width * s), h), Image.LANCZOS)
    stk, pad = L.sticker(o, rand); stk.save(os.path.join(L.OUT, name + '.png'))
    P = {'mitte': [stk.width / 2, stk.height / 2]}
    for k, (fx, fy) in (pts or {}).items(): P[k] = [round(pad + fx * o.width, 1), round(pad + fy * o.height, 1)]
    L.META[name + '.png'] = {'size': list(stk.size), 'pts': P, 'r': round(o.width / 2, 1), 'alpha': list(stk.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())}

def frei_kreis(name, src, cx, cy, r, h, pts=None):
    """runder Freisteller (Missions-Abzeichen): Kreis in Bruchteilen (r relativ zur Breite)"""
    im = Image.open(src).convert('RGB'); W0, H0 = im.size; X, Y, RR = cx * W0, cy * H0, r * W0
    mk = Image.new('L', im.size, 0); ImageDraw.Draw(mk).ellipse([X - RR, Y - RR, X + RR, Y + RR], fill=255)
    o = im.convert('RGBA'); o.putalpha(mk.filter(ImageFilter.GaussianBlur(1.5))); o = o.crop((int(X - RR), int(Y - RR), int(X + RR), int(Y + RR)))
    s = h / o.height; o = o.resize((round(o.width * s), h), Image.LANCZOS)
    stk, pad = L.sticker(o, 12); stk.save(os.path.join(L.OUT, name + '.png'))
    P = {'mitte': [stk.width / 2, stk.height / 2]}
    for k, (fx, fy) in (pts or {}).items():   # Bruchteile des ganzen Rohbilds -> Freisteller-Pixel
        P[k] = [round(pad + (fx * W0 - (X - RR)) * s, 1), round(pad + (fy * H0 - (Y - RR)) * s, 1)]
    L.META[name + '.png'] = {'size': list(stk.size), 'pts': P, 'alpha': list(stk.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())}

def _ki_unbenutzt(name, w, pts, crop=None):
    """KI-Wunschbild nur benutzen, wenn enno es in archiv/roh/ abgelegt hat (Prompt in data/ki_wunsch.json)"""
    p = R(name + '.png')
    if not os.path.exists(p): p = R(name + '.jpg')
    if not os.path.exists(p): return False
    L.abzug(name, p, crop=crop, w=w, pts=pts, hell=1.03); return True

def grau_schicht(name, src, crop=None, w=1500, seed=1):
    """Collage-Ebene fuer den Tint-Hintergrund: Graustufen, Kontrast auf 1..99 % gestreckt, heller Papierrand mit Riss"""
    im = Image.open(src).convert('L')
    if crop: W0, H0 = im.size; im = im.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); lo, hi = np.percentile(a, 1), np.percentile(a, 99)
    a = np.clip((a - lo) / max(1, hi - lo), 0, 1) * 255
    t = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    pad = 14; big = Image.new('RGBA', (t.width + 2 * pad, t.height + 2 * pad), (225, 225, 225, 255)); big.paste(t, (pad, pad)); t = big
    t.putalpha(L.riss(t.width, t.height, 9, seed))
    fn = 'g-%s.png' % name; t.save(os.path.join(L.OUT, fn)); L.META[fn] = {'size': list(t.size)}

def platten_und_grunge(w=1300, h=2300):
    """Grundplatten b-schwarz.jpg (#111 mit feiner Papierfaser) / b-weiss.jpg (#F4F1EA mit Faser) und Grunge-Texturen aus dem
    echten Kreidetafel-Scan tex/lensfx216.jpg: t-grunge-hell.jpg (helle Kratzer auf Schwarz, Blend Screen) und t-grunge-dunkel.jpg (invertiert, Multiply)"""
    pap = Image.open(os.path.join(L.ROOT, 'tex', 'paper338.jpg')).convert('L').rotate(90, expand=True).resize((w, h), Image.LANCZOS)
    f = np.asarray(pap).astype(np.float32) / 255; f = f - ndimage.gaussian_filter(f, 40); f = f / max(1e-6, np.abs(f).max())
    for nm, base, amp in (('schwarz', (17, 17, 17), 7.0), ('weiss', (244, 241, 234), 6.0)):
        a = np.array(base, np.float32)[None, None, :] + amp * f[..., None]
        fn = 'b-%s.jpg' % nm; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(L.OUT, fn), quality=92); L.META[fn] = {'size': [w, h]}
    g = Image.open(os.path.join(L.ROOT, 'tex', 'lensfx216.jpg')).convert('L')   # hochkant-Streifen rechts (ohne den grossen Wischfleck links)
    sw = round(g.height * 1080 / 1920); x0 = g.width - sw - 40; g = g.crop((x0, 0, x0 + sw, g.height)).resize((1080, 1920), Image.LANCZOS)
    a = np.asarray(g).astype(np.float32); lo, hi = np.percentile(a, 35), np.percentile(a, 99.7)
    a = np.clip((a - lo) / max(1, hi - lo), 0, 1) ** 1.2 * 255   # Grund schwarz, Kratzer/Wischer hell
    for nm, arr in (('hell', a), ('dunkel', 255 - a)):
        fn = 't-grunge-%s.jpg' % nm; Image.fromarray(arr.astype(np.uint8)).convert('RGB').save(os.path.join(L.OUT, fn), quality=90); L.META[fn] = {'size': [1080, 1920]}

def frei_oval(name, src, box, h, pts=None):
    """ovaler Freisteller (Portrait im Oval der Glasplatte): box = Ellipsen-Rahmen in Bruchteilen des Rohbilds"""
    im = Image.open(src).convert('RGB'); W0, H0 = im.size
    x0, y0, x1, y1 = box[0] * W0, box[1] * H0, box[2] * W0, box[3] * H0
    mk = Image.new('L', im.size, 0); ImageDraw.Draw(mk).ellipse([x0, y0, x1, y1], fill=255)
    o = im.convert('RGBA'); o.putalpha(mk.filter(ImageFilter.GaussianBlur(2))); o = o.crop((int(x0), int(y0), int(x1), int(y1)))
    o = ImageEnhance.Contrast(o).enhance(1.05)
    s = h / o.height; o = o.resize((round(o.width * s), h), Image.LANCZOS)
    a = np.asarray(o).astype(np.float32); a[..., 0] *= 1.03; a[..., 2] *= 0.96; o = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    stk, pad = L.sticker(o, 12); stk.save(os.path.join(L.OUT, name + '.png'))
    P = {'mitte': [stk.width / 2, stk.height / 2]}
    for k, (fx, fy) in (pts or {}).items(): P[k] = [round(pad + (fx * W0 - x0) * s, 1), round(pad + (fy * H0 - y0) * s, 1)]
    L.META[name + '.png'] = {'size': list(stk.size), 'pts': P, 'alpha': list(stk.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())}

FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def sehtafel(name='f-sehtafel', h=900):
    """eigene Vektorgrafik: Sehtafel (Buchstaben werden zeilenweise kleiner, ab Zeile 4 unscharf = kurzsichtig), weisse Karte"""
    from PIL import ImageFont
    ss = 2; W, H = int(h * 0.62) * ss, h * ss; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=26 * ss, fill=(250, 248, 242, 255), outline=(40, 40, 40, 255), width=4 * ss)
    rows = ['E', 'F P', 'T O Z', 'L P E D', 'P E C F D', 'E D F C Z P', 'F E L O P Z D']
    y = 40 * ss; P = {}
    for i, r in enumerate(rows):
        sz = int((210 - i * 29) * ss * h / 900); f = ImageFont.truetype(FONT_B, sz)
        bb = d.textbbox((0, 0), r, font=f); tw = bb[2] - bb[0]
        if i < 3: d.text(((W - tw) / 2 - bb[0], y - bb[1]), r, font=f, fill=(22, 22, 22, 255))
        else:   # kurzsichtig: ab Zeile 4 verschwimmen die Buchstaben (eingebacken, kein Weichzeichner in AE)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).text(((W - tw) / 2 - bb[0], y - bb[1]), r, font=f, fill=(22, 22, 22, 255))
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur((i - 2) * 3.2 * ss)))
        P['zeile%d' % (i + 1)] = [round(W / 2 / ss, 1), round((y + (bb[3] - bb[1]) / 2) / ss, 1)]
        y += (bb[3] - bb[1]) + int((44 - i * 4) * ss * h / 900)
    im = im.resize((W // ss, H // ss), Image.LANCZOS)
    stk, pad = L.sticker(im, 10); stk.save(os.path.join(L.OUT, name + '.png'))
    P = {k: [v[0] + pad, v[1] + pad] for k, v in P.items()}; P['mitte'] = [stk.width / 2, stk.height / 2]
    L.META[name + '.png'] = {'size': list(stk.size), 'pts': P, 'alpha': list(stk.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())}

def haar(name='f-haar', w=1000, dicke=170):
    """eigene Vektorgrafik: menschliches Haar stark vergroessert (brauner Schlauch mit Schuppen, Glanzlicht), quer, leicht gebogen"""
    ss = 2; W, H = w * ss, int(dicke * 1.9) * ss; im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    t = dicke * ss; x = np.arange(W); yc = H / 2 + np.sin(x / W * np.pi * 1.2 - 0.3) * H * 0.12
    Y = np.arange(H)[:, None]; dist = (Y - yc[None, :]) / (t / 2)
    inside = np.abs(dist) <= 1.0
    shade = 1.0 - 0.55 * dist ** 2 + 0.35 * np.exp(-((dist + 0.45) / 0.18) ** 2)   # Rundung + Glanzlicht oben
    scale = 0.92 + 0.08 * (np.sin((x[None, :] + dist * 40 * ss) / (55 * ss) * 2 * np.pi) > 0.85)   # Schuppen-Kanten
    base = np.array([70, 44, 26], np.float32)
    fib = 0.9 + 0.1 * np.sin((Y + np.sin(x[None, :] / 90.0) * 6) / (2.2 * ss))   # Laengsfasern
    scale = 0.80 + 0.20 * (np.sin((x[None, :] + dist * 50 * ss) / (38 * ss) * 2 * np.pi) < 0.75)   # deutliche Schuppen-Kanten (Kutikula)
    rgb = np.clip(base[None, None, :] * (shade * scale * fib)[..., None] * 1.35, 0, 255)
    a = np.zeros((H, W), np.float32); a[inside] = 255
    edge = np.clip((x - 0) / (30 * ss), 0, 1) * np.clip((W - x) / (30 * ss), 0, 1)   # weiche Schnittenden
    a = a * edge[None, :]
    im = Image.fromarray(np.dstack([rgb, a]).astype(np.uint8), 'RGBA').resize((W // ss, H // ss), Image.LANCZOS)
    stk, pad = L.sticker(im, 10); stk.save(os.path.join(L.OUT, name + '.png'))
    xm = W / 2; ym = float(yc[int(xm)]) / ss
    P = {'mitte': [pad + xm / ss, pad + ym], 'oben': [pad + xm / ss, pad + ym - dicke / 2], 'unten': [pad + xm / ss, pad + ym + dicke / 2],
         'links': [pad + 120, pad + float(yc[240 * ss // 1]) / ss if 240 * ss < W else pad + ym]}
    L.META[name + '.png'] = {'size': list(stk.size), 'pts': {k: [round(v[0], 1), round(v[1], 1)] for k, v in P.items()}, 'dicke': dicke,
                             'alpha': list(stk.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())}

NASA = 'NASA, gemeinfrei (images.nasa.gov, NASA-Medienrichtlinie: nicht urheberrechtlich geschuetzt)'
CRED = {   # Rohdatei -> (kurz, lizenz, motiv)
    'nasa-sts061-73-040.jpg': ('Foto: NASA', NASA, 'STS-61 (4.12.1993): Hubble vor schwarzem All kurz vor dem Einfangen'),
    'nasa-S31-S-074.jpg': ('Foto: NASA', NASA, 'Start STS-31 Discovery mit Hubble an Bord, 24.4.1990'),
    'nasa-s31-s-064.jpg': ('Foto: NASA', NASA, 'Start STS-31 Discovery, Startrampe 39B, 24.4.1990'),
    'nasa-8109563.jpg': ('Foto: NASA', NASA, 'Hubble-Hauptspiegel bei Perkin-Elmer, Ingenieure pruefen (1981)'),
    'nasa-8108126.jpg': ('Foto: NASA', NASA, 'Hubble-Hauptspiegel wird poliert (1981)'),
    'nasa-7995584.jpg': ('Foto: NASA', NASA, 'Hubble-Hauptspiegel wird geschliffen (1979)'),
    'nasa-9408670.jpg': ('Foto: NASA/STScI', NASA, 'M100, Kern der Galaxie: WF/PC1 (vor der Reparatur) und WFPC2 (danach)'),
    'nasa-STS061-S-002.jpg': ('Foto: NASA', NASA, 'STS-61-Crew (7 Astronauten), offizielles Portraet 1.10.1993'),
    'nasa-STS061-94-059.jpg': ('Foto: NASA', NASA, 'Thomas Akers beim COSTAR-Einbau, Aussenbordeinsatz 8.12.1993'),
    'nasa-9400368.jpg': ('Foto: NASA', NASA, 'STS-61 Aussenbordeinsatz am Roboterarm (Dez. 1993)'),
    'nasa-as17-148-22727.jpg': ('Foto: NASA', NASA, 'Erde, Apollo 17 (7.12.1972)'),
    'nasa-s82e5147.jpg': ('Foto: NASA', NASA, 'Hubble in der Ladebucht (STS-82, 1997)'),
    'nasa-9400254.jpg': ('Foto: NASA', NASA, 'Hubble ueber der Erde mit Solarzellen (STS-61, Dez. 1993)'),
    'nasa-s31-76-034.jpg': ('Foto: NASA', NASA, 'Hubble am Roboterarm, Aussetzen STS-31 (April 1990)'),
    'nasa-sts061-99-002.jpg': ('Foto: NASA', NASA, 'Hubble mit neuen Solarzellen (STS-61, 9.12.1993)'),
    'nasa-PIA12110.jpg': ('Foto: NASA/STScI', 'NASA/STScI (Hubble Deep Field Team), gemeinfrei', 'Hubble Deep Field (1996)'),
    'nasa-9514774.jpg': ('Foto: NASA/STScI', 'NASA, J. Hester und P. Scowen (Arizona State Univ.), gemeinfrei', 'Saeulen der Schoepfung, Adlernebel M16 (1995)'),
    'nasa-GSFC_20171208_Archive_e002074.jpg': ('Foto: NASA/ESA/STScI', 'NASA, ESA, M. Livio und Hubble 20th Anniversary Team (STScI); NASA-Anteil gemeinfrei, ESA CC BY 4.0', 'Mystic Mountain im Carinanebel (2010)'),
}
QUELLE = lambda f: 'https://images.nasa.gov/details/' + f[5:].rsplit('.', 1)[0]
USE = {}
def merk(out, roh): USE[out] = roh

def alles():
    W = 0.6
    # ---------- Abzuege (Punkte in Bruchteilen des GANZEN Rohbilds, nach Ansehen mit Raster notiert) ----------
    ab('m100-alt', R('nasa-9408670.jpg'), (0.02, 0.325, 0.487, 0.94), 640, {'kern': (0.245, 0.615), 'arm': (0.13, 0.80), 'oben': (0.30, 0.42)}); merk('p-m100-alt.jpg', 'nasa-9408670.jpg')
    ab('m100-neu', R('nasa-9408670.jpg'), (0.514, 0.325, 0.98, 0.94), 640, {'kern': (0.745, 0.615), 'arm': (0.62, 0.80), 'oben': (0.80, 0.42)}); merk('p-m100-neu.jpg', 'nasa-9408670.jpg')
    ab('deepfield', R('nasa-PIA12110.jpg'), (0.0, 0.0, 1.0, 1.0), 560, {'galaxie': (0.62, 0.60), 'mitte': (0.5, 0.5)}); merk('p-deepfield.jpg', 'nasa-PIA12110.jpg')
    ab('saeulen', R('nasa-9514774.jpg'), (0.07, 0.06, 0.93, 0.74), 520, {'saeule': (0.40, 0.55), 'mitte': (0.5, 0.45)}); merk('p-saeulen.jpg', 'nasa-9514774.jpg')
    ab('carina', R('nasa-GSFC_20171208_Archive_e002074.jpg'), (0.0, 0.0, 1.0, 1.0), 560, {'gipfel': (0.55, 0.30), 'mitte': (0.5, 0.5)}); merk('p-carina.jpg', 'nasa-GSFC_20171208_Archive_e002074.jpg')
    ab('bucht', R('nasa-s82e5147.jpg'), (0.0, 0.0, 1.0, 1.0), 760, {'hubble': (0.60, 0.40), 'mitte': (0.5, 0.5)}, warm=W); merk('p-bucht.jpg', 'nasa-s82e5147.jpg')
    # ---------- eigene Grafiken ----------
    sehtafel(); haar()
    lg = Image.open(os.path.join(L.OUT, 'logo.png')); L.META['logo.png'] = {'size': list(lg.size), 'pts': {'mitte': [lg.width / 2, lg.height / 2]}}
    # ---------- Hintergrund (Chris Moran TikTok 13): Graustufen-Collage + Tint im Build, Schwarz/Weiss je 2 Szenen ----------
    G = lambda n, f, **k: (grau_schicht(n, R(f), **k), merk('g-%s.png' % n, f))
    G('hubble', 'nasa-sts061-73-040.jpg', crop=(0.2, 0.1, 0.85, 0.95), w=1100, seed=1)
    G('start', 'nasa-s31-s-064.jpg', seed=2)
    G('shuttle', 'nasa-S31-S-074.jpg', w=1100, seed=3)
    G('spiegel', 'nasa-8109563.jpg', seed=4)
    G('polieren', 'nasa-8108126.jpg', seed=5)
    G('schleifen', 'nasa-7995584.jpg', seed=6)
    G('m100', 'nasa-9408670.jpg', crop=(0.0, 0.3, 1.0, 0.95), seed=7)
    G('crew', 'nasa-STS061-S-002.jpg', seed=8)
    G('eva', 'nasa-9400368.jpg', w=1000, seed=9)
    G('bucht', 'nasa-s82e5147.jpg', seed=10)
    G('arme', 'nasa-9400254.jpg', w=1000, seed=11)
    G('roboter', 'nasa-s31-76-034.jpg', seed=12)
    G('solar', 'nasa-sts061-99-002.jpg', seed=13)
    G('deep', 'nasa-PIA12110.jpg', seed=14)
    G('saeulen', 'nasa-9514774.jpg', crop=(0.07, 0.06, 0.93, 0.74), w=1100, seed=15)   # ohne Bildunterschrift
    G('carina', 'nasa-GSFC_20171208_Archive_e002074.jpg', seed=16)
    G('erde', 'nasa-as17-148-22727.jpg', w=1100, seed=17)
    G('costar', 'nasa-STS061-94-059.jpg', seed=18)
    platten_und_grunge()
    json.dump(L.META, open(os.path.join(L.ROOT, 'data', 'bilder.json'), 'w'), indent=1)
    cj = os.path.join(L.OUT, 'credits.json'); alt = json.load(open(cj, encoding='utf-8'))
    C = {k: alt[k] for k in ('logo.png', 'logo-ecke.png') if k in alt}
    for out, roh in USE.items():
        k, lz, mo = CRED[roh]; C[out] = {'kurz': k, 'lizenz': lz, 'quelle': QUELLE(roh), 'motiv': mo, 'geprueft': 'angesehen 28.11.2026'}
    for f, mo in (('f-sehtafel.png', 'Sehtafel (eigene Vektorgrafik)'), ('f-haar.png', 'Menschliches Haar, stark vergroessert (eigene Vektorgrafik)')):
        C[f] = {'kurz': '', 'lizenz': 'eigene Grafik', 'quelle': 'gen/bilder_hubble.py', 'motiv': mo, 'geprueft': 'angesehen 28.11.2026'}
    json.dump(C, open(cj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(len(L.META), 'Bilder:', ', '.join(sorted(L.META)))

if __name__ == '__main__':
    alles()
