# 05-einstein "Einsteins Nobelpreis-Versprechen": Befehle für den PC (Windows, PowerShell)

Welt `einstein1920` (`tools/blender/lib/einstein1920.py`, Zürich um 1919: Straße mit Bäckerei, Café, Bank, Kirche,
Tram und See; Innenräume Arbeitszimmer, Stube und Hörsaal; Dampfer auf dem Weg nach Japan), Figuren
`tools/blender/lib/einstein_people.py` (Einstein, Mileva, Hans Albert, Eduard, Studenten, Briefträger,
Telegrammjunge, Bankbote, Matrose, Passagiere), Texturen `tools/textures/make_textures_einstein.py`,
28 Shots in `shots.py` (41,0 s mit Platzhalter-Timing).
Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio`. Alle Befehle aus diesem Ordner.

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

## 0. Texturen (einmal, falls `assets/textures/ae_*.png` fehlen; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_einstein.py
```

## 1. Welt bauen (einmal, und nach jeder Änderung an einstein1920.py / einstein_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world einstein1920 --out assets/blender/einstein1920.blend
```

## 2. Shot-Check in Blender (Blockaden, Gesicht unter der Untertitel-Linie, Spiegelschrift ...)

```powershell
& $B -b assets/blender/einstein1920.blend -P tools/blender/check_shots.py -- --video videos/05-einstein --shots 1-28
```

Vorschaubilder mit der Untertitel-Linie: `renders/05-einstein/check/shotNN.png`.
Zuerst anschauen (Arme, Tafel und Schilder im Bild, Gesichtsgröße):
- 3, 20, 21, 25 (Tafel neben Einstein: zeigt der Arm zur Tafel, ist die Tafelschrift ganz im Bild?)
- 10, 11 (Denkblase / Medaille neben dem Kopf, nicht davor)
- 12, 24 (Zettel und Geldsack zwischen den Figuren, kein Arm vor einem Gesicht)
- 15, 16 (Briefstapel auf dem Tisch, fallende Briefe)
- 17, 18, 19 (Schiff: Drohnen-Anflug, Junge läuft über Deck, Telegramm "GEWONNEN" lesbar zur Kamera)
- 22, 27 (Lichtstrahl / Medaille vor der Brust)
Erwartete Meldung in `CHECK_OK`: nur Shot 17 ohne Gesicht (Drohnen-Anflug aufs Schiff).

## 3. Standbilder (z. B. Shot 1, 3, 12, 19, 24)

```powershell
& $B -b assets/blender/einstein1920.blend -P tools/blender/render_shot.py -- --video videos/05-einstein --shots 1,3,12,19,24 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/05-einstein/stills | Out-Null
Copy-Item renders/05-einstein/preview/shot01.png, renders/05-einstein/preview/shot03.png, renders/05-einstein/preview/shot12.png, renders/05-einstein/preview/shot19.png, renders/05-einstein/preview/shot24.png renders/05-einstein/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py`. Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/05-einstein --blend assets/blender/einstein1920.blend --quality preview --shots 1,3,12,19,24 --still --blender $B
```

## 4. Ganzes Video (erst nach OK zu den Stills und nach dem echten Timing, siehe unten)

```powershell
python tools/pod/render_local.py videos/05-einstein --blend assets/blender/einstein1920.blend --quality final --blender $B
python tools/montage/join_clips.py videos/05-einstein --quality final
```

Ergebnis: `videos/05-einstein/05-einstein_images.mp4` (nur Bild). Ton, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/05-einstein` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).

## Geräusche

`sfx_story.json` nutzt `pop_real.wav`, `whoosh_real.wav`, das eingebaute `boing` und synthetische Geräusche aus
`videos/05-einstein/sfx/` (Kreide, Klopfen, Stift, Papier, Zettel schieben, Briefstapel, Münzen, Geldsack, Idee-Ding,
Glitzern, Funken, Globus, Taschen abklopfen, Schritte, Rennen, Klatschen, Vögel, Meer, Möwen, Schiffshorn).
Die .wav sind nicht in git: vor `mix_enno.py` einmal erzeugen:

```powershell
python videos/05-einstein/make_sfx.py
```

## Timing

`words.json` ist noch ein PLATZHALTER (3,6 Wörter/s), `timing.json` daraus mit
`python tools/montage/cue_timing.py videos/05-einstein --pad-end 0.4`. Sobald die echte Stimme da ist:
`words.json` aus der Stimme erzeugen, `cue_timing.py` neu laufen lassen, Check und Stills wiederholen.
Alle Geräusche in `sfx_story.json` hängen an Wörtern (nur der erste Whoosh hat eine feste Zeit), sie wandern also
mit. Achtung bei "Er" (`occ` 6 und 7) und "Und" (`occ` 3): `occ` zählt auch kleingeschriebene "er"/"und" mit;
falls die Transkription Wörter anders trennt, dort nachzählen.

Inhalt: die Scheidung ist sanft (beide sitzen am Tisch und unterschreiben, kein Streit). Keine Flaggen (auch keine
Schiffsflaggen), keine Logos, kein Kreuz auf der Kirche. Die Relativitätstheorie wird auf der Tafel nur sanft
durchgestrichen, gewonnen hat er für die Entdeckung über das Licht (Lichtstrahl + Funken).
