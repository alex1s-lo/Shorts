# Playbook : fabriquer un Short comme un monteur pro

À relire par l'agent **avant chaque brief**. Ordre d'autorité : **nos chiffres** (docs/BILAN.md) >
**l'étude des Shorts qui marchent** (docs/ETUDE.md, study/) > ce playbook (savoir de monteur, à confirmer).
Chaque règle a son outil dans le brief (docs/BRIEF.md) et, quand c'est mesurable, son contrôle
automatique (`python -m shorts.brief check`, `pc/qc.py`).

## 0. Ce qu'on vend
Un souvenir partagé par des millions de joueurs (Fortnite 2018-2019), montré avec de **vraies parties
d'époque**, sans voix ni pseudo, en anglais. Notre avantage sur 90 % des chaînes nostalgie : ce n'est pas
de la capture YouTube recyclée, ce sont des parties authentiques, datées, jamais vues.

## 1. Les 0,0-1,5 premières secondes (le seul moment où on choisit de rester)
**Prouvé par l'étude (docs/ETUDE.md) :** les 2 Shorts nostalgie du corpus qui ont raté s'ouvraient sur du noir,
une image fixe ou du silence. Leurs commentaires étaient pourtant très nostalgiques : le sujet plaisait,
c'est l'ouverture qui a fait partir les gens. `pc/qc.py` retire 1,5 point pour un début noir, figé ou muet.
- **Image 0 = déjà du mouvement** : action en cours, pas de menu, de lobby, de noir, de bus immobile.
  `pc/qc.py` signale un début plus calme que le reste.
- **Texte dès 0 s, 8 mots max**, qui ouvre une boucle (promesse, date, question, défi) :
  « This was Fortnite in February 2018 », « Nobody remembers this mode », « Day 1 of Tilted Towers ».
  Un hook qui se lit en 1 seconde. Promesse vraie (sinon swipe + commentaires négatifs).
- **Son dès 0 s** : jamais de silence au départ. Un `riser` ou `whoosh` peut porter l'entrée.
- Style de texte : `hook` (blanc contour noir) ou `tiktok` (noir sur bandeau blanc, look natif de l'appli,
  moins « produit »). Il apparaît en pop (animation automatique).

## 2. Structure : tension puis récompense, puis boucle
`0-1,5 s` hook · `1,5-5 s` contexte (où, quand, pourquoi c'est rare) · milieu qui monte · **récompense
vers 70-85 % de la durée** (kill final, victoire, révélation) · fin qui boucle.
- **Durée** : 8-20 s pour un moment unique ; 20-30 s pour un montage ; plus long seulement si ça monte.
  Sur Shorts, un Short revu deux fois vaut mieux qu'un Short long regardé à moitié.
- **Zéro creux sonore** (le code le plus net de l'étude : moins de 1 s de blanc pour 13 des 18 Shorts du haut, 2 sur 8 au milieu).
  Sans voix, ce qui porte : son du jeu + bruitages + son de l'appli + **texte mot à mot** (`narration`).
- **Une phrase = une nouvelle chose à voir** (format « adieu à chaque lieu ») : chaque idée du texte arrive
  avec un nouveau plan.
- **Moment fort vers 70-90 %, coupe sèche 1-2 s après** (J-Yjyr6OM4Y : pic à 89 %, fin 2 s après).
- **Longueur** : 30-45 s seulement si chaque seconde porte (narration continue ou montage sur un son).
- **Relance du regard toutes les 2-4 s** : coupe, zoom, texte, effet. Le validateur avertit au-delà de 4 s
  sans changement ; `pc/qc.py` repère les images immobiles plus de 2,5 s.
- **Coupe tout ce qui n'est pas indispensable** : course, loot, construction sans enjeu. Accélérer (`speed`
  1.5-2) plutôt que montrer en temps réel un trajet nécessaire.

## 3. La boîte à outils du monteur (champs du brief)
| Effet | Quand | Champ |
|---|---|---|
| Punch-in (zoom rapide 12-20 %) | kill, objet rare, détail de l'époque | `zooms` |
| Tremblement + boom | explosion, kill décisif, chute | `shakes` (+ `boom` auto) |
| Flash blanc | coupe sur un impact, révélation | `flashes` |
| Ralenti + image figée | le moment qui mérite d'être regardé | `speed` 0.5, `hold` |
| Whoosh / hit / ding / riser / tape | transitions, impacts, révélation, montée, retour en arrière | `sfx`, `auto_sfx` |
| Texte raconté mot à mot (remplace la voix off) | souvenir, adieu, histoire : 2-3 mots/s | `narration` |
| Sous-titres 1-2 mots, gros | texte raconté, paroles d'époque traduites | `caption_style: "pop"` |
| Coupes sur le rythme du son | montages : chaque plan change sur un temps | `beat: {bpm, offset, every}` |
| Bandeau discret | contexte (« Season 3 · Feb 2018 », « Tilted Towers ») | style `label` |
**Chaque effet doit être motivé par ce qui se passe dans le jeu.** Un effet sans raison = du slop.
Repère : 1 effet fort toutes les 3-5 s au maximum, bruitages à volume bas (0.3-0.6).

## 4. Son
- **Le son du jeu de 2018 est notre son le plus nostalgique** (bus, planeur, pioche, Victoire royale) : le
  garder audible (sans voix : `voice: remove`).
- Son tendance **ajouté dans l'appli** à la publication (`sound_in_app`), volume 10-20 %, jamais dans le
  fichier (droits). Pour les montages : choisir le son, noter son BPM, caler les coupes (`beat`) et dire
  dans `sound_in_app` à partir d'où démarrer le son.
- Nostalgie : sons « sentimentaux » (piano, versions ralenties, chansons de 2018) ; action : sons à drop,
  le moment fort tombe sur le drop.

## 5. Image
- Jeu **grand** : `game_crop` ≈ `{"x": 0.2, "w": 0.6}` en `blur`, ou `fill` si l'action est centrée.
- Pseudo et noms flous (`hide`) : coin haut gauche, fil d'éliminations, « You eliminated … ».
- Look VHS pour les souvenirs (date caméscope = la date vraie de la partie) ; `clean` pour l'action pure.
- Rien d'important sous 1600 px ni à droite entre 900 et 1700 px (boutons des applis) : géré par le rendu.

## 6. Fin et boucle
- Pas d'outro, pas de « abonne-toi ». La dernière image doit donner envie de revoir ou de commenter.
- **Boucle** : finir sur une image ou une phrase qui se raccorde au début (même lieu, phrase coupée qui
  reprend au hook). `pc/qc.py` mesure la ressemblance première / dernière image.
- `end_question` qui fait raconter un souvenir (« Where did you land in Season 3? ») : les commentaires
  de souvenirs perso sont le moteur des Shorts nostalgie.

## 7. Anti-« IA slop » (ce qui fait fabriqué, donc swipé)
- Pas de voix de synthèse, pas de « Wait for it », « You won't believe », « Did you know » génériques.
- Pas de texte qui répète ce qu'on voit déjà ; pas de mur de texte ; pas d'emojis plaqués.
- Pas de musique épique plaquée sur un moment banal ; pas d'effets à chaque seconde.
- Pas de faux souvenirs : n'affirmer une date, un lieu, un événement que s'il est vrai et vérifié.
- Garder les imperfections authentiques de l'époque (HUD, graphismes PS4) : c'est la preuve que c'est vrai.

### Le test du scrolleur (à faire sur chaque Short, texte par texte)
Se mettre à la place de quelqu'un qui scrolle depuis 40 minutes, pouce prêt à glisser, et non à la place de
celui qui a fait la vidéo. Pour chaque texte à l'écran, à l'instant où il apparaît :
- **Est-ce qu'il parle de ce qu'on voit à cet instant ?** Sinon c'est du texte hors sujet : on le retire.
- **Un seul texte à lire à la fois.** Deux phrases en même temps = aucune n'est lue (`brief check` le signale).
- **Le spectateur l'aurait-il pensé lui-même ?** « Goodbye, Tilted Towers » oui ; « Faster storm. Shorter
  games. » non : c'est une fiche wiki. Parler depuis son souvenir à lui, pas depuis une notice.
- **Aucune info en double** (badge, hook, narration et titre qui disent tous « 2019 »).
- **Pas de mot passe-partout** (« Wait... », « No way », « Insane ») si rien de surprenant n'arrive à l'image.
- **L'angle se montre, il ne se dit pas.** Une idée comme « le jeu était plus fun quand on pouvait faire
  ami-ami avec un ennemi » ne s'écrit pas en morale à l'écran : on raconte l'histoire (rencontre, trêve,
  chute) et c'est le spectateur qui conclut, dans les commentaires. Au plus une phrase sobre à la fin.
- **Il a envie de voir quoi ?** Une promesse au début (tension, souvenir, question) et sa récompense
  avant la fin. Si la réponse à « pourquoi rester ici ? » est « il attend » : couper.

## 8. Titre, description, hashtags (docs/TITRES.md)
Titre ≤ 60 caractères, en anglais, avec « Fortnite » + année ou saison, différent du hook. Description :
une phrase de contexte + lien vers la partie complète. 3-5 hashtags (`#fortnite #shorts #fortniteog` + 1-2
spécifiques).

## 9. Publier et mesurer
- 1 Short par jour, même créneau ; le même fichier sur les 3 plateformes (jamais le fichier avec filigrane).
- Répondre aux premiers commentaires dans l'heure (relance l'algorithme).
- `python pc/stats.py add <short> <lien>` après publication ; les vues se relèvent toutes seules ensuite.
- Juger avec « Viewed vs swiped away » (YouTube Studio) : c'est la note du hook. Comparer à **notre médiane**.

## Nos chiffres
*(Rempli par la skill `bilan` dès qu'on a au moins 3 Shorts par format. Vide pour l'instant.)*
