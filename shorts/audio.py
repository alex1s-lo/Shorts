"""Écoute un Short : sépare voix / musique / batterie, trouve le tempo, les temps forts, et regarde si le
montage tombe sur la musique. Sert à l'étude (pc/study.py) : on n'y garde jamais le son, seulement des
mesures et une image (son.png) que l'agent peut « lire ».

Séparation : Demucs (htdemucs) comme shorts/voice.py. Sans Demucs, on se contente du son complet.
Tout le calcul n'utilise que numpy (installé avec Demucs/torch).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

SR = 22050
HOP = 512  # ~23 ms par trame
FPS = SR / HOP


def _read(video: Path, sr: int, start: float = 0.0, dur: float | None = None):
    import numpy as np
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", str(video)]
    if dur:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).T.copy()


def separate(video: Path) -> dict | None:
    """{'vocals','drums','bass','other'} -> signal mono à SR, ou None si Demucs manque."""
    try:
        import torch
        from demucs.apply import apply_model
        from . import voice
    except ImportError:
        return None
    import numpy as np
    try:
        model = voice.model()
    except Exception as e:  # noqa: BLE001  (modèle non téléchargeable : on écoute le son complet)
        print("  Demucs indisponible :", e)
        return None
    x = torch.from_numpy(_read(video, model.samplerate))
    ref = x.mean(0)
    mean, std = ref.mean(), ref.std().clamp_min(1e-8)
    with torch.no_grad():
        parts = apply_model(model, ((x - mean) / std)[None], device="cpu", split=True, overlap=0.25,
                            progress=False)[0] * std
    step = model.samplerate / SR
    out = {}
    for i, name in enumerate(model.sources):
        mono = parts[i].mean(0).numpy()
        idx = (np.arange(int(len(mono) / step)) * step).astype(int)
        out[name] = mono[idx]
    return out


def _frames_db(y):
    import numpy as np
    n = len(y) // HOP
    e = (y[: n * HOP].reshape(n, HOP) ** 2).mean(1)
    return 10 * np.log10(e + 1e-10)


def _onset(y):
    import numpy as np
    db = _frames_db(y)
    d = np.diff(db, prepend=db[:1])
    d[d < 0] = 0
    return d


def tempo_beats(env) -> tuple[float | None, list[float]]:
    """Tempo (BPM) par autocorrélation de l'enveloppe d'attaques, puis grille de temps calée au mieux."""
    import numpy as np
    if len(env) < FPS * 4 or env.std() < 1e-6:
        return None, []
    e = env - env.mean()
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    lo, hi = int(FPS * 60 / 180), int(FPS * 60 / 70)
    if hi >= len(ac):
        return None, []
    lag = lo + int(np.argmax(ac[lo:hi]))
    strength = ac[lag] / (ac[0] + 1e-9)
    if strength < 0.1:  # pas de pulsation régulière (son de jeu, parole)
        return None, []
    a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]  # sommet affiné entre deux trames
    lagf = lag + 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) else float(lag)
    phase = max(range(lag), key=lambda p: sum(env[int(round(p + k * lagf))]
                                               for k in range(int((len(env) - p) / lagf))))
    beats = []
    w = max(1, lag // 10)
    for k in range(int((len(env) - phase) / lagf) + 1):  # recale chaque temps sur l'attaque proche (±10 %)
        t = int(round(phase + k * lagf))
        lo2, hi2 = max(0, t - w), min(len(env), t + w + 1)
        if lo2 < hi2:
            beats.append((lo2 + int(np.argmax(env[lo2:hi2]))) / FPS)
    return round(float(60 * FPS / lagf), 1), [round(b, 2) for b in beats]


def analyze(video: Path, cuts: list[float], words: list[dict] | None = None) -> tuple[dict, dict]:
    """Renvoie (mesures pour meta.json, courbes pour l'image)."""
    import numpy as np
    full = _read(video, SR).mean(0)
    st = separate(video)
    curves = {"total": _frames_db(full)}
    if st:
        music = st["drums"] + st["bass"] + st["other"]
        curves["voix"] = _frames_db(st["vocals"])
        curves["musique+jeu"] = _frames_db(music)
        curves["batterie+basse"] = _frames_db(st["drums"] + st["bass"])
        env = _onset(st["drums"] + st["bass"]) + 0.5 * _onset(st["other"])
    else:
        env = _onset(full)
    n = min(len(c) for c in curves.values())
    curves = {k: v[:n] for k, v in curves.items()}
    dur = n / FPS
    bpm, beats = tempo_beats(env[:n])
    peak = curves["total"].max()

    def on(name, thr=-30):  # présent si à moins de `thr` dB du maximum général
        return curves[name] > peak + thr

    def secs(mask):
        return round(float(mask.sum() / FPS), 1)

    m: dict = {"audio_analyzed": True, "stems": bool(st)}
    if st:
        v, mu, dr = on("voix"), on("musique+jeu"), on("batterie+basse", -24)
        m.update({
            "voice_seconds": secs(v), "voice_ratio": round(float(v.mean()), 2),
            "voice_first_s": round(float(np.argmax(v) / FPS), 2) if v.any() else None,
            "beat_seconds": secs(dr), "beat_ratio": round(float(dr.mean()), 2),
            "beat_from_start": bool(dr[: int(FPS)].any()),  # rythme (batterie/basse) dès la 1re seconde
            "voice_vs_music_db": round(float(np.median(curves["voix"][v]) - np.median(curves["musique+jeu"][mu]))
                                       if v.any() and mu.any() else 0, 1),
        })
        # voix présente mais Whisper trouve peu de mots distincts : souvent une chanson (paroles du son)
        if words is not None and v.any():
            m["voice_is_probably_singing"] = bool(len({w["w"].lower() for w in words}) < 0.6 * len(words)
                                                 or secs(v) > 2 * sum(w["end"] - w["start"] for w in words) + 2)
    m["bpm"] = bpm
    if beats and cuts:
        near = [min(abs(c - b) for b in beats) for c in cuts]
        m["cuts_on_beat_ratio"] = round(sum(d <= 0.09 for d in near) / len(near), 2)
    # temps forts : les 5 plus grosses attaques (drop, explosion, bruitage) espacées d'au moins 1 s
    order = np.argsort(-env[:n])
    hits: list[float] = []
    for i in order:
        t = i / FPS
        if all(abs(t - h) > 1 for h in hits):
            hits.append(round(float(t), 2))
        if len(hits) == 5:
            break
    m["audio_hits_s"] = sorted(hits)
    silent = curves["total"] < peak - 40
    m["dead_air_seconds"] = secs(silent)
    m["sound_in_first_0_5s_db"] = round(float(curves["total"][: int(FPS / 2)].max() - peak), 1)
    # boucle : le son de la fin ressemble-t-il à celui du début (même niveau) ?
    k = int(FPS)
    m["loop_level_gap_db"] = round(float(abs(np.median(curves["total"][-k:]) - np.median(curves["total"][:k]))), 1)
    if words:
        m["words_per_second"] = round(len(words) / max(dur, 1), 2)
        m["first_word_s"] = round(words[0]["start"], 2)
    return m, {"curves": curves, "beats": beats, "cuts": cuts, "dur": dur,
               "words": [(w["start"], w["w"]) for w in (words or [])]}


def picture(data: dict, out: Path, px_per_s: int = 40) -> Path:
    """Dessine son.png : une bande par piste (voix, musique+jeu, batterie+basse, total), coupes du montage en
    rouge, temps de la musique en traits gris, une graduation par seconde, mots prononcés en jaune."""
    import numpy as np
    curves, dur = data["curves"], data["dur"]
    W, lane = max(200, int(dur * px_per_s)), 60
    H = lane * len(curves) + 14
    img = np.full((H, W, 3), 18, np.uint8)
    colors = {"voix": (90, 200, 255), "musique+jeu": (120, 230, 120), "batterie+basse": (255, 170, 60),
              "total": (220, 220, 220)}
    peak = max(c.max() for c in curves.values())
    for li, (name, c) in enumerate(curves.items()):
        y0 = li * lane
        img[y0 + lane - 1, :] = 60
        cols = (np.arange(W) * len(c) / W).astype(int)
        h = np.clip((c[cols] - (peak - 50)) / 50, 0, 1) * (lane - 4)
        for x in range(W):
            img[y0 + lane - 2 - int(h[x]): y0 + lane - 2, x] = colors.get(name, (200, 200, 200))
    for b in data["beats"]:
        x = int(b * px_per_s)
        if x < W:
            img[:: 3, x] = (110, 110, 110)
    for c in data["cuts"]:
        x = int(c * px_per_s)
        if x < W:
            img[:, max(0, x - 1): x + 1] = (230, 40, 40)
    for t, _ in data["words"]:
        x = int(t * px_per_s)
        if x < W:
            img[H - 14: H - 8, x] = (255, 230, 0)
    for s in range(int(dur) + 1):
        x = s * px_per_s
        if x < W:
            img[H - 6:, x] = 255 if s % 5 == 0 else 150
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                    "-i", "-", "-frames:v", "1", str(out)], input=img.tobytes(), check=True)
    return out
