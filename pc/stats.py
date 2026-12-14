"""PC : relève tout seul les vues, likes et commentaires des Shorts publiés (chiffres publics, via yt-dlp).

1. Après chaque publication, noter le lien (une ligne par plateforme) :
   python pc/stats.py add <short> <lien>          (plateforme devinée d'après le lien)
   -> data/published.csv
2. Chaque jour (pc/cycle.py le fait) :  python pc/stats.py
   -> data/stats_history.csv (un relevé par jour et par lien)
   -> data/results.csv : views_48h (relevé à 2-3 jours), views_7d (à 7-9 jours), likes, comments
   -> docs/BILAN.md régénéré (python -m shorts.learn)
Les « Viewed vs swiped away » et « durée moyenne regardée » ne sont pas publics : les relever dans
YouTube Studio (python -m shorts.learn add <short> youtube viewed_pct=.. avg_view_pct=..).
TikTok : vues publiques lisibles. Instagram : demande une connexion, à relever à la main.
"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import learn  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PUBLISHED = ROOT / "data" / "published.csv"
HISTORY = ROOT / "data" / "stats_history.csv"
PUB_FIELDS = ["short", "platform", "url", "published", "hour"]
RESULTS = learn.RESULTS
HIST_FIELDS = ["date", "short", "platform", "views", "likes", "comments"]


def platform_of(url: str) -> str:
    u = url.lower()
    return "tiktok" if "tiktok" in u else "instagram" if "instagram" in u else "youtube"


def _rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _write(path: Path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in fields} for r in rows)


def add(short: str, url: str, published: str | None = None, hour: int | None = None) -> None:
    rows = [r for r in _rows(PUBLISHED) if not (r["short"] == short and r["platform"] == platform_of(url))]
    rows.append({"short": short, "platform": platform_of(url), "url": url,
                 "published": published or date.today().isoformat(),
                 "hour": hour if hour is not None else "" if published else datetime.now().hour})  # créneau de publication (shorts/policy.py)
    _write(PUBLISHED, PUB_FIELDS, rows)
    learn.add(short, platform_of(url), {"published": published or date.today().isoformat()}, path=RESULTS)


def fetch(url: str) -> dict | None:
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "-J", "--skip-download", "--no-warnings", url],
                       capture_output=True, text=True)
    if r.returncode:
        return None
    i = json.loads(r.stdout)
    return {"views": i.get("view_count"), "likes": i.get("like_count"), "comments": i.get("comment_count")}


def update(today: date | None = None, fetcher=fetch) -> list[str]:
    today = today or date.today()
    hist = _rows(HISTORY)
    done = []
    for p in _rows(PUBLISHED):
        if p["platform"] == "instagram":
            continue
        s = fetcher(p["url"])
        if not s or s["views"] is None:
            continue
        hist = [h for h in hist if not (h["date"] == today.isoformat() and h["short"] == p["short"]
                                        and h["platform"] == p["platform"])]
        hist.append({"date": today.isoformat(), "short": p["short"], "platform": p["platform"], **s})
        age = (today - date.fromisoformat(p["published"])).days
        vals = {"likes": s["likes"], "comments": s["comments"]}
        cur = next((r for r in learn.load(RESULTS) if r["short"] == p["short"] and r["platform"] == p["platform"]), {})
        if 2 <= age <= 3 and not cur.get("views_48h"):
            vals["views_48h"] = s["views"]
        if 7 <= age <= 9 and not cur.get("views_7d"):
            vals["views_7d"] = s["views"]
        learn.add(p["short"], p["platform"], {k: v for k, v in vals.items() if v is not None}, path=RESULTS)
        done.append(f"{p['short']} {p['platform']} : {s['views']} vues (J+{age})")
    _write(HISTORY, HIST_FIELDS, hist)
    return done


def main() -> None:
    a = sys.argv[1:]
    if a[:1] == ["add"]:
        add(a[1], a[2], a[3] if len(a) > 3 else None)
        print("noté :", a[1], platform_of(a[2]))
        return
    for line in update():
        print(line)
    subprocess.run([sys.executable, "-m", "shorts.learn"], cwd=ROOT)
    subprocess.run([sys.executable, "-m", "shorts.policy"], cwd=ROOT, stdout=subprocess.DEVNULL)  # docs/POLITIQUE.md


if __name__ == "__main__":
    main()
