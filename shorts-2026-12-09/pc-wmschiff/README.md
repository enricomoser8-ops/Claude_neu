# Papercraft-Short 09.12.2026: Die WM-Reise auf dem Schiff (key `wmschiff`, Short zur Folge "Fußball")

Papierwelt mit dem papercraft-Skill (xikhar/papercraft 30e9aaf), Choreografie in `scene.js`, alle Zeiten aus `data/timeline.json`.
Vorlage: `shorts-2026-12-08/pc-elefant` (gleiche Skripte, Kamera, Ton-Kette; SPLIT-Liste in `words_wmschiff.py` wie pc-streik).
Skript: `/mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/skripte.md`, Abschnitt "1) ... (key wmschiff)" (der erste Codeblock
= ElevenLabs-Text). `gen/words_wmschiff.py` sucht `../skripte.md`, dann diesen Pfad, sonst die Kopie `data/sprechblock.txt`
(die das Skript bei jedem Lauf mit Skriptzugriff neu ablegt).
Stimme (kommt morgen von enno): `tage/2026-12-09/audio-wmschiff/voice.mp3`.

## Stand (Abend 08.12.)

Vorbereitet mit PLATZHALTER-Zeiten (3,6 Wörter/s, 142 Wörter, 40,1 s): Welt, 12 Szenen, Standbilder geprüft
(`out/kontaktblatt_stills.jpg`, 2 Bilder pro Szene, Randprüfung ohne RAND-Zeile, dazu Zwischenzeiten in stuehle/koffer/pokal/sieg),
Papiergeräusche (19 Aufklapp-Geräusche: Figuren und Kulisse stehen beim Schnitt schon, nur 1-2 neue Dinge pro Satz poppen auf; die
Stühle 2 und 3 steigen leise auf), ennos Sounds und eine Probemischung ohne Stimme (`audio/probe_mix.wav`, Musik "Golden Brown (slowed)"
ab 4,88 s, 3 LU unter der Stimme: -17,4 LUFS, True Peak -1,5 dBTP; earshot: Auslöser auf allen 5 Auslöser-Schnitten 1 ms genau, keiner
im Folgen-Schnitt). Kein Film gerendert.

Morgen bleibt nur: **ASR -> words --asr -> timeline -> [PC: Film] -> Papiergeräusche + sfx_enno -> mix -> compose.**

## 1. In der Cloud, sobald die Stimme da ist

```bash
cd /mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/pc-wmschiff      # oder shorts-2026-12-09/pc-wmschiff im Repo (dann Stimme mit vollem Pfad)
VOICE=/mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/audio-wmschiff/voice.mp3
python3 gen/asr_wmschiff.py $VOICE                                  # faster-whisper small -> data/words_whisper.json
python3 gen/words_wmschiff.py --asr $VOICE && python3 gen/timeline_wmschiff.py   # Wortzeiten + Abgleich mit dem Skript, eine Szene pro Satz
python3 gen/kontakt_stills_wmschiff.py                              # Standbilder + Randprüfung (Zeilen "RAND ..." = etwas angeschnitten)
python3 gen/render_wmschiff.py --nur-ton                            # nur Papiergeräusche -> ton/paper.wav + ton/paper_events.json (~20 s)
mkdir -p ton/enno audio && cp /mnt/project-files/podcast/shorts-wissen/sounds-enno/*.wav ton/enno/   # falls ton/enno fehlt (nicht im Git)
source /home/claude/earshot/env.sh && python3 ton/sfx_enno.py && python3 ton/mix_wmschiff.py --musik ton/music_enno.wav --mu 3
```

- `timeline_wmschiff.py` meldet, wenn ein Satzanfang nicht gefunden wird. Lässt enno die Frage "Hättest du die Reise durchgehalten?"
  weg, fällt die Szene `frage` automatisch weg (`OPTIONAL`). Die Jahreszahl kommt aus der ASR als Ziffern ("1930"): das Stichwort hat
  beide Schreibweisen (`neunzehnhundertdreißig|1930`), Untertitel zeigen dann "1930".
- Namen: `words_wmschiff.py` korrigiert ASR-Schreibweisen (`KORR`: Konte/Conté -> Conte, Werde/Verte/Wärde -> Verde, Jule/Jul/Schül/
  Julius -> Jules, Rimé/Rime/Rimmet/Rimay -> Rimet, Uruguai/Urugay/Uruguey -> Uruguay, Rumenien/Romänien -> Rumänien,
  Fussball... -> Fußball..., Fußballweltmeisterschaft -> Fußball-Weltmeisterschaft) und teilt verschmolzene Wörter auf (`SPLIT`:
  Conteverde/Kontewerde/... -> Conte Verde, Julesrimet/Schülrimé/... -> Jules Rimet, Zweiwochen -> zwei Wochen; Zeiten nach Buchstaben
  verteilt). Meist übernimmt schon der Skript-Abgleich die richtige Schreibweise; KORR/SPLIT sind die Absicherung.
  `text_abweichungen.json` zeigt, wo enno anders gesprochen hat als im Skript. Taucht eine neue Fehlschreibung auf: in KORR ergänzen.
- Ergebnis: `audio/wmschiff_voice.wav`, `audio/wmschiff_mix.wav` (-14 LUFS, True Peak <= -1,3 dBTP), `ton/mix_messung.json`.
- Ohne Musik mischen (falls enno es so will): `python3 ton/mix_wmschiff.py --musik ton/music_enno.wav --mu 3 --ohne-musik`.
- Probemischung ohne Stimme (so am Vorabend gemacht): `python3 ton/mix_wmschiff.py --probe --musik ton/music_enno.wav --mu 3`.

## 2. Auf ennos PC (Windows): Papierfilm rendern

Erst die geänderten Zeiten auf den PC (device_commit_files, stagedPath unter
`/mnt/project-files/podcast/shorts-wissen/tage/2026-12-09/pc-wmschiff/`, Ziel `C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-09\pc-wmschiff\`).
Dateien (Pfade relativ zu `pc-wmschiff`):

```
README.md
index.html
scene.js
harness.js
data/timeline.json
data/words.json
data/laenge.json
data/logo-ecke.png
gen/render_wmschiff.py
papercraft/lib/paper-life.js
papercraft/lib/paper-motion.js
papercraft/lib/paper-music.js
papercraft/lib/paper-sound.js
papercraft/lib/paperkit-2d.js
papercraft/lib/paperkit-3d.js
out/.keep
ton/.keep
```

`out/.keep` und `ton/.keep` (leere Dateien) nur, damit es die Ordner `out\` und `ton\` gibt: `render_wmschiff.py` legt sie
nicht selbst an. Steht der Ordner vom Abend schon auf dem PC, reicht nach der ASR `data/timeline.json` + `data/words.json` + `data/laenge.json`.

Voraussetzung: Python mit `playwright` (Chrome installiert) und ffmpeg im PATH, sonst einmal `pip install imageio-ffmpeg`.
Internet nötig (three.js kommt von cdn.jsdelivr.net).

```bat
cd C:\Users\Enrico\Claude\Podcast-Shorts\tage\2026-12-09\pc-wmschiff
python gen\render_wmschiff.py --nur-film --pc
```

- Ergebnis: `out\film.mp4`, 1080x1920, 30 fps, ohne Ton; das Skript prüft die Bildzahl selbst. Auf der GPU ~80 s.
- `--pc` nimmt das installierte Chrome mit GPU (fehlt es, Playwrights eigenes Chromium). Ist es headless langsam: `--sichtbar` dazu.
- Schnelle Probe vorher (270x480, hochskaliert): `python gen\render_wmschiff.py --nur-film --pc --size 270x480`

Dann `out\film.mp4` per device_stage_files zurück in die Cloud nach `pc-wmschiff/out/film.mp4`. Danach ein paar Standbilder aus dem
PC-Film ansehen (Windows-Georgia ist breiter: alle Schilder, das Pfeilschild "Uruguay", die Länderschilder und die Kartenbeschriftung
passen ihre Schrift per `maxW` an die Breite an; am ehesten eng: "Frankreich", "Jules Rimet", "Conte Verde").

## 3. In der Cloud: fertig bauen

```bash
python3 gen/compose_wmschiff.py && python3 gen/kontaktblatt_wmschiff.py out/wmschiff_final.mp4
```
-> `out/wmschiff_final.mp4` (Untertitel ein Wort mittig, hüpfend, Logo oben links, stumme Folgen-Animation 0,1 s nach dem Schnitt auf
"Also rennen die Spieler ..." (direkt nach der Wendung "Aber auf einem Schiff gibt es keinen Fußballplatz.") unten in der Mitte über
den leeren Deckplanken; Läufer und Stuhlreihe stehen in dieser Einstellung in der oberen Bildhälfte bis zur Mitte (Kamera flach, 16 Grad, Läufer so groß wie der Spieler in platz); Ton
`audio/wmschiff_mix.wav`). Braucht die Inter-Schrift aus `/usr/share/fonts/opentype/inter/` (in der Cloud da).

## Ton (ennos Regeln vom 04.12.)

- Ding auf dem ersten Wort; Riser 1,1x schneller, Ende 80 ms vor dem ersten Schnitt (hook -> karte); erster Auslöser aus
  `shutter_5x.wav` (2,77-3,13 s) auf diesem Schnitt.
- Derselbe Auslöser leiser (-11 dB) auf höchstens 4 weiteren Schnitten, nur wo 0,35 s daneben kein Papiergeräusch liegt, in dieser
  Reihenfolge geprüft: flug, dampfer, platz, rimet, koffer, pokal, sieg, frage, cta (nie stuehle: dort läuft die stumme
  Folgen-Animation). Mit Platzhalter-Zeiten: dampfer, platz, rimet, koffer.
- Papiergeräusche aus dem Skill (nur Teile, die hörbar im Bild aufpoppen), Musik "Golden Brown (slowed)" ab dem ersten vollen Schlag
  (4,88 s), 3 LU unter der Stimme, Sprachband-Senke + Ducking; Ende -14 LUFS, True Peak <= -1,3 dBTP.

## Szenen (ein Bild pro gesprochenem Satz, harter Schnitt am Satzanfang)

hook (Deck mit Holzplanken, weiße Reling, dahinter das Meer als gestufte Wellen-Kulissen mit Wolken: ein Spieler im blauen Trikot,
der alte Lederball hüpft; 0,3-s-Reinzoom; "Erste WM" auf "Fußball-Weltmeisterschaft", "2 Wochen" auf "Wochen") · karte (Karte
Europa -> Atlantik -> Südamerika mit gestrichelter Schiffsroute und kleinem Dampfer, Uruguay grün; "1930" auf
"neunzehnhundertdreißig", Pfeilschild "Uruguay" auf "Uruguay") · flug (offenes Meer, Wolken, der Dampfer klein in der Ferne;
Doppeldecker auf "Flugzeuge", rotes X auf "gibt (es noch nicht)": das X kommt auf "gibt", weil "nicht" das letzte Wort ist und
sonst nur 0,2 s zu sehen wäre) · dampfer (Hafen: der große Dampfer mit zwei Schornsteinen, drei Spieler in Frankreich-, Belgien- und
Rumänien-Trikots mit kleinen Fähnchen und Länderschildern; "Conte Verde" auf "Conte") · platz (Deck, ein Spieler mit Ball staunt;
das durchgestrichene Fußballfeld auf "Fußballplatz") · stuehle (zwei Spieler laufen ab dem Schnitt von links ein, auf "Stühle" klappen drei
Deckstühle quer durchs Bild hoch, dann sprinten sie und springen über mindestens 2 Stühle; Folgen-Animation unten über den leeren Planken) · rimet (Jules Rimet mit
Hut, Schnurrbart, grauem Anzug und Koffer vor dem Deckshaus mit Rettungsbooten und Schornsteinen; Schild "Jules Rimet / FIFA-Chef"
auf "Rimet") · koffer (der Koffer an Deck, Rimet daneben; der Deckel mit rotem Futter klappt auf "Koffer" auf, der goldene Pokal
(Siegesgöttin mit erhobenen Armen, achteckige Schale) steigt auf "Pokal" heraus) · pokal (drei Spieler mit erhobenen Armen um den
Pokal auf einem Tischchen; "2 Wochen" auf "Wochen", "!" auf "Pokal", dann hüpfen sie) · sieg (Stadion mit Tribüne und Turm, der
Kapitän von Uruguay in Himmelblau stemmt den Pokal, zwei Mitspieler jubeln; Flagge von Uruguay auf "Ende", Schild "Uruguay" auf
"Uruguay") · frage (Deck an der Reling, ein Spieler und ein Stuhl; "?" auf "Reise") · cta (Spieler mit Ball, Schild "Fußball",
der Pokal vor dem Deckshaus; Podcast-Logo auf "Podcast", "Link in der Bio" auf "Link").

Flaggen nur als heutige Nationalflaggen (Frankreich blau-weiß-rot, Belgien schwarz-gelb-rot, Rumänien blau-gelb-rot, Uruguay neun
Streifen weiß-blau mit gelber Sonne oben links). Trikots ohne Wappen oder Vereinslogos. Der Pokal ist der von 1930, nicht der heutige.

## Aufbau

| Datei | Was |
|---|---|
| `scene.js` | Meer-Deck (Reling + Wellen-Kulissen), offenes Meer (Flugzeug), Deckshaus-Deck, Karte, Hafen (großer Dampfer), Stadion, Ende; Figuren (Spieler in vier Trikots mit Posen ball/flag/run/up/cup, Jules Rimet), Pokal 1930, Koffer (Körper + Deckel), Stühle, Ball, Schilder, Aufpoppen auf Stichwörtern (`quiet`: ohne Geräusch), eine Kamera pro Satz |
| `harness.js`, `papercraft/lib/` | unverändert aus dem Skill |
| `gen/asr_wmschiff.py`, `gen/words_wmschiff.py`, `gen/timeline_wmschiff.py` | Stimme -> Wortzeiten -> Szenen (ohne Stimme: `words_wmschiff.py` = Platzhalter) |
| `gen/render_wmschiff.py` | Film (Cloud: SwiftShader, `--pc`: Chrome + GPU) und `--nur-ton` Papiergeräusche; ffmpeg aus PATH oder imageio-ffmpeg |
| `gen/kontakt_stills_wmschiff.py`, `gen/standbilder_wmschiff.py` | 2 Standbilder pro Szene (`EXTRA_T=21.0` für weitere), Kontaktblatt, Randprüfung jedes sichtbaren Teils gegen den Bildrand; einzelne Standbilder |
| `gen/compose_wmschiff.py`, `gen/kontaktblatt_wmschiff.py` | Zoom-Unschärfe am Anfang, Untertitel, Logo, Folgen-Animation, Ton; Kontaktblatt aus dem fertigen Film |
| `ton/sfx_enno.py`, `ton/mix_wmschiff.py` | ennos Sounds + Papier-Stem, Endmischung (`--probe`: ohne Stimme, `--ohne-musik`) |

## Zusammensetzen direkt auf ennos PC (seit 07.12.)

`gen/compose_wmschiff.py` laeuft auch unter Windows: Schrift aus `data/fonts/InterDisplay-Bold.otf`, ffmpeg aus dem PATH, Untertitel relativ
(cwd = out/tmp, `fontsdir`). Dafuer zusaetzlich aufs PC legen: `gen/compose_wmschiff.py`, `data/fonts/InterDisplay-Bold.otf`,
`audio/wmschiff_mix.wav`. Dann in der RC-Sitzung nach dem Film: `python gen\compose_wmschiff.py` -> `out\wmschiff_final.mp4`
(vorher einmal pruefen: `python -c "import PIL"` und `ffmpeg -hide_banner -filters` enthaelt `subtitles`).
