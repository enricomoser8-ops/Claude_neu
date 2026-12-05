# Papercraft-Short 05.12.2026: Der Pony Express hält nur achtzehn Monate (key `pony`, Short zur Folge "Wilder Westen")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Vorlage: `../../shorts-2026-12-04/pc-curie` (gleiche Pipeline, `lettered()` mit maxW für Georgia unter Windows).
Skript: `../skripte.md`, Abschnitt "## 2) Der Pony Express ..." (der ```-Block = gesprochener Text; liegt im Projektordner
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-05/skripte.md`, `gen/words_pony.py` findet ihn dort auch aus dem Git-Ordner).
Stimme (kommt noch): `../audio-pony/voice.mp3`.

## Stand (05.12. vormittags, Stimme da)

ennos Stimme (49,8 s) liegt in `../audio-pony/voice.mp3`; ASR, Wortzeiten, Timeline gemacht: Film **50,04 s**, Folgen-Animation 26,69-28,19 s
(Szene `draht`, Monteur darüber). Neue Regel enno 05.12.: Hauptfiguren und Kulisse stehen beim Schnitt schon, pro Einstellung poppen
nur 1-2 neue Dinge auf ihrem Wort (18 Papiergeräusche statt 42; Drahtkaskade und Funken klappen leise hoch, `quiet()` in `scene.js`).
Ton fertig: `audio/pony_mix.wav` (-14,1 LUFS, TP -1,5 dBTP, Musik 3 LU unter der Stimme; Auslöser auf kutsche, preis, ende, cta).
Es fehlt nur noch: Film auf ennos PC rendern, dann compose.

## Stand (Vorabend 04.12.)

Fertig mit PLATZHALTER-Zeiten (3,6 Wörter/s, 148 Wörter, 41,8 s): Welt, Figuren, eine Einstellung pro Satz, Standbilder geprüft
(`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung ohne Treffer), Folgen-Animation nach "Aber ein Brief kostet
ein Vermögen ..." (Szene `draht`, Rahmen im Kontaktblatt: der Monteur steht darüber). Ton vorbereitet: ennos Sounds in `ton/enno/`,
Probe-Mix ohne Stimme läuft (`audio/probe_mix.wav`). Kein Film gerendert.

## Wenn die Stimme da ist ("Audio da")

Stimme nach `../audio-pony/voice.mp3` legen (also `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-05/audio-pony/voice.mp3`
bzw. `shorts-2026-12-05/audio-pony/voice.mp3` neben diesem Ordner). Dann in der Cloud:

```bash
cd shorts-2026-12-05/pc-pony                       # bzw. die Kopie im Projektordner .../tage/2026-12-05/pc-pony
mkdir -p audio out
cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # nur falls ton/enno/ fehlt (nicht im Git)
python3 gen/asr_pony.py ../audio-pony/voice.mp3                                    # ASR: faster-whisper small -> data/words_whisper.json
python3 gen/words_pony.py --asr ../audio-pony/voice.mp3 && python3 gen/timeline_pony.py   # Wortzeiten + Abgleich, eine Szene pro Satz
python3 gen/kontakt_stills_pony.py                                                # Standbilder + Randprüfung ("RAND ..." = etwas angeschnitten)
python3 gen/render_pony.py --nur-ton                                              # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_pony.py --musik ton/music_enno.wav --mu 3
```
-> `audio/pony_voice.wav` (Stille vorn/hinten weg), `audio/pony_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP, Musik 3 LU unter der Stimme).

`timeline_pony.py` sucht die Sätze über ihre ersten zwei Wörter und kennt Ziffern-Schreibweisen der ASR (1860, 3.000, 18, 10, 5, 2,
Telegraph). Spricht enno die Frage "Wärst du da mitgeritten?" nicht, fällt die Szene `frage` weg (`OPTIONAL`).

## Papierfilm auf ennos PC (Windows, GPU)

Diese Dateien per `device_commit_files` nach `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-05\pc-pony\` (gleiche Unterordner):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_pony.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.keep
ton/.keep
```
(`out/.keep` und `ton/.keep` sind leere Platzhalter, damit die Ordner existieren; der Film braucht nur `data/timeline.json` und `data/logo-ecke.png`.)

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-05\pc-pony
python gen\render_pony.py --nur-film --pc
```
- Ergebnis `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl. Internet nötig (three.js von cdn.jsdelivr.net).
- Langsam headless: `--sichtbar` dazu. Schnelle Probe: `--size 270x480`.

Dann `out\film.mp4` zurück (`device_stage_files`) nach `pc-pony/out/film.mp4` in der Cloud und:

```bash
python3 gen/compose_pony.py && python3 gen/kontaktblatt_pony.py out/pony_final.mp4
```
-> `out/pony_final.mp4` (Untertitel ein Wort mittig, Logo oben links, stumme Folgen-Animation am Anfang von `draht`, Ton `audio/pony_mix.wav`).
Compose braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> bahn); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf dem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf bis zu 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt; Kandidaten
  kutsche, wechsel, ende, cta, preis, arbeitslos, telegraf (nie draht: Folgen-Animation). Mit Platzhalter: kutsche, wechsel, ende, preis.
- Papiergeräusche aus dem Skill, Musik "Golden Brown (slowed)" ab 4,88 s, 3 LU unter der Stimme, Sprachband-Senke + Ducking;
  Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

hook (Westernstadt, ein Mann schreibt vor der Post einen Brief; Reiter poppt auf "Junge", Schild "10 Tage" auf "zehn"; 0,3-s-Reinzoom) ·
bahn (Lok am Gleisende, "1860", Pfeil "Westen", Schild "keine Bahn") · kutsche (Postkutsche kriecht nach Westen, "über 3 Wochen",
"Pony: 10 Tage") · start (Banner "Pony Express", der Reiter galoppiert los) · reiter (Papierkarte der USA, der Reiter läuft die rote
Route von Missouri nach Kalifornien, "3000 km", "Missouri", "Kalifornien") · wechsel (Station, müdes Pferd, frisches Pferd, Uhr; auf
"springen" springt der Reiter um) · preis (Postschalter "US Mail", Brief, Preisschild "5 $", ein Arbeiter reißt die Hände hoch) ·
draht (Masten über das Land, ein Monteur auf der Leiter, der Draht poppt Mast für Mast; Folgen-Animation) · telegraf (Telegrafenamt,
Telegrafist, "Telegraf", ein Funke rast den Draht entlang, "Sekunden") · ende (Abendlicht, der Reiter steht traurig neben seinem
Pferd, "Ende", "18 Monate", Draht im Hintergrund) · arbeitslos (zwei Reiter vor der Station, Funke im Draht, "geschlossen") ·
frage (Reiter auf dem Trail, "?") · cta (Reiter mit Pferd, "Wilder Westen", Podcast-Logo, "Link in der Bio").

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Stadt, Gleise, Trail, Landkarte, Station, Postschalter, Telegrafenlinie, Ende; Figuren, Aufpoppen auf Stichwörtern, eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/words_pony.py`, `gen/timeline_pony.py`, `gen/asr_pony.py` | Wortzeiten (Platzhalter oder ASR), Szenen pro Satz |
| `gen/render_pony.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche |
| `gen/kontakt_stills_pony.py`, `gen/standbilder_pony.py` | Standbilder, Kontaktblatt, Randprüfung |
| `gen/compose_pony.py`, `gen/kontaktblatt_pony.py` | Endbild (Untertitel, Logo, Folgen, Ton), Kontaktblatt des fertigen Films |
| `ton/sfx_enno.py`, `ton/mix_pony.py` | ennos Sounds + Papier-Stem, Endmischung |
