# Eigene Musik fuer die Probe Folge 43 "Kleopatra" (Einstieg + Begruessung), Besetzung wie ein ruhiges Doku-Bett:
#   Harfe (gezupfte Saite, hell, Arpeggien), tiefe Streicher (warmes Pad, tief gelegt), Rohrfloete (fife, sparsam). KEIN Schlagzeug.
#   72 bpm. Tonart: D-Dorisch (neugierig, antik, nicht duester) im Einstieg, D-Dur (warm) in der Begruessung.
# Dramaturgie nach data/timeline.json (Vox-Plan Ton):
#   ort .. jahr:        Harfe allein, Pad leise (Ort und Zeit)
#   boot .. buendel:    Nacht: nur tiefes Pad + einzelne tiefe Harfentoene (leise, heimlich)
#   weg .. frau:        Harfe kommt zurueck, Floete mit dem Motiv, Spannung steigt (Quint-Pedal)
#   STOPP 0,5 s vor "Kleopatra" (name.kleo): harter Stopp mit kurzem Hallschwanz, dann Stille bis verjagt
#   verjagt .. augustus: Harfe + Pad, Floete Motiv 2
#   tod:                nur tiefes Pad, sehr leise (ernst, keine Melodie)
#   willkommen .. folgen: D-Dur, warm: Harfe Arpeggien + Pad, Floete freundlich, Schlussakkord auf "Folgt"
# EQ-Senke 1,9 kHz (-5 dB) fuer die Stimme; mix_kleo.py setzt den Pegel (32 dB unter der Stimme, enno 23.11.).
# Aufruf: python3 ton/music_kleo.py [-o datei] -> ton/music_kleo.wav (Stereo 48 kHz, Spitze -1 dBFS)
import argparse, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from dsp import SR, ns, rng, pan, place, make_ir, convolve_st, hp, lp, peq, shelf, widen, write_wav
import instruments as I
ap = argparse.ArgumentParser(); ap.add_argument('-o', default=os.path.join(HERE, 'music_kleo.wav'))
A = ap.parse_args()
TL = json.load(open(os.path.join(HERE, '..', 'data', 'timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
DUR = TL['end']; N = ns(DUR)
BPM = 72.0; Q = 60 / BPM; E8 = Q / 2; BAR = 4 * Q; R = rng(43)
T_STOP = SC['name']['k']['kleo'] - 0.5          # Musik-Stopp vor dem Namen
T_WIEDER = SC['verjagt']['start'] + 0.15         # Musik kommt nach der Stille wieder
T_TOD0, T_TOD1 = SC['tod']['start'], SC['willkommen']['start']
T_END = SC['folgen']['k']['folgt'] + 0.05        # Schlussakkord auf "Folgt"
music = np.zeros((2, N)); room = np.zeros((2, N))
def put(x, t, g=1.0, p=0.0, wet=0.3, final=False):
    if t >= DUR - 0.05: return
    if T_STOP - 0.02 <= t < T_WIEDER - 0.02: return
    if t >= T_END - 0.02 and not final: return
    if x.ndim == 1: x = pan(x, p)
    place(music, x, t, g); place(room, x, t, g * wet)
def zone(t):
    if t < SC['boot']['start']: return 'ort'
    if t < SC['weg']['start']: return 'nacht'
    if t < T_STOP: return 'spannung'
    if t < T_TOD0: return 'mitte'
    if t < T_TOD1: return 'tod'
    return 'warm'
F = I.m2f
# Akkorde (Bass-MIDI, Harfen-Toene). D-Dorisch: Dm - C - Dm - Am | Dm - G - C - Dm ; D-Dur: D - G - D - A | D - G - A - D
DOR = [(38, [62, 65, 69]), (36, [60, 64, 67]), (38, [62, 65, 69]), (33, [57, 60, 64]), (38, [62, 65, 69]), (43, [62, 67, 71]), (36, [60, 64, 67]), (38, [62, 65, 69])]
DUR_ = [(38, [62, 66, 69]), (43, [62, 67, 71]), (38, [62, 66, 69]), (33, [61, 64, 69]), (38, [62, 66, 69]), (43, [62, 67, 71]), (33, [61, 64, 69]), (38, [62, 66, 69])]
def harfe(m, v, dur=1.8): return I.pluck(F(m), v, R, dur=dur, bright=0.62, pos=0.12)
nb = int(np.ceil(DUR / BAR)) + 1
for b in range(nb):
    t = b * BAR; z = zone(t); prog = DUR_ if z == 'warm' else DOR
    bass, ch = prog[b % 8]
    # tiefe Streicher (Pad), in der Nacht und beim Tod tragend, sonst leise
    pg = {'ort': 0.020, 'nacht': 0.030, 'spannung': 0.026, 'mitte': 0.022, 'tod': 0.024, 'warm': 0.020}[z]
    put(I.pad([F(bass), F(bass + 7), F(bass + 12)], BAR - 0.02, pg, R, att=0.9, rel=1.0, warm=700, detune=4), t, 1.0, wet=0.5)
    if z == 'tod': continue
    if z == 'nacht':   # einzelne tiefe Harfentoene, heimlich
        for e, m in ((0, bass + 12), (5, ch[0])): put(harfe(m, 0.22, 2.2), t + e * E8, 0.7, p=-0.2, wet=0.45)
        continue
    # Harfen-Arpeggio: 8 Achtel auf/ab
    arp = [bass + 12, ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[0]]
    v = {'ort': 0.26, 'spannung': 0.28, 'mitte': 0.26, 'warm': 0.30}[z]
    for e, m in enumerate(arp):
        put(harfe(m, v * (1.0 if e % 4 == 0 else 0.75), 1.6), t + e * E8, 0.65, p=-0.3 + 0.08 * e, wet=0.35)
    if z == 'spannung':   # Quint-Pedal (tiefe Harfe auf jeder Viertel) baut Spannung auf
        for e in range(4): put(harfe(bass + 7 + 12, 0.16, 0.9), t + e * Q, 0.5, p=0.2, wet=0.3)
# Rohrfloete: dorisches Motiv (H statt B: die dorische Sexte) / Dur-Motiv in der Begruessung. (Achtel-Pos, Laenge, MIDI)
MOT = [(0, 3, 74), (3, 1, 76), (4, 2, 77), (6, 2, 76), (8, 4, 74), (12, 2, 71), (14, 2, 72)]
MOT2 = [(0, 2, 81), (2, 2, 79), (4, 3, 77), (7, 1, 76), (8, 6, 74)]
MOTD = [(0, 2, 74), (2, 2, 78), (4, 4, 81), (8, 2, 79), (10, 2, 78), (12, 4, 76)]
loop = 16 * E8
def melodie(t0m, t1m, mels, g):
    k = 0
    while t0m + k * loop < t1m - 0.4:
        for (e, d, m) in mels[k % len(mels)]:
            tb = t0m + k * loop + e * E8
            if tb >= t1m - 0.4: break
            put(I.fife(F(m), d * E8 * 0.95, 0.26, R), tb, g, p=0.12, wet=0.5)
        k += 1
melodie(SC['weg']['start'], T_STOP, [MOT, MOT2], 0.30)
melodie(SC['quelle']['start'], T_TOD0, [MOT2, MOT], 0.26)
melodie(SC['angebot']['start'], T_END, [MOTD, MOTD], 0.26)
# harter Stopp vor "Kleopatra": ein einzelner tiefer Harfenton (gedaempft) als Punkt
put(harfe(38, 0.30, 1.2), T_STOP - 0.30, 0.8, wet=0.25)
# Schluss D-Dur auf "Folgt"
for i, mm in enumerate((38, 45, 50, 54, 57, 62, 66, 69)):
    put(harfe(mm + 12, 0.30, 2.6), T_END + 0.045 * i, 0.75, p=-0.3 + 0.08 * i, wet=0.4, final=True)
put(I.pad([F(38), F(45), F(50), F(54)], 2.0, 0.03, R, att=0.2, rel=1.2, warm=800, detune=4), T_END, 1.0, wet=0.5, final=True)
ir = make_ir(2.2, 10, hf=0.8)
wet = convolve_st(room, ir)[:, :N]
wm = np.mean(wet, axis=0); ws = widen(wm, None, ms=13.0, amount=0.8)
wet = 0.6 * wet + 0.4 * ws
out = music + 0.35 * wet
# Stopp: auch der Hall endet kurz nach dem Stopp (0,25 s Ausklang), Stille bis T_WIEDER
a, b = ns(T_STOP), ns(T_STOP + 0.25)
out[:, a:b] *= np.linspace(1, 0, b - a)[None, :] ** 2; out[:, b:ns(T_WIEDER)] = 0
c0 = ns(T_WIEDER); c1 = ns(T_WIEDER + 0.6); out[:, c0:c1] *= np.linspace(0, 1, c1 - c0)[None, :]
out = lp(hp(out, 50), 14000)
out = peq(out, 1900, -5.0, 0.8)   # Senke fuer die Stimme
n0 = ns(DUR - 1.0); out[:, n0:] *= np.linspace(1, 0, N - n0)[None, :] ** 1.5
n1 = ns(0.4); out[:, :n1] *= np.linspace(0, 1, n1)[None, :]
out /= np.max(np.abs(out)) / 0.89
write_wav(A.o, out)
print(os.path.basename(A.o), round(DUR, 2), 's | Stopp', round(T_STOP, 2), '-', round(T_WIEDER, 2), 's | Schluss', round(T_END, 2), 's')
