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


def construire_tableau_bord_batiments(
    batiments_qs,
    stocks: dict[str, int],
    profil_jeu: str = "F2P / Équilibré (Infanterie → Archers → Cavalerie)",
) -> dict:
    """
    Évalue les bâtiments du joueur (Niv. 1–30 et TG1–TG8), calcule le coût exact du prochain
    palier Truegold / Tempered Truegold et établit l'ordre de priorité optimal.
    """
    db_map = {str(b.nom).strip(): b for b in batiments_qs}
    tc_obj = db_map.get("Centre-Ville (Town Center)")
    tc_niv = int(tc_obj.niveau_actuel) if tc_obj else 25
    tc_tg = int(tc_obj.niveau_truegold) if tc_obj else 0

    dispo_tg = int(stocks.get("truegold", 0))
    dispo_ttg = int(stocks.get("tempered_tg", 0))

    fiches = []
    roadmap = []

    for meta in CATALOGUE_BATIMENTS:
        nom = meta["nom"]
        obj = db_map.get(nom)
        if not obj:
            continue

        niv = int(obj.niveau_actuel or 1)
        tg = int(obj.niveau_truegold or 0)
        est_phase_tg = niv >= 30

        cout_prochain_tg = 0
        cout_prochain_ttg = 0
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
                        "statut": "▶️ Avant TC suivant"
                        if meta["tier_prio"] == "S"
                        else "⏳ En file",
                    }
                )
        else:
            if tg < 8 and nom in COUTS_TRUEGOLD_TG:
                cout_prochain_tg, cout_prochain_ttg = COUTS_TRUEGOLD_TG[nom][tg + 1]
                prochain_objectif = f"Monter TG {tg} ➡️ TG {tg + 1}"
                couvert = (dispo_tg >= cout_prochain_tg) and (
                    dispo_ttg >= cout_prochain_ttg
                )

                # Ordre Truegold du guide : TC -> Casernes -> Ambassade -> Commandement (Skip Infirmerie)
                if nom != "Infirmerie":
                    prio_tg = meta["rang_num"]
                    if "Joiner" in profil_jeu and nom == "Camp d'Archers":
                        prio_tg = 3
                    cout_str = f"{cout_prochain_tg:,} TG" + (
                        f" + {cout_prochain_ttg} TTG" if cout_prochain_ttg > 0 else ""
                    )
                    roadmap.append(
                        {
                            "rang": prio_tg,
                            "batiment": nom,
                            "tier": meta["tier_prio"],
                            "action": f"Passer TG {tg} ➡️ TG {tg + 1} (5 sous-paliers)",
                            "cout": cout_str,
                            "statut": "✅ Stock TG prêt (Garder KvK/SG)"
                            if couvert
                            else f"⏳ Manque {max(0, cout_prochain_tg - dispo_tg):,} TG",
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
                "est_phase_tg": est_phase_tg,
                "prochain_objectif": prochain_objectif,
                "cout_prochain_tg": cout_prochain_tg,
                "cout_prochain_ttg": cout_prochain_ttg,
                "couvert": couvert,
            }
        )

    if tc_niv < 30:
        roadmap.insert(
            0,
            {
                "rang": 0,
                "batiment": "Centre-Ville (Town Center)",
                "tier": "S",
                "action": f"Priorité #1 : Monter le Centre-Ville Niv. {tc_niv} ➡️ Niv. {tc_niv + 1}",
                "cout": "Ambassade + Bâtiment rotatif requis",
                "statut": "🔥 Ne jamais laisser inactif",
            },
        )

    roadmap.sort(key=lambda x: x["rang"])
    # --- VÉRIFICATION DES PRÉREQUIS TRUEGOLD POUR LE CENTRE-VILLE (TG N -> TG N+1) ---
    tg_par_bat = {f["nom"]: int(f.get("tg", 0)) for f in fiches}
    tc_tg = tg_par_bat.get("Centre-Ville (Town Center)", 0)
    amb_tg = tg_par_bat.get("Ambassade", 0)

    camps_noms = [
        "Camp d'Infanterie",
        "Camp d'Archers",
        "Camp de Cavalerie",
        "Centre de Commandement",
    ]
    max_camp_tg = max((tg_par_bat.get(c, 0) for c in camps_noms), default=0)

    bloqueurs_tg = set()
    if tc_tg >= 1:
        # 1. L'Ambassade doit être au moins au niveau TG actuel du Centre-Ville
        if amb_tg < tc_tg:
            bloqueurs_tg.add("Ambassade")

        # 2. Au moins un Camp / Centre de Commandement doit aussi être au niveau TG actuel du TC
        if max_camp_tg < tc_tg:
            # Choisit le premier camp disponible à monter en priorité
            for c_nom in camps_noms:
                if c_nom in tg_par_bat and tg_par_bat[c_nom] < tc_tg:
                    bloqueurs_tg.add(c_nom)
                    break

    # Marque aussi les bloqueurs sur les cartes de bâtiments
    for f in fiches:
        if f["nom"] in bloqueurs_tg:
            f["est_bloqueur_tc"] = True

    # Réordonne la roadmap : les prérequis TG passent AVANT le Centre-Ville
    if bloqueurs_tg and roadmap:
        prerequis_steps = []
        tc_steps = []
        autres_steps = []

        for step in roadmap:
            nom_s = step.get("batiment", "")
            if nom_s in bloqueurs_tg:
                step["action"] = f"{step['action']} · 🔥 Prérequis TC TG {tc_tg + 1}"
                prerequis_steps.append(step)
            elif nom_s == "Centre-Ville (Town Center)":
                manquants_txt = " + ".join(
                    f"{b} TG {tc_tg}" for b in sorted(bloqueurs_tg)
                )
                step["statut"] = f"🔒 Prérequis : {manquants_txt}"
                tc_steps.append(step)
            else:
                autres_steps.append(step)

        roadmap = prerequis_steps + tc_steps + autres_steps

    plan_pre30 = analyser_chemin_tc_pre30(batiments_qs, profil_jeu=profil_jeu)

    noms_bloqueurs = {b["batiment"] for b in plan_pre30.get("bloqueurs", [])}

    for fiche in fiches:
        nom_b = fiche["nom"]
        tier_guide, conseil_guide = TIERS_BATIMENTS_GUIDE.get(
            nom_b,
            ("B-Tier (Secondaire)", "Monter uniquement si prérequis du Centre-Ville."),
        )
        fiche["tier_guide"] = tier_guide
        fiche["conseil_guide"] = conseil_guide
        fiche["est_bloqueur_tc"] = nom_b in noms_bloqueurs

    return {
        "fiches": fiches,
        "tc_niv": tc_niv,
        "tc_tg": tc_tg,
        "roadmap": roadmap,
        "plan_pre30": plan_pre30,
    }
