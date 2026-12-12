import random

PROBA_COFFRES = {
    "Splendid": 0.085,
    "Exquisite": 0.240,
    "Regular": 0.675,
}

TABLES_BUTIN = {
    "Splendid": [
        ("Pearl of Enigma", 100, 0.020),
        ("Pearl of Enigma", 50, 0.060),
        ("Pearl of Enigma", 20, 0.420),
        ("Treasure Hunt Chest", 10, 0.090),
        ("Mythic General Hero Shard", 5, 0.010),
        ("Mythic General Hero Shard", 3, 0.050),
        ("Mythic General Hero Shard", 1, 0.150),
        ("Lucky Hero Gear Chest", 1, 0.080),
        ("Truegold", 100, 0.005),
        ("Truegold", 20, 0.035),
        ("Truegold", 10, 0.080),
    ],
    "Exquisite": [
        ("Pearl of Enigma", 100, 0.005),
        ("Pearl of Enigma", 20, 0.060),
        ("Pearl of Enigma", 6, 0.420),
        ("Treasure Hunt Chest", 3, 0.090),
        ("Mythic General Hero Shard", 3, 0.010),
        ("Mythic General Hero Shard", 2, 0.050),
        ("Mythic General Hero Shard", 1, 0.160),
        ("Lucky Hero Gear Chest", 1, 0.080),
        ("Truegold", 50, 0.005),
        ("Truegold", 10, 0.040),
        ("Truegold", 5, 0.080),
    ],
    "Regular": [
        ("Pearl of Enigma", 100, 0.003),
        ("Pearl of Enigma", 6, 0.107),
        ("Pearl of Enigma", 2, 0.405),
        ("Treasure Hunt Chest", 1, 0.100),
        ("Mythic General Hero Shard", 3, 0.010),
        ("Mythic General Hero Shard", 2, 0.040),
        ("Mythic General Hero Shard", 1, 0.130),
        ("Lucky Hero Gear Chest", 1, 0.080),
        ("Truegold", 20, 0.005),
        ("Truegold", 5, 0.040),
        ("Truegold", 2, 0.080),
    ],
}

PALIERS_POINTS = {
    10: ("Truegold", 10),
    20: ("Pearl of Enigma", 30),
    30: ("Tome / Manuel", 10),
    50: ("Treasure Hunt Chest", 30),
    100: ("Éclats Héros S3", 20),
}

QUETES_DAILY_DRILL = [
    {"id": "login", "nom": "Daily Login", "points": 200, "cles_f2p": 30},
    {"id": "intel", "nom": "Finish 5 Intel Mission(s)", "points": 100, "cles_f2p": 0},
    {"id": "speedup", "nom": "Use 1,000m of Any Speedup", "points": 100, "cles_f2p": 30},
    {"id": "beasts", "nom": "Defeat 10 Beasts", "points": 100, "cles_f2p": 30},
    {"id": "recruit", "nom": "Use Epic Recruitment 2 time(s)", "points": 100, "cles_f2p": 30},
    {"id": "troops", "nom": "Raise 30,000 Power (training/promoting)", "points": 100, "cles_f2p": 0},
]

PALIERS_HARBOR_DRILL = {
    200: (60, 120),
    1000: (60, 60),
    2000: (60, 60),
    3000: (60, 60),
    4000: (0, 60),
}

CATALOGUE_EMPORIUM = [
    {"id": "city_skin", "nom": "Skin de Ville Permanent (Bonus Stats)", "cout_perles": 1500, "limite": 1, "cle_inv": None, "qte_inv": 1, "priorite": "⭐⭐⭐ Collection / Stats"},
    {"id": "march_skin", "nom": "Skin de Marche Permanent", "cout_perles": 800, "limite": 1, "cle_inv": None, "qte_inv": 1, "priorite": "⭐⭐ Collection / Vitesse"},
    {"id": "truegold_10", "nom": "Truegold x10", "cout_perles": 100, "limite": 20, "cle_inv": "Truegold (Or Pur)", "qte_inv": 10, "priorite": "⭐⭐⭐ Priorité absolue (TC / Bâtiments)"},
    {"id": "essence_stone", "nom": "Visions d'Artisan / Essence Stone x5", "cout_perles": 150, "limite": 15, "cle_inv": "Visions d'Artisan (Artisan's Vision)", "qte_inv": 5, "priorite": "⭐⭐⭐ Priorité absolue (Gov Gear)"},
    {"id": "forgehammer", "nom": "Forgehammer (Marteau de Forge) x10", "cout_perles": 120, "limite": 15, "cle_inv": "Forgehammer (Marteau de Forge)", "qte_inv": 10, "priorite": "⭐⭐⭐ Très haute (Hero Gear)"},
    {"id": "widget_chest", "nom": "Coffre Widget Arme Exclusive x1", "cout_perles": 100, "limite": 10, "cle_inv": "Coffres Widgets Arme Exclusive", "qte_inv": 1, "priorite": "⭐⭐ Haute (Armes Exclusives)"},
    {"id": "mythic_shard", "nom": "Éclat Héros Mythique (Or) x1", "cout_perles": 50, "limite": 20, "cle_inv": "Éclats Héros Mythique (Or)", "qte_inv": 1, "priorite": "⭐⭐ Haute"},
    {"id": "design_plan", "nom": "Plan de Charme (Charm Design) x5", "cout_perles": 80, "limite": 15, "cle_inv": "Charm Design (Plan de Charme)", "qte_inv": 5, "priorite": "⭐ Moyenne"},
    {"id": "speedup_8h", "nom": "Accélérateur Universel 8h x1", "cout_perles": 40, "limite": 30, "cle_inv": "Accélérateurs Universels (min)", "qte_inv": 480, "priorite": "Faible (Sauf urgence KvK)"},
]

PACKS_BUCCANEER = [
    {"id": "pack_5", "nom": "Pack Découverte (5,99 €)", "prix_eur": 5.99, "cles": 300, "perles_directes": 0, "limite": 5},
    {"id": "pack_10", "nom": "Pack Marin (11,99 €)", "prix_eur": 11.99, "cles": 650, "perles_directes": 0, "limite": 5},
    {"id": "pack_20", "nom": "Pack Capitaine (23,99 €)", "prix_eur": 23.99, "cles": 1400, "perles_directes": 0, "limite": 5},
    {"id": "pack_50", "nom": "Pack Amiral (59,99 €)", "prix_eur": 59.99, "cles": 3600, "perles_directes": 0, "limite": 5},
    {"id": "pack_100", "nom": "Pack Souverain (119,99 €)", "prix_eur": 119.99, "cles": 7500, "perles_directes": 0, "limite": 10},
]


def _tirer_grille_9_coffres() -> list[str]:
    return random.choices(list(PROBA_COFFRES.keys()), weights=list(PROBA_COFFRES.values()), k=9)


def _ouvrir_coffre(rarete: str) -> tuple[str, int]:
    table = TABLES_BUTIN[rarete]
    poids = [item[2] for item in table]
    objet, qte, _ = random.choices(table, weights=poids, k=1)[0]
    return objet, qte


def simuler_buccaneer_exact(
    nb_cles: int,
    refreshs_gratuits: int = 9,
    points_depart: int = 0,
    cout_ouverture: int = 60,
    cout_refresh_payant: int = 100,
    strategie: str = "smart_hybrid",
) -> dict:
    cles = nb_cles
    free_ref = refreshs_gratuits
    points = points_depart

    gains = {
        "Pearl of Enigma": 0,
        "Truegold": 0,
        "Mythic General Hero Shard": 0,
        "Lucky Hero Gear Chest": 0,
        "Treasure Hunt Chest": 0,
        "Tome / Manuel": 0,
        "Éclats Héros S3": 0,
    }
    coffres_ouverts = 0
    refreshs_payes = 0
    grille = _tirer_grille_9_coffres()

    while cles >= cout_ouverture:
        if strategie == "full_clear":
            cibles = list(range(len(grille)))
        elif strategie == "splendid_only":
            cibles = [i for i, r in enumerate(grille) if r == "Splendid"]
        elif strategie == "splendid_et_exquisite":
            cibles = [i for i, r in enumerate(grille) if r in ("Splendid", "Exquisite")]
        else:
            if free_ref > 0:
                cibles = [i for i, r in enumerate(grille) if r == "Splendid"]
            elif len(grille) == 1:
                cibles = [0]
            else:
                cibles = [i for i, r in enumerate(grille) if r in ("Splendid", "Exquisite")]

        if not cibles:
            if free_ref > 0:
                free_ref -= 1
                grille = _tirer_grille_9_coffres()
                continue
            if cles >= (cout_refresh_payant + cout_ouverture):
                cles -= cout_refresh_payant
                refreshs_payes += 1
                grille = _tirer_grille_9_coffres()
                continue
            cibles = [0]

        ordre_priorite = {"Splendid": 0, "Exquisite": 1, "Regular": 2}
        cibles.sort(key=lambda idx: ordre_priorite[grille[idx]])
        rarete_ouverte = grille.pop(cibles[0])

        cles -= cout_ouverture
        coffres_ouverts += 1
        points += 1

        objet, qte = _ouvrir_coffre(rarete_ouverte)
        gains[objet] += qte

        if points in PALIERS_POINTS:
            obj_palier, qte_palier = PALIERS_POINTS[points]
            gains[obj_palier] += qte_palier

        if len(grille) == 0:
            grille = _tirer_grille_9_coffres()

    return {
        "perles": gains["Pearl of Enigma"],
        "points_finaux": points,
        "truegold": gains["Truegold"],
        "eclats_mythiques": gains["Mythic General Hero Shard"],
        "eclats_s3": gains["Éclats Héros S3"],
        "coffres_ouverts": coffres_ouverts,
        "refreshs_payes": refreshs_payes,
        "perles_par_100": (gains["Pearl of Enigma"] / nb_cles * 100) if nb_cles > 0 else 0.0,
    }


def comparer_strategies_buccaneer(
    nb_cles: int,
    refreshs_gratuits: int = 9,
    points_depart: int = 0,
    cout_ouverture: int = 60,
    cout_refresh_payant: int = 100,
    nb_simulations: int = 800,
) -> list[dict]:
    strategies = [
        ("🧠 Hybride Intelligent (Gratuits: Doré | Payants: Doré+Violet + 9e coffre)", "smart_hybrid"),
        ("💎 Dorés + Violets uniquement (Refresh à 100 clés si 100% Bleus)", "splendid_et_exquisite"),
        ("👑 Sniper Splendid (Dorés uniquement + Refresh à 100 clés)", "splendid_only"),
        ("🧹 Nettoyage Complet (Ouvrir les 9 coffres = Refresh gratuit)", "full_clear"),
    ]

    lignes = []
    for label, code in strategies:
        runs = [
            simuler_buccaneer_exact(
                nb_cles=nb_cles,
                refreshs_gratuits=refreshs_gratuits,
                points_depart=points_depart,
                cout_ouverture=cout_ouverture,
                cout_refresh_payant=cout_refresh_payant,
                strategie=code,
            )
            for _ in range(nb_simulations)
        ]
        n = max(1, len(runs))
        lignes.append(
            {
                "code": code,
                "strategie": label,
                "perles_moyennes": round(sum(r["perles"] for r in runs) / n, 1),
                "perles_par_100": round(sum(r["perles_par_100"] for r in runs) / n, 1),
                "points_atteints": round(sum(r["points_finaux"] for r in runs) / n, 1),
                "truegold_moy": round(sum(r["truegold"] for r in runs) / n, 1),
                "eclats_s3_moy": round(sum(r["eclats_s3"] for r in runs) / n, 1),
                "eclats_mythiques_moy": round(sum(r["eclats_mythiques"] for r in runs) / n, 1),
                "coffres_ouverts": round(sum(r["coffres_ouverts"] for r in runs) / n, 1),
                "refreshs_payes": round(sum(r["refreshs_payes"] for r in runs) / n, 1),
            }
        )

    lignes.sort(key=lambda x: x["perles_moyennes"], reverse=True)
    return lignes


def conseiller_grille_actuelle(
    nb_splendid: int,
    nb_exquisite: int,
    nb_regular: int,
    cles_dispo: int,
    refreshs_gratuits: int,
    points_actuels: int,
    cout_ouverture: int = 60,
    cout_refresh: int = 100,
) -> dict:
    coffres_fermes = nb_splendid + nb_exquisite + nb_regular
    if coffres_fermes == 0:
        return {
            "action": "🔄 Grille vide",
            "detail": "Tous les coffres sont ouverts : le jeu va actualiser gratuitement une nouvelle grille.",
            "cout_cles_etape": 0,
            "badge_cls": "blue",
        }

    if nb_splendid > 0:
        return {
            "action": f"👑 Ouvrir les {nb_splendid} Splendid Chest(s) (Dorés)",
            "detail": f"Espérance moyenne de 13,40 Perles par coffre + {nb_splendid} Treasure Point(s). Ne rafraîchissez jamais tant qu'il reste un coffre doré fermé.",
            "cout_cles_etape": nb_splendid * cout_ouverture,
            "badge_cls": "gold",
        }

    if refreshs_gratuits > 0:
        return {
            "action": "🆓 Utiliser un Refresh Gratuit maintenant",
            "detail": f"Plus aucun coffre doré sur cette grille et il vous reste {refreshs_gratuits} refresh(s) gratuit(s). Actualisez pour chercher un Splendid Chest (55,1 % de chance).",
            "cout_cles_etape": 0,
            "badge_cls": "green",
        }

    if coffres_fermes == 1:
        type_dernier = "Exquisite" if nb_exquisite == 1 else "Regular"
        return {
            "action": f"🎁 Ouvrir le dernier coffre ({type_dernier}) pour le Refresh Gratuit",
            "detail": f"Ouvrir ce 9e coffre coûte {cout_ouverture} clés mais déclenche un refresh gratuit (40 clés d'économie vs refresh payant à {cout_refresh} clés) + 1 pt.",
            "cout_cles_etape": cout_ouverture,
            "badge_cls": "green",
        }

    prochains_paliers = [p for p in sorted(PALIERS_POINTS.keys()) if p > points_actuels]
    if prochains_paliers:
        prochain = prochains_paliers[0]
        ecart_pts = prochain - points_actuels
        obj_p, qte_p = PALIERS_POINTS[prochain]
        if ecart_pts == 1 and nb_exquisite > 0 and cles_dispo >= cout_ouverture:
            return {
                "action": f"🎯 Ouvrir 1 Exquisite Chest pour débloquer le palier {prochain} pts",
                "detail": f"Vous êtes à 1 point de la récompense garantie ({qte_p} {obj_p}).",
                "cout_cles_etape": cout_ouverture,
                "badge_cls": "violet",
            }

    if nb_exquisite > 0:
        return {
            "action": f"💎 Ouvrir les {nb_exquisite} Exquisite Chest(s) (Violets)",
            "detail": f"Sans refresh gratuit, rafraîchir coûte {cout_refresh} clés sans point. Ouvrir les coffres violets (4,22 Perles/coffre + {nb_exquisite} pt) est plus rentable.",
            "cout_cles_etape": nb_exquisite * cout_ouverture,
            "badge_cls": "violet",
        }

    if cles_dispo >= (cout_refresh + cout_ouverture):
        return {
            "action": f"💸 Payer un Refresh ({cout_refresh} clés)",
            "detail": f"Il ne reste que {nb_regular} Regular Chest(s) (1,75 perle/coffre). Dépenser {cout_refresh} clés pour 9 nouveaux coffres offre une meilleure espérance.",
            "cout_cles_etape": cout_refresh,
            "badge_cls": "orange",
        }

    return {
        "action": "📦 Ouvrir un Regular Chest avec vos dernières clés",
        "detail": "Vous n'avez plus assez de clés pour rafraîchir et ouvrir ensuite.",
        "cout_cles_etape": cout_ouverture,
        "badge_cls": "blue",
    }


def calculer_cles_harbor_drill(
    points_actuels_drill: int,
    quetes_du_jour_restantes: list[str],
    jours_suivants: int,
    quetes_quotidiennes_habituelles: list[str],
    harbor_tome_actif: bool = False,
) -> dict:
    mult = 2 if harbor_tome_actif else 1

    pts_auj = sum(q["points"] for q in QUETES_DAILY_DRILL if q["id"] in quetes_du_jour_restantes)
    cles_auj = sum(q["cles_f2p"] * mult for q in QUETES_DAILY_DRILL if q["id"] in quetes_du_jour_restantes)

    pts_par_jour = sum(q["points"] for q in QUETES_DAILY_DRILL if q["id"] in quetes_quotidiennes_habituelles)
    cles_par_jour = sum(q["cles_f2p"] * mult for q in QUETES_DAILY_DRILL if q["id"] in quetes_quotidiennes_habituelles)

    pts_futurs = pts_auj + (pts_par_jour * max(0, jours_suivants))
    cles_daily_total = cles_auj + (cles_par_jour * max(0, jours_suivants))
    points_finaux = points_actuels_drill + pts_futurs

    cles_paliers = 0
    paliers_franchis = []
    for seuil, (c_f2p, c_tome) in sorted(PALIERS_HARBOR_DRILL.items()):
        if points_actuels_drill < seuil <= points_finaux:
            gain_p = c_f2p + (c_tome if harbor_tome_actif else 0)
            cles_paliers += gain_p
            if gain_p > 0:
                paliers_franchis.append(f"{seuil} pts (+{gain_p} clés)")

    return {
        "points_actuels": points_actuels_drill,
        "points_finaux": points_finaux,
        "cles_daily": cles_daily_total,
        "cles_paliers": cles_paliers,
        "total_cles_drill": cles_daily_total + cles_paliers,
        "paliers_franchis": paliers_franchis,
    }


def calculer_panier_emporium(perles_disponibles: float, panier_souhaite: dict[str, int]) -> dict:
    cout_total = 0
    lignes = []
    cat_map = {it["id"]: it for it in CATALOGUE_EMPORIUM}

    for item_id, qte in panier_souhaite.items():
        if qte <= 0 or item_id not in cat_map:
            continue
        art = cat_map[item_id]
        st = art["cout_perles"] * qte
        cout_total += st
        lignes.append(
            {
                "id": item_id,
                "nom": art["nom"],
                "qte": qte,
                "cout_unit": art["cout_perles"],
                "cout_total": st,
                "cle_inv": art["cle_inv"],
                "qte_inv": art["qte_inv"] * qte,
                "priorite": art["priorite"],
            }
        )

    solde = round(perles_disponibles - cout_total, 1)
    return {
        "cout_total": cout_total,
        "solde": solde,
        "realisable": solde >= 0,
        "lignes": lignes,
    }
