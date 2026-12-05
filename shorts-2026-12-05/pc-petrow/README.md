# Papercraft-Short 05.12.2026: Stanislaw Petrow glaubt dem Computer nicht (key `petrow`, Short zur Folge "Kalter Krieg")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Skript: `data/skripte.md` (Kopie von `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-05/skripte.md`, Abschnitt 3,
"(key petrow)"; der ElevenLabs-Block ist der gesprochene Text). Ändert sich das Skript, die Kopie neu ziehen.

## Stand 05.12. vormittags (MIT Stimme)

- Stimme da (55,5 s): ASR, words --asr, timeline -> 16 Szenen, Film 55,75 s, Folgen-Animation 33,70-35,20 s (Petrow steht darüber).
- enno 05.12.: nicht alles klappt hoch. Kulisse und Hauptfigur stehen beim Schnitt schon (pre / null), nur 1-2 neue Dinge pro
  Einstellung poppen auf ihrem Wort: 27 Papiergeräusche statt 39.
- Nacht-Licht eigene Stimmung `nightb` (blaugrau statt lila Wand).
- Ton fertig: `audio/petrow_mix.wav` -14,0 LUFS, True Peak -1,5 dBTP; Auslöser auf aufgabe, alarm, fehler, aerger.
- ACHTUNG: in der Stimme fehlt das letzte Wort "Bio" (endet bei "Link in der", ElevenLabs hat abgeschnitten).
- Offen: nur noch PC-Film (Schritt 2) und compose (Schritt 3).

## Stand (Vorbereitung 04.12. abends, noch OHNE Stimme)

- Platzhalter-Zeiten (3,6 Wörter/s, 148 Wörter, 41,8 s) -> `data/words.json` -> `data/timeline.json` (16 Szenen).
- Standbilder geprüft: `out/kontaktblatt_stills.jpg` (2 Bilder pro Szene, Randprüfung ohne Treffer).
- Ton vorbereitet: Papiergeräusche, ennos Sounds (`ton/enno/` = Kopie von `shorts-wissen/sounds-enno`), Probe-Mix ohne Stimme
  (`audio/probe_mix.wav`, Musik 3 LU unter der angenommenen Stimme).
- KEIN Film gerendert. Wenn die Stimme da ist, bleiben nur die Schritte unten.

## Wenn die Stimme da ist (Reihenfolge)

Stimme ablegen als `shorts-2026-12-05/audio-petrow/voice.mp3` (oder den Pfad bei asr/words angeben).

### 1. Cloud: Stimme -> Zeitplan -> Ton

```bash
cd shorts-2026-12-05/pc-petrow
python3 gen/asr_petrow.py ../audio-petrow/voice.mp3                          # faster-whisper small -> data/words_whisper.json
python3 gen/words_petrow.py --asr ../audio-petrow/voice.mp3                  # Abgleich mit dem Skript -> data/words.json, audio/petrow_voice.wav
python3 gen/timeline_petrow.py                                               # eine Szene pro Satz -> data/timeline.json
python3 gen/kontakt_stills_petrow.py                                         # optional: Standbilder + Randprüfung ("RAND ..." = angeschnitten)
python3 gen/render_petrow.py --nur-ton                                       # nur Papiergeräusche -> ton/paper.wav (Sekunden)
python3 ton/sfx_enno.py && python3 ton/mix_petrow.py --musik ton/music_enno.wav --mu 3   # -> audio/petrow_mix.wav
```

Die Namen korrigiert `words_petrow.py` (KORR: Petrov/Petroff -> Petrow, Stanislav -> Stanislaw). "1983" darf als Ziffern kommen: die
Szene `bunker` hängt dann nur am ersten Wort "Denn". Fehlt die Frage "Hättest du dem Computer geglaubt?", fällt die Szene `frage` weg.

### 2. ennos PC (Windows): Papierfilm rendern

Dateien auf den PC (device_commit_files, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-05\pc-petrow\`), NACH Schritt 1,
damit die echte `data/timeline.json` mitgeht:

```
index.html
scene.js
harness.js
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
data/timeline.json
data/logo-ecke.png
gen/render_petrow.py
out/.keep
ton/.keep
```
(`out/.keep` und `ton/.keep` nur, damit die Ordner `out\` und `ton\` existieren: das Render-Skript legt sie nicht an.)

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-05\pc-petrow
python gen\render_petrow.py --nur-film --pc
```
- Ergebnis `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst (Platzhalter: 1254 Bilder).
- `--pc` = installiertes Chrome mit GPU (~65 s pro Short). Schnelle Probe: `--size 270x480`. Einzelne Bilder neu: `--von N --bis M`.
- Dann `out\film.mp4` zurück in die Cloud (device_stage_files) nach `pc-petrow/out/film.mp4`.

### 3. Cloud: fertig bauen

```bash
python3 gen/compose_petrow.py && python3 gen/kontaktblatt_petrow.py out/petrow_final.mp4
```
-> `out/petrow_final.mp4` (Untertitel ein Wort mittig, Logo oben links, Folgen-Animation 1,5 s ab Szene `denkt` + 0,1 s, Ton
`audio/petrow_mix.wav`). Braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> bunker); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf dem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf bis zu 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt. Kandidaten der
  Reihe nach: aufgabe, alarm, fehler, aerger, feinde, recht, frage, wolken, cta (nie `denkt`: dort läuft die Folgen-Animation).
  Mit Platzhalter-Zeiten: aufgabe, alarm, fehler, aerger.
- Papiergeräusche aus dem Skill, Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag (4,88 s), 3 LU unter der Stimme
  (`--mu 3`), Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang, ruhig, nichts explodiert)

hook (Papier-Globus, ein Mann poppt auf "Mann", alter Computer auf "Computer", 0,3-s-Reinzoom) · bunker (Konsole mit Weltkarte,
"1983", Petrow mit Namensschild, "Bunker bei Moskau") · aufgabe (Auge auf dem Stab, USA und Sowjetunion als Landkarten, Rakete
dazwischen) · feinde (zwei Flaggen gegeneinander, "Kalter Krieg") · alarm (Nacht: Mond, rotes Alarmlicht) · raketen (Nacht, der
Bildschirm: 1, dann bis zu 5 Raketen-Symbole, eins nach dem anderen; "Dann noch eine. Am Ende fünf." gehört mit in diese Szene) ·
weiter (Petrow am Telefon, drei sowjetische Raketen stehen bereit) · zoegert (Hand am Kinn, "...") · denkt ("nur 5?"; Folgen-Animation
am Anfang dieser Szene, Petrow steht dabei oberhalb der Karte) · fehler (roter "Fehler"-Knopf) · recht (grüner Haken, Petrow hüpft) ·
wolken (Satellit, Sonne, Papierwolken mit Glitzern, "Fehlalarm") · belohnt ("Belohnung" mit rotem X) · aerger (graue Wolke, Stapel
Papierkram) · frage (Computer, "?") · cta (Petrow, Podcast-Logo, "Link in der Bio").

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Globus-Ecke, Bunker, Landkarte, Himmel, Ende; Figuren, Requisiten, Aufpoppen auf Stichwörtern, eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/words_petrow.py`, `gen/timeline_petrow.py` | Wortzeiten (Platzhalter / `--asr`), Szenen (SZENEN-Liste, Folgen-Szene `denkt`) |
| `gen/render_petrow.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche |
| `gen/kontakt_stills_petrow.py` | 2 Standbilder pro Szene, Kontaktblatt, Randprüfung jedes sichtbaren Teils |
| `gen/compose_petrow.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton |
| `ton/sfx_enno.py`, `ton/mix_petrow.py` | ennos Sounds + Papier-Stem, Endmischung |
