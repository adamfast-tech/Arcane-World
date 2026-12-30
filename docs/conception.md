# Conception

## Intention

Un jeu d'action en monde ouvert, court à apprendre : courir, frapper, esquiver, choisir une carte. Aspect peint : aplats, trait d'encre, herbe dense, nuages ronds. Tout est original : noms, personnages, modèles, icônes.

## Monde

- Grille de relief : 769 × 769 points, un tous les 2 m (`js/monde.js`). Origine au centre, nord = −z.
- `SITES` : position, type et région de chaque lieu. `ROUTES` et `RIVIERE` : tracés. Les changer suffit, le relief suit.
- Six régions, chacune avec couleurs, brume, créatures, musique.
- Un jour dure environ 10 minutes. La nuit, les créatures sont plus nombreuses.

## Lieux

| Type | But | Récompense |
|---|---|---|
| nexus | briser les cristaux puis le cœur | niveau, éclats |
| captifs | battre les gardes, ouvrir la cage | niveau, habitant sauvé |
| lanterne | garder la flamme allumée | niveau, éclats |
| porte | l'éveiller | voyage depuis la carte |
| boss | sauver les autres lieux de la région, puis défier | Sceau |
| faille | descendre le plus bas possible | éclats, record |

## Combat

- Zone rouge au sol = coup annoncé. Le remplissage indique le moment.
- Esquive juste avant le coup : temps ralenti et bonus.
- Une barre jaune sous la vie : la posture. Vide, l'ennemi est sonné.
- Rang de style de D à Z, selon la variété et la série de coups.
- Niveau des créatures selon la région : Prairies 1, Bois 6, Ambre 12, Marais 18, Pics 24, Cœur 30.

## Classes et pouvoirs

- Sept classes (`js/classes.js`), six pouvoirs et deux ultimes chacune. Un pouvoir a deux variantes, qui changent son effet, pas seulement ses chiffres.
- Roue des sorts, comme dans Arcane Fracture : appui bref = lancer. Second appui maintenu juste après = la roue s'ouvre, le temps ralentit. Glisser vers un pouvoir, plus loin = l'autre variante, relâcher = il est équipé et lancé.
- Maintenir le premier appui charge le pouvoir (deux paliers).
- `REGLE` dans `pouvoirs.js` : force de chaque variante. Mesure visée : dégâts par seconde de recharge comparables entre pouvoirs d'attaque ; les pouvoirs de soutien frappent moins.
- Fusions (`js/fusions.js`) : chaque école laisse une marque. Une école différente sur la marque déclenche une des 21 fusions.

## Monture

Le Cerf blanc s'appelle hors combat, les pieds au sol, sauf dans un lieu en cours et dans la Faille. Un coup donné depuis la selle le fait charger seul et remet le héros à terre.

## Faille d'Écho

- Étages sans fin dans les arènes des Gardiens (`js/faille.js`). Vagues, puis une carte d'Écho et deux portails : descendre ou sortir.
- Une anomalie par étage : foule, géants, orage, Surge, sang, braises. Un Gardien tous les cinq étages.
- Les Échos pris dedans disparaissent à la sortie. Sortir rend tout le butin, mourir la moitié. Le record est gardé.

## Échos

28 cartes, sept écoles (feu, givre, foudre, nature, ombre, arcane, lumière), trois niveaux chacune, dans `js/echos.js`. Mort : la moitié est perdue, niveau et forge restent.

## Image

- Couleurs calculées directement dans l'espace de l'écran, sans courbe de tons.
- Canal alpha = masque : 0 rien, 0,25 trait d'encre permis, au-delà de 0,3 lueur.
- Deux cartes d'ombre : 28 m à chaque image, 125 m toutes les huit images.
- Arbres : modèle complet près de la caméra, version allégée au loin (`allege` dans `rendu.js`).
- Trois niveaux de qualité et une netteté réglée seule selon la fluidité (`mesure` dans `main.js`).

## Essais

- `node tools/essais/robot.mjs epeiste 5 bois` : un robot joue la région et note durée, vie mini et morts, avec des pouvoirs tirés au sort.
- `node tools/essais/robot.mjs mage 5 faille .6 10` : pareil dans la Faille, au niveau 10.
- `node tools/essais/reel.mjs <dossier> 1` : vraie partie au doigt, sauvegarde, reprise, mort.
- `?essai` dans l'adresse coupe la boucle et la sauvegarde, pour les captures.
