"""PC : UNE commande qui fait tourner tout le circuit, à lancer chaque jour (ou par le Planificateur de tâches).

python pc/cycle.py --cookies-from "opera:<profil Opera GX>"     (cookies : accord donné le 13/12/2026)
python pc/cycle.py --no-push                                    (tout sauf envoyer sur GitHub)

Dans l'ordre :
1. git pull (récupère les briefs écrits par l'agent)
2. stats : vues des Shorts publiés (et 1 fois par semaine : la veille, pc/scroll.py = l'agent qui scrolle)
    (pc/stats.py) -> data/results.csv, docs/BILAN.md
3. réserve : s'il y a moins de --buffer vidéos analysées d'avance, ajoute les plus vieilles du catalogue
   (ordre chronologique), les télécharge et les analyse
4. rendu des briefs pas encore montés (pc/render.py, + contrôle qualité automatique docs/controle/)
   (avant : planches détaillées des passages des briefs et des demandes de l'agent, pc/planche.py)
5. dossiers prêts à poster (pc/package.py)
6. tableau de bord data/tableau.md (ce qui est prêt, ce qui manque, qui doit agir)
7. git add / commit / push des fichiers légers (jamais les vidéos)
Chaque étape qui échoue est notée dans le tableau de bord ; les suivantes continuent.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from shorts import brief as briefs, queue  # noqa: E402
from shorts.config import BRIEFS, RENDERS, WORK  # noqa: E402

PY = sys.executable
BRANCH = "claude/kind-sagan-sradwz"


def step(name: str, cmd: list[str], log: list[str]) -> bool:
    print(f"\n=== {name} ===")
    r = subprocess.run(cmd, cwd=ROOT)
    log.append(f"- {name} : {'ok' if r.returncode == 0 else f'ÉCHEC (code {r.returncode})'}")
    return r.returncode == 0


def dashboard(log: list[str]) -> str:
    items = queue.load()
    by = {}
    for i in items:
        by.setdefault(i["state"], []).append(i["id"])
    all_b = sorted(BRIEFS.glob("*.json"))
    briefed_ids = set()
    for bp in all_b:  # une vidéo utilisée dans un montage compte comme « briefée »
        bb = briefs.load(bp)
        briefed_ids |= {bb["id"]} | {sg.get("id") for sg in bb["segments"]}
    need_brief = [i for i in by.get("analyzed", []) if i not in briefed_ids]
    ready, todo_render = [], []
    for p in all_b:
        b = briefs.load(p)
        if (RENDERS / f"{p.stem}.mp4").exists():
            qcp = ROOT / "docs" / "controle" / f"{p.stem}.json"
            score = json.loads(qcp.read_text("utf-8"))["score"] if qcp.exists() else "?"
            ready.append((p.stem, score, b.get("title", ""), b.get("sound_in_app", "")))
        else:
            todo_render.append(p.stem)
    published = set()
    pub = ROOT / "data" / "published.csv"
    if pub.exists():
        published = {line.split(",")[0] for line in pub.read_text("utf-8").splitlines()[1:]}
    lines = [f"# Tableau de bord (pc/cycle.py, {datetime.now():%Y-%m-%d %H:%M})", "",
             "## File", "", "| État | Nb | Vidéos |", "|---|---|---|"]
    for st in queue.STATES if hasattr(queue, "STATES") else sorted(by):
        if by.get(st):
            lines.append(f"| {st} | {len(by[st])} | {' '.join(by[st][:8])}{' …' if len(by[st]) > 8 else ''} |")
    lines += ["", "## Prêts à poster (renders/a_poster/)", "",
              "| Short | Note QC | Titre | Son à ajouter dans l'appli |", "|---|---|---|---|"]
    for s, sc, t, snd in ready:
        if s not in published:
            lines.append(f"| {s} | {sc} | {t} | {snd} |")
    lines += ["", "## Qui doit agir", ""]
    if need_brief:
        lines.append(f"- **Agent** : écrire les briefs (skill creer-short) pour {', '.join(need_brief)}")
    if todo_render:
        lines.append(f"- **PC** : rendus en attente/échoués : {', '.join(todo_render)}")
    low = [s for s, sc, *_ in ready if isinstance(sc, (int, float)) and sc < 8 and s not in published]
    if low:
        lines.append(f"- **Agent** : note QC < 8, revoir le brief : {', '.join(low)}")
    unposted = [s for s, *_ in ready if s not in published]
    if unposted:
        lines.append(f"- **Toi** : publier 1 Short par jour ({len(unposted)} prêts), puis "
                     "`python pc/stats.py add <short> <lien>`")
    lines += ["", "## Journal de ce passage", ""] + log
    return "\n".join(lines) + "\n"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cookies-from")
    p.add_argument("--buffer", type=int, default=7, help="vidéos analysées d'avance (une semaine)")
    p.add_argument("--batch", type=int, default=3, help="vidéos à télécharger par passage")
    p.add_argument("--no-push", action="store_true")
    p.add_argument("--scroll", action="store_true", help="forcer la veille (sinon 1 fois par semaine)")
    a = p.parse_args()
    log: list[str] = []
    step("git pull", ["git", "pull", "--no-edit", "origin", BRANCH], log)
    if (ROOT / "data" / "published.csv").exists():
        if (WORK / "youtube_analytics_token.json").exists():  # autorisé une fois avec pc/retention.py --login
            step("rétention (à quelle seconde les gens partent)", [PY, "pc/retention.py"], log)
        step("stats", [PY, "pc/stats.py"], log)
    ahead = len(queue.with_state("analyzed")) + len(queue.with_state("downloaded"))
    if ahead < a.buffer:
        n = a.buffer - ahead
        waiting = len(queue.with_state("to_download"))
        if waiting < n:
            step("file chronologique", [PY, "-m", "shorts.queue", "chrono", str(n - waiting)], log)
        ck = ["--cookies-from", a.cookies_from] if a.cookies_from else []
        step("téléchargement", [PY, "pc/download.py", "--limit", str(min(n, a.batch)), *ck], log)
        step("analyse", [PY, "pc/analyze.py", "--limit", str(min(n, a.batch))], log)
    veilles = sorted((ROOT / "data" / "veille").glob("*.json"))
    last = veilles[-1].stem if veilles else "2000-01-01"
    if a.scroll or (datetime.now() - datetime.fromisoformat(last)).days >= 7:  # l'agent qui scrolle : 1 fois/semaine
        ck = ["--cookies-from", a.cookies_from] if a.cookies_from else []
        step("veille : l'agent scrolle (fil Shorts, récents, TikTok)", [PY, "pc/scroll.py", *ck], log)
        step("mémoire de la veille (cumul de toutes les semaines)", [PY, "-m", "shorts.memoire"], log)
        step("bibliothèque des sons (tous, protégés compris)", [PY, "pc/sons.py"], log)
    step("planches détaillées (0,5 s) pour l'agent", [PY, "pc/planche.py", "--pending"], log)
    step("vérif des briefs", [PY, "-m", "shorts.brief", "check"], log)
    step("rendu + contrôle qualité", [PY, "pc/render.py"], log)
    step("dossiers à poster", [PY, "pc/package.py"], log)
    (ROOT / "data" / "tableau.md").write_text(dashboard(log), "utf-8")
    print((ROOT / "data" / "tableau.md").read_text("utf-8"))
    if not a.no_push:
        subprocess.run(["git", "add", "analysis", "queue.json", "catalog.json", "data", "docs/controle",
                        "docs/BILAN.md", "docs/POLITIQUE.md", "docs/MEMOIRE.md", "docs/SONS.md", "study"]
                       + (["docs/retention"] if (ROOT / "docs" / "retention").exists() else []), cwd=ROOT)
        r = subprocess.run(["git", "commit", "-m", f"cycle PC {datetime.now():%Y-%m-%d %H:%M}"], cwd=ROOT)
        if r.returncode == 0:
            subprocess.run(["git", "push", "origin", BRANCH], cwd=ROOT)


if __name__ == "__main__":
    main()
