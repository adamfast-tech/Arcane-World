// La Faille d'Écho : étages sans fin dans les arènes de Valdrune. Les Échos trouvés là s'effacent à la sortie, les éclats se mettent en sûreté si l'on sort à temps.
import { J, S, sauve, apres } from './etat.js';
import { clamp, alea, choix, TAU } from './socle.js';
import { hauteur, REGIONS, SITES, appui } from './monde.js';
import { ciel } from './rendu.js';
import * as F from './effets.js';
import { nait, naitGardien, videEnnemis, piocheType, GARDIENS } from './ennemis.js';
import { soigne, blesse, aire } from './combat.js';
import { calcule } from './echos.js';
import { lieux, choisirEcho, musiqueLieu, GARD } from './evenements.js';
import { son, musique } from './son.js';
export const LIEU = SITES.find(s => s.type === 'faille');
const ANOMALIES = {
  foule: { n: 'La foule', t: 'Ils sont bien plus nombreux, et plus fragiles.' }, geants: { n: 'Les géants', t: 'Peu d’ennemis. Tous énormes.' }, orage: { n: 'L’orage', t: 'La foudre te cherche. Elle frappe aussi tes ennemis.' },
  surge: { n: 'Le Surge', t: 'Tes pouvoirs reviennent deux fois plus vite.' }, sang: { n: 'Le sang', t: 'Chaque proie te soigne. Leurs coups font plus mal.' }, braise: { n: 'Les braises', t: 'Chaque proie explose en mourant.' },
};
let UI; const f = () => J.faille, prime = n => 5 + n * 4;
export function initFaille(ui) { UI = ui; }
function voile(x, y, z, yaw, k, ec) { const c = F.ecoles[ec]; for (let i = 0; i < 2; i++) { const r = Math.sqrt(Math.random()) * 2.1 * k, q = alea(TAU), u = Math.cos(q) * r; F.part({ x: x + Math.cos(yaw) * u, y: y + 2.7 * k + Math.sin(q) * r * 1.25, z: z - Math.sin(yaw) * u, r: 1.2 * k, r1: .3, vie: .7, cel: Math.random() < .5 ? F.F.halo : F.F.etoile, c: c.c2, c1: c.c, add: 1, a: .5, vr: 2 }); } }
/** Étage n : lieu, anomalie, vagues. */
export function etage(n) {
  const q = f(), h = J.h, L = choix(lieux.filter(l => l.s.type === 'boss' && l !== q.L)), garde = n % 5 === 0; q.L = L; q.n = n; q.phase = 'entre'; q.t = 0; q.garde = garde; q.vague = 0; q.vagues = garde ? 1 : Math.min(4, 2 + (n > 3) + (n > 9)); q.troupe = []; q.anomalie = q.veut || (garde || n < 2 ? null : choix(Object.keys(ANOMALIES).filter(k => k !== q.anomalie))); q.niv = Math.max(1, S.niv * .85 + (n - 1) * 1.1 - .5); q.eclair = 3;
  UI.fondu(() => {
    videEnnemis(); J.nettoie(); J.proj.forEach(p => p.t = 99); q.rond?.fin(.1); q.portes = null; const s = L.s, a = s.entree; J.evt = q.evt = { s: { type: 'faille', region: s.region, nom: LIEU.nom }, faille: 1, etat: 'actif' }; J.mur = { x: s.x, z: s.z, r: s.r - 1 }; q.rond = F.zone({ x: s.x, z: s.z, r: s.r - 1, mode: F.DEC.abri, c: F.ecoles[garde ? 'sang' : 'arcane'].c, a: .9, nait: .6 });
    h.x = s.x + Math.sin(a) * (garde ? 19 : 3); h.z = s.z + Math.cos(a) * (garde ? 19 : 3); h.y = hauteur(h.x, h.z); h.vx = h.vz = h.vy = 0; h.sol = true; h.yaw = a + Math.PI; J.replace(h.yaw); ciel.bossC = [[.55, .22, .75], [.85, .30, .35], [.25, .45, .85], [.80, .50, .20], [.30, .70, .50]][n % 5]; J.ombreBoss = 1; q.phase = 'jeu'; q.t = 0; h.intouchable = 1.2; F.colonne(h.x, h.y, h.z, 'arcane', 1.6, 24, 1); son('portal', { v: .8 }); J.combat = 2;
    if (garde) gardien(n); else { const A = ANOMALIES[q.anomalie]; UI.annonce(`Étage ${n}` + (A ? ` · ${A.n}` : ''), A ? A.t : 'Reste en vie'); musique(choix(['combat_1', 'combat_2', 'combat_3'])); }
  });
}
function gardien(n) {
  const q = f(), s = q.L.s, id = choix(Object.values(GARD).filter(k => k !== q.dernier && (n >= 10 || k !== 'morvaen'))), G = GARDIENS[id]; q.dernier = id; const e = naitGardien(id, s.x, s.z), k = Math.max(.35, (1.2 + .56 * (q.niv - 1)) / (1.2 + .56 * (G.niv - 1))) * (n > 5 ? 1 : .8); e.pv = e.pvM = Math.round(e.pvM * k); e.posture = e.postureM = e.pvM * .16; e.deg *= Math.max(.45, (1.3 + .37 * (q.niv - 1)) / (1.3 + .37 * (G.niv - 1))); e.yaw = s.entree; e.cd = 3.2; UI.titreBoss(G.nom, `Étage ${n}`); UI.boss(e); musique(n % 10 ? 'boss' : 'boss_2'); son(G.cri, { v: 1 }); F.secoue(.8);
}
function vague() {
  const q = f(), s = q.L.s, an = q.anomalie, der = ++q.vague === q.vagues; let n = Math.min(13, 4 + q.n * .7 + q.vague); if (an === 'foule') n = Math.min(20, n * 1.7); if (an === 'geants') n = Math.max(2, n * .35); n = Math.round(n * (J.foule || 1)); const regs = Object.keys(REGIONS).filter(r => r !== 'village'), reg = q.n > 6 && q.vague % 2 ? choix(regs) : s.region, el = an === 'geants' ? n : der && q.n > 2 ? 1 + (q.n > 11) : 0;
  for (let i = 0; i < n; i++) apres(i * .11, () => { if (f() !== q || q.phase !== 'jeu') return; const a = alea(TAU), r = alea(8, s.r - 6), x = s.x + Math.sin(a) * r, z = s.z + Math.cos(a) * r, e = nait(piocheType(reg), x, z, { alerte: 1, groupe: 'faille', niv: an === 'foule' ? Math.max(1, q.niv * .7) : q.niv, elite: i < el ? 1 : 0 }); if (an === 'geants') { e.pv = e.pvM = Math.round(e.pvM * .45); e.posture = e.postureM = e.pvM * .2; } if (an === 'sang') e.deg *= 1.25; e.xp *= .6; const m = e.surMort; e.surMort = o => { m?.(o); if (an === 'sang') soigne(J.stats.pvM * .025, true); if (an === 'braise') { const { x, y, z } = e; F.zone({ x, z, r: 3.4, mode: F.DEC.cercle, vie: .55, c: F.ecoles.feu.c, p: 1, a: .8 }); apres(.5, () => { F.explosion(x, y, z, 3, 'feu'); son('choc_1', { x, z, v: .35 }); aire(x, y, z, 3.4, J.stats.deg * 1.6, { ec: 'feu', echo: 1, muet: 1, lance: 4 }); }); } }; q.troupe.push(e); });
  q.att = .8 + n * .11; if (q.vague > 1) son('rally_horn', { v: .35 });
}
function franchi() {
  const q = f(), h = J.h, s = q.L.s; q.phase = 'pause'; q.t = 0; q.butin += prime(q.n) * (q.garde ? 3 : 1); soigne(J.stats.pvM * .22); h.fioles = Math.min(J.stats.fioles, h.fioles + 1); J.proj.forEach(p => p.t = 99); F.voile([.7, .5, 1], .8); F.onde(h.x, h.y, h.z, 20, F.ecoles.arcane.c2, .8); son('victory', { v: .6 }); UI.evt({ t: `Étage ${q.n} franchi`, s: 'Descends encore, ou sors avec ton butin', p: 1 }); J.combat = 0;
  apres(.9, () => { if (f() === q) choisirEcho(`Étage ${q.n} franchi`, q.garde ? 2 : 0, true); }); const a = s.entree, c = Math.cos(a) * 6, d = Math.sin(a) * 6; q.portes = [{ x: s.x + c, z: s.z - d, ec: 'arcane', t: `Étage ${q.n + 1}`, f: () => etage(q.n + 1) }, { x: s.x - c, z: s.z + d, ec: 'lumiere', t: `Sortir avec ${q.butin} éclats`, f: () => sort(true) }].map(p => ({ ...p, y: hauteur(p.x, p.z), z0: F.zone({ x: p.x, z: p.z, r: 2.4, mode: F.DEC.rune, p: 1, c: F.ecoles[p.ec].c, vr: .7, nait: .4 }) }));
  if (q.n > (S.faille?.rec || 0)) S.faille = { rec: q.n }; sauve();
}
/** Quitte la Faille. vivant : tout le butin ; sinon la moitié. */
export function sort(vivant) {
  const q = f(); if (!q) return; const h = J.h, fait = q.phase === 'pause' ? q.n : q.n - 1, gain = Math.round(q.butin * (vivant ? 1 : .5)); const quitte = () => { q.rond?.fin(.1); q.portes?.forEach(p => p.z0.fin(.1)); J.faille = null; J.evt = null; J.mur = null; J.boss = null; J.ombreBoss = 0; UI.evt(null); UI.boss(null); videEnnemis(); J.nettoie(); J.proj.forEach(p => p.t = 99); S.echos = q.echos; calcule(); S.eclats += gain; const a = LIEU.entree; h.x = LIEU.x + Math.sin(a) * 8; h.z = LIEU.z + Math.cos(a) * 8; h.y = appui(h.x, h.z, 999); h.vx = h.vz = h.vy = 0; h.sol = true; h.yaw = a; h.pv = J.stats.pvM; h.fioles = J.stats.fioles; h.c.mort = 0; h.retourPris = 0; J.combat = 0; J.tempsEnnemi = 1; F.sens.gris = 0; J.replace(a); F.colonne(h.x, h.y, h.z, 'arcane', 1.4, 24, 1); son('portal', { v: .8 }); musiqueLieu(true); sauve(); UI.annonce(fait ? `${fait} étage${fait > 1 ? 's' : ''} franchi${fait > 1 ? 's' : ''}` : 'La Faille te recrache', `+${gain} éclats · record : étage ${S.faille?.rec || 0}`); };
  if (vivant) UI.fondu(quitte); else quitte();
}
export function entreFaille() { sauve(); J.faille = { n: 0, x: J.h.x, z: J.h.z, echos: { ...S.echos }, butin: 0, L: null }; J.h.fioles = J.stats.fioles; J.h.pv = J.stats.pvM; J.h.retourPris = 0; etage(1); }
/** Mort d'un gardien dans la Faille : vrai si l'événement est traité ici. */
export function gardienTombe(e) { const q = f(); if (!q) return false; J.boss = null; UI.boss(null); F.ralenti(.2, 1.1); F.voile([1, 1, 1], 1); F.secoue(1); son('nexus_break', { v: .8 }); for (let i = 0; i < 5; i++) apres(.15 + i * .2, () => F.explosion(e.x + alea(-2, 2), e.y + alea(.5, e.h * .7), e.z + alea(-2, 2), 2.6, e.def.ec)); apres(1.4, () => f() === q && franchi()); q.phase = 'fini'; return true; }
/** L'entrée, au sud de Havre-Aube. */
export function seuil(d) { if (J.faille || d > 95) return; const L = LIEU; voile(L.x, L.h + .2, L.z, L.entree, 1.35, 'sang'); if (Math.random() < .3) F.part({ x: L.x + alea(-4, 4), y: L.h + alea(0, 1), z: L.z + alea(-4, 4), vy: 2.4, r: .3, vie: 1.4, cel: F.F.etoile, c: F.ecoles.arcane.c2, c1: F.ecoles.sang.c, add: 1 }); if (d < 6.5) { J.repos(); if (J.combat <= 0 && !J.evt) J.propose('Entrer dans la Faille' + (S.faille?.rec ? ` · record ${S.faille.rec}` : ''), entreFaille); } }
export function majFaille(dt) {
  const h = J.h, q = f(); if (!q) return;
  q.t += dt; if (q.anomalie === 'surge') for (const k in h.cdp) h.cdp[k] = Math.max(0, h.cdp[k] - dt);
  if (J.mur) { const k = J.mur; k.choc = Math.max(0, (k.choc || 0) - dt * 3); for (let i = 0; i < 2; i++) { const a = alea(TAU); F.part({ x: k.x + Math.sin(a) * k.r, y: hauteur(k.x + Math.sin(a) * k.r, k.z + Math.cos(a) * k.r) + alea(0, 1), z: k.z + Math.cos(a) * k.r, vy: 3, r: .7, vie: 1, cel: F.F.etoile, c: F.ecoles.arcane.c, add: 1 }); } if (k.choc > .5) F.onde(h.x, h.y, h.z, 1.5, F.ecoles.arcane.c, .2); }
  if (q.phase === 'jeu') {
    if (q.garde) return; if (q.t < 1.6) return; if (q.att > 0) q.att -= dt; q.troupe = q.troupe.filter(e => e.pv > 0 && !e.fini); const r = q.troupe.length; UI.evt({ t: `Étage ${q.n}`, s: `Vague ${Math.max(1, q.vague)} sur ${q.vagues}` + (r ? ` · ${r} ennemi${r > 1 ? 's' : ''}` : ''), p: clamp((q.vague - (r ? .5 : 0)) / q.vagues) }); if (!(q.att > 0) && r <= (q.vague < q.vagues ? 1 : 0)) { if (q.vague < q.vagues) vague(); else franchi(); }
    if (q.anomalie === 'orage' && (q.eclair -= dt) < 0) { q.eclair = alea(1.1, 2); const x = h.x + h.vx * .5 + alea(-2, 2), z = h.z + h.vz * .5 + alea(-2, 2), y = hauteur(x, z); F.zone({ x, z, r: 2.6, mode: F.DEC.cercle, vie: 1, c: [1, .2, .1], p: 1, a: .9 }); apres(.95, () => { if (f() !== q) return; F.foudroie(x, y, z); son('foudre_cast', { x, z, v: .5 }); F.secoue(.25); if (Math.hypot(h.x - x, h.z - z) < 2.6 && Math.abs(h.y - y) < 2) blesse(J.stats.pvM * .13, { x, z, y }); aire(x, y, z, 3, J.stats.deg * 2.4, { ec: 'foudre', echo: 1, muet: 1 }); }); }
  } else if (q.phase === 'pause' && q.portes) for (const p of q.portes) { voile(p.x, p.y - .3, p.z, q.L.s.entree, .95, p.ec); voile(p.x, p.y - .3, p.z, q.L.s.entree, .5, p.ec); if (Math.hypot(h.x - p.x, h.z - p.z) < 2.6) J.propose(p.t, () => { q.portes = null; p.f(); }); }
}
