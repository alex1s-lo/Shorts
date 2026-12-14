# État de la session PC

Mis à jour le 2026-12-13 (V2 des Shorts).

## Fait
- Cookies : l'utilisateur a confirmé dans la session PC « oui, cookies, Opera » (Opera GX, profil `Opera GX Stable`).
  yt-dlp : `--js-runtimes node` dans `%APPDATA%\yt-dlp\config`, `yt-dlp[default]` installé. Demucs + soundfile installés.
- Catalogue : 491 vidéos, dates des 60 plus anciennes seulement. Plus vieille vidéo : 2017-06-30 (Overwatch, pas Fortnite).
- Vidéos Fortnite 2018 téléchargées et analysées : `cAasi_4mexM` (2018-01-26), `nWXC_cg8HDc` (02-14), `Q-xbWe5uB00` (02-20),
  `qB3gevNcbZ4` (03-02), `7-RH1XwBED0` (03-23).
- V2 rendue en final + `package.py` pour les 6 briefs (`renders\a_poster\`). Whisper sur chaque .mp4 final : 0 mot (aucune voix).
- `study.py --general` : l'utilisateur a écrit « Oui » dans la session PC (après la question « étudier des Shorts populaires
  avec ta session Opera GX, 40 + ~8 moyens, sans garder les vidéos »). Lancé avec les cookies Opera GX, version avec analyse du son
  (commit 48dd486, relancée après un premier essai sans son.png supprimé).
  Résultat : **48 Shorts étudiés** (`study/<id>/`, 48 `son.png`, README.md avec tableau), 0 vidéo gardée (12 Mo au total).
  Échecs : non comptés précisément (journal de la console tronqué aux 40 dernières lignes ; ces 40 lignes sont toutes « OK »,
  vues de 29 mille à 3 millions ; le tableau de study/README.md liste les 48 Shorts réussis).
  Note : le haut du tableau contient surtout des Shorts officiels Fortnite et des chaînes à gros budget, pas des clips nostalgie perso.

## Les 6 Shorts V2 : notes honnêtes /10 (grille de STRATEGIE.md, objectif = max de vues)

| Short | Durée | Note | Critique |
|---|---|---|---|
| `nWXC_cg8HDc_01` (premier top 1 solo) | 23,5 s | **8** | Action dès 0,2 s (minigun), hook personnel, kill puis victoire figée. Meilleur Short. Saut de 981 à 1001 s sans kill. |
| `montage2018_01` (montage 7 plans) | 23,5 s | **7** (8 si musique ajoutée) | Plans recalés (saut, planeur au crépuscule, Retail Row, Tilted Towers, Salty Springs, minigun, victoire). **Sans musique, il est muet** : tout repose sur la musique à ajouter dans l'appli (`sound_in_app`). |
| `4K9v_O3urV4_01` (robot B.R.U.T.E.) | 18,5 s | **7** | Hook fort, missile à 2-3 s. Milieu calme, fin sans lien avec le robot. |
| `cAasi_4mexM_01` (duo 2018) | 16,6 s | **7** | Départ avec un glitch de transition à 0,2 s, pas de combat avant ~3 s, kill à ≈ 8 s. Court et propre, mais sans voix ni musique c'est plat. |
| `7-RH1XwBED0_01` (Blitz) | 18,7 s | **7** | Combat à 2 s, mais départ en course et victoire en toute fin ; moins de 3 s sur la bannière. |
| `4K9v_O3urV4_02` (skin iKONIK) | 10,5 s | **6** | **Trop court (< 15 s)** et explication à 8,5 s, en fin de Short. Le salon ne bouge pas beaucoup. À rallonger ou à abandonner. |

Réserves générales : aucun Short n'a encore de son ajouté (musique) ; toutes les voix sont retirées, donc l'audio du jeu seul est pauvre.
Le haut du feed (3 s de hook) est surtout du texte sur fond flouté. Prudence : ces notes sont les miennes, pas des vues réelles.

## Pseudos : zones floutées (`hide`) et recadrage
- Pseudo de l'utilisateur : haut gauche et fil d'éliminations en bas à gauche de la source (x < 12 %). `game_crop` 0,2-0,8 + zones `hide`.
- Zones : haut gauche `{x0 y0 w0.26 h0.14}`, fil d'éliminations `{x0 y0.62 w0.32 h0.20}` (tous les briefs),
  texte central `{x0.39 y0.655 w0.24 h0.055}` seulement pour cAasi (« VOUS AVEZ MIS K.-O. <pseudo> », affiché ~4 s) et 7-RH
  (« VOUS AVEZ ÉLIMINÉ <pseudo> »). Retirée des autres (tache grise inutile, vérifié : aucun nom au centre).
- Non couvert : les petites étiquettes flottantes au-dessus des joueurs.
- Avec `game_crop` 0,2-0,8 la mini-carte (x > 0,82) sort du cadre : les lieux du montage sont annoncés par des étiquettes texte
  (noms vérifiés sur la mini-carte de la source : RETAIL ROW, TILTED TOWERS, SALTY SPRINGS).

## Corrections de temps faites au montage (V2)
- `montage2018_01` : plan 1 = Q-xb 8-11 s (0,5-3,5 s = bannière de la partie précédente) ; plan 2 = cAasi 49-52 s (45-48 = carte) ;
  Retail Row Q-xb 38,5-41,5 (44-47 = intérieur d'une maison) ; Tilted Towers qB3g 223-226 ; Salty Springs Q-xb 163,5-166,5.
- cAasi : la vidéo répète 3 fois la bannière (≈ 798, 809, 835 s) ; séquence continue 821-836,1 s + hold 1,5 s.
- 7-RH : bannière à 947-948 s, écran PS4 dès 949 s : fin à 948,3 s.
- Test `test_voice_removed_and_name_blurred` : cache `novoice_*` vidé avant le rendu (échouait avec Demucs installé).

## Veille / scroll / QC (13 déc. 2026)
- Playwright + Chromium installés. 30 tests OK.
- `scroll.py --intensif` : **fil Shorts bloqué** (0 Short servi). YouTube redirige le navigateur anonyme vers `consent.youtube.com`
  (corrigé : on clique « Reject all », attente de la redirection), puis vers `/watch?v=` même en profil mobile : pas de swipe possible.
  **TikTok : 0 vidéo sur 12 hashtags** (probablement bloqué). Aucun contournement tenté (pas de captcha, pas de connexion).
- Correctif : `ytsearchdate` n'existe plus dans yt-dlp 2026.12.12 → `study.search(recent=True)` passe par l'URL de recherche triée par date.
  Résultat sans cookies : 21 vidéos mesurées, 0 pépite récente. Rapport : `data/veille/2026-12-13.md`.
- `scroll.py` : « Tout accepter » retiré de CONSENT_BUTTONS (refus uniquement).
- `pc/qc.py` sur les 6 rendus V2 : 4K9v_01 10, 4K9v_02 10, 7-RH 10, montage 10, cAasi 9 (image fixe 11-16,5 s), nWXC 9 (image fixe 18,6-23,5 s).
  Pistes voix Demucs non vides (7-RH 5,5 s, montage 5 s, nWXC 2 s) : à écouter ; Whisper n'y trouve aucun mot.
- **`cycle.py` NON lancé** : Opera GX est ouvert, sa base de cookies est verrouillée (le téléchargement yt-dlp en a besoin).
  À relancer quand l'utilisateur autorise de refermer Opera, ou sans cookies si YouTube l'accepte.

## Passage `scroll.py --intensif` + `cycle.py` avec cookies Opera GX (13 déc. 2026, accord de l'utilisateur dans la session PC)
- **Pépites : 0. Outliers (x3 la médiane de la chaîne) : 0** sur toutes les chaînes des 48 Shorts étudiés (liste dans le journal).
  Vidéos mesurées : 0 (le même scroll sans cookies, plus tôt, en avait mesuré 21 : la recherche « plus vus de la semaine/du mois »
  semble ne rien renvoyer avec les cookies ; à vérifier côté code, je n'ai pas creusé). Fil Shorts et TikTok restent bloqués.
- `cycle.py` : 1 vidéo de plus téléchargée et analysée (`iyXOfGTe7Zs`, en attente de brief). Tableau : `data/tableau.md`
  (4 rendues, 3 analysées, 4 téléchargées, 6 à télécharger). Planches détaillées 0,5 s dans `analysis/*/detail_*.jpg`.
- Tests : 33 OK. Les analyses 2019 (`5fnQOU8Jl_A`, `JHAgWr9ZGok`) restent hors git.

## Pas fait / à surveiller
- Analyses 2019 (`5fnQOU8Jl_A`, `JHAgWr9ZGok`) en local, non commitées.
- Rien ne bloque.

## Diagnostic veille (sans cookies, 13 déc. 2026, commit fbc1add)
- 36 tests OK. scroll.py --diag (sortie dans data/veille/diag.txt) : la recherche classique renvoie des Shorts avec leurs vues ; les filtres « semaine » et « récents » renvoient 0 résultat brut ; l'onglet Shorts d'une chaîne donne une erreur 404 (YouTube a changé l'API) : channel_shorts = 0 Short avec vues, 0 outlier.
- Pépites : 0, outliers : 0. Non relancé avec les cookies (accord limité au scroll intensif + cycle déjà faits ; pas de nouvel accord). Scroll intensif non relancé car le diag ne montre pas de vues exploitables sur les filtres récents.

## Scroll intensif sans cookies (13-14 déc. 2026, version 069728e)
- Durée : 207 min. 352 vidéos mesurées, 34 pépites retenues et étudiées (study/ : 82 dossiers au total). Outliers : non comptés séparément dans le rapport (voir data/veille/2026-12-14.md). Aucune vidéo gardée.
- Réserve : une partie des pépites est hors niche (Valorant, bandes-annonces officielles Fortnite) ; le fil Shorts et TikTok restent bloqués (0 servi).

## V3 rendue (14 déc. 2026, briefs 21a17c6) : notes
Rendu OK pour les 6 (aucun échec de narration ; la narration est du texte à l'écran mot à mot). Whisper : 0 mot dans chaque .mp4 final. Packagés dans renders\a_poster\.
Tests : 37 OK. Essai rapide veille : 17 vidéos mesurées, 1 pépite. Intensif relancé avec la nouvelle version : non (le précédent, 207 min, venait de finir).

| Short | Durée | Note qc.py | Ma note /10 | Critique après avoir regardé le rendu |
|---|---|---|---|---|
| nWXC_cg8HDc_01 | 16,1 s | 8,5 | **8** | Combat dès 0,2 s, hook clair, victoire figée à la fin. Début « plus calme » selon qc : le tir à l'épaule reste lisible. Toujours le meilleur. |
| cAasi_4mexM_01 | 11,8 s | 8,5 | **7** | Départ en action (ennemi à 0,2 s), « FINAL CIRCLE » à 3 s, victoire à 11 s. Court et nerveux, mais 11,8 s est juste. |
| 7-RH1XwBED0_01 | 17,4 s | 8,5 | **7** | Début en course sans combat net avant ≈ 8 s ; la bannière arrive tard. Hook texte correct. |
| montage2018_01 | 20,2 s | 10 | **7** (8 avec musique) | Bon rythme (saut, planeur violet, Tilted Towers, victoire) et narration « GOODBYE, PURPLE ». Muet sans la musique ajoutée dans l'appli. |
| 4K9v_O3urV4_01 | 15,1 s | 10 | **7** | Tir de missile dès 1 s, texte mot à mot qui rythme. Reste un sujet de niche (robot 2019) sans musique. |
| 4K9v_O3urV4_02 | 9,0 s | 9 | **5** | Trop court (< 15 s), image fixe 9-11,6 s (qc) ; sous-titres de ce que disaient des joueurs. À abandonner ou rallonger. |
Réserve : ces notes sont les miennes ; aucune vue réelle ; aucune musique ajoutée.

## Contrôle des pseudos flottants sur les rendus V3 (images pleine résolution, 1 toutes les 0,5 s, zone de jeu)
- **cAasi_4mexM_01 : PSEUDO LISIBLE.** Le pseudo du coéquipier (lisible) flotte au-dessus de sa tête, de 0 à ≈ 3,5 s du Short, en minuscule mais lisible.
  Il se déplace avec le joueur : environ x 0,20-0,65 et y 0,43-0,58 de l'image rendue 1080x1920 (≈ x 0,63 y 0,57 à 0-1 s, x 0,43 y 0,50 à 2,5 s, x 0,21 y 0,44 à 3 s).
  Aussi, vers 4,5-5,5 s, le bas de la zone floutée du « VOUS AVEZ MIS K.-O. » laisse voir la fin d'un pseudo ennemi (fin lisible, bande y ≈ 0,77, x ≈ 0,15-0,25, partiellement lisible).
  Une zone hide fixe ne suit pas le coéquipier : corriger en commençant le clip plus tard, ou par un flou suivi, ou en élargissant la zone du bas.
  **cAasi ne doit pas être mis dans notes.json avec une note ≥ 8 tant que ce n'est pas corrigé** (ma note reste 7).
- **montage2018_01 : aucun pseudo lisible** sur les 41 images (planeur, Retail Row, Tilted Towers, Salty Springs, minigun, victoire). Texte « Signaler joue... » de l'interface : pas un pseudo.
- Narration : dans CE rendu, « Tilted Towers » est encore coupé en deux phrases (« GOODBYE, TILTED » puis « TOWERS. ») ; le fond flou plus sombre et le texte non coupé viennent du commit plus récent, qui demande un re-rendu (après le « oui » aux musiques).
- Pas de data/notes.json écrit pour l'instant (re-rendu en attente).

## Scroll intensif du 15 déc. (sans cookies, 178 min)
- Vidéos mesurées : 423. Fil Shorts servi : 0. TikTok : 0.
- Pépites : 25 étudiées dans study/ (beaucoup hors niche : cosmétiques custom, lives events, trailers). Mémoire : 511 Shorts vus sur 3 veilles.
- Erreurs : aucune bloquante.
