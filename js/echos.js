// Les Échos : cartes d'amélioration, et calcul des caractéristiques du héros.
import { J, S } from './etat.js';
import { choix } from './socle.js';
const p = (a, n) => a[Math.min(n, 3) - 1], vg = v => String(v).replace('.', ','), pc = v => Math.round(v * 100) + ' %';
/** r : rareté 0 commun, 1 rare, 2 légendaire. t(n) : texte au niveau n. */
export const ECHOS = {
  braise:   { n: 'Braise vive', e: 'feu', r: 0, i: 'flamme', v: [.35, .55, .8], t: n => `Tes coups enflamment : ${pc(p([.35, .55, .8], n))} des dégâts en brûlure.` },
  brasier:  { n: 'Brasier', e: 'feu', r: 1, i: 'soleil', v: [1, 1.7, 2.5], t: n => `Un ennemi en feu qui meurt explose (${pc(p([1, 1.7, 2.5], n))} de ta force).` },
  comete:   { n: 'Comète sœur', e: 'feu', r: 1, i: 'comete', v: [7, 5, 3.5], t: n => `Une comète frappe l’ennemi le plus proche toutes les ${vg(p([7, 5, 3.5], n))} s.` },
  semelles: { n: 'Semelles ardentes', e: 'feu', r: 0, i: 'pas', v: [.7, 1.1, 1.6], t: n => `Ton esquive laisse une traînée de feu (${pc(p([.7, 1.1, 1.6], n))}).` },
  gel:      { n: 'Morsure du gel', e: 'givre', r: 1, i: 'flocon', v: [1.2, 1.8, 2.5], t: n => `Le dernier coup d’un enchaînement gèle ${vg(p([1.2, 1.8, 2.5], n))} s.` },
  eclats:   { n: 'Éclats de glace', e: 'givre', r: 0, i: 'cristal', v: [.3, .5, .8], t: n => `+${pc(p([.3, .5, .8], n))} de dégâts aux ennemis gelés ou ralentis.` },
  orbe:     { n: 'Orbe de givre', e: 'givre', r: 1, i: 'orbe', v: [1, 2, 3], t: n => `${p([1, 2, 3], n)} orbe${n > 1 ? 's' : ''} de glace tourne${n > 1 ? 'nt' : ''} autour de toi et ralenti${n > 1 ? 'ssent' : 't'}.` },
  hiver:    { n: 'Cœur d’hiver', e: 'givre', r: 0, i: 'bouclier', v: [9, 7, 5], t: n => `Un bouclier de glace arrête un coup toutes les ${p([9, 7, 5], n)} s.` },
  arc:      { n: 'Arc voltaïque', e: 'foudre', r: 0, i: 'eclair', v: [.6, .9, 1.3], t: n => `Un coup sur cinq saute sur 3 ennemis (${pc(p([.6, .9, 1.3], n))}).` },
  orage:    { n: 'Orage intérieur', e: 'foudre', r: 1, i: 'nuage', v: [.8, 1.2, 1.8], t: n => `Tes critiques appellent la foudre (${pc(p([.8, 1.2, 1.8], n))}).` },
  vif:      { n: 'Vif-argent', e: 'foudre', r: 0, i: 'plume', v: [.1, .18, .28], t: n => `Attaques ${pc(p([.1, .18, .28], n))} plus rapides.` },
  parat:    { n: 'Paratonnerre', e: 'foudre', r: 1, i: 'cercle', v: [1.5, 2.3, 3.4], t: n => `L’esquive parfaite foudroie autour de toi (${pc(p([1.5, 2.3, 3.4], n))}).` },
  seve:     { n: 'Sève', e: 'nature', r: 0, i: 'feuille', v: [.006, .010, .016], t: n => `Tu récupères ${pc(p([.006, .010, .016], n) * 5)} de vie toutes les 5 s.` },
  ronces:   { n: 'Ronces', e: 'nature', r: 0, i: 'ronce', v: [1.2, 1.8, 2.6], t: n => `Ton attaque puissante immobilise ${vg(p([1.2, 1.8, 2.6], n))} s.` },
  epines:   { n: 'Peau d’épines', e: 'nature', r: 0, i: 'epine', v: [1, 1.8, 2.8], t: n => `Qui te blesse subit ${pc(p([1, 1.8, 2.8], n))} de ta force.` },
  moisson:  { n: 'Moisson', e: 'nature', r: 0, i: 'epi', v: [.15, .25, .4], t: n => `+${pc(p([.15, .25, .4], n))} de chances de trouver un cœur de sève.` },
  double:   { n: 'Le Double', e: 'ombre', r: 2, i: 'masque', v: [.4, .6, .85], t: n => `Une ombre répète tes coups avec ${pc(p([.4, .6, .85], n))} de leur force.` },
  soif:     { n: 'Soif', e: 'ombre', r: 1, i: 'goutte', v: [.02, .035, .05], t: n => `Tu voles ${(p([.02, .035, .05], n) * 100).toFixed(1).replace('.', ',')} % des dégâts en vie.` },
  sentence: { n: 'Sentence', e: 'ombre', r: 0, i: 'faux', v: [.5, .8, 1.2], t: n => `+${pc(p([.5, .8, 1.2], n))} de dégâts sous 30 % de vie ennemie.` },
  voile:    { n: 'Voile d’ombre', e: 'ombre', r: 0, i: 'cape', v: [1, 2, 3], t: n => `+${p([1, 2, 3], n)} esquive${n > 1 ? 's' : ''} en réserve.` },
  concent:  { n: 'Concentration', e: 'arcane', r: 0, i: 'sablier', v: [.15, .26, .38], t: n => `Tes sorts reviennent ${pc(p([.15, .26, .38], n))} plus vite.` },
  surcharge:{ n: 'Surcharge', e: 'arcane', r: 0, i: 'rune', v: [.25, .45, .7], t: n => `+${pc(p([.25, .45, .7], n))} de dégâts des sorts.` },
  resonance:{ n: 'Résonance', e: 'arcane', r: 2, i: 'echo', v: [.25, .4, .6], t: n => `${pc(p([.25, .4, .6], n))} de chances qu’un sort ne coûte rien.` },
  marque:   { n: 'Marque du Surge', e: 'arcane', r: 1, i: 'oeil', v: [.15, .25, .4], t: n => `Tes sorts marquent : la cible subit +${pc(p([.15, .25, .4], n))} de dégâts.` },
  aube:     { n: 'Grâce de l’aube', e: 'lumiere', r: 0, i: 'aube', v: [.15, .28, .45], t: n => `+${pc(p([.15, .28, .45], n))} de vie maximale.` },
  egide:    { n: 'Égide', e: 'lumiere', r: 0, i: 'ecu', v: [.10, .18, .28], t: n => `−${pc(p([.10, .18, .28], n))} de dégâts reçus.` },
  jugement: { n: 'Jugement', e: 'lumiere', r: 1, i: 'colonne', v: [2, 3.2, 5], t: n => `Tous les 12 coups, un pilier de lumière tombe (${pc(p([2, 3.2, 5], n))}).` },
  lueur:    { n: 'Dernière lueur', e: 'lumiere', r: 2, i: 'phenix', v: [.4, .6, 1], t: n => `Une fois par repos, tu te relèves avec ${pc(p([.4, .6, 1], n))} de ta vie.` },
};
export const niv = id => S.echos[id] || 0;
/** Valeur de l'Écho à son niveau, 0 s'il manque. */
export const val = id => { const n = S.echos[id]; return n ? ECHOS[id].v[Math.min(n, 3) - 1] : 0; };
export function tire(n = 3) { const o = []; const dispo = Object.keys(ECHOS).filter(k => niv(k) < 3); const poids = k => { const E = ECHOS[k], memes = Object.keys(S.echos).filter(q => S.echos[q] && ECHOS[q].e === E.e).length; return ([1, .55, .18 + Math.min(.2, S.niv * .012)][E.r]) * (1 + memes * .16) * (niv(k) ? 1.35 : 1); }; while (o.length < n && dispo.length) { let s = 0; dispo.forEach(k => s += poids(k)); let r = Math.random() * s, i = 0; while (i < dispo.length - 1 && (r -= poids(dispo[i])) > 0) i++; o.push(dispo.splice(i, 1)[0]); } return o; }
export function prend(id) { S.echos[id] = Math.min(3, niv(id) + 1); calcule(); }
export function perdMoitie() { const k = []; for (const i in S.echos) for (let n = 0; n < S.echos[i]; n++) k.push(i); const perdre = Math.floor(k.length / 2), partis = []; for (let i = 0; i < perdre; i++) { const j = Math.random() * k.length | 0, id = k.splice(j, 1)[0]; partis.push(id); if (--S.echos[id] <= 0) delete S.echos[id]; } calcule(); return partis; }
export const BASES = { porteur: { pv: 130, deg: 13 }, sylwen: { pv: 105, deg: 12 }, brann: { pv: 175, deg: 15 }, ignara: { pv: 100, deg: 13 } };
export function calcule() { const b = BASES[S.heros], s = J.stats, f = S.forge, n = S.niv - 1; const av = s.pvM; s.pvM = Math.round(b.pv * (1 + .075 * n) * (1 + .10 * f.armure) * (1 + val('aube'))); s.deg = b.deg * (1 + .075 * n) * (1 + .10 * f.lame); s.crit = .08 + (S.heros === 'sylwen' ? .07 : 0); s.vitAtt = 1 + val('vif'); s.recharge = 1 - val('concent'); s.sort = 1 + val('surcharge'); s.arm = (1 - val('egide')) * (S.heros === 'brann' ? .82 : 1); s.esquives = 2 + val('voile'); s.fioles = 3 + f.fiole; if (J.h && av && s.pvM > av) J.h.pv += s.pvM - av; if (J.h) J.h.pv = Math.min(J.h.pv, s.pvM); }
export const xpPour = n => Math.round(46 * Math.pow(n, 1.42));
