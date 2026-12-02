# Short 03.12.2026: "Die Tulpe, so teuer wie ein Haus" (Schluessel `tulpen`)

**Podcast:** „Allgemeinwissen klar und deutlich“ · **Format:** 9:16 · 1080x1920 · 25 fps · **Skript:** `../skripte.md` (ElevenLabs-Block, schneller Block ohne Pausen)

Kopie des Pakets `../../2026-12-02/ae-sirup` (Git 8ef3909) mit allen Verbesserungen vom 02.12.: echter Textabgleich in `gen/words_tulpen.py` (difflib, verschobene Saetze), Szenen-Reihenfolge-Pruefung in `gen/gen_tulpen.py`, Stift-Toene nur je sichtbar gezeichneter Ebene (hoechstens 0,9 s), Musik 16,5 LU unter der Stimme. Dazu die PC-Fixes vom 02.12. fest eingebaut (`jsx/tulpen_lib.jsx`): Callout dunkelt das GANZE Bild ab (nicht nur die Bildflaeche), Glanz laeuft nur einmal kurz und dezent. Szenen, Bilder und Musik sind neu.

**Stil (enno 25./26./28.11., Memory feedback-shorts-lebendiger-vox)**
- Hintergrund je Szene: Precomp `BG <szene>` mit 3 Graustufen-Archivbildern (`archiv/g-*.png`) + Tint + Grunge, SCHWARZ/WEISS im Wechsel je 2 Szenen (Outro schwarz).
- Vordergrund MITTIG (x 540), **nur echte gemeinfreie Bilder**: Freisteller (zwei Marrel-Tulpen, Huis Bartolotti), Papier-Sticker (Textblatt 1637, Zwiebel aus dem Hortus Floridus 1614), Abzuege, wo das Bild selbst die Aussage ist. **Keine KI-Bilder (0 Credits)**, nichts Gegenstaendliches gezeichnet; gezeichnet sind nur Vox-Geraete (Kreise, Pfeile, Kreuz, Lupe, Tempo-Striche, Callout).
- Sticker schweben nach dem Auftritt weiter (`schweben()`).
- **Text nur mit neuer Info**, Schreibmaschine (`vTipp`) oder Serifenzahl (`vZahl`), jeder Buchstabe mit Tastenanschlag: 5.000 Gulden, um 1640, Zimmermann 1694, Winter 1636/37, Haarlem 3.2.1637, Charles Mackay 1841, Anne Goldgar 2007.
- Erstes Bild = die Tulpe aus Satz 1, das Haus ploppt auf „Haus“. Loop-Szene: dieselbe Tulpe, dazu die Akte klein.

**Stand 02.12. (v1, PLATZHALTER-Zeiten 3,6 Woerter/s, 132 Woerter):** Master 37,88 s. Mock: 0 Fehler / 0 ABGESCHNITTEN / 0 KNAPP, alle Pruefungen 0 (TIPPTON 78 Anschlaege). Vorschau: `out/vorschau_v1.jpg` (je Szene kurz vor dem Schnitt). Noch keine Stimme, daher keine Mischung.

Szenen (s): hook -3,08 · selten -5,16 · preis -9,08 · wirtshaus -10,68 · winter -13,08 · zettel -16,28 · folge -17,56 · auktion -21,40 · mythos -23,68 · akten -29,32 · loop -32,88 · outro -37,88.

## Wenn das Audio da ist

Stimme nach `../audio-tulpen/voice.mp3`. Dann:

1. `python3 gen/asr_tulpen.py` (faster-whisper small, numpy-Weg ueber ffmpeg) -> `data/words_whisper.json`
2. `mkdir -p audio && python3 gen/words_tulpen.py --asr` -> `audio/tulpen_voice.wav`, `data/words.json`, `data/text_gesprochen.txt` (Skript-Schreibweise per difflib, auch wenn enno einen Satz verschiebt).
3. `python3 gen/gen_tulpen.py && python3 gen/gen_tulpen.py --cloud`. Meldet gen „Wort nicht gefunden“ oder „Szenen nicht in Sprech-Reihenfolge“: Anker anpassen, nicht den Text erzwingen. „zehn“ kann als „10“ kommen (Anker kennt beides).
4. `node ton/events_tulpen.js && python3 -I ton/sfx_tulpen.py && python3 ton/music_tulpen.py && python3 ton/mix_tulpen.py` -> `audio/tulpen_mix.wav` (-14 LUFS, TP -1,3, Musik 16,5 LU unter der Stimme)
5. `node gen/aemock.js`: 0 Fehler / 0 ABGESCHNITTEN / 0 KNAPP, alle Pruefungen 0. Kurze Szenen mit Platzhalter: `folge` 1,28 s, `wirtshaus` 1,60 s; mit der echten Stimme nachsehen.

## Bauen in After Effects (AE 2023)

Ziel ist das offene **`C:\Users\Enrico\Videos\Kurzvideos.aep`**. Der Build ersetzt nur seinen eigenen Top-Ordner `Short 03.12. Tulpen (tulpen)`.

0. Backup: `Kurzvideos.aep` -> `Podcast-Shorts\Backups\Kurzvideos_BACKUP_vor_tulpen_0312.aep`.
1. `jsx/HAND_plugin_check.jsx` (Effekte da? gebraucht u. a.: Linear Wipe, Turbulent Displace, Box Blur).
2. `node edit-tools\ae.mjs Podcast-Shorts\tage\2026-12-03\ae-tulpen\jsx\build_tulpen.jsx 900000` (PC-Pfad `C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-12-03/ae-tulpen/`).
3. `jsx/HAND_snap_tulpen.jsx`: Standbilder. Besonders pruefen: Schweben (Ausdruecke laufen nur in AE), Callout in `wirtshaus` (ganzes Bild dunkel, Loch auf dem Trinker), Lupen in `selten` und `akten`, Tempo-Striche in `zettel`.
4. Export nach „Render frei“: H.264 „Match Render Settings – 40 Mbps“, dann HandBrake 1080x1920, 25 fps, 7500 kbps 2-pass, AAC 192.

## Szenen (12)

hook, selten, preis, wirtshaus, winter, zettel, folge, auktion, mythos, akten, loop, outro. Tabelle: `vox-plan.md`.

## Bilder

**0 KI-Bilder, 0 Credits.** `python3 gen/bilder_tulpen.py` (Abzuege, Papier-Sticker, Collage, credits.json), DANACH `python3 -I gen/freistellen_tulpen.py` (Freisteller mit rembg/Polygon, traegt sich in bilder.json + credits.json ein). Wikimedia Commons ist aus der Cloud gesperrt und wurde nicht benutzt.
- Rijksmuseum Amsterdam (CC0, Linked-Art-API, Bilder ueber iiif.micr.io), Rohdateien `archiv/roh/rk-*.jpg`:
  - Jacob Marrel, Blatt aus einem Tulpenbuch, um 1640 (RP-T-1967-86, https://id.rijksmuseum.nl/200142727) -> p-tulpenbuch, o-tulpe2 („S. Petter“, rembg), Collage tulpenbuch.
  - Isaac Gosschalk, Huis Bartolotti an der Herengracht 170-172, 1862 (RP-T-1942-164-5(R), https://id.rijksmuseum.nl/200603871) -> o-haus (Polygon nach Ansehen mit Raster, Giebel mit Kuppel), Collage bartolotti.
  - Jan Luyken, Timmerman (Het Menselyk Bedryf), 1694 (RP-P-1936-458, https://id.rijksmuseum.nl/200223584) -> p-timmerman, Collage timmerman.
  - Adriaen van Ostade, Twee rokers en drinker in herberg, 1647 (RP-P-OB-12.662, https://id.rijksmuseum.nl/200127809) -> p-herberg, Collage herberg.
  - Hendrick Avercamp, Winter Landscape with Ice Skaters, um 1608 (SK-A-1718, https://id.rijksmuseum.nl/200108163) -> p-winter, Collage winter.
  - Flora's Mallewagen, 1637 (RP-P-OB-77.710, https://id.rijksmuseum.nl/200475627) -> p-malle, Collage malle; Tekstblad dazu (RP-P-OB-77.710A, https://id.rijksmuseum.nl/200499436) -> o-zettel (Papier-Sticker), Collage tekst.
  - Floraes Gecks-kap, 1637 (RP-P-OB-81.404, https://id.rijksmuseum.nl/200499435) -> p-gecks, Collage gecks.
  - In 't Jaar 1637, um 1789-1810 (RP-T-00-1720, https://id.rijksmuseum.nl/200309132) -> p-jaar (Folgen-Szene), Collage jaar.
  - Notarielle Akte zum Nachlass von Anna van der Does, Amsterdam 16.12.1677 (RP-D-2017-2291, https://id.rijksmuseum.nl/200688986) -> p-akte, Collage akte. Symbol fuer „die alten Akten“ (Goldgar hat Notariats- und Gerichtsakten der 1630er durchsucht; diese Akte ist von 1677).
- The Met (Open Access, CC0): Jacob Marrel, Four Tulips, um 1635-45 (https://www.metmuseum.org/art/collection/search/337769) -> o-tulpe („Joncker“, rembg).
- archive.org `hortusfloridusin00pass` (Getty Research Institute): Crispijn de Passe d. J., Hortus Floridus 1614, gemeinfrei -> o-zwiebel (Seite n66, gedreht, Hals nach oben), Collage hortus (n68).
- Fakten im Bild: 5.000 Gulden (Goldgar ueber Smithsonian Magazine + History.com), Winter 1636/37 (Wikipedia en „Tulip mania“ + Britannica), Haarlem 3.2.1637 (Wikipedia en + Spektrum.de), Charles Mackay 1841 (History.com + Smithsonian), Anne Goldgar 2007 (University of Chicago Press, Reviews in History). „um 1640“ und „Zimmermann, 1694“ sind Bildangaben des Rijksmuseums.

## Ton (`ton/`)

- SFX wie sirup (Chris Moran): Bleistift bei Kreis/Kreuz/Pfeil/Tempo-Strichen nur auf den sichtbar wachsenden Strichen, Pop bei Stickern (enno pop_real), Papier bei Streifen und Lupe, Tastenanschlag je Buchstabe (ennos typing.wav), Filzstift beim Callout, Tap bei Ring/Logo, Klick beim Folgen-Knopf, tiefer Whoosh als J-Cut vor jedem Schnitt. Quellen: `ton/credits_sfx.json`.
- Musik: eigene Komposition `ton/music_tulpen.py`, **C-Dur 120 bpm** (sirup B 118, apollo D 100, wright F 96, penicillin G 92, hubble A 104), Glockenspiel leiser (GLK 0.3). Zonen: Funken bei preis..zettel und akten..loop, leise bei folge, voll bei auktion/mythos, Schluss-Akkord auf „folgen“.
- earshot 02.12. (Musik allein, Platzhalter-Laenge): 116 bpm las „sad“ z 2,3 gleichauf mit „uplifting“ -> 120 bpm + GLK 0.3: „uplifting and hopeful“ z 2,2, „celebratory and joyful“ 2,1, „sad“ kein Treffer; Genre „cheerful ukulele music“ z 3,5. Mix-Pruefung (timeline/sheet) erst mit der echten Stimme.
