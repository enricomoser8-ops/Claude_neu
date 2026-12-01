// ===================== Szenen: Short 02.12.2026 "Die Flutwelle aus Sirup" (sirup) =====================
// Stil wie hubble 29./30.11. (enno): Tint-Collage-Hintergrund Schwarz/Weiss im Wechsel (schichten), Vordergrund MITTIG (Szenen-x 470 + ABZ_DX 70 = 540),
// Bildquelle senkrecht links (credits), Untertitel von uns im Master (main_sirup.jsx).
// Vordergrund ueberwiegend Sticker, KEINE selbst gezeichneten Gegenstaende (enno 13.11./21.11.): echte Freisteller (o-rotkreuz LOC 1919,
// o-haus HABS Cambridge MA, p-becken Schwimmhalle HABS Annapolis als Abzug), Papier-Sticker aus ENR 1919 (o-plan, o-rechnung, o-name) und zwei KI-Sticker
// (ElevenLabs: o-tank-braun + entsaettigte Kopie o-tank, o-welle). Lecks = gezeichnete Tropfen-Geraete (aTropfen). Rechteck-Abzuege nur, wo das Foto selbst die Aussage ist:
// zerstoerte Strasse (Hook), Tankwrack (ENR 1919), Hochbahn (Folgen-Szene), Nietzeichnung (ENR 1919), Strasse klein im Loop (Rueckbezug).
// Sticker SCHWEBEN nach dem Auftritt weiter (schweben() in sirup_lib.jsx), Kind-Sticker mit eigener Frequenz (Parallaxe).
// Text nur mit neuer Info: 15.01.1919, 8,7 Mio. L, 56 km/h, Purity Distilling (Firmenname) - Schreibmaschine/Serifenzahl mit Tastenanschlag.
// Je Szene >= 2 verschiedene Vox-Geraete, genau 1 Hauptgeraet, nie dasselbe Hauptgeraet zweimal hintereinander, NUR EIN FOKUS zur Zeit (ende()).
// PC 28.11. eingearbeitet: Kreise erst nach dem Tippen, Pfeilziele aufs Objekt, Callout-Deckkraft 70, Outro-Knopf y 1050 / "In der Bio" y 1235.
// k = Zeiten der Schluesselwoerter ab Szenenanfang.
var B = {};
function bis(c, t, dauer) { return Math.max(0.04, Math.min(t, c.duration - (dauer || 0) - f2s(9))); }
function px(A, fx, fy) { return [fx * A.iw, fy * A.ih]; }
function ende(l, t) { if (l && t > l.inPoint + f2s(MIN_STAND + 10)) l.outPoint = t; else if (l && typeof global !== "undefined") (global.ENDE_KNAPP = global.ENDE_KNAPP || []).push(CURSCENE + ": " + l.name + " @" + l.inPoint.toFixed(2) + " s");
  return l; }
function S(A, s) { return aQ(A, s); }   // Szenenpunkt (x wie abz: 470 = Mitte, ABZ_DX kommt dazu) -> Bildpixel von A
function aBlitz(c, A, t0, haupt) {   // Kamera-Blitz auf dem Foto: weisse Flaeche in Bildgroesse, 2 Frames hoch, 5 Frames runter
  var l = solid(c, "Blitz " + A.file, "#FFFFFF", A.iw, A.ih); zKind(A.l, l); l.moveBefore(A.l);
  keys(l.opacity, [t0, t0 + f2s(2), t0 + f2s(7)], [0, 85, 0], 40);
  l.inPoint = t0; l.outPoint = t0 + f2s(8 + MIN_STAND + 1);
  return voxTag(l, "blitz", haupt);
}
var SIRUP = "#7A3B12";
function aTropfen(c, A, name, p, len, t0, haupt) {   // Leck: Bleistift-Rinnsal (Bildpixel von A) laeuft von der Naht nach unten, Tropfen am Ende
  var k = 1 / A.s, P = [], n = 6;
  for (var j = 0; j <= n; j++) P.push([p[0] + Math.sin(j * 1.7 + p[0]) * 4 * k, p[1] + len * k * j / n]);
  var e = P[n], r = 9 * k;
  var dr = line2([[e[0], e[1] - r * 0.2], [e[0] + r, e[1] + r], [e[0], e[1] + r * 2], [e[0] - r, e[1] + r]], true);
  var l = pencil(c, "Tropfen " + name, [line2(P), dr], SIRUP, 8 * k, t0, f2s(7));
  anAbz(A, l); l.inPoint = t0; boilSkal(l, k);
  return voxTag(l, "tropfen", haupt);
}
function aWind(c, A, t0, haupt) {   // Tempo-Linien: drei Bleistift-Wellen vor dem Objekt her, das Objekt ruckt kurz
  var W0 = A.iw, H0 = A.ih, out = [];
  for (var i = 0; i < 3; i++) {
    var y = H0 * (0.30 + 0.16 * i), x0 = W0 * (0.30 - 0.06 * i), x1 = W0 * (0.80 + 0.04 * i);
    var P = []; for (var j = 0; j <= 8; j++) { var x = x0 + (x1 - x0) * j / 8; P.push([x, y + Math.sin(j * 1.4 + i) * 16 / A.s]); }
    var l = pencil(c, "Strich Tempo " + (i + 1), [line2(P)], LINIE, 8 / A.s, t0 + i * 0.08, f2s(7));
    anAbz(A, l); l.inPoint = t0 + i * 0.08; boilSkal(l, 1 / A.s); voxTag(l, "wind", haupt && i === 0); out.push(l);
  }
  if (A.n) keys(A.n.rotation, [t0 + 0.10, t0 + 0.22, t0 + 0.36, t0 + 0.52], [0, -2.5, 1.5, 0], 50);
  return out;
}

// ---------- 1 Hook: die zerstoerte Strasse faellt ins Bild, Kreis um das Truemmerfeld, dann ploppt die Sirupwelle als Sticker drauf ----------
B.hook = function (c, k) {
  schichten(c, "hook");
  var A = abz(c, "p-strasse.jpg", 470, 660, 720, -3, 0.0, "drop", { dy: 130, dur: 0.28 });
  ende(aKreis(c, A, "Truemmer", A.P("sirup"), 230, 120, bis(c, k.stadt - 0.04, f2s(9)), YEL, 9, true), k.sirup - 0.10);
  var W = kindObjekt(c, A, "o-welle.png", [700, 470], 330, 4, bis(c, k.sirup - 0.06, f2s(9))); if (W) W.l.name = "Freisteller Welle Hook";
  focusHunt(c, Math.min(k.flut - 0.10, c.duration - 0.72), true);
  credits(c, ["p-strasse.jpg", "o-welle.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.sirup - 0.02, 1.04); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 2 Boston: der Tank rutscht von unten rein, Datum getippt, beim "platzt" knallt das echte Wrackfoto (ENR 1919) mit Blitz dazu ----------
B.tank = function (c, k) {
  schichten(c, "tank");
  var A = objekt(c, "o-tank.png", 470, 640, 680, 2, 0.0, "slide", { von: "unten" }); A.l.name = "Freisteller Tank";
  vTipp(c, A, "15.01.1919", px(A, 0.50, 1.04), bis(c, k.boston - 0.04, 10 / 12), { cps: 12, size: 50, rot: -2 });   // neue Info: Tag des Unglücks
  var Wr = kindBild(c, A, "p-wrack.jpg", [690, 420], 330, 7);
  if (Wr) { popIn(Wr.l, bis(c, k.platzt - 0.04, f2s(9)), 10); voxTag(Wr.l, "sticker", true); aBlitz(c, Wr, bis(c, k.platzt + 0.02, f2s(9))); }
  credits(c, ["o-tank.png", "p-wrack.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, k.zucker - 0.02, 1.04);
  voxSauce(c, "archiv");
};
// ---------- 3 Mehr als drei olympische Becken: ein Becken ploppt, zwei stapeln sich dazu, Menge als Serifenzahl ----------
B.menge = function (c, k) {
  schichten(c, "menge", { ut: 52 });
  var A = objekt(c, "p-becken.jpg", 470, 560, 600, -3, 0.0, "pop", { prot: 5 }); A.l.name = "Abzug Becken 1";   // echtes Foto: Schwimmhalle Naval Academy (HABS), Bahnen sichtbar
  vZahl(c, A, "8,7 Mio. L", S(A, [470, 1000]), 100, 0.12, { cps: 14, rot: -3, haupt: true });   // neue Info: 8,7 Millionen Liter (2,3 Mio. Gallonen)
  var B2 = kindObjekt(c, A, "p-becken.jpg", [330, 770], 400, 6, bis(c, k.drei - 0.04, f2s(9))); if (B2) B2.l.name = "Abzug Becken 2";
  var B3 = kindObjekt(c, A, "p-becken.jpg", [630, 380], 380, -7, bis(c, k.olymp - 0.04, f2s(9))); if (B3) B3.l.name = "Abzug Becken 3";
  credits(c, ["p-becken.jpg"]);
  kamera(c, 102);
  voxSauce(c, "grafik");
};
// ---------- 4 So hoch wie ein Haus, schneller als ein Mensch: Welle rutscht von links rein, Haus ploppt daneben, Bemassung, 56 km/h, Tempo-Striche ----------
B.welle = function (c, k) {
  schichten(c, "welle");
  var A = objekt(c, "o-welle.png", 275, 660, 510, 0, 0.0, "slide", { von: "links", schweben: 0.7 }); A.l.name = "Freisteller Welle";
  var Hs = kindObjekt(c, A, "o-haus.png", [710, 580], 280, 0, bis(c, k.haus - 0.06, f2s(9)));   // Haus neben der Welle, etwas hoeher als sie, Unterkanten gleich
  if (Hs) ende(aMass(c, Hs, "Haushoehe", [Hs.iw + 30, Hs.P("dach")[1]], [Hs.iw + 30, Hs.P("boden")[1]], bis(c, k.hoch, f2s(8)), CREAM, true), k.schneller - 0.12);
  vZahl(c, A, "56 km/h", S(A, [430, 1000]), 96, bis(c, k.schneller - 0.02, 0.8), { cps: 12, rot: 3 });   // neue Info: Tempo der Welle (35 mph)
  aWind(c, A, bis(c, k.rennen - 0.06, 0.6), false);
  credits(c, ["o-welle.png", "o-haus.png"]);
  kamera(c, 103);
  voxSauce(c, "grafik");
};
// ---------- 5 Einundzwanzig Menschen sterben: ruhig. Rotkreuz-Wagen (LOC 1919, freigestellt) sinkt ins Bild, Callout auf das rote Kreuz ----------
B.opfer = function (c, k) {
  schichten(c, "opfer", { ut: 52 });
  var A = objekt(c, "o-rotkreuz.png", 470, 660, 760, 0, 0.0, "drop", { dy: 60, dur: 0.40, schweben: 0.4 });
  aCalloutF(c, A, "Kreuz", A.P("kreuz"), 150, 130, bis(c, k.menschen - 0.06, f2s(9)), 70, "#111111", true);
  credits(c, ["o-rotkreuz.png"]);
  var cam = kamera(c, 104); punchAt(cam, Math.min(k.sterben - 0.02, c.duration - 0.5), 1.02); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 6 Folge, um schlauer zu werden: Hochbahn mit den Tankblechen (City of Boston Archives) treibt (Parallaxe), Folgen-Knopf mittig ----------
B.folge = function (c, k) {
  schichten(c, "folge", { ut: 52 });
  var A = abz(c, "p-hochbahn.jpg", 470, 640, 640, -3, null, null, { fahrt: 110 }); voxTag(A.l, "parallax", true);
  var kz = c.duration < 1.6; followBtn(c, 540, 1090, 0.0, Math.max(f2s(kz ? 13 : 17), Math.min(k.schlauer + 0.30, c.duration - f2s(kz ? 12 : 15))), 1.3, kz);
  credits(c, ["p-hochbahn.jpg"]);
  kamera(c, 102);
  voxSauce(c, "grafik");
};
// ---------- 7 Warum platzt so ein Tank? Schlecht gebaut: Tank ploppt, die echte Nietzeichnung (ENR 1919) ploppt daneben, rotes Kreuz drueber ----------
B.warum = function (c, k) {
  schichten(c, "warum");
  var A = objekt(c, "o-tank.png", 470, 600, 640, -4, 0.0, "pop", { prot: 6 }); A.l.name = "Freisteller Tank Warum";
  var N = kindBild(c, A, "p-nieten.jpg", [640, 860], 340, 6);
  if (N) { popIn(N.l, bis(c, k.anfang - 0.06, f2s(9)), -8); voxTag(N.l, "sticker");
    aKreuz(c, N, "Nieten", [N.iw * 0.10, N.ih * 0.12, N.iw * 0.90, N.ih * 0.88], bis(c, k.schlecht - 0.02, f2s(9)), LRED, true); }
  var rg = aRing(c, A, A.P("mitte"), bis(c, k.tank - 0.04, 0.6), MARK, 260, 0.55); voxTag(rg, "ringe");
  credits(c, ["o-tank.png", "p-nieten.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, k.warum - 0.02, 1.04);
  voxSauce(c, "grafik");
};
// ---------- 8 Der Sirup lief schon vorher aus den Ritzen: Tank rutscht von rechts rein, Sirup rinnt aus drei Naehten (Tropfen), Pfeil auf das groesste Leck, dann Kreis um ein zweites ----------
B.leck = function (c, k) {
  schichten(c, "leck");
  var A = objekt(c, "o-tank.png", 470, 640, 700, 3, 0.0, "slide", { von: "rechts" }); A.l.name = "Freisteller Tank Leck";
  var tl = bis(c, k.lief - 0.10, f2s(9));
  aTropfen(c, A, "Leck 3", A.P("leck3"), 70, tl); aTropfen(c, A, "Leck 1", A.P("leck1"), 55, tl + 0.08); aTropfen(c, A, "Leck 2", A.P("leck2"), 60, tl + 0.16);
  var p3 = A.P("leck3");
  ende(aPfeil(c, A, "Leck", [p3[0] + 60, p3[1] - 330], [p3[0] + 6, p3[1] - 50], 0.30, bis(c, k.lief - 0.04, f2s(12)), f2s(12), YEL, 10, true), k.ritzen - 0.12);
  aKreis(c, A, "Ritze", A.P("leck1"), 120, 150, bis(c, k.ritzen - 0.04, f2s(9)), LRED, 10);
  credits(c, ["o-tank.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.vorher - 0.02, 1.03); voxTag(cam, "punch");
  voxSauce(c, "grafik");
};
// ---------- 9 Die Firma malt ihn braun an: Tank mit rinnenden Lecks, Firmenname getippt, Wisch deckt den braun gestrichenen Tank auf (Tropfen weg, wo der Wisch drueber ist) ----------
B.firma = function (c, k) {
  schichten(c, "firma", { ut: 52 });
  var A = objekt(c, "o-tank.png", 470, 600, 680, -2, 0.0, "pop", { prot: -5 }); A.l.name = "Freisteller Tank Firma";
  var T = vTipp(c, A, "Purity Distilling", px(A, 0.50, -0.02), bis(c, k.firma - 0.04, 17 / 12), { cps: 12, size: 46, rot: 2 });   // neue Info: Name der Firma
  var tw = bis(c, k.braun - 0.04, 0.5), dw = 0.50, lk = ["leck1", "leck2", "leck3"], ln = [55, 60, 70];
  for (var i = 0; i < 3; i++) { var q = A.P(lk[i]); var tr = aTropfen(c, A, "Firma " + (i + 1), q, ln[i], bis(c, k.sie - 0.10 + i * 0.06, f2s(9)));
    if (tr) tr.outPoint = Math.max(tr.inPoint + f2s(MIN_STAND + 10), tw + dw * q[0] / A.iw); }   // verschwindet, wenn die Wisch-Kante drueber ist
  aWisch(c, A, "o-tank-braun.png", tw, dw, true);
  credits(c, ["o-tank.png", "o-tank-braun.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.lecks - 0.02, 1.04);
  voxSauce(c, "grafik");
};
// ---------- 10 Neue Regeln: echter Lageplan aus dem Gutachten (ENR 1919) faellt ins Bild und glaenzt, die echte Rechnung ploppt mit Kreis, Verfasserzeile mit gruenem Haken ----------
B.regeln = function (c, k) {
  schichten(c, "regeln");
  var A = objekt(c, "o-plan.png", 470, 570, 560, 3, 0.0, "drop", { dy: 140, dur: 0.30 }); A.l.name = "Freisteller Lageplan";
  glanz(A.l, Math.min(k.regeln - 0.10, c.duration - 1.2), 0.7, A.iw, A.ih);
  var Rc = kindObjekt(c, A, "o-rechnung.png", [470, 880], 560, -2, bis(c, k.bauplan - 0.04, f2s(9)));
  if (Rc) ende(aKreis(c, Rc, "Berechnung", Rc.P("rechnung"), 330, 70, bis(c, k.bauplan + 0.24, f2s(9)), YEL, 10), k.unterschrift - 0.10);
  var Nm = kindObjekt(c, A, "o-name.png", [600, 370], 380, 3, bis(c, k.unterschrift - 0.12, f2s(9)));
  if (Nm) aHaken(c, Nm, "Unterschrift", [Nm.iw * 0.90, Nm.ih * 0.40], 1.3, bis(c, k.unterschrift + 0.06, f2s(6) + 0.1), GRUEN, true);
  credits(c, ["o-plan.png", "o-rechnung.png", "o-name.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.abgegeben - 0.02, 1.04); voxTag(cam, "punch");
  voxSauce(c, "grafik");
};
// ---------- 11 Loop: "Alles wegen eines Tanks, den man lieber anmalte": die Strasse vom Anfang ploppt klein, der braun gestrichene Tank rutscht rein, Kreis ----------
B.loop = function (c, k) {
  schichten(c, "loop", { ut: 52 });
  var A = objekt(c, "o-tank-braun.png", 470, 700, 680, -3, 0.0, "slide", { von: "rechts" }); A.l.name = "Freisteller Tank Loop";
  var St = kindBild(c, A, "p-strasse.jpg", [330, 470], 330, -7);   // Rueckbezug zum Hook: die zerstoerte Strasse
  if (St) { popIn(St.l, 0.10, -10); voxTag(St.l, "sticker"); }
  ende(aKreis(c, A, "Tank", A.P("mitte"), 520, 380, bis(c, k.tanks - 0.04, f2s(9)), YEL, 10, true), k.anmalte - 0.12);
  credits(c, ["o-tank-braun.png", "p-strasse.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, k.reparierte - 0.02, 1.05); voxTag(cam, "punch");
  voxSauce(c, "grafik");
};
// ---------- 12 Schluss: Logo gross im Bleistiftkreis, Folgen-Knopf mittig, "In der Bio" getippt mit Schatten ----------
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
