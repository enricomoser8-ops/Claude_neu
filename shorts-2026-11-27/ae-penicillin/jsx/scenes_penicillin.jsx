// ===================== Szenen: Short 27.11.2026 "Nobelpreis fuer ein unordentliches Labor" (penicillin) =====================
// Stil wie Apollo 13 Runde 2 (enno 25.11.): Tint-Collage-Hintergrund Schwarz/Weiss im Wechsel (schichten), davor echte Fotos MITTIG
// (Szenen-x 470 + ABZ_DX 70 = 540), Bildquelle senkrecht links (credits), Untertitel von uns im Master (main_penicillin.jsx).
// Je Szene >= 2 verschiedene Vox-Geraete nacheinander, jedes als Kind des Bildes an einem echten Bildpunkt (data/bilder.json, Bildpixel),
// genau 1 Hauptgeraet, nie dasselbe Hauptgeraet zweimal hintereinander. NUR EIN FOKUS zur Zeit (Kreis/Lupe endet, bevor der naechste kommt).
// 28.11. (enno): Text nur mit NEUER Info und nur im Vox-Stil (vTipp Schreibmaschine auf Papierstreifen, vZahl Serifenzahl, Zeitungsausschnitt +
// Textmarker), jeder Buchstabe mit Tastenanschlag; Vordergrund = ausgeschnittene Sticker-Objekte (o-*.png) statt Rechteck-Fotos, wo es passt. Querformat-Abzuege 740 breit (rechte Rotzone ab x 930 frei).
// PC 28.11. (Render frei) eingearbeitet: Kreis erst nach dem Tippen, Pfeilziele aufs Gesicht/Objekt, Callout-Deckkraft 70, Outro-Knopf y 1050 / "In der Bio" y 1235.
// k = Zeiten der Schluesselwoerter ab Szenenanfang.
var B = {};
// spaetester Start, damit eine Animation (dauer) noch >= 9 Frames vor dem Schnitt fertig steht
function bis(c, t, dauer) { return Math.max(0.04, Math.min(t, c.duration - (dauer || 0) - f2s(9))); }
function px(A, fx, fy) { return [fx * A.iw, fy * A.ih]; }
function ende(l, t) { if (l && t > l.inPoint + f2s(MIN_STAND + 10)) l.outPoint = t; else if (l && typeof global !== "undefined") (global.ENDE_KNAPP = global.ENDE_KNAPP || []).push(CURSCENE + ": " + l.name + " @" + l.inPoint.toFixed(2) + " s");   // nur im Mock: Geraet endet NICHT (zwei Fokusse) -> aemock meldet FOKUS
  return l; }   // ein Fokus zur Zeit: Geraet endet vor dem naechsten

// Muenze (Vox-Form): goldene Scheibe wirbelt hoch und dreht sich (Skalierung x), Kind des Abzugs am Bildpunkt p
function aMuenze(c, A, p, t0, t1, haupt) {
  var k = 1 / A.s, l = shape(c, "Muenze");
  var g = grp(l, "Scheibe"); ellipseG(g, 120 * k, 120 * k, 0, 0); fill(g, "#C9A227"); stroke(g, "#7A5A12", 6 * k);
  var g2 = grp(l, "Rand innen"); ellipseG(g2, 84 * k, 84 * k, 0, 0); stroke(g2, "#F1D77A", 5 * k);
  anAbz(A, l); l.position.setValue(p);
  var T = [], V = [], n = Math.max(3, Math.round((t1 - t0) / 0.12));
  for (var i = 0; i <= n; i++) { T.push(t0 + i * (t1 - t0) / n); V.push([i === n ? 100 : (i % 2 ? 12 : 100), 100]); }
  keys(l.scale, T, V, 30);
  keys(l.position, [t0, (t0 + t1) / 2, t1], [[p[0], p[1] + 40 * k], [p[0], p[1] - 140 * k], [p[0], p[1]]], [[30, 30], [60, 60], [80, 80]]);
  var ds = addFx(l, "ADBE Drop Shadow", "Muenze Schatten"); if (ds) { setP(ds, ["Opacity"], 140); setP(ds, ["Distance"], 8); setP(ds, ["Softness"], 16); }
  l.inPoint = t0;
  return voxTag(l, "muenze", haupt);
}
// Kamera-Blitz auf dem Foto: weisse Flaeche in Bildgroesse (Kind des Abzugs), 2 Frames hoch, 5 Frames runter
function aBlitz(c, A, t0, haupt) {
  var l = solid(c, "Blitz " + A.file, "#FFFFFF", A.iw, A.ih); zKind(A.l, l); l.moveBefore(A.l);
  keys(l.opacity, [t0, t0 + f2s(2), t0 + f2s(7)], [0, 85, 0], 40);
  l.inPoint = t0; l.outPoint = t0 + f2s(8 + MIN_STAND + 1);
  return voxTag(l, "blitz", haupt);
}
// Windstoss: drei Bleistift-Wellen von links ueber das Foto + das Foto wackelt (Rotation der Fahrt-Null)
function aWind(c, A, t0, haupt) {
  var W0 = A.iw, H0 = A.ih, out = [];
  for (var i = 0; i < 3; i++) {
    var y = H0 * (0.20 + 0.09 * i), x0 = W0 * 0.04, x1 = W0 * (0.48 + 0.08 * i);
    var P = []; for (var j = 0; j <= 8; j++) { var x = x0 + (x1 - x0) * j / 8; P.push([x, y + Math.sin(j * 1.4 + i) * 18 / A.s]); }
    var l = pencil(c, "Strich Wind " + (i + 1), [line2(P)], LINIE, 8 / A.s, t0 + i * 0.08, f2s(7));
    anAbz(A, l); l.inPoint = t0 + i * 0.08; boilSkal(l, 1 / A.s); voxTag(l, "wind", haupt && i === 0); out.push(l);
  }
  if (A.n) keys(A.n.rotation, [t0 + 0.10, t0 + 0.22, t0 + 0.36, t0 + 0.52], [0, -3.5, 2, 0], 50);
  return out;
}

// Kamera-Blitz auf einem Sticker (folgt der Alpha-Kante): Exposure auf dem Objekt selbst, 2 Frames hoch, 6 Frames zurueck
function aBlitzFx(A, t0, haupt) {
  var e = addFx(A.l, "ADBE Exposure2", "Blitz"); if (!e) return null;
  var x = findP(e, ["Exposure"]); if (x) keys(x, [t0, t0 + f2s(2), t0 + f2s(8)], [0, 2.4, 0], 40);
  return voxTag(A.l, "blitz", haupt);
}
function S(A, s) { return aQ(A, s); }   // Szenenpunkt (x wie abz: 470 = Mitte, ABZ_DX kommt dazu) -> Bildpixel von A

// ---------- 1 Hook: Fleming als Sticker mit der Petrischale, Name getippt, Kreis um die Schale, Medaille ploppt auf "Nobelpreis" ----------
B.hook = function (c, k) {
  schichten(c, "hook");
  var A = objekt(c, "o-fleming.png", 470, 690, 620, -2, 0.0, "drop", { dy: 120, dur: 0.28 });
  focusHunt(c, 0.02, true);
  vTipp(c, A, "ALEXANDER FLEMING", px(A, 0.50, 0.97), bis(c, k.forscher + 0.10, 17 / 12), { cps: 12, size: 44, rot: -2 });
  ende(aKreis(c, A, "Schale", A.P("schale"), 150, 130, bis(c, Math.max(k.labor - 0.04, 0.24 + 17 / 12 + 0.06), f2s(9)), YEL, 9, true), k.nobel - 0.10);
  var M = kindObjekt(c, A, "f-medaille.png", [740, 560], 190, 8, bis(c, k.nobel - 0.06, f2s(9))); if (M) M.l.name = "Grafik Medaille";   // Vektorgrafik, kein Foto (FOTO zaehlt nur Fotos)
  if (M) glanz(M.l, Math.min(k.nobel + 0.30, c.duration - 0.9), 0.55, M.iw, M.ih);
  credits(c, ["o-fleming.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.nobel - 0.02, 1.05); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 2 London, September 1928: St Mary's Hospital, Nadel auf das Haus, Name des Krankenhauses getippt ----------
B.london = function (c, k) {
  schichten(c, "london");
  var A = abz(c, "p-hospital.jpg", 470, 690, 760, 2, 0.0, "slide", { von: "rechts" });
  aNadel(c, A, "St Marys", A.P("haus"), 0.12, LRED);
  vTipp(c, A, "ST MARY'S HOSPITAL", px(A, 0.52, 1.04), bis(c, 0.34, 18 / 12), { cps: 12, size: 50, rot: 2, haupt: true });
  credits(c, ["p-hospital.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, k.jahr - 0.02, 1.04);
  voxSauce(c, "archiv");
};
// ---------- 3 Fleming kommt aus dem Urlaub zurueck, auf dem Tisch stehen noch Glasschalen: Kreis um Fleming, Pfeil "zurueck", Callout auf die Schalen, Bakterienname getippt ----------
B.labor = function (c, k) {
  schichten(c, "labor", { ut: 52 });
  var A = abz(c, "p-labor.jpg", 470, 680, 640, -2, 0.0, "pop", { prot: 4 });
  ende(aKreis(c, A, "Fleming", A.P("fleming"), 110, 130, bis(c, Math.min(k.fleming - 0.04, 0.20), f2s(9)), MARK, 9, true), k.urlaub - 0.06);
  var tu = A.P("tuer"), fl = A.P("fleming");
  var pf = aPfeil(c, A, "zurueck", [tu[0] - 50, tu[1] + 150], [fl[0] - 40, fl[1] + 18], 0.30, bis(c, k.urlaub - 0.02, f2s(12)), f2s(12), YEL, 10);   // gelb: liegt auf dem Foto (dunkle Tuer), nicht auf dem weissen Grund
  ende(pf, k.tisch - 0.06);
  aCalloutF(c, A, "Schalen", A.P("schalen"), 150, 110, bis(c, k.tisch - 0.04, 1.6), 70, "#0E0D0C");
  vTipp(c, A, "STAPHYLOKOKKEN", px(A, 0.50, 1.02), bis(c, k.bakterien - 0.25, 14 / 12), { cps: 12, size: 50, rot: -2 });
  credits(c, ["p-labor.jpg"]);
  kamera(c, 103);
  voxSauce(c, "archiv");
};
// ---------- 4 Auf einer Schale waechst Schimmel, rundherum sind die Bakterien weg: Schale als Sticker, Kreis um den Schimmel, leuchtende Ringe, Pfeil auf die leere Zone ----------
B.schale = function (c, k) {
  schichten(c, "schale", { ut: 52 });
  var A = objekt(c, "o-schale.png", 470, 700, 760, 2, 0.0, "pop", { prot: -6 });
  var m = A.P("schimmel");
  ende(aKreis(c, A, "Schimmel", m, 78, 74, bis(c, k.pilz - 0.06, f2s(9)), YEL, 9), k.rund - 0.08);
  for (var i = 0; i < 2; i++) { var r = aRing(c, A, m, bis(c, k.rund - 0.04, 0.6) + i * 0.20, CREAM, 420, 0.55); leuchten(r, CREAM, 26); if (i === 0) voxTag(r, "ringe", true); }   // hell auf der dunklen Zone, eingebauter Glow
  var z = A.P("zone");
  aPfeil(c, A, "weg", [70, 500], [z[0] - 30, z[1] + 40], -0.30, bis(c, k.verschw - 0.10, f2s(14)), f2s(10), YEL, 10);
  credits(c, ["o-schale.png"]);
  var cam = kamera(c, 104); punchAt(cam, k.verschw - 0.02, 1.04);
  voxSauce(c, "archiv");
};
// ---------- 5 Fleming wird neugierig, nennt den Stoff Penicillin: Schimmel als Sticker, Fleming ploppt mit rotem "?", Kreis auf den Schimmel, 1929 als Serifenzahl ----------
B.neugierig = function (c, k) {
  schichten(c, "neugierig");
  var A = objekt(c, "o-pilz.png", 470, 790, 690, -2, 0.0, "slide", { von: "links" });
  var F = kindObjekt(c, A, "f-fleming.png", [300, 470], 250, -5, 0.08);
  vZahl(c, A, "?", S(A, [505, 440]), 160, bis(c, Math.min(k.neugierig - 0.02, 0.40), 0.1), { ohne: true, farbe: LRED, font: F_SERIF_B, cps: 25, rot: 8 });
  ende(aKreis(c, A, "Stoff", A.P("mitte"), 230, 200, bis(c, k.stoff - 0.04, f2s(9)), YEL, 9), k.penicillin - 0.14);
  vZahl(c, A, "1929", px(A, 0.70, 0.99), 120, bis(c, k.penicillin - 0.10, 0.4), { cps: 10, haupt: true });
  credits(c, ["o-pilz.png", "f-fleming.png"]);
  kamera(c, 103);
  voxSauce(c, "archiv");
};
// ---------- 6 Folge, um schlauer zu werden: Regale voller Kulturflaschen treiben (Parallax), Folgen-Knopf -> Gefolgt (mittig) ----------
B.folge = function (c, k) {
  schichten(c, "folge", { ut: 52 });
  var A = abz(c, "p-flaschen.jpg", 470, 640, 640, -3, null, null, { fahrt: 110 }); voxTag(A.l, "parallax", true);
  var kz = c.duration < 1.6; followBtn(c, 540, 1090, 0.0, Math.max(f2s(kz ? 13 : 17), Math.min(k.schlauer + 0.30, c.duration - f2s(kz ? 12 : 15))), 1.3, kz);   // kurze Szene (ultra schnelle Stimme): schnelle Federung
  credits(c, ["p-flaschen.jpg"]);
  kamera(c, 102);
  voxSauce(c, "grafik");
};
// ---------- 7 Kaum jemand interessiert sich, Fleming kann keine grossen Mengen herstellen: Fleming am Schreibtisch, Callout, Zeitungsausschnitt "Aufsatz 1929" + Textmarker, Kulturflaschen ploppen, rotes Kreuz ----------
B.kaum = function (c, k) {
  schichten(c, "kaum");
  var A = abz(c, "p-portrait.jpg", 470, 700, 500, 2, 0.0, "pop", { prot: 4 });
  aCalloutF(c, A, "Fleming", A.P("gesicht"), 120, 140, bis(c, k.kaum - 0.06, 0), 70, "#0E0D0C", true);
  var T = vTipp(c, A, "AUFSATZ 1929", px(A, 0.50, 0.95), bis(c, k.interessiert + 0.06, 12 / 12), { cps: 12, size: 54, rot: -3, zeitung: true });
  vMarker(c, T, Math.min(T.t.inPoint + f2s(3) + 12 / 12 + 0.12, k.mengen - 0.9), YEL);
  var K = kindBild(c, A, "p-kultur.jpg", [700, 640], 240, 6);
  if (K) { popIn(K.l, bis(c, k.mengen - 0.30, f2s(9)), 8); voxTag(K.l, "sticker"); aKreuz(c, K, "Mengen", [K.iw * 0.12, K.ih * 0.12, K.iw * 0.88, K.ih * 0.88], bis(c, k.herstellen - 0.02, f2s(9)), LRED); }
  credits(c, ["p-portrait.jpg", "p-kultur.jpg"]);
  kamera(c, 103);
  voxSauce(c, "archiv");
};
// ---------- 8 Zwoelf Jahre spaeter (1940) schaffen es zwei Forscher in Oxford: Gruppe als Sticker (Blitz), 1940 als Serifenzahl, Kreis Florey -> Kreis Chain ----------
B.oxford = function (c, k) {
  schichten(c, "oxford", { ut: 52 });
  var A = objekt(c, "o-oxford.png", 470, 720, 660, -2, 0.0, "pop", { prot: 0 });
  aBlitzFx(A, 0.10);
  vZahl(c, A, "1940", S(A, [655, 390]), 120, bis(c, k.zwoelf - 0.04, 0.4), { cps: 10, rot: 4 });
  var fl = A.P("florey"), ch = A.P("chain");
  ende(aKreis(c, A, "Florey", fl, 70, 82, bis(c, k.forscher - 0.40, f2s(9)), MARK, 9, true), k.oxford - 0.04);
  aKreis(c, A, "Chain", ch, 70, 82, bis(c, k.oxford - 0.02, f2s(9)), MARK, 9);
  credits(c, ["o-oxford.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.forscher - 0.02, 1.04); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 9 Im Zweiten Weltkrieg rettet Penicillin verwundete Soldaten: echtes Kriegsplakat, Penicillin-Flaeschchen ploppt (KI-Sticker), Bogen-Pfeil zum Verwundeten, Kreis ----------
B.krieg = function (c, k) {
  schichten(c, "krieg");
  var A = abz(c, "p-plakat.jpg", 470, 690, 540, -2, 0.0, "drop", { dy: 110, dur: 0.28 });
  var V = kindObjekt(c, A, "o-flaeschchen.png", [735, 870], 150, 7, bis(c, k.weltkrieg - 0.10, f2s(9)));
  var so = A.P("soldat");
  var pf = aPfeil(c, A, "rettet", S(A, [705, 745]), [so[0] + 40, so[1] + 10], 0.40, bis(c, k.rettet - 0.04, f2s(14)), f2s(14), LRED, 14, true);
  var kr = aKreis(c, A, "Soldat", so, 150, 110, bis(c, k.soldaten - 0.04, f2s(9)), YEL, 9);
  if (pf && kr) ende(pf, Math.max(pf.inPoint + 0.9, kr.inPoint - 0.04));
  credits(c, ["p-plakat.jpg", "o-flaeschchen.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.soldaten - 0.02, 1.04);
  voxSauce(c, "archiv");
};
// ---------- 10 1945 Nobelpreis fuer Fleming, zusammen mit den beiden aus Oxford: Fleming-Sticker, "Stockholm" getippt, Medaille ploppt mit Glanz, Florey und Chain ploppen, gruene Haken ----------
B.nobel = function (c, k) {
  schichten(c, "nobel", { ut: 52 });
  var F = objekt(c, "o-fleming.png", 470, 620, 520, 2, 0.0, "pop", { prot: -4 });
  vTipp(c, F, "STOCKHOLM", px(F, 0.50, 0.99), bis(c, 0.30, 9 / 12), { cps: 12, size: 50, rot: 2 });
  var M = kindObjekt(c, F, "f-medaille.png", [745, 560], 210, 8, bis(c, k.nobel - 0.06, f2s(9)), true); if (M) M.l.name = "Grafik Medaille";
  if (M) glanz(M.l, Math.min(k.nobel + 0.30, k.zusammen - 0.30), 0.55, M.iw, M.ih);
  var tz = bis(c, k.zusammen - 0.04, f2s(9));
  var Fl = kindObjekt(c, F, "f-florey.png", [270, 1110], 170, -6, tz), Ch = kindObjekt(c, F, "f-chain.png", [670, 1110], 170, 6, tz + 0.15);
  var th = bis(c, k.oxford - 0.04, f2s(6) + 0.2);
  if (Fl) aHaken(c, Fl, "Florey", Fl.P("gesicht"), 1.0, th, GRUEN); if (Ch) aHaken(c, Ch, "Chain", Ch.P("gesicht"), 1.0, th + 0.2, GRUEN);
  credits(c, ["o-fleming.png", "f-florey.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.nobel - 0.02, 1.04);
  voxSauce(c, "archiv");
};
// ---------- 11 Schluss: Logo gross im Bleistiftkreis (930, Abstand), Folgen-Knopf mittig, "In der Bio" getippt mit Schatten ----------
B.outro = function (c, k) {
  schichten(c, "outro", { ut: 52 });
  var L = abz(c, "logo.png", 470, 600, 380, 0, 0.08, "pop", { fahrt: 103 }); voxTag(L.l, "logo", true);
  aKreis(c, L, "Logo", L.P("mitte"), 930, 930, 0.30, HELL ? INK : CREAM, 7);
  followBtn(c, 540, 1050, k.allgemein - 0.06, k.allgemein + 0.80, 1.2);
  var bio = txt(c, "In der Bio", F_SERIF_BI, 84, HELL ? INK : CREAM, [540, 1235]); bio.name = "Text In der Bio"; if (!HELL) schatten(bio);
  tippAusdruck(bio, k.bio - 0.30, 12);
  credits(c, ["logo.png"]);
  camRig(c, 540, 900, { punchIn: false, s0: 100, s1: 102, punchOut: false });
  voxSauce(c, "grafik");
};
