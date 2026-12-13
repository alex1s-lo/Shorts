# Shorts

Outils pour produire des vidéos courtes verticales (TikTok, Instagram Reels, YouTube Shorts).

## Utilisation

Prérequis : `ffmpeg` et Python 3.9+.

    python -m shorts.clip ma_video.mp4 --length 30 --count 5

Produit des clips 1080x1920 dans `output/`.

## Pistes suivantes
- Sous-titres automatiques (Whisper)
- Choix des meilleurs moments plutôt qu'un découpage régulier
- Générateur de hooks / titres / hashtags
- Publication via les API officielles de chaque plateforme
