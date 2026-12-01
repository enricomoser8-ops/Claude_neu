// Folge 43: Render-Bloecke von hoechstens 2 Minuten ab Teil 5 (enno 01.12.: laengere Comps lassen sich nicht rendern).
// Schnitte liegen auf Szenenschnitten, damit die Naht unsichtbar bleibt. Ersetzt nur den Ordner "Folge 43 Render-Bloecke".
// Claude rendert nie; enno rendert die Bloecke selbst und setzt sie in der Reihenfolge 5a, 5b, 5c, 6, 7 hinter Teil 4.
var FPS = 25;
var BL = [
  { name: "Folge 43 Block 5a (Teil 5, 0-99.12 s)", teil: 5, von: 0.00, bis: 99.12 },
  { name: "Folge 43 Block 5b (Teil 5, 99.12-194.32 s)", teil: 5, von: 99.12, bis: 194.32 },
  { name: "Folge 43 Block 5c (Teil 5, 194.32-293.96 s)", teil: 5, von: 194.32, bis: 293.96 },
  { name: "Folge 43 Block 6 (ganzer Teil 6)", teil: 6, von: 0.00, bis: 118.80 },
  { name: "Folge 43 Block 7 (ganzer Teil 7)", teil: 7, von: 0.00, bis: 86.72 }
];
function teilComp(n) {
  var pre = "Folge 43 Teil " + n + " ", hit = null;
  for (var i = 1; i <= app.project.numItems; i++) {
    var it = app.project.item(i);
    if (it instanceof CompItem && it.name.indexOf(pre) === 0 && it.name.indexOf("(k43t" + n + ")") >= 0) hit = it;
  }
  return hit;
}
app.beginUndoGroup("Folge 43 Render-Bloecke");
for (var i = app.project.numItems; i >= 1; i--) { var fi = app.project.item(i); if (fi instanceof FolderItem && fi.name === "Folge 43 Render-Bloecke") fi.remove(); }
var fold = app.project.items.addFolder("Folge 43 Render-Bloecke");
var log = [];
for (var b = 0; b < BL.length; b++) {
  var B = BL[b], src = teilComp(B.teil);
  if (!src) { log.push("FEHLT: Teil " + B.teil); continue; }
  var dur = Math.round((B.bis - B.von) * FPS) / FPS;
  var c = app.project.items.addComp(B.name, 1920, 1080, 1, dur, FPS); c.parentFolder = fold; c.bgColor = src.bgColor;
  var L = c.layers.add(src); L.startTime = -B.von;
  log.push(B.name + ": " + dur.toFixed(2) + " s aus '" + src.name + "' (" + src.duration.toFixed(2) + " s)");
}
app.endUndoGroup();
app.project.save();
return log.join("\n");
