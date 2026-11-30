// Leert den Arbeitsspeicher- und Festplatten-Cache von After Effects (Bearbeiten > Bereinigen > Alle Speicher und Datentraeger-Cache).
try { app.purge(PurgeTarget.ALL_CACHES); } catch (e) { return "purge FEHLER: " + e; }
return "Cache geleert";
