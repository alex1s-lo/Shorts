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


if __name__ == "__main__":
    import sys
    cmd, *a = sys.argv[1:] or ["list"]
    if cmd == "add":
        add(a[0], " ".join(a[1:]))
    elif cmd == "set":
        set_state(a[0], a[1])
    for i in load():
        print(f'{i["state"]:12} {i["id"]}  {i.get("note", "")}')
