# Folge 43 v3 (enno 01.12.: "Textmarker-Effekte ... da passiert wirklich nichts", dann 11:42: Chris-Moran-Striche duerfen bleiben, "aber dann sollte es stimmen wann es kommt").
# Findet jeden WIRKLICH gezeichneten Strich (Kreis, Kreuz, Haken, Strich, Pfeil, Textmarker, Bahn ...) direkt aus der Anzeigeliste des AE-Mocks:
#   1) Anzeigeliste alle 1/12 s (Master hat Posterize Time 12): jede Formebene mit Trim-Pfad -> sichtbarer Strichanteil (Trim Ende - Anfang)
#   2) Zeichenintervall = Schritte, in denen der Anteil waechst (der Strich wird in diesem Moment im Bild laenger)
#   3) Sichtpruefung im GANZEN Bild (Kamera, Verdeckung, Bildrand): Master mit und ohne diese Ebene, vor und nach dem Intervall;
#      der Strich muss im fertigen Bild mind. MIN_PX neue Pixel zeichnen
# Ergebnis: ton/striche.json; ton/sfx_kleo.py legt je gueltigem Intervall einen kurzen Stift-/Markerstrich genau auf diese Frames.
# Aufruf: python3 ton/striche_kleo.py jsx/build_tN_cloud.jsx   (nach node ton/events_kleo.js)
import copy, json, os, shutil, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
JSX = sys.argv[1]
EVJ = json.load(open(os.path.join(HERE, 'events_alle.json'))); DUR = EVJ['end']; SZ = EVJ['szenen']
STEP = 1 / 12; SK = 0.5; MIN_PX = 260; MIN_GROW = 0.01
TMP = '/tmp/striche_kleo'; shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)

TT = [round(i * STEP, 4) for i in range(int(DUR / STEP) + 1)]
R = os.path.join(TMP, 'anzeige.json')
subprocess.run(['node', os.path.join(ROOT, 'gen', 'aemock.js'), JSX, '--render', R, ','.join(map(str, TT))], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)   # Exit 1 = nur TIPPTON-Hinweise ohne SFXJ
FR = json.load(open(R))['frames']

def anteil(s):   # gezeichneter Anteil aller Pfade mit Trim (Summe der Trim-Fenster)
    if not s: return 0.0
    if s.get('trim'): return max(0.0, (s['trim']['e'] - s['trim']['s']) / 100.0)
    return sum(anteil(g) for g in s.get('groups', []))
def hat_trim(s):
    return bool(s) and (bool(s.get('trim')) or any(hat_trim(g) for g in s.get('groups', [])))
def ebenen(L, scene, pfad, out):
    seen = {}
    for i, l in enumerate(L):
        if l['kind'] == 'comp':
            sc = scene
            for s in SZ:
                if l['name'].endswith(' ' + s['id']): sc = s['id']
            ebenen(l.get('layers', []), sc, pfad + [i], out)
        elif l['kind'] == 'shape' and hat_trim(l.get('shape')):
            n = seen.get(l['name'], 0); seen[l['name']] = n + 1
            out[(scene, l['name'], n)] = (anteil(l['shape']) * l.get('op', 100) / 100.0, pfad + [i])
    return out

# 1) Verlauf je Strich-Ebene
VER = {}
for k, f in enumerate(FR):
    for key, (a, p) in ebenen(f['layers'], None, [], {}).items():
        VER.setdefault(key, {})[k] = (a, p)
# 2) Zeichenintervalle
KAND = []
for key, v in VER.items():
    ks = sorted(v); wachs = []
    for k in ks:
        prev = v.get(k - 1, (0.0, None))[0]
        if v[k][0] - prev > MIN_GROW: wachs.append(k)
    iv = []
    for k in wachs:
        if iv and k - iv[-1][1] <= 2: iv[-1][1] = k
        else: iv.append([k, k])
    for k0, k1 in iv: KAND.append({'scene': key[0], 'name': key[1], 'nr': key[2], 'k0': k0, 'k1': k1, 'pfad_a': v.get(k0 - 1, v[k0])[1], 'pfad_b': v[k1][1]})
# 3) Sichtpruefung im fertigen Bild
def ohne(layers, pfad):
    L = copy.deepcopy(layers); cur = L
    for i in pfad[:-1]: cur = cur[i]['layers']
    del cur[pfad[-1]]
    return L
jobs = []
for i, c in enumerate(KAND):
    ka, kb = max(0, c['k0'] - 1), c['k1']
    for tag, k, p in (('a', ka, c['pfad_a']), ('b', kb, c['pfad_b'])):
        jobs.append({'t': TT[k], 'name': 's%04d%s1' % (i, tag), 'layers': FR[k]['layers']})
        jobs.append({'t': TT[k], 'name': 's%04d%s0' % (i, tag), 'layers': ohne(FR[k]['layers'], p) if p else FR[k]['layers']})
J2 = os.path.join(TMP, 'jobs.json'); json.dump({'frames': jobs}, open(J2, 'w'))
subprocess.run(['python3', os.path.join(ROOT, 'gen', 'vorschau_render.py'), J2, TMP, str(SK)], cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
ld = lambda n: np.asarray(Image.open(os.path.join(TMP, n + '.png')).convert('RGB')).astype(np.int16)
out = []
for i, c in enumerate(KAND):
    ca = np.abs(ld('s%04da1' % i) - ld('s%04da0' % i)).max(axis=2) > 24
    cb = np.abs(ld('s%04db1' % i) - ld('s%04db0' % i)).max(axis=2) > 24
    px = int((cb & ~ca).sum())
    rolle = 'marker' if c['name'].startswith('Textmarker') else 'pencil'
    out.append({'scene': c['scene'], 'name': c['name'], 'nr': c['nr'], 'rolle': rolle, 't0': TT[c['k0']], 't1': TT[c['k1']] + STEP, 'px': px, 'ok': px >= MIN_PX, 'bild': 's%04d' % i})
out.sort(key=lambda x: x['t0'])
json.dump({'step': STEP, 'min_px': MIN_PX, 'striche': out}, open(os.path.join(HERE, 'striche.json'), 'w'), indent=1, ensure_ascii=False)
print('Striche: %d Zeichenintervalle, %d sichtbar im fertigen Bild' % (len(out), sum(x['ok'] for x in out)))
for x in out: print('  %s %7.2f-%6.2f s  %-14s %-28s %6d px' % ('TON ' if x['ok'] else 'stumm', x['t0'], x['t1'], x['scene'], x['name'][:28], x['px']))
