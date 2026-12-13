"""File d'état partagée PC <-> cloud (queue.json versionné dans git).

États : to_download -> downloaded -> processed -> published   (ou failed)
Le PC fait to_download -> downloaded ; le cloud fait la suite.
"""
import json
from pathlib import Path

STATES = ("to_download", "downloaded", "processed", "published", "failed")
QUEUE = Path(__file__).resolve().parent.parent / "queue.json"


def load(path: Path = QUEUE) -> list[dict]:
    return json.loads(path.read_text("utf-8")) if path.exists() else []


def save(items: list[dict], path: Path = QUEUE) -> None:
    path.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", "utf-8")


def add(video_id: str, note: str = "", path: Path = QUEUE) -> None:
    items = load(path)
    if any(i["id"] == video_id for i in items):
        return
    items.append({"id": video_id, "state": "to_download", "note": note})
    save(items, path)


def set_state(video_id: str, state: str, path: Path = QUEUE, **extra) -> None:
    assert state in STATES, state
    items = load(path)
    for i in items:
        if i["id"] == video_id:
            i.update(state=state, **extra)
    save(items, path)


def with_state(state: str, path: Path = QUEUE) -> list[dict]:
    return [i for i in load(path) if i["state"] == state]


if __name__ == "__main__":
    import sys
    cmd, *a = sys.argv[1:] or ["list"]
    if cmd == "add":
        for vid in a:
            add(vid)
    for i in load():
        print(f'{i["state"]:12} {i["id"]}  {i.get("note", "")}')
