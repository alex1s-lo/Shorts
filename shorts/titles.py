"""Titres : règles et analyse.

Dans le fil des Shorts, le titre ne s'affiche presque pas : c'est le TEXTE À L'ÉCRAN (hook) qui retient.
Le titre sert surtout à la RECHERCHE (YouTube, Google) et aux pages de chaîne. Donc :
  - mots-clés que les gens tapent, au début : « Fortnite », la saison/l'année, le lieu/mode/événement ;
  - ≤ 60 caractères, sans hashtag (ils vont dans la description), pas tout en majuscules ;
  - ne pas recopier le hook mot pour mot : le titre décrit, le hook accroche.

python -m shorts.titles check "Mon titre"       vérifie un titre
python -m shorts.titles study                   ce qui distingue les titres des Shorts étudiés (study/index.json)
"""
from __future__ import annotations

import json
import re
import statistics
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEYWORDS = ["fortnite", "og", "saison", "season", "chapitre", "chapter", "2017", "2018", "2019", "2020",
            "tilted", "thanos", "fusee", "rocket", "blitz", "top 1", "victoire", "nostalgie"]


def norm(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def title_warnings(t: str) -> list[str]:
    w, n = [], norm(t)
    if len(t) > 60:
        w.append(f"titre de {len(t)} caractères : viser ≤ 60 (coupé dans la recherche)")
    if "#" in t:
        w.append("hashtag dans le titre : le mettre dans la description")
    if "fortnite" not in n:
        w.append("le titre ne contient pas « Fortnite » : invisible pour la recherche")
    if not re.search(r"20(1[7-9]|2\d)|saison|season|chapitre|chapter|\bog\b", n):
        w.append("ni année ni saison dans le titre : c'est ce que tapent les nostalgiques")
    letters = [c for c in t if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.6:
        w.append("titre presque tout en majuscules")
    if t.count("!") > 1:
        w.append("plusieurs points d'exclamation")
    return w


FEATURES = {
    "année (2017-2020)": lambda n: bool(re.search(r"20(1[7-9]|20)", n)),
    "« OG »": lambda n: bool(re.search(r"\bog\b", n)),
    "chapitre/saison": lambda n: bool(re.search(r"chapter|chapitre|season|saison", n)),
    "question (?)": lambda n: "?" in n,
    "« remember »/souvenir": lambda n: bool(re.search(r"remember|souvien|nostalg", n)),
    "« POV »": lambda n: "pov" in n,
    "chiffre": lambda n: bool(re.search(r"\d", n)),
    "emoji": lambda n: False,  # calculé sur le titre brut
    "≤ 40 caractères": lambda n: len(n) <= 40,
}


def study() -> str:
    path = ROOT / "study" / "index.json"
    if not path.exists():
        return "Pas de données : lancer d'abord `python pc/study.py` sur le PC."
    metas = [m for m in json.loads(path.read_text("utf-8")) if m.get("views_per_day") and m.get("title")]
    if len(metas) < 8:
        return f"Seulement {len(metas)} Shorts avec vues/jour : trop peu pour comparer."
    lines = [f"# Titres des {len(metas)} Shorts étudiés", "",
             "Médiane des vues/jour avec et sans chaque caractéristique (corrélation, pas causalité).", "",
             "| Caractéristique | avec (n) | sans (n) | rapport |", "|---|---|---|---|"]
    for name, fn in FEATURES.items():
        has = []
        for m in metas:
            t = m["title"]
            ok = any(ord(c) > 0x2FFF for c in t) if name == "emoji" else fn(norm(t))
            has.append(ok)
        a = [m["views_per_day"] for m, h in zip(metas, has) if h]
        b = [m["views_per_day"] for m, h in zip(metas, has) if not h]
        if len(a) < 3 or len(b) < 3:
            continue
        ma, mb = statistics.median(a), statistics.median(b)
        lines.append(f"| {name} | {ma:,.0f} ({len(a)}) | {mb:,.0f} ({len(b)}) | ×{ma / max(mb, 1):.1f} |")
    lines += ["", "## Titres des 10 meilleurs (vues/jour)", ""]
    for m in sorted(metas, key=lambda m: -m["views_per_day"])[:10]:
        lines.append(f"- {m['views_per_day']:,} /jour : « {m['title']} »")
    return "\n".join(lines) + "\n"


def main() -> None:
    a = sys.argv[1:]
    if a[:1] == ["check"]:
        t = " ".join(a[1:])
        ws = title_warnings(t)
        print("ok" if not ws else "\n".join("! " + w for w in ws))
    elif a[:1] == ["study"]:
        text = study()
        (ROOT / "docs" / "TITRES_ETUDE.md").write_text(text, "utf-8")
        print(text)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
