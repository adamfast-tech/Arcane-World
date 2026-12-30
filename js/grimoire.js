// Roue des sorts, Grimoire, états en cours, conseils.
import { peutMonter } from './monture.js';
import { auVillage } from './monde.js';
import { J, S, sauve } from './etat.js';
import { HEROS, grimoire, equipe } from './classes.js';
import { POUV } from './pouvoirs.js';
import { ULT } from './ultimes.js';
import { NOMS_FUSION } from './fusions.js';
import { ecoles } from './effets.js';
import { icone } from './icones.js';
import { cmd, tactile, manette } from './entrees.js';
import { G, visee, PALIERS } from './gestes.js';
import { clamp, TAU } from './socle.js';
import { son } from './son.js';
export const COUL = { feu: '#dd5a24', givre: '#3f94cf', foudre: '#d39a12', nature: '#57983a', ombre: '#6b3a96', arcane: '#7a4be0', lumiere: '#d8a03a', acier: '#7d8799', sang: '#b3262e' };
const $ = s => document.querySelector(s), NOM = { ...Object.fromEntries(Object.keys(ecoles).map(k => [k, ecoles[k].n])), acier: 'Acier', sang: 'Sang' };
export const nomEcole = k => NOM[k] || k;
export const variante = id => { const P = POUV[id], v = grimoire().v[id] || 0; return { ...P.v[v], ec: P.ec, cd: P.cd, nom: P.n }; };
export const ultime = () => ULT[HEROS[S.heros].ult[grimoire().u || 0]];
export const touches = () => tactile() ? ['1', '2'] : manette() ? ['LB', 'RB'] : ['A', 'E'];
// ---------- roue ----------
const R = [47, 113, 162], pt = (r, a) => `${(Math.cos(a) * r).toFixed(1)} ${(Math.sin(a) * r).toFixed(1)}`;
const part = (r0, r1, a, l, g) => { const u = l - g / r0, v = l - g / r1; return `M${pt(r0, a - u)}A${r0} ${r0} 0 0 1 ${pt(r0, a + u)}L${pt(r1, a + v)}A${r1} ${r1} 0 0 0 ${pt(r1, a - v)}z`; };
let ouverte = false, vuA = -1, dernier = '';
function dessineRoue() {
  const h = HEROS[S.heros], g = grimoire(), t = touches(); vuA = G.autre; let s = '', i2 = '';
  h.pouv.forEach((id, i) => { const P = POUV[id], a = -Math.PI / 2 + i * TAU / 6, v = (g.v[id] || 0) ^ G.autre, b = g.eq.indexOf(id), x = (r) => `left:${50 + Math.cos(a) * r / 3.4}%;top:${50 + Math.sin(a) * r / 3.4}%`; s += `<g data-i="${i}" style="--e:${COUL[P.ec]}"><path class="p" d="${part(R[0], R[1] - 2, a, TAU / 12, 2.4)}"/><path class="s" d="${part(R[1] + 2, R[2], a, TAU / 12, 2.4)}"/></g>`; i2 += `<div class="g" data-i="${i}" style="${x(81)}">${icone(P.v[v].ic)}${b >= 0 ? `<b>${t[b]}</b>` : ''}<em></em></div><div class="q" data-i="${i}" style="${x(138)}">${icone(P.v[1 - v].ic)}</div>`; });
  $('#roue .d').innerHTML = `<svg viewBox="-170 -170 340 340"><circle r="${R[2] + 5}" class="f"/>${s}<circle r="${R[0] - 4}" class="c"/><path class="ai" d="M0 0"/></svg>${i2}<div class="m"></div>`; dernier = '';
}
export function majRoue() {
  if (G.ouverte !== ouverte) { ouverte = G.ouverte; $('#roue').classList.toggle('vu', ouverte); document.body.classList.toggle('enroue', ouverte); if (ouverte) dessineRoue(); } if (!ouverte) return; if (vuA !== G.autre) dessineRoue();
  const v = visee(), k = G.choix + '/' + G.loin + '/' + G.autre; const l = Math.min(1, Math.hypot(cmd.gx, cmd.gy) / 62) * 40, a = Math.atan2(cmd.gy, cmd.gx); $('#roue .ai').setAttribute('d', l > 6 ? `M${pt(l, a)}L${pt(l * .35, a + 1.2)}L${pt(l * .35, a - 1.2)}z` : 'M-4 0L0 -4L4 0L0 4z');
  $('#roue .d').querySelectorAll('.g').forEach((q, i) => { const cd = J.h.cdp[HEROS[S.heros].pouv[i]] || 0; q.classList.toggle('cd', cd > .1); q.lastChild.textContent = cd > .1 ? Math.ceil(cd) : ''; });
  if (k === dernier) return; dernier = k; $('#roue .d').querySelectorAll('[data-i]').forEach(q => { const on = +q.dataset.i === G.choix; q.classList.toggle('on', on); q.classList.toggle('loin', on && !!G.loin); });
  const m = $('#roue .m'), f = $('#roue .t'); if (!v) { m.textContent = 'Glisse'; f.innerHTML = `<b>Roue des sorts</b><span>Un cran : ta variante. Plus loin : l’autre. Relâche : équipé et lancé.</span>`; f.style.removeProperty('--e'); return; } const P = POUV[v.id], q = P.v[v.v]; m.innerHTML = ''; f.style.setProperty('--e', COUL[P.ec]); f.innerHTML = `<i>${P.n === nomEcole(P.ec) ? P.n : P.n + ' · ' + nomEcole(P.ec)} · ${P.cd} s</i><b>${q.n}</b><span>${q.t}</span>`;
}
// ---------- états, écran, charge ----------
let kA = '';
export function majEtats(met) {
  const h = J.h, e = $('#auras'), k = h.auras.map(a => a.id).join(); if (k !== kA) { kA = k; e.innerHTML = h.auras.map(a => `<i style="--e:${COUL[a.ec] || '#888'}">${icone(a.ic)}</i>`).join(''); } h.auras.forEach((a, i) => { const q = e.children[i]; if (q) q.style.setProperty('--p', clamp(a.t / a.t0).toFixed(2)); });
  met('ecr', (h.ecran / J.stats.pvM).toFixed(2), v => $('#vie .boucl').style.transform = `scaleX(${v})`);
  const c = h.charge; for (const i of [0, 1]) met('ch' + i, c && c.i === i ? clamp(c.t / PALIERS[1]).toFixed(2) + '/' + c.n : '', v => { const b = $(`#cmds [data-cmd=sort${i + 1}]`); b.style.setProperty('--k', v ? parseFloat(v) : 0); b.dataset.n = v ? v.split('/')[1] : ''; });
}
// ---------- grimoire ----------
export function ouvreGrimoire(ecran, clic, UI, retour) {
  const e = ecran('ombre', '<div class="feuille papier grim"></div>', 'panneau'); let haut = 0;
  const maj = () => {
    const h = HEROS[S.heros], g = grimoire(), t = touches(), c = e.querySelector('.corps'); if (c) haut = c.scrollTop; const F = S.fusions || {}, nf = Object.keys(NOMS_FUSION).filter(k => F[k]).length;
    e.firstChild.innerHTML = `<header><div><h2>Grimoire</h2><p>${h.nom}, ${h.classe.toLowerCase()}</p></div><button class="x" data-x aria-label="Fermer">${icone('croix')}</button></header><div class="corps"><p class="mode">En jeu : appuie, puis <b>rappuie aussitôt et garde</b> un bouton de pouvoir. La roue s’ouvre, glisse, relâche.</p>${h.pouv.map(id => { const P = POUV[id], v = g.v[id] || 0, b = g.eq.indexOf(id); return `<section class="${b >= 0 ? 'eq' : ''}" style="--e:${COUL[P.ec]}"><div class="tt"><b>${P.n}</b><span>${P.n === nomEcole(P.ec) ? "" : nomEcole(P.ec) + " · "}${P.cd} s</span>${[0, 1].map(i => `<button class="sl ${b === i ? 'on' : ''}" data-eq="${i}" data-id="${id}" aria-label="Équiper sur ${t[i]}">${t[i]}</button>`).join('')}</div><div class="vs">${P.v.map((q, i) => `<button class="${i === v ? 'on' : ''}" data-v="${i}" data-id="${id}">${icone(q.ic)}<span><b>${q.n}</b>${q.t}</span></button>`).join('')}</div></section>`; }).join('')}<h3>Ultime</h3><section class="eq" style="--e:#a5721a"><div class="vs">${h.ult.map((u, i) => `<button class="${i === (g.u || 0) ? 'on' : ''}" data-u="${i}">${icone(ULT[u].ic)}<span><b>${ULT[u].n}</b>${ULT[u].t}</span></button>`).join('')}</div></section><h3>Fusions <small>${nf} sur ${Object.keys(NOMS_FUSION).length}</small></h3><p class="mode">Deux écoles différentes sur la même proie, coup sur coup.</p><div class="fus">${Object.entries(NOMS_FUSION).map(([k, n]) => { const [a, b] = k.split('+'); return `<div class="${F[k] ? 'on' : ''}" style="--a:${COUL[a]};--b:${COUL[b]}"><i></i><span><b>${F[k] ? n : '?'}</b>${nomEcole(a)} + ${nomEcole(b).toLowerCase()}</span></div>`; }).join('')}</div></div>`;
    e.querySelector('.corps').scrollTop = haut; clic(e, '[data-x]', () => { sauve(); retour ? retour() : UI.ferme(); }); clic(e, '[data-eq]', b => { equipe(+b.dataset.eq, b.dataset.id); son('rune_glow', { v: .4, p: 1.3 }); UI.boutons(); maj(); }); clic(e, '[data-v]', b => { g.v[b.dataset.id] = +b.dataset.v; UI.boutons(); maj(); }); clic(e, '[data-u]', b => { g.u = +b.dataset.u; UI.boutons(); maj(); });
  }; maj();
}
// ---------- conseils, une seule fois chacun ----------
let tC = 0, fin = 0;
export function majConseils(dt) {
  const z = $('#conseil'); if (fin > 0 && (fin -= dt) <= 0) z.classList.remove('vu'); if ((tC += dt) < .5) return; tC = 0; if (J.mode !== 'jeu' || J.cine || fin > 0 || J.essai) return; const v = S.vus, h = J.h, T = tactile(), pres = J.ennemis.some(e => e.pv > 0 && e.dh < 13);
  const L = [['bouge', S.temps > 7, T ? 'Pouce gauche : courir. Glisse à droite : regarder.' : 'Z Q S D : courir. Souris : regarder. Espace deux fois, puis maintenu : planer.'], ['att', pres, T ? 'Bouton rouge : enchaîner. Maintenu : coup puissant.' : 'Clic : enchaîner. Clic maintenu : coup puissant.'], ['esq', v.k_att && J.ennemis.some(e => e.att && e.dh < 9), T ? 'Zone rouge : esquive au dernier moment, le temps ralentit.' : 'Zone rouge : Maj au dernier moment, le temps ralentit.'], ['pouv', v.k_esq && pres, T ? 'Tes deux pouvoirs : appui court, ou tenu pour les renforcer.' : 'A et E : tes deux pouvoirs. Garde la touche enfoncée pour les renforcer.'], ['roue', v.k_pouv && !v.roue && (S.lances || 0) > 2, T ? 'Appuie sur un pouvoir, puis rappuie aussitôt et garde : la roue des sorts.' : 'Appuie sur A, puis rappuie aussitôt et garde : la roue des sorts.'], ['fus', v.roue && (S.lances || 0) > 6, 'Deux écoles différentes sur la même proie : une fusion.'], ['monture', v.tobin && S.temps > 40 && peutMonter() && !auVillage(h.x, h.z), T ? 'Le bouton au cerf appelle ta monture. Attaque en selle : il charge.' : 'H : appelle ton cerf. Attaque en selle : il charge.'], ['faille', S.niv >= 4 && !pres && !J.faille && !S.faille, 'Au sud de Havre-Aube, la Faille d’Écho : des étages sans fin.'], ['ult', h.ultime >= 100, T ? 'Ultime prêt.' : 'Ultime prêt : R.']];
  for (const [k, ok, t] of L) if (ok && !v['k_' + k]) { v['k_' + k] = 1; z.textContent = t; z.classList.add('vu'); fin = 7; break; }
}
