# 09-edison "Edison hat die Glühbirne nicht erfunden": Befehle für den PC (Windows, PowerShell)

Welt `edison1879` (`tools/blender/lib/edison1879.py`: Menlo Park mit Edisons langem weißem Holzlabor (zwei Stockwerke,
Vordach, Tür, die aufgeht, Schild LABOR), Maschinenhalle mit Schornstein, Büro, Lattenzaun, Reihe kleiner Häuser mit
Fenstern, die angehen, Gaslaternen, Telegrafenmasten, kleiner Bahnhof (BAHNHOF), Felder, Höfe, Hügel; Innenräume:
Edisons Labor (Labortisch mit Materialgläsern, Glühbirnen-Ständer, Messerschalter, Batteriegläser, Kiste mit
kaputten Birnen, Wanduhr mit Zeigern, Flaschenregale, kleine Orgel), Swans kleines Labor bei Nacht, der volle
Vortragssaal mit Bühne und Stufenreihen, der Gerichtssaal (ohne Flaggen), die Glühbirnenfabrik mit leuchtendem
Prüfregal; dazu eine englische Straße mit Kopfsteinpflaster, Backstein-Reihenhäusern, Gaslaternen, Uhrturm und Mond),
Figuren `tools/blender/lib/edison_people.py` (Edison, Joseph Swan mit großem Bart, drei Laborgehilfen, zwei
Reporter mit Melone, acht Leute aus dem Ort, der Richter mit Perücke; Requisiten: Glühbirne mit Glühfaden, der man
das Leuchten keyt, Plattenkamera auf Stativ, Magnesium-Blitz, Notizblock, Zeitung, Hammer, Kolben, Preisschild,
Birnenschachtel, Laternenstange), Texturen `tools/textures/make_textures_edison.py`, 29 Shots in `shots.py`
(43,8 s Platzhalter-Timing). Shot 1 ist der Globus-Hook (`lib/globe.py`).
Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio`. Alle Befehle aus diesem Ordner.

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

## 0. Texturen (einmal, falls `assets/textures/ed_*.png` / `face_ed_*.png` fehlen; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_edison.py
```

Die Erdkarte für den Globus (`assets/textures/earth_edison.jpg` + `.json`) liegt schon im Repo.

## 1. Welt bauen (einmal, und nach jeder Änderung an edison1879.py / edison_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world edison1879 --out assets/blender/edison1879.blend
```

## 2. Shot-Check in Blender (Blockaden, Gesicht unter der Untertitel-Linie, Spiegelschrift ...)

```powershell
& $B -b assets/blender/edison1879.blend -P tools/blender/check_shots.py -- --video videos/09-edison --shots 1-29
```

Vorschaubilder mit der Untertitel-Linie: `renders/09-edison/check/shotNN.png`.
Zuerst anschauen (die riskantesten Shots):
- 2 (Sturz von oben auf Menlo Park, Kamera kippt zum Labor: die Tür geht nach außen auf, Edison kommt aus dem dunklen
  Flur; Tür und Edison dürfen sich nicht schneiden; ein Torpfosten wird evtl. von `clear()` versteckt),
- 3 (Plattenkamera auf dem Stativ, Reporter mit dem Blitz über dem Kopf: sitzt die Rauchwolke über der Blitzpfanne?
  Stativbeine richtig?),
- 6 (die Fenster der Häuser gehen nacheinander an: hell genug bei Tag? die Frau auf der Veranda nicht hinter einem
  Pfosten),
- 7 (der Laternenanzünder: reicht der Haken an der Stange bis zur Laterne, geht die Flamme sichtbar aus?),
- 9 und 10 (die Birne in Edisons Hand neben dem Gesicht, nicht davor; der Messerschalter klappt runter, der Faden
  glüht: die Hand trifft den Schalter nur ungefähr),
- 11 (Faden glüht hell auf und stirbt mit kleinem Rauch, die kaputten Birnen erscheinen auf der Kiste, wenn die Hand
  unten ist),
- 13 (Zeitraffer: Uhrzeiger rasen, der Gehilfe auf dem Hocker nickt ein und schreckt hoch: sitzt er auf dem Hocker?),
- 17 bis 19 (Vortragssaal: die gerigten Zuschauer in Reihe 0/1 sitzen auf den Bänken, die einfachen Figuren dahinter
  mit Gesichtern; in 17 sieht man die vorderen Zuschauer von hinten (gewollt), Swan geht hinter dem Vorführtisch),
- 20 (der Richter sitzt hoch, der Hammer trifft genau bei "Gericht" den Block),
- 23 (zwei Arbeiter auf Leitern heben das Schild EDISWAN über den Laden: Schild ganz im Bild und lesbar, Hände am
  Schild; vorne der Handschlag),
- 26 (das Preisschild BILLIG fällt von oben ins Bild und pendelt aus: lesbar, nicht vor dem Gesicht),
- 27 bis 29 (Edison und Swan vor dem Zaun, Labor dahinter; "?" über Swan ganz im Bild).
Erwartete Meldungen sind in `CHECK_OK` freigegeben: kein Gesicht im Globus (1); BACK in 3 (die Reporter schauen
Edison an), 17 (vordere Zuschauer von hinten) und 23 (die Arbeiter auf den Leitern schauen zur Wand).

## 3. Standbilder (z. B. Shot 2, 3, 7, 10, 13, 17, 20, 23, 26)

```powershell
& $B -b assets/blender/edison1879.blend -P tools/blender/render_shot.py -- --video videos/09-edison --shots 2,3,7,10,13,17,20,23,26 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/09-edison/stills | Out-Null
Copy-Item renders/09-edison/preview/shot02.png, renders/09-edison/preview/shot03.png, renders/09-edison/preview/shot07.png, renders/09-edison/preview/shot10.png, renders/09-edison/preview/shot13.png, renders/09-edison/preview/shot17.png, renders/09-edison/preview/shot20.png, renders/09-edison/preview/shot23.png, renders/09-edison/preview/shot26.png renders/09-edison/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py` (Shot 10 nach dem Einschalten, Shot 20 nach dem Hammerschlag, Shot 23 mit
dem Schild oben, Shot 26 mit dem Preisschild im Bild).
Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/09-edison --blend assets/blender/edison1879.blend --quality preview --shots 2,3,7,10,13,17,20,23,26 --still --blender $B
```

## 4. Ganzes Video (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/09-edison --blend assets/blender/edison1879.blend --quality final --blender $B
python tools/montage/join_clips.py videos/09-edison --quality final
```

Ergebnis: `videos/09-edison/09-edison_images.mp4` (nur Bild). Ton, Musik, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/09-edison` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).
Musik an (kein `--no-music`).

## Geräusche

`sfx_story.json` nutzt `pop_real.wav`, `whoosh_real.wav` und synthetische Geräusche aus `videos/09-edison/sfx/`
(Labortür, Magnesium-Blitz, Bleistift, Gasflamme aus, Messerschalter mit Summen, durchbrennender Faden, Glas auf
Holz, rasende Uhr, jubelnde Leute, Zeitung, eilige Schritte auf Pflaster, Raunen im Saal, Applaus, EIN Hammerschlag).
Nur Geräusche zu dem, was man gerade sieht. Im Hook: ein Pop, wenn USA erscheint, ein leises Whoosh auf dem roten X
über EDISON; Pops auf 1878, HUNDERTE, 1879, JOSEPH SWAN, 700, HALTBAR und "?" (Ding, Riser und Shutter setzt
`mix_enno.py` selbst). Die .wav sind nicht in git: vor `mix_enno.py` einmal erzeugen:

```powershell
python videos/09-edison/make_sfx.py
```

## Timing

`words.json` / `timing.json` sind ein PLATZHALTER (3,25 Wörter/s, 43,8 s). Mit der echten Stimme
(`videos/09-edison/voice_final.wav` + echte `words.json`) das Timing neu rechnen und danach Check und Stills
wiederholen:

```powershell
python tools/montage/cue_timing.py videos/09-edison --pad-end 0.3
```

Die Shots hängen an Wörtern (`fw("Lampe")`, `fw("Strom")`, `fw("Gas")`, `fw("Hunderte")`, `fw("glüht")`,
`fw("brennen")`, `fw("siebenhundert")`, `fw("Gericht")`, `fw("zusammen")`, `fw("haltbar")`, `fw("billig")`,
`fw("kanntest")`, ...) und passen sich an. Alle Geräusche hängen an Wörtern und wandern mit; fest gesetzt ist nur der
Pop auf das USA-Label (0,7 s). Shot 1 (Globus) muss höchstens etwa 4,5 s lang bleiben (jetzt 3,95 s).

Inhalt: respektvoll, keine Flaggen, keine Waffen, keine Gewalt. Schrift nur kurz und deutsch (LABOR, BAHNHOF, LICHT!
auf der Zeitung, EDISWAN, BILLIG), alle Schilder einseitig (von hinten unsichtbar, nie gespiegelt). Der Name Swan
erscheint erst ab "Joseph Swan" (Shot 16): in Shot 15 ist er nur "ein anderer", ein Mann mit Zylinder in England. Im
Gericht schlägt der Richter genau einmal mit dem Hammer. Nichts wächst aus dem Boden: die kaputten Birnen werden von
Händen abgestellt, das Preisschild fällt von oben ins Bild, das Schild EDISWAN wird von zwei Arbeitern hochgehoben.
