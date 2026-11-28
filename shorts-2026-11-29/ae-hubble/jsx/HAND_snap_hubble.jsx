// HAND-VERSION fuer After Effects: Datei > Skripte > Skriptdatei ausfuehren.
(function () {
var __r = (function () {
// Standbilder der Master-Comp -> out/png/ (halbe Aufloesung, alle 0,8 s, kurz nach jedem Schluesselwort, kurz vor jedem Schnitt).
// Lauf: node edit-tools\ae.mjs <diese Datei> 900000
var BASE = "C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-11-29/ae-hubble/"; var T = [0.4, 0.87, 1.2, 1.67, 2.0, 2.04, 2.29, 2.8, 2.98, 3.6, 3.64, 4.4, 4.68, 5.04, 5.2, 6.0, 6.23, 6.64, 6.8, 6.94, 7.56, 7.6, 8.32, 8.36, 8.4, 9.2, 9.37, 9.66, 9.92, 10.0, 10.17, 10.76, 10.8, 11.57, 11.6, 12.37, 12.4, 12.52, 12.57, 12.78, 13.2, 13.88, 14.0, 14.59, 14.8, 15.28, 15.57, 15.6, 16.4, 16.49, 16.79, 16.96, 17.2, 18.0, 18.09, 18.16, 18.8, 19.0, 19.6, 20.11, 20.31, 20.4, 21.02, 21.2, 21.71, 22.0, 22.28, 22.6, 22.8, 23.29, 23.6, 24.35, 24.4, 24.65, 25.0, 25.2, 25.34, 25.84, 26.0, 26.05, 26.8, 27.28, 27.33, 27.6, 28.4, 28.63, 28.88, 28.93, 29.2, 29.32, 30.0, 30.24, 30.8, 31.13, 31.6, 31.61, 31.76, 32.12, 32.4, 33.03, 33.2, 34.0, 34.41, 34.8, 35.42, 35.6, 36.4, 36.64]; var NAME = "Short 29.11. Hubble (hubble) (9x16)";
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
try { var __b = "C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-11-29/ae-hubble/"; new Folder(__b + "out").create(); var __f = new File(__b + "out/ergebnis_snap_hubble.txt"); __f.encoding = "UTF-8"; __f.open("w"); __f.write(String(__r)); __f.close(); } catch (e) {}
alert(String(__r).substr(0, 1500));
})();
