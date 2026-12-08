# Papierfilm rendern (Short 09.12. "Die Bastille und die sieben Gefangenen", key bastille): Playwright/Chromium (SwiftShader) auf der festen Uhr
# des Skills, bildgenau, Bildzahl geprueft. Dauer in der Cloud: ~0,8 s/Bild bei 540x960, ~3 s/Bild bei 1080x1920.
#   1) out/film.mp4   1080x1920, 30 fps, ab Filmzeit PRE (Vorlauf: die Welt klappt hoch) genau so lang wie timeline.json end
#   2) ton/paper.wav + ton/paper_events.json: die Papiergeraeusche der Teile, die im Bild aufpoppen (der Skill loggt jedes
#      Aufklappen; Vorlauf und unsichtbares Aufstellen erzeugen keins), Zeiten auf Stimm-Zeit umgerechnet.
# Voraussetzung: pip install playwright==1.63.0 (passt zum vorinstallierten Chromium in /opt/pw-browsers, NICHT
# "playwright install" laufen lassen), Skill unter ~/.claude/skills/papercraft (README: Wiederherstellen).
# Aufruf: python3 gen/render_bastille.py [--nur-ton] [--nur-film] [--size reel|540x960]   (540x960 wird auf 1080x1920 hochskaliert: schnelle Probe)
# ennos PC (Windows, GPU, enno 04.12.: der volle Film laeuft dort, nicht in der Cloud):
#   python gen\render_bastille.py --nur-film --pc        (installiertes Chrome mit GPU; --sichtbar, falls headless langsam ist)
#   ffmpeg: aus dem PATH, sonst aus dem pip-Paket imageio-ffmpeg (pip install imageio-ffmpeg)
import argparse, base64, functools, http.server, json, os, re, shutil, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..'))
CAP = os.path.expanduser('~/.claude/skills/papercraft/scripts/capture.py')
ap = argparse.ArgumentParser(); ap.add_argument('--nur-ton', action='store_true'); ap.add_argument('--nur-film', action='store_true'); ap.add_argument('--size', default='reel')
ap.add_argument('--pc', action='store_true', help='Windows-PC: installiertes Chrome mit GPU statt SwiftShader'); ap.add_argument('--sichtbar', action='store_true', help='mit Fenster (GPU sicher an)')
ap.add_argument('--von', type=int, default=None, help='erstes neu zu rendernde Bild'); ap.add_argument('--bis', type=int, default=None, help='erstes Bild danach')
A = ap.parse_args() if __name__ == '__main__' else ap.parse_args([])
TL = json.load(open(os.path.join(ROOT, 'data', 'timeline.json'), encoding='utf-8'))
PRE, END, FPS = TL['pre'], TL['end'], TL['fps']

def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv

ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']   # Cloud: kein GPU, SwiftShader
ARGS_PC = ['--ignore-gpu-blocklist', '--enable-gpu', '--enable-gpu-rasterization', '--use-angle=default']   # PC: echte GPU

def ffmpeg_exe():
    f = shutil.which('ffmpeg')
    if f: return f
    try:
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError: sys.exit('ffmpeg fehlt: pip install imageio-ffmpeg (oder ffmpeg in den PATH)')

def count_frames(path):   # ohne ffprobe (fehlt oft unter Windows): Video einmal dekodieren und die Bildzahl lesen
    r = subprocess.run([ffmpeg_exe(), '-v', 'info', '-nostats', '-i', path, '-map', '0:v:0', '-f', 'null', '-'], capture_output=True, text=True, errors='replace')
    m = re.findall(r'frame=\s*(\d+)', r.stderr); return int(m[-1]) if m else 0

def launch(p):
    if A.pc:
        try: return p.chromium.launch(channel='chrome', headless=not A.sichtbar, args=ARGS_PC)
        except Exception as e: print('Chrome nicht gefunden (%s), nehme Playwrights Chromium' % str(e)[:80]); return p.chromium.launch(headless=not A.sichtbar, args=ARGS_PC)
    return p.chromium.launch(headless=True, args=ARGS)

def film():
    # Eigene Aufnahme statt capture.py: capture.py startet Chrome mit GPU-Flags, damit wurde die Seite in der Cloud bei
    # 1080x1920 nicht in 300 s fertig. Hier: SwiftShader, feste Uhr des Skills (restart, Vorlauf PRE in einem Schritt,
    # dann je Bild step(1/fps)), Bild per canvas.toDataURL (JPEG q 0.96) direkt an ffmpeg, Bildzahl geprueft.
    from playwright.sync_api import sync_playwright
    w, h = (1080, 1920) if A.size in ('reel', '1080x1920') else tuple(map(int, A.size.split('x')))
    n = int(round(END * FPS)); out = os.path.join(ROOT, 'out', 'film.mp4'); t0 = time.time()
    # --von/--bis: nur die Bilder [von, bis) neu rendern (an Szenenschnitten) und in den vorhandenen Film einsetzen
    v0, v1 = (A.von, A.bis) if A.von is not None else (0, n)
    if A.von is not None: out = os.path.join(ROOT, 'out', 'film_teil.mp4')
    srv = serve(); port = srv.server_address[1]
    enc = subprocess.Popen([ffmpeg_exe(), '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                            '-vf', 'scale=1080:1920:flags=lanczos,format=yuv420p' if (w, h) != (1080, 1920) else 'format=yuv420p',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-r', str(FPS), out], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = launch(p)
        pg = b.new_page(viewport={'width': w, 'height': h})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:%d/index.html?capture&size=%dx%d' % (port, w, h))
        pg.wait_for_function('window.__papercraft && window.__papercraft.ready', timeout=900000)
        if errs: sys.exit('Seitenfehler: %s' % errs)
        print('Aufbau fertig nach %.0f s, %d Bilder in %dx%d' % (time.time() - t0, n, w, h), flush=True)
        grab = '(() => document.querySelector("canvas").toDataURL("image/jpeg", 0.96))()'
        pg.evaluate('(pre) => { const P = window.__papercraft; P.restart(); P.step(pre, %d); }' % FPS, PRE + v0 / FPS)
        for i in range(v0, v1):
            url = pg.evaluate('(() => { window.__papercraft.step(1 / %d, %d); return document.querySelector("canvas").toDataURL("image/jpeg", 0.96); })()' % (FPS, FPS))
            enc.stdin.write(base64.b64decode(url.split(',', 1)[1]))
            if i % 150 == 0: print('  Bild %d/%d  (%.0f s)' % (i, n, time.time() - t0), flush=True)
        if errs: sys.exit('Seitenfehler: %s' % errs)
        b.close()
    enc.stdin.close(); enc.wait(); srv.shutdown()
    got = count_frames(out)
    if got != v1 - v0: sys.exit('Bildzahl stimmt nicht: %d statt %d' % (got, v1 - v0))
    if A.von is not None:
        full = os.path.join(ROOT, 'out', 'film.mp4'); tmp = os.path.join(ROOT, 'out', 'film_neu.mp4')
        fc = ('[0:v]trim=start_frame=0:end_frame=%d,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];'
              '[0:v]trim=start_frame=%d,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0,format=yuv420p[v]') % (v0, v1)
        subprocess.run([ffmpeg_exe(), '-v', 'error', '-y', '-i', full, '-i', out, '-filter_complex', fc, '-map', '[v]', '-c:v', 'libx264',
                        '-preset', 'medium', '-crf', '15', '-r', str(FPS), tmp], check=True)
        got = count_frames(tmp)
        if got != n: sys.exit('Bildzahl nach dem Einsetzen stimmt nicht: %d statt %d' % (got, n))
        os.replace(tmp, full); print('Bilder %d-%d neu eingesetzt -> out/film.mp4' % (v0, v1 - 1))
    print('Film gerendert in %.0f s (%d Bilder, %.2f s/Bild) -> %s' % (time.time() - t0, v1 - v0, (time.time() - t0) / (v1 - v0), os.path.relpath(out, ROOT)))

def paper():
    from playwright.sync_api import sync_playwright
    srv = serve(); port = srv.server_address[1]
    with sync_playwright() as p:
        b = launch(p)
        pg = b.new_page(viewport={'width': 270, 'height': 480})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:%d/index.html?size=270x480' % port)
        pg.wait_for_function('window.__papercraft && window.__papercraft.ready', timeout=300000)
        if errs: sys.exit('Seitenfehler: %s' % errs)
        res = pg.evaluate('''async ([pre, end, fps]) => { const P = window.__papercraft; P.restart(); P.step(pre + end + 0.5, fps);
            const ev = P.flapEvents.filter(e => e.t >= pre - 0.02 && e.t < pre + end).map(e => ({ t: +(e.t - pre).toFixed(3), size: e.size, up: e.up, key: e.key, pan: e.pan }));
            const a = await P.renderAudio(end, { from: pre }); return { ev, wav: a.paperWavB64, n: a.flapCount }; }''', [PRE, END, FPS])
        b.close()
    srv.shutdown()
    json.dump(res['ev'], open(os.path.join(ROOT, 'ton', 'paper_events.json'), 'w'), indent=0)
    if res['wav']: open(os.path.join(ROOT, 'ton', 'paper.wav'), 'wb').write(base64.b64decode(res['wav']))
    print('Papiergeraeusche: %d (im Bild aufgepoppt) -> ton/paper.wav' % len(res['ev']))
    for e in res['ev']: print('  %6.2f s  %s  size %.2f' % (e['t'], 'auf' if e['up'] else 'zu', e['size']))

if __name__ == '__main__':
    if not A.nur_ton: film()
    if not A.nur_film: paper()
