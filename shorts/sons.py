"""La bibliothèque de TOUS les sons repérés (libres ou protégés), qui grandit à chaque veille.

Sources, fusionnées par son (variantes « slowed », « edit », « sped up » regroupées) :
- data/sons_manuels.json : les sons repérés à la main (étude des 48 Shorts) avec leur ambiance ;
- data/veille/*.json : le son de chaque Short mesuré par l'agent qui scrolle, chaque semaine ;
- study/*/meta.json : le son des Shorts étudiés en détail ;
- data/sons_noms.json : les sons connus seulement par un lien, dont le PC a retrouvé le titre (pc/sons.py).

Pour chaque son : nombre de Shorts, vues cumulées, semaines où on le voit, part de Shorts nostalgie qui l'utilisent,
s'il monte, des exemples, son ambiance, et son statut : « libre » (dans data/musique.json : peut aller dans le
fichier) ou « protégé » (on le note quand même : il s'ajoute dans l'appli au moment de publier, en 20 s).

python -m shorts.sons  ->  data/sons.json + docs/SONS.md (pc/cycle.py le lance après chaque veille)
recommend(mood)        ->  le meilleur son protégé du moment pour un Short (package.py l'écrit en bonus)
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

from shorts.memoire import NOSTALGIA, reports, sound_key

ROOT = Path(__file__).resolve().parent.parent
MANUAL = ROOT / "data" / "sons_manuels.json"
NAMES = ROOT / "data" / "sons_noms.json"
FREE = ROOT / "data" / "musique.json"
STUDY = ROOT / "study"
OUT_JSON = ROOT / "data" / "sons.json"
OUT_MD = ROOT / "docs" / "SONS.md"
URL = re.compile(r"https?://\S+")
MOOD_WORDS = {"nostalgie": r"memor|nostalg|miss|goodbye|old|remember|sad|piano|moon|again|lofi|slowed",
              "epique": r"godzilla|never back down|epic|phonk|funk|power|war|fight",
              "fun": r"party|ppap|meme|dance|bop|friday|griddy",
              "tension": r"tension|set it off|dark|horror",
              "chill": r"chill|lofi|coffee|aglow|swing"}


def _json(p: Path, default):
    try:
        return json.loads(p.read_text("utf-8")) if p.exists() else default
    except ValueError:
        return default


def display(raw: str, names: dict) -> str | None:
    """Nom lisible : le texte du son, sinon le titre retrouvé pour un simple lien."""
    txt = URL.sub("", raw or "").strip(" -|")
    if len(txt) >= 4:
        return txt
    m = URL.search(raw or "")
    return names.get(m.group(0)) if m else None


def guess_moods(name: str) -> list[str]:
    low = name.lower()
    return [m for m, rx in MOOD_WORDS.items() if re.search(rx, low)] or ["?"]


def build(reps: list[dict] | None = None, study_metas: list[dict] | None = None,
          manual: list[dict] | None = None, names: dict | None = None, free: list[dict] | None = None) -> dict:
    reps = reports() if reps is None else reps
    if study_metas is None:
        study_metas = [m for m in (_json(p, None) for p in STUDY.glob("*/meta.json")) if m] if STUDY.exists() else []
    manual = _json(MANUAL, {}).get("sons", []) if manual is None else manual
    names = _json(NAMES, {}) if names is None else names
    free_c = _json(FREE, {}) if free is None else {"tracks": free}
    free_titles = {sound_key(t["title"]) for t in (free_c.get("tracks", []) if isinstance(free_c, dict) else free_c)}

    lib: dict[str, dict] = {}
    alias: dict[str, str] = {}
    for m in manual:
        k = sound_key(m["name"])
        lib[k] = {"key": k, "name": m["name"], "moods": m.get("moods", []), "use": m.get("use", ""),
                  "examples": list(m.get("examples", [])), "shorts": set(), "views": 0, "weeks": set(),
                  "nostalgia": 0, "sources": {"manuel"}}
        for a in m.get("aliases", []):
            alias[sound_key(a) or a] = k

    def entry(raw: str) -> dict | None:
        name = display(raw, names)
        k = sound_key(name or "")
        if not k:
            return None
        k = alias.get(k, k)
        if k not in lib:  # un alias manuel peut être contenu dans le nom vu (« … house of memories funk … »)
            hit = next((v for a, v in alias.items() if a and len(a) >= 8 and a in k), None)
            k = hit or k
        return lib.setdefault(k, {"key": k, "name": name, "moods": [], "use": "", "examples": [], "shorts": set(),
                                  "views": 0, "weeks": set(), "nostalgia": 0, "sources": set()})

    def add(e: dict, it: dict, week: str | None, source: str) -> None:
        sid = it.get("id") or it.get("url")
        if sid in e["shorts"]:
            if week:
                e["weeks"].add(week)
            return
        e["shorts"].add(sid)
        e["views"] += it.get("views") or 0
        e["sources"].add(source)
        if week:
            e["weeks"].add(week)
        if NOSTALGIA.search(it.get("title") or ""):
            e["nostalgia"] += 1
        if it.get("url") and len(e["examples"]) < 6:
            e["examples"].append({"url": it["url"], "views": it.get("views"), "title": (it.get("title") or "")[:70]})

    for r in reps:
        week = r["date"][:10]
        for it in r.get("items", []):
            e = entry(it.get("sound") or "")
            if e:
                add(e, it, week, "veille")
    for m in study_metas:
        raw = " - ".join(x for x in (m.get("track"), m.get("artist")) if x) or m.get("sound_in_description") or ""
        e = entry(raw)
        if e:
            add(e, m, None, "étude")

    last = reps[-1]["date"][:10] if reps else None
    prev = reps[-2]["date"][:10] if len(reps) > 1 else None
    out = []
    for e in lib.values():
        n = len(e["shorts"])
        weeks = sorted(e["weeks"])
        e.update({"n_shorts": n, "weeks": weeks, "n_weeks": len(weeks), "sources": sorted(e["sources"]),
                  "nostalgia_share": round(e["nostalgia"] / n, 2) if n else None,
                  "status": "libre" if e["key"] in free_titles else "protégé",
                  "moods": e["moods"] or guess_moods(e["name"] or ""),
                  "this_week": bool(last and last in weeks),
                  "trend": ("nouveau" if weeks == [last] and prev else "monte" if last in weeks and prev in weeks
                            else "là" if last in weeks else "plus vu" if weeks else "-")})
        if not n and e["examples"]:  # son repéré à la main : compter ses exemples connus
            e["n_shorts"] = len(e["examples"])
            e["views"] = sum(x.get("views") or 0 for x in e["examples"])
        e.pop("shorts")
        e.pop("nostalgia")
        e["score"] = round((e["views"] or 0) ** 0.5 / 100 * (1 + e["n_weeks"]) * (1 + (e["nostalgia_share"] or 0))
                           * (1.5 if e["this_week"] else 1) + (5 if "manuel" in e["sources"] else 0), 1)
        out.append(e)
    out.sort(key=lambda e: -e["score"])
    unresolved = sorted({URL.search(it.get("sound") or "").group(0) for r in reps for it in r.get("items", [])
                         if it.get("sound") and URL.search(it["sound"]) and not display(it["sound"], names)})
    return {"generated": date.today().isoformat(), "n": len(out), "sounds": out, "unresolved": unresolved}


def recommend(mood: str | None = None, lib: dict | None = None) -> dict | None:
    """Le meilleur son protégé du moment pour une ambiance (bonus à ajouter dans l'appli)."""
    lib = lib or _json(OUT_JSON, {})
    cands = [s for s in lib.get("sounds", []) if s["status"] == "protégé" and (not mood or mood in s["moods"])]
    fresh = [s for s in cands if s.get("this_week")] or cands
    return fresh[0] if fresh else None


def markdown(lib: dict) -> str:
    L = ["# Bibliothèque des sons (tous, libres ou protégés)", "",
         f"Générée le {lib['generated']} par `python -m shorts.sons` : {lib['n']} sons. Elle grandit à chaque veille.",
         "", "- **protégé** : interdit dans le fichier (Content ID) ; à ajouter **dans l'appli** au moment de publier "
         "(bouton « Ajouter un son », 20 s). `package.py` propose le meilleur du moment pour chaque Short.",
         "- **libre** : dans `data/musique.json`, déjà intégré au fichier par le rendu.",
         "- Score : vues cumulées, semaines où on le voit, part de Shorts nostalgie qui l'utilisent, présent cette semaine.",
         "", "| Son | Ambiance | Statut | Shorts | Vues cumulées | Semaines | Nostalgie | Tendance | Exemple |",
         "|---|---|---|---|---|---|---|---|---|"]
    for s in lib["sounds"][:60]:
        ex = s["examples"][0]["url"] if s["examples"] else ""
        ns = f"{s['nostalgia_share']:.0%}" if s["nostalgia_share"] is not None else "-"
        views = f"{s['views']:,}".replace(",", " ")
        link = f"[lien]({ex})" if ex else ""
        L.append(f"| {s['name'][:55]} | {', '.join(s['moods'])} | {s['status']} | {s['n_shorts']} | "
                 f"{views} | {s['n_weeks']} | {ns} | {s['trend']} | {link} |")
    if lib["unresolved"]:
        L += ["", f"{len(lib['unresolved'])} son(s) connus seulement par un lien : `python pc/sons.py` (PC) retrouve leur titre."]
    return "\n".join(L) + "\n"


def main() -> None:
    lib = build()
    OUT_JSON.write_text(json.dumps(lib, ensure_ascii=False, indent=1) + "\n", "utf-8")
    OUT_MD.write_text(markdown(lib), "utf-8")
    print(f"Sons : {lib['n']} -> {OUT_MD} ({len(lib['unresolved'])} lien(s) à identifier)")


if __name__ == "__main__":
    main()
