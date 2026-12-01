# Ton fuer EINEN Teil der Folge 43: Ereignisse aus dem Trockenlauf -> SFX -> Musik -> Mischung (30 dB) -> audio/teilN.wav
# Aufruf: python3 ton/ton_teil.py N     (vorher: python3 gen/gen_folge.py --teil N --cloud)
# Arbeitet mit den Probe-Skripten (events_kleo.js, sfx_kleo.py, mix_kleo.py), die data/timeline.json + audio/kleo_voice.wav lesen:
# der Teil wird dafuer kurz dorthin kopiert. Ergebnis zusaetzlich in data/tN/ (sfx_events.json, mix_messung.json).
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
N = int(sys.argv[1]); D = os.path.join(ROOT, 'data', 't%d' % N)
def run(*a):
    print('>', ' '.join(a)); r = subprocess.run(a, cwd=ROOT)
    if r.returncode: sys.exit('Fehler bei ' + a[1])
shutil.copy(os.path.join(D, 'timeline.json'), os.path.join(ROOT, 'data', 'timeline.json'))
shutil.copy(os.path.join(ROOT, 'audio', 't%d_voice.wav' % N), os.path.join(ROOT, 'audio', 'kleo_voice.wav'))
run('node', 'ton/events_kleo.js', 'jsx/build_t%d_cloud.jsx' % N)
run('python3', 'ton/sicht_kleo.py', 'jsx/build_t%d_cloud.jsx' % N)   # v2: Sichtpruefung je Ton
run('python3', 'ton/striche_kleo.py', 'jsx/build_t%d_cloud.jsx' % N)   # v3b: echte Zeichenintervalle der Striche
run('python3', 'ton/sfx_kleo.py')
if N == 0: run('python3', 'ton/music_kleo.py')
else: run('python3', 'ton/music_folge.py', '--teil', str(N))
run('python3', 'ton/mix_kleo.py', '30')
shutil.move(os.path.join(ROOT, 'audio', 'kleo_mix.wav'), os.path.join(ROOT, 'audio', 'teil%d.wav' % N))
shutil.move(os.path.join(ROOT, 'audio', 'kleo_mix_ohne_sfx.wav'), os.path.join(ROOT, 'audio', 'teil%d_ohne_sfx.wav' % N))
for f in ('sfx_events.json', 'mix_messung.json', 'credits_sfx.json', 'sfx.wav', 'striche.json'): shutil.copy(os.path.join(HERE, f), os.path.join(D, f))
print('fertig: audio/teil%d.wav' % N)
