# 08-napoleon "Napoleon war nicht klein": Befehle für den PC (Windows, PowerShell)

Welt `napoleon_klein` (`tools/blender/lib/napoleon_klein.py`: Paris um 1805 mit dem Palasthof (Fassade mit Pavillon,
Uhr und Kuppel, Terrasse, Schilderhäuschen, Brunnen, Kutsche, Wache, Triumphbogen im Gitter, Pariser Häuser) und der
MESSLATTE an der Fassade; das Heerlager auf den Klippen am Ärmelkanal (Zelte, Lagerfeuer mit Sitzstämmen, Hütten,
Wagen, Trommeln, alter Turm, gegenüber die weißen Klippen Englands, Segelschiffe ohne Flaggen); eine Londoner Straße
mit Backsteinhäusern und dem Schaufenster der DRUCKEREI voller Karikaturen; innen die Druckerei (Zeichenpult,
Handpresse mit beweglichem Hebel und Tiegel, wachsender Stapel, Kreidestrich "1,57 m" an der Wand), der Kartenraum
und das Zimmer auf der Insel (Kerzen, Fenster aufs Meer, Tisch mit Napoleons Mantel und Hut: keine Leiche, kein Bett)),
Figuren `tools/blender/lib/napoleon_people.py` (Napoleon im grauen Mantel mit eigenem Zweispitz ohne Trikolore-
Kokarde, Generäle, Soldaten und ein Korporal mit zwei Streifen, sehr große Gardisten (Maßstab 1,25) mit Bärenfellmützen,
der englische Karikaturist, der Drucker, Londoner, der Arzt, ein normaler Franzose; Requisiten: Messstäbe 5 Fuß 2 Zoll
in englischer und französischer Länge, Schilder ENGLAND / FRANKREICH, Notizbuch, Feder, Zeitung, gerahmte Karikatur,
Lorbeerkranz, Spielfiguren), Texturen `tools/textures/make_textures_napoleon.py` (alles `nk_*`, Napoleons Kleidung
aus den vorhandenen `ti_napo_*`), 29 Shots in `shots.py` (43,7 s Platzhalter-Timing). Shot 1 ist der Globus-Hook
(`lib/globe.py`).
Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio`. Alle Befehle aus diesem Ordner.

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

## 0. Texturen (einmal, falls `assets/textures/nk_*.png` fehlen; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_napoleon.py
```

Die Erdkarte für den Globus (`assets/textures/earth_napoleon.jpg` + `.json`) und Napoleons Kleidung
(`assets/textures/ti_napo_*.png`) liegen schon im Repo.

## 1. Welt bauen (einmal, und nach jeder Änderung an napoleon_klein.py / napoleon_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world napoleon_klein --out assets/blender/napoleon_klein.blend
```

## 2. Shot-Check in Blender (Blockaden, Gesicht unter der Untertitel-Linie, Spiegelschrift ...)

```powershell
& $B -b assets/blender/napoleon_klein.blend -P tools/blender/check_shots.py -- --video videos/08-napoleon --shots 1-29
```

Vorschaubilder mit der Untertitel-Linie: `renders/08-napoleon/check/shotNN.png`.
Diese Welt wurde noch NIE in echtem Blender gebaut (nur der Mock-Check lief). Zuerst anschauen:
- 1 (Globus: FRANKREICH füllt das Bild? `view_deg=14` sonst anpassen; "KLEIN?" mit rotem X) und 2 (Sturz von oben
  auf den Palasthof, Kamera kippt zu Napoleon auf der Terrasse: passt der Übergang?),
- 3 (Kartentisch: die Hand des Generals und die blauen Figuren passen nur ungefähr zusammen; Karte richtig herum),
- 5 (der Karikaturist hält die Zeichnung: Blatt in beiden Händen, vor der Brust, Gesicht frei?),
- 6 (Handpresse: Hebel in der Hand des Druckers? Drucker steckt nicht im Tisch / in der Presse?),
- 7 bis 10 (Lagerfeuer: Dreibein und Topf sind ausgeblendet; Feuer vor der Linse? "KLEINER KORPORAL" ganz im Bild?
  Streifen auf dem Ärmel in 8 lesbar? das rote X in 10 genau vor dem Messstab?),
- 12 und 13 (die Riesen mit Bärenfellmützen: Mützen oben abgeschnitten? Gesichter groß genug in der Totale 13?),
- 15 (Drucker hängt den Rahmen ins Fenster: Hände nur ungefähr am Rahmen),
- 16 bis 18 (Inselzimmer: Kerzenlicht hell genug? der Stab in 18 in der Hand, steckt nicht im Boden?),
- 19 bis 22 (Stäbe an der Wand: Kreidestrich "1,57 m" genau auf Höhe der Stabspitze, Schilder ENGLAND / FRANKREICH
  lesbar, der französische Stab sichtbar länger),
- 23 bis 26 (Messlatte: Napoleons Kopf auf 1,68; der Kopfschieber liegt auf den Haaren auf; der Franzose etwas
  kleiner),
- 27 (der Lorbeerkranz sitzt auf dem Kopf, schneidet ihn nicht), 28/29 (Zeigen auf uns, Hand im Mantel).
Erwartete Meldungen sind in `CHECK_OK` freigegeben: kein Gesicht im Globus (1) und am Anfang des Sturzes (2).
Alles andere sollte ohne Meldung durchgehen; Meldungen hier sind echte Fehler (Kamera-Positionen in `shots.py`).

## 3. Standbilder (z. B. Shot 2, 7, 12, 17, 20, 24, 27)

```powershell
& $B -b assets/blender/napoleon_klein.blend -P tools/blender/render_shot.py -- --video videos/08-napoleon --shots 2,7,12,17,20,24,27 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/08-napoleon/stills | Out-Null
Copy-Item renders/08-napoleon/preview/shot02.png, renders/08-napoleon/preview/shot07.png, renders/08-napoleon/preview/shot12.png, renders/08-napoleon/preview/shot17.png, renders/08-napoleon/preview/shot20.png, renders/08-napoleon/preview/shot24.png, renders/08-napoleon/preview/shot27.png renders/08-napoleon/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py` (Shot 24 mit aufliegendem Kopfschieber, Shot 27 mit Kranz auf dem Kopf).
Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/08-napoleon --blend assets/blender/napoleon_klein.blend --quality preview --shots 2,7,12,17,20,24,27 --still --blender $B
```

## 4. Ganzes Video (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/08-napoleon --blend assets/blender/napoleon_klein.blend --quality final --blender $B
python tools/montage/join_clips.py videos/08-napoleon --quality final
```

Ergebnis: `videos/08-napoleon/08-napoleon_images.mp4` (nur Bild). Ton, Musik, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/08-napoleon` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).
Musik an (kein `--no-music`).

## Geräusche

`sfx_story.json` nutzt `pop_real.wav` (nur auf Pop-Texten: FRANKREICH, KLEIN?, KLEINER KORPORAL, Herz, rotes X,
5 FUSS 2 ZOLL, 1,57 m, WINZIG!, 1,68 m, KAISER), `whoosh_real.wav` (der Sturz vom Himmel in Shot 2) und
synthetische Geräusche aus `videos/08-napoleon/sfx/` (Zeitung/Zeichnung, Figuren auf der Karte, Handpresse,
Lagerfeuer, jubelnde Soldaten, Schritte auf Kies, Holz auf Holz, Feder im Notizbuch). Ding, Riser und Shutter setzt
`mix_enno.py` selbst. Die .wav sind nicht in git: vor `mix_enno.py` einmal erzeugen:

```powershell
python videos/08-napoleon/make_sfx.py
```

## Timing

`words.json` / `timing.json` sind ein PLATZHALTER (3,39 Wörter/s, 43,7 s). Mit der echten Stimme
(`videos/08-napoleon/voice_final.wav` + echte `words.json`) das Timing neu rechnen und danach Check und Stills
wiederholen:

```powershell
python tools/montage/cue_timing.py videos/08-napoleon --pad-end 0.3
```

Die Shots hängen an Wörtern (`fw("klein")`, `fw("kleinen")`, `fw("nichts")`, `fw("riesige")`, `fw("Fünf")`,
`fw("siebenundfünfzig")`, `fw("Winzig")`, `fw("achtundsechzig")`, `fw("Kaiser")`, ...) und passen sich an. Alle
Geräusche hängen an Wörtern (mit kleinen Offsets) und wandern mit; fest ist nur der Pop auf das FRANKREICH-Label
(0,7 s). Die Offsets der Holz-, Pressen- und Jubel-Geräusche sind auf das Platzhalter-Timing gerechnet: mit der
echten Stimme kurz gegenhören.

Inhalt: respektvoll. Napoleon ist immer würdevoll (stolz, entschlossen, lächelnd, ein kleines Schmunzeln); der
winzige, wütende Zwerg existiert nur als englische Zeichnung. Keine Flaggen, keine Trikolore (auch keine Kokarden in
Landesfarben), kein Union Jack, keine Wappen; keine Waffen, keine Gewalt, niemand liegt tot irgendwo: der Arzt misst
den Mantel auf dem Tisch. Schrift nur kurz und deutsch (DRUCKEREI, BÄCKER, TEE, WACHE, ZEITUNG, ENGLAND,
FRANKREICH, 1,57 m, 1,68 m), alle Schilder einseitig. Der Messstab wächst nicht aus dem Boden: er wird von oben
abgestellt; der Kopfschieber wird von Napoleon heruntergedrückt.
