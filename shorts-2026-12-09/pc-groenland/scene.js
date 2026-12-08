// Wie Groenland zu seinem Namen kam - Papercraft-Short 09.12. (key groenland), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-elefant (08.12.). Alle Zeiten kommen aus data/timeline.json
// (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den
// Stichwoertern (Papiergeraeusch nur dort; leise = ohne Geraeusch).
//
// PAPER SPEC
// BRIEF   um 982-985: Erik der Rote (Wikinger: rote Haare, roter Bart, einfacher runder Eisenhelm OHNE Hoerner, blaue Tunika,
//         brauner Umhang) wird aus Island verbannt (Grassoden-Haeuser mit Grasdach, gruene Berge mit Schnee, Kueste, Boot),
//         segelt mit dem Wikingerschiff (rot-weiss gestreiftes Rahsegel, geschwungener Steven, keine Drachen, keine Schilde)
//         nach Westen, findet Groenland: weisses Land, Eisberge, Eisgipfel. Gedankenblasen (Siedler-Familien; Wiesen mit Kuh
//         und Schaf), das gruene Schild "Gruenland", Zuhoerer in Island, die Flotte (25), Ankunft (14) an der Kueste mit
//         Haeusern, "500 Jahre". Keine Flaggen, keine Waffen, keine Toten (verlorene Schiffe gleiten nur hinter die Wellen).
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: die Groenland-Karte mit viel Eis und dem schimmernden Schild.
// STOCK   Karton, Pergament (Karte), Eis-Karton (weiss/eisblau), Grassoden.
// PALETTE Papier #d8d4c6, Meer #6f98aa/#5a8296, Eis #e8eef0/#c4d8e0/#9dbccb, Gras #8fa36a, Grasdach #6f8a4a, Holz #8f6a44,
//         Erik-Blau #33607e, Rot (Haar/Bart/Segel) #c0462a/#b8392c, Helm #8e969c, Gold #d4a940, Gruenland-Gruen #5f8a3e.
// LIGHT   warmes Tageslicht von links (Fill 0,9) in Island, auf See und an der Kueste; 'frost' (kalt, hell) auf dem Eis.
// LENS    fov 26 (kurze Seite), Pitch 20-24, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Meer (Wellenstriche, Eisschollen), Gras + Kiesstrand in Island, Eis/Schnee in Groenland, Wiese an der Kueste.
// MOTION  Welt + Hauptfiguren stehen beim Schnitt schon; nur 1-2 neue Dinge pro Satz poppen auf ihrem Stichwort auf (enno 05.12.);
//         Schiffe wiegen und segeln nach links (Westen), Erik geht zum Boot, Sterne funkeln um "Groenland", Zuhoerer wippen.
// LIFE    Staub im Licht, Wolkenschatten; Schneefall auf dem Eis.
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
  ground: '#d8d4c6', washA: '#cfcabb', washB: '#e4e0d2', ink: '#2e2118', skin: '#ecc8a2', cream: '#f6efe0',
  sea: '#6f98aa', seaD: '#5a8296', seaL: '#9fbecb', seaF: '#4f7688',
  ice: '#e8eef0', iceB: '#c4d8e0', iceD: '#9dbccb', iceDD: '#7fa2b4', snow: '#eef1f0', snowD: '#d6dde0',
  grass: '#8fa36a', grassD: '#71874f', grassL: '#a7b97f', turf: '#6f8a4a', turfD: '#56703a', turfL: '#86a25c', stoneW: '#8a7d62',
  wood: '#8f6a44', woodD: '#5e4430', woodL: '#b48a5c', parch: '#efe2c0', sepia: '#5a3a1e', trunk: '#8a6440',
  erik: '#33607e', erikD: '#26485f', hair: '#c4502c', beard: '#b8441f', helm: '#8e969c', helmD: '#6c747a', cloak: '#7a5232',
  sail: '#b8392c', sailW: '#f2e8d0', gold: '#d4a940', goldL: '#ecc75a', green: '#5f8a3e', greenD: '#476c2c', navy: '#2a4560',
  red: '#b8392c', blue: '#2f5f9a', ochre: '#d9a65a', rose: '#d99a80', terra: '#b8603e', plaster: '#e8dcc0',
};
// ice light: cold, bright, pale
const FROST = { key: '#f2f4fa', ki: 2.8, dir: [-0.7, 0.75, 0.45], fill: '#cfd8e6', fi: 1.0, sky: '#e2e8ee', skyG: '#a4acb6', si: 0.7, leak: '#7a8494', glow: 0.5,
  post: { exposure: 1.0, tint: [0.99, 1.0, 1.02], saturation: 0.9, haze: '#dde2e8' } };
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30, moods: { ...MOODS, frost: FROST }, mood: 'frost',
  bounds: { x0: -54, x1: 54, z0: -20, z1: 60 },
  view: { yaw: 0, pitch: 24, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff2dc', keyIntensity: 3.0, fill: '#efe4d2', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4ecdc', ground: '#c8b496' },
  lens: { haze: '#e2d6c0', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(985);

// areas: back row: the hook (sea + the map), Iceland (village + shore), the open sea; front row: Greenland's ice, Greenland's coast, the end card
const HK = { x: -36, z: 0 }, IS = { x: 0, z: 0 }, SEA = { x: 36, z: 0 }, GI = { x: -36, z: 44 }, GK = { x: 0, z: 44 }, E = { x: 36, z: 44 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  const rect = (c, hw, z0, z1, fill, fringe = 'rgba(255,250,240,0.5)') => torn([[c.x - hw, c.z + z0], [c.x + hw, c.z + z0], [c.x + hw, c.z + z1], [c.x - hw, c.z + z1]], fill, fringe);
  // a band with a wavy top edge (shorelines): from zTop (wavy) down to zBot
  const band = (c, hw, zTop, zBot, amp, fill, fringe, ph = 0) => { const pts = []; for (let x = -hw; x <= hw + 1e-6; x += 1.0) pts.push([c.x + x, c.z + zTop + amp * Math.sin(x * 0.55 + ph) + amp * 0.5 * Math.sin(x * 1.3 + ph * 2)]); pts.push([c.x + hw, c.z + zBot], [c.x - hw, c.z + zBot]); torn(pts, fill, fringe); };
  const waveMarks = (c, x0, x1, z0, z1, n, col = C.seaL) => { g.strokeStyle = P2.rgba(col, 0.75); g.lineWidth = 0.1 * ppu;
    for (let k = 0; k < n; k++) { const x = c.x + x0 + r() * (x1 - x0), z = c.z + z0 + r() * (z1 - z0); g.beginPath(); g.moveTo(X(x), Z(z)); g.quadraticCurveTo(X(x + 0.35), Z(z - 0.18), X(x + 0.7), Z(z)); g.quadraticCurveTo(X(x + 1.05), Z(z + 0.18), X(x + 1.4), Z(z)); g.stroke(); } };
  const floes = (c, x0, x1, z0, z1, n) => { for (let k = 0; k < n; k++) { const x = c.x + x0 + r() * (x1 - x0), z = c.z + z0 + r() * (z1 - z0), s = 0.4 + r() * 0.8;
    torn([[x - s, z], [x - s * 0.4, z - s * 0.55], [x + s * 0.7, z - s * 0.4], [x + s, z + 0.1], [x + s * 0.3, z + s * 0.5], [x - s * 0.6, z + s * 0.4]], C.ice, 'rgba(255,255,255,0.9)'); } };
  // hook: the sea round the map, with ice floes
  rect(HK, 14, -19, 13, C.sea, 'rgba(240,248,250,0.7)'); waveMarks(HK, -13, 13, -18, 12, 120); floes(HK, -12, 12, -2, 12, 16);
  // Iceland: grass at the back, a pebble shore, the sea in front
  rect(IS, 14, -19, 6, C.grass, 'rgba(250,248,230,0.5)');
  for (let k = 0; k < 140; k++) { const x = IS.x - 13 + r() * 26, z = IS.z - 18 + r() * 22; g.fillStyle = P2.rgba(r() < 0.5 ? C.grassD : C.grassL, 0.55); g.beginPath(); g.ellipse(X(x), Z(z), 0.45 * ppu, 0.12 * ppu, 0, 0, 7); g.fill(); }
  band(IS, 14, 4.3, 6.2, 0.25, '#b9ad94', 'rgba(250,245,230,0.6)', 0.4);
  for (let k = 0; k < 90; k++) { const x = IS.x - 13 + r() * 26, z = IS.z + 4.5 + r() * 1.3; g.fillStyle = P2.rgba(r() < 0.5 ? '#8f8674' : '#d2c8b2', 0.7); g.beginPath(); g.ellipse(X(x), Z(z), 0.16 * ppu, 0.1 * ppu, 0, 0, 7); g.fill(); }
  band(IS, 14, 5.4, 13, 0.3, C.sea, 'rgba(240,248,250,0.85)', 1.1); waveMarks(IS, -13, 13, 6.2, 12.5, 40);
  // the open sea
  rect(SEA, 14, -19, 13, C.sea, 'rgba(240,248,250,0.7)'); waveMarks(SEA, -13, 13, -18, 12, 150);
  // Greenland's ice: snow and ice, the sea in front with floes
  rect(GI, 14, -16, 8, C.ice, 'rgba(255,255,255,0.85)');
  for (let k = 0; k < 150; k++) { const x = GI.x - 13 + r() * 26, z = GI.z - 15 + r() * 22; g.fillStyle = P2.rgba(r() < 0.6 ? C.snowD : C.iceB, 0.55); g.beginPath(); g.ellipse(X(x), Z(z), 0.6 * ppu, 0.14 * ppu, 0, 0, 7); g.fill(); }
  band(GI, 14, 7.6, 14, 0.3, C.sea, 'rgba(255,255,255,0.9)', 2.0); waveMarks(GI, -13, 13, 8.5, 13.5, 30); floes(GI, -12, 12, 8.5, 13, 8);
  // Greenland's coast: ice at the back, a green meadow strip with the houses, the sea in front
  rect(GK, 14, -16, 0, C.ice, 'rgba(255,255,255,0.85)');
  band(GK, 14, -1.6, 3.4, 0.35, C.grass, 'rgba(250,248,230,0.6)', 0.7);
  for (let k = 0; k < 70; k++) { const x = GK.x - 13 + r() * 26, z = GK.z - 1 + r() * 3.6; g.fillStyle = P2.rgba(r() < 0.5 ? C.grassD : '#e8e2b0', 0.6); g.beginPath(); g.ellipse(X(x), Z(z), 0.3 * ppu, 0.1 * ppu, 0, 0, 7); g.fill(); }
  band(GK, 14, 3.0, 14, 0.3, C.sea, 'rgba(240,248,250,0.85)', 1.7); waveMarks(GK, -13, 13, 3.8, 13.5, 60);
  // end field: a pale card with a gold border and a small printed sea under the ship
  rect(E, 10, -7, 8, '#eee4cc', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.gold, 0.6); g.lineWidth = 0.15 * ppu; g.strokeRect(X(E.x - 9.3), Z(E.z - 6.3), 18.6 * ppu, 13.6 * ppu);
  torn([[E.x + 0.4, E.z + 0.2], [E.x + 2.0, E.z - 0.3], [E.x + 4.4, E.z + 0.1], [E.x + 4.8, E.z + 1.6], [E.x + 3.0, E.z + 2.3], [E.x + 0.8, E.z + 1.9]], C.sea, 'rgba(240,248,250,0.85)');
  rect(E, 14, -19, -7, C.grass, 'rgba(250,248,230,0.5)');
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
const star4 = (g, x, y, r) => D.poly(g, [[x, y + r], [x + r * 0.28, y + r * 0.28], [x + r, y], [x + r * 0.28, y - r * 0.28], [x, y - r], [x - r * 0.28, y - r * 0.28], [x - r, y], [x - r * 0.28, y + r * 0.28]]);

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

function signCard(lines, { w = 4.6, h = 1.8, post = 1.4, col = '#f4e6c4', ink = '#3a2412', size = 0.58, accent = null, glint = null } = {}) {
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.rect(gg, -w / 2, post, w, h, 0.16); }, { w: w + 0.3, h: post + h + 0.2, name: 'sign ' + lines[0] });
  return [pts, (P) => { plain('#8a6440')(P); P.layer((gg) => { gg.beginPath(); gg.roundRect(-w / 2 + 0.08, post + 0.08, w - 0.16, h - 0.16, 0.12); gg.fill(); }, col, { lip: 1, shadow: 1 });
    if (accent) P.layer((gg) => { gg.fillRect(-w / 2 + 0.25, post + 0.22, w - 0.5, 0.08); }, accent, { lip: 0.4 });
    if (glint) P.layer((gg) => { for (const [x, y, r] of [[-w / 2 + 0.32, post + h - 0.3, 0.17], [w / 2 - 0.32, post + 0.32, 0.15], [w / 2 - 0.55, post + h - 0.26, 0.1]]) star4(gg, x, y, r); }, glint, { lip: 0.4, shadow: 0.5 });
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
// one body for everyone: o = { robe, long, cloak, hair, longHair, beard, hat, arms, mouth, legs, trim }
// arms: 'down' | 'up' | 'open' (telling, welcoming, dismayed) | 'point' (right arm straight out to the right)
function personBody(gg, ink, o) {
  const { robe, robeD = P2.shade(robe, -0.22), long = false, cloak = null, hair = '#5a3a26', longHair = false, beard = null, hat = null, arms = 'down',
    mouth = 'smile', legs = '#4a3a30', shoes = '#3a2418', trim = null, sleeve = robe } = o;
  if (cloak) { gg.fillStyle = ink(cloak); D.poly(gg, [[-0.58, 2.8], [0.58, 2.8], [0.84, 0.55], [0.5, 0.42], [-0.5, 0.42], [-0.84, 0.55]]); }
  if (!long) { gg.fillStyle = ink(legs); D.rect(gg, -0.3, 0.1, 0.24, 1.0, 0.08); D.rect(gg, 0.06, 0.1, 0.24, 1.0, 0.08);
    gg.fillStyle = ink(shoes); D.rect(gg, -0.38, 0, 0.34, 0.18, 0.08); D.rect(gg, 0.04, 0, 0.34, 0.18, 0.08);
    if (o.wraps) { gg.fillStyle = ink(o.wraps, 'print'); for (const y of [0.35, 0.55, 0.75]) { D.rect(gg, -0.3, y, 0.24, 0.06); D.rect(gg, 0.06, y, 0.24, 0.06); } } }
  gg.fillStyle = ink(robe);
  if (long) D.poly(gg, [[-0.74, 0.04], [0.74, 0.04], [0.54, 2.78], [-0.54, 2.78]]);
  else D.poly(gg, [[-0.62, 0.92], [0.62, 0.92], [0.5, 2.78], [-0.5, 2.78]]);
  if (trim) { gg.fillStyle = ink(trim, 'print'); if (long) { D.rect(gg, -0.72, 0.06, 1.44, 0.12); } else { D.rect(gg, -0.6, 0.94, 1.2, 0.1); D.poly(gg, [[-0.3, 2.78], [0.3, 2.78], [0.06, 2.4], [-0.06, 2.4]]); } }
  gg.fillStyle = ink(robeD, 'print'); D.rect(gg, -0.56, 1.66, 1.12, 0.12);   // belt
  if (o.buckle) { gg.fillStyle = ink(o.buckle, 'print'); D.rect(gg, -0.1, 1.63, 0.2, 0.18, 0.03); }
  // arms
  gg.fillStyle = ink(sleeve); const hand = []; const sk = (x, y) => hand.push([x, y]);
  const armTo = (sx, hx, hy) => { D.poly(gg, [[sx - 0.11 * Math.sign(sx), 2.72], [sx + 0.12 * Math.sign(sx), 2.62], [hx + 0.1 * Math.sign(sx), hy + 0.02], [hx - 0.1 * Math.sign(sx), hy - 0.04]]); sk(hx, hy); };
  if (arms === 'up') { armTo(-0.5, -1.0, 3.6); armTo(0.5, 1.0, 3.6); }
  else if (arms === 'open') { armTo(-0.5, -1.02, 1.95); armTo(0.5, 1.02, 1.95); }
  else if (arms === 'point') { D.rect(gg, -0.74, 1.5, 0.22, 1.22, 0.09); sk(-0.63, 1.48); D.poly(gg, [[0.4, 2.74], [0.5, 2.5], [1.38, 2.36], [1.38, 2.6]]); sk(1.42, 2.48); }
  else { D.rect(gg, -0.74, 1.5, 0.22, 1.22, 0.09); D.rect(gg, 0.52, 1.5, 0.22, 1.22, 0.09); sk(-0.63, 1.48); sk(0.63, 1.48); }
  gg.fillStyle = ink(C.skin); for (const [x, y] of hand) D.ell(gg, x, y, 0.11, 0.11);
  // head
  if (longHair) { gg.fillStyle = ink(hair); D.poly(gg, [[-0.38, 3.36], [0.38, 3.36], [0.44, 2.62], [0.2, 2.58], [-0.2, 2.58], [-0.44, 2.62]]); }
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.72, 0.2, 0.16); D.ell(gg, 0, 3.12, 0.31, 0.37);
  if (hat !== 'scarf') { gg.fillStyle = ink(hair); D.ell(gg, 0, 3.36, 0.33, 0.14); D.rect(gg, -0.36, 2.9, 0.1, 0.45, 0.05); D.rect(gg, 0.26, 2.9, 0.1, 0.45, 0.05); }
  if (o.braids) { gg.fillStyle = ink(hair); D.rect(gg, -0.44, 2.3, 0.14, 0.7, 0.06); D.rect(gg, 0.3, 2.3, 0.14, 0.7, 0.06); }
  if (beard) { gg.fillStyle = ink(beard); D.poly(gg, [[-0.34, 3.06], [0.34, 3.06], [0.36, 2.7], [0.22, 2.36], [0, 2.22], [-0.22, 2.36], [-0.36, 2.7]]);
    gg.fillStyle = ink(P2.shade(beard, -0.22), 'print'); D.rect(gg, -0.12, 2.86, 0.24, 0.05); for (const x of [-0.18, 0, 0.18]) D.rect(gg, x - 0.02, 2.42, 0.04, 0.3); }
  if (hat === 'helm') {   // a plain round iron cap with a rim (no horns)
    gg.fillStyle = ink(C.helm); D.poly(gg, [[-0.4, 3.3], [-0.38, 3.48], [-0.3, 3.62], [-0.16, 3.71], [0, 3.74], [0.16, 3.71], [0.3, 3.62], [0.38, 3.48], [0.4, 3.3]]);
    gg.fillStyle = ink(C.helmD, 'print'); D.rect(gg, -0.41, 3.28, 0.82, 0.1, 0.03); D.rect(gg, -0.04, 3.36, 0.08, 0.36);
    gg.fillStyle = ink('#c9cfd2', 'print'); for (const x of [-0.26, 0.26]) D.ell(gg, x, 3.33, 0.03, 0.03); }
  else if (hat === 'cap') { gg.fillStyle = ink(o.capCol || '#6a4a2e'); D.ell(gg, 0, 3.46, 0.36, 0.18); D.rect(gg, -0.36, 3.34, 0.72, 0.12, 0.04); }
  else if (hat === 'scarf') { gg.fillStyle = ink(o.capCol || '#f0e8d6'); D.ell(gg, 0, 3.3, 0.42, 0.34); D.poly(gg, [[-0.42, 3.3], [-0.5, 2.62], [-0.18, 2.66], [-0.3, 3.1]]); D.poly(gg, [[0.42, 3.3], [0.5, 2.62], [0.18, 2.66], [0.3, 3.1]]);
    gg.fillStyle = ink(C.skin); D.ell(gg, 0, 3.08, 0.25, 0.3); }
  eyes(gg, ink, 3.15, 0.11);
  if (!beard) { if (mouth === 'o') ooh(gg, ink, 2.9); else smile(gg, ink, 2.92, 0.14); } else if (mouth === 'o') ooh(gg, ink, 2.92);
}
const person = (name, o, h = 4.2) => figure(name, (gg, ink) => personBody(gg, ink, o), { w: 3.1, h, side: o.robe });
const ERIK = { robe: C.erik, trim: C.gold, cloak: C.cloak, hair: C.hair, longHair: true, beard: C.beard, hat: 'helm', legs: '#6a5a40', wraps: '#d8c8a0', buckle: C.gold, mouth: 'smile' };
const erik = (arms = 'down', mouth = 'smile') => person('Erik ' + arms, { ...ERIK, arms, mouth });
// Icelanders / settlers
const FOLK = [
  { robe: '#a0563c', long: true, hat: 'scarf', capCol: '#efe4cc' },
  { robe: '#5a7a4a', hair: '#d8b060', beard: '#d0a858', legs: '#5a4a38', wraps: '#cfc0a0' },
  { robe: '#c9a050', hair: '#7a4a2a', braids: true, long: true },
  { robe: '#6a5a8a', hair: '#3a2a1e', beard: '#3a2a1e', legs: '#4a3a30' },
  { robe: '#b5566a', long: true, hat: 'scarf', capCol: '#d8c8a0' },
  { robe: '#d8a640', hair: '#a8683a' },
];

// ---------------------------------------------------------------- the Viking ship (side view, bow on the left: it sails west)
const HULL = [[-2.4, 1.55], [2.4, 1.55], [2.8, 2.1], [3.0, 2.85], [3.2, 3.3], [3.55, 3.38], [3.72, 3.05], [3.45, 2.95], [3.3, 2.6], [3.15, 1.9], [2.75, 0.95], [1.8, 0.2],
  [-1.8, 0.2], [-2.75, 0.95], [-3.15, 1.9], [-3.3, 2.5], [-3.52, 2.8], [-3.36, 3.08], [-3.0, 2.82], [-2.8, 2.1]];
// crew: heads behind the gunwale, { x, erik } (x in the ship's own facing-right frame)
function shipDraw(gg, ink, { s = -1, crew = [], sail = true }) {
  const X = (x) => s * x, PT = (pts) => pts.map(([x, y]) => [X(x), y]);
  gg.fillStyle = ink(C.woodD); D.rect(gg, X(-0.2) - 0.09, 1.2, 0.18, 4.7);
  if (sail) {
    const T = [-1.35, 1.75], B = [-1.55, 1.95], yT = 5.35, yB = 2.35, n = 7;
    gg.fillStyle = ink(C.sailW); D.poly(gg, PT([[T[0] - 0.2, yT], [T[1] - 0.2, yT], [B[1] - 0.2, yB], [B[0] - 0.2, yB]]));
    gg.fillStyle = ink(C.sail, 'print');
    for (let i = 0; i < n; i += 2) { const t0 = T[0] + (T[1] - T[0]) * i / n - 0.2, t1 = T[0] + (T[1] - T[0]) * (i + 1) / n - 0.2, b0 = B[0] + (B[1] - B[0]) * i / n - 0.2, b1 = B[0] + (B[1] - B[0]) * (i + 1) / n - 0.2;
      D.poly(gg, PT([[t0, yT], [t1, yT], [b1, yB], [b0, yB]])); }
    gg.fillStyle = ink(C.woodD); D.poly(gg, PT([[-1.75, 5.3], [1.75, 5.3], [1.7, 5.48], [-1.7, 5.48]]));
  }
  for (const c of crew) {   // heads behind the gunwale
    const x = X(c.x);
    if (c.erik) { gg.fillStyle = ink(C.hair); D.rect(gg, x - 0.3, 1.5, 0.6, 0.6, 0.1); }
    gg.fillStyle = ink(C.skin); D.ell(gg, x, 2.0, 0.27, 0.32);
    if (c.erik) { gg.fillStyle = ink(C.beard); D.poly(gg, [[x - 0.29, 1.98], [x + 0.29, 1.98], [x + 0.2, 1.6], [x, 1.5], [x - 0.2, 1.6]]);
      gg.fillStyle = ink(C.helm); D.poly(gg, [[x - 0.34, 2.12], [x - 0.3, 2.32], [x - 0.15, 2.44], [x, 2.47], [x + 0.15, 2.44], [x + 0.3, 2.32], [x + 0.34, 2.12]]);
      gg.fillStyle = ink(C.helmD, 'print'); D.rect(gg, x - 0.35, 2.1, 0.7, 0.08); }
    else { gg.fillStyle = ink(c.hair || '#6a4a2a'); D.ell(gg, x, 2.22, 0.29, 0.14); if (c.scarf) { gg.fillStyle = ink(c.scarf); D.ell(gg, x, 2.2, 0.32, 0.2); } }
    gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, x - 0.09, 2.04, 0.035, 0.045); D.ell(gg, x + 0.09, 2.04, 0.035, 0.045);
  }
  gg.fillStyle = ink(C.wood); D.poly(gg, PT(HULL));
  gg.fillStyle = ink(C.woodD, 'print'); for (const y of [0.55, 0.9, 1.22]) { const k = (1.4 - y) * 0.55; D.poly(gg, PT([[-2.7 + k, y], [2.7 - k, y], [2.7 - k, y + 0.06], [-2.7 + k, y + 0.06]])); }
  gg.fillStyle = ink(C.ochre, 'print'); D.poly(gg, PT([[-2.5, 1.36], [2.5, 1.36], [2.62, 1.55], [-2.62, 1.55]]));
  gg.fillStyle = ink('#3a2a1e', 'print'); for (let x = -1.8; x <= 1.81; x += 0.6) D.ell(gg, X(x), 1.08, 0.09, 0.09);
  gg.fillStyle = ink(C.gold, 'print'); D.ell(gg, X(3.52), 3.18, 0.13, 0.13); D.ell(gg, X(-3.34), 2.9, 0.11, 0.11);
  gg.fillStyle = ink(C.woodL); D.rect(gg, -2.45, 1.5, 4.9, 0.12, 0.04);
}
const SHIPDIM = { w: 7.8, h: 6.1 };
const shipPiece = (o = {}, name = 'schiff') => P2.drawnPiece((gg, ink) => shipDraw(gg, ink, o), { ...SHIPDIM, name });

// ---------------------------------------------------------------- props
const disc = (ch, r, lift, col, x, z, yaw = 0, o = {}) => piece(discPts(r, lift, 'disc ' + ch), discPaint(ch, r, lift, col), x, z, yaw, { res: 1.3, ...o });
const sign = (lines, o, x, z, yaw = 0, po = {}) => { const [p, pa] = signCard(lines, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
const arrow = (txt, dir, o, x, z, yaw = 0, po = {}) => { const [p, pa] = arrowCard(txt, dir, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
// a twinkling gold star on a thin stick
const starPts = (lift, r, name) => P2.fromDrawing((g) => { D.rect(g, -0.05, 0, 0.1, lift + 0.2); star4(g, 0, lift + r, r); }, { w: 2 * r + 0.2, h: lift + 2 * r + 0.1, name });
const starPaint = (lift, r) => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { star4(g, 0, lift + r, r); }, C.goldL, { lip: 1, shadow: 1 });
  P.layer((g) => { star4(g, 0, lift + r, r * 0.45); }, '#fff6d8', { lip: 0.4 }); };
// thought bubble on a stick: a cloud with two small puffs trailing down to the left (towards Erik's head)
const cloudPath = (g, cx, cy, r) => { D.ell(g, cx, cy, r, r * 0.8); for (let k = 0; k < 9; k++) { const a = k / 9 * Math.PI * 2 + 0.2; D.ell(g, cx + Math.cos(a) * r * 0.86, cy + Math.sin(a) * r * 0.68, r * 0.3, r * 0.3); } };
const bubblePts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, lift + 0.6); cloudPath(g, 0, lift + r, r);
  D.ell(g, -r * 0.8, lift + 0.5, r * 0.2, r * 0.2); D.ell(g, -r * 1.02, lift + 0.15, r * 0.13, r * 0.13); },
  { w: 2.9 * r, h: lift + 2.4 * r, name });
const bubblePaint = (r, lift, inner) => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { cloudPath(g, 0, lift + r, r); D.ell(g, -r * 0.8, lift + 0.5, r * 0.2, r * 0.2); D.ell(g, -r * 1.02, lift + 0.15, r * 0.13, r * 0.13); }, '#f8f4ea', { lip: 1, shadow: 1 });
  inner(P, 0, lift + r, r); P.innerShade('#5a4020', { alpha: 0.2, blurPx: 6 }); };
// inside: settlers (two families, a little turf house) and the word
const innerSiedler = (P, cx, cy, r) => {
  P.layer((g) => { D.ell(g, cx, cy - r * 0.42, r * 0.8, r * 0.16); }, '#c9d6a0', { lip: 0.3, shadow: 0.3 });
  const kin = [[-1.15, 1.0, '#a0563c', '#5a3a22'], [-0.72, 0.62, '#d8a640', '#a8683a'], [-0.35, 0.95, '#5a7a4a', '#d8b060'], [0.35, 0.95, '#6a5a8a', '#3a2a1e'], [0.7, 0.6, '#b5566a', '#3a2a1e'], [1.1, 0.98, '#c9a050', '#7a4a2a']];
  for (const [dx, hh, col, hair] of kin) { const x = cx + dx * r * 0.62, y0 = cy - r * 0.5;
    P.layer((g) => { D.poly(g, [[x - 0.2 * hh, y0], [x + 0.2 * hh, y0], [x + 0.14 * hh, y0 + 0.6 * hh], [x - 0.14 * hh, y0 + 0.6 * hh]]); }, col, { lip: 0.4, shadow: 0.5 });
    P.layer((g) => { D.ell(g, x, y0 + 0.78 * hh, 0.15 * hh, 0.17 * hh); }, C.skin, { lip: 0.3, shadow: 0.4 });
    P.layer((g) => { D.ell(g, x, y0 + 0.9 * hh, 0.15 * hh, 0.07 * hh); }, hair, { lip: 0.2 }); }
  textAt(P, 'Siedler', cx, cy + r * 0.42, { size: r * 0.36, col: C.sepia, maxW: r * 1.3 });
};
// inside: a green meadow under a pale sky with flowers and a sun
const innerWiese = (P, cx, cy, r) => {
  P.layer((g) => { g.save(); g.beginPath(); g.ellipse(cx, cy, r * 0.92, r * 0.74, 0, 0, 7); g.clip(); g.fillRect(cx - r, cy - r, 2 * r, 2 * r); g.restore(); }, '#d8e8ee', { lip: 0.2, shadow: 0.2 });
  P.layer((g) => { D.ell(g, cx + r * 0.45, cy + r * 0.38, r * 0.16, r * 0.16); }, C.goldL, { lip: 0.3 });
  P.layer((g) => { g.save(); g.beginPath(); g.ellipse(cx, cy, r * 0.92, r * 0.74, 0, 0, 7); g.clip(); g.beginPath(); g.moveTo(cx - r, cy - r); g.lineTo(cx - r, cy + 0.05 * r);
    g.quadraticCurveTo(cx - 0.4 * r, cy + 0.32 * r, cx + 0.1 * r, cy + 0.02 * r); g.quadraticCurveTo(cx + 0.6 * r, cy - 0.2 * r, cx + r, cy + 0.1 * r); g.lineTo(cx + r, cy - r); g.closePath(); g.fill(); g.restore(); }, '#9cbc6a', { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { g.save(); g.beginPath(); g.ellipse(cx, cy, r * 0.92, r * 0.74, 0, 0, 7); g.clip(); g.beginPath(); g.moveTo(cx - r, cy - r); g.lineTo(cx - r, cy - 0.3 * r);
    g.quadraticCurveTo(cx - 0.1 * r, cy - 0.05 * r, cx + r, cy - 0.32 * r); g.lineTo(cx + r, cy - r); g.closePath(); g.fill(); g.restore(); }, '#7fa452', { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { const rr = P2.rng(7); for (let k = 0; k < 22; k++) { const x = cx - r * 0.75 + rr() * r * 1.5, y = cy - r * 0.62 + rr() * r * 0.55; D.ell(g, x, y, 0.07, 0.07); } }, '#f6efe0', { lip: 0.2 });
  P.layer((g) => { const rr = P2.rng(9); for (let k = 0; k < 12; k++) { const x = cx - r * 0.75 + rr() * r * 1.5, y = cy - r * 0.55 + rr() * r * 0.6; D.ell(g, x, y, 0.06, 0.06); } }, C.goldL, { lip: 0.2 });
};
// the animals for the meadow bubble (pop on "Tiere"): a cow and a sheep on a strip of grass, held up on a stick
const AL = 4.4;
const animalsDraw = (g) => { D.rect(g, -0.06, 0, 0.12, AL + 0.1); D.rect(g, -1.45, AL, 2.9, 0.18, 0.08);
  D.rect(g, -1.3, AL + 0.15, 0.13, 0.4); D.rect(g, -0.55, AL + 0.15, 0.13, 0.4); D.rect(g, -1.42, AL + 0.45, 1.05, 0.55, 0.22); D.rect(g, -0.5, AL + 0.72, 0.42, 0.42, 0.12); D.poly(g, [[-0.42, AL + 1.12], [-0.36, AL + 1.3], [-0.3, AL + 1.12]]); D.poly(g, [[-0.22, AL + 1.12], [-0.16, AL + 1.3], [-0.1, AL + 1.12]]);
  D.rect(g, 0.45, AL + 0.15, 0.1, 0.3); D.rect(g, 1.0, AL + 0.15, 0.1, 0.3); for (const [x, y] of [[0.5, 0.65], [0.78, 0.75], [1.05, 0.65], [0.62, 0.5], [0.95, 0.5]]) D.ell(g, x, AL + y, 0.24, 0.22); D.ell(g, 0.28, AL + 0.72, 0.16, 0.2); };
const animalsPts = P2.fromDrawing(animalsDraw, { w: 3.2, h: AL + 1.5, name: 'tiere' });
const animalsPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { D.rect(g, -1.45, AL, 2.9, 0.18, 0.08); }, '#7fa452', { lip: 0.4, shadow: 0.6 });
  P.layer((g) => { D.rect(g, -1.3, AL + 0.15, 0.13, 0.4); D.rect(g, -0.55, AL + 0.15, 0.13, 0.4); }, '#5a4030', { lip: 0.3 });
  P.layer((g) => { D.rect(g, -1.42, AL + 0.45, 1.05, 0.55, 0.22); D.rect(g, -0.5, AL + 0.72, 0.42, 0.42, 0.12); }, '#f4eee2', { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { D.ell(g, -1.1, AL + 0.78, 0.2, 0.15); D.ell(g, -0.7, AL + 0.62, 0.16, 0.12); D.rect(g, -0.5, AL + 0.95, 0.42, 0.2, 0.08); }, '#8a5a36', { lip: 0.3 });
  P.layer((g) => { D.poly(g, [[-0.42, AL + 1.12], [-0.36, AL + 1.3], [-0.3, AL + 1.12]]); D.poly(g, [[-0.22, AL + 1.12], [-0.16, AL + 1.3], [-0.1, AL + 1.12]]); D.ell(g, -0.29, AL + 0.78, 0.12, 0.07); }, '#e6c8b8', { lip: 0.2 });
  P.layer((g) => { D.ell(g, -0.38, AL + 0.92, 0.035, 0.04); D.ell(g, -0.2, AL + 0.92, 0.035, 0.04); }, '#1d140c', { lip: 0 });
  P.layer((g) => { D.rect(g, 0.45, AL + 0.15, 0.1, 0.3); D.rect(g, 1.0, AL + 0.15, 0.1, 0.3); D.ell(g, 0.28, AL + 0.72, 0.16, 0.2); }, '#3a3430', { lip: 0.3 });
  P.layer((g) => { for (const [x, y] of [[0.5, 0.65], [0.78, 0.75], [1.05, 0.65], [0.62, 0.5], [0.95, 0.5]]) D.ell(g, x, AL + y, 0.24, 0.22); }, '#f2ead6', { lip: 0.7, shadow: 0.8 });
  P.layer((g) => { for (const [x, y] of [[0.6, 0.7], [0.88, 0.62], [0.74, 0.86]]) D.ell(g, x, AL + y, 0.07, 0.07); }, '#d8ccb0', { lip: 0 });
  P.layer((g) => { D.ell(g, 0.24, AL + 0.76, 0.03, 0.035); }, '#f6efe0', { lip: 0 }); };

const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
const flatCard = (pts, paint, x, z, o = {}) => add(H.popup(pts, paint, { x, z, yaw: 0, res: 0.8, ...o }));
const archPath = (g, x, y, w, h) => { g.beginPath(); g.moveTo(x - w / 2, y); g.lineTo(x - w / 2, y + h - w / 2); g.arc(x, y + h - w / 2, w / 2, Math.PI, 0, true); g.lineTo(x + w / 2, y); g.closePath(); g.fill(); };

// ---------------------------------------------------------------- the world
// mountains: rows of peaks stepped in value, with snow caps (green-grey in Iceland, ice-blue in Greenland)
const peakPts = (pk, w, name) => P2.fromDrawing((g) => { D.poly(g, [[-w / 2, 0], ...pk, [w / 2, 0]]); }, { w: w + 0.2, h: Math.max(...pk.map((p) => p[1])) + 0.3, name });
const peakPaint = (pk, w, rock, capH, cap = C.snow) => (P) => { P.gradient(P2.shade(rock, 0.1), P2.shade(rock, -0.1), 0.5); P.felt(0.5);
  P.layer((g) => { g.save(); g.beginPath(); g.moveTo(-w / 2, 0); pk.forEach(([x, y]) => g.lineTo(x, y)); g.lineTo(w / 2, 0); g.closePath(); g.clip();
    const top = Math.max(...pk.map((p) => p[1])); g.beginPath(); g.moveTo(-w / 2, top - capH); for (let x = -w / 2; x <= w / 2; x += 0.5) g.lineTo(x, top - capH + (Math.sin(x * 2.3) * 0.35 + Math.cos(x * 1.1) * 0.3)); g.lineTo(w / 2, top + 1); g.lineTo(-w / 2, top + 1); g.closePath(); g.fill(); g.restore(); }, cap, { lip: 0.9, shadow: 0.8 });
  P.layer((g) => { g.lineWidth = 0.12; g.strokeStyle = P2.shade(rock, -0.25); for (const [x, y] of pk) { if (y < 3) continue; g.beginPath(); g.moveTo(x, y - 0.4); g.lineTo(x - 0.8, y - 2.2); g.moveTo(x + 0.2, y - 0.8); g.lineTo(x + 0.9, y - 2.6); g.stroke(); } }, P2.shade(rock, -0.2), { lip: 0, shadow: 0, shade: 0 });
  P.innerShade(P2.shade(rock, -0.5), { alpha: 0.25, blurPx: 10 }); };
const PK1 = [[-10, 7], [-7, 11.5], [-4.5, 8.5], [-1, 13], [2, 9], [5, 12.2], [8, 8], [10.5, 6]], PK2 = [[-9.5, 5], [-6, 8.5], [-3, 6], [0.5, 9.2], [3.5, 6.5], [6.5, 8.8], [9.5, 5]], PK3 = [[-9, 3], [-6, 5.4], [-3, 3.6], [1.5, 5.8], [4.5, 3.4], [7.5, 4.8], [9, 3]];
const range3 = (c, cols, caps, dz = 0) => {
  flatCard(peakPts(PK1, 22, 'gipfel 1'), peakPaint(PK1, 22, cols[0], caps[0]), c.x, c.z - 13 + dz, { res: 0.5 });
  flatCard(peakPts(PK2, 21, 'gipfel 2'), peakPaint(PK2, 21, cols[1], caps[1]), c.x + 0.5, c.z - 9.5 + dz, { res: 0.55 });
  flatCard(peakPts(PK3, 20, 'gipfel 3'), peakPaint(PK3, 20, cols[2], caps[2]), c.x - 0.5, c.z - 6.2 + dz, { res: 0.6 });
};
const ICE3 = [['#b4cad6', '#a3bccb', '#93b0c2'], [5.5, 4.2, 3.0]], ISL3 = [['#8d9a86', '#7a8c66', '#6f8a4a'], [3.4, 2.4, 1.2]];
range3(HK, ICE3[0], ICE3[1], 2);
range3(IS, ISL3[0], ISL3[1]);
range3(GI, ICE3[0], ICE3[1]);
range3(GK, ICE3[0], ICE3[1], -3);
range3(E, ISL3[0], ISL3[1], -1);
// icebergs: jagged white cards with blue shadow facets, a blue waterline when they stand in the sea
function bergPts(w, h, seed) { const r = P2.rng(seed); const pts = [[-w / 2, 0]]; const n = 5 + Math.floor(r() * 2);
  for (let i = 0; i <= n; i++) { const u = i / n, x = -w / 2 + w * (0.06 + u * 0.88); const env = Math.sin(Math.PI * (0.12 + u * 0.76)); pts.push([x, h * (0.35 + 0.65 * env) * (i % 2 ? 0.78 + r() * 0.12 : 0.95 + r() * 0.05)]); }
  pts.push([w / 2, 0]); return pts; }
const bergPaint = (pk, water) => (P) => { P.gradient('#f6f8f8', C.iceB, 0.6); P.felt(0.4);
  P.layer((g) => { for (let i = 1; i < pk.length - 2; i++) { const [x0, y0] = pk[i], [x1, y1] = pk[i + 1]; if (y1 < y0) D.poly(g, [[x0, y0], [x1, y1], [x1 - 0.1, 0.4], [x0 + 0.1, Math.max(0.4, y0 * 0.45)]]); } }, C.iceB, { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { g.lineWidth = 0.08; g.strokeStyle = C.iceD; for (let i = 1; i < pk.length - 1; i++) { const [x, y] = pk[i]; if (y < 1.5) continue; g.beginPath(); g.moveTo(x, y - 0.3); g.lineTo(x + 0.25, y * 0.55); g.stroke(); } }, C.iceD, { lip: 0, shadow: 0, shade: 0 });
  if (water) P.layer((g) => { g.fillRect(-20, 0, 40, 0.38); }, C.seaD, { lip: 0.5, shadow: 0.4 });
  P.innerShade(C.iceDD, { alpha: 0.25, blurPx: 8 }); };
const berg = (x, z, w, h, seed, water = true, o = {}) => { const pk = bergPts(w, h, seed); return flatCard(P2.fromDrawing((g) => D.poly(g, pk), { w: w + 0.2, h: h + 0.3, name: 'eisberg ' + seed }), bergPaint(pk, water), x, z, { res: 0.8, ...o }); };
// turf houses: low grass-covered mounds with a stone base and a wooden gable front
const turfHouses = (HS) => { const W2 = Math.max(...HS.map(([x, w]) => Math.abs(x) + w / 2)) * 2 + 0.6;
  const mound = (g, x, w, h) => { const pts = []; for (let k = 0; k <= 16; k++) { const a = Math.PI * k / 16; pts.push([x - Math.cos(a) * w / 2, Math.sin(a) * h]); } D.poly(g, pts); };
  const gable = (g, x, w, h) => { const gw = w * 0.42; D.poly(g, [[x - gw / 2, 0], [x + gw / 2, 0], [x + gw / 2, h * 0.6], [x, h * 1.02], [x - gw / 2, h * 0.6]]); };
  const xa = Math.min(...HS.map(([x, w]) => x - w / 2)), xb = Math.max(...HS.map(([x, w]) => x + w / 2));
  const pts = P2.fromDrawing((g) => { D.rect(g, xa, 0, xb - xa, 0.4); for (const [x, w, h] of HS) { mound(g, x, w, h); gable(g, x, w, h); } }, { w: W2, h: Math.max(...HS.map((q) => q[2])) * 1.1 + 0.3, name: 'grassodenhaeuser' });
  const paint = (P) => { plain(C.turf)(P);
    for (const [x, w, h] of HS) {
      P.layer((g) => { mound(g, x, w, h); }, C.turf, { lip: 0.8, shadow: 1 });
      P.layer((g) => { g.save(); g.beginPath(); mound(g, x, w, h); g.clip(); g.fillRect(x - w, 0, 2 * w, h * 0.3); g.restore(); }, C.stoneW, { lip: 0.4, shadow: 0.6 });
      P.layer((g) => { g.save(); g.beginPath(); mound(g, x, w, h); g.clip(); for (let k = 0; k < 9; k++) { const u = (k + 0.5) / 9; D.ell(g, x - w / 2 + u * w, h * (0.5 + 0.45 * Math.sin(Math.PI * u)), 0.22, 0.1); } g.restore(); }, C.turfL, { lip: 0.3 });
      P.layer((g) => { gable(g, x, w, h); }, C.woodL, { lip: 0.7, shadow: 1 });
      P.layer((g) => { const gw = w * 0.42; for (let k = 1; k < 5; k++) g.fillRect(x - gw / 2 + k * gw / 5 - 0.025, 0, 0.05, h * 0.6); }, C.wood, { lip: 0, shadow: 0, shade: 0 });
      P.layer((g) => { archPath(g, x, 0, w * 0.17, h * 0.45); g.fillRect(x - 0.18, h * 0.66, 0.36, 0.26); }, '#3a2a1e', { lip: 0.5, shadow: 0.8 });
    } };
  return [pts, paint]; };
const HS_IS = [[-6.6, 3.6, 2.4], [-2.6, 4.2, 2.9], [1.6, 3.8, 2.6], [5.8, 3.4, 2.3]];
{ const [p, pa] = turfHouses(HS_IS); flatCard(p, pa, IS.x - 0.5, IS.z - 4.6, { res: 0.8 }); }
{ const [p, pa] = turfHouses([[-5.2, 3.4, 2.3], [-1.2, 4.0, 2.7], [2.8, 3.6, 2.4], [6.4, 3.0, 2.0]]); flatCard(p, pa, GK.x, GK.z - 2.6, { res: 0.8 }); }
{ const [p, pa] = turfHouses([[-5.5, 3.4, 2.3], [5.5, 3.4, 2.3]]); flatCard(p, pa, E.x, E.z - 5.5, { res: 0.7 }); }
// grass tufts and stones (Iceland, the coast), a woodpile
const tuftPts = P2.fromDrawing((g) => { for (let k = 0; k < 7; k++) { const x = -0.9 + k * 0.3; D.poly(g, [[x - 0.2, 0], [x + 0.2, 0], [x + 0.1 * Math.sin(k * 2), 0.7 + 0.35 * ((k * 37) % 3) / 2]]); } D.rect(g, -1.1, 0, 2.2, 0.25); }, { w: 2.4, h: 1.3, name: 'grasbuesche' });
const tuftPaint = (col) => (P) => { P.gradient(P2.shade(col, 0.12), P2.shade(col, -0.12), 0.4); P.felt(0.4); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.8, size: 0.1, angle: 1.2 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.3, blurPx: 6 }); };
for (const [x, z, s] of [[IS.x - 7.5, IS.z - 1.5, 1.2], [IS.x + 7.0, IS.z - 1.0, 1.1], [IS.x - 5.5, IS.z + 3.2, 1.0], [IS.x + 5.8, IS.z + 3.0, 1.0], [IS.x - 3.8, IS.z - 1.8, 0.9], [GK.x - 6.5, GK.z + 0.6, 1.0], [GK.x + 6.0, GK.z + 1.2, 1.0]]) add(H.popup(tuftPts, tuftPaint(C.grassD), { x, z, yaw: 0.05, scale: s, res: 0.9 }));
const rockPts = P2.fromDrawing((g) => { D.poly(g, [[-1.3, 0], [-1.1, 0.8], [-0.4, 1.4], [0.5, 1.2], [1.2, 0.6], [1.3, 0]]); }, { w: 2.8, h: 1.6, name: 'fels' });
for (const [x, z, cap] of [[IS.x - 6.5, IS.z + 4.8, null], [IS.x + 6.8, IS.z + 5.0, null], [GI.x + 4.2, GI.z + 4.6, C.snow], [GI.x - 5.2, GI.z + 5.0, C.snow], [E.x - 7.5, E.z - 3.5, C.snow], [E.x + 7.5, E.z - 3.0, C.snow]])
  add(H.popup(rockPts, (P) => { plain('#7d8a90')(P); if (cap) P.layer((g) => { D.poly(g, [[-1.1, 0.8], [-0.4, 1.4], [0.5, 1.2], [0.2, 0.9], [-0.5, 1.0]]); }, cap, { lip: 0.5 }); }, { x, z, yaw: 0 }));
const pilePts = P2.fromDrawing((g) => { for (let r = 0; r < 3; r++) for (let k = 0; k < 4 - r; k++) D.ell(g, -0.75 + r * 0.25 + k * 0.5, 0.25 + r * 0.42, 0.25, 0.24); D.rect(g, -1.0, 0, 2.0, 0.3); }, { w: 2.2, h: 1.5, name: 'holzstapel' });
add(H.popup(pilePts, (P) => { plain(C.wood)(P); P.layer((g) => { for (let r = 0; r < 3; r++) for (let k = 0; k < 4 - r; k++) D.ell(g, -0.75 + r * 0.25 + k * 0.5, 0.25 + r * 0.42, 0.17, 0.16); }, C.woodL, { lip: 0.4 }); }, { x: IS.x + 4.6, z: IS.z - 2.2, yaw: 0 }));
// sheep grazing on the Greenland meadow (the colony's animals)
const sheepPts = P2.fromDrawing((g) => { D.rect(g, -0.35, 0, 0.12, 0.4); D.rect(g, 0.25, 0, 0.12, 0.4); for (const [x, y] of [[-0.3, 0.6], [0.05, 0.7], [0.35, 0.6], [-0.1, 0.45], [0.2, 0.45]]) D.ell(g, x, y, 0.3, 0.27); D.ell(g, -0.62, 0.68, 0.2, 0.24); }, { w: 1.6, h: 1.1, name: 'schaf' });
const sheepPaint = (P) => { plain('#3a3430')(P); P.layer((g) => { for (const [x, y] of [[-0.3, 0.6], [0.05, 0.7], [0.35, 0.6], [-0.1, 0.45], [0.2, 0.45]]) D.ell(g, x, y, 0.3, 0.27); }, '#f2ead6', { lip: 0.7, shadow: 0.8 }); P.layer((g) => { D.ell(g, -0.62, 0.68, 0.2, 0.24); }, '#3a3430', { lip: 0.3 }); };
for (const [x, z] of [[GK.x - 4.2, GK.z + 0.3], [GK.x - 3.2, GK.z + 1.4], [GK.x + 4.6, GK.z + 0.8]]) add(H.popup(sheepPts, sheepPaint, { x, z, yaw: 0, scale: 1.1 }));
// icebergs: round the hook's map, on Greenland's ice, along the coast, at the end
for (const [x, z, w, h, s, water] of [[HK.x - 6.2, HK.z - 0.5, 4.2, 4.4, 11, true], [HK.x + 6.0, HK.z - 0.2, 4.0, 4.8, 12, true], [HK.x - 4.6, HK.z + 4.6, 2.4, 2.0, 13, true], [HK.x + 4.4, HK.z + 4.4, 2.6, 2.4, 14, true],
  [HK.x - 7.0, HK.z - 4.0, 5.0, 6.2, 15, true], [HK.x + 7.4, HK.z - 4.4, 5.2, 6.6, 16, true], [HK.x + 3.0, HK.z + 7.4, 2.0, 1.5, 17, true],
  [GI.x - 7.0, GI.z - 2.4, 5.2, 5.6, 21, false], [GI.x + 7.2, GI.z - 1.8, 5.0, 5.0, 22, false], [GI.x + 5.4, GI.z + 3.6, 2.6, 2.4, 23, false], [GI.x - 6.4, GI.z + 3.0, 2.6, 2.2, 24, false],
  [GI.x + 3.0, GI.z - 5.0, 3.6, 3.4, 25, false], [GI.x - 3.4, GI.z - 5.4, 3.2, 3.0, 26, false], [GI.x + 1.5, GI.z + 9.0, 2.0, 1.6, 27, true],
  [GK.x - 7.4, GK.z - 4.2, 4.6, 4.0, 31, false], [GK.x + 7.6, GK.z - 4.0, 4.4, 4.4, 32, false], [GK.x + 6.4, GK.z + 7.0, 2.2, 1.8, 33, true],
  [SEA.x - 7.5, SEA.z - 4.0, 3.0, 2.8, 41, true],
  [E.x - 7.0, E.z - 1.0, 3.0, 3.2, 51, false], [E.x + 7.2, E.z - 1.4, 3.2, 3.4, 52, false]]) berg(x, z, w, h, s, water);
// the sea: rows of paper-theatre waves (the far rows taller and paler: they fill the top of the frame), small wave cards in front
const swellPts = (w, h, seed) => { const r = P2.rng(seed); const pk = [[-w / 2, 0]]; for (let x = -w / 2; x <= w / 2 + 1e-6; x += w / 14) pk.push([x, h * (0.72 + 0.28 * Math.abs(Math.sin(x * 0.9 + seed))) * (0.92 + r() * 0.08)]); pk.push([w / 2, 0]); return pk; };
const swellPaint = (pk, col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.1), 0.5); P.felt(0.4);
  P.layer((g) => { g.save(); g.beginPath(); pk.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.clip(); g.beginPath(); for (let i = 1; i < pk.length - 1; i++) { const [x, y] = pk[i]; g.moveTo(x - 0.6, y - 0.05); g.quadraticCurveTo(x, y + 0.25, x + 0.6, y - 0.05); g.lineTo(x + 0.6, y - 0.35); g.quadraticCurveTo(x, y - 0.1, x - 0.6, y - 0.35); g.closePath(); } g.fill(); g.restore(); }, '#eef4f4', { lip: 0.4, shadow: 0.5 });
  P.layer((g) => { g.lineWidth = 0.09; g.strokeStyle = P2.shade(col, 0.25); const r = P2.rng(5); for (let k = 0; k < 26; k++) { const x = pk[0][0] + 0.5 + r() * (pk[pk.length - 1][0] - pk[0][0] - 1), y = 0.4 + r() * (Math.max(0.3, pk[1][1] - 1)); g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 0.35, y + 0.18, x + 0.7, y); g.stroke(); } }, P2.shade(col, 0.25), { lip: 0, shadow: 0, shade: 0 });
  P.innerShade(P2.shade(col, -0.5), { alpha: 0.25, blurPx: 10 }); };
const swell = (c, dx, dz, w, h, col, seed) => { const pk = swellPts(w, h, seed); flatCard(P2.fromDrawing((g) => D.poly(g, pk), { w: w + 0.4, h: h + 0.4, name: 'dünung ' + seed }), swellPaint(pk, col), c.x + dx, c.z + dz, { res: 0.5 }); };
swell(SEA, 0, -3.2, 28, 1.2, '#6a94a7', 61); swell(SEA, 0.5, -6.5, 28, 2.8, '#6e97a9', 62); swell(SEA, -0.5, -10, 28, 5.2, '#7299ab', 63); swell(SEA, 0, -13.5, 28, 8.4, '#769cae', 64); swell(SEA, 0.4, -17, 28, 12.0, '#7a9fb0', 65);
const wavePts = (w) => P2.fromDrawing((g) => { D.rect(g, -w / 2, 0, w, 0.45); for (let x = -w / 2; x < w / 2 - 0.1; x += 0.8) D.ell(g, x + 0.4, 0.45, 0.42, 0.3); }, { w: w + 1.2, h: 0.9, name: 'welle' });
const wavePaint = (P) => { P.gradient(C.seaL, C.seaD, 0.5); P.felt(0.4); P.layer((g) => { for (let x = -7; x < 7; x += 0.8) { g.beginPath(); g.ellipse(x + 0.45, 0.62, 0.22, 0.09, 0, 0, 7); g.fill(); } }, '#f2f4ee', { lip: 0.3 }); };
for (const [c, x, z, w] of [[SEA, -1.0, 2.0, 10], [SEA, 3.0, 4.0, 8], [SEA, -3.5, 5.6, 7], [SEA, 2.4, -0.9, 9], [SEA, -2.6, -2.2, 8],
  [IS, 3.0, 7.0, 7], [IS, -2.5, 8.6, 8], [GK, -1.6, 4.0, 7], [GK, 1.8, 4.0, 7], [GK, -2.8, 5.4, 6], [GK, 2.8, 5.5, 6], [GK, 0.0, 6.9, 10], [HK, -1.5, 5.6, 7], [HK, 2.2, 6.4, 6]])
  add(H.popup(wavePts(w), wavePaint, { x: c.x + x, z: c.z + z, yaw: 0, res: 0.9 }));
// bushes of crowberry and willow scrub at the end field
const bushPrint = (col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.15), 0.3); P.felt(0.5); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.35, blurPx: 8 }); };
const bushPts = P2.fromDrawing((g) => { D.ell(g, -0.6, 1.0, 1.0, 1.0); D.ell(g, 0.6, 1.1, 1.05, 1.1); D.ell(g, 0, 1.6, 1.0, 0.95); D.rect(g, -1.4, 0, 2.8, 1.0); }, { w: 3.4, h: 2.8, name: 'busch' });
for (const [x, z] of [[E.x - 8, E.z - 4], [E.x + 8, E.z - 4], [IS.x - 8.8, IS.z - 3.0], [IS.x + 8.6, IS.z - 3.2]]) add(H.popup(bushPts, bushPrint('#5f7a46'), { x, z, yaw: 0.1, scale: 0.8 }));

// the big map (parchment on a stick): Greenland, white with ice, Iceland small to its south-east, the sea round them
const MAP_W = 6.2, MAP_H = 7.4, MAP_POST = 0.4;
const GRON = [[-1.6, 6.6], [-0.8, 7.0], [0.2, 7.12], [1.2, 7.02], [2.0, 6.74], [2.32, 6.2], [2.12, 5.6], [2.0, 5.0], [1.72, 4.4], [1.5, 3.8], [1.12, 3.1], [0.72, 2.5], [0.36, 1.95], [0.02, 1.45],
  [-0.2, 1.32], [-0.42, 1.62], [-0.62, 2.2], [-0.82, 2.9], [-1.02, 3.6], [-1.12, 4.3], [-1.42, 4.9], [-1.92, 5.4], [-2.32, 5.82], [-2.22, 6.22]];
const ICEL = [2.25, 2.35];
const mapPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, MAP_POST + 0.2); D.rect(g, -MAP_W / 2, MAP_POST, MAP_W, MAP_H, 0.04); }, { w: MAP_W + 0.2, h: MAP_POST + MAP_H + 0.1, name: 'karte' });
const mapPaint = (P) => { plain('#8a6440')(P); const x0 = -MAP_W / 2 + 0.18, y0 = MAP_POST + 0.18, w = MAP_W - 0.36, h = MAP_H - 0.36;
  const shrink = (pts, k, cx = 0.1, cy = 4.4) => pts.map(([x, y]) => [cx + (x - cx) * k, cy + (y - cy) * k]);
  P.layer((g) => { g.fillRect(-MAP_W / 2, MAP_POST, MAP_W, MAP_H); }, C.parch, { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(x0, y0, w, h); }, '#8db4c4', { lip: 0.4, shadow: 0.4 });
  P.layer((g) => { g.strokeStyle = '#6a98aa'; g.lineWidth = 0.05; for (const [x, y] of [[-2.4, 2.0], [-1.8, 1.2], [1.2, 1.4], [-2.6, 3.6], [2.0, 4.0], [1.6, 0.9], [-2.2, 6.8]]) { g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 0.15, y + 0.1, x + 0.3, y); g.quadraticCurveTo(x + 0.45, y - 0.1, x + 0.6, y); g.stroke(); } }, '#6a98aa', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { D.poly(g, GRON); }, '#f4f7f7', { lip: 0.8, shadow: 0.9 });
  P.layer((g) => { D.poly(g, shrink(GRON, 0.74)); }, '#d6e4ea', { lip: 0.4, shadow: 0.4 });
  P.layer((g) => { D.poly(g, shrink(GRON, 0.44)); }, '#bcd2dc', { lip: 0.3, shadow: 0.3 });
  P.layer((g) => { for (const [x, y, s] of [[-0.6, 5.6, 0.34], [0.5, 5.9, 0.4], [1.2, 5.2, 0.3], [0.0, 4.6, 0.36], [0.6, 3.8, 0.3], [-0.4, 3.4, 0.28], [0.3, 2.8, 0.24], [-1.2, 6.2, 0.26]]) D.poly(g, [[x - s * 0.7, y], [x, y + s], [x + s * 0.7, y]]); }, '#f6f8f8', { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { D.ell(g, ICEL[0], ICEL[1], 0.42, 0.26); }, '#b5c48e', { lip: 0.6, shadow: 0.7 });
  P.layer((g) => { g.lineWidth = 0.05; g.strokeRect(-MAP_W / 2 + 0.1, MAP_POST + 0.1, MAP_W - 0.2, MAP_H - 0.2); }, C.sepia, { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { const cx = -2.35, cy = 1.25; D.poly(g, [[cx, cy + 0.42], [cx + 0.1, cy], [cx, cy - 0.42], [cx - 0.1, cy]]); D.poly(g, [[cx + 0.42, cy], [cx, cy + 0.1], [cx - 0.42, cy], [cx, cy - 0.1]]); }, C.sepia, { lip: 0.2 }); };
// the far ice coast (pops on "Insel" when Erik finds Greenland)
const COAST = [[-5.4, 0], [-5.4, 3.0], [-4.4, 3.8], [-2.8, 4.4], [-1.0, 4.9], [0.8, 4.6], [2.4, 5.1], [3.8, 4.2], [4.8, 2.8], [5.4, 1.6], [5.4, 0]];
const coastPts = P2.fromDrawing((g) => D.poly(g, COAST), { w: 11.2, h: 5.5, name: 'eiskueste' });
const coastPaint = (P) => { P.gradient('#f6f8f8', C.iceB, 0.5); P.felt(0.4);
  P.layer((g) => { for (let x = -5.0; x < 5.2; x += 0.7) D.poly(g, [[x, 0.3], [x + 0.35, 0.3], [x + 0.25, 2.2 + Math.sin(x * 1.7) * 0.5], [x + 0.08, 2.0 + Math.sin(x * 1.7) * 0.5]]); }, C.iceB, { lip: 0.4, shadow: 0.5 });
  P.layer((g) => { g.beginPath(); g.moveTo(-5.4, 3.0); COAST.slice(2, -2).forEach(([x, y]) => g.lineTo(x, y)); g.lineTo(5.4, 1.6); g.lineTo(4.4, 2.2); g.lineTo(2.4, 3.6); g.lineTo(0.6, 3.4); g.lineTo(-1.2, 3.6); g.lineTo(-3.4, 3.0); g.closePath(); g.fill(); }, '#fbfcfc', { lip: 0.8, shadow: 0.6 });
  P.layer((g) => { g.fillRect(-6, 0, 12, 0.4); }, C.seaD, { lip: 0.5, shadow: 0.4 });
  P.innerShade(C.iceDD, { alpha: 0.25, blurPx: 10 }); };
// the podcast logo on a stick
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const logoPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); };

// ---------------------------------------------------------------- the staged cast, scene by scene
const ship = (crew, x, z, s, name) => { const sp = shipPiece({ crew }, name); return piece(sp[0], sp[1], x, z, 0.0, { res: 1.1, scale: s }); };
const CREW_E = [{ x: 1.6, erik: true }, { x: -0.9, hair: '#d8b060' }];
const crewF = (i) => [{ x: 1.5, hair: ['#5a3a22', '#d8b060', '#8a5a2a', '#3a2a1e', '#a8683a'][i % 5] }, { x: -0.5, scarf: ['#efe4cc', '#d8c8a0', '#c9a050'][i % 3] }, { x: -1.6, hair: ['#7a4a2a', '#3a2a1e', '#d8b060'][i % 3] }];
// hook (the map in the sea): Greenland, much ice, the shimmering sign "Groenland"; "Trick" -> "!"
const H_map = piece(mapPts, mapPaint, HK.x, HK.z - 1.0, 0.0, { res: 1.3 });
const H_gron = sign(['Grönland'], { w: 4.4, h: 1.35, post: 0.35, size: 0.86, col: C.navy, ink: C.goldL, accent: C.gold, glint: '#f6efe0' }, HK.x + 0.1, HK.z + 1.3, 0.0, { res: 1.4 });
const STARS = [[-2.7, 0.9, 2.0, 0.42], [2.75, 1.0, 1.7, 0.36], [1.7, 0.7, 2.7, 0.3]].map(([dx, dz, lift, r], i) => piece(starPts(lift, r, 'stern ' + i), starPaint(lift, r), HK.x + dx, HK.z + dz, 0.0, { res: 1.6 }));
const H_trick = disc('!', 0.66, 3.1, C.red, HK.x - 2.45, HK.z + 0.1, 0.03);
// erik (Iceland): Erik before the turf houses, the boat at the shore; "Erik" -> "Erik der Rote", "Island" -> its sign
const H_erik1 = stand(erik('down'), IS.x - 0.7, IS.z + 1.8, 0.03);
const H_nameE = sign(['Erik der Rote'], { w: 4.0, h: 1.05, post: 4.7, size: 0.58, accent: C.red }, IS.x - 0.6, IS.z + 1.2, 0.0);
const H_island = sign(['Island'], { w: 2.6, h: 1.0, post: 5.2, size: 0.62, accent: C.green }, IS.x + 2.2, IS.z - 0.8, -0.03);
const H_boot = ship([], IS.x + 1.0, IS.z + 6.0, 0.5, 'boot');
// verbannt: an Icelander points out to sea, Erik walks to his boat; "drei" -> "3 Jahre"
const H_alt = stand(person('Islaender', { ...FOLK[3], arms: 'point', beard: '#d8d0c4', hair: '#d8d0c4', mouth: 'smile' }), IS.x - 2.3, IS.z + 2.6, 0.04);
const H_erik2 = stand(erik('down'), IS.x - 0.4, IS.z + 3.4, 0.03);
const H_3 = sign(['3 Jahre'], { w: 2.8, h: 1.1, post: 5.0, size: 0.66, accent: C.red }, IS.x - 1.8, IS.z + 0.9, 0.03);
// segeln (the open sea): Erik's ship sails west (left); "Westen" -> an arrow; "Insel" -> the ice coast and "Groesste Insel der Welt"
const H_shipE = ship(CREW_E, SEA.x + 1.2, SEA.z + 1.0, 0.72, 'schiff erik');
const H_west = arrow('Westen', -1, { w: 2.7, h: 1.0, post: 1.0, accent: C.blue }, SEA.x - 1.4, SEA.z + 3.6, 0.03);
const H_coast = piece(coastPts, coastPaint, SEA.x - 0.8, SEA.z - 4.6, 0.0, { res: 0.9, scale: 0.7 });
const H_groesste = sign(['Größte Insel', 'der Welt'], { w: 3.4, h: 1.6, post: 3.4, size: 0.52, accent: C.iceDD }, SEA.x - 1.6, SEA.z - 3.6, 0.0);
// eis (Greenland's ice): Erik dismayed among icebergs; "Eis" -> its sign
const H_erik4 = stand(erik('open', 'o'), GI.x - 1.2, GI.z + 2.2, 0.03);
const H_eis = sign(['Eis'], { w: 2.0, h: 1.05, post: 4.6, size: 0.74, col: '#eef4f6', accent: C.iceDD }, GI.x + 1.9, GI.z + 1.2, -0.03);
// allein: Erik alone, far up on the ice (the follow animation sits below him); "allein" -> its sign
const H_erik5 = stand(erik('down'), GI.x + 0.2, GI.z - 2.4, 0.03);
const H_allein = sign(['allein'], { w: 2.4, h: 1.0, post: 4.3, size: 0.62, accent: C.iceDD }, GI.x + 2.6, GI.z - 3.0, -0.03);
// siedler: Erik thinks of settlers; "Siedler" -> the thought bubble with two families
const H_erik6 = stand(erik('down'), GI.x - 2.3, GI.z + 2.2, 0.03);
const BR = 2.0, BL = 3.6;
const H_bubble1 = piece(bubblePts(BR, BL, 'gedanke siedler'), bubblePaint(BR, BL, innerSiedler), GI.x + 1.1, GI.z + 1.0, 0.0, { res: 1.3 });
// name: Erik names the land; "Gruenland" -> the green sign
const H_erik7 = stand(erik('open'), GI.x - 1.9, GI.z + 2.2, 0.03);
const H_gruen = sign(['Grünland'], { w: 3.8, h: 1.3, post: 4.0, size: 0.76, col: C.green, ink: '#f6efe0', accent: C.goldL, glint: C.goldL }, GI.x + 1.4, GI.z + 1.2, -0.03, { res: 1.4 });
// wiesen: the meadow bubble ("Wiesen"), cow and sheep ("Tiere"); the green sign stands low in front
const H_erik8 = stand(erik('down'), GI.x - 2.6, GI.z + 2.0, 0.03);
const WR = 2.1, WL = 3.6;
const H_bubble2 = piece(bubblePts(WR, WL, 'gedanke wiese'), bubblePaint(WR, WL, innerWiese), GI.x + 1.2, GI.z + 0.4, 0.0, { res: 1.3 });
const H_tiere = piece(animalsPts, animalsPaint, GI.x + 1.2, GI.z + 0.75, 0.0, { res: 1.6 });
const H_gruen2 = sign(['Grünland'], { w: 3.4, h: 1.1, post: 0.35, size: 0.66, col: C.green, ink: '#f6efe0', accent: C.goldL }, GI.x + 0.0, GI.z + 3.9, 0.0);
// erzaehlen (Iceland): Erik tells everyone; "erzaehlt" -> the listeners; "ueberall" -> the green placard
const H_erik3 = stand(erik('open'), IS.x - 2.1, IS.z + 1.6, 0.04);
const LISTEN = [[FOLK[0], 0.4, 2.7, 0.92], [FOLK[1], 1.7, 1.9, 0.96], [FOLK[2], 2.9, 2.9, 0.9], [FOLK[5], 1.3, 3.9, 0.66]]
  .map(([o, x, z, s], i) => stand(person('Zuhoerer ' + i, { ...o, arms: 'down', mouth: 'o' }), IS.x + x, IS.z + z, -0.03 * (i % 2 ? -1 : 1), { scale: s }));
const H_gr2 = sign(['Grünland'], { w: 2.8, h: 1.0, post: 3.6, size: 0.6, col: C.green, ink: '#f6efe0', accent: C.goldL }, IS.x - 0.7, IS.z + 0.9, 0.03);
// schiffe (the open sea): Erik's ship leads, the fleet pops on "Schiffe"; "fuenfundzwanzig" -> "25"
const H_shipE2 = ship(CREW_E, SEA.x + 1.7, SEA.z + 0.8, 0.66, 'schiff erik 2');
const FLEET = [[-1.5, -1.4, 0.52], [3.0, -2.2, 0.48], [0.0, -3.8, 0.44], [2.2, -5.6, 0.4], [-2.4, -5.0, 0.4]].map(([x, z, s], i) => ship(crewF(i), SEA.x + x, SEA.z + z, s, 'flotte ' + i));
const H_25 = sign(['25'], { w: 2.0, h: 1.1, post: 0.35, size: 0.86, col: '#f6efe0', accent: C.red }, SEA.x - 1.7, SEA.z + 3.4, 0.0);
// ankunft (Greenland's coast): the ships in front of the houses; "vierzehn" -> "14" (two ships slip away behind the waves);
// "fuenfhundert" -> "500 Jahre"
const H_erik10 = stand(erik('open'), GK.x - 0.6, GK.z + 1.0, 0.03, { scale: 0.92 });
const SETTLE = [[FOLK[4], 0.9, 0.6, 0.86], [FOLK[1], 2.2, 1.1, 0.9]].map(([o, x, z, s], i) => stand(person('Siedler ' + i, { ...o, arms: 'down' }), GK.x + x, GK.z + z, 0.03, { scale: s }));
const ARRIVE = [[-1.4, 3.5, 0.36, 1], [1.5, 3.4, 0.36, 1], [-2.3, 4.9, 0.38, 0], [2.4, 5.0, 0.38, 0], [0.0, 6.3, 0.46, 0]]
  .map(([x, z, s, gone], i) => { const h = ship(crewF(i + 2), GK.x + x, GK.z + z, s, 'ankunft ' + i); h.gone = gone; return h; });
const H_14 = sign(['14'], { w: 1.8, h: 1.1, post: 3.6, size: 0.86, col: '#f6efe0', accent: C.green }, GK.x - 2.7, GK.z + 0.9, 0.03);
const H_500 = sign(['500 Jahre'], { w: 3.1, h: 1.1, post: 4.6, size: 0.64, accent: C.gold }, GK.x + 2.6, GK.z - 0.4, -0.03);
// frage (Greenland's ice): Erik with the green sign; "dich" -> "?"
const H_erik9 = stand(erik('down'), GI.x - 1.5, GI.z + 2.4, 0.03);
const H_frage = disc('?', 0.8, 5.3, '#1f4f7a', GI.x - 0.1, GI.z + 0.5, 0.03, { res: 1.4 });
// cta: Erik with "Die Wikinger", his ship, the podcast logo, "Link in der Bio"
const H_erikZ = stand(erik('down'), E.x - 1.9, E.z + 1.8, 0.03);
const H_wiki = sign(['Die Wikinger'], { w: 3.8, h: 1.05, post: 4.7, size: 0.58, accent: C.red }, E.x - 1.8, E.z + 1.2, 0.0);
const H_shipZ = ship(CREW_E, E.x + 2.6, E.z + 1.0, 0.5, 'schiff ende');
const H_logo = piece(logoPts, logoPaint, E.x + 0.4, E.z - 1.8, 0.0, { res: 2.2 });
const H_bio = sign(['Link in der Bio'], { w: 5.0, h: 1.25, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.blue }, E.x - 0.3, E.z + 4.4, 0.0);

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 34, wind: [0.4, 0.2] });
life.motes({ count: 50, colors: ['#f6eedc', '#e2d6bc'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(HK.x, 0, HK.z + 1);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));
// snow: only on the ice (its box follows the camera there, elsewhere it waits far off the page)
const snow = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 12, wind: [0.3, 0.1] });
snow.motes({ count: 70, colors: ['#ffffff', '#eef2f6'], size: [0.04, 0.07], speed: [0.2, 0.5], height: [0.4, 5.0], rise: -0.25 });
const FAR = new THREE.Vector3(0, -200, -400);
snow.reset(LIFE0); H.onRestart(() => snow.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_map, H_gron];
H.cue(0.05, () => {
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  for (const h of FIRST) H.fold(h, true, 0.3);
});
// [handle, cue (film time, null = stands from the pre-roll), visible from, visible until]
const pre = (h, id, until = id) => [h, S0(id) - 0.6, S0(id), S1(until)];        // stands silently when the shot opens
const pop = (h, id, key, lead = LEAD, until = id) => [h, Math.max(V(id, key, lead), S0(id) + 0.08), 0, S1(until)];   // pops on its word (paper sound), never before the cut
const quiet = (e) => { e.quiet = true; return e; };                               // rises on its word without a paper sound
const HOOK = (h) => [h, null, 0, S1('hook')];
const T_GONE = V('ankunft', 'vierzehn', 0) + 0.4;   // two ships slip away behind the waves after "vierzehn"
const STAGED = [
  // enno 05.12.: not everything pops. Figures and setting already stand at the cut; only what the voice newly brings in pops on its word.
  HOOK(H_map), HOOK(H_gron), pop(STARS[0], 'hook', 'groenland'), quiet(pop(STARS[1], 'hook', 'groenland', 0.0)), quiet(pop(STARS[2], 'hook', 'groenland', -0.1)), pop(H_trick, 'hook', 'trick'),
  pre(H_erik1, 'erik'), pre(H_boot, 'erik', 'verbannt'), pop(H_nameE, 'erik', 'erik'), pop(H_island, 'erik', 'island', LEAD, 'verbannt'),
  pre(H_alt, 'verbannt'), pre(H_erik2, 'verbannt'), pop(H_3, 'verbannt', 'drei'),
  pre(H_shipE, 'segeln'), pop(H_west, 'segeln', 'westen'), pop(H_coast, 'segeln', 'insel'), quiet(pop(H_groesste, 'segeln', 'insel', -0.15)),
  pre(H_erik4, 'eis'), pop(H_eis, 'eis', 'eis'),
  pre(H_erik5, 'allein'), pop(H_allein, 'allein', 'allein'),
  pre(H_erik6, 'siedler'), pop(H_bubble1, 'siedler', 'siedler'),
  pre(H_erik7, 'name'), pop(H_gruen, 'name', 'gruenland'),
  pre(H_erik8, 'wiesen'), pre(H_gruen2, 'wiesen'), pop(H_bubble2, 'wiesen', 'wiesen'), pop(H_tiere, 'wiesen', 'tiere'),
  pre(H_erik3, 'erzaehlen'), [H_island, S0('erzaehlen') - 0.6, S0('erzaehlen'), S1('erzaehlen')],
  pop(LISTEN[0], 'erzaehlen', 'erzaehlt'), ...LISTEN.slice(1).map((h, i) => quiet(pop(h, 'erzaehlen', 'erzaehlt', -0.1 - i * 0.09))), pop(H_gr2, 'erzaehlen', 'ueberall'),
  pre(H_shipE2, 'schiffe'), pop(H_25, 'schiffe', 'fuenfundzwanzig'), pop(FLEET[0], 'schiffe', 'schiffe'), ...FLEET.slice(1).map((h, i) => quiet(pop(h, 'schiffe', 'schiffe', -0.06 - i * 0.07))),
  pre(H_erik10, 'ankunft'), ...SETTLE.map((h) => pre(h, 'ankunft')), ...ARRIVE.map((h) => (h.gone ? [h, S0('ankunft') - 0.6, S0('ankunft'), T_GONE + 1.7] : pre(h, 'ankunft'))),
  pop(H_14, 'ankunft', 'vierzehn'), pop(H_500, 'ankunft', 'fuenfhundert'),
  ...(SC.frage ? [pre(H_erik9, 'frage'), [H_gruen, S0('frage') - 0.6, S0('frage'), S1('frage')], pop(H_frage, 'frage', 'dich')] : []),   // the question is optional
  [H_erikZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_wiki, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_shipZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1],
  [H_logo, V('cta', 'podcast', LEAD + 0.1), 0, S1('cta') + 1], [H_bio, Math.max(V('cta', 'link', LEAD), V('cta', 'podcast', LEAD + 0.1) + 0.45), 0, S1('cta') + 1],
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
const ease = (x) => x * x * (3 - 2 * x);
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
const hop = (t, a, d = 0.42, hgt = 0.45) => (t > a && t < a + d ? Math.sin((t - a) / d * Math.PI) * hgt : 0);
const bob = (t, f = 3.2, a = 0.05) => a * Math.abs(Math.sin(t * f));
const rockY = (t, ph) => 0.06 * Math.sin(t * 1.7 + ph);
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // hook: the stars twinkle (a little hop each, in turn, and a small turn on their stick)
  STARS.forEach((h, i) => { place(h, 0, 0, 0.12 * Math.max(0, Math.sin(t * 3.1 + i * 2.1))); h.group.rotation.y = 0.28 * Math.sin(t * 2.3 + i * 1.7); });
  // verbannt: Erik walks towards the boat
  { const k = ease(lin(S0('verbannt'), S1('verbannt'), t)) * 1.5; place(H_erik2, k, 0.25 * k, bob(t, 3.4, 0.06)); }
  place(H_boot, 0, 0, rockY(t, 0));
  // the ships rock; segeln and schiffe: they sail west (left)
  { const k = lin(S0('segeln'), S1('segeln'), t) * 1.6; place(H_shipE, -k, 0, rockY(t, 1)); }
  { const k = lin(S0('schiffe'), S1('schiffe'), t); place(H_shipE2, -0.6 * k, 0, rockY(t, 2)); FLEET.forEach((h, i) => place(h, -(0.4 + 0.05 * i) * k, 0, rockY(t, 3 + i))); }
  // ankunft: the ships come in towards the coast; two slip away down behind the waves after "vierzehn"
  ARRIVE.forEach((h, i) => { const k = lin(S0('ankunft'), S1('ankunft'), t); if (h.gone) { const g = ease(lin(T_GONE, T_GONE + 1.6, t)); place(h, 0, -0.4 * k - 1.0 * g, rockY(t, 5 + i) - 3.0 * g); }
    else place(h, 0, -0.5 * k, rockY(t, 5 + i)); });
  place(H_shipZ, 0, 0, rockY(t, 9));
  // erzaehlen: the listeners nod; name: Erik hops when he names the land; cta: Erik hops on "Podcast"
  LISTEN.forEach((h, i) => place(h, 0, 0, hop(t, V('erzaehlen', 'erzaehlt', 0) + 0.55 + i * 0.13, 0.4, 0.22)));
  place(H_erik7, 0, 0, hop(t, V('name', 'gruenland', 0) + 0.15, 0.45, 0.3));
  place(H_erik3, 0, 0, bob(t, 2.2, 0.04));
  place(H_frage, 0, 0, 0.1 * Math.sin(t * 2.4));
  place(H_erikZ, 0, 0, hop(t, V('cta', 'podcast', 0.0), 0.45, 0.3));
  life.update(dt, LIFE_AT.current);
  snow.update(dt, SNOWY.has(LIFE_AT.id) ? LIFE_AT.current : FAR);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',      [HK.x + 0.0, 3.7, HK.z + 0.4], 0.0, 20, 21.5, 20.5, 'frost'],
  ['erik',      [IS.x + 0.3, 3.2, IS.z + 1.8], 0.02, 22, 20.5, 19.5, 'day'],
  ['verbannt',  [IS.x + 0.2, 3.0, IS.z + 3.0], -0.02, 22, 22.0, 21.0, 'day'],
  ['segeln',    [SEA.x + 0.0, 2.9, SEA.z + 1.2], 0.02, 22, 22.0, 21.0, 'day'],
  ['eis',       [GI.x + 0.3, 3.2, GI.z + 1.8], 0.0, 22, 23.0, 22.0, 'frost'],
  ['allein',    [GI.x + 0.6, 3.4, GI.z + 0.4], 0.02, 22, 27.0, 26.0, 'frost'],
  ['siedler',   [GI.x + 0.0, 3.7, GI.z + 1.8], -0.02, 22, 23.0, 22.0, 'frost'],
  ['name',      [GI.x + 0.0, 3.4, GI.z + 1.8], 0.02, 22, 22.5, 21.5, 'frost'],
  ['wiesen',    [GI.x + 0.0, 3.8, GI.z + 1.8], 0.0, 22, 24.0, 23.0, 'frost'],
  ['erzaehlen', [IS.x + 0.3, 3.2, IS.z + 2.0], -0.02, 22, 22.0, 21.0, 'day'],
  ['schiffe',   [SEA.x + 0.2, 2.9, SEA.z + 0.4], 0.0, 22, 24.0, 23.0, 'day'],
  ['ankunft',   [GK.x + 0.0, 2.8, GK.z + 2.4], 0.02, 24, 25.0, 24.0, 'frost'],
  ['frage',     [GI.x + 0.0, 3.4, GI.z + 2.0], 0.03, 22, 21.5, 20.5, 'frost'],
  ['cta',       [E.x + 0.2, 3.6, E.z + 1.0], 0.0, 24, 25.0, 24.0, 'day'],
];
const SNOWY = new Set(['hook', 'eis', 'allein', 'siedler', 'name', 'wiesen', 'frage']);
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
window.__NAMED = { H_map, H_gron, STARS, H_trick, H_erik1, H_nameE, H_island, H_boot, H_alt, H_erik2, H_3, H_shipE, H_west, H_coast, H_groesste,
  H_erik4, H_eis, H_erik5, H_allein, H_erik6, H_bubble1, H_erik7, H_gruen, H_erik8, H_bubble2, H_tiere, H_gruen2, H_erik3, LISTEN, H_gr2,
  H_shipE2, FLEET, H_25, H_erik10, SETTLE, ARRIVE, H_14, H_500, H_erik9, H_frage, H_erikZ, H_wiki, H_shipZ, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
