# Format d'un brief (briefs/<id>_<nn>.json)

Écrit par l'agent Claude, lu par `pc/render.py`. Un fichier = un Short.

```json
{
  "id": "cAasi_4mexM",
  "source": "cAasi_4mexM.mp4",
  "segments": [{"start": 312.0, "end": 334.5}],
  "layout": "blur",
  "game_crop": {"x": 0.08, "y": 0, "w": 0.92, "h": 1},
  "hook": {"text": "Top 1 en duo… avec un inconnu", "until": 3},
  "zooms": [{"at": 6.2, "dur": 0.8, "scale": 1.18}],
  "title": "Top 1 avec un random qui m'a sauvé (2018)",
  "description": "Saison 3, Tilted Towers.",
  "hashtags": ["#fortnite", "#shorts", "#fortniteog"],
  "rationale": "Pic de son à 318 s = kill final ; on démarre 6 s avant."
}
```

| Champ | Rôle |
|---|---|
| `segments` | Morceaux de la source (secondes), enchaînés dans l'ordre |
| `layout` | `blur` (jeu entier + fond flouté) ou `fill` (plein écran recadré) |
| `game_crop` | Partie de l'image gardée, en fractions (cacher pseudo/infos) |
| `hook` | Texte en haut pendant `until` secondes |
| `zooms` | Punch-in : `at` en secondes **sur la timeline du Short** |
| `title`, `description`, `hashtags` | Métadonnées de publication |
| `rationale` | Pourquoi ce moment / ce hook (pour apprendre des stats ensuite) |
