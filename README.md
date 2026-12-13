# Shorts

Transformer les vieilles vidéos Fortnite en Shorts verticaux qui ont une chance de faire des vues,
avec un agent Claude pour réfléchir chaque Short. Travail possible **dans le cloud (PC éteint)** et **sur le PC**.

## Le circuit

```
PC          download.py  ->  analyze.py  ->  analysis/<id>/ (json + images, dans git)
Claude      lit analysis + docs/PLAYBOOK.md  ->  écrit briefs/<id>_NN.json (dans git)
PC          render.py  ->  D:\FortniteShorts\renders\<id>_NN.mp4  ->  vous validez  ->  publication
```

Seuls des fichiers légers passent par git. Les vidéos restent sur le PC.
Quand le PC est éteint, le cloud peut quand même : écrire des briefs pour les vidéos déjà analysées,
faire la veille (playbook), analyser les stats (docs/RESULTS.md).

## Commandes (sur le PC, avec Python 3.10+, ffmpeg, yt-dlp)

    git pull
    python -m shorts.queue add cAasi_4mexM "top 1 en duo non prévu, 2018"
    python pc/download.py          # ou dépôt manuel depuis YouTube Studio
    python pc/analyze.py
    git add -A && git commit -m "analyse" && git push
    # ... l'agent Claude écrit les briefs (cloud ou PC) ...
    git pull
    python pc/render.py

Dossier de travail : `D:\FortniteShorts` par défaut, modifiable avec `SHORTS_DIR`.

## Docs
- `CLAUDE.md` : la marche à suivre de l'agent pour chaque Short
- `docs/PLAYBOOK.md` : ce qui marche, avec niveau de preuve et sources
- `docs/BRIEF.md` : format d'un brief
- `docs/RESULTS.md` : stats de nos Shorts, pour apprendre

## À faire
- Sous-titres mot à mot (Whisper) pour les clips avec voix
- Lecture du kill feed pour mieux repérer les kills
- Publication YouTube via l'API officielle (après validation de chaque Short)
