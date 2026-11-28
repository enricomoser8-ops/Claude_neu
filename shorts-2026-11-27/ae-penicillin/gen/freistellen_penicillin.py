# Ausgeschnittene Objekte (Sticker-Stil, enno 28.11.): echte Archivfotos aus archiv/roh/ mit rembg freistellen,
# Halo entfernen (Alpha hart + 1 px Erosion), weisse Kontur (Dilatation) -> archiv/o-*.png (RGBA). Schatten/Animation macht AE.
# Aufruf: python3 -I gen/freistellen_penicillin.py   (braucht: pip install rembg onnxruntime; Modelle laedt rembg selbst)
import os, sys
ONLY = sys.argv[1:]   # optional: nur diese Ausgaben neu
import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = os.path.join(ROOT, 'archiv')
# (Quelle in roh/, Ausgabe, Modell, Zuschnitt (l,o,r,u) in Quellpixeln oder None, Laengste Seite, Konturbreite px)
JOBS = [('wel-L0000655.jpg', 'o-fleming.png', 'isnet-general-use', None, 900, 14),
        ('loc-schale-ring.jpg', 'o-schale.png', 'isnet-general-use', None, 800, 12),
        ('loc-stern.jpg', 'o-pilz.png', 'isnet-general-use', None, 760, 12),
        ('wel-L0012312.jpg', 'o-oxford.png', 'u2net_human_seg', None, 1000, 14),
        ('ki-flaeschchen.png', 'o-flaeschchen.png', 'isnet-general-use', (1020, 120, 1700, 1380), 700, 10)]   # KI-Bild (ElevenLabs, seedream-5.5), kein echtes Foto vorhanden
S = {}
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
# ---------- Bildpunkte (Pixel der o-*.png) + Bildnachweise eintragen ----------
import json
PTS = {'o-fleming.png': {'gesicht': [250, 225], 'auge': [250, 210], 'schale': [225, 640], 'mitte': [360, 470]},
       'o-schale.png': {'schimmel': [432, 272], 'zone': [320, 272], 'bakterien': [184, 275], 'rand': [107, 280], 'mitte': [416, 285]},
       'o-pilz.png': {'mitte': [400, 270], 'zacke': [560, 220]},
       'o-oxford.png': {'florey': [253, 188], 'chain': [588, 218], 'mitte': [470, 560]},
       'o-flaeschchen.png': {'mitte': [203, 364], 'kappe': [203, 95], 'pulver': [203, 500]}}
CRED = {'o-fleming.png': 'p-fleming.jpg', 'o-schale.png': 'p-schale.jpg', 'o-pilz.png': 'p-stern.jpg', 'o-oxford.png': 'p-oxford.jpg'}
bj = os.path.join(ROOT, 'data', 'bilder.json'); B = json.load(open(bj, encoding='utf-8'))
for f, p in PTS.items():
    im = Image.open(os.path.join(A, f)); B[f] = {'size': list(im.size), 'pts': p, 'alpha': list(im.split()[3].getbbox())}
json.dump(B, open(bj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
cj = os.path.join(A, 'credits.json'); C = json.load(open(cj, encoding='utf-8'))
for f, src in CRED.items():
    C[f] = dict(C[src]); C[f]['motiv'] = C[src]['motiv'] + ' (freigestellt mit rembg, weisse Kontur)'
C['o-flaeschchen.png'] = {'kurz': 'KI-Bild (ElevenLabs)', 'lizenz': 'KI-Bild (ElevenLabs, Modell bytedance-seedream-5.5, 28.11.2026, 98 Credits), freigestellt mit rembg; kein echtes Foto eines Penicillin-Flaeschchens frei verfuegbar',
                          'quelle': 'ElevenLabs Creative (Flow YHwSwudrwfnnMUbiEmeT)', 'motiv': 'Penicillin-Flaeschchen (Pulver, Gummistopfen), symbolisch', 'geprueft': 'angesehen 28.11.2026'}
json.dump(C, open(cj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('bilder.json + credits.json: o-* eingetragen')
