# Endmischung Papercraft-Short 08.12. "Napoleon und die Kaninchen" (kaninchen), nach mix_sirup.py.
#   Stimme: audio/kaninchen_voice.wav (von gen/words_kaninchen.py --asr: nur Stille vorn/hinten gekuerzt).
#   Musik: ton/music_kaninchen.wav, Senke 1,9 kHz (Q 0,3, -8 dB), -3 dB Ducking beim Sprechen, 16,5 LU unter der Stimme
#          (enno 02.12.: Shorts-Musik 16,5 LU unter der Stimme).
#   SFX gegen die Stimm-Spitzen (95. Perzentil der 50-ms-RMS beim Sprechen): Ding -4 dB (Alex: "-5 dB, Spitze etwa wie die
#          Stimme"), Ausloeser -8, Riser -13 (Spitze am Schnitt), Papier: 90. Perzentil der Aufklapp-Spitzen -11 dB.
#   Ende: -14 LUFS integriert, True Peak <= -1 dBTP (Limiter-Decke -1,3), 48 kHz Stereo 24 bit, so lang wie timeline end.
#   --probe: OHNE Stimme (Platzhalter-Probe): Stimm-Bezug angenommen (Stimme -14,6 LUFS, Spitzen -11,5 dBFS), Ergebnis
#            audio/probe_mix.wav, nicht auf -14 LUFS gezogen (ohne Stimme waere die Musik sonst viel zu laut).
# Aufruf: python3 ton/mix_kaninchen.py [--probe] [--mu 16.5]
import argparse, json, os, sys
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dsp import SR, read_wav, write_wav, integrated, peq, true_peak, bp
from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d
ap = argparse.ArgumentParser(); ap.add_argument('--probe', action='store_true'); ap.add_argument('--mu', type=float, default=16.5); ap.add_argument('--musik', default=None); ap.add_argument('--ohne-musik', action='store_true'); A = ap.parse_args()   # --ohne-musik: enno 05.12. (duestere Themen ohne Musik)
ROOT = os.path.join(HERE, '..')
TL = json.load(open(os.path.join(ROOT, 'data', 'timeline.json')))
N = int(round(TL['end'] * SR))
st = lambda x: x if x.shape[0] == 2 else np.vstack([x[0], x[0]])
fit = lambda x: np.pad(x, ((0, 0), (0, max(0, N - x.shape[1]))))[:, :N]
rd = lambda p: fit(st(read_wav(p)[0]))
def rms50(x):
    m = np.mean(x, axis=0) ** 2; w = int(0.05 * SR)
    return np.sqrt(np.convolve(m, np.ones(w) / w, mode='same') + 1e-12)
db = lambda a: 20 * np.log10(max(a, 1e-9))
VP = os.path.join(ROOT, 'audio', 'kaninchen_voice.wav')
speak = np.zeros(N, bool)
for s, e in TL['words']: speak[int(s * SR):int(e * SR)] = True
if A.probe:
    voice = np.zeros((2, N)); Lv = -14.6; V_REF = -11.5
else:
    if not os.path.exists(VP): sys.exit('audio/kaninchen_voice.wav fehlt: erst Stimme (README: asr -> words --asr -> timeline). Fuer die Probe: --probe')
    voice = rd(VP); Lv = integrated(voice); V_REF = db(np.percentile(rms50(voice)[speak], 95))
mus = rd(A.musik if A.musik else os.path.join(HERE, 'music_kaninchen.wav'))
# --- Musik: Pocket + Ducking + Pegel ---
mus = np.vstack([peq(mus[0], 1900, -8.0, 0.3), peq(mus[1], 1900, -8.0, 0.3)])
ctrl = 1000; act = np.zeros(int(N / SR * ctrl) + 2)
for s, e in TL['words']: act[max(0, int((s - 0.08) * ctrl)): int((e + 0.1) * ctrl)] = 1
env = np.zeros_like(act); v = 0.0
for i, a in enumerate(act): v += (a - v) * (0.014 if a > v else 0.0022); env[i] = v
envN = np.interp(np.arange(N) / SR, np.arange(len(env)) / ctrl, env)
mus = mus * (10 ** (-3.0 * envN / 20))[None, :]
mus = mus * 10 ** ((Lv - A.mu - integrated(mus)) / 20)
if A.ohne_musik: mus = np.zeros_like(mus)
# --- SFX-Stems gegen die Stimm-Spitzen ---
SE = json.load(open(os.path.join(HERE, 'sfx_events.json')))['events']
sfx = np.zeros((2, N)); rep_sfx = {}
for e in SE:
    if e['name'] == 'papier':
        pp = os.path.join(HERE, 'paper_stem.wav')
        if not os.path.exists(pp): continue
        x = rd(pp); pe = json.load(open(os.path.join(HERE, 'paper_events.json'))); r = rms50(x)
        pk = [db(r[int(max(0, ev['t']) * SR): int((ev['t'] + 0.4) * SR)].max()) for ev in pe if ev['t'] < TL['end'] - 0.1]
        ref = np.percentile(pk, 90) if pk else -30
    else:
        x = rd(os.path.join(HERE, 'stem_%s.wav' % e['name'])); ref = db(rms50(x).max())
    g = V_REF + e['db'] - ref; sfx += x * 10 ** (g / 20); rep_sfx[e['name']] = round(e['db'], 1)
# Sprachband-Tasche auf den SFX beim Sprechen (1-4 kHz bis -6 dB)
sb = np.vstack([bp(sfx[0], 1000, 4000), bp(sfx[1], 1000, 4000)])
sfx = (sfx - sb) + sb * (10 ** (-6.0 * envN / 20))[None, :]
mix = voice + mus + sfx
def limit(x, ceil_db=-1.5):   # -1.5 im WAV, damit nach AAC (Ueberschwinger ~0,1-0,2 dB) hoechstens -1,3 dBTP bleiben
    ceil = 10 ** (ceil_db / 20)
    up = np.abs(resample_poly(x, 4, 1, axis=-1)).max(axis=0)
    env = up[:4 * x.shape[1]].reshape(-1, 4).max(axis=1)
    gg = np.minimum(1.0, ceil / np.maximum(env, 1e-9)); gg = minimum_filter1d(gg, size=int(0.005 * SR) * 2 + 1)
    rel = np.exp(-1 / (0.06 * SR)); out = np.empty_like(gg); v = 1.0
    for i in range(len(gg)):
        v = gg[i] if gg[i] < v else gg[i] + (v - gg[i]) * rel
        out[i] = v
    k = int(0.002 * SR); sm = np.convolve(out, np.ones(k) / k, mode='same')
    return x * np.minimum(out, sm)[None, :]
if not A.probe:
    for it in range(8):
        mix *= 10 ** ((-14.0 - integrated(mix)) / 20); mix = limit(mix)
        if abs(integrated(mix) + 14.0) < 0.1 and true_peak(mix) <= -1.25: break
else:
    mix = limit(mix)
out = os.path.join(ROOT, 'audio', 'probe_mix.wav' if A.probe else 'kaninchen_mix.wav'); os.makedirs(os.path.dirname(out), exist_ok=True)
write_wav(out, mix)
rep = dict(datei=os.path.relpath(out, ROOT), probe_ohne_stimme=A.probe, lufs=round(integrated(mix), 2), true_peak_dbtp=round(true_peak(mix), 2), dauer_s=N / SR,
           musik_unter_stimme_lu_soll=A.mu, musik_lufs=round(integrated(mus), 1), stimme_lufs=round(Lv, 1), stimme_spitzen_dbfs=round(V_REF, 1), sfx_unter_stimm_spitzen_db=rep_sfx)
json.dump(rep, open(os.path.join(HERE, 'mix_messung%s.json' % ('_probe' if A.probe else '')), 'w'), indent=1)
print(json.dumps(rep, ensure_ascii=False))
