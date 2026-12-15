# 11-panama "Der Panamahut kommt gar nicht aus Panama": Befehle für den PC (Windows, PowerShell)

Short (Reward B, keine Folge). Welt `panama1906` (`tools/blender/lib/panama1906.py`, Objekte `pa_`), sechs Orte:
der Hafenmarkt von Panama um 1850 (Hutstand mit Strohhüten, Obststand, Kolonialhäuser mit Balkonen, Kirchturm,
Raddampfer am Kai mit Gangway), der Dschungelpfad der Goldsucher (Palmen, Bananen, Farne, Wegweiser KALIFORNIEN),
die Kanal-Baustelle 1906 (Terrassen im roten Lehm, Dampfbagger mit Schaufel, die gräbt, schwenkt und in den Lorenwagen
kippt, kleine Lok mit Wagen auf Gleisen), der fertige Kanal mit Dampfschiff zwischen grünen Hügeln, eine Stadtstraße
(Zeitungsstand, Hutladen PANAMAHUT, Karte mit roter Route, Straßenbahn) und ein Dorf in Ecuador (Pfahlhäuser,
Toquilla-Pflanzen, Leine mit trocknenden Strohfasern, Vulkan; Tag/Nacht-Zeitraffer).
Figuren `tools/blender/lib/panama_people.py` (Roosevelt mit Schnurrbart, runder Brille und Panamahut, Goldsucher mit
Bettrolle, Hutverkäuferin, Kanalarbeiter, Fotograf mit Kastenkamera und Magnesium-Blitz, Leute in der Stadt, die
Flechterin mit Zopf, Dorfleute; Requisiten: Strohhut, halbfertiger Hut auf dem Hutstock, Toquilla-Blatt, Zeitung,
Schild ECUADORHUT, Schaufel, Spitzhacke, Goldpfanne, Münze). Texturen `tools/textures/make_textures_panama.py`,
28 Shots in `shots.py` (46,6 s Platzhalter-Timing). Shot 1 ist der Globus-Hook (`lib/globe.py`, rotes X über PANAMA,
Ecuador ohne Beschriftung).
Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio`. Alle Befehle aus diesem Ordner.

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

## 0. Texturen (einmal, falls `assets/textures/pa_*.png` / `face_pa_*.png` fehlen; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_panama.py
```

## 1. Welt bauen (einmal, und nach jeder Änderung an panama1906.py / panama_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world panama1906 --out assets/blender/panama1906.blend
```

## 2. Shot-Check in Blender (Blockaden, Gesicht unter der Untertitel-Linie, Spiegelschrift ...)

```powershell
& $B -b assets/blender/panama1906.blend -P tools/blender/check_shots.py -- --video videos/11-panama --shots 1-28
```

Vorschaubilder mit der Untertitel-Linie: `renders/11-panama/check/shotNN.png`.
Zuerst anschauen (die riskantesten Shots):
- 8 (Dampfbagger: die Schaufel gräbt, schwenkt und öffnet die Klappe über dem ersten Wagen; trifft der Lehm den
  Wagen, schneidet die Schaufel nicht in den Wagen oder in den Boden? Der Arbeiter vorne ganz im Bild?),
- 15 (Kastenkamera auf dem Stativ, Fotograf hält die Blitzpfanne hoch: sitzt die Rauchwolke über der Pfanne?
  Roosevelt auf dem Bagger-Deck mit dem Hut gut sichtbar, Gesicht nicht verdeckt?),
- 20 und 22 (die Flechterin auf dem Hocker am Hutstock: keine Beine durch den Pfosten, Hände am Hut; in 22 hält sie
  den feinen Hut schräg vor sich: Hut über der Untertitel-Linie, nicht vor dem Gesicht),
- 23 (Zeitraffer Tag/Nacht: in der Nacht hell genug? Lampe an, Gesicht lesbar, MONATE ganz im Bild),
- 7 (Männer mit Strohhüten gehen die Gangway hoch, einer winkt vom Deck: Füße auf der Gangway, nicht darin),
- 17 (Hutladen PANAMAHUT: die Schlange am Bildrand, der Herr probiert den Hut auf, der Hut gleitet auf den Kopf),
- 4 (Wegweiser KALIFORNIEN lesbar und nicht gespiegelt, der Goldsucher zeigt in Pfeilrichtung, nicht in die Linse),
- 6 und 26 (Hut aufsetzen: die Hand bringt den Hut zum Kopf, er sitzt danach richtig und verdeckt kein Gesicht),
- 18 (die rote Route wischt über die Karte von Ecuador nach Panama: ganz im Bild, über der Untertitel-Linie).
Erwartete Meldungen sind in `CHECK_OK` freigegeben: kein Gesicht im Globus (1), im Sturz auf den Markt (2), in den
Luftbildern 9 (Baustelle von oben), 10 (fertiger Kanal) und 19 (Flug nach Süden); BACK in 7 (die Männer auf der
Gangway gehen vom Kai weg, man sieht sie von hinten).

## 3. Standbilder (z. B. Shot 2, 4, 8, 13, 15, 17, 20, 22, 23, 25, 28)

```powershell
& $B -b assets/blender/panama1906.blend -P tools/blender/render_shot.py -- --video videos/11-panama --shots 2,4,8,13,15,17,20,22,23,25,28 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/11-panama/stills | Out-Null
Copy-Item renders/11-panama/preview/shot02.png, renders/11-panama/preview/shot04.png, renders/11-panama/preview/shot08.png, renders/11-panama/preview/shot13.png, renders/11-panama/preview/shot15.png, renders/11-panama/preview/shot17.png, renders/11-panama/preview/shot20.png, renders/11-panama/preview/shot22.png, renders/11-panama/preview/shot23.png, renders/11-panama/preview/shot25.png, renders/11-panama/preview/shot28.png renders/11-panama/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py` (Shot 8 nach dem Kippen, Shot 15 nach dem Blitz, Shot 23 am Anfang bei
Tag, Shot 25 mit dem Schild ECUADORHUT, Shot 28 mit dem "?").
Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/11-panama --blend assets/blender/panama1906.blend --quality preview --shots 2,4,8,13,15,17,20,22,23,25,28 --still --blender $B
```

## 4. Ganzes Video (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/11-panama --blend assets/blender/panama1906.blend --quality final --blender $B
python tools/montage/join_clips.py videos/11-panama --quality final
```

Ergebnis: `videos/11-panama/11-panama_images.mp4` (nur Bild). Ton, Musik, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/11-panama` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).
Musik an (kein `--no-music`).

## Geräusche

`sfx_story.json` nutzt `pop_real.wav`, `whoosh_real.wav` und synthetische Geräusche aus `videos/11-panama/sfx/`
(Markt-Gemurmel, Dschungel, Schritte auf matschigem Weg, Dampfpfeife des Raddampfers, Dampfbagger mit Kette,
Lehm fällt in den Wagen, kleine Lok, Dampfschiff im Kanal, Schaufeln im Lehm, jubelnde Arbeiter, Magnesium-Blitz,
flatternde Zeitungen, Strich auf der Karte, Flechten, Blatt abbrechen, Zeitraffer, jubelnde Dorfleute).
Nur Geräusche zu dem, was man gerade sieht. Im Hook ein leises Whoosh auf dem roten X über PANAMA, ein Whoosh beim
Sturz auf den Markt und beim Flug nach Süden; Pops auf 150 JAHRE, 1906, ROOSEVELT, ECUADOR, MONATE, ECUADORHUT und
"?" (Ding, Riser und Shutter setzt `mix_enno.py` selbst). Die .wav sind nicht in git: vor `mix_enno.py` einmal erzeugen:

```powershell
python videos/11-panama/make_sfx.py
```

## Timing

`words.json` / `timing.json` sind ein PLATZHALTER (3,22 Wörter/s, 46,6 s). Mit der echten Stimme
(`videos/11-panama/voice_final.wav` + echte `words.json`, über `tools/montage/voice_edit.py`) das Timing neu rechnen
und danach Check und Stills wiederholen:

```powershell
python tools/montage/cue_timing.py videos/11-panama --pad-end 0.3
```

Die Shots hängen an Wörtern (`fw("verkauft")`, `fw("hundertfünfzig")`, `fw("Neunzehnhundertsechs")`,
`fw("Roosevelt")`, `fw("Hut")`, `fw("Welt")`, `fw("Ecuador")`, `fw("feinen")`, `fw("Monate")`, `fw("Ecuadorhut")`,
`fw("falschen")`, ...) und passen sich an. Alle Geräusche hängen an Wörtern und wandern mit. Shot 1 (Globus) muss
höchstens etwa 4,5 s lang bleiben (jetzt 3,55 s); jeder Shot sollte 1,2 bis 1,8 s dauern (länger nur 1, 2, 4, 15,
17, 19, 28: dort laufen mehrere Wörter auf ein Bild). Nach dem echten Timing Shots unter 1,2 s über `CUES` in
`shots.py` verschieben.

Inhalt: respektvoll, keine Flaggen, keine Waffen, kein Blut. Schrift nur kurz und deutsch (HÜTE, HAFEN, KALIFORNIEN,
KANALBAHN, PANAMAHUT, ZEITUNG, BÄCKEREI, HOTEL, ECUADORHUT, die Pop-Wörter), alle Schilder einseitig (von hinten unsichtbar, nie gespiegelt). Ecuador hat
auf dem Globus keine Beschriftung. Roosevelt erscheint erst ab "Neunzehnhundertsechs" (Shot 12) und wird erst bei
"Roosevelt" mit Namen gezeigt. Nichts wächst aus dem Boden: Hüte werden aus der Hand aufgesetzt, das Blatt wird von
der Pflanze gepflückt, der Lehm fällt aus der Schaufel in den Wagen.
