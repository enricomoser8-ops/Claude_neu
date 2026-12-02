# Vox-Plan Tulpen (Short 03.12.2026, Schluessel `tulpen`)

**Zeiten = PLATZHALTER** (3,6 Woerter/s, 132 Woerter, Master 37,88 s). Nach der Stimme kommen sie aus der ASR (`gen/words_tulpen.py --asr`).

**Regeln:** Geraete an echten Bildpunkten (`data/bilder.json`), >= 2 Geraetearten je Szene, genau 1 Hauptgeraet (nie zweimal hintereinander gleich), ein Fokus zur Zeit (`ende()`), alles >= 8 Frames vor dem Schnitt fertig, Text nur neue Info mit Tastenanschlag, Sticker schweben weiter. Grund Schwarz/Weiss im Wechsel je 2 Szenen, Outro schwarz. Nur echte gemeinfreie Bilder, nichts Gegenstaendliches gezeichnet, keine KI-Bilder.

| # | Szene | Zeit | Grund | Vorn | Auftritt | Hauptgeraet | weitere Geraete |
|---|---|---|---|---|---|---|---|
| 1 | hook | 0,00-3,08 | schwarz | o-tulpe (Marrel „Joncker“, The Met, freigestellt) | drop | gelber Kreis um die Bluete auf „Blume“ | Haus-Sticker (Huis Bartolotti, Gosschalk 1862) ploppt auf „Haus“, Serifenzahl **5.000 Gulden**, Focus Hunting, Punch auf „nie“ |
| 2 | selten | 3,08-5,16 | schwarz | p-tulpenbuch (Marrel, Tulpenbuch-Blatt um 1640, Rijksmuseum) | Stop-Motion von rechts | Lupe faehrt von der weissen zur geflammten Tulpe („neu“ bis „selten“) | getippt **um 1640**, Punch |
| 3 | preis | 5,16-9,08 | weiss | o-tulpe2 (Marrel „S. Petter“, freigestellt) | Stop-Motion von links | getippt **Zimmermann, 1694** am Bild | Zimmermann (Luyken 1694) ploppt auf „Handwerker“, Ring auf „Tulpenzwiebel“, Punch auf „verdient“ |
| 4 | wirtshaus | 9,08-10,68 | weiss | p-herberg (Ostade 1647, Wirtshaus) | drop | Callout (ganzes Bild abgedunkelt) auf den Trinker mit Glas | Punch auf „Wirtshaus“ |
| 5 | winter | 10,68-13,08 | schwarz | p-winter (Avercamp, Winterlandschaft um 1608) | Stop-Motion von rechts | gelber Pfeil auf die Zwiebel | getippt **Winter 1636/37**, Zwiebel (Hortus Floridus 1614, Papier-Sticker) ploppt auf „Zwiebel“ |
| 6 | zettel | 13,08-16,28 | schwarz | o-zettel (Kopf des Textblatts zu Flora’s Mallewagen 1637, Papier-Sticker) | pop | Tempo-Striche auf „Windhandel“, der Zettel ruckt | gelber Kreis um „Floraas Windt-Waghen“ auf „Holländer“, Punch auf „Zettel“ |
| 7 | folge | 16,28-17,56 | weiss | p-jaar („In ’t Jaar 1637“, Rijksmuseum) | Parallaxe | Parallaxe | Folgen-Knopf mit Klick; Musik leise |
| 8 | auktion | 17,56-21,40 | weiss | p-malle (Flora’s Mallewagen 1637) | drop | roter Absturz-Pfeil nach unten auf „Preise stürzen ab“ | getippt **Haarlem, 3.2.1637**, gelber Kreis um die Bloemisten-Runde in Haarlem auf „niemand“, Punch |
| 9 | mythos | 21,40-23,68 | schwarz | p-gecks (Floraes Gecks-kap 1637) | pop | gelber Kreis um die Narrenkappe auf „halb“ | getippt **Charles Mackay, 1841**, Punch auf „pleitegegangen“ |
| 10 | akten | 23,68-29,32 | schwarz | p-akte (Notariatsakte Amsterdam 1677, Rijksmuseum) | drop | Lupe faehrt ueber die Schrift (Notar -> „Anna van der Does“) | getippt **Anne Goldgar, 2007**, Gecks-kap klein ploppt auf „keinen“, rotes Kreuz drueber auf „pleitegegangen“, Punch |
| 11 | loop | 29,32-32,88 | weiss | o-tulpe (wie im Hook) | Stop-Motion von rechts | gelber Kreis um die Bluete auf „Blume“ | Akte klein (Rueckbezug) ploppt auf „Pleiten“, Punch auf „gefunden“ |
| 12 | outro | 32,88-37,88 | schwarz | Logo | pop | Logo im Kreis | Folgen-Knopf, „In der Bio“ getippt |

15 Geraetearten: punch, kreis, sticker, zahl, streifen, tipp, lupe, ringe, callout, pfeil, wind, klick, parallax, kreuz, logo.

Hintergrund-Collage (g-*.png, Graustufen): gecks, malle, tekst, herberg, winter, jaar, hortus, akte, timmerman, tulpenbuch, bartolotti (Zuordnung je Szene: THEMEN in `gen/gen_tulpen.py`).
