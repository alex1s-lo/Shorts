"""Calendrier « il y a N ans » : quoi publier quand.

Les comptes nostalgie publient au bon jour : « il y a 8 ans aujourd'hui, la fusée décollait ».
Ce script liste, pour les jours à venir, les anniversaires de saisons, d'événements et de TES vidéos
(date de mise en ligne ou date estimée), plus les grandes dates à préparer.

python -m shorts.anniversaires                  60 prochains jours -> docs/CALENDRIER.md
python -m shorts.anniversaires --days 14 --date 2026-12-13
"""
from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path

from shorts import catalog
from shorts.seasons import EVENTS, SEASONS

ROOT = Path(__file__).resolve().parent.parent

# Grandes dates à préparer longtemps à l'avance.
MILESTONES = [
    (date(2027, 9, 26), "10 ans de Fortnite Battle Royale (sorti le 26 septembre 2017) : préparer une série spéciale"),
    (date(2027, 6, 30), "9 ans de la fusée"),
    (date(2027, 12, 1), "vers cette période : retour annoncé de Fortnite OG (« fin 2027 », date exacte inconnue)"),
]


def same_day(d: date, year: int) -> date | None:
    try:
        return d.replace(year=year)
    except ValueError:  # 29 février
        return None


def upcoming(start: date, days: int) -> list[tuple[date, str, str]]:
    end = start + timedelta(days=days)
    out: list[tuple[date, str, str]] = []

    def add(orig: date, kind: str, text: str) -> None:
        for y in (start.year, start.year + 1):
            d = same_day(orig, y)
            if d and start <= d <= end and d.year > orig.year:
                out.append((d, kind, f"il y a {d.year - orig.year} ans : {text}"))

    for code, name, s, e, cues in SEASONS:
        add(s, "saison", f"début de {name} ({', '.join(cues[:2])})")
    for d, name, ok in EVENTS:
        add(d, "événement", name + ("" if ok else " (date à vérifier)"))
    for v in catalog.load():
        when = v.get("upload_date") or v.get("played_date_guess")
        if when:
            add(date.fromisoformat(when), "ta vidéo", f"« {v.get('title')} » ({v['id']})")
    for d, text in MILESTONES:
        if start <= d <= end:
            out.append((d, "à préparer", text))
    return sorted(out)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", type=date.fromisoformat, default=date.today())
    p.add_argument("--days", type=int, default=60)
    a = p.parse_args()
    items = upcoming(a.date, a.days)
    lines = [f"# Calendrier des anniversaires ({a.date.isoformat()} + {a.days} jours)", "",
             "Généré par `python -m shorts.anniversaires`. Publier le jour même, ou la veille au soir.", "",
             "| Date | Type | Quoi |", "|---|---|---|"]
    lines += [f"| {d.isoformat()} | {k} | {t} |" for d, k, t in items]
    lines += ["", "## Grandes dates", ""] + [f"- **{d.isoformat()}** : {t}" for d, t in MILESTONES]
    text = "\n".join(lines) + "\n"
    (ROOT / "docs" / "CALENDRIER.md").write_text(text, "utf-8")
    print(text)


if __name__ == "__main__":
    main()
