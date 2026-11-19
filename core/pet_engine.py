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
    if palier_niveau < 30:
        return "Growth Manuals"
    if palier_niveau < 50:
        return "Growth Manuals + Nutrient Potions"
    return "Growth Manuals + Potions + Promotion Medallions"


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
    strategie: str = STRATEGIES_PETS,
    masquer_futurs: bool = False,
) -> dict:
    """
    Prépare les cartes des 14 Familiers, vérifie les Gatekeepers (Élan 15 / Rhino 30),
    calcule les paliers d'avancement (tous les 10 niveaux) et les plafonds de raffinage.
    """
    db_map = {str(p.pet_id).lower(): p for p in pets_qs}
    niveaux_map = {pid: (int(obj.niveau_actuel) if obj.debloque else 0) for pid, obj in db_map.items()}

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

        # Vérification des prérequis Gatekeeper (ex: Élan 15 pour Lion, Rhino 30 pour Mighty Bison)
        prerequis_ok = True
        prerequis_msg = None
        if meta["prerequis_pet"]:
            req_id, req_niv, req_label = meta["prerequis_pet"]
            niv_act_req = niveaux_map.get(req_id, 0)
            if niv_act_req < req_niv:
                prerequis_ok = False
                prerequis_msg = f"Requiert {req_label} (actuel : Niv. {niv_act_req})"
                if debloque_serveur and not capture:
                    alertes_gatekeepers.append(f"{meta['nom_fr']} bloqué : montez d'abord {req_label} !")

        # Paliers d'avancement tous les 10 niveaux (10, 20, 30, ... niv_max)
        paliers_10 = []
        prochain_palier = None
        for p_lvl in range(10, meta["niv_max"] + 1, 10):
            atteint = capture and (niv >= p_lvl)
            paliers_10.append({
                "level": p_lvl,
                "skill_lvl": (p_lvl // 10) + 1,
                "atteint": atteint,
                "materiaux": _materiaux_avancement(p_lvl),
            })
            if not atteint and prochain_palier is None:
                prochain_palier = {
                    "level": p_lvl,
                    "food_estimee": max(0, (p_lvl - niv)) * 1200,
                    "materiaux": _materiaux_avancement(p_lvl),
                }

        cartes.append({
            **meta,
            "db_id": obj.id if obj else None,
            "debloque_serveur": debloque_serveur,
            "jours_restants_serveur": max(0, meta["jour_unlock"] - int(age_serveur)),
            "capture": capture,
            "niveau": niv,
            "palier_avancement": palier_av,
            "skill_niveau": min(meta["niv_max"] // 10, (niv // 10) + 1) if capture else 0,
            "qualite_raffinage_max": _qualite_raffinage_max(niv) if capture else "Non capturé",
            "prerequis_ok": prerequis_ok,
            "prerequis_msg": prerequis_msg,
            "paliers_10": paliers_10,
            "prochain_palier": prochain_palier,
        })

    # Calcul de l'ordre d'investissement recommandé (Quick Decision Flowchart du guide)
    roadmap = []
    if int(age_serveur) >= 113 and niveaux_map.get("moose", 0) < 15:
        roadmap.append({
            "priorite": 1,
            "pet": "Élan (Moose)",
            "action": f"Monter l'Élan de Niv. {niveaux_map.get('moose', 0)} ➡️ Niv. 15",
            "raison": "Prérequis obligatoire pour capturer le Lion (Jour 113+)",
            "timing": "Immédiat",
        })
    if int(age_serveur) >= 113 and niveaux_map.get("moose", 0) >= 15:
        roadmap.append({
            "priorite": len(roadmap) + 1,
            "pet": "Lion (Gen 3)",
            "action": f"Priorité #1 : Monter le Lion (actuel Niv. {niveaux_map.get('lion', 0)}) par paliers de 10",
            "raison": "Drops quotidiens de Truegold, Forgehammers et matériaux de Charmes",
            "timing": "Nourrir librement · Avancer le jour Pets KvK / SG",
        })
    if int(age_serveur) >= 197 and niveaux_map.get("giant_rhino", 0) < 30:
        roadmap.append({
            "priorite": len(roadmap) + 1,
            "pet": "Rhinocéros Géant (Gen 4)",
            "action": f"Monter le Rhinocéros de Niv. {niveaux_map.get('giant_rhino', 0)} ➡️ Niv. 30",
            "raison": "Prérequis obligatoire pour débloquer le Bison Puissant (+15 000 marche)",
            "timing": "Dès que le Lion est lancé",
        })
    if int(age_serveur) >= 197 and niveaux_map.get("giant_rhino", 0) >= 30:
        roadmap.append({
            "priorite": len(roadmap) + 1,
            "pet": "Bison Puissant (Mighty Bison · Gen 4)",
            "action": f"Monter le Bison Puissant (actuel Niv. {niveaux_map.get('mighty_bison', 0)})",
            "raison": "Augmente la taille de marche (+1 500 à +15 000) en Lead et Joiner",
            "timing": "Avancements & Marques le jour Pets KvK",
        })
    if int(age_serveur) < 113:
        roadmap.append({
            "priorite": len(roadmap) + 1,
            "pet": "Loup Gris & Lynx (Gen 1) / Guépard (Gen 2)",
            "action": "Limiter Gen 1 à Niv. 15–20, puis monter l'Élan à Niv. 15 avant le Jour 113",
            "raison": "Économiser les Promotion Medallions et Taming Marks pour le Lion",
            "timing": "Garder les Marques pour KvK / Strongest Governor",
        })

    return {
        "cartes": cartes,
        "nb_captures": sum(1 for c in cartes if c["capture"]),
        "alertes_gatekeepers": alertes_gatekeepers,
        "roadmap": roadmap,
    }


def simuler_plan_pets(referentiel: list[dict], pets_db: list[dict], stocks: dict) -> list[dict]:
    """Compatibilité avec le diagnostic du pilier pet_power."""
    food_dispo = int(stocks.get("food", 0))
    etapes = []
    for p in sorted(pets_db, key=lambda x: (-int(x.get("generation", 1)), int(x.get("niveau_actuel", 1)))):
        if not p.get("debloque"):
            continue
        niv = int(p.get("niveau_actuel", 1))
        if niv >= 100:
            continue
        cout_food = niv * 1200
        etapes.append({
            "pet_id": p.get("pet_id"),
            "nom_fr": p.get("nom_fr", "Familier"),
            "generation": int(p.get("generation", 1)),
            "de_niv": niv,
            "vers_niv": niv + 1,
            "food": cout_food,
            "faisable": food_dispo >= cout_food,
            "effet_debloque": "Palier +1 niveau",
        })
    return etapes
