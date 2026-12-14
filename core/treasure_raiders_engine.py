"""
Moteur de calcul & optimisation pour l'événement Treasure Raiders (KingShot).
Modélise les 100 étages (salles Common 12 cases vs Supreme 18 cases tous les 5 étages),
le nombre exact de pioches garanties (pire cas) vs moyenne statistique, les missions
quotidiennes gratuites, les packs et la rentabilité des paliers.
"""

PALIERS_TREASURE_RAIDERS = (
    {"etage": 5, "recompense": "3× Forgehammers + 10× Charm Designs", "cle_inv": "Forgehammer (Marteau de Forge)", "qte": 3, "type": "Supreme"},
    {"etage": 10, "recompense": "5× Forgehammers + 20× Visions d'Artisan", "cle_inv": "Visions d'Artisan (Artisan's Vision)", "qte": 20, "type": "Supreme"},
    {"etage": 15, "recompense": "1× Coffre Équipement Mythique Héros + 10× Éclats Mythiques", "cle_inv": "Coffres Équipement Mythique Héros", "qte": 1, "type": "Supreme"},
    {"etage": 20, "recompense": "15× Forgehammers + 30× Visions d'Artisan", "cle_inv": "Visions d'Artisan (Artisan's Vision)", "qte": 30, "type": "Supreme"},
    {"etage": 25, "recompense": "2× Coffres Équipement Mythique Héros (Palier Roi Spender)", "cle_inv": "Coffres Équipement Mythique Héros", "qte": 2, "type": "Supreme"},
    {"etage": 30, "recompense": "20× Forgehammers + 2× Mithril", "cle_inv": "Mithril (Ascension Red Gear)", "qte": 2, "type": "Supreme"},
    {"etage": 40, "recompense": "3× Coffres Équipement Mythique Héros + 50× Visions", "cle_inv": "Coffres Équipement Mythique Héros", "qte": 3, "type": "Supreme"},
    {"etage": 50, "recompense": "5× Mithril + 30× Forgehammers + Coffre Familier", "cle_inv": "Mithril (Ascension Red Gear)", "qte": 5, "type": "Supreme"},
    {"etage": 75, "recompense": "5× Coffres Équipement Mythique + 10× Mithril", "cle_inv": "Mithril (Ascension Red Gear)", "qte": 10, "type": "Supreme"},
    {"etage": 100, "recompense": "10× Coffres Équipement Mythique + Skin / Cadre Exclusif", "cle_inv": "Coffres Équipement Mythique Héros", "qte": 10, "type": "Supreme"},
)

QUETES_QUOTIDIENNES_TREASURE = (
    {"id": "login", "label": "Connexion quotidienne + Cadeau gratuit boutique", "pioches": 3},
    {"id": "intel", "label": "Terminer 5 missions de renseignement (Intel)", "pioches": 3},
    {"id": "beasts", "label": "Éliminer 10 bêtes sauvages / terreurs polaires", "pioches": 4},
    {"id": "gather", "label": "Récolter 2M de ressources sur la carte", "pioches": 3},
    {"id": "speedup", "label": "Utiliser 300 min d'accélérateurs", "pioches": 4},
    {"id": "recruit", "label": "Effectuer 3 recrutements de héros", "pioches": 3},
)

PACKS_TREASURE_RAIDERS = (
    {"id": "p5", "nom": "Pack Découverte (5,99 € / $5)", "prix_usd": 5, "pioches": 15, "limite_jour": 1},
    {"id": "p10", "nom": "Pack Explorateur (11,99 € / $10)", "prix_usd": 10, "pioches": 30, "limite_jour": 1},
    {"id": "p20", "nom": "Pack Aventurier (23,99 € / $20)", "prix_usd": 20, "pioches": 60, "limite_jour": 1},
    {"id": "p50", "nom": "Pack Expédition (59,99 € / $50)", "prix_usd": 50, "pioches": 150, "limite_jour": 1},
    {"id": "p100", "nom": "Pack Trésor Suprême (119,99 € / $100)", "prix_usd": 100, "pioches": 250, "limite_jour": 2},
)


def calculer_pioches_pour_etage(etage_depart: int, etage_cible: int) -> dict:
    """
    Calcule le coût en pioches entre etage_depart et etage_cible :
    - Salle Common (étages non multiples de 5) : 12 cases (moyenne 6.5 pioches, max 12)
    - Salle Supreme (tous les 5 étages) : 18 cases (moyenne 9.5 pioches, max 18)
    """
    dep = max(1, int(etage_depart or 1))
    cib = max(dep, int(etage_cible or dep))

    pioches_garanties = 0
    pioches_moyennes = 0.0
    pioches_chanceux = 0.0
    nb_common = 0
    nb_supreme = 0

    for fl in range(dep, cib):
        if fl % 5 == 0:
            nb_supreme += 1
            pioches_garanties += 18
            pioches_moyennes += 9.5
            pioches_chanceux += 7.5
        else:
            nb_common += 1
            pioches_garanties += 12
            pioches_moyennes += 6.5
            pioches_chanceux += 5.0

    return {
        "etage_depart": dep,
        "etage_cible": cib,
        "etages_a_franchir": cib - dep,
        "nb_common": nb_common,
        "nb_supreme": nb_supreme,
        "pioches_garanties": pioches_garanties,
        "pioches_moyennes": round(pioches_moyennes),
        "pioches_chanceux": round(pioches_chanceux),
    }


def simuler_treasure_raiders(
    pioches_sac: int = 0,
    etage_actuel: int = 1,
    etage_objectif: int = 25,
    jours_restants: int = 5,
    quetes_coches: list[str] | None = None,
    packs_par_jour: dict[str, int] | None = None,
) -> dict:
    quetes_set = set(quetes_coches or [q["id"] for q in QUETES_QUOTIDIENNES_TREASURE])
    packs_dict = packs_par_jour or {}

    pioches_quotidiennes_gratuites = sum(
        q["pioches"] for q in QUETES_QUOTIDIENNES_TREASURE if q["id"] in quetes_set
    )
    total_gratuit_restant = pioches_quotidiennes_gratuites * max(0, int(jours_restants))

    pioches_packs_jour = 0
    cout_usd_jour = 0
    for pk in PACKS_TREASURE_RAIDERS:
        qte = max(0, min(pk["limite_jour"], int(packs_dict.get(pk["id"], 0))))
        pioches_packs_jour += qte * pk["pioches"]
        cout_usd_jour += qte * pk["prix_usd"]

    nb_jours_achat = max(1, int(jours_restants)) if jours_restants > 0 else 1
    total_pioches_packs = pioches_packs_jour * nb_jours_achat
    cout_usd_total = cout_usd_jour * nb_jours_achat

    pioches_totales_projetees = int(pioches_sac) + total_gratuit_restant + total_pioches_packs
    cout_objectif = calculer_pioches_pour_etage(etage_actuel, etage_objectif)

    # Estimation de l'étage atteint avec le budget total de pioches
    def _etage_atteint(budget: float) -> int:
        reste = float(budget)
        fl = max(1, int(etage_actuel))
        while fl < 150:
            cout_fl = 18.0 if (fl % 5 == 0) else 12.0
            if budget == "MOY":
                cout_fl = 9.5 if (fl % 5 == 0) else 6.5
            if reste < cout_fl:
                break
            reste -= cout_fl
            fl += 1
        return fl

    # Calcul des étages atteignables (Pire cas garanti vs Moyenne pondérée)
    etage_garanti = max(1, int(etage_actuel))
    reste_gar = float(pioches_totales_projetees)
    while etage_garanti < 150:
        c = 18 if (etage_garanti % 5 == 0) else 12
        if reste_gar < c:
            break
        reste_gar -= c
        etage_garanti += 1

    etage_moyen = max(1, int(etage_actuel))
    reste_moy = float(pioches_totales_projetees)
    while etage_moyen < 150:
        c = 9.5 if (etage_moyen % 5 == 0) else 6.5
        if reste_moy < c:
            break
        reste_moy -= c
        etage_moyen += 1

    paliers_ui = []
    for p in PALIERS_TREASURE_RAIDERS:
        calc_p = calculer_pioches_pour_etage(etage_actuel, p["etage"])
        deja_atteint = int(etage_actuel) >= p["etage"]
        garanti_ok = pioches_totales_projetees >= calc_p["pioches_garanties"]
        moyen_ok = pioches_totales_projetees >= calc_p["pioches_moyennes"]

        paliers_ui.append(
            {
                **p,
                "pioches_garanties": calc_p["pioches_garanties"],
                "pioches_moyennes": calc_p["pioches_moyennes"],
                "manque_garanti": max(0, calc_p["pioches_garanties"] - pioches_totales_projetees),
                "manque_moyen": max(0, calc_p["pioches_moyennes"] - pioches_totales_projetees),
                "deja_atteint": deja_atteint,
                "garanti_ok": garanti_ok,
                "moyen_ok": moyen_ok,
            }
        )

    return {
        "pioches_sac": int(pioches_sac),
        "etage_actuel": int(etage_actuel),
        "etage_objectif": int(etage_objectif),
        "jours_restants": int(jours_restants),
        "pioches_quotidiennes_gratuites": pioches_quotidiennes_gratuites,
        "total_gratuit_restant": total_gratuit_restant,
        "pioches_packs_jour": pioches_packs_jour,
        "total_pioches_packs": total_pioches_packs,
        "cout_usd_jour": cout_usd_jour,
        "cout_usd_total": cout_usd_total,
        "pioches_totales_projetees": pioches_totales_projetees,
        "cout_objectif": cout_objectif,
        "manque_objectif_garanti": max(0, cout_objectif["pioches_garanties"] - pioches_totales_projetees),
        "manque_objectif_moyen": max(0, cout_objectif["pioches_moyennes"] - pioches_totales_projetees),
        "etage_garanti": etage_garanti,
        "etage_moyen": etage_moyen,
        "paliers": paliers_ui,
    }
