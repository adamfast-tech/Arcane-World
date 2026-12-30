# Arcane World

Jeu d'action en monde ouvert, à la troisième personne, dans Valdrune, le monde d'Arcane Surge.

**Jouer : https://adamfast-tech.github.io/Arcane-World/** (iPhone, Android, ordinateur, manette)

Sur iPhone : tiens le téléphone à l'horizontale. Partager, puis « Sur l'écran d'accueil » donne le plein écran.

## Le jeu

- Une île de 1,5 km : Havre-Aube, les Prairies, le Bois des Lucioles, les Collines d'Ambre, les Marais Murmurants, les Pics Gelés, le Cœur du Surge.
- Sept classes : Épéiste, Archer, Chevalier, Mage, Nécromancien, Clerc, Berserker. On en change quand on veut, depuis le menu Pause.
- 42 pouvoirs, deux variantes chacun. Deux équipés à la fois, plus un ultime au choix parmi deux.
- 21 fusions : deux écoles de magie différentes sur le même ennemi déclenchent un effet propre.
- Le Cerf blanc, une monture.
- La Faille d'Écho, au sud du village : des étages sans fin, une anomalie par étage, un Gardien tous les cinq.
- Des lieux à sauver : briser les nexus, libérer les captifs, tenir la lanterne, puis défier le Gardien de la région.
- Cinq Gardiens. Quatre Sceaux ouvrent la route de Morvaen, le Roi Éclipsé.
- À chaque niveau, une carte d'Écho sur trois. À la mort, la moitié des Échos est perdue.
- Forge, runes, coffres, stèles, courants d'air, voyage entre les Portes, jour et nuit.

La partie se garde toute seule dans le navigateur. Un joueur, pas de compte, rien n'est envoyé.

## Commandes

| Action | Clavier et souris | Téléphone | Manette |
|---|---|---|---|
| Se déplacer | ZQSD, WASD ou flèches | pouce gauche | stick gauche |
| Regarder | souris | glisser à droite | stick droit |
| Attaquer, maintenir pour le coup puissant | clic | bouton arme | X |
| Esquiver | Maj | flèche | B |
| Sauter, maintenir pour planer | Espace | flèche vers le haut | A |
| Pouvoirs, ultime | A, E, R | boutons | LB, RB, RT |
| Roue des sorts | appuyer, puis rappuyer et maintenir A ou E, viser à la souris, relâcher | appuyer, puis rappuyer et maintenir, glisser, relâcher | pareil avec LB ou RB, viser au stick droit ; l'autre bouton change de variante |
| Monter le Cerf blanc | H | bouton cerf | croix, bas |
| Boire une fiole | C | fiole | LT |
| Agir | F | bouton | clic stick |

## Le code

HTML, CSS et JavaScript sans compilation. Three.js 0.187 pour l'affichage. Pour lancer en local : `python3 -m http.server`, puis http://localhost:8000.

- `js/` : le jeu. `monde.js` (relief, lieux), `rendu.js` et `shaders.js` (image), `heros.js`, `ennemis.js`, `evenements.js`, `echos.js`, `ui.js`.
- Classes : `classes.js` (identité), `styles.js` (coups), `pouvoirs.js`, `ultimes.js`, `fusions.js`, `gestes.js` (roue), `grimoire.js` (choix), `allies.js`, `objets.js`, `monture.js`, `faille.js`.
- `tools/art/` : tous les modèles 3D et textures sont fabriqués par code. `python3 tools/art/fabriquer.py` les refait.
- `tools/essais/` : `jeu.mjs` (captures), `robot.mjs` (un robot joue une région), `reel.mjs` (vraie partie, sauvegarde, reprise).
- `docs/conception.md` : choix et règles.

Après un changement dans `assets/`, augmenter `VERSION` dans `sw.js`.

## Licences

Three.js : MIT (`js/lib/LICENCE-three.txt`). Polices Grenze et Grenze Gotisch : OFL (`assets/LICENCE-polices-OFL.txt`). Musiques et sons : repris d'Arcane Fracture et d'Arcane Surge ; musiques jouées avec la banque FluidR3 GM (Frank Wen, MIT).
