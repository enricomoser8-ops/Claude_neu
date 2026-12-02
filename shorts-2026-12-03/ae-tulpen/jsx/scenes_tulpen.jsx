// ===================== Szenen: Short 03.12.2026 "Die Tulpe, so teuer wie ein Haus" (tulpen) =====================
// Stil wie sirup 02.12. (enno): Tint-Collage-Hintergrund Schwarz/Weiss im Wechsel (schichten), Vordergrund MITTIG (Szenen-x 470 + ABZ_DX 70 = 540),
// Bildquelle senkrecht links (credits), Untertitel von uns im Master (main_tulpen.jsx).
// Vordergrund nur ECHTE gemeinfreie Bilder, KEINE selbst gezeichneten Gegenstaende (enno 13.11./21.11.) und KEINE KI-Bilder:
// Freisteller o-tulpe (Marrel "Joncker", The Met), o-tulpe2 (Marrel "S. Petter", Rijksmuseum), o-haus (Huis Bartolotti, Gosschalk 1862),
// Papier-Sticker o-zettel (Textblatt 1637) und o-zwiebel (Hortus Floridus 1614), Abzuege nur, wo das Bild selbst die Aussage ist
// (Tulpenbuch, Zimmermann, Wirtshaus, Winter, Mallewagen, Gecks-kap, Akte 1677, In 't Jaar 1637).
// Gezeichnet werden nur Vox-Geraete: Kreis, Pfeil, Kreuz, Lupe, Tempo-Striche, Callout.
// Text nur mit neuer Info: 5.000 Gulden, um 1640, Zimmermann 1694, Winter 1636/37, Haarlem 3. Februar 1637, Charles Mackay 1841, Anne Goldgar 2007.
// Je Szene >= 2 verschiedene Vox-Geraete, genau 1 Hauptgeraet, nie dasselbe Hauptgeraet zweimal hintereinander, NUR EIN FOKUS zur Zeit (ende()).
// PC 02.12. eingebaut (tulpen_lib.jsx): Callout dunkelt das GANZE Bild ab, Glanz nur einmal kurz.
// k = Zeiten der Schluesselwoerter ab Szenenanfang.
var B = {};
function bis(c, t, dauer) { return Math.max(0.04, Math.min(t, c.duration - (dauer || 0) - f2s(9))); }
function px(A, fx, fy) { return [fx * A.iw, fy * A.ih]; }
function ende(l, t) { if (l && t > l.inPoint + f2s(MIN_STAND + 10)) l.outPoint = t; else if (l && typeof global !== "undefined") (global.ENDE_KNAPP = global.ENDE_KNAPP || []).push(CURSCENE + ": " + l.name + " @" + l.inPoint.toFixed(2) + " s");
  return l; }
function S(A, s) { return aQ(A, s); }   // Szenenpunkt (x wie abz: 470 = Mitte, ABZ_DX kommt dazu) -> Bildpixel von A
function aWind(c, A, t0, haupt) {   // Tempo-Linien ("Windhandel"): drei Bleistift-Wellen ueber den Zettel, der Zettel ruckt kurz
  var W0 = A.iw, H0 = A.ih, out = [];
  for (var i = 0; i < 3; i++) {
    var y = H0 * (0.30 + 0.20 * i), x0 = W0 * (0.08 - 0.03 * i), x1 = W0 * (0.62 + 0.05 * i);
    var P = []; for (var j = 0; j <= 8; j++) { var x = x0 + (x1 - x0) * j / 8; P.push([x, y + Math.sin(j * 1.4 + i) * 16 / A.s]); }
    var l = pencil(c, "Strich Wind " + (i + 1), [line2(P)], LINIE, 8 / A.s, t0 + i * 0.08, f2s(7));
    anAbz(A, l); l.inPoint = t0 + i * 0.08; boilSkal(l, 1 / A.s); voxTag(l, "wind", haupt && i === 0); out.push(l);
  }
  if (A.n) keys(A.n.rotation, [t0 + 0.10, t0 + 0.22, t0 + 0.36, t0 + 0.52], [0, -2.5, 1.5, 0], 50);
  return out;
}

// ---------- 1 Hook: die Tulpe faellt ins Bild, Kreis um die Bluete, beim "Haus" ploppt das Haus daneben, Preis getippt ----------
B.hook = function (c, k) {
  schichten(c, "hook");
  var A = objekt(c, "o-tulpe.png", 300, 690, 300, -4, 0.0, "drop", { dy: 150, dur: 0.30 }); A.l.name = "Freisteller Tulpe Hook";
  ende(aKreis(c, A, "Bluete", A.P("bluete"), 230, 250, bis(c, k.blume - 0.04, f2s(9)), YEL, 9, true), k.haus - 0.10);
  var Hs = kindObjekt(c, A, "o-haus.png", [690, 600], 380, 3, bis(c, k.haus - 0.06, f2s(9))); if (Hs) Hs.l.name = "Freisteller Haus Hook";
  vZahl(c, A, "5.000 Gulden", S(A, [670, 880]), 62, bis(c, k.haus + 0.30, 12 / 14), { cps: 14, rot: -3 });   // neue Info: hoechste Belege um 5.000 Gulden
  focusHunt(c, Math.min(k.blume - 0.10, c.duration - 0.72), true);
  credits(c, ["o-tulpe.png", "o-haus.png"]);
  var cam = kamera(c, 103); punchAt(cam, Math.min(k.nie - 0.02, c.duration - 0.6), 1.04); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 2 Neu und selten: echtes Tulpenbuch-Blatt (Marrel, um 1640) rutscht rein, Jahr getippt, Lupe auf der seltenen geflammten Tulpe ----------
B.selten = function (c, k) {
  schichten(c, "selten");
  var A = abz(c, "p-tulpenbuch.jpg", 470, 600, 760, -2, 0.0, "slide", { von: "rechts" });
  vTipp(c, A, "um 1640", px(A, 0.50, 0.04), bis(c, k.holland - 0.10, 7 / 14), { cps: 14, size: 46, rot: -2 });   // neue Info: Zeit des Tulpenbuchs
  var p = A.P("petter"), w = A.P("weiss");
  aLupe(c, A, [w[0], w[1] + 20], [p[0], p[1] + 10], 150, 1.6, bis(c, k.neu - 0.06, 0.6), Math.min(k.selten + 0.05, c.duration - f2s(9)), true);
  credits(c, ["p-tulpenbuch.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, Math.min(k.selten - 0.02, c.duration - 0.6), 1.03); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 3 Preis: geflammte Tulpe rutscht von links rein, der Zimmermann (Luyken 1694) ploppt dazu, Bildunterschrift getippt ----------
B.preis = function (c, k) {
  schichten(c, "preis", { ut: 52 });
  var A = objekt(c, "o-tulpe2.png", 290, 650, 300, -3, 0.0, "slide", { von: "links" }); A.l.name = "Freisteller Tulpe Preis";
  var Tm = kindObjekt(c, A, "p-timmerman.jpg", [640, 560], 360, 4, bis(c, k.handwerker - 0.06, f2s(9))); if (Tm) Tm.l.name = "Abzug Zimmermann";
  if (Tm) vTipp(c, Tm, "Zimmermann, 1694", px(Tm, 0.50, 1.07), bis(c, k.handwerker + 0.14, 16 / 18), { cps: 18, size: 38, rot: 2, haupt: true });   // neue Info: was das Bild zeigt (Luyken 1694); Lohnzahl nur in einer Quelle belegt -> nicht im Bild
  var rg = aRing(c, A, A.P("bluete"), bis(c, k.zwiebel - 0.04, 0.5), MARK, 260, 0.5); voxTag(rg, "ringe");
  credits(c, ["o-tulpe2.png", "p-timmerman.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, Math.min(k.verdient - 0.02, c.duration - 0.6), 1.04); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 4 Gekauft im Wirtshaus: Ostades Wirtshaus (1647) faellt ins Bild, Callout auf den Trinker ----------
B.wirtshaus = function (c, k) {
  schichten(c, "wirtshaus", { ut: 52 });
  var A = abz(c, "p-herberg.jpg", 470, 640, 600, -3, 0.0, "drop", { dy: 130, dur: 0.28 });
  aCalloutF(c, A, "Trinker", A.P("trinker"), 170, 190, bis(c, k.gekauft + 0.30, f2s(9)), 70, "#111111", true);
  credits(c, ["p-herberg.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, Math.min(k.wirtshaus - 0.02, c.duration - 0.6), 1.04); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 5 Im Winter: Avercamps Winterbild rutscht rein, Winter getippt, die Zwiebel (Hortus Floridus 1614) ploppt, Pfeil auf die Zwiebel ----------
B.winter = function (c, k) {
  schichten(c, "winter");
  var A = abz(c, "p-winter.jpg", 470, 560, 760, 2, 0.0, "slide", { von: "rechts" });
  vTipp(c, A, "Winter 1636/37", px(A, 0.50, 0.03), bis(c, k.winter + 0.04, 14 / 16), { cps: 16, size: 46, rot: -2 });   // neue Info: der Winter des Handels
  var Z = kindObjekt(c, A, "o-zwiebel.png", [650, 880], 230, -4, bis(c, k.zwiebel - 0.06, f2s(9))); if (Z) Z.l.name = "Freisteller Zwiebel";
  aPfeil(c, A, "Zwiebel", S(A, [330, 760]), S(A, [515, 885]), 0.25, bis(c, k.zwiebel + 0.40, f2s(10)), f2s(10), YEL, 10, true);
  credits(c, ["p-winter.jpg", "o-zwiebel.png"]);
  kamera(c, 102);
  voxSauce(c, "archiv");
};
// ---------- 6 Nur ein Zettel: Kopf des Textblatts von 1637 ploppt, Kreis um "Windt-Waghen", beim "Windhandel" fegen Tempo-Striche drueber ----------
B.zettel = function (c, k) {
  schichten(c, "zettel");
  var A = objekt(c, "o-zettel.png", 470, 640, 780, -3, 0.0, "pop", { prot: 6 }); A.l.name = "Freisteller Zettel";
  ende(aKreis(c, A, "Titel", A.P("titel"), 330, 52, bis(c, k.hollaender - 0.04, f2s(9)), YEL, 9), k.windhandel - 0.10);
  aWind(c, A, bis(c, k.windhandel - 0.06, 0.6), true);
  credits(c, ["o-zettel.png"]);
  var cam = kamera(c, 103); punchAt(cam, Math.min(k.zettel - 0.02, c.duration - 0.6), 1.04); voxTag(cam, "punch");
  voxSauce(c, "grafik");
};
// ---------- 7 Folge, um schlauer zu werden: Tulpenhaendler "In 't Jaar 1637" treiben (Parallaxe), Folgen-Knopf mittig ----------
B.folge = function (c, k) {
  schichten(c, "folge", { ut: 52 });
  var A = abz(c, "p-jaar.jpg", 470, 620, 620, -3, null, null, { fahrt: 110 }); voxTag(A.l, "parallax", true);
  var kz = c.duration < 1.6; followBtn(c, 540, 1090, 0.0, Math.max(f2s(kz ? 13 : 17), Math.min(k.schlauer + 0.30, c.duration - f2s(kz ? 12 : 15))), 1.3, kz);
  credits(c, ["p-jaar.jpg"]);
  kamera(c, 102);
  voxSauce(c, "grafik");
};
// ---------- 8 Versteigerung: Flora's Mallewagen (1637) faellt ins Bild, Ort/Datum getippt, Kreis um die Bloemisten-Runde in Haarlem, roter Absturz-Pfeil ----------
B.auktion = function (c, k) {
  schichten(c, "auktion", { ut: 52 });
  var A = abz(c, "p-malle.jpg", 470, 600, 720, 2, 0.0, "drop", { dy: 140, dur: 0.30 });
  vTipp(c, A, "Haarlem, 3.2.1637", px(A, 0.50, 0.03), bis(c, k.versteigerung - 0.06, 17 / 18), { cps: 18, size: 42, rot: -2 });   // neue Info: Ort und Tag
  ende(aKreis(c, A, "Haarlem", A.P("haarlem"), 130, 70, bis(c, k.niemand + 0.04, f2s(9)), YEL, 9), k.preise - 0.12);
  aPfeil(c, A, "Absturz", S(A, [600, 330]), S(A, [760, 800]), -0.12, bis(c, k.preise - 0.04, f2s(9)), f2s(9), LRED, 12, true);
  credits(c, ["p-malle.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, Math.min(k.preise - 0.02, c.duration - 0.6), 1.03); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 9 Der Mythos: Spottblatt "Floraes Gecks-kap" (1637) ploppt, Quelle des Mythos getippt, Kreis um die Narrenkappe ----------
B.mythos = function (c, k) {
  schichten(c, "mythos");
  var A = abz(c, "p-gecks.jpg", 470, 620, 820, -2, 0.0, "pop", { prot: -5 });
  vTipp(c, A, "Charles Mackay, 1841", px(A, 0.50, 0.03), bis(c, 0.06, 20 / 22), { cps: 22, size: 42, rot: 2 });   // neue Info: woher der Mythos kommt
  aKreis(c, A, "Narrenkappe", A.P("kappe"), 230, 190, bis(c, k.halb - 0.04, f2s(9)), YEL, 10, true);
  credits(c, ["p-gecks.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, Math.min(k.pleite - 0.02, c.duration - 0.6), 1.04); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 10 Die Akten: echte Notariatsakte (Amsterdam 1677) faellt ins Bild, Historikerin getippt, Lupe faehrt ueber die Schrift,
//            die Narrenkappe vom Mythos ploppt klein dazu und wird rot durchgekreuzt ----------
B.akten = function (c, k) {
  schichten(c, "akten", { ut: 52 });
  var A = abz(c, "p-akte.jpg", 470, 620, 500, 2, 0.0, "drop", { dy: 130, dur: 0.30 });
  vTipp(c, A, "Anne Goldgar, 2007", px(A, 0.50, 0.02), bis(c, k.historikerin - 0.04, 18 / 18), { cps: 18, size: 42, rot: -2 });   // neue Info: Name + Buch
  var lu = aLupe(c, A, A.P("notar"), A.P("anna"), 130, 1.7, bis(c, k.akten - 0.06, 0.8), Math.min(k.keinen - 0.10, c.duration - 1.5), true);
  if (lu) { ende(lu.lupe, k.keinen + 0.42); ende(lu.rand, k.keinen + 0.42); }
  var G = kindObjekt(c, A, "p-gecks.jpg", [600, 900], 280, -6, bis(c, k.keinen + 0.46, f2s(9))); if (G) G.l.name = "Abzug Gecks-kap klein";
  if (G) aKreuz(c, G, "Pleite", [G.iw * 0.12, G.ih * 0.12, G.iw * 0.88, G.ih * 0.88], bis(c, k.pleite - 0.04, f2s(9)), LRED);
  credits(c, ["p-akte.jpg", "p-gecks.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, Math.min(k.pleite - 0.02, c.duration - 0.6), 1.04); voxTag(cam, "punch");
  voxSauce(c, "archiv");
};
// ---------- 11 Loop: die Tulpe vom Anfang rutscht wieder rein, Kreis um die Bluete, die Akte ploppt klein dazu ----------
B.loop = function (c, k) {
  schichten(c, "loop", { ut: 52 });
  var A = objekt(c, "o-tulpe.png", 300, 690, 300, 3, 0.0, "slide", { von: "rechts" }); A.l.name = "Freisteller Tulpe Loop";
  ende(aKreis(c, A, "Bluete Loop", A.P("bluete"), 230, 250, bis(c, k.blume - 0.04, f2s(9)), YEL, 9, true), k.pleiten - 0.12);
  var Ak = kindObjekt(c, A, "p-akte.jpg", [680, 600], 320, 5, bis(c, k.pleiten - 0.06, f2s(9))); if (Ak) Ak.l.name = "Abzug Akte klein";
  credits(c, ["o-tulpe.png", "p-akte.jpg"]);
  var cam = kamera(c, 103); punchAt(cam, Math.min(k.gefunden - 0.02, c.duration - 0.6), 1.05); voxTag(cam, "punch");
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
