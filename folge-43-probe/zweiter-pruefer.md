# Zweiter Prüfer, Probe Folge 43 (0:00 bis 2:09), Runde 1

Grundlage: 182 Cloud-Standbilder (Kontaktbögen 01–08, Einzelbilder), `timeline.json`/`words.json`, Vox-Plan, `scenes_kleo.jsx`, Checkliste Abschnitt 9. Effekte wie Blur, Glow, Belichtung und Callout-Abdunkeln sind in der Vorschau vereinfacht. Wo nur diese betroffen sein könnten, steht „in AE prüfen“.

## MUSS

1. **1:04,2–1:05,3 mythos, Durchstreichen unsichtbar.** Der graue Strich liegt **hinter** dem getippten Streifen „Teppich“. Man sieht nur zwei Stummel links und rechts (gezoomt geprüft, v_06494). Damit fehlt das Hauptmittel der Szene, und die Checklisten-Regel „durchgehende Linie, die das Wort ganz kreuzt“ ist verletzt. **Fix:** Die Strich-Ebene über den Streifen und die Etikett-Fläche legen (in `aDurch` nach `vTipp` per moveBefore über die Platte), danach im Standbild prüfen.

2. **1:23,0–1:23,1 wahr, Lupe hat einen Fehler.** Die vergrößerte Bildscheibe mit dem Gesicht sitzt als zweiter Kopf **über** dem Kopf der Frau, während der Lupenring schon am Schoß ist. Das sieht aus wie ein Doppelkopf. Dazu landet die Lupe bei „Genau das klären wir heute“ auf Gürtel und Schoß, ein sinnloses Ziel, das an dieser Stelle auch unglücklich wirkt. **Fix:** Lupen-Inhalt und Ring an denselben Parent bzw. dieselben Keys hängen und in AE gezoomt prüfen. Die Lupe besser auf dem Gesicht lassen oder, wie im Plan, über die drei Sticker fahren.

3. **1:17,6–1:24,5 stakkato/wahr, die Schlange ist selbst gezeichnet.** Die Bleistift-Kobra ist ein gezeichneter Gegenstand und verstößt gegen „Nichts selbst Gezeichnetes“. Erkennbar ist sie auch kaum: Sie wirkt wie eine Zickzacklinie mit einem „∝“ am Ende. **Fix:** Weil die Szene schon 3 Fotos hat, einen grauen vTipp-Streifen „Schlange?“ nehmen (Mythos-Grau, passt zum späteren Tod-Teaser). Alternativ ein echter Uräus-Freisteller, dann muss aber ein anderes Foto raus.

4. **1:20,6 wahr, der Haken nur an Caesar führt in die Irre.** Bei „was davon ist wahr“ bekommt nur Caesar einen Haken, Antonius nicht. Ein Zuschauer ohne Vorwissen liest daraus, Antonius sei unsicher oder Legende, dabei ist er genauso real. Zudem liegt der grüne Haken quer über Caesars Wange und Auge, und Grün ist keine Bedeutungsfarbe. **Fix:** Haken an Caesar **und** Antonius setzen, jeweils neben das Gesicht und in Graphit oder Gold. Die Schlange bekommt das graue „?“ (siehe 3).

5. **Rot ohne Verlust (Farbregel).** 1:48,5 Herz auf „Danke“ in Rot (`LRED`), 1:57,3 Ring um das YouTube-Logo in `LRED` (laut Code), 2:06,6 Knopf „+ Folgen“ in Rot. Rot ist nur für Verlust oder Tod erlaubt. **Fix:** Herz in Gold, YouTube-Ring in Lapis oder Gold, Folgen-Knopf in Lapis bzw. im Navy des Logos. Markenlogos selbst bleiben, wie sie sind.

6. **0:50,3–0:55,3 verjagt, die Münze kommt doppelt.** Dieselbe Kleopatra-Münze wie in frau (0:40–0:46), nur eine Szene dazwischen. Das verletzt „Kein Bild doppelt innerhalb von 3 Shots / ~60 s“, und bei 1:31 (tod) kommt sie ein drittes Mal. **Fix:** In verjagt eine andere echte Münze zeigen, am besten eine Tetradrachme aus Askalon. Dort hat sie im Exil Münzen prägen lassen, und der Pfad im Code startet schon bei `askalon`. Für tod siehe SOLLTE.

## SOLLTE

- **0:02,8–0:04,0 ort:** Der Contrast-Callout „Ägypten“ ist in keinem Standbild zu sehen (3,00/3,22/3,52/3,74). Auf der hellen Karte bleicht das Abdunkeln aus (Checkliste: Callout nur auf mittleren oder dunklen Bildern). **Fix:** In AE prüfen. Ist er unsichtbar, Ägypten mit einer Lapis-Kontur oder -Fläche hervorheben.
- **0:07,0–0:13,2 boot:** Das Nilmosaik zeigt eine Nil-Landschaft, nicht Alexandria. Der Pfeil bei 0:11,5 auf ein beliebiges Gebäude erklärt es aber zum „Königspalast“. In der Vorschau wird es auch nicht nachtdunkel (in AE prüfen). **Fix:** Den Pfeil weglassen oder nur Richtung Ufer zeigen lassen, dazu einen kleinen Zettel „um 100 v. Chr.“ wie bei den Gemälden.
- **0:14–0:19,7 apollo:** Der Rahmen enthält eine graue Silhouette. Die Checkliste verlangt einen **leeren** Rahmen mit Namensstreifen, keine gezeichneten Figuren. Die beiden Rahmen sind zudem klein und verlieren sich auf viel leerem Schwarz. **Fix:** Silhouette entfernen, Rahmen etwa 1,4-mal größer, langsamer Push-in.
- **0:20,3–0:23,3 buendel:** Die „Schnüre“ sind gerade cremefarbene Striche. Sie ragen links über den Sack hinaus ins Schwarz und folgen der Form nicht, sodass sie nicht als Zuschnüren lesbar sind. Der Sack wirkt außerdem klein und leer für ein „großes Bündel“ mit einem Menschen darin. **Fix:** Gebogene Schnüre, auf den Sack begrenzt, mit Knoten. Wenn möglich ein volleres Bündel- oder Bettrollen-Foto nehmen bzw. den Sticker größer machen.
- **0:25–0:27,7 weg:** Der Pfad endet mit einem Haken ohne erkennbare Pfeilspitze, die zwei purpurnen Wachen-Punkte liegen auf dem Pfadende und verdecken es, und der Pfad überdeckt die Beschriftung unter „GRAND PORT“. Mit Lapis und Purpur hat die Szene zwei Akzentfarben. **Fix:** Saubere Spitze mit bogen(), die Wachen links und rechts vom Tor statt auf dem Pfad, in Graphit (dann bleibt eine Akzentfarbe). Das Palastviertel mit einem Bleistiftkreis markieren, damit klar ist, wohin der Weg führt.
- **0:29–0:35 und 1:16–1:24 Caesar-Sticker:** Unten am Hals sitzt im Freisteller eine große schwarze Schattenfläche, die wie ein Freistellfehler aussieht. **Fix:** Am Kinn bzw. Halsansatz abschneiden oder die Schatten aufhellen.
- **0:34 caesar:** Die kleine Karte mit dem Purpurpfeil hat keine Orte. Ohne Vorwissen ist unklar, dass der Pfeil in Rom beginnt. **Fix:** Ein Mini-vTipp „Rom“ am Pfeilanfang.
- **0:49,5–0:50,3 name:** „Kleopatra VII.“ ist erst bei etwa 49,5 fertig getippt und steht nur ~0,8 s bis zum Schnitt. Die Regel verlangt bei Text 1,4 s. **Fix:** Das Tippen etwa 0,6 s früher starten.
- **0:50,3–0:55,3 verjagt:** Das graue X sitzt genau auf der Pfeilspitze ihres Rückwegs. Das liest sich wie „Rückkehr gescheitert“. Grau bedeutet in diesem Video sonst Legende (1:04, 1:21). Die Münze bewegt sich nicht (im Plan: „rutscht“). **Fix:** Die Münze entlang der gestrichelten Linie nach Alexandria fahren lassen. Das X weglassen oder in Graphit vor dem Pfad auf den Palast setzen, nicht ans Pfeilende.
- **0:55,3–1:01,4 teppich:** Das Gérôme-Quellbild ist nur 491 px breit. Es läuft dadurch als kleine, weiche Briefmarke (~27 % der Bildbreite) über die Szene. Kleopatra selbst („aus dem sie herausrollt“) ist nicht im Ausschnitt, zu sehen sind nur Caesar am Tisch und der Teppich. **Fix:** Eine hochaufgelöste Fassung besorgen (Commons hat mehrere tausend Pixel), größer drucken. Prüfen, ob ein nacktfreier Ausschnitt mit ihrem Kopf geht. Sonst bleibt der Ausschnitt so.
- **1:09,6–1:14 bekannt:** Die Berlin-Büste kommt 20 s nach der Name-Szene wieder und bei 1:57 ein drittes Mal (Handy). **Fix:** In „bekannt“ ein anderes echtes Kleopatra-Bild zeigen (Vatikan-Büste oder Dendera-Relief).
- **1:19–1:24 wahr:** Das Jahres-Etikett „1888“ verschwindet, obwohl das Gemälde stehen bleibt (Regel: Gemälde immer mit Jahr). **Fix:** Das Etikett in wahr übernehmen.
- **1:24,6–1:26,7 actium:** In 2,2 s kommen Slam, „1672“, Ring, Kreis und Focus Hunt. Der Kreis ist bei ~86,36 fertig und steht nur ~0,36 s bis zum Schnitt (Regel ≥ 0,7 s). **Fix:** Den Ring weglassen und den Kreis auf ~85,6 vorziehen.
- **1:31–1:34 tod:** Dieselbe Münze zum dritten Mal in 51 s. **Fix:** Laut Checkliste geht für den Tod auch „leerer Raum, Büste, Karte“, zum Beispiel ein ruhiger Kartenausschnitt Alexandria oder die Vatikan-Büste in Grau.
- **1:42/1:55 Grün:** Die grünen Haken bei angebot und geduld haben keine Bedeutungsfarbe. **Fix:** Bleistift-Graphit.
- **2:01,7–2:04,8 plattformen:** TikTok erscheint als winziger Schriftzug, die anderen als runde App-Icons. Das ist uneinheitlich und kaum lesbar. **Fix:** Das TikTok-App-Icon in gleicher Größe nehmen.

## OK

- Der Einstieg auf der Karte funktioniert: Die Nadel sitzt richtig westlich vom Delta, „Alexandria“ ist sauber getippt. Der Zeitstrahl mit „48 v. Chr.“ und dem Pfeil von heute zurück ist klar.
- Die Plutarch-Seite ist stark. Der Marker sitzt genau auf „inside a bed-sack,“ und kommt auf „Sack“.
- Bei Waterhouse steht „1888“, und bei „Legende“ wird das Gemälde grau. Castro hat „1672“, der Kreis sitzt auf einer Galeere. Gérôme hat „1866“, der Kreis sitzt korrekt auf dem Teppich.
- Bei augustus färbt sich das Reich auf „Reich/herrschte“ purpur. Die Statue kommt auf „ein einziger Mann“.
- „Kleopatra VII.“ bringt neue Info, der Rahmen mit „Apollodoros“ ist ohne erfundenes Gesicht.
- Das runde Logo ist 1:34–1:39 und 2:05–2:09 korrekt ausgeblendet, sonst immer da. Die Quellen unten rechts sind überall vorhanden und richtig geschrieben.
- Es gibt keine Untertitel, keine Nacktheit und keine Toten. Der Gérôme-Ausschnitt umgeht die Nacktheit. Pro Szene sind höchstens 3 Fotos zu sehen.
- Die Bilder kommen im Wesentlichen aufs Wort (Caesar, Antonius, Spotify/YouTube, Plattform-Logos, „Folgt“-Klick).
