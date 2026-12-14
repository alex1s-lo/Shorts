# Musique et sons : ce qui est permis, ce qui marche

## La règle d'or : la musique est DANS la vidéo, rien à ajouter à la main (choix du 14/12/2026)
`render.py` met tout seul une **musique libre de droits** dans le fichier, choisie selon l'ambiance du brief
(`"music": {"mood": "nostalgie"}` : nostalgie, epique, fun, tension ou chill). Les pistes viennent du
catalogue `data/musique.json` (Kevin MacLeod, licence **CC BY 4.0** : gratuite, même pour une chaîne
monétisée, à condition de **créditer** l'auteur ; `package.py` ajoute le crédit à la description).
`python pc/musique.py` télécharge les pistes du catalogue dans `D:\FortniteShorts\musique` (une fois).
Le rendu prend la piste de l'ambiance **la moins utilisée** (`data/musique_usage.json`), pour ne pas
avoir la même musique tous les jours. Volume : 0,55 sur un montage (la musique porte), 0,22 sur un clip
(le son du jeu reste devant). On peut forcer `track`, `volume` ou `start` dans le brief.

### Les sons tendance (souvent protégés) : on les note TOUS, et c'est toi qui choisis
L'agent repère et mémorise **tous** les sons des Shorts qui marchent, protégés compris : `docs/SONS.md`
(bibliothèque qui grandit à chaque veille : vues, semaines, part de Shorts nostalgie, tendance). Trois façons
de s'en servir, au choix :
1. **Rien à faire** (par défaut) : musique libre dans la vidéo, tu publies tel quel.
2. **Bonus en 20 s** : `youtube.txt` / `tiktok.txt` donnent pour chaque Short le son du moment adapté à son
   ambiance (choisi dans la bibliothèque). Dans l'appli : « Ajouter un son ». C'est ce qui relie le Short à la
   page du son, donc le vrai coup de pouce des tendances.
3. **Le son tendance directement dans la vidéo** : mets `"sons_perso_dans_fichier": true` dans
   `data/reglages.json` et dépose les mp3 que tu as dans `D:\FortniteShorts\musique\perso\` (nom du fichier =
   nom du son, ex. `house_of_memories.mp3`). Le rendu prend tout seul celui qui colle au son du moment.
   Ce qu'il faut savoir, sans dramatiser : sur YouTube, une chanson connue est reconnue (Content ID) ; en
   général la vidéo reste en ligne et l'argent éventuel va au label, parfois elle est bloquée dans certains pays ;
   TikTok et Instagram peuvent couper le son ; et le Short n'est pas relié à la page du son (pas de coup de pouce
   de la tendance). L'agent ne télécharge pas lui-même de chansons protégées.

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

## Les sons populaires : comment on les choisit (mis à jour le 13/12/2026)
Oui, on utilise **les mêmes sons que les Shorts nostalgie qui marchent**, mais on les ajoute **dans l'appli**
au moment de publier, jamais dans le fichier. C'est exactement ce que font ces chaînes : le son est alors
sous licence de la plateforme, le Short est relié à la page du son (ça aide la découverte), et pas de
réclamation Content ID sur le fichier.

1. **Relevé automatique** : `python pc/study.py` note pour chaque Short populaire étudié le son utilisé
   (métadonnées YouTube « Music in this video » ou description) et classe les sons par nombre de Shorts et
   vues cumulées dans `study/README.md` (section « Sons les plus utilisés »).
2. **Vérification dans l'appli** : au moment de publier, ouvrir le son dans TikTok/Shorts et regarder le
   nombre de vidéos qui l'utilisent et s'il monte (TikTok : icône « tendance » ; Creative Center).
3. Le brief indique le son choisi dans `sound_in_app` ; `package.py` le recopie dans les fichiers à poster.

### Sons vus dans l'étude des 48 Shorts (docs/ETUDE.md, 13/12/2026)
| Son | Exemple | Pour quoi chez nous |
|---|---|---|
| « House of Memories » (Panic! At The Disco, version accélérée) | wBq4OG88vso, 8,6 M | souvenir / adieu : le son nostalgie n°1 |
| « Burning Memory Funk » (funk/phonk) | 5mOT4hAHNb0, 6,1 M | montage OG rapide, coupes sur les temps (137 BPM) |
| « Kompa » (Rarin) | uIbKh9avmgo, 3,3 M depuis une chaîne de 13 k abonnés | montage OG « memory lane » |
| « Godzilla » (Eminem ft. Juice WRLD) | 1SiEInrlae0, 3,6 M | montage construction/kills OG, coupes sur les mots |
| « Never Back Down » (Nick Eh 30) | txwr_JL63fE, 3 M | culture Fortnite |
Règle tirée de l'étude : **le son ne s'arrête jamais** (moins de 1 s de blanc dans les Shorts du haut).
Toujours dans l'appli, vérifier qu'il monte encore (veille `data/veille/`).

### Sons déjà repérés sur les montages Fortnite nostalgie (signaux, pas un classement)
| Son | Ambiance | Série conseillée |
|---|---|---|
| « Somewhere Only We Know » (Keane) | mélancolie, « c'était mieux avant » | souvenir, disparu |
| « Come and Go » (Juice WRLD) | montage Chapitre 1 | moment, premier |
| « Habits (Stay High) » (Tove Lo) | montage nostalgique | souvenir |
| « Party Girl » (StaySolidRocky) | associé à l'époque OG | journee |
| « Blueberry Faygo », « Roxanne », « The Box » | montages de l'époque 2019-2020 | moment (Ch.1 fin / Ch.2) |
| « Last Friday Night » (Katy Perry) | nostalgie fun | journee, tendance |
| Musique du lobby / thème de saison | la plus nostalgique, mais seulement si elle est dans ta partie | souvenir |
Sources : pages TikTok « Fortnite edits », « Fortnite montage songs », « Fortnite nostalgia songs »
([1](https://www.tiktok.com/discover/fortnite-edits?lang=en), [2](https://www.tiktok.com/discover/best-fortnite-montage-songs),
[3](https://www.tiktok.com/discover/fortnite-nostalgia-songs), [4](https://www.tiktok.com/discover/season-7-edit-fortnite-with-the-festive-lobby-music)).
**Remplacer ce tableau par les données de `study/README.md` dès que `pc/study.py` a tourné.**
