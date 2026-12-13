"""PC : repère les moments forts d'une source et produit un résumé LÉGER pour Claude.

Sortie dans analysis/<id>/ (versionné) :
  analysis.json   durée, coupes de plan, courbe de volume, moments candidats
  m01.jpg ...     planche de 3 images (début / pic / fin) par moment candidat
Claude lit ces fichiers pour écrire briefs/<id>.json, sans jamais avoir la vidéo.

python pc/analyze.py            (toutes les vidéos 'downloaded')
python pc/analyze.py <fichier>  (un fichier précis, id = nom du fichier)
"""
import array
import json
import math
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import queue  # noqa: E402
from shorts.config import ANALYSIS, SOURCES  # noqa: E402

RATE = 8000


def duration(video: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(video)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def loudness(video: Path) -> list[float]:
    """Volume (dB RMS) par seconde."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "1",
                          "-ar", str(RATE), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    s = array.array("h", raw[: len(raw) // 2 * 2])
    out = []
    for i in range(0, len(s), RATE):
        chunk = s[i:i + RATE]
        rms = math.sqrt(sum(x * x for x in chunk) / max(len(chunk), 1))
        out.append(round(20 * math.log10(max(rms, 1) / 32768), 1))
    return out


def scene_cuts(video: Path, threshold: float = 0.35) -> list[float]:
    r = subprocess.run(["ffmpeg", "-i", str(video), "-an", "-vf",
                        f"scale=160:-2,select='gt(scene,{threshold})',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True)
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", r.stderr)]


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


def contact_sheet(video: Path, times: list[float], out: Path) -> None:
    args = []
    for t in times:
        args += ["-ss", str(t), "-i", str(video)]
    inputs = "".join(f"[{k}:v]scale=320:-2,trim=end_frame=1[f{k}];" for k in range(len(times)))
    stack = "".join(f"[f{k}]" for k in range(len(times))) + f"hstack=inputs={len(times)}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", inputs + stack,
                    "-frames:v", "1", "-q:v", "6", str(out)], check=True)


def analyze(video: Path, vid: str) -> Path:
    out = ANALYSIS / vid
    out.mkdir(parents=True, exist_ok=True)
    db = loudness(video)
    cands = candidates(db)
    for k, c in enumerate(cands, 1):
        c["sheet"] = f"m{k:02d}.jpg"
        contact_sheet(video, [c["start"], c["peak"], max(c["start"], c["end"] - 1)], out / c["sheet"])
    data = {"id": vid, "file": video.name, "duration": round(duration(video), 2),
            "scene_cuts": scene_cuts(video), "loudness_db_per_s": db, "candidates": cands}
    (out / "analysis.json").write_text(json.dumps(data, ensure_ascii=False) + "\n", "utf-8")
    return out


def main() -> None:
    if len(sys.argv) > 1:
        v = Path(sys.argv[1])
        print("OK", analyze(v, v.stem))
        return
    for item in queue.with_state("downloaded"):
        v = SOURCES / f'{item["id"]}.mp4'
        print("OK", analyze(v, item["id"]))
        queue.set_state(item["id"], "analyzed")


if __name__ == "__main__":
    main()
