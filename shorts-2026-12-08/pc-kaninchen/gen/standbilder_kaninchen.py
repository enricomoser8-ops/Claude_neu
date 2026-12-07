# Schnelle Standbilder des Papierfilms zu Stimm-Zeiten (zum Pruefen einzelner Einstellungen ohne ganzen Render):
# python3 gen/standbilder_kaninchen.py 6.5 9.8 ...  -> out/still_<t>.jpg (540x960), plus out/stills.jpg (nebeneinander)
import base64, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
from render_kaninchen import serve, ARGS, ROOT, PRE, FPS
from playwright.sync_api import sync_playwright
from PIL import Image
ts = [float(x) for x in sys.argv[1:] if not x.startswith('--')]
srv = serve(); port = srv.server_address[1]; ims = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=ARGS); pg = b.new_page(viewport={'width': 540, 'height': 960})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/index.html?capture&size=540x960' % port)
    pg.wait_for_function('window.__papercraft && window.__papercraft.ready', timeout=900000)
    for t in ts:
        u = pg.evaluate('([t, f]) => { const P = window.__papercraft; P.restart(); P.step(t, f); return document.querySelector("canvas").toDataURL("image/jpeg", 0.9); }', [PRE + t, FPS])
        fn = os.path.join(ROOT, 'out', 'still_%05.2f.jpg' % t); open(fn, 'wb').write(base64.b64decode(u.split(',', 1)[1])); ims.append(Image.open(fn))
    b.close()
srv.shutdown()
if errs: print('Seitenfehler:', errs)
W = Image.new('RGB', (270 * len(ims), 480)); [W.paste(im.resize((270, 480)), (270 * i, 0)) for i, im in enumerate(ims)]
W.save(os.path.join(ROOT, 'out', 'stills.jpg')); print('out/stills.jpg', len(ims))
