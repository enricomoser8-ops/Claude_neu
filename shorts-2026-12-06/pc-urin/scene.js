// Der Kaiser und die Urin-Steuer - Papercraft-Short 06.12. (key urin), 9:16, 30 fps, gebaut mit dem papercraft-Skill
// (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-benz 05.12. Alle Zeiten kommen aus data/timeline.json
// (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am Satzanfang, Aufpoppen auf den
// Stichwoertern (Papiergeraeusch nur dort).
//
// PAPER SPEC
// BRIEF   Das alte Rom um 70 n. Chr.: Strasse mit Steinplatten, rote Ziegeldaecher, Saeulen, grosse Tontoepfe am Strassenrand.
//         Eine Waescherei: ein Waescher tritt in einem Bottich (gelbliche Bruehe, sonst nichts Ekliges) die Kleider, Waescheleine.
//         Kaiser Vespasian (Lorbeerkranz, Toga mit Purpurstreifen), die leere Staatskasse, die Steuer-Schriftrolle,
//         sein Sohn Titus haelt sich die Nase zu, eine Goldmuenze unter der Nase, Schild "Geld stinkt nicht".
//         Paris: ein gruenes Strassen-Pissoir ("Vespasienne"), die franzoesische Flagge. Komisch, nicht eklig.
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: Vespasian neben einem grossen Tontopf an der Strasse.
// MOTION  Welt + Hauptfiguren stehen beim Schnitt schon; nur 1-2 neue Dinge pro Satz poppen auf ihrem Stichwort auf (enno 05.12.).
//         Der Waescher tritt im Bottich, Blasen und Glanz schweben, die Muenze wippt unter Titus' Nase.
// STOCK   Karton, Packpapier, Marmor, Terrakotta.
// PALETTE Papier #d9cdb4, Steinplatten #b5ab98, Terrakotta #b8643a, Ziegel #b24a30, Putz #e6c79a/#d99a6a, Marmor #ece6da,
//         Toga #f1ebdc, Purpur #6a2a5a, Lorbeer #4f7a3a, Haut #ecc8a2, Gold #d4a940, Bottich #9a6a40, Bruehe #e6cf6a,
//         Pissoir-Gruen #2f6a4a, Blau/Weiss/Rot der Flagge.
// LIGHT   weiches Tageslicht von links (Fill 0,9); dusk fuer die leere Staatskasse.
// LENS    fov 26 (kurze Seite), Pitch 18-26, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Steinplatten in der Strasse, Terrakotta-Fliesen in der Waescherei, Marmor vor dem Palast, Pflaster in Paris,
//         helles Feld am Schluss.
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
  ground: '#d9cdb4', washA: '#d2c4a6', washB: '#e4d9c2', stone: '#b5ab98', stoneL: '#c8bfae', stoneD: '#a49a88', ink: '#2e2118',
  terra: '#b8643a', terraL: '#d08a5a', tile: '#c9875a', roof: '#b24a30', marble: '#ece6da', marbleD: '#d6cbb6',
  toga: '#f1ebdc', togaD: '#ddd2bc', purple: '#6a2a5a', laurel: '#4f7a3a', laurelL: '#7aa45a', skin: '#ecc8a2', hairG: '#9a948a',
  hairD: '#3a2a1e', gold: '#d4a940', goldD: '#a8802a', wood: '#9a6a40', woodD: '#5e4430', iron: '#4a423a', broth: '#e6cf6a',
  green: '#2f6a4a', greenD: '#1f4a34', red: '#c0392b', blue: '#2f5f9a', fr_blue: '#22408a', fr_red: '#c8302e', cream: '#f6efe0',
};
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30,
  bounds: { x0: -56, x1: 50, z0: -24, z1: 46 },
  view: { yaw: 0, pitch: 28, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff4e2', keyIntensity: 3.0, fill: '#efe6d6', fillIntensity: 0.9, leak: '#8a6a4a', sky: '#f4eee2', ground: '#c8b89a' },
  lens: { haze: '#e2d8c4', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(70);

// areas
const STREET = { x: 0, z: 0 }, LAUNDRY = { x: -30, z: 2 }, PALACE = { x: 28, z: 0 }, PARIS = { x: 30, z: 31 }, END = { x: 6, z: 26 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  // Rome: big irregular paving slabs
  const slabs = (cx, cz, w, d) => {
    torn([[cx - w, cz - d], [cx + w, cz - d], [cx + w, cz + d], [cx - w, cz + d]], C.stone, 'rgba(255,245,225,0.45)');
    for (let z = cz - d + 0.15; z < cz + d - 0.9; z += 1.05) { let x = cx - w + 0.15 + r() * 0.5;
      while (x < cx + w - 0.9) { const sw = 1.1 + r() * 0.9, ww = Math.min(sw, cx + w - 0.15 - x);
        g.fillStyle = P2.rgba(r() < 0.5 ? C.stoneL : C.stoneD, 0.6); g.fillRect(X(x) + 2, Z(z) + 2, ww * ppu - 4, 0.95 * ppu - 4); x += sw; } }
  };
  slabs(STREET.x, STREET.z, 15, 9);
  // the laundry: terracotta tiles
  torn([[LAUNDRY.x - 14, LAUNDRY.z - 8], [LAUNDRY.x + 14, LAUNDRY.z - 8], [LAUNDRY.x + 14, LAUNDRY.z + 9], [LAUNDRY.x - 14, LAUNDRY.z + 9]], C.tile, 'rgba(255,240,220,0.45)');
  for (let x = LAUNDRY.x - 13.5; x < LAUNDRY.x + 13.5; x += 1.0) for (let z = LAUNDRY.z - 7.5; z < LAUNDRY.z + 8.5; z += 1.0) { g.fillStyle = P2.rgba(((Math.round(x) + Math.round(z)) % 2) ? '#b8764a' : '#d4966a', 0.5); g.fillRect(X(x) + 1, Z(z) + 1, 0.95 * ppu - 2, 0.95 * ppu - 2); }
  // the palace: marble squares and a red carpet
  torn([[PALACE.x - 15, PALACE.z - 9], [PALACE.x + 15, PALACE.z - 9], [PALACE.x + 15, PALACE.z + 9], [PALACE.x - 15, PALACE.z + 9]], C.marbleD, 'rgba(255,250,240,0.5)');
  for (let x = PALACE.x - 14.5; x < PALACE.x + 14.5; x += 1.5) for (let z = PALACE.z - 8.5; z < PALACE.z + 8.5; z += 1.5) { g.fillStyle = P2.rgba(((Math.round(x / 1.5) + Math.round(z / 1.5)) % 2) ? '#e8e0d0' : '#cfc4b0', 0.6); g.fillRect(X(x), Z(z), 1.5 * ppu, 1.5 * ppu); }
  // Paris: grey cobbles and a pale pavement
  torn([[PARIS.x - 14, PARIS.z - 8], [PARIS.x + 14, PARIS.z - 8], [PARIS.x + 14, PARIS.z + 8], [PARIS.x - 14, PARIS.z + 8]], '#a6a29a', 'rgba(255,250,240,0.45)');
  for (let z = PARIS.z - 7.6; z < PARIS.z + 7.6; z += 0.55) for (let x = PARIS.x - 13.6 + ((Math.round(z * 4) % 2) ? 0.3 : 0); x < PARIS.x + 13.6; x += 0.62) {
    g.fillStyle = P2.rgba(r() < 0.5 ? '#8c8880' : '#bcb8b0', 0.55); g.beginPath(); g.ellipse(X(x), Z(z), 0.27 * ppu, 0.2 * ppu, 0, 0, 7); g.fill(); }
  torn([[PARIS.x - 14, PARIS.z - 3.4], [PARIS.x + 14, PARIS.z - 3.4], [PARIS.x + 14, PARIS.z - 0.8], [PARIS.x - 14, PARIS.z - 0.8]], '#cfcac0', 'rgba(255,250,240,0.5)');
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
const smileO = (gg, ink, x, y) => { gg.fillStyle = ink('#7a2a22', 'print'); D.ell(gg, x, y, 0.08, 0.06); };
// the laurel wreath: two rows of small leaves round the head, tied at the back
function wreath(gg, ink, y, rx = 0.36) {
  for (let i = 0; i <= 9; i++) { const u = i / 9, x = -rx + u * 2 * rx, yy = y + 0.05 * Math.sin(u * Math.PI);
    gg.fillStyle = ink(i % 2 ? C.laurel : C.laurelL); D.ell(gg, x, yy + 0.07, 0.07, 0.12); gg.fillStyle = ink(i % 2 ? C.laurelL : C.laurel); D.ell(gg, x + 0.03, yy - 0.05, 0.06, 0.1); }
}
// a Roman in a toga: tunic to the shin, the toga draped over the left shoulder with a coloured border.
// o.head(gg, ink) draws the head; o.reach: the right arm stretches up and out (to hold a coin); o.nose: the right hand pinches the nose
function togaBody(gg, ink, { border = C.purple, reach = false, nose = false, head } = {}) {
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.3, 0.1, 0.2, 0.75, 0.06); D.rect(gg, 0.1, 0.1, 0.2, 0.75, 0.06);
  gg.fillStyle = ink('#7a4a2a'); D.rect(gg, -0.36, 0, 0.3, 0.12, 0.05); D.rect(gg, 0.06, 0, 0.3, 0.12, 0.05);
  gg.fillStyle = ink('#7a4a2a', 'print'); for (const x of [-0.2, 0.2]) { D.rect(gg, x - 0.11, 0.3, 0.22, 0.04); D.rect(gg, x - 0.11, 0.5, 0.22, 0.04); }
  gg.fillStyle = ink(C.toga); D.poly(gg, [[-0.68, 0.72], [0.68, 0.72], [0.6, 2.7], [0.3, 2.8], [-0.3, 2.8], [-0.6, 2.7]]);
  gg.fillStyle = ink(C.togaD); D.poly(gg, [[-0.62, 2.72], [-0.22, 2.8], [0.68, 1.25], [0.68, 0.85]]);                  // the drape across the chest
  gg.fillStyle = ink(border); D.poly(gg, [[-0.3, 2.79], [-0.2, 2.8], [0.68, 1.27], [0.68, 1.12]]);                      // its border
  gg.fillStyle = ink(C.togaD, 'print'); D.rect(gg, -0.4, 0.8, 0.03, 1.0); D.rect(gg, -0.12, 0.8, 0.03, 0.7); D.rect(gg, 0.3, 0.8, 0.03, 0.4);
  gg.fillStyle = ink(C.toga); D.rect(gg, -0.86, 1.45, 0.24, 1.3, 0.1);                                                  // left arm in the toga
  gg.fillStyle = ink(C.skin); D.ell(gg, -0.74, 1.42, 0.11, 0.11);
  if (reach) { gg.fillStyle = ink(C.toga); D.poly(gg, [[0.45, 2.75], [0.62, 2.48], [0.98, 2.62], [0.9, 2.86]]);
    gg.fillStyle = ink(C.skin); D.poly(gg, [[0.88, 2.62], [1.42, 2.82], [1.38, 2.98], [0.86, 2.84]]); D.ell(gg, 1.5, 2.92, 0.13, 0.12); }
  else if (nose) { gg.fillStyle = ink(C.skin); D.poly(gg, [[0.46, 2.55], [0.66, 2.45], [0.26, 2.92], [0.1, 2.84]]); }
  else { gg.fillStyle = ink(C.skin); D.rect(gg, 0.6, 1.55, 0.2, 1.1, 0.09); D.ell(gg, 0.7, 1.5, 0.11, 0.11); }
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.74, 0.2, 0.16);
  head(gg, ink);
  if (nose) { gg.fillStyle = ink(C.skin); D.ell(gg, 0.02, 3.0, 0.12, 0.11); }
}
// Vespasian: an older man, a bald crown with grey hair at the sides, a broad face, the laurel wreath
const vespHead = (mood = 'smile') => (gg, ink) => {
  gg.fillStyle = ink(C.skin); D.ell(gg, 0, 3.12, 0.35, 0.38); D.ell(gg, -0.35, 3.08, 0.07, 0.1); D.ell(gg, 0.35, 3.08, 0.07, 0.1);
  gg.fillStyle = ink(C.hairG); D.ell(gg, -0.31, 3.2, 0.08, 0.14); D.ell(gg, 0.31, 3.2, 0.08, 0.14);
  wreath(gg, ink, 3.36, 0.37);
  gg.fillStyle = ink('#c89a7a', 'print'); D.rect(gg, -0.16, 3.33, 0.32, 0.025); D.rect(gg, -0.1, 3.27, 0.2, 0.025);   // forehead lines
  eyes(gg, ink, 3.14, 0.12); gg.fillStyle = ink('#c89a7a', 'print'); D.poly(gg, [[-0.03, 3.08], [0.05, 3.08], [0.0, 2.98]]);
  if (mood === 'smile') smile(gg, ink, 2.9, 0.2); else if (mood === 'o') smileO(gg, ink, 0, 2.9); else flat(gg, ink, 2.9, 0.18);
};
// Titus: young, short dark curls, no wreath
const titusHead = (mood = 'flat') => (gg, ink) => {
  gg.fillStyle = ink(C.skin); D.ell(gg, 0, 3.12, 0.31, 0.37);
  gg.fillStyle = ink(C.hairD); D.ell(gg, 0, 3.38, 0.32, 0.15); for (let i = 0; i < 6; i++) D.ell(gg, -0.28 + i * 0.112, 3.42, 0.07, 0.07); D.ell(gg, -0.29, 3.22, 0.06, 0.12); D.ell(gg, 0.29, 3.22, 0.06, 0.12);
  if (mood === 'eklig') { gg.fillStyle = ink('#1d140c', 'print'); D.rect(gg, -0.2, 3.15, 0.14, 0.035); D.rect(gg, 0.06, 3.15, 0.14, 0.035);   // squeezed eyes
    D.poly(gg, [[-0.22, 3.3], [-0.05, 3.25], [-0.05, 3.22], [-0.22, 3.26]]); D.poly(gg, [[0.22, 3.3], [0.05, 3.25], [0.05, 3.22], [0.22, 3.26]]); }
  else { eyes(gg, ink, 3.14, 0.11); gg.fillStyle = ink('#1d140c', 'print'); D.rect(gg, -0.19, 3.26, 0.13, 0.03); D.rect(gg, 0.06, 3.26, 0.13, 0.03); }
  if (mood === 'eklig') { gg.fillStyle = ink('#8a4a36', 'print'); D.poly(gg, [[-0.12, 2.86], [-0.04, 2.9], [0.04, 2.86], [0.12, 2.9], [0.12, 2.87], [0.04, 2.83], [-0.04, 2.87], [-0.12, 2.83]]); }
  else if (mood === 'o') smileO(gg, ink, 0, 2.9); else flat(gg, ink, 2.9);
};
const vesp = (o = {}) => figure('Vespasian', (gg, ink) => togaBody(gg, ink, { reach: o.reach, head: vespHead(o.mood || 'smile') }), { w: o.reach ? 3.4 : 2.0, h: 3.95, side: C.toga, tag: o.tag, tagW: o.tagW || 3.6 });
const titus = (o = {}) => figure('Titus', (gg, ink) => togaBody(gg, ink, { border: '#9a3a3a', nose: o.nose, head: titusHead(o.mood || 'flat') }), { h: 3.85, side: C.toga, tag: o.tag, tagW: o.tagW || 2.8 });
// the washer: short tunic, bare arms, a cloth over the shoulder; stands in his tub (the tub hides his legs)
const drawWasher = (gg, ink) => {
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.3, 0.1, 0.22, 1.0, 0.07); D.rect(gg, 0.08, 0.1, 0.22, 1.0, 0.07);
  gg.fillStyle = ink('#b8956a'); D.poly(gg, [[-0.62, 0.95], [0.62, 0.95], [0.52, 2.75], [-0.52, 2.75]]);
  gg.fillStyle = ink('#8a6a44'); D.rect(gg, -0.6, 1.6, 1.2, 0.14, 0.04);                                              // belt
  gg.fillStyle = ink(C.skin); D.poly(gg, [[-0.4, 2.66], [-0.66, 2.62], [-0.95, 1.9], [-0.78, 1.84], [-0.4, 2.3]]); D.poly(gg, [[0.4, 2.66], [0.66, 2.62], [0.95, 1.9], [0.78, 1.84], [0.4, 2.3]]);
  D.ell(gg, -0.9, 1.82, 0.11, 0.11); D.ell(gg, 0.9, 1.82, 0.11, 0.11);
  gg.fillStyle = ink('#5a8ab8'); D.poly(gg, [[0.15, 2.75], [0.52, 2.75], [0.55, 2.1], [0.3, 2.2]]);                     // a blue cloth over the shoulder
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.7, 0.2, 0.16); D.ell(gg, 0, 3.08, 0.3, 0.36);
  gg.fillStyle = ink('#6a4a30'); D.ell(gg, 0, 3.34, 0.31, 0.14); D.ell(gg, -0.27, 3.2, 0.06, 0.1); D.ell(gg, 0.27, 3.2, 0.06, 0.1);
  eyes(gg, ink, 3.1, 0.11); smile(gg, ink, 2.92, 0.18);
};
// a passer-by in a tunic with a jug on his shoulder
const drawCarrier = (gg, ink) => {
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.3, 0.1, 0.22, 0.9, 0.07); D.rect(gg, 0.08, 0.1, 0.22, 0.9, 0.07);
  gg.fillStyle = ink('#7a4a2a'); D.rect(gg, -0.36, 0, 0.3, 0.12, 0.05); D.rect(gg, 0.06, 0, 0.3, 0.12, 0.05);
  gg.fillStyle = ink('#8a5a8a'); D.poly(gg, [[-0.6, 0.85], [0.6, 0.85], [0.5, 2.75], [-0.5, 2.75]]);
  gg.fillStyle = ink('#6a3a6a', 'print'); D.rect(gg, -0.58, 0.95, 1.16, 0.05);
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.74, 1.5, 0.2, 1.15, 0.09); D.ell(gg, -0.64, 1.46, 0.11, 0.11);
  D.poly(gg, [[0.5, 2.6], [0.66, 2.5], [0.82, 3.35], [0.66, 3.42]]); D.ell(gg, 0.74, 3.45, 0.1, 0.1);
  gg.fillStyle = ink(C.terra); D.ell(gg, 0.62, 3.75, 0.36, 0.34); D.rect(gg, 0.5, 3.95, 0.24, 0.25, 0.04);              // the jug
  gg.fillStyle = ink(C.skin); D.rect(gg, -0.1, 2.7, 0.2, 0.16); D.ell(gg, 0, 3.08, 0.3, 0.36);
  gg.fillStyle = ink('#2a1e16'); D.ell(gg, 0, 3.34, 0.31, 0.14);
  eyes(gg, ink, 3.1, 0.11); flat(gg, ink, 2.92);
};

// ---------------------------------------------------------------- props
const disc = (ch, r, lift, col, x, z, yaw = 0, o = {}) => piece(discPts(r, lift, 'disc ' + ch), discPaint(ch, r, lift, col), x, z, yaw, { res: 1.3, ...o });
const sign = (lines, o, x, z, yaw = 0, po = {}) => { const [p, pa] = signCard(lines, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
// a big clay pot (dolium): round belly, short neck, dark mouth
const potPiece = (s = 1, name = 'topf') => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.terra); D.ell(gg, 0, 1.0 * s, 0.85 * s, 0.98 * s); D.rect(gg, -0.42 * s, 1.7 * s, 0.84 * s, 0.42 * s, 0.05);
  gg.fillStyle = ink(C.terraL, 'print'); D.rect(gg, -0.7 * s, 1.25 * s, 1.4 * s, 0.07 * s); D.rect(gg, -0.78 * s, 0.85 * s, 1.56 * s, 0.07 * s);
  gg.fillStyle = ink('#9a4e2a'); D.ell(gg, 0, 2.14 * s, 0.56 * s, 0.13 * s);
  gg.fillStyle = ink('#3a2418', 'print'); D.ell(gg, 0, 2.15 * s, 0.42 * s, 0.07 * s);
}, { w: 1.9 * s, h: 2.35 * s, name });
// an amphora on a marble pedestal with a gold band
const amphoraPiece = () => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.marble); D.rect(gg, -0.75, 0, 1.5, 0.25, 0.04); D.rect(gg, -0.55, 0.25, 1.1, 1.1, 0.04); D.rect(gg, -0.75, 1.35, 1.5, 0.22, 0.04);
  gg.fillStyle = ink(C.marbleD, 'print'); D.rect(gg, -0.4, 0.35, 0.05, 0.9); D.rect(gg, 0.35, 0.35, 0.05, 0.9);
  gg.fillStyle = ink(C.terra); D.poly(gg, [[-0.12, 1.57], [0.12, 1.57], [0.5, 2.1], [0.55, 2.9], [0.25, 3.35], [0.2, 3.85], [-0.2, 3.85], [-0.25, 3.35], [-0.55, 2.9], [-0.5, 2.1]]);
  D.poly(gg, [[-0.22, 3.7], [-0.5, 3.6], [-0.45, 3.0], [-0.36, 3.05], [-0.38, 3.5], [-0.2, 3.55]]); D.poly(gg, [[0.22, 3.7], [0.5, 3.6], [0.45, 3.0], [0.36, 3.05], [0.38, 3.5], [0.2, 3.55]]);
  gg.fillStyle = ink(C.gold); D.rect(gg, -0.55, 2.55, 1.1, 0.16);
  gg.fillStyle = ink('#9a4e2a'); D.rect(gg, -0.26, 3.82, 0.52, 0.12, 0.04);
}, { w: 1.7, h: 4.0, name: 'amphore' });
// the laundry tub: wooden staves, iron bands, a yellowish brew with a cloth in it
const tubPiece = (name = 'bottich') => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.wood); D.poly(gg, [[-1.2, 0], [1.2, 0], [1.4, 1.25], [-1.4, 1.25]]);
  gg.fillStyle = ink(C.woodD, 'print'); for (let k = -3; k <= 3; k++) D.poly(gg, [[k * 0.34 - 0.02, 0.02], [k * 0.34 + 0.02, 0.02], [k * 0.4 + 0.02, 1.22], [k * 0.4 - 0.02, 1.22]]);
  gg.fillStyle = ink(C.iron); D.poly(gg, [[-1.24, 0.22], [1.24, 0.22], [1.27, 0.38], [-1.27, 0.38]]); D.poly(gg, [[-1.33, 0.9], [1.33, 0.9], [1.36, 1.06], [-1.36, 1.06]]);
  gg.fillStyle = ink(C.woodD); D.ell(gg, 0, 1.28, 1.45, 0.24);
  gg.fillStyle = ink(C.broth); D.ell(gg, 0, 1.3, 1.3, 0.17);
  gg.fillStyle = ink('#c8504a'); D.poly(gg, [[0.35, 1.3], [0.95, 1.3], [0.85, 1.42], [0.45, 1.44]]);
}, { w: 3.0, h: 1.6, name });
// the washing line: two posts, a sagging rope, tunics hung out to dry
const linePts = P2.fromDrawing((g) => { D.rect(g, -3.6, 0, 0.18, 3.4); D.rect(g, 3.42, 0, 0.18, 3.4); D.rect(g, -3.5, 3.0, 7.0, 0.1);
  for (const [x, w, h] of [[-2.4, 1.1, 1.3], [-0.9, 1.0, 1.5], [0.6, 1.2, 1.2], [2.1, 1.0, 1.4]]) D.rect(g, x - w / 2, 3.05 - h, w, h, 0.08); }, { w: 7.6, h: 3.5, name: 'leine' });
const linePaint = (P) => { plain(C.woodD)(P);
  P.layer((g) => { g.fillRect(-3.5, 3.0, 7.0, 0.08); }, '#d8c8a0', { lip: 0.2 });
  for (const [x, w, h, c] of [[-2.4, 1.1, 1.3, '#c8504a'], [-0.9, 1.0, 1.5, '#f1ebdc'], [0.6, 1.2, 1.2, '#5a8ab8'], [2.1, 1.0, 1.4, '#d8a84a']])
    P.layer((g) => { g.beginPath(); g.roundRect(x - w / 2, 3.05 - h, w, h, 0.08); g.fill(); }, c, { lip: 0.8, shadow: 1 }); };
// soap bubbles (urine loosens grease and dirt)
const bubblePts = (r) => P2.fromDrawing((g) => { D.rect(g, -0.05, 0, 0.1, 0.6); D.ell(g, 0, 0.55 + r, r, r); }, { w: 2 * r + 0.2, h: 0.6 + 2 * r + 0.1, name: 'blase' });
const bubblePaint = (r) => (P) => { plain('#8a7a66')(P); P.layer((g) => { g.beginPath(); g.arc(0, 0.55 + r, r, 0, 7); g.fill(); }, '#d6eef4', { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.arc(-r * 0.35, 0.55 + r * 1.35, r * 0.22, 0, 7); g.fill(); }, '#ffffff', { lip: 0.2 }); };
// a gold sparkle (precious)
const sparkPts = P2.fromDrawing((g) => { D.rect(g, -0.04, 0, 0.08, 1.95); const n = 4, cy = 2.25; g.beginPath(); for (let i = 0; i < 2 * n; i++) { const a = i * Math.PI / n + Math.PI / 2, rr = i % 2 ? 0.14 : 0.5; g.lineTo(Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.closePath(); g.fill(); }, { w: 1.1, h: 2.8, name: 'glanz' });
const sparkPaint = (P) => { P.gradient('#fff2a0', '#e8b830', 0.5); P.felt(0.3); P.glow((g) => { g.globalAlpha = 0.9; g.fillRect(-9, -9, 18, 18); }); };
// a gold coin on a short stick: rim, a laureate head in profile
const coinPts = (r, lift, name = 'muenze') => discPts(r, lift, name);
const coinPaint = (r, lift) => (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, C.gold, { lip: 1, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r * 0.8, 0, 7); g.fill(); }, '#e2bc56', { lip: 0.3 });
  P.layer((g) => { g.beginPath(); g.ellipse(r * 0.05, lift + r * 0.98, r * 0.34, r * 0.42, 0, 0, 7); g.fill(); g.fillRect(-r * 0.2, lift + r * 0.45, r * 0.34, r * 0.3); }, C.goldD, { lip: 0.2 });
  P.layer((g) => { for (let i = 0; i < 5; i++) { g.beginPath(); g.ellipse(-r * 0.3 + i * r * 0.15, lift + r * 1.36 - Math.abs(i - 2) * r * 0.03, r * 0.07, r * 0.1, 0, 0, 7); g.fill(); } }, '#8a6a1a', { lip: 0.1 });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
const coin = (r, lift, x, z, o = {}) => piece(coinPts(r, lift), coinPaint(r, lift), x, z, 0, { res: 1.5, ...o });
// a pile of gold coins
const pilePiece = () => P2.drawnPiece((gg, ink) => {
  for (const [x, n] of [[-0.75, 5], [0, 8], [0.75, 6], [-0.38, 3], [0.4, 3]]) for (let k = 0; k < n; k++) { gg.fillStyle = ink(k % 2 ? C.gold : '#e2bc56'); D.ell(gg, x, 0.12 + k * 0.17, 0.36, 0.1); }
  gg.fillStyle = ink(C.goldD, 'print'); D.ell(gg, 0, 1.5, 0.2, 0.05);
}, { w: 2.4, h: 1.7, name: 'muenzhaufen' });
// the treasury chest: open, empty, a cobweb in the lid
const chestPiece = () => { const [pts, paint] = P2.drawnPiece((gg, ink) => {
    gg.fillStyle = ink(C.wood); D.poly(gg, [[-1.25, 1.35], [1.25, 1.35], [1.1, 2.6], [-1.1, 2.6]]);                // the open lid behind
    gg.fillStyle = ink('#5a3e28'); D.poly(gg, [[-1.08, 1.4], [1.08, 1.4], [0.96, 2.48], [-0.96, 2.48]]);
    gg.fillStyle = ink('#d8d4cc', 'print'); for (let k = 0; k < 5; k++) { const a = 0.35 + k * 0.28; D.poly(gg, [[-0.96, 2.46], [-0.96 + Math.cos(a) * 0.9, 2.46 - Math.sin(a) * 0.9], [-0.95 + Math.cos(a) * 0.9, 2.44 - Math.sin(a) * 0.9]]); }
    for (const rr of [0.35, 0.65]) for (let k = 0; k < 4; k++) { const a = 0.35 + k * 0.28, b = a + 0.28; D.poly(gg, [[-0.96 + Math.cos(a) * rr, 2.46 - Math.sin(a) * rr], [-0.96 + Math.cos(b) * rr, 2.46 - Math.sin(b) * rr], [-0.96 + Math.cos(b) * rr, 2.44 - Math.sin(b) * rr]]); }
    gg.fillStyle = ink(C.wood); D.rect(gg, -1.3, 0, 2.6, 1.4, 0.06);
    gg.fillStyle = ink('#2a1e16'); D.ell(gg, 0, 1.38, 1.22, 0.14);                                                   // empty, dark inside
    gg.fillStyle = ink(C.iron); D.rect(gg, -1.3, 0.12, 2.6, 0.12); D.rect(gg, -1.3, 1.16, 2.6, 0.12); D.rect(gg, -0.95, 0, 0.14, 1.4); D.rect(gg, 0.81, 0, 0.14, 1.4);
    gg.fillStyle = ink(C.gold); D.rect(gg, -0.16, 0.85, 0.32, 0.36, 0.04);
    gg.fillStyle = ink('#f4e6c4', 'print'); D.rect(gg, -1.0, 0.3, 2.0, 0.5, 0.05);
  }, { w: 2.8, h: 2.7, name: 'staatskasse' });
  return [pts, (P) => { paint(P); lettered('Staatskasse', { size: 0.4, y: 0.55 / 2.7, col: C.ink, maxW: 0.66 })(P); }]; };
// two crossed swords on a stick (civil war)
const swordsPts = P2.fromDrawing((g) => { D.rect(g, -0.06, 0, 0.12, 2.35); g.save(); g.translate(0, 2.3); for (const a of [0.7, -0.7]) { g.save(); g.rotate(a); D.rect(g, -0.08, -1.05, 0.16, 2.0, 0.05); D.rect(g, -0.32, -0.62, 0.64, 0.12, 0.04); g.restore(); } g.restore(); }, { w: 2.6, h: 3.4, name: 'schwerter' });
const swordsPaint = (P) => { plain('#7a6a5a')(P);
  P.layer((g) => { g.save(); g.translate(0, 2.3); for (const a of [0.7, -0.7]) { g.save(); g.rotate(a); g.fillRect(-0.07, -0.55, 0.14, 1.48); g.restore(); } g.restore(); }, '#c8ccd2', { lip: 0.8, shadow: 1 });
  P.layer((g) => { g.save(); g.translate(0, 2.3); for (const a of [0.7, -0.7]) { g.save(); g.rotate(a); g.fillRect(-0.08, -1.05, 0.16, 0.44); g.fillRect(-0.32, -0.62, 0.64, 0.12); g.restore(); } g.restore(); }, '#6a4a2a', { lip: 0.5 }); };
// the tax scroll: parchment with two rolls, on a post
const scroll = (lines, { w = 2.4, h = 2.0, post = 1.6, size = 0.5 } = {}) => {
  const pts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, post + 0.2); D.rect(g, -w / 2, post, w, h); D.ell(g, -w / 2 - 0.02, post + 0.05, 0.12, 0.12); D.ell(g, w / 2 + 0.02, post + 0.05, 0.12, 0.12); D.ell(g, -w / 2 - 0.02, post + h, 0.12, 0.12); D.ell(g, w / 2 + 0.02, post + h, 0.12, 0.12); },
    { w: w + 0.5, h: post + h + 0.3, name: 'rolle ' + lines[0] });
  return [pts, (P) => { plain('#8a6440')(P);
    P.layer((g) => { g.fillRect(-w / 2 + 0.05, post + 0.1, w - 0.1, h - 0.2); }, '#f2e2b8', { lip: 1, shadow: 1 });
    P.layer((g) => { g.beginPath(); g.roundRect(-w / 2 - 0.12, post - 0.08, w + 0.24, 0.26, 0.12); g.fill(); g.beginPath(); g.roundRect(-w / 2 - 0.12, post + h - 0.13, w + 0.24, 0.26, 0.12); g.fill(); }, '#d8c08a', { lip: 0.8, shadow: 1 });
    P.layer((g) => { g.fillRect(-w / 2 + 0.3, post + 0.32, w - 0.6, 0.05); }, C.red, { lip: 0.2 });
    lines.forEach((t, i) => lettered(t, { size, y: (post + h * (1 - (i + 1) / (lines.length + 1)) + 0.05) / (post + h + 0.3), col: C.ink, maxW: (w - 0.5) / (w + 0.5) })(P)); }];
};
// a speech bubble on a stick
const bubbleSay = (txt, w = 2.3) => { const h = 1.25, post = 0.5;
  const pts = P2.fromDrawing((g) => { D.rect(g, -0.07, 0, 0.14, post + 0.2); D.ell(g, 0, post + h / 2 + 0.15, w / 2, h / 2); D.poly(g, [[-0.35, post + 0.3], [0.1, post + 0.3], [-0.5, 0.15]]); }, { w: w + 0.3, h: post + h + 0.4, name: 'sprechblase' });
  return [pts, (P) => { plain('#8a7a66')(P); P.layer((g) => { g.beginPath(); g.ellipse(0, post + h / 2 + 0.15, w / 2 - 0.06, h / 2 - 0.06, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(-0.3, post + 0.32); g.lineTo(0.05, post + 0.32); g.lineTo(-0.45, 0.2); g.closePath(); g.fill(); }, '#fbf7ee', { lip: 1, shadow: 1 });
    lettered(txt, { size: 0.5, y: (post + h / 2 + 0.15) / (post + h + 0.4), col: C.ink, maxW: (w * 0.62) / (w + 0.3) })(P); }]; };
const say = (txt, w, x, z, lift) => { const [p, pa] = bubbleSay(txt, w); const h = piece(p, pa, x, z, 0, { res: 1.3 }); h.lift = lift; return h; };
// the Vespasienne: a small green cast-iron street booth in Paris (screens, a lattice band, a little roof with a finial)
const boothPiece = () => P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.greenD); for (const x of [-1.25, -0.45, 0.35, 1.1]) D.rect(gg, x, 0, 0.15, 0.4);
  gg.fillStyle = ink(C.green); D.rect(gg, -1.35, 0.35, 2.7, 2.1, 0.06);
  gg.fillStyle = ink(C.greenD, 'print'); for (let k = 0; k < 6; k++) D.rect(gg, -1.2 + k * 0.46, 0.45, 0.06, 1.9); D.rect(gg, -1.3, 1.35, 2.6, 0.06);
  gg.fillStyle = ink(C.greenD); D.rect(gg, -1.35, 2.45, 2.7, 0.55);
  gg.fillStyle = ink('#9ab8a0', 'print'); for (let k = 0; k < 9; k++) D.rect(gg, -1.22 + k * 0.3, 2.52, 0.14, 0.4);
  gg.fillStyle = ink(C.green); D.poly(gg, [[-1.6, 3.0], [1.6, 3.0], [1.0, 3.45], [-1.0, 3.45]]); D.ell(gg, 0, 3.5, 0.75, 0.22);
  gg.fillStyle = ink(C.greenD); D.rect(gg, -0.06, 3.6, 0.12, 0.5); D.ell(gg, 0, 4.12, 0.14, 0.14);
  gg.fillStyle = ink('#c9a046', 'print'); D.rect(gg, -1.55, 3.0, 3.1, 0.05);
}, { w: 3.4, h: 4.3, name: 'vespasienne' });
// the French flag on a pole: blue at the pole, white, red
const flagPts = P2.fromDrawing((g) => { D.rect(g, -1.42, 0, 0.14, 4.6); D.ell(g, -1.35, 4.62, 0.12, 0.12); D.rect(g, -1.3, 3.05, 2.6, 1.5); }, { w: 3.0, h: 4.8, name: 'flagge' });
const flagPaint = (P) => { plain('#8a8a86')(P);
  P.layer((g) => { g.fillRect(-1.3, 3.05, 0.87, 1.5); }, C.fr_blue, { lip: 0.6 }); P.layer((g) => { g.fillRect(-0.43, 3.05, 0.86, 1.5); }, '#f6f4ee', { lip: 0.6 });
  P.layer((g) => { g.fillRect(0.43, 3.05, 0.87, 1.5); }, C.fr_red, { lip: 0.6 }); P.layer((g) => { g.beginPath(); g.arc(-1.35, 4.62, 0.12, 0, 7); g.fill(); }, C.gold, { lip: 0.4 }); };
// a marble column
const colPts = (hgt = 5.4) => P2.fromDrawing((g) => { D.rect(g, -0.65, 0, 1.3, 0.32); D.rect(g, -0.45, 0.3, 0.9, hgt - 0.75); D.rect(g, -0.72, hgt - 0.48, 1.44, 0.42); D.ell(g, -0.62, hgt - 0.3, 0.2, 0.2); D.ell(g, 0.62, hgt - 0.3, 0.2, 0.2); }, { w: 1.9, h: hgt, name: 'saeule' });
const colPaint = (hgt = 5.4) => (P) => { plain(C.marble)(P); P.layer((g) => { for (const x of [-0.27, -0.09, 0.09, 0.27]) g.fillRect(x - 0.025, 0.45, 0.05, hgt - 1.05); }, C.marbleD, { lip: 0.1 }); };
// a cypress
const cyPts = P2.fromDrawing((g) => { D.rect(g, -0.14, 0, 0.28, 0.8); D.ell(g, 0, 3.0, 0.8, 2.5); }, { w: 1.8, h: 5.6, name: 'zypresse' });
const cyPaint = (P) => { P.gradient('#5a7a3e', '#2f4a26', 0.4); P.felt(0.5); P.marks('leaf', { color: '#7a9a5a', alpha: 0.7, size: 0.12, angle: 1.3 }); P.layer((g) => { g.fillRect(-0.14, 0, 0.28, 0.6); }, '#6a4a30', { lip: 0.4 }); P.innerShade('#1a2a12', { alpha: 0.35, blurPx: 8 }); };

// ---------------------------------------------------------------- the world (stands before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
// Roman houses: plaster front, a red base band, an arched door, small dark windows, red tiled roof
const romanFront = (w, col, { shop = false } = {}) => (P) => { plain(col)(P); P.felt(0.5);
  P.layer((g) => { g.fillRect(-w / 2, 0, w, 0.9); }, '#a8483a', { lip: 0.5 });
  P.layer((g) => { if (shop) { g.fillRect(-w / 2 + 0.6, 0, w - 1.2, 2.1); } else { g.fillRect(-0.6, 0, 1.2, 1.8); g.beginPath(); g.arc(0, 1.8, 0.6, 0, 7); g.fill(); }
    for (let k = 0; k < 3; k++) { const x = -w / 2 + w * (k + 0.5) / 3; g.fillRect(x - 0.35, 3.0, 0.7, 0.75); } }, '#4a3426', { lip: 0.9, shadow: 1 });
  if (shop) P.layer((g) => { g.fillRect(-w / 2 + 0.6, 0.75, w - 1.2, 0.3); }, '#e6d8b8', { lip: 0.6 });
  P.layer((g) => { g.fillRect(-w / 2, 2.55, w, 0.12); }, P2.shade(col, -0.25), { lip: 0.2 });
};
const tiles = (P) => { plain(C.roof)(P); P.marks('dot', { color: '#7a2a1a', alpha: 0.45, size: 0.1, density: 0.45 }); };
const romanHouse = (x, z, w, col, seed, o = {}) => add(H.popup(null, null, { node: boxFold({ w, d: 3.5, wallH: 4.4, roofH: 1.4, paper: H.paper, seed, print: H.cardOpts(x, z), paints: {
  front: romanFront(w, col, o), gable: plain(col), roof: tiles } }), height: 7.0, x, z, yaw: 0, self: false }));
romanHouse(STREET.x - 10.5, STREET.z - 6.6, 7, '#e6c79a', 51); romanHouse(STREET.x - 3.5, STREET.z - 6.6, 7, '#d99a6a', 52, { shop: true });
romanHouse(STREET.x + 3.5, STREET.z - 6.6, 7, '#e8d4b0', 53); romanHouse(STREET.x + 10.5, STREET.z - 6.6, 7, '#d8a878', 54, { shop: true });
for (const dx of [-6.9, 6.9]) add(H.popup(colPts(), colPaint(), { x: STREET.x + dx, z: STREET.z - 3.2, yaw: 0 }));
// the laundry (fullonica): ochre front with three dark arches, the washing line in front
add(H.popup(null, null, { node: boxFold({ w: 15, d: 4, wallH: 4.8, roofH: 1.4, paper: H.paper, seed: 61, print: H.cardOpts(LAUNDRY.x, LAUNDRY.z - 6), paints: {
  front: (P) => { plain('#d8b98a')(P); P.felt(0.5);
    P.layer((g) => { for (const x of [-4.6, 0, 4.6]) { g.fillRect(x - 1.2, 0, 2.4, 2.4); g.beginPath(); g.arc(x, 2.4, 1.2, 0, 7); g.fill(); } }, '#4a3426', { lip: 0.9, shadow: 1 });
    P.layer((g) => { g.fillRect(-7.5, 4.1, 15, 0.2); }, '#a8483a', { lip: 0.3 }); },
  gable: plain('#d8b98a'), roof: tiles } }), height: 7.0, x: LAUNDRY.x, z: LAUNDRY.z - 6, yaw: 0, self: false }));
add(H.popup(linePts, linePaint, { x: LAUNDRY.x - 0.6, z: LAUNDRY.z - 1.8, yaw: 0, res: 1.2 }));
// the palace: marble front with columns, purple banners, a dark doorway
add(H.popup(null, null, { node: boxFold({ w: 16, d: 4, wallH: 5.6, roofH: 1.6, paper: H.paper, seed: 71, print: H.cardOpts(PALACE.x, PALACE.z - 6.5), paints: {
  front: (P) => { plain(C.marble)(P); P.felt(0.4);
    P.layer((g) => { g.fillRect(-8, 4.75, 16, 0.85); g.fillRect(-8, 0, 16, 0.35); }, C.marbleD, { lip: 0.5 });
    P.layer((g) => { g.fillRect(-0.62, 0.35, 1.24, 3.1); }, '#4a3426', { lip: 0.9, shadow: 1 });
    P.layer((g) => { for (const x of [-4.4, 4.4]) g.fillRect(x - 0.38, 2.1, 0.76, 2.4); }, C.purple, { lip: 0.6, shadow: 1 });
    P.layer((g) => { for (const x of [-4.4, 4.4]) g.fillRect(x - 0.38, 2.15, 0.76, 0.1); }, C.gold, { lip: 0.2 });
    P.layer((g) => { for (let k = 0; k < 6; k++) { const x = -5.5 + k * 2.2; g.fillRect(x - 0.4, 0.35, 0.8, 4.4); } }, '#f7f2e8', { lip: 0.8, shadow: 1 });
    P.layer((g) => { for (let k = 0; k < 6; k++) { const x = -5.5 + k * 2.2; for (const dx of [-0.2, 0, 0.2]) g.fillRect(x + dx - 0.02, 0.55, 0.04, 4.0); } }, '#d8cfbe', { lip: 0.1 }); },
  gable: plain(C.marble), roof: tiles } }), height: 7.0, x: PALACE.x, z: PALACE.z - 6.5, yaw: 0, self: false }));
for (const dx of [-12.2, 12.2]) add(H.popup(cyPts, cyPaint, { x: PALACE.x + dx, z: PALACE.z - 4.2, yaw: 0 }));
// Paris: cream houses, blue-grey roofs, tall windows with black balcony rails
const parisFront = (w) => (P) => { plain('#e8dfcc')(P); P.felt(0.5);
  P.layer((g) => { for (let k = 0; k < 3; k++) { const x = -w / 2 + w * (k + 0.5) / 3; g.fillRect(x - 0.4, 2.4, 0.8, 1.4); g.fillRect(x - 0.4, 0.3, 0.8, 1.6); } }, '#3e4a5a', { lip: 0.9, shadow: 1 });
  P.layer((g) => { for (let k = 0; k < 3; k++) { const x = -w / 2 + w * (k + 0.5) / 3; g.fillRect(x - 0.55, 2.4, 1.1, 0.08); g.fillRect(x - 0.55, 2.75, 1.1, 0.05); } }, '#1f1f24', { lip: 0.3 });
  P.layer((g) => { g.fillRect(-w / 2, 2.05, w, 0.12); }, '#cfc4ae', { lip: 0.2 }); };
for (const [dx, seed] of [[-7.5, 81], [0, 82], [7.5, 83]]) add(H.popup(null, null, { node: boxFold({ w: 7, d: 3.5, wallH: 4.4, roofH: 1.8, paper: H.paper, seed, print: H.cardOpts(PARIS.x + dx, PARIS.z - 6.4), paints: {
  front: parisFront(7), gable: plain('#e8dfcc'), roof: (P) => { plain('#6a7686')(P); P.marks('dot', { color: '#4a5666', alpha: 0.35, size: 0.08, density: 0.4 }); } } }), height: 7.0, x: PARIS.x + dx, z: PARIS.z - 6.4, yaw: 0, self: false }));
for (const dx of [-5.6, 6.4]) H.lamp(PARIS.x + dx, 2.6, PARIS.z - 2.6, 1.0, 7);
// the end: two columns
for (const dx of [-8.4, 8.4]) add(H.popup(colPts(), colPaint(), { x: END.x + dx, z: END.z - 3.8, yaw: 0 }));

// ---------------------------------------------------------------- the staged cast, scene by scene
const FZ = 1.8;   // where the figures stand (z, relative to the area)
// hook: Vespasian next to a big clay pot in the street; a gold coin on "Geld"
const HX = STREET.x - 7.2;
const H_vespHook = stand(vesp(), HX - 0.4, STREET.z + FZ, 0.04, { h: 4.2 });
const H_potHook = piece(...potPiece(1, 'topf hook'), HX + 1.8, STREET.z + FZ + 0.5, -0.04, { res: 1.4 });
const H_coinHook = coin(0.6, 3.1, HX + 1.8, STREET.z + FZ - 0.4);
// wert: an amphora on a pedestal in the street, "ROMA" on a stone; gold sparkles on "wertvoll"
const H_roma = sign(['ROMA'], { w: 2.4, h: 1.1, post: 0.9, size: 0.62, col: C.marble, accent: C.red }, STREET.x - 1.9, STREET.z + 1.4, 0.05);
const H_amph = piece(...amphoraPiece(), STREET.x + 0.6, STREET.z + 1.6, 0, { res: 1.5 });
const SPARK = [[-0.8, 1.0, 0.6], [1.0, 0.2, 1.4], [0.9, 1.8, 0.0]].map(([dx, lift, dz], i) => { const h = piece(sparkPts, sparkPaint, STREET.x + 0.6 + dx, STREET.z + 1.8 + dz * 0.2, 0, { res: 1.3 }); h.lift = lift; H.glowing(h.group); return h; });
// waescher: the laundry; the washer treads the clothes in his tub; bubbles on "loest"
const WX = LAUNDRY.x - 1.0, WZ = LAUNDRY.z + 2.2;
const H_washer = stand(figure('Waescher', drawWasher, { w: 2.2, h: 3.6, side: '#b8956a' }), WX, WZ - 0.3, 0.03, { h: 3.9, scale: 1.2 });
const H_tub = piece(...tubPiece('bottich'), WX, WZ, 0, { res: 1.4 });
const H_tub2 = piece(...tubPiece('bottich 2'), WX + 2.4, WZ - 0.6, -0.05, { res: 1.3 });
const BUBBLES = [[-1.0, 0.32, 1.9], [0.9, 0.26, 1.4], [1.3, 0.2, 2.4]].map(([dx, r, lift]) => { const h = piece(bubblePts(r), bubblePaint(r), WX + dx, WZ + 0.3, 0, { res: 1.3 }); h.lift = lift; return h; });
// toepfe: big pots along the street (they pop on "Toepfen"), a man carrying a jug
const TX = STREET.x + 3.6;
const POTS = [[-0.9, 0.0, 1.0], [0.95, 0.35, 1.1], [2.6, 0.0, 0.9]].map(([dx, dz, s], i) => piece(...potPiece(s, 'topf ' + i), TX + dx, STREET.z + 2.3 + dz, 0.03 * (i - 1), { res: 1.4 }));
const H_carrier = stand(figure('Traeger', drawCarrier, { w: 2.2, h: 4.3, side: '#8a5a8a' }), TX - 2.7, STREET.z + FZ, 0.06, { h: 4.4 });
// kaiser: Vespasian in front of the palace; his name and the year
const H_vespK = stand(vesp(), PALACE.x, PALACE.z + FZ, 0.0, { h: 4.2 });
const H_nameV = sign(['Kaiser Vespasian'], { w: 4.4, h: 1.1, post: 4.5, size: 0.56, accent: C.purple }, PALACE.x - 0.2, PALACE.z + 0.6, 0.0);
const H_jahr = sign(['um 70', 'n. Chr.'], { w: 2.1, h: 1.6, post: 1.4, size: 0.56, accent: C.gold }, PALACE.x - 1.9, PALACE.z + 1.0, 0.05);
// kasse: the empty treasury after the civil war
const KX = PALACE.x - 6.2;
const H_vespKa = stand(vesp({ mood: 'o' }), KX - 1.6, PALACE.z + FZ, 0.04, { h: 4.2 });
const H_chest = piece(...chestPiece(), KX + 1.3, PALACE.z + FZ + 0.4, -0.03, { res: 1.5 });
const H_swords = piece(swordsPts, swordsPaint, KX - 0.15, PALACE.z + 0.6, 0.0, { res: 1.3 }); H_swords.lift = 1.0;
const H_null = disc('0', 0.62, 2.0, C.red, KX + 1.3, PALACE.z + FZ - 0.2, -0.03);
// steuer: Vespasian demands a tax on urine: the scroll; a coin goes into the pot
const TSX = PALACE.x + 6.0;
const H_vespSt = stand(vesp(), TSX - 1.4, PALACE.z + FZ, 0.02, { h: 4.2 });
const H_potSt = piece(...potPiece(1, 'topf steuer'), TSX + 1.5, PALACE.z + FZ + 0.5, -0.04, { res: 1.4 });
const H_scroll = piece(...scroll(['Urin-', 'Steuer'], { w: 2.3, h: 1.9, post: 2.4, size: 0.5 }), TSX + 0.1, PALACE.z + FZ - 0.7, -0.03, { res: 1.5 });
const H_coinSt = coin(0.4, 2.2, TSX + 1.5, PALACE.z + FZ + 0.25);
// titus: his son finds it disgusting (holds his nose); "Igitt!"
const VX = PALACE.x - 1.2, TTX = PALACE.x + 1.0;
const H_vespT = stand(vesp(), VX - 0.6, PALACE.z + FZ, 0.03, { h: 4.2 });
const H_titusT = stand(titus({ nose: true, mood: 'eklig', tag: 'Sohn Titus' }), TTX + 0.6, PALACE.z + FZ, -0.03, { h: 4.4 });
const H_igitt = say('Igitt!', 2.2, TTX + 1.75, PALACE.z + FZ - 0.5, 1.8);
// muenze: Vespasian holds a coin from the first taxes under Titus' nose: "Riecht die etwa?" (figures sit high: the follow card is below)
const H_vespM = stand(vesp({ reach: true }), VX, PALACE.z + FZ, 0.0, { h: 4.2 });
const H_titusM = stand(titus({ mood: 'flat' }), VX + 2.25, PALACE.z + FZ, -0.02, { h: 4.2 });
const H_coinM = coin(0.3, 0.25, VX + 1.55, PALACE.z + FZ + 0.12); H_coinM.lift = 2.7;
const H_qM = disc('?', 0.55, 3.75, '#1f4f7a', VX - 0.95, PALACE.z + FZ - 0.3, 0.02);
// nein: Titus: "Nein."
const H_vespN = stand(vesp({ reach: true }), VX, PALACE.z + FZ, 0.0, { h: 4.2 });
const H_titusN = stand(titus({ mood: 'flat' }), VX + 2.25, PALACE.z + FZ, -0.02, { h: 4.2 });
const H_coinN = coin(0.3, 0.25, VX + 1.55, PALACE.z + FZ + 0.12); H_coinN.lift = 2.7;
const H_nein = say('Nein.', 2.0, VX + 3.7, PALACE.z + FZ - 0.4, 2.3);
// antwort: the emperor, grinning: "Vom Urin!"
const H_vespA = stand(vesp({ mood: 'smile' }), VX, PALACE.z + FZ, 0.02, { h: 4.2 });
const H_titusA = stand(titus({ mood: 'o' }), VX + 2.25, PALACE.z + FZ, -0.02, { h: 4.2 });
const H_urin = say('Vom Urin!', 3.0, VX + 1.0, PALACE.z + FZ - 0.5, 2.7);
// spruch: "Geld stinkt nicht" over a pile of coins in the street
const SX = STREET.x + 7.0;
const H_vespS = stand(vesp(), SX - 2.6, STREET.z + FZ, 0.04, { h: 4.2 });
const H_pile = piece(...pilePiece(), SX + 1.6, STREET.z + FZ + 0.4, 0, { res: 1.4 });
const H_spruch = sign(['Geld stinkt nicht', 'Pecunia non olet'], { w: 5.2, h: 2.0, post: 3.0, size: 0.56, accent: C.gold }, SX + 0.4, STREET.z + 0.4, 0.0);
// frankreich: Paris, the green booth; the flag on "Frankreich", its name on "ihm"
const H_booth = piece(...boothPiece(), PARIS.x + 1.0, PARIS.z + 1.6, 0, { res: 1.4 });
const H_flag = piece(flagPts, flagPaint, PARIS.x - 1.8, PARIS.z + 1.2, 0.04, { res: 1.3 });
const H_vespasienne = sign(['Vespasienne'], { w: 3.6, h: 1.05, post: 4.5, size: 0.56, accent: C.green }, PARIS.x + 1.0, PARIS.z + 1.0, 0.0);
// frage: back to the street: Vespasian and his pot; a question mark
const H_vespF = stand(vesp(), HX - 0.4, STREET.z + FZ, 0.04, { h: 4.2 });
const H_potF = piece(...potPiece(1, 'topf frage'), HX + 1.8, STREET.z + FZ + 0.5, -0.04, { res: 1.4 });
const H_frage = disc('?', 0.85, 2.9, '#1f4f7a', HX + 1.9, STREET.z + FZ - 0.4, -0.04, { res: 1.4 });
// cta: Vespasian with his name, a pot, the podcast logo, "Link in der Bio"
const H_vespZ = stand(vesp({ tag: 'Kaiser Vespasian', tagW: 3.9 }), END.x - 2.0, END.z + 1.0, 0.03, { h: 4.2 });
const H_potZ = piece(...potPiece(0.9, 'topf cta'), END.x + 2.6, END.z + 1.4, -0.03, { res: 1.4 });
const LY = 6.0;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const H_logo = piece(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); },
  END.x + 0.4, END.z - 1.8, 0.0, { res: 2.2 });
const H_bio = sign(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.blue }, END.x - 0.3, END.z + 4.4, 0.0);

// ---------------------------------------------------------------- fill: cypresses and plants around the edges
const bushPrint = (col) => (P) => { P.gradient(P2.shade(col, 0.1), P2.shade(col, -0.15), 0.3); P.felt(0.5); P.marks('leaf', { color: P2.shade(col, 0.28), alpha: 0.85, size: 0.14, angle: 0.6 }); P.innerShade(P2.shade(col, -0.6), { alpha: 0.35, blurPx: 8 }); };
const plantPts = P2.fromDrawing((g) => { D.poly(g, [[-0.5, 0], [0.5, 0], [0.65, 0.9], [-0.65, 0.9]]); D.ell(g, 0, 1.9, 1.0, 1.1); }, { w: 2.2, h: 3.1, name: 'pflanze' });
const plantPaint = (P) => { bushPrint('#4f6a3a')(P); P.layer((g) => { g.beginPath(); g.moveTo(-0.5, 0); g.lineTo(0.5, 0); g.lineTo(0.65, 0.9); g.lineTo(-0.65, 0.9); g.closePath(); g.fill(); }, C.terra, { lip: 0.8 }); };
for (const [x, z] of [[STREET.x - 14, STREET.z - 3.6], [STREET.x + 14, STREET.z - 3.6], [LAUNDRY.x - 9, LAUNDRY.z - 3.4], [LAUNDRY.x + 9, LAUNDRY.z - 3.4]]) add(H.popup(cyPts, cyPaint, { x, z, yaw: 0.05 }));
for (const [x, z] of [[PARIS.x - 12, PARIS.z - 3.6], [PARIS.x + 12, PARIS.z - 3.6], [END.x - 6, END.z - 4.4], [END.x + 6, END.z - 4.4]]) add(H.popup(plantPts, plantPaint, { x, z, yaw: 0.1 }));

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 34, wind: [0.4, 0.2] });
life.motes({ count: 50, colors: ['#f6eedc', '#e2d6bc'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(HX, 0, STREET.z + 2);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [H_vespHook, H_potHook];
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
  [H_vespHook, null, 0, S1('hook')], [H_potHook, null, 0, S1('hook')], pop(H_coinHook, 'hook', 'geld'),
  pre(H_roma, 'wert'), pre(H_amph, 'wert'), ...SPARK.map((h, i) => pop(h, 'wert', 'wertvoll', LEAD - i * 0.12)),
  pre(H_washer, 'waescher'), pre(H_tub, 'waescher'), pre(H_tub2, 'waescher'), ...BUBBLES.map((h, i) => pop(h, 'waescher', 'loest', LEAD + 0.25 - i * 0.12)),
  pre(H_carrier, 'toepfe'), ...POTS.map((h, i) => pop(h, 'toepfe', 'toepfen', LEAD + 0.1 - i * 0.14)),
  pre(H_vespK, 'kaiser'), pop(H_nameV, 'kaiser', 'vespasian'), pop(H_jahr, 'kaiser', 'siebzig'),
  pre(H_vespKa, 'kasse'), pre(H_chest, 'kasse'), pop(H_swords, 'kasse', 'buergerkrieg'), pop(H_null, 'kasse', 'leer'),
  pre(H_vespSt, 'steuer'), pre(H_potSt, 'steuer'), pop(H_scroll, 'steuer', 'steuer'), pop(H_coinSt, 'steuer', 'urin'),
  pre(H_vespT, 'titus'), pre(H_titusT, 'titus'), pop(H_igitt, 'titus', 'eklig'),
  pre(H_vespM, 'muenze'), pre(H_titusM, 'muenze'), pop(H_coinM, 'muenze', 'muenze'), pop(H_qM, 'muenze', 'riecht'),
  pre(H_vespN, 'nein'), pre(H_titusN, 'nein'), pre(H_coinN, 'nein'), pop(H_nein, 'nein', 'nein', LEAD + 0.1),
  pre(H_vespA, 'antwort'), pre(H_titusA, 'antwort'), pop(H_urin, 'antwort', 'dabei'),
  pre(H_vespS, 'spruch'), pre(H_pile, 'spruch'), pop(H_spruch, 'spruch', 'spruch'),
  pre(H_booth, 'frankreich'), pop(H_flag, 'frankreich', 'frankreich'), pop(H_vespasienne, 'frankreich', 'ihm', LEAD + 0.1),
  ...(SC.frage ? [pre(H_vespF, 'frage'), pre(H_potF, 'frage'), pop(H_frage, 'frage', 'fuer')] : []),   // the question is optional
  [H_vespZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1], [H_potZ, S0('cta') - 0.6, S0('cta'), S1('cta') + 1],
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
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
const hop = (t, a, d = 0.42, hgt = 0.45) => (t > a && t < a + d ? Math.sin((t - a) / d * Math.PI) * hgt : 0);
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // hook / steuer: the coin bobs
  place(H_coinHook, 0, 0, 0.08 * Math.sin(t * 2.6));
  place(H_coinSt, 0, 0, 0.6 * (1 - ease(V('steuer', 'urin', -0.1), V('steuer', 'urin', -0.6), t)));   // drops into the pot
  place(H_swords, 0, 0, H_swords.lift);
  // wert: sparkles twinkle
  for (const [i, h] of SPARK.entries()) { place(h, 0, 0, h.lift); h.group.scale.setScalar(0.85 + 0.2 * Math.abs(Math.sin(t * 5 + i * 1.3))); }
  // waescher: he treads the clothes (left, right), bubbles float
  place(H_washer, 0, 0, 0.14 * Math.abs(Math.sin(t * 5.5))); H_washer.group.rotation.z = 0.04 * Math.sin(t * 5.5);
  for (const [i, h] of BUBBLES.entries()) place(h, 0, 0, h.lift + 0.12 * Math.sin(t * 2 + i * 1.7));
  // muenze / nein: the coin wobbles under Titus' nose
  place(H_coinM, 0, 0, H_coinM.lift + 0.05 * Math.sin(t * 3)); place(H_coinN, 0, 0, H_coinN.lift + 0.05 * Math.sin(t * 3));
  // bubbles bob a little
  for (const h of [H_igitt, H_nein, H_urin]) place(h, 0, 0, h.lift + 0.06 * Math.sin(t * 2.4));
  // titus: he shudders on "eklig"
  place(H_titusT, 0.06 * Math.sin(t * 30) * (t > V('titus', 'eklig', 0.05) && t < V('titus', 'eklig', -0.5) ? 1 : 0));
  // antwort: Vespasian hops once on "Urin"
  place(H_vespA, 0, 0, hop(t, V('antwort', 'urin', 0.05), 0.42, 0.3));
  // cta: Vespasian hops once on "Rom"
  place(H_vespZ, 0, 0, hop(t, V('cta', 'rom', 0.05), 0.45, 0.35));
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',       [HX + 0.5, 2.6, STREET.z + FZ], 0.03, 22, 17.0, 16.0, 'day'],
  ['wert',       [STREET.x - 0.6, 2.4, STREET.z + 1.6], -0.03, 22, 18.0, 17.0, 'day'],
  ['waescher',   [WX + 0.7, 2.0, WZ - 0.4], 0.02, 22, 21.0, 20.0, 'day'],
  ['toepfe',     [TX - 0.1, 2.3, STREET.z + 2.0], -0.02, 22, 24.0, 23.0, 'day'],
  ['kaiser',     [PALACE.x, 2.9, PALACE.z + 1.4], 0.0, 22, 20.5, 19.5, 'day'],
  ['kasse',      [KX - 0.2, 2.4, PALACE.z + 1.8], 0.03, 22, 19.5, 18.5, 'dusk'],
  ['steuer',     [TSX, 2.5, PALACE.z + 1.8], -0.02, 22, 18.0, 17.0, 'day'],
  ['titus',      [PALACE.x + 0.55, 2.8, PALACE.z + FZ], 0.02, 22, 21.0, 20.0, 'day'],
  ['muenze',     [VX + 1.1, 1.0, PALACE.z + FZ + 1.6], 0.0, 22, 17.0, 16.5, 'day'],
  ['nein',       [VX + 1.9, 3.0, PALACE.z + FZ], -0.03, 22, 17.5, 17.0, 'day'],
  ['antwort',    [VX + 1.1, 3.1, PALACE.z + FZ], 0.03, 22, 17.5, 17.0, 'day'],
  ['spruch',     [SX - 0.2, 3.0, STREET.z + 1.4], 0.0, 22, 21.5, 20.5, 'day'],
  ['frankreich', [PARIS.x - 0.3, 2.8, PARIS.z + 1.4], 0.02, 22, 21.0, 20.0, 'day'],
  ['frage',      [HX + 0.7, 2.6, STREET.z + FZ], -0.03, 22, 18.5, 17.5, 'day'],
  ['cta',        [END.x - 0.25, 3.6, END.z + 0.6], 0.0, 24, 26.0, 25.0, 'day'],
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
window.__NAMED = { H_vespHook, H_potHook, H_coinHook, H_roma, H_amph, SPARK, H_washer, H_tub, H_tub2, BUBBLES, POTS, H_carrier,
  H_vespK, H_nameV, H_jahr, H_vespKa, H_chest, H_swords, H_null, H_vespSt, H_potSt, H_scroll, H_coinSt, H_vespT, H_titusT, H_igitt,
  H_vespM, H_titusM, H_coinM, H_qM, H_vespN, H_titusN, H_coinN, H_nein, H_vespA, H_titusA, H_urin, H_vespS, H_pile, H_spruch,
  H_booth, H_flag, H_vespasienne, H_vespF, H_potF, H_frage, H_vespZ, H_potZ, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
