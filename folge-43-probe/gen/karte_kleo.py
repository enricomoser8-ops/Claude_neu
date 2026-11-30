# Mittelmeer-Karte fuer Folge 43 (Natural Earth 1:50m ueber world-atlas@2.0.2 + ne_50m_rivers, gemeinfrei) im Vox-Papierstil:
# Land warmes Sand-Papier mit feiner Koernung + Graphit-Kueste (leicht unruhig), Meer durchsichtig mit zartem Blau (Vox-Papier scheint durch),
# Nil als blaue Linie. Ausgabe archiv/k-karte-mittelmeer.png (3840x2160, in AE 50 % = bildfuellend, Zoom bis 2x ohne Hochskalieren)
# + Orte in Bildpixeln -> data/karte_orte.json (fuer bilder.json-Punkte).
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
NM = sys.argv[1] if len(sys.argv) > 1 else '.'
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
W, H = 3840, 2160
LON0, LON1 = 6.0, 42.0
def merc(lat): return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
YC = merc(35.0); SPAN = math.radians(LON1 - LON0)
def prj(lon, lat): return ((lon - LON0) / (LON1 - LON0) * W, (0.5 - (merc(lat) - YC) / SPAN * W / H * H / W * (W / H)) * H)
# einfacher: Massstab px je Radiant gleich in x und y
KX = W / SPAN
def prj(lon, lat): return ((math.radians(lon - LON0)) * KX, H / 2 - (merc(lat) - YC) * KX)
def topo(fn, obj):
    t = json.load(open(os.path.join(NM, fn))); sc, tr = t['transform']['scale'], t['transform']['translate']; arcs = []
    for a in t['arcs']:
        x = y = 0; pts = []
        for dx, dy in a: x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(pts)
    def arc(i): return arcs[i] if i >= 0 else arcs[~i][::-1]
    def ring(r):
        pts = []
        for i in r: a = arc(i); pts.extend(a if not pts else a[1:])
        return pts
    polys = []
    for g in t['objects'][obj]['geometries']:
        if g['type'] == 'Polygon': polys.append([ring(r) for r in g['arcs']])
        elif g['type'] == 'MultiPolygon': polys.extend([[ring(r) for r in p] for p in g['arcs']])
    return polys
land = topo('land-50m.json', 'land')
rng = np.random.default_rng(7)
def jit(pts, a=0.0):
    return [(x + rng.normal(0, a), y + rng.normal(0, a)) for x, y in pts]
mask = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(mask)
lines = Image.new('L', (W, H), 0); dl = ImageDraw.Draw(lines)
for poly in land:
    for k, r in enumerate(poly):
        P = [prj(lon, lat) for lon, lat in r]
        xs = [p[0] for p in P]; ys = [p[1] for p in P]
        if max(xs) < -200 or min(xs) > W + 200 or max(ys) < -200 or min(ys) > H + 200: continue
        dm.polygon(P, fill=255 if k == 0 else 0)
        dl.line(jit(P, 0.6) + [P[0]], fill=255, width=5, joint='curve')
# Fluesse: Nil
riv = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(riv)
g = json.load(open(os.path.join(NM, 'rivers.geojson')))
for f in g['features']:
    if f['properties'].get('name') != 'Nile': continue
    geo = f['geometry']; parts = geo['coordinates'] if geo['type'] == 'MultiLineString' else [geo['coordinates']]
    for p in parts: dr.line([prj(lon, lat) for lon, lat in p], fill=255, width=7, joint='curve')
# Nil-Delta (Natural Earth 1:50m endet vor Kairo): zwei Hauptarme nach Rosette und Damiette, von Hand (Lage nach Karte)
for arm in ([(31.25, 29.6), (31.23, 30.05), (30.95, 30.5), (30.62, 31.0), (30.42, 31.42)], [(31.23, 30.05), (31.28, 30.45), (31.52, 30.95), (31.81, 31.45)]):
    dr.line([prj(lon, lat) for lon, lat in arm], fill=255, width=7, joint='curve')
land_a = np.asarray(mask, np.float32) / 255
grain = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32); grain = np.asarray(Image.fromarray(((grain * 18) + 128).clip(0, 255).astype(np.uint8)).resize((W, H)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255 - 0.5
sand = np.array([234, 223, 198], np.float32) / 255
sea = np.array([196, 218, 230], np.float32) / 255
rgb = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
rgb[:] = sea; al[:] = 0.42                                    # Meer: zartes Blau, Papier scheint durch
inner = np.asarray(mask.filter(ImageFilter.GaussianBlur(18)), np.float32) / 255
landcol = sand[None, None, :] * (1 + grain[..., None] * 0.10) * (0.94 + 0.06 * inner[..., None])
rgb = rgb * (1 - land_a[..., None]) + landcol * land_a[..., None]; al = al * (1 - land_a) + 1.0 * land_a
la = np.asarray(lines.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255 * 0.85
ink = np.array([58, 54, 50], np.float32) / 255
rgb = rgb * (1 - la[..., None]) + ink * la[..., None]; al = np.maximum(al, la)
ra = np.asarray(riv.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255 * 0.9
blue = np.array([60, 120, 170], np.float32) / 255
rgb = rgb * (1 - ra[..., None]) + blue * ra[..., None]
out = np.dstack([np.clip(rgb * 255, 0, 255), np.clip(al * 255, 0, 255)]).astype(np.uint8)
Image.fromarray(out, 'RGBA').save(os.path.join(R, 'archiv', 'k-karte-mittelmeer.png'), optimize=True)
ORTE = {'alexandria': (29.92, 31.20), 'rom': (12.50, 41.90), 'antiochia': (36.16, 36.20), 'pelusium': (32.57, 31.04), 'actium': (20.75, 38.95),
        'aegypten_mitte': (30.8, 28.0), 'delta': (31.0, 30.9), 'syrien': (37.5, 35.0), 'askalon': (34.55, 31.67), 'tarsos': (34.9, 36.92)}
pts = {k: [round(v, 1) for v in prj(lon, lat)] for k, (lon, lat) in ORTE.items()}
os.makedirs(os.path.join(R, 'data'), exist_ok=True)
json.dump(pts, open(os.path.join(R, 'data', 'karte_orte.json'), 'w'), indent=1)
print(pts)
# ---- Zusatzpunkte (Bildpixel) fuer Kamerafahrten / Sticker (30.11.) ----
al = pts['alexandria']
pts.update({'zoomziel': [2551.0, 1530.0], 'alex_tipp': [al[0] - 170, al[1] + 120], 'ost_mitte': [2800.0, 1400.0],
            'muenze_ost': [3300.0, 1250.0], 'alex_ost': [al[0] + 40, al[1] - 20], 'augustus': [1000.0, 1000.0], 'reich_mitte': [1920.0, 1080.0]})
json.dump(pts, open(os.path.join(R, 'data', 'karte_orte.json'), 'w'), indent=1)
# ---- Roemisches Reich nach 30 v. Chr. (grob, nur Land): Purpur-Flaeche fuer den Brand-Reveal ----
REICH = [(4, 46), (13.5, 46.5), (16, 45.5), (19, 43.8), (22, 42.6), (26, 41.9), (29, 41.3), (31.5, 41.6), (33, 40.5), (33.8, 38.6),
         (35.5, 37.6), (37.8, 37.2), (39.5, 36.4), (39.8, 34.6), (38.2, 33.0), (36.6, 31.6), (35.3, 30.0), (34.8, 29.0), (34.2, 27.6),
         (33.8, 25.0), (32.5, 23.0), (29.5, 23.0), (29.0, 29.2), (25.2, 30.6), (22.5, 31.6), (20.2, 31.2), (19.2, 30.3), (16.5, 30.9),
         (13.0, 32.3), (10.8, 33.2), (8.4, 34.4), (6.5, 35.2), (4, 35.8)]
rm = Image.new('L', (W, H), 0); ImageDraw.Draw(rm).polygon([prj(lo, la) for lo, la in REICH], fill=255)
ra2 = (np.asarray(rm, np.float32) / 255) * land_a
pur = np.array([122, 40, 80], np.float32)
reich = np.zeros((H, W, 4), np.uint8); reich[..., :3] = pur.astype(np.uint8); reich[..., 3] = (ra2 * 200).astype(np.uint8)
Image.fromarray(reich, 'RGBA').save(os.path.join(R, 'archiv', 'k-reich-purpur.png'), optimize=True)
# ---- kleine Kartenkarte (Papierkarte mit Rand) fuer die Caesar-Szene: Rom -> Alexandria ----
kw, kh, m = 1400, 822, 40
card = Image.new('RGBA', (kw, kh), (244, 238, 223, 255)); dc = ImageDraw.Draw(card)
mk = Image.open(os.path.join(R, 'archiv', 'k-karte-mittelmeer.png')).resize((kw - 2 * m, kh - 2 * m), Image.LANCZOS)
card.alpha_composite(mk, (m, m)); dc.rectangle([3, 3, kw - 4, kh - 4], outline=(92, 85, 74, 255), width=6)
card.save(os.path.join(R, 'archiv', 'f-karte-klein.png'), optimize=True)
s = (kw - 2 * m) / W
json.dump({n: [round(pts[n][0] * s + m, 1), round(pts[n][1] * s + m, 1)] for n in ('rom', 'alexandria', 'actium')},
          open(os.path.join(R, 'data', 'karte_klein.json'), 'w'), indent=1)
print('reich + karte klein ok')
