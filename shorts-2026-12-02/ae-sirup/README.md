# Short 02.12.2026: "Die Flutwelle aus Sirup" (Schluessel `sirup`)

**Podcast:** „Allgemeinwissen klar und deutlich“ · **Format:** 9:16 · 1080x1920 · 25 fps · **Skript:** `../skripte.md` (ElevenLabs-Block, schneller Block ohne Pausen)

Kopie des Pakets `../../2026-11-29/ae-hubble` (Git e3f5c82, mit allen PC-Fixes vom 28.11., siehe `PC-RUNDE-2811.md` aus ae-penicillin). Szenen, Bilder und Musik sind neu.

**Stil (enno 25./26./28.11., Memory feedback-shorts-lebendiger-vox)**
- Hintergrund je Szene: Precomp `BG <szene>` mit 3 Graustufen-Archivbildern (`archiv/g-*.png`) + Tint + Grunge, SCHWARZ/WEISS im Wechsel je 2 Szenen (Outro schwarz).
- Vordergrund MITTIG (x 540), ueberwiegend **Sticker**, KEINE selbst gezeichneten Gegenstaende (enno 13.11./21.11.): echte Freisteller (Rotkreuz-Wagen 1919, Haus), echtes Schwimmhallen-Foto als Abzug, Papier-Sticker aus dem ENR-Gutachten 1919 (Lageplan, Rechnung, Verfasserzeile) und zwei KI-Sticker (Tank, Sirupwelle). Gezeichnet sind nur Vox-Geraete (Kreise, Pfeile, Tropfen an den Lecks, Haken). Rechteck-Fotos nur, wo das Foto selbst die Aussage ist (zerstoerte Strasse, Tankwrack, Hochbahn, Nietzeichnung).
- Sticker schweben nach dem Auftritt weiter (`schweben()` in `jsx/sirup_lib.jsx`).
- **Text nur mit neuer Info**, Schreibmaschine (`vTipp`) oder Serifenzahl (`vZahl`), jeder Buchstabe mit Tastenanschlag: 15.01.1919, 8,7 Mio. L, 56 km/h, Purity Distilling.
- Erstes Bild = die zerstoerte Strasse, Loop-Szene am Ende mit dem braun angemalten Tank und der Strasse vom Anfang.
- Kein roter Stempel (enno). Kein Farbeimer: kein brauchbares gemeinfreies Foto gefunden, das Anmalen zeigt nur der Wisch.

**Stand 02.12. (v4, echte Stimme):** ennos Aufnahme 40,41 s (`../audio-sirup/voice.mp3`), Master 41,04 s. enno hat den Mitte-Aufruf beim Sprechen hinter „...damit man die Lecks nicht sieht.“ verschoben: Szene `folge` steht jetzt zwischen `firma` und `regeln` (gen_sirup.py, Anker in Sprech-Reihenfolge; words_sirup.py gleicht die Skript-Schreibweise per difflib an, nicht mehr positionsweise). Mock: 0 Fehler / 0 ABGESCHNITTEN / 0 KNAPP, alle Pruefungen 0 (TIPPTON 47 Anschlaege). Stift-Toene nur auf den sichtbar wachsenden Strichen (je Ebene eigenes Trim-Intervall, hoechstens 0,9 s; enno 01.12.). Musik jetzt 118 bpm (108 las earshot als „sad“). Mix -14,0 LUFS, TP -1,3, Musik 14,5 LU unter der Stimme. Vorschau: `out/vorschau_v4.jpg` (Szenenende, echte Zeiten).

Szenen (s): hook 0-3,32 · tank -7,04 · menge -9,48 · welle -13,20 · opfer -14,84 · warum -18,24 · leck -20,20 · firma -25,20 · folge -26,80 · regeln -32,96 · loop -36,12 · outro -41,04.

## Wenn das Audio da ist

Stimme nach `../audio-sirup/voice.mp3`. Dann:

1. `python3 gen/asr_sirup.py` (faster-whisper small, numpy-Weg ueber ffmpeg) -> `data/words_whisper.json`
2. `mkdir -p audio && python3 gen/words_sirup.py --asr` -> `audio/sirup_voice.wav`, `data/words.json`, `data/text_gesprochen.txt`.
   Ist der gesprochene Text gleich dem Skript, die „w“-Werte auf die Skript-Woerter setzen (Zahlen: „Einundzwanzig“ kann als „21“ kommen, Anker kennt beides).
3. `python3 gen/gen_sirup.py && python3 gen/gen_sirup.py --cloud`. Meldet gen „Wort nicht gefunden“: Szene anpassen, nicht den Text erzwingen.
4. `node ton/events_sirup.js && python3 -I ton/sfx_sirup.py && python3 ton/music_sirup.py && python3 ton/mix_sirup.py` -> `audio/sirup_mix.wav` (-14 LUFS, TP -1,3, Musik 14,5 LU unter der Stimme)
5. `node gen/aemock.js`: 0 Fehler / 0 ABGESCHNITTEN / 0 KNAPP, alle Pruefungen 0. Szene `opfer` ist mit Platzhalter nur 1,16 s lang; mit der echten (ruhigeren) Stimme nachsehen.

## Bauen in After Effects (AE 2023)

Ziel ist das offene **`C:\Users\Enrico\Videos\Kurzvideos.aep`**. Der Build ersetzt nur seinen eigenen Top-Ordner `Short 02.12. Sirup (sirup)`.

0. Backup: `Kurzvideos.aep` -> `Podcast-Shorts\Backups\Kurzvideos_BACKUP_vor_sirup_0212.aep`.
1. `jsx/HAND_plugin_check.jsx` (Effekte da? gebraucht u. a.: CC Light Sweep, Linear Wipe, Turbulent Displace, Box Blur).
2. `node edit-tools\ae.mjs Podcast-Shorts\tage\2026-12-02\ae-sirup\jsx\build_sirup.jsx 900000` (PC-Pfad `C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-12-02/ae-sirup/`).
3. `jsx/HAND_snap_sirup.jsx`: Standbilder. Besonders pruefen: Schweben (Ausdruecke laufen nur in AE), Wisch-Kante in `firma`, Glanz in `regeln`, Callout in `opfer`.
4. Export nach „Render frei“: H.264 „Match Render Settings – 40 Mbps“, dann HandBrake 1080x1920, 25 fps, 7500 kbps 2-pass, AAC 192.

## Szenen (12)

hook, tank, menge, welle, opfer, folge, warum, leck, firma, regeln, loop, outro. Tabelle: `vox-plan.md`.

## Bilder

**2 KI-Bilder** (ElevenLabs gpt-image-2.5-sunburst, je 190 Credits, zusammen 380; Schaetzung vorher je 190). `python3 gen/bilder_sirup.py` (Abzuege, Papier-Sticker, Collage, credits.json), DANACH `python3 -I gen/freistellen_sirup.py` (Freisteller, traegt sich in bilder.json + credits.json ein).
- Echte Fotos, gemeinfrei (Rohdateien `archiv/roh/`, Nachweise in `archiv/credits.json`):
  - `loc-anrc-14968.jpg`: Library of Congress, American National Red Cross Collection, „Boston, Mass. Boston molasses explosion“, https://www.loc.gov/item/2017679979/ („No known restrictions on publication“, Master-TIFF). -> p-strasse, o-rotkreuz (rembg + Dach-Polygon von Hand), Collage strasse/truemmer/wagen/gleise.
  - `bca-9800-018-054.jpg`: City of Boston Archives 9800-018-054, „The Boston Elevated Railway after the Molasses Flood, January 1919“, ueber archive.org `historic-boston-early-photographs` (Public Domain Mark). -> p-hochbahn, Collage hochbahn.
  - `enr-1919-974.jpg` / `enr-1919-975.jpg`: Engineering News-Record Bd. 82, 15.05.1919, S. 974-975 (B. S. Brown, „Details of the Failure of a 90-Foot Molasses Tank“), Scan der Boston Public Library auf archive.org `engineeringnewsr1919brow`; US-Veroeffentlichung 1919 = gemeinfrei. -> p-wrack (Fig. 4), p-nieten (Fig. 2), Collage stuetze/dach/mantel/bleche/lageplan/nieten.
  - `habs-ma0258-079997.jpg`: Library of Congress, Historic American Buildings Survey MA-879, Mietshaus („Triple Decker“) 1667 Cambridge Street, Cambridge MA, https://www.loc.gov/item/ma0258/ („No known restrictions on images made by the U.S. Government“). -> o-haus (rembg + Polygon, Dachkanten per Helligkeitsprofil vermessen; oben schneidet der Filmrand die Dachecke ab).
  - `habs-md0917-084422.jpg`: Library of Congress, HABS MD-329-3, Schwimmhalle der U.S. Naval Academy (McDonough Hall, Annapolis), https://www.loc.gov/item/md0917/ (wie oben). -> p-becken (Abzug mit weissem Rand, Bahnen und Schwimmer sichtbar), 3x gestaffelt in `menge`.
  - ENR S. 974/975 auch als Papier-Sticker: o-plan (Fig. 1 Lageplan), o-rechnung („90 x 48.83 x 90/2 = 198,000 lb.“), o-name („By Burtis S. Brown, Consulting Engineer“, gruener Haken).
- KI-Bilder (Nachweis „KI-Bild (ElevenLabs)“ in credits.json und in der senkrechten Quelle): `ki-elevenlabs-tank.png` -> o-tank-braun (rembg) und o-tank (entsaettigte, kontrastgestreckte Kopie, gleiche Silhouette fuer den Wisch; der KI-Tank ist breit und flach, 2,3 : 1, Seitenansicht); `ki-elevenlabs-welle.png` -> o-welle. Ein gemeinfreies Foto des intakten Purity-Tanks war nicht erreichbar, von der Welle gibt es keins.
- Fakten im Bild: 15.01.1919 (Britannica, Boston.gov, ENR 1919), 8,7 Mio. L = 2,3 Mio. Gallonen (ENR 1919 „2,300,000 gal.“, Boston.gov/Britannica), 56 km/h = 35 mph (Britannica, Boston.gov), Purity Distilling Company als Betreiber (ENR 1919, Britannica).

## Ton (`ton/`)

- SFX wie hubble (Chris Moran): Bleistift bei Kreis/Kreuz/Haken/Pfeil/Bemassung/Tempo-Strichen/Tropfen, Pop bei Stickern (enno pop_real), Papier bei Streifen, Tastenanschlag je Buchstabe (ennos typing.wav), Ausloeser beim Blitz, Filzstift beim Callout, leiser Whoosh beim Wisch, Tap bei Ringen/Logo, Klick beim Folgen-Knopf, tiefer Whoosh als J-Cut vor jedem Schnitt. Quellen: `ton/credits_sfx.json`.
- Musik: eigene Komposition `ton/music_sirup.py`, **B-Dur 118 bpm** (02.12., vorher 108) (apollo D 100, wright F 96, penicillin G 92, hubble A 104). Zonen: Funken bei menge/welle, leise bei opfer und folge, sonst voll ab warum (Funken beim braunen Anmalen), Schluss-Akkord auf „folgen“.
- earshot 02.12.: Musik „uplifting and hopeful“ (z 2,3) + „celebratory and joyful“ (2,2), „sad“ 2,1 (kein Treffer); Mix: 98 % der 48 SFX-Ereignisse innerhalb 100 ms an einem Einsatz, Median 24 ms. Der Wind-Whoosh bei 12,28 s ist leise (nur Pegelanstieg).
