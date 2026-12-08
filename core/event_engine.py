from datetime import date, datetime, timedelta, timezone

# ==============================================================================
# SUPER-CYCLE DE 28 JOURS (4 SEMAINES) — GUIDE KINGSHOT MASTERY
# ==============================================================================
SUPERCYCLE_4_SEMAINES = (
    {
        "semaine": 1,
        "code": "BRAWL",
        "nom": "Semaine Brawl (Swordland Showdown)",
        "badge": "⚔️ PvP & Événements",
        "description": "Focus sur Swordland Showdown (Dimanche, 1h), Eternity's Reach (toutes les 2 semaines) et Armament Competition.",
        "consigne_stock": "Économisez vos accélérations, éclats et matériaux de héros pour la semaine suivante (Strongest Governor).",
    },
    {
        "semaine": 2,
        "code": "SG",
        "nom": "Semaine Strongest Governor (7 jours)",
        "badge": "🏆 Dépense Ciblée",
        "description": "Événement mensuel sur 7 jours. Dépensez vos stocks uniquement le jour correspondant à la catégorie.",
        "consigne_stock": "Vérifiez le thème du jour avant d'ouvrir vos coffres ou d'utiliser vos accélérations.",
    },
    {
        "semaine": 3,
        "code": "MOBILIZATION",
        "nom": "Semaine Alliance Mobilization",
        "badge": "🤝 Coopération Alliance",
        "description": "Quêtes d'alliance en équipe et préparation intermédiaire (Bear Trap & Alliance Championship).",
        "consigne_stock": "Prenez les quêtes de récolte, d'aide et d'endurance. Gardez vos gros stocks pour le KvK Prep.",
    },
    {
        "semaine": 4,
        "code": "KVK",
        "nom": "Semaine KvK Prep & Castle Battle",
        "badge": "👑 Enjeu Maximal",
        "description": "5 jours de préparation KvK suivis de la bataille du Château le week-end.",
        "consigne_stock": "Libérez tous vos stocks (Truegold, Forgehammers, Wild Marks, Emblèmes & Manuscrits d'Experts) les jours dédiés !",
    },
)

STAGES_STRONGEST_GOVERNOR = {
    1: {
        "nom": "Jour 1 — City Construction",
        "materiaux": "Bâtiments, Truegold, Recherches & Accélérations associées",
    },
    2: {
        "nom": "Jour 2 — Hero Development",
        "materiaux": "Éclats de Héros, Roulette, Widgets & Hero Gear (Forgehammers)",
    },
    3: {
        "nom": "Jour 3 — Basic Skill Up",
        "materiaux": "Manuels de compétences Héros & Nourriture / Marques Familiers",
    },
    4: {
        "nom": "Jour 4 — Combat Training",
        "materiaux": "Entraînement & Promotion de troupes (Accélérations d'entraînement)",
    },
    5: {
        "nom": "Jour 5 — Basic Skill Up (2)",
        "materiaux": "Second créneau Compétences Héros & Développement Familiers",
    },
    6: {
        "nom": "Jour 6 — Combat Training (2)",
        "materiaux": "Second créneau Entraînement & Promotion de troupes",
    },
    7: {
        "nom": "Jour 7 — Hero Development & Récolte",
        "materiaux": "Éclats Héros, Équipement & Récolte de ressources",
    },
}

ROUTINE_QUOTIDIENNE_OFFICIELLE = (
    {
        "prio": 1,
        "tache": "Récompenses quotidiennes & VIP",
        "duree": "1 min",
        "gain": "Gemmes & ressources gratuites",
    },
    {
        "prio": 2,
        "tache": "5 combats d'Arène",
        "duree": "5 min",
        "gain": "Gemmes quotidiennes & jetons boutique",
    },
    {
        "prio": 3,
        "tache": "5 essais Mystic Trial (Salle du jour)",
        "duree": "3 min",
        "gain": "Trial Crystals (TG Dust & Mithril)",
    },
    {
        "prio": 4,
        "tache": "Bear Hunt (tous les 2 jours)",
        "duree": "30 min",
        "gain": "Forgehammers & matériaux d'équipement",
    },
    {
        "prio": 5,
        "tache": "Missions Intel",
        "duree": "2 min",
        "gain": "Flèches de chasse (Bear Hunt) & EXP",
    },
    {
        "prio": 6,
        "tache": "Boutique d'Alliance & File de recherche",
        "duree": "2 min",
        "gain": "Ne jamais laisser la file vide",
    },
)


def calculer_etat_supercycle(
    date_ref_sg: date = date(2026, 7, 27), date_cible: date | None = None
) -> dict:
    """
    Calcule la semaine actuelle dans le super-cycle de 28 jours et le jour de la semaine UTC.
    Par défaut calé sur la date vérifiée du Strongest Governor (2026-07-27 = Semaine 2).
    """
    if date_cible is None:
        date_cible = datetime.now(timezone.utc).date()

    jours_diff = (date_cible - date_ref_sg).days
    # L'ancrage 2026-07-27 correspond à l'index 1 (Semaine 2 : Strongest Governor)
    index_jour_cycle = (jours_diff + 7) % 28
    semaine_idx = index_jour_cycle // 7
    jour_dans_semaine = (index_jour_cycle % 7) + 1

    semaine_info = SUPERCYCLE_4_SEMAINES[semaine_idx]
    stage_sg = (
        STAGES_STRONGEST_GOVERNOR.get(jour_dans_semaine)
        if semaine_info["code"] == "SG"
        else None
    )

    return {
        "date_utc": date_cible,
        "jour_cycle": index_jour_cycle + 1,
        "jour_semaine": jour_dans_semaine,
        "semaine_info": semaine_info,
        "stage_sg": stage_sg,
        "toutes_semaines": SUPERCYCLE_4_SEMAINES,
    }


def calculer_cycle_depuis_age_serveur(
    age_serveur: int,
    decalage_jours: int = 0,
    date_cible: date | None = None,
) -> dict:
    """
    Calcule la semaine active dans le super-cycle de 28 jours à partir de l'âge du serveur (en jours).
    Conserve exactement le même format de sortie que calculer_etat_supercycle pour le template.
    """
    if date_cible is None:
        date_cible = datetime.now(timezone.utc).date()

    # Position dans le cycle de 28 jours (1 à 28)
    index_jour_cycle = (max(1, int(age_serveur)) - 1 + int(decalage_jours)) % 28
    semaine_idx = index_jour_cycle // 7
    jour_dans_semaine = (index_jour_cycle % 7) + 1

    # Calcul des dates exactes de début et fin des 4 semaines du cycle courant
    lundi_courant = date_cible - timedelta(days=date_cible.weekday())
    debut_cycle_actuel = lundi_courant - timedelta(days=semaine_idx * 7)

    semaines_detail = []
    for idx, sem in enumerate(SUPERCYCLE_4_SEMAINES):
        d_debut = debut_cycle_actuel + timedelta(days=idx * 7)
        d_fin = d_debut + timedelta(days=6)
        nom_sem = sem["nom"]
        if sem["code"] == "SG" and age_serveur < 120:
            nom_sem = "Semaine Hall of Governors (7 jours)"

        semaines_detail.append(
            {
                **sem,
                "nom": nom_sem,
                "active": (idx == semaine_idx),
                "date_debut": d_debut,
                "date_fin": d_fin,
            }
        )

    semaine_info = semaines_detail[semaine_idx]
    stage_sg = (
        STAGES_STRONGEST_GOVERNOR.get(jour_dans_semaine)
        if semaine_info["code"] == "SG"
        else None
    )

    return {
        "date_utc": date_cible,
        "age_serveur": int(age_serveur),
        "jour_cycle": index_jour_cycle + 1,
        "jour_semaine": jour_dans_semaine,
        "semaine_info": semaine_info,
        "stage_sg": stage_sg,
        "toutes_semaines": semaines_detail,
    }


CATALOGUE_TYPES_OBJECTIFS = {
    "Accélérateurs (Tous types)": {"item_sac": "Accélérateurs Universels (min)"},
    "Accélérateurs Construction": {"item_sac": "Accélérateurs Construction (min)"},
    "Accélérateurs Recherche": {"item_sac": "Accélérateurs Recherche (min)"},
    "Accélérateurs Entraînement": {"item_sac": "Accélérateurs Entraînement (min)"},
    "Truegold (Or Pur)": {"item_sac": "Truegold (Or Pur)"},
    "Matériaux Équipement (Satin/Fils)": {"item_sac": "Satin (Matériau Équipement)"},
    "Visions d'Artisan (Artisan's Vision)": {
        "item_sac": "Visions d'Artisan (Artisan's Vision)"
    },
    "Guides / Plans de Charme": {"item_sac": "Charm Guide (Guide de Charme)"},
    "Forgehammers (Marteaux)": {"item_sac": "Forgehammer (Marteau de Forge)"},
    "Mithril (Ascension Red Gear)": {"item_sac": "Mithril (Ascension Red Gear)"},
    "Éclats Héros Mythique (Or)": {"item_sac": "Éclats Héros Mythique (Or)"},
    "Éclats Héros Épique (Violet)": {"item_sac": "Éclats Héros Épique (Violet)"},
    "Hero Roulette (Tirages)": {"item_sac": "Gemmes (Hero Roulette - 1500/tirage)"},
    "Nourriture de Familier (Pet Food)": {
        "item_sac": "Nourriture de Familier (Pet Food)"
    },
    "Manuels / Potions / Médaillons Pet": {
        "item_sac": "Manuels de Croissance Pet (Growth Manual)"
    },
    "Manuscrits d'Expert (Manuscripts)": {
        "item_sac": "Manuscrits d'Expert (Manuscripts)"
    },
    "EXP Compétence Expert": {"item_sac": "EXP Compétence Expert"},
    "Emblèmes d'Affinité Expert": {"item_sac": "Emblèmes d'Affinité Expert"},
    "Entraîner des Troupes": {"item_sac": None},
    "Augmenter sa Puissance": {"item_sac": None},
    "Dépenser des Gemmes": {"item_sac": "Gemmes (Hero Roulette - 1500/tirage)"},
    "Dépenser de l'Endurance": {"item_sac": None},
    "Chasse aux Bêtes Sauvages": {"item_sac": None},
    "Ralliements Terreurs": {"item_sac": None},
    "Autre": {"item_sac": None},
}

VALEUR_GEMMES_UNITAIRE = {
    "Visions d'Artisan (Artisan's Vision)": 150,
    "Fils Dorés (Gilded Threads)": 30,
    "Satin (Matériau Équipement)": 0.3,
    "Charm Guide (Guide de Charme)": 40,
    "Charm Design (Plan de Charme)": 40,
    "Charm Secret (Joyau de Charme)": 300,
    "Forgehammer (Marteau de Forge)": 120,
    "Mithril (Ascension Red Gear)": 600,
    "Coffres Équipement Mythique Héros": 3000,
    "Éclats Héros Mythique (Or)": 300,
    "Éclats Héros Épique (Violet)": 60,
    "Truegold (Or Pur)": 80,
    "Manuels de Croissance Pet (Growth Manual)": 25,
    "Potions Nutritives Pet (Nutrient Potion)": 100,
    "Médaillons de Promotion Pet (Promotion Medallion)": 400,
    "Nourriture de Familier (Pet Food)": 0.2,
    "Manuscrits d'Expert (Manuscripts)": 15,
    "Emblèmes d'Affinité Expert": 200,
    "Accélérateurs Universels (min)": 2,
}


def analyser_synergies_dynamiques(objectifs_actifs, inventaire_dict):
    par_type = {}
    for obj in objectifs_actifs:
        t = obj["type_objectif"]
        if not t or t == "Autre":
            continue
        par_type.setdefault(t, []).append(obj)

    resultats = []
    for t_obj, items in par_type.items():
        sources_uniques = list(dict.fromkeys(it["source"] for it in items))
        deb_inter = max(it["debut"] for it in items)
        fin_inter = min(it["fin"] for it in items)
        if deb_inter <= fin_inter:
            fenetre_str = (
                f"Le {deb_inter.strftime('%d/%m/%Y')}"
                if deb_inter == fin_inter
                else f"Du {deb_inter.strftime('%d/%m')} au {fin_inter.strftime('%d/%m')}"
            )
            chevauchement_ok = True
        else:
            fenetre_str = f"Dès le {min(it['debut'] for it in items).strftime('%d/%m')}"
            chevauchement_ok = False

        max_requis = max(it["valeur_num"] for it in items)
        item_sac = CATALOGUE_TYPES_OBJECTIFS.get(t_obj, {}).get("item_sac")
        if item_sac:
            stock_dispo = int(inventaire_dict.get(item_sac, 0))
            couverture = (
                f"✅ Prêt ({stock_dispo:,} / {max_requis:,})"
                if (max_requis > 0 and stock_dispo >= max_requis)
                else (
                    f"⚠️ Manque {max_requis - stock_dispo:,} (Sac : {stock_dispo:,})"
                    if max_requis > 0
                    else f"En sac : {stock_dispo:,}"
                )
            )
        else:
            couverture = "Action en jeu"

        resultats.append(
            {
                "type_objectif": t_obj,
                "multiplicateur": len(sources_uniques),
                "chevauchement": chevauchement_ok,
                "fenetre_optimale": fenetre_str,
                "sources": sources_uniques,
                "max_requis": max_requis,
                "couverture_sac": couverture,
            }
        )
    resultats.sort(
        key=lambda r: (r["multiplicateur"], r["chevauchement"], r["max_requis"]),
        reverse=True,
    )
    return resultats


def evaluer_boutique_evenement(
    articles_list, solde_monnaie, objectifs_actifs, inventaire_dict
):
    types_demandes = {obj["type_objectif"] for obj in objectifs_actifs}
    ressource_vers_type = {
        m["item_sac"]: t
        for t, m in CATALOGUE_TYPES_OBJECTIFS.items()
        if m.get("item_sac")
    }
    analyses = []
    for art in articles_list:
        res_nom = art.get("ressource_liee", "")
        qte_lot = int(art.get("quantite_par_achat", 1))
        cout = max(1, int(art.get("cout_monnaie", 100)))
        restant = int(art.get("restant_achetable", 0))
        val_lot = VALEUR_GEMMES_UNITAIRE.get(res_nom, 10) * qte_lot
        ratio = round(val_lot / cout, 2)
        sert_obj = ressource_vers_type.get(res_nom) in types_demandes
        interet = (
            "🔥 Prioritaire (Objectif actif)"
            if sert_obj
            else ("⭐ Haute Valeur Endgame" if ratio >= 15 else "✅ Standard")
        )
        analyses.append(
            {
                "id": art["id"],
                "nom_article": art["nom_article"],
                "cout_monnaie": cout,
                "restant": restant,
                "achetable_maintenant": min(restant, solde_monnaie // cout),
                "valeur_gemmes": int(val_lot),
                "roi_ratio": ratio,
                "interet": interet,
            }
        )
    analyses.sort(
        key=lambda x: (x["interet"].startswith("🔥"), x["roi_ratio"]), reverse=True
    )
    return analyses


def parser_json_evenement_boutique(data_json):
    meta = data_json.get("_meta", {})
    nom_ev = meta.get("event", "Événement Boutique").replace("_", " ")
    duree = int(meta.get("days", 7))
    starts_at = str(meta.get("startsAt", ""))[:10]
    exclure_defaut = bool(meta.get("excludePackItemsByDefault", True))

    packs_parses = []
    for p in data_json.get("packs", []):
        nom_fr = p.get("name", {}).get("FR") or p.get("name", {}).get("EN") or p["id"]
        note_fr = (
            p.get("note", {}).get("FR", "") if isinstance(p.get("note"), dict) else ""
        )
        bloc_items = (
            p.get("reward", {}).get("items")
            or p.get("immediate", {}).get("items")
            or []
        )
        nom_jeton, qte_jeton, items_dict = "", 0, {}
        for it in bloc_items:
            if "label" in it and "itemId" not in it:
                nom_jeton = it["label"].get("FR") or it["label"].get("EN") or "Jeton"
                qte_jeton += int(it.get("qty", 0))
            elif "itemId" in it:
                items_dict[it["itemId"]] = items_dict.get(it["itemId"], 0) + int(
                    it.get("qty", 0)
                )
        packs_parses.append(
            {
                "slug_pack": p["id"],
                "nom": nom_fr,
                "prix_eur": float(p.get("priceEur", 0.0)),
                "achat_par_jour": int(p.get("perDay", 1)),
                "dernier_jour_achat": int(p.get("lastDay", duree)),
                "achat_unique": bool(p.get("once", False)),
                "pack_requis_slug": p.get("requires", ""),
                "nom_jeton_intermediaire": nom_jeton,
                "qte_jeton_intermediaire": qte_jeton,
                "contenu_items_json": items_dict,
                "exclure_items_du_roi": exclure_defaut,
                "note": note_fr,
            }
        )
    return {
        "nom": nom_ev,
        "date_debut": starts_at,
        "duree_jours": duree,
        "packs": packs_parses,
    }
