import math
from datetime import timedelta

from django.utils import timezone

from core.event_engine import calculer_cycle_depuis_age_serveur
from core.kvk_engine import OLANDER_ORATION_PALIERS

TIERS_TROUPES = {"T11": "T10", "T10": "T9", "T9": "T8", "T8": "T7", "T7": "T6"}


PUISSANCE_PAR_UNITE = {
    "T7": 24,
    "T8": 34,
    "T9": 48,
    "T10": 66,
    "T11": 88,
}

HEROS_MYTHIQUES_KINGSHOT = {
    "amadeus",
    "helga",
    "jabel",
    "saul",
    "zoe",
    "marlin",
    "hilde",
    "eric",
    "petra",
    "jaeger",
    "alcar",
    "margot",
    "thrud",
    "long fei",
}


CLASSE_HEROS_KINGSHOT = {
    # Infanterie
    "howard": "Infanterie",
    "amadeus": "Infanterie",
    "helga": "Infanterie",
    "zoe": "Infanterie",
    "eric": "Infanterie",
    "seth": "Infanterie",
    "edwin": "Infanterie",
    "logan": "Infanterie",
    # Cavalerie
    "jabel": "Cavalerie",
    "chenko": "Cavalerie",
    "gordon": "Cavalerie",
    "petra": "Cavalerie",
    "hilde": "Cavalerie",
    "fahd": "Cavalerie",
    "molly": "Cavalerie",
    "jeremy": "Cavalerie",
    # Archers
    "quinn": "Archers",
    "saul": "Archers",
    "yeonwoo": "Archers",
    "marlin": "Archers",
    "amane": "Archers",
    "diana": "Archers",
    "oliver": "Archers",
    "rosa": "Archers",
}

# Minutes de base par unité (entraînement neuf vs promotion T-1 -> T)
MIN_ENTRAINEMENT_PAR_UNITE = {
    "T7": 0.45,
    "T8": 0.65,
    "T9": 0.90,
    "T10": 1.25,
    "T11": 1.70,
}
MIN_PROMOTION_PAR_UNITE = {"T7": 0.15, "T8": 0.22, "T9": 0.30, "T10": 0.42, "T11": 0.55}

JOINERS_BEAR_S_PLUS = (
    "Chenko",
    "Amadeus",
    "Yeonwoo",
    "Amane",
    "Margot",
    "Vivian",
    "Luna",
)

FORMATIONS_OFFICIELLES = (
    {
        "id": "bear_rally",
        "categorie": "Offensif · Bear Hunt & Rallye",
        "nom": "Bear Hunt / Rallye Dégâts Max",
        "ratios_par_gen": {
            1: (10, 30, 60),
            2: (10, 20, 70),
            3: (10, 10, 80),
            4: (1, 10, 89),
        },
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
    {
        "id": "vikings_standard",
        "categorie": "Viking Vengeance · Renforts",
        "nom": "Vikings · Renfort Alliés (Vagues 1–19 & Vagues en ligne 7/14/17)",
        "ratios_par_gen": {1: (75, 25, 0)},
        "heros_conseilles": "Lead Bear Hunt (Chenko / Yeonwoo / Amadeus / Amane / Margot)",
        "note": "Videz toute votre Infanterie et Cavalerie chez des alliés en ligne. Laissez les Archers en ville.",
    },
    {
        "id": "vikings_hq_10",
        "categorie": "Viking Vengeance · QG",
        "nom": "Vikings · Vague QG #10 (Infanterie Dominante)",
        "ratios_par_gen": {1: (90, 10, 0)},
        "heros_conseilles": "Lead Bear Hunt · Plafond strict : Capacité Rallye QG ÷ 15",
        "note": "Rappelez vos marches proches pour la vague 10. Respectez le plafond par joueur (15 slots max).",
    },
    {
        "id": "vikings_hq_20_diff21",
        "categorie": "Viking Vengeance · QG",
        "nom": "Vikings · Vague QG #20 (Difficulté 21+)",
        "ratios_par_gen": {1: (35, 15, 50)},
        "heros_conseilles": "Lead Bear Hunt (sans doubler les héros à proc comme Jabel)",
        "note": "En difficulté 21, les Archers sont indispensables à la vague 20 pour nettoyer les Vikings restants.",
    },
)


def detecter_jours_avant_kvk_j4(
    age_serveur: int = 100,
    decalage_cycle: int = 0,
    date_kvk_debut_programme=None,
) -> dict:
    """
    Détermine le nombre exact de jours restants avant le Jour 4 (Jeudi) du KvK Prep,
    en parfaite cohérence avec evaluer_jour_supercycle (28 jours).
    """
    from core.supercycle_engine import evaluer_jour_supercycle

    aujourd_hui = timezone.now().date()

    # 1. Priorité à un KvK officiellement programmé par les R4/R5
    if date_kvk_debut_programme is not None:
        d_deb = (
            date_kvk_debut_programme.date()
            if hasattr(date_kvk_debut_programme, "date")
            else date_kvk_debut_programme
        )
        date_j4 = d_deb + timedelta(days=3)
        if date_j4 >= aujourd_hui:
            return {
                "jours": (date_j4 - aujourd_hui).days,
                "date_j4": date_j4,
                "source": "Agenda Officiel R4/R5",
            }

    # 2. Recherche du prochain Jour 4 KvK Prep via evaluer_jour_supercycle
    for offset in range(28):
        d_test = aujourd_hui + timedelta(days=offset)
        sc = evaluer_jour_supercycle(d_test, decalage_jours=decalage_cycle)
        if sc.get("est_kvk_prep") and sc.get("num_j_kvk") == 4:
            return {
                "jours": offset,
                "date_j4": d_test,
                "source": "Super-Cycle 28j",
            }

    return {"jours": 17, "date_j4": aujourd_hui + timedelta(days=17), "source": "Défaut"}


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
        "infanterie": {
            "requis": nb_inf,
            "dispo": dispo_inf,
            "manque": max(0, nb_inf - dispo_inf),
        },
        "cavalerie": {
            "requis": nb_cav,
            "dispo": dispo_cav,
            "manque": max(0, nb_cav - dispo_cav),
        },
        "archers": {
            "requis": nb_arc,
            "dispo": dispo_arc,
            "manque": max(0, nb_arc - dispo_arc),
        },
        "marche_complete": (dispo_inf >= nb_inf)
        and (dispo_cav >= nb_cav)
        and (dispo_arc >= nb_arc),
    }


def simuler_multimarches_bear_hunt(
    nb_marches: int,
    capacite_marche: int,
    gen_serveur: int,
    effectifs_casernes: dict[str, int],
    heros_qs=None,
    limiter_joiners_archers: bool = True,
) -> dict:
    """
    Simule le déploiement simultané de 1 marche Leader + (N-1) marches Joiners pour le Bear Hunt,
    en répartissant les stocks réels des 3 casernes et en affectant le Trio Leader et les Joiners S+.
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

    # 1. Sélection des héros (Trio Leader Bear Hunt + Joiners S+)
    actifs = [h for h in (heros_qs or []) if getattr(h, "actif", True)]

    pool_bear = []
    for h in actifs:
        etoiles = float(getattr(h, "etoiles", 0.0) or 0.0)
        if etoiles <= 0:
            continue
        score_global, etoiles, arme_excl = _calculer_score_heros(h, mode="OFFENSIF")
        pool_bear.append(
            {
                "id": getattr(h, "id", getattr(h, "nom", "")),
                "nom": str(getattr(h, "nom", "")).strip(),
                "etoiles": etoiles,
                "arme": arme_excl,
                "classe": _normaliser_classe(getattr(h, "classe", "")),
                "score_global": score_global,
            }
        )
    pool_bear.sort(key=lambda x: (x["score_global"], x["etoiles"]), reverse=True)

    # Extrait le Trio Leader (1 Infanterie + 1 Cavalerie + 1 Archer) pour la Marche #1
    trio_leader = _extraire_trio_par_classe(pool_bear)
    ids_leaders = {h["id"] for h in trio_leader}

    if trio_leader:
        hero_lead_txt = " · ".join(
            f"{h['nom']} ({h['classe'][:3]} {h['etoiles']:.1f}⭐)" for h in trio_leader
        )
        alerte_lead = (
            None
            if len(trio_leader) == 3
            else "⚠️ Trio incomplet : activez 1 Inf + 1 Cav + 1 Arc dans /heros/"
        )
    else:
        hero_lead_txt = "Trio Offensif Principal (Configurez vos héros)"
        alerte_lead = "⚠️ Aucun héros actif détecté"

    # Sélectionne les Joiners S+ restants (sans réutiliser ceux du Trio Leader)
    joiners_dispo = []
    for h in actifs:
        hid = getattr(h, "id", getattr(h, "nom", ""))
        if hid in ids_leaders:
            continue
        nom = str(getattr(h, "nom", "")).strip()
        etoiles = float(getattr(h, "etoiles", 0.0) or 0.0)
        if nom in JOINERS_BEAR_S_PLUS and etoiles > 0:
            joiners_dispo.append(
                {"nom": nom, "etoiles": etoiles, "pret_4s": etoiles >= 4.0}
            )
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

    lead_inf = min(
        effectifs_casernes.get("Infanterie", 0),
        marche_lead_calc["infanterie"]["requis"],
    )
    lead_cav = min(
        effectifs_casernes.get("Cavalerie", 0), marche_lead_calc["cavalerie"]["requis"]
    )
    lead_arc = min(
        effectifs_casernes.get("Archers", 0), marche_lead_calc["archers"]["requis"]
    )

    reste_inf = max(0, effectifs_casernes.get("Infanterie", 0) - lead_inf)
    reste_cav = max(0, effectifs_casernes.get("Cavalerie", 0) - lead_cav)
    reste_arc = max(0, effectifs_casernes.get("Archers", 0) - lead_arc)

    marches = [
        {
            "numero": 1,
            "role": "👑 Marche #1 · Rally Leader",
            "hero_lead": hero_lead_txt,
            "alerte_hero": alerte_lead,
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

    noms_deja_pris = {h["nom"].lower() for h in trio_leader} | {
        j["nom"].lower() for j in joiners_dispo
    }
    suggestions_restantes = [
        nom for nom in JOINERS_BEAR_S_PLUS if nom.lower() not in noms_deja_pris
    ]
    idx_sugg = 0

    for idx in range(nb_joiners):
        j_arc = min(arc_par_j, cible_arc_j if limiter_joiners_archers else cap)

        if limiter_joiners_archers:
            # Mode Ratio Pur : on plafonne Infanterie et Cavalerie aux cibles DPS
            # sans combler le vide avec du surplus d'Infanterie
            j_inf = min(inf_par_j, cible_inf_j)
            j_cav = min(cav_par_j, cible_cav_j)
        else:
            # Mode Remplissage 100% : complète les places vides avec Cavalerie puis Infanterie
            place_restante = cap - j_arc
            j_cav = min(cav_par_j, place_restante)
            place_restante -= j_cav
            j_inf = min(inf_par_j, place_restante)

        alertes_m = []
        if idx < len(joiners_dispo):
            jh = joiners_dispo[idx]
            hero_txt = f"{jh['nom']} ({jh['etoiles']:.1f}⭐)"
            if not jh["pret_4s"]:
                alertes_m.append(f"⚠️ {jh['nom']} < 4⭐ (talent non maxé)")
        else:
            sugg = (
                suggestions_restantes[idx_sugg]
                if idx_sugg < len(suggestions_restantes)
                else "Joiner S+ (Amane / Margot)"
            )
            idx_sugg += 1
            hero_txt = f"À débloquer ({sugg})"
            alertes_m.append("Aucun joiner S+ affecté")

        if limiter_joiners_archers and j_arc < cible_arc_j:
            alertes_m.append(f"🎯 Ratio DPS pur ({j_arc:,}/{cible_arc_j:,} Arc dispo)")
        elif (
            not limiter_joiners_archers and j_arc < cible_arc_j and j_inf > cible_inf_j
        ):
            alertes_m.append(
                f"📉 Complété avec +{j_inf - cible_inf_j:,} Inf (manque d'Archers)"
            )

        tot_j = j_inf + j_cav + j_arc
        marches.append(
            {
                "numero": idx + 2,
                "role": f"🏹 Marche #{idx + 2} · Joiner",
                "hero_lead": hero_txt,
                "alerte_hero": " · ".join(alertes_m) if alertes_m else None,
                "inf": j_inf,
                "cav": j_cav,
                "arc": j_arc,
                "total": tot_j,
                "capacite": cap,
                "taux_remplissage": round((tot_j / cap) * 100),
            }
        )

    # 4. Bilan global des besoins vs casernes
    besoin_total_arc = marche_lead_calc["archers"]["requis"] + (
        nb_joiners * cible_arc_j
    )
    besoin_total_cav = marche_lead_calc["cavalerie"]["requis"] + (
        nb_joiners * cible_cav_j
    )
    besoin_total_inf = marche_lead_calc["infanterie"]["requis"] + (
        nb_joiners * cible_inf_j
    )

    return {
        "nb_marches": nb_m,
        "capacite_totale": nb_m * cap,
        "marches": marches,
        "besoin_arc": besoin_total_arc,
        "manque_arc": max(0, besoin_total_arc - effectifs_casernes.get("Archers", 0)),
        "besoin_cav": besoin_total_cav,
        "manque_cav": max(0, besoin_total_cav - effectifs_casernes.get("Cavalerie", 0)),
        "besoin_inf": besoin_total_inf,
        "manque_inf": max(
            0, besoin_total_inf - effectifs_casernes.get("Infanterie", 0)
        ),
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
    capacite_rallye_hq: int = 1_200_000,
    difficulte_vikings: int = 21,
    limiter_joiners_archers: bool = True,
    jours_avant_kvk_j4=14,
    gain_hebdo_acc_jours: float = 3.5,  # <-- À ajouter ici
    olander_oration_lvl: int = 0,
) -> dict:

    """Agrège les effectifs des 3 casernes, les promotions KvK, Bear Hunt, Vikings et vitesse."""
    lignes_casernes = []
    effectifs_map = {"Infanterie": 0, "Cavalerie": 0, "Archers": 0}
    casernes_par_classe = {"Infanterie": [], "Cavalerie": [], "Archers": []}
    total_unites = 0
    total_a_promouvoir = 0
    puissance_troupes_estimee = 0
    minutes_promo_totales = 0

    ordre_tiers = {"T1": 1, "T2": 2, "T3": 3, "T4": 4, "T5": 5, "T6": 6, "T7": 7, "T8": 8, "T9": 9, "T10": 10, "T11": 11}

    for t in troupes_qs:
        classe = str(getattr(t, "classe", "Infanterie"))
        tier = str(getattr(t, "tier_actuel", "T9"))
        eff = int(getattr(t, "effectif_total", 0) or 0)
        a_prom = int(getattr(t, "qte_a_promouvoir", 0) or 0)

        effectifs_map[classe] = effectifs_map.get(classe, 0) + eff
        total_unites += eff
        total_a_promouvoir += a_prom
        puissance_troupes_estimee += eff * PUISSANCE_PAR_UNITE.get(tier, 48)
        min_req = math.ceil(a_prom * MIN_PROMOTION_PAR_UNITE.get(tier, 0.30))
        minutes_promo_totales += min_req

        item_c = {
            "id": t.id,
            "classe": classe,
            "tier": tier,
            "rang_tier": ordre_tiers.get(tier, 0),
            "effectif": eff,
            "a_promouvoir": a_prom,
            "min_promo": min_req,
            "jours_promo": round(min_req / 1440, 1),
        }
        lignes_casernes.append(item_c)
        if classe in casernes_par_classe:
            casernes_par_classe[classe].append(item_c)

    # Identifie le Tier maximal et les troupes de tiers inférieurs à promouvoir par classe
    resume_classes = []
    for cl_nom in ("Infanterie", "Cavalerie", "Archers"):
        lignes_cl = sorted(casernes_par_classe[cl_nom], key=lambda x: x["rang_tier"], reverse=True)
        tier_max = lignes_cl[0]["tier"] if lignes_cl else "T9"
        rang_max = lignes_cl[0]["rang_tier"] if lignes_cl else 9
        eff_max = sum(x["effectif"] for x in lignes_cl if x["rang_tier"] == rang_max)
        eff_inf = sum(x["effectif"] for x in lignes_cl if x["rang_tier"] < rang_max)
        resume_classes.append({
            "classe": cl_nom,
            "tier_max": tier_max,
            "effectif_total": effectifs_map[cl_nom],
            "effectif_tier_max": eff_max,
            "effectif_a_promouvoir_auto": eff_inf,
            "lignes": lignes_cl,
        })

    catalogue_formations = []
    for p in FORMATIONS_OFFICIELLES:
        r_inf, r_cav, r_arc = ratio_pour_generation(p, gen_serveur)
        catalogue_formations.append(
            {
                **p,
                "r_inf": r_inf,
                "r_cav": r_cav,
                "r_arc": r_arc,
                "ratio_str": f"{r_inf}/{r_cav}/{r_arc}",
            }
        )

    preset_actif = next(
        (f for f in catalogue_formations if f["id"] == preset_id),
        catalogue_formations[0],
    )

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
        limiter_joiners_archers=limiter_joiners_archers,
    )

    vikings_plan = simuler_escouades_vikings(
        nb_marches=nb_marches,
        capacite_marche=capacite_marche,
        capacite_rallye_hq=capacite_rallye_hq,
        difficulte_vikings=difficulte_vikings,
        effectifs_casernes=effectifs_map,
        heros_qs=heros_qs,
    )

    acc_entrainement = int(stocks.get("accel_entrainement", 0))
    acc_universel = int(stocks.get("accel_universel", 0))
    total_acc_dispo = acc_entrainement + acc_universel

    manque_bear_total = (
        bear_multimarches["manque_arc"]
        + bear_multimarches["manque_cav"]
        + bear_multimarches["manque_inf"]
    )
    besoin_inf_radiant_3m = int(round(capacite_marche * 3 * 0.516))
    manque_inf_radiant = max(0, besoin_inf_radiant_3m - effectifs_map.get("Infanterie", 0))

    # 1. Calculer plan_kvk_j4 EN PREMIER
    plan_kvk_j4 = planifier_entrainement_kvk_j4(
        tier_cible=tier_entrainement,
        bonus_vitesse_base_pct=bonus_vitesse_pct,
        ministre_education_j4=ministre_education,
        total_acc_dispo_min=total_acc_dispo,
        jours_avant_kvk_j4=jours_avant_kvk_j4,
        unites_deja_a_promouvoir=total_a_promouvoir,
        nb_casernes_actives=3,
        manque_bear_unites=manque_bear_total,
        manque_inf_radiant=manque_inf_radiant,
        manque_arc_bear=bear_multimarches["manque_arc"],
        manque_cav_bear=bear_multimarches["manque_cav"],
        gain_hebdo_acc_jours=gain_hebdo_acc_jours,
        olander_oration_lvl=olander_oration_lvl,
    )

    # 2. Utiliser plan_kvk_j4 ENSUITE pour calc_entrainement
    qte_cible = (
        qte_custom_entrainement
        if qte_custom_entrainement is not None
        else plan_kvk_j4["total_a_promouvoir_j4"]
    )
    est_mode_promotion_auto = qte_custom_entrainement is None

    calc_entrainement = calculer_besoin_accelerateurs_entrainement(
        unites_a_former=qte_cible,
        tier=tier_entrainement,
        bonus_vitesse_base_pct=bonus_vitesse_pct,
        ministre_education=ministre_education,
        total_acc_dispo_min=int(round(plan_kvk_j4["stock_projete_kvk_jours"] * 1440)),
        est_promotion=est_mode_promotion_auto,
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
        "vikings_plan": vikings_plan,
        "calc_entrainement": calc_entrainement,
        "plan_kvk_j4": plan_kvk_j4,
        "resume_classes": resume_classes,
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


LEADERS_VIKINGS_JOINERS = (
    "Chenko",
    "Yeonwoo",
    "Amadeus",
    "Amane",
    "Margot",
    "Hilde",
    "Zoe",
    "Jabel",
    "Saul",
)


def _detecter_classe_heros(heros_obj) -> str:
    """Identifie le type de troupe d'un héros (Infanterie, Cavalerie ou Archers)."""
    for attr in ("classe", "type_troupe", "specialite", "categorie"):
        val = getattr(heros_obj, attr, None)
        if isinstance(val, str) and val.strip():
            v = val.strip().lower()
            if "inf" in v:
                return "Infanterie"
            if "cav" in v:
                return "Cavalerie"
            if "arc" in v or "tir" in v:
                return "Archers"

    nom = (getattr(heros_obj, "nom", "") or str(heros_obj)).strip().lower()
    for cle, classe in CLASSE_HEROS_KINGSHOT.items():
        if cle in nom:
            return classe
    return "Infanterie"


def _extraire_trio_par_classe(pool_heros: list[dict]) -> list[dict]:
    """
    Pioche jusqu'à 3 héros de classes distinctes (1 Infanterie, 1 Cavalerie, 1 Archers)
    et les retire du pool disponible.
    """
    trio = []
    classes_prises = set()
    indices_pris = []

    for idx, h in enumerate(pool_heros):
        cl = h["classe"]
        if cl not in classes_prises:
            trio.append(h)
            classes_prises.add(cl)
            indices_pris.append(idx)
            if len(trio) == 3:
                break

    for idx in reversed(indices_pris):
        pool_heros.pop(idx)

    return trio


def _normaliser_classe(classe_brut: str) -> str:
    """Normalise le champ classe de HeroJoueur (Infanterie, Cavalerie ou Archers)."""
    val = (classe_brut or "").strip().lower()
    if "cav" in val:
        return "Cavalerie"
    if "arc" in val or "tir" in val:
        return "Archers"
    return "Infanterie"


HEROS_MYTHIQUES_KINGSHOT = {
    "amadeus", "helga", "jabel", "saul", "zoe", "marlin", "hilde",
    "eric", "petra", "jaeger", "alcar", "margot", "thrud", "long fei",
    "rosa", "vivian", "yang", "triton", "sophia", "ava", "charles",
    "wee & woo", "luna", "diego", "liz",
}

WIDGETS_OFFENSIFS_HEROS = {
    "amadeus", "helga", "marlin", "petra", "rosa", "thrud", "yang", "ava", "luna",
}

WIDGETS_DEFENSIFS_HEROS = {
    "jabel", "saul", "zoe", "hilde", "eric", "jaeger", "alcar", "margot",
    "vivian", "long fei", "triton", "sophia", "charles", "wee & woo", "diego", "liz",
}

def _calculer_score_heros(h, mode: str = "OFFENSIF") -> tuple[float, float, int]:
    """
    Calcule la puissance tactique réelle d'un HeroJoueur selon le contexte ('OFFENSIF' ou 'DEFENSIF'),
    en pondérant la nature de son widget (Offensif vs Défensif).
    """
    nom = str(getattr(h, "nom", "")).strip().lower()
    etoiles = float(getattr(h, "etoiles", 0) or 0)
    niveau = int(getattr(h, "niveau", 0) or 0)
    arme_excl = int(getattr(h, "equipement_exclusif", 0) or 0)
    generation = int(getattr(h, "generation", 1) or 1)
    est_mythique = nom in HEROS_MYTHIQUES_KINGSHOT or arme_excl > 0

    score_combat = (
        int(getattr(h, "score_front", 0) or 0)
        + int(getattr(h, "score_back", 0) or 0)
        + int(getattr(h, "score_rallye", 0) or 0)
    )

    # Pondération de l'arme exclusive selon le mode de combat
    if mode.upper() == "DEFENSIF":
        mult_arme = 55_000 if nom in WIDGETS_DEFENSIFS_HEROS else 15_000
    else:  # OFFENSIF / BEAR
        mult_arme = 55_000 if nom in WIDGETS_OFFENSIFS_HEROS else 15_000

    bonus_rarete = 180_000 if est_mythique else 0
    score_global = (
        bonus_rarete
        + (etoiles * 90_000)
        + (arme_excl * mult_arme)
        + (niveau * 1_000)
        + (generation * 12_000)
        + (score_combat * 100)
    )
    return (score_global, etoiles, arme_excl)


def simuler_escouades_vikings(
    nb_marches: int = 6,
    capacite_marche: int = 150_000,
    capacite_rallye_hq: int = 1_200_000,
    difficulte_vikings: int = 21,
    effectifs_casernes: dict[str, int] | None = None,
    heros_qs=None,
) -> dict:
    """
    Calcule les escouades de renforts Viking Vengeance (75% Inf / 25% Cav / 0% Arc)
    avec strictement 1 héros par classe (1 Inf + 1 Cav + 1 Arc) issu de HeroJoueur (actif=True),
    en privilégiant les héros Bear/Vikings (Chenko, Yeonwoo, Amadeus, Amane, Margot...) en renfort.
    """
    eff = effectifs_casernes or {"Infanterie": 0, "Cavalerie": 0, "Archers": 0}
    dispo_inf = int(eff.get("Infanterie", 0))
    dispo_cav = int(eff.get("Cavalerie", 0))
    dispo_arc = int(eff.get("Archers", 0))

    # 1. Récupération des héros débloqués (actif=True)
    pool_ville = []
    pool_renforts = []
    priorite_vikings = {
        nom.lower(): idx for idx, nom in enumerate(LEADERS_VIKINGS_JOINERS)
    }

    if heros_qs is not None:
        for h in heros_qs:
            if not getattr(h, "actif", True):
                continue
            etoiles = float(getattr(h, "etoiles", 0) or 0)
            if etoiles <= 0:
                continue

            score_global, etoiles, arme_excl = _calculer_score_heros(h, mode="DEFENSIF")
            nom_clean = h.nom.strip()
            rang_vik = priorite_vikings.get(nom_clean.lower(), 99)

            fiche_h = {
                "id": getattr(h, "id", nom_clean),
                "nom": nom_clean,
                "etoiles": etoiles,
                "equipement_exclusif": arme_excl,
                "niveau": int(getattr(h, "niveau", 0) or 0),
                "classe": _normaliser_classe(getattr(h, "classe", "")),
                "score_global": score_global,
                "rang_vikings": rang_vik,
                "est_bear_lead": rang_vik < 99,
            }
            pool_ville.append(fiche_h)
            pool_renforts.append(dict(fiche_h))

    # 2. Garde de Ville : Top 1 Infanterie + Top 1 Cavalerie + Top 1 Archers (puissance brute)
    pool_ville.sort(key=lambda x: (x["score_global"], x["etoiles"]), reverse=True)
    garde_ville = _extraire_trio_par_classe(pool_ville)
    ids_garde = {h["id"] for h in garde_ville}

    # Préparation du pool des renforts alliés (sans les 3 héros gardés en ville)
    pool_renforts = [h for h in pool_renforts if h["id"] not in ids_garde]
    pool_renforts.sort(
        key=lambda x: (
            x["est_bear_lead"],
            -x["rang_vikings"],
            x["etoiles"],
            x["score_global"],
        ),
        reverse=True,
    )

    # 3. Répartition des troupes et des trios de héros sur les escouades de renfort
    escouades = []
    cap_m = max(1, int(capacite_marche))
    cible_inf_par_marche = math.floor(cap_m * 0.75)
    cible_cav_par_marche = cap_m - cible_inf_par_marche

    for i in range(1, max(1, int(nb_marches)) + 1):
        inf_envoi = min(dispo_inf, cible_inf_par_marche)
        dispo_inf -= inf_envoi

        cav_envoi = min(dispo_cav, cible_cav_par_marche)
        dispo_cav -= cav_envoi

        # Complément en Infanterie si la Cavalerie manque pour remplir l'escouade
        reste_place = cap_m - (inf_envoi + cav_envoi)
        if reste_place > 0 and dispo_inf > 0:
            bonus_inf = min(dispo_inf, reste_place)
            inf_envoi += bonus_inf
            dispo_inf -= bonus_inf

        # Pioche dans pool_renforts (et non plus pool_heros)
        trio = _extraire_trio_par_classe(pool_renforts)
        if trio:
            lead_hero = f"{trio[0]['nom']} ({trio[0]['etoiles']:.1f}⭐)"
            if len(trio) > 1:
                accompagnants = " · ".join(
                    f"{h['nom']} ({h['classe'][:3]})" for h in trio[1:]
                )
                note_hero = f"+ {accompagnants}"
            else:
                note_hero = f"Classe : {trio[0]['classe']}"
        else:
            lead_hero = "Sans héros (Troupes seules)"
            note_hero = "Aucun héros restant dans le roster"

        total_esc = inf_envoi + cav_envoi
        taux_remplissage = round((total_esc / cap_m) * 100)

        escouades.append(
            {
                "numero": i,
                "lead_hero": lead_hero,
                "note_hero": note_hero,
                "inf": inf_envoi,
                "cav": cav_envoi,
                "arc": 0,
                "total": total_esc,
                "taux_remplissage": taux_remplissage,
            }
        )

    # 4. Calcul des Vagues QG #10 et #20 (Plafond Rally Cap ÷ 15)
    cap_hq_par_joueur = max(5_000, int(capacite_rallye_hq) // 15)
    hq10_inf = math.floor(cap_hq_par_joueur * 0.75)
    hq10_cav = cap_hq_par_joueur - hq10_inf

    if int(difficulte_vikings) >= 21:
        hq20_ratio = "50/30/20"
        hq20_inf = math.floor(cap_hq_par_joueur * 0.50)
        hq20_cav = math.floor(cap_hq_par_joueur * 0.30)
        hq20_arc = cap_hq_par_joueur - hq20_inf - hq20_cav
    else:
        hq20_ratio = "75/25/0"
        hq20_inf = hq10_inf
        hq20_cav = hq10_cav
        hq20_arc = 0

    return {
        "difficulte_vikings": difficulte_vikings,
        "garde_ville": garde_ville,
        "inf_restante_ville": dispo_inf,
        "cav_restante_ville": dispo_cav,
        "arc_restants_ville": dispo_arc,
        "ville_videe_ok": (dispo_inf == 0 and dispo_cav == 0),
        "cap_hq_par_joueur": cap_hq_par_joueur,
        "hq10": {"inf": hq10_inf, "cav": hq10_cav},
        "hq20": {
            "ratio": hq20_ratio,
            "inf": hq20_inf,
            "cav": hq20_cav,
            "arc": hq20_arc,
        },
        "escouades": escouades,
    }


TIERS_PRECEDENTS = {"T11": "T10", "T10": "T9", "T9": "T8", "T8": "T7", "T7": "T6"}


def planifier_entrainement_kvk_j4(
    tier_cible: str,
    bonus_vitesse_base_pct: float,
    ministre_education_j4: bool,
    total_acc_dispo_min: int,
    jours_avant_kvk_j4: int = 14,
    unites_deja_a_promouvoir: int = 0,
    nb_casernes_actives: int = 3,
    manque_bear_unites: int = 0,
    manque_inf_radiant: int = 0,
    manque_arc_bear: int = 0,
    manque_cav_bear: int = 0,
    gain_hebdo_acc_jours: float = 3.5,
    olander_oration_lvl: int = 0,
) -> dict:
    """
    Calcule la capacité RÉALISTE de formation et promotion d'ici le KvK Jour 4 :
    - Stock projeté au KvK J4 = Stock actuel + Gain hebdomadaire estimé d'ici le J4
    - Production naturelle continue en Tier-1 (avec répartition ajustée Inf / Cav / Arc)
    - Sanctuarisation stricte des speedups requis pour promouvoir tout le stock au KvK J4
    - Budget excédentaire utilisable pendant un événement Hors-KvK (SG / Brawl) pour entraîner
      des Tier-1 supplémentaires sans jamais mettre en danger le KvK J4.
    """
    t_cible = tier_cible if tier_cible in MIN_ENTRAINEMENT_PAR_UNITE else "T10"
    t_moins_1 = TIERS_PRECEDENTS.get(t_cible, "T9")

    v_base = max(0.0, float(bonus_vitesse_base_pct))
    div_hors_kvk = 1.0 + (v_base / 100.0)
    div_j4_kvk = 1.0 + ((v_base + (50.0 if ministre_education_j4 else 0.0)) / 100.0)

    jours = max(0, int(jours_avant_kvk_j4))
    min_promo_base = MIN_PROMOTION_PAR_UNITE.get(t_cible, 0.42)
    min_promo_reelle_j4 = min_promo_base / div_j4_kvk

    min_base_t_moins_1 = MIN_ENTRAINEMENT_PAR_UNITE.get(t_moins_1, 0.90)
    min_reelle_t_moins_1_hors = min_base_t_moins_1 / div_hors_kvk
    min_reelle_t_moins_1_event = min_base_t_moins_1 / div_j4_kvk  # Avec Ministre pendant event

    # 1. Projection réaliste du stock d'accélérateurs au Jour 4 KvK
    gain_futur_min = int(round((jours / 7.0) * max(0.0, float(gain_hebdo_acc_jours)) * 1440))
    stock_projete_kvk_min = int(total_acc_dispo_min) + gain_futur_min

    # 2. Production naturelle continue en Tier-1 d'ici le Jour 4 (0 speedup dépensé)
    minutes_naturelles_totales = jours * 1440 * max(1, int(nb_casernes_actives))
    troupes_formees_hors_kvk = int(minutes_naturelles_totales // max(0.01, min_reelle_t_moins_1_hors))
    troupes_par_caserne_j4 = troupes_formees_hors_kvk // max(1, int(nb_casernes_actives))

    # 3. Calcul du coût en speedups pour promouvoir TOUTES les troupes Tier-1 au Jour 4 KvK
    stock_t_moins_1_avant_event = int(unites_deja_a_promouvoir) + troupes_formees_hors_kvk
    cout_promo_base_min = math.ceil(stock_t_moins_1_avant_event * min_promo_reelle_j4)

    # 4. Budget excédentaire utilisable pendant un événement Hors-KvK (SG / Brawl)
    # Chaque Tier-1 supplémentaire entraîné pendant un event coûte :
    #   (temps entraînement T-1 pendant event) + (temps promotion T-1 -> T au KvK J4)
    marge_securite_min = max(0, stock_projete_kvk_min - cout_promo_base_min)
    cout_cycle_complet_t_moins_1_min = min_reelle_t_moins_1_event + min_promo_reelle_j4

    troupes_t_moins_1_event_hors_kvk = int(
        marge_securite_min // max(0.01, cout_cycle_complet_t_moins_1_min)
    )
    speedups_utilisables_event_min = int(
        round(troupes_t_moins_1_event_hors_kvk * min_reelle_t_moins_1_event)
    )

    # 5. Volume total réaliste qui sera promu au Jour 4 KvK
    total_a_promouvoir_j4 = stock_t_moins_1_avant_event + troupes_t_moins_1_event_hors_kvk
    speedups_reserves_promo_min = math.ceil(total_a_promouvoir_j4 * min_promo_reelle_j4)

    # S'il reste encore un reliquat après promotion, il peut former des T-cible neufs au J4
    reliquat_post_promo_min = max(0, stock_projete_kvk_min - speedups_utilisables_event_min - speedups_reserves_promo_min)
    min_neuf_j4 = MIN_ENTRAINEMENT_PAR_UNITE.get(t_cible, 1.25) / div_j4_kvk
    troupes_neuves_j4 = int(reliquat_post_promo_min // max(0.01, min_neuf_j4))

    # 6. Ajustement intelligent du ratio de formation entre les 3 casernes (Inf / Cav / Arc)
    # Production naturelle : 3 casernes indépendantes en continu (1/3 Inf · 1/3 Cav · 1/3 Arc)
    troupes_par_caserne_j4 = troupes_formees_hors_kvk // 3
    nat_inf = troupes_par_caserne_j4
    nat_cav = troupes_par_caserne_j4
    nat_arc = troupes_formees_hors_kvk - nat_inf - nat_cav

    # Ajustement du ratio UNIQUEMENT sur les speedups dépensés pendant un événement à points
    besoin_inf = max(0, int(manque_inf_radiant))
    besoin_arc = max(0, int(manque_arc_bear))
    besoin_cav = max(0, int(manque_cav_bear))
    somme_besoins = besoin_inf + besoin_arc + besoin_cav

    if somme_besoins > 0:
        pct_inf = round((besoin_inf / somme_besoins) * 100)
        pct_arc = round((besoin_arc / somme_besoins) * 100)
        pct_cav = max(0, 100 - pct_inf - pct_arc)
    else:
        pct_inf, pct_cav, pct_arc = 34, 33, 33

    alloc_event_inf = int(round(troupes_t_moins_1_event_hors_kvk * (pct_inf / 100.0)))
    alloc_event_arc = int(round(troupes_t_moins_1_event_hors_kvk * (pct_arc / 100.0)))
    alloc_event_cav = max(0, troupes_t_moins_1_event_hors_kvk - alloc_event_inf - alloc_event_arc)


    # 7. Points KvK J4 réalistes (Promotions 25 pts + Entraînement neuf 45 pts × bonus Olander)
    oration_info = OLANDER_ORATION_PALIERS.get(
        max(0, min(10, int(olander_oration_lvl))), OLANDER_ORATION_PALIERS[0]
    )
    mult_olander = 1.0 + (oration_info["bonus_pct"] / 100.0)
    points_kvk_promo_j4 = int(round(total_a_promouvoir_j4 * 25 * mult_olander))
    points_kvk_entrainement_j4 = int(round(troupes_neuves_j4 * 45 * mult_olander))

    return {
        "tier_cible": t_cible,
        "tier_hors_kvk": t_moins_1,
        "jours_avant_kvk_j4": jours,
        "gain_hebdo_acc_jours": round(float(gain_hebdo_acc_jours), 1),
        "stock_actuel_jours": round(total_acc_dispo_min / 1440, 2),
        "gain_futur_jours": round(gain_futur_min / 1440, 2),
        "stock_projete_kvk_jours": round(stock_projete_kvk_min / 1440, 2),
        "manque_inf_radiant": besoin_inf,
        "manque_arc_bear": besoin_arc,
        "ratio_formation_ajuste": f"{pct_inf}% Inf / {pct_cav}% Cav / {pct_arc}% Arc",
        "alloc_event_inf": alloc_event_inf,
        "alloc_event_cav": alloc_event_cav,
        "alloc_event_arc": alloc_event_arc,
        "troupes_formees_hors_kvk": troupes_formees_hors_kvk,
        "troupes_par_caserne": troupes_par_caserne_j4,
        "unites_deja_a_promouvoir": int(unites_deja_a_promouvoir),
        "troupes_t_moins_1_event_hors_kvk": troupes_t_moins_1_event_hors_kvk,
        "speedups_utilisables_event_jours": round(speedups_utilisables_event_min / 1440, 2),
        "excedent_promo_jours": round(speedups_utilisables_event_min / 1440, 2),  # <-- Rétrocompatibilité sog_engine
        "peut_depenser_ailleurs": troupes_t_moins_1_event_hors_kvk > 0,
        "total_a_promouvoir_j4": total_a_promouvoir_j4,
        "speedups_reserves_promo_jours": round(speedups_reserves_promo_min / 1440, 2),
        "troupes_formables_ailleurs": troupes_neuves_j4,
        "points_kvk_promo_j4": points_kvk_promo_j4,
        "points_kvk_entrainement_j4": points_kvk_entrainement_j4,
        "points_kvk_total_j4": points_kvk_promo_j4 + points_kvk_entrainement_j4,
        "olander_bonus_pct": oration_info["bonus_pct"],
    }
