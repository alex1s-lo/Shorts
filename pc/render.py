"""PC : monte un Short à partir d'un brief (briefs/<short>.json). Format : docs/BRIEF.md

python pc/render.py                       tous les briefs pas encore rendus
python pc/render.py briefs/x_01.json      un brief précis (re-rendu forcé)
Options : --draft (540x960 rapide, pour vérifier), --force (tout refaire)

Pour chaque Short : renders/<short>.mp4 + renders/<short>.jpg (planche de contrôle : 0,2 s, 1 s, 2 s, 3 s,
milieu, fin) que l'agent DOIT regarder avant de proposer la publication.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shorts import brief as briefs, media, queue, transcribe  # noqa: E402
from shorts.config import BRIEFS, MUSIC, RENDERS, SOURCES, VOICE  # noqa: E402

W, H = 1080, 1920
# Zones sûres (TikTok / Reels / Shorts) : rien d'important au-dessus de 210 px ni sous 1600 px,
# ni dans les 140 px de droite entre 900 et 1700 px (boutons j'aime / commentaires).
TOP_Y, BOTTOM_LIMIT = 250, 1560
STYLE = {  # taille, couleur, bordure, fond (None = texte détouré, sinon couleur de la boîte)
    "hook": (82, "white", 8, None), "big": (108, "white", 9, None), "plain": (56, "white", 6, None),
    "question": (74, "0xFFE14D", 8, None), "caption": (66, "white", 7, None),
    "pop": (96, "white", 9, None),            # 1-2 mots, gros, au centre (sous-titres « mot à mot »)
    "tiktok": (62, "black", 0, "white"),      # texte noir sur bandeau blanc, le style natif de TikTok
    "label": (54, "white", 0, "black@0.75"),  # bandeau noir discret (étiquettes, contexte)
}
ANIMATED = {"hook", "big", "pop", "question", "caption", "tiktok"}
TMP = Path(tempfile.mkdtemp(prefix="shorts_"))
_n = 0


def textfile(s: str) -> str:
    global _n
    _n += 1
    p = TMP / f"t{_n}.txt"
    p.write_text(s, "utf-8")
    return media.esc(str(p))


def drawtext(text: str, x: str, y: float | str, size: int, color: str, border: int, start: float, end: float,
             mono: bool = False, box: bool | str = False, anim: bool = False) -> str:
    """anim : le texte « pop » à son apparition (fondu 0,08 s + petite montée de 22 px en 0,12 s)."""
    boxcolor = box if isinstance(box, str) else "black@0.55"
    boxo = f":box=1:boxcolor={boxcolor}:boxborderw=18" if box else ""
    if anim:
        y = f"'{y}+22*max(0,1-(t-{start:.2f})/0.12)'"
        boxo += f":alpha='min(1,max(0,(t-{start:.2f})/0.08))'"
    return (f"drawtext=textfile='{textfile(text)}'{media.font_opt(mono)}:fontsize={size}:fontcolor={color}:"
            f"borderw={border}:bordercolor=black{boxo}:x={x}:y={y}:enable='between(t,{start:.2f},{end:.2f})'")


def wrap(text: str, width: int) -> list[str]:
    return textwrap.wrap(text, width, break_on_hyphens=False, break_long_words=False) or [""]


def balanced(text: str, width: int) -> list[str]:
    """Même nombre de lignes que le retour à la ligne normal, mais lignes de longueurs proches."""
    best = wrap(text, width)
    for w in range(width - 1, 5, -1):
        cand = wrap(text, w)
        if len(cand) > len(best) or max(map(len, cand)) > w:
            break
        best = cand
    return best


def lines_for(text: str, size: int) -> list[str]:
    width = max(8, int(980 / (size * 0.56)))
    out = []
    for para in text.split("\n"):
        out += balanced(para, width)
    return out


def text_block(t: dict, middle_y: int, top_y: int, placed: list | None = None) -> list[str]:
    size, color, border, box = STYLE[t["style"]]
    size = int(size * t.get("scale", 1))
    lines = lines_for(t["text"].upper() if t["style"] == "pop" else t["text"], size)
    lh = int(size * (1.45 if box else 1.2))
    anim = t.get("anim", t["style"] in ANIMATED)
    if t["pos"] == "top":
        y0 = top_y
    elif t["pos"] == "middle":
        y0 = middle_y
    else:
        y0 = BOTTOM_LIMIT - lh * len(lines)
    h = lh * len(lines)
    if placed is not None:  # deux textes visibles en même temps au même endroit : on les empile
        moved = True
        while moved:
            moved = False
            for (a, e, y, hh) in placed:
                if a < t["end"] and t["start"] < e and y < y0 + h and y0 < y + hh:
                    y0 = (y - h - 12) if t["pos"] == "bottom" else (y + hh + 12)
                    moved = True
        placed.append((t["start"], t["end"], y0, h))
    return [drawtext(ln, "(w-text_w)/2", y0 + i * lh, size, color, border, t["start"], t["end"],
                     box=box or False, anim=anim) for i, ln in enumerate(lines)]


def zoom_expr(zooms: list[dict], shakes: list[dict] | None = None) -> str:
    """Punch-in : montée rapide (0,1 s) puis tenue, comme un zoom de monteur (pas un saut sec)."""
    e = "1"
    for z in zooms:
        a, d, s = z["at"], z.get("dur", 0.8), z.get("scale", 1.15)
        e = f"if(between(it,{a},{a + d}),1+({s}-1)*min(1,(it-{a})/0.1),{e})"
    for k in shakes or []:  # il faut un peu de marge pour secouer l'image
        a, d = k["at"], k.get("dur", 0.35)
        e = f"if(between(it,{a},{a + d}),max(1.07,{e}),{e})"
    return e


def shake_expr(shakes: list[dict], axis: str) -> str:
    """Tremblement d'impact (kill, explosion) : oscillation qui s'amortit."""
    e = "0"
    f = 71 if axis == "x" else 53
    for k in shakes:
        a, d, amp = k["at"], k.get("dur", 0.35), k.get("amp", 18)
        e = f"if(between(it,{a},{a + d}),{amp}*sin((it-{a})*{f})*(1-(it-{a})/{d}),{e})"
    return e


SFX = {  # bruitages synthétisés (aucun droit d'auteur) : son, durée
    "whoosh": ("anoisesrc=d=0.45:c=pink:a=0.9,highpass=f=500,lowpass=f=5000,"
               "afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.15", 0.45),
    "hit": ("aevalsrc='0.9*sin(2*PI*(38+70*exp(-18*t))*t)*exp(-7*t)':d=0.7", 0.7),
    "boom": ("aevalsrc='sin(2*PI*(30+90*exp(-10*t))*t)*exp(-3.5*t)':d=1.4", 1.4),
    "riser": ("aevalsrc='0.5*sin(2*PI*(150*t+400*t*t))*t':d=1.2,afade=t=out:st=1.1:d=0.1", 1.2),
    "ding": ("aevalsrc='0.45*sin(2*PI*1568*t)*exp(-4*t)+0.2*sin(2*PI*3136*t)*exp(-6*t)':d=1.0", 1.0),
    "click": ("aevalsrc='0.6*sin(2*PI*2400*t)*exp(-90*t)':d=0.08", 0.08),
    "tape": ("aevalsrc='0.5*sin(2*PI*(400-350*t)*t)*(1-t)':d=0.6", 0.6),  # rembobinage / arrêt de cassette
}


def sfx_list(b: dict) -> list[dict]:
    """Bruitages : ceux du brief + automatiques (`auto_sfx`) : whoosh sur les coupes entre deux passages,
    hit sur les zooms, boom sur les tremblements."""
    out = [dict(x) for x in b.get("sfx", [])]
    if b.get("auto_sfx"):
        t = 0.0
        for sg in b["segments"][:-1]:
            t += (sg["end"] - sg["start"]) / sg["speed"] + sg["hold"]
            out.append({"at": max(0, t - 0.3), "type": "whoosh", "gain": 0.35})
        out += [{"at": z["at"], "type": "hit", "gain": 0.6} for z in b["zooms"]]
        out += [{"at": k["at"], "type": "boom", "gain": 0.7} for k in b.get("shakes", [])]
    return [x for x in out if x.get("type") in SFX and x["at"] < b["_total"]]


def atempo(speed: float) -> str:
    parts = []
    while speed < 0.5:
        parts.append("atempo=0.5")
        speed /= 0.5
    while speed > 2.0:
        parts.append("atempo=2.0")
        speed /= 2.0
    parts.append(f"atempo={speed:.4f}")
    return ",".join(parts)


def seg_src(s: dict, default: Path) -> Path:
    """Fichier source d'un passage (montage : passages tirés de plusieurs vidéos)."""
    if not s.get("source"):
        return default
    p = Path(s["source"])
    return p if p.is_absolute() else SOURCES / p


def auto_captions(b: dict, src: Path) -> list[dict]:
    """Sous-titres mot à mot (groupes de 3 mots max) recalés sur la timeline du Short."""
    if not transcribe.available():
        print("  ! sous-titres auto demandés mais faster-whisper absent (pip install faster-whisper)")
        return []
    out, offset = [], 0.0
    for s in b["segments"]:
        wav = TMP / f"seg{offset:.0f}.wav"
        media.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["start"]), "-t", str(s["end"] - s["start"]),
                   "-i", str(seg_src(s, src)), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
        # la voix d'époque est en français ; les Shorts sont en anglais -> Whisper traduit
        task = "translate" if b.get("lang", "en") == "en" and b.get("language", "fr") != "en" else "transcribe"
        ws = transcribe.words(wav, b.get("language", "fr"), task) or []
        pop = b.get("caption_style") == "pop"  # 1-2 mots à la fois, gros : le style des Shorts qui marchent
        maxw, maxd = (2, 0.7) if pop else (3, 1.3)
        group: list[dict] = []
        for w in ws + [None]:
            if w is not None and len(group) < maxw and (not group or w["end"] - group[0]["start"] < maxd):
                group.append(w)
                continue
            if group:
                out.append({"text": " ".join(g["w"] for g in group), "pos": "middle",
                            "style": "pop" if pop else "caption",
                            "start": offset + group[0]["start"] / s["speed"],
                            "end": offset + group[-1]["end"] / s["speed"] + 0.05})
            group = [w] if w is not None else []
        offset += (s["end"] - s["start"]) / s["speed"] + s["hold"]
    return out


USAGE = Path(__file__).resolve().parent.parent / "data" / "musique_usage.json"


def music_for(b: dict) -> dict | None:
    """Musique libre intégrée (shorts/musique.py) : l'ambiance du brief -> une piste, la moins utilisée."""
    import json as _json
    from shorts import musique
    usage = _json.loads(USAGE.read_text("utf-8")) if USAGE.exists() else {}
    used: dict[str, int] = {}
    for s, f in usage.items():
        if s != b.get("short"):
            used[f] = used.get(f, 0) + 1
    mu = musique.resolve(b, MUSIC, used)
    if (b.get("music") or {}) and not mu:
        print("  ! musique demandée mais aucune piste disponible : lancer `python pc/musique.py`")
    if mu and b.get("short"):
        usage[b["short"]] = mu["file"]
        USAGE.write_text(_json.dumps(usage, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return mu


def hide_enable(h: dict) -> str:
    """Zone floutée limitée dans le temps (start/end en secondes du Short) : un pseudo qui n'apparaît qu'un instant."""
    if "start" in h or "end" in h:
        return f":enable='between(t,{float(h.get('start', 0)):.2f},{float(h.get('end', 9999)):.2f})'"
    return ""


def narration_groups(text: str, per: int = 2) -> list[str]:
    """Découpe lisible : une phrase courte (4 mots max) s'affiche entière ; sinon on coupe d'abord à la
    ponctuation, et un morceau de 4 mots max reste entier (« Goodbye, » puis « Tilted Towers. », jamais
    « Goodbye, Tilted » puis « Towers. »). Pas de mot orphelin en fin de phrase."""
    import re as _re
    words = text.split()
    if len(words) <= 4 and len(text) <= 28:
        return [text.strip()]
    clauses = [c.strip() for c in _re.findall(r"[^,.;:!?]+[,.;:!?]*", text) if c.strip()]
    out = []
    for c in clauses:
        w = c.split()
        if len(w) <= 4:
            out.append(c)
            continue
        chunks = [w[i:i + per] for i in range(0, len(w), per)]
        if len(chunks) > 1 and len(chunks[-1]) == 1:
            chunks[-2] += chunks.pop()
        out += [" ".join(x) for x in chunks]
    return out


def narration_texts(b: dict) -> list[dict]:
    """Texte raconté mot à mot (remplace une voix off, qu'on n'a pas) : chaque phrase de `narration`
    {text, start, end} est découpée en groupes de 1-2 mots, gros, au centre, répartis sur [start, end]
    au prorata de la longueur des mots (lecture naturelle, ~2-3 mots/s comme les Shorts qui marchent)."""
    out = []
    for n in b.get("narration") or []:
        words = n["text"].split()
        if not words:
            continue
        groups = narration_groups(n["text"], int(n.get("words", 2)))
        weights = [len(g) + 3 for g in groups]
        t, span = float(n["start"]), float(n["end"]) - float(n["start"])
        for g, wgt in zip(groups, weights):
            d = span * wgt / sum(weights)
            out.append({"text": g, "pos": n.get("pos", "middle"), "style": n.get("style", "pop"),
                        "start": round(t, 3), "end": round(t + d, 3)})
            t += d
    return out


def voiceless(b: dict, src: Path, s: dict) -> Path | None:
    """Son du passage sans les voix (mis en cache). None si Demucs manque : le passage sera muet."""
    from shorts import voice
    from shorts.config import WORK
    out = WORK / "cache" / f"novoice_{s.get('id') or b['id']}_{s['start']:.2f}_{s['end']:.2f}.wav"
    if out.exists():
        return out
    if not voice.available():
        print("  ! Demucs absent (pip install demucs soundfile) : son du jeu COUPÉ pour ne pas entendre ta voix")
        return None
    print(f"  … retrait des voix {s['start']:.1f}-{s['end']:.1f} s")
    try:
        return voice.remove(src, s["start"], s["end"] - s["start"], out)
    except Exception as e:  # modèle non téléchargeable, etc. : on coupe le son plutôt que d'entendre la voix
        print(f"  ! retrait des voix impossible ({e.__class__.__name__}: {str(e)[:80]}) : son du jeu COUPÉ")
        return None


def hide_chain(b: dict, vin: str, sw: int, sh: int, tag: str) -> tuple[str, str]:
    """Pseudo : flou fort sur les zones `hide` (coin haut gauche par défaut), avant tout recadrage.
    Rend (étiquette de sortie, filtres)."""
    f = ""
    for n, h in enumerate(b.get("hide", [])):
        hw, hh = max(2, int(sw * h["w"]) // 2 * 2), max(2, int(sh * h["h"]) // 2 * 2)
        hx, hy = min(int(sw * h["x"]), sw - hw), min(int(sh * h["y"]), sh - hh)
        z = f"hz{tag}{n}"
        f += (f"{vin}split[{z}a][{z}b];[{z}b]crop={hw}:{hh}:{hx}:{hy},"
              f"scale={max(2, hw // 24 * 2)}:{max(2, hh // 24 * 2)},scale={hw}:{hh}:flags=bilinear[{z}c];"
              f"[{z}a][{z}c]overlay={hx}:{hy}{hide_enable(h)}[vh{tag}{n}];")
        vin = f"[vh{tag}{n}]"
    return vin, f


def build(b: dict, src: Path, out: Path, draft: bool = False) -> list[str]:
    sw, sh, fps = media.probe(src)
    segs, total = b["segments"], b["_total"]
    args = ["ffmpeg", "-v", "error", "-y"]
    for s in segs:
        args += ["-ss", f"{s['start']:.3f}", "-t", f"{s['end'] - s['start']:.3f}", "-i", str(seg_src(s, src))]
    f = ""
    has = [media.has_audio(seg_src(s, src)) for s in segs]
    audio = all(has)
    clean: list[Path | None] = []
    versus = b["layout"] == "versus"
    a_track = (b.get("versus") or {}).get("audio", "top")
    if b.get("voice") == "mute":  # son du jeu coupé : seule la musique / le son de l'appli restera
        audio = False
    if audio and b.get("voice", "remove") == "remove":
        clean = [voiceless(b, seg_src(s, src), s) if not versus or s.get("track") == a_track else None
                 for s in segs]
        for c in clean:
            if c:
                args += ["-i", str(c)]
    for i, s in enumerate(segs):
        hold = f",tpad=stop_mode=clone:stop_duration={s['hold']}" if s["hold"] else ""
        apad = f",apad=pad_dur={s['hold']}" if s["hold"] else ""
        f += (f"[{i}:v]scale={sw}:{sh}:force_original_aspect_ratio=decrease,pad={sw}:{sh}:(ow-iw)/2:(oh-ih)/2,"
              f"setpts=(PTS-STARTPTS)/{s['speed']},fps={fps},setsar=1{hold}[sv{i}];")
        if versus and s.get("track") != a_track:  # versus : le son vient d'une seule des deux images
            continue
        if audio and clean and clean[i]:  # son du jeu sans les voix
            j = len(segs) + sum(1 for c in clean[:i] if c)
            f += f"[{j}:a]asetpts=PTS-STARTPTS,aresample=48000,{atempo(s['speed'])}{apad}[sa{i}];"
        elif audio and not clean:
            f += f"[{i}:a]asetpts=PTS-STARTPTS,aresample=48000,{atempo(s['speed'])}{apad}[sa{i}];"
        else:  # vidéo sans son : silence de la bonne durée
            d = (s["end"] - s["start"]) / s["speed"] + s["hold"]
            f += f"anullsrc=r=48000:cl=stereo,atrim=duration={d:.3f}[sa{i}];"
    c = {"x": 0, "y": 0, "w": 1, "h": 1, **b["game_crop"]}
    cw, ch = int(sw * c["w"]) // 2 * 2, int(sh * c["h"]) // 2 * 2
    shakes = b.get("shakes", [])
    zp = (f"zoompan=z='{zoom_expr(b['zooms'], shakes)}':d=1:x='iw/2-iw/zoom/2+{shake_expr(shakes, 'x')}':"
          f"y='ih/2-ih/zoom/2+{shake_expr(shakes, 'y')}':fps={fps}")
    middle_y = 1150
    if versus:  # deux images empilées, chacune sur une moitié de l'écran ; la plus courte se fige à la fin
        halves = []
        for k in briefs.TRACKS:
            ids = [i for i, s in enumerate(segs) if s.get("track") == k]
            if k == a_track:
                f += "".join(f"[sv{i}][sa{i}]" for i in ids) + f"concat=n={len(ids)}:v=1:a=1[t{k}][a0r];"
                f += f"[a0r]apad=whole_dur={total:.3f},atrim=duration={total:.3f}[a0];"
            else:
                f += "".join(f"[sv{i}]" for i in ids) + f"concat=n={len(ids)}:v=1:a=0[t{k}];"
            f += f"[t{k}]tpad=stop_mode=clone:stop_duration={total:.3f},trim=duration={total:.3f}[u{k}];"
            vin = hide_chain(b, f"[u{k}]", sw, sh, k)
            f += vin[1] + (f"{vin[0]}crop={cw}:{ch}:{int(sw * c['x'])}:{int(sh * c['y'])},"
                           f"scale={W}:{H // 2}:force_original_aspect_ratio=increase,crop={W}:{H // 2},"
                           f"{zp}:s={W}x{H // 2}[h{k}];")
            halves.append(f"[h{k}]")
        f += "".join(halves) + "vstack=inputs=2[v1];"
    else:
        f += "".join(f"[sv{i}][sa{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v0][a0];"
        vin, chain = hide_chain(b, "[v0]", sw, sh, "")
        f += chain + f"{vin}crop={cw}:{ch}:{int(sw * c['x'])}:{int(sh * c['y'])}[vc];"
    if versus:
        pass
    elif b["layout"] == "fill":
        f += f"[vc]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{zp}:s={W}x{H}[v1];"
    else:
        fh = min(H, round(W * ch / cw / 2) * 2)
        middle_y = min(BOTTOM_LIMIT - 200, (H + fh) // 2 + 30)  # juste sous l'image du jeu
        f += (f"[vc]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,"
              f"crop={W}:{H},boxblur=40:2,eq=brightness=-0.22:saturation=0.9[bg];"
              f"[b]scale={W}:{fh},{zp}:s={W}x{fh}[fg];[bg][fg]overlay=0:(H-h)/2[v1];")

    post = []
    if b["look"] == "vhs":
        post.append("noise=alls=9:allf=t,eq=saturation=1.25:contrast=1.08:gamma=0.96,rgbashift=rh=3:bh=-3,"
                    "drawgrid=w=iw:h=4:t=1:c=black@0.10,vignette=angle=PI/7")
    for fl in b.get("flashes", []):  # flash blanc bref sur un impact / une coupe
        a = fl if isinstance(fl, (int, float)) else fl["at"]
        post.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=white@0.55:t=fill:enable='between(t,{a:.2f},{a + 0.07:.2f})'")
    top_y = TOP_Y
    if versus:  # « SEASON 3 / VS / SEASON 5 » groupés sur la jonction : lus d'un coup d'oeil (codes OLD vs NEW)
        vs = b.get("versus") or {}
        if vs.get("top"):
            post.append(drawtext(vs["top"], "(w-text_w)/2", H // 2 - 160, 72, "white", 7, 0, total))
        if vs.get("bottom"):
            post.append(drawtext(vs["bottom"], "(w-text_w)/2", H // 2 + 78, 72, "white", 7, 0, total))
        post.append(drawtext(vs.get("vs", "VS"), "(w-text_w)/2", H // 2 - 62, 124, "0x5CFF3A", 9, 0, total))
        middle_y = H // 2 + 190
    badge = b.get("badge")
    if badge and b["look"] == "vhs":
        # Caméscope : « PLAY » en haut à gauche, date en haut à droite, saison discrète en bas.
        post.append(drawtext("PLAY", "80", TOP_Y - 10, 46, "white", 3, 0, min(2.5, total), mono=True))
        if badge.get("vhs_date"):
            post.append(drawtext(badge["vhs_date"], "w-text_w-80", TOP_Y - 10, 46, "white", 3, 0, total, mono=True))
        else:  # la date du caméscope suffit : une 2e date en bas = du bruit (test du scrolleur)
            post.append(drawtext(badge["text"], "80", BOTTOM_LIMIT - 40, 34, "white@0.85", 3, 0, total, mono=True))
        top_y = TOP_Y + 80
    elif badge:
        post.append(drawtext(badge["text"], "(w-text_w)/2", TOP_Y, 40, "white", 0, 0, total, box=True))
        top_y = TOP_Y + 90
    texts = list(b["texts"]) + narration_texts(b)
    if b.get("captions") == "auto":
        texts += auto_captions(b, src)
    elif isinstance(b.get("captions"), list):
        cs = "pop" if b.get("caption_style") == "pop" else "caption"
        texts += [{"pos": "middle", "style": cs, **c} for c in b["captions"]]
    placed: list = []
    for t in texts:
        post += text_block(t, middle_y, top_y, placed)
    if draft:
        post.append(f"scale={W // 2}:{H // 2}")
    f += "[v1]" + (",".join(post) if post else "null") + "[vout];"
    # --- Son : jeu (+ voix off, le jeu baisse) (+ musique de fond, sous tout le reste) ---
    layers, k = ["[a0]"], len(segs) + sum(1 for c in clean if c)
    vo = b.get("voiceover")
    if vo and vo.get("file"):
        vfile = Path(vo["file"]) if Path(vo["file"]).is_absolute() else VOICE / vo["file"]
        if not vfile.exists():
            raise SystemExit(f"Voix off introuvable : {vfile}")
        args += ["-i", str(vfile)]
        at, duck = vo.get("at", 0), vo.get("duck", 0.3)
        vdur = media.duration(vfile)
        f += (f"[a0]volume='if(between(t,{at},{at + vdur:.2f}),{duck},1)':eval=frame[game];"
              f"[{k}:a]aresample=48000,adelay={int(at * 1000)}:all=1,volume={vo.get('gain', 1.6)}[voice];")
        layers = ["[game]", "[voice]"]
        k += 1
    mu = music_for(b)
    if mu and mu.get("file"):
        mfile = Path(mu["file"]) if Path(mu["file"]).is_absolute() else MUSIC / mu["file"]
        if not mfile.exists():
            raise SystemExit(f"Musique introuvable : {mfile}")
        args += ["-ss", str(mu.get("start", 0)), "-stream_loop", "-1", "-i", str(mfile)]
        vol = mu.get("volume", 0.18)
        if vo and vo.get("file"):  # la musique baisse encore pendant la voix
            vol_expr = f"'if(between(t,{at},{at + vdur:.2f}),{vol * 0.5:.3f},{vol})'"
        else:
            vol_expr = str(vol)
        f += (f"[{k}:a]aresample=48000,atrim=duration={total:.3f},volume={vol_expr}:eval=frame,"
              f"afade=t=in:d=0.8[music];")
        layers.append("[music]")
    for n, x in enumerate(sfx_list(b)):
        src_expr, _ = SFX[x["type"]]
        f += (f"{src_expr},aresample=48000,aformat=channel_layouts=stereo,volume={x.get('gain', 0.5)},"
              f"adelay={int(x['at'] * 1000)}:all=1[fx{n}];")
        layers.append(f"[fx{n}]")
    if len(layers) > 1:
        f += "".join(layers) + f"amix=inputs={len(layers)}:duration=first:normalize=0[amixed];"
        a_in = "[amixed]"
    else:
        a_in = "[a0]"
    f += (f"{a_in}loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.05,"
          f"afade=t=out:st={max(0, total - 0.4):.2f}:d=0.4[aout]")
    enc = ["-preset", "ultrafast", "-crf", "28"] if draft else ["-preset", "medium", "-crf", "19"]
    return args + ["-filter_complex", f, "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", *enc,
                   "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                   "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)]


def control_sheet(video: Path, total: float, out: Path) -> None:
    times = [0.2, 1, 2, 3, total / 2, max(0.2, total - 0.3)]
    media.strip(video, [t for t in times if t < total], out, width=216, cols=6)


def render(path: Path, draft: bool = False) -> Path:
    b = briefs.load(path)
    err, warn = briefs.check(b, briefs.all_briefs())
    for w in warn:
        print("  !", w)
    if err:
        raise SystemExit(f"Brief {path.name} invalide :\n  " + "\n  ".join(err))
    src = Path(b["source"]) if Path(b["source"]).is_absolute() else SOURCES / b["source"]
    for sg in b["segments"]:
        if not seg_src(sg, src).exists():
            raise SystemExit(f"Source introuvable : {seg_src(sg, src)}")
    RENDERS.mkdir(parents=True, exist_ok=True)
    out = RENDERS / f"{b['short']}{'_draft' if draft else ''}.mp4"
    media.run(build(b, src, out, draft))
    control_sheet(out, b["_total"], out.with_suffix(".jpg"))
    if not draft:  # contrôle qualité automatique : docs/controle/<short>.md
        try:
            import qc
            r = qc.check(out, b)
            qc.report(b["short"], r, out)
            print(f"  QC : {r['score']}/10" + "".join(f"\n    - {n}" for n in r["notes"]))
        except Exception as e:  # noqa: BLE001
            print("  ! contrôle qualité impossible :", e)
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("briefs", nargs="*", type=Path)
    p.add_argument("--draft", action="store_true")
    p.add_argument("--force", action="store_true")
    a = p.parse_args()
    paths = a.briefs or sorted(BRIEFS.glob("*.json"))
    for path in paths:
        if not a.briefs and not a.force and (RENDERS / f"{path.stem}.mp4").exists():
            continue
        print("…", path.name)
        print("OK", render(path, a.draft))
        vid = briefs.load(path)["id"]
        if not a.draft and queue.get(vid) and all((RENDERS / f"{q.stem}.mp4").exists()
                                                  for q in BRIEFS.glob(f"{vid}_*.json")):
            queue.set_state(vid, "rendered")


if __name__ == "__main__":
    main()
