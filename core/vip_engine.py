from __future__ import annotations

# XP VIP requise pour passer du niveau N au niveau N+1 (VIP 12 = max)
XP_VIP_POUR_NIVEAU_SUIVANT: dict[int, int] = {
    1: 1_000,
    2: 3_000,
    3: 6_000,
    4: 12_000,
    5: 25_000,
    6: 50_000,
    7: 100_000,
    8: 200_000,
    9: 350_000,
    10: 600_000,
    11: 1_000_000,
    12: 0,
}

PALIERS_VIP: dict[int, dict] = {
    1: {
        "niveau": 1,
        "construction_pct": 0.0,
        "production_pct": 2.0,
        "entrepot": "+100K",
        "files_marche": 0,
        "formations": 0,
        "combat_stats": {},
        "nouveaute": "Prod. Ressources +2% · Entrepôt +100K",
        "coffre_quotidien": [
            {"item": "Manuel Compétence Rare (Bleu)", "qte": 2},
        ],
    },
    2: {
        "niveau": 2,
        "construction_pct": 0.0,
        "production_pct": 4.0,
        "entrepot": "+150K",
        "files_marche": 0,
        "formations": 0,
        "combat_stats": {},
        "nouveaute": "1 Éclat Héros Rare (Bleu) / jour dans le coffre",
        "coffre_quotidien": [
            {"item": "Éclats Héros Rare (Bleu)", "qte": 1},
            {"item": "Manuel Compétence Rare (Bleu)", "qte": 2},
        ],
    },
    3: {
        "niveau": 3,
        "construction_pct": 0.0,
        "production_pct": 6.0,
        "entrepot": "+200K",
        "files_marche": 0,
        "formations": 0,
        "combat_stats": {},
        "nouveaute": "1 Éclat Héros Épique (Violet) / jour dans le coffre",
        "coffre_quotidien": [
            {"item": "Éclats Héros Épique (Violet)", "qte": 1},
            {"item": "Manuel Compétence Rare (Bleu)", "qte": 2},
        ],
    },
    4: {
        "niveau": 4,
        "construction_pct": 10.0,
        "production_pct": 8.0,
        "entrepot": "+300K",
        "files_marche": 0,
        "formations": 0,
        "combat_stats": {},
        "nouveaute": "⚡ Vitesse de Construction +10% + Manuels Violets",
        "coffre_quotidien": [
            {"item": "Éclats Héros Épique (Violet)", "qte": 1},
            {"item": "Manuel Compétence Épique (Violet)", "qte": 2},
        ],
    },
    5: {
        "niveau": 5,
        "construction_pct": 10.0,
        "production_pct": 10.0,
        "entrepot": "+400K",
        "files_marche": 0,
        "formations": 1,
        "combat_stats": {},
        "nouveaute": "📋 +1 Emplacement de Formation",
        "coffre_quotidien": [
            {"item": "Éclats Héros Épique (Violet)", "qte": 1},
            {"item": "Manuel Compétence Épique (Violet)", "qte": 4},
        ],
    },
    6: {
        "niveau": 6,
        "construction_pct": 10.0,
        "production_pct": 12.0,
        "entrepot": "+500K",
        "files_marche": 1,
        "formations": 1,
        "combat_stats": {},
        "nouveaute": "🚩 +1 File de Marche permanente (Palier F2P #1)",
        "coffre_quotidien": [
            {"item": "Éclats Héros Épique (Violet)", "qte": 2},
            {"item": "Manuel Compétence Épique (Violet)", "qte": 4},
        ],
    },
    7: {
        "niveau": 7,
        "construction_pct": 10.0,
        "production_pct": 14.0,
        "entrepot": "+600K",
        "files_marche": 1,
        "formations": 1,
        "combat_stats": {},
        "nouveaute": "👑 1 Éclat Héros Mythique (Or) / jour (Palier F2P #2)",
        "coffre_quotidien": [
            {"item": "Éclats Héros Mythique (Or)", "qte": 1},
            {"item": "Manuel Compétence Épique (Violet)", "qte": 4},
        ],
    },
    8: {
        "niveau": 8,
        "construction_pct": 10.0,
        "production_pct": 16.0,
        "entrepot": "+700K",
        "files_marche": 1,
        "formations": 2,
        "combat_stats": {},
        "nouveaute": "📋 +2 Formations + Manuels Mythiques (Or) / jour",
        "coffre_quotidien": [
            {"item": "Éclats Héros Mythique (Or)", "qte": 1},
            {"item": "Manuel Compétence Mythique (Or)", "qte": 2},
        ],
    },
    9: {
        "niveau": 9,
        "construction_pct": 20.0,
        "production_pct": 18.0,
        "entrepot": "+800K",
        "files_marche": 1,
        "formations": 2,
        "combat_stats": {"Défense": 10.0},
        "nouveaute": "🛡 Défense Escouades +10% · Const. +20% · 2 Éclats Or/jour",
        "coffre_quotidien": [
            {"item": "Éclats Héros Mythique (Or)", "qte": 2},
            {"item": "Manuel Compétence Mythique (Or)", "qte": 2},
        ],
    },
    10: {
        "niveau": 10,
        "construction_pct": 20.0,
        "production_pct": 20.0,
        "entrepot": "+900K",
        "files_marche": 1,
        "formations": 2,
        "combat_stats": {"Attaque": 12.0, "Défense": 12.0},
        "nouveaute": "⚔️ Attaque & Défense +12% + Éclats Or en Boutique VIP",
        "coffre_quotidien": [
            {"item": "Éclats Héros Mythique (Or)", "qte": 2},
            {"item": "Manuel Compétence Mythique (Or)", "qte": 4},
        ],
    },
    11: {
        "niveau": 11,
        "construction_pct": 20.0,
        "production_pct": 22.0,
        "entrepot": "+1M",
        "files_marche": 1,
        "formations": 2,
        "combat_stats": {"Santé": 14.0, "Attaque": 14.0, "Défense": 14.0},
        "nouveaute": "❤️ Santé +14% · 3 Éclats Or/jour + Forgehammers en Boutique",
        "coffre_quotidien": [
            {"item": "Éclats Héros Mythique (Or)", "qte": 3},
            {"item": "Manuel Compétence Mythique (Or)", "qte": 4},
        ],
    },
    12: {
        "niveau": 12,
        "construction_pct": 20.0,
        "production_pct": 24.0,
        "entrepot": "+1.1M",
        "files_marche": 1,
        "formations": 2,
        "combat_stats": {
            "Létalité": 16.0,
            "Santé": 16.0,
            "Attaque": 16.0,
            "Défense": 16.0,
        },
        "nouveaute": "💥 Létalité +16% · 3 Éclats Or + 3 Forgehammers / jour",
        "coffre_quotidien": [
            {"item": "Éclats Héros Mythique (Or)", "qte": 3},
            {"item": "Forgehammers (Marteaux de Forge)", "qte": 3},
            {"item": "Manuel Compétence Mythique (Or)", "qte": 4},
        ],
    },
}

BOUTIQUE_VIP_ARTICLES: list[dict] = [
    {
        "vip_req": 10,
        "item": "Éclats Héros Mythique (Or)",
        "label": "1× Éclat Héros Mythique (Or)",
        "prix_gemmes": 1_500,
        "limite_hebdo": 10,
        "priorite": "S",
        "verdict": "✅ Achat prioritaire (seulement après vos tirages Hero Roulette)",
    },
    {
        "vip_req": 11,
        "item": "Forgehammers (Marteaux de Forge)",
        "label": "1× Forgehammer (Marteau)",
        "prix_gemmes": 600,
        "limite_hebdo": 10,
        "priorite": "A",
        "verdict": "✅ Très rentable en mid/late game pour les pièces Mythiques +10",
    },
    {
        "vip_req": 8,
        "item": "EXP Équipement Héros (100 pts)",
        "label": "100× EXP Équipement Héros",
        "prix_gemmes": 300,
        "limite_hebdo": 10,
        "priorite": "B",
        "verdict": "⚠️ Correct uniquement si vous avez > 50k gemmes en réserve",
    },
    {
        "vip_req": 9,
        "item": "Satin (Matériau Équipement)",
        "label": "100× Satin (Governor Gear)",
        "prix_gemmes": 400,
        "limite_hebdo": 10,
        "priorite": "B",
        "verdict": "⚠️ À prendre uniquement s'il vous manque quelques unités avant KvK J5",
    },
    {
        "vip_req": 1,
        "item": "Bouclier de Paix 8h",
        "label": "1× Bouclier de Paix 8h",
        "prix_gemmes": 2_000,
        "limite_hebdo": 2,
        "priorite": "S",
        "verdict": "🛡️ Indispensable en secours pendant KvK / Castle Battle (préférez la boutique Alliance)",
    },
    {
        "vip_req": 1,
        "item": "Éclats Héros Épique (Violet)",
        "label": "1× Éclat Héros Épique (Violet)",
        "prix_gemmes": 500,
        "limite_hebdo": 10,
        "priorite": "C",
        "verdict": "❌ Éviter en gemmes : gardez vos gemmes pour la Hero Roulette & VIP 7",
    },
    {
        "vip_req": 1,
        "item": "Accélérateurs Universels (min)",
        "qte_lot": 60,
        "label": "Accélérateur 1h (-38%)",
        "prix_gemmes": 500,
        "limite_hebdo": 20,
        "priorite": "C",
        "verdict": "❌ Trop cher en gemmes pour un joueur F2P / Low-Spender",
    },
]


def calculer_xp_quotidienne_vip(jours_consecutifs: int) -> int:
    """Calcule le bonus quotidien gratuit de connexion (200 XP base + 10/j jusqu'au plafond de 500 XP/j)."""
    j = max(1, int(jours_consecutifs or 1))
    return min(500, 200 + (j * 10))


def analyser_progression_vip(
    niveau_vip: int,
    xp_actuelle: int,
    jours_consecutifs: int,
    gemmes_dispo: int,
    coffre_reclame_auj: bool = False,
) -> dict:
    lvl = max(1, min(12, int(niveau_vip or 1)))
    xp_req = XP_VIP_POUR_NIVEAU_SUIVANT.get(lvl, 0)
    xp_cur = max(0, int(xp_actuelle or 0))
    if xp_req > 0:
        xp_cur = min(xp_req, xp_cur)

    xp_manquante = max(0, xp_req - xp_cur) if xp_req > 0 else 0
    xp_par_jour = calculer_xp_quotidienne_vip(jours_consecutifs)
    jours_gratuits = (
        (xp_manquante + xp_par_jour - 1) // xp_par_jour
        if (xp_manquante > 0 and xp_par_jour > 0)
        else 0
    )
    pct_barre = round((xp_cur / xp_req) * 100, 1) if xp_req > 0 else 100.0

    palier_actuel = PALIERS_VIP[lvl]
    palier_suivant = PALIERS_VIP.get(lvl + 1)

    # Conseil stratégique d'investissement Gemmes -> VIP (2 Gemme = 1 XP VIP)
    if lvl < 6:
        conseil_gemmes = (
            "🎯 Priorité Haute : Investissez vos gemmes lors d'un événement de dépense pour atteindre "
            "VIP 6 (+1 File de Marche permanente)."
        )
    elif lvl == 6:
        conseil_gemmes = (
            "👑 Objectif Clé F2P : Atteindre VIP 7 débloque 1 Éclat Héros Mythique (Or) gratuit CHAQUE jour "
            "(365 Éclats Or / an !)."
        )
    elif lvl == 7:
        conseil_gemmes = (
            f"✅ Palier VIP 7 sécurisé ! Vous êtes à {jours_gratuits} jours gratuits du VIP 8 "
            f"({xp_manquante:,} XP). Gardez vos gemmes en priorité pour la Hero Roulette (1 500 💎/tirage)."
        )
    elif lvl < 10:
        conseil_gemmes = (
            "💎 Cap vers VIP 10 : Laissez monter gratuitement via les connexions quotidiennes et "
            "complétez uniquement lors des événements 'Dépense de Gemmes' (Alliance Brawl / KvK)."
        )
    else:
        conseil_gemmes = (
            "🏆 Niveau VIP End-Game atteint : Vos gemmes servent désormais à la Hero Roulette "
            "et aux Éclats Mythiques hebdomadaires de la Boutique VIP."
        )

    articles_boutique = []
    for art in BOUTIQUE_VIP_ARTICLES:
        debloque = lvl >= art["vip_req"]
        articles_boutique.append(
            {
                **art,
                "debloque": debloque,
                "achetables": (gemmes_dispo // art["prix_gemmes"]) if debloque else 0,
            }
        )

    return {
        "niveau_vip": lvl,
        "xp_actuelle": xp_cur,
        "xp_requise": xp_req,
        "xp_manquante": xp_manquante,
        "pct_barre": min(100, int(pct_barre)),
        "pct_exact": pct_barre,
        "jours_consecutifs": jours_consecutifs,
        "xp_par_jour": xp_par_jour,
        "jours_gratuits": jours_gratuits,
        "cout_gemmes_direct": xp_manquante * 2,
        "palier_actuel": palier_actuel,
        "palier_suivant": palier_suivant,
        "tous_paliers": list(PALIERS_VIP.values()),
        "coffre_reclame_auj": coffre_reclame_auj,
        "conseil_gemmes": conseil_gemmes,
        "articles_boutique": articles_boutique,
    }
