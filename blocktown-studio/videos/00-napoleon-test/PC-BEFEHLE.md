# Napoleon-Testclip: Befehle für den PC (Windows, PowerShell)

Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio` (Ordner mit `studio.json`).
Alle Befehle aus diesem Ordner. Blender 5.2 ist installiert (Pfad unten).

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
& $B --version                                    # Version prüfen
```

## 1. Welt bauen (einmal, und nach jeder Änderung an tilsit1807.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world tilsit1807 --out assets/blender/tilsit1807.blend
```

## 2. Standbilder von Shot 1 und Shot 3 (ohne System-Python, nur Blender)

```powershell
& $B -b assets/blender/tilsit1807.blend -P tools/blender/render_shot.py -- --video videos/00-napoleon-test --shots 1,3 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/00-napoleon-test/stills | Out-Null
Copy-Item renders/00-napoleon-test/preview/shot01.png, renders/00-napoleon-test/preview/shot03.png renders/00-napoleon-test/stills/
```

Die Stills liegen danach in `renders/00-napoleon-test/stills/` (render_shot.py schreibt sie zuerst nach
`renders/00-napoleon-test/preview/shotNN.png`). Zeitpunkt im Shot: `STILL_AT` in `shots.py` (Shot 1 bei 97 %,
Shot 3 bei 30 %).

Alternative mit Python (gleiches Ergebnis, Blender wird automatisch gesucht):

```powershell
python tools/pod/render_local.py videos/00-napoleon-test --blend assets/blender/tilsit1807.blend --quality preview --shots 1,3 --still --blender $B
```

## 3. Später: ganzer Testclip (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/00-napoleon-test --blend assets/blender/tilsit1807.blend --quality final --blender $B
python tools/montage/join_clips.py videos/00-napoleon-test --quality final
```

Ergebnis: `videos/00-napoleon-test/00-napoleon-test_images.mp4` (nur Bild). Ton, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py` + `assemble.py --video-src ... --audio mix.wav`).

## Texturen neu erzeugen (nur falls `assets/textures` fehlt; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_tilsit.py
```
