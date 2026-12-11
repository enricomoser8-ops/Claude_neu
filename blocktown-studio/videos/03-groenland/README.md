# 03-groenland "Warum Grönland Grünland heißt": Befehle für den PC (Windows, PowerShell)

Welt `groenland` (`tools/blender/lib/groenland.py`), Figuren `tools/blender/lib/groenland_people.py`,
Texturen `tools/textures/make_textures_groenland.py`, 31 Shots in `shots.py` (42,4 s).
Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio`. Alle Befehle aus diesem Ordner.

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

## 0. Texturen (einmal, falls `assets/textures/gr_*.png` fehlen; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_groenland.py
```

## 1. Welt bauen (einmal, und nach jeder Änderung an groenland.py / groenland_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world groenland --out assets/blender/groenland.blend
```

## 2. Shot-Check in Blender (Blockaden, Gesicht unter der Untertitel-Linie, Spiegelschrift ...)

```powershell
& $B -b assets/blender/groenland.blend -P tools/blender/check_shots.py -- --video videos/03-groenland --shots 1-31
```

Vorschaubilder mit der Untertitel-Linie: `renders/03-groenland/check/shotNN.png`.

## 3. Standbilder (zuerst die heiklen Shots: 1, 8, 9, 11, 12, 20, 24, 26)

```powershell
& $B -b assets/blender/groenland.blend -P tools/blender/render_shot.py -- --video videos/03-groenland --shots 1,8,9,11,12,20,24,26 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/03-groenland/stills | Out-Null
Copy-Item renders/03-groenland/preview/shot*.png renders/03-groenland/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py`. Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/03-groenland --blend assets/blender/groenland.blend --quality preview --shots 1,8,9,11,12,20,24,26 --still --blender $B
```

## 4. Ganzes Video (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/03-groenland --blend assets/blender/groenland.blend --quality final --blender $B
python tools/montage/join_clips.py videos/03-groenland --quality final
```

Ergebnis: `videos/03-groenland/03-groenland_images.mp4` (nur Bild). Ton, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/03-groenland` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).

## Wichtig: Timing ist noch ein Platzhalter

`words.json` ist geschätzt (3,6 Wörter/s). Sobald die Stimme da ist: echte `words.json` einlegen und
`python tools/montage/cue_timing.py videos/03-groenland --pad-end 0.4` laufen lassen (schreibt `timing.json` neu),
dann rendern. In `sfx_story.json` hängen die Einzelgeräusche (Pop, Whoosh, Boing, Ding) an Wörtern und wandern
mit; nur die Bereiche (`hops`, `birds`, mit `t0`/`t1` in Sekunden) sind auf das Platzhalter-Timing gesetzt und
müssen nachgezogen werden.

Inhalt: Erik der Rote ohne Hörnerhelm, keine Flaggen. Von den 25 Schiffen sinkt keins: sie drehen um oder
verschwinden im Nebel.
