"""À lancer SUR LE PC : télécharge les vidéos 'to_download' de queue.json.

Les fichiers vont dans <sync_dir>/sources, un dossier synchronisé avec
Google Drive (Google Drive pour ordinateur), d'où le cloud les récupère.
Usage : python pc/download.py --sync-dir "G:\\Mon Drive\\Shorts" [--cookies-from chrome]
--cookies-from n'est à utiliser qu'avec votre accord (accès à votre session).
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import queue  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--sync-dir", type=Path, required=True)
    p.add_argument("--cookies-from", help="chrome | edge | firefox (optionnel)")
    a = p.parse_args()
    src = a.sync_dir / "sources"
    src.mkdir(parents=True, exist_ok=True)
    for item in queue.with_state("to_download"):
        cmd = ["yt-dlp", "-f", "bv*[height<=1080]+ba/b", "--merge-output-format", "mp4",
               "-o", str(src / f'{item["id"]}.%(ext)s')]
        if a.cookies_from:
            cmd += ["--cookies-from-browser", a.cookies_from]
        cmd.append(f'https://www.youtube.com/watch?v={item["id"]}')
        ok = subprocess.run(cmd).returncode == 0
        queue.set_state(item["id"], "downloaded" if ok else "failed")
        print(("OK  " if ok else "FAIL"), item["id"])
    print("Terminé. Faites 'git add queue.json && git commit && git push' pour que le cloud voie l'état.")


if __name__ == "__main__":
    main()
