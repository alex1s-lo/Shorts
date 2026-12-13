"""PC : planches détaillées (une image toutes les 0,5 s) pour que l'agent monte à la demi-seconde près.

python pc/planche.py <id> <début> <fin> [--step 0.5]   -> analysis/<id>/detail_<début>-<fin>.jpg
python pc/planche.py --pending                         -> traite data/demandes_planches.json (écrit par
    l'agent, même depuis le cloud) + les passages de tous les briefs pas encore couverts, puis vide la liste.
pc/cycle.py lance --pending à chaque passage.

Format de data/demandes_planches.json : [{"id": "nWXC_cg8HDc", "start": 970, "end": 1013, "step": 0.5}]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import brief as briefs, media  # noqa: E402
from shorts.config import ANALYSIS, BRIEFS, SOURCES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REQUESTS = ROOT / "data" / "demandes_planches.json"
PER_SHEET = 40  # 40 images (20 s à 0,5 s) par planche, 8 colonnes


def name(start: float, end: float) -> str:
    return f"detail_{start:g}-{end:g}"


def make(vid: str, start: float, end: float, step: float = 0.5) -> list[Path]:
    src = SOURCES / f"{vid}.mp4"
    if not src.exists():
        print(f"  ! {src} absent (à télécharger)")
        return []
    end = min(end, media.duration(src) - 0.05)
    times = [round(start + i * step, 2) for i in range(int((end - start) / step) + 1)]
    out_dir = ANALYSIS / vid
    out_dir.mkdir(parents=True, exist_ok=True)
    outs = []
    for k in range(0, len(times), PER_SHEET):
        chunk = times[k:k + PER_SHEET]
        out = out_dir / f"{name(chunk[0], chunk[-1])}.jpg"
        if not out.exists():
            media.strip(src, chunk, out, width=200, cols=8)
        outs.append(out)
    return outs


def covered(vid: str, a: float, e: float) -> bool:
    """[a, e] est-il déjà couvert par les planches existantes (à 0,6 s près) ?"""
    spans = sorted(tuple(float(x) for x in p.stem[len("detail_"):].split("-"))
                   for p in (ANALYSIS / vid).glob("detail_*.jpg"))
    for s0, s1 in spans:
        if s0 <= a + 0.6:
            a = max(a, s1)
    return a >= e - 0.6


def pending() -> None:
    reqs = json.loads(REQUESTS.read_text("utf-8")) if REQUESTS.exists() else []
    for p in sorted(BRIEFS.glob("*.json")):  # chaque passage de chaque brief, avec 3 s de marge
        for sg in briefs.load(p)["segments"]:
            a, e = max(0.0, sg["start"] - 3), sg["end"] + 3
            if not covered(sg["id"], a, e):
                reqs.append({"id": sg["id"], "start": round(a, 1), "end": round(e, 1)})
    left = []
    for r in reqs:
        print(f"… {r['id']} {r['start']}-{r['end']} s")
        if not make(r["id"], r["start"], r["end"], r.get("step", 0.5)):
            left.append(r)
    REQUESTS.parent.mkdir(exist_ok=True)
    REQUESTS.write_text(json.dumps(left, indent=1) + "\n", "utf-8")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("id", nargs="?")
    p.add_argument("start", nargs="?", type=float)
    p.add_argument("end", nargs="?", type=float)
    p.add_argument("--step", type=float, default=0.5)
    p.add_argument("--pending", action="store_true")
    a = p.parse_args()
    if a.pending:
        pending()
    else:
        for o in make(a.id, a.start, a.end, a.step):
            print(o)


if __name__ == "__main__":
    main()
