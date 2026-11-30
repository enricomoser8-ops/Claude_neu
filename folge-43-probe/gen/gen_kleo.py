# Folge 43 Kleopatra, PROBE (Einstieg + Begruessung, 0:00 bis ~2:09), 16:9, 25 fps -> jsx/build_kleo.jsx (PC) bzw. build_kleo_cloud.jsx (Mock).
# Wortzeiten aus ../cues_full.json (align43.py: ennos Aufnahme kleo01-15 gegen das Skript, Skript-Woerter mit Aufnahme-Zeiten).
# Nach "Ihr Name: Kleopatra." kommen 1,2 s Stille dazu (Skript: zwei Sekunden nur Bild und Ton) -> audio/kleo_voice.wav + alle spaeteren Zeiten +1,2 s.
# Hintergrund: Vox-Papier hell/dunkel je Szene (folge_lib.jsx schichten), keine Collagen, keine Untertitel.
# Aufruf: python3 gen/gen_kleo.py [--timeline] [--cloud] [--audio]
import json, os, re, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..'))
VA = os.path.normpath(os.path.join(ROOT, '..'))
KEY = 'kleo43'
PC_BASE = 'C:/Users/Enrico/Claude/Podcast-Folgen/Folge-43-Kleopatra/probe/'
FPS = 25
ENDE_T = 127.0            # letzter Satz der Probe: "Folgt dem Podcast." (~126,4 s)
INS_AT, INS = 48.58, 1.2  # Stille nach "Kleopatra." (Mitte der Atempause 48,02-49,14)

cues = json.load(open(os.path.join(VA, 'cues_full.json'), encoding='utf-8'))
T = []
for c in cues:
    if c['s'] > ENDE_T: break
    for w in c['words']:
        s = w['t']; e = max(w['e'], s + 0.05); sh = INS if s > INS_AT else 0.0
        T.append({'w': w['w'], 's': round(s + sh, 3), 'e': round(e + sh, 3)})
for i in range(len(T) - 1):   # ASR-Ausreisser: Wortende nie hinter dem naechsten Wortanfang
    if T[i]['e'] > T[i + 1]['s']: T[i]['e'] = T[i + 1]['s']
VOICE_END = T[-1]['e'] + 0.35
WORDS = [w['w'] for w in T]
os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True); os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
json.dump(T, open(os.path.join(ROOT, 'data', 'words.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(os.path.join(ROOT, 'data', 'text_gesprochen.txt'), 'w', encoding='utf-8').write(' '.join(WORDS))
if '--audio' in sys.argv or not os.path.exists(os.path.join(ROOT, 'audio', 'kleo_voice.wav')):
    src = os.path.join(VA, 'voice-full.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex',
                    '[0]atrim=0:%.3f,asetpts=N/SR/TB[a];anullsrc=r=48000:cl=mono,atrim=0:%.3f[s];[0]atrim=%.3f:%.3f,asetpts=N/SR/TB,afade=t=out:st=%.3f:d=0.25[b];[a][s][b]concat=n=3:v=0:a=1[o]'
                    % (INS_AT, INS, INS_AT, VOICE_END - INS, VOICE_END - INS - INS_AT - 0.25), '-map', '[o]', '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le',
                    os.path.join(ROOT, 'audio', 'kleo_voice.wav')], check=True)

def norm(w): return re.sub(r'[^a-z0-9äöüß]', '', w.lower())
def find(word, after=0):
    alts = word if isinstance(word, (list, tuple)) else [word]
    for i in range(after, len(WORDS)):
        if norm(WORDS[i]) in [norm(a) for a in alts]: return i
    raise SystemExit('Wort nicht gefunden: %s ab %d' % (word, after))
def findC(word, after=0):   # Satzanfang: Gross-/Kleinschreibung zaehlt ("Am" ist nicht "am")
    for i in range(after, len(WORDS)):
        if re.sub(r'[.,!?:]+$', '', WORDS[i]) == word: return i
    raise SystemExit('Wort nicht gefunden: %s ab %d' % (word, after))
C = findC
S = []
def sc(id, start, mode='hell', **k): S.append((id, start, mode, k))
f = find
# ---------- Szenen (Vox-Plan vox-plan-probe.md) ----------
i_wir = C('Wir'); i_es = C('Es'); i_am = C('Am'); i_neben = C('Neben'); i_am2 = C('Am', i_neben); i_er = C('Er', i_am2); i_direkt = C('Direkt')
i_was = C('Was'); i_eine = C('Eine', i_was); i_ihr = C('Ihr', i_eine); i_kleo2 = f('Kleopatra', i_ihr + 3); i_und = C('Und', i_kleo2)
i_nur = C('Nur'); i_in = C('In', i_nur); i_und2 = C('Und', i_in); i_die = C('Die', i_und2); i_aber = C('Aber', i_die); i_unterwegs = C('Unterwegs')
i_nach = f('nach', i_unterwegs); i_und3 = C('Und', i_nach); i_willk = C('Willkommen'); i_hier = C('Hier'); i_diese = C('Diese'); i_und4 = C('Und', i_diese)
i_auf = C('Auf', i_und4); i_und5 = C('Und', f('hoch'))
sc('ort', 0, alex=f('Alexandria'), stadt=f('Stadt'), kueste=f('Küste'), aeg=f('Ägyptens'))
sc('jahr', i_wir, jahr=f('Jahr', i_wir), acht=f('achtundvierzig'), christus=f('Christus', i_wir))
sc('boot', i_es, 'dunkel', dunkel=f('dunkel'), boot=f('Boot'), leise=f('leise'), ufer=f('Ufer'), palast=f('Königspalast'))
sc('apollo', i_am, 'dunkel', ruder=f('Ruder', i_am), mann=f('Mann', i_am), apollo=f('Apollodoros', i_am), gestalt=f('Gestalt'), versteckt=f('versteckt'))
sc('buendel', i_am2, 'dunkel', schnuert=f('schnürt'), buendel=f('Bündel', i_am2), zu=f('zu', i_am2 + 4))
sc('weg', i_er, schulter=f('Schulter'), tor=f('Tor'), wachen=f('Wachen'))
sc('caesar', i_direkt, palast=f('Palast', i_direkt), gaius=f('Gaius'), caesar=f('Caesar', i_direkt), maechtig=f('mächtigste'), roms=f('Roms'))
sc('frage', i_was, buendel=f('Bündel', i_was), steckt=f('steckt'))
sc('frau', i_eine, frau=f('Frau', i_eine), einund=f('einundzwanzig'), koenigin=f('Königin', i_eine), aeg=f('Ägypten', i_eine))
sc('name', i_ihr, name=f('Name'), kleo=f('Kleopatra', i_ihr))
sc('verjagt', i_kleo2, palast=f('Palast', i_kleo2), schmuggeln=f('schmuggeln'), thron=f('Thron'), verjagt=f('verjagt'))
sc('teppich', i_und, filmen=f('Filmen'), teppich=f('Teppich', i_und), heraus=f('herausrollt'))
sc('mythos', i_nur, teppich=f('Teppich', i_nur), spaeter=f('später', i_nur), dazu=f('dazu', i_nur))
sc('quelle', i_in, quelle=f('Quelle', i_in), sack=f('Sack'), bettzeug=f('Bettzeug'))
sc('bekannt', i_und2, staendig=f('ständig'), fast=C('Fast', i_und2), kennt=f('kennt', i_und2))
sc('stakkato', i_die, schoen=f('schöne'), nil=f('Nil'), caesar=f('Caesar', i_die), antonius=f('Antonius'), schlange=f('Schlange'))
sc('wahr', i_aber, wahr=f('wahr'), legende=f('Legende'), genau=f('Genau'), heute=f('heute', i_aber))
sc('actium', i_unterwegs, see=f('Seeschlacht'))
sc('augustus', i_nach, einziger=f('einziger'), mann=f('Mann', i_nach), reich=f('Reich', i_nach), herrschte=f('herrschte'))
sc('tod', i_und3, 'dunkel', tod=f('Tod', i_und3), gestritten=f('gestritten'))
sc('willkommen', i_willk, allg=f('Allgemeinwissen', i_willk), deutlich=f('deutlich'), schoen=f('Schön'), dabei=f('dabei', i_willk))
sc('angebot', i_hier, einfach=f('einfach', i_hier), verstaendlich=f('verständlich'), absolut=f('absolut'), kein=f('kein', i_hier), vorwissen=f('Vorwissen'))
sc('wunsch', i_diese, gewuenscht=f('gewünscht'), danke=f('Danke'), kommentare=f('Kommentare'))
sc('geduld', i_und4, geduld=f('Geduld'), thema=f('Thema'), lesen=f('lesen'), alle=f('alle', i_und4), vorschlaege=f('Vorschläge'))
sc('plattformen', i_auf, spotify=f('Spotify'), youtube=f('YouTube'), folgen=f('Folgen', i_auf), video=f('Video'), anderen=f('anderen', i_auf), shorts=f('Shorts'))
sc('folgen', i_und5, verpasst=f('verpasst'), folgt=f('Folgt'), podcast=f('Podcast', i_und5))
SIDS = [x[0] for x in S]

def snap(x): return round(round(x * FPS) / FPS, 4)
END = snap(VOICE_END + 1.4)   # Schluss steht nach dem letzten Wort noch ~1,4 s
scenes = []
for n, (id, st, mode, k) in enumerate(S):
    start = 0.0 if n == 0 else snap(T[st]['s'] - 0.07)
    end = END if n == len(S) - 1 else snap(T[S[n + 1][1]]['s'] - 0.07)
    kk = {name: round(T[i]['s'] - start, 3) for name, i in k.items()}
    scenes.append({'id': id, 'start': start, 'end': end, 'dur': round(end - start, 4), 'k': kk})
TLJ = {'end': END, 'fps': FPS, 'scenes': [{'id': s['id'], 'start': s['start'], 'end': s['end'], 'k': {n: round(s['start'] + v, 3) for n, v in s['k'].items()}} for s in scenes],
       'words': [[snap(w['s']), snap(w['e'])] for w in T]}
json.dump(TLJ, open(os.path.join(ROOT, 'data', 'timeline.json'), 'w'), indent=1)
if '--timeline' in sys.argv:
    for s in scenes: print('  %-12s %6.2f-%6.2f (%4.2f)  %s' % (s['id'], s['start'], s['end'], s['dur'], s['k']))
    sys.exit(0)

SCHICHT = {}
for n, (id, st, mode, k) in enumerate(S):
    SCHICHT[id] = {'mode': mode, 'drift': [[-16, -9], [14, -10], [-12, 10], [16, 8]][n % 4]}
cred = json.load(open(os.path.join(ROOT, 'archiv', 'credits.json'), encoding='utf-8'))
BILDER = json.load(open(os.path.join(ROOT, 'data', 'bilder.json')))
TITLE = 'Folge 43 Probe Einstieg (kleo43)'
D = {'title': TITLE, 'key': KEY, 'end': END, 'scenes': scenes, 'words': [], 'schicht': SCHICHT, 'bilder': BILDER,
     'alpha': {k: v['alpha'] for k, v in BILDER.items() if 'alpha' in v}, 'ki': {},
     'credits': {k: v['kurz'] for k, v in cred.items()}, 'audio': ['audio/kleo_mix.wav'],
     'logoAus': None}
for s in scenes:   # rundes Eck-Logo weg, solange die grosse Kanal-Karte steht (Szene willkommen)
    if s['id'] == 'willkommen': D['logoAus'] = s['start'] + 0.04; D['logoWieder'] = s['end']
    if s['id'] == 'folgen': D['logoFolgen'] = s['start']
base = PC_BASE if '--cloud' not in sys.argv else ROOT.replace('\\', '/') + '/'
head = ('// Folge 43 Kleopatra, PROBE Einstieg + Begruessung (key kleo43), Vox-Papier 16:9, Sticker schweben, keine Untertitel (After Effects 2023, 25 fps)\n'
        '// erzeugt von gen/gen_kleo.py, nicht von Hand aendern. Lauf ueber die Bridge: node edit-tools\\ae.mjs <diese Datei> 900000\n'
        'var BASE = %s;\nvar FPS = %d, W = 1920, H = 1080;\nvar D = %s;\n') % (json.dumps(base), FPS, json.dumps(D, ensure_ascii=False, separators=(',', ':')))
libs = ''.join(open(os.path.join(ROOT, 'jsx', fn), encoding='utf-8').read() + '\n' for fn in ('vox_lib.jsx', 'vox_plus.jsx', 'grund_lib.jsx', 'bitcoin_lib.jsx', 'hubble_lib.jsx', 'folge_lib.jsx', 'scenes_kleo.jsx', 'main_kleo.jsx'))
libs = libs.replace('var KEYP = "roosevelt ";', 'var KEYP = "kleo43 ";')
out = os.path.join(ROOT, 'jsx', 'build_kleo.jsx' if '--cloud' not in sys.argv else 'build_kleo_cloud.jsx')
open(out, 'w', encoding='utf-8').write(head + libs)
print('geschrieben:', out, '| Laenge %.2f s, %d Szenen' % (END, len(scenes)))
