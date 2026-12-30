// Boîte à outils des pouvoirs : viser, attirer, chaîner, tracer, élancer.
import { J, S, apres } from './etat.js';
import { clamp, mix, lisse, vers, versAngle, angleDiff, alea, choix, TAU } from './socle.js';
import { hauteur, appui } from './monde.js';
import * as F from './effets.js';
import { frappe, aire, cone, soigne, distH } from './combat.js';
import { lampe } from './rendu.js';
import { son } from './son.js';
export const D = q => J.stats.deg * q.k;
export const vif = e => e.pv > 0 && !e.cache;
export const devant = (h, d) => [h.x + Math.sin(h.yaw) * d, h.z + Math.cos(h.yaw) * d];
/** Vise et rend le point visé : la cible, ou un endroit devant soi. */
export function point(h, portee = 24, av = 9, ouv = 1.35) { const c = h.vise(portee, ouv), x = c ? c.x : h.x + Math.sin(h.yaw) * av, z = c ? c.z : h.z + Math.cos(h.yaw) * av; return { c, x, z, y: hauteur(x, z) }; }
export const proches = (x, z, r, n = 99, sauf) => J.ennemis.filter(e => vif(e) && e !== sauf && Math.hypot(e.x - x, e.z - z) < r + e.r).sort((a, b) => Math.hypot(a.x - x, a.z - z) - Math.hypot(b.x - x, b.z - z)).slice(0, n);
/** Répète f(t) toutes les « pas » secondes pendant « vie » secondes ; image(t, dt) à chaque image. */
export function chaque(vie, pas, f, image, fin) { let t = 0, k = pas; J.maitres.push(dt => { t += dt; k += dt; while (k >= pas && t < vie + pas) { k -= pas; if (f && f(t) === false) { fin?.(); return true; } } image?.(t, dt); if (t >= vie) { fin?.(); return true; } }); }
/** Rapproche les ennemis d'un point (v négatif : repousse). Les gardiens ne bougent pas. */
export function attire(x, z, r, v, dt, min = .8) { for (const e of J.ennemis) { if (!vif(e) || e.boss || e.def.fixe) continue; const dx = x - e.x, dz = z - e.z, d = Math.hypot(dx, dz); if (d > r + e.r || d < min) continue; const k = Math.min(d - min, v / (e.def.poids || 1) * dt) / d; e.x += dx * k; e.z += dz * k; } }
/** Bande droite devant un point. */
export function ligne(x, y, z, yaw, L, l, deg, o = {}) { const s = Math.sin(yaw), c = Math.cos(yaw); let n = 0; const dans = (e, r) => { const dx = e.x - x, dz = e.z - z, a = dx * s + dz * c, b = Math.abs(dx * c - dz * s); return a > -r && a < L + r && b < l + r; }; for (const e of J.ennemis) if (vif(e) && dans(e, e.r) && Math.abs(e.y + e.h * .4 - y - 1) < 4 + e.h * .5) { n++; frappe(e, deg, { kx: s, kz: c, ...o, muet: o.muet || n > 3 }); } for (const b of J.briser) if (b.on && dans(b, b.r)) b.coup(deg, o); return n; }
/** Rayon de lumière entre deux points. */
export function rayon(a, b, o = {}) { const e = F.ecoles[o.ec || 'arcane'], w = o.w || .5, vie = o.vie || .16; F.ruban([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], b], { w: w * 2.2, c: e.c, vie, a: .55 }); F.ruban([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], b], { w: w * .8, c: e.c2, vie: vie * .9 }); F.part({ x: b[0], y: b[1], z: b[2], r: w * 4, r1: w, vie: vie * 1.2, cel: F.F.halo, c: e.c2, add: 1 }); }
export const corps = e => [e.x, e.y + (e.h || 1.7) * .55, e.z];
/** Saute d'ennemi en ennemi. */
export function chaine(h, c, n, portee, deg, o = {}) { const vus = []; let de = o.de || [h.x, h.y + 1.3, h.z], k = 1; const pas = e => { if (!e || n-- <= 0) return; vus.push(e); const b = corps(e); if (o.trace) o.trace(de, b); else { F.eclair(de, b, { w: o.w || .3, c: F.ecoles[o.ec || 'foudre'].c }); } lampe({ x: b[0], y: b[1], z: b[2], r: 7, c: F.ecoles[o.ec || 'foudre'].c, vie: .15, t0: .15, prio: 1 }); if (vif(e)) frappe(e, deg * k, { sort: 1, ec: o.ec || 'foudre', leger: vus.length > 1, ...o.o }); o.touche?.(e); de = b; k *= o.perte ?? .94; apres(o.pas || .07, () => { const L = proches(e.x, e.z, portee, 99, e), s = L.find(q => !vus.includes(q)) || (o.revient ? L.find(q => q !== e) : null); pas(s); }); }; pas(c); return vus; }
/** Élan : traverse les ennemis. o : v, t, r, deg, o, ec, pose, fin, image */
export function elan(h, o) { const vus = new Set(), y = h.yaw; h.intouchable = Math.max(h.intouchable || 0, o.t + .1); h.force = { vx: Math.sin(y) * o.v, vz: Math.cos(y) * o.v, t: o.t, pose: o.pose, maj: dt => { if (o.fantome !== 0) h.fantome(o.ec, .32); o.image?.(dt); for (const e of J.ennemis) if (vif(e) && !vus.has(e) && distH(e, h) < e.r + (o.r || 1.8) && Math.abs(e.y - h.y) < 3) { vus.add(e); if (o.deg) frappe(e, o.deg, { ec: o.ec, sort: 1, kx: Math.sin(y), kz: Math.cos(y), ...o.o }); o.touche?.(e); } }, fin: () => o.fin?.(vus) }; return vus; }
/** Sol qui blesse. */
export function sol(x, z, r, vie, deg, ec, o = {}) { const y = hauteur(x, z), lum = ec === 'nature' || ec === 'sang' ? 0 : 1; const zone = F.zone({ x, z, r, mode: F.DEC.flaque, lum, e: .7, p: 1, c: F.ecoles[ec].c, a: o.a ?? .85, vie, sort: .5, nait: .15 }); chaque(vie, o.pas || .5, () => { const n = aire(x, y, z, r, deg, { ec, sort: 1, leger: 1, muet: 1, ...o.o }); o.tic?.(n); }, () => { if (Math.random() < .35 * F.quantite) { const a = alea(TAU), q = r * Math.sqrt(Math.random()), e = F.ecoles[ec]; F.part({ x: x + Math.sin(a) * q, y: y + .2, z: z + Math.cos(a) * q, vy: alea(1, 2.5), r: ec === 'feu' ? .8 : .35, r1: .1, vie: .7, cel: ec === 'feu' ? F.F.flamme : F.F.etoile, c: e.c2, c1: e.c, add: 1, rot: alea(-.4, .4) }); } }); return zone; }
export const rune = (x, z, r, ec, vie, o = {}) => F.zone({ x, z, r, mode: F.DEC.rune, p: 1, c: F.ecoles[ec].c, vie, sort: .35, nait: .1, ...o });
export const abri = (x, z, r, ec, vie, o = {}) => F.zone({ x, z, r, mode: F.DEC.abri, p: 1, c: F.ecoles[ec].c, a: .9, vie, sort: .4, nait: .2, ...o });
export const boom = (x, z, r, deg, ec, o = {}) => { const y = o.y ?? hauteur(x, z); F.explosion(x, y, z, r * .8, ec); son(({ feu: 'feu_boom', givre: 'givre_boom', foudre: 'foudre_boom', nature: 'nature_boom', ombre: 'ombre_boom', arcane: 'arcane_boom' })[ec] || 'terre_boom', { x, z, v: o.v ?? .7 }); return aire(x, y, z, r, deg, { ec, sort: 1, force: 6, gros: 1, ...o.o }); };
export { apres, alea, choix, clamp, mix, lisse, vers, versAngle, angleDiff, TAU, F, son, frappe, aire, cone, soigne, distH, hauteur, appui, J, S, lampe };
