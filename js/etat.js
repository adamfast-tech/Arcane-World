// État partagé du jeu et sauvegarde locale.
import { VILLAGE } from './monde.js';
import { ANCIENS } from './anciens.js';
export const J = { mode: 'titre', temps: 0, h: null, ennemis: [], proj: [], butin: [], pnj: [], combo: { n: 0, t: 0, pts: 0, rang: 0, max: 0 }, tempsEnnemi: 1, boss: null, evt: null, combat: 0, stats: {}, ui: null, essai: false, delais: [], fantomes: [], maitres: [], allies: [], briser: [], dt: .016, reel: 0, cine: null, mur: null, nuit: 0, interaction: null, niveaux: 0 };
const CLE = 'arcane-world-v1';
export const neuf = () => ({ v: 1, heros: 'epeiste', pouv: {}, x: VILLAGE.x + 1, z: VILLAGE.z + 11, niv: 1, xp: 0, echos: {}, eclats: 0, forge: { lame: 0, armure: 0, fiole: 0, cape: 0 }, lieux: {}, coffres: {}, sceaux: {}, sauves: 0, heure: .08, jours: 0, morts: 0, tues: 0, vus: {}, fini: 0, temps: 0 });
export let S = neuf();
export const options = { sons: .8, musique: .6, camera: 1, inverse: 0, qualite: 'auto', secousse: 1, ips: 0 };
export function charge() { try { const o = JSON.parse(localStorage.getItem(CLE + '-options') || 'null'); if (o) Object.assign(options, o); const s = JSON.parse(localStorage.getItem(CLE) || 'null'); if (s && s.v === 1 && s.heros) { S = { ...neuf(), ...s, forge: { ...neuf().forge, ...s.forge } }; S.heros = ANCIENS[S.heros] || S.heros; S.pouv ||= {}; S.vus ||= {}; return true; } } catch { } return false; }
export function sauve() { if (J.essai) return; try { if (J.h && J.mode !== 'titre') { const h = J.h; if (h.pv > 0 && !J.boss && !J.faille) { S.x = h.x; S.z = h.z; } S.pv = h.pv; S.fioles = h.fioles; } localStorage.setItem(CLE, JSON.stringify(J.faille ? { ...S, echos: J.faille.echos, x: J.faille.x, z: J.faille.z } : S)); } catch { } }
export const sauveOptions = () => { try { localStorage.setItem(CLE + '-options', JSON.stringify(options)); } catch { } };
export function efface() { S = neuf(); try { localStorage.removeItem(CLE); } catch { } }
export const existe = () => { try { return !!localStorage.getItem(CLE); } catch { return false; } };
/** Exécute f dans t secondes de jeu. */
export const apres = (t, f) => { J.delais.push({ t, f }); };
export function majDelais(dt) { const D = J.delais; for (let i = 0; i < D.length; i++) { D[i].t -= dt; if (D[i].t <= 0) { const f = D[i].f; D.splice(i--, 1); f(); } } }
