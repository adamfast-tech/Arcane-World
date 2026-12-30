// Valdrune : relief, régions, rivière, chemins, lieux et végétation. Tout est recalculé à l'identique à chaque chargement.
import { clamp, mix, lisse, bruit, fbm, crete, hache, hasard, hex, TAU } from './socle.js';
export const PAS = 2, N = 769, DEMI = 768;
export const REGIONS = {
  aube:   { nom: 'Prairies de l’Aube', sous: 'Le vent y sent encore la moisson', c: [0, 40], r: 0, niv: 1 },
  bois:   { nom: 'Bois des Lucioles', sous: 'Les arbres se souviennent de tout', c: [-440, -50], r: 235, niv: 2 },
  ambre:  { nom: 'Collines d’Ambre', sous: 'Terres des clans orcs', c: [455, 95], r: 230, niv: 4 },
  marais: { nom: 'Marais Murmurants', sous: 'N’écoute pas ce qu’ils disent', c: [-75, 475], r: 205, niv: 6 },
  pics:   { nom: 'Pics Gelés', sous: 'Le clan qui ferme', c: [-15, -510], r: 230, niv: 8 },
  coeur:  { nom: 'Cœur du Surge', sous: 'Là où le temps s’est brisé', c: [500, -430], r: 185, niv: 11 },
};
export const RID = ['aube', 'bois', 'ambre', 'marais', 'pics', 'coeur'];
export const VILLAGE = { x: -10, z: 50, r: 74, h: 9.5, nom: 'Havre-Aube', sous: 'La citadelle-refuge' };
// type, région, x, z, rayon aplani
export const SITES = [
  ['porte', 'aube', -72, 20, 9, 'Porte de Havre-Aube'],
  ['captifs', 'aube', 142, -48, 17, 'Pré des Chandelles'], ['nexus', 'aube', -150, 118, 18, 'Champ du Moulin'], ['lanterne', 'aube', -88, -128, 16, 'Lanterne du Vieux Mur'],
  ['porte', 'bois', -262, 2, 10, 'Orée des Lucioles'], ['nexus', 'bois', -400, -178, 19, 'La Clairière brisée'], ['nexus', 'bois', -520, 56, 19, 'La Source flétrie'], ['captifs', 'bois', -378, 96, 17, 'Les Ronces'], ['lanterne', 'bois', -470, -62, 17, 'Le Pont des Ruines'], ['boss', 'bois', -618, -128, 34, 'Le Cœur de la Forêt', 'sylvarche'],
  ['porte', 'ambre', 252, 78, 10, 'Porte des Steppes'], ['nexus', 'ambre', 380, 200, 19, 'Le Puits d’ambre'], ['captifs', 'ambre', 492, 6, 17, 'Le Camp des pillards'], ['nexus', 'ambre', 560, 188, 19, 'La Crête aux totems'], ['lanterne', 'ambre', 372, -8, 17, 'La Caravane perdue'], ['boss', 'ambre', 632, 78, 34, 'L’Arène de Gharok', 'gharok'],
  ['porte', 'marais', -76, 282, 10, 'Porte des Brumes'], ['captifs', 'marais', -196, 396, 17, 'Le Hameau noyé'], ['nexus', 'marais', 62, 452, 19, 'La Mare aux os'], ['lanterne', 'marais', -92, 462, 17, 'La Lanterne qui pleure'], ['nexus', 'marais', -236, 548, 19, 'Le Cimetière penché'], ['boss', 'marais', -48, 612, 34, 'Le Nid de l’Hydre', 'hydre'],
  ['porte', 'pics', -22, -262, 10, 'Porte du Givre'], ['nexus', 'pics', -164, -416, 19, 'La Forge éteinte'], ['lanterne', 'pics', 74, -398, 17, 'Le Col des vents'], ['captifs', 'pics', 142, -528, 17, 'La Mine scellée'], ['nexus', 'pics', -110, -566, 19, 'Le Lac figé'], ['boss', 'pics', 14, -652, 34, 'Le Seuil du Colosse', 'colosse'],
  ['porte', 'coeur', 438, -262, 10, 'Dernière Porte'], ['boss', 'coeur', 548, -500, 38, 'La Tour du Croissant', 'morvaen'],
  ['faille', 'aube', -38, 142, 12, 'La Faille d’Écho'],
].map((s, i) => ({ id: i, type: s[0], region: s[1], x: s[2], z: s[3], r: s[4], nom: s[5], boss: s[6], h: 0 }));
const V = [VILLAGE.x, VILLAGE.z];
const ROUTES = [
  [V, [-72, 30], [-140, 26], [-200, 8], [-262, 2], [-330, -8], [-400, -40], [-470, -62], [-540, -90], [-618, -128]], [[-140, 26], [-152, 70], [-150, 118]], [[-400, -40], [-405, -110], [-400, -178]], [[-330, -8], [-352, 46], [-378, 96], [-450, 90], [-520, 56]],
  [V, [44, 50], [96, 50], [160, 62], [252, 78], [330, 82], [420, 100], [520, 96], [632, 78]], [[96, 50], [120, 6], [142, -48]], [[330, 82], [352, 140], [380, 200], [470, 214], [560, 188]], [[330, 82], [360, 36], [372, -8], [430, -8], [492, 6]], [[372, -8], [392, -100], [418, -180], [438, -262], [478, -350], [520, -430], [548, -500]],
  [V, [-14, 112], [-42, 180], [-76, 282], [-84, 370], [-92, 462], [-70, 540], [-48, 612]], [[-84, 370], [-140, 390], [-196, 396], [-226, 470], [-236, 548]], [[-92, 462], [-20, 448], [62, 452]],
  [V, [-16, -20], [-40, -90], [-34, -180], [-22, -262], [6, -330], [-10, -420], [-30, -500], [-6, -580], [14, -652]], [[-40, -90], [-66, -118], [-88, -128]], [[6, -330], [44, -372], [74, -398], [110, -460], [142, -528]], [[-10, -420], [-90, -420], [-164, -416]], [[-30, -500], [-70, -540], [-110, -566]],
];
const RIVIERE = [[46, -390], [70, -330], [96, -250], [104, -170], [84, -90], [70, -20], [70, 50], [74, 120], [96, 200], [80, 290], [30, 350], [10, 410], [60, 520], [90, 620], [120, 790]];

function courbe(pts, pas) { // Catmull-Rom échantillonné
  const o = []; for (let i = 0; i < pts.length - 1; i++) { const a = pts[i - 1] || pts[i], b = pts[i], c = pts[i + 1], d = pts[i + 2] || c, L = Math.hypot(c[0] - b[0], c[1] - b[1]), n = Math.max(1, L / pas | 0); for (let k = 0; k < n; k++) { const t = k / n, t2 = t * t, t3 = t2 * t; o.push([0, 1].map(q => .5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t3))); } } o.push(pts[pts.length - 1].slice()); return o;
}
export const H = new Float32Array(N * N), teinte = new Uint8Array(N * N * 4), sol = new Uint8Array(N * N * 4), normales = new Uint8Array(N * N * 4), regionDe = new Uint8Array(N * N);
export const routes = [], riviere = courbe(RIVIERE, 6);
const poids = new Float32Array(6);
function regions(x, z) { // poids de chaque région en un point
  const wx = x + 46 * fbm(x * .006, z * .006, 3, 71), wz = z + 46 * fbm(x * .006, z * .006, 3, 81); let s = 0;
  for (let i = 1; i < 6; i++) { const R = REGIONS[RID[i]], d = Math.hypot(wx - R.c[0], wz - R.c[1]); s += poids[i] = lisse(R.r + 62, R.r - 38, d); } if (s > 1) { for (let i = 1; i < 6; i++) poids[i] /= s; s = 1; } poids[0] = 1 - s; return poids;
}
const terrasse = (h, p) => { const q = h / p, f = q - Math.floor(q); return (Math.floor(q) + lisse(.7, .98, f)) * p + f * p * .12; };
function brut(x, z, w) {
  const g = fbm(x * .0055, z * .0055, 5, 1), d = fbm(x * .021, z * .021, 3, 9); let h = 0;
  if (w[0] > 0) { let a = 11 + g * 17 + d * 2.2; a = mix(a, terrasse(a, 7.5), lisse(-.05, .22, bruit(x * .009, z * .009, 33))); h += w[0] * Math.max(a, 4.2 + d); }
  if (w[1] > 0) { let a = 15 + g * 25 + d * 3.4; a = mix(a, terrasse(a, 9), lisse(-.1, .2, bruit(x * .011, z * .011, 35)) * .9); h += w[1] * Math.max(a, 4 + d); }
  if (w[2] > 0) { let a = 23 + g * 40 + d * 3; a = mix(a, terrasse(a, 12), lisse(-.35, .1, bruit(x * .008, z * .008, 37))); h += w[2] * Math.max(a, 6 + d); }
  if (w[3] > 0) h += w[3] * (.9 + g * 3.4 + d * 2.6 + fbm(x * .06, z * .06, 2, 14) * 1.1);
  if (w[4] > 0) h += w[4] * (26 + crete(x * .0062, z * .0062, 5, 3) * 96 + d * 5);
  if (w[5] > 0) { let a = 26 + crete(x * .009, z * .009, 4, 6) * 40 + d * 4; h += w[5] * mix(a, terrasse(a, 8), .7); }
  return h;
}
const ALLEES = [[-10, 50, 23, 22], [-10, 50, -41, 27], [-10, 50, 23, 81], [-10, 50, -40, 78]];
function allees(x, z) { let m = 99; for (const [a, b, c, d] of ALLEES) { const u = c - a, v = d - b, t = clamp(((x - a) * u + (z - b) * v) / (u * u + v * v)); m = Math.min(m, Math.hypot(x - a - u * t, z - b - v * t)); } return m; }
export function genere(avance = () => {}) {
  const DR = new Float32Array(N * N).fill(99), HR = new Float32Array(N * N), DV = new Float32Array(N * N).fill(999), P = new Float32Array(N * N * 6);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const x = i * PAS - DEMI, z = j * PAS - DEMI, k = j * N + i, w = regions(x, z); let h = brut(x, z, w), m = 0; for (let q = 0; q < 6; q++) { P[k * 6 + q] = w[q]; if (w[q] > w[m]) m = q; } regionDe[k] = m;
    // bord du continent : montagnes au nord, mer ailleurs
    const bord = Math.hypot(x * .97, z * .97) + 60 * fbm(x * .008, z * .008, 3, 55), cote = lisse(745, 655, bord); h = mix(-14, h, cote) + (z < -560 ? lisse(-600, -740, z) * lisse(330, 220, Math.abs(x)) * 90 * crete(x * .01, z * .01, 3, 8) : 0); H[k] = h;
  }
  // rivière : lit creusé au niveau 0
  for (let n = 0; n < riviere.length; n++) { const [x, z] = riviere[n], t = n / riviere.length, l = 7.5 + 3.5 * Math.sin(n * .13) + (z > 330 ? 7 : 0) + (n < 6 ? 16 - n * 2 : 0); pose(x, z, 64, (k, d) => { d -= l; if (d < DV[k]) DV[k] = d; }); }
  for (let k = 0; k < N * N; k++) { const d = DV[k]; if (d > 60) continue; const h = H[k]; H[k] = d < 0 ? mix(-2.6, -.5, clamp(1 + d / 6)) : Math.min(h, mix(-.4 + d * .55, h, lisse(3, 52, d)) + (d > 6 ? 0 : 0)); }
  // aplats des lieux
  VILLAGE.h = 9.5; aplat(VILLAGE.x, VILLAGE.z, VILLAGE.r, 46, VILLAGE.h, DV);
  for (const s of SITES) { let h = 0, n = 0; pose(s.x, s.z, s.r, k => { h += H[k]; n++; }); h = Math.max(h / n, s.region === 'marais' ? 1.7 : s.region === 'coeur' ? 21 : 5); if (s.type === 'porte' && s.region === 'aube') h = VILLAGE.h; s.h = h; aplat(s.x, s.z, s.r, s.type === 'boss' ? 34 : 24, h, null); }
  // chemins
  for (const r of ROUTES) {
    const c = courbe(r, 2.5); for (let i = 3; i < c.length - 3; i++) { const a = Math.sin(Math.PI * i / c.length) * 5; c[i][0] += a * bruit(c[i][0] * .03, c[i][1] * .03, 91); c[i][1] += a * bruit(c[i][0] * .03, c[i][1] * .03, 92); }
    let p = c.map(q => Math.max(ech(H, q[0], q[1]), 1.5)); for (let e = 0; e < 60; e++) { const o = p.slice(); for (let i = 1; i < p.length - 1; i++) o[i] = (p[i - 1] + p[i] * 2 + p[i + 1]) / 4; p = o; } routes.push(c);
    // passage du pont : tablier plat au-dessus du lit
    c.forEach((q, i) => pose(q[0], q[1], 15, (k, d) => { if (d < DR[k]) { DR[k] = d; HR[k] = p[i]; } }));
  }
  for (let k = 0; k < N * N; k++) if (DR[k] < 15 && DV[k] > 6) H[k] = mix(H[k], HR[k], lisse(14, 4.2, DR[k]) * lisse(6, 16, DV[k]));
  avance(.4);
  for (const s of SITES) aplat(s.x, s.z, s.r * .8, 8, s.h, null); aplat(VILLAGE.x, VILLAGE.z, VILLAGE.r * .92, 10, VILLAGE.h, DV);
  // adoucir une fois, puis couleurs, sol, normales
  const T = H.slice(); for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) { const k = j * N + i; H[k] = (T[k] * 4 + T[k - 1] + T[k + 1] + T[k - N] + T[k + N]) / 8; }
  const C = { aube: [0x74a044, 0xa3b04e, 0x4f8a48], bois: [0x43854c, 0x6b9a48, 0x34735a], ambre: [0xc99538, 0xdcb352, 0xb27a34], marais: [0x76853f, 0x5d7350, 0x8d8a48], pics: [0x7fa57e, 0x9ab48c, 0x6a9490], coeur: [0x54406e, 0x6a4a86, 0x3f3458] }, CC = RID.map(r => C[r].map(hex));
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i, x = i * PAS - DEMI, z = j * PAS - DEMI, h = H[k], hx = (H[k + (i < N - 1 ? 1 : 0)] - H[k - (i > 0 ? 1 : 0)]) / (2 * PAS), hz = (H[k + (j < N - 1 ? N : 0)] - H[k - (j > 0 ? N : 0)]) / (2 * PAS), l = 1 / Math.hypot(hx, 1, hz), ny = l;
    let ao = 0, n = 0; for (const [a, b] of [[4, 0], [-4, 0], [0, 4], [0, -4], [3, 3], [-3, -3], [3, -3], [-3, 3]]) { const u = i + a, v = j + b; if (u >= 0 && v >= 0 && u < N && v < N) { ao += Math.max(0, H[v * N + u] - h); n++; } }
    normales[k * 4] = (-hx * l * .5 + .5) * 255; normales[k * 4 + 1] = (-hz * l * .5 + .5) * 255; normales[k * 4 + 2] = clamp(1 - ao / n * .085, .35, 1) * 255; normales[k * 4 + 3] = clamp(lisse(9, 0, DV[k]) + lisse(3, .3, h)) * 255;
    const a = lisse(-.35, .4, fbm(x * .018, z * .018, 3, 21)), b = lisse(.05, .5, fbm(x * .03, z * .03, 3, 24)); let r = 0, g = 0, bl = 0; for (let q = 0; q < 6; q++) { const w = P[k * 6 + q]; if (w > .002) { const c = CC[q]; for (let u = 0; u < 1; u++) { r += w * mix(mix(c[0][0], c[1][0], a), c[2][0], b); g += w * mix(mix(c[0][1], c[1][1], a), c[2][1], b); bl += w * mix(mix(c[0][2], c[1][2], a), c[2][2], b); } } }
    const dv = Math.hypot(x - VILLAGE.x, z - VILLAGE.z), nr = bruit(x * .16, z * .16, 5) * .9, rte = lisse(4.6, 2.4, DR[k] + nr), pav = Math.max(lisse(28, 20, dv + nr * 3), dv < 74 ? lisse(3.5, 2.3, allees(x, z) + nr) : 0), neige = clamp(P[k * 6 + 4] * lisse(-5, 5, h + 14 * fbm(x * .02, z * .02, 2, 66)) * 1.3), cor = P[k * 6 + 5], plage = lisse(2.4, .9, h) * (1 - P[k * 6 + 3] * .7);
    let sit = 0; for (const s of SITES) { const d = Math.hypot(x - s.x, z - s.z); if (d < s.r + 4) sit = Math.max(sit, lisse(s.r * .62, s.r * .4, d + nr * 2)); }
    teinte[k * 4] = r * 255; teinte[k * 4 + 1] = g * 255; teinte[k * 4 + 2] = bl * 255;
    sol[k * 4] = Math.max(rte, plage, sit * .9) * 255; sol[k * 4 + 1] = Math.max(pav, rte * lisse(74, 60, dv)) * 255; sol[k * 4 + 2] = neige * 255; sol[k * 4 + 3] = cor * 255;
    const dens = lisse(.72, .84, ny) * (1 - Math.max(rte, pav, plage, sit)) * (1 - neige) * mix(1, .35, cor) * lisse(.35, 1.2, h) * mix(.55, 1.15, lisse(-.4, .35, fbm(x * .035, z * .035, 2, 44))) * mix(1, .8, P[k * 6 + 3]); teinte[k * 4 + 3] = clamp(dens) * 235;
  }
  avance(.7);
}
function pose(x, z, r, f) { const i0 = Math.max(0, Math.ceil((x - r + DEMI) / PAS)), i1 = Math.min(N - 1, Math.floor((x + r + DEMI) / PAS)), j0 = Math.max(0, Math.ceil((z - r + DEMI) / PAS)), j1 = Math.min(N - 1, Math.floor((z + r + DEMI) / PAS)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const d = Math.hypot(i * PAS - DEMI - x, j * PAS - DEMI - z); if (d <= r) f(j * N + i, d); } }
function aplat(x, z, r, bord, h, DV) { pose(x, z, r + bord, (k, d) => { let t = lisse(r + bord, r, d); if (DV) t *= lisse(1, 15, DV[k]); H[k] = mix(H[k], h, t); }); }
function ech(T, x, z) { const u = clamp((x + DEMI) / PAS, 0, N - 1.001), v = clamp((z + DEMI) / PAS, 0, N - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * N + i; return (T[k] * (1 - a) + T[k + 1] * a) * (1 - b) + (T[k + N] * (1 - a) + T[k + N + 1] * a) * b; }
export const hauteur = (x, z) => ech(H, x, z);
export function normale(x, z, o = [0, 1, 0]) { const e = 1.4, a = hauteur(x - e, z) - hauteur(x + e, z), b = hauteur(x, z - e) - hauteur(x, z + e), l = Math.hypot(a, 2 * e, b); o[0] = a / l; o[1] = 2 * e / l; o[2] = b / l; return o; }
export function region(x, z) { const i = clamp(Math.round((x + DEMI) / PAS), 0, N - 1), j = clamp(Math.round((z + DEMI) / PAS), 0, N - 1); return RID[regionDe[j * N + i]]; }
export const lire = (T, x, z, c) => T[(clamp(Math.round((z + DEMI) / PAS), 0, N - 1) * N + clamp(Math.round((x + DEMI) / PAS), 0, N - 1)) * 4 + c] / 255;
export const auVillage = (x, z, m = 0) => Math.hypot(x - VILLAGE.x, z - VILLAGE.z) < VILLAGE.r + m;

// ---------- obstacles et surfaces portantes ----------
const CASE = 8, grille = new Map(), cle = (i, j) => i * 4096 + j; export const obstacles = [];
function range(o, x0, z0, x1, z1) { obstacles.push(o); for (let i = Math.floor(x0 / CASE); i <= Math.floor(x1 / CASE); i++) for (let j = Math.floor(z0 / CASE); j <= Math.floor(z1 / CASE); j++) { const c = cle(i + 200, j + 200); let t = grille.get(c); if (!t) grille.set(c, t = []); t.push(o); } return o; }
export function cercle(x, z, r, haut = 99, bas = -99) { return range({ t: 0, x, z, r, haut, bas, on: true }, x - r, z - r, x + r, z + r); }
/** Boîte tournée. haut : dessus. mur=false : on peut seulement marcher dessus. pente : [bas à -d, haut à +d] ; toit : faîte en plus. */
export function boite(x, z, l, p, a, haut, opt = {}) { const c = Math.abs(Math.cos(a)), s = Math.abs(Math.sin(a)), ex = l * c + p * s, ez = l * s + p * c; return range({ t: 1, x, z, l, p, ca: Math.cos(a), sa: Math.sin(a), haut, bas: opt.bas ?? -99, mur: opt.mur !== false, toit: opt.toit || 0, pente: opt.pente || 0, on: true }, x - ex, z - ez, x + ex, z + ez); }
const autour = (x, z) => grille.get(cle(Math.floor(x / CASE) + 200, Math.floor(z / CASE) + 200));
function dessus(o, lx, lz) { return o.haut + (o.toit ? o.toit * (1 - Math.min(1, Math.abs(lz) / o.p)) : 0) + (o.pente ? o.pente * clamp(lx / o.l * .5 + .5) : 0); }
/** Hauteur où se poser à (x,z) quand on est à la hauteur y. */
export function appui(x, z, y, marche = .55) { let h = hauteur(x, z); const t = autour(x, z); if (t) for (const o of t) if (o.on) { if (o.t === 0) { if (o.haut < 90 && Math.hypot(x - o.x, z - o.z) < o.r && y + marche >= o.haut && o.haut > h) h = o.haut; continue; } const dx = x - o.x, dz = z - o.z, lx = dx * o.ca - dz * o.sa, lz = dx * o.sa + dz * o.ca; if (Math.abs(lx) < o.l + .1 && Math.abs(lz) < o.p + .1) { const d = dessus(o, lx, lz); if (y + marche >= d && d > h) h = d; } } return h; }
/** Repousse un cercle hors des obstacles. */
export function repousse(p, r, haut = 1.6) {
  let touche = false; const vus = []; for (let a = -1; a <= 1; a += 2) for (let b = -1; b <= 1; b += 2) { const t = autour(p.x + a * r, p.z + b * r); if (!t) continue;
    for (const o of t) { if (!o.on || vus.includes(o)) continue; vus.push(o);
      if (o.t === 0) { if (p.y > o.haut - .5 || p.y + haut < o.bas) continue; const dx = p.x - o.x, dz = p.z - o.z, d = Math.hypot(dx, dz), m = r + o.r; if (d < m) { const k = d > 1e-3 ? (m - d) / d : 1; p.x += dx * k; p.z += dz * k; touche = true; } }
      else if (o.mur) { const dx = p.x - o.x, dz = p.z - o.z; let lx = dx * o.ca - dz * o.sa, lz = dx * o.sa + dz * o.ca; if (p.y > dessus(o, lx, lz) - .55 || p.y + haut < o.bas) continue; const ex = o.l + r - Math.abs(lx), ez = o.p + r - Math.abs(lz); if (ex > 0 && ez > 0) { if (ex < ez) lx += Math.sign(lx || 1) * ex; else lz += Math.sign(lz || 1) * ez; p.x = o.x + lx * o.ca + lz * o.sa; p.z = o.z - lx * o.sa + lz * o.ca; touche = true; } } } }
  return touche;
}

/** Vrai si le point est dans le sol ou dans un volume plein (pour la caméra). */
export function dedans(x, y, z) { if (y < hauteur(x, z) + .3) return true; const t = autour(x, z); if (t) for (const o of t) { if (!o.on || o.haut > 90 && o.t === 0 && o.r < 1.4) continue; if (y < o.bas) continue; if (o.t === 0) { if (y < o.haut && Math.hypot(x - o.x, z - o.z) < o.r + .2) return true; } else if (o.mur) { const dx = x - o.x, dz = z - o.z, lx = dx * o.ca - dz * o.sa, lz = dx * o.sa + dz * o.ca; if (Math.abs(lx) < o.l + .25 && Math.abs(lz) < o.p + .25 && y < dessus(o, lx, lz) + .25) return true; } } return false; }

// ---------- végétation et rochers ----------
/** Renvoie des listes {type: [x,y,z,échelle,rotation,teinte…]} */
export function seme() {
  const L = {}, met = (t, x, z, e, c, dy = 0) => { (L[t] = L[t] || []).push([x, hauteur(x, z) + dy, z, e, hache(x * 10 | 0, z * 10 | 0, 3) * TAU, c]); };
  const libre = (x, z, m) => { if (auVillage(x, z, 3 + m)) return false; if (lire(sol, x, z, 0) > .15 || lire(sol, x + m, z, 0) > .3 || lire(sol, x - m, z, 0) > .3 || lire(sol, x, z + m, 0) > .3 || lire(sol, x, z - m, 0) > .3) return false; for (const s of SITES) if (Math.hypot(x - s.x, z - s.z) < s.r + 2 + m) return false; return true; };
  const g = 11; for (let i = -70; i < 70; i++) for (let j = -70; j < 70; j++) {
    const a = hache(i, j, 11), b = hache(i, j, 12), c = hache(i, j, 13), d = hache(i, j, 14), x = (i + a) * g, z = (j + b) * g; if (Math.abs(x) > 750 || Math.abs(z) > 750) continue; const h = hauteur(x, z), n = normale(x, z), R = region(x, z), bq = fbm(x * .012, z * .012, 3, 61);
    if (h < .4 && R !== 'marais') continue; if (h < -.4) continue; if (n[1] < .68) { if (n[1] > .4 && c < .25 && libre(x, z, 1)) met('rocher1', x, z, .8 + d * 1.3, 0, -.5); continue; } if (!libre(x, z, 1.6)) continue;
    if (R === 'aube') { if (c < (bq > .1 ? .42 : .05)) met('chene', x, z, .85 + d * .5, d < .12 ? 3 : d < .2 ? 2 : bq > .25 ? 1 : 0); else if (c < .5) met('buisson', x, z, .7 + d * .7, d < .3 ? 1 : 0); else if (c < .53) met('rocher' + (d * 3 | 0), x, z, .5 + d, 0, -.15); else if (c > .985) met('souche', x, z, .8 + d * .5, 0); else if (c > .955 && bq < 0) met('peuplier', x, z, .9 + d * .4, 0); }
    else if (R === 'bois') { if (hache(i >> 1, j >> 1, 19) < .5 && !(i & 1) && !(j & 1) && c < .85) { if (libre(x, z, 4.5)) met('geant', x, z, .85 + d * .45, d < .3 ? 1 : 0); } else if (c < .34) met('chene', x, z, .9 + d * .6, d < .16 ? 4 : 1); else if (c < .45) met('fougere', x, z, .9 + d * .9, 0); else if (c < .53) met(d < .5 ? 'champi0' : 'champi1', x, z, .45 + d * .9, 0); else if (c < .56) met('souche', x, z, .9 + d * .8, 0); else if (c < .6) met('rocher' + (d * 3 | 0), x, z, .6 + d, 0, -.2); else if (c < .72) met('buisson', x, z, .8 + d * .6, 1); }
    else if (R === 'ambre') { if (c < (bq > .12 ? .24 : .035)) met('chene', x, z, .8 + d * .45, d < .5 ? 5 : 6); else if (c < .1) met('rocher' + (d * 3 | 0), x, z, .6 + d * 1.4, 0, -.25); else if (c < .17) met('buisson', x, z, .6 + d * .6, 5); else if (c > .985) met('peuplier', x, z, .9 + d * .3, 5); }
    else if (R === 'marais') { if (c < .17) met('mort', x, z, .8 + d * .7, 0); else if (c < .27) met('saule', x, z, .8 + d * .5, 0); else if (c < .34) met(d < .3 ? 'champi0' : 'champi1', x, z, .3 + d * .5, 0); else if (c < .5) met('fougere', x, z, .8 + d * .8, 2); else if (c < .53) met('souche', x, z, .8 + d * .8, 0); else if (c < .56) met('rocher2', x, z, .8 + d, 0, -.2); }
    else if (R === 'pics') { const p = lisse(95, 45, h); if (c < .42 * p * (bq > -.15 ? 1 : .35)) met('pin', x, z, .8 + d * .75, h > 30 ? 1 : 0); else if (c < .5) met('rocher' + (d * 3 | 0), x, z, .7 + d * 1.5, 1, -.25); }
    else { if (c < .1) met('mort', x, z, .8 + d * .8, 1); else if (c < .2) met('cristal', x, z, .5 + d * 1.5, 0, -.2); else if (c < .3) met('rocher' + (d * 3 | 0), x, z, .8 + d * 1.5, 2, -.25); else if (c < .325) met('colonne', x, z, .9 + d * .4, 0, -.2); }
  }
  // falaises le long de la rivière, au bord des chemins
  for (let i = 0; i < riviere.length; i += 7) for (const s of [1, -1]) { const p = riviere[i], q = riviere[Math.min(i + 1, riviere.length - 1)], a = Math.atan2(q[0] - p[0], q[1] - p[1]), x = p[0] + Math.cos(a) * 19 * s, z = p[1] - Math.sin(a) * 19 * s; if (hache(i, s, 5) < .45 && z < 330 && libre(x, z, 4) && Math.abs(z - 50) > 26) met('rocher1', x, z, .8 + hache(i, s, 6) * .8, 0, -.4); }
  const ray = { chene: .42, geant: 2.1, pin: .36, mort: .4, saule: .45, peuplier: .3, rocher0: .95, rocher1: 1.35, rocher2: .7, champi0: .38, champi1: .38, cristal: .7, colonne: .6, souche: .45 }, hr = { rocher0: 1.1, rocher2: .7, souche: .6 };
  for (const t in L) if (ray[t]) for (const o of L[t]) { const r = ray[t] * o[3]; if (r > .22) cercle(o[0], o[2], r, hr[t] ? o[1] + hr[t] * o[3] : 99); }
  return L;
}
