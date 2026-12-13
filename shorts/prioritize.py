"""Classe les vidéos du catalogue par potentiel de Shorts nostalgie -> docs/CATALOGUE.md

Score transparent (chaque point est expliqué dans la colonne « pourquoi »), à ajuster avec nos stats.
python -m shorts.prioritize [--top 80]
"""
import argparse
import re
import unicodedata
from datetime import date
from pathlib import Path

from shorts.catalog import load
from shorts.seasons import label, season_for

ROOT = Path(__file__).resolve().parent.parent

# Ère « âge d'or » du Chapitre 1 : la plus forte charge nostalgique (Tilted, 2018).
ERA = {"C1-PS": 4, "C1S1": 4, "C1S2": 5, "C1S3": 5, "C1S4": 5, "C1S5": 5, "C1S6": 4, "C1S7": 4,
       "C1S8": 3, "C1S9": 3, "C1SX": 4, "C2S1": 2, "C2S2": 2, "C2S3": 1, "C2S4": 1}
KEYWORDS = {
    r"fusee|rocket|concert|cube|volcan|evenement|event|trou noir|black hole|marshmello|travis": (4, "événement en direct"),
    r"\btop ?1\b|victoire|victory|\bwin\b|gagn": (3, "top 1"),
    r"premi(er|ere) (top|kill|win|partie|victoire|fois)|first (win|victory|time)|\b1er top": (3, "« premier »"),
    r"thanos|gant|infinity": (3, "mode Thanos"),
    r"tilted|retail|dusty|pleasant|loot lake|salty|greasy|tomato|wailing|snobby|lucky|lonely|risky|"
    r"paradise|lazy|polar|frosty|happy hamlet|neo": (2, "lieu disparu"),
    r"blitz|playground|50 ?v ?50|50v50|disco|food fight|sniper|steady storm|solid gold|\bmode\b": (2, "mode temporaire"),
    r"dr[ôo]le|fail|bug|rage|wtf|mdr|lol|funny|fou": (2, "drôle/inattendu"),
    r"\bduo\b|squad|escouade|\bpotes?\b|\bamis?\b|random|ennemi": (1, "histoire à plusieurs"),
    r"(\d{1,2}) ?(kills?|frags?|[ée]lim)": (0, ""),  # traité à part
}


def norm(s: str) -> str:
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()


def score(v: dict) -> tuple[int, list[str]]:
    pts, why = 0, []
    when = v.get("upload_date") or v.get("played_date_guess")
    if when:
        d = date.fromisoformat(when)
        s = season_for(d)
        if s:
            e = ERA.get(s[0], 0)
            pts += e
            if e:
                why.append(f"{label(d)} (+{e})")
    title = norm(v.get("title", ""))
    for pat, (p, w) in KEYWORDS.items():
        if p and re.search(pat, title):
            pts += p
            why.append(f"{w} (+{p})")
    m = re.search(r"(\d{1,2}) ?(kills?|frags?|elim)", title)
    if m and int(m.group(1)) >= 8:
        b = 2 if int(m.group(1)) >= 12 else 1
        pts += b
        why.append(f"{m.group(1)} kills (+{b})")
    dur = v.get("duration") or 0
    if dur and dur < 45:
        pts -= 2
        why.append("très courte (-2)")
    return pts, why


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--top", type=int, default=80)
    a = p.parse_args()
    vids = load()
    ranked = sorted(vids, key=lambda v: -score(v)[0])
    lines = ["# Catalogue classé (potentiel nostalgie)", "",
             f"{len(vids)} vidéos. Généré par `python -m shorts.prioritize`. Score = indices simples ; "
             "l'agent doit quand même regarder les images.", "",
             "| # | Score | Vidéo | Date | Durée | Vues | Pourquoi |", "|---|---|---|---|---|---|---|"]
    for n, v in enumerate(ranked[:a.top], 1):
        s, why = score(v)
        dur = f'{int(v["duration"] // 60)}:{int(v["duration"] % 60):02d}' if v.get("duration") else ""
        t = (v.get("title") or "").replace("|", "/")
        lines.append(f'| {n} | {s} | [{t}](https://youtu.be/{v["id"]}) `{v["id"]}` | {v.get("upload_date") or ("~" + v["played_date_guess"] if v.get("played_date_guess") else "?")} '
                     f'| {dur} | {v.get("views") or ""} | {", ".join(why)} |')
    nodate = sum(1 for v in vids if not v.get("upload_date"))
    if nodate:
        lines += ["", f"⚠ {nodate} vidéos sans date : lancer `python pc/catalog.py --channel ... --details` ou `--csv`."]
    (ROOT / "docs" / "CATALOGUE.md").write_text("\n".join(lines) + "\n", "utf-8")
    print("docs/CATALOGUE.md :", min(a.top, len(vids)), "lignes")


if __name__ == "__main__":
    main()
