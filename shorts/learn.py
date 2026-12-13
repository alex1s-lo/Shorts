"""Apprendre de nos chiffres : quels formats, hooks, looks marchent chez NOUS.

Données : data/results.csv, une ligne par Short et par plateforme, colonnes :
  short,platform,published,views_48h,views_7d,viewed_pct,avg_view_pct,likes,comments,subs
  (viewed_pct = « Viewed vs swiped away » de YouTube Studio ; avg_view_pct = durée moyenne regardée en %)
Les cases vides sont permises. Les caractéristiques (série, hook, look, durée, voix) sont lues dans briefs/.

python -m shorts.learn                     -> docs/BILAN.md
python -m shorts.learn add <short> <platform> views_48h=1200 viewed_pct=71 ...
"""
from __future__ import annotations

import csv
import statistics
import sys
from pathlib import Path

from shorts import brief as briefs

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "data" / "results.csv"
FIELDS = ["short", "platform", "published", "views_48h", "views_7d", "viewed_pct", "avg_view_pct",
          "likes", "comments", "subs"]
METRICS = ["views_48h", "views_7d", "viewed_pct", "avg_view_pct"]


def load(path: Path = RESULTS) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in FIELDS[3:]:
            r[k] = float(r[k]) if r.get(k) not in (None, "") else None
    return rows


def add(short: str, platform: str, values: dict, path: Path = RESULTS) -> None:
    rows = load(path)
    row = next((r for r in rows if r["short"] == short and r["platform"] == platform), None)
    if row is None:
        row = {k: None for k in FIELDS} | {"short": short, "platform": platform}
        rows.append(row)
    row.update(values)
    path.parent.mkdir(exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r[k]) for k in FIELDS})


def med_of(rows: list[dict], m: str) -> float | None:
    vals = [r[m] for r in rows if r[m] is not None]
    return statistics.median(vals) if vals else None


def fmt(v: float | None) -> str:
    return "—" if v is None else f"{v:g}"


def features(b: dict) -> dict:
    t = b.get("_total", 0)
    return {"series": b.get("series") or "?", "hook_type": b.get("hook_type") or "?", "look": b.get("look"),
            "voix": "oui" if (b.get("voiceover") or {}).get("file") else "non",
            "durée": "<20 s" if t < 20 else "20-35 s" if t <= 35 else ">35 s",
            "sous-titres": "oui" if b.get("captions") else "non"}


def report(rows: list[dict], bs: dict[str, dict], platform: str = "youtube") -> str:
    rows = [r for r in rows if r["platform"] == platform and r["short"] in bs]
    out = [f"# Bilan ({platform})", "", f"{len(rows)} Shorts mesurés. Médianes ; entre parenthèses le nombre de Shorts.",
           "**Moins de 3 Shorts dans un groupe = pas de conclusion.**", ""]
    if not rows:
        return "\n".join(out + ["Pas encore de données : remplir data/results.csv (`python -m shorts.learn add …`)."]) + "\n"
    base = {m: med_of(rows, m) for m in METRICS}
    out += ["Médiane de la chaîne : " + ", ".join(f"{m} = {fmt(base[m])}" for m in METRICS), ""]
    for feat in ["series", "hook_type", "look", "voix", "durée", "sous-titres"]:
        groups: dict[str, list[dict]] = {}
        for r in rows:
            groups.setdefault(features(bs[r["short"]])[feat], []).append(r)
        if len(groups) < 2:
            continue
        out += [f"## Par {feat}", "", "| Valeur | n | " + " | ".join(METRICS) + " | Verdict |",
                "|---|---|" + "---|" * len(METRICS) + "---|"]
        for val, rs in sorted(groups.items(), key=lambda kv: -statistics.median(
                [r["views_48h"] or 0 for r in kv[1]])):
            med = {m: med_of(rs, m) for m in METRICS}
            better = sum(med[m] is not None and base[m] is not None and med[m] > base[m]
                         for m in ("views_48h", "viewed_pct"))
            verdict = ("trop tôt" if len(rs) < 3 else "à doubler" if better == 2 else
                       "à arrêter/retravailler" if better == 0 else "mitigé")
            out.append(f"| {val} | {len(rs)} | " + " | ".join(fmt(med[m]) for m in METRICS) + f" | {verdict} |")
        out.append("")
    top = sorted(rows, key=lambda r: -(r["views_48h"] or 0))
    out += ["## Les 5 meilleurs et les 5 moins bons (vues à 48 h)", ""]
    for label_, rs in (("Meilleurs", top[:5]), ("Moins bons", top[-5:][::-1])):
        out.append(f"**{label_}**")
        for r in rs:
            b = bs[r["short"]]
            hook = next((t["text"] for t in b["texts"] if t.get("style") == "hook"), "")
            out.append(f"- `{r['short']}` ({b.get('series')}) {fmt(r['views_48h'])} vues, viewed {r['viewed_pct']} % : « {hook} »")
        out.append("")
    outlier = [r for r in rows if base["views_48h"] and r["views_48h"] and (r["views_48h"] or 0) > 3 * base["views_48h"]]
    if outlier:
        out += ["## À étudier (plus de 3× la médiane)", ""] + [f"- `{r['short']}` : faire 3 variantes" for r in outlier]
    return "\n".join(out) + "\n"


def main() -> None:
    a = sys.argv[1:]
    if a[:1] == ["add"]:
        vals = dict(kv.split("=", 1) for kv in a[3:])
        add(a[1], a[2], vals)
        print("ajouté :", a[1], a[2], vals)
        return
    bs = {b["short"]: b for b in briefs.all_briefs()}
    rows = load()
    text = "\n".join(report(rows, bs, p) for p in sorted({r["platform"] for r in rows} or {"youtube"}))
    (ROOT / "docs" / "BILAN.md").write_text(text, "utf-8")
    print(text)


if __name__ == "__main__":
    main()
