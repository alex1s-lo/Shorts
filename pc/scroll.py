"""PC : l'agent qui scrolle. Il voit ce que l'algorithme pousse CETTE SEMAINE, ce que la recherche ne montre pas.

python pc/scroll.py                      récents les plus vus + outliers des chaînes de la niche + étude des pépites
python pc/scroll.py --intensif           phase d'apprentissage (beaucoup plus de requêtes et de chaînes)
python pc/scroll.py --browser            essayer aussi le fil Shorts et TikTok (bloqués le 13/12/2026)
python pc/scroll.py --feed 80 --study 12 --days 14

1. **Fil YouTube Shorts** (navigateur anonyme, Playwright) : part de quelques Shorts Fortnite pour régler le fil,
   puis swipe comme un vrai spectateur : il reste 6-10 s sur ce qui parle de Fortnite/gaming et passe vite le
   reste, si bien que l'algorithme lui sert de plus en plus la niche. Il note chaque Short servi.
2. **Récents qui marchent** : les Shorts les plus vus publiés cette semaine (ce mois en --intensif), par requête.
2 bis. **Outliers des chaînes de la niche** : pour chaque chaîne vue (et celles de study/), ses Shorts récents qui
   font au moins 3 fois sa médiane : le format a marché, pas la chaîne. (Remplace le fil quand il est bloqué.)
3. **TikTok** (anonyme) : vidéos des hashtags Fortnite ; pour chacune les vues et **le nom exact du son**.
4. Pour tout ce qui a été vu : vues, âge, abonnés de la chaîne -> **vues par jour** et **ratio vues/abonnés**
   (un Short à 300 k vues sur une chaîne de 2 k abonnés = une pépite : c'est le format qui a marché, pas la
   chaîne). Les meilleures pépites récentes passent à l'étude complète (study/<id>/ : images + son).
5. Rapport : data/veille/<date>.md (+ .json) : pépites, formats, **sons qui montent** (comparé à la veille
   précédente). La skill `veille-tendances` le lit.

Jamais connecté à ton compte (profil de navigateur vierge, dans SHORTS_DIR/scroll_profile) : aucun like, aucun
commentaire, aucun abonnement, tes recommandations ne changent pas. Aucune vidéo gardée.
Installation (une fois) : pip install playwright && python -m playwright install chromium
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import shutil
import sys
import tempfile
import time
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import study  # noqa: E402
from shorts.config import WORK  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
VEILLE = ROOT / "data" / "veille"
NICHE = re.compile(r"fortnite|fortnight|\bog\b|chapter ?1|season ?\d|tilted|battle ?pass|victory royale|"
                   r"\bv-?bucks\b|emote|gaming|nostalg", re.I)
# Une pépite doit parler de Fortnite et venir d'un créateur (les trailers officiels = l'actu, pas un format à copier)
FORTNITE = re.compile(r"fortnite|fortnight|victory royale|tilted|battle ?bus|\bv-?bucks\b|\bfn\b", re.I)
OFFICIAL = {"fortnite", "epic games", "fortnite competitive", "netflix", "fortnitebrfeed"}  # + rediffuseurs de trailers


from shorts.memoire import NOSTALGIA  # noqa: E402  (la niche : une seule définition)


def nostalgia(d: dict) -> bool:
    return bool(NOSTALGIA.search(d.get("title") or ""))


def creator_pick_ok(d: dict) -> bool:
    return bool(FORTNITE.search(f"{d.get('title') or ''} {d.get('channel') or ''}")) and \
        (d.get("channel") or "").strip().lower() not in OFFICIAL


SEEDS_QUERIES = ["fortnite og nostalgia #shorts", "fortnite 2018 #shorts", "fortnite #shorts"]
# Mode intensif (phase d'apprentissage) : plusieurs « bulles » de l'algorithme, chacune dans un profil vierge
BUBBLES = {
    "nostalgie": ["fortnite og nostalgia #shorts", "fortnite chapter 1 memories #shorts", "old fortnite #shorts"],
    "fortnite": ["fortnite #shorts", "fortnite funny moments #shorts", "fortnite clip #shorts"],
    "gaming_nostalgie": ["gaming nostalgia #shorts", "childhood games nostalgia #shorts", "2018 nostalgia #shorts"],
    "edits": ["fortnite edit #shorts", "fortnite montage #shorts", "fortnite og edit #shorts"],
}
TIKTOK_TAGS_PLUS = ["fortnitememories", "fortnitechapter1", "fortniteedit", "gamingnostalgia", "fortnitefunny",
                    "fortnite2018", "nostalgia"]
RECENT_QUERIES = study.QUERIES[:6] + study.QUERIES_GENERAL[:4]
TIKTOK_TAGS = ["fortniteog", "fortnitenostalgia", "fortnite", "fortniteclips", "ogfortnite"]
SEED_WATCH, WATCH, SKIP = 12, (6, 10), (1.0, 2.0)  # secondes : régler le fil, regarder, swiper
BASE = "https://www.youtube.com"
CONSENT_BUTTONS = ["Tout refuser", "Reject all", "Refuser tout"]  # refuser seulement, jamais « tout accepter »


def _exe() -> dict:
    """SHORTS_CHROMIUM : chemin d'un Chromium déjà installé (sinon celui de `playwright install chromium`)."""
    e = os.environ.get("SHORTS_CHROMIUM")
    return {"executable_path": e} if e else {}


# ---------- 1. Le fil YouTube Shorts ----------
def _dismiss_consent(page) -> None:
    for _ in range(10):  # la redirection vers consent.youtube.com peut prendre quelques secondes
        if "consent." in page.url:
            break
        time.sleep(0.5)
    for label in CONSENT_BUTTONS:  # bandeau cookies (UE) : on refuse si possible
        try:
            b = page.get_by_role("button", name=label)
            if b.count():
                b.first.click(timeout=3000)
                page.wait_for_load_state("domcontentloaded", timeout=15000)
                time.sleep(1.5)
                return
        except Exception:  # noqa: BLE001
            pass


def _current_short(page) -> dict | None:
    m = re.search(r"/shorts/([\w-]{6,})", page.url)
    if not m:
        return None
    title = re.sub(r"\s*-\s*YouTube\s*$", "", page.title() or "")
    try:
        channel = page.evaluate("""() => {
            const a = document.querySelector('ytd-reel-video-renderer[is-active] #channel-name a, '
              + 'ytd-reel-video-renderer[is-active] ytd-channel-name a, [is-active] .ytReelChannelBarViewModelChannelName a');
            return a ? a.textContent.trim() : null; }""")
    except Exception:  # noqa: BLE001
        channel = None
    return {"id": m.group(1), "title": title, "channel": channel, "url": f"https://www.youtube.com/shorts/{m.group(1)}"}


def scroll_feed(n: int, seeds: list[str], headless: bool = True, bubble: str = "") -> list[dict]:
    from playwright.sync_api import sync_playwright
    prof = WORK / f"scroll_profile{'_' + bubble if bubble else ''}"  # profil vierge, jamais ton compte
    seen: list[dict] = []
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(str(prof), headless=headless, locale="en-US",
                                                    viewport={"width": 420, "height": 860}, **_exe())
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        for k, sid in enumerate(seeds[:4]):  # régler le fil : regarder quelques Shorts de la niche en entier
            page.goto(f"{BASE}/shorts/{sid}", wait_until="domcontentloaded")
            if k == 0:
                _dismiss_consent(page)
            time.sleep(SEED_WATCH)
        last = (_current_short(page) or {}).get("id")
        for i in range(n):
            page.keyboard.press("ArrowDown")
            s = None
            for _ in range(25):  # attendre que le Short suivant soit vraiment affiché (adresse changée)
                time.sleep(0.2)
                s = _current_short(page)
                if s and s["id"] != last:
                    break
            if not s or s["id"] == last:
                continue
            time.sleep(0.6)  # le titre suit l'adresse de peu
            s = _current_short(page) or s
            last = s["id"]
            s["niche"] = bool(NICHE.search(f"{s['title']} {s.get('channel') or ''}"))
            s["rank"] = i
            s["bubble"] = bubble or "fil"
            seen.append(s)
            # comme un vrai spectateur de la niche : on regarde ce qui nous intéresse, on swipe le reste
            time.sleep(random.uniform(*WATCH) if s["niche"] else random.uniform(*SKIP))
            print(f"  fil {i + 1:>3}/{n} {'*' if s['niche'] else ' '} {s['title'][:70]}")
        ctx.close()
    return seen


# ---------- 3. TikTok ----------
def tiktok_tags(tags: list[str], per_tag: int = 30, headless: bool = True) -> list[dict]:
    from playwright.sync_api import sync_playwright
    out: dict[str, dict] = {}
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(str(WORK / "scroll_profile_tt"), headless=headless,
                                                    locale="en-US", viewport={"width": 1280, "height": 900}, **_exe())
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        for tag in tags:
            try:
                page.goto(f"https://www.tiktok.com/tag/{tag}", wait_until="domcontentloaded", timeout=30000)
                time.sleep(5)
                for _ in range(4):  # faire défiler la page du hashtag
                    page.mouse.wheel(0, 2500)
                    time.sleep(2)
                links = page.evaluate("""() => [...new Set([...document.querySelectorAll('a[href*="/video/"]')]
                                           .map(a => a.href.split('?')[0]))]""")
            except Exception as e:  # noqa: BLE001  (TikTok bloque parfois les navigateurs automatisés)
                print(f"  TikTok #{tag} inaccessible : {str(e)[:80]}")
                continue
            for url in links[:per_tag]:
                out.setdefault(url, {"url": url, "tag": tag, "platform": "tiktok"})
            print(f"  TikTok #{tag} : {len(links)} vidéos")
        ctx.close()
    return list(out.values())


# ---------- 4. Mesurer ----------
def details(url: str, cookies: str | None) -> dict | None:
    r = study.ytdlp(["-J", "--skip-download", url], cookies if "youtube" in url else None)
    if r.returncode:
        return None
    i = json.loads(r.stdout)
    up = i.get("upload_date") or (date.fromtimestamp(i["timestamp"]).strftime("%Y%m%d") if i.get("timestamp") else None)
    return {"id": i.get("id"), "url": i.get("webpage_url") or url, "title": i.get("title"),
            "channel": i.get("channel") or i.get("uploader"), "followers": i.get("channel_follower_count"),
            "views": i.get("view_count"), "likes": i.get("like_count"), "comments": i.get("comment_count"),
            "duration": i.get("duration"), "upload_date": up, "channel_url": i.get("channel_url") or i.get("uploader_url"),
            "sound": study.sound_of({"track": i.get("track"), "artist": i.get("artist") or
                                     ", ".join(i.get("artists") or []) or None,
                                     "sound_in_description": study.sound_from_description(i.get("description") or "")})}


def score(d: dict, today: date | None = None) -> dict:
    """vues/jour et ratio vues/abonnés ; `hot` = récent et au-dessus du lot (pépite)."""
    today = today or date.today()
    d = dict(d)
    up = d.get("upload_date")
    age = max(1, (today - date(int(up[:4]), int(up[4:6]), int(up[6:8]))).days) if up else None
    v = d.get("views") or 0
    d["age_days"] = age
    d["views_per_day"] = round(v / age) if age else None
    d["outlier"] = round(v / max(d.get("followers") or 0, 1000), 1) if d.get("followers") is not None else None
    return d


def parse_rss(xml_text: str) -> list[dict]:
    """Flux RSS public d'une chaîne YouTube (15 dernières vidéos) : id, titre, date, vues."""
    import xml.etree.ElementTree as ET
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
          "m": "http://search.yahoo.com/mrss/"}
    out = []
    for e in ET.fromstring(xml_text).findall("a:entry", ns):
        st = e.find("m:group/m:community/m:statistics", ns)
        out.append({"id": e.findtext("yt:videoId", namespaces=ns), "title": e.findtext("a:title", namespaces=ns),
                    "published": (e.findtext("a:published", namespaces=ns) or "")[:10],
                    "view_count": int(st.get("views")) if st is not None and st.get("views") else None})
    return [x for x in out if x["id"]]


def channel_rss(channel_url: str) -> list[dict]:
    """Repli quand l'onglet Shorts ne répond pas : le flux RSS officiel (public, sans connexion)."""
    import re as _re
    import urllib.request
    m = _re.search(r"/channel/(UC[\w-]+)", channel_url or "")
    if not m:
        return []
    try:
        with urllib.request.urlopen(f"https://www.youtube.com/feeds/videos.xml?channel_id={m.group(1)}",
                                    timeout=20) as f:
            return parse_rss(f.read().decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        print("  RSS impossible :", channel_url, str(e)[:100])
        return []


def channel_shorts(channel_url: str, n: int, cookies: str | None) -> list[dict]:
    """Les n derniers Shorts d'une chaîne (onglet Shorts, du plus récent au plus ancien), avec leurs vues.
    Repli : flux RSS de la chaîne (15 dernières vidéos, Shorts et longues : la durée est vérifiée ensuite)."""
    r = study.ytdlp(["--flat-playlist", "-J", "--playlist-end", str(n), channel_url.rstrip("/") + "/shorts"], cookies)
    if r.returncode:
        return [e for e in channel_rss(channel_url) if e.get("view_count") is not None]
    entries = [e for e in json.loads(r.stdout).get("entries") or [] if e.get("id")]
    if entries and all(e.get("view_count") is None for e in entries):
        # l'onglet Shorts ne donne plus les vues en liste : les lire Short par Short (plus lent, mais fiable)
        for e in entries:
            d = details(e.get("url") or f"https://www.youtube.com/shorts/{e['id']}", cookies)
            e["view_count"] = (d or {}).get("views")
    return [e for e in entries if e.get("view_count") is not None]


def channel_outliers(entries: list[dict], recent: int = 20, factor: float = 3.0, min_views: int = 20_000) -> list[dict]:
    """La méthode des pros : un Short qui fait `factor` fois la médiane de SA chaîne, parmi ses `recent` derniers.
    Ce n'est pas la chaîne qui a marché, c'est le format, le hook ou le son."""
    views = sorted(e["view_count"] for e in entries)
    if len(views) < 6:
        return []
    med = max(views[len(views) // 2], 1)
    out = []
    for e in entries[:recent]:
        if e["view_count"] >= max(factor * med, min_views):
            out.append({**e, "channel_ratio": round(e["view_count"] / med, 1), "channel_median": med})
    return out


def pick(items: list[dict], days: int, k: int) -> list[dict]:
    """Les k meilleures pépites récentes : vues/jour, bonus si la chaîne est petite (outlier)."""
    fresh = [d for d in items if d.get("age_days") and d["age_days"] <= days and (d.get("views") or 0) >= 20_000
             and (d.get("duration") or 0) <= 180]
    ranked = sorted(fresh, key=lambda d: -(d["views_per_day"] * (1 + min(d.get("outlier") or 1, 50) / 10)
                                            * (1 + min(d.get("channel_ratio") or 1, 20) / 5)))
    # Au moins les deux tiers des places pour la niche nostalgie : c'est elle qu'on veut apprendre
    nos = [d for d in ranked if nostalgia(d)][:max(1, (2 * k + 2) // 3)]
    rest = [d for d in ranked if d not in nos][:k - len(nos)]
    return sorted(nos + rest, key=ranked.index)


# ---------- 5. Rapport ----------
def sounds_of(items: list[dict]) -> Counter:
    c: Counter = Counter()
    for d in items:
        if d.get("sound") and "original sound" not in d["sound"].lower():
            c[d["sound"]] += 1
    return c


def previous_report(today: date) -> dict | None:
    olds = sorted(p for p in VEILLE.glob("*.json") if p.stem < today.isoformat() and "_" not in p.stem)
    return json.loads(olds[-1].read_text("utf-8")) if olds else None


def report(items: list[dict], feed: list[dict], hot: list[dict], today: date | None = None, suffix: str = "") -> Path:
    today = today or date.today()
    VEILLE.mkdir(parents=True, exist_ok=True)
    snd = sounds_of(items)
    prev = previous_report(today)
    prev_snd = Counter(prev.get("sounds", {})) if prev else Counter()
    niche = [f for f in feed if f.get("niche")]
    lines = [f"# Veille du {today.isoformat()} (pc/scroll.py)", "",
             f"Fil Shorts : {len(feed)} Shorts servis, dont {len(niche)} de la niche "
             f"({round(100 * len(niche) / max(len(feed), 1))} %). Vidéos mesurées : {len(items)}.", ""]
    for bub in sorted({f.get("bubble", "fil") for f in feed}):
        fb = [f for f in feed if f.get("bubble", "fil") == bub]
        lines.append(f"- bulle « {bub} » : {len(fb)} Shorts, {sum(f['niche'] for f in fb)} de la niche")
    lines += ["",
             "## Pépites récentes (étudiées en détail dans study/)", "",
             "| Vues/jour | Vues | Âge | Vues/abonnés | Plateforme | Titre | Son |", "|---|---|---|---|---|---|---|"]
    for d in hot:
        t = (d.get("title") or "").replace("|", "/")[:70]
        plat = "tiktok" if "tiktok" in d["url"] else "youtube"
        lines.append(f"| {d['views_per_day']:,} | {d.get('views') or 0:,} | {d['age_days']} j | {d.get('outlier') or '?'} "
                     f"| {plat} | [{t}]({d['url']}) | {d.get('sound') or ''} |")
    lines += ["", "## Sons des vidéos vues (hors « original sound »)", "",
              "| Son | Vidéos | Avant | Tendance |", "|---|---|---|---|"]
    for s, n in snd.most_common(20):
        p = prev_snd.get(s, 0)
        trend = "NOUVEAU" if prev and not p else ("monte" if n > p else ("stable" if n == p else "baisse"))
        lines.append(f"| {s} | {n} | {p if prev else '-'} | {trend if prev else '-'} |")
    lines += ["", "## Ce que le fil a servi (niche, dans l'ordre)", ""]
    lines += [f"- {f['title'][:90]} ({f.get('channel') or '?'})" for f in niche[:40]] or ["- rien"]
    actu = sorted((d for d in items if (d.get("channel") or "").strip().lower() in OFFICIAL
                   and FORTNITE.search(d.get("title") or "")), key=lambda d: -(d.get("views_per_day") or 0))[:8]
    if actu:
        lines += ["", "## Actu Fortnite (chaîne officielle : pas un format à copier, mais le contexte du moment)", ""]
        lines += [f"- {d.get('title')} ({d.get('views') or 0:,} vues, {d.get('age_days')} j)" for d in actu]
    out = VEILLE / f"{today.isoformat()}{suffix}.md"
    out.write_text("\n".join(lines) + "\n", "utf-8")
    (VEILLE / f"{today.isoformat()}{suffix}.json").write_text(json.dumps(
        {"date": today.isoformat(), "feed": feed, "items": items, "hot": [d["url"] for d in hot],
         "sounds": dict(snd)}, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return out


# ---------- Tout ----------
def diag(ck: str | None) -> None:
    """Montre étape par étape ce que renvoient la recherche et une chaîne, avec et sans cookies."""
    for cookies in ([ck, None] if ck else [None]):
        print(f"=== cookies : {cookies or 'aucun'}")
        for recent in (False, "week", True):
            r = study.search("fortnite og nostalgia", 20, cookies, recent)
            print(f"recherche recent={recent!r} : {len(r)} vidéos ; 1re : "
                  f"{ {k: r[0].get(k) for k in ('id', 'title', 'duration', 'view_count', 'url', 'channel_url')} if r else '-'}")
        known = details("https://www.youtube.com/shorts/jwDKcsbkyiw", cookies) or {}
        ch = known.get("channel_url") or "https://www.youtube.com/@KobesShorts"
        raw = study.ytdlp(["--flat-playlist", "-J", "--playlist-end", "8", ch + "/shorts"], cookies)
        print(f"chaîne brute : code {raw.returncode} ; erreur : {raw.stderr.strip()[-200:]}")
        if raw.returncode == 0:
            es = json.loads(raw.stdout).get("entries") or []
            print(f"  {len(es)} entrées ; clés de la 1re : {sorted(es[0].keys()) if es else '-'}")
            print(f"  view_count des 3 premières : {[e.get('view_count') for e in es[:3]]}")
        cs = channel_shorts(ch, 8, cookies)
        print(f"channel_shorts : {len(cs)} Shorts avec vues ; outliers : {len(channel_outliers(cs))}")
        rss = channel_rss(ch)
        print(f"RSS de la chaîne : {len(rss)} vidéos ; 1re : {rss[0] if rss else '-'}")
        d = details("https://www.youtube.com/shorts/jwDKcsbkyiw", cookies)
        print(f"details d'un Short connu : {d and {k: d.get(k) for k in ('views', 'age_days', 'channel_url')}}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--feed", type=int, default=60, help="nombre de Shorts à swiper dans le fil")
    p.add_argument("--days", type=int, default=21, help="« récent » = publié il y a moins de N jours")
    p.add_argument("--study", type=int, default=10, help="pépites à étudier en détail (images + son)")
    p.add_argument("--no-browser", action="store_true", help="(défaut) sans navigateur")
    p.add_argument("--browser", action="store_true",
                   help="essayer le fil Shorts et TikTok dans un navigateur anonyme (bloqués par YouTube/TikTok le 13/12/2026)")
    p.add_argument("--channels", type=int, default=25, help="chaînes de la niche dont on cherche les outliers")
    p.add_argument("--no-tiktok", action="store_true")
    p.add_argument("--show", action="store_true", help="voir le navigateur (sinon invisible)")
    p.add_argument("--cookies-from", help="pour yt-dlp seulement (accord de l'utilisateur), jamais le navigateur")
    p.add_argument("--intensif", action="store_true",
                   help="phase d'apprentissage : 4 bulles x 100 Shorts, plus de TikTok et de récents, 40 pépites")
    p.add_argument("--rapide", action="store_true",
                   help="essai de 5 minutes avant la vraie veille : 2 requêtes, 3 chaînes, 1 Short étudié")
    p.add_argument("--diag", action="store_true",
                   help="diagnostic : 1 recherche + 1 chaîne, affiche ce que yt-dlp renvoie (pour réparer la veille)")
    a = p.parse_args()
    if a.diag:
        diag(a.cookies_from)
        return
    if a.intensif:
        a.feed, a.study, a.days = max(a.feed, 100), max(a.study, 40), max(a.days, 30)
    ck = a.cookies_from
    urls: dict[str, dict] = {}
    feed: list[dict] = []
    if a.intensif:
        a.channels = max(a.channels, 50)
    if a.browser and not a.no_browser:
        bubbles = BUBBLES if a.intensif else {"": SEEDS_QUERIES}
        for name, queries in bubbles.items():
            seeds = [e["id"] for q in queries for e in study.search(q, 5, ck)]
            random.shuffle(seeds)
            print(f"\n--- fil {name or 'Shorts'} ({a.feed} Shorts) ---")
            try:
                feed += scroll_feed(a.feed, seeds, headless=not a.show, bubble=name)
            except Exception as e:  # noqa: BLE001
                print("  ! fil Shorts impossible :", str(e)[:200],
                      "(pip install playwright ; python -m playwright install chromium)")
        for f in feed:
            if f["niche"]:
                urls.setdefault(f["url"], {"seen_in": f"fil {f['bubble']}"})
        if not a.no_tiktok:
            tags = TIKTOK_TAGS + (TIKTOK_TAGS_PLUS if a.intensif else [])
            try:
                for t in tiktok_tags(tags, per_tag=60 if a.intensif else 30, headless=not a.show):
                    urls.setdefault(t["url"], {"seen_in": f"tiktok #{t['tag']}"})
            except Exception as e:  # noqa: BLE001
                print("  ! TikTok impossible :", str(e)[:200])
    if a.rapide:
        a.intensif, a.channels, a.study, a.days = False, 3, 1, max(a.days, 30)
    queries = RECENT_QUERIES[:2] if a.rapide else (study.QUERIES + study.QUERIES_GENERAL) if a.intensif else RECENT_QUERIES
    for q in queries:
        for e in study.search(q, 20 if a.rapide else 80 if a.intensif else 40, ck,
                              recent="month" if a.intensif or a.rapide else "week"):
            if (e.get("view_count") or 0) >= 5_000:
                urls.setdefault(f"https://www.youtube.com/shorts/{e['id']}", {"seen_in": f"récents : {q}"})
    # Mémoire : re-mesurer les pépites des semaines passées -> leur vitesse réelle (shorts/memoire.py)
    mem_p = Path(__file__).resolve().parent.parent / "data" / "memoire.json"
    if mem_p.exists() and not a.rapide:
        for m in json.loads(mem_p.read_text("utf-8")).get("items", [])[:40]:
            if m.get("url") and (m.get("outlier") or 0) >= 3:
                urls.setdefault(m["url"], {"seen_in": "mémoire : re-mesure d'une pépite passée"})
    print(f"\n{len(urls)} vidéos à mesurer")
    items = []
    for url, extra in urls.items():
        d = details(url, ck)
        if d and d.get("views") is not None:
            items.append(score({**d, **extra}))
    # Outliers par chaîne : les chaînes de la niche (vues ci-dessus + celles déjà étudiées)
    chans: dict[str, str] = {}
    for d in items:
        if d.get("channel_url") and NICHE.search(d.get("title") or ""):
            chans.setdefault(d["channel_url"], d.get("channel") or "")
    for mp in (study.STUDY.glob("*/meta.json") if study.STUDY.exists() else []):
        m = json.loads(mp.read_text("utf-8"))
        if not m.get("channel_url") and a.intensif:  # anciennes fiches : retrouver la chaîne une fois pour toutes
            d = details(m["url"], ck)
            if d and d.get("channel_url"):
                m["channel_url"] = d["channel_url"]
                mp.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", "utf-8")
        if m.get("channel_url"):
            chans.setdefault(m["channel_url"], m.get("channel") or "")
    seen_ids = {d.get("id") for d in items}
    for curl, cname in list(chans.items())[:a.channels]:
        outs = channel_outliers(channel_shorts(curl, 60, ck))
        print(f"  chaîne {cname[:30]:30} : {len(outs)} outlier(s)")
        for e in outs:
            if e["id"] in seen_ids:
                continue
            d = details(f"https://www.youtube.com/shorts/{e['id']}", ck)
            if d and d.get("views") is not None:
                items.append(score({**d, "seen_in": f"outlier de {cname} (x{e['channel_ratio']} sa médiane)",
                                    "channel_ratio": e["channel_ratio"]}))
                seen_ids.add(e["id"])
    if not items:
        print("\n!!! VEILLE EN ÉCHEC : aucune vidéo mesurée. Lancer `python pc/scroll.py --diag` et envoyer la sortie.")
        report(items, feed, [], suffix="_rapide" if a.rapide else "")
        sys.exit(2)
    pool = [d for d in items if creator_pick_ok(d)]  # pas de One Piece, de Valorant ni de trailers officiels
    hot = pick(pool, a.days, a.study)
    if len(hot) < a.study:  # la recherche normale renvoie surtout de vieux succès : élargir à 6 mois, toujours par vues/jour
        ids = {d["id"] for d in hot}
        hot += [d for d in pick(pool, 180, a.study) if d["id"] not in ids][:a.study - len(hot)]
    print(f"{len(items)} vidéos mesurées, {len(hot)} pépites retenues")
    done = {p.name for p in study.STUDY.iterdir()} if study.STUDY.exists() else set()
    tmp = Path(tempfile.mkdtemp())
    try:
        for d in hot:
            if d["id"] in done:
                continue
            got = study.fetch(d["id"], tmp, ck if "youtube" in d["url"] else None, url=d["url"])
            if not got:
                print("  échec", d["url"])
                continue
            m = study.study_one(*got)
            meta_p = study.STUDY / m["id"] / "meta.json"
            meta = json.loads(meta_p.read_text("utf-8"))
            meta.update({"veille": date.today().isoformat(), "seen_in": d.get("seen_in"), "outlier": d.get("outlier")})
            meta_p.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", "utf-8")
            got[1].unlink(missing_ok=True)
            print(f"  étudié {m['views']:>12,} vues  {m['title']}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    study.write_index()
    print("Rapport :", report(items, feed, hot, suffix="_rapide" if a.rapide else ""))


if __name__ == "__main__":
    main()
