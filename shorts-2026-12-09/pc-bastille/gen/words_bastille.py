# Wortzeiten fuer den Short 09.12. "Die Bastille und die sieben Gefangenen" (key bastille) -> data/words.json [{w, s, e}] + data/text_gesprochen.txt
# Zwei Wege:
#   python3 gen/words_bastille.py            PLATZHALTER (noch keine Stimme): Zeiten aus dem Sprechblock in ../skripte.md,
#                                          ~3,6 Woerter/s (enno 26.11.: ultra schnell, 35-40 s) (laengere Woerter dauern laenger), [short pause] = 0,35 s, [pause] = 0,7 s,
#                                          Satzende ohne Extra-Pause.
#   python3 gen/words_bastille.py --asr [stimme]  ECHTE STIMME ("Audio da"): ../audio-bastille/voice.mp3 (oder [stimme]) + data/words_whisper.json
#                                          (vorher python3 gen/asr_bastille.py [stimme]: faster-whisper small, Wortzeiten) -> audio/bastille_voice.wav (Stille vorn/hinten weg)
#                                          und Abgleich Whisper <-> Skript (difflib), Luecken interpoliert.
# Danach immer: python3 gen/timeline_bastille.py (Szenenzeiten kommen NUR aus data/words.json).
import json, os, re, sys, difflib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..'))
# Skript: ../skripte.md (Tagesordner tage/2026-12-09, Abschnitt "(key bastille)"), sonst der geteilte Ordner, sonst data/sprechblock.txt (Kopie,
# wird bei jedem Lauf mit gefundenem Skript neu abgelegt)
SKRIPTE = [os.path.join(ROOT, '..', 'skripte.md'), '/mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/skripte.md']
SKRIPT = next((p for p in SKRIPTE if os.path.exists(p)), None)
WPS, P_KURZ, P_LANG, SATZ = 3.6, 0.35, 0.7, 0.0   # enno 26.11.: ultra schnell (35-40 s), keine Pausen-Tags, keine Satzpausen

def sprechblock():
    if SKRIPT:
        md = open(SKRIPT, encoding='utf-8').read()
        if '(key bastille)' in md:
            i = md.index('(key bastille)'); a = md.index('```', i) + 3; b = md.index('```', a)   # erster Codeblock nach der Ueberschrift = ElevenLabs-Block
            block = md[a:b].strip()
            open(os.path.join(ROOT, 'data', 'sprechblock.txt'), 'w', encoding='utf-8').write(block + '\n')   # Kopie fuer ennos PC / ohne Skript
            return block
    return open(os.path.join(ROOT, 'data', 'sprechblock.txt'), encoding='utf-8').read().strip()

def tokens(block):
    """Woerter mit Pausen-Markern: [short pause] / [pause]; Regie-Tags wie [calm, ...] fallen weg"""
    out = []
    for m in re.finditer(r'\[([^\]]+)\]|(\S+)', block):
        if m.group(1) is not None:
            tag = m.group(1).strip().lower()
            if tag == 'short pause': out.append(('P', P_KURZ))
            elif tag == 'pause': out.append(('P', P_LANG))
        else: out.append(('W', m.group(2)))
    return out

def norm(w): return re.sub(r'[^a-z0-9äöüß]', '', w.lower())

def platzhalter():
    T = tokens(sprechblock()); W = [t[1] for t in T if t[0] == 'W']
    # Laengen-Gewicht: Silben grob ueber Vokalgruppen, mindestens 1; Mittel ergibt genau 2,6 Woerter/s
    syl = [max(1, len(re.findall(r'[aeiouäöüy]+', norm(w)))) for w in W]
    g = [0.55 + 0.45 * s for s in syl]; k = (len(W) / WPS) / sum(g)
    t = 0.12; words = []; wi = 0
    for typ, v in T:
        if typ == 'P': t += v; continue
        d = g[wi] * k; s = t; e = t + d * 0.9
        words.append({'w': v, 's': round(s, 3), 'e': round(e, 3)}); t += d
        if re.search(r'[.?!]$', v): t += SATZ
        wi += 1
    return W, words, t + 0.3

def asr():
    import numpy as np
    SR = 48000; i = sys.argv.index('--asr')
    src = os.path.abspath(sys.argv[i + 1]) if len(sys.argv) > i + 1 else os.path.join(ROOT, '..', 'audio-bastille', 'voice.mp3')   # gleiche Datei wie bei asr_bastille.py
    W = [t[1] for t in tokens(sprechblock()) if t[0] == 'W']
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); mono = x.mean(1); fr = SR // 100
    db = np.array([20 * np.log10(np.sqrt(np.mean(mono[i:i + fr] ** 2)) + 1e-9) for i in range(0, len(mono) - fr, fr)])
    v = np.where(db > -45)[0]
    a = max(0, int((v[0] / 100 - 0.02) * SR)); b = min(len(x), int((v[-1] / 100 + 0.26) * SR)); OFF = a / SR
    out = x[a:b].copy(); n = int(0.01 * SR); out[-n:] *= np.linspace(1, 0, n)[:, None]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le',
                    os.path.join(ROOT, 'audio', 'bastille_voice.wav')], input=out.astype(np.float32).tobytes(), check=True)
    dur = len(out) / SR
    wj = os.path.join(ROOT, 'data', 'words_whisper.json')   # von gen/asr_bastille.py
    if not os.path.exists(wj): wj = os.path.join(ROOT, '..', 'audio-bastille', 'words_whisper.json')
    ASR = json.load(open(wj, encoding='utf-8'))
    # enno 25.11.: der GESPROCHENE Text zaehlt (er hat den Text leicht veraendert) -> Woerter + Zeiten direkt aus der ASR,
    # nur Ziffern-Splitter zusammengefuegt ("300 .000" -> "300.000"). Abweichungen zum Skript nur als Bericht (data/text_abweichungen.json).
    # 09.12.: Woerter, die Whisper verschmelzen koennte (Vergleich ohne Gross/Klein): "gar nicht", "gerade mal", "Stein fuer Stein", "bis heute"
    SPLIT = {'garnicht': ['gar', 'nicht'], 'gerademal': ['gerade', 'mal'], 'grademal': ['gerade', 'mal'], 'gradmal': ['gerade', 'mal'],
             'steinfürstein': ['Stein', 'für', 'Stein'], 'bisheute': ['bis', 'heute'], 'nurnoch': ['nur', 'noch']}
    # ... und umgekehrt: Woerter, die Whisper auseinanderreissen koennte -> zusammenfuegen (Zeiten vom ersten bis zum letzten Teil)
    JOIN = {('mit', 'gestürmt'): 'mitgestürmt', ('national', 'feiertag'): 'Nationalfeiertag', ('schieß', 'pulver'): 'Schießpulver', ('schiess', 'pulver'): 'Schießpulver'}
    W2 = []
    for w in ASR:
        t = w['w'].strip()
        if not t: continue
        if W2 and re.match(r'^[.,]\d', t) and re.search(r'\d$', W2[-1]['w']):
            W2[-1]['w'] += t; W2[-1]['e'] = w['e']; continue
        if W2 and re.match(r'^-\w', t):   # 26.11.: ASR trennt "Jumbo -Jets" -> zusammenfuegen
            W2[-1]['w'] += t[1:]; W2[-1]['e'] = w['e']; continue
        if W2 and (W2[-1]['w'].lower().rstrip('-'), t.rstrip('.,?!').lower()) in JOIN:   # 09.12.: zerrissenes Wort zusammenfuegen
            W2[-1]['w'] = JOIN[(W2[-1]['w'].lower().rstrip('-'), t.rstrip('.,?!').lower())] + t[len(t.rstrip('.,?!')):]; W2[-1]['e'] = w['e']; continue
        if t.rstrip('.,?!').lower() in SPLIT:   # 08.12.: ASR hat Woerter verschmolzen ("Pharaoramsystem" = Pharao Ramses dem) -> nach Buchstaben aufteilen
            teile = SPLIT[t.rstrip('.,?!').lower()]; n = sum(len(x) for x in teile); t0 = w['s']
            for x in teile:
                t1 = t0 + (w['e'] - w['s']) * len(x) / n; W2.append({'w': x, 's': round(t0, 3), 'e': round(t1, 3)}); t0 = t1
            continue
        W2.append({'w': t, 's': w['s'], 'e': w['e']})
    words = [{'w': w['w'], 's': round(max(0, w['s'] - OFF), 3), 'e': round(max(w['e'] - OFF, w['s'] - OFF + 0.05), 3)} for w in W2]
    # 03.12.: Whisper legt Wortanfaenge nach Pausen oft zu frueh (in die Stille, z. B. "Caesar" 0,4 s vor dem Einsatz):
    # Anfang auf den ersten 10-ms-Block ueber -42 dBFS schieben (hoechstens bis 0,1 s vor das Wortende)
    mo = out.mean(1); blk = SR // 100
    lev = np.array([20 * np.log10(np.sqrt(np.mean(mo[i:i + blk] ** 2)) + 1e-9) for i in range(0, len(mo) - blk, blk)])
    for w in words:
        i0, i1 = int(w['s'] * 100), min(len(lev), int(max(w['s'] + 0.05, w['e'] - 0.1) * 100))
        j = next((j for j in range(i0, i1) if lev[j] < -50), None)          # Stille im Wortanfang (Rest vom vorigen Wort davor)
        if j is not None and j - i0 < 30 and all(v < -50 for v in lev[j:j + 8]):   # echte Pause (>= 80 ms), nicht nur ein leiser Laut
            k = next((k for k in range(j, i1) if lev[k] >= -46), None)
            if k is not None and k > i0 + 2: w['s'] = round(k / 100 - 0.02, 3)
    SP = [w['w'] for w in words]
    A = [norm(w) for w in W]; B = [norm(w) for w in SP]
    diff = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if tag != 'equal': diff.append({'art': tag, 'skript': ' '.join(W[i1:i2]), 'gesprochen': ' '.join(SP[j1:j2]), 'zeit': words[min(j1, len(words) - 1)]['s']})
    json.dump(diff, open(os.path.join(ROOT, 'data', 'text_abweichungen.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('Abweichungen Skript -> gesprochen:'); [print('  %-8s %6.2f s  "%s" -> "%s"' % (d['art'], d['zeit'], d['skript'], d['gesprochen'])) for d in diff]
    # 26.11.: stimmen Wortzahl und Woerter (bis auf Jahreszahlen/Gross-Klein/Satzzeichen) ueberein, Skript-Schreibweise uebernehmen
    # (Untertitel + Anker sauber), Jahreszahlen als Ziffern wie in der ASR.
    # 02.12.: enno hat den Mitte-Aufruf beim Sprechen verschoben -> nicht positionsweise, sondern per difflib angleichen:
    # gleiche/ersetzte Bloecke gleicher Laenge -> Skript-Schreibweise (Ziffern der ASR bleiben), eingefuegte Woerter
    # -> Skript-Wort aus einem geloeschten Block mit gleicher Normalform (verschobener Satz), sonst ASR-Wort.
    ops = difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes()
    pool = [(i, W[i]) for tag, i1, i2, j1, j2 in ops if tag in ('delete', 'replace') and (i2 - i1) != (j2 - j1) for i in range(i1, i2)]
    Wn = list(SP)
    def nimm(a, b): return b if (re.search(r'\d', b) and not re.search(r'\d', a)) else a
    for tag, i1, i2, j1, j2 in ops:
        if tag in ('equal', 'replace') and (i2 - i1) == (j2 - j1):
            for k in range(j2 - j1): Wn[j1 + k] = nimm(W[i1 + k], SP[j1 + k])
        elif tag in ('insert', 'replace'):
            for j in range(j1, j2):
                for n, (i, a) in enumerate(pool):
                    if norm(a) == B[j]: Wn[j] = a; pool.pop(n); break
    for w, a in zip(words, Wn): w['w'] = a
    KORR = {'Bastiele': 'Bastille', 'Bastije': 'Bastille', 'Bastiye': 'Bastille', 'Bastij': 'Bastille', 'Bastil': 'Bastille', 'Bastill': 'Bastille', 'Bastile': 'Bastille',
            'Bastilje': 'Bastille', 'Bastilie': 'Bastille', 'Bastiller': 'Bastille', 'Bastiel': 'Bastille', 'Bastie': 'Bastille', 'Bastiä': 'Bastille',
            'Schiesspulver': 'Schießpulver', 'Schießpulfer': 'Schießpulver', 'Komandant': 'Kommandant', 'Kommandat': 'Kommandant', 'Kommandand': 'Kommandant',
            'Pariss': 'Paris', 'Pari': 'Paris', 'gefelscht': 'gefälscht', 'gefällscht': 'gefälscht', 'National-Feiertag': 'Nationalfeiertag', 'NationalFeiertag': 'Nationalfeiertag',
            'Nationalfeiertage': 'Nationalfeiertag', 'mitgestürmd': 'mitgestürmt', 'Frankreich\'s': 'Frankreichs'}   # ASR-Schreibweisen der Namen und schwierigen Woerter
    for w in words:
        core = w['w'].rstrip('.,?!'); w['w'] = KORR.get(core, core) + w['w'][len(core):]
    Wn = [w['w'] for w in words]
    SP = Wn; print('Skript-Schreibweise per Abgleich uebernommen (%d Woerter)' % len(SP))
    W = SP
    return W, words, dur

if __name__ == '__main__':
    W, words, ende = asr() if '--asr' in sys.argv else platzhalter()
    open(os.path.join(ROOT, 'data', 'text_gesprochen.txt'), 'w', encoding='utf-8').write(' '.join(W) + '\n')
    json.dump(words, open(os.path.join(ROOT, 'data', 'words.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump({'ende': round(ende, 2), 'quelle': 'ASR (Stimme)' if '--asr' in sys.argv else 'PLATZHALTER %.1f Woerter/s' % WPS},
              open(os.path.join(ROOT, 'data', 'laenge.json'), 'w'), indent=1)
    print('%s: %d Woerter, Ende %.2f s' % ('ASR' if '--asr' in sys.argv else 'Platzhalter', len(W), ende))
