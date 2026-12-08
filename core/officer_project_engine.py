# Barèmes officiels Officer Project (durée : 2 jours, 4 coffres de paliers + classement Top 1000)

OFFICER_PROJECT_BAREMES = {
    1: {
        "type": 1,
        "nom": "Officer Project — Type 1 (Mercredi)",
        "recompense_finale": "Forgehammers (Marteaux de Forge)",
        "objectif_4_coffres": 320_000,
        "taches": (
            {
                "slug": "mithril",
                "nom": "Mithril (Ascension Red Gear)",
                "points": 60_000,
            },
            {
                "slug": "widget",
                "nom": "Widget Équipement Exclusif Héros",
                "points": 12_000,
            },
            {"slug": "forgehammer", "nom": "Hero Gear Forgehammer", "points": 6_000},
            {
                "slug": "charm_score",
                "nom": "Gain Score Charme (+1 pt = 70 pts · ~70 pts/plan)",
                "points": 4_900,
            },
            {
                "slug": "troops_t10_h",
                "nom": "Entraînement Troupes T10 (par 1h de speedup · ~35 troupes)",
                "points": 1_050,
            },
        ),
        "conseil": "Idéal pour vider Mithril, Forgehammers et Entraînement T10/T11 (30/37 pts par troupe) — évitez de dépenser vos éclats de héros ce jour-là (0 pt en Type 1).",
    },
    2: {
        "type": 2,
        "nom": "Officer Project — Type 2 (Dimanche)",
        "recompense_finale": "Charm Designs (Plans de Charme)",
        "objectif_4_coffres": 350_000,
        "taches": (
            {
                "slug": "widget",
                "nom": "Widget Équipement Exclusif Héros",
                "points": 12_000,
            },
            {"slug": "forgehammer", "nom": "Hero Gear Forgehammer", "points": 6_000},
            {
                "slug": "mythic_shard",
                "nom": "Éclat Héros Mythique (Or)",
                "points": 3_040,
            },
            {
                "slug": "epic_shard",
                "nom": "Éclat Héros Épique (Violet)",
                "points": 1_220,
            },
            {"slug": "rare_shard", "nom": "Éclat Héros Rare (Bleu)", "points": 350},
            {
                "slug": "gov_gear_score",
                "nom": "Gain Score Governor Gear (+1 pt = 70 pts · ~35 Visions/Fils)",
                "points": 4_900,
            },
        ),
        "conseil": "Seul type où les Éclats de Héros (3 040 / 1 220 / 350 pts) et le Governor Gear (70 pts/pt) rapportent des points — gardez vos troupes pour le Type 1.",
    },
}

# Ordre de dépense préservant au maximum les ressources clés du KvK Prep :
# En Type 2 (Dimanche) : Gov Gear (KvK J5) -> Éclats Épiques -> Forgehammers (KvK J5) -> Éclats Mythiques (KvK J2) -> Widgets (KvK J5)
# En Type 1 (Mercredi) : Charmes (KvK J1) -> Troupes (KvK J4) -> Forgehammers (KvK J5) -> Mithril (KvK J4) -> Widgets (KvK J5)
PRIORITE_EPARGNE_KVK = {
    1: ("charm_score", "troops_t10_h", "forgehammer", "mithril", "widget"),
    2: (
        "gov_gear_score",
        "epic_shard",
        "forgehammer",
        "mythic_shard",
        "widget",
        "rare_shard",
    ),
}


def calculer_plan_minimal_milestones(
    stocks_joueur: dict[str, int],
    type_event: int = 2,
    objectif_cible: int = 350_000,
) -> dict:
    """
    Calcule la dépense minimale stricte pour atteindre `objectif_cible` (ex: 350 000 pts)
    en consommant en priorité les ressources ayant le moins d'impact sur le KvK Prep imminent.
    """
    t_num = 2 if int(type_event) == 2 else 1
    meta = OFFICER_PROJECT_BAREMES[t_num]
    baremes_map = {t["slug"]: t for t in meta["taches"]}
    ordre_epargne = PRIORITE_EPARGNE_KVK[t_num]

    reste_a_faire = max(0, int(objectif_cible))
    plan_lignes = []
    points_plan = 0

    for slug in ordre_epargne:
        if slug not in baremes_map:
            continue
        t_info = baremes_map[slug]
        dispo = max(0, int(stocks_joueur.get(slug, 0)))
        pts_u = int(t_info["points"])

        if reste_a_faire > 0 and dispo > 0 and pts_u > 0:
            qte_necessaire = (reste_a_faire + pts_u - 1) // pts_u
            qte_retenue = min(dispo, qte_necessaire)
        else:
            qte_retenue = 0

        pts_ligne = qte_retenue * pts_u
        points_plan += pts_ligne
        reste_a_faire = max(0, reste_a_faire - pts_ligne)

        plan_lignes.append(
            {
                "slug": slug,
                "nom": t_info["nom"],
                "stock_dispo": dispo,
                "qte_conseillee": qte_retenue,
                "stock_epargne_kvk": dispo - qte_retenue,
                "points_plan": pts_ligne,
            }
        )

    return {
        "objectif_cible": int(objectif_cible),
        "points_plan": points_plan,
        "objectif_atteint": points_plan >= int(objectif_cible),
        "lignes": plan_lignes,
    }


def simuler_officer_project(
    stocks_joueur: dict[str, int],
    type_event: int = 1,
    objectif_custom: int | None = None,
) -> dict:
    """Calcule les points Officer Project (Type 1 ou Type 2) depuis l'inventaire du joueur."""
    t_num = 2 if int(type_event) == 2 else 1
    meta = OFFICER_PROJECT_BAREMES[t_num]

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

    plan_minimal = calculer_plan_minimal_milestones(
        stocks_joueur=stocks_joueur,
        type_event=t_num,
        objectif_cible=cible,
    )

    return {
        "type": t_num,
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
        "plan_minimal": plan_minimal,
    }
