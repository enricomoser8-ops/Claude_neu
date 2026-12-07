// Der erste Streik - Papercraft-Short 08.12. (key streik), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-leonardo (06.12.). Alle Zeiten kommen aus
// data/timeline.json (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am
// Satzanfang, Aufpoppen auf den Stichwoertern (Papiergeraeusch nur dort; leise = ohne Geraeusch).
//
// PAPER SPEC
// BRIEF   Altes Aegypten um 1157 v. Chr.: das Handwerkerdorf Deir el-Medina (Lehmziegelhaeuser zwischen Felsen, Grab-
//         eingang im Fels), Arbeiter in Schurz und Kopftuch mit Holzschlegel und Meissel, Pharao Ramses III. (blaue Krone,
//         Halskragen, Krummstab und Geissel) auf dem Thron, Getreidesaecke und Koerbe als Lohn (leerer Korb: kommt nicht
//         mehr), Sitzstreik vor dem Tempel mit Saeulen ("Wir haben Hunger!"), Fackelzug bei Nacht, ein Schreiber mit
//         Papyrus am Fluss, der Papyrus im Museum in Turin, Pyramiden fuer "Aegypten" und "3000 Jahre".
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: ein Arbeiter vor den Pyramiden, das Schild "Streik!".
// STOCK   Karton, Sandpapier-Toene, Lehm, Sandstein, Papyrus.
// PALETTE Sand #e4d0a2, Fels #c08350/#a96d3e, Lehm #c99a62, Sandstein #dcc08a, Schurz #f3ecd8, Haut #b67a4e,
//         Pharao-Blau #2f5fa8, Gold #d9a93a, Tuerkis #3a9a9a, Rot #b8442e, Papyrus-Gruen #6f8f45, Fluss #7fa6b8, Tinte #2a1e16.
// LIGHT   warmes Tageslicht von links (Fill 0,9); Nacht (nightw wie pc-weihnacht: blaugrau, hell genug) fuer den Fackelzug.
// LENS    fov 26 (kurze Seite), Pitch 14-24, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Sand mit Rippeln (Pyramiden), Lehmboden mit Weg (Dorf), Steinplatten (Thronsaal, Tempel), Fluss und Ufer
//         (Schreiber), Parkett (Museum), helle Karte mit Goldrand (Ende).
// MOTION  Welt + Hauptfiguren stehen beim Schnitt schon; nur 1-2 neue Dinge pro Satz poppen auf ihrem Stichwort auf (enno 05.12.).
// LIFE    Sandstaub im Licht, Wolkenschatten.
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { makeCard, boxFold } from 'papercraft/lib/paperkit-3d.js';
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
  ground: '#e4d0a2', washA: '#dcc697', washB: '#eadbb4', ink: '#2a1e16', skin: '#b67a4e', skin2: '#a66a3e', skin3: '#c48c5c',
  kilt: '#f3ecd8', hair: '#2a1e16', sand: '#e6cf98', sandD: '#cfb07a', cliff: '#c08350', cliffD: '#a96d3e', cliffL: '#d49a62',
  mud: '#c99a62', mudD: '#a87c4a', mudL: '#dcb47e', stone: '#dcc08a', stoneD: '#c2a36c', wood: '#8f6a44', woodD: '#5e4430', woodL: '#b48a5c',
  blue: '#2f5fa8', blueD: '#1f3f78', gold: '#d9a93a', goldD: '#a87c22', turq: '#3a9a9a', red: '#b8442e', green: '#6f8f45', greenD: '#4f6f35',
  river: '#7fa6b8', parch: '#ecdcaa', sepia: '#4a3220', cream: '#f6efe0', grain: '#e2b84a', sack: '#c9a46a', sackD: '#a8844a',
  teal: '#4f6f74', parquet: '#a67a4e',
};
// night at the torch march: blue-grey but bright enough to read the figures (from pc-weihnacht)
const NIGHTW = { ...MOODS.night, key: '#c4d0e8', ki: 2.3, fill: '#8494b4', fi: 1.15, sky: '#44526e', skyG: '#202634', leak: '#4a4458', glow: 1.7, lamp: 5.0, wrap: 0.5,
  post: { ...MOODS.night.post, exposure: 0.92, hazeAmount: 0.55, vignette: 0.08, shadowLift: 0.08, tint: [1.0, 0.99, 1.0], saturation: 0.9, haze: '#121a2a', vignetteColor: '#0a0d14', shadowTint: '#1a2030' } };
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30, moods: { ...MOODS, nightw: NIGHTW },
  bounds: { x0: -54, x1: 88, z0: -18, z1: 44 },
  view: { yaw: 0, pitch: 24, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff2dc', keyIntensity: 3.0, fill: '#efe4d2', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4ecdc', ground: '#c8b496' },
  lens: { haze: '#e8d6b0', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(1157);

// areas: Y pyramids, V the workers' village, P the throne room, T the temple, S the scribe at the river, M the museum, E the end
// (no area's backdrop may stand between another area and its camera: the cameras sit ~16-25 units in front, at +z)
const Y = { x: -34, z: 0 }, Vl = { x: 0, z: 0 }, P = { x: 34, z: 0 }, T = { x: -34, z: 30 }, S = { x: 68, z: 0 }, M = { x: 34, z: 30 }, E = { x: 68, z: 30 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  // pyramids: sand with ripples
  torn([[Y.x - 14, Y.z - 14], [Y.x + 14, Y.z - 14], [Y.x + 14, Y.z + 9], [Y.x - 14, Y.z + 9]], C.sand, 'rgba(255,245,220,0.45)');
  g.strokeStyle = P2.rgba(C.sandD, 0.5); g.lineWidth = 0.09 * ppu;
  for (let z = Y.z - 13.5; z < Y.z + 8.5; z += 0.7) { g.beginPath(); g.moveTo(X(Y.x - 13.8), Z(z)); for (let x = Y.x - 13.8; x <= Y.x + 13.8; x += 0.8) g.lineTo(X(x), Z(z + 0.18 * Math.sin(x * 0.6 + z * 1.3))); g.stroke(); }
  // village: packed mud floor with a path to the cliffs
  for (const A of [Vl]) {
    torn([[A.x - 14, A.z - 14], [A.x + 14, A.z - 14], [A.x + 14, A.z + 9], [A.x - 14, A.z + 9]], '#d8b884', 'rgba(255,240,215,0.45)');
    for (let k = 0; k < 260; k++) { g.fillStyle = P2.rgba(r() < 0.5 ? C.mudD : '#e8cfa0', 0.35); g.beginPath(); g.ellipse(X(A.x - 13.5 + r() * 27), Z(A.z - 13.5 + r() * 22), 0.18 * ppu, 0.12 * ppu, 0, 0, 7); g.fill(); }
    torn([[A.x - 1.6, A.z - 8], [A.x + 2.6, A.z - 8], [A.x + 3.2, A.z + 9], [A.x - 2.6, A.z + 9]], '#ead4a6', 'rgba(255,248,230,0.5)');
  }
  // throne room: stone tiles and a red runner
  torn([[P.x - 13, P.z - 8], [P.x + 13, P.z - 8], [P.x + 13, P.z + 9], [P.x - 13, P.z + 9]], C.stone, 'rgba(255,245,225,0.45)');
  for (let x = P.x - 12.5; x < P.x + 12.5; x += 1.6) for (let z = P.z - 7.5; z < P.z + 8.5; z += 1.6) { g.fillStyle = P2.rgba(((Math.round(x * 0.62) + Math.round(z * 0.62)) % 2) ? C.stoneD : '#e8d2a2', 0.5); g.fillRect(X(x + 0.04), Z(z + 0.04), 1.52 * ppu, 1.52 * ppu); }
  g.fillStyle = P2.rgba(C.red, 0.85); g.fillRect(X(P.x - 1.3), Z(P.z - 2), 2.6 * ppu, 11 * ppu);
  g.fillStyle = P2.rgba(C.gold, 0.8); g.fillRect(X(P.x - 1.3), Z(P.z - 2), 0.18 * ppu, 11 * ppu); g.fillRect(X(P.x + 1.12), Z(P.z - 2), 0.18 * ppu, 11 * ppu);
  // temple: big sandstone flags
  torn([[T.x - 14, T.z - 12], [T.x + 14, T.z - 12], [T.x + 14, T.z + 9], [T.x - 14, T.z + 9]], '#d8bd88', 'rgba(255,245,225,0.45)');
  for (let x = T.x - 13.5; x < T.x + 13.5; x += 2.2) for (let z = T.z - 11.5; z < T.z + 8.5; z += 2.2) { g.fillStyle = P2.rgba(r() < 0.5 ? C.stoneD : '#e6d0a0', 0.45); g.fillRect(X(x + 0.05), Z(z + 0.05), 2.1 * ppu, 2.1 * ppu); }
  // scribe: the river at the back, a green bank, sand, a reed mat
  torn([[S.x - 14, S.z - 12], [S.x + 14, S.z - 12], [S.x + 14, S.z + 9], [S.x - 14, S.z + 9]], '#dcc794', 'rgba(255,245,225,0.45)');
  torn([[S.x - 14, S.z - 9], [S.x + 14, S.z - 9], [S.x + 14, S.z - 2.6], [S.x - 14, S.z - 2.2]], '#8fa860', 'rgba(240,250,220,0.4)');
  torn([[S.x - 14, S.z - 8.6], [S.x + 14, S.z - 8.6], [S.x + 14, S.z - 4.2], [S.x - 14, S.z - 3.8]], C.river, 'rgba(235,245,250,0.55)');
  g.strokeStyle = P2.rgba('#e8f2f4', 0.6); g.lineWidth = 0.1 * ppu;
  for (let k = 0; k < 40; k++) { const x = S.x - 13 + r() * 26, z = S.z - 8.2 + r() * 3.8; g.beginPath(); g.moveTo(X(x), Z(z)); g.quadraticCurveTo(X(x + 0.4), Z(z - 0.15), X(x + 0.8), Z(z)); g.stroke(); }
  g.fillStyle = P2.rgba('#c8a868', 0.9); g.fillRect(X(S.x - 3.2), Z(S.z - 0.4), 3.6 * ppu, 2.4 * ppu);
  g.fillStyle = P2.rgba('#a8844a', 0.5); for (let z = S.z - 0.3; z < S.z + 2.0; z += 0.24) g.fillRect(X(S.x - 3.1), Z(z), 3.4 * ppu, 0.07 * ppu);
  // museum: parquet
  torn([[M.x - 13, M.z - 8], [M.x + 13, M.z - 8], [M.x + 13, M.z + 9], [M.x - 13, M.z + 9]], C.parquet, 'rgba(255,235,210,0.4)');
  for (let z = M.z - 7.6; z < M.z + 8.6; z += 0.55) for (let x = M.x - 12.8 + ((Math.round(z * 1.8) % 2) ? 0.9 : 0); x < M.x + 12.6; x += 1.8) { g.fillStyle = P2.rgba(r() < 0.5 ? '#8a6038' : '#b88a5c', 0.5); g.fillRect(X(x), Z(z), 1.74 * ppu, 0.5 * ppu); }
  // the end field: a pale card with a gold border
  torn([[E.x - 11, E.z - 10], [E.x + 11, E.z - 10], [E.x + 11, E.z + 8], [E.x - 11, E.z + 8]], '#f0e4c4', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.gold, 0.6); g.lineWidth = 0.15 * ppu; g.strokeRect(X(E.x - 9.3), Z(E.z - 6.3), 18.6 * ppu, 13.6 * ppu);
});

// ---------------------------------------------------------------- prints
const plain = (c) => (P) => { P.gradient(P2.shade(c, 0.08), P2.shade(c, -0.1), 0.5); P.felt(0.5); P.innerShade(P2.shade(c, -0.5), { alpha: 0.25, blurPx: 6 }); };
const lettered = (txt, { col = C.ink, size = 0.5, y = 0.5, x = 0.5, font = 'Georgia, serif', weight = 'bold', maxW = 0.86 } = {}) => (P) => P.draw((g) => {
  const { box } = P; g.save(); g.translate(box.x0 + box.w * x, box.y0 + box.h * y); g.scale(1, -1);
  g.font = `${weight} ${size}px ${font}`; { const mw = g.measureText(txt).width, lim = box.w * maxW; if (mw > lim) g.font = `${weight} ${size * lim / mw}px ${font}`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
});

// ---------------------------------------------------------------- figures: a front card + a profile card behind it (a T)
const FIG = [];
function figure(name, drawFront, { w = 2, h = 4.3, side = null } = {}) {
  const g = new THREE.Group(); const Tk = 0.05; const body = new THREE.Group(); g.add(body);
  const mk = (piece, seed, { x = 0, z = 0, ry = 0 } = {}) => { const m = makeCard(piece[0], { paint: piece[1], paper: H.paper, thickness: Tk, edgeWidth: 0.035, pxPerUnit: 90, seed, back: 'mirror' }); m.position.set(x, 0, z); m.rotation.y = ry; body.add(m); return m; };
  mk(P2.drawnPiece(drawFront, { w, h, name }), 900 + FIG.length * 7);
  const sideCol = side || '#b9a27c';
  const sp = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(sideCol); D.rect(gg, -0.22, 0, 0.44, h * 0.62, 0.12); gg.fillStyle = ink(P2.shade(sideCol, 0.1)); D.ell(gg, 0, h * 0.68, 0.26, 0.3); }, { w: 0.8, h: h * 0.85, name: name + ' side' });
  mk(sp, 950 + FIG.length * 7, { z: -Tk - 0.36, ry: -Math.PI / 2 });
  g.userData.body = body; FIG.push(g); return g;
}
// Egyptian face: almond eyes with a kohl line, brows, mouth
function face(gg, ink, y, { mouth = 'smile', brows = null } = {}) {
  for (const s of [-1, 1]) {
    gg.fillStyle = ink('#f6efe0', 'print'); D.ell(gg, s * 0.12, y, 0.075, 0.05);
    gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, s * 0.12, y, 0.042, 0.048);
    D.poly(gg, [[s * 0.06, y + 0.045], [s * 0.2, y + 0.045], [s * 0.26, y + 0.01], [s * 0.21, y + 0.025], [s * 0.06, y + 0.03]]);
    if (brows === 'angry') D.poly(gg, [[s * 0.04, y + 0.09], [s * 0.21, y + 0.15], [s * 0.21, y + 0.2], [s * 0.04, y + 0.13]]);
    else if (brows === 'sad') D.poly(gg, [[s * 0.04, y + 0.15], [s * 0.21, y + 0.1], [s * 0.21, y + 0.14], [s * 0.04, y + 0.19]]);
    else D.rect(gg, s * 0.12 - 0.08, y + 0.11, 0.16, 0.035, 0.015);
  }
  const my = y - 0.2;
  if (mouth === 'smile') { gg.fillStyle = ink('#7a2a1e', 'print'); D.poly(gg, [[-0.09, my + 0.03], [0.09, my + 0.03], [0.05, my - 0.03], [-0.05, my - 0.03]]); }
  else if (mouth === 'open') { gg.fillStyle = ink('#5a1a12', 'print'); D.ell(gg, 0, my - 0.01, 0.08, 0.07); gg.fillStyle = ink('#c05a4a', 'print'); D.ell(gg, 0, my - 0.04, 0.05, 0.025); }
  else if (mouth === 'sad') { gg.fillStyle = ink('#7a2a1e', 'print'); D.poly(gg, [[-0.09, my - 0.03], [0.09, my - 0.03], [0.05, my + 0.02], [-0.05, my + 0.02]]); }
  else { gg.fillStyle = ink('#7a2a1e', 'print'); D.rect(gg, -0.07, my, 0.14, 0.035, 0.015); }
}
// a worker: white kilt with a pleated flap and a coloured belt, bare torso, headcloth falling to the shoulders.
// pose: down | fist (right fist up: holds a pole) | up (both fists up) | cheer | cross | shrug | tool (mallet + chisel)
// sit: cross-legged (pose: knees | fist | cross | write = the scribe with a papyrus on his lap)
function workerBody(gg, ink, o = {}) {
  const { pose = 'down', sit = false, cloth = '#f0e6cc', stripe = null, band = C.red, skin = C.skin, kilt = C.kilt, belt = C.red, mouth = 'smile', brows = null, bald = false } = o;
  const yo = sit ? -0.78 : 0;            // a sitting body is the standing one lowered onto crossed legs
  // headcloth lappets behind the head, down to the shoulders
  if (!bald) { gg.fillStyle = ink(cloth); D.poly(gg, [[-0.36, 3.32 + yo], [0.36, 3.32 + yo], [0.47, 2.6 + yo], [-0.47, 2.6 + yo]]);
    if (stripe) { gg.fillStyle = ink(stripe, 'print'); for (let y = 2.68; y < 3.25; y += 0.15) D.rect(gg, -0.45, y + yo, 0.9, 0.055); } }
  if (sit) {
    // crossed legs: shins as one broad shape, feet at the ends, the kilt over the lap
    gg.fillStyle = ink(skin); D.poly(gg, [[-0.98, 0.06], [0.98, 0.06], [0.86, 0.42], [-0.86, 0.42]]);
    gg.fillStyle = ink(P2.shade(skin, -0.15), 'print'); D.poly(gg, [[-0.7, 0.2], [0.7, 0.2], [0.6, 0.25], [-0.6, 0.25]]);
    gg.fillStyle = ink(skin); D.ell(gg, -0.88, 0.14, 0.17, 0.1); D.ell(gg, 0.88, 0.14, 0.17, 0.1);
    gg.fillStyle = ink(kilt); D.poly(gg, [[-0.72, 0.3], [0.72, 0.3], [0.5, 0.8], [-0.5, 0.8]]);
    gg.fillStyle = ink(P2.shade(kilt, -0.12), 'print'); D.poly(gg, [[-0.06, 0.78], [0.1, 0.78], [0.24, 0.32], [-0.04, 0.32]]);
  } else {
    gg.fillStyle = ink('#7a5634'); D.rect(gg, -0.37, 0, 0.31, 0.12, 0.05); D.rect(gg, 0.06, 0, 0.31, 0.12, 0.05);
    gg.fillStyle = ink(skin); D.rect(gg, -0.29, 0.08, 0.21, 1.0, 0.07); D.rect(gg, 0.08, 0.08, 0.21, 1.0, 0.07);
  }
  // torso
  gg.fillStyle = ink(skin); D.poly(gg, [[-0.46, 1.5 + yo], [0.46, 1.5 + yo], [0.58, 2.74 + yo], [-0.58, 2.74 + yo]]);
  if (!sit) { gg.fillStyle = ink(kilt); D.poly(gg, [[-0.62, 0.9], [0.62, 0.9], [0.48, 1.58], [-0.48, 1.58]]);
    gg.fillStyle = ink(P2.shade(kilt, -0.12), 'print'); D.poly(gg, [[-0.06, 1.52], [0.1, 1.52], [0.3, 0.92], [-0.02, 0.92]]);
    gg.fillStyle = ink(P2.shade(kilt, -0.2), 'print'); for (const x of [-0.4, -0.26, 0.38]) D.rect(gg, x, 0.95, 0.03, 0.5); }
  gg.fillStyle = ink(belt); D.rect(gg, -0.5, 1.48 + yo, 1.0, 0.13, 0.03);
  gg.fillStyle = ink(C.turq, 'print'); D.ell(gg, 0, 2.42 + yo, 0.08, 0.1);                 // a little amulet on a cord
  gg.fillStyle = ink('#4a3220', 'print'); D.rect(gg, -0.2, 2.62 + yo, 0.4, 0.03);
  // arms
  const armCol = P2.shade(skin, -0.1);   // arms a step darker than the torso, so they read in front of it
  gg.fillStyle = ink(armCol);
  const hand = (x, y, r = 0.12) => { gg.fillStyle = ink(P2.shade(skin, 0.06)); D.ell(gg, x, y, r, r); gg.fillStyle = ink(armCol); };
  const sideDown = (s) => { D.rect(gg, s > 0 ? 0.56 : -0.78, (sit ? 1.75 : 1.45) + yo, 0.22, sit ? 0.98 : 1.25, 0.09); hand(s * 0.67, (sit ? 1.72 : 1.45) + yo); };
  const raised = (s) => { D.poly(gg, [[s * 0.44, 2.72 + yo], [s * 0.66, 2.6 + yo], [s * 0.98, 3.55 + yo], [s * 0.8, 3.62 + yo]]); hand(s * 0.88, 3.64 + yo, 0.13); };
  if (pose === 'down' || pose === 'tool') { sideDown(-1); sideDown(1); }
  else if (pose === 'fist') { sideDown(-1); raised(1); }
  else if (pose === 'up') { raised(-1); raised(1); }
  else if (pose === 'cheer') { for (const s of [-1, 1]) { D.poly(gg, [[s * 0.44, 2.72 + yo], [s * 0.66, 2.6 + yo], [s * 1.12, 3.42 + yo], [s * 0.94, 3.52 + yo]]); hand(s * 1.04, 3.52 + yo, 0.14); } }
  else if (pose === 'cross') {
    for (const s of [-1, 1]) D.rect(gg, s > 0 ? 0.56 : -0.78, 1.95 + yo, 0.22, 0.78, 0.09);
    D.poly(gg, [[-0.74, 1.94 + yo], [-0.62, 2.14 + yo], [0.48, 2.34 + yo], [0.44, 2.12 + yo]]); hand(0.48, 2.24 + yo, 0.11);
    gg.fillStyle = ink(P2.shade(skin, -0.06)); D.poly(gg, [[0.74, 1.98 + yo], [0.62, 2.18 + yo], [-0.48, 2.38 + yo], [-0.44, 2.16 + yo]]); hand(-0.48, 2.28 + yo, 0.11);
  }
  else if (pose === 'shrug') { for (const s of [-1, 1]) { D.rect(gg, s > 0 ? 0.56 : -0.78, 1.95 + yo, 0.22, 0.78, 0.09); D.poly(gg, [[s * 0.58, 1.94 + yo], [s * 0.74, 2.12 + yo], [s * 1.18, 2.2 + yo], [s * 1.16, 2.0 + yo]]); hand(s * 1.2, 2.14 + yo, 0.12); } }
  else if (pose === 'knees') { for (const s of [-1, 1]) { D.poly(gg, [[s * 0.46, 2.7 + yo], [s * 0.68, 2.62 + yo], [s * 0.82, 0.52], [s * 0.62, 0.5]]); hand(s * 0.72, 0.5, 0.12); } }
  else if (pose === 'write') {
    D.poly(gg, [[-0.46, 2.7 + yo], [-0.68, 2.62 + yo], [-0.78, 1.05], [-0.6, 1.02]]); hand(-0.7, 1.04, 0.11);
    D.poly(gg, [[0.46, 2.7 + yo], [0.68, 2.62 + yo], [0.74, 1.4], [0.54, 1.36]]); D.poly(gg, [[0.56, 1.5], [0.74, 1.36], [0.36, 1.1], [0.24, 1.22]]); hand(0.3, 1.14, 0.11);
  }
  // hand-held things
  if (pose === 'tool') {
    gg.fillStyle = ink(C.woodD); D.rect(gg, 0.62, 0.95, 0.1, 0.55, 0.03);
    gg.fillStyle = ink(C.woodL); D.ell(gg, 0.67, 0.78, 0.26, 0.3);                       // the wooden mallet
    gg.fillStyle = ink(C.wood, 'print'); D.rect(gg, 0.45, 0.76, 0.44, 0.05);
    gg.fillStyle = ink(C.woodD); D.rect(gg, -0.73, 1.2, 0.12, 0.3, 0.03);
    gg.fillStyle = ink('#b8703e'); D.poly(gg, [[-0.73, 0.72], [-0.61, 0.72], [-0.63, 1.22], [-0.71, 1.22]]);   // the copper chisel
  }
  if (pose === 'write') {
    gg.fillStyle = ink('#f0d890'); D.rect(gg, -0.8, 0.72, 1.6, 0.4, 0.03);
    gg.fillStyle = ink('#c8a860'); D.ell(gg, -0.8, 0.92, 0.12, 0.2); D.ell(gg, 0.8, 0.92, 0.12, 0.2);
    gg.fillStyle = ink('#2a1e16', 'print'); for (let k = 0; k < 7; k++) D.ell(gg, -0.58 + k * 0.15, 0.98, 0.04, 0.045); for (let k = 0; k < 5; k++) D.ell(gg, -0.58 + k * 0.15, 0.84, 0.04, 0.045);
    gg.fillStyle = ink(C.red, 'print'); D.ell(gg, -0.58, 0.98, 0.045, 0.05);
    gg.fillStyle = ink('#2a1e16'); D.poly(gg, [[0.22, 1.02], [0.3, 1.0], [0.62, 1.72], [0.54, 1.75]]);   // the reed pen
    gg.fillStyle = ink('#f4efe4'); D.rect(gg, -1.05, 1.0, 0.36, 0.5, 0.04); gg.fillStyle = ink(C.red, 'print'); D.ell(gg, -0.87, 1.36, 0.06, 0.06); gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -0.87, 1.18, 0.06, 0.06);   // his palette with red and black ink
  }
  // head
  gg.fillStyle = ink(skin); D.rect(gg, -0.1, 2.7 + yo, 0.2, 0.18); D.ell(gg, 0, 3.1 + yo, 0.3, 0.36);
  if (bald) { gg.fillStyle = ink(P2.shade(skin, 0.08)); D.ell(gg, 0, 3.3 + yo, 0.29, 0.18); gg.fillStyle = ink(skin); D.ell(gg, -0.3, 3.08 + yo, 0.06, 0.1); D.ell(gg, 0.3, 3.08 + yo, 0.06, 0.1); }
  else { gg.fillStyle = ink(cloth); D.ell(gg, 0, 3.36 + yo, 0.37, 0.18); D.rect(gg, -0.37, 3.22 + yo, 0.74, 0.15, 0.05);
    gg.fillStyle = ink(band); D.rect(gg, -0.36, 3.2 + yo, 0.72, 0.08, 0.03); }
  face(gg, ink, 3.1 + yo, { mouth, brows });
}
const worker = (o = {}, name = 'arbeiter') => figure(name, (gg, ink) => workerBody(gg, ink, o),
  { w: o.pose === 'cheer' || o.pose === 'shrug' ? 2.7 : o.sit ? 2.2 : 2.2, h: o.sit ? (o.pose === 'fist' ? 3.1 : 2.75) : 3.85, side: o.skin || C.skin });
// the workers' looks: headcloth, its stripes, the band, skin, belt
const LOOK = [
  { cloth: '#f0e6cc', stripe: C.blue, band: C.blue, skin: C.skin, belt: C.red },
  { cloth: '#e8c36a', stripe: null, band: C.red, skin: C.skin2, belt: C.blue },
  { cloth: '#f4eedf', stripe: C.red, band: C.red, skin: C.skin3, belt: C.green },
  { cloth: '#c8d8d4', stripe: C.turq, band: C.turq, skin: C.skin, belt: C.gold },
];
const wk = (i, o = {}) => worker({ ...LOOK[i % LOOK.length], ...o }, 'arbeiter ' + i + ' ' + (o.pose || 'down'));

// Pharaoh Ramses III on his throne: blue crown with gold discs and the cobra, broad collar, white kilt, crook and flail crossed
function pharaohBody(gg, ink) {
  const sk = '#b8784a';
  // feet and shins
  gg.fillStyle = ink(C.gold); D.rect(gg, -0.42, 0, 0.34, 0.12, 0.05); D.rect(gg, 0.08, 0, 0.34, 0.12, 0.05);
  gg.fillStyle = ink(sk); D.rect(gg, -0.36, 0.1, 0.22, 0.95, 0.07); D.rect(gg, 0.14, 0.1, 0.22, 0.95, 0.07);
  // lap: the kilt over the knees, a gold apron in front
  gg.fillStyle = ink(C.kilt); D.poly(gg, [[-0.68, 0.98], [0.68, 0.98], [0.62, 1.45], [-0.62, 1.45]]);
  gg.fillStyle = ink(C.gold); D.poly(gg, [[-0.2, 1.45], [0.2, 1.45], [0.26, 0.8], [-0.26, 0.8]]);
  gg.fillStyle = ink(C.blue, 'print'); for (let y = 0.9; y < 1.4; y += 0.14) D.rect(gg, -0.18, y, 0.36, 0.06);
  // torso, broad collar
  gg.fillStyle = ink(sk); D.poly(gg, [[-0.5, 1.42], [0.5, 1.42], [0.6, 2.5], [-0.6, 2.5]]);
  gg.fillStyle = ink(C.gold); D.rect(gg, -0.52, 1.4, 1.04, 0.14, 0.03);
  gg.fillStyle = ink(C.gold); D.ell(gg, 0, 2.42, 0.62, 0.34);
  gg.fillStyle = ink(C.turq, 'print'); D.ell(gg, 0, 2.42, 0.5, 0.26);
  gg.fillStyle = ink(C.red, 'print'); D.ell(gg, 0, 2.42, 0.38, 0.18);
  gg.fillStyle = ink(C.gold, 'print'); D.ell(gg, 0, 2.42, 0.26, 0.11);
  // arms crossed on the chest with crook (gold-blue) and flail
  gg.fillStyle = ink(sk); for (const s of [-1, 1]) D.rect(gg, s > 0 ? 0.58 : -0.8, 1.6, 0.22, 0.85, 0.09);
  D.poly(gg, [[-0.74, 1.62], [-0.6, 1.82], [0.36, 2.12], [0.32, 1.9]]); D.poly(gg, [[0.74, 1.66], [0.6, 1.86], [-0.36, 2.16], [-0.32, 1.94]]);
  gg.fillStyle = ink(C.gold); D.ell(gg, 0.34, 2.0, 0.1, 0.1); D.ell(gg, -0.34, 2.04, 0.1, 0.1);
  // crook: up from the right hand, hooked at the top left of the shoulder
  gg.fillStyle = ink(C.blue); D.poly(gg, [[0.3, 2.0], [0.4, 2.0], [-0.42, 2.95], [-0.52, 2.92]]);
  gg.fillStyle = ink(C.gold, 'print'); for (let k = 0; k < 5; k++) { const u = k / 5 + 0.08; D.rect(gg, 0.35 - 0.86 * u - 0.04, 2.0 + 0.94 * u, 0.1, 0.06); }
  gg.fillStyle = ink(C.blue); D.ell(gg, -0.6, 3.0, 0.17, 0.15);
  // flail: up from the left hand to the right shoulder, three beaded strands
  gg.fillStyle = ink(C.gold); D.poly(gg, [[-0.36, 2.04], [-0.28, 2.04], [0.62, 2.8], [0.56, 2.86]]);
  gg.fillStyle = ink(C.red); for (const dx of [0.0, 0.12, 0.24]) D.rect(gg, 0.58 + dx, 2.3, 0.08, 0.54, 0.03);
  // head, false beard, blue crown
  gg.fillStyle = ink(sk); D.rect(gg, -0.1, 2.5, 0.2, 0.18); D.ell(gg, 0, 2.86, 0.3, 0.35);
  gg.fillStyle = ink('#6a4a2a'); D.rect(gg, -0.07, 2.38, 0.14, 0.24, 0.04);
  gg.fillStyle = ink(C.blue); D.poly(gg, [[-0.36, 3.0], [0.36, 3.0], [0.46, 3.2], [0.52, 3.55], [0.4, 3.82], [0.08, 3.92], [-0.2, 3.86], [-0.42, 3.62], [-0.46, 3.25]]);
  gg.fillStyle = ink(C.blueD, 'print'); D.rect(gg, -0.36, 3.0, 0.72, 0.08);
  gg.fillStyle = ink(C.gold, 'print'); for (const [x, y] of [[-0.25, 3.3], [0, 3.3], [0.25, 3.3], [-0.14, 3.5], [0.12, 3.5], [0.32, 3.5], [-0.25, 3.68], [0.02, 3.7], [0.26, 3.72]]) D.ell(gg, x, y, 0.045, 0.045);
  gg.fillStyle = ink(C.gold); D.poly(gg, [[-0.05, 3.06], [0.05, 3.06], [0.07, 3.24], [0, 3.3], [-0.07, 3.24]]);   // the cobra
  face(gg, ink, 2.86, { mouth: 'flat' });
}
const pharaoh = () => figure('Pharao', pharaohBody, { w: 2.0, h: 4.0, side: C.blue });

// a museum visitor today: yellow raincoat, jeans, a ponytail, pointing at the papyrus
function visitorBody(gg, ink) {
  gg.fillStyle = ink('#f4f0ea'); D.rect(gg, -0.36, 0, 0.3, 0.14, 0.06); D.rect(gg, 0.06, 0, 0.3, 0.14, 0.06);
  gg.fillStyle = ink('#3f5f8a'); D.rect(gg, -0.3, 0.12, 0.24, 0.9, 0.06); D.rect(gg, 0.06, 0.12, 0.24, 0.9, 0.06);
  gg.fillStyle = ink('#5a3a26'); D.ell(gg, 0.3, 2.78, 0.16, 0.36);                      // ponytail
  gg.fillStyle = ink('#e8b83a'); D.poly(gg, [[-0.52, 0.86], [0.52, 0.86], [0.46, 2.46], [-0.46, 2.46]]);
  gg.fillStyle = ink('#c89a2a', 'print'); D.rect(gg, -0.02, 0.9, 0.04, 1.5); for (const y of [1.3, 1.7, 2.1]) D.ell(gg, 0.1, y, 0.03, 0.03);
  gg.fillStyle = ink('#e8b83a'); D.rect(gg, -0.68, 1.3, 0.2, 1.1, 0.08); D.poly(gg, [[0.4, 2.42], [0.58, 2.34], [0.98, 3.1], [0.82, 3.18]]);
  gg.fillStyle = ink('#e8c4a0'); D.ell(gg, -0.58, 1.28, 0.1, 0.1); D.ell(gg, 0.92, 3.18, 0.1, 0.1); D.rect(gg, 0.9, 3.18, 0.05, 0.16);
  gg.fillStyle = ink('#e8c4a0'); D.rect(gg, -0.09, 2.44, 0.18, 0.14); D.ell(gg, 0, 2.8, 0.27, 0.32);
  gg.fillStyle = ink('#5a3a26'); D.ell(gg, 0, 3.02, 0.29, 0.14); D.rect(gg, -0.29, 2.72, 0.08, 0.3, 0.03);
  gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -0.1, 2.8, 0.04, 0.05); D.ell(gg, 0.1, 2.8, 0.04, 0.05);
  gg.fillStyle = ink('#9a4a32', 'print'); D.ell(gg, 0, 2.62, 0.06, 0.04);
}
const visitor = () => figure('Besucherin', visitorBody, { w: 2.2, h: 3.4, side: '#e8b83a' });

// ---------------------------------------------------------------- staging helpers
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
const sign = (lines, o, x, z, yaw = 0, po = {}) => { const [p, pa] = signCard(lines, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
// a round cream placard on a paper stick with one big printed sign
const discPts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + 0.3); D.ell(g, 0, lift + r, r, r); }, { w: 2 * r + 0.2, h: lift + 2 * r + 0.1, name });
const discPaint = (ch, r, lift, col, bg = '#f6efe0') => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, bg, { lip: 1, shadow: 1 });
  P.draw((g) => { g.save(); g.translate(0, lift + r); g.scale(1, -1); g.font = `900 ${r * 1.55}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(ch, 0, r * 0.1); g.restore(); });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
const disc = (ch, r, lift, col, x, z, yaw = 0, o = {}) => piece(discPts(r, lift, 'disc ' + ch), discPaint(ch, r, lift, col), x, z, yaw, { res: 1.3, ...o });

// ---------------------------------------------------------------- props
const hiero = (g, x0, y0, cols, rows, s = 0.22, seed = 5) => {   // simple hieroglyph rows: birds, eyes, water, ankh, reed, loaf
  const rr = P2.rng(seed);
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    const x = x0 + i * s * 1.35, y = y0 - j * s * 1.5, k = Math.floor(rr() * 6);
    if (k === 0) { g.beginPath(); g.ellipse(x, y + s * 0.3, s * 0.32, s * 0.22, 0, 0, 7); g.fill(); g.fillRect(x + s * 0.2, y + s * 0.4, s * 0.25, s * 0.12); g.fillRect(x - s * 0.1, y, s * 0.08, s * 0.15); }
    else if (k === 1) { g.beginPath(); g.ellipse(x, y + s * 0.3, s * 0.4, s * 0.16, 0, 0, 7); g.fill(); }
    else if (k === 2) { for (let q = 0; q < 3; q++) g.fillRect(x - s * 0.4 + q * s * 0.28, y + s * (0.2 + (q % 2) * 0.1), s * 0.22, s * 0.09); }
    else if (k === 3) { g.fillRect(x - s * 0.05, y, s * 0.1, s * 0.45); g.fillRect(x - s * 0.25, y + s * 0.4, s * 0.5, s * 0.08); g.beginPath(); g.ellipse(x, y + s * 0.6, s * 0.13, s * 0.17, 0, 0, 7); g.fill(); }
    else if (k === 4) { g.fillRect(x - s * 0.04, y, s * 0.08, s * 0.7); g.beginPath(); g.ellipse(x + s * 0.08, y + s * 0.6, s * 0.12, s * 0.06, 0.6, 0, 7); g.fill(); }
    else { g.beginPath(); g.arc(x, y + s * 0.05, s * 0.3, 0, Math.PI); g.fill(); }
  }
};
// the papyrus sheet: fibrous yellow sheet with rows of signs (black and a red heading)
const papyrusPrint = (P, x0, y0, w, h, seed = 9) => {
  P.layer((g) => { g.fillRect(x0, y0, w, h); }, C.parch, { lip: 1, shadow: 1 });
  P.layer((g) => { for (let x = x0 + 0.15; x < x0 + w; x += 0.32) g.fillRect(x, y0 + 0.04, 0.025, h - 0.08); for (let y = y0 + 0.15; y < y0 + h; y += 0.32) g.fillRect(x0 + 0.04, y, w - 0.08, 0.02); }, '#d8c48a', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { hiero(g, x0 + 0.3, y0 + h - 0.42, Math.floor((w - 0.4) / 0.3), 1, 0.22, seed + 1); }, C.red, { lip: 0, shadow: 0.2, shade: 0 });
  P.layer((g) => { hiero(g, x0 + 0.3, y0 + h - 0.8, Math.floor((w - 0.4) / 0.3), Math.max(1, Math.floor((h - 0.9) / 0.33)), 0.22, seed); }, '#2a1e16', { lip: 0, shadow: 0.2, shade: 0 });
};
const papyrusPts = (w, h, post, name) => P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, post + 0.2); D.rect(g, -w / 2, post, w, h, 0.03); D.ell(g, -w / 2, post + h / 2, 0.16, h / 2); D.ell(g, w / 2, post + h / 2, 0.16, h / 2); }, { w: w + 0.5, h: post + h + 0.1, name });
const papyrusPaint = (w, h, post, seed = 9) => (P) => { plain('#8a6440')(P);
  P.layer((g) => { g.beginPath(); g.ellipse(-w / 2, post + h / 2, 0.16, h / 2, 0, 0, 7); g.ellipse(w / 2, post + h / 2, 0.16, h / 2, 0, 0, 7); g.fill(); }, '#c8b07a', { lip: 1, shadow: 1 });
  papyrusPrint(P, -w / 2, post, w, h, seed); };
// placard pole held by a raised fist: the "Streik!" sign
const placard = (x, z, yaw = 0) => sign(['Streik!'], { w: 2.9, h: 1.25, post: 3.62, size: 0.74, col: '#f6efe0', ink: C.red, accent: C.red }, x, z, yaw);
// grain: a sack, a full basket, an empty basket
const sackPiece = (k = 0) => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.sack); D.ell(gg, 0, 0.74, 0.66, 0.74); D.rect(gg, -0.2, 1.3, 0.4, 0.32, 0.06);
  gg.fillStyle = ink(C.grain); D.ell(gg, 0, 1.7, 0.36, 0.16);
  gg.fillStyle = ink('#7a5634'); D.rect(gg, -0.24, 1.36, 0.48, 0.1, 0.03);
  gg.fillStyle = ink(C.sackD, 'print'); D.rect(gg, -0.5, 0.5, 1.0, 0.04); D.rect(gg, -0.56, 0.9, 1.12, 0.04);
  gg.fillStyle = ink(['#8a5a2a', C.red, C.blue][k % 3], 'print'); D.rect(gg, -0.04, 0.55, 0.08, 0.42); for (let q = 0; q < 3; q++) { D.ell(gg, -0.1, 0.65 + q * 0.12, 0.08, 0.04); D.ell(gg, 0.1, 0.65 + q * 0.12, 0.08, 0.04); }
  gg.fillStyle = ink('#f2d27a', 'print'); for (const [x, y] of [[-0.15, 1.72], [0.1, 1.76], [0.2, 1.68], [-0.05, 1.8]]) D.ell(gg, x, y, 0.05, 0.03);
}, { w: 1.5, h: 1.95, name: 'sack ' + k });
const basketPiece = (full = true) => P2.drawnPiece((gg, ink) => {
  if (full) { gg.fillStyle = ink(C.grain); D.ell(gg, 0, 1.0, 0.72, 0.42); gg.fillStyle = ink('#f2d27a', 'print'); for (let k = 0; k < 14; k++) D.ell(gg, -0.5 + (k % 7) * 0.17, 1.02 + Math.floor(k / 7) * 0.16, 0.05, 0.03); }
  else { gg.fillStyle = ink('#c9a060'); D.ell(gg, 0, 1.05, 0.82, 0.42); gg.fillStyle = ink('#2a1a0e'); D.ell(gg, 0, 1.06, 0.68, 0.32); gg.fillStyle = ink('#4a3220', 'print'); D.ell(gg, 0, 0.98, 0.5, 0.16); }
  gg.fillStyle = ink('#c9a060'); D.poly(gg, [[-0.78, 1.0], [0.78, 1.0], [0.58, 0.04], [-0.58, 0.04]]);
  gg.fillStyle = ink('#9a7440', 'print'); for (let y = 0.18; y < 0.95; y += 0.17) D.rect(gg, -0.7 + (1.0 - y) * 0.2, y, 1.4 - (1.0 - y) * 0.4, 0.05);
  for (let x = -0.5; x <= 0.5; x += 0.25) D.rect(gg, x * (1 - 0.1), 0.06, 0.04, 0.92);
  gg.fillStyle = ink('#9a7440'); D.rect(gg, -0.82, 0.92, 1.64, 0.12, 0.05);
}, { w: 1.9, h: full ? 1.5 : 1.55, name: full ? 'korb voll' : 'korb leer' });
// the coin that does not exist yet: a gold coin, crossed out in red
const coinPts = discPts(0.85, 3.9, 'geld');
const coinPaint = (P) => { plain('#7a5a36')(P); const cy = 3.9 + 0.85;
  P.layer((g) => { g.beginPath(); g.arc(0, cy, 0.85, 0, 7); g.fill(); }, C.cream, { lip: 1, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.arc(0, cy, 0.56, 0, 7); g.fill(); }, C.gold, { lip: 0.8, shadow: 0.8 });
  P.layer((g) => { g.lineWidth = 0.07; g.beginPath(); g.arc(0, cy, 0.42, 0, 7); g.stroke(); g.fillRect(-0.06, cy - 0.25, 0.12, 0.5); g.fillRect(-0.2, cy + 0.08, 0.4, 0.08); }, C.goldD, { lip: 0.2 });
  P.layer((g) => { g.save(); g.translate(0, cy); g.rotate(0.78); g.fillRect(-0.78, -0.1, 1.56, 0.2); g.rotate(-1.56); g.fillRect(-0.78, -0.1, 1.56, 0.2); g.restore(); }, '#d23a30', { lip: 0.6, shadow: 0.6 });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// the tools laid down: wooden mallet and copper chisel on a block of stone
const toolsPiece = (flip = 1) => P2.drawnPiece((gg, ink) => {
  // put down in front of them: a wooden mallet (T-shaped, so it reads as a hammer) and a copper chisel leaning on it
  gg.save(); gg.scale(flip, 1);
  gg.fillStyle = ink(C.stoneD); D.rect(gg, -0.8, 0, 1.45, 0.16, 0.05);
  gg.save(); gg.translate(-0.25, 0.1); gg.rotate(0.45);
  gg.fillStyle = ink(C.woodD); D.rect(gg, -0.08, 0, 0.16, 0.85, 0.05);
  gg.fillStyle = ink('#8a5a30'); D.rect(gg, -0.48, 0.78, 0.96, 0.42, 0.12);
  gg.fillStyle = ink('#5a3a1e', 'print'); for (const x of [-0.3, 0.0, 0.3]) D.rect(gg, x - 0.025, 0.82, 0.05, 0.34);
  gg.restore();
  gg.save(); gg.translate(0.35, 0.1); gg.rotate(-0.25);
  gg.fillStyle = ink('#e08a3a'); D.poly(gg, [[-0.09, 0.0], [0.09, 0.0], [0.08, 0.7], [-0.08, 0.7]]);
  gg.fillStyle = ink('#3a2616'); D.rect(gg, -0.1, 0.6, 0.2, 0.42, 0.07);
  gg.restore(); gg.restore();
}, { w: 2.6, h: 1.5, name: 'werkzeug' });
// the speech bubble on a stick
const BUB = { w: 4.4, h: 2.0, post: 3.2 };
const bubblePts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, BUB.post + 0.4); D.ell(g, 0, BUB.post + BUB.h / 2, BUB.w / 2, BUB.h / 2); D.poly(g, [[-0.9, BUB.post + 0.4], [-0.2, BUB.post + 0.3], [-1.2, BUB.post - 0.35]]); }, { w: BUB.w + 0.2, h: BUB.post + BUB.h + 0.1, name: 'sprechblase' });
const bubblePaint = (P) => { plain('#8a6440')(P);
  P.layer((g) => { g.beginPath(); g.ellipse(0, BUB.post + BUB.h / 2, BUB.w / 2 - 0.06, BUB.h / 2 - 0.06, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(-0.85, BUB.post + 0.45); g.lineTo(-0.25, BUB.post + 0.35); g.lineTo(-1.12, BUB.post - 0.27); g.fill(); }, '#fbf6ea', { lip: 1, shadow: 1 });
  const H2 = BUB.post + BUB.h + 0.1;
  lettered('Wir haben', { size: 0.62, y: (BUB.post + BUB.h * 0.68) / H2, col: C.ink, maxW: 3.2 / (BUB.w + 0.2) })(P);
  lettered('Hunger!', { size: 0.78, y: (BUB.post + BUB.h * 0.32) / H2, col: C.red, maxW: 3.0 / (BUB.w + 0.2) })(P); };
// a torch on a pole (glows at night)
const torchPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 4.0); D.rect(g, -0.16, 3.7, 0.32, 0.4, 0.05); D.ell(g, 0, 4.42, 0.26, 0.42); }, { w: 0.7, h: 4.9, name: 'fackel' });
const torchPaint = (P) => { plain(C.woodD)(P);
  P.layer((g) => { g.fillRect(-0.16, 3.7, 0.32, 0.4); }, '#8a6a3a', { lip: 0.5 });
  P.layer((g) => { g.beginPath(); g.ellipse(0, 4.42, 0.26, 0.42, 0, 0, 7); g.fill(); }, '#f2902a', { lip: 0.4 });
  P.layer((g) => { g.beginPath(); g.ellipse(0, 4.36, 0.15, 0.27, 0, 0, 7); g.fill(); }, '#ffe27a', { lip: 0.2 });
  P.glow((g) => { g.globalAlpha = 0.45; g.beginPath(); g.ellipse(0, 4.38, 0.16, 0.28, 0, 0, 7); g.fill(); }); };
// the moon on a tall stick
const moonPts = discPts(0.95, 5.6, 'mond');
const moonPaint = (P) => { plain('#6a5a46')(P); const cy = 5.6 + 0.95;
  P.layer((g) => { g.beginPath(); g.arc(0, cy, 0.95, 0, 7); g.fill(); }, '#f6e49a', { lip: 1, shadow: 1 });
  P.layer((g) => { for (const [x, y, r] of [[-0.3, 0.25, 0.2], [0.32, -0.1, 0.16], [-0.05, -0.42, 0.13], [0.15, 0.45, 0.09]]) { g.beginPath(); g.arc(x, cy + y, r, 0, 7); g.fill(); } }, '#e8d07a', { lip: 0.3 });
  P.glow((g) => { g.globalAlpha = 0.5; g.beginPath(); g.arc(0, cy, 0.95, 0, 7); g.fill(); }); };

// ---------------------------------------------------------------- world pieces (stand before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
const flatCard = (pts, paint, x, z, o = {}) => add(H.popup(pts, paint, { x, z, yaw: 0, res: 0.8, ...o }));
// a pyramid: lit left face, shaded right face, stone courses, a gold cap
const pyramid = (x, z, w, h, o = {}) => flatCard(P2.fromDrawing((g) => { D.poly(g, [[-w / 2, 0], [w / 2, 0], [0, h]]); }, { w: w + 0.2, h: h + 0.1, name: 'pyramide' }), (P) => {
  P.gradient('#ecd092', '#d8b06a', 0.5); P.felt(0.5);
  P.layer((g) => { D.poly(g, [[0, h], [w / 2, 0], [w * 0.12, 0]]); }, '#c8964e', { lip: 0.3, shadow: 0 });
  P.layer((g) => { for (let y = h * 0.08; y < h * 0.9; y += h * 0.075) { const half = (1 - y / h) * w / 2; g.fillRect(-half, y, 2 * half, h * 0.012); } }, '#b08048', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { D.poly(g, [[0, h], [w * 0.07, h * 0.86], [-w * 0.07, h * 0.86]]); }, C.gold, { lip: 0.6 }); }, x, z, o);
// dunes / cliffs: nested curved sails
const ridgePts = (w, h, seed, peak = 0, name = 'duene') => { const rr = P2.rng(seed); const n = 14; const top = [];
  for (let i = 0; i <= n; i++) { const u = i / n; const x = -w / 2 + w * u; let y = h * (0.62 + 0.25 * Math.sin(u * Math.PI * 1.6 + seed) + 0.12 * rr());
    if (peak) y += peak * Math.max(0, 1 - Math.abs(u - 0.5) * 3.2); top.push([x, Math.max(0.4, y)]); }
  return P2.fromDrawing((g) => { D.poly(g, [[-w / 2, 0], ...top, [w / 2, 0]]); }, { w: w + 0.2, h: h * 1.1 + peak + 0.2, name }); };
const rockPaint = (col, strata = true) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.12), 0.4); P.felt(0.6);
  if (strata) P.layer((g) => { const { box } = P; for (let y = box.y0 + 0.6; y < box.y0 + box.h; y += 0.75) g.fillRect(box.x0, y, box.w, 0.08); }, P2.shade(col, -0.22), { lip: 0, shadow: 0, shade: 0 });
  P.marks('dot', { color: P2.shade(col, -0.35), alpha: 0.3, size: 0.09, density: 0.35 }); P.innerShade(P2.shade(col, -0.55), { alpha: 0.3, blurPx: 10 }); };
// a palm: segmented trunk, a crown of broad leaves, dates
const palmPiece = (h = 5.5, lean = 0.3) => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink('#8a6a44'); D.poly(gg, [[-0.2, 0], [0.2, 0], [lean + 0.12, h], [lean - 0.12, h]]);
  gg.fillStyle = ink('#6a4a2e', 'print'); for (let y = 0.3; y < h - 0.2; y += 0.32) { const x = lean * y / h; D.rect(gg, x - 0.18, y, 0.36, 0.06); }
  const cx = lean, cy = h + 0.1;
  for (const [a, L, c] of [[2.7, 1.9, '#4f7a3a'], [0.45, 1.9, '#4f7a3a'], [2.2, 2.0, '#6f9a45'], [0.95, 2.0, '#6f9a45'], [1.57, 1.4, '#5f8a3f'], [3.05, 1.5, '#5f8a3f'], [0.1, 1.5, '#5f8a3f']]) {
    gg.fillStyle = ink(c); gg.save(); gg.translate(cx, cy); gg.rotate(a); gg.beginPath(); gg.ellipse(L * 0.5, 0, L * 0.55, 0.28, 0, 0, 7); gg.fill(); gg.restore(); }
  gg.fillStyle = ink('#3f6a2f', 'print'); for (const a of [2.7, 0.45, 2.2, 0.95]) { gg.save(); gg.translate(cx, cy); gg.rotate(a); gg.fillRect(0.1, -0.02, 1.6, 0.04); gg.restore(); }
  gg.fillStyle = ink('#a8502a'); for (const [x, y] of [[-0.15, -0.25], [0.12, -0.3], [0, -0.42], [0.25, -0.18]]) D.ell(gg, cx + x, cy + y, 0.09, 0.09);
}, { w: 5.2, h: h + 2.2, name: 'palme' });
const palm = (x, z, h, lean) => { const p = palmPiece(h, lean); return add(H.popup(p[0], p[1], { x, z, yaw: 0, res: 0.9 })); };
// a papyrus plant: green stems with starburst umbels
const papyrusPlant = (h = 3.6, n = 5, seed = 3) => P2.drawnPiece((gg, ink) => {
  const rr = P2.rng(seed);
  const tops = []; for (let i = 0; i < n; i++) { const u = (i + 0.5) / n; tops.push([(u - 0.5) * 2.2, h * (0.75 + 0.25 * rr())]); }
  // a dark reed bed up to the umbels (one card outline: thin cut stems would turn into pale cut edges), stems printed on it
  gg.fillStyle = ink('#3f6a2a'); D.poly(gg, [[-1.05, 0], [1.05, 0], ...tops.slice().reverse().map(([x, y]) => [x * 1.02, y - 0.2])]);
  gg.fillStyle = ink('#355c24', 'print'); for (let k = 0; k < 7; k++) D.poly(gg, [[-0.95 + k * 0.3, 0], [-0.8 + k * 0.3, 0], [-0.9 + k * 0.3 + 0.1 * Math.sin(k), h * 0.45]]);
  for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, bx = -0.6 + 1.2 * u, [tx, ty] = tops[i];
    gg.fillStyle = ink(i % 2 ? '#7aa04a' : '#8ab05a', 'print'); D.poly(gg, [[bx - 0.07, 0], [bx + 0.07, 0], [tx + 0.06, ty], [tx - 0.06, ty]]); }
  for (let i = 0; i < n; i++) { const [tx, ty] = tops[i];
    gg.fillStyle = ink(i % 2 ? '#9ab85a' : '#86a84e'); for (let k = 0; k < 9; k++) { const a = Math.PI * (0.02 + 0.96 * k / 8); gg.save(); gg.translate(tx, ty); gg.rotate(a); gg.beginPath(); gg.ellipse(0.4, 0, 0.42, 0.11, 0, 0, 7); gg.fill(); gg.restore(); }
    gg.fillStyle = ink('#c8b84a', 'print'); D.ell(gg, tx, ty + 0.04, 0.08, 0.06); }
}, { w: 3.6, h: h + 0.9, name: 'papyrus' });
const plantAt = (x, z, h, n, seed, o = {}) => { const p = papyrusPlant(h, n, seed); return add(H.popup(p[0], p[1], { x, z, yaw: 0, res: 0.9, ...o })); };
// clay water jars
const jarPiece = (k = 0) => P2.drawnPiece((gg, ink) => {
  const c = ['#b5653e', '#c27a4a', '#a8583a'][k % 3];
  gg.fillStyle = ink(c); D.ell(gg, 0, 0.62, 0.46, 0.58); D.rect(gg, -0.2, 1.05, 0.4, 0.3, 0.05); D.rect(gg, -0.28, 1.3, 0.56, 0.12, 0.04);
  gg.fillStyle = ink(P2.shade(c, -0.25), 'print'); D.rect(gg, -0.4, 0.78, 0.8, 0.07); for (let q = 0; q < 4; q++) D.ell(gg, -0.27 + q * 0.18, 0.6, 0.04, 0.04);
}, { w: 1.1, h: 1.5, name: 'krug' });
const jar = (x, z, k, s = 1) => { const p = jarPiece(k); return add(H.popup(p[0], p[1], { x, z, yaw: 0, scale: s, res: 1.0 })); };

// ---- Y: the pyramids in the desert
pyramid(Y.x + 1.5, Y.z - 12.5, 15, 10.5); pyramid(Y.x - 7.0, Y.z - 10.0, 9, 6.2); pyramid(Y.x + 9.5, Y.z - 9.0, 7.5, 5.0);
flatCard(ridgePts(30, 1.8, 2), rockPaint('#e2c488', false), Y.x, Y.z - 6.4);
flatCard(ridgePts(28, 1.2, 5), rockPaint('#d8b77a', false), Y.x + 1, Y.z - 4.8);
palm(Y.x - 5.2, Y.z - 3.2, 5.0, 0.35); palm(Y.x - 6.4, Y.z - 2.2, 4.0, -0.3); palm(Y.x + 5.6, Y.z - 3.4, 5.4, -0.35);
// ---- V: the workers' village between the cliffs, the tomb up in the rock
flatCard(ridgePts(32, 7.5, 7, 3.5, 'fels hinten'), rockPaint(C.cliffL), Vl.x, Vl.z - 13.5, { res: 0.7 });
flatCard(ridgePts(30, 5.4, 11, 0, 'fels mitte'), rockPaint(C.cliff), Vl.x - 1, Vl.z - 10.5, { res: 0.7 });
flatCard(ridgePts(30, 2.6, 13, 0, 'fels vorn'), rockPaint(C.cliffD), Vl.x + 1, Vl.z - 8.2, { res: 0.7 });
const houseFront = (w, wh, col, k) => (P) => { plain(col)(P); P.felt(0.5);
  P.layer((g) => { for (let y = 0.35; y < wh - 0.3; y += 0.38) for (let x = -w / 2 + ((Math.round(y * 2.6) % 2) ? 0.3 : 0); x < w / 2 - 0.2; x += 0.7) g.fillRect(x, y, 0.62, 0.035); }, P2.shade(col, -0.12), { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.fillRect(-w / 2, wh - 0.32, w, 0.32); g.fillRect(-w / 2, 0, w, 0.3); }, P2.shade(col, -0.18), { lip: 0.5 });
  const dx = k % 2 ? -w * 0.22 : w * 0.2;
  P.layer((g) => { g.fillRect(dx - 0.5, 0, 1.0, 1.9); }, C.blue, { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { g.fillRect(dx - 0.38, 0, 0.76, 1.74); for (const x of [-dx * 0.9 - 0.25, dx * 0.15 + (k % 2 ? 0.9 : -1.2)]) g.fillRect(x, wh - 1.25, 0.5, 0.42); }, '#3a2616', { lip: 0.9, shadow: 1 });
  P.glow((g) => { g.globalAlpha = 0.9; for (const x of [-dx * 0.9 - 0.25, dx * 0.15 + (k % 2 ? 0.9 : -1.2)]) g.fillRect(x + 0.05, wh - 1.2, 0.4, 0.32); g.globalAlpha = 0.6; g.fillRect(dx - 0.3, 0.05, 0.6, 1.6); }); };
const HOUSES = [];
for (const [x, z, w, wh, col, k] of [[-8.6, -4.6, 4.0, 3.6, C.mud, 0], [-4.4, -5.2, 3.6, 4.1, C.mudL, 1], [5.4, -5.0, 3.8, 3.8, C.mudL, 2], [9.4, -4.4, 3.8, 3.4, C.mud, 3]]) {
  const hd = add(H.popup(null, null, { node: boxFold({ w, d: 3.2, wallH: wh, roofH: 0.12, overhang: 0.18, paper: H.paper, seed: 60 + k * 5, print: H.cardOpts(Vl.x + x, Vl.z + z), paints: {
    front: houseFront(w, wh, col, k), gable: plain(P2.shade(col, -0.06)), roof: plain('#b08a5a') } }), height: 5, x: Vl.x + x, z: Vl.z + z, yaw: 0, self: false }));
  HOUSES.push(hd);
}
for (const [x, z, k, s] of [[-6.0, -2.6, 0, 1], [-5.3, -2.3, 1, 0.8], [3.2, -2.8, 2, 0.9], [7.2, -2.2, 0, 1.05], [7.9, -1.9, 1, 0.8]]) jar(Vl.x + x, Vl.z + z, k, s);
palm(Vl.x - 10.4, Vl.z - 2.0, 5.0, 0.3); palm(Vl.x + 11.2, Vl.z - 2.4, 4.6, -0.3);
// the bread oven
const ovenP = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink('#b8784a'); gg.beginPath(); gg.ellipse(0, 0, 0.9, 1.15, 0, 0, Math.PI); gg.fill(); gg.fillStyle = ink('#3a2616'); D.ell(gg, 0, 0.45, 0.32, 0.32); gg.fillStyle = ink('#f2902a', 'print'); D.ell(gg, 0, 0.32, 0.18, 0.1); }, { w: 2.0, h: 1.3, name: 'ofen' });
add(H.popup(ovenP[0], ovenP[1], { x: Vl.x - 3.0, z: Vl.z - 2.6, yaw: 0 }));
// ---- P: the throne room: painted wall with the winged sun, the throne, two feather fans
const throneWallPts = P2.fromDrawing((g) => { D.rect(g, -10, 0, 20, 8.6); }, { w: 20.2, h: 8.7, name: 'thronsaal' });
flatCard(throneWallPts, (P) => { plain('#e6cc98')(P); P.felt(0.5);
  P.layer((g) => { g.fillRect(-10, 0, 20, 1.1); }, '#8a5a3a', { lip: 0.6 });
  P.layer((g) => { g.fillRect(-10, 7.4, 20, 1.2); }, C.blueD, { lip: 0.5, shadow: 1 });
  P.layer((g) => { for (let x = -9.6; x < 10; x += 0.8) { g.beginPath(); for (let a = 0; a < 5; a++) { const r = a % 2 ? 0.06 : 0.14, an = a * Math.PI * 0.4 - Math.PI / 2; g.lineTo(x + Math.cos(an) * r * 1.2, 8.0 + Math.sin(an) * r * 1.2); } g.fill(); } }, C.gold, { lip: 0.2 });
  P.layer((g) => { for (const x of [-7.6, -4.6, 4.6, 7.6]) { g.fillRect(x - 0.45, 1.1, 0.9, 5.6); g.beginPath(); g.moveTo(x - 0.9, 6.7); g.lineTo(x + 0.9, 6.7); g.lineTo(x + 0.45, 6.2); g.lineTo(x - 0.45, 6.2); g.fill(); g.fillRect(x - 0.8, 6.7, 1.6, 0.25); } }, '#5f9a8a', { lip: 0.7, shadow: 1 });
  P.layer((g) => { for (const x of [-7.6, -4.6, 4.6, 7.6]) for (const y of [2.0, 3.6, 5.2]) g.fillRect(x - 0.45, y, 0.9, 0.18); }, C.red, { lip: 0.3 });
  P.layer((g) => { g.beginPath(); g.arc(0, 6.3, 0.62, 0, 7); g.fill(); }, C.red, { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 0.55, 6.55); g.quadraticCurveTo(s * 2.0, 6.9, s * 3.4, 6.5); g.lineTo(s * 3.2, 6.15); g.quadraticCurveTo(s * 2.0, 6.3, s * 0.6, 6.05); g.fill(); } }, C.blue, { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { for (const s of [-1, 1]) for (let k = 0; k < 5; k++) g.fillRect(s * (0.9 + k * 0.5) - 0.04, 6.1, 0.08, 0.38); }, C.gold, { lip: 0.2 });
  P.layer((g) => { hiero(g, -2.4, 4.9, 12, 1, 0.3, 21); hiero(g, -2.4, 4.3, 12, 1, 0.3, 22); }, '#5a3a20', { lip: 0, shadow: 0.2, shade: 0 }); },
  P.x, P.z - 4.6, { res: 0.9 });
const throneP = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.gold); D.rect(gg, -1.1, 0, 0.24, 1.4, 0.05); D.rect(gg, 0.86, 0, 0.24, 1.4, 0.05);
  gg.fillStyle = ink(C.goldD, 'print'); D.ell(gg, -0.98, 0.1, 0.18, 0.08); D.ell(gg, 0.98, 0.1, 0.18, 0.08);
  gg.fillStyle = ink(C.gold); D.rect(gg, -1.2, 1.25, 2.4, 0.3, 0.06); D.rect(gg, -0.95, 1.5, 1.9, 1.55, 0.12);
  gg.fillStyle = ink(C.blue); D.rect(gg, -0.8, 1.6, 1.6, 1.32, 0.06);
  gg.fillStyle = ink(C.gold, 'print'); for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) if ((i + j) % 2) D.rect(gg, -0.8 + i * 0.4, 1.6 + j * 0.44, 0.4, 0.44);
  gg.fillStyle = ink(C.gold); for (const s of [-1, 1]) { D.rect(gg, s > 0 ? 1.0 : -1.38, 1.25, 0.38, 0.6, 0.08); D.ell(gg, s * 1.2, 1.95, 0.22, 0.2); }
  gg.fillStyle = ink(C.goldD, 'print'); for (const s of [-1, 1]) { D.ell(gg, s * 1.24, 1.98, 0.05, 0.05); }
}, { w: 3.0, h: 3.2, name: 'thron' });
const fanP = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.gold); D.rect(gg, -0.07, 0, 0.14, 4.0, 0.03);
  for (let k = 0; k < 9; k++) { const a = Math.PI * (0.08 + 0.84 * k / 8); gg.fillStyle = ink(k % 2 ? '#f4efe4' : C.blue); gg.save(); gg.translate(0, 4.0); gg.rotate(a); gg.beginPath(); gg.ellipse(0.62, 0, 0.66, 0.17, 0, 0, 7); gg.fill(); gg.restore(); }
  gg.fillStyle = ink(C.gold); D.ell(gg, 0, 4.0, 0.22, 0.16);
}, { w: 2.8, h: 5.4, name: 'faecher' });
add(H.popup(throneP[0], throneP[1], { x: P.x, z: P.z - 0.95, yaw: 0, res: 1.2 }));
for (const s of [-1, 1]) add(H.popup(fanP[0], fanP[1], { x: P.x + s * 2.3, z: P.z - 1.6, yaw: 0, res: 1.1 }));
for (const s of [-1, 1]) { jar(P.x + s * 5.8, P.z - 2.2, 1, 1.2); palm(P.x + s * 7.4, P.z - 2.8, 4.4, -s * 0.25); }
// ---- T: the temple: pylon with flags, a row of painted columns
const pylonPts = P2.fromDrawing((g) => { for (const s of [-1, 1]) D.poly(g, [[s * 1.6, 0], [s * 9.0, 0], [s * 8.2, 10.0], [s * 2.2, 10.0]]); D.rect(g, -1.8, 0, 3.6, 7.6); }, { w: 18.2, h: 10.2, name: 'pylon' });
flatCard(pylonPts, (P) => { plain('#e2c690')(P); P.felt(0.5);
  P.layer((g) => { for (const s of [-1, 1]) D.poly(g, [[s * 2.15, 9.4], [s * 8.25, 9.4], [s * 8.2, 10.0], [s * 2.2, 10.0]]); g.fillRect(-1.8, 7.0, 3.6, 0.6); }, C.blue, { lip: 0.5, shadow: 0.8 });
  P.layer((g) => { for (const s of [-1, 1]) for (let x = 2.3; x < 8.1; x += 0.5) g.fillRect(s * x - 0.1, 9.45, 0.2, 0.5); for (let x = -1.6; x < 1.7; x += 0.5) g.fillRect(x - 0.1, 7.05, 0.2, 0.5); }, C.red, { lip: 0.2 });
  P.layer((g) => { g.fillRect(-1.1, 0, 2.2, 5.6); }, '#3a2616', { lip: 0.9, shadow: 1 });
  P.layer((g) => { for (const s of [-1, 1]) { const cx = s * 5.4; g.beginPath(); g.ellipse(cx, 6.6, 0.42, 0.5, 0, 0, 7); g.fill(); g.fillRect(cx - 0.55, 2.4, 1.1, 3.8); g.fillRect(cx - 0.4, 1.0, 0.3, 1.5); g.fillRect(cx + 0.1, 1.0, 0.3, 1.5);
    g.fillRect(cx + s * 0.5, 5.0, s * 1.4, 0.3); } }, '#a8583a', { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { for (const s of [-1, 1]) { const cx = s * 5.4; g.beginPath(); g.moveTo(cx - 0.42, 6.9); g.lineTo(cx + 0.42, 6.9); g.lineTo(cx + 0.3, 7.7); g.lineTo(cx - 0.3, 7.7); g.fill(); } }, C.blue, { lip: 0.4 });
  P.layer((g) => { for (const s of [-1, 1]) { hiero(g, s * 3.0 - 0.6, 8.4, 3, 6, 0.28, 30 + s); hiero(g, s * 7.6 - 0.4, 8.0, 2, 5, 0.26, 40 + s); } }, '#6a4024', { lip: 0, shadow: 0.2, shade: 0 });
  P.layer((g) => { g.beginPath(); g.arc(0, 6.4, 0.42, 0, 7); g.fill(); for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 0.4, 6.55); g.quadraticCurveTo(s * 1.1, 6.8, s * 1.7, 6.45); g.lineTo(s * 1.6, 6.2); g.lineTo(s * 0.4, 6.25); g.fill(); } }, C.gold, { lip: 0.4 }); },
  T.x, T.z - 8.0, { res: 0.8 });
const flagP = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(C.woodD); D.rect(gg, -0.08, 0, 0.16, 11.6); gg.fillStyle = ink(C.red); D.poly(gg, [[0.08, 11.4], [1.3, 11.0], [0.08, 10.5]]); gg.fillStyle = ink(C.blue); D.poly(gg, [[0.08, 10.6], [1.0, 10.3], [0.08, 9.95]]); }, { w: 2.8, h: 11.8, name: 'flagge' });
for (const x of [-3.0, 3.0, -7.4, 7.4]) add(H.popup(flagP[0], flagP[1], { x: T.x + x, z: T.z - 7.4, yaw: 0, res: 0.7 }));
const columnPiece = (k) => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink('#d8bc86'); D.rect(gg, -0.7, 0, 1.4, 0.3, 0.05); D.poly(gg, [[-0.55, 0.3], [0.55, 0.3], [0.5, 5.4], [-0.5, 5.4]]);
  gg.fillStyle = ink('#e6cc98'); D.poly(gg, [[-0.5, 5.3], [0.5, 5.3], [1.0, 6.3], [0.75, 6.55], [-0.75, 6.55], [-1.0, 6.3]]);
  gg.fillStyle = ink('#c8aa74'); D.rect(gg, -0.7, 6.5, 1.4, 0.4, 0.04);
  gg.fillStyle = ink(C.blue, 'print'); D.rect(gg, -0.5, 4.6, 1.0, 0.14); D.poly(gg, [[-0.85, 6.2], [0.85, 6.2], [0.6, 6.0], [-0.6, 6.0]]);
  gg.fillStyle = ink(C.red, 'print'); D.rect(gg, -0.5, 4.85, 1.0, 0.12); for (const x of [-0.6, -0.2, 0.2, 0.6]) D.poly(gg, [[x - 0.08, 5.5], [x + 0.08, 5.5], [x * 1.15, 6.25]]);
  gg.fillStyle = ink(C.green, 'print'); D.rect(gg, -0.5, 5.05, 1.0, 0.12); for (let y = 0.6; y < 4.4; y += 0.55) { D.rect(gg, -0.48, y, 0.06, 0.38); D.rect(gg, 0.42, y, 0.06, 0.38); }
  gg.fillStyle = ink('#7a4a2a', 'print'); D.rect(gg, -0.26, 2.0, 0.52, 1.7, 0.2);
  gg.fillStyle = ink('#e6cc98', 'print'); D.rect(gg, -0.2, 2.06, 0.4, 1.58, 0.16);
  gg.fillStyle = ink(C.red, 'print'); for (const y of [2.3, 2.75, 3.2]) D.ell(gg, 0, y, 0.11, 0.12);
}, { w: 2.2, h: 7.0, name: 'saeule ' + k });
for (const [i, x] of [-5.4, -1.8, 1.8, 5.4].entries()) { const c = columnPiece(i); add(H.popup(c[0], c[1], { x: T.x + x, z: T.z - 4.2, yaw: 0, res: 1.0 })); }
for (const s of [-1, 1]) jar(T.x + s * 7.6, T.z - 2.6, 2, 1.1);
// ---- S: the scribe at the river: the far bank, a boat, papyrus thickets on the near bank
flatCard(ridgePts(30, 1.6, 17, 0, 'ufer'), rockPaint('#9ab06a', false), S.x, S.z - 9.6, { res: 0.7 });
flatCard(ridgePts(30, 5.0, 19, 2.5, 'fels fern'), rockPaint(C.cliffL), S.x - 2, S.z - 12.5, { res: 0.6 });
palm(S.x - 7.5, S.z - 9.8, 4.0, 0.3); palm(S.x + 6.5, S.z - 9.9, 4.4, -0.3);
const boatP = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink('#a8784a'); D.poly(gg, [[-1.8, 0.55], [1.8, 0.55], [1.2, 0.05], [-1.2, 0.05]]); D.poly(gg, [[-1.8, 0.55], [-2.1, 0.95], [-1.6, 0.55]]); D.poly(gg, [[1.8, 0.55], [2.1, 0.95], [1.6, 0.55]]);
  gg.fillStyle = ink(C.woodD); D.rect(gg, -0.08, 0.4, 0.16, 2.7);
  gg.fillStyle = ink('#f4ecd8'); D.poly(gg, [[0.0, 3.0], [1.5, 0.9], [0.0, 0.9]]);
  gg.fillStyle = ink('#6a4a2e', 'print'); D.rect(gg, -1.6, 0.35, 3.2, 0.06);
}, { w: 4.4, h: 3.3, name: 'boot' });
add(H.popup(boatP[0], boatP[1], { x: S.x + 3.2, z: S.z - 6.6, yaw: 0, res: 0.9 }));
for (const [x, z, h, n, sd] of [[-7.0, -3.2, 4.2, 6, 1], [-4.2, -2.9, 3.4, 5, 2], [-1.6, -3.4, 4.6, 6, 3], [1.4, -3.0, 3.2, 4, 4], [4.4, -3.3, 4.4, 6, 5], [7.2, -2.8, 3.6, 5, 6]]) plantAt(S.x + x, S.z + z, h, n, sd);
for (const [x, z, k] of [[-4.6, -0.8, 0], [3.8, -1.0, 2]]) jar(S.x + x, S.z + z, k, 0.9);
// ---- M: the museum room: dark teal wall, a doorway to the next room, a rope barrier
const museumWallPts = P2.fromDrawing((g) => { D.rect(g, -10, 0, 20, 10.5); }, { w: 20.2, h: 10.6, name: 'museum' });
flatCard(museumWallPts, (P) => { plain(C.teal)(P); P.felt(0.4);
  P.layer((g) => { g.fillRect(-10, 0, 20, 1.0); }, '#3a4f54', { lip: 0.6 });
  P.layer((g) => { g.fillRect(-10, 9.2, 20, 0.18); g.fillRect(-10, 1.0, 20, 0.1); }, C.gold, { lip: 0.3 });
  P.layer((g) => { g.fillRect(6.0, 0, 2.6, 5.0); }, '#26343a', { lip: 0.9, shadow: 1 });
  P.layer((g) => { g.fillRect(6.3, 0, 2.0, 4.7); }, '#e8d8b4', { lip: 0.5 });
  P.layer((g) => { for (const [x, w, h] of [[-7.6, 1.6, 2.2], [-5.4, 1.2, 1.6]]) g.fillRect(x, 4.0, w, h); }, '#c8b07a', { lip: 0.8, shadow: 1 });
  P.layer((g) => { hiero(g, -7.4, 5.6, 4, 4, 0.22, 51); hiero(g, -5.25, 5.1, 3, 3, 0.2, 52); }, '#3a2616', { lip: 0, shadow: 0.1, shade: 0 }); },
  M.x, M.z - 4.4, { res: 0.9 });
const ropeP = P2.drawnPiece((gg, ink) => {
  for (const x of [-3.4, 3.4]) { gg.fillStyle = ink(C.gold); D.rect(gg, x - 0.08, 0, 0.16, 1.5); D.ell(gg, x, 1.55, 0.16, 0.14); D.ell(gg, x, 0.08, 0.3, 0.07); }
  gg.fillStyle = ink('#a82a2a'); gg.beginPath(); gg.moveTo(-3.4, 1.48); gg.quadraticCurveTo(0, 0.4, 3.4, 1.48); gg.lineTo(3.4, 1.3); gg.quadraticCurveTo(0, 0.2, -3.4, 1.3); gg.closePath(); gg.fill();
}, { w: 7.4, h: 1.9, name: 'absperrung' });
add(H.popup(ropeP[0], ropeP[1], { x: M.x, z: M.z - 1.2, yaw: 0, res: 1.1 }));
// ---- E: the end field: small pyramids, palms
pyramid(E.x - 4.5, E.z - 9.5, 8, 5.4); pyramid(E.x + 4.0, E.z - 10.5, 10, 7.0);
palm(E.x - 7.4, E.z - 3.2, 4.4, 0.3); palm(E.x + 7.6, E.z - 3.5, 4.8, -0.3);
flatCard(ridgePts(34, 8.0, 29, 3.0, 'wueste'), rockPaint('#e4c890', false), E.x, E.z - 14.5, { res: 0.6 });

// foreground corners: jars in the village and the throne room, rocks in the desert, papyrus at the river
for (const s of [-1, 1]) { jar(Vl.x + s * 2.6, Vl.z + 7.6, 1, 1.5); jar(Vl.x + s * 3.3, Vl.z + 7.0, 2, 1.2); jar(P.x + s * 2.5, P.z + 7.2, 0, 1.5); }
for (const s of [-1, 1]) plantAt(S.x + s * 2.7, S.z + 6.6, 2.6, 4, 8 + s);

// ---------------------------------------------------------------- the staged cast, scene by scene
// hook (pyramids): a worker raises his fist; "Streik" -> the placard; "Aegypten" -> the name sign
const H_wHookA = stand(wk(0, { pose: 'fist', mouth: 'open', brows: 'angry' }), Y.x - 1.25, Y.z + 1.6, 0.04);
const H_wHookB = stand(wk(1, { pose: 'cross', mouth: 'flat', brows: 'angry' }), Y.x + 1.35, Y.z + 1.0, -0.04);
const H_streikHook = placard(Y.x - 1.25 + 0.88, Y.z + 1.68, 0.04);
const H_aeg = sign(['Ägypten'], { w: 2.8, h: 1.05, post: 0.35, size: 0.6, col: '#f6efe0', accent: C.gold }, Y.x + 0.7, Y.z + 3.4, 0.0);
// dorf: the village, three workers with their tools; "Graeber" -> the tomb entrance up in the rock
const H_wDorf = [stand(wk(2, { pose: 'tool' }), Vl.x - 2.3, Vl.z + 1.4, 0.05), stand(wk(0, { pose: 'down' }), Vl.x + 0.2, Vl.z + 2.0, 0.0), stand(wk(3, { pose: 'tool' }), Vl.x + 2.5, Vl.z + 1.2, -0.05)];
const tombPts = P2.fromDrawing((g) => { D.poly(g, [[-2.6, 0], [2.6, 0], [2.3, 4.6], [1.6, 6.4], [-1.2, 6.8], [-2.2, 5.2]]); }, { w: 5.4, h: 7.0, name: 'grab' });
const H_tomb = piece(tombPts, (P) => { rockPaint(C.cliff)(P);
  P.layer((g) => { g.beginPath(); g.moveTo(-1.1, 2.6); g.lineTo(1.1, 2.6); g.lineTo(0.95, 5.0); g.lineTo(-0.95, 5.0); g.closePath(); g.fill(); }, C.stone, { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.fillRect(-0.62, 2.6, 1.24, 2.0); }, '#24160c', { lip: 0.9, shadow: 1 });
  P.layer((g) => { g.fillRect(-1.05, 4.62, 2.1, 0.28); }, C.blue, { lip: 0.3 });
  P.layer((g) => { for (let k = 0; k < 5; k++) g.fillRect(-1.2 - k * 0.12, 2.6 - (k + 1) * 0.5, 2.4 + k * 0.24, 0.12); }, P2.shade(C.cliff, -0.3), { lip: 0.3 }); }, Vl.x + 0.9, Vl.z - 7.0, 0.0, { res: 1.0 });
// pharao: Ramses III on his throne; "Pharao" -> the sign
const H_pharaoh = stand(pharaoh(), P.x, P.z - 0.55, 0.0);
const H_pharaoSign = sign(['Pharao'], { w: 2.8, h: 1.1, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.blue }, P.x, P.z + 2.4, 0.0);
// lohn: two workers; "Geld" -> the crossed-out coin; "Getreide" -> sacks and a full basket
const H_wLohn = [stand(wk(1, { pose: 'down' }), Vl.x - 1.3, Vl.z + 1.6, 0.05), stand(wk(2, { pose: 'shrug' }), Vl.x + 1.15, Vl.z + 1.2, -0.03)];
const H_coin = piece(coinPts, coinPaint, Vl.x - 0.05, Vl.z + 0.2, 0.0, { res: 1.4 });
const sk0 = sackPiece(0), sk1 = sackPiece(1), sk2 = sackPiece(2), bF = basketPiece(true), bE = basketPiece(false);
const H_grainLohn = [piece(sk0[0], sk0[1], Vl.x - 1.15, Vl.z + 3.4, 0.05, { res: 1.3 }), piece(bF[0], bF[1], Vl.x + 0.05, Vl.z + 3.7, 0, { res: 1.3 }), piece(sk1[0], sk1[1], Vl.x + 1.2, Vl.z + 3.3, -0.05, { res: 1.3 })];
// ramses: Ramses on his throne, a worker in front with nothing; "Ramses" -> "Ramses III."; "Getreide" -> the empty basket
const H_wRamses = stand(wk(3, { pose: 'down', mouth: 'sad', brows: 'sad' }), P.x - 1.75, P.z + 2.4, 0.06);
const H_ramsesSign = sign(['Ramses III.'], { w: 3.3, h: 1.2, post: 4.35, size: 0.72, col: '#f6efe0', accent: C.gold }, P.x, P.z - 1.3, 0.0);
const H_empty = piece(bE[0], bE[1], P.x + 0.4, P.z + 3.4, 0.0, { res: 1.4 });
// aber: three angry workers; "nicht" -> a red "!"
const H_wAber = [stand(wk(0, { pose: 'fist', mouth: 'open', brows: 'angry' }), Vl.x - 1.35, Vl.z + 1.7, 0.06), stand(wk(2, { pose: 'cross', mouth: 'flat', brows: 'angry' }), Vl.x + 1.3, Vl.z + 1.5, -0.05)];
const H_bang = disc('!', 0.8, 4.0, '#c0302a', Vl.x + 0.05, Vl.z + 0.4, 0.0);
// tempel: workers sit in front of the temple (high in the frame: the Folgen animation runs below them);
// "Werkzeug" -> the tools laid down between them; "rufen" -> "Wir haben Hunger!"
const H_wSit = [stand(wk(0, { sit: true, pose: 'cross', mouth: 'flat', brows: 'angry' }), T.x - 1.8, T.z - 1.6, 0.06), stand(wk(1, { sit: true, pose: 'knees', mouth: 'sad', brows: 'sad' }), T.x, T.z - 1.3, 0.0),
  stand(wk(2, { sit: true, pose: 'fist', mouth: 'open', brows: 'angry' }), T.x + 1.8, T.z - 1.5, -0.05)];
const tl1 = toolsPiece(1), tl2 = toolsPiece(-1);
const H_tools = [piece(tl1[0], tl1[1], T.x - 0.95, T.z + 0.3, 0.04, { res: 1.6, scale: 1.1 }), piece(tl2[0], tl2[1], T.x + 1.0, T.z + 0.2, -0.04, { res: 1.6, scale: 1.1 })];
const H_bubble = piece(bubblePts, bubblePaint, T.x + 0.4, T.z - 2.3, 0.0, { res: 1.5 });
for (const s of [-1, 1]) { jar(T.x + s * 2.2, T.z + 10.5, 1, 1.6); jar(T.x + s * 2.9, T.z + 9.8, 0, 1.3); }
// nacht: the village at night, three workers march with torches; "nachts" -> the moon
const NX = [[-2.1, 1.6], [-0.25, 2.1], [1.6, 1.3]];
const H_wNacht = NX.map(([dx, dz], i) => stand(wk(i + 1, { pose: 'fist', mouth: i === 1 ? 'open' : 'flat', brows: 'angry' }), Vl.x + dx, Vl.z + dz, 0.03 * (1 - i)));
const H_torch = NX.map(([dx, dz], i) => piece(torchPts, torchPaint, Vl.x + dx + 0.88, Vl.z + dz + 0.08, 0.0, { res: 1.4 }));
for (const h of H_torch) H.glowing(h.group);
for (const [dx, dz] of NX) H.lamp(Vl.x + dx + 0.88, 4.4, Vl.z + dz + 0.4, 0.55, 7);
for (const h of HOUSES) H.glowing(h.group);
const H_moon = piece(moonPts, moonPaint, Vl.x - 1.0, Vl.z - 2.4, 0.0, { res: 1.3 });
H.glowing(H_moon.group);
// schreiber: the scribe sits on his mat and writes; "Papyrus" -> the big sheet with the signs
const H_scribe = stand(worker({ sit: true, pose: 'write', bald: true, skin: C.skin3, belt: C.gold, mouth: 'smile' }, 'schreiber'), S.x - 1.2, S.z + 0.8, 0.06);
const H_papyrus = piece(papyrusPts(2.4, 1.9, 1.7, 'papyrus blatt'), papyrusPaint(2.4, 1.9, 1.7, 9), S.x + 1.25, S.z + 0.1, -0.05, { res: 1.6 });
// museum: the papyrus in a display case, a visitor today; "Museum" -> the "Turin" sign
const caseP = (P) => { plain('#4a3020')(P);
  P.layer((g) => { g.fillRect(-2.9, 0, 5.8, 1.6); }, '#5e4430', { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { g.fillRect(-2.6, 0.25, 5.2, 1.1); }, '#4a3424', { lip: 0.4 });
  P.layer((g) => { g.fillRect(-3.2, 1.6, 6.4, 3.4); }, C.gold, { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-2.95, 1.85, 5.9, 2.9); }, '#2a2420', { lip: 0.6 });
  papyrusPrint(P, -2.75, 2.05, 5.5, 2.5, 13);
  P.layer((g) => { g.fillRect(-1.0, 0.95, 2.0, 0.4); }, '#e8dcc0', { lip: 0.5 });
  P.layer((g) => { g.fillRect(-0.8, 1.12, 1.6, 0.06); }, '#3a2616', { lip: 0 }); };
const casePts = P2.fromDrawing((g) => { D.rect(g, -2.9, 0, 5.8, 1.7); D.rect(g, -3.2, 1.6, 6.4, 3.4); }, { w: 6.6, h: 5.1, name: 'vitrine' });
const H_case = piece(casePts, caseP, M.x, M.z - 2.8, 0.0, { res: 1.5 });
const H_visitor = stand(visitor(), M.x - 1.8, M.z + 0.6, 0.08);
const H_turin = sign(['Turin'], { w: 2.8, h: 1.2, post: 0.3, size: 0.74, col: '#f6efe0', accent: C.red }, M.x + 1.1, M.z + 1.6, -0.03);
// getreide: happy workers; "bekommen" -> sacks and a full basket arrive; the middle worker hops on "Getreide"
const H_wGet = [stand(wk(2, { pose: 'cheer' }), Vl.x - 1.3, Vl.z + 1.4, 0.05), stand(wk(3, { pose: 'cheer' }), Vl.x + 1.3, Vl.z + 1.8, -0.04)];
const H_grainGet = [piece(sk2[0], sk2[1], Vl.x - 1.15, Vl.z + 3.4, 0.05, { res: 1.3 }), piece(bF[0], bF[1], Vl.x + 0.05, Vl.z + 3.8, 0, { res: 1.3 }), piece(sk0[0], sk0[1], Vl.x + 1.2, Vl.z + 3.3, -0.05, { res: 1.3 })];
// jahre: a worker before the pyramids; "ueber" -> "3000 Jahre"
const H_wJahre = stand(wk(1, { pose: 'down' }), Y.x - 1.4, Y.z + 1.8, 0.05);
const H_3000 = sign(['3000 Jahre'], { w: 3.6, h: 1.35, post: 3.0, size: 0.8, col: '#f6efe0', accent: C.gold }, Y.x + 1.1, Y.z + 1.4, -0.04);
// frage: a worker with the "Streik!" placard; "du" -> a "?"
const H_wFrage = stand(wk(2, { pose: 'fist', mouth: 'smile' }), Vl.x - 1.6, Vl.z + 2.3, 0.04);
const H_streikFrage = placard(Vl.x - 1.6 + 0.88, Vl.z + 2.38, 0.04);
const H_frage = disc('?', 0.95, 2.6, '#1f4f7a', Vl.x + 1.7, Vl.z + 1.6, -0.04, { res: 1.4 });
// cta: two workers, the podcast logo, "Die alten Aegypter", "Link in der Bio"
const H_wZ = [stand(wk(0, { pose: 'cheer' }), E.x - 2.7, E.z + 0.9, 0.04), stand(wk(3, { pose: 'tool' }), E.x + 2.7, E.z + 0.9, -0.04)];
const H_folge = sign(['Die alten Ägypter'], { w: 4.2, h: 1.25, post: 2.5, size: 0.64, col: '#f6efe0', accent: C.blue }, E.x, E.z + 1.9, 0.0);
const LY = 6.2;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const H_logo = piece(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); },
  E.x, E.z - 1.8, 0.0, { res: 2.2 });
const H_bio = sign(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.blue }, E.x - 0.2, E.z + 4.4, 0.0);

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 34, wind: [0.4, 0.2] });
life.motes({ count: 50, colors: ['#f6eedc', '#e8d6b0'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(Y.x, 0, Y.z + 1);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_wHookA, H_wHookB];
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
  [H_wHookA, null, 0, S1('hook')], [H_wHookB, null, 0, S1('hook')], pop(H_streikHook, 'hook', 'streik'), pop(H_aeg, 'hook', 'aegypten'),
  ...H_wDorf.map((h) => pre(h, 'dorf')), pop(H_tomb, 'dorf', 'graeber'),
  pre(H_pharaoh, 'pharao'), pre(H_pharaoh, 'ramses'), pop(H_pharaoSign, 'pharao', 'pharao'),
  ...H_wLohn.map((h) => pre(h, 'lohn')), pop(H_coin, 'lohn', 'geld', 0.0), pop(H_grainLohn[1], 'lohn', 'getreide'), quiet(pop(H_grainLohn[0], 'lohn', 'getreide', 0.02)), quiet(pop(H_grainLohn[2], 'lohn', 'getreide', -0.08)),
  pre(H_wRamses, 'ramses'), pop(H_ramsesSign, 'ramses', 'ramses'), pop(H_empty, 'ramses', 'getreide'),
  ...H_wAber.map((h) => pre(h, 'aber')), pop(H_bang, 'aber', 'nicht'),
  ...H_wSit.map((h) => pre(h, 'tempel')), pop(H_tools[0], 'tempel', 'werkzeug'), quiet(pop(H_tools[1], 'tempel', 'werkzeug', 0.04)), pop(H_bubble, 'tempel', 'rufen'),
  ...H_wNacht.map((h) => pre(h, 'nacht')), ...H_torch.map((h) => pre(h, 'nacht')), pop(H_moon, 'nacht', 'nachts'),
  pre(H_scribe, 'schreiber'), pop(H_papyrus, 'schreiber', 'papyrus'),
  pre(H_case, 'museum'), pre(H_visitor, 'museum'), pop(H_turin, 'museum', 'museum'),
  ...H_wGet.map((h) => pre(h, 'getreide')), pop(H_grainGet[1], 'getreide', 'bekommen'), quiet(pop(H_grainGet[0], 'getreide', 'bekommen', 0.02)), quiet(pop(H_grainGet[2], 'getreide', 'bekommen', -0.08)),
  pre(H_wJahre, 'jahre'), pop(H_3000, 'jahre', 'ueber'),
  ...(SC.frage ? [pre(H_wFrage, 'frage'), pre(H_streikFrage, 'frage'), pop(H_frage, 'frage', 'du')] : []),   // the question is optional
  ...H_wZ.map((h) => [h, S0('cta') - 0.6, S0('cta'), S1('cta') + 1]), [H_folge, V('cta', 'aegypter', LEAD), 0, S1('cta') + 1],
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
const lin = (a, b, t) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
const hop = (t, a, d = 0.42, hgt = 0.45) => (t > a && t < a + d ? Math.sin((t - a) / d * Math.PI) * hgt : 0);
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // hook + frage: the placard shakes a little with the fist
  const shake = 0.05 * Math.sin(t * 9);
  place(H_wHookA, 0, 0, Math.max(0, shake)); place(H_streikHook, 0, 0, Math.max(0, shake));
  place(H_wFrage, 0, 0, Math.max(0, shake)); place(H_streikFrage, 0, 0, Math.max(0, shake));
  // dorf: the mallets tap
  for (const h of [H_wDorf[0], H_wDorf[2]]) place(h, 0, 0, 0.04 * Math.abs(Math.sin(t * 7 + h.base[0])));
  // aber: the fists shake
  for (const h of H_wAber) place(h, 0, 0, 0.05 * Math.max(0, Math.sin(t * 8 + h.base[0])));
  // nacht: the march moves to the right, torches with them
  const nw = lin(S0('nacht'), S1('nacht'), t);
  H_wNacht.forEach((h, i) => { const b = 0.06 * Math.abs(Math.sin(t * 7 + i)); place(h, 0.5 * nw, 0, b); place(H_torch[i], 0.5 * nw, 0, b); });
  // schreiber: the pen hand moves
  place(H_scribe, 0, 0, 0.03 * Math.abs(Math.sin(t * 6)));
  // getreide: the middle worker hops on "Getreide"
  place(H_wGet[0], 0, 0, hop(t, V('getreide', 'getreide', 0.05), 0.45, 0.35)); place(H_wGet[1], 0, 0, hop(t, V('getreide', 'getreide', -0.1), 0.45, 0.3));
  // the "?" and the "!" bob
  place(H_frage, 0, 0, 0.1 * Math.sin(t * 2.4)); place(H_bang, 0, 0, 0.08 * Math.sin(t * 3.0));
  // cta: the left worker hops on "Aegypter"
  place(H_wZ[0], 0, 0, hop(t, V('cta', 'aegypter', 0.05), 0.45, 0.35));
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',      [Y.x + 0.05, 1.4, Y.z + 1.6], 0.0, 20, 19.5, 18.5, 'day'],
  ['dorf',      [Vl.x + 0.3, 2.4, Vl.z + 0.2], 0.0, 18, 25.0, 24.0, 'day'],
  ['pharao',    [P.x + 0.0, 1.7, P.z + 0.8], 0.0, 20, 14.8, 14.0, 'day'],
  ['lohn',      [Vl.x + 0.0, 1.3, Vl.z + 1.8], 0.04, 22, 18.0, 17.0, 'day'],
  ['ramses',    [P.x - 0.1, 1.5, P.z + 1.0], -0.04, 21, 20.5, 19.5, 'day'],
  ['aber',      [Vl.x + 0.0, 1.3, Vl.z + 1.6], -0.04, 20, 17.5, 16.5, 'day'],
  ['tempel',    [T.x + 0.0, 0.7, T.z + 1.2], 0.0, 17, 17.5, 17.0, 'day'],
  ['nacht',     [Vl.x + 0.1, 1.6, Vl.z + 1.2], -0.06, 20, 24.0, 23.0, 'nightw'],
  ['schreiber', [S.x + 0.0, 1.1, S.z + 0.6], 0.02, 22, 17.5, 16.5, 'day'],
  ['museum',    [M.x + 0.0, 2.4, M.z - 0.4], 0.0, 14, 21.0, 20.0, 'day'],
  ['getreide',  [Vl.x + 0.0, 1.3, Vl.z + 1.9], 0.05, 22, 18.5, 17.5, 'day'],
  ['jahre',     [Y.x - 0.1, 2.0, Y.z + 1.0], 0.03, 17, 21.0, 20.0, 'day'],
  ['frage',     [Vl.x + 0.1, 1.4, Vl.z + 2.0], 0.04, 22, 18.0, 17.0, 'day'],
  ['cta',       [E.x - 0.1, 2.2, E.z + 0.8], 0.0, 24, 24.0, 23.0, 'day'],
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
window.__NAMED = { H_wHookA, H_wHookB, H_streikHook, H_aeg, H_wDorf, H_tomb, H_pharaoh, H_pharaoSign, H_wLohn, H_coin, H_grainLohn, H_wRamses, H_ramsesSign, H_empty,
  H_wAber, H_bang, H_wSit, H_tools, H_bubble, H_wNacht, H_torch, H_moon, H_scribe, H_papyrus, H_case, H_visitor, H_turin, H_wGet, H_grainGet,
  H_wJahre, H_3000, H_wFrage, H_streikFrage, H_frage, H_wZ, H_folge, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
