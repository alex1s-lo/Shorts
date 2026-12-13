"""PC : prépare une vidéo source pour l'agent Claude, qui ne voit jamais la vidéo elle-même.

Sortie dans analysis/<id>/ (versionné, léger) :
  analysis.json     durée, résolution, coupes de plan, volume par seconde, moments bruyants, métadonnées
  apercu_NN.jpg     planches : une image toutes les N secondes, horodatées -> repérer lieux, skins, époque
  mNN.jpg           pour chaque moment bruyant : 5 images autour du pic
  transcription.txt (si faster-whisper est installé) ce qui est dit, horodaté

python pc/analyze.py                 toutes les vidéos à l'état 'downloaded'
python pc/analyze.py <id>            une vidéo de SOURCES
python pc/analyze.py <fichier.mp4>   un fichier quelconque (id = nom du fichier)
Options : --step 6 (secondes entre deux images de l'aperçu), --no-transcript
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import catalog, media, queue, transcribe  # noqa: E402
from shorts.config import ANALYSIS, SOURCES  # noqa: E402


def candidates(db: list[float], window: int = 25, n: int = 8) -> list[dict]:
    """Fenêtres de `window` s les plus bruyantes par rapport à la médiane, sans chevauchement."""
    if not db:
        return []
    med = sorted(db)[len(db) // 2]
    score = [max(0.0, x - med) for x in db]
    sums = [sum(score[i:i + window]) for i in range(max(1, len(db) - window + 1))]
    picked: list[dict] = []
    for i in sorted(range(len(sums)), key=lambda k: -sums[k]):
        if sums[i] <= 0:
            break
        if all(abs(i - p["start"]) >= window for p in picked):
            seg = db[i:i + window]
            peak = i + max(range(len(seg)), key=lambda k: seg[k])
            picked.append({"start": i, "end": min(i + window, len(db)), "peak": peak,
                           "score": round(sums[i], 1)})
        if len(picked) == n:
            break
    return sorted(picked, key=lambda p: p["start"])


def auto_step(dur: float) -> float:
    """Environ 60 à 120 images d'aperçu par vidéo, au plus une toutes les 3 s."""
    return max(3.0, round(dur / 90))


def analyze(video: Path, vid: str, step: float | None = None, transcript: bool = True) -> Path:
    out = ANALYSIS / vid
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.jpg"):
        old.unlink()
    dur = media.duration(video)
    w, h, fps = media.probe(video)
    step = step or auto_step(dur)
    pages = media.overview(video, out / "apercu_%02d.jpg", step=step)
    db = media.loudness(video)
    cands = candidates(db)
    for k, c in enumerate(cands, 1):
        c["sheet"] = f"m{k:02d}.jpg"
        p = c["peak"]
        times = [max(0, min(dur - 0.5, t)) for t in (p - 6, p - 3, p - 1, p, p + 2)]
        media.strip(video, times, out / c["sheet"], width=256)
    data = {"id": vid, "file": video.name, "duration": round(dur, 2), "width": w, "height": h, "fps": fps,
            "overview_step_s": step, "overview_pages": [p.name for p in pages],
            "scene_cuts": media.scene_cuts(video), "loudness_db_per_s": db, "loud_moments": cands,
            "meta": catalog.get(vid) or {}}
    if transcript:
        ws = transcribe.words(video)
        if ws is not None:
            (out / "transcription.txt").write_text(transcribe.as_text(ws) + "\n", "utf-8")
            data["has_transcript"] = True
    (out / "analysis.json").write_text(json.dumps(data, ensure_ascii=False) + "\n", "utf-8")
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("target", nargs="?")
    p.add_argument("--step", type=float)
    p.add_argument("--no-transcript", action="store_true")
    p.add_argument("--limit", type=int, default=5, help="nombre max de vidéos, les plus vieilles d'abord")
    a = p.parse_args()
    kw = {"step": a.step, "transcript": not a.no_transcript}
    if a.target:
        f = Path(a.target)
        if not f.exists():
            f = SOURCES / f"{a.target}.mp4"
        print("OK", analyze(f, f.stem, **kw))
        if queue.get(f.stem):
            queue.set_state(f.stem, "analyzed")
        return
    for item in queue.with_state("downloaded")[:a.limit]:
        print("…", item["id"])
        print("OK", analyze(SOURCES / f'{item["id"]}.mp4', item["id"], **kw))
        queue.set_state(item["id"], "analyzed")


if __name__ == "__main__":
    main()
