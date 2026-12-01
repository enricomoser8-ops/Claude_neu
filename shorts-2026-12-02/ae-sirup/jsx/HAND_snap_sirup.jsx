// HAND-VERSION fuer After Effects: Datei > Skripte > Skriptdatei ausfuehren.
(function () {
var __r = (function () {
// Standbilder der Master-Comp -> out/png/ (halbe Aufloesung, alle 0,8 s, kurz nach jedem Schluesselwort, kurz vor jedem Schnitt).
// Lauf: node edit-tools\ae.mjs <diese Datei> 900000
var BASE = "C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-12-02/ae-sirup/"; var T = [0.4, 0.89, 1.2, 2.0, 2.08, 2.3, 2.8, 2.96, 3.29, 3.6, 3.83, 4.4, 4.89, 5.2, 5.33, 6.0, 6.2, 6.3, 6.8, 7.49, 7.6, 7.71, 8.23, 8.24, 8.4, 9.09, 9.2, 9.86, 10.0, 10.52, 10.8, 10.96, 11.6, 11.84, 11.95, 12.4, 13.0, 13.02, 13.2, 13.34, 14.0, 14.2, 14.32, 14.8, 15.29, 15.6, 16.27, 16.4, 17.16, 17.2, 17.6, 17.7, 17.92, 18.0, 18.79, 18.8, 19.23, 19.6, 19.68, 20.0, 20.4, 20.76, 21.2, 22.0, 22.19, 22.61, 22.8, 23.28, 23.5, 23.6, 24.4, 24.68, 24.72, 25.13, 25.2, 25.79, 26.0, 26.8, 27.2, 27.6, 28.4, 28.51, 29.05, 29.2, 29.69, 30.0, 30.11, 30.32, 30.8, 31.6, 31.92, 32.4, 32.59, 32.91, 33.2, 33.44, 33.55, 34.0, 34.73, 34.8, 35.6, 36.22, 36.4, 37.2, 37.31, 38.0, 38.56]; var NAME = "Short 02.12. Sirup (sirup) (9x16)";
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
try { var __b = "C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-12-02/ae-sirup/"; new Folder(__b + "out").create(); var __f = new File(__b + "out/ergebnis_snap_sirup.txt"); __f.encoding = "UTF-8"; __f.open("w"); __f.write(String(__r)); __f.close(); } catch (e) {}
alert(String(__r).substr(0, 1500));
})();
