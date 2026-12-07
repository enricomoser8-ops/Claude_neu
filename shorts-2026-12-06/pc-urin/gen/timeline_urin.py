# Zeitplan fuer den Papercraft-Short 06.12. "Der Kaiser und die Urin-Steuer" (key urin): data/words.json -> data/timeline.json
# Eine Szene pro gesprochenem Satz (Szenenwechsel genau am Satzanfang, wie bei Alex), dazu die Stichwort-Zeiten (k), auf die
# in scene.js etwas aufpoppt. Gilt fuer Platzhalter-Zeiten UND fuer die echte Stimme (nach words_urin.py --asr):
# die Saetze werden ueber ihre ersten Woerter im Wortstrom gesucht, nicht ueber die Satznummer, damit ein leicht
# anders gesprochener Text nicht alles verschiebt.
# Aufruf: python3 gen/timeline_urin.py
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..'))
PRE = 2.0          # Vorlauf im Papierfilm: die Welt klappt vor dem ersten Bild hoch (wird nicht aufgenommen)
FOLGEN_DUR = 1.5   # stumme Folgen-Animation nach dem ersten Twist (enno 03.12.)
OPTIONAL = {'frage'}   # laesst enno die Frage weg, faellt die Szene weg (scene.js prueft SC.frage)

def norm(w): return re.sub(r'[^a-z0-9äöüß]', '', w.lower())

# id, Satzanfang (normalisiert), Stichwoerter (Name -> Wort im Satz; erstes Vorkommen ab Satzanfang)
SZENEN = [
    ('hook',       ['du', 'wusstest'],       {'kaiser': 'kaiser', 'urin': 'urin', 'geld': 'geld'}),
    ('wert',       ['denn', 'urin'],         {'rom': 'rom', 'wertvoll': 'wertvoll'}),
    ('waescher',   ['die', 'wäscher'],       {'waescher': 'wäscher', 'bottichen': 'bottichen', 'loest': 'löst'}),
    ('toepfe',     ['gesammelt', 'wurde'],   {'toepfen': 'töpfen', 'strasse': 'straße'}),
    ('kaiser',     ['dann', 'kommt'],        {'vespasian': 'vespasian', 'macht': 'macht', 'siebzig': 'siebzig|70'}),
    ('kasse',      ['nach', 'einem'],        {'buergerkrieg': 'bürgerkrieg', 'staatskasse': 'staatskasse', 'leer': 'leer'}),
    ('steuer',     ['also', 'verlangt'],     {'steuer': 'steuer', 'urin': 'urin'}),
    ('titus',      ['aber', 'sein'],         {'titus': 'titus', 'eklig': 'eklig'}),
    ('muenze',     ['vespasian', 'hält'],    {'muenze': 'münze', 'nase': 'nase', 'riecht': 'riecht'}),
    ('nein',       ['titus', 'sagt'],        {'nein': 'nein'}),
    ('antwort',    ['und', 'der'],           {'kaiser': 'kaiser', 'dabei': 'dabei', 'urin': 'urin'}),
    ('spruch',     ['daher', 'kommt'],       {'spruch': 'spruch', 'geld': 'geld', 'heute': 'heute'}),
    ('frankreich', ['und', 'in'],            {'frankreich': 'frankreich', 'pissoirs': 'pissoirs', 'ihm': 'ihm'}),
    ('frage',      ['würdest', 'du'],        {'fuer': 'für', 'steuer': 'steuer', 'zahlen': 'zahlen'}),
    ('cta',        ['wie', 'das'],           {'rom': 'rom', 'podcast': 'podcast|uns', 'link': 'link'}),
]

def main():
    W = json.load(open(os.path.join(ROOT, 'data', 'words.json'), encoding='utf-8'))
    L = json.load(open(os.path.join(ROOT, 'data', 'laenge.json')))
    N = [norm(w['w']) for w in W]
    starts, pos, szenen = [], 0, []
    for sid, anf, keys in SZENEN:
        hit = None
        for i in range(pos, len(N) - 1):
            if N[i] == anf[0] and N[i + 1] == anf[1]: hit = i; break
        if hit is None:   # Satzanfang anders gesprochen: nur das erste Wort
            hit = next((i for i in range(pos, len(N)) if N[i] == anf[0]), None)
        if hit is None and sid in OPTIONAL:
            print('Satz nicht gesprochen, Szene faellt weg: %s (%s ...)' % (sid, ' '.join(anf))); continue
        if hit is None: sys.exit('Satzanfang nicht gefunden: %s %s (ab Wort %d). Skript und gesprochener Text weichen zu stark ab.' % (sid, ' '.join(anf), pos))
        starts.append(hit); pos = hit + 1; szenen.append((sid, anf, keys))
    scenes = []
    for n, (sid, anf, keys) in enumerate(szenen):
        i0 = starts[n]; i1 = starts[n + 1] if n + 1 < len(szenen) else len(W)
        t0 = 0.0 if n == 0 else round(W[i0]['s'] - 0.03, 3)
        k = {}
        for name, words in keys.items():   # 'siebzig|70': Alternativen (ASR schreibt Zahlen oft als Ziffern)
            j = None
            for word in words.split('|'):
                if j is None: j = next((j for j in range(i0, i1) if N[j] == norm(word)), None)
            for word in words.split('|'):
                if j is None and len(norm(word)) >= 4: j = next((j for j in range(i0, i1) if N[j].startswith(norm(word)[:4])), None)
            k[name] = round(W[j]['s'], 3) if j is not None else None
        scenes.append({'id': sid, 'start': t0, 'k': k, 'text': ' '.join(w['w'] for w in W[i0:i1]), 'w0': i0, 'w1': i1})
    end = round(max(L['ende'], W[-1]['e'] + 0.6), 2)
    for n, s in enumerate(scenes): s['end'] = scenes[n + 1]['start'] if n + 1 < len(scenes) else end
    fol = next(s for s in scenes if s['id'] == 'muenze')   # stumm direkt nach der ersten Wendung ("Aber sein eigener Sohn Titus findet das eklig.")
    TL = {'key': 'urin', 'quelle': L.get('quelle'), 'pre': PRE, 'end': end, 'fps': 30,
          'words': [[w['s'], w['e']] for w in W], 'wordlist': W, 'scenes': scenes,
          'folgen': {'start': round(fol['start'] + 0.1, 3), 'dur': FOLGEN_DUR}}
    json.dump(TL, open(os.path.join(ROOT, 'data', 'timeline.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for s in scenes:
        print('%-12s %6.2f-%6.2f  %s' % (s['id'], s['start'], s['end'], ' '.join('%s=%s' % (a, b) for a, b in s['k'].items())))
    print('Ende %.2f s, Folgen-Animation %.2f-%.2f s' % (end, TL['folgen']['start'], TL['folgen']['start'] + FOLGEN_DUR))

if __name__ == '__main__':
    main()
