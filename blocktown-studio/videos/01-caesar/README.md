# 01-caesar: "Caesar und die Piraten" – Befehle für den PC (Windows, PowerShell)

45-s-Short, Welt `caesar_pirates` (Präfix `cp_`), 34 Shots. Annahme: das Studio liegt in
`C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio` (Ordner mit `studio.json`). Alle Befehle aus diesem
Ordner. Blender 5.2 ist installiert (Pfad unten).

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
& $B --version                                    # Version prüfen
```

## 0. Timing: erst die echte Stimme

`words.json` ist ein PLATZHALTER (Skript gleichmäßig mit 3,3 Wörtern/s). Sobald die Sprachaufnahme da ist, die
echten Wortzeiten nach `videos/01-caesar/words.json` legen (gleiches Format: Liste von `{"w", "t0", "t1"}`) und
die Schnitte neu rechnen:

```powershell
python tools/montage/cue_timing.py videos/01-caesar --pad-end 0.4
```

Die Schnitte hängen an Wörtern (`CUES` in `shots.py`), sie wandern also mit. Die Bereichs-Sounds in
`sfx_story.json` (`birds`, `hops`: Zahlen `t0`/`t1`) danach kurz prüfen; die Punkt-Sounds hängen an Wörtern.

## 1. Welt bauen (einmal, und nach jeder Änderung an caesar_pirates.py / caesar_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world caesar_pirates --out assets/blender/caesar_pirates.blend
```

## 2. Standbilder (ohne System-Python, nur Blender)

Erst ein paar typische Shots prüfen (Schiff, Galeere, Lager, Nacht, Stadt):

```powershell
& $B -b assets/blender/caesar_pirates.blend -P tools/blender/render_shot.py -- --video videos/01-caesar --shots 1,5,9,15,19,24,27,33 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/01-caesar/stills | Out-Null
Copy-Item renders/01-caesar/preview/shot*.png renders/01-caesar/stills/
```

Die Stills liegen danach in `renders/01-caesar/stills/` (render_shot.py schreibt sie zuerst nach
`renders/01-caesar/preview/shotNN.png`). Zeitpunkt im Shot: `STILL_AT` in `shots.py`.
Alle 34 Stills: `--shots 1-34`.

Alternative mit Python (gleiches Ergebnis, Blender wird automatisch gesucht):

```powershell
python tools/pod/render_local.py videos/01-caesar --blend assets/blender/caesar_pirates.blend --quality preview --shots 1-34 --still --blender $B
```

## 3. Danach: ganzer Clip (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/01-caesar --blend assets/blender/caesar_pirates.blend --quality final --blender $B
python tools/montage/join_clips.py videos/01-caesar --quality final
```

Ergebnis: `videos/01-caesar/01-caesar_images.mp4` (nur Bild). Ton, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/01-caesar` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).

## Prüfen ohne Blender (jeder Rechner, ein paar Sekunden pro Shot)

```powershell
python tools/blender/mock_check.py --world caesar_pirates --video videos/01-caesar --shots 1-34
```

## Texturen neu erzeugen (nur falls die `cp_*`-Bilder in `assets/textures` fehlen; braucht Pillow und numpy)

```powershell
python tools/textures/make_textures_caesar.py
```

## Dateien

- `script.txt` – Sprechertext (wörtlich)
- `words.json` – Wortzeiten (Platzhalter, siehe 0.)
- `shots.py` – 34 Shots, `CUES`, `STILL_AT`, `POST_ENGINE`
- `timing.json` – aus `cue_timing.py` (nicht von Hand ändern)
- `sfx_story.json` – Story-Sounds für `mix_enno.py`
- Welt: `tools/blender/lib/caesar_pirates.py`, Figuren: `tools/blender/lib/caesar_people.py`,
  Texturen: `tools/textures/make_textures_caesar.py`
