# Eigene Musik fuer den Papercraft-Short 04.12. "Kleopatra im Sack" (kleosack). enno 03.12.: wie die Musik in Alex' TikTok,
# duesterer Trap/Hip-Hop, ca. 90 bpm, Moll, tiefer Sub-Bass, etwa alle 5 s ein Bass-Drop/Impact, KEIN Uhrticken
# (darum keine durchlaufenden Hi-Hats, keine Klick-Achtel).
#   A-Moll mit harmonischem Moll (Gis: der "aegyptische" Ton), Akkorde Am | F | Dm | E, 90 bpm (Takt 2,67 s).
#   Intro bis zum ersten Schnitt (timeline: Szene bruder): nur dunkle Flaeche + Zupf-Motiv (Oud-artig), leise, damit der
#   Ding auf dem ersten Wort und der Riser frei sind. Am ersten Schnitt faellt der Beat ein (Drop), danach alle 2 Takte
#   (5,33 s) ein Impact: Sub-Boom + gedaempfter Schlag, davor ein kurzes Rueckwaerts-Anschwellen.
#   808 auf 1 und "3-und" (Halbtempo-Gefuehl), Clap auf 3, Kick-Klopfer unter jedem 808, Flaeche, Zupf-Motiv.
#   Ab Szene frage: leiser (nur Flaeche + 808), am Ende 1 s Ausblende.
# Aufruf: python3 ton/music_kleosack.py [-o datei] -> ton/music_kleosack.wav (Stereo 48 kHz, Spitze -1 dBFS; mix setzt den Pegel)
import argparse, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from dsp import SR, ns, tt, rng, pan, place, make_ir, convolve_st, hp, lp, bp, peq, shelf, widen, write_wav
import instruments as I
ap = argparse.ArgumentParser(); ap.add_argument('-o', default=os.path.join(HERE, 'music_kleosack.wav')); A = ap.parse_args()
TL = json.load(open(os.path.join(HERE, '..', 'data', 'timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
DUR = TL['end']; N = ns(DUR)
BPM = float(os.environ.get('BPM', '90')); Q = 60 / BPM; BAR = 4 * Q; R = rng(43)
CUT = SC['bruder']['start']                       # der Drop sitzt auf dem ersten Schnitt
LEISE = SC['frage']['start']
T0 = CUT - BAR * np.ceil(CUT / BAR)               # Takt-Raster so verschoben, dass ein Taktstrich auf CUT faellt
music = np.zeros((2, N)); room = np.zeros((2, N))
def put(x, t, g=1.0, p=0.0, wet=0.2):
    if t >= DUR - 0.02 or t < -2: return
    if x.ndim == 1: x = pan(x, p)
    if t < 0: x = x[:, ns(-t):]; t = 0.0
    place(music, x, t, g); place(room, x, t, g * wet)
F = I.m2f
# --- Klangerzeuger ---
def s808(f, dur=1.3, glide=0.0):
    t = tt(dur); fr = f * (1 + glide * np.exp(-t / 0.05)); ph = 2 * np.pi * np.cumsum(fr) / SR
    env = np.minimum(1, t / 0.004) * np.exp(-t / (dur * 0.45))
    x = np.sin(ph) * env; x = np.tanh(2.2 * x) / np.tanh(2.2)      # Saettigung: Obertoene, damit man den Bass auch auf dem Handy hoert
    return x * 0.9
def kick(vel=0.8):
    t = tt(0.22); f = 48 + 110 * np.exp(-t / 0.03); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / 0.07) + 0.25 * lp(R.standard_normal(len(t)) * np.exp(-t / 0.004), 3000)
    return x * vel
def clap(vel=0.6):
    t = tt(0.35); n = R.standard_normal(len(t))
    e = np.zeros(len(t))
    for k, d in enumerate((0.0, 0.011, 0.022)): e += (t >= d) * np.exp(-np.maximum(0, t - d) / (0.006 if k < 2 else 0.09))
    return bp(n * e, 900, 5200) * vel
def boom(vel=1.0, dur=2.2):
    t = tt(dur); f = 30 + 45 * np.exp(-t / 0.25); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / 0.7); x = np.tanh(1.6 * x)
    hit = lp(R.standard_normal(len(t)) * np.exp(-t / 0.05), 900) * 0.5
    return (x + hit) * vel
def swell(dur=0.7):
    t = tt(dur); x = lp(R.standard_normal(len(t)), 2500) * (t / dur) ** 2.5
    return hp(x, 300) * 0.35
# --- Harmonie: A-Moll harmonisch ---
CH = [(45, [57, 60, 64]), (41, [57, 60, 65]), (38, [57, 62, 65]), (40, [56, 59, 64])]   # Am, F, Dm, E (mit Gis)
MOT = [(0, 2, 69), (2, 1, 72), (3, 1, 71), (4, 2, 68), (6, 2, 69), (8, 3, 76), (11, 1, 77), (12, 2, 76), (14, 2, 74)]     # (16tel-Position, Laenge, MIDI): ein Takt
MOT2 = [(0, 2, 72), (2, 2, 71), (4, 1, 69), (5, 1, 68), (6, 2, 69), (8, 2, 64), (10, 2, 65), (12, 4, 64)]
nb = int(np.ceil((DUR - T0) / BAR)) + 1
E8 = Q / 2
for b in range(nb):
    t = T0 + b * BAR
    if t > DUR: break
    bass, ch = CH[b % 4]
    intro = t < CUT - 0.01
    leise = t >= LEISE - 0.05
    # Flaeche, dunkel (immer)
    put(I.pad([F(m - 12) for m in ch], BAR - 0.02, 0.05 if not intro else 0.06, R, att=0.5 if not intro else 1.2, rel=0.9, warm=1100, detune=8), t, 1.0, wet=0.5)
    if not intro:
        # 808 auf 1 und 3-und, Kick drunter, Clap auf 3
        put(s808(F(bass - 12), dur=1.25, glide=0.4), t, 0.95, wet=0.0)
        put(kick(0.75), t, 0.9, wet=0.02)
        if not leise or b % 2 == 0:
            put(s808(F(bass - 12), dur=0.7), t + 2.5 * Q, 0.7, wet=0.0); put(kick(0.55), t + 2.5 * Q, 0.8, wet=0.02)
        if not leise:
            put(clap(0.55), t + 2 * Q, 0.9, p=0.05, wet=0.35)
            if b % 4 == 3: put(clap(0.35), t + 3.5 * Q, 0.8, p=-0.1, wet=0.4)
        # Impact alle 2 Takte (ab dem Drop), davor Rueckwaerts-Anschwellen
        if (b - int(round((CUT - T0) / BAR))) % 2 == 0:
            put(boom(1.0 if not leise else 0.7), t, 0.95, wet=0.15)
            if t - 0.7 > 0: put(swell(0.7), t - 0.7, 0.7, p=0.0, wet=0.3)
    # Zupf-Motiv (Oud-artig, trocken, etwas Hall), im Intro und in den ersten Takten, dann jedes zweite Paar
    if (intro or (b // 2) % 2 == 0) and not leise:
        mot = MOT if (b // 2) % 2 == 0 else MOT2
        if b % 2 == 0:
            for (e, d, m) in mot:
                put(I.pluck(F(m - 12), 0.42, R, dur=0.55 + 0.12 * d, bright=0.32, pos=0.22), t + e * Q / 4, 0.55, p=0.2 if e % 2 else -0.15, wet=0.35)
ir = make_ir(1.8, 21, hf=0.8)
wet = convolve_st(room, ir)[:, :N]
wm = np.mean(wet, axis=0); ws = widen(wm, None, ms=13.0, amount=0.8); wet = 0.6 * wet + 0.4 * ws
out = music + 0.3 * wet
out = lp(hp(out, 26), 12000)
out = shelf(out, 4000, -2.0, 'high')       # dunkel
out = peq(out, 1900, -5.0, 0.8)            # Senke fuer die Stimme
n0 = ns(DUR - 1.0); out[:, n0:] *= np.linspace(1, 0, N - n0)[None, :] ** 1.5
n1 = ns(0.05); out[:, :n1] *= np.linspace(0, 1, n1)[None, :]
out /= np.max(np.abs(out)) / 0.89
write_wav(A.o, out)
print(os.path.basename(A.o), round(DUR, 2), 's,', BPM, 'bpm, A-Moll, Drop auf dem ersten Schnitt bei', round(CUT, 2), 's, Impacts alle', round(2 * BAR, 2), 's')
