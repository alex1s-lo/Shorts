"""PC : construit catalog.json, la liste de VOS vidéos (métadonnées seulement, rien n'est téléchargé).

Trois sources possibles (de la plus simple à la plus robuste) :
  python pc/catalog.py --channel https://www.youtube.com/@VOTRE_CHAINE/videos
  python pc/catalog.py --channel ... --details            (dates exactes, 1 requête par vidéo, lent)
  python pc/catalog.py --csv export.csv                   (export YouTube Studio ou Google Takeout)

--details peut être bloqué par YouTube (« confirm you're not a bot ») : ajouter --cookies-from chrome
(avec votre accord), ou utiliser --csv. Les données déjà connues sont conservées : relancer complète.
Ensuite : python -m shorts.prioritize  -> docs/CATALOGUE.md
"""
import argparse
import csv
import json
import re
import subprocess
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts.catalog import CATALOG, load, merge, save  # noqa: E402


def from_channel(url: str, cookies: str | None = None) -> list[dict]:
    cmd = ["yt-dlp", "--flat-playlist", "-J"] + (["--cookies-from-browser", cookies] if cookies else [])
    out = subprocess.run(cmd + [url], capture_output=True, text=True, check=True)
    data = json.loads(out.stdout)
    return [{"id": e["id"], "title": e.get("title"), "duration": e.get("duration"),
             "views": e.get("view_count")} for e in data.get("entries", []) if e.get("id")]


def details(vid: str, cookies: str | None) -> dict | None:
    cmd = ["yt-dlp", "--skip-download", "-J", "--sleep-requests", "1"]
    if cookies:
        cmd += ["--cookies-from-browser", cookies]
    r = subprocess.run(cmd + [f"https://www.youtube.com/watch?v={vid}"], capture_output=True, text=True)
    if r.returncode != 0:
        print("  échec", vid, r.stderr.strip().splitlines()[-1:] if r.stderr else "")
        return None
    d = json.loads(r.stdout)
    up = d.get("upload_date")
    return {"id": vid, "title": d.get("title"), "duration": d.get("duration"), "views": d.get("view_count"),
            "likes": d.get("like_count"), "comments": d.get("comment_count"),
            "upload_date": f"{up[:4]}-{up[4:6]}-{up[6:]}" if up else None,
            "description": (d.get("description") or "")[:500], "tags": d.get("tags") or []}


def parse_date(s: str) -> str | None:
    s = s.strip().lower().replace(".", "")
    fr = {"janv": "jan", "févr": "feb", "fevr": "feb", "mars": "mar", "avr": "apr", "mai": "may", "juin": "jun",
          "juil": "jul", "août": "aug", "aout": "aug", "sept": "sep", "oct": "oct", "nov": "nov", "déc": "dec", "dec": "dec"}
    for k, v in fr.items():
        s = re.sub(rf"\b{k}\w*", v, s)
    if s[:4].isdigit() and s[4:5] == "-":
        return s[:10]
    for fmt in ("%b %d, %Y", "%d %b %Y", "%d/%m/%Y", "%m/%d/%Y", "%B %d, %Y"):
        try:
            return datetime.strptime(s.title(), fmt).date().isoformat()
        except ValueError:
            continue
    return None


def from_csv(path: Path) -> list[dict]:
    """Colonnes devinées : id / titre / date. Marche pour l'export Studio et Takeout (videos.csv)."""
    rows = list(csv.DictReader(path.open(encoding="utf-8-sig")))
    if not rows:
        return []
    cols = {c.lower(): c for c in rows[0]}

    def pick(*keys):
        for k in keys:
            for low, c in cols.items():
                if k in low:
                    return c
        return None
    cid, ctitle = pick("video id", "contenu", "content", "id"), pick("title", "titre")
    cdate = pick("publish", "publication", "create", "date", "time")
    cviews = pick("views", "vues")
    out = []
    for r in rows:
        vid = (r.get(cid) or "").strip()
        if len(vid) != 11:
            continue
        out.append({"id": vid, "title": r.get(ctitle), "upload_date": parse_date(r.get(cdate) or ""),
                    "views": int(float(r[cviews])) if cviews and (r.get(cviews) or "").replace(".", "").isdigit() else None})
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--channel")
    p.add_argument("--csv", type=Path)
    p.add_argument("--details", action="store_true")
    p.add_argument("--cookies-from")
    a = p.parse_args()
    items = load()
    if a.csv:
        items = merge(items, from_csv(a.csv))
    if a.channel:
        items = merge(items, from_channel(a.channel, a.cookies_from))
    save(items)
    if a.details:
        for i, it in enumerate(items):
            if it.get("upload_date"):
                continue
            d = details(it["id"], a.cookies_from)
            if d:
                items = merge(items, [d])
            if i % 10 == 0:
                save(items)
                print(f"{i}/{len(items)}")
        save(items)
    print(f"{len(items)} vidéos dans {CATALOG}")


if __name__ == "__main__":
    main()
