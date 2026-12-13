# 07-tuerkei "Die Hauptstadt der Türkei ist nicht Istanbul": Befehle für den PC (Windows, PowerShell)

Welt `tuerkei1923` (`tools/blender/lib/tuerkei1923.py`: die alte Hauptstadt am Meer 1919 mit Kai, Booten,
Holzhäusern, Markt, Teehaus und dem Sultanspalast auf dem Hügel (Kuppeln und schlanke Türme, keine Symbole), runder
Steinturm, graue Kriegsschiffe ohne Flaggen; Innenräume Thronsaal und Kartenraum; die kleine Stadt in der trockenen
Steppe mit Burgberg, Lehmhäusern, Dorfplatz, Holzpodest, leerem Ortsschild und später der Baustelle mit Kran und neuen
Häusern), Figuren `tools/blender/lib/tuerkei_people.py` (Atatürk, der Sultan, Hofbeamte, fremde Soldaten ohne
Waffen, Offiziere, Leute aus der Stadt, Esel mit Karren), Texturen `tools/textures/make_textures_tuerkei.py`,
26 Shots in `shots.py` (38,5 s Platzhalter-Timing). Shot 1 ist der Globus-Hook (`lib/globe.py`).
Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio`. Alle Befehle aus diesem Ordner.

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

## 0. Texturen (einmal, falls `assets/textures/tk_*.png` fehlen; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_tuerkei.py
```

Die Erdkarte für den Globus (`assets/textures/earth_tuerkei.jpg` + `.json`) liegt schon im Repo.

## 1. Welt bauen (einmal, und nach jeder Änderung an tuerkei1923.py / tuerkei_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world tuerkei1923 --out assets/blender/tuerkei1923.blend
```

## 2. Shot-Check in Blender (Blockaden, Gesicht unter der Untertitel-Linie, Spiegelschrift ...)

```powershell
& $B -b assets/blender/tuerkei1923.blend -P tools/blender/check_shots.py -- --video videos/07-tuerkei --shots 1-26
```

Vorschaubilder mit der Untertitel-Linie: `renders/07-tuerkei/check/shotNN.png`.
Zuerst anschauen:
- 1 (Globus: TÜRKEI, rotes X auf ISTANBUL, "15 MIO."-Pin) und 2 (Sturz von oben auf die Stadt, Kamera kippt zum
  Palast: passt der Übergang zum Globus-Sturz? "500 JAHRE" ganz im Bild?),
- 3 und 5 (der Sultan sitzt auf dem Thron: Beine, Gewand und Thronsitz; der Brief in der Hand),
- 4 (der rote Reich-Umriss wischt über die Wandkarte, der Sultan zeigt mit dem Arm auf die Karte),
- 6 (zwei Leute von hinten am Kai, die Schiffe fahren vorbei: Schiffe ganz im Bild?),
- 12 und 13 (Kriegsschiff ganz nah am Kai; in 13 die Gangway: steht sie richtig zwischen Kai und Deck, laufen die
  Matrosen darauf?),
- 14 (Kartentisch: die Hand und der rote Marker passen nur ungefähr zusammen; Marker gut sichtbar, keine Namen auf
  der Karte),
- 16 (Atatürk auf dem Felsen: Felsbrocken nah an der Linse?),
- 17 (Esel mit Karren, der Junge daneben, der alte Mann auf der Bank),
- 21 (Enthüllung: das Tuch fällt genau auf "Ankara", das Schild ANKARA ganz im Bild und gut lesbar, Jubel),
- 22 und 23 (Kran: Seil und Haken hängen genau über dem Stockwerk, das Stück sinkt auf das Haus und wächst nicht aus
  dem Boden; Zeitraffer mit wanderndem Licht),
- 24 bis 26 (Tafel ISTANBUL | ANKARA ganz im Bild, Zeigen auf uns, "?" über Atatürk).
Erwartete Meldungen sind in `CHECK_OK` freigegeben: kein Gesicht im Globus (1) und in den Luftbildern (2, 15, 18,
23); in Shot 6 sieht man die zwei Leute am Kai von hinten (BACK, NO_FACE gewollt: sie schauen den Schiffen nach).

## 3. Standbilder (z. B. Shot 2, 5, 13, 14, 21, 22, 24)

```powershell
& $B -b assets/blender/tuerkei1923.blend -P tools/blender/render_shot.py -- --video videos/07-tuerkei --shots 2,5,13,14,21,22,24 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/07-tuerkei/stills | Out-Null
Copy-Item renders/07-tuerkei/preview/shot02.png, renders/07-tuerkei/preview/shot05.png, renders/07-tuerkei/preview/shot13.png, renders/07-tuerkei/preview/shot14.png, renders/07-tuerkei/preview/shot21.png, renders/07-tuerkei/preview/shot22.png, renders/07-tuerkei/preview/shot24.png renders/07-tuerkei/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py` (Shot 21 nach dem Fall des Tuchs, Shot 14 mit dem Marker in der Mitte).
Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/07-tuerkei --blend assets/blender/tuerkei1923.blend --quality preview --shots 2,5,13,14,21,22,24 --still --blender $B
```

## 4. Ganzes Video (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/07-tuerkei --blend assets/blender/tuerkei1923.blend --quality final --blender $B
python tools/montage/join_clips.py videos/07-tuerkei --quality final
```

Ergebnis: `videos/07-tuerkei/07-tuerkei_images.mp4` (nur Bild). Ton, Musik, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/07-tuerkei` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).
Musik an (kein `--no-music`).

## Geräusche

`sfx_story.json` nutzt `pop_real.wav`, `whoosh_real.wav`, die eingebauten `birds` / `boing` und synthetische
Geräusche aus `videos/07-tuerkei/sfx/` (Hafenwasser, Möwen, Schiffshorn, Thronsaal-Raumklang, Brief, Marschschritte,
Schritte, Marker auf der Karte, Steppenwind, Eselshufe mit Karren, jubelnde Menge, Tuch, Kranwinde, Steinblock,
Zeitraffer). Im Hook: ein Pop, wenn TÜRKEI erscheint, ein leises Whoosh auf dem roten X, ein Pop für den Pin
(Ding, Riser und Shutter setzt `mix_enno.py` selbst). Die .wav sind nicht in git: vor `mix_enno.py` einmal erzeugen:

```powershell
python videos/07-tuerkei/make_sfx.py
```

## Timing

`words.json` / `timing.json` sind ein PLATZHALTER (3,28 Wörter/s, 38,5 s). Mit der echten Stimme
(`videos/07-tuerkei/voice_final.wav` + echte `words.json`) das Timing neu rechnen und danach Check und Stills
wiederholen:

```powershell
python tools/montage/cue_timing.py videos/07-tuerkei --pad-end 0.3
```

Die Shots hängen an Wörtern (`fw("Istanbul")`, `fw("fünfhundert")`, `fw("Atatürk")`, `fw("Hauptstadt")`,
`fw("Ankara")`, `fw("getippt")`, ...) und passen sich an. Fast alle Geräusche hängen ebenfalls an Wörtern und
wandern mit; fest gesetzt sind nur der Pop auf das TÜRKEI-Label (0,7 s) und die Vögel (`birds`, 25,0-28,5 s und
33,4-37,8 s): ändert sich `timing.json`, die zwei Vogel-Zeiten nachziehen.

Inhalt: respektvoll. Atatürk ist immer würdevoll (ernst, entschlossen, stolz, lächelnd), nie komisch. Keine Flaggen,
keine Symbole (keine Halbmonde, keine Wappen), keine Logos; Schrift nur auf kurzen deutschen Schildern (HAFEN, TEE)
und am Ende auf der Tafel. Die fremden Soldaten tragen keine Waffen und marschieren nur, keine Gewalt. Der Name ANKARA
erscheint erst ab "Ihr Name ist Ankara" (Shot 21): vorher ist es nur "eine kleine Stadt" mit leerem Ortsschild und
eine Karte ohne Namen. Die neuen Häuser wachsen nicht aus dem Boden: der Kran hebt jedes Stockwerk vom Boden hoch
und setzt es ab.
