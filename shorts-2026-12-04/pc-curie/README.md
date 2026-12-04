# Papercraft-Short 04.12.2026: Marie Curies Hefte strahlen (key `curie`, Short zur Folge "Marie Curie")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Skript: `../skripte-curie.md`. Stimme: `../audio-curie/voice.mp3` (ennos Aufnahme 04.12., 50,7 s).

## Stand (04.12.)

Erledigt in der Cloud, gegen die ECHTE Stimme:
ASR -> Wortzeiten -> Zeitplan -> Standbilder geprüft (`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung ohne Treffer)
-> Papiergeräusche -> ennos Sounds -> Mix (`audio/curie_mix.wav`: -14,0 LUFS, True Peak -1,5 dBTP, Musik 3 LU unter der Stimme).

Offen: nur der Papierfilm `out/film.mp4` (auf ennos PC, GPU) und danach `compose` (Untertitel, Logo, Folgen-Animation, Ton).

## 1. Auf ennos PC (Windows): Papierfilm rendern

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-04\pc-curie
python gen\render_curie.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, 1527 Bilder (50,9 s), ohne Ton. Das Skript prüft die Bildzahl selbst.
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Wenn es headless langsam ist
  (deutlich über ~0,3 s/Bild): `--sichtbar` dazu, dann läuft es mit Fenster und sicher auf der GPU.
- Schnelle Probe vorher (270x480, wird hochskaliert, ~1 Minute): `python gen\render_curie.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` zurück in die Cloud nach `pc-curie/out/film.mp4`.

## 2. In der Cloud: fertig bauen

```bash
cd shorts-2026-12-04/pc-curie        # bzw. die Kopie aus /mnt/project-files/podcast/shorts-wissen/tage/2026-12-04/pc-curie
python3 gen/compose_curie.py && python3 gen/kontaktblatt_curie.py out/curie_final.mp4
```
-> `out/curie_final.mp4` (Untertitel ein Wort mittig, Logo oben links, Folgen-Animation 23,70-25,20 s, Ton `audio/curie_mix.wav`).
Compose braucht ~1 Minute und die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Alles neu (falls enno noch einmal aufnimmt)

```bash
python3 gen/asr_curie.py ../audio-curie/voice.mp3                                   # ASR: faster-whisper small -> data/words_whisper.json
python3 gen/words_curie.py --asr ../audio-curie/voice.mp3 && python3 gen/timeline_curie.py   # Wortzeiten + Abgleich, eine Szene pro Satz
python3 gen/kontakt_stills_curie.py                                                 # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_curie.py --nur-ton                                               # nur Papiergeräusche -> ton/paper.wav (Sekunden)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_curie.py --musik ton/music_enno.wav --mu 3
```
Danach Schritt 1 (PC) und 2. `ton/enno/` (ennos Sounds) liegt nicht im Git: Kopie in `/mnt/project-files/podcast/shorts-wissen/sounds-enno/`.

## Ton (ennos Regeln, wie Kleopatra Runde 3)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> strahlen, 2,94 s); erster Auslöser
  aus `shutter_5x.wav` (2,77-3,13 s) auf dem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt: labor 7,10 ·
  nachts 27,36 · krank 34,90 · bibliothek 39,48 (nicht handschuhe: dort läuft die stumme Folgen-Animation).
- Papiergeräusche aus dem Skill (35 Aufklapper), Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag (4,88 s), 3 LU unter der
  Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

hook (Hefte auf dem Lesetisch, "Nicht anfassen!", leichte Strahlwellen, 0,3-s-Reinzoom) · strahlen (Wellen wachsen, "über 100 Jahre") ·
name (Marie mit Namensschild) · labor (Schild "Paris 1900", Pierre poppt auf "Mann", schwarzes Gestein, "?") · stoffe (Gläser Radium,
Polonium) · radioaktiv (Strahlenzeichen, Wellen um die Gläser) · strahlung (Wellen wachsen, ein kranker Mann) · niemand (Marie und Pierre
hüpfen fröhlich; Folgen-Animation direkt danach) · handschuhe (Marie schreibt mit bloßen Händen, Handschuh mit rotem X) ·
nachts (Nacht, leuchtende Gläser, Marie hüpft auf "wunderschön") · kleben (leuchtende Flecken auf Pult und Stuhl) · krank (Marie im Bett,
Schild "1934") · bibliothek (Box "M. Curie" auf dem Tisch, "Bibliothek in Paris") · erlaubnis (Leser tritt vor, "Sondererlaubnis") ·
cta (Marie, zwei Nobel-Medaillen, Podcast-Logo, "Link in der Bio").

Gesprochen weicht vom Skript ab: die Frage "Würdest du so ein Heft aufschlagen?" fehlt (Szene `frage` fällt dann automatisch weg,
`OPTIONAL` in `gen/timeline_curie.py`), "ihre Gläser" statt "die Stoffe", Zahlen als Ziffern im Untertitel (100, 1900, 1934).

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Bibliothek, Labor, Schlafzimmer, Ende; Figuren, Requisiten, Aufpoppen auf Stichwörtern, eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/render_curie.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_curie.py` | 2 Standbilder pro Szene, Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand |
| `gen/compose_curie.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton |
| `ton/sfx_enno.py`, `ton/mix_curie.py` | ennos Sounds + Papier-Stem, Endmischung |
