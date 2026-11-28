# PC-Fixes 28.11. (Render frei) – in die nächste Vorlage übernehmen
- penicillin_lib aCalloutF: Feder = min(70/A.s, 0.35*min(rx,ry)) (sonst Loch unsichtbar). vTipp: Streifenbreite rc.width + size*2.0.
- Kreise erst nach dem Tippen; Pfeilziele aufs Gesicht/Objekt; Callout-Deckkraft 70; Serifenzahl nicht in die rechte UI-Zone; Outro followBtn y 1050, "In der Bio" y 1235.
- sfx: Mausklick -8 dB; Medaille -> coin (Metall), weitere Hits eines Pop-Ereignisses -> paper statt 7x pop_real; "?" ohne Tastenanschlag.
- plugin_check.jsx über die Bridge: "return (function…)" + fester Pfad statt $.fileName. Saber matchName "VIDEOCOPILOT LightSaber".
- Prüfer offen (nächstes Mal besser): noch 5 Szenen mit Rechteck-Fotos -> mehr Freisteller; Freisteller nach dem Pop leicht weiter driften/rotieren (Float), hook und nobel nicht gleich aufbauen, Jahreszahl nicht doppelt (Zahl + Etikett), Ebenennamen sauber.
- 28.11. abends (Cloud): alle Punkte oben in die Cloud-Vorlage ae-penicillin (lib, scenes, sfx) eingearbeitet und nach ae-hubble (29.11.) uebernommen. Wegen des breiteren Streifens hook "ALEXANDER FLEMING" Groesse 44 statt 50 (sonst SAFE rechts). "?" ohne Anschlag: vZahl opt.ohne mit 1 Zeichen -> Kommentar TIPPSTUMM, aemock ueberspringt es.
