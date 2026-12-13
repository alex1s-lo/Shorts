# Installation sur le PC Windows (une fois, ~15 min)

1. **Outils** (PowerShell) :
   ```powershell
   winget install Python.Python.3.12
   winget install Gyan.FFmpeg
   winget install Git.Git
   ```
   Fermer et rouvrir PowerShell, puis vérifier : `python --version`, `ffmpeg -version`, `git --version`.

2. **Le dépôt** :
   ```powershell
   cd D:\
   git clone https://github.com/alex1s-lo/Shorts.git ShortsRepo
   cd ShortsRepo
   git checkout claude/kind-sagan-sradwz
   python -m pip install -r requirements.txt
   ```
   (`faster-whisper` télécharge un modèle d'environ 500 Mo au premier usage.)

3. **Dossier de travail** : par défaut `D:\FortniteShorts` (vidéos, rendus, voix off ; jamais dans git).
   Les 5 compilations déjà téléchargées par l'autre session y sont déjà (`sources\`).
   Pour un autre dossier : `setx SHORTS_DIR "E:\MesShorts"`.

4. **Vérifier que tout marche** :
   ```powershell
   python -m unittest discover tests
   ```
   Tous les tests doivent être « OK ».

5. **Premier essai** (sans rien télécharger) :
   ```powershell
   python pc/analyze.py 4K9v_O3urV4
   git add -A; git commit -m "analyse"; git push
   ```
   Puis demander à Claude (cloud ou PC) : « crée les Shorts de 4K9v_O3urV4 » (skill `creer-short`).

## Si YouTube bloque les téléchargements (« Sign in to confirm you're not a bot »)
- Solution sûre : télécharger la vidéo depuis YouTube Studio (Contenu, ⋮, Télécharger), la renommer
  `<id>.mp4`, la poser dans `D:\FortniteShorts\sources`, puis `python -m shorts.queue set <id> downloaded`.
- Solution rapide : `python pc/download.py --cookies-from chrome` (utilise la session de ton navigateur ;
  petit risque de signalement du compte pour téléchargement automatisé).
- Mettre yt-dlp à jour règle souvent le problème : `python -m pip install -U yt-dlp`.
