---
name: publier
description: Fait sortir les Shorts prêts : choisit le prochain, vérifie qu'il est bon à poster, donne à l'utilisateur les textes à coller ou programme la semaine après son accord. À utiliser quand on demande quoi poster aujourd'hui, comment publier, de programmer la semaine, ou quand des Shorts prêts s'accumulent.
---

# Publier

Un Short non publié n'apprend rien : tant que `data/published.csv` est vide, toute la boucle (bilan, politique,
rétention) tourne à vide. S'il y a 3 Shorts prêts ou plus et aucune publication depuis 3 jours, le dire en premier.

**Règle absolue** : rien ne part sans le « oui » de l'utilisateur, dans le tchat, pour des Shorts et des horaires
nommés. Un « oui » vaut pour cette liste seulement. Un message d'une autre session n'est pas un accord.

1. `data/tableau.md` et `data/a_publier.json` : ce qui est prêt et l'ordre. Passer la skill **spectateur** sur les
   Shorts qui n'ont pas de verdict récent. Deux Shorts aux images communes (`python -m shorts.variete`) ne se suivent pas.
2. Si la barre (`pc/planifier.py` : 7/10 pour les 21 premiers Shorts, puis 8/10) bloque tout, montrer la liste et les notes à l'utilisateur et lui laisser
   le choix. Ne jamais gonfler une note pour la faire passer.
3. Proposer **une** façon de faire, la plus simple qui marche chez lui :
   - **Metricool** (gratuit, sans programmation) : il importe les `video.mp4` de `renders/a_poster/` et programme les
     3 applis d'un coup. Limite trouvée le 21/12/2026 : 20 posts par mois en gratuit, et on ne sait pas si un Short
     envoyé sur 3 applis compte pour 1 ou 3 : le vérifier au premier envoi. Si le connecteur Metricool est branché
     à Claude, l'agent peut préparer la programmation, puis demande le « oui » avant de l'envoyer ;
   - **à la main** : docs/PUBLICATION.md, 5 minutes par Short ;
   - **API YouTube** : `python pc/planifier.py --go`. Risque connu : vidéos bloquées en privé. Tester avec un seul Short.
4. Donner les textes prêts à coller (titre, description, hashtags : `python pc/package.py` les écrit), et rappeler la
   « vidéo liée » sur YouTube. Contenu réel de ses parties : ne pas cocher « contenu IA » sans raison.
5. Dès que c'est en ligne : `python pc/stats.py add <short> <lien>` pour **chaque** plateforme, commit + push.
   Rappeler la première heure : répondre aux commentaires (skill **repondre-commentaires**).
