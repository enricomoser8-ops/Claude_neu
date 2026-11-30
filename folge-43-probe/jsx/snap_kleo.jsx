// Standbilder der Master-Comp Folge 43 Probe -> out/png/ (halbe Aufloesung, nach jedem Schluesselwort, kurz vor jedem Schnitt, alle 2 s).
// Lauf: node edit-tools\ae.mjs <diese Datei> 900000
var BASE = "C:/Users/Enrico/Claude/Podcast-Folgen/Folge-43-Kleopatra/probe/"; var T = [0.7, 1.0, 2.46, 3.0, 3.22, 3.52, 3.74, 5.0, 5.28, 5.42, 6.48, 6.7, 7.0, 8.62, 9.0, 10.24, 10.94, 11.0, 11.5, 12.16, 12.9, 13.0, 14.08, 14.86, 15.0, 15.58, 17.0, 18.14, 19.0, 19.28, 19.42, 20.98, 21.0, 22.66, 22.98, 23.0, 23.16, 25.0, 25.32, 26.8, 27.0, 27.38, 29.0, 30.8, 31.0, 32.04, 32.94, 33.0, 34.16, 34.92, 35.0, 35.06, 37.0, 37.48, 37.88, 39.0, 39.02, 40.5, 41.0, 41.9, 43.0, 44.96, 45.0, 45.68, 45.86, 47.0, 47.08, 48.14, 49.0, 49.98, 51.0, 52.84, 53.0, 53.34, 54.98, 55.0, 55.02, 57.0, 57.74, 59.0, 59.86, 60.9, 61.0, 61.14, 63.0, 63.28, 64.5, 64.94, 65.0, 65.02, 67.0, 67.16, 68.74, 69.0, 69.26, 69.28, 71.0, 71.74, 73.0, 73.02, 73.62, 73.66, 74.84, 75.0, 75.76, 76.54, 77.0, 77.26, 78.34, 79.0, 80.6, 81.0, 81.92, 83.0, 83.06, 84.26, 84.34, 85.0, 86.42, 86.6, 87.0, 87.94, 88.52, 89.0, 90.24, 90.46, 90.5, 91.0, 92.08, 93.0, 93.6, 93.66, 95.0, 95.46, 97.0, 97.08, 98.0, 98.78, 99.0, 99.18, 101.0, 102.16, 102.82, 103.0, 104.64, 105.0, 105.32, 105.68, 105.86, 107.0, 108.06, 109.0, 109.18, 111.0, 111.48, 111.54, 112.96, 113.0, 113.88, 115.0, 115.4, 115.74, 115.96, 116.02, 117.0, 117.28, 118.02, 119.0, 119.36, 120.02, 121.0, 121.68, 123.0, 124.36, 124.54, 125.0, 126.56, 127.0, 127.56, 128.0, 129.0, 129.06]; var NAME = "Folge 43 Probe Einstieg (kleo43) (16x9)";
var comp = null; for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (it instanceof CompItem && it.name === NAME) comp = it; }
if (!comp) return "Comp fehlt: " + NAME;

new Folder(BASE + "out/png").create(); app.beginSuppressDialogs();
try { app.purge(PurgeTarget.ALL_CACHES); } catch (e0) {}
var res = comp.resolutionFactor; comp.resolutionFactor = [2, 2]; var out = [];
for (var k = 0; k < T.length; k++) {
  if (k > 0 && k % 20 === 0) { try { app.purge(PurgeTarget.ALL_CACHES); } catch (e1) {} }
  var f = new File(BASE + "out/png/wr_" + ("0000" + Math.round(T[k] * 100)).slice(-5) + ".png");
  try { comp.saveFrameToPng(T[k], f); out.push(f.name); } catch (e) { out.push("FEHLER " + T[k] + ": " + e); } }
comp.resolutionFactor = res; try { app.purge(PurgeTarget.ALL_CACHES); } catch (e2) {}
app.endSuppressDialogs(false);
return out.length + " PNGs (werden asynchron geschrieben, ca. 1 Minute warten)\n" + out.join("\n");
