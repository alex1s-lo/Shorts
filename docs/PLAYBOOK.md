# Playbook : les règles de fabrication d'un Short

À relire par l'agent **avant chaque brief**. Les preuves sont dans [RECHERCHE.md](RECHERCHE.md) ; la plupart
des chiffres publics viennent de blogs, donc ce sont des points de départ. **La section « Nos chiffres »
(en bas) prime sur tout le reste dès qu'elle contient quelque chose.**

## 1. Les 2 premières secondes décident
- Commencer **en plein mouvement, juste avant l'action**. Couper menus, lobby, écran noir, bus, loot calme.
  Si le début est mou : retirer 1 à 2 s.
- Hook texte dès 0 s qui **promet quelque chose de précis et vrai** : une date, un lieu, un chiffre, un enjeu.
  « Mai 2018. Le jour où j'ai eu le gant de Thanos. » plutôt que « Regarde bien ».
- Test : la première seconde **sans le son** arrête-t-elle le scroll ?

## 2. Rythme et durée
- **15 à 35 s** par défaut. Plus long seulement si l'histoire monte en tension.
- Aucun temps mort > 2 s : couper ou enchaîner 2 segments.
- **Punch-in zoom** 15-20 % sur le moment clé, **ralenti** (`speed` 0.5) sur l'action décisive,
  **image figée** (`hold`) sur l'image qui mérite d'être regardée (révélation, victoire, objet disparu).
- **Fin qui relance** : question aux commentaires, réponse révélée, ou coupe nette qui boucle. Pas d'outro.

## 3. Lisibilité verticale
- `blur` par défaut : le jeu entier reste lisible, fond flouté. Pour agrandir le jeu, rogner les côtés avec
  `game_crop` (`"x": 0.12, "w": 0.76`) si l'action est au centre. `fill` (plein écran) si l'action est
  centrée et qu'aucune info utile n'est sur les bords.
- Masquer le pseudo et toute info perso (`game_crop`).
- Textes : 4 à 10 mots, gros, contour noir. Les zones sûres des 3 plateformes sont appliquées automatiquement.

## 4. La nostalgie : notre angle
- **Ce qui déclenche** : un lieu disparu (Tilted, Retail…), un mode qui n'existe plus (Thanos, Blitz), un
  événement vécu par tous (fusée, cube, volcan, The End), un skin d'époque, un son culte, une date.
- **Le dire tout de suite** : date dans le hook ou badge auto ; look VHS pour la série souvenir.
- **Contexte de fin 2026** : Fortnite OG a fermé le 5 décembre 2026 et ne revient pas avant fin 2027.
  Le manque est frais : « ce qu'on a perdu » est un angle fort.
- **Notre avantage** : ce sont TES parties, datées, avec ton histoire. Le dire (« mon premier top 1 »).

## 5. Originalité (monétisation et recommandation)
- YouTube juge la chaîne entière : les clips de gameplay brut sans apport peuvent être classés « contenu
  réutilisé ». Chaque Short doit apporter quelque chose : hook, contexte, montage, question, **voix**.
- La voix off (10-15 s, enregistrée au téléphone) est l'apport le plus fort : l'utiliser pour `premier`
  et les meilleurs `souvenir`.
- Instagram ne recommande pas les Reels avec filigrane d'une autre appli : toujours le fichier de `render.py`.

## 6. Variété obligatoire
Ne jamais réutiliser un hook ou un titre (le validateur bloque). Alterner séries, lieux, modes, durées.
Pas deux Shorts de la même vidéo source d'affilée.

## 7. Son et droits
Son du jeu de tes parties, ta voix, bibliothèque audio YouTube. **Pas de musique tendance** (Content ID).
Ne jamais laisser entendre qu'Epic soutient la chaîne.

## 8. Titre, description, hashtags
- Titre ≤ 60 caractères, reprend la promesse du hook, sans mensonge.
- Description : une phrase de contexte + lien vers la partie complète (fait automatiquement).
- 3 à 5 hashtags : `#fortnite #shorts` + `#fortniteog #nostalgie` + un spécifique.

## 9. Mesurer
« Viewed vs swiped away » et « durée moyenne regardée » (YouTube Studio), vues à 48 h et 7 jours.
Toujours comparer à **notre médiane** (`python -m shorts.learn`), jamais à un seuil de blog.

## Nos chiffres
*(À remplir par le skill `bilan` dès qu'on a au moins 3 Shorts par format. Vide pour l'instant.)*
