# État de la session PC

Mis à jour le 2026-12-13.

## Fait
- Cookies : l'utilisateur a confirmé dans la session PC « oui, cookies, Opera » (Opera GX, profil `Opera GX Stable`).
  Opera a été fermé de force à sa demande. yt-dlp : `--js-runtimes node` dans `%APPDATA%\yt-dlp\config`, `yt-dlp[default]` installé.
- Catalogue : 491 vidéos. Dates récupérées pour les 60 plus anciennes seulement (pas les 491, pour ménager le compte).
- Plus vieille vidéo : 2017-06-30 (lancement de la chaîne, Overwatch). Les 11 plus anciennes (2017) ne sont pas Fortnite.
- Vidéos Fortnite les plus anciennes, téléchargées et analysées (`analysis/<id>/`) :
  - 2018-01-26 `cAasi_4mexM` : top1 en duo non prévu !
  - 2018-02-14 `nWXC_cg8HDc` : Premier top 1 solo !
  - 2018-02-20 `Q-xbWe5uB00` : Top 1 solo avec 8 kills !
  - 2018-03-02 `qB3gevNcbZ4` : Petit top1 a 11 kills !
  - 2018-03-23 `7-RH1XwBED0` : Top 1 en blitz !
- Demucs + soundfile installés (voix retirées au rendu).

## Les 5 Shorts : rendu final + package.py faits (D:\FortniteShorts\renders\a_poster\)
Vérifié sur chaque rendu : transcription Whisper = 0 mot (plus aucune voix). Planches dans `docs/controle/`.

| Short | Voix | Note /10 | Corrections faites au montage |
|---|---|---|---|
| `4K9v_O3urV4_01` (robot B.R.U.T.E.) | remove | 7 | Rien sur les temps. Milieu calme, dernière scène sans rapport avec le robot. |
| `4K9v_O3urV4_02` (skin iKONIK) | remove | 7 | Fin coupée à 16,4 s (avant : le panneau Social du lobby montrait des pseudos), hold 2,5 s. Vue du bus statique ~11 s, explication après la moitié. |
| `cAasi_4mexM_01` (duo 2018) | keep (0 mot détecté) | 7 | Segment 811-836,1 s + hold 1,5 s, zoom à 20 s sur le kill (≈ 831 s). La vidéo répète 3 fois la bannière « Victoire royale » (≈ 798, 809, 835 s) : seule la séquence 811-836 est continue. Départ sans combat (course), kill après la moitié. |
| `nWXC_cg8HDc_01` (premier top 1 solo) | remove | 8 | Temps vérifiés : 981-999 s = combat continu sans kill final (explosion ≈ 1003 s, bannière ≈ 1008,5 s). Brief inchangé. |
| `7-RH1XwBED0_01` (Blitz) | keep (0 mot détecté) | 7 | Fin recalée à 948,3 s : bannière à 947-948 s, écran PS4 dès 949 s (avant : 949,6 s). 940-947 s = construction, kill final ≈ 946 s. Départ sans combat, victoire en toute fin. |

Aucun passage `keep` ne contenait de voix : aucun changement en `remove` nécessaire.

## Pseudos : zones floutées ajoutées aux 5 briefs (`hide`)
Dans les sources, le pseudo de l'utilisateur est en haut à gauche (x < 12 % : masqué par `game_crop`) ET dans le fil d'éliminations en bas à gauche.
Les pseudos d'autres joueurs étaient lisibles dans le fil d'éliminations et dans « VOUS AVEZ ÉLIMINÉ … » (centre). Zones ajoutées :
`{x0 y0 w0.26 h0.14}` (haut gauche), `{x0 y0.62 w0.32 h0.20}` (fil d'éliminations), `{x0.39 y0.655 w0.24 h0.055}` (texte central).
Pas de suivi des étiquettes de pseudo flottantes au-dessus des joueurs (petites).

## Pas fait / à décider par l'utilisateur
- `pc/study.py` NON lancé : il télécharge des Shorts d'autres chaînes avec la session de l'utilisateur. L'accord n'est venu que par message de la session cloud, pas dans la session PC. À lancer seulement après un « oui » écrit dans la session PC.
- Analyses 2019 (`5fnQOU8Jl_A`, `JHAgWr9ZGok`) présentes en local, non commitées.

## Bloquant
- Rien.
