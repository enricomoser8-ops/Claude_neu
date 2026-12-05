// Stanislaw Petrow glaubt dem Computer nicht - Papercraft-Short 05.12. (key petrow), 9:16, 30 fps, gebaut mit dem
// papercraft-Skill (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-curie. Alle Zeiten kommen aus
// data/timeline.json (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am
// Satzanfang, Aufpoppen auf den Stichwoertern (Papiergeraeusch nur dort).
//
// PAPER SPEC
// BRIEF   Kalter Krieg, ruhig erzaehlt. Ein Papier-Globus. Ein Bunker bei Moskau: Betonwand, grosse Konsole mit
//         Bildschirm (Weltkarte), Petrow in Uniform mit Schirmmuetze. Eine Landkarte mit USA und Sowjetunion, zwei Flaggen
//         mit "Kalter Krieg"-Schild. Nachts: rotes Alarmlicht, auf dem Bildschirm poppen 1 bis 5 Raketen-Symbole.
//         Petrow denkt ("nur 5?"), drueckt den "Fehler"-Knopf, hat recht (Haken). Ein Satellit, Sonne, Papierwolken mit
//         Glitzern. "Belohnung" durchgestrichen, ein Stapel Papierkram. Ein Fragezeichen. Schluss: Petrow, Logo.
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: der Globus.
// STOCK   Karton, Packpapier, Beton-Grau, Olivgruen.
// PALETTE Papier #d9cdb4, Beton #8d9290/#a9adaa, Konsole #5d6b70/#6d7a80, Bildschirm #1c2a22/#7fd49a, Uniform #5f6b4a,
//         Hose #3e4532, Muetzenband #a8322a, Haut #ecc8a2, Haar #3a2a1e, Meer #7fb0d0, Land #c9b27a/#a9c07a,
//         Alarm #e2382c, Gold #d4a940, Himmel #cfe3ee.
// LIGHT   weiches Tageslicht von links (Fill 0,9); Nacht (night) fuer Alarm und Raketen: Bildschirm und Alarmlicht leuchten.
// LENS    fov 26 (kurze Seite), Pitch 22-28, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Kartenpapier am Globus, Betonfliesen im Bunker, gedruckte Landkarte, Himmelsfeld, helles Schlussfeld.
// MOTION  Welt steht beim ersten Bild; Requisiten poppen auf den Stichwoertern auf; Alarmlicht pulsiert; kein Knall.
// LIFE    Staub im Licht, Wolkenschatten.
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { makeCard } from 'papercraft/lib/paperkit-3d.js';
import { polarCameraPos } from 'papercraft/lib/paper-motion.js';
import { createLife } from 'papercraft/lib/paper-life.js';
import { createHarness, MOODS } from './harness.js';

const TL = await (await fetch('./data/timeline.json', { cache: 'no-store' })).json();
const LOGO = await new Promise((res) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = './data/logo-ecke.png'; });
const PRE = TL.pre;
const SC = Object.fromEntries(TL.scenes.map((s) => [s.id, s]));
const V = (id, key, lead = 0) => PRE + (key ? (SC[id].k[key] ?? SC[id].start + 0.4) : SC[id].start) - lead;
const S0 = (id) => PRE + SC[id].start, S1 = (id) => PRE + SC[id].end;

const C = {
  ground: '#d9cdb4', washA: '#d2c4a6', washB: '#e4d9c2', ink: '#2e2118',
  concrete: '#8d9290', concreteL: '#a9adaa', concreteD: '#6f7472', tile: '#b4b6b0', tileD: '#9a9c96',
  desk: '#5d6b70', deskL: '#6d7a80', screen: '#1c2a22', scrLand: '#3f7a52', blip: '#ff6a4a',
  uni: '#5f6b4a', uniD: '#4a5538', trous: '#3e4532', band: '#a8322a', skin: '#ecc8a2', hair: '#3a2a1e', boot: '#1f1a16',
  sea: '#7fb0d0', seaD: '#6a9cbe', landA: '#c9b27a', landB: '#a9c07a', alarm: '#e2382c', gold: '#d4a940', goldL: '#ecc965',
  red: '#c8322a', usBlue: '#2f4a8a', sky: '#cfe3ee', cloud: '#f8f6f0', sun: '#f2c230', blue: '#2f5f9a', green: '#4f8a4a',
  wood: '#8f6a44', woodD: '#5e4430', paper: '#f4ecd8',
};
// night for the bunker: darker blue-grey, less saturated (the stock night turned the grey felt wall purple)
const NIGHTB = { ...MOODS.night, key: '#c4ccd8', ki: 1.35, fill: '#6e7c94', fi: 0.6, sky: '#46546e', skyG: '#1e232c', leak: '#2e3a4e',
  post: { ...MOODS.night.post, exposure: 0.9, tint: [0.97, 0.99, 1.02], saturation: 0.82, haze: '#141c28', vignetteColor: '#0c1016', shadowTint: '#1a2230' } };
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30, moods: { ...MOODS, nightb: NIGHTB },
  bounds: { x0: -56, x1: 46, z0: -24, z1: 40 },
  view: { yaw: 0, pitch: 32, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff4e2', keyIntensity: 3.0, fill: '#efe6d6', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4eee2', ground: '#c8b89a' },
  lens: { haze: '#e2d8c4', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(1983);

// areas
const MAP = { x: 0, z: 0 }, BUN = { x: -30, z: 2 }, LAND = { x: 30, z: 2 }, SKY = { x: 0, z: 26 }, END = { x: 30, z: 26 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  // globe corner: an old map paper with a compass rose
  torn([[MAP.x - 11, MAP.z - 8], [MAP.x + 11, MAP.z - 8], [MAP.x + 11, MAP.z + 9], [MAP.x - 11, MAP.z + 9]], '#e8dcc0', 'rgba(255,248,230,0.6)');
  g.strokeStyle = P2.rgba('#b09a70', 0.45); g.lineWidth = 0.05 * ppu;
  for (let x = MAP.x - 10; x <= MAP.x + 10; x += 2) { g.beginPath(); g.moveTo(X(x), Z(MAP.z - 7.6)); g.lineTo(X(x), Z(MAP.z + 8.6)); g.stroke(); }
  for (let z = MAP.z - 7; z <= MAP.z + 8; z += 2) { g.beginPath(); g.moveTo(X(MAP.x - 10.6), Z(z)); g.lineTo(X(MAP.x + 10.6), Z(z)); g.stroke(); }
  // bunker: concrete tiles
  torn([[BUN.x - 12, BUN.z - 9], [BUN.x + 12, BUN.z - 9], [BUN.x + 12, BUN.z + 9], [BUN.x - 12, BUN.z + 9]], C.tile, 'rgba(240,240,235,0.45)');
  for (let x = BUN.x - 11.6; x < BUN.x + 11.6; x += 1.6) for (let z = BUN.z - 8.6; z < BUN.z + 8.6; z += 1.6) {
    g.fillStyle = P2.rgba(r() < 0.5 ? C.tileD : '#c4c6c0', 0.45); g.fillRect(X(x + 0.05), Z(z + 0.05), 1.5 * ppu, 1.5 * ppu);
  }
  g.fillStyle = P2.rgba('#4a5a52', 0.35); g.fillRect(X(BUN.x - 4), Z(BUN.z - 0.5), 8 * ppu, 5 * ppu);   // a mat in front of the console
  // land: a printed map, sea and two land masses, a dashed line between them
  torn([[LAND.x - 12, LAND.z - 9], [LAND.x + 12, LAND.z - 9], [LAND.x + 12, LAND.z + 9], [LAND.x - 12, LAND.z + 9]], C.sea, 'rgba(240,248,255,0.5)');
  for (let k = 0; k < 40; k++) { g.strokeStyle = P2.rgba(C.seaD, 0.5); g.lineWidth = 0.05 * ppu; const x = LAND.x - 11 + r() * 22, z = LAND.z - 8 + r() * 16; g.beginPath(); g.arc(X(x), Z(z), 0.3 * ppu, 3.6, 5.8); g.stroke(); }
  g.fillStyle = C.landA; g.beginPath(); g.ellipse(X(LAND.x - 6.5), Z(LAND.z + 0.5), 4.6 * ppu, 6.4 * ppu, 0.2, 0, 7); g.fill();
  g.fillStyle = C.landB; g.beginPath(); g.ellipse(X(LAND.x + 6.8), Z(LAND.z + 0.2), 4.8 * ppu, 6.0 * ppu, -0.15, 0, 7); g.fill();
  // sky field: pale blue with soft white streaks
  torn([[SKY.x - 12, SKY.z - 9], [SKY.x + 12, SKY.z - 9], [SKY.x + 12, SKY.z + 9], [SKY.x - 12, SKY.z + 9]], C.sky, 'rgba(255,255,255,0.6)');
  for (let k = 0; k < 14; k++) { g.fillStyle = P2.rgba('#ffffff', 0.35); g.beginPath(); g.ellipse(X(SKY.x - 10 + r() * 20), Z(SKY.z - 8 + r() * 16), (1 + r() * 2) * ppu, 0.35 * ppu, 0, 0, 7); g.fill(); }
  // the end field: a pale card with a red border
  torn([[END.x - 10, END.z - 7], [END.x + 10, END.z - 7], [END.x + 10, END.z + 8], [END.x - 10, END.z + 8]], '#eee4cc', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.red, 0.5); g.lineWidth = 0.15 * ppu; g.strokeRect(X(END.x - 9.3), Z(END.z - 6.3), 18.6 * ppu, 13.6 * ppu);
});

// ---------------------------------------------------------------- prints
const plain = (c) => (P) => { P.gradient(P2.shade(c, 0.08), P2.shade(c, -0.1), 0.5); P.felt(0.5); P.innerShade(P2.shade(c, -0.5), { alpha: 0.25, blurPx: 6 }); };
const lettered = (txt, { col = C.ink, size = 0.5, y = 0.5, x = 0.5, font = 'Georgia, serif', weight = 'bold', maxW = 0.86 } = {}) => (P) => P.draw((g) => {
  const { box } = P; g.save(); g.translate(box.x0 + box.w * x, box.y0 + box.h * y); g.scale(1, -1);
  g.font = `${weight} ${size}px ${font}`; { const mw = g.measureText(txt).width, lim = box.w * maxW; if (mw > lim) g.font = `${weight} ${size * lim / mw}px ${font}`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
});
// text at a point in drawing units, fitted to a width in drawing units (for pieces whose box is wider than the label)
const textAt = (txt, cx, cy, size, wMax, col = C.ink, font = 'Georgia, serif') => (P) => P.draw((g) => {
  g.save(); g.translate(cx, cy); g.scale(1, -1); g.font = `bold ${size}px ${font}`;
  const mw = g.measureText(txt).width; if (mw > wMax) g.font = `bold ${size * wMax / mw}px ${font}`;
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
});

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

// Petrow, 1983: olive uniform with shoulder boards, belt, peaked cap with a red band.
// face: 'happy' | 'flat' | 'worried'; arm (his left on the card's right): 'down' | 'chin' | 'phone' | 'press'
function petrowBody(gg, ink, { face = 'happy', arm = 'down' } = {}) {
  gg.fillStyle = ink(C.trous); D.rect(gg, -0.34, 0.1, 0.28, 1.25, 0.08); D.rect(gg, 0.06, 0.1, 0.28, 1.25, 0.08);          // trousers
  gg.fillStyle = ink(C.boot); D.rect(gg, -0.4, 0, 0.36, 0.3, 0.08); D.rect(gg, 0.04, 0, 0.36, 0.3, 0.08);                 // boots
  gg.fillStyle = ink(C.uni); D.rect(gg, -0.58, 1.2, 1.16, 1.6, 0.18);                                                     // jacket
  gg.fillStyle = ink('#6b4a2a', 'print'); D.rect(gg, -0.58, 1.5, 1.16, 0.12); gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -0.08, 1.5, 0.16, 0.12);   // belt + buckle
  gg.fillStyle = ink(C.uniD, 'print'); for (const y of [1.8, 2.1, 2.4]) D.ell(gg, 0, y, 0.04, 0.04);                     // buttons
  gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -0.56, 2.66, 0.3, 0.1, 0.03); D.rect(gg, 0.26, 2.66, 0.3, 0.1, 0.03); // shoulder boards
  gg.fillStyle = ink('#e8e2d0'); D.poly(gg, [[-0.2, 2.8], [0.2, 2.8], [0, 2.38]]);                                       // shirt
  gg.fillStyle = ink('#2a2e22', 'print'); D.poly(gg, [[-0.06, 2.66], [0.06, 2.66], [0.05, 2.46], [-0.05, 2.46]]);       // tie
  gg.fillStyle = ink(C.uni); D.rect(gg, -0.8, 1.5, 0.22, 1.2, 0.09);                                                      // right arm, down
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.69, 1.48, 0.11, 0.11);
  gg.fillStyle = ink(C.uni);
  if (arm === 'down') { D.rect(gg, 0.58, 1.5, 0.22, 1.2, 0.09); gg.fillStyle = ink(C.skin); D.ell(gg, 0.69, 1.48, 0.11, 0.11); }
  if (arm === 'chin') { D.poly(gg, [[0.5, 2.72], [0.78, 2.6], [0.72, 1.92], [0.46, 1.98]]); D.poly(gg, [[0.48, 1.94], [0.72, 2.02], [0.28, 2.76], [0.1, 2.66]]); gg.fillStyle = ink(C.skin); D.ell(gg, 0.17, 2.76, 0.12, 0.11); }
  if (arm === 'phone') { D.poly(gg, [[0.5, 2.72], [0.78, 2.6], [0.8, 2.0], [0.56, 2.0]]); D.poly(gg, [[0.56, 2.0], [0.8, 2.06], [0.52, 3.0], [0.32, 2.92]]);
    gg.fillStyle = ink('#22201e'); D.poly(gg, [[0.3, 3.32], [0.46, 3.32], [0.5, 2.62], [0.34, 2.62]]); D.ell(gg, 0.38, 3.32, 0.12, 0.08); D.ell(gg, 0.42, 2.62, 0.12, 0.08);   // receiver
    gg.fillStyle = ink(C.skin); D.ell(gg, 0.44, 2.96, 0.12, 0.11); }
  if (arm === 'press') { D.poly(gg, [[0.5, 2.72], [0.76, 2.58], [1.15, 1.9], [0.95, 1.78]]); gg.fillStyle = ink(C.skin); D.ell(gg, 1.08, 1.78, 0.12, 0.11); }
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.7, 0.2, 0.18); D.ell(gg, 0, 3.12, 0.32, 0.38);                        // neck, head
  gg.fillStyle = ink(C.hair); D.ell(gg, -0.27, 3.22, 0.09, 0.16); D.ell(gg, 0.27, 3.22, 0.09, 0.16);                     // hair at the temples
  gg.fillStyle = ink(C.uni); D.ell(gg, 0, 3.58, 0.44, 0.16); D.rect(gg, -0.33, 3.38, 0.66, 0.2);                       // cap
  gg.fillStyle = ink(C.band, 'print'); D.rect(gg, -0.33, 3.38, 0.66, 0.08);
  gg.fillStyle = ink(C.gold, 'print'); D.ell(gg, 0, 3.5, 0.06, 0.06);
  gg.fillStyle = ink('#1f1a16'); D.poly(gg, [[-0.34, 3.4], [0.34, 3.4], [0.26, 3.3], [-0.26, 3.3]]);                  // visor
  eyes(gg, ink, 3.12, 0.11);
  if (face === 'happy') smile(gg, ink, 2.92);
  else if (face === 'flat') flat(gg, ink, 2.92);
  else { gg.fillStyle = ink('#5a3a2a', 'print'); D.poly(gg, [[-0.08, 2.9], [0.08, 2.9], [0.06, 2.95], [-0.06, 2.95]]); D.poly(gg, [[-0.2, 3.22], [-0.06, 3.25], [-0.06, 3.22], [-0.2, 3.19]]); D.poly(gg, [[0.06, 3.25], [0.2, 3.22], [0.2, 3.19], [0.06, 3.22]]); }
}
const petrow = (o = {}, tag = false) => figure('Petrow', (gg, ink) => petrowBody(gg, ink, o), { w: o.arm === 'press' ? 2.6 : 2, h: 3.9, side: C.uni, tag: tag ? 'Stanislaw Petrow' : null, tagW: 3.3 });

// a figure on its own hinge (staged: hidden until its cue, then it pops up with a paper sound)
const ALL = [];
function stand(node, x, z, yaw, { h = 4.3, scale = 1 } = {}) {
  const hd = H.popup(null, null, { node, height: h, x, z, yaw, scale, sight: false });
  hd.base = [x, z]; ALL.push(hd); return hd;
}
function piece(pts, paint, x, z, yaw = 0, opts = {}) { const hd = H.popup(pts, paint, { x, z, yaw, ...opts }); hd.base = [x, z]; ALL.push(hd); return hd; }

// ---------------------------------------------------------------- props
function signCard(lines, { w = 4.6, h = 1.8, post = 1.4, col = '#f4e6c4', ink = '#3a2412', size = 0.58, accent = null } = {}) {
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.rect(gg, -w / 2, post, w, h, 0.16); }, { w: w + 0.3, h: post + h + 0.2, name: 'sign ' + lines[0] });
  return [pts, (P) => { plain('#8a6440')(P); P.layer((gg) => { gg.beginPath(); gg.roundRect(-w / 2 + 0.08, post + 0.08, w - 0.16, h - 0.16, 0.12); gg.fill(); }, col, { lip: 1, shadow: 1 });
    if (accent) P.layer((gg) => { gg.fillRect(-w / 2 + 0.25, post + 0.22, w - 0.5, 0.08); }, accent, { lip: 0.4 });
    lines.forEach((t, i) => textAt(t, 0, post + h * (1 - (i + 1) / (lines.length + 1)) + 0.05, size, w - 0.6, ink)(P)); }];
}
// a round placard on a paper stick; draw(g, cx, cy, r) prints on it
const discPts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + 0.3); D.ell(g, 0, lift + r, r, r); }, { w: 2 * r + 0.2, h: lift + 2 * r + 0.1, name });
const discPaint = (r, lift, bg, draw) => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, bg, { lip: 1, shadow: 1 });
  P.draw((g) => draw(g, 0, lift + r, r)); P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
const glyph = (ch, col) => (g, cx, cy, r) => { g.save(); g.translate(cx, cy); g.scale(1, -1); g.font = `900 ${r * 1.55}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(ch, 0, r * 0.1); g.restore(); };
// a paper globe: blue sea, two land masses, a meridian ring, on a wooden foot
const globePts = P2.fromDrawing((g) => { D.poly(g, [[-0.9, 0], [0.9, 0], [0.5, 0.35], [-0.5, 0.35]]); D.rect(g, -0.1, 0, 0.2, 1.4); D.ell(g, 0, 3.0, 1.75, 1.75); }, { w: 3.8, h: 4.9, name: 'globus' });
const globePaint = (P) => { plain(C.woodD)(P);
  P.layer((g) => { g.beginPath(); g.arc(0, 3.0, 1.75, 0, 7); g.fill(); }, C.wood, { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.arc(0, 3.0, 1.55, 0, 7); g.fill(); }, C.sea, { lip: 0.8 });
  P.layer((g) => { g.beginPath(); g.ellipse(-0.75, 3.35, 0.55, 0.75, 0.3, 0, 7); g.fill(); g.beginPath(); g.ellipse(-0.45, 2.35, 0.25, 0.45, -0.2, 0, 7); g.fill(); }, C.landA, { lip: 0.6 });
  P.layer((g) => { g.beginPath(); g.ellipse(0.65, 3.4, 0.75, 0.6, -0.2, 0, 7); g.fill(); g.beginPath(); g.ellipse(0.55, 2.5, 0.35, 0.4, 0.2, 0, 7); g.fill(); }, C.landB, { lip: 0.6 });
  P.draw((g) => { g.strokeStyle = 'rgba(60,70,90,0.35)'; g.lineWidth = 0.04; g.beginPath(); g.ellipse(0, 3.0, 0.7, 1.55, 0, 0, 7); g.stroke(); g.beginPath(); g.moveTo(-1.55, 3.0); g.lineTo(1.55, 3.0); g.stroke(); });
  P.innerShade('#2a3a4a', { alpha: 0.3, blurPx: 8 }); };
// a 1980s computer: beige monitor with a green screen, keyboard, on a small table
const computerPiece = (txt = null) => { const [pts, paint] = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.woodD); D.rect(gg, -1.3, 0, 0.18, 1.6); D.rect(gg, 1.12, 0, 0.18, 1.6); gg.fillStyle = ink(C.wood); D.rect(gg, -1.5, 1.5, 3.0, 0.22, 0.04);
  gg.fillStyle = ink('#d8cfb8'); D.rect(gg, -1.0, 1.72, 2.0, 1.7, 0.12); D.poly(gg, [[-1.2, 1.72], [1.2, 1.72], [1.05, 1.95], [-1.05, 1.95]]);
  gg.fillStyle = ink(C.screen, 'print'); D.rect(gg, -0.78, 2.05, 1.56, 1.15, 0.1);
  gg.fillStyle = ink('#7fd49a', 'print'); if (!txt) for (let i = 0; i < 4; i++) D.rect(gg, -0.6, 2.95 - i * 0.22, 0.6 + (i % 2) * 0.5, 0.07);
  gg.fillStyle = ink('#bfb59c', 'print'); D.rect(gg, 0.6, 1.82, 0.25, 0.08);
}, { w: 3.2, h: 3.6, name: 'computer' });
  return [pts, (P) => { paint(P); if (txt) textAt(txt, 0, 2.62, 0.36, 1.3, '#9fffb8', 'monospace')(P); P.glow((g) => { g.globalAlpha = 0.5; g.fillRect(-0.78, 2.05, 1.56, 1.15); }); }]; };
// the console in the bunker: desk with buttons, a big screen with a world map, two small screens
const consolePiece = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.desk); D.rect(gg, -4.0, 0, 8.0, 2.0, 0.08);
  gg.fillStyle = ink(P2.shade(C.desk, -0.2), 'print'); D.rect(gg, -4.0, 1.82, 8.0, 0.18);
  const bc = ['#e2382c', '#f2c230', '#7fd49a', '#f4ecd8'];
  for (let i = 0; i < 14; i++) { gg.fillStyle = ink(bc[i % 4], 'print'); D.ell(gg, -3.5 + i * 0.54, 1.45, 0.11, 0.11); }
  gg.fillStyle = ink('#aab4b8', 'print'); for (let i = 0; i < 6; i++) D.rect(gg, -3.4 + i * 1.2, 0.6, 0.8, 0.3, 0.04);
  gg.fillStyle = ink(C.deskL); D.rect(gg, -3.0, 2.0, 6.0, 2.9, 0.12); D.rect(gg, -4.0, 2.0, 0.9, 1.8, 0.08); D.rect(gg, 3.1, 2.0, 0.9, 1.8, 0.08);
  gg.fillStyle = ink(C.screen, 'print'); D.rect(gg, -2.75, 2.2, 5.5, 2.45, 0.06); D.rect(gg, -3.88, 2.5, 0.66, 1.1, 0.05); D.rect(gg, 3.22, 2.5, 0.66, 1.1, 0.05);
  gg.fillStyle = ink(C.scrLand, 'print'); D.ell(gg, -1.45, 3.45, 1.05, 0.85, 0.2); D.ell(gg, -1.1, 2.55, 0.35, 0.3); D.ell(gg, 1.35, 3.6, 1.25, 0.7, -0.1); D.ell(gg, 1.0, 2.7, 0.5, 0.35);
  gg.fillStyle = ink('#2e4a3a', 'print'); for (let x = -2.5; x < 2.7; x += 0.55) D.rect(gg, x, 2.2, 0.02, 2.45); for (let y = 2.45; y < 4.6; y += 0.5) D.rect(gg, -2.75, y, 5.5, 0.02);
  gg.fillStyle = ink('#7fd49a', 'print'); for (let i = 0; i < 4; i++) { D.rect(gg, -3.8, 3.4 - i * 0.22, 0.4 + (i % 2) * 0.1, 0.05); D.rect(gg, 3.3, 3.4 - i * 0.22, 0.45 - (i % 2) * 0.1, 0.05); }
}, { w: 8.4, h: 5.1, name: 'konsole' });
const consolePaint = (P) => { consolePiece[1](P); P.glow((g) => { g.globalAlpha = 0.55; g.fillRect(-2.75, 2.2, 5.5, 2.45); g.fillRect(-3.88, 2.5, 0.66, 1.1); g.fillRect(3.22, 2.5, 0.66, 1.1); }); };
// a rocket blip on the screen (small, flat icon, pointing up)
const blipPts = P2.fromDrawing((g) => { D.poly(g, [[0, 0.95], [0.16, 0.62], [0.16, 0.22], [0.32, 0.02], [-0.32, 0.02], [-0.16, 0.22], [-0.16, 0.62]]); }, { w: 0.8, h: 1.05, name: 'blip' });
const blipPaint = (P) => { P.gradient('#ff7a5a', '#e8382a', 0.5); P.felt(0.3); P.innerShade('#7a1a10', { alpha: 0.3, blurPx: 4 }); };
// a paper rocket on a stick, lying sideways (pointing right), for the map
const rocketSidePts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, 1.9); D.poly(g, [[-1.6, 1.75], [0.9, 1.75], [1.6, 2.15], [0.9, 2.55], [-1.6, 2.55]]); D.poly(g, [[-1.6, 2.55], [-1.1, 2.55], [-1.75, 3.0]]); D.poly(g, [[-1.6, 1.75], [-1.1, 1.75], [-1.75, 1.3]]); }, { w: 3.8, h: 3.2, name: 'rakete quer' });
const rocketSidePaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.moveTo(-1.55, 1.8); g.lineTo(0.9, 1.8); g.lineTo(1.55, 2.15); g.lineTo(0.9, 2.5); g.lineTo(-1.55, 2.5); g.closePath(); g.fill(); }, '#e9e4d8', { lip: 1, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.moveTo(0.9, 1.8); g.lineTo(1.55, 2.15); g.lineTo(0.9, 2.5); g.closePath(); g.fill(); g.beginPath(); g.moveTo(-1.6, 2.55); g.lineTo(-1.1, 2.55); g.lineTo(-1.75, 3.0); g.closePath(); g.fill(); g.beginPath(); g.moveTo(-1.6, 1.75); g.lineTo(-1.1, 1.75); g.lineTo(-1.75, 1.3); g.closePath(); g.fill(); }, C.usBlue, { lip: 0.6 });
  P.draw((g) => { g.strokeStyle = 'rgba(40,40,60,0.45)'; g.lineWidth = 0.05; g.setLineDash([0.18, 0.14]); g.beginPath(); g.moveTo(1.7, 2.15); g.lineTo(1.85, 2.15); g.stroke(); }); };
// a tall upright rocket on its launch pad (grey-white, red star)
const rocketTall = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink('#7a7e80'); D.rect(gg, -0.75, 0, 1.5, 0.35, 0.05);
  gg.fillStyle = ink('#e9e6de'); D.rect(gg, -0.32, 0.35, 0.64, 3.0, 0.06); D.poly(gg, [[-0.32, 3.3], [0.32, 3.3], [0, 4.1]]);
  gg.fillStyle = ink('#8a8e90'); D.poly(gg, [[-0.32, 0.35], [-0.65, 0.35], [-0.32, 1.1]]); D.poly(gg, [[0.32, 0.35], [0.65, 0.35], [0.32, 1.1]]);
  gg.fillStyle = ink(C.red, 'print'); D.poly(gg, [[-0.32, 3.3], [0.32, 3.3], [0, 4.1]]);
  gg.fillStyle = ink(C.red, 'print'); { const cx = 0, cy = 2.2, R = 0.22, r = 0.09; const pts = []; for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r : R; pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } D.poly(gg, pts); }
}, { w: 1.6, h: 4.2, name: 'rakete' });
// flags on poles (pole on the outer side, the cloth facing the other flag)
function flagPiece(kind, poleLeft) {
  const s = poleLeft ? 1 : -1, px = -1.55 * s, fx0 = poleLeft ? -1.5 : -1.5, fw = 3.0;
  const pts = P2.fromDrawing((g) => { D.rect(g, px - 0.09, 0, 0.18, 5.5); D.ell(g, px, 5.5, 0.16, 0.16); D.rect(g, fx0, 3.4, fw, 2.0); }, { w: 3.6, h: 5.8, name: 'flagge ' + kind });
  const paint = (P) => { plain('#8a6440')(P);
    if (kind === 'usa') {
      P.layer((g) => { g.fillRect(fx0 + 0.04, 3.44, fw - 0.08, 1.92); }, '#f4f0e6', { lip: 0.8, shadow: 1 });
      P.layer((g) => { for (let i = 0; i < 7; i++) g.fillRect(fx0 + 0.04, 3.44 + i * 0.274, fw - 0.08, 0.137); }, C.red, { lip: 0.3 });
      const cx0 = poleLeft ? fx0 + 0.04 : fx0 + fw - 1.34;
      P.layer((g) => { g.fillRect(cx0, 4.3, 1.3, 1.06); }, C.usBlue, { lip: 0.5 });
      P.draw((g) => { g.fillStyle = '#f4f0e6'; for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) { g.beginPath(); g.arc(cx0 + 0.16 + c * 0.25, 4.45 + r * 0.25, 0.05, 0, 7); g.fill(); } });
    } else {
      P.layer((g) => { g.fillRect(fx0 + 0.04, 3.44, fw - 0.08, 1.92); }, C.red, { lip: 0.8, shadow: 1 });
      // Soviet flag: plain red, in the hoist corner (next to the pole) a small yellow hammer and sickle with a yellow-outlined
      // star above it. The pole of this flag is on the right (it faces the US flag), so the hoist corner is top right.
      const cx = poleLeft ? fx0 + 0.6 : fx0 + fw - 0.6, cy = 4.72, Y = '#f2c230';
      P.draw((g) => { g.save(); g.strokeStyle = Y; g.fillStyle = Y; g.lineCap = 'round'; g.lineJoin = 'round';
        g.lineWidth = 0.085; g.beginPath(); g.arc(cx + 0.03, cy + 0.02, 0.22, 0.2 * Math.PI, -1.15 * Math.PI, true); g.stroke();   // sickle blade
        g.lineWidth = 0.1; g.beginPath(); g.moveTo(cx - 0.17, cy - 0.16); g.lineTo(cx - 0.29, cy - 0.28); g.stroke();                 // sickle handle
        g.lineWidth = 0.075; g.beginPath(); g.moveTo(cx + 0.24, cy - 0.26); g.lineTo(cx - 0.08, cy + 0.08); g.stroke();                // hammer handle
        g.translate(cx - 0.1, cy + 0.1); g.rotate(Math.PI / 4); g.fillRect(-0.16, -0.06, 0.32, 0.12); g.restore();                     // hammer head
        g.save(); g.strokeStyle = Y; g.lineWidth = 0.035; g.lineJoin = 'miter'; g.beginPath();
        for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? 0.05 : 0.13; g.lineTo(cx + Math.cos(a) * rr, cy + 0.47 + Math.sin(a) * rr); }
        g.closePath(); g.stroke(); g.restore(); });
    } };
  return [pts, paint];
}
// a land card on a short post ("USA", "Sowjetunion")
function landCard(label, col, flip = 1) {
  const pts = P2.roughen(P2.fromDrawing((g) => { D.rect(g, -0.09, 0, 0.18, 0.7); D.ell(g, 0, 2.1, 2.3, 1.45, 0.12 * flip); D.ell(g, 0.9 * flip, 1.2, 0.8, 0.6); }, { w: 5.0, h: 3.7, name: 'land ' + label }), rnd, { amp: 0.04 });
  return [pts, (P) => { plain(col)(P); P.marks('dot', { color: P2.shade(col, -0.25), alpha: 0.35, size: 0.06, density: 0.3 });
    P.layer((g) => { g.beginPath(); g.roundRect(-1.75, 1.75, 3.5, 0.8, 0.12); g.fill(); }, '#f6efe0', { lip: 0.8, shadow: 1 });
    textAt(label, 0, 2.16, 0.56, 3.1, C.ink)(P); }];
}
// an eye on a disc ("aufpassen")
const eyeDraw = (g, cx, cy, r) => { g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(cx, cy, r * 0.75, r * 0.42, 0, 0, 7); g.fill();
  g.fillStyle = '#3a6a9a'; g.beginPath(); g.arc(cx, cy, r * 0.3, 0, 7); g.fill(); g.fillStyle = '#111'; g.beginPath(); g.arc(cx, cy, r * 0.14, 0, 7); g.fill();
  g.strokeStyle = '#2e2118'; g.lineWidth = r * 0.07; g.beginPath(); g.ellipse(cx, cy, r * 0.75, r * 0.42, 0, 0, 7); g.stroke(); };
// moon on a navy disc
const moonDraw = (g, cx, cy, r) => { g.fillStyle = '#f2e6a8'; g.beginPath(); g.arc(cx, cy, r * 0.62, 0, 7); g.fill(); g.fillStyle = '#26304a'; g.beginPath(); g.arc(cx + r * 0.3, cy + r * 0.2, r * 0.55, 0, 7); g.fill();
  g.fillStyle = '#f2e6a8'; for (const [x, y, s] of [[-0.55, -0.55, 0.06], [0.55, -0.45, 0.05], [0.1, -0.7, 0.04]]) { g.beginPath(); g.arc(cx + x * r, cy + y * r, s * r * 1.6, 0, 7); g.fill(); } };
// a green check
const checkDraw = (g, cx, cy, r) => { g.strokeStyle = '#ffffff'; g.lineWidth = r * 0.24; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(cx - r * 0.45, cy); g.lineTo(cx - r * 0.1, cy - r * 0.38); g.lineTo(cx + r * 0.5, cy + r * 0.4); g.stroke(); };
// the sun with rays
const sunDraw = (g, cx, cy, r) => { g.fillStyle = '#f8d860'; g.beginPath(); g.arc(cx, cy, r * 0.62, 0, 7); g.fill(); g.strokeStyle = '#e8a830'; g.lineWidth = r * 0.08;
  for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; g.beginPath(); g.moveTo(cx + Math.cos(a) * r * 0.72, cy + Math.sin(a) * r * 0.72); g.lineTo(cx + Math.cos(a) * r * 0.92, cy + Math.sin(a) * r * 0.92); g.stroke(); } };
// thought bubble on a stick (big oval + two small circles towards the thinker on the left)
function bubble(txt, { w = 3.2, h = 1.8, lift = 3.6, size = 0.7 } = {}) {
  const pts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift); D.ell(g, 0, lift + h / 2, w / 2, h / 2); D.ell(g, -w / 2 + 0.05, lift - 0.15, 0.28, 0.28); D.ell(g, -w / 2 - 0.45, lift - 0.6, 0.17, 0.17); g.lineWidth = 0.08; g.beginPath(); g.moveTo(0, lift - 0.6); g.lineTo(-w / 2 - 0.45, lift - 0.6); g.moveTo(0, lift - 0.15); g.lineTo(-w / 2 + 0.05, lift - 0.15); g.stroke(); }, { w: w + 1.4, h: lift + h + 0.1, name: 'blase ' + txt });
  return [pts, (P) => { plain('#7a5a36')(P);
    P.layer((g) => { g.beginPath(); g.ellipse(0, lift + h / 2, w / 2 - 0.08, h / 2 - 0.08, 0, 0, 7); g.fill(); g.beginPath(); g.arc(-w / 2 + 0.05, lift - 0.15, 0.22, 0, 7); g.fill(); g.beginPath(); g.arc(-w / 2 - 0.45, lift - 0.6, 0.12, 0, 7); g.fill(); }, '#fbf8f0', { lip: 1, shadow: 1 });
    textAt(txt, 0, lift + h / 2, size, w - 0.7, C.ink)(P); }];
}
// a panel with a big red button and a "Fehler" label
const buttonPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, 1.4); D.rect(g, -1.3, 1.3, 2.6, 2.4, 0.12); }, { w: 2.8, h: 3.8, name: 'knopf' });
const buttonPaint = (P) => { plain('#6a7478')(P);
  P.layer((g) => { g.beginPath(); g.roundRect(-1.2, 1.4, 2.4, 2.2, 0.1); g.fill(); }, '#8a9498', { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.roundRect(-1.0, 2.9, 2.0, 0.6, 0.08); g.fill(); }, '#f6efe0', { lip: 0.8 });
  textAt('Fehler', 0, 3.2, 0.42, 1.7, C.ink)(P);
  P.layer((g) => { g.beginPath(); g.arc(0, 2.1, 0.62, 0, 7); g.fill(); }, '#3a3e40', { lip: 0.6 });
  P.layer((g) => { g.beginPath(); g.arc(0, 2.1, 0.5, 0, 7); g.fill(); }, C.alarm, { lip: 0.9, shadow: 1 }); };
// a telephone on a small table
const phonePiece = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.woodD); D.rect(gg, -0.8, 0, 0.16, 1.5); D.rect(gg, 0.64, 0, 0.16, 1.5); gg.fillStyle = ink(C.wood); D.rect(gg, -1.0, 1.4, 2.0, 0.2, 0.04);
  gg.fillStyle = ink('#22201e'); D.poly(gg, [[-0.6, 1.6], [0.6, 1.6], [0.45, 2.15], [-0.45, 2.15]]);
  gg.fillStyle = ink('#d8cfb8', 'print'); D.ell(gg, 0, 1.86, 0.2, 0.2); gg.fillStyle = ink('#22201e', 'print'); D.ell(gg, 0, 1.86, 0.07, 0.07);
}, { w: 2.2, h: 2.4, name: 'telefon' });
// satellite on a tall stick: body, two blue solar panels, a dish
const satPts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, 4.6); D.rect(g, -0.5, 4.5, 1.0, 0.9, 0.08); D.rect(g, -2.4, 4.7, 1.9, 0.5); D.rect(g, 0.5, 4.7, 1.9, 0.5); D.ell(g, 0, 5.65, 0.42, 0.3); }, { w: 5.0, h: 6.1, name: 'satellit' });
const satPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.fillRect(-2.4, 4.7, 1.9, 0.5); g.fillRect(0.5, 4.7, 1.9, 0.5); }, '#3a5a9a', { lip: 0.8, shadow: 1 });
  P.draw((g) => { g.strokeStyle = 'rgba(220,230,255,0.6)'; g.lineWidth = 0.03; for (let x = -2.4; x <= 2.4; x += 0.32) { if (Math.abs(x) < 0.5) continue; g.beginPath(); g.moveTo(x, 4.7); g.lineTo(x, 5.2); g.stroke(); } });
  P.layer((g) => { g.beginPath(); g.roundRect(-0.5, 4.5, 1.0, 0.9, 0.08); g.fill(); }, '#d4a940', { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.ellipse(0, 5.65, 0.42, 0.3, 0, 0, 7); g.fill(); }, '#e8e4dc', { lip: 0.6 }); };
// paper cloud on a stick
const cloudPts = (w, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + 0.2); D.ell(g, -w * 0.25, lift + 0.45, w * 0.3, 0.45); D.ell(g, w * 0.08, lift + 0.7, w * 0.3, 0.6); D.ell(g, w * 0.3, lift + 0.4, w * 0.22, 0.4); D.rect(g, -w * 0.5, lift, w, 0.45, 0.2); }, { w: w + 0.3, h: lift + 1.45, name });
const cloudPaint = (col) => (P) => { plain('#7a5a36')(P); P.layer((g) => { g.fillRect(-20, 0.3, 40, 20); }, col, { lip: 1, shadow: 1 }); };
// a four-point glint
const glintPts = P2.fromDrawing((g) => { D.poly(g, [[0, 0], [0.1, 0.38], [0.45, 0.48], [0.1, 0.58], [0, 0.96], [-0.1, 0.58], [-0.45, 0.48], [-0.1, 0.38]]); }, { w: 1.0, h: 1.0, name: 'glitzer' });
const glintPaint = (P) => { P.gradient('#fffbe8', '#ffe27a', 0.5); P.felt(0.2); P.glow((g) => { g.globalAlpha = 1; g.fillRect(-1, -1, 2, 3); }); };
// the reward certificate and a red X over it
const certPts = P2.fromDrawing((g) => { D.rect(g, -0.09, 0, 0.18, 0.9); D.rect(g, -2.0, 0.8, 4.0, 2.8, 0.1); }, { w: 4.2, h: 3.8, name: 'belohnung' });
const certPaint = (P) => { plain('#8a6440')(P);
  P.layer((g) => { g.beginPath(); g.roundRect(-1.92, 0.88, 3.84, 2.64, 0.08); g.fill(); }, '#f7f0de', { lip: 1, shadow: 1 });
  P.draw((g) => { g.strokeStyle = C.gold; g.lineWidth = 0.07; g.strokeRect(-1.7, 1.06, 3.4, 2.28); });
  textAt('Belohnung', 0, 2.9, 0.56, 3.0, C.ink)(P);
  P.layer((g) => { for (let i = 0; i < 2; i++) g.fillRect(-1.3, 2.3 - i * 0.3, 1.6, 0.06); }, '#9a9286', { lip: 0.2 });
  P.layer((g) => { g.beginPath(); g.arc(1.0, 1.65, 0.42, 0, 7); g.fill(); }, C.gold, { lip: 0.6, shadow: 1 }); };
const xPts = P2.fromDrawing((g) => { D.rect(g, -0.09, 0, 0.18, 2.3); g.save(); g.translate(0, 2.2); g.rotate(0.62); D.rect(g, -2.0, -0.2, 4.0, 0.4, 0.1); g.rotate(-1.24); D.rect(g, -2.0, -0.2, 4.0, 0.4, 0.1); g.restore(); }, { w: 3.8, h: 3.6, name: 'kreuz' });
const xPaint = (P) => { P.gradient('#e05040', C.red, 0.5); P.felt(0.4); P.innerShade('#6a1a14', { alpha: 0.3, blurPx: 5 }); };
// a stack of paperwork with a folder on top
const stackPiece = P2.drawnPiece((gg, ink) => {
  for (let i = 0; i < 11; i++) { const dx = Math.sin(i * 2.3) * 0.14; gg.fillStyle = ink(i % 3 === 2 ? '#e8dcc0' : '#f6f0e2'); D.rect(gg, -1.2 + dx, i * 0.26, 2.4, 0.32, 0.03); gg.fillStyle = ink('#c9bc9c', 'print'); D.rect(gg, -1.1 + dx, i * 0.26 + 0.1, 2.2, 0.025); }
  gg.fillStyle = ink('#b8863a'); D.rect(gg, -1.3, 2.86, 2.6, 0.3, 0.04); gg.fillStyle = ink('#f6efe0', 'print'); D.rect(gg, -0.45, 2.92, 0.9, 0.16, 0.02);
  gg.fillStyle = ink(C.red, 'print'); D.ell(gg, 0.85, 3.01, 0.12, 0.12);
}, { w: 2.9, h: 3.3, name: 'papierstapel' });
// a small grey cloud of trouble on a stick
const greyCloud = [cloudPts(2.0, 4.2, 'aerger'), cloudPaint('#9aa0a8')];

// ---------------------------------------------------------------- the world (stands before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
// bunker: a concrete wall with rivets and a striped warning band, the console, a filing cabinet, a ceiling lamp
const wallPaint = (P) => { P.gradient(C.concreteL, C.concrete, 0.5); P.felt(0.6); P.marks('dot', { color: C.concreteD, alpha: 0.3, size: 0.05, density: 0.4 });
  P.layer((g) => { for (let x = -8.4; x < 9; x += 2.8) g.fillRect(x, 0, 0.05, 7); g.fillRect(-9, 3.6, 18, 0.05); }, C.concreteD, { lip: 0.1 });
  P.layer((g) => { for (let x = -8.6; x < 9; x += 0.9) { g.beginPath(); g.moveTo(x, 6.2); g.lineTo(x + 0.45, 6.2); g.lineTo(x + 0.75, 6.55); g.lineTo(x + 0.3, 6.55); g.closePath(); g.fill(); } }, '#e8b830', { lip: 0.3 });
  P.innerShade('#30363a', { alpha: 0.3, blurPx: 10 }); };
add(H.popup(P2.shape.rect(18, 7.2), wallPaint, { x: BUN.x, z: BUN.z - 5.2, yaw: 0, res: 0.8 }));
const H_console = add(H.popup(consolePiece[0], consolePiece[1], { x: BUN.x, z: BUN.z - 2.6, yaw: 0, res: 1.3 }));
H.lamp(BUN.x, 3.5, BUN.z - 1.8, 0.8, 9);
const cabPts = P2.fromDrawing((g) => { D.rect(g, -0.9, 0, 1.8, 3.6, 0.06); }, { w: 2, h: 3.8, name: 'schrank' });
add(H.popup(cabPts, (P) => { plain('#7d8a7a')(P); P.layer((g) => { for (let i = 0; i < 4; i++) g.fillRect(-0.7, 0.25 + i * 0.85, 1.4, 0.7); }, '#8f9c8c', { lip: 0.6 }); P.layer((g) => { for (let i = 0; i < 4; i++) g.fillRect(-0.25, 0.75 + i * 0.85, 0.5, 0.08); }, '#d8d4c8', { lip: 0.3 }); }, { x: BUN.x - 6.6, z: BUN.z - 3.4, yaw: 0.08 }));
add(H.popup(cabPts, (P) => { plain('#7d8a7a')(P); P.layer((g) => { for (let i = 0; i < 4; i++) g.fillRect(-0.7, 0.25 + i * 0.85, 1.4, 0.7); }, '#8f9c8c', { lip: 0.6 }); P.layer((g) => { for (let i = 0; i < 4; i++) g.fillRect(-0.25, 0.75 + i * 0.85, 0.5, 0.08); }, '#d8d4c8', { lip: 0.3 }); }, { x: BUN.x + 6.6, z: BUN.z - 3.4, yaw: -0.08 }));
// land: pine trees around the printed map
const pinePts = P2.fromDrawing((g) => { D.rect(g, -0.12, 0, 0.24, 0.8); D.poly(g, [[-1.1, 0.7], [1.1, 0.7], [0.4, 1.6], [0.8, 1.6], [0, 3.2], [-0.8, 1.6], [-0.4, 1.6]]); }, { w: 2.4, h: 3.3, name: 'tanne' });
const pinePaint = (P) => { P.gradient('#5f8a5a', '#3f6a3e', 0.4); P.felt(0.5); P.marks('leaf', { color: '#7aa070', alpha: 0.7, size: 0.12, angle: 0.6 }); P.innerShade('#1e3a1e', { alpha: 0.35, blurPx: 6 }); };
for (const [x, z] of [[LAND.x - 10.5, LAND.z - 6], [LAND.x + 10.5, LAND.z - 6], [LAND.x - 9, LAND.z - 7.5], [LAND.x + 8.6, LAND.z - 7.8]]) add(H.popup(pinePts, pinePaint, { x, z, yaw: 0.1 }));
// sky: soft green hills at the back
add(H.popup(P2.roughen(P2.shape.mound(P2.rng(3), { w: 20, h: 2.4, lobes: 5, depth: 0.3 }), P2.rng(4)), (P) => { P.gradient('#b8d4a0', '#90b47a', 0.5); P.felt(0.5); P.innerShade('#3a5a2a', { alpha: 0.25, blurPx: 8 }); }, { x: SKY.x, z: SKY.z - 6.5, yaw: 0, res: 0.7 }));
// globe corner: a shelf of books behind
add(H.popup(P2.shape.rect(10, 3.2), (P) => { const { box } = P; P.gradient('#6e4a2c', '#4e3420', 0.5); P.felt(0.5);
  const bc = ['#7a2e2a', '#2e4a3a', '#3a3e5a', '#8a6a3a', '#5a3a2a', '#2e3442'];
  P.draw((g) => { let s = 5; const rr = () => (s = (s * 9301 + 49297) % 233280) / 233280;
    for (let row = 0; row < 2; row++) { const y0 = 0.35 + row * 1.45; for (let x = box.x0 + 0.3; x < box.x1 - 0.4;) { const w = 0.16 + rr() * 0.16, h = 0.9 + rr() * 0.3; g.fillStyle = bc[Math.floor(rr() * bc.length)]; g.fillRect(x, y0, w, h); x += w + 0.03; } } });
  P.innerShade('#1a0e06', { alpha: 0.35, blurPx: 8 }); }, { x: MAP.x, z: MAP.z - 6.0, yaw: 0, res: 0.8 }));

// ---------------------------------------------------------------- the staged cast, scene by scene
// hook: the globe; a man and a computer pop up
const H_globe = piece(globePts, globePaint, MAP.x, MAP.z - 0.4, 0, { res: 1.5 });
const H_manHook = stand(petrow({ face: 'flat' }), MAP.x - 1.8, MAP.z + 2.2, 0.08, { h: 4.0 });
const COMP = computerPiece();
const H_compHook = piece(COMP[0], COMP[1], MAP.x + 1.55, MAP.z + 2.0, -0.08, { res: 1.4, scale: 0.85 }); H.glowing(H_compHook.group);
// bunker: Petrow at the console, "1983", "Bunker bei Moskau"
const [y83Pts, y83Paint] = signCard(['1983'], { w: 2.4, h: 1.25, post: 0.4, size: 0.76, accent: C.red });
const H_1983 = piece(y83Pts, y83Paint, BUN.x - 1.8, BUN.z + 2.7, 0.06, { res: 1.3, scale: 0.85 });
const H_petrowT = stand(petrow({ face: 'happy' }, true), BUN.x, BUN.z + 0.6, 0.0, { h: 4.4 });
const [bunPts, bunPaint] = signCard(['Bunker', 'bei Moskau'], { w: 3.2, h: 1.9, post: 0.4, size: 0.56, accent: C.red });
const H_bun = piece(bunPts, bunPaint, BUN.x + 1.7, BUN.z + 2.7, -0.06, { res: 1.3, scale: 0.85 });
// aufgabe: an eye, USA, a rocket, Sowjetunion on the printed map
const H_eye = piece(discPts(0.9, 3.8, 'auge'), discPaint(0.9, 3.8, '#f6efe0', eyeDraw), LAND.x, LAND.z - 1.6, 0, { res: 1.4, scale: 1.25 });
const LUSA = landCard('USA', C.landA, 1), LSU = landCard('Sowjetunion', C.landB, -1);
const H_usa = piece(LUSA[0], LUSA[1], LAND.x - 1.75, LAND.z + 1.2, 0.08, { res: 1.3, scale: 0.68 });
const H_rocketS = piece(rocketSidePts, rocketSidePaint, LAND.x, LAND.z - 0.3, 0, { res: 1.4, scale: 0.8 });
const H_su = piece(LSU[0], LSU[1], LAND.x + 1.75, LAND.z + 1.2, -0.08, { res: 1.3, scale: 0.68 });
// feinde: two flags facing each other, "Kalter Krieg"
const FUS = flagPiece('usa', true), FSU = flagPiece('su', false);
const H_flagUS = piece(FUS[0], FUS[1], LAND.x - 1.55, LAND.z + 0.4, 0.3, { res: 1.3, scale: 0.9 });
const H_flagSU = piece(FSU[0], FSU[1], LAND.x + 1.55, LAND.z + 0.4, -0.3, { res: 1.3, scale: 0.9 });
const [kkPts, kkPaint] = signCard(['Kalter Krieg'], { w: 4.2, h: 1.3, post: 0.4, size: 0.66, col: '#e4f0f6', accent: C.blue });
const H_kk = piece(kkPts, kkPaint, LAND.x, LAND.z + 3.0, 0, { res: 1.3 });
// alarm (night): Petrow at the console, the moon, the red alarm light
const H_petrowA = stand(petrow({ face: 'worried' }), BUN.x - 1.0, BUN.z + 0.9, 0.08, { h: 4.0 });
const H_moon = piece(discPts(0.75, 5.0, 'mond'), discPaint(0.75, 5.0, '#26304a', moonDraw), BUN.x - 2.1, BUN.z - 1.4, 0.05, { res: 1.4 });
const H_alarm = piece(discPts(0.75, 5.0, 'alarm'), (P) => { discPaint(0.75, 5.0, C.alarm, (g, cx, cy, r) => { g.fillStyle = '#ffb0a0'; g.beginPath(); g.arc(cx - r * 0.25, cy + r * 0.25, r * 0.28, 0, 7); g.fill(); })(P); }, BUN.x + 2.1, BUN.z - 1.4, -0.05, { res: 1.4 });
H.lamp(BUN.x + 2.4, 5.0, BUN.z - 0.8, 1.2, 9);
// raketen (night): 1, then up to 5 rocket blips pop on the big screen (over the left land mass)
const BLIPS = [[-1.7, 3.55], [-1.0, 3.15], [-2.15, 2.75], [-0.55, 3.8], [-1.45, 2.4]].map(([dx, lift]) => { const h = piece(blipPts, blipPaint, BUN.x + dx, BUN.z - 2.45, 0, { res: 2.0, scale: 0.62 }); h.lift = lift; return h; });
// weiter: Petrow on the phone, three Soviet rockets stand ready
const H_petrowP = stand(petrow({ face: 'worried', arm: 'phone' }), LAND.x - 1.9, LAND.z + 1.8, 0.08, { h: 4.0 });
const H_phone = piece(phonePiece[0], phonePiece[1], LAND.x - 0.4, LAND.z + 2.3, 0.04, { res: 1.4 });
const ROCKETS = [0.6, 1.7, 2.8].map((dx, i) => piece(rocketTall[0], rocketTall[1], LAND.x + dx, LAND.z - 0.2 + (i % 2) * 0.4, -0.04, { res: 1.3, scale: 0.9 }));
// zoegert + denkt: Petrow, hand on chin; a "..." bubble, then "nur 5?"
const H_petrowC = stand(petrow({ face: 'flat', arm: 'chin' }), BUN.x - 1.0, BUN.z + 0.8, 0.06, { h: 4.0 });
const DOTS = bubble('...', { w: 2.0, h: 1.2, lift: 3.7, size: 0.8 });
const H_dots = piece(DOTS[0], DOTS[1], BUN.x + 0.85, BUN.z + 1.0, -0.05, { res: 1.4 });
const BIG = bubble('nur 5?', { w: 2.8, h: 1.6, lift: 3.6, size: 0.74 });
const H_big = piece(BIG[0], BIG[1], BUN.x + 1.1, BUN.z + 1.1, -0.05, { res: 1.4 });
// fehler: Petrow presses the red button
const H_petrowF = stand(petrow({ face: 'flat', arm: 'press' }), BUN.x - 1.0, BUN.z + 0.8, 0.06, { h: 4.0 });
const H_button = piece(buttonPts, buttonPaint, BUN.x + 0.95, BUN.z + 1.3, -0.05, { res: 1.4, scale: 0.9 });
// recht: Petrow smiles, a green check
const H_petrowR = stand(petrow({ face: 'happy' }), BUN.x - 1.2, BUN.z + 0.8, 0.05, { h: 4.0 });
const H_check = piece(discPts(0.95, 3.2, 'haken'), discPaint(0.95, 3.2, '#3f9a4a', checkDraw), BUN.x + 1.4, BUN.z + 1.0, -0.05, { res: 1.4 });
// wolken: satellite, sun, clouds that glint, "Fehlalarm"
const H_sat = piece(satPts, satPaint, SKY.x + 1.2, SKY.z - 1.6, -0.05, { res: 1.4, scale: 0.8 });
const H_sun = piece(discPts(1.0, 4.4, 'sonne'), discPaint(1.0, 4.4, '#bfe0f0', sunDraw), SKY.x - 1.9, SKY.z - 2.0, 0.05, { res: 1.4 });
const CLOUDS = [[-1.7, 0.6, 2.6, 2.0], [0.3, 1.0, 3.0, 2.5], [1.9, 0.7, 2.3, 1.7]].map(([dx, dz, w, lift], i) => piece(cloudPts(w, lift, 'wolke' + i), cloudPaint(C.cloud), SKY.x + dx, SKY.z + dz, 0.03 * (i - 1), { res: 1.3 }));
const GLINTS = [[-1.5, 0.75, 2.95], [0.6, 1.15, 3.6], [2.1, 0.85, 2.6]].map(([dx, dz, lift]) => { const h = piece(glintPts, glintPaint, SKY.x + dx, SKY.z + dz, 0, { res: 2.0, scale: 0.9 }); H.glowing(h.group); h.lift = lift; return h; });
const [faPts, faPaint] = signCard(['Fehlalarm'], { w: 3.6, h: 1.25, post: 0.4, size: 0.66, accent: C.red });
const H_fa = piece(faPts, faPaint, SKY.x, SKY.z + 3.1, 0, { res: 1.3 });
// belohnt: Petrow, the certificate, a red X
const H_petrowB = stand(petrow({ face: 'flat' }), MAP.x - 1.7, MAP.z + 1.5, 0.06, { h: 4.0 });
const H_cert = piece(certPts, certPaint, MAP.x + 0.9, MAP.z + 1.1, -0.04, { res: 1.4, scale: 0.8 });
const H_x = piece(xPts, xPaint, MAP.x + 0.9, MAP.z + 1.4, -0.04, { res: 1.3, scale: 0.8 });
// aerger: Petrow, worried, a grey cloud over him, a stack of paperwork
const H_petrowW = stand(petrow({ face: 'worried' }), MAP.x - 1.1, MAP.z + 1.5, 0.06, { h: 4.0 });
const H_grey = piece(greyCloud[0], greyCloud[1], MAP.x - 1.1, MAP.z + 1.1, 0, { res: 1.3 });
const H_stack = piece(stackPiece[0], stackPiece[1], MAP.x + 1.3, MAP.z + 1.8, -0.04, { res: 1.4 });
// frage: the computer and a question mark
const H_compQ = piece(COMP[0], COMP[1], MAP.x - 0.9, MAP.z + 1.6, 0.04, { res: 1.4, scale: 0.9 }); H.glowing(H_compQ.group);
const H_frage = piece(discPts(1.05, 3.4, 'frage'), discPaint(1.05, 3.4, '#f6efe0', glyph('?', '#1f4f7a')), MAP.x + 1.35, MAP.z + 0.9, -0.04, { res: 1.4, scale: 0.85 });
// cta: Petrow, the podcast logo, "Link in der Bio"
const H_petrowZ = stand(petrow({ face: 'happy' }, true), END.x - 0.9, END.z + 1.4, 0.03, { h: 4.4, scale: 1.2 });
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const H_logo = piece(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); },
  END.x + 1.4, END.z - 1.2, 0.0, { res: 2.2 });
const [bioPts, bioPaint] = signCard(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.9, size: 0.66, col: '#f6efe0', accent: C.red });
const H_bio = piece(bioPts, bioPaint, END.x + 0.2, END.z + 3.2, 0.0, { res: 1.3, scale: 0.9 });

// ---------------------------------------------------------------- fill: plants around the edges
const bushPrint = (col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.15), 0.3); P.felt(0.5); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.35, blurPx: 8 }); };
const potPts = P2.fromDrawing((g) => { D.poly(g, [[-0.5, 0], [0.5, 0], [0.65, 0.9], [-0.65, 0.9]]); D.ell(g, 0, 1.9, 1.0, 1.1); }, { w: 2.2, h: 3.1, name: 'pflanze' });
const potPaint = (P) => { bushPrint('#4f6a3a')(P); P.layer((g) => { g.beginPath(); g.moveTo(-0.5, 0); g.lineTo(0.5, 0); g.lineTo(0.65, 0.9); g.lineTo(-0.65, 0.9); g.closePath(); g.fill(); }, '#b8693e', { lip: 0.8 }); };
for (const [x, z] of [[MAP.x - 9, MAP.z - 4], [MAP.x + 9, MAP.z - 4], [END.x - 8, END.z - 4], [END.x + 8, END.z - 4]]) add(H.popup(potPts, potPaint, { x, z, yaw: 0.1 }));

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 83, wind: [0.4, 0.2] });
life.motes({ count: 50, colors: ['#f6eedc', '#e2d6bc'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(0, 0, 2);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_globe, H_manHook];
H.cue(0.05, () => {
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  for (const h of FIRST) H.fold(h, true, 0.3);
});
// [handle, cue (film time, null = stands from the pre-roll), visible from, visible until]
const pre = (h, id, until = id) => [h, S0(id) - 0.6, S0(id), S1(until)];        // stands silently when the shot opens
const pop = (h, id, key, lead = LEAD, until = id) => [h, V(id, key, lead), 0, S1(until)];   // pops on its word
const at = (h, t, until) => [h, t, 0, until];                                     // pops at a film time
const nk = SC.raketen.k, b3 = PRE + (nk.noch ?? SC.raketen.start + 1) + 0.38, b4 = b3 + 0.3;
const STAGED = [
  // enno 05.12.: not everything folds up. The setting and the main figure already stand at the cut (pre / null),
  // only what the voice newly brings in pops on its word (1-2 per shot).
  [H_globe, null, 0, S1('hook')], [H_manHook, null, 0, S1('hook')], pop(H_compHook, 'hook', 'computer'),
  pre(H_petrowT, 'bunker'), pop(H_1983, 'bunker', 'jahr'), pop(H_bun, 'bunker', 'bunker'),
  pre(H_eye, 'aufgabe'), pre(H_usa, 'aufgabe'), pre(H_su, 'aufgabe'), pop(H_rocketS, 'aufgabe', 'raketen'),
  pre(H_flagUS, 'feinde'), pre(H_flagSU, 'feinde'), pop(H_kk, 'feinde', 'krieg'),
  pre(H_petrowA, 'alarm'), pre(H_moon, 'alarm'), pop(H_alarm, 'alarm', 'alarm'),
  pop(BLIPS[0], 'raketen', 'eine'), pop(BLIPS[1], 'raketen', 'noch'), ...BLIPS.slice(2).map((h, i) => pop(h, 'raketen', 'fuenf', LEAD - i * 0.1)),
  pre(H_petrowP, 'weiter'), pre(H_phone, 'weiter'), ...ROCKETS.map((h, i) => pop(h, 'weiter', 'zurueck', LEAD - i * 0.14)),
  pre(H_petrowC, 'zoegert', 'denkt'), pop(H_dots, 'zoegert', 'zoegert'), [H_dots, null, S0('denkt'), V('denkt', 'fuenf', LEAD)], pop(H_big, 'denkt', 'fuenf'),
  pre(H_petrowF, 'fehler'), pop(H_button, 'fehler', 'fehler'),
  pre(H_petrowR, 'recht'), pop(H_check, 'recht', 'recht'),
  pre(H_sat, 'wolken'), pre(H_sun, 'wolken'), ...CLOUDS.map((h) => pre(h, 'wolken')),
  ...GLINTS.map((h, i) => [h, V('wolken', 'wolken', -0.25 - i * 0.12), 0, S1('wolken')]), pop(H_fa, 'wolken', 'raketen'),
  pre(H_petrowB, 'belohnt'), pre(H_cert, 'belohnt'), pop(H_x, 'belohnt', 'nicht', 0.45),
  pre(H_petrowW, 'aerger'), pre(H_grey, 'aerger'), pop(H_stack, 'aerger', 'papier'),
  ...(SC.frage ? [pre(H_compQ, 'frage'), pop(H_frage, 'frage', 'computer')] : []),   // the question is optional
  [H_petrowZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_logo, V('cta', 'podcast', LEAD + 0.1), 0, S1('cta') + 1], [H_bio, V('cta', 'link', LEAD), 0, S1('cta') + 1],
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
  // blips and glints sit on the screen / the clouds
  for (const h of BLIPS) place(h, 0, 0, h.lift);
  for (const h of GLINTS) { place(h, 0, 0, h.lift); h.group.scale.setScalar(0.9 * (1 + 0.12 * Math.sin(t * 6 + h.lift * 3))); }
  // the map rocket rides above the two land cards (its stick hides behind them)
  place(H_rocketS, 0, 0, 1.5);
  // the alarm light breathes
  H_alarm.group.scale.setScalar(1 + 0.05 * Math.sin(t * 7));
  // feinde: the flags lean in once on "verfeindet"
  place(H_flagUS, 0, 0, hop(t, V('feinde', 'verfeindet', 0.05), 0.45, 0.3)); place(H_flagSU, 0, 0, hop(t, V('feinde', 'verfeindet', -0.1), 0.45, 0.3));
  // recht: Petrow hops once on "recht"
  place(H_petrowR, 0, 0, hop(t, V('recht', 'recht', 0.0), 0.42, 0.4));
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',    [MAP.x, 2.4, MAP.z + 1.0], 0.0, 23, 19.5, 18.3, 'day'],
  ['bunker',  [BUN.x, 2.6, BUN.z + 0.6], 0.03, 23, 21.0, 19.8, 'day'],
  ['aufgabe', [LAND.x, 3.0, LAND.z + 0.6], -0.02, 24, 21.0, 19.8, 'day'],
  ['feinde',  [LAND.x, 3.0, LAND.z + 1.2], 0.03, 23, 21.0, 20.0, 'day'],
  ['alarm',   [BUN.x, 3.0, BUN.z - 0.2], 0.02, 22, 20.5, 19.3, 'nightb'],
  ['raketen', [BUN.x - 0.5, 3.4, BUN.z - 2.4], -0.03, 16, 14.0, 13.0, 'nightb'],
  ['weiter',  [LAND.x + 0.3, 2.5, LAND.z + 1.0], 0.03, 23, 21.0, 20.0, 'day'],
  ['zoegert', [BUN.x - 0.2, 2.8, BUN.z + 0.9], 0.02, 22, 15.5, 14.7, 'day'],
  ['denkt',   [BUN.x + 0.1, 1.6, BUN.z + 1.0], -0.03, 23, 18.5, 17.5, 'day'],
  ['fehler',  [BUN.x, 2.4, BUN.z + 1.0], 0.03, 23, 16.5, 15.6, 'day'],
  ['recht',   [BUN.x + 0.1, 2.6, BUN.z + 0.9], -0.02, 23, 16.5, 15.5, 'day'],
  ['wolken',  [SKY.x, 3.4, SKY.z + 0.4], 0.02, 20, 22.0, 20.8, 'day'],
  ['belohnt', [MAP.x - 0.3, 2.4, MAP.z + 1.3], 0.03, 23, 17.5, 16.5, 'day'],
  ['aerger',  [MAP.x, 2.8, MAP.z + 1.4], -0.03, 23, 18.0, 17.0, 'day'],
  ['frage',   [MAP.x + 0.2, 2.6, MAP.z + 1.3], 0.03, 23, 17.0, 16.0, 'day'],
  ['cta',     [END.x + 0.1, 3.8, END.z + 0.8], 0.0, 24, 22.0, 21.0, 'day'],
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
window.__NAMED = { H_globe, H_manHook, H_compHook, H_1983, H_petrowT, H_bun, H_eye, H_usa, H_rocketS, H_su, H_flagUS, H_flagSU, H_kk, H_petrowA, H_moon, H_alarm, BLIPS, H_petrowP, H_phone, ROCKETS,
  H_petrowC, H_dots, H_big, H_petrowF, H_button, H_petrowR, H_check, H_sat, H_sun, CLOUDS, GLINTS, H_fa, H_petrowB, H_cert, H_x, H_petrowW, H_grey, H_stack, H_compQ, H_frage, H_petrowZ, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
