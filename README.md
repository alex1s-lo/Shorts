# Shorts : tes vieilles parties Fortnite → des Shorts nostalgie

Pipeline + agent Claude pour transformer les vidéos Fortnite de ta chaîne (surtout 2018) en Shorts
YouTube / TikTok / Reels qui ont une vraie chance de faire des vues. Le pari et le plan :
**[docs/STRATEGIE.md](docs/STRATEGIE.md)**.

![Démo du rendu : série souvenir (VHS) et série devine](docs/img/demo.jpg)
*Démo sur une vidéo libre de droits : hook daté, look VHS, zoom, question finale ; « Devine l'année » avec révélation.*

## Comment ça marche

```
          PC (vidéos, D:\FortniteShorts)                      git (léger)                 Agent Claude (cloud ou PC)
catalog.py ─ métadonnées des 491 vidéos ───────────────▶ catalog.json ──▶ prioritize ─▶ docs/CATALOGUE.md
download.py ─ vidéo source
analyze.py  ─ aperçus horodatés, moments, transcription ▶ analysis/<id>/ ──▶ skill creer-short
                                                                                   │  lit PLAYBOOK, HOOKS, BILAN
render.py ◀── brief (segments, hook, VHS, zooms…) ◀──── briefs/<id>_NN.json ◀──────┘
package.py ─ dossier prêt à poster ─▶ toi : tu valides, tu publies (YouTube, TikTok, Reels)
                                       chiffres ─▶ data/results.csv ──▶ skill bilan ─▶ docs/BILAN.md
study.py ─ Shorts qui marchent ───────────────────────▶ study/ ─────────▶ skill etudier-shorts ─▶ docs/ETUDE.md
```

Quand le PC est éteint, l'agent peut quand même écrire des briefs (vidéos déjà analysées), étudier,
faire les bilans et préparer la semaine. Le PC sert à ce qui touche aux vidéos.

## Démarrer (au réveil)
1. Installer sur le PC : [docs/INSTALLATION.md](docs/INSTALLATION.md) (~15 min).
2. Remplir le catalogue complet : `python pc/catalog.py --channel https://www.youtube.com/@TA_CHAINE/videos --details`
   puis `python -m shorts.prioritize`.
3. Télécharger et analyser les priorités : `python pc/download.py` puis `python pc/analyze.py`, commit, push.
   (La file `queue.json` est déjà remplie : la fusée de 2018, les deux vidéos Thanos, ton premier top 1…)
4. Demander à Claude : « crée les Shorts de la file » → briefs.
5. Sur le PC : `python pc/render.py` puis `python pc/package.py` → publier ([docs/PUBLICATION.md](docs/PUBLICATION.md)).

## Commandes
| Commande | Où | Rôle |
|---|---|---|
| `python -m shorts.queue [add <id> "note" \| set <id> <état>]` | partout | File d'attente |
| `python pc/catalog.py --channel URL [--details] \| --csv export.csv` | PC | Métadonnées de la chaîne |
| `python -m shorts.prioritize` | partout | Classement nostalgie → docs/CATALOGUE.md |
| `python pc/download.py [--cookies-from chrome]` | PC | Télécharge les vidéos à l'état to_download |
| `python pc/analyze.py [id]` | PC | Prépare la vidéo pour l'agent |
| `python -m shorts.brief check` | partout | Vérifie les briefs |
| `python pc/render.py [--draft] [brief]` | PC | Monte les Shorts + planche de contrôle |
| `python pc/package.py` | PC | Dossier prêt à poster (vidéo + textes) |
| `python pc/publish_youtube.py <short> [--schedule ISO]` | PC | Envoi YouTube (privé par défaut) |
| `python pc/study.py` | PC | Étudie des Shorts qui marchent |
| `python -m shorts.learn [add …]` | partout | Bilan de nos chiffres → docs/BILAN.md |
| `python -m shorts.anniversaires` | partout | « Il y a N ans aujourd'hui » → docs/CALENDRIER.md |
| `python -m shorts.titles check "titre"` / `study` | partout | Vérifie un titre / analyse les titres étudiés |
| `python -m unittest discover tests` | partout | Tests |

## Documents
[STRATEGIE](docs/STRATEGIE.md) · [PLAYBOOK](docs/PLAYBOOK.md) · [RECHERCHE](docs/RECHERCHE.md) ·
[HOOKS](docs/HOOKS.md) · [TITRES](docs/TITRES.md) · [MUSIQUE](docs/MUSIQUE.md) · [TENDANCES](docs/TENDANCES.md) · [CALENDRIER](docs/CALENDRIER.md) · [IDEES](docs/IDEES.md) · [BRIEF](docs/BRIEF.md) · [CATALOGUE](docs/CATALOGUE.md) ·
[PUBLICATION](docs/PUBLICATION.md) · [INSTALLATION](docs/INSTALLATION.md) · Agent : [CLAUDE.md](CLAUDE.md), `.claude/skills/`

Prérequis PC : Python 3.10+, ffmpeg, yt-dlp ; facultatif : faster-whisper (sous-titres), API Google (publication).
