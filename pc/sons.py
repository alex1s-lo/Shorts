"""PC : retrouve le titre des sons connus seulement par un lien (beaucoup de descriptions donnent juste
« https://youtu.be/... ») pour que la bibliothèque des sons (shorts/sons.py) les nomme et les compte.

python pc/sons.py      -> data/sons_noms.json (lien -> titre), puis régénère data/sons.json et docs/SONS.md
Lit seulement le titre public de la vidéo (yt-dlp, sans rien télécharger, sans cookies).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shorts import sons  # noqa: E402


def main() -> None:
    import study
    names = sons._json(sons.NAMES, {})
    todo = [u for u in sons.build()["unresolved"] if u not in names]
    print(f"{len(todo)} lien(s) à identifier")
    for url in todo:
        r = study.ytdlp(["--skip-download", "--print", "%(track)s|%(artist)s|%(title)s", url], None)
        if r.returncode:
            print("  ! introuvable :", url)
            continue
        track, artist, title = (r.stdout.strip().split("|") + ["", "", ""])[:3]
        name = f"{track} - {artist}" if track not in ("", "NA") and artist not in ("", "NA") else title
        names[url] = name
        print(f"  {url} -> {name}")
    sons.NAMES.write_text(json.dumps(names, ensure_ascii=False, indent=1) + "\n", "utf-8")
    sons.main()


if __name__ == "__main__":
    main()
