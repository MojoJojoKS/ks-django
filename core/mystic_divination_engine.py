from __future__ import annotations

# Règle 3 officielle : Coût de chacune des 10 cartes (Total = 96 jetons)
COUTS_CARTES = (1, 2, 3, 4, 6, 8, 12, 15, 20, 25)

# Règle 4 officielle : Coût du Reset après 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 cartes retournées
COUTS_RESET = (15, 14, 13, 10, 6, 5, 4, 3, 2, 1, 0)

# Paliers de coffres cumulés (20 visible sur la capture + paliers suivants)
PALIERS_MILESTONES_DIVINATION = (20, 40, 70, 110, 160, 220, 300, 400, 500)


# Les 4 choix officiels de Wish Reward (Capture 3)
CATALOGUE_WISH_REWARDS = {
    "truegold": {
        "id": "truegold",
        "nom": "85 × Truegold (Or Pur)",
        "quantite_lot": 85,
        "icone": "🏰",
        "categorie": "Bâtiments TG1–TG8",
        "description": "Meilleur ratio pour franchir les paliers Truegold (TC 30+) et débloquer la War Academy.",
        "valeur_gemmes_equiv": 85 * 150,
    },
    "forgehammers": {
        "id": "forgehammers",
        "nom": "18 × Forgehammers (Marteaux de Forge)",
        "icone": "🔨",
        "categorie": "Équipement Héros",
        "description": "Indispensable pour la Maîtrise (Forge) des équipements mythiques de vos 3 héros principaux.",
        "valeur_gemmes_equiv": 18 * 800,
    },
    "speedups": {
        "id": "speedups",
        "nom": "75h Accélérateurs Universels (75 × 1h)",
        "icone": "⚡",
        "categorie": "Croissance & Prep KvK",
        "description": "Idéal pour valider un gros palier de points lors de la phase de préparation KvK.",
        "valeur_gemmes_equiv": 75 * 180,
    },
    "gems": {
        "id": "gems",
        "nom": "25 000 Gemmes (25 × 1K)",
        "icone": "💎",
        "categorie": "Polyvalent / Roulette",
        "description": "Financement direct de 16+ tirages sur la Hero Roulette (1 500 gemmes/tirage) ou du VIP.",
        "valeur_gemmes_equiv": 25000,
    },
}


def recommander_wish_reward(
    inventaire_dict: dict[str, int],
    besoins_roadmap: dict[str, int],
    objectif_joueur: str = "AUTO",
) -> list[dict]:
    """Classe les 4 Wish Rewards officiels selon l'objectif et les besoins réels du compte."""
    stock_tg = inventaire_dict.get("Truegold (Or Pur)", 0)
    stock_hammers = inventaire_dict.get("Forgehammer (Marteau de Forge)", 0)
    stock_acc = inventaire_dict.get("Accélérateurs Universels (min)", 0)
    stock_gems = inventaire_dict.get("Gemmes (Hero Roulette - 1500/tirage)", 0)

    scores = {
        "forgehammers": 65,
        "truegold": 60,
        "gems": 50,
        "speedups": 45,
    }
    raisons = {
        "truegold": f"Stock : {stock_tg:,} TG (+1 lot = {stock_tg + 85:,} TG)",
        "forgehammers": f"Stock : {stock_hammers:,} marteaux (+1 lot = {stock_hammers + 18:,})",
        "speedups": f"Stock : {stock_acc // 60:,}h (+1 lot = {stock_acc // 60 + 75:,}h)",
        "gems": f"Stock : {stock_gems:,} gemmes (+1 lot = {stock_gems + 25000:,})",
    }

    if besoins_roadmap.get("truegold", 0) > 0 or stock_tg < 300:
        scores["truegold"] += 30
        raisons["truegold"] += " · Goulot actif sur vos bâtiments TG"
    if besoins_roadmap.get("hammers", 0) > stock_hammers:
        manque = besoins_roadmap["hammers"] - stock_hammers
        scores["forgehammers"] += 35
        raisons["forgehammers"] += f" · Manque {manque} marteaux pour votre roadmap"
    if stock_gems < 15000:
        scores["gems"] += 25
        raisons["gems"] += " · Réserve faible pour la prochaine Hero Roulette"

    mapping_obj = {
        "TRUEGOLD": "truegold",
        "GEAR_HEROS": "forgehammers",
        "KVK_SPEEDUPS": "speedups",
        "GEMS": "gems",
    }
    if objectif_joueur in mapping_obj:
        cle = mapping_obj[objectif_joueur]
        scores[cle] += 100
        raisons[cle] = "🎯 Priorité sélectionnée · " + raisons[cle]

    resultats = []
    for key, item in CATALOGUE_WISH_REWARDS.items():
        resultats.append(
            {
                **item,
                "score": scores[key],
                "raison": raisons[key],
            }
        )

    resultats.sort(key=lambda x: x["score"], reverse=True)
    for idx, r in enumerate(resultats):
        r["est_recommande"] = idx == 0
    return resultats


def analyser_plateau_mystic_divination(
    jetons_disponibles: int,
    cartes_retournees: int,
    wish_trouve: bool = False,
    multiplicateur_actif: int = 1,
    cartes_haute_valeur_restantes: int = 1,
    jetons_deja_depenses_event: int = 0,
    objectif_joueur: str = "AUTO",
    inventaire_dict: dict[str, int] | None = None,
    besoins_roadmap: dict[str, int] | None = None,
) -> dict:
    """Analyse mathématique calée sur les coûts exacts (1..25) et resets (15..0) de Mystic Divination."""
    cartes_retournees = max(0, min(10, int(cartes_retournees)))
    jetons_disponibles = max(0, int(jetons_disponibles))
    multiplicateur_actif = max(1, int(multiplicateur_actif))
    cartes_haute_valeur_restantes = max(
        0, min(10 - cartes_retournees, int(cartes_haute_valeur_restantes))
    )

    cartes_restantes = 10 - cartes_retournees
    couts_restants = COUTS_CARTES[cartes_retournees:]
    cout_prochaine_carte = couts_restants if couts_restants else 0
    cout_vider_plateau = sum(couts_restants)
    cout_reset_actuel = 0 if wish_trouve else COUTS_RESET[cartes_retournees]

    # Probabilité pondérée : 1.79% de base en début de plateau, monte vers 100% sur la dernière carte
    if cartes_restantes == 0 or wish_trouve:
        proba_wish_prochaine = 0.0
    elif cartes_restantes == 1:
        proba_wish_prochaine = 100.0
    else:
        proba_wish_prochaine = round(
            min(95.0, 1.79 * (10 / cartes_restantes) ** 1.4), 1
        )

    if wish_trouve:
        decision_code = "RESET_GRATUIT"
        decision_titre = "🎁 RESET GRATUIT IMMÉDIAT"
        decision_badge = "emerald"
        decision_explication = (
            "Wish Reward obtenu ! Règle 4 : le prochain tour est 100 % gratuit dès que le Wish Reward est trouvé. "
            "Ne dépensez plus un seul jeton sur ce plateau."
        )
    elif cartes_retournees == 0:
        if jetons_disponibles < 16:
            decision_code = "ATTENDRE_STOCK"
            decision_titre = "⏳ ÉCONOMISER VOS JETONS (< 16)"
            decision_badge = "amber"
            decision_explication = (
                f"Stock actuel : {jetons_disponibles} jetons. Il faut au minimum 16 jetons pour un cycle de scouting "
                "(1+2+3+4 = 10 jetons pour 4 cartes + 6 jetons de reset)."
            )
        else:
            decision_code = "LANCER_SCOUT"
            decision_titre = "🔍 OUVRIR 4 CARTES (SCOUTING — 10 🎫)"
            decision_badge = "sky"
            decision_explication = (
                "Ouvrez les 4 premières cartes (coût : 1 + 2 + 3 + 4 = 10 jetons). "
                "Cela fait chuter le coût du Reset de 15 à 6 jetons tout en testant les multiplicateurs (×2 / ×3)."
            )
    elif multiplicateur_actif >= 2 and cartes_restantes > 0:
        decision_code = "CONTINUER_MULTI"
        decision_titre = f"🔥 CONTINUER (MULTIPLICATEUR ×{multiplicateur_actif} ACTIF)"
        decision_badge = "emerald"
        decision_explication = (
            f"Règle 5 & 6 : un multiplicateur ×{multiplicateur_actif} est perdu si vous faites un Reset ! "
            f"Ouvrez la carte #{cartes_retournees + 1} ({cout_prochaine_carte} 🎫) pour encaisser un gain multiplié."
        )
    elif cartes_retournees >= 7:
        decision_code = "FINIR_PLATEAU"
        decision_titre = f"🎯 FINIR LE PLATEAU ({cout_vider_plateau} 🎫 RESTANTS)"
        decision_badge = "emerald"
        decision_explication = (
            f"Plus que {cartes_restantes} carte(s) (15, 20 ou 25 jetons) et les pools communs sont déjà vidés : "
            "la probabilité de tirer le Wish Reward ou les gros lots Pool II (Truegold ×15, 1 000 Gemmes) est maximale."
        )
    elif cartes_retournees in (4, 5, 6):
        if cartes_haute_valeur_restantes >= 2:
            decision_code = "CONTINUER_GOLDEN"
            decision_titre = "✨ CONTINUER (PLATEAU DORÉ)"
            decision_badge = "emerald"
            decision_explication = (
                f"Il reste encore {cartes_haute_valeur_restantes} gros lots (Multiplicateur, Truegold ×15, 1 000 Gemmes) en plus du Wish. "
                f"La carte suivante coûte {cout_prochaine_carte} 🎫."
            )
        else:
            decision_code = "RESET_PAYANT"
            decision_titre = f"🔄 RESET LE PLATEAU ({cout_reset_actuel} 🎫)"
            decision_badge = "rose"
            decision_explication = (
                f"Le Wish Reward n'a que 1,79 % de chance de base et les cartes suivantes coûtent cher ({cout_prochaine_carte} à 25 🎫). "
                f"Le Reset ne coûte plus que {cout_reset_actuel} 🎫 : relancez un plateau neuf pour rejouer à 1, 2, 3 et 4 jetons !"
            )
    else:
        decision_code = "CONTINUER_SCOUT"
        decision_titre = (
            f"👉 CONTINUER JUSQU'À LA 4e CARTE ({4 - cartes_retournees} RESTANTE(S))"
        )
        decision_badge = "sky"
        decision_explication = (
            f"Le Reset coûte encore {cout_reset_actuel} 🎫. Ouvrez jusqu'à la 4e carte ({cout_prochaine_carte} 🎫 la suivante) "
            "pour abaisser le coût de Reset à 6 jetons."
        )

    prochain_palier = next(
        (p for p in PALIERS_MILESTONES_DIVINATION if p > jetons_deja_depenses_event),
        200,
    )
    manque_palier = max(0, prochain_palier - jetons_deja_depenses_event)

    recommandations_wish = recommander_wish_reward(
        inventaire_dict=inventaire_dict or {},
        besoins_roadmap=besoins_roadmap or {},
        objectif_joueur=objectif_joueur,
    )

    grille_cartes = []
    for idx, cout in enumerate(COUTS_CARTES, start=1):
        grille_cartes.append(
            {
                "numero": idx,
                "cout": cout,
                "reset_apres": COUTS_RESET[idx],
                "ouverte": idx <= cartes_retournees,
                "est_prochaine": idx == cartes_retournees + 1 and not wish_trouve,
            }
        )

    return {
        "cartes_retournees": cartes_retournees,
        "cartes_restantes": cartes_restantes,
        "cout_prochaine_carte": cout_prochaine_carte,
        "cout_vider_plateau": cout_vider_plateau,
        "cout_reset_actuel": cout_reset_actuel,
        "proba_wish_prochaine": proba_wish_prochaine,
        "decision_code": decision_code,
        "decision_titre": decision_titre,
        "decision_badge": decision_badge,
        "decision_explication": decision_explication,
        "prochain_palier": prochain_palier,
        "manque_palier": manque_palier,
        "recommandations_wish": recommandations_wish,
        "grille_cartes": grille_cartes,
    }
