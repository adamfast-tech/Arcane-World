// Gestes des pouvoirs, repris d'Arcane Fracture. Appui court : lancé tout de suite. Appui tenu : plus fort au relâchement.
// Deux appuis rapides, le second tenu : la roue s'ouvre, on glisse vers un pouvoir, on relâche, il est équipé et lancé.
import { cmd, ordres, tactile } from './entrees.js';
import { J, S } from './etat.js';
import { HEROS, grimoire, equipe } from './classes.js';
import { clamp } from './socle.js';
import { son } from './son.js';
import * as F from './effets.js';
export const COURT = .22, PALIERS = [.28, .8], DOUBLE = .30, TENU = .10, VIE = 6;
export const G = { tenu: -1, t: 0, double: false, depuis: [9, 9], ouverte: false, bouton: -1, tr: 0, choix: -1, autre: 0, attente: null, niveau: 0 };
export const palier = () => G.t < PALIERS[0] ? 0 : G.t < PALIERS[1] ? 1 : 2;
export function ferme() { G.ouverte = false; G.bouton = -1; cmd.roue = false; F.sens.roue = 1; }
export function annule() { G.tenu = -1; G.attente = null; G.depuis = [9, 9]; ferme(); if (J.h) J.h.charge = null; }
function ouvre(b) { G.tenu = -1; G.ouverte = true; G.bouton = b; G.tr = 0; G.choix = -1; G.autre = 0; cmd.gx = cmd.gy = 0; cmd.ex = 0; cmd.roue = b + 1; F.sens.roue = .1; J.h.charge = null; son('ui_open', { v: .6, p: 1.1 }); S.vus.roue = 1; }
/** Distance à dépasser pour prendre l'autre variante : plus courte quand le bord de l'écran est proche du doigt. */
function seuil(a) { if (cmd.mode !== 'tactile' || !cmd.ex) return 62; const c = Math.cos(a), s = Math.sin(a), d = Math.min(c > .01 ? (innerWidth - cmd.ex) / c : c < -.01 ? -cmd.ex / c : 999, s > .01 ? (innerHeight - cmd.ey) / s : s < -.01 ? -cmd.ey / s : 999); return clamp(d - 10, 30, 62); }
export function majGestes(dt) {
  const h = J.h; if (J.mode !== 'jeu' || h.pv <= 0) { if (G.tenu >= 0 || G.ouverte || G.attente) annule(); ordres.length = 0; return; } G.depuis[0] += dt; G.depuis[1] += dt;
  for (const [b, bas] of ordres.splice(0)) {
    if (b === 2) { if (bas) h.veutUlt = .35; continue; }
    if (bas) { if (G.ouverte) { if (b !== G.bouton) G.autre ^= 1; continue; } G.tenu = b; G.t = 0; G.niveau = 0; G.double = G.depuis[b] < DOUBLE; }
    else if (G.ouverte) { if (b === G.bouton) { if (G.choix >= 0) choisit(); else ferme(); } }
    else if (b === G.tenu) { const n = palier(), court = G.t < COURT; G.tenu = -1; h.charge = null; G.depuis[b] = court ? 0 : 9; demande(b, n); }
  }
  if (G.tenu >= 0) { G.t += dt; if (G.double && G.t > TENU) ouvre(G.tenu); else if (h.recharge(G.tenu) > 0) h.charge = null; else if (G.t >= COURT) { const n = palier(); h.charge = { i: G.tenu, t: G.t, n }; if (n > G.niveau) { G.niveau = n; h.palierAtteint(n); } } }
  if (G.ouverte) { G.tr += dt; const x = cmd.gx, y = cmd.gy, l = Math.hypot(x, y), a = Math.atan2(y, x), c = l > 18 ? ((Math.round((a + Math.PI / 2) / (Math.PI / 3)) % 6) + 6) % 6 : -1; const loin = l > seuil(a) ? 1 : 0; if (c !== G.choix) { if (c >= 0) son('ui_click', { v: .3, p: 1 + .1 * c }); G.choix = c; } if (loin !== G.loin) { G.loin = loin; if (c >= 0) son('ui_text', { v: .3 }); } if (G.tr > VIE) ferme(); }
  if (G.attente) { const q = G.attente; q.t -= dt; if (h.lancePouvoir(q.b, q.n) || q.t <= 0) G.attente = null; }
}
/** Le pouvoir et la variante montrés sous le doigt. */
export function visee() { const id = HEROS[S.heros].pouv[G.choix]; if (!id) return null; const v = grimoire().v[id] || 0; return { id, v: v ^ (G.loin ? 1 : 0) ^ G.autre }; }
function demande(b, n) { const h = J.h; if (h.recharge(b) > 0) { if (G.depuis[b] > 0) son('ui_error', { v: .25 }); return; } if (!h.lancePouvoir(b, n)) G.attente = { b, n, t: .38 }; }
function choisit() { const b = G.bouton, q = visee(); ferme(); if (!q) return; equipe(b, q.id, q.v); son('rune_glow', { v: .5, p: 1.3 }); J.ui?.boutons(); J.h.equipeFx(q.id); if (J.h.recharge(b) <= 0) demande(b, 1); }
