# La routine (le process régulier)

But : **1 Short par jour**, chacun pensé par un agent, avec le moins d'effort possible pour toi.
Tableau de bord toujours à jour : `data/tableau.md` (ce qui est prêt, ce qui manque, qui doit agir).

## Qui fait quoi
| Qui | Quoi | Comment |
|---|---|---|
| **PC** (tous les jours, tout seul) | télécharge et analyse les vidéos suivantes (ordre chronologique), monte les briefs, contrôle la qualité, prépare les dossiers à poster, relève les vues | `python pc/cycle.py --cookies-from "<Opera GX>"` (Planificateur de tâches Windows) |
| **Agent** (quand tu lui dis « vérifie » ou « fais la semaine ») | écrit les briefs, relit les contrôles qualité, corrige ce qui est < 8/10, fait le bilan, la veille, l'étude | skills `creer-short`, `bilan`, `veille-tendances`, `etudier-shorts`, `preparer-semaine` |
| **Toi** (5 min par jour) | regarder le Short sur ton téléphone, publier sur les 3 applis avec le son indiqué, noter le lien | `renders/a_poster/<short>/` puis `python pc/stats.py add <short> <lien>` |

## Le rythme
- **Chaque jour** : le PC passe `cycle.py` (par ex. à 10 h). Toi : tu publies le Short du jour au même
  créneau (soir), en ajoutant **dans l'appli** le son noté dans `youtube.txt` / `tiktok.txt`.
  Tu réponds aux premiers commentaires dans l'heure.
- **Chaque semaine** (dimanche) : tu dis à l'agent « fais la semaine ». Il fait :
  1. `bilan` : ce qui a marché, et la boucle d'apprentissage (`docs/POLITIQUE.md` : quoi refaire, quoi
     tester, quoi abandonner, recettes de la semaine) (vues 48 h / 7 j relevées automatiquement ; ajoute « Viewed vs swiped
     away » depuis YouTube Studio si tu peux, c'est la meilleure note du hook) ;
  2. `veille-tendances` : sons et formats du moment ;
  3. `preparer-semaine` + `creer-short` : 7 briefs pour la semaine (ordre chronologique) ;
  4. relance le PC (message direct à la session PC) qui monte tout.
- **Chaque semaine, tout seul** : l'agent qui scrolle (`pc/scroll.py`, lancé par `cycle.py`) swipe le fil
  Shorts comme un spectateur de la niche (navigateur anonyme, jamais ton compte), regarde les Shorts Fortnite
  récents et les hashtags TikTok, repère les **pépites** (Shorts récents qui explosent, surtout sur de petites
  chaînes) et les **sons qui montent**, et fait étudier les pépites en détail. Rapport : `data/veille/`.
- **Phase d'apprentissage (maintenant)** : `python pc/scroll.py --intensif` : 4 bulles de l'algorithme
  (nostalgie Fortnite, Fortnite tout court, nostalgie gaming, edits) x 100 Shorts, 12 hashtags TikTok,
  tous les Shorts récents des requêtes, 40 pépites étudiées en détail (2-3 h de PC). À relancer chaque jour
  tant qu'on n'a pas publié nos 10 premiers Shorts, puis une fois par semaine.
- **Chaque mois** : nouvelle étude des Shorts qui marchent (`pc/study.py --general`, puis skill
  `etudier-shorts`) : les codes changent vite.

## Mettre le PC en automatique (une fois)
Dans la session PC (elle te demandera ton accord, c'est une modification de ton ordinateur) :
```
schtasks /Create /SC DAILY /ST 10:00 /TN "Shorts cycle" /TR "cmd /c cd /d D:\ShortsRepo && python pc\cycle.py --cookies-from \"<profil Opera GX>\" >> D:\FortniteShorts\cycle.log 2>&1"
```
Le PC doit être allumé à cette heure-là (sinon : la lancer à la main, `python pc\cycle.py`).

## Les garde-fous (automatiques)
- `python -m shorts.brief check` : anglais, pas de voix, pseudo flouté, hook ≤ 8 mots, rien de figé > 4 s,
  titres, doublons.
- `pc/qc.py` après chaque rendu : note /10, début mou, images immobiles, **voix encore audible**, volume,
  boucle → `docs/controle/<short>.md`. Un Short < 8 n'est pas proposé tant que l'agent ne l'a pas revu.
- Rien n'est jamais publié sans toi.
