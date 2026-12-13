---
name: veille-tendances
description: Fait la veille des tendances (formats, sons, mèmes, actu Fortnite, anniversaires) et met à jour docs/TENDANCES.md avec des idées de Shorts nostalgie. À utiliser chaque semaine, ou quand on demande ce qui marche en ce moment, les sons tendance ou des idées de trends.
---

# Veille des tendances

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
   - « Sons repérés » : nom exact, où on l'a vu, ambiance ; rappeler qu'il s'ajoute dans l'appli ;
   - « Calendrier des prochains jours ».
4. Si un format colle très bien et qu'une vidéo analysée s'y prête : proposer un brief `tendance`
   (skill `creer-short`) à publier sous 3-5 jours.
5. Toujours citer les sources (liens) et dater le relevé. Commit + push. Résumé en 5 lignes.
