// Der Weihnachtsfrieden 1914 - Papercraft-Short 06.12. (key weihnacht), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-benz (05.12.). Alle Zeiten kommen aus data/timeline.json
// (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den
// Stichwoertern (Papiergeraeusch nur dort).
//
// PAPER SPEC
// BRIEF   Westfront, Dezember 1914, Winternacht: gefrorener Boden, zwei Sandsack-Brustwehren, die sich gegenueberstehen
//         (links Deutsche, rechts Briten), dazwischen Niemandsland mit Stacheldraht, Kratern und einem Schild. Deutsche in
//         Feldgrau mit Pickelhaube (Stoffbezug, rote Regimentsnummer, Spitze), Briten in Khaki mit Schirmmuetze von 1914
//         (kein Stahlhelm: den gibt es erst 1915/16). Kleine Tannenbaeume mit Kerzen auf der deutschen Brustwehr, Noten,
//         "Stille Nacht", Haendedruck, Tausch (Zigaretten, Brot, Knoepfe), ein Lederfussball, wuetende Generaele, "Verboten!"
//         und 1915. Fahnen nur: Deutsches Kaiserreich schwarz-weiss-rot, Union Jack. Keine Waffen, keine Verwundeten.
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: deutsche Soldaten singen hinter ihrer Brustwehr.
// STOCK   Karton, Packpapier; Sandsaecke Jute, Frost weiss.
// PALETTE Papier #d2cec3, Frostboden #c9c4b6, Schlamm #8a7c66, Sandsack #b39f78, Feldgrau #7a7f68, Khaki #a38f60,
//         Haut #ecc8a2, Tanne #2f5a36/#46784a, Kerze #f6f0e0, Flamme #ffd060, Rot #b8322a, Gold #d4a940.
// LIGHT   Nacht (nightw: blaugrau, warme Kerzenpools per H.lamp, Kerzen/Noten/Stern leuchten per H.glowing);
//         Weihnachtsmorgen (frost: kaltes helles Licht) fuer Haendedruck, Tausch, Fussball; Tag im Hauptquartier.
// LENS    fov 26 (kurze Seite), Pitch 18-30, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Frostpapier; Niemandsland mit Kratern und Schlamm, Graeben dunkel; Dielenboden im Hauptquartier; helles Feld am Schluss.
// MOTION  Welt + Hauptfiguren stehen beim Schnitt schon; nur 1-2 neue Dinge pro Satz poppen auf ihrem Stichwort auf (enno 05.12.);
//         die Soldaten klettern heraus (klettern), gehen aufeinander zu (hand), der Ball springt (fussball), Kerzen flackern.
// LIFE    leiser Schneefall.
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
  ground: '#d2cec3', washA: '#c9c5ba', washB: '#dedad0', frost: '#c9c4b6', mud: '#8a7c66', mudD: '#6e6250', trench: '#5a4e40',
  ink: '#2e2118', skin: '#ecc8a2', bag: '#b39f78', bagD: '#9c8862', bagL: '#c4b28c', snow: '#eef2f4',
  grey: '#7a7f68', greyD: '#5f6452', cover: '#7e7f68', leather: '#2a2620', steel: '#c9c3b0',
  khaki: '#a38f60', khakiD: '#8c7a50', khakiL: '#b29e6e', putt: '#7d6c48', brown: '#3e2a1a', belt: '#6a4a2a',
  red: '#b8322a', gold: '#d4a940', brass: '#d4b450', fir: '#2f5a36', firM: '#3a6a40', firL: '#46784a', candle: '#f6f0e0', flame: '#ffd060',
  wood: '#8f6a44', woodD: '#5e4430', cream: '#f6efe0', blue: '#1f3a7a', wall: '#8a7a62', planks: '#a08660',
};
// night at the front: blue-grey, little saturation, warm candle pools (lamp), lit candles/notes/star (glow)
const NIGHTW = { ...MOODS.night, key: '#b8c6e0', ki: 1.3, fill: '#5e6e8c', fi: 0.62, sky: '#2e3a56', skyG: '#151a24', leak: '#3a3040', glow: 1.7, lamp: 5.5,
  post: { ...MOODS.night.post, exposure: 0.93, tint: [1.0, 0.99, 1.0], saturation: 0.86, haze: '#121a2a', vignetteColor: '#0a0d14', shadowTint: '#1a2030' } };
// Christmas morning: cold, bright, pale
const FROST = { key: '#eef2fa', ki: 2.7, fill: '#c4d0e4', fi: 1.0, sky: '#dfe5ec', skyG: '#9aa4b0', si: 0.7, leak: '#7a8494', glow: 0.5,
  post: { exposure: 1.0, tint: [0.98, 1.0, 1.03], saturation: 0.84, haze: '#d8dee6' } };
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30, moods: { ...MOODS, nightw: NIGHTW, frost: FROST }, mood: 'nightw',
  bounds: { x0: -16, x1: 70, z0: -22, z1: 30 },
  view: { yaw: 0, pitch: 28, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff4e2', keyIntensity: 3.0, fill: '#efe6d6', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4eee2', ground: '#c8b89a' },
  lens: { haze: '#e2d8c4', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(1914);

// areas: the front (both lines face each other across no-man's-land), the headquarters, the end card
const FR = { x: 0, z: 0 }, HQ = { x: 32, z: 0 }, END = { x: 58, z: 2 };
// the lines run across the frame: the German parapet far (GZ, they face the camera), the British near (BZ, seen from
// behind, between their parapet and the low rear wall), no-man's-land between them
const GZ = -5.2, BZ = 3.0, HZ = -0.8;

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  // the front: frozen mud, dark trench strips behind both parapets, craters and frost in no-man's-land
  torn([[-13, -20], [13, -20], [13, 9], [-13, 9]], C.frost, 'rgba(240,244,246,0.6)');
  for (let k = 0; k < 26; k++) { const x = -12 + r() * 24, z = -19 + r() * 27, w = 0.8 + r() * 2.2;
    g.fillStyle = P2.rgba(r() < 0.5 ? C.mud : '#9a8c74', 0.35); g.beginPath(); g.ellipse(X(x), Z(z), w * ppu, w * 0.5 * ppu, r() * 3, 0, 7); g.fill(); }
  torn([[-12.5, GZ - 1.7], [12.5, GZ - 1.7], [12.5, GZ - 0.15], [-12.5, GZ - 0.15]], C.trench, 'rgba(200,190,170,0.35)');
  torn([[-12.5, BZ + 0.15], [12.5, BZ + 0.15], [12.5, BZ + 1.6], [-12.5, BZ + 1.6]], C.trench, 'rgba(200,190,170,0.35)');
  for (const [x, z, rr] of [[0.6, -2.6, 0.9], [-2.4, -0.2, 0.6], [2.8, 0.9, 0.7], [-1.6, -3.6, 0.55], [3.4, -3.0, 0.8], [-3.6, 1.6, 0.6], [0.6, -10, 1.0], [-4.0, -9, 0.8]]) {
    g.fillStyle = P2.rgba(C.mudD, 0.55); g.beginPath(); g.ellipse(X(x), Z(z), rr * ppu, rr * 0.7 * ppu, 0, 0, 7); g.fill();
    g.strokeStyle = P2.rgba('#e8ecee', 0.5); g.lineWidth = 0.12 * ppu; g.beginPath(); g.ellipse(X(x), Z(z), rr * 1.15 * ppu, rr * 0.8 * ppu, 0, 0, 7); g.stroke(); }
  for (let k = 0; k < 900; k++) { g.fillStyle = P2.rgba(C.snow, 0.55 + r() * 0.4); g.beginPath(); g.ellipse(X(-12.5 + r() * 25), Z(-19.5 + r() * 28), (0.03 + r() * 0.06) * ppu, (0.02 + r() * 0.04) * ppu, r() * 3, 0, 7); g.fill(); }
  // headquarters: wooden floor
  torn([[HQ.x - 9, HQ.z - 6], [HQ.x + 9, HQ.z - 6], [HQ.x + 9, HQ.z + 7], [HQ.x - 9, HQ.z + 7]], C.planks, 'rgba(255,245,225,0.45)');
  g.fillStyle = P2.rgba('#7a6448', 0.55); for (let z = HQ.z - 5.6; z < HQ.z + 6.8; z += 0.7) g.fillRect(X(HQ.x - 8.8), Z(z), 17.6 * ppu, 0.05 * ppu);
  // the end field: a pale card with a gold border
  torn([[END.x - 10, END.z - 7], [END.x + 10, END.z - 7], [END.x + 10, END.z + 8], [END.x - 10, END.z + 8]], '#eee8da', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.gold, 0.6); g.lineWidth = 0.15 * ppu; g.strokeRect(X(END.x - 9.3), Z(END.z - 6.3), 18.6 * ppu, 13.6 * ppu);
  for (let k = 0; k < 300; k++) { g.fillStyle = P2.rgba('#ffffff', 0.6); g.beginPath(); g.arc(X(END.x - 9.5 + r() * 19), Z(END.z - 6.5 + r() * 14), 0.05 * ppu, 0, 7); g.fill(); }
});

// ---------------------------------------------------------------- prints
const plain = (c) => (P) => { P.gradient(P2.shade(c, 0.08), P2.shade(c, -0.1), 0.5); P.felt(0.5); P.innerShade(P2.shade(c, -0.5), { alpha: 0.25, blurPx: 6 }); };
const lettered = (txt, { col = C.ink, size = 0.5, y = 0.5, x = 0.5, font = 'Georgia, serif', weight = 'bold', maxW = 0.86 } = {}) => (P) => P.draw((g) => {
  const { box } = P; g.save(); g.translate(box.x0 + box.w * x, box.y0 + box.h * y); g.scale(1, -1);
  g.font = `${weight} ${size}px ${font}`; { const mw = g.measureText(txt).width, lim = box.w * maxW; if (mw > lim) g.font = `${weight} ${size * lim / mw}px ${font}`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
});
const starPoly = (cx, cy, r1, r2, n = 5) => { const p = []; for (let i = 0; i < 2 * n; i++) { const a = Math.PI / 2 + i * Math.PI / n, rr = i % 2 ? r2 : r1; p.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } return p; };
const seg = (gg, x0, y0, x1, y1, w = 0.22) => { const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy), nx = -dy / L * w / 2, ny = dx / L * w / 2; D.poly(gg, [[x0 + nx, y0 + ny], [x1 + nx, y1 + ny], [x1 - nx, y1 - ny], [x0 - nx, y0 - ny]]); };

// ---------------------------------------------------------------- figures: a front card + a profile card behind it (a T)
const FIG = [];
function figure(name, drawFront, { w = 2.3, h = 4.3, side = null } = {}) {
  const g = new THREE.Group(); const T = 0.05; const body = new THREE.Group(); g.add(body);
  const mk = (piece, seed, { x = 0, z = 0, ry = 0 } = {}) => { const m = makeCard(piece[0], { paint: piece[1], paper: H.paper, thickness: T, edgeWidth: 0.035, pxPerUnit: 90, seed, back: 'mirror' }); m.position.set(x, 0, z); m.rotation.y = ry; body.add(m); return m; };
  mk(P2.drawnPiece(drawFront, { w, h, name }), 900 + FIG.length * 7);
  const sideCol = side || '#b9a27c';
  const sp = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(sideCol); D.rect(gg, -0.22, 0, 0.44, h * 0.66, 0.12); gg.fillStyle = ink(P2.shade(sideCol, 0.1)); D.ell(gg, 0, h * 0.72, 0.26, 0.32); }, { w: 0.8, h: h * 0.9, name: name + ' side' });
  mk(sp, 950 + FIG.length * 7, { z: -T - 0.36, ry: -Math.PI / 2 });
  g.userData.body = body; FIG.push(g); return g;
}
const eyes = (gg, ink, y, dx = 0.11) => { gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -dx, y, 0.045, 0.055); D.ell(gg, dx, y, 0.045, 0.055); };
function mouth(gg, ink, kind, y = 2.88) {
  if (kind === 'sing') { gg.fillStyle = ink('#5a2a22', 'print'); D.ell(gg, 0, y - 0.02, 0.065, 0.085); }
  else if (kind === 'smile') { gg.fillStyle = ink('#9a4a32', 'print'); D.poly(gg, [[-0.08, y + 0.03], [0.08, y + 0.03], [0.05, y - 0.03], [-0.05, y - 0.03]]); }
  else if (kind === 'angry') { gg.fillStyle = ink('#6a2a22', 'print'); D.poly(gg, [[-0.1, y - 0.04], [0.1, y - 0.04], [0.06, y + 0.02], [-0.06, y + 0.02]]); }
  else { gg.fillStyle = ink('#8a4a36', 'print'); D.rect(gg, -0.07, y, 0.14, 0.035, 0.015); }
}
const brows = (gg, ink, y = 3.13) => { gg.fillStyle = ink('#2a1a10', 'print'); D.poly(gg, [[-0.21, y + 0.06], [-0.04, y - 0.01], [-0.04, y - 0.05], [-0.21, y + 0.02]]); D.poly(gg, [[0.21, y + 0.06], [0.04, y - 0.01], [0.04, y - 0.05], [0.21, y + 0.02]]); };
const stache = (gg, ink, col, up = false) => { gg.fillStyle = ink(col); D.poly(gg, [[-0.17, 2.97], [0.17, 2.97], [0.13, 2.92], [-0.13, 2.92]]);
  if (up) { D.poly(gg, [[-0.17, 2.97], [-0.26, 3.06], [-0.24, 2.96]]); D.poly(gg, [[0.17, 2.97], [0.26, 3.06], [0.24, 2.96]]); } };
// arms: pose per side ('down' | 'up' | 'out' | 'hold' | 'fist'), viewer's left = l, right = r
function arms(gg, ink, col, { l = 'down', r = 'down' } = {}) {
  const hands = [];
  for (const [s, pose] of [[-1, l], [1, r]]) {
    gg.fillStyle = ink(col);
    if (pose === 'up') { seg(gg, s * 0.58, 2.62, s * 0.96, 3.55); hands.push([s * 0.98, 3.66]); }
    else if (pose === 'out') { seg(gg, s * 0.52, 2.55, s * 1.32, 2.38); hands.push([s * 1.42, 2.36]); }
    else if (pose === 'hold') { seg(gg, s * 0.62, 2.66, s * 0.62, 1.98); seg(gg, s * 0.62, 1.98, s * 0.24, 1.96); hands.push([s * 0.2, 1.96]); }
    else if (pose === 'fist') { seg(gg, s * 0.58, 2.62, s * 0.86, 3.3); hands.push([s * 0.9, 3.42]); }
    else { seg(gg, s * 0.66, 2.66, s * 0.7, 1.58); hands.push([s * 0.7, 1.5]); }
  }
  gg.fillStyle = ink(C.skin); for (const [x, y] of hands) D.ell(gg, x, y, 0.12, 0.12);
}
// German soldier 1914: field grey, cloth-covered Pickelhaube with its spike and the red regiment number, marching boots
function drawGerman(gg, ink, { pose = {}, face = 'flat', stash = false, bread = false } = {}) {
  gg.fillStyle = ink('#1f1a16'); D.rect(gg, -0.37, 0, 0.33, 0.62, 0.06); D.rect(gg, 0.04, 0, 0.33, 0.62, 0.06);
  gg.fillStyle = ink(C.greyD); D.rect(gg, -0.33, 0.55, 0.28, 0.8, 0.06); D.rect(gg, 0.05, 0.55, 0.28, 0.8, 0.06);
  gg.fillStyle = ink(C.grey); D.poly(gg, [[-0.62, 1.18], [0.62, 1.18], [0.56, 1.6], [-0.56, 1.6]]); D.rect(gg, -0.56, 1.4, 1.12, 1.42, 0.16);
  gg.fillStyle = ink(C.leather); D.rect(gg, -0.56, 1.42, 1.12, 0.13);
  gg.fillStyle = ink('#a9a495', 'print'); D.rect(gg, -0.1, 1.42, 0.2, 0.13, 0.02);
  gg.fillStyle = ink('#c9b070', 'print'); for (const y of [1.75, 2.05, 2.35, 2.62]) D.ell(gg, 0, y, 0.04, 0.04);
  gg.fillStyle = ink(C.red, 'print'); D.rect(gg, -0.22, 2.76, 0.44, 0.045);
  arms(gg, ink, C.grey, pose);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.74, 0.2, 0.16); D.ell(gg, 0, 3.06, 0.29, 0.33);
  // the Pickelhaube: cloth cover, leather visor, the spike
  gg.fillStyle = ink(C.cover); D.ell(gg, 0, 3.34, 0.36, 0.24); D.rect(gg, -0.36, 3.2, 0.72, 0.14, 0.04);
  gg.fillStyle = ink(C.leather); D.poly(gg, [[-0.35, 3.22], [0.35, 3.22], [0.31, 3.12], [-0.31, 3.12]]);
  gg.fillStyle = ink(C.steel); D.ell(gg, 0, 3.58, 0.1, 0.05); D.poly(gg, [[-0.06, 3.58], [0.06, 3.58], [0, 3.97]]);
  gg.fillStyle = ink(C.red, 'print'); D.rect(gg, -0.09, 3.3, 0.18, 0.08);
  eyes(gg, ink, 3.01); if (stash) stache(gg, ink, '#5a3a26'); mouth(gg, ink, face, 2.86);
  if (bread) { gg.fillStyle = ink('#b07838'); D.ell(gg, 0, 2.0, 0.44, 0.21); gg.fillStyle = ink('#e0b070', 'print'); for (const x of [-0.2, 0, 0.2]) D.rect(gg, x - 0.05, 2.05, 0.1, 0.05); }
}
// British soldier 1914: khaki Service Dress, the soft peaked cap (no steel helmet yet), puttees
function drawBrit(gg, ink, { pose = {}, face = 'flat', stash = false } = {}) {
  gg.fillStyle = ink(C.brown); D.rect(gg, -0.39, 0, 0.36, 0.17, 0.06); D.rect(gg, 0.03, 0, 0.36, 0.17, 0.06);
  gg.fillStyle = ink(C.putt); D.rect(gg, -0.34, 0.12, 0.29, 0.55, 0.05); D.rect(gg, 0.05, 0.12, 0.29, 0.55, 0.05);
  gg.fillStyle = ink('#6a5a3a', 'print'); for (const y of [0.24, 0.38, 0.52]) { D.poly(gg, [[-0.34, y], [-0.05, y + 0.07], [-0.05, y + 0.1], [-0.34, y + 0.03]]); D.poly(gg, [[0.05, y], [0.34, y + 0.07], [0.34, y + 0.1], [0.05, y + 0.03]]); }
  gg.fillStyle = ink('#97845a'); D.rect(gg, -0.33, 0.62, 0.28, 0.72, 0.06); D.rect(gg, 0.05, 0.62, 0.28, 0.72, 0.06);
  gg.fillStyle = ink(C.khaki); D.rect(gg, -0.57, 1.22, 1.14, 1.6, 0.16);
  gg.fillStyle = ink(C.khakiD, 'print'); D.rect(gg, -0.44, 2.22, 0.3, 0.27, 0.04); D.rect(gg, 0.14, 2.22, 0.3, 0.27, 0.04); D.rect(gg, -0.48, 1.32, 0.34, 0.32, 0.04); D.rect(gg, 0.14, 1.32, 0.34, 0.32, 0.04);
  gg.fillStyle = ink(C.belt); D.rect(gg, -0.57, 1.66, 1.14, 0.12);
  gg.fillStyle = ink(C.brass, 'print'); for (const y of [1.95, 2.25, 2.55]) D.ell(gg, 0, y, 0.04, 0.04);
  arms(gg, ink, C.khaki, pose);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.74, 0.2, 0.16); D.ell(gg, 0, 3.06, 0.29, 0.33);
  // 1914 Service Dress cap: wide khaki crown, band, brown leather peak, brass badge
  gg.fillStyle = ink(C.khakiL); D.ell(gg, 0, 3.44, 0.42, 0.13); gg.fillStyle = ink(C.khaki); D.rect(gg, -0.33, 3.24, 0.66, 0.2, 0.05);
  gg.fillStyle = ink(C.brown); D.poly(gg, [[-0.34, 3.26], [0.34, 3.26], [0.3, 3.15], [-0.3, 3.15]]);
  gg.fillStyle = ink(C.brass, 'print'); D.ell(gg, 0, 3.35, 0.06, 0.07);
  eyes(gg, ink, 3.0); if (stash) stache(gg, ink, '#7a5a3a'); mouth(gg, ink, face, 2.86);
}
// the same British soldier seen from behind (the camera stands in the British trench): back of the cap and the head
function drawBritBack(gg, ink, { pose = {} } = {}) {
  gg.fillStyle = ink(C.brown); D.rect(gg, -0.39, 0, 0.36, 0.17, 0.06); D.rect(gg, 0.03, 0, 0.36, 0.17, 0.06);
  gg.fillStyle = ink(C.putt); D.rect(gg, -0.34, 0.12, 0.29, 0.55, 0.05); D.rect(gg, 0.05, 0.12, 0.29, 0.55, 0.05);
  gg.fillStyle = ink('#6a5a3a', 'print'); for (const y of [0.24, 0.38, 0.52]) { D.poly(gg, [[-0.34, y + 0.07], [-0.05, y], [-0.05, y + 0.03], [-0.34, y + 0.1]]); D.poly(gg, [[0.05, y + 0.07], [0.34, y], [0.34, y + 0.03], [0.05, y + 0.1]]); }
  gg.fillStyle = ink('#97845a'); D.rect(gg, -0.33, 0.62, 0.28, 0.72, 0.06); D.rect(gg, 0.05, 0.62, 0.28, 0.72, 0.06);
  gg.fillStyle = ink(C.khaki); D.rect(gg, -0.57, 1.22, 1.14, 1.6, 0.16);
  gg.fillStyle = ink(C.khakiD, 'print'); D.rect(gg, -0.015, 1.25, 0.03, 1.5);
  gg.fillStyle = ink(C.belt); D.rect(gg, -0.57, 1.66, 1.14, 0.12);
  arms(gg, ink, C.khaki, pose);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.74, 0.2, 0.16); D.ell(gg, -0.3, 3.05, 0.06, 0.09); D.ell(gg, 0.3, 3.05, 0.06, 0.09);
  gg.fillStyle = ink('#5a3a26'); D.ell(gg, 0, 3.06, 0.29, 0.33);
  gg.fillStyle = ink(C.khakiL); D.ell(gg, 0, 3.44, 0.42, 0.13); gg.fillStyle = ink(C.khaki); D.rect(gg, -0.33, 3.22, 0.66, 0.22, 0.05);
  gg.fillStyle = ink(C.khakiD, 'print'); D.rect(gg, -0.33, 3.24, 0.66, 0.04);
}
// generals (angry): German in field grey with red lapels and a peaked cap with red band; British staff with red cap band and tabs
function drawGeneral(gg, ink, { de = true, pose = {} } = {}) {
  const coat = de ? C.grey : C.khaki;
  gg.fillStyle = ink(de ? '#1f1a16' : C.brown); D.rect(gg, -0.37, 0, 0.33, 0.5, 0.06); D.rect(gg, 0.04, 0, 0.33, 0.5, 0.06);
  gg.fillStyle = ink(coat); D.poly(gg, [[-0.7, 0.4], [0.7, 0.4], [0.6, 2.82], [-0.6, 2.82]]);
  if (de) { gg.fillStyle = ink(C.red); D.poly(gg, [[-0.3, 2.82], [-0.06, 2.82], [-0.16, 2.2]]); D.poly(gg, [[0.3, 2.82], [0.06, 2.82], [0.16, 2.2]]); }
  else { gg.fillStyle = ink(C.belt); seg(gg, -0.5, 1.5, 0.45, 2.75, 0.1); D.rect(gg, -0.6, 1.45, 1.2, 0.12); gg.fillStyle = ink(C.red, 'print'); D.rect(gg, -0.24, 2.66, 0.14, 0.12); D.rect(gg, 0.1, 2.66, 0.14, 0.12); }
  gg.fillStyle = ink(C.gold, 'print'); for (const y of [1.2, 1.55, 1.9]) { D.ell(gg, -0.18, y, 0.04, 0.04); D.ell(gg, 0.18, y, 0.04, 0.04); }
  arms(gg, ink, coat, pose);
  gg.fillStyle = ink('#f0b8a0'); D.rect(gg, -0.1, 2.74, 0.2, 0.16); D.ell(gg, 0, 3.06, 0.3, 0.34);
  gg.fillStyle = ink('#d87060', 'print'); D.ell(gg, -0.17, 2.94, 0.07, 0.05); D.ell(gg, 0.17, 2.94, 0.07, 0.05);
  gg.fillStyle = ink(de ? C.grey : C.khakiL); D.ell(gg, 0, 3.44, 0.42, 0.13); gg.fillStyle = ink(C.red); D.rect(gg, -0.34, 3.24, 0.68, 0.18, 0.05);
  gg.fillStyle = ink(de ? '#1f1a16' : C.brown); D.poly(gg, [[-0.35, 3.26], [0.35, 3.26], [0.31, 3.15], [-0.31, 3.15]]);
  gg.fillStyle = ink(C.gold, 'print'); D.ell(gg, 0, 3.33, 0.06, 0.06);
  eyes(gg, ink, 3.02); brows(gg, ink, 3.12); stache(gg, ink, de ? '#5a5048' : '#e8e2d8', de); mouth(gg, ink, 'angry', 2.84);
}
const german = (name, o) => figure(name, (gg, ink) => drawGerman(gg, ink, o), { h: 4.05, w: o.wide ? 3.2 : 2.3, side: C.grey });
const brit = (name, o) => figure(name, (gg, ink) => (o.back ? drawBritBack : drawBrit)(gg, ink, o), { h: 3.95, w: o.wide ? 3.2 : 2.3, side: C.khaki });
const general = (name, o) => figure(name, (gg, ink) => drawGeneral(gg, ink, o), { h: 3.8, w: 2.3, side: o.de ? C.grey : C.khaki });

// a figure / a flat piece on its own hinge (staged: hidden until its cue, then it pops up with a paper sound)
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
const discPts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + 0.3); D.ell(g, 0, lift + r, r, r); }, { w: 2 * r + 0.2, h: lift + 2 * r + 0.1, name });
const discPaint = (ch, r, lift, col, bg = '#f6efe0') => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, bg, { lip: 1, shadow: 1 });
  P.draw((g) => { g.save(); g.translate(0, lift + r); g.scale(1, -1); g.font = `900 ${r * 1.55}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(ch, 0, r * 0.1); g.restore(); });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
const disc = (ch, r, lift, col, x, z, yaw = 0, o = {}) => piece(discPts(r, lift, 'disc ' + ch), discPaint(ch, r, lift, col), x, z, yaw, { res: 1.3, ...o });
const sign = (lines, o, x, z, yaw = 0, po = {}) => { const [p, pa] = signCard(lines, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };

// ---------------------------------------------------------------- props
// sandbag parapet; heads: a row of helmets / caps peeking over it (the far stretches of the trench)
function parapet(w, { rows = 3, heads = null, name = 'brustwehr' } = {}) {
  const top = rows * 0.44 + 0.06;
  return P2.drawnPiece((gg, ink) => {
    if (heads) for (let x = -w / 2 + 0.55; x < w / 2 - 0.4; x += 0.95) {
      gg.fillStyle = ink(C.skin); D.ell(gg, x, top + 0.12, 0.2, 0.22);
      if (heads === 'de') { gg.fillStyle = ink(C.cover); D.ell(gg, x, top + 0.3, 0.24, 0.16); gg.fillStyle = ink(C.steel); D.poly(gg, [[x - 0.04, top + 0.42], [x + 0.04, top + 0.42], [x, top + 0.68]]); }
      else { gg.fillStyle = ink(C.khakiL); D.ell(gg, x, top + 0.34, 0.28, 0.09); D.rect(gg, x - 0.22, top + 0.2, 0.44, 0.14, 0.04); gg.fillStyle = ink(C.brown); D.rect(gg, x - 0.22, top + 0.15, 0.44, 0.07, 0.02); }
      gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, x - 0.07, top + 0.08, 0.03, 0.035); D.ell(gg, x + 0.07, top + 0.08, 0.03, 0.035);
    }
    for (let r = 0; r < rows; r++) {
      const y = r * 0.44, off = r % 2 ? 0.45 : 0;
      for (let x = -w / 2 - off; x < w / 2 - 0.05; x += 0.9) {
        const x0 = Math.max(-w / 2, x), x1 = Math.min(w / 2, x + 0.86); if (x1 - x0 < 0.2) continue;
        gg.fillStyle = ink([C.bag, C.bagD, C.bagL][(r * 3 + Math.round(x * 2)) % 3 < 0 ? 0 : (r * 3 + Math.round((x + 9) * 2)) % 3]); D.rect(gg, x0, y, x1 - x0, 0.52, 0.2);
        gg.fillStyle = ink('#8a7650', 'print'); D.rect(gg, (x0 + x1) / 2 - 0.02, y + 0.12, 0.04, 0.28);
      }
    }
    gg.fillStyle = ink(C.snow, 'print'); for (let x = -w / 2 + 0.1; x < w / 2 - 0.3; x += 0.9) D.ell(gg, x + 0.4, top - 0.06, 0.3, 0.06);
  }, { w: w + 0.2, h: top + (heads ? 0.75 : 0.1), name });
}
// barbed wire: X pickets, a sagging wire with barbs
const wirePts = (w) => P2.fromDrawing((g) => {
  for (let x = -w / 2 + 0.2; x <= w / 2 - 0.2 + 1e-6; x += (w - 0.4) / 2) { g.save(); g.translate(x, 0.55); g.rotate(0.45); D.rect(g, -0.05, -0.6, 0.1, 1.25); g.rotate(-0.9); D.rect(g, -0.05, -0.6, 0.1, 1.25); g.restore(); }
  g.lineWidth = 0.07; g.beginPath(); g.moveTo(-w / 2 + 0.1, 0.95); for (let k = 1; k <= 8; k++) g.lineTo(-w / 2 + 0.1 + k * (w - 0.2) / 8, k % 2 ? 0.55 : 0.95); g.stroke();
  g.beginPath(); g.moveTo(-w / 2 + 0.1, 0.35); g.lineTo(w / 2 - 0.1, 0.35); g.stroke(); }, { w: w + 0.2, h: 1.25, name: 'draht' });
const wirePaint = (w) => (P) => { plain('#7a5a3a')(P);
  P.layer((g) => { g.lineWidth = 0.05; g.beginPath(); g.moveTo(-w / 2 + 0.1, 0.95); for (let k = 1; k <= 8; k++) g.lineTo(-w / 2 + 0.1 + k * (w - 0.2) / 8, k % 2 ? 0.55 : 0.95); g.stroke(); g.beginPath(); g.moveTo(-w / 2 + 0.1, 0.35); g.lineTo(w / 2 - 0.1, 0.35); g.stroke(); }, '#3a3836', { lip: 0.3 });
  P.layer((g) => { for (let k = 0; k < 9; k++) { const x = -w / 2 + 0.3 + k * (w - 0.6) / 8; g.fillRect(x - 0.06, 0.32, 0.12, 0.06); g.fillRect(x - 0.03, 0.28, 0.06, 0.14); } }, '#3a3836', { lip: 0.2 }); };
// the Christmas tree with candles (on a long trunk: it stands behind the parapet, the crown shows over the sandbags)
const TREE_FL = [[-0.42, 1.7], [0.4, 1.7], [-0.28, 2.14], [0.3, 2.14], [0, 2.52]];
const treePiece = (trunk = 1.75, name = 'baum') => { const [pts, paint] = P2.drawnPiece((gg, ink) => {
    const o = trunk - 1.75;
    gg.fillStyle = ink('#5a3e2a'); D.rect(gg, -0.07, 0, 0.14, trunk);
    gg.fillStyle = ink(C.fir); D.poly(gg, [[-0.64, 1.55 + o], [0.64, 1.55 + o], [0, 2.4 + o]]);
    gg.fillStyle = ink(C.firM); D.poly(gg, [[-0.5, 2.0 + o], [0.5, 2.0 + o], [0, 2.8 + o]]);
    gg.fillStyle = ink(C.firL); D.poly(gg, [[-0.36, 2.42 + o], [0.36, 2.42 + o], [0, 3.1 + o]]);
    gg.fillStyle = ink(C.gold); D.poly(gg, starPoly(0, 3.14 + o, 0.17, 0.07));
    for (const [x, y] of TREE_FL) { gg.fillStyle = ink(C.candle); D.rect(gg, x - 0.035, y + o - 0.08, 0.07, 0.16); gg.fillStyle = ink(C.flame); D.ell(gg, x, y + o + 0.13, 0.045, 0.075); }
  }, { w: 1.5, h: trunk + 1.55, name });
  return [pts, (P) => { paint(P); P.glow((g) => { const o = trunk - 1.75; for (const [x, y] of TREE_FL) { g.beginPath(); g.ellipse(x, y + o + 0.13, 0.06, 0.09, 0, 0, 7); g.fill(); } g.globalAlpha = 0.7; g.beginPath(); starPoly(0, 3.14 + o, 0.17, 0.07).forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill(); }); }]; };
// music notes on a stick (they glow a little at night)
const NOTES = [[-0.62, 1.72], [0.1, 2.12], [0.72, 1.76]];
const notesPiece = (col = '#f2dc8a') => { const [pts, paint] = P2.drawnPiece((gg, ink) => {
    gg.fillStyle = ink('#7a5a36'); D.rect(gg, 0.04, 0, 0.1, 2.06); D.rect(gg, -0.84, 1.62, 1.85, 0.06);
    gg.fillStyle = ink(col); for (const [x, y] of NOTES) { D.ell(gg, x, y, 0.17, 0.13); D.rect(gg, x + 0.11, y, 0.06, 0.62); D.poly(gg, [[x + 0.11, y + 0.62], [x + 0.38, y + 0.42], [x + 0.36, y + 0.33], [x + 0.17, y + 0.5]]); }
  }, { w: 2.2, h: 2.9, name: 'noten' });
  return [pts, (P) => { paint(P); P.glow((g) => { g.globalAlpha = 0.55; for (const [x, y] of NOTES) { g.beginPath(); g.ellipse(x, y, 0.17, 0.13, 0, 0, 7); g.fill(); g.fillRect(x + 0.11, y, 0.06, 0.62); } }); }]; };
// flags: German Empire black-white-red, Union Jack (cloth toward the middle of the frame: dir +1 = right of the pole)
const FY = 3.55;   // bottom of the cloth: above the helmets
const flagPts = (dir) => P2.fromDrawing((g) => { D.rect(g, -0.06, 0, 0.12, FY + 1.25); D.ell(g, 0, FY + 1.28, 0.1, 0.1); D.rect(g, dir > 0 ? 0 : -1.7, FY, 1.7, 1.08); }, { w: 3.7, h: FY + 1.45, name: 'flagge' });
const flagDE = (dir) => (P) => { plain('#6a5038')(P); const x0 = dir > 0 ? 0.06 : -1.7, W = 1.64;
  P.layer((g) => { g.fillRect(x0, FY + 0.72, W, 0.36); }, '#1a1a1a', { lip: 0.4 }); P.layer((g) => { g.fillRect(x0, FY + 0.36, W, 0.36); }, '#f4f2ec', { lip: 0.4 }); P.layer((g) => { g.fillRect(x0, FY, W, 0.36); }, '#c8302a', { lip: 0.4 }); };
const flagUK = (dir) => (P) => { plain('#6a5038')(P); const x0 = dir > 0 ? 0.06 : -1.7, W = 1.64, y0 = FY, Hh = 1.08, cx = x0 + W / 2, cy = y0 + Hh / 2;
  P.layer((g) => { g.fillRect(x0, y0, W, Hh); }, '#1f3a7a', { lip: 0.4 });
  P.draw((g) => { g.save(); g.beginPath(); g.rect(x0, y0, W, Hh); g.clip(); g.lineCap = 'butt';
    const diag = (w, c) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 + W, y0 + Hh); g.moveTo(x0, y0 + Hh); g.lineTo(x0 + W, y0); g.stroke(); };
    diag(0.22, '#f4f2ec'); diag(0.075, '#c8302a');
    g.fillStyle = '#f4f2ec'; g.fillRect(cx - 0.18, y0, 0.36, Hh); g.fillRect(x0, cy - 0.18, W, 0.36);
    g.fillStyle = '#c8302a'; g.fillRect(cx - 0.11, y0, 0.22, Hh); g.fillRect(x0, cy - 0.11, W, 0.22); g.restore(); }); };
// a jagged burst with "!!" (the generals are furious)
const burstPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 1.7); const n = 10, cy = 2.2; g.beginPath(); for (let i = 0; i < 2 * n; i++) { const a = i * Math.PI / n, rr = i % 2 ? 0.7 : 1.15; g.lineTo(Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.closePath(); g.fill(); }, { w: 2.5, h: 3.45, name: 'knall' });
const burstPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { const n = 10, cy = 2.2; g.beginPath(); for (let i = 0; i < 2 * n; i++) { const a = i * Math.PI / n, rr = i % 2 ? 0.62 : 1.05; g.lineTo(Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.closePath(); g.fill(); }, '#f2c230', { lip: 1, shadow: 1 });
  lettered('!!', { size: 0.8, y: 2.2 / 3.45, col: C.red, maxW: 0.3 })(P); };
// the swapped things: a packet of cigarettes, brass uniform buttons
const cigPts = P2.fromDrawing((g) => { D.rect(g, -0.05, 0, 0.1, 1.4); D.rect(g, -0.36, 1.3, 0.72, 0.5, 0.05); for (const x of [-0.18, 0, 0.18]) D.rect(g, x - 0.05, 1.75, 0.1, 0.32); }, { w: 0.9, h: 2.15, name: 'zigaretten' });
const cigPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { for (const x of [-0.18, 0, 0.18]) g.fillRect(x - 0.045, 1.72, 0.09, 0.33); }, '#f8f4ea', { lip: 0.5 });
  P.layer((g) => { g.beginPath(); g.roundRect(-0.36, 1.3, 0.72, 0.5, 0.05); g.fill(); }, '#e2cf9a', { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-0.36, 1.48, 0.72, 0.13); }, C.red, { lip: 0.3 }); };
const BTN = [[-0.32, 1.52], [0, 1.66], [0.32, 1.52]];
const btnPts = P2.fromDrawing((g) => { D.rect(g, -0.05, 0, 0.1, 1.6); for (const [x, y] of BTN) D.ell(g, x, y, 0.17, 0.17); }, { w: 1.05, h: 1.9, name: 'knoepfe' });
const btnPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { for (const [x, y] of BTN) { g.beginPath(); g.arc(x, y, 0.16, 0, 7); g.fill(); } }, C.brass, { lip: 1, shadow: 1 });
  P.layer((g) => { for (const [x, y] of BTN) { g.beginPath(); g.arc(x, y, 0.08, 0, 7); g.fill(); } }, '#a88a30', { lip: 0.2 }); };
// a brown leather football with laces, on a thin stick (it bounces)
const ballPts = P2.fromDrawing((g) => { D.rect(g, -0.03, 0, 0.06, 0.7); D.ell(g, 0, 0.98, 0.33, 0.33); }, { w: 0.8, h: 1.35, name: 'ball' });
const ballPaint = (P) => { plain('#5a4430')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, 0.98, 0.32, 0, 7); g.fill(); }, '#8a5a30', { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-0.02, 0.8, 0.04, 0.36); for (let k = 0; k < 4; k++) g.fillRect(-0.08, 0.85 + k * 0.08, 0.16, 0.025); g.fillRect(-0.3, 0.97, 0.6, 0.025); }, '#e8d4a8', { lip: 0.2 }); };
// a calendar page 1915, the "Verboten!" order, a gold star, a trench ladder
const calPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 1.0); D.rect(g, -0.85, 0.9, 1.7, 1.9, 0.08); }, { w: 1.9, h: 2.9, name: 'kalender' });
const calPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.roundRect(-0.8, 0.95, 1.6, 1.8, 0.06); g.fill(); }, '#f7f0de', { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-0.8, 2.3, 1.6, 0.45); }, C.red, { lip: 0.4 });
  P.layer((g) => { for (const x of [-0.45, 0, 0.45]) { g.beginPath(); g.arc(x, 2.62, 0.05, 0, 7); g.fill(); } }, '#3a2a1e', { lip: 0.1 });
  lettered('1915', { size: 0.62, y: 1.6 / 2.9, col: C.ink, maxW: 0.72 })(P); };
const starPts = P2.fromDrawing((g) => { D.rect(g, -0.06, 0, 0.12, 1.58); D.poly(g, starPoly(0, 1.75, 0.62, 0.27)); }, { w: 1.4, h: 2.45, name: 'stern' });
const starPaint = (P) => { plain('#7a5a36')(P); P.layer((g) => { g.beginPath(); starPoly(0, 1.75, 0.58, 0.25).forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill(); }, '#f2cc50', { lip: 1, shadow: 1 });
  P.glow((g) => { g.globalAlpha = 0.85; g.beginPath(); starPoly(0, 1.75, 0.58, 0.25).forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill(); }); };
const ladderPaint = (P) => { plain('#3a3026')(P); P.layer((g) => { g.fillRect(-0.5, 0, 0.13, 3.0); g.fillRect(0.37, 0, 0.13, 3.0); for (let y = 0.35; y < 2.9; y += 0.5) g.fillRect(-0.45, y, 0.9, 0.11); }, C.wood, { lip: 1, shadow: 1 }); };
const ladderPts = P2.fromDrawing((g) => { D.rect(g, -0.5, 0, 0.13, 3.0); D.rect(g, 0.37, 0, 0.13, 3.0); for (let y = 0.35; y < 2.9; y += 0.5) D.rect(g, -0.45, y, 0.9, 0.11); }, { w: 1.2, h: 3.1, name: 'leiter' });
// a speech bubble on a stick
const bubbleSay = (txt, w = 2.3) => { const h = 1.25, post = 0.5;
  const pts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, post + 0.2); D.ell(g, 0, post + h / 2 + 0.15, w / 2, h / 2); D.poly(g, [[-0.35, post + 0.3], [0.1, post + 0.3], [-0.5, 0.15]]); }, { w: w + 0.3, h: post + h + 0.4, name: 'sprechblase' });
  return [pts, (P) => { plain('#8a7a66')(P); P.layer((g) => { g.beginPath(); g.ellipse(0, post + h / 2 + 0.15, w / 2 - 0.06, h / 2 - 0.06, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(-0.3, post + 0.32); g.lineTo(0.05, post + 0.32); g.lineTo(-0.45, 0.2); g.closePath(); g.fill(); }, '#fbf7ee', { lip: 1, shadow: 1 });
    lettered(txt, { size: 0.5, y: (post + h / 2 + 0.15) / (post + h + 0.4), col: C.ink, maxW: (w * 0.62) / (w + 0.3) })(P); }]; };

// ---------------------------------------------------------------- the world (stands before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
// both trench lines: the front parapet and two farther stretches behind it (helmets / caps peeking over them)
const PW = 5.4;
add(H.popup(...parapet(PW), { x: 0, z: GZ, yaw: 0, res: 1.2 }));
for (const s of [-1, 1]) { add(H.popup(...parapet(PW, { heads: 'de', name: 'brustwehr de ' + s }), { x: s * (PW - 0.05), z: GZ - 0.05, yaw: 0, res: 0.9 }));   // the line runs on: helmets over the sandbags
  add(H.popup(...parapet(PW, { name: 'brustwehr gb ' + s }), { x: s * (PW - 0.05), z: BZ + 0.05, yaw: 0, res: 0.9 }));
  add(H.popup(...parapet(PW, { rows: 2, name: 'parados ' + s }), { x: s * (PW - 0.05), z: BZ + 1.75, yaw: 0, res: 0.9 })); }
add(H.popup(...parapet(PW), { x: 0, z: BZ, yaw: 0, res: 1.2 }));
add(H.popup(...parapet(PW, { rows: 2, name: 'parados' }), { x: 0, z: BZ + 1.7, yaw: 0, res: 1.2 }));   // the low rear wall of the British trench
// barbed wire in no-man's-land
for (const [x, z, w, yaw] of [[-2.6, -3.5, 2.4, 0.08], [0.3, -3.7, 2.6, 0], [3.1, -3.4, 2.4, -0.08], [-3.4, 1.5, 2.2, 0.05], [3.5, 1.4, 2.2, -0.05], [-0.6, -8.6, 3.2, 0]])
  add(H.popup(wirePts(w), wirePaint(w), { x, z, yaw, res: 1.2 }));
// shattered trees and a low ridge far behind (no ruins of people, only of trees)
const ridgePaint = (P) => { P.gradient('#7a7264', '#5a5448', 0.6); P.felt(0.5); P.marks('dot', { color: '#e8ecee', alpha: 0.5, size: 0.08, density: 0.5 }); P.innerShade('#2a2620', { alpha: 0.3, blurPx: 10 }); };
for (let k = 0; k < 3; k++) add(H.popup(P2.roughen(P2.shape.mound(P2.rng(70 + k), { w: 12, h: 2.0 + (k % 2) * 0.8, lobes: 3, depth: 0.2 }), P2.rng(80 + k)), ridgePaint, { x: -10 + k * 10, z: -17.5, yaw: 0, res: 0.7 }));
const stumpPts = (hh, s) => P2.roughen(P2.fromDrawing((g) => { D.poly(g, [[-0.22, 0], [0.22, 0], [0.16, hh - 0.3], [0.24, hh], [0.06, hh - 0.25], [-0.04, hh + 0.1], [-0.12, hh - 0.35], [-0.18, hh - 0.1]]); D.poly(g, [[0.1, hh * 0.55], [0.75, hh * 0.72], [0.7, hh * 0.78], [0.1, hh * 0.65]]); }, { w: 1.7, h: hh + 0.3, name: 'stumpf' }), P2.rng(s), { amp: 0.02 });
const stumpPaint = (P) => { P.gradient('#5e5242', '#3e362c', 0.5); P.felt(0.5); P.marks('dot', { color: '#e8ecee', alpha: 0.4, size: 0.05, density: 0.3 }); };
for (const [x, z, hh] of [[-8.5, -14, 4.2], [-5.0, -15.5, 3.0], [-1.6, -15, 4.6], [2.4, -14.6, 3.4], [6.2, -15.2, 4.0], [9.0, -13.6, 2.8], [-3.2, -9.5, 2.6], [3.8, -10.5, 3.2]]) add(H.popup(stumpPts(hh, Math.round(hh * 10)), stumpPaint, { x, z, yaw: 0.05 * Math.sign(x) }));
// headquarters: a panelled wall with the big map of the front, the table
const wallPts = P2.fromDrawing((g) => { D.rect(g, -6.5, 0, 13, 5.4); }, { w: 13.2, h: 5.5, name: 'wand' });
add(H.popup(wallPts, (P) => { plain(C.wall)(P); P.felt(0.6);
  P.layer((g) => { for (let x = -6.2; x < 6.5; x += 1.3) g.fillRect(x, 0.2, 0.06, 5.0); g.fillRect(-6.5, 1.0, 13, 0.08); }, '#6e5f48', { lip: 0.2 });
  P.layer((g) => { g.fillRect(-3.7, 1.5, 7.4, 3.3); }, '#eadfc4', { lip: 1, shadow: 1 });
  P.layer((g) => { g.lineWidth = 0.09; g.beginPath(); g.moveTo(-1.0, 1.7); g.bezierCurveTo(-0.4, 2.6, -1.4, 3.4, -0.6, 4.6); g.stroke(); }, '#2a2a6a', { lip: 0.1 });
  P.layer((g) => { g.lineWidth = 0.09; g.beginPath(); g.moveTo(-0.6, 1.7); g.bezierCurveTo(0.0, 2.6, -1.0, 3.4, -0.2, 4.6); g.stroke(); }, C.red, { lip: 0.1 });
  P.layer((g) => { for (const [x, y, w, h] of [[-3.2, 2.0, 1.4, 0.9], [1.4, 3.2, 1.8, 1.1], [1.0, 1.8, 1.2, 0.7], [-3.0, 3.6, 1.2, 0.8]]) g.fillRect(x, y, w, h); }, '#c9d8b0', { lip: 0.1 });
  P.layer((g) => { for (const [x, y] of [[-2.4, 2.6], [2.2, 3.9], [1.6, 2.1]]) { g.beginPath(); g.arc(x, y, 0.1, 0, 7); g.fill(); } }, '#3a2a1e', { lip: 0.1 }); },
  { x: HQ.x, z: HQ.z - 3.2, yaw: 0, res: 0.9 }));
const tablePts = P2.fromDrawing((g) => { D.rect(g, -3.1, 0, 0.3, 1.5); D.rect(g, 2.8, 0, 0.3, 1.5); D.rect(g, -3.3, 1.15, 6.6, 0.45, 0.04); D.rect(g, -2.0, 1.55, 1.8, 0.12); D.rect(g, 0.5, 1.55, 2.2, 0.1); }, { w: 6.8, h: 1.75, name: 'tisch' });
add(H.popup(tablePts, (P) => { plain(C.woodD)(P); P.layer((g) => { g.fillRect(-3.3, 1.15, 6.6, 0.45); }, C.wood, { lip: 1, shadow: 1 }); P.layer((g) => { g.fillRect(-2.0, 1.55, 1.8, 0.12); g.fillRect(0.5, 1.55, 2.2, 0.1); }, '#f4ecd8', { lip: 0.6, shadow: 1 }); },
  { x: HQ.x, z: HQ.z + 0.6, yaw: 0, res: 1.1 }));
// snowy firs at the edges of the headquarters and the end card
const firPts = P2.fromDrawing((g) => { D.rect(g, -0.15, 0, 0.3, 1.0); D.poly(g, [[-1.2, 0.8], [1.2, 0.8], [0, 4.2]]); }, { w: 2.6, h: 4.3, name: 'tanne' });
const firPaint = (P) => { P.gradient('#46784a', '#2a4a30', 0.4); P.felt(0.5); P.marks('leaf', { color: '#6a9a6a', alpha: 0.7, size: 0.12, angle: 0.5 }); P.marks('dot', { color: '#f4f6f8', alpha: 0.8, size: 0.09, density: 0.6 });
  P.layer((g) => { g.fillRect(-0.15, 0, 0.3, 0.85); }, '#5a3e2a', { lip: 0.5 }); P.innerShade('#1a2a1a', { alpha: 0.35, blurPx: 8 }); };
for (const [x, z] of [[HQ.x - 7.6, HQ.z - 1.5], [HQ.x + 7.6, HQ.z - 1.5], [END.x - 7.4, END.z - 3.5], [END.x + 7.4, END.z - 3.5], [END.x - 6.0, END.z - 5.5], [END.x + 6.0, END.z - 5.5], [END.x - 3.6, END.z - 6.2], [END.x - 1.2, END.z - 6.6], [END.x + 1.2, END.z - 6.6], [END.x + 3.6, END.z - 6.2]]) add(H.popup(firPts, firPaint, { x, z, yaw: 0.05 }));

// ---------------------------------------------------------------- the staged cast, scene by scene
const G_AT = (dx, b = 0.8) => [dx, GZ - b], B_AT = (dx, f = 0.8) => [dx, BZ + f];
const DXS = [-1.6, 0.05, 1.6];
// Germans behind their parapet (neutral faces), the British seen from behind in their trench
const GN = DXS.map((dx, i) => stand(german('Deutscher ' + i, { face: 'flat', stash: i === 1 }), ...G_AT(dx), 0, { h: 4.3 }));
const BN = DXS.map((dx, i) => stand(brit('Brite ' + i, { back: true }), ...B_AT(dx), 0, { h: 4.3 }));
// singing Germans (hook, singen)
const GS = DXS.map((dx, i) => stand(german('Saenger ' + i, { face: 'sing', stash: i === 1 }), ...G_AT(dx), 0, { h: 4.3 }));
// hook: the notes over the German line
const H_notesG = piece(...notesPiece(), 0.9, GZ - 0.35, 0, { res: 1.4 }); H.glowing(H_notesG.group); H_notesG.lift = 2.5;
// graeben: the year, the two flags
const H_year = sign(['Dezember 1914'], { w: 4.6, h: 1.3, post: 1.7, size: 0.72, accent: C.red }, -0.5, -1.4, 0);
const H_flagDE = piece(flagPts(1), flagDE(1), -3.3, GZ - 0.5, 0, { res: 1.4 });
const H_flagUK = piece(flagPts(-1), flagUK(-1), 3.2, BZ + 0.45, 0, { res: 1.4 });
// niemandsland: the sign
const H_nml = sign(['Niemandsland'], { w: 4.6, h: 1.25, post: 1.4, size: 0.72, col: '#ece6d8', accent: '#5a5a5a' }, 0, -2.0, 0);
// baeume: "Heiligabend", two candle trees on the German parapet (lamps: warm pools at night)
const H_heilig = sign(['Heiligabend'], { w: 3.4, h: 1.0, post: 4.25, size: 0.58, accent: C.red }, 0.1, GZ - 1.5, 0);
const TREES = [-0.8, 0.85].map((dx, i) => { const h = piece(...treePiece(1.75, 'baum ' + i), ...G_AT(dx, 0.3), 0, { res: 1.6 }); H.glowing(h.group); return h; });
const LAMPS = [];
for (const dx of [-0.8, 0.85]) { H.lamp(dx, 2.9, GZ + 0.5, 0.3, 6); LAMPS.push('baeume'); }
// singen: the song sheet over the Germans, notes over the British (they sing back)
const H_stille = sign(['Stille Nacht'], { w: 3.4, h: 1.15, post: 4.3, size: 0.66, col: '#f6efe0', accent: C.fir }, -1.1, GZ - 1.5, 0);
const H_notesB = piece(...notesPiece('#f6e8b8'), 0.2, BZ + 0.45, 0, { res: 1.4 }); H.glowing(H_notesB.group); H_notesB.lift = 2.5;
// klettern: one German and one Briton climb out, hands open and empty
const H_kG = stand(german('Deutscher klettert', { face: 'smile', pose: { l: 'up', r: 'up' } }), ...G_AT(1.6), 0, { h: 4.3 });
const H_kB = stand(brit('Brite klettert', { back: true, pose: { l: 'up', r: 'up' } }), ...B_AT(-1.6), 0, { h: 4.3 });
// hand (Christmas morning): they walk toward each other and shake hands in the middle
const H_hG = stand(german('Deutscher Hand', { face: 'smile', stash: true, wide: true, pose: { r: 'out' } }), -1.95, HZ, 0.08, { h: 4.3 });
const H_hB = stand(brit('Brite Hand', { face: 'smile', wide: true, pose: { l: 'out' } }), 1.95, HZ + 0.12, -0.08, { h: 4.3 });
// tauschen: bread in the German's hands, then cigarettes and buttons
const H_tG = stand(german('Deutscher Brot', { face: 'smile', pose: { l: 'hold', r: 'hold' }, bread: true }), -1.25, HZ, 0.1, { h: 4.3 });
const H_tB = stand(brit('Brite tauscht', { face: 'smile', stash: true, wide: true, pose: { l: 'out' } }), 1.25, HZ, -0.1, { h: 4.3 });
const H_cig = piece(cigPts, cigPaint, -0.1, HZ + 0.4, 0.0, { res: 1.6, scale: 1.3 }); H_cig.lift = 0.3;
const H_btn = piece(btnPts, btnPaint, 0.42, HZ + 0.55, 0.0, { res: 1.6, scale: 1.3 }); H_btn.lift = 0.55;
// fussball: four players, the leather ball bounces between them
const FB = [[german('Spieler 1', { face: 'smile', pose: { l: 'up', r: 'down' } }), -2.6, HZ - 1.2, 0.12], [german('Spieler 2', { face: 'smile', stash: true }), -1.15, HZ + 0.3, 0.06],
  [brit('Spieler 3', { face: 'smile' }), 1.15, HZ + 0.2, -0.06], [brit('Spieler 4', { face: 'smile', stash: true, pose: { l: 'down', r: 'up' } }), 2.6, HZ - 1.2, -0.12]].map(([f, x, z, y]) => stand(f, x, z, y, { h: 4.3 }));
const H_ball = piece(ballPts, ballPaint, 0, HZ + 1.0, 0, { res: 1.8, scale: 1.35 });
// generaele + verboten: two furious generals behind the map table; "!!", the 1915 calendar, "Verboten!"
const H_genDE = stand(general('General DE', { de: true, pose: { l: 'fist', r: 'down' } }), HQ.x - 1.5, HQ.z - 0.7, 0.06, { h: 4.3 });
const H_genGB = stand(general('General GB', { de: false, pose: { l: 'down', r: 'fist' } }), HQ.x + 1.5, HQ.z - 0.7, -0.06, { h: 4.3 });
const H_burst = piece(burstPts, burstPaint, HQ.x, HQ.z - 0.3, 0.0, { res: 1.3 }); H_burst.lift = 1.9;
const H_1915 = piece(calPts, calPaint, HQ.x, HQ.z - 2.4, 0, { res: 1.6 }); H_1915.lift = 2.7;
const H_verb = sign(['Verboten!'], { w: 3.4, h: 1.15, post: 0.55, size: 0.66, col: '#f6efe0', ink: C.red, accent: C.red }, HQ.x, HQ.z + 1.5, 0.0);
// nie: the empty German parapet at night, one tree still burning; a star on "Weihnachten"
const H_star = piece(starPts, starPaint, ...G_AT(-0.8, 0.1), 0, { res: 1.6 }); H.glowing(H_star.group); H_star.lift = 2.3;
// frage: the British parapet, a ladder leaning on it, a soldier; "?"
const H_ladder = piece(ladderPts, ladderPaint, ...B_AT(-0.7, 0.3), 0, { res: 1.4 });
const H_fB = stand(brit('Brite Frage', { back: true }), ...B_AT(0.85), 0, { h: 4.3 });
const H_frage = disc('?', 0.75, 3.7, '#1f4f7a', ...B_AT(-0.35, 0.1), 0, { res: 1.4 });
// cta: a German and a Briton side by side, a candle tree between them, the podcast logo, "Link in der Bio"
const H_zG = stand(german('Deutscher Ende', { face: 'smile', stash: true }), END.x - 2.4, END.z + 1.0, 0.06, { h: 4.3 });
const H_zB = stand(brit('Brite Ende', { face: 'smile' }), END.x + 2.4, END.z + 1.0, -0.06, { h: 4.3 });
const H_zTree = piece(...treePiece(0.4, 'baum ende'), END.x, END.z + 1.3, 0, { res: 1.6, scale: 1.25 }); H.glowing(H_zTree.group);
H.lamp(END.x, 2.4, END.z + 2.2, 0.6, 6); LAMPS.push('cta');
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const H_logo = piece(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); },
  END.x + 0.1, END.z - 1.8, 0.0, { res: 2.2 });
const H_bio = sign(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.red }, END.x - 0.2, END.z + 4.4, 0.0);

// ---------------------------------------------------------------- life: light snow
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 34, wind: [0.3, 0.1] });
life.motes({ count: 70, colors: ['#ffffff', '#eef2f6'], size: [0.04, 0.07], speed: [0.2, 0.5], height: [0.4, 5.0], rise: -0.25 });
const LIFE0 = new THREE.Vector3(0, 0, 0);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = GS;
H.cue(0.05, () => {
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  for (const h of FIRST) H.fold(h, true, 0.3);
});
// [handle, cue (film time, null = stands from the pre-roll), visible from, visible until]
const pre = (h, id, until = id) => [h, S0(id) - 0.6, S0(id), S1(until)];        // stands silently when the shot opens
const pop = (h, id, key, lead = LEAD, until = id) => [h, V(id, key, lead), 0, S1(until)];   // pops on its word
const also = (h, id, until = id) => [h, null, S0(id), S1(until)];                 // already up: visible again in a later shot
const STAGED = [
  // enno 05.12.: not everything pops. Figures and setting already stand at the cut; only what the voice newly brings in pops on its word.
  ...GS.map((h) => [h, null, 0, S1('hook')]), pop(H_notesG, 'hook', 'singt'),
  ...GN.map((h) => pre(h, 'graeben', 'baeume')), ...BN.map((h) => pre(h, 'graeben', 'niemandsland')),
  pre(H_year, 'graeben'), pop(H_flagDE, 'graeben', 'deutsche'), pop(H_flagUK, 'graeben', 'briten'),
  pop(H_nml, 'niemandsland', 'niemandsland', LEAD, 'niemandsland'),
  pre(H_heilig, 'baeume'), ...TREES.map((h, i) => pop(h, 'baeume', 'baeume', LEAD - i * 0.16, 'klettern')),
  ...GS.map((h) => also(h, 'singen')), ...BN.map((h) => also(h, 'singen')), also(H_notesG, 'singen'),
  pop(H_stille, 'singen', 'stille'), pop(H_notesB, 'singen', 'zurueck'),
  also(H_flagDE, 'singen', 'klettern'), also(H_flagUK, 'singen', 'klettern'),
  ...GN.slice(0, 2).map((h) => also(h, 'klettern')), ...BN.slice(1).map((h) => also(h, 'klettern')), pre(H_kG, 'klettern'), pre(H_kB, 'klettern'),
  also(H_nml, 'klettern', 'hand'),
  pre(H_hG, 'hand'), pre(H_hB, 'hand'),
  pre(H_tG, 'tauschen'), pre(H_tB, 'tauschen'), pop(H_cig, 'tauschen', 'zigaretten'), pop(H_btn, 'tauschen', 'knoepfe'),
  ...FB.map((h) => pre(h, 'fussball')), pre(H_ball, 'fussball'),
  pre(H_genDE, 'generaele', 'verboten'), pre(H_genGB, 'generaele', 'verboten'), pop(H_burst, 'generaele', 'wuetend'),
  pop(H_1915, 'verboten', 'jahr'), pop(H_verb, 'verboten', 'verboten'),
  also(TREES[0], 'nie'), pop(H_star, 'nie', 'weihnachten'),
  ...(SC.frage ? [pre(H_ladder, 'frage'), pre(H_fB, 'frage'), pop(H_frage, 'frage', 'getraut')] : []),   // the question is optional
  [H_zG, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_zB, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_zTree, S0('cta') - 0.6, S0('cta'), S1('cta') + 1],
  [H_logo, V('cta', 'podcast', LEAD + 0.1), 0, S1('cta') + 1], [H_bio, V('cta', 'link', LEAD), 0, S1('cta') + 1],
];
for (const s of STAGED) if (s[1] != null || s[2] === 0) s[0]._vis0 = Math.min(s[0]._vis0 ?? 1e9, s[2] || s[1] || 0);
const CUED = new Set();
for (const [h, t] of STAGED) if (t != null && !CUED.has(h)) { CUED.add(h); H.cue(t, () => {
  if (t < (h._vis0 ?? 0) - 0.3) { h.onStart = null; h.reset(1); }
  else H.fold(h, true);
}); }
const VIS = new Map(); for (const [h, t, a, b] of STAGED) { const from = a || t || 0; (VIS.get(h) || VIS.set(h, []).get(h)).push([from, b]); }
const ease = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
const lin = (a, b, t) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
const hop = (t, a, d = 0.42, hgt = 0.45) => (t > a && t < a + d ? Math.sin((t - a) / d * Math.PI) * hgt : 0);
// lamps: candle pools only where a lit tree stands in the shot, with a soft flicker
const lampOn = (tag, t) => (tag === 'baeume' ? (t >= V('baeume', 'baeume', LEAD) && t < S1('klettern')) || (t >= S0('nie') && t < S1('nie')) : t >= S0('cta'));
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // the notes sway over the singers
  for (const [i, h] of [H_notesG, H_notesB].entries()) place(h, 0.12 * Math.sin(t * 1.6 + i), 0, h.lift + 0.15 * Math.sin(t * 2.1 + i * 2));
  // singers bob gently
  for (const [i, h] of GS.entries()) place(h, 0, 0, 0.04 * Math.max(0, Math.sin(t * 4 + i)));
  // candle flames flicker
  for (const h of [...TREES, H_zTree]) h.group.scale.setScalar(1 + 0.012 * Math.sin(t * 23 + h.base[0]));
  // klettern: up over the sandbags, a step forward, down onto the frozen ground; both walk toward the middle
  { const a = V('klettern', 'klettern', 0.1), s = (k) => ease(a + k[0], a + k[1], t);
    const up = s([0, 0.45]), fw = s([0.45, 1.25]), dn = s([1.0, 1.4]), mid = s([1.3, 2.6]);
    place(H_kG, -0.5 * mid, 1.7 * fw + 1.0 * mid, 1.45 * up - 1.45 * dn);
    place(H_kB, 0.5 * mid, -1.8 * fw - 1.0 * mid, 1.45 * up - 1.45 * dn); }
  // hand: they walk toward each other (a little hop per step) and the hands meet on "Hand"
  { const m = ease(S0('hand') + 0.15, V('hand', 'hand', 0.05), t), st = m < 1 ? 0.06 * Math.abs(Math.sin(t * 9)) : 0;
    place(H_hG, 0.65 * m, 0, st); place(H_hB, -0.65 * m, 0, st); }
  // tauschen: the swapped things float at hand height
  place(H_cig, 0, 0, H_cig.lift + 0.05 * Math.sin(t * 2.2)); place(H_btn, 0, 0, H_btn.lift + 0.05 * Math.sin(t * 2.6 + 1));
  // fussball: the ball bounces from side to side, the players hop
  { const u = (t - S0('fussball')) * 1.4; const x = 1.0 * Math.sin(u * Math.PI * 0.5); place(H_ball, x, 0, 0.9 * Math.abs(Math.sin(u * Math.PI)));
    for (const [i, h] of FB.entries()) place(h, 0, 0, 0.12 * Math.max(0, Math.sin(t * 6 + i * 1.7))); }
  // generals: shaking with anger after "wuetend"; the burst over the table
  { const k = t > V('generaele', 'wuetend', 0.05) ? 1 : 0, sh = 0.04 * k * Math.sin(t * 31);
    place(H_genDE, sh, 0, 0); place(H_genGB, -sh, 0, 0); place(H_burst, 0, 0, H_burst.lift); }
  place(H_star, 0, 0, H_star.lift + 0.06 * Math.sin(t * 1.5)); place(H_1915, 0, 0, H_1915.lift);
  // cta: both hop once on "Weltkrieg"
  place(H_zG, 0, 0, hop(t, V('cta', 'weltkrieg', 0.05), 0.45, 0.3)); place(H_zB, 0, 0, hop(t, V('cta', 'weltkrieg', -0.05), 0.45, 0.3));
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',         [0.3, 2.6, GZ - 0.5], 0.04, 19, 17.0, 16.0, 'nightw'],
  ['graeben',      [0, 1.9, -0.6], 0.0, 24, 28.5, 27.5, 'nightw'],
  ['niemandsland', [0, 1.2, -1.0], 0.0, 32, 27.5, 26.5, 'nightw'],
  ['baeume',       [0.1, 2.6, GZ - 0.4], 0.04, 20, 16.0, 15.0, 'nightw'],
  ['singen',       [0, 2.0, -0.8], 0.0, 24, 28.0, 27.0, 'nightw'],
  ['klettern',     [0, 1.9, -0.6], 0.0, 24, 28.5, 27.5, 'nightw'],
  ['hand',         [0, 1.1, HZ - 0.2], 0.0, 22, 18.0, 17.0, 'frost'],
  ['tauschen',     [0, 2.0, HZ], 0.0, 20, 14.5, 14.0, 'frost'],
  ['fussball',     [0, 1.9, HZ - 0.3], 0.0, 24, 27.0, 26.0, 'frost'],
  ['generaele',    [HQ.x, 2.6, HQ.z - 0.4], 0.0, 20, 18.5, 17.5, 'day'],
  ['verboten',     [HQ.x, 2.8, HQ.z - 0.4], 0.02, 20, 19.5, 18.5, 'day'],
  ['nie',          [-0.8, 2.4, GZ], 0.03, 20, 12.5, 11.8, 'nightw'],
  ['frage',        [0.2, 2.4, BZ + 0.6], -0.03, 20, 15.5, 14.5, 'nightw'],
  ['cta',          [END.x, 3.6, END.z + 0.6], 0.0, 24, 26.0, 25.0, 'nightw'],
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
  const lv = moodNow === 'nightw' ? NIGHTW.lamp : 0;
  H.lampLights.forEach((L, i) => { L.intensity = lv * L.userData.k * (lampOn(LAMPS[i], t) ? 0.92 + 0.08 * Math.sin(t * 19 + i * 2.3) : 0); });
  ctx.post.o.focusBand = 0.42; ctx.post.o.maxBlur = 12; ctx.post.apply?.();
});
H.onRestart(() => { moodNow = null; });
H.start();
window.__NAMED = { GS, GN, BN, H_notesG, H_year, H_flagDE, H_flagUK, H_nml, H_heilig, TREES, H_stille, H_notesB, H_kG, H_kB, H_hG, H_hB, H_tG, H_tB, H_cig, H_btn,
  FB, H_ball, H_genDE, H_genGB, H_burst, H_1915, H_verb, H_star, H_ladder, H_fB, H_frage, H_zG, H_zB, H_zTree, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
