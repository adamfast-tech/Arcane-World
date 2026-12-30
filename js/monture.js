// Le Cerf blanc : on l'appelle hors combat, il galope, saute haut, et charge tout seul quand son cavalier attaque.
import { J, S } from './etat.js';
import { clamp, vers, alea } from './socle.js';
import { hauteur } from './monde.js';
import * as A from './acteurs.js';
import * as F from './effets.js';
import { frappe } from './combat.js';
import { son } from './son.js';
const ECH = 1.12, TEINTE = [2.9, 3.75, 4.6, 1], partis = [];
export const peutMonter = () => { const h = J.h; return J.mode === 'jeu' && h && !h.monte && h.pv > 0 && h.sol && J.combat <= 0 && !J.boss && !J.evt && !J.cine && !h.act && !h.force && hauteur(h.x, h.z) > -.55; };
function eclat(x, y, z, n) { F.magie(x, y + 1, z, 'lumiere', n, 1.3); F.gerbe(x, y + .3, z, 9, { v: 3.4, haut: .8, r: .5, r1: 1.2, vie: .7, cel: F.F.bouffee, c: [.92, .95, 1], a: .6 }); }
export function monte() {
  const h = J.h; if (!peutMonter()) return false; const a = A.modeles.cerf.cree({ x: h.x, y: h.y, z: h.z, yaw: h.yaw, ech: ECH, porteeVue: 160 }); a.teinte = [...TEINTE]; a.dissout = 1; h.monte = { a, c: { sol: true, vitesse: 0, pas: 2.4, taille: 1.1, garde: 0 }, t: 0, pas: 0 }; S.vus.k_monture = 1;
  eclat(h.x, h.y, h.z, 14); F.zone({ x: h.x, z: h.z, r: 2.4, mode: F.DEC.rune, p: 1, c: F.ecoles.lumiere.c, vie: .9, sort: .5, vr: 2 }); son('roar_stag', { v: .4, p: 1.35 }); son('summon_rise', { v: .4, p: 1.3 }); return true;
}
/** charge : le cerf part seul droit devant et renverse ce qu'il croise. */
export function descend(charge) {
  const h = J.h, m = h.monte; if (!m) return; h.monte = null; h.assise = 0; if (h.sol) h.y = Math.max(h.y, hauteur(h.x, h.z)); const v = charge ? 24 : Math.min(9, Math.hypot(h.vx, h.vz)); partis.push({ ...m, yaw: h.yaw, v, t: 0, vie: charge ? .95 : .45, charge, vus: new Set() }); if (charge) { son('roar_stag', { v: .7 }); F.secoue(.25); F.onde(h.x, h.y, h.z, 4, F.ecoles.lumiere.c2, .3); }
}
export function majMonture(dt) {
  const h = J.h, m = h.monte; if (m) {
    const v = Math.hypot(h.vx, h.vz), a = m.a, d = 1.15; m.t += dt; a.dissout = clamp(1 - m.t * 3.2); a.x = h.x; a.y = h.y; a.z = h.z; a.yaw = h.yaw; const hf = hauteur(h.x + Math.sin(h.yaw) * d, h.z + Math.cos(h.yaw) * d), hb = hauteur(h.x - Math.sin(h.yaw) * d, h.z - Math.cos(h.yaw) * d); m.inc = vers(m.inc || 0, h.sol ? clamp(Math.atan2(hb - hf, d * 2), -.5, .5) : clamp(-h.vy * .035, -.4, .45), 9, dt); a.tang = m.inc;
    m.c.vitesse = h.sol ? v / ECH : 5; if (!h.sol) a.foulee = .12; A.animBete(a, m.c, dt); const L = A.modeles[h.def.modele]; h.a.y = h.y + 1.66 * ECH + a.off[1] * ECH - L.rep[0][1] * h.a.ech; h.a.x = h.x - Math.sin(h.yaw) * .3; h.a.z = h.z - Math.cos(h.yaw) * .3;
    if (h.sol && v > 4) { m.pas += v * dt; if (m.pas > 2.7) { m.pas = 0; F.poussiere(h.x, h.y, h.z, 2, .9); F.part({ x: h.x + alea(-.4, .4), y: h.y + .15, z: h.z + alea(-.4, .4), r: .55, r1: .1, vie: .5, cel: F.F.etoile, c: F.ecoles.lumiere.c2, c1: F.ecoles.lumiere.c, add: 1 }); son(['choc_0', 'choc_1'], { v: .07, p: 1.5 }); } }
    if (Math.random() < dt * 12) F.part({ x: h.x + alea(-.7, .7), y: h.y + alea(.6, 2.6), z: h.z + alea(-.7, .7), vy: .5, r: .2, vie: .9, cel: F.F.etoile, c: F.ecoles.lumiere.c2, add: 1 });
  }
  for (let i = partis.length - 1; i >= 0; i--) { const p = partis[i], a = p.a; p.t += dt; if (p.t > p.vie) { a.mod.ote(a); partis.splice(i, 1); continue; } a.x += Math.sin(p.yaw) * p.v * dt; a.z += Math.cos(p.yaw) * p.v * dt; a.y = vers(a.y, Math.max(hauteur(a.x, a.z), -.5), 14, dt); a.tang = vers(a.tang, 0, 8, dt); a.dissout = clamp(1 - (p.vie - p.t) / .4); p.c.vitesse = p.v / ECH; p.c.action = p.charge ? { nom: 'charge', t: .5 } : null; A.animBete(a, p.c, dt); if (p.charge) { F.poussiere(a.x, a.y, a.z, 1, 1.4); F.part({ x: a.x + alea(-.8, .8), y: a.y + alea(.4, 2), z: a.z + alea(-.8, .8), r: .4, vie: .5, cel: F.F.etoile, c: F.ecoles.lumiere.c2, c1: F.ecoles.lumiere.c, add: 1 }); for (const e of J.ennemis) if (e.pv > 0 && !p.vus.has(e) && Math.hypot(e.x - a.x, e.z - a.z) < e.r + 1.7) { p.vus.add(e); frappe(e, J.stats.deg * 3, { ec: 'lumiere', sort: 1, gros: 1, lance: 6, kx: Math.sin(p.yaw), kz: Math.cos(p.yaw), force: 11 }); F.secoue(.35); } } }
}
export function videMonture() { const h = J.h; if (h?.monte) { h.monte.a.mod.ote(h.monte.a); h.monte = null; } for (const p of partis) p.a.mod.ote(p.a); partis.length = 0; }
