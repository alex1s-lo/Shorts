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

## Leçons déjà apprises (13/12/2026, premiers rendus jugés « pas à la hauteur » par l'utilisateur)
- **Image du jeu grande** : `game_crop` ≈ `{"x": 0.2, "w": 0.6}` (le perso est au centre en vue 3e personne) ;
  une bande de jeu fine au milieu d'un fond flou fait amateur.
- **Action dès 0,2 s**, pas de course vers l'action ; couper les temps morts au milieu ; 10-25 s suffisent.
- **Montage multi-vidéos** (`segments[].id`) : le format n°1 des Shorts nostalgie = plans de 2-3 s d'époque
  (bus, planeur, lieux disparus, armes, victoire) sur une musique sentimentale ajoutée dans l'appli.
  Ne pas hésiter à combiner plusieurs vidéos plutôt que d'étirer un seul clip moyen.

## 1. Se mettre dans le contexte (toujours)
- Lire `docs/PLAYBOOK.md`, `docs/STRATEGIE.md` (sections 3, 3 bis et 4), `docs/HOOKS.md`,
  `docs/TITRES.md`, `docs/MUSIQUE.md`, `docs/TENDANCES.md` (tendances de la semaine).
- `python -m shorts.anniversaires --days 14` : un anniversaire proche colle-t-il à cette vidéo ?
- Lire `docs/BILAN.md` s'il existe : **ce qui a marché chez nous prime sur tout le reste.**
- Lire `docs/ETUDE.md` s'il existe (leçons tirées des Shorts qui marchent).
- Lister les briefs existants (`briefs/`) : séries et hooks récents, pour varier.
- Lire la ligne de la vidéo dans `docs/IDEES.md` et `queue.json` (note), et `catalog.json` (titre, date).

## 2. Regarder la vidéo (par ses images)
- `analysis/<id>/analysis.json` : durée, coupes, moments bruyants, `meta`.
- **Ouvrir chaque `apercu_NN.jpg`** (une image toutes les N s, horodatée). Noter : lieux reconnaissables,
  skins, armes, objets disparus, événements (ciel, fusée, météorite), écran de victoire, temps morts.
- Ouvrir les `mNN.jpg` des moments bruyants (5 images autour du pic).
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
- `game_crop` pour masquer le pseudo (en 2018, il est souvent en bas à gauche ou dans le fil d'élimination :
  vérifier sur les aperçus).
- `badge: "auto"` sauf en série `devine` ; `look: "vhs"` pour `souvenir`/`disparu` par défaut.
- `end_question` adaptée ; `title` écrit pour la recherche (≠ hook, voir TITRES.md) ; 3-5 `hashtags`.
- Son : garder le son du jeu ; `sound_in_app` = **toujours rempli** avec un son populaire des Shorts similaires
  (`study/README.md` section « Sons », sinon docs/MUSIQUE.md et docs/TENDANCES.md) ; `music` seulement avec une piste libre de droits déjà dans `D:\FortniteShorts\musique`.
- `rationale` : pourquoi ce moment, ce hook, et la note /10 prévue (grille STRATEGIE section 4).
- `python -m shorts.brief check` : zéro erreur ; traiter les avertissements.

## 5. Monter et contrôler (seulement si tu tournes sur le PC)
- `python pc/render.py --draft briefs/<short>.json` puis **ouvrir `renders/<short>_draft.jpg`**.
- Noter le Short sur 10 (grille STRATEGIE section 4). < 7 : corriger le brief et recommencer.
- Version finale : `python pc/render.py briefs/<short>.json`, puis `python pc/package.py <short>`.

## 6. Terminer
- `python -m shorts.queue set <id> briefed` (ou `rendered` si monté).
- Commit + push (`briefs/`, `queue.json`).
- Résumé à l'utilisateur : pour chaque Short, le hook, la série, la durée, la note /10, et s'il y a une
  voix off à enregistrer (avec le texte). **Ne jamais publier sans son accord.**
