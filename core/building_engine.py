COUTS_TRUEGOLD_TG = {
    "Centre-Ville (Town Center)": {
        1: (660, 0), 2: (790, 0), 3: (1190, 0), 4: (1400, 0),
        5: (1675, 0), 6: (900, 60), 7: (1080, 90), 8: (1080, 120),
    },
    "Ambassade": {
        1: (165, 0), 2: (195, 0), 3: (295, 0), 4: (350, 0),
        5: (415, 0), 6: (225, 13), 7: (270, 19), 8: (270, 30),
    },
    "Centre de Commandement": {
        1: (130, 0), 2: (155, 0), 3: (235, 0), 4: (280, 0),
        5: (335, 0), 6: (180, 12), 7: (216, 18), 8: (216, 24),
    },
    "Infirmerie": {
        1: (130, 0), 2: (155, 0), 3: (235, 0), 4: (280, 0),
        5: (335, 0), 6: (180, 12), 7: (216, 18), 8: (216, 24),
    },
    "Camp d'Infanterie": {
        1: (295, 0), 2: (355, 0), 3: (535, 0), 4: (630, 0),
        5: (750, 0), 6: (405, 25), 7: (486, 37), 8: (486, 54),
    },
    "Camp de Cavalerie": {
        1: (295, 0), 2: (355, 0), 3: (535, 0), 4: (630, 0),
        5: (750, 0), 6: (405, 25), 7: (486, 37), 8: (486, 54),
    },
    "Camp d'Archers": {
        1: (295, 0), 2: (355, 0), 3: (535, 0), 4: (630, 0),
        5: (750, 0), 6: (405, 25), 7: (486, 37), 8: (486, 54),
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


def evaluer_timeline_truegold(age_serveur_jours: int, kid: int = 0) -> dict:
    age = max(0, int(age_serveur_jours))
    etapes = []
    for j in JALONS_TRUEGOLD_SERVEUR:
        actif = age >= j["jour"]
        etapes.append({
            **j,
            "actif": actif,
            "reste": max(0, j["jour"] - age),
        })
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
        est_phase_tg = (niv >= 30)

        cout_prochain_tg = 0
        cout_prochain_ttg = 0
        prochain_objectif = ""
        couvert = True

        if not est_phase_tg:
            prochain_objectif = f"Monter Niv. {niv} ➡️ Niv. {niv + 1}"
            if nom != "Centre-Ville (Town Center)" and niv < tc_niv:
                roadmap.append({
                    "rang": meta["rang_num"],
                    "batiment": nom,
                    "tier": meta["tier_prio"],
                    "action": f"Monter Niv. {niv} ➡️ Niv. {min(tc_niv, niv + 1)} (aligner sur TC {tc_niv})",
                    "cout": "Ressources + Accél. Construction",
                    "statut": "▶️ Avant TC suivant" if meta["tier_prio"] == "S" else "⏳ En file",
                })
        else:
            if tg < 8 and nom in COUTS_TRUEGOLD_TG:
                cout_prochain_tg, cout_prochain_ttg = COUTS_TRUEGOLD_TG[nom][tg + 1]
                prochain_objectif = f"Monter TG {tg} ➡️ TG {tg + 1}"
                couvert = (dispo_tg >= cout_prochain_tg) and (dispo_ttg >= cout_prochain_ttg)

                # Ordre Truegold du guide : TC -> Casernes -> Ambassade -> Commandement (Skip Infirmerie)
                if nom != "Infirmerie":
                    prio_tg = meta["rang_num"]
                    if "Joiner" in profil_jeu and nom == "Camp d'Archers":
                        prio_tg = 3
                    cout_str = f"{cout_prochain_tg:,} TG" + (f" + {cout_prochain_ttg} TTG" if cout_prochain_ttg > 0 else "")
                    roadmap.append({
                        "rang": prio_tg,
                        "batiment": nom,
                        "tier": meta["tier_prio"],
                        "action": f"Passer TG {tg} ➡️ TG {tg + 1} (5 sous-paliers)",
                        "cout": cout_str,
                        "statut": "✅ Stock TG prêt (Garder KvK/SG)" if couvert else f"⏳ Manque {max(0, cout_prochain_tg - dispo_tg):,} TG",
                    })
            elif nom == "Académie":
                prochain_objectif = "Niv. 30 Max (Prêt pour Truegold)"
            else:
                prochain_objectif = "TG 8 Max atteint 🏆"

        fiches.append({
            **meta,
            "id": obj.id,
            "niveau": niv,
            "tg": tg,
            "est_phase_tg": est_phase_tg,
            "prochain_objectif": prochain_objectif,
            "cout_prochain_tg": cout_prochain_tg,
            "cout_prochain_ttg": cout_prochain_ttg,
            "couvert": couvert,
        })

    if tc_niv < 30:
        roadmap.insert(0, {
            "rang": 0,
            "batiment": "Centre-Ville (Town Center)",
            "tier": "S",
            "action": f"Priorité #1 : Monter le Centre-Ville Niv. {tc_niv} ➡️ Niv. {tc_niv + 1}",
            "cout": "Ambassade + Bâtiment rotatif requis",
            "statut": "🔥 Ne jamais laisser inactif",
        })

    roadmap.sort(key=lambda x: x["rang"])

    return {
        "fiches": fiches,
        "tc_niv": tc_niv,
        "tc_tg": tc_tg,
        "roadmap": roadmap,
    }
