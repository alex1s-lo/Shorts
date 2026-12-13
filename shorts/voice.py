"""Retire les voix (la tienne, celles de tes potes) du son d'un passage, en gardant le son du jeu.

Séparation de sources avec Demucs (modèle « htdemucs », sur le processeur) : on garde tout sauf la
piste « vocals ». Choix de l'utilisateur (13/12/2026) : on ne doit jamais entendre sa voix.
Installation sur le PC : pip install demucs soundfile (le modèle, ~80 Mo, se télécharge au 1er usage).
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

_model = None


def available() -> bool:
    try:
        import demucs  # noqa: F401
        import soundfile  # noqa: F401
        import torch  # noqa: F401
        return True
    except ImportError:
        return False


def model():
    """Charge une seule fois le modèle Demucs (htdemucs par défaut, variable SHORTS_DEMUCS)."""
    global _model
    if _model is None:
        from demucs.pretrained import get_model
        _model = get_model(os.environ.get("SHORTS_DEMUCS", "htdemucs"))
        _model.eval()
    return _model


def remove(src: Path, start: float, dur: float, out: Path) -> Path:
    """Écrit dans `out` le son de src[start:start+dur] sans les voix (wav 44,1 kHz stéréo)."""
    import soundfile as sf
    import torch
    from demucs.apply import apply_model

    out.parent.mkdir(parents=True, exist_ok=True)
    raw = out.with_suffix(".raw.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
                    "-vn", "-ac", "2", "-ar", "44100", str(raw)], check=True)
    _model = model()
    data, sr = sf.read(str(raw), always_2d=True, dtype="float32")
    x = torch.from_numpy(data.T.copy())
    ref = x.mean(0)
    mean, std = ref.mean(), ref.std().clamp_min(1e-8)
    with torch.no_grad():
        parts = apply_model(_model, ((x - mean) / std)[None], device="cpu", split=True, overlap=0.25,
                            progress=False)[0]
    parts = parts * std + mean
    keep = [i for i, name in enumerate(_model.sources) if name != "vocals"]
    rest = parts[keep].sum(0)
    sf.write(str(out), rest.T.numpy(), sr)
    raw.unlink(missing_ok=True)
    return out
