"""Musique intégrée au fichier (choix de l'utilisateur du 14/12/2026 : ne rien ajouter lui-même dans les applis).

Seules des musiques **libres de droits** peuvent aller dans le fichier : une chanson connue (son tendance)
déclencherait Content ID et serait coupée sur TikTok/Instagram. Le catalogue `data/musique.json` (versionné)
décrit chaque piste : titre, auteur, licence, crédit à mettre en description, ambiances, BPM. Les fichiers MP3
sont sur le PC (`D:\\FortniteShorts\\musique\\`, jamais dans git), téléchargés par `python pc/musique.py`.

Dans un brief : "music": {"mood": "nostalgie"}   (ou {"track": "<fichier>"} pour forcer une piste)
Le rendu choisit la piste de l'ambiance la moins utilisée (varier), et package.py écrit le crédit.
"""
from __future__ import annotations

import json
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "data" / "musique.json"
MOODS = {"nostalgie", "epique", "fun", "tension", "chill"}
DEFAULT_VOLUME = {"montage": 0.55, "clip": 0.22}  # montage : la musique porte ; clip : le son du jeu reste devant


def catalog(path: Path = CATALOG) -> list[dict]:
    return json.loads(path.read_text("utf-8")).get("tracks", []) if path.exists() else []


def choose(mood: str, used: dict[str, int] | None = None, available: set[str] | None = None,
           tracks: list[dict] | None = None, seed: str = "") -> dict | None:
    """La piste de l'ambiance demandée la moins utilisée (à égalité : ordre stable selon le Short)."""
    tracks = catalog() if tracks is None else tracks
    cands = [t for t in tracks if mood in t.get("moods", []) and (available is None or t["file"] in available)]
    if not cands:
        return None
    used = used or {}
    return min(cands, key=lambda t: (used.get(t["file"], 0), zlib.crc32(f"{seed}|{t['file']}".encode()) % 997))


SETTINGS = Path(__file__).resolve().parent.parent / "data" / "reglages.json"


def personal(b: dict, music_dir: Path) -> dict | None:
    """Choix de l'utilisateur (data/reglages.json : "sons_perso_dans_fichier": true) : mettre dans le fichier un
    son qu'IL a déposé dans <musique>/perso/ (un son tendance, même protégé : à ses risques, voir docs/MUSIQUE.md).
    On prend le son déposé qui correspond le mieux au son du moment pour l'ambiance du Short."""
    import json
    try:
        on = json.loads(SETTINGS.read_text("utf-8")).get("sons_perso_dans_fichier") if SETTINGS.exists() else False
    except ValueError:
        on = False
    folder = music_dir / "perso"
    files = sorted(folder.glob("*.mp3")) if on and folder.exists() else []
    if not files:
        return None
    from shorts import sons
    from shorts.memoire import sound_key
    mu = b.get("music") or {}
    wanted = mu.get("perso")
    lib = sons._json(sons.OUT_JSON, {}).get("sounds", [])
    ranked = [s["key"] for s in lib if mu.get("mood", "nostalgie") in s.get("moods", [])] + [s["key"] for s in lib]

    def rank(f: Path) -> int:
        if wanted and f.name == wanted:
            return -1
        k = sound_key(f.stem.replace("_", " ")) or ""
        return next((i for i, key in enumerate(ranked) if key and (key in k or k in key)), 10_000)

    f = min(files, key=rank)
    if wanted is None and rank(f) >= 10_000:
        return None  # aucun son déposé ne correspond à l'ambiance : musique libre
    fmt = "montage" if len({s.get("id") for s in b.get("segments", [])}) > 1 else "clip"
    return {"file": f"perso/{f.name}", "volume": mu.get("volume", DEFAULT_VOLUME[fmt]), "start": mu.get("start", 0),
            "credit": "", "title": f.stem, "perso": True}


def resolve(b: dict, music_dir: Path, used: dict[str, int] | None = None) -> dict | None:
    """Le champ `music` du brief -> {file, volume, start, credit} prêt pour le rendu, ou None."""
    mu = b.get("music") or {}
    if not mu:
        return None
    tracks = catalog()
    if mu.get("file"):
        t = next((x for x in tracks if x["file"] == mu["file"]), {})
        return {"start": 0, **mu, "credit": mu.get("credit") or t.get("credit", "")}
    perso = personal(b, music_dir)
    if perso:
        return perso
    available = {p.name for p in music_dir.glob("*.mp3")} if music_dir.exists() else set()
    t = next((x for x in tracks if x["file"] == mu.get("track")), None) if mu.get("track") else \
        choose(mu.get("mood", "nostalgie"), used, available, tracks, seed=b.get("short", b.get("id", "")))
    if not t or t["file"] not in available:
        return None
    fmt = "montage" if len({s.get("id") for s in b.get("segments", [])}) > 1 else "clip"
    return {"file": t["file"], "volume": mu.get("volume", DEFAULT_VOLUME[fmt]), "start": mu.get("start", t.get("start", 0)),
            "credit": t.get("credit", ""), "title": t.get("title", "")}
