# weihnacht 06.12. (Regeln von enno 04.12.): GENAU seine Sounds statt der earshot-Bank (Dateien in ton/enno/, von ihm geschickt):
#   Ding: ding.wav, Anschlag genau auf dem ersten Wort
#   Riser: riser.wav (steigt bis zum Dateiende), so gelegt, dass sein Ende genau auf dem ersten Schnitt liegt, dort Schluss
#   Ausloeser: der ERSTE der 5 Ausloeser in shutter_5x.wav (2,77-3,13 s), Anschlag genau auf dem Schnitt
#   Musik: musik_golden_brown_slowed.wav von Anfang an, so lang wie das Video, 1,5 s Ausblende am Ende -> ton/music_enno.wav
# Papier-Stem bleibt (Skill-Sounds, enno: "ganz okay"): ton/paper.wav aus gen/render_weihnacht.py --nur-ton -> ton/paper_stem.wav
# Danach: python3 ton/mix_weihnacht.py --musik ton/music_enno.wav --mu 3   (enno: Musik 3 LU unter der Stimme)
import json, os, sys
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dsp import SR, ns, read_wav, write_wav, place
TL = json.load(open(os.path.join(HERE, '..', 'data', 'timeline.json')))
SC = {s['id']: s for s in TL['scenes']}; N = ns(TL['end'])
W0 = TL['wordlist'][0]['s']; CUT = SC['graeben']['start']   # erster Schnitt: hook -> graeben
E = os.path.join(HERE, 'enno')
def rd(n):
    x, sr = read_wav(os.path.join(E, n)); assert sr == SR, sr
    return x if x.shape[0] == 2 else np.vstack([x[0], x[0]])
def onset(x, thr=0.5):
    m = np.abs(x).max(axis=0); return int(np.argmax(m >= thr * m.max()))
ev = []
def put(name, x, start, t):
    st = np.zeros((2, N)); place(st, x, max(0, start), 1.0)
    write_wav(os.path.join(HERE, 'stem_%s.wav' % name), st)
    ev.append(dict(name=name, quelle='enno', start=round(start, 3), t=round(t, 3), dur=round(x.shape[1] / SR, 3)))
    print('%-10s Datei ab %6.3f s, Bezug %6.3f s' % (name, start, t))
# Ding: Anschlag auf das erste Wort (falls das Wort bei 0 liegt, wird der stille Vorlauf abgeschnitten)
d = rd('ding.wav'); o = onset(d, 0.1); s = W0 - o / SR
if s < 0: d = d[:, ns(-s):]; s = 0.0
put('ding', d, s, W0)
# Riser (enno 04.12. Runde 3: "etwas schneller und frueher, nur Millisekunden"): 1,1x schneller, Ende 80 ms vor dem Schnitt
from scipy.signal import resample_poly
r = resample_poly(rd('riser.wav'), 10, 11, axis=1); f = ns(0.004); r[:, -f:] *= np.linspace(1, 0, f)[None, :]
s = CUT - 0.08 - r.shape[1] / SR
if s < 0: r = r[:, ns(-s):]; s = 0.0
put('riser', r, s, CUT)
# erster Ausloeser
a = rd('shutter_5x.wav')[:, ns(2.77):ns(3.13)].copy(); f = ns(0.005); a[:, -f:] *= np.linspace(1, 0, f)[None, :]
put('ausloeser', a, CUT - onset(a) / SR, CUT)
# ab und zu derselbe Ausloeser auf einem Bildwechsel (enno Runde 3), nur wo kein Papiergeraeusch direkt daneben liegt
# Kandidaten (nicht hand: dort laeuft die stumme Folgen-Animation), hoechstens 4, kein Papiergeraeusch naeher als 0,35 s am Schnitt
PE = json.load(open(os.path.join(HERE, 'paper_events.json'))) if os.path.exists(os.path.join(HERE, 'paper_events.json')) else []
SH = [k for k in ('baeume', 'klettern', 'fussball', 'verboten', 'frage', 'singen', 'tauschen', 'generaele', 'niemandsland', 'nie', 'cta') if k in SC and all(abs(e['t'] - SC[k]['start']) > 0.35 for e in PE)][:4]
st = np.zeros((2, N))
for k in SH: place(st, a, SC[k]['start'] - onset(a) / SR, 1.0)
write_wav(os.path.join(HERE, 'stem_ausloeser_schnitte.wav'), st)
ev.append(dict(name='ausloeser_schnitte', quelle='enno', t=[round(SC[k]['start'], 3) for k in SH]))
print('Ausloeser auf Schnitten:', [(k, round(SC[k]['start'], 2)) for k in SH])
# Musik
# Musik ab dem ersten vollen Schlag (4,88 s), damit sie von Anfang an da ist (Datei blendet die ersten 4 s ein)
MAB = 4.88
m = rd('musik_golden_brown_slowed.wav')[:, ns(MAB):ns(MAB) + N].copy(); fi = ns(0.01); m[:, :fi] *= np.linspace(0, 1, fi)[None, :]; m = np.pad(m, ((0, 0), (0, N - m.shape[1])))
fo = ns(1.5); m[:, -fo:] *= np.linspace(1, 0, fo)[None, :] ** 2
write_wav(os.path.join(HERE, 'music_enno.wav'), m)
# Pegel relativ zu den Stimm-Spitzen wie bisher (Ding -4, Ausloeser -8, Riser -13 an der Spitze), Papier unveraendert
DB = dict(ding=-4, riser=-13, ausloeser=-8, ausloeser_schnitte=-11)
for e in ev: e['db'] = DB.get(e['name'], e.get('db'))
# Papier-Stem auf Laenge bringen (Pegel im Mix: 90. Perzentil der Aufklapp-Spitzen -11 dB unter den Stimm-Spitzen)
pp = os.path.join(HERE, 'paper.wav')
if os.path.exists(pp):
    p, sr = read_wav(pp); p = p if p.shape[0] == 2 else np.vstack([p[0], p[0]])
    if sr != SR: p = resample_poly(p, SR, sr, axis=1)
    p = np.pad(p, ((0, 0), (0, max(0, N - p.shape[1]))))[:, :N]
    write_wav(os.path.join(HERE, 'paper_stem.wav'), p)
    ev.append(dict(name='papier', quelle='papercraft paper-sound', n=len(PE), db=-11)); print('Papier-Stem: %d Aufklapp-Geraeusche' % len(PE))
else:
    print('ton/paper.wav fehlt (python3 gen/render_weihnacht.py --nur-ton): ohne Papier')
json.dump(dict(events=ev), open(os.path.join(HERE, 'sfx_events.json'), 'w'), indent=1)
