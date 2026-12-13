---
name: etudier-shorts
description: Étudie des Shorts Fortnite/nostalgie qui marchent (dossier study/ produit par pc/study.py) et en tire des leçons concrètes dans docs/ETUDE.md. À utiliser quand on demande d'apprendre, d'analyser la concurrence ou de regarder des Shorts qui font des vues.
---

# Étudier des Shorts qui marchent

Si `study/` est vide : demander à l'utilisateur de lancer sur le PC `python pc/study.py` (ou le faire si
tu tournes sur le PC), puis commit/push.

1. Lire `study/README.md` (classement par vues) et `study/index.json`.
2. Normaliser : un Short à 2 M vues sur une chaîne de 5 M abonnés vaut moins qu'un Short à 300 k sur
   une chaîne de 2 k. Regarder `views_per_day` et `views_per_follower`.
3. Pour les 15 premiers, **ouvrir `debut.jpg` puis `apercu.jpg`**, lire `meta.json` et `transcription.txt`.
   Noter pour chacun :
   - Image d'ouverture : action ? texte ? visage ? écran de jeu reconnaissable ?
   - Texte du hook (mot pour mot) et type (date, question, défi, chiffre, émotion).
   - Structure : où arrive le moment fort (s), y a-t-il une révélation, une boucle ?
   - Rythme : `cuts_per_10s`, durée.
   - Son : voix, musique, son du jeu (d'après la transcription et la description).
   - Ce qui est nostalgique : lieu, skin, événement, date.
4. Écrire `docs/ETUDE.md` :
   - Tableau des Shorts étudiés (1 ligne chacun, avec les observations ci-dessus).
   - **Motifs récurrents** chez les plus performants (normalisés), avec le nombre d'exemples.
   - **Ce qu'on adopte**, **ce qu'on teste**, **ce qu'on évite**, chacun relié à des exemples précis.
   - Idées de hooks nouvelles (à ajouter à `docs/HOOKS.md` si elles sont bonnes).
5. Si un motif est solide (≥ 4 exemples parmi les meilleurs), proposer la modification de
   `docs/PLAYBOOK.md`. Ne jamais copier le contenu d'un autre créateur : on apprend des structures.
6. Commit + push.
