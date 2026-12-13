"""Découpe une vidéo longue en clips verticaux 9:16 (TikTok / Reels / Shorts)."""
import argparse
import subprocess
from pathlib import Path


def make_clip(src: Path, start: float, duration: float, out: Path) -> None:
    # Recadrage centré 9:16, 1080x1920, H.264/AAC (accepté par les 3 plateformes)
    vf = "crop=ih*9/16:ih,scale=1080:1920,setsar=1"
    subprocess.run(
        ["ffmpeg", "-y", "-ss", str(start), "-i", str(src), "-t", str(duration),
         "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "20",
         "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)],
        check=True,
    )


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--length", type=float, default=30, help="durée d'un clip (s)")
    p.add_argument("--count", type=int, default=5, help="nombre de clips")
    p.add_argument("--out", type=Path, default=Path("output"))
    a = p.parse_args()
    a.out.mkdir(exist_ok=True)
    for i in range(a.count):
        out = a.out / f"{a.video.stem}_{i + 1:02d}.mp4"
        make_clip(a.video, i * a.length, a.length, out)
        print("OK", out)


if __name__ == "__main__":
    main()
