// HAND-VERSION fuer After Effects: Datei > Skripte > Skriptdatei ausfuehren.
(function () {
var __r = (function () {
// Standbilder der Master-Comp -> out/png/ (halbe Aufloesung, alle 0,8 s, kurz nach jedem Schluesselwort, kurz vor jedem Schnitt).
// Lauf: node edit-tools\ae.mjs <diese Datei> 900000
var BASE = "C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-11-27/ae-penicillin/"; var T = [0.4, 0.59, 1.2, 1.47, 2.0, 2.8, 3.6, 3.91, 4.16, 4.4, 5.2, 5.41, 5.69, 6.0, 6.8, 6.92, 7.6, 7.83, 8.4, 8.97, 9.2, 9.29, 10.0, 10.79, 10.8, 11.6, 11.79, 12.4, 12.67, 12.84, 13.2, 13.81, 14.0, 14.63, 14.8, 15.6, 15.79, 16.4, 17.2, 17.45, 17.56, 18.0, 18.69, 18.8, 19.51, 19.6, 20.4, 20.81, 21.16, 21.2, 22.0, 22.37, 22.8, 23.55, 23.6, 24.13, 24.4, 25.2, 26.0, 26.8, 27.15, 27.36, 27.51, 27.6, 28.33, 28.4, 28.83, 29.2, 30.0, 30.29, 30.8, 30.88, 30.89, 31.6, 31.95, 32.4, 32.49, 33.2, 34.0, 34.51, 34.8, 34.84, 35.6, 36.4, 36.93, 37.2, 37.57, 38.0, 38.49, 38.8, 39.6, 39.61, 40.4, 40.71, 41.2, 42.0, 42.17, 42.8, 43.17, 43.6, 44.4, 44.52]; var NAME = "Short 27.11. Penicillin (penicillin) (9x16)";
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
try { var __b = "C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-11-27/ae-penicillin/"; new Folder(__b + "out").create(); var __f = new File(__b + "out/ergebnis_snap_penicillin.txt"); __f.encoding = "UTF-8"; __f.open("w"); __f.write(String(__r)); __f.close(); } catch (e) {}
alert(String(__r).substr(0, 1500));
})();
