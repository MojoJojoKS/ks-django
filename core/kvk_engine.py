JOURS_KVK_PREP = (
    {
        "jour": 1,
        "nom": "Jour 1 — Construction & Truegold",
        "actions_cles": (
            "Amélioration des bâtiments (consommer les Truegold & accélérateurs de construction)",
            "Récolte des ressources sur la carte (lancer les marches 6h avant la RAZ)",
        ),
        "items_cibles": (
            {"slug": "truegold", "nom": "Truegold", "points_unitaire": 2000},
            {"slug": "speedup_construction_1h", "nom": "Accélérateur Construction (1h)", "points_unitaire": 1800},
            {"slug": "speedup_general_1h", "nom": "Accélérateur Général (1h)", "points_unitaire": 1800},
        ),
        "conseil_r4": "Ne touchez pas à vos éclats de héros ni à vos accélérateurs d'entraînement aujourd'hui !",
    },
    {
        "jour": 2,
        "nom": "Jour 2 — Développement de Héros & Roue",
        "actions_cles": (
            "Consommation d'éclats de héros Mythiques / Épiques et manuels de compétences",
            "Tirages sur la Roue de la Fortune (Lucky Wheel) et recrutement avancé",
        ),
        "items_cibles": (
            {"slug": "mythic_hero_shard", "nom": "Éclat de Héros Mythique", "points_unitaire": 3040},
            {"slug": "epic_hero_shard", "nom": "Éclat de Héros Épique", "points_unitaire": 1220},
            {"slug": "advanced_recruitment_key", "nom": "Clé de Recrutement Avancé", "points_unitaire": 3000},
        ),
        "conseil_r4": "Priorisez les héros de génération actuelle (Marlin / Petra / Rosa selon l'âge du serveur).",
    },
    {
        "jour": 3,
        "nom": "Jour 3 — Entraînement & Promotion de Troupes",
        "actions_cles": (
            "Entraînement massif et promotion des troupes (T9 -> T10 / Truegold)",
            "Activation du bonus Capacité d'Entraînement + titre Ministre de l'Éducation",
        ),
        "items_cibles": (
            {"slug": "speedup_training_1h", "nom": "Accélérateur Entraînement (1h)", "points_unitaire": 1800},
            {"slug": "speedup_general_1h", "nom": "Accélérateur Général (1h)", "points_unitaire": 1800},
        ),
        "conseil_r4": "Demandez la nomination de Ministre avant de vider vos accélérateurs d'entraînement.",
    },
    {
        "jour": 4,
        "nom": "Jour 4 — Équipement (Governor & Hero Gear) + Charms",
        "actions_cles": (
            "Amélioration des Charms (Charm Guide / Charm Design)",
            "Amélioration du Governor Gear (Satin / Gilded Threads) et Forgehammers",
        ),
        "items_cibles": (
            {"slug": "charm_guide", "nom": "Charm Guide", "points_unitaire": 2500},
            {"slug": "charm_design", "nom": "Charm Design", "points_unitaire": 3500},
            {"slug": "forgehammer", "nom": "Mastery Forgehammer", "points_unitaire": 4000},
        ),
        "conseil_r4": "C'est le jour le plus rentable en score pur : videz vos stocks de Charms et Forgehammers.",
    },
    {
        "jour": 5,
        "nom": "Jour 5 — Recherche Académie, Familiers & Sprint Final",
        "actions_cles": (
            "Lancement et accélération des recherches longues de l'Académie",
            "Amélioration des Familiers (Wild Marks / Pet Food) et finition des paliers",
        ),
        "items_cibles": (
            {"slug": "speedup_research_1h", "nom": "Accélérateur Recherche (1h)", "points_unitaire": 1800},
            {"slug": "wild_mark", "nom": "Wild Mark (Familiers)", "points_unitaire": 3200},
            {"slug": "truegold", "nom": "Truegold (Sprint final)", "points_unitaire": 2000},
        ),
        "conseil_r4": "Ajustez la dépense uniquement pour sécuriser la victoire de la phase de préparation.",
    },
)


def simuler_points_kvk_joueur(stocks_joueur: dict[str, int]) -> dict:
    """
    Calcule le potentiel de points KvK Prep par jour à partir d'un dictionnaire
    {slug_item: quantite_disponible}.
    """
    bilan_jours = []
    total_general = 0

    for j_data in JOURS_KVK_PREP:
        details_items = []
        total_jour = 0
        for item in j_data["items_cibles"]:
            qte = max(0, int(stocks_joueur.get(item["slug"], 0)))
            pts = qte * item["points_unitaire"]
            total_jour += pts
            details_items.append({
                "slug": item["slug"],
                "nom": item["nom"],
                "qte": qte,
                "points_unitaire": item["points_unitaire"],
                "points_total": pts,
            })

        total_general += total_jour
        bilan_jours.append({
            "jour": j_data["jour"],
            "nom": j_data["nom"],
            "actions_cles": j_data["actions_cles"],
            "conseil_r4": j_data["conseil_r4"],
            "items": details_items,
            "total_jour": total_jour,
        })

    return {
        "jours": bilan_jours,
        "total_general": total_general,
    }
