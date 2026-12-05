# Papercraft-Short 05.12.2026: Bertha Benz fährt heimlich los (key `benz`, Short zur Folge "Auto")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Skript: `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-05/skripte.md`, Abschnitt "1) ... (key benz)" (der erste Codeblock
= ElevenLabs-Text). `gen/words_benz.py` sucht `../skripte.md`, dann diesen Pfad, sonst die Kopie `data/sprechblock.txt`.
Stimme (kommt morgen von enno): `tage/2026-12-05/audio-benz/voice.mp3`.

## Stand (05.12., echte Stimme)

Stimme da (47,7 s), ASR + Wortzeiten + Zeitplan gemacht: Ende 47,92 s, Folgen-Animation 22,95-24,45 s. enno 05.12.: nicht alles
muss hochklappen -> Figuren und Kulisse stehen beim Schnitt schon, nur 1-2 neue Dinge pro Satz poppen auf (22 statt 41
Aufklapp-Geräusche). Papiergeräusche, ennos Sounds und `audio/benz_mix.wav` fertig (-14,1 LUFS, TP -1,5 dBTP). Es fehlt nur noch
der Film auf dem PC (Abschnitt 2) und compose.

## Stand (Abend 04.12.)

Vorbereitet mit PLATZHALTER-Zeiten (3,6 Wörter/s, 151 Wörter, 42,6 s): Welt, 16 Szenen, Standbilder geprüft
(`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung: nur der Wagen in `ankunft`, der absichtlich von links ins Bild fährt),
Papiergeräusche, ennos Sounds und eine Probemischung ohne Stimme (`audio/probe_mix.wav`). Kein Film gerendert.

Morgen bleibt nur: **ASR -> words --asr -> timeline -> [PC: Film] -> Papiergeräusche + sfx_enno -> mix -> compose.**

## 1. In der Cloud, sobald die Stimme da ist

```bash
cd /mnt/project-files/podcast/shorts-wissen/tage/2026-12-05/pc-benz      # oder shorts-2026-12-05/pc-benz im Repo (dann Stimme mit vollem Pfad)
VOICE=/mnt/project-files/podcast/shorts-wissen/tage/2026-12-05/audio-benz/voice.mp3
python3 gen/asr_benz.py $VOICE                                 # faster-whisper small -> data/words_whisper.json
python3 gen/words_benz.py --asr $VOICE && python3 gen/timeline_benz.py   # Wortzeiten + Abgleich mit dem Skript, eine Szene pro Satz
python3 gen/kontakt_stills_benz.py                             # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_benz.py --nur-ton                           # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json (~15 s)
mkdir -p ton/enno && cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # falls ton/enno fehlt (nicht im Git)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_benz.py --musik ton/music_enno.wav --mu 3
```

- `timeline_benz.py` meldet, wenn ein Satzanfang nicht gefunden wird. Lässt enno die Frage "Hättest du dich damals getraut ..." weg,
  fällt die Szene `frage` automatisch weg (`OPTIONAL`). Die Jahreszahl kommt aus der ASR als "1888" (Untertitel mit Ziffern).
- `text_abweichungen.json` zeigt, wo enno anders gesprochen hat als im Skript.
- Ergebnis: `audio/benz_voice.wav`, `audio/benz_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP), `ton/mix_messung.json`.

## 2. Auf ennos PC (Windows): Papierfilm rendern

Erst die geänderten Zeiten auf den PC (device_commit_files, stagedPath unter
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-05/pc-benz/`, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-05\pc-benz\`).
Dateien (Pfade relativ zu `pc-benz`):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_benz.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.platzhalter
ton/.platzhalter
```

`out/.platzhalter` und `ton/.platzhalter` (leere Dateien) nur, damit es die Ordner `out\` und `ton\` gibt: `render_benz.py` legt sie
nicht selbst an. Steht der Ordner vom Abend schon auf dem PC, reicht nach der ASR `data/timeline.json` + `data/words.json` + `data/laenge.json`.

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-05\pc-benz
python gen\render_benz.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst. Auf der GPU ~65 s.
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Ist es headless langsam: `--sichtbar` dazu.
- Schnelle Probe vorher (270x480, hochskaliert): `python gen\render_benz.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` per device_stage_files zurück in die Cloud nach `pc-benz/out/film.mp4`. Danach ein paar Standbilder aus dem
PC-Film ansehen (Windows-Georgia ist breiter: alle Schilder passen ihre Schrift per `maxW` an die Schildbreite an).

## 3. In der Cloud: fertig bauen

```bash
python3 gen/compose_benz.py && python3 gen/kontaktblatt_benz.py out/benz_final.mp4
```
-> `out/benz_final.mp4` (Untertitel ein Wort mittig, Logo oben links, Folgen-Animation 0,1 s nach dem Schnitt auf "Den Sprit ...",
Ton `audio/benz_mix.wav`). Braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln vom 04.12.)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> mann); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf diesem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf höchstens 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt, in dieser
  Reihenfolge geprüft: soehne, tanken, bremsen, frage, beweisen, ankunft, reden, leute, los, cta (nie apotheke: dort läuft die stumme
  Folgen-Animation). Mit Platzhalter-Zeiten: soehne, tanken, bremsen, frage.
- Papiergeräusche aus dem Skill (nur Teile, die im Bild aufpoppen), Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag
  (4,88 s), 3 LU unter der Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

hook (Bertha fährt im Motorwagen über die Landstraße, 0,3-s-Reinzoom; "1" auf "Autofahrt", Schild "Bertha Benz" auf "Frau") ·
mann (Carl vor der Werkstatt, "ihr Mann Carl", "?" auf "nichts") · beweisen (Carl, der Wagen poppt auf "Auto", "0 Käufer" auf
"niemand") · leute (zwei Leute halten sich die Nase zu, "!!"-Knall auf "laut", Rauch auf "stinkig") · los (Dämmerung: Bertha
schleicht zum Wagen, "Pst!", der Wagen rollt an) · soehne (Bertha mit den zwei Söhnen fährt, Kamera fährt mit, Staub, "über 100 km") ·
tanken (Wagen hält, Zapfsäule mit rotem X) · apotheke (Apotheke, Flasche "Ligroin", Apotheker, Seifenblasen auf "Putzmittel";
Folgen-Animation unten in der Mitte, die Figuren stehen oben) · leitung (Messingleitung, Pfropfen + "!" auf "verstopft") ·
hutnadel (Bertha, die Hutnadel schiebt den Pfropfen hinaus, Tropfen auf "frei") · kabel (Kabel funkt, Strumpfband auf "Strumpfband") ·
bremsen (großes Rad, Bremsklotz, Schuster, Leder, er hämmert) · ankunft (Abend, Pforzheim, der Wagen rollt ein, Telegramm) ·
reden (vier Leute, Sprechblasen "Auto!" / "Toll!", der Wagen) · frage (leerer Wagen, "?") · cta (Bertha mit Namensschild + Wagen,
Podcast-Logo, "Link in der Bio").

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Mannheim, Landstraße, Apotheke, Pforzheim, Ende; Figuren, Wagen, Requisiten, Aufpoppen auf Stichwörtern, eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/asr_benz.py`, `gen/words_benz.py`, `gen/timeline_benz.py` | Stimme -> Wortzeiten -> Szenen (ohne Stimme: `words_benz.py` = Platzhalter) |
| `gen/render_benz.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_benz.py` | 2 Standbilder pro Szene, Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand |
| `gen/compose_benz.py`, `gen/kontaktblatt_benz.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton; Kontaktblatt aus dem fertigen Film |
| `ton/sfx_enno.py`, `ton/mix_benz.py` | ennos Sounds + Papier-Stem, Endmischung (`--probe`: ohne Stimme) |
