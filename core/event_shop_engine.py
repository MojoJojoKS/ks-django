MAPPING_ITEMS_INVENTAIRE = {
    "truegold": "Truegold (Or Pur)",
    "mystery_badge": "Badges Mystère",
    "gem": "Gemmes (Hero Roulette - 1500/tirage)",
    "forgehammers": "Forgehammer (Marteau de Forge)",
    "lucky_hero_gear_chest": "Coffres Équipement Mythique Héros",
    "mythic_general_hero_shard": "Éclats Héros Mythique (Or)",
    "3h_general_speedup": "Accélérateurs Universels (min)",
}


def calculer_bons_commandes(nb_commandes: int, order_rewards: dict) -> int:
    bareme = order_rewards.get("coins", [])
    apres = int(order_rewards.get("then", 5000))
    total = 0
    for i in range(max(0, int(nb_commandes))):
        total += int(bareme[i]) if i < len(bareme) else apres
    return total


def simuler_evenement_boutique(
    config_json: dict, progression_joueur, solde_inventaire_boutique: int = 0
) -> dict:
    meta = config_json.get("_meta", {})
    nb_actions = int(progression_joueur.actions_utilisees)
    nb_commandes = int(progression_joueur.commandes_terminees)

    # 1. Calcul des Bons de boutique gagnés via les commandes
    bons_gagnes = calculer_bons_commandes(
        nb_commandes, config_json.get("orderRewards", {})
    )

    # 2. Paliers de consommation cumulatifs (explorationMilestones)
    paliers_debloques = []
    paliers_a_venir = []
    gains_paliers = {}

    for m in config_json.get("explorationMilestones", []):
        seuil = int(m.get("points", 0))
        est_acquis = nb_actions >= seuil
        items_palier = m.get("reward", {}).get("items", [])

        if est_acquis:
            paliers_debloques.append(m)
            for it in items_palier:
                iid = it.get("itemId")
                if iid:
                    gains_paliers[iid] = gains_paliers.get(iid, 0) + int(
                        it.get("qty", 0)
                    )
        else:
            paliers_a_venir.append(
                {
                    "points": seuil,
                    "manque": seuil - nb_actions,
                    "items": items_palier,
                }
            )

    # 3. Missions gratuites + Packs sélectionnés (avec règle keepByDefault)
    keep_by_default = set(meta.get("keepByDefault") or [])
    exclude_by_default = bool(meta.get("excludePackItemsByDefault", False))
    packs_sel = progression_joueur.packs_selectionnes_json or {}

    cout_total_eur = 0.0
    gains_packs_filtres = {}
    packs_detail = []

    for pk in config_json.get("packs", []):
        pid = pk["id"]
        qte_achetee = int(packs_sel.get(pid, 0))
        cout_total_eur += qte_achetee * float(pk.get("priceEur", 0.0))

        items_bruts = (pk.get("reward") or pk.get("immediate") or {}).get("items", [])
        if qte_achetee > 0:
            for it in items_bruts:
                iid = it.get("itemId")
                if not iid:
                    continue
                if not exclude_by_default or iid in keep_by_default:
                    gains_packs_filtres[iid] = (
                        gains_packs_filtres.get(iid, 0)
                        + int(it.get("qty", 0)) * qte_achetee
                    )

        packs_detail.append(
            {
                **pk,
                "qte_achetee": qte_achetee,
                "max_achats": 1
                if pk.get("once")
                else int(pk.get("perDay", 1)) * int(meta.get("days", 3)),
            }
        )

    return {
        "meta": meta,
        "bons_gagnes_commandes": bons_gagnes,
        "solde_boutique_actuel": solde_inventaire_boutique,
        "paliers_debloques": paliers_debloques,
        "prochain_palier": paliers_a_venir if paliers_a_venir else None,
        "gains_paliers": gains_paliers,
        "gains_packs_filtres": gains_packs_filtres,
        "cout_total_eur": round(cout_total_eur, 2),
        "packs_detail": packs_detail,
    }
