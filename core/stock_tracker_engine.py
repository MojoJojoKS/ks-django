from datetime import timedelta

from django.utils import timezone

# Ressources stratégiques suivies en priorité avec leur réserve de sécurité recommandée pour 1 KvK Prep
RESSOURCES_STRATEGIQUES_KVK = {
    "Truegold (Or Pur)": {"seuil_kvk": 150, "jour_kvk": "J1 / J5", "unite": ""},
    "Tempered Truegold (TTG)": {"seuil_kvk": 10, "jour_kvk": "J1", "unite": ""},
    "Accélérateurs Construction (min)": {
        "seuil_kvk": 6000,
        "jour_kvk": "J1",
        "unite": "min",
    },
    "Accélérateurs Recherche (min)": {
        "seuil_kvk": 6000,
        "jour_kvk": "J2",
        "unite": "min",
    },
    "Accélérateurs Entraînement (min)": {
        "seuil_kvk": 12000,
        "jour_kvk": "J4",
        "unite": "min",
    },
    "Accélérateurs Universels (min)": {
        "seuil_kvk": 9000,
        "jour_kvk": "J2 / J5",
        "unite": "min",
    },
    "Gemmes (Hero Roulette - 1500/tirage)": {
        "seuil_kvk": 162000,
        "jour_kvk": "J2 (120 spins)",
        "unite": "💎",
    },
    "Éclats Héros Mythique (Or)": {"seuil_kvk": 100, "jour_kvk": "J2", "unite": ""},
    "Marques de Dressage Avancées (Advanced Marks)": {
        "seuil_kvk": 20,
        "jour_kvk": "J3",
        "unite": "",
    },
    "Mithril (Ascension Red Gear)": {"seuil_kvk": 10, "jour_kvk": "J4", "unite": ""},
    "Visions d'Artisan (Artisan's Vision)": {
        "seuil_kvk": 15,
        "jour_kvk": "J5",
        "unite": "",
    },
    "Fils Dorés (Gilded Threads)": {"seuil_kvk": 1500, "jour_kvk": "J5", "unite": ""},
    "Forgehammer (Marteau de Forge)": {"seuil_kvk": 75, "jour_kvk": "J5", "unite": ""},
    "Charm Design (Plan de Charme)": {"seuil_kvk": 60, "jour_kvk": "J1", "unite": ""},
    "Coffres Widgets Arme Exclusive": {"seuil_kvk": 15, "jour_kvk": "J5", "unite": ""},
}


def analyser_flux_et_budget_libre(
    inventaire_qs,
    historique_qs,
    jours_avant_prochain_kvk: int = 14,
    fenetre_analyse_jours: int = 28,
) -> list[dict]:
    """
    Calcule pour chaque ressource critique :
    - Le revenu hebdomadaire moyen (basé uniquement sur les entrées delta > 0)
    - Le stock projeté au début du prochain KvK
    - Le budget libre dépensable hors-KvK sans mettre en danger les coffres KvK.
    """
    maintenant = timezone.now()
    date_limite = maintenant - timedelta(days=fenetre_analyse_jours)

    # Lecture des mouvements récents
    mouvements = list(
        historique_qs.filter(date_releve__gte=date_limite).values(
            "item", "delta", "date_releve"
        )
    )

    # Regroupement des entrées et sorties par item
    stats_items = {}
    for m in mouvements:
        nom = m["item"]
        st = stats_items.setdefault(
            nom, {"entrees": 0, "sorties": 0, "premiere_date": m["date_releve"]}
        )
        if m["delta"] > 0:
            st["entrees"] += int(m["delta"])
        elif m["delta"] < 0:
            st["sorties"] += abs(int(m["delta"]))
        st["premiere_date"] = min(st["premiere_date"], m["date_releve"])

    inv_map = {it.item: int(it.stock_actuel) for it in inventaire_qs}
    jours_kvk = max(0, int(jours_avant_prochain_kvk))
    analyses = []

    for item_nom, meta in RESSOURCES_STRATEGIQUES_KVK.items():
        stock_actuel = inv_map.get(item_nom, 0)
        st = stats_items.get(item_nom)

        if st and st["entrees"] > 0:
            # Nombre de jours d'observation réels (minimum 7j pour éviter une extrapolation excessive)
            jours_obs = max(7, (maintenant - st["premiere_date"]).days or 7)
            revenu_hebdo = round((st["entrees"] / jours_obs) * 7, 1)
            flux_net_hebdo = round(((st["entrees"] - st["sorties"]) / jours_obs) * 7, 1)
            donnees_fiables = True
        else:
            revenu_hebdo = 0.0
            flux_net_hebdo = 0.0
            donnees_fiables = False

        # Projection du stock à l'arrivée du prochain KvK
        gains_attendus_kvk = int(round((revenu_hebdo / 7.0) * jours_kvk))
        stock_projete_kvk = stock_actuel + gains_attendus_kvk

        # Calcul du budget libre dépensable dès maintenant (ex: Strongest Governor / Brawl)
        seuil_kvk = meta["seuil_kvk"]
        budget_libre = max(0, stock_projete_kvk - seuil_kvk)
        # On s'assure de ne jamais conseiller de dépenser plus que le stock physique actuel
        budget_libre = min(stock_actuel, budget_libre)

        if stock_projete_kvk >= seuil_kvk and budget_libre > 0:
            statut = "VERT"
            conseil = f"✅ +{budget_libre:,} dépensables hors-KvK"
        elif stock_projete_kvk >= seuil_kvk:
            statut = "ORANGE"
            conseil = f"⚖️ Juste à l'équilibre pour KvK {meta['jour_kvk']}"
        else:
            manque = seuil_kvk - stock_projete_kvk
            statut = "ROUGE"
            conseil = f"🔒 Garder tout (manque {manque:,} pour KvK {meta['jour_kvk']})"

        analyses.append(
            {
                "item": item_nom,
                "jour_kvk": meta["jour_kvk"],
                "unite": meta["unite"],
                "stock_actuel": stock_actuel,
                "seuil_kvk": seuil_kvk,
                "revenu_hebdo": revenu_hebdo,
                "flux_net_hebdo": flux_net_hebdo,
                "donnees_fiables": donnees_fiables,
                "gains_attendus_kvk": gains_attendus_kvk,
                "stock_projete_kvk": stock_projete_kvk,
                "budget_libre": budget_libre,
                "statut": statut,
                "conseil": conseil,
            }
        )

    return analyses
