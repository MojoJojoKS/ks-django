COUTS_TRUEGOLD_TG = {
    "Centre-Ville (Town Center)": {
        1: (660, 0),
        2: (790, 0),
        3: (1190, 0),
        4: (1400, 0),
        5: (1675, 0),
        6: (900, 60),
        7: (1080, 90),
        8: (1080, 120),
    },
    "Ambassade": {
        1: (165, 0),
        2: (195, 0),
        3: (295, 0),
        4: (350, 0),
        5: (415, 0),
        6: (225, 13),
        7: (270, 19),
        8: (270, 30),
    },
    "Centre de Commandement": {
        1: (130, 0),
        2: (155, 0),
        3: (235, 0),
        4: (280, 0),
        5: (335, 0),
        6: (180, 12),
        7: (216, 18),
        8: (216, 24),
    },
    "Infirmerie": {
        1: (130, 0),
        2: (155, 0),
        3: (235, 0),
        4: (280, 0),
        5: (335, 0),
        6: (180, 12),
        7: (216, 18),
        8: (216, 24),
    },
    "Camp d'Infanterie": {
        1: (295, 0),
        2: (355, 0),
        3: (535, 0),
        4: (630, 0),
        5: (750, 0),
        6: (405, 25),
        7: (486, 37),
        8: (486, 54),
    },
    "Camp de Cavalerie": {
        1: (295, 0),
        2: (355, 0),
        3: (535, 0),
        4: (630, 0),
        5: (750, 0),
        6: (405, 25),
        7: (486, 37),
        8: (486, 54),
    },
    "Camp d'Archers": {
        1: (295, 0),
        2: (355, 0),
        3: (535, 0),
        4: (630, 0),
        5: (750, 0),
        6: (405, 25),
        7: (486, 37),
        8: (486, 54),
    },
}

CATALOGUE_BATIMENTS = (
    {
        "nom": "Centre-Ville (Town Center)",
        "tier_prio": "S",
        "rang_num": 1,
        "role": "Plafond global & déblocage Truegold (TC 30)",
        "conseil": "Ne jamais laisser inactif. Prérequis clés : TC 15 (Amb 14 + Cav 14), TC 20 (Amb 19 + Acad 19), TC 25 (Amb 24 + Inf 24), TC 30 (Amb 29 + Arc 29).",
    },
    {
        "nom": "Ambassade",
        "tier_prio": "S",
        "rang_num": 2,
        "role": "Prérequis quasi permanent du TC & Aide d'Alliance",
        "conseil": "Maximise le temps gagné par les aides d'alliance et bloque presque tous les paliers du Centre-Ville.",
    },
    {
        "nom": "Académie",
        "tier_prio": "S",
        "rang_num": 3,
        "role": "Multiplicateur permanent (Recherches & TC 30)",
        "conseil": "Requis Niv. 30 pour passer le TC en Truegold (TG1). Gardez la file de recherche active 24h/24.",
    },
    {
        "nom": "Camp d'Infanterie",
        "tier_prio": "A",
        "rang_num": 4,
        "role": "Priorité Troupes #1 (Mur frontal & T10/TG)",
        "conseil": "Première caserne à monter en Truegold (TG1–TG8) pour renforcer la ligne de front.",
    },
    {
        "nom": "Camp d'Archers",
        "tier_prio": "A",
        "rang_num": 5,
        "role": "Priorité Troupes #2 (DPS principal Rallye / Bear)",
        "conseil": "Prioritaire pour les joiners Bear Hunt et le DPS global une fois l'Infanterie solide.",
    },
    {
        "nom": "Camp de Cavalerie",
        "tier_prio": "A",
        "rang_num": 6,
        "role": "Priorité Troupes #3 (Mobilité & Gen 4+ Cav)",
        "conseil": "À monter en parallèle des prérequis TC ou dès que vous avez Petra / Ava.",
    },
    {
        "nom": "Centre de Commandement",
        "tier_prio": "B",
        "rang_num": 7,
        "role": "Taille de marche déployable & capacité de Rallye",
        "conseil": "Très rentable pour envoyer plus de troupes dans les rallyes Bear Hunt et PvP.",
    },
    {
        "nom": "Infirmerie",
        "tier_prio": "B",
        "rang_num": 8,
        "role": "Capacité de blessés (À éviter en Truegold)",
        "conseil": "Guide Truegold : ne dépensez pas de Truegold ici (utilisez le soin par lots d'alliance).",
    },
)

JALONS_TRUEGOLD_SERVEUR = (
    {
        "jalon": "Flux Truegold (Intel & Quotidien)",
        "jour": 70,
        "prerequis": "Royaume Jour ~70",
        "detail": "Le Truegold commence à s'accumuler via les missions Watchtower Intel (dès TC 30) et quêtes quotidiennes.",
    },
    {
        "jalon": "TG4–TG5 & Truegold Crucible",
        "jour": 150,
        "prerequis": "Royaume Jour ~150 + TC 30",
        "detail": "Débloque le Creuset (Truegold Crucible) : convertissez vos ressources chaque jour sans exception.",
    },
    {
        "jalon": "War Academy & Troupes T11",
        "jour": 220,
        "prerequis": "Royaume Jour ~220 + TC 30",
        "detail": "Système séparé fonctionnant à la Truegold Dust et à l'Or (l'Or est le vrai goulot d'étranglement).",
    },
    {
        "jalon": "TG6–TG8 & Tempered Truegold",
        "jour": 315,
        "prerequis": "Royaume Jour ~315 + Gen 5",
        "detail": "Utilisez le Super Raffinage au Creuset (1er essai/jour à -50%, ne pas spammer les paliers chers).",
    },
)

# Tiers officiels selon le guide Kingshot Building Priority 2026
TIERS_BATIMENTS_GUIDE = {
    "Centre-Ville (Town Center)": (
        "S-Tier (#1 Absolu)",
        "Débloque tous les plafonds de bâtiments, troupes et recherches. Ne jamais laisser à l'arrêt.",
    ),
    "Ambassade": (
        "S-Tier (Bloqueur TC)",
        "Prérequis quasi permanent du Centre-Ville + augmente la valeur d'Aide d'Alliance.",
    ),
    "Académie": (
        "S-Tier (Multiplicateur)",
        "Débloque les recherches permanentes (Croissance, Économie, Combat). À garder active 24/7.",
    ),
    "Camp d'Infanterie": (
        "A-Tier (Militaire)",
        "Débloque les paliers d'Infanterie et tourne dans les prérequis du Centre-Ville.",
    ),
    "Camp d'Archers": (
        "A-Tier (Militaire)",
        "Débloque les paliers d'Archers et tourne dans les prérequis du Centre-Ville.",
    ),
    "Camp de Cavalerie": (
        "A-Tier (Militaire)",
        "Débloque les paliers de Cavalerie et tourne dans les prérequis du Centre-Ville.",
    ),
    "Infirmerie": (
        "A-Tier (Protection)",
        "Sauve les troupes blessées en KvK / Castle Battle. Prioritaire avant les guerres ou si prérequis TC.",
    ),
    "Centre de Commandement": (
        "Situationnel (Combat/Bear)",
        "Augmente la taille de marche et de rallye. Prioritaire pour Rally Leads & Joiners Bear.",
    ),
    "Entrepôt": (
        "B-Tier (Protection)",
        "Protège les ressources non emballées. Monter uniquement si prérequis TC ou surplus exposé.",
    ),
}

# Prérequis typiques des paliers clés du Centre-Ville (TC 2 -> TC 30)
PREREQUIS_TC_PALIERS = {
    10: [("Camp d'Archers", 9), ("Académie", 9)],
    15: [("Ambassade", 14), ("Camp de Cavalerie", 14)],
    18: [("Ambassade", 17), ("Académie", 17)],  # Débloque la Cage aux Bêtes (Pets)
    20: [("Ambassade", 19), ("Académie", 19)],
    22: [("Ambassade", 21), ("Infirmerie", 21)],
    24: [("Ambassade", 23), ("Centre de Commandement", 23)],
    25: [("Ambassade", 24), ("Camp d'Infanterie", 24)],
    26: [("Ambassade", 25), ("Camp de Cavalerie", 25)],
    27: [("Ambassade", 26), ("Académie", 26)],
    28: [("Ambassade", 27), ("Infirmerie", 27)],
    29: [("Ambassade", 28), ("Centre de Commandement", 28)],
    30: [("Ambassade", 29), ("Camp d'Archers", 29)],
}
from core.kvk_engine import OLANDER_ORATION_PALIERS

def simuler_budget_kvk_j1_batiments(
    roadmap: list[dict],
    stocks: dict[str, int],
    olander_oration_lvl: int = 0,
) -> dict:
    """
    Calcule combien de sous-paliers Truegold de la roadmap sont finançables d'un coup
    le Jour 1 du KvK avec le stock actuel (TG, TTG, Accélérateurs) et le score KvK généré.
    """
    dispo_tg = int(stocks.get("truegold", 0))
    dispo_ttg = int(stocks.get("tempered_tg", 0))
    dispo_acc_min = int(stocks.get("accel_const", 0))

    oration = OLANDER_ORATION_PALIERS.get(
        max(0, min(10, int(olander_oration_lvl))), OLANDER_ORATION_PALIERS[0]
    )
    mult_olander = 1.0 + (oration["bonus_pct"] / 100.0)
    objectif_j1 = oration["coffre_bonus"] or 200_000

    tg_restant = dispo_tg
    ttg_restant = dispo_ttg
    acc_restant = dispo_acc_min

    sous_paliers_financables = 0
    tg_depense = 0
    ttg_depense = 0
    acc_depense_min = 0
    etapes_validees = []

    # Parcourt les étapes Truegold de la roadmap dans l'ordre optimal
    for step in roadmap:
        c_tg = int(step.get("cout_tg", 0))
        c_ttg = int(step.get("cout_ttg", 0))
        c_min = int(step.get("min_reelles", 0))
        if c_tg <= 0:
            continue

        if tg_restant >= c_tg and ttg_restant >= c_ttg:
            tg_restant -= c_tg
            ttg_restant -= c_ttg
            tg_depense += c_tg
            ttg_depense += c_ttg
            sous_paliers_financables += 1

            # Consomme les accélérateurs de construction disponibles pour accélérer le chantier au J1
            acc_utilise = min(acc_restant, c_min)
            acc_restant -= acc_utilise
            acc_depense_min += acc_utilise

            etapes_validees.append(f"{step['batiment']} ({step['action'].split('➡️')[-1].strip()})")
        else:
            break

    # Si l'utilisateur a des accélérateurs en surplus (ou est encore pré-TC30), ils scorent aussi à 30 pts/min
    acc_total_valorisable_j1 = dispo_acc_min
    pts_bruts = (
        (tg_depense * 2000)
        + (ttg_depense * 30000)
        + (acc_total_valorisable_j1 * 30)
    )
    pts_kvk_j1 = int(round(pts_bruts * mult_olander))
    pct_objectif = round((pts_kvk_j1 / objectif_j1) * 100, 1) if objectif_j1 > 0 else 0.0

    return {
        "sous_paliers_financables": sous_paliers_financables,
        "tg_depense": tg_depense,
        "tg_restant": tg_restant,
        "ttg_depense": ttg_depense,
        "acc_jours_total": round(acc_total_valorisable_j1 / 1440, 1),
        "pts_kvk_j1": pts_kvk_j1,
        "objectif_j1": objectif_j1,
        "pct_objectif": pct_objectif,
        "pct_barre": min(100, int(pct_objectif)),
        "coffre_atteint": pts_kvk_j1 >= objectif_j1,
        "olander_bonus_pct": oration["bonus_pct"],
        "etapes_validees": etapes_validees[:6],
    }


def analyser_chemin_tc_pre30(batiments_qs, profil_jeu: str = "") -> dict:
    """
    Calcule les bâtiments qui bloquent le prochain niveau de Centre-Ville (TC 1 -> TC 30)
    et applique la hiérarchie S-Tier / A-Tier / Situationnel du guide 2026.
    """
    niveaux = {b.nom: int(b.niveau_actuel) for b in batiments_qs}
    tc_actuel = niveaux.get("Centre-Ville (Town Center)", 1)

    if tc_actuel >= 30:
        return {
            "est_tc30": True,
            "tc_actuel": tc_actuel,
            "tc_cible": 30,
            "bloqueurs": [],
            "conseil_queue": "TC 30 atteint : basculez sur l'optimisation Truegold (TG1–TG8) et gardez vos accélérateurs pour KvK / Hall of Governors.",
            "ordre_pre30": [],
        }

    tc_cible = tc_actuel + 1
    # Cherche le palier connu ou applique la règle standard (Ambassade + bâtiment rotatif à tc_actuel)
    paire_req = PREREQUIS_TC_PALIERS.get(tc_cible)
    if not paire_req:
        rotatifs = [
            "Camp d'Infanterie",
            "Camp d'Archers",
            "Camp de Cavalerie",
            "Académie",
            "Infirmerie",
            "Centre de Commandement",
        ]
        bat_rot = rotatifs[tc_cible % len(rotatifs)]
        paire_req = [("Ambassade", tc_actuel), (bat_rot, tc_actuel)]

    bloqueurs = []
    for nom_req, niv_req in paire_req:
        niv_cur = niveaux.get(nom_req, 1)
        if niv_cur < niv_req:
            bloqueurs.append(
                {
                    "batiment": nom_req,
                    "niveau_actuel": niv_cur,
                    "niveau_requis": niv_req,
                    "ecart": niv_req - niv_cur,
                }
            )

    # Construction de la liste priorisée pré-TC30
    ordre_pre30 = []
    # 1. Bloqueurs directs du prochain TC
    for bl in bloqueurs:
        ordre_pre30.append(
            {
                "priorite": len(ordre_pre30) + 1,
                "tier": "🔥 Bloqueur TC",
                "batiment": bl["batiment"],
                "action": f"Monter Niv. {bl['niveau_actuel']} ➡️ Niv. {bl['niveau_requis']}",
                "raison": f"Prérequis obligatoire pour lancer Centre-Ville Niv. {tc_cible}",
                "statut": f"Manque {bl['ecart']} niv.",
            }
        )

    # 2. Centre-Ville lui-même
    ordre_pre30.append(
        {
            "priorite": len(ordre_pre30) + 1,
            "tier": "👑 S-Tier (#1)",
            "batiment": "Centre-Ville (Town Center)",
            "action": f"Lancer TC Niv. {tc_actuel} ➡️ Niv. {tc_cible}",
            "raison": "Ne jamais laisser le Centre-Ville inactif : débloque les plafonds suivants",
            "statut": "✅ Prêt à lancer" if not bloqueurs else "⏳ Après prérequis",
        }
    )

    # 3. Bâtiments S-Tier / A-Tier en retard (> 2 niveaux sous le TC)
    for nom_b, (tier_lbl, desc) in TIERS_BATIMENTS_GUIDE.items():
        if nom_b == "Centre-Ville (Town Center)":
            continue
        if any(b["batiment"] == nom_b for b in bloqueurs):
            continue
        niv_b = niveaux.get(nom_b, 1)
        if niv_b < tc_actuel - 1:
            ordre_pre30.append(
                {
                    "priorite": len(ordre_pre30) + 1,
                    "tier": tier_lbl,
                    "batiment": nom_b,
                    "action": f"Rattraper Niv. {niv_b} ➡️ Niv. {tc_actuel}",
                    "raison": desc,
                    "statut": "Recommandé",
                }
            )

    conseil_queue = (
        "TC 15–19 : Utilisez la location 2e file (1 000 gemmes / 2 jours) uniquement lors des gros rushs."
        if tc_actuel < 20
        else "TC 20–29 (15 à 40 jours/niveau) : Gardez les deux files actives (TC + prérequis) et demandez toujours l'Aide d'Alliance avant d'accélérer."
    )

    return {
        "est_tc30": False,
        "tc_actuel": tc_actuel,
        "tc_cible": tc_cible,
        "bloqueurs": bloqueurs,
        "conseil_queue": conseil_queue,
        "ordre_pre30": ordre_pre30,
    }


def evaluer_timeline_truegold(age_serveur_jours: int, kid: int = 0) -> dict:
    age = max(0, int(age_serveur_jours))
    etapes = []
    for j in JALONS_TRUEGOLD_SERVEUR:
        actif = age >= j["jour"]
        etapes.append(
            {
                **j,
                "actif": actif,
                "reste": max(0, j["jour"] - age),
            }
        )
    return {
        "kid": kid,
        "age_serveur": age,
        "etapes": etapes,
    }


# Temps de base (en heures) pour un niveau TG complet (5 sous-paliers) sur le Centre-Ville
# Les autres bâtiments ont un ratio fixe par rapport au TC (Ambassade ~25%, Camps ~45%, Commandement/Infirmerie ~20%)
HEURES_BASE_TG_TC = {
    1: 120,  # 5 x 24h
    2: 140,
    3: 180,
    4: 220,
    5: 260,
    6: 300,
    7: 340,
    8: 380,
}

RATIO_TEMPS_BATIMENT = {
    "Centre-Ville (Town Center)": 1.0,
    "Ambassade": 0.25,
    "Camp d'Infanterie": 0.45,
    "Camp de Cavalerie": 0.45,
    "Camp d'Archers": 0.45,
    "Centre de Commandement": 0.20,
    "Infirmerie": 0.20,
}

def planifier_actions_hors_kvk_batiments(
    tc_niv: int,
    roadmap: list[dict],
    stocks: dict[str, int],
    jours_avant_kvk: int = 14,
    reserve_kvk_tg: int = 150,
    reserve_kvk_acc_jours: float = 5.0,
    deux_files_construction: bool = False,
) -> dict:
    dispo_tg = int(stocks.get("truegold", 0))
    dispo_ttg = int(stocks.get("tempered_tg", 0))
    dispo_acc_min = int(stocks.get("accel_const", 0))

    gains_tg_attendus = (jours_avant_kvk * 12) if tc_niv >= 30 else 0
    stock_projete_kvk_tg = dispo_tg + gains_tg_attendus

    budget_libre_tg = max(0, min(dispo_tg, stock_projete_kvk_tg - reserve_kvk_tg))
    budget_libre_acc_min = max(0, dispo_acc_min - int(reserve_kvk_acc_jours * 1440))

    actions_autorisees = []

    if tc_niv < 30:
        if deux_files_construction and len(roadmap) >= 2:
            # Affectation parallèle immédiate sur File #1 et File #2
            file_1 = roadmap[0]
            # Cherche pour la File #2 un bâtiment différent de la File #1
            file_2 = next(
                (s for s in roadmap[1:] if s["batiment"] != file_1["batiment"]),
                roadmap[1],
            )
            actions_autorisees.append(
                {
                    "file": "🏗️ File #1 (Principale)",
                    "batiment": file_1["batiment"],
                    "action": file_1["action"],
                    "cout": "Ressources standard (0 Truegold)",
                    "conseil": "✅ Lancer en priorité sur la 1ère file",
                }
            )
            actions_autorisees.append(
                {
                    "file": "🔨 File #2 (Parallèle)",
                    "batiment": file_2["batiment"],
                    "action": file_2["action"],
                    "cout": "Ressources standard (0 Truegold)",
                    "conseil": "✅ Lancer simultanément sur la 2e file",
                }
            )
        else:
            for idx, step in enumerate(roadmap[:3]):
                actions_autorisees.append(
                    {
                        "file": "🏗️ File #1" if idx == 0 else "⏳ En attente",
                        "batiment": step["batiment"],
                        "action": step["action"],
                        "cout": "Ressources standard (0 Truegold)",
                        "conseil": "✅ Lancer maintenant"
                        if idx == 0
                        else "💡 Activez la 2e file pour lancer en parallèle",
                    }
                )
    else:
        tg_restant_libre = budget_libre_tg
        nb_files = 2 if deux_files_construction else 1
        for idx, step in enumerate(roadmap):
            c_tg = int(step.get("cout_tg", 0))
            c_ttg = int(step.get("cout_ttg", 0))
            if c_tg <= 0:
                continue
            if tg_restant_libre >= c_tg and dispo_ttg >= c_ttg:
                tg_restant_libre -= c_tg
                num_f = (idx % nb_files) + 1
                actions_autorisees.append(
                    {
                        "file": f"🏗️ File #{num_f}" if idx < nb_files else "📋 File suivante",
                        "batiment": step["batiment"],
                        "action": step["action"],
                        "cout": step["cout"],
                        "conseil": "✅ Excédent libre (idéal pendant Strongest Governor J1)",
                    }
                )
            else:
                break

    return {
        "jours_avant_kvk": jours_avant_kvk,
        "tc_niv": tc_niv,
        "deux_files": deux_files_construction,
        "gains_tg_attendus": gains_tg_attendus,
        "budget_libre_tg": budget_libre_tg,
        "budget_libre_acc_jours": round(budget_libre_acc_min / 1440, 1),
        "reserve_kvk_tg": reserve_kvk_tg,
        "reserve_kvk_acc_jours": reserve_kvk_acc_jours,
        "actions_autorisees": actions_autorisees,
    }


def construire_tableau_bord_batiments(
    batiments_qs,
    stocks: dict[str, int],
    profil_jeu: str = "F2P / Équilibré (Infanterie → Archers → Cavalerie)",
    bonus_vitesse_const_pct: float = 120.0,
    ministre_interieur: bool = True,
    aide_alliance_pct: float = 15.0,
    olander_oration_lvl: int = 0,
    jours_avant_kvk: int = 14,
    deux_files_construction: bool = False,
    crucible_faits_auj: int = 0,
    crucible_max_jour: int = 5,
) -> dict:

    db_map = {str(b.nom).strip(): b for b in batiments_qs}
    tc_obj = db_map.get("Centre-Ville (Town Center)")
    tc_niv = int(tc_obj.niveau_actuel) if tc_obj else 25
    tc_tg = int(tc_obj.niveau_truegold) if tc_obj else 0

    dispo_tg = int(stocks.get("truegold", 0))
    dispo_ttg = int(stocks.get("tempered_tg", 0))
    dispo_acc_min = int(stocks.get("accel_const", 0))

    # Calcul du diviseur de vitesse réelle (Vitesse base + Ministre Intérieur +50%)
    v_totale = max(0.0, float(bonus_vitesse_const_pct)) + (50.0 if ministre_interieur else 0.0)
    diviseur_vitesse = 1.0 + (v_totale / 100.0)
    facteur_aide = max(0.5, 1.0 - (float(aide_alliance_pct) / 100.0))

    fiches = []
    roadmap = []
    cumul_tg_roadmap = 0
    cumul_ttg_roadmap = 0
    cumul_min_roadmap = 0

    for meta in CATALOGUE_BATIMENTS:
        nom = meta["nom"]
        obj = db_map.get(nom)
        if not obj:
            continue

        niv = int(obj.niveau_actuel or 1)
        tg = int(obj.niveau_truegold or 0)
        sub_tg = max(0, min(4, int(getattr(obj, "sous_palier_tg", 0) or 0))) if tg < 8 else 0
        est_phase_tg = niv >= 30

        cout_palier_tg = 0
        cout_palier_ttg = 0
        cout_sous_palier_tg = 0
        cout_sous_palier_ttg = 0
        min_reelles_sous_palier = 0
        pts_kvk_sous_palier = 0
        prochain_objectif = ""
        couvert = True

        if not est_phase_tg:
            prochain_objectif = f"Monter Niv. {niv} ➡️ Niv. {niv + 1}"
            if nom != "Centre-Ville (Town Center)" and niv < tc_niv:
                roadmap.append(
                    {
                        "rang": meta["rang_num"],
                        "batiment": nom,
                        "tier": meta["tier_prio"],
                        "action": f"Monter Niv. {niv} ➡️ Niv. {min(tc_niv, niv + 1)} (aligner sur TC {tc_niv})",
                        "cout": "Ressources + Accél. Construction",
                        "cout_tg": 0,
                        "cout_ttg": 0,
                        "duree_txt": "Variable",
                        "pts_kvk": 0,
                        "statut": "▶️ Avant TC suivant" if meta["tier_prio"] == "S" else "⏳ En file",
                        "faisable": True,
                    }
                )
        else:
            if tg < 8 and nom in COUTS_TRUEGOLD_TG:
                cout_palier_tg, cout_palier_ttg = COUTS_TRUEGOLD_TG[nom][tg + 1]
                # Coût exact d'un seul sous-palier (1/5e du palier complet)
                cout_sous_palier_tg = max(1, round(cout_palier_tg / 5))
                cout_sous_palier_ttg = round(cout_palier_ttg / 5) if cout_palier_ttg > 0 else 0

                # Temps réel d'un sous-palier (en minutes) après vitesse + Ministre + Aide d'alliance
                heures_brutes_sp = (HEURES_BASE_TG_TC.get(tg + 1, 180) * RATIO_TEMPS_BATIMENT.get(nom, 0.3)) / 5.0
                min_reelles_sous_palier = max(15, round((heures_brutes_sp * 60 / diviseur_vitesse) * facteur_aide))

                # Points KvK Jour 1 générés par ce sous-palier (2 000 pts/TG + 30 000 pts/TTG + 30 pts/min)
                pts_kvk_sous_palier = (
                    (cout_sous_palier_tg * 2000)
                    + (cout_sous_palier_ttg * 30000)
                    + (min_reelles_sous_palier * 30)
                )

                prochain_objectif = f"TG {tg} ({sub_tg}/5) ➡️ {'TG ' + str(tg + 1) if sub_tg == 4 else f'TG {tg} ({sub_tg + 1}/5)'}"
                couvert = (dispo_tg >= cout_sous_palier_tg) and (dispo_ttg >= cout_sous_palier_ttg)

                if nom != "Infirmerie":
                    prio_tg = meta["rang_num"]
                    if "Joiner" in profil_jeu and nom == "Camp d'Archers":
                        prio_tg = 3

                    cout_str = f"{cout_sous_palier_tg:,} TG" + (
                        f" + {cout_sous_palier_ttg} TTG" if cout_sous_palier_ttg > 0 else ""
                    )
                    heures_sp = min_reelles_sous_palier // 60
                    mins_sp = min_reelles_sous_palier % 60
                    duree_txt = f"{heures_sp}h {mins_sp:02d}m" if heures_sp > 0 else f"{mins_sp}m"

                    roadmap.append(
                        {
                            "rang": prio_tg,
                            "batiment": nom,
                            "tier": meta["tier_prio"],
                            "action": f"{prochain_objectif} (1 sous-palier)",
                            "cout": cout_str,
                            "cout_tg": cout_sous_palier_tg,
                            "cout_ttg": cout_sous_palier_ttg,
                            "min_reelles": min_reelles_sous_palier,
                            "duree_txt": duree_txt,
                            "pts_kvk": pts_kvk_sous_palier,
                            "statut": "✅ Prêt (Garder KvK J1 / SG J1)"
                            if couvert
                            else f"⏳ Manque {max(0, cout_sous_palier_tg - dispo_tg):,} TG",
                            "faisable": couvert,
                        }
                    )
            elif nom == "Académie":
                prochain_objectif = "Niv. 30 Max (Prêt pour Truegold)"
            else:
                prochain_objectif = "TG 8 Max atteint 🏆"

        fiches.append(
            {
                **meta,
                "id": obj.id,
                "niveau": niv,
                "tg": tg,
                "sub_tg": sub_tg,
                "est_phase_tg": est_phase_tg,
                "prochain_objectif": prochain_objectif,
                "cout_prochain_tg": cout_sous_palier_tg,
                "cout_prochain_ttg": cout_sous_palier_ttg,
                "cout_palier_complet_tg": cout_palier_tg,
                "duree_sous_palier_min": min_reelles_sous_palier,
                "pts_kvk_sous_palier": pts_kvk_sous_palier,
                "couvert": couvert,
                "est_bloqueur_tc": False,
            }
        )

        # --- SIMULATION MULTI-ÉTAPES DE LA ROADMAP (JUSQU'À 18 ÉTAPES À VENIR) ---
    roadmap = []
    # Copie virtuelle des niveaux actuels pour projeter l'enchaînement des améliorations
    sim_niv = {f["nom"]: int(f["niveau"]) for f in fiches}
    sim_tg = {f["nom"]: int(f["tg"]) for f in fiches}
    sim_sub = {f["nom"]: int(f["sub_tg"]) for f in fiches}
    meta_par_nom = {m["nom"]: m for m in CATALOGUE_BATIMENTS}

    rotatifs_pre30 = [
        "Camp d'Infanterie",
        "Camp d'Archers",
        "Camp de Cavalerie",
        "Académie",
        "Infirmerie",
        "Centre de Commandement",
    ]

    # Phase A : Projection pas-à-pas jusqu'au Centre-Ville Niv. 30
    while sim_niv.get("Centre-Ville (Town Center)", 1) < 30 and len(roadmap) < 18:
        tc_cur = sim_niv["Centre-Ville (Town Center)"]
        tc_next = tc_cur + 1

        # Prérequis officiels pour débloquer tc_next
        reqs = PREREQUIS_TC_PALIERS.get(
            tc_next,
            [("Ambassade", tc_cur), (rotatifs_pre30[tc_next % len(rotatifs_pre30)], tc_cur)],
        )

        # 1. D'abord monter les bâtiments qui bloquent tc_next
        for nom_req, niv_cible_req in reqs:
            if nom_req not in sim_niv:
                continue
            while sim_niv[nom_req] < niv_cible_req and len(roadmap) < 18:
                n_avant = sim_niv[nom_req]
                sim_niv[nom_req] = n_avant + 1
                m_info = meta_par_nom.get(nom_req, {"tier_prio": "A"})
                roadmap.append(
                    {
                        "batiment": nom_req,
                        "tier": m_info["tier_prio"],
                        "action": f"Monter Niv. {n_avant} ➡️ Niv. {n_avant + 1} (Prérequis TC {tc_next})",
                        "cout": "Ressources + Accél. Construction",
                        "cout_tg": 0,
                        "cout_ttg": 0,
                        "min_reelles": 0,
                        "duree_txt": "Prérequis",
                        "pts_kvk": 0,
                        "statut": "🔥 Prérequis TC"
                        if n_avant == db_map[nom_req].niveau_actuel
                        else "⏳ Étape suivante",
                        "faisable": True,
                        "est_etape_immediate": (n_avant == db_map[nom_req].niveau_actuel),
                    }
                )

        # 2. Ensuite monter le Centre-Ville lui-même (tc_cur -> tc_next)
        if len(roadmap) < 18:
            est_immediat = (tc_cur == tc_niv) and all(
                sim_niv.get(r_nom, 30) >= r_niv for r_nom, r_niv in reqs
            )
            sim_niv["Centre-Ville (Town Center)"] = tc_next
            roadmap.append(
                {
                    "batiment": "Centre-Ville (Town Center)",
                    "tier": "S",
                    "action": f"Monter Centre-Ville Niv. {tc_cur} ➡️ Niv. {tc_next}",
                    "cout": "Débloque le palier suivant",
                    "cout_tg": 0,
                    "cout_ttg": 0,
                    "min_reelles": 0,
                    "duree_txt": "Priorité #1",
                    "pts_kvk": 0,
                    "statut": "✅ Prêt à lancer" if est_immediat else "🔒 Après prérequis",
                    "faisable": est_immediat,
                    "est_etape_immediate": (tc_cur == tc_niv),
                }
            )

    # Phase B : Projection des sous-paliers Truegold (TG1 -> TG8) une fois TC 30 atteint
    ordre_tg_noms = [
        "Centre-Ville (Town Center)",
        "Camp d'Infanterie",
        "Camp d'Archers",
        "Camp de Cavalerie",
        "Ambassade",
        "Centre de Commandement",
    ]
    if "Joiner" in profil_jeu:
        ordre_tg_noms = [
            "Centre-Ville (Town Center)",
            "Camp d'Archers",
            "Camp d'Infanterie",
            "Camp de Cavalerie",
            "Ambassade",
            "Centre de Commandement",
        ]

    tg_virtuel_restant = dispo_tg
    ttg_virtuel_restant = dispo_ttg

    while len(roadmap) < 18:
        progressed = False
        tc_t = sim_tg.get("Centre-Ville (Town Center)", 0)

        # 1. Détermine quel bâtiment doit avancer d'un sous-palier en respectant la règle :
        #    Un bâtiment secondaire ne peut jamais dépasser le niveau Truegold du Centre-Ville (cur_tg < tc_t).
        cibles_tour = []

        # a) D'abord, si le TC est au niveau tc_t, vérifie si les bâtiments prioritaires (< tc_t) doivent rattraper tc_t
        if tc_t >= 1:
            # Prérequis du TC suivant (Ambassade + 1 Camp au niveau tc_t) en priorité
            if sim_tg.get("Ambassade", 0) < tc_t:
                cibles_tour.append("Ambassade")
            camps_tg = ["Camp d'Infanterie", "Camp d'Archers", "Camp de Cavalerie", "Centre de Commandement"]
            c_prio = next((c for c in ordre_tg_noms if c in camps_tg and sim_tg.get(c, 0) < tc_t), None)
            if c_prio:
                cibles_tour.append(c_prio)

        # b) Si tous les prérequis du TC sont à tc_t (ou si TC est TG 0), le Centre-Ville monte vers tc_t + 1
        if not cibles_tour and tc_t < 8:
            cibles_tour.append("Centre-Ville (Town Center)")

        # c) Une fois le TC au max (TG 8), complète les bâtiments restants (< tc_t)
        if not cibles_tour:
            cibles_tour = [
                n for n in ordre_tg_noms
                if sim_tg.get(n, 0) < min(8, tc_t)
            ]

        for nom_b in cibles_tour:
            if len(roadmap) >= 18:
                break
            cur_tg = sim_tg.get(nom_b, 0)
            plafond_b = 8 if nom_b == "Centre-Ville (Town Center)" else tc_t
            if cur_tg >= plafond_b or nom_b not in COUTS_TRUEGOLD_TG:
                continue

            cur_sub = sim_sub.get(nom_b, 0)
            c_pal_tg, c_pal_ttg = COUTS_TRUEGOLD_TG[nom_b][cur_tg + 1]
            c_sp_tg = max(1, round(c_pal_tg / 5))
            c_sp_ttg = round(c_pal_ttg / 5) if c_pal_ttg > 0 else 0

            h_brutes = (HEURES_BASE_TG_TC.get(cur_tg + 1, 180) * RATIO_TEMPS_BATIMENT.get(nom_b, 0.3)) / 5.0
            min_sp = max(15, round((h_brutes * 60 / diviseur_vitesse) * facteur_aide))
            pts_sp = (c_sp_tg * 2000) + (c_sp_ttg * 30000) + (min_sp * 30)

            next_label = f"TG {cur_tg + 1}" if cur_sub == 4 else f"TG {cur_tg} ({cur_sub + 1}/5)"
            est_imm = (
                sim_niv.get(nom_b, 1) >= 30
                and cur_tg == int(db_map[nom_b].niveau_truegold or 0)
                and cur_sub == int(getattr(db_map[nom_b], "sous_palier_tg", 0) or 0)
                and (nom_b == "Centre-Ville (Town Center)" or cur_tg < tc_tg)
            )
            financable = (tg_virtuel_restant >= c_sp_tg) and (ttg_virtuel_restant >= c_sp_ttg)
            if financable:
                tg_virtuel_restant -= c_sp_tg
                ttg_virtuel_restant -= c_sp_ttg

            m_info = meta_par_nom.get(nom_b, {"tier_prio": "A"})
            h_sp, m_sp = divmod(min_sp, 60)
            duree_str = f"{h_sp}h {m_sp:02d}m" if h_sp > 0 else f"{m_sp}m"
            cout_str = f"{c_sp_tg:,} TG" + (f" + {c_sp_ttg} TTG" if c_sp_ttg > 0 else "")

            roadmap.append(
                {
                    "batiment": nom_b,
                    "tier": m_info["tier_prio"],
                    "action": f"Passer TG {cur_tg} ({cur_sub}/5) ➡️ {next_label}",
                    "cout": cout_str,
                    "cout_tg": c_sp_tg,
                    "cout_ttg": c_sp_ttg,
                    "min_reelles": min_sp,
                    "duree_txt": duree_str,
                    "pts_kvk": pts_sp,
                    "statut": "✅ Finançable (Garder KvK J1)"
                    if financable
                    else f"⏳ Manque {max(0, c_sp_tg - dispo_tg):,} TG",
                    "faisable": financable,
                    "est_etape_immediate": est_imm,
                }
            )

            if cur_sub < 4:
                sim_sub[nom_b] = cur_sub + 1
            else:
                sim_sub[nom_b] = 0
                sim_tg[nom_b] = cur_tg + 1
            progressed = True

        if not progressed:
            break

# Juste avant le calcul des budgets cumulés sur roadmap :
    for idx, step in enumerate(roadmap):
        if deux_files_construction:
            step["file_recommandee"] = "🏗️ File #1" if idx % 2 == 0 else "🔨 File #2"
        else:
            step["file_recommandee"] = "🏗️ File #1"


    tg_par_bat = {f["nom"]: int(f.get("tg", 0)) for f in fiches}
    camps_noms = [
        "Camp d'Infanterie",
        "Camp d'Archers",
        "Camp de Cavalerie",
        "Centre de Commandement",
    ]
    max_camp_tg = max((tg_par_bat.get(c, 0) for c in camps_noms), default=0)

    bloqueurs_tg = set()
    if tc_niv >= 30 and tc_tg >= 1:
        if tg_par_bat.get("Ambassade", 0) < tc_tg:
            bloqueurs_tg.add("Ambassade")
        if max_camp_tg < tc_tg:
            for c_nom in camps_noms:
                if c_nom in tg_par_bat and tg_par_bat[c_nom] < tc_tg:
                    bloqueurs_tg.add(c_nom)
                    break

    plan_pre30 = analyser_chemin_tc_pre30(batiments_qs, profil_jeu=profil_jeu)
    noms_bloqueurs_pre30 = {b["batiment"] for b in plan_pre30.get("bloqueurs", [])}

    for fiche in fiches:
        nom_b = fiche["nom"]
        tier_guide, conseil_guide = TIERS_BATIMENTS_GUIDE.get(
            nom_b,
            ("B-Tier (Secondaire)", "Monter uniquement si prérequis du Centre-Ville."),
        )
        fiche["tier_guide"] = tier_guide
        fiche["conseil_guide"] = conseil_guide
        fiche["est_bloqueur_tc"] = (nom_b in noms_bloqueurs_pre30) or (nom_b in bloqueurs_tg)
        fiche["bloque_par_tc"] = (
            fiche["est_phase_tg"]
            and nom_b != "Centre-Ville (Town Center)"
            and fiche["tg"] >= tc_tg
        )

    simu_kvk_j1 = simuler_budget_kvk_j1_batiments(
        roadmap=roadmap,
        stocks=stocks,
        olander_oration_lvl=olander_oration_lvl,
    )

    plan_hors_kvk = planifier_actions_hors_kvk_batiments(
        tc_niv=tc_niv,
        roadmap=roadmap,
        stocks=stocks,
        jours_avant_kvk=jours_avant_kvk,
        deux_files_construction=deux_files_construction,
    )

    crucible = simuler_truegold_crucible(
        raffinages_faits_auj=crucible_faits_auj,
        max_raffinages_jour=crucible_max_jour,
        jours_avant_kvk_j1=jours_avant_kvk,
        olander_oration_lvl=olander_oration_lvl,
    )

    return {
        "fiches": fiches,
        "tc_niv": tc_niv,
        "tc_tg": tc_tg,
        "roadmap": roadmap,
        "plan_pre30": plan_pre30,
        "total_pts_kvk_roadmap": sum(s.get("pts_kvk", 0) for s in roadmap if s.get("faisable")),
        "simu_kvk_j1": simu_kvk_j1,
        "plan_hors_kvk": plan_hors_kvk,
        "crucible": crucible,
    }



COUTS_PROGRESSIFS_CRUCIBLE = (5_000, 10_000, 20_000, 30_000, 40_000)
PROBAS_CRUCIBLE = (
    (1, 40),
    (2, 30),
    (3, 15),
    (4, 10),
    (5, 5),
)
MOYENNE_TG_PAR_RAFFINAGE = 2.1  # (1*0.40 + 2*0.30 + 3*0.15 + 4*0.10 + 5*0.05) = 2.10 TG/tirage

def simuler_truegold_crucible(
    raffinages_faits_auj: int = 0,
    max_raffinages_jour: int = 5,
    jours_avant_kvk_j1: int = 14,
    olander_oration_lvl: int = 0,
) -> dict:
    """
    Calcule les raffinages quotidiens du Truegold Crucible (coûts progressifs 5k->40k = 105k,
    puis 50k/tirage supplémentaire) et projette les Truegold + points KvK J1 accumulés.
    """
    max_j = max(5, int(max_raffinages_jour))
    faits = max(0, min(max_j, int(raffinages_faits_auj)))
    restants_auj = max_j - faits

    # Coût exact de chaque tirage de 1 à max_j
    grille_couts = [
        COUTS_PROGRESSIFS_CRUCIBLE[i] if i < len(COUTS_PROGRESSIFS_CRUCIBLE) else 50_000
        for i in range(max_j)
    ]
    cout_restant_auj = sum(grille_couts[faits:])
    cout_total_jour = sum(grille_couts)

    # Gains moyens (2,10 TG / tirage -> 10,5 TG/jour pour 5 tirages)
    tg_moy_auj = round(restants_auj * MOYENNE_TG_PAR_RAFFINAGE, 1)
    tg_moy_par_jour = round(max_j * MOYENNE_TG_PAR_RAFFINAGE, 1)
    tg_total_projete = int(round(tg_moy_auj + (max(0, int(jours_avant_kvk_j1)) * tg_moy_par_jour)))

    mult_olander = 1.0 + (max(0, min(10, int(olander_oration_lvl))) * 0.02)
    pts_kvk_j1_projetes = int(round(tg_total_projete * 2_000 * mult_olander))

    return {
        "faits_auj": faits,
        "restants_auj": restants_auj,
        "max_jour": max_j,
        "prochain_cout": grille_couts[faits] if faits < max_j else 0,
        "cout_restant_auj": cout_restant_auj,
        "cout_total_jour": cout_total_jour,
        "probas": PROBAS_CRUCIBLE,
        "tg_moy_auj": tg_moy_auj,
        "tg_moy_par_jour": tg_moy_par_jour,
        "tg_total_projete": tg_total_projete,
        "pts_kvk_j1_projetes": pts_kvk_j1_projetes,
        "termine_auj": restants_auj == 0,
    }
