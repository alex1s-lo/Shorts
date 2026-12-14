"""PC : prépare un dossier « prêt à poster » par Short : renders/a_poster/<short>/

  video.mp4         le fichier propre (sans filigrane) pour les 3 plateformes
  youtube.txt       titre / description / hashtags / vidéo liée (« Related video ») à indiquer
  tiktok.txt        légende avec hashtags
  instagram.txt     légende avec hashtags
  controle.jpg      la planche de contrôle

python pc/package.py               tous les Shorts rendus
python pc/package.py <short>       un seul
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import brief as briefs  # noqa: E402
from shorts.config import BRIEFS, RENDERS  # noqa: E402

OUT = RENDERS / "a_poster"


def credit(b: dict) -> str:
    """Crédit de la musique intégrée (obligatoire pour les licences CC BY)."""
    import json
    usage_p = Path(__file__).resolve().parent.parent / "data" / "musique_usage.json"
    f = json.loads(usage_p.read_text("utf-8")).get(b.get("short"), "") if usage_p.exists() else ""
    from shorts import musique
    t = next((x for x in musique.catalog() if x["file"] == f), None)
    return f"\n\n{t['credit']}" if t and t.get("credit") else ""


def sources(b: dict) -> list[str]:
    """Vidéos d'origine (une pour un clip, plusieurs pour un montage), dans l'ordre d'apparition."""
    ids = [g["id"] for g in b.get("segments", []) if g.get("id")]
    return list(dict.fromkeys(ids)) or [b["id"]]


def full_games(b: dict) -> str:
    links = [f"https://youtu.be/{i}" for i in sources(b)]
    return f"Full game: {links[0]}" if len(links) == 1 else "Full games:\n" + "\n".join(links)


def trend_sound(b: dict) -> str | None:
    """Le son tendance (souvent protégé) à ajouter dans l'appli : celui du brief, sinon le meilleur du moment
    pour l'ambiance du Short dans la bibliothèque des sons (shorts/sons.py)."""
    if b.get("sound_in_app"):
        return b["sound_in_app"]
    from shorts import sons
    s = sons.recommend((b.get("music") or {}).get("mood"))
    return f"{s['name']} (vu sur {s['n_shorts']} Short(s), {s['trend']})" if s else None


def sound_note(b: dict) -> str:
    t = trend_sound(b)
    if b.get("music"):
        note = "\n---\nSON : la musique est déjà dans la vidéo (libre de droits, crédit ci-dessus). Tu peux publier tel quel.\n"
        if t:
            note += (f"BONUS FACULTATIF (20 s) : le son du moment, {t}. Dans l'appli : « Ajouter un son », "
                     "le chercher, volume du son ajouté ~50 %, musique d'origine ~20 %. Ça relie le Short à la page du son.\n")
        return note
    if not t:
        return ""
    return (f"\n---\nSON À AJOUTER DANS L'APPLI (pas dans le fichier) : {t}\n"
            "Volume du son ajouté : 10-20 %, garder le son du jeu audible. Short de moins de 60 s.\n")


def caption(b: dict, extra: list[str]) -> str:
    tags = list(dict.fromkeys((b.get("hashtags") or ["#fortnite", "#shorts"]) + extra))
    q = next((t["text"] for t in b["texts"] if t.get("style") == "question"), "")
    body = "\n\n".join(x for x in [b.get("title", ""), b.get("description", ""), q] if x)
    return f"{body}{credit(b)}\n\n{' '.join(tags)}\n"


def package(short: str) -> Path:
    b = briefs.load(BRIEFS / f"{short}.json")
    video = RENDERS / f"{short}.mp4"
    if not video.exists():
        raise SystemExit(f"Pas encore rendu : {video}")
    d = OUT / short
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(video, d / "video.mp4")
    if video.with_suffix(".jpg").exists():
        shutil.copy2(video.with_suffix(".jpg"), d / "controle.jpg")
    yt_tags = [t for t in (b.get("hashtags") or []) if t != "#shorts"][:3]
    (d / "youtube.txt").write_text(
        f"TITRE :\n{b.get('title', '')}\n\nDESCRIPTION :\n{b.get('description', '')}{credit(b)}\n\n"
        f"{full_games(b)}\n\n{' '.join(['#shorts'] + yt_tags)}\n\n"
        f"VIDÉO LIÉE (« Related video » dans YouTube Studio) : https://youtu.be/{sources(b)[0]}\n" + sound_note(b), "utf-8")
    (d / "tiktok.txt").write_text(caption(b, ["#fortnitenostalgia", "#ogfortnite"]) + sound_note(b), "utf-8")
    (d / "instagram.txt").write_text(caption(b, ["#fortniteog", "#gaming"]) + sound_note(b), "utf-8")
    return d


def main() -> None:
    shorts = sys.argv[1:] or [p.stem for p in BRIEFS.glob("*.json") if (RENDERS / f"{p.stem}.mp4").exists()]
    for s in shorts:
        print("OK", package(s))


if __name__ == "__main__":
    main()
