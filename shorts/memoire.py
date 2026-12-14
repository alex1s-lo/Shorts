"""La mémoire à long terme de l'agent qui scrolle : tout ce qu'il a vu, semaine après semaine.

Chaque veille (pc/scroll.py) écrit un rapport daté dans data/veille/. Seul, un rapport dit « ce qui marche
cette semaine ». Ce module les cumule tous pour dire ce qui dure :
- chaque Short vu : première et dernière fois vu, combien de fois, ses vues à chaque passage, donc sa
  **vitesse réelle** (vues gagnées par jour entre deux veilles) : un Short qui accélère encore = format vivant ;
- les **sons** : nombre de semaines où on les voit, vues cumulées des Shorts qui les utilisent, en hausse ou non ;
- les **mots des titres** qui reviennent plus souvent chez les Shorts qui explosent (≥ 3 fois la médiane de
  leur chaîne) que chez les autres : un code qui se confirme de semaine en semaine ;
- les **durées** des Shorts qui explosent comparées aux autres.

python -m shorts.memoire        -> data/memoire.json + docs/MEMOIRE.md (pc/cycle.py le lance après la veille)
Rien n'est oublié : tout est dans git (data/veille/ et data/memoire.json), pas dans la tête d'un agent.
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
VEILLE = ROOT / "data" / "veille"
OUT_JSON = ROOT / "data" / "memoire.json"
OUT_MD = ROOT / "docs" / "MEMOIRE.md"
STOP = set("the a an of in to and is it i my you your for on this that with was were be are me at from "
           "but not no so if do did when what how all just like get got by or as up out we our us his her "
           "shorts short fortnite fyp viral".split())
# Notre niche : la nostalgie (OG, ancien vs nouveau, adieux, saisons d'avant). Mémoire du 15/12 : « vs » et « old »
# sont les mots les plus sur-représentés chez les Shorts qui explosent. Les customs, trailers et lives = pas pour nous.
NOSTALGIA = re.compile(r"\bog\b|\bold\b|nostalg|201[789]|chapter ?1\b|season ?(?:[1-9]|x)\b|remember|throwback|"
                       r"\bmiss\b|back in|\bvs\.?\b|then and now|used to|goodbye|fallen|vaulted|\brip\b|\bera\b|"
                       r"hit different|memories|classic", re.I)
NOT_NOSTALGIA = re.compile(r"chapter ?[2-9]\d?\b.*season|infinite|official|trailer|live event|battle pass", re.I)


def is_nostalgia(title: str) -> bool:
    """Titre de la niche nostalgie (OG, ancien vs nouveau, adieux) ; pas l'actu de la saison en cours."""
    return bool(NOSTALGIA.search(title or "")) and not NOT_NOSTALGIA.search(title or "")


SOUND_VARIANTS = re.compile(r"\b(super slowed|slowed|sped up|speed up|edit|remix|reverb|version|audio|tiktok)\b")


def reports(folder: Path = VEILLE) -> list[dict]:
    out = []
    for p in sorted(folder.glob("*.json")):
        if "_" in p.stem:  # essais rapides : pas représentatifs
            continue
        try:
            d = json.loads(p.read_text("utf-8"))
        except (ValueError, OSError):
            continue
        d.setdefault("date", p.stem)
        out.append(d)
    return out


def sound_key(s: str) -> str | None:
    """Regroupe les variantes d'un même son (« slowed », « edit »…) ; ignore les simples liens."""
    s = re.sub(r"https?://\S+", "", s or "").strip(" -|").lower()
    if len(s) < 4:
        return None
    s = SOUND_VARIANTS.sub("", s)
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s,']", " ", s)).strip() or None


def words(title: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9']+", (title or "").lower()) if w not in STOP and len(w) > 1}


def build(reps: list[dict]) -> dict:
    seen: dict[str, dict] = {}
    sound_weeks: dict[str, set] = defaultdict(set)
    sound_views: Counter = Counter()
    for r in reps:
        day = r["date"][:10]
        for it in r.get("items", []):
            key = it.get("id") or it.get("url")
            if not key:
                continue
            m = seen.setdefault(key, {"id": key, "url": it.get("url"), "title": it.get("title"),
                                      "channel": it.get("channel"), "duration": it.get("duration"),
                                      "followers": it.get("followers"), "sightings": []})
            if not m["sightings"] or m["sightings"][-1]["date"] != day:
                m["sightings"].append({"date": day, "views": it.get("views"), "outlier": it.get("outlier")})
            sk = sound_key(it.get("sound") or "")
            if sk:
                sound_weeks[sk].add(day)
                sound_views[sk] += it.get("views") or 0
    for m in seen.values():
        s = [x for x in m["sightings"] if x.get("views") is not None]
        m["times_seen"] = len(m["sightings"])
        m["outlier"] = max((x.get("outlier") or 0) for x in m["sightings"])
        m["speed"] = None
        if len(s) >= 2:
            days = (date.fromisoformat(s[-1]["date"]) - date.fromisoformat(s[0]["date"])).days
            if days > 0:
                m["speed"] = round((s[-1]["views"] - s[0]["views"]) / days)
    items = list(seen.values())
    top = [m for m in items if (m["outlier"] or 0) >= 3]
    rest = [m for m in items if (m["outlier"] or 0) < 3]

    def share(group: list[dict]) -> Counter:
        c = Counter()
        for m in group:
            c.update(words(m["title"]))
        return c

    codes = []
    if top and rest:
        ct, cr = share(top), share(rest)
        for w, n in ct.items():
            if n >= 3:
                lift = (n / len(top)) / ((cr[w] + 1) / (len(rest) + 1))
                if lift >= 1.5:
                    codes.append({"word": w, "top": n, "top_share": round(n / len(top), 2),
                                  "rest_share": round(cr[w] / len(rest), 2), "lift": round(lift, 1)})
        codes.sort(key=lambda x: -x["lift"])
    dur = {g: (median([m["duration"] for m in grp if m.get("duration")]) if any(m.get("duration") for m in grp)
               else None) for g, grp in (("top", top), ("rest", rest))}
    last = reps[-1]["date"][:10] if reps else None
    sounds = sorted(({"sound": k, "weeks": len(v), "views": sound_views[k], "last_seen": max(v),
                      "still_here": max(v) == last} for k, v in sound_weeks.items()),
                    key=lambda x: (-x["weeks"], -x["views"]))
    niche = sorted((m for m in items if is_nostalgia(m.get("title")) and (m["outlier"] or 0) >= 3
                    and re.search(r"fortnite|fortnight", m.get("title") or "", re.I)
                    and not (m.get("channel") or "").endswith("- Topic")),
                   key=lambda m: -(m["outlier"] or 0))[:20]
    rising = sorted((m for m in items if m.get("speed")), key=lambda m: -m["speed"])[:15]
    return {"generated": date.today().isoformat(), "reports": [r["date"][:10] for r in reps],
            "n_seen": len(items), "n_top": len(top), "codes": codes[:25], "durations": dur,
            "sounds": sounds[:30], "rising": rising, "niche": niche,
            "items": sorted(items, key=lambda m: -(m["outlier"] or 0))}


def markdown(mem: dict) -> str:
    L = ["# Mémoire de l'agent qui scrolle (cumul de toutes les veilles)", "",
         f"Généré le {mem['generated']} par `python -m shorts.memoire`, à partir de {len(mem['reports'])} veille(s) "
         f"({', '.join(mem['reports']) or 'aucune'}). **{mem['n_seen']} Shorts vus**, dont {mem['n_top']} qui "
         "explosent (au moins 3 fois la médiane de leur chaîne).", "",
         "Plus il y a de semaines, plus ces chiffres sont fiables : un code vu une seule semaine peut être un hasard ; "
         "vu 4 semaines de suite, c'est un vrai code. **Nos propres chiffres (docs/BILAN.md) priment toujours.**", ""]
    if len(mem["reports"]) < 3:
        L += [f"> Seulement {len(mem['reports'])} veille(s) : tendances encore fragiles.", ""]
    L += ["## Mots de titre plus fréquents chez les Shorts qui explosent", "",
          "| Mot | Shorts qui explosent | Part chez eux | Part chez les autres | Écart |", "|---|---|---|---|---|"]
    L += [f"| {c['word']} | {c['top']} | {c['top_share']:.0%} | {c['rest_share']:.0%} | x{c['lift']} |"
          for c in mem["codes"]] or ["| (pas encore assez de données) | | | | |"]
    d = mem["durations"]
    L += ["", f"Durée médiane : {d.get('top') or '?'} s chez ceux qui explosent, {d.get('rest') or '?'} s chez les autres.",
          "", "## Sons (variantes regroupées)", "", "| Son | Semaines vu | Vues cumulées | Encore là cette semaine ? |",
          "|---|---|---|---|"]
    L += [f"| {s['sound'][:60]} | {s['weeks']} | {s['views']:,} | {'oui' if s['still_here'] else 'non'} |".replace(",", " ")
          for s in mem["sounds"][:20]] or ["| (aucun son relevé) | | | |"]
    L += ["", "## Notre niche : les Shorts nostalgie qui explosent (exemples à regarder dans study/)", "",
          "| Short | Chaîne | Vues | Écart à la chaîne |", "|---|---|---|---|"]
    L += [f"| [{(m['title'] or '')[:60]}]({m['url']}) | {m['channel']} | "
          f"{(m['sightings'][-1].get('views') or 0):,} | x{m['outlier'] or 0:g} |".replace(",", " ")
          for m in mem.get("niche", [])] or ["| (aucun pour l'instant) | | | |"]
    L += ["", "## Shorts qui accélèrent encore (vues gagnées par jour entre deux veilles)", "",
          "| Short | Chaîne | Vues/jour | Vu | Écart à la chaîne |", "|---|---|---|---|---|"]
    L += [f"| [{(m['title'] or '')[:50]}]({m['url']}) | {m['channel']} | {m['speed']:,} | {m['times_seen']} fois | "
          f"x{m['outlier'] or 0:g} |".replace(",", " ") for m in mem["rising"]] or \
         ["| (il faut au moins 2 veilles qui voient le même Short) | | | | |"]
    return "\n".join(L) + "\n"


def main() -> None:
    mem = build(reports())
    OUT_JSON.write_text(json.dumps(mem, ensure_ascii=False, indent=1) + "\n", "utf-8")
    OUT_MD.write_text(markdown(mem), "utf-8")
    print(f"Mémoire : {mem['n_seen']} Shorts vus sur {len(mem['reports'])} veille(s) -> {OUT_MD}")


if __name__ == "__main__":
    main()
