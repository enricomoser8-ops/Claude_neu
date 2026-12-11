# 02-emu "Der Emu-Krieg": Befehle für den PC (Windows, PowerShell)

Welt `emu_war` (`tools/blender/lib/emu_war.py`), Figuren `tools/blender/lib/emu_people.py`,
Texturen `tools/textures/make_textures_emu.py`, 31 Shots in `shots.py` (46 s).
Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio`. Alle Befehle aus diesem Ordner.

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

## 0. Texturen (einmal, falls `assets/textures/em_*.png` fehlen; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_emu.py
```

## 1. Welt bauen (einmal, und nach jeder Änderung an emu_war.py / emu_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world emu_war --out assets/blender/emu_war.blend
```

## 2. Shot-Check in Blender (Blockaden, Gesicht unter der Untertitel-Linie, Spiegelschrift ...)

```powershell
& $B -b assets/blender/emu_war.blend -P tools/blender/check_shots.py -- --video videos/02-emu --shots 1-31
```

Vorschaubilder mit der Untertitel-Linie: `renders/02-emu/check/shotNN.png`.

## 3. Standbilder (z. B. Shot 1, 16, 28)

```powershell
& $B -b assets/blender/emu_war.blend -P tools/blender/render_shot.py -- --video videos/02-emu --shots 1,16,28 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/02-emu/stills | Out-Null
Copy-Item renders/02-emu/preview/shot01.png, renders/02-emu/preview/shot16.png, renders/02-emu/preview/shot28.png renders/02-emu/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py`. Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/02-emu --blend assets/blender/emu_war.blend --quality preview --shots 1,16,28 --still --blender $B
```

## 4. Ganzes Video (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/02-emu --blend assets/blender/emu_war.blend --quality final --blender $B
python tools/montage/join_clips.py videos/02-emu --quality final
```

Ergebnis: `videos/02-emu/02-emu_images.mp4` (nur Bild). Ton, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/02-emu` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).

## Wichtig: Timing ist noch ein Platzhalter

`words.json` ist geschätzt (3,3 Wörter/s). Sobald die Stimme da ist: echte `words.json` einlegen und
`python tools/montage/cue_timing.py videos/02-emu` laufen lassen (schreibt `timing.json` neu), dann rendern.
Die Zeiten in `sfx_story.json` sind auf das Platzhalter-Timing gesetzt und müssen dann nachgezogen werden
(nur "knallt" hängt am Wort).

Inhalt: keine Treffer, keine verletzten Tiere, kein Blut. Die MGs machen nur Staubwölkchen im Boden, die Emus
rennen unverletzt davon. Der "Knall" ist ein leises, fernes Plopp (-24 dB).
