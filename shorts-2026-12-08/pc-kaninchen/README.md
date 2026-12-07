# Papercraft-Short 08.12.2026: Napoleon und die Kaninchen (key `kaninchen`, Short zur Folge "Napoleon")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Vorlage: `shorts-2026-12-06/pc-leonardo` (Skripte, Harness, Ton-Kette unverändert bis auf Namen, Szenen und Wörter).
Skript: `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/skripte.md`, Abschnitt "1) ... (key kaninchen)" (der erste Codeblock
= ElevenLabs-Text). `gen/words_kaninchen.py` sucht `../skripte.md`, dann diesen Pfad, sonst die Kopie `data/sprechblock.txt`.
Stimme (kommt morgen von enno): `tage/2026-12-08/audio-kaninchen/voice.mp3`.

## Stand (Abend 07.12.)

Vorbereitet mit PLATZHALTER-Zeiten (3,6 Wörter/s, 147 Wörter, 41,5 s): Welt, 15 Szenen, Standbilder geprüft
(`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung ohne RAND-Zeile), Papiergeräusche
(17 Aufklapp-Geräusche: Figuren und Kulisse stehen beim Schnitt schon, nur 1-2 neue Dinge pro Satz poppen auf; Kaninchen-Gruppen,
die zwei weiteren Käfige, der zweite Diener, die Pferde und die Europakarte steigen leise mit auf), ennos Sounds und eine Probemischung
ohne Stimme (`audio/probe_mix.wav`, Golden Brown ab 4,88 s, 3 LU unter der Stimme: -17,4 LUFS ohne Stimme, True Peak -1,5 dBTP). Kein Film gerendert.

Morgen bleibt nur: **ASR -> words --asr -> timeline -> [PC: Film] -> Papiergeräusche + sfx_enno -> mix -> compose.**

## 1. In der Cloud, sobald die Stimme da ist

```bash
cd /mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/pc-kaninchen      # oder shorts-2026-12-08/pc-kaninchen im Repo (dann Stimme mit vollem Pfad)
VOICE=/mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/audio-kaninchen/voice.mp3
python3 gen/asr_kaninchen.py $VOICE                                 # faster-whisper small -> data/words_whisper.json
python3 gen/words_kaninchen.py --asr $VOICE && python3 gen/timeline_kaninchen.py   # Wortzeiten + Abgleich mit dem Skript, eine Szene pro Satz
python3 gen/kontakt_stills_kaninchen.py                             # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_kaninchen.py --nur-ton                           # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json (~15 s)
mkdir -p ton/enno audio && cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # falls ton/enno fehlt (nicht im Git)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_kaninchen.py --musik ton/music_enno.wav --mu 3
```

- `timeline_kaninchen.py` meldet, wenn ein Satzanfang nicht gefunden wird. Lässt enno die Frage "Hättest du dich auch in die Kutsche
  gerettet?" weg, fällt die Szene `frage` automatisch weg (`OPTIONAL`). Die Jahreszahl kommt aus der ASR als "1807" (Untertitel mit
  Ziffern); das Stichwort `jahr` sucht "achtzehnhundertsieben" ODER "1807" (Stichwörter dürfen Listen von Schreibweisen sein).
- Namen: `words_kaninchen.py` korrigiert ASR-Schreibweisen (`KORR`: Bertie/Bertier/Berthie/Berti/Bertje/Pertier -> Berthier,
  Napoléon/Napolion -> Napoleon, Napoléons -> Napoleons, Kaninschen -> Kaninchen, Feldher -> Feldherr). `text_abweichungen.json`
  zeigt, wo enno anders gesprochen hat als im Skript. Nach der ASR kurz prüfen, ob "Berthier" zweimal richtig im Untertitel steht.
- Ergebnis: `audio/kaninchen_voice.wav`, `audio/kaninchen_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP), `ton/mix_messung.json`.
- Ohne Musik mischen (falls enno es so will): `python3 ton/mix_kaninchen.py --musik ton/music_enno.wav --mu 3 --ohne-musik`.

## 2. Auf ennos PC (Windows): Papierfilm rendern

Erst die geänderten Zeiten auf den PC (device_commit_files, stagedPath unter
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-08/pc-kaninchen/`, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-08\pc-kaninchen\`).
Dateien (Pfade relativ zu `pc-kaninchen`):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_kaninchen.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.keep
ton/.keep
```

`out/.keep` und `ton/.keep` (leere Dateien) nur, damit es die Ordner `out\` und `ton\` gibt: `render_kaninchen.py` legt sie
nicht selbst an. Steht der Ordner vom Abend schon auf dem PC, reicht nach der ASR `data/timeline.json` + `data/words.json` + `data/laenge.json`.

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-08\pc-kaninchen
python gen\render_kaninchen.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst. Auf der GPU ~80-100 s
  (diese Welt hat mehr Teile als leonardo: ~50 Kaninchen-Karten, je Pose, Farbe und Richtung einmal gedruckt und gestempelt).
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Ist es headless langsam: `--sichtbar` dazu.
- Schnelle Probe vorher (270x480, hochskaliert): `python gen\render_kaninchen.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` per device_stage_files zurück in die Cloud nach `pc-kaninchen/out/film.mp4`. Danach ein paar Standbilder aus dem
PC-Film ansehen (Windows-Georgia ist breiter: alle Schilder, die Sprechblase "Futter?", das Buch "Erinnerungen" und die Europakarte
passen ihre Schrift per `maxW` an die Breite der Karte an).

## 3. In der Cloud: fertig bauen

```bash
python3 gen/compose_kaninchen.py && python3 gen/kontaktblatt_kaninchen.py out/kaninchen_final.mp4
```
-> `out/kaninchen_final.mp4` (Untertitel ein Wort mittig, Logo oben links, Folgen-Animation 0,1 s nach dem Schnitt auf "Sie rennen
direkt auf Napoleon zu.", Ton `audio/kaninchen_mix.wav`). Braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).
In der Szene `zu` steht Napoleon weit hinten (oberes Bilddrittel); die Folgen-Animation (unten Mitte) liegt nur über den
heranrennenden Kaninchen, nie über ihm.

## Ton (ennos Regeln vom 04.12.)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> napoleon); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf diesem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf höchstens 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt, in dieser
  Reihenfolge geprüft: krieg, berthier, bauern, general, kaefige, beine, kutsche, jagd, auf, weg, frage, cta (nie zu: dort läuft die
  stumme Folgen-Animation). Mit Platzhalter-Zeiten: krieg, berthier, bauern, general.
- Papiergeräusche aus dem Skill (nur Teile, die hörbar im Bild aufpoppen; in der Szene `zu` keins), Musik "Golden Brown (slowed)" ab
  dem ersten vollen Schlag (4,88 s), 3 LU unter der Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.
- earshot (Probe ohne Stimme): Ding bei 0,02 s, Auslöser am ersten Schnitt, sonst durchgehend Musik-Bett ohne Lücke, Ende 0,5 s leise.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

hook (Napoleon stolz auf der Wiese, 0,3-s-Reinzoom; fünf Kaninchen poppen auf "Kaninchen" und hoppeln näher, auf "Flucht" reißt er
die Arme hoch und rennt nach links) · napoleon (Napoleon nah, ein weißes Kaninchen schaut zu ihm hoch, Schild "Napoleon") · krieg
(Lager mit rot-weißem Zelt, Sonne für "Sommer"; "1807" auf der Jahreszahl, "Frieden mit Russland" mit Olivenzweig auf "Russland") ·
jagd (Wimpel am Zelt, Napoleon mit Jagdgewehr, Gedankenblase mit Kaninchen auf "Jagd") · berthier (Berthier mit Liste vor Napoleon,
Schild "General Berthier") · kaefige (Berthier zeigt auf die Wiese; drei Holzkäfige mit Kaninchen poppen auf "Käfigen") · auf (Napoleon
mit Gewehr neben den Käfigen, die Türen klappen nach vorn auf) · weg (neun Kaninchen sitzen vor den offenen Käfigen und schauen ihn an,
"!" auf "nicht") · zu (Napoleon weit hinten, die Kaninchen rennen von vorn auf ihn zu; Folgen-Animation) · bauern (Bauernhof:
Bauer mit zahmem weißem Kaninchen im Arm, Stall mit Kaninchen, Berthier; Geldbeutel auf "gekauft", Blase "Futter?" mit Möhre auf
"Futter") · beine (Napoleon mit erhobenen Armen, Kaninchen springen an seinen Beinen hoch; zwei Diener in Grün poppen auf "Diener" und
winken mit den Hüten) · kutsche (Napoleon rennt zur Straße, Kaninchen hinterher; die Kutsche mit zwei Pferden poppt auf "Kutsche", er
steigt ein (Gesicht im Fenster), auf "fährt" fährt sie die Straße hinauf davon) · general (Abendlicht, ein alter General schreibt am
Pult, das Buch "Erinnerungen" auf "General") · frage (die Kutsche mit Napoleon im Fenster, Kaninchen springen daran hoch, "?") ·
cta (Napoleon mit Namensschild, ein Kaninchen hüpft, Europakarte leise auf "Europa", Podcast-Logo, "Link in der Bio").

Keine Flaggen; nur die blau-weiß-rote Kokarde an Napoleons Hut.

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Wiese mit Hügeln, Bäumen, Zaun und Straße, Lager mit Zelten, Bauernhof, Zimmer des alten Generals, Ende; Figuren (Napoleon in drei Posen, Berthier, Bauer, Diener, alter General), Kaninchen (sitzen / rennen / springen, 5 Fellfarben, einmal gedruckt und gestempelt), Käfige mit Gitter-Löchern und Klapptür, Kutsche + Pferde, Aufpoppen auf Stichwörtern (`quiet`: ohne Geräusch), eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/asr_kaninchen.py`, `gen/words_kaninchen.py`, `gen/timeline_kaninchen.py` | Stimme -> Wortzeiten -> Szenen (ohne Stimme: `words_kaninchen.py` = Platzhalter) |
| `gen/render_kaninchen.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_kaninchen.py` | 2 Standbilder pro Szene (`EXTRA_T=...` für weitere), Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand |
| `gen/compose_kaninchen.py`, `gen/kontaktblatt_kaninchen.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton; Kontaktblatt aus dem fertigen Film |
| `ton/sfx_enno.py`, `ton/mix_kaninchen.py` | ennos Sounds + Papier-Stem, Endmischung (`--probe`: ohne Stimme, `--ohne-musik`) |

## Zusammensetzen direkt auf ennos PC (seit 07.12.)

`gen/compose_kaninchen.py` laeuft auch unter Windows: Schrift aus `data/fonts/InterDisplay-Bold.otf`, ffmpeg aus dem PATH, Untertitel relativ
(cwd = out/tmp, `fontsdir`). Dafuer zusaetzlich aufs PC legen: `gen/compose_kaninchen.py`, `data/fonts/InterDisplay-Bold.otf`,
`audio/kaninchen_mix.wav`. Dann in der RC-Sitzung nach dem Film: `python gen\compose_kaninchen.py` -> `out\kaninchen_final.mp4`
(vorher einmal pruefen: `python -c "import PIL"` und `ffmpeg -hide_banner -filters` enthaelt `subtitles`).
