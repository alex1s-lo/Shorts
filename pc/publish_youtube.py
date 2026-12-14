"""PC : envoie un Short sur YouTube via l'API officielle (YouTube Data API v3).

Mise en place (une seule fois, ~10 min) : voir docs/PUBLICATION.md
  pip install google-api-python-client google-auth-oauthlib
  client_secret.json (Google Cloud) dans D:\\FortniteShorts\\

python pc/publish_youtube.py <short>                         envoi en PRIVÉ (par défaut, pour vérifier)
python pc/publish_youtube.py <short> --schedule 2026-12-20T18:00:00+01:00   programmé (public à cette heure)
python pc/publish_youtube.py <short> --public                 public tout de suite

Sécurité : rien n'est jamais publié sans que vous lanciez la commande. Le jeton d'accès reste sur le PC
(D:\\FortniteShorts\\youtube_token.json), jamais dans git.
Attention : selon la doc YouTube, un projet API non vérifié peut voir ses envois bloqués en privé
jusqu'à un audit. Si c'est le cas, publier à la main depuis YouTube Studio (dossier renders/a_poster).
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shorts import brief as briefs, queue  # noqa: E402
from shorts.config import BRIEFS, RENDERS, WORK  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PUBLISHED = ROOT / "data" / "published.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def service():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    token = WORK / "youtube_token.json"
    creds = Credentials.from_authorized_user_file(str(token), SCOPES) if token.exists() else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            secret = WORK / "client_secret.json"
            if not secret.exists():
                raise SystemExit(f"Il manque {secret} : voir docs/PUBLICATION.md")
            creds = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES).run_local_server(port=0)
        token.write_text(creds.to_json(), "utf-8")
    return build("youtube", "v3", credentials=creds)


def body_for(b: dict, privacy: str, schedule: str | None) -> dict:
    from package import credit, full_games
    tags = [t.lstrip("#") for t in b.get("hashtags") or []]
    desc = "\n\n".join(x for x in [b.get("description", "") + credit(b), full_games(b),
                                    " ".join(["#shorts"] + [t for t in b.get("hashtags", []) if t != "#shorts"][:3])] if x)
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
    if schedule:
        status = {"privacyStatus": "private", "publishAt": schedule, "selfDeclaredMadeForKids": False}
    return {"snippet": {"title": b["title"][:100], "description": desc[:4900], "tags": tags[:15],
                        "categoryId": "20", "defaultLanguage": b.get("lang", "en")}, "status": status}


def upload(short: str, schedule: str | None = None, public: bool = False) -> str:
    """Envoie un Short ; renvoie l'id YouTube. Note aussi le lien dans data/published.csv (stats)."""
    from googleapiclient.http import MediaFileUpload
    from package import sources
    b = briefs.load(BRIEFS / f"{short}.json")
    video = RENDERS / f"{short}.mp4"
    if not video.exists():
        raise SystemExit(f"Pas encore rendu : {video}")
    when = datetime.fromisoformat(schedule) if schedule else None  # vérifie le format
    req = service().videos().insert(part="snippet,status",
                                    body=body_for(b, "public" if public else "private", schedule),
                                    media_body=MediaFileUpload(str(video), chunksize=-1, resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    yt = resp["id"]
    pub = json.loads(PUBLISHED.read_text("utf-8")) if PUBLISHED.exists() else {}
    pub[short] = {"youtube": yt, "uploaded": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  "privacy": resp["status"]["privacyStatus"], "publish_at": schedule}
    PUBLISHED.parent.mkdir(exist_ok=True)
    PUBLISHED.write_text(json.dumps(pub, indent=1) + "\n", "utf-8")
    print(f"Envoyé : https://youtube.com/shorts/{yt} ({resp['status']['privacyStatus']}"
          + (f", public le {schedule}" if schedule else "") + ")")
    print(f"À faire dans YouTube Studio : « Related video » -> https://youtu.be/{sources(b)[0]}")
    if resp["status"]["privacyStatus"] == "private" and public:
        print("! La vidéo est restée privée : probablement la restriction des projets API non vérifiés.")
    if public or schedule:
        import stats
        stats.add(short, f"https://youtube.com/shorts/{yt}",
                  published=(when.date().isoformat() if when else None), hour=(when.hour if when else None))
    if queue.get(b["id"]):
        queue.set_state(b["id"], "published")
    return yt


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("short")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--public", action="store_true")
    g.add_argument("--schedule", help="date ISO avec fuseau, ex. 2026-12-20T18:00:00+01:00")
    a = p.parse_args()
    upload(a.short, a.schedule, a.public)


if __name__ == "__main__":
    main()
