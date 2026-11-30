# Bildpunkte fuer Folge 43 Probe -> data/bilder.json ({file: {size, pts}}), Punkte in Bildpixeln.
# Quellen: data/pts_grafiken.json (eigene Grafiken), data/karte_orte.json (Karte), hier REL = Anteile (0..1) der Bildgroesse
# (Radien als Anteil von Breite/Hoehe), damit Platzhalter und echte Bilder dieselben Angaben nutzen.
# --platzhalter: fehlende Archivbilder als graue Platzhalter anlegen (NUR fuer den Trockenlauf; Liste data/platzhalter.json,
#                gen_kleo.py bricht ohne --cloud ab, solange ein Platzhalter existiert).
import json, os, sys
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
A = os.path.join(R, 'archiv')
REL = {
    'p-nilmosaik.jpg': {'boot': (0.165, 0.775), 'boot_r': (0.10, 0.06), 'boot_pfeil': (0.27, 0.73), 'palast': (0.80, 0.60)},   # Boot links unten, Palast/Tempel rechts (angesehen 30.11.)
    'o-buendel.png': {'mitte': (0.50, 0.50), 'schnur1': (0.48, 0.28), 'schnur2': (0.55, 0.60), 'frage': (1.25, 0.35)},   # Hanfsack
    'p-alexandria-plan.jpg': {'hafen': (0.45, 0.23), 'palast': (0.68, 0.31), 'wache1': (0.655, 0.338), 'wache2': (0.712, 0.338), 'fokus_r': (0.08, 0.09)},   # Grand Port (Wasser) -> Palais du Lochias, Wachen links/rechts vom Palasteingang (RC 30.11.: Weg war zu kurz)
    'o-caesar.png': {'mitte': (0.50, 0.45), 'haken': (1.08, 0.30)},
    'o-muenze.png': {'mitte': (0.50, 0.50), 'zahl': (1.02, 0.15), 'frage': (1.25, 0.45)},
    'o-buste.png': {'mitte': (0.50, 0.50), 'kopf': (0.50, 0.35), 'kopf_r': (0.36, 0.30)},
    'p-gerome.jpg': {'teppich': (0.62, 0.807), 'teppich_r': (0.29, 0.13), 'jahr': (0.80, 0.08)},   # Ausschnitt Caesar + Teppich (angesehen 30.11.)
    'p-waterhouse.jpg': {'jahr': (0.84, 0.95), 'paar': (0.47, 0.30), 'paar_r': (0.13, 0.09), 'lupe_b': (0.50, 0.645)},   # Gesicht / Goldguertel
    'p-actium.jpg': {'schiff': (0.52, 0.58), 'schiff_r': (0.17, 0.12), 'jahr': (0.90, 0.92)},   # Galeere Mitte (angesehen 30.11.)
    'o-augustus.png': {'mitte': (0.50, 0.50)},
    'o-antonius.png': {'mitte': (0.50, 0.50), 'haken': (1.02, 0.22)},
    'o-kobra.png': {'mitte': (0.50, 0.50)},
    'o-buecher.png': {'haken1': (1.06, 0.18), 'haken2': (1.06, 0.45), 'null': (1.22, 0.80)},
    'logo.png': {'mitte': (0.50, 0.50)},
}
# Radien (Endung _r) sind Anteile: x von der Breite, y von der Hoehe
ABS_EXTRA = {
    'f-zeitstrahl.png': {'pfeil_a': [1660, 300], 'pfeil_b': [520, 300]},
    'o-caesar.png': {},
    'p-plutarch.jpg': {'tipp': [-10, 62], 'bettsack': [79, 814], 'bettsack_ende': [492, 814], 'zeile_h': [0, 54]},   # Loeb 1919 S. 559, pdftotext -bbox, 300 dpi
}
PLATZ = {   # Platzhalter-Groessen (Breite, Hoehe, Freisteller?)
    'p-nilmosaik.jpg': (2400, 1400, False), 'o-buendel.png': (1200, 900, True), 'p-alexandria-plan.jpg': (2600, 1700, False),
    'o-caesar.png': (900, 1200, True), 'o-muenze.png': (1000, 1000, True), 'o-buste.png': (900, 1250, True),
    'p-gerome.jpg': (2400, 1500, False), 'p-plutarch.jpg': (1500, 2300, False), 'p-waterhouse.jpg': (1100, 1500, False),
    'p-actium.jpg': (2800, 1500, False), 'o-augustus.png': (600, 1400, True), 'o-antonius.png': (800, 1100, True),
    'o-buecher.png': (1100, 900, True),
    'f-logo-spotify.png': (512, 512, True), 'f-logo-youtube.png': (512, 360, True), 'f-logo-tiktok.png': (512, 512, True),
    'f-logo-instagram.png': (512, 512, True), 'f-logo-facebook.png': (512, 512, True), 'f-logo-snapchat.png': (512, 512, True),
    'f-logos-social.png': (520, 1900, True),
}
def kontur(im, px=10):   # weisse Papierkontur um ein freigestelltes Bild (Sticker)
    from PIL import ImageFilter
    a = im.split()[-1].point(lambda v: 255 if v > 140 else 0).filter(ImageFilter.MaxFilter(2 * px + 1))
    bg = Image.new('RGBA', im.size, (253, 250, 243, 0)); bg.putalpha(a); bg.alpha_composite(im); return bg
def komposit(platzliste):
    # 1) grosses rundes Logo aus dem eckigen (Bildteil ohne Schrift) mit weissem Ring
    lg = Image.open(os.path.join(A, 'logo.png')).convert('RGBA'); cx, cy, r = 627, 640, 400
    cr = lg.crop((cx - r, cy - r, cx + r, cy + r)); m = Image.new('L', cr.size, 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    out = Image.new('RGBA', cr.size, (0, 0, 0, 0)); out.paste(cr, (0, 0), m)
    ImageDraw.Draw(out).ellipse([8, 8, 2 * r - 9, 2 * r - 9], outline=(253, 250, 243, 255), width=22); out.save(os.path.join(A, 'logo-rund.png'))
    neu = []
    # 2) Logo-Leisten (je eine Grafik: hoechstens 3 Bilder je Szene)
    def leiste(name, files, cell):
        ims = [Image.open(os.path.join(A, f)).convert('RGBA') for f in files]
        ims = [kontur(i.resize((cell, round(cell * i.size[1] / i.size[0])), Image.LANCZOS), 9) for i in ims]
        H = sum(i.size[1] for i in ims) + 50 * (len(ims) - 1) + 20; W = cell + 20
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); y = 10; pos = []
        for i in ims: L.alpha_composite(i, (10, y)); pos.append([W / 2, y + i.size[1] / 2]); y += i.size[1] + 50
        L.save(os.path.join(A, name)); return pos
    POS = {}
    if all(os.path.exists(os.path.join(A, f)) for f in ('f-logo-spotify.png', 'f-logo-youtube.png')):
        POS['f-logos-sy.png'] = leiste('f-logos-sy.png', ['f-logo-spotify.png', 'f-logo-youtube.png'], 300)
        if {'f-logo-spotify.png', 'f-logo-youtube.png'} & set(platzliste): neu.append('f-logos-sy.png')
    soc = ['f-logo-tiktok.png', 'f-logo-instagram.png', 'f-logo-facebook.png', 'f-logo-snapchat.png']
    if all(os.path.exists(os.path.join(A, f)) for f in soc):
        POS['f-logos-social.png'] = leiste('f-logos-social.png', soc, 220)
        if set(soc) & set(platzliste): neu.append('f-logos-social.png')
    # 3) Handy mit Kleopatra-Bueste auf dem Bildschirm (ein Bild statt zwei)
    if os.path.exists(os.path.join(A, 'o-buste.png')):
        h = Image.open(os.path.join(A, 'f-handy.png')).convert('RGBA'); b = Image.open(os.path.join(A, 'o-buste.png')).convert('RGBA')
        bw = 400; b = b.resize((bw, round(bw * b.size[1] / b.size[0])), Image.LANCZOS)
        if b.size[1] > 820: b = b.resize((round(b.size[0] * 820 / b.size[1]), 820), Image.LANCZOS)
        h.alpha_composite(b, (round(h.size[0] / 2 - b.size[0] / 2), round(h.size[1] * 0.50 - b.size[1] / 2)))
        h.save(os.path.join(A, 'f-handy-kleo.png'))
        if 'o-buste.png' in platzliste: neu.append('f-handy-kleo.png')
    # 4) grauer Umriss Kopf + Schultern (Apollodoros: kein Bild erhalten)
    W, H = 520, 640; s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(s); col = (128, 124, 118, 255)
    d.ellipse([W * 0.30, H * 0.06, W * 0.70, H * 0.46], fill=col); d.rectangle([W * 0.42, H * 0.40, W * 0.58, H * 0.56], fill=col)
    d.pieslice([W * 0.04, H * 0.50, W * 0.96, H * 1.40], 180, 360, fill=col); d.rectangle([W * 0.04, H * 0.95, W * 0.96, H], fill=col)
    kontur(s, 10).save(os.path.join(A, 'f-silhouette.png'))
    return POS, neu
def main():
    platz = '--platzhalter' in sys.argv
    made = []
    if platz:
        for f, (w, h, frei) in PLATZ.items():
            p = os.path.join(A, f)
            if os.path.exists(p): continue
            im = Image.new('RGBA' if frei else 'RGB', (w, h), (0, 0, 0, 0) if frei else (150, 145, 135))
            d = ImageDraw.Draw(im)
            if frei: d.ellipse([w * 0.06, h * 0.06, w * 0.94, h * 0.94], fill=(150, 145, 135, 255), outline=(253, 250, 243, 255), width=14)
            d.line([0, 0, w, h], fill=(90, 85, 80), width=8); d.line([w, 0, 0, h], fill=(90, 85, 80), width=8)
            im.save(p); made.append(f)
    old = json.load(open(os.path.join(R, 'data', 'platzhalter.json'))) if os.path.exists(os.path.join(R, 'data', 'platzhalter.json')) else []
    alle = sorted(set(old + made) & set(f for f in os.listdir(A)))
    POS, neu = komposit(alle)
    alle = sorted(set(alle) | set(neu))
    json.dump(alle, open(os.path.join(R, 'data', 'platzhalter.json'), 'w'), indent=1)
    B = {}
    G = json.load(open(os.path.join(R, 'data', 'pts_grafiken.json')))
    for f, v in G.items(): B[f] = {'size': v['size'], 'pts': dict(v['pts'])}
    K = json.load(open(os.path.join(R, 'data', 'karte_orte.json')))
    for f in sorted(os.listdir(A)):
        if not f.lower().endswith(('.png', '.jpg', '.jpeg')): continue
        w, h = Image.open(os.path.join(A, f)).size
        e = B.setdefault(f, {'size': [w, h], 'pts': {}}); e['size'] = [w, h]
        for n, (fx, fy) in REL.get(f, {}).items():
            e['pts'][n] = [round(fx * w, 1), round(fy * h, 1)]
        e['pts'].update(ABS_EXTRA.get(f, {}))
        if f in ('k-karte-mittelmeer.png', 'k-reich-purpur.png'): e['pts'].update(K)
        if f in POS:
            e['pts'].update({('logo%d' % (i + 1)): p for i, p in enumerate(POS[f])})
        if f == 'f-handy-kleo.png': e['pts'].update(G['f-handy.png']['pts'])
        if f == 'f-silhouette.png': e['pts'].update({'mitte': [w / 2, h / 2]})
        if f == 'logo-rund.png': e['pts'].update({'mitte': [w / 2, h / 2], 'pfeil': [w * 0.92, h * 0.85]})
        if f == 'f-karte-klein.png':
            kk = json.load(open(os.path.join(R, 'data', 'karte_klein.json'))); e['pts'].update(kk)
    json.dump(B, open(os.path.join(R, 'data', 'bilder.json'), 'w'), indent=1, ensure_ascii=False)
    print('bilder.json:', len(B), 'Dateien; Platzhalter:', alle)
main()
