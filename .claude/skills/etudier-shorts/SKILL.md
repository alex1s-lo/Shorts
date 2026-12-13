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
- `meta.json` (vues, vues/jour, abonnés, durée, nb de plans, durée moyenne d'un plan, part de parole,
  son/musique, profil sonore), `transcription.txt`, `commentaires.txt` (les plus aimés).
Le haut du classement (≥ 100 k vues) **et** quelques Shorts moyens (10-50 k) : comparer les deux.

## 1. Regarder chaque Short (tous, pas un échantillon)
Ouvrir **toutes** les images de chaque Short et lire ses fichiers. Écrire `study/<id>/fiche.md` :
- **0 à 0,5 s** : qu'est-ce qu'on voit exactement ? (action, visage, texte, écran reconnaissable, zoom)
- **Texte à l'écran** : mot pour mot, taille, position, couleur, police (grasse ? contour ?), durée.
- **Hook** : visuel / texte / voix ; type (date, question, défi, chiffre, POV, « only OGs… », émotion).
- **Montage** : nombre de plans, durée moyenne, où est le moment fort (en s), transitions, zooms,
  ralentis, effets (et s'ils servent ou décorent), plein écran ou fond flou, place de l'image du jeu.
- **Son** : musique (laquelle ? `track`/description), son du jeu, voix (part de parole), synchro des
  coupes sur la musique (comparer les plans au profil sonore).
- **Fin** : boucle vers le début ? question ? coupure sèche ? écran de victoire ?
- **Commentaires** : de quoi parlent les plus aimés (souvenir perso, débat de saison, blague, correction) ?
  → c'est ce qui fait réagir, donc ce que l'algorithme récompense.
- **Pourquoi ça a marché** (1 phrase) et **ce qui le ferait moins bien marcher**.

## 2. Comparer et compter
- Normaliser : vues/jour et vues/abonné (un petit compte à 300 k vaut plus qu'un gros à 2 M).
- Pour chaque motif (ex. « plein écran », « texte en haut, blanc contour noir », « plan < 1,5 s »,
  « musique sentimentale », « fin en boucle »), compter combien de Shorts du haut **et** du milieu l'ont.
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
