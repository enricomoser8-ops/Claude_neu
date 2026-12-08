# Papercraft-Short 09.12.2026: Wie Grönland zu seinem Namen kam (key `groenland`, Short zur Folge "Die Wikinger")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Vorlage: `shorts-2026-12-08/pc-elefant` (gleiche Skripte, Kamera, Ton-Kette; `timeline_groenland.py` kann jetzt auch beim Satzanfang
Alternativen, z. B. `drei|3`).
Skript: `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/skripte.md`, Abschnitt "3) ... (key groenland)" (der erste Codeblock
= ElevenLabs-Text). `gen/words_groenland.py` sucht `../skripte.md`, dann diesen Pfad, sonst die Kopie `data/sprechblock.txt` (wird bei
jedem Lauf mit gefundenem Skript neu geschrieben).
Stimme (kommt morgen von enno): `tage/2026-12-09/audio-groenland/voice.mp3`.

## Stand (Abend 08.12.)

Vorbereitet mit PLATZHALTER-Zeiten (3,6 Wörter/s, 144 Wörter, 40,7 s): Welt, 14 Szenen, Standbilder geprüft
(`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung ohne RAND-Zeile), Papiergeräusche (22 Aufklapp-Geräusche:
Figuren und Kulisse stehen beim Schnitt schon, nur 1-2 neue Dinge pro Satz poppen auf; Sterne 2+3, Zuhörer 2-4 und Flotte 2-5 und das
Schild "Größte Insel der Welt" steigen leise auf), ennos Sounds und eine Probemischung ohne Stimme (`audio/probe_mix.wav`, Musik
"Golden Brown (slowed)" ab 4,88 s, 3 LU unter der Stimme: -17,4 LUFS, True Peak -1,5 dBTP; Auslöser genau auf den Schnitten (0 ms),
Riser-Ende 88 ms vor dem ersten Schnitt). Kein Film gerendert.

Morgen bleibt nur: **ASR -> words --asr -> timeline -> [PC: Film] -> Papiergeräusche + sfx_enno -> mix -> compose.**

## 1. In der Cloud, sobald die Stimme da ist

```bash
cd /mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/pc-groenland      # oder shorts-2026-12-09/pc-groenland im Repo (dann Stimme mit vollem Pfad)
VOICE=/mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/audio-groenland/voice.mp3
python3 gen/asr_groenland.py $VOICE                                  # faster-whisper small -> data/words_whisper.json
python3 gen/words_groenland.py --asr $VOICE && python3 gen/timeline_groenland.py   # Wortzeiten + Abgleich mit dem Skript, eine Szene pro Satz
python3 gen/kontakt_stills_groenland.py                              # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_groenland.py --nur-ton                            # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json (~20 s)
mkdir -p ton/enno audio && cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # falls ton/enno fehlt (nicht im Git)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_groenland.py --musik ton/music_enno.wav --mu 3
```

- `timeline_groenland.py` meldet, wenn ein Satzanfang nicht gefunden wird. Lässt enno die Frage "Hättest du dich von dem Namen
  überreden lassen?" weg, fällt die Szene `frage` automatisch weg (`OPTIONAL`). Zahlen kommen aus der ASR oft als Ziffern ("1000", "3",
  "25", "14", "500"): Satzanfänge und Stichwörter haben Alternativen (`drei|3`, `vierzehn|14`, `fünfundzwanzig|25`, `fünfhundert|500`),
  Untertitel zeigen dann Ziffern.
- Namen: `words_groenland.py` korrigiert ASR-Schreibweisen (`KORR`: Eric/Erick/Eirik/Erich -> Erik, Grönlandt/Gröndland -> Grönland,
  Grunland/Grünlant/Grün-Land -> Grünland, Vikinger/Wiking/Wikingern -> Wikinger, Eisland/Ísland -> Island, Siedla/Sieder -> Siedler).
  "Grönland" wird absichtlich NICHT auf "Grünland" gebogen (beides kommt vor): schreibt Whisper bei "Grünland" "Grönland", richtet das
  der difflib-Abgleich (gleich lange Blöcke -> Skript-Schreibweise); bitte in `data/text_abweichungen.json` prüfen.
  `SPLIT` teilt verschmolzene Wörter (Erikderrote, Fünfundzwanzigschiffe, Fastfünfhundert, Zurückin, Linkinderbio).
- Ergebnis: `audio/groenland_voice.wav`, `audio/groenland_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP), `ton/mix_messung.json`.
- Ohne Musik mischen (falls enno es so will): `python3 ton/mix_groenland.py --musik ton/music_enno.wav --mu 3 --ohne-musik`.
- Probemischung ohne Stimme (so am Vorabend gemacht): `python3 ton/mix_groenland.py --probe --musik ton/music_enno.wav --mu 3`.

## 2. Auf ennos PC (Windows): Papierfilm rendern

Erst die geänderten Zeiten auf den PC (device_commit_files, stagedPath unter
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/pc-groenland/`, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-09\pc-groenland\`).
Dateien (Pfade relativ zu `pc-groenland`):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_groenland.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.keep
ton/.keep
```

`out/.keep` und `ton/.keep` (leere Dateien) nur, damit es die Ordner `out\` und `ton\` gibt: `render_groenland.py` legt sie
nicht selbst an. Steht der Ordner vom Abend schon auf dem PC, reicht nach der ASR `data/timeline.json` + `data/words.json` + `data/laenge.json`.

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-09\pc-groenland
python gen\render_groenland.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst. Auf der GPU ~80 s.
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Ist es headless langsam: `--sichtbar` dazu.
- Schnelle Probe vorher (270x480, hochskaliert): `python gen\render_groenland.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` per device_stage_files zurück in die Cloud nach `pc-groenland/out/film.mp4`. Danach ein paar Standbilder aus dem
PC-Film ansehen (Windows-Georgia ist breiter: alle Schilder und das Pfeilschild "Westen" passen ihre Schrift per `maxW` an die Breite an;
am engsten: "Erik der Rote", "Größte Insel / der Welt", "Link in der Bio").

## 3. In der Cloud: fertig bauen

```bash
python3 gen/compose_groenland.py && python3 gen/kontaktblatt_groenland.py out/groenland_final.mp4
```
-> `out/groenland_final.mp4` (Untertitel ein Wort mittig, hüpfend, Logo oben links, stumme Folgen-Animation 0,1 s nach dem Schnitt auf
"Und Erik will dort nicht allein leben." unten in der Mitte über leerem Eis; Erik steht dort weit hinten in der oberen Bildhälfte;
Ton `audio/groenland_mix.wav`). Braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln vom 04.12.)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> erik); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf diesem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf höchstens 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt, in dieser
  Reihenfolge geprüft: verbannt, segeln, eis, siedler, name, wiesen, erzaehlen, schiffe, ankunft, frage, cta (nie allein: dort läuft
  die stumme Folgen-Animation). Mit Platzhalter-Zeiten: segeln, eis, siedler, name.
- Papiergeräusche aus dem Skill (nur Teile, die hörbar im Bild aufpoppen), Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag
  (4,88 s), 3 LU unter der Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

hook (die Pergamentkarte im Meer: Grönland weiß mit Eis, Island klein grün, Eisberge und Eisgipfel daneben; das Schild "Grönland" in
Gold auf Dunkelblau steht von Anfang an, 0,3-s-Reinzoom; drei Goldsterne funkeln auf "Grönland", "!" auf "Trick") ·
erik (Erik der Rote: rote Haare, roter Bart, runder Eisenhelm ohne Hörner, blaue Tunika, vor Grassoden-Häusern in Island, das Boot am
Strand; Schild "Erik der Rote" auf "Erik", "Island" auf "Island") · verbannt (ein Isländer zeigt aufs Meer, Erik geht zum Boot;
"3 Jahre" auf "drei") · segeln (das Wikingerschiff mit rot-weißem Segel, Erik an Bord, segelt nach links; Pfeil "Westen" auf "Westen",
Eisküste + "Größte Insel der Welt" auf "Insel") · eis (Erik erschrocken zwischen Eisbergen; "Eis" auf "Eis") · allein (Erik allein weit
hinten auf dem Eis, Folgen-Animation unten über leerem Eis; "allein" auf "allein") · siedler (Gedankenblase mit "Siedler" und zwei
Familien auf "Siedler") · name (das grüne Schild "Grünland" auf "Grünland", Erik hüpft) · wiesen (Gedankenblase mit Wiese, Blumen,
Sonne auf "Wiesen", Kuh und Schaf auf "Tiere"; "Grünland" steht vorn) · erzaehlen (Island: Erik erzählt, vier Zuhörer mit offenem
Mund auf "erzählt", grünes Schild "Grünland" auf "überall") · schiffe (Eriks Schiff vorn, "25" auf "fünfundzwanzig", die Flotte auf
"Schiffe") · ankunft (Grönlands Küste: Wiese, Grassoden-Häuser, Schafe, Erik + 2 Siedler, 5 Schiffe; "14" auf "vierzehn", danach
gleiten die zwei hinteren Schiffe hinter die Wellen weg (keine Toten, nur weg), "500 Jahre" auf "fünfhundert") · frage (Erik mit
"Grünland"; "?" auf "dich") · cta (Erik mit Schild "Die Wikinger" und seinem Schiff, Podcast-Logo auf "Podcast", "Link in der Bio"
auf "Link").

Keine Flaggen, keine Waffen (keine Schilde am Schiff, keine Drachenköpfe), keine Hörnerhelme, keine Toten.

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Karte im Meer (Hook), Island (Grassoden-Häuser, Berge, Strand), offenes Meer (Papiertheater-Wellenreihen), Grönlands Eis (Eisgipfel, Eisberge), Grönlands Küste (Wiese, Häuser, Schafe), Ende; Figuren (Erik, Isländer, Zuhörer, Siedler), Wikingerschiff (mit/ohne Besatzung), Gedankenblasen, Tiere, Schilder, Aufpoppen auf Stichwörtern (`quiet`: ohne Geräusch), eine Kamera pro Satz, Licht `frost` auf dem Eis |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/asr_groenland.py`, `gen/words_groenland.py`, `gen/timeline_groenland.py` | Stimme -> Wortzeiten -> Szenen (ohne Stimme: `words_groenland.py` = Platzhalter) |
| `gen/render_groenland.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_groenland.py`, `gen/standbilder_groenland.py` | 2 Standbilder pro Szene (`EXTRA_T=21.0` für weitere), Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand; einzelne Standbilder |
| `gen/compose_groenland.py`, `gen/kontaktblatt_groenland.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton; Kontaktblatt aus dem fertigen Film |
| `ton/sfx_enno.py`, `ton/mix_groenland.py` | ennos Sounds + Papier-Stem, Endmischung (`--probe`: ohne Stimme, `--ohne-musik`) |

## Zusammensetzen direkt auf ennos PC (seit 07.12.)

`gen/compose_groenland.py` laeuft auch unter Windows: Schrift aus `data/fonts/InterDisplay-Bold.otf`, ffmpeg aus dem PATH, Untertitel relativ
(cwd = out/tmp, `fontsdir`). Dafuer zusaetzlich aufs PC legen: `gen/compose_groenland.py`, `data/fonts/InterDisplay-Bold.otf`,
`audio/groenland_mix.wav`. Dann in der RC-Sitzung nach dem Film: `python gen\compose_groenland.py` -> `out\groenland_final.mp4`
(vorher einmal pruefen: `python -c "import PIL"` und `ffmpeg -hide_banner -filters` enthaelt `subtitles`).
