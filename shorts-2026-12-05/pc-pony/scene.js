// Der Pony Express haelt nur achtzehn Monate - Papercraft-Short 05.12. (key pony), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-curie. Alle Zeiten kommen aus data/timeline.json
// (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den
// Stichwoertern (Papiergeraeusch nur dort).
//
// PAPER SPEC
// BRIEF   Amerika 1860. Eine Westernstadt in Missouri (Post, Hotel, Stall), am Ende der Gleise eine Lokomotive; die Praerie
//         mit Bergen und Kakteen, eine Postkutsche auf dem Trail; eine grosse Papierkarte der USA, ueber die ein junger
//         Reiter von Missouri nach Kalifornien galoppiert; eine Wechselstation (Blockhuette, frisches Pferd); ein
//         Postschalter (Brief mit "5 $"-Preisschild); Telegrafenmasten, an denen ein Draht gespannt wird, ein Funke
//         laeuft den Draht entlang; der Reiter steht traurig neben seinem Pferd ("Ende", "18 Monate"); Logo am Schluss.
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: ein Mann schreibt am Tisch vor der Post einen Brief.
// STOCK   Karton, Packpapier, Kartenpapier (Landkarte) hell.
// PALETTE Praerie #d8c49a/#cbb282, Weg #c2a27a, Karte #efe4c6, USA #cfd9a8, Route #b8392e, Holz #8f6a44/#5e4430,
//         Pferd #8a5a34/#4a2e1a, Hemd #b8392e, Jeans #3d5a80, Hut #6e4a2c, Haut #ecc8a2, Kutsche #9a2e26/#e0b040,
//         Lok #2a2a2e/#b8392e, Draht #2e2118, Funke #ffe14a, Berge #8a8f9a/#f4f0e6, Kaktus #5e8a4a.
// LIGHT   warmes Tageslicht von links (Fill 0,9); golden fuer das Ende (Satz 10-11).
// LENS    fov 26 (kurze Seite), Pitch 22-52, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Praerie-Papier; Strasse in der Stadt, Gleise, Trail, eine riesige Landkarte, Stationshof, Dielen am Schalter.
// MOTION  Welt steht beim ersten Bild; Requisiten poppen auf den Stichwoertern auf; Reiter galoppieren (wippen),
//         die Kutsche kriecht, der Reiter springt aufs frische Pferd, der Funke rast den Draht entlang.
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
  ground: '#d8c49a', washA: '#cbb282', washB: '#e2d2ac', road: '#c2a27a', roadD: '#a8865e', map: '#efe4c6', mapD: '#d8c8a0',
  usa: '#cfd9a8', usaD: '#9fb07a', route: '#b8392e', sea: '#b8cfd6', wood: '#8f6a44', woodD: '#5e4430', ink: '#2e2118',
  horse: '#8a5a34', horseD: '#4a2e1a', horse2: '#c9a070', horse3: '#5a3a26', shirt: '#b8392e', jeans: '#3d5a80', hat: '#6e4a2c',
  skin: '#ecc8a2', hair: '#5a3a22', boot: '#4a2e1a', scarf: '#e0b040', coach: '#9a2e26', trim: '#e0b040', loco: '#2a2a2e',
  red: '#b8392e', brass: '#c9a040', wire: '#2e2118', spark: '#ffe14a', sparkL: '#fff6c0', rock: '#8a8f9a', snow: '#f4f0e6',
  cactus: '#5e8a4a', green: '#4f6a3a', blue: '#2f5f9a', vest: '#5a4030', shirtW: '#f1ebe0', boards: '#b89a72', boardsD: '#9c7e58',
  cabin: '#8a6440', cabinD: '#6a4a2e', facade: '#c9a87a', facade2: '#a8b4b8', barn: '#9a4a36',
};
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30,
  bounds: { x0: -62, x1: 62, z0: -40, z1: 46 },
  view: { yaw: 0, pitch: 32, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff4e2', keyIntensity: 3.0, fill: '#efe6d6', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4eee2', ground: '#c8b89a' },
  lens: { haze: '#e8dcc0', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(1860);

// areas
const TOWN = { x: 34, z: 0 }, MAP = { x: 0, z: 0 }, TRAIL = { x: -36, z: 0 }, STATION = { x: -34, z: 26 }, PRICE = { x: 0, z: 28 },
  WIRE = { x: 30, z: 28 }, END = { x: 34, z: -26 };
// the paper map: lon/lat -> world
const mx = (lon) => MAP.x + (lon + 108) * 0.42, mz = (lat) => MAP.z + (40 - lat) * 0.48;
const USA = [[-124.7, 48.4], [-123, 49], [-95, 49], [-89.5, 48], [-84.5, 46.5], [-82.5, 45.3], [-83, 42], [-79, 43.2], [-76, 44], [-75, 45], [-71.5, 45], [-69.2, 47.4], [-67, 45],
  [-70.6, 43], [-70, 41.7], [-73.7, 40.7], [-74, 40.2], [-75.5, 38.5], [-76, 37], [-75.6, 35.3], [-77.5, 34.2], [-79.5, 33], [-81, 31.5], [-81.4, 30], [-80, 26.8], [-80.6, 25.2],
  [-81.7, 25.8], [-82.7, 28], [-83, 29.2], [-84.5, 29.8], [-86, 30.4], [-89.5, 30.2], [-89.6, 29], [-91.5, 29.4], [-94, 29.6], [-95.5, 28.6], [-97.2, 27.6], [-97.4, 26],
  [-99.2, 26.6], [-100.5, 28.6], [-103, 29], [-104.5, 29.7], [-106.5, 31.8], [-108.2, 31.3], [-111, 31.3], [-114.8, 32.5], [-117.1, 32.6], [-118.5, 34], [-120.6, 34.6],
  [-121.9, 36.6], [-122.5, 37.8], [-123.8, 39.8], [-124.2, 42], [-124, 46.2]].map(([lo, la]) => [mx(lo), mz(la)]);
// the Pony Express route, St. Joseph (Missouri) -> Sacramento (Kalifornien)
const ROUTE = [[-94.85, 39.77], [-96.6, 39.8], [-99, 40.65], [-102.3, 40.98], [-104.55, 42.2], [-108.9, 42.35], [-110.4, 41.3], [-111.9, 40.76], [-115.5, 39.9], [-119.77, 39.16], [-121.5, 38.58]].map(([lo, la]) => [mx(lo), mz(la)]);
const ROUTE_L = []; { let s = 0; ROUTE.forEach((p, i) => { if (i) s += Math.hypot(p[0] - ROUTE[i - 1][0], p[1] - ROUTE[i - 1][1]); ROUTE_L.push(s); }); }
const along = (pts, cum, u) => { const s = u * cum[cum.length - 1]; let i = 1; while (i < pts.length - 1 && cum[i] < s) i++; const k = (s - cum[i - 1]) / Math.max(1e-6, cum[i] - cum[i - 1]); return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k]; };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  // prairie grass flecks everywhere
  for (let k = 0; k < 2600; k++) { const x = -60 + r() * 120, z = -38 + r() * 82; g.fillStyle = P2.rgba(r() < 0.5 ? '#a89a5a' : '#b8a46a', 0.45); g.fillRect(X(x), Z(z), 0.06 * ppu, 0.22 * ppu); }
  // town: a wide dirt main street along x, a boardwalk in front of the houses
  torn([[TOWN.x - 16, TOWN.z - 3.5], [TOWN.x + 6, TOWN.z - 3.5], [TOWN.x + 6, TOWN.z + 7], [TOWN.x - 16, TOWN.z + 7]], C.road, 'rgba(255,245,225,0.4)');
  torn([[TOWN.x - 15, TOWN.z - 4.6], [TOWN.x + 5, TOWN.z - 4.6], [TOWN.x + 5, TOWN.z - 3.4], [TOWN.x - 15, TOWN.z - 3.4]], C.boards, 'rgba(255,245,225,0.4)');
  for (let x = TOWN.x - 14.8; x < TOWN.x + 5; x += 0.5) { g.fillStyle = P2.rgba(C.boardsD, 0.6); g.fillRect(X(x), Z(TOWN.z - 4.6), 0.05 * ppu, 1.2 * ppu); }
  for (let k = 0; k < 160; k++) { g.fillStyle = P2.rgba(C.roadD, 0.35); g.beginPath(); g.ellipse(X(TOWN.x - 15 + r() * 20), Z(TOWN.z - 3 + r() * 9.5), 0.3 * ppu, 0.08 * ppu, 0, 0, 7); g.fill(); }   // wheel ruts
  // the railway: comes in from the east and ends at the town (buffer)
  const RZ = TOWN.z + 1.2, R0 = TOWN.x + 5.6;
  for (let x = R0; x < 61; x += 0.7) { g.fillStyle = P2.rgba('#6a4a2e', 0.85); g.fillRect(X(x), Z(RZ - 0.9), 0.28 * ppu, 1.8 * ppu); }
  g.fillStyle = '#4a4a50'; g.fillRect(X(R0 - 0.2), Z(RZ - 0.6), (61 - R0) * ppu, 0.12 * ppu); g.fillRect(X(R0 - 0.2), Z(RZ + 0.5), (61 - R0) * ppu, 0.12 * ppu);
  // the trail across the prairie (coach + question)
  torn([[TRAIL.x - 24, TRAIL.z - 0.6], [TRAIL.x + 22, TRAIL.z - 0.9], [TRAIL.x + 22, TRAIL.z + 2.6], [TRAIL.x - 24, TRAIL.z + 2.3]], C.road, 'rgba(255,245,225,0.4)');
  for (let k = 0; k < 120; k++) { g.fillStyle = P2.rgba(C.roadD, 0.4); g.beginPath(); g.ellipse(X(TRAIL.x - 23 + r() * 44), Z(TRAIL.z + 0.2 + r() * 1.8), 0.35 * ppu, 0.07 * ppu, 0, 0, 7); g.fill(); }
  // the map: an old paper sheet, sea, the USA, the dashed route with two red dots
  torn([[MAP.x - 10, MAP.z - 7], [MAP.x + 20, MAP.z - 7], [MAP.x + 20, MAP.z + 9.5], [MAP.x - 10, MAP.z + 9.5]], C.map, 'rgba(255,250,235,0.8)');
  g.fillStyle = P2.rgba(C.sea, 0.55); g.fillRect(X(MAP.x - 9.3), Z(MAP.z - 6.3), 28.6 * ppu, 15.1 * ppu);
  g.beginPath(); USA.forEach(([x, z], i) => (i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z)))); g.closePath();
  g.fillStyle = C.usa; g.fill(); g.strokeStyle = C.usaD; g.lineWidth = 0.14 * ppu; g.stroke();
  g.strokeStyle = P2.rgba(C.usaD, 0.6); g.lineWidth = 0.05 * ppu; g.strokeRect(X(MAP.x - 9.3), Z(MAP.z - 6.3), 28.6 * ppu, 15.1 * ppu);
  for (let k = 0; k < 220; k++) { g.fillStyle = P2.rgba('#8aa06a', 0.35); g.fillRect(X(MAP.x - 6 + r() * 22), Z(MAP.z - 3.5 + r() * 9), 0.08 * ppu, 0.08 * ppu); }
  g.strokeStyle = C.route; g.lineWidth = 0.16 * ppu; g.setLineDash([0.45 * ppu, 0.3 * ppu]); g.beginPath(); ROUTE.forEach(([x, z], i) => (i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z)))); g.stroke(); g.setLineDash([]);
  for (const [x, z] of [ROUTE[0], ROUTE[ROUTE.length - 1]]) { g.fillStyle = C.route; g.beginPath(); g.arc(X(x), Z(z), 0.32 * ppu, 0, 7); g.fill(); g.fillStyle = '#f6efe0'; g.beginPath(); g.arc(X(x), Z(z), 0.13 * ppu, 0, 7); g.fill(); }
  // compass rose in the sea, bottom right
  g.save(); g.translate(X(MAP.x + 17.2), Z(MAP.z + 7.6)); g.fillStyle = P2.rgba(C.ink, 0.55);
  for (let k = 0; k < 4; k++) { g.rotate(Math.PI / 2); g.beginPath(); g.moveTo(0, -1.3 * ppu); g.lineTo(0.25 * ppu, 0); g.lineTo(-0.25 * ppu, 0); g.closePath(); g.fill(); }
  g.restore();
  // relay station yard
  torn([[STATION.x - 12, STATION.z - 6], [STATION.x + 14, STATION.z - 6], [STATION.x + 14, STATION.z + 7], [STATION.x - 12, STATION.z + 7]], C.road, 'rgba(255,245,225,0.4)');
  for (let k = 0; k < 140; k++) { g.fillStyle = P2.rgba('#7a5a3a', 0.3); g.beginPath(); g.ellipse(X(STATION.x - 11 + r() * 24), Z(STATION.z - 5 + r() * 11), 0.12 * ppu, 0.09 * ppu, r() * 3, 0, 7); g.fill(); }   // hoof prints
  // post office floor boards
  torn([[PRICE.x - 10, PRICE.z - 6], [PRICE.x + 10, PRICE.z - 6], [PRICE.x + 10, PRICE.z + 7], [PRICE.x - 10, PRICE.z + 7]], C.boards, 'rgba(255,245,225,0.45)');
  for (let x = PRICE.x - 9.8; x < PRICE.x + 9.8; x += 1.0) { g.strokeStyle = P2.rgba(C.boardsD, 0.6); g.lineWidth = 0.06 * ppu; g.beginPath(); g.moveTo(X(x), Z(PRICE.z - 5.8)); g.lineTo(X(x), Z(PRICE.z + 6.8)); g.stroke(); }
  // telegraph line: a path along the poles
  // the end field: a pale card with a red border
  torn([[END.x - 10, END.z - 7], [END.x + 10, END.z - 7], [END.x + 10, END.z + 8], [END.x - 10, END.z + 8]], '#eee4cc', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.red, 0.55); g.lineWidth = 0.15 * ppu; g.strokeRect(X(END.x - 9.3), Z(END.z - 6.3), 18.6 * ppu, 13.6 * ppu);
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
  const g = new THREE.Group(); const T = 0.05; const body = new THREE.Group(); g.add(body);
  const mk = (piece, seed, { x = 0, z = 0, ry = 0 } = {}) => { const m = makeCard(piece[0], { paint: piece[1], paper: H.paper, thickness: T, edgeWidth: 0.035, pxPerUnit: 90, seed, back: 'mirror' }); m.position.set(x, 0, z); m.rotation.y = ry; body.add(m); return m; };
  mk(P2.drawnPiece(drawFront, { w, h, name }), 900 + FIG.length * 7);
  const sideCol = side || '#b9a27c';
  const sp = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(sideCol); D.rect(gg, -0.22, 0, 0.44, h * 0.66, 0.12); gg.fillStyle = ink(P2.shade(sideCol, 0.1)); D.ell(gg, 0, h * 0.72, 0.26, 0.32); }, { w: 0.8, h: h * 0.9, name: name + ' side' });
  mk(sp, 950 + FIG.length * 7, { z: -T - 0.36, ry: -Math.PI / 2 });
  g.userData.body = body; FIG.push(g); return g;
}
const eyes = (gg, ink, y, dx = 0.12) => { gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -dx, y, 0.045, 0.055); D.ell(gg, dx, y, 0.045, 0.055); };
const smile = (gg, ink, y, w = 0.16) => { gg.fillStyle = ink('#9a4a32', 'print'); D.poly(gg, [[-w / 2, y + 0.03], [w / 2, y + 0.03], [w * 0.3, y - 0.03], [-w * 0.3, y - 0.03]]); };
const frown = (gg, ink, y, w = 0.16) => { gg.fillStyle = ink('#8a4a36', 'print'); D.poly(gg, [[-w / 2, y - 0.03], [w / 2, y - 0.03], [w * 0.3, y + 0.03], [-w * 0.3, y + 0.03]]); };
const stick = (gg, ink, x, y, a, len, w, col) => {   // a limb from (x, y): a = 0 hangs straight down, a > 0 swings the end toward +x
  gg.fillStyle = ink(col); const dx = Math.sin(a) * len, dy = -Math.cos(a) * len, nx = Math.cos(a) * w / 2, ny = Math.sin(a) * w / 2;
  D.poly(gg, [[x - nx, y - ny], [x + nx, y + ny], [x + dx + nx, y + dy + ny], [x + dx - nx, y + dy - ny]]); D.ell(gg, x + dx, y + dy, w * 0.5, w * 0.5);
};

// a horse in profile, looking left (west), standing on two legs in a gallop, or tired with its head down
function drawHorse(gg, ink, { col = C.horse, dark = C.horseD, pose = 'gallop', saddle = true } = {}) {
  const leg = (x, a, len, w = 0.24) => { if (len === 0) len = (1.75 - 0.14) / Math.cos(a); stick(gg, ink, x, 1.75, a, len, w, col); gg.fillStyle = ink('#2a1a10'); const fx = x + Math.sin(a) * len, fy = 1.75 - Math.cos(a) * len; D.ell(gg, fx, fy - 0.03, 0.17, 0.09); };   // len 0: stands on the ground
  if (pose === 'gallop') { leg(-0.95, -0.9, 1.35); leg(1.05, 0.9, 1.4); leg(-0.75, 0.1, 0); leg(0.85, -0.25, 0); }
  else { leg(-0.95, 0.04, 0); leg(-0.7, -0.05, 0); leg(0.95, 0.06, 0); leg(1.15, -0.04, 0); }
  gg.fillStyle = ink(dark); D.poly(gg, [[1.4, 2.55], [2.25, pose === 'gallop' ? 2.6 : 2.0], [2.3, pose === 'gallop' ? 1.95 : 1.1], [1.55, 2.1]]);   // tail
  gg.fillStyle = ink(col); D.ell(gg, 0.1, 2.2, 1.3, 0.6); D.ell(gg, -0.95, 2.25, 0.52, 0.55); D.ell(gg, 1.05, 2.3, 0.55, 0.56);   // body
  if (pose === 'tired') {
    D.poly(gg, [[-0.75, 2.65], [-1.25, 1.95], [-2.0, 1.45], [-1.85, 2.15]]); D.ell(gg, -2.15, 1.42, 0.48, 0.24, -0.5);
    gg.fillStyle = ink(dark); D.poly(gg, [[-0.7, 2.75], [-1.85, 2.2], [-1.8, 2.05], [-0.8, 2.55]]);
    gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -2.05, 1.55, 0.05, 0.05);
    gg.fillStyle = ink('#bfe0f0', 'print'); D.ell(gg, -0.3, 2.45, 0.06, 0.1); D.ell(gg, 0.4, 2.35, 0.06, 0.1); D.ell(gg, 0.05, 2.0, 0.05, 0.09);   // sweat drops
  } else {
    D.poly(gg, [[-0.75, 2.6], [-1.3, 2.0], [-1.95, 2.95], [-1.5, 3.35]]); D.ell(gg, -2.0, 3.0, 0.52, 0.25, 0.6);
    gg.fillStyle = ink(col); D.poly(gg, [[-1.72, 3.3], [-1.62, 3.7], [-1.5, 3.3]]);   // ear
    gg.fillStyle = ink(dark); D.poly(gg, [[-0.7, 2.7], [-1.5, 3.45], [-1.38, 3.55], [-0.55, 2.85]]);   // mane
    gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -1.86, 3.12, 0.055, 0.055);
  }
  if (saddle) { gg.fillStyle = ink(C.red); D.rect(gg, -0.35, 2.3, 1.05, 0.5, 0.06); gg.fillStyle = ink('#5a3a1e'); D.rect(gg, -0.25, 2.68, 0.85, 0.2, 0.08); D.rect(gg, 0.62, 2.35, 0.45, 0.5, 0.06); }   // blanket, saddle, mail bag
}
// a young rider sitting on the saddle (profile, looking left); oy = height of the seat above the drawing's floor
function drawRiderSeated(gg, ink, { oy = 2.75, happy = true } = {}) {
  const y = (v) => v - 2.75 + oy;
  stick(gg, ink, 0.2, y(2.75), -0.55, 0.5, 0.3, C.jeans); stick(gg, ink, -0.08, y(2.33), 0.15, 0.62, 0.26, C.jeans);   // thigh, shin
  gg.fillStyle = ink(C.boot); D.rect(gg, -0.12, y(1.62), 0.36, 0.24, 0.06); D.rect(gg, -0.3, y(1.62), 0.3, 0.12, 0.04);
  gg.fillStyle = ink(C.shirt); D.poly(gg, [[0.0, y(2.72)], [0.55, y(2.72)], [0.38, y(3.72)], [-0.16, y(3.66)]]);   // torso leans forward
  stick(gg, ink, 0.05, y(3.55), -1.0, 0.75, 0.22, C.shirt);                                                       // arm to the reins
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.6, y(3.12), 0.11, 0.1);
  gg.fillStyle = ink(C.scarf); D.poly(gg, [[-0.14, y(3.7)], [0.3, y(3.74)], [0.0, y(3.45)]]);
  gg.fillStyle = ink(C.skin); D.ell(gg, 0.05, y(3.98), 0.26, 0.29);
  gg.fillStyle = ink(C.hair); D.ell(gg, 0.22, y(3.98), 0.12, 0.2);
  gg.fillStyle = ink(C.hat); D.ell(gg, 0.05, y(4.2), 0.48, 0.08); D.rect(gg, -0.2, y(4.2), 0.46, 0.3, 0.1);
  gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -0.1, y(4.03), 0.045, 0.05);
  gg.fillStyle = ink('#9a4a32', 'print'); if (happy) D.poly(gg, [[-0.2, y(3.86)], [-0.04, y(3.86)], [-0.08, y(3.8)], [-0.18, y(3.8)]]); else D.rect(gg, -0.19, y(3.82), 0.12, 0.03);
}
const drawRiderOnHorse = (o = {}) => (gg, ink) => { drawHorse(gg, ink, o); drawRiderSeated(gg, ink, { happy: o.happy ?? true }); gg.fillStyle = ink('#3a2416', 'print'); D.poly(gg, [[-0.58, 3.1], [-1.92, 2.98], [-1.9, 2.94], [-0.58, 3.06]]); };
// the standing rider (front): hat, red shirt, yellow scarf, jeans, boots
function drawRiderStand(gg, ink, { sad = false } = {}) {
  gg.fillStyle = ink(C.jeans); D.rect(gg, -0.32, 0.15, 0.27, 1.3, 0.08); D.rect(gg, 0.05, 0.15, 0.27, 1.3, 0.08);
  gg.fillStyle = ink(C.boot); D.rect(gg, -0.38, 0, 0.35, 0.42, 0.08); D.rect(gg, 0.03, 0, 0.35, 0.42, 0.08);
  gg.fillStyle = ink(C.shirt); D.rect(gg, -0.52, 1.35, 1.04, 1.35, 0.18);
  gg.fillStyle = ink('#5a3a1e'); D.rect(gg, -0.52, 1.35, 1.04, 0.14, 0.04);   // belt
  stick(gg, ink, -0.5, 2.55, sad ? 0.05 : 0.25, 1.05, 0.22, C.shirt); stick(gg, ink, 0.5, 2.55, sad ? -0.05 : -0.25, 1.05, 0.22, C.shirt);
  gg.fillStyle = ink(C.skin); D.ell(gg, sad ? -0.45 : -0.75, 1.48, 0.11, 0.11); D.ell(gg, sad ? 0.45 : 0.75, 1.48, 0.11, 0.11);
  gg.fillStyle = ink(C.scarf); D.poly(gg, [[-0.3, 2.72], [0.3, 2.72], [0, 2.42]]);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.62, 0.2, 0.16); D.ell(gg, 0, 3.05, 0.3, 0.35);
  gg.fillStyle = ink(C.hair); D.ell(gg, -0.26, 3.05, 0.08, 0.16); D.ell(gg, 0.26, 3.05, 0.08, 0.16);
  gg.fillStyle = ink(C.hat); D.ell(gg, 0, 3.32, 0.62, 0.1); D.rect(gg, -0.3, 3.3, 0.6, 0.36, 0.12);
  eyes(gg, ink, 3.04, 0.11); if (sad) frown(gg, ink, 2.86); else smile(gg, ink, 2.86);
}
// a man sitting at a table (front), writing / with a telegraph key
function drawDeskMan(gg, ink, { visor = false, key = false } = {}) {
  gg.fillStyle = ink(C.shirtW); D.rect(gg, -0.6, 1.5, 1.2, 1.25, 0.18);
  gg.fillStyle = ink(C.vest); D.poly(gg, [[-0.6, 1.5], [-0.12, 1.5], [-0.12, 2.6], [-0.42, 2.72], [-0.6, 2.5]]); D.poly(gg, [[0.6, 1.5], [0.12, 1.5], [0.12, 2.6], [0.42, 2.72], [0.6, 2.5]]);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.68, 0.2, 0.15); D.ell(gg, 0, 3.1, 0.3, 0.36);
  gg.fillStyle = ink(C.hair); D.ell(gg, 0, 3.36, 0.3, 0.14);
  gg.fillStyle = ink('#4a2e1a', 'print'); D.poly(gg, [[-0.16, 2.96], [0.16, 2.96], [0.1, 2.9], [-0.1, 2.9]]);   // moustache
  eyes(gg, ink, 3.14, 0.11);
  if (visor) { gg.fillStyle = ink('#3f8a5a'); D.poly(gg, [[-0.36, 3.3], [0.36, 3.3], [0.44, 3.18], [-0.44, 3.18]]); }
  gg.fillStyle = ink(C.wood); D.rect(gg, -1.6, 1.45, 3.2, 0.22, 0.04); gg.fillStyle = ink(C.woodD); D.rect(gg, -1.5, 0, 3.0, 1.48, 0.06);   // table top + front
  gg.fillStyle = ink(P2.shade(C.woodD, 0.15), 'print'); D.rect(gg, -1.3, 0.25, 1.15, 1.0, 0.04); D.rect(gg, 0.15, 0.25, 1.15, 1.0, 0.04);
  stick(gg, ink, -0.5, 2.5, 0.35, 0.85, 0.24, C.shirtW); stick(gg, ink, 0.5, 2.5, -0.35, 0.85, 0.24, C.shirtW);
  if (key) {
    gg.fillStyle = ink('#2a2a2e'); D.rect(gg, 0.05, 1.67, 0.7, 0.14, 0.03); D.poly(gg, [[0.12, 1.8], [0.68, 1.85], [0.68, 1.92], [0.12, 1.88]]); D.ell(gg, 0.7, 1.95, 0.09, 0.07);   // telegraph key
    gg.fillStyle = ink(C.brass); D.ell(gg, 0.2, 1.84, 0.05, 0.05);
    gg.fillStyle = ink('#f6efdc'); D.rect(gg, -1.1, 1.66, 0.8, 0.08, 0.02);
    gg.fillStyle = ink(C.skin); D.ell(gg, -0.22, 1.72, 0.12, 0.1); D.ell(gg, 0.66, 2.02, 0.12, 0.1);
  } else {
    gg.fillStyle = ink('#f8f2e2'); D.poly(gg, [[-0.9, 1.66], [0.5, 1.66], [0.6, 1.8], [-0.8, 1.8]]);   // the letter
    gg.fillStyle = ink('#6a6a7a', 'print'); for (let i = 0; i < 2; i++) D.rect(gg, -0.7, 1.7 + i * 0.045, 0.95, 0.015);
    gg.fillStyle = ink('#2a2a3a'); D.rect(gg, 0.85, 1.67, 0.28, 0.26, 0.05);                         // ink pot
    gg.fillStyle = ink(C.skin); D.ell(gg, -0.22, 1.74, 0.12, 0.1); D.ell(gg, 0.22, 1.74, 0.12, 0.1);
    gg.fillStyle = ink('#f4efe4'); D.poly(gg, [[0.2, 1.72], [0.26, 1.72], [0.72, 2.45], [0.55, 2.5]]);   // quill
  }
}
// a farmhand (front): straw hat, overalls, empty hands, shocked
function drawWorker(gg, ink) {
  gg.fillStyle = ink('#4a5a7a'); D.rect(gg, -0.32, 0.12, 0.27, 1.35, 0.08); D.rect(gg, 0.05, 0.12, 0.27, 1.35, 0.08);
  gg.fillStyle = ink(C.boot); D.rect(gg, -0.38, 0, 0.35, 0.3, 0.08); D.rect(gg, 0.03, 0, 0.35, 0.3, 0.08);
  gg.fillStyle = ink('#c8a46a'); D.rect(gg, -0.52, 1.35, 1.04, 1.35, 0.18);   // shirt
  gg.fillStyle = ink('#4a5a7a'); D.rect(gg, -0.4, 1.35, 0.8, 0.75, 0.06); D.rect(gg, -0.36, 2.0, 0.1, 0.7); D.rect(gg, 0.26, 2.0, 0.1, 0.7);   // bib + straps
  stick(gg, ink, -0.5, 2.55, -1.0, 0.95, 0.22, '#c8a46a'); stick(gg, ink, 0.5, 2.55, 1.0, 0.95, 0.22, '#c8a46a');   // palms up: "so much?"
  gg.fillStyle = ink(C.skin); D.ell(gg, -1.3, 2.04, 0.12, 0.12); D.ell(gg, 1.3, 2.04, 0.12, 0.12);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.62, 0.2, 0.16); D.ell(gg, 0, 3.05, 0.3, 0.35);
  gg.fillStyle = ink('#e8cf7a'); D.ell(gg, 0, 3.32, 0.66, 0.11); D.rect(gg, -0.3, 3.3, 0.6, 0.3, 0.12);
  eyes(gg, ink, 3.06, 0.11); gg.fillStyle = ink('#7a3a2a', 'print'); D.ell(gg, 0, 2.84, 0.07, 0.08);   // open mouth
}
// a lineman on a ladder (front), pulling the wire up
function drawLineman(gg, ink) {
  gg.fillStyle = ink(C.woodD); D.rect(gg, -0.6, 0, 0.12, 4.0); D.rect(gg, 0.48, 0, 0.12, 4.0); for (let i = 0; i < 6; i++) D.rect(gg, -0.55, 0.35 + i * 0.62, 1.1, 0.1);   // ladder
  const o = 1.6;
  gg.fillStyle = ink('#5a4a3a'); D.rect(gg, -0.3, o + 0.05, 0.26, 1.15, 0.08); D.rect(gg, 0.04, o + 0.05, 0.26, 1.15, 0.08);
  gg.fillStyle = ink(C.boot); D.rect(gg, -0.36, o - 0.1, 0.33, 0.25, 0.06); D.rect(gg, 0.03, o - 0.1, 0.33, 0.25, 0.06);
  gg.fillStyle = ink('#7a8a5a'); D.rect(gg, -0.48, o + 1.1, 0.96, 1.25, 0.16);
  stick(gg, ink, 0.45, o + 2.2, 2.78, 0.85, 0.2, '#7a8a5a'); stick(gg, ink, -0.45, o + 2.2, -0.35, 0.95, 0.2, '#7a8a5a');   // right arm up
  gg.fillStyle = ink(C.skin); D.ell(gg, 0.76, o + 3.0, 0.11, 0.11); D.ell(gg, -0.78, o + 1.3, 0.11, 0.11);
  gg.fillStyle = ink(C.skin); D.ell(gg, 0, o + 2.65, 0.28, 0.32);
  gg.fillStyle = ink(C.hat); D.ell(gg, 0, o + 2.9, 0.55, 0.09); D.rect(gg, -0.26, o + 2.88, 0.52, 0.3, 0.1);
  eyes(gg, ink, o + 2.66, 0.1); smile(gg, ink, o + 2.48, 0.14);
}
// the stagecoach (profile, going left) with two horses and a driver
function drawCoach(gg, ink) {
  gg.translate(1.2, 0);
  for (const dx of [-4.1, -3.2]) { gg.save(); gg.translate(dx, 0); gg.scale(0.6, 0.6); drawHorse(gg, ink, { col: dx < -4 ? C.horse3 : C.horse2, dark: C.horseD, pose: 'walk', saddle: false }); gg.restore(); }
  gg.fillStyle = ink('#3a2416'); D.poly(gg, [[-3.0, 1.45], [-1.2, 1.55], [-1.2, 1.65], [-3.0, 1.55]]);   // shaft
  gg.fillStyle = ink(C.coach); D.rect(gg, -1.25, 1.25, 3.0, 1.9, 0.3);
  gg.fillStyle = ink(C.trim, 'print'); D.rect(gg, -1.15, 1.35, 2.8, 0.08); D.rect(gg, -1.15, 2.95, 2.8, 0.08);
  gg.fillStyle = ink('#f1e6c8'); D.rect(gg, -0.85, 2.15, 0.85, 0.65, 0.08); D.rect(gg, 0.6, 2.15, 0.85, 0.65, 0.08);   // windows
  gg.fillStyle = ink('#5a3a1e'); D.rect(gg, -0.9, 3.15, 2.5, 0.12); D.rect(gg, -0.6, 3.25, 0.9, 0.45, 0.06); D.rect(gg, 0.45, 3.25, 0.8, 0.35, 0.06);   // luggage on the roof
  gg.fillStyle = ink('#3a2416'); D.rect(gg, -1.75, 2.55, 0.6, 0.12); D.rect(gg, -1.25, 2.4, 0.1, 0.3);   // driver's bench
  gg.fillStyle = ink('#6a4a2e'); D.rect(gg, -1.72, 2.65, 0.45, 0.8, 0.12); gg.fillStyle = ink(C.skin); D.ell(gg, -1.5, 3.62, 0.2, 0.22); gg.fillStyle = ink('#3a3a3a'); D.ell(gg, -1.5, 3.8, 0.34, 0.06); D.rect(gg, -1.66, 3.8, 0.32, 0.22, 0.06);
  gg.fillStyle = ink('#3a2416', 'print'); D.poly(gg, [[-1.6, 3.2], [-2.6, 4.2], [-2.55, 4.25], [-1.55, 3.25]]);   // whip
  for (const [x, r] of [[1.25, 0.85], [-0.75, 0.68]]) {
    gg.fillStyle = ink(C.trim); D.ell(gg, x, r, r, r);
    gg.fillStyle = ink('#7a5020', 'print'); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; D.poly(gg, [[x - 0.03, r], [x + 0.03, r], [x + Math.cos(a) * r * 0.86 + 0.03, r + Math.sin(a) * r * 0.86], [x + Math.cos(a) * r * 0.86 - 0.03, r + Math.sin(a) * r * 0.86]]); }
    gg.fillStyle = ink('#7a5020', 'print'); D.ell(gg, x, r, 0.12, 0.12);
  }
}
// the locomotive (profile, facing west) at the end of the line, a puff of smoke
function drawLoco(gg, ink) {
  gg.fillStyle = ink('#dedad2'); D.ell(gg, -1.55, 3.45, 0.32, 0.2); D.ell(gg, -1.55, 3.95, 0.45, 0.38); D.ell(gg, -1.0, 4.45, 0.55, 0.45); D.ell(gg, -0.3, 4.75, 0.42, 0.36);   // smoke
  gg.fillStyle = ink(C.red); D.poly(gg, [[-2.75, 0.18], [-1.95, 0.18], [-1.95, 1.15]]);   // cow catcher
  gg.fillStyle = ink(C.loco); D.rect(gg, -2.05, 1.1, 2.9, 1.2, 0.3); D.rect(gg, -2.1, 0.85, 4.35, 0.3, 0.04);
  gg.fillStyle = ink(C.brass, 'print'); D.rect(gg, -1.4, 1.1, 0.08, 1.2); D.rect(gg, -0.2, 1.1, 0.08, 1.2);
  gg.fillStyle = ink(C.loco); D.poly(gg, [[-1.72, 2.25], [-1.38, 2.25], [-1.08, 3.35], [-2.02, 3.35]]); D.rect(gg, -2.08, 3.3, 1.06, 0.14, 0.04);   // funnel
  gg.fillStyle = ink(C.brass); D.ell(gg, -0.45, 2.38, 0.3, 0.22); D.ell(gg, -2.06, 1.8, 0.14, 0.2);   // dome, lamp
  gg.fillStyle = ink('#7a2a22'); D.rect(gg, 0.85, 1.1, 1.4, 2.25, 0.08); gg.fillStyle = ink('#3a2416'); D.rect(gg, 0.68, 3.3, 1.75, 0.2, 0.05);
  gg.fillStyle = ink('#f1e6c8'); D.rect(gg, 1.15, 2.3, 0.8, 0.7, 0.06);
  for (const [x, r] of [[-0.75, 0.68], [0.95, 0.68], [-1.75, 0.42]]) { gg.fillStyle = ink(C.red); D.ell(gg, x, r, r, r); gg.fillStyle = ink('#5a1a14', 'print'); D.ell(gg, x, r, r * 0.25, r * 0.25); for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; D.poly(gg, [[x - 0.025, r], [x + 0.025, r], [x + Math.cos(a) * r * 0.85 + 0.025, r + Math.sin(a) * r * 0.85], [x + Math.cos(a) * r * 0.85 - 0.025, r + Math.sin(a) * r * 0.85]]); } }
  gg.fillStyle = ink('#9a9aa0', 'print'); D.rect(gg, -0.85, 0.66, 1.9, 0.07);   // coupling rod
}

// ---------------------------------------------------------------- staging helpers
const ALL = [];
function stand(node, x, z, yaw, { h = 4.3, scale = 1 } = {}) {
  const hd = H.popup(null, null, { node, height: h, x, z, yaw, scale, sight: false });
  hd.base = [x, z]; ALL.push(hd); return hd;
}
function piece(pts, paint, x, z, yaw = 0, opts = {}) { const hd = H.popup(pts, paint, { x, z, yaw, ...opts }); hd.base = [x, z]; ALL.push(hd); return hd; }
const dp = (draw, w, h, name) => P2.drawnPiece(draw, { w, h, name });
function signCard(lines, { w = 4.6, h = 1.8, post = 1.4, col = '#f4e6c4', ink = '#3a2412', size = 0.58, accent = null } = {}) {
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.rect(gg, -w / 2, post, w, h, 0.16); }, { w: w + 0.3, h: post + h + 0.2, name: 'sign ' + lines[0] });
  return [pts, (P) => { plain('#8a6440')(P); P.layer((gg) => { gg.beginPath(); gg.roundRect(-w / 2 + 0.08, post + 0.08, w - 0.16, h - 0.16, 0.12); gg.fill(); }, col, { lip: 1, shadow: 1 });
    if (accent) P.layer((gg) => { gg.fillRect(-w / 2 + 0.25, post + 0.22, w - 0.5, 0.08); }, accent, { lip: 0.4 });
    lines.forEach((t, i) => lettered(t, { size, y: (post + h * (1 - (i + 1) / (lines.length + 1)) + 0.05) / (post + h + 0.2), col: ink, maxW: 0.86 * (w - 0.3) / (w + 0.3) })(P)); }];
}
// an arrow-shaped board on a post (pointing left = west)
function arrowSign(txt, { w = 3.6, h = 1.2, post = 1.2, size = 0.56, col = '#f4e6c4' } = {}) {
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.poly(gg, [[-w / 2, post + h / 2], [-w / 2 + 0.7, post + h + 0.25], [-w / 2 + 0.7, post + h], [w / 2, post + h], [w / 2, post], [-w / 2 + 0.7, post], [-w / 2 + 0.7, post - 0.25]]); }, { w: w + 0.3, h: post + h + 0.5, name: 'pfeil ' + txt });
  return [pts, (P) => { plain('#8a6440')(P); P.layer((gg) => { gg.beginPath(); gg.moveTo(-w / 2 + 0.15, post + h / 2); gg.lineTo(-w / 2 + 0.75, post + h + 0.08); gg.lineTo(-w / 2 + 0.75, post + h - 0.08); gg.lineTo(w / 2 - 0.08, post + h - 0.08); gg.lineTo(w / 2 - 0.08, post + 0.08); gg.lineTo(-w / 2 + 0.75, post + 0.08); gg.lineTo(-w / 2 + 0.75, post - 0.08); gg.closePath(); gg.fill(); }, col, { lip: 1, shadow: 1 });
    lettered(txt, { size, x: 0.5 + 0.35 / (w + 0.3), y: (post + h / 2 + 0.25) / (post + h + 0.5), maxW: (w - 1.1) / (w + 0.3) })(P); }];
}
// a round cream placard on a paper stick with one big printed sign
const discPts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + 0.3); D.ell(g, 0, lift + r, r, r); }, { w: 2 * r + 0.2, h: lift + 2 * r + 0.1, name });
const discPaint = (ch, r, lift, col, bg = '#f6efe0') => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, bg, { lip: 1, shadow: 1 });
  P.draw((g) => { g.save(); g.translate(0, lift + r); g.scale(1, -1); g.font = `900 ${r * 1.55}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(ch, 0, r * 0.1); g.restore(); });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// "no railway": a disc with a little locomotive, red ring and slash
const noTrainPaint = (r, lift) => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.layer((g) => { const cy = lift + r; g.fillRect(-0.55 * r, cy - 0.28 * r, 0.95 * r, 0.42 * r); g.fillRect(0.2 * r, cy - 0.28 * r, 0.3 * r, 0.7 * r); g.fillRect(-0.45 * r, cy + 0.12 * r, 0.16 * r, 0.32 * r);
    for (const x of [-0.38, 0.0, 0.32]) { g.beginPath(); g.arc(x * r, cy - 0.34 * r, 0.13 * r, 0, 7); g.fill(); } g.fillRect(-0.7 * r, cy - 0.5 * r, 1.4 * r, 0.06 * r); }, '#2a2a2e', { lip: 0.5 });
  P.layer((g) => { const cy = lift + r; g.beginPath(); g.arc(0, cy, r * 0.94, 0, 7); g.arc(0, cy, r * 0.76, 0, 7, true); g.fill('evenodd');
    g.save(); g.translate(0, cy); g.rotate(-Math.PI / 4); g.fillRect(-r * 0.8, -r * 0.09, r * 1.6, r * 0.18); g.restore(); }, '#c8302a', { lip: 0.6 });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// a clock face on a stick
const clockPaint = (r, lift) => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.layer((g) => { const cy = lift + r; for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; g.beginPath(); g.arc(Math.cos(a) * r * 0.78, cy + Math.sin(a) * r * 0.78, r * 0.06, 0, 7); g.fill(); }
    g.save(); g.translate(0, cy); g.fillRect(-r * 0.05, 0, r * 0.1, r * 0.62); g.rotate(-1.1); g.fillRect(-r * 0.06, 0, r * 0.12, r * 0.45); g.restore(); g.beginPath(); g.arc(0, cy, r * 0.1, 0, 7); g.fill(); }, C.ink, { lip: 0.4 });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// mountains, cacti, a bush (scenery)
const mountainPts = (w, h, seed) => P2.roughen(P2.fromDrawing((g) => { D.poly(g, [[-w / 2, 0], [-w * 0.12, h], [w * 0.05, h * 0.82], [w * 0.2, h * 0.92], [w / 2, 0]]); }, { w: w + 0.2, h: h + 0.2, name: 'berg' }), P2.rng(seed), { amp: 0.05 });
const mountainPaint = (w, h) => (P) => { P.gradient(P2.shade(C.rock, 0.12), P2.shade(C.rock, -0.15), 0.6); P.felt(0.5);
  P.layer((g) => { g.beginPath(); g.moveTo(-w * 0.12, h); g.lineTo(-w * 0.27, h * 0.68); g.lineTo(-w * 0.15, h * 0.74); g.lineTo(-w * 0.04, h * 0.66); g.lineTo(w * 0.05, h * 0.82); g.closePath(); g.fill(); }, C.snow, { lip: 0.6 });
  P.innerShade('#3a3e48', { alpha: 0.3, blurPx: 8 }); };
const cactusPts = P2.fromDrawing((g) => { D.rect(g, -0.25, 0, 0.5, 2.6, 0.25); D.rect(g, -0.95, 1.1, 0.4, 1.1, 0.2); D.rect(g, -0.95, 1.1, 0.8, 0.35, 0.17); D.rect(g, 0.55, 1.4, 0.4, 0.9, 0.2); D.rect(g, 0.15, 1.4, 0.8, 0.35, 0.17); }, { w: 2.1, h: 2.7, name: 'kaktus' });
const cactusPaint = (P) => { P.gradient(P2.shade(C.cactus, 0.12), P2.shade(C.cactus, -0.15), 0.5); P.felt(0.4); P.marks('dot', { color: '#d8e8b8', alpha: 0.5, size: 0.04, density: 0.5 }); P.innerShade('#2a4020', { alpha: 0.3, blurPx: 6 }); };
const bushPrint = (col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.15), 0.3); P.felt(0.5); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.35, blurPx: 8 }); };
const bushPts = P2.shape.mound(P2.rng(4), { w: 2.6, h: 1.0, lobes: 6, depth: 0.2 });
// a western false-front building (front card) with a name board
function facade(name, { w = 5.4, h = 5.6, col = C.facade, door = true } = {}) {
  const pts = P2.fromDrawing((g) => { D.rect(g, -w / 2, 0, w, h - 0.7); D.rect(g, -w / 2 + 0.6, h - 0.8, w - 1.2, 0.8); }, { w: w + 0.2, h: h + 0.1, name: 'haus ' + name });
  return [pts, (P) => { plain(col)(P);
    P.layer((g) => { for (let x = -w / 2 + 0.25; x < w / 2 - 0.1; x += 0.45) g.fillRect(x, 0, 0.04, h - 0.9); }, P2.shade(col, -0.15), { lip: 0.1 });
    P.layer((g) => { g.fillRect(-w / 2 + 0.9, h - 1.85, w - 1.8, 0.95); }, '#f4e6c4', { lip: 0.9, shadow: 1 });
    P.layer((g) => { if (door) g.fillRect(-0.55, 0, 1.1, 2.1); g.fillRect(-w / 2 + 0.5, 1.0, 1.0, 1.2); g.fillRect(w / 2 - 1.5, 1.0, 1.0, 1.2); }, '#4a3424', { lip: 0.7 });
    P.layer((g) => { g.fillRect(-w / 2 + 0.58, 1.08, 0.84, 1.04); g.fillRect(w / 2 - 1.42, 1.08, 0.84, 1.04); }, '#d7e2e4', { lip: 0.3 });
    lettered(name, { size: 0.62, y: (h - 1.37) / (h + 0.1), maxW: (w - 2.2) / (w + 0.2) })(P); }];
}

// ---------------------------------------------------------------- the world (stands before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
const deco = (pts, paint, x, z, yaw = 0, o = {}) => add(H.popup(pts, paint, { x, z, yaw, ...o }));
// town: post office, hotel, stable on the boardwalk, a water trough, a hitching rail
{ const [p, f] = facade('Post', { w: 5.4, h: 5.8 }); deco(p, f, TOWN.x - 1.0, TOWN.z - 5.4, 0); }
{ const [p, f] = facade('Hotel', { w: 5.0, h: 6.4, col: C.facade2 }); deco(p, f, TOWN.x - 6.8, TOWN.z - 5.6, 0.04); }
{ const [p, f] = facade('Stall', { w: 5.2, h: 5.2, col: C.barn }); deco(p, f, TOWN.x - 12.4, TOWN.z - 5.4, 0.05); }
{ const [p, f] = facade('Bank', { w: 4.6, h: 5.4, col: '#b8a07a' }); deco(p, f, TOWN.x + 4.8, TOWN.z - 5.5, -0.04); }
deco(P2.shape.rect(2.6, 0.9), plain(C.woodD), TOWN.x + 2.9, TOWN.z - 2.2, 0.02);   // trough
// the end of the line: a buffer stop
deco(P2.fromDrawing((g) => { D.rect(g, -0.9, 0, 0.2, 1.2); D.rect(g, 0.7, 0, 0.2, 1.2); D.rect(g, -1.1, 0.9, 2.2, 0.45, 0.06); }, { w: 2.4, h: 1.5, name: 'prellbock' }), (P) => { plain(C.woodD)(P); P.layer((g) => { for (let x = -1.0; x < 1.0; x += 0.45) g.fillRect(x, 0.95, 0.22, 0.35); }, '#e8d8b0', { lip: 0.4 }); }, TOWN.x + 5.4, TOWN.z + 1.2, Math.PI / 2 * 0 + 0.0, { scale: 0.9 });
// far scenery: mountains along the north of every area
for (const [x, z, w, h, s] of [[-52, -20, 11, 6.5, 1], [-40, -22, 12, 7.5, 2], [-27, -20, 10, 6, 3], [-14, -24, 11, 6.5, 4], [24, -34, 11, 6, 5], [36, -36, 12, 7, 6], [47, -34, 10, 6, 7]]) deco(mountainPts(w, h, s), mountainPaint(w, h), x, z, (s % 3 - 1) * 0.05, { res: 0.8 });
// little mountains on the map: the Rockies and the Sierra Nevada
for (const [lo, la, s] of [[-106.5, 39.0, 0.42], [-108.2, 43.2, 0.38], [-105.2, 41.8, 0.32], [-110.8, 44.4, 0.34], [-112.5, 37.5, 0.3]]) deco(mountainPts(4, 2.4, Math.round(lo)), mountainPaint(4, 2.4), mx(lo), mz(la) - 0.5, 0, { scale: s * 1.6 });
for (const [lo, la] of [[-119.5, 36.5], [-120.6, 40.0]]) deco(mountainPts(3, 2.0, Math.round(la)), mountainPaint(3, 2.0), mx(lo), mz(la) - 0.6, 0, { scale: 0.55 });
// cacti + bushes in the prairie
for (const [x, z, s] of [[TRAIL.x - 9, TRAIL.z - 4, 1], [TRAIL.x + 8, TRAIL.z - 5, 0.8], [TRAIL.x + 15, TRAIL.z - 3.5, 1.1], [TRAIL.x - 16, TRAIL.z - 2.5, 0.9],
  [STATION.x - 9, STATION.z - 4, 1], [STATION.x + 11, STATION.z - 5, 0.9], [WIRE.x - 8, WIRE.z - 6, 1], [WIRE.x + 12, WIRE.z - 10, 0.9], [TOWN.x - 18, TOWN.z - 2, 0.9], [END.x - 8, END.z - 4, 0.9], [END.x + 8, END.z - 4, 0.9]])
  deco(cactusPts, cactusPaint, x, z, (x % 2) * 0.1, { scale: s });
for (const [x, z] of [[TRAIL.x - 4, TRAIL.z - 3], [TRAIL.x + 4, TRAIL.z - 2.6], [STATION.x + 6, STATION.z - 6], [WIRE.x + 4, WIRE.z - 4], [WIRE.x - 4, WIRE.z + 6], [TOWN.x + 9, TOWN.z - 4], [STATION.x - 5, STATION.z + 6]])
  deco(bushPts, bushPrint('#7a8a4a'), x, z, 0.1);
// relay station: a log cabin, a corral fence, a hitching post
const cabinPts = P2.fromDrawing((g) => { D.rect(g, -3, 0, 6, 3.4); D.poly(g, [[-3.4, 3.3], [3.4, 3.3], [2.6, 4.6], [-2.6, 4.6]]); }, { w: 7, h: 4.8, name: 'huette' });
deco(cabinPts, (P) => { plain(C.cabin)(P);
  P.layer((g) => { for (let y = 0.2; y < 3.3; y += 0.42) g.fillRect(-3, y, 6, 0.08); }, C.cabinD, { lip: 0.2 });
  P.layer((g) => { g.beginPath(); g.moveTo(-3.4, 3.3); g.lineTo(3.4, 3.3); g.lineTo(2.6, 4.6); g.lineTo(-2.6, 4.6); g.closePath(); g.fill(); }, '#5a4a3a', { lip: 0.8 });
  P.layer((g) => { g.fillRect(-0.6, 0, 1.2, 2.2); g.fillRect(-2.5, 1.2, 1.1, 1.0); g.fillRect(1.4, 1.2, 1.1, 1.0); }, '#3a2a1c', { lip: 0.7 });
  P.layer((g) => { g.fillRect(-2.42, 1.28, 0.94, 0.84); g.fillRect(1.48, 1.28, 0.94, 0.84); }, '#e8d8a8', { lip: 0.3 });
  P.layer((g) => { g.fillRect(-1.6, 2.55, 3.2, 0.75); }, '#f4e6c4', { lip: 0.9, shadow: 1 });
  lettered('Station', { size: 0.5, y: 2.92 / 4.8, maxW: 2.9 / 7 })(P); }, STATION.x - 1.0, STATION.z - 4.6, 0.02);
const fencePts = P2.fromDrawing((g) => { for (let x = -3; x <= 3; x += 1.5) D.rect(g, x - 0.1, 0, 0.2, 1.5); D.rect(g, -3.1, 0.55, 6.2, 0.16); D.rect(g, -3.1, 1.1, 6.2, 0.16); }, { w: 6.4, h: 1.6, name: 'zaun' });
deco(fencePts, plain(C.woodD), STATION.x + 6.5, STATION.z - 3.5, -0.05);
deco(fencePts, plain(C.woodD), STATION.x - 8.5, STATION.z - 3.2, 0.05);
// post office counter: back wall with pigeonholes, the counter, a clerk behind it
const wallPts = P2.shape.rect(16, 6.4);
deco(wallPts, (P) => { plain('#d8c4a0')(P);
  P.layer((g) => { for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) g.fillRect(-7.0 + c * 0.75, 2.6 + r * 0.7, 0.62, 0.56); }, '#6a4a2e', { lip: 0.6 });
  P.layer((g) => { for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) if ((r * 7 + c * 3) % 4) g.fillRect(-6.95 + c * 0.75, 2.66 + r * 0.7, 0.52, 0.14); }, '#f4ecd8', { lip: 0.2 });
  P.layer((g) => { g.fillRect(2.4, 2.4, 3.6, 2.6); }, '#d7e2e4', { lip: 0.9, shadow: 1 });
  P.layer((g) => { g.fillRect(4.15, 2.4, 0.1, 2.6); g.fillRect(2.4, 3.65, 3.6, 0.1); }, '#6e5a44', { lip: 0.3 });
  P.layer((g) => { g.fillRect(-2.0, 5.1, 4.0, 0.95); }, '#f4e6c4', { lip: 0.9, shadow: 1 });
  lettered('US Mail', { size: 0.6, y: 5.58 / 6.4, maxW: 3.4 / 16 })(P); }, PRICE.x, PRICE.z - 5.4, 0, { res: 0.9 });
const H_clerk = piece(...dp((gg, ink) => drawDeskMan(gg, ink, { visor: true, key: false }), 3.4, 3.6, 'schalter'), PRICE.x + 0.6, PRICE.z + 0.2, 0, { res: 1.3 });
// the end: plants in pots
const potPts = P2.fromDrawing((g) => { D.poly(g, [[-0.5, 0], [0.5, 0], [0.65, 0.9], [-0.65, 0.9]]); D.ell(g, 0, 1.9, 1.0, 1.1); }, { w: 2.2, h: 3.1, name: 'pflanze' });
const potPaint = (P) => { bushPrint(C.green)(P); P.layer((g) => { g.beginPath(); g.moveTo(-0.5, 0); g.lineTo(0.5, 0); g.lineTo(0.65, 0.9); g.lineTo(-0.65, 0.9); g.closePath(); g.fill(); }, '#b8693e', { lip: 0.8 }); };
for (const [x, z] of [[PRICE.x - 8, PRICE.z - 3], [PRICE.x + 8, PRICE.z - 3]]) deco(potPts, potPaint, x, z, 0.1);

// ---------------------------------------------------------------- the staged cast, scene by scene
const R_ON = drawRiderOnHorse({});
// hook: a man writes a letter in front of the post office; the rider on his horse; "10 Tage"
const H_writer = piece(...dp((gg, ink) => drawDeskMan(gg, ink), 3.4, 3.6, 'schreiber'), TOWN.x + 1.5, TOWN.z + 3.2, -0.04, { res: 1.3 });
const H_riderA = piece(...dp(R_ON, 5.4, 4.8, 'reiter a'), TOWN.x - 2.1, TOWN.z + 2.4, 0.04, { res: 1.3, scale: 0.8 });
const [zehnPts, zehnPaint] = signCard(['10 Tage'], { w: 3.0, h: 1.2, post: 4.3, size: 0.62, accent: '#3f8a5a' });
const H_zehn = piece(zehnPts, zehnPaint, TOWN.x - 0.2, TOWN.z - 0.2, 0, { res: 1.3 });
// bahn: the locomotive at the end of the tracks, "1860", "Westen" arrow, "keine Bahn"
const H_loco = piece(...dp(drawLoco, 5.9, 5.4, 'lok'), TOWN.x + 8.4, TOWN.z + 1.3, 0, { res: 1.3, scale: 0.85 });
const [jahrPts, jahrPaint] = signCard(['1860'], { w: 2.4, h: 1.2, post: 4.7, size: 0.74, accent: C.ink });
const H_1860 = piece(jahrPts, jahrPaint, TOWN.x + 9.2, TOWN.z - 0.8, 0, { res: 1.3 });
const [westPts, westPaint] = arrowSign('Westen', { w: 3.4, h: 1.1, post: 0.8, size: 0.56 });
const H_west = piece(westPts, westPaint, TOWN.x + 4.9, TOWN.z + 3.0, 0.03, { res: 1.3, scale: 0.9 });
const H_nobahn = piece(discPts(1.0, 2.6, 'keine bahn'), noTrainPaint(1.0, 2.6), TOWN.x + 5.0, TOWN.z - 0.6, 0, { res: 1.3 });
// kutsche: the stagecoach crawls along the trail; "ueber 3 Wochen" vs "10 Tage"
const H_coach = piece(...dp(drawCoach, 9.4, 4.6, 'kutsche'), TRAIL.x + 1.5, TRAIL.z + 1.4, 0, { res: 1.3, scale: 0.8 });
const [wochPts, wochPaint] = signCard(['über', '3 Wochen'], { w: 2.9, h: 1.8, post: 3.7, size: 0.58, accent: C.red });
const H_wochen = piece(wochPts, wochPaint, TRAIL.x - 1.6, TRAIL.z - 1.6, 0.02, { res: 1.3 });
const [zehn2Pts, zehn2Paint] = signCard(['Pony:', '10 Tage'], { w: 2.5, h: 1.6, post: 3.5, size: 0.5, accent: '#3f8a5a' });
const H_zehn2 = piece(zehn2Pts, zehn2Paint, TRAIL.x + 2.9, TRAIL.z - 1.4, -0.03, { res: 1.3, scale: 0.85 });
// start: the rider at the start of the town, a "Pony Express" banner
const bannerPts = P2.fromDrawing((g) => { D.rect(g, -3.0, 0, 0.2, 4.4); D.rect(g, 2.8, 0, 0.2, 4.4); D.rect(g, -3.1, 3.3, 6.2, 1.3, 0.1); }, { w: 6.4, h: 4.7, name: 'banner' });
const bannerPaint = (P) => { plain('#7a5a36')(P); P.layer((g) => { g.fillRect(-3.0, 3.38, 6.0, 1.14); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-2.9, 3.45, 5.8, 0.1); g.fillRect(-2.9, 4.35, 5.8, 0.1); }, C.red, { lip: 0.4 }); lettered('Pony Express', { size: 0.7, y: 3.95 / 4.7, col: C.red, maxW: 5.2 / 6.4 })(P); };
const H_banner = piece(bannerPts, bannerPaint, TOWN.x - 9.0, TOWN.z - 0.2, 0, { res: 1.4 });
const H_riderS = piece(...dp(R_ON, 5.4, 4.8, 'reiter start'), TOWN.x - 8.0, TOWN.z + 2.4, 0, { res: 1.3, scale: 0.85 });
// reiter: across the map, a small rider runs the route; "Missouri", "Kalifornien", "3000 km"
const H_riderM = piece(...dp(R_ON, 5.4, 4.8, 'reiter karte'), ROUTE[0][0], ROUTE[0][1], 0, { res: 1.6, scale: 0.78 });
const [misPts, misPaint] = signCard(['Missouri'], { w: 3.1, h: 1.2, post: 0.5, size: 0.7, accent: C.red });
const H_mis = piece(misPts, misPaint, ROUTE[0][0] - 1.9, ROUTE[0][1] + 2.9, -0.03, { res: 1.6, scale: 1.2 });
const [kalPts, kalPaint] = signCard(['Kalifornien'], { w: 3.6, h: 1.2, post: 0.5, size: 0.7, accent: C.red });
const H_kal = piece(kalPts, kalPaint, ROUTE[ROUTE.length - 1][0] + 2.3, ROUTE[ROUTE.length - 1][1] + 2.9, 0.03, { res: 1.6, scale: 1.2 });
const [kmPts, kmPaint] = signCard(['3000 km'], { w: 3.4, h: 1.3, post: 1.8, size: 0.7, accent: C.blue });
const H_km = piece(kmPts, kmPaint, mx(-108), mz(49.5), 0, { res: 1.6, scale: 1.6 });
// wechsel: tired horse with the rider arriving (right), the fresh horse waiting (left), a clock
const H_tired = piece(...dp((gg, ink) => drawHorse(gg, ink, { pose: 'tired', saddle: true }), 5.4, 3.7, 'muedes pferd'), STATION.x + 2.1, STATION.z + 1.0, 0, { res: 1.3, scale: 0.8 });
const H_fresh = piece(...dp((gg, ink) => drawHorse(gg, ink, { pose: 'walk', saddle: true, col: C.horse2 }), 5.4, 3.95, 'frisches pferd'), STATION.x - 2.1, STATION.z + 1.0, 0, { res: 1.3, scale: 0.8 });
const H_riderJ = piece(...dp((gg, ink) => drawRiderSeated(gg, ink, { oy: 1.15 }), 1.8, 3.1, 'reiter sitzend'), STATION.x + 2.1, STATION.z + 1.12, 0, { res: 1.4, scale: 0.8 });
const H_clock = piece(discPts(0.8, 3.4, 'uhr'), clockPaint(0.8, 3.4), STATION.x + 2.6, STATION.z - 1.6, 0, { res: 1.3 });
// preis: a letter on the counter, its "5 $" price tag, a farmhand who can't believe it
const envPts = P2.fromDrawing((g) => { D.rect(g, -1.4, 0, 2.8, 1.8, 0.06); }, { w: 3.0, h: 1.9, name: 'brief' });
const envPaint = (P) => { plain('#f6efdc')(P);
  P.layer((g) => { g.beginPath(); g.moveTo(-1.35, 1.75); g.lineTo(0, 0.75); g.lineTo(1.35, 1.75); g.lineTo(1.25, 1.75); g.lineTo(0, 0.88); g.lineTo(-1.25, 1.75); g.closePath(); g.fill(); }, '#c8b890', { lip: 0.3 });
  P.layer((g) => { g.beginPath(); g.arc(0, 0.8, 0.22, 0, 7); g.fill(); }, '#b8392e', { lip: 0.5 });
  P.layer((g) => { g.fillRect(0.75, 1.15, 0.45, 0.5); }, '#2f5f9a', { lip: 0.3 }); };
const H_env = piece(envPts, envPaint, PRICE.x - 0.5, PRICE.z + 1.9, 0, { res: 1.6, scale: 1.0 });
const tagPts = P2.fromDrawing((g) => { D.poly(g, [[-1.0, 0], [0.9, 0], [1.3, 0.55], [0.9, 1.1], [-1.0, 1.1]]); }, { w: 2.5, h: 1.2, name: 'preisschild' });
const tagPaint = (P) => { plain('#f2c230')(P); P.layer((g) => { g.beginPath(); g.arc(0.85, 0.55, 0.12, 0, 7); g.fill(); }, '#7a5a20', { lip: 0.3 }); lettered('5 $', { size: 0.72, x: 0.42, y: 0.5, col: '#3a2412', maxW: 0.6 })(P); };
const H_tag = piece(tagPts, tagPaint, PRICE.x + 1.1, PRICE.z + 2.0, -0.08, { res: 1.6, scale: 0.95 });
const H_worker = stand(figure('Arbeiter', drawWorker, { w: 3.0, h: 3.8, side: '#4a5a7a' }), PRICE.x - 2.6, PRICE.z + 2.8, 0.08, { h: 4.0 });
// draht + telegraf: a line of telegraph poles across the land, the wire is strung pole to pole, a spark runs along it
const POLES = []; for (let i = 0; i < 9; i++) POLES.push([WIRE.x - 2.6 + i * 2.9, WIRE.z + 3.0 - i * 3.6]);
const TOP = 4.82;
const polePts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, 5.0); D.rect(g, -0.75, 4.55, 1.5, 0.2, 0.04); D.ell(g, -0.6, 4.85, 0.09, 0.12); D.ell(g, 0.6, 4.85, 0.09, 0.12); }, { w: 1.7, h: 5.1, name: 'mast' });
const polePaint = (P) => { plain('#7a5636')(P); P.layer((g) => { g.beginPath(); g.ellipse(-0.6, 4.85, 0.08, 0.11, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(0.6, 4.85, 0.08, 0.11, 0, 0, 7); g.fill(); }, '#7ab8a0', { lip: 0.4 }); };
const H_poles = POLES.map(([x, z]) => piece(polePts, polePaint, x, z, 0.1, { res: 1.2 }));
const WIRES = POLES.slice(1).map(([x1, z1], i) => {
  const [x0, z0] = POLES[i], L = Math.hypot(x1 - x0, z1 - z0);
  const h = piece(P2.shape.rect(L, 0.1), plain(C.wire), (x0 + x1) / 2, (z0 + z1) / 2, Math.atan2(-(z1 - z0), x1 - x0), { res: 1.4 }); h.lift = TOP; return h;
});
const POLE_L = []; { let s = 0; POLES.forEach((p, i) => { if (i) s += Math.hypot(p[0] - POLES[i - 1][0], p[1] - POLES[i - 1][1]); POLE_L.push(s); }); }
const H_lineman = piece(...dp(drawLineman, 2.0, 5.2, 'monteur'), POLES[2][0] - 0.9, POLES[2][1] + 0.35, 0.1, { res: 1.3 });
const officePts = P2.fromDrawing((g) => { D.rect(g, -2.2, 0, 4.4, 3.4); D.poly(g, [[-2.5, 3.3], [2.5, 3.3], [0, 4.6]]); }, { w: 5.2, h: 4.8, name: 'telegrafenamt' });
const H_office = piece(officePts, (P) => { plain('#c9b48a')(P); P.layer((g) => { g.beginPath(); g.moveTo(-2.5, 3.3); g.lineTo(2.5, 3.3); g.lineTo(0, 4.6); g.closePath(); g.fill(); }, '#6a4a3a', { lip: 0.8 });
  P.layer((g) => { g.fillRect(-1.7, 1.2, 1.1, 1.1); g.fillRect(0.6, 1.2, 1.1, 1.1); }, '#d7e2e4', { lip: 0.6, shadow: 1 }); }, POLES[0][0] - 3.0, POLES[0][1] - 1.4, 0.0, { res: 1.2 });
const H_operator = piece(...dp((gg, ink) => drawDeskMan(gg, ink, { visor: true, key: true }), 3.4, 3.6, 'telegrafist'), POLES[0][0] - 2.7, POLES[0][1] + 1.6, 0.0, { res: 1.3 });
const [telPts, telPaint] = signCard(['Telegraf'], { w: 3.4, h: 1.1, post: 4.9, size: 0.6, accent: C.blue });
const H_tel = piece(telPts, telPaint, POLES[0][0] - 3.0, POLES[0][1] - 0.3, 0.0, { res: 1.3 });
const [sekPts, sekPaint] = signCard(['Sekunden'], { w: 3.2, h: 1.1, post: 1.0, size: 0.56, accent: '#3f8a5a' });
const H_sek = piece(sekPts, sekPaint, POLES[0][0] + 0.2, POLES[0][1] + 2.4, -0.04, { res: 1.3, scale: 0.9 });
const sparkPts = P2.fromDrawing((g) => { D.poly(g, [[0.15, 1.4], [-0.45, 0.55], [-0.05, 0.6], [-0.25, 0], [0.45, 0.85], [0.05, 0.8], [0.35, 1.4]]); }, { w: 1.1, h: 1.5, name: 'funke' });
const sparkPaint = (P) => { P.gradient(C.sparkL, C.spark, 0.5); P.felt(0.2); P.glow((g) => { g.globalAlpha = 0.95; g.fillRect(-9, -9, 18, 18); }); };
const H_spark = piece(sparkPts, sparkPaint, POLES[0][0], POLES[0][1], 0, { res: 1.5, scale: 0.9 }); H.glowing(H_spark.group);
// ende + arbeitslos: the rider stands sadly beside his horse; "Ende", "18 Monate"; a second pole line runs behind the station
const H_riderSad = stand(figure('Reiter', (gg, ink) => drawRiderStand(gg, ink, { sad: true }), { w: 2.2, h: 3.8, side: C.shirt }), STATION.x + 7.8, STATION.z + 2.2, 0.05, { h: 3.9 });
const H_horseSad = piece(...dp((gg, ink) => drawHorse(gg, ink, { pose: 'tired', saddle: true, col: C.horse }), 5.4, 3.7, 'pferd ende'), STATION.x + 10.4, STATION.z + 1.4, -0.04, { res: 1.3, scale: 0.8 });
const [endePts, endePaint] = signCard(['Ende'], { w: 2.4, h: 1.2, post: 4.2, size: 0.72, accent: C.red });
const H_ende = piece(endePts, endePaint, STATION.x + 9.6, STATION.z - 0.6, 0, { res: 1.3 });
const [monPts, monPaint] = signCard(['18 Monate'], { w: 3.2, h: 1.1, post: 1.0, size: 0.56, accent: C.ink });
const H_mon = piece(monPts, monPaint, STATION.x + 6.9, STATION.z + 3.6, 0.03, { res: 1.3, scale: 0.85 });
const POLES2 = []; for (let i = 0; i < 8; i++) POLES2.push([STATION.x - 9 + i * 3.6, STATION.z - 8.5]);
const H_poles2 = POLES2.map(([x, z]) => piece(polePts, polePaint, x, z, 0.0, { res: 1.1 }));
const WIRES2 = POLES2.slice(1).map(([x1, z1], i) => { const [x0, z0] = POLES2[i]; const h = piece(P2.shape.rect(Math.hypot(x1 - x0, z1 - z0), 0.1), plain(C.wire), (x0 + x1) / 2, (z0 + z1) / 2, 0, { res: 1.2 }); h.lift = TOP; return h; });
const H_spark2 = piece(sparkPts, sparkPaint, POLES2[0][0], POLES2[0][1], 0, { res: 1.5, scale: 0.9 }); H.glowing(H_spark2.group);
const H_riderB = stand(figure('Reiter B', (gg, ink) => drawRiderStand(gg, ink, { sad: true }), { w: 2.2, h: 3.8, side: C.shirt }), STATION.x - 3.5, STATION.z + 1.6, 0.06, { h: 3.9 });
const H_riderC = stand(figure('Reiter C', (gg, ink) => { gg.save(); drawRiderStand(gg, ink, { sad: true }); gg.restore(); }, { w: 2.2, h: 3.8, side: '#3f6a8a' }), STATION.x + 1.5, STATION.z + 2.0, -0.04, { h: 3.6, scale: 0.94 });
const [zuPts, zuPaint] = signCard(['geschlossen'], { w: 3.4, h: 1.0, post: 1.2, size: 0.5, accent: C.red });
const H_zu = piece(zuPts, zuPaint, STATION.x - 1.0, STATION.z - 3.4, 0, { res: 1.3 });
// frage: a rider on the trail looks at you, a question mark
const H_riderF = piece(...dp(drawRiderOnHorse({ pose: 'walk' }), 5.4, 4.8, 'reiter frage'), TRAIL.x + 12.0, TRAIL.z + 1.6, 0, { res: 1.3, scale: 0.85 });
const H_frage = piece(discPts(1.0, 3.6, 'frage'), discPaint('?', 1.0, 3.6, '#1f4f7a'), TRAIL.x + 14.3, TRAIL.z + 0.4, -0.04, { res: 1.4 });
// cta: rider + horse, "Wilder Westen", the podcast logo, "Link in der Bio"
const H_riderZ = piece(...dp(R_ON, 5.4, 4.8, 'reiter cta'), END.x - 1.5, END.z + 0.6, 0.03, { res: 1.3, scale: 0.8 });
const [wwPts, wwPaint] = signCard(['Wilder Westen'], { w: 4.2, h: 1.1, post: 0.6, size: 0.56, accent: C.red });
const H_ww = piece(wwPts, wwPaint, END.x + 1.7, END.z + 2.6, 0.0, { res: 1.3, scale: 0.8 });
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const H_logo = piece(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); },
  END.x + 1.5, END.z - 1.6, 0.0, { res: 2.2 });
const [bioPts, bioPaint] = signCard(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.9, size: 0.66, col: '#f6efe0', accent: C.blue });
const H_bio = piece(bioPts, bioPaint, END.x - 0.2, END.z + 5.2, 0.0, { res: 1.3, scale: 0.85 });

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 60, wind: [0.4, 0.2] });
life.motes({ count: 50, colors: ['#f6eedc', '#e2d6bc'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(TOWN.x, 0, TOWN.z + 2);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_writer, H_riderA];
H.cue(0.05, () => {
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  H.fold(H_clerk, true, 0.3);
  for (const h of FIRST) H.fold(h, true, 0.3);
});
// [handle, cue (film time, null = stands from the pre-roll), visible from, visible until]
const pre = (h, id, until = id) => [h, S0(id) - 0.6, S0(id), S1(until)];        // stands silently when the shot opens
const pop = (h, id, key, lead = LEAD, until = id) => [h, V(id, key, lead), 0, S1(until)];   // pops on its word
// 05.12. enno: "es muessen nicht die ganze Zeit Figuren oder Objekte hochklappen, sie koennen auch schon stehen" ->
// main figures and the set already stand at the cut (pre / null), only 1-2 new things per shot pop on their word.
// quiet(): the piece rises without a paper sound (wire cascade after its first span, sparks).
const quiet = (e) => { e.quiet = true; return e; };
const STAGED = [
  [H_writer, null, 0, S1('hook')], [H_riderA, null, 0, S1('hook')], pop(H_zehn, 'hook', 'zehn'),
  pre(H_loco, 'bahn'), pre(H_west, 'bahn'), pop(H_1860, 'bahn', 'jahr'), pop(H_nobahn, 'bahn', 'eisenbahn'),
  pre(H_coach, 'kutsche'), pre(H_zehn2, 'kutsche'), pop(H_wochen, 'kutsche', 'drei'),
  pre(H_riderS, 'start'), pop(H_banner, 'start', 'pony'),
  pre(H_riderM, 'reiter'), pre(H_mis, 'reiter'), pre(H_kal, 'reiter'), pop(H_km, 'reiter', 'dreitausend'),
  pre(H_tired, 'wechsel'), pre(H_fresh, 'wechsel'), pre(H_riderJ, 'wechsel'), pop(H_clock, 'wechsel', 'stunden'),
  pre(H_env, 'preis'), pre(H_worker, 'preis'), pop(H_tag, 'preis', 'dollar'),
  ...H_poles.map((h) => pre(h, 'draht', 'telegraf')),
  ...WIRES.map((h, i) => { const e = i < 3 ? [h, V('draht', 'draht', LEAD + 0.1 - i * 0.12), 0, S1('telegraf')] : [h, V('draht', 'land', LEAD + 0.1 - (i - 3) * 0.08), 0, S1('telegraf')]; return (i === 0 || i === 3) ? e : quiet(e); }),
  pre(H_lineman, 'draht'),
  pre(H_office, 'telegraf'), pre(H_operator, 'telegraf'), pop(H_tel, 'telegraf', 'telegraf'), quiet([H_spark, V('telegraf', 'strom', 0.05), 0, S1('telegraf')]), pop(H_sek, 'telegraf', 'sekunden'),
  pre(H_riderSad, 'ende'), pre(H_horseSad, 'ende'), pop(H_ende, 'ende', 'ende'), pop(H_mon, 'ende', 'monaten'),
  ...H_poles2.map((h) => pre(h, 'ende', 'arbeitslos')), ...WIRES2.map((h) => pre(h, 'ende', 'arbeitslos')),
  quiet([H_spark2, V('arbeitslos', 'draht', 0.05), 0, S1('arbeitslos')]), pre(H_riderB, 'arbeitslos'), pre(H_riderC, 'arbeitslos'), pop(H_zu, 'arbeitslos', 'arbeitslos'),
  ...(SC.frage ? [pre(H_riderF, 'frage'), pop(H_frage, 'frage', 'mitgeritten')] : []),   // the question is optional
  [H_riderZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_ww, S0('cta') - 0.6, S0('cta'), S1('cta') + 1],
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
VIS.set(H_clerk, [[S0('preis'), S1('preis')]]);
const ease = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
const hop = (t, a, d = 0.42, hgt = 0.45) => (t > a && t < a + d ? Math.sin((t - a) / d * Math.PI) * hgt : 0);
const bob = (t, f = 7, a = 0.12) => Math.abs(Math.sin(t * f)) * a;   // gallop bounce
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // hook: the rider bounces in place, ready to go
  place(H_riderA, 0, 0, bob(t, 6, 0.1));
  // kutsche: the coach creeps west
  place(H_coach, -0.8 * ease(S0('kutsche'), S1('kutsche'), t));
  // start: on "Express" the rider gallops off to the west
  { const a = V('start', 'pony', 0.0), u = Math.min(1.0, Math.max(0, t - a)); place(H_riderS, -1.8 * u, 0, u > 0 ? bob(t, 9, 0.18) : 0); }
  // reiter: the small rider runs the route from Missouri to Kalifornien
  { const u = ease(S0('reiter') + 0.25, V('reiter', 'kalifornien', -0.35), t), [x, z] = along(ROUTE, ROUTE_L, 0.07 + 0.86 * u);
    H_riderM.group.position.set(x, 0.02 + (u > 0 && u < 1 ? bob(t, 9, 0.14) : 0), z + 0.15); }
  // wechsel: on "springen" the rider jumps from the tired horse to the fresh one, then they bounce off
  { const a = V('wechsel', 'springen', 0.05), u = ease(a, a + 0.55, t), seat = (2.75 - 1.15) * 0.8;
    const dx = (STATION.x - 2.1) - (STATION.x + 2.1), arc = Math.sin(u * Math.PI) * 1.2;
    const g = V('wechsel', 'pferd', 0.1), go = Math.min(0.6, Math.max(0, t - g)), gx = -0.45 * go, gb = go > 0 ? bob(t, 9, 0.15) : 0;
    H_riderJ.group.position.set(H_riderJ.base[0] + dx * u + (u >= 1 ? gx : 0), seat + arc + (u >= 1 ? gb : 0) + 0.02, H_riderJ.base[1]);
    place(H_fresh, gx, 0, gb); }
  // wires hang at the top of the poles
  for (const h of [...WIRES, ...WIRES2]) place(h, 0, 0, h.lift);
  // telegraf: the spark races down the line from the far pole to the office, again and again
  { const a = V('telegraf', 'strom', 0.05), PP = [[POLES[0][0] + (POLES[1][0] - POLES[0][0]) * 0.55, POLES[0][1] + (POLES[1][1] - POLES[0][1]) * 0.55], POLES[0]], PL = [0, POLE_L[1] * 0.55], u = ((Math.max(0, t - a)) / 0.4) % 1, [x, z] = along(PP, PL, u);
    H_spark.group.position.set(x, TOP - 0.55, z + 0.08); }
  { const a = V('arbeitslos', 'draht', 0.05), P2s = POLES2.slice(1, 4), L2 = [0, 3.6, 7.2];
    const u = ((Math.max(0, t - a)) / 0.9) % 1, [x, z] = along(P2s, L2, u); H_spark2.group.position.set(x, TOP - 0.55, z + 0.08); }
  // preis: the worker throws up his hands (a small hop)
  place(H_worker, 0, 0, hop(t, V('preis', 'tagesloehne', -0.25), 0.4, 0.3));
  // the price tag hangs on the letter's corner (counter height)
  place(H_env, 0, 0, 1.6); place(H_tag, 0, 0, 2.3);
  // cta: the rider bounces
  place(H_riderZ, 0, 0, bob(t, 6, 0.1));
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',       [TOWN.x - 0.35, 3.8, TOWN.z + 2.2], 0.0, 21, 23.5, 22.0, 'day'],
  ['bahn',       [TOWN.x + 7.0, 3.9, TOWN.z + 1.2], -0.04, 21, 24.5, 23.3, 'day'],
  ['kutsche',    [TRAIL.x + 0.8, 3.6, TRAIL.z + 0.6], 0.03, 20, 23.5, 22.3, 'day'],
  ['start',      [TOWN.x - 9.0, 3.9, TOWN.z + 1.4], 0.0, 21, 21.0, 19.8, 'day'],
  ['reiter',     [mx(-108.1), 0.4, mz(40.0)], 0.0, 56, 50.0, 48.8, 'day'],
  ['wechsel',    [STATION.x - 0.1, 3.6, STATION.z + 0.8], 0.0, 21, 26.5, 25.5, 'day'],
  ['preis',      [PRICE.x - 0.8, 4.0, PRICE.z + 1.4], 0.0, 20, 22.0, 20.8, 'day'],
  ['draht',      [POLES[2][0] + 0.4, 2.4, POLES[2][1] - 0.2], -0.1, 18, 21.0, 20.0, 'day'],
  ['telegraf',   [POLES[0][0] - 1.6, 4.0, POLES[0][1] + 0.6], 0.05, 20, 23.0, 21.8, 'day'],
  ['ende',       [STATION.x + 8.7, 3.8, STATION.z + 1.6], 0.02, 20, 22.5, 21.3, 'golden'],
  ['arbeitslos', [STATION.x - 1.0, 4.0, STATION.z + 0.4], -0.03, 20, 22.0, 20.8, 'golden'],
  ['frage',      [TRAIL.x + 12.8, 3.8, TRAIL.z + 1.0], 0.02, 20, 19.0, 18.0, 'day'],
  ['cta',        [END.x + 0.0, 4.4, END.z + 1.8], 0.0, 23, 22.5, 21.5, 'day'],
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
  ctx.post.o.focusBand = c.s.id === 'reiter' ? 0.6 : 0.42; ctx.post.o.maxBlur = 12; ctx.post.apply?.();
});
H.onRestart(() => { moodNow = null; });
H.start();
window.__NAMED = { H_writer, H_riderA, H_zehn, H_loco, H_1860, H_west, H_nobahn, H_coach, H_wochen, H_zehn2, H_banner, H_riderS, H_riderM, H_mis, H_kal, H_km,
  H_tired, H_fresh, H_riderJ, H_clock, H_clerk, H_env, H_tag, H_worker, H_lineman, H_office, H_operator, H_tel, H_sek, H_spark,
  H_riderSad, H_horseSad, H_ende, H_mon, H_riderB, H_riderC, H_zu, H_spark2, H_riderF, H_frage, H_riderZ, H_ww, H_logo, H_bio }; window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
