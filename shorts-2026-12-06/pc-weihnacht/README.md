# Papercraft-Short 06.12.2026: Der Weihnachtsfrieden 1914 (key `weihnacht`, Short zur Folge "Erster Weltkrieg")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Skript: `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/skripte.md`, Abschnitt "3) ... (key weihnacht)" (der erste Codeblock
= ElevenLabs-Text). `gen/words_weihnacht.py` sucht `../skripte.md`, dann diesen Pfad, sonst die Kopie `data/sprechblock.txt`.
Stimme (kommt morgen von enno): `tage/2026-12-06/audio-weihnacht/voice.mp3`.

## Stand (Abend 05.12.)

Vorbereitet mit PLATZHALTER-Zeiten (3,6 Wörter/s, 143 Wörter, 40,4 s): Welt, 14 Szenen, Standbilder geprüft
(`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung ohne Treffer), 17 Aufklapp-Geräusche (Figuren und Kulisse stehen
beim Schnitt schon, nur 0-2 neue Dinge pro Satz poppen auf), ennos Sounds und eine Probemischung ohne Stimme (`audio/probe_mix.wav`).
Kein Film gerendert.

Morgen bleibt nur: **ASR -> words --asr -> timeline -> [PC: Film] -> Papiergeräusche + sfx_enno -> mix -> compose.**

## 1. In der Cloud, sobald die Stimme da ist

```bash
cd /mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/pc-weihnacht      # oder shorts-2026-12-06/pc-weihnacht im Repo (dann Stimme mit vollem Pfad)
VOICE=/mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/audio-weihnacht/voice.mp3
python3 gen/asr_weihnacht.py $VOICE                                 # faster-whisper small -> data/words_whisper.json
python3 gen/words_weihnacht.py --asr $VOICE && python3 gen/timeline_weihnacht.py   # Wortzeiten + Abgleich mit dem Skript, eine Szene pro Satz
python3 gen/kontakt_stills_weihnacht.py                             # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_weihnacht.py --nur-ton                           # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json
mkdir -p ton/enno && cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # falls ton/enno fehlt (nicht im Git)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_weihnacht.py --musik ton/music_enno.wav --mu 3
```

- `timeline_weihnacht.py` meldet, wenn ein Satzanfang nicht gefunden wird. Lässt enno die Frage "Hättest du dich aus dem Graben
  getraut?" weg, fällt die Szene `frage` automatisch weg (`OPTIONAL`). "neunzehnhundertvierzehn" kommt aus der ASR als "1914": daran
  hängt kein Stichwort (das Schild "Dezember 1914" steht beim Schnitt schon). ß/ss werden gleich behandelt (Fußball/Fussball).
- Ohne Musik mischen (wie Petrow, falls enno das Thema zu ernst für die Musik findet): `python3 ton/mix_weihnacht.py --musik ton/music_enno.wav --mu 3 --ohne-musik`.
- `text_abweichungen.json` zeigt, wo enno anders gesprochen hat als im Skript.
- Ergebnis: `audio/weihnacht_voice.wav`, `audio/weihnacht_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP), `ton/mix_messung.json`.

## 2. Auf ennos PC (Windows): Papierfilm rendern

Erst die Dateien auf den PC (device_commit_files, stagedPath unter
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/pc-weihnacht/`, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-06\pc-weihnacht\`).
Dateien (Pfade relativ zu `pc-weihnacht`):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_weihnacht.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.keep
ton/.keep
```

`out/.keep` und `ton/.keep` (leere Dateien) nur, damit es die Ordner `out\` und `ton\` gibt: `render_weihnacht.py` legt sie
nicht selbst an. Steht der Ordner vom Abend schon auf dem PC, reicht nach der ASR `data/timeline.json` + `data/words.json` + `data/laenge.json`.

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-06\pc-weihnacht
python gen\render_weihnacht.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst.
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Ist es headless langsam: `--sichtbar` dazu.
- Schnelle Probe vorher (270x480, hochskaliert): `python gen\render_weihnacht.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` per device_stage_files zurück in die Cloud nach `pc-weihnacht/out/film.mp4`. Danach ein paar Standbilder aus dem
PC-Film ansehen (Windows-Georgia ist breiter: alle Schilder passen ihre Schrift per `maxW` an die Schildbreite an).

## 3. In der Cloud: fertig bauen

```bash
python3 gen/compose_weihnacht.py && python3 gen/kontaktblatt_weihnacht.py out/weihnacht_final.mp4
```
-> `out/weihnacht_final.mp4` (Untertitel ein Wort mittig, Logo oben links, Folgen-Animation 0,1 s nach dem Schnitt auf "Mitten im
Niemandsland ...", Ton `audio/weihnacht_mix.wav`). Braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln vom 04.12.)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> graeben); erster Auslöser aus
  `shutter_5x.wav` auf diesem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf höchstens 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt, in dieser
  Reihenfolge geprüft: baeume, klettern, fussball, verboten, frage, singen, tauschen, generaele, niemandsland, nie, cta (nie hand: dort
  läuft die stumme Folgen-Animation). Mit Platzhalter-Zeiten: baeume, fussball, frage, singen.
- Papiergeräusche aus dem Skill (nur Teile, die im Bild aufpoppen), Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag
  (4,88 s), 3 LU unter der Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

Aufbau der Front: hinten die deutsche Brustwehr (die Deutschen schauen zur Kamera), vorn der britische Graben (die Briten von hinten,
zwischen Brustwehr und niedriger Rückwand), dazwischen Niemandsland mit Stacheldraht und Kratern. Deutsche in Feldgrau mit
Pickelhaube (Stoffbezug, rote Regimentsnummer, Spitze), Briten in Khaki mit der Schirmmütze von 1914 (kein Stahlhelm). Keine Waffen.

hook (Nacht, die Deutschen singen hinter der Brustwehr, 0,3-s-Reinzoom; Noten auf "singt") ·
graeben (Totale beider Gräben, Schild "Dezember 1914"; Fahne schwarz-weiß-rot auf "Deutsche", Union Jack auf "Briten") ·
niemandsland (von oben über den Streifen; Schild "Niemandsland" auf "Niemandsland") ·
baeume (deutsche Brustwehr nah, Schild "Heiligabend"; zwei Kerzenbäume auf "Tannenbäume", warmes Kerzenlicht) ·
singen (Totale; Schild "Stille Nacht" auf "Stille", Noten über den Briten auf "zurück") ·
klettern (je ein Deutscher und ein Brite klettern mit leeren, erhobenen Händen heraus und gehen aufeinander zu) ·
hand (Weihnachtsmorgen, hell: beide gehen aufeinander zu, die Hände treffen sich auf "Hand"; Folgen-Animation unten über den
Sandsäcken, die Figuren stehen darüber) · tauschen (Deutscher mit Brot; Zigaretten auf "Zigaretten", Knöpfe auf "Knöpfe") ·
fussball (drei Spieler nah, der Lederball springt) · generaele (Hauptquartier, zwei wütende Generäle am Kartentisch; "!!" auf "wütend") ·
verboten (Kalender "1915" auf "Jahr", Schild "Verboten!" auf "verboten") · nie (Nacht, die leere Brustwehr, ein Kerzenbaum; Stern auf
"Weihnachten") · frage (ein Brite von hinten am Grabenrand schaut hinüber zu den deutschen Kerzenbäumen; "?" auf "getraut") ·
cta (Deutscher und Brite nebeneinander, Kerzenbaum, Podcast-Logo auf "Podcast", "Link in der Bio" auf "Link").

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Front (beide Gräben, Niemandsland), Hauptquartier, Ende; Figuren, Requisiten, Aufpoppen auf Stichwörtern, eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/asr_weihnacht.py`, `gen/words_weihnacht.py`, `gen/timeline_weihnacht.py` | Stimme -> Wortzeiten -> Szenen (ohne Stimme: `words_weihnacht.py` = Platzhalter) |
| `gen/render_weihnacht.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_weihnacht.py` | 2 Standbilder pro Szene, Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand |
| `gen/compose_weihnacht.py`, `gen/kontaktblatt_weihnacht.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton; Kontaktblatt aus dem fertigen Film |
| `ton/sfx_enno.py`, `ton/mix_weihnacht.py` | ennos Sounds + Papier-Stem, Endmischung (`--probe`: ohne Stimme, `--ohne-musik`: Musik stumm) |
