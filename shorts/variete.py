"""Variété : nos Shorts se ressemblent-ils trop ?

Deux raisons de surveiller ça :
- YouTube écarte de la monétisation les contenus « faits avec un modèle, avec peu ou pas de variation » ;
- la boucle d'apprentissage (shorts/policy.py) ne peut rien comparer si tous les Shorts ont le même look.

python -m shorts.variete          tous les briefs : options répétées + mêmes images utilisées deux fois
Repère : au-delà de 60 % des Shorts (à partir de 5) avec la même option, on le signale.
"""
from __future__ import annotations

from shorts import brief as briefs, policy

SEUIL = 0.6
MINI = 5
DIMS = ["look", "cadre", "fin", "hook", "format", "durée", "musique", "son calé"]


def traits(b: dict) -> dict[str, str]:
    return policy.features(b) | {"cadre": b.get("layout") or "?"}


def monotonie(bs: list[dict]) -> list[tuple[str, str, int, int]]:
    """(dimension, option, combien, total) pour chaque option portée par plus de SEUIL des Shorts."""
    out = []
    if len(bs) < MINI:
        return out
    tr = [traits(b) for b in bs]
    for dim in DIMS:
        vals = [t.get(dim) for t in tr]
        top = max(sorted(set(vals), key=str), key=vals.count)
        if vals.count(top) / len(vals) > SEUIL:
            out.append((dim, str(top), vals.count(top), len(vals)))
    return out


def images_communes(bs: list[dict], mini_s: float = 1.0) -> list[tuple[str, str, float]]:
    """Paires de Shorts qui montrent les mêmes secondes de la même vidéo (secondes de source en commun)."""
    out = []
    for i, a in enumerate(bs):
        for b in bs[i + 1:]:
            commun = sum(max(0.0, min(x["end"], y["end"]) - max(x["start"], y["start"]))
                         for x in a["segments"] for y in b["segments"]
                         if x.get("id", a["id"]) == y.get("id", b["id"]))
            if commun >= mini_s:
                out.append((a["short"], b["short"], round(commun, 1)))
    return out


def report(bs: list[dict]) -> str:
    lines = [f"Variété : {len(bs)} Shorts comparés", ""]
    mono, communs = monotonie(bs), images_communes(bs)
    lines += [f"! {dim} : « {opt} » sur {n}/{tot} Shorts : varier le prochain" for dim, opt, n, tot in mono]
    lines += [f"! {a} et {b} : {s:g} s d'images identiques (ne pas les publier à la suite)" for a, b, s in communs]
    if not mono and not communs:
        lines.append("OK : assez varié.")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(briefs.all_briefs()))
