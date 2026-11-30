// HAND-VERSION fuer After Effects: Datei > Skripte > Skriptdatei ausfuehren.
(function () {
var __r = (function () {
// Standbilder der Master-Comp -> out/png/ (halbe Aufloesung, alle 0,8 s, kurz nach jedem Schluesselwort, kurz vor jedem Schnitt).
// Lauf: node edit-tools\ae.mjs <diese Datei> 900000
var BASE = "C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-11-29/ae-hubble/"; var T = [0.4, 1.2, 1.95, 2.0, 2.49, 2.8, 3.12, 3.36, 3.6, 4.21, 4.4, 5.18, 5.2, 6.0, 6.03, 6.04, 6.8, 7.1, 7.6, 8.17, 8.4, 8.8, 8.83, 9.04, 9.2, 10.0, 10.21, 10.53, 10.8, 10.92, 11.16, 11.6, 12.4, 12.54, 13.2, 13.3, 14.0, 14.8, 15.02, 15.24, 15.46, 15.6, 16.31, 16.4, 16.92, 17.04, 17.2, 18.0, 18.09, 18.2, 18.8, 19.37, 19.6, 20.4, 20.44, 21.2, 21.61, 22.0, 22.14, 22.44, 22.77, 22.8, 23.6, 23.63, 24.26, 24.4, 24.57, 25.2, 25.52, 25.64, 26.0, 26.06, 26.5, 26.8, 27.32, 27.35, 27.6, 27.76, 28.4, 28.83, 29.2, 29.68, 30.0, 30.19, 30.4, 30.73, 30.8, 31.26, 31.6, 31.91, 32.12, 32.4, 32.43, 33.2, 33.4, 34.0, 34.8, 34.86, 35.6, 35.93, 36.4, 37.2]; var NAME = "Short 29.11. Hubble (hubble) (9x16)";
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
