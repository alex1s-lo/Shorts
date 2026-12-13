"""PC : « faire regarder » des Shorts qui marchent à l'agent Claude.

Cherche des Shorts sur YouTube, garde les plus vus, et pour chacun produit dans study/<id>/ :
  meta.json        titre, chaîne, vues, vues/jour, likes, commentaires, durée, date, rythme de montage
  debut.jpg        les 3 premières secondes (0 / 0,5 / 1 / 1,5 / 2 / 3 s) : le hook visuel
  apercu.jpg       12 images réparties sur tout le Short : la structure
  transcription.txt (si faster-whisper) ce qui est dit
La vidéo est supprimée aussitôt : seul ce résumé reste (étude privée, rien n'est republié).
Ensuite l'agent lit study/ et écrit ses leçons dans docs/ETUDE.md (skill « etudier-shorts »).

python pc/study.py                              requêtes par défaut (nostalgie Fortnite, en anglais)
python pc/study.py "fortnite 2018 nostalgie"    vos propres requêtes
Options : --per-query 40  --keep 25  --min-views 100000  --cookies-from chrome (avec accord)
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import media, transcribe  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "study"
QUERIES = [
    "old fortnite nostalgia #shorts", "fortnite og nostalgia #shorts", "who remembers fortnite #shorts",
    "fortnite chapter 1 memories #shorts", "fortnite 2018 #shorts", "fortnite season 4 2018 #shorts",
    "fortnite og memories edit #shorts", "fortnite chapter 1 edit #shorts", "tilted towers nostalgia #shorts",
    "fortnite then vs now #shorts", "guess the fortnite season #shorts", "fortnite og removed #shorts",
]


def ytdlp(args: list[str], cookies: str | None) -> subprocess.CompletedProcess:
    cmd = ["yt-dlp", "--no-warnings"] + (["--cookies-from-browser", cookies] if cookies else []) + args
    return subprocess.run(cmd, capture_output=True, text=True)


def search(q: str, n: int, cookies: str | None) -> list[dict]:
    r = ytdlp(["--flat-playlist", "-J", f"ytsearch{n}:{q}"], cookies)
    if r.returncode:
        print("  recherche échouée :", q, r.stderr.strip()[-200:])
        return []
    return [e for e in json.loads(r.stdout).get("entries", [])
            if e.get("id") and (e.get("duration") or 999) <= 180]


def fetch(vid: str, workdir: Path, cookies: str | None) -> tuple[dict, Path] | None:
    url = f"https://www.youtube.com/shorts/{vid}"
    r = ytdlp(["-J", "--skip-download", url], cookies)
    if r.returncode:
        return None
    info = json.loads(r.stdout)
    out = workdir / f"{vid}.mp4"
    r = ytdlp(["-f", "bv*[height<=640]+ba/b[height<=640]/b", "--merge-output-format", "mp4",
               "-o", str(out), url], cookies)
    return (info, out) if r.returncode == 0 and out.exists() else None


def sound_from_description(desc: str) -> str | None:
    """Repère un son cité dans la description (« Song: … », « Music: … », « sound: … », « 🎵 … »)."""
    import re
    m = re.search(r"(?im)^\s*(?:song|music|sound|musique|son|audio|🎵|🎶)\s*[:\-–]\s*(.+)$", desc)
    return m.group(1).strip()[:80] if m else None


def sound_of(m: dict) -> str | None:
    if m.get("track"):
        return f'{m["track"]} - {m["artist"]}' if m.get("artist") else m["track"]
    return m.get("sound_in_description")


def study_one(info: dict, video: Path) -> dict:
    vid = info["id"]
    d = STUDY / vid
    d.mkdir(parents=True, exist_ok=True)
    dur = media.duration(video)
    media.strip(video, [t for t in (0, 0.5, 1, 1.5, 2, 3) if t < dur], d / "debut.jpg", width=180)
    media.strip(video, [dur * (i + 0.5) / 12 for i in range(12)], d / "apercu.jpg", width=150, cols=6)
    cuts = media.scene_cuts(video, 0.3)
    up = info.get("upload_date")
    age = (date.today() - date(int(up[:4]), int(up[4:6]), int(up[6:]))).days if up else None
    views = info.get("view_count") or 0
    meta = {
        "id": vid, "url": f"https://www.youtube.com/shorts/{vid}", "title": info.get("title"),
        "channel": info.get("channel"), "channel_followers": info.get("channel_follower_count"),
        "views": views, "likes": info.get("like_count"), "comments": info.get("comment_count"),
        "upload_date": f"{up[:4]}-{up[4:6]}-{up[6:]}" if up else None, "age_days": age,
        "views_per_day": round(views / max(age, 1)) if age is not None else None,
        "views_per_follower": round(views / info["channel_follower_count"], 2)
        if info.get("channel_follower_count") else None,
        "duration": round(dur, 1), "cuts": len(cuts), "cuts_per_10s": round(10 * len(cuts) / max(dur, 1), 1),
        "first_cut_s": cuts[0] if cuts else None,
        "description": (info.get("description") or "")[:400], "tags": (info.get("tags") or [])[:20],
        "language": info.get("language"),
        # Musique / son utilisé (YouTube l'indique souvent : « Music in this video » ou piste du son Shorts)
        "track": info.get("track"), "artist": info.get("artist") or ", ".join(info.get("artists") or []) or None,
        "sound_in_description": sound_from_description(info.get("description") or ""),
    }
    ws = transcribe.words(video)
    if ws:
        (d / "transcription.txt").write_text(transcribe.as_text(ws) + "\n", "utf-8")
        meta["words_in_first_3s"] = " ".join(w["w"] for w in ws if w["start"] < 3)
    (d / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", "utf-8")
    return meta


def write_index() -> None:
    metas = [json.loads(p.read_text("utf-8")) for p in STUDY.glob("*/meta.json")]
    metas.sort(key=lambda m: -(m.get("views") or 0))
    (STUDY / "index.json").write_text(json.dumps(metas, indent=1, ensure_ascii=False) + "\n", "utf-8")
    lines = ["# Shorts étudiés (données brutes)", "", "Généré par `pc/study.py`. Les leçons sont dans docs/ETUDE.md.",
             "", "| Vues | Vues/jour | Durée | Coupes/10 s | Titre | Chaîne |", "|---|---|---|---|---|---|"]
    for m in metas:
        t = (m.get("title") or "").replace("|", "/")
        lines.append(f'| {m.get("views", 0):,} | {m.get("views_per_day") or "?"} | {m["duration"]} s '
                     f'| {m["cuts_per_10s"]} | [{t}]({m["url"]}) `{m["id"]}` | {m.get("channel") or ""} |')
    from collections import Counter
    sounds = Counter(x for x in (sound_of(m) for m in metas) if x)
    views = Counter()
    for m in metas:
        if sound_of(m):
            views[sound_of(m)] += m.get("views") or 0
    lines += ["", "## Sons les plus utilisés par ces Shorts", "",
              "À ajouter **dans l'appli** au moment de publier (jamais dans le fichier). Voir docs/MUSIQUE.md.", "",
              "| Son | Nb de Shorts | Vues cumulées |", "|---|---|---|"]
    for snd, n in sounds.most_common(15):
        lines.append(f"| {snd} | {n} | {views[snd]:,} |")
    if not sounds:
        lines.append("| (aucun son identifié dans les métadonnées : écouter les Shorts du haut du tableau) | | |")
    (STUDY / "README.md").write_text("\n".join(lines) + "\n", "utf-8")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("queries", nargs="*")
    p.add_argument("--per-query", type=int, default=40)
    p.add_argument("--keep", type=int, default=25)
    p.add_argument("--min-views", type=int, default=100_000)
    p.add_argument("--cookies-from")
    a = p.parse_args()
    seen: dict[str, dict] = {}
    for q in a.queries or QUERIES:
        for e in search(q, a.per_query, a.cookies_from):
            seen.setdefault(e["id"], e)
        print(f"{q!r}: {len(seen)} Shorts uniques")
    done = {p.name for p in STUDY.iterdir() if (p / "meta.json").exists()}
    todo = sorted((e for e in seen.values() if (e.get("view_count") or 0) >= a.min_views and e["id"] not in done),
                  key=lambda e: -(e.get("view_count") or 0))[:a.keep]
    tmp = Path(tempfile.mkdtemp())
    try:
        for e in todo:
            got = fetch(e["id"], tmp, a.cookies_from)
            if not got:
                print("  échec", e["id"])
                continue
            m = study_one(*got)
            got[1].unlink(missing_ok=True)
            print(f'  OK {m["views"]:>12,} vues  {m["title"]}')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    write_index()
    print("Terminé :", STUDY / "README.md")


if __name__ == "__main__":
    main()
