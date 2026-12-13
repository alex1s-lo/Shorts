"""PC : monte un Short à partir d'un brief écrit par Claude (briefs/<short_id>.json).

python pc/render.py briefs/cAasi_4mexM_01.json      (un brief)
python pc/render.py                                 (tous les briefs pas encore rendus)
Format du brief : voir docs/BRIEF.md
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import queue  # noqa: E402
from shorts.config import BRIEFS, RENDERS, SOURCES  # noqa: E402

W, H = 1080, 1920
FONTS = ["C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]


def esc(p: str) -> str:
    return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def probe(video: Path) -> tuple[int, int, float]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate", "-of", "csv=p=0", str(video)],
                         capture_output=True, text=True, check=True).stdout.strip().split(",")
    num, den = out[2].split("/")
    return int(out[0]), int(out[1]), min(60.0, float(num) / float(den))


def zoom_expr(zooms: list[dict]) -> str:
    """Punch-in : zoom progressif vers `scale` puis retour, aux instants donnés (timeline du Short)."""
    e = "1"
    for z in zooms:
        a, d, s = z["at"], z.get("dur", 0.8), z.get("scale", 1.15)
        e = f"if(between(it,{a},{a + d}),{s},{e})"
    return e


def build(brief: dict, src: Path, out: Path, font: str | None) -> list[str]:
    sw, sh, fps = probe(src)
    segs = brief["segments"]
    total = sum(s["end"] - s["start"] for s in segs)
    args = ["ffmpeg", "-v", "error", "-y"]
    for s in segs:
        args += ["-ss", str(s["start"]), "-t", str(s["end"] - s["start"]), "-i", str(src)]
    f = "".join(f"[{i}:v][{i}:a]" for i in range(len(segs)))
    f += f"concat=n={len(segs)}:v=1:a=1[v0][a0];"

    c = {"x": 0, "y": 0, "w": 1, "h": 1, **brief.get("game_crop", {})}
    cw, ch = int(sw * c["w"]) // 2 * 2, int(sh * c["h"]) // 2 * 2
    f += f"[v0]crop={cw}:{ch}:{int(sw * c['x'])}:{int(sh * c['y'])},fps={fps},setsar=1[vc];"
    z = zoom_expr(brief.get("zooms", []))
    zp = f"zoompan=z='{z}':d=1:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':fps={fps}"

    if brief.get("layout", "blur") == "fill":
        f += f"[vc]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{zp}:s={W}x{H}[v1];"
    else:
        fh = round(W * ch / cw / 2) * 2
        f += (f"[vc]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,"
              f"crop={W}:{H},boxblur=20:2,eq=brightness=-0.15[bg];"
              f"[b]scale={W}:{fh},{zp}:s={W}x{fh}[fg];[bg][fg]overlay=0:(H-h)/2[v1];")

    last = "[v1]"
    hook = brief.get("hook")
    if hook and hook.get("text"):
        tf = Path(tempfile.mkdtemp()) / "hook.txt"
        tf.write_text("\n".join(textwrap.wrap(hook["text"], 18)), "utf-8")
        ff = f":fontfile='{esc(font)}'" if font else ""
        f += (f"[v1]drawtext=textfile='{esc(str(tf))}'{ff}:fontsize=78:fontcolor=white:"
              f"borderw=7:bordercolor=black:line_spacing=12:x=(w-text_w)/2:y=h*0.13:"
              f"enable='lt(t,{hook.get('until', 3)})'[v2];")
        last = "[v2]"
    f += f"[a0]afade=t=out:st={max(0, total - 0.4)}:d=0.4[a1]"
    return args + ["-filter_complex", f, "-map", last, "-map", "[a1]", "-c:v", "libx264",
                   "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac",
                   "-b:a", "160k", "-movflags", "+faststart", str(out)]


def render(brief_path: Path) -> Path:
    brief = json.loads(brief_path.read_text("utf-8"))
    src = SOURCES / brief["source"]
    RENDERS.mkdir(parents=True, exist_ok=True)
    out = RENDERS / f"{brief_path.stem}.mp4"
    font = os.environ.get("SHORTS_FONT") or next((p for p in FONTS if Path(p).exists()), None)
    subprocess.run(build(brief, src, out, font), check=True)
    return out


def main() -> None:
    paths = [Path(p) for p in sys.argv[1:]] or sorted(BRIEFS.glob("*.json"))
    for p in paths:
        out = RENDERS / f"{p.stem}.mp4"
        if out.exists() and not sys.argv[1:]:
            continue
        print("OK", render(p))
        vid = json.loads(p.read_text("utf-8"))["id"]
        if not any(not (RENDERS / f"{b.stem}.mp4").exists()
                   for b in BRIEFS.glob(f"{vid}_*.json")):
            queue.set_state(vid, "rendered")


if __name__ == "__main__":
    main()
