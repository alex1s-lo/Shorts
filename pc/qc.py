"""PC : contrôle qualité automatique d'un Short rendu, comme le ferait un monteur exigeant avant de poster.

python pc/qc.py                 tous les rendus
python pc/qc.py <short>         un seul

Mesure (sur le fichier final) :
- l'action image par image (différence entre images) : début mou, passages figés > 2,5 s ;
- la boucle : la dernière image ressemble-t-elle à la première (relance automatique sans « saut ») ;
- le volume (LUFS : -14 attendu) et les blancs ;
- les voix restantes (Whisper sur le rendu : on ne doit jamais entendre l'utilisateur) ;
- la durée.
Écrit docs/controle/<short>.md (+ la planche .jpg à côté) avec une note /10 et les points à corriger.
Le rendu appelle ce contrôle automatiquement (pc/render.py).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import brief as briefs, transcribe  # noqa: E402
from shorts.config import BRIEFS, RENDERS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONTROLE = ROOT / "docs" / "controle"
FPS = 10


def frames(video: Path, w: int = 48, h: int = 86):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={FPS},scale={w}:{h},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype("float32") / 255


def lufs(video: Path) -> float | None:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?\d+(?:\.\d+)?) LUFS", r.stderr)
    return float(m[-1]) if m else None


def opening_level(video: Path) -> float | None:
    """Volume max (dB) des 0,5 premières secondes : les Shorts qui marchent ont du son dès 0 s (docs/ETUDE.md)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-t", "0.5", "-i", str(video), "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"max_volume:\s*(-?[\d.]+|-inf) dB", r.stderr)
    return None if not m else (-99.0 if m.group(1) == "-inf" else float(m.group(1)))


def opening_problems(brightness_first: float, motion_first: float, level_db: float | None) -> list[str]:
    """Ce que l'étude a montré qui fait fuir : début noir, image figée, silence (nYVx00FTv8o, n_hxv_wsgmM)."""
    out = []
    if brightness_first < 0.06:
        out.append("début NOIR (0-0,5 s) : les Shorts nostalgie qui ont raté commencent ainsi ; démarrer sur l'image")
    if motion_first < 0.004:
        out.append("image figée dans les 0,5 premières secondes : démarrer en pleine action")
    if level_db is not None and level_db < -30:
        out.append(f"début MUET ({level_db} dB sur 0-0,5 s) : du son dès 0 s (jeu, bruitage, son de l'appli)")
    return out


def still_stretches(motion, thr: float = 0.012, min_s: float = 2.5) -> list[tuple[float, float]]:
    """Passages où l'image bouge à peine (hors image figée volontaire : signalés quand même, à juger)."""
    out, start = [], None
    for i, m in enumerate(list(motion) + [1.0]):
        if m < thr and start is None:
            start = i
        elif m >= thr and start is not None:
            if (i - start) / FPS >= min_s:
                out.append((round(start / FPS, 1), round(i / FPS, 1)))
            start = None
    return out


def check(video: Path, b: dict | None = None) -> dict:
    import numpy as np
    f = frames(video)
    motion = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2)) if len(f) > 1 else np.zeros(1)
    dur = len(f) / FPS
    r: dict = {"duration": round(dur, 1)}
    r["motion_first_1s"] = round(float(motion[:FPS].mean()), 4)
    r["motion_median"] = round(float(np.median(motion)), 4)
    r["still_stretches"] = still_stretches(motion)
    r["loop_similarity"] = round(1 - float(np.abs(f[-1] - f[0]).mean()) * 4, 2) if len(f) > 1 else 0
    r["lufs"] = lufs(video)
    r["brightness_first_0_5s"] = round(float(f[:FPS // 2].mean()), 3)
    r["opening_db"] = opening_level(video)
    ws = transcribe.words(video) if transcribe.available() else None
    r["words_heard"] = None if ws is None else len(ws)
    r["words_sample"] = " ".join(w["w"] for w in (ws or [])[:12])
    # Note : on part de 10 et on retire ce qu'un monteur reprocherait
    score, notes = 10.0, []
    if r["motion_first_1s"] < 0.6 * r["motion_median"]:
        score -= 1.5
        notes.append("début plus calme que le reste : commencer sur l'action (ou couper plus tard)")
    lvl = None if b and b.get("voice") == "mute" and b.get("sound_in_app") else r["opening_db"]  # son ajouté dans l'appli
    for n in opening_problems(r["brightness_first_0_5s"], float(motion[:FPS // 2].mean()), lvl):
        score -= 1.5
        notes.append(n)
    holds = []
    if b:
        t = 0.0
        for sg in b["segments"]:
            t += (sg["end"] - sg["start"]) / sg["speed"]
            if sg["hold"]:
                holds.append((t - 0.2, t + sg["hold"] + 0.2))
            t += sg["hold"]
    for a, e in r["still_stretches"]:
        if any(h0 <= a and e <= h1 for h0, h1 in holds):
            continue  # image figée voulue
        score -= 1
        notes.append(f"image presque immobile de {a} à {e} s : couper, zoomer ou accélérer")
    if r["lufs"] is not None and not -16.5 <= r["lufs"] <= -11.5:
        score -= 0.5
        notes.append(f"volume {r['lufs']} LUFS (attendu -14)")
    if ws and (not b or b.get("voice") != "keep"):
        score -= 3
        notes.append(f"VOIX ENCORE AUDIBLE ({len(ws)} mots : « {r['words_sample'][:60]} ») : ne pas publier")
    elif ws and b and b.get("voice") == "keep":
        score -= 3
        notes.append(f"voice: keep mais Whisper entend {len(ws)} mots : vérifier à l'oreille, sinon remove")
    if dur > 35 and (not b or b.get("series") not in ("classement", "journee")):
        score -= 0.5
        notes.append(f"{dur:.0f} s : au-delà de 35 s, chaque seconde doit se justifier")
    if r["loop_similarity"] < 0.5:
        notes.append("fin très différente du début : la relance en boucle se voit (acceptable si la fin est forte)")
    r["score"] = max(0.0, round(score, 1))
    r["notes"] = notes
    return r


def visuals(video: Path, short: str, r: dict) -> None:
    """Pour l'agent : le Short entier image par image (toutes les 0,5 s) et son son dessiné (voix en bleu :
    elle doit être vide)."""
    from shorts import audio, media
    dur = r["duration"]
    media.strip(video, [i / 2 for i in range(int(dur * 2)) if i / 2 < dur - 0.05],
                CONTROLE / f"{short}_detail.jpg", width=135, cols=10)
    try:
        m, data = audio.analyze(video, media.scene_cuts(video, 0.3))
        audio.picture(data, CONTROLE / f"{short}_son.png")
        r["audio"] = m
        if m.get("voice_seconds", 0) > 1.0:
            r["notes"].append(f"la piste voix (Demucs) n'est pas vide : {m['voice_seconds']} s, à écouter "
                              "(souvent des bruits du jeu, parfois une voix)")
    except Exception as e:  # noqa: BLE001
        print("  ! son.png impossible :", e)


def report(short: str, r: dict, video: Path | None = None) -> Path:
    CONTROLE.mkdir(parents=True, exist_ok=True)
    jpg = RENDERS / f"{short}.jpg"
    if jpg.exists():
        shutil.copy(jpg, CONTROLE / f"{short}.jpg")
    if video is not None:
        visuals(video, short, r)
    lines = [f"# Contrôle auto : {short}", "", f"**Note : {r['score']}/10** (pc/qc.py)", "",
             f"![planche]({short}.jpg)", "", f"Image par image : [{short}_detail.jpg]({short}_detail.jpg) · "
             f"son : [{short}_son.png]({short}_son.png)", "", "| Mesure | Valeur |", "|---|---|"]
    for k in ("duration", "motion_first_1s", "motion_median", "still_stretches", "loop_similarity", "lufs",
              "brightness_first_0_5s", "opening_db", "words_heard"):
        lines.append(f"| {k} | {r[k]} |")
    lines += ["", "## À corriger"] + ([f"- {n}" for n in r["notes"]] or ["- rien de bloquant"])
    p = CONTROLE / f"{short}.md"
    p.write_text("\n".join(lines) + "\n", "utf-8")
    (CONTROLE / f"{short}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return p


def run(short: str) -> dict:
    video = RENDERS / f"{short}.mp4"
    bp = BRIEFS / f"{short}.json"
    b = briefs.load(bp) if bp.exists() else None
    r = check(video, b)
    report(short, r, video)
    print(f"  QC {short} : {r['score']}/10" + "".join(f"\n    - {n}" for n in r["notes"]))
    return r


def main() -> None:
    shorts = sys.argv[1:] or sorted(p.stem for p in RENDERS.glob("*.mp4") if not p.stem.endswith("_draft"))
    for s in shorts:
        run(s)


if __name__ == "__main__":
    main()
