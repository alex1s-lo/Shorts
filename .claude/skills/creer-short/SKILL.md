---
name: creer-short
description: Crée un ou plusieurs Shorts nostalgie Fortnite à partir d'une vidéo source analysée (briefs/<id>_NN.json), et les monte si l'agent tourne sur le PC. À utiliser quand on demande de créer, faire, monter ou proposer des Shorts pour une vidéo, ou de traiter la file.
---

# Créer un Short

**But : le maximum de vues. Levier n°1 : la nostalgie** (« qu'est-ce qui va faire dire *je me souviens* ? » :
date, saison, lieu, objet ou mode disparu, son d'époque, skin rare). Pas exclusif : si pour ce clip un autre
angle a plus de chances (moment drôle, action folle, trend du moment), le prendre et dire pourquoi dans `rationale`.

**Jamais sa voix ni son pseudo.** C'est à toi de choisir, Short par Short, la meilleure façon (l'utilisateur
te laisse décider, mais chaque choix doit être réfléchi et expliqué dans `rationale`) :
- **Son** (`voice`), par ordre de préférence :
  1. `keep` : choisir un passage **où personne ne parle** (regarder les horodatages de `transcription.txt`) ;
     le son d'époque intact est le plus nostalgique. Le validateur refuse `keep` si on parle dans le passage.
  2. `remove` : le moment est parfait mais on y parle ; Demucs retire les voix (vérifier au montage qu'il ne
     reste rien d'audible).
  3. `mute` : beaucoup de paroles, ou son du jeu sans intérêt ; le Short repose sur le son ajouté dans l'appli.
- **Pseudo** (`hide`, `game_crop`) : le coin haut gauche est flouté par défaut ; regarder chaque image du
  passage (fil d'éliminations, liste d'escouade, écran de victoire, spectateurs) et ajouter une zone `hide` ou
  recadrer avec `game_crop` (recadrer aussi agrandit le jeu : souvent le meilleur des deux).
- Pas de `voiceover`. Ses paroles d'époque peuvent devenir du **texte** traduit, jamais du son.

**Langue : anglais** pour tout ce qui est publié (hook, textes, sous-titres, question, titre, description,
hashtags). Ta voix d'époque en français est sous-titrée en anglais (`captions: "auto"` traduit, ou liste
manuelle traduite par toi). **Ordre : chronologique**, la plus vieille vidéo `analyzed` d'abord.

Entrée : un id vidéo à l'état `analyzed` (sinon le premier de `python -m shorts.queue` à cet état : la file est triée du plus vieux au plus récent).

## Boucle d'apprentissage
Si le Short vient d'une recette de `docs/POLITIQUE.md`, la respecter et la citer dans `rationale`. Toujours
remplir `hook_type` et `ending` (question / boucle / sèche) : sans eux, on n'apprend rien de ce Short.

## Leçons de l'étude des 48 Shorts (docs/ETUDE.md, 13/12/2026)
- **Jamais de noir, d'image fixe ou de silence au début** : c'est ce qui a tué les Shorts nostalgie ratés du corpus.
- **Zéro creux** : pas 1 s sans son ni changement. Sans voix, on raconte avec `narration` (texte mot à mot, 2-3 mots/s).
- **Une phrase = un nouveau plan** (adieu à chaque lieu, compilation complète) ; moment fort à 70-90 %, fin sèche 1-2 s après.
- Montage OG sur un son tendance, coupes sur les temps (`beat`) : le format nostalgie qui marche pour les petites chaînes.
- Clip exceptionnel : brut, sans texte qui gêne, le titre porte la promesse et le clip la tient.
- Question de souvenir à la fin (les commentaires de souvenirs = le moteur).

## Leçons déjà apprises (13/12/2026, premiers rendus jugés « pas à la hauteur » par l'utilisateur)
- **Image du jeu grande** : `game_crop` ≈ `{"x": 0.2, "w": 0.6}` (le perso est au centre en vue 3e personne) ;
  une bande de jeu fine au milieu d'un fond flou fait amateur.
- **Action dès 0,2 s**, pas de course vers l'action ; couper les temps morts au milieu ; 10-25 s suffisent.
- **Montage multi-vidéos** (`segments[].id`) : le format n°1 des Shorts nostalgie = plans de 2-3 s d'époque
  (bus, planeur, lieux disparus, armes, victoire) sur une musique sentimentale ajoutée dans l'appli.
  Ne pas hésiter à combiner plusieurs vidéos plutôt que d'étirer un seul clip moyen.

## Leçons de la veille (15/12, docs/ETUDE.md section 7)
- **OLD vs NEW** est le format nostalgie n°1 de la veille (« vs » x10,7) : `layout: "versus"` dès que deux
  passages montrent la même chose à deux époques (lieu, saison, jour/nuit). Étiquettes courtes, pas de hook écrit.
- Nos images sont l'original : « old » / « OG » / la date dans le titre. Question de débat en fin (prendre parti).

## Le test du scrolleur (avant de valider, à chaque Short)
Relire chaque texte à l'instant où il s'affiche, comme un accro du scroll et pas comme l'auteur : parle-t-il
de l'image à cet instant ? un seul texte à lire à la fois ? aucune redite (badge, hook, titre) ? aucun mot
passe-partout ? l'angle est-il montré par l'histoire plutôt qu'écrit en morale ? Règles : docs/PLAYBOOK.md
section 7. `brief check` signale les chevauchements, les mots passe-partout et les redites du badge.

## Penser comme un monteur pro (à chaque Short)
Avant d'écrire le JSON, écrire le **storyboard** (`timeline`) seconde par seconde et, pour chaque tranche,
répondre : *pourquoi quelqu'un qui scrolle resterait-il ici ?* Si la réponse est « il attend », couper.
- 0-1,5 s : quelle image en mouvement + quel texte ouvrent une boucle ?
- toutes les 2-4 s : quel changement (coupe, zoom, texte, bruitage) relance le regard ?
- la récompense est-elle vers 70-85 % ? la fin donne-t-elle envie de revoir (boucle) ou de commenter ?
- le son : son du jeu sans voix + son de l'appli ; si montage, coupes calées sur le BPM du son (`beat`).
- chaque effet est-il motivé par le jeu ? (sinon c'est du slop : l'enlever)
Outils : docs/PLAYBOOK.md section 3 (zooms, shakes, flashes, sfx, auto_sfx, caption_style, beat, styles
`tiktok`/`label`/`pop`).

## 1. Se mettre dans le contexte (toujours)
- Lire `docs/BOITE_A_IDEES.md` : une idée de l'utilisateur en attente colle-t-elle à cette vidéo ? Si oui,
  l'utiliser, mettre `"idee": "U-NNN"` dans le brief et remplir la colonne « Short(s) » de la boîte.
- Lire `docs/PLAYBOOK.md`, `docs/STRATEGIE.md` (sections 3, 3 bis et 4), `docs/HOOKS.md`,
  `docs/TITRES.md`, `docs/MUSIQUE.md`, `docs/TENDANCES.md` (tendances de la semaine).
- `python -m shorts.anniversaires --days 14` : un anniversaire proche colle-t-il à cette vidéo ?
- Lire `docs/BILAN.md` s'il existe : **ce qui a marché chez nous prime sur tout le reste.**
- Lire `docs/ETUDE.md` s'il existe (leçons tirées des Shorts qui marchent).
- Lire `docs/MEMOIRE.md` (mémoire cumulée de toutes les veilles) : mots de titre, sons, durées qui se
  **confirment semaine après semaine** chez les Shorts qui explosent. S'en servir pour le titre, la durée et
  l'angle ; dire dans `rationale` quel code de la mémoire le Short applique (ou pourquoi il s'en écarte).
- Lister les briefs existants (`briefs/`) : séries et hooks récents, pour varier.
- Lire la ligne de la vidéo dans `docs/IDEES.md` et `queue.json` (note), et `catalog.json` (titre, date).

## 2. Regarder la vidéo (par ses images)
- `analysis/<id>/analysis.json` : durée, coupes, moments bruyants, `meta`.
- **Ouvrir chaque `apercu_NN.jpg`** (une image toutes les N s, horodatée). Noter : lieux reconnaissables,
  skins, armes, objets disparus, événements (ciel, fusée, météorite), écran de victoire, temps morts.
- Ouvrir les `mNN.jpg` des moments bruyants (5 images autour du pic).
- **Monter à la demi-seconde** : ouvrir les `detail_<début>-<fin>.jpg` (une image toutes les 0,5 s) du
  passage choisi. S'il n'y en a pas : ajouter `{"id", "start", "end"}` dans `data/demandes_planches.json`
  (le PC les fabrique au prochain `pc/cycle.py`) et écrire le brief une fois les planches arrivées.
  Placer zooms, tremblements, flashs, bruitages et textes sur l'image exacte (kill, explosion, bannière).
- Lire `transcription.txt` s'il existe (ta voix d'époque = or pour un hook ou un sous-titre).
- Dater : `shorts.seasons.season_for(date)` et `events_near(date)` ; la date de mise en ligne peut être
  postérieure à la partie : se fier aussi aux indices visuels.

## 3. Choisir
- 1 à 3 moments **qui méritent un Short**. Mieux vaut 1 excellent que 3 moyens.
- Pour chacun, choisir la série (`souvenir`, `devine`, `disparu`, `premier`, `moment`) d'après ce que
  l'image offre, et en respectant le plan de la semaine (`docs/STRATEGIE.md` section 5).

## 4. Écrire le brief `briefs/<id>_NN.json` (format : `docs/BRIEF.md`)
- Début **juste avant l'action** ; l'image à 0,2 s doit déjà accrocher.
- Hook vrai et précis (inspiré de `docs/HOOKS.md`, jamais copié à l'identique) ; `hook_type` rempli.
- 15-35 s ; `zooms` sur le moment clé ; `hold` + ralenti si une image mérite d'être figée.
- **Seul le pseudo de l'utilisateur est caché** (choix du 14/12) : ceux des potes (au-dessus du coéquipier) et des
  autres joueurs (message « K.-O. / éliminé <ennemi> ») peuvent rester ; ne pas sacrifier un bon passage pour eux.
  Son pseudo à lui : liste d'escouade (haut gauche), fil d'éliminations (bas gauche), écran de fin / spectateur.
  Un pseudo qui n'apparaît qu'un instant : `hide` avec `start`/`end`.
- Pseudos : `hide` (coin haut gauche par défaut, + fil d'éliminations `{0,.62,.32,.20}` dès qu'il y a un kill) ; `game_crop` agrandit aussi le jeu.
- `badge: "auto"` sauf en série `devine` ; `look: "vhs"` pour `souvenir`/`disparu` par défaut.
- `end_question` adaptée ; `title` écrit pour la recherche (≠ hook, voir TITRES.md) ; 3-5 `hashtags`.
- Son : garder le son du jeu (sans voix) ; `music: {"mood": ...}` = **toujours rempli** (nostalgie, epique, fun,
  tension, chill) : la musique libre de droits est intégrée au fichier, l'utilisateur n'ajoute rien à la main.
  Pas de `sound_in_app` (les sons tendance sous droits ne peuvent pas aller dans le fichier ; voir docs/MUSIQUE.md).
- `timeline` (storyboard) et effets du monteur (PLAYBOOK section 3), chacun motivé.
- `rationale` : pourquoi ce moment, ce hook, l'angle (nostalgie ou autre, pour le maximum de vues),
  et la note /10 prévue (grille STRATEGIE section 4).
- `python -m shorts.variete` : si une option domine (look, cadre, fin…), en choisir une autre quand le clip s'y prête,
  et ne pas reprendre les images d'un autre Short.
- `python -m shorts.brief check` : zéro erreur ; **traiter tous les avertissements** (« rien ne change
  entre … » = swipe probable : corriger).

## 5. Monter et contrôler (seulement si tu tournes sur le PC)
- `python pc/render.py --draft briefs/<short>.json` puis **ouvrir `renders/<short>_draft.jpg`**.
- Version finale : le contrôle qualité automatique écrit `docs/controle/<short>.md` (note /10, début mou,
  images immobiles, voix encore audible, volume, boucle). **< 8 : corriger le brief et refaire.**
- Hors PC (cloud) : après le passage de `pc/cycle.py`, lire `docs/controle/<short>.md`, regarder
  `<short>_detail.jpg` (le Short entier, toutes les 0,5 s) et `<short>_son.png` (bande bleue = voix :
  doit être vide). Puis skill **spectateur** : verdict et corrections du brief.
- Version finale : `python pc/render.py briefs/<short>.json`, puis `python pc/package.py <short>`.

## 6. Terminer
- `python -m shorts.queue set <id> briefed` (ou `rendered` si monté).
- Commit + push (`briefs/`, `queue.json`).
- Résumé à l'utilisateur, simple : pour chaque Short, le hook, l'angle, la durée, la note /10 et le son à
  ajouter dans l'appli. **Ne jamais publier sans son accord.**
