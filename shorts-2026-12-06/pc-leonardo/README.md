# Papercraft-Short 06.12.2026: Leonardos Bewerbung (key `leonardo`, Short zur Folge "Leonardo da Vinci")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Skript: `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/skripte.md`, Abschnitt "1) ... (key leonardo)" (der erste Codeblock
= ElevenLabs-Text). `gen/words_leonardo.py` sucht `../skripte.md`, dann diesen Pfad, sonst die Kopie `data/sprechblock.txt`.
Stimme (kommt morgen von enno): `tage/2026-12-06/audio-leonardo/voice.mp3`.

## Stand (Abend 05.12.)

Vorbereitet mit PLATZHALTER-Zeiten (3,6 Wörter/s, 150 Wörter, 42,4 s): Welt, 14 Szenen, Standbilder geprüft
(`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene + eins bei 21,0 s, Randprüfung ohne RAND-Zeile), Papiergeräusche
(19 Aufklapp-Geräusche: Figuren und Kulisse stehen beim Schnitt schon, nur 1-2 neue Dinge pro Satz poppen auf; Kanone und
Panzerwagen im Brief und die Flugmaschine am Schluss steigen leise auf), ennos Sounds und eine Probemischung ohne Stimme
(`audio/probe_mix.wav`, Musik ab 4,88 s, 3 LU unter der Stimme). Kein Film gerendert.

Morgen bleibt nur: **ASR -> words --asr -> timeline -> [PC: Film] -> Papiergeräusche + sfx_enno -> mix -> compose.**

## 1. In der Cloud, sobald die Stimme da ist

```bash
cd /mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/pc-leonardo      # oder shorts-2026-12-06/pc-leonardo im Repo (dann Stimme mit vollem Pfad)
VOICE=/mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/audio-leonardo/voice.mp3
python3 gen/asr_leonardo.py $VOICE                                 # faster-whisper small -> data/words_whisper.json
python3 gen/words_leonardo.py --asr $VOICE && python3 gen/timeline_leonardo.py   # Wortzeiten + Abgleich mit dem Skript, eine Szene pro Satz
python3 gen/kontakt_stills_leonardo.py                             # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_leonardo.py --nur-ton                           # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json (~15 s)
mkdir -p ton/enno audio && cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # falls ton/enno fehlt (nicht im Git)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_leonardo.py --musik ton/music_enno.wav --mu 3
```

- `timeline_leonardo.py` meldet, wenn ein Satzanfang nicht gefunden wird. Lässt enno die Frage "Hättest du ihn eingestellt?" weg,
  fällt die Szene `frage` automatisch weg (`OPTIONAL`). Die Jahreszahl kommt aus der ASR als "1482", "siebzehn" als "17"
  (Untertitel mit Ziffern); kein Stichwort hängt an einer Zahl.
- Namen: `words_leonardo.py` korrigiert ASR-Schreibweisen (`KORR`: Sforsa/Sfortza/Forza -> Sforza, Ludoviko/Ludowico -> Ludovico,
  Leonado -> Leonardo, Mailant -> Mailand). `text_abweichungen.json` zeigt, wo enno anders gesprochen hat als im Skript.
- Ergebnis: `audio/leonardo_voice.wav`, `audio/leonardo_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP), `ton/mix_messung.json`.
- Ohne Musik mischen (falls enno es so will): `python3 ton/mix_leonardo.py --musik ton/music_enno.wav --mu 3 --ohne-musik`.

## 2. Auf ennos PC (Windows): Papierfilm rendern

Erst die geänderten Zeiten auf den PC (device_commit_files, stagedPath unter
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/pc-leonardo/`, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-06\pc-leonardo\`).
Dateien (Pfade relativ zu `pc-leonardo`):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_leonardo.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.keep
ton/.keep
```

`out/.keep` und `ton/.keep` (leere Dateien) nur, damit es die Ordner `out\` und `ton\` gibt: `render_leonardo.py` legt sie
nicht selbst an. Steht der Ordner vom Abend schon auf dem PC, reicht nach der ASR `data/timeline.json` + `data/words.json` + `data/laenge.json`.

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-06\pc-leonardo
python gen\render_leonardo.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst. Auf der GPU ~80 s.
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Ist es headless langsam: `--sichtbar` dazu.
- Schnelle Probe vorher (270x480, hochskaliert): `python gen\render_leonardo.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` per device_stage_files zurück in die Cloud nach `pc-leonardo/out/film.mp4`. Danach ein paar Standbilder aus dem
PC-Film ansehen (Windows-Georgia ist breiter: alle Schilder und Skizzen-Beschriftungen passen ihre Schrift per `maxW` an die Breite an).

## 3. In der Cloud: fertig bauen

```bash
python3 gen/compose_leonardo.py && python3 gen/kontaktblatt_leonardo.py out/leonardo_final.mp4
```
-> `out/leonardo_final.mp4` (Untertitel ein Wort mittig, Logo oben links, Folgen-Animation 0,1 s nach dem Schnitt auf "Erst ganz am
Ende ...", Ton `audio/leonardo_mix.wav`). Braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln vom 04.12.)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> leonardo); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf diesem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf höchstens 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt, in dieser
  Reihenfolge geprüft: mailand, brief, stelle, jahre, abendmahl, herzog, maschinen, frage, cta (nie malen: dort läuft die stumme
  Folgen-Animation). Mit Platzhalter-Zeiten: mailand, brief, stelle, jahre.
- Papiergeräusche aus dem Skill (nur Teile, die hörbar im Bild aufpoppen), Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag
  (4,88 s), 3 LU unter der Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

hook (Leonardo schreibt am Pult in seiner Werkstatt, 0,3-s-Reinzoom; Palette auf "Maler", Skizze "Kanone" auf "Kriegsmaschinen") ·
leonardo (Leonardo vor dem Pult, Schild "Leonardo da Vinci") · mailand (Kastell mit Torturm, Leonardo mit Tasche geht los, "1482"
steht, "Mailand" über dem Tor, Herzog, Schild "Ludovico Sforza" auf "Sforza") · herzog (der Herzog, Karte mit Stadt und Land, Krone
auf "König") · brief (Abend, Kerze: Leonardo schreibt, der Brief auf "Brief") · maschinen (der große Brief, Skizzen Brücke, Kanone,
Panzerwagen, Kampfschiff auf ihren Wörtern; Kanone und Panzerwagen leise) · nie (rotes X über den Skizzen auf "gebaut") · malen
(der Brief allein, Folgen-Animation unten in der Mitte über dem leeren Briefende, dann die Zeile "Malen kann ich übrigens auch." auf
"Malen") · stelle (Leonardo mit Brief und der Herzog, grüner Haken auf "Stelle", Leonardo hüpft) · jahre (Leonardo in Mailand,
"17 Jahre") · maler (Leonardo mit Palette an der Staffelei, das Bildnis erscheint auf "allem") · abendmahl (Refektorium, das Abendmahl
füllt die Bildbreite: langer weißer Tisch, 13 sitzende Figuren ohne Gesichter, Arme auf dem Tisch, vier Dreiergruppen, die Mitte etwas
größer mit offenen Armen im Dreieck; poppt auf "Bilder", Schild "Das Abendmahl") · frage (Leonardo mit Brief, "?") ·
cta (Leonardo mit Namensschild, Skizze "Flugmaschine" leise auf "erfunden", Podcast-Logo, "Link in der Bio").

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Werkstatt, Kastell in Mailand, Refektorium, Brief auf dem Pult, Ende; Figuren, Skizzen, Requisiten, Aufpoppen auf Stichwörtern (`quiet`: ohne Geräusch), eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/asr_leonardo.py`, `gen/words_leonardo.py`, `gen/timeline_leonardo.py` | Stimme -> Wortzeiten -> Szenen (ohne Stimme: `words_leonardo.py` = Platzhalter) |
| `gen/render_leonardo.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_leonardo.py` | 2 Standbilder pro Szene (`EXTRA_T=21.0` für weitere), Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand |
| `gen/compose_leonardo.py`, `gen/kontaktblatt_leonardo.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton; Kontaktblatt aus dem fertigen Film |
| `ton/sfx_enno.py`, `ton/mix_leonardo.py` | ennos Sounds + Papier-Stem, Endmischung (`--probe`: ohne Stimme, `--ohne-musik`) |
