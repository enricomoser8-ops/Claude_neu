# 04-blitz "Siebenmal vom Blitz getroffen": Befehle für den PC (Windows, PowerShell)

Welt `blitz_ranger` (`tools/blender/lib/blitz_ranger.py`, Shenandoah-Nationalpark: Bergstraße, Wald,
Feuerwachturm, Ranger-Station, Roys Haus mit Garten, Angelteich, Innenräume Station + Museum), Figuren
`tools/blender/lib/blitz_people.py` (Ranger Roy, Kollegen, Besucher), Texturen
`tools/textures/make_textures_blitz.py`, 30 Shots in `shots.py` (45 s).
Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio`. Alle Befehle aus diesem Ordner.

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

## 0. Texturen (einmal, falls `assets/textures/rs_*.png` fehlen; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_blitz.py
```

## 1. Welt bauen (einmal, und nach jeder Änderung an blitz_ranger.py / blitz_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world blitz_ranger --out assets/blender/blitz_ranger.blend
```

## 2. Shot-Check in Blender (Blockaden, Gesicht unter der Untertitel-Linie, Spiegelschrift ...)

```powershell
& $B -b assets/blender/blitz_ranger.blend -P tools/blender/check_shots.py -- --video videos/04-blitz --shots 1-30
```

Vorschaubilder mit der Untertitel-Linie: `renders/04-blitz/check/shotNN.png`.
Zuerst anschauen (Kamera durch Fenster / Fahrzeug, weite Winkel): 1, 7, 8, 9, 10, 11, 18, 19, 23, 24.
Erwartete Meldungen sind in `CHECK_OK` freigegeben (nur der Blitz selbst in den Einschlag-Shots, kein Gesicht im
Anflug von Shot 1, in der Drohne 6 und am Turm 8). Ein Einschlag ist ein kurzer weißer Pop (4 Frames).

## 3. Standbilder (z. B. Shot 1, 10, 14, 17, 24)

```powershell
& $B -b assets/blender/blitz_ranger.blend -P tools/blender/render_shot.py -- --video videos/04-blitz --shots 1,10,14,17,24 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/04-blitz/stills | Out-Null
Copy-Item renders/04-blitz/preview/shot01.png, renders/04-blitz/preview/shot10.png, renders/04-blitz/preview/shot14.png, renders/04-blitz/preview/shot17.png, renders/04-blitz/preview/shot24.png renders/04-blitz/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py` (bei den Blitz-Shots kurz NACH dem Einschlag). Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/04-blitz --blend assets/blender/blitz_ranger.blend --quality preview --shots 1,10,14,17,24 --still --blender $B
```

## 4. Ganzes Video (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/04-blitz --blend assets/blender/blitz_ranger.blend --quality final --blender $B
python tools/montage/join_clips.py videos/04-blitz --quality final
```

Ergebnis: `videos/04-blitz/04-blitz_images.mp4` (nur Bild). Ton, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/04-blitz` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).

## Geräusche

`sfx_story.json` nutzt `pop_real.wav`, `whoosh_real.wav`, die eingebauten `birds` / `hops` / `boing` und
synthetische Geräusche aus `videos/04-blitz/sfx/` (Donner, Zap, Motor, Platschen, Zischen, Regen). Die .wav sind
nicht in git: vor `mix_enno.py` einmal erzeugen:

```powershell
python videos/04-blitz/make_sfx.py
```

## Timing

`words.json` / `timing.json` kommen von der echten Stimme (47,2 s). Die Einschläge hängen an den Wörtern ("Blitz",
"trifft", "Auto", "Garten", "erwischt", "Angeln", ...). Die festen Zeiten in `sfx_story.json` (Zähler-Klicks, Turm,
Station, Schritte, Vögel) sind auf dieses Timing gesetzt: ändert sich `timing.json`, müssen sie nachgezogen werden.

Inhalt: niemand wird verletzt. Ein Einschlag ist ein weißer Blitz, Ruß im Gesicht, Haare zu Berge und ein
benommenes Grinsen. Keine Flaggen, keine Logos (das Rekordbuch ist ein neutrales rotes "BUCH DER REKORDE").
