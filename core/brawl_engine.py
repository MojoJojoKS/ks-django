# Barèmes officiels Alliance Brawl (Affrontement d'Alliance)
# Événement tactique axé sur l'entraînement de troupes, les soins et l'accélération des files.

ALLIANCE_BRAWL_BAREMES = {
    "nom": "Alliance Brawl — Bataille d'Alliance",
    "recompense_finale": "Coffres de Médailles & Accélérateurs Avancés",
    "objectif_4_coffres": 250_000,
    "taches": (
        {
            "slug": "troops_training",
            "nom": "Entraînement de Troupes (par 1h de speedup d'entraînement)",
            "points": 1_000,
        },
        {
            "slug": "troop_promotion",
            "nom": "Promotion de Troupes (T9 → T10 / T11, par unité)",
            "points": 35,
        },
        {
            "slug": "speedup_general",
            "nom": "Accélérateurs Universels / Combat (par 1h)",
            "points": 800,
        },
        {
            "slug": "troop_healing",
            "nom": "Guérison de Troupes blessées (par soldat soigné)",
            "points": 15,
        },
        {
            "slug": "rally_participation",
            "nom": "Participation aux Rallyes & Attaques ciblées (par attaque)",
            "points": 5_000,
        },
    ),
    "conseil": "Optimisez vos accélérations d'entraînement et vos promotions de troupes en activant le titre de Ministre de l'Éducation (+50%) pour maximiser les points sans épuiser vos stocks KvK.",
}


def simuler_alliance_brawl(
    stocks_joueur: dict[str, int],
    objectif_custom: int | None = None,
) -> dict:
    """Calcule les points Alliance Brawl depuis l'inventaire du joueur."""
    meta = ALLIANCE_BRAWL_BAREMES

    lignes = []
    total_points = 0
    for t in meta["taches"]:
        qte = max(0, int(stocks_joueur.get(t["slug"], 0)))
        pts = qte * t["points"]
        total_points += pts
        lignes.append(
            {
                "slug": t["slug"],
                "nom": t["nom"],
                "qte": qte,
                "points_unitaire": t["points"],
                "points_total": pts,
            }
        )

    cible = max(10_000, int(objectif_custom or meta["objectif_4_coffres"]))
    pct = round((total_points / cible) * 100, 1)

    return {
        "nom": meta["nom"],
        "recompense_finale": meta["recompense_finale"],
        "conseil": meta["conseil"],
        "lignes": lignes,
        "total_points": total_points,
        "objectif_4_coffres": cible,
        "pct_objectif": pct,
        "pct_barre": min(100, int(pct)),
        "coffres_completes": total_points >= cible,
        "manque_points": max(0, cible - total_points),
    }
