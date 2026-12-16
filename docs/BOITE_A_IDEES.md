# Boîte à idées de l'utilisateur

Les idées « random » que l'utilisateur lance dans le tchat. L'agent les note **toutes**, mot pour mot, avec la
date, puis décide comment s'en servir. Rien ne se perd, et on mesure ensuite si ces idées font des vues.

## Comment l'agent traite une idée (à chaque nouvelle idée)
1. **Noter** une ligne ci-dessous : id `U-NNN`, date, idée **mot pour mot** (même mal écrite : c'est la source).
2. **Juger comme un spectateur qui scrolle** : est-ce que ça arrête le pouce ? Est-ce vrai et faisable avec nos
   images (2018, sans voix ni pseudo) ? Est-ce que ça colle à un code qui marche (docs/MEMOIRE.md, docs/ETUDE.md) ?
3. **Décider**, et dire pourquoi en une phrase :
   - *telle quelle* : bonne et faisable sans changement ;
   - *améliorée* : l'intention est gardée, la forme est changée (plus vraie, plus courte, plus dans les codes) ;
   - *combinée* : elle rejoint une autre idée ou un Short en cours ;
   - *plus tard* : bonne, mais il manque les images (vidéo pas encore dans la file) ou le bon moment (date) ;
   - *écartée* : rarement, et toujours avec la raison (fausse, impossible, contraire aux règles de l'utilisateur).
4. **Ranger** là où elle servira : hook (docs/HOOKS.md), piste par vidéo (docs/IDEES.md), série, brief.
5. **Relier** : le brief qui en sort porte `"idee": "U-NNN"`. Le bilan compare les Shorts « idée de
   l'utilisateur » aux autres (`python -m shorts.policy`, dimension `idée`).
6. **Répondre court** à l'utilisateur : ce qui est fait, et la seule question qui compte s'il y en a une.

## Les idées
| Id | Date | Idée (mot pour mot) | Verdict | Ce qui en est fait | Short(s) | Résultat |
|---|---|---|---|---|---|---|
| U-001 | 14/12/2026 | « quand je jouais avec un ennemi il faudrait essayer de jouer sur la corde le jeu etait plus fun quand ce genre d'interaction etait possible/rendait le jeu unique » | améliorée | Angle montré, pas dit : histoire en 3 temps (il ne tire pas / on avance ensemble / comment ça finit), question « Did a random ever spare you? » (docs/IDEES.md, `iyXOfGTe7Zs`) | à écrire (planches demandées) | |
| U-002 | 16/12/2026 | « closer to 30 than my first game of fortnite » | améliorée | « Some of you are closer to 30… » (pas en 1re personne tant que l'utilisateur n'a pas dit que c'est vrai pour lui) ; + « 2018 is now as far from us as 2010 was in 2018 » ; Short souvenir prévu (docs/HOOKS.md, docs/IDEES.md) | à écrire (plans de début de partie des prochaines vidéos) | |
