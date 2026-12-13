"""Calendrier des saisons Fortnite + repères nostalgiques par saison.

Chapitre 1 : dates recoupées (esports.gg, Dot Esports, déc. 2026).
Chapitres 2 à 5 : dates de mémoire, à ±quelques jours près ; suffisant pour dater une vidéo.
Les « repères » (lieux, objets, événements) servent à l'agent pour écrire des hooks : ils sont de
mémoire, donc à confirmer en regardant les images avant de les affirmer dans un Short.

Attention : la date de MISE EN LIGNE d'une vidéo peut être postérieure à la date où elle a été JOUÉE.
"""
from __future__ import annotations

from datetime import date

# (code, nom court, début, fin incluse, repères)
SEASONS: list[tuple[str, str, date, date, list[str]]] = [
    ("C1-PS", "Pré-saison", date(2017, 9, 12), date(2017, 10, 24),
     ["les tout débuts du Battle Royale", "Anarchy Acres", "Moisty Mire", "pas encore de Tilted"]),
    ("C1S1", "Saison 1", date(2017, 10, 25), date(2017, 12, 13),
     ["premier passe de combat", "Anarchy Acres", "Dusty Depot", "Moisty Mire"]),
    ("C1S2", "Saison 2 · Fort Knights", date(2017, 12, 14), date(2018, 2, 21),
     ["arrivée de Tilted Towers", "Shifty Shafts", "Lucky Landing", "skin Black Knight", "Snobby Shores"]),
    ("C1S3", "Saison 3 · Meteor Strike", date(2018, 2, 22), date(2018, 4, 30),
     ["la météorite dans le ciel", "Risky Reels", "Lonely Lodge", "skin Raven", "John Wick"]),
    ("C1S4", "Saison 4 · Brace for Impact", date(2018, 5, 1), date(2018, 7, 12),
     ["Dusty Divot (le cratère)", "Hop rocks", "mode Thanos (gant de l'infini)", "skins super-héros", "Carbide/Omega"]),
    ("C1S5", "Saison 5 · Worlds Collide", date(2018, 7, 12), date(2018, 9, 26),
     ["Paradise Palms", "Lazy Links", "les caddies et voiturettes de golf", "les failles", "Drift"]),
    ("C1S6", "Saison 6 · Darkness Rises", date(2018, 9, 27), date(2018, 12, 5),
     ["l'île flottante", "Leaky Lake", "Fortnitemares", "les familiers", "le cube Kevin"]),
    ("C1S7", "Saison 7 · You Better Watch Out", date(2018, 12, 6), date(2019, 2, 27),
     ["la neige et Polar Peak", "Frosty Flights", "les avions X-4", "Happy Hamlet", "l'Infinity Blade"]),
    ("C1S8", "Saison 8 · X Marks the Spot", date(2019, 2, 28), date(2019, 5, 8),
     ["le volcan", "les pirates et canons", "Sunny Steps", "Lazy Lagoon", "Peely"]),
    ("C1S9", "Saison 9 · The Future Is Yours", date(2019, 5, 9), date(2019, 7, 31),
     ["Neo Tilted", "Mega Mall", "les slipstreams", "le monstre contre le robot"]),
    ("C1SX", "Season X · Out of Time", date(2019, 8, 1), date(2019, 10, 13),
     ["les mechs B.R.U.T.E.", "les zones de faille", "l'événement « The End » (trou noir)"]),
    ("C2S1", "Chapitre 2 · Saison 1", date(2019, 10, 15), date(2020, 2, 19),
     ["nouvelle carte", "la pêche", "nager", "Sweaty Sands", "Holly Hedges"]),
    ("C2S2", "Chapitre 2 · Saison 2 · Top Secret", date(2020, 2, 20), date(2020, 6, 16),
     ["les agents (Midas)", "The Agency", "concert Travis Scott (avril 2020)"]),
    ("C2S3", "Chapitre 2 · Saison 3 · Splash Down", date(2020, 6, 17), date(2020, 8, 26),
     ["la carte inondée", "les requins", "Aquaman"]),
    ("C2S4", "Chapitre 2 · Saison 4 · Nexus War", date(2020, 8, 27), date(2020, 12, 1),
     ["Marvel", "Galactus", "pouvoirs de super-héros"]),
    ("C2S5", "Chapitre 2 · Saison 5 · Zero Point", date(2020, 12, 2), date(2021, 3, 15),
     ["les chasseurs (Mandalorien)", "la zone désertique", "les primes"]),
    ("C2S6", "Chapitre 2 · Saison 6 · Primal", date(2021, 3, 16), date(2021, 6, 7),
     ["armes de fortune", "animaux", "Lara Croft"]),
    ("C2S7", "Chapitre 2 · Saison 7 · Invasion", date(2021, 6, 8), date(2021, 9, 12),
     ["les extraterrestres", "les soucoupes", "Rick Sanchez"]),
    ("C2S8", "Chapitre 2 · Saison 8 · Cubed", date(2021, 9, 13), date(2021, 12, 4),
     ["les cubes", "Carnage", "le Sideways"]),
    ("C3S1", "Chapitre 3 · Saison 1", date(2021, 12, 5), date(2022, 3, 19),
     ["carte retournée", "Spider-Man", "glissade", "Daily Bugle"]),
    ("C3S2", "Chapitre 3 · Saison 2 · Resistance", date(2022, 3, 20), date(2022, 6, 4),
     ["mode zéro construction", "sprint", "Doctor Strange"]),
    ("C3S3", "Chapitre 3 · Saison 3 · Vibin'", date(2022, 6, 5), date(2022, 9, 17),
     ["Reality Tree", "Dark Vador", "Indiana Jones"]),
    ("C3S4", "Chapitre 3 · Saison 4 · Paradise", date(2022, 9, 18), date(2022, 12, 3),
     ["Chrome", "Spider-Gwen"]),
    ("C4S1", "Chapitre 4 · Saison 1", date(2022, 12, 4), date(2023, 3, 9),
     ["Unreal Engine 5", "augmentations", "Doom"]),
    ("C4S2", "Chapitre 4 · Saison 2 · MEGA", date(2023, 3, 10), date(2023, 6, 8),
     ["Mega City", "rails", "Eren (Attack on Titan)"]),
    ("C4S3", "Chapitre 4 · Saison 3 · Wilds", date(2023, 6, 9), date(2023, 8, 24),
     ["jungle", "Optimus Prime"]),
    ("C4S4", "Chapitre 4 · Saison 4 · Last Resort", date(2023, 8, 25), date(2023, 11, 2),
     ["braquages", "Vaults"]),
    ("C4-OG", "Fortnite OG (retour de la carte d'origine)", date(2023, 11, 3), date(2023, 12, 2),
     ["retour de Tilted et de la carte de 2017-2019", "record de joueurs"]),
    ("C5S1", "Chapitre 5 · Saison 1", date(2023, 12, 3), date(2024, 3, 7),
     ["Peter Griffin", "nouvelle carte"]),
]


def season_for(d: date) -> tuple[str, str, list[str]] | None:
    for code, name, start, end, cues in SEASONS:
        if start <= d <= end:
            return code, name, cues
    return None


def label(d: date) -> str:
    """Texte court pour un badge : « Saison 4 · mai 2018 », « Ch.2 Saison 2 · mai 2020 »."""
    mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
    when = f"{mois[d.month - 1]} {d.year}"
    s = season_for(d)
    if not s:
        return when
    code, name, _ = s
    if code.startswith("C1"):
        short = name.split(" · ")[0]
    elif code == "C4-OG":
        short = "Fortnite OG"
    else:
        short = f"Ch.{code[1]} Saison {code[3:]}"
    return f"{short} · {when}"


# Grands moments partagés par tous les joueurs : excellents hooks (« Tu y étais ? »).
# (date, nom, vérifié ?) — vérifié = recoupé par plusieurs sources presse en déc. 2026.
EVENTS: list[tuple[date, str, bool]] = [
    (date(2018, 3, 19), "mode Blitz (première version)", True),
    (date(2018, 5, 8), "mode Thanos / gant de l'infini (8-15 mai 2018)", True),
    (date(2018, 6, 30), "lancement de la fusée « Blast Off » (19h30 heure française)", True),
    (date(2018, 10, 26), "fonte du cube Kevin à Loot Lake (Fortnitemares)", False),
    (date(2019, 2, 2), "concert Marshmello à Pleasant Park", False),
    (date(2019, 5, 4), "éruption du volcan (« The Unvaulting »)", False),
    (date(2019, 7, 20), "combat du monstre contre le robot géant", False),
    (date(2019, 10, 13), "« The End » : la carte aspirée par le trou noir", False),
    (date(2020, 4, 23), "concert Travis Scott « Astronomical »", False),
]


def events_near(d: date, days: int = 10) -> list[str]:
    return [f"{n} ({e.isoformat()}{'' if ok else ', à vérifier'})" for e, n, ok in EVENTS if abs((e - d).days) <= days]
