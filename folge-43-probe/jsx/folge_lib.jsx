// ===================== Folge 43 Kleopatra (16:9, 1920x1080, 25 fps): Anpassungen der Shorts-Bausteine =====================
// Kommt NACH hubble_lib.jsx: spaetere Funktions-Deklarationen ersetzen die Shorts-Versionen (credits, schichten).
// enno 30.11.: Folgen bekommen den normalen Vox-Papiergrund wie Chris Moran (keine Bild-Collagen), keine Untertitel,
// Farben nach Bedeutung (nicht alles orange), rundes Logo unten links (88/996, 84 px), Bildquelle klein unten rechts.
CX = 960; SCY = 540; FCY = 540; ABZ_DX = 0; ABZ_DY = 0;
var KNOPF_FARBE = null; var LAPIS = "#1F5FA8", TUERKIS = "#1E9C9C", PURPUR = "#7A2850", GOLD = "#C9A227", MYTHOS = "#8A8273", GRAPHIT = "#2A2826", HELLBLAU = "#8FC3E8";

// Bildquelle: eine Zeile unten rechts, rechtsbuendig, klein, lesbar auf hellem und dunklem Papier
function credits(c, ks) {
  var seen = {}, L = [];
  for (var i = 0; i < ks.length; i++) { var s = D.credits[ks[i]]; if (s === undefined) { log.push("FEHLER Bildnachweis fehlt: " + ks[i]); continue; } if (s && !seen[s]) { seen[s] = 1; L.push(s); } }
  if (!L.length) return;
  var S = D.schicht && CURSCENE ? D.schicht[CURSCENE] : null, dunkel = S && S.mode === "dunkel";
  var l = txt(c, L.join("  /  "), "CourierNewPSMT", 19, dunkel ? "#CFC9BE" : "#4A463F", [0, 0], ParagraphJustification.RIGHT_JUSTIFY, 0);
  l.name = "FIX Bildquelle";
  var rc = l.sourceRectAtTime(0, false);
  l.anchorPoint.setValue([rc.left + rc.width, rc.top + rc.height]);
  l.position.setValue([1872, 1062]); l.opacity.setValue(85);
  var sk = rc.width > 960 ? 960 / rc.width : 1;
  if (sk < 1) l.scale.setValue([sk * 100, sk * 100]);
  var pw = Math.round(rc.width * sk + 26), ph = Math.round(rc.height * sk + 12);
  var pl = solid(c, "FIX Bildquelle Hof", dunkel ? "#1E1B17" : "#F4F0E6", pw, ph);   // RC 30.11.: auf Karten/Purpur unlesbar -> Plaettchen
  pl.position.setValue([1872 - rc.width * sk / 2, 1062 - rc.height * sk / 2]); pl.opacity.setValue(72);
  pl.moveToBeginning(); l.moveToBeginning();
}

// Papiergrund statt Collage: vorgerendertes Vox-Papier (tex/papier-hell.jpg bzw. papier-dunkel.jpg, 110 %: Faser, Halftone, Raster, Vignette),
// treibt langsam (lebt), dazu ein leichtes Lichtleck. HELL: Bleistift graphit, sonst creme; Marker immer gelb.
function schichten(c, sid, opt) {
  opt = opt || {};
  var S = D.schicht[sid], d = c.duration, out = [];
  SCH_REL = [];
  if (!S) { log.push("FEHLER Schicht fehlt: " + sid); return out; }
  HELL = S.mode !== "dunkel"; LINIE = HELL ? GRAPHIT : CREAM; MARK = HELL ? GRAPHIT : YEL;
  NOANIM = true;   // die Drift laeuft bewusst bis zum Schnitt
  var it = imp(HELL ? "tex/papier-hell.jpg" : "tex/papier-dunkel.jpg");
  if (it) {
    var g = c.layers.add(it); g.name = "Grund Foto Papier " + S.mode;
    var dx = (S.drift && S.drift[0]) || -16, dy = (S.drift && S.drift[1]) || -9;
    keys(g.position, [0, d], [[960, 540], [960 + dx, 540 + dy]], 30);
    keys(g.scale, [0, d], [[100, 100], [101.5, 101.5]], 30);
    out.push(g);
  }
  var lk = lensLeak(c, HELL ? 7 : 10);
  NOANIM = false;
  return out;
}
// Ruhiger leerer Bilderrahmen aus Papier (fuer Personen ohne echtes Bild, z. B. Apollodoros): Passepartout + Rahmenlinie + Schatten
function leerRahmen(c, name, x, y, w, h, rot, t0, mode) {
  var l = shape(c, "Rahmen " + name), g = grp(l, "Rahmen");
  addPath(g, rectP(w, h, 0, 0)); fill(g, HELL ? "#F1EADB" : "#2C2925"); stroke(g, HELL ? "#5C554A" : "#B9B0A0", 6);
  var g2 = grp(l, "Innen"); addPath(g2, rectP(w - 70, h - 70, 0, 0)); stroke(g2, HELL ? "#8C8577" : "#7E776B", 3);
  l.position.setValue([x, y]); l.rotation.setValue(rot || 0);
  schatten(l, 140); papierLeben(l, 0.8);
  if (mode === "drop") dropIn(l, t0, 150, 0.3); else if (mode === "pop") popIn(l, t0, -4); else setIn(l, t0);
  return l;
}
