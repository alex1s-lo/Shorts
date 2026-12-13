"""File d'état partagée PC <-> cloud (queue.json versionné dans git).

to_download -> downloaded -> analyzed -> briefed -> rendered -> published   (ou failed)
  PC            PC            PC          Claude      PC          PC/vous
"""
import json
from pathlib import Path

STATES = ("to_download", "downloaded", "analyzed", "briefed", "rendered", "published", "failed")
ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "queue.json"


def load(path: Path = QUEUE) -> list[dict]:
    return json.loads(path.read_text("utf-8")) if path.exists() else []


def save(items: list[dict], path: Path = QUEUE) -> None:
    path.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", "utf-8")


def add(video_id: str, note: str = "", path: Path = QUEUE) -> None:
    items = load(path)
    if not any(i["id"] == video_id for i in items):
        items.append({"id": video_id, "state": "to_download", "note": note})
        save(items, path)


def set_state(video_id: str, state: str, path: Path = QUEUE, **extra) -> None:
    if state not in STATES:
        raise ValueError(state)
    items = load(path)
    for i in items:
        if i["id"] == video_id:
            i.update(state=state, **extra)
    save(items, path)


def get(video_id: str, path: Path = QUEUE) -> dict | None:
    return next((i for i in load(path) if i["id"] == video_id), None)


def with_state(state: str, path: Path = QUEUE) -> list[dict]:
    return [i for i in load(path) if i["state"] == state]


def chrono(n: int, path: Path = QUEUE) -> list[str]:
    """Ordre chronologique (souhait de l'utilisateur) : ajoute les n plus vieilles vidéos du catalogue
    pas encore dans la file, puis trie toute la file par date de mise en ligne (sans date : à la fin)."""
    from shorts import catalog
    cat = {v["id"]: v for v in catalog.load()}
    items = load(path)
    known = {i["id"] for i in items}
    dated = sorted((v for v in cat.values() if v.get("upload_date")), key=lambda v: v["upload_date"])
    added = []
    for v in dated:
        if len(added) >= n:
            break
        if v["id"] not in known:
            items.append({"id": v["id"], "state": "to_download",
                          "note": f'{v["upload_date"]} · {(v.get("title") or "")[:60]}'})
            added.append(v["id"])
    items.sort(key=lambda i: (cat.get(i["id"], {}).get("upload_date") or "9999"))
    for i in items:
        d = cat.get(i["id"], {}).get("upload_date")
        if d:
            i["upload_date"] = d
    save(items, path)
    return added


if __name__ == "__main__":
    import sys
    cmd, *a = sys.argv[1:] or ["list"]
    if cmd == "add":
        add(a[0], " ".join(a[1:]))
    elif cmd == "set":
        set_state(a[0], a[1])
    elif cmd == "chrono":
        print("ajoutées :", chrono(int(a[0]) if a else 10))
    for i in load():
        print(f'{i["state"]:12} {i["id"]}  {i.get("note", "")}')
