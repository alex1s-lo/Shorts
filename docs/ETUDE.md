# Étude : ce que font les Shorts Fortnite qui marchent (48 Shorts regardés, 13/12/2026)

Matière : `study/` (`pc/study.py` sur le PC). Chaque Short a sa fiche `study/<id>/fiche.md` (début, texte,
hook, montage, son, fin, commentaires, pourquoi). Ordre d'autorité : **nos chiffres (docs/BILAN.md)** > cette
étude > docs/PLAYBOOK.md.

## 0. Ce que vaut ce corpus (à lire d'abord)
- **16 sur 48 sont des pubs ou trailers de la chaîne officielle Fortnite** (13,9 M d'abonnés). Ils ont
  10-16 M de vues, mais 0,2 à 1,2 vue par abonné seulement : c'est la marque qui les pousse, pas le
  montage. Plusieurs commencent même par du noir ou par l'écran de classification d'âge. **Exclus des codes.**
- **6 clips musicaux** (TKANDZ, Panic! At The Disco, The Vibe Guide, LHUGUENY, Kebou, Placcy) :
  c'est la chanson qui porte. Exclus des codes, gardés pour **les sons**.
- **Il reste 18 Shorts de créateurs qui ont marché** (1,6 M à 17 M de vues) **et 8 Shorts moyens**
  (29-39 k). Les codes ci-dessous viennent de la comparaison entre ces deux groupes.
- Biais : la recherche YouTube favorise les gros comptes. La veille (`pc/scroll.py --intensif`) ajoute des
  pépites récentes de petites chaînes ; refaire cette étude quand elles sont arrivées.

## 1. Les chiffres qui séparent le haut du milieu
| Mesure (médiane) | Créateurs qui marchent (18) | Shorts moyens (8) |
|---|---|---|
| **Blancs (secondes sans son)** | **0,45 s** | **6,55 s** |
| **Shorts avec moins de 1 s de blanc** | **13 / 18** | **2 / 8** |
| 1re coupe | 4,0 s | 7,5 s |
| Durée moyenne d'un plan | 6,5 s | 10,8 s |
| Part du temps où quelqu'un parle | 0,82 | 0,46 |
| Mots par seconde | 2,3 | 3,2 |
| Durée totale | 65 s | 47 s |
| Vues par abonné | 5,2 | 0,5 |

Ce qui **ne** sépare **pas** les deux groupes : le volume des 0,5 premières secondes (-3,7 dB dans les deux
groupes) et l'écart de niveau sonore entre la fin et le début (~9 dB dans les deux). La durée non plus :
**un Short long marche s'il est continu**, sans aucun creux.

## 2. Les codes (fréquents en haut, rares au milieu)
1. **Zéro silence, zéro creux** (13/18 en haut contre 2/8 au milieu). Il y a toujours un son qui porte :
   une voix continue (Kobes : jwDKcsbkyiw, tAN5C3mbCtk, -8UYXMq_hRE, M52gsFMrv84), une chanson
   (1SiEInrlae0, uIbKh9avmgo, WU9wahvX104) ou l'action brute (J-Yjyr6OM4Y). Au milieu : 25 s de blancs
   (d5jK8BB3Ra8), 11 s (n_hxv_wsgmM, gH1oZUnOxi0), 8,8 s (nYVx00FTv8o).
2. **L'image 0 est déjà le sujet** : action, phrase ou gag dès 0,0 s (J-Yjyr6OM4Y en plein combat,
   jwDKcsbkyiw « Goodbye Steamy Stacks », M52gsFMrv84 « Wait, what is that? », nFXeIH-zZF4 « it's the last
   player! »). **Les deux Shorts nostalgie qui ont raté s'ouvrent sur du noir, une image fixe ou du
   silence** : nYVx00FTv8o (3 s de noir puis fondu, aucun texte ; 29 k vues sur une chaîne de 731 k),
   n_hxv_wsgmM (image fixe et silence pendant 4 s), qXTeu-ln7vU (un guitariste, aucune image du jeu).
   Pourtant leurs commentaires sont parmi les plus nostalgiques du corpus (« The good days when you would
   get back from school... ») : **le sujet nostalgie marche, c'est l'ouverture qui les a tués.**
3. **Une phrase = une nouvelle chose à voir.** Format « adieu à chaque lieu » (jwDKcsbkyiw, 3,4 M) : chaque
   phrase nomme un nouveau lieu ; chaque lieu est une mini-récompense qui fait rester pour le suivant.
   Même principe pour les compilations complètes (5fPyuaQH7pk, 11 M : on reste pour voir son préféré).
4. **Le texte remplace la voix, mot à mot, en très gros** : 9wafxM-vA0E (17 M, aucune image de jeu, juste
   le texte au rythme de la voix) et WU9wahvX104 (9,3 M, paroles géantes synchronisées). Débit **2-3 mots/s** :
   les Shorts trop bavards (ccLaBoozdMc, 4,5 mots/s) font moins bien.
5. **Moment fort tard, fin sèche juste après** : J-Yjyr6OM4Y a son « OH MY GOD » à 19,6 s sur 22 s (89 %)
   et coupe 2 s après. Pas d'outro : la fin relance la vidéo.
6. **Boucle** : 9wafxM-vA0E (la dernière phrase se raccorde à la première : 17 M de vues en 9 s),
   WU9wahvX104 (la chanson repart). EpTbkuONJ9Y pousse à revoir (une clé cachée) : efficace, mais c'est une
   astuce, à réserver aux cas où c'est vrai.
7. **Montage OG calé sur un son** : 1SiEInrlae0 (Godzilla, 3,6 M), uIbKh9avmgo (Kompa, 3,3 M depuis une
   chaîne de 13 k abonnés, soit 249 vues par abonné). Les coupes et les flashs tombent sur les temps.
   Commentaires : « bro brought back the classic », « let's take a trip down memory lane », « old movement
   was so good » : **le montage OG sur son est le format nostalgie qui marche le mieux pour les petites chaînes.**
8. **Situation dans laquelle on se reconnaît** : a-d8_DA_ZGo (officiel, mais ses commentaires les plus aimés sont
   tous des « When you... » : le public colle sa propre vie dessus), tAN5C3mbCtk (le parent qui paie un skin).
9. **La promesse est dans le titre, pas forcément à l'écran** : J-Yjyr6OM4Y n'a aucun texte ; son titre
   « the best fortnite clip you will ever see.. » fait le hook, et les commentaires saluent « not clickbait »
   parce que le clip tient la promesse.

## 3. Ce qu'on adopte, teste, évite (nos vidéos : 2018, sans voix, sans pseudo, en anglais)
**On adopte (règle dans docs/PLAYBOOK.md et contrôle automatique) :**
- Jamais de noir, d'image fixe ou de silence en ouverture (`pc/qc.py` retire 1,5 point par défaut).
- Jamais de creux sonore : son du jeu sans voix + bruitages + son de l'appli. Pas de silence de plus de 1 s.
- Première coupe ou premier changement avant 3,5 s, puis un changement toutes les 2-4 s.
- **Texte mot à mot à la place de la voix off** (nouveau champ `narration` du brief) à 2-3 mots/s :
  c'est notre façon de raconter, puisqu'on n'a pas de voix.
- Moment fort vers 70-90 %, coupe sèche 1-2 s après ; fin qui reboucle.
- Question de souvenir à la fin (les commentaires de souvenirs sont le moteur : « Where did you land? »).

**On teste (2-3 Shorts chacun, puis docs/BILAN.md tranche) :**
- « Goodbye / adieu » en texte mot à mot sur des lieux de 2018 qu'on voit vraiment dans nos parties
  (Tilted, Retail, Loot Lake…), un lieu par phrase.
- Montage OG sur un son tendance (coupes `beat`), plans de 2-3 s, flashs sur les temps.
- Clip brut sans texte (comme J-Yjyr6OM4Y) quand un moment est vraiment exceptionnel : titre fort,
  rien qui gêne l'action, coupe 2 s après le pic.
- Durée : jusqu'à 30-45 s **seulement** si chaque seconde porte (narration continue ou montage sur son).

**On évite :**
- Les ouvertures de pub (logo, classification d'âge, fondu au noir) : elles ne marchent que pour la marque.
- Les menus, le lobby, les tutos lents (d5jK8BB3Ra8, gH1oZUnOxi0, ey3nL4hvGoc).
- Un débit de texte de plus de 3 mots/s.
- La nostalgie sans image du jeu (qXTeu-ln7vU).

## 4. Anti-« IA slop » observé
- Ce que le public salue : « not clickbaiting », « the way you edit pays homage », « whoever edited this
  is crazy ». Il récompense **la promesse tenue et le travail visible**.
- Ce qui sent le fabriqué : hook qui promet plus que le clip, effets sans rapport avec le son, voix de
  synthèse, mur de texte, son épique plaqué sur un moment banal, faux « nostalgie » sans image d'époque.
- Règles : chaque effet tombe sur un événement du jeu ou un temps du son ; texte court qui ajoute une
  information (pas ce qu'on voit déjà) ; jamais de fait inventé ; garder le HUD et les graphismes d'époque
  (preuve que c'est vrai).

## 5. Sons repérés (à ajouter dans l'appli, jamais dans le fichier)
| Son | Où | Usage chez nous |
|---|---|---|
| Panic! At The Disco, « House of Memories » (version accélérée) | wBq4OG88vso (8,6 M) | souvenir, adieu : le son nostalgie par excellence |
| « Burning Memory Funk » (funk/phonk) | 5mOT4hAHNb0 (6,1 M) | montage OG rapide |
| Rarin, « Kompa » | uIbKh9avmgo (3,3 M, petite chaîne) | montage OG « memory lane » |
| Eminem ft. Juice WRLD, « Godzilla » | 1SiEInrlae0 (3,6 M) | montage construction/kills OG |
| « Never Back Down » (Nick Eh 30) | txwr_JL63fE (3 M) | culture Fortnite, montage |
Les métadonnées « musique » de YouTube étaient vides pour presque tous : les sons ont été reconnus grâce
aux paroles (transcriptions) et aux titres. Vérifier dans l'appli que le son monte encore avant de l'utiliser.

## 7. Pépites nostalgie de la veille (15/12, `study/<id>/fiche.md`)
Mesure : vues par abonné (un petit compte à 4 vues/abonné vaut plus qu'un gros à 0,04).
| Short | Vues | Vues/abonné | Durée | Ce qui porte |
|---|---|---|---|---|
| PZTfvCdeR_M OG Season 9 vs NEW | 557 k | 4,8 | 12 s | split OG/NEW, VS vert, 1 plan, boucle |
| OI-y5D9UIZQ OG Season X vs NEW | 492 k | 4,3 | 17,5 s | idem |
| gXoO9zo3DZQ NEW vs OLD Predator | 346 k | 3,0 | 15 s | idem + fierté d'avoir l'original |
| atrHqbFc_7Y Chapter End events P4 | 182 k | 13 | 54 s | toute l'histoire du jeu, gags, **série numérotée** |
| ePvVcC_mWlI Fallen Heroes | 78 k | 0,04 | 42 s | contre-exemple : voix rapide, actu |
| _ua3_H-nQjw What happened to… | 36 k | 2,6 | 66 s | moyen : théorie parlée d'actu |

**Codes confirmés (mémoire + images)** :
1. **OLD vs NEW en écran partagé** : « vs » dans le titre = x10,7 (docs/MEMOIRE.md), 3 pépites sur 3 du même
   gabarit : la comparaison se voit en 0,2 s, aucun texte à lire, les commentaires prennent parti.
   → **ajouté au rendu** : `layout: "versus"` (docs/BRIEF.md). Pour nous : même lieu dans deux saisons, jour
   vs nuit, 2018 vs 2019 (pas d'images actuelles : on compare nos propres époques).
2. **La version d'origine a un statut** : « so glad I own the og », « didn't think I'd see the day these are OG ».
   Nos images sont l'original : le dire dans le titre (old / OG / date).
3. **La nostalgie chronologique bat l'actu** : même chaîne, 13 vues/abonné (histoire des chapitres) contre 2,6
   (théorie d'actu). Confirme notre axe.
4. **Série numérotée** : « P4 » attendue par le public ; un début noir ne lui coûte rien. Pour nous : numéroter
   une série qui marche (« Old Fortnite things, Part 2 ») dès qu'un premier épisode dépasse la moyenne.
5. **Gag sonore aux ruptures** (effet Lego, Homer) cité en commentaire : un seul, motivé par l'image.

## 6. Tableau des 48 Shorts
| id | type | vues | vues/abonné | durée | plan moyen | 1re coupe | voix | blancs | titre |
|---|---|---|---|---|---|---|---|---|---|
| 9wafxM-vA0E | créateur | 17.25 M | 77.02 | 9 s | 9.17 s | - | 0.86 | 1.1 s | [This video is Endless] |
| 5fPyuaQH7pk | créateur | 11.02 M | 12.92 | 110 s | 3.42 s | 4.63 | 0.07 | 0.8 s | All Character Introduction Animations (Fortnite  |
| tAN5C3mbCtk | créateur | 10.99 M | 22.02 | 75 s | 3.74 s | 3.6 | 0.95 | 0.5 s | What Parents See When Their Child Is Buying From |
| WU9wahvX104 | créateur | 9.32 M | 3.67 | 22 s | 1.79 s | 2.3 | 0.91 | 0.1 s | Fortnite battle pass song |
| J-Yjyr6OM4Y | créateur | 4.20 M | 35.90 | 22 s | 21.87 s | - | 0.28 | 0.0 s | the best fortnite clip you will ever see.. |
| 5bfE9vjK29M | créateur | 3.86 M | 935.71 | 19 s | 6.25 s | 11.11 | 0.74 | 0.1 s | We like fortnite meme |
| 1SiEInrlae0 | créateur | 3.63 M | 2.57 | 63 s | 3.31 s | 4.33 | 0.85 | 0.6 s | Godzilla 👹 (OG Fortnite) |
| jwDKcsbkyiw | créateur | 3.45 M | 6.91 | 65 s | 5.41 s | 26.5 | 0.9 | 0.1 s | Saying Goodbye To Every Location In Fortnite |
| EpTbkuONJ9Y | créateur | 3.42 M | 3.42 | 40 s | 6.73 s | 2.67 | 0.78 | 7.6 s | [Locked Video] |
| AQXC4l28OiU | créateur | 3.37 M | 4.08 | 51 s | 16.87 s | 33.7 | 0.13 | 0.8 s | If Fortnite Released on the Wii.. |
| uIbKh9avmgo | créateur | 3.29 M | 249.40 | 74 s | 3.22 s | 2.13 | 0.79 | 0.2 s | Rarin - Kompa 🌴 Fortnite montage |
| txwr_JL63fE | créateur | 3.03 M | 101145.80 | 173 s | 4.43 s | 1.37 | 0.97 | 0.1 s | NickEh30 reacts to Never Back Down but it's a Fo |
| v5E6d3prLNk | créateur | 2.85 M | 5.71 | 99 s | 16.55 s | 14.63 | 0.95 | 3.8 s | Is This Real? |
| JNqv8jPNkVc | créateur | 2.70 M | 1.09 | 90 s | 3.01 s | 1.46 | 0.23 | 12.0 s | So I Tried Fortnite |
| M52gsFMrv84 | créateur | 2.32 M | 4.66 | 100 s | 19.97 s | 2.27 | 0.97 | 0.3 s | Kamehameha Mythic Is OP In Fortnite x Dragon Bal |
| xfp-x_TUsMI | créateur | 2.00 M | 4.01 | 65 s | 21.7 s | 47.93 | 0.41 | 30.2 s | Standing Still With A Sniper For Over A Minute I |
| nFXeIH-zZF4 | créateur | 1.76 M | 3.52 | 90 s | 10.05 s | 0.03 | 0.85 | 0.4 s | I Did Take The L To The Last Player In Fortnite |
| -8UYXMq_hRE | créateur | 1.59 M | 3.19 | 39 s | 12.94 s | 5.1 | 0.78 | 0.0 s | This Is Totally One Of My Best Shots |
| d5jK8BB3Ra8 | moyen | 0.04 M | 27.31 | 124 s | 13.81 s | 12.6 | 0.74 | 24.6 s | How to FIX EDITING BUG - Fortnite Chapter 7 |
| ccLaBoozdMc | moyen | 0.04 M | 0.12 | 31 s | 4.37 s | 5.4 | 0.92 | 0.1 s | Fortnite NERF THIS 😡 |
| n_hxv_wsgmM | moyen | 0.04 M | 2.13 | 31 s | 31.31 s | - | 0.07 | 11.1 s | Can more higher buildings stop Fortnite Kevin th |
| gH1oZUnOxi0 | moyen | 0.03 M | 2.19 | 58 s | 28.84 s | 23.92 | 0.72 | 11.2 s | How To Edit Builds In Fortnite Nintendo Switch |
| sThGMBdO7J8 | moyen | 0.03 M | 0.91 | 166 s | 2.85 s | 8.03 | 0.71 | 2.0 s | How To Edit With Your Pump Shotgun Out In Fortni |
| qXTeu-ln7vU | moyen | 0.03 M | 0.05 | 106 s | 106.11 s | - | 0.0 | 4.3 s | FORTNITE NOSTALGIA ON GUITAR |
| ey3nL4hvGoc | moyen | 0.03 M | 0.08 | 31 s | 7.75 s | 1.53 | 0.07 | 0.1 s | Everything New in Fortnite Birthday Update |
| nYVx00FTv8o | moyen | 0.03 M | 0.04 | 37 s | 4.07 s | 7.03 | 0.21 | 8.8 s | season 1 glitches (nostalgia) |
| A06UH4Batb8 | clip musical | 15.42 M | 142.82 | 123 s | 1.2 s | 0.04 | 0.96 | 0.1 s | TKANDZ - NOW OR NEVER [Official Video] |
| wBq4OG88vso | clip musical | 8.55 M | 1.62 | 165 s | 164.61 s | - | 0.86 | 4.2 s | Panic! At The Disco - House Of Memories (Sped Up |
| q-JpEgy7c28 | clip musical | 8.28 M | 2.04 | 164 s | 5.47 s | 17.5 | 0.76 | 1.9 s | ♪ MINIGUN - FORTNITE BATTLE ROYALE SONG (Music V |
| fuyMzV5xBzY | clip musical | 7.51 M | 6.65 | 128 s | 2.29 s | 1.67 | 0.74 | 1.9 s | KEBOU - On M'appelle L'ovni // Parodie Fortnite  |
| 5mOT4hAHNb0 | clip musical | 6.09 M | 0.52 | 110 s | 110.35 s | - | 0.41 | 0.5 s | BURNING MEMORY FUNK |
| l505F9M-2rk | clip musical | 3.92 M | 5.37 | 89 s | 2.54 s | 1.87 | 0.46 | 3.6 s | Fortnite - Throw That Mf (Official Fortnite Musi |
| H5zZyDYdOSA | officiel | 16.22 M | 1.17 | 70 s | 3.18 s | 0.37 | 0.6 | 14.4 s | TEAM OUTFIT - FORTNITE BLOCK PARTY SHORT |
| a-d8_DA_ZGo | officiel | 15.21 M | 1.09 | 40 s | 3.1 s | 3.43 | 0.02 | 5.6 s | Bus Fulla Tomatoes - Fortnite Shorts |
| tnr_yY__nMU | officiel | 15.14 M | 1.09 | 21 s | 5.16 s | 14.27 | 0.06 | 3.0 s | Vending Machine - New Feature |
| N0qzSv9c0IY | officiel | 13.20 M | 0.95 | 48 s | 2.85 s | 1.57 | 0.03 | 4.2 s | Peter Griffin Seeks Fitness Advice from Meowscle |
| rURxMpMaJv8 | officiel | 10.33 M | 0.74 | 15 s | 0.84 s | 1.53 | 0.05 | 0.2 s | Unreal Editor for Fortnite is Available Now |
| -uWtACM49Pc | officiel | 8.58 M | 0.62 | 77 s | 2.75 s | 13.67 | 0.46 | 13.4 s | Fortnite Chapter 2 - Season 4 Battle Pass Gamepl |
| 6Jffp5jwtqY | officiel | 6.40 M | 0.46 | 29 s | 9.68 s | 20.33 | 0.38 | 3.5 s | Fortnite X NFL |
| XDfkckurtmE | officiel | 6.27 M | 0.45 | 34 s | 2.87 s | 2.07 | 0.37 | 0.4 s | Imperial Takeover / Fortnite Galactic Battle Gam |
| ojd9Fsr9owE | officiel | 5.82 M | 0.42 | 40 s | 1.19 s | 1.57 | 0.13 | 4.2 s | Fortnite Presents: High Stakes |
| 5lddZVFmxaw | officiel | 4.32 M | 0.31 | 47 s | 2.37 s | 1.92 | 0.79 | 0.1 s | Fortnitemares 2026 / Cinematic Trailer |
| sMc1HygAN5A | officiel | 3.13 M | 0.23 | 14 s | 4.66 s | 5.93 | 0.11 | 3.0 s | New Item: Chug Jug |
| ACorWTwTxN4 | officiel | 2.87 M | 0.21 | 23 s | 2.1 s | 2.03 | 0.0 | 6.5 s | New Item: Boogie Bomb |
| lXtV6o49ac8 | officiel | 2.56 M | 0.18 | 36 s | 11.9 s | 29.7 | 0.2 | 8.3 s | WAVY PEOPLE - FORTNITE BLOCK PARTY SHORT |
| cLwSbv-_EWQ | officiel | 2.40 M | 0.17 | 139 s | 7.32 s | 3.73 | 0.53 | 13.1 s | Multiplidiocy - Fortnite / The Simpsons |
| hkze-xcMN6A | officiel | 2.25 M | 0.16 | 50 s | 1.01 s | 2.0 | 0.68 | 2.9 s | Fortnite Reload Launch Trailer - New Mode |
| 6Gz5sfmz4Zk | officiel | 1.97 M | 0.14 | 15 s | 3.05 s | 2.96 | 0.0 | 0.8 s | Fortnite Shorts - Triggerfish |
