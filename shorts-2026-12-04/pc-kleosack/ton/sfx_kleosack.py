# Soundeffekte fuer den Papercraft-Short 04.12. "Kleopatra im Sack" (kleosack) -> ton/sfx.wav + ton/sfx_events.json
# Nur die Start-Sounds wie bei Alex (enno 03.12.) und Papier, wo sichtbar etwas aufpoppt:
#   - Ding genau auf dem ersten Wort       earshot notify/m4 auf E5 (Quinte von A-Moll), heller Ding mit ~1 s Ausklang
#   - Riser bis genau zum ersten Schnitt    earshot riser/tension, endet AM Schnitt (Szene bruder), bricht dort ab
#   - Kamera-Ausloeser auf dem Schnitt      earshot shutter/dslr, Spitze genau auf dem Schnitt
#   - Papier: ton/paper.wav aus dem Papierfilm (render_kleosack.py loggt nur Teile, die im Bild aufpoppen)
# Kein roter Kreis, kein Awkward-Sound, keine Whooshes auf jedem Schnitt, Folgen-Animation stumm.
# Alle Bank-Sounds sind in Code erzeugt (earshot, MIT), keine Lizenzfrage, keine Credits noetig.
# Pegel (db) sind relativ: mix_kleosack.py setzt sie gegen die Stimm-Spitzen (Ding -4 dB, Ausloeser -8, Riser -13, Papier -11).
# Aufruf: source /home/claude/earshot/env.sh; python3 ton/sfx_kleosack.py
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from dsp import SR, ns, read_wav, write_wav, place
TL = json.load(open(os.path.join(HERE, '..', 'data', 'timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
N = ns(TL['end'])
BANK = os.path.join(HERE, 'bank'); os.makedirs(BANK, exist_ok=True)
W0 = TL['wordlist'][0]['s']; CUT = SC['bruder']['start']
RIS = min(2.8, CUT - 0.5)

def render(name, out, **kw):
    path = os.path.join(BANK, out)
    args = ['earshot', 'sfx', 'render', name, '-o', path, '--peak', '-1']
    for k, v in kw.items(): args += ['--' + k, str(v)]
    subprocess.run(args, check=True, capture_output=True)
    x, sr = read_wav(path); assert sr == SR, sr
    return x if x.shape[0] == 2 else np.vstack([x[0], x[0]])

def onset(x, thr=0.5):   # erster Punkt ueber thr * Spitze (fuer Ding/Ausloeser: der Anschlag)
    m = np.abs(x).max(axis=0); return int(np.argmax(m >= thr * m.max()))

EV = [
    dict(name='ding', bank='notify/m4', file='ding.wav', kw=dict(pitch='E5'), t=W0, align='onset', db=-4),
    dict(name='riser', bank='riser/tension', file='riser.wav', kw=dict(dur='%.2f' % RIS), t=CUT, align='end', db=-13),
    dict(name='ausloeser', bank='shutter/dslr', file='shutter.wav', kw={}, t=CUT, align='onset', db=-8),
]
sfx = np.zeros((2, N)); out = []
for e in EV:
    x = render(e['bank'], e['file'], **e['kw'])
    if e['align'] == 'end':
        # der Riser endet genau am Schnitt: hart abschneiden (wie Alex), 4 ms Ausblende gegen Knacken
        x = x[:, :ns(RIS)]; f = ns(0.004); x[:, -f:] *= np.linspace(1, 0, f)[None, :]
        start = e['t'] - x.shape[1] / SR
    else:
        start = e['t'] - onset(x) / SR
    place(sfx, x, max(0, start), 1.0)
    st = np.zeros((2, N)); place(st, x, max(0, start), 1.0); write_wav(os.path.join(HERE, 'stem_%s.wav' % e['name']), st)
    out.append(dict(name=e['name'], bank=e['bank'], start=round(max(0, start), 3), t=round(e['t'], 3), dur=round(x.shape[1] / SR, 3), db=e['db']))
    print('%-10s %-14s Anschlag/Ende bei %6.2f s (Datei ab %6.2f s)' % (e['name'], e['bank'], e['t'], start))
write_wav(os.path.join(HERE, 'sfx.wav'), sfx)
# Papier-Stem auf Laenge bringen
pp = os.path.join(HERE, 'paper.wav')
if os.path.exists(pp):
    p, sr = read_wav(pp); p = p if p.shape[0] == 2 else np.vstack([p[0], p[0]])
    if sr != SR:
        from scipy.signal import resample_poly
        p = resample_poly(p, SR, sr, axis=1)
    p = np.pad(p, ((0, 0), (0, max(0, N - p.shape[1]))))[:, :N]
    write_wav(os.path.join(HERE, 'paper_stem.wav'), p)
    pe = json.load(open(os.path.join(HERE, 'paper_events.json')))
    out.append(dict(name='papier', bank='papercraft paper-sound', n=len(pe), db=-11))
    print('Papier-Stem: %d Aufklapp-Geraeusche' % len(pe))
else:
    print('ton/paper.wav fehlt (python3 gen/render_kleosack.py --nur-ton): ohne Papier')
json.dump(dict(events=out), open(os.path.join(HERE, 'sfx_events.json'), 'w'), indent=1)
