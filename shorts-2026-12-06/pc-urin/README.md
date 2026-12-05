# Papercraft-Short 06.12.2026: Der Kaiser und die Urin-Steuer (key `urin`, Short zur Folge "Das alte Rom")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Vorlage: pc-benz 05.12. (gleiche Skripte, gleiche Abläufe).
Skript: `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/skripte.md`, Abschnitt "2) ... (key urin)" (der erste Codeblock
= ElevenLabs-Text). `gen/words_urin.py` sucht `../skripte.md`, dann diesen Pfad, sonst die Kopie `data/sprechblock.txt`.
Stimme (kommt morgen von enno): `tage/2026-12-06/audio-urin/voice.mp3`.

## Stand (Abend 05.12.)

Vorbereitet mit PLATZHALTER-Zeiten (3,6 Wörter/s, 152 Wörter, Ende 42,9 s): neue Welt (Rom: Straße, Wäscherei, Palast; Paris;
Schluss), 15 Szenen, Standbilder geprüft (`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung ohne Treffer).
Nach ennos Regel vom 05.12. stehen Figuren und Kulisse beim Schnitt schon, nur 1-2 neue Dinge pro Satz poppen auf
(27 Aufklapp-Geräusche). Papiergeräusche, ennos Sounds und eine Probemischung ohne Stimme (`audio/probe_mix.wav`). Kein Film gerendert.

Morgen bleibt nur: **ASR -> words --asr -> timeline -> [PC: Film] -> Papiergeräusche + sfx_enno -> mix -> compose.**

## 1. In der Cloud, sobald die Stimme da ist

```bash
cd /mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/pc-urin      # oder shorts-2026-12-06/pc-urin im Repo (dann Stimme mit vollem Pfad)
VOICE=/mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/audio-urin/voice.mp3
python3 gen/asr_urin.py $VOICE                                 # faster-whisper small -> data/words_whisper.json
python3 gen/words_urin.py --asr $VOICE && python3 gen/timeline_urin.py   # Wortzeiten + Abgleich mit dem Skript, eine Szene pro Satz
python3 gen/kontakt_stills_urin.py                             # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_urin.py --nur-ton                           # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json (~15 s)
mkdir -p ton/enno audio && cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # falls ton/enno fehlt (nicht im Git)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_urin.py --musik ton/music_enno.wav --mu 3
```

- `timeline_urin.py` meldet, wenn ein Satzanfang nicht gefunden wird. Lässt enno die Frage "Würdest du für so eine Steuer zahlen?"
  weg, fällt die Szene `frage` automatisch weg (`OPTIONAL`). "siebzig" darf aus der ASR auch als "70" kommen (Stichwort `siebzig|70`).
- `words_urin.py` korrigiert ASR-Schreibweisen der Namen (Vespasien/Wespasian -> Vespasian, Titos -> Titus);
  `text_abweichungen.json` zeigt, wo enno anders gesprochen hat als im Skript.
- Ergebnis: `audio/urin_voice.wav`, `audio/urin_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP), `ton/mix_messung.json`.

## 2. Auf ennos PC (Windows): Papierfilm rendern

Erst die Dateien auf den PC (device_commit_files, stagedPath unter
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-06/pc-urin/`, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-06\pc-urin\`).
Dateien (Pfade relativ zu `pc-urin`):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_urin.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.keep
ton/.keep
```

`out/.keep` und `ton/.keep` (leere Dateien) nur, damit es die Ordner `out\` und `ton\` gibt: `render_urin.py` legt sie
nicht selbst an. Steht der Ordner vom Abend schon auf dem PC, reicht nach der ASR `data/timeline.json` + `data/words.json` + `data/laenge.json`.

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-06\pc-urin
python gen\render_urin.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst. Auf der GPU ~65-80 s.
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Ist es headless langsam: `--sichtbar` dazu.
- Schnelle Probe vorher (270x480, hochskaliert): `python gen\render_urin.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` zurück in die Cloud nach `pc-urin/out/film.mp4` (device_stage_files, oder enno zieht die Datei in den Chat).
Danach ein paar Standbilder aus dem PC-Film ansehen (Windows-Georgia ist breiter: alle Schilder passen ihre Schrift per `maxW`
an die Schildbreite an).

## 3. In der Cloud: fertig bauen

```bash
python3 gen/compose_urin.py && python3 gen/kontaktblatt_urin.py out/urin_final.mp4
```
-> `out/urin_final.mp4` (Untertitel ein Wort mittig, Logo oben links, Folgen-Animation 0,1 s nach dem Schnitt auf "Vespasian hält ...",
also direkt nach "Aber sein eigener Sohn Titus findet das eklig.", Ton `audio/urin_mix.wav`). Braucht die Inter-Schrift aus
`/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln vom 04.12.)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> wert); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf diesem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf höchstens 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt, in dieser
  Reihenfolge geprüft: toepfe, steuer, nein, frankreich, kasse, spruch, frage, waescher, antwort, cta (nie muenze: dort läuft die
  stumme Folgen-Animation). Mit Platzhalter-Zeiten: nein, frankreich, kasse, spruch.
- Papiergeräusche aus dem Skill (nur Teile, die im Bild aufpoppen), Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag
  (4,88 s), 3 LU unter der Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.
  Ohne Musik (wie Petrow): `--ohne-musik` gibt es hier nicht; bei Bedarf aus pc-petrow/ton/mix_petrow.py übernehmen.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang; in Klammern: was aufpoppt)

hook (Vespasian neben einem großen Tontopf in der Straße, 0,3-s-Reinzoom; Goldmünze auf "Geld") ·
wert (Amphore auf einem Marmorsockel, Schild "ROMA"; Goldglanz auf "wertvoll") ·
waescher (Wäscherei mit Bögen und Wäscheleine, der Wäscher tritt im Bottich mit gelblicher Brühe; Seifenblasen auf "löst") ·
toepfe (Straße, ein Mann mit Krug; drei große Töpfe auf "Töpfen") ·
kaiser (Vespasian vor dem Palast; Schild "Kaiser Vespasian" auf den Namen, "um 70 n. Chr." auf "siebzig") ·
kasse (Dämmerung, offene leere Truhe "Staatskasse" mit Spinnennetz; gekreuzte Schwerter auf "Bürgerkrieg", "0" auf "leer") ·
steuer (Vespasian und ein Topf; Schriftrolle "Urin-Steuer" auf "Steuer", eine Münze fällt auf "Urin" in den Topf) ·
titus (Titus mit Schild "Sohn Titus" hält sich die Nase zu; "Igitt!" auf "eklig", er schüttelt sich) ·
muenze (Folgen-Animation unten in der Mitte, die Figuren stehen oben; Vespasian hält Titus die Münze unter die Nase: Münze auf
"Münze", "?" auf "riecht") · nein ("Nein." auf "Nein") · antwort (Vespasian grinst, Titus staunt; "Vom Urin!" auf "Dabei",
Vespasian hüpft auf "Urin") · spruch (Münzhaufen; Schild "Geld stinkt nicht / Pecunia non olet" auf "Spruch") ·
frankreich (Paris, grünes Straßen-Pissoir; Flagge Blau-Weiß-Rot auf "Frankreich", Schild "Vespasienne" auf "ihm") ·
frage (Vespasian und sein Topf wie am Anfang; "?" auf "für") · cta (Vespasian mit Namensschild "Kaiser Vespasian", Topf;
Podcast-Logo auf "Podcast", "Link in der Bio" auf "Link").

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Rom (Straße, Wäscherei, Palast), Paris, Ende; Figuren, Requisiten, Aufpoppen auf Stichwörtern, eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/asr_urin.py`, `gen/words_urin.py`, `gen/timeline_urin.py` | Stimme -> Wortzeiten -> Szenen (ohne Stimme: `words_urin.py` = Platzhalter) |
| `gen/render_urin.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_urin.py` | 2 Standbilder pro Szene, Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand (`EXTRA_T=..` für mehr Zeitpunkte) |
| `gen/compose_urin.py`, `gen/kontaktblatt_urin.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton; Kontaktblatt aus dem fertigen Film |
| `ton/sfx_enno.py`, `ton/mix_urin.py` | ennos Sounds + Papier-Stem, Endmischung (`--probe`: ohne Stimme) |
