"""Lecture et vérification des briefs (briefs/<short>.json). Format : docs/BRIEF.md

python -m shorts.brief check [fichiers...]   vérifie tous les briefs (ou ceux donnés)
"""
from __future__ import annotations

import re
import json
import sys
from datetime import date
from pathlib import Path

from shorts import catalog
from shorts.config import ANALYSIS, BRIEFS, ROOT
from shorts.seasons import label

SERIES = {"souvenir", "devine", "disparu", "premier", "moment", "journee", "classement", "tendance", "autre"}
LAYOUTS = {"blur", "fill", "versus"}  # versus : deux images empilées (OLD vs NEW, docs/ETUDE.md)
TRACKS = ("top", "bottom")
LOOKS = {"clean", "vhs"}
POSITIONS = {"top", "middle", "bottom"}
STYLES = {"hook", "plain", "question", "caption", "big", "pop", "tiktok", "label"}
SFX_TYPES = {"whoosh", "hit", "boom", "riser", "ding", "click", "tape"}


class BriefError(ValueError):
    pass


def load(path: Path) -> dict:
    b = json.loads(Path(path).read_text("utf-8"))
    b.setdefault("short", Path(path).stem)
    return normalize(b)


# Pseudo en haut à gauche (liste d'escouade / nom du joueur dans le HUD de 2018-2019).
DEFAULT_HIDE = [{"x": 0.0, "y": 0.0, "w": 0.26, "h": 0.14}]


def normalize(b: dict) -> dict:
    """Valeurs par défaut + raccourcis (hook, end_question) convertis en `texts`."""
    b = dict(b)
    b.setdefault("layout", "blur")
    b.setdefault("look", "clean")
    b.setdefault("zooms", [])
    b.setdefault("game_crop", {})
    # Choix de l'utilisateur (13/12/2026) : jamais sa voix, jamais son pseudo.
    b.setdefault("voice", "remove")          # remove : voix retirées du son du jeu ; keep : son brut
    b.setdefault("hide", [dict(h) for h in DEFAULT_HIDE])  # zones floutées (fractions de l'image source)
    b["segments"] = [{"speed": 1.0, "hold": 0.0, **s} for s in b.get("segments", [])]
    for sg in b["segments"]:  # montage : un passage peut venir d'une autre vidéo (`id` du passage)
        sg.setdefault("id", b.get("id"))
        sg.setdefault("source", b.get("source") if sg["id"] == b.get("id") else f'{sg["id"]}.mp4')
    if b.get("beat"):
        snap_to_beat(b)
    texts = [dict(t) for t in b.get("texts", [])]
    if b.get("hook", {}).get("text"):
        h = b["hook"]
        texts.insert(0, {"text": h["text"], "start": 0, "end": h.get("until", 3), "pos": "top", "style": "hook"})
    total = timeline_length(b)
    offs = {k: 0.0 for k in (*TRACKS, None)}
    for sg in b["segments"]:  # étiquette par passage (« 11 h 02 · le bus », « #3 »…)
        d = (sg["end"] - sg["start"]) / sg["speed"] + sg["hold"]
        off = offs[sg.get("track") if b["layout"] == "versus" else None]
        if sg.get("label"):
            texts.append({"text": sg["label"], "start": round(off, 2), "end": round(off + d, 2),
                          "pos": sg.get("label_pos", "bottom" if b["layout"] == "fill" else "middle"),
                          "style": "plain"})
        offs[sg.get("track") if b["layout"] == "versus" else None] = off + d
    if b.get("end_question"):
        q = b["end_question"]
        q = {"text": q} if isinstance(q, str) else q
        dur = q.get("dur", 2.5)
        texts.append({"text": q["text"], "start": max(0, total - dur), "end": total, "pos": "top", "style": "question"})
    for t in texts:
        t.setdefault("start", 0)
        t.setdefault("end", total)
        t.setdefault("pos", "top")
        t.setdefault("style", "plain")
    b["texts"] = texts
    b["_total"] = total
    if b.get("badge") == "auto" or (isinstance(b.get("badge"), dict) and b["badge"].get("text") == "auto"):
        b["badge"] = auto_badge(b)
    elif isinstance(b.get("badge"), str):
        b["badge"] = {"text": b["badge"]}
    return b


def snap_to_beat(b: dict) -> None:
    """`beat: {bpm, offset}` : décale (d'au plus un demi-temps) la fin de chaque passage pour que chaque coupe
    tombe sur un temps du son ajouté dans l'appli (le son doit démarrer à 0 s du Short, à `offset` près)."""
    period = 60 / b["beat"]["bpm"]
    off = b["beat"].get("offset", 0.0)
    every = b["beat"].get("every", 1)  # 2 = sur un temps sur deux, 4 = sur chaque mesure
    t = 0.0
    for sg in b["segments"][:-1]:
        t += (sg["end"] - sg["start"]) / sg["speed"] + sg["hold"]
        grid = period * every
        target = off + round((t - off) / grid) * grid
        delta = target - t
        if abs(delta) <= grid / 2 and (sg["end"] - sg["start"]) / sg["speed"] + delta > 0.3:
            if sg["hold"] and sg["hold"] + delta >= 0:
                sg["hold"] = round(sg["hold"] + delta, 3)
            else:
                sg["end"] = round(sg["end"] + delta * sg["speed"], 3)
            t = target


def seg_len(s: dict) -> float:
    return (s["end"] - s["start"]) / s.get("speed", 1.0) + s.get("hold", 0.0)


def timeline_length(b: dict) -> float:
    if b.get("layout") == "versus":  # deux pistes jouées en même temps : la plus longue
        return round(max([sum(seg_len(s) for s in b.get("segments", []) if s.get("track") == k)
                          for k in TRACKS] or [0]), 3)
    return round(sum(seg_len(s) for s in b.get("segments", [])), 3)


def auto_badge(b: dict) -> dict | None:
    v = catalog.get(b.get("id", ""))
    d = b.get("played_date") or (v or {}).get("upload_date") or (v or {}).get("played_date_guess")
    if not d:
        return None
    d = date.fromisoformat(d)
    mois = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    return {"text": label(d), "vhs_date": f"{mois[d.month - 1]}. {d.day:02d} {d.year}"}


# Les Shorts sont en anglais (choix de l'utilisateur, 13/12/2026) : on bloque le français à l'écran.
_FR = re.compile(r"[éèêàùçœ]|\b(le|la|les|des|une|est|c'est|tu|je|j'ai|mon|ma|mes|pas|avec|pour|qui|quand|"
                 r"jamais|toujours|saison|partie|encore|aussi|ce|cette)\b", re.I)


def french_bits(text: str) -> list[str]:
    return sorted({m.group(0).lower() for m in _FR.finditer(text or "")})


def speech_in_segments(b: dict) -> list[str]:
    """Phrases de la transcription (analysis/<id>/transcription.txt) qui tombent dans les passages choisis."""
    out = []
    for vid in dict.fromkeys(sg.get("id") or b.get("id", "?") for sg in b.get("segments", [])):
        t = ANALYSIS / str(vid) / "transcription.txt"
        if not t.exists():
            continue
        segs = [sg for sg in b.get("segments", []) if (sg.get("id") or b.get("id")) == vid]
        for line in t.read_text("utf-8").splitlines():
            m = re.match(r"\[(\d+(?:\.\d+)?)s\]\s*(.+)", line)
            if m and len(m.group(2).strip()) > 2:
                ts = float(m.group(1))
                if any(sg["start"] - 0.5 <= ts <= sg["end"] for sg in segs):
                    out.append(f"{vid} {ts:.0f} s « {m.group(2).strip()[:30]} »")
    return out


# Mots passe-partout : du texte qui ne parle pas de l'image = ça se voit que c'est fabriqué.
FILLER = re.compile(r"^(wait\W*|watch this\W*|you won'?t believe.*|insane\W*|crazy\W*|bro\W*|no way\W*|"
                    r"what just happened\W*|let'?s go\W*|omg\W*)$", re.I)


def viewer_warnings(b: dict) -> list[str]:
    """Le test du scrolleur (docs/PLAYBOOK.md) : un seul texte à lire à la fois, pas de remplissage,
    pas d'info répétée."""
    w = []
    shown = [t for t in b.get("texts", []) if t.get("style") not in ("caption", "question")]
    narr = b.get("narration", [])
    for n in narr:
        for t in shown:
            if t.get("start", 0) < n["end"] - 0.1 and n["start"] < t.get("end", 0) - 0.1:
                w.append(f"« {n['text'][:25]} » s'affiche en même temps que « {t['text'][:25]} » : "
                         "deux phrases à lire à la fois, le spectateur n'en lit aucune (en garder une)")
        if FILLER.match(n.get("text", "").strip()):
            w.append(f"« {n['text']} » : texte passe-partout ; écrire ce que l'image montre, ou rien")
    badge = (b.get("badge") or {}).get("text", "") if isinstance(b.get("badge"), dict) else ""
    for n in narr:
        bits = {x for x in re.findall(r"\b(?:season \w+|20\d\d)\b", n.get("text", "").lower())}
        rest = re.sub(r"\b(?:season \w+|20\d\d)\b|[^\w\s]", "", n.get("text", "").lower()).split()
        if bits and all(x in badge.lower() for x in bits) and len(rest) <= 1:
            w.append(f"« {n['text']} » répète le badge (« {badge} ») : inutile")
    return w


def check(b: dict, others: list[dict] | None = None) -> tuple[list[str], list[str]]:
    """(erreurs bloquantes, avertissements)."""
    err, warn = [], []
    for k in ("id", "source", "segments"):
        if not b.get(k):
            err.append(f"champ manquant : {k}")
    if b.get("layout") not in LAYOUTS:
        err.append(f"layout inconnu : {b.get('layout')} (choix : {sorted(LAYOUTS)})")
    if b.get("layout") == "versus":
        tr = [s.get("track") for s in b.get("segments", [])]
        if any(t not in TRACKS for t in tr) or not all(k in tr for k in TRACKS):
            err.append("layout versus : chaque passage a `track` top ou bottom, et il en faut au moins un de chaque")
        vs = b.get("versus") or {}
        if not (vs.get("top") and vs.get("bottom")):
            warn.append("layout versus sans étiquettes `versus.top` / `versus.bottom` (ex. SEASON 3 / SEASON 5) : "
                        "le spectateur doit savoir lequel est lequel en 0,5 s")
        if b.get("beat"):
            err.append("`beat` n'est pas géré en layout versus")
    if b.get("look") not in LOOKS:
        err.append(f"look inconnu : {b.get('look')} (choix : {sorted(LOOKS)})")
    if b.get("series") and b["series"] not in SERIES:
        warn.append(f"série inconnue : {b['series']} (connues : {sorted(SERIES)})")
    if not b.get("series"):
        warn.append("pas de `series` : impossible d'apprendre quel format marche")
    durs: dict = {}
    for i, s in enumerate(b.get("segments", [])):
        vid = s.get("id") or b.get("id", "?")
        if vid not in durs:
            a = ANALYSIS / str(vid) / "analysis.json"
            durs[vid] = json.loads(a.read_text("utf-8")).get("duration") if a.exists() else None
        dur = durs[vid]
        if s["end"] <= s["start"]:
            err.append(f"segment {i} : fin <= début")
        if dur and s["end"] > dur + 0.01:
            err.append(f"segment {i} : fin {s['end']} > durée de la source {dur}")
        if not 0.25 <= s.get("speed", 1) <= 4:
            err.append(f"segment {i} : vitesse hors de [0.25, 4]")
    total = b.get("_total") or timeline_length(b)
    if total > 180:
        err.append(f"durée {total:.1f} s > 180 s (limite Shorts)")
    elif total > 60:
        warn.append(f"durée {total:.1f} s : long pour un Short, à justifier")
    elif total < 7:
        warn.append(f"durée {total:.1f} s : très court")
    for t in b.get("texts", []):
        if t.get("pos") not in POSITIONS:
            err.append(f"texte « {t.get('text')} » : pos inconnue {t.get('pos')}")
        if t.get("style") not in STYLES:
            err.append(f"texte « {t.get('text')} » : style inconnu {t.get('style')}")
        if t["end"] <= t["start"]:
            err.append(f"texte « {t['text']} » : fin <= début")
        if len(t.get("text", "")) > 70:
            warn.append(f"texte long ({len(t['text'])} car.) : « {t['text'][:30]}… »")
        if any(ord(c) > 0x2FFF for c in t.get("text", "")):
            warn.append(f"emoji/symbole dans « {t['text'][:30]} » : ffmpeg ne l'affichera pas en couleur")
    hooks = [t for t in b.get("texts", []) if t.get("style") == "hook"]
    if hooks and len(hooks[0]["text"].split()) > 10:
        warn.append(f"hook de {len(hooks[0]['text'].split())} mots : un hook se lit en 1 s (8 mots max)")
    for x in b.get("sfx", []):
        if x.get("type") not in SFX_TYPES:
            err.append(f"sfx inconnu : {x.get('type')} (choix : {sorted(SFX_TYPES)})")
        elif x.get("at", 0) > total:
            err.append(f"sfx à {x['at']} s après la fin")
    if b.get("ending") and b["ending"] not in ("question", "boucle", "sèche"):
        err.append("`ending` doit être question, boucle ou sèche (sert à l'apprentissage : shorts/policy.py)")
    for n in b.get("narration", []):
        if not (0 <= n.get("start", -1) < n.get("end", -1) <= total + 0.01):
            err.append(f"narration hors du Short ou start >= end : « {n.get('text', '')[:30]} »")
        elif len(n.get("text", "").split()) / (n["end"] - n["start"]) > 3.2:
            warn.append(f"narration trop rapide (> 3 mots/s) : « {n['text'][:30]} » ; les Shorts qui marchent "
                        "sont à 2-3 mots/s (docs/ETUDE.md)")
    warn += viewer_warnings(b)
    if b.get("idee"):
        box = ROOT / "docs" / "BOITE_A_IDEES.md"
        if box.exists() and f"| {b['idee']} |" not in box.read_text("utf-8"):
            warn.append(f"idee {b['idee']} absente de docs/BOITE_A_IDEES.md")
    if b.get("beat") and not b.get("sound_in_app") and not b.get("music"):
        warn.append("`beat` sans `sound_in_app` : sur quel son le montage est-il calé ?")
    # Relance du regard : un changement (coupe, zoom, texte, tremblement, flash, bruitage) au moins toutes les 4 s
    ev, ts = [0.0, total], {}
    for sg in b.get("segments", []):  # en versus, chaque piste a ses propres coupes
        k = sg.get("track") if b.get("layout") == "versus" else None
        ts[k] = ts.get(k, 0.0) + seg_len(sg)
        ev.append(ts[k])
    ev += [z["at"] for z in b.get("zooms", [])] + [t_["start"] for t_ in b.get("texts", [])]
    ev += [k["at"] for k in b.get("shakes", [])] + [x["at"] for x in b.get("sfx", [])]
    ev += [f if isinstance(f, (int, float)) else f["at"] for f in b.get("flashes", [])]
    # le texte mot à mot change en continu pendant une narration
    ev += [n["start"] + k for n in b.get("narration", []) for k in range(int(n["end"] - n["start"]) + 1)]
    ev = sorted(e for e in ev if 0 <= e <= total)
    gaps = [(a, c) for a, c in zip(ev, ev[1:]) if c - a > 4.0]
    for a, c in gaps:
        warn.append(f"rien ne change entre {a:.1f} et {c:.1f} s ({c - a:.1f} s) : risque de swipe "
                    "(coupe, zoom, texte ou effet toutes les 2-4 s)")
    if not hooks and not any(n.get("start", 9) <= 0.5 for n in b.get("narration", [])):
        warn.append("pas de hook texte au début (ni narration dès 0,5 s)")
    elif hooks and hooks[0]["start"] > 0.5:
        warn.append("le hook arrive après 0,5 s")
    for z in b.get("zooms", []):
        if z["at"] > total:
            err.append(f"zoom à {z['at']} s après la fin ({total:.1f} s)")
    if b.get("badge") is None and "badge" in b:
        warn.append("badge auto impossible : pas de date (catalogue ou `played_date`)")
    if b.get("series") == "devine" and b.get("badge"):
        err.append("série « devine » avec un badge de saison : ça donne la réponse dès le début")
    vo = b.get("voiceover") or {}
    if vo.get("script") and not vo.get("file"):
        warn.append(f"voix off écrite mais pas encore enregistrée : « {vo['script'][:40]}… »")
    if vo.get("file") and vo.get("at", 0) > total:
        err.append("voix off qui commence après la fin")
    mu = b.get("music") or {}
    if mu.get("file") and total > 60:
        err.append("musique + plus de 60 s : un Short de plus d'une minute avec une réclamation Content ID est bloqué")
    if mu.get("file") and not mu.get("source") and not mu.get("credit"):
        warn.append("musique sans `source` : noter d'où elle vient (ex. « Bibliothèque audio YouTube, licence libre »)")
    if b.get("voice") not in ("remove", "mute", "keep"):
        err.append(f"voice inconnu : {b.get('voice')} (remove | mute | keep)")
    if b.get("voice") == "keep":
        spoken = speech_in_segments(b)
        if spoken:
            err.append(f"voice: keep mais on parle dans le passage ({spoken[0]}…) : choisir remove ou mute, "
                       "ou un autre passage")
    if b.get("voice") == "mute" and not b.get("sound_in_app") and not mu:
        warn.append("voice: mute sans musique ni son à ajouter dans l'appli : le Short serait muet")
    for h in b.get("hide", []):
        if not all(0 <= h.get(k, -1) <= 1 for k in ("x", "y", "w", "h")):
            err.append(f"zone `hide` invalide : {h} (x, y, w, h entre 0 et 1)")
    if not any(h.get("x", 1) <= 0.02 and h.get("y", 1) <= 0.02 for h in b.get("hide", [])):
        warn.append("le coin haut gauche (pseudo) n'est plus flouté : vérifier qu'aucun pseudo n'est lisible")
    if b.get("lang", "en") == "en":
        caps = b.get("captions") if isinstance(b.get("captions"), list) else []
        for where, txt in ([("texte", t.get("text", "")) for t in b.get("texts", [])]
                           + [("sous-titre", c.get("text", "")) for c in caps]
                           + [("narration", n.get("text", "")) for n in b.get("narration", [])]
                           + [("titre", b.get("title") or ""), ("description", b.get("description") or "")]):
            fr = french_bits(txt)
            if fr:
                err.append(f"{where} en français ? « {txt[:40]} » ({', '.join(fr[:4])}) : les Shorts sont en anglais")
    if mu and not mu.get("file") and mu.get("mood") not in ("nostalgie", "epique", "fun", "tension", "chill") \
            and not mu.get("track"):
        err.append("music.mood : nostalgie, epique, fun, tension ou chill (catalogue data/musique.json)")
    if not b.get("sound_in_app") and not mu:
        warn.append("pas de musique : mettre `music: {\"mood\": ...}` (intégrée au fichier, docs/MUSIQUE.md)")
    if not b.get("title"):
        warn.append("pas de titre")
    else:
        from shorts.titles import title_warnings
        warn += title_warnings(b["title"])
    for o in others or []:
        if o.get("short") == b.get("short"):
            continue
        if b.get("title") and o.get("title", "").strip().lower() == b["title"].strip().lower():
            err.append(f"titre identique à {o['short']} (contenu répétitif)")
        oh = [t["text"].lower() for t in o.get("texts", []) if t.get("style") == "hook"]
        if hooks and hooks[0]["text"].lower() in oh:
            err.append(f"hook identique à {o['short']} (contenu répétitif)")
    return err, warn


def all_briefs() -> list[dict]:
    out = []
    for p in sorted(BRIEFS.glob("*.json")):
        try:
            out.append(load(p))
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            print(f"{p.name} : illisible ({e})")
    return out


def main() -> int:
    args = sys.argv[1:]
    if args and args[0] == "check":
        args = args[1:]
    paths = [Path(a) for a in args] or sorted(BRIEFS.glob("*.json"))
    others = all_briefs()
    bad = 0
    for p in paths:
        b = load(p)
        err, warn = check(b, others)
        print(f"{'ERREUR' if err else 'ok':6} {p.name}  ({b['_total']:.1f} s)")
        for e in err:
            print("   ✗", e)
        for w in warn:
            print("   !", w)
        bad += bool(err)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
