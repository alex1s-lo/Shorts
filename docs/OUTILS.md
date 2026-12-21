# Skills et plugins : ce qu'on a installé, créé, écarté (21/12/2026)

Les tutos vantent des packs « YouTube viral ». Lecture faite de leur contenu : ce sont surtout des conseils
généraux, souvent pour des vidéos longues avec quelqu'un qui parle. Notre circuit est déjà plus précis. On n'a
gardé que ce qui comble un vrai trou.

| Outil | Décision | Pourquoi |
|---|---|---|
| `yt-retention` et `yt-comment` ([youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill), MIT) | **pris et adaptés** : skills `retention` et `repondre-commentaires` | courbe reliée à nos briefs ; réponses en anglais, jamais postées automatiquement |
| Les 9 autres skills de ce pack | écartées | scripts parlés, chapitres, miniatures ; la recherche de Shorts qui dépassent leur chaîne existe déjà (`pc/scroll.py`) |
| [claude-youtube](https://github.com/AgriciDaniel/claude-youtube) (MIT) | écarté | généraliste ; se déclenche sur « video » ou « views » et passerait devant nos skills ; prédit des pourcentages sans données |
| [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) (MIT) | écarté pour l'instant | sérieux, mais `pc/render.py` fait déjà notre montage |
| [Remotion](https://github.com/remotion-dev/skills) | écarté pour l'instant | belles animations, mais il faudrait un second moteur de rendu ; à revoir si le texte animé devient notre frein |
| Plugin « Social Media Skills » (106 skills) | écarté | LinkedIn, Pinterest, publicités : du bruit |
| **Metricool** (connecteur Claude) | **recommandé, à brancher par l'utilisateur** | programme YouTube, TikTok et Instagram ; gratuit jusqu'à 20 posts par mois |

Créé pour nous : skills `spectateur` et `publier`, `pc/retention.py`, `shorts/variete.py`.

Non vérifié (sites bloqués depuis le cloud) : comment Metricool reçoit un fichier vidéo par Claude, et si un Short
envoyé sur 3 applis compte pour 1 ou 3 posts.
