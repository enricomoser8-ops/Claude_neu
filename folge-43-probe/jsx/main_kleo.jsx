// ===================== Aufbau: Projekt, Szenen, Master, Untertitel, Logo, Ton (25 fps) =====================
// Baut wie die Vorlage in das GERADE OFFENE Projekt (am PC: C:\\Users\\Enrico\\...\\kleopatra.aep) und ersetzt NUR den eigenen Top-Ordner D.title
// (andere Shorts bleiben unberuehrt). Vorher Backup: Podcast-Folgen\\Folge-43-Kleopatra\\Backups\\.
var PROJNAME = "kleopatra.aep";   // erwartetes Zielprojekt (es wird immer das offene, gespeicherte Projekt benutzt; nur der eigene Ordner D.title wird ersetzt)
new Folder(BASE + "out").create();
app.beginSuppressDialogs();
plog("Start " + D.title);
var cur = app.project;
if (cur.file === null) { app.endSuppressDialogs(false); return "ABGEBROCHEN: kein gespeichertes Projekt offen. Bitte " + PROJNAME + " oeffnen (vorher Backup) und neu starten."; }
proj = app.project;
if (proj.file.name !== PROJNAME) log.push("HINWEIS: offen ist " + proj.file.name + " (erwartet " + PROJNAME + "), gebaut wird trotzdem nur in den eigenen Ordner " + D.title);
for (var i = proj.numItems; i >= 1; i--) { var fi = proj.item(i); if (fi instanceof FolderItem && fi.parentFolder === proj.rootFolder && fi.name === D.title) fi.remove(); }
app.beginUndoGroup(D.title);
var fRoot = proj.items.addFolder(D.title);
var fAssets = proj.items.addFolder("Assets (kleo43)"); fAssets.parentFolder = fRoot;
var fPre = proj.items.addFolder("Bausteine (kleo43)"); fPre.parentFolder = fRoot;
var fScenes = proj.items.addFolder("Szenen (kleo43)"); fScenes.parentFolder = fRoot;

var sceneComps = [];
for (var si = 0; si < D.scenes.length; si++) {
  (function (s) {
    step(s.id, function () {
      var c = mkComp((si + 1 < 10 ? "0" : "") + (si + 1) + " " + s.id, W, H, s.dur);
      CURSCENE = s.id; B[s.id](c, s.k); CURSCENE = null;
      var ca = checkAnims(s.id, s.dur); for (var q = 0; q < ca.length; q++) log.push(ca[q]);
      sceneComps.push([s, c]);
    });
  })(D.scenes[si]);
}
var MAIN;
step("Master", function () {
  KEYP = "";   // Master heisst genau D.title + " (16x9)" (snap/render suchen diesen Namen)
  var m = MAIN = mkComp(D.title + " (16x9)", W, H, D.end, fRoot);
  for (var i = 0; i < sceneComps.length; i++) {
    var s = sceneComps[i][0], L = m.layers.add(sceneComps[i][1]);
    L.startTime = s.start; L.inPoint = s.start; L.outPoint = Math.min(D.end, s.end);
  }
  masterSauce(m);
  // Folge 43: keine Untertitel (Briefing 30.11.: Text nur als Vox-Objekt)
  // rundes Kanal-Logo unten links (Folge 16:9: Mitte 88/996, 84 px); weg, solange das grosse Logo steht (D.logoAus)
  var so = D.scenes[D.scenes.length - 1];
  var lgE = cornerLogo(m, "archiv/logo-ecke.png", 88, 996, 84, 0, D.end);
  // 30.11.: weg, solange ein grosses Kanal-Logo im Bild steht (willkommen: eckiges Logo, folgen: rundes Logo), dazwischen wieder da (harte Schnitte)
  if (lgE && D.logoAus) { hold(lgE.opacity, 0, 95); hold(lgE.opacity, D.logoAus, 0); if (D.logoWieder) hold(lgE.opacity, D.logoWieder, 95); if (D.logoFolgen) hold(lgE.opacity, D.logoFolgen, 0); }
  for (var a = 0; a < D.audio.length; a++) {
    var f = new File(BASE + D.audio[a]);
    if (!f.exists) { log.push("TON FEHLT: " + D.audio[a]); continue; }
    var au = m.layers.add(imp(D.audio[a])); au.name = "Ton: " + D.audio[a]; au.moveToEnd();
  }
  masterCA(m);   // einzige Quick Chromatic Aberration 3: oberste Einstellungsebene (ueber Untertiteln und Logo)
  m.openInViewer();
});
app.endUndoGroup();
step("Speichern", function () { proj.save(); });
app.endSuppressDialogs(false);
plog("Ende");
var miss = []; for (var mk in FX_MISSING) miss.push(mk);
var nErr = 0, nCut = 0, nKnapp = 0;
for (var e = 0; e < log.length; e++) { if (log[e].indexOf("FEHLER") === 0) nErr++; if (log[e].indexOf("ABGESCHNITTEN") === 0) nCut++; if (log[e].indexOf("KNAPP") === 0) nKnapp++; }
return nErr + " Fehler | " + nCut + " ABGESCHNITTEN | " + nKnapp + " KNAPP" + (miss.length ? " | FEHLENDE EFFEKTE: " + miss.join(", ") : " | alle Effekte da") + "\n" + log.join("\n");
