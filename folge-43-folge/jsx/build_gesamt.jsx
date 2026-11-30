// Folge 43 Kleopatra: Gesamt-Comp aus den 8 Teil-Mastern (jeder Teil traegt seinen eigenen Ton teilN.wav). Erst alle build_tN.jsx laufen lassen.
// Ersetzt nur den Ordner "Folge 43 GESAMT". enno rendert selbst (Claude rendert nie).
var TEILE = [{"name": "Folge 43 Teil 0 Einstieg (k43t0) (16x9)", "start": 0.0, "dauer": 129.64}, {"name": "Folge 43 Teil 1 Kapitel 1 (k43t1) (16x9)", "start": 129.64, "dauer": 168.12}, {"name": "Folge 43 Teil 2 Kapitel 2 (k43t2) (16x9)", "start": 297.76, "dauer": 156.4}, {"name": "Folge 43 Teil 3 Kapitel 3 (k43t3) (16x9)", "start": 454.16, "dauer": 265.8}, {"name": "Folge 43 Teil 4 Kapitel 4 (k43t4) (16x9)", "start": 719.96, "dauer": 221.12}, {"name": "Folge 43 Teil 5 Kapitel 5 (k43t5) (16x9)", "start": 941.08, "dauer": 293.96}, {"name": "Folge 43 Teil 6 Kapitel 6 (k43t6) (16x9)", "start": 1235.04, "dauer": 118.8}, {"name": "Folge 43 Teil 7 Outro (k43t7) (16x9)", "start": 1353.84, "dauer": 86.72}]; var GES = "Folge 43 Kleopatra GESAMT (16x9)"; var ENDE = 1440.56;
function findComp(n) { for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (it instanceof CompItem && it.name === n) return it; } return null; }
if (!app.project.file) return "ABGEBROCHEN: kein gespeichertes Projekt offen";
app.beginSuppressDialogs(); app.beginUndoGroup(GES);
for (var i = app.project.numItems; i >= 1; i--) { var fi = app.project.item(i); if (fi instanceof FolderItem && fi.name === "Folge 43 GESAMT") fi.remove(); }
var fold = app.project.items.addFolder("Folge 43 GESAMT");
var g = app.project.items.addComp(GES, 1920, 1080, 1, ENDE, 25); g.parentFolder = fold; g.bgColor = [0.96, 0.95, 0.92];
var log = [], fehlt = 0;
for (var t = 0; t < TEILE.length; t++) {
  var c = findComp(TEILE[t].name);
  if (!c) { log.push("FEHLT: " + TEILE[t].name); fehlt++; continue; }
  if (Math.abs(c.duration - TEILE[t].dauer) > 0.05) log.push("LAENGE: " + c.name + " " + c.duration.toFixed(2) + " statt " + TEILE[t].dauer);
  var L = g.layers.add(c); L.startTime = TEILE[t].start; L.moveToEnd(); L.name = "Teil " + t;
}
app.endUndoGroup(); app.project.save(); app.endSuppressDialogs(false); g.openInViewer();
return (fehlt ? fehlt + " Teile FEHLEN" : "alle 8 Teile drin") + " | Gesamt " + ENDE.toFixed(2) + " s\n" + log.join("\n");
