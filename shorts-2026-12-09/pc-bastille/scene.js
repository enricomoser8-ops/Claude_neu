// Die Bastille und die sieben Gefangenen - Papercraft-Short 09.12. (key bastille), 9:16, 30 fps, gebaut mit dem
// papercraft-Skill (xikhar/papercraft 30e9aaf, harness.js unveraendert). Vorlage: pc-streik (08.12.). Alle Zeiten kommen
// aus data/timeline.json (Platzhalter oder echte Stimme): eine Einstellung pro gesprochenem Satz, harter Schnitt am
// Satzanfang, Aufpoppen auf den Stichwoertern (Papiergeraeusch nur dort; leise = ohne Geraeusch).
//
// PAPER SPEC
// BRIEF   Paris, Sommer 1789: die Bastille (graue Festung, acht runde Tuerme, Wassergraben, grosses Tor), Pariser Haeuser
//         mit Schieferdaechern, eine Baeckerei (teures Brot mit Preisschild), Leute in Kleidung des 18. Jh. (Dreispitz,
//         Haube, rote Muetze, gestreifte Hosen, Kokarden blau-weiss-rot), der Koenig mit Krone (OHNE Lilien), die Menge
//         haelt Brote statt Waffen; Pulverfaesser "Pulver"; der Kommandant mit weisser Fahne im Fenster; sieben Gefangene,
//         vier mit falschen Muenzen ("?"), Schild "Faelscher"; Tuerme klappen um, Steine fliegen; heute: Frankreich-
//         Flagge, Feuerwerk, "14. Juli". KEINE Waffen, keine Gewalt, keine Toten, keine Lilien.
// SUBJECT pro Satz genau das Gesagte (SHOTS unten). Erstes Bild: die Menge vor dem grossen Tor, das Tor geht auf.
// STOCK   Karton, graue Steintoene, Kalkstein-Creme, Schiefer.
// PALETTE Boden #d9d0bc, Stein #a8a69e/#8a8881/#6a6a66, Kalkstein #e6dcc4, Schiefer #6c7686, Holz #8a5e3a, Brot #c98a44,
//         Blau #2f4f9a, Rot #c0392b, Creme #f4f0e6, Gold #d9a93a, Graben #7f9690, Stroh #d8bc6a, Tinte #2a2220.
// LIGHT   warmes Tageslicht von links (Fill 0,9); Nachmittag (golden) fuer die Aufgabe; Nacht (nightw) fuer das Feuerwerk.
// LENS    fov 26 (kurze Seite), Pitch 10-20, Scharfband um die Figuren, max Blur 12 px.
// FORMAT  1080x1920, 30 fps, Laenge aus timeline.json (+2 s Vorlauf, in dem die Welt hochklappt: nicht aufgenommen).
// GROUND  Papier; Pflaster (Platz vor der Bastille, Strasse), Wassergraben mit Zugbruecke, Steinboden mit Stroh (drinnen),
//         Platz mit Pflaster (Feiertag), helle Karte mit Goldrand (Ende).
// MOTION  Welt + Hauptfiguren stehen beim Schnitt schon; nur 1-2 neue Dinge pro Satz poppen auf ihrem Stichwort auf (enno 05.12.).
//         Das Tor schwingt auf (Hook "drinnen", Aufgabe "stuermt"), die Menge rueckt vor, Steine fliegen, Tuerme klappen um.
// LIFE    Staub im Licht, Wolkenschatten.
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
  ground: '#d9d0bc', washA: '#d2c8b2', washB: '#e2dac8', ink: '#2a2220',
  stone: '#a8a69e', stoneL: '#bdbab0', stoneD: '#8a8881', stoneDD: '#6a6a66', cobble: '#c9c0ac', cobbleD: '#aea48e',
  lime: '#e6dcc4', limeD: '#cfc3a6', slate: '#6c7686', slateD: '#525c6c',
  wood: '#8a5e3a', woodD: '#5e3e26', woodL: '#b0845a', iron: '#3a3a40',
  bread: '#c98a44', breadL: '#e2ac62', breadD: '#9a6230',
  blue: '#2f4f9a', blueD: '#1f3570', red: '#c0392b', redD: '#8e2a20', white: '#f4f0e6', cream: '#f6efe0',
  gold: '#d9a93a', goldD: '#a87c22', green: '#6f8a4a', greenD: '#4f6a35',
  moat: '#7f9690', straw: '#d8bc6a', strawD: '#b89a48',
  frB: '#2a55a8', frW: '#f2efe8', frR: '#d23a40',   // the French flag of today
};
// night at the fireworks: blue-grey but bright enough to read the figures (from pc-weihnacht / pc-streik)
const NIGHTW = { ...MOODS.night, key: '#c4d0e8', ki: 2.3, fill: '#8494b4', fi: 1.15, sky: '#44526e', skyG: '#202634', leak: '#4a4458', glow: 1.7, lamp: 5.0, wrap: 0.5,
  post: { ...MOODS.night.post, exposure: 0.92, hazeAmount: 0.55, vignette: 0.08, shadowLift: 0.08, tint: [1.0, 0.99, 1.0], saturation: 0.95, haze: '#121a2a', vignetteColor: '#0a0d14', shadowTint: '#1a2030' } };
const H = createHarness({ ground: C.ground, autoOpen: false, roam: true, crossTurn: 30, moods: { ...MOODS, nightw: NIGHTW },
  bounds: { x0: -54, x1: 54, z0: -34, z1: 44 },
  view: { yaw: 0, pitch: 24, dist: 30, target: [0, 1.5, 0] },
  light: { keyDir: [-0.7, 0.75, 0.45], key: '#fff2dc', keyIntensity: 3.0, fill: '#efe8dc', fillIntensity: 0.9, leak: '#7a6650', sky: '#f2eee4', ground: '#c4baa6' },
  lens: { haze: '#e4dccb', focusBand: 0.34, ramp: 0.3, maxBlur: 12 } });
const { THREE } = H;
const D = P2.draw2;
let rnd = P2.rng(1789);

// areas: B the Bastille (outside), P a Paris street with the bakery, I inside the Bastille (powder store + cell),
// F the square today (fireworks, night), E the end. Cameras sit ~16-44 units in front (+z).
const B = { x: 0, z: 0 }, P = { x: -34, z: 0 }, I = { x: 34, z: 0 }, F = { x: -34, z: 30 }, E = { x: 34, z: 30 };

// ---------------------------------------------------------------- the printed ground
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn }) => {
  washes([C.washA, C.washB, C.ground, C.washB, C.washA]);
  const cobbles = (x0, x1, z0, z1, a = 0.42) => { for (let z = z0; z < z1; z += 0.62) for (let x = x0 + ((Math.round(z * 1.6) % 2) ? 0.33 : 0); x < x1; x += 0.66) {
    g.fillStyle = P2.rgba(r() < 0.5 ? C.cobbleD : '#ddd5c2', a); g.beginPath(); g.ellipse(X(x + 0.3), Z(z + 0.28), 0.27 * ppu, 0.22 * ppu, 0, 0, 7); g.fill(); } };
  // B: the square before the Bastille, cobbles, the moat with the drawbridge
  torn([[B.x - 18, B.z - 16], [B.x + 18, B.z - 16], [B.x + 18, B.z + 10], [B.x - 18, B.z + 10]], C.cobble, 'rgba(255,250,235,0.45)');
  cobbles(B.x - 17.5, B.x + 17.5, B.z - 4.0, B.z + 9.5);
  torn([[B.x - 11, B.z - 5.6], [B.x + 12.5, B.z - 5.6], [B.x + 12.5, B.z - 4.2], [B.x - 11, B.z - 4.3]], C.moat, 'rgba(230,240,240,0.5)');
  g.strokeStyle = P2.rgba('#dfe8e6', 0.55); g.lineWidth = 0.08 * ppu;
  for (let k = 0; k < 26; k++) { const x = B.x - 10.5 + r() * 22.5, z = B.z - 5.4 + r() * 1.0; g.beginPath(); g.moveTo(X(x), Z(z)); g.quadraticCurveTo(X(x + 0.35), Z(z - 0.12), X(x + 0.7), Z(z)); g.stroke(); }
  g.fillStyle = P2.rgba(C.woodL, 0.95); g.fillRect(X(B.x - 1.8), Z(B.z - 5.75), 3.6 * ppu, 1.6 * ppu);
  g.fillStyle = P2.rgba(C.woodD, 0.6); for (let x = B.x - 1.75; x < B.x + 1.8; x += 0.45) g.fillRect(X(x), Z(B.z - 5.75), 0.06 * ppu, 1.6 * ppu);
  // P: the street: cobbles, a gutter, a pale pavement along the houses
  torn([[P.x - 16, P.z - 10], [P.x + 16, P.z - 10], [P.x + 16, P.z + 10], [P.x - 16, P.z + 10]], C.cobble, 'rgba(255,250,235,0.45)');
  cobbles(P.x - 15.5, P.x + 15.5, P.z - 2.4, P.z + 9.5);
  torn([[P.x - 15.5, P.z - 4.4], [P.x + 15.5, P.z - 4.4], [P.x + 15.5, P.z - 2.6], [P.x - 15.5, P.z - 2.5]], '#e2d9c4', 'rgba(255,250,235,0.5)');
  g.fillStyle = P2.rgba('#8f8878', 0.5); g.fillRect(X(P.x - 15.5), Z(P.z + 4.6), 31 * ppu, 0.18 * ppu);
  // I: inside: big flagstones with straw
  torn([[I.x - 14, I.z - 8], [I.x + 14, I.z - 8], [I.x + 14, I.z + 9], [I.x - 14, I.z + 9]], '#b8b2a2', 'rgba(250,245,235,0.4)');
  for (let x = I.x - 13.5; x < I.x + 13.5; x += 2.0) for (let z = I.z - 7.5; z < I.z + 8.5; z += 2.0) { g.fillStyle = P2.rgba(r() < 0.5 ? '#9e9888' : '#c6c0b0', 0.5); g.fillRect(X(x + 0.06), Z(z + 0.06), 1.88 * ppu, 1.88 * ppu); }
  g.strokeStyle = P2.rgba(C.straw, 0.85); g.lineWidth = 0.07 * ppu;
  for (let k = 0; k < 420; k++) { const x = I.x - 3 + r() * 14, z = I.z - 4.4 + r() * 6.5, a = r() * Math.PI; g.beginPath(); g.moveTo(X(x), Z(z)); g.lineTo(X(x + Math.cos(a) * 0.5), Z(z + Math.sin(a) * 0.5)); g.stroke(); }
  // F: the square today
  torn([[F.x - 15, F.z - 12], [F.x + 15, F.z - 12], [F.x + 15, F.z + 10], [F.x - 15, F.z + 10]], C.cobble, 'rgba(255,250,235,0.45)');
  cobbles(F.x - 14.5, F.x + 14.5, F.z - 4.5, F.z + 9.5);
  // E: the end field: a pale card with a gold border
  torn([[E.x - 11, E.z - 10], [E.x + 11, E.z - 10], [E.x + 11, E.z + 8], [E.x - 11, E.z + 8]], '#f0e8d4', 'rgba(255,250,235,0.6)');
  g.strokeStyle = P2.rgba(C.gold, 0.6); g.lineWidth = 0.15 * ppu; g.strokeRect(X(E.x - 9.3), Z(E.z - 6.3), 18.6 * ppu, 13.6 * ppu);
});

// ---------------------------------------------------------------- prints
const plain = (c) => (P) => { P.gradient(P2.shade(c, 0.08), P2.shade(c, -0.1), 0.5); P.felt(0.5); P.innerShade(P2.shade(c, -0.5), { alpha: 0.25, blurPx: 6 }); };
const lettered = (txt, { col = C.ink, size = 0.5, y = 0.5, x = 0.5, font = 'Georgia, serif', weight = 'bold', maxW = 0.86 } = {}) => (P) => P.draw((g) => {
  const { box } = P; g.save(); g.translate(box.x0 + box.w * x, box.y0 + box.h * y); g.scale(1, -1);
  g.font = `${weight} ${size}px ${font}`; { const mw = g.measureText(txt).width, lim = box.w * maxW; if (mw > lim) g.font = `${weight} ${size * lim / mw}px ${font}`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
});
// stone blocks printed on a wall or tower: courses with staggered joints
const blocks = (g, x0, y0, w, h, bh = 0.62, bw = 1.25) => { for (let y = y0 + bh; y < y0 + h - 0.05; y += bh) g.fillRect(x0, y, w, 0.045);
  let row = 0; for (let y = y0; y < y0 + h - 0.05; y += bh, row++) for (let x = x0 + ((row % 2) ? bw / 2 : 0); x < x0 + w; x += bw) g.fillRect(x, y, 0.045, Math.min(bh, y0 + h - y)); };

// ---------------------------------------------------------------- figures: a front card + a profile card behind it (a T)
const FIG = [];
function figure(name, drawFront, { w = 2, h = 4.3, side = null } = {}) {
  const g = new THREE.Group(); const Tk = 0.05; const body = new THREE.Group(); g.add(body);
  const mk = (piece, seed, { x = 0, z = 0, ry = 0 } = {}) => { const m = makeCard(piece[0], { paint: piece[1], paper: H.paper, thickness: Tk, edgeWidth: 0.035, pxPerUnit: 90, seed, back: 'mirror' }); m.position.set(x, 0, z); m.rotation.y = ry; body.add(m); return m; };
  mk(P2.drawnPiece(drawFront, { w, h, name }), 900 + FIG.length * 7);
  const sideCol = side || '#8a7a6a';
  const sp = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(sideCol); D.rect(gg, -0.22, 0, 0.44, h * 0.62, 0.12); gg.fillStyle = ink(P2.shade(sideCol, 0.1)); D.ell(gg, 0, h * 0.68, 0.26, 0.3); }, { w: 0.8, h: h * 0.85, name: name + ' side' });
  mk(sp, 950 + FIG.length * 7, { z: -Tk - 0.36, ry: -Math.PI / 2 });
  g.userData.body = body; FIG.push(g); return g;
}
// a face: round eyes, brows, a small nose, rosy cheeks, a mouth
function face(gg, ink, y, { mouth = 'smile', brows = null, skin = '#e8b896' } = {}) {
  for (const s of [-1, 1]) {
    gg.fillStyle = ink('#f8f4ec', 'print'); D.ell(gg, s * 0.12, y, 0.07, 0.06);
    gg.fillStyle = ink('#241812', 'print'); D.ell(gg, s * 0.12, y - 0.005, 0.042, 0.048);
    if (brows === 'angry') D.poly(gg, [[s * 0.04, y + 0.08], [s * 0.21, y + 0.14], [s * 0.21, y + 0.19], [s * 0.04, y + 0.125]]);
    else if (brows === 'sad') D.poly(gg, [[s * 0.04, y + 0.14], [s * 0.21, y + 0.09], [s * 0.21, y + 0.13], [s * 0.04, y + 0.18]]);
    else if (brows === 'up') D.rect(gg, s * 0.12 - 0.08, y + 0.14, 0.16, 0.035, 0.015);
    else D.rect(gg, s * 0.12 - 0.08, y + 0.1, 0.16, 0.035, 0.015);
    gg.fillStyle = ink('#e07a6a', 'print'); D.ell(gg, s * 0.19, y - 0.12, 0.06, 0.04);
  }
  gg.fillStyle = ink(P2.shade(skin, -0.18), 'print'); D.ell(gg, 0, y - 0.07, 0.045, 0.06);
  const my = y - 0.2;
  if (mouth === 'smile') { gg.fillStyle = ink('#7a2a1e', 'print'); D.poly(gg, [[-0.09, my + 0.03], [0.09, my + 0.03], [0.05, my - 0.03], [-0.05, my - 0.03]]); }
  else if (mouth === 'open') { gg.fillStyle = ink('#5a1a12', 'print'); D.ell(gg, 0, my - 0.01, 0.08, 0.07); gg.fillStyle = ink('#c05a4a', 'print'); D.ell(gg, 0, my - 0.04, 0.05, 0.025); }
  else if (mouth === 'sad') { gg.fillStyle = ink('#7a2a1e', 'print'); D.poly(gg, [[-0.09, my - 0.03], [0.09, my - 0.03], [0.05, my + 0.02], [-0.05, my + 0.02]]); }
  else if (mouth === 'o') { gg.fillStyle = ink('#5a1a12', 'print'); D.ell(gg, 0, my - 0.01, 0.05, 0.06); }
  else { gg.fillStyle = ink('#7a2a1e', 'print'); D.rect(gg, -0.07, my, 0.14, 0.035, 0.015); }
}
// the cockade: a blue-white-red rosette (allowed: the people's sign, not a flag)
const cockade = (gg, ink, x, y, r = 0.12) => { gg.fillStyle = ink(C.blue, 'print'); D.ell(gg, x, y, r, r); gg.fillStyle = ink(C.white, 'print'); D.ell(gg, x, y, r * 0.66, r * 0.66); gg.fillStyle = ink(C.red, 'print'); D.ell(gg, x, y, r * 0.34, r * 0.34); };
// a round loaf of bread (held up instead of a weapon)
const loaf = (gg, ink, x, y, s = 1) => { gg.fillStyle = ink(C.bread); D.ell(gg, x, y, 0.36 * s, 0.24 * s); gg.fillStyle = ink(C.breadL, 'print'); D.ell(gg, x - 0.04 * s, y + 0.06 * s, 0.24 * s, 0.1 * s);
  gg.fillStyle = ink(C.breadD, 'print'); for (const dx of [-0.14, 0, 0.14]) D.poly(gg, [[x + (dx - 0.05) * s, y - 0.08 * s], [x + (dx + 0.0) * s, y - 0.08 * s], [x + (dx + 0.08) * s, y + 0.12 * s], [x + (dx + 0.03) * s, y + 0.12 * s]]); };
// a person of 1789 (or of today, modern: true). pose: down | fist (right fist up) | up | cheer | cross | shrug | point (right
// arm out to the right) | belly (hands on the belly: hungry). hold: bread (a loaf in the raised fist) | flag (a small French
// flag of today in the raised fist). hat: tricorne | bonnet | phrygian | cap | none. skirt: a woman's long skirt.
function personBody(gg, ink, o = {}) {
  const { pose = 'down', skin = '#e8b896', coat = C.blueD, shirt = '#f2ece0', trousers = '#ece4d2', stripes = null, skirt = null, apron = null, fichu = null,
    hat = 'tricorne', hatCol = '#2a2422', cockadeOn = true, hair = '#5a3a22', mouth = 'smile', brows = null, hold = null, ragged = false, modern = false, beard = false } = o;
  // legs, shoes / skirt
  if (skirt) {
    gg.fillStyle = ink('#3a2a20'); D.rect(gg, -0.34, 0, 0.28, 0.12, 0.05); D.rect(gg, 0.06, 0, 0.28, 0.12, 0.05);
    gg.fillStyle = ink(skirt); D.poly(gg, [[-0.72, 0.1], [0.72, 0.1], [0.46, 1.58], [-0.46, 1.58]]);
    gg.fillStyle = ink(P2.shade(skirt, -0.15), 'print'); for (const x of [-0.42, -0.14, 0.16, 0.44]) D.poly(gg, [[x - 0.03, 0.12], [x + 0.03, 0.12], [x * 0.66 + 0.02, 1.5], [x * 0.66 - 0.02, 1.5]]);
    if (apron) { gg.fillStyle = ink(apron); D.poly(gg, [[-0.4, 0.3], [0.4, 0.3], [0.32, 1.52], [-0.32, 1.52]]); }
  } else {
    const shoe = modern ? '#f2f2ee' : '#2e2420';
    gg.fillStyle = ink(shoe); D.rect(gg, -0.37, 0, 0.31, 0.13, 0.05); D.rect(gg, 0.06, 0, 0.31, 0.13, 0.05);
    gg.fillStyle = ink(modern ? '#3f5f8a' : trousers); D.rect(gg, -0.3, 0.1, 0.24, 1.12, 0.06); D.rect(gg, 0.06, 0.1, 0.24, 1.12, 0.06);
    if (stripes) { gg.fillStyle = ink(stripes, 'print'); for (const x of [-0.26, -0.15, 0.1, 0.21]) D.rect(gg, x, 0.14, 0.045, 1.05); }
    if (!modern && !stripes && !ragged) { gg.fillStyle = ink('#f4f0e6', 'print'); D.rect(gg, -0.29, 0.14, 0.22, 0.4, 0.04); D.rect(gg, 0.07, 0.14, 0.22, 0.4, 0.04); }   // stockings under breeches
    if (ragged) { gg.fillStyle = ink(P2.shade(trousers, -0.2), 'print'); D.rect(gg, -0.26, 0.55, 0.16, 0.16, 0.03); D.rect(gg, 0.1, 0.8, 0.14, 0.14, 0.03); }
  }
  // torso: shirt under an open coat (or a bodice with a shawl, a ragged shirt, a T-shirt)
  if (ragged) {
    gg.fillStyle = ink(shirt); D.poly(gg, [[-0.52, 1.0], [-0.36, 1.12], [-0.2, 0.98], [0, 1.1], [0.2, 0.98], [0.36, 1.12], [0.52, 1.0], [0.58, 2.74], [-0.58, 2.74]]);
    gg.fillStyle = ink(P2.shade(shirt, -0.18), 'print'); D.rect(gg, 0.12, 1.5, 0.22, 0.2, 0.03); D.rect(gg, -0.36, 1.9, 0.18, 0.18, 0.03); D.poly(gg, [[-0.12, 2.74], [0.12, 2.74], [0, 2.4]]);
    gg.fillStyle = ink('#5a4430'); D.rect(gg, -0.54, 1.3, 1.08, 0.1, 0.03);
  } else if (modern) {
    gg.fillStyle = ink(coat); D.poly(gg, [[-0.5, 1.12], [0.5, 1.12], [0.58, 2.74], [-0.58, 2.74]]);
    gg.fillStyle = ink(P2.shade(coat, 0.3), 'print'); D.ell(gg, 0, 2.05, 0.2, 0.2);
    gg.fillStyle = ink(skin); D.poly(gg, [[-0.14, 2.74], [0.14, 2.74], [0, 2.56]]);
  } else if (skirt) {
    gg.fillStyle = ink(coat); D.poly(gg, [[-0.46, 1.5], [0.46, 1.5], [0.56, 2.74], [-0.56, 2.74]]);
    gg.fillStyle = ink(P2.shade(coat, -0.2), 'print'); for (const y of [1.65, 1.85, 2.05]) D.rect(gg, -0.08, y, 0.16, 0.04);
    if (fichu) { gg.fillStyle = ink(fichu); D.poly(gg, [[-0.6, 2.74], [0.6, 2.74], [0.42, 2.3], [0, 1.95], [-0.42, 2.3]]); gg.fillStyle = ink(P2.shade(fichu, -0.12), 'print'); D.poly(gg, [[-0.04, 2.0], [0.04, 2.0], [0.3, 2.4], [0.22, 2.44]]); }
  } else {
    gg.fillStyle = ink(coat); D.poly(gg, [[-0.6, 1.0], [0.6, 1.0], [0.6, 2.74], [-0.6, 2.74]]);
    gg.fillStyle = ink(shirt); D.poly(gg, [[-0.2, 2.74], [0.2, 2.74], [0.16, 1.3], [-0.16, 1.3]]);
    gg.fillStyle = ink(P2.shade(shirt, -0.12), 'print'); D.poly(gg, [[-0.18, 2.74], [0.18, 2.74], [0, 2.5]]);
    gg.fillStyle = ink(P2.shade(coat, 0.35), 'print'); for (const y of [1.45, 1.75, 2.05, 2.35]) { D.ell(gg, -0.27, y, 0.045, 0.045); D.ell(gg, 0.27, y, 0.045, 0.045); }
    gg.fillStyle = ink(P2.shade(coat, -0.2), 'print'); D.poly(gg, [[-0.6, 1.0], [-0.2, 1.0], [-0.2, 1.08], [-0.6, 1.08]]); D.poly(gg, [[0.2, 1.0], [0.6, 1.0], [0.6, 1.08], [0.2, 1.08]]);
  }
  // arms (sleeves in the coat colour, a step darker, so they read in front of it), hands
  const sl = ragged ? P2.shade(shirt, -0.08) : modern ? P2.shade(coat, -0.12) : P2.shade(coat, -0.14);
  const hand = (x, y, r = 0.12) => { gg.fillStyle = ink(P2.shade(skin, 0.04)); D.ell(gg, x, y, r, r); gg.fillStyle = ink(sl); };
  gg.fillStyle = ink(sl);
  const sideDown = (s) => { D.rect(gg, s > 0 ? 0.56 : -0.78, 1.45, 0.22, 1.25, 0.09); hand(s * 0.67, 1.45); };
  const raised = (s) => { D.poly(gg, [[s * 0.44, 2.72], [s * 0.66, 2.6], [s * 0.98, 3.55], [s * 0.8, 3.62]]); hand(s * 0.88, 3.64, 0.13); };
  if (pose === 'down') { sideDown(-1); sideDown(1); }
  else if (pose === 'fist') { sideDown(-1); raised(1); }
  else if (pose === 'up') { raised(-1); raised(1); }
  else if (pose === 'cheer') { for (const s of [-1, 1]) { D.poly(gg, [[s * 0.44, 2.72], [s * 0.66, 2.6], [s * 1.12, 3.42], [s * 0.94, 3.52]]); hand(s * 1.04, 3.52, 0.14); } }
  else if (pose === 'cross') {
    for (const s of [-1, 1]) D.rect(gg, s > 0 ? 0.56 : -0.78, 1.95, 0.22, 0.78, 0.09);
    D.poly(gg, [[-0.74, 1.94], [-0.62, 2.14], [0.48, 2.34], [0.44, 2.12]]); hand(0.48, 2.24, 0.11);
    gg.fillStyle = ink(P2.shade(sl, 0.06)); D.poly(gg, [[0.74, 1.98], [0.62, 2.18], [-0.48, 2.38], [-0.44, 2.16]]); hand(-0.48, 2.28, 0.11);
  }
  else if (pose === 'shrug') { for (const s of [-1, 1]) { D.rect(gg, s > 0 ? 0.56 : -0.78, 1.95, 0.22, 0.78, 0.09); D.poly(gg, [[s * 0.58, 1.94], [s * 0.74, 2.12], [s * 1.18, 2.2], [s * 1.16, 2.0]]); hand(s * 1.2, 2.14, 0.12); } }
  else if (pose === 'point') { sideDown(-1); D.poly(gg, [[0.46, 2.72], [0.6, 2.5], [1.22, 2.46], [1.24, 2.68]]); hand(1.28, 2.57, 0.12); gg.fillStyle = ink(P2.shade(skin, 0.04)); D.rect(gg, 1.3, 2.54, 0.2, 0.07, 0.03); }
  else if (pose === 'belly') { for (const s of [-1, 1]) { D.rect(gg, s > 0 ? 0.56 : -0.78, 1.85, 0.22, 0.88, 0.09); D.poly(gg, [[s * 0.78, 1.86], [s * 0.6, 2.06], [s * 0.04, 1.8], [s * 0.1, 1.6]]); } hand(-0.1, 1.72, 0.12); hand(0.14, 1.66, 0.12); }
  // hand-held things
  if (hold === 'bread' && (pose === 'fist' || pose === 'up')) loaf(gg, ink, 0.9, 3.86, 1.0);
  if (hold === 'flag' && (pose === 'fist' || pose === 'cheer')) {
    const hx = pose === 'fist' ? 0.88 : 1.04, hy = pose === 'fist' ? 3.64 : 3.52;
    gg.fillStyle = ink('#5e4430'); D.rect(gg, hx - 0.03, hy, 0.06, 0.95);
    gg.fillStyle = ink(C.frB); D.rect(gg, hx + 0.03, hy + 0.5, 0.2, 0.42); gg.fillStyle = ink(C.frW); D.rect(gg, hx + 0.22, hy + 0.5, 0.2, 0.42); gg.fillStyle = ink(C.frR); D.rect(gg, hx + 0.41, hy + 0.5, 0.2, 0.42);
  }
  // head, hair, hat
  gg.fillStyle = ink(skin); D.rect(gg, -0.1, 2.7, 0.2, 0.18); D.ell(gg, 0, 3.1, 0.3, 0.36);
  if (beard) { gg.fillStyle = ink(P2.shade(hair, 0.1), 'print'); for (let k = 0; k < 22; k++) { const a = Math.PI * (1.08 + 0.84 * (k / 21)); D.ell(gg, Math.cos(a) * 0.22, 3.02 + Math.sin(a) * 0.26, 0.02, 0.02); } }
  if (hat === 'tricorne') {
    gg.fillStyle = ink(hair); D.ell(gg, -0.28, 3.02, 0.08, 0.16); D.ell(gg, 0.28, 3.02, 0.08, 0.16);
    gg.fillStyle = ink(hatCol); D.poly(gg, [[-0.62, 3.3], [-0.3, 3.36], [0, 3.32], [0.3, 3.36], [0.62, 3.3], [0.5, 3.6], [0.2, 3.72], [0, 3.76], [-0.2, 3.72], [-0.5, 3.6]]);
    gg.fillStyle = ink(P2.shade(hatCol, 0.25), 'print'); D.poly(gg, [[-0.56, 3.33], [0.56, 3.33], [0.5, 3.39], [-0.5, 3.39]]);
    if (cockadeOn) cockade(gg, ink, -0.32, 3.48, 0.11);
  } else if (hat === 'bonnet') {
    gg.fillStyle = ink(hair); D.ell(gg, 0, 3.24, 0.32, 0.2);
    gg.fillStyle = ink('#f6f2ea'); D.ell(gg, 0, 3.42, 0.38, 0.24); D.ell(gg, 0, 3.27, 0.4, 0.07);
    gg.fillStyle = ink('#dcd6ca', 'print'); for (let k = 0; k < 7; k++) D.ell(gg, -0.33 + k * 0.11, 3.24, 0.04, 0.03);
    if (cockadeOn) cockade(gg, ink, 0.24, 3.42, 0.11);
  } else if (hat === 'phrygian') {
    gg.fillStyle = ink(hair); D.ell(gg, -0.28, 3.02, 0.08, 0.16); D.ell(gg, 0.28, 3.02, 0.08, 0.16);
    gg.fillStyle = ink('#b8352a'); D.poly(gg, [[-0.34, 3.24], [0.34, 3.24], [0.36, 3.46], [0.2, 3.66], [-0.1, 3.7], [-0.36, 3.6], [-0.46, 3.4]]);
    gg.fillStyle = ink(P2.shade('#b8352a', -0.2), 'print'); D.rect(gg, -0.34, 3.24, 0.68, 0.07);
    if (cockadeOn) cockade(gg, ink, 0.16, 3.42, 0.1);
  } else if (hat === 'cap') {
    gg.fillStyle = ink(hair); D.ell(gg, -0.28, 3.0, 0.08, 0.16); D.ell(gg, 0.28, 3.0, 0.08, 0.16);
    gg.fillStyle = ink(hatCol); D.ell(gg, 0, 3.36, 0.33, 0.18); D.rect(gg, -0.33, 3.22, 0.66, 0.12, 0.04);
  } else if (hat === 'hairF') {   // modern: long hair
    gg.fillStyle = ink(hair); D.ell(gg, 0, 3.26, 0.34, 0.24); D.rect(gg, -0.34, 2.72, 0.14, 0.56, 0.06); D.rect(gg, 0.2, 2.72, 0.14, 0.56, 0.06);
  } else {
    gg.fillStyle = ink(hair); D.ell(gg, 0, 3.3, 0.31, 0.18); for (const [x, y] of [[-0.26, 3.36], [-0.1, 3.44], [0.08, 3.44], [0.24, 3.36]]) D.ell(gg, x, y, 0.1, 0.08);
  }
  face(gg, ink, 3.08, { mouth, brows, skin });
}
const person = (o = {}, name = 'mensch') => figure(name, (gg, ink) => personBody(gg, ink, o),
  { w: ['cheer', 'shrug'].includes(o.pose) ? 2.7 : o.pose === 'point' ? 3.2 : o.hold === 'flag' ? 3.2 : o.hold === 'bread' ? 2.8 : 2.2, h: o.hold === 'flag' ? 4.7 : o.hold === 'bread' ? 4.25 : 3.85, side: o.coat || C.blueD });
// the people of 1789: men with tricorne or red cap and striped trousers, women with bonnet, shawl and apron
const LOOK = [
  { hat: 'tricorne', coat: '#34497a', stripes: C.red, trousers: '#ece4d2', skin: '#e8b896', hair: '#4a3020' },
  { hat: 'bonnet', skirt: '#8e3a2e', coat: '#6f5a3a', fichu: '#f2ece0', apron: '#e8e0cc', skin: '#ecc09c', hair: '#7a4a26' },
  { hat: 'phrygian', coat: '#7a5234', stripes: C.blue, trousers: '#ece4d2', skin: '#d9a07a', hair: '#2a2020' },
  { hat: 'bonnet', skirt: '#3f5a7a', coat: '#c9a03a', fichu: '#f6f0e4', apron: null, skin: '#b87a52', hair: '#2a2020' },
  { hat: 'tricorne', coat: '#6f7a45', stripes: null, trousers: '#d8c8a0', skin: '#d9a07a', hair: '#8a6a40', hatCol: '#3a2e28' },
];
const pp = (i, o = {}) => person({ ...LOOK[i % LOOK.length], ...o }, 'mensch ' + i + ' ' + (o.pose || 'down'));
// prisoners: ragged grey shirts, beards, pale and astonished
const PRIS = [
  { skin: '#e2c0a2', hair: '#5a4434', shirt: '#cfc8b8', trousers: '#7a6248', beard: true, hat: 'none' },
  { skin: '#d8b090', hair: '#8a8478', shirt: '#d8d0bc', trousers: '#6a5a48', beard: true, hat: 'cap', hatCol: '#7a5a3a' },
  { skin: '#e8c6a8', hair: '#3a2a20', shirt: '#c4beae', trousers: '#5a5048', beard: false, hat: 'none' },
  { skin: '#c8966e', hair: '#2a2420', shirt: '#d4ccb8', trousers: '#7a6248', beard: true, hat: 'cap', hatCol: '#5a4a3a' },
];
const prisoner = (i, o = {}) => person({ ...PRIS[i % PRIS.length], ragged: true, cockadeOn: false, mouth: ['o', 'smile', 'flat', 'o'][i % 4], brows: 'up', pose: 'down', ...o }, 'gefangener ' + i);
// people of today: T-shirts, jeans
const MOD = [
  { coat: '#d8573a', hair: '#3a2a20', skin: '#e8b896', hat: 'none' },
  { coat: '#3a7a8a', hair: '#7a4a26', skin: '#c8966e', hat: 'hairF' },
  { coat: '#e2b840', hair: '#2a2020', skin: '#8a5a3a', hat: 'none' },
];
const today = (i, o = {}) => person({ ...MOD[i % MOD.length], modern: true, cockadeOn: false, ...o }, 'heute ' + i);

// the king: crown WITHOUT lilies (round red and blue stones, pearls), white wig, red robe with an ermine cape
function kingBody(gg, ink) {
  const sk = '#ecc4a4';
  gg.fillStyle = ink('#8a1e2a'); D.poly(gg, [[-0.95, 0.02], [0.95, 0.02], [0.66, 2.7], [-0.66, 2.7]]);                // the robe behind
  gg.fillStyle = ink('#f4f0e6'); D.poly(gg, [[-0.95, 0.02], [-0.78, 0.02], [-0.52, 2.5], [-0.62, 2.6]]); D.poly(gg, [[0.95, 0.02], [0.78, 0.02], [0.52, 2.5], [0.62, 2.6]]);
  gg.fillStyle = ink('#1d1814', 'print'); for (const [x, y] of [[-0.84, 0.3], [-0.76, 0.9], [-0.68, 1.5], [-0.6, 2.1], [0.84, 0.3], [0.76, 0.9], [0.68, 1.5], [0.6, 2.1]]) D.rect(gg, x - 0.025, y, 0.05, 0.12);
  gg.fillStyle = ink('#2e2420'); D.rect(gg, -0.36, 0, 0.3, 0.12, 0.05); D.rect(gg, 0.06, 0, 0.3, 0.12, 0.05);
  gg.fillStyle = ink(C.gold, 'print'); D.rect(gg, -0.27, 0.04, 0.1, 0.06); D.rect(gg, 0.15, 0.04, 0.1, 0.06);
  gg.fillStyle = ink('#f4f0e6'); D.rect(gg, -0.28, 0.1, 0.2, 0.7, 0.05); D.rect(gg, 0.08, 0.1, 0.2, 0.7, 0.05);
  gg.fillStyle = ink(C.gold); D.poly(gg, [[-0.52, 0.72], [0.52, 0.72], [0.56, 2.6], [-0.56, 2.6]]);                    // gold coat
  gg.fillStyle = ink('#f4f0e6', 'print'); D.poly(gg, [[-0.14, 2.6], [0.14, 2.6], [0.1, 1.4], [-0.1, 1.4]]);
  gg.fillStyle = ink(C.goldD, 'print'); for (const y of [1.0, 1.4, 1.8, 2.2]) { D.ell(gg, -0.3, y, 0.05, 0.05); D.ell(gg, 0.3, y, 0.05, 0.05); } D.rect(gg, -0.52, 0.86, 1.04, 0.05);
  gg.fillStyle = ink(C.blue); D.poly(gg, [[-0.5, 2.36], [-0.36, 2.5], [0.5, 1.5], [0.36, 1.38]]);                     // a sash
  gg.fillStyle = ink('#f4f0e6'); D.ell(gg, 0, 2.6, 0.7, 0.26);                                                         // ermine collar
  gg.fillStyle = ink('#1d1814', 'print'); for (const x of [-0.45, -0.15, 0.15, 0.45]) D.rect(gg, x - 0.025, 2.5, 0.05, 0.12);
  gg.fillStyle = ink('#8a1e2a'); for (const s of [-1, 1]) D.rect(gg, s > 0 ? 0.52 : -0.74, 1.3, 0.22, 1.25, 0.09);
  gg.fillStyle = ink(sk); D.ell(gg, -0.63, 1.3, 0.12, 0.12); D.ell(gg, 0.63, 1.3, 0.12, 0.12);
  // head, white wig with curls, crown
  gg.fillStyle = ink('#eeeae0'); for (const s of [-1, 1]) for (let k = 0; k < 3; k++) D.ell(gg, s * 0.3, 2.86 + k * 0.16, 0.12, 0.1);
  gg.fillStyle = ink(sk); D.rect(gg, -0.1, 2.7, 0.2, 0.18); D.ell(gg, 0, 3.1, 0.3, 0.36);
  gg.fillStyle = ink('#eeeae0'); D.ell(gg, 0, 3.36, 0.3, 0.14);
  gg.fillStyle = ink(C.gold); D.poly(gg, [[-0.36, 3.36], [0.36, 3.36], [0.4, 3.86], [0.24, 3.62], [0.12, 3.92], [0, 3.66], [-0.12, 3.92], [-0.24, 3.62], [-0.4, 3.86]]);
  gg.fillStyle = ink(C.gold); for (const x of [-0.4, -0.12, 0.12, 0.4]) D.ell(gg, x, 3.9, 0.06, 0.06);
  gg.fillStyle = ink('#c0303a', 'print'); D.ell(gg, 0, 3.47, 0.06, 0.06); gg.fillStyle = ink(C.blue, 'print'); D.ell(gg, -0.22, 3.46, 0.05, 0.05); D.ell(gg, 0.22, 3.46, 0.05, 0.05);
  gg.fillStyle = ink(C.goldD, 'print'); D.rect(gg, -0.36, 3.36, 0.72, 0.05);
  face(gg, ink, 3.06, { mouth: 'flat', brows: 'up', skin: sk });
}
const king = () => figure('Koenig', kingBody, { w: 2.2, h: 4.1, side: '#8a1e2a' });

// ---------------------------------------------------------------- staging helpers
const ALL = [];
function stand(node, x, z, yaw, { h = 4.3, scale = 1 } = {}) {
  const hd = H.popup(null, null, { node, height: h, x, z, yaw, scale, sight: false });
  hd.base = [x, z]; ALL.push(hd); return hd;
}
function piece(pts, paint, x, z, yaw = 0, opts = {}) { const hd = H.popup(pts, paint, { x, z, yaw, ...opts }); hd.base = [x, z]; ALL.push(hd); return hd; }

function signCard(lines, { w = 4.6, h = 1.8, post = 1.4, col = '#f4ecd8', ink = '#3a2412', size = 0.58, accent = null } = {}) {
  const pts = P2.fromDrawing((gg) => { D.rect(gg, -0.09, 0, 0.18, post + 0.2); D.rect(gg, -w / 2, post, w, h, 0.16); }, { w: w + 0.3, h: post + h + 0.2, name: 'sign ' + lines[0] });
  return [pts, (P) => { plain('#7a6448')(P); P.layer((gg) => { gg.beginPath(); gg.roundRect(-w / 2 + 0.08, post + 0.08, w - 0.16, h - 0.16, 0.12); gg.fill(); }, col, { lip: 1, shadow: 1 });
    if (accent) P.layer((gg) => { gg.fillRect(-w / 2 + 0.25, post + 0.22, w - 0.5, 0.08); }, accent, { lip: 0.4 });
    lines.forEach((t, i) => lettered(t, { size, y: (post + h * (1 - (i + 1) / (lines.length + 1)) + 0.05) / (post + h + 0.2), col: ink, maxW: (w - 0.55) / (w + 0.3) })(P)); }];
}
const sign = (lines, o, x, z, yaw = 0, po = {}) => { const [p, pa] = signCard(lines, o); return piece(p, pa, x, z, yaw, { res: 1.3, ...po }); };
// a round cream placard on a paper stick with one big printed sign
const discPts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, lift + 0.3); D.ell(g, 0, lift + r, r, r); }, { w: 2 * r + 0.2, h: lift + 2 * r + 0.1, name });
const discPaint = (ch, r, lift, col, bg = '#f6efe0') => (P) => { plain('#6a5a46')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, lift + r, r, 0, 7); g.fill(); }, bg, { lip: 1, shadow: 1 });
  P.draw((g) => { g.save(); g.translate(0, lift + r); g.scale(1, -1); g.font = `900 ${r * 1.55}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(ch, 0, r * 0.1); g.restore(); });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
const disc = (ch, r, lift, col, x, z, yaw = 0, o = {}) => piece(discPts(r, lift, 'disc ' + ch), discPaint(ch, r, lift, col), x, z, yaw, { res: 1.3, ...o });

// ---------------------------------------------------------------- props
// a fake coin: a gold coin with a big "?" on a short stick
const coinPaint = (r, lift) => (P) => { plain('#6a5a46')(P); const cy = lift + r;
  P.layer((g) => { g.beginPath(); g.arc(0, cy, r, 0, 7); g.fill(); }, C.gold, { lip: 1, shadow: 1 });
  P.layer((g) => { g.lineWidth = r * 0.1; g.beginPath(); g.arc(0, cy, r * 0.8, 0, 7); g.stroke(); }, C.goldD, { lip: 0.3 });
  P.draw((g) => { g.save(); g.translate(0, cy); g.scale(1, -1); g.font = `900 ${r * 1.5}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#c0302a'; g.fillText('?', 0, r * 0.08); g.restore(); });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
const coin = (x, z, r = 0.5, lift = 1.3) => piece(discPts(r, lift, 'falschgeld'), coinPaint(r, lift), x, z, 0, { res: 1.5 });
// the prisoner behind bars, crossed out in red ("gar nicht die Gefangenen")
const nopePts = discPts(1.0, 3.3, 'keine gefangenen');
const nopePaint = (P) => { plain('#6a5a46')(P); const cy = 3.3 + 1.0;
  P.layer((g) => { g.beginPath(); g.arc(0, cy, 1.0, 0, 7); g.fill(); }, C.cream, { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-0.55, cy - 0.6, 1.1, 1.1); }, '#3a3632', { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { g.beginPath(); g.ellipse(0, cy + 0.05, 0.24, 0.28, 0, 0, 7); g.fill(); g.fillRect(-0.36, cy - 0.6, 0.72, 0.42); }, '#d8b090', { lip: 0.3 });
  P.layer((g) => { for (const x of [-0.4, -0.13, 0.13, 0.4]) g.fillRect(x - 0.05, cy - 0.6, 0.1, 1.1); g.fillRect(-0.55, cy + 0.42, 1.1, 0.1); }, '#5a5a60', { lip: 0.5, shadow: 0.8 });
  P.layer((g) => { g.save(); g.translate(0, cy); g.rotate(0.78); g.fillRect(-0.92, -0.11, 1.84, 0.22); g.rotate(-1.56); g.fillRect(-0.92, -0.11, 1.84, 0.22); g.restore(); }, '#d23a30', { lip: 0.6, shadow: 0.6 });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// the crown as the sign of the king's power: a big gold crown on a tall stick (round stones, no lilies)
const CRY = 7.2;
const crownPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, CRY + 0.4); D.poly(g, [[-1.7, CRY], [1.7, CRY], [1.9, CRY + 2.0], [1.1, CRY + 1.2], [0.6, CRY + 2.2], [0, CRY + 1.3], [-0.6, CRY + 2.2], [-1.1, CRY + 1.2], [-1.9, CRY + 2.0]]);
  for (const x of [-1.9, -0.6, 0.6, 1.9]) D.ell(g, x, CRY + 2.15, 0.2, 0.2); }, { w: 4.4, h: CRY + 2.5, name: 'krone' });
const crownPaint = (P) => { plain('#6a5a46')(P);
  P.layer((g) => { g.beginPath(); g.moveTo(-1.7, CRY); g.lineTo(1.7, CRY); g.lineTo(1.9, CRY + 2.0); g.lineTo(1.1, CRY + 1.2); g.lineTo(0.6, CRY + 2.2); g.lineTo(0, CRY + 1.3); g.lineTo(-0.6, CRY + 2.2); g.lineTo(-1.1, CRY + 1.2); g.lineTo(-1.9, CRY + 2.0); g.closePath(); g.fill();
    for (const x of [-1.9, -0.6, 0.6, 1.9]) { g.beginPath(); g.arc(x, CRY + 2.15, 0.2, 0, 7); g.fill(); } }, C.gold, { lip: 1, shadow: 1 });
  P.layer((g) => { g.fillRect(-1.72, CRY, 3.44, 0.5); }, C.goldD, { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { for (const x of [-1.1, 0, 1.1]) { g.beginPath(); g.arc(x, CRY + 0.25, 0.17, 0, 7); g.fill(); } }, '#c0303a', { lip: 0.5 });
  P.layer((g) => { for (const x of [-0.55, 0.55]) { g.beginPath(); g.arc(x, CRY + 0.25, 0.13, 0, 7); g.fill(); } }, C.blue, { lip: 0.5 });
  P.layer((g) => { for (const x of [-1.9, -0.6, 0.6, 1.9]) { g.beginPath(); g.arc(x, CRY + 2.15, 0.12, 0, 7); g.fill(); } }, '#f4f0e6', { lip: 0.3 });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// a powder barrel with "Pulver" on it
const barrelPts = P2.fromDrawing((g) => { g.beginPath(); g.moveTo(-0.62, 0); g.quadraticCurveTo(-0.86, 0.95, -0.62, 1.9); g.lineTo(0.62, 1.9); g.quadraticCurveTo(0.86, 0.95, 0.62, 0); g.closePath(); g.fill(); }, { w: 1.9, h: 2.0, name: 'pulverfass' });
const barrelPaint = (P) => { P.gradient('#a8784a', '#7a5232', 0.2); P.felt(0.5);
  P.layer((g) => { for (const x of [-0.42, -0.14, 0.14, 0.42]) g.fillRect(x - 0.015, 0.05, 0.03, 1.8); }, '#6a4428', { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { for (const y of [0.14, 0.42, 1.48, 1.76]) g.fillRect(-0.8, y - 0.06, 1.6, 0.12); }, '#3a3a40', { lip: 0.5, shadow: 0.6 });
  P.layer((g) => { g.fillRect(-0.62, 0.68, 1.24, 0.56); }, '#efe4c8', { lip: 0.8, shadow: 0.8 });
  lettered('Pulver', { size: 0.4, y: 0.96 / 2.0, col: '#2a2220', maxW: 1.05 / 1.9 })(P);
  P.innerShade('#3a2010', { alpha: 0.35, blurPx: 8 }); };
// a loaf on a little table (the bakery) and the price tag
const breadTableP = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink(C.woodD); D.rect(gg, -1.1, 0, 0.16, 1.1); D.rect(gg, 0.94, 0, 0.16, 1.1);
  gg.fillStyle = ink(C.wood); D.rect(gg, -1.3, 1.0, 2.6, 0.22, 0.04);
  gg.fillStyle = ink('#f2ece0'); D.poly(gg, [[-1.3, 1.22], [1.3, 1.22], [1.2, 0.7], [-1.2, 0.7]]);
  gg.fillStyle = ink('#c9a06a'); D.ell(gg, 0, 1.36, 1.1, 0.16);
  loaf(gg, ink, -0.05, 1.72, 2.6);
}, { w: 3.0, h: 2.5, name: 'brot' });
const tagPts = P2.fromDrawing((g) => { D.rect(g, -0.08, 0, 0.16, 2.6); D.poly(g, [[-0.9, 2.4], [0.9, 2.4], [0.9, 3.6], [0, 4.1], [-0.9, 3.6]]); }, { w: 2.0, h: 4.2, name: 'preisschild' });
const tagPaint = (P) => { plain('#6a5a46')(P);
  P.layer((g) => { g.beginPath(); g.moveTo(-0.84, 2.46); g.lineTo(0.84, 2.46); g.lineTo(0.84, 3.56); g.lineTo(0, 4.02); g.lineTo(-0.84, 3.56); g.closePath(); g.fill(); }, '#f4ecd0', { lip: 1, shadow: 1 });
  P.layer((g) => { g.beginPath(); g.arc(0, 3.72, 0.1, 0, 7); g.fill(); }, '#6a5a46', { lip: 0.3 });
  P.layer((g) => { for (const [x, y] of [[-0.42, 2.72], [-0.12, 2.72], [0.18, 2.72], [-0.27, 2.98], [0.03, 2.98], [-0.12, 3.24]]) { g.beginPath(); g.arc(x, y, 0.15, 0, 7); g.fill(); } }, C.gold, { lip: 0.7, shadow: 0.7 });
  P.layer((g) => { g.beginPath(); g.moveTo(0.56, 3.38); g.lineTo(0.78, 3.06); g.lineTo(0.64, 3.06); g.lineTo(0.64, 2.62); g.lineTo(0.48, 2.62); g.lineTo(0.48, 3.06); g.lineTo(0.34, 3.06); g.closePath(); g.fill(); }, '#c0302a', { lip: 0.6, shadow: 0.6 });
  P.innerShade('#5a4020', { alpha: 0.25, blurPx: 6 }); };
// the crowd: one wide card, many people in two rows holding up loaves and fists, cockades on hats (no weapons)
const crowdPiece = (w = 8, seed = 1, s = 1) => P2.drawnPiece((gg, ink) => {
  const rr = P2.rng(seed); const cols = ['#34497a', '#7a5234', '#8e3a2e', '#6f7a45', '#3f5a7a', '#c9a03a', '#5a4a6a'];
  const skins = ['#e8b896', '#d9a07a', '#ecc09c', '#b87a52', '#c8966e'];
  for (const [row, y0, k0] of [[0, 0.9, 0.35], [1, 0, 0]]) {
    const n = Math.floor(w / 0.78); for (let i = 0; i < n; i++) {
      const x = -w / 2 + 0.4 + (i + (row ? 0 : 0.5)) * (w - 0.8) / n, hh = 2.2 + rr() * 0.3, col = cols[Math.floor(rr() * cols.length)], sk = skins[Math.floor(rr() * skins.length)];
      gg.fillStyle = ink(col); D.poly(gg, [[x - 0.4, y0], [x + 0.4, y0], [x + 0.36, y0 + hh - 0.5], [x - 0.36, y0 + hh - 0.5]]);
      gg.fillStyle = ink(sk); D.ell(gg, x, y0 + hh - 0.22, 0.24, 0.29);
      const hat = Math.floor(rr() * 4);
      if (hat === 0) { gg.fillStyle = ink('#2a2422'); D.poly(gg, [[x - 0.46, y0 + hh - 0.06], [x + 0.46, y0 + hh - 0.06], [x + 0.36, y0 + hh + 0.16], [x, y0 + hh + 0.26], [x - 0.36, y0 + hh + 0.16]]); cockade(gg, ink, x - 0.22, y0 + hh + 0.08, 0.08); }
      else if (hat === 1) { gg.fillStyle = ink('#f6f2ea'); D.ell(gg, x, y0 + hh + 0.02, 0.3, 0.18); cockade(gg, ink, x + 0.16, y0 + hh + 0.04, 0.07); }
      else if (hat === 2) { gg.fillStyle = ink('#b8352a'); D.poly(gg, [[x - 0.26, y0 + hh - 0.08], [x + 0.26, y0 + hh - 0.08], [x + 0.16, y0 + hh + 0.24], [x - 0.24, y0 + hh + 0.2], [x - 0.36, y0 + hh + 0.04]]); }
      else { gg.fillStyle = ink('#4a3020'); D.ell(gg, x, y0 + hh - 0.02, 0.25, 0.14); }
      gg.fillStyle = ink('#241812', 'print'); D.ell(gg, x - 0.08, y0 + hh - 0.22, 0.03, 0.035); D.ell(gg, x + 0.08, y0 + hh - 0.22, 0.03, 0.035);
      gg.fillStyle = ink('#7a2a1e', 'print'); D.ell(gg, x, y0 + hh - 0.36, 0.05, 0.03 + (row ? 0.02 : 0));
      const up = rr();
      if (up < 0.45 + k0) {   // an arm up: a fist or a loaf
        const sx = rr() < 0.5 ? -1 : 1;
        gg.fillStyle = ink(P2.shade(col, -0.15)); D.poly(gg, [[x + sx * 0.28, y0 + hh - 0.6], [x + sx * 0.42, y0 + hh - 0.66], [x + sx * 0.6, y0 + hh + 0.3], [x + sx * 0.46, y0 + hh + 0.34]]);
        if (rr() < 0.55) loaf(gg, ink, x + sx * 0.55, y0 + hh + 0.46, 0.8);
        else { gg.fillStyle = ink(sk); D.ell(gg, x + sx * 0.53, y0 + hh + 0.36, 0.11, 0.11); }
      }
    }
  }
}, { w: w + 1.2, h: 4.4 * s, name: 'menge ' + seed });

// ---------------------------------------------------------------- world pieces (stand before the first frame)
const WORLD = []; const add = (h) => { WORLD.push(h); return h; };
const flatCard = (pts, paint, x, z, o = {}) => add(H.popup(pts, paint, { x, z, yaw: 0, res: 0.8, ...o }));
// a round tower of the Bastille: grey stone, shaded like a cylinder, crenellated top, arrow slits, a corbel band
const TW = 2.6;
const towerPts = (h) => P2.fromDrawing((g) => { const w = TW; D.rect(g, -w / 2, 0, w, h); D.rect(g, -w / 2 - 0.2, h - 1.1, w + 0.4, 0.5);
  for (let k = 0; k < 4; k++) D.rect(g, -w / 2 - 0.2 + k * (w + 0.4 - 0.5) / 3, h - 0.62, 0.5, 0.62); }, { w: TW + 0.6, h: h + 0.1, name: 'turm' });
const towerPaint = (h, col, k = 0) => (P) => { const w = TW;
  P.gradient(P2.shade(col, 0.12), P2.shade(col, -0.16), 0.0); P.felt(0.5);
  P.layer((g) => { blocks(g, -w / 2, 0, w, h - 1.1, 0.58, 0.9); }, P2.shade(col, -0.22), { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.fillRect(w * 0.12, 0, w * 0.38, h - 1.1); }, P2.shade(col, -0.12), { lip: 0, shadow: 0, shade: 0 });   // the round side in shade
  P.layer((g) => { g.fillRect(-w / 2 - 0.2, h - 1.1, w + 0.4, 0.5); }, P2.shade(col, 0.06), { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let x = -w / 2 - 0.1; x < w / 2 + 0.2; x += 0.42) g.fillRect(x, h - 1.18, 0.2, 0.1); }, P2.shade(col, -0.35), { lip: 0.2 });
  P.layer((g) => { for (const y of [h * 0.35, h * 0.62]) g.fillRect(-0.12 + (k % 2 ? 0.25 : -0.2), y, 0.24, 0.9); g.fillRect(-0.12, h * 0.15, 0.24, 0.6); }, '#2a2626', { lip: 0.7, shadow: 1 });
  P.layer((g) => { g.fillRect(-w / 2, 0, w, 0.5); }, P2.shade(col, -0.2), { lip: 0.5 });
  P.marks('dot', { color: P2.shade(col, -0.4), alpha: 0.25, size: 0.07, density: 0.3 }); P.innerShade(P2.shade(col, -0.55), { alpha: 0.3, blurPx: 10 }); };
// the curtain wall: crenellated, stone blocks, the gate arch (printed dark), the window above the gate
const wallPts = (w, h) => P2.fromDrawing((g) => { D.rect(g, -w / 2, 0, w, h); for (let x = -w / 2; x < w / 2 - 0.3; x += 1.0) D.rect(g, x, h - 0.1, 0.55, 0.75); }, { w: w + 0.2, h: h + 0.75, name: 'mauer' });
const wallPaint = (w, h, col, { gate = false } = {}) => (P) => {
  P.gradient(P2.shade(col, 0.08), P2.shade(col, -0.1), 0.5); P.felt(0.5);
  P.layer((g) => { blocks(g, -w / 2, 0, w, h, 0.62, 1.3); }, P2.shade(col, -0.2), { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.fillRect(-w / 2, h - 0.6, w, 0.5); }, P2.shade(col, 0.06), { lip: 0.6, shadow: 0.8 });
  P.layer((g) => { g.fillRect(-w / 2, 0, w, 0.45); }, P2.shade(col, -0.2), { lip: 0.5 });
  if (gate) {
    P.layer((g) => { g.beginPath(); g.moveTo(-2.25, 0); g.lineTo(-2.25, 3.0); g.arc(0, 3.0, 2.25, Math.PI, 0, true); g.lineTo(2.25, 0); g.closePath(); g.fill(); }, P2.shade(col, -0.25), { lip: 0.8, shadow: 0.8 });
    P.layer((g) => { g.beginPath(); g.moveTo(-1.95, 0); g.lineTo(-1.95, 3.0); g.arc(0, 3.0, 1.95, Math.PI, 0, true); g.lineTo(1.95, 0); g.closePath(); g.fill(); }, '#221e1c', { lip: 0.9, shadow: 1 });
    P.layer((g) => { g.fillRect(-0.62, 5.5, 1.24, 1.2); }, '#2a2626', { lip: 0.8, shadow: 1 });
    P.layer((g) => { g.fillRect(-0.78, 5.38, 1.56, 0.14); }, P2.shade(col, 0.1), { lip: 0.5 });
  }
  P.marks('dot', { color: P2.shade(col, -0.4), alpha: 0.25, size: 0.07, density: 0.3 }); P.innerShade(P2.shade(col, -0.55), { alpha: 0.3, blurPx: 10 }); };
// ---- B: the Bastille: back wall + 4 back towers, front wall with the gate + 4 front towers (8 towers in all)
flatCard(wallPts(16, 8.6), wallPaint(16, 8.6, '#8e8d88'), B.x, B.z - 12.2, { res: 0.6 });
const TB = [-5.3, -1.75, 1.75, 5.3].map((x, k) => flatCard(towerPts(11.6), towerPaint(11.6, '#8a8a86', k), B.x + x, B.z - 11.8, { res: 0.6 }));
flatCard(wallPts(19, 7.2), wallPaint(19, 7.2, C.stone, { gate: true }), B.x, B.z - 6.4, { res: 0.8 });
const TF = [-7.2, -3.4, 3.4, 7.2].map((x, k) => flatCard(towerPts(10.4), towerPaint(10.4, C.stoneL, k + 1), B.x + x, B.z - 5.95, { res: 0.8 }));
// the two gate doors, each on a vertical hinge at the side of the arch (swing open toward the camera)
const doorPts = (s) => { const out = [[0, 0], [s * 1.92, 0]]; for (let k = 0; k <= 10; k++) { const wx = -1.92 * (k / 10), y = 3.0 + Math.sqrt(Math.max(0, 1.95 * 1.95 - wx * wx)); out.push([s * (1.92 - 1.92 * (k / 10)), y]); } return out; };   // the far edge meets the arch's crown, the hinge edge its spring
const doorPaint = (s) => (P) => { P.gradient('#7a5232', '#5e3e26', 0.3); P.felt(0.5);
  P.layer((g) => { for (let k = 0; k < 5; k++) { const x0 = s > 0 ? 0.04 + k * 0.38 : -0.04 - (k + 1) * 0.38; g.fillRect(x0, 0.05, 0.36, 4.7); } }, '#6e4a2e', { lip: 0.3, shadow: 0.3 });
  P.layer((g) => { for (const y of [0.7, 2.2, 3.6]) g.fillRect(s > 0 ? 0 : -1.92, y, 1.92, 0.18); }, '#3a3a40', { lip: 0.5, shadow: 0.7 });
  P.layer((g) => { for (const y of [0.79, 2.29, 3.69]) for (let k = 0; k < 5; k++) { g.beginPath(); g.arc(s * (0.2 + k * 0.38), y, 0.06, 0, 7); g.fill(); } }, '#8a8a90', { lip: 0.3 });
  P.innerShade('#2a1608', { alpha: 0.35, blurPx: 8 }); };
const DOORS = [-1, 1].map((s) => { const pts = P2.fromDrawing((g) => { D.poly(g, doorPts(-s)); }, { w: 4.2, h: 5.1, name: 'tor ' + s });
  const hd = flatCard(pts, doorPaint(-s), B.x + s * 1.92, B.z - 5.78, { res: 1.1 }); hd.side = s; return hd; });
// the city round the Bastille: Paris houses (box folds with slate roofs)
const houseFront = (w, wh, col, k, { shop = false, glow = false } = {}) => (P) => { plain(col)(P);
  P.layer((g) => { g.fillRect(-w / 2, 0, w, 0.5); }, P2.shade(col, -0.16), { lip: 0.5 });
  P.layer((g) => { for (let y = 1.25; y < wh - 0.4; y += 1.25) g.fillRect(-w / 2, y, w, 0.09); }, P2.shade(col, -0.1), { lip: 0.3 });
  const nx = Math.max(2, Math.round(w / 1.25)), floors = Math.max(1, Math.floor((wh - 1.4) / 1.25));
  const wins = []; for (let f = 0; f < floors; f++) for (let i = 0; i < nx; i++) wins.push([-w / 2 + (i + 0.5) * w / nx, 1.55 + f * 1.25]);
  P.layer((g) => { for (const [x, y] of wins) g.fillRect(x - 0.42, y - 0.06, 0.84, 0.86); }, k % 2 ? '#5a7a6a' : '#5a6a8a', { lip: 0.6, shadow: 0.6 });     // shutters
  P.layer((g) => { for (const [x, y] of wins) g.fillRect(x - 0.24, y, 0.48, 0.74); }, glow ? '#ffd88a' : '#3a4250', { lip: 0.6, shadow: 0.8 });
  if (glow) P.glow((g) => { g.globalAlpha = 0.85; for (const [x, y] of wins) g.fillRect(x - 0.2, y + 0.04, 0.4, 0.66); });
  if (shop) {
    P.layer((g) => { g.fillRect(-w / 2 + 0.3, 0.3, w - 0.6, 0.95); }, '#c0392b', { lip: 0.6, shadow: 0.8 });
    P.layer((g) => { for (let x = -w / 2 + 0.3; x < w / 2 - 0.4; x += 0.5) g.fillRect(x, 0.3, 0.25, 0.95); }, '#f4f0e6', { lip: 0.2 });
  } else {
    P.layer((g) => { g.fillRect((k % 2 ? -w * 0.25 : w * 0.25) - 0.45, 0, 0.9, 1.3); }, '#5e3e26', { lip: 0.7, shadow: 1 });
  }
};
const HOUSES = [];
const house = (x, z, w, wh, col, k, o = {}) => { const hd = add(H.popup(null, null, { node: boxFold({ w, d: 3.0, wallH: wh, roofH: 1.6, overhang: 0.2, paper: H.paper, seed: 60 + k * 5, print: H.cardOpts(x, z), paints: {
  front: houseFront(w, wh, col, k, o), gable: plain(P2.shade(col, -0.06)), roof: (P) => { plain(C.slate)(P); P.layer((g) => { const { box } = P; for (let y = box.y0 + 0.3; y < box.y0 + box.h; y += 0.32) g.fillRect(box.x0, y, box.w, 0.04); }, C.slateD, { lip: 0, shadow: 0, shade: 0 }); } } }),
  height: wh + 1.6, x, z, yaw: 0, self: false })); HOUSES.push(hd); return hd; };
for (const [x, z, w, wh, col, k] of [[-13.2, -4.5, 4.0, 5.2, C.lime, 0], [-15.8, -9.0, 4.2, 6.4, '#ded2b4', 1], [13.6, -4.2, 4.0, 5.6, '#ded2b4', 2], [16.0, -9.4, 4.4, 6.0, C.lime, 3],
  [-11.6, 2.6, 3.4, 3.8, '#e2d6bc', 4], [12.0, 2.8, 3.4, 4.0, C.lime, 5]]) house(B.x + x, B.z + z, w, wh, col, k);
// a plane tree: a round crown of leaves on a trunk (flat card), a few in the square
const treePiece = (h = 4.6, seed = 1) => P2.drawnPiece((gg, ink) => { const rr = P2.rng(seed);
  gg.fillStyle = ink('#8a7a5a'); D.poly(gg, [[-0.18, 0], [0.18, 0], [0.12, h - 1.2], [-0.12, h - 1.2]]);
  gg.fillStyle = ink('#c8b890', 'print'); for (let y = 0.4; y < h - 1.4; y += 0.6) D.ell(gg, (rr() - 0.5) * 0.1, y, 0.08, 0.12);
  for (const [c, n, r0] of [['#5f7a42', 14, 1.4], ['#7a9450', 11, 1.05], ['#93a862', 7, 0.6]]) { gg.fillStyle = ink(c); for (let k = 0; k < n; k++) { const a = rr() * 7, rad = rr() * r0; D.ell(gg, Math.cos(a) * rad * 0.9, h - 0.4 + Math.sin(a) * rad * 0.7, 0.46, 0.38, a); } }
}, { w: 3.8, h: h + 1.4, name: 'baum' });
const tree = (x, z, h, seed) => { const p = treePiece(h, seed); return add(H.popup(p[0], p[1], { x, z, yaw: 0, res: 0.9 })); };
tree(B.x - 10.0, B.z - 1.2, 4.6, 3); tree(B.x + 10.4, B.z - 1.6, 4.2, 4);
const skylinePts = (w, h, seed) => { const rr = P2.rng(seed); const top = []; let x = -w / 2;
  while (x < w / 2) { const hw = 2.4 + rr() * 2.0, hh = h * (0.62 + rr() * 0.3); top.push([x, hh], [x + hw * 0.15, hh + 1.2], [x + hw * 0.85, hh + 1.2], [x + hw, hh]); if (rr() < 0.4) top.push([x + hw * 0.6, hh + 1.2], [x + hw * 0.6, hh + 2.0], [x + hw * 0.75, hh + 2.0], [x + hw * 0.75, hh + 1.2]); x += hw; }
  top.push([w / 2, top[top.length - 1][1]]);
  return P2.fromDrawing((g) => { D.poly(g, [[-w / 2, 0], ...top.filter(([px]) => px <= w / 2 + 0.01), [w / 2, 0]]); }, { w: w + 0.4, h: h * 1.0 + 2.4, name: 'stadt ' + seed }); };
const skylinePaint = (w, h, col, seed) => (P) => { plain(col)(P);
  P.layer((g) => { const { box } = P; g.fillRect(box.x0, h * 0.6, box.w, box.h); }, P2.shade(C.slate, 0.1), { lip: 0.4, shadow: 0.6 });
  const rr = P2.rng(seed + 5);
  P.layer((g) => { for (let y = 1.0; y < h * 0.55; y += 1.25) for (let x = -w / 2 + 0.4; x < w / 2; x += 1.05) if (rr() < 0.85) g.fillRect(x, y, 0.45, 0.7); }, '#4a5260', { lip: 0.4, shadow: 0.5 });
  P.layer((g) => { for (let y = 1.25 * 2; y < h * 0.55; y += 1.25 * 2) g.fillRect(-w / 2, y - 0.2, w, 0.08); }, P2.shade(col, -0.15), { lip: 0, shadow: 0, shade: 0 }); };
flatCard(skylinePts(44, 13, 3), skylinePaint(44, 13, '#d8ceb6', 3), B.x, B.z - 19.5, { res: 0.5 });
flatCard(skylinePts(52, 22, 7), skylinePaint(52, 22, '#cbc2ac', 7), B.x - 2, B.z - 26.0, { res: 0.45 });
// ---- P: the Paris street: a row of houses, the bakery in the middle
for (const [x, w, wh, col, k, o] of [[-9.6, 4.4, 5.6, '#ded2b4', 1, {}], [-5.0, 4.6, 6.2, C.lime, 2, {}], [0.0, 5.0, 5.4, '#e8dcbc', 3, { shop: true }], [5.0, 4.6, 6.4, '#ded2b4', 4, {}], [9.6, 4.4, 5.6, C.lime, 5, {}]])
  house(P.x + x, P.z - 5.6, w, wh, col, k, o);
const shopSignP = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(C.woodD); D.rect(gg, -0.06, 0, 0.12, 2.8); gg.fillStyle = ink(C.gold); D.rect(gg, -1.0, 2.7, 2.0, 0.9, 0.1); gg.fillStyle = ink(C.bread); D.ell(gg, 0, 3.15, 0.6, 0.3); gg.fillStyle = ink(C.breadD, 'print'); for (const dx of [-0.25, 0, 0.25]) D.rect(gg, dx - 0.03, 3.0, 0.06, 0.3); }, { w: 2.2, h: 3.7, name: 'baeckerschild' });
add(H.popup(shopSignP[0], shopSignP[1], { x: P.x + 2.3, z: P.z - 3.6, yaw: 0, res: 1.0 }));
tree(P.x - 7.4, P.z - 2.4, 4.4, 7); tree(P.x + 7.6, P.z - 2.6, 4.8, 8);
// ---- I: inside the Bastille: a dark stone wall with the powder store (an arch) and the cell (a barred window)
const innerPts = P2.fromDrawing((g) => { D.rect(g, -11, 0, 22, 9.5); }, { w: 22.2, h: 9.6, name: 'innen' });
flatCard(innerPts, (P) => { const col = '#8a867c';
  P.gradient(P2.shade(col, 0.05), P2.shade(col, -0.15), 0.5); P.felt(0.5);
  P.layer((g) => { blocks(g, -11, 0, 22, 9.5, 0.62, 1.3); }, P2.shade(col, -0.22), { lip: 0, shadow: 0, shade: 0 });
  P.layer((g) => { g.beginPath(); g.moveTo(-6.6, 0); g.lineTo(-6.6, 3.4); g.arc(-4.4, 3.4, 2.2, Math.PI, 0, true); g.lineTo(-2.2, 0); g.closePath(); g.fill(); }, P2.shade(col, 0.1), { lip: 0.8, shadow: 0.8 });
  P.layer((g) => { g.beginPath(); g.moveTo(-6.3, 0); g.lineTo(-6.3, 3.4); g.arc(-4.4, 3.4, 1.9, Math.PI, 0, true); g.lineTo(-2.5, 0); g.closePath(); g.fill(); }, '#3a2e26', { lip: 0.9, shadow: 1 });
  P.layer((g) => { g.fillRect(2.6, 5.4, 2.4, 1.8); }, '#c8d4dc', { lip: 0.8, shadow: 1 });
  P.layer((g) => { for (let x = 2.9; x < 5.0; x += 0.5) g.fillRect(x, 5.4, 0.12, 1.8); g.fillRect(2.6, 6.2, 2.4, 0.12); }, '#3a3a40', { lip: 0.5, shadow: 0.8 });
  P.layer((g) => { g.fillRect(-11, 0, 22, 0.4); }, P2.shade(col, -0.25), { lip: 0.4 });
  P.innerShade('#2a2420', { alpha: 0.35, blurPx: 12 }); }, I.x, I.z - 5.0, { res: 0.9 });
const benchP = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(C.woodD); D.rect(gg, -1.5, 0, 0.18, 0.7); D.rect(gg, 1.32, 0, 0.18, 0.7); gg.fillStyle = ink(C.wood); D.rect(gg, -1.7, 0.62, 3.4, 0.2, 0.04); }, { w: 3.6, h: 0.9, name: 'bank' });
add(H.popup(benchP[0], benchP[1], { x: I.x + 8.6, z: I.z - 3.8, yaw: 0, res: 0.9 }));
const bucketP = P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(C.wood); D.poly(gg, [[-0.4, 0], [0.4, 0], [0.48, 0.8], [-0.48, 0.8]]); gg.fillStyle = ink('#3a3a40', 'print'); D.rect(gg, -0.44, 0.18, 0.88, 0.07); D.rect(gg, -0.47, 0.6, 0.94, 0.07); }, { w: 1.1, h: 0.9, name: 'eimer' });
add(H.popup(bucketP[0], bucketP[1], { x: I.x - 8.4, z: I.z - 3.4, yaw: 0, res: 0.9 }));
// ---- F: the square today: houses with lit windows, the French flag of today on a pole
for (const [x, w, wh, col, k] of [[-9.4, 4.4, 5.8, '#ded2b4', 6], [-4.8, 4.6, 6.6, C.lime, 7], [0.0, 4.8, 5.8, '#e8dcbc', 8], [4.8, 4.6, 6.6, '#ded2b4', 9], [9.4, 4.4, 5.8, C.lime, 10]])
  house(F.x + x, F.z - 6.4, w, wh, col, k, { glow: true });
const flagPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, 9.0); D.ell(g, 0, 9.05, 0.22, 0.22); D.poly(g, [[0.1, 8.7], [3.1, 8.86], [3.1, 6.86], [0.1, 6.7]]); }, { w: 6.8, h: 9.4, name: 'flagge frankreich' });
const flagPaint = (P) => { plain('#8a8a90')(P);
  const band = (x0, x1, c) => P.layer((g) => { g.beginPath(); g.moveTo(x0, 8.7 + (x0 - 0.1) * 0.053); g.lineTo(x1, 8.7 + (x1 - 0.1) * 0.053); g.lineTo(x1, 6.7 + (x1 - 0.1) * 0.053); g.lineTo(x0, 6.7 + (x0 - 0.1) * 0.053); g.closePath(); g.fill(); }, c, { lip: 0.8, shadow: 0.8 });
  band(0.1, 1.1, C.frB); band(1.1, 2.1, C.frW); band(2.1, 3.1, C.frR);
  P.layer((g) => { g.beginPath(); g.arc(0, 9.05, 0.2, 0, 7); g.fill(); }, C.gold, { lip: 0.4 }); };
const H_flagFR = add(H.popup(flagPts, flagPaint, { x: F.x + 0.4, z: F.z - 3.2, yaw: 0, res: 1.1 }));
for (const h of HOUSES.slice(-5)) H.glowing(h.group);
tree(F.x - 7.6, F.z - 2.8, 4.4, 11); tree(F.x + 8.0, F.z - 2.6, 4.6, 12);
// ---- E: the end field: Paris houses, two trees
for (const [x, w, wh, col, k] of [[-6.8, 4.4, 5.2, '#ded2b4', 11], [-2.2, 4.4, 5.8, C.lime, 12], [2.4, 4.4, 5.2, '#e8dcbc', 13], [7.0, 4.4, 5.8, '#ded2b4', 14]]) house(E.x + x, E.z - 7.4, w, wh, col, k);
tree(E.x - 8.2, E.z - 2.6, 4.4, 13); tree(E.x + 8.4, E.z - 2.8, 4.6, 14);

// ---------------------------------------------------------------- the staged cast, scene by scene
// hook (Bastille gate): the crowd left and right, two people in front; "drinnen" -> the doors swing open and seven small
// prisoners stand in the gateway; "sieben" -> a "7"
const cr1 = crowdPiece(2.4, 3), cr2 = crowdPiece(2.4, 5);
const H_crowdHook = [piece(cr1[0], cr1[1], B.x - 2.5, B.z - 3.1, 0.06, { res: 1.0, scale: 0.9 }), piece(cr2[0], cr2[1], B.x + 2.5, B.z - 3.2, -0.06, { res: 1.0, scale: 0.9 })];
const H_pHook = [stand(pp(0, { pose: 'fist', hold: 'bread', mouth: 'open', brows: 'angry' }), B.x - 2.1, B.z + 0.2, 0.06), stand(pp(1, { pose: 'fist', mouth: 'open', brows: 'angry' }), B.x + 2.2, B.z + 0.2, -0.06)];
const H_prisHook = [];
for (const [i, dx, dz, s] of [[0, -1.3, -6.0, 0.66], [1, -0.44, -6.02, 0.66], [2, 0.44, -6.02, 0.66], [3, 1.3, -6.0, 0.66], [1, -0.88, -6.24, 0.74], [3, 0.0, -6.26, 0.76], [0, 0.88, -6.24, 0.74]])
  H_prisHook.push(stand(prisoner(i + H_prisHook.length), B.x + dx, B.z + dz, 0.0, { scale: s }));
const H_sevenHook = disc('7', 0.9, 4.9, '#1f3f7a', B.x + 0.0, B.z - 3.7, 0.0, { res: 1.4 });
// paris: angry people in the street; "1789" -> the sign "Paris 1789"; "Koenig" -> the king
const H_pParis = [stand(pp(2, { pose: 'fist', mouth: 'open', brows: 'angry' }), P.x - 2.4, P.z + 1.4, 0.06), stand(pp(3, { pose: 'cross', mouth: 'flat', brows: 'angry' }), P.x - 0.4, P.z + 1.0, 0.02)];
const H_1789 = sign(['Paris', '1789'], { w: 3.0, h: 2.1, post: 3.9, size: 0.86, col: '#f6efe0', accent: C.blue }, P.x - 1.3, P.z - 1.2, 0.03);
const H_king = stand(king(), P.x + 2.4, P.z + 0.6, -0.08);
// brot: hungry people before the bakery; "Brot" -> a big loaf on a table; "teuer" -> the price tag (coins, arrow up)
const H_pBrot = [stand(pp(1, { pose: 'belly', mouth: 'sad', brows: 'sad' }), P.x - 1.95, P.z + 1.8, 0.06), stand(pp(4, { pose: 'down', mouth: 'sad', brows: 'sad' }), P.x + 1.95, P.z + 1.5, -0.06)];
const H_bread = piece(breadTableP[0], breadTableP[1], P.x + 0.05, P.z + 1.0, 0.0, { res: 1.5 });
const H_tag = piece(tagPts, tagPaint, P.x + 1.0, P.z + 0.2, -0.04, { res: 1.5 });
// festung: the Bastille in the city (wide); "Bastille" -> the name sign; "acht" -> "8 Tuerme"
const H_bastSign = sign(['Bastille'], { w: 4.6, h: 1.9, post: 3.6, size: 1.35, col: '#f6efe0', accent: C.blue }, B.x - 2.6, B.z - 3.4, 0.03);
const H_8 = sign(['8 Türme'], { w: 4.4, h: 1.9, post: 6.6, size: 1.3, col: '#f6efe0', accent: C.red }, B.x + 2.7, B.z - 3.6, -0.03);
// macht: two people before the Bastille; "Macht" -> the king's crown over the gate
const H_pMacht = [stand(pp(4, { pose: 'point', mouth: 'flat', brows: 'angry' }), B.x - 2.9, B.z + 1.0, 0.06), stand(pp(1, { pose: 'cross', mouth: 'flat', brows: 'angry' }), B.x + 2.4, B.z + 0.8, -0.05)];
const H_crown = piece(crownPts, crownPaint, B.x + 0.0, B.z - 3.9, 0.0, { res: 1.2 });
// menge: two people walk up; "tausende" -> three rows of the crowd rise and move toward the Bastille
const H_pMenge = [stand(pp(2, { pose: 'fist', hold: 'bread', mouth: 'open' }), B.x - 1.7, B.z + 3.4, 0.05), stand(pp(3, { pose: 'fist', mouth: 'open' }), B.x + 1.8, B.z + 3.2, -0.05)];
const cm1 = crowdPiece(6.2, 11), cm2 = crowdPiece(6.0, 13), cm3 = crowdPiece(5.8, 17);
const H_crowdMenge = [piece(cm1[0], cm1[1], B.x + 0.2, B.z + 1.4, 0.0, { res: 1.0 }), piece(cm2[0], cm2[1], B.x - 0.3, B.z - 0.3, 0.0, { res: 0.9 }), piece(cm3[0], cm3[1], B.x + 0.4, B.z - 2.0, 0.0, { res: 0.9 })];
// aber: two people before the gate, they shrug; "nicht" -> the prisoner behind bars, crossed out
const H_pAber = [stand(pp(0, { pose: 'shrug', mouth: 'flat', brows: 'up' }), B.x - 1.2, B.z + 1.0, 0.05), stand(pp(3, { pose: 'cross', mouth: 'flat' }), B.x + 1.4, B.z + 0.8, -0.05)];
const H_nope = piece(nopePts, nopePaint, B.x + 0.0, B.z - 0.4, 0.0, { res: 1.4 });
// pulver (the Folgen animation runs right after the cut, low in the frame: the people and barrels stand high, at the
// wall): two people point at the store; "Schiesspulver" -> the powder barrels
const H_pPulver = [stand(pp(2, { pose: 'point', mouth: 'open' }), I.x - 6.9, I.z - 2.4, 0.06), stand(pp(1, { pose: 'fist', hold: 'bread', mouth: 'open' }), I.x - 7.75, I.z - 3.4, 0.06)];
const H_barrels = [piece(barrelPts, barrelPaint, I.x - 4.4, I.z - 3.7, 0.0, { res: 1.4, scale: 1.2 }), piece(barrelPts, barrelPaint, I.x - 3.5, I.z - 3.0, -0.05, { res: 1.4, scale: 1.1 }), piece(barrelPts, barrelPaint, I.x - 5.2, I.z - 3.0, 0.05, { res: 1.4, scale: 1.1 })];
// aufgabe (afternoon light): the crowd before the gate; "Kommandant" -> in the window over the gate, waving a white
// flag; "stuermt" -> the doors open, the crowd moves in
const H_pAuf = [stand(pp(0, { pose: 'cheer', mouth: 'open' }), B.x - 1.9, B.z + 0.9, 0.05), stand(pp(3, { pose: 'fist', hold: 'bread', mouth: 'open' }), B.x + 1.8, B.z + 0.8, -0.05)];
const ca1 = crowdPiece(6.2, 23), ca2 = crowdPiece(5.8, 29);
const H_crowdAuf = [piece(ca1[0], ca1[1], B.x + 0.0, B.z - 0.4, 0.0, { res: 1.0, scale: 0.9 }), piece(ca2[0], ca2[1], B.x - 0.2, B.z - 2.4, 0.0, { res: 0.9, scale: 0.85 })];
const komP = P2.drawnPiece((gg, ink) => {
  gg.fillStyle = ink('#9a9890'); D.rect(gg, -0.85, 0, 1.7, 1.75, 0.04);
  gg.fillStyle = ink('#2a2626'); D.rect(gg, -0.66, 0.12, 1.32, 1.5);
  gg.fillStyle = ink('#2c3e6a'); D.poly(gg, [[-0.5, 0.12], [0.5, 0.12], [0.44, 0.75], [-0.44, 0.75]]);                    // the commandant: blue coat
  gg.fillStyle = ink('#c0392b', 'print'); D.rect(gg, -0.16, 0.6, 0.32, 0.14);
  gg.fillStyle = ink('#ecc4a4'); D.ell(gg, 0, 0.98, 0.22, 0.26);
  gg.fillStyle = ink('#eeeae0'); D.ell(gg, -0.2, 0.96, 0.08, 0.12); D.ell(gg, 0.2, 0.96, 0.08, 0.12);
  gg.fillStyle = ink('#1d1814'); D.poly(gg, [[-0.42, 1.14], [0.42, 1.14], [0.3, 1.36], [0, 1.42], [-0.3, 1.36]]);
  gg.fillStyle = ink('#241812', 'print'); D.ell(gg, -0.08, 0.99, 0.03, 0.035); D.ell(gg, 0.08, 0.99, 0.03, 0.035); D.rect(gg, -0.06, 0.84, 0.12, 0.025);
  gg.fillStyle = ink('#2c3e6a'); D.poly(gg, [[0.3, 0.55], [0.46, 0.5], [0.82, 1.2], [0.68, 1.28]]);                     // his arm out of the window
  gg.fillStyle = ink('#ecc4a4'); D.ell(gg, 0.77, 1.27, 0.09, 0.09);
  gg.fillStyle = ink('#6a5030'); D.poly(gg, [[0.72, 1.15], [0.8, 1.13], [1.34, 2.1], [1.26, 2.13]]);                     // the stick
  gg.fillStyle = ink('#fbf8f0'); gg.beginPath(); gg.moveTo(1.3, 2.12); gg.quadraticCurveTo(1.8, 2.3, 2.3, 2.1); gg.quadraticCurveTo(2.5, 1.7, 2.4, 1.3); gg.quadraticCurveTo(1.9, 1.5, 1.08, 1.4); gg.closePath(); gg.fill();
  gg.fillStyle = ink('#dcd6ca', 'print'); D.poly(gg, [[1.5, 1.95], [2.1, 1.92], [2.05, 1.86], [1.5, 1.88]]);
}, { w: 5.2, h: 2.4, name: 'kommandant' });
const H_kom = piece(komP[0], komP[1], B.x + 0.0, B.z - 6.2, 0.0, { res: 1.8, scale: 1.45 });
// sieben (inside, the cell): seven prisoners, four in front; "sieben" -> "7"; "Geld" -> four fake coins with "?",
// "gefaelscht" -> the sign "Faelscher"
const SX = I.x + 4.0;
const H_pris = [[0, -2.2, -1.4], [1, -0.73, -1.5], [2, 0.73, -1.45], [3, 2.2, -1.35], [2, -1.46, -3.1], [0, 0.0, -3.2], [1, 1.46, -3.1]].map(([i, dx, dz], n) =>
  stand(prisoner(i + n, { mouth: n < 4 ? ['o', 'flat', 'smile', 'o'][n] : 'smile', brows: n < 4 ? 'up' : null }), SX + dx, I.z + dz, 0.0, { scale: 0.86 }));
const H_seven = disc('7', 0.95, 4.3, '#1f3f7a', SX - 2.4, I.z - 3.8, 0.05, { res: 1.4 });
const H_coins = [-2.2, -0.73, 0.73, 2.2].map((dx) => coin(SX + dx + 0.3, I.z - 0.7, 0.4, 1.2));
const H_faelscher = sign(['Fälscher'], { w: 3.6, h: 1.25, post: 0.3, size: 0.8, col: '#f6efe0', accent: C.red }, SX + 0.0, I.z + 0.6, 0.0);
// abriss: two people cheer; "Stein" -> stones fly off the towers onto a pile; "abgerissen" -> the front towers fold down
const H_pAbriss = [stand(pp(1, { pose: 'cheer', mouth: 'open' }), B.x - 3.0, B.z + 2.6, 0.05), stand(pp(2, { pose: 'fist', mouth: 'open' }), B.x + 3.2, B.z + 2.4, -0.05)];
const stoneP = (k) => P2.drawnPiece((gg, ink) => { gg.fillStyle = ink(['#a8a69e', '#9a9890', '#b4b0a6'][k % 3]); D.rect(gg, -0.5, 0, 1.0, 0.62, 0.08); gg.fillStyle = ink(P2.shade('#a8a69e', -0.25), 'print'); D.rect(gg, -0.5, 0, 1.0, 0.1); D.rect(gg, -0.05, 0.1, 0.06, 0.52); }, { w: 1.2, h: 0.7, name: 'stein ' + k });
const STONES = [[-3.4, -1.6, -0.9], [-3.4, -0.6, -0.4], [3.4, 0.7, -0.5], [3.4, 1.6, -0.8], [-1.2, -1.1, 0.4], [1.2, 1.2, 0.3], [3.4, 0.2, 0.5], [-3.4, -0.3, 0.2]];   // [from tower x, pile dx, pile dz]
const H_stones = STONES.map(([tx, dx, dz], k) => { const s = stoneP(k); const h = piece(s[0], s[1], B.x + dx, B.z - 3.0 + dz, (k % 3 - 1) * 0.08, { res: 1.2, scale: 1.7 }); h.from = tx; return h; });
// feiertag (today, night): three people cheer under the flag; "vierzehnte" -> "14. Juli"; "Nationalfeiertag" -> fireworks
const H_pFeier = [stand(today(0, { pose: 'cheer', mouth: 'open' }), F.x - 2.1, F.z + 1.2, 0.05), stand(today(1, { pose: 'fist', hold: 'flag', mouth: 'open' }), F.x - 0.2, F.z + 1.6, 0.0), stand(today(2, { pose: 'cheer', mouth: 'smile' }), F.x + 2.0, F.z + 1.1, -0.05)];
const H_14 = sign(['14. Juli'], { w: 3.2, h: 1.3, post: 3.6, size: 0.9, col: '#f6efe0', accent: C.red }, F.x - 1.8, F.z - 1.8, 0.04);
const fwPts = (r, lift, name) => P2.fromDrawing((g) => { D.rect(g, -0.06, 0, 0.12, lift); for (let k = 0; k < 12; k++) { g.save(); g.translate(0, lift + r); g.rotate(k * Math.PI / 6); g.beginPath(); g.ellipse(r * 0.55, 0, r * 0.5, r * 0.11, 0, 0, 7); g.fill(); g.restore(); } D.ell(g, 0, lift + r, r * 0.25, r * 0.25); }, { w: 2 * r + 0.4, h: lift + 2 * r + 0.3, name });
const fwPaint = (r, lift, c1, c2) => (P) => { plain('#4a4a52')(P);
  P.layer((g) => { for (let k = 0; k < 12; k++) { g.save(); g.translate(0, lift + r); g.rotate(k * Math.PI / 6); g.beginPath(); g.ellipse(r * 0.55, 0, r * 0.48, r * 0.1, 0, 0, 7); g.fill(); g.restore(); } }, c1, { lip: 0.6, shadow: 0.6 });
  P.layer((g) => { for (let k = 0; k < 12; k++) { g.save(); g.translate(0, lift + r); g.rotate(k * Math.PI / 6 + 0.26); g.beginPath(); g.ellipse(r * 0.42, 0, r * 0.25, r * 0.07, 0, 0, 7); g.fill(); g.restore(); } g.beginPath(); g.arc(0, lift + r, r * 0.24, 0, 7); g.fill(); }, c2, { lip: 0.4, shadow: 0.4 });
  P.glow((g) => { g.globalAlpha = 0.75; for (let k = 0; k < 12; k++) { g.save(); g.translate(0, lift + r); g.rotate(k * Math.PI / 6); g.beginPath(); g.ellipse(r * 0.55, 0, r * 0.45, r * 0.08, 0, 0, 7); g.fill(); g.restore(); } }); };
const H_fw = [[-1.4, 7.4, 1.5, C.frB, '#f6efe0'], [2.6, 8.0, 1.3, C.frR, '#ffe27a'], [-3.4, 8.6, 1.1, '#ffe27a', C.frR], [0.8, 9.4, 1.0, '#f6efe0', C.frB]].map(([dx, lift, r, c1, c2], k) => {
  const h = piece(fwPts(r, lift, 'feuerwerk ' + k), fwPaint(r, lift, c1, c2), F.x + dx, F.z - 9.4 - k * 0.3, 0.0, { res: 1.0 }); H.glowing(h.group); return h; });
// frage: a person with a loaf in the raised fist; "du" -> a "?"
const H_pFrage = stand(pp(3, { pose: 'fist', hold: 'bread', mouth: 'smile' }), P.x - 1.5, P.z + 2.2, 0.04);
const H_frage = disc('?', 0.95, 2.7, '#1f4f7a', P.x + 1.7, P.z + 1.6, -0.04, { res: 1.4 });
// cta: two people of 1789, the podcast logo, "Franzoesische Revolution", "Link in der Bio"
const H_pZ = [stand(pp(1, { pose: 'cheer' }), E.x - 2.5, E.z + 0.9, 0.04), stand(pp(0, { pose: 'fist', hold: 'bread' }), E.x + 2.3, E.z + 0.9, -0.04)];
const H_folge = sign(['Französische', 'Revolution'], { w: 4.4, h: 2.0, post: 2.3, size: 0.66, col: '#f6efe0', accent: C.blue }, E.x, E.z + 1.9, 0.0);
const LY = 6.2;
const logoPts = P2.fromDrawing((g) => { D.rect(g, -0.1, 0, 0.2, LY - 1.5); D.ell(g, 0, LY, 1.7, 1.7); }, { w: 3.6, h: LY + 1.8, name: 'logo' });
const H_logo = piece(logoPts, (P) => { plain('#7a5a36')(P);
  P.layer((g) => { g.beginPath(); g.arc(0, LY, 1.7, 0, 7); g.fill(); }, '#f6efe0', { lip: 1, shadow: 1 });
  P.draw((g) => { if (!LOGO) return; g.save(); g.beginPath(); g.arc(0, LY, 1.56, 0, 7); g.clip(); g.translate(0, LY); g.scale(1, -1); g.drawImage(LOGO, -1.56, -1.56, 3.12, 3.12); g.restore(); }); },
  E.x, E.z - 1.8, 0.0, { res: 2.2 });
const H_bio = sign(['Link in der Bio'], { w: 5.4, h: 1.3, post: 0.3, size: 0.66, col: '#f6efe0', accent: C.red }, E.x - 0.2, E.z + 4.6, 0.0);

// ---------------------------------------------------------------- life
const life = createLife({ scene: H.scene, camera: H.camera, heroHeight: 3.8, seed: 34, wind: [0.4, 0.2] });
life.motes({ count: 40, colors: ['#f6eedc', '#e4dccb'], size: [0.03, 0.06], speed: [0.3, 0.8], height: [0.6, 4.0] });
life.cloudShadows({ count: 2, alpha: 0.07, speed: 0.4 });
const LIFE0 = new THREE.Vector3(B.x, 0, B.z + 1);
life.reset(LIFE0); H.onRestart(() => life.reset(LIFE0));

// ---------------------------------------------------------------- choreography
const LEAD = 0.12;
const FIRST = [...H_pHook, ...H_crowdHook, ...H_prisHook];
H.cue(0.05, () => {
  const ords = WORLD.map((h) => h.order), lo = Math.min(...ords), hi = Math.max(...ords);
  WORLD.forEach((h) => H.fold(h, true, 0.02 + ((hi - h.order) / Math.max(1e-6, hi - lo)) * 0.9 + h.jit));
  for (const h of FIRST) H.fold(h, true, 0.3);
});
// [handle, cue (film time, null = stands from the pre-roll), visible from, visible until]
const pre = (h, id, until = id) => [h, S0(id) - 0.6, S0(id), S1(until)];        // stands silently when the shot opens
const pop = (h, id, key, lead = LEAD, until = id) => [h, Math.max(S0(id) + 0.04, V(id, key, lead)), 0, S1(until)];   // pops on its word (paper sound), never before its own cut
const quiet = (e) => { e.quiet = true; return e; };                               // rises on its word without a paper sound
const STAGED = [
  // enno 05.12.: not everything pops. Figures and setting already stand at the cut; only what the voice newly brings in pops on its word.
  ...FIRST.map((h) => [h, null, 0, S1('hook')]), pop(H_sevenHook, 'hook', 'sieben'),
  ...H_pParis.map((h) => pre(h, 'paris')), pop(H_1789, 'paris', 'jahr'), pop(H_king, 'paris', 'koenig'),
  ...H_pBrot.map((h) => pre(h, 'brot')), pop(H_bread, 'brot', 'brot'), pop(H_tag, 'brot', 'teuer'),
  pop(H_bastSign, 'festung', 'bastille'), pop(H_8, 'festung', 'acht'),
  ...H_pMacht.map((h) => pre(h, 'macht')), pop(H_crown, 'macht', 'macht'),
  ...H_pMenge.map((h) => pre(h, 'menge')), pop(H_crowdMenge[0], 'menge', 'tausende'), quiet(pop(H_crowdMenge[1], 'menge', 'tausende', 0.0)), quiet(pop(H_crowdMenge[2], 'menge', 'tausende', -0.1)),
  ...H_pAber.map((h) => pre(h, 'aber')), pop(H_nope, 'aber', 'nicht'),
  ...H_pPulver.map((h) => pre(h, 'pulver')), pop(H_barrels[0], 'pulver', 'pulver'), quiet(pop(H_barrels[1], 'pulver', 'pulver', 0.02)), quiet(pop(H_barrels[2], 'pulver', 'pulver', -0.08)),
  ...H_pAuf.map((h) => pre(h, 'aufgabe')), ...H_crowdAuf.map((h) => pre(h, 'aufgabe')), pop(H_kom, 'aufgabe', 'kommandant'),
  ...H_pris.map((h) => pre(h, 'sieben')), pop(H_seven, 'sieben', 'sieben'), pop(H_coins[0], 'sieben', 'geld'), ...H_coins.slice(1).map((h, i) => quiet(pop(h, 'sieben', 'geld', 0.06 - i * 0.07))),
  quiet(pop(H_faelscher, 'sieben', 'gefaelscht')),
  ...H_pAbriss.map((h) => pre(h, 'abriss')), pop(H_stones[0], 'abriss', 'stein'), ...H_stones.slice(1).map((h, i) => quiet(pop(h, 'abriss', 'stein', -0.14 * (i + 1)))),
  ...H_pFeier.map((h) => pre(h, 'feiertag')), pop(H_14, 'feiertag', 'vierzehnte'), pop(H_fw[0], 'feiertag', 'feiertag'), ...H_fw.slice(1).map((h, i) => quiet(pop(h, 'feiertag', 'feiertag', -0.15 * (i + 1)))),
  ...(SC.frage ? [pre(H_pFrage, 'frage'), pop(H_frage, 'frage', 'du')] : []),   // the question is optional
  ...H_pZ.map((h) => [h, S0('cta') - 0.6, S0('cta'), S1('cta') + 1]), [H_folge, V('cta', 'franzoesische', LEAD), 0, S1('cta') + 1],
  [H_logo, V('cta', 'podcast', LEAD + 0.1), 0, S1('cta') + 1], [H_bio, V('cta', 'link', LEAD), 0, S1('cta') + 1],
];
for (const s of STAGED) s[0]._vis0 = Math.min(s[0]._vis0 ?? 1e9, s[2] || s[1] || 0);
const CUED = new Set();
for (const e of STAGED) { const [h, t] = e; if (t != null && !CUED.has(h)) { CUED.add(h); H.cue(t, () => {
  if (t < (h._vis0 ?? 0) - 0.3) { h.onStart = null; h.reset(1); }
  else if (e.quiet) { h.onStart = null; h.set(1, 0); }
  else H.fold(h, true);
}); } }
// "abgerissen": the four front towers fold down one after the other (the first with a paper sound)
const T_ABR = V('abriss', 'abgerissen', 0.05);
H.cue(T_ABR, () => { TF.forEach((h, i) => { if (i === 0) H.fold(h, false, 0); else { h.onStart = null; h.set(0, 0.1 * i); } }); });
const VIS = new Map(); for (const [h, t, a, b] of STAGED) { const from = a || t || 0; (VIS.get(h) || VIS.set(h, []).get(h)).push([from, b]); }
const lin = (a, b, t) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const ease = (x) => x * x * (3 - 2 * x);
const place = (h, dx = 0, dz = 0, dy = 0) => { h.group.position.set(h.base[0] + dx, dy + 0.02, h.base[1] + dz); };
const hop = (t, a, d = 0.42, hgt = 0.45) => (t > a && t < a + d ? Math.sin((t - a) / d * Math.PI) * hgt : 0);
const T_OPEN1 = V('hook', 'drinnen', 0.1), T_OPEN2 = V('aufgabe', 'stuermt', 0.1);
H.onStep((t, dt) => {
  for (const [h, spans] of VIS) h.group.visible = spans.some(([a, b]) => t >= a - 0.001 && t < b);
  for (const h of ALL) if (!VIS.has(h)) h.group.visible = false;   // pieces of a dropped scene
  // the gate: open in the hook from "drinnen", shut again from the next shot, open for good from "stuermt"
  const openK = t < S1('hook') ? ease(lin(T_OPEN1, T_OPEN1 + 0.7, t)) : ease(lin(T_OPEN2, T_OPEN2 + 0.8, t));
  for (const d of DOORS) d.group.rotation.y = d.side * 1.75 * openK;
  // hook: the fists shake; the crowd presses forward a little
  const shake = 0.05 * Math.max(0, Math.sin(t * 9));
  place(H_pHook[0], 0, 0, shake); place(H_pHook[1], 0, 0, 0.05 * Math.max(0, Math.sin(t * 9 + 1.3)));
  const pk = ease(lin(T_OPEN1 + 0.25, T_OPEN1 + 0.95, t)); H_prisHook.forEach((h, i) => place(h, 0, 1.45 * pk, 0.03 * Math.abs(Math.sin(t * 7 + i)) * pk));   // the prisoners step out into the gateway
  const hk = lin(S0('hook'), S1('hook'), t); H_crowdHook.forEach((h, i) => place(h, 0, -0.5 * hk, 0.04 * Math.abs(Math.sin(t * 6 + i))));
  // paris + aber + macht: angry fists
  for (const h of [...H_pParis, ...H_pMacht, ...H_pAber]) place(h, 0, 0, 0.04 * Math.max(0, Math.sin(t * 8 + h.base[0])));
  // menge: the crowd rows march toward the Bastille
  const mk = lin(V('menge', 'tausende', 0.1), S1('menge'), t);
  H_crowdMenge.forEach((h, i) => place(h, 0, 1.4 - 1.6 * mk, 0.05 * Math.abs(Math.sin(t * 7 + i * 1.7))));
  H_pMenge.forEach((h, i) => place(h, 0, -0.7 * lin(S0('menge'), S1('menge'), t), 0.05 * Math.abs(Math.sin(t * 7 + i))));
  // aufgabe: from "stuermt" the crowd moves into the gate
  const ak = ease(lin(T_OPEN2, S1('aufgabe') + 0.3, t));
  H_crowdAuf.forEach((h, i) => place(h, 0, -1.4 * ak, 0.05 * Math.abs(Math.sin(t * 7 + i * 1.3))));
  H_pAuf.forEach((h, i) => place(h, 0, -1.0 * ak, hop(t, V('aufgabe', 'auf', 0.05 + i * 0.1), 0.45, 0.3)));
  place(H_kom, 0, 0, 5.15);   // the window flap sits on the wall over the gate
  // pulver: the pointing hand bobs
  place(H_pPulver[0], 0, 0, 0.03 * Math.abs(Math.sin(t * 6)));
  // sieben: the fake coins bob
  H_coins.forEach((h, i) => place(h, 0, 0, 0.06 * Math.sin(t * 3 + i)));
  // abriss: each stone flies from its tower top onto the pile in front of the moat
  H_stones.forEach((h, k) => {
    const t0 = V('abriss', 'stein', LEAD - (k ? 0.14 * k : 0)), u = lin(t0, t0 + 0.75, t);
    const fx = h.from - (h.base[0] - B.x), fz = -5.6 - (h.base[1] - B.z);
    const y = 10.6 * (1 - u * u) + 1.6 * Math.sin(Math.PI * u);
    place(h, fx * (1 - u), fz * (1 - u), Math.max(0, y));
  });
  H_pAbriss.forEach((h, i) => place(h, 0, 0, hop(t, V('abriss', 'abgerissen', 0.05 + i * 0.12), 0.45, 0.32)));
  // feiertag: the people hop on "Nationalfeiertag", the fireworks drift up a little
  H_pFeier.forEach((h, i) => place(h, 0, 0, hop(t, V('feiertag', 'feiertag', 0.0 + i * 0.1), 0.45, 0.3)));
  H_fw.forEach((h, i) => place(h, 0, 0, 0.6 * lin(V('feiertag', 'feiertag', 0.1 * i), S1('feiertag'), t)));
  // the "?" bobs; the frage fist shakes
  place(H_frage, 0, 0, 0.1 * Math.sin(t * 2.4)); place(H_pFrage, 0, 0, 0.05 * Math.max(0, Math.sin(t * 9)));
  // cta: the left person hops on "Revolution"
  place(H_pZ[0], 0, 0, hop(t, V('cta', 'revolution', 0.05), 0.45, 0.35));
  life.update(dt, LIFE_AT.current);
});

// ---------------------------------------------------------------- the camera: one framing per sentence, hard cuts
// [scene id, target, azim (rad), pitch, dist at the start, dist at the end, mood]
const SHOTS = [
  ['hook',     [B.x + 0.0, 2.9, B.z - 2.6], 0.0, 13, 23.0, 21.5, 'day'],
  ['paris',    [P.x + 0.0, 2.6, P.z + 0.4], 0.03, 16, 22.0, 21.0, 'day'],
  ['brot',     [P.x + 0.0, 1.9, P.z + 1.0], -0.03, 18, 20.5, 19.5, 'day'],
  ['festung',  [B.x + 0.0, 5.6, B.z - 6.0], 0.0, 22, 43.0, 41.0, 'day'],
  ['macht',    [B.x + 0.0, 4.6, B.z - 2.4], 0.0, 10, 27.0, 25.5, 'day'],
  ['menge',    [B.x + 0.0, 3.0, B.z - 1.0], 0.03, 20, 27.0, 25.5, 'day'],
  ['aber',     [B.x + 0.0, 2.2, B.z + 0.6], -0.03, 16, 18.0, 17.0, 'day'],
  ['pulver',   [I.x - 5.7, 1.2, I.z - 2.0], 0.0, 15, 19.0, 18.0, 'day'],
  ['aufgabe',  [B.x + 0.0, 3.9, B.z - 2.6], 0.0, 15, 25.0, 23.5, 'golden'],
  ['sieben',   [SX + 0.0, 2.0, I.z - 1.2], 0.0, 15, 21.5, 20.5, 'day'],
  ['abriss',   [B.x + 0.6, 4.4, B.z - 3.4], 0.0, 15, 36.0, 34.0, 'day'],
  ['feiertag', [F.x + 0.0, 3.9, F.z - 1.4], 0.0, 13, 25.0, 23.5, 'nightw'],
  ['frage',    [P.x + 0.1, 1.6, P.z + 1.8], 0.04, 20, 17.0, 16.0, 'day'],
  ['cta',      [E.x - 0.1, 2.2, E.z + 0.8], 0.0, 24, 24.0, 23.0, 'day'],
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
window.__NAMED = { H_pHook, H_crowdHook, H_prisHook, H_sevenHook, H_pParis, H_1789, H_king, H_pBrot, H_bread, H_tag, H_bastSign, H_8, H_pMacht, H_crown,
  H_pMenge, H_crowdMenge, H_pAber, H_nope, H_pPulver, H_barrels, H_pAuf, H_crowdAuf, H_kom, H_pris, H_seven, H_coins, H_faelscher, H_pAbriss, H_stones,
  H_pFeier, H_14, H_fw, H_pFrage, H_frage, H_pZ, H_folge, H_logo, H_bio };
window.__CAM3 = H.camera; window.__THREE = THREE;
window.__cam = cam; window.__TL = TL; window.__SHOT = SHOT;
