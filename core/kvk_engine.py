OBJECTIFS_KVK_OFFICIELS = {
    1: {"coffres": (30_000, 100_000, 200_000), "cible_standard": 200_000},
    2: {"coffres": (40_000, 120_000, 270_000), "cible_standard": 270_000},
    3: {"coffres": (80_000, 150_000, 300_000), "cible_standard": 300_000},
    4: {"coffres": (80_000, 150_000, 300_000), "cible_standard": 300_000},
    5: {"coffres": (40_000, 130_000, 250_000), "cible_standard": 250_000},
}

# Coffres supplémentaires et bonus de points débloqués par Olander (Skill Oration)
OLANDER_ORATION_PALIERS = {
    0: {"coffre_bonus": None, "bonus_pct": 0},
    1: {"coffre_bonus": 350_000, "bonus_pct": 2},
    2: {"coffre_bonus": 350_000, "bonus_pct": 4},
    3: {"coffre_bonus": 350_000, "bonus_pct": 6},
    4: {"coffre_bonus": 350_000, "bonus_pct": 8},
    5: {"coffre_bonus": 350_000, "bonus_pct": 10},
    6: {"coffre_bonus": 450_000, "bonus_pct": 12},
    7: {"coffre_bonus": 450_000, "bonus_pct": 14},
    8: {"coffre_bonus": 450_000, "bonus_pct": 16},
    9: {"coffre_bonus": 450_000, "bonus_pct": 18},
    10: {"coffre_bonus": 600_000, "bonus_pct": 20},
}

JOURS_KVK_PREP = (
    {
        "jour": 1,
        "nom": "Jour 1 — Construction, Truegold, Charmes & Intel",
        "actions_cles": (
            "Consommer Truegold / Tempered TG et Speedups Construction (30 pts/min) — Gardez vos Speedups Entraînement pour le Jour 4 !",
            "Améliorer les Governor Charms (70 pts/pt de score) si besoin pour atteindre le coffre de 200k.",
            "Conserver le lot d'Intel de 16:00 UTC de la veille pour l'exécuter après la RAZ (6 000 pts/mission).",
        ),
        "items_cibles": (
            {"slug": "truegold", "nom": "Truegold (Or Pur)", "points_unitaire": 2000},
            {
                "slug": "tempered_tg",
                "nom": "Tempered Truegold (TTG)",
                "points_unitaire": 30000,
            },
            {
                "slug": "speedup_construction_1h",
                "nom": "Speedup Construction (1h · 30 pts/min)",
                "points_unitaire": 1800,
            },
            {
                "slug": "speedup_general_1h",
                "nom": "Speedup Général (1h · 30 pts/min)",
                "points_unitaire": 1800,
            },
            {
                "slug": "charm_design",
                "nom": "Charm Design (Plan de Charme)",
                "points_unitaire": 4900,
            },
            {
                "slug": "charm_guide",
                "nom": "Charm Guide (Guide de Charme)",
                "points_unitaire": 4900,
            },
        ),
        "conseil_r4": "Déclenchez Loup Gris (+15%) et Double Temps (5 min) juste avant de lancer le chantier, puis demandez l'Aide d'Alliance !",
    },
    {
        "jour": 2,
        "nom": "Jour 2 — Héros, Roulette, Master Academy & Recherche",
        "actions_cles": (
            "Tirages Hero Roulette (8 000 pts/spin) et consommation des Éclats de Héros (3 040 pts Mythique / 1 220 pts Épique).",
            "Master Academy : dépenser Emblèmes d'Affinité (6 000 pts), Manuscrits (60 pts) et Speedups Maîtres (30 pts/min).",
            "Lancer les longues recherches Académie avec Truegold Dust (1 000 pts) et Speedups Recherche (30 pts/min).",
        ),
        "items_cibles": (
            {
                "slug": "roulette_spin",
                "nom": "Tirage Hero Roulette (1 500 gemmes)",
                "points_unitaire": 8000,
            },
            {
                "slug": "mythic_hero_shard",
                "nom": "Éclat de Héros Mythique (Or)",
                "points_unitaire": 3040,
            },
            {
                "slug": "epic_hero_shard",
                "nom": "Éclat de Héros Épique (Violet)",
                "points_unitaire": 1220,
            },
            {
                "slug": "master_emblem",
                "nom": "Emblème d'Affinité Master",
                "points_unitaire": 6000,
            },
            {
                "slug": "master_manuscript",
                "nom": "Manuscrit d'Expert",
                "points_unitaire": 60,
            },
            {
                "slug": "speedup_research_1h",
                "nom": "Speedup Recherche (1h · 30 pts/min)",
                "points_unitaire": 1800,
            },
            {
                "slug": "truegold_dust",
                "nom": "Truegold Dust (War Academy)",
                "points_unitaire": 1000,
            },
        ),
        "conseil_r4": "Attention : seuls les éclats spécifiques / compatibles selon les règles du serveur comptent (vérifiez l'onglet événement en jeu).",
    },
    {
        "jour": 3,
        "nom": "Jour 3 — Familiers (Taming Marks & Avancements) + Héros/Intel",
        "actions_cles": (
            "Raffiner les Familiers Gen 3+ avec les Advanced Taming Marks (15 000 pts/u) et Common Marks (1 150 pts/u).",
            "Valider les paliers d'Avancement Familiers (+10 niveaux = 50 pts/pt d'avancement).",
            "Compléter le coffre de 300k avec les missions Intel (6 000 pts), Roulette ou Charmes si nécessaire.",
        ),
        "items_cibles": (
            {
                "slug": "adv_taming_mark",
                "nom": "Advanced Taming Mark (Familiers)",
                "points_unitaire": 15000,
            },
            {
                "slug": "common_taming_mark",
                "nom": "Common Taming Mark (Familiers)",
                "points_unitaire": 1150,
            },
            {
                "slug": "pet_adv_materials",
                "nom": "Matériaux Avancement Pet (Manual/Potion/Medallion)",
                "points_unitaire": 2500,
            },
        ),
        "conseil_r4": "Journée décisive pour les joueurs F2P : chaque Advanced Mark rapporte 15 000 pts (même si vous annulez le roll !).",
    },
    {
        "jour": 4,
        "nom": "Jour 4 — Troupes (Promotions & Entraînement) + Mithril",
        "actions_cles": (
            "Promouvoir en priorité le stock de troupes T9 → T10 (1,8× plus de pts/min que l'entraînement neuf !).",
            "Activer le bonus Gemmes Capacité d'Entraînement + titre Ministre de l'Éducation avant de vider vos Speedups Entraînement.",
            "Consommer le Mithril (40 000 pts/u) — Gardez vos Forgehammers et Widgets pour le Jour 5 !",
        ),
        "items_cibles": (
            {
                "slug": "troops_to_promote",
                "nom": "Troupes prêtes à promouvoir (T9→T10 / T10→T11)",
                "points_unitaire": 25,
            },
            {
                "slug": "speedup_training_1h",
                "nom": "Speedup Entraînement (1h · ~35 troupes T10)",
                "points_unitaire": 2100,
            },
            {
                "slug": "mithril",
                "nom": "Mithril (Ascension Red Gear)",
                "points_unitaire": 40000,
            },
        ),
        "conseil_r4": "Ne dépensez PAS vos Speedups Généraux sur les troupes : réservez-les pour la Recherche / Construction (J1, J2, J5).",
    },
    {
        "jour": 5,
        "nom": "Jour 5 — Sprint Final : Governor Gear, Widgets, Hammers & Reliquats",
        "actions_cles": (
            "Améliorer le Governor Gear (36 pts/pt de score) — C'est l'UNIQUE jour de la semaine où il rapporte des points !",
            "Dépenser vos Widgets d'Équipement Exclusif (8 000 pts) et Forgehammers (4 000 pts).",
            "Écouler le reste de Truegold, Mithril, Advanced Marks, Intel (6 000 pts) et Speedups selon l'écart du royaume.",
        ),
        "items_cibles": (
            {
                "slug": "artisan_vision",
                "nom": "Vision d'Artisan (Gov Gear)",
                "points_unitaire": 126000,
            },
            {
                "slug": "gilded_threads",
                "nom": "Fils Dorés (Gov Gear)",
                "points_unitaire": 2520,
            },
            {
                "slug": "forgehammer",
                "nom": "Hero Gear Forgehammer",
                "points_unitaire": 4000,
            },
            {
                "slug": "exclusive_widget",
                "nom": "Widget Équipement Exclusif",
                "points_unitaire": 8000,
            },
        ),
        "conseil_r4": "Gardez vos améliorations de Governor Gear uniquement pour le Jour 5 (elles alourdissent aussi le matchmaking).",
    },
)


def simuler_points_kvk_joueur(
    stocks_joueur: dict[str, int],
    olander_oration_lvl: int = 0,
    objectifs_custom: dict[int, int] | None = None,
) -> dict:
    """
    Calcule le potentiel de points KvK Prep par jour avec les barèmes officiels 2026
    et le bonus d'Olander (Oration Niv. 1 à 10).
    """
    oration_info = OLANDER_ORATION_PALIERS.get(
        max(0, min(10, int(olander_oration_lvl))), OLANDER_ORATION_PALIERS[0]
    )
    mult_olander = 1.0 + (oration_info["bonus_pct"] / 100.0)
    coffre_olander = oration_info["coffre_bonus"]

    bilan_jours = []
    total_general = 0
    total_objectifs = 0

    for j_data in JOURS_KVK_PREP:
        num_j = j_data["jour"]
        details_items = []
        total_brut_jour = 0

        for item in j_data["items_cibles"]:
            qte = max(0, int(stocks_joueur.get(item["slug"], 0)))
            pts = int(round(qte * item["points_unitaire"] * mult_olander))
            total_brut_jour += pts
            details_items.append(
                {
                    "slug": item["slug"],
                    "nom": item["nom"],
                    "qte": qte,
                    "points_unitaire": item["points_unitaire"],
                    "points_total": pts,
                }
            )

        meta_obj = OBJECTIFS_KVK_OFFICIELS[num_j]
        cible_base = coffre_olander if coffre_olander else meta_obj["cible_standard"]
        obj_jour = max(1, int((objectifs_custom or {}).get(num_j, cible_base)))

        pct_obj = round((total_brut_jour / obj_jour) * 100, 1)
        atteint = total_brut_jour >= obj_jour

        total_general += total_brut_jour
        total_objectifs += obj_jour

        bilan_jours.append(
            {
                "jour": num_j,
                "nom": j_data["nom"],
                "actions_cles": j_data["actions_cles"],
                "conseil_r4": j_data["conseil_r4"],
                "items": details_items,
                "total_jour": total_brut_jour,
                "coffres_standards": meta_obj["coffres"],
                "coffre_olander": coffre_olander,
                "objectif_points": obj_jour,
                "pct_objectif": pct_obj,
                "pct_barre": min(100, int(pct_obj)),
                "objectif_atteint": atteint,
                "manque_points": max(0, obj_jour - total_brut_jour),
                "surplus_points": max(0, total_brut_jour - obj_jour),
            }
        )

    pct_global = (
        round((total_general / total_objectifs) * 100, 1)
        if total_objectifs > 0
        else 0.0
    )

    return {
        "jours": bilan_jours,
        "total_general": total_general,
        "total_objectifs": total_objectifs,
        "pct_global": pct_global,
        "pct_barre_globale": min(100, int(pct_global)),
        "olander_lvl": int(olander_oration_lvl),
        "olander_bonus_pct": oration_info["bonus_pct"],
        "coffre_olander": coffre_olander,
    }
