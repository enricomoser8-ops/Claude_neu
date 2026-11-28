# Ausgeschnittene Objekte (Sticker-Stil, enno 28.11.): echte Archivfotos aus archiv/roh/ mit rembg freistellen,
# Halo entfernen (Alpha hart + 1 px Erosion), weisse Kontur (Dilatation) -> archiv/o-*.png (RGBA). Schatten/Animation macht AE.
# Aufruf: python3 -I gen/freistellen_hubble.py   (braucht: pip install rembg onnxruntime; Modelle laedt rembg selbst)
import os, sys, json
ONLY = [a for a in sys.argv[1:] if not a.startswith('--')]   # optional: nur diese Ausgaben neu
import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = os.path.join(ROOT, 'archiv')
# (Quelle in roh/, Ausgabe, Modell, Zuschnitt (l,o,r,u) in Quellpixeln oder None, Laengste Seite, Konturbreite px)
JOBS = [('nasa-sts061-73-040.jpg', 'o-hubble.png', 'isnet-general-use', None, 1000, 14),        # STS-61: Hubble vor dem Einfangen, vor schwarzem All
        ('nasa-S31-S-074.jpg', 'o-shuttle.png', 'isnet-general-use', (0, 0, 1256, 1700), 1000, 14),   # STS-31: Discovery mit Hubble an Bord beim Start
        ('nasa-8109563.jpg', 'o-spiegel.png', 'isnet-general-use', None, 1000, 14),          # Hubble-Hauptspiegel bei Perkin-Elmer (1981)
        ('nasa-STS061-S-002.jpg', 'o-crew.png', 'u2net_human_seg', (180, 180, 1605, 1220), 1000, 12),   # STS-61-Crew (7), ohne Flaggen
        ('nasa-STS061-94-059.jpg', 'o-astronaut.png', 'isnet-general-use', (0, 0, 1340, 1920), 900, 12),   # Thomas Akers beim COSTAR-Einbau (EVA, 8.12.1993)
        ('nasa-as17-148-22727.jpg', 'o-erde.png', 'isnet-general-use', None, 900, 12)]       # Erde (Apollo 17)
S = {}; CROPS = {}
for src, dst, model, crop, lmax, rand in JOBS:
    if ONLY and dst not in ONLY: continue
    if model not in S: S[model] = new_session(model)
    im = Image.open(os.path.join(A, 'roh', src)).convert('RGB')
    if crop: im = im.crop(crop)
    cut = remove(im, session=S[model], post_process_mask=True)
    a = np.array(cut.split()[3]).astype(np.float32)
    m = (a > 140).astype(np.uint8) * 255   # hart: kein halbtransparenter Hintergrund-Saum
    mI = Image.fromarray(m).filter(ImageFilter.MinFilter(3))   # 1 px Erosion gegen Halo
    # nur das groesste zusammenhaengende Stueck behalten (Kruemel weg)
    try:
        from scipy import ndimage
        lab, n = ndimage.label(np.array(mI) > 0)
        if n > 1:
            sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)); keep = 1 + int(np.argmax(sz))
            mI = Image.fromarray(((lab == keep) * 255).astype(np.uint8))
        mI = Image.fromarray((ndimage.binary_fill_holes(np.array(mI) > 0) * 255).astype(np.uint8))
    except ImportError: pass
    bb = mI.getbbox(); mg = 12   # 29.11.: auf das Objekt zuschneiden (+ Rand)
    bb = (max(0, bb[0] - mg), max(0, bb[1] - mg), min(im.width, bb[2] + mg), min(im.height, bb[3] + mg)); im = im.crop(bb); mI = mI.crop(bb)
    CROPS[dst] = bb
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
_cj = os.path.join(A, 'roh', 'crops_freisteller.json'); _c = json.load(open(_cj)) if os.path.exists(_cj) else {}; _c.update(CROPS); json.dump(_c, open(_cj, 'w'), indent=1)
if '--nur-bilder' in sys.argv: sys.exit(0)
# ---------- Bildpunkte (Pixel der o-*.png) + Bildnachweise eintragen ----------
import json
PTS = {'o-hubble.png': {'koerper': [283, 377], 'ende': [412, 589], 'fluegel_o': [120, 130], 'fluegel_u': [520, 900], 'mitte': [380, 500]},
       'o-shuttle.png': {'nase': [412, 330], 'orbiter': [395, 600], 'triebwerke': [400, 918], 'tank': [395, 120], 'mitte': [390, 520]},
       'o-spiegel.png': {'mitte': [520, 300], 'loch': [610, 210], 'rand_l': [40, 330], 'rand_r': [1010, 300], 'rand_v': [518, 405], 'rand_ell': [506, 318], 'personen': [600, 110], 'gesicht': [700, 90]},
       'o-crew.png': {'p1': [270, 160], 'p2': [544, 124], 'p3': [824, 140], 'p4': [160, 385], 'p5': [420, 400], 'p6': [710, 410], 'p7': [962, 384], 'abzeichen': [530, 560], 'mitte': [516, 360]},
       'o-astronaut.png': {'helm': [150, 190], 'hand': [70, 510], 'ruecken': [360, 300], 'mitte': [300, 480]},
       'o-erde.png': {'mitte': [460, 466], 'rand_o': [460, 40], 'afrika': [560, 380]}}
CRED = {'o-hubble.png': 'nasa-sts061-73-040.jpg', 'o-shuttle.png': 'nasa-S31-S-074.jpg', 'o-spiegel.png': 'nasa-8109563.jpg', 'o-crew.png': 'nasa-STS061-S-002.jpg',
        'o-astronaut.png': 'nasa-STS061-94-059.jpg', 'o-erde.png': 'nasa-as17-148-22727.jpg'}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
_sp = importlib.util.spec_from_file_location('bh', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilder_hubble.py')); _bh = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_bh)
bj = os.path.join(ROOT, 'data', 'bilder.json'); B = json.load(open(bj, encoding='utf-8'))
for f, p in PTS.items():
    im = Image.open(os.path.join(A, f)); B[f] = {'size': list(im.size), 'pts': p, 'alpha': list(im.split()[3].getbbox())}
json.dump(B, open(bj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
cj = os.path.join(A, 'credits.json'); C = json.load(open(cj, encoding='utf-8'))
for f, roh in CRED.items():
    k, lz, mo = _bh.CRED[roh]; C[f] = {'kurz': k, 'lizenz': lz, 'quelle': _bh.QUELLE(roh), 'motiv': mo + ' (freigestellt mit rembg, weisse Kontur)', 'geprueft': 'angesehen 28.11.2026'}
json.dump(C, open(cj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('bilder.json + credits.json: o-* eingetragen')
