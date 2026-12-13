# Titres : à quoi ils servent vraiment, et comment les écrire

## Deux textes, deux rôles
- **Le hook à l'écran** fait les vues dans le fil : c'est ce qu'on lit en scrollant. Le titre, lui,
  s'affiche à peine dans le fil des Shorts ([Subscribr](https://subscribr.ai/youtube-strategy/youtube-shorts-titles-thumbnails-matter),
  [vidIQ](https://vidiq.com/blog/post/youtube-shorts-titles/)).
- **Le titre** fait les vues **par la recherche** (YouTube, Google) et sur la page de ta chaîne. Il doit
  contenir ce que tapent les nostalgiques : « Fortnite », la saison, l'année, le lieu, le mode, l'événement.
(Sources : blogs SEO, YouTube n'a rien publié de précis ; c'est cohérent avec ce qu'on voit dans l'appli.)

Conséquence : **ne pas recopier le hook dans le titre**. Le hook accroche, le titre décrit.

| | Hook à l'écran | Titre |
|---|---|---|
| Fusée | « 30 juin 2018, 19 h 30. Tout le monde a arrêté de jouer. » | « Le lancement de la fusée Fortnite en direct (2018) » |
| Thanos | « Le gant de l'infini. Une semaine seulement. » | « Le mode Thanos de Fortnite, saison 4 (mai 2018) » |
| Premier top 1 | « Mon tout premier top 1. J'avais les mains qui tremblaient. » | « Mon premier top 1 solo sur Fortnite (2018) » |
| Devine | « Devine la saison en 10 secondes. » | « Devine la saison Fortnite #1 (Chapitre 1) » |

## Règles (vérifiées automatiquement par `python -m shorts.brief check`)
- ≤ 60 caractères ; mot-clé principal au début ; « Fortnite » dedans ; année ou saison dedans.
- Pas de hashtag dans le titre (description), pas tout en majuscules, un « ! » maximum.
- Pas de promesse fausse.

## Formules qui reviennent chez les chaînes de Shorts gaming
(blogs et observation, aucune étude solide : ce sont des formes à tester)
- **Ce qui s'est passé + le jeu + le contexte** : « Top 1 à 19 kills en mode Thanos (Fortnite 2018) »
  ([RaidCut](https://raidcut.com/resources/how-to-title-gaming-clips-for-youtube-shorts)).
- **Moment + époque** : « Tilted Towers en 2018, c'était ça »
- **Série numérotée** : « Devine la saison Fortnite #3 » (donne envie de voir les autres).
- **Question** : « Tu te souviens de ce mode Fortnite ? »
- **« POV »**, venu de TikTok : « POV : tu joues à Fortnite en 2018 » ([PostIgniter](https://postigniter.com/blog/viral-youtube-shorts-titles-50-formulas-and-an-ai-generator-workflow)).
  Pour TikTok et Reels, où la légende est plus visible.
- **« Seuls les OG… »** : « Seuls les OG se souviennent de ce mode » (fréquent dans la niche nostalgie ;
  attention à l'usure de la formule).

## Par plateforme
- **YouTube** : titre « recherche » (ci-dessus) ; description = 1 phrase + lien vers la partie complète + 3 hashtags.
- **TikTok** : la légende est lue ; tournure plus parlée (« POV : … », « qui se souvient de … ») + 3-5 hashtags.
- **Instagram** : première ligne de légende = mini-hook ; hashtags en fin.

## Apprendre de vrais titres
Après `python pc/study.py`, `python -m shorts.titles study` compare les titres des Shorts étudiés
(année, « OG », question, POV, chiffre, longueur…) avec leurs vues par jour → `docs/TITRES_ETUDE.md`.
