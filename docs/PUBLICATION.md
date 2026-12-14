# Publier

## Tous les jours (5 min par Short)
1. `python pc/package.py` → un dossier par Short dans `D:\FortniteShorts\renders\a_poster\`.
2. **Regarder la vidéo en entier sur le téléphone** avant de publier (son, texte lisible, rien de coupé).
3. **YouTube** : Studio → Créer → Importer `video.mp4` ; copier `youtube.txt` ; dans « Vidéo liée »,
   choisir la vidéo d'origine (lien dans `youtube.txt`). Ou par API, ci-dessous.
   **Rien à ajouter côté son** : la musique (libre de droits, créditée dans `youtube.txt`) est déjà dans la vidéo.
4. **TikTok** : importer le même `video.mp4` depuis le téléphone, coller `tiktok.txt`.
5. **Instagram** : Reel avec le même `video.mp4`, coller `instagram.txt`.
   Jamais le fichier téléchargé depuis TikTok (filigrane = Reel moins recommandé).
6. Noter chaque lien : `python pc/stats.py add <short> <lien>` (YouTube, TikTok, Instagram). Les vues
   à 48 h et 7 jours se relèvent ensuite toutes seules (`pc/cycle.py`). En bonus, depuis YouTube Studio :
   `python -m shorts.learn add <short> youtube viewed_pct=… avg_view_pct=…`
   (« Viewed vs swiped away » et « Average percentage viewed » : non publics, à la main).

Transfert vers le téléphone sans câble : dossier OneDrive / Google Photos du PC, ou envoi par e-mail à soi-même
(un Short fait ~15-30 Mo).

## Publication YouTube automatique (facultatif, ~10 min une fois)
1. https://console.cloud.google.com → créer un projet « Shorts ».
2. « API et services » → Bibliothèque → activer **YouTube Data API v3**.
3. « Écran de consentement OAuth » : type Externe, ajouter ton adresse comme **utilisateur test**.
4. « Identifiants » → Créer → **ID client OAuth** → type « Application de bureau » → télécharger le JSON,
   le renommer `client_secret.json`, le mettre dans `D:\FortniteShorts\`.
5. `python -m pip install google-api-python-client google-auth-oauthlib`
6. `python pc/publish_youtube.py <short>` : une page Google s'ouvre la première fois pour autoriser ta chaîne.
   La vidéo part en **privé** : vérifier dans Studio, puis la passer en public ou la programmer.
   `--schedule 2026-12-20T18:00:00+01:00` programme la publication.

**Limite connue** : d'après une page de la doc YouTube, les vidéos envoyées par un projet API non vérifié
peuvent rester bloquées en privé tant que le projet n'a pas passé un audit (formulaire YouTube API).
Si ça arrive, le script le signale ; continuer à la main dans Studio, c'est 2 minutes.
Quota par défaut : quelques envois par jour, suffisant pour 1 Short/jour.

## Programmer toute la semaine d'un coup (YouTube)
Une fois la publication YouTube automatique installée (ci-dessus) :
1. `python pc/planifier.py` : propose le planning de la semaine (`data/planning.md`) : quel Short, quel jour,
   à quelle heure. Il prend l'ordre choisi par l'agent (`data/a_publier.json`) et seulement les Shorts à 8/10 ou plus.
2. `python pc/planifier.py --go` : réaffiche le planning et demande « oui ». Tu tapes oui : les Shorts partent
   sur YouTube en « programmé » et deviennent publics tout seuls à leur heure. Les liens sont notés pour les stats.
3. TikTok et Instagram : poster depuis le téléphone à la même heure (rappel dans le planning).

TikTok et Instagram ont aussi des API de publication, mais elles demandent une validation d'application
longue ; à la main depuis le téléphone, c'est plus simple et plus sûr.
