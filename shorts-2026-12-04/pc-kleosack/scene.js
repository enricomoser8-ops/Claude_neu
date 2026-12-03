// Kleopatra im Sack - Papercraft-Short zur Folge 43 (key kleosack), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Alle Zeiten kommen aus data/timeline.json (Platzhalter oder echte
// Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den Stichwoertern.
//
// PAPER SPEC
// BRIEF   Alexandria, 48 v. Chr.: Palast aus hellem Kalkstein mit Saeulen, Pylon-Tor, flache weisse Stadthaeuser, Palmen,
//         der grosse Hafen mit roemischen Galeeren, der Leuchtturm Pharos. Kleopatra, ihr kleiner Bruder mit Beratern,
//         Caesar im roten Mantel, Soldaten mit Speeren, der Diener mit dem Bettdeckensack. Zum Schluss der Faktencheck
//         (Teppich mit rotem X, Schild "erst spaeter erfunden") und das Ende (Korb mit Schlange, Podcast-Logo).
// SUBJECT pro Satz genau das Gesagte (Szenenliste in SHOTS unten). Erstes Bild: Kleopatra schaut aus dem Sack, Caesar davor.
// STOCK   Karton, Leinen hell, Sackleinen braun, Gold als Ocker-Druck.
// PALETTE Sand #e2cfa4/#d4bd8e, Kalkstein #ecdcb6 #dcc596, Pflaster #d8c296/#c9b07e, Nil/Hafen #5f9ea0/#3f7f88, Palme #5f7a3a
//         #7d9447, Stamm #8a6a44, Kalk weiss #f1e8d6, Ocker #d9a95a, Gold #d4a940, Lapis #2f5f9a, Rom-Rot #a8342a, Tinte #2e2118.
// LIGHT   hohe aegyptische Sonne von links (Fill 0,85, warmer Schatten); Abendlicht (dusk) fuer Boot, Diener, Sack, Caesar.
// LENS    fov 26 (kurze Seite), Pitch 32-44, Scharfband um die Figuren, max Blur 14 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Sand, Palastbezirk mit Kalksteinplatten, Strasse in die Stadt, Hafenbecken und offenes Meer.
// MOTION  Welt steht schon beim ersten Bild; pro Satz poppen Figuren/Requisiten auf den Stichwoertern auf (Papiergeraeusch
//         nur dort), Figuren gleiten (rausgeworfen, Flucht, Boot, Diener traegt den Sack, Caesar stellt sich zu ihr).
// LIFE    Staub im Wind, Wolkenschatten, Staubwolken bei der Flucht, Wellen.
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { makeCard, layeredCard, boxFold } from 'papercraft/lib/paperkit-3d.js';
import { polarCameraPos } from 'papercraft/lib/paper-motion.js';
import { createLife } from 'papercraft/lib/paper-life.js';
import { createHarness } from './harness.js';

const TL = await (await fetch('./data/timeline.json', { cache: 'no-store' })).json();
const LOGO = await new Promise((res) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = './data/logo-ecke.png'; });
const PRE = TL.pre;                                   // film time = PRE + voice time
const SC = Object.fromEntries(TL.scenes.map((s) => [s.id, s]));
const V = (id, key, lead = 0) => PRE + (key ? (SC[id].k[key] ?? SC[id].start + 0.4) : SC[id].start) - lead;   // film time of a word
const S0 = (id) => PRE + SC[id].start, S1 = (id) => PRE + SC[id].end;

const C = {
  ground: '#e2cfa4', groundB: '#d4bd8e', washA: '#d9c398', washB: '#ead9b2',
  stone: '#ecdcb6', stoneB: '#dcc596', pave: '#d8c296', paveD: '#c9b07e', lime: '#f1e8d6', ochre: '#d9a95a',
  gold: '#d4a940', goldL: '#ecc965', lapis: '#2f5f9a', turq: '#3f9a92', rome: '#a8342a', romeD: '#7e2620',
  sea: '#5f9ea0', seaD: '#3f7f88', palm: '#5f7a3a', palmB: '#7d9447', trunk: '#8a6a44', wood: '#8f6a44', woodD: '#5e4430',
  ink: '#2e2118', linen: '#f3ecdc', burlap: '#a9875a', burlapD: '#7f6240', hair: '#1d1a1c',
  skinK: '#d9a578', skinC: '#ecc8a2', skinE: '#c98e5e', skinD: '#b07a50', bronze: '#b08a3a', steel: '#8d8f92',
};
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30,
  bounds: { x0: -64, x1: 64, z0: -62, z1: 42 },
  view: { yaw: 10, pitch: 40, dist: 40, target: [0, 1.5, 0] },
  light: { keyDir: [-0.78, 0.72, 0.42], key: '#fff0d4', keyIntensity: 3.1, fill: '#efe2cc', fillIntensity: 0.85, leak: '#9a6a44', sky: '#f6eedc', ground: '#c9b088' },
  lens: { haze: '#e6d7b4', focusBand: 0.34, ramp: 0.3, maxBlur: 14 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(4843);
const between = (a, b) => a + rnd() * (b - a);

// ---------------------------------------------------------------- the printed ground
const shore = [];   // land/water line (water lies right of it and behind it)
for (let z = 42; z >= -16; z -= 2) shore.push([12.2 + Math.sin(z * 0.21) * 0.5 + (z < 0 ? (-z) * 0.02 : 0), z]);
for (let k = 0; k <= 30; k++) { const u = k / 30, x = 12 - u * 76, z = -18 - 10 * Math.sin(Math.min(1, u * 2.5) * Math.PI / 2) + Math.sin(x * 0.2) * 0.8; shore.push([x, z]); }
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn, drifts, water, line }) => {
  washes([C.washA, C.washB, C.groundB, C.washB, C.washA]);
  water([[-64, -64], [64, -64], [64, 42], ...shore], { colors: [C.sea, C.seaD], rim: '#f2ead2', marks: 'ripples', flow: 0.12, foam: 'rgba(250,246,234,0.8)' });
  // the quay: a band of dressed stone along the harbour
  line(shore.slice(0, 30), 0.9, '#cbb488'); line(shore.slice(0, 30).map(([x, z]) => [x - 0.35, z]), 0.12, 'rgba(90,70,40,0.45)');
  // the palace precinct: limestone flags in courses
  const px0 = -32, px1 = 9, pz0 = -15, pz1 = 9;
  torn([[px0, pz0], [px1, pz0], [px1, pz1], [px0, pz1]], C.pave, 'rgba(255,248,230,0.55)');
  for (let z = pz0 + 0.1; z < pz1; z += 1.5) for (let x = px0 + ((Math.round(z * 2) % 2) ? 0.9 : 0) + 0.1; x < px1 - 0.2; x += 1.8) {
    g.fillStyle = P2.rgba(r() < 0.5 ? C.paveD : '#e6d2a6', 0.55); g.fillRect(X(x), Z(z), 1.7 * ppu, 1.4 * ppu);
  }
  // a processional strip of lapis tiles to the throne
  for (let z = -3; z < 9; z += 1.5) { g.fillStyle = P2.rgba(C.lapis, 0.5); g.fillRect(X(-3.2), Z(z), 2.4 * ppu, 1.3 * ppu); }
  // the street from the gate into the city, worn ruts and footprints
  torn([[-36, -3], [-28, -3], [-30, 30], [-40, 30]], P2.rgba('#cdb487', 0.85), 'rgba(250,240,220,0.4)');
  for (let k = 0; k < 160; k++) { const z = -2 + r() * 31, x = -33 + (z / 30) * -2.5 + (r() - 0.5) * 6;
    g.fillStyle = P2.rgba('#b39a6c', 0.4); g.beginPath(); g.ellipse(X(x), Z(z), 0.14 * ppu, 0.24 * ppu, 0.3, 0, 7); g.fill(); }
  // sand ripples outside the walls
  for (let k = 0; k < 1800; k++) {
    const x = -60 + r() * 72, z = -10 + r() * 50; if (x > px0 && x < px1 && z > pz0 && z < pz1) continue;
    const l = (0.6 + r() * 1.4) * ppu; g.strokeStyle = P2.rgba(k % 3 ? '#c2a878' : '#f2e6c8', 0.35); g.lineWidth = 0.08 * ppu;
    g.beginPath(); g.moveTo(X(x) - l / 2, Z(z)); g.quadraticCurveTo(X(x), Z(z) - 0.2 * ppu, X(x) + l / 2, Z(z)); g.stroke();
  }
  drifts((x, y) => { if (r() < 0.7) { g.strokeStyle = P2.rgba(r() < 0.5 ? C.palm : '#a8a05a', 0.6); g.lineWidth = 1.3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 2 + r() * 3, y - 4 - r() * 4); g.stroke(); }
    else { g.fillStyle = r() < 0.5 ? '#f4ecdc' : '#c9b8a0'; g.beginPath(); g.ellipse(x, y, 2, 1.4, r() * 3, 0, 7); g.fill(); } });
});

// ---------------------------------------------------------------- prints
const plain = (c) => (P) => { P.gradient(P2.shade(c, 0.08), P2.shade(c, -0.1), 0.5); P.felt(0.5); P.innerShade(P2.shade(c, -0.5), { alpha: 0.25, blurPx: 6 }); };
const lettered = (txt, { col = C.ink, size = 0.5, y = 0.5, x = 0.5, font = 'Georgia, serif', weight = 'bold' } = {}) => (P) => P.draw((g) => {
  const { box } = P; g.save(); g.translate(box.x0 + box.w * x, box.y0 + box.h * y); g.scale(1, -1);
  g.font = `${weight} ${size}px ${font}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
});
const stonePrint = (col, courses = 6) => (P) => {
  const { box } = P;
  P.gradient(P2.shade(col, 0.07), P2.shade(col, -0.08), 0.35); P.felt(0.5);
  P.draw((g) => { g.strokeStyle = P2.rgba(P2.shade(col, -0.35), 0.35); g.lineWidth = 0.035;
    for (let i = 1; i < courses; i++) { const y = box.y0 + box.h * i / courses; g.beginPath(); g.moveTo(box.x0, y); g.lineTo(box.x1, y); g.stroke();
      for (let x = box.x0 + (i % 2 ? 0.5 : 0); x < box.x1; x += 1.1) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y - box.h / courses); g.stroke(); } } });
  P.innerShade(P2.shade(col, -0.55), { alpha: 0.28, blurPx: 8 });
};
const palmPrint = (P) => {
  const { box } = P;
  P.fill(C.trunk);
  P.parts((g, ink) => {
    g.fillStyle = ink(C.trunk); g.beginPath(); g.moveTo(-0.22, 0); g.quadraticCurveTo(0.35, box.y1 * 0.45, 0.1, box.y1 * 0.78); g.lineTo(0.32, box.y1 * 0.78); g.quadraticCurveTo(0.6, box.y1 * 0.45, 0.22, 0); g.closePath(); g.fill();
    for (let i = 0; i < 9; i++) { const a = -0.5 + i * 0.52, L = 2.2 + (i % 3) * 0.35; g.fillStyle = ink([C.palm, C.palmB, '#4f6a30'][i % 3]);
      P2.fillLeaf(g, 0.22, box.y1 * 0.8, L, a, 0.28); }
  });
  P.marks('tick', { color: P2.shade(C.trunk, -0.35), alpha: 0.5, size: 0.06, region: { x0: -0.3, x1: 0.7, y0: 0, y1: box.y1 * 0.75, w: 1, h: box.y1 * 0.75 } });
  P.innerShade('#3b3020', { alpha: 0.3, blurPx: 6 });
};
const palmPts = (h) => P2.roughen(P2.fromDrawing((g) => {
  g.beginPath(); g.moveTo(-0.22, 0); g.quadraticCurveTo(0.35, h * 0.45, 0.1, h * 0.78); g.lineTo(0.32, h * 0.78); g.quadraticCurveTo(0.6, h * 0.45, 0.22, 0); g.closePath(); g.fill();
  for (let i = 0; i < 9; i++) P2.fillLeaf(g, 0.22, h * 0.8, 2.2 + (i % 3) * 0.35, -0.5 + i * 0.52, 0.28);
}, { w: 6, h: h + 2.8, name: 'palm' }), rnd);

// ---------------------------------------------------------------- figures: a front card + a profile card behind it (a T)
const FIG = [];
function figure(name, drawFront, { w = 2, h = 4.3, side = null, tag = null, tagW = 2.6, flip = false } = {}) {
  const g = new THREE.Group(); const T = 0.05; const body = new THREE.Group(); g.add(body);
  const mk = (piece, seed, { x = 0, z = 0, ry = 0 } = {}) => { const m = makeCard(piece[0], { paint: piece[1], paper: H.paper, thickness: T, edgeWidth: 0.035, pxPerUnit: 90, seed, back: 'mirror' }); m.position.set(x, 0, z); m.rotation.y = ry; body.add(m); return m; };
  const front = P2.drawnPiece(drawFront, { w, h, name });
  const fm = mk(front, 900 + FIG.length * 7); if (flip) fm.scale.x = -1;
  const sideCol = side || '#b9a27c';
  const sp = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(sideCol); D.rect(gg, -0.22, 0, 0.44, h * 0.66, 0.12); gg.fillStyle = ink(P2.shade(sideCol, 0.1)); D.ell(gg, 0, h * 0.72, 0.26, 0.32); }, { w: 0.8, h: h * 0.9, name: name + ' side' });
  mk(sp, 950 + FIG.length * 7, { z: -T - 0.36, ry: -Math.PI / 2 });
  if (tag) {
    const tagPts = P2.fromDrawing((gg) => { D.rect(gg, -0.04, 0, 0.08, 0.45); D.rect(gg, -tagW / 2, 0.4, tagW, 0.62, 0.1); }, { w: tagW + 0.2, h: 1.1, name: name + ' tag' });
    const tg = makeCard(tagPts, { paint: (P) => { plain('#f6ead0')(P); lettered(tag, { size: 0.42, y: 0.68, col: '#3a2412' })(P); }, paper: H.paper, thickness: 0.04, edgeWidth: 0.03, pxPerUnit: 120, seed: 980 + FIG.length, back: 'kraft', folds: [] });
    tg.position.set(0, h - 0.05, 0.06); body.add(tg);
  }
  g.userData.body = body; FIG.push(g); return g;
}
const eyes = (gg, ink, y, dx = 0.12, liner = false) => { gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -dx, y, 0.045, 0.055); D.ell(gg, dx, y, 0.045, 0.055); if (liner) { D.rect(gg, -dx - 0.09, y + 0.02, 0.12, 0.02); D.rect(gg, dx - 0.03, y + 0.02, 0.12, 0.02); } };
const mouth = (gg, ink, y, col = '#9a4a32', w = 0.14) => { gg.fillStyle = ink(col, 'print'); D.rect(gg, -w / 2, y, w, 0.035, 0.015); };

function drawKleo(gg, ink) {
  gg.fillStyle = ink(C.hair); D.rect(gg, -0.44, 2.62, 0.88, 0.92, 0.16);                                              // hair (bob), behind
  gg.fillStyle = ink(C.linen); D.poly(gg, [[-0.62, 0.12], [0.62, 0.12], [0.4, 2.62], [-0.4, 2.62]]);                    // long dress
  gg.fillStyle = ink(C.gold); D.ell(gg, -0.2, 0.08, 0.16, 0.08); D.ell(gg, 0.2, 0.08, 0.16, 0.08);                      // sandals
  gg.fillStyle = ink(C.skinK); D.rect(gg, -0.66, 1.62, 0.2, 0.95, 0.09); D.rect(gg, 0.46, 1.62, 0.2, 0.95, 0.09);       // arms
  D.ell(gg, -0.56, 1.6, 0.11, 0.11); D.ell(gg, 0.56, 1.6, 0.11, 0.11);
  gg.fillStyle = ink(C.rome, 'print'); D.rect(gg, -0.42, 1.68, 0.84, 0.12, 0.04); D.poly(gg, [[-0.06, 1.7], [0.06, 1.7], [0.1, 0.9], [-0.1, 0.9]]);   // sash
  gg.fillStyle = ink(C.gold); D.ell(gg, 0, 2.6, 0.5, 0.24);                                                              // collar
  gg.fillStyle = ink(C.lapis, 'print'); D.ell(gg, 0, 2.58, 0.4, 0.15); gg.fillStyle = ink(C.turq, 'print'); D.ell(gg, 0, 2.58, 0.28, 0.08);
  gg.fillStyle = ink(C.skinK); D.ell(gg, 0, 3.08, 0.32, 0.38);                                                          // head
  gg.fillStyle = ink(C.hair); D.rect(gg, -0.36, 3.24, 0.72, 0.28, 0.12);                                               // fringe
  gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -0.38, 3.38, 0.76, 0.07, 0.03); D.ell(gg, 0, 3.5, 0.06, 0.09);        // diadem + uraeus
  eyes(gg, ink, 3.06, 0.12, true); mouth(gg, ink, 2.86, '#b0403a', 0.12);
}
function drawCaesar(gg, ink) {
  gg.fillStyle = ink(C.romeD); D.poly(gg, [[-0.7, 2.72], [0.7, 2.72], [0.78, 0.95], [-0.78, 0.95]]);                    // cloak behind
  gg.fillStyle = ink(C.skinC); D.rect(gg, -0.36, 0.1, 0.26, 1.2, 0.08); D.rect(gg, 0.1, 0.1, 0.26, 1.2, 0.08);          // legs
  gg.fillStyle = ink('#6e4a2c'); D.rect(gg, -0.42, 0, 0.36, 0.2, 0.08); D.rect(gg, 0.06, 0, 0.36, 0.2, 0.08);          // sandals
  gg.fillStyle = ink('#efe8d8'); D.rect(gg, -0.56, 1.12, 1.12, 1.62, 0.2);                                              // tunic
  gg.fillStyle = ink('#7a5a36', 'print'); D.rect(gg, -0.56, 1.72, 1.12, 0.1);                                          // belt
  gg.fillStyle = ink(C.rome); D.poly(gg, [[0.0, 2.76], [0.64, 2.72], [0.74, 1.0], [0.3, 1.05], [0.18, 2.1]]);            // cloak drape on the left shoulder
  gg.fillStyle = ink(C.gold, 'print'); D.ell(gg, 0.42, 2.58, 0.08, 0.08);
  gg.fillStyle = ink(C.skinC); D.rect(gg, -0.78, 1.55, 0.22, 1.1, 0.1); D.ell(gg, -0.67, 1.52, 0.12, 0.12); D.ell(gg, 0.62, 1.4, 0.12, 0.12);   // arms, hands
  D.ell(gg, 0, 3.12, 0.34, 0.4);                                                                                       // head
  gg.fillStyle = ink('#8a7a66'); D.ell(gg, 0, 3.38, 0.34, 0.16);                                                       // short hair
  gg.fillStyle = ink('#5f7f34'); D.rect(gg, -0.4, 3.34, 0.8, 0.1, 0.04);                                              // laurel wreath
  gg.fillStyle = ink('#7c9a46', 'print'); for (let i = 0; i < 7; i++) D.ell(gg, -0.34 + i * 0.113, 3.42, 0.06, 0.035, i % 2 ? 0.5 : -0.5);
  eyes(gg, ink, 3.12); mouth(gg, ink, 2.9, '#8a4a36', 0.16);
}
function drawBruder(gg, ink) {
  gg.fillStyle = ink(C.skinE); D.rect(gg, -0.3, 0.1, 0.22, 0.95, 0.08); D.rect(gg, 0.08, 0.1, 0.22, 0.95, 0.08);       // legs
  gg.fillStyle = ink(C.gold); D.rect(gg, -0.36, 0, 0.3, 0.16, 0.06); D.rect(gg, 0.06, 0, 0.3, 0.16, 0.06);
  gg.fillStyle = ink(C.linen); D.poly(gg, [[-0.5, 0.95], [0.5, 0.95], [0.4, 1.62], [-0.4, 1.62]]);                    // kilt
  gg.fillStyle = ink(C.skinE); D.rect(gg, -0.4, 1.55, 0.8, 0.85, 0.14); D.rect(gg, -0.58, 1.45, 0.18, 0.85, 0.08); D.rect(gg, 0.4, 1.45, 0.18, 0.85, 0.08);
  gg.fillStyle = ink(C.gold); D.ell(gg, 0, 2.3, 0.42, 0.18);                                                           // collar
  gg.fillStyle = ink(C.lapis); D.poly(gg, [[-0.42, 2.5], [0.42, 2.5], [0.56, 1.95], [0.3, 1.95], [0.3, 2.5], [-0.3, 2.5], [-0.3, 1.95], [-0.56, 1.95]]);   // nemes lappets
  D.ell(gg, 0, 2.86, 0.42, 0.42);
  gg.fillStyle = ink(C.gold, 'print'); for (let i = 0; i < 5; i++) D.rect(gg, -0.42, 2.62 + i * 0.12, 0.84, 0.04);   // stripes
  gg.fillStyle = ink(C.skinE); D.ell(gg, 0, 2.74, 0.26, 0.3);                                                         // face
  gg.fillStyle = ink(C.gold); D.ell(gg, 0, 3.32, 0.06, 0.1);
  eyes(gg, ink, 2.76, 0.1, true); gg.fillStyle = ink('#5a2a1a', 'print'); D.poly(gg, [[-0.1, 2.58], [0.1, 2.58], [0.0, 2.62]]);   // a sulk
}
const drawBerater = (robe, beard = false) => (gg, ink) => {
  gg.fillStyle = ink(robe); D.poly(gg, [[-0.6, 0.05], [0.6, 0.05], [0.46, 2.72], [-0.46, 2.72]]);
  gg.fillStyle = ink(P2.shade(robe, 0.25), 'print'); D.rect(gg, -0.08, 0.05, 0.16, 2.6);
  gg.fillStyle = ink(C.skinE); D.rect(gg, -0.7, 1.7, 0.2, 0.9, 0.08); D.rect(gg, 0.5, 1.7, 0.2, 0.9, 0.08); D.ell(gg, -0.6, 1.68, 0.11, 0.11);
  gg.fillStyle = ink('#efe6cf'); D.rect(gg, 0.45, 1.45, 0.42, 0.24, 0.08);                                             // scroll
  gg.fillStyle = ink(C.skinE); D.ell(gg, 0, 3.08, 0.32, 0.38);
  if (beard) { gg.fillStyle = ink('#4a3a2a'); D.poly(gg, [[-0.22, 2.92], [0.22, 2.92], [0.08, 2.6], [-0.08, 2.6]]); }
  eyes(gg, ink, 3.12, 0.11); gg.fillStyle = ink('#3a2a1a', 'print'); D.rect(gg, -0.2, 3.2, 0.14, 0.03); D.rect(gg, 0.06, 3.2, 0.14, 0.03);   // frowning brows
};
function drawSoldat(gg, ink) {
  gg.fillStyle = ink('#7a5a36'); D.rect(gg, 0.62, 0, 0.09, 5.0);                                                       // spear shaft
  gg.fillStyle = ink(C.bronze); D.poly(gg, [[0.56, 4.95], [0.77, 4.95], [0.665, 5.5]]);                                // spear head
  gg.fillStyle = ink(C.skinD); D.rect(gg, -0.3, 0.1, 0.22, 1.05, 0.08); D.rect(gg, 0.08, 0.1, 0.22, 1.05, 0.08);
  gg.fillStyle = ink('#5e4430'); D.rect(gg, -0.36, 0, 0.3, 0.16, 0.06); D.rect(gg, 0.06, 0, 0.3, 0.16, 0.06);
  gg.fillStyle = ink(C.linen); D.poly(gg, [[-0.52, 1.05], [0.52, 1.05], [0.42, 1.75], [-0.42, 1.75]]);
  gg.fillStyle = ink('#9a6e40'); D.rect(gg, -0.46, 1.7, 0.92, 1.0, 0.14);                                              // leather corselet
  gg.fillStyle = ink(P2.shade('#9a6e40', -0.25), 'print'); for (let i = 0; i < 3; i++) D.rect(gg, -0.46, 1.85 + i * 0.3, 0.92, 0.05);
  gg.fillStyle = ink(C.skinD); D.rect(gg, 0.44, 1.75, 0.18, 0.85, 0.08); D.ell(gg, 0.62, 1.95, 0.11, 0.11);
  D.ell(gg, 0, 3.02, 0.3, 0.36);
  gg.fillStyle = ink(C.bronze); D.ell(gg, 0, 3.22, 0.36, 0.26); D.rect(gg, -0.38, 3.08, 0.76, 0.1, 0.03);              // helmet
  eyes(gg, ink, 3.0, 0.1); mouth(gg, ink, 2.82, '#5a2a1a', 0.16);
  gg.fillStyle = ink('#7a4a2a'); D.ell(gg, -0.5, 1.9, 0.42, 0.68);                                                     // oval shield
  gg.fillStyle = ink(C.ochre, 'print'); D.ell(gg, -0.5, 1.9, 0.3, 0.54); gg.fillStyle = ink('#7a4a2a', 'print'); D.ell(gg, -0.5, 1.9, 0.12, 0.12);
}
function drawRoemer(gg, ink) {
  gg.fillStyle = ink('#6e5038'); D.rect(gg, 0.66, 0, 0.08, 4.4); gg.fillStyle = ink(C.steel); D.poly(gg, [[0.62, 4.38], [0.78, 4.38], [0.7, 4.9]]);
  gg.fillStyle = ink(C.skinC); D.rect(gg, -0.3, 0.1, 0.22, 1.0, 0.08); D.rect(gg, 0.08, 0.1, 0.22, 1.0, 0.08);
  gg.fillStyle = ink('#5e4430'); D.rect(gg, -0.36, 0, 0.3, 0.18, 0.06); D.rect(gg, 0.06, 0, 0.3, 0.18, 0.06);
  gg.fillStyle = ink(C.rome); D.rect(gg, -0.5, 1.0, 1.0, 1.75, 0.16);
  gg.fillStyle = ink(C.steel); D.rect(gg, -0.48, 1.65, 0.96, 1.0, 0.12);                                              // lorica bands
  gg.fillStyle = ink('#6f7174', 'print'); for (let i = 0; i < 4; i++) D.rect(gg, -0.48, 1.75 + i * 0.22, 0.96, 0.05);
  gg.fillStyle = ink(C.skinC); D.ell(gg, 0, 3.02, 0.3, 0.36); D.rect(gg, 0.48, 1.7, 0.18, 0.8, 0.08);
  gg.fillStyle = ink(C.steel); D.ell(gg, 0, 3.22, 0.36, 0.24); gg.fillStyle = ink(C.rome); D.rect(gg, -0.3, 3.4, 0.6, 0.22, 0.1);   // helmet + crest
  eyes(gg, ink, 3.0, 0.1); mouth(gg, ink, 2.82, '#5a2a1a', 0.16);
  gg.fillStyle = ink(C.rome); D.rect(gg, -0.95, 0.9, 0.75, 1.55, 0.1);                                                // scutum
  gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -0.95, 1.62, 0.75, 0.07); D.rect(gg, -0.61, 0.95, 0.07, 1.45); D.ell(gg, -0.575, 1.66, 0.12, 0.12);
}
function drawDiener(gg, ink) {
  gg.fillStyle = ink(C.burlapD); D.ell(gg, 0.78, 3.2, 0.82, 0.98, 0.15);                                             // the big sack over his shoulder
  gg.fillStyle = ink(C.burlap); D.ell(gg, 0.76, 3.22, 0.74, 0.9, 0.15);
  gg.fillStyle = ink(C.burlapD); D.poly(gg, [[0.56, 4.0], [0.96, 4.0], [1.1, 4.5], [0.42, 4.5]]);                     // gathered neck
  gg.fillStyle = ink('#6a5030', 'print'); D.rect(gg, 0.5, 4.02, 0.52, 0.12, 0.04);                                     // rope tie
  gg.fillStyle = ink(C.burlapD, 'print'); for (let i = 0; i < 3; i++) D.rect(gg, 0.3 + i * 0.32, 2.7, 0.06, 0.9, 0.02); // seams
  gg.fillStyle = ink(C.skinD); D.rect(gg, -0.32, 0.1, 0.24, 1.15, 0.08); D.rect(gg, 0.08, 0.1, 0.24, 1.15, 0.08);
  gg.fillStyle = ink('#5e4430'); D.rect(gg, -0.38, 0, 0.32, 0.16, 0.06); D.rect(gg, 0.06, 0, 0.32, 0.16, 0.06);
  gg.fillStyle = ink('#cdb187'); D.poly(gg, [[-0.55, 1.1], [0.55, 1.1], [0.46, 2.75], [-0.46, 2.75]]);                 // tunic
  gg.fillStyle = ink('#8a6a44', 'print'); D.rect(gg, -0.5, 1.72, 1.0, 0.09);
  gg.fillStyle = ink(C.skinD); D.rect(gg, 0.4, 2.4, 0.2, 0.9, 0.08); D.rect(gg, -0.62, 1.7, 0.2, 0.95, 0.08);           // arm up to the sack
  D.ell(gg, -0.05, 3.0, 0.3, 0.36);
  gg.fillStyle = ink('#2a1e16'); D.ell(gg, -0.05, 3.22, 0.31, 0.16);
  eyes(gg, ink, 3.0, 0.1); mouth(gg, ink, 2.82, '#5a2a1a', 0.12);
}
// Kleopatra's head and hands alone (peeking out of the sack)
function drawKleoKopf(gg, ink) {
  gg.fillStyle = ink(C.hair); D.rect(gg, -0.44, 0.62, 0.88, 0.92, 0.16);
  gg.fillStyle = ink(C.linen); D.rect(gg, -0.5, 0.0, 1.0, 0.6, 0.2);                                                  // shoulders in the sack
  gg.fillStyle = ink(C.gold); D.ell(gg, 0, 0.6, 0.48, 0.2); gg.fillStyle = ink(C.lapis, 'print'); D.ell(gg, 0, 0.58, 0.36, 0.11);
  gg.fillStyle = ink(C.skinK); D.rect(gg, -0.12, 0.6, 0.24, 0.2); D.ell(gg, 0, 1.08, 0.32, 0.38);
  gg.fillStyle = ink(C.hair); D.rect(gg, -0.36, 1.24, 0.72, 0.28, 0.12);
  gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -0.38, 1.38, 0.76, 0.07, 0.03); D.ell(gg, 0, 1.5, 0.06, 0.09);
  gg.fillStyle = ink(C.skinK); D.ell(gg, -0.68, 0.62, 0.15, 0.13); D.ell(gg, 0.68, 0.62, 0.15, 0.13);                  // hands on the rim
  D.rect(gg, -0.78, 0.0, 0.2, 0.62, 0.08); D.rect(gg, 0.58, 0.0, 0.2, 0.62, 0.08);
  eyes(gg, ink, 1.06, 0.12, true); mouth(gg, ink, 0.86, '#b0403a', 0.12);
}

// a figure on its own hinge (a staged piece: hidden until its cue, then it pops up with a paper sound)
const ALL = [];
function stand(node, x, z, yaw, { h = 4.3, scale = 1, order = null } = {}) {
  const hd = H.popup(null, null, { node, height: h, x, z, yaw, scale, sight: false, ...(order != null ? { order } : {}) });
  hd.base = [x, z]; ALL.push(hd); return hd;
}
const kleo = (tag = null) => figure('Kleopatra', drawKleo, { h: 3.7, side: C.linen, tag: tag ? 'Kleopatra' : null, tagW: 2.9 });
const caesar = (tag = null) => figure('Caesar', drawCaesar, { h: 3.8, side: '#e8e0d0', tag: tag ? 'Caesar' : null, tagW: 2.2 });
const bruder = (tag = null) => figure('Bruder', drawBruder, { h: 3.45, side: C.skinE, tag: tag ? 'kleiner Bruder' : null, tagW: 3.2 });
const soldat = () => figure('Soldat', drawSoldat, { w: 2.2, h: 5.6, side: '#9a6e40' });
const roemer = () => figure('Roemer', drawRoemer, { w: 2.2, h: 5.0, side: C.rome });

// ---------------------------------------------------------------- props
function sackNode({ open = false } = {}) {   // a burlap sack for bedding, tied at the neck (or open, its mouth folded down)
  const g = new THREE.Group();
  const pts = P2.roughen(P2.fromDrawing((gg) => { D.ell(gg, 0, 1.05, 0.95, 1.05); D.rect(gg, -0.85, 0, 1.7, 1.0, 0.3);
    if (!open) { D.poly(gg, [[-0.32, 1.9], [0.32, 1.9], [0.18, 2.2], [0.45, 2.55], [-0.45, 2.55], [-0.18, 2.2]]); } }, { w: 2.2, h: 2.7, name: 'sack' }), rnd, { amp: 0.03 });
  const paint = (P) => { P.gradient(P2.shade(C.burlap, 0.1), P2.shade(C.burlap, -0.12), 0.4); P.felt(0.8);
    P.marks('hatch', { color: P2.shade(C.burlap, -0.35), alpha: 0.35, size: 0.03, angle: 0.02 }); P.marks('hatch', { color: P2.shade(C.burlap, -0.3), alpha: 0.25, size: 0.03, angle: 1.55 });
    P.draw((gg) => { gg.fillStyle = '#5e4430'; if (!open) gg.fillRect(-0.3, 1.88, 0.6, 0.12); else { gg.fillRect(-0.9, 1.6, 1.8, 0.1); } });
    lettered('Bettdecken', { size: 0.26, y: 0.3, col: 'rgba(70,50,30,0.65)', font: 'Georgia, serif', weight: 'italic bold' })(P);
    P.innerShade(P2.shade(C.burlap, -0.6), { alpha: 0.35, blurPx: 8 }); };
  const front = makeCard(pts, { paint, paper: H.paper, thickness: 0.06, edgeWidth: 0.04, pxPerUnit: 90, seed: 61 + (open ? 1 : 0), back: 'kraft' });
  front.position.z = 0.4; g.add(front);
  const back = makeCard(P2.fromDrawing((gg) => { D.ell(gg, 0, 1.1, 0.92, 1.1); D.rect(gg, -0.85, 0, 1.7, 1.0, 0.3); }, { w: 2.2, h: 2.4, name: 'sack back' }), { paint: plain(P2.shade(C.burlap, -0.2)), paper: H.paper, thickness: 0.06, edgeWidth: 0.04, pxPerUnit: 60, seed: 63, back: 'kraft' });
  back.position.z = -0.4; g.add(back);
  const inner = new THREE.Group(); g.add(inner); g.userData.inner = inner;   // what hides inside (between the two)
  return g;
}
const throneNode = () => {
  const g = new THREE.Group();
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -1.3, 0, 2.6, 0.5, 0.05); D.rect(gg, -1.0, 0.5, 2.0, 2.0, 0.1); D.rect(gg, -1.2, 1.3, 0.3, 1.1, 0.08); D.rect(gg, 0.9, 1.3, 0.3, 1.1, 0.08);
    D.ell(gg, 0, 2.6, 0.95, 0.75); D.ell(gg, 0, 3.55, 0.3, 0.3); }, { w: 3, h: 4, name: 'throne' });
  g.add(makeCard(pts, { paint: (P) => { P.gradient(C.goldL, '#b8902e', 0.4); P.felt(0.3);
      P.layer((gg) => { gg.fillRect(-0.75, 0.7, 1.5, 1.5); }, C.lapis, { lip: 0.8 });
      P.layer((gg) => { gg.beginPath(); gg.ellipse(0, 2.6, 0.65, 0.5, 0, 0, 7); gg.fill(); }, C.rome, { lip: 0.8 });
      P.marks('scale', { color: '#fff1c0', alpha: 0.35, size: 0.08, density: 0.5 });
      P.layer((gg) => { gg.beginPath(); gg.ellipse(0, 3.55, 0.18, 0.18, 0, 0, 7); gg.fill(); }, '#f6e08a', { lip: 1 });
      P.innerShade('#6e5020', { alpha: 0.35, blurPx: 8 }); }, paper: H.paper, thickness: 0.07, edgeWidth: 0.04, pxPerUnit: 70, seed: 71, back: 'kraft' }));
  return g;
};
function signCard(lines, { w = 4.6, h = 1.8, post = 1.4, col = '#f4e6c4', ink = '#3a2412', size = 0.58, accent = null } = {}) {
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.rect(gg, -w / 2, post, w, h, 0.16); }, { w: w + 0.3, h: post + h + 0.2, name: 'sign ' + lines[0] });
  return [pts, (P) => { plain('#8a6440')(P); P.layer((gg) => { gg.beginPath(); gg.roundRect(-w / 2 + 0.08, post + 0.08, w - 0.16, h - 0.16, 0.12); gg.fill(); }, col, { lip: 1, shadow: 1 });
    if (accent) P.layer((gg) => { gg.fillRect(-w / 2 + 0.25, post + 0.22, w - 0.5, 0.08); }, accent, { lip: 0.4 });
    lines.forEach((t, i) => lettered(t, { size, y: (post + h * (1 - (i + 1) / (lines.length + 1)) + 0.05) / (post + h + 0.2), col: ink })(P)); }];
}
const glyphPts = (ch, size, name, lift = 0) => P2.roughen(P2.fromDrawing((gg) => { gg.save(); gg.translate(0, lift); gg.scale(1, -1); gg.font = `900 ${size}px Georgia, serif`; gg.textAlign = 'center'; gg.textBaseline = 'alphabetic'; gg.fillText(ch, 0, 0); gg.restore(); D.rect(gg, -0.07, 0, 0.14, lift + size * 0.62); }, { w: size * 0.9, h: size * 0.85 + lift, name }), rnd, { amp: 0.02 });
const glyphPaint = (ch, size, col, lift = 0) => (P) => { plain(col)(P); P.draw((gg) => { gg.save(); gg.translate(0, lift); gg.scale(1, -1); gg.font = `900 ${size}px Georgia, serif`; gg.textAlign = 'center'; gg.textBaseline = 'alphabetic'; gg.fillStyle = P2.shade(col, 0.12); gg.fillText(ch, -0.04, -0.06); gg.restore(); }); P.innerShade(P2.shade(col, -0.5), { alpha: 0.3, blurPx: 6 }); };

// a round cream placard on a paper stick with one big printed sign (! or ?), readable at phone size
const discPts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + 0.3); D.ell(g, 0, lift + r, r, r); }, { w: 2 * r + 0.2, h: lift + 2 * r + 0.1, name });
const discPaint = (ch, r, lift, col) => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { g.save(); g.translate(0, lift + r); g.scale(1, -1); g.font = `900 ${r * 1.55}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(ch, 0, r * 0.1); g.restore(); });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// ---------------------------------------------------------------- the world (stands before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
// the palace: limestone facade with painted columns, a cornice and a frieze, flat roof
const PAL = { x: -2, z: -7.5 };
add(H.popup(null, null, { node: boxFold({ w: 16, d: 5, wallH: 6.2, roofH: 0.5, paper: H.paper, seed: 31, print: H.cardOpts(PAL.x, PAL.z), paints: {
  front: (P) => { stonePrint(C.stone, 7)(P);
    P.layer((g) => { g.fillRect(-8, 5.2, 16, 0.6); }, C.ochre, { lip: 0.8 }); P.layer((g) => { for (let i = 0; i < 16; i++) g.fillRect(-7.8 + i, 5.32, 0.5, 0.34); }, C.lapis, { lip: 0.4 });
    P.layer((g) => { for (const x of [-6.5, -4.5, -2.5, 2.5, 4.5, 6.5]) g.fillRect(x - 0.36, 0, 0.72, 5.1); }, '#f4ead2', { lip: 0.9, shadow: 1 });
    P.layer((g) => { for (const x of [-6.5, -4.5, -2.5, 2.5, 4.5, 6.5]) { g.fillRect(x - 0.5, 4.75, 1.0, 0.38); } }, C.gold, { lip: 0.6 });
    P.layer((g) => { g.beginPath(); g.moveTo(-1.6, 0); g.lineTo(-1.6, 3.9); g.quadraticCurveTo(0, 4.7, 1.6, 3.9); g.lineTo(1.6, 0); g.closePath(); g.fill(); }, '#4a3424', { lip: 1, shadow: 1 }); },
  gable: stonePrint(C.stoneB, 7), roof: plain('#cdb68a') } }), height: 6.7, x: PAL.x, z: PAL.z, yaw: 0, self: false }));
// two obelisks before the palace, palms around
const obeliskPts = P2.fromDrawing((g) => { D.poly(g, [[-0.5, 0], [0.5, 0], [0.32, 6.2], [0, 6.9], [-0.32, 6.2]]); }, { w: 1.2, h: 7, name: 'obelisk' });
const obeliskPaint = (P) => { P.gradient('#e9c98c', '#c9a462', 0.5); P.felt(0.5); P.marks('tick', { color: '#7a5a30', alpha: 0.55, size: 0.05, density: 0.6 }); P.layer((g) => { g.beginPath(); g.moveTo(-0.32, 6.2); g.lineTo(0, 6.9); g.lineTo(0.32, 6.2); g.closePath(); g.fill(); }, C.gold, { lip: 1 }); P.innerShade('#6e5020', { alpha: 0.3, blurPx: 6 }); };
for (const x of [-9.8, 5.8]) add(H.popup(obeliskPts, obeliskPaint, { x, z: -3.2, yaw: 0.1 }));
function palm(x, z, s = 1, yaw = null) { add(H.popup(palmPts(between(4.5, 6)), palmPrint, { x, z, scale: s, cross: true, sway: 0.5, res: 0.7, ...(yaw != null ? { yaw } : {}) })); }
for (const [x, z, s] of [[-13, -9, 1.1], [9.5, -9, 1.0], [-15, 3, 0.95], [-27, -12, 1.1], [16, -22, 1.0], [-40, 2, 1.0], [-46, 12, 1.1], [-22, 28, 1.0], [-6, 34, 1.2], [14, 32, 1.1], [-31, 34, 1.0]]) palm(x, z, s);
// the throne on its dais, braziers that glow at dusk
const DAIS = { x: -2, z: -2.2 };
add(H.popup(P2.shape.rect(5.6, 0.7), (P) => { stonePrint(C.stoneB, 2)(P); P.layer((g) => { g.fillRect(-2.8, 0.5, 5.6, 0.12); }, C.gold, { lip: 0.4 }); }, { x: DAIS.x, z: DAIS.z + 0.6, yaw: 0 }));
const brazierPts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, 1.6); D.poly(g, [[-0.6, 1.55], [0.6, 1.55], [0.4, 2.0], [-0.4, 2.0]]); D.ell(g, 0, 2.25, 0.36, 0.42); }, { w: 1.4, h: 2.8, name: 'brazier' });
const brazierPaint = (P) => { plain(C.bronze)(P); P.layer((g) => { g.beginPath(); g.ellipse(0, 2.25, 0.36, 0.42, 0, 0, 7); g.fill(); }, '#f0a040', { lip: 1, shadow: 0 }); P.layer((g) => { g.beginPath(); g.ellipse(0, 2.18, 0.2, 0.25, 0, 0, 7); g.fill(); }, '#ffe08a', { lip: 0.4, shadow: 0 }); };
for (const [x, z] of [[-6.2, -0.8], [2.2, -0.8], [-22.5, 1.6], [-27.5, 1.6]]) { add(H.popup(brazierPts, brazierPaint, { x, z, yaw: 0.1 })); H.lamp(x, 2.4, z, 1.2, 9); }

// the pylon gate of the palace (west side), the wall
const GATE = { x: -25, z: -1 };
const pylonPts = P2.fromDrawing((g) => { D.poly(g, [[-2.0, 0], [2.0, 0], [1.6, 7.0], [-1.6, 7.0]]); D.rect(g, -1.75, 7.0, 3.5, 0.35); }, { w: 4.2, h: 7.5, name: 'pylon' });
const pylonPaint = (P) => { stonePrint('#e6cf9e', 8)(P); P.layer((g) => { g.beginPath(); g.moveTo(-1.2, 1.2); g.lineTo(1.2, 1.2); g.lineTo(1.0, 5.6); g.lineTo(-1.0, 5.6); g.closePath(); g.fill(); }, '#d9bd84', { lip: 0.7 });
  P.layer((g) => { for (let i = 0; i < 3; i++) g.fillRect(-0.9 + i * 0.7, 2.2, 0.42, 2.6); }, C.rome, { lip: 0.5 }); P.layer((g) => { g.fillRect(-1.75, 6.75, 3.5, 0.25); }, C.lapis, { lip: 0.4 }); };
add(H.popup(pylonPts, pylonPaint, { x: GATE.x - 3.4, z: GATE.z, yaw: 0.35 }));
add(H.popup(pylonPts, pylonPaint, { x: GATE.x + 3.4, z: GATE.z - 2.4, yaw: 0.35 }));
const lintelPts = P2.fromDrawing((g) => { D.rect(g, -1.5, 0, 0.5, 5.2); D.rect(g, 1.0, 0, 0.5, 5.2); D.rect(g, -1.8, 5.0, 3.6, 0.8, 0.05); }, { w: 3.8, h: 6, name: 'gate frame' });
add(H.popup(lintelPts, (P) => { stonePrint('#e9d4a6', 6)(P); P.layer((g) => { g.beginPath(); g.ellipse(0, 5.4, 0.3, 0.26, 0, 0, 7); g.fill(); g.fillRect(-1.4, 5.32, 2.8, 0.14); }, C.gold, { lip: 0.6 }); }, { x: GATE.x, z: GATE.z - 1.2, yaw: 0.35 }));
for (const [x, z, w] of [[-34, -10, 12], [-12, -15.5, 10]]) add(H.popup(P2.shape.rect(w, 3.2), stonePrint('#dcc596', 4), { x, z, yaw: 0.35 * (x < -20 ? 1 : 0) }));

// the city: flat-roofed whitewashed houses along the street, a market awning, jars
function house(x, z, { w = 4.4, d = 3.4, wallH = 3.4, col = C.lime, yaw = 0.3, seed = 1, awn = null } = {}) {
  add(H.popup(null, null, { node: boxFold({ w, d, wallH, roofH: 0.25, paper: H.paper, seed, print: H.cardOpts(x, z, 1, null, 0.8), paints: {
    front: (P) => { plain(col)(P); P.felt(0.6);
      P.layer((g) => { g.fillRect(-w * 0.14, 0, w * 0.28, wallH * 0.6); }, '#5a3e28', { lip: 0.9 });
      P.layer((g) => { for (const fx of [-0.33, 0.33]) g.fillRect(w * fx - 0.25, wallH * 0.62, 0.5, 0.5); }, '#3a2a1e', { lip: 0.6 });
      if (awn) P.layer((g) => { g.fillRect(-w / 2, wallH * 0.78, w, 0.3); }, awn, { lip: 0.5 }); },
    gable: plain(P2.shade(col, -0.06)), roof: plain(P2.shade(col, -0.12)) } }), height: wallH, x, z, yaw, self: false }));
}
let hs = 300;
for (const [x, z, col, awn] of [[-44, 4, C.lime, null], [-43, 11, '#ead2a0', C.turq], [-44, 18, C.lime, C.rome], [-42, 25, '#e6c690', null],
  [-25, 15, '#ead2a0', null], [-24, 22, C.lime, C.ochre], [-26, 29, '#e8d8b8', null], [-50, 30, C.lime, null], [-54, 8, '#ead2a0', null]])
  house(x, z, { col, awn, w: between(4, 5.4), d: between(3, 4), wallH: between(3, 4.2), yaw: x < -35 ? 0.9 : -0.15, seed: hs++ });
const jarPts = P2.fromDrawing((g) => { D.ell(g, 0, 0.6, 0.42, 0.55); D.rect(g, -0.18, 1.0, 0.36, 0.3); D.rect(g, -0.26, 1.24, 0.52, 0.1); }, { w: 1, h: 1.4, name: 'jar' });
for (const [x, z] of [[-27.5, 11.5], [-28.2, 12.3], [-39.5, 15], [-38.8, 16], [-27.8, 19]]) add(H.popup(jarPts, (P) => { plain('#b8693e')(P); P.marks('stripe', { color: '#f1e3c6', alpha: 0.5, size: 0.08, density: 0.4 }); }, { x, z }));

// the harbour: the Pharos far out, moored boats, Roman galleys (staged: they sail in)
const pharosPts = P2.fromDrawing((g) => { D.rect(g, -2.4, 0, 4.8, 7.5, 0.1); D.rect(g, -1.6, 7.4, 3.2, 5.0, 0.1); D.rect(g, -1.0, 12.3, 2.0, 3.0, 0.1); D.ell(g, 0, 16.0, 0.9, 1.1); }, { w: 5, h: 17.4, name: 'pharos' });
add(H.popup(pharosPts, (P) => { stonePrint('#efe2c4', 10)(P); P.layer((g) => { g.fillRect(-2.4, 7.2, 4.8, 0.3); g.fillRect(-1.6, 12.1, 3.2, 0.3); }, C.ochre, { lip: 0.6 });
  P.layer((g) => { g.beginPath(); g.ellipse(0, 16.0, 0.9, 1.1, 0, 0, 7); g.fill(); }, '#f6a23a', { lip: 1, shadow: 0 }); P.layer((g) => { g.beginPath(); g.ellipse(0, 15.8, 0.5, 0.6, 0, 0, 7); g.fill(); }, '#ffe7a0', { lip: 0.4, shadow: 0 }); },
  { x: 34, z: -44, yaw: -0.25, res: 0.6 }));
H.lamp(34, 16, -44, 2.5, 30);
const galleyPts = (L) => P2.fromDrawing((g) => { D.poly(g, [[-L / 2, 0.9], [-L / 2 + 0.8, 0], [L / 2 - 0.6, 0], [L / 2 + 0.6, 0.35], [L / 2, 0.9], [L / 2 + 0.4, 1.9], [L / 2 - 0.3, 1.2], [-L / 2 + 0.4, 1.2], [-L / 2 - 0.2, 2.2]]);
  D.rect(g, -0.1, 1.1, 0.2, 5.4); D.rect(g, -2.0, 2.4, 4.0, 3.4, 0.08); }, { w: L + 1.8, h: 6.8, name: 'galley' });
const galleyPaint = (L) => (P) => { P.gradient('#7a5434', '#4e3422', 0.5); P.felt(0.5);
  P.draw((g) => { g.strokeStyle = 'rgba(240,226,196,0.85)'; g.lineWidth = 0.06; for (let i = 0; i < 12; i++) { const x = -L / 2 + 1.2 + i * (L - 2) / 11; g.beginPath(); g.moveTo(x, 0.62); g.lineTo(x - 0.5, -0.05); g.stroke(); } });
  P.layer((g) => { g.fillRect(-L / 2 + 0.5, 0.75, L - 1.0, 0.16); }, C.ochre, { lip: 0.4 });
  P.layer((g) => { g.fillRect(-2.0, 2.4, 4.0, 3.4); }, C.rome, { lip: 1, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.moveTo(-0.7, 4.6); g.quadraticCurveTo(0, 5.3, 0.7, 4.6); g.lineTo(0.35, 4.2); g.lineTo(0, 4.55); g.lineTo(-0.35, 4.2); g.closePath(); g.fill(); g.fillRect(-0.12, 3.3, 0.24, 1.0); }, C.goldL, { lip: 0.6 });
  lettered('SPQR', { size: 0.55, y: 0.47, col: '#f4dc8a' })(P); P.innerShade('#2a1a10', { alpha: 0.35, blurPx: 8 }); };
const SHIPS = [[19.5, -9, 9, 0.0], [25, -15, 8, 0.25], [16.5, -17, 7, 0.45]].map(([x, z, L, dl]) => { const hd = H.popup(galleyPts(L), galleyPaint(L), { x, z, yaw: -0.35, res: 0.9 }); hd.base = [x, z]; hd.dl = dl; ALL.push(hd); return hd; });
const fishPts = P2.fromDrawing((g) => { D.poly(g, [[-1.8, 0.6], [-1.3, 0], [1.4, 0], [1.9, 0.6]]); D.rect(g, -0.06, 0.5, 0.12, 2.6); D.poly(g, [[0.05, 3.0], [1.4, 1.0], [0.05, 0.9]]); }, { w: 4, h: 3.2, name: 'felucca' });
for (const [x, z] of [[15.5, 6], [14.8, 22], [40, -20]]) add(H.popup(fishPts, (P) => { plain('#8a6440')(P); P.layer((g) => { g.beginPath(); g.moveTo(0.05, 3.0); g.lineTo(1.4, 1.0); g.lineTo(0.05, 0.9); g.closePath(); g.fill(); }, '#f1e6cc', { lip: 1 }); }, { x, z, yaw: -0.3 }));

// ---------------------------------------------------------------- the staged cast, scene by scene
// 1 hook: Kleopatra peeks out of the sack, Caesar in front of her (courtyard before the throne)
const sackA = sackNode({ open: true }); const kopfA = (() => { const [pts, paint] = P2.drawnPiece(drawKleoKopf, { w: 1.9, h: 1.8, name: 'kopf' }); const m = makeCard(pts, { paint, paper: H.paper, thickness: 0.05, edgeWidth: 0.035, pxPerUnit: 90, seed: 801, back: 'mirror' }); sackA.userData.inner.add(m); return m; })();
const H_sackA = stand(sackA, -3.3, 3.0, 0.15, { h: 2.6 });
const H_caesarA = stand(caesar(true), -0.7, 3.7, 0.05);
const H_thronA = stand(throneNode(), DAIS.x, DAIS.z, 0.05, { h: 4 });
// 2 bruder: at the gate, Kleopatra is thrown out by her little brother and his advisers; the gate doors shut
const H_kleoB = stand(kleo(true), GATE.x - 1.1, GATE.z + 3.4, 0.5);
const H_bruderB = stand(bruder(true), GATE.x + 1.1, GATE.z + 1.7, 0.45, { scale: 0.85 });
const H_berater1 = stand(figure('Berater', drawBerater('#7a3b2e', true), { h: 3.7, side: '#7a3b2e' }), GATE.x - 0.5, GATE.z - 0.5, 0.45);
const H_berater2 = stand(figure('Berater', drawBerater('#4f5d3a'), { h: 3.7, side: '#4f5d3a' }), GATE.x + 2.3, GATE.z - 0.6, 0.45);
const doorPts = P2.shape.rect(2.5, 5.0);
const H_door = (() => { const hd = H.popup(doorPts, (P) => { P.gradient('#8a6236', '#5e4024', 0.5); P.felt(0.5); P.marks('rivet', { color: C.goldL, alpha: 0.8, size: 0.12 }); P.layer((g) => { g.fillRect(-0.06, 0, 0.12, 5); }, '#3a2616', { lip: 0.4 }); }, { x: GATE.x - 0.1, z: GATE.z - 1.4, yaw: 0.35 }); ALL.push(hd); return hd; })();
// 3 flucht: she runs down the street into the city
const H_kleoF = stand(kleo(), -31, 6, 0.75);
// 4 caesar: the Roman galleys sail into the harbour, Caesar on the quay, the eagle standard
const H_caesarB = stand(caesar(true), 11.4, -3.2, -0.3);
const aquilaPts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, 5.6); D.rect(g, -0.9, 3.2, 1.8, 1.4, 0.06); D.poly(g, [[-1.1, 5.5], [0, 5.1], [1.1, 5.5], [0.4, 5.9], [0, 6.4], [-0.4, 5.9]]); }, { w: 2.4, h: 6.5, name: 'aquila' });
const H_aquila = (() => { const hd = H.popup(aquilaPts, (P) => { plain('#7a5a36')(P); P.layer((g) => { g.fillRect(-0.9, 3.2, 1.8, 1.4); }, C.rome, { lip: 0.8, shadow: 1 }); lettered('SPQR', { size: 0.5, y: 0.6, col: '#f4dc8a' })(P);
  P.layer((g) => { g.beginPath(); g.moveTo(-1.1, 5.5); g.lineTo(0, 5.1); g.lineTo(1.1, 5.5); g.lineTo(0.4, 5.9); g.lineTo(0, 6.4); g.lineTo(-0.4, 5.9); g.closePath(); g.fill(); }, C.goldL, { lip: 1 }); }, { x: 9.8, z: -3.9, yaw: -0.3 }); ALL.push(hd); return hd; })();
// 5 einzug: Caesar walks into her palace with legionaries; Roman banners unroll on the facade
const H_caesarC = stand(caesar(), -1.2, 6.0, -0.3);
const H_roemer1 = stand(roemer(), -4.0, 7.6, -0.3);
const H_roemer2 = stand(roemer(), -3.5, 4.5, -0.3);
const bannerPts = P2.fromDrawing((g) => { D.rect(g, -0.9, 0.5, 1.8, 3.0); D.poly(g, [[-0.9, 0.5], [0, 0.0], [0.9, 0.5]]); D.rect(g, -1.1, 3.3, 2.2, 0.15); }, { w: 2.6, h: 4.2, name: 'banner' });
const bannerPaint = (P) => { P.gradient(C.rome, C.romeD, 0.5); P.felt(0.6); P.layer((g) => { g.beginPath(); g.moveTo(-0.5, 2.3); g.quadraticCurveTo(0, 2.9, 0.5, 2.3); g.lineTo(0, 1.5); g.closePath(); g.fill(); }, C.goldL, { lip: 0.6 }); lettered('SPQR', { size: 0.42, y: 0.32, col: '#f4dc8a' })(P); };
const H_ban1 = (() => { const hd = H.popup(bannerPts, bannerPaint, { x: 0.2, z: -4.7, yaw: 0 }); ALL.push(hd); return hd; })();
const H_ban2 = (() => { const hd = H.popup(bannerPts, bannerPaint, { x: 3.2, z: -4.7, yaw: 0 }); ALL.push(hd); return hd; })();
// 6 thron: Caesar in the middle, the brother and Kleopatra at his sides; the throne pops up behind
const H_caesarD = stand(caesar(), -2.0, 1.0, 0.0);
const H_bruderD = stand(bruder(), -4.3, 1.6, 0.1, { scale: 0.85 });
const H_kleoD = stand(kleo(), 0.3, 1.6, -0.08);
const kronePts = P2.fromDrawing((g) => { D.poly(g, [[-1.0, 0], [1.0, 0], [1.15, 1.2], [0.6, 0.6], [0.3, 1.4], [0, 0.7], [-0.3, 1.4], [-0.6, 0.6], [-1.15, 1.2]].map(([x, y]) => [x, y + 4.2])); D.rect(g, -0.07, 0, 0.14, 4.3); }, { w: 2.8, h: 5.9, name: 'krone' });
const H_krone = (() => { const hd = H.popup(kronePts, (P) => { P.gradient(C.goldL, '#b8902e', 0.4); P.felt(0.3); P.marks('dot', { color: '#fff1c0', alpha: 0.6, size: 0.1, density: 0.4 }); P.layer((g) => { g.beginPath(); g.ellipse(0, 4.75, 0.16, 0.16, 0, 0, 7); g.fill(); }, C.rome, { lip: 1 }); P.innerShade('#6e5020', { alpha: 0.3, blurPx: 6 }); }, { x: DAIS.x, z: DAIS.z - 0.3, yaw: 0.02, scale: 1.0 }); ALL.push(hd); return hd; })();
// 7 soldaten / 8 sehen: the city full of the brother's spearmen; Kleopatra hides behind a house corner
const SOLD = [[-34.5, 10.0], [-32.4, 11.2], [-36.3, 12.4], [-31.0, 13.6], [-34.0, 14.8], [-30.0, 9.0]].map(([x, z], i) => stand(soldat(), x, z, 0.45 + (i % 2) * 0.1, { h: 5.6 }));
const H_kleoS = stand(kleo(), -28.6, 17.2, 0.25);
const H_mauer = (() => { const hd = H.popup(P2.roughen(P2.shape.rect(3.4, 2.5), rnd, { amp: 0.04 }), stonePrint('#e2cc9c', 3), { x: -28.4, z: 18.2, yaw: 0.25 }); ALL.push(hd); return hd; })();
const SOLD2 = [[-30.8, 19.2], [-33.4, 20.0]].map(([x, z]) => stand(soldat(), x, z, 0.35, { h: 5.6 }));
// 9 boot: at dusk she slips across the harbour in a small rowing boat, the servant at the oars
const bootPts = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink('#6e4a2c'); D.poly(gg, [[-2.4, 0.9], [-1.8, 0], [1.8, 0], [2.5, 1.0], [1.6, 0.75], [-1.6, 0.75]]);
  gg.fillStyle = ink(C.ochre, 'print'); D.rect(gg, -1.9, 0.55, 3.8, 0.1);
  // the servant standing at the stern with the oar
  gg.fillStyle = ink('#cdb187'); D.rect(gg, -1.75, 0.7, 0.62, 1.5, 0.12); gg.fillStyle = ink(C.skinD); D.ell(gg, -1.44, 2.5, 0.25, 0.3);
  gg.fillStyle = ink('#2a1e16'); D.ell(gg, -1.44, 2.68, 0.26, 0.13);
  gg.fillStyle = ink('#7a5a36'); D.poly(gg, [[-1.0, 2.0], [-0.9, 2.1], [-2.6, -0.4], [-2.75, -0.3]]);
  // Kleopatra sitting wrapped in a dark cloak
  gg.fillStyle = ink('#3a3450'); D.poly(gg, [[0.0, 0.7], [1.2, 0.7], [1.0, 1.9], [0.2, 1.9]]); D.ell(gg, 0.6, 2.05, 0.38, 0.42);
  gg.fillStyle = ink(C.skinK); D.ell(gg, 0.68, 2.0, 0.22, 0.26); gg.fillStyle = ink(C.hair, 'print'); D.rect(gg, 0.46, 2.1, 0.44, 0.12, 0.05);
  gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, 0.6, 2.0, 0.035, 0.04); D.ell(gg, 0.78, 2.0, 0.035, 0.04);
  // a lantern on a pole at the bow
  gg.fillStyle = ink('#5e4430'); D.rect(gg, 1.85, 0.8, 0.08, 1.6); gg.fillStyle = ink('#ffcf6a'); D.ell(gg, 1.9, 2.45, 0.2, 0.24);
}, { w: 6.0, h: 3.2, name: 'boot' });
const H_boot = (() => { const hd = H.popup(bootPts[0], bootPts[1], { x: 22, z: 13, yaw: -0.2, res: 1.4 }); hd.base = [22, 13]; ALL.push(hd); return hd; })();
// 10 diener: at the gate at night the servant carries the sack past the guards
const H_diener = stand(figure('Diener', drawDiener, { w: 3.4, h: 4.6, side: '#cdb187' }), -22.0, 5.0, 0.5, { h: 4.6 });
const WACHE = [[-26.2, 2.0], [-22.4, 1.2]].map(([x, z]) => stand(soldat(), x, z, 0.4, { h: 5.6 }));
// 11 raus / 12 beeindruckt: before Caesar the sack opens and she climbs out; Caesar is amazed and steps to her side
const sackE = sackNode({ open: true }); const kleoE = kleo(); sackE.userData.inner.add(kleoE); kleoE.position.y = -3.8;
const H_sackE = stand(sackE, -3.4, 2.2, 0.1, { h: 2.6 });
const H_caesarE = stand(caesar(), 0.4, 3.0, -0.1);
const H_wow = (() => { const hd = H.popup(discPts(1.0, 3.7, 'bang'), discPaint('!', 1.0, 3.7, '#b8392e'), { x: 0.1, z: 2.75, yaw: -0.1 }); hd.base = [0.1, 2.75]; ALL.push(hd); return hd; })();
// 13-16 the fact check (on the sand south of the palace): the famous carpet, "erst viel spaeter erfunden", a red X, the sack
const FAKT = { x: -14, z: 24 };
const carpetPts = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink('#5e4430'); D.rect(gg, -2.6, 0, 0.16, 1.0); D.rect(gg, 2.44, 0, 0.16, 1.0);
  gg.fillStyle = ink('#9e2f2a'); D.rect(gg, -3.0, 0.8, 6.0, 1.3, 0.6);                                                 // the rolled carpet
  gg.fillStyle = ink(C.goldL, 'print'); for (let i = 0; i < 7; i++) D.rect(gg, -2.6 + i * 0.85, 0.82, 0.12, 1.26);
  gg.fillStyle = ink('#1f4f7a', 'print'); for (let i = 0; i < 6; i++) D.ell(gg, -2.15 + i * 0.85, 1.45, 0.16, 0.22);
  gg.fillStyle = ink('#c9473f'); D.ell(gg, 3.0, 1.45, 0.4, 0.66); gg.fillStyle = ink('#7a1e1a', 'print'); D.ell(gg, 3.0, 1.45, 0.24, 0.4); D.ell(gg, 3.0, 1.45, 0.1, 0.16);
  // her head peeks out of the far end
  gg.fillStyle = ink(C.hair); D.rect(gg, -3.75, 1.0, 0.8, 0.9, 0.16); gg.fillStyle = ink(C.skinK); D.ell(gg, -3.3, 1.45, 0.32, 0.36);
  gg.fillStyle = ink(C.hair); D.rect(gg, -3.64, 1.6, 0.66, 0.26, 0.12); gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -3.66, 1.74, 0.7, 0.06);
  gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -3.42, 1.44, 0.04, 0.05); D.ell(gg, -3.18, 1.44, 0.04, 0.05);
}, { w: 7.6, h: 2.3, name: 'teppich' });
const H_carpet = (() => { const hd = H.popup(carpetPts[0], carpetPts[1], { x: FAKT.x, z: FAKT.z, yaw: 0.1, res: 1.3, scale: 0.75 }); ALL.push(hd); return hd; })();
const xPts = P2.fromDrawing((g) => { g.save(); g.translate(0, 1.9); g.rotate(0.72); D.rect(g, -2.5, -0.32, 5.0, 0.64, 0.2); g.restore(); g.save(); g.translate(0, 1.9); g.rotate(-0.72); D.rect(g, -2.5, -0.32, 5.0, 0.64, 0.2); g.restore(); D.rect(g, -0.1, 0, 0.2, 0.6); }, { w: 4.4, h: 3.9, name: 'X' });
const H_X = (() => { const hd = H.popup(xPts, (P) => { P.gradient('#e0473c', '#b52e26', 0.5); P.felt(0.4); P.innerShade('#6a1410', { alpha: 0.35, blurPx: 6 }); }, { x: FAKT.x + 0.2, z: FAKT.z + 1.0, yaw: 0.1 }); ALL.push(hd); return hd; })();
const H_tq = (() => { const hd = H.popup(discPts(1.0, 1.7, 'tq'), discPaint('?', 1.0, 1.7, '#1f4f7a'), { x: FAKT.x + 1.2, z: FAKT.z - 0.6, yaw: 0.1 }); ALL.push(hd); return hd; })();
const [schildPts, schildPaint] = signCard(['erst viel später', 'erfunden'], { w: 5.0, h: 2.1, post: 1.2, size: 0.62, accent: C.rome });
const H_schild = (() => { const hd = H.popup(schildPts, schildPaint, { x: FAKT.x + 0.6, z: FAKT.z - 2.2, yaw: 0.1, res: 1.3 }); ALL.push(hd); return hd; })();
// 17 frage / 18 cta: the open sack and a question mark; Kleopatra and Caesar pop up on their names, the podcast logo, "Link in der Bio"
const END = { x: 6, z: 25 };
const H_sackQ = stand(sackNode({ open: true }), END.x - 1.6, END.z + 0.4, 0.0, { h: 2.6 });
const H_frage = (() => { const hd = H.popup(discPts(1.5, 1.1, 'frage'), discPaint('?', 1.5, 1.1, '#1f4f7a'), { x: END.x + 0.4, z: END.z - 0.2, yaw: 0.0 }); ALL.push(hd); return hd; })();
const H_kleoZ = stand(kleo(true), END.x - 2.5, END.z + 0.6, 0.03);
const H_caesarZ = stand(caesar(true), END.x - 0.4, END.z + 0.9, -0.02);
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, 1.2); D.ell(g, 0, 2.9, 1.8, 1.8); }, { w: 3.8, h: 4.8, name: 'logo' });
const H_logo = (() => { const hd = H.popup(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, 2.9, 1.8, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, 2.9, 1.66, 0, 7); g.clip(); g.translate(0, 2.9); g.scale(1, -1); g.drawImage(LOGO, -1.66, -1.66, 3.32, 3.32); g.restore(); }); },
  { x: END.x + 1.7, z: END.z - 0.9, yaw: -0.03, res: 2.2 }); ALL.push(hd); return hd; })();
const [bioPts, bioPaint] = signCard(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.9, size: 0.66, col: '#f6efe0', accent: C.lapis });
const H_bio = (() => { const hd = H.popup(bioPts, bioPaint, { x: END.x - 0.4, z: END.z + 2.6, yaw: 0.0, res: 1.3 }); ALL.push(hd); return hd; })();

// ---------------------------------------------------------------- fill: low shrubs and stones in the open sand
const bushPrint = (col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.15), 0.3); P.felt(0.5); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.35, blurPx: 8 }); };
const keep = [[PAL.x, PAL.z + 3, 11], [GATE.x, GATE.z + 2, 7], [FAKT.x + 2, FAKT.z, 7], [END.x, END.z, 6], [-34, 14, 8], [12, 0, 4]];
rnd = P2.rng(77);
for (let k = 0; k < 70; k++) {
  const x = -58 + rnd() * 70, z = -10 + rnd() * 48;
  if (x > -32 && x < 9 && z > -15 && z < 9) continue;           // the paved precinct stays clear
  if (x > 11 || keep.some(([kx, kz, r]) => Math.hypot(x - kx, z - kz) < r)) continue;
  if (x > -40 && x < -28 && z > -3 && z < 30) continue;          // the street
  const w = between(2.2, 3.6); add(H.popup(P2.roughen(P2.shape.mound(rnd, { w, h: w * 0.5, lobes: 6, depth: 0.2 }), rnd), bushPrint(rnd() < 0.5 ? C.palm : '#6f8a48'), { x, z, sway: 0.3, res: 0.7 }));
}

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 43, wind: [0.9, 0.3] });
life.motes({ count: 60, colors: ['#f2e4c2', '#dcc89c'], size: [0.04, 0.07], speed: [0.9, 1.8], height: [0.1, 1.4] });
life.cloudShadows({ count: 3, alpha: 0.1, speed: 0.6 });
const dust = life.bursts({ capacity: 90, cut: 'disc', colors: ['#e8d4a6', '#d2bb8a', '#f2e6c8'], size: [0.06, 0.11], gravity: 1.6, drag: 1.8 });
const LIFE0 = new THREE.Vector3(-2, 0, 3);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;   // a piece starts to rise this much before its word, so it stands when the word lands
H.cue(0.05, () => {  // the world rises in the pre-roll (not recorded)
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  for (const h of [H_sackA, H_caesarA, H_thronA]) H.fold(h, true, 0.3);   // the first frame already stands
});
// [handle, cue (film time, or null = stands from the pre-roll), visible from, visible until]
const STAGED = [
  [H_sackA, null, 0, S1('hook')], [H_caesarA, null, 0, S1('hook')], [H_thronA, null, 0, S1('hook')],
  [H_kleoB, S0('bruder') - 0.6, S0('bruder'), S1('bruder')], [H_bruderB, V('bruder', 'bruder', LEAD), 0, S1('bruder')],
  [H_berater1, V('bruder', 'berater', LEAD), 0, S1('bruder')], [H_berater2, V('bruder', 'berater', LEAD - 0.18), 0, S1('bruder')],
  [H_door, V('bruder', 'palast', LEAD), 0, S1('flucht')],
  [H_kleoF, S0('flucht') - 0.6, S0('flucht'), S1('flucht')],
  [SHIPS[0], S0('caesar') - 0.6, S0('caesar'), S1('caesar')], [SHIPS[1], S0('caesar') - 0.6, S0('caesar'), S1('caesar')], [SHIPS[2], S0('caesar') - 0.6, S0('caesar'), S1('caesar')],
  [H_caesarB, V('caesar', 'caesar', LEAD), 0, S1('caesar')], [H_aquila, V('caesar', 'aegypten', -0.45), 0, S1('caesar')],
  [H_caesarC, S0('einzug') - 0.6, S0('einzug'), S1('einzug')], [H_roemer1, S0('einzug') + 0.12, 0, S1('einzug')], [H_roemer2, S0('einzug') + 0.3, 0, S1('einzug')],
  [H_ban1, V('einzug', 'palast', 0.95), 0, S1('beeindruckt')], [H_ban2, V('einzug', 'palast', 0.8), 0, S1('beeindruckt')],
  [H_caesarD, S0('thron') - 0.6, S0('thron'), S1('thron')], [H_bruderD, S0('thron') - 0.6, S0('thron'), S1('thron')], [H_kleoD, S0('thron') - 0.6, S0('thron'), S1('thron')],
  [H_thronA, S0('thron') - 0.5, S0('thron'), S1('thron')], [H_krone, V('thron', 'thron', LEAD + 0.08), 0, S1('thron')],
  ...SOLD.map((h, i) => [h, V('soldaten', 'stadt', LEAD - 0.25) + i * 0.13, 0, S1('sehen')]),
  [H_kleoS, S0('sehen') - 0.6, S0('sehen'), S1('sehen')], [H_mauer, S0('sehen') - 0.6, S0('sehen'), S1('sehen')], ...SOLD2.map((h, i) => [h, S0('sehen') - 0.6, S0('sehen'), S1('sehen')]),
  [H_boot, S0('boot') - 0.6, S0('boot'), S1('boot')],
  [H_diener, V('diener', 'diener', LEAD), 0, S1('diener')], ...WACHE.map((h) => [h, S0('diener') - 0.6, S0('diener'), S1('diener')]),
  [H_sackE, S0('raus') - 0.6, S0('raus'), S1('beeindruckt')], [H_caesarE, S0('raus') - 0.6, S0('raus'), S1('beeindruckt')],
  [H_wow, V('beeindruckt', 'beeindruckt', LEAD), 0, S1('beeindruckt')],
  [H_carpet, S0('teppich') + 0.12, 0, S1('keinteppich')], [H_tq, V('teppich', 'teppich', LEAD + 0.1), 0, S1('teppich')], [H_schild, V('erfunden', 'spaeter', LEAD), 0, S1('keinteppich')],
  [H_X, V('keinteppich', 'kein', LEAD), 0, S1('keinteppich')],
  [H_sackQ, S0('frage') - 0.6, S0('frage'), S1('frage')], [H_frage, S0('frage') + 0.3, 0, S1('frage')],
  [H_kleoZ, V('cta', 'kleopatra', LEAD), 0, S1('cta') + 1], [H_caesarZ, V('cta', 'caesar', LEAD), 0, S1('cta') + 1],
  [H_logo, V('cta', 'podcast', LEAD + 0.1), 0, S1('cta') + 1], [H_bio, V('cta', 'link', LEAD), 0, S1('cta') + 1],
];
// the throne stands in the hook already: in the throne shot it is folded flat again (unseen, between the shots) and rises on "Thron"
H.cue(S1('hook') + 0.05, () => { H_thronA.onStart = null; H_thronA.reset(0); });
for (const [h, t] of STAGED) if (t != null) H.cue(t, () => {
  if (t < (h._vis0 ?? 0) - 0.3) { h.onStart = null; h.reset(1); }   // pre-set pieces stand up unseen (no paper sound): the shot opens on them standing
  else H.fold(h, true);
});
for (const s of STAGED) s[0]._vis0 = s[2] || s[1] || 0;
// visibility: a staged piece is shown from its cue (or its shot) until its last shot
const VIS = new Map(); for (const [h, t, a, b] of STAGED) { const from = a || t || 0; (VIS.get(h) || VIS.set(h, []).get(h)).push([from, b]); }
const ease = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  // 1 hook: her head comes out of the sack with the zoom; Caesar has turned to her
  kopfA.position.y = -0.9 + 2.25 * ease(PRE + 0.05, PRE + 0.55, t) + 0.04 * Math.sin(t * 5);
  // 2 thrown out at "werfen": she skids back toward the camera, a little tilted
  const kw = ease(V('bruder', 'werfen', 0.05), V('bruder', 'werfen', -0.45), t);
  place(H_kleoB, 2.2 * kw, 1.6 * kw); H_kleoB.group.rotation.z = -0.25 * Math.sin(kw * Math.PI);
  // 3 she runs down the street
  const kf = ease(S0('flucht'), S1('flucht') + 0.2, t); place(H_kleoF, -2.6 * kf, 3.8 * kf, Math.abs(Math.sin(t * 14)) * 0.25 * (kf > 0 && kf < 1 ? 1 : 0));
  // 4 the galleys glide in
  for (const s of SHIPS) { const k = ease(S0('caesar') - 0.4 + s.dl, S1('caesar'), t); place(s, 7 * (1 - k), -3 * (1 - k)); s.group.rotation.z = 0.02 * Math.sin(t * 1.3 + s.dl * 5); }
  // 5 Caesar walks toward the palace door
  const kc = ease(S0('einzug'), S1('einzug') + 0.3, t); place(H_caesarC, -0.4 * kc, -4.2 * kc, Math.abs(Math.sin(t * 9)) * 0.12);
  place(H_roemer1, 0, -2.6 * kc); place(H_roemer2, 0, -2.6 * kc);
  // 6 at "Seite" both hop, eager for his favour
  const hop = (a) => (t > a && t < a + 0.42 ? Math.sin((t - a) / 0.42 * Math.PI) * 0.5 : 0);
  place(H_bruderD, 0, 0, hop(V('thron', 'seite', 0.05))); place(H_kleoD, 0, 0, hop(V('thron', 'seite', -0.08)));
  // 8 she ducks behind the corner on "keinen", the soldiers look round
  const kd = ease(V('sehen', 'keinen', 0.1), V('sehen', 'keinen', -0.25), t); place(H_kleoS, 0, 0, -1.9 * kd);
  for (const [i, h] of SOLD2.entries()) h.group.rotation.y = 0.35 + 0.35 * Math.sin((t - S0('sehen')) * 2.2 + i * 2);
  // 9 the boat glides right to left over the dusk water
  const kb = ease(S0('boot') - 0.2, S1('boot') + 0.4, t); place(H_boot, -6.0 * kb, 0.8 * kb, 0.06 * Math.sin(t * 2.4)); H_boot.group.rotation.z = 0.035 * Math.sin(t * 2.0);
  // 10 the servant walks through the gate with the sack
  const ks = ease(S0('diener'), S1('diener') + 0.3, t); place(H_diener, -3.2 * ks, -3.2 * ks, Math.abs(Math.sin(t * 8)) * 0.1);
  // 11 she climbs out of the open sack, then steps in front of him
  kleoE.position.y = -3.8 + 3.8 * ease(V('raus', 'klettert', 0.15), V('raus', 'klettert', -0.5), t);
  const kv = ease(V('raus', 'vor', 0.1), V('raus', 'vor', -0.35), t); kleoE.position.z = 1.4 * kv; kleoE.position.x = 0.9 * kv;
  // 12 Caesar steps to her side
  const ka = ease(V('beeindruckt', 'seite', 0.25), V('beeindruckt', 'seite', -0.35), t); place(H_caesarE, -1.4 * ka, 0.3 * ka); place(H_wow, -1.4 * ka, 0.3 * ka);
  life.update(dt, LIFE_AT.current);
});
// dust when she is thrown out and while she runs
H.cue(V('bruder', 'werfen', -0.2), () => { const p = H_kleoB.group.position; dust.spawn([p.x, 0.25, p.z], { count: 22, speed: 2.4, scale: 1 }); });
for (let i = 0; i < 4; i++) H.cue(S0('flucht') + 0.15 + i * 0.18, () => { const p = H_kleoF.group.position; dust.spawn([p.x + 0.5, 0.2, p.z - 0.5], { count: 8, speed: 1.4, scale: 0.8 }); });

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',        [-2.0, 1.5, 3.4], 0.10, 30, 15.0, 13.8, 'day'],
  ['bruder',      [GATE.x + 0.3, 1.5, GATE.z + 2.2], 0.45, 31, 19, 17.5, 'day'],
  ['flucht',      null, 0.95, 31, 15, 14.5, 'day', () => [H_kleoF.group.position.x + 0.4, 1.8, H_kleoF.group.position.z]],
  ['caesar',      [12.5, 2.0, -5.0], -0.3, 27, 22, 20.5, 'day'],
  ['einzug',      [-1.6, 2.4, 1.0], -0.32, 27, 23, 21, 'day'],
  ['thron',       [-2.0, 1.8, 0.6], 0.02, 29, 18.5, 17.2, 'day'],
  ['soldaten',    [-33.2, 2.2, 11.6], 0.42, 31, 23, 21, 'day'],
  ['sehen',       [-29.3, 1.8, 18.6], 0.25, 27, 15.5, 14.5, 'day'],
  ['boot',        null, -0.22, 27, 12.5, 11.8, 'dusk', () => [H_boot.group.position.x + 0.3, 1.4, H_boot.group.position.z]],
  ['diener',      [-23.6, 1.8, 3.2], 0.5, 29, 17.5, 16, 'dusk'],
  ['raus',        [-1.5, 1.6, 3.2], 0.05, 27, 16.5, 15.5, 'dusk'],
  ['beeindruckt', [-1.2, 2.9, 3.0], -0.18, 25, 14.5, 13.5, 'dusk'],
  ['teppich',     [FAKT.x + 0.1, 1.9, FAKT.z + 0.4], 0.08, 31, 20.5, 19.5, 'day'],
  ['erfunden',    [FAKT.x + 0.4, 2.0, FAKT.z - 0.6], -0.08, 29, 20.5, 19.5, 'day'],
  ['keinteppich', [FAKT.x + 0.3, 1.8, FAKT.z + 0.4], 0.14, 33, 19, 18, 'day'],
  ['frage',       [END.x - 0.35, 2.0, END.z + 0.2], 0.04, 30, 16, 15, 'day'],
  ['cta',         [END.x + 0.1, 2.2, END.z + 0.8], 0.0, 29, 24, 23, 'day'],
];
const SHOT = SHOTS.map(([id, tgt, az, pitch, d0, d1, mood, follow]) => ({ id, tgt, az, pitch, d0, d1, mood, follow, a: S0(id), b: S1(id) }));
const LIFE_AT = { current: LIFE0.clone() };
let moodNow = null;
function cam(t) {
  const s = SHOT.find((x) => t < x.b) || SHOT[SHOT.length - 1];
  const u = Math.min(1, Math.max(0, (t - s.a) / Math.max(0.3, s.b - s.a)));
  let dist = s.d0 + (s.d1 - s.d0) * (u * u * (3 - 2 * u) * 0.6 + u * 0.4);        // a slow push in through the shot
  const az = s.az + 0.05 * (u - 0.5);
  if (s.id === 'hook') { const z = Math.min(1, Math.max(0, (t - PRE) / 0.3)); dist *= 1 + 0.75 * Math.pow(1 - z, 3); }   // 0.3 s zoom-in on the first frame
  const tgt = s.follow ? s.follow(t) : s.tgt;
  return { s, tgt, pos: polarCameraPos({ target: tgt, azim: az, pitchDeg: s.pitch, dist, time: t, drift: 0.04 }) };
}
H.setCameraController((t, dt, ctx) => {
  const c = cam(t);
  ctx.target.set(...c.tgt); ctx.camera.position.set(...c.pos); ctx.camera.lookAt(ctx.target);
  ctx.fitShadow(ctx.lights, ctx.target);
  LIFE_AT.current.set(c.tgt[0], 0, c.tgt[2]);
  if (c.s.mood !== moodNow) { moodNow = c.s.mood; if (t > 0.01) H.mixMood(moodNow === 'dusk' ? 'dusk' : 'day'); }
  ctx.post.o.focusBand = 0.42; ctx.post.o.maxBlur = 12; ctx.post.apply?.();
});
H.onRestart(() => { moodNow = null; });
H.start();
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
