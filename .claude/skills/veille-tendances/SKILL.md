---
name: veille-tendances
description: Fait la veille des tendances (formats, sons, mèmes, actu Fortnite, anniversaires) et met à jour docs/TENDANCES.md avec des idées de Shorts nostalgie. À utiliser chaque semaine, ou quand on demande ce qui marche en ce moment, les sons tendance ou des idées de trends.
---

# Veille des tendances

0. **Ce que l'agent qui scrolle a vu** (le plus important, ce sont de vraies données de la semaine) :
   - lire le dernier `data/veille/<date>.md` (fait par `pc/scroll.py` chaque semaine via `pc/cycle.py` ;
     s'il a plus de 7 jours, demander au PC `python pc/scroll.py`) ;
   - lire `docs/MEMOIRE.md` (`python -m shorts.memoire`) : le cumul de **toutes** les veilles. Un code ou un
     son vu plusieurs semaines de suite pèse plus qu'une nouveauté d'une semaine ; un Short qui accélère encore
     entre deux veilles = format vivant. Ne recopier dans PLAYBOOK/HOOKS que ce qui se confirme ;
   - **pépites** (vues/jour élevées, chaîne petite = c'est le format qui a marché) : ouvrir leurs dossiers
     `study/<id>/` (champ `veille` dans meta.json) et les regarder comme dans la skill `etudier-shorts`
     (images, son.png, commentaires) ; écrire leur fiche ;
   - **sons qui montent** (NOUVEAU / monte) : ce sont les candidats `sound_in_app` des prochains briefs ;
   - part de la niche dans le fil : l'algorithme pousse-t-il Fortnite / la nostalgie en ce moment ?
1. Recherches web (récentes, < 2 semaines) :
   - actu Fortnite : annonces d'Epic, OG, saisons, événements, anniversaires ;
   - formats TikTok / Shorts / Reels du moment (roundups de tendances), en particulier nostalgie et gaming ;
   - sons tendance utilisés sur des montages Fortnite ou nostalgie ;
   - toute nouvelle règle des plateformes (musique, réutilisation de contenu, IA).
2. `python -m shorts.anniversaires --days 30` pour les dates des 30 prochains jours.
3. Réécrire `docs/TENDANCES.md` :
   - garder « Les vagues de fond » si elles tiennent toujours (sinon le dire) ;
   - « Formats du moment » : pour chacun, la source, depuis quand, et **comment l'appliquer à un clip de
     2018** (ou « ne colle pas, on passe ») ;
   - « Sons repérés » : nom exact, où on l'a vu (veille : nb de vidéos, tendance), ambiance, BPM si connu
     (study/<id>/meta.json `bpm`) pour caler les coupes (`beat`) ; rappeler qu'il s'ajoute dans l'appli ;
   - « Calendrier des prochains jours ».
4. Si un format colle très bien et qu'une vidéo analysée s'y prête : proposer un brief `tendance`
   (skill `creer-short`) à publier sous 3-5 jours.
5. Toujours citer les sources (liens) et dater le relevé. Commit + push. Résumé en 5 lignes.
