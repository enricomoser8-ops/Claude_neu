// HAND-VERSION fuer After Effects: Datei > Skripte > Skriptdatei ausfuehren.
(function () {
var __r = (function () {
// Standbilder der Master-Comp -> out/png/ (halbe Aufloesung, alle 0,8 s, kurz nach jedem Schluesselwort, kurz vor jedem Schnitt).
// Lauf: node edit-tools\ae.mjs <diese Datei> 900000
var BASE = "C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-12-03/ae-tulpen/"; var T = [0.4, 0.88, 1.2, 2.0, 2.02, 2.66, 2.8, 2.96, 3.39, 3.6, 4.34, 4.4, 4.96, 5.04, 5.2, 5.39, 6.0, 6.72, 6.8, 7.53, 7.6, 8.17, 8.4, 8.79, 8.96, 9.2, 9.31, 9.93, 10.0, 10.56, 10.8, 10.87, 11.4, 11.6, 12.13, 12.4, 12.96, 13.08, 13.2, 13.39, 14.0, 14.8, 14.96, 15.48, 15.6, 16.16, 16.4, 16.41, 17.2, 17.33, 17.44, 18.0, 18.8, 19.52, 19.6, 20.04, 20.4, 21.08, 21.2, 21.28, 21.39, 22.0, 22.13, 22.8, 22.86, 23.56, 23.6, 24.4, 24.81, 25.2, 26.0, 26.14, 26.45, 26.8, 27.28, 27.6, 28.4, 28.73, 29.04, 29.2, 30.0, 30.07, 30.8, 31.32, 31.6, 31.94, 32.4, 32.76, 32.98, 33.2, 34.0, 34.03, 34.8, 35.46, 35.6, 36.4, 36.5, 37.2, 37.76]; var NAME = "Short 03.12. Tulpen (tulpen) (9x16)";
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

})();
try { var __b = "C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-12-03/ae-tulpen/"; new Folder(__b + "out").create(); var __f = new File(__b + "out/ergebnis_snap_tulpen.txt"); __f.encoding = "UTF-8"; __f.open("w"); __f.write(String(__r)); __f.close(); } catch (e) {}
alert(String(__r).substr(0, 1500));
})();
