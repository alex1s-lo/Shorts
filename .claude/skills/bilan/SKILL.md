---
name: bilan
description: Fait le bilan des Shorts publiés (data/results.csv) : quels formats, hooks et looks marchent, et ajuste le plan. À utiliser quand on donne des statistiques, demande un bilan, ou chaque semaine.
---

# Bilan des performances

1. Si l'utilisateur donne des chiffres (capture, texte, export Studio) : les enregistrer avec
   `python -m shorts.learn add <short> <plateforme> views_48h=… viewed_pct=… avg_view_pct=… likes=… comments=… subs=…`.
   Relier chaque Short publié à son brief (`data/published.json` ou le titre).
2. `python -m shorts.learn` → `docs/BILAN.md`, puis `python -m shorts.policy` → `docs/POLITIQUE.md`
   (boucle d'apprentissage : récompense de chaque Short, croyance et décision par option, recettes de la
   semaine ; méthode dans docs/STRATEGIE.md section 6). Vérifier la phase (STRATEGIE section 5) et si la
   condition pour passer à la suivante est remplie.
3. Interpréter **avec prudence** : moins de 3 Shorts par groupe = pas de conclusion ; une seule variable
   change-t-elle vraiment entre les groupes ? Le jour de publication et l'actu Fortnite comptent aussi.
3 bis. Lire `docs/retention/` (skill **retention**) : à quelle seconde partent-ils, et est-ce la même cause sur 3 Shorts ?
4. Pour les 3 meilleurs et les 3 moins bons : relire le brief et la planche `renders/<short>.jpg` ;
   formuler une hypothèse concrète (« le hook avec date bat la question », « la fusée marche car événement
   partagé »).
5. Écrire en haut de `docs/BILAN.md` une section « Décisions » : quoi doubler, quoi arrêter, quel test
   lancer ensuite (STRATEGIE section 6). Mettre à jour le plan de la semaine suivante.
5 bis. Idées de l'utilisateur : remplir la colonne « Résultat » de `docs/BOITE_A_IDEES.md` (vues à 48 h
   comparées à la moyenne) et lui dire simplement lesquelles de ses idées ont marché (dimension `idée` de la politique).
6. Si une leçon est solide, la reporter dans `docs/PLAYBOOK.md` (section « Nos chiffres »).
7. Commit + push, puis résumé court à l'utilisateur.
