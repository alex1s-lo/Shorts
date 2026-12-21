"""PC : à quelle seconde les gens partent, et ce qu'on voyait à l'écran à ce moment-là.

Deux façons d'obtenir la courbe de rétention d'un Short publié sur YouTube :
A) automatique (API YouTube Analytics, lecture seule) :
   python pc/retention.py --login          une fois : autorise la lecture des statistiques de ta chaîne
   python pc/retention.py                  tous les Shorts publiés (pc/cycle.py le fait si --login est fait)
B) à la main : YouTube Studio > le Short > Analytics > courbe de rétention > exporter en CSV
   python pc/retention.py <short> --csv courbe.csv

Écrit docs/retention/<short>.md et data/retention.json ; avec l'API, remplit aussi avg_view_pct dans
data/results.csv (la politique s'en sert). « Viewed vs swiped away » n'est pas rempli : toujours à lire dans Studio.
Mise en place de A : docs/PUBLICATION.md. Le jeton reste sur le PC, jamais dans git.

Idée de la lecture (accroche / chutes / pente) reprise de yt-retention, youtube-agent-skill,
(c) 2026 Jake Schincariol, licence MIT ; réécrite pour les Shorts et reliée à nos briefs.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import brief as briefs, learn  # noqa: E402
from shorts.config import BRIEFS, WORK  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PUBLISHED = ROOT / "data" / "published.csv"
OUT_JSON = ROOT / "data" / "retention.json"
OUT_DIR = ROOT / "docs" / "retention"
TOKEN = WORK / "youtube_analytics_token.json"
SCOPES = ["https://www.googleapis.com/auth/yt-analytics.readonly"]
ACCROCHE_S = 3.0     # sur un Short, l'accroche se joue dans les 3 premières secondes
FENETRE_S = 1.0      # une chute = ce qu'on perd en 1 s
CHUTE_MIN = 5.0      # points de % perdus en 1 s pour parler de chute

Courbe = list[tuple[float, float]]   # (seconde, % qui regarde encore ; > 100 possible avec les relectures)


def _nombre(c: str) -> float | None:
    c = c.strip().replace("%", "").replace("\u202f", "").replace("\xa0", "").replace(",", ".")
    if m := re.fullmatch(r"(\d+):(\d+(?:\.\d+)?)", c):
        return int(m[1]) * 60 + float(m[2])
    try:
        return float(c)
    except ValueError:
        return None


def lire_csv(path: Path, duree: float) -> Courbe:
    """Deux premières colonnes numériques : position (secondes, mm:ss, % ou 0-1) et % qui regarde (ou 0-1)."""
    text = path.read_text("utf-8-sig")
    sep = ";" if ";" in text else "\t" if "\t" in text else ","
    pts = []
    for row in csv.reader(text.splitlines(), delimiter=sep):
        v = [n for n in map(_nombre, row) if n is not None]
        if len(v) >= 2:
            pts.append((v[0], v[1], "%" in "".join(row)))
    if len(pts) < 8:
        raise SystemExit(f"Moins de 8 points lisibles dans {path} : est-ce bien l'export de la courbe de rétention ?")
    xmax = max(p[0] for p in pts)
    kx = duree if xmax <= 1.01 else 1.0 if xmax <= duree * 1.1 else duree / 100
    ky = 100.0 if not any(p[2] for p in pts) and max(p[1] for p in pts) <= 5 else 1.0
    return sorted((x * kx, y * ky) for x, y, _ in pts)


def a(courbe: Courbe, t: float) -> float:
    """Valeur de la courbe à la seconde t (interpolation)."""
    if t <= courbe[0][0]:
        return courbe[0][1]
    for (x0, y0), (x1, y1) in zip(courbe, courbe[1:]):
        if t <= x1:
            return y0 + (y1 - y0) * (t - x0) / ((x1 - x0) or 1)
    return courbe[-1][1]


def a_l_ecran(b: dict, t: float) -> str:
    """Ce que le brief montre à la seconde t du Short : plan, coupe juste avant, textes."""
    debut, bits = 0.0, []
    for n, sg in enumerate(b["segments"], 1):
        fin = debut + briefs.seg_len(sg)
        if t < fin or n == len(b["segments"]):
            bits.append(f"plan {n}/{len(b['segments'])}")
            if n > 1 and t - debut <= 1:
                bits.append("juste après une coupe")
            if sg.get("hold") and t >= fin - sg["hold"]:
                bits.append("image figée")
            break
        debut = fin
    for x in b.get("texts", []) + b.get("narration", []):
        if x.get("start") is not None and x["start"] <= t < x.get("end", b["_total"]):
            bits.append(f"« {x['text']} »")
    return ", ".join(bits)


def analyser(courbe: Courbe, b: dict) -> dict:
    duree = b["_total"]
    depart = courbe[0][1] or 100.0
    accroche = a(courbe, min(ACCROCHE_S, duree)) / depart * 100
    # chutes hors accroche, les plus fortes d'abord, séparées d'au moins 1,5 s
    cand, t = [], ACCROCHE_S
    while t + FENETRE_S <= duree + 1e-6:
        cand.append((a(courbe, t) - a(courbe, t + FENETRE_S), round(t, 2)))
        t += 0.25
    chutes: list[dict] = []
    for perte, t in sorted(cand, reverse=True):
        if perte < CHUTE_MIN or len(chutes) == 3:
            break
        if all(abs(t - c["t"]) >= 1.5 for c in chutes):
            chutes.append({"t": t, "perte": round(perte, 1), "ecran": a_l_ecran(b, t + FENETRE_S / 2)})
    perdu_accroche = 100 - accroche
    pire = chutes[0] if chutes else None
    if pire and pire["perte"] > perdu_accroche:
        fuite = f"chute à {pire['t']:g} s ({pire['ecran']}) : couper ou changer ce moment"
    elif perdu_accroche >= 25:
        fuite = f"accroche ({perdu_accroche:.0f} % partis avant 3 s) : changer la première image et le hook"
    else:
        fuite = "pas de fuite nette : si les vues restent basses, regarder le sujet, le titre et « Viewed vs swiped away »"
    return {"depart": round(depart, 1), "reste_a_3s": round(accroche, 1), "reste_fin": round(courbe[-1][1], 1),
            "chutes": chutes, "fuite": fuite}


def ecrire(short: str, courbe: Courbe, b: dict, extra: dict | None = None) -> dict:
    r = analyser(courbe, b) | (extra or {}) | {"releve": date.today().isoformat()}
    r["courbe"] = [[round(x, 2), round(y, 1)] for x, y in courbe]
    data = json.loads(OUT_JSON.read_text("utf-8")) if OUT_JSON.exists() else {}
    data[short] = r
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", "utf-8")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lines = [f"# Rétention : {short}", "", f"**À corriger en premier : {r['fuite']}**", "",
             f"- Restent à 3 s : {r['reste_a_3s']} % de ceux du départ", f"- À la fin : {r['reste_fin']} %"]
    if r.get("vues") is not None:
        lines.append(f"- Vues : {r['vues']} (moins de 200 : la courbe bouge trop pour conclure)")
    lines += ["", "| Seconde | Perte en 1 s | À l'écran |", "|---|---|---|"]
    lines += [f"| {c['t']:g} | -{c['perte']} pts | {c['ecran']} |" for c in r["chutes"]] or ["| - | - | aucune chute nette |"]
    (OUT_DIR / f"{short}.md").write_text("\n".join(lines) + "\n", "utf-8")
    print(f"  {short} : {r['fuite']}")
    return r


def service(login: bool = False):
    if not login and not TOKEN.exists():
        raise SystemExit("Pas encore autorisé : python pc/retention.py --login (ou --csv, voir l'aide)")
    from google.auth.exceptions import RefreshError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    creds = None
    if TOKEN.exists() and not login:
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
        if not creds.valid:
            try:
                creds.refresh(Request())
            except RefreshError:
                raise SystemExit("Autorisation expirée : relancer python pc/retention.py --login")
    elif login:
        from google_auth_oauthlib.flow import InstalledAppFlow
        secret = WORK / "client_secret.json"
        if not secret.exists():
            raise SystemExit(f"Il manque {secret} : voir docs/PUBLICATION.md")
        creds = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES).run_local_server(port=0)
    TOKEN.write_text(creds.to_json(), "utf-8")
    return build("youtubeAnalytics", "v2", credentials=creds)


def video_id(url: str) -> str | None:
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([\w-]{11})", url)
    return m[1] if m else None


def relever(api, vid: str, publie: str, duree: float) -> tuple[Courbe, dict]:
    q = {"ids": "channel==MINE", "startDate": publie, "endDate": date.today().isoformat(), "filters": f"video=={vid}"}
    tot = api.reports().query(metrics="views,averageViewPercentage", **q).execute().get("rows") or []
    pts = api.reports().query(dimensions="elapsedVideoTimeRatio", metrics="audienceWatchRatio", **q).execute().get("rows") or []
    extra = {"vues": int(tot[0][0]), "avg_view_pct": round(tot[0][1], 1)} if tot else {}
    return sorted((x * duree, y * 100) for x, y in pts), extra


def tous(api) -> None:
    if not PUBLISHED.exists():
        print("Aucun Short publié pour l'instant.")
        return
    with PUBLISHED.open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["platform"] == "youtube"]
    for r in rows:
        vid, bp = video_id(r["url"]), BRIEFS / f"{r['short']}.json"
        if not vid or not bp.exists() or r["published"] > date.today().isoformat():
            continue
        b = briefs.load(bp)
        courbe, extra = relever(api, vid, r["published"], b["_total"])
        if extra:
            learn.add(r["short"], "youtube", {"avg_view_pct": extra["avg_view_pct"]}, path=learn.RESULTS)
        if len(courbe) < 8:
            print(f"  {r['short']} : pas encore de courbe (trop récent ou trop peu de vues)")
            continue
        ecrire(r["short"], courbe, b, extra)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("short", nargs="?")
    p.add_argument("--csv", type=Path)
    p.add_argument("--login", action="store_true")
    o = p.parse_args()
    if o.csv:
        if not o.short:
            p.error("indiquer le Short : python pc/retention.py <short> --csv courbe.csv")
        b = briefs.load(BRIEFS / f"{o.short}.json")
        ecrire(o.short, lire_csv(o.csv, b["_total"]), b)
        return
    api = service(o.login)
    tous(api)


if __name__ == "__main__":
    main()
