// ===================== Szenen: Short 29.11.2026 "Das kurzsichtige Fernrohr im All" (hubble) =====================
// Stil wie penicillin 28.11. (enno): Tint-Collage-Hintergrund Schwarz/Weiss im Wechsel (schichten), Vordergrund MITTIG (Szenen-x 470 + ABZ_DX 70 = 540),
// Bildquelle senkrecht links (credits), Untertitel von uns im Master (main_hubble.jsx).
// Neu 29.11. (Auftrag nach dem Pruefer 28.11.): Vordergrund fast ueberall AUSGESCHNITTENE Objekte (o-*.png, NASA, rembg) bzw. eigene Grafiken (f-*.png);
// Rechteck-Fotos nur, wo das Foto selbst die Aussage ist (M100 vorher/nachher, beruehmte Hubble-Aufnahmen, Folgen-Szene).
// Sticker SCHWEBEN nach dem Auftritt weiter (schweben(): Position ~8 px, Drehung 1-2 Grad, Skalierung atmet), Kind-Sticker mit eigener Frequenz (Parallaxe).
// Kein Szenenaufbau doppelt (Auftritt: drop / slide unten / pop / Stapel / slam / Grafik-Slide / Parallaxe / pop+Kind / drop / slide links / Wisch / Trio / Logo),
// kein Fakt doppelt (Text nur neue Info: Datum, 2,4 m, 2,2 µm, COSTAR, STS-61), Text nur als Schreibmaschine/Serifenzahl mit Tastenanschlag.
// Je Szene >= 2 verschiedene Vox-Geraete, genau 1 Hauptgeraet, nie dasselbe Hauptgeraet zweimal hintereinander, NUR EIN FOKUS zur Zeit.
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
function aWind(c, A, t0, haupt) {   // Luft: drei Bleistift-Wellen ueber das Objekt, das Objekt wackelt kurz
  var W0 = A.iw, H0 = A.ih, out = [];
  for (var i = 0; i < 3; i++) {
    var y = H0 * (0.10 + 0.07 * i), x0 = W0 * 0.02, x1 = W0 * (0.70 + 0.10 * i);
    var P = []; for (var j = 0; j <= 8; j++) { var x = x0 + (x1 - x0) * j / 8; P.push([x, y + Math.sin(j * 1.4 + i) * 22 / A.s]); }
    var l = pencil(c, "Strich Luft " + (i + 1), [line2(P)], LINIE, 8 / A.s, t0 + i * 0.08, f2s(7));
    anAbz(A, l); l.inPoint = t0 + i * 0.08; boilSkal(l, 1 / A.s); voxTag(l, "wind", haupt && i === 0); out.push(l);
  }
  if (A.n) keys(A.n.rotation, [t0 + 0.10, t0 + 0.22, t0 + 0.36, t0 + 0.52], [0, -3.0, 1.8, 0], 50);
  return out;
}

// ---------- 1 Hook: Hubble faellt ins Bild, Kreis ums Teleskop, Sehtafel ploppt (untere Zeilen verschwommen), Fokus ruckt ----------
B.hook = function (c, k) {
  schichten(c, "hook");
  var A = objekt(c, "o-hubble.png", 470, 680, 500, -6, 0.0, "drop", { dy: 130, dur: 0.28 });
  ende(aKreis(c, A, "Teleskop", A.P("koerper"), 260, 380, bis(c, k.fernrohr - 0.04, f2s(9)), YEL, 9), k.kurz - 0.12);
  var T = kindObjekt(c, A, "f-sehtafel.png", [740, 560], 210, 6, bis(c, k.kurz - 0.06, f2s(9)), true); if (T) T.l.name = "Grafik Sehtafel";
  focusHunt(c, Math.min(k.kurz + 0.10, c.duration - 0.72), true);
  credits(c, ["o-hubble.png", "f-sehtafel.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.all - 0.02, 1.04); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 2 Start April 1990: Discovery rutscht von unten ins Bild, Datum getippt, kleines Hubble ploppt, Pfeil in den Orbiter ----------
B.start = function (c, k) {
  schichten(c, "start");
  var A = objekt(c, "o-shuttle.png", 470, 660, 430, 3, 0.0, "slide", { von: "unten" });
  var H = kindObjekt(c, A, "o-hubble.png", [190, 470], 150, -14, bis(c, k.hubble - 0.06, f2s(9)));
  if (H) aPfeil(c, A, "in den Orbiter", S(A, [270, 560]), [A.P("orbiter")[0] - 40, A.P("orbiter")[1] - 60], -0.35, bis(c, k.hubble + 0.30, f2s(12)), f2s(12), YEL, 10, true);
  vTipp(c, A, "24.04.1990", px(A, 0.50, 1.01), bis(c, k.schaerf - 0.10, 10 / 12), { cps: 12, size: 48, rot: -2 });   // neue Info: Starttag (gesprochen wird kein Datum mehr)
  credits(c, ["o-shuttle.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.weltall - 0.02, 1.04);
  voxSauce(c, "archiv");
};
// ---------- 3 Ohne die stoerende Luft der Erde: Erde ploppt, Luft-Wellen ueber der Atmosphaere, Hubble schwebt darueber, Ringe = scharf ----------
B.luft = function (c, k) {
  schichten(c, "luft", { ut: 52 });
  var A = objekt(c, "o-erde.png", 470, 800, 580, 0, 0.0, "pop", { prot: -8 });
  var H = kindObjekt(c, A, "o-hubble.png", [760, 470], 170, 12, bis(c, k.oben - 0.06, f2s(9)));
  if (H) for (var i = 0; i < 2; i++) { var r = aRing(c, H, H.P("ende"), bis(c, k.oben + 0.30, 0.6) + i * 0.18, MARK, 170, 0.55); if (i === 0) voxTag(r, "ringe"); }
  aWind(c, A, bis(c, k.luft - 0.04, 0.6), true);
  credits(c, ["o-erde.png", "o-hubble.png"]);
  kamera(c, 103);
  voxSauce(c, "archiv");
};
// ---------- 4 Die ersten Bilder sind verschwommen: M100 vorher (WF/PC1) ploppt, zwei Abzuege stapeln sich dahinter, roter Kreis um den verwaschenen Kern ----------
B.unscharf = function (c, k) {
  schichten(c, "unscharf", { ut: 52 });
  var A = abz(c, "p-m100-alt.jpg", 470, 690, 560, -2, 0.0, "pop", { prot: 4 });
  aStapel(c, A, 2, [bis(c, k.ersten - 0.10, f2s(9)), bis(c, k.fotos - 0.06, f2s(9))], 26, -22, true);
  aKreis(c, A, "Kern", A.P("kern"), 150, 140, bis(c, k.verschw - 0.06, f2s(9)), LRED, 10);
  credits(c, ["p-m100-alt.jpg"]);
  kamera(c, 102);
  voxSauce(c, "archiv");
};
// ---------- 5 Der Hauptspiegel ist am Rand falsch geschliffen: Spiegel knallt ins Bild, Glanz faehrt drueber, 2,4 m als Serifenzahl, roter Kreis um den Rand ----------
B.spiegel = function (c, k) {
  schichten(c, "spiegel");
  var A = objekt(c, "o-spiegel.png", 470, 660, 700, -2, 0.0, "slam"); voxTag(A.l, "slam");   // dumpfer Schlag beim Aufknallen
  glanz(A.l, Math.min(k.licht - 0.10, c.duration - 1.2), 0.7, A.iw, A.ih);   // Glanz auf Licht
  vZahl(c, A, "2,4 m", S(A, [300, 1060]), 110, bis(c, k.spiegel - 0.04, 0.5), { cps: 10, rot: -3 });
  aKreis(c, A, "Rand", A.P("rand_ell"), 510, 118, bis(c, k.rand - 0.04, f2s(9)), LRED, 10, true);
  credits(c, ["o-spiegel.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.falsch - 0.02, 1.04);
  voxSauce(c, "archiv");
};
// ---------- 6 Ein Fuenfzigstel eines Haares: Haar (eigene Grafik) rutscht rein, Bemassung der Dicke, roter Hauchstrich = 1/50, 2,2 µm getippt, Fokus ruckt bei "unscharf" ----------
B.haar = function (c, k) {
  schichten(c, "haar");
  var A = objekt(c, "f-haar.png", 470, 640, 820, -3, 0.0, "slide", { von: "rechts", schweben: 0.6 }); A.l.name = "Grafik Haar";
  var o = A.P("oben"), u = A.P("unten");
  aMass(c, A, "Haar", [o[0] + 150, o[1] - 4], [u[0] + 150, u[1] + 4], 0.10, CREAM, true);   // 30.11.: Szene nur noch ein kurzer Satz
  aStrich(c, A, "Fuenfzigstel", [[o[0] - 300, o[1] + 6], [o[0] + 60, o[1] + 4]], bis(c, k.fuenfzig - 0.04, f2s(9)), LRED, 6, f2s(7));
  vTipp(c, A, "2,2 µm", px(A, 0.30, 1.05), bis(c, k.fuenfzig + 0.30, 6 / 12), { cps: 12, size: 52, rot: 2 });
  credits(c, ["f-haar.png"]);
  var cam = kamera(c, 104); punchAt(cam, k.fuenfzig - 0.02, 1.04); voxTag(cam, "punch");
  voxSauce(c, "grafik");
};
// ---------- 7 Folge, um schlauer zu werden: Hubble in der Ladebucht treibt (Parallaxe), Folgen-Knopf mittig ----------
B.folge = function (c, k) {
  schichten(c, "folge", { ut: 52 });
  var A = abz(c, "p-bucht.jpg", 470, 640, 660, -3, null, null, { fahrt: 110 }); voxTag(A.l, "parallax", true);
  var kz = c.duration < 1.6; followBtn(c, 540, 1090, 0.0, Math.max(f2s(kz ? 13 : 17), Math.min(k.schlauer + 0.30, c.duration - f2s(kz ? 12 : 15))), 1.3, kz);
  credits(c, ["p-bucht.jpg"]);
  kamera(c, 102);
  voxSauce(c, "grafik");
};
// ---------- 8 Spiegel tauschen geht nicht, also eine Brille: Hubble ploppt, kleiner Spiegel ploppt + rotes Kreuz, COSTAR getippt, gelbe Bleistift-Brille aufs Teleskop ----------
B.brille = function (c, k) {
  schichten(c, "brille", { ut: 52 });
  var A = objekt(c, "o-hubble.png", 470, 720, 470, 10, 0.0, "pop", { prot: -6 });
  var Sp = kindObjekt(c, A, "o-spiegel.png", [800, 480], 250, -6, bis(c, k.spiegel - 0.04, f2s(9))); if (Sp) Sp.l.name = "Freisteller o-spiegel.png klein";
  if (Sp) ende(aKreuz(c, Sp, "Tausch", [Sp.iw * 0.08, Sp.ih * 0.10, Sp.iw * 0.92, Sp.ih * 0.90], bis(c, k.unmoeglich - 0.02, f2s(9)), LRED), k.brille - 0.30);
  vTipp(c, A, "COSTAR", px(A, 0.50, 1.00), bis(c, k.nasa + 0.10, 6 / 12), { cps: 12, size: 50, rot: 3 });
  aBrille(c, A, A.P("ende"), 120, bis(c, k.brille - 0.04, f2s(12)), YEL, true);
  credits(c, ["o-hubble.png", "o-spiegel.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.brille - 0.02, 1.05);
  voxSauce(c, "archiv");
};
// ---------- 9 Dezember 1993, sieben Astronauten: Crew faellt ins Bild, Missionsname getippt, ueber jedem Kopf ploppt ein Punkt ----------
B.mission = function (c, k) {
  schichten(c, "mission");
  var A = objekt(c, "o-crew.png", 470, 700, 640, 2, 0.0, "drop", { dy: 120, dur: 0.28, schweben: 0.7 });
  vTipp(c, A, "STS-61", px(A, 0.50, -0.06), bis(c, k.spaeter - 0.20, 6 / 12), { cps: 12, size: 54, rot: -2 });   // neue Info: Missionsname
  var Z = [], T = [], t0 = bis(c, k.sieben - 0.04, 6 * 0.07 + f2s(9));
  for (var i = 1; i <= 7; i++) { var p = A.P("p" + i); Z.push([p[0], p[1] - 105]); T.push(t0 + (i - 1) * 0.07); }
  aPunkte(c, A, "Astronaut", null, Z, T, 14, null, null, true);
  var As = kindObjekt(c, A, "o-astronaut.png", [800, 520], 160, 10, bis(c, k.setzen - 0.06, f2s(9)));   // 30.11.: Einbau (frueher Szene eva) als Kind-Sticker
  credits(c, ["o-crew.png", "o-astronaut.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.astro - 0.02, 1.04);
  voxSauce(c, "archiv");
};
// ---------- 11 Danach gestochen scharf: M100 vorher liegt da, ein Wisch deckt M100 nachher (WFPC2) auf, gruener Haken ----------
B.scharf = function (c, k) {
  schichten(c, "scharf", { ut: 52 });
  var A = abz(c, "p-m100-alt.jpg", 470, 700, 600, 2, 0.0, null);
  var Wn = aWisch(c, A, "p-m100-neu.jpg", bis(c, k.ploetzlich - 0.06, 0.45), 0.45, true);
  var hk = aHaken(c, A, "Scharf", A.P("kern"), 1.6, bis(c, k.scharf - 0.04, f2s(6) + 0.1), GRUEN); if (Wn && hk) hk.moveBefore(Wn.l);   // Haken ueber dem neuen Bild
  credits(c, ["p-m100-alt.jpg"]);
  kamera(c, 103);   // 30.11.: Szene nur 1,7 s, Punch biss sich mit dem Kamera-Ausklang
  voxSauce(c, "archiv");
};
// ---------- 12 Bis heute beruehmte Fotos: Saeulen der Schoepfung ploppen mit Kamera-Blitz, Deep Field und Carina ploppen als Abzuege dazu (leuchten) ----------
B.heute = function (c, k) {
  schichten(c, "heute", { ut: 52 });
  var A = abz(c, "p-saeulen.jpg", 470, 690, 430, -3, 0.0, "pop", { prot: 5 });
  aBlitz(c, A, bis(c, k.dort - 0.04, f2s(9)), true);
  var D1 = kindBild(c, A, "p-deepfield.jpg", [250, 980], 300, -8), D2 = kindBild(c, A, "p-carina.jpg", [700, 420], 300, 7);
  if (D1) { popIn(D1.l, bis(c, k.beruehmt - 0.06, f2s(9)), -10); voxTag(D1.l, "sticker"); leuchten(D1.l, CREAM, 18); }
  if (D2) { popIn(D2.l, bis(c, k.fotos - 0.06, f2s(9)), 8); voxTag(D2.l, "sticker"); }
  credits(c, ["p-saeulen.jpg", "p-deepfield.jpg", "p-carina.jpg"]);
  kamera(c, 103);
  voxSauce(c, "archiv");
};
// ---------- 12b Loop (30.11.): "Nicht schlecht fuer ein kurzsichtiges Fernrohr": Hubble rutscht von rechts rein, Sehtafel vom Anfang ploppt (Rueckbezug zum Hook), gelbe Brille, Punch ----------
B.loop = function (c, k) {
  schichten(c, "loop", { ut: 52 });
  var A = objekt(c, "o-hubble.png", 470, 700, 470, -8, 0.0, "slide", { von: "rechts" });
  var T = kindObjekt(c, A, "f-sehtafel.png", [760, 560], 200, 7, bis(c, k.schlecht - 0.06, f2s(9))); if (T) T.l.name = "Grafik Sehtafel Loop";
  aBrille(c, A, A.P("ende"), 120, bis(c, k.kurz - 0.04, f2s(12)), YEL, true);
  credits(c, ["o-hubble.png", "f-sehtafel.png"]);
  var cam = kamera(c, 103); punchAt(cam, k.fernrohr - 0.02, 1.05); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 13 Schluss: Logo gross im Bleistiftkreis, Folgen-Knopf mittig, "In der Bio" getippt mit Schatten ----------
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
