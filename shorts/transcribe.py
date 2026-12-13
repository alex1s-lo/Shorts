"""Transcription mot à mot (facultative) avec faster-whisper, sur le PC.

pip install faster-whisper     (le modèle se télécharge au premier usage)
Sans faster-whisper, les fonctions renvoient None et le reste du pipeline continue.
Modèle par défaut « small » (bon compromis sur CPU) ; SHORTS_WHISPER=medium pour plus de précision.
"""
from __future__ import annotations

import os
from pathlib import Path

_model = None


def available() -> bool:
    try:
        import faster_whisper  # noqa: F401
        return True
    except ImportError:
        return False


def words(media: Path, language: str | None = None, task: str = "transcribe") -> list[dict] | None:
    """[{"w": "mot", "start": 1.2, "end": 1.5}, ...] ou None si indisponible."""
    global _model
    if not available():
        return None
    from faster_whisper import WhisperModel
    if _model is None:
        _model = WhisperModel(os.environ.get("SHORTS_WHISPER", "small"),
                              device=os.environ.get("SHORTS_WHISPER_DEVICE", "cpu"), compute_type="int8")
    segs, _info = _model.transcribe(str(media), language=language, task=task, word_timestamps=True, vad_filter=True)
    out = []
    for s in segs:
        for w in s.words or []:
            out.append({"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)})
    return out


def as_text(ws: list[dict], gap: float = 1.0) -> str:
    """Texte lisible avec horodatage à chaque pause, pour l'agent."""
    lines, cur, t0, last = [], [], None, -9.0
    for w in ws:
        if cur and w["start"] - last > gap:
            lines.append(f"[{t0:.1f}s] " + " ".join(cur))
            cur = []
        if not cur:
            t0 = w["start"]
        cur.append(w["w"])
        last = w["end"]
    if cur:
        lines.append(f"[{t0:.1f}s] " + " ".join(cur))
    return "\n".join(lines)
