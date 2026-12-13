"""catalog.json : métadonnées de toutes les vidéos de la chaîne (versionné, léger)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog.json"


def load(path: Path = CATALOG) -> list[dict]:
    return json.loads(path.read_text("utf-8")) if path.exists() else []


def save(items: list[dict], path: Path = CATALOG) -> None:
    path.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", "utf-8")


def merge(old: list[dict], new: list[dict]) -> list[dict]:
    """Fusionne par id ; une valeur connue n'est jamais écrasée par None."""
    by = {i["id"]: dict(i) for i in old}
    for n in new:
        cur = by.setdefault(n["id"], {"id": n["id"]})
        for k, v in n.items():
            if v not in (None, "", []):
                cur[k] = v
    return list(by.values())


def get(vid: str) -> dict | None:
    return next((i for i in load() if i["id"] == vid), None)
