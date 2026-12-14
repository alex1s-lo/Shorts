"""PC : télécharge les musiques libres de droits du catalogue (data/musique.json) dans D:\\FortniteShorts\\musique\\.

python pc/musique.py          télécharge ce qui manque, vérifie que chaque fichier est un vrai MP3, mesure sa durée
Les fichiers ne vont jamais dans git. Le crédit de chaque piste est écrit automatiquement en description.
"""
from __future__ import annotations

import json
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import musique  # noqa: E402
from shorts.config import MUSIC  # noqa: E402


def duration(p: Path) -> float | None:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    try:
        return round(float(r.stdout.strip()), 1)
    except ValueError:
        return None


def main() -> int:
    MUSIC.mkdir(parents=True, exist_ok=True)
    data = json.loads(musique.CATALOG.read_text("utf-8"))
    bad = 0
    for t in data["tracks"]:
        out = MUSIC / t["file"]
        if not out.exists() and t.get("download"):
            try:
                req = urllib.request.Request(t["download"], headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    out.write_bytes(r.read())
            except Exception as e:  # noqa: BLE001
                print(f"ÉCHEC  {t['title']} : {e}")
        d = duration(out) if out.exists() else None
        if d is None or d < 20:
            out.unlink(missing_ok=True)
            bad += 1
            print(f"MANQUE {t['title']} ({t.get('download')})")
            continue
        t["duration"] = d
        print(f"OK     {t['title']:35} {d:6.1f} s  {', '.join(t['moods'])}")
    musique.CATALOG.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"\n{len(data['tracks']) - bad} pistes prêtes, {bad} manquantes")
    return 1 if bad == len(data["tracks"]) else 0


if __name__ == "__main__":
    sys.exit(main())
