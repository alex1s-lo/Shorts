# Notes de recherche (13 déc. 2026)

Ce que j'ai trouvé, avec le niveau de preuve. **Officiel** = YouTube/Instagram/Epic. **Blog** = site
d'outil ou de marketing, chiffres non vérifiables : à prendre comme hypothèses à tester.

## Contexte Fortnite : le moment est bon pour la nostalgie
- **Fortnite OG a fermé le 5 décembre 2026** (fin de « OG Season X ») ; Epic annonce la « prochaine ère »
  d'OG pour **fin 2027** seulement. Les joueurs viennent de perdre le mode OG : le manque est frais.
  [nacionale.com](https://www.nacionale.com/en/articles/didnt-epic-say-fortnite-og-was-here-to-stay-og-history-2023-to-2027),
  [outputlag](https://outputlag.com/guides/fortnite-og-removed/), [Fortnite wiki](https://fortnite.fandom.com/wiki/Fortnite_OG).
  (sources fans/presse jeux ; à recouper avec Epic)
- Le retour d'OG en nov. 2023 avait créé une grosse vague nostalgie sur TikTok.
  [Know Your Meme](https://knowyourmeme.com/editorials/guides/whats-the-november-3rd-fortnite-update-the-og-maps-return-and-its-memes-on-tiktok-explained)
- Dates du Chapitre 1 (saison 1 : 25/26 oct. 2017 → Season X : 13 oct. 2019) :
  [esports.gg](https://esports.gg/news/fortnite/all-fortnite-season-start-and-end-dates/),
  [Dot Esports](https://dotesports.com/fortnite/news/start-end-dates-for-all-fortnite-seasons). Repris dans `shorts/seasons.py`.

## Ce que font les comptes nostalgie qui marchent (observation, TikTok)
- Comptes type @fortnostalgia.exe : jusqu'à ~8,8 M vues sur un post « Who remembers? ».
  Le hashtag #oldfortniteclips affiche ~586 M vues. [TikTok #oldfortniteclips](https://www.tiktok.com/tag/oldfortniteclips?lang=en)
- Formats récurrents : clip court + légende « Qui se souvient ? » / « Back when they cared », sons d'origine,
  classements « années de Fortnite », retours d'anciennes cartes, compteurs « à la recherche des OG ».
- **Notre avantage** : ces comptes recyclent souvent les clips des autres. Nous avons **nos propres
  vidéos d'époque**, authentiques, datées, avec une histoire personnelle (« mon 1er top 1 »). C'est original,
  donc mieux protégé des règles anti-repost.

## Pourquoi la nostalgie marche (preuve faible à moyenne)
- Émotion « à forte activation » (comme l'émerveillement) qui pousse à commenter/partager ;
  reconnaissance immédiate d'un lieu, d'un son, d'un skin = arrêt du scroll.
  [arXiv 2604.19995](https://arxiv.org/pdf/2604.19995), [Medium](https://medium.com/design-bootcamp/nostalgia-is-becoming-one-of-gamings-most-powerful-design-strategies-032bbf858640)
- Le partage sert à dire « j'y étais » : appeler les commentaires (« Tu jouais à cette saison ? »).

## Rétention (blogs, consensus fort, chiffres faibles)
- La décision se joue dans les **1 à 3 premières secondes** ; couper menus/écrans noirs ; mouvement + promesse dès la 1re image ; fin qui boucle.
  [GrowCreator](https://growcreator.pro/blog/gaming-shorts-retention-tips), [clip.dor.gg](https://clip.dor.gg/en/blog/game-shorts-tiktok-tips),
  [TubeAnalytics](https://www.tubeanalytics.net/blog/youtube-shorts-retention-guide)
- Durée : la plupart des Shorts performants entre 15 et 35 s (Shorts acceptés jusqu'à 3 min).
- Comparer chaque Short à **la moyenne de notre chaîne**, pas à un seuil de blog.

## Mesure (officiel)
- « Viewed vs swiped away » existe dans YouTube Studio. YouTube ne dit pas que c'est un critère de classement.
  [Aide YouTube](https://support.google.com/youtube/answer/12220281)

## Fréquence (données larges mais corrélationnelles)
- vidIQ (10,2 M chaînes) : plus de mises en ligne = plus de croissance, sans preuve de causalité.
  [vidIQ](https://vidiq.com/research/youtube-upload-frequency-study/)
- Metricool 2026 : par Short, 2-4/semaine optimal ; au total, les vues montent encore au-delà.
  [Metricool](https://metricool.com/youtube-trends/)
- Décision : **1 Short/jour** au départ si la qualité suit, sinon 3/semaine. On mesure.

## Multi-plateforme
- Instagram ne recommande pas les Reels avec le logo d'une autre appli (filigrane TikTok) ;
  depuis avril 2026, les comptes qui republient sans transformer ne sont plus recommandés aux non-abonnés.
  Ton propre logo est OK. [PetaPixel](https://petapixel.com/2026-04-30/new-instagram-policies-target-reposted-content/),
  [Social Media Today](https://www.socialmediatoday.com/news/instagram-clarifies-including-your-own-logo-on-a-reel-is-ok/730852)
  → **Toujours poster le fichier propre sorti de render.py**, jamais un export TikTok.
- Zones sûres : garder les textes dans le cadre central ~900×1400 ; libérer ~320 px en bas et ~210 px en haut
  (interface des applis). [Adaptly](https://adaptlypost.com/en/blog/social-media-safe-zones-2026-complete-guide),
  [reap.video](https://reap.video/blog/short-form-video-safe-zones) (blogs). Appliqué dans `pc/render.py`.

## Publication automatique YouTube (officiel, contradictoire)
- Une page officielle indiquait que les vidéos envoyées par un projet API **non vérifié** (créé après le
  28/07/2020) restent **privées** jusqu'à un audit ; la page de référence actuelle dit le contraire.
  [videos.insert](https://developers.google.com/youtube/v3/docs/videos/insert)
  → `pc/publish_youtube.py` envoie en **privé** par défaut ; on vérifiera au premier essai.
- Quota : un envoi coûte cher en quota (≈ quelques envois/jour avec le quota par défaut).

## Ce qui reste à apprendre par nous-mêmes
Aucune source ne dit si, pour **nos** vidéos, « vieux top 1 perso » bat « devine la saison » ou « ça
n'existe plus ». C'est le rôle du plan de tests (docs/STRATEGIE.md) et de `shorts/learn.py`.

## Ajouts (titres, musique, tendances)
- Titres peu visibles dans le fil des Shorts, utiles pour la recherche (blogs SEO) : [Subscribr](https://subscribr.ai/youtube-strategy/youtube-shorts-titles-thumbnails-matter), [vidIQ](https://vidiq.com/blog/post/youtube-shorts-titles/).
- Musique : bibliothèque audio YouTube sans réclamation ; musique hors bibliothèque Shorts réclamable ; Short > 1 min réclamé = bloqué : [YouTube](https://support.google.com/youtube/answer/13486873), [YouTube](https://support.google.com/youtube/answer/6364458).
- TikTok : sons tendance pour usage personnel, bibliothèque commerciale pour les comptes pro : [Soundstripe](https://www.soundstripe.com/blogs/tiktok-music-licensing-rules).
- « 2026 is the new 2016 » : [NPR](https://www.npr.org/2026/01/16/nx-s1-5680084/why-reliving-2016-is-the-new-social-media-trend), [NBC News](https://www.nbcnews.com/pop-culture/pop-culture-news/2016-nostalgia-internet-instagram-celebrities-influencers-rcna254493).
- Fortnite BR sorti le 26 septembre 2017 : [Wikipedia](https://en.wikipedia.org/wiki/Fortnite_Battle_Royale).
