// HAND-VERSION fuer After Effects: Datei > Skripte > Skriptdatei ausfuehren.
(function () {
var __r = (function () {
// Standbilder der Master-Comp -> out/png/ (halbe Aufloesung, alle 0,8 s, kurz nach jedem Schluesselwort, kurz vor jedem Schnitt).
// Lauf: node edit-tools\ae.mjs <diese Datei> 900000
var BASE = "C:/Users/Enrico/Claude/Podcast-Shorts/tage/2026-12-02/ae-sirup/"; var T = [0.4, 0.62, 1.2, 1.84, 2.0, 2.36, 2.8, 2.96, 3.2, 3.6, 3.96, 4.4, 4.9, 5.2, 5.52, 6.0, 6.68, 6.8, 6.92, 7.6, 8.18, 8.4, 8.46, 8.98, 9.2, 9.36, 10.0, 10.06, 10.74, 10.8, 11.32, 11.6, 11.98, 12.4, 13.0, 13.08, 13.2, 14.0, 14.14, 14.62, 14.72, 14.8, 15.52, 15.6, 16.4, 16.64, 17.2, 17.44, 17.94, 18.0, 18.12, 18.16, 18.8, 19.16, 19.52, 19.6, 20.08, 20.2, 20.4, 20.94, 21.2, 22.0, 22.18, 22.8, 23.02, 23.34, 23.6, 23.7, 24.4, 24.84, 25.08, 25.2, 25.24, 26.0, 26.4, 26.68, 26.8, 27.6, 27.7, 28.4, 29.0, 29.2, 30.0, 30.46, 30.8, 31.18, 31.6, 31.96, 32.4, 32.52, 32.84, 33.2, 34.0, 34.16, 34.8, 34.96, 35.14, 35.6, 35.92, 36.0, 36.4, 37.06, 37.2, 38.0, 38.56, 38.8, 39.58, 39.6, 40.4, 40.92]; var NAME = "Short 02.12. Sirup (sirup) (9x16)";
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
