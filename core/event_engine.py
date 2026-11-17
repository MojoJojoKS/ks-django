CATALOGUE_TYPES_OBJECTIFS = {
    "Accélérateurs (Tous types)": {"item_sac": "Accélérateurs Universels (min)"},
    "Accélérateurs Construction": {"item_sac": "Accélérateurs Construction (min)"},
    "Accélérateurs Recherche": {"item_sac": "Accélérateurs Recherche (min)"},
    "Accélérateurs Entraînement": {"item_sac": "Accélérateurs Entraînement (min)"},
    "Truegold (Or Pur)": {"item_sac": "Truegold (Or Pur)"},
    "Matériaux Équipement (Satin/Fils)": {"item_sac": "Satin (Matériau Équipement)"},
    "Visions d'Artisan (Artisan's Vision)": {"item_sac": "Visions d'Artisan (Artisan's Vision)"},
    "Guides / Plans de Charme": {"item_sac": "Charm Guide (Guide de Charme)"},
    "Forgehammers (Marteaux)": {"item_sac": "Forgehammer (Marteau de Forge)"},
    "Mithril (Ascension Red Gear)": {"item_sac": "Mithril (Ascension Red Gear)"},
    "Éclats Héros Mythique (Or)": {"item_sac": "Éclats Héros Mythique (Or)"},
    "Éclats Héros Épique (Violet)": {"item_sac": "Éclats Héros Épique (Violet)"},
    "Hero Roulette (Tirages)": {"item_sac": "Gemmes (Hero Roulette - 1500/tirage)"},
    "Nourriture de Familier (Pet Food)": {"item_sac": "Nourriture de Familier (Pet Food)"},
    "Manuels / Potions / Médaillons Pet": {"item_sac": "Manuels de Croissance Pet (Growth Manual)"},
    "Manuscrits d'Expert (Manuscripts)": {"item_sac": "Manuscrits d'Expert (Manuscripts)"},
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
                else (f"⚠️ Manque {max_requis - stock_dispo:,} (Sac : {stock_dispo:,})" if max_requis > 0 else f"En sac : {stock_dispo:,}")
            )
        else:
            couverture = "Action en jeu"

        resultats.append({
            "type_objectif": t_obj,
            "multiplicateur": len(sources_uniques),
            "chevauchement": chevauchement_ok,
            "fenetre_optimale": fenetre_str,
            "sources": sources_uniques,
            "max_requis": max_requis,
            "couverture_sac": couverture,
        })
    resultats.sort(key=lambda r: (r["multiplicateur"], r["chevauchement"], r["max_requis"]), reverse=True)
    return resultats


def evaluer_boutique_evenement(articles_list, solde_monnaie, objectifs_actifs, inventaire_dict):
    types_demandes = {obj["type_objectif"] for obj in objectifs_actifs}
    ressource_vers_type = {m["item_sac"]: t for t, m in CATALOGUE_TYPES_OBJECTIFS.items() if m.get("item_sac")}
    analyses = []
    for art in articles_list:
        res_nom = art.get("ressource_liee", "")
        qte_lot = int(art.get("quantite_par_achat", 1))
        cout = max(1, int(art.get("cout_monnaie", 100)))
        restant = int(art.get("restant_achetable", 0))
        val_lot = VALEUR_GEMMES_UNITAIRE.get(res_nom, 10) * qte_lot
        ratio = round(val_lot / cout, 2)
        sert_obj = ressource_vers_type.get(res_nom) in types_demandes
        interet = "🔥 Prioritaire (Objectif actif)" if sert_obj else ("⭐ Haute Valeur Endgame" if ratio >= 15 else "✅ Standard")
        analyses.append({
            "id": art["id"],
            "nom_article": art["nom_article"],
            "cout_monnaie": cout,
            "restant": restant,
            "achetable_maintenant": min(restant, solde_monnaie // cout),
            "valeur_gemmes": int(val_lot),
            "roi_ratio": ratio,
            "interet": interet,
        })
    analyses.sort(key=lambda x: (x["interet"].startswith("🔥"), x["roi_ratio"]), reverse=True)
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
        note_fr = p.get("note", {}).get("FR", "") if isinstance(p.get("note"), dict) else ""
        bloc_items = p.get("reward", {}).get("items") or p.get("immediate", {}).get("items") or []
        nom_jeton, qte_jeton, items_dict = "", 0, {}
        for it in bloc_items:
            if "label" in it and "itemId" not in it:
                nom_jeton = it["label"].get("FR") or it["label"].get("EN") or "Jeton"
                qte_jeton += int(it.get("qty", 0))
            elif "itemId" in it:
                items_dict[it["itemId"]] = items_dict.get(it["itemId"], 0) + int(it.get("qty", 0))
        packs_parses.append({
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
        })
    return {"nom": nom_ev, "date_debut": starts_at, "duree_jours": duree, "packs": packs_parses}