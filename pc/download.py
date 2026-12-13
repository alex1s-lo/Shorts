"""PC : télécharge les vidéos 'to_download' dans SOURCES (D:\\FortniteShorts\\sources).

python pc/download.py [--cookies-from chrome] [--limit 5]
--cookies-from : uniquement avec votre accord (utilise votre session YouTube).
Alternative sans risque : télécharger depuis YouTube Studio et poser <id>.mp4 dans SOURCES,
puis `python -m shorts.queue set <id> downloaded`.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import queue  # noqa: E402
from shorts.config import SOURCES  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cookies-from", help="chrome | edge | firefox")
    p.add_argument("--limit", type=int, default=5, help="nombre max de vidéos (ordre de la file = chronologique)")
    a = p.parse_args()
    SOURCES.mkdir(parents=True, exist_ok=True)
    for item in queue.with_state("to_download")[:a.limit]:
        cmd = ["yt-dlp", "-f", "bv*[height<=1080]+ba/b", "--merge-output-format", "mp4",
               "-o", str(SOURCES / f'{item["id"]}.%(ext)s')]
        if a.cookies_from:
            cmd += ["--cookies-from-browser", a.cookies_from]
        cmd.append(f'https://www.youtube.com/watch?v={item["id"]}')
        ok = subprocess.run(cmd).returncode == 0
        queue.set_state(item["id"], "downloaded" if ok else "failed")
        print("OK  " if ok else "FAIL", item["id"])


if __name__ == "__main__":
    main()
