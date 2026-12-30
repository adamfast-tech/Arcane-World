// Arcane World : chargement, boucle principale, qualité d'image.
import * as R from './rendu.js'; import * as M from './monde.js'; import * as A from './acteurs.js'; import * as B from './batiments.js'; import * as F from './effets.js';
import { J, S, options, charge, sauve, efface, majDelais } from './etat.js';
import { clamp, mix, lisse, vers, versAngle, TAU } from './socle.js';
import { initEntrees, lisEntrees, tactile, cmd, pousse } from './entrees.js';
import { Heros, majCamera, placeCamera, cam } from './heros.js';
import { HEROS } from './classes.js';
import { majGestes, annule, G } from './gestes.js';
import { majObjets, videObjets } from './objets.js';
import { majAllies, videAllies } from './allies.js';
import * as Fu from './fusions.js';
import { videMonture, peutMonter } from './monture.js';
import * as Fa from './faille.js';
import { calcule, tire, prend } from './echos.js';
import { majProj, majButin, majCombo } from './combat.js';
import { majEnnemis } from './ennemis.js';
import * as E from './evenements.js';
import { UI } from './ui.js';
import * as Son from './son.js';
const $ = s => document.querySelector(s), essai = new URLSearchParams(location.search).has('essai'); J.essai = essai;
const img = u => new Promise((o, k) => { const i = new Image(); i.onload = () => o(i); i.onerror = () => k(new Error('Image absente : ' + u)); i.src = 'assets/' + u; });
const buf = u => fetch('assets/' + u).then(r => { if (!r.ok) throw new Error('Fichier absent : ' + u); return r.arrayBuffer(); });
const souffle = () => new Promise(r => setTimeout(r, 0)); const avance = v => { $('#chargement i').style.width = v * 100 + '%'; return souffle(); };
const mobile = tactile() || Math.min(screen.width, screen.height) < 600;

async function demarre() {
  charge(); let n = 0; const compte = p => p.then(v => { n++; $('#chargement i').style.width = n / 9 * 46 + '%'; return v; });
  const [matieres, decoupes, nuages, bh, bc, bd, bo] = await Promise.all([img('matieres.webp'), img('decoupes.webp'), img('nuages.webp'), buf('heros.awm'), buf('creatures.awm'), buf('decors.awm'), buf('objets.awm'), document.fonts.load('700 40px Gotisch'), document.fonts.load('700 20px Grenze')].map(compte));
  R.qualite.niveau = options.qualite === 'haut' ? 2 : options.qualite === 'bas' ? 0 : mobile ? 1 : 2; R.qualite.max = [1.25, 1.75, 2][R.qualite.niveau]; R.qualite.auto = options.qualite === 'auto';
  await avance(.5); M.genere(); await avance(.68); const [H, C, D, O] = await Promise.all([bh, bc, bd, bo].map(R.lireModeles)); const semis = M.seme(); await avance(.76); R.initRendu($('#toile'), { matieres, decoupes, nuages }); await avance(.8); R.initTerrain(); R.initHerbe(); await avance(.84); B.construit(D, semis); await avance(.92); R.initVegetation(semis, D); R.initCiel(); F.initEffets(); regle();
  for (const k in H) A.modeles[k] = new A.Modele(H[k], HEROS[k] ? 14 : 14); for (const k in C) A.modeles[k] = new A.Modele(C[k], ['sylvarche', 'gharok', 'hydre', 'colosse', 'morvaen'].includes(k) ? 3 : 22); for (const k in O) A.modeles['o_' + k] = new A.Modele(O[k], 56);
  J.ui = UI; calcule(); J.h = new Heros(S.heros, S.x, S.z); J.h.a.vu = false; J.replace = y => { cam.y = y; cam.p = .2; placeCamera(); }; E.initMonde(D, UI); Fa.initFaille(UI); R.ciel.heure = S.heure;
  initEntrees($('#toile'), () => J.mode === 'jeu'); addEventListener('resize', () => R.taille_()); addEventListener('orientationchange', () => setTimeout(() => R.taille_(), 250));
  const reveil = () => { Son.reglage.sons = options.sons; Son.reglage.musique = options.musique; Son.active(); Son.volumes(); }; for (const e of ['pointerdown', 'touchend', 'keydown']) addEventListener(e, reveil, { passive: true });
  document.addEventListener('visibilitychange', () => { Son.silence(document.hidden); der = performance.now(); if (document.hidden) { sauve(); if (J.mode === 'jeu' && !essai) UI.pause(); } }); addEventListener('pagehide', sauve);
  await avance(1); titre(); der = performance.now(); document.body.classList.remove('charge'); if (!essai) requestAnimationFrame(tour); else { pas(.016); dessine(.016); } setTimeout(() => { $('#chargement').classList.add('fini'); setTimeout(() => $('#chargement').remove(), 800); }, 60); window.__aw.pret = true;
}
function regle() { const n = R.qualite.niveau, d = [.38, .62, 1][n]; R.densite(d); F.regleQuantite([.55, .75, 1][n]); J.foule = n < 2 ? .85 : 1; J.maxAtt = 4; }
J.reglages = () => { R.qualite.auto = options.qualite === 'auto'; R.qualite.niveau = options.qualite === 'haut' ? 2 : options.qualite === 'bas' ? 0 : mobile ? 1 : 2; R.qualite.max = [1.25, 1.75, 2][R.qualite.niveau]; if (!R.qualite.auto) R.qualite.echelle = 1; regle(); R.taille_(); };

// ---------- titre et choix du héros ----------
let parade = null, vise = null; const RONDE = [-11.6, 63.6];
function titre() { J.mode = 'titre'; R.ciel.heure = .605; UI.accueil(() => entre(false), () => { efface(); calcule(); choix(); }); Son.musique('titre'); }
function choix(change) { const ids = Object.keys(HEROS); parade = ids.map((id, i) => ({ id, i, k: null, c: { style: HEROS[id].style, sol: true, vitesse: 0, lourd: HEROS[id].lourd ? .6 : 0, garde: 0 }, t: -1, a: A.modeles[HEROS[id].modele].cree({ x: RONDE[0], z: RONDE[1], y: M.appui(...RONDE, 99), yaw: 0, porteeVue: 200 }) })); R.ciel.heure = .13; UI.choixHeros((i, id) => { vise = i; parade[i].t = 0; F.magie(RONDE[0], M.appui(...RONDE, 99) + 1, RONDE[1], HEROS[id].ec, 14, 1.3); }, id => { S.heros = id; entre(!change); }, change && (() => entre(false))); }
J.nettoie = () => { videObjets(); videAllies(); videMonture(); annule(); const h = J.h; h.auras.length = 0; h.ecran = 0; h.pare = null; h.force = null; h.act = null; h.memoire.length = 0; };
J.changeClasse = () => { sauve(); UI.fondu(() => { J.nettoie(); J.h.a.vu = false; plateau.x = undefined; choix(true); }); };
function entre(neuf) {
  UI.fondu(() => { parade?.forEach(p => p.a.mod.ote(p.a)); parade = null; const h = J.h; calcule(); h.prend(S.heros); h.a.vu = true; h.x = S.x; h.z = S.z; h.y = M.appui(h.x, h.z, 999); h.pv = neuf ? J.stats.pvM : clamp(S.pv ?? J.stats.pvM, J.stats.pvM * .4, J.stats.pvM); h.fioles = Math.min(J.stats.fioles, S.fioles ?? J.stats.fioles); h.esqN = J.stats.esquives; h.yaw = Math.PI * .8; R.ciel.heure = neuf ? .09 : S.heure; J.replace(-.75); UI.jeu(); E.musiqueLieu(true); sauve();
    if (neuf) { const x = h.x, y = h.y, z = h.z; h.leveT = 0; J.cine = { t: 0, d: 6.5, passe: 1, entree: .01, sortie: 1.6, pos: t => { const u = lisse(0, 6, t), a = 2.5 - u * 1.4, r = mix(30, 7, u); return [x + Math.sin(a) * r, y + mix(17, 2.6, u), z + Math.cos(a) * r, x, y + mix(5, 1.1, u), z, 52]; } }; F.colonne(x, y, z, 'arcane', .8, 26, 1.6); UI.titre('Arcane World', 'Chapitre premier : encore'); } });
}
J.meurt = () => { const h = J.h; J.mode = 'mort'; F.ralenti(.25, 1.2); F.sens.gris = 1; Son.son('defeat', { v: .7 }); Son.musique(null); h.act = null; annule(); setTimeout(() => UI.mort(), essai ? 0 : 1500); };
J.surMort = e => { if (e.boss && !Fa.gardienTombe(e)) E.finGardien(e); };

// ---------- boucle ----------
let der = 0; const cine = R.v3(), mes = { n: 0, t: 0, ips: 60, chute: 0, monte: 0, att: 6 };
function tour(t) { requestAnimationFrame(tour); const reel = (t - der) / 1000; der = t; if (document.hidden || reel <= 0) return; pas(Math.min(.05, reel)); dessine(Math.min(.05, reel)); mesure(reel); }
function pas(dtR) {
  J.reel += dtR; lisEntrees(dtR); const m = J.mode, s = F.sens; let dt = dtR; if (s.ralT > 0) { s.ralT -= dtR; dt *= s.ralenti; } if (s.arret > 0) { s.arret -= dtR; dt *= .04; } dt *= s.roue;
  if (m === 'jeu' || m === 'dialogue' || m === 'mort') {
    J.temps += dt; S.temps += dtR; const h = J.h; if (J.combat > 0 && !J.boss) J.combat -= dt; if (J.boss) J.combat = 6; J.nuit = R.U.uNuit.value; J.dt = dt; majDelais(dt); majGestes(dtR); h.maj(dt); majAllies(dt); majObjets(dt); majEnnemis(dt); majProj(dt); majButin(dt); majCombo(dt); for (let i = J.maitres.length - 1; i >= 0; i--) if (J.maitres[i](dt)) J.maitres.splice(i, 1); E.majMondeJeu(dt); Fa.majFaille(dt); majCamera(dtR);
    if (!J.boss) { R.ciel.heure += dt / 620; if (R.ciel.heure >= 1) { R.ciel.heure -= 1; S.jours++; } S.heure = R.ciel.heure; } J.sauveT = (J.sauveT || 0) + dtR; if (J.sauveT > 12 && m === 'jeu') { J.sauveT = 0; sauve(); }
  } else if (m === 'titre' || m === 'heros') { J.temps += dtR; dt = dtR; plateau(dtR); vide2(); E_decor(dtR); } else { dt = 0; if (J.h && m !== 'carte') majCamera(0); vide2(); }
  for (let i = J.fantomes.length - 1; i >= 0; i--) { const f = J.fantomes[i]; f.t -= dt; f.f.dissout = mix(1, .12, clamp(f.t / f.t0)); if (f.t <= 0) { f.f.mod.ote(f.f); J.fantomes.splice(i, 1); } }
  F.majEffets(dt); R.U.uT.value = J.temps % 3600; R.ciel.boss = vers(R.ciel.boss, J.ombreBoss ? .85 : 0, 1.2, dtR); const c = R.camera.position; R.majCiel(dtR, M.auVillage(c.x, c.z, 30) ? 'aube' : M.region(J.h && m !== 'titre' && m !== 'heros' ? J.h.x : c.x, J.h && m !== 'titre' && m !== 'heros' ? J.h.z : c.z), m === 'titre' && !J.vu1); J.vu1 = 1;
  const u = R.post(); s.voile[3] = Math.max(0, s.voile[3] - dtR * 2.2); u.uVoile.value.set(...s.voile); s.grisV = vers(s.grisV || 0, s.gris, 6, dtR); u.uCine.value.set(s.grisV, J.combat > 0 ? .05 : 0, J.h && J.h.pv < J.stats.pvM * .3 && m === 'jeu' ? .5 : 0, clamp(J.h?.esqT > 0 ? 1 : s.zoom)); UI.maj(dtR);
}
const vide2 = () => { cmd.rx = cmd.ry = 0; };
function plateau(dt) { // caméra des écrans d'accueil
  const cam3 = R.camera, pt = innerHeight > innerWidth; if (J.mode === 'titre') { const t = J.temps * .016 + .3, r = pt ? 62 : 54, x = -10 + Math.sin(t) * r, z = 50 + Math.cos(t) * r, y = Math.max(M.hauteur(x, z) + 9, 25); cam3.position.set(x, y, z); const d = pt ? 0 : .32, a = Math.atan2(-10 - x, 50 - z) + d; cam3.lookAt(x + Math.sin(a) * 40, y - (pt ? 9 : 5), z + Math.cos(a) * 40); cam3.fov = pt ? 66 : 54; }
  else if (parade) { parade.forEach((p, i) => { const N = parade.length; let but = i - (vise ?? 0); but -= Math.round(but / N) * N; if (p.k === null) p.k = but; let e = but - p.k; const saut = Math.abs(e) > N / 2; if (saut) p.k = but + Math.sign(but) * .6; const k0 = p.k; p.k = vers(p.k, but, 7, dt); const u = p.k * .5, x = RONDE[0] + Math.sin(u) * 5.6, z = RONDE[1] - (1 - Math.cos(u)) * 3.9 - Math.min(1, Math.abs(p.k)) * 1.1, v = Math.hypot(x - p.a.x, z - p.a.z) / Math.max(dt, .001); p.c.vitesse = saut ? 0 : Math.min(6, v < .25 ? 0 : v); p.a.yaw = v > .8 && !saut ? versAngle(p.a.yaw, Math.atan2(x - p.a.x, z - p.a.z), 9, dt) : versAngle(p.a.yaw, -u * .5, 7, dt); p.a.x = x; p.a.z = z; p.a.y = M.appui(x, z, 99); p.a.dissout = clamp(Math.abs(p.k - but) > .9 && Math.abs(but) === 3 ? .6 : 0); if (p.t >= 0) { p.t += dt / 1.1; const h = HEROS[p.id]; const nom = { epee: 'epee3', arc: 'arc_ciel', marteau: 'frappe', baton: 'bras_ciel', faux: 'faux2', haches: 'haches3' }[h.style]; p.c.action = p.t < 1 ? { nom, t: p.t, k: 22 } : null; if (p.t >= 1) p.t = -1; } A.animHumain(p.a, p.c, dt); }); const p = parade[vise ?? 0], q = pt ? 5.4 : 4.7, bas = innerHeight < 500; const cx = RONDE[0], cz = RONDE[1], y = M.appui(cx, cz, 99); cam3.position.set(cx + (bas ? 1.5 : 0) - .5, y + 1.25, cz + q); cam3.lookAt(cx + (bas ? -.95 : 0), y + (pt ? .0 : bas ? .95 : .55), cz); cam3.fov = pt ? 50 : 42; }
  cam3.updateProjectionMatrix(); cam3.updateMatrixWorld();
}
function E_decor(dt) { for (const m of B.ailes) { m.rotation.z += dt * m.v; m.maj(); } }
function dessine(dt) { for (const k in A.modeles) A.modeles[k].maj(); R.majMonde(dt); const h = J.h, c = R.camera.position, d = J.mode === 'titre' || J.mode === 'heros'; if (d) { R.camera.getWorldDirection(cine); cine.multiplyScalar(14).add(c); cine.y = M.hauteur(cine.x, cine.z); } else cine.set(h.x, h.y, h.z); R.image(dt, cine); }
// Netteté automatique : descend vite, remonte en attendant de plus en plus longtemps après chaque échec.
function mesure(reel) {
  mes.n++; mes.t += reel; if (mes.t < 1) return; mes.ips = mes.n / mes.t; mes.n = 0; mes.t = 0; const e = $('#ips'); e.textContent = options.ips ? `${Math.round(mes.ips)} i/s · ${Math.round(R.qualite.echelle * 100)} % · ${(R.renderer.info.render.triangles / 1000 | 0)} k` : ''; if (!R.qualite.auto || J.mode !== 'jeu') return;
  if (mes.ips < 50) { mes.chute++; mes.monte = 0; if (mes.chute >= 2) { mes.chute = 0; if (R.qualite.echelle > .56) { R.qualite.echelle = Math.max(.55, R.qualite.echelle - (mes.ips < 36 ? .16 : .09)); if (mes.dm) mes.att = Math.min(90, mes.att * 2); mes.dm = 0; R.taille_(); } else if (R.qualite.niveau > 0 && mes.ips < 40) { R.qualite.niveau--; regle(); R.taille_(); } } }
  else { mes.chute = 0; if (mes.ips > 57 && R.qualite.echelle < 1 && ++mes.monte > mes.att) { mes.monte = 0; mes.dm = 1; R.qualite.echelle = Math.min(1, R.qualite.echelle + .08); R.taille_(); } }
}
window.__aw = { J, S: () => S, R, M, A, B, F, E, UI, cam, cmd, entre, choix, step(n = 1, dt = 1 / 60) { for (let i = 0; i < n; i++) { pas(dt); if (J.h) J.h.a.mod.maj(); } }, dessine, mes, essaiPresse: pousse, G, HEROS, Fu, change: id => { S.heros = id; calcule(); J.h.prend(id); J.h.pv = J.stats.pvM; UI.boutons(); }, recalcule: calcule, tire, prend };
demarre().catch(e => { console.error(e); const p = $('#chargement p'); if (p) p.textContent = /WebGL|context/i.test(e.message) ? 'Ton navigateur bloque l’affichage 3D (WebGL 2).' : 'Chargement interrompu. Recharge la page.'; });
if ('serviceWorker' in navigator && location.protocol === 'https:') addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => { }));
