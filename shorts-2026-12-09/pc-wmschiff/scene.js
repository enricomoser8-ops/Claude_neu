// Die WM-Reise auf dem Schiff - Papercraft-Short 09.12. (key wmschiff), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-elefant (08.12.). Alle Zeiten kommen aus data/timeline.json
// (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den
// Stichwoertern (Papiergeraeusch nur dort; leise = ohne Geraeusch).
//
// PAPER SPEC
// BRIEF   Juni/Juli 1930: Fussballer aus Frankreich, Belgien und Rumaenien fahren zwei Wochen auf dem Ozeandampfer
//         "Conte Verde" zur ersten WM nach Uruguay; Training an Deck, sie springen ueber Stuehle wie ueber Huerden; Jules Rimet
//         (FIFA-Chef: aelterer Herr, Schnurrbart, Anzug, Hut) steigt mit einem Koffer zu, darin der Pokal (goldene Siegesgoettin
//         mit erhobenen Armen, achteckige Schale; NICHT der heutige WM-Pokal); Uruguay gewinnt. Trikots ohne Vereinslogos,
//         Flaggen nur heutige Nationalflaggen (Frankreich blau-weiss-rot, Belgien schwarz-gelb-rot, Rumaenien blau-gelb-rot,
//         Uruguay weiss-blau gestreift mit gelber Sonne). Kein Flugzeug, das fliegt: ein Papierflugzeug mit rotem X.
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: ein Fussballer mit Lederball an Deck, dahinter das Meer.
// STOCK   Karton, Pergament (Karte), Holzdeck, Meer in gestuften Wellen-Kulissen.
// PALETTE Papier #ddd0b4, Deck #c79a62/#9a7046, Meer #6f9fb4/#8fb8c8/#b4d0da, Schiff-Rumpf #2e2c34, Aufbau #efe6d2,
//         Schornstein #e2b450 + Schwarz #2a2420, Gold #d4a940, Frankreich-Blau #2f4f9a, Belgien-Rot #b8392c,
//         Rumaenien-Gelb #e2b236, Uruguay-Himmelblau #6fb0dc, Rasen #7f9a5a, Haut #ecc8a2, Lederball #8a5a2e.
// LIGHT   warmes Tageslicht von links (Fill 0,9), wie die Vorlage.
// LENS    fov 26 (kurze Seite), Pitch 20-30, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Holzplanken an Deck, gedrucktes Meer, Kaimauer-Pflaster im Hafen, Rasen im Stadion, Holz unter der Karte.
// MOTION  Welt + Hauptfiguren stehen beim Schnitt schon; nur 1-2 neue Dinge pro Satz poppen auf ihrem Stichwort auf (enno 05.12.);
//         der Ball huepft, die Spieler rennen und springen ueber die Stuehle, die Spieler staunen, Uruguay jubelt.
// LIFE    Staub im Licht, Wolkenschatten, Moewen, Rauch aus den Schornsteinen.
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
  deck: '#c79a62', deckD: '#9a7046', deckL: '#dcb47e', seam: '#5e4430',
  sea: '#6f9fb4', seaD: '#5a8aa0', seaL: '#8fb8c8', seaP: '#b4d0da', foam: '#f2f4ee',
  hull: '#2e2c34', hullL: '#45434c', boot: '#a8322c', sup: '#efe6d2', supD: '#d8ccb0', funnel: '#e2b450', funnelD: '#b8862a', black: '#2a2420',
  gold: '#d4a940', goldD: '#a8822a', goldL: '#f0d27a', lapis: '#2c4a8a',
  fra: '#2f4f9a', fraD: '#223a74', bel: '#b8392c', belD: '#8a2a20', rou: '#e2b236', rouD: '#b88a20', uru: '#6fb0dc', uruD: '#4f8eba',
  white: '#f2ece0', red: '#c0392b', blue: '#2f5f9a', grass: '#7f9a5a', grassD: '#6c8749', grassL: '#93ad6c',
  suit: '#4a4a54', suitD: '#36363e', leather: '#8a5a2e', leatherD: '#6a4220', leatherL: '#a8743e', case: '#7a4a28', caseD: '#5a3418', lining: '#a8322c',
  stone: '#cfc6b0', stoneD: '#b3a990', wood: '#8f6a44', woodD: '#5e4430', woodL: '#b48a5c', parch: '#efe2c0', sepia: '#5a3a1e',
  plaster: '#e8dcc0', crate: '#b48a5c', rope: '#c9a86a',
};
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30, moods: MOODS,
  bounds: { x0: -54, x1: 90, z0: -16, z1: 60 },
  view: { yaw: 0, pitch: 24, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff2dc', keyIntensity: 3.0, fill: '#efe4d2', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4ecdc', ground: '#c8b496' },
  lens: { haze: '#e2d6c0', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;

// areas, row 1: sea + plane (F), the sea deck (S), the deckhouse deck (R), the map (M); row 2: harbour (HB), stadium (U), end card (E)
const F = { x: -36, z: 0 }, S = { x: 0, z: 0 }, R = { x: 36, z: 0 }, M = { x: 72, z: 0 }, HB = { x: -36, z: 44 }, U = { x: 0, z: 44 }, E = { x: 36, z: 44 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  const rect = (c, x0, x1, z0, z1, fill, fringe = 'rgba(255,245,225,0.45)') => torn([[c.x + x0, c.z + z0], [c.x + x1, c.z + z0], [c.x + x1, c.z + z1], [c.x + x0, c.z + z1]], fill, fringe);
  const seaMarks = (x0, x1, z0, z1, n) => { g.strokeStyle = P2.rgba(C.seaP, 0.75); g.lineWidth = 0.1 * ppu;
    for (let k = 0; k < n; k++) { const x = x0 + r() * (x1 - x0), z = z0 + r() * (z1 - z0); g.beginPath(); g.moveTo(X(x), Z(z)); g.quadraticCurveTo(X(x + 0.35), Z(z - 0.18), X(x + 0.7), Z(z)); g.quadraticCurveTo(X(x + 1.05), Z(z + 0.18), X(x + 1.4), Z(z)); g.stroke(); } };
  const planks = (c, x0, x1, z0, z1) => { rect(c, x0, x1, z0, z1, C.deck, 'rgba(255,240,215,0.5)');
    for (let x = c.x + x0 + 0.1; x < c.x + x1 - 0.1; x += 0.72) {
      g.fillStyle = P2.rgba(r() < 0.5 ? C.deckL : C.deckD, 0.35); g.fillRect(X(x), Z(c.z + z0), 0.68 * ppu, (z1 - z0) * ppu);
      g.fillStyle = P2.rgba(C.seam, 0.55); g.fillRect(X(x), Z(c.z + z0), 0.06 * ppu, (z1 - z0) * ppu);
      for (let z = c.z + z0 + r() * 3; z < c.z + z1; z += 3.2 + r() * 1.5) g.fillRect(X(x), Z(z), 0.72 * ppu, 0.05 * ppu); } };
  // the sea deck: planks in front, the open sea behind the rail
  rect(S, -14, 14, -15, -3.0, C.sea, 'rgba(250,250,240,0.8)'); seaMarks(S.x - 13, S.x + 13, S.z - 14.5, S.z - 3.5, 70);
  planks(S, -13.5, 13.5, -3.3, 16);
  // the open sea (the plane)
  rect(F, -13.5, 13.5, -15, 10, C.sea, 'rgba(250,250,240,0.8)'); seaMarks(F.x - 13, F.x + 13, F.z - 14.5, F.z + 9.5, 150);
  // the deckhouse deck
  planks(R, -13.5, 13.5, -7, 16);
  // the map's table: wood grain
  rect(M, -11, 11, -7, 8, C.woodL, 'rgba(255,240,215,0.45)');
  g.strokeStyle = P2.rgba(C.woodD, 0.35); g.lineWidth = 0.06 * ppu;
  for (let z = M.z - 6.8; z < M.z + 7.8; z += 0.45) { g.beginPath(); g.moveTo(X(M.x - 10.8), Z(z)); for (let x = M.x - 10.8; x <= M.x + 10.8; x += 1.2) g.lineTo(X(x), Z(z + 0.08 * Math.sin(x * 0.7 + z))); g.stroke(); }
  // harbour: water behind, the quay's paving in front, a stone edge
  rect(HB, -13.5, 13.5, -14, -2.6, C.sea, 'rgba(250,250,240,0.8)'); seaMarks(HB.x - 13, HB.x + 13, HB.z - 13.5, HB.z - 3, 60);
  rect(HB, -13.5, 13.5, -2.7, 13, C.stone);
  for (let z = HB.z - 2.4; z < HB.z + 12.8; z += 0.6) for (let x = HB.x - 13.3 + ((Math.round(z * 3) % 2) ? 0.4 : 0); x < HB.x + 13.2; x += 0.85) {
    g.fillStyle = P2.rgba(r() < 0.5 ? C.stoneD : '#ddd6c4', 0.55); g.fillRect(X(x), Z(z), 0.78 * ppu, 0.52 * ppu); }
  g.fillStyle = P2.rgba('#8a8270', 0.8); g.fillRect(X(HB.x - 13.5), Z(HB.z - 2.75), 27 * ppu, 0.35 * ppu);
  // stadium: mown grass, white lines
  rect(U, -13.5, 13.5, -14, 13, C.grass, 'rgba(240,245,225,0.6)');
  for (let z = U.z - 13.5; z < U.z + 12.8; z += 2.4) { g.fillStyle = P2.rgba(C.grassL, 0.45); g.fillRect(X(U.x - 13.3), Z(z), 26.6 * ppu, 1.2 * ppu); }
  g.strokeStyle = P2.rgba('#f4f2e8', 0.85); g.lineWidth = 0.18 * ppu;
  g.beginPath(); g.ellipse(X(U.x + 0.5), Z(U.z + 6.5), 3.6 * ppu, 3.6 * ppu, 0, 0, 7); g.stroke();
  g.beginPath(); g.moveTo(X(U.x - 13), Z(U.z + 6.5)); g.lineTo(X(U.x + 13), Z(U.z + 6.5)); g.stroke();
  g.strokeRect(X(U.x - 11), Z(U.z - 4), 22 * ppu, 22 * ppu);
  // end field: a pale card with a gold border
  rect(E, -10, 10, -7, 8, '#eee4cc', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.gold, 0.6); g.lineWidth = 0.15 * ppu; g.strokeRect(X(E.x - 9.3), Z(E.z - 6.3), 18.6 * ppu, 13.6 * ppu);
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
  const sp = P2.drawnPiece(sideDraw || ((gg, ink) => { gg.fillStyle = ink(sideCol); D.rect(gg, -0.22, 0, 0.44, Math.min(h, 4.2) * 0.64, 0.12); gg.fillStyle = ink(P2.shade(sideCol, 0.1)); D.ell(gg, 0, Math.min(h, 4.2) * 0.68, 0.26, 0.32); }), { w: sideW, h: sideH || Math.min(h, 4.2) * 0.9, name: name + ' side' });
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

function signCard(lines, { w = 4.6, h = 1.8, post = 1.4, col = '#f4e6c4', ink = '#3a2412', size = 0.58, accent = null, sizes = null } = {}) {
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.rect(gg, -w / 2, post, w, h, 0.16); }, { w: w + 0.3, h: post + h + 0.2, name: 'sign ' + lines[0] });
  return [pts, (P) => { plain('#8a6440')(P); P.layer((gg) => { gg.beginPath(); gg.roundRect(-w / 2 + 0.08, post + 0.08, w - 0.16, h - 0.16, 0.12); gg.fill(); }, col, { lip: 1, shadow: 1 });
    if (accent) P.layer((gg) => { gg.fillRect(-w / 2 + 0.25, post + 0.22, w - 0.5, 0.08); }, accent, { lip: 0.4 });
    lines.forEach((t, i) => lettered(t, { size: sizes ? sizes[i] : size, y: (post + h * (1 - (i + 1) / (lines.length + 1)) + 0.05) / (post + h + 0.2), col: ink, maxW: (w - 0.55) / (w + 0.3) })(P)); }];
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

// ---------------------------------------------------------------- the trophy (1930: a golden Victory with raised arms holding an octagonal cup)
// drawn at (cx, y0), s = scale; about 2.5 s tall. Used in the trophy card and in the hands of the Uruguay player.
function trophyDraw(gg, ink, cx, y0, s) {
  const T = (x, y) => [cx + x * s, y0 + y * s], PT = (pts) => pts.map(([x, y]) => T(x, y));
  const R = (x, y, w, h, r = 0) => { const [a, b] = T(x, y); D.rect(gg, a, b, w * s, h * s, r * s); };
  const El = (x, y, rx, ry) => { const [a, b] = T(x, y); D.ell(gg, a, b, rx * s, ry * s); };
  // base: a dark stone foot with a gold band
  gg.fillStyle = ink(C.lapis); D.poly(gg, PT([[-0.55, 0], [0.55, 0], [0.45, 0.42], [-0.45, 0.42]]));
  gg.fillStyle = ink(C.gold); R(-0.47, 0.4, 0.94, 0.12, 0.03); R(-0.32, 0.5, 0.64, 0.12, 0.03);
  gg.fillStyle = ink(C.goldL, 'print'); R(-0.42, 0.18, 0.84, 0.05);
  // wings behind
  gg.fillStyle = ink(C.goldD); D.poly(gg, PT([[-0.08, 1.45], [-0.55, 1.95], [-0.62, 1.7], [-0.45, 1.35], [-0.2, 1.15]])); D.poly(gg, PT([[0.08, 1.45], [0.55, 1.95], [0.62, 1.7], [0.45, 1.35], [0.2, 1.15]]));
  gg.fillStyle = ink(C.goldL, 'print'); for (const sx of [-1, 1]) for (const k of [0, 1, 2]) D.poly(gg, PT([[sx * (0.22 + k * 0.12), 1.3 + k * 0.1], [sx * (0.3 + k * 0.12), 1.38 + k * 0.12], [sx * (0.26 + k * 0.12), 1.22 + k * 0.1]]));
  // the Victory: a long dress, a waist, raised arms
  gg.fillStyle = ink(C.gold); D.poly(gg, PT([[-0.24, 0.6], [0.24, 0.6], [0.12, 1.2], [0.16, 1.5], [-0.16, 1.5], [-0.12, 1.2]]));
  D.poly(gg, PT([[-0.14, 1.44], [-0.06, 1.5], [-0.18, 2.04], [-0.29, 2.02]])); D.poly(gg, PT([[0.14, 1.44], [0.06, 1.5], [0.18, 2.04], [0.29, 2.02]]));
  El(0, 1.62, 0.09, 0.1);
  gg.fillStyle = ink(C.goldD, 'print'); for (const x of [-0.08, 0.04]) D.poly(gg, PT([[x, 0.62], [x + 0.04, 0.62], [x + 0.03, 1.15], [x - 0.01, 1.15]]));
  // the octagonal cup above her head
  gg.fillStyle = ink(C.gold); D.poly(gg, PT([[-0.58, 2.42], [0.58, 2.42], [0.46, 2.08], [0.24, 1.94], [-0.24, 1.94], [-0.46, 2.08]]));
  gg.fillStyle = ink(C.goldD, 'print'); for (const x of [-0.3, 0, 0.3]) D.poly(gg, PT([[x - 0.025, 2.4], [x + 0.025, 2.4], [x * 0.75 + 0.02, 1.97], [x * 0.75 - 0.02, 1.97]]));
  gg.fillStyle = ink(C.goldL, 'print'); R(-0.56, 2.34, 1.12, 0.07);
}

// ---------------------------------------------------------------- people
// a footballer (1930 kit: shirt with a laced collar, long shorts, socks, boots). o = { shirt, collar, shorts, socks, band, hair,
// arms: 'down' | 'up' | 'open' | 'ball' | 'flag' | 'cup' | 'run', mouth, flag: [c1, c2, c3] (a vertical tricolour) }
function playerBody(gg, ink, o) {
  const { shirt, shirtD = P2.shade(shirt, -0.25), collar = C.white, shorts = C.white, socks = shirt, band = C.white, hair = '#4a3020', arms = 'down', mouth = 'smile', flag = null } = o;
  // boots, socks, knees
  gg.fillStyle = ink('#2a1e16'); D.rect(gg, -0.4, 0, 0.36, 0.2, 0.08); D.rect(gg, 0.04, 0, 0.36, 0.2, 0.08);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.3, 0.7, 0.24, 0.42, 0.06); D.rect(gg, 0.06, 0.7, 0.24, 0.42, 0.06);
  gg.fillStyle = ink(socks); D.rect(gg, -0.31, 0.16, 0.26, 0.62, 0.05); D.rect(gg, 0.05, 0.16, 0.26, 0.62, 0.05);
  gg.fillStyle = ink(band, 'print'); D.rect(gg, -0.31, 0.64, 0.26, 0.1); D.rect(gg, 0.05, 0.64, 0.26, 0.1);
  // shorts
  gg.fillStyle = ink(shorts); D.poly(gg, [[-0.6, 1.0], [-0.04, 1.0], [0, 1.12], [0.04, 1.0], [0.6, 1.0], [0.54, 1.62], [-0.54, 1.62]]);
  gg.fillStyle = ink(P2.shade(shorts, -0.2), 'print'); D.rect(gg, -0.55, 1.5, 1.1, 0.07);
  // shirt with a contrasting laced collar
  gg.fillStyle = ink(shirt); D.poly(gg, [[-0.6, 1.5], [0.6, 1.5], [0.55, 2.82], [-0.55, 2.82]]);
  gg.fillStyle = ink(shirtD, 'print'); D.rect(gg, -0.6, 1.5, 1.2, 0.1);
  gg.fillStyle = ink(collar); D.poly(gg, [[-0.3, 2.84], [0.3, 2.84], [0.1, 2.52], [-0.1, 2.52]]);
  gg.fillStyle = ink(C.skin); D.poly(gg, [[-0.14, 2.84], [0.14, 2.84], [0, 2.6]]);
  gg.fillStyle = ink(shirtD, 'print'); for (const y of [2.66, 2.74]) D.rect(gg, -0.07, y, 0.14, 0.025);
  // arms: skin forearm, a short shirt sleeve at the shoulder
  const hand = []; const arm = (sx, hx, hy) => {
    const s = Math.sign(sx), ax = sx - 0.11 * s, bx = sx + 0.12 * s;
    gg.fillStyle = ink(C.skin); D.poly(gg, [[ax, 2.72], [bx, 2.62], [hx + 0.1 * s, hy + 0.02], [hx - 0.1 * s, hy - 0.04]]);
    const mx = sx + (hx - sx) * 0.42, my = 2.67 + (hy - 2.67) * 0.42;
    gg.fillStyle = ink(shirt); D.poly(gg, [[ax - 0.03 * s, 2.78], [bx + 0.03 * s, 2.6], [mx + 0.13 * s, my], [mx - 0.13 * s, my - 0.02]]);
    gg.fillStyle = ink(band, 'print'); D.poly(gg, [[mx + 0.13 * s, my], [mx - 0.13 * s, my - 0.02], [mx - 0.12 * s + (hx - sx) * 0.04, my - 0.06 + (hy - 2.67) * 0.04], [mx + 0.12 * s + (hx - sx) * 0.04, my - 0.04 + (hy - 2.67) * 0.04]]);
    hand.push([hx, hy]); };
  if (arms === 'up' || arms === 'cup') { arm(-0.5, arms === 'cup' ? -0.42 : -1.0, 3.7); arm(0.5, arms === 'cup' ? 0.42 : 1.0, 3.7); }
  else if (arms === 'open') { arm(-0.5, -1.05, 2.05); arm(0.5, 1.05, 2.05); }
  else if (arms === 'ball') { arm(-0.5, -0.36, 1.85); arm(0.5, 0.36, 1.85); }
  else if (arms === 'flag') { arm(-0.5, -0.7, 1.5); arm(0.5, 0.95, 2.6); }
  else if (arms === 'run') { arm(-0.5, -1.0, 2.15); arm(0.5, 0.92, 3.05); }
  else { arm(-0.5, -0.68, 1.48); arm(0.5, 0.68, 1.48); }
  if (arms === 'flag' && flag) {   // a small tricolour on a stick, held up in the right hand
    gg.fillStyle = ink(C.woodD); D.rect(gg, 0.91, 1.6, 0.08, 2.9, 0.03);
    const fx = 0.99, fy = 3.62, fw = 1.0, fh = 0.72;
    flag.forEach((c, i) => { gg.fillStyle = ink(c); D.rect(gg, fx + i * fw / 3, fy, fw / 3 + 0.005, fh); });
  }
  if (arms === 'ball') { gg.fillStyle = ink(C.leather); D.ell(gg, 0, 1.92, 0.36, 0.36); gg.fillStyle = ink(C.leatherD, 'print'); D.rect(gg, -0.34, 1.9, 0.68, 0.04); D.rect(gg, -0.02, 1.58, 0.04, 0.68); gg.fillStyle = ink(C.cream, 'print'); for (const y of [1.98, 2.06, 2.14]) D.rect(gg, -0.08, y, 0.16, 0.025); }
  gg.fillStyle = ink(C.skin); for (const [x, y] of hand) D.ell(gg, x, y, 0.11, 0.11);
  if (arms === 'cup') trophyDraw(gg, ink, 0, 3.66, 0.82);
  // head: short side-parted hair
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.72, 0.2, 0.16); D.ell(gg, 0, 3.12, 0.31, 0.37);
  gg.fillStyle = ink(hair); D.ell(gg, 0, 3.38, 0.33, 0.15); D.rect(gg, -0.34, 3.0, 0.09, 0.38, 0.04); D.rect(gg, 0.25, 3.0, 0.09, 0.38, 0.04);
  gg.fillStyle = ink(P2.shade(hair, 0.25), 'print'); D.rect(gg, -0.14, 3.4, 0.04, 0.1);
  eyes(gg, ink, 3.15, 0.11);
  if (mouth === 'o') ooh(gg, ink, 2.92); else smile(gg, ink, 2.92, 0.14);
}
const KIT = {
  fra: { shirt: C.fra, collar: C.white, shorts: C.white, socks: C.fra, band: C.red, hair: '#3a2a1e' },
  bel: { shirt: C.bel, collar: C.black, shorts: C.white, socks: C.black, band: C.bel, hair: '#6a4a2a' },
  rou: { shirt: C.rou, collar: C.blue, shorts: C.blue, socks: C.rou, band: C.blue, hair: '#2a2018' },
  uru: { shirt: C.uru, collar: C.white, shorts: C.black, socks: C.black, band: C.uru, hair: '#2a2018' },
};
const FLAGS = { fra: [C.fra, C.white, C.red], bel: ['#26221e', '#f0c838', C.red], rou: [C.fra, '#f0c838', C.red] };
const player = (kit, arms = 'down', o = {}) => {
  const tall = arms === 'cup' ? 5.9 : arms === 'flag' ? 4.6 : 4.2, wide = arms === 'flag' ? 4.3 : 3.0;
  return figure('Spieler ' + kit + ' ' + arms, (gg, ink) => playerBody(gg, ink, { ...KIT[kit], arms, flag: FLAGS[kit], ...o }), { w: wide, h: tall, side: KIT[kit].shirt });
};
// Jules Rimet: an older gentleman in a grey suit, white mustache, hat; 'case': a suitcase in his right hand
function rimetBody(gg, ink, { arms = 'case' } = {}) {
  // legs, shoes
  gg.fillStyle = ink(C.suitD); D.rect(gg, -0.32, 0.12, 0.27, 1.15, 0.06); D.rect(gg, 0.05, 0.12, 0.27, 1.15, 0.06);
  gg.fillStyle = ink('#1e1610'); D.rect(gg, -0.4, 0, 0.36, 0.18, 0.08); D.rect(gg, 0.04, 0, 0.36, 0.18, 0.08);
  // jacket with lapels, white shirt, a red tie, buttons, a pocket square
  gg.fillStyle = ink(C.suit); D.poly(gg, [[-0.66, 1.05], [0.66, 1.05], [0.56, 2.8], [-0.56, 2.8]]);
  gg.fillStyle = ink(C.white); D.poly(gg, [[-0.22, 2.82], [0.22, 2.82], [0, 2.1]]);
  gg.fillStyle = ink('#8a2a24'); D.poly(gg, [[-0.06, 2.74], [0.06, 2.74], [0.08, 2.3], [0, 2.18], [-0.08, 2.3]]);
  gg.fillStyle = ink(C.suitD, 'print'); D.poly(gg, [[-0.28, 2.84], [-0.04, 2.1], [-0.12, 2.1], [-0.4, 2.6]]); D.poly(gg, [[0.28, 2.84], [0.04, 2.1], [0.12, 2.1], [0.4, 2.6]]);
  D.rect(gg, -0.02, 1.05, 0.04, 1.05);
  gg.fillStyle = ink('#1e1610', 'print'); for (const y of [1.45, 1.8]) D.ell(gg, 0.1, y, 0.045, 0.045);
  gg.fillStyle = ink(C.white, 'print'); D.poly(gg, [[-0.48, 2.35], [-0.24, 2.35], [-0.28, 2.45], [-0.36, 2.42], [-0.44, 2.46]]);
  // arms
  gg.fillStyle = ink(C.suit); const hand = [];
  const armTo = (sx, hx, hy) => { D.poly(gg, [[sx - 0.12 * Math.sign(sx), 2.74], [sx + 0.13 * Math.sign(sx), 2.62], [hx + 0.11 * Math.sign(sx), hy + 0.02], [hx - 0.11 * Math.sign(sx), hy - 0.04]]); hand.push([hx, hy]); };
  if (arms === 'open') { armTo(-0.52, -1.08, 2.05); armTo(0.52, 1.08, 2.05); }
  else if (arms === 'case') { armTo(-0.52, -0.72, 1.42); armTo(0.52, 0.86, 1.3); }
  else { armTo(-0.52, -0.72, 1.42); armTo(0.52, 0.72, 1.42); }
  gg.fillStyle = ink(C.skin); for (const [x, y] of hand) D.ell(gg, x, y, 0.11, 0.11);
  if (arms === 'case') {   // the suitcase in his right hand
    gg.fillStyle = ink(C.caseD); D.rect(gg, 0.74, 1.12, 0.06, 0.2); D.rect(gg, 0.98, 1.12, 0.06, 0.2); D.rect(gg, 0.74, 1.26, 0.3, 0.06);
    gg.fillStyle = ink(C.case); D.rect(gg, 0.3, 0.2, 1.22, 0.94, 0.1);
    gg.fillStyle = ink(C.caseD, 'print'); D.rect(gg, 0.52, 0.2, 0.1, 0.94); D.rect(gg, 1.2, 0.2, 0.1, 0.94); D.rect(gg, 0.3, 0.98, 1.22, 0.05);
    gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, 0.52, 0.86, 0.1, 0.1); D.rect(gg, 1.2, 0.86, 0.1, 0.1);
  }
  // head: grey hair at the sides, a white mustache, a dark hat with a band
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.72, 0.2, 0.16); D.ell(gg, 0, 3.12, 0.32, 0.38);
  gg.fillStyle = ink('#cfc8bc'); D.rect(gg, -0.36, 2.95, 0.1, 0.36, 0.05); D.rect(gg, 0.26, 2.95, 0.1, 0.36, 0.05);
  eyes(gg, ink, 3.17, 0.11);
  gg.fillStyle = ink('#f0ece4'); D.poly(gg, [[-0.24, 2.96], [-0.04, 3.04], [0, 3.0], [0.04, 3.04], [0.24, 2.96], [0.2, 2.88], [0, 2.94], [-0.2, 2.88]]);
  gg.fillStyle = ink('#9a4a32', 'print'); D.rect(gg, -0.07, 2.8, 0.14, 0.04);
  gg.fillStyle = ink('#3a3630'); D.rect(gg, -0.56, 3.38, 1.12, 0.11, 0.05); D.poly(gg, [[-0.32, 3.46], [0.32, 3.46], [0.28, 3.86], [0, 3.8], [-0.28, 3.86]]);
  gg.fillStyle = ink('#1e1a16', 'print'); D.rect(gg, -0.32, 3.47, 0.64, 0.1);
}
const rimet = (arms = 'case') => figure('Rimet ' + arms, (gg, ink) => rimetBody(gg, ink, { arms }), { w: arms === 'case' ? 3.6 : 3.0, h: 4.2, side: C.suit });

// ---------------------------------------------------------------- props
const disc = (ch, r, lift, col, x, z, yaw = 0, o = {}) => piece(discPts(r, lift, 'disc ' + ch), discPaint(ch, r, lift, col), x, z, yaw, { res: 1.3, ...o });
const sign = (lines, o, x, z, yaw = 0, po = {}) => { const [p, pa] = signCard(lines, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
const arrow = (txt, dir, o, x, z, yaw = 0, po = {}) => { const [p, pa] = arrowCard(txt, dir, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
// the 1930 leather ball (brown panels, a lace)
const BR = 0.42;
const ballPts = P2.fromDrawing((g) => { D.ell(g, 0, BR, BR, BR); }, { w: 2 * BR + 0.1, h: 2 * BR + 0.05, name: 'ball' });
const ballPaint = (P) => { P.gradient(C.leatherL, C.leatherD, 0.4); P.felt(0.4);
  P.layer((g) => { g.lineWidth = 0.05; g.strokeStyle = C.leatherD; g.beginPath(); g.moveTo(-BR, BR); g.lineTo(BR, BR); g.stroke(); g.beginPath(); g.ellipse(0, BR, BR * 0.4, BR, 0, 0, 7); g.stroke(); }, C.leatherD, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { for (const y of [BR + 0.12, BR + 0.2, BR + 0.28]) g.fillRect(-0.09, y, 0.18, 0.035); }, C.cream, { lip: 0.3 });
  P.innerShade('#3a2010', { alpha: 0.3, blurPx: 5 }); };
const ball = (x, z) => piece(ballPts, ballPaint, x, z, 0, { res: 2.4 });
// a wooden deck chair, side view (the hurdles)
const chairPts = P2.fromDrawing((g) => { D.rect(g, -0.75, 0, 0.18, 2.5, 0.05); D.rect(g, -0.75, 1.1, 1.5, 0.2, 0.05); D.rect(g, 0.55, 0, 0.18, 1.2, 0.05); D.rect(g, -0.62, 1.32, 0.12, 1.1); }, { w: 1.7, h: 2.6, name: 'stuhl' });
const chairPaint = (P) => { plain(C.woodL)(P);
  P.layer((g) => { g.fillRect(-0.75, 1.1, 1.5, 0.2); }, C.wood, { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { for (const y of [1.55, 1.85, 2.15]) g.fillRect(-0.75, y, 0.3, 0.12); }, '#a8322c', { lip: 0.4 });
  P.layer((g) => { g.fillRect(-0.75, 0.45, 1.45, 0.08); }, C.woodD, { lip: 0.3 }); };
// a deck bench (front)
const benchPts = P2.fromDrawing((g) => { D.rect(g, -1.6, 0, 0.2, 1.1); D.rect(g, 1.4, 0, 0.2, 1.1); D.rect(g, -1.7, 0.95, 3.4, 0.4); D.rect(g, -1.7, 1.3, 3.4, 0.7, 0.08); }, { w: 3.6, h: 2.1, name: 'bank' });
const benchPaint = (P) => { plain(C.woodL)(P); P.layer((g) => { for (const y of [1.38, 1.62, 1.86]) g.fillRect(-1.6, y, 3.2, 0.12); }, C.wood, { lip: 0.5, shadow: 0.6 }); P.layer((g) => { g.fillRect(-1.7, 0.95, 3.4, 0.25); }, C.woodD, { lip: 0.5 }); };
// a lifebuoy on a little post (red and white quarters)
const buoyPts = P2.fromDrawing((g) => { D.rect(g, -0.12, 0, 0.24, 1.2); D.ell(g, 0, 1.6, 0.62, 0.62); }, { w: 1.4, h: 2.3, name: 'rettungsring' });
const buoyPaint = (P) => { plain(C.woodD)(P);
  P.layer((g) => { g.beginPath(); g.arc(0, 1.6, 0.62, 0, 7); g.arc(0, 1.6, 0.3, 0, 7, true); g.fill(); }, C.foam, { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let k = 0; k < 4; k += 2) { g.beginPath(); g.arc(0, 1.6, 0.62, k * Math.PI / 2 + 0.4, (k + 1) * Math.PI / 2 + 0.4); g.arc(0, 1.6, 0.3, (k + 1) * Math.PI / 2 + 0.4, k * Math.PI / 2 + 0.4, true); g.closePath(); g.fill(); } }, C.red, { lip: 0.4 });
  P.layer((g) => { g.beginPath(); g.arc(0, 1.6, 0.3, 0, 7); g.fill(); }, C.deckD, { lip: 0, shadow: 0.8 }); };
// a ventilator cowl (a ship's air funnel), a coil of rope, a crate, a bollard
const ventPts = P2.fromDrawing((g) => { D.rect(g, -0.28, 0, 0.56, 2.0); D.ell(g, 0, 2.2, 0.62, 0.55); }, { w: 1.4, h: 2.8, name: 'luefter' });
const ventPaint = (P) => { plain(C.sup)(P); P.layer((g) => { D.ell(g, 0, 2.22, 0.42, 0.36); }, C.red, { lip: 0.6, shadow: 1 }); P.layer((g) => { g.fillRect(-0.28, 0.3, 0.56, 0.12); }, C.supD, { lip: 0.3 }); };
const ropePts = P2.fromDrawing((g) => { D.ell(g, 0, 0.35, 0.9, 0.38); D.rect(g, -0.9, 0, 1.8, 0.35); }, { w: 2.1, h: 1.15, name: 'tau' });
const ropePaint = (P) => { plain(C.rope)(P); P.layer((g) => { g.lineWidth = 0.07; g.strokeStyle = '#8a6a3a'; for (const r of [0.25, 0.45, 0.65, 0.85]) { g.beginPath(); g.ellipse(0, 0.35, r, r * 0.4, 0, 0, 7); g.stroke(); } }, '#8a6a3a', { lip: 0, shadow: 0, shade: 0 }); };
const cratePts = P2.fromDrawing((g) => { D.rect(g, -0.8, 0, 1.6, 1.4); }, { w: 1.7, h: 1.5, name: 'kiste' });
const cratePaint = (P) => { plain(C.crate)(P); P.layer((g) => { g.fillRect(-0.8, 0, 0.16, 1.4); g.fillRect(0.64, 0, 0.16, 1.4); g.fillRect(-0.8, 0.62, 1.6, 0.16); }, C.wood, { lip: 0.5, shadow: 0.6 }); };
const bollardPts = P2.fromDrawing((g) => { D.rect(g, -0.4, 0, 0.8, 0.9, 0.08); D.ell(g, 0, 0.95, 0.55, 0.22); }, { w: 1.2, h: 1.3, name: 'poller' });
const bollardPaint = (P) => { plain('#3a3a40')(P); P.layer((g) => { D.ell(g, 0, 0.95, 0.55, 0.22); }, '#55555c', { lip: 0.6 }); };

const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
const flatCard = (pts, paint, x, z, o = {}) => add(H.popup(pts, paint, { x, z, yaw: 0, res: 0.8, ...o }));
const dress = (pts, paint, x, z, o = {}) => add(H.popup(pts, paint, { x, z, yaw: o.yaw ?? 0.05, res: 1.0, ...o }));

// ---------------------------------------------------------------- the sea as a pop-up stage: wave flats stepped in value
const wavePts = (w, h, name) => P2.fromDrawing((g) => { D.rect(g, -w / 2, 0, w, h - 0.35); for (let x = -w / 2; x < w / 2 - 0.1; x += 1.1) D.ell(g, x + 0.55, h - 0.35, 0.58, 0.35); }, { w: w + 1.4, h: h + 0.1, name });
const wavePaint = (w, h, col, far = false) => (P) => { P.gradient(P2.shade(col, 0.08), P2.shade(col, -0.1), 0.5); P.felt(0.4);
  P.layer((g) => { for (let x = -w / 2; x < w / 2 - 0.1; x += 1.1) { g.beginPath(); g.ellipse(x + 0.55, h - 0.35, 0.58, 0.35, 0, 0, Math.PI); g.fill(); } g.fillRect(-w / 2, h - 0.5, w, 0.16); }, C.foam, { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { g.lineWidth = 0.09; g.strokeStyle = P2.shade(col, -0.18); for (let y = h - 1.2; y > 0.3; y -= far ? 1.6 : 0.9) for (let x = -w / 2 + ((y * 3) % 1.4); x < w / 2 - 1; x += 2.2) { g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 0.4, y + 0.22, x + 0.8, y); g.quadraticCurveTo(x + 1.2, y - 0.22, x + 1.6, y); g.stroke(); } }, P2.shade(col, -0.18), { lip: 0, shadow: 0, shade: 0 });
  if (far) P.layer((g) => { g.fillRect(-w / 2, h - 2.2, w, 1.4); }, P2.shade(col, 0.12), { lip: 0, shadow: 0, shade: 0 });
  P.innerShade(P2.shade(col, -0.5), { alpha: 0.22, blurPx: 10 }); };
function seaStage(c, z0, { far = 13.2 } = {}) {
  const rows = [[z0, 28, 2.0, C.seaD], [z0 - 2.6, 28, 4.4, C.sea], [z0 - 5.6, 30, 7.8, C.seaL], [z0 - 9.0, 32, far, C.seaP]];
  rows.forEach(([z, w, h, col], i) => flatCard(wavePts(w, h, 'welle ' + i), wavePaint(w, h, col, i === 3), c.x + (i % 2 ? 0.6 : -0.4), z, { res: 0.5 + 0.05 * i }));
}
// clouds on sticks (the paper theatre's sky pieces in front of the far sea)
const cloudPts = (w, lift) => P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, lift + 0.4); D.ell(g, -w * 0.25, lift + 0.5, w * 0.3, 0.5); D.ell(g, w * 0.08, lift + 0.75, w * 0.32, 0.72); D.ell(g, w * 0.32, lift + 0.45, w * 0.2, 0.42); D.rect(g, -w * 0.5, lift, w * 0.95, 0.5, 0.2); }, { w: w + 0.4, h: lift + 1.6, name: 'wolke' });
const cloudPaint = (w, lift) => (P) => { plain('#b7a888')(P);
  P.layer((g) => { D.ell(g, -w * 0.25, lift + 0.5, w * 0.3, 0.5); D.ell(g, w * 0.08, lift + 0.75, w * 0.32, 0.72); D.ell(g, w * 0.32, lift + 0.45, w * 0.2, 0.42); D.rect(g, -w * 0.5, lift, w * 0.95, 0.5, 0.2); }, '#f6f2ea', { lip: 1, shadow: 1 });
  P.layer((g) => { D.rect(g, -w * 0.45, lift + 0.04, w * 0.85, 0.16, 0.08); }, '#dfe6ea', { lip: 0.2 }); };

// the sea deck (S): a white rail, the sea stage behind it, deck dressing
const RAIL_W = 27;
const railPts = P2.fromDrawing((g) => { D.rect(g, -RAIL_W / 2, 2.0, RAIL_W, 0.3); for (let x = -RAIL_W / 2 + 0.2; x < RAIL_W / 2; x += 1.5) D.rect(g, x, 0, 0.18, 2.1); D.rect(g, -RAIL_W / 2, 1.0, RAIL_W, 0.12); D.rect(g, -RAIL_W / 2, 0, RAIL_W, 0.35); }, { w: RAIL_W + 0.4, h: 2.4, name: 'reling' });
const railPaint = (P) => { plain(C.sup)(P); P.layer((g) => { g.fillRect(-RAIL_W / 2, 2.0, RAIL_W, 0.3); }, C.woodL, { lip: 0.8, shadow: 1 }); P.layer((g) => { g.fillRect(-RAIL_W / 2, 0, RAIL_W, 0.35); }, C.supD, { lip: 0.4 }); };
flatCard(railPts, railPaint, S.x, S.z - 3.2, { res: 0.9 });
seaStage(S, S.z - 5.0);
for (const [x, z, w, l] of [[S.x - 5.5, S.z - 9.5, 4.5, 6.4], [S.x + 4.8, S.z - 10.2, 5.2, 7.4]]) flatCard(cloudPts(w, l), cloudPaint(w, l), x, z, { res: 0.7 });
dress(buoyPts, buoyPaint, S.x - 4.6, S.z - 2.4, { yaw: 0.03 });
dress(buoyPts, buoyPaint, S.x + 6.8, S.z - 2.5, { yaw: -0.03 });
dress(ventPts, ventPaint, S.x + 5.4, S.z - 1.6, { yaw: -0.05 });
dress(ventPts, ventPaint, S.x - 6.8, S.z - 1.4, { yaw: 0.05 });
dress(ropePts, ropePaint, S.x + 4.2, S.z + 3.6, { yaw: 0 });
dress(cratePts, cratePaint, S.x - 5.4, S.z + 2.4, { yaw: 0.06 });
dress(benchPts, benchPaint, S.x - 3.6, S.z - 2.0, { yaw: 0.02 });

// ---------------------------------------------------------------- the liner (big hull for the harbour, small on the open sea)
const SHIP_OUT = (g) => { D.poly(g, [[-12, 0], [10.2, 0], [12.4, 3.4], [12.6, 4.5], [-11.8, 4.5], [-12.3, 2.8]]);
  D.rect(g, -8.4, 4.4, 15.2, 2.9); D.rect(g, -5.8, 7.2, 10.4, 1.3);
  for (const fx of [-2.8, 1.6]) D.poly(g, [[fx - 0.8, 8.4], [fx + 0.8, 8.4], [fx + 1.1, 11.8], [fx - 0.5, 11.8]]);
  D.rect(g, -10.4, 4.4, 0.16, 6.4); D.rect(g, 9.6, 4.4, 0.16, 6.8); };
const shipPts = P2.fromDrawing(SHIP_OUT, { w: 25.4, h: 12.0, name: 'conte verde' });
const shipPaint = (P) => { P.gradient(C.hullL, C.hull, 0.5); P.felt(0.4);
  P.layer((g) => { D.poly(g, [[-12, 0], [10.2, 0], [10.7, 0.75], [-12.15, 0.75]]); }, C.boot, { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { D.poly(g, [[-11.9, 4.1], [12.5, 4.1], [12.6, 4.5], [-11.8, 4.5]]); }, C.sup, { lip: 0.5 });
  P.layer((g) => { for (let x = -10.6; x < 10; x += 0.8) { g.beginPath(); g.arc(x, 2.9, 0.15, 0, 7); g.fill(); } for (let x = -9.8; x < 9.6; x += 1.1) { g.beginPath(); g.arc(x, 1.9, 0.12, 0, 7); g.fill(); } }, '#e8dcb8', { lip: 0.3, shadow: 0.4 });
  P.layer((g) => { D.rect(g, -8.4, 4.4, 15.2, 2.9); D.rect(g, -5.8, 7.2, 10.4, 1.3); }, C.sup, { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let x = -8.0; x < 6.6; x += 0.75) g.fillRect(x, 5.0, 0.42, 0.55); for (let x = -7.8; x < 6.4; x += 0.75) g.fillRect(x, 6.2, 0.42, 0.5); for (let x = -5.4; x < 4.2; x += 0.9) g.fillRect(x, 7.5, 0.5, 0.5); }, '#3e4a56', { lip: 0.3, shadow: 0.5 });
  P.layer((g) => { for (const x of [-7.6, -4.6, 2.2, 5.0]) { D.poly(g, [[x, 7.35], [x + 2.2, 7.35], [x + 1.9, 6.95], [x + 0.3, 6.95]]); } }, C.foam, { lip: 0.5, shadow: 0.8 });
  P.layer((g) => { for (const x of [-7.6, -4.6, 2.2, 5.0]) g.fillRect(x + 0.2, 7.0, 1.8, 0.08); }, C.boot, { lip: 0 });
  P.layer((g) => { for (const fx of [-2.8, 1.6]) D.poly(g, [[fx - 0.8, 8.4], [fx + 0.8, 8.4], [fx + 1.1, 11.8], [fx - 0.5, 11.8]]); }, C.funnel, { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (const fx of [-2.8, 1.6]) D.poly(g, [[fx - 0.6, 10.6], [fx + 1.0, 10.6], [fx + 1.1, 11.8], [fx - 0.5, 11.8]]); }, C.black, { lip: 0.5 });
  P.layer((g) => { for (const fx of [-2.8, 1.6]) D.poly(g, [[fx - 0.7, 9.6], [fx + 0.9, 9.6], [fx + 0.93, 9.9], [fx - 0.68, 9.9]]); }, C.boot, { lip: 0.3 });
  P.layer((g) => { g.fillRect(-10.4, 4.4, 0.16, 6.4); g.fillRect(9.6, 4.4, 0.16, 6.8); }, C.woodD, { lip: 0.3 });
  P.innerShade('#1a1418', { alpha: 0.3, blurPx: 10 }); };
// harbour: the big ship at the quay
flatCard(shipPts, shipPaint, HB.x + 0.4, HB.z - 5.4, { res: 0.75 });
seaStage(HB, HB.z - 9.0, { far: 10 });
dress(bollardPts, bollardPaint, HB.x - 5.2, HB.z - 1.6);
dress(bollardPts, bollardPaint, HB.x + 5.6, HB.z - 1.7);
dress(ropePts, ropePaint, HB.x + 4.4, HB.z - 0.8);
dress(cratePts, cratePaint, HB.x - 7.2, HB.z + 0.4, { yaw: 0.08 });
dress(cratePts, cratePaint, HB.x - 6.2, HB.z - 0.6, { yaw: -0.04, scale: 0.8 });
dress(cratePts, cratePaint, HB.x + 7.4, HB.z + 0.8, { yaw: -0.06 });
// the open sea: the stage, clouds, the small liner far out (the only way across)
seaStage(F, F.z - 3.5);
for (const [x, z, w, l] of [[F.x - 4.8, F.z - 7.5, 5.2, 7.6], [F.x + 4.6, F.z - 8.4, 4.6, 8.8], [F.x + 0.2, F.z - 10.5, 6.0, 9.6]]) flatCard(cloudPts(w, l), cloudPaint(w, l), x, z, { res: 0.7 });
flatCard(shipPts, shipPaint, F.x + 2.2, F.z - 4.8, { res: 0.5, scale: 0.26 });
const smallWavePts = (w) => P2.fromDrawing((g) => { D.rect(g, -w / 2, 0, w, 0.4); for (let x = -w / 2; x < w / 2 - 0.1; x += 0.8) D.ell(g, x + 0.4, 0.4, 0.42, 0.3); }, { w: w + 1.2, h: 0.85, name: 'kleine welle' });
const smallWavePaint = (P) => { P.gradient(C.seaL, C.seaD, 0.5); P.felt(0.4); P.layer((g) => { for (let x = -6; x < 6; x += 0.8) { g.beginPath(); g.ellipse(x + 0.45, 0.58, 0.22, 0.09, 0, 0, 7); g.fill(); } }, C.foam, { lip: 0.3 }); };
for (const [x, z, w] of [[F.x - 4.5, F.z + 1.5, 7], [F.x + 4.0, F.z + 3.0, 8], [F.x - 2.0, F.z + 5.5, 9], [F.x + 1.5, F.z - 1.0, 6]]) add(H.popup(smallWavePts(w), smallWavePaint, { x, z, yaw: 0, res: 0.9 }));

// ---------------------------------------------------------------- the deckhouse (R, and behind the end card)
const DH_OUT = (g) => { D.rect(g, -12, 0, 24, 4.4); D.rect(g, -12, 4.3, 24, 0.9); D.rect(g, -7.6, 5.1, 15.2, 2.9);
  for (const x of [-10.8, 8.4]) { D.rect(g, x, 5.0, 0.18, 3.4); D.rect(g, x + 2.2, 5.0, 0.18, 3.4); D.poly(g, [[x - 0.2, 6.0], [x + 2.6, 6.0], [x + 2.2, 7.1], [x + 0.2, 7.1]]); }
  for (const fx of [-3.2, 2.4]) D.poly(g, [[fx - 0.9, 7.9], [fx + 0.9, 7.9], [fx + 1.2, 11.6], [fx - 0.6, 11.6]]); };
const deckhousePts = P2.fromDrawing(DH_OUT, { w: 24.4, h: 11.8, name: 'deckshaus' });
const deckhousePaint = (P) => { P.gradient('#f4ecdc', C.sup, 0.5); P.felt(0.5);
  P.layer((g) => { for (let y = 0.5; y < 4.2; y += 0.5) g.fillRect(-12, y, 24, 0.03); }, C.supD, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { for (const x of [-9.5, -5.8, 4.8, 8.6]) { g.beginPath(); g.arc(x, 2.6, 0.45, 0, 7); g.fill(); } }, '#a89a7a', { lip: 0.5, shadow: 0.8 });
  P.layer((g) => { for (const x of [-9.5, -5.8, 4.8, 8.6]) { g.beginPath(); g.arc(x, 2.6, 0.33, 0, 7); g.fill(); } }, '#4a5a68', { lip: 0.4, shadow: 0.6 });
  P.layer((g) => { for (const x of [-2.2, 1.8]) D.rect(g, x - 0.75, 0, 1.5, 3.0, 0.3); }, C.woodD, { lip: 0.6, shadow: 1 });
  P.layer((g) => { for (const x of [-2.2, 1.8]) { g.beginPath(); g.arc(x, 2.3, 0.28, 0, 7); g.fill(); } }, '#6a8090', { lip: 0.3 });
  P.layer((g) => { g.fillRect(-12, 4.3, 24, 0.22); for (let x = -11.8; x < 12; x += 1.0) g.fillRect(x, 4.3, 0.1, 0.9); g.fillRect(-12, 5.0, 24, 0.12); }, C.woodL, { lip: 0.5, shadow: 0.8 });
  P.layer((g) => { g.fillRect(-7.6, 5.1, 15.2, 2.9); }, '#f2eadc', { lip: 0.6, shadow: 1 });
  P.layer((g) => { for (let x = -7.0; x < 7.2; x += 1.1) g.fillRect(x, 6.0, 0.6, 0.9); }, '#3e4a56', { lip: 0.3, shadow: 0.5 });
  P.layer((g) => { for (const x of [-10.8, 8.4]) { g.fillRect(x, 5.0, 0.18, 3.4); g.fillRect(x + 2.2, 5.0, 0.18, 3.4); } }, '#6a6a70', { lip: 0.3 });
  P.layer((g) => { for (const x of [-10.8, 8.4]) D.poly(g, [[x - 0.2, 6.0], [x + 2.6, 6.0], [x + 2.2, 7.1], [x + 0.2, 7.1]]); }, C.foam, { lip: 0.7, shadow: 1 });
  P.layer((g) => { for (const x of [-10.8, 8.4]) g.fillRect(x, 6.15, 2.4, 0.12); }, C.boot, { lip: 0.2 });
  P.layer((g) => { for (const fx of [-3.2, 2.4]) D.poly(g, [[fx - 0.9, 7.9], [fx + 0.9, 7.9], [fx + 1.2, 11.6], [fx - 0.6, 11.6]]); }, C.funnel, { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (const fx of [-3.2, 2.4]) D.poly(g, [[fx - 0.68, 10.4], [fx + 1.1, 10.4], [fx + 1.2, 11.6], [fx - 0.6, 11.6]]); }, C.black, { lip: 0.5 });
  P.layer((g) => { for (const fx of [-3.2, 2.4]) D.poly(g, [[fx - 0.8, 9.3], [fx + 1.0, 9.3], [fx + 1.04, 9.65], [fx - 0.78, 9.65]]); }, C.boot, { lip: 0.3 });
  P.innerShade('#5a4020', { alpha: 0.22, blurPx: 10 }); };
flatCard(deckhousePts, deckhousePaint, R.x, R.z - 4.6, { res: 0.9 });
flatCard(deckhousePts, deckhousePaint, E.x, E.z - 6.5, { res: 0.7 });
dress(buoyPts, buoyPaint, R.x - 7.4, R.z - 3.2);
dress(buoyPts, buoyPaint, R.x + 6.6, R.z - 3.0, { yaw: -0.04 });
dress(ventPts, ventPaint, R.x + 8.2, R.z - 1.8, { yaw: -0.05 });
dress(ventPts, ventPaint, R.x - 8.6, R.z - 1.6);
dress(benchPts, benchPaint, R.x + 4.6, R.z - 2.6, { yaw: -0.02 });
dress(ropePts, ropePaint, R.x - 5.2, R.z + 4.0);
dress(buoyPts, buoyPaint, E.x - 7.4, E.z - 4.6);
dress(ventPts, ventPaint, E.x + 7.6, E.z - 4.2, { yaw: -0.05 });

// ---------------------------------------------------------------- the stadium (U): stands with the crowd, the tower, a goal
const ST_OUT = (g) => { D.rect(g, -13, 0, 26, 6.4); D.poly(g, [[-13, 6.3], [13, 6.3], [12, 7.0], [-12, 7.0]]); D.rect(g, -0.9, 6.9, 1.8, 5.2); D.poly(g, [[-1.1, 12.0], [1.1, 12.0], [0.6, 12.9], [-0.6, 12.9]]); };
const standPts = P2.fromDrawing(ST_OUT, { w: 26.4, h: 13.1, name: 'tribuene' });
const standPaint = (P) => { P.gradient('#e8e0cc', '#cfc4aa', 0.5); P.felt(0.5);
  P.layer((g) => { g.fillRect(-13, 0, 26, 1.1); }, '#b8ae96', { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { for (const y of [2.3, 3.6, 4.9]) g.fillRect(-13, y, 26, 0.12); }, '#a89e86', { lip: 0.4, shadow: 0.6 });
  const crowd = ['#6fb0dc', '#f2ece0', '#6fb0dc', '#d8a640', '#f2ece0', '#b8392c', '#6fb0dc', '#4a5a7a'];
  for (const [y0, dx] of [[1.25, 0], [2.55, 0.25], [3.85, 0.1], [5.15, 0.3]]) {
    P.layer((g) => { let k = 0; for (let x = -12.7 + dx; x < 12.7; x += 0.5, k++) { if (k % 3 === 1) continue; g.fillRect(x - 0.16, y0, 0.32, 0.5); } }, crowd[((y0 * 3) | 0) % 8], { lip: 0.3, shadow: 0.4 });
    P.layer((g) => { let k = 0; for (let x = -12.7 + dx; x < 12.7; x += 0.5, k++) { if (k % 3 !== 1) continue; g.fillRect(x - 0.16, y0, 0.32, 0.5); } }, crowd[(((y0 * 3) | 0) + 3) % 8], { lip: 0.3, shadow: 0.4 });
    P.layer((g) => { for (let x = -12.7 + dx; x < 12.7; x += 0.5) { g.beginPath(); g.arc(x, y0 + 0.68, 0.17, 0, 7); g.fill(); } }, C.skin, { lip: 0.3, shadow: 0.4 });
  }
  P.layer((g) => { D.poly(g, [[-13, 6.3], [13, 6.3], [12, 7.0], [-12, 7.0]]); }, '#8a8270', { lip: 0.6, shadow: 1 });
  P.layer((g) => { g.fillRect(-0.9, 6.9, 1.8, 5.2); D.poly(g, [[-1.1, 12.0], [1.1, 12.0], [0.6, 12.9], [-0.6, 12.9]]); }, '#f4f0e6', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (const x of [-0.6, -0.2, 0.2, 0.6]) g.fillRect(x - 0.05, 7.2, 0.1, 4.6); }, '#c8c0ae', { lip: 0.3 });
  P.innerShade('#5a4020', { alpha: 0.22, blurPx: 10 }); };
flatCard(standPts, standPaint, U.x, U.z - 5.6, { res: 0.8 });
const goalPts = P2.fromDrawing((g) => { D.rect(g, -3.0, 0, 0.22, 2.6); D.rect(g, 2.78, 0, 0.22, 2.6); D.rect(g, -3.0, 2.4, 6.0, 0.22); D.rect(g, -2.8, 0, 5.6, 2.4); }, { w: 6.2, h: 2.8, name: 'tor' });
const goalPaint = (P) => { plain('#dfe6e2')(P); P.layer((g) => { g.lineWidth = 0.04; g.strokeStyle = '#9aa6a2'; for (let x = -2.8; x < 2.8; x += 0.3) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 2.4); g.stroke(); } for (let y = 0.2; y < 2.4; y += 0.3) { g.beginPath(); g.moveTo(-2.8, y); g.lineTo(2.8, y); g.stroke(); } }, '#9aa6a2', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.fillRect(-3.0, 0, 0.22, 2.6); g.fillRect(2.78, 0, 0.22, 2.6); g.fillRect(-3.0, 2.4, 6.0, 0.22); }, '#f6f4ee', { lip: 0.8, shadow: 1 }); };
dress(goalPts, goalPaint, U.x - 7.4, U.z - 2.8, { yaw: 0.04 });

// ---------------------------------------------------------------- the map room (M): plaster wall with round windows
const roomPts = P2.fromDrawing((g) => { D.rect(g, -7, 0, 14, 8.6); }, { w: 14.2, h: 8.7, name: 'zimmer' });
flatCard(roomPts, (P) => { plain(C.plaster)(P); P.felt(0.5);
  P.layer((g) => { g.fillRect(-7, 0, 14, 1.0); }, '#b89a74', { lip: 0.6 });
  P.layer((g) => { for (const x of [-5.2, 5.2]) { g.beginPath(); g.arc(x, 5.4, 1.1, 0, 7); g.fill(); } }, '#9a7a54', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (const x of [-5.2, 5.2]) { g.beginPath(); g.arc(x, 5.4, 0.85, 0, 7); g.fill(); } }, '#cfe0e8', { lip: 0.6 }); }, M.x, M.z - 4.6, { res: 0.9 });
dress(bushPtsOf(), (P) => { P.gradient('#6a8a4c', '#4f6a3a', 0.3); P.felt(0.5); P.marks('leaf', { color: '#8aa868', alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade('#2a3a1a', { alpha: 0.35, blurPx: 8 }); }, M.x - 7.5, M.z - 2.6, { yaw: 0.1 });
dress(cratePts, cratePaint, M.x + 7.2, M.z - 2.4, { yaw: -0.06 });
function bushPtsOf() { return P2.fromDrawing((g) => { D.ell(g, -0.6, 1.0, 1.0, 1.0); D.ell(g, 0.6, 1.1, 1.05, 1.1); D.ell(g, 0, 1.6, 1.0, 0.95); D.rect(g, -1.4, 0, 2.8, 1.0); }, { w: 3.4, h: 2.8, name: 'pflanze' }); }

// the big map (parchment on a stick): Europe top right, South America bottom left, the dashed route of the ship to Uruguay
const MAP_W = 6.2, MAP_H = 7.4, MAP_POST = 0.4;
const EUROPA = [[0.55, 7.62], [2.92, 7.62], [2.92, 5.75], [2.55, 5.6], [2.25, 5.95], [1.95, 5.6], [1.7, 5.9], [1.35, 5.75], [1.05, 5.3], [0.6, 5.35], [0.5, 5.8], [0.8, 6.1], [0.6, 6.5], [0.75, 7.0], [0.45, 7.25]];
const AFRIKA = [[0.7, 5.05], [1.5, 5.15], [2.92, 5.25], [2.92, 1.6], [2.5, 1.2], [2.15, 2.0], [1.75, 3.0], [1.35, 3.6], [0.9, 4.0], [0.55, 4.5]];
const SUED = [[-2.35, 4.0], [-1.5, 3.95], [-0.65, 3.45], [-0.48, 2.85], [-0.95, 2.1], [-1.3, 1.55], [-1.55, 0.95], [-1.85, 0.62], [-2.05, 1.2], [-2.2, 2.1], [-2.55, 2.9], [-2.6, 3.5]];
const NORD = [[-2.92, 7.62], [-1.05, 7.62], [-0.9, 7.0], [-1.45, 6.4], [-1.9, 5.85], [-2.3, 5.4], [-2.92, 5.25]];
const URU = [-1.1, 1.85], GENUA = [1.62, 5.68];
const ROUTE = [GENUA, [1.3, 5.45], [0.85, 5.15], [0.4, 4.8], [0.2, 4.2], [0.05, 3.5], [-0.2, 2.75], [-0.55, 2.2], [-0.85, 1.95], URU];
const mapPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, MAP_POST + 0.2); D.rect(g, -MAP_W / 2, MAP_POST, MAP_W, MAP_H, 0.04); }, { w: MAP_W + 0.2, h: MAP_POST + MAP_H + 0.1, name: 'karte' });
const mapPaint = (P) => { plain('#8a6440')(P); const x0 = -MAP_W / 2 + 0.18, y0 = MAP_POST + 0.18, w = MAP_W - 0.36, h = MAP_H - 0.36;
  P.layer((g) => { g.fillRect(-MAP_W / 2, MAP_POST, MAP_W, MAP_H); }, C.parch, { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(x0, y0, w, h); }, '#9cc0cc', { lip: 0.4, shadow: 0.4 });
  P.layer((g) => { g.strokeStyle = '#7aa4b4'; g.lineWidth = 0.05; for (const [x, y] of [[-0.6, 5.6], [0.9, 2.2], [-1.7, 4.6], [1.4, 0.9], [-0.2, 1.2], [-2.6, 1.1]]) { g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 0.15, y + 0.1, x + 0.3, y); g.quadraticCurveTo(x + 0.45, y - 0.1, x + 0.6, y); g.stroke(); } }, '#7aa4b4', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.save(); g.beginPath(); g.rect(x0, y0, w, h); g.clip(); for (const poly of [EUROPA, AFRIKA, NORD]) D.poly(g, poly); g.restore(); }, '#d6c890', { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { D.poly(g, SUED); }, '#c4c890', { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { D.poly(g, [[-1.32, 1.6], [-0.92, 1.72], [-0.82, 2.05], [-1.12, 2.22], [-1.4, 2.0]]); }, '#9ab070', { lip: 0.4, shadow: 0.5 });   // Uruguay, a small green patch
  // the route: a dashed line with a tiny steamer
  P.layer((g) => { g.lineWidth = 0.09; g.setLineDash([0.18, 0.13]); g.lineCap = 'round'; g.beginPath(); ROUTE.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); }, '#a8322c', { lip: 0.3, shadow: 0.5 });
  P.layer((g) => { const [sx, sy] = [0.16, 3.95]; D.poly(g, [[sx - 0.34, sy], [sx + 0.38, sy], [sx + 0.28, sy - 0.18], [sx - 0.26, sy - 0.18]]); g.fillRect(sx - 0.18, sy, 0.38, 0.16); }, C.hull, { lip: 0.4, shadow: 0.5 });
  P.layer((g) => { const [sx, sy] = [0.16, 3.95]; g.fillRect(sx - 0.06, sy + 0.14, 0.12, 0.2); }, C.funnel, { lip: 0.2 });
  P.layer((g) => { for (const [x, y] of [GENUA, URU]) { g.beginPath(); g.arc(x, y, 0.13, 0, 7); g.fill(); } }, C.red, { lip: 0.4, shadow: 0.5 });
  textAt(P, 'Europa', 1.95, 6.75, { size: 0.36, col: C.sepia, maxW: 1.6 });
  textAt(P, 'Südamerika', -1.55, 3.05, { size: 0.3, col: C.sepia, maxW: 1.6 });
  textAt(P, 'Atlantik', -0.85, 5.15, { size: 0.3, col: '#3a6a7a', maxW: 1.5, weight: 'italic bold' });
  P.layer((g) => { g.lineWidth = 0.05; g.strokeRect(-MAP_W / 2 + 0.1, MAP_POST + 0.1, MAP_W - 0.2, MAP_H - 0.2); }, C.sepia, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { const cx = 2.4, cy = 1.0; D.poly(g, [[cx, cy + 0.42], [cx + 0.1, cy], [cx, cy - 0.42], [cx - 0.1, cy]]); D.poly(g, [[cx + 0.42, cy], [cx, cy + 0.1], [cx - 0.42, cy], [cx, cy - 0.1]]); }, C.sepia, { lip: 0.2 }); };

// ---------------------------------------------------------------- one-off props for the staged cast
// the plane (a 1930 two-wing plane on a stick) and the red X in front of it
const PL = 4.6;
const planePts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, PL + 0.9);
  D.poly(g, [[-2.6, PL + 0.95], [1.6, PL + 0.75], [2.2, PL + 0.95], [2.2, PL + 1.45], [1.6, PL + 1.6], [-2.2, PL + 1.35], [-2.75, PL + 2.1], [-3.0, PL + 2.1], [-2.85, PL + 1.2]]);
  D.rect(g, -1.4, PL + 1.85, 3.0, 0.24, 0.1); D.rect(g, -1.5, PL + 0.62, 3.2, 0.24, 0.1); D.rect(g, -0.6, PL + 0.85, 0.1, 1.0); D.rect(g, 1.0, PL + 0.85, 0.1, 1.0);
  D.rect(g, 2.2, PL + 0.35, 0.16, 1.9, 0.06); D.ell(g, 0.4, PL + 0.25, 0.25, 0.25); D.rect(g, 0.32, PL + 0.25, 0.16, 0.55); },
  { w: 6.0, h: PL + 2.4, name: 'flugzeug' });
const planePaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { D.poly(g, [[-2.6, PL + 0.95], [1.6, PL + 0.75], [2.2, PL + 0.95], [2.2, PL + 1.45], [1.6, PL + 1.6], [-2.2, PL + 1.35], [-2.75, PL + 2.1], [-3.0, PL + 2.1], [-2.85, PL + 1.2]]); }, '#d8c49a', { lip: 0.8, shadow: 1 });
  P.layer((g) => { D.poly(g, [[-2.75, PL + 2.1], [-3.0, PL + 2.1], [-2.85, PL + 1.2], [-2.45, PL + 1.3]]); g.fillRect(1.6, PL + 0.8, 0.6, 0.75); }, C.red, { lip: 0.5 });
  P.layer((g) => { g.fillRect(-1.4, PL + 1.85, 3.0, 0.24); g.fillRect(-1.5, PL + 0.62, 3.2, 0.24); }, C.red, { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { g.fillRect(-0.6, PL + 0.85, 0.1, 1.0); g.fillRect(1.0, PL + 0.85, 0.1, 1.0); g.fillRect(2.2, PL + 0.35, 0.16, 1.9); }, C.woodD, { lip: 0.3 });
  P.layer((g) => { g.beginPath(); g.arc(0.4, PL + 0.25, 0.25, 0, 7); g.fill(); }, '#2a2420', { lip: 0.4 });
  P.layer((g) => { g.beginPath(); g.arc(0.6, PL + 1.35, 0.2, 0, 7); g.fill(); }, '#4a5a68', { lip: 0.3 }); };
const xPts = (lift, s) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + s); g.save(); g.translate(0, lift + s); for (const a of [0.78, -0.78]) { g.save(); g.rotate(a); D.rect(g, -s * 1.3, -0.24, s * 2.6, 0.48, 0.2); g.restore(); } g.restore(); }, { w: 2 * s * 1.1 + 0.4, h: lift + 2 * s + 0.4, name: 'rotes x' });
const xPaint = (lift, s) => (P) => { plain('#7a5a36')(P); P.layer((g) => { g.save(); g.translate(0, lift + s); for (const a of [0.78, -0.78]) { g.save(); g.rotate(a); D.rect(g, -s * 1.3, -0.24, s * 2.6, 0.48, 0.2); g.restore(); } g.restore(); }, '#c8302a', { lip: 1, shadow: 1 }); };
// the football pitch placard, crossed out ("no pitch on a ship")
const FW = 3.2, FH = 2.1, FL = 3.6;
const feldPts = P2.fromDrawing((g) => { D.rect(g, -0.09, 0, 0.18, FL + 0.2); D.rect(g, -FW / 2, FL, FW, FH, 0.1); }, { w: FW + 0.3, h: FL + FH + 0.2, name: 'fussballplatz' });
const feldPaint = (P) => { plain('#8a6440')(P);
  P.layer((g) => { g.fillRect(-FW / 2 + 0.08, FL + 0.08, FW - 0.16, FH - 0.16); }, C.grass, { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let k = 0; k < 5; k += 2) g.fillRect(-FW / 2 + 0.1 + k * (FW - 0.2) / 6, FL + 0.1, (FW - 0.2) / 6, FH - 0.2); }, C.grassL, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.lineWidth = 0.07; g.strokeStyle = '#f6f4ee'; g.strokeRect(-FW / 2 + 0.25, FL + 0.25, FW - 0.5, FH - 0.5); g.beginPath(); g.moveTo(0, FL + 0.25); g.lineTo(0, FL + FH - 0.25); g.stroke(); g.beginPath(); g.arc(0, FL + FH / 2, 0.38, 0, 7); g.stroke(); g.strokeRect(-FW / 2 + 0.25, FL + FH / 2 - 0.45, 0.4, 0.9); g.strokeRect(FW / 2 - 0.65, FL + FH / 2 - 0.45, 0.4, 0.9); }, '#f6f4ee', { lip: 0.3 });
  P.layer((g) => { g.save(); g.translate(0, FL + FH / 2); for (const a of [0.55, -0.55]) { g.save(); g.rotate(a); D.rect(g, -1.75, -0.17, 3.5, 0.34, 0.12); g.restore(); } g.restore(); }, '#c8302a', { lip: 0.9, shadow: 1 }); };
// the suitcase: the body (front), and its lid (a card behind that rises like an opening lid: red lining inside)
const CW = 2.8, CB = 1.35, CL = 2.75;
const caseBodyPts = P2.fromDrawing((g) => { D.rect(g, -CW / 2, 0, CW, CB, 0.14); D.rect(g, -0.45, CB - 0.05, 0.9, 0.3, 0.1); }, { w: CW + 0.1, h: CB + 0.3, name: 'koffer' });
const caseBodyPaint = (P) => { P.gradient(C.case, C.caseD, 0.5); P.felt(0.5);
  P.layer((g) => { g.fillRect(-CW / 2 + 0.4, 0, 0.18, CB); g.fillRect(CW / 2 - 0.58, 0, 0.18, CB); }, C.caseD, { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { g.fillRect(-CW / 2 + 0.38, CB - 0.38, 0.22, 0.2); g.fillRect(CW / 2 - 0.6, CB - 0.38, 0.22, 0.2); g.fillRect(-0.15, CB - 0.3, 0.3, 0.2); }, C.gold, { lip: 0.4 });
  P.layer((g) => { g.fillRect(-CW / 2, CB - 0.12, CW, 0.12); }, C.caseD, { lip: 0.3 }); };
const caseLidPts = P2.fromDrawing((g) => { D.rect(g, -CW / 2 + 0.05, 0, CW - 0.1, CL, 0.14); }, { w: CW, h: CL + 0.05, name: 'kofferdeckel' });
const caseLidPaint = (P) => { P.gradient(C.case, C.caseD, 0.5); P.felt(0.5);
  P.layer((g) => { D.rect(g, -CW / 2 + 0.2, CB - 0.1, CW - 0.4, CL - CB - 0.06, 0.1); }, C.lining, { lip: 0.6, shadow: 1 });
  P.layer((g) => { for (let x = -CW / 2 + 0.45; x < CW / 2 - 0.3; x += 0.4) g.fillRect(x, CB, 0.05, CL - CB - 0.3); }, '#86261f', { lip: 0, shadow: 0, shade: 0 }); };
// the trophy on a stick (the stick hides behind the suitcase or the table)
const trophyPts = (lift, s) => P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, lift + 0.2); trophyDraw(g, (c) => c, 0, lift, s); }, { w: 1.5 * s + 0.3, h: lift + 2.55 * s, name: 'pokal' });
const trophyPaint = (lift, s) => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.save(); trophyDraw(g, () => '#000', 0, lift, s); g.restore(); }, C.gold, { lip: 0.9, shadow: 1 });
  P.draw((g) => { trophyDraw(g, (c) => c, 0, lift, s); });
  P.innerShade('#5a3a10', { alpha: 0.25, blurPx: 6 }); };
// a small table with a cloth (the trophy stands on it)
const tablePts = P2.fromDrawing((g) => { D.rect(g, -1.2, 0, 0.2, 1.4); D.rect(g, 1.0, 0, 0.2, 1.4); D.poly(g, [[-1.5, 1.55], [1.5, 1.55], [1.4, 0.95], [-1.4, 0.95]]); }, { w: 3.2, h: 1.65, name: 'tisch' });
const tablePaint = (P) => { plain(C.wood)(P); P.layer((g) => { D.poly(g, [[-1.5, 1.55], [1.5, 1.55], [1.4, 0.95], [-1.4, 0.95]]); }, C.white, { lip: 0.8, shadow: 1 }); P.layer((g) => { for (let x = -1.3; x < 1.4; x += 0.35) g.fillRect(x, 1.0, 0.16, 0.12); }, C.uru, { lip: 0.2 }); };
// the flag of Uruguay on a pole: nine stripes (white first), a white corner with the yellow sun
const UW = 2.7, UH = 1.8, UL = 5.4;
const uruFlagPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, UL + UH + 0.3); D.ell(g, 0, UL + UH + 0.35, 0.18, 0.18); D.rect(g, 0.08, UL, UW, UH); }, { w: 2 * UW + 0.6, h: UL + UH + 0.6, name: 'flagge uruguay' });
const uruFlagPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.fillRect(0.08, UL, UW, UH); }, '#f6f4ee', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let k = 1; k < 9; k += 2) g.fillRect(0.08 + (k < 5 ? UW * 0.42 : 0), UL + UH - (k + 1) * UH / 9, UW - (k < 5 ? UW * 0.42 : 0), UH / 9); }, '#2f5fae', { lip: 0.2 });
  P.layer((g) => { const cx = 0.08 + UW * 0.21, cy = UL + UH - UH * 5 / 18; for (let k = 0; k < 16; k++) { const a = k * Math.PI / 8, r0 = 0.24, r1 = k % 2 ? 0.4 : 0.46; g.beginPath(); g.moveTo(cx + Math.cos(a - 0.12) * r0, cy + Math.sin(a - 0.12) * r0); g.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); g.lineTo(cx + Math.cos(a + 0.12) * r0, cy + Math.sin(a + 0.12) * r0); g.fill(); } g.beginPath(); g.arc(cx, cy, 0.25, 0, 7); g.fill(); }, '#f0c030', { lip: 0.3 });
  P.layer((g) => { g.beginPath(); g.arc(0, UL + UH + 0.35, 0.18, 0, 7); g.fill(); }, C.gold, { lip: 0.4 }); };
// the podcast logo on a stick
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const logoPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); };

// ---------------------------------------------------------------- the staged cast, scene by scene
// hook (sea deck): a footballer with the leather ball, the sea behind the rail; "Weltmeisterschaft" -> "Erste WM", "Wochen" -> "2 Wochen"
const H_plHook = stand(player('fra', 'open'), S.x - 0.9, S.z + 1.8, 0.03);
const H_ballHook = ball(S.x + 0.7, S.z + 2.3);
const H_wm = sign(['Erste WM'], { w: 2.8, h: 1.0, post: 5.0, size: 0.58, accent: C.gold }, S.x - 1.4, S.z + 0.6, 0.03);
const H_2w = sign(['2 Wochen'], { w: 2.8, h: 1.0, post: 2.6, size: 0.58, accent: C.sea }, S.x + 2.0, S.z + 0.9, -0.03);
// karte (map): "neunzehnhundertdreissig" -> "1930", "Uruguay" -> an arrow sign at the green patch
const H_map = piece(mapPts, mapPaint, M.x, M.z - 1.0, 0.0, { res: 1.3 });
const H_1930 = sign(['1930'], { w: 2.4, h: 1.05, post: 0.35, size: 0.72, col: '#f6efe0', accent: C.red }, M.x - 0.2, M.z + 1.2, 0.0);
const H_uru = arrow('Uruguay', -1, { w: 3.0, h: 0.95, post: 1.55, size: 0.56, accent: C.uru }, M.x + 0.75, M.z - 0.55, 0.0);
// flug (open sea): "Flugzeuge" -> the plane on a stick, "gibt (es noch nicht)" -> a red X
const H_plane = piece(planePts, planePaint, F.x - 0.6, F.z + 0.4, 0.03, { res: 1.2 });
const H_x = piece(xPts(5.0, 1.15), xPaint(5.0, 1.15), F.x - 0.5, F.z + 1.2, 0.0, { res: 1.3 });
// dampfer (harbour): three players with their country's flag before the big ship; "Conte" -> the name board
const H_plF = stand(player('fra', 'flag'), HB.x - 2.8, HB.z + 2.2, 0.04);
const H_plB = stand(player('bel', 'flag'), HB.x - 0.3, HB.z + 2.6, 0.0);
const H_plR = stand(player('rou', 'flag'), HB.x + 2.2, HB.z + 2.2, -0.04);
const LAB = { w: 2.3, h: 0.8, post: 0.3, size: 0.46, col: '#f6efe0' };
const H_labF = sign(['Frankreich'], { ...LAB }, HB.x - 2.8, HB.z + 3.0, 0.03);
const H_labB = sign(['Belgien'], { ...LAB }, HB.x - 0.3, HB.z + 3.4, 0.0);
const H_labR = sign(['Rumänien'], { ...LAB }, HB.x + 2.2, HB.z + 3.0, -0.03);
const H_conte = sign(['Conte Verde'], { w: 3.8, h: 1.1, post: 5.2, size: 0.62, accent: C.boot }, HB.x + 1.2, HB.z - 2.4, 0.0);
// platz (sea deck): a player alone with his ball; "Fussballplatz" -> the crossed-out pitch
const H_plPlatz = stand(player('bel', 'open', { mouth: 'o' }), S.x - 1.6, S.z + 1.0, 0.03);
const H_ballPlatz = ball(S.x - 0.3, S.z + 1.5);
const H_feld = piece(feldPts, feldPaint, S.x + 1.9, S.z + 0.4, -0.03, { res: 1.3 });
// stuehle (sea deck): two players run along the deck; "Stuehle" -> three deck chairs, they jump over them
const CHX = [-0.9, 0.9, 2.5];
const H_chairs = CHX.map((x, i) => piece(chairPts, chairPaint, S.x + x, S.z + 0.9, 0.02 * (i - 1), { res: 1.2 }));
const H_run1 = stand(player('fra', 'run'), S.x - 1.9, S.z + 0.35, 0.02);
const H_run2 = stand(player('rou', 'run'), S.x - 2.6, S.z - 0.5, 0.02);
// rimet (deckhouse deck): Jules Rimet with his suitcase; "Rimet" -> his name board
const H_rimet1 = stand(rimet('case'), R.x + 0.6, R.z + 2.0, 0.02);
const H_nameR = sign(['Jules Rimet', 'FIFA-Chef'], { w: 3.2, h: 1.6, post: 3.4, size: 0.54, sizes: [0.56, 0.42], accent: C.gold }, R.x - 1.6, R.z + 1.0, 0.03);
// koffer: the suitcase on the deck; "Koffer" -> the lid opens, "Pokal" -> the trophy rises
const H_rimet2 = stand(rimet('open'), R.x - 1.5, R.z + 1.8, 0.03);
const H_caseBody = piece(caseBodyPts, caseBodyPaint, R.x + 1.4, R.z + 2.6, 0.0, { res: 1.6 });
const H_caseLid = piece(caseLidPts, caseLidPaint, R.x + 1.4, R.z + 1.9, 0.0, { res: 1.6 });
const H_cupK = piece(trophyPts(0.5, 1.15), trophyPaint(0.5, 1.15), R.x + 1.4, R.z + 2.25, 0.0, { res: 2.0 });
// pokal: three players around the trophy on a table; "Wochen" -> "2 Wochen", "Pokal" -> "!"
const H_table = piece(tablePts, tablePaint, R.x + 0.7, R.z + 2.6, 0.0, { res: 1.4 });
const H_cupP = piece(trophyPts(1.3, 1.0), trophyPaint(1.3, 1.0), R.x + 0.7, R.z + 2.3, 0.0, { res: 2.0 });
const H_pl1 = stand(player('fra', 'up', { mouth: 'o' }), R.x - 2.4, R.z + 2.4, 0.04);
const H_pl2 = stand(player('bel', 'up', { mouth: 'o' }), R.x - 0.9, R.z + 0.9, 0.02, { scale: 0.92 });
const H_pl3 = stand(player('rou', 'up', { mouth: 'o' }), R.x + 2.4, R.z + 2.2, -0.04);
const H_2wP = sign(['2 Wochen'], { w: 2.8, h: 1.0, post: 5.6, size: 0.58, accent: C.sea }, R.x + 1.4, R.z + 0.2, -0.02);
const H_oh = disc('!', 0.7, 4.6, '#b8392c', R.x - 0.5, R.z + 0.6, 0.03);
// sieg (stadium): the Uruguay captain lifts the trophy, two team mates cheer; "Ende" -> the flag of Uruguay, "Uruguay" -> its sign
const H_uruPl = stand(player('uru', 'cup'), U.x - 0.6, U.z + 2.2, 0.02, { h: 6 });
const H_mate1 = stand(player('uru', 'up', { hair: '#5a3a22' }), U.x - 2.8, U.z + 1.4, 0.05, { scale: 0.9 });
const H_mate2 = stand(player('uru', 'up'), U.x + 1.9, U.z + 1.2, -0.04, { scale: 0.9 });
const H_flag = piece(uruFlagPts, uruFlagPaint, U.x - 3.3, U.z - 1.4, 0.03, { res: 1.3 });
const H_uruSign = sign(['Uruguay'], { w: 2.8, h: 1.0, post: 0.35, size: 0.64, col: '#f6efe0', accent: C.uru }, U.x - 0.3, U.z + 4.0, 0.0);
// frage (sea deck): a player at the rail looks out to sea; "Reise" -> "?"
const H_plFrage = stand(player('rou', 'down'), S.x - 1.0, S.z + 0.2, 0.03);
const H_chairF = piece(chairPts, chairPaint, S.x + 1.0, S.z + 0.8, -0.04, { res: 1.2 });
const H_frage = disc('?', 0.85, 3.9, '#1f4f7a', S.x + 1.5, S.z - 0.6, -0.03, { res: 1.4 });
// cta (end card): a player with the ball and the "Fussball" sign; the podcast logo, "Link in der Bio"
const H_plZ = stand(player('fra', 'ball'), E.x - 2.0, E.z + 1.8, 0.03);
const H_nameZ = sign(['Fußball'], { w: 2.8, h: 1.05, post: 4.7, size: 0.62, accent: C.grass }, E.x - 2.0, E.z + 1.2, 0.0);
const H_cupZ = piece(trophyPts(0.0, 1.0), trophyPaint(0.0, 1.0), E.x + 2.2, E.z + 1.6, -0.03, { res: 2.0 });
const H_logo = piece(logoPts, logoPaint, E.x + 0.4, E.z - 1.8, 0.0, { res: 2.2 });
const H_bio = sign(['Link in der Bio'], { w: 5.0, h: 1.25, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.blue }, E.x - 0.3, E.z + 4.4, 0.0);

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 34, wind: [0.4, 0.2] });
life.motes({ count: 40, colors: ['#f6eedc', '#e2d6bc'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
life.flock({ size: 3, every: 9, cross: 6, height: 2.6, colors: ['#f6f1e6', '#e9e2d4'] });
life.puffs({ at: [[R.x - 2.9, 11.9, R.z - 4.5], [R.x + 2.7, 11.9, R.z - 4.5], [HB.x - 2.1, 12.0, HB.z - 5.3], [HB.x + 2.3, 12.0, HB.z - 5.3]], perEmitter: 3, rise: 0.4, size: [0.25, 0.55] });
const LIFE0 = new THREE.Vector3(S.x, 0, S.z + 1);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_plHook, H_ballHook];
H.cue(0.05, () => {
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  for (const h of FIRST) H.fold(h, true, 0.3);
});
// [handle, cue (film time, null = stands from the pre-roll), visible from, visible until]
const pre = (h, id, until = id) => [h, S0(id) - 0.6, S0(id), S1(until)];        // stands silently when the shot opens
const pop = (h, id, key, lead = LEAD, until = id) => [h, Math.max(S0(id) + 0.06, V(id, key, lead)), 0, S1(until)];   // pops on its word (paper sound), never before the cut
const quiet = (e) => { e.quiet = true; return e; };                               // rises on its word without a paper sound
const STAGED = [
  // enno 05.12.: not everything pops. Figures and setting already stand at the cut; only what the voice newly brings in pops on its word.
  [H_plHook, null, 0, S1('hook')], [H_ballHook, null, 0, S1('hook')], pop(H_wm, 'hook', 'wm'), pop(H_2w, 'hook', 'wochen'),
  pre(H_map, 'karte'), pop(H_1930, 'karte', 'jahr'), pop(H_uru, 'karte', 'uruguay'),
  pop(H_plane, 'flug', 'flugzeug', 0), pop(H_x, 'flug', 'gibt'),
  pre(H_plF, 'dampfer'), pre(H_plB, 'dampfer'), pre(H_plR, 'dampfer'), pre(H_labF, 'dampfer'), pre(H_labB, 'dampfer'), pre(H_labR, 'dampfer'), pop(H_conte, 'dampfer', 'conte'),
  pre(H_plPlatz, 'platz'), pre(H_ballPlatz, 'platz'), pop(H_feld, 'platz', 'platz'),
  pre(H_run1, 'stuehle'), pre(H_run2, 'stuehle'), pop(H_chairs[0], 'stuehle', 'stuehle'), quiet(pop(H_chairs[1], 'stuehle', 'stuehle', 0.04)), quiet(pop(H_chairs[2], 'stuehle', 'stuehle', -0.04)),
  pre(H_rimet1, 'rimet'), pop(H_nameR, 'rimet', 'rimet'),
  pre(H_rimet2, 'koffer'), pre(H_caseBody, 'koffer'), pop(H_caseLid, 'koffer', 'koffer'), pop(H_cupK, 'koffer', 'pokal'),
  pre(H_table, 'pokal'), pre(H_cupP, 'pokal'), pre(H_pl1, 'pokal'), pre(H_pl2, 'pokal'), pre(H_pl3, 'pokal'), pop(H_2wP, 'pokal', 'wochen'), pop(H_oh, 'pokal', 'pokal'),
  pre(H_uruPl, 'sieg'), pre(H_mate1, 'sieg'), pre(H_mate2, 'sieg'), pop(H_flag, 'sieg', 'ende'), pop(H_uruSign, 'sieg', 'uruguay', 0.2),
  ...(SC.frage ? [pre(H_plFrage, 'frage'), pre(H_chairF, 'frage'), pop(H_frage, 'frage', 'reise')] : []),   // the question is optional
  [H_plZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_nameZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_cupZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1],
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
// stuehle: the runners jog on the spot until the chairs are up, then run and clear each chair (a hop over its seat)
const T_CH = V('stuehle', 'stuehle', LEAD) + 0.25;
const runX = (t, lag) => { const u = t - T_CH - lag; return u < 0 ? 0.3 * lin(S0('stuehle'), T_CH, t) : 0.3 + Math.min(4.0, 3.6 * u); };   // jog in from the left from the cut, sprint once the chairs are up
const overChairs = (x) => Math.max(0, ...CHX.map((cx) => { const d = (x - cx) / 0.85; return Math.abs(d) < 1 ? Math.cos(d * Math.PI / 2) * 1.45 : 0; }));
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // hook: the ball bounces up off his knee, again and again
  const bt = (t % 0.62) / 0.62; place(H_ballHook, 0, 0, Math.sin(bt * Math.PI) * 1.3);
  place(H_plHook, 0, 0, bob(t + 0.31, Math.PI / 0.62, 0.05));
  // stuehle
  for (const [h, lag] of [[H_run1, 0], [H_run2, 0.32]]) { const x = runX(t, lag), base = h.base[0] - S.x; place(h, x, 0, (t > T_CH - 0.1 ? overChairs(base + x) : 0) + bob(t + lag, 7.0, 0.08)); }
  // pokal: the three stare, then hop on "Pokal"
  [H_pl1, H_pl2, H_pl3].forEach((h, i) => place(h, 0, 0, hop(t, V('pokal', 'pokal', 0) + 0.35 + i * 0.12, 0.4, 0.3)));
  // sieg: the captain lifts the trophy, the mates jump
  place(H_uruPl, 0, 0, 0.12 * Math.abs(Math.sin(t * 3.0)));
  place(H_mate1, 0, 0, 0.25 * Math.abs(Math.sin(t * 4.2))); place(H_mate2, 0, 0, 0.25 * Math.abs(Math.sin(t * 4.2 + 1.3)));
  // flug: the plane bobs on its stick; koffer: Rimet hops when the trophy is up
  place(H_plane, 0, 0, 0.12 * Math.sin(t * 2.2)); place(H_x, 0, 0, 0.05 * Math.sin(t * 2.2));
  place(H_rimet2, 0, 0, hop(t, V('koffer', 'pokal', 0) + 0.4, 0.45, 0.25));
  place(H_frage, 0, 0, 0.1 * Math.sin(t * 2.4));
  place(H_oh, 0, 0, 0.08 * Math.sin(t * 2.6));
  // cta: the player hops on "Podcast"
  place(H_plZ, 0, 0, hop(t, V('cta', 'podcast', 0.0), 0.45, 0.3));
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',    [S.x + 0.2, 3.2, S.z + 1.6], 0.0, 22, 22.5, 21.5],
  ['karte',   [M.x + 0.0, 3.8, M.z + 0.2], 0.0, 20, 20.5, 19.5],
  ['flug',    [F.x + 0.0, 4.6, F.z + 1.0], 0.02, 18, 24.0, 23.0],
  ['dampfer', [HB.x + 0.0, 3.8, HB.z + 1.8], -0.02, 22, 28.0, 27.0],
  ['platz',   [S.x + 0.2, 3.0, S.z + 1.4], 0.03, 22, 22.0, 21.0],
  ['stuehle', [S.x + 0.0, 1.1, S.z + 0.3], 0.0, 16, 21.4, 20.8],
  ['rimet',   [R.x + 0.0, 3.2, R.z + 1.8], 0.02, 22, 22.0, 21.0],
  ['koffer',  [R.x + 0.0, 2.8, R.z + 2.0], -0.02, 22, 21.0, 20.0],
  ['pokal',   [R.x + 0.0, 3.2, R.z + 1.8], 0.0, 22, 25.5, 24.5],
  ['sieg',    [U.x - 0.3, 3.9, U.z + 1.6], 0.02, 22, 26.0, 25.0],
  ['frage',   [S.x + 0.3, 3.0, S.z + 1.0], -0.03, 22, 21.0, 20.0],
  ['cta',     [E.x + 0.2, 3.6, E.z + 1.0], 0.0, 24, 25.0, 24.0],
];
const SHOT = SHOTS.filter((r) => SC[r[0]]).map(([id, tgt, az, pitch, d0, d1]) => ({ id, tgt, az, pitch, d0, d1, a: S0(id), b: S1(id) }));
const LIFE_AT = { current: LIFE0.clone(), id: 'hook' };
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
  ctx.post.o.focusBand = 0.42; ctx.post.o.maxBlur = 12; ctx.post.apply?.();
});
H.start();
window.__NAMED = { H_plHook, H_ballHook, H_wm, H_2w, H_map, H_1930, H_uru, H_plane, H_x, H_plF, H_plB, H_plR, H_labF, H_labB, H_labR, H_conte,
  H_plPlatz, H_ballPlatz, H_feld, H_chairs, H_run1, H_run2, H_rimet1, H_nameR, H_rimet2, H_caseBody, H_caseLid, H_cupK,
  H_table, H_cupP, H_pl1, H_pl2, H_pl3, H_2wP, H_oh, H_uruPl, H_mate1, H_mate2, H_flag, H_uruSign, H_plFrage, H_chairF, H_frage,
  H_plZ, H_nameZ, H_cupZ, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
