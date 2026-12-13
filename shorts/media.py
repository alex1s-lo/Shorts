"""Outils ffmpeg partagés : durée, volume, coupes, planches d'images lisibles par un agent."""
from __future__ import annotations

import array
import math
import os
import re
import subprocess
from pathlib import Path

FONTS = ["C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
MONO_FONTS = ["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/courbd.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]


def find_font(mono: bool = False) -> str | None:
    env = os.environ.get("SHORTS_FONT_MONO" if mono else "SHORTS_FONT")
    if env:
        return env
    return next((p for p in (MONO_FONTS if mono else FONTS) if Path(p).exists()), None)


def esc(p: str) -> str:
    """Échappe un chemin pour une option de filtre ffmpeg (Windows compris)."""
    return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def font_opt(mono: bool = False) -> str:
    f = find_font(mono)
    return f":fontfile='{esc(f)}'" if f else ""


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, **kw)


def duration(video: Path) -> float:
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
              capture_output=True, text=True)
    return float(out.stdout.strip())


def probe(video: Path) -> tuple[int, int, float]:
    """largeur, hauteur, images/s (plafonné à 60)."""
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
               "stream=width,height,r_frame_rate", "-of", "csv=p=0", str(video)],
              capture_output=True, text=True).stdout.strip().split(",")
    num, den = out[2].split("/")
    return int(out[0]), int(out[1]), min(60.0, float(num) / float(den or 1))


def has_audio(video: Path) -> bool:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", str(video)], capture_output=True, text=True)
    return bool(out.stdout.strip())


def loudness(video: Path, step: float = 1.0, rate: int = 8000) -> list[float]:
    """Volume en dB RMS par tranche de `step` secondes (-90 = silence)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", str(rate),
                        "-f", "s16le", "-"], capture_output=True)
    raw = r.stdout
    s = array.array("h", raw[: len(raw) // 2 * 2])
    n = max(1, int(rate * step))
    out = []
    for i in range(0, len(s), n):
        chunk = s[i:i + n]
        rms = math.sqrt(sum(x * x for x in chunk) / max(len(chunk), 1))
        out.append(round(20 * math.log10(max(rms, 1) / 32768), 1))
    return out


def scene_cuts(video: Path, threshold: float = 0.35) -> list[float]:
    r = subprocess.run(["ffmpeg", "-i", str(video), "-an", "-vf",
                        f"scale=160:-2,select='gt(scene,{threshold})',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True)
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def strip(video: Path, times: list[float], out: Path, width: int = 320, labels: bool = True,
          cols: int | None = None) -> None:
    """Images aux instants donnés, en grille de `cols` colonnes (une ligne par défaut), horodatées."""
    cols = cols or len(times)
    args = []
    for t in times:
        args += ["-ss", f"{t:.2f}", "-i", str(video)]
    f = ""
    for k, t in enumerate(times):
        lab = (f",drawtext=text='{t:.1f}s'{font_opt()}:fontsize=22:fontcolor=yellow:borderw=3:x=8:y=8"
               if labels else "")
        f += f"[{k}:v]scale={width}:-2,setsar=1,trim=end_frame=1{lab}[f{k}];"
    rows = [list(range(r, min(r + cols, len(times)))) for r in range(0, len(times), cols)]
    for r, idx in enumerate(rows):
        ins = "".join(f"[f{k}]" for k in idx)
        row = f"hstack=inputs={len(idx)}" if len(idx) > 1 else "null"
        pad = f",pad={width * cols}:ih" if len(idx) < cols else ""
        f += f"{ins}{row}{pad}[row{r}];"
    if len(rows) > 1:
        f += "".join(f"[row{r}]" for r in range(len(rows))) + f"vstack=inputs={len(rows)}[out]"
    else:
        f += "[row0]null[out]"
    f = f.replace(";[out]", "[out]")
    run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f, "-map", "[out]", "-frames:v", "1", "-q:v", "5",
         str(out)])


def overview(video: Path, out_pattern: Path, step: float, cols: int = 4, rows: int = 5,
             width: int = 288) -> list[Path]:
    """Planches (cols x rows) d'une image toutes les `step` secondes, horodatées. Rapide : images clés."""
    vf = (f"fps=1/{step},scale={width}:-2,"
          f"drawtext=text='%{{pts\\:hms}}'{font_opt()}:fontsize=20:fontcolor=yellow:borderw=3:x=6:y=6,"
          f"tile={cols}x{rows}:padding=4:color=black")
    run(["ffmpeg", "-v", "error", "-y", "-skip_frame", "nokey", "-i", str(video), "-an", "-vf", vf,
         "-q:v", "5", "-fps_mode", "vfr", str(out_pattern)])
    return sorted(out_pattern.parent.glob(out_pattern.name.replace("%02d", "*")))
