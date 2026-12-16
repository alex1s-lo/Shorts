# Format d'un brief : `briefs/<id>_<nn>.json`

Un brief = un Short. Écrit par l'agent, vérifié par `python -m shorts.brief check`, monté par `pc/render.py`.
Les temps des `segments` sont dans la **vidéo source** ; tous les autres temps (`texts`, `zooms`, `captions`)
sont sur la **timeline du Short** (0 = première image du Short).

## Exemple complet (série « souvenir », look VHS)

```json
{
  "id": "Q-xbWe5uB00",
  "source": "Q-xbWe5uB00.mp4",
  "series": "souvenir",
  "hook_type": "date+lieu",
  "segments": [
    {"start": 412.0, "end": 431.5},
    {"start": 431.5, "end": 433.0, "speed": 0.5, "hold": 1.2}
  ],
  "layout": "blur",
  "look": "vhs",
  "badge": "auto",
  "game_crop": {"x": 0.08, "y": 0, "w": 0.92, "h": 1},
  "hook": {"text": "Mai 2018. Le jour où j'ai eu le gant de Thanos.", "until": 3},
  "texts": [{"text": "le bruit du gant…", "start": 9.0, "end": 11.0, "pos": "middle", "style": "plain"}],
  "zooms": [{"at": 14.2, "dur": 0.8, "scale": 1.18}],
  "captions": "auto",
  "end_question": "Tu l'as eu, toi, le gant ?",
  "title": "Le mode Thanos de Fortnite (mai 2018)",
  "description": "Mode temporaire Infinity Gauntlet, saison 4. Ma partie de l'époque.",
  "hashtags": ["#fortnite", "#shorts", "#fortniteog", "#thanos", "#nostalgie"],
  "rationale": "Mode disparu très reconnaissable ; on commence sur le gant au sol, kill au ralenti puis image figée."
}
```

## Champs

| Champ | Valeurs | Rôle |
|---|---|---|
| `id`, `source` | id YouTube, fichier dans `SOURCES` | Vidéo d'origine |
| `series` | `souvenir`, `devine`, `disparu`, `premier`, `moment`, `journee`, `classement`, `tendance`, `autre` | Format (docs/STRATEGIE.md) : sert à apprendre ce qui marche |
| `hook_type` | texte libre court (`date+lieu`, `question`, `chiffre`, `défi`…) | Pour comparer les hooks dans les stats |
| `segments` | `start`, `end` (s, source) ; `speed` (0,25 à 4, défaut 1) ; `hold` (s d'image figée à la fin) ; `label` (texte affiché pendant ce passage), `label_pos` | Morceaux enchaînés dans l'ordre |
| `idee` | `"U-002"` (facultatif) | Le Short vient d'une idée de l'utilisateur (docs/BOITE_A_IDEES.md) : mesuré à part dans la politique |
| `layout` | `blur` (défaut) / `fill` / `versus` | Jeu entier sur fond flouté / plein écran recadré / deux images empilées (OLD vs NEW) : chaque passage a `"track": "top"` ou `"bottom"`, les deux pistes jouent en même temps (la plus courte se fige), étiquettes `versus: {"top": "SEASON 3", "bottom": "SEASON 5", "audio": "top"}` groupées avec un « VS » vert au milieu |
| `look` | `clean` (défaut) / `vhs` | VHS = grain, lignes, couleurs d'époque, « PLAY », date caméscope |
| `badge` | `"auto"`, un texte, ou `{"text", "vhs_date"}` | Saison et date. `auto` = d'après la date du catalogue (ou `played_date` du brief). **Interdit en série `devine`.** |
| `game_crop` | fractions `x y w h` | Garder une partie de l'image (cacher pseudo, infos) |
| `hook` | `text`, `until` (s, défaut 3) | Raccourci : texte en haut dès 0 s |
| `texts` | `text`, `start`, `end`, `pos` (`top`/`middle`/`bottom`), `style` (`hook`/`plain`/`question`/`caption`/`big`/`pop`/`tiktok`/`label`), `scale`, `anim` (true/false) | Textes à l'écran. `tiktok` = noir sur bandeau blanc (natif) ; `label` = bandeau noir discret ; `pop` = 1-2 mots géants en majuscules. Les styles forts apparaissent en pop (fondu + montée) ; deux textes au même endroit s'empilent tout seuls |
| `zooms` | `at`, `dur` (0,8), `scale` (1,15) | Punch-in (montée en 0,1 s) sur un moment |
| `shakes` | `at`, `dur` (0,35), `amp` (18 px) | Tremblement d'impact (explosion, kill décisif) |
| `flashes` | liste de temps (s) | Flash blanc de 0,07 s sur un impact ou une coupe |
| `sfx` | `at`, `type` (`whoosh`/`hit`/`boom`/`riser`/`ding`/`click`/`tape`), `gain` (0,5) | Bruitages synthétisés (aucun droit) |
| `auto_sfx` | `true` | Whoosh sur chaque coupe, hit sur chaque zoom, boom sur chaque tremblement |
| `caption_style` | `"phrase"` (défaut) / `"pop"` | Sous-titres par 3 mots ou par 1-2 mots géants |
| `beat` | `bpm`, `offset` (s, défaut 0), `every` (1 = chaque temps, 2, 4) | Recale chaque coupe sur un temps du son ajouté dans l'appli (le son démarre à 0 s du Short) |
| `timeline` | liste de textes « 0-1.5 s : … » | Storyboard seconde par seconde (où le spectateur pourrait partir, et ce qui le retient) |
| `voice` | `"remove"` (défaut), `"mute"` ou `"keep"` | `keep` : son du jeu intact, **seulement si personne ne parle** (vérifié avec la transcription, sinon erreur). `remove` : voix retirées (Demucs). `mute` : son du jeu coupé, musique/son de l'appli à la place |
| `hide` | liste de `{x,y,w,h}` (fractions de l'image source), option `start`/`end` (secondes du Short) | Zones floutées. Défaut : coin haut gauche (pseudo). Ajouter le fil d'éliminations si un pseudo y est lisible ; `start`/`end` pour un pseudo qui n'apparaît qu'un instant |
| `segments[].id` | id d'une autre vidéo | **Montage** : un passage peut venir d'une autre vidéo analysée (sa source = `<id>.mp4`) |
| `lang` | `"en"` (défaut) | Langue de ce qui est publié : anglais. Le validateur bloque le français à l'écran |
| `ending` | `question`, `boucle` ou `sèche` | Type de fin, suivi par la boucle d'apprentissage (`shorts/policy.py`) ; déduit de `end_question` s'il manque |
| `narration` | liste de `{text, start, end}` (+ `words` 1-2, `style`, `pos`) | **Texte raconté mot à mot** à la place d'une voix off (on n'en a pas) : 1-2 mots à la fois, gros, au centre, 2-3 mots/s (docs/ETUDE.md, code 4). Avertit au-delà de 3,2 mots/s |
| `captions` | `"auto"` (faster-whisper) ou liste de `{text,start,end}` | Sous-titres sous le jeu |
| `end_question` | texte, ou `{text, dur}` | Question jaune sur les dernières secondes (appel aux commentaires) |
| `music` | `mood` (nostalgie, epique, fun, tension, chill) ; option `track`, `volume`, `start` ; ou `file` | Musique **libre de droits intégrée au fichier**, choisie dans `data/musique.json` et créditée automatiquement (voir MUSIQUE.md) ; interdit au-delà de 60 s. **Toujours rempli.** |
| `sound_in_app` | texte | Facultatif, déconseillé : son tendance à ajouter à la main dans l'appli (l'utilisateur ne veut pas avoir à le faire) |
| `title`, `description`, `hashtags` | | Publication (règles : TITRES.md, vérifiées automatiquement) |
| `rationale` | | Pourquoi ce moment et ce hook (relu lors des bilans) |

## Zones sûres appliquées automatiquement
Textes entre 250 px et 1560 px de haut, centrés ; rien sous 1600 px (interface TikTok/Reels/Shorts).
Les emojis ne s'affichent pas en couleur dans ffmpeg : les garder pour le titre et la description.
