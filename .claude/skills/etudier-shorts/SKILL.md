---
name: etudier-shorts
description: Regarde vraiment, image par image, des Shorts Fortnite/nostalgie qui marchent (dossier study/ produit par pc/study.py) et en tire les codes concrets dans docs/ETUDE.md. À utiliser quand on demande d'apprendre, d'analyser la concurrence, de regarder des Shorts/Reels/TikTok qui font des vues.
---

# Étudier des Shorts qui marchent (pour de vrai)

But : apprendre **les codes réels** des Shorts qui font des vues, comme un monteur qui les a regardés
des dizaines de fois. Pas des généralités de blog, pas du « contenu IA » générique.

## 0. Matière
`study/` vient de `python pc/study.py --cookies-from <navigateur> [--general]` sur le PC (accord de
l'utilisateur requis, donné dans la session PC). Si c'est vide : le demander, ne pas inventer.
Pour chaque Short `study/<id>/` :
- `debut.jpg` : les 3 premières secondes, une image toutes les 0,25 s (13 images) ;
- `plans.jpg` : une image par plan (chaque coupe), dans l'ordre = le montage ;
- `fin.jpg` : les 3 dernières secondes ; `apercu.jpg` : 12 images réparties ;
- `son.png` : **le son dessiné** (Demucs sépare les pistes). Bandes de haut en bas : son total (gris),
  voix (bleu), musique + son du jeu (vert), batterie + basse = le rythme (orange). Traits rouges = coupes
  du montage, pointillés gris = temps de la musique, traits jaunes en bas = mots prononcés, graduation
  = 1 s (plus longue toutes les 5 s). 40 px = 1 s.
- `meta.json` (vues, vues/jour, abonnés, durée, nb de plans, durée moyenne d'un plan, part de parole,
  son/musique) et les mesures du son : `bpm`, `cuts_on_beat_ratio` (part des coupes à moins de 90 ms
  d'un temps), `beat_from_start` (rythme dès la 1re seconde ?), `voice_ratio` / `voice_first_s`,
  `voice_is_probably_singing` (paroles de chanson plutôt que voix off), `voice_vs_music_db`,
  `audio_hits_s` (les 5 plus gros impacts : drop, explosion, bruitage), `dead_air_seconds` (blancs),
  `sound_in_first_0_5s_db` (le son démarre-t-il fort ?), `loop_level_gap_db` (fin et début au même
  niveau = boucle sonore), `words_per_second`. Plus `transcription.txt` (voix off **ou paroles de la
  chanson** : sert à reconnaître le son) et `commentaires.txt` (les plus aimés).
Le haut du classement (≥ 100 k vues) **et** quelques Shorts moyens (10-50 k) : comparer les deux.
Les dossiers avec `veille` dans meta.json viennent de l'agent qui scrolle (`pc/scroll.py`) : ce sont des
**pépites récentes** (ce qui marche cette semaine, souvent sur de petites chaînes) : leur donner plus de poids
que les vieux succès pour les sons et les formats, moins pour les règles durables.

## 1. Regarder chaque Short (tous, pas un échantillon)
Ouvrir **toutes** les images de chaque Short et lire ses fichiers. Écrire `study/<id>/fiche.md` :
- **0 à 0,5 s** : qu'est-ce qu'on voit exactement ? (action, visage, texte, écran reconnaissable, zoom)
- **Texte à l'écran** : mot pour mot, taille, position, couleur, police (grasse ? contour ?), durée.
- **Hook** : visuel / texte / voix ; type (date, question, défi, chiffre, POV, « only OGs… », émotion).
- **Montage** : nombre de plans, durée moyenne, où est le moment fort (en s), transitions, zooms,
  ralentis, effets (et s'ils servent ou décorent), plein écran ou fond flou, place de l'image du jeu.
- **Son** (lire `son.png` + mesures, autant que les images) :
  - quelle musique ? (`track`, description, paroles dans la transcription) ; son tendance ou son du jeu ?
  - voix off ou pas ? humaine ou synthèse ? texte lu = texte à l'écran ? à quelle vitesse (mots/s) ?
  - la musique démarre-t-elle à 0 s ? le son du jeu est-il gardé dessous, à quel niveau ?
  - **le montage suit-il la musique ?** (coupes rouges sur les pointillés, `cuts_on_beat_ratio`) ;
    le moment fort (kill, victoire) tombe-t-il sur un impact / le drop (`audio_hits_s`) ?
  - blancs, chute d'énergie, bruitages ajoutés (whoosh, ding) ; la fin du son reboucle-t-elle ?
- **Fin** : boucle vers le début ? question ? coupure sèche ? écran de victoire ?
- **Commentaires** : de quoi parlent les plus aimés (souvenir perso, débat de saison, blague, correction) ?
  → c'est ce qui fait réagir, donc ce que l'algorithme récompense.
- **Pourquoi ça a marché** (1 phrase) et **ce qui le ferait moins bien marcher**.

## 2. Comparer et compter
- Normaliser : vues/jour et vues/abonné (un petit compte à 300 k vaut plus qu'un gros à 2 M).
- Pour chaque motif (ex. « plein écran », « texte en haut, blanc contour noir », « plan < 1,5 s »,
  « musique sentimentale », « fin en boucle », « coupes sur le temps », « drop = moment fort »,
  « voix off », « son du jeu gardé »), compter combien de Shorts du haut **et** du milieu l'ont.
  Un code = fréquent en haut **et** plus rare au milieu. Sinon c'est juste la norme du format.

## 3. Écrire `docs/ETUDE.md`
- Tableau : 1 ligne par Short (vues, vues/jour, durée, plans, hook, son, fin, pourquoi).
- **Les codes** : chacun avec le nombre d'exemples et 2-3 ids à l'appui.
- **Ce qu'on adopte / teste / évite**, appliqué à nos vidéos (nostalgie 2018, sans voix ni pseudo).
- **Anti-« IA slop »** : ce qui fait générique ou fabriqué dans le corpus (voix de synthèse, hooks
  passe-partout, effets gratuits, musique plaquée sans rapport, textes trop longs) → règles concrètes.
- Sons : les plus utilisés (nombre, vues cumulées) → mettre à jour `docs/MUSIQUE.md`.
- Nouveaux hooks (structures, jamais copiés mot pour mot) → `docs/HOOKS.md`.

## 4. Appliquer
- Mettre à jour `docs/PLAYBOOK.md` (codes solides, ≥ 4 exemples) et la section « Leçons » de la skill
  `creer-short`. Si un code demande une capacité que `pc/render.py` n'a pas (style de texte, transition,
  plein écran, synchro musique…), l'ajouter avec un test.
- Revoir les briefs non publiés avec ces codes.
- Commit + push. On apprend des structures ; on ne copie jamais le contenu d'un autre créateur.
