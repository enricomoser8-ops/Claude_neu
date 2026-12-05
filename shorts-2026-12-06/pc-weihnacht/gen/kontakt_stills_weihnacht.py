# Kontaktblatt OHNE Film (vor der Stimme / zum schnellen Pruefen): pro Szene 2 Standbilder des Papierfilms
# (kurz nach dem Schnitt und kurz vor dem naechsten), 540x960, beschriftet -> out/kontaktblatt_stills.jpg
# Ohne Untertitel/Logo/Folgen (die kommen erst in compose). Dazu die Mitte der Folgen-Animation als Rahmen markiert.
# Aufruf: python3 gen/kontakt_stills_weihnacht.py [szene ...]   (ohne Argument: alle Szenen)
import base64, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_weihnacht import serve, ARGS, ROOT, PRE, FPS, TL
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
only = [a for a in sys.argv[1:] if not a.startswith('--')]
picks = []
for s in TL['scenes']:
    if only and s['id'] not in only: continue
    a, b = s['start'], s['end']
    picks.append((s['id'], min(b - 0.05, a + 0.25))); picks.append((s['id'], max(a + 0.3, b - 0.12)))
    for xt in os.environ.get('EXTRA_T', '').split(','):
        if xt and a <= float(xt) < b: picks.append((s['id'], float(xt)))
srv = serve(); port = srv.server_address[1]; tiles = []
font = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 18)
os.makedirs(os.path.join(ROOT, 'out', 'stills'), exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=ARGS); pg = b.new_page(viewport={'width': 540, 'height': 960})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); warns = []
    pg.on('console', lambda m: warns.append(m.text) if m.type in ('warning', 'error') else None)
    pg.goto('http://127.0.0.1:%d/index.html?capture&size=540x960' % port)
    pg.wait_for_function('window.__papercraft && window.__papercraft.ready', timeout=900000)
    for sid, t in picks:
        u = pg.evaluate('([t, f]) => { const P = window.__papercraft; P.restart(); P.step(t, f); return document.querySelector("canvas").toDataURL("image/jpeg", 0.9); }', [PRE + t, FPS])
        edge = pg.evaluate('''() => { const T = window.__THREE, cam = window.__CAM3, out = [];
          for (const [n, v] of Object.entries(window.__NAMED)) for (const [i, h] of (Array.isArray(v) ? v : [v]).entries()) {
            let vis = h.group.visible; for (let o = h.group.parent; o && vis; o = o.parent) vis = o.visible; if (!vis) continue;
            const b = new T.Box3().setFromObject(h.group); if (b.isEmpty()) continue; let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
            for (const X of [b.min.x, b.max.x]) for (const Y of [b.min.y, b.max.y]) for (const Z of [b.min.z, b.max.z]) { const p = new T.Vector3(X, Y, Z).project(cam); x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); y0 = Math.min(y0, p.y); y1 = Math.max(y1, p.y); }
            if (x0 < -1.0 || x1 > 1.0 || y1 > 1.0 || y0 < -1.0) out.push(n + (Array.isArray(v) ? '[' + i + ']' : '') + ' x ' + x0.toFixed(2) + '..' + x1.toFixed(2) + ' y ' + y0.toFixed(2) + '..' + y1.toFixed(2)); }
          return out; }''')
        if edge: print('RAND %s %.2fs: %s' % (sid, t, '; '.join(edge)))
        fn = os.path.join(ROOT, 'out', 'stills', '%s_%05.2f.jpg' % (sid, t)); open(fn, 'wb').write(base64.b64decode(u.split(',', 1)[1]))
        im = Image.open(fn).convert('RGB').resize((270, 480)); d = ImageDraw.Draw(im)
        d.rectangle((0, 456, 270, 480), fill=(0, 0, 0)); d.text((6, 458), '%s %.2fs' % (sid, t), font=font, fill=(255, 255, 255))
        d.line((0, 240, 270, 240), fill=(255, 0, 255), width=1)   # 50 % Hoehe: hier sitzen die Untertitel
        if TL['folgen']['start'] <= t <= TL['folgen']['start'] + TL['folgen']['dur']: d.rectangle((52, 297, 218, 388), outline=(255, 0, 255), width=2)
        tiles.append(im)
    b.close()
srv.shutdown()
if errs: print('Seitenfehler:', errs)
for w in sorted(set(warns)): print('Konsole:', w[:200])
COLS = 8; rows = (len(tiles) + COLS - 1) // COLS
sheet = Image.new('RGB', (COLS * 270, rows * 480), (30, 30, 30))
for i, im in enumerate(tiles): sheet.paste(im, ((i % COLS) * 270, (i // COLS) * 480))
out = os.path.join(ROOT, 'out', 'kontaktblatt_stills.jpg'); sheet.save(out, quality=86); print(out, len(tiles))
