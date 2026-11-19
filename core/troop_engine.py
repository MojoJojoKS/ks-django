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

JOINERS_BEAR_S_PLUS = ("Chenko", "Amadeus", "Yeonwoo", "Amane", "Margot", "Vivian", "Luna")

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


def simuler_multimarches_bear_hunt(
    nb_marches: int,
    capacite_marche: int,
    gen_serveur: int,
    effectifs_casernes: dict[str, int],
    heros_qs=None,
) -> dict:
    """
    Simule le déploiement simultané de 1 marche Leader + (N-1) marches Joiners pour le Bear Hunt,
    en répartissant les stocks réels des 3 casernes et en affectant les héros débloqués.
    """
    nb_m = max(1, min(7, int(nb_marches)))
    cap = max(10_000, int(capacite_marche))
    nb_joiners = nb_m - 1

    # Ratio idéal Bear Hunt selon la génération du serveur
    if gen_serveur >= 4:
        r_inf, r_cav, r_arc = (1, 10, 89)
    elif gen_serveur == 3:
        r_inf, r_cav, r_arc = (10, 10, 80)
    elif gen_serveur == 2:
        r_inf, r_cav, r_arc = (10, 20, 70)
    else:
        r_inf, r_cav, r_arc = (10, 30, 60)

    # 1. Sélection des héros (Leader + Joiners S+)
    actifs = list(heros_qs) if heros_qs is not None else []
    joiners_dispo = []
    for h in actifs:
        nom = str(getattr(h, "nom", "")).strip()
        etoiles = float(getattr(h, "etoiles", 0.0) or 0.0)
        if nom in JOINERS_BEAR_S_PLUS and etoiles > 0:
            joiners_dispo.append({"nom": nom, "etoiles": etoiles, "pret_4s": etoiles >= 4.0})
    joiners_dispo.sort(key=lambda x: x["etoiles"], reverse=True)

    # 2. Calcul de la Marche #1 (Rally Leader)
    marche_lead_calc = calculer_marche_exacte(
        capacite_marche=cap,
        ratio_inf=r_inf,
        ratio_cav=r_cav,
        ratio_arc=r_arc,
        effectifs_casernes=effectifs_casernes,
        enforcer_plancher_5000=True,
    )

    lead_inf = min(effectifs_casernes.get("Infanterie", 0), marche_lead_calc["infanterie"]["requis"])
    lead_cav = min(effectifs_casernes.get("Cavalerie", 0), marche_lead_calc["cavalerie"]["requis"])
    lead_arc = min(effectifs_casernes.get("Archers", 0), marche_lead_calc["archers"]["requis"])

    reste_inf = max(0, effectifs_casernes.get("Infanterie", 0) - lead_inf)
    reste_cav = max(0, effectifs_casernes.get("Cavalerie", 0) - lead_cav)
    reste_arc = max(0, effectifs_casernes.get("Archers", 0) - lead_arc)

    marches = [
        {
            "numero": 1,
            "role": "👑 Marche #1 · Rally Leader",
            "hero_lead": "Trio Offensif Principal (Widgets Bear)",
            "alerte_hero": None,
            "inf": lead_inf,
            "cav": lead_cav,
            "arc": lead_arc,
            "total": lead_inf + lead_cav + lead_arc,
            "capacite": cap,
            "taux_remplissage": round(((lead_inf + lead_cav + lead_arc) / cap) * 100),
        }
    ]

    # 3. Répartition équitable des troupes restantes sur les marches de Joiners (#2 à #N)
    cible_inf_j = 5_000 if cap >= 30_000 else int(round(cap * 0.05))
    cible_cav_j = int(round(cap * 0.15))
    cible_arc_j = max(0, cap - cible_inf_j - cible_cav_j)

    arc_par_j = reste_arc // nb_joiners if nb_joiners > 0 else 0
    cav_par_j = reste_cav // nb_joiners if nb_joiners > 0 else 0
    inf_par_j = reste_inf // nb_joiners if nb_joiners > 0 else 0

    for idx in range(nb_joiners):
        j_arc = min(arc_par_j, cap)
        place_restante = cap - j_arc
        j_cav = min(cav_par_j, place_restante)
        place_restante -= j_cav
        j_inf = min(inf_par_j, place_restante)

        if idx < len(joiners_dispo):
            jh = joiners_dispo[idx]
            hero_txt = f"{jh['nom']} ({jh['etoiles']:.1f}⭐)"
            alerte_h = None if jh["pret_4s"] else f"⚠️ {jh['nom']} < 4⭐ (talent non maxé)"
        else:
            sugg = JOINERS_BEAR_S_PLUS[idx] if idx < len(JOINERS_BEAR_S_PLUS) else "Joiner S+"
            hero_txt = f"À débloquer ({sugg})"
            alerte_h = "Aucun joiner S+ affecté"

        tot_j = j_inf + j_cav + j_arc
        marches.append({
            "numero": idx + 2,
            "role": f"🏹 Marche #{idx + 2} · Joiner",
            "hero_lead": hero_txt,
            "alerte_hero": alerte_h,
            "inf": j_inf,
            "cav": j_cav,
            "arc": j_arc,
            "total": tot_j,
            "capacite": cap,
            "taux_remplissage": round((tot_j / cap) * 100),
        })

    # 4. Bilan global des besoins vs casernes
    besoin_total_arc = marche_lead_calc["archers"]["requis"] + (nb_joiners * cible_arc_j)
    besoin_total_cav = marche_lead_calc["cavalerie"]["requis"] + (nb_joiners * cible_cav_j)
    besoin_total_inf = marche_lead_calc["infanterie"]["requis"] + (nb_joiners * cible_inf_j)

    return {
        "nb_marches": nb_m,
        "capacite_totale": nb_m * cap,
        "marches": marches,
        "besoin_arc": besoin_total_arc,
        "manque_arc": max(0, besoin_total_arc - effectifs_casernes.get("Archers", 0)),
        "besoin_cav": besoin_total_cav,
        "manque_cav": max(0, besoin_total_cav - effectifs_casernes.get("Cavalerie", 0)),
        "besoin_inf": besoin_total_inf,
        "manque_inf": max(0, besoin_total_inf - effectifs_casernes.get("Infanterie", 0)),
    }


def construire_tableau_bord_troupes(
    troupes_qs,
    stocks: dict[str, int],
    gen_serveur: int = 1,
    capacite_marche: int = 150_000,
    preset_id: str = "bear_rally",
    nb_marches: int = 6,
    heros_qs=None,
    bonus_vitesse_pct: float = 120.0,
    ministre_education: bool = True,
    qte_custom_entrainement: int | None = None,
    tier_entrainement: str = "T10",
) -> dict:
    """Agrège les effectifs des 3 casernes, les promotions KvK, le Bear Hunt et la vitesse d'entraînement."""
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

    # 1. Construction de la liste catalogue_formations AVANT de sélectionner preset_actif
    catalogue_formations = []
    for p in FORMATIONS_OFFICIELLES:
        r_inf, r_cav, r_arc = ratio_pour_generation(p, gen_serveur)
        catalogue_formations.append({
            **p,
            "r_inf": r_inf,
            "r_cav": r_cav,
            "r_arc": r_arc,
            "ratio_str": f"{r_inf}/{r_cav}/{r_arc}",
        })

    preset_actif = next(
        (f for f in catalogue_formations if f["id"] == preset_id),
        catalogue_formations[0],
    )

    # 2. Simulation de la marche simple et des multi-marches Bear Hunt
    simulation_marche = calculer_marche_exacte(
        capacite_marche=capacite_marche,
        ratio_inf=preset_actif["r_inf"],
        ratio_cav=preset_actif["r_cav"],
        ratio_arc=preset_actif["r_arc"],
        effectifs_casernes=effectifs_map,
        enforcer_plancher_5000=True,
    )

    bear_multimarches = simuler_multimarches_bear_hunt(
        nb_marches=nb_marches,
        capacite_marche=capacite_marche,
        gen_serveur=gen_serveur,
        effectifs_casernes=effectifs_map,
        heros_qs=heros_qs,
    )

    # 3. Calcul du temps et des accélérateurs d'entraînement
    acc_entrainement = int(stocks.get("accel_entrainement", 0))
    acc_universel = int(stocks.get("accel_universel", 0))
    total_acc_dispo = acc_entrainement + acc_universel

    manque_bear_total = (
        bear_multimarches["manque_arc"]
        + bear_multimarches["manque_cav"]
        + bear_multimarches["manque_inf"]
    )
    qte_cible = qte_custom_entrainement if qte_custom_entrainement is not None else manque_bear_total

    calc_entrainement = calculer_besoin_accelerateurs_entrainement(
        unites_a_former=qte_cible,
        tier=tier_entrainement,
        bonus_vitesse_base_pct=bonus_vitesse_pct,
        ministre_education=ministre_education,
        total_acc_dispo_min=total_acc_dispo,
        est_promotion=False,
    )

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
        "bear_multimarches": bear_multimarches,
        "calc_entrainement": calc_entrainement,
    }


def calculer_besoin_accelerateurs_entrainement(
    unites_a_former: int,
    tier: str,
    bonus_vitesse_base_pct: float,
    ministre_education: bool,
    total_acc_dispo_min: int,
    est_promotion: bool = False,
) -> dict:
    """
    Calcule le temps réel et les accélérateurs requis selon la formule :
    Temps Réel = Temps Base / (1 + Bonus Total % / 100).
    """
    qte = max(0, int(unites_a_former))
    v_base = max(0.0, float(bonus_vitesse_base_pct))
    bonus_ministre = 50.0 if ministre_education else 0.0
    bonus_total_pct = v_base + bonus_ministre

    grille = MIN_PROMOTION_PAR_UNITE if est_promotion else MIN_ENTRAINEMENT_PAR_UNITE
    min_par_unite = grille.get(tier, 1.25)
    minutes_brutes = qte * min_par_unite

    diviseur_actuel = 1.0 + (bonus_total_pct / 100.0)
    minutes_reelles = math.ceil(minutes_brutes / diviseur_actuel)

    # Comparatif avec Ministre (+50%) pour montrer l'économie réalisée
    diviseur_sans_min = 1.0 + (v_base / 100.0)
    diviseur_avec_min = 1.0 + ((v_base + 50.0) / 100.0)
    min_sans_ministre = math.ceil(minutes_brutes / diviseur_sans_min)
    min_avec_ministre = math.ceil(minutes_brutes / diviseur_avec_min)
    economie_ministre_min = max(0, min_sans_ministre - min_avec_ministre)

    manque_acc_min = max(0, minutes_reelles - int(total_acc_dispo_min))

    return {
        "unites": qte,
        "tier": tier,
        "est_promotion": est_promotion,
        "bonus_base_pct": round(v_base, 1),
        "ministre_education": ministre_education,
        "bonus_total_pct": round(bonus_total_pct, 1),
        "minutes_reelles": minutes_reelles,
        "jours_reels": round(minutes_reelles / 1440, 2),
        "economie_ministre_jours": round(economie_ministre_min / 1440, 2),
        "couvert": manque_acc_min == 0,
        "manque_acc_jours": round(manque_acc_min / 1440, 2),
    }

