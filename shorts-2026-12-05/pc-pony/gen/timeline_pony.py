# Zeitplan fuer den Papercraft-Short 05.12. "Der Pony Express hält nur achtzehn Monate" (key pony): data/words.json -> data/timeline.json
# Eine Szene pro gesprochenem Satz (Szenenwechsel genau am Satzanfang, wie bei Alex), dazu die Stichwort-Zeiten (k), auf die
# in scene.js etwas aufpoppt. Gilt fuer Platzhalter-Zeiten UND fuer die echte Stimme (nach words_pony.py --asr):
# die Saetze werden ueber ihre ersten Woerter im Wortstrom gesucht, nicht ueber die Satznummer, damit ein leicht
# anders gesprochener Text nicht alles verschiebt.
# Aufruf: python3 gen/timeline_pony.py
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..'))
PRE = 2.0          # Vorlauf im Papierfilm: die Welt klappt vor dem ersten Bild hoch (wird nicht aufgenommen)
FOLGEN_DUR = 1.5   # stumme Folgen-Animation nach dem ersten Twist (enno 03.12.)
OPTIONAL = {'frage'}   # spricht enno die Frage nicht (wie am 04.12.), faellt die Szene weg (scene.js prueft SC.frage)

ZAHL = {'1860': 'achtzehnhundertsechzig', '3000': 'dreitausend', '18': 'achtzehn', '10': 'zehn', '5': 'fünf', '3': 'drei', '2': 'zwei',
        'telegraph': 'telegraf'}   # ASR schreibt Zahlen oft als Ziffern ("3.000" -> 3000)
def norm(w): w = re.sub(r'[^a-z0-9äöüß]', '', w.lower()); return ZAHL.get(w, w)

# id, Satzanfang (normalisiert), Stichwoerter (Name -> Wort im Satz; erstes Vorkommen ab Satzanfang)
SZENEN = [
    ('hook',      ['du', 'schickst'],       {'brief': 'brief', 'junge': 'junge', 'pferd': 'pferd', 'zehn': 'zehn'}),
    ('bahn',      ['denn', 'achtzehnhundertsechzig'], {'jahr': 'achtzehnhundertsechzig', 'westen': 'westen', 'eisenbahn': 'eisenbahn'}),
    ('kutsche',   ['mit', 'der'],           {'kutsche': 'kutsche', 'drei': 'drei', 'unterwegs': 'unterwegs'}),
    ('start',     ['dann', 'startet'],      {'pony': 'pony', 'express': 'express'}),
    ('reiter',    ['junge', 'leichte'],     {'reiter': 'reiter', 'dreitausend': 'dreitausend', 'missouri': 'missouri', 'kalifornien': 'kalifornien'}),
    ('wechsel',   ['alle', 'paar'],         {'stunden': 'stunden', 'springen': 'springen', 'pferd': 'pferd'}),
    ('preis',     ['aber', 'ein'],          {'brief': 'brief', 'dollar': 'dollar', 'tagesloehne': 'tageslöhne'}),
    ('draht',     ['und', 'dann'],          {'draht': 'draht', 'land': 'land'}),
    ('telegraf',  ['das', 'ist'],           {'telegraf': 'telegraf', 'strom': 'strom', 'sekunden': 'sekunden', 'tagen': 'tagen'}),
    ('ende',      ['zwei', 'tage'],         {'ende': 'ende', 'monaten': 'monaten'}),
    ('arbeitslos', ['also', 'hat'],         {'draht': 'draht', 'reiter': 'reiter', 'arbeitslos': 'arbeitslos'}),
    ('frage',     ['wärst', 'du'],          {'mitgeritten': 'mitgeritten'}),
    ('cta',       ['wie', 'es'],            {'westen': 'westen', 'podcast': 'podcast', 'link': 'link'}),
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
        for name, word in keys.items():
            j = next((j for j in range(i0, i1) if N[j] == norm(word)), None)
            if j is None: j = next((j for j in range(i0, i1) if N[j].startswith(norm(word)[:4])), None)
            k[name] = round(W[j]['s'], 3) if j is not None else None
        scenes.append({'id': sid, 'start': t0, 'k': k, 'text': ' '.join(w['w'] for w in W[i0:i1]), 'w0': i0, 'w1': i1})
    end = round(max(L['ende'], W[-1]['e'] + 0.6), 2)
    for n, s in enumerate(scenes): s['end'] = scenes[n + 1]['start'] if n + 1 < len(scenes) else end
    fol = next(s for s in scenes if s['id'] == 'draht')   # stumm direkt nach der ersten Wendung ("Aber ein Brief kostet ein Vermoegen, fuenf Dollar, ...")
    TL = {'key': 'pony', 'quelle': L.get('quelle'), 'pre': PRE, 'end': end, 'fps': 30,
          'words': [[w['s'], w['e']] for w in W], 'wordlist': W, 'scenes': scenes,
          'folgen': {'start': round(fol['start'] + 0.1, 3), 'dur': FOLGEN_DUR}}
    json.dump(TL, open(os.path.join(ROOT, 'data', 'timeline.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for s in scenes:
        print('%-12s %6.2f-%6.2f  %s' % (s['id'], s['start'], s['end'], ' '.join('%s=%s' % (a, b) for a, b in s['k'].items())))
    print('Ende %.2f s, Folgen-Animation %.2f-%.2f s' % (end, TL['folgen']['start'], TL['folgen']['start'] + FOLGEN_DUR))

if __name__ == '__main__':
    main()
