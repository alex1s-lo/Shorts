# Autocritique : ce qui pouvait clocher (relecture du 14/12/2026)

L'utilisateur a demandé de tout relire comme s'il donnait des retours en permanence, en partant du principe
que ce qui est généré par une IA peut être raté. Relecture faite **depuis les planches des vraies vidéos
rendues** (docs/controle/*_detail.jpg), à la place d'un spectateur qui scrolle.

## Trouvé et corrigé

| Problème | Vu où | Correction |
|---|---|---|
| Texte mot à mot qui coupe un nom en deux (« GOODBYE, TILTED » puis « TOWERS. ») ou laisse « FULL OF » seul à l'écran | montage, planches 1,0-1,5 s et 8,5-9,0 s | Nouveau découpage (`narration_groups`) : phrase courte affichée entière, coupe à la ponctuation, jamais de mot orphelin |
| Deux phrases à lire en même temps (hook + narration) | montage, cAasi, B.R.U.T.E. | Retirées ou décalées ; `brief check` le signale désormais |
| Texte passe-partout (« Wait... ») sur une image où rien de surprenant n'arrive | cAasi | Retiré ; `brief check` repère ces mots |
| Explication façon fiche wiki (« Faster storm. Shorter games. ») | Blitz | Retirée ; punch-in sur les dégâts à la place |
| La date affichée 3 fois (hook, date du caméscope en haut, badge en bas) | tous les clips VHS | Le badge du bas n'est plus affiché quand la date du caméscope est là |
| Fond flou qui montre une tache verte (la barre de vie floutée) sous l'image du jeu | tous | Fond plus flou et plus sombre : l'image du jeu ressort, le fond ne distrait plus |
| Hook et question de fin petits sur téléphone | tous | Hook 74 → 82 px, question 64 → 74 px |
| Heures de publication pensées à l'heure française alors que le public est anglophone (surtout États-Unis) | `pc/planifier.py`, politique | Créneaux recalés : 21:00 (soir Londres, après-midi New York), 01:00 (soir New York), 18:00 (midi New York) |
| Deux musiques du catalogue sont des musiques de mèmes (Monkeys Spinning Monkeys, Pixel Peeker Polka) : effet « vidéo bas de gamme » | `data/musique.json` | Retirées |
| Lien « vidéo complète » faux pour le montage, description sans crédit musique et marquée en français | envoi YouTube | Corrigé (voir commit 9746b70) |

## Pseudo trouvé par la session PC (14/12, soir) et corrigé
- cAasi : le pseudo du coéquipier était lisible au-dessus de sa tête de 0 à 3,5 s, et la fin d'un pseudo ennemi
  sous le message K.-O. Corrigé : le Short commence quand le coéquipier n'est plus à l'image (impact au ralenti
  pour garder le combat), zone du message K.-O. élargie, bande du bas floutée de 1 à 4,5 s (`hide` avec
  `start`/`end`, nouveau). Montage : aucun pseudo lisible.

**Puis assoupli par l'utilisateur (14/12)** : seul SON pseudo doit être caché ; ceux de ses potes et des autres
joueurs peuvent rester. cAasi revient donc à son meilleur passage (début à 822 s), sans les flous ajoutés ;
le flou central sur le nom de l'ennemi éliminé est aussi retiré de 7-RH (image plus propre).

## Ce que je ne peux pas vérifier depuis le cloud (demandé au PC)
- Le rendu réel des corrections ci-dessus (découpage du texte, fond) : à revoir sur les nouvelles planches.

## Décisions prises à ta place : à confirmer ou contredire
1. **Le Short du robot B.R.U.T.E. (2019)** passe avant les vidéos 2018 qui restent : c'est contraire à ton choix
   « des plus vieilles aux plus récentes ». Il est en dernier dans la liste ; le garder ou l'écarter ?
2. **« Victoire royale ! » en français** à l'écran (le jeu était en français) dans des Shorts en anglais.
   Je le garde : c'est l'image d'époque authentique, la modifier ferait faux.
3. **Musique Kevin MacLeod** : gratuite et légale, mais très utilisée sur YouTube depuis 2012 ; certains la
   reconnaîtront. Alternative propre : la bibliothèque audio de YouTube, que tu télécharges toi-même une fois.
4. **La note du contrôle automatique est trop gentille** (10/10 au montage muet, 10/10 au Short iKONIK que
   la session PC notait 5-6) : elle mesure la technique (noir, image figée, volume), pas l'envie de regarder.
   Le planificateur prend donc la note la plus basse entre le contrôle auto et la note humaine.
5. **Notes /10 = jugement d'IA, pas des vues.** Seuls les chiffres réels (docs/BILAN.md) trancheront ;
   c'est pour ça que les 3 premières semaines servent à essayer plusieurs formats.
