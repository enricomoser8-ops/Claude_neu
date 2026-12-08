# Papercraft-Short 09.12.2026: Die Bastille und die sieben Gefangenen (key `bastille`, Short zur Folge "Französische Revolution")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Vorlage: `shorts-2026-12-08/pc-streik` (gleiche Skripte, Befehle und Ton-Kette).
Skript: `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/skripte.md`, Abschnitt "2) ... (key bastille)" (der erste Codeblock
= ElevenLabs-Text). `gen/words_bastille.py` sucht `../skripte.md`, dann diesen Pfad, sonst die Kopie `data/sprechblock.txt` (wird bei
jedem Lauf mit gefundenem Skript neu abgelegt).
Stimme (kommt morgen von enno): `tage/2026-12-09/audio-bastille/voice.mp3`.

## Stand (Abend 08.12.)

Vorbereitet mit PLATZHALTER-Zeiten (3,6 Wörter/s, 142 Wörter, 40,1 s): Welt, 14 Szenen, Standbilder geprüft
(`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung ohne RAND-Zeile, Folgen-Zone in `pulver` frei), Papiergeräusche
(22 Geräusche: Figuren und Kulisse stehen beim Schnitt schon, nur 1-2 neue Dinge pro Satz poppen auf; die Nebenstücke der
Menge-Reihen, Fässer, Münzen, Steine und Feuerwerke steigen leise auf; die Türme klappen beim "abgerissen" mit einem Geräusch um),
ennos Sounds und eine Probemischung ohne Stimme (`audio/probe_mix.wav`, -17,4 LUFS ohne Stimme, True Peak -1,5 dBTP, Musik
Golden Brown ab 4,88 s der Datei, 3 LU unter der Stimme). Kein Film gerendert.

Morgen bleibt nur: **ASR -> words --asr -> timeline -> [PC: Film] -> Papiergeräusche + sfx_enno -> mix -> compose.**

## 1. In der Cloud, sobald die Stimme da ist

```bash
cd /mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/pc-bastille      # oder shorts-2026-12-09/pc-bastille im Repo (dann Stimme mit vollem Pfad)
VOICE=/mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/audio-bastille/voice.mp3
python3 gen/asr_bastille.py $VOICE                                 # faster-whisper small -> data/words_whisper.json
python3 gen/words_bastille.py --asr $VOICE && python3 gen/timeline_bastille.py   # Wortzeiten + Abgleich mit dem Skript, eine Szene pro Satz
python3 gen/kontakt_stills_bastille.py                             # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_bastille.py --nur-ton                           # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json (~15 s)
mkdir -p ton/enno audio && cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # falls ton/enno fehlt (nicht im Git)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_bastille.py --musik ton/music_enno.wav --mu 3
```

- `timeline_bastille.py` meldet, wenn ein Satzanfang oder ein Stichwort nicht gefunden wird ("Stichwort nicht gefunden: ...").
  Lässt enno die Frage "Hättest du mitgestürmt?" weg, fällt die Szene `frage` automatisch weg (`OPTIONAL`).
- Zahlen: Stichwörter sind Listen von Schreibweisen, Zahlen als Wort UND Ziffer ("sieben"/"7", "siebzehnhundertneunundachtzig"/"1789",
  "acht"/"8", "vier"/"4", "vierzehnte"/"14" für "14. Juli", "tausende"/"tausend"/"1000"). Die ASR schreibt Jahreszahlen als Ziffern
  (Untertitel dann "1789", "14.").
- Namen und schwierige Wörter: `words_bastille.py` korrigiert ASR-Schreibweisen (`KORR`: Bastije/Bastiye/Bastij/Bastil/Bastill/
  Bastile/Bastilje/Bastilie/Bastiel/... -> Bastille, Schiesspulver/Schießpulfer -> Schießpulver, Komandant/Kommandat/Kommandand ->
  Kommandant, Pariss/Pari -> Paris, gefelscht -> gefälscht, National-Feiertag -> Nationalfeiertag). `SPLIT` trennt verschmolzene
  Wörter (garnicht, gerademal/grademal, Steinfürstein, bisheute), `JOIN` fügt zerrissene zusammen (mit + gestürmt -> mitgestürmt,
  National + Feiertag, Schieß + Pulver). `text_abweichungen.json` zeigt, wo enno anders gesprochen hat als im Skript.
- Ergebnis: `audio/bastille_voice.wav`, `audio/bastille_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP), `ton/mix_messung.json`.
- Ohne Musik mischen (falls enno es so will): `python3 ton/mix_bastille.py --musik ton/music_enno.wav --mu 3 --ohne-musik`.

## 2. Auf ennos PC (Windows): Papierfilm rendern

Erst die geänderten Zeiten auf den PC (device_commit_files, stagedPath unter
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/pc-bastille/`, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-09\pc-bastille\`).
Dateien (Pfade relativ zu `pc-bastille`):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_bastille.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.keep
ton/.keep
```

`out/.keep` und `ton/.keep` (leere Dateien) nur, damit es die Ordner `out\` und `ton\` gibt: `render_bastille.py` legt sie
nicht selbst an. Steht der Ordner vom Abend schon auf dem PC, reicht nach der ASR `data/timeline.json` + `data/words.json` + `data/laenge.json`.

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-09\pc-bastille
python gen\render_bastille.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst. Auf der GPU ~80 s.
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Ist es headless langsam: `--sichtbar` dazu.
- Schnelle Probe vorher (270x480, hochskaliert): `python gen\render_bastille.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` per device_stage_files zurück in die Cloud nach `pc-bastille/out/film.mp4`. Danach ein paar Standbilder aus dem
PC-Film ansehen (Windows-Georgia ist breiter: alle Schilder, das Pulver-Etikett und "Französische Revolution" passen ihre Schrift per
`maxW` an die Karte an).

## 3. In der Cloud: fertig bauen

```bash
python3 gen/compose_bastille.py && python3 gen/kontaktblatt_bastille.py out/bastille_final.mp4
```
-> `out/bastille_final.mp4` (Untertitel ein Wort mittig, Logo oben links, Folgen-Animation 0,1 s nach dem Schnitt auf "Sie wollen das
Schießpulver ...", direkt nach der ersten Wendung "Aber eigentlich wollen sie gar nicht die Gefangenen."; Ton `audio/bastille_mix.wav`).
Braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln vom 04.12.)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> paris); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf diesem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf höchstens 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt, in dieser
  Reihenfolge geprüft: brot, festung, macht, menge, aufgabe, sieben, abriss, feiertag, frage, cta (nie pulver: dort läuft die stumme
  Folgen-Animation; nicht aber: die Wendung). Mit Platzhalter-Zeiten: festung, macht, menge, aufgabe.
- Papiergeräusche aus dem Skill (nur Teile, die hörbar im Bild aufpoppen), Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag
  (4,88 s), 3 LU unter der Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

hook (die Bastille mit dem großen Tor, links und rechts die Menge mit Broten und Fäusten, 0,3-s-Reinzoom; das Tor schwingt auf
"drinnen" auf, sieben Gefangene (halb so groß wie die Leute vorn) treten in den Torbogen; "7" über dem Tor auf "sieben") · paris (wütende Leute in der Pariser Straße; Schild
"Paris 1789" auf "1789", der König mit Krone OHNE Lilien auf "König") · brot (hungrige Leute vor der Bäckerei; großes Brot auf dem
Tisch auf "Brot", Preisschild mit Münzen und rotem Pfeil nach oben auf "teuer") · festung (die Bastille mit 8 Türmen, 4 vorn, 4
dahinter, mitten in der Stadt, Türme füllen die Breite; große Schilder vor der Mauer: "Bastille" auf "Bastille", "8 Türme" (höher) auf "acht") · macht (zwei Leute vor dem Tor; goldene
Krone über dem Tor auf "Macht") · menge (zwei Leute; auf "tausende" steigen drei Reihen Menge auf und rücken zur Festung vor) · aber
(zwei Leute zucken die Schultern; der Gefangene hinter Gittern, rot durchgestrichen, auf "nicht") · pulver (drinnen: zwei Leute zeigen
auf das Lager, um die Bildmitte, die Folgen-Animation läuft darunter über leerem Boden; Fässer "Pulver" auf "Schießpulver") · aufgabe
(Nachmittagslicht, die Menge vor dem Tor; der Kommandant im Fenster über dem Tor mit weißer Fahne auf "Kommandant"; auf "stürmt"
geht das Tor auf und die Menge rückt hinein) · sieben (die Zelle: sieben Gefangene, vier vorn; "7" auf "sieben", vier Münzen mit
"?" auf "Geld", Schild "Fälscher" leise dazu) · abriss (Steine fliegen auf "Stein" von den Türmen auf einen Haufen, auf "abgerissen"
klappen die vier vorderen Türme um) · feiertag (heute, Nacht: drei Leute in T-Shirts unter der heutigen Frankreich-Flagge; "14. Juli"
auf "vierzehnte", Feuerwerk auf "Nationalfeiertag") · frage (Frau mit Brot in der Faust; "?" auf "du") · cta (zwei Leute von 1789,
"Französische Revolution" auf "Französische", Podcast-Logo, "Link in der Bio").

Keine Waffen, keine Gewalt, keine Toten; die Menge hält Brote und Fäuste hoch. Flagge nur die heutige Frankreich-Flagge (feiertag,
kleines Fähnchen einer Frau); Kokarden blau-weiß-rot an Hüten und Hauben; die weiße Fahne des Kommandanten ist ein Tuch, keine Flagge.

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Bastille (Mauer mit Tor, 8 Türme, Graben, Zugbrücke, Torflügel auf Scharnier), Pariser Häuser und Stadt-Silhouette, Straße mit Bäckerei, Inneres (Pulverlager, Zelle), Platz heute (Nacht), Ende; Leute von 1789 und heute, König, Gefangene, Kommandant, Menge-Karten, Requisiten, Aufpoppen auf Stichwörtern (`quiet`: ohne Geräusch), eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/asr_bastille.py`, `gen/words_bastille.py`, `gen/timeline_bastille.py` | Stimme -> Wortzeiten -> Szenen (ohne Stimme: `words_bastille.py` = Platzhalter) |
| `gen/render_bastille.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_bastille.py` | 2 Standbilder pro Szene (`EXTRA_T=21.0` für weitere), Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand |
| `gen/compose_bastille.py`, `gen/kontaktblatt_bastille.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton; Kontaktblatt aus dem fertigen Film |
| `ton/sfx_enno.py`, `ton/mix_bastille.py` | ennos Sounds + Papier-Stem, Endmischung (`--probe`: ohne Stimme, `--ohne-musik`) |

## Zusammensetzen direkt auf ennos PC (seit 07.12.)

`gen/compose_bastille.py` laeuft auch unter Windows: Schrift aus `data/fonts/InterDisplay-Bold.otf`, ffmpeg aus dem PATH, Untertitel relativ
(cwd = out/tmp, `fontsdir`). Dafuer zusaetzlich aufs PC legen: `gen/compose_bastille.py`, `data/fonts/InterDisplay-Bold.otf`,
`audio/bastille_mix.wav`. Dann in der RC-Sitzung nach dem Film: `python gen\compose_bastille.py` -> `out\bastille_final.mp4`
(vorher einmal pruefen: `python -c "import PIL"` und `ffmpeg -hide_banner -filters` enthaelt `subtitles`).
