import json
import os

CATALOGUE_14_PETS = (
    # --- GÉNÉRATION 1 (Jour 55 · TC 18) ---
    {
        "id": "gray_wolf",
        "nom_fr": "Loup Gris (Gray Wolf)",
        "gen": 1,
        "jour_unlock": 55,
        "niv_max": 50,
        "skill_nom": "Aide à la Construction",
        "skill_effet": "+5% à +15% Vitesse de construction (5 min · CD 23h)",
        "verdict": "Utilitaire précoce · Stop Niv. 15–20",
        "gatekeeper_pour": None,
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "4,69%", "mythic": "6,70%", "legendary": "8,70%"},
    },
    {
        "id": "lynx",
        "nom_fr": "Lynx",
        "gen": 1,
        "jour_unlock": 55,
        "niv_max": 60,
        "skill_nom": "Étreinte Réconfortante",
        "skill_effet": "+35 à +60 Endurance Gouverneur (CD 23h)",
        "verdict": "Endurance gratuite quotidienne · Stop Niv. 15–20",
        "gatekeeper_pour": None,
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "9,39%", "mythic": "13,41%", "legendary": "17,40%"},
    },
    {
        "id": "bison",
        "nom_fr": "Bison",
        "gen": 1,
        "jour_unlock": 55,
        "niv_max": 60,
        "skill_nom": "Poigne du Titan",
        "skill_effet": "Termine instantanément une tuile de récolte (CD 35h→15h)",
        "verdict": "Optionnel si compte ferme · Stop Niv. 15–20",
        "gatekeeper_pour": None,
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "9,39%", "mythic": "13,41%", "legendary": "17,40%"},
    },
    # --- GÉNÉRATION 2 (Jour 72) ---
    {
        "id": "cheetah",
        "nom_fr": "Guépard (Cheetah)",
        "gen": 2,
        "jour_unlock": 72,
        "niv_max": 70,
        "skill_nom": "Maîtrise du Pistage",
        "skill_effet": "Trouve 200 à 500 Nourritures de Familier (CD 23h)",
        "verdict": "Usine à nourriture avant le Lion (Niv. 25–30)",
        "gatekeeper_pour": None,
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "14,08%", "mythic": "20,11%", "legendary": "26,00%"},
    },
    {
        "id": "moose",
        "nom_fr": "Élan (Moose)",
        "gen": 2,
        "jour_unlock": 72,
        "niv_max": 70,
        "skill_nom": "Regard Terrifiant",
        "skill_effet": "-1,5% à -5% PV ennemis (2h)",
        "verdict": "GATEKEEPER OBLIGATOIRE : Niv. 15 requis pour le Lion",
        "gatekeeper_pour": ("lion", 15, "Lion (Gen 3)"),
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "14,08%", "mythic": "20,11%", "legendary": "26,00%"},
    },
    # --- GÉNÉRATION 3 (Jour 113) ---
    {
        "id": "lion",
        "nom_fr": "Lion",
        "gen": 3,
        "jour_unlock": 113,
        "niv_max": 80,
        "skill_nom": "Don du Roi",
        "skill_effet": "Drop quotidien : Truegold, Forgehammers, Charmes/Visions (CD 51h→23h)",
        "verdict": "PRIORITÉ #1 ABSOLUE (F2P & Spenders)",
        "gatekeeper_pour": None,
        "prerequis_pet": ("moose", 15, "Élan Niv. 15"),
        "caps_raffinage": {"epic": "20,34%", "mythic": "29,05%", "legendary": "38,00%"},
    },
    {
        "id": "grizzly_bear",
        "nom_fr": "Ours Grizzly (Grizzly Bear)",
        "gen": 3,
        "jour_unlock": 113,
        "niv_max": 80,
        "skill_nom": "Le Hurleur",
        "skill_effet": "+15% à +30% Vitesse marche & -1,5% à -5% Létalité ennemie (2h)",
        "verdict": "Mobilité & débuff polyvalent",
        "gatekeeper_pour": None,
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "20,34%", "mythic": "29,05%", "legendary": "38,00%"},
    },
    # --- GÉNÉRATION 4 (Jour 197) ---
    {
        "id": "giant_rhino",
        "nom_fr": "Rhinocéros Géant (Giant Rhino)",
        "gen": 4,
        "jour_unlock": 197,
        "niv_max": 100,
        "skill_nom": "Charge Sauvage",
        "skill_effet": "+2,5% à +10% Attaque d'escouade (2h)",
        "verdict": "GATEKEEPER OBLIGATOIRE : Niv. 30 requis pour Mighty Bison",
        "gatekeeper_pour": ("mighty_bison", 30, "Mighty Bison (Gen 4)"),
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "31,28%", "mythic": "44,69%", "legendary": "58,00%"},
    },
    {
        "id": "mighty_bison",
        "nom_fr": "Bison Puissant (Mighty Bison)",
        "gen": 4,
        "jour_unlock": 197,
        "niv_max": 100,
        "skill_nom": "Rugissement Intrépide",
        "skill_effet": "+1 500 à +15 000 Capacité de marche (2h)",
        "verdict": "PRIORITÉ COMBAT #1 (Lead & Joiner)",
        "gatekeeper_pour": None,
        "prerequis_pet": ("giant_rhino", 30, "Rhinocéros Géant Niv. 30"),
        "caps_raffinage": {"epic": "31,28%", "mythic": "44,69%", "legendary": "58,00%"},
    },
    # --- GÉNÉRATION 5 (Jour 281) ---
    {
        "id": "great_moose",
        "nom_fr": "Grand Élan (Great Moose)",
        "gen": 5,
        "jour_unlock": 281,
        "niv_max": 100,
        "skill_nom": "Impact de Ramure",
        "skill_effet": "+60 000 à +150 000 Capacité de Rallye (2h)",
        "verdict": "Réservé aux Rally Leads",
        "gatekeeper_pour": None,
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "34,41%", "mythic": "49,16%", "legendary": "63,90%"},
    },
    {
        "id": "alpha_black_panther",
        "nom_fr": "Panthère Noire Alpha",
        "gen": 5,
        "jour_unlock": 281,
        "niv_max": 100,
        "skill_nom": "Morsure Mortelle",
        "skill_effet": "+2,5% à +10% Létalité d'escouade (2h)",
        "verdict": "Buff offensif universel & raffinage haut palier",
        "gatekeeper_pour": None,
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "34,41%", "mythic": "49,16%", "legendary": "63,90%"},
    },
    # --- GÉNÉRATION 6 (Jour 365) ---
    {
        "id": "regal_white_lion",
        "nom_fr": "Lion Blanc Royal",
        "gen": 6,
        "jour_unlock": 365,
        "niv_max": 100,
        "skill_nom": "Puissance Territoriale",
        "skill_effet": "+2,5% à +10% Défense d'escouade (2h)",
        "verdict": "Défense & Garnison",
        "gatekeeper_pour": None,
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "40,67%", "mythic": "58,10%", "legendary": "75,50%"},
    },
    {
        "id": "ironclad_war_elephant",
        "nom_fr": "Éléphant de Guerre Cuirassé",
        "gen": 6,
        "jour_unlock": 365,
        "niv_max": 100,
        "skill_nom": "Garde de l'Éléphant",
        "skill_effet": "+2,5% à +10% PV d'escouade (2h)",
        "verdict": "Survivabilité brute",
        "gatekeeper_pour": None,
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "40,67%", "mythic": "58,10%", "legendary": "75,50%"},
    },
    # --- GÉNÉRATION 7 (Jour 449) ---
    {
        "id": "ironclad_war_bear",
        "nom_fr": "Ours de Guerre Cuirassé",
        "gen": 7,
        "jour_unlock": 449,
        "niv_max": 100,
        "skill_nom": "Rage d'Ursa",
        "skill_effet": "-2,5% à -10% Défense ennemie (2h)",
        "verdict": "Plafond offensif endgame",
        "gatekeeper_pour": None,
        "prerequis_pet": None,
        "caps_raffinage": {"epic": "40,67%", "mythic": "58,10%", "legendary": "75,50%"},
    },
)

STRATEGIES_PETS = (
    "🌱 F2P / Économie Composée (Gatekeepers → Lion → Mighty Bison)",
    "⚔️ Rally Lead (Rhino 30 → Mighty Bison → Great Moose / Panther)",
)

PALIERS_RAFFINAGE_PAR_NIVEAU = (
    (10, "Common"),
    (20, "Uncommon"),
    (30, "Rare"),
    (40, "Epic"),
    (50, "Mythic / Legendary"),
)

COUTS_AVANCEMENT_PAR_PALIER = {
    10: {"manuals": 10, "potions": 0, "medallions": 0},
    20: {"manuals": 20, "potions": 0, "medallions": 0},
    30: {"manuals": 30, "potions": 10, "medallions": 0},
    40: {"manuals": 40, "potions": 20, "medallions": 0},
    50: {"manuals": 50, "potions": 30, "medallions": 10},
    60: {"manuals": 60, "potions": 40, "medallions": 20},
    70: {"manuals": 70, "potions": 50, "medallions": 30},
    80: {"manuals": 80, "potions": 60, "medallions": 40},
    90: {"manuals": 90, "potions": 70, "medallions": 50},
    100: {"manuals": 100, "potions": 80, "medallions": 60},
}

STATS_RAFFINAGE_META = (
    ("inf_hp", "🛡️ PV Infanterie", "Infanterie", "PV"),
    ("inf_leth", "⚔️ Létalité Infanterie", "Infanterie", "Létalité"),
    ("cav_hp", "🛡️ PV Cavalerie", "Cavalerie", "PV"),
    ("cav_leth", "⚔️ Létalité Cavalerie", "Cavalerie", "Létalité"),
    ("arc_hp", "🛡️ PV Archers", "Archers", "PV"),
    ("arc_leth", "⚔️ Létalité Archers", "Archers", "Létalité"),
)

from core.kvk_engine import OLANDER_ORATION_PALIERS

def analyser_timing_kvk_pets(
    bilan_pets: dict,
    stocks: dict[str, int],
    jours_avant_kvk_j3: int = 12,
    olander_oration_lvl: int = 0,
) -> dict:
    """
    Sépare les dépenses Familiers entre :
    - 'hors_kvk_immediat' : Nourriture de familier (Pet Food, 0 pt KvK) & montées de niveau jusqu'au cap actuel
    - 'reserve_kvk_j3'    : Avancements de palier (Manuals, Potions, Medallions) & Advanced Marks (15 000 pts)
    et calcule le score KvK Jour 3 sécurisé en sac.
    """
    oration = OLANDER_ORATION_PALIERS.get(
        max(0, min(10, int(olander_oration_lvl))), OLANDER_ORATION_PALIERS[0]
    )
    mult_olander = 1.0 + (oration["bonus_pct"] / 100.0)

    hors_kvk_immediat = []
    reserve_kvk_j3 = []

    food_dispo = int(stocks.get("food", 0))
    manuals_dispo = int(stocks.get("manuals", 0))
    potions_dispo = int(stocks.get("potions", 0))
    medallions_dispo = int(stocks.get("medallions", 0))
    adv_marks_dispo = int(stocks.get("adv_marks", 0))

    # 1. Actions Hors-KvK : Familiers débloqués qui ne sont pas encore au plafond de leur palier (ex: Niv. 14/20)
    for c in bilan_pets.get("cartes", []):
        if not c.get("debloque"):
            continue
        niv = int(c.get("niveau", 1))
        niv_max = int(c.get("niv_max", 100))
        plafond_palier = ((niv // 10) + 1) * 10
        if niv < min(niv_max, plafond_palier) and food_dispo > 0:
            hors_kvk_immediat.append(
                {
                    "pet": c["nom_fr"],
                    "action": f"Monter Niv. {niv} ➡️ Niv. {min(niv_max, plafond_palier)} (Pet Food)",
                    "conseil": "✅ Dépenser Pet Food maintenant (0 pt en KvK)",
                }
            )

    # 2. Réserves KvK Jour 3 (Barèmes officiels KvK J3)
    pts_adv_marks = adv_marks_dispo * 15_000
    if adv_marks_dispo > 0:
        reserve_kvk_j3.append(
            {
                "ressource": f"🎲 {adv_marks_dispo:,} Advanced Taming Marks",
                "detail": "Raffinage Familiers au Jour 3 (15 000 pts / marque)",
                "pts": int(round(pts_adv_marks * mult_olander)),
            }
        )

    pts_avancement_stock = (
        (manuals_dispo * 4_000)
        + (potions_dispo * 20_000)
        + (medallions_dispo * 50_000)
    )
    if pts_avancement_stock > 0:
        reserve_kvk_j3.append(
            {
                "ressource": f"📜 {manuals_dispo} Manuals · {potions_dispo} Potions · {medallions_dispo} Medallions",
                "detail": "Avancements de palier (+10 niveaux) au Jour 3",
                "pts": int(round(pts_avancement_stock * mult_olander)),
            }
        )

    total_pts_j3 = sum(x["pts"] for x in reserve_kvk_j3)

    return {
        "jours_avant_kvk_j3": jours_avant_kvk_j3,
        "hors_kvk_immediat": hors_kvk_immediat[:6],
        "reserve_kvk_j3": reserve_kvk_j3,
        "total_pts_kvk_j3": total_pts_j3,
        "olander_bonus_pct": oration["bonus_pct"],
    }

def charger_referentiel_pets(chemin_json: str) -> list[dict]:
    if not os.path.exists(chemin_json):
        return []
    with open(chemin_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("pets", []) if isinstance(data, dict) else data


def _qualite_raffinage_max(niveau: int) -> str:
    if niveau < 10:
        return "Verrouillé (Niv. 10 requis)"
    qual = "Common"
    for niv_req, label in PALIERS_RAFFINAGE_PAR_NIVEAU:
        if niveau >= niv_req:
            qual = label
    return qual


def _materiaux_avancement(palier_niveau: int) -> str:
    c = COUTS_AVANCEMENT_PAR_PALIER.get(
        palier_niveau, {"manuals": 10, "potions": 0, "medallions": 0}
    )
    parts = [f"{c['manuals']} Manuals"]
    if c["potions"] > 0:
        parts.append(f"{c['potions']} Potions")
    if c["medallions"] > 0:
        parts.append(f"{c['medallions']} Medallions")
    return " + ".join(parts)


def _conseil_marques_raffinage(niveau: int, gen: int) -> dict:
    """Retourne la stratégie optimale de Taming Marks selon le niveau et la génération du familier."""
    if niveau < 10:
        return {
            "marque": "Aucune",
            "conseil": "Montez au Niv. 10 pour débloquer les 6 emplacements de raffinage.",
            "badge": "Verrouillé",
        }
    if gen <= 2:
        return {
            "marque": "Common Marks uniquement (max Uncommon)",
            "conseil": "Gen 1–2 : ne dépensez pas d'Advanced Marks ici (plafonds 3× à 5× plus faibles qu'en Gen 3–4).",
            "badge": "Économiser pour Gen 3+",
        }
    if niveau < 30:
        return {
            "marque": "Common Marks (Common → Rare)",
            "conseil": "Utilisez vos Common Marks le jour Pets (KvK / SG / Brawl) ; gardez les Advanced Marks.",
            "badge": "Common Marks",
        }
    if niveau < 50:
        return {
            "marque": "Advanced Marks (Rare → Epic)",
            "conseil": "Montez au Niv. 50 pour débloquer le plafond Mythic avant de forcer les rolls.",
            "badge": "Advanced Marks (Epic)",
        }
    return {
        "marque": "Advanced Marks (Epic → Mythic)",
        "conseil": "Plafond Mythic débloqué ! Acceptez tout roll qui verrouille un palier Mythic (même si puissance nette -).",
        "badge": "Objectif Mythic",
    }


def evaluer_timeline_pets_serveur(age_serveur_jours: int, kid: int = 0) -> dict:
    """Calcule la génération de familiers débloquée sur le royaume et la prochaine vague."""
    age = max(0, int(age_serveur_jours))
    cage_ouverte = age >= 55

    vagues_jours = [
        (55, "Gen 1 (Loup Gris, Lynx, Bison)"),
        (72, "Gen 2 (Guépard, Élan)"),
        (113, "Gen 3 (Lion, Ours Grizzly)"),
        (197, "Gen 4 (Rhinocéros Géant, Bison Puissant)"),
        (281, "Gen 5 (Grand Élan, Panthère Noire Alpha)"),
        (365, "Gen 6 (Lion Blanc Royal, Éléphant Cuirassé)"),
        (449, "Gen 7 (Ours de Guerre Cuirassé)"),
    ]

    prochaine_vague = None
    for j_req, label in vagues_jours:
        if age < j_req:
            prochaine_vague = {"jour": j_req, "label": label, "reste": j_req - age}
            break

    return {
        "kid": kid,
        "age_serveur": age,
        "cage_ouverte": cage_ouverte,
        "jours_avant_cage": max(0, 55 - age),
        "prochaine_vague": prochaine_vague,
    }


def construire_tableau_bord_pets(
    pets_qs,
    stocks: dict[str, int],
    age_serveur: int = 1,
    strategie: str = STRATEGIES_PETS[0],
    masquer_futurs: bool = False,
    compte_ferme: bool = False,
    jours_avant_kvk_j3: int = 12,
    olander_oration_lvl: int = 0,
) -> dict:
    """
    Prépare les cartes des 14 Familiers, vérifie les Gatekeepers (Élan 15 / Rhino 30),
    calcule les paliers d'avancement (coûts exacts Manuals/Potions/Medallions) et le raffinage.
    """
    db_map = {str(p.pet_id).lower(): p for p in pets_qs}
    niveaux_map = {
        pid: (int(obj.niveau_actuel) if obj.debloque else 0)
        for pid, obj in db_map.items()
    }

    cartes = []
    alertes_gatekeepers = []

    for meta in CATALOGUE_14_PETS:
        pid = meta["id"]
        obj = db_map.get(pid)
        debloque_serveur = int(age_serveur) >= meta["jour_unlock"]

        if masquer_futurs and not debloque_serveur:
            continue

        capture = bool(obj.debloque) if obj else False
        niv = max(1, int(obj.niveau_actuel)) if (obj and capture) else 0
        palier_av = int(obj.palier_avancement) if (obj and capture) else 0

        # Ajustement du verdict si le joueur utilise un compte ferme
        verdict_affiche = meta["verdict"]
        if compte_ferme and pid == "bison":
            verdict_affiche = "Priorité basse (Compte ferme actif) — Gardez la nourriture pour Lynx / Lion"
        elif compte_ferme and pid == "gray_wolf":
            verdict_affiche = "Utilitaire secondaire (Compte ferme) — Stop Niv. 15"

        # Vérification des prérequis Gatekeeper (Élan 15 pour Lion, Rhino 30 pour Mighty Bison)
        prerequis_ok = True
        prerequis_msg = None
        if meta["prerequis_pet"]:
            req_id, req_niv, req_label = meta["prerequis_pet"]
            niv_act_req = niveaux_map.get(req_id, 0)
            if niv_act_req < req_niv:
                prerequis_ok = False
                prerequis_msg = f"Requiert {req_label} (actuel : Niv. {niv_act_req})"
                if debloque_serveur and not capture:
                    alertes_gatekeepers.append(
                        f"{meta['nom_fr']} bloqué : montez d'abord {req_label} !"
                    )

        # Paliers d'avancement tous les 10 niveaux (10, 20, 30, ... niv_max)
        paliers_10 = []
        prochain_palier = None
        for p_lvl in range(10, meta["niv_max"] + 1, 10):
            atteint = capture and (niv >= p_lvl)
            cout_p = COUTS_AVANCEMENT_PAR_PALIER.get(
                p_lvl, {"manuals": 10, "potions": 0, "medallions": 0}
            )
            faisable_mat = (
                stocks.get("manuals", 0) >= cout_p["manuals"]
                and stocks.get("potions", 0) >= cout_p["potions"]
                and stocks.get("medallions", 0) >= cout_p["medallions"]
            )
            paliers_10.append(
                {
                    "level": p_lvl,
                    "skill_lvl": (p_lvl // 10) + 1,
                    "atteint": atteint,
                    "materiaux": _materiaux_avancement(p_lvl),
                    "couts": cout_p,
                    "faisable_mat": faisable_mat,
                }
            )
            if not atteint and prochain_palier is None:
                prochain_palier = {
                    "level": p_lvl,
                    "food_estimee": max(0, (p_lvl - niv)) * 1200,
                    "materiaux": _materiaux_avancement(p_lvl),
                    "faisable_mat": faisable_mat,
                }

        raffinage_guide = (
            _conseil_marques_raffinage(niv, meta["gen"]) if capture else None
        )
        # À ajouter dans la boucle for meta in CATALOGUE_14_PETS: (quand capture est True)

        raff_dict = (obj.raffinage_json or {}) if obj else {}
        raffinage_detail = (
            analyser_raffinage_pet(meta, niv, raff_dict) if capture else None
        )
        # Ajoutez "raffinage_detail": raffinage_detail dans cartes.append({...})

        cartes.append(
            {
                **meta,
                "verdict": verdict_affiche,
                "db_id": obj.id if obj else None,
                "debloque_serveur": debloque_serveur,
                "jours_restants_serveur": max(
                    0, meta["jour_unlock"] - int(age_serveur)
                ),
                "capture": capture,
                "niveau": niv,
                "palier_avancement": palier_av,
                "skill_niveau": min(meta["niv_max"] // 10, (niv // 10) + 1)
                if capture
                else 0,
                "qualite_raffinage_max": _qualite_raffinage_max(niv)
                if capture
                else "Non capturé",
                "raffinage_guide": raffinage_guide,
                "prerequis_ok": prerequis_ok,
                "prerequis_msg": prerequis_msg,
                "paliers_10": paliers_10,
                "prochain_palier": prochain_palier,
                "raffinage_detail": raffinage_detail,
            }
        )

    # Calcul de l'ordre d'investissement recommandé (Quick Decision Flowchart)
    roadmap = []
    age_int = int(age_serveur)

    if age_int < 55:
        roadmap.append(
            {
                "priorite": 1,
                "pet": "Coffre à Familiers verrouillé (Jour 55 + TC 18)",
                "action": f"Économisez tous vos packs de nourriture et marques (ouverture dans {55 - age_int} j)",
                "raison": "Préparez l'événement unique Beast Whisperer de la semaine d'ouverture",
                "timing": "Épargne stricte",
            }
        )
    elif age_int < 72:
        roadmap.append(
            {
                "priorite": 1,
                "pet": "Beast Whisperer & Gen 1 (Loup Gris / Lynx)",
                "action": "Poussez Loup Gris (Niv. 30–35 pour l'event unique) et Lynx Niv. 15–20",
                "raison": "Utilisez uniquement les Common Marks sur le Loup ; gardez les Advanced Marks pour KvK",
                "timing": "Semaine d'ouverture",
            }
        )
    elif age_int < 113:
        roadmap.append(
            {
                "priorite": 1,
                "pet": "Élan (Moose · Gatekeeper Gen 2)",
                "action": f"Monter l'Élan de Niv. {niveaux_map.get('moose', 0)} ➡️ Niv. 15 obligatoire",
                "raison": "Sans Élan Niv. 15, le Lion restera verrouillé au Jour 113",
                "timing": "Priorité absolue avant J113",
            }
        )
        roadmap.append(
            {
                "priorite": 2,
                "pet": "Guépard (Cheetah · Gen 2)",
                "action": f"Monter le Guépard vers Niv. 25–30 (actuel : Niv. {niveaux_map.get('cheetah', 0)}), puis épargner",
                "raison": "Génère ~250–300 Nourritures/jour en attendant le Lion",
                "timing": "Stop dès que le stock Lion est prêt",
            }
        )

    if age_int >= 113 and niveaux_map.get("moose", 0) < 15:
        roadmap.append(
            {
                "priorite": 1,
                "pet": "Élan (Moose · Gatekeeper)",
                "action": f"Monter l'Élan de Niv. {niveaux_map.get('moose', 0)} ➡️ Niv. 15 immédiatement",
                "raison": "Débloque la capture du Lion (disponible sur votre serveur)",
                "timing": "Immédiat",
            }
        )
    if age_int >= 113 and niveaux_map.get("moose", 0) >= 15:
        roadmap.append(
            {
                "priorite": len(roadmap) + 1,
                "pet": "Lion (Gen 3 — Priorité #1)",
                "action": f"Investir toute la nourriture & les Promotion Medallions sur le Lion (actuel Niv. {niveaux_map.get('lion', 0)})",
                "raison": "Réduit le cooldown de 51h → 23h (~4h/palier) pour maximiser les drops de Truegold, Hammers & Visions",
                "timing": "Avancer sans attendre si KvK est dans +3 jours",
            }
        )

    if age_int >= 197 and niveaux_map.get("giant_rhino", 0) < 30:
        roadmap.append(
            {
                "priorite": len(roadmap) + 1,
                "pet": "Rhinocéros Géant (Gatekeeper Gen 4)",
                "action": f"Monter le Rhinocéros de Niv. {niveaux_map.get('giant_rhino', 0)} ➡️ Niv. 30",
                "raison": "Prérequis obligatoire pour débloquer le Bison Puissant (+15 000 marche)",
                "timing": "Dès que le Lion est lancé",
            }
        )
    if age_int >= 197 and niveaux_map.get("giant_rhino", 0) >= 30:
        roadmap.append(
            {
                "priorite": len(roadmap) + 1,
                "pet": "Bison Puissant (Mighty Bison · Gen 4)",
                "action": f"Monter le Bison Puissant (actuel Niv. {niveaux_map.get('mighty_bison', 0)})",
                "raison": "+1 500 à +15 000 Capacité de marche (actif en Lead ET en Joiner Bear/Castle)",
                "timing": "Avancements & Advanced Marks le jour Pets KvK",
            }
        )

    timing_kvk_pets = analyser_timing_kvk_pets(
        bilan_pets={"cartes": cartes, "alertes_gatekeepers": alertes_gatekeepers},
        stocks=stocks,
        jours_avant_kvk_j3=jours_avant_kvk_j3,
        olander_oration_lvl=olander_oration_lvl,
    )
    return {
        "cartes": cartes,
        "nb_captures": sum(1 for c in cartes if c["capture"]),
        "alertes_gatekeepers": alertes_gatekeepers,
        "roadmap": roadmap,
        "timing_kvk_pets": timing_kvk_pets,
    }


def simuler_plan_pets(
    referentiel: list[dict], pets_db: list[dict], stocks: dict
) -> list[dict]:
    """Compatibilité avec le diagnostic du pilier pet_power."""
    food_dispo = int(stocks.get("food", 0))
    etapes = []
    for p in sorted(
        pets_db,
        key=lambda x: (-int(x.get("generation", 1)), int(x.get("niveau_actuel", 1))),
    ):
        if not p.get("debloque"):
            continue
        niv = int(p.get("niveau_actuel", 1))
        if niv >= 100:
            continue
        cout_food = niv * 1200
        etapes.append(
            {
                "pet_id": p.get("pet_id"),
                "nom_fr": p.get("nom_fr", "Familier"),
                "generation": int(p.get("generation", 1)),
                "de_niv": niv,
                "vers_niv": niv + 1,
                "food": cout_food,
                "faisable": food_dispo >= cout_food,
                "effet_debloque": "Palier +1 niveau",
            }
        )
    return etapes


def _parse_pct(val_str: str) -> float:
    return float(str(val_str).replace("%", "").replace(",", ".").strip() or 0.0)


def _determiner_tier_stat(val: float, caps: dict) -> tuple[str, float]:
    """Détermine le palier atteint (Common -> Legendary) et le plafond du palier suivant."""
    epic_cap = _parse_pct(caps.get("epic", "4.69"))
    mythic_cap = _parse_pct(caps.get("mythic", "6.70"))
    leg_cap = _parse_pct(caps.get("legendary", "8.70"))

    # Proportions officielles des paliers inférieurs par rapport au cap Epic
    common_cap = round(epic_cap * 0.25, 2)
    uncommon_cap = round(epic_cap * 0.50, 2)
    rare_cap = round(epic_cap * 0.72, 2)

    if val <= 0:
        return "Non raffiné", common_cap
    if val < common_cap:
        return "Common", common_cap
    if val < uncommon_cap:
        return "Uncommon", uncommon_cap
    if val < rare_cap:
        return "Rare", rare_cap
    if val < epic_cap:
        return "Epic", epic_cap
    if val < mythic_cap:
        return "Mythic", mythic_cap
    return "Legendary", leg_cap


def analyser_raffinage_pet(pet_meta: dict, niveau: int, raff_dict: dict) -> dict:
    """Analyse les 6 stats de raffinage d'un familier et détecte s'il est bloqué par son niveau."""
    caps = pet_meta["caps_raffinage"]
    epic_cap = _parse_pct(caps["epic"])
    mythic_cap = _parse_pct(caps["mythic"])
    uncommon_cap = round(epic_cap * 0.50, 2)
    rare_cap = round(epic_cap * 0.72, 2)

    # Plafond autorisé par le niveau actuel du familier
    if niveau < 10:
        plafond_niveau = 0.0
        tier_max_niv = "Verrouillé"
    elif niveau < 20:
        plafond_niveau = round(epic_cap * 0.25, 2)
        tier_max_niv = "Common"
    elif niveau < 30:
        plafond_niveau = uncommon_cap
        tier_max_niv = "Uncommon"
    elif niveau < 40:
        plafond_niveau = rare_cap
        tier_max_niv = "Rare"
    elif niveau < 50:
        plafond_niveau = epic_cap
        tier_max_niv = "Epic"
    else:
        plafond_niveau = mythic_cap
        tier_max_niv = "Mythic / Legendary"

    stats_detail = []
    nb_bloquees_plafond = 0
    total_pct = 0.0

    for key, label, classe, type_stat in STATS_RAFFINAGE_META:
        val = round(float(raff_dict.get(key) or 0.0), 2)
        total_pct += val
        tier_actuel, prochain_cap = _determiner_tier_stat(val, caps)
        bloque_par_niveau = (
            (niveau >= 10) and (val >= plafond_niveau - 0.05) and (niveau < 50)
        )
        if bloque_par_niveau:
            nb_bloquees_plafond += 1

        stats_detail.append(
            {
                "key": key,
                "label": label,
                "classe": classe,
                "type_stat": type_stat,
                "valeur": val,
                "tier": tier_actuel,
                "prochain_cap": prochain_cap,
                "bloque_par_niveau": bloque_par_niveau,
            }
        )

    return {
        "stats": stats_detail,
        "total_pct": round(total_pct, 2),
        "tier_max_niv": tier_max_niv,
        "plafond_niveau": plafond_niveau,
        "nb_bloquees_plafond": nb_bloquees_plafond,
        "epic_cap": epic_cap,
        "mythic_cap": mythic_cap,
    }


def optimiser_raffinage_global(
    cartes: list[dict], stocks: dict[str, int], ratios_troupes: dict | None = None
) -> dict:
    """
    Calcule le cumul des 6 buffs de raffinage sur tout le compte et classe les familiers
    par rentabilité (gain de stats par Taming Mark) pour le prochain jour Pets KvK / SG.
    """
    cumul_compte = {key: 0.0 for key, _, _, _ in STATS_RAFFINAGE_META}
    cibles_prioritaires = []

    for c in cartes:
        if not c["capture"]:
            continue
        raff = c.get("raffinage_detail")
        if not raff:
            continue

        for st in raff["stats"]:
            cumul_compte[st["key"]] = round(cumul_compte[st["key"]] + st["valeur"], 2)

        niv = c["niveau"]
        gen = c["gen"]
        if niv < 10:
            continue

        # Évalue la rentabilité d'investir des Marks sur ce familier
        mythic_cap = raff["mythic_cap"]
        epic_cap = raff["epic_cap"]
        marge_moyenne = max(0.0, (raff["plafond_niveau"] * 6 - raff["total_pct"]) / 6.0)

        if gen <= 2 and raff["total_pct"] >= (epic_cap * 0.45 * 6):
            verdict_opt = "🛑 Stop raffinage (Gen 1–2 déjà en Uncommon — gardez vos Marks pour Gen 3+)"
            marque_conseil = "Aucune"
            score_roi = 5
        elif raff["nb_bloquees_plafond"] >= 4 and niv < 50:
            palier_suiv = ((niv // 10) + 1) * 10
            verdict_opt = f"⚠️ Plafond {raff['tier_max_niv']} atteint : montez Lv. {palier_suiv} avant de raffiner"
            marque_conseil = "Attendre Lv. " + str(palier_suiv)
            score_roi = 20
        elif gen >= 3 and niv >= 40 and marge_moyenne > 1.5:
            marque_conseil = "Advanced Marks"
            verdict_opt = f"🔥 Priorité Haute : plafond {raff['tier_max_niv']} ({raff['plafond_niveau']}%) — vise Epic/Mythic"
            score_roi = int(mythic_cap * 2 + marge_moyenne * 3)
        elif gen >= 3 and niv >= 10 and marge_moyenne > 0.8:
            marque_conseil = "Common Marks"
            verdict_opt = f"✅ Monter Common → Rare avec Common Marks (plafond {raff['plafond_niveau']}%)"
            score_roi = int(mythic_cap * 1.5 + marge_moyenne * 2)
        else:
            marque_conseil = "Common Marks" if gen <= 2 else "Advanced Marks"
            verdict_opt = "Rentabilité modérée (petits gains restants)"
            score_roi = int(marge_moyenne * 2)

        cibles_prioritaires.append(
            {
                "pet_id": c["id"],
                "nom_fr": c["nom_fr"],
                "gen": gen,
                "niveau": niv,
                "total_pct": raff["total_pct"],
                "plafond_actuel": raff["plafond_niveau"],
                "marque_conseil": marque_conseil,
                "verdict": verdict_opt,
                "score_roi": score_roi,
            }
        )

    cibles_prioritaires.sort(key=lambda x: (-x["score_roi"], -x["gen"]))

    cumul_liste = [
        {"key": key, "label": label, "total": cumul_compte[key]}
        for key, label, _, _ in STATS_RAFFINAGE_META
    ]

    return {
        "cumul_liste": cumul_liste,
        "cibles": cibles_prioritaires,
        "common_marks": stocks.get("common_marks", 0),
        "adv_marks": stocks.get("adv_marks", 0),
    }
