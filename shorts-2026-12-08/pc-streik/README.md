# Papercraft-Short 08.12.2026: Der erste Streik (key `streik`, Short zur Folge "Die alten Ägypter")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Vorlage: `shorts-2026-12-06/pc-leonardo` (gleiche Skripte, Befehle und Ton-Kette).
Skript: `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/skripte.md`, Abschnitt "3) ... (key streik)" (der erste Codeblock
= ElevenLabs-Text). `gen/words_streik.py` sucht `../skripte.md`, dann diesen Pfad, sonst die Kopie `data/sprechblock.txt`.
Stimme (kommt morgen von enno): `tage/2026-12-08/audio-streik/voice.mp3`.

## Stand (Abend 07.12.)

Vorbereitet mit PLATZHALTER-Zeiten (3,6 Wörter/s, 147 Wörter, 41,5 s): Welt, 14 Szenen, Standbilder geprüft
(`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung ohne RAND-Zeile), Papiergeräusche (20 Aufklapp-Geräusche:
Figuren und Kulisse stehen beim Schnitt schon, nur 1-2 neue Dinge pro Satz poppen auf; die Nebenstücke der Getreide-Gruppen und das
zweite Werkzeug steigen leise auf), ennos Sounds und eine Probemischung ohne Stimme (`audio/probe_mix.wav`, -17,4 LUFS ohne Stimme,
True Peak -1,5 dBTP, Musik ab 4,88 s der Datei, 3 LU unter der Stimme). Kein Film gerendert.

Morgen bleibt nur: **ASR -> words --asr -> timeline -> [PC: Film] -> Papiergeräusche + sfx_enno -> mix -> compose.**

## 1. In der Cloud, sobald die Stimme da ist

```bash
cd /mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/pc-streik      # oder shorts-2026-12-08/pc-streik im Repo (dann Stimme mit vollem Pfad)
VOICE=/mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/audio-streik/voice.mp3
python3 gen/asr_streik.py $VOICE                                 # faster-whisper small -> data/words_whisper.json
python3 gen/words_streik.py --asr $VOICE && python3 gen/timeline_streik.py   # Wortzeiten + Abgleich mit dem Skript, eine Szene pro Satz
python3 gen/kontakt_stills_streik.py                             # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_streik.py --nur-ton                           # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json (~15 s)
mkdir -p ton/enno audio && cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # falls ton/enno fehlt (nicht im Git)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_streik.py --musik ton/music_enno.wav --mu 3
```

- `timeline_streik.py` meldet, wenn ein Satzanfang nicht gefunden wird. Lässt enno die Frage "Hättest du mitgestreikt?" weg,
  fällt die Szene `frage` automatisch weg (`OPTIONAL`). "dreitausend" kommt aus der ASR meist als "3000" (Untertitel mit Ziffern);
  kein Stichwort hängt an einer Zahl ("3000 Jahre" poppt auf "über").
- Namen: `words_streik.py` korrigiert ASR-Schreibweisen (`KORR`: Ramzes/Ramsess/Ramseß/Rames/Ramsis -> Ramses, Faraonen/Pharonen ->
  Pharaonen, Farao/Pharo -> Pharao, Papirus/Papürus/Papyros -> Papyrus, Turien/Torin/Tourin -> Turin, Egypten/Ägüpten -> Ägypten).
  `text_abweichungen.json` zeigt, wo enno anders gesprochen hat als im Skript.
- Ergebnis: `audio/streik_voice.wav`, `audio/streik_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP), `ton/mix_messung.json`.
- Ohne Musik mischen (falls enno es so will): `python3 ton/mix_streik.py --musik ton/music_enno.wav --mu 3 --ohne-musik`.

## 2. Auf ennos PC (Windows): Papierfilm rendern

Erst die geänderten Zeiten auf den PC (device_commit_files, stagedPath unter
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/pc-streik/`, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-08\pc-streik\`).
Dateien (Pfade relativ zu `pc-streik`):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_streik.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.keep
ton/.keep
```

`out/.keep` und `ton/.keep` (leere Dateien) nur, damit es die Ordner `out\` und `ton\` gibt: `render_streik.py` legt sie
nicht selbst an. Steht der Ordner vom Abend schon auf dem PC, reicht nach der ASR `data/timeline.json` + `data/words.json` + `data/laenge.json`.

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-08\pc-streik
python gen\render_streik.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst. Auf der GPU ~80 s.
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Ist es headless langsam: `--sichtbar` dazu.
- Schnelle Probe vorher (270x480, hochskaliert): `python gen\render_streik.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` per device_stage_files zurück in die Cloud nach `pc-streik/out/film.mp4`. Danach ein paar Standbilder aus dem
PC-Film ansehen (Windows-Georgia ist breiter: alle Schilder und die Sprechblase passen ihre Schrift per `maxW` an die Karte an).

## 3. In der Cloud: fertig bauen

```bash
python3 gen/compose_streik.py && python3 gen/kontaktblatt_streik.py out/streik_final.mp4
```
-> `out/streik_final.mp4` (Untertitel ein Wort mittig, Logo oben links, Folgen-Animation 0,1 s nach dem Schnitt auf "Sie legen ihr
Werkzeug hin ...", direkt nach der ersten Wendung "Aber die Arbeiter lassen sich das nicht gefallen."; Ton `audio/streik_mix.wav`).
Braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln vom 04.12.)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> dorf); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf diesem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf höchstens 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt, in dieser
  Reihenfolge geprüft: pharao, lohn, ramses, nacht, museum, getreide, jahre, schreiber, frage, cta (nie tempel: dort läuft die stumme
  Folgen-Animation). Mit Platzhalter-Zeiten: ramses, museum, jahre, schreiber.
- Papiergeräusche aus dem Skill (nur Teile, die hörbar im Bild aufpoppen), Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag
  (4,88 s), 3 LU unter der Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

hook (zwei Arbeiter vor den Pyramiden, einer mit erhobener Faust, 0,3-s-Reinzoom; Schild "Streik!" auf "Streik", "Ägypten" auf
"Ägypten") · dorf (das Handwerkerdorf: Lehmziegelhäuser zwischen Felsen, drei Arbeiter mit Holzschlegel und Meißel; der Grabeingang
im Fels auf "Gräber") · pharao (Ramses III. auf dem Thron mit blauer Krone, Krummstab und Geißel, Federfächer, geflügelte Sonne;
Schild "Pharao" auf "Pharao") · lohn (zwei Arbeiter; durchgestrichene Münze auf "Geld", Getreidesäcke + voller Korb auf "Getreide") ·
ramses (der Pharao, davor ein trauriger Arbeiter; "Ramses III." auf "Ramses", leerer Korb auf "Getreide") · aber (zwei wütende
Arbeiter, rotes "!" auf "nicht") · tempel (drei Arbeiter sitzen vor dem Tempel mit Säulen, hoch im Bild: die Folgen-Animation läuft
darunter über leerem Boden; Werkzeug wird auf "Werkzeug" hingelegt, Sprechblase "Wir haben Hunger!" auf "rufen") · nacht (Fackelzug
durchs Dorf bei Nacht, nightw-Licht wie pc-weihnacht, Fenster leuchten; Mond auf "nachts") · schreiber (der Schreiber sitzt am Fluss
im Papyrus und schreibt; das Papyrusblatt auf "Papyrus") · museum (das Blatt in der Vitrine, eine Besucherin von heute; Schild "Turin"
auf "Museum") · getreide (zwei jubelnde Arbeiter; Säcke + Korb auf "bekommen", Hüpfer auf "Getreide") · jahre (Arbeiter vor den
Pyramiden; "3000 Jahre" auf "über") · frage (Arbeiter mit "Streik!"-Schild; "?" auf "du") · cta (zwei Arbeiter, "Die alten Ägypter"
auf "Ägypter", Podcast-Logo, "Link in der Bio").

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Pyramiden, Dorf mit Felsen und Grab, Thronsaal, Tempel, Fluss mit Papyrus, Museum, Ende; Arbeiter (stehend/sitzend), Pharao, Schreiber, Besucherin, Requisiten, Aufpoppen auf Stichwörtern (`quiet`: ohne Geräusch), eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/asr_streik.py`, `gen/words_streik.py`, `gen/timeline_streik.py` | Stimme -> Wortzeiten -> Szenen (ohne Stimme: `words_streik.py` = Platzhalter) |
| `gen/render_streik.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_streik.py` | 2 Standbilder pro Szene (`EXTRA_T=21.0` für weitere), Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand |
| `gen/compose_streik.py`, `gen/kontaktblatt_streik.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton; Kontaktblatt aus dem fertigen Film |
| `ton/sfx_enno.py`, `ton/mix_streik.py` | ennos Sounds + Papier-Stem, Endmischung (`--probe`: ohne Stimme, `--ohne-musik`) |

## Zusammensetzen direkt auf ennos PC (seit 07.12.)

`gen/compose_streik.py` laeuft auch unter Windows: Schrift aus `data/fonts/InterDisplay-Bold.otf`, ffmpeg aus dem PATH, Untertitel relativ
(cwd = out/tmp, `fontsdir`). Dafuer zusaetzlich aufs PC legen: `gen/compose_streik.py`, `data/fonts/InterDisplay-Bold.otf`,
`audio/streik_mix.wav`. Dann in der RC-Sitzung nach dem Film: `python gen\compose_streik.py` -> `out\streik_final.mp4`
(vorher einmal pruefen: `python -c "import PIL"` und `ffmpeg -hide_banner -filters` enthaelt `subtitles`).
