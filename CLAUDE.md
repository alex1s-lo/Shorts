# Instructions pour l'agent Claude : création de Shorts

But : des Shorts (YouTube Shorts d'abord, puis TikTok/Reels) à partir des vieilles vidéos Fortnite de
l'utilisateur, qui ont **une vraie chance de faire des vues**. Un Short = un brief réfléchi, pas du volume.

## Où tourne quoi
- **PC de l'utilisateur** : téléchargement, analyse, rendu (`pc/*.py`). Les vidéos restent dans
  `D:\FortniteShorts` (`SHORTS_DIR`), **jamais dans git**.
- **Cloud ou PC** : toi, l'agent. Tu travailles à partir de fichiers légers versionnés :
  `analysis/<id>/` (analysis.json + planches d'images m01.jpg…) et tu écris `briefs/`.
- `queue.json` : état de chaque vidéo (`python -m shorts.queue`).

## Pour chaque vidéo à l'état `analyzed`
1. Relire docs/PLAYBOOK.md et docs/RESULTS.md (ce qui a marché chez nous prime).
2. Ouvrir analysis/<id>/analysis.json et **regarder chaque planche** mNN.jpg (début / pic / fin).
   Le titre/la note de la vidéo dans queue.json donne le contexte (année, mode, exploit).
3. Choisir 1 à 3 moments qui méritent vraiment un Short. Mieux vaut 1 bon que 3 moyens.
4. Écrire `briefs/<id>_NN.json` selon docs/BRIEF.md : début juste avant l'action, hook précis et vrai,
   zoom sur le moment clé, 15-35 s, pseudo masqué. Remplir `rationale`.
5. Vérifier la variété : aucun hook/titre identique à un brief existant.
6. `python -m shorts.queue set <id> briefed`, commit, push.
7. Sur le PC : `python pc/render.py`. Si tu es sur le PC, extrais 3 images du rendu et regarde-les
   avant de proposer la publication. L'utilisateur valide chaque Short avant publication.

## Règles
- Ne jamais gonfler les vues artificiellement (bots, faux comptes, achats) : interdit et sanctionné.
- Pas de musique sous droits. Pas d'infos perso à l'écran.
- Cookies du navigateur (`--cookies-from`) seulement avec l'accord explicite de l'utilisateur.
