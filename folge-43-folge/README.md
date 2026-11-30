# Folge 43 Kleopatra – ganze Folge (After Effects 2023, 25 fps, 16:9, 24:00,56)

Ziel am PC: `C:\Users\Enrico\Claude\Podcast-Folgen\Folge-43-Kleopatra\folge\` (Inhalt dieses Ordners), Projekt `kleopatra.aep`.

Reihenfolge (jeweils `node edit-tools\ae.mjs <datei> 900000`, vorher Backup der .aep, zwischen den Teilen `jsx\purge.jsx`):
1. `jsx\build_t0.jsx` … `jsx\build_t7.jsx` – je ein eigener Ordner „Folge 43 Teil N …“ mit Master „Folge 43 Teil N … (k43tN) (16x9)“ und Ton `audio\teilN.wav`.
2. `jsx\build_gesamt.jsx` – Comp „Folge 43 Kleopatra GESAMT (16x9)“ (alle 8 Teile hintereinander, 1440,56 s).
3. `jsx\snap_folge.jsx` – Standbilder je Szene nach `out\png\tN\` zur Prüfung.

Claude rendert nie; enno rendert die GESAMT-Comp selbst.
Ton: fertige Mischung je Teil (-14 LUFS, Musik 30 dB unter der Stimme, 16 bit 48 kHz).
