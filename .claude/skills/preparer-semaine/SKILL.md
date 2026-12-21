---
name: preparer-semaine
description: Prépare les 7 Shorts de la semaine à venir : choisit les vidéos, les séries et l'ordre de publication. À utiliser quand on demande un planning, la suite, ou « qu'est-ce qu'on publie cette semaine ».
---

# Préparer la semaine

1. Lire `docs/STRATEGIE.md` (plan section 5), `docs/BILAN.md` (décisions), `queue.json`,
   `docs/CATALOGUE.md`, `docs/IDEES.md` et `docs/BOITE_A_IDEES.md` (idées de l'utilisateur en attente :
   en placer au moins une par semaine quand les images le permettent).
2. Vérifier l'actu Fortnite (recherche web) : un événement, un retour de saison, une annonce OG ?
   Si oui, prévoir un Short lié dans les 24 h.
3. **Suivre les recettes de `docs/POLITIQUE.md`** (une recette par Short : série, hook, format, durée,
   narration, fin, son calé, look) : pour chacune, choisir dans la file chronologique le clip qui s'y prête
   vraiment ; si aucun ne s'y prête, prendre la recette suivante (jamais forcer). Varier jour/créneau tant
   qu'ils sont « explorer ». Choisir 7 Shorts en respectant : la rotation des séries prévue (ou les décisions du bilan), pas deux
   fois la même vidéo source d'affilée, pas deux fois le même lieu/mode dans la semaine.
4. Pour les vidéos pas encore analysées : les ajouter à la file (`python -m shorts.queue add <id> "note"`)
   et dire à l'utilisateur quoi lancer sur le PC (`pc/download.py`, `pc/analyze.py`).
5. Écrire `docs/SEMAINE.md` : tableau jour → Short (brief ou vidéo à traiter), série, hook prévu, statut,
   et la liste « à faire sur le PC » / « voix off à enregistrer ».
5 bis. Croiser avec `docs/MEMOIRE.md` et `docs/BILAN.md` : ce qui se confirme dans la niche (mémoire) et chez
   nous (bilan) passe en premier ; nos chiffres priment.
5 ter. `python -m shorts.variete` : la semaine doit mélanger looks, cadres et fins ; jamais deux Shorts aux mêmes images à la suite.
6. Écrire `data/a_publier.json` : la liste des Shorts dans l'ordre de publication (le PC s'en sert pour
   `python pc/planifier.py`, qui programme la semaine sur YouTube après un « oui » tapé par l'utilisateur).
   Seuls les Shorts notés au moins 7/10, puis 8/10 après 21 Shorts publiés (contrôle auto + `data/notes.json`) y passeront.
7. Commit + push ; résumé de 5 lignes à l'utilisateur.
