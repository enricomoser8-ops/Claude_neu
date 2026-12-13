# 05-einstein "Einsteins Nobelpreis-Versprechen": Befehle für den PC (Windows, PowerShell)

Welt `einstein1920` (`tools/blender/lib/einstein1920.py`, Zürich um 1919: Straße mit Bäckerei, Café, Bank, Kirche,
Tram und See; Innenräume Arbeitszimmer, Stube und Hörsaal; Dampfer auf dem Weg nach Japan), Figuren
`tools/blender/lib/einstein_people.py` (Einstein, Mileva, Hans Albert, Eduard, Studenten, Briefträger,
Telegrammjunge, Bankbote, Matrose, Passagiere), Texturen `tools/textures/make_textures_einstein.py`,
24 Shots in `shots.py` (41,3 s mit Platzhalter-Timing). FASSUNG 2 (13.12.): Shot 1 ist der neue Globus-Start
(`tools/blender/lib/globe.py`, Erdkarte `assets/textures/earth_base.jpg` + `earth_stockholm.jpg`): schneller Zoom auf
Stockholm, rote X auf „RELATIVITÄTSTHEORIE?“ und „PREISGELD?“, dann stürzt die Kamera in die Karte und Shot 2 fällt
von oben auf die Zürcher Straße.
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
& $B -b assets/blender/einstein1920.blend -P tools/blender/check_shots.py -- --video videos/05-einstein --shots 1-24
```

Vorschaubilder mit der Untertitel-Linie: `renders/05-einstein/check/shotNN.png`.
Zuerst anschauen (Arme, Tafel und Schilder im Bild, Gesichtsgröße):
- 1 (Globus: Erde scharf, Ortsname oben, die zwei Fragen über der Untertitel-Linie, rotes X sauber, Sturz am Ende)
- 2 (Blick senkrecht von oben auf Zürich, dann schräg auf Einstein und Mileva, „1919“ lesbar)
- 15, 16, 20 (Tafel neben Einstein: zeigt der Arm zur Tafel, ist die Tafelschrift ganz im Bild?)
- 7, 8 (Denkblase / Medaille neben dem Kopf, nicht davor)
- 9, 19 (Zettel und Geldsack zwischen den Figuren, kein Arm vor einem Gesicht)
- 12, 13, 14 (Schiff: Drohnen-Anflug, Junge läuft über Deck, Telegramm "GEWONNEN" lesbar zur Kamera)
- 17, 23 (Lichtstrahl / Medaille vor der Brust)
Erwartete Meldungen in `CHECK_OK`: Shot 1 (Globus) und Shot 12 (Drohnen-Anflug aufs Schiff) ohne Gesicht.

## 3. Standbilder (z. B. Shot 1, 2, 9, 14, 19)

```powershell
& $B -b assets/blender/einstein1920.blend -P tools/blender/render_shot.py -- --video videos/05-einstein --shots 1,2,9,14,19 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/05-einstein/stills | Out-Null
Copy-Item renders/05-einstein/preview/shot01.png, renders/05-einstein/preview/shot02.png, renders/05-einstein/preview/shot09.png, renders/05-einstein/preview/shot14.png, renders/05-einstein/preview/shot19.png renders/05-einstein/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py`. Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/05-einstein --blend assets/blender/einstein1920.blend --quality preview --shots 1,2,9,14,19 --still --blender $B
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

`words.json` ist noch ein PLATZHALTER (`python tools/montage/placeholder_words.py videos/05-einstein`), `timing.json`
daraus mit `python tools/montage/cue_timing.py videos/05-einstein --pad-end 0.3`. Sobald die echte Stimme da ist:
`words.json` aus der Stimme erzeugen, `cue_timing.py` neu laufen lassen, Check und Stills wiederholen.
Alle Geräusche in `sfx_story.json` hängen an Wörtern (nur Whoosh und Pop des Globus-Zooms haben feste Zeiten), sie
wandern also mit. Ding, Riser und Shutter setzt `mix_enno.py` selbst: Ding aufs erste Wort, Riser endet kurz vor dem
Sturz in die Karte, Shutter auf dem Schnitt nach Zürich. Achtung bei "Und" (`occ` 3), "nicht" (`occ` 3) und
"Einstein" (`occ` 2): `occ` zählt auch kleingeschriebene Wörter mit; falls die Transkription anders trennt, nachzählen.

Inhalt: die Scheidung ist sanft (beide sitzen am Tisch und unterschreiben, kein Streit). Keine Flaggen (auch keine
Schiffsflaggen), keine Logos, kein Kreuz auf der Kirche. Die Relativitätstheorie wird auf der Tafel nur sanft
durchgestrichen, gewonnen hat er für die Entdeckung über das Licht (Lichtstrahl + Funken).
