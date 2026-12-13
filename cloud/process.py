"""Côté CLOUD (ou n'importe où) : traite les vidéos 'downloaded'.

Lit <src>/<id>.mp4, écrit les Shorts dans <out>, passe l'état à 'processed'.
Le montage appelle shorts.clip.make_clip ; remplacez-le par votre pipeline.py
(détection de moments forts, hooks, fond flouté) quand il sera dans le dépôt.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import queue  # noqa: E402
from shorts.clip import make_clip  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--src", type=Path, required=True, help="dossier des sources")
    p.add_argument("--out", type=Path, required=True, help="dossier des Shorts finis")
    p.add_argument("--length", type=float, default=30)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for item in queue.with_state("downloaded"):
        video = a.src / f'{item["id"]}.mp4'
        if not video.exists():
            print("source absente (pas encore synchronisée ?)", video)
            continue
        out = a.out / f'{item["id"]}_01.mp4'
        make_clip(video, 0, a.length, out)
        queue.set_state(item["id"], "processed", output=out.name)
        print("OK", out)


if __name__ == "__main__":
    main()
