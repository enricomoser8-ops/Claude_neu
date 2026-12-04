# Papercraft-Short 04.12.2026: Kleopatra im Sack (key `kleosack`, Short zur Folge 43)

Ganz in der Cloud gebaut: Papierwelt mit dem papercraft-Skill (xikhar/papercraft, Commit 30e9aaf, geprüft: `podcast/tools/papercraft/PRUEFUNG.md`),
gerendert mit Playwright/Chromium auf der festen Uhr des Skills (bildgenau), Untertitel/Logo/Folgen-Animation mit ffmpeg,
Ton (Ding, Riser, Auslöser, Papier, eigene Musik) mit Python. Skript: `../skripte.md`.

## Nach ennos Aufnahme: 5 Befehle

Stimme als `../audio-kleosack/voice.mp3` ablegen (oder Pfad als Argument), dann im Ordner `pc-kleosack/`:

```bash
python3 gen/asr_kleosack.py ../audio-kleosack/voice.mp3                 # 1 ASR: faster-whisper small -> data/words_whisper.json
python3 gen/words_kleosack.py --asr ../audio-kleosack/voice.mp3 && python3 gen/timeline_kleosack.py   # 2 Wortzeiten + Abgleich mit dem Skript, Szenen an den Satzanfängen
python3 gen/render_kleosack.py                                           # 3 Papierfilm out/film.mp4 + Papiergeräusche ton/paper.wav (ohne earshot-venv starten)
source /home/claude/earshot/env.sh && python3 ton/music_kleosack.py && python3 ton/sfx_kleosack.py && python3 ton/mix_kleosack.py   # 4 Ton: Musik, SFX, Mix (-14 LUFS)
python3 gen/compose_kleosack.py && python3 gen/kontaktblatt_kleosack.py out/kleosack_final.mp4         # 5 Untertitel, Logo, Folgen-Animation, Ton drauf -> out/kleosack_final.mp4
```

Danach ansehen (watch-video, Kontaktblatt) und den Mix mit earshot prüfen (`earshot timeline audio/kleosack_mix.wav --video out/kleosack_final.mp4`).

**Probe ohne Stimme** (Platzhalter-Zeiten, 3,6 Wörter/s): `python3 gen/words_kleosack.py && python3 gen/timeline_kleosack.py`, dann 3 und 4 mit `python3 ton/mix_kleosack.py --probe`, dann `python3 gen/compose_kleosack.py --probe` -> `out/probe_platzhalter.mp4`.

## Einrichten in einer neuen Cloud-Sitzung

```bash
mkdir -p ~/.claude/skills && cp -r /mnt/project-files/podcast/tools/papercraft/skills/papercraft ~/.claude/skills/
pip install playwright==1.63.0        # passt zum vorinstallierten Chromium (/opt/pw-browsers); NICHT "playwright install"
bash /mnt/project-files/podcast/tools/earshot/setup_earshot.sh          # nur falls /home/claude/earshot fehlt
```
faster-whisper, numpy, scipy, Pillow und ffmpeg sind im Container schon da.

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | die Papierwelt (Alexandria) und die Choreografie; liest **alle Zeiten aus `data/timeline.json`**, nichts ist von Hand eingetragen |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill (Template popup-3d) |
| `gen/words_kleosack.py` | Platzhalter-Zeiten (3,6 Wörter/s) oder `--asr`: Stimme schneiden, ASR mit dem Skript abgleichen |
| `gen/timeline_kleosack.py` | eine Szene pro Satz (gefunden über die ersten Wörter), Stichwort-Zeiten `k` für das Aufpoppen, Folgen-Animation |
| `gen/render_kleosack.py` | eigene SwiftShader-Aufnahme (capture.py wurde in der Cloud bei 1080x1920 nicht fertig): `out/film.mp4` (ab 2 s Vorlauf, in dem die Welt hochklappt) + `ton/paper.wav`. Cloud: ~3 s/Bild, ganzer Film ~68 min. `--von N --bis M` rendert nur die Bilder [N, M) neu (an Szenenschnitten) und setzt sie in den Film ein; `gen/standbilder_kleosack.py 9.5 23.5 …` macht schnelle Standbilder zum Prüfen |
| `gen/compose_kleosack.py` | 0,3-s-Zoom-Unschärfe am Anfang, Untertitel (ein Wort, Mitte, hüpft, kurz türkis), Logo oben links, Folgen-Animation, Ton |
| `ton/music_kleosack.py` | eigene Musik: dunkler Trap, 90 bpm, A-Moll (harmonisch), Sub-Bass, Drop auf dem ersten Schnitt, Impact alle 5,3 s, keine Hi-Hats |
| `ton/sfx_kleosack.py` | earshot-Bank: Ding (notify/m4 auf E5) auf dem ersten Wort, Riser (riser/tension) bis zum ersten Schnitt, Auslöser (shutter/dslr) auf dem Schnitt |
| `ton/mix_kleosack.py` | Musik 16,5 LU unter der Stimme, SFX gegen die Stimm-Spitzen, -14 LUFS, TP -1,3 |

## Szenen (ein Bild pro Satz, harter Schnitt am Satzanfang)

hook (Kleopatra schaut aus dem Sack, Caesar davor, 0,3-s-Reinzoom) · bruder (am Palasttor: Bruder + 2 Berater poppen auf, sie fliegt raus, das Tor schlägt zu) ·
flucht (sie rennt die Straße runter) · caesar (römische Galeeren laufen ein, Caesar am Kai, Adler-Standarte) · einzug (Caesar und Legionäre ziehen in den Palast, SPQR-Banner) ·
thron (Caesar zwischen Bruder und Kleopatra, Krone über dem Thron) · soldaten (die Stadt füllt sich mit Speerträgern) · sehen (sie versteckt sich, Wachen schauen sich um; Folgen-Animation) ·
boot (Abend: kleines Ruderboot über den Hafen, Pharos im Hintergrund) · diener (Diener trägt den Bettdeckensack am Tor vorbei) · raus (sie klettert aus dem Sack, tritt vor ihn) ·
beeindruckt (rundes Schild mit "!" über Caesar, er stellt sich neben sie) · teppich (der berühmte Teppich, rundes "?"-Schild) · erfunden (Schild "erst viel später erfunden") · keinteppich (rotes X) ·
frage (offener Sack + rundes "?"-Schild) · cta (Kleopatra und Caesar poppen auf ihren Namen auf, Podcast-Logo, Schild "Link in der Bio").

Gesprochen (Aufnahme 03.12.) weicht vom Skript ab: ohne "Ein Sack.", Schluss "Wer Kleopatra und Caesar wirklich waren, hörst du in unserem Podcast. Link in der Bio." (keine Schlangen-Zeile). `timeline_kleosack.py` sucht die Sätze über ihre ersten Wörter, `words_kleosack.py --asr` korrigiert ASR-Namen (Cleopatra -> Kleopatra) und schiebt Wortanfänge, die Whisper in eine Pause legt, auf den Einsatz.

## Runde 2 (enno 04.12.): seine Sounds
enno wollte GENAU die Sounds aus Alex' Video: Ding, Riser, erster Kamera-Auslöser und als Musik "Golden Brown (slowed)" von Anfang an.
Dateien: `ton/enno/` (Kopie in `shorts-wissen/sounds-enno/`). Statt Schritt 4:
`python3 ton/sfx_enno.py && python3 ton/mix_kleosack.py --musik ton/music_enno.wav`, dann Ton ins fertige Video legen
(`ffmpeg -i out/kleosack_final.mp4 -i audio/kleosack_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k`). Papiergeräusche aus dem Skill bleiben.
