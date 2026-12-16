"""La boucle d'apprentissage : chaque Short publié est un essai, ses chiffres sont la récompense, et la
politique dit quoi refaire, quoi tester et quoi abandonner (un « bandit » de type Thompson sampling,
la forme la plus simple et la plus robuste d'apprentissage par renforcement pour ce problème).

1. Récompense d'un Short (par plateforme, puis moyenne) :
   r = ln(vues à 48 h / vues habituelles de la chaîne)       (vues habituelles = médiane des 10 Shorts précédents)
     + (viewed_pct - médiane) / 20                            (« Viewed vs swiped away », si relevé)
     + (avg_view_pct - médiane) / 50                          (durée moyenne regardée, si relevée)
     + 0,3 × ln(commentaires pour 1000 vues / médiane)        (les souvenirs en commentaire = le moteur)
   r = 0 : un Short dans la moyenne de la chaîne ; r = +0,7 : deux fois plus de vues ; r = -0,7 : deux fois moins.
   Comparer à la chaîne d'il y a 10 Shorts (et pas à zéro) neutralise la croissance de la chaîne.
2. Chaque Short est décrit par ses « choix » (série, type de hook, format, durée, narration, fin, son calé,
   look, jour, créneau). Pour chaque choix, on estime la récompense moyenne et son incertitude
   (moyenne bayésienne : un a priori prudent tiré de docs/ETUDE.md, qui s'efface quand nos chiffres arrivent).
3. Décision par choix : P(meilleur) = probabilité que ce soit la meilleure option de sa dimension.
   - moins de 3 essais : « explorer » (on ne sait pas encore) ;
   - P(meilleur) > 60 % et 3 essais ou plus : « exploiter » (en faire la majorité) ;
   - P(meilleur) < 5 % et 5 essais ou plus : « abandonner » ;
   - sinon « continuer ».
4. Recettes de la semaine : pour chaque Short à préparer, on tire une valeur au hasard dans la croyance de
   chaque option et on prend la meilleure (Thompson) : ce qui marche revient souvent, ce qui est incertain
   est encore essayé de temps en temps, ce qui rate disparaît tout seul. Pas de réglage à la main.

python -m shorts.policy            -> docs/POLITIQUE.md + data/politique.json (7 recettes pour la semaine)
python -m shorts.policy --n 14     -> 14 recettes
"""
from __future__ import annotations

import json
import math
import random
import statistics
import sys
from datetime import date
from pathlib import Path

from shorts import brief as briefs
from shorts import learn

ROOT = Path(__file__).resolve().parent.parent
OUT_MD = ROOT / "docs" / "POLITIQUE.md"
OUT_JSON = ROOT / "data" / "politique.json"
PUBLISHED = ROOT / "data" / "published.csv"

# Les options possibles de chaque dimension (une option jamais essayée sera explorée).
ARMS: dict[str, list[str]] = {
    "series": ["souvenir", "devine", "disparu", "premier", "moment", "journee", "classement", "tendance"],
    "hook": ["date+lieu", "question", "chiffre", "défi", "pov", "réaction", "situation", "adieu", "aucun"],
    "format": ["clip", "montage", "versus"],
    "durée": ["<15 s", "15-25 s", "25-40 s", ">40 s"],
    "narration": ["oui", "non"],
    "fin": ["question", "boucle", "sèche"],
    "son calé": ["oui", "non"],
    "look": ["clean", "vhs"],
    # Ambiance de la musique intégrée (shorts/musique.py) : on apprend laquelle fait le plus de vues chez nous.
    "musique": ["nostalgie", "epique", "fun", "tension", "chill", "aucune"],
    # Idée lancée par l'utilisateur (docs/BOITE_A_IDEES.md, brief `idee`) ou trouvée par l'agent.
    "idée": ["utilisateur", "agent"],
    "jour": ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"],
    # Heure de Paris (celle du PC) ; le public est anglophone : nuit = soirée aux États-Unis (côte est),
    # après-midi = midi aux États-Unis, soir = soirée au Royaume-Uni / après-midi aux États-Unis.
    "créneau": ["nuit", "matin", "après-midi", "soir"],
}
# Dimensions choisies au montage (les recettes) ; jour et créneau se choisissent à la publication.
RECIPE_DIMS = ["series", "hook", "format", "durée", "narration", "fin", "son calé", "look", "musique"]
# A priori tirés de l'étude des 48 Shorts (docs/ETUDE.md) : petits, ils s'effacent après quelques essais.
PRIORS: dict[tuple[str, str], float] = {
    ("narration", "oui"): 0.15,      # texte mot à mot = la voix qu'on n'a pas (code 4)
    ("format", "montage"): 0.1,      # montage OG sur son (code 7)
    ("son calé", "oui"): 0.1,
    ("fin", "boucle"): 0.1,          # code 6
    ("hook", "aucun"): -0.1,         # sauf clip exceptionnel (code 9)
    ("durée", ">40 s"): -0.1,        # seulement si chaque seconde porte
    ("format", "versus"): 0.1,       # OLD vs NEW : 3 pépites sur 3 de la veille, « vs » x10,7 (ETUDE section 7)
}
PRIOR_STRENGTH = 2.0     # l'a priori vaut 2 Shorts
DEFAULT_SIGMA = 0.7      # dispersion d'une récompense (un Short peut faire x2 ou /2 sans raison)
PLATFORM_WEIGHT = {"youtube": 1.0, "tiktok": 1.0, "instagram": 0.5}
DAYS = ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"]


def hook_category(b: dict) -> str:
    """Le type de hook à partir de `hook_type` (texte libre) ou du texte du hook."""
    h = (b.get("hook_type") or "").lower()
    text = next((t["text"] for t in b.get("texts", []) if t.get("style") == "hook"), "")
    if not text and not h:
        return "aucun"
    for cat, keys in (("adieu", ["adieu", "goodbye"]), ("question", ["question", "devine", "guess", "?"]),
                      ("pov", ["pov"]), ("défi", ["défi", "defi", "only og", "challenge"]),
                      ("réaction", ["réaction", "reaction", "wait"]), ("situation", ["situation", "when you"]),
                      ("chiffre", ["chiffre", "nombre", "kills"]),
                      ("date+lieu", ["date", "lieu", "époque", "epoque", "year", "season", "201"])):
        if any(k in h for k in keys) or any(k in text.lower() for k in keys if len(k) > 3 or k == "?"):
            return cat
    return "situation"


def features(b: dict, published: dict | None = None) -> dict[str, str]:
    t = b.get("_total") or 0
    ids = {s.get("id") for s in b.get("segments", [])}
    texts = b.get("texts", [])
    f = {
        "series": b.get("series") or "autre",
        "hook": hook_category(b),
        "format": "versus" if b.get("layout") == "versus" else "montage" if len(ids) > 1 or len(b.get("segments", [])) >= 5 else "clip",
        "durée": "<15 s" if t < 15 else "15-25 s" if t < 25 else "25-40 s" if t <= 40 else ">40 s",
        "narration": "oui" if b.get("narration") else "non",
        "fin": b.get("ending") or ("question" if any(x.get("style") == "question" for x in texts)
                                   or b.get("end_question") else "sèche"),
        "son calé": "oui" if b.get("beat") else "non",
        "look": b.get("look") or "clean",
        "idée": "utilisateur" if b.get("idee") else "agent",
        "musique": (b.get("music") or {}).get("mood") or ("aucune" if not b.get("music") else "nostalgie"),
    }
    if published and published.get("published"):
        try:
            f["jour"] = DAYS[date.fromisoformat(published["published"][:10]).weekday()]
        except ValueError:
            pass
        h = published.get("hour")
        if h not in (None, ""):
            h = int(h)
            f["créneau"] = "nuit" if h < 6 else "matin" if h < 14 else "après-midi" if h < 19 else "soir"
    return f


def _median(vals: list[float]) -> float | None:
    vals = [v for v in vals if v is not None]
    return statistics.median(vals) if vals else None


def rewards(rows: list[dict]) -> dict[str, float]:
    """Récompense de chaque Short (moyenne pondérée sur les plateformes où il a des vues à 48 h)."""
    per: dict[str, list[tuple[float, float]]] = {}
    for plat in {r["platform"] for r in rows}:
        rs = sorted((r for r in rows if r["platform"] == plat and r.get("views_48h") is not None),
                    key=lambda r: (r.get("published") or "", r["short"]))
        for i, r in enumerate(rs):
            prev = rs[max(0, i - 10):i]
            ref = prev if len(prev) >= 3 else rs  # au début : toute la chaîne
            base = _median([x["views_48h"] for x in ref]) or 1
            v = r["views_48h"]
            score = math.log((v + 10) / (base + 10))
            for m, div in (("viewed_pct", 20), ("avg_view_pct", 50)):
                med = _median([x.get(m) for x in ref])
                if r.get(m) is not None and med is not None:
                    score += (r[m] - med) / div
            if r.get("comments") is not None and v:
                cpk = [x["comments"] / x["views_48h"] * 1000 for x in ref
                       if x.get("comments") is not None and x.get("views_48h")]
                med = _median(cpk)
                if med is not None:
                    score += 0.3 * math.log((r["comments"] / v * 1000 + 0.5) / (med + 0.5))
            per.setdefault(r["short"], []).append((score, PLATFORM_WEIGHT.get(plat, 1.0)))
    return {s: sum(a * w for a, w in v) / sum(w for _, w in v) for s, v in per.items()}


def beliefs(obs: list[tuple[dict, float]]) -> dict[str, dict[str, dict]]:
    """Pour chaque dimension et option : n, moyenne a posteriori, écart-type a posteriori."""
    rs = [r for _, r in obs]
    sigma = max(0.3, statistics.pstdev(rs)) if len(rs) >= 5 else DEFAULT_SIGMA
    out: dict[str, dict[str, dict]] = {}
    for dim, arms in ARMS.items():
        seen = {f.get(dim) for f, _ in obs} - {None}
        out[dim] = {}
        for arm in arms + sorted(seen - set(arms)):
            vals = [r for f, r in obs if f.get(dim) == arm]
            m0 = PRIORS.get((dim, arm), 0.0)
            k = PRIOR_STRENGTH + len(vals)
            out[dim][arm] = {"n": len(vals), "mean": round((PRIOR_STRENGTH * m0 + sum(vals)) / k, 3),
                             "sd": round(sigma / math.sqrt(k), 3)}
    return out


def prob_best(arms: dict[str, dict], draws: int = 4000, rng: random.Random | None = None) -> dict[str, float]:
    rng = rng or random.Random(0)
    wins = dict.fromkeys(arms, 0)
    for _ in range(draws):
        best = max(arms, key=lambda a: rng.gauss(arms[a]["mean"], arms[a]["sd"]))
        wins[best] += 1
    return {a: round(w / draws, 3) for a, w in wins.items()}


def decision(n: int, p: float) -> str:
    if n < 3:
        return "explorer"
    if p > 0.6:
        return "exploiter"
    if p < 0.05 and n >= 5:
        return "abandonner"
    return "continuer"


JOKER_SHARE = 0.15  # part de Shorts « joker » : tirés au hasard pur, pour découvrir ce que le modèle ne soupçonne pas


def recipes(bel: dict, n: int = 7, rng: random.Random | None = None, max_same_series: int = 3) -> list[dict]:
    """n recettes. Deux sources d'aléatoire, comme en apprentissage par renforcement :
    - Thompson sampling : on tire une valeur au hasard dans la croyance de chaque option et on prend la meilleure
      (ce qui marche revient souvent, l'incertain est encore essayé, ce qui rate disparaît) ;
    - jokers (au moins 1 sur 7) : toutes les options tirées au hasard pur, et l'agent y essaie une idée NOUVELLE
      (format vu dans la veille, idée hors des cases) : c'est ce qui évite de tourner en rond sur un « bon » local."""
    rng = rng or random.Random()
    jokers = set(rng.sample(range(n), max(1, round(n * JOKER_SHARE)))) if n else set()
    out, count = [], {}
    for i in range(n):
        r = {"type": "joker" if i in jokers else "thompson"}
        for dim in RECIPE_DIMS:
            arms = {a: s for a, s in bel[dim].items() if a in ARMS[dim]}
            if dim == "series":
                arms = {a: s for a, s in arms.items() if count.get(a, 0) < max_same_series} or arms
            if i in jokers:
                r[dim] = rng.choice(sorted(arms))
            else:
                r[dim] = max(arms, key=lambda a: rng.gauss(arms[a]["mean"], arms[a]["sd"]))
        count[r["series"]] = count.get(r["series"], 0) + 1
        out.append(r)
    return out


def observations() -> list[tuple[dict, float]]:
    import csv
    pub = {}
    if PUBLISHED.exists():
        with PUBLISHED.open(encoding="utf-8") as f:
            for p in csv.DictReader(f):
                pub.setdefault(p["short"], p)
    bs = {b["short"]: b for b in briefs.all_briefs()}
    rw = rewards(learn.load())
    return [(features(bs[s], pub.get(s)), r) for s, r in rw.items() if s in bs]


def report(obs: list[tuple[dict, float]], n: int = 7, seed: int | None = None) -> tuple[str, dict]:
    bel = beliefs(obs)
    rng = random.Random(seed)
    lines = ["# Politique d'apprentissage (générée par `python -m shorts.policy`)", "",
             f"{len(obs)} Shorts publiés avec des vues à 48 h. Récompense 0 = la moyenne de la chaîne ; "
             "+0,7 = deux fois plus de vues ; -0,7 = deux fois moins. Méthode : en-tête de `shorts/policy.py`.", ""]
    phase = ("0/1 : préparation puis exploration" if len(obs) < 21 else "2 : exploitation" if len(obs) < 60
             else "3 : échelle")
    lines += [f"**Phase {phase}** (docs/STRATEGIE.md section 5).", ""]
    if len(obs) < 21:
        lines += ["Exploration (moins de 21 Shorts mesurés) : les recettes varient beaucoup exprès. "
                  "Les a priori viennent de docs/ETUDE.md ; nos chiffres les remplacent au fil des publications.", ""]
    data = {"generated": date.today().isoformat(), "n_obs": len(obs), "beliefs": bel, "decisions": {}}
    for dim in ARMS:
        pb = prob_best(bel[dim], rng=random.Random(1))
        lines += [f"## {dim}", "", "| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |",
                  "|---|---|---|---|---|---|"]
        for arm, s in sorted(bel[dim].items(), key=lambda kv: -kv[1]["mean"]):
            d = decision(s["n"], pb[arm])
            data["decisions"].setdefault(dim, {})[arm] = d
            lines.append(f"| {arm} | {s['n']} | {s['mean']:+.2f} | {s['sd']:.2f} | {pb[arm]:.0%} | {d} |")
        lines.append("")
    rec = recipes(bel, n, rng)
    data["recipes"] = rec
    lines += ["## Recettes pour les prochains Shorts (à suivre par preparer-semaine et creer-short)", "",
              "Chaque recette dit QUOI essayer ; le clip choisi doit s'y prêter vraiment (sinon prendre la "
              "recette suivante, jamais forcer un faux souvenir).", "",
              "**joker** = tiré au hasard pur : y essayer en plus une idée nouvelle (un format vu dans `data/veille/` "
              "ou une intuition hors des cases) et la décrire dans `rationale` ; si elle marche, on l'ajoute aux options.", "",
              "| # | type | " + " | ".join(RECIPE_DIMS) + " |", "|---|---|" + "---|" * len(RECIPE_DIMS)]
    for i, r in enumerate(rec, 1):
        lines.append(f"| {i} | {r['type']} | " + " | ".join(r[d] for d in RECIPE_DIMS) + " |")
    best_day = max(bel["jour"], key=lambda a: bel["jour"][a]["mean"])
    best_slot = max(bel["créneau"], key=lambda a: bel["créneau"][a]["mean"])
    lines += ["", f"Publication : jour estimé le meilleur **{best_day}**, créneau **{best_slot}** "
              "(jour et créneau restent variés tant qu'ils sont « explorer »).", ""]
    return "\n".join(lines) + "\n", data


def main() -> None:
    a = sys.argv[1:]
    n = int(a[a.index("--n") + 1]) if "--n" in a else 7
    text, data = report(observations(), n)
    OUT_MD.write_text(text, "utf-8")
    OUT_JSON.parent.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=1), "utf-8")
    print(text)


if __name__ == "__main__":
    main()
