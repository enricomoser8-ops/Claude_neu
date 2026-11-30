# Short 29.11.2026: "Das kurzsichtige Fernrohr im All" (Schluessel `hubble`)

**Podcast:** „Allgemeinwissen klar und deutlich“ · **Format:** 9:16 · 1080x1920 · 25 fps · **Skript:** `../skripte.md` (ElevenLabs-Block, schneller Block ohne Pausen)

Kopie von `../../2026-11-27/ae-penicillin` (Stand 28.11. mit allen PC-Fixes vom 28.11.). Alle Szenen, Bilder und die Musik sind neu.

**Stil (enno 25./26./28.11.)**
- Hintergrund je Szene: Precomp `BG <szene>` mit 3 Graustufen-NASA-Bildern (`archiv/g-*.png`) + Tint + Grunge, SCHWARZ/WEISS im Wechsel je 2 Szenen (Outro schwarz).
- Vordergrund MITTIG (x 540), fast ueberall **ausgeschnittene Objekte** (`archiv/o-*.png`, NASA-Fotos mit rembg freigestellt, weisse Kontur, Schatten) oder eigene Grafiken (`f-sehtafel`, `f-haar`).
  Rechteck-Fotos nur, wo das Foto selbst die Aussage ist: M100 vorher/nachher, Saeulen/Deep Field/Carina, Hubble in der Ladebucht (Folgen-Szene).
- **Sticker schweben** nach dem Auftritt weiter (`schweben()` in `jsx/hubble_lib.jsx`: Ausdruecke auf Position ~8 px, Drehung 1-2 Grad, Skalierung atmet 1 %, sanft eingeblendet); Kind-Sticker mit eigener Frequenz = Parallaxe. Geraete haengen am Objekt und schweben mit.
- **Text nur mit neuer Info**, nur Schreibmaschine auf Papierstreifen (`vTipp`) oder Serifenzahl (`vZahl`), jeder Buchstabe mit Tastenanschlag (ennos typing.wav): 24.04.1990, 2,4 m, 2,2 µm, COSTAR, STS-61, „In der Bio“.
- Plugins/AE: CC Light Sweep (Glanz ueber den Spiegel), Glow (Deep Field), Linear Wipe (M100 vorher -> nachher), Roughen Edges + Turbulent Displace (Papier), Focus Hunting (Box Blur, kurz), Exposure-Blitz.
- Bildquelle senkrecht grau links, Untertitel von uns (aus `data/words.json`), rundes Logo oben links, Posterize 12, Grain, CA.

**PC-Fixes 28.11. (Render frei penicillin), hier und in ae-penicillin eingearbeitet:** aCalloutF-Feder <= 0,35 x Radius, vTipp-Streifen rc.width + 2 x size, Kreise erst nach dem Tippen, Pfeilziele aufs Objekt, Callout 70 %, Outro-Knopf y 1050 / „In der Bio“ y 1235, Mausklick -8 dB, Medaille/Metall-Pop -> Muenze, direkt nachfolgende Pop-Hits -> leises Papier (neu: nur bei <= 6 Frames Abstand), einzelnes „?“ ohne Anschlag (TIPPSTUMM).

**Stand 30.11.:** Paket auf den NEUEN Skript-Block (enno 30.11., Regeln `../../14-skripte-neu-2026-11-30.md`) umgestellt: 13 Szenen hook, start, luft, unscharf, spiegel, haar, folge, brille, mission (mit Astronaut-Sticker), scharf, heute, loop, outro; Platzhalter 130 Woerter, Master 37,32 s; Mock 0/0/0, alle Pruefungen 0, TIPPTON 39 Anschlaege; Vorschau out/vorschau_v2.jpg.

**Stand 28.11. (alt):** Stimme fehlt. Zeiten sind PLATZHALTER (3,6 Woerter/s, 128 Woerter, Master 36,76 s). Mock: 0 Fehler / 0 ABGESCHNITTEN / 0 KNAPP, alle Geometrie-Pruefungen 0, VIELFALT ok (23 Geraetearten), TIPPTON 39 Anschlaege geprueft. Musik und SFX sind auf die Platzhalter gerechnet, die Mischung wartet auf die Stimme.

## Wenn das Audio da ist

Stimme nach `../audio-hubble/voice.mp3`. Dann:

1. `python3 gen/asr_hubble.py` (faster-whisper small, numpy-Weg) -> `data/words_whisper.json`
2. `mkdir -p audio && python3 gen/words_hubble.py --asr` -> `audio/hubble_voice.wav`, `data/words.json`, `data/text_gesprochen.txt`.
   Ist der gesprochene Text gleich dem Skript, die „w“-Werte auf die Skript-Woerter setzen (Jahreszahlen als Ziffern), getrennte Tokens zusammenfuegen, verschmolzene trennen (Lehre 26./28.11.).
3. `python3 gen/gen_hubble.py && python3 gen/gen_hubble.py --cloud` (Anker suchen 1990/1993 als Ziffern ODER ausgeschrieben, Satzanfaenge auch klein). Meldet gen „Wort nicht gefunden“: Szene anpassen, nicht den Text erzwingen.
4. `node ton/events_hubble.js && python3 -I ton/sfx_hubble.py && python3 ton/music_hubble.py && python3 ton/mix_hubble.py` -> `audio/hubble_mix.wav` (-14 LUFS, TP -1,3, Musik 14,5 LU unter der Stimme)
5. `node gen/aemock.js` (zuletzt: TIPPTON prueft die Anschlaege): 0 Fehler / 0 ABGESCHNITTEN / 0 KNAPP, alle Geometrie-Pruefungen 0.

## Bauen in After Effects (AE 2023)

Ziel ist das offene **`C:\Users\Enrico\Videos\Kurzvideos.aep`**. Der Build ersetzt nur seinen eigenen Top-Ordner `Short 29.11. Hubble (hubble)`.

0. Backup: `Kurzvideos.aep` -> `Podcast-Shorts\Backups\Kurzvideos_BACKUP_vor_hubble_2911.aep`.
1. `jsx/HAND_plugin_check.jsx` (Effekte da? neu gebraucht: CC Light Sweep, Glow, Linear Wipe, Exposure).
2. `node edit-tools\ae.mjs Podcast-Shorts\tage\2026-11-29\ae-hubble\jsx\build_hubble.jsx 900000` (PC-Pfad `C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-11-29/ae-hubble/`).
3. `jsx/HAND_snap_hubble.jsx`: Standbilder. Besonders pruefen: Schweben (Ausdruecke laufen nur in AE, nicht im Mock), Wisch-Kante in `scharf`, Glanz in `spiegel`.
4. Export nach „Render frei“: H.264 „Match Render Settings – 40 Mbps“, dann HandBrake 1080x1920, 25 fps, 7500 kbps 2-pass, AAC 192.

## Szenen (13)

hook, start, luft, unscharf, spiegel, haar, folge, brille, mission, scharf, heute, loop, outro. Tabelle: `vox-plan.md`.

## Bilder

Keine KI-Bilder. `python3 gen/bilder_hubble.py` (Abzuege, Grafiken, Collage, credits.json) und DANACH `python3 -I gen/freistellen_hubble.py` (rembg-Sticker, traegt sich in bilder.json + credits.json ein).
- NASA (images.nasa.gov, gemeinfrei; Rohdateien `archiv/roh/nasa-<NASA-ID>.jpg`, Beschreibungen geprueft):
  - o-hubble: STS061-73-040 (Hubble vor dem Einfangen, 4.12.1993) · o-shuttle: S31-S-074 (Start STS-31 Discovery, 24.4.1990) · o-spiegel: 8109563 (Hauptspiegel bei Perkin-Elmer, 1981)
  - o-crew: STS061-S-002 (STS-61-Crew, 7 Astronauten) · o-astronaut: STS061-94-059 (Thomas Akers beim COSTAR-Einbau, 8.12.1993) · o-erde: AS17-148-22727 (Apollo 17)
  - p-m100-alt / p-m100-neu: 9408670 (M100, WF/PC1 vor / WFPC2 nach der Reparatur) · p-bucht: S82E5147 · p-saeulen: 9514774 (Saeulen der Schoepfung 1995, Bildunterschrift abgeschnitten)
  - p-deepfield: PIA12110 (Hubble Deep Field, NASA/STScI) · p-carina: GSFC_20171208_Archive_e002074 (Mystic Mountain 2010, NASA/ESA/STScI; ESA-Anteil CC BY 4.0 -> Nachweis „NASA/ESA/STScI“ steht im Bild)
  - Collage zusaetzlich: s31-s-064, 8108126, 7995584, 9400368, 9400254, s31-76-034, sts061-99-002
- Eigene Grafiken: f-sehtafel (untere Zeilen eingebacken unscharf), f-haar (Haar stark vergroessert, Kutikula).
- Fakten im Bild (je 2 Quellen): 24.04.1990 (Wikipedia en/de, NASA STS-31), 2,4 m Spiegel (NASA „8-foot diameter“, Wikipedia en „2.4 m“), 2,2 µm (NASA Servicing Mission 1, Wikipedia en „2200 nm“), COSTAR als „Brille“ (NASA Mirror Flaw, Wikipedia de), STS-61 / 7 Astronauten (NASA SM1, Wikipedia en STS-61).

## Ton (`ton/`)

- SFX wie penicillin (Chris Moran): Bleistift bei Kreis/Kreuz/Haken/Pfeil/Brille/Bemassung/Strichliste, Pop bei Stickern (enno pop_real), Papier bei Streifen, Tastenanschlag je Buchstabe, Schlag beim Spiegel-Slam, Ausloeser beim Blitz, leiser Whoosh beim Wisch, Tap bei Punkten/Logo, Klick beim Folgen-Knopf, tiefer Whoosh als J-Cut vor jedem Schnitt.
- Musik: eigene Komposition `ton/music_hubble.py`, A-Dur 104 bpm (apollo D 100, wright F 96, penicillin G 92), Zonen: Funken bei „luft“, leise bei unscharf..folge, voll ab brille, Schluss-Akkord auf „folgen“. earshot siehe unten.
- earshot 28.11. (Platzhalter 36,76 s, je 9-s-Fenster „sad melancholic“ vs „celebratory and joyful“): 0-9 s 2,2 vs 2,8 · 9-18 s 2,5 vs 2,7 (leise Zone) · 18-27 s 1,8 vs 2,2 · 27-36 s 1,9 vs 2,2; erkannt als „cheerful ukulele music“ (z 3,6). In keinem Fenster liegt „sad“ vorn. Varianten mit hellerer Gitarre / weniger Hall / 108-112 bpm / H-Dur waren nicht besser.
