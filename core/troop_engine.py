import math

TIERS_TROUPES = ("T7", "T8", "T9", "T10", "T11")

PUISSANCE_PAR_UNITE = {
    "T7": 24,
    "T8": 34,
    "T9": 48,
    "T10": 66,
    "T11": 88,
}

# Minutes de base par unité (entraînement neuf vs promotion T-1 -> T)
MIN_ENTRAINEMENT_PAR_UNITE = {"T7": 0.45, "T8": 0.65, "T9": 0.90, "T10": 1.25, "T11": 1.70}
MIN_PROMOTION_PAR_UNITE = {"T7": 0.15, "T8": 0.22, "T9": 0.30, "T10": 0.42, "T11": 0.55}

FORMATIONS_OFFICIELLES = (
    {
        "id": "bear_rally",
        "categorie": "Offensif · Bear Hunt & Rallye",
        "nom": "Bear Hunt / Rallye Dégâts Max",
        "ratios_par_gen": {1: (10, 30, 60), 2: (10, 20, 70), 3: (10, 10, 80), 4: (1, 10, 89)},
        "heros_conseilles": "1 Inf + 1 Cav + 1 Arc (Widgets offensifs · Joiners S+ 4⭐+)",
        "note": "Le Bear n'inflige aucun dégât : 100% orienté DPS. En Gen 4+, conservez au moins 5 000 Infanterie.",
    },
    {
        "id": "rally_equilibre",
        "categorie": "Offensif · Polyvalent",
        "nom": "Rallye Équilibré / Alliance Championship",
        "ratios_par_gen": {1: (50, 20, 30)},
        "heros_conseilles": "Trio offensif complet avec frontline Infanterie solide",
        "note": "Idéal pour Alliance Championship, Tri-Alliance Clash ou cible non scoutée.",
    },
    {
        "id": "def_standard",
        "categorie": "Défensif · Garnison",
        "nom": "Défense Standard (Ville & Territoire)",
        "ratios_par_gen": {1: (60, 15, 25)},
        "heros_conseilles": "Défenseur Infanterie avec Widget Défensif en tête",
        "note": "Le mur de 60% Infanterie absorbe les charges pendant que les 25% Archers éliminent l'attaquant.",
    },
    {
        "id": "def_lourde",
        "categorie": "Défensif · KvK Stall",
        "nom": "Défense Lourde (Temporisation KvK)",
        "ratios_par_gen": {1: (70, 10, 20)},
        "heros_conseilles": "Charles / Triton / Eric / Zoe (Widget PV ou Défense)",
        "note": "À activer contre un rallieur plus puissant pour gagner 20 min et attendre les renforts.",
    },
    {
        "id": "pvp_vs_inf",
        "categorie": "Contre PvP (Triangle)",
        "nom": "Contre Garnison Infanterie (60%+ Inf)",
        "ratios_par_gen": {1: (30, 20, 50)},
        "heros_conseilles": "Carry Archer (Yang / Luna / Vivian / Marlin)",
        "note": "Les Archers percent les murs d'Infanterie à distance.",
    },
    {
        "id": "pvp_vs_cav",
        "categorie": "Contre PvP (Triangle)",
        "nom": "Contre Rallye Cavalerie (40%+ Cav)",
        "ratios_par_gen": {1: (60, 10, 30)},
        "heros_conseilles": "Mur Infanterie (Charles / Zoe / Alcar)",
        "note": "L'Infanterie bloque net l'impact initial de la Cavalerie.",
    },
    {
        "id": "pvp_vs_arc",
        "categorie": "Contre PvP (Triangle)",
        "nom": "Contre Formation Archers (50%+ Arc)",
        "ratios_par_gen": {1: (30, 50, 20)},
        "heros_conseilles": "Lead Cavalerie (Ava / Thrud / Petra)",
        "note": "La Cavalerie traverse rapidement la ligne pour écraser les Archers.",
    },
    {
        "id": "mystic_coliseum",
        "categorie": "Mystic Trial",
        "nom": "Mystic Trial · Coliseum (Hero Gear)",
        "ratios_par_gen": {1: (50, 10, 40)},
        "heros_conseilles": "Meilleur équipement de héros équipé",
        "note": "Seules les stats de Hero Gear comptent dans ce mode.",
    },
    {
        "id": "mystic_forest",
        "categorie": "Mystic Trial",
        "nom": "Mystic Trial · Forest of Life (Pets)",
        "ratios_par_gen": {1: (50, 15, 35)},
        "heros_conseilles": "Meilleurs familiers débloqués",
        "note": "Seules les stats des Familiers s'appliquent.",
    },
    {
        "id": "mystic_nexus",
        "categorie": "Mystic Trial",
        "nom": "Mystic Trial · Knowledge Nexus (Tech)",
        "ratios_par_gen": {1: (50, 20, 30)},
        "heros_conseilles": "Équilibré selon vos recherches Académie",
        "note": "Seuls les bonus de recherche s'appliquent.",
    },
)


def ratio_pour_generation(preset: dict, gen_serveur: int) -> tuple[int, int, int]:
    """Sélectionne le ratio Inf/Cav/Arc adapté à la génération du serveur."""
    mapping = preset["ratios_par_gen"]
    gen_cible = max(g for g in mapping.keys() if g <= max(1, int(gen_serveur)))
    return mapping[gen_cible]


def calculer_marche_exacte(
    capacite_marche: int,
    ratio_inf: int,
    ratio_cav: int,
    ratio_arc: int,
    effectifs_casernes: dict[str, int],
    enforcer_plancher_5000: bool = True,
) -> dict:
    """
    Calcule le nombre exact de troupes à déployer pour une capacité de marche donnée,
    applique la règle du plancher de 5 000 Infanterie si nécessaire, et vérifie les casernes.
    """
    cap = max(10_000, int(capacite_marche))
    tot_pct = max(1, ratio_inf + ratio_cav + ratio_arc)
    p_inf = ratio_inf / tot_pct
    p_cav = ratio_cav / tot_pct
    p_arc = ratio_arc / tot_pct

    nb_inf = int(round(cap * p_inf))
    nb_cav = int(round(cap * p_cav))
    nb_arc = max(0, cap - nb_inf - nb_cav)

    alerte_plancher = False
    if enforcer_plancher_5000 and ratio_inf > 0 and nb_inf < 5_000 and cap >= 20_000:
        alerte_plancher = True
        nb_inf = 5_000
        reste = cap - nb_inf
        ratio_ca = max(1, ratio_cav + ratio_arc)
        nb_cav = int(round(reste * (ratio_cav / ratio_ca)))
        nb_arc = max(0, reste - nb_cav)

    dispo_inf = int(effectifs_casernes.get("Infanterie", 0))
    dispo_cav = int(effectifs_casernes.get("Cavalerie", 0))
    dispo_arc = int(effectifs_casernes.get("Archers", 0))

    return {
        "capacite": cap,
        "ratio_affiche": f"{round(nb_inf / cap * 100)}/{round(nb_cav / cap * 100)}/{round(nb_arc / cap * 100)}",
        "alerte_plancher": alerte_plancher,
        "infanterie": {"requis": nb_inf, "dispo": dispo_inf, "manque": max(0, nb_inf - dispo_inf)},
        "cavalerie": {"requis": nb_cav, "dispo": dispo_cav, "manque": max(0, nb_cav - dispo_cav)},
        "archers": {"requis": nb_arc, "dispo": dispo_arc, "manque": max(0, nb_arc - dispo_arc)},
        "marche_complete": (dispo_inf >= nb_inf) and (dispo_cav >= nb_cav) and (dispo_arc >= nb_arc),
    }


def construire_tableau_bord_troupes(
    troupes_qs,
    stocks: dict[str, int],
    gen_serveur: int = 1,
    capacite_marche: int = 150_000,
    preset_id: str = "bear_rally",
) -> dict:
    """Agrège les effectifs des 3 casernes, les promotions KvK et la simulation de marche."""
    lignes_casernes = []
    effectifs_map = {"Infanterie": 0, "Cavalerie": 0, "Archers": 0}
    total_unites = 0
    total_a_promouvoir = 0
    puissance_troupes_estimee = 0
    minutes_promo_totales = 0

    for t in troupes_qs:
        classe = str(getattr(t, "classe", "Infanterie"))
        tier = str(getattr(t, "tier_actuel", "T9"))
        eff = int(getattr(t, "effectif_total", 0) or 0)
        a_prom = int(getattr(t, "qte_a_promouvoir", 0) or 0)

        effectifs_map[classe] = eff
        total_unites += eff
        total_a_promouvoir += a_prom
        puissance_troupes_estimee += eff * PUISSANCE_PAR_UNITE.get(tier, 48)
        min_req = math.ceil(a_prom * MIN_PROMOTION_PAR_UNITE.get(tier, 0.30))
        minutes_promo_totales += min_req

        lignes_casernes.append({
            "id": t.id,
            "classe": classe,
            "tier": tier,
            "effectif": eff,
            "a_promouvoir": a_prom,
            "min_promo": min_req,
            "jours_promo": round(min_req / 1440, 1),
        })

    # Préparation de toutes les formations adaptées à la génération du serveur
    catalogue_formations = []
    preset_actif = FORMATIONS_OFFICIELLES
    for p in FORMATIONS_OFFICIELLES:
        r_inf, r_cav, r_arc = ratio_pour_generation(p, gen_serveur)
        fiche_p = {
            **p,
            "r_inf": r_inf,
            "r_cav": r_cav,
            "r_arc": r_arc,
            "ratio_str": f"{r_inf}/{r_cav}/{r_arc}",
        }
        catalogue_formations.append(fiche_p)
        if p["id"] == preset_id:
            preset_actif = fiche_p

    simulation_marche = calculer_marche_exacte(
        capacite_marche=capacite_marche,
        ratio_inf=preset_actif["r_inf"],
        ratio_cav=preset_actif["r_cav"],
        ratio_arc=preset_actif["r_arc"],
        effectifs_casernes=effectifs_map,
        enforcer_plancher_5000=True,
    )

    acc_entrainement = int(stocks.get("accel_entrainement", 0))
    acc_universel = int(stocks.get("accel_universel", 0))
    total_acc_dispo = acc_entrainement + acc_universel

    return {
        "casernes": lignes_casernes,
        "total_unites": total_unites,
        "total_a_promouvoir": total_a_promouvoir,
        "puissance_estimee": puissance_troupes_estimee,
        "minutes_promo_totales": minutes_promo_totales,
        "jours_promo_totaux": round(minutes_promo_totales / 1440, 1),
        "total_acc_dispo": total_acc_dispo,
        "jours_acc_dispo": round(total_acc_dispo / 1440, 1),
        "couverture_promo_ok": total_acc_dispo >= minutes_promo_totales,
        "catalogue_formations": catalogue_formations,
        "preset_actif": preset_actif,
        "simulation_marche": simulation_marche,
    }
