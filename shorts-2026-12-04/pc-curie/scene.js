// Marie Curies Hefte strahlen - Papercraft-Short 04.12. (key curie), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-kleosack. Alle Zeiten kommen aus data/timeline.json
// (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den
// Stichwoertern (Papiergeraeusch nur dort).
//
// PAPER SPEC
// BRIEF   Paris. Ein Lesesaal der Nationalbibliothek mit hohen Buecherregalen, auf dem Tisch Marie Curies alte Hefte, die
//         leise strahlen (blassgruene Papier-Wellen). Ihr Labor um 1900: ein Schuppen mit Fenstern, Werkbank, Haufen aus
//         schwarzem Gestein, zwei Glaeser Radium und Polonium, Marie im dunklen Kleid, Pierre im Anzug. Nachts leuchten
//         die Glaeser. Ein Schlafzimmer (Marie im Bett, 1934). Am Schluss Marie mit zwei Nobelpreis-Medaillen, Logo.
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: Hefte auf dem Tisch mit "Nicht anfassen"-Schild.
// STOCK   Karton, Leinen hell, Packpapier, Gold als Ocker-Druck.
// PALETTE Papier #d9cdb4, Parkett #c9a77c/#b08c60, Regal #6e4a2c, Dielen #b89a72, Schuppenwand #cfc2a6, Tinte #2e2118,
//         Strahlung #a8f0b8/#e2ffe8, Kleid #2c2a34, Kragen #f1ebe0, Haar #6b4a33, Haut #ecc8a2, Anzug #3a3530,
//         Teppich #8a3a32, Decke #d9cbb0, Archivbox #8e9aa6, Stempel #b8392e, Gold #d4a940.
// LIGHT   weiches Tageslicht von links (Fill 0,9); Nacht (night) fuer "Nachts leuchten": die Glaeser sind Lampen.
// LENS    fov 26 (kurze Seite), Pitch 27-34, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Parkett im Lesesaal, Dielen im Labor, Teppich im Schlafzimmer, helles Feld fuer den Schluss.
// MOTION  Welt steht beim ersten Bild; Requisiten poppen auf den Stichwoertern auf; Strahlungs-Wellen pulsieren.
// LIFE    Staub im Licht, Wolkenschatten.
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { makeCard, boxFold } from 'papercraft/lib/paperkit-3d.js';
import { polarCameraPos } from 'papercraft/lib/paper-motion.js';
import { createLife } from 'papercraft/lib/paper-life.js';
import { createHarness } from './harness.js';

const TL = await (await fetch('./data/timeline.json', { cache: 'no-store' })).json();
const LOGO = await new Promise((res) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = './data/logo-ecke.png'; });
const PRE = TL.pre;
const SC = Object.fromEntries(TL.scenes.map((s) => [s.id, s]));
const V = (id, key, lead = 0) => PRE + (key ? (SC[id].k[key] ?? SC[id].start + 0.4) : SC[id].start) - lead;
const S0 = (id) => PRE + SC[id].start, S1 = (id) => PRE + SC[id].end;

const C = {
  ground: '#d9cdb4', washA: '#d2c4a6', washB: '#e4d9c2', parq: '#c9a77c', parqD: '#b08c60', shelf: '#6e4a2c', shelfD: '#4e3420',
  boards: '#b89a72', boardsD: '#9c7e58', shed: '#cfc2a6', shedD: '#b5a684', ink: '#2e2118', linen: '#f3ecdc',
  glow: '#a8f0b8', glowL: '#e2ffe8', glowD: '#5fbf86', dress: '#2c2a34', collar: '#f1ebe0', hairM: '#6b4a33', skin: '#ecc8a2',
  suit: '#3a3530', beard: '#4a3a2a', rug: '#8a3a32', rugL: '#b8604a', bedW: '#7a5636', blanket: '#d9cbb0', box: '#8e9aa6',
  stamp: '#b8392e', gold: '#d4a940', goldL: '#ecc965', wood: '#8f6a44', woodD: '#5e4430', green: '#4f6a3a', blue: '#2f5f9a',
  rock: '#2b2a2c', rockL: '#4a484c', glass: '#cfe6e4', yellow: '#f2c230',
};
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30,
  bounds: { x0: -56, x1: 46, z0: -24, z1: 40 },
  view: { yaw: 0, pitch: 32, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff4e2', keyIntensity: 3.0, fill: '#efe6d6', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4eee2', ground: '#c8b89a' },
  lens: { haze: '#e2d8c4', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(1934);
const between = (a, b) => a + rnd() * (b - a);

// areas
const LIB = { x: 0, z: 0 }, LAB = { x: -30, z: 2 }, BED = { x: 26, z: 2 }, END = { x: 6, z: 26 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  // library parquet (herringbone-ish strips)
  torn([[LIB.x - 13, LIB.z - 10], [LIB.x + 13, LIB.z - 10], [LIB.x + 13, LIB.z + 9], [LIB.x - 13, LIB.z + 9]], C.parq, 'rgba(255,245,225,0.5)');
  for (let z = LIB.z - 9.8; z < LIB.z + 8.8; z += 0.9) for (let x = LIB.x - 12.8 + ((Math.round(z * 3) % 2) ? 0.6 : 0); x < LIB.x + 12.6; x += 1.6) {
    g.fillStyle = P2.rgba(r() < 0.5 ? C.parqD : '#d8b88c', 0.5); g.fillRect(X(x), Z(z), 1.5 * ppu, 0.8 * ppu);
  }
  // a long runner carpet in the reading room
  g.fillStyle = P2.rgba('#5a3a52', 0.55); g.fillRect(X(LIB.x - 3), Z(LIB.z + 1.5), 6 * ppu, 7 * ppu);
  // lab floor boards
  torn([[LAB.x - 13, LAB.z - 10], [LAB.x + 12, LAB.z - 10], [LAB.x + 12, LAB.z + 10], [LAB.x - 13, LAB.z + 10]], C.boards, 'rgba(255,245,225,0.45)');
  for (let x = LAB.x - 12.8; x < LAB.x + 11.8; x += 1.1) { g.strokeStyle = P2.rgba(C.boardsD, 0.55); g.lineWidth = 0.06 * ppu; g.beginPath(); g.moveTo(X(x), Z(LAB.z - 9.8)); g.lineTo(X(x), Z(LAB.z + 9.8)); g.stroke(); }
  for (let k = 0; k < 120; k++) { g.fillStyle = P2.rgba('#2b2a2c', 0.25); g.beginPath(); g.ellipse(X(LAB.x - 10 + r() * 7), Z(LAB.z - 2 + r() * 8), 0.08 * ppu, 0.06 * ppu, r() * 3, 0, 7); g.fill(); }   // black grit from the rock
  // bedroom: boards + a red rug
  torn([[BED.x - 10, BED.z - 9], [BED.x + 10, BED.z - 9], [BED.x + 10, BED.z + 9], [BED.x - 10, BED.z + 9]], '#c4a682', 'rgba(255,245,225,0.45)');
  torn([[BED.x - 5, BED.z - 1], [BED.x + 5, BED.z - 1], [BED.x + 5, BED.z + 6], [BED.x - 5, BED.z + 6]], C.rug, 'rgba(255,230,210,0.45)');
  g.strokeStyle = P2.rgba(C.rugL, 0.7); g.lineWidth = 0.18 * ppu; g.strokeRect(X(BED.x - 4.4), Z(BED.z - 0.4), 8.8 * ppu, 5.8 * ppu);
  // the end field: a pale card with a gold border
  torn([[END.x - 10, END.z - 7], [END.x + 10, END.z - 7], [END.x + 10, END.z + 8], [END.x - 10, END.z + 8]], '#eee4cc', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.gold, 0.6); g.lineWidth = 0.15 * ppu; g.strokeRect(X(END.x - 9.3), Z(END.z - 6.3), 18.6 * ppu, 13.6 * ppu);
});

// ---------------------------------------------------------------- prints
const plain = (c) => (P) => { P.gradient(P2.shade(c, 0.08), P2.shade(c, -0.1), 0.5); P.felt(0.5); P.innerShade(P2.shade(c, -0.5), { alpha: 0.25, blurPx: 6 }); };
const lettered = (txt, { col = C.ink, size = 0.5, y = 0.5, x = 0.5, font = 'Georgia, serif', weight = 'bold', maxW = 0.86 } = {}) => (P) => P.draw((g) => {
  const { box } = P; g.save(); g.translate(box.x0 + box.w * x, box.y0 + box.h * y); g.scale(1, -1);
  g.font = `${weight} ${size}px ${font}`; { const mw = g.measureText(txt).width, lim = box.w * maxW; if (mw > lim) g.font = `${weight} ${size * lim / mw}px ${font}`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
});
const card = (pts, paint, opts = {}) => makeCard(pts, { paint, paper: H.paper, thickness: 0.05, edgeWidth: 0.035, pxPerUnit: 90, seed: 500 + Math.floor(rnd() * 400), back: 'kraft', ...opts });

// ---------------------------------------------------------------- figures: a front card + a profile card behind it (a T)
const FIG = [];
function figure(name, drawFront, { w = 2, h = 4.3, side = null, tag = null, tagW = 2.6 } = {}) {
  const g = new THREE.Group(); const T = 0.05; const body = new THREE.Group(); g.add(body);
  const mk = (piece, seed, { x = 0, z = 0, ry = 0 } = {}) => { const m = makeCard(piece[0], { paint: piece[1], paper: H.paper, thickness: T, edgeWidth: 0.035, pxPerUnit: 90, seed, back: 'mirror' }); m.position.set(x, 0, z); m.rotation.y = ry; body.add(m); return m; };
  mk(P2.drawnPiece(drawFront, { w, h, name }), 900 + FIG.length * 7);
  const sideCol = side || '#b9a27c';
  const sp = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(sideCol); D.rect(gg, -0.22, 0, 0.44, h * 0.66, 0.12); gg.fillStyle = ink(P2.shade(sideCol, 0.1)); D.ell(gg, 0, h * 0.72, 0.26, 0.32); }, { w: 0.8, h: h * 0.9, name: name + ' side' });
  mk(sp, 950 + FIG.length * 7, { z: -T - 0.36, ry: -Math.PI / 2 });
  if (tag) {
    const tagPts = P2.fromDrawing((gg) => { D.rect(gg, -0.04, 0, 0.08, 0.45); D.rect(gg, -tagW / 2, 0.4, tagW, 0.66, 0.1); }, { w: tagW + 0.2, h: 1.15, name: name + ' tag' });
    const tg = makeCard(tagPts, { paint: (P) => { plain('#f6ead0')(P); lettered(tag, { size: 0.44, y: 0.66, col: '#3a2412' })(P); }, paper: H.paper, thickness: 0.04, edgeWidth: 0.03, pxPerUnit: 120, seed: 980 + FIG.length, back: 'kraft', folds: [] });
    tg.position.set(0, h - 0.05, 0.06); body.add(tg);
  }
  g.userData.body = body; FIG.push(g); return g;
}
const eyes = (gg, ink, y, dx = 0.12) => { gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -dx, y, 0.045, 0.055); D.ell(gg, dx, y, 0.045, 0.055); };
const smile = (gg, ink, y, w = 0.16) => { gg.fillStyle = ink('#9a4a32', 'print'); D.poly(gg, [[-w / 2, y + 0.03], [w / 2, y + 0.03], [w * 0.3, y - 0.03], [-w * 0.3, y - 0.03]]); };
const flat = (gg, ink, y, w = 0.14) => { gg.fillStyle = ink('#8a4a36', 'print'); D.rect(gg, -w / 2, y, w, 0.035, 0.015); };

// Marie, about 1900: long dark dress, white collar, hair up in a bun
function marieBody(gg, ink, { happy = true } = {}) {
  gg.fillStyle = ink(C.hairM); D.ell(gg, 0, 3.5, 0.24, 0.2);                                                            // bun
  gg.fillStyle = ink(C.dress); D.poly(gg, [[-0.72, 0.05], [0.72, 0.05], [0.42, 2.0], [0.4, 2.62], [-0.4, 2.62], [-0.42, 2.0]]);   // dress
  gg.fillStyle = ink('#3c3a46', 'print'); D.rect(gg, -0.42, 1.95, 0.84, 0.09);                                        // waist
  gg.fillStyle = ink(C.dress); D.rect(gg, -0.64, 1.55, 0.22, 1.0, 0.09); D.rect(gg, 0.42, 1.55, 0.22, 1.0, 0.09);       // sleeves
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.53, 1.52, 0.11, 0.11); D.ell(gg, 0.53, 1.52, 0.11, 0.11);                   // bare hands
  gg.fillStyle = ink(C.collar); D.poly(gg, [[-0.28, 2.62], [0.28, 2.62], [0.12, 2.42], [-0.12, 2.42]]);                // collar
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.58, 0.2, 0.18); D.ell(gg, 0, 3.02, 0.3, 0.36);                        // neck, head
  gg.fillStyle = ink(C.hairM); D.ell(gg, 0, 3.26, 0.33, 0.18); D.ell(gg, -0.27, 3.12, 0.09, 0.14); D.ell(gg, 0.27, 3.12, 0.09, 0.14);
  eyes(gg, ink, 3.0, 0.11); if (happy) smile(gg, ink, 2.84); else flat(gg, ink, 2.84);
}
const drawMarie = (gg, ink) => marieBody(gg, ink);
function drawPierre(gg, ink) {
  gg.fillStyle = ink(C.suit); D.rect(gg, -0.34, 0.1, 0.28, 1.25, 0.08); D.rect(gg, 0.06, 0.1, 0.28, 1.25, 0.08);       // trousers
  gg.fillStyle = ink('#1f1a16'); D.rect(gg, -0.4, 0, 0.36, 0.18, 0.08); D.rect(gg, 0.04, 0, 0.36, 0.18, 0.08);
  gg.fillStyle = ink(C.suit); D.rect(gg, -0.58, 1.2, 1.16, 1.6, 0.18);                                                // coat
  gg.fillStyle = ink(C.collar); D.poly(gg, [[-0.2, 2.8], [0.2, 2.8], [0, 2.3]]);                                       // shirt
  gg.fillStyle = ink('#1f1a16', 'print'); D.poly(gg, [[-0.07, 2.62], [0.07, 2.62], [0.05, 2.45], [-0.05, 2.45]]);     // tie
  gg.fillStyle = ink(C.suit); D.rect(gg, -0.8, 1.5, 0.22, 1.2, 0.09); D.rect(gg, 0.58, 1.5, 0.22, 1.2, 0.09);
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.69, 1.48, 0.11, 0.11); D.ell(gg, 0.69, 1.48, 0.11, 0.11); D.ell(gg, 0, 3.12, 0.32, 0.38);
  gg.fillStyle = ink(C.beard); D.poly(gg, [[-0.3, 3.0], [0.3, 3.0], [0.2, 2.68], [0, 2.6], [-0.2, 2.68]]);              // beard
  D.ell(gg, 0, 3.4, 0.3, 0.12);
  gg.fillStyle = ink(C.skin, 'print'); D.rect(gg, -0.1, 2.86, 0.2, 0.05);
  eyes(gg, ink, 3.16, 0.11);
}
function drawKranker(gg, ink) {   // a man in a grey coat who feels unwell: pale green face, hand on his belly
  const face = '#c9d6a2';
  gg.fillStyle = ink('#4a4a52'); D.rect(gg, -0.32, 0.1, 0.26, 1.2, 0.08); D.rect(gg, 0.06, 0.1, 0.26, 1.2, 0.08);
  gg.fillStyle = ink('#2a2420'); D.rect(gg, -0.38, 0, 0.34, 0.18, 0.08); D.rect(gg, 0.04, 0, 0.34, 0.18, 0.08);
  gg.fillStyle = ink('#8a8a8e'); D.rect(gg, -0.56, 1.15, 1.12, 1.65, 0.18);
  gg.fillStyle = ink('#8a8a8e'); D.rect(gg, -0.78, 1.55, 0.22, 1.15, 0.09); D.poly(gg, [[0.42, 2.6], [0.62, 2.5], [0.2, 1.75], [0.02, 1.9]]);   // arm to the belly
  gg.fillStyle = ink(face); D.ell(gg, -0.67, 1.52, 0.11, 0.11); D.ell(gg, 0.08, 1.85, 0.13, 0.12); D.ell(gg, 0, 3.12, 0.32, 0.38);
  gg.fillStyle = ink('#3a2a1e'); D.ell(gg, 0, 3.4, 0.32, 0.13);
  eyes(gg, ink, 3.14, 0.11); gg.fillStyle = ink('#5a3a2a', 'print'); D.poly(gg, [[-0.09, 2.9], [0.09, 2.9], [0.07, 2.95], [-0.07, 2.95]]); D.rect(gg, -0.2, 3.24, 0.14, 0.03); D.rect(gg, 0.06, 3.24, 0.14, 0.03);
  gg.fillStyle = ink('#7fae6a', 'print'); D.ell(gg, -0.2, 3.0, 0.07, 0.05); D.ell(gg, 0.2, 3.0, 0.07, 0.05);           // greenish cheeks
}
function drawLeser(gg, ink) {   // a reader today: blue jumper, grey trousers, white gloves
  gg.fillStyle = ink('#55595e'); D.rect(gg, -0.32, 0.1, 0.26, 1.2, 0.08); D.rect(gg, 0.06, 0.1, 0.26, 1.2, 0.08);
  gg.fillStyle = ink('#2a2420'); D.rect(gg, -0.38, 0, 0.34, 0.18, 0.08); D.rect(gg, 0.04, 0, 0.34, 0.18, 0.08);
  gg.fillStyle = ink(C.blue); D.rect(gg, -0.56, 1.2, 1.12, 1.55, 0.2); D.rect(gg, -0.76, 1.55, 0.22, 1.1, 0.09); D.rect(gg, 0.54, 1.55, 0.22, 1.1, 0.09);
  gg.fillStyle = ink('#f4f1ea'); D.ell(gg, -0.65, 1.5, 0.13, 0.13); D.ell(gg, 0.65, 1.5, 0.13, 0.13);
  gg.fillStyle = ink(C.skin); D.ell(gg, 0, 3.08, 0.32, 0.38); gg.fillStyle = ink('#c88a3a'); D.ell(gg, 0, 3.34, 0.34, 0.16); D.rect(gg, -0.34, 2.9, 0.12, 0.4, 0.05); D.rect(gg, 0.22, 2.9, 0.12, 0.4, 0.05);
  eyes(gg, ink, 3.08, 0.11); flat(gg, ink, 2.88, 0.12);
}

// a figure on its own hinge (staged: hidden until its cue, then it pops up with a paper sound)
const ALL = [];
function stand(node, x, z, yaw, { h = 4.3, scale = 1 } = {}) {
  const hd = H.popup(null, null, { node, height: h, x, z, yaw, scale, sight: false });
  hd.base = [x, z]; ALL.push(hd); return hd;
}
function piece(pts, paint, x, z, yaw = 0, opts = {}) { const hd = H.popup(pts, paint, { x, z, yaw, ...opts }); hd.base = [x, z]; ALL.push(hd); return hd; }
const marie = (tag = false) => figure('Marie', drawMarie, { h: 3.75, side: C.dress, tag: tag ? 'Marie Curie' : null, tagW: 3.3 });
const pierre = (tag = false) => figure('Pierre', drawPierre, { h: 3.85, side: C.suit, tag: tag ? 'ihr Mann Pierre' : null, tagW: 3.6 });

// ---------------------------------------------------------------- props
// a table with a stack of old notebooks (front view), one card
const tableStack = (n = 4) => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.woodD); D.rect(gg, -2.3, 0, 0.22, 2.1); D.rect(gg, 2.08, 0, 0.22, 2.1);                      // legs
  gg.fillStyle = ink(C.wood); D.rect(gg, -2.6, 2.0, 5.2, 0.3, 0.05);                                                   // top
  gg.fillStyle = ink(P2.shade(C.wood, -0.2), 'print'); D.rect(gg, -2.6, 2.0, 5.2, 0.07);
  const cols = ['#3d4a3a', '#5a3a2a', '#2e3442', '#4a2e30', '#3a3a2e'];
  for (let i = 0; i < n; i++) {
    const y = 2.22 + i * 0.36, dx = (i % 2 ? 0.12 : -0.08);
    gg.fillStyle = ink(cols[i % cols.length]); D.rect(gg, -1.15 + dx, y, 2.3, 0.42, 0.05);
    gg.fillStyle = ink('#efe4c8', 'print'); D.rect(gg, -1.05 + dx, y + 0.07, 2.1, 0.06); D.rect(gg, -0.35 + dx, y + 0.14, 0.7, 0.13, 0.02);   // page edge + label
  }
}, { w: 5.6, h: 2.4 + n * 0.36 + 0.2, name: 'hefte-tisch' });
const stackGlow = (piece) => [piece[0], (P) => { piece[1](P); P.glow((g) => { g.globalAlpha = 0.45; for (let i = 0; i < 4; i++) g.fillRect(-1.05, 2.29 + i * 0.36, 2.1, 0.06); }); }];
// glow waves: arcs either side of a centre, like "))" (thick paper strokes, pale green)
function arcPts(r, side, cy, thick = 0.22, span = 0.75) {
  return P2.fromDrawing((g) => { g.lineWidth = thick; g.lineCap = 'round'; g.beginPath();
    if (side > 0) g.arc(0, cy, r, -span, span); else g.arc(0, cy, r, Math.PI - span, Math.PI + span); g.stroke(); }, { w: 2 * r + 1, h: cy + r + 1, name: 'welle' });
}
const arcPaint = (P) => { P.gradient(C.glowL, C.glow, 0.5); P.felt(0.3); P.glow((g) => { g.globalAlpha = 0.8; g.fillRect(-20, -20, 40, 40); }); };
function waves(cx, cz, cy, radii, yaw = 0, { scale = 1 } = {}) {
  const out = [];
  for (const r of radii) for (const s of [-1, 1]) { const hd = piece(arcPts(r, s, cy), arcPaint, cx, cz - 0.05 * r, yaw, { scale, res: 1.2 }); hd.r = r; out.push(hd); H.glowing(hd.group); }
  return out;
}
function signCard(lines, { w = 4.6, h = 1.8, post = 1.4, col = '#f4e6c4', ink = '#3a2412', size = 0.58, accent = null } = {}) {
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.rect(gg, -w / 2, post, w, h, 0.16); }, { w: w + 0.3, h: post + h + 0.2, name: 'sign ' + lines[0] });
  return [pts, (P) => { plain('#8a6440')(P); P.layer((gg) => { gg.beginPath(); gg.roundRect(-w / 2 + 0.08, post + 0.08, w - 0.16, h - 0.16, 0.12); gg.fill(); }, col, { lip: 1, shadow: 1 });
    if (accent) P.layer((gg) => { gg.fillRect(-w / 2 + 0.25, post + 0.22, w - 0.5, 0.08); }, accent, { lip: 0.4 });
    lines.forEach((t, i) => lettered(t, { size, y: (post + h * (1 - (i + 1) / (lines.length + 1)) + 0.05) / (post + h + 0.2), col: ink })(P)); }];
}
// a round cream placard on a paper stick with one big printed sign
const discPts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + 0.3); D.ell(g, 0, lift + r, r, r); }, { w: 2 * r + 0.2, h: lift + 2 * r + 0.1, name });
const discPaint = (ch, r, lift, col, bg = '#f6efe0') => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, bg, { lip: 1, shadow: 1 });
  P.draw((g) => { g.save(); g.translate(0, lift + r); g.scale(1, -1); g.font = `900 ${r * 1.55}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(ch, 0, r * 0.1); g.restore(); });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// the radiation sign: yellow disc, black trefoil
const trefoilPaint = (r, lift) => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, C.yellow, { lip: 1, shadow: 1 });
  P.draw((g) => { const cy = lift + r; g.fillStyle = '#1d1a16'; g.beginPath(); g.arc(0, cy, r * 0.16, 0, 7); g.fill();
    for (let k = 0; k < 3; k++) { const a = Math.PI / 2 + k * 2 * Math.PI / 3; g.beginPath(); g.moveTo(Math.cos(a - 0.52) * r * 0.26, cy + Math.sin(a - 0.52) * r * 0.26);
      g.arc(0, cy, r * 0.8, a - 0.52, a + 0.52); g.arc(0, cy, r * 0.26, a + 0.52, a - 0.52, true); g.closePath(); g.fill(); } });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// a glass jar with a label on a small stand (front view), its contents glow
const jarPiece = (label, col) => {
  const [pts, paint] = P2.drawnPiece((gg, ink) => {
    gg.fillStyle = ink(C.woodD); D.rect(gg, -0.1, 0, 0.2, 1.6); D.rect(gg, -0.9, 1.55, 1.8, 0.2, 0.04);               // stand
    gg.fillStyle = ink(C.glass); D.rect(gg, -0.6, 1.75, 1.2, 1.55, 0.18); D.rect(gg, -0.4, 3.25, 0.8, 0.25, 0.04);     // jar + neck
    gg.fillStyle = ink(C.woodD); D.rect(gg, -0.46, 3.45, 0.92, 0.22, 0.05);                                            // cork
    gg.fillStyle = ink(col, 'print'); D.rect(gg, -0.5, 1.85, 1.0, 0.75, 0.12);                                       // the glowing salt
    gg.fillStyle = ink('#f4ecd8', 'print'); D.rect(gg, -0.56, 2.66, 1.12, 0.42, 0.05);                                  // label
  }, { w: 2.0, h: 3.8, name: 'glas ' + label });
  return [pts, (P) => { paint(P); lettered(label, { size: 0.27, y: 2.87 / 3.8, col: C.ink, maxW: 0.48 })(P); P.glow((g) => { g.globalAlpha = 0.95; g.fillRect(-0.5, 1.85, 1.0, 0.75); g.globalAlpha = 0.35; g.fillRect(-0.6, 1.75, 1.2, 1.55); }); }];
};
// Marie at a standing desk, writing in a notebook with bare hands
const pultPiece = () => P2.drawnPiece((gg, ink) => {
  marieBody(gg, ink);
  gg.fillStyle = ink(C.wood); D.poly(gg, [[-1.5, 1.75], [1.5, 1.75], [1.5, 1.55], [-1.5, 1.35]]);                     // slanted desk top
  gg.fillStyle = ink(C.woodD); D.rect(gg, -1.3, 0, 0.22, 1.62); D.rect(gg, 1.08, 0, 0.22, 1.72); D.rect(gg, -1.4, 0.5, 2.8, 0.14);
  gg.fillStyle = ink('#f6efdc'); D.poly(gg, [[-1.0, 1.7], [1.0, 1.7], [1.0, 2.05], [-1.0, 2.05]]);                     // open notebook
  gg.fillStyle = ink('#3d4a3a', 'print'); D.rect(gg, -0.04, 1.7, 0.08, 0.35);
  gg.fillStyle = ink('#6a6a7a', 'print'); for (let i = 0; i < 3; i++) { D.rect(gg, -0.85, 1.86 + i * 0.06, 0.65, 0.02); D.rect(gg, 0.15, 1.86 + i * 0.06, 0.6, 0.02); }
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.42, 1.98, 0.13, 0.11); D.ell(gg, 0.5, 1.98, 0.13, 0.11);                  // her bare hands on the page
  gg.fillStyle = ink(C.ink); D.poly(gg, [[0.52, 1.98], [0.58, 2.0], [0.8, 2.5], [0.76, 2.52]]);                       // pen
}, { w: 3.4, h: 3.9, name: 'pult' });
// a glove with a red cross over it (on a stick)
const glovePts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, 1.4); D.ell(g, 0, 2.6, 1.35, 1.35); }, { w: 3, h: 4.1, name: 'handschuh' });
const glovePaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, 2.6, 1.35, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-0.45, 1.75, 0.9, 0.9); for (let i = 0; i < 4; i++) g.fillRect(-0.45 + i * 0.235, 2.6, 0.18, 0.62 + (i === 1 || i === 2 ? 0.16 : 0)); g.save(); g.translate(0.5, 2.35); g.rotate(-0.6); g.fillRect(0, 0, 0.18, 0.55); g.restore(); }, '#e8d39a', { lip: 0.7 });
  P.layer((g) => { g.save(); g.translate(0, 2.6); g.rotate(0.75); g.fillRect(-1.2, -0.12, 2.4, 0.24); g.rotate(-1.5); g.fillRect(-1.2, -0.12, 2.4, 0.24); g.restore(); }, '#d23a30', { lip: 0.6 }); };
// a pile of black rock (pitchblende)
const rockPts = P2.roughen(P2.shape.mound(P2.rng(7), { w: 3.6, h: 1.5, lobes: 7, depth: 0.3 }), P2.rng(8));
const rockPaint = (P) => { P.gradient(C.rockL, C.rock, 0.5); P.felt(0.6); P.marks('dot', { color: '#8a8a90', alpha: 0.5, size: 0.06, density: 0.6 }); P.innerShade('#000', { alpha: 0.35, blurPx: 6 }); };
// a glowing spot (radiation left on things)
const spotPts = (r) => P2.roughen(P2.fromDrawing((g) => { D.ell(g, 0, r, r, r * 0.8); }, { w: 2 * r + 0.2, h: 2 * r, name: 'fleck' }), rnd, { amp: 0.03 });
const spotPaint = (P) => { P.gradient(C.glowL, C.glow, 0.5); P.felt(0.3); P.glow((g) => { g.globalAlpha = 0.85; g.fillRect(-9, -9, 18, 18); }); };
// a chair (front view)
const chairPts = P2.fromDrawing((g) => { D.rect(g, -0.75, 0, 0.16, 1.4); D.rect(g, 0.59, 0, 0.16, 1.4); D.rect(g, -0.8, 1.3, 1.6, 0.2); D.rect(g, -0.75, 1.4, 0.16, 1.7); D.rect(g, 0.59, 1.4, 0.16, 1.7); D.rect(g, -0.75, 2.6, 1.5, 0.5, 0.06); }, { w: 1.8, h: 3.2, name: 'stuhl' });
// the bed with Marie asleep (side view), calm
const bedPiece = () => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.bedW); D.rect(gg, -3.0, 0, 0.3, 2.9, 0.06); D.ell(gg, -2.85, 2.9, 0.32, 0.32); D.rect(gg, 2.7, 0, 0.3, 1.9, 0.06);   // head + foot board
  D.rect(gg, -2.9, 0.6, 5.8, 0.4, 0.05);                                                                                // frame
  gg.fillStyle = ink('#f1ebe0'); D.rect(gg, -2.7, 1.0, 5.4, 0.35, 0.1);                                               // mattress
  gg.fillStyle = ink('#fbf7ee'); D.ell(gg, -2.0, 1.6, 0.72, 0.36);                                                     // pillow
  gg.fillStyle = ink('#4a3020'); D.ell(gg, -2.12, 1.98, 0.46, 0.34); gg.fillStyle = ink(C.skin); D.ell(gg, -1.82, 1.84, 0.4, 0.36);   // hair, face
  gg.fillStyle = ink('#3a2a1e', 'print'); D.rect(gg, -1.84, 1.9, 0.16, 0.035); D.rect(gg, -1.58, 1.9, 0.16, 0.035); D.rect(gg, -1.72, 1.66, 0.18, 0.03);  // closed eyes
  gg.fillStyle = ink(C.blanket); D.poly(gg, [[-1.6, 1.3], [2.65, 1.3], [2.6, 1.85], [-0.2, 2.05], [-1.55, 1.82]]);      // blanket over her
  gg.fillStyle = ink('#bfae8c', 'print'); for (let i = 0; i < 5; i++) D.rect(gg, -1.2 + i * 0.8, 1.35, 0.05, 0.55);
}, { w: 6.6, h: 3.4, name: 'bett' });
// archive box (grey-blue, lid, label)
const boxPts = P2.fromDrawing((g) => { D.rect(g, -1.8, 0, 3.6, 2.6, 0.06); D.rect(g, -1.9, 2.5, 3.8, 0.4, 0.05); }, { w: 4, h: 3, name: 'box' });
const boxPaint = (P) => { P.gradient(P2.shade(C.box, 0.1), P2.shade(C.box, -0.12), 0.5); P.felt(0.5);
  P.layer((g) => { g.fillRect(-1.9, 2.5, 3.8, 0.4); }, P2.shade(C.box, -0.18), { lip: 0.6 });
  P.layer((g) => { g.fillRect(-1.1, 1.0, 2.2, 0.85); }, '#f4ecd8', { lip: 0.8, shadow: 1 });
  lettered('M. Curie', { size: 0.42, y: 1.42 / 3, col: C.ink })(P); P.innerShade('#30363c', { alpha: 0.3, blurPx: 6 }); };
// the permit: a cream card with "Sondererlaubnis" and a red round stamp
const permitPts = P2.fromDrawing((g) => { D.rect(g, -0.09, 0, 0.18, 1.0); D.rect(g, -2.6, 0.9, 5.2, 3.3, 0.12); }, { w: 5.4, h: 4.4, name: 'erlaubnis' });
const permitPaint = (P) => { plain('#8a6440')(P);
  P.layer((g) => { g.beginPath(); g.roundRect(-2.52, 0.98, 5.04, 3.14, 0.1); g.fill(); }, '#f7f0de', { lip: 1, shadow: 1 });
  lettered('Sondererlaubnis', { size: 0.66, y: 3.55 / 4.4, col: C.ink })(P);
  P.layer((g) => { for (let i = 0; i < 3; i++) g.fillRect(-2.1, 2.55 - i * 0.42, 2.6, 0.07); }, '#9a9286', { lip: 0.2 });
  P.layer((g) => { g.beginPath(); g.arc(1.55, 1.85, 0.72, 0, 7); g.fill(); }, C.stamp, { lip: 0.5 });
  P.layer((g) => { g.beginPath(); g.arc(1.55, 1.85, 0.52, 0, 7); g.fill(); }, '#f7f0de', { lip: 0.2 });
  P.layer((g) => { g.beginPath(); g.arc(1.55, 1.85, 0.42, 0, 7); g.fill(); }, C.stamp, { lip: 0.2 });
  lettered('OK', { size: 0.4, x: (1.55 + 2.7) / 5.4, y: 1.85 / 4.4, col: '#f7f0de' })(P); };
// an open notebook on a stand
const openBookPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, 1.75); D.poly(g, [[-2.3, 1.3], [0, 1.6], [2.3, 1.3], [2.3, 3.6], [0, 3.9], [-2.3, 3.6]]); }, { w: 4.8, h: 4.1, name: 'offenes heft' });
const openBookPaint = (P) => { plain('#5a3a2a')(P);
  P.layer((g) => { g.beginPath(); g.moveTo(-2.15, 1.42); g.lineTo(-0.05, 1.7); g.lineTo(-0.05, 3.78); g.lineTo(-2.15, 3.5); g.closePath(); g.fill(); g.beginPath(); g.moveTo(2.15, 1.42); g.lineTo(0.05, 1.7); g.lineTo(0.05, 3.78); g.lineTo(2.15, 3.5); g.closePath(); g.fill(); }, '#f6efdc', { lip: 1, shadow: 1 });
  P.draw((g) => { g.strokeStyle = 'rgba(60,60,90,0.65)'; g.lineWidth = 0.045; for (let i = 0; i < 6; i++) { const y = 3.3 - i * 0.28; g.beginPath(); g.moveTo(-1.95, y - 0.04); for (let x = -1.95; x < -0.3; x += 0.12) g.lineTo(x, y + Math.sin(x * 9 + i) * 0.04 + (x + 2) * 0.03); g.stroke(); g.beginPath(); g.moveTo(0.3, y + 0.04); for (let x = 0.3; x < 1.95; x += 0.12) g.lineTo(x, y + Math.sin(x * 11 + i) * 0.04 - x * 0.03); g.stroke(); } });
  P.glow((g) => { g.globalAlpha = 0.25; g.fillRect(-2.15, 1.42, 4.3, 2.4); }); };
// a Nobel medal on a stick: gold disc, "Nobel", a ribbon
const medalPts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, 1.2); D.ell(g, 0, 2.3, 1.1, 1.1); D.poly(g, [[-0.5, 3.2], [0.5, 3.2], [0.75, 4.2], [-0.75, 4.2]]); }, { w: 2.4, h: 4.4, name: 'medaille' });
const medalPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.moveTo(-0.5, 3.2); g.lineTo(0.5, 3.2); g.lineTo(0.75, 4.2); g.lineTo(-0.75, 4.2); g.closePath(); g.fill(); }, C.blue, { lip: 0.8 });
  P.layer((g) => { g.beginPath(); g.arc(0, 2.3, 1.1, 0, 7); g.fill(); }, C.gold, { lip: 1, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.arc(0, 2.3, 0.85, 0, 7); g.fill(); }, C.goldL, { lip: 0.5 });
  lettered('Nobel', { size: 0.5, y: 2.3 / 4.4, col: '#6e5020' })(P); P.innerShade('#6e5020', { alpha: 0.3, blurPx: 6 }); };

// ---------------------------------------------------------------- the world (stands before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
// library: two tall bookcases behind the reading table, a lamp, a window
const shelfPaint = (P) => { const { box } = P; P.gradient(C.shelf, C.shelfD, 0.5); P.felt(0.5);
  const bc = ['#7a2e2a', '#2e4a3a', '#3a3e5a', '#8a6a3a', '#5a3a2a', '#2e3442', '#6a5a3a'];
  P.draw((g) => { let s = 11; const rr = () => (s = (s * 9301 + 49297) % 233280) / 233280;
    for (let row = 0; row < 6; row++) { const y0 = 0.5 + row * 1.15; g.fillStyle = '#3a2616'; g.fillRect(box.x0 + 0.2, y0 - 0.1, box.w - 0.4, 0.1);
      for (let x = box.x0 + 0.3; x < box.x1 - 0.4;) { const w = 0.14 + rr() * 0.16, h = 0.75 + rr() * 0.25; g.fillStyle = bc[Math.floor(rr() * bc.length)]; g.fillRect(x, y0, w, h); g.fillStyle = 'rgba(240,220,170,0.5)'; g.fillRect(x + w * 0.3, y0 + h * 0.6, w * 0.4, 0.05); x += w + 0.02; } } });
  P.innerShade('#1a0e06', { alpha: 0.35, blurPx: 8 }); };
for (const x of [-6.5, 0, 6.5]) add(H.popup(P2.shape.rect(6.2, 7.4), shelfPaint, { x: LIB.x + x, z: LIB.z - 7.0, yaw: 0, res: 0.9 }));
const lampPts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, 3.4); D.poly(g, [[-0.7, 3.3], [0.7, 3.3], [0.4, 4.0], [-0.4, 4.0]]); }, { w: 1.6, h: 4.2, name: 'lampe' });
add(H.popup(lampPts, (P) => { plain('#3a4a3a')(P); P.layer((g) => { g.beginPath(); g.moveTo(-0.7, 3.3); g.lineTo(0.7, 3.3); g.lineTo(0.4, 4.0); g.lineTo(-0.4, 4.0); g.closePath(); g.fill(); }, '#2f6a4a', { lip: 1 }); }, { x: LIB.x - 4.2, z: LIB.z - 1.6, yaw: 0.1 }));
// lab: a shed wall with windows, a workbench with flasks, shelves of jars
add(H.popup(null, null, { node: boxFold({ w: 16, d: 4, wallH: 5.6, roofH: 1.4, paper: H.paper, seed: 41, print: H.cardOpts(LAB.x, LAB.z - 7), paints: {
  front: (P) => { plain(C.shed)(P); P.felt(0.6);
    P.layer((g) => { for (const x of [-5.5, -1.2, 3.1]) g.fillRect(x, 2.2, 2.4, 2.4); }, '#e9eef0', { lip: 0.9, shadow: 1 });
    P.layer((g) => { for (const x of [-5.5, -1.2, 3.1]) { g.fillRect(x + 1.15, 2.2, 0.1, 2.4); g.fillRect(x, 3.35, 2.4, 0.1); } }, '#6e5a44', { lip: 0.3 });
    P.layer((g) => { for (let x = -7.8; x < 8; x += 1.3) g.fillRect(x, 0, 0.06, 5.6); }, C.shedD, { lip: 0.1 }); },
  gable: plain(C.shedD), roof: plain('#8e8a86') } }), height: 7.0, x: LAB.x, z: LAB.z - 7, yaw: 0, self: false }));
const benchPts = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.woodD); D.rect(gg, -3.2, 0, 0.25, 2.2); D.rect(gg, 2.95, 0, 0.25, 2.2); D.rect(gg, -3.1, 0.6, 6.2, 0.14);
  gg.fillStyle = ink(C.wood); D.rect(gg, -3.4, 2.1, 6.8, 0.3, 0.05);
  gg.fillStyle = ink(C.glass); D.ell(gg, -2.3, 2.75, 0.4, 0.38); D.rect(gg, -2.42, 3.0, 0.24, 0.6); D.rect(gg, 2.0, 2.4, 0.5, 1.0, 0.08); D.rect(gg, 2.7, 2.4, 0.35, 0.8, 0.08);   // flasks
  gg.fillStyle = ink('#8a5a3a'); D.rect(gg, -0.9, 2.4, 1.6, 0.5, 0.1); gg.fillStyle = ink(C.rock, 'print'); D.ell(gg, -0.1, 2.85, 0.6, 0.18);   // a dish with black rock
  gg.fillStyle = ink('#7a7a80'); D.rect(gg, 0.9, 2.4, 0.12, 1.4); D.ell(gg, 0.96, 3.85, 0.25, 0.12);                    // a burner
}, { w: 7.2, h: 4.2, name: 'werkbank' });
add(H.popup(benchPts[0], benchPts[1], { x: LAB.x + 3.5, z: LAB.z - 3.6, yaw: 0 }));
// bedroom: a wardrobe and a window
add(H.popup(P2.shape.rect(3.2, 5.4), (P) => { plain('#7a5636')(P); P.layer((g) => { g.fillRect(-1.4, 0.3, 1.3, 4.8); g.fillRect(0.1, 0.3, 1.3, 4.8); }, '#8e6a46', { lip: 0.6 }); }, { x: BED.x - 6, z: BED.z - 5, yaw: 0.1 }));
add(H.popup(P2.shape.rect(3.0, 3.0), (P) => { plain('#efe7d6')(P); P.layer((g) => { g.fillRect(-1.3, -1.3 + 1.5, 2.6, 2.6); }, '#d7e4ea', { lip: 0.9 }); P.layer((g) => { g.fillRect(-0.05, 0.2, 0.1, 2.6); g.fillRect(-1.3, 1.45, 2.6, 0.1); }, '#8a7a66', { lip: 0.3 }); }, { x: BED.x + 3, z: BED.z - 5, yaw: -0.05 }));
add(H.popup(P2.shape.rect(22, 6.0), (P) => { plain('#e6d8be')(P); P.marks('dot', { color: '#c8a888', alpha: 0.35, size: 0.1, density: 0.25 }); }, { x: BED.x, z: BED.z - 6.2, yaw: 0, res: 0.7 }));

// ---------------------------------------------------------------- the staged cast, scene by scene
const tableA = tableStack(4); const tableAglow = stackGlow(tableA);
// hook + strahlen: the notebooks on the reading table, a "Nicht anfassen" sign, faint waves
const H_tisch = piece(tableAglow[0], tableAglow[1], LIB.x, LIB.z, 0, { res: 1.3 }); H.glowing(H_tisch.group);
const [nichtPts, nichtPaint] = signCard(['Nicht', 'anfassen!'], { w: 2.7, h: 1.7, post: 0.35, size: 0.56, accent: C.stamp });
const H_nicht = piece(nichtPts, nichtPaint, LIB.x + 1.3, LIB.z + 2.4, -0.06, { res: 1.3 });
const WAV_A = waves(LIB.x, LIB.z - 0.4, 3.3, [1.55, 2.1, 2.65]);
const [jahrePts, jahrePaint] = signCard(['über 100', 'Jahre'], { w: 2.7, h: 1.7, post: 0.35, size: 0.56, accent: C.blue });
const H_jahre = piece(jahrePts, jahrePaint, LIB.x - 1.4, LIB.z + 2.4, 0.06, { res: 1.3 });
// name + labor: Marie in front of her lab shed, Pierre, the rock pile, "Paris 1900", a question
const H_marieN = stand(marie(true), LAB.x - 1.0, LAB.z + 2.4, 0.0, { h: 4.2 });
const [parisPts, parisPaint] = signCard(['Paris 1900'], { w: 3.8, h: 1.2, post: 5.0, size: 0.62, accent: C.blue });
const H_paris = piece(parisPts, parisPaint, LAB.x - 0.2, LAB.z - 0.4, 0.0, { res: 1.3 });
const H_marieL = stand(marie(), LAB.x - 1.4, LAB.z + 2.4, 0.05, { h: 4.2 });
const H_pierre = stand(pierre(true), LAB.x + 0.9, LAB.z + 2.2, -0.05, { h: 4.2 });
const H_rock = piece(rockPts, rockPaint, LAB.x - 0.8, LAB.z + 4.9, 0.05, { res: 1.2 });
const H_qL = piece(discPts(0.75, 0.5, 'qL'), discPaint('?', 0.75, 0.5, '#1f4f7a'), LAB.x + 1.6, LAB.z + 4.9, -0.05, { res: 1.3 });
// stoffe / radioaktiv / strahlung: two jars on stands, the radiation sign, waves, a man who feels ill
const JR = jarPiece('Radium', C.glow), JP = jarPiece('Polonium', '#c8f0a0');
const jarsAt = (dx, dz) => [piece(JR[0], JR[1], LAB.x - 1.4 + dx, LAB.z + 3.0 + dz, 0.02, { res: 1.4 }), piece(JP[0], JP[1], LAB.x + 1.0 + dx, LAB.z + 3.0 + dz, -0.02, { res: 1.4 })];
const [H_jarR, H_jarP] = jarsAt(0, 0); H.glowing(H_jarR.group); H.glowing(H_jarP.group);
const H_tref = piece(discPts(1.0, 3.7, 'tref'), trefoilPaint(1.0, 3.7), LAB.x - 0.2, LAB.z + 1.0, 0.0, { res: 1.3 });
const WAV_L = waves(LAB.x - 0.2, LAB.z + 2.7, 2.6, [1.6, 2.15, 2.7]);
const H_kranker = stand(figure('Mann', drawKranker, { h: 3.8, side: '#8a8a8e' }), LAB.x + 2.9, LAB.z + 4.2, -0.1, { h: 4.0 });
// niemand: Marie and Pierre, happy, beside the jars
const H_marieH = stand(marie(), LAB.x - 2.45, LAB.z + 3.9, 0.06, { h: 4.2 });
const H_pierreH = stand(pierre(), LAB.x + 2.2, LAB.z + 3.9, -0.06, { h: 4.2 });
// handschuhe: Marie at the standing desk, a glove crossed out
const PULT = pultPiece();
const H_pult = piece(PULT[0], PULT[1], LAB.x - 6.25, LAB.z + 4.4, 0.04, { res: 1.4 });
const H_glove = piece(glovePts, glovePaint, LAB.x - 3.7, LAB.z + 3.8, -0.04, { res: 1.3, scale: 0.85 });
// nachts: the jar shelf glows in the dark, Marie smiling
const jarsN = [[-0.95, 'Radium', C.glow], [0.95, 'Polonium', '#c8f0a0']].map(([dx, l, c]) => { const j = jarPiece(l, c); const h = piece(j[0], j[1], LAB.x + 9.7 + dx, LAB.z + 3.2, -0.03, { res: 1.3 }); H.glowing(h.group); return h; });
for (const dx of [-1.6, 0, 1.6]) H.lamp(LAB.x + 9.5 + dx, 2.3, LAB.z + 3.6, 1.0, 7);
const H_marieNacht = stand(marie(), LAB.x + 7.1, LAB.z + 4.3, 0.04, { h: 4.2 });
// kleben: the desk, a chair, a notebook: glowing spots pop on them
const H_pultK = piece(P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(C.wood); D.poly(gg, [[-1.5, 1.75], [1.5, 1.75], [1.5, 1.55], [-1.5, 1.35]]); gg.fillStyle = ink(C.woodD); D.rect(gg, -1.3, 0, 0.22, 1.62); D.rect(gg, 1.08, 0, 0.22, 1.72); D.rect(gg, -1.4, 0.5, 2.8, 0.14);
  gg.fillStyle = ink('#f6efdc'); D.poly(gg, [[-1.0, 1.7], [1.0, 1.7], [1.0, 2.05], [-1.0, 2.05]]); gg.fillStyle = ink('#3d4a3a', 'print'); D.rect(gg, -0.04, 1.7, 0.08, 0.35); }, { w: 3.4, h: 2.3, name: 'pult leer' })[0],
  P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(C.wood); D.poly(gg, [[-1.5, 1.75], [1.5, 1.75], [1.5, 1.55], [-1.5, 1.35]]); gg.fillStyle = ink(C.woodD); D.rect(gg, -1.3, 0, 0.22, 1.62); D.rect(gg, 1.08, 0, 0.22, 1.72); D.rect(gg, -1.4, 0.5, 2.8, 0.14);
  gg.fillStyle = ink('#f6efdc'); D.poly(gg, [[-1.0, 1.7], [1.0, 1.7], [1.0, 2.05], [-1.0, 2.05]]); gg.fillStyle = ink('#3d4a3a', 'print'); D.rect(gg, -0.04, 1.7, 0.08, 0.35); }, { w: 3.4, h: 2.3, name: 'pult leer' })[1],
  LAB.x - 6.3, LAB.z + 4.4, 0.04, { res: 1.4 });
const H_chair = piece(chairPts, plain(C.wood), LAB.x - 3.7, LAB.z + 4.3, -0.06, { res: 1.3 });
const SPOTS = [[-6.9, 4.5, 0.38, 1.6], [-5.8, 4.5, 0.3, 1.85], [-3.8, 4.4, 0.36, 1.25], [-3.6, 4.4, 0.28, 2.55], [-5.0, 4.9, 0.3, 0.02], [-7.4, 4.6, 0.26, 0.6]].map(([dx, dz, r, lift], i) => { const h = piece(spotPts(r), spotPaint, LAB.x + dx, LAB.z + dz, 0.05 * i, { res: 1.2 }); H.glowing(h.group); h.lift = lift; return h; });
// krank: Marie in bed, the year
const BEDP = bedPiece();
const H_bed = piece(BEDP[0], BEDP[1], BED.x, BED.z + 1.0, 0.0, { res: 1.6, scale: 0.68 });
const [jahrPts, jahrPaint] = signCard(['1934'], { w: 2.4, h: 1.2, post: 3.4, size: 0.74, accent: C.ink });
const H_1934 = piece(jahrPts, jahrPaint, BED.x + 0.9, BED.z - 0.8, -0.04, { res: 1.3 });
// bibliothek: notebooks on the table, then the archive box covers them; sign "Bibliothek in Paris"
const tableB = tableStack(3);
const H_tischB = piece(tableB[0], tableB[1], LIB.x, LIB.z + 0.2, 0, { res: 1.3 });
const H_box = piece(boxPts, boxPaint, LIB.x, LIB.z + 0.9, 0, { res: 1.3 });
const [bibPts, bibPaint] = signCard(['Bibliothek', 'in Paris'], { w: 4.0, h: 1.8, post: 4.3, size: 0.6, accent: C.blue });
const H_bib = piece(bibPts, bibPaint, LIB.x, LIB.z - 1.6, 0.0, { res: 1.3 });
// erlaubnis: a reader at the table, the permit
const H_leser = stand(figure('Leser', drawLeser, { h: 3.7, side: C.blue }), LIB.x - 2.0, LIB.z + 1.8, 0.08, { h: 4.0 });
const H_permit = piece(permitPts, permitPaint, LIB.x + 1.15, LIB.z + 2.4, -0.04, { res: 1.8, scale: 0.62 });
// frage: the open notebook and a question mark
const H_book = piece(openBookPts, openBookPaint, LIB.x - 0.2, LIB.z + 2.2, 0.02, { res: 1.5 }); H.glowing(H_book.group);
const H_frage = piece(discPts(1.05, 3.9, 'frage'), discPaint('?', 1.05, 3.9, '#1f4f7a'), LIB.x + 1.5, LIB.z + 0.4, -0.04, { res: 1.4 });
// cta: Marie, two Nobel medals, the podcast logo, "Link in der Bio"
const H_marieZ = stand(marie(true), END.x - 1.8, END.z + 0.8, 0.03, { h: 4.2 });
const H_med1 = piece(medalPts, medalPaint, END.x + 0.45, END.z + 0.4, 0.0, { res: 1.4 });
const H_med2 = piece(medalPts, medalPaint, END.x + 2.45, END.z + 0.4, -0.02, { res: 1.4 });
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const H_logo = piece(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); },
  END.x + 0.2, END.z - 1.6, 0.0, { res: 2.2 });
const [bioPts, bioPaint] = signCard(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.9, size: 0.66, col: '#f6efe0', accent: C.blue });
const H_bio = piece(bioPts, bioPaint, END.x + 0.1, END.z + 3.0, 0.0, { res: 1.3 });

// ---------------------------------------------------------------- fill: plants and stools around the edges
const bushPrint = (col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.15), 0.3); P.felt(0.5); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.35, blurPx: 8 }); };
const potPts = P2.fromDrawing((g) => { D.poly(g, [[-0.5, 0], [0.5, 0], [0.65, 0.9], [-0.65, 0.9]]); D.ell(g, 0, 1.9, 1.0, 1.1); }, { w: 2.2, h: 3.1, name: 'pflanze' });
const potPaint = (P) => { bushPrint(C.green)(P); P.layer((g) => { g.beginPath(); g.moveTo(-0.5, 0); g.lineTo(0.5, 0); g.lineTo(0.65, 0.9); g.lineTo(-0.65, 0.9); g.closePath(); g.fill(); }, '#b8693e', { lip: 0.8 }); };
for (const [x, z] of [[LIB.x - 11, LIB.z - 4], [LIB.x + 11, LIB.z - 4], [BED.x + 8, BED.z - 3], [END.x - 8, END.z - 4], [END.x + 8, END.z - 4], [LAB.x + 11, LAB.z - 6]]) add(H.popup(potPts, potPaint, { x, z, yaw: 0.1 }));

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 34, wind: [0.4, 0.2] });
life.motes({ count: 50, colors: ['#f6eedc', '#e2d6bc'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(0, 0, 2);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_tisch, H_nicht, ...WAV_A.slice(0, 2)];
H.cue(0.05, () => {
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  for (const h of FIRST) H.fold(h, true, 0.3);
});
const shot = (id) => [S0(id), S1(id)];
// [handle, cue (film time, null = stands from the pre-roll), visible from, visible until]
const pre = (h, id, until = id) => [h, S0(id) - 0.6, S0(id), S1(until)];        // stands silently when the shot opens
const pop = (h, id, key, lead = LEAD, until = id) => [h, V(id, key, lead), 0, S1(until)];   // pops on its word
const STAGED = [
  [H_tisch, null, 0, S1('strahlen')], [H_nicht, null, 0, S1('strahlen')], [WAV_A[0], null, 0, S1('strahlen')], [WAV_A[1], null, 0, S1('strahlen')],
  ...WAV_A.slice(2).map((h, i) => pop(h, 'strahlen', 'strahlen', LEAD - i * 0.1)), pop(H_jahre, 'strahlen', 'hundert'),
  pre(H_marieN, 'name'),
  pre(H_marieL, 'labor'), pop(H_paris, 'labor', 'paris'), pop(H_pierre, 'labor', 'mann'), pop(H_rock, 'labor', 'gestein'), pop(H_qL, 'labor', 'unsichtbar'),
  pop(H_jarR, 'stoffe', 'radium', LEAD, 'strahlung'), pop(H_jarP, 'stoffe', 'polonium', LEAD, 'strahlung'),
  [H_jarR, null, S0('niemand'), S1('niemand')], [H_jarP, null, S0('niemand'), S1('niemand')],
  pop(H_tref, 'radioaktiv', 'radioaktiv'), ...WAV_L.map((h, i) => [h, V('radioaktiv', 'radioaktiv', LEAD - 0.12 - i * 0.07), 0, S1('strahlung')]),
  pop(H_kranker, 'strahlung', 'krank'),
  pre(H_marieH, 'niemand'), pre(H_pierreH, 'niemand'),
  pre(H_pult, 'handschuhe'), pop(H_glove, 'handschuhe', 'handschuhe'),
  ...jarsN.map((h) => pre(h, 'nachts')), pre(H_marieNacht, 'nachts'),
  pre(H_pultK, 'kleben'), pre(H_chair, 'kleben'), ...SPOTS.map((h, i) => [h, V('kleben', i < 3 ? 'kleben' : 'anfasst', LEAD - (i % 3) * 0.16), 0, S1('kleben')]),
  pre(H_bed, 'krank'), pop(H_1934, 'krank', 'stirbt'),
  pre(H_tischB, 'bibliothek'), pop(H_box, 'bibliothek', 'geschuetzt'), pop(H_bib, 'bibliothek', 'bibliothek'),
  pre(H_leser, 'erlaubnis'), pop(H_permit, 'erlaubnis', 'erlaubnis'),
  ...(SC.frage ? [pre(H_book, 'frage'), pop(H_frage, 'frage', 'heft')] : []),   // the question is optional (not spoken on 04.12.)
  [H_marieZ, V('cta', 'marie', LEAD), 0, S1('cta') + 1], [H_med1, V('cta', 'zwei', LEAD), 0, S1('cta') + 1], [H_med2, V('cta', 'nobelpreise', LEAD), 0, S1('cta') + 1],
  [H_logo, V('cta', 'podcast', LEAD + 0.1), 0, S1('cta') + 1], [H_bio, V('cta', 'link', LEAD), 0, S1('cta') + 1],
];
for (const s of STAGED) s[0]._vis0 = Math.min(s[0]._vis0 ?? 1e9, s[2] || s[1] || 0);
const CUED = new Set();
for (const [h, t] of STAGED) if (t != null && !CUED.has(h)) { CUED.add(h); H.cue(t, () => {
  if (t < (h._vis0 ?? 0) - 0.3) { h.onStart = null; h.reset(1); }
  else H.fold(h, true);
}); }
const VIS = new Map(); for (const [h, t, a, b] of STAGED) { const from = a || t || 0; (VIS.get(h) || VIS.set(h, []).get(h)).push([from, b]); }
const ease = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
const hop = (t, a, d = 0.42, hgt = 0.45) => (t > a && t < a + d ? Math.sin((t - a) / d * Math.PI) * hgt : 0);
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // waves breathe outward (scale) so they read as radiating
  for (const [set, c] of [[WAV_A, 0], [WAV_L, 1]]) for (const h of set) { const k = 1 + 0.06 * Math.sin(t * 3.2 - h.r * 1.4 + c); h.group.scale.setScalar(k); }
  // strahlung: on "Strahlung" the lab waves grow toward the man
  const kg = ease(V('strahlung', 'strahlung', 0.1), V('strahlung', 'sieht', 0), t);
  for (const h of WAV_L) { const s = (1 + 0.06 * Math.sin(t * 3.2 - h.r * 1.4 + 1)) * (1 + 0.2 * kg); h.group.scale.setScalar(s); }
  // niemand: both hop happily on "niemand"
  place(H_marieH, 0, 0, hop(t, V('niemand', 'niemand', 0.05))); place(H_pierreH, 0, 0, hop(t, V('niemand', 'niemand', -0.1)));
  // nachts: Marie hops once on "wunderschoen"
  place(H_marieNacht, 0, 0, hop(t, V('nachts', 'wunderschoen', 0.05), 0.45, 0.35));
  // kleben: spots sit on the things (lifted to the desk / chair / notebook height)
  for (const h of SPOTS) place(h, 0, 0, h.lift);
  // the reader steps up to the table
  const kl = ease(S0('erlaubnis'), V('erlaubnis', 'erlaubnis', 0), t); place(H_leser, 0.5 * kl, -0.3 * kl);
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',       [LIB.x, 2.2, LIB.z + 0.8], 0.0, 24, 18.5, 17.3, 'day'],
  ['strahlen',   [LIB.x, 2.5, LIB.z + 0.8], -0.03, 23, 20.5, 19.3, 'day'],
  ['name',       [LAB.x - 1.0, 2.4, LAB.z + 2.4], 0.05, 24, 12.5, 11.5, 'day'],
  ['labor',      [LAB.x + 0.0, 3.0, LAB.z + 2.6], 0.0, 25, 19.5, 18.3, 'day'],
  ['stoffe',     [LAB.x - 0.2, 2.6, LAB.z + 3.0], -0.04, 22, 13.0, 12.0, 'day'],
  ['radioaktiv', [LAB.x - 0.2, 3.1, LAB.z + 2.6], 0.02, 23, 18.5, 17.5, 'day'],
  ['strahlung',  [LAB.x + 0.15, 2.8, LAB.z + 3.0], -0.02, 24, 23.0, 22.0, 'day'],
  ['niemand',    [LAB.x - 0.1, 2.5, LAB.z + 3.4], 0.03, 24, 20.5, 19.5, 'day'],
  ['handschuhe', [LAB.x - 5.0, 1.3, LAB.z + 4.2], 0.02, 24, 18.5, 17.5, 'day'],
  ['nachts',     [LAB.x + 8.85, 2.4, LAB.z + 3.6], -0.02, 23, 19.0, 18.0, 'night'],
  ['kleben',     [LAB.x - 5.3, 1.7, LAB.z + 4.4], -0.04, 26, 17.0, 16.0, 'day'],
  ['krank',      [BED.x + 0.1, 2.0, BED.z + 1.0], 0.03, 30, 14.5, 13.5, 'day'],
  ['bibliothek', [LIB.x, 3.4, LIB.z + 0.4], 0.05, 23, 19.0, 18.0, 'day'],
  ['erlaubnis',  [LIB.x + 0.1, 2.5, LIB.z + 2.0], -0.02, 23, 18.0, 17.0, 'day'],
  ['frage',      [LIB.x + 0.3, 3.1, LIB.z + 1.6], 0.04, 23, 16.5, 15.5, 'day'],
  ['cta',        [END.x + 0.2, 3.6, END.z + 0.6], 0.0, 24, 23.5, 22.5, 'day'],
];
const SHOT = SHOTS.filter((r) => SC[r[0]]).map(([id, tgt, az, pitch, d0, d1, mood]) => ({ id, tgt, az, pitch, d0, d1, mood, a: S0(id), b: S1(id) }));
const LIFE_AT = { current: LIFE0.clone() };
let moodNow = null;
function cam(t) {
  const s = SHOT.find((x) => t < x.b) || SHOT[SHOT.length - 1];
  const u = Math.min(1, Math.max(0, (t - s.a) / Math.max(0.3, s.b - s.a)));
  let dist = s.d0 + (s.d1 - s.d0) * (u * u * (3 - 2 * u) * 0.6 + u * 0.4);
  const az = s.az + 0.05 * (u - 0.5);
  if (s.id === 'hook') { const z = Math.min(1, Math.max(0, (t - PRE) / 0.3)); dist *= 1 + 0.75 * Math.pow(1 - z, 3); }   // 0.3 s zoom-in on the first frame
  return { s, tgt: s.tgt, pos: polarCameraPos({ target: s.tgt, azim: az, pitchDeg: s.pitch, dist, time: t, drift: 0.04 }) };
}
H.setCameraController((t, dt, ctx) => {
  const c = cam(t);
  ctx.target.set(...c.tgt); ctx.camera.position.set(...c.pos); ctx.camera.lookAt(ctx.target);
  ctx.fitShadow(ctx.lights, ctx.target);
  LIFE_AT.current.set(c.tgt[0], 0, c.tgt[2]);
  if (c.s.mood !== moodNow) { moodNow = c.s.mood; if (t > 0.01) H.mixMood(moodNow); }
  ctx.post.o.focusBand = 0.42; ctx.post.o.maxBlur = 12; ctx.post.apply?.();
});
H.onRestart(() => { moodNow = null; });
H.start();
window.__NAMED = { H_1934, H_bed, H_bib, H_bio, H_book, H_box, H_chair, H_frage, H_glove, H_jahre, H_kranker, H_leser, H_logo, H_marieH, H_marieL, H_marieN, H_marieNacht, H_marieZ, H_med1, H_med2, H_nicht, H_paris, H_permit, H_pierre, H_pierreH, H_pult, H_pultK, H_qL, H_rock, H_tisch, H_tischB, H_tref, WAV_A, WAV_L, jarsN, SPOTS }; window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
