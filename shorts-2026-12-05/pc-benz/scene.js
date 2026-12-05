// Bertha Benz faehrt heimlich los - Papercraft-Short 05.12. (key benz), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-curie. Alle Zeiten kommen aus data/timeline.json
// (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den
// Stichwoertern (Papiergeraeusch nur dort).
//
// PAPER SPEC
// BRIEF   Mannheim 1888: Kopfsteinpflaster, Fachwerkhaeuser, Carls Werkstatt. Der dreiraedrige Patent-Motorwagen (zwei
//         grosse Speichenraeder hinten, ein kleines vorn, Sitzbank, Lenkkurbel, liegendes Schwungrad hinten). Bertha im
//         dunkelblauen Kleid mit Hut (Hutnadel), zwei Soehne mit Muetzen. Landstrasse mit Feldern und Baeumen, eine
//         Apotheke (Flasche "Ligroin"), eine verstopfte Leitung, ein Kabel, ein Schuster an den Bremsen, Pforzheim am Abend.
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: Bertha faehrt im Motorwagen ueber die Landstrasse.
// STOCK   Karton, Packpapier, Pflaster grau, Felder gruen/ocker.
// PALETTE Papier #d9cdb4, Pflaster #a8a196/#8c857a, Strasse #c8a878, Wiese #8faa5a, Feld #d8b85a, Kleid #343a5e,
//         Haut #ecc8a2, Haar #5a3a26, Anzug #3a3530, Wagen #2e2a26, Speichen #d8c49a, Messing #c9a046, Holz #8f6a44,
//         Apotheke #3f7a5a, Flasche #7a4a22, Rot #c0392b, Abendlicht (dusk).
// LIGHT   weiches Tageslicht von links (Fill 0,9); dusk fuer "heimlich" (frueh morgens) und "Am Abend".
// LENS    fov 26 (kurze Seite), Pitch 18-26, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Pflaster in Mannheim und Pforzheim, Landstrasse zwischen Feldern, Apotheken-Fliesen, helles Feld am Schluss.
// MOTION  Welt + Hauptfiguren stehen beim Schnitt schon; nur 1-2 neue Dinge pro Satz poppen auf ihrem Stichwort auf (enno 05.12.); der Wagen faehrt (hook, soehne, ankunft).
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
  ground: '#d9cdb4', washA: '#d2c4a6', washB: '#e4d9c2', cob: '#a8a196', cobD: '#8c857a', road: '#c8a878', roadD: '#a88a5c',
  grass: '#8faa5a', grassD: '#6f8a42', field: '#d8b85a', ink: '#2e2118', dress: '#343a5e', dressL: '#4a5280', collar: '#f1ebe0',
  hair: '#5a3a26', skin: '#ecc8a2', suit: '#3a3530', beard: '#4a3a2a', car: '#2e2a26', spoke: '#d8c49a', brass: '#c9a046',
  wood: '#8f6a44', woodD: '#5e4430', apo: '#3f7a5a', bottle: '#7a4a22', red: '#c0392b', plaster: '#e8dcc0', beam: '#5a3e2a',
  roof: '#9a4a32', blue: '#2f5f9a', gold: '#d4a940', leather: '#8a5a32', cream: '#f6efe0', pink: '#e8a0b0',
};
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30,
  bounds: { x0: -56, x1: 46, z0: -24, z1: 44 },
  view: { yaw: 0, pitch: 28, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff4e2', keyIntensity: 3.0, fill: '#efe6d6', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4eee2', ground: '#c8b89a' },
  lens: { haze: '#e2d8c4', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(1888);

// areas
const TOWN = { x: 0, z: 0 }, ROAD = { x: -30, z: 2 }, APO = { x: 28, z: 0 }, PFZ = { x: 30, z: 31 }, END = { x: 6, z: 26 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  const cobbles = (cx, cz, w, d) => {
    torn([[cx - w, cz - d], [cx + w, cz - d], [cx + w, cz + d], [cx - w, cz + d]], C.cob, 'rgba(255,245,225,0.45)');
    for (let z = cz - d + 0.2; z < cz + d - 0.2; z += 0.55) for (let x = cx - w + 0.2 + ((Math.round(z * 4) % 2) ? 0.3 : 0); x < cx + w - 0.3; x += 0.62) {
      g.fillStyle = P2.rgba(r() < 0.5 ? C.cobD : '#bdb6aa', 0.55); g.beginPath(); g.ellipse(X(x), Z(z), 0.27 * ppu, 0.2 * ppu, 0, 0, 7); g.fill(); }
  };
  cobbles(TOWN.x, TOWN.z, 13, 10); cobbles(PFZ.x, PFZ.z, 13, 8);
  // country road between fields
  torn([[ROAD.x - 22, ROAD.z - 10], [ROAD.x + 22, ROAD.z - 10], [ROAD.x + 22, ROAD.z + 10], [ROAD.x - 22, ROAD.z + 10]], C.grass, 'rgba(240,250,220,0.45)');
  for (let k = 0; k < 7; k++) { const x0 = ROAD.x - 20 + k * 6; torn([[x0, ROAD.z - 9], [x0 + 5, ROAD.z - 9], [x0 + 5, ROAD.z - 1], [x0, ROAD.z - 1]], k % 2 ? C.field : '#a8bd6a', 'rgba(255,250,230,0.4)'); }
  torn([[ROAD.x - 22, ROAD.z + 0.6], [ROAD.x + 22, ROAD.z + 0.6], [ROAD.x + 22, ROAD.z + 4.6], [ROAD.x - 22, ROAD.z + 4.6]], C.road, 'rgba(255,245,225,0.5)');
  for (let k = 0; k < 160; k++) { g.fillStyle = P2.rgba(C.roadD, 0.4); g.beginPath(); g.ellipse(X(ROAD.x - 21 + r() * 42), Z(ROAD.z + 0.8 + r() * 3.6), 0.07 * ppu, 0.05 * ppu, r() * 3, 0, 7); g.fill(); }
  g.strokeStyle = P2.rgba(C.roadD, 0.45); g.lineWidth = 0.12 * ppu;
  for (const dz of [1.9, 3.3]) { g.beginPath(); g.moveTo(X(ROAD.x - 21.5), Z(ROAD.z + dz)); g.lineTo(X(ROAD.x + 21.5), Z(ROAD.z + dz)); g.stroke(); }   // wheel ruts
  // pharmacy: stone tiles
  torn([[APO.x - 11, APO.z - 9], [APO.x + 11, APO.z - 9], [APO.x + 11, APO.z + 9], [APO.x - 11, APO.z + 9]], '#cfc3a8', 'rgba(255,245,225,0.45)');
  for (let x = APO.x - 10.5; x < APO.x + 10.5; x += 1.2) for (let z = APO.z - 8.5; z < APO.z + 8.5; z += 1.2) { g.fillStyle = P2.rgba(((Math.round(x) + Math.round(z)) % 2) ? '#b8ab90' : '#ddd2ba', 0.55); g.fillRect(X(x), Z(z), 1.1 * ppu, 1.1 * ppu); }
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
// Bertha's hat: small brim, crown, a red feather and the hat pin through it
function berthaHat(gg, ink, x, y) {
  gg.fillStyle = ink('#2a2440'); D.ell(gg, x, y, 0.44, 0.1); D.rect(gg, x - 0.24, y, 0.48, 0.26, 0.06);
  gg.fillStyle = ink('#a0303a'); D.poly(gg, [[x + 0.12, y + 0.2], [x + 0.5, y + 0.52], [x + 0.42, y + 0.6], [x + 0.06, y + 0.3]]);
  gg.fillStyle = ink('#d8d4cc', 'print'); D.rect(gg, x - 0.42, y + 0.12, 0.72, 0.035); D.ell(gg, x - 0.44, y + 0.135, 0.06, 0.06);
}
// Bertha, 1888, standing: long dark blue dress, white collar, hat
function berthaBody(gg, ink, { happy = true } = {}) {
  gg.fillStyle = ink(C.dress); D.poly(gg, [[-0.74, 0.05], [0.74, 0.05], [0.42, 1.95], [0.4, 2.62], [-0.4, 2.62], [-0.42, 1.95]]);
  gg.fillStyle = ink(C.dressL, 'print'); D.rect(gg, -0.6, 0.35, 1.2, 0.08); D.rect(gg, -0.42, 1.95, 0.84, 0.08);
  gg.fillStyle = ink(C.dress); D.rect(gg, -0.64, 1.55, 0.22, 1.0, 0.09); D.rect(gg, 0.42, 1.55, 0.22, 1.0, 0.09);
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.53, 1.52, 0.11, 0.11); D.ell(gg, 0.53, 1.52, 0.11, 0.11);
  gg.fillStyle = ink(C.collar); D.poly(gg, [[-0.26, 2.62], [0.26, 2.62], [0.12, 2.44], [-0.12, 2.44]]);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.58, 0.2, 0.18); D.ell(gg, 0, 3.0, 0.3, 0.36);
  gg.fillStyle = ink(C.hair); D.ell(gg, 0, 3.2, 0.33, 0.16); D.ell(gg, -0.27, 3.06, 0.09, 0.14); D.ell(gg, 0.27, 3.06, 0.09, 0.14);
  berthaHat(gg, ink, 0, 3.3);
  eyes(gg, ink, 2.98, 0.11); if (happy) smile(gg, ink, 2.82); else flat(gg, ink, 2.82);
}
// Carl Benz: dark suit, full beard
function drawCarl(gg, ink) {
  gg.fillStyle = ink(C.suit); D.rect(gg, -0.34, 0.1, 0.28, 1.25, 0.08); D.rect(gg, 0.06, 0.1, 0.28, 1.25, 0.08);
  gg.fillStyle = ink('#1f1a16'); D.rect(gg, -0.4, 0, 0.36, 0.18, 0.08); D.rect(gg, 0.04, 0, 0.36, 0.18, 0.08);
  gg.fillStyle = ink(C.suit); D.rect(gg, -0.58, 1.2, 1.16, 1.6, 0.18);
  gg.fillStyle = ink(C.collar); D.poly(gg, [[-0.2, 2.8], [0.2, 2.8], [0, 2.3]]);
  gg.fillStyle = ink(C.suit); D.rect(gg, -0.8, 1.5, 0.22, 1.2, 0.09); D.rect(gg, 0.58, 1.5, 0.22, 1.2, 0.09);
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.69, 1.48, 0.11, 0.11); D.ell(gg, 0.69, 1.48, 0.11, 0.11); D.ell(gg, 0, 3.12, 0.32, 0.38);
  gg.fillStyle = ink(C.beard); D.poly(gg, [[-0.32, 3.02], [0.32, 3.02], [0.24, 2.6], [0, 2.46], [-0.24, 2.6]]); D.ell(gg, 0, 3.42, 0.3, 0.12);
  gg.fillStyle = ink(C.skin, 'print'); D.rect(gg, -0.1, 2.86, 0.2, 0.05);
  eyes(gg, ink, 3.16, 0.11);
}
// a townsperson; nose: one hand pinches the nose (it stinks)
function person(gg, ink, { coat = '#6a5a4a', legs = '#4a4038', hat = '#3a3028', skirt = false, nose = false, cap = false, apron = null, hair = '#5a4030' } = {}) {
  if (skirt) { gg.fillStyle = ink(coat); D.poly(gg, [[-0.66, 0.05], [0.66, 0.05], [0.4, 1.9], [-0.4, 1.9]]); }
  else { gg.fillStyle = ink(legs); D.rect(gg, -0.32, 0.1, 0.26, 1.2, 0.08); D.rect(gg, 0.06, 0.1, 0.26, 1.2, 0.08);
    gg.fillStyle = ink('#2a2420'); D.rect(gg, -0.38, 0, 0.34, 0.18, 0.08); D.rect(gg, 0.04, 0, 0.34, 0.18, 0.08); }
  gg.fillStyle = ink(coat); D.rect(gg, -0.54, 1.2, 1.08, 1.6, 0.18);
  if (apron) { gg.fillStyle = ink(apron); D.rect(gg, -0.4, 0.7, 0.8, 1.85, 0.1); }
  gg.fillStyle = ink(coat); D.rect(gg, -0.76, 1.55, 0.22, 1.15, 0.09);
  if (nose) D.poly(gg, [[0.42, 2.62], [0.62, 2.5], [0.26, 2.9], [0.08, 2.82]]); else D.rect(gg, 0.54, 1.55, 0.22, 1.15, 0.09);
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.65, 1.52, 0.11, 0.11); D.rect(gg, -0.1, 2.76, 0.2, 0.14); D.ell(gg, 0, 3.12, 0.31, 0.37);
  gg.fillStyle = ink(hair); D.ell(gg, 0, 3.36, 0.3, 0.13);
  if (cap) { gg.fillStyle = ink(hat); D.ell(gg, 0, 3.44, 0.34, 0.16); D.rect(gg, 0, 3.36, 0.44, 0.08, 0.03); }
  else if (skirt) { gg.fillStyle = ink(hat); D.ell(gg, 0, 3.4, 0.38, 0.22); }
  else { gg.fillStyle = ink(hat); D.ell(gg, 0, 3.42, 0.44, 0.07); D.rect(gg, -0.26, 3.42, 0.52, 0.3, 0.06); }
  eyes(gg, ink, 3.14, 0.11);
  if (nose) { gg.fillStyle = ink(C.skin); D.ell(gg, 0.02, 3.0, 0.12, 0.11); gg.fillStyle = ink('#3a2a1e', 'print'); D.rect(gg, -0.2, 3.22, 0.14, 0.035); D.rect(gg, 0.06, 3.22, 0.14, 0.035); }
  else flat(gg, ink, 2.9);
  if (!nose) { gg.fillStyle = ink(C.skin); D.ell(gg, 0.65, 1.52, 0.11, 0.11); }
}
const bertha = () => figure('Bertha', (gg, ink) => berthaBody(gg, ink), { h: 3.95, side: C.dress });
const carl = (tag = null) => figure('Carl', drawCarl, { h: 3.85, side: C.suit, tag, tagW: 3.6 });
const townie = (o, name = 'Leute') => figure(name, (gg, ink) => person(gg, ink, o), { h: 3.8, side: o.coat });

// ---------------------------------------------------------------- the car: Benz Patent-Motorwagen, side view, driving right
// riders: 0 = empty, 1 = Bertha, 3 = Bertha + her two sons
function carPiece(riders = 0, name = 'wagen') {
  return P2.drawnPiece((gg, ink) => {
    const wheel = (x, y, r, n) => {
      gg.fillStyle = ink(C.car); D.ell(gg, x, y, r, r);
      gg.fillStyle = ink(C.spoke); D.ell(gg, x, y, r * 0.84, r * 0.84);
      gg.fillStyle = ink(C.car, 'print');
      for (let k = 0; k < n; k++) { const a = k * Math.PI / n, c = Math.cos(a), s = Math.sin(a), t = 0.035;
        D.poly(gg, [[x - c * r * 0.84 - s * t, y - s * r * 0.84 + c * t], [x + c * r * 0.84 - s * t, y + s * r * 0.84 + c * t], [x + c * r * 0.84 + s * t, y + s * r * 0.84 - c * t], [x - c * r * 0.84 + s * t, y - s * r * 0.84 - c * t]]); }
      gg.fillStyle = ink(C.brass, 'print'); D.ell(gg, x, y, r * 0.16, r * 0.16);
    };
    // frame: rails from the rear axle to the front fork
    gg.fillStyle = ink(C.car); D.poly(gg, [[-2.1, 1.05], [1.55, 1.1], [1.6, 1.28], [-2.1, 1.3]]);
    D.poly(gg, [[1.45, 1.2], [1.65, 1.2], [2.05, 0.55], [1.9, 0.5]]);                                             // front fork
    // engine + horizontal flywheel at the back
    gg.fillStyle = ink('#4a4440'); D.rect(gg, -2.45, 1.2, 0.95, 0.85, 0.08);
    gg.fillStyle = ink(C.brass); D.ell(gg, -1.95, 1.08, 0.78, 0.13);
    gg.fillStyle = ink('#6a625a', 'print'); D.rect(gg, -2.35, 1.45, 0.75, 0.06); D.rect(gg, -2.35, 1.7, 0.75, 0.06);
    // bench seat with a padded back
    gg.fillStyle = ink(C.wood); D.rect(gg, -1.35, 1.25, 2.0, 0.75, 0.08);
    gg.fillStyle = ink('#7a2e2a'); D.rect(gg, -1.3, 1.95, 1.85, 0.25, 0.1); D.rect(gg, -1.4, 1.95, 0.24, 1.0, 0.1);
    gg.fillStyle = ink(C.woodD); D.rect(gg, 0.6, 1.3, 0.95, 0.16, 0.04);                                         // foot board
    // steering tiller
    gg.fillStyle = ink(C.car); D.poly(gg, [[1.12, 1.3], [1.24, 1.3], [1.06, 2.75], [0.94, 2.75]]); D.rect(gg, 0.62, 2.7, 0.55, 0.1, 0.04);
    wheel(-1.3, 1.1, 1.1, 6); wheel(1.98, 0.55, 0.55, 5);
    if (riders >= 3) {   // the sons beside her (behind in this side view), caps
      for (const [x, y, c] of [[-0.95, 3.35, '#5a6a4a'], [-0.35, 3.25, '#6a4a3a']]) {
        gg.fillStyle = ink(c); D.rect(gg, x - 0.26, 2.15, 0.52, y - 2.55, 0.12);
        gg.fillStyle = ink(C.skin); D.ell(gg, x, y, 0.24, 0.28);
        gg.fillStyle = ink('#3a3a44'); D.ell(gg, x, y + 0.22, 0.27, 0.12); D.rect(gg, x, y + 0.16, 0.36, 0.07, 0.03);
        gg.fillStyle = ink('#1d140c', 'print'); D.ell(gg, x - 0.08, y + 0.02, 0.035, 0.045); D.ell(gg, x + 0.08, y + 0.02, 0.035, 0.045);
        gg.fillStyle = ink('#9a4a32', 'print'); D.rect(gg, x - 0.06, y - 0.12, 0.12, 0.03);
      }
    }
    if (riders >= 1) {   // Bertha on the bench, one hand on the tiller
      const x = 0.15;
      gg.fillStyle = ink(C.dress); D.poly(gg, [[x - 0.55, 2.1], [x + 0.75, 2.1], [x + 0.85, 1.45], [x + 0.45, 1.4], [x + 0.3, 1.95], [x - 0.5, 1.95]]);   // skirt over the knees
      D.rect(gg, x - 0.34, 2.1, 0.66, 1.15, 0.14); D.poly(gg, [[x + 0.2, 2.05], [x + 0.82, 2.05], [x + 0.82, 2.8], [x + 0.3, 3.1]]);   // bodice + lap (no empty gap under the arm)
      D.poly(gg, [[x + 0.15, 3.1], [x + 0.32, 3.18], [x + 0.85, 2.82], [x + 0.75, 2.68]]);                       // arm to the tiller
      gg.fillStyle = ink(C.skin); D.ell(gg, x + 0.83, 2.76, 0.1, 0.1);
      gg.fillStyle = ink(C.collar); D.poly(gg, [[x - 0.2, 3.25], [x + 0.2, 3.25], [x + 0.08, 3.1], [x - 0.08, 3.1]]);
      gg.fillStyle = ink(C.skin); D.rect(gg, x - 0.09, 3.15, 0.18, 0.25); D.ell(gg, x, 3.6, 0.28, 0.33);
      gg.fillStyle = ink(C.hair); D.ell(gg, x, 3.8, 0.3, 0.14); D.ell(gg, x - 0.25, 3.68, 0.08, 0.13);
      berthaHat(gg, ink, x, 3.88);
      eyes(gg, ink, 3.6, 0.1); smile(gg, ink, 3.45, 0.14);
    }
  }, { w: 5.9, h: riders ? 4.7 : 3.1, name });
}

// ---------------------------------------------------------------- props
const disc = (ch, r, lift, col, x, z, yaw = 0, o = {}) => piece(discPts(r, lift, 'disc ' + ch), discPaint(ch, r, lift, col), x, z, yaw, { res: 1.3, ...o });
const sign = (lines, o, x, z, yaw = 0, po = {}) => { const [p, pa] = signCard(lines, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
// a puff of smoke / dust (lifted in onStep)
const puffPts = (r, s) => P2.roughen(P2.shape.mound(P2.rng(s), { w: 2 * r, h: r * 1.1, lobes: 5, depth: 0.25 }), P2.rng(s + 1));
const puffPaint = (col) => (P) => { P.gradient(P2.shade(col, 0.12), P2.shade(col, -0.1), 0.5); P.felt(0.4); P.innerShade(P2.shade(col, -0.4), { alpha: 0.25, blurPx: 6 }); };
// a jagged noise burst with "!!" (it is loud)
const burstPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 1.7); const n = 10, cy = 2.2; g.beginPath(); for (let i = 0; i < 2 * n; i++) { const a = i * Math.PI / n, rr = i % 2 ? 0.7 : 1.15; g.lineTo(Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.closePath(); g.fill(); }, { w: 2.5, h: 3.45, name: 'knall' });
const burstPaint = (P) => { plain('#7a5a36')(P);
  P.layer((g) => { const n = 10, cy = 2.2; g.beginPath(); for (let i = 0; i < 2 * n; i++) { const a = i * Math.PI / n, rr = i % 2 ? 0.62 : 1.05; g.lineTo(Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.closePath(); g.fill(); }, '#f2c230', { lip: 1, shadow: 1 });
  lettered('!!', { size: 0.8, y: 2.2 / 3.45, col: C.red, maxW: 0.3 })(P); };
// a petrol pump (what we would look for today), crossed out
const pumpPts = P2.fromDrawing((g) => { D.rect(g, -0.55, 0, 1.1, 2.6, 0.12); D.ell(g, 0, 2.9, 0.5, 0.5); D.rect(g, 0.5, 1.0, 0.35, 1.2, 0.08); }, { w: 2.0, h: 3.5, name: 'zapfsaeule' });
const pumpPaint = (P) => { P.gradient('#d64a3a', '#a8302a', 0.5); P.felt(0.5);
  P.layer((g) => { g.beginPath(); g.arc(0, 2.9, 0.36, 0, 7); g.fill(); }, C.cream, { lip: 0.6 });
  P.layer((g) => { g.fillRect(-0.36, 1.5, 0.72, 0.6); }, '#f4ecd8', { lip: 0.5 });
  P.layer((g) => { g.fillRect(0.58, 1.05, 0.2, 1.1); }, '#2a2420', { lip: 0.4 }); P.innerShade('#5a1a10', { alpha: 0.3, blurPx: 6 }); };
const crossPts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, 2.35); g.save(); g.translate(0, 2.4); g.rotate(0.78); D.rect(g, -1.35, -0.18, 2.7, 0.36, 0.1); g.rotate(-1.56); D.rect(g, -1.35, -0.18, 2.7, 0.36, 0.1); g.restore(); }, { w: 2.2, h: 3.5, name: 'kreuz' });
const crossPaint = (P) => { P.gradient('#d8403a', '#b02e28', 0.5); P.felt(0.4); P.innerShade('#5a1a10', { alpha: 0.3, blurPx: 5 }); };
// the bottle of Ligroin (petrol sold as a cleaning fluid) on a little stand
const bottlePiece = () => { const [pts, paint] = P2.drawnPiece((gg, ink) => {
    gg.fillStyle = ink(C.woodD); D.rect(gg, -0.1, 0, 0.2, 1.1); D.rect(gg, -1.0, 1.05, 2.0, 0.2, 0.04);
    gg.fillStyle = ink(C.bottle); D.rect(gg, -0.75, 1.25, 1.5, 2.1, 0.24); D.poly(gg, [[-0.75, 3.2], [0.75, 3.2], [0.25, 3.7], [-0.25, 3.7]]); D.rect(gg, -0.22, 3.6, 0.44, 0.55, 0.05);
    gg.fillStyle = ink('#3a2a1e'); D.rect(gg, -0.28, 4.08, 0.56, 0.24, 0.06);
    gg.fillStyle = ink('#f4ecd8', 'print'); D.rect(gg, -0.66, 1.75, 1.32, 0.95, 0.06);
    gg.fillStyle = ink('#c9a046', 'print'); D.rect(gg, -0.66, 1.75, 1.32, 0.08); D.rect(gg, -0.66, 2.62, 1.32, 0.08);
    gg.fillStyle = ink('#e8c8a0', 'print'); D.rect(gg, -0.6, 2.85, 0.14, 0.4, 0.05);
  }, { w: 2.2, h: 4.4, name: 'flasche' });
  return [pts, (P) => { paint(P); lettered('Ligroin', { size: 0.34, y: 2.22 / 4.4, col: C.ink, maxW: 0.52 })(P); }]; };
// soap bubbles (it was sold as a cleaning fluid)
const bubblePts = (r) => P2.fromDrawing((g) => { D.rect(g, -0.05, 0, 0.1, 0.6); D.ell(g, 0, 0.55 + r, r, r); }, { w: 2 * r + 0.2, h: 0.6 + 2 * r + 0.1, name: 'blase' });
const bubblePaint = (r) => (P) => { plain('#8a7a66')(P); P.layer((g) => { g.beginPath(); g.arc(0, 0.55 + r, r, 0, 7); g.fill(); }, '#d6eef4', { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.arc(-r * 0.35, 0.55 + r * 1.35, r * 0.22, 0, 7); g.fill(); }, '#ffffff', { lip: 0.2 }); };
// the fuel line: a brass pipe on two little stands, open at the right end
const pipePts = P2.fromDrawing((g) => { D.rect(g, -1.5, 0, 0.16, 1.5); D.rect(g, 1.3, 0, 0.16, 1.5); D.rect(g, -1.8, 1.35, 3.8, 0.5, 0.22); }, { w: 4.2, h: 2.0, name: 'leitung' });
const pipePaint = (P) => { plain(C.woodD)(P);
  P.layer((g) => { g.beginPath(); g.roundRect(-1.8, 1.35, 3.8, 0.5, 0.22); g.fill(); }, C.brass, { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-1.6, 1.68, 3.4, 0.07); }, '#ecd08a', { lip: 0.2 });
  P.layer((g) => { g.beginPath(); g.ellipse(1.92, 1.6, 0.1, 0.2, 0, 0, 7); g.fill(); }, '#3a2a1e', { lip: 0.3 }); };
// the clog: a dark lump at the pipe's open end (on a thin stick)
const clogPts = P2.roughen(P2.fromDrawing((g) => { D.rect(g, -0.04, 0, 0.08, 1.4); D.ell(g, 0, 1.6, 0.38, 0.3); }, { w: 1.0, h: 2.0, name: 'pfropfen' }), P2.rng(5), { amp: 0.02 });
const clogPaint = (P) => { P.gradient('#5a4030', '#3a2a1e', 0.5); P.felt(0.6); P.marks('dot', { color: '#8a6a4a', alpha: 0.6, size: 0.05, density: 0.7 }); };
// the hat pin: long steel pin with a pearl head, held up on a stick
const pinPts = P2.fromDrawing((g) => { D.rect(g, -0.05, 0, 0.1, 1.6); D.rect(g, -1.3, 1.53, 2.6, 0.1, 0.04); D.ell(g, -1.35, 1.58, 0.2, 0.2); }, { w: 3.2, h: 1.9, name: 'hutnadel' });
const pinPaint = (P) => { plain('#7a6a5a')(P); P.layer((g) => { g.fillRect(-1.3, 1.53, 2.6, 0.1); }, '#c8ccd0', { lip: 0.6 }); P.layer((g) => { g.beginPath(); g.arc(-1.35, 1.58, 0.2, 0, 7); g.fill(); }, '#f6f0f4', { lip: 0.8, shadow: 1 }); };
// fuel drops
const dropPts = P2.fromDrawing((g) => { D.rect(g, -0.04, 0, 0.08, 0.6); D.ell(g, 0, 0.75, 0.16, 0.16); D.poly(g, [[-0.15, 0.8], [0.15, 0.8], [0, 1.1]]); }, { w: 0.5, h: 1.2, name: 'tropfen' });
// the ignition cable: two posts, a sagging black cable with a bare spot
const cablePts = P2.fromDrawing((g) => { D.rect(g, -2.0, 0, 0.3, 2.4, 0.06); D.rect(g, 1.7, 0, 0.3, 2.4, 0.06);
  g.lineWidth = 0.22; g.lineCap = 'round'; g.beginPath(); g.moveTo(-1.85, 2.25); g.quadraticCurveTo(0, 1.2, 1.85, 2.25); g.stroke(); }, { w: 4.4, h: 2.6, name: 'kabel' });
const cablePaint = (P) => { plain(C.wood)(P);
  P.layer((g) => { g.lineWidth = 0.2; g.lineCap = 'round'; g.beginPath(); g.moveTo(-1.85, 2.25); g.quadraticCurveTo(0, 1.2, 1.85, 2.25); g.stroke(); }, '#24201c', { lip: 0.6 });
  P.layer((g) => { g.beginPath(); g.ellipse(0, 1.72, 0.22, 0.12, 0, 0, 7); g.fill(); }, '#c87a3a', { lip: 0.3 }); };   // bare copper
const sparkPts = P2.fromDrawing((g) => { D.rect(g, -0.04, 0, 0.08, 1.95); const n = 7, cy = 2.05; g.beginPath(); for (let i = 0; i < 2 * n; i++) { const a = i * Math.PI / n, rr = i % 2 ? 0.18 : 0.45; g.lineTo(Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.closePath(); g.fill(); }, { w: 1.0, h: 2.6, name: 'funke' });
const sparkPaint = (P) => { P.gradient('#fff2a0', '#f2c230', 0.5); P.felt(0.3); P.glow((g) => { g.globalAlpha = 0.9; g.fillRect(-9, -9, 18, 18); }); };
// the garter: a pink band with a white frill, wrapped round the bare spot
const garterPts = P2.fromDrawing((g) => { D.rect(g, -0.04, 0, 0.08, 1.4); D.rect(g, -0.42, 1.3, 0.84, 0.8, 0.2); }, { w: 1.0, h: 2.2, name: 'strumpfband' });
const garterPaint = (P) => { plain('#8a7a66')(P);
  P.layer((g) => { g.beginPath(); g.roundRect(-0.42, 1.3, 0.84, 0.8, 0.2); g.fill(); }, C.pink, { lip: 1, shadow: 1 });
  P.layer((g) => { for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(-0.32 + i * 0.16, 2.06, 0.07, 0, 7); g.fill(); g.beginPath(); g.arc(-0.32 + i * 0.16, 1.34, 0.07, 0, 7); g.fill(); } }, '#fbf4f6', { lip: 0.3 });
  P.layer((g) => { g.beginPath(); g.ellipse(0, 1.7, 0.16, 0.11, 0, 0, 7); g.fill(); }, '#b84a6a', { lip: 0.3 }); };
// the brake: a big rear wheel close up with a wooden brake block at its rim
const bigWheelPts = P2.fromDrawing((g) => { D.ell(g, 0, 1.75, 1.7, 1.7); }, { w: 3.6, h: 3.6, name: 'rad' });
const bigWheelPaint = (P) => { P.gradient('#3a342e', C.car, 0.5); P.felt(0.4);
  P.layer((g) => { g.beginPath(); g.arc(0, 1.75, 1.45, 0, 7); g.fill(); }, C.spoke, { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let k = 0; k < 6; k++) { g.save(); g.translate(0, 1.75); g.rotate(k * Math.PI / 6); g.fillRect(-1.45, -0.05, 2.9, 0.1); g.restore(); } }, C.car, { lip: 0.3 });
  P.layer((g) => { g.beginPath(); g.arc(0, 1.75, 0.26, 0, 7); g.fill(); }, C.brass, { lip: 0.4 }); };
const blockPts = P2.fromDrawing((g) => { D.rect(g, -0.06, 0, 0.12, 2.6); D.rect(g, -0.45, 2.5, 0.9, 0.55, 0.06); }, { w: 1.1, h: 3.2, name: 'bremsklotz' });
const blockPaint = (P) => { plain(C.woodD)(P); P.layer((g) => { g.fillRect(-0.45, 2.5, 0.9, 0.55); }, C.wood, { lip: 1, shadow: 1 }); };
const leatherPts = P2.fromDrawing((g) => { D.rect(g, -0.04, 0, 0.08, 2.5); D.rect(g, -0.5, 2.38, 1.0, 0.26, 0.08); }, { w: 1.2, h: 2.8, name: 'leder' });
const leatherPaint = (P) => { plain('#6a5040')(P); P.layer((g) => { g.beginPath(); g.roundRect(-0.5, 2.38, 1.0, 0.26, 0.08); g.fill(); }, C.leather, { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (const x of [-0.32, 0, 0.32]) { g.beginPath(); g.arc(x, 2.51, 0.045, 0, 7); g.fill(); } }, '#c8c4bc', { lip: 0.2 }); };
// the cobbler: leather apron, a hammer raised in his right hand
const drawCobbler = (gg, ink) => { person(gg, ink, { coat: '#7a6a52', legs: '#4a4038', apron: C.leather, cap: true, hat: '#5a4a3a', hair: '#8a8078' });
  gg.fillStyle = ink(C.woodD); D.poly(gg, [[0.6, 1.55], [0.72, 1.55], [0.9, 2.6], [0.78, 2.62]]); gg.fillStyle = ink('#5a5a60'); D.rect(gg, 0.6, 2.5, 0.5, 0.22, 0.04); };
// the telegram: cream card, "Telegramm", printed lines
const telePts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, 1.0); D.rect(g, -2.0, 0.9, 4.0, 2.6, 0.1); }, { w: 4.2, h: 3.7, name: 'telegramm' });
const telePaint = (P) => { plain('#8a6440')(P);
  P.layer((g) => { g.beginPath(); g.roundRect(-1.92, 0.98, 3.84, 2.44, 0.08); g.fill(); }, '#f7f0de', { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-1.92, 2.75, 3.84, 0.67); }, '#e8c870', { lip: 0.4 });
  lettered('Telegramm', { size: 0.5, y: 3.08 / 3.7, col: C.ink, maxW: 0.78 })(P);
  P.layer((g) => { for (let i = 0; i < 3; i++) g.fillRect(-1.55, 2.3 - i * 0.42, 2.6 - i * 0.5, 0.08); }, '#9a9286', { lip: 0.2 }); };
// a speech bubble on a stick
const bubbleSay = (txt, w = 2.3) => { const h = 1.25, post = 0.5;
  const pts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, post + 0.2); D.ell(g, 0, post + h / 2 + 0.15, w / 2, h / 2); D.poly(g, [[-0.35, post + 0.3], [0.1, post + 0.3], [-0.5, 0.15]]); }, { w: w + 0.3, h: post + h + 0.4, name: 'sprechblase' });
  return [pts, (P) => { plain('#8a7a66')(P); P.layer((g) => { g.beginPath(); g.ellipse(0, post + h / 2 + 0.15, w / 2 - 0.06, h / 2 - 0.06, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(-0.3, post + 0.32); g.lineTo(0.05, post + 0.32); g.lineTo(-0.45, 0.2); g.closePath(); g.fill(); }, '#fbf7ee', { lip: 1, shadow: 1 });
    lettered(txt, { size: 0.5, y: (post + h / 2 + 0.15) / (post + h + 0.4), col: C.ink, maxW: (w * 0.62) / (w + 0.3) })(P); }]; };

// ---------------------------------------------------------------- the world (stands before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
// half-timbered houses (Fachwerk): plaster front, dark beams, windows, red roof
const fachwerk = (w, seed, { door = true, shop = null } = {}) => (P) => { plain(C.plaster)(P); P.felt(0.5);
  P.layer((g) => { g.fillRect(-w / 2, 0, w, 0.18); g.fillRect(-w / 2, 2.3, w, 0.18); g.fillRect(-w / 2, 4.5, w, 0.18); for (let x = -w / 2; x <= w / 2 + 0.01; x += w / 4) g.fillRect(x - 0.09, 0, 0.18, 4.7);
    for (let k = 0; k < 4; k++) { const x0 = -w / 2 + k * w / 4; g.save(); g.translate(x0, 2.4); g.rotate(Math.atan2(2.1, w / 4)); g.fillRect(0, -0.07, Math.hypot(2.1, w / 4) * 0.45, 0.14); g.restore(); } }, C.beam, { lip: 0.4 });
  P.layer((g) => { for (let k = 0; k < 4; k++) { const x0 = -w / 2 + k * w / 4 + w / 8; g.fillRect(x0 - 0.45, 3.0, 0.9, 1.0); if (!(door && k === 1)) g.fillRect(x0 - 0.45, 0.8, 0.9, 1.0); } }, '#cfe0e4', { lip: 0.8, shadow: 1 });
  if (door) P.layer((g) => { const x0 = -w / 2 + w / 4 + w / 8; g.fillRect(x0 - 0.5, 0.18, 1.0, 1.9); }, shop || '#6a4a2e', { lip: 0.8, shadow: 1 });
};
const house = (x, z, w, seed, o = {}) => add(H.popup(null, null, { node: boxFold({ w, d: 3.5, wallH: 4.7, roofH: 2.2, paper: H.paper, seed, print: H.cardOpts(x, z), paints: {
  front: fachwerk(w, seed, o), gable: plain(C.plaster), roof: (P) => { plain(C.roof)(P); P.marks('dot', { color: '#6a2a1a', alpha: 0.4, size: 0.1, density: 0.4 }); } } }), height: 7.0, x, z, yaw: 0, self: false }));
// Mannheim: Carl's workshop in the middle (wide doors), houses either side
add(H.popup(null, null, { node: boxFold({ w: 11, d: 4, wallH: 4.8, roofH: 1.6, paper: H.paper, seed: 41, print: H.cardOpts(TOWN.x, TOWN.z - 7), paints: {
  front: (P) => { plain('#cdbb98')(P); P.felt(0.6);
    P.layer((g) => { g.fillRect(-2.2, 0, 4.4, 3.6); }, '#5e4430', { lip: 1, shadow: 1 });
    P.layer((g) => { g.fillRect(-0.05, 0, 0.1, 3.6); for (const x of [-2.0, 0.2]) for (let k = 0; k < 3; k++) g.fillRect(x, 0.3 + k * 1.15, 1.8, 0.1); }, '#3e2c1e', { lip: 0.3 });
    P.layer((g) => { for (const x of [-4.6, 3.0]) g.fillRect(x, 1.6, 1.6, 1.6); }, '#cfe0e4', { lip: 0.8, shadow: 1 });
    P.layer((g) => { for (let x = -5.4; x < 5.5; x += 1.1) g.fillRect(x, 0, 0.05, 4.8); }, '#b4a07c', { lip: 0.1 }); },
  gable: plain('#b4a07c'), roof: plain('#7e7a76') } }), height: 7.0, x: TOWN.x, z: TOWN.z - 7, yaw: 0, self: false }));
house(TOWN.x - 9.2, TOWN.z - 6.6, 6.5, 51); house(TOWN.x + 9.2, TOWN.z - 6.6, 6.5, 52, { shop: '#3a5a7a' });
// the country road: rolling hills on a backdrop, trees, a fence
const hillPaint = (P) => { const { box } = P; P.gradient('#b8cc84', '#7f9a50', 0.6); P.felt(0.5); P.marks('leaf', { color: '#a6bf72', alpha: 0.6, size: 0.12, angle: 0.4 }); P.innerShade('#4a5a2a', { alpha: 0.3, blurPx: 10 }); };
for (let k = 0; k < 4; k++) add(H.popup(P2.roughen(P2.shape.mound(P2.rng(70 + k), { w: 14, h: 4.2 + (k % 2) * 1.2, lobes: 3, depth: 0.2 }), P2.rng(80 + k)), hillPaint, { x: ROAD.x - 19 + k * 12.5, z: ROAD.z - 8.5, yaw: 0, res: 0.7 }));
const treePts = P2.fromDrawing((g) => { D.rect(g, -0.18, 0, 0.36, 2.2); D.ell(g, 0, 3.4, 1.4, 1.6); }, { w: 3.0, h: 5.1, name: 'baum' });
const treePaint = (P) => { P.gradient('#8aa85a', '#5a7a36', 0.4); P.felt(0.5); P.marks('leaf', { color: '#a8c47a', alpha: 0.85, size: 0.14, angle: 0.6 });
  P.layer((g) => { g.fillRect(-0.18, 0, 0.36, 1.9); }, '#6a4a30', { lip: 0.5 }); P.innerShade('#2a3a1a', { alpha: 0.35, blurPx: 8 }); };
for (let k = 0; k < 9; k++) add(H.popup(treePts, treePaint, { x: ROAD.x - 20 + k * 5 + (k % 2) * 0.8, z: ROAD.z - 3.2 - (k % 3) * 0.6, yaw: 0.05 * (k % 3 - 1) }));
const fencePts = P2.fromDrawing((g) => { for (let x = -4.5; x <= 4.5; x += 1.5) D.rect(g, x - 0.07, 0, 0.14, 1.0); D.rect(g, -4.6, 0.55, 9.2, 0.14); D.rect(g, -4.6, 0.85, 9.2, 0.12); }, { w: 9.6, h: 1.1, name: 'zaun' });
for (let k = 0; k < 4; k++) add(H.popup(fencePts, plain('#9a7a54'), { x: ROAD.x - 15 + k * 10, z: ROAD.z - 0.3, yaw: 0 }));
// the pharmacy: green front, big windows, a door
add(H.popup(null, null, { node: boxFold({ w: 12, d: 4, wallH: 5.0, roofH: 1.8, paper: H.paper, seed: 61, print: H.cardOpts(APO.x, APO.z - 6), paints: {
  front: (P) => { plain(C.plaster)(P); P.felt(0.5);
    P.layer((g) => { g.fillRect(-6, 0, 12, 0.5); g.fillRect(-6, 3.9, 12, 0.3); }, C.apo, { lip: 0.6 });
    P.layer((g) => { for (const x of [-4.8, 2.0]) g.fillRect(x, 0.9, 2.8, 2.5); }, '#d7e8ea', { lip: 0.9, shadow: 1 });
    P.layer((g) => { for (const x of [-4.8, 2.0]) for (let k = 0; k < 3; k++) { g.fillRect(x + 0.2 + k * 0.9, 1.0, 0.55, 0.9); g.fillRect(x + 0.2 + k * 0.9, 2.15, 0.55, 0.9); } }, '#9a7a54', { lip: 0.3 });
    P.layer((g) => { g.fillRect(-0.85, 0.5, 1.7, 2.9); }, '#2f5a42', { lip: 0.9, shadow: 1 }); },
  gable: plain(C.plaster), roof: plain('#6e6a66') } }), height: 7.0, x: APO.x, z: APO.z - 6, yaw: 0, self: false }));
// Pforzheim: a row of houses
house(PFZ.x - 7.5, PFZ.z - 6.4, 6.5, 71); house(PFZ.x, PFZ.z - 6.6, 6.5, 72, { shop: '#7a3a3a' }); house(PFZ.x + 7.5, PFZ.z - 6.4, 6.5, 73);
for (const dx of [-3.6, 3.8]) H.lamp(PFZ.x + dx, 2.6, PFZ.z - 4.2, 1.0, 7);

// ---------------------------------------------------------------- the staged cast, scene by scene
const CAR_Z = ROAD.z + 2.6;
// hook: Bertha drives along the country road; "1" (the first long drive), her name
const H_carHook = piece(...carPiece(1, 'wagen hook'), ROAD.x - 12.4, CAR_Z, 0, { res: 1.4 });
const H_eins = disc('1', 0.7, 3.3, C.red, ROAD.x - 10.0, CAR_Z - 1.2, -0.05);
const H_nameB = sign(['Bertha Benz'], { w: 3.6, h: 1.1, post: 5.0, size: 0.6, accent: C.dress }, ROAD.x - 12.6, CAR_Z - 1.6, 0.0);
// mann: Carl in front of his workshop; a question mark
const H_carl = stand(carl('ihr Mann Carl'), TOWN.x - 0.3, TOWN.z + 1.6, 0.03, { h: 4.2 });
const H_qMann = disc('?', 0.7, 0.5, '#1f4f7a', TOWN.x + 1.5, TOWN.z + 3.2, -0.05);
// beweisen: Carl, his car, "0 Kaeufer"
const H_carl2 = stand(carl(), TOWN.x - 2.6, TOWN.z + 1.6, 0.05, { h: 4.2 });
const H_carB = piece(...carPiece(0, 'wagen leer'), TOWN.x + 0.9, TOWN.z + 2.0, 0, { res: 1.4 });
const H_kauf = sign(['0 Käufer'], { w: 2.9, h: 1.2, post: 3.6, size: 0.6, accent: C.red }, TOWN.x + 1.4, TOWN.z + 0.4, -0.03);
// leute: the car rattles and smokes, people hold their noses
const H_carL = piece(...carPiece(0, 'wagen leute'), TOWN.x + 0.3, TOWN.z + 3.0, 0, { res: 1.4, scale: 0.8 });
const H_p1 = stand(townie({ coat: '#5a6a7a', legs: '#3a3a40', nose: true }, 'Mann'), TOWN.x - 3.0, TOWN.z + 2.0, 0.06, { h: 4.0 });
const H_p2 = stand(townie({ coat: '#8a4a4a', skirt: true, nose: true, hat: '#6a3a3a', hair: '#7a5030' }, 'Frau'), TOWN.x + 3.1, TOWN.z + 2.0, -0.06, { h: 4.0 });
const H_burst = piece(burstPts, burstPaint, TOWN.x + 0.9, TOWN.z + 1.6, 0.04, { res: 1.3 }); H_burst.lift = 1.4;
const SMOKE = [[-1.6, 1.4, 0.55], [-2.1, 2.2, 0.45], [-1.2, 2.8, 0.4]].map(([dx, lift, r], i) => { const h = piece(puffPts(r, 30 + i), puffPaint('#8a8a7a'), TOWN.x + 0.3 + dx, TOWN.z + 2.6, 0.02 * i, { res: 1.2 }); h.lift = lift; return h; });
// los: early morning, Bertha creeps to the car; "Pst!"
const H_carLos = piece(...carPiece(0, 'wagen los'), TOWN.x + 0.7, TOWN.z + 2.2, 0, { res: 1.4 });
const H_berthaLos = stand(bertha(), TOWN.x - 2.6, TOWN.z + 2.4, 0.05, { h: 4.2 });
const H_pst = sign(['Pst!'], { w: 2.0, h: 1.2, post: 3.4, size: 0.62, accent: C.dress }, TOWN.x - 2.3, TOWN.z + 0.5, 0.04);
// soehne: Bertha and her two sons drive along the road (the car moves); "ueber 100 km"
const H_carS = piece(...carPiece(3, 'wagen soehne'), ROAD.x - 3.0, CAR_Z, 0, { res: 1.4 });
const DUST = [0, 1, 2].map((i) => { const h = piece(puffPts(0.4 + i * 0.1, 40 + i), puffPaint('#d8c4a0'), ROAD.x - 3.0, CAR_Z - 0.3, 0, { res: 1.1 }); return h; });
const H_100 = sign(['über 100 km'], { w: 3.6, h: 1.2, post: 4.9, size: 0.6, accent: C.blue }, ROAD.x + 3.0, CAR_Z - 2.0, -0.03);
// tanken: the car stops; no petrol station anywhere (a pump, crossed out)
const H_carT = piece(...carPiece(3, 'wagen tanken'), ROAD.x + 6.8, CAR_Z, 0, { res: 1.4 });
const H_pump = piece(pumpPts, pumpPaint, ROAD.x + 9.9, CAR_Z - 1.0, -0.06, { res: 1.3 });
const H_cross = piece(crossPts, crossPaint, ROAD.x + 9.9, CAR_Z - 0.4, -0.06, { res: 1.3, scale: 0.9 });
// apotheke: Bertha at the pharmacy; the pharmacist, the bottle "Ligroin", bubbles (cleaning fluid)
const H_apoSign = sign(['Apotheke'], { w: 3.6, h: 1.15, post: 4.3, size: 0.6, accent: C.apo }, APO.x, APO.z - 3.4, 0.0);
const H_berthaA = stand(bertha(), APO.x - 2.6, APO.z - 2.3, 0.05, { h: 4.2 });
const H_apoMann = stand(townie({ coat: '#f2eee6', legs: '#4a4a52', hat: '#5a4a3a', hair: '#8a8a86', cap: false }, 'Apotheker'), APO.x + 2.5, APO.z - 2.3, -0.05, { h: 4.2 });
const H_bottle = piece(...bottlePiece(), APO.x, APO.z - 1.6, 0, { res: 1.6 });
const BUBBLES = [[-1.0, 0.32, 1.6], [1.1, 0.26, 1.1], [0.9, 0.2, 2.3]].map(([dx, r, lift], i) => { const h = piece(bubblePts(r), bubblePaint(r), APO.x + dx, APO.z - 1.2, 0, { res: 1.3 }); h.lift = lift; return h; });
// leitung + hutnadel: the brass pipe, a clog at its end, a red "!"; Bertha's hat pin pushes it free
const PX = ROAD.x + 18, PZ = ROAD.z + 2.4;
const H_pipe = piece(pipePts, pipePaint, PX + 0.6, PZ, 0, { res: 1.5 });
const H_clog = piece(clogPts, clogPaint, PX + 2.5, PZ + 0.1, 0, { res: 1.4 });
const H_warn = disc('!', 0.55, 2.7, C.red, PX + 0.2, PZ - 0.9, 0.0);
const H_berthaH = stand(bertha(), PX - 2.5, PZ - 0.4, 0.06, { h: 4.2 });
const H_pin = piece(pinPts, pinPaint, PX - 1.9, PZ + 0.15, 0, { res: 1.5 });
const DROPS = [0, 1, 2].map((i) => piece(dropPts, (P) => { P.gradient('#cfe8f4', '#8ab8d4', 0.5); P.felt(0.3); }, PX + 2.6 + i * 0.35, PZ + 0.25, 0, { res: 1.4 }));
// kabel: the bare cable sparks; Bertha's garter wraps it
const KX = ROAD.x + 26, KZ = ROAD.z + 2.4;
const H_cable = piece(cablePts, cablePaint, KX + 0.8, KZ, 0, { res: 1.5 });
const H_spark = piece(sparkPts, sparkPaint, KX + 0.8, KZ + 0.15, 0, { res: 1.4 }); H.glowing(H_spark.group);
const H_garter = piece(garterPts, garterPaint, KX + 0.8, KZ + 0.25, 0, { res: 1.5 });
const H_berthaK = stand(bertha(), KX - 2.3, KZ - 0.4, 0.06, { h: 4.2 });
// bremsen: the big wheel, the worn brake block, a cobbler nails leather on it
const BX = PFZ.x - 7, BZ = PFZ.z + 1.0;
const H_wheel = piece(bigWheelPts, bigWheelPaint, BX - 0.6, BZ, 0, { res: 1.4 });
const H_block = piece(blockPts, blockPaint, BX + 1.0, BZ + 0.3, 0, { res: 1.4 });
const H_leder = piece(leatherPts, leatherPaint, BX + 1.0, BZ + 0.45, 0, { res: 1.5 });
const H_schuster = stand(figure('Schuster', drawCobbler, { w: 2.5, h: 3.8, side: C.leather }), BX + 2.55, BZ - 0.2, -0.06, { h: 4.0 });
// ankunft (evening): Pforzheim, the car rolls in, the telegram to Carl
const H_pfz = sign(['Pforzheim'], { w: 3.7, h: 1.15, post: 4.6, size: 0.6, accent: C.roof }, PFZ.x + 5.4, PFZ.z - 2.6, -0.03);
const H_carA = piece(...carPiece(3, 'wagen ankunft'), PFZ.x + 2.6, PFZ.z + 1.6, 0, { res: 1.4 });
const H_tele = piece(telePts, telePaint, PFZ.x + 6.2, PFZ.z + 2.8, -0.04, { res: 1.6, scale: 0.7 });
// reden: everybody in town talks about the car
const H_carR = piece(...carPiece(0, 'wagen reden'), TOWN.x + 0.2, TOWN.z + 4.6, 0, { res: 1.4 });
const CROWD = [[-2.9, { coat: '#5a6a7a', legs: '#3a3a40', cap: true }], [-1.0, { coat: '#8a4a4a', skirt: true, hat: '#6a3a3a' }], [1.0, { coat: '#4a5a3a', legs: '#3a3a30' }], [2.9, { coat: '#7a6a8a', skirt: true, hat: '#4a3a5a', hair: '#3a2a20' }]]
  .map(([dx, o], i) => stand(townie(o, 'Leute ' + i), TOWN.x + dx, TOWN.z + 1.6, -0.04 * dx, { h: 4.0 }));
const SAY = [['Auto!', -2.0, 5.0], ['Toll!', 0.0, 5.6], ['Auto!', 2.0, 5.0]].map(([t, dx, lift], i) => { const [p, pa] = bubbleSay(t); const h = piece(p, pa, TOWN.x + dx, TOWN.z + 1.0, 0, { res: 1.3 }); h.lift = lift - 1.0; return h; });
// frage: the empty car on the road, a question mark
const H_carF = piece(...carPiece(0, 'wagen frage'), ROAD.x + 34, CAR_Z, 0, { res: 1.4 });
const H_frage = disc('?', 0.95, 3.6, '#1f4f7a', ROAD.x + 36.9, CAR_Z - 1.2, -0.04, { res: 1.4 });
// cta: Bertha and her car, the podcast logo, "Link in der Bio"
const H_berthaZ = stand(figure('Bertha Z', (gg, ink) => berthaBody(gg, ink), { h: 3.95, side: C.dress, tag: 'Bertha Benz', tagW: 2.9 }), END.x - 2.8, END.z + 1.0, 0.03, { h: 4.2 });
const H_carZ = piece(...carPiece(0, 'wagen cta'), END.x + 1.2, END.z + 1.0, 0, { res: 1.4 });
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const H_logo = piece(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); },
  END.x + 0.2, END.z - 1.8, 0.0, { res: 2.2 });
const H_bio = sign(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.blue }, END.x - 0.3, END.z + 4.4, 0.0);

// ---------------------------------------------------------------- fill: plants around the edges
const bushPrint = (col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.15), 0.3); P.felt(0.5); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.35, blurPx: 8 }); };
const potPts = P2.fromDrawing((g) => { D.poly(g, [[-0.5, 0], [0.5, 0], [0.65, 0.9], [-0.65, 0.9]]); D.ell(g, 0, 1.9, 1.0, 1.1); }, { w: 2.2, h: 3.1, name: 'pflanze' });
const potPaint = (P) => { bushPrint('#4f6a3a')(P); P.layer((g) => { g.beginPath(); g.moveTo(-0.5, 0); g.lineTo(0.5, 0); g.lineTo(0.65, 0.9); g.lineTo(-0.65, 0.9); g.closePath(); g.fill(); }, '#b8693e', { lip: 0.8 }); };
for (const [x, z] of [[TOWN.x - 12, TOWN.z - 3.5], [TOWN.x + 12, TOWN.z - 3.5], [APO.x - 8, APO.z - 3.6], [APO.x + 8, APO.z - 3.6], [END.x - 8, END.z - 4], [END.x + 8, END.z - 4]]) add(H.popup(potPts, potPaint, { x, z, yaw: 0.1 }));

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 34, wind: [0.4, 0.2] });
life.motes({ count: 50, colors: ['#f6eedc', '#e2d6bc'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(ROAD.x - 12, 0, ROAD.z + 2);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_carHook];
H.cue(0.05, () => {
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  for (const h of FIRST) H.fold(h, true, 0.3);
});
// [handle, cue (film time, null = stands from the pre-roll), visible from, visible until]
const pre = (h, id, until = id) => [h, S0(id) - 0.6, S0(id), S1(until)];        // stands silently when the shot opens
const pop = (h, id, key, lead = LEAD, until = id) => [h, V(id, key, lead), 0, S1(until)];   // pops on its word
const STAGED = [
  // enno 05.12.: not everything pops. Figures and setting already stand at the cut; only what the voice newly brings in pops on its word.
  [H_carHook, null, 0, S1('hook')], pop(H_eins, 'hook', 'autofahrt'), pop(H_nameB, 'hook', 'frau'),
  pre(H_carl, 'mann'), pop(H_qMann, 'mann', 'nichts'),
  pre(H_carl2, 'beweisen'), pre(H_carB, 'beweisen'), pop(H_kauf, 'beweisen', 'niemand'),
  pre(H_carL, 'leute'), pre(H_p1, 'leute'), pre(H_p2, 'leute'), pop(H_burst, 'leute', 'laut'),
  ...SMOKE.map((h) => pre(h, 'leute')),
  pre(H_carLos, 'los'), pre(H_berthaLos, 'los'), pop(H_pst, 'los', 'heimlich'),
  pre(H_carS, 'soehne'), ...DUST.map((h) => pre(h, 'soehne')), pop(H_100, 'soehne', 'hundert'),
  pre(H_carT, 'tanken'), pre(H_pump, 'tanken'), pop(H_cross, 'tanken', 'tankstellen', LEAD - 0.1),
  pre(H_apoSign, 'apotheke'), pre(H_berthaA, 'apotheke'), pre(H_bottle, 'apotheke'), pre(H_apoMann, 'apotheke'),
  ...BUBBLES.map((h, i) => pop(h, 'apotheke', 'putzmittel', LEAD - i * 0.12)),
  pre(H_pipe, 'leitung', 'hutnadel'), [H_clog, S0('leitung') - 0.6, S0('leitung'), S1('hutnadel')], pop(H_warn, 'leitung', 'verstopft', LEAD - 0.15),
  pre(H_berthaH, 'hutnadel'), pop(H_pin, 'hutnadel', 'hutnadel'),
  ...DROPS.map((h) => [h, S0('hutnadel') - 0.6, V('hutnadel', 'frei', -0.05), S1('hutnadel')]),   // stand silently, shown when the clog is out
  pre(H_cable, 'kabel'), [H_spark, S0('kabel') - 0.6, S0('kabel'), V('kabel', 'strumpfband', -0.15)], pre(H_berthaK, 'kabel'), pop(H_garter, 'kabel', 'strumpfband'),
  pre(H_wheel, 'bremsen'), pre(H_block, 'bremsen'), pre(H_schuster, 'bremsen'), pop(H_leder, 'bremsen', 'leder'),
  pre(H_pfz, 'ankunft'), pre(H_carA, 'ankunft'), pop(H_tele, 'ankunft', 'telegramm'),
  ...CROWD.map((h) => pre(h, 'reden')), ...SAY.map((h, i) => pop(h, 'reden', 'reden', LEAD - i * 0.14)), pre(H_carR, 'reden'),
  ...(SC.frage ? [pre(H_carF, 'frage'), pop(H_frage, 'frage', 'getraut')] : []),   // the question is optional
  [H_berthaZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_carZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1],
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
const lin = (a, b, t) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
const hop = (t, a, d = 0.42, hgt = 0.45) => (t > a && t < a + d ? Math.sin((t - a) / d * Math.PI) * hgt : 0);
const rattle = (t, k = 1) => 0.035 * k * Math.abs(Math.sin(t * 17));
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // hook: the car rolls slowly to the right
  place(H_carHook, 0.8 * lin(PRE, S1('hook'), t), 0, rattle(t));
  // leute: the car rattles, smoke rises
  place(H_carL, 0, 0, rattle(t, 1.6)); place(H_burst, 0, 0, H_burst.lift);
  for (const [i, h] of SMOKE.entries()) place(h, -0.25 * Math.sin(t * 1.3 + i), 0, h.lift + 0.15 * Math.sin(t * 1.7 + i * 2));
  // los: on "Auto" the car starts to roll
  place(H_carLos, 0.5 * ease(V('los', 'auto', 0.05), S1('los'), t), 0, rattle(t) * (t > V('los', 'auto', 0.05) ? 1 : 0));
  // soehne: the car drives across the frame, dust behind it
  const xs = 5.2 * lin(S0('soehne'), S1('soehne'), t); place(H_carS, xs, 0, rattle(t));
  for (const [i, h] of DUST.entries()) { const w = ((t * 1.6 + i / 3) % 1); place(h, xs - 3.0 - w * 1.2, -0.2, 0.05 + w * 0.5); h.group.scale.setScalar(0.6 + w * 0.6); }
  // tanken: the car rolls to a stop
  place(H_carT, -0.6 * (1 - ease(S0('tanken'), S0('tanken') + 1.2, t)), 0, 0);
  // apotheke: bubbles float
  for (const [i, h] of BUBBLES.entries()) place(h, 0, 0, h.lift + 0.12 * Math.sin(t * 2 + i * 1.7));
  // hutnadel: the pin slides into the pipe, the clog pops out of the far end, drops follow
  const kp = ease(V('hutnadel', 'hutnadel', -0.25), V('hutnadel', 'frei', 0.05), t); place(H_pin, 1.1 * kp);
  const kc = ease(V('hutnadel', 'frei', 0.05), V('hutnadel', 'frei', -0.45), t); place(H_clog, 0.9 * kc, 0, -0.5 * kc * kc);
  for (const [i, h] of DROPS.entries()) place(h, 0.3 * i, 0, 0.9 - 0.5 * ((t * 1.4 + i * 0.33) % 1));
  // kabel: the spark flickers
  H_spark.group.scale.setScalar(0.85 + 0.2 * Math.abs(Math.sin(t * 13)));
  // bremsen: the cobbler hammers
  place(H_schuster, 0, 0, Math.max(0, Math.sin(t * 9)) * 0.12 * (t > V('bremsen', 'leder', 0) ? 1 : 0));
  // ankunft: the car rolls in from the left and stops
  place(H_carA, -6.0 * (1 - ease(S0('ankunft'), V('ankunft', 'telegramm', 0.6), t)), 0, rattle(t) * (t < V('ankunft', 'telegramm', 0.6) ? 1 : 0));
  // reden: bubbles bob, the car hops in
  for (const [i, h] of SAY.entries()) place(h, 0, 0, h.lift + 0.1 * Math.sin(t * 2.4 + i * 2));
  // cta: Bertha hops once on "Welt"
  place(H_berthaZ, 0, 0, hop(t, V('cta', 'welt', 0.05), 0.45, 0.35));
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',     [ROAD.x - 12.0, 2.6, CAR_Z - 0.4], 0.0, 22, 21.0, 20.0, 'day'],
  ['mann',     [TOWN.x + 0.2, 2.6, TOWN.z + 2.2], 0.03, 22, 17.0, 16.0, 'day'],
  ['beweisen', [TOWN.x + 0.0, 2.6, TOWN.z + 2.0], -0.02, 22, 21.5, 20.5, 'day'],
  ['leute',    [TOWN.x + 0.0, 2.6, TOWN.z + 2.4], 0.02, 22, 24.0, 23.0, 'day'],
  ['los',      [TOWN.x + 0.15, 2.5, TOWN.z + 2.2], -0.03, 22, 22.5, 21.5, 'dusk'],
  ['soehne',   [ROAD.x - 2.6, 2.6, CAR_Z - 0.4], 0.0, 20, 22.0, 21.5, 'day'],
  ['tanken',   [ROAD.x + 7.2, 2.4, CAR_Z - 0.2], 0.02, 22, 24.0, 23.0, 'day'],
  ['apotheke', [APO.x + 0.0, 1.0, APO.z + 0.6], 0.0, 18, 21.0, 20.0, 'day'],
  ['leitung',  [PX + 0.85, 1.6, PZ], 0.02, 22, 14.0, 13.0, 'day'],
  ['hutnadel', [PX + 0.1, 2.0, PZ], -0.02, 22, 22.0, 21.0, 'day'],
  ['kabel',    [KX + 0.0, 2.0, KZ], 0.02, 22, 19.0, 18.0, 'day'],
  ['bremsen',  [BX + 0.45, 1.9, BZ], -0.02, 22, 20.5, 19.5, 'day'],
  ['ankunft',  [PFZ.x + 4.0, 2.7, PFZ.z + 1.6], 0.0, 22, 25.5, 24.5, 'dusk'],
  ['reden',    [TOWN.x + 0.0, 3.2, TOWN.z + 2.8], 0.0, 22, 23.5, 22.5, 'day'],
  ['frage',    [ROAD.x + 34.7, 2.6, CAR_Z - 0.4], 0.03, 22, 22.5, 21.5, 'day'],
  ['cta',      [END.x - 0.25, 3.6, END.z + 0.6], 0.0, 24, 26.0, 25.0, 'day'],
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
  let tgt = s.tgt;
  if (s.id === 'soehne') tgt = [tgt[0] + 0.75 * 5.2 * lin(S0('soehne'), S1('soehne'), t), tgt[1], tgt[2]];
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
window.__NAMED = { H_carHook, H_eins, H_nameB, H_carl, H_qMann, H_carl2, H_carB, H_kauf, H_carL, H_p1, H_p2, H_burst, SMOKE, H_carLos, H_berthaLos, H_pst,
  H_carS, H_100, H_carT, H_pump, H_cross, H_apoSign, H_berthaA, H_apoMann, H_bottle, BUBBLES, H_pipe, H_clog, H_warn, H_berthaH, H_pin, H_cable, H_spark, H_garter, H_berthaK,
  H_wheel, H_block, H_leder, H_schuster, H_pfz, H_carA, H_tele, H_carR, CROWD, SAY, H_carF, H_frage, H_berthaZ, H_carZ, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
