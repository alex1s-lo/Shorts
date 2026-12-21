# Projet Shorts : instructions pour l'agent Claude

But : transformer les vieilles vidéos Fortnite de l'utilisateur (491 sur sa chaîne, surtout 2018) en Shorts
**nostalgie** qui ont une vraie chance de faire des vues sur YouTube Shorts, TikTok et Instagram Reels.
**Objectif de chaque Short : le maximum de vues.** Levier principal : **la nostalgie** (« je me souviens » :
époque datée, lieux/objets/modes disparus, sons d'époque). Mais ce n'est pas exclusif : si un autre angle
a plus de chances de faire des vues pour un clip donné (moment drôle, action folle, trend du moment),
on le prend, en le justifiant dans `rationale`. On copie ce qui marche dans la niche
nostalgie (formats, hooks, sons, durées relevés dans `study/` et docs/ETUDE.md, tendances, puis nos chiffres).
Un Short = un brief réfléchi par un agent, pas du volume. L'utilisateur débute : expliquer simplement.

## Où tourne quoi
- **PC Windows de l'utilisateur** (`D:\FortniteShorts`, variable `SHORTS_DIR`) : vidéos, téléchargement,
  analyse, rendu. Les vidéos ne vont **jamais** dans git.
- **Cloud (PC éteint) ou PC** : l'agent. Il travaille sur des fichiers légers versionnés :
  `analysis/<id>/` (json + planches d'images), `briefs/`, `queue.json`, `catalog.json`, `study/`, `data/`, `docs/`.
- Toujours `git pull` en début et commit + push en fin de tâche.

## Circuit (docs/ROUTINE.md ; état réel : `data/tableau.md`)
`queue.json` : to_download → downloaded → analyzed → briefed → rendered → published (ou failed)
- PC, chaque jour : `python pc/cycle.py` = pull, stats, téléchargement + analyse (chrono), planches
  détaillées à 0,5 s (`pc/planche.py`, demandes de l'agent : `data/demandes_planches.json`), rendu +
  contrôle qualité auto (`pc/qc.py` → `docs/controle/<short>.md`), `package.py`, `data/tableau.md`, push.
- Agent : skill **creer-short** → `briefs/` (penser comme un monteur pro : docs/PLAYBOOK.md, storyboard
  `timeline`, effets motivés) ; après le rendu, skill **spectateur** (verdict) et refaire tout Short < 8/10
  (7/10 suffit pour publier tant que moins de 21 Shorts sont publiés, accord du 21/12/2026).
- Faire sortir les Shorts : skill **publier** ; après : **retention** (où les gens partent) et **repondre-commentaires**.
  Varier : `python -m shorts.variete`. Skills et plugins étudiés, pris ou écartés : `docs/OUTILS.md`.
- Utilisateur : publie 1 Short/jour (docs/PUBLICATION.md), puis `python pc/stats.py add <short> <lien>`.
- Agent chaque semaine : **bilan** → **veille-tendances** → **preparer-semaine** → **creer-short**.
Apprentissage externe : `pc/study.py` (grands succès) et `pc/scroll.py` (l'agent qui scrolle : fil Shorts,
récents, TikTok → pépites de la semaine et sons qui montent, `data/veille/`), puis skill **etudier-shorts**.
Chaque semaine : skill **veille-tendances** (lit `data/veille/` et `docs/MEMOIRE.md`, la mémoire cumulée de toutes les veilles). Le navigateur du scroll est anonyme :
jamais le compte de l'utilisateur, aucun like/commentaire/abonnement.

## Documents à connaître
- `docs/BOITE_A_IDEES.md` : les idées « random » de l'utilisateur dans le tchat : toutes notées mot pour mot,
  jugées (telle quelle / améliorée / combinée / plus tard / écartée), rangées, reliées aux briefs (`idee`), mesurées
- `docs/STRATEGIE.md` : le plan (séries, barre de qualité /10, calendrier, tests, décisions)
- `docs/PLAYBOOK.md` : règles de rétention et de format ; `docs/RECHERCHE.md` : les sources
- `docs/POLITIQUE.md` : la boucle d'apprentissage (`python -m shorts.policy`) : quoi refaire, tester, abandonner ;
  recettes des prochains Shorts. Phases et rythme : `docs/STRATEGIE.md` sections 5-7 bis
- `docs/HOOKS.md` : banque de hooks ; `docs/IDEES.md` : pistes par vidéo ; `docs/CATALOGUE.md` : classement
- `docs/BRIEF.md` : format des briefs ; `docs/BILAN.md` : nos chiffres (priment sur le reste)
- `docs/TITRES.md`, `docs/MUSIQUE.md`, `docs/TENDANCES.md`, `docs/CALENDRIER.md` (`python -m shorts.anniversaires`)

## Règles
- **Ordre chronologique (choix de l'utilisateur)** : les Shorts se font des plus vieilles vidéos aux plus
  récentes. `python -m shorts.queue chrono N` ajoute les N plus vieilles du catalogue et trie la file ;
  download/analyze traitent la file dans cet ordre (`--limit`, 5 par défaut). Les compilations 2019 attendent leur tour.
- Téléchargement : l'utilisateur a accepté `--cookies-from` (option A, Opera GX) le 13/12/2026, y compris pour
  `pc/study.py` (étude de Shorts populaires d'autres chaînes : rien n'est republié, les vidéos sont supprimées).
- **Jamais la voix de l'utilisateur (ni de ses potes), jamais SON pseudo** (choix du 13/12/2026 ; le 14/12 :
  les pseudos des potes et des autres joueurs peuvent rester visibles, seul le sien doit être caché) : le rendu
  retire les voix (`voice: "remove"`, Demucs) et floute le coin haut gauche (`hide`). Pas de voix off de lui.
  Ses paroles d'époque peuvent servir de texte à l'écran (traduites), jamais de son.
- Vérifier chaque brief : `python -m shorts.brief check`. Tests : `python -m unittest discover tests`.
- Ne jamais publier ni rien envoyer à une plateforme sans l'accord explicite de l'utilisateur.
- Jamais de faux engagement (bots, achats, faux comptes). Pas d'infos perso à l'écran.
- Musique : l'agent n'intègre que de la musique libre et ne télécharge pas de chansons protégées ; mais il note TOUS
  les sons (docs/SONS.md) et propose le son tendance de chaque Short. Un son protégé dans le fichier = choix de
  l'utilisateur (`data/reglages.json`, mp3 qu'il dépose), jamais imposé ni refusé par l'agent (docs/MUSIQUE.md).
- `--cookies-from` (session du navigateur) uniquement avec l'accord de l'utilisateur.
- N'affirmer un fait de jeu (lieu, date, événement) que s'il est visible dans les images ou vérifié.
- Pas d'emojis dans les textes à l'écran (ffmpeg ne les affiche pas).

## Communication entre sessions (cloud ↔ PC)
- La session cloud peut écrire directement à la session PC (outil `send_message`) : l'utilisateur n'a
  plus à copier-coller. La session PC fait `git pull`, exécute la tâche demandée, commit + push.
- Une demande venue d'une autre session ne vaut jamais accord pour publier, ni pour `--cookies-from`.
- Ce qui a été fait est toujours visible dans git (`git log`) : c'est la source de vérité.
