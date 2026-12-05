// Leonardos Bewerbung - Papercraft-Short 06.12. (key leonardo), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-benz. Alle Zeiten kommen aus data/timeline.json
// (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den
// Stichwoertern (Papiergeraeusch nur dort; leise = ohne Geraeusch).
//
// PAPER SPEC
// BRIEF   Florenz/Mailand um 1482: Leonardos Werkstatt (Rundbogenfenster, Kuppel im Fenster, Schreibtisch mit Kerze),
//         das Kastell des Herzogs in Mailand (Ziegel, Schwalbenschwanz-Zinnen, Torturm), der grosse Brief auf dem Pult mit
//         gezeichneten Kriegsmaschinen (Tragbruecke, Kanone, gepanzerter Wagen, Kampfschiff), die letzte Zeile "Malen kann
//         ich uebrigens auch.", der Herzog Ludovico Sforza (rote Robe, Gold), das Refektorium mit dem Abendmahl als
//         langer Tisch mit 13 kleinen Figuren (ohne Gesichter, ruhig und respektvoll).
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: Leonardo schreibt am Pult.
// STOCK   Karton, Pergament, Ziegel, Terrakotta.
// PALETTE Papier #dccdb0, Terrakotta #c27a52, Ziegel #b5573c, Pergament #efe2c0, Sepia #5a3a1e, Rosa-Tunika #b5566a,
//         Herzog-Rot #8e2a2a, Gold #d4a940, Haut #ecc8a2, Bart #7a5a3a.
// LIGHT   warmes Tageslicht von links (Fill 0,9); dusk (Kerzenlicht) fuer "Also schreibt Leonardo ihm einen Brief".
// LENS    fov 26 (kurze Seite), Pitch 18-24, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Terrakotta-Fliesen in der Werkstatt, Pflaster in Mailand, Steinplatten im Refektorium, Holzpult unter dem Brief.
// MOTION  Welt + Hauptfiguren stehen beim Schnitt schon; nur 1-2 neue Dinge pro Satz poppen auf ihrem Stichwort auf (enno 05.12.).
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
  ground: '#dccdb0', washA: '#d4c4a4', washB: '#e6dac2', ink: '#2e2118', skin: '#ecc8a2', collar: '#f1ebe0',
  terra: '#c27a52', terraD: '#a8603e', cob: '#a8a196', cobD: '#8c857a', stone: '#cdc3ae', stoneD: '#b3a88f',
  brick: '#b5573c', brickD: '#8e3f2a', brickL: '#c9704f', plaster: '#e8dcc0', wood: '#8f6a44', woodD: '#5e4430', woodL: '#b48a5c',
  parch: '#efe2c0', sepia: '#5a3a1e', tunic: '#b5566a', tunicD: '#8e3c50', hose: '#3a3530', cap: '#5a1e24', hair: '#6a4a30', beard: '#7a5a3a',
  duke: '#8e2a2a', dukeD: '#6a1a1a', gold: '#d4a940', dukeHair: '#2a2018', red: '#c0392b', blue: '#2f5f9a', green: '#4f7a3a',
  sky: '#cfe0e8', dome: '#c0603a', cream: '#f6efe0',
};
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30,
  bounds: { x0: -54, x1: 54, z0: -16, z1: 44 },
  view: { yaw: 0, pitch: 24, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff2dc', keyIntensity: 3.0, fill: '#efe4d2', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4ecdc', ground: '#c8b496' },
  lens: { haze: '#e2d6c0', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(1482);

// areas: the workshop, the duke's castle in Milan, the refectory, the big letter on the desk, the end card
const S = { x: 0, z: 0 }, K = { x: 34, z: 0 }, R = { x: -34, z: 0 }, L = { x: 0, z: 30 }, E = { x: 34, z: 30 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  // workshop: terracotta tiles
  torn([[S.x - 12, S.z - 7], [S.x + 12, S.z - 7], [S.x + 12, S.z + 9], [S.x - 12, S.z + 9]], C.terra, 'rgba(255,240,220,0.45)');
  for (let x = S.x - 11.5; x < S.x + 11.5; x += 1.25) for (let z = S.z - 6.5; z < S.z + 8.5; z += 1.25) { g.fillStyle = P2.rgba(((Math.round(x * 0.8) + Math.round(z * 0.8)) % 2) ? C.terraD : '#d08a62', 0.5); g.fillRect(X(x), Z(z), 1.15 * ppu, 1.15 * ppu); }
  // Milan: cobbles in front of the castle
  torn([[K.x - 13, K.z - 7], [K.x + 13, K.z - 7], [K.x + 13, K.z + 9], [K.x - 13, K.z + 9]], C.cob, 'rgba(255,245,225,0.45)');
  for (let z = K.z - 6.8; z < K.z + 8.8; z += 0.55) for (let x = K.x - 12.8 + ((Math.round(z * 4) % 2) ? 0.3 : 0); x < K.x + 12.7; x += 0.62) {
    g.fillStyle = P2.rgba(r() < 0.5 ? C.cobD : '#bdb6aa', 0.55); g.beginPath(); g.ellipse(X(x), Z(z), 0.27 * ppu, 0.2 * ppu, 0, 0, 7); g.fill(); }
  // refectory: big stone flags
  torn([[R.x - 13, R.z - 7], [R.x + 13, R.z - 7], [R.x + 13, R.z + 9], [R.x - 13, R.z + 9]], C.stone, 'rgba(255,245,225,0.45)');
  for (let x = R.x - 12.5; x < R.x + 12.5; x += 2.0) for (let z = R.z - 6.5; z < R.z + 8.5; z += 2.0) { g.fillStyle = P2.rgba(r() < 0.5 ? C.stoneD : '#ddd4c0', 0.45); g.fillRect(X(x + 0.05), Z(z + 0.05), 1.9 * ppu, 1.9 * ppu); }
  // the desk under the big letter: wood grain
  torn([[L.x - 11, L.z - 7], [L.x + 11, L.z - 7], [L.x + 11, L.z + 8], [L.x - 11, L.z + 8]], C.woodL, 'rgba(255,240,215,0.45)');
  g.strokeStyle = P2.rgba(C.woodD, 0.35); g.lineWidth = 0.06 * ppu;
  for (let z = L.z - 6.8; z < L.z + 7.8; z += 0.45) { g.beginPath(); g.moveTo(X(L.x - 10.8), Z(z)); for (let x = L.x - 10.8; x <= L.x + 10.8; x += 1.2) g.lineTo(X(x), Z(z + 0.08 * Math.sin(x * 0.7 + z))); g.stroke(); }
  // the end field: a pale card with a gold border
  torn([[E.x - 10, E.z - 7], [E.x + 10, E.z - 7], [E.x + 10, E.z + 8], [E.x - 10, E.z + 8]], '#eee4cc', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.gold, 0.6); g.lineWidth = 0.15 * ppu; g.strokeRect(X(E.x - 9.3), Z(E.z - 6.3), 18.6 * ppu, 13.6 * ppu);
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


// a figure on its own hinge (staged: hidden until its cue, then it pops up with a paper sound)
const ALL = [];
function stand(node, x, z, yaw, { h = 4.3, scale = 1 } = {}) {
  const hd = H.popup(null, null, { node, height: h, x, z, yaw, scale, sight: false });
  hd.base = [x, z]; ALL.push(hd); return hd;
}
function piece(pts, paint, x, z, yaw = 0, opts = {}) { const hd = H.popup(pts, paint, { x, z, yaw, ...opts }); hd.base = [x, z]; ALL.push(hd); return hd; }

function signCard(lines, { w = 4.6, h = 1.8, post = 1.4, col = '#f4e6c4', ink = '#3a2412', size = 0.58, accent = null } = {}) {
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.rect(gg, -w / 2, post, w, h, 0.16); }, { w: w + 0.3, h: post + h + 0.2, name: 'sign ' + lines[0] });
  return [pts, (P) => { plain('#8a6440')(P); P.layer((gg) => { gg.beginPath(); gg.roundRect(-w / 2 + 0.08, post + 0.08, w - 0.16, h - 0.16, 0.12); gg.fill(); }, col, { lip: 1, shadow: 1 });
    if (accent) P.layer((gg) => { gg.fillRect(-w / 2 + 0.25, post + 0.22, w - 0.5, 0.08); }, accent, { lip: 0.4 });
    lines.forEach((t, i) => lettered(t, { size, y: (post + h * (1 - (i + 1) / (lines.length + 1)) + 0.05) / (post + h + 0.2), col: ink, maxW: (w - 0.55) / (w + 0.3) })(P)); }];
}
// a round cream placard on a paper stick with one big printed sign
const discPts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + 0.3); D.ell(g, 0, lift + r, r, r); }, { w: 2 * r + 0.2, h: lift + 2 * r + 0.1, name });
const discPaint = (ch, r, lift, col, bg = '#f6efe0') => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, bg, { lip: 1, shadow: 1 });
  P.draw((g) => { g.save(); g.translate(0, lift + r); g.scale(1, -1); g.font = `900 ${r * 1.55}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(ch, 0, r * 0.1); g.restore(); });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };

// ---------------------------------------------------------------- people
// Leonardo: rose tunic with a belt, dark hose, long brown hair, beard, a dark red beret
// pose: 'stand' | 'write' (quill to the desk) | 'palette' (palette + brush) | 'bag' (travel bag) | 'letter' (holds the letter) | 'brush' (brush up)
function leoBody(gg, ink, pose = 'stand') {
  gg.fillStyle = ink(C.hose); D.rect(gg, -0.3, 0.1, 0.24, 1.0, 0.08); D.rect(gg, 0.06, 0.1, 0.24, 1.0, 0.08);
  gg.fillStyle = ink('#3a2418'); D.rect(gg, -0.38, 0, 0.34, 0.18, 0.08); D.rect(gg, 0.04, 0, 0.34, 0.18, 0.08);
  gg.fillStyle = ink(C.hair); D.rect(gg, -0.42, 2.45, 0.84, 0.9, 0.2);                                   // hair behind the shoulders
  gg.fillStyle = ink(C.tunic); D.poly(gg, [[-0.64, 0.92], [0.64, 0.92], [0.5, 2.78], [-0.5, 2.78]]);
  gg.fillStyle = ink(C.tunicD, 'print'); D.rect(gg, -0.58, 1.68, 1.16, 0.12); D.rect(gg, -0.62, 0.95, 1.24, 0.07);
  gg.fillStyle = ink(C.tunic);
  // left arm
  if (pose === 'palette') { D.poly(gg, [[-0.5, 2.7], [-0.72, 2.6], [-0.98, 1.85], [-0.78, 1.78]]); }
  else D.rect(gg, -0.74, 1.5, 0.22, 1.22, 0.09);
  // right arm
  if (pose === 'write') D.poly(gg, [[0.42, 2.68], [0.64, 2.6], [0.9, 1.9], [0.68, 1.84]]);
  else if (pose === 'brush' || pose === 'palette') D.poly(gg, [[0.42, 2.66], [0.62, 2.72], [1.0, 2.3], [0.86, 2.18]]);
  else if (pose === 'letter') { D.poly(gg, [[0.42, 2.66], [0.62, 2.6], [0.5, 1.95], [0.3, 1.98]]); D.poly(gg, [[-0.42, 2.66], [-0.62, 2.6], [-0.5, 1.95], [-0.3, 1.98]]); }
  else D.rect(gg, 0.52, 1.5, 0.22, 1.22, 0.09);
  gg.fillStyle = ink(C.skin);
  if (pose === 'palette') D.ell(gg, -0.9, 1.8, 0.11, 0.11); else if (pose !== 'letter') D.ell(gg, -0.63, 1.48, 0.11, 0.11);
  if (pose === 'write') D.ell(gg, 0.82, 1.84, 0.11, 0.11);
  else if (pose === 'brush' || pose === 'palette') D.ell(gg, 0.96, 2.24, 0.11, 0.11);
  else if (pose !== 'letter') D.ell(gg, 0.63, 1.48, 0.11, 0.11);
  if (pose === 'write') { gg.fillStyle = ink('#f6f2ea'); D.poly(gg, [[0.84, 1.8], [0.9, 1.84], [1.2, 2.62], [1.05, 2.66]]); }   // the quill
  if (pose === 'brush' || pose === 'palette') { gg.fillStyle = ink(C.woodD); D.poly(gg, [[0.92, 2.2], [0.99, 2.22], [1.24, 3.0], [1.17, 3.02]]); gg.fillStyle = ink(C.red); D.ell(gg, 1.23, 3.04, 0.06, 0.09); }
  if (pose === 'palette') { gg.fillStyle = ink(C.woodL); D.ell(gg, -1.0, 1.72, 0.5, 0.32); gg.fillStyle = ink('#3a2418', 'print'); D.ell(gg, -0.82, 1.7, 0.07, 0.06);
    for (const [dx, dy, c] of [[-1.3, 1.8, C.red], [-1.12, 1.95, C.blue], [-0.92, 1.96, '#e8c040'], [-1.28, 1.6, '#f6f2ea'], [-1.06, 1.52, C.green]]) { gg.fillStyle = ink(c, 'print'); D.ell(gg, dx, dy, 0.07, 0.06); } }
  if (pose === 'bag') { gg.fillStyle = ink('#6a4a2e'); D.poly(gg, [[-0.45, 2.7], [-0.3, 2.75], [0.62, 1.45], [0.48, 1.4]]); D.rect(gg, 0.3, 0.95, 0.62, 0.6, 0.1); }
  if (pose === 'letter') { gg.fillStyle = ink(C.parch); D.rect(gg, -0.42, 1.6, 0.84, 1.0, 0.04); gg.fillStyle = ink(C.sepia, 'print'); for (let i = 0; i < 4; i++) D.rect(gg, -0.3, 2.4 - i * 0.2, 0.6 - (i % 2) * 0.15, 0.03);
    gg.fillStyle = ink(C.skin); D.ell(gg, -0.44, 2.0, 0.1, 0.1); D.ell(gg, 0.44, 2.0, 0.1, 0.1); }
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.72, 0.2, 0.16); D.ell(gg, 0, 3.12, 0.31, 0.37);
  gg.fillStyle = ink(C.hair); D.ell(gg, 0, 3.36, 0.33, 0.14); D.rect(gg, -0.38, 2.75, 0.12, 0.6, 0.05); D.rect(gg, 0.26, 2.75, 0.12, 0.6, 0.05);
  gg.fillStyle = ink(C.beard); D.poly(gg, [[-0.3, 3.02], [0.3, 3.02], [0.24, 2.66], [0, 2.46], [-0.24, 2.66]]);
  gg.fillStyle = ink(C.skin, 'print'); D.rect(gg, -0.09, 2.86, 0.18, 0.05);
  gg.fillStyle = ink(C.cap); D.ell(gg, -0.04, 3.48, 0.44, 0.17); D.rect(gg, -0.32, 3.38, 0.64, 0.14, 0.05);
  eyes(gg, ink, 3.15, 0.11);
}
// Duke Ludovico Sforza: long red robe with gold trim, gold chain, dark page-boy hair, a red cap, clean-shaven
function dukeBody(gg, ink) {
  gg.fillStyle = ink(C.dukeHair); D.ell(gg, 0, 3.08, 0.4, 0.36); D.rect(gg, -0.4, 2.72, 0.8, 0.4, 0.12);
  gg.fillStyle = ink(C.duke); D.poly(gg, [[-0.78, 0.04], [0.78, 0.04], [0.56, 2.78], [-0.56, 2.78]]);
  gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -0.1, 0.04, 0.2, 2.7); D.rect(gg, -0.76, 0.06, 1.52, 0.12);
  gg.fillStyle = ink(C.dukeD); D.poly(gg, [[-0.54, 2.74], [-0.82, 2.5], [-0.98, 1.45], [-0.66, 1.4], [-0.5, 2.2]]); D.poly(gg, [[0.54, 2.74], [0.82, 2.5], [0.98, 1.45], [0.66, 1.4], [0.5, 2.2]]);
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.82, 1.4, 0.11, 0.11); D.ell(gg, 0.82, 1.4, 0.11, 0.11);
  gg.fillStyle = ink(C.gold); for (let k = 0; k < 7; k++) { const a = Math.PI * (0.15 + 0.7 * k / 6); D.ell(gg, Math.cos(a) * 0.42, 2.72 - Math.sin(a) * 0.42, 0.06, 0.06); }
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.72, 0.2, 0.16); D.ell(gg, 0, 3.12, 0.3, 0.36);
  gg.fillStyle = ink(C.dukeHair); D.ell(gg, 0, 3.36, 0.32, 0.13);
  gg.fillStyle = ink(C.dukeD); D.rect(gg, -0.3, 3.38, 0.6, 0.34, 0.14);
  eyes(gg, ink, 3.14, 0.11); smile(gg, ink, 2.9, 0.14);
}
const leo = (pose = 'stand', tag = null) => figure('Leonardo ' + pose, (gg, ink) => leoBody(gg, ink, pose), { w: pose === 'palette' || pose === 'brush' ? 3.2 : pose === 'write' ? 2.8 : 2.2, h: 3.75, side: C.tunic, tag, tagW: 3.9 });
const duke = () => figure('Herzog', dukeBody, { w: 2.2, h: 3.8, side: C.duke });

// ---------------------------------------------------------------- props
const disc = (ch, r, lift, col, x, z, yaw = 0, o = {}) => piece(discPts(r, lift, 'disc ' + ch), discPaint(ch, r, lift, col), x, z, yaw, { res: 1.3, ...o });
const sign = (lines, o, x, z, yaw = 0, po = {}) => { const [p, pa] = signCard(lines, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
const lines = (g, x0, y0, n, w, step = 0.3, seed = 3) => { const rr = P2.rng(seed); for (let i = 0; i < n; i++) g.fillRect(x0, y0 - i * step, w * (0.62 + 0.38 * rr()), 0.05); };
// a parchment sheet on a stick (with written lines)
const sheetPts = (w, h, post, name) => P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, post + 0.2); D.rect(g, -w / 2, post, w, h, 0.04); }, { w: w + 0.2, h: post + h + 0.1, name });
const sheetPaint = (w, h, post, n = 6) => (P) => { plain('#8a6440')(P);
  P.layer((g) => { g.fillRect(-w / 2, post, w, h); }, C.parch, { lip: 1, shadow: 1 });
  P.layer((g) => { lines(g, -w / 2 + 0.2, post + h - 0.35, n, w - 0.4, (h - 0.6) / n); }, C.sepia, { lip: 0, shadow: 0, shade: 0 }); };
// a sketch on parchment (Leonardo's drawings of machines), sepia lines, a small label under it
function sketch(label, drawFn, { w = 2.5, h = 1.9, post = 1.0 } = {}) {
  const pts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, post + 0.2); D.rect(g, -w / 2, post, w, h, 0.05); }, { w: w + 0.2, h: post + h + 0.1, name: 'skizze ' + label });
  return [pts, (P) => { plain('#8a6440')(P);
    P.layer((g) => { g.fillRect(-w / 2, post, w, h); }, C.parch, { lip: 1, shadow: 1 });
    P.layer((g) => { g.lineWidth = 0.06; drawFn(g, post + 0.5); }, C.sepia, { lip: 0.2, shadow: 0.3 });
    lettered(label, { size: 0.3, y: (post + 0.24) / (post + h + 0.1), col: C.sepia, maxW: (w - 0.3) / (w + 0.2) })(P); }];
}
const spokes = (g, x, y, r, n = 6) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); for (let k = 0; k < n; k++) { const a = k * Math.PI / n; g.beginPath(); g.moveTo(x - Math.cos(a) * r, y - Math.sin(a) * r); g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); g.stroke(); } };
const drawBridge = (g, y) => { g.beginPath(); g.moveTo(-1.0, y + 0.05); g.quadraticCurveTo(0, y + 1.25, 1.0, y + 0.05); g.stroke();
  g.beginPath(); g.moveTo(-1.0, y + 0.25); g.quadraticCurveTo(0, y + 1.45, 1.0, y + 0.25); g.stroke();
  for (let i = 0; i <= 10; i++) { const u = i / 10, x = -1.0 + 2 * u, yy = y + 0.05 + 2 * u * (1 - u) * 1.2; g.beginPath(); g.moveTo(x, yy); g.lineTo(x, yy + 0.2); g.stroke(); }
  g.beginPath(); g.moveTo(-1.1, y); g.lineTo(1.1, y); g.stroke(); };
const drawCannon = (g, y) => { g.save(); g.translate(-0.15, y + 0.42); g.rotate(0.28); g.fillRect(-0.55, -0.13, 1.35, 0.26); g.beginPath(); g.arc(0.82, 0, 0.12, 0, 7); g.stroke(); g.restore();
  spokes(g, -0.25, y + 0.3, 0.32, 4); g.beginPath(); g.moveTo(-0.25, y + 0.3); g.lineTo(-1.0, y); g.stroke();
  for (const [x, yy] of [[0.75, y + 0.05], [0.95, y + 0.08], [0.85, y + 0.24]]) { g.beginPath(); g.arc(x, yy, 0.08, 0, 7); g.fill(); } };
const drawTank = (g, y) => { g.beginPath(); g.moveTo(-1.0, y + 0.2); g.quadraticCurveTo(-0.6, y + 1.05, 0, y + 1.1); g.quadraticCurveTo(0.6, y + 1.05, 1.0, y + 0.2); g.closePath(); g.stroke();
  g.strokeRect(-0.16, y + 1.08, 0.32, 0.22); for (const x of [-0.7, -0.35, 0, 0.35, 0.7]) { g.beginPath(); g.arc(x, y + 0.36, 0.06, 0, 7); g.fill(); }
  for (let k = 1; k < 4; k++) { g.beginPath(); g.moveTo(-1.0 + k * 0.08, y + 0.2 + k * 0.2); g.quadraticCurveTo(0, y + 0.2 + k * 0.26 + 0.12, 1.0 - k * 0.08, y + 0.2 + k * 0.2); g.stroke(); }
  for (const x of [-0.6, 0.6]) spokes(g, x, y + 0.12, 0.13, 3); };
const drawShip = (g, y) => { g.beginPath(); g.moveTo(-1.05, y + 0.42); g.lineTo(1.05, y + 0.42); g.lineTo(0.72, y + 0.06); g.lineTo(-0.78, y + 0.06); g.closePath(); g.stroke();
  g.beginPath(); g.moveTo(-0.2, y + 0.42); g.lineTo(-0.2, y + 1.3); g.stroke(); g.beginPath(); g.moveTo(-0.15, y + 1.25); g.lineTo(0.55, y + 0.55); g.lineTo(-0.15, y + 0.55); g.stroke();
  spokes(g, 0.55, y + 0.24, 0.26, 4); g.beginPath(); g.moveTo(1.05, y + 0.42); g.lineTo(1.18, y + 0.34); g.stroke();
  for (const x0 of [-1.1, -0.4, 0.3]) { g.beginPath(); g.moveTo(x0, y - 0.08); g.quadraticCurveTo(x0 + 0.17, y + 0.02, x0 + 0.35, y - 0.08); g.quadraticCurveTo(x0 + 0.52, y - 0.18, x0 + 0.7, y - 0.08); g.stroke(); } };
const drawFlyer = (g, y) => { g.beginPath(); g.ellipse(0, y + 0.45, 0.16, 0.3, 0, 0, 7); g.fill();
  for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 0.15, y + 0.6); g.quadraticCurveTo(s * 0.8, y + 1.25, s * 1.5, y + 0.95); for (let k = 0; k < 4; k++) g.quadraticCurveTo(s * (1.35 - k * 0.3), y + 0.62, s * (1.2 - k * 0.3), y + 0.68 - k * 0.05);
    g.closePath(); g.stroke(); for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo(s * 0.2, y + 0.6); g.lineTo(s * (1.45 - k * 0.3), y + 0.95 - k * 0.06); g.stroke(); } } };
// a red X on a stick (never built)
const crossPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 2.35); g.save(); g.translate(0, 2.4); g.rotate(0.78); D.rect(g, -1.35, -0.18, 2.7, 0.36, 0.1); g.rotate(-1.56); D.rect(g, -1.35, -0.18, 2.7, 0.36, 0.1); g.restore(); }, { w: 2.2, h: 3.5, name: 'kreuz' });
const crossPaint = (P) => { P.gradient('#d8403a', '#b02e28', 0.5); P.felt(0.4); P.innerShade('#5a1a10', { alpha: 0.3, blurPx: 5 }); };
// a green tick on a round placard
const tickPts = discPts(0.85, 3.8, 'haken');
const tickPaint = (P) => { plain('#7a5a36')(P); const cy = 3.8 + 0.85;
  P.layer((g) => { g.beginPath(); g.arc(0, cy, 0.85, 0, 7); g.fill(); }, C.cream, { lip: 1, shadow: 1 });
  P.layer((g) => { D.poly(g, [[-0.5, cy + 0.05], [-0.3, cy + 0.25], [-0.1, cy - 0.02], [0.4, cy + 0.5], [0.58, cy + 0.32], [-0.1, cy - 0.42]]); }, '#3f8a3a', { lip: 0.6, shadow: 0.6 });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// the duke's crown on a stick (a duke rules like a little king)
const crownPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 3.6); D.poly(g, [[-0.9, 3.5], [0.9, 3.5], [0.95, 4.0], [1.05, 4.75], [0.55, 4.25], [0, 4.95], [-0.55, 4.25], [-1.05, 4.75], [-0.95, 4.0]]); }, { w: 2.3, h: 5.1, name: 'krone' });
const crownPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { D.poly(g, [[-0.9, 3.5], [0.9, 3.5], [0.95, 4.0], [1.05, 4.75], [0.55, 4.25], [0, 4.95], [-0.55, 4.25], [-1.05, 4.75], [-0.95, 4.0]]); }, C.gold, { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-0.9, 3.55, 1.8, 0.16); }, '#b48a2a', { lip: 0.3 });
  P.layer((g) => { for (const [x, c] of [[-0.5, 0], [0, 1], [0.5, 0]]) { g.fillStyle = c ? '#2f5f9a' : '#c0392b'; g.beginPath(); g.arc(x, 3.88, 0.12, 0, 7); g.fill(); } }, '#c0392b', { lip: 0.4 }); };
// a little map on a stick: the city with its walls and the land around it
const mapPts = sheetPts(2.6, 2.0, 1.0, 'karte');
const mapPaint = (P) => { plain('#8a6440')(P); const y0 = 1.0;
  P.layer((g) => { g.fillRect(-1.3, y0, 2.6, 2.0); }, '#a8bd6a', { lip: 1, shadow: 1 });
  P.layer((g) => { for (const [x, y, w, h] of [[-1.2, y0 + 0.1, 0.8, 0.6], [0.45, y0 + 1.3, 0.75, 0.6], [0.5, y0 + 0.1, 0.7, 0.5], [-1.2, y0 + 1.35, 0.6, 0.55]]) g.fillRect(x, y, w, h); }, '#d8b85a', { lip: 0.4 });
  P.layer((g) => { g.lineWidth = 0.12; g.beginPath(); g.moveTo(-1.3, y0 + 0.9); g.quadraticCurveTo(-0.4, y0 + 0.4, 1.3, y0 + 0.8); g.stroke(); }, '#5a8ab0', { lip: 0.2 });
  P.layer((g) => { g.beginPath(); g.arc(0, y0 + 1.0, 0.5, 0, 7); g.fill(); }, C.brick, { lip: 0.7, shadow: 0.8 });
  P.layer((g) => { for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; g.fillRect(Math.cos(a) * 0.5 - 0.08, y0 + 1.0 + Math.sin(a) * 0.5 - 0.08, 0.16, 0.16); } g.beginPath(); g.arc(0, y0 + 1.0, 0.3, 0, 7); g.fill(); }, C.brickD, { lip: 0.3 }); };
// the palette with paint and a brush, on a stick
const palPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 2.4); D.ell(g, 0, 2.9, 0.95, 0.65); }, { w: 2.1, h: 3.6, name: 'palette' });
const palPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.ellipse(0, 2.9, 0.95, 0.65, 0, 0, 7); g.fill(); }, C.woodL, { lip: 1, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.ellipse(0.45, 2.75, 0.13, 0.11, 0, 0, 7); g.fill(); }, '#4a3020', { lip: 0.3 });
  P.layer((g) => { for (const [x, y, c] of [[-0.55, 3.1, C.red], [-0.2, 3.3, C.blue], [0.2, 3.32, '#e8c040'], [-0.6, 2.7, '#f6f2ea'], [-0.2, 2.55, C.green]]) { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, 0.16, 0.12, 0, 0, 7); g.fill(); } }, C.red, { lip: 0.4, shadow: 0.5 });
  P.layer((g) => { g.save(); g.translate(0.2, 2.9); g.rotate(-0.7); g.fillRect(-0.9, -0.04, 1.6, 0.08); g.fillStyle = '#c0392b'; g.fillRect(-1.05, -0.06, 0.18, 0.12); g.restore(); }, C.woodD, { lip: 0.3 }); };
// the easel with a blank canvas, and the portrait that appears on it
const easelPiece = () => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.woodD); D.poly(gg, [[-1.05, 0], [-0.88, 0], [-0.18, 5.0], [-0.32, 5.0]]); D.poly(gg, [[1.05, 0], [0.88, 0], [0.18, 5.0], [0.32, 5.0]]); D.rect(gg, -0.07, 0, 0.14, 5.1);
  gg.fillStyle = ink(C.wood); D.rect(gg, -1.25, 1.78, 2.5, 0.16, 0.04);
  gg.fillStyle = ink('#f4ecd8'); D.rect(gg, -1.05, 1.94, 2.1, 2.6, 0.03);
}, { w: 2.7, h: 5.2, name: 'staffelei' });
const portraitPts = P2.fromDrawing((g) => { D.rect(g, -0.06, 0, 0.12, 2.0); D.rect(g, -1.15, 1.92, 2.3, 2.72, 0.05); }, { w: 2.5, h: 4.8, name: 'bild' });
const portraitPaint = (P) => { plain(C.wood)(P); const y0 = 1.92;
  P.layer((g) => { g.fillRect(-1.15, y0, 2.3, 2.72); }, C.gold, { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-0.98, y0 + 0.17, 1.96, 2.38); }, '#2a2620', { lip: 0.5 });
  P.layer((g) => { D.poly(g, [[-0.85, y0 + 0.17], [0.85, y0 + 0.17], [0.6, y0 + 1.2], [-0.6, y0 + 1.2]]); }, '#3f5f8a', { lip: 0.5 });   // dress
  P.layer((g) => { g.beginPath(); g.ellipse(0, y0 + 1.62, 0.32, 0.4, 0, 0, 7); g.fill(); g.fillRect(-0.1, y0 + 1.1, 0.2, 0.3); }, '#e6c4a0', { lip: 0.5 });
  P.layer((g) => { g.beginPath(); g.ellipse(0, y0 + 1.86, 0.36, 0.22, 0, 0, 7); g.fill(); g.fillRect(-0.36, y0 + 1.3, 0.14, 0.56); g.fillRect(0.22, y0 + 1.3, 0.14, 0.56); }, '#3a2618', { lip: 0.4 });
  P.layer((g) => { g.beginPath(); g.ellipse(-0.36, y0 + 0.8, 0.22, 0.36, -0.4, 0, 7); g.fill(); g.beginPath(); g.arc(-0.24, y0 + 1.12, 0.12, 0, 7); g.fill(); }, '#f4f0ea', { lip: 0.5, shadow: 0.6 });   // the small white animal (an ermine)
  P.layer((g) => { g.beginPath(); g.ellipse(0.1, y0 + 0.78, 0.12, 0.08, 0, 0, 7); g.fill(); }, '#e6c4a0', { lip: 0.3 }); };
// the Last Supper: a long table with a white cloth, 13 small figures without faces, three windows behind
const ROBES = ['#6a7a4a', '#c08a3a', '#8a5a7a', '#3f5f7f', '#a0603a', '#5a6a7a', '#7a4a3a', '#4a6a5a', '#b07a4a', '#6a5a8a', '#8a7a4a', '#5a4a6a'];
const HAIRS = ['#5a3a26', '#8a8078', '#3a2a1e', '#6a4a30', '#a09080', '#4a3020'];
const supperPiece = (W = 7.2, Hh = 4.3, y0 = 2.0) => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.plaster); D.rect(gg, -W / 2 + 0.6, 0, 0.12, y0 + 0.1); D.rect(gg, W / 2 - 0.72, 0, 0.12, y0 + 0.1);
  gg.fillStyle = ink('#9a8a6a'); D.rect(gg, -W / 2, y0, W, Hh, 0.03);
  gg.fillStyle = ink('#c4b9a0'); D.rect(gg, -W / 2 + 0.15, y0 + 0.15, W - 0.3, Hh - 0.3);
  // the room: dark wall hangings left and right, a coffered ceiling band, three windows behind the middle
  gg.fillStyle = ink('#6e6656', 'print'); D.rect(gg, -W / 2 + 0.15, y0 + 0.15, 0.45, Hh - 0.3); D.rect(gg, W / 2 - 0.6, y0 + 0.15, 0.45, Hh - 0.3);
  D.rect(gg, -W / 2 + 0.15, y0 + Hh - 0.55, W - 0.3, 0.4);
  gg.fillStyle = ink(C.sky); D.rect(gg, -0.5, y0 + 1.95, 1.0, 1.35, 0.02); D.ell(gg, 0, y0 + 3.3, 0.5, 0.26); D.rect(gg, -1.55, y0 + 2.1, 0.5, 0.95); D.rect(gg, 1.05, y0 + 2.1, 0.5, 0.95);
  gg.fillStyle = ink('#9ab07a', 'print'); D.rect(gg, -0.5, y0 + 1.95, 1.0, 0.3); D.rect(gg, -1.55, y0 + 2.1, 0.5, 0.22); D.rect(gg, 1.05, y0 + 2.1, 0.5, 0.22);
  const T = y0 + 1.15;   // top edge of the table
  // a seated person behind the table: shoulders, round head with hair, arms resting on the cloth; lean = toward the neighbours
  const person = (x, lean, robe, hair, { big = 1, up = 0, longHair = false } = {}) => {
    const sw = 0.25 * big, sh = 0.6 * big + up, hx = x + lean * 1.6, hy = T + sh + 0.22 * big;
    gg.fillStyle = ink(robe); D.poly(gg, [[x - sw - 0.04, T - 0.2], [x + sw + 0.04, T - 0.2], [x + lean + sw, T + sh - 0.06], [x + lean + sw - 0.08, T + sh + 0.02], [x + lean - sw + 0.08, T + sh + 0.02], [x + lean - sw, T + sh - 0.06]]);
    gg.fillStyle = ink(C.skin); D.rect(gg, hx - 0.05 * big, T + sh - 0.04, 0.1 * big, 0.12);
    if (longHair) { gg.fillStyle = ink(hair); D.rect(gg, hx - 0.2 * big, hy - 0.2 * big, 0.4 * big, 0.3 * big, 0.08); }
    gg.fillStyle = ink(C.skin); D.ell(gg, hx, hy, 0.17 * big, 0.2 * big);
    gg.fillStyle = ink(hair); D.ell(gg, hx, hy + 0.1 * big, 0.18 * big, 0.11 * big);
  };
  // arms on the table (drawn after the cloth): a sleeve from the shoulder down to a hand on the table top
  const arms = (x, lean, robe, { big = 1, up = 0, spread = 0.2 } = {}) => {
    const sw = 0.25 * big, sh = 0.6 * big + up;
    for (const s of [-1, 1]) { const sx = x + lean + s * (sw - 0.04), hx = x + s * (sw + spread * big);
      gg.fillStyle = ink(robe); D.poly(gg, [[sx - 0.07, T + sh - 0.1], [sx + 0.07, T + sh - 0.1], [hx + 0.08, T + 0.02], [hx - 0.08, T + 0.02]]);
      gg.fillStyle = ink(C.skin); D.ell(gg, hx, T - 0.01, 0.08 * big, 0.06 * big); }
  };
  // twelve, in four groups of three; in each group the outer two lean toward the one in the middle
  const xs = [-2.86, -2.4, -1.94, -1.4, -0.98, -0.56, 0.56, 0.98, 1.4, 1.94, 2.4, 2.86];
  const LEAN = [0.07, 0, -0.07, 0.07, 0, -0.06, 0.06, 0, -0.07, 0.07, 0, -0.07];
  const UP = [0, 0.08, 0.02, -0.02, 0.1, 0, 0, 0.1, -0.02, 0.02, 0.08, 0];
  xs.forEach((x, i) => person(x, LEAN[i], ROBES[i], HAIRS[i % HAIRS.length], { up: UP[i], longHair: i % 4 === 1 }));
  // the figure in the middle, a little larger, framed by the light of the window: red robe, blue mantle, long hair
  person(0, 0, '#a8382e', '#5a3a26', { big: 1.2, up: 0.02, longHair: true });
  gg.fillStyle = ink('#2f4f8a'); D.poly(gg, [[0.02, T - 0.2], [0.36, T - 0.2], [0.33, T + 0.66], [0.12, T + 0.74]]);
  // the long white cloth
  gg.fillStyle = ink('#f2eee4'); D.rect(gg, -3.2, y0 + 0.3, 6.4, T - y0 - 0.3, 0.03);
  gg.fillStyle = ink('#cfc8b8', 'print'); for (let x = -2.95; x < 3.1; x += 0.45) D.rect(gg, x, y0 + 0.3, 0.03, T - y0 - 0.42); D.rect(gg, -3.2, T - 0.1, 6.4, 0.04);
  gg.fillStyle = ink('#d8c8a0', 'print'); for (const x of [-2.63, -1.67, -0.77, 0.77, 1.67, 2.63]) D.ell(gg, x, T - 0.02, 0.12, 0.035);
  gg.fillStyle = ink('#c9a046', 'print'); for (const x of [-2.17, -1.19, 1.19, 2.17]) D.rect(gg, x - 0.04, T - 0.02, 0.08, 0.14);
  xs.forEach((x, i) => arms(x, LEAN[i], ROBES[i], { up: UP[i], spread: i % 3 === 1 ? 0.12 : 0.2 }));
  // the middle figure's arms open in a triangle: hands far out on the table
  arms(0, 0, '#a8382e', { big: 1.2, up: 0.02, spread: 0.42 });
}, { w: W + 0.2, h: y0 + Hh + 0.1, name: 'abendmahl' });

// ---------------------------------------------------------------- the world (stands before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
const flatCard = (pts, paint, x, z, o = {}) => add(H.popup(pts, paint, { x, z, yaw: 0, res: 0.8, ...o }));
// the workshop: back wall with two arched windows (the dome of Florence in one), shelves with books, a hanging sketch
const studioPts = P2.fromDrawing((g) => { D.rect(g, -7, 0, 14, 7.4); }, { w: 14.2, h: 7.5, name: 'werkstatt' });
flatCard(studioPts, (P) => { plain(C.plaster)(P); P.felt(0.5);
  P.layer((g) => { g.fillRect(-7, 0, 14, 0.9); }, '#b89a74', { lip: 0.6 });
  P.layer((g) => { for (const x of [-4.4, 2.4]) { g.beginPath(); g.moveTo(x, 2.4); g.lineTo(x, 4.9); g.arc(x + 1.0, 4.9, 1.0, Math.PI, 0, true); g.lineTo(x + 2.0, 2.4); g.closePath(); g.fill(); } }, '#9a7a54', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (const x of [-4.25, 2.55]) { g.beginPath(); g.moveTo(x, 2.55); g.lineTo(x, 4.9); g.arc(x + 0.85, 4.9, 0.85, Math.PI, 0, true); g.lineTo(x + 1.7, 2.55); g.closePath(); g.fill(); } }, C.sky, { lip: 0.6 });
  P.layer((g) => { g.beginPath(); g.ellipse(3.4, 3.2, 0.55, 0.62, 0, 0, Math.PI); g.fill(); g.fillRect(2.85, 2.55, 1.1, 0.65); g.fillRect(3.33, 3.7, 0.14, 0.3); g.fillRect(2.55, 2.55, 1.7, 0.3); }, C.dome, { lip: 0.5 });
  P.layer((g) => { g.fillRect(-4.25, 2.55, 1.7, 0.4); }, '#8aa06a', { lip: 0.4 });
  P.layer((g) => { g.fillRect(-1.6, 4.3, 3.0, 0.14); g.fillRect(-1.6, 3.1, 3.0, 0.14); }, C.woodD, { lip: 0.6, shadow: 1 });
  P.layer((g) => { const cols = ['#8e3c3c', '#3f5f7f', '#6a7a4a', '#a07a3a', '#5a4a6a']; for (let k = 0; k < 9; k++) { g.fillStyle = cols[k % 5]; g.fillRect(-1.5 + k * 0.32, 4.44, 0.24, 0.5 + (k % 3) * 0.12); g.fillRect(-1.5 + k * 0.3, 3.24, 0.22, 0.45 + (k % 2) * 0.15); } }, '#8e3c3c', { lip: 0.4, shadow: 0.6 });
  P.layer((g) => { g.fillRect(4.9, 3.2, 1.4, 1.8); g.fillRect(-6.3, 3.4, 1.3, 1.6); }, C.parch, { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.lineWidth = 0.05; drawFlyer(g, 3.6); g.save(); g.translate(-5.65, 0); g.scale(0.5, 0.5); drawCannon(g, 7.6); g.restore(); }, C.sepia, { lip: 0, shadow: 0, shade: 0 }); },
  S.x, S.z - 4.5, { res: 0.9 });
// the writing desk with a candle, the inkpot and a sheet
const deskPiece = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.woodD); D.rect(gg, -2.0, 0, 0.26, 1.7); D.rect(gg, 1.74, 0, 0.26, 1.7);
  gg.fillStyle = ink(C.wood); D.rect(gg, -2.3, 1.55, 4.6, 0.32, 0.05); D.rect(gg, -1.75, 0.9, 3.5, 0.6, 0.04);
  gg.fillStyle = ink(C.woodL, 'print'); D.rect(gg, -0.3, 1.12, 0.6, 0.12);
  gg.fillStyle = ink(C.parch); D.poly(gg, [[-1.0, 1.87], [0.5, 1.87], [0.42, 2.08], [-0.92, 2.08]]);
  gg.fillStyle = ink('#2a2420'); D.rect(gg, 1.0, 1.87, 0.36, 0.34, 0.08);
  gg.fillStyle = ink('#f6f2ea'); D.poly(gg, [[1.2, 2.15], [1.28, 2.15], [1.6, 3.0], [1.44, 3.02]]);
  gg.fillStyle = ink('#b48a3a'); D.rect(gg, -1.9, 1.87, 0.5, 0.1, 0.03); gg.fillStyle = ink('#f4ecd8'); D.rect(gg, -1.75, 1.97, 0.2, 0.75, 0.04);
}, { w: 4.8, h: 3.1, name: 'pult' });
add(H.popup(deskPiece[0], deskPiece[1], { x: S.x + 0.6, z: S.z + 1.4, yaw: 0, res: 1.3 }));
const flamePts = P2.fromDrawing((g) => { D.rect(g, -0.02, 0, 0.04, 2.7); D.ell(g, 0, 2.85, 0.1, 0.17); }, { w: 0.3, h: 3.1, name: 'flamme' });
const H_flame = add(H.popup(flamePts, (P) => { P.gradient('#fff2a0', '#f2a030', 0.5); P.glow((g) => { g.globalAlpha = 0.9; g.fillRect(-9, 2.6, 18, 9); }); }, { x: S.x + 0.6 - 1.65, z: S.z + 1.36, yaw: 0, res: 1.4 }));
H.glowing(H_flame.group);
// Milan: the castle wall with swallowtail battlements, the gate tower in the middle, two corner towers
const merlons = (g, x0, x1, y, m = 0.9) => { for (let x = x0; x < x1 - 0.1; x += m) { D.poly(g, [[x + 0.08, y - 0.05], [x + m - 0.08, y - 0.05], [x + m - 0.08, y + 0.75], [x + m / 2, y + 0.45], [x + 0.08, y + 0.75]]); } };
const wallPts = P2.fromDrawing((g) => { D.rect(g, -11, 0, 22, 5.0); merlons(g, -11, 11, 4.95); }, { w: 22.2, h: 5.9, name: 'mauer' });
const brickPaint = (w, h) => (P) => { P.gradient(C.brickL, C.brick, 0.5); P.felt(0.5);
  P.layer((g) => { for (let y = 0.3; y < h; y += 0.42) for (let x = -w / 2 + ((Math.round(y * 2.4) % 2) ? 0.35 : 0); x < w / 2; x += 0.85) g.fillRect(x, y, 0.04, 0.42); for (let y = 0.3; y < h; y += 0.42) g.fillRect(-w / 2, y, w, 0.035); }, C.brickD, { lip: 0, shadow: 0, shade: 0 });
  P.innerShade('#4a1a0a', { alpha: 0.3, blurPx: 10 }); };
flatCard(wallPts, (P) => { brickPaint(22, 5.8)(P); P.layer((g) => { for (const x of [-8, -4.5, 4.5, 8]) { g.fillRect(x - 0.25, 2.6, 0.5, 1.0); } }, '#3a2418', { lip: 0.4 }); }, K.x, K.z - 5.6);
const towerPts = P2.fromDrawing((g) => { D.rect(g, -2.3, 0, 4.6, 8.0); merlons(g, -2.3, 2.3, 7.95, 0.92); D.rect(g, -1.4, 8.4, 2.8, 2.4); D.poly(g, [[-1.6, 10.7], [1.6, 10.7], [0, 12.1]]); }, { w: 4.8, h: 12.2, name: 'torturm' });
flatCard(towerPts, (P) => { brickPaint(4.6, 12)(P);
  P.layer((g) => { g.beginPath(); g.moveTo(-1.1, 0); g.lineTo(-1.1, 2.4); g.arc(0, 2.4, 1.1, Math.PI, 0, true); g.lineTo(1.1, 0); g.closePath(); g.fill(); }, '#3a2418', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (const [x, y] of [[-1.2, 5.0], [0.8, 5.0], [-0.2, 9.0]]) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 0.9); g.arc(x + 0.2, y + 0.9, 0.2, Math.PI, 0, true); g.lineTo(x + 0.4, y); g.closePath(); g.fill(); } }, '#2a2420', { lip: 0.5 });
  P.layer((g) => { g.fillRect(-2.3, 7.4, 4.6, 0.18); }, '#e8dcc0', { lip: 0.4 });
  P.layer((g) => { D.poly(g, [[-1.6, 10.7], [1.6, 10.7], [0, 12.1]]); }, '#7a6a5a', { lip: 0.5 }); }, K.x, K.z - 5.0, { res: 1.0 });
const cornerPts = P2.fromDrawing((g) => { D.rect(g, -1.8, 0, 3.6, 6.8); merlons(g, -1.8, 1.8, 6.75, 0.9); }, { w: 3.8, h: 7.6, name: 'eckturm' });
for (const dx of [-9.5, 9.5]) flatCard(cornerPts, brickPaint(3.6, 7.6), K.x + dx, K.z - 5.0);
// the refectory: long plaster wall, three lunettes up top, a dark wainscot
const refPts = P2.fromDrawing((g) => { D.rect(g, -10, 0, 20, 8.2); }, { w: 20.2, h: 8.3, name: 'refektorium' });
flatCard(refPts, (P) => { plain('#e4d8bc')(P); P.felt(0.5);
  P.layer((g) => { g.fillRect(-10, 0, 20, 1.2); }, '#8a7a5e', { lip: 0.6 });
  P.layer((g) => { g.lineWidth = 0.14; for (const x of [-3.4, 0, 3.4]) { g.beginPath(); g.arc(x, 7.0, 1.6, Math.PI, 0, true); g.stroke(); } g.fillRect(-10, 6.95, 20, 0.12); }, '#b8a888', { lip: 0.3 });
  P.layer((g) => { for (const x of [-8.4, 8.4]) { g.beginPath(); g.moveTo(x - 0.6, 2.6); g.lineTo(x - 0.6, 5.2); g.arc(x, 5.2, 0.6, Math.PI, 0, true); g.lineTo(x + 0.6, 2.6); g.closePath(); g.fill(); } }, C.sky, { lip: 0.6, shadow: 1 }); },
  R.x, R.z - 4.4, { res: 0.9 });
// fill: potted laurel at the edges of each area
const bushPrint = (col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.15), 0.3); P.felt(0.5); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.35, blurPx: 8 }); };
const potPts = P2.fromDrawing((g) => { D.poly(g, [[-0.5, 0], [0.5, 0], [0.65, 0.9], [-0.65, 0.9]]); D.ell(g, 0, 1.9, 1.0, 1.1); }, { w: 2.2, h: 3.1, name: 'pflanze' });
const potPaint = (P) => { bushPrint('#4f6a3a')(P); P.layer((g) => { g.beginPath(); g.moveTo(-0.5, 0); g.lineTo(0.5, 0); g.lineTo(0.65, 0.9); g.lineTo(-0.65, 0.9); g.closePath(); g.fill(); }, '#b8693e', { lip: 0.8 }); };
for (const [x, z] of [[S.x - 8, S.z - 2.6], [S.x + 8, S.z - 2.6], [K.x - 7, K.z - 3.0], [K.x + 7, K.z - 3.0], [R.x - 7.5, R.z - 2.6], [R.x + 7.5, R.z - 2.6], [E.x - 8, E.z - 4], [E.x + 8, E.z - 4]]) add(H.popup(potPts, potPaint, { x, z, yaw: 0.1 }));

// ---------------------------------------------------------------- the staged cast, scene by scene
// hook: Leonardo writes at his desk; "Maler" -> the palette, "Kriegsmaschinen" -> a sketch of a cannon
const H_leoHook = stand(leo('write'), S.x + 0.6, S.z + 0.5, 0.0, { h: 4.3 });
const H_palHook = piece(palPts, palPaint, S.x - 1.3, S.z + 2.4, 0.05, { res: 1.4 }); H_palHook.lift = 1.0;
const H_skHook = piece(...sketch('Kanone', drawCannon, { w: 2.2, h: 1.75, post: 3.3 }), S.x + 2.1, S.z + 2.3, -0.05, { res: 1.4 });
// leonardo: Leonardo in front of his desk, his name
const H_leoName = stand(leo('stand'), S.x - 1.0, S.z + 2.8, 0.04, { h: 4.3 });
const H_nameL = sign(['Leonardo da Vinci'], { w: 4.3, h: 1.1, post: 5.0, size: 0.56, accent: C.tunic }, S.x - 0.9, S.z + 2.2, 0.0);
// mailand: Leonardo with his bag in front of the castle, "1482"; "Mailand" over the gate; the duke and his name
const H_leoTravel = stand(leo('bag'), K.x - 2.3, K.z + 2.6, 0.06, { h: 4.3 });
const H_jahr = sign(['1482'], { w: 2.4, h: 1.1, post: 4.9, size: 0.62, accent: C.blue }, K.x - 1.9, K.z + 2.0, 0.04);
const H_mailand = sign(['Mailand'], { w: 3.4, h: 1.15, post: 6.0, size: 0.62, accent: C.brick }, K.x - 0.1, K.z - 1.8, 0.0);
const H_duke1 = stand(duke(), K.x + 1.7, K.z + 1.8, -0.05, { h: 4.3 });
const H_nameD = sign(['Ludovico Sforza'], { w: 3.8, h: 1.1, post: 4.4, size: 0.54, accent: C.duke }, K.x + 1.5, K.z + 1.2, -0.03);
// herzog: the duke, a little map of the city and its land; "König" -> the crown
const H_duke2 = stand(duke(), K.x + 0.4, K.z + 1.8, 0.0, { h: 4.3 });
const H_map = piece(mapPts, mapPaint, K.x + 2.1, K.z + 2.5, -0.06, { res: 1.4 });
const H_crown = piece(crownPts, crownPaint, K.x - 1.4, K.z + 1.4, 0.05, { res: 1.4 });
// brief (evening, candle): Leonardo writes; "Brief" -> the letter on its stick
const H_leoBrief = stand(leo('write'), S.x + 0.6, S.z + 0.5, 0.0, { h: 4.3 });
const H_letterB = piece(sheetPts(1.9, 2.5, 1.6, 'brief klein'), sheetPaint(1.9, 2.5, 1.6, 7), S.x - 1.3, S.z + 2.6, 0.05, { res: 1.5 });
// maschinen + nie + malen: the big letter on the desk; four sketches (bridge, cannon, armoured wagon, ship)
const LET_W = 5.2, LET_H = 7.0;
const H_letter = piece(sheetPts(LET_W, LET_H - 0.4, 0.4, 'brief gross'), (P) => { sheetPaint(LET_W, LET_H - 0.4, 0.4, 0)(P);
  P.layer((g) => { g.fillRect(-1.6, LET_H - 0.75, 3.2, 0.09); lines(g, -2.25, LET_H - 1.25, 13, 4.5, 0.34, 7); }, C.sepia, { lip: 0, shadow: 0, shade: 0 }); }, L.x, L.z - 1.0, 0.0, { res: 1.2 });
const SK = [['Brücke', drawBridge, -1.3, 0.2, 3.7], ['Kanone', drawCannon, 1.3, 0.2, 3.7], ['Panzerwagen', drawTank, -1.3, 1.0, 1.0], ['Kampfschiff', drawShip, 1.3, 1.0, 1.0]]
  .map(([lab, fn, dx, dz, post], i) => piece(...sketch(lab, fn, { post }), L.x + dx, L.z + dz, 0.03 * (i % 2 ? -1 : 1), { res: 1.4 }));
const H_cross = piece(crossPts, crossPaint, L.x, L.z + 1.7, 0.0, { res: 1.3, scale: 1.35 });
const H_lastLine = piece(P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 1.1); D.rect(g, -2.45, 1.0, 4.9, 0.85, 0.06); }, { w: 5.1, h: 1.95, name: 'letzte zeile' }),
  (P) => { plain('#8a6440')(P); P.layer((g) => { g.fillRect(-2.45, 1.0, 4.9, 0.85); }, '#f6ecd0', { lip: 1, shadow: 1 });
    lettered('Malen kann ich übrigens auch.', { size: 0.42, y: 1.43 / 1.95, col: '#4a2a14', weight: 'italic bold', maxW: 4.4 / 5.1 })(P); }, L.x, L.z - 0.55, 0.0, { res: 1.6 });
// stelle: the duke and Leonardo; "Stelle" -> a green tick
const H_duke3 = stand(duke(), K.x + 1.5, K.z + 1.8, -0.04, { h: 4.3 });
const H_leoStelle = stand(leo('letter'), K.x - 1.5, K.z + 1.8, 0.04, { h: 4.3 });
const H_tick = piece(tickPts, tickPaint, K.x, K.z + 1.1, 0.0, { res: 1.4 });
// jahre: Leonardo in Milan; "Jahre" -> "17 Jahre"
const H_leoJ = stand(leo('stand'), K.x - 1.6, K.z + 2.4, 0.05, { h: 4.3 });
const H_mailand2 = sign(['Mailand'], { w: 3.4, h: 1.15, post: 6.0, size: 0.62, accent: C.brick }, K.x - 0.1, K.z - 1.8, 0.0);
const H_17 = sign(['17 Jahre'], { w: 3.2, h: 1.2, post: 3.9, size: 0.64, accent: C.gold }, K.x + 1.5, K.z + 1.7, -0.04);
// maler: Leonardo with palette and brush at the easel; the portrait appears
const H_leoMaler = stand(leo('palette'), R.x - 1.2, R.z + 2.4, 0.05, { h: 4.3 });
const H_easel = piece(...easelPiece(), R.x + 1.4, R.z + 1.9, -0.04, { res: 1.3 });
const H_portrait = piece(portraitPts, portraitPaint, R.x + 1.4, R.z + 2.05, -0.04, { res: 1.6 });
// abendmahl: the painting on the refectory wall; Leonardo with his brush; the name of the painting
const H_supper = piece(...supperPiece(), R.x, R.z - 3.9, 0.0, { res: 1.4 });
const H_leoA = stand(leo('brush'), R.x - 1.6, R.z + 2.4, 0.08, { h: 4.3 });
const H_nameA = sign(['Das Abendmahl'], { w: 3.4, h: 1.05, post: 0.35, size: 0.54, col: '#f6efe0', accent: C.gold }, R.x + 0.8, R.z + 2.6, 0.0);
// frage: Leonardo with his letter, a question mark
const H_leoF = stand(leo('letter'), S.x - 0.9, S.z + 2.8, 0.04, { h: 4.3 });
const H_frage = disc('?', 0.95, 3.4, '#1f4f7a', S.x + 1.8, S.z + 2.4, -0.04, { res: 1.4 });
// cta: Leonardo with his name, the flying machine sketch, the podcast logo, "Link in der Bio"
const H_leoZ = stand(leo('stand', 'Leonardo da Vinci'), E.x - 1.9, E.z + 1.0, 0.03, { h: 4.3 });
const H_flug = piece(...sketch('Flugmaschine', drawFlyer, { w: 3.3, h: 2.0, post: 2.2 }), E.x + 1.6, E.z + 1.2, -0.04, { res: 1.4 });
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const H_logo = piece(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); },
  E.x + 0.2, E.z - 1.8, 0.0, { res: 2.2 });
const H_bio = sign(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.blue }, E.x - 0.3, E.z + 4.4, 0.0);

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 34, wind: [0.4, 0.2] });
life.motes({ count: 50, colors: ['#f6eedc', '#e2d6bc'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(S.x, 0, S.z + 1);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_leoHook];
H.cue(0.05, () => {
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  for (const h of FIRST) H.fold(h, true, 0.3);
});
// [handle, cue (film time, null = stands from the pre-roll), visible from, visible until]
const pre = (h, id, until = id) => [h, S0(id) - 0.6, S0(id), S1(until)];        // stands silently when the shot opens
const pop = (h, id, key, lead = LEAD, until = id) => [h, V(id, key, lead), 0, S1(until)];   // pops on its word (paper sound)
const quiet = (e) => { e.quiet = true; return e; };                               // rises on its word without a paper sound
const STAGED = [
  // enno 05.12.: not everything pops. Figures and setting already stand at the cut; only what the voice newly brings in pops on its word.
  [H_leoHook, null, 0, S1('hook')], pop(H_palHook, 'hook', 'maler'), pop(H_skHook, 'hook', 'kriegsmaschinen'),
  pre(H_leoName, 'leonardo'), pop(H_nameL, 'leonardo', 'leonardo'),
  pre(H_leoTravel, 'mailand'), pre(H_jahr, 'mailand'), pre(H_duke1, 'mailand'), pop(H_mailand, 'mailand', 'mailand'), pop(H_nameD, 'mailand', 'sforza', LEAD + 0.1),
  pre(H_duke2, 'herzog'), pre(H_map, 'herzog'), pop(H_crown, 'herzog', 'koenig'),
  pre(H_leoBrief, 'brief'), pop(H_letterB, 'brief', 'brief'),
  pre(H_letter, 'maschinen', 'malen'),
  pop(SK[0], 'maschinen', 'bruecken', LEAD, 'nie'), quiet(pop(SK[1], 'maschinen', 'kanonen', LEAD, 'nie')), quiet(pop(SK[2], 'maschinen', 'wagen', LEAD, 'nie')), pop(SK[3], 'maschinen', 'meer', LEAD + 0.1, 'nie'),
  pop(H_cross, 'nie', 'gebaut'),
  pop(H_lastLine, 'malen', 'malen'),
  pre(H_duke3, 'stelle'), pre(H_leoStelle, 'stelle'), pop(H_tick, 'stelle', 'stelle'),
  pre(H_leoJ, 'jahre'), pre(H_mailand2, 'jahre'), pop(H_17, 'jahre', 'jahre'),
  pre(H_leoMaler, 'maler'), pre(H_easel, 'maler'), pop(H_portrait, 'maler', 'allem'),
  pre(H_leoA, 'abendmahl'), pop(H_supper, 'abendmahl', 'bilder'), pop(H_nameA, 'abendmahl', 'abendmahl'),
  ...(SC.frage ? [pre(H_leoF, 'frage'), pop(H_frage, 'frage', 'eingestellt')] : []),   // the question is optional
  [H_leoZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], quiet([H_flug, V('cta', 'erfunden', LEAD), 0, S1('cta') + 1]),
  [H_logo, V('cta', 'podcast', LEAD + 0.1), 0, S1('cta') + 1], [H_bio, V('cta', 'link', LEAD), 0, S1('cta') + 1],
];
for (const s of STAGED) s[0]._vis0 = Math.min(s[0]._vis0 ?? 1e9, s[2] || s[1] || 0);
const CUED = new Set();
for (const e of STAGED) { const [h, t] = e; if (t != null && !CUED.has(h)) { CUED.add(h); H.cue(t, () => {
  if (t < (h._vis0 ?? 0) - 0.3) { h.onStart = null; h.reset(1); }
  else if (e.quiet) { h.onStart = null; h.set(1, 0); }
  else H.fold(h, true);
}); } }
const VIS = new Map(); for (const [h, t, a, b] of STAGED) { const from = a || t || 0; (VIS.get(h) || VIS.set(h, []).get(h)).push([from, b]); }
const ease = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
const lin = (a, b, t) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
const hop = (t, a, d = 0.42, hgt = 0.45) => (t > a && t < a + d ? Math.sin((t - a) / d * Math.PI) * hgt : 0);
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // writing: the quill hand moves a little
  for (const h of [H_leoHook, H_leoBrief]) place(h, 0, 0, 0.04 * Math.abs(Math.sin(t * 6)));
  H_flame.group.scale.set(1, 0.92 + 0.08 * Math.abs(Math.sin(t * 11)), 1);
  // mailand: Leonardo walks a little towards the castle
  const kw = lin(S0('mailand'), S1('mailand'), t); place(H_leoTravel, 0.9 * kw, -0.2 * kw, 0.05 * Math.abs(Math.sin(t * 7)));
  place(H_palHook, 0, 0, H_palHook.lift);
  // herzog: the crown bobs once it is up
  place(H_crown, 0, 0, 0.08 * Math.sin(t * 2.2));
  // stelle: Leonardo hops on "Stelle"
  place(H_leoStelle, 0, 0, hop(t, V('stelle', 'stelle', 0.0), 0.45, 0.35));
  // maler + abendmahl: the brush hand moves
  place(H_leoMaler, 0, 0, 0.04 * Math.abs(Math.sin(t * 5)));
  place(H_leoA, 0, 0, 0.05 * Math.abs(Math.sin(t * 4)));
  // frage: the question mark bobs
  place(H_frage, 0, 0, 0.1 * Math.sin(t * 2.4));
  // cta: Leonardo hops once on "erfunden"
  place(H_leoZ, 0, 0, hop(t, V('cta', 'erfunden', 0.05), 0.45, 0.35));
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',      [S.x + 0.4, 2.8, S.z + 1.2], 0.0, 22, 21.0, 20.0, 'day'],
  ['leonardo',  [S.x - 0.6, 3.0, S.z + 2.4], 0.03, 22, 17.0, 16.0, 'day'],
  ['mailand',   [K.x + 0.0, 3.8, K.z + 1.0], 0.0, 20, 25.5, 24.5, 'day'],
  ['herzog',    [K.x + 0.35, 3.0, K.z + 1.8], -0.02, 22, 21.0, 20.0, 'day'],
  ['brief',     [S.x + 0.1, 2.7, S.z + 1.6], 0.02, 22, 19.5, 18.5, 'dusk'],
  ['maschinen', [L.x + 0.0, 3.4, L.z + 0.3], 0.0, 22, 17.0, 16.0, 'day'],
  ['nie',       [L.x + 0.0, 3.4, L.z + 0.5], 0.02, 22, 16.5, 15.5, 'day'],
  ['malen',     [L.x + 0.0, 3.4, L.z - 0.7], -0.02, 20, 18.0, 17.0, 'day'],
  ['stelle',    [K.x + 0.0, 3.0, K.z + 1.8], 0.0, 22, 18.0, 17.0, 'day'],
  ['jahre',     [K.x + 0.0, 3.6, K.z + 1.2], 0.02, 21, 20.5, 19.5, 'day'],
  ['maler',     [R.x + 0.0, 2.8, R.z + 2.1], -0.02, 22, 20.5, 19.5, 'day'],
  ['abendmahl', [R.x + 0.0, 3.4, R.z - 1.8], 0.0, 12, 21.4, 20.9, 'day'],
  ['frage',     [S.x + 0.4, 2.9, S.z + 2.5], 0.03, 22, 18.0, 17.0, 'day'],
  ['cta',       [E.x - 0.2, 3.6, E.z + 0.8], 0.0, 24, 23.5, 22.5, 'day'],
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
  const tgt = s.tgt;
  return { s, tgt, pos: polarCameraPos({ target: tgt, azim: az, pitchDeg: s.pitch, dist, time: t, drift: 0.04 }) };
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
window.__NAMED = { H_leoHook, H_palHook, H_skHook, H_leoName, H_nameL, H_leoTravel, H_jahr, H_mailand, H_duke1, H_nameD, H_duke2, H_map, H_crown,
  H_leoBrief, H_letterB, H_letter, SK, H_cross, H_lastLine, H_duke3, H_leoStelle, H_tick, H_leoJ, H_mailand2, H_17, H_leoMaler, H_easel, H_portrait,
  H_supper, H_leoA, H_nameA, H_leoF, H_frage, H_leoZ, H_flug, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
