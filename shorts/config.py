"""Chemins locaux du PC. Surcharge possible par la variable SHORTS_DIR."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = Path(os.environ.get("SHORTS_DIR", r"D:\FortniteShorts" if os.name == "nt" else ROOT / "work"))
SOURCES = WORK / "sources"      # vidéos longues, jamais dans git
RENDERS = WORK / "renders"      # Shorts finis, jamais dans git
ANALYSIS = ROOT / "analysis"    # léger, versionné : lu par Claude
BRIEFS = ROOT / "briefs"        # écrit par Claude, versionné
VOICE = WORK / "voix"          # voix off enregistrées (vo_<short>.m4a), jamais dans git
MUSIC = WORK / "musique"       # musiques libres de droits (bibliothèque audio YouTube), jamais dans git
