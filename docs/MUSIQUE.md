# Musique et sons : ce qui est permis, ce qui marche

## La règle d'or : le fichier exporté reste « propre »
`render.py` produit une vidéo avec **le son du jeu** (+ ta voix off) et, au besoin, une **musique libre de
droits**. Les musiques à la mode s'ajoutent **dans l'appli**, au moment de publier : c'est la seule façon
légale et c'est ce que font les chaînes qui marchent.

| Où | Quelle musique | Risque |
|---|---|---|
| Dans le fichier (`music` du brief) | **Bibliothèque audio YouTube** (Studio → Bibliothèque audio), licence libre ; ou une musique dont tu as la licence | Aucune réclamation Content ID si la piste vient de la bibliothèque YouTube ([YouTube](https://support.google.com/youtube/answer/13486873)) |
| Dans l'appli YouTube Shorts | Bouton « Ajouter un son » : bibliothèque de musiques sous licence pour les Shorts | Autorisé sur YouTube uniquement ; ne pas réutiliser ce montage ailleurs |
| Dans l'appli TikTok | Sons tendance (compte personnel) ; bibliothèque « commerciale » (compte professionnel) | Les sons tendance sont prévus pour un usage personnel, pas pour de la promo ([Soundstripe](https://www.soundstripe.com/blogs/tiktok-music-licensing-rules)) |
| Dans l'appli Instagram | Musiques de Reels proposées par l'appli | Selon le type de compte, certaines musiques sont absentes |
| **Jamais** | Une chanson connue collée dans le fichier (MP3 téléchargé) | Réclamation Content ID ; **un Short de plus d'une minute réclamé est bloqué** ([YouTube](https://support.google.com/youtube/answer/6364458)) |

Le validateur refuse un brief avec `music` et plus de 60 s.

## Ce que font les comptes nostalgie Fortnite (observé sur TikTok)
- **Le son du jeu d'époque est souvent la star** : bruit d'ouverture de coffre, ramassage du pompe OG,
  klaxon du bus, émotes. Un clip Sportskeeda sur le « son du pompe OG » a ému des milliers de joueurs
  ([Sportskeeda](https://sportskeeda.com/fortnite/fortnite-player-s-chapter-1-season-4-clip-brings-back-nostalgic-memories-thousands)).
  → Dans tes Shorts, **garder le son du jeu audible**, toujours. Une musique ne doit jamais le couvrir.
- **Musiques mélancoliques sur clips d'époque** : exemples relevés sur TikTok, « Come and Go » (Juice WRLD)
  sur un montage Chapitre 1, « Last Friday Night » (Katy Perry), « 2055 / Sleepy Hollow »… et des extraits
  audio « nostalgie » qui tournent ([TikTok, montages Fortnite](https://www.tiktok.com/discover/fortnite-edits?lang=en-GB),
  [TikTok, chansons nostalgie](https://www.tiktok.com/discover/fortnite-nostalgia-songs)). Ce sont des pistes,
  pas un classement fiable : **vérifier la tendance du moment** (ci-dessous) avant de choisir.
- **Musiques du jeu** (thème du lobby, musiques d'événements) : très efficaces pour la nostalgie, mais je
  n'ai trouvé aucune règle d'Epic qui les autorise hors du jeu. Celles **présentes dans ta partie
  enregistrée** font partie du gameplay ; ne pas les rajouter à part.
- **Attention aux émotes à musique sous licence** : certaines émotes (à partir de 2019-2020) ont déclenché
  des réclamations automatiques ([vidIQ](https://vidiq.com/blog/post/fortnite-emotes-copyright-strikes/)).
  Si une émote musicale est dans le passage choisi, couper ce moment ou baisser le son.

## Recette selon la série
| Série | Son conseillé |
|---|---|
| souvenir (VHS) | Son du jeu + ta voix ; dans l'appli, une piste mélancolique tendance à 10-15 % |
| devine | Son du jeu seul (les bruitages sont des indices !) ; un « ding » pour la révélation |
| disparu | Son du jeu ; l'objet disparu doit s'entendre (pompe, avion, gant) |
| premier | **Ta voix off** au centre ; musique douce de la bibliothèque YouTube à 10 % |
| moment | Son du jeu fort ; un son tendance énergique dans l'appli si besoin |
| journee | Son du jeu par morceaux + son tendance dans l'appli (format très « audio-driven ») |

## Trouver le son tendance du moment
- TikTok : appli → Découvrir → Sons ; ou TikTok Creative Center (section Musique, tendances par pays).
- YouTube : dans l'appli, « Ajouter un son » montre les sons populaires des Shorts.
- Instagram : icône de son tendance (flèche) dans la bibliothèque des Reels.
Le skill `veille-tendances` liste les sons repérés dans `docs/TENDANCES.md` ; l'agent met le choix dans
`sound_in_app` du brief, et `package.py` l'écrit dans les textes à copier.

## Où ranger les musiques libres
`D:\FortniteShorts\musique\` (jamais dans git). Dans le brief :
`"music": {"file": "nostalgie_lofi.mp3", "volume": 0.15, "start": 12, "source": "Bibliothèque audio YouTube"}`.
La musique boucle si elle est trop courte, baisse sous la voix off et arrive en fondu.
