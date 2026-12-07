# Papercraft-Short 08.12.2026: Karls Elefant (key `elefant`, Short zur Folge "Karl der Große")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Vorlage: `shorts-2026-12-06/pc-leonardo` (gleiche Skripte, Kamera, Ton-Kette; `timeline_elefant.py` mit den Stichwort-Alternativen aus pc-urin).
Skript: `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/skripte.md`, Abschnitt "2) ... (key elefant)" (der erste Codeblock
= ElevenLabs-Text). `gen/words_elefant.py` sucht `../skripte.md`, dann diesen Pfad, sonst die Kopie `data/sprechblock.txt`.
Stimme (kommt morgen von enno): `tage/2026-12-08/audio-elefant/voice.mp3`.

## Stand (Abend 07.12.)

Vorbereitet mit PLATZHALTER-Zeiten (3,6 Wörter/s, 150 Wörter, 42,4 s): Welt, 13 Szenen, Standbilder geprüft
(`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung ohne RAND-Zeile), Papiergeräusche (20 Aufklapp-Geräusche:
Figuren und Kulisse stehen beim Schnitt schon, nur 1-2 neue Dinge pro Satz poppen auf; die drei weiteren Menschen in `staunen`
steigen leise auf), ennos Sounds und eine Probemischung ohne Stimme (`audio/probe_mix.wav`, Musik "Golden Brown (slowed)" ab
4,88 s, 3 LU unter der Stimme: -17,4 LUFS, True Peak -1,5 dBTP, earshot: Auslöser auf den Schnitten 0-35 ms). Kein Film gerendert.

Morgen bleibt nur: **ASR -> words --asr -> timeline -> [PC: Film] -> Papiergeräusche + sfx_enno -> mix -> compose.**

## 1. In der Cloud, sobald die Stimme da ist

```bash
cd /mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/pc-elefant      # oder shorts-2026-12-08/pc-elefant im Repo (dann Stimme mit vollem Pfad)
VOICE=/mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/audio-elefant/voice.mp3
python3 gen/asr_elefant.py $VOICE                                  # faster-whisper small -> data/words_whisper.json
python3 gen/words_elefant.py --asr $VOICE && python3 gen/timeline_elefant.py   # Wortzeiten + Abgleich mit dem Skript, eine Szene pro Satz
python3 gen/kontakt_stills_elefant.py                              # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_elefant.py --nur-ton                            # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json (~20 s)
mkdir -p ton/enno audio && cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # falls ton/enno fehlt (nicht im Git)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_elefant.py --musik ton/music_enno.wav --mu 3
```

- `timeline_elefant.py` meldet, wenn ein Satzanfang nicht gefunden wird. Lässt enno die Frage "Hättest du dich an ihn herangetraut?"
  weg, fällt die Szene `frage` automatisch weg (`OPTIONAL`). Zahlen kommen aus der ASR oft als Ziffern ("802", "8", "1000"):
  die Stichwörter haben Alternativen (`achthundertzwei|802`, `acht|8`), Untertitel zeigen dann Ziffern.
- Namen: `words_elefant.py` korrigiert ASR-Schreibweisen (`KORR`: Abu/Abol -> Abul, Labbas/Labas/Abas -> Abbas, Abul-Abbas/Abulabbas
  -> Abul Abbas, Isaac/Isak -> Isaak, Baghdad/Bagdat -> Bagdad, Kalift/Kaliff -> Kalif, Kaliften -> Kalifen, Achen/Aken -> Aachen).
  `text_abweichungen.json` zeigt, wo enno anders gesprochen hat als im Skript.
- Ergebnis: `audio/elefant_voice.wav`, `audio/elefant_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP), `ton/mix_messung.json`.
- Ohne Musik mischen (falls enno es so will): `python3 ton/mix_elefant.py --musik ton/music_enno.wav --mu 3 --ohne-musik`.
- Probemischung ohne Stimme (so am Vorabend gemacht): `python3 ton/mix_elefant.py --probe --musik ton/music_enno.wav --mu 3`.

## 2. Auf ennos PC (Windows): Papierfilm rendern

Erst die geänderten Zeiten auf den PC (device_commit_files, stagedPath unter
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/pc-elefant/`, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-08\pc-elefant\`).
Dateien (Pfade relativ zu `pc-elefant`):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_elefant.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.keep
ton/.keep
```

`out/.keep` und `ton/.keep` (leere Dateien) nur, damit es die Ordner `out\` und `ton\` gibt: `render_elefant.py` legt sie
nicht selbst an. Steht der Ordner vom Abend schon auf dem PC, reicht nach der ASR `data/timeline.json` + `data/words.json` + `data/laenge.json`.

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-08\pc-elefant
python gen\render_elefant.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst. Auf der GPU ~80 s.
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Ist es headless langsam: `--sichtbar` dazu.
- Schnelle Probe vorher (270x480, hochskaliert): `python gen\render_elefant.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` per device_stage_files zurück in die Cloud nach `pc-elefant/out/film.mp4`. Danach ein paar Standbilder aus dem
PC-Film ansehen (Windows-Georgia ist breiter: alle Schilder, Pfeilschilder und die Kartenbeschriftung passen ihre Schrift per `maxW`
an die Breite an).

## 3. In der Cloud: fertig bauen

```bash
python3 gen/compose_elefant.py && python3 gen/kontaktblatt_elefant.py out/elefant_final.mp4
```
-> `out/elefant_final.mp4` (Untertitel ein Wort mittig, hüpfend, Logo oben links, stumme Folgen-Animation 0,1 s nach dem Schnitt auf
"Ein Mann namens Isaak ..." unten in der Mitte über Meer und Sand, nie über Isaak und dem Elefanten; Ton `audio/elefant_mix.wav`).
Braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln vom 04.12.)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> karl); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf diesem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf höchstens 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt, in dieser
  Reihenfolge geprüft: kalif, weg, winter, aachen, geschenk, alpen, staunen, jahre, frage, cta (nie isaak: dort läuft die stumme
  Folgen-Animation). Mit Platzhalter-Zeiten: weg, winter, aachen, geschenk.
- Papiergeräusche aus dem Skill (nur Teile, die hörbar im Bild aufpoppen), Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag
  (4,88 s), 3 LU unter der Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

hook (Alpen im Schnee: der graue Elefant mit roter Decke, Isaak mit Stab vorneweg, 0,3-s-Reinzoom; Pfeilschild "Aachen" auf "Aachen") ·
karl (Karl der Große mit Krone, weißem Bart, blauer Tunika und rotem Mantel vor der Pfalz in Aachen; Schild "Karl der Große" auf
"Karl", Pfeilschild "Bagdad" auf "Bagdad") · kalif (der Kalif mit Turban vor seinem Palast mit türkisen Kuppeln, "Bagdad" über dem
Bogen; Schild "Kalif" auf "Kalif") · geschenk (Kalif und Karls zwei Boten stehen; der Elefant mit goldener Schleife auf "Elefanten",
Schild "Abul Abbas" auf "Abbas") · weg (die Karte: Bagdad, Mittelmeer, Italien, Alpen, Aachen; die Route mit Schiff auf "Weg",
"Tausende Kilometer" auf "Kilometer") · isaak (Strand in Nordafrika, Schild "Nordafrika", Isaak führt den Elefanten; Folgen-Animation
unten über Meer und Sand; Schild "Isaak" auf "Isaak", Segelschiff auf "Schiff") · winter (Italien im Schnee, Stall, Häuser, "Italien";
Schneeflocke auf "Winter", Schneefall) · alpen (weiter oben am Pass zwischen den Gipfeln; Schild "Alpen" auf "Alpen") · aachen (Karl
empfängt Isaak und den Elefanten; "802" auf "achthundertzwei", "Aachen" über der Pfalz auf "Aachen") · staunen (der Elefant im Hof;
vier Menschen mit erhobenen Armen auf "Menschen", "!" auf "Elefanten") · jahre (Karl streichelt den Rüssel; "8 Jahre" auf "acht") ·
frage (der Elefant nah, ein Kind streckt die Hand aus; "?" auf "dich") · cta (Karl mit Schild "Karl der Große" und der Elefant vor der
Pfalz, Podcast-Logo auf "Podcast", "Link in der Bio" auf "Link").

Keine Fahnen, keine religiösen Zeichen (Kapellenkuppel ohne Kreuz, Palastkuppeln ohne Halbmond, keine Minarette).

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Aachen (Pfalz), Bagdad (Palast), Karte, Nordafrika (Strand, Meer, Dünen), Italien (Schnee, Stall), Alpen, Ende; Figuren (Karl, Kalif, Isaak, Boten, Menschen, Kind), Elefant (Seitenansicht + Querkarte), Schilder, Aufpoppen auf Stichwörtern (`quiet`: ohne Geräusch), eine Kamera pro Satz, Licht `frost` in Alpen/Italien |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/asr_elefant.py`, `gen/words_elefant.py`, `gen/timeline_elefant.py` | Stimme -> Wortzeiten -> Szenen (ohne Stimme: `words_elefant.py` = Platzhalter) |
| `gen/render_elefant.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_elefant.py`, `gen/standbilder_elefant.py` | 2 Standbilder pro Szene (`EXTRA_T=21.0` für weitere), Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand; einzelne Standbilder |
| `gen/compose_elefant.py`, `gen/kontaktblatt_elefant.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton; Kontaktblatt aus dem fertigen Film |
| `ton/sfx_enno.py`, `ton/mix_elefant.py` | ennos Sounds + Papier-Stem, Endmischung (`--probe`: ohne Stimme, `--ohne-musik`) |

## Zusammensetzen direkt auf ennos PC (seit 07.12.)

`gen/compose_elefant.py` laeuft auch unter Windows: Schrift aus `data/fonts/InterDisplay-Bold.otf`, ffmpeg aus dem PATH, Untertitel relativ
(cwd = out/tmp, `fontsdir`). Dafuer zusaetzlich aufs PC legen: `gen/compose_elefant.py`, `data/fonts/InterDisplay-Bold.otf`,
`audio/elefant_mix.wav`. Dann in der RC-Sitzung nach dem Film: `python gen\compose_elefant.py` -> `out\elefant_final.mp4`
(vorher einmal pruefen: `python -c "import PIL"` und `ffmpeg -hide_banner -filters` enthaelt `subtitles`).
