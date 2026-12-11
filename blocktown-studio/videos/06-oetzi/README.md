# 06-oetzi "Ötzi wurde ermordet": Befehle für den PC (Windows, PowerShell)

Welt `oetzi_alps` (`tools/blender/lib/oetzi_alps.py`, Ötztaler Alpen am Tisenjoch: Pass mit Wegweiser
ÖSTERREICH / ITALIEN und schlichtem Grenzstein, Gletscherfront, Felsrinne mit der Fundstelle, Hubschrauber-Landeplatz,
Schutzhütte, Gedenk-Steinmann; das Ötztal mit dem großen ÖTZTAL-Schild; Innenräume Labor 1991 und Röntgenraum 2001; Rückblenden in der Kupferzeit
mit warmem Rand), Figuren `tools/blender/lib/oetzi_people.py` (Ötzi, Helmut und Erika, Polizist und Pilot, eine
Forscherin und ein Forscher, eine Ärztin und ein Arzt, der Bogenschütze als gesichtslose Silhouette), Texturen
`tools/textures/make_textures_oetzi.py`, 31 Shots in `shots.py` (43,2 s Platzhalter-Timing).
Annahme: das Studio liegt in `C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio`. Alle Befehle aus diesem Ordner.

```powershell
cd C:\Users\Enrico\Claude\Podcast\Podcast-Shorts\blocktown-studio
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

## 0. Texturen (einmal, falls `assets/textures/oz_*.png` fehlen; braucht Python mit Pillow und numpy)

```powershell
python tools/textures/make_textures_oetzi.py
```

## 1. Welt bauen (einmal, und nach jeder Änderung an oetzi_alps.py / oetzi_people.py)

```powershell
& $B -b --factory-startup -P tools/blender/build_world.py -- --world oetzi_alps --out assets/blender/oetzi_alps.blend
```

## 2. Shot-Check in Blender (Blockaden, Gesicht unter der Untertitel-Linie, Spiegelschrift ...)

```powershell
& $B -b assets/blender/oetzi_alps.blend -P tools/blender/check_shots.py -- --video videos/06-oetzi --shots 1-31
```

Vorschaubilder mit der Untertitel-Linie: `renders/06-oetzi/check/shotNN.png`.
Zuerst anschauen: 1 (Anflug), 2 und 26 (der Schütze weit hinten: als Bogenschütze lesbar?), 8 (tiefe Kamera in der
Rinne: nur Fell-Schulter und Schuh im Eis, kein Körper), 9 (Gedankenblase), 10 (Hubschrauber landet, POLIZEI-Schrift
ganz im Bild), 18 (ÖTZTAL-Schild ganz im Bild), 23 (kurzes Leuchten), 25 (roter Ring um die Pfeilspitze, Arm der
Ärztin), 27 (Pfeil, Stolpern, Beil fällt), 28 (Nebel, Schütze von hinten), 31 (alle im U, Weitwinkel 20 mm).
Erwartete Meldungen sind in `CHECK_OK` freigegeben: in den Rückblenden (2, 12, 20, 21, 26, 27, 28) liegt der warme
Rand als durchsichtige Folie vor der Linse (`cam_overlay`); kein Gesicht im Anflug von Shot 1; in Shot 28 geht der
gesichtslose Schütze von uns weg (BACK, NO_FACE gewollt).

## 3. Standbilder (z. B. Shot 1, 8, 10, 18, 25, 27, 31)

```powershell
& $B -b assets/blender/oetzi_alps.blend -P tools/blender/render_shot.py -- --video videos/06-oetzi --shots 1,8,10,18,25,27,31 --quality preview --engine eevee --still
New-Item -ItemType Directory -Force renders/06-oetzi/stills | Out-Null
Copy-Item renders/06-oetzi/preview/shot01.png, renders/06-oetzi/preview/shot08.png, renders/06-oetzi/preview/shot10.png, renders/06-oetzi/preview/shot18.png, renders/06-oetzi/preview/shot25.png, renders/06-oetzi/preview/shot27.png, renders/06-oetzi/preview/shot31.png renders/06-oetzi/stills/
```

Zeitpunkt im Shot: `STILL_AT` in `shots.py` (Shot 27 kurz nach dem Treffer: Ötzi zuckt, Shot 25 mit Ring). Alternative mit Python:

```powershell
python tools/pod/render_local.py videos/06-oetzi --blend assets/blender/oetzi_alps.blend --quality preview --shots 1,8,10,18,25,27,31 --still --blender $B
```

## 4. Ganzes Video (erst nach OK zu den Stills)

```powershell
python tools/pod/render_local.py videos/06-oetzi --blend assets/blender/oetzi_alps.blend --quality final --blender $B
python tools/montage/join_clips.py videos/06-oetzi --quality final
```

Ergebnis: `videos/06-oetzi/06-oetzi_images.mp4` (nur Bild). Ton, Musik, Untertitel und Logo macht die Cloud
(`tools/montage/mix_enno.py videos/06-oetzi` mit `sfx_story.json` + `assemble.py --video-src ... --audio mix.wav`).

## Geräusche

`sfx_story.json` nutzt `pop_real.wav`, `whoosh_real.wav`, die eingebauten `birds` / `hops` / `boing` und
synthetische Geräusche aus `videos/06-oetzi/sfx/` (Bergwind, Schneesturm, Hubschrauber, Eis-Knacken, Klopfen auf
den Grenzstein, Mystery-Schlag, Glitzern, Zähler-Klick, Rascheln, Zeitung, Röntgen-Schiene, Röntgen-Summen,
Leuchtkasten, Bogen, Pfeil, dumpfer Treffer, Beil fällt, Zähneklappern). Die .wav sind nicht in git: vor
`mix_enno.py` einmal erzeugen:

```powershell
python videos/06-oetzi/make_sfx.py
```

## Timing

`words.json` / `timing.json` sind ein PLATZHALTER (3,6 Wörter/s, 43,2 s). Mit der echten Stimme
(`videos/06-oetzi/voice_final.wav` + echte `words.json`) das Timing neu rechnen und danach Check und Stills wiederholen:

```powershell
python tools/montage/cue_timing.py videos/06-oetzi --pad-end 0.4
```

Die Shots hängen an Wörtern (`fw("Italien")`, `fw("erschossen")`, `fw("steckt")`, ...) und passen sich an. Die
Geräusche an Wörtern ("ermordet", "Eis", "Kupfer", "fünftausend", "erfroren", "steckt", "Pfeilspitze",
"erschossen", "niemand", ...) wandern mit. Die festen Zeiten in `sfx_story.json` (Schritte, Vögel, Hubschrauber,
Zähler-Klicks, Röntgen, Leuchtkasten, Bogen, Beil) sind auf das Platzhalter-Timing gesetzt: ändert sich
`timing.json`, müssen sie nachgezogen werden.

Inhalt: Krimi-Rätsel, nie blutig. Keine Leiche, keine Mumie: vom Fund sieht man nur eine Fell-Schulter und einen
Schuh im Eis. Der Pfeil verschwindet, sobald er ihn erreicht (nie im Körper zu sehen); Ötzi zuckt, stolpert und lässt das Beil fallen, Schnitt
(kein Blut, kein Sturz, kein Tod im Bild). Der Schütze ist eine ferne, gesichtslose Silhouette. Keine Flaggen, keine
Logos, keine Wappen (Hubschrauber nur rot mit schlichtem POLIZEI, Grenze nur Wegweiser und Grenzstein).
