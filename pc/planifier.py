"""PC : programme la semaine de Shorts sur YouTube, avec UN accord de l'utilisateur pour toute la semaine.

python pc/planifier.py                 propose le planning (data/planning.md) : rien n'est envoyé
python pc/planifier.py --go            affiche le planning, demande « oui » au clavier, puis envoie chaque Short
                                       sur YouTube en « programmé » (il devient public tout seul à son heure)
Options : --debut 2026-12-16 (premier jour, défaut : demain), --jours 7, --heure 18:30 (sinon créneau de la semaine)

Quels Shorts : ceux de data/a_publier.json (ordre choisi par l'agent, skill preparer-semaine), rendus,
pas encore publiés, notés au moins 8/10, ou 7/10 tant que moins de 21 Shorts sont publiés (note du contrôle auto docs/controle/<short>.json ET, si elle existe,
note humaine de data/notes.json : on garde la plus basse).
Règle de rythme (docs/STRATEGIE.md) : stock < 3 Shorts prêts -> un jour sur deux.
Créneau : le même toute la semaine, il tourne d'une semaine à l'autre (la politique apprend le meilleur).

Sécurité : l'accord se tape au clavier par l'utilisateur. Le script refuse de tourner sans clavier
(une session agent ne peut donc pas répondre à sa place). TikTok et Instagram : à poster depuis le téléphone
à la même heure (dossier renders/a_poster/<short>), le planning le rappelle.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shorts.config import RENDERS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ORDER = ROOT / "data" / "a_publier.json"
NOTES = ROOT / "data" / "notes.json"
CONTROLE = ROOT / "docs" / "controle"
PUB_CSV = ROOT / "data" / "published.csv"
PUB_JSON = ROOT / "data" / "published.json"
PLANNING = ROOT / "data" / "planning.md"
BAR = 8.0
BAR_TEST = 7.0     # accord de l'utilisateur (21/12/2026) : 7 suffit tant qu'on apprend
PHASE_TEST = 21    # Shorts publiés (docs/STRATEGIE.md section 5, phase 1)
# Le public est anglophone (surtout États-Unis) : heures de Paris choisies pour leur journée.
# soir = 21:00 Paris = 20:00 Londres = 15:00 New York ; nuit = 01:00 Paris = 19:00 New York ;
# après-midi = 18:00 Paris = midi à New York. Le matin en France (public endormi) n'est pas proposé.
SLOTS = [("soir", "21:00"), ("nuit", "01:00"), ("après-midi", "18:00")]


def _json(p: Path, default):
    return json.loads(p.read_text("utf-8")) if p.exists() else default


def published() -> set[str]:
    done = set(_json(PUB_JSON, {}))
    if PUB_CSV.exists():
        with PUB_CSV.open(encoding="utf-8") as f:
            done |= {r["short"] for r in csv.DictReader(f)}
    return done


def barre(done: set[str]) -> float:
    return BAR_TEST if len(done) < PHASE_TEST else BAR


def note(short: str, notes: dict | None = None) -> float | None:
    qc = _json(CONTROLE / f"{short}.json", {}).get("score")
    human = (notes if notes is not None else _json(NOTES, {})).get(short)
    vals = [float(v) for v in (qc, human) if v is not None]
    return min(vals) if vals else None


def ready(order: list[str] | None = None, notes: dict | None = None, done: set[str] | None = None,
          rendered=lambda s: (RENDERS / f"{s}.mp4").exists()) -> tuple[list[str], list[str]]:
    """(prêts dans l'ordre, refusés avec la raison)."""
    order = order if order is not None else _json(ORDER, [])
    done = done if done is not None else published()
    bar = barre(done)
    ok, refused = [], []
    for s in order:
        n = note(s, notes)
        why = ("déjà publié" if s in done else "pas encore rendu" if not rendered(s)
               else "pas de note" if n is None else f"note {n:g} < {bar:g}" if n < bar else "")
        (refused.append(f"{s} : {why}") if why else ok.append(s))
    return ok, refused


def slot_for(day: date, politique: dict | None = None) -> tuple[str, str]:
    """Le créneau que la politique a appris (décision « exploiter »), sinon on tourne d'une semaine à l'autre."""
    pol = politique if politique is not None else _json(ROOT / "data" / "politique.json", {})
    dec = pol.get("decisions", {}).get("créneau", {})
    for name, hhmm in SLOTS:
        if dec.get(name) == "exploiter":
            return name, hhmm
    return SLOTS[day.isocalendar()[1] % len(SLOTS)]


def plan(shorts: list[str], start: date, days: int = 7, hour: str | None = None) -> list[tuple[str, datetime]]:
    step = 1 if len(shorts) >= 3 else 2
    name, hhmm = slot_for(start)
    hhmm = hour or hhmm
    h, m = (int(x) for x in hhmm.split(":"))
    out = []
    for i, s in enumerate(shorts):
        d = start + timedelta(days=i * step)
        if (d - start).days >= days:
            break
        out.append((s, datetime(d.year, d.month, d.day, h, m).astimezone()))  # heure locale du PC
    return out


def write_md(p: list[tuple[str, datetime]], refused: list[str]) -> str:
    lines = [f"# Planning proposé ({datetime.now():%Y-%m-%d %H:%M})", "",
             "Rien n'est envoyé tant que tu n'as pas lancé `python pc/planifier.py --go` et tapé « oui ».", "",
             "| Jour | Heure | Short | YouTube | TikTok + Instagram (téléphone) |", "|---|---|---|---|---|"]
    for s, when in p:
        phone = (f"la veille au soir, avant d'aller dormir" if when.hour < 7 else f"vers {when:%H:%M}")
        lines.append(f"| {when:%a %d/%m} | {when:%H:%M} | `{s}` | programmé automatiquement | "
                     f"{phone} (renders/a_poster/{s}) |")
    if not p:
        lines.append("| - | - | aucun Short prêt | | |")
    if refused:
        lines += ["", "Pas dans le planning :", ""] + [f"- {r}" for r in refused]
    txt = "\n".join(lines) + "\n"
    PLANNING.write_text(txt, "utf-8")
    return txt


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--go", action="store_true")
    a.add_argument("--debut", type=date.fromisoformat, default=date.today() + timedelta(days=1))
    a.add_argument("--jours", type=int, default=7)
    a.add_argument("--heure")
    args = a.parse_args()
    ok, refused = ready()
    p = plan(ok, args.debut, args.jours, args.heure)
    print(write_md(p, refused))
    if not args.go or not p:
        return
    if not sys.stdin.isatty():
        raise SystemExit("Refusé : l'accord doit être tapé au clavier par toi, dans un terminal.")
    if input(f"Programmer ces {len(p)} Shorts sur YouTube ? Tape « oui » : ").strip().lower() != "oui":
        print("Rien n'a été envoyé.")
        return
    from publish_youtube import upload
    for s, when in p:
        upload(s, schedule=when.isoformat(timespec="seconds"))


if __name__ == "__main__":
    main()
