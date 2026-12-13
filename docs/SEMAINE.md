# Semaine 1 : préparation (7 Shorts d'avance avant de publier)

Objectif : avoir 7 Shorts prêts **avant** la première publication, un par série au moins.
Les vidéos ne sont pas encore analysées : les « hooks prévus » sont des pistes à confirmer sur les images.

| Jour de publication | Vidéo source | Série | Hook prévu (à confirmer) | Statut |
|---|---|---|---|---|
| J1 | `fHtYf1vLm8M` la fusée | souvenir | « 30 juin 2018, 19 h 30. Tout le monde a arrêté de jouer. » | à télécharger |
| J2 | `7-RH1XwBED0` Blitz | devine | « Devine la saison en 10 secondes. » | à télécharger |
| J3 | `WyV80uY07pE` 19 kills Thanos | moment | « 19 kills en mode Thanos. Une semaine seulement. » | à télécharger |
| J4 | `nWXC_cg8HDc` premier top 1 | premier | « Mon tout premier top 1 solo. » + voix off | à télécharger |
| J5 | `ioLPLYnNDtY` Thanos | disparu | « Mai 2018. Thanos était dans Fortnite. » | à télécharger |
| J6 | une des 5 compilations | moment (témoin) | selon les images | téléchargée, à analyser |
| J7 | `xQbjbPcs81A` duel de 7 min | moment | « Le plus long duel de ma vie : 7 minutes. » (accéléré) | à télécharger |

## À faire sur le PC
1. Installation : `docs/INSTALLATION.md`.
2. `python pc/analyze.py 4K9v_O3urV4` (déjà téléchargée) pour un premier essai complet.
3. `python pc/download.py` (les 12 vidéos de la file), puis `python pc/analyze.py`, commit, push.
4. Catalogue complet : `python pc/catalog.py --channel <URL de ta chaîne>/videos --details`.
5. Étude : `python pc/study.py` (25 Shorts nostalgie qui marchent), commit, push.

## Voix off à enregistrer (quand les briefs seront écrits)
Le texte sera dans chaque brief (`voiceover.script`). Enregistrer au téléphone, au calme, 10-15 s,
fichier `vo_<short>.m4a` dans `D:\FortniteShorts\voix\`.
