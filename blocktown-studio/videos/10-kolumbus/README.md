# 10-kolumbus "Kolumbus wollte nie beweisen, dass die Erde rund ist": Befehle für den PC (Windows, PowerShell)

Welt `kolumbus1492` (`tools/blender/lib/kolumbus1492.py`: eine spanische Hafenstadt um 1490 mit Platz, Brunnen,
Orangenbäumen, Obstständen, Bücherstand mit Lesepult und aufgeschlagenem alten Buch, der UNIVERSITÄT im Norden,
Glockenturm (ohne Kreuz), weißen Häusern mit Balkonen, Hafen mit Kai, Lagerhäusern, Fässern, Kisten, Ruderbooten und
der Karavelle am Kai, Windmühlen auf den Hügeln; innen der Saal der Gelehrten (Gewölbe, lange Tafel mit Globus,
Büchern und Kerzen, die große SEEKARTE an der Nordwand: SPANIEN rechts = Osten, ASIEN links = Westen, gestrichelte
Route nach Westen), die Schreibstube des Schriftstellers von 1828 (Stehpult, Kerze, Schrank mit dem Seitenstapel),
die Marmorterrasse der alten Griechen über dem Meer, der Laderaum der Karavelle (Fässer, Hängematte, Laterne) und die
tropische Küste (Strand, Palmen, Dschungel, grüne Hügel ohne Ende, die Karavelle in der Bucht)),
Figuren `tools/blender/lib/kolumbus_people.py` (Kolumbus (grau-weißes Haar, rotbrauner langer Rock, ohne Hut), Gelehrte in Talaren, der
Schriftsteller im Gehrock, zwei Griechen, Matrosen, ein Student, Leute aus der Stadt; Requisiten: Globen auf Ständer
und in der Hand, Zirkel, Blätter und Karten, Feder, Kerze, Schiffsmodell, Fass mit Deckel, Brotsack, Zeigestab;
Gesten: zeigen, präsentieren, grübeln, Achselzucken mit beiden Armen, Lachen, Kopfschütteln, Abwinken, Klopfen,
Kopfkratzen, Heranwinken, Schreiben), Texturen `tools/textures/make_textures_kolumbus.py` (alles `ko_*` und
`face_ko_*`), 31 Shots in `shots.py` (44,9 s Platzhalter-Timing). Shot 1 ist der Globus-Hook (`lib/globe.py`, Patch
`earth_kolumbus`).
Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio`. Alle Befehle aus diesem Ordner.

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

## 0. Texturen (einmal, falls `assets/textures/ko_*.png` fehlen; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_kolumbus.py
```

Die Erdkarte für den Globus (`assets/textures/earth_kolumbus.jpg` + `.json`) liegt schon im Repo.

## 1. Welt bauen (einmal, und nach jeder Änderung an kolumbus1492.py / kolumbus_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world kolumbus1492 --out assets/blender/kolumbus1492.blend
```

## 2. Shot-Check in Blender (Blockaden, Gesicht unter der Untertitel-Linie, Spiegelschrift ...)

```powershell
& $B -b assets/blender/kolumbus1492.blend -P tools/blender/check_shots.py -- --video videos/10-kolumbus --shots 1-31
```

Vorschaubilder mit der Untertitel-Linie: `renders/10-kolumbus/check/shotNN.png`.
Diese Welt wurde noch NIE in echtem Blender gebaut (nur der Mock-Check lief). Zuerst anschauen:
- 1 (Globus: Südspanien füllt das Bild? `view_deg=14` sonst anpassen; KOLUMBUS-Pin über Palos/Huelva, SPANIEN-Label)
  und 2 (senkrechter Sturz auf den Platz, Kamera kippt zum Studenten am Bücherstand: passt der Übergang?),
- 3 (Buch in Nahaufnahme: ist das Bild der lachenden Gelehrten groß genug und nicht vom Arm verdeckt?),
- 4 (über Kolumbus' Schulter: die drei Gelehrten lachen; Kolumbus ist nur von hinten zu sehen, absichtlich),
- 5 (die Scheibe neben dem Kopf des Gelehrten: in der Hand, nicht im Gesicht; "SCHEIBE?" ganz im Bild),
- 6/7 (Feder in der Hand; die Seiten fliegen auf den Stapel im Schrank, landen nicht daneben; "1828" lesbar),
- 11 (Kai: Globus auf der Kiste/dem Fass, die Hand am Globus; Karavelle dahinter im Bild),
- 13/14/16/17/19/20 (Seekarte: Schiffsmodell liegt auf der Karte, nicht davor schwebend; Finger folgt der roten
  Pfeilspitze in 17; "4.000 KM" / "20.000 KM" über der Untertitel-Linie; die Karte hängt 2 cm in der Täfelung),
- 15 (der Globus schrumpft in der Hand: Hand bleibt am Globus?),
- 21 (Fassdeckel in der Hand; Gesicht nah am oberen Rand, ca. 70 % Höhe) und 22 (leerer Sack hängt am Balken),
- 23 (schneller Schwenk um den Ausguck: Seil/Wanten nicht durch den Matrosen; Küste am Ende im Bild),
- 24 (Deck: das Land hinten im Bild?), 25 (Schiff fährt auf die Küste zu, "AMERIKA" groß über dem Land),
- 26 bis 31 (Strand: die Karte schwebt in der Hand (nicht angehängt, kann 1 bis 2 cm wandern); Kopfkratzen ohne
  Hand im Gesicht; "ASIEN?" ganz im Bild; Heranwinken nicht in die Linse; letzter Shot mit Kolumbus im Bild).
Erwartete Meldungen sind in `CHECK_OK` freigegeben: kein Gesicht im Globus (1), am Anfang des Sturzes (2) und in der
Buch-Nahaufnahme (3); Rücken in 4 (über die Schulter); Rücken und kein Gesicht in 23 (Ausguck von hinten im Schwenk) und 25 (Mannschaft
klein auf dem fernen Schiff). Alles andere sollte ohne Meldung durchgehen; Meldungen hier sind echte Fehler (Kamera-Positionen
in `shots.py`).

## 3. Standbilder (z. B. Shot 3, 7, 15, 17, 20, 23, 25, 29)

```powershell
& $B -b assets/blender/kolumbus1492.blend -P tools/blender/render_shot.py -- --video videos/10-kolumbus --shots 3,7,15,17,20,23,25,29 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/10-kolumbus/stills | Out-Null
Copy-Item renders/10-kolumbus/preview/shot03.png, renders/10-kolumbus/preview/shot07.png, renders/10-kolumbus/preview/shot15.png, renders/10-kolumbus/preview/shot17.png, renders/10-kolumbus/preview/shot20.png, renders/10-kolumbus/preview/shot23.png, renders/10-kolumbus/preview/shot25.png, renders/10-kolumbus/preview/shot29.png renders/10-kolumbus/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py` (Shot 17 und 20 mit fertigem Pfeil und Pop-Text, Shot 25 mit AMERIKA).
Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/10-kolumbus --blend assets/blender/kolumbus1492.blend --quality preview --shots 3,7,15,17,20,23,25,29 --still --blender $B
```

## 4. Ganzes Video (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/10-kolumbus --blend assets/blender/kolumbus1492.blend --quality final --blender $B
python tools/montage/join_clips.py videos/10-kolumbus --quality final
```

Ergebnis: `videos/10-kolumbus/10-kolumbus_images.mp4` (nur Bild). Ton, Musik, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/10-kolumbus` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).
Musik an (kein `--no-music`).

## Geräusche

`sfx_story.json` nutzt `pop_real.wav` (nur auf Pop-Texten: KOLUMBUS/SPANIEN-Pin, SCHEIBE?, 1828, KUGEL, ZU KLEIN,
4.000 KM, 20.000 KM, AMERIKA, ASIEN?), `whoosh_real.wav` (der Sturz in Shot 2 und der schnelle Schwenk um den
Ausguck in Shot 23) und synthetische Geräusche aus `videos/10-kolumbus/sfx/` (Lachen der Gelehrten, Feder auf
Papier, Seiten und Karten, Globus drehen, Streitgemurmel, Klopfen auf Tisch und Karte, Schiffsmodell gleitet über die
Karte, schrumpfender Globus, Pfeile zeichnen, Fassdeckel, Wind im Ausguck, Bugwelle, jubelnde Matrosen, Kolumbus
lacht). Ding, Riser und Shutter setzt `mix_enno.py` selbst. Die .wav sind nicht in git: vor `mix_enno.py` einmal
erzeugen:

```powershell
python videos/10-kolumbus/make_sfx.py
```

## Timing

`words.json` / `timing.json` sind ein PLATZHALTER (153 Wörter, 44,2 s Sprache, 44,9 s mit Ende). Mit der echten
Stimme (`videos/10-kolumbus/voice_final.wav` + echte `words.json`) das Timing neu rechnen und danach Check und Stills
wiederholen:

```powershell
python tools/montage/cue_timing.py videos/10-kolumbus --pad-end 0.3
```

Die Shots hängen an Wörtern (`fw("Scheibe")`, `fw("zweihundert")`, `fw("Kugel")`, `fw("Westen")`, `fw("Asien")`,
`fw("klein")`, `fw("viertausend")`, `fw("Unsinn")`, `fw("recht")`, `fw("zwanzigtausend")`, `fw("Amerika")`, ...) und
passen sich an. Alle Geräusche hängen an Wörtern (mit kleinen Offsets) und wandern mit; fest ist nur der Pop auf die
Pins im Globus (1,0 s). Die Offsets von Federkratzen, Seiten, Globus drehen, Klopfen und Schiffsmodell sind auf das
Platzhalter-Timing gerechnet: mit der echten Stimme kurz gegenhören. Mehrere Shots sind kurz (3, 4, 10, 11, 16, 19,
22, 26, 27, 29 mit 1,0 bis 1,2 s); wird die echte Stimme schneller, `CUES` in `shots.py` zusammenlegen statt Shots
unter 1 s laufen zu lassen.

Inhalt: Die Seekarte ist geografisch richtig: SPANIEN rechts (Osten), ASIEN links (Westen), das Schiffsmodell und die
Pfeile laufen nach links = Westen. Der kurze rote Pfeil (4.000 KM, Kolumbus' Rechnung) endet mitten im Ozean, der
lange blaue (20.000 KM) reicht bis ASIEN. Respektvoll: die Gelehrten lachen und widersprechen, haben aber recht;
Kolumbus ist stolz und entschlossen, am Ende erleichtert. Keine Flaggen, keine Kreuze auf Segeln oder Turm, keine
Wappen, keine Waffen, keine Gewalt; die Menschen an der Küste kommen nicht vor (nur Land, Strand, Palmen). Schrift nur
kurz und deutsch (UNIVERSITÄT, BÜCHER, HAFEN, SPANIEN, ASIEN), alle Schilder einseitig. Innenräume mit negativer
Belichtung (Saal -0,3, Schreibstube -0,35, Laderaum -0,3).
