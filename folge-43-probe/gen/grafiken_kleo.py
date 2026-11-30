# Eigene Grafiken fuer die Probe Folge 43 (keine gezeichneten Figuren, nur Papier, Linien, Zahlen, Formen) -> archiv/f-*.png (RGBA)
# f-zeitstrahl: Papierstreifen mit Zeitachse 600 v. Chr. .. 2026 (Punkte fuer 48 v. Chr., Christi Geburt, heute)
# f-rahmen: leerer Papier-Bilderrahmen (Personen ohne echtes Bild), f-blase: Kommentar-Blase aus Papier,
# f-handy: Handy-Umriss (Bildschirm creme), f-zettel: liniertes Notizzettelchen
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = os.path.join(R, 'archiv')
PAP = (243, 236, 221); INK = (42, 40, 38)
MONO = '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf'; SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
rng = np.random.default_rng(43)
def riss(w, h, amp=7, seed=0):   # gerissener Rand als Polygon
    r = np.random.default_rng(seed); P = []
    for x in np.linspace(0, w, 60): P.append((x, r.uniform(0, amp)))
    for y in np.linspace(0, h, 18): P.append((w - r.uniform(0, amp), y))
    for x in np.linspace(w, 0, 60): P.append((x, h - r.uniform(0, amp)))
    for y in np.linspace(h, 0, 18): P.append((r.uniform(0, amp), y))
    return P
def faser(im, k=10):
    a = np.asarray(im).astype(np.float32); n = rng.normal(0, k, a.shape[:2])[..., None]
    a[..., :3] = np.clip(a[..., :3] + n, 0, 255); return Image.fromarray(a.astype(np.uint8), 'RGBA')
PTS = {}
# ---------- Zeitstrahl ----------
W, H = 1800, 330; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.polygon(riss(W, H, 9, 1), fill=PAP + (255,)); im = faser(im, 7); d = ImageDraw.Draw(im)
Y0, Y1 = -600, 2026; x0, x1 = 110, W - 110
def X(y): return x0 + (y - Y0) / (Y1 - Y0) * (x1 - x0)
yl = 175; d.line([(x0 - 40, yl), (x1 + 40, yl)], fill=INK, width=6)
f1 = ImageFont.truetype(MONO, 34)
for y in (-500, 0, 500, 1000, 1500, 2000):
    d.line([(X(y), yl - 22), (X(y), yl + 22)], fill=INK, width=5)
for y in range(-600, 2001, 100):
    d.line([(X(y), yl - 9), (X(y), yl + 9)], fill=INK, width=3)
for y, s in ((-500, '500 v. Chr.'), (0, 'Christi Geburt'), (500, '500'), (1000, '1000'), (1500, '1500')):
    tw = d.textlength(s, font=f1); d.text((X(y) - tw / 2, yl + 40), s, font=f1, fill=INK)
tw = d.textlength('heute', font=f1); d.text((X(2026) - tw / 2, yl + 40), 'heute', font=f1, fill=INK)
d.polygon([(x1 + 40, yl - 14), (x1 + 70, yl), (x1 + 40, yl + 14)], fill=INK)
im.save(os.path.join(A, 'f-zeitstrahl.png'))
PTS['f-zeitstrahl.png'] = {'size': [W, H], 'pts': {'v48': [round(X(-48), 1), yl], 'null': [round(X(0), 1), yl], 'heute': [round(X(2026), 1), yl], 'oben48': [round(X(-48), 1), yl - 95], 'mitte': [W / 2, yl]}}
# ---------- leerer Bilderrahmen ----------
W, H = 620, 760; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W - 1, H - 1], fill=(108, 84, 56, 255)); d.rectangle([22, 22, W - 23, H - 23], fill=(150, 118, 78, 255))
d.rectangle([44, 44, W - 45, H - 45], fill=(84, 64, 42, 255)); d.rectangle([58, 58, W - 59, H - 59], fill=(236, 228, 210, 255))
for k in range(5): d.rectangle([58 + k, 58 + k, W - 59 - k, H - 59 - k], outline=(200, 190, 170, 255))
im = faser(im, 9); im.save(os.path.join(A, 'f-rahmen.png'))
PTS['f-rahmen.png'] = {'size': [W, H], 'pts': {'mitte': [W / 2, H / 2], 'unten': [W / 2, H - 20], 'oben': [W / 2, 40], 'kopf': [W / 2, H * 0.40]}}
# ---------- Kommentar-Blase ----------
W, H = 900, 560; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle([10, 10, W - 10, H - 150], radius=70, fill=PAP + (255,), outline=INK, width=8)
d.polygon([(190, H - 160), (150, H - 20), (330, H - 160)], fill=PAP + (255,)); d.line([(190, H - 156), (150, H - 20), (330, H - 156)], fill=INK, width=8, joint='curve')
im = faser(im, 6); im.save(os.path.join(A, 'f-blase.png'))
PTS['f-blase.png'] = {'size': [W, H], 'pts': {'mitte': [W / 2, (H - 150) / 2], 'p1': [W / 2 - 150, (H - 150) / 2], 'p2': [W / 2, (H - 150) / 2], 'p3': [W / 2 + 150, (H - 150) / 2], 'oben_r': [W - 90, 60]}}
# ---------- Handy ----------
W, H = 560, 1060; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle([0, 0, W - 1, H - 1], radius=80, fill=(28, 27, 26, 255)); d.rounded_rectangle([26, 26, W - 27, H - 27], radius=58, fill=(240, 233, 218, 255))
d.rounded_rectangle([W / 2 - 70, 44, W / 2 + 70, 74], radius=15, fill=(28, 27, 26, 255))
im.save(os.path.join(A, 'f-handy.png'))
PTS['f-handy.png'] = {'size': [W, H], 'pts': {'mitte': [W / 2, H / 2], 'bild': [W / 2, H * 0.46], 'unten': [W / 2, H - 120], 'rand_r': [W - 10, H * 0.3], 'rand_l': [10, H * 0.3]}}
# ---------- Notizzettel ----------
W, H = 840, 600; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   # 30.11.: doppelt so gross (Folge 16:9: bis 700 px breit ohne Hochskalieren)
d.polygon(riss(W, H, 12, 5), fill=(250, 244, 226, 255))
for y in range(140, H - 40, 84): d.line([(48, y), (W - 48, y)], fill=(150, 175, 205, 255), width=5)
d.line([(132, 24), (132, H - 24)], fill=(214, 120, 120, 255), width=5)
im = faser(im, 6); im.save(os.path.join(A, 'f-zettel.png'))
PTS['f-zettel.png'] = {'size': [W, H], 'pts': {'mitte': [W / 2, H / 2], 'haken': [W - 140, 140]}}
json.dump(PTS, open(os.path.join(R, 'data', 'pts_grafiken.json'), 'w'), indent=1)
print('ok', list(PTS))
