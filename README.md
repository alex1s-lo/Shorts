# Shorts

Pipeline pour produire des Shorts verticaux (YouTube Shorts, TikTok, Reels) à partir de vos vidéos de gameplay,
en travaillant **à la fois sur le PC et dans le cloud**.

## Répartition

| Étape | Où | Script |
|---|---|---|
| Télécharger les sources | **PC** (YouTube bloque les IP cloud) | `pc/download.py` |
| Montage, moments forts, hooks | **Cloud** (PC éteint possible) | `cloud/process.py` |
| Publication / stats | **Cloud** | à venir |

## Relais entre PC et cloud
- **État** : `queue.json` dans git. États : `to_download -> downloaded -> processed -> published` (ou `failed`).
- **Fichiers lourds** : dossier Google Drive partagé `Shorts/` avec `sources/` (déposé par le PC) et `shorts/` (déposé par le cloud).
  Sur le PC, installez Google Drive pour ordinateur ; le cloud y accède via le connecteur Drive.

## Utilisation
Ajouter des vidéos à traiter (n'importe où) :

    python -m shorts.queue add cAasi_4mexM nWXC_cg8HDc
    git add queue.json && git commit -m "queue" && git push

Sur le PC (yt-dlp et ffmpeg installés) :

    git pull
    python pc/download.py --sync-dir "G:\Mon Drive\Shorts"
    git add queue.json && git commit -m "downloaded" && git push

Dans le cloud (ffmpeg installé, sources récupérées depuis Drive) :

    git pull
    python cloud/process.py --src sources --out shorts_out

## À faire
- Intégrer `pipeline.py` (détection de moments forts, hooks, fond flouté) à la place de `shorts.clip`.
- Publication YouTube via l'API officielle (autorisation à donner une fois).
- Récupération automatique des sources depuis Drive côté cloud.
