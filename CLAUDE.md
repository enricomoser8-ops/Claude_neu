# Website Sägewerk

Ziel: eine kleine, freundliche Website für das Sägewerk von ennos Vater. Sie wird im Google-Unternehmensprofil (Google Maps) verlinkt, damit Kunden, die Holz kaufen wollen, schnell einen Überblick bekommen.

Inhalt: Holzprodukte, Firmengeschichte, Kontakt, Anfahrt. Mehr nicht. Eine einzige Seite (Onepager) plus Impressum und Datenschutz reicht.

## Gebaut wird mit dem Skill `website-bauen`

Der Skill liegt in `.claude/skills/website-bauen/` (unverändert von github.com/Julian-Ivanov/website-bauen). Für dieses Projekt gelten diese Abweichungen, sie gehen dem Skill vor:

1. **Wer am PC sitzt:** ennos Vater. Er hat noch nie mit Claude gearbeitet. Kurze Sätze, keine Fachwörter, jeden Schritt in einem Satz erklären. Nie mehr als eine Sache gleichzeitig verlangen.
2. **Fragen immer als Antwortknöpfe.** Jede Frage mit zwei bis vier fertigen Antworten zum Anklicken, die empfohlene zuerst. Freitext nur, wenn es nicht anders geht (Firmengeschichte, Öffnungszeiten). Dann Beispielsätze vorgeben, die er nur anpassen muss.
3. **Kein DataForSEO, keine Keyword-Recherche.** Phase 2 B und C entfallen bis auf eine kurze Google-Suche nach zwei, drei Sägewerken in der Nähe als Vorbild. Kein Konto, kein Geld.
4. **Keine neue Marke.** Der Firmenname steht fest. Gibt es kein Logo, wird kein Logo-Prozess gestartet: ein schlichter Schriftzug reicht. Phase 1 kurz halten.
5. **Anfahrt ohne eingebettete Google-Karte.** Nur Adresse, ein Satz zur Anfahrt und ein Link „In Google Maps öffnen“. So braucht die Seite keinen Cookie-Banner.
6. **Kontakt einfach halten:** Telefon und E-Mail als Link. Ein Formular nur, wenn der Vater es ausdrücklich will.
7. **Nichts erfinden.** Keine Preise, Jahreszahlen, Holzarten oder Leistungen, die er nicht selbst genannt hat.
8. **Fotos:** Echte Fotos vom Sägewerk und vom Holz liegen in `fotos/` bzw. im Projektordner `/mnt/project-files/saegewerk/fotos/`. Keine Stockfotos ohne Rückfrage.
9. **Hosting (entschieden 06.12.2026):** Cloudflare Pages, kostenlos, an dieses GitHub-Repo gekoppelt. Die fertige Seite liegt im Ordner `website/` (nur Dateien, die live gehen). Domain: .de bei INWX, Nameserver später auf Cloudflare. Kein PHP: `anfrage.php` und `.htaccess` aus Phase 7 entfallen. Weiterleitungen und Header über `_redirects` und `_headers` von Cloudflare. Formular nur als `mailto:` oder Formulardienst. In Phase 7 den Weg „Ohne MCP“ nehmen, der Upload ist ein Push auf `main`.
10. **Live-Schritte** (Hosting, Domain, Upload) macht enno oder sie passieren nur mit seinem OK.

Stand und Entscheidungen stehen in `WEBSITE-STATUS.md`, sobald der Skill gestartet wurde.
