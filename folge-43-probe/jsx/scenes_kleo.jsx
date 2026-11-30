// ===================== Szenen: Folge 43 Kleopatra, PROBE Einstieg + Begruessung (16:9, Vox-Papier) =====================
// Vox-Plan: video-ae/vox-plan-probe.md. k = Zeiten der Schluesselwoerter ab Szenenanfang (gen/gen_kleo.py).
// Regeln: >= 2 Geraetearten je Szene an echten Bildpunkten, genau 1 Hauptgeraet (nie zweimal hintereinander gleich), ein Fokus zur Zeit,
// alles >= 8 Frames vor dem Schnitt fertig, Text nur neue Info (vTipp/vZahl mit Tastenanschlag), Sticker schweben,
// Farben nach Bedeutung (Aegypten Lapis/Tuerkis, Rom Purpur, Gold, Legende Grau), keine Untertitel.
// Bildpunkte (A.P) kommen aus data/bilder.json (gen/bilder_kleo.py), alle in Bildpixeln.
var B = {};
function bis(c, t, dauer) { return Math.max(0.04, Math.min(t, c.duration - (dauer || 0) - f2s(9))); }
function S(A, s) { return aQ(A, s); }
// Kamera-Blitz auf dem Bild: weisse Flaeche in Bildgroesse, 2 Frames hoch, 5 Frames runter
function aBlitz(c, A, t0, haupt) {
  var l = solid(c, "Blitz " + A.file, "#FFFFFF", A.iw, A.ih); zKind(A.l, l); l.moveBefore(A.l);
  keys(l.opacity, [t0, t0 + f2s(2), t0 + f2s(7)], [0, 85, 0], 40);
  l.inPoint = t0; l.outPoint = t0 + f2s(8 + MIN_STAND + 1);
  return voxTag(l, "blitz", haupt);
}
// Nacht: Belichtung des Bildes sinkt (Exposure-Plugin), das Bild bleibt danach dunkel
function aNacht(A, t0, dur, stops, haupt) {
  var e = addFx(A.l, "ADBE Exposure2", "Nacht"); if (!e) return null;
  var p = findP(e, ["Exposure"]); if (p) keys(p, [t0, t0 + dur], [0, stops], [[30, 30], [70, 70]]);
  return voxTag(A.l, "nacht", haupt);
}
// Silhouette -> Bild: Belichtung -4 bis t0, dann in 3 Frames auf 0 (zusammen mit aBlitz)
function aSilhouette(A, t0) {
  var e = addFx(A.l, "ADBE Exposure2", "Silhouette"); if (!e) return null;
  var p = findP(e, ["Exposure"]); if (p) keys(p, [t0 - f2s(1), t0 + f2s(3)], [-4, 0], 50);
  return e;
}
// Bleistift-Fragezeichen an Bildpunkt p von A, Hoehe h in Bildschirm-px
function aFrage(c, A, p, h, t0, color, haupt) {
  var k = h / 220 / A.s, x = p[0], y = p[1];
  var bog = { v: [[x - 62 * k, y - 60 * k], [x + 4 * k, y - 112 * k], [x + 64 * k, y - 48 * k], [x + 2 * k, y + 22 * k], [x + 2 * k, y + 58 * k]],
              i: [[0, 0], [-40 * k, 0], [0, -40 * k], [26 * k, -14 * k], [0, -14 * k]], o: [[0, -36 * k], [40 * k, 0], [0, 38 * k], [-6 * k, 8 * k], [0, 0]], c: false };
  var l = pencil(c, "Strich Fragezeichen", [bog, ellP(x + 2 * k, y + 102 * k, 9 * k, 9 * k)], color || LINIE, 13 / A.s, t0, f2s(12));
  anAbz(A, l); l.inPoint = t0; boilSkal(l, 1 / A.s);
  return voxTag(l, "frage", haupt);
}
// Bleistift-Herz an Bildpunkt p (Groesse h Bildschirm-px)
function aHerz(c, A, p, h, t0, color, haupt) {
  var k = h / 100 / A.s, x = p[0], y = p[1];
  var P = { v: [[x, y + 42 * k], [x - 50 * k, y - 8 * k], [x, y - 22 * k], [x + 50 * k, y - 8 * k], [x, y + 42 * k]],
            i: [[0, 0], [0, 30 * k], [-14 * k, -26 * k], [0, -40 * k], [26 * k, -22 * k]], o: [[-26 * k, -22 * k], [0, -40 * k], [14 * k, -26 * k], [0, 30 * k], [0, 0]], c: false };
  var l = pencil(c, "Strich Herz", [P], color || LRED, 11 / A.s, t0, f2s(10));
  anAbz(A, l); l.inPoint = t0; boilSkal(l, 1 / A.s);
  return voxTag(l, "herz", haupt);
}
// Wackeln (das Buendel bewegt sich): Drehung pendelt
function aWackeln(A, t0, haupt) {
  var r0 = A.l.rotation.value;
  keys(A.l.rotation, [t0, t0 + 0.10, t0 + 0.22, t0 + 0.34, t0 + 0.48], [r0, r0 - 4, r0 + 3, r0 - 1.5, r0], 50);
  return voxTag(A.l, "wackeln", haupt);
}
// Kamerafahrt auf Bildpunkte von A: eigene Kamera-Null (wie camRig, aber ohne Grund-Keys), Skalierung S0 -> S1 von t0 bis t1,
// P0 (bzw. die Bildmitte) steht am Anfang, P1 am Ende genau in der Bildmitte. Kamera-Fahrt laeuft bewusst bis zum Schnitt (NOANIM).
function kameraFahrt(c, A, P0, P1, t0, t1, S0, S1) {
  var n = c.layers.addNull(c.duration); n.name = "Kamera";
  n.anchorPoint.setValue([CX, FCY]); n.position.setValue([CX, FCY]);
  for (var i = c.numLayers; i >= 1; i--) {
    var l = c.layer(i);
    if (l === n || l.parent !== null || l.adjustmentLayer || l.name.indexOf("FIX ") === 0 || l.name.indexOf("Grund") === 0 || l.name.indexOf("Papier") === 0 || l.name === "Lichtleck" || l.name === "Halftone" || l.name === "Vignette") continue;
    l.parent = n;
  }
  var q0 = P0 ? A.S(P0) : [CX, FCY], q1 = A.S(P1);
  function pos(q, s) { return [CX - (q[0] - CX) * s / 100, FCY - (q[1] - FCY) * s / 100]; }
  NOANIM = true;
  keys(n.scale, [t0, t1], [[S0, S0], [S1, S1]], [[30, 30], [85, 85]]);
  keys(n.position, [t0, t1], [pos(q0, S0), pos(q1, S1)], [[30, 30], [85, 85]]);
  NOANIM = false;
  return voxTag(n, "zoom");
}
// Druck-Breite so, dass das Bild hoechstens maxH hoch wird (Rand/Logo frei, kein Hochskalieren ueber die echte Breite)
function wFit(file, maxW, maxH) { var b = D.bilder[file]; if (!b) return maxW; return Math.min(maxW, maxH * b.size[0] / b.size[1], b.size[0] * 1.05); }
// Bleistift-Schlange (Kobra) als Zeichnung: S-Kurve + Kopf + Zunge
function aSchlange(c, A, p, L, t0, color, haupt) {
  var k = L / 300 / A.s, x = p[0], y = p[1], P = [];
  for (var j = 0; j <= 10; j++) P.push([x - 150 * k + j * 30 * k, y + Math.sin(j * 0.9) * 34 * k]);
  var e = P[P.length - 1];
  var l = pencil(c, "Strich Schlange", [line2(P), ellP(e[0] + 16 * k, e[1] - 6 * k, 18 * k, 12 * k), line2([[e[0] + 34 * k, e[1] - 6 * k], [e[0] + 52 * k, e[1] - 12 * k]]), line2([[e[0] + 34 * k, e[1] - 6 * k], [e[0] + 52 * k, e[1] + 1 * k]])], color || LINIE, 11 / A.s, t0, f2s(9));
  anAbz(A, l); l.inPoint = t0; boilSkal(l, 1 / A.s);
  return voxTag(l, "schlange", haupt);
}
// Strich durch einen getippten Streifen T (an A bei Bildpunkt p): laeuft ganz durch, fuer die STRICH-Pruefung markiert
function aDurch(c, A, T, p, t0, color, haupt) {
  var hw = (T.w / 2 + 24) / A.s;
  var l = aStrich(c, A, "durch " + T.t.name, [[p[0] - hw, p[1] + 3 / A.s], [p[0], p[1] - 2 / A.s], [p[0] + hw, p[1] - 3 / A.s]], t0, color || MYTHOS, 10, f2s(8), haupt);
  l.comment = "ZIEL:" + T.t.name + "|strich;" + String(l.comment || "");
  l.moveToBeginning();   // Pruefer 30.11.: Strich lag HINTER dem Streifen (nur Stummel sichtbar)
  return l;
}
// eigene Mittelmeer-Karte bildfuellend (Abzug ohne Schatten, keine eigene Fahrt: die Kamera faehrt)
function karte(c) {
  var A = abz(c, "k-karte-mittelmeer.png", 960, 540, 1920, 0, 0.0, null, { fahrt: false }); A.l.name = "Karte Mittelmeer";
  var ds = fxGet(A.l, "Abzug Schatten"); if (ds) setP(ds, ["Opacity"], 0);
  return A;
}
// Flaeche als eigenes Bild (z. B. das Roemische Reich, nur Land) ueber der Karte, mit CC Burn Film eingebrannt
function aBildFlaeche(c, A, file, t0, dur, haupt) {
  var Bf = kindBild(c, A, file, A.S([A.iw / 2, A.ih / 2]), A.iw * A.s, A.rot); if (!Bf) return null;
  var ds = fxGet(Bf.l, "Abzug Schatten"); if (ds) setP(ds, ["Opacity"], 0);
  Bf.l.blendingMode = BlendingMode.MULTIPLY; Bf.l.name = "Karte " + file;
  var e = addFx(Bf.l, "CC Burn Film", "Brand-Reveal");
  if (e) { setP(e, ["Random Seed"], 120); var b = findP(e, ["Burn"]); if (b) keys(b, [t0, t0 + (dur || 0.6)], [100, 0], [[30, 30], [70, 70]]); }
  Bf.l.inPoint = t0;
  return voxTag(Bf.l, "flaeche", haupt);
}

// ---------- 1 ort: Karte, Fahrt ins Nildelta, Nadel Alexandria, Ring auf "Stadt", Kontrast-Callout Aegypten ----------
B.ort = function (c, k) {
  schichten(c, "ort");
  var A = karte(c), al = A.P("alexandria");
  aNadel(c, A, "Alexandria", al, 0.30, LAPIS);
  vTipp(c, A, "Alexandria", A.P("alex_tipp"), bis(c, 0.62, 10 / 12), { size: 40, rot: -2 });
  aRing(c, A, al, bis(c, k.stadt - 0.05, 0.6), LAPIS, 260, 0.55);
  aCallout(c, A, "Aegypten", A.P("aegypten_mitte"), 560, 430, bis(c, k.aeg - 0.04, 0.4), null, 50, true);
  credits(c, ["k-karte-mittelmeer.png"]);
  kameraFahrt(c, A, null, A.P("zoomziel"), 0.0, 3.0, 100, 170);
  voxSauce(c, "grafik");
};
// ---------- 2 jahr: Zeitstrahl rutscht rein, Serifenzahl 48 v. Chr., Bleistiftpfeil von heute zurueck ----------
B.jahr = function (c, k) {
  schichten(c, "jahr");
  var A = objekt(c, "f-zeitstrahl.png", 960, 560, 1640, -1.5, 0.0, "slide", { von: "rechts", schweben: 0.4 });
  vZahl(c, A, "48 v. Chr.", A.P("oben48"), 84, bis(c, k.acht, 10 / 10), { cps: 10, rot: -3, haupt: true });
  aPfeil(c, A, "zurueck", A.P("pfeil_a"), A.P("pfeil_b"), 0.22, bis(c, k.christus - 0.3, 0.5), 0.45, LAPIS, 9);
  credits(c, ["f-zeitstrahl.png"]);
  kamera(c, 102);
  voxSauce(c, "grafik");
};
// ---------- 3 boot: Nilmosaik, wird Nacht (Belichtung sinkt), Kreis ums Boot, Pfeil zum Palast ----------
B.boot = function (c, k) {
  schichten(c, "boot");
  var A = abz(c, "p-nilmosaik.jpg", 960, 530, wFit("p-nilmosaik.jpg", 1400, 840), -1.5, 0.0, null, { fahrt: 106 });   // steht ab dem Schnitt (kein leeres Pop-Bild)
  aNacht(A, bis(c, k.dunkel - 0.1, 0.8), 0.7, -1.3, true);
  var b = A.P("boot"), r = A.P("boot_r");
  aKreis(c, A, "Boot", b, r[0], r[1], bis(c, k.boot - 0.04, f2s(9)), CREAM, 9);
  aPfeil(c, A, "Palast", A.P("boot_pfeil"), A.P("palast"), -0.25, bis(c, k.palast - 0.2, 0.6), 0.4, CREAM, 9);
  credits(c, ["p-nilmosaik.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, k.boot - 0.02, 1.04); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 4 apollo: leerer Rahmen faellt (kein Bild erhalten), Name getippt, zweiter Rahmen mit Bleistift-? ----------
B.apollo = function (c, k) {
  schichten(c, "apollo");
  var A = objekt(c, "f-rahmen.png", 640, 520, 470, -2, 0.05, "drop", { dy: 140, dur: 0.3 });
  kindObjekt(c, A, "f-silhouette.png", [640, 500], 310, 0, bis(c, k.mann - 0.06, 1.0));   // grauer Umriss: ein Mann, von dem es kein Bild gibt
  vTipp(c, A, "Apollodoros", A.P("unten"), bis(c, k.apollo, 11 / 12), { size: 44, rot: -2, haupt: true });
  var R = kindObjekt(c, A, "f-rahmen.png", [1300, 520], 420, 3, bis(c, k.gestalt - 0.1, 0.9));
  if (R) aFrage(c, R, R.P("mitte"), 200, bis(c, k.versteckt - 0.2, 0.6), GRAPHIT);
  credits(c, ["f-rahmen.png"]);
  kamera(c, 103);
  voxSauce(c, "grafik");
};
// ---------- 5 buendel: echtes Buendel ploppt, zwei Bleistift-Schnuere wickeln sich herum, Ring auf "Buendel" ----------
B.buendel = function (c, k) {
  schichten(c, "buendel");
  var A = objekt(c, "o-buendel.png", 960, 540, 470, -4, 0.05, "pop", { prot: -6 });
  var s1 = A.P("schnur1"), s2 = A.P("schnur2"), hw = A.iw * 0.40, hw2 = A.iw * 0.26;
  aStrich(c, A, "Schnur 1", [[s1[0] - hw, s1[1] + 10], [s1[0], s1[1] - 6], [s1[0] + hw, s1[1] + 8]], bis(c, k.schnuert, 0.5), CREAM, 9, f2s(7), true);
  aStrich(c, A, "Schnur 2", [[s2[0] - hw2, s2[1] - 8], [s2[0], s2[1] + 6], [s2[0] + hw2, s2[1] - 10]], bis(c, k.schnuert + 0.32, 0.5), CREAM, 9, f2s(7));
  aRing(c, A, A.P("mitte"), bis(c, k.buendel - 0.04, 0.6), CREAM, 520, 0.5);
  credits(c, ["o-buendel.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.buendel - 0.02, 1.04); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 6 weg: Plan des antiken Alexandria, gestrichelter Weg Hafen -> Palast, Wachen-Punkte, Fokus wandert ----------
B.weg = function (c, k) {
  schichten(c, "weg");
  var A = abz(c, "p-alexandria-plan.jpg", 960, 530, wFit("p-alexandria-plan.jpg", 1560, 860), 1.5, 0.0, "slide", { von: "unten", fahrt: 105 });
  aBahn(c, A, "Weg zum Palast", A.P("hafen"), A.P("palast"), 0.18, bis(c, k.schulter - 0.2, 1.2), bis(c, k.tor + 0.3, 0.3), LAPIS, 13, true);   // RC-Pruefung 30.11.: INK war im Stich unsichtbar
  aPunkte(c, A, "Wache", null, [A.P("wache1"), A.P("wache2")], [bis(c, k.wachen - 0.1, 0.6), bis(c, k.wachen + 0.08, 0.5)], 21, [GRAPHIT, GRAPHIT], null);
  var fr = A.P("fokus_r");
  aFokus(c, A, [A.P("hafen"), A.P("palast")], [bis(c, Math.max(0.5, k.tor - 1.1), 1.4), bis(c, k.tor, 0.8)], fr[0], fr[1], bis(c, k.tor + 0.75, 0.3));
  credits(c, ["p-alexandria-plan.jpg"]);
  kamera(c, 102);
  voxSauce(c, "archiv");
};
// ---------- 7 caesar: Bueste als Silhouette, Blitz-Reveal auf "Gaius", kleine Karte: Purpur-Pfeil Rom -> Alexandria ----------
B.caesar = function (c, k) {
  schichten(c, "caesar");
  var A = objekt(c, "o-caesar.png", 760, 540, 440, 2, 0.05, "drop", { dy: 120, dur: 0.3 });
  aSilhouette(A, bis(c, k.gaius - 0.04, 0.6));
  aBlitz(c, A, bis(c, k.gaius - 0.04, 0.6), true);
  var M = kindObjekt(c, A, "f-karte-klein.png", [1390, 380], 600, 4, bis(c, k.maechtig - 0.1, 1.2));
  if (M) aPfeil(c, M, "Rom Alexandria", M.P("rom"), M.P("alexandria"), -0.25, bis(c, k.roms - 0.35, 0.75), 0.4, PURPUR, 10);
  credits(c, ["o-caesar.png", "f-karte-klein.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.gaius - 0.02, 1.05); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 8 frage: Buendel (Rueckbezug), grosses Bleistift-?, Buendel wackelt in der Pause ----------
B.frage = function (c, k) {
  schichten(c, "frage");
  var A = objekt(c, "o-buendel.png", 800, 550, 470, 3, 0.05, "drop", { dy: 110, dur: 0.28 });
  aFrage(c, A, A.P("frage"), 300, bis(c, k.buendel - 0.1, 0.8), GRAPHIT, true);
  aWackeln(A, bis(c, k.steckt + 0.75, 0.6));
  focusHunt(c, Math.min(k.steckt + 1.5, c.duration - 0.72), true);
  credits(c, ["o-buendel.png"]);
  kamera(c, 102);
  voxSauce(c, "archiv");
};
// ---------- 9 frau: Buendel brennt weg, Muenze Kleopatras ploppt mit Glanz, Serifenzahl 21, tuerkiser Ring auf "Koenigin" ----------
B.frau = function (c, k) {
  schichten(c, "frau");
  var A = objekt(c, "o-buendel.png", 800, 550, 470, 3, 0.0, null, {});
  brennWeg(A.l, bis(c, k.frau - 0.1, 0.6), 0.5, true);
  var M = kindObjekt(c, A, "o-muenze.png", [900, 540], 470, -4, bis(c, k.frau + 0.35, 0.6));
  if (M) {
    glanz(M.l, bis(c, k.frau + 0.9, 1.0), 0.7, M.iw, M.ih);
    vZahl(c, M, "21", M.P("zahl"), 120, bis(c, k.einund, 0.4), { cps: 10, rot: 4 });
    aRing(c, M, M.P("mitte"), bis(c, k.koenigin - 0.04, 0.6), TUERKIS, 620, 0.55);
  }
  credits(c, ["o-buendel.png", "o-muenze.png"]);
  kamera(c, 103);
  voxSauce(c, "archiv");
};
// ---------- 10 name: leerer Rahmen, Bueste Berlin ploppt hinein, Name getippt, Glanz, Punch ----------
B.name = function (c, k) {
  schichten(c, "name");
  var R = objekt(c, "f-rahmen.png", 960, 520, 400, -1, 0.0, null, { schweben: 0.5 });
  var A = kindObjekt(c, R, "o-buste.png", [960, 505], 290, 0, bis(c, k.kleo - 0.04, 1.4), true);
  if (A) {
    glanz(A.l, bis(c, k.kleo + 0.5, 1.2), 0.8, A.iw, A.ih);
    vTipp(c, R, "Kleopatra VII.", [R.P("unten")[0], R.P("unten")[1] + 52], bis(c, k.kleo + 0.35, 14 / 12), { size: 46, rot: -2 });
  }
  credits(c, ["o-buste.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.kleo - 0.02, 1.05); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 11 verjagt: Karte Ostmittelmeer, Muenz-Sticker, heimlicher Weg zurueck nach Alexandria, graues Kreuz ueber dem Palast ----------
B.verjagt = function (c, k) {
  schichten(c, "verjagt");
  var A = karte(c), al = A.P("alexandria");
  aBahn(c, A, "zurueck nach Alexandria", A.P("askalon"), A.P("alex_ost"), 0.25, bis(c, k.palast - 0.3, 1.4), bis(c, k.schmuggeln + 0.8, 0.4), LAPIS, 8, true);
  aKreuz(c, A, "Thron", [al[0] - 55, al[1] - 55, al[0] + 55, al[1] + 55], bis(c, k.thron - 0.1, 0.6), RED);   // Thron verloren = Verlust (Rot)
  credits(c, ["k-karte-mittelmeer.png"]);
  kameraFahrt(c, A, A.P("ost_mitte"), A.P("ost_mitte"), 0.0, c.duration, 186, 194);
  voxSauce(c, "grafik");
};
// ---------- 12 teppich: Gerome 1866 (Ausschnitt), langsame Fahrt, Jahr klein, Bleistiftkreis um den Teppich, Fokus ----------
B.teppich = function (c, k) {
  schichten(c, "teppich");
  var A = abz(c, "p-gerome.jpg", 960, 530, wFit("p-gerome.jpg", 480, 860), 1, 0.0, "pop", { prot: -3, fahrt: 107 });
  vZahl(c, A, "1866", A.P("jahr"), 58, bis(c, k.filmen - 0.4, 0.5), { cps: 10, rot: -2 });
  var r = A.P("teppich_r");
  aKreis(c, A, "Teppich", A.P("teppich"), r[0], r[1], bis(c, k.teppich - 0.04, f2s(9)), YEL, 10, true);
  aFokus(c, A, [A.P("teppich")], [bis(c, k.teppich + 0.25, 1.6)], r[0] * 1.3, r[1] * 1.6, bis(c, k.teppich + 1.9, 0.3));
  credits(c, ["p-gerome.jpg"]);
  kamera(c, 102);
  voxSauce(c, "archiv");
};
// ---------- 13 mythos: Notizzettel, "Teppich" getippt, grau durchgestrichen auf "spaeter" ----------
B.mythos = function (c, k) {
  schichten(c, "mythos");
  var A = objekt(c, "f-zettel.png", 960, 540, 640, -3, 0.05, "pop", { prot: 5 });
  var p = A.P("mitte");
  var T = vTipp(c, A, "Teppich", p, bis(c, k.teppich - 0.05, 7 / 12), { size: 64, rot: -2 });
  aDurch(c, A, T, p, bis(c, k.spaeter - 0.05, 0.6), MYTHOS, true);
  credits(c, ["f-zettel.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.spaeter - 0.02, 1.04); voxTag(cam, "punch");
  voxSauce(c, "grafik");
};
// ---------- 14 quelle: echte Druckseite Plutarch (Loeb 1919), Textmarker auf "bed-sack", "Plutarch" getippt ----------
B.quelle = function (c, k) {
  schichten(c, "quelle");
  var A = abz(c, "p-plutarch.jpg", 960, 515, wFit("p-plutarch.jpg", 1300, 840), -1.5, 0.0, "slide", { von: "unten", fahrt: 104 });
  vTipp(c, A, "Plutarch", A.P("tipp"), bis(c, k.quelle - 0.3, 8 / 12), { size: 40, rot: -6 });
  var z = A.P("bettsack"), z1 = A.P("bettsack_ende"), h = A.P("zeile_h");
  aMarker(c, A, "Bettsack", z[0], z1[0], z[1], h[1], bis(c, k.sack - 0.1, 0.5), YEL, true);
  focusHunt(c, 0.12, true);
  credits(c, ["p-plutarch.jpg"]);
  kamera(c, 103);
  voxSauce(c, "archiv");
};
// ---------- 15 bekannt: Bueste Berlin klein, Kreis um den Kopf, Ringe = beruehmt, Kamera zieht auf ----------
B.bekannt = function (c, k) {
  schichten(c, "bekannt");
  var A = objekt(c, "o-buste.png", 960, 560, 380, 2, 0.05, "slide", { von: "links" });
  var kp = A.P("kopf"), kr = A.P("kopf_r");
  aKreis(c, A, "Kopf", kp, kr[0], kr[1], bis(c, k.staendig - 0.1, f2s(9)), LAPIS, 9);
  for (var i = 0; i < 3; i++) { var r = aRing(c, A, A.P("mitte"), bis(c, k.kennt - 0.1, 0.8 + 0.32) + i * 0.16, LAPIS, 900, 0.6); if (i === 0) voxTag(r, "ringe", true); }
  credits(c, ["o-buste.png"]);
  var cam = kamera(c, 100); keys(cam.scale, [0.1, c.duration], [[104, 104], [96, 96]], [[30, 30], [80, 80]]); voxTag(cam, "zoom");
  voxSauce(c, "archiv");
};
// ---------- 16 stakkato: Waterhouse 1888 ("schoene Koenigin vom Nil"), dann Caesar, Antonius, Kobra ploppen aufs Wort ----------
function stapelBilder(c, k, an) {   // gleiche Anordnung in stakkato und wahr (wahr setzt den Stapel fort)
  var A = abz(c, "p-waterhouse.jpg", 560, 540, wFit("p-waterhouse.jpg", 600, 820), -3, an ? bis(c, k.schoen - 0.06, 1) : 0.0, an ? "pop" : null, { prot: -4 });
  var L = [["o-caesar.png", [1110, 330], 300, -5, an ? bis(c, k.caesar - 0.06, 1.4) : null],
           ["o-antonius.png", [1470, 380], 300, 6, an ? bis(c, k.antonius - 0.06, 1.0) : null]], out = [A];
  for (var i = 0; i < L.length; i++) {
    var X = L[i][4] !== null ? kindObjekt(c, A, L[i][0], L[i][1], L[i][2], L[i][3], L[i][4], an && i === 0)
                              : kindBild(c, A, L[i][0], L[i][1], L[i][2], L[i][3]);
    if (X && L[i][4] === null) schweben(X.l, 0, 7 / A.s, 2.0, 1.6, L[i][0].length * 3 + L[i][1][0]);
    out.push(X);
  }
  // die Schlange als Bleistift-Zeichnung (enno: hoechstens 3 Bilder je Szene)
  out.push(vTipp(c, A, "Schlange", S(A, [1290, 760]), an ? bis(c, k.schlange - 0.06, 8 / 12) : 0.0, { size: 54, rot: 3, fertig: !an }));   // wahr: Streifen bleibt stehen (RC: sonst nur 0,3 s sichtbar)   // Pruefer 30.11.: gezeichnete Kobra -> getippter Streifen
  return out;
}
B.stakkato = function (c, k) {
  schichten(c, "stakkato");
  var X = stapelBilder(c, k, true), A = X[0];
  vZahl(c, A, "1888", A.P("jahr"), 52, bis(c, k.nil - 0.2, 0.5), { cps: 10, rot: 3 });
  credits(c, ["p-waterhouse.jpg", "o-caesar.png", "o-antonius.png"]);
  kamera(c, 102);
  voxSauce(c, "archiv");
};
// ---------- 17 wahr: der Stapel bleibt, Haken an Caesar (echt), grauer Callout aufs Gemaelde (Legende), Lupe auf "Genau" ----------
B.wahr = function (c, k) {
  schichten(c, "wahr");
  var X = stapelBilder(c, k, false), A = X[0], K = X[1];
  if (K) aHaken(c, K, "wahr", K.P("haken"), 1.4, bis(c, k.wahr - 0.04, 0.5), GRUEN);
  if (X[2]) aHaken(c, X[2], "wahr 2", X[2].P("haken"), 1.4, bis(c, k.wahr + 0.22, 0.5), GRUEN);   // Antonius ist genauso echt
  var pr = A.P("paar_r");
  aLupe(c, A, A.P("paar"), A.P("lupe_b"), 150, 1.6, bis(c, k.genau - 0.1, 1.2), bis(c, k.heute - 0.2, 0.6), true);   // zuerst: sonst liegt die Lupe UNTER dem grauen Callout (RC 30.11.: graue leere Scheibe)
  aCalloutF(c, A, "Legende", A.P("paar"), pr[0], pr[1], bis(c, k.legende - 0.04, 0.6), 74, MYTHOS);
  credits(c, ["p-waterhouse.jpg", "o-caesar.png", "o-antonius.png"]);
  kamera(c, 102);
  voxSauce(c, "archiv");
};
// ---------- 18 actium: Castro "Seeschlacht bei Actium" (1672), Slam, Ring auf einem Schiff, Fokus-Ruck ----------
B.actium = function (c, k) {
  schichten(c, "actium");
  var A = abz(c, "p-actium.jpg", 960, 530, wFit("p-actium.jpg", 1380, 800), -1, 0.0, "slam", { fahrt: 106 });
  vZahl(c, A, "1672", A.P("jahr"), 52, bis(c, 0.25, 0.4), { cps: 10, rot: 2 });
  var r = aRing(c, A, A.P("schiff"), bis(c, k.see - 0.04, 0.6), CREAM, 520, 0.5); voxTag(r, "ringe", true);
  var sr = A.P("schiff_r"); aKreis(c, A, "Galeere", A.P("schiff"), sr[0], sr[1], bis(c, k.see - 0.45, f2s(9)), CREAM, 9);
  focusHunt(c, 0.08, true);
  credits(c, ["p-actium.jpg"]);
  kamera(c, 103);
  voxSauce(c, "archiv");
};
// ---------- 19 augustus: Karte, das Roemische Reich brennt purpur ein, Augustus von Prima Porta steigt auf ----------
B.augustus = function (c, k) {
  schichten(c, "augustus");
  var A = karte(c);
  kindObjekt(c, A, "o-augustus.png", A.S(A.P("augustus")), 330, 0, bis(c, k.einziger - 0.06, 1.0));   // zuerst: kindBild legt jedes Kind direkt ueber die Karte, die Flaeche danach liegt also UNTER der Statue
  aBildFlaeche(c, A, "k-reich-purpur.png", bis(c, k.reich - 0.25, 0.9), 0.6, true);
  credits(c, ["k-karte-mittelmeer.png", "o-augustus.png"]);
  kameraFahrt(c, A, A.P("reich_mitte"), A.P("reich_mitte"), 0.0, c.duration, 122, 112);
  voxSauce(c, "grafik");
};
// ---------- 20 tod: dunkel, Muenze (ruhig), Bleistift-? langsam; keine Effekt-Sounds ----------
B.tod = function (c, k) {
  schichten(c, "tod");
  var A = objekt(c, "o-muenze.png", 820, 540, 420, -3, 0.0, null, { schweben: 0.6 });
  aFrage(c, A, A.P("frage"), 260, bis(c, k.tod + 0.2, 0.7), CREAM, true);
  aFokus(c, A, [A.P("mitte")], [0.1], A.iw * 0.40, A.ih * 0.40, bis(c, 1.8, 0.3));
  credits(c, ["o-muenze.png"]);
  var cam = kamera(c, 100); keys(cam.scale, [0, c.duration], [[100, 100], [106, 106]], 30); voxTag(cam, "zoom");
  voxSauce(c, "archiv");
};
// ---------- 21 willkommen: eckiges Kanal-Logo faellt, Bleistiftkreis, Glanz, goldener Ring ----------
B.willkommen = function (c, k) {
  schichten(c, "willkommen");
  var A = objekt(c, "logo.png", 960, 520, 520, -2, 0.05, "drop", { dy: 150, dur: 0.32 });
  aKreis(c, A, "Logo", [A.iw / 2, A.ih / 2], A.iw * 0.80, A.ih * 0.78, bis(c, k.deutlich - 0.1, f2s(9)), LAPIS, 10, true);
  glanz(A.l, bis(c, k.schoen, 0.9), 0.8, A.iw, A.ih);
  aRing(c, A, [A.iw / 2, A.ih / 2], bis(c, k.allg - 0.04, 0.6), GOLD, 900, 0.5);
  kamera(c, 102);
  voxSauce(c, "grafik");
};
// ---------- 22 angebot: Buecherstapel, Haken auf "einfach"/"verstaendlich", Serifenzahl 0 auf "kein" ----------
B.angebot = function (c, k) {
  schichten(c, "angebot");
  var A = objekt(c, "o-buecher.png", 760, 560, 560, 2, 0.05, "slide", { von: "unten" });
  aHaken(c, A, "einfach", A.P("haken1"), 1.4, bis(c, k.einfach - 0.04, 0.5), GRUEN, true);
  aHaken(c, A, "verstaendlich", A.P("haken2"), 1.4, bis(c, k.verstaendlich - 0.04, 0.5), GRUEN);
  vZahl(c, A, "0", A.P("null"), 150, bis(c, k.kein, 0.3), { cps: 10, rot: -4 });
  credits(c, ["o-buecher.png"]);
  kamera(c, 102);
  voxSauce(c, "archiv");
};
// ---------- 23 wunsch: Kommentar-Blase, drei Tipp-Punkte, Bleistift-Herz auf "Danke", Ring auf "Kommentare" ----------
B.wunsch = function (c, k) {
  schichten(c, "wunsch");
  var A = objekt(c, "f-blase.png", 960, 540, 760, -2, 0.05, "pop", { prot: -5 });
  aPunkte(c, A, "Tippen", null, [A.P("p1"), A.P("p2"), A.P("p3")], [bis(c, 0.4, 1.2), bis(c, 0.55, 1.1), bis(c, 0.7, 1.0)], 22, [GRAPHIT, GRAPHIT, GRAPHIT], null, true);
  aHerz(c, A, A.P("oben_r"), 120, bis(c, k.danke - 0.04, 0.6), GOLD);   // Rot nur fuer Verlust
  aRing(c, A, A.P("mitte"), bis(c, k.kommentare - 0.04, 0.6), LAPIS, 900, 0.5);
  kamera(c, 102);
  voxSauce(c, "grafik");
};
// ---------- 24 geduld: Zettel-Stapel (Vorschlaege), Haken auf "lesen" ----------
B.geduld = function (c, k) {
  schichten(c, "geduld");
  var A = objekt(c, "f-zettel.png", 960, 560, 560, 4, 0.05, "drop", { dy: 120, dur: 0.28 });
  aStapel(c, A, 3, [bis(c, k.thema - 0.3, 1.5), bis(c, k.thema - 0.1, 1.3), bis(c, k.thema + 0.1, 1.1)], 34, -26, true);
  aHaken(c, A, "gelesen", A.P("haken"), 1.5, bis(c, k.lesen - 0.04, 0.5), GRUEN);
  kamera(c, 103);
  voxSauce(c, "grafik");
};
// ---------- 25 plattformen: Handy, Spotify + YouTube aufs Wort, dann TikTok/Instagram/Facebook/Snapchat, Bueste im Handy bei "Shorts" ----------
B.plattformen = function (c, k) {
  schichten(c, "plattformen");
  var A = objekt(c, "f-handy-kleo.png", 960, 540, 300, -2, 0.05, "slide", { von: "unten", schweben: 0.5 });
  var L1 = kindObjekt(c, A, "f-logos-sy.png", [590, 540], 200, -4, bis(c, k.spotify - 0.06, 2), true);
  if (L1) aRing(c, L1, L1.P("logo2"), bis(c, k.youtube - 0.04, 0.6), LAPIS, 360, 0.5);
  aRing(c, A, A.P("mitte"), bis(c, k.video - 0.04, 0.6), LAPIS, 700, 0.5);
  kindObjekt(c, A, "f-logos-social.png", [1340, 540], 170, 3, bis(c, k.anderen + 0.1, 1.6));
  aKreis(c, A, "Shorts", A.P("mitte"), A.iw * 0.62, A.ih * 0.56, bis(c, k.shorts - 0.04, f2s(9)), LAPIS, 9);
  credits(c, ["o-buste.png"]);
  kamera(c, 102);
  voxSauce(c, "grafik");
};
// ---------- 26 folgen: rundes Logo, Bleistiftpfeil zum Folgen-Knopf, Klick auf "Folgt", Ring ----------
B.folgen = function (c, k) {
  schichten(c, "folgen");
  var A = objekt(c, "logo-rund.png", 960, 380, 420, 0, 0.05, "pop", { prot: -6 });
  KNOPF_FARBE = LAPIS; followBtn(c, 960, 720, 0.3, k.folgt, 1.1); KNOPF_FARBE = null;   // Rot nur fuer Verlust
  aPfeil(c, A, "zum Knopf", A.P("pfeil"), S(A, [1150, 700]), -0.35, bis(c, k.folgt - 0.6, 0.5), 0.4, GRAPHIT, 9);
  var r = aRing(c, A, [A.iw / 2, A.ih / 2], bis(c, k.podcast, 0.6), GOLD, 700, 0.5); voxTag(r, "ringe", true);
  glanz(A.l, bis(c, k.verpasst, 1.2), 0.8, A.iw, A.ih);
  kamera(c, 102);
  voxSauce(c, "grafik");
};
