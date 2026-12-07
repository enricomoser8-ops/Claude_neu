// Napoleon und die Kaninchen - Papercraft-Short 08.12. (key kaninchen), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-leonardo (06.12.). Alle Zeiten kommen aus data/timeline.json
// (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den
// Stichwoertern (Papiergeraeusch nur dort; leise = ohne Geraeusch).
//
// PAPER SPEC
// BRIEF   Juli 1807, nach dem Frieden mit Russland: Napoleon (Zweispitz quer, grauer Mantel, weisse Weste, Stiefel), sein
//         General Berthier (blauer Rock mit Gold, Zweispitz mit weissen Federn), eine gruene Wiese mit Holzkaefigen, hunderte
//         kleine zahme Kaninchen, die AUF Napoleon zurennen und an seinen Beinen hochspringen, Diener, die sie nicht
//         verscheuchen, die Kutsche (dunkelgruen, Gold, zwei Pferde), in die er flieht; der Bauernhof, wo Berthier zahme
//         Kaninchen kauft ("Futter?"), ein alter General, der die Geschichte aufschreibt (Buch "Erinnerungen").
//         Keine Flaggen (nur die blau-weiss-rote Kokarde am Hut).
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: Napoleon stolz auf der Wiese.
// STOCK   Karton, Kraft, Holz.
// PALETTE Wiese #a9b77a/#93a566, Papier #e0d6bb, Mantel-Grau #868c92, Hut #24201e, Berthier-Blau #2f4a7a, Gold #d4a940,
//         Kutsche #2f4f42, Zelt rot-creme #b8483a/#efe4c8, Kaninchen braun #a57a52, grau #9c958c, weiss #f2ede4, sand #c9a272.
// LIGHT   warmes Tageslicht von links (Fill 0,9); 'golden' (Kerzenschein) fuer "Erzaehlt hat das ein General".
// LENS    fov 26 (kurze Seite), Pitch 18-24, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Wiese mit Blumen, Lagerplatz (zertretenes Gras, Erde), Bauernhof (Erde, Stroh), Holzboden im Zimmer.
// MOTION  Welt + Hauptfiguren stehen beim Schnitt schon; nur 1-2 neue Dinge pro Satz poppen auf ihrem Stichwort auf (enno 05.12.).
//         Kaninchen hoppeln (nur Position, kein Aufpoppen), Kaefigtueren klappen nach vorn auf, die Kutsche faehrt davon.
// LIFE    Schmetterlinge, Wolkenschatten, Staub im Licht.
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { makeCard } from 'papercraft/lib/paperkit-3d.js';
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
  ground: '#e0d6bb', washA: '#d8cdae', washB: '#e8dfc8', ink: '#2e2118', skin: '#ecc8a2',
  grass: '#a9b77a', grassD: '#93a566', grassL: '#bcc78e', dirt: '#c9b088', dirtD: '#b39870', straw: '#dcc07a',
  wood: '#8f6a44', woodD: '#5e4430', woodL: '#b48a5c', parch: '#efe2c0', sepia: '#5a3a1e', cream: '#f6efe0',
  coat: '#868c92', coatD: '#6a7076', coatL: '#a0a6ab', vest: '#f1ebe0', breech: '#ece2cc', boot: '#26201c', hat: '#24201e', napHair: '#3a2a1e',
  blue: '#2f4a7a', blueD: '#223860', gold: '#d4a940', goldD: '#b08a2a', plume: '#f6f2ea', red: '#c0392b', redD: '#8e2a22',
  coach: '#2f4f42', coachD: '#203a30', horse: '#8a5a36', horseD: '#5e3c24', mane: '#3a2618',
  tent: '#b8483a', tentL: '#efe4c8', livery: '#3f6a4a', liveryD: '#2c4e36', wig: '#ece8e0', vestF: '#7a5a3a', shirt: '#efe6d2', trous: '#5a6a7a',
  sky: '#cfe0e8', pink: '#e8a8a0', carrot: '#e07a30', leaf: '#5f8a3a',
};
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30,
  bounds: { x0: -56, x1: 56, z0: -18, z1: 46 },
  view: { yaw: 0, pitch: 22, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff2dc', keyIntensity: 3.0, fill: '#efe4d2', fillIntensity: 0.9, leak: '#7a7a4a', sky: '#f4ecdc', ground: '#b8b890' },
  lens: { haze: '#e2dcc4', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(1807);

// areas: the meadow, Napoleon's camp, the farm, the old general's room, the end card
const M = { x: 0, z: 0 }, K = { x: 38, z: 0 }, F = { x: -38, z: 0 }, G = { x: 0, z: 32 }, E = { x: 38, z: 32 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  // the meadow: green with darker tufts and little flowers
  torn([[M.x - 17, M.z - 11], [M.x + 17, M.z - 11], [M.x + 17, M.z + 12], [M.x - 17, M.z + 12]], C.grass, 'rgba(255,250,225,0.45)');
  for (let i = 0; i < 1400; i++) { const x = M.x - 16.5 + r() * 33, z = M.z - 10.5 + r() * 22; g.fillStyle = P2.rgba(r() < 0.5 ? C.grassD : C.grassL, 0.55);
    g.beginPath(); g.ellipse(X(x), Z(z), (0.2 + r() * 0.25) * ppu, (0.1 + r() * 0.1) * ppu, r() * 3, 0, 7); g.fill(); }
  for (let i = 0; i < 260; i++) { const x = M.x - 16 + r() * 32, z = M.z - 10 + r() * 21; g.fillStyle = ['#f6efe0', '#f0d060', '#e8a0b0', '#b8a8e0'][Math.floor(r() * 4)];
    g.beginPath(); g.arc(X(x), Z(z), 0.09 * ppu, 0, 7); g.fill(); }
  // a dirt road on the right side of the meadow (the carriage stands on it)
  g.strokeStyle = P2.rgba(C.dirt, 0.95); g.lineWidth = 3.4 * ppu; g.lineCap = 'round'; g.beginPath(); g.moveTo(X(M.x + 3), Z(M.z + 12)); g.bezierCurveTo(X(M.x + 6), Z(M.z + 4), X(M.x + 9), Z(M.z + 1), X(M.x + 17), Z(M.z - 3)); g.stroke();
  g.strokeStyle = P2.rgba(C.dirtD, 0.6); g.lineWidth = 0.12 * ppu; for (const o of [-0.9, 0.9]) { g.beginPath(); g.moveTo(X(M.x + 3 + o), Z(M.z + 12)); g.bezierCurveTo(X(M.x + 6 + o), Z(M.z + 4 + o), X(M.x + 9 + o), Z(M.z + 1 + o), X(M.x + 17), Z(M.z - 3 + o)); g.stroke(); }
  // the camp: trampled grass, a sandy square in front of the tent
  torn([[K.x - 13, K.z - 8], [K.x + 13, K.z - 8], [K.x + 13, K.z + 9], [K.x - 13, K.z + 9]], C.grassL, 'rgba(255,250,225,0.45)');
  torn([[K.x - 6, K.z - 4], [K.x + 6, K.z - 4], [K.x + 6, K.z + 6], [K.x - 6, K.z + 6]], '#d6c49a', 'rgba(255,250,230,0.5)');
  for (let i = 0; i < 400; i++) { g.fillStyle = P2.rgba(r() < 0.5 ? C.dirtD : '#e2d4ae', 0.5); g.beginPath(); g.arc(X(K.x - 5.5 + r() * 11), Z(K.z - 3.5 + r() * 9), (0.06 + r() * 0.08) * ppu, 0, 7); g.fill(); }
  // the farm: a dirt yard with straw
  torn([[F.x - 13, F.z - 8], [F.x + 13, F.z - 8], [F.x + 13, F.z + 9], [F.x - 13, F.z + 9]], C.dirt, 'rgba(255,245,225,0.45)');
  g.strokeStyle = P2.rgba(C.straw, 0.8); g.lineWidth = 0.06 * ppu;
  for (let i = 0; i < 700; i++) { const x = F.x - 12 + r() * 24, z = F.z - 7 + r() * 15, a = r() * 3.14; g.beginPath(); g.moveTo(X(x), Z(z)); g.lineTo(X(x + Math.cos(a) * 0.4), Z(z + Math.sin(a) * 0.4)); g.stroke(); }
  // the old general's room: wooden floor boards
  torn([[G.x - 11, G.z - 7], [G.x + 11, G.z - 7], [G.x + 11, G.z + 8], [G.x - 11, G.z + 8]], C.woodL, 'rgba(255,240,215,0.45)');
  g.strokeStyle = P2.rgba(C.woodD, 0.4); g.lineWidth = 0.06 * ppu; for (let x = G.x - 10.8; x < G.x + 10.8; x += 0.9) { g.beginPath(); g.moveTo(X(x), Z(G.z - 6.8)); g.lineTo(X(x), Z(G.z + 7.8)); g.stroke(); }
  // the end field: a pale card with a gold border, a little meadow strip
  torn([[E.x - 10, E.z - 7], [E.x + 10, E.z - 7], [E.x + 10, E.z + 8], [E.x - 10, E.z + 8]], '#eee4cc', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.gold, 0.6); g.lineWidth = 0.15 * ppu; g.strokeRect(X(E.x - 9.3), Z(E.z - 6.3), 18.6 * ppu, 13.6 * ppu);
  for (let i = 0; i < 120; i++) { g.fillStyle = P2.rgba(r() < 0.5 ? C.grassD : C.grass, 0.6); g.beginPath(); g.ellipse(X(E.x - 8.5 + r() * 17), Z(E.z + 1.5 + r() * 2.2), 0.25 * ppu, 0.12 * ppu, r() * 3, 0, 7); g.fill(); }
});

// ---------------------------------------------------------------- prints
const plain = (c) => (P) => { P.gradient(P2.shade(c, 0.08), P2.shade(c, -0.1), 0.5); P.felt(0.5); P.innerShade(P2.shade(c, -0.5), { alpha: 0.25, blurPx: 6 }); };
const lettered = (txt, { col = C.ink, size = 0.5, y = 0.5, x = 0.5, font = 'Georgia, serif', weight = 'bold', maxW = 0.86 } = {}) => (P) => P.draw((g) => {
  const { box } = P; g.save(); g.translate(box.x0 + box.w * x, box.y0 + box.h * y); g.scale(1, -1);
  g.font = `${weight} ${size}px ${font}`; { const mw = g.measureText(txt).width, lim = box.w * maxW; if (mw > lim) g.font = `${weight} ${size * lim / mw}px ${font}`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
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
    const tg = makeCard(tagPts, { paint: (P) => { plain('#f6ead0')(P); lettered(tag, { size: 0.48, y: 0.66, col: '#3a2412', maxW: (tagW - 0.3) / (tagW + 0.2) })(P); }, paper: H.paper, thickness: 0.04, edgeWidth: 0.03, pxPerUnit: 120, seed: 980 + FIG.length, back: 'kraft', folds: [] });
    tg.position.set(0, h - 0.05, 0.06); body.add(tg);
  }
  g.userData.body = body; FIG.push(g); return g;
}
const eyes = (gg, ink, y, dx = 0.12) => { gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -dx, y, 0.045, 0.055); D.ell(gg, dx, y, 0.045, 0.055); };
const smile = (gg, ink, y, w = 0.16) => { gg.fillStyle = ink('#9a4a32', 'print'); D.poly(gg, [[-w / 2, y + 0.03], [w / 2, y + 0.03], [w * 0.3, y - 0.03], [-w * 0.3, y - 0.03]]); };
const flat = (gg, ink, y, w = 0.14) => { gg.fillStyle = ink('#8a4a36', 'print'); D.rect(gg, -w / 2, y, w, 0.035, 0.015); };
const ohh = (gg, ink, y) => { gg.fillStyle = ink('#6a2a1e', 'print'); D.ell(gg, 0, y, 0.07, 0.085); };
const brows = (gg, ink, y, dx = 0.12, up = 0) => { gg.fillStyle = ink('#2a1a10', 'print'); for (const s of [-1, 1]) { gg.save(); gg.translate(s * dx, y); gg.rotate(s * (up ? -0.35 : 0.12)); D.rect(gg, -0.07, -0.015, 0.14, 0.035, 0.01); gg.restore(); } };

// ---------------------------------------------------------------- people
// Napoleon: bicorne worn sideways (black, blue-white-red cockade), grey greatcoat open over the white waistcoat, white
// breeches, black riding boots, a dark forelock. pose: 'stand' (right hand in the waistcoat), 'gun' (hunting gun),
// 'flee' (arms up, mouth open)
function napBody(gg, ink, pose = 'stand') {
  const up = pose === 'flee';
  // boots + breeches
  gg.fillStyle = ink(C.breech); D.rect(gg, -0.3, 0.6, 0.26, 0.7, 0.08); D.rect(gg, 0.04, 0.6, 0.26, 0.7, 0.08);
  gg.fillStyle = ink(C.boot);
  if (up) { D.rect(gg, -0.36, 0.05, 0.28, 0.78, 0.08); D.rect(gg, 0.1, 0.18, 0.28, 0.72, 0.08); D.rect(gg, -0.46, 0, 0.36, 0.16, 0.07); D.rect(gg, 0.1, 0.12, 0.42, 0.16, 0.07); }
  else { D.rect(gg, -0.32, 0.05, 0.28, 0.8, 0.08); D.rect(gg, 0.04, 0.05, 0.28, 0.8, 0.08); D.rect(gg, -0.42, 0, 0.38, 0.16, 0.07); D.rect(gg, 0.04, 0, 0.38, 0.16, 0.07); }
  gg.fillStyle = ink('#3a3430', 'print'); D.rect(gg, -0.32, 0.74, 0.28, 0.08); D.rect(gg, 0.04, 0.74, 0.28, 0.08);
  // the grey greatcoat, open in front
  gg.fillStyle = ink(C.coat); D.poly(gg, [[-0.7, 0.95], [-0.08, 0.95], [-0.14, 2.6], [-0.52, 2.8]]); D.poly(gg, [[0.08, 0.95], [0.7, 0.95], [0.52, 2.8], [0.14, 2.6]]);
  gg.fillStyle = ink(C.vest); D.poly(gg, [[-0.2, 1.3], [0.2, 1.3], [0.26, 2.66], [-0.26, 2.66]]);
  gg.fillStyle = ink(C.breech); D.poly(gg, [[-0.24, 0.95], [0.24, 0.95], [0.2, 1.32], [-0.2, 1.32]]);
  gg.fillStyle = ink(C.coatD, 'print'); D.poly(gg, [[-0.14, 2.6], [-0.08, 1.4], [-0.2, 1.4], [-0.3, 2.5]]); D.poly(gg, [[0.14, 2.6], [0.08, 1.4], [0.2, 1.4], [0.3, 2.5]]);
  gg.fillStyle = ink(C.goldD, 'print'); for (let k = 0; k < 4; k++) D.ell(gg, 0, 1.5 + k * 0.28, 0.035, 0.035);
  gg.fillStyle = ink(C.coatD); D.poly(gg, [[-0.52, 2.8], [0.52, 2.8], [0.36, 2.66], [-0.36, 2.66]]);   // collar
  // arms
  gg.fillStyle = ink(C.coat);
  if (pose === 'stand') { D.poly(gg, [[-0.52, 2.72], [-0.74, 2.6], [-0.78, 1.55], [-0.56, 1.52], [-0.5, 2.3]]); D.poly(gg, [[0.5, 2.74], [0.72, 2.58], [0.48, 1.98], [0.06, 2.0], [0.08, 2.2], [0.36, 2.24]]); }
  else if (pose === 'gun') { D.poly(gg, [[-0.52, 2.72], [-0.74, 2.6], [-0.6, 1.8], [-0.3, 1.72], [-0.3, 1.95], [-0.48, 2.05]]); D.poly(gg, [[0.5, 2.74], [0.72, 2.58], [0.62, 2.1], [0.36, 2.2]]); }
  else { D.poly(gg, [[-0.48, 2.72], [-0.7, 2.56], [-1.12, 3.3], [-0.92, 3.42]]); D.poly(gg, [[0.48, 2.72], [0.7, 2.56], [1.12, 3.3], [0.92, 3.42]]); }
  gg.fillStyle = ink(C.skin);
  if (pose === 'stand') D.ell(gg, -0.67, 1.5, 0.11, 0.11);
  else if (pose === 'gun') { D.ell(gg, -0.3, 1.82, 0.1, 0.1); D.ell(gg, 0.5, 2.1, 0.1, 0.1); }
  else { D.ell(gg, -1.04, 3.42, 0.12, 0.12); D.ell(gg, 1.04, 3.42, 0.12, 0.12); }
  if (pose === 'gun') { gg.fillStyle = ink(C.woodD); D.poly(gg, [[-0.78, 1.36], [-0.56, 1.3], [-0.3, 1.66], [-0.46, 1.78]]); gg.fillStyle = ink('#3a3a3e');
    D.poly(gg, [[-0.42, 1.68], [-0.32, 1.62], [0.66, 2.96], [0.58, 3.02]]); gg.fillStyle = ink(C.skin); D.ell(gg, -0.3, 1.82, 0.1, 0.1); D.ell(gg, 0.5, 2.1, 0.1, 0.1); }
  // head
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.7, 0.2, 0.16); D.ell(gg, 0, 3.1, 0.3, 0.35);
  gg.fillStyle = ink(C.napHair); D.rect(gg, -0.32, 2.9, 0.1, 0.36, 0.04); D.rect(gg, 0.22, 2.9, 0.1, 0.36, 0.04);
  gg.fillStyle = ink(C.napHair, 'print'); D.poly(gg, [[-0.08, 3.38], [0.12, 3.38], [0.02, 3.2]]);   // the forelock
  eyes(gg, ink, 3.12, 0.11);
  if (up) { brows(gg, ink, 3.25, 0.11, 1); ohh(gg, ink, 2.9); } else { brows(gg, ink, 3.24, 0.11, 0); flat(gg, ink, 2.9, 0.15); }
  // the bicorne, worn sideways
  gg.fillStyle = ink(C.hat); D.poly(gg, [[-0.95, 3.28], [-0.4, 3.36], [0.4, 3.36], [0.95, 3.28], [0.72, 3.5], [0.38, 3.74], [0, 3.82], [-0.38, 3.74], [-0.72, 3.5]]);
  gg.fillStyle = ink('#3a3432', 'print'); D.rect(gg, -0.82, 3.34, 1.64, 0.05);
  gg.fillStyle = ink('#2f4f9a'); D.ell(gg, 0.5, 3.54, 0.12, 0.12); gg.fillStyle = ink('#f6f2ea', 'print'); D.ell(gg, 0.5, 3.54, 0.08, 0.08); gg.fillStyle = ink(C.red, 'print'); D.ell(gg, 0.5, 3.54, 0.045, 0.045);
}
// General Berthier: dark blue coat with gold collar, cuffs and epaulettes, a red sash, white breeches, boots, a bicorne
// with a white feather trim, curly brown hair. pose: 'list' (holds a list), 'point', 'purse' (holds out a money bag)
function berBody(gg, ink, pose = 'list') {
  gg.fillStyle = ink(C.breech); D.rect(gg, -0.3, 0.6, 0.26, 0.7, 0.08); D.rect(gg, 0.04, 0.6, 0.26, 0.7, 0.08);
  gg.fillStyle = ink(C.boot); D.rect(gg, -0.32, 0.05, 0.28, 0.78, 0.08); D.rect(gg, 0.04, 0.05, 0.28, 0.78, 0.08); D.rect(gg, -0.42, 0, 0.38, 0.16, 0.07); D.rect(gg, 0.04, 0, 0.38, 0.16, 0.07);
  gg.fillStyle = ink(C.blue); D.poly(gg, [[-0.6, 1.1], [0.6, 1.1], [0.52, 2.8], [-0.52, 2.8]]);
  gg.fillStyle = ink(C.blueD, 'print'); D.poly(gg, [[-0.6, 1.1], [-0.2, 1.1], [-0.3, 1.5], [-0.6, 1.5]]); D.poly(gg, [[0.6, 1.1], [0.2, 1.1], [0.3, 1.5], [0.6, 1.5]]);
  gg.fillStyle = ink(C.red); D.rect(gg, -0.58, 1.6, 1.16, 0.2, 0.04);
  gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -0.05, 1.8, 0.1, 0.95); for (let k = 0; k < 4; k++) { D.rect(gg, -0.3, 1.95 + k * 0.2, 0.18, 0.05); D.rect(gg, 0.12, 1.95 + k * 0.2, 0.18, 0.05); }
  gg.fillStyle = ink(C.gold); D.ell(gg, -0.58, 2.72, 0.22, 0.1); D.ell(gg, 0.58, 2.72, 0.22, 0.1); D.rect(gg, -0.36, 2.72, 0.72, 0.14, 0.05);
  gg.fillStyle = ink(C.blue);
  if (pose === 'point') { D.poly(gg, [[-0.5, 2.7], [-0.72, 2.56], [-0.78, 1.55], [-0.56, 1.52]]); D.poly(gg, [[0.5, 2.72], [0.68, 2.58], [1.4, 2.5], [1.38, 2.3]]); }
  else if (pose === 'purse') { D.poly(gg, [[-0.5, 2.7], [-0.72, 2.56], [-0.78, 1.55], [-0.56, 1.52]]); D.poly(gg, [[0.5, 2.72], [0.68, 2.58], [1.1, 1.95], [0.92, 1.86]]); }
  else { D.poly(gg, [[-0.5, 2.7], [-0.72, 2.56], [-0.42, 1.86], [-0.24, 1.96]]); D.poly(gg, [[0.5, 2.7], [0.72, 2.56], [0.42, 1.86], [0.24, 1.96]]); }
  gg.fillStyle = ink(C.gold, 'print');
  if (pose === 'point') { D.rect(gg, -0.78, 1.6, 0.22, 0.1); } else if (pose === 'purse') D.rect(gg, -0.78, 1.6, 0.22, 0.1);
  gg.fillStyle = ink(C.skin);
  if (pose === 'point') { D.ell(gg, -0.67, 1.5, 0.11, 0.11); D.ell(gg, 1.46, 2.42, 0.11, 0.1); D.rect(gg, 1.48, 2.42, 0.24, 0.06, 0.03); }
  else if (pose === 'purse') { D.ell(gg, -0.67, 1.5, 0.11, 0.11); D.ell(gg, 1.04, 1.88, 0.11, 0.11); gg.fillStyle = ink('#a07a4a'); D.ell(gg, 1.08, 1.6, 0.24, 0.26); D.rect(gg, 0.98, 1.78, 0.2, 0.14, 0.04); gg.fillStyle = ink(C.gold, 'print'); D.ell(gg, 1.08, 1.56, 0.08, 0.08); }
  else { gg.fillStyle = ink(C.parch); D.rect(gg, -0.36, 1.6, 0.72, 0.9, 0.04); gg.fillStyle = ink(C.sepia, 'print'); for (let i = 0; i < 5; i++) D.rect(gg, -0.26, 2.32 - i * 0.15, 0.52 - (i % 2) * 0.14, 0.035);
    gg.fillStyle = ink(C.skin); D.ell(gg, -0.36, 1.92, 0.1, 0.1); D.ell(gg, 0.36, 1.92, 0.1, 0.1); }
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.76, 0.2, 0.14); D.ell(gg, 0, 3.12, 0.3, 0.35);
  gg.fillStyle = ink('#6a4a2e'); for (const [x, y] of [[-0.3, 3.0], [-0.32, 3.2], [0.3, 3.0], [0.32, 3.2]]) D.ell(gg, x, y, 0.1, 0.12);
  eyes(gg, ink, 3.14, 0.11); smile(gg, ink, 2.92, 0.14);
  // the bicorne with the white feather trim
  gg.fillStyle = ink(C.hat); D.poly(gg, [[-1.0, 3.3], [-0.4, 3.38], [0.4, 3.38], [1.0, 3.3], [0.75, 3.56], [0.4, 3.78], [0, 3.86], [-0.4, 3.78], [-0.75, 3.56]]);
  gg.fillStyle = ink(C.plume); for (let k = 0; k <= 8; k++) { const u = k / 8, x = -0.85 + 1.7 * u, y = 3.42 + Math.sin(u * Math.PI) * 0.44; D.ell(gg, x, y, 0.14, 0.09); }
  gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -0.9, 3.33, 1.8, 0.06);
}
// a farmer: wide straw hat, white shirt, brown vest, grey-blue trousers, a beard; holds a white rabbit in his arms
function farmerBody(gg, ink) {
  gg.fillStyle = ink(C.trous); D.rect(gg, -0.32, 0.12, 0.28, 1.1, 0.08); D.rect(gg, 0.04, 0.12, 0.28, 1.1, 0.08);
  gg.fillStyle = ink('#4a3020'); D.rect(gg, -0.4, 0, 0.36, 0.18, 0.07); D.rect(gg, 0.04, 0, 0.36, 0.18, 0.07);
  gg.fillStyle = ink(C.shirt); D.poly(gg, [[-0.62, 1.1], [0.62, 1.1], [0.52, 2.76], [-0.52, 2.76]]);
  gg.fillStyle = ink(C.vestF); D.poly(gg, [[-0.6, 1.1], [-0.08, 1.1], [-0.14, 2.7], [-0.5, 2.7]]); D.poly(gg, [[0.08, 1.1], [0.6, 1.1], [0.5, 2.7], [0.14, 2.7]]);
  gg.fillStyle = ink(C.shirt); D.poly(gg, [[-0.5, 2.7], [-0.72, 2.55], [-0.5, 1.85], [-0.28, 1.95]]); D.poly(gg, [[0.5, 2.7], [0.72, 2.55], [0.5, 1.85], [0.28, 1.95]]);
  // the white rabbit in his arms
  gg.fillStyle = ink('#f2ede4'); D.ell(gg, 0, 1.98, 0.42, 0.3); D.ell(gg, 0.28, 2.22, 0.2, 0.18); D.ell(gg, 0.2, 2.54, 0.06, 0.24, 0.25); D.ell(gg, 0.34, 2.52, 0.06, 0.24, -0.1);
  gg.fillStyle = ink(C.pink, 'print'); D.ell(gg, 0.2, 2.56, 0.03, 0.15, 0.25); D.ell(gg, 0.34, 2.54, 0.03, 0.15, -0.1); D.ell(gg, 0.45, 2.2, 0.035, 0.03);
  gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, 0.32, 2.26, 0.035, 0.04);
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.36, 1.9, 0.11, 0.11); D.ell(gg, 0.36, 1.86, 0.11, 0.11);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.72, 0.2, 0.16); D.ell(gg, 0, 3.1, 0.3, 0.35);
  gg.fillStyle = ink('#8a6a44'); D.poly(gg, [[-0.3, 3.0], [0.3, 3.0], [0.24, 2.7], [0, 2.56], [-0.24, 2.7]]);
  gg.fillStyle = ink(C.skin, 'print'); D.rect(gg, -0.08, 2.86, 0.16, 0.05);
  eyes(gg, ink, 3.14, 0.11);
  gg.fillStyle = ink(C.straw); D.ell(gg, 0, 3.36, 0.72, 0.12); D.rect(gg, -0.34, 3.36, 0.68, 0.34, 0.12);
  gg.fillStyle = ink('#a0522d', 'print'); D.rect(gg, -0.34, 3.4, 0.68, 0.08);
}
// a servant in green livery with gold buttons, white stockings, powdered hair; waves a hat (side = which arm)
function servantBody(gg, ink, side = 1) {
  gg.fillStyle = ink('#f2ede4'); D.rect(gg, -0.28, 0.12, 0.24, 1.0, 0.08); D.rect(gg, 0.04, 0.12, 0.24, 1.0, 0.08);
  gg.fillStyle = ink('#1e1a18'); D.rect(gg, -0.36, 0, 0.32, 0.16, 0.07); D.rect(gg, 0.04, 0, 0.32, 0.16, 0.07);
  gg.fillStyle = ink(C.livery); D.poly(gg, [[-0.62, 0.9], [0.62, 0.9], [0.5, 2.76], [-0.5, 2.76]]);
  gg.fillStyle = ink('#e8dcc0'); D.poly(gg, [[-0.14, 1.5], [0.14, 1.5], [0.18, 2.66], [-0.18, 2.66]]);
  gg.fillStyle = ink(C.gold, 'print'); for (let k = 0; k < 5; k++) { D.ell(gg, -0.24, 1.1 + k * 0.32, 0.04, 0.04); D.ell(gg, 0.24, 1.1 + k * 0.32, 0.04, 0.04); } D.rect(gg, -0.6, 0.92, 1.2, 0.06);
  gg.fillStyle = ink(C.livery);
  D.poly(gg, [[-side * 0.5, 2.7], [-side * 0.72, 2.56], [-side * 0.78, 1.55], [-side * 0.56, 1.52]]);
  D.poly(gg, [[side * 0.48, 2.72], [side * 0.7, 2.56], [side * 0.92, 3.26], [side * 0.72, 3.34]]);
  gg.fillStyle = ink(C.skin); D.ell(gg, -side * 0.67, 1.5, 0.1, 0.1); D.ell(gg, side * 0.84, 3.36, 0.11, 0.11);
  gg.fillStyle = ink('#1e1a18'); gg.save(); gg.translate(side * 0.9, 3.54); gg.rotate(-side * 0.4); D.ell(gg, 0, 0, 0.36, 0.1); D.rect(gg, -0.2, 0, 0.4, 0.24, 0.08); gg.restore();
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.72, 0.2, 0.16); D.ell(gg, 0, 3.1, 0.29, 0.34);
  gg.fillStyle = ink(C.wig); D.ell(gg, 0, 3.34, 0.31, 0.13); D.ell(gg, -0.28, 3.06, 0.08, 0.12); D.ell(gg, 0.28, 3.06, 0.08, 0.12);
  eyes(gg, ink, 3.12, 0.11); brows(gg, ink, 3.24, 0.11, 1); ohh(gg, ink, 2.9);
}
// the old general who tells the story: grey hair and side whiskers, blue coat with gold epaulettes, a quill
function oldBody(gg, ink) {
  gg.fillStyle = ink('#f2ede4'); D.rect(gg, -0.28, 0.12, 0.24, 1.0, 0.08); D.rect(gg, 0.04, 0.12, 0.24, 1.0, 0.08);
  gg.fillStyle = ink(C.boot); D.rect(gg, -0.36, 0, 0.32, 0.5, 0.07); D.rect(gg, 0.04, 0, 0.32, 0.5, 0.07);
  gg.fillStyle = ink(C.blue); D.poly(gg, [[-0.64, 0.9], [0.64, 0.9], [0.52, 2.76], [-0.52, 2.76]]);
  gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -0.05, 1.0, 0.1, 1.7); D.rect(gg, -0.62, 0.92, 1.24, 0.06);
  gg.fillStyle = ink(C.gold); D.ell(gg, -0.56, 2.7, 0.2, 0.09); D.ell(gg, 0.56, 2.7, 0.2, 0.09);
  gg.fillStyle = ink(C.blue); D.poly(gg, [[-0.5, 2.7], [-0.72, 2.56], [-0.78, 1.55], [-0.56, 1.52]]); D.poly(gg, [[0.42, 2.68], [0.64, 2.6], [0.9, 1.9], [0.68, 1.84]]);
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.67, 1.5, 0.1, 0.1); D.ell(gg, 0.82, 1.84, 0.11, 0.11);
  gg.fillStyle = ink('#f6f2ea'); D.poly(gg, [[0.84, 1.8], [0.9, 1.84], [1.2, 2.62], [1.05, 2.66]]);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.72, 0.2, 0.16); D.ell(gg, 0, 3.1, 0.3, 0.35);
  gg.fillStyle = ink('#c8c4bc'); D.ell(gg, 0, 3.36, 0.3, 0.12); D.rect(gg, -0.34, 2.84, 0.12, 0.46, 0.05); D.rect(gg, 0.22, 2.84, 0.12, 0.46, 0.05);
  gg.fillStyle = ink('#a8a49c', 'print'); D.rect(gg, -0.16, 3.0, 0.32, 0.04);
  eyes(gg, ink, 3.12, 0.11); smile(gg, ink, 2.88, 0.13);
}
const nap = (pose = 'stand', tag = null) => figure('Napoleon ' + pose, (gg, ink) => napBody(gg, ink, pose), { w: pose === 'flee' ? 2.6 : 2.1, h: 3.9, side: C.coat, tag, tagW: 3.4 });
const ber = (pose = 'list', m = 1) => figure('Berthier ' + pose + m, (gg, ink) => { gg.save(); gg.scale(m, 1); berBody(gg, ink, pose); gg.restore(); }, { w: pose === 'point' ? 3.6 : pose === 'purse' ? 2.8 : 2.2, h: 3.95, side: C.blue });
const farmer = () => figure('Bauer', farmerBody, { w: 1.9, h: 3.75, side: C.vestF });
const servant = (side) => figure('Diener ' + side, (gg, ink) => servantBody(gg, ink, side), { w: 2.7, h: 4.0, side: C.livery });
const oldGen = () => figure('alter General', oldBody, { w: 2.6, h: 3.6, side: C.blue });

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
const disc = (ch, r, lift, col, x, z, yaw = 0, o = {}) => piece(discPts(r, lift, 'disc ' + ch), discPaint(ch, r, lift, col), x, z, yaw, { res: 1.3, ...o });
const sign = (lines, o, x, z, yaw = 0, po = {}) => { const [p, pa] = signCard(lines, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };

// ---------------------------------------------------------------- rabbits: small profile cards, printed once per look and stamped
// pose 'sit' (ears up), 'run' (stretched leap, ears back), 'jump' (up on the hind legs, front paws up); dir +1 = looks right
const FUR = [['#a57a52', '#86603e', '#f0e4d0'], ['#9c958c', '#7e786f', '#ece6dc'], ['#f2ede4', '#d8d0c4', '#ffffff'], ['#c9a272', '#a8844e', '#f4e8d0'], ['#6e5a48', '#56463a', '#e8dccb']];
function bunnyDraw(gg, ink, pose, fur) {
  const [c, d, tail] = fur;
  if (pose === 'sit') {
    gg.fillStyle = ink(c); D.ell(gg, -0.38, 1.12, 0.09, 0.32, 0.32); D.ell(gg, -0.18, 1.16, 0.09, 0.34, 0.12);   // ears
    D.ell(gg, -0.02, 0.42, 0.5, 0.38); D.ell(gg, 0.2, 0.3, 0.3, 0.28); D.ell(gg, -0.3, 0.78, 0.27, 0.23);   // body, haunch, head
    gg.fillStyle = ink(C.pink, 'print'); D.ell(gg, -0.38, 1.14, 0.04, 0.22, 0.32); D.ell(gg, -0.18, 1.18, 0.04, 0.24, 0.12);
    gg.fillStyle = ink(d, 'print'); D.ell(gg, 0.22, 0.3, 0.2, 0.18); D.ell(gg, -0.36, 0.06, 0.16, 0.07); D.ell(gg, 0.2, 0.05, 0.26, 0.07);
    gg.fillStyle = ink(tail); D.ell(gg, 0.5, 0.36, 0.14, 0.13);
    gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -0.38, 0.84, 0.05, 0.06); gg.fillStyle = ink('#d07a78', 'print'); D.ell(gg, -0.55, 0.74, 0.04, 0.035);
    gg.fillStyle = ink('#ffffff', 'print'); D.ell(gg, -0.37, 0.86, 0.017, 0.02);
  } else if (pose === 'run') {
    gg.fillStyle = ink(c); D.ell(gg, -0.5, 1.22, 0.1, 0.34, 0.2); D.ell(gg, -0.34, 1.18, 0.1, 0.34, 0.42);
    D.ell(gg, 0, 0.52, 0.56, 0.3, -0.08); D.ell(gg, -0.58, 0.8, 0.25, 0.21); D.ell(gg, 0.36, 0.5, 0.28, 0.27);
    gg.fillStyle = ink(d); D.ell(gg, 0.58, 0.2, 0.28, 0.09, 0.3); D.ell(gg, -0.46, 0.28, 0.08, 0.22, -0.5);
    gg.fillStyle = ink(C.pink, 'print'); D.ell(gg, -0.5, 1.24, 0.04, 0.24, 0.2); D.ell(gg, -0.34, 1.2, 0.04, 0.24, 0.42);
    gg.fillStyle = ink(tail); D.ell(gg, 0.6, 0.56, 0.13, 0.12);
    gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -0.62, 0.86, 0.05, 0.06); gg.fillStyle = ink('#ffffff', 'print'); D.ell(gg, -0.61, 0.88, 0.017, 0.02); gg.fillStyle = ink('#d07a78', 'print'); D.ell(gg, -0.81, 0.76, 0.04, 0.035);
  } else {
    gg.fillStyle = ink(c); D.ell(gg, -0.36, 1.66, 0.09, 0.32, 0.35); D.ell(gg, -0.16, 1.7, 0.09, 0.33, 0.1);
    D.ell(gg, 0.12, 0.42, 0.34, 0.32); D.ell(gg, -0.02, 0.78, 0.28, 0.3); D.ell(gg, -0.14, 1.06, 0.22, 0.22); D.ell(gg, -0.24, 1.3, 0.25, 0.22); D.ell(gg, 0.2, 0.26, 0.28, 0.2);
    gg.fillStyle = ink(d); D.ell(gg, -0.3, 0.86, 0.22, 0.07, 0.7); D.ell(gg, 0.1, 0.12, 0.3, 0.08);
    gg.fillStyle = ink(C.pink, 'print'); D.ell(gg, -0.36, 1.68, 0.04, 0.22, 0.35); D.ell(gg, -0.16, 1.72, 0.04, 0.22, 0.1);
    gg.fillStyle = ink(tail); D.ell(gg, 0.42, 0.36, 0.13, 0.12);
    gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -0.32, 1.36, 0.05, 0.06); gg.fillStyle = ink('#d07a78', 'print'); D.ell(gg, -0.49, 1.24, 0.04, 0.035);
  }
}
const BUN = new Map();
function bunnyPrint(pose, f, dir) {
  const key = pose + f + dir; if (BUN.has(key)) return BUN.get(key);
  const [w, h] = pose === 'run' ? [2.0, 1.65] : pose === 'jump' ? [1.4, 2.1] : [1.4, 1.6];
  const pc = P2.drawnPiece((gg, ink) => { gg.save(); gg.scale(-dir, 1); bunnyDraw(gg, ink, pose, FUR[f]); gg.restore(); }, { w, h, name: 'kaninchen ' + key });
  const v = { pts: pc[0], mat: H.printed(pc[0], pc[1], { res: 2.2 }) }; BUN.set(key, v); return v;
}
const RAB = [];
function bunny(x, z, { pose = 'sit', f = 0, dir = 1, scale = 0.85, anim = null } = {}) {
  const b = bunnyPrint(pose, f, dir);
  const hd = H.popup(b.pts, null, { x, z, yaw: (rnd() - 0.5) * 0.12, scale, materials: b.mat, res: 2.2 });
  hd.base = [x, z]; hd.anim = anim; ALL.push(hd); RAB.push(hd); return hd;
}
// a group of rabbits from a seeded list: [x, z, pose, dir]
const herd = (list, o = {}) => list.map(([x, z, pose, dir, s], i) => bunny(x, z, { pose, dir, f: (i * 3 + (o.f0 || 0)) % FUR.length, scale: s || o.scale || 0.85, anim: o.anim ? o.anim(i, x, z) : null }));

// ---------------------------------------------------------------- props
const sheetPts = (w, h, post, name) => P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, post + 0.2); D.rect(g, -w / 2, post, w, h, 0.04); }, { w: w + 0.2, h: post + h + 0.1, name });
// a thought bubble on a stick: cloud + two little puffs; content drawn by fn(g, cx, cy)
function bubble(name, fn, { r = 1.2, lift = 3.4, label = null } = {}) {
  const cy = lift + r * 0.95, blobs = [[0, cy, r * 1.0, r * 0.8], [-r * 0.75, cy - r * 0.1, r * 0.55, r * 0.5], [r * 0.75, cy - r * 0.1, r * 0.55, r * 0.5], [-r * 0.4, cy + r * 0.45, r * 0.5, r * 0.42], [r * 0.4, cy + r * 0.45, r * 0.5, r * 0.42]];
  const pts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, lift + r * 0.7); for (const [x, y, a, b] of blobs) D.ell(g, x, y, a, b); D.ell(g, -0.12, lift - 0.25, 0.22, 0.18); }, { w: r * 2.8 + 0.2, h: lift + r * 2.2, name });
  return [pts, (P) => { plain('#7a5a36')(P);
    P.layer((g) => { for (const [x, y, a, b] of blobs) { g.beginPath(); g.ellipse(x, y, a, b, 0, 0, 7); g.fill(); } g.beginPath(); g.ellipse(-0.12, lift - 0.25, 0.22, 0.18, 0, 0, 7); g.fill(); }, C.cream, { lip: 1, shadow: 1 });
    fn(P, 0, cy);
    if (label) lettered(label, { size: r * 0.46, y: (cy + r * 0.32) / (cy + r * 0.87), col: '#3a2412', maxW: (r * 2.0) / (r * 2.6) })(P);   // box top = the top puffs
    P.innerShade('#5a4020', { alpha: 0.2, blurPx: 6 }); }];
}
// a rabbit printed small (inside a bubble, on the hutch)
const miniBunny = (g, x, y, s, fur = FUR[0], dir = 1) => { g.save(); g.translate(x, y); g.scale(s * -dir, s);
  g.fillStyle = fur[0]; for (const [a, b, rx, ry, rot] of [[-0.38, 1.12, 0.09, 0.32, 0.32], [-0.18, 1.16, 0.09, 0.34, 0.12], [-0.02, 0.42, 0.5, 0.38, 0], [0.2, 0.3, 0.3, 0.28, 0], [-0.3, 0.78, 0.27, 0.23, 0]]) { g.beginPath(); g.ellipse(a, b, rx, ry, rot, 0, 7); g.fill(); }
  g.fillStyle = fur[2]; g.beginPath(); g.arc(0.5, 0.36, 0.13, 0, 7); g.fill(); g.fillStyle = '#1d140c'; g.beginPath(); g.arc(-0.38, 0.84, 0.05, 0, 7); g.fill();
  g.fillStyle = C.pink; g.beginPath(); g.ellipse(-0.38, 1.14, 0.04, 0.2, 0.32, 0, 7); g.fill(); g.beginPath(); g.ellipse(-0.18, 1.18, 0.04, 0.22, 0.12, 0, 7); g.fill(); g.restore(); };
const drawCarrot = (g, x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = C.carrot; g.beginPath(); g.moveTo(-0.16, 0.5); g.quadraticCurveTo(0, 0.6, 0.16, 0.5); g.lineTo(0.02, -0.6); g.lineTo(-0.02, -0.6); g.closePath(); g.fill();
  g.fillStyle = '#b85a20'; for (let k = 0; k < 4; k++) g.fillRect(-0.12 + k * 0.02, 0.3 - k * 0.22, 0.12, 0.035);
  g.fillStyle = C.leaf; for (const a of [-0.5, 0, 0.5]) { g.save(); g.translate(0, 0.55); g.rotate(a); g.beginPath(); g.ellipse(0, 0.25, 0.07, 0.26, 0, 0, 7); g.fill(); g.restore(); } g.restore(); };

// a wooden cage: a front with bars (cut through: the rabbits inside show), a solid back panel, a door that folds forward
const CW = 2.3, CH = 1.75;
const cageHoles = []; for (let k = 0; k < 7; k++) { const x0 = -CW / 2 + 0.2 + k * 0.32; if (x0 > CW / 2 - 0.95) break; cageHoles.push([[x0, 0.3], [x0 + 0.2, 0.3], [x0 + 0.2, CH - 0.22], [x0, CH - 0.22]]); }
const cageFrontPts = P2.fromDrawing((g) => { D.rect(g, -CW / 2, 0, CW, CH, 0.04); D.poly(g, [[-CW / 2 - 0.2, CH - 0.06], [CW / 2 + 0.2, CH - 0.06], [CW / 2 - 0.1, CH + 0.5], [-CW / 2 + 0.1, CH + 0.5]]); }, { w: CW + 0.5, h: CH + 0.6, name: 'kaefig' });
const cageFrontPaint = (P) => { plain(C.woodL)(P);
  P.layer((g) => { g.fillRect(-CW / 2, 0, CW, 0.3); g.fillRect(-CW / 2, CH - 0.24, CW, 0.24); g.fillRect(-CW / 2, 0, 0.18, CH); g.fillRect(CW / 2 - 0.18, 0, 0.18, CH); g.fillRect(CW / 2 - 1.0, 0, 0.16, CH); }, C.wood, { lip: 0.8, shadow: 0.8 });
  P.layer((g) => { D.poly(g, [[-CW / 2 - 0.2, CH - 0.06], [CW / 2 + 0.2, CH - 0.06], [CW / 2 - 0.1, CH + 0.5], [-CW / 2 + 0.1, CH + 0.5]]); }, '#9a5a3a', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let k = 1; k < 4; k++) g.fillRect(-CW / 2, CH - 0.06 + k * 0.14, CW, 0.035); }, '#6a3a26', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { for (const [x, y] of [[-CW / 2 + 0.09, 0.15], [CW / 2 - 0.09, 0.15], [-CW / 2 + 0.09, CH - 0.12], [CW / 2 - 0.09, CH - 0.12]]) { g.beginPath(); g.arc(x, y, 0.05, 0, 7); g.fill(); } }, '#3a2a1e', { lip: 0.3 });
  P.layer((g) => { g.fillRect(CW / 2 - 0.84, 0.3, 0.66, CH - 0.54); }, '#5e4a30', { lip: 0, shadow: 0.4 }); };
const cageBackPts = P2.fromDrawing((g) => { D.rect(g, -CW / 2, 0, CW, CH, 0.04); }, { w: CW + 0.2, h: CH + 0.1, name: 'kaefig hinten' });
const cageBackPaint = (P) => { plain('#cdb284')(P); P.layer((g) => { for (let k = 0; k < 4; k++) g.fillRect(-CW / 2, 0.1 + k * 0.42, CW, 0.05); }, '#a8885a', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.fillRect(-CW / 2, 0, CW, 0.4); }, C.straw, { lip: 0.6 }); };
const doorPts = P2.fromDrawing((g) => { D.rect(g, -0.34, 0, 0.68, CH - 0.56, 0.03); }, { w: 0.8, h: CH - 0.5, name: 'kaefigtuer' });
const doorPaint = (P) => { plain(C.woodL)(P); P.layer((g) => { g.fillRect(-0.34, 0, 0.68, 0.12); g.fillRect(-0.34, CH - 0.68, 0.68, 0.12); g.fillRect(-0.34, 0, 0.1, CH - 0.56); g.fillRect(0.24, 0, 0.1, CH - 0.56); for (const x of [-0.1, 0.06]) g.fillRect(x, 0, 0.06, CH - 0.56); }, C.woodD, { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { g.beginPath(); g.arc(-0.24, (CH - 0.56) / 2, 0.06, 0, 7); g.fill(); }, '#3a3a3e', { lip: 0.3 }); };
function cage(x, z) {
  const back = piece(cageBackPts, cageBackPaint, x, z - 0.9, 0, { res: 1.2 });
  const front = piece(cageFrontPts, cageFrontPaint, x, z, 0, { res: 1.3, holes: cageHoles });
  const door = piece(doorPts, doorPaint, x + CW / 2 - 0.51, z + 0.06, Math.PI, { res: 1.4 }); door.pivot.children[0].rotation.y = Math.PI;   // folds toward the camera
  return { back, front, door };
}

// the carriage: dark green body with gold trim and a window, two big spoked wheels, a coachman's box; two horses ahead
const wheel = (g, x, y, r) => { g.lineWidth = 0.08; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); g.beginPath(); g.arc(x, y, r - 0.09, 0, 7); g.stroke(); for (let k = 0; k < 6; k++) { const a = k * Math.PI / 6; g.beginPath(); g.moveTo(x - Math.cos(a) * r, y - Math.sin(a) * r); g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); g.stroke(); } g.beginPath(); g.arc(x, y, 0.13, 0, 7); g.fill(); };
const coachPiece = () => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.woodD); D.rect(gg, -2.0, 0.85, 4.2, 0.14, 0.04); D.poly(gg, [[1.4, 1.3], [2.3, 2.05], [2.25, 2.2], [1.3, 1.5]]);
  gg.fillStyle = ink('#3a2a1e'); D.ell(gg, -1.25, 0.82, 0.82, 0.82); D.ell(gg, 1.45, 0.62, 0.62, 0.62);
  gg.fillStyle = ink(C.coach); D.poly(gg, [[-1.85, 1.1], [1.25, 1.1], [1.45, 1.6], [1.3, 3.05], [-1.7, 3.05], [-2.0, 1.6]]);
  gg.fillStyle = ink(C.coachD); D.rect(gg, -1.95, 3.0, 3.4, 0.26, 0.08);
  gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -1.82, 1.6, 3.1, 0.07); D.rect(gg, -1.8, 2.95, 3.06, 0.06); D.rect(gg, -0.72, 1.18, 0.05, 1.75); D.rect(gg, 0.42, 1.18, 0.05, 1.75);
  gg.fillStyle = ink(C.gold); D.ell(gg, -0.15, 1.36, 0.17, 0.12);
  gg.fillStyle = ink('#f6e8b8'); D.rect(gg, -0.6, 1.9, 0.96, 0.9, 0.08);
  gg.fillStyle = ink(C.red); D.rect(gg, -0.6, 2.6, 0.96, 0.2, 0.05); D.poly(gg, [[-0.6, 2.62], [-0.4, 2.62], [-0.6, 2.1]]); D.poly(gg, [[0.36, 2.62], [0.16, 2.62], [0.36, 2.1]]);
  gg.fillStyle = ink(C.coachD); D.rect(gg, 1.22, 2.05, 0.9, 0.18, 0.04); D.rect(gg, 1.95, 1.4, 0.12, 0.8);
  gg.fillStyle = ink(C.gold); D.rect(gg, -1.4, 3.26, 0.22, 0.2, 0.06); D.rect(gg, 0.9, 3.26, 0.22, 0.2, 0.06); D.ell(gg, -0.25, 3.38, 0.2, 0.14);
  gg.fillStyle = ink(C.gold); gg.strokeStyle = C.gold; wheel(gg, -1.25, 0.82, 0.82); wheel(gg, 1.45, 0.62, 0.62);
}, { w: 4.8, h: 3.7, name: 'kutsche' });
const horsePiece = () => P2.drawnPiece((gg, ink) => {
  const horse = (dx, c, d) => {
    gg.fillStyle = ink(d); D.rect(gg, dx - 0.85, 0, 0.17, 1.05, 0.06); D.rect(gg, dx + 0.62, 0, 0.17, 1.05, 0.06);
    gg.fillStyle = ink(c); D.rect(gg, dx - 0.62, 0, 0.17, 1.05, 0.06); D.rect(gg, dx + 0.4, 0, 0.17, 1.05, 0.06);
    D.ell(gg, dx, 1.25, 0.95, 0.42); D.poly(gg, [[dx + 0.5, 1.4], [dx + 0.9, 1.25], [dx + 1.25, 2.1], [dx + 0.95, 2.25]]);
    D.ell(gg, dx + 1.28, 2.08, 0.36, 0.2, -0.5); D.ell(gg, dx + 1.08, 2.3, 0.08, 0.16, 0.3);
    gg.fillStyle = ink(C.mane); D.poly(gg, [[dx + 0.92, 2.28], [dx + 0.7, 1.95], [dx + 0.45, 1.5], [dx + 0.58, 1.48], [dx + 1.05, 2.12]]); D.poly(gg, [[dx - 0.9, 1.4], [dx - 1.25, 0.7], [dx - 1.12, 0.62], [dx - 0.85, 1.2]]);
    gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, dx + 1.3, 2.16, 0.04, 0.04); D.rect(gg, dx - 0.85, 0, 0.17, 0.12); D.rect(gg, dx + 0.62, 0, 0.17, 0.12);
    gg.fillStyle = ink(C.red, 'print'); D.rect(gg, dx + 0.55, 1.4, 0.12, 0.56); D.rect(gg, dx - 0.2, 1.42, 0.1, 0.3);
    gg.fillStyle = ink(C.gold, 'print'); D.ell(gg, dx + 0.62, 1.66, 0.06, 0.06);
  };
  horse(-0.2, C.horseD, '#4a2e1c'); horse(0.2, C.horse, C.horseD);
  gg.fillStyle = ink(C.woodD, 'print'); D.rect(gg, -1.75, 1.36, 1.4, 0.07);
}, { w: 3.9, h: 2.7, name: 'pferde' });
// Napoleon's face and hat in the carriage window (he got in)
const napWinPiece = () => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.coat); D.rect(gg, -0.3, 0, 0.6, 0.22, 0.06);
  gg.fillStyle = ink(C.skin); D.ell(gg, 0, 0.42, 0.24, 0.27);
  gg.fillStyle = ink(C.napHair); D.rect(gg, -0.26, 0.28, 0.08, 0.26, 0.03); D.rect(gg, 0.18, 0.28, 0.08, 0.26, 0.03);
  gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -0.09, 0.44, 0.035, 0.045); D.ell(gg, 0.09, 0.44, 0.035, 0.045); gg.fillStyle = ink('#6a2a1e', 'print'); D.ell(gg, 0, 0.27, 0.055, 0.065);
  gg.fillStyle = ink(C.hat); D.poly(gg, [[-0.72, 0.58], [0.72, 0.58], [0.5, 0.78], [0, 0.95], [-0.5, 0.78]]);
  gg.fillStyle = ink('#2f4f9a'); D.ell(gg, 0.38, 0.72, 0.09, 0.09); gg.fillStyle = ink('#f6f2ea', 'print'); D.ell(gg, 0.38, 0.72, 0.055, 0.055); gg.fillStyle = ink(C.red, 'print'); D.ell(gg, 0.38, 0.72, 0.03, 0.03);
}, { w: 1.6, h: 1.0, name: 'napoleon im fenster' });

// the old book: an open memoir on a little reading stand, title "Erinnerungen" on a label above
const bookPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 1.4); D.poly(g, [[-1.5, 1.3], [1.5, 1.3], [1.45, 2.85], [0, 2.7], [-1.45, 2.85]]); D.rect(g, -1.35, 2.75, 2.7, 0.75, 0.1); }, { w: 3.2, h: 3.6, name: 'buch' });
const bookPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { D.poly(g, [[-1.5, 1.3], [1.5, 1.3], [1.45, 2.85], [0, 2.7], [-1.45, 2.85]]); }, '#7a2a22', { lip: 1, shadow: 1 });
  P.layer((g) => { D.poly(g, [[-1.38, 1.42], [-0.04, 1.42], [-0.04, 2.6], [-1.34, 2.74]]); D.poly(g, [[0.04, 1.42], [1.38, 1.42], [1.34, 2.74], [0.04, 2.6]]); }, '#f2e6c8', { lip: 0.8, shadow: 0.8 });
  P.layer((g) => { const rr = P2.rng(7); for (const s of [-1, 1]) for (let i = 0; i < 6; i++) g.fillRect(s > 0 ? 0.2 : -1.22, 2.4 - i * 0.16, 1.0 * (0.6 + 0.4 * rr()), 0.04); }, C.sepia, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.beginPath(); g.roundRect(-1.35, 2.75, 2.7, 0.75, 0.1); g.fill(); }, '#f6ead0', { lip: 1, shadow: 1 });
  lettered('Erinnerungen', { size: 0.48, y: 3.12 / 3.6, col: '#5a2a14', weight: 'italic bold', maxW: 2.4 / 3.2 })(P); };
// the old general's writing desk with a candle and an inkpot
const deskPiece = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.woodD); D.rect(gg, -2.0, 0, 0.26, 1.7); D.rect(gg, 1.74, 0, 0.26, 1.7);
  gg.fillStyle = ink(C.wood); D.rect(gg, -2.3, 1.55, 4.6, 0.32, 0.05); D.rect(gg, -1.75, 0.9, 3.5, 0.6, 0.04);
  gg.fillStyle = ink(C.woodL, 'print'); D.rect(gg, -0.3, 1.12, 0.6, 0.12);
  gg.fillStyle = ink(C.parch); D.poly(gg, [[-1.0, 1.87], [0.5, 1.87], [0.42, 2.08], [-0.92, 2.08]]);
  gg.fillStyle = ink('#2a2420'); D.rect(gg, 1.0, 1.87, 0.36, 0.34, 0.08);
  gg.fillStyle = ink('#b48a3a'); D.rect(gg, -1.9, 1.87, 0.5, 0.1, 0.03); gg.fillStyle = ink('#f4ecd8'); D.rect(gg, -1.75, 1.97, 0.2, 0.75, 0.04);
}, { w: 4.8, h: 3.1, name: 'pult' });
// a sun on a stick (summer)
const sunPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 5.2); for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; D.poly(g, [[Math.cos(a - 0.14) * 0.8, 5.9 + Math.sin(a - 0.14) * 0.8], [Math.cos(a) * 1.25, 5.9 + Math.sin(a) * 1.25], [Math.cos(a + 0.14) * 0.8, 5.9 + Math.sin(a + 0.14) * 0.8]]); } D.ell(g, 0, 5.9, 0.85, 0.85); }, { w: 2.7, h: 7.3, name: 'sonne' });
const sunPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; D.poly(g, [[Math.cos(a - 0.14) * 0.8, 5.9 + Math.sin(a - 0.14) * 0.8], [Math.cos(a) * 1.25, 5.9 + Math.sin(a) * 1.25], [Math.cos(a + 0.14) * 0.8, 5.9 + Math.sin(a + 0.14) * 0.8]]); } }, '#e8a830', { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { g.beginPath(); g.arc(0, 5.9, 0.85, 0, 7); g.fill(); }, '#f2cc4a', { lip: 1, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.arc(-0.28, 6.0, 0.08, 0, 7); g.fill(); g.beginPath(); g.arc(0.28, 6.0, 0.08, 0, 7); g.fill(); g.lineWidth = 0.07; g.beginPath(); g.arc(0, 5.85, 0.36, 3.5, 5.9); g.stroke(); }, '#a8601a', { lip: 0, shadow: 0 }); };
// the peace sign: "Frieden mit Russland" with an olive branch
function peaceSign() {
  const w = 4.4, h = 1.9, post = 3.6;
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.rect(gg, -w / 2, post, w, h, 0.16); }, { w: w + 0.3, h: post + h + 0.2, name: 'frieden' });
  return [pts, (P) => { plain('#8a6440')(P); P.layer((g) => { g.beginPath(); g.roundRect(-w / 2 + 0.08, post + 0.08, w - 0.16, h - 0.16, 0.12); g.fill(); }, '#f4ecd0', { lip: 1, shadow: 1 });
    P.layer((g) => { g.lineWidth = 0.06; g.beginPath(); g.moveTo(-1.6, post + 0.4); g.quadraticCurveTo(0, post + 0.12, 1.6, post + 0.4); g.stroke();
      for (let k = 0; k < 9; k++) { const u = k / 8, x = -1.5 + 3 * u, y = post + 0.38 - Math.sin(u * Math.PI) * 0.22; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(x + 0.08, y + s * 0.1, 0.16, 0.06, s * 0.5, 0, 7); g.fill(); } } }, '#6a8a4a', { lip: 0.4, shadow: 0.4 });
    lettered('Frieden mit', { size: 0.5, y: (post + h - 0.48) / (post + h + 0.2), col: '#3a2412', maxW: (w - 0.6) / (w + 0.3) })(P);
    lettered('Russland', { size: 0.62, y: (post + h - 1.06) / (post + h + 0.2), col: '#3a2412', maxW: (w - 0.6) / (w + 0.3) })(P); }];
}
// a little money bag
const bagPts = P2.fromDrawing((g) => { D.ell(g, 0, 0.55, 0.55, 0.55); D.poly(g, [[-0.25, 0.95], [0.25, 0.95], [0.4, 1.35], [-0.4, 1.35]]); D.ell(g, -0.5, 0.1, 0.16, 0.08); D.ell(g, 0.5, 0.12, 0.16, 0.08); }, { w: 1.5, h: 1.5, name: 'geldbeutel' });
const bagPaint = (P) => { P.gradient('#b48a5c', '#8a6440', 0.4); P.felt(0.5);
  P.layer((g) => { g.fillRect(-0.3, 0.98, 0.6, 0.1); }, '#5e4430', { lip: 0.4 });
  P.layer((g) => { g.beginPath(); g.arc(0, 0.5, 0.3, 0, 7); g.fill(); }, C.gold, { lip: 0.7, shadow: 0.6 });
  P.layer((g) => { g.beginPath(); g.arc(0, 0.5, 0.18, 0, 7); g.fill(); }, '#e8c050', { lip: 0.5, shadow: 0.3 });
  P.layer((g) => { for (const [x, y] of [[-0.5, 0.1], [0.5, 0.12], [-0.3, 0.05]]) { g.beginPath(); g.ellipse(x, y, 0.16, 0.08, 0, 0, 7); g.fill(); } }, C.gold, { lip: 0.6, shadow: 0.5 });
  P.innerShade('#3a2010', { alpha: 0.3, blurPx: 6 }); };
// a little map of Europe on a stick (stylised land masses), "Europa" under it
const euroPts = sheetPts(3.0, 2.92, 1.2, 'europa');
const euroPaint = (P) => { plain('#8a6440')(P); const y0 = 1.2;
  P.layer((g) => { g.fillRect(-1.5, y0, 3.0, 2.3); }, '#a8c4d4', { lip: 1, shadow: 1 });
  P.layer((g) => { const L = [[-1.1, 0.5], [-0.6, 0.3], [-0.1, 0.55], [0.3, 0.35], [0.9, 0.5], [1.4, 0.7], [1.45, 1.9], [0.7, 2.1], [0.4, 1.6], [0.1, 1.95], [-0.15, 1.6], [-0.5, 1.45], [-0.75, 1.1], [-1.2, 1.15], [-1.3, 0.8]];
    g.beginPath(); L.forEach(([x, y], i) => (i ? g.lineTo(x, y0 + y) : g.moveTo(x, y0 + y))); g.closePath(); g.fill();
    g.beginPath(); g.ellipse(-1.05, y0 + 1.6, 0.18, 0.3, 0.3, 0, 7); g.fill(); g.beginPath(); g.ellipse(-1.3, y0 + 1.5, 0.08, 0.14, 0, 0, 7); g.fill();
    g.beginPath(); g.moveTo(0.1, y0 + 0.5); g.lineTo(0.25, y0 + 0.1); g.lineTo(0.35, y0 + 0.45); g.closePath(); g.fill(); }, '#c8b878', { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { g.beginPath(); g.ellipse(-0.6, y0 + 0.85, 0.36, 0.3, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(-0.1, y0 + 1.05, 0.28, 0.26, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(0.25, y0 + 0.65, 0.12, 0.25, -0.4, 0, 7); g.fill(); }, '#86909a', { lip: 0.4 });
  P.layer((g) => { g.fillRect(-1.5, y0 + 2.3, 3.0, 0.62); }, '#f6ead0', { lip: 0.8, shadow: 0.8 });
  lettered('Europa', { size: 0.46, y: (y0 + 2.61) / 4.2, col: '#3a2412', maxW: 0.7 })(P); };

// ---------------------------------------------------------------- the world (stands before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
const flatCard = (pts, paint, x, z, o = {}) => add(H.popup(pts, paint, { x, z, yaw: 0, res: 0.8, ...o }));
const bushPrint = (col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.15), 0.3); P.felt(0.5); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.35, blurPx: 8 }); };
// trees: a trunk and a round crown, slotted as crosses
const treePts = (s) => P2.fromDrawing((g) => { D.rect(g, -0.3 * s, 0, 0.6 * s, 3.2 * s); D.ell(g, 0, 4.6 * s, 2.0 * s, 1.9 * s); D.ell(g, -1.2 * s, 3.9 * s, 1.1 * s, 1.0 * s); D.ell(g, 1.2 * s, 4.0 * s, 1.1 * s, 1.0 * s); }, { w: 4.8 * s, h: 6.6 * s, name: 'baum' });
const treePaint = (col, s) => (P) => { bushPrint(col)(P); P.layer((g) => { g.fillRect(-0.3 * s, 0, 0.6 * s, 3.0 * s); }, '#6a4a30', { lip: 0.6 });
  P.layer((g) => { const rr = P2.rng(Math.round(s * 100)); for (let k = 0; k < 14; k++) { g.beginPath(); g.ellipse((rr() - 0.5) * 3.2 * s, (3.6 + rr() * 2.0) * s, 0.36 * s, 0.24 * s, rr() * 3, 0, 7); g.fill(); } }, P2.shade(col, 0.22), { lip: 0.5, shadow: 0.5 }); };
// layered hills behind the meadow (nested parallel sails)
const hillPts = (w, h, seed) => { const rr = P2.rng(seed), pts = [[-w / 2, 0]]; for (let k = 0; k <= 12; k++) { const u = k / 12; pts.push([-w / 2 + w * u, h * (0.55 + 0.45 * Math.sin(u * Math.PI)) * (0.85 + 0.3 * rr())]); } pts.push([w / 2, 0]); return pts; };
const hillPaint = (col) => (P) => { P.gradient(P2.shade(col, 0.06), P2.shade(col, -0.08), 0.5); P.felt(0.5); P.marks('dot', { color: P2.shade(col, -0.2), alpha: 0.3, size: 0.06, density: 0.5 }); P.innerShade(P2.shade(col, -0.5), { alpha: 0.25, blurPx: 10 }); };
for (const [dz, h, col, seed] of [[-12.5, 7.5, '#8fa070', 3], [-11.0, 5.6, '#9cad78', 4], [-9.8, 4.0, '#a9b880', 5]]) flatCard(hillPts(36, h, seed), hillPaint(col), M.x, M.z + dz, { res: 0.5 });
const TREES = ['#5f7a44', '#6a8448', '#55703e', '#738a4c'];
for (const [x, z, s, k] of [[-13, -7.5, 1.1, 0], [-9.5, -8.4, 1.3, 1], [-5.5, -7.6, 1.0, 2], [-1.5, -8.6, 1.25, 3], [2.5, -7.8, 1.05, 0], [6.5, -8.6, 1.3, 2], [10.5, -7.6, 1.1, 1], [14, -8.4, 1.2, 3],
  [-15.5, -3, 1.0, 1], [15.5, -2, 1.0, 0], [-16, 4, 0.9, 2], [16, 5, 0.95, 3]]) add(H.popup(treePts(s), treePaint(TREES[k], s), { x: M.x + x, z: M.z + z, cross: true, res: 0.7 }));
const bushPts = (s) => P2.fromDrawing((g) => { D.ell(g, 0, 0.8 * s, 1.2 * s, 0.8 * s); D.ell(g, -0.9 * s, 0.6 * s, 0.7 * s, 0.6 * s); D.ell(g, 0.9 * s, 0.6 * s, 0.7 * s, 0.6 * s); D.rect(g, -1.5 * s, 0, 3.0 * s, 0.6 * s); }, { w: 3.4 * s, h: 1.8 * s, name: 'busch' });
for (const [x, z, s, k] of [[-11, -5.5, 1.0, 1], [-7.8, -5.2, 0.8, 3], [-3.6, -5.8, 0.9, 0], [0.8, -5.4, 1.0, 2], [4.8, -5.8, 0.8, 1], [9, -5.2, 1.0, 3], [12.5, -5.8, 0.9, 0], [-13.5, 0.5, 0.9, 2], [13.5, 1.5, 0.9, 1]])
  add(H.popup(bushPts(s), bushPrint(TREES[k]), { x: M.x + x, z: M.z + z }));
// a low wooden fence along the back of the meadow
const fencePts = P2.fromDrawing((g) => { for (let k = 0; k <= 8; k++) D.rect(g, -6 + k * 1.5 - 0.1, 0, 0.2, 1.4, 0.04); D.rect(g, -6.1, 0.45, 12.2, 0.16); D.rect(g, -6.1, 1.0, 12.2, 0.16); }, { w: 12.6, h: 1.5, name: 'zaun' });
const fencePaint = (P) => { plain(C.woodL)(P); P.layer((g) => { g.fillRect(-6.1, 0.45, 12.2, 0.16); g.fillRect(-6.1, 1.0, 12.2, 0.16); }, C.wood, { lip: 0.6, shadow: 0.6 }); };
for (const x of [-9, 3.5]) flatCard(fencePts, fencePaint, M.x + x, M.z - 4.4, { res: 0.9 });
// flowers in clumps on the meadow
const flowerPts = P2.fromDrawing((g) => { D.rect(g, -0.04, 0, 0.08, 0.7); D.rect(g, 0.36, 0, 0.08, 0.5); D.rect(g, -0.44, 0, 0.08, 0.55); D.ell(g, 0, 0.8, 0.2, 0.2); D.ell(g, 0.4, 0.58, 0.17, 0.17); D.ell(g, -0.4, 0.62, 0.17, 0.17); D.rect(g, -0.5, 0, 1.0, 0.12); }, { w: 1.2, h: 1.1, name: 'blumen' });
const flowerPaint = (col) => (P) => { plain(C.leaf)(P); P.layer((g) => { for (const [x, y, r] of [[0, 0.8, 0.2], [0.4, 0.58, 0.17], [-0.4, 0.62, 0.17]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } }, col, { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { for (const [x, y] of [[0, 0.8], [0.4, 0.58], [-0.4, 0.62]]) { g.beginPath(); g.arc(x, y, 0.07, 0, 7); g.fill(); } }, '#f0c040', { lip: 0.3 }); };
const FLC = ['#f6efe0', '#e8a0b0', '#b8a8e0', '#f0d060'];
for (const [x, z, k] of [[-12, 3, 0], [-10, 7, 1], [-7.5, 4.5, 2], [-3.5, 8, 3], [-1, 5.5, 0], [2.5, 7.5, 1], [5, 9, 2], [11, 6.5, 3], [13, 3.5, 0], [-14, 9, 1], [9.5, 3.8, 2], [-5, 1.6, 1], [12, -1.5, 2], [-12.5, -2, 3]])
  add(H.popup(flowerPts, flowerPaint(FLC[k]), { x: M.x + x, z: M.z + z, scale: 1.1 }));
const tuftPts = P2.fromDrawing((g) => { for (let k = 0; k < 6; k++) { const x = -1.1 + k * 0.44; D.ell(g, x, 0.45 + 0.2 * ((k * 5) % 3) / 2, 0.3, 0.5 + 0.15 * ((k * 3) % 2)); } D.rect(g, -1.4, 0, 2.8, 0.4); }, { w: 3.0, h: 1.4, name: 'gras' });
for (const [x, z, k] of [[-11, 10, 0], [-6.5, 11, 1], [-2.5, 10.4, 2], [1.5, 11.2, 3], [5.5, 10.2, 0], [9.5, 11, 1], [13, 10.2, 2], [-8.5, 8.6, 3], [7.5, 8.4, 0]])
  add(H.popup(tuftPts, bushPrint(TREES[k]), { x: M.x + x, z: M.z + z, scale: 1.2 }));
// Napoleon's camp: a big striped tent, a smaller tent, a camp table with a map, a drum, a cannon
const tentPts = (w, h) => P2.fromDrawing((g) => { D.poly(g, [[-w / 2, 0], [w / 2, 0], [w / 2 - 0.2, h * 0.45], [0.1, h], [-0.1, h], [-w / 2 + 0.2, h * 0.45]]); D.rect(g, -0.06, h - 0.1, 0.12, 0.9); D.ell(g, 0, h + 0.85, 0.14, 0.14); }, { w: w + 0.2, h: h + 1.1, name: 'zelt' });
const tentPaint = (w, h) => (P) => { plain(C.tentL)(P);
  P.layer((g) => { const n = 7; for (let k = 0; k < n; k += 2) { const a = -w / 2 + (w * k) / n, b = -w / 2 + (w * (k + 1)) / n; D.poly(g, [[a, 0], [b, 0], [b * 0.12, h * 0.95], [a * 0.12, h * 0.95]]); } }, C.tent, { lip: 0.4, shadow: 0.4 });
  P.layer((g) => { D.poly(g, [[-w * 0.16, 0], [w * 0.16, 0], [0, h * 0.62]]); }, '#5a3a2e', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let k = 0; k < 9; k++) { const x = -w / 2 + 0.25 + k * (w - 0.5) / 8; g.beginPath(); g.moveTo(x - 0.25, h * 0.45); g.lineTo(x + 0.25, h * 0.45); g.lineTo(x, h * 0.45 - 0.35); g.closePath(); g.fill(); } g.fillRect(-w / 2 + 0.2, h * 0.45, w - 0.4, 0.1); }, C.gold, { lip: 0.5, shadow: 0.5 });
  P.layer((g) => { g.beginPath(); g.arc(0, h + 0.85, 0.14, 0, 7); g.fill(); g.fillRect(-0.06, h - 0.1, 0.12, 0.9); }, C.goldD, { lip: 0.4 }); };
flatCard(tentPts(9, 6.2), tentPaint(9, 6.2), K.x, K.z - 4.2, { res: 0.9 });
flatCard(tentPts(5, 3.8), tentPaint(5, 3.8), K.x - 8, K.z - 3.0, { res: 0.8 });
flatCard(tentPts(5, 3.8), tentPaint(5, 3.8), K.x + 8.2, K.z - 3.4, { res: 0.8 });
for (const [x, z, s, k] of [[-12, -6, 1.1, 0], [-4.5, -8, 1.3, 1], [4.5, -8.4, 1.2, 2], [12, -6, 1.1, 3]]) add(H.popup(treePts(s), treePaint(TREES[k], s), { x: K.x + x, z: K.z + z, cross: true, res: 0.7 }));
for (const [dz, h, col, seed] of [[-12.5, 7.5, '#8fa070', 13], [-11.0, 5.6, '#9cad78', 14]]) flatCard(hillPts(32, h, seed), hillPaint(col), K.x, K.z + dz, { res: 0.5 });
const drumPts = P2.fromDrawing((g) => { D.rect(g, -0.6, 0, 1.2, 1.0, 0.1); D.ell(g, 0, 1.0, 0.6, 0.16); }, { w: 1.4, h: 1.3, name: 'trommel' });
const drumPaint = (P) => { plain(C.blue)(P); P.layer((g) => { g.fillRect(-0.6, 0, 1.2, 0.14); g.fillRect(-0.6, 0.86, 1.2, 0.14); }, C.red, { lip: 0.5 });
  P.layer((g) => { g.lineWidth = 0.05; g.beginPath(); for (let k = 0; k < 5; k++) { g.moveTo(-0.6 + k * 0.3, 0.14); g.lineTo(-0.45 + k * 0.3, 0.86); } g.stroke(); }, C.gold, { lip: 0.2 });
  P.layer((g) => { g.beginPath(); g.ellipse(0, 1.0, 0.6, 0.16, 0, 0, 7); g.fill(); }, '#f2ead8', { lip: 0.6 }); };
for (const [x, z] of [[-4.6, -1.0], [5.2, -1.4]]) add(H.popup(drumPts, drumPaint, { x: K.x + x, z: K.z + z }));
for (const [x, z, k] of [[-6, 3, 0], [6.5, 2.5, 2], [-9, 1, 1], [9.5, 0.5, 3]]) add(H.popup(bushPts(0.8), bushPrint(TREES[k]), { x: K.x + x, z: K.z + z }));
// garlands for the celebration, strung across the tent front (only in "Zur Feier")
const garlandPts = P2.fromDrawing((g) => { D.rect(g, -4.3, 0, 0.16, 5.0); D.rect(g, 4.14, 0, 0.16, 5.0); g.lineWidth = 0.2; g.beginPath(); g.moveTo(-4.2, 4.9); g.quadraticCurveTo(0, 3.6, 4.2, 4.9); g.stroke();
  for (let k = 0; k < 11; k++) { const u = (k + 0.5) / 11, x = -4.2 + 8.4 * u, y = 4.9 - 2 * u * (1 - u) * 2.6; D.poly(g, [[x - 0.3, y + 0.1], [x + 0.3, y + 0.1], [x, y - 0.55]]); } }, { w: 8.8, h: 5.2, name: 'girlande' });
const garlandPaint = (P) => { plain('#8a6440')(P); P.layer((g) => { for (let k = 0; k < 11; k++) { const u = (k + 0.5) / 11, x = -4.2 + 8.4 * u, y = 4.9 - 2 * u * (1 - u) * 2.6; g.fillStyle = ['#d8504a', '#f2d060', '#4a7ab0', '#6aa060'][k % 4]; D.poly(g, [[x - 0.3, y + 0.02], [x + 0.3, y + 0.02], [x, y - 0.55]]); } }, '#d8504a', { lip: 0.5, shadow: 0.6 }); };
// the farm: a half-timbered house wall, a fence, hay bales, a rabbit hutch with rabbits in it
const housePts = P2.fromDrawing((g) => { D.rect(g, -7, 0, 14, 5.2); D.poly(g, [[-7.6, 5.0], [7.6, 5.0], [0, 8.6]]); }, { w: 15.4, h: 8.7, name: 'bauernhaus' });
flatCard(housePts, (P) => { plain('#efe2c4')(P);
  P.layer((g) => { g.lineWidth = 0.28; g.strokeRect(-7, 0.1, 14, 5.0); for (const x of [-4.6, -2.2, 2.2, 4.6]) { g.beginPath(); g.moveTo(x, 0.1); g.lineTo(x, 5.1); g.stroke(); } g.beginPath(); g.moveTo(-7, 2.6); g.lineTo(7, 2.6); g.stroke();
    for (const [a, b] of [[-7, -4.6], [4.6, 7]]) { g.beginPath(); g.moveTo(a, 0.1); g.lineTo(b, 2.6); g.stroke(); g.beginPath(); g.moveTo(a, 5.1); g.lineTo(b, 2.6); g.stroke(); } }, '#6a4630', { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { D.poly(g, [[-7.6, 5.0], [7.6, 5.0], [0, 8.6]]); }, '#a8503a', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let y = 5.4; y < 8.4; y += 0.42) { const w = (8.6 - y) / 3.6 * 7.4; g.fillRect(-w, y, 2 * w, 0.05); } }, '#7a3a28', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.beginPath(); g.moveTo(-1.0, 0); g.lineTo(-1.0, 1.9); g.arc(0, 1.9, 1.0, Math.PI, 0, true); g.lineTo(1.0, 0); g.closePath(); g.fill(); g.fillRect(-3.9, 3.2, 1.2, 1.2); g.fillRect(2.7, 3.2, 1.2, 1.2); g.fillRect(-0.5, 6.0, 1.0, 1.0); }, '#5a3a24', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (const x of [-3.8, 2.8]) g.fillRect(x, 3.3, 1.0, 1.0); g.fillRect(-0.4, 6.1, 0.8, 0.8); }, '#bcd4dc', { lip: 0.5 });
  P.layer((g) => { for (const x of [-3.9, 2.7]) g.fillRect(x - 0.05, 3.05, 1.3, 0.16); g.fillStyle = '#d8504a'; for (const x of [-3.7, -3.3, -2.9, 2.9, 3.3, 3.7]) { g.beginPath(); g.arc(x, 3.22, 0.14, 0, 7); g.fill(); } }, '#5e4430', { lip: 0.4, shadow: 0.5 }); },
  F.x, F.z - 4.6, { res: 0.9 });
for (const x of [-7.5, 7.5]) flatCard(fencePts, fencePaint, F.x + x, F.z - 2.2, { res: 0.9, scale: 0.7 });
const balePts = P2.fromDrawing((g) => { D.rect(g, -1.0, 0, 2.0, 1.1, 0.12); }, { w: 2.2, h: 1.2, name: 'heuballen' });
const balePaint = (P) => { plain(C.straw)(P); P.layer((g) => { g.fillRect(-0.55, 0, 0.12, 1.1); g.fillRect(0.43, 0, 0.12, 1.1); }, '#a0602a', { lip: 0.4 }); P.marks('dot', { color: '#b8984a', alpha: 0.6, size: 0.05, density: 0.8 }); };
for (const [x, z] of [[4.6, -1.0], [5.8, -0.2], [-6.4, 0.8]]) add(H.popup(balePts, balePaint, { x: F.x + x, z: F.z + z }));
for (const [x, z, s, k] of [[-11, -6, 1.1, 0], [11, -6.5, 1.2, 2]]) add(H.popup(treePts(s), treePaint(TREES[k], s), { x: F.x + x, z: F.z + z, cross: true, res: 0.7 }));
const hutchPts = P2.fromDrawing((g) => { D.rect(g, -1.7, 0, 0.2, 1.0); D.rect(g, 1.5, 0, 0.2, 1.0); D.rect(g, -1.75, 0.9, 3.5, 1.6, 0.05); D.poly(g, [[-1.95, 2.45], [1.95, 2.45], [1.7, 2.95], [-1.7, 2.95]]); }, { w: 4.1, h: 3.05, name: 'stall' });
const hutchPaint = (P) => { plain(C.wood)(P);
  P.layer((g) => { g.fillRect(-1.55, 1.05, 3.1, 1.3); }, '#4a3424', { lip: 0, shadow: 0.6 });
  P.layer((g) => { g.fillRect(-1.55, 1.05, 3.1, 0.3); }, C.straw, { lip: 0.4 });
  P.draw((g) => { miniBunny(g, -0.9, 1.15, 0.62, FUR[2], 1); miniBunny(g, 0.05, 1.12, 0.58, FUR[0], -1); miniBunny(g, 0.9, 1.15, 0.6, FUR[1], -1); });
  P.layer((g) => { for (let k = 0; k < 11; k++) g.fillRect(-1.5 + k * 0.3, 1.05, 0.05, 1.3); }, '#c8c2b4', { lip: 0.3, shadow: 0.5 });
  P.layer((g) => { g.fillRect(-1.75, 0.9, 3.5, 0.15); g.fillRect(-1.75, 2.35, 3.5, 0.15); D.poly(g, [[-1.95, 2.45], [1.95, 2.45], [1.7, 2.95], [-1.7, 2.95]]); }, C.woodD, { lip: 0.6, shadow: 0.8 }); };
// the old general's room: a wall with a window at dusk, a bookshelf, a portrait frame
const roomPts = P2.fromDrawing((g) => { D.rect(g, -8, 0, 16, 7.6); }, { w: 16.2, h: 7.7, name: 'zimmer' });
flatCard(roomPts, (P) => { plain('#d8c8a4')(P); P.felt(0.5);
  P.layer((g) => { g.fillRect(-8, 0, 16, 1.1); }, '#8a6a48', { lip: 0.6 });
  P.layer((g) => { for (let x = -7.6; x < 8; x += 1.2) g.fillRect(x, 1.1, 0.5, 6.5); }, '#d0bf98', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.fillRect(2.6, 2.6, 2.4, 3.0); }, '#6a4a30', { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.fillRect(2.78, 2.78, 2.04, 2.64); }, '#e8b888', { lip: 0.5 });
  P.layer((g) => { g.fillRect(3.75, 2.78, 0.1, 2.64); g.fillRect(2.78, 4.05, 2.04, 0.1); }, '#6a4a30', { lip: 0.3 });
  P.layer((g) => { g.fillRect(-5.6, 2.0, 3.6, 0.16); g.fillRect(-5.6, 3.4, 3.6, 0.16); g.fillRect(-5.6, 4.8, 3.6, 0.16); }, C.woodD, { lip: 0.6, shadow: 1 });
  P.layer((g) => { const cols = ['#7a2a22', '#2f4a7a', '#5a6a3a', '#8a6a2a', '#4a3a5a']; for (const y of [2.16, 3.56, 4.96]) for (let k = 0; k < 11; k++) { g.fillStyle = cols[(k + Math.round(y)) % 5]; g.fillRect(-5.5 + k * 0.32, y, 0.26, 0.6 + ((k * 7 + Math.round(y * 3)) % 4) * 0.12); } }, '#7a2a22', { lip: 0.4, shadow: 0.6 });
  P.layer((g) => { g.fillRect(-1.2, 4.2, 2.0, 2.4); }, C.gold, { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.fillRect(-1.0, 4.4, 1.6, 2.0); }, '#3a4a5a', { lip: 0.4 });
  P.layer((g) => { g.beginPath(); g.ellipse(-0.2, 5.5, 0.32, 0.36, 0, 0, 7); g.fill(); g.fillRect(-0.6, 4.4, 0.8, 0.7); }, '#c8a080', { lip: 0.3 }); },
  G.x, G.z - 4.4, { res: 0.9 });
add(H.popup(deskPiece[0], deskPiece[1], { x: G.x + 0.6, z: G.z + 1.4, yaw: 0, res: 1.3 }));
const flamePts = P2.fromDrawing((g) => { D.rect(g, -0.02, 0, 0.04, 2.7); D.ell(g, 0, 2.85, 0.1, 0.17); }, { w: 0.3, h: 3.1, name: 'flamme' });
const H_flame = add(H.popup(flamePts, (P) => { P.gradient('#fff2a0', '#f2a030', 0.5); P.glow((g) => { g.globalAlpha = 0.9; g.fillRect(-9, 2.6, 18, 9); }); }, { x: G.x + 0.6 - 1.65, z: G.z + 1.36, yaw: 0, res: 1.4 }));
H.glowing(H_flame.group);
H.lamp(G.x - 1.0, 3.0, G.z + 1.6, 1.0, 8);
// the end card: two bushes and a tree
for (const [x, z, k] of [[-8, -4, 0], [8, -4, 2]]) add(H.popup(bushPts(0.9), bushPrint(TREES[k]), { x: E.x + x, z: E.z + z }));

// ---------------------------------------------------------------- the staged cast, scene by scene
// hook: Napoleon stands proud on the meadow; "Kaninchen" -> rabbits pop up in front of him and hop closer; "Flucht" -> he runs
const H_napHook = stand(nap('stand'), M.x + 0.2, M.z + 1.6, 0.0);
const H_napHookFlee = stand(nap('flee'), M.x + 0.2, M.z + 1.6, 0.0);
const R_hook = herd([[-2.3, 4.4, 'sit', 1], [-1.0, 5.2, 'sit', 1], [0.6, 4.8, 'run', -1], [1.9, 5.4, 'sit', -1], [2.6, 4.2, 'run', -1]], { f0: 0 });
// napoleon: closer; his name; a rabbit looks up at him
const H_napName = stand(nap('stand'), M.x - 0.9, M.z + 2.8, 0.04);
const H_nameN = sign(['Napoleon'], { w: 3.4, h: 1.15, post: 5.0, size: 0.66, accent: C.blue }, M.x - 0.8, M.z + 2.2, 0.0);
const R_name = herd([[1.0, 3.6, 'sit', -1, 0.9]], { f0: 2 });
// krieg (camp): Napoleon before the tent, the sun of summer; "1807" pops; "Frieden mit Russland" pops
const H_napKrieg = stand(nap('stand'), K.x - 1.3, K.z + 2.0, 0.05);
const H_sun = piece(sunPts, sunPaint, K.x + 2.6, K.z - 0.4, -0.04, { res: 1.2 });
const H_1807 = sign(['1807'], { w: 2.5, h: 1.15, post: 5.0, size: 0.7, accent: C.red }, K.x - 1.2, K.z + 1.4, 0.03);
const H_peace = piece(...peaceSign(), K.x + 1.1, K.z + 2.6, -0.03, { res: 1.4, scale: 0.9 });
// jagd: the camp with garlands, Napoleon with his hunting gun; "Jagd" -> a thought bubble with a rabbit
const H_garland = piece(garlandPts, garlandPaint, K.x, K.z - 2.4, 0.0, { res: 1.0, scale: 0.72 });
const H_napJagd = stand(nap('gun'), K.x - 1.0, K.z + 2.2, 0.04);
const H_bubJagd = piece(...bubble('jagd', (P, cx, cy) => { P.draw((g) => miniBunny(g, -0.05, cy - 0.35, 0.9, FUR[0], -1)); }, { r: 1.15, lift: 3.6, label: null }), K.x + 1.3, K.z + 2.0, -0.04, { res: 1.4 });
// berthier: Berthier with his list, Napoleon behind him; the name sign
const H_berName = stand(ber('list'), K.x + 0.9, K.z + 2.6, -0.04);
const H_napBer = stand(nap('stand'), K.x - 1.6, K.z + 0.6, 0.06);
const H_nameB = sign(['General Berthier'], { w: 4.0, h: 1.15, post: 4.8, size: 0.6, accent: C.gold }, K.x + 0.2, K.z + 2.0, -0.03);
// kaefige: Berthier points at the cages; "Käfigen" -> the three cages with rabbits in them pop up
const CX = [M.x - 6.3, M.x - 4.75, M.x - 3.2], CZS = [M.z - 1.0, M.z - 3.2, M.z - 1.0], CZ = M.z - 1.0;
const CAGES = CX.map((x, i) => cage(i === 1 ? x : (i ? x + 0.35 : x - 0.35), CZS[i]));
const R_inside = CX.flatMap((x0, i) => { const x = i === 1 ? x0 : (i ? x0 + 0.35 : x0 - 0.35); return [[x - 0.65, CZS[i] - 0.4, 'sit', i % 2 ? -1 : 1, 0.62, 2], [x + 0.0, CZS[i] - 0.62, 'sit', i % 2 ? 1 : -1, 0.6, 1]]; })
  .map(([x, z, pose, dir, sc, f]) => bunny(x, z, { pose, dir, f, scale: sc }));
const H_berKaef = stand(ber('point'), M.x - 8.1, M.z + 1.6, 0.05);
// auf: Napoleon with his gun waits, Berthier beside the cages; the doors fold open
const H_napAuf = stand(nap('gun'), M.x - 0.9, M.z + 1.0, -0.06);
// weg: the rabbits sit in front of the open cages and look at Napoleon; "nicht" -> "!" pops
const R_weg = herd([[-6.7, 0.9, 'sit', 1], [-5.8, 1.7, 'sit', 1], [-4.9, 0.6, 'sit', 1], [-4.1, 1.9, 'sit', 1], [-3.3, 0.9, 'sit', 1], [-2.6, 1.9, 'sit', 1], [-6.2, 2.8, 'sit', 1], [-4.8, 3.0, 'sit', 1], [-3.5, 3.1, 'sit', 1]].map(([x, z, p, d]) => [M.x + x, M.z + z, p, d]), { f0: 2 });
const H_napWeg = stand(nap('gun'), M.x - 0.9, M.z + 1.0, -0.06);
const H_bang = disc('!', 0.8, 2.4, '#b8402a', M.x - 4.6, M.z + 4.0, 0.02, { res: 1.4 });
// zu: Napoleon far back in the middle; the rabbits race toward him from the front (the Folgen animation sits over them)
const NZ = [M.x + 0.4, M.z - 2.6];
const H_napZu = stand(nap('gun'), NZ[0], NZ[1], 0.0);
const zuStart = [[-1.9, 6.4], [-1.0, 7.6], [-0.3, 6.0], [0.9, 7.6], [1.6, 6.2], [2.0, 4.6], [-1.7, 4.6], [2.4, 3.4], [-0.6, 8.6], [1.4, 8.8], [-2.2, 3.2]];
const R_zu = zuStart.map(([x, z], i) => bunny(M.x + x, M.z + z, { pose: 'run', f: (i * 2) % FUR.length, dir: x < 0.4 ? 1 : -1, scale: 0.85 }));
// bauern: the farm; the farmer with a tame rabbit, Berthier with a money bag; "gekauft" -> the bag; "Futter" -> the bubble
const H_hutch = piece(hutchPts, hutchPaint, F.x - 2.4, F.z - 0.4, 0.04, { res: 1.4, scale: 0.85 });
const H_farmer = stand(farmer(), F.x - 0.2, F.z + 2.2, 0.04);
const H_berBauer = stand(ber('purse', -1), F.x + 2.2, F.z + 2.2, -0.05);
const H_bag = piece(bagPts, bagPaint, F.x + 1.15, F.z + 2.7, 0.0, { res: 1.6 }); H_bag.lift = 1.15;
const H_futter = piece(...bubble('futter', (P, cx, cy) => { P.draw((g) => { g.save(); g.translate(0, cy - 0.3); g.rotate(-1.35); drawCarrot(g, 0, 0, 0.75); g.restore(); }); }, { r: 1.1, lift: 3.2, label: 'Futter?' }), F.x - 2.5, F.z + 0.9, 0.04, { res: 1.4 });
const R_farm = herd([[-3.5, 1.7, 'sit', 1, 0.8], [-1.6, 2.6, 'sit', -1, 0.8]].map(([x, z, p, d, s]) => [F.x + x, F.z + z, p, d, s]), { f0: 3 });
// beine: Napoleon with arms up, the rabbits jump at his legs; "Diener" -> two servants pop up and wave their hats
const H_napBeine = stand(nap('flee'), M.x + 0.3, M.z + 1.0, 0.0);
const legs = [[-0.9, 1.7, 'jump', 1], [1.5, 1.8, 'jump', -1], [-0.5, 2.4, 'jump', 1], [1.0, 2.5, 'jump', -1], [-1.6, 2.8, 'sit', 1], [2.0, 3.0, 'sit', -1], [0.2, 3.4, 'jump', 1], [-1.8, 1.6, 'run', 1]];
const R_beine = legs.map(([x, z, pose, dir], i) => bunny(M.x + x, M.z + z, { pose, dir, f: (i * 3 + 1) % FUR.length, scale: 0.8 }));
const H_dien1 = stand(servant(1), M.x - 2.0, M.z - 0.4, 0.06);
const H_dien2 = stand(servant(-1), M.x + 2.5, M.z - 0.6, -0.06);
// kutsche: on the road; Napoleon runs to the carriage, rabbits after him; "Kutsche" -> the carriage with its horses pops;
// he climbs in (his face in the window), "fährt" -> it drives off along the road
const KX = M.x + 7.0, KZ = M.z - 0.6;
const CS = 0.9;
const H_coach = piece(...coachPiece(), KX, KZ, 0.0, { res: 1.3, scale: CS });
const H_horses = piece(...horsePiece(), KX + 3.5 * CS, KZ + 0.05, 0.0, { res: 1.3, scale: CS });
const H_napWin = piece(...napWinPiece(), KX - 0.12 * CS, KZ + 0.1, 0.0, { res: 1.8, scale: CS }); H_napWin.lift = 1.92 * CS;
const H_napRun = stand(nap('flee'), KX - 2.9, M.z + 1.4, 0.0);
const R_chase = [[KX - 3.4, 1.0], [KX - 3.0, 2.3], [KX - 3.7, 0.2], [KX - 2.5, 3.0]].map(([x, z], i) => bunny(M.x + x, M.z + z, { pose: 'run', f: (i * 2 + 1) % FUR.length, dir: 1, scale: 0.8 }));
// general: the old general writes at his desk by candlelight; "General" -> the book "Erinnerungen"
const H_old = stand(oldGen(), G.x + 0.6, G.z + 0.5, 0.0);
const H_book = piece(bookPts, bookPaint, G.x - 1.0, G.z + 2.8, 0.05, { res: 1.5, scale: 0.9 });
// frage: the carriage with Napoleon in the window, rabbits sitting around it; "gerettet" -> "?"
const FX = M.x + 5.6;
const H_coachF = piece(...coachPiece(), FX, KZ, 0.0, { res: 1.3, scale: CS });
const H_horsesF = piece(...horsePiece(), FX + 3.5 * CS, KZ + 0.05, 0.0, { res: 1.3, scale: CS });
const H_napWinF = piece(...napWinPiece(), FX - 0.12 * CS, KZ + 0.1, 0.0, { res: 1.8, scale: CS }); H_napWinF.lift = 1.92 * CS;
const R_frage = herd([[4.4, 2.0, 'sit', 1], [5.5, 2.8, 'jump', 1], [6.8, 2.0, 'jump', 1], [8.0, 2.8, 'sit', -1], [6.3, 3.8, 'sit', 1]].map(([x, z, p, d]) => [M.x + x, M.z + z, p, d]), { f0: 4, scale: 0.8 });
const H_frage = disc('?', 0.9, 4.0, '#1f4f7a', M.x + 4.0, M.z + 0.4, 0.04, { res: 1.4 });
// cta: Napoleon with his name, a rabbit at his side, the map of Europe (quiet), the podcast logo, "Link in der Bio"
const H_napZ = stand(nap('stand', 'Napoleon'), E.x - 1.9, E.z + 1.0, 0.03);
const R_cta = herd([[E.x - 0.5, E.z + 1.8, 'sit', -1, 0.85]], { f0: 2 });
const H_euro = piece(euroPts, euroPaint, E.x + 1.7, E.z + 1.2, -0.04, { res: 1.4 });
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const H_logo = piece(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); },
  E.x + 0.2, E.z - 1.8, 0.0, { res: 2.2 });
const H_bio = sign(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.blue }, E.x - 0.3, E.z + 4.4, 0.0);

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 18, wind: [0.4, 0.2] });
life.motes({ count: 40, colors: ['#f6eedc', '#e2d6bc'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.flyers({ count: 5, colors: ['#f6efe0', '#f2d060', '#e8a0b0'], size: 0.16, roam: 1.4, height: [0.9, 1.4] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(M.x, 0, M.z + 1);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_napHook];
H.cue(0.05, () => {
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  for (const h of FIRST) H.fold(h, true, 0.3);
});
// [handle, cue (film time, null = stands from the pre-roll), visible from, visible until]
const pre = (h, id, until = id) => [h, S0(id) - 0.6, S0(id), S1(until)];        // stands silently when the shot opens
const pop = (h, id, key, lead = LEAD, until = id) => [h, V(id, key, lead), 0, S1(until)];   // pops on its word (paper sound)
const quiet = (e) => { e.quiet = true; return e; };                               // rises on its word without a paper sound
const stag = (e, d) => { e[1] += d; return e; };                                  // a little later than the first of a group
const tFlucht = V('hook', 'flucht', 0.05), tKutsche = V('kutsche', 'kutsche', LEAD), tIn = Math.min(tKutsche + 0.45, S1('kutsche') - 0.5);
const tFaehrt = Math.max(tIn + 0.05, V('kutsche', 'faehrt', 0.05)), tAuf = Math.min(V('auf', 'kaefige', -0.15), S1('auf') - 0.45);
const STAGED = [
  // enno 05.12.: not everything pops. Figures and setting already stand at the cut; only what the voice newly brings in pops on its word.
  [H_napHook, null, 0, tFlucht], [H_napHookFlee, S0('hook') - 0.6, tFlucht, S1('hook')],
  ...R_hook.map((h, i) => (i === 2 ? pop(h, 'hook', 'kaninchen') : quiet(stag(pop(h, 'hook', 'kaninchen'), 0.04 * i)))),
  pre(H_napName, 'napoleon'), ...R_name.map((h) => pre(h, 'napoleon')), pop(H_nameN, 'napoleon', 'napoleon'),
  pre(H_napKrieg, 'krieg'), pre(H_sun, 'krieg'), pop(H_1807, 'krieg', 'jahr'), pop(H_peace, 'krieg', 'russland'),
  pre(H_garland, 'jagd'), pre(H_napJagd, 'jagd'), pop(H_bubJagd, 'jagd', 'jagd'),
  pre(H_berName, 'berthier'), pre(H_napBer, 'berthier'), pop(H_nameB, 'berthier', 'berthier'),
  pre(H_berKaef, 'kaefige'),
  ...CAGES.flatMap((c, i) => [i === 1 ? pop(c.front, 'kaefige', 'kaefigen', LEAD, 'weg') : quiet(stag(pop(c.front, 'kaefige', 'kaefigen', LEAD, 'weg'), 0.06 * i)),
    quiet(stag(pop(c.back, 'kaefige', 'kaefigen', LEAD, 'weg'), 0.06 * i)), quiet(stag(pop(c.door, 'kaefige', 'kaefigen', LEAD, 'weg'), 0.06 * i + 0.02))]),
  ...R_inside.map((h, i) => quiet(stag(pop(h, 'kaefige', 'kaefigen', LEAD, 'auf'), 0.03 * (i % 2) + 0.06 * Math.floor(i / 2)))),
  pre(H_napAuf, 'auf'),
  ...R_weg.map((h) => pre(h, 'weg')), pre(H_napWeg, 'weg'), pop(H_bang, 'weg', 'nicht'),
  pre(H_napZu, 'zu'), ...R_zu.map((h) => pre(h, 'zu')),
  pre(H_hutch, 'bauern'), pre(H_farmer, 'bauern'), pre(H_berBauer, 'bauern'), ...R_farm.map((h) => pre(h, 'bauern')),
  pop(H_bag, 'bauern', 'gekauft'), pop(H_futter, 'bauern', 'futter'),
  pre(H_napBeine, 'beine'), ...R_beine.map((h) => pre(h, 'beine')), pop(H_dien1, 'beine', 'diener'), quiet(stag(pop(H_dien2, 'beine', 'diener'), 0.06)),
  [H_napRun, S0('kutsche') - 0.6, S0('kutsche'), tIn], ...R_chase.map((h) => pre(h, 'kutsche')),
  pop(H_coach, 'kutsche', 'kutsche'), quiet(stag(pop(H_horses, 'kutsche', 'kutsche'), 0.05)), [H_napWin, S0('kutsche') - 0.6, tIn, S1('kutsche')],
  pre(H_old, 'general'), pop(H_book, 'general', 'general'),
  ...(SC.frage ? [pre(H_coachF, 'frage'), pre(H_horsesF, 'frage'), pre(H_napWinF, 'frage'), ...R_frage.map((h) => pre(h, 'frage')), pop(H_frage, 'frage', 'gerettet')] : []),   // the question is optional
  [H_napZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [R_cta[0], S0('cta') - 0.6, S0('cta'), S1('cta') + 1], quiet([H_euro, V('cta', 'europa', LEAD), 0, S1('cta') + 1]),
  [H_logo, V('cta', 'podcast', LEAD + 0.1), 0, S1('cta') + 1], [H_bio, V('cta', 'link', LEAD), 0, S1('cta') + 1],
];
for (const s of STAGED) s[0]._vis0 = Math.min(s[0]._vis0 ?? 1e9, s[2] || s[1] || 0);
const CUED = new Set();
for (const e of STAGED) { const [h, t] = e; if (t != null && !CUED.has(h)) { CUED.add(h); H.cue(t, () => {
  if (t < (h._vis0 ?? 0) - 0.3) { h.onStart = null; h.reset(1); }
  else if (e.quiet) { h.onStart = null; h.set(1, 0); }
  else H.fold(h, true);
}); } }
// the cage doors fold open toward the camera on "auf" (the middle one with a paper sound)
CAGES.forEach((c, i) => H.cue(tAuf + 0.07 * i, () => { if (i === 1) H.fold(c.door, false); else { c.door.onStart = null; c.door.set(0, 0); } }));
const VIS = new Map(); for (const [h, t, a, b] of STAGED) { const from = a || t || 0; (VIS.get(h) || VIS.set(h, []).get(h)).push([from, b]); }
const ease = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
const lin = (a, b, t) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
const hop = (t, a, d = 0.42, hgt = 0.45) => (t > a && t < a + d ? Math.sin((t - a) / d * Math.PI) * hgt : 0);
const bob = (t, f, ph, a) => Math.abs(Math.sin(t * f + ph)) * a;
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // hook: the rabbits hop a little closer after they popped; Napoleon runs off to the left on "Flucht"
  const kh = V('hook', 'kaninchen', 0) + 0.5;
  R_hook.forEach((h, i) => { const u = ease(kh, S1('hook'), t); const [x, z] = h.base; place(h, (0.2 - x) * 0.25 * u, -1.6 * u, t > kh ? bob(t, 9, i, 0.22) : 0); });
  { const u = ease(tFlucht, tFlucht + 0.6, t); place(H_napHookFlee, -1.8 * u, 0.3 * u, t > tFlucht ? bob(t, 11, 0, 0.18) : 0); }
  place(R_name[0], 0, 0, hop(t, V('napoleon', 'napoleon', -0.4), 0.4, 0.3));
  // krieg: the sun nods; jagd: Napoleon shoulders his gun, the bubble bobs
  place(H_sun, 0, 0, 0.06 * Math.sin(t * 2.0));
  place(H_bubJagd, 0, 0, 0.08 * Math.sin(t * 2.4));
  // bauern: the money bag hangs from Berthier's hand
  place(H_bag, 0, 0, H_bag.lift + 0.04 * Math.sin(t * 3));
  place(H_futter, 0, 0, 0.08 * Math.sin(t * 2.4));
  // weg: the rabbits sit still, one ear twitch (a tiny bob); Napoleon waits
  R_weg.forEach((h, i) => place(h, 0, 0, hop(t, S0('weg') + 0.3 + 0.37 * i, 0.3, 0.12)));
  // zu: the rabbits race up to Napoleon
  R_zu.forEach((h, i) => { const [x0, z0] = h.base, a = S0('zu') + 0.05 * i, u = ease(a, S1('zu') + 0.2, t);
    const tx = NZ[0] + (i % 2 ? 1 : -1) * (0.7 + 0.25 * (i % 3)), tz = NZ[1] + 1.2 + 0.4 * (i % 4);
    place(h, (tx - x0) * u, (tz - z0) * u, u < 1 ? bob(t, 10, i * 0.9, 0.35) : 0); });
  place(H_napZu, 0, 0, hop(t, V('zu', 'napoleon', 0.0), 0.4, 0.3));
  // beine: the rabbits keep jumping at his legs; he hops; the servants wave
  R_beine.forEach((h, i) => place(h, 0, 0, bob(t, 7 + (i % 3), i * 1.3, i % 4 === 3 ? 0.15 : 0.45)));
  place(H_napBeine, 0, 0, bob(t, 6, 0.5, 0.12));
  for (const [h, ph] of [[H_dien1, 0], [H_dien2, 1.3]]) { place(h, 0.15 * Math.sin(t * 5 + ph), 0, bob(t, 5, ph, 0.08)); }
  // kutsche: Napoleon runs to the carriage door, the rabbits after him; then the carriage drives off along the road
  { const u = ease(S0('kutsche'), tIn, t); place(H_napRun, (KX - 0.3 - H_napRun.base[0]) * u, (KZ + 0.35 - H_napRun.base[1]) * u, bob(t, 11, 0, 0.18)); }
  const dv = ease(tFaehrt, S1('kutsche') + 0.8, t), ddx = 1.2 * dv, ddz = -3.4 * dv, rock = t > tFaehrt ? bob(t, 9, 0, 0.06) : 0;
  place(H_coach, ddx, ddz, rock); place(H_horses, ddx, ddz, t > tFaehrt ? bob(t, 9, 1.2, 0.1) : 0); place(H_napWin, ddx, ddz, H_napWin.lift + rock);
  R_chase.forEach((h, i) => { const u = ease(S0('kutsche') + 0.1 * i, S1('kutsche'), t); place(h, 2.4 * u, -1.2 * u, bob(t, 10, i, 0.3)); });
  // frage: rabbits hop at the carriage, the question mark bobs
  place(H_napWinF, 0, 0, H_napWinF.lift);
  R_frage.forEach((h, i) => place(h, 0, 0, bob(t, 6 + i, i, i % 2 ? 0.35 : 0.08)));
  place(H_frage, 0, 0, 0.1 * Math.sin(t * 2.4));
  // general: the quill hand moves; the candle flickers
  place(H_old, 0, 0, 0.04 * Math.abs(Math.sin(t * 6)));
  H_flame.group.scale.set(1, 0.92 + 0.08 * Math.abs(Math.sin(t * 11)), 1);
  // cta: the rabbit hops once on "Europa", Napoleon nods on "erobert"
  place(R_cta[0], 0, 0, hop(t, V('cta', 'europa', 0.0), 0.4, 0.35));
  place(H_napZ, 0, 0, hop(t, V('cta', 'erobert', 0.05), 0.45, 0.25));
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',     [M.x + 0.0, 2.4, M.z + 2.8], 0.0, 20, 17.5, 16.5, 'day'],
  ['napoleon', [M.x - 0.1, 3.0, M.z + 3.0], 0.04, 20, 16.5, 15.5, 'day'],
  ['krieg',    [K.x + 0.2, 3.6, K.z + 1.6], 0.0, 20, 22.5, 21.5, 'day'],
  ['jagd',     [K.x + 0.1, 3.0, K.z + 1.8], -0.05, 21, 20.0, 19.0, 'day'],
  ['berthier', [K.x + 0.0, 3.0, K.z + 1.9], 0.06, 21, 18.5, 17.5, 'day'],
  ['kaefige',  [M.x - 5.5, 2.0, M.z + 0.4], 0.0, 21, 24.2, 23.6, 'day'],
  ['auf',      [M.x - 3.75, 2.0, M.z + 0.4], 0.0, 21, 24.6, 24.0, 'day'],
  ['weg',      [M.x - 3.85, 2.0, M.z + 1.2], 0.0, 22, 25.0, 24.4, 'day'],
  ['zu',       [M.x + 0.2, 2.2, M.z + 2.6], 0.0, 22, 20.0, 19.0, 'day'],
  ['bauern',   [F.x - 0.1, 2.8, F.z + 1.6], 0.0, 21, 24.6, 24.0, 'day'],
  ['beine',    [M.x + 0.2, 2.6, M.z + 1.6], 0.03, 20, 19.0, 18.0, 'day'],
  ['kutsche',  [KX + 0.3, 2.4, M.z + 0.4], -0.04, 21, 27.0, 26.0, 'day'],
  ['general',  [G.x + 0.0, 2.8, G.z + 1.6], 0.02, 21, 19.5, 18.5, 'golden'],
  ['frage',    [M.x + 6.9, 2.6, M.z + 1.2], 0.04, 21, 23.5, 22.5, 'day'],
  ['cta',      [E.x - 0.2, 3.6, E.z + 0.8], 0.0, 24, 23.5, 22.5, 'day'],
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
window.__NAMED = { H_napHook, H_napHookFlee, R_hook, H_napName, H_nameN, R_name, H_napKrieg, H_sun, H_1807, H_peace, H_garland, H_napJagd, H_bubJagd,
  H_berName, H_napBer, H_nameB, H_berKaef, CAGE_F: CAGES.map((c) => c.front), CAGE_D: CAGES.map((c) => c.door), R_inside, H_napAuf, R_weg, H_napWeg, H_bang,
  H_napZu, R_zu, H_hutch, H_farmer, H_berBauer, H_bag, H_futter, R_farm, H_napBeine, R_beine, H_dien1, H_dien2,
  H_coach, H_horses, H_napWin, H_napRun, R_chase, H_old, H_book, H_coachF, H_horsesF, H_napWinF, R_frage, H_frage,
  H_napZ, R_cta, H_euro, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
