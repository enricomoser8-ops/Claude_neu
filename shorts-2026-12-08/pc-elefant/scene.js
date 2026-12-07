// Karls Elefant - Papercraft-Short 08.12. (key elefant), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-leonardo (06.12.). Alle Zeiten kommen aus data/timeline.json
// (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den
// Stichwoertern (Papiergeraeusch nur dort; leise = ohne Geraeusch).
//
// PAPER SPEC
// BRIEF   797-810: Karl der Grosse (Krone, weisser Bart, blaue Tunika, roter Mantel) vor seiner Pfalz in Aachen (Halle mit
//         Ziegeldach, achteckige Kapelle mit Schieferkuppel, ohne Kreuz), der Kalif in Bagdad (weisser Turban, gruen-blaue Robe)
//         vor seinem Palast (Sandstein, tuerkise Zwiebelkuppeln, Iwan-Bogen, Palmen; keine Halbmonde, keine Minarette),
//         ein grauer Asiatischer Elefant (Ruessel, grosse Ohren, kleine Stosszaehne, rote Decke mit Goldborte), Isaak (Reiserock,
//         Kappe, Stab) fuehrt ihn: Nordafrika (Sand, Meer, Segelschiff), Italien im Winter (Schnee, Haeuser, Stall), ueber die
//         Alpen (verschneite Gipfel, Tannen) nach Aachen; eine Landkarte Bagdad -> Nordafrika -> Schiff -> Italien -> Alpen -> Aachen;
//         staunende Menschen. Schilder: Bagdad, Aachen, 802, Abul Abbas, Isaak. Keine Fahnen, keine religioesen Zeichen.
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: der Elefant mit Isaak in den Alpen.
// STOCK   Karton, Pergament (Karte), Sandstein, Schnee.
// PALETTE Papier #ddd0b4, Elefant #a19d97/#8a8680, Decke #a8322c + Gold #d4a940, Karl-Blau #2f4f8a, Mantel-Rot #a8322c,
//         Kalif-Tuerkis #2c6a66, Kuppel #3f9aa0, Sand #e2c792, Meer #7fa6b6, Schnee #eef1f0, Tanne #3a5a46, Haut #ecc8a2.
// LIGHT   warmes Tageslicht von links (Fill 0,9); 'frost' (kalt, hell) fuer die Alpen und den Winter in Italien.
// LENS    fov 26 (kurze Seite), Pitch 20-24, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Pflaster in Aachen, Fliesen in Bagdad, Sand + Meer in Nordafrika, Schnee in Italien und den Alpen, Holz unter der Karte.
// MOTION  Welt + Hauptfiguren stehen beim Schnitt schon; nur 1-2 neue Dinge pro Satz poppen auf ihrem Stichwort auf (enno 05.12.);
//         Elefant und Isaak gehen langsam (Wippen), Karl streichelt den Ruessel, die Menschen staunen.
// LIFE    Staub im Licht, Wolkenschatten; Schneefall in Italien und in den Alpen.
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
  ground: '#ddd0b4', washA: '#d4c6a8', washB: '#e7dcc4', ink: '#2e2118', skin: '#ecc8a2', cream: '#f6efe0',
  ele: '#a19d97', eleD: '#8a8680', eleF: '#77736e', eleL: '#b6b2ab',
  blanket: '#a8322c', blanketD: '#86261f', gold: '#d4a940', goldD: '#b08a2a',
  karl: '#2f4f8a', karlD: '#233c6a', cloak: '#a8322c', cloakD: '#7e231e', white: '#ece6da',
  kalif: '#2c6a66', kalifD: '#1f4e4b', turban: '#f2ecdf',
  isaak: '#9a6a3a', isaakD: '#7a5028', isaakCloak: '#5f6a4c',
  stone: '#e3d6b6', stoneD: '#c9b994', roof: '#9a4a32', roofD: '#7a3622', slate: '#6c7a84', slateD: '#56626b',
  sand: '#e2c792', sandD: '#c9aa70', sandL: '#ecd6a6', dome: '#3f9aa0', domeD: '#2c7a80', tile: '#2e6e8e',
  sea: '#7fa6b6', seaD: '#6890a2', seaL: '#a6c4cf', snow: '#eef1f0', snowD: '#d6dde0', rock: '#8e969a', rockD: '#6f777c',
  fir: '#3a5a46', firL: '#4d7058', wood: '#8f6a44', woodD: '#5e4430', woodL: '#b48a5c', parch: '#efe2c0', sepia: '#5a3a1e',
  plaster: '#e8dcc0', red: '#b8392c', blue: '#2f5f9a', green: '#4f7a3a', palm: '#5b7d3e', palmD: '#46652e', trunk: '#8a6440',
  ochre: '#d9a65a', rose: '#d99a80', terra: '#b8603e',
};
// winter light: cold, bright, pale
const FROST = { key: '#f2f4fa', ki: 2.8, dir: [-0.7, 0.75, 0.45], fill: '#cfd8e6', fi: 1.0, sky: '#e2e8ee', skyG: '#a4acb6', si: 0.7, leak: '#7a8494', glow: 0.5,
  post: { exposure: 1.0, tint: [0.99, 1.0, 1.02], saturation: 0.9, haze: '#dde2e8' } };
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30, moods: { ...MOODS, frost: FROST }, mood: 'frost',
  bounds: { x0: -54, x1: 90, z0: -16, z1: 60 },
  view: { yaw: 0, pitch: 24, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff2dc', keyIntensity: 3.0, fill: '#efe4d2', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4ecdc', ground: '#c8b496' },
  lens: { haze: '#e2d6c0', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(802);

// areas: Aachen (palace), Bagdad (caliph's palace), end card, the map; front row: North Africa coast, Italy in winter, the Alps
const A = { x: 0, z: 0 }, B = { x: -36, z: 0 }, E = { x: 36, z: 0 }, M = { x: 72, z: 0 }, N = { x: -36, z: 44 }, I = { x: 0, z: 44 }, P = { x: 36, z: 44 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  const rect = (c, hw, z0, z1, fill, fringe = 'rgba(255,245,225,0.45)') => torn([[c.x - hw, c.z + z0], [c.x + hw, c.z + z0], [c.x + hw, c.z + z1], [c.x - hw, c.z + z1]], fill, fringe);
  // Aachen: pale cobbles
  rect(A, 13, -7, 9, '#cbc1aa');
  for (let z = A.z - 6.8; z < A.z + 8.8; z += 0.55) for (let x = A.x - 12.8 + ((Math.round(z * 4) % 2) ? 0.3 : 0); x < A.x + 12.7; x += 0.62) {
    g.fillStyle = P2.rgba(r() < 0.5 ? '#b3a990' : '#d8cfbb', 0.55); g.beginPath(); g.ellipse(X(x), Z(z), 0.27 * ppu, 0.2 * ppu, 0, 0, 7); g.fill(); }
  // Bagdad: sandstone tiles with a turquoise border
  rect(B, 13, -7, 9, '#e0c896');
  for (let x = B.x - 12.5; x < B.x + 12.5; x += 1.4) for (let z = B.z - 6.5; z < B.z + 8.5; z += 1.4) { g.fillStyle = P2.rgba(((Math.round(x / 1.4) + Math.round(z / 1.4)) % 2) ? '#cfae74' : '#ead6ac', 0.55); g.fillRect(X(x + 0.04), Z(z + 0.04), 1.32 * ppu, 1.32 * ppu); }
  g.strokeStyle = P2.rgba(C.dome, 0.55); g.lineWidth = 0.3 * ppu; g.strokeRect(X(B.x - 6), Z(B.z - 2), 12 * ppu, 9 * ppu);
  // end field: a pale card with a gold border
  rect(E, 10, -7, 8, '#eee4cc', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.gold, 0.6); g.lineWidth = 0.15 * ppu; g.strokeRect(X(E.x - 9.3), Z(E.z - 6.3), 18.6 * ppu, 13.6 * ppu);
  // the map's table: wood grain
  rect(M, 11, -7, 8, C.woodL, 'rgba(255,240,215,0.45)');
  g.strokeStyle = P2.rgba(C.woodD, 0.35); g.lineWidth = 0.06 * ppu;
  for (let z = M.z - 6.8; z < M.z + 7.8; z += 0.45) { g.beginPath(); g.moveTo(X(M.x - 10.8), Z(z)); for (let x = M.x - 10.8; x <= M.x + 10.8; x += 1.2) g.lineTo(X(x), Z(z + 0.08 * Math.sin(x * 0.7 + z))); g.stroke(); }
  // North Africa: sand on the right, the sea on the left
  rect(N, 13, -14, 13, C.sand);
  torn([[N.x - 13, N.z - 14], [N.x + 0.2, N.z - 14], [N.x - 0.4, N.z - 6], [N.x + 0.6, N.z - 1.5], [N.x - 0.6, N.z + 4], [N.x + 0.4, N.z + 13], [N.x - 13, N.z + 13]], C.sea, 'rgba(250,250,240,0.85)');
  g.strokeStyle = P2.rgba(C.seaL, 0.7); g.lineWidth = 0.1 * ppu;
  for (let k = 0; k < 70; k++) { const x = N.x - 12 + r() * 11, z = N.z - 13 + r() * 25; g.beginPath(); g.moveTo(X(x), Z(z)); g.quadraticCurveTo(X(x + 0.35), Z(z - 0.18), X(x + 0.7), Z(z)); g.stroke(); }
  for (let k = 0; k < 160; k++) { const x = N.x + 1 + r() * 11.5, z = N.z - 13 + r() * 25; g.fillStyle = P2.rgba(r() < 0.5 ? C.sandD : C.sandL, 0.55); g.beginPath(); g.ellipse(X(x), Z(z), 0.5 * ppu, 0.1 * ppu, 0, 0, 7); g.fill(); }
  // Italy and the Alps: snow, a trodden path
  rect(I, 13, -14, 13, C.snow, 'rgba(255,255,255,0.8)');
  rect(P, 13, -14, 13, C.snow, 'rgba(255,255,255,0.8)');
  for (const c of [I, P]) for (let k = 0; k < 120; k++) { const x = c.x - 12 + r() * 24, z = c.z - 13 + r() * 25; g.fillStyle = P2.rgba(C.snowD, 0.5); g.beginPath(); g.ellipse(X(x), Z(z), 0.6 * ppu, 0.14 * ppu, 0, 0, 7); g.fill(); }
  const path = (pts, w, col) => { g.strokeStyle = col; g.lineCap = 'round'; g.lineJoin = 'round'; g.lineWidth = w * ppu; g.beginPath(); pts.forEach(([x, z], i) => (i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z)))); g.stroke(); };
  path([[P.x + 12, P.z + 6], [P.x + 4, P.z + 2.6], [P.x - 2, P.z + 0.6], [P.x - 7, P.z - 1.2], [P.x - 12, P.z - 4]], 2.6, P2.rgba('#c9bca4', 0.7));
  path([[I.x + 12, I.z + 5], [I.x + 3, I.z + 1.4], [I.x - 4, I.z + 1.2], [I.x - 12, I.z + 3]], 2.4, P2.rgba('#cfc3ab', 0.6));
});

// ---------------------------------------------------------------- prints
const plain = (c) => (P) => { P.gradient(P2.shade(c, 0.08), P2.shade(c, -0.1), 0.5); P.felt(0.5); P.innerShade(P2.shade(c, -0.5), { alpha: 0.25, blurPx: 6 }); };
const lettered = (txt, { col = C.ink, size = 0.5, y = 0.5, x = 0.5, font = 'Georgia, serif', weight = 'bold', maxW = 0.86 } = {}) => (P) => P.draw((g) => {
  const { box } = P; g.save(); g.translate(box.x0 + box.w * x, box.y0 + box.h * y); g.scale(1, -1);
  g.font = `${weight} ${size}px ${font}`; { const mw = g.measureText(txt).width, lim = box.w * maxW; if (mw > lim) g.font = `${weight} ${size * lim / mw}px ${font}`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
});
// text at card coordinates (y up), shrunk to maxW (Windows-Georgia is wider than the cloud font)
const textAt = (P, txt, x, y, { size = 0.5, col = C.ink, maxW = 3, weight = 'bold', font = 'Georgia, serif' } = {}) => P.draw((g) => {
  g.save(); g.translate(x, y); g.scale(1, -1); g.font = `${weight} ${size}px ${font}`;
  { const mw = g.measureText(txt).width; if (mw > maxW) g.font = `${weight} ${size * maxW / mw}px ${font}`; }
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(txt, 0, 0); g.restore(); });

// ---------------------------------------------------------------- figures: a front card + a profile card behind it (a T)
const FIG = [];
function figure(name, drawFront, { w = 3, h = 4.2, side = null, sideW = 0.8, sideH = null, sideX = 0, sideDraw = null } = {}) {
  const g = new THREE.Group(); const T = 0.05; const body = new THREE.Group(); g.add(body);
  const mk = (piece, seed, { x = 0, z = 0, ry = 0 } = {}) => { const m = makeCard(piece[0], { paint: piece[1], paper: H.paper, thickness: T, edgeWidth: 0.035, pxPerUnit: 90, seed, back: 'mirror' }); m.position.set(x, 0, z); m.rotation.y = ry; body.add(m); return m; };
  mk(P2.drawnPiece(drawFront, { w, h, name }), 900 + FIG.length * 7);
  const sideCol = side || '#b9a27c';
  const sp = P2.drawnPiece(sideDraw || ((gg, ink) => { gg.fillStyle = ink(sideCol); D.rect(gg, -0.22, 0, 0.44, h * 0.64, 0.12); gg.fillStyle = ink(P2.shade(sideCol, 0.1)); D.ell(gg, 0, h * 0.68, 0.26, 0.32); }), { w: sideW, h: sideH || h * 0.9, name: name + ' side' });
  mk(sp, 950 + FIG.length * 7, { x: sideX, z: -T - sideW / 2 + 0.04, ry: -Math.PI / 2 });
  g.userData.body = body; FIG.push(g); return g;
}
const eyes = (gg, ink, y, dx = 0.12) => { gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, -dx, y, 0.045, 0.055); D.ell(gg, dx, y, 0.045, 0.055); };
const smile = (gg, ink, y, w = 0.16) => { gg.fillStyle = ink('#9a4a32', 'print'); D.poly(gg, [[-w / 2, y + 0.03], [w / 2, y + 0.03], [w * 0.3, y - 0.03], [-w * 0.3, y - 0.03]]); };
const ooh = (gg, ink, y) => { gg.fillStyle = ink('#5a2418', 'print'); D.ell(gg, 0, y, 0.07, 0.09); };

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
// a signpost board shaped as an arrow (dir -1 = points left, 1 = right)
function arrowCard(txt, dir, { w = 3.2, h = 1.05, post = 3.6, col = '#f4e6c4', ink = '#3a2412', size = 0.56, accent = null } = {}) {
  const tip = 0.6, arrow = (x0, x1, y0, y1, t) => { const pts = [[x0, y0], [x1 - t, y0], [x1, (y0 + y1) / 2], [x1 - t, y1], [x0, y1]]; return dir > 0 ? pts : pts.map(([x, y]) => [-x, y]); };
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.poly(gg, arrow(-w / 2, w / 2, post, post + h, tip)); }, { w: w + 0.3, h: post + h + 0.2, name: 'pfeil ' + txt });
  return [pts, (P) => { plain('#8a6440')(P);
    P.layer((gg) => { D.poly(gg, arrow(-w / 2 + 0.09, w / 2 - 0.1, post + 0.09, post + h - 0.09, tip - 0.06)); }, col, { lip: 1, shadow: 1 });
    if (accent) P.layer((gg) => { gg.fillRect(dir > 0 ? -w / 2 + 0.25 : -w / 2 + tip, post + 0.2, w - tip - 0.25, 0.07); }, accent, { lip: 0.4 });
    textAt(P, txt, -dir * tip * 0.45, post + h / 2 + 0.03, { size, col: ink, maxW: w - tip - 0.45 }); }];
}
// a round cream placard on a paper stick with one big printed sign
const discPts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + 0.3); D.ell(g, 0, lift + r, r, r); }, { w: 2 * r + 0.2, h: lift + 2 * r + 0.1, name });
const discPaint = (ch, r, lift, col, bg = '#f6efe0') => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, bg, { lip: 1, shadow: 1 });
  P.draw((g) => { g.save(); g.translate(0, lift + r); g.scale(1, -1); g.font = `900 ${r * 1.55}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(ch, 0, r * 0.1); g.restore(); });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };

// ---------------------------------------------------------------- people
// one body for everyone: o = { robe, long, cloak, hair, beard, hat, arms, mouth, staff, bag, scroll, legs }
// arms: 'down' | 'up' (amazed) | 'open' (welcoming) | 'pet' (right hand out to the trunk) | 'staff' (right hand on a staff) | 'scroll'
function personBody(gg, ink, o) {
  const { robe, robeD = P2.shade(robe, -0.22), long = false, cloak = null, hair = '#5a3a26', beard = null, hat = null, arms = 'down',
    mouth = 'smile', legs = '#4a3a30', shoes = '#3a2418', bag = null, trim = null, sleeve = robe } = o;
  if (arms === 'staff') { gg.fillStyle = ink(C.woodD); D.rect(gg, 0.86, 0, 0.11, 3.95, 0.04); }
  if (cloak) { gg.fillStyle = ink(cloak); D.poly(gg, [[-0.58, 2.8], [0.58, 2.8], [0.84, 0.55], [0.5, 0.42], [-0.5, 0.42], [-0.84, 0.55]]); }
  if (!long) { gg.fillStyle = ink(legs); D.rect(gg, -0.3, 0.1, 0.24, 1.0, 0.08); D.rect(gg, 0.06, 0.1, 0.24, 1.0, 0.08);
    gg.fillStyle = ink(shoes); D.rect(gg, -0.38, 0, 0.34, 0.18, 0.08); D.rect(gg, 0.04, 0, 0.34, 0.18, 0.08); }
  gg.fillStyle = ink(robe);
  if (long) D.poly(gg, [[-0.74, 0.04], [0.74, 0.04], [0.54, 2.78], [-0.54, 2.78]]);
  else D.poly(gg, [[-0.62, 0.92], [0.62, 0.92], [0.5, 2.78], [-0.5, 2.78]]);
  if (trim) { gg.fillStyle = ink(trim, 'print'); if (long) { D.rect(gg, -0.1, 0.04, 0.2, 2.7); D.rect(gg, -0.72, 0.06, 1.44, 0.12); } else { D.rect(gg, -0.6, 0.94, 1.2, 0.1); D.rect(gg, -0.08, 0.96, 0.16, 1.8); } }
  gg.fillStyle = ink(robeD, 'print'); D.rect(gg, -0.56, 1.66, 1.12, 0.12);   // belt
  if (bag) { gg.fillStyle = ink(bag); D.poly(gg, [[-0.45, 2.7], [-0.3, 2.75], [0.62, 1.45], [0.48, 1.4]]); D.rect(gg, 0.3, 0.95, 0.62, 0.6, 0.1); }
  // arms
  gg.fillStyle = ink(sleeve); const hand = []; const sk = (x, y) => hand.push([x, y]);
  const armTo = (sx, hx, hy) => { D.poly(gg, [[sx - 0.11 * Math.sign(sx), 2.72], [sx + 0.12 * Math.sign(sx), 2.62], [hx + 0.1 * Math.sign(sx), hy + 0.02], [hx - 0.1 * Math.sign(sx), hy - 0.04]]); sk(hx, hy); };
  if (arms === 'up') { armTo(-0.5, -1.0, 3.6); armTo(0.5, 1.0, 3.6); }
  else if (arms === 'open') { armTo(-0.5, -1.02, 1.95); armTo(0.5, 1.02, 1.95); }
  else if (arms === 'pet') { D.rect(gg, -0.74, 1.5, 0.22, 1.22, 0.09); sk(-0.63, 1.48); armTo(0.5, 1.22, 2.32); }
  else if (arms === 'staff') { D.rect(gg, -0.74, 1.5, 0.22, 1.22, 0.09); sk(-0.63, 1.48); armTo(0.5, 0.92, 1.95); }
  else if (arms === 'scroll') { armTo(-0.5, -0.32, 1.95); armTo(0.5, 0.32, 1.95); }
  else { D.rect(gg, -0.74, 1.5, 0.22, 1.22, 0.09); D.rect(gg, 0.52, 1.5, 0.22, 1.22, 0.09); sk(-0.63, 1.48); sk(0.63, 1.48); }
  if (arms === 'scroll') { gg.fillStyle = ink(C.parch); D.rect(gg, -0.62, 1.8, 1.24, 0.3, 0.1); gg.fillStyle = ink('#b8392c', 'print'); D.rect(gg, -0.05, 1.8, 0.1, 0.3); }
  gg.fillStyle = ink(C.skin); for (const [x, y] of hand) D.ell(gg, x, y, 0.11, 0.11);
  if (arms === 'staff') { gg.fillStyle = ink(C.woodD, 'print'); D.rect(gg, 0.86, 1.86, 0.11, 0.2); }
  // head
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.72, 0.2, 0.16); D.ell(gg, 0, 3.12, 0.31, 0.37);
  if (hat !== 'scarf' && hat !== 'turban') { gg.fillStyle = ink(hair); D.ell(gg, 0, 3.36, 0.33, 0.14); D.rect(gg, -0.36, 2.9, 0.1, 0.45, 0.05); D.rect(gg, 0.26, 2.9, 0.1, 0.45, 0.05); }
  if (beard) { gg.fillStyle = ink(beard); D.poly(gg, [[-0.32, 3.04], [0.32, 3.04], [0.3, 2.7], [0.12, 2.42], [0, 2.36], [-0.12, 2.42], [-0.3, 2.7]]); gg.fillStyle = ink(P2.shade(beard, -0.2), 'print'); D.rect(gg, -0.1, 2.86, 0.2, 0.05); }
  if (hat === 'crown') { gg.fillStyle = ink(C.gold); D.poly(gg, [[-0.36, 3.36], [0.36, 3.36], [0.4, 3.86], [0.22, 3.64], [0.12, 3.92], [0, 3.7], [-0.12, 3.92], [-0.22, 3.64], [-0.4, 3.86]]);
    gg.fillStyle = ink(C.goldD, 'print'); D.rect(gg, -0.36, 3.36, 0.72, 0.08); gg.fillStyle = ink(C.red, 'print'); D.ell(gg, 0, 3.52, 0.06, 0.06); gg.fillStyle = ink(C.blue, 'print'); D.ell(gg, -0.22, 3.5, 0.05, 0.05); D.ell(gg, 0.22, 3.5, 0.05, 0.05); }
  else if (hat === 'turban') { gg.fillStyle = ink(C.turban); D.ell(gg, 0, 3.42, 0.46, 0.3); D.ell(gg, 0, 3.62, 0.34, 0.22);
    gg.fillStyle = ink('#d8cfbc', 'print'); D.rect(gg, -0.4, 3.36, 0.8, 0.05); D.rect(gg, -0.34, 3.52, 0.68, 0.04);
    gg.fillStyle = ink(C.red); D.ell(gg, 0, 3.47, 0.08, 0.09); gg.fillStyle = ink(C.gold); D.poly(gg, [[0.02, 3.52], [0.1, 3.52], [0.2, 4.0], [0.12, 4.02]]); }
  else if (hat === 'cap') { gg.fillStyle = ink(o.capCol || '#6a4a2e'); D.ell(gg, 0, 3.46, 0.36, 0.18); D.rect(gg, -0.36, 3.34, 0.72, 0.12, 0.04); }
  else if (hat === 'hat') { gg.fillStyle = ink(o.capCol || '#5a4a32'); D.rect(gg, -0.52, 3.38, 1.04, 0.1, 0.04); D.rect(gg, -0.28, 3.44, 0.56, 0.34, 0.08); }
  else if (hat === 'scarf') { gg.fillStyle = ink(o.capCol || '#f0e8d6'); D.ell(gg, 0, 3.3, 0.42, 0.34); D.poly(gg, [[-0.42, 3.3], [-0.5, 2.62], [-0.18, 2.66], [-0.3, 3.1]]); D.poly(gg, [[0.42, 3.3], [0.5, 2.62], [0.18, 2.66], [0.3, 3.1]]);
    gg.fillStyle = ink(C.skin); D.ell(gg, 0, 3.08, 0.25, 0.3); }
  eyes(gg, ink, 3.15, 0.11);
  if (!beard) { if (mouth === 'o') ooh(gg, ink, 2.9); else smile(gg, ink, 2.92, 0.14); } else if (mouth === 'o') ooh(gg, ink, 2.92);
}
const person = (name, o, h = 4.2) => figure(name, (gg, ink) => personBody(gg, ink, o), { w: 3.0, h, side: o.robe });
const KARL = { robe: C.karl, trim: C.gold, cloak: C.cloak, hair: '#d6d0c4', beard: C.white, hat: 'crown', legs: '#8a3a2a', shoes: '#3a2418' };
const KALIF = { robe: C.kalif, long: true, trim: C.gold, beard: '#2a2018', hair: '#2a2018', hat: 'turban', sleeve: C.kalifD };
const ISAAK = { robe: C.isaak, cloak: C.isaakCloak, beard: '#5a3a22', hair: '#5a3a22', hat: 'cap', arms: 'staff', legs: '#4a3a30' };
const karl = (arms = 'down') => person('Karl ' + arms, { ...KARL, arms });
const kalif = (arms = 'open') => person('Kalif ' + arms, { ...KALIF, arms });
const isaak = (arms = 'staff') => person('Isaak ' + arms, { ...ISAAK, arms });

// ---------------------------------------------------------------- the elephant (side view, a grey Asian elephant)
// dir -1: faces left. blanket: the red caparison with a gold border; bow: a big red ribbon (the gift)
function elephantBody(gg, ink, { s = -1, bow = false, blanket = true } = {}) {
  const X = (x) => s * x, PT = (pts) => pts.map(([x, y]) => [X(x), y]);
  const R = (x, y, w, h, r = 0) => D.rect(gg, s > 0 ? x : -x - w, y, w, h, r);
  const El = (x, y, rx, ry, rot = 0) => D.ell(gg, X(x), y, rx, ry, s * rot);
  // far legs and the tail
  gg.fillStyle = ink(C.eleF); R(-1.75, 0, 0.64, 2.2, 0.22); R(0.95, 0, 0.64, 2.2, 0.22);
  gg.fillStyle = ink(C.eleD); D.poly(gg, PT([[-2.45, 3.3], [-2.3, 3.15], [-2.72, 1.8], [-2.9, 1.86]])); gg.fillStyle = ink('#4a4440'); El(-2.84, 1.72, 0.14, 0.22);
  // body, near legs, head with its two domes, the trunk
  gg.fillStyle = ink(C.ele); El(-0.35, 2.85, 2.35, 1.55);
  R(-2.25, 0, 0.8, 2.6, 0.26); R(0.35, 0, 0.8, 2.6, 0.26);
  El(1.75, 3.35, 1.15, 1.2); El(1.4, 4.12, 0.72, 0.52); El(2.02, 4.18, 0.6, 0.48);
  D.poly(gg, PT([[2.2, 3.45], [2.86, 3.1], [3.12, 2.25], [3.14, 1.25], [3.06, 0.72], [3.34, 0.46], [3.18, 0.18], [2.78, 0.42], [2.62, 1.2], [2.54, 2.05], [2.18, 2.6]]));
  // shading prints: belly, leg wrinkles, trunk rings, toenails
  gg.fillStyle = ink(C.eleD, 'print'); El(-0.35, 1.6, 1.7, 0.28);
  for (const lx of [-2.25, 0.35]) for (const y of [0.85, 1.15, 1.45]) R(lx + 0.14, y, 0.5, 0.05);
  for (const y of [1.0, 1.35, 1.7, 2.05, 2.4]) R(2.66, y, 0.42, 0.05);
  gg.fillStyle = ink('#efe6d2', 'print'); for (const lx of [-2.25, 0.35]) for (const dx of [0.17, 0.4, 0.63]) El(lx + dx, 0.1, 0.09, 0.07);
  // the ear (big, a flap behind the eye) with pink freckles on its rim
  gg.fillStyle = ink('#7a756f'); D.poly(gg, PT([[1.0, 4.05], [1.55, 4.1], [1.75, 3.6], [1.7, 2.9], [1.45, 2.25], [1.2, 2.1], [1.02, 2.45], [0.75, 3.0], [0.72, 3.6]]));
  gg.fillStyle = ink('#c9a29c', 'print'); for (const [x, y] of [[0.85, 3.4], [0.9, 3.0], [1.05, 2.6], [0.8, 3.75], [1.25, 2.35]]) El(x, y, 0.07, 0.06);
  gg.fillStyle = ink(C.eleL, 'print'); D.poly(gg, PT([[1.5, 3.95], [1.6, 3.6], [1.55, 3.0], [1.45, 3.05], [1.48, 3.6], [1.38, 3.92]]));
  // tusk, eye, mouth
  gg.fillStyle = ink('#f4ecda'); D.poly(gg, PT([[2.4, 2.58], [2.62, 2.66], [2.98, 2.12], [2.86, 2.04]]));
  gg.fillStyle = ink('#2a2420', 'print'); El(2.25, 3.62, 0.1, 0.12); gg.fillStyle = ink('#f6f2ea', 'print'); El(2.28, 3.67, 0.035, 0.035);
  gg.fillStyle = ink(C.eleD, 'print'); D.poly(gg, PT([[2.08, 3.86], [2.4, 3.84], [2.42, 3.78], [2.1, 3.8]]));
  gg.fillStyle = ink('#b87872', 'print'); El(2.38, 2.76, 0.14, 0.07, -0.3);
  if (blanket) {   // the red caparison over the back, following the body's top edge
    const top = (x) => 2.85 + 1.55 * Math.sqrt(Math.max(0, 1 - ((x + 0.35) / 2.35) ** 2)) - 0.02;
    const xs = []; for (let x = -1.85; x <= 0.85 + 1e-6; x += 0.15) xs.push(x);
    gg.fillStyle = ink(C.blanket); D.poly(gg, PT([...xs.map((x) => [x, top(x)]), [0.85, 2.15], [-1.85, 2.15]]));
    gg.fillStyle = ink(C.gold); R(-1.85, 2.15, 2.7, 0.24);
    gg.fillStyle = ink(C.blanketD, 'print'); for (let k = 0; k < 4; k++) El(-1.35 + k * 0.6, 3.1, 0.14, 0.14);
    gg.fillStyle = ink(C.gold, 'print'); for (let k = 0; k < 4; k++) El(-1.35 + k * 0.6, 3.1, 0.07, 0.07);
    gg.fillStyle = ink(C.gold); for (let k = 0; k < 7; k++) D.poly(gg, PT([[-1.75 + k * 0.42, 2.16], [-1.55 + k * 0.42, 2.16], [-1.65 + k * 0.42, 1.92]]));
  }
  if (bow) {   // a big red ribbon on the back: the gift
    gg.fillStyle = ink('#e2b236'); El(-0.85, 4.55, 0.5, 0.3, 0.35); El(0.05, 4.55, 0.5, 0.3, -0.35);
    D.poly(gg, PT([[-0.45, 4.4], [-0.75, 3.95], [-0.55, 3.95], [-0.38, 4.25]])); D.poly(gg, PT([[-0.25, 4.4], [0.05, 3.95], [-0.15, 3.9], [-0.32, 4.25]]));
    gg.fillStyle = ink('#b8862a', 'print'); El(-0.85, 4.55, 0.22, 0.12, 0.35); El(0.05, 4.55, 0.22, 0.12, -0.35);
    gg.fillStyle = ink('#f0c850'); El(-0.4, 4.5, 0.17, 0.17);
  }
}
const elephant = ({ dir = -1, bow = false, blanket = true } = {}) => figure('Elefant' + (bow ? ' Schleife' : ''), (gg, ink) => elephantBody(gg, ink, { s: dir, bow, blanket }),
  { w: 7.2, h: 5.2, side: C.ele, sideW: 1.9, sideH: 4.6, sideX: dir * -0.35,
    sideDraw: (gg, ink) => { gg.fillStyle = ink(C.eleD); D.rect(gg, -0.85, 0, 0.7, 2.4, 0.2); D.rect(gg, 0.15, 0, 0.7, 2.4, 0.2); gg.fillStyle = ink(C.ele); D.ell(gg, 0, 2.85, 0.95, 1.5); } });

// ---------------------------------------------------------------- props and buildings
const disc = (ch, r, lift, col, x, z, yaw = 0, o = {}) => piece(discPts(r, lift, 'disc ' + ch), discPaint(ch, r, lift, col), x, z, yaw, { res: 1.3, ...o });
const sign = (lines, o, x, z, yaw = 0, po = {}) => { const [p, pa] = signCard(lines, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
const arrow = (txt, dir, o, x, z, yaw = 0, po = {}) => { const [p, pa] = arrowCard(txt, dir, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
// a snowflake on a round placard
const FR = 0.85, FL = 4.9;
const flakePaint = (P) => { plain('#7a5a36')(P); const cy = FL + FR;
  P.layer((g) => { g.beginPath(); g.arc(0, cy, FR, 0, 7); g.fill(); }, '#dfeaf2', { lip: 1, shadow: 1 });
  P.layer((g) => { g.lineWidth = 0.13; g.lineCap = 'round'; for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3, c = Math.cos(a), s = Math.sin(a);
    g.beginPath(); g.moveTo(0, cy); g.lineTo(c * FR * 0.74, cy + s * FR * 0.74); g.stroke();
    for (const t of [0.34, 0.5]) { const bx = c * t, by = cy + s * t; for (const sg of [-1, 1]) { const b = a + sg * 0.8; g.beginPath(); g.moveTo(bx, by); g.lineTo(bx + Math.cos(b) * 0.2, by + Math.sin(b) * 0.2); g.stroke(); } } } }, '#3f78a8', { lip: 0.4, shadow: 0.5 });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };

const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
const flatCard = (pts, paint, x, z, o = {}) => add(H.popup(pts, paint, { x, z, yaw: 0, res: 0.8, ...o }));
const archPath = (g, x, y, w, h) => { g.beginPath(); g.moveTo(x - w / 2, y); g.lineTo(x - w / 2, y + h - w / 2); g.arc(x, y + h - w / 2, w / 2, Math.PI, 0, true); g.lineTo(x + w / 2, y); g.closePath(); g.fill(); };
const pointedArch = (g, x, y, w, h) => { g.beginPath(); g.moveTo(x - w / 2, y); g.lineTo(x - w / 2, y + h * 0.62); g.quadraticCurveTo(x - w / 2, y + h * 0.9, x, y + h); g.quadraticCurveTo(x + w / 2, y + h * 0.9, x + w / 2, y + h * 0.62); g.lineTo(x + w / 2, y); g.closePath(); g.fill(); };

// Aachen: the palace (Pfalz): the long hall with its tiled roof on the left, the octagonal chapel with a slate dome on the right
const PAL_OUT = (g) => { D.rect(g, -9, 0, 10.4, 5.6); D.poly(g, [[-9.3, 5.5], [1.7, 5.5], [0.9, 7.3], [-8.5, 7.3]]); D.rect(g, 1.2, 0, 7.6, 6.6); D.rect(g, 2.4, 6.5, 5.2, 1.9);
  D.ell(g, 5.0, 8.35, 2.6, 2.0); D.rect(g, 4.72, 10.0, 0.56, 0.75); D.ell(g, 5.0, 10.85, 0.22, 0.22); };
const palacePts = P2.fromDrawing(PAL_OUT, { w: 18.8, h: 11.3, name: 'pfalz' });
const palacePaint = (P) => { P.gradient('#ece0c2', C.stone, 0.5); P.felt(0.5);
  P.layer((g) => { for (let y = 0.4; y < 6.4; y += 0.55) g.fillRect(-9, y, 17.8, 0.04); }, C.stoneD, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { D.poly(g, [[-9.3, 5.5], [1.7, 5.5], [0.9, 7.3], [-8.5, 7.3]]); }, C.roof, { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let y = 5.75; y < 7.2; y += 0.38) g.fillRect(-9, y, 10.4, 0.06); }, C.roofD, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { for (const x of [-7.6, -5.4, -3.2, -1.0]) archPath(g, x, 1.4, 0.9, 2.6); for (const x of [-7.6, -5.4, -3.2, -1.0]) archPath(g, x, 4.3, 0.6, 0.95); }, '#3e352c', { lip: 0.6, shadow: 1 });
  P.layer((g) => { D.rect(g, 2.4, 6.5, 5.2, 1.9); }, '#d6c7a2', { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { g.beginPath(); g.ellipse(5.0, 8.35, 2.6, 2.0, 0, 0, Math.PI); g.fill(); }, C.slate, { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let k = -3; k <= 3; k++) { g.beginPath(); g.ellipse(5.0, 8.35, Math.abs(k) * 0.8 + 0.05, 2.0, 0, 0, Math.PI); g.lineWidth = 0.08; g.strokeStyle = '#4a565e'; g.stroke(); } }, C.slateD, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { D.rect(g, 4.72, 10.0, 0.56, 0.75); g.beginPath(); g.arc(5.0, 10.85, 0.22, 0, 7); g.fill(); }, C.gold, { lip: 0.5 });
  P.layer((g) => { archPath(g, 5.0, 0, 1.9, 3.2); for (const x of [2.5, 7.5]) archPath(g, x, 2.0, 0.8, 2.0); for (const x of [3.4, 5.0, 6.6]) archPath(g, x, 6.8, 0.6, 1.2); }, '#3e352c', { lip: 0.6, shadow: 1 });
  P.layer((g) => { for (const x of [1.2, 3.9, 6.1, 8.5]) g.fillRect(x, 0, 0.3, 6.6); g.fillRect(1.2, 6.3, 7.6, 0.3); }, '#d2c19a', { lip: 0.6, shadow: 0.6 });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 10 }); };
flatCard(palacePts, palacePaint, A.x - 1.0, A.z - 4.6, { res: 0.9 });
flatCard(palacePts, palacePaint, E.x - 1.0, E.z - 6.5, { res: 0.7 });
// round hedges and a well in Aachen
const bushPrint = (col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.15), 0.3); P.felt(0.5); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.35, blurPx: 8 }); };
const bushPts = P2.fromDrawing((g) => { D.ell(g, -0.6, 1.0, 1.0, 1.0); D.ell(g, 0.6, 1.1, 1.05, 1.1); D.ell(g, 0, 1.6, 1.0, 0.95); D.rect(g, -1.4, 0, 2.8, 1.0); }, { w: 3.4, h: 2.8, name: 'hecke' });
for (const [x, z] of [[A.x - 8.5, A.z - 2.4], [A.x + 8.5, A.z - 2.4], [A.x - 6.5, A.z + 4.5], [A.x + 7.2, A.z + 5.2], [E.x - 8, E.z - 4], [E.x + 8, E.z - 4]]) add(H.popup(bushPts, bushPrint('#55703f'), { x, z, yaw: 0.1 }));
// Bagdad: the caliph's palace: sandstone wall, the great arch (iwan) with turquoise tiles, onion domes (no crescents)
const onion = (g, cx, y0, w, h) => { g.beginPath(); g.moveTo(cx - w * 0.42, y0); g.bezierCurveTo(cx - w * 0.75, y0 + h * 0.35, cx - w * 0.5, y0 + h * 0.7, cx, y0 + h); g.bezierCurveTo(cx + w * 0.5, y0 + h * 0.7, cx + w * 0.75, y0 + h * 0.35, cx + w * 0.42, y0); g.closePath(); g.fill(); };
const BAG_OUT = (g) => { D.rect(g, -9, 0, 18, 4.9); for (let x = -9; x < 8.9; x += 0.9) D.poly(g, [[x + 0.1, 4.85], [x + 0.8, 4.85], [x + 0.8, 5.15], [x + 0.6, 5.15], [x + 0.6, 5.4], [x + 0.3, 5.4], [x + 0.3, 5.15], [x + 0.1, 5.15]]);
  D.rect(g, -2.8, 0, 5.6, 7.4); D.rect(g, -2.0, 7.3, 4.0, 0.9); onion(g, 0, 8.1, 4.2, 3.0); D.rect(g, -0.06, 11.0, 0.12, 0.7); D.ell(g, 0, 11.3, 0.16, 0.16);
  for (const sx of [-1, 1]) { D.rect(g, sx * 6.6 - 0.8, 0, 1.6, 7.0); onion(g, sx * 6.6, 6.95, 1.9, 1.6); D.rect(g, sx * 6.6 - 0.05, 8.45, 0.1, 0.5); } };
const bagdadPts = P2.fromDrawing(BAG_OUT, { w: 18.4, h: 12.0, name: 'palast bagdad' });
flatCard(bagdadPts, (P) => { P.gradient('#ecd4a2', C.sand, 0.5); P.felt(0.5);
  P.layer((g) => { for (let y = 0.5; y < 7.2; y += 0.6) g.fillRect(-9, y, 18, 0.04); }, C.sandD, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.fillRect(-9, 4.3, 18, 0.32); g.fillRect(-2.8, 6.8, 5.6, 0.36); for (const sx of [-1, 1]) g.fillRect(sx * 6.6 - 0.8, 6.3, 1.6, 0.3); }, C.tile, { lip: 0.5, shadow: 0.5 });
  P.layer((g) => { for (let x = -8.8; x < 8.8; x += 0.45) { g.beginPath(); g.moveTo(x, 4.36); g.lineTo(x + 0.2, 4.56); g.lineTo(x + 0.4, 4.36); g.fill(); } }, '#f2ead6', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { pointedArch(g, 0, 0, 4.4, 6.4); }, C.dome, { lip: 0.8, shadow: 1 });
  P.layer((g) => { pointedArch(g, 0, 0, 3.6, 5.8); }, '#24414e', { lip: 0.6, shadow: 1 });
  P.layer((g) => { for (const [x, y] of [[-1.1, 4.6], [1.1, 4.6], [0, 5.3]]) { g.beginPath(); g.moveTo(x, y + 0.25); g.lineTo(x + 0.2, y); g.lineTo(x, y - 0.25); g.lineTo(x - 0.2, y); g.fill(); } }, C.gold, { lip: 0.3 });
  P.layer((g) => { for (const x of [-7.6, -5.4, -4.2, 4.2, 5.4, 7.6]) pointedArch(g, x, 1.5, 0.7, 1.7); for (const sx of [-1, 1]) pointedArch(g, sx * 6.6, 4.9, 0.5, 1.0); }, '#2e3e48', { lip: 0.5, shadow: 0.8 });
  P.layer((g) => { onion(g, 0, 8.1, 4.2, 3.0); for (const sx of [-1, 1]) onion(g, sx * 6.6, 6.95, 1.9, 1.6); }, C.dome, { lip: 0.9, shadow: 1 });
  P.layer((g) => { g.lineWidth = 0.09; g.strokeStyle = '#2a6a70'; for (const k of [-0.5, 0, 0.5]) { g.beginPath(); g.moveTo(k * 2.6, 8.15); g.quadraticCurveTo(k * 1.4, 10.2, 0, 11.05); g.stroke(); } }, C.domeD, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { D.rect(g, -2.0, 7.3, 4.0, 0.9); g.fillRect(-0.06, 11.0, 0.12, 0.7); g.beginPath(); g.arc(0, 11.3, 0.16, 0, 7); g.fill(); for (const sx of [-1, 1]) g.fillRect(sx * 6.6 - 0.05, 8.45, 0.1, 0.5); }, C.gold, { lip: 0.5, shadow: 0.5 });
  P.innerShade('#5a3a10', { alpha: 0.25, blurPx: 10 }); }, B.x, B.z - 4.6, { res: 0.9 });
// palms (Bagdad and North Africa)
const palmPts = P2.fromDrawing((g) => { D.poly(g, [[-0.25, 0], [0.25, 0], [0.42, 4.6], [0.12, 4.6]]); for (const [a, l] of [[0.2, 1.9], [0.75, 2.0], [1.4, 1.7], [2.4, 1.9], [2.95, 2.0], [-0.35, 1.6]]) { g.save(); g.translate(0.27, 4.6); g.rotate(a); D.ell(g, l / 2, 0, l / 2, 0.32); g.restore(); } }, { w: 5.0, h: 6.4, name: 'palme' });
const palmPaint = (P) => { plain(C.trunk)(P);
  P.layer((g) => { for (let y = 0.3; y < 4.5; y += 0.4) D.poly(g, [[-0.25 + y * 0.03, y], [0.25 + y * 0.04, y], [0.2 + y * 0.04, y + 0.12], [-0.2 + y * 0.03, y + 0.12]]); }, '#6a4a2e', { lip: 0.3 });
  P.layer((g) => { for (const [a, l] of [[0.2, 1.9], [0.75, 2.0], [1.4, 1.7], [2.4, 1.9], [2.95, 2.0], [-0.35, 1.6]]) { g.save(); g.translate(0.27, 4.6); g.rotate(a); D.ell(g, l / 2, 0, l / 2, 0.32); g.restore(); } }, C.palm, { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.lineWidth = 0.06; g.strokeStyle = '#2e4a1e'; for (const [a, l] of [[0.2, 1.9], [0.75, 2.0], [1.4, 1.7], [2.4, 1.9], [2.95, 2.0], [-0.35, 1.6]]) { g.save(); g.translate(0.27, 4.6); g.rotate(a); g.beginPath(); g.moveTo(0, 0); g.lineTo(l, 0); g.stroke(); for (let t = 0.2; t < l; t += 0.22) { g.beginPath(); g.moveTo(t, 0); g.lineTo(t + 0.12, 0.25); g.moveTo(t, 0); g.lineTo(t + 0.12, -0.25); g.stroke(); } g.restore(); } }, C.palmD, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { for (const [x, y] of [[0.1, 4.4], [0.4, 4.35], [0.25, 4.25]]) { g.beginPath(); g.arc(x, y, 0.13, 0, 7); g.fill(); } }, '#b06a2a', { lip: 0.4 }); };
for (const [x, z, y] of [[B.x - 8.0, B.z - 1.8, 0.1], [B.x + 8.2, B.z - 1.6, -0.1], [B.x - 7.0, B.z + 4.8, 0], [N.x + 7.5, N.z - 3.5, 0.1], [N.x + 4.6, N.z - 6.5, -0.1], [N.x + 9.0, N.z + 2.5, 0]]) add(H.popup(palmPts, palmPaint, { x, z, yaw: y, res: 0.9 }));
const urnPts = P2.fromDrawing((g) => { D.ell(g, 0, 0.75, 0.6, 0.7); D.rect(g, -0.3, 0, 0.6, 0.3); D.rect(g, -0.28, 1.3, 0.56, 0.35, 0.05); }, { w: 1.4, h: 1.8, name: 'krug' });
for (const [x, z] of [[B.x - 4.6, B.z + 0.6], [B.x + 5.0, B.z + 0.8]]) add(H.popup(urnPts, (P) => { plain(C.terra)(P); P.layer((g) => { g.fillRect(-0.6, 0.7, 1.2, 0.14); }, C.dome, { lip: 0.4 }); }, { x, z, yaw: 0 }));
// North Africa: sand dunes behind the beach, the far coast across the sea, waves
const dunePts = (w, h, name) => P2.fromDrawing((g) => { g.beginPath(); g.moveTo(-w / 2, 0); g.bezierCurveTo(-w * 0.25, h * 0.9, w * 0.05, h * 1.05, w * 0.18, h); g.bezierCurveTo(w * 0.3, h * 0.9, w * 0.4, h * 0.3, w / 2, 0); g.closePath(); g.fill(); }, { w: w + 0.2, h: h + 0.3, name });
const dunePaint = (c) => (P) => { P.gradient(P2.shade(c, 0.1), P2.shade(c, -0.08), 0.5); P.felt(0.5);
  P.layer((g) => { g.lineWidth = 0.08; g.strokeStyle = P2.shade(c, -0.2); for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(-3 + k * 1.1, 0.4 + k * 0.25); g.quadraticCurveTo(-2.4 + k * 1.1, 0.75 + k * 0.25, -1.8 + k * 1.1, 0.45 + k * 0.25); g.stroke(); } }, P2.shade(c, -0.15), { lip: 0, shadow: 0, shade: 0 });
  P.innerShade(P2.shade(c, -0.5), { alpha: 0.25, blurPx: 10 }); };
flatCard(dunePts(16, 6.5, 'duene 1'), dunePaint('#d8b77a'), N.x + 5.5, N.z - 11.0, { res: 0.6 });
flatCard(dunePts(12, 4.6, 'duene 2'), dunePaint('#e2c58c'), N.x + 3.5, N.z - 8.5, { res: 0.6 });
flatCard(dunePts(10, 2.8, 'duene 3'), dunePaint('#ead2a0'), N.x + 8.0, N.z - 6.0, { res: 0.7 });
const coastPts = P2.fromDrawing((g) => { g.beginPath(); g.moveTo(-8, 0); g.bezierCurveTo(-6, 4.6, -3, 6.0, -1, 4.6); g.bezierCurveTo(1, 6.4, 3, 7.0, 5.5, 4.8); g.lineTo(8, 3.0); g.lineTo(8, 0); g.closePath(); g.fill(); }, { w: 16.2, h: 7.2, name: 'kueste' });
flatCard(coastPts, (P) => { P.gradient('#9fb08a', '#7e926e', 0.5); P.felt(0.5); P.layer((g) => { g.fillRect(-8, 0, 16, 0.5); }, '#d8c79a', { lip: 0.5 }); P.innerShade('#3a4a30', { alpha: 0.25, blurPx: 10 }); }, N.x - 6.5, N.z - 12.0, { res: 0.5 });
const wavePts = (w) => P2.fromDrawing((g) => { D.rect(g, -w / 2, 0, w, 0.45); for (let x = -w / 2; x < w / 2 - 0.1; x += 0.8) D.ell(g, x + 0.4, 0.45, 0.42, 0.3); }, { w: w + 1.2, h: 0.9, name: 'welle' });
const wavePaint = (P) => { P.gradient(C.seaL, C.seaD, 0.5); P.felt(0.4); P.layer((g) => { for (let x = -6; x < 6; x += 0.8) { g.beginPath(); g.ellipse(x + 0.45, 0.62, 0.22, 0.09, 0, 0, 7); g.fill(); } }, '#f2f4ee', { lip: 0.3 }); };
for (const [x, z, w] of [[N.x - 5.0, N.z - 1.8, 8], [N.x - 6.0, N.z + 1.6, 10], [N.x - 3.6, N.z - 6.0, 7]]) add(H.popup(wavePts(w), wavePaint, { x, z, yaw: 0, res: 0.9 }));
// Italy in winter: a row of houses with snowy roofs, a stable
const HOUSES = [[-8.5, 2.6, 3.6, C.ochre], [-5.6, 3.0, 4.4, C.rose], [-2.4, 2.8, 3.8, '#e6cfa0'], [3.8, 3.0, 4.6, C.ochre], [6.9, 2.8, 3.6, C.rose]];
const housesPts = P2.fromDrawing((g) => { for (const [x, w, h] of HOUSES) { D.rect(g, x - w / 2, 0, w, h); D.poly(g, [[x - w / 2 - 0.25, h - 0.05], [x + w / 2 + 0.25, h - 0.05], [x, h + 1.2]]); } D.rect(g, -10, 0, 20, 1.2); }, { w: 20.4, h: 6.2, name: 'haeuser' });
flatCard(housesPts, (P) => { plain('#ddd2bc')(P);
  for (const [x, w, h, c] of HOUSES) { P.layer((g) => { g.fillRect(x - w / 2, 0, w, h); }, c, { lip: 0.6, shadow: 0.8 });
    P.layer((g) => { D.poly(g, [[x - w / 2 - 0.25, h - 0.05], [x + w / 2 + 0.25, h - 0.05], [x, h + 1.2]]); }, C.terra, { lip: 0.6, shadow: 1 });
    P.layer((g) => { D.poly(g, [[x - w / 2 - 0.25, h - 0.05 + 0.25], [x, h + 1.2], [x + w / 2 + 0.25, h - 0.05 + 0.25], [x + w / 2, h + 0.45], [x, h + 1.0], [x - w / 2, h + 0.45]]); }, C.snow, { lip: 0.8, shadow: 0.6 });
    P.layer((g) => { for (const dx of [-0.7, 0.7]) g.fillRect(x + dx - 0.3, h - 1.4, 0.6, 0.75); archPath(g, x, 0, 0.8, 1.5); }, '#3a4a3c', { lip: 0.5, shadow: 0.8 }); }
  P.layer((g) => { g.fillRect(-10, 0, 20, 0.5); }, C.snow, { lip: 0.6 }); }, I.x, I.z - 6.0, { res: 0.7 });
const stablePts = P2.fromDrawing((g) => { D.rect(g, -4, 0, 8, 4.4); D.poly(g, [[-4.6, 4.3], [4.6, 4.3], [0, 6.2]]); }, { w: 9.4, h: 6.4, name: 'stall' });
flatCard(stablePts, (P) => { P.gradient(C.woodL, C.wood, 0.5); P.felt(0.5);
  P.layer((g) => { for (let x = -3.8; x < 4; x += 0.55) g.fillRect(x, 0, 0.05, 4.4); }, C.woodD, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.fillRect(-2.9, 0, 5.8, 3.7); }, '#3a2a1e', { lip: 0.6, shadow: 1 });
  P.layer((g) => { for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(-2.4 + k * 0.95, 0.35, 0.6, 0.35, 0, 0, 7); g.fill(); } }, '#d8b860', { lip: 0.4 });
  P.layer((g) => { D.poly(g, [[-4.6, 4.3], [4.6, 4.3], [0, 6.2]]); }, '#6a4a30', { lip: 0.6, shadow: 1 });
  P.layer((g) => { D.poly(g, [[-4.6, 4.55], [0, 6.2], [4.6, 4.55], [4.3, 4.85], [0, 5.95], [-4.3, 4.85]]); }, C.snow, { lip: 0.8, shadow: 0.6 }); }, I.x + 1.4, I.z - 2.6, { res: 0.9 });
// the Alps: three rows of peaks stepped in value, snow caps
const peakPts = (pk, w, name) => P2.fromDrawing((g) => { D.poly(g, [[-w / 2, 0], ...pk, [w / 2, 0]]); }, { w: w + 0.2, h: Math.max(...pk.map((p) => p[1])) + 0.3, name });
const peakPaint = (pk, w, rock, capH) => (P) => { P.gradient(P2.shade(rock, 0.1), P2.shade(rock, -0.1), 0.5); P.felt(0.5);
  P.layer((g) => { g.save(); g.beginPath(); g.moveTo(-w / 2, 0); pk.forEach(([x, y]) => g.lineTo(x, y)); g.lineTo(w / 2, 0); g.closePath(); g.clip();
    const top = Math.max(...pk.map((p) => p[1])); g.beginPath(); g.moveTo(-w / 2, top - capH); for (let x = -w / 2; x <= w / 2; x += 0.5) g.lineTo(x, top - capH + (Math.sin(x * 2.3) * 0.35 + Math.cos(x * 1.1) * 0.3) - 0.0); g.lineTo(w / 2, top + 1); g.lineTo(-w / 2, top + 1); g.closePath(); g.fill(); g.restore(); }, C.snow, { lip: 0.9, shadow: 0.8 });
  P.layer((g) => { g.lineWidth = 0.12; g.strokeStyle = P2.shade(rock, -0.25); for (const [x, y] of pk) { if (y < 3) continue; g.beginPath(); g.moveTo(x, y - 0.4); g.lineTo(x - 0.8, y - 2.2); g.moveTo(x + 0.2, y - 0.8); g.lineTo(x + 0.9, y - 2.6); g.stroke(); } }, P2.shade(rock, -0.2), { lip: 0, shadow: 0, shade: 0 });
  P.innerShade(P2.shade(rock, -0.5), { alpha: 0.25, blurPx: 10 }); };
const PK1 = [[-9, 7], [-6.5, 11.5], [-4, 8.5], [-1, 13], [2, 9], [5, 12], [8, 8], [9.5, 6]], PK2 = [[-8.5, 5], [-5, 8.5], [-2.5, 6], [0.5, 9.2], [3.5, 6.5], [6.5, 8.8], [8.5, 5]], PK3 = [[-8, 3], [-5.5, 5.4], [-3, 3.6], [1.5, 5.8], [4.5, 3.4], [7, 4.8], [8, 3]];
flatCard(peakPts(PK1, 20, 'gipfel 1'), peakPaint(PK1, 20, '#9aa6b0', 3.2), P.x, P.z - 13, { res: 0.5 });
flatCard(peakPts(PK2, 19, 'gipfel 2'), peakPaint(PK2, 19, '#87939a', 2.6), P.x + 0.5, P.z - 9.5, { res: 0.55 });
flatCard(peakPts(PK3, 18, 'gipfel 3'), peakPaint(PK3, 18, '#768279', 1.9), P.x - 0.5, P.z - 6.2, { res: 0.6 });
// snowy firs (Italy and the Alps), rocks
const firPts = P2.fromDrawing((g) => { D.rect(g, -0.18, 0, 0.36, 0.8); for (let k = 0; k < 4; k++) { const y = 0.6 + k * 0.85, w = 1.5 - k * 0.3; D.poly(g, [[-w, y], [w, y], [0, y + 1.4]]); } }, { w: 3.2, h: 4.6, name: 'tanne' });
const firPaint = (P) => { plain(C.trunk)(P);
  P.layer((g) => { for (let k = 0; k < 4; k++) { const y = 0.6 + k * 0.85, w = 1.5 - k * 0.3; D.poly(g, [[-w, y], [w, y], [0, y + 1.4]]); } }, C.fir, { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let k = 0; k < 4; k++) { const y = 0.6 + k * 0.85, w = 1.5 - k * 0.3; D.poly(g, [[-w * 0.55, y + 0.55], [0, y + 1.4], [w * 0.55, y + 0.55], [w * 0.3, y + 0.65], [0, y + 1.0], [-w * 0.3, y + 0.65]]); } }, C.snow, { lip: 0.6, shadow: 0.6 }); };
for (const [x, z, s] of [[P.x - 8, P.z - 3.5, 1.1], [P.x + 7.5, P.z - 2.5, 1.2], [P.x + 9.5, P.z + 3.0, 1.0], [P.x - 9.5, P.z + 2.5, 1.0], [P.x + 4.5, P.z - 4.5, 0.9], [I.x - 8.5, I.z - 2.5, 1.0], [I.x + 8.0, I.z - 1.5, 1.1], [I.x - 9.0, I.z + 3.5, 0.9]]) add(H.popup(firPts, firPaint, { x, z, yaw: 0.05, scale: s, res: 0.9 }));
const rockPts = P2.fromDrawing((g) => { D.poly(g, [[-1.3, 0], [-1.1, 0.8], [-0.4, 1.4], [0.5, 1.2], [1.2, 0.6], [1.3, 0]]); }, { w: 2.8, h: 1.6, name: 'fels' });
for (const [x, z] of [[P.x + 3.5, P.z + 4.5], [P.x - 5.5, P.z + 4.0], [N.x + 2.5, N.z + 6.0]]) add(H.popup(rockPts, (P) => { plain(C.rock)(P); P.layer((g) => { D.poly(g, [[-1.1, 0.8], [-0.4, 1.4], [0.5, 1.2], [0.2, 0.9], [-0.5, 1.0]]); }, C.snow, { lip: 0.5 }); }, { x, z, yaw: 0 }));
// the map's room: a plaster wall with windows and a shelf of scrolls
const roomPts = P2.fromDrawing((g) => { D.rect(g, -7, 0, 14, 8.4); }, { w: 14.2, h: 8.5, name: 'zimmer' });
flatCard(roomPts, (P) => { plain(C.plaster)(P); P.felt(0.5);
  P.layer((g) => { g.fillRect(-7, 0, 14, 1.0); }, '#b89a74', { lip: 0.6 });
  P.layer((g) => { for (const x of [-5.2, 5.2]) archPath(g, x, 3.0, 1.8, 3.4); }, '#9a7a54', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (const x of [-5.2, 5.2]) archPath(g, x, 3.15, 1.5, 3.1); }, '#cfe0e8', { lip: 0.6 });
  P.layer((g) => { g.fillRect(-2.2, 6.8, 4.4, 0.14); }, C.woodD, { lip: 0.6, shadow: 1 });
  P.layer((g) => { for (let k = 0; k < 7; k++) { g.beginPath(); g.ellipse(-1.8 + k * 0.6, 7.15, 0.18, 0.22, 0, 0, 7); g.fill(); } }, C.parch, { lip: 0.6, shadow: 0.8 }); }, M.x, M.z - 4.6, { res: 0.9 });
for (const [x, z] of [[M.x - 7.5, M.z - 2.6], [M.x + 7.5, M.z - 2.6]]) add(H.popup(bushPts, bushPrint('#4f6a3a'), { x, z, yaw: 0.1 }));

// the big map (parchment on a stick): land, the Mediterranean, Italy, the Alps, Bagdad and Aachen
const MAP_W = 6.2, MAP_H = 7.4, MAP_POST = 0.4;
const SEA = [[-2.95, 2.9], [-1.6, 2.6], [0.2, 2.4], [1.4, 2.55], [1.95, 3.0], [1.9, 3.6], [1.2, 3.9], [0.4, 4.2], [-0.6, 4.55], [-1.5, 4.4], [-2.2, 4.1], [-2.95, 4.25]];
const ITALY = [[-0.75, 4.62], [-0.3, 4.48], [0.25, 3.85], [0.72, 3.28], [0.88, 2.96], [0.62, 2.9], [0.44, 3.16], [0.18, 3.28], [-0.12, 3.72], [-0.58, 4.18], [-0.9, 4.5]];
const BAGDAD = [2.3, 4.15], AACHEN = [-1.05, 6.45];
const mapPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, MAP_POST + 0.2); D.rect(g, -MAP_W / 2, MAP_POST, MAP_W, MAP_H, 0.04); }, { w: MAP_W + 0.2, h: MAP_POST + MAP_H + 0.1, name: 'karte' });
const mapPaint = (P) => { plain('#8a6440')(P); const x0 = -MAP_W / 2 + 0.18, y0 = MAP_POST + 0.18, w = MAP_W - 0.36, h = MAP_H - 0.36;
  P.layer((g) => { g.fillRect(-MAP_W / 2, MAP_POST, MAP_W, MAP_H); }, C.parch, { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(x0, y0, w, h); }, '#dccb94', { lip: 0.4, shadow: 0.4 });
  P.layer((g) => { g.fillRect(x0, 4.3, w, y0 + h - 4.3); }, '#c4c890', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.fillRect(x0, y0, w, 1.7); }, '#e6c98a', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { D.poly(g, SEA); }, '#8db4c4', { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { D.poly(g, ITALY); }, '#c4c890', { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { g.strokeStyle = '#6a98aa'; g.lineWidth = 0.05; for (const [x, y] of [[-2.2, 3.4], [-1.2, 3.1], [0.2, 2.9], [1.2, 3.2], [-2.4, 3.8]]) { g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 0.15, y + 0.1, x + 0.3, y); g.quadraticCurveTo(x + 0.45, y - 0.1, x + 0.6, y); g.stroke(); } }, '#6a98aa', { lip: 0, shadow: 0, shade: 0 });
  // the Alps: small peaks with snow
  P.layer((g) => { for (const [x, y, s] of [[-1.7, 5.0, 0.42], [-1.25, 5.05, 0.52], [-0.75, 5.0, 0.46], [-0.3, 5.05, 0.4], [-1.0, 4.85, 0.34]]) D.poly(g, [[x - s * 0.7, y], [x, y + s], [x + s * 0.7, y]]); }, '#8a8e86', { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { for (const [x, y, s] of [[-1.7, 5.0, 0.42], [-1.25, 5.05, 0.52], [-0.75, 5.0, 0.46], [-0.3, 5.05, 0.4], [-1.0, 4.85, 0.34]]) D.poly(g, [[x - s * 0.28, y + s * 0.6], [x, y + s], [x + s * 0.28, y + s * 0.6]]); }, '#f6f4ee', { lip: 0.3 });
  // the two cities: Aachen (a small palace) and Bagdad (a dome)
  P.layer((g) => { const [ax, ay] = AACHEN; g.fillRect(ax - 0.35, ay - 0.05, 0.4, 0.3); g.beginPath(); g.ellipse(ax + 0.2, ay + 0.3, 0.2, 0.18, 0, 0, Math.PI); g.fill(); g.fillRect(ax + 0.02, ay - 0.05, 0.36, 0.36);
    const [bx, by] = BAGDAD; g.fillRect(bx - 0.3, by - 0.05, 0.6, 0.3); g.beginPath(); g.ellipse(bx, by + 0.25, 0.24, 0.3, 0, 0, Math.PI); g.fill(); }, '#a86a3a', { lip: 0.4, shadow: 0.5 });
  P.layer((g) => { const [bx, by] = BAGDAD; g.beginPath(); g.ellipse(bx, by + 0.25, 0.2, 0.26, 0, 0, Math.PI); g.fill(); }, C.dome, { lip: 0.3 });
  P.layer((g) => { for (const [x, y] of [AACHEN, BAGDAD]) { g.beginPath(); g.arc(x, y - 0.2, 0.12, 0, 7); g.fill(); } }, C.red, { lip: 0.4, shadow: 0.5 });
  textAt(P, 'Aachen', -0.35, 7.05, { size: 0.46, col: C.sepia, maxW: 2.4 });
  textAt(P, 'Bagdad', 2.05, 4.85, { size: 0.42, col: C.sepia, maxW: 1.55 });
  P.layer((g) => { g.lineWidth = 0.05; g.strokeRect(-MAP_W / 2 + 0.1, MAP_POST + 0.1, MAP_W - 0.2, MAP_H - 0.2); }, C.sepia, { lip: 0, shadow: 0, shade: 0 });
  // a compass rose, small, bottom left
  P.layer((g) => { const cx = -2.35, cy = 1.25; D.poly(g, [[cx, cy + 0.42], [cx + 0.1, cy], [cx, cy - 0.42], [cx - 0.1, cy]]); D.poly(g, [[cx + 0.42, cy], [cx, cy + 0.1], [cx - 0.42, cy], [cx, cy - 0.1]]); }, C.sepia, { lip: 0.2 }); };
// the route (its own card in front of the map, pops on "Weg"): Bagdad -> North Africa -> by ship -> Italy -> over the Alps -> Aachen
const ROUTE = [[2.3, 3.95], [2.2, 3.0], [1.7, 2.22], [0.6, 2.05], [-0.6, 2.12], [-1.15, 2.3], [-1.2, 3.0], [-1.05, 3.75], [-0.75, 4.45], [-0.85, 5.0], [-1.0, 5.7], [-1.05, 6.25]];
const SHIP_AT = [-1.45, 3.25];
const routePts = P2.fromDrawing((g) => { g.lineWidth = 0.2; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); ROUTE.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
  D.rect(g, 0.55, 0, 0.12, 2.1); const [sx, sy] = SHIP_AT; D.poly(g, [[sx - 0.42, sy], [sx + 0.42, sy], [sx + 0.3, sy - 0.2], [sx - 0.3, sy - 0.2]]); D.rect(g, sx - 0.03, sy, 0.06, 0.6); D.poly(g, [[sx - 0.3, sy + 0.12], [sx + 0.3, sy + 0.12], [sx + 0.26, sy + 0.55], [sx - 0.26, sy + 0.55]]); },
  { w: MAP_W, h: 7.0, name: 'route' });
const routePaint = (P) => { plain('#8a6440')(P);
  P.layer((g) => { g.lineWidth = 0.2; g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = '#b8392c'; g.beginPath(); ROUTE.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); }, '#b8392c', { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { g.lineWidth = 0.07; g.setLineDash([0.12, 0.14]); g.strokeStyle = '#f6efe0'; g.beginPath(); ROUTE.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); }, '#f6efe0', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { const [sx, sy] = SHIP_AT; D.poly(g, [[sx - 0.42, sy], [sx + 0.42, sy], [sx + 0.3, sy - 0.2], [sx - 0.3, sy - 0.2]]); g.fillRect(sx - 0.03, sy, 0.06, 0.6); }, C.woodD, { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { const [sx, sy] = SHIP_AT; D.poly(g, [[sx - 0.3, sy + 0.12], [sx + 0.3, sy + 0.12], [sx + 0.26, sy + 0.55], [sx - 0.26, sy + 0.55]]); }, '#f6efe0', { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { const [sx, sy] = SHIP_AT; g.fillRect(sx - 0.12, sy + 0.14, 0.08, 0.38); g.fillRect(sx + 0.06, sy + 0.14, 0.08, 0.38); }, '#b8392c', { lip: 0.2 }); };
// the ship (square sail with red stripes, a wooden hull)
const shipPiece = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.woodD); D.rect(gg, -0.09, 1.2, 0.18, 4.2);
  gg.fillStyle = ink('#f2e8d0'); D.poly(gg, [[-1.4, 4.95], [1.4, 4.95], [1.6, 2.15], [-1.6, 2.15]]);
  gg.fillStyle = ink('#b8392c', 'print'); for (const x of [-1.05, -0.2, 0.65]) D.poly(gg, [[x, 4.95], [x + 0.42, 4.95], [x + 0.47, 2.15], [x + 0.05, 2.15]].map(([px, py]) => [px * (1 + (4.95 - py) * 0.035), py]));
  gg.fillStyle = ink(C.woodD); D.rect(gg, -1.6, 4.9, 3.2, 0.14, 0.04);
  gg.fillStyle = ink(C.wood); D.poly(gg, [[-3.0, 2.3], [-2.55, 1.75], [2.55, 1.75], [3.0, 2.3], [2.7, 1.0], [1.8, 0.0], [-1.8, 0.0], [-2.7, 1.0]]);
  gg.fillStyle = ink(C.woodD, 'print'); for (const y of [0.55, 0.95, 1.35]) D.rect(gg, -2.4 + (1.4 - y) * 0.3, y, 4.8 - (1.4 - y) * 0.6, 0.06);
  gg.fillStyle = ink(C.woodL); D.rect(gg, -2.75, 1.68, 5.5, 0.16, 0.05);
  gg.fillStyle = ink('#3a2a1e', 'print'); for (const x of [-1.5, -0.5, 0.5, 1.5]) D.ell(gg, x, 1.12, 0.12, 0.12);
}, { w: 6.4, h: 5.4, name: 'schiff' });
// the podcast logo on a stick
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const logoPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); };

// ---------------------------------------------------------------- the staged cast, scene by scene
const ELE = { h: 5.3, scale: 0.85 };
// hook (Alps): the elephant with Isaak in the snow; "Aachen" -> a signpost pointing left
const H_eleHook = stand(elephant(), P.x + 1.5, P.z + 0.6, 0.0, ELE);
const H_isaHook = stand(isaak(), P.x - 1.9, P.z + 2.0, 0.04);
const H_aachenHook = arrow('Aachen', -1, { w: 2.6, h: 1.0, post: 4.6, accent: C.roof }, P.x - 2.4, P.z + 1.2, 0.04);
// karl (Aachen): Karl before his palace; his name; "Bagdad" -> a signpost pointing right
const H_karl1 = stand(karl(), A.x - 0.9, A.z + 2.2, 0.03);
const H_nameK = sign(['Karl der Große'], { w: 3.6, h: 1.05, post: 4.7, size: 0.56, accent: C.karl }, A.x - 0.8, A.z + 1.6, 0.0);
const H_toBagdad = arrow('Bagdad', 1, { w: 2.6, h: 0.95, post: 3.0, accent: C.dome }, A.x + 1.9, A.z + 1.4, -0.04);
// kalif (Bagdad): the caliph before his palace, "Bagdad" over the arch; "Kalif" -> his sign
const H_kalif1 = stand(kalif('open'), B.x - 0.6, B.z + 2.2, 0.03);
const H_bagdad = sign(['Bagdad'], { w: 3.0, h: 1.05, post: 6.6, size: 0.6, accent: C.dome }, B.x + 0.1, B.z - 1.6, 0.0);
const H_nameKa = sign(['Kalif'], { w: 2.2, h: 0.95, post: 3.6, size: 0.6, accent: C.kalif }, B.x + 1.4, B.z + 1.8, -0.04);
// geschenk (Bagdad): the caliph and Karl's two messengers; the elephant with a bow pops on "Elefanten"; "Abul Abbas"
const H_kalif2 = stand(kalif('open'), B.x - 2.6, B.z + 2.6, 0.05);
const H_bote1 = stand(person('Bote 1', { robe: '#4a6a8a', cloak: '#8a5a3a', hat: 'cap', capCol: '#3a4a5a', arms: 'scroll', beard: '#6a4a2a' }), B.x + 1.6, B.z + 3.1, -0.04);
const H_bote2 = stand(person('Bote 2', { robe: '#8a5a3a', cloak: '#4a5a4a', hat: 'hat', capCol: '#4a3a2a', bag: '#6a4a2e' }), B.x + 2.9, B.z + 2.5, -0.06);
const H_eleGift = stand(elephant({ bow: true }), B.x + 0.9, B.z - 0.2, 0.0, ELE);
const H_nameA = sign(['Abul Abbas'], { w: 3.4, h: 1.05, post: 5.3, size: 0.6, accent: C.blanket }, B.x + 0.6, B.z - 0.8, 0.0);
// weg (map): the map stands; "Weg" -> the route; "Kilometer" -> "Tausende Kilometer"
const H_map = piece(mapPts, mapPaint, M.x, M.z - 1.0, 0.0, { res: 1.3 });
const H_route = piece(routePts, routePaint, M.x, M.z - 0.82, 0.0, { res: 1.5 });
const H_km = sign(['Tausende Kilometer'], { w: 4.4, h: 1.0, post: 0.35, size: 0.54, col: '#f6efe0', accent: C.red }, M.x + 0.2, M.z + 1.4, 0.0);
// isaak (North Africa): Isaak leads the elephant along the beach; "Isaak" -> his sign; "Schiff" -> the ship on the sea
const H_eleN = stand(elephant(), N.x + 1.4, N.z - 0.8, 0.0, ELE);
const H_isaN = stand(isaak(), N.x - 1.0, N.z + 0.4, 0.04);
const H_nameI = sign(['Isaak'], { w: 2.2, h: 0.95, post: 4.6, size: 0.6, accent: C.isaak }, N.x - 1.1, N.z - 0.2, 0.03);
const H_afrika = sign(['Nordafrika'], { w: 3.0, h: 0.95, post: 5.0, size: 0.54, accent: C.sandD }, N.x + 1.9, N.z - 2.2, -0.03);
const H_ship = piece(shipPiece[0], shipPiece[1], N.x - 3.5, N.z - 3.0, 0.04, { res: 1.2, scale: 0.7 });
// winter (Italy): elephant before the stable, Isaak, "Italien"; "Winter" -> a snowflake
const H_eleW = stand(elephant(), I.x + 1.2, I.z - 0.4, 0.0, ELE);
const H_isaW = stand(isaak('down'), I.x - 2.4, I.z + 1.2, 0.04);
const H_italien = sign(['Italien'], { w: 2.6, h: 0.95, post: 5.0, size: 0.6, accent: C.green }, I.x - 2.4, I.z - 0.8, 0.03);
const H_flake = piece(discPts(FR, FL, 'schneeflocke'), flakePaint, I.x + 1.9, I.z - 1.0, -0.04, { res: 1.4 });
// alpen: higher up the path, between the peaks; "Alpen" -> its sign
const H_eleP = stand(elephant(), P.x - 0.2, P.z - 0.9, 0.0, ELE);
const H_isaP = stand(isaak(), P.x - 2.9, P.z + 0.6, 0.04);
const H_alpen = sign(['Alpen'], { w: 2.4, h: 0.95, post: 3.4, size: 0.62, accent: C.slate }, P.x + 2.0, P.z + 2.2, -0.04);
// aachen: Karl welcomes the elephant; "802" -> the year; "Aachen" -> over the palace
const H_karl3 = stand(karl('open'), A.x - 2.6, A.z + 2.4, 0.05);
const H_eleA = stand(elephant(), A.x + 1.9, A.z + 0.4, 0.0, ELE);
const H_isaA = stand(isaak(), A.x - 0.5, A.z + 1.8, 0.03);
const H_802 = sign(['802'], { w: 2.0, h: 1.0, post: 0.35, size: 0.68, col: '#f6efe0', accent: C.gold }, A.x + 2.6, A.z + 3.6, -0.04);
const H_aachen = sign(['Aachen'], { w: 3.0, h: 1.05, post: 6.8, size: 0.62, accent: C.roof }, A.x - 1.2, A.z - 2.6, 0.0);
// staunen: the elephant in the courtyard; "Menschen" -> townspeople, arms up; "Elefanten" -> "!"
const H_eleS = stand(elephant(), A.x + 0.7, A.z + 0.0, 0.0, ELE);
const FOLK = [
  [{ robe: '#b5566a', long: true, hat: 'scarf', capCol: '#f0e8d6', arms: 'up', mouth: 'o' }, A.x - 3.0, A.z + 2.2, 0.9],
  [{ robe: '#d8a640', hat: null, hair: '#8a5a2a', arms: 'up', mouth: 'o' }, A.x - 1.6, A.z + 3.4, 0.68],
  [{ robe: '#4f7a3a', hat: 'hat', capCol: '#6a4a2e', beard: '#7a5a3a', arms: 'up', mouth: 'o' }, A.x + 2.1, A.z + 3.4, 0.9],
  [{ robe: '#6a5a8a', long: true, hat: 'scarf', capCol: '#d8c8a0', arms: 'up', mouth: 'o' }, A.x + 3.2, A.z + 2.0, 0.86],
].map(([o, x, z, s], i) => stand(person('Mensch ' + i, o), x, z, 0.03 * (i % 2 ? -1 : 1), { scale: s }));
const H_oh = disc('!', 0.7, 4.0, '#b8392c', A.x - 2.5, A.z + 1.0, 0.04);
// jahre: Karl strokes the trunk; "acht" -> "8 Jahre"
const H_karl4 = stand(karl('pet'), A.x - 2.4, A.z + 2.0, 0.04);
const H_eleJ = stand(elephant(), A.x + 1.1, A.z + 0.8, 0.0, ELE);
const H_8 = sign(['8 Jahre'], { w: 2.6, h: 1.05, post: 5.0, size: 0.64, accent: C.gold }, A.x + 1.5, A.z + 0.1, 0.0);
// frage: the elephant close, a child reaching out; "?"
const H_eleF = stand(elephant(), A.x + 1.1, A.z + 1.2, 0.0, ELE);
const H_kind = stand(person('Kind', { robe: '#d8a640', hair: '#8a5a2a', arms: 'pet' }), A.x - 2.3, A.z + 2.6, 0.04, { scale: 0.75 });
const H_frage = disc('?', 0.85, 3.7, '#1f4f7a', A.x - 2.5, A.z + 1.9, 0.04, { res: 1.4 });
// cta: Karl with his name, the elephant, the podcast logo, "Link in der Bio"
const H_karlZ = stand(karl(), E.x - 1.9, E.z + 1.8, 0.03);
const H_nameZ = sign(['Karl der Große'], { w: 3.6, h: 1.05, post: 4.7, size: 0.56, accent: C.karl }, E.x - 1.8, E.z + 1.2, 0.0);
const H_eleZ = stand(elephant(), E.x + 2.0, E.z + 0.8, 0.0, { h: 5.3, scale: 0.7 });
const H_logo = piece(logoPts, logoPaint, E.x + 0.4, E.z - 1.8, 0.0, { res: 2.2 });
const H_bio = sign(['Link in der Bio'], { w: 5.0, h: 1.25, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.blue }, E.x - 0.3, E.z + 4.4, 0.0);

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 34, wind: [0.4, 0.2] });
life.motes({ count: 50, colors: ['#f6eedc', '#e2d6bc'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(P.x, 0, P.z + 1);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));
// snow: only in Italy and the Alps (its box follows the camera there, elsewhere it waits far off the page)
const snow = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 12, wind: [0.3, 0.1] });
snow.motes({ count: 70, colors: ['#ffffff', '#eef2f6'], size: [0.04, 0.07], speed: [0.2, 0.5], height: [0.4, 5.0], rise: -0.25 });
const FAR = new THREE.Vector3(0, -200, -400);
snow.reset(LIFE0); H.onRestart(() => snow.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_eleHook, H_isaHook];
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
  [H_eleHook, null, 0, S1('hook')], [H_isaHook, null, 0, S1('hook')], pop(H_aachenHook, 'hook', 'aachen'),
  pre(H_karl1, 'karl'), pop(H_nameK, 'karl', 'karl'), pop(H_toBagdad, 'karl', 'bagdad'),
  pre(H_kalif1, 'kalif'), pre(H_bagdad, 'kalif'), pop(H_nameKa, 'kalif', 'kalif'),
  pre(H_kalif2, 'geschenk'), pre(H_bote1, 'geschenk'), pre(H_bote2, 'geschenk'), pop(H_eleGift, 'geschenk', 'elefant'), pop(H_nameA, 'geschenk', 'abbas'),
  pre(H_map, 'weg'), pop(H_route, 'weg', 'weg'), pop(H_km, 'weg', 'kilometer'),
  pre(H_eleN, 'isaak'), pre(H_isaN, 'isaak'), pre(H_afrika, 'isaak'), pop(H_nameI, 'isaak', 'isaak'), pop(H_ship, 'isaak', 'schiff'),
  pre(H_eleW, 'winter'), pre(H_isaW, 'winter'), pre(H_italien, 'winter'), pop(H_flake, 'winter', 'winter'),
  pre(H_eleP, 'alpen'), pre(H_isaP, 'alpen'), pop(H_alpen, 'alpen', 'alpen'),
  pre(H_karl3, 'aachen'), pre(H_eleA, 'aachen'), pre(H_isaA, 'aachen'), pop(H_802, 'aachen', 'jahr'), pop(H_aachen, 'aachen', 'aachen'),
  pre(H_eleS, 'staunen'), pop(FOLK[0], 'staunen', 'menschen'), quiet(pop(FOLK[1], 'staunen', 'menschen', 0.0)), quiet(pop(FOLK[2], 'staunen', 'menschen', -0.1)), quiet(pop(FOLK[3], 'staunen', 'menschen', -0.18)),
  pop(H_oh, 'staunen', 'elefant'),
  pre(H_karl4, 'jahre'), pre(H_eleJ, 'jahre'), pop(H_8, 'jahre', 'acht'),
  ...(SC.frage ? [pre(H_eleF, 'frage'), pre(H_kind, 'frage'), pop(H_frage, 'frage', 'dich')] : []),   // the question is optional
  [H_karlZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_nameZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_eleZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1],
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
const bob = (t, f = 3.2, a = 0.05) => a * Math.abs(Math.sin(t * f));
// walking pairs: the elephant and Isaak move left together through their shot
const WALK = [[H_eleHook, H_isaHook, 'hook', 0.9], [H_eleN, H_isaN, 'isaak', 1.0], [H_eleP, H_isaP, 'alpen', 0.6], [H_eleA, H_isaA, 'aachen', 0.6]];
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  for (const [e, m, id, d] of WALK) { const k = (id === 'hook' ? lin(PRE, S1(id), t) : lin(S0(id), S1(id), t)) * d;
    place(e, -k, 0, bob(t, 2.6, 0.06)); place(m, -k, 0, bob(t + 0.3, 3.6, 0.07)); }
  // the elephants that stand: a slow breath
  for (const h of [H_eleGift, H_eleW, H_eleS, H_eleJ, H_eleF, H_eleZ]) place(h, 0, 0, 0.03 * Math.sin(t * 1.6));
  // geschenk: the elephant gives a small happy bounce after it is up
  // staunen: the people bob in surprise
  FOLK.forEach((h, i) => place(h, 0, 0, hop(t, V('staunen', 'menschen', 0.0) + 0.5 + i * 0.12, 0.4, 0.28)));
  // jahre: Karl's hand on the trunk (small bob); frage: the child steps a little closer, then back
  place(H_karl4, 0, 0, bob(t, 2.0, 0.03));
  if (SC.frage) place(H_kind, 0.25 * Math.sin(lin(S0('frage'), S1('frage'), t) * Math.PI), 0, 0);
  place(H_frage, 0, 0, 0.1 * Math.sin(t * 2.4));
  place(H_flake, 0, 0, 0.08 * Math.sin(t * 2.0));
  // aachen: Karl welcomes them with a hop on "Aachen"; cta: Karl hops on "Podcast"
  place(H_karl3, 0, 0, hop(t, V('aachen', 'aachen', 0.0), 0.45, 0.3));
  place(H_karlZ, 0, 0, hop(t, V('cta', 'maechtig', 0.0), 0.45, 0.3));
  life.update(dt, LIFE_AT.current);
  snow.update(dt, SNOWY.has(LIFE_AT.id) ? LIFE_AT.current : FAR);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',     [P.x + 0.1, 3.0, P.z + 1.6], 0.0, 22, 25.5, 24.5, 'frost'],
  ['karl',     [A.x + 0.3, 3.2, A.z + 1.8], 0.02, 22, 20.0, 19.0, 'day'],
  ['kalif',    [B.x + 0.3, 3.4, B.z + 1.4], -0.02, 22, 21.0, 20.0, 'day'],
  ['geschenk', [B.x + 0.1, 3.4, B.z + 1.4], 0.0, 22, 25.0, 24.0, 'day'],
  ['weg',      [M.x + 0.0, 3.6, M.z + 0.2], 0.0, 20, 20.5, 19.5, 'day'],
  ['isaak',    [N.x - 0.6, 1.4, N.z + 3.6], 0.02, 30, 25.0, 24.0, 'day'],
  ['winter',   [I.x + 0.0, 3.2, I.z + 1.4], -0.02, 22, 24.0, 23.0, 'frost'],
  ['alpen',    [P.x - 0.5, 3.2, P.z + 0.8], 0.04, 22, 25.0, 24.5, 'frost'],
  ['aachen',   [A.x + 0.4, 3.4, A.z + 1.6], 0.0, 22, 26.0, 25.0, 'day'],
  ['staunen',  [A.x + 0.1, 3.2, A.z + 2.0], 0.02, 22, 26.5, 25.5, 'day'],
  ['jahre',    [A.x + 0.0, 3.2, A.z + 1.8], -0.02, 22, 23.0, 22.0, 'day'],
  ['frage',    [A.x + 0.1, 3.0, A.z + 2.2], 0.03, 22, 22.0, 21.0, 'day'],
  ['cta',      [E.x + 0.2, 3.6, E.z + 1.0], 0.0, 24, 25.0, 24.0, 'day'],
];
const SNOWY = new Set(['hook', 'winter', 'alpen']);
const SHOT = SHOTS.filter((r) => SC[r[0]]).map(([id, tgt, az, pitch, d0, d1, mood]) => ({ id, tgt, az, pitch, d0, d1, mood, a: S0(id), b: S1(id) }));
const LIFE_AT = { current: LIFE0.clone(), id: 'hook' };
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
  LIFE_AT.current.set(c.tgt[0], 0, c.tgt[2]); LIFE_AT.id = c.s.id;
  if (c.s.mood !== moodNow) { moodNow = c.s.mood; H.mixMood(moodNow); }
  ctx.post.o.focusBand = 0.42; ctx.post.o.maxBlur = 12; ctx.post.apply?.();
});
H.onRestart(() => { moodNow = null; });
H.start();
window.__NAMED = { H_eleHook, H_isaHook, H_aachenHook, H_karl1, H_nameK, H_toBagdad, H_kalif1, H_bagdad, H_nameKa, H_kalif2, H_bote1, H_bote2, H_eleGift, H_nameA,
  H_map, H_route, H_km, H_eleN, H_isaN, H_nameI, H_afrika, H_ship, H_eleW, H_isaW, H_italien, H_flake, H_eleP, H_isaP, H_alpen,
  H_karl3, H_eleA, H_isaA, H_802, H_aachen, H_eleS, FOLK, H_oh, H_karl4, H_eleJ, H_8, H_eleF, H_kind, H_frage, H_karlZ, H_nameZ, H_eleZ, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
