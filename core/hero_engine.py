from core.gear_engine import (
    PRIORITE_PIECES_HERO_GEAR,
    bonus_stat_hero_gear,
    calculer_xp_reforge_recuperable,
)
from core.troop_engine import JOINERS_BEAR_S_PLUS

BAREME_ETOILES = (
    {"de": 0.0, "vers": 1.0, "total_eclats": 10, "debloque": "Compétence Passive 1"},
    {"de": 1.0, "vers": 2.0, "total_eclats": 40, "debloque": "Compétence Passive 2"},
    {
        "de": 2.0,
        "vers": 3.0,
        "total_eclats": 115,
        "debloque": "Compétences Niv. 3 (Seuil Viable)",
    },
    {
        "de": 3.0,
        "vers": 4.0,
        "total_eclats": 300,
        "debloque": "Compétences Niv. 4 (Seuil Compétitif · Joiner S+)",
    },
    {
        "de": 4.0,
        "vers": 5.0,
        "total_eclats": 600,
        "debloque": "Stats Max & Compétences Niv. 5",
    },
)

COUT_ARME_EXCL = {
    1: 5,
    2: 10,
    3: 15,
    4: 20,
    5: 30,
    6: 40,
    7: 50,
    8: 65,
    9: 80,
    10: 100,
}

JALONS_GENERATIONS_SERVEUR = (
    {
        "gen": 1,
        "jour_min": 0,
        "jour_max": 49,
        "heros": ("Jabel", "Amadeus", "Helga", "Saul"),
        "conseil": "Montez Jabel (gratuite 7j) et économisez vos gemmes pour Zoe (Gen 2 Roulette).",
    },
    {
        "gen": 2,
        "jour_min": 50,
        "jour_max": 112,
        "heros": ("Zoe", "Hilde", "Marlin"),
        "conseil": "Priorité absolue F2P : Zoe (Roulette) pour le mur et Marlin (3⭐–4⭐) pour les dégâts à distance.",
    },
    {
        "gen": 3,
        "jour_min": 113,
        "jour_max": 196,
        "heros": ("Petra", "Eric", "Jaeger"),
        "conseil": "Petra (Roulette) débloque le premier widget offensif Cavalerie ; Eric devient le pilier de garnison.",
    },
    {
        "gen": 4,
        "jour_min": 197,
        "jour_max": 280,
        "heros": ("Rosa", "Alcar", "Margot"),
        "conseil": "Rosa domine l'Arène et mène les rallyes Bear Gen 4 ; Margot est un joiner S+ incontournable.",
    },
    {
        "gen": 5,
        "jour_min": 281,
        "jour_max": 364,
        "heros": ("Vivian", "Thrud", "Long Fei"),
        "conseil": "Vivian (+25% dégâts subis par l'ennemi) et Long Fei (Roulette) dominent la méta.",
    },
    {
        "gen": 6,
        "jour_min": 365,
        "jour_max": 448,
        "heros": ("Yang", "Triton", "Sophia"),
        "conseil": "Yang est le meilleur choix F2P Gen 6 (7 200 ATK + widget Létalité de rallye).",
    },
    {
        "gen": 7,
        "jour_min": 449,
        "jour_max": 532,
        "heros": ("Ava", "Charles", "Wee & Woo"),
        "conseil": "Saut de stats de +20,2% : Ava mène les rallyes Cavalerie, Charles tient la garnison.",
    },
    {
        "gen": 8,
        "jour_min": 533,
        "jour_max": 9999,
        "heros": ("Luna", "Diego", "Liz"),
        "conseil": "Luna est le seul widget offensif Gen 8 (+25% ATK joiner) ; Diego est la cible Roulette F2P.",
    },
)


CATALOGUE_37_HEROS = (
    # --- GÉNÉRATION 1 (Jours 0–49) ---
    {
        "nom": "Amadeus",
        "gen": 1,
        "rarete": "Mythique",
        "classe": "Infanterie",
        "rally": "S",
        "garrison": "B",
        "bear": "S+",
        "widget": "Offensif (Rally ATK)",
        "source": "Packs VIP 7+",
    },
    {
        "nom": "Jabel",
        "gen": 1,
        "rarete": "Mythique",
        "classe": "Cavalerie",
        "rally": "B",
        "garrison": "S",
        "bear": "D",
        "widget": "Défensif (Garnison)",
        "source": "Connexion 7j / Hall",
    },
    {
        "nom": "Helga",
        "gen": 1,
        "rarete": "Mythique",
        "classe": "Infanterie",
        "rally": "A",
        "garrison": "B",
        "bear": "D",
        "widget": "Offensif (Rally ATK)",
        "source": "Premier Achat",
    },
    {
        "nom": "Saul",
        "gen": 1,
        "rarete": "Mythique",
        "classe": "Archers",
        "rally": "B",
        "garrison": "A",
        "bear": "D",
        "widget": "Défensif (Garnison)",
        "source": "Roulette Gen 1 / Swordland",
    },
    # --- GÉNÉRATION 2 (Jours 50–112) ---
    {
        "nom": "Zoe",
        "gen": 2,
        "rarete": "Mythique",
        "classe": "Infanterie",
        "rally": "B",
        "garrison": "S",
        "bear": "D",
        "widget": "Défensif (Defender ATK)",
        "source": "Hero Roulette Gen 2 (F2P)",
    },
    {
        "nom": "Hilde",
        "gen": 2,
        "rarete": "Mythique",
        "classe": "Cavalerie",
        "rally": "B",
        "garrison": "S",
        "bear": "A",
        "widget": "Défensif (Defender HP)",
        "source": "Hall of Governors / SG",
    },
    {
        "nom": "Marlin",
        "gen": 2,
        "rarete": "Mythique",
        "classe": "Archers",
        "rally": "S",
        "garrison": "B",
        "bear": "D",
        "widget": "Offensif (Rally Lethality)",
        "source": "Hall of Heroes (F2P)",
    },
    # --- GÉNÉRATION 3 (Jours 113–196) ---
    {
        "nom": "Petra",
        "gen": 3,
        "rarete": "Mythique",
        "classe": "Cavalerie",
        "rally": "S",
        "garrison": "B",
        "bear": "D",
        "widget": "Offensif (Rally ATK)",
        "source": "Hero Roulette Gen 3",
    },
    {
        "nom": "Eric",
        "gen": 3,
        "rarete": "Mythique",
        "classe": "Infanterie",
        "rally": "B",
        "garrison": "S",
        "bear": "D",
        "widget": "Défensif (Defender DEF)",
        "source": "Hall of Heroes / Swordland",
    },
    {
        "nom": "Jaeger",
        "gen": 3,
        "rarete": "Mythique",
        "classe": "Archers",
        "rally": "B",
        "garrison": "S",
        "bear": "D",
        "widget": "Défensif (Garnison)",
        "source": "Daily Deals / Swordland",
    },
    # --- GÉNÉRATION 4 (Jours 197–280) ---
    {
        "nom": "Rosa",
        "gen": 4,
        "rarete": "Mythique",
        "classe": "Archers",
        "rally": "A",
        "garrison": "B",
        "bear": "D",
        "widget": "Offensif (Rally Lethality)",
        "source": "Hero Roulette Gen 4 (Host Bear)",
    },
    {
        "nom": "Alcar",
        "gen": 4,
        "rarete": "Mythique",
        "classe": "Infanterie",
        "rally": "B",
        "garrison": "S",
        "bear": "D",
        "widget": "Défensif (Garnison)",
        "source": "Hero Rally / SG",
    },
    {
        "nom": "Margot",
        "gen": 4,
        "rarete": "Mythique",
        "classe": "Cavalerie",
        "rally": "B",
        "garrison": "S",
        "bear": "S+",
        "widget": "Défensif (Garnison)",
        "source": "Hall of Heroes / Swordland",
    },
    # --- GÉNÉRATION 5 (Jours 281–364) ---
    {
        "nom": "Vivian",
        "gen": 5,
        "rarete": "Mythique",
        "classe": "Archers",
        "rally": "S",
        "garrison": "S",
        "bear": "S+",
        "widget": "Défensif (Defender DEF)",
        "source": "Hall of Heroes / Swordland",
    },
    {
        "nom": "Thrud",
        "gen": 5,
        "rarete": "Mythique",
        "classe": "Cavalerie",
        "rally": "S",
        "garrison": "A",
        "bear": "D",
        "widget": "Offensif (Rally)",
        "source": "Hero Rally / KvK",
    },
    {
        "nom": "Long Fei",
        "gen": 5,
        "rarete": "Mythique",
        "classe": "Infanterie",
        "rally": "A",
        "garrison": "S",
        "bear": "D",
        "widget": "Défensif (Garnison)",
        "source": "Hero Roulette Gen 5",
    },
    # --- GÉNÉRATION 6 (Jours 365–448) ---
    {
        "nom": "Yang",
        "gen": 6,
        "rarete": "Mythique",
        "classe": "Archers",
        "rally": "S",
        "garrison": "B",
        "bear": "D",
        "widget": "Offensif (Rally Lethality)",
        "source": "Événements Standard (F2P)",
    },
    {
        "nom": "Triton",
        "gen": 6,
        "rarete": "Mythique",
        "classe": "Infanterie",
        "rally": "A",
        "garrison": "S",
        "bear": "D",
        "widget": "Défensif (Defender DEF)",
        "source": "Hall of Heroes / Swordland",
    },
    {
        "nom": "Sophia",
        "gen": 6,
        "rarete": "Mythique",
        "classe": "Cavalerie",
        "rally": "B",
        "garrison": "A",
        "bear": "D",
        "widget": "Défensif (Defender Lethality)",
        "source": "Hero Roulette Gen 6",
    },
    # --- GÉNÉRATION 7 (Jours 449–532) ---
    {
        "nom": "Ava",
        "gen": 7,
        "rarete": "Mythique",
        "classe": "Cavalerie",
        "rally": "S",
        "garrison": "B",
        "bear": "S+",
        "widget": "Offensif (Rally Lethality)",
        "source": "Hall of Heroes Gen 7",
    },
    {
        "nom": "Charles",
        "gen": 7,
        "rarete": "Mythique",
        "classe": "Infanterie",
        "rally": "B",
        "garrison": "S",
        "bear": "D",
        "widget": "Défensif (Defender HP)",
        "source": "Mur / Castle Battle",
    },
    {
        "nom": "Wee & Woo",
        "gen": 7,
        "rarete": "Mythique",
        "classe": "Archers",
        "rally": "A",
        "garrison": "S",
        "bear": "S+",
        "widget": "Défensif (Defender ATK)",
        "source": "Hero Roulette Gen 7",
    },
    # --- GÉNÉRATION 8 (Jours 533+) ---
    {
        "nom": "Luna",
        "gen": 8,
        "rarete": "Mythique",
        "classe": "Archers",
        "rally": "S",
        "garrison": "B",
        "bear": "S+",
        "widget": "Offensif (Rally ATK)",
        "source": "Spécialiste Gen 8",
    },
    {
        "nom": "Diego",
        "gen": 8,
        "rarete": "Mythique",
        "classe": "Infanterie",
        "rally": "B",
        "garrison": "A",
        "bear": "D",
        "widget": "Défensif (Defender DEF)",
        "source": "Hero Roulette Gen 8 (F2P)",
    },
    {
        "nom": "Liz",
        "gen": 8,
        "rarete": "Mythique",
        "classe": "Cavalerie",
        "rally": "B",
        "garrison": "S",
        "bear": "B",
        "widget": "Défensif (Defender Lethality)",
        "source": "Défense Mur Gen 8",
    },
    # --- HÉROS ÉPIQUES & RARES (Roster Spécial) ---
    {
        "nom": "Chenko",
        "gen": 1,
        "rarete": "Épique",
        "classe": "Cavalerie",
        "rally": "C",
        "garrison": "C",
        "bear": "S+",
        "widget": "Aucun",
        "source": "Recrutement / Événements (F2P)",
    },
    {
        "nom": "Amane",
        "gen": 1,
        "rarete": "Épique",
        "classe": "Archers",
        "rally": "D",
        "garrison": "D",
        "bear": "S+",
        "widget": "Aucun",
        "source": "Événements (F2P)",
    },
    {
        "nom": "Yeonwoo",
        "gen": 1,
        "rarete": "Épique",
        "classe": "Archers",
        "rally": "D",
        "garrison": "D",
        "bear": "S+",
        "widget": "Aucun",
        "source": "Recrutement / Événements (F2P)",
    },
    {
        "nom": "Howard",
        "gen": 1,
        "rarete": "Épique",
        "classe": "Infanterie",
        "rally": "C",
        "garrison": "C",
        "bear": "D",
        "widget": "Aucun",
        "source": "Recrutement Standard",
    },
    {
        "nom": "Quinn",
        "gen": 1,
        "rarete": "Épique",
        "classe": "Archers",
        "rally": "C",
        "garrison": "C",
        "bear": "D",
        "widget": "Aucun",
        "source": "Recrutement Standard",
    },
    {
        "nom": "Gordon",
        "gen": 1,
        "rarete": "Épique",
        "classe": "Cavalerie",
        "rally": "C",
        "garrison": "C",
        "bear": "D",
        "widget": "Aucun",
        "source": "Recrutement Standard",
    },
    {
        "nom": "Diana",
        "gen": 1,
        "rarete": "Épique",
        "classe": "Archers",
        "rally": "D",
        "garrison": "D",
        "bear": "D",
        "widget": "Aucun",
        "source": "Événements Chasse",
    },
    {
        "nom": "Fahd",
        "gen": 1,
        "rarete": "Épique",
        "classe": "Cavalerie",
        "rally": "D",
        "garrison": "C",
        "bear": "D",
        "widget": "Aucun",
        "source": "Recrutement Standard",
    },
    {
        "nom": "Forrest",
        "gen": 1,
        "rarete": "Rare",
        "classe": "Infanterie",
        "rally": "D",
        "garrison": "C",
        "bear": "D",
        "widget": "Aucun",
        "source": "Récolte Bois",
    },
    {
        "nom": "Seth",
        "gen": 1,
        "rarete": "Rare",
        "classe": "Infanterie",
        "rally": "D",
        "garrison": "C",
        "bear": "D",
        "widget": "Aucun",
        "source": "Récolte Fer",
    },
    {
        "nom": "Edwin",
        "gen": 1,
        "rarete": "Rare",
        "classe": "Cavalerie",
        "rally": "D",
        "garrison": "C",
        "bear": "D",
        "widget": "Aucun",
        "source": "Récolte Pierre",
    },
    {
        "nom": "Olive",
        "gen": 1,
        "rarete": "Rare",
        "classe": "Archers",
        "rally": "D",
        "garrison": "D",
        "bear": "D",
        "widget": "Aucun",
        "source": "Récolte Pain",
    },
)


STRATEGIES_HEROS = (
    "🌱 F2P / Polyvalent (Zoe · Marlin · Chenko · Yang · Diego)",
    "⚔️ Rally Lead (Attaque · Widgets Offensifs)",
    "🛡️ Garnison / Défense Mur (Widgets Défensifs)",
    "🐻 Bear Hunt Joiner (Seuil 4⭐ / Niv. 5 Skill 1)",
)

_SCORE_RANG = {"S+": 120, "S": 100, "A": 70, "B": 40, "C": 15, "D": 0}
_INDEX_37_HEROS = {h["nom"].lower(): h for h in CATALOGUE_37_HEROS}

PALIERS_COMPETENCE_WIDGET = {
    2: "Compétence Arme Niv. 2",
    4: "Compétence Arme Niv. 3 (Seuil F2P)",
    6: "Compétence Arme Niv. 4 (Seuil Compétitif)",
    8: "Compétence Arme Niv. 5",
    10: "Compétence Arme Niv. 6 (Max)",
}

def simuler_roadmap_widgets(
    fiches: list[dict],
    widgets_generiques_dispo: int = 0,
    strategie: str = STRATEGIES_HEROS[0],
) -> list[dict]:
    """
    Calcule l'ordre optimal d'amélioration des Armes Exclusives (+0 -> +10)
    pour les héros Mythiques actifs ayant un widget réel, en priorisant les paliers pairs (+2, +4, +6...).
    """
    candidats = []
    for f in fiches:
        if not f.get("actif") or not f.get("est_mythique"):
            continue
        if f.get("widget") in ("Aucun", "", None):
            continue
        arme_cur = int(f.get("arme") or 0)
        if arme_cur >= 10:
            continue

        prochain_lvl = arme_cur + 1
        cout = COUT_ARME_EXCL.get(prochain_lvl, 10)
        w_spec = int(f.get("widgets_specifiques") or 0)
        w_gen_requis = max(0, cout - w_spec)

        # Score de priorité selon la stratégie choisie
        w_type = str(f.get("widget") or "")
        if "Rally" in strategie:
            bonus_role = 150 if "Offensif" in w_type else 40
        elif "Garnison" in strategie:
            bonus_role = 150 if "Défensif" in w_type else 40
        elif "Bear" in strategie:
            bonus_role = 160 if f.get("tier_bear") == "S+" else (100 if "Offensif" in w_type else 20)
        else:
            bonus_role = 110 if ("Offensif" in w_type or "Défensif" in w_type) else 50

        # Bonus majeur pour atteindre un palier pair (+2, +4, +6, +8, +10)
        bonus_palier_pair = 90 if (prochain_lvl % 2 == 0) else 0
        # Bonus si le héros est déjà investi en étoiles (>= 3.5★)
        bonus_etoiles = 60 if float(f.get("etoiles") or 0) >= 3.5 else 0

        score = bonus_role + bonus_palier_pair + bonus_etoiles + (int(f.get("gen") or 1) * 25) - cout

        candidats.append(
            {
                "score": score,
                "hero_id": f["id"],
                "hero": f["nom"],
                "gen": f["gen"],
                "classe": f["classe"],
                "widget_type": w_type,
                "de": arme_cur,
                "vers": prochain_lvl,
                "cout_widgets": cout,
                "spec_dispo": w_spec,
                "gen_requis": w_gen_requis,
                "debloque": PALIERS_COMPETENCE_WIDGET.get(prochain_lvl, "Bonus Stats Arme Exclusive"),
            }
        )

    candidats.sort(key=lambda x: x["score"], reverse=True)

    stock_gen_restant = max(0, int(widgets_generiques_dispo))
    etapes = []
    for c in candidats[:12]:
        faisable = stock_gen_restant >= c["gen_requis"]
        manque = max(0, c["gen_requis"] - stock_gen_restant)
        if faisable:
            stock_gen_restant -= c["gen_requis"]

        c["faisable"] = faisable
        c["manque"] = manque
        c["pts_kvk_j5"] = c["cout_widgets"] * 8000  # 8 000 pts/widget au Jour 5 du KvK
        etapes.append(c)

    return etapes


def evaluer_generation_serveur(age_serveur_jours: int, kid: int = 0) -> dict:
    """Détermine la génération active du royaume et le compte à rebours avant la suivante."""
    age = max(0, int(age_serveur_jours))
    jalon_actif = JALONS_GENERATIONS_SERVEUR[0]
    jalon_suivant = None

    for idx, j in enumerate(JALONS_GENERATIONS_SERVEUR):
        if j["jour_min"] <= age <= j["jour_max"]:
            jalon_actif = j
            if idx + 1 < len(JALONS_GENERATIONS_SERVEUR):
                jalon_suivant = JALONS_GENERATIONS_SERVEUR[idx + 1]
            break

    jours_avant_suivante = (
        max(0, jalon_suivant["jour_min"] - age) if jalon_suivant else 0
    )

    return {
        "kid": kid,
        "age_serveur": age,
        "gen_actuelle": jalon_actif["gen"],
        "heros_vague": jalon_actif["heros"],
        "conseil_vague": jalon_actif["conseil"],
        "gen_suivante": jalon_suivant["gen"] if jalon_suivant else None,
        "heros_suivants": jalon_suivant["heros"] if jalon_suivant else (),
        "jours_avant_suivante": jours_avant_suivante,
    }


def cout_prochain_demi_palier(etoiles_actuelles: float) -> dict | None:
    """Calcule le coût en éclats du prochain palier de 0.5 étoile."""
    et = round(float(etoiles_actuelles), 1)
    if et >= 5.0:
        return None
    et_floor = float(int(et))
    for pal in BAREME_ETOILES:
        if pal["de"] == et_floor:
            objectif = round(et + 0.5, 1)
            return {
                "de": et,
                "vers": objectif,
                "eclats": pal["total_eclats"] // 2,
                "debloque": pal["debloque"]
                if objectif == pal["vers"]
                else "Bonus Stats Intermédiaire",
            }
    return None


def calculer_cout_objectif_hero(
    nom_hero: str,
    etoiles_actuelles: float,
    etoiles_cible: float,
    arme_actuelle: int,
    arme_cible: int,
    stocks: dict[str, int],
    eclats_specifiques: int = 0,
) -> dict:
    """Calcule le coût cumulé en éclats (nominatifs + génériques) et widgets vers l'objectif visé."""
    eclats_req = 0
    cur_et = round(float(etoiles_actuelles), 1)
    cible_et = round(max(cur_et, min(5.0, float(etoiles_cible))), 1)

    while cur_et < cible_et - 1e-6:
        pas = cout_prochain_demi_palier(cur_et)
        if not pas:
            break
        eclats_req += pas["eclats"]
        cur_et = pas["vers"]

    a_act = max(0, int(arme_actuelle))
    a_cib = max(a_act, min(10, int(arme_cible)))
    widgets_req = sum(COUT_ARME_EXCL.get(lvl, 0) for lvl in range(a_act + 1, a_cib + 1))

    meta = _INDEX_37_HEROS.get(str(nom_hero).strip().lower(), {})
    rarete = meta.get("rarete", "Mythique")

    if rarete == "Épique":
        stock_gen = int(stocks.get("eclats_violet", 0))
    elif rarete == "Rare":
        stock_gen = int(stocks.get("eclats_bleu", 0))
    else:
        stock_gen = int(stocks.get("eclats_or", 0))

    spec_dispo = max(0, int(eclats_specifiques))
    total_dispo = spec_dispo + stock_gen
    spec_utilises = min(eclats_req, spec_dispo)
    gen_utilises = max(0, eclats_req - spec_utilises)
    manque_eclats = max(0, eclats_req - total_dispo)

    return {
        "rarete": rarete,
        "etoiles_cible": cible_et,
        "arme_cible": a_cib,
        "eclats_requis": eclats_req,
        "spec_utilises": spec_utilises,
        "gen_utilises": gen_utilises,
        "manque_eclats": manque_eclats,
        "couvert": manque_eclats == 0,
        "widgets_requis": widgets_req,
    }


def construire_tableau_bord_heros(
    heros_qs,
    stocks: dict[str, int],
    gen_serveur_max: int = 8,
    strategie: str = STRATEGIES_HEROS[0],
    masquer_futurs: bool = True,
) -> dict:
    """
    Génère les fiches des 37 héros enrichies par la Tier List Kingshot Mastery,
    filtre selon la génération du serveur et simule l'allocation optimale des éclats.
    """
    fiches = []
    sim_actifs = []

    for h in heros_qs:
        nom = str(getattr(h, "nom", "")).strip()
        meta = _INDEX_37_HEROS.get(nom.lower(), {})
        gen = int(meta.get("gen") or getattr(h, "gen", 1) or 1)
        disponible_serveur = gen <= int(gen_serveur_max)

        if masquer_futurs and not disponible_serveur:
            continue

        rarete = meta.get("rarete", "Mythique")
        classe = meta.get("classe") or str(getattr(h, "classe", "Infanterie"))
        actif = bool(getattr(h, "actif", False))
        etoiles = round(float(getattr(h, "etoiles", 0.0) or 0.0), 1)
        niveau = int(getattr(h, "niveau", 1) or 1)
        arme = int(getattr(h, "equipement_exclusif", 0) or 0)

        tier_rally = meta.get("rally", "B")
        tier_garrison = meta.get("garrison", "B")
        tier_bear = meta.get("bear", "D")
        alerte_bear_4s = (tier_bear == "S+") and actif and (etoiles < 4.0)
        eclats_spec = int(getattr(h, "eclats_specifiques", 0) or 0)

        item = {
            "id": h.id,
            "nom": nom,
            "gen": gen,
            "rarete": rarete,
            "est_mythique": rarete == "Mythique",
            "est_epique": rarete == "Épique",
            "classe": classe,
            "actif": actif,
            "etoiles": etoiles,
            "niveau": niveau,
            "arme": arme,
            "eclats_specifiques": eclats_spec,
            "tier_rally": tier_rally,
            "tier_garrison": tier_garrison,
            "tier_bear": tier_bear,
            "widget": meta.get("widget", "Aucun"),
            "source": meta.get("source", "Recrutement"),
            "disponible_serveur": disponible_serveur,
            "alerte_bear_4s": alerte_bear_4s,
            "widgets_specifiques": int(getattr(h, "widgets_specifiques", 0) or 0),
        }

        fiches.append(item)
        if actif and disponible_serveur and rarete in ("Mythique", "Épique"):
            sim_actifs.append(dict(item))

    fiches.sort(key=lambda x: (-int(x["actif"]), -x["gen"], -x["etoiles"], x["nom"]))

    dispo_or = int(stocks.get("eclats_or", 0))
    dispo_violet = int(stocks.get("eclats_violet", 0))
    etapes = []

    for _ in range(30):
        candidats = []
        for idx, h in enumerate(sim_actifs):
            if h["etoiles"] >= 5.0:
                continue
            pas = cout_prochain_demi_palier(h["etoiles"])
            if not pas:
                continue

            cout = pas["eclats"]
            gen = h["gen"]
            et = h["etoiles"]

            if "Rally" in strategie:
                note_role = _SCORE_RANG.get(h["tier_rally"], 0)
                score = (
                    (note_role * 10)
                    + (gen * 80)
                    + (30 if pas["vers"] == 4.0 else 0)
                    - (cout / 20.0)
                )
            elif "Garnison" in strategie:
                note_role = _SCORE_RANG.get(h["tier_garrison"], 0)
                score = (
                    (note_role * 10)
                    + (gen * 80)
                    + (30 if pas["vers"] == 4.0 else 0)
                    - (cout / 20.0)
                )
            elif "Bear" in strategie:
                note_role = _SCORE_RANG.get(h["tier_bear"], 0)
                bonus_4s = 300 if (h["tier_bear"] == "S+" and et < 4.0) else -200
                score = (note_role * 12) + bonus_4s - (cout / 15.0)
            else:
                # Stratégie F2P / Polyvalente
                best_tier = max(
                    _SCORE_RANG.get(h["tier_rally"], 0),
                    _SCORE_RANG.get(h["tier_garrison"], 0),
                    _SCORE_RANG.get(h["tier_bear"], 0),
                )
                bonus_f2p = 120 if "F2P" in h["source"] else 0
                bonus_seuil = 50 if pas["vers"] in {3.0, 4.0} else 0
                score = (
                    (best_tier * 8)
                    + (gen * 75)
                    + bonus_f2p
                    + bonus_seuil
                    - (cout / 15.0)
                )

            candidats.append((score, idx, h, pas))

        if not candidats:
            break

        candidats.sort(key=lambda x: x[0], reverse=True)
        _, best_idx, best_h, pas = candidats[0]
        cout_req = pas["eclats"]
        spec_dispo_h = sim_actifs[best_idx]["eclats_specifiques"]
        spec_pris = min(cout_req, spec_dispo_h)
        gen_requis = cout_req - spec_pris

        if best_h["est_mythique"]:
            faisable = dispo_or >= gen_requis
            manque = max(0, gen_requis - dispo_or)
            if faisable:
                dispo_or -= gen_requis
                sim_actifs[best_idx]["eclats_specifiques"] -= spec_pris
        else:
            faisable = dispo_violet >= gen_requis
            manque = max(0, gen_requis - dispo_violet)
            if faisable:
                dispo_violet -= gen_requis
                sim_actifs[best_idx]["eclats_specifiques"] -= spec_pris

        sim_actifs[best_idx]["etoiles"] = pas["vers"]
        etapes.append(
            {
                "hero_id": best_h["id"],
                "hero": best_h["nom"],
                "gen": best_h["gen"],
                "classe": best_h["classe"],
                "rarete": best_h["rarete"],
                "est_mythique": best_h["est_mythique"],
                "de": pas["de"],
                "vers": pas["vers"],
                "cout_eclats": cout_req,
                "spec_pris": spec_pris,
                "gen_requis": gen_requis,
                "faisable": faisable,
                "manque": manque,
                "debloque": pas["debloque"],
            }
        )

    etapes_widgets = simuler_roadmap_widgets(
        fiches=fiches,
        widgets_generiques_dispo=int(stocks.get("widgets_generiques", 0)),
        strategie=strategie,
    )

    return {
        "fiches": fiches,
        "nb_actifs": sum(1 for f in fiches if f["actif"]),
        "nb_alertes_bear": sum(1 for f in fiches if f["alerte_bear_4s"]),
        "etapes": etapes,
        "premiere_etape": etapes[0] if etapes else None,
        "etapes_widgets": etapes_widgets,
    }


def calculer_formations_tactiques(
    heros_qs=None,
    ratio_inf: int = 50,
    ratio_cav: int = 20,
    ratio_arc: int = 30,
    *args,
    **kwargs,
) -> tuple[dict, dict, dict, dict]:
    """Retourne les 4 blocs tactiques attendus par dashboard_progression (Rallye, Garnison, Bear Hunt, Synthèse)."""
    actifs = list(heros_qs) if heros_qs is not None else []

    def _meilleur_hero(classe_cible: str, critere: str) -> str:
        candidats = []
        for h in actifs:
            nom = str(getattr(h, "nom", "")).strip()
            meta = _INDEX_37_HEROS.get(nom.lower(), {})
            classe = meta.get("classe") or getattr(h, "classe", "")
            if classe != classe_cible:
                continue

            note = _SCORE_RANG.get(meta.get(critere, "D"), 0)
            gen = int(meta.get("gen") or getattr(h, "gen", 1) or 1)
            etoiles = float(getattr(h, "etoiles", 0.0) or 0.0)
            arme = int(getattr(h, "equipement_exclusif", 0) or 0)
            w_desc = str(meta.get("widget", "")).lower()

            # Pondération du widget selon le mode de formation
            if arme > 0 and "aucun" not in w_desc:
                if critere == "garrison":
                    bonus_arme = arme * (12 if "défensif" in w_desc else 3)
                else:  # rally ou bear
                    bonus_arme = arme * (12 if ("offensif" in w_desc or meta.get("bear") == "S+") else 3)
            else:
                bonus_arme = 0

            score_total = (note * 10) + (etoiles * 80) + (gen * 40) + bonus_arme
            candidats.append((score_total, nom, etoiles, arme))

        if not candidats:
            return "À définir"
        candidats.sort(reverse=True)
        _, best_nom, best_et, best_arme = candidats[0]
        return f"{best_nom} ({best_et:.1f}⭐ · +{best_arme})" if best_arme > 0 else f"{best_nom} ({best_et:.1f}⭐)"


    rally = {
        "mode": "⚔️ Rallye Attaque",
        "infanterie": _meilleur_hero("Infanterie", "rally"),
        "cavalerie": _meilleur_hero("Cavalerie", "rally"),
        "archers": _meilleur_hero("Archers", "rally"),
        "ratio": f"{ratio_inf}% Inf / {ratio_cav}% Cav / {ratio_arc}% Arc",
    }
    garnison = {
        "mode": "🛡️ Garnison / Défense",
        "infanterie": _meilleur_hero("Infanterie", "garrison"),
        "cavalerie": _meilleur_hero("Cavalerie", "garrison"),
        "archers": _meilleur_hero("Archers", "garrison"),
        "ratio": "60% Inf / 20% Cav / 20% Arc",
    }
    bear = {
        "mode": "🐻 Bear Hunt (Chasse à l'Ours)",
        "infanterie": _meilleur_hero("Infanterie", "bear"),
        "cavalerie": _meilleur_hero("Cavalerie", "bear"),
        "archers": _meilleur_hero("Archers", "bear"),
        "ratio": "10% Inf / 10% Cav / 80% Arc",
    }
    synthese = {
        "ratio_principal": f"{ratio_inf}/{ratio_cav}/{ratio_arc}",
        "conseil": "Priorisez les widgets offensifs en rallye et les joiners S+ (4⭐+) sur l'Ours.",
    }

    return rally, garnison, bear, synthese


def simuler_plan_heros(
    heros_data,
    eclats_or: int = 0,
    eclats_violet: int = 0,
    strategie: str = STRATEGIES_HEROS[0],
) -> list[dict]:
    """Compatibilité avec le tableau de bord : retourne la liste des étapes de montée d'étoiles."""
    if isinstance(heros_data, list):

        class _HeroObj:
            def __init__(self, d: dict):
                self.id = d.get("id", 0)
                self.nom = d.get("nom", "")
                self.gen = d.get("gen", 1)
                self.classe = d.get("classe", "Infanterie")
                self.actif = d.get("actif", True)
                self.etoiles = d.get("etoiles", 0.0)
                self.niveau = d.get("niveau", 1)
                self.equipement_exclusif = d.get("equipement_exclusif", 0)

        qs_sim = [_HeroObj(item) for item in heros_data]
    else:
        qs_sim = heros_data

    bilan = construire_tableau_bord_heros(
        heros_qs=qs_sim,
        stocks={"eclats_or": eclats_or, "eclats_violet": eclats_violet},
        gen_serveur_max=8,
        strategie=strategie,
        masquer_futurs=False,
    )
    return bilan["etapes"]


# Référentiel des profils défensifs de garnison (Rareté, nature de la 1ère compétence d'expédition, widget défensif)
PROFILS_GARNISON_HEROS = {
    # --- GEN 1 ---
    "jabel": {"rarete": "Mythique", "skill1": "defensif", "widget_def": True},
    "zoe": {"rarete": "Mythique", "skill1": "mixte", "widget_def": True},
    "helga": {"rarete": "Mythique", "skill1": "offensif", "widget_def": False},
    "saul": {"rarete": "Mythique", "skill1": "mixte", "widget_def": False},
    "amadeus": {"rarete": "Mythique", "skill1": "offensif", "widget_def": False},
    "howard": {"rarete": "Epique", "skill1": "defensif", "widget_def": False},
    "gordon": {"rarete": "Epique", "skill1": "defensif", "widget_def": False},
    "chenko": {"rarete": "Epique", "skill1": "mixte", "widget_def": False},
    "quinn": {"rarete": "Epique", "skill1": "offensif", "widget_def": False},
    # --- GEN 2 ---
    "hilde": {"rarete": "Mythique", "skill1": "defensif", "widget_def": True},
    "marlin": {"rarete": "Mythique", "skill1": "offensif", "widget_def": False},
    # --- GEN 3 ---
    "eric": {"rarete": "Mythique", "skill1": "defensif", "widget_def": True},
    "jaeger": {"rarete": "Mythique", "skill1": "defensif", "widget_def": True},
    "petra": {"rarete": "Mythique", "skill1": "offensif", "widget_def": False},
    # --- GEN 4 ---
    "alcar": {"rarete": "Mythique", "skill1": "defensif", "widget_def": True},
    "margot": {"rarete": "Mythique", "skill1": "defensif", "widget_def": True},
    # --- GEN 5+ ---
    "thrud": {"rarete": "Mythique", "skill1": "defensif", "widget_def": True},
    "long fei": {"rarete": "Mythique", "skill1": "defensif", "widget_def": True},
}


def classer_equipement_garnison(heros_qs) -> dict:
    """
    Prend un QuerySet de HeroJoueur et retourne 3 listes triées (Leader, Equilibre, Joiner)
    en se basant sur le niveau, les étoiles, l'arme exclusive et le kit défensif du héros.
    """
    leaders = []
    equilibres = []
    joiners = []

    poids_skill1 = {"defensif": 1.0, "mixte": 0.75, "offensif": 0.25}
    poids_rarete = {"Mythique": 1.0, "Epique": 0.60, "Rare": 0.30}

    # On filtre uniquement les héros débloqués (etoiles > 0 ou actif)
    for h in heros_qs.filter(etoiles__gt=0):
        cle = h.nom.strip().lower()
        meta = PROFILS_GARNISON_HEROS.get(
            cle, {"rarete": "Mythique", "skill1": "mixte", "widget_def": False}
        )

        # 1. Estimation du niveau de la 1ère compétence d'expédition selon les étoiles
        # (Dans KingShot, les paliers de skills sont débloqués par les étoiles : 1★=niv1 .. 5★=niv5)
        niv_skill_estime = max(1, min(5, int(h.etoiles)))

        # 2. Score JOINER (Soutien de garnison : dépend uniquement du Skill 1)
        score_joiner = round(
            (niv_skill_estime / 5.0) * 100 * poids_skill1.get(meta["skill1"], 0.5), 1
        )

        # 3. Score LEADER (Chef de garnison : Étoiles, Niveau, Arme exclusive, Génération)
        facteur_rarete = poids_rarete.get(meta["rarete"], 0.7)
        facteur_gen = 1.0 + (max(1, h.generation) - 1) * 0.08
        facteur_arme = 1.0 if meta["widget_def"] else 0.35

        pts_etoiles = (min(5.0, float(h.etoiles)) / 5.0) * 45
        pts_niveau = (min(80, int(h.niveau)) / 80.0) * 20
        pts_arme = (min(10, int(h.equipement_exclusif)) / 10.0) * 20 * facteur_arme
        # Bonus issu de tes scores tactiques existants sur HeroJoueur
        pts_tactique = ((h.score_front + h.score_rallye) / 200.0) * 15

        score_leader = round(
            min(
                100.0,
                (pts_etoiles + pts_niveau + pts_arme + pts_tactique)
                * facteur_rarete
                * facteur_gen,
            ),
            1,
        )

        item = {
            "id": h.id,
            "nom": h.nom,
            "classe": h.classe,
            "generation": h.generation,
            "etoiles": h.etoiles,
            "niveau": h.niveau,
            "arme": h.equipement_exclusif,
            "score_leader": score_leader,
            "score_joiner": score_joiner,
        }

        # 4. Répartition dans les 3 catégories
        est_leader = score_leader >= 55.0
        est_joiner = score_joiner >= 60.0

        if est_leader and est_joiner:
            item["conseil_equipement"] = "Set Secondaire / Principal (Polyvalent)"
            equilibres.append(item)
        elif est_leader:
            item["conseil_equipement"] = "Set Prioritaire (Meilleures pièces Mythiques)"
            leaders.append(item)
        elif est_joiner:
            item["conseil_equipement"] = "Aucun équipement requis (Skill 1 uniquement)"
            joiners.append(item)

    # Tri décroissant par performance dans chaque liste
    leaders.sort(key=lambda x: x["score_leader"], reverse=True)
    equilibres.sort(key=lambda x: x["score_leader"] + x["score_joiner"], reverse=True)
    joiners.sort(key=lambda x: x["score_joiner"], reverse=True)

    return {
        "Leader": leaders,
        "Equilibre": equilibres,
        "Joiner": joiners,
    }


def classer_equipement_depuis_fiches(
    fiches: list[dict],
    pieces_list: list[dict] | None = None,
    mode_combat: str = "DEFENSIF",
) -> dict:
    """
    Constitue des escouades complètes (Infanterie / Cavalerie / Archers) selon 3 modes :
    - 'DEFENSIF' : Garnison / Défense de ville (tier_garrison)
    - 'OFFENSIF' : Rallye / Attaque PvP (tier_rally)
    - 'BEAR'     : Chasse à l'Ours & Vikings (tier_bear + Joiners dégâts purs)
    """
    mode = str(mode_combat or "DEFENSIF").strip().upper()
    if mode not in ("DEFENSIF", "OFFENSIF", "BEAR"):
        mode = "DEFENSIF"

    CLASSES_ESCOUADE = ("Infanterie", "Cavalerie", "Archers")
    INDEX_CLASSE = {"Infanterie": 1, "Cavalerie": 2, "Archers": 3}
    poids_tier = {"S+": 1.0, "S": 0.9, "A": 0.72, "B": 0.45, "C": 0.2, "D": 0.0}
    poids_rarete = {"Mythique": 1.0, "Épique": 0.55, "Epique": 0.55, "Rare": 0.25}
    joiners_bear_lower = {j.lower() for j in JOINERS_BEAR_S_PLUS}

    # 1. Analyse des 12 pièces du Set Principal par classe
    sets_principaux = {}
    if pieces_list:
        for cl in CLASSES_ESCOUADE:
            pieces_cl = [p for p in pieces_list if p.get("classe") == cl]
            if pieces_cl:
                pieces_cl.sort(
                    key=lambda x: PRIORITE_PIECES_HERO_GEAR.get(
                        (cl, x["piece"]), {"rang": 99}
                    )["rang"]
                )
                top_piece = pieces_cl[0]
                bonus_top = bonus_stat_hero_gear(
                    top_piece["rarete"],
                    top_piece["niveau_amelioration"],
                    top_piece["niveau_forge"],
                )
                resume_pieces = " · ".join(
                    f"{p['piece'][:3]}. {p['rarete'][0]}{p['niveau_amelioration']}(+{p['niveau_forge']})"
                    for p in pieces_cl
                )
                porteur_actuel = next(
                    (
                        str(p.get("hero_porteur") or "").strip()
                        for p in pieces_cl
                        if str(p.get("hero_porteur") or "").strip()
                    ),
                    "",
                )
                sets_principaux[cl] = {
                    "resume": resume_pieces,
                    "focus": (
                        f"{top_piece['piece']} ({top_piece['rarete']} "
                        f"Niv.{top_piece['niveau_amelioration']} / Forge +{top_piece['niveau_forge']} → +{bonus_top}%)"
                    ),
                    "porteur_actuel": porteur_actuel,
                }

    xp_reforge_dispo = (
        calculer_xp_reforge_recuperable(pieces_list) if pieces_list else 0
    )

    # 2. Calcul des scores selon le mode sélectionné
    actifs = []
    for f in fiches:
        etoiles = float(f.get("etoiles") or 0)
        if not f.get("actif") or etoiles <= 0:
            continue

        nom = str(f.get("nom") or "").strip()
        tier_gar = str(f.get("tier_garrison") or "C").strip().upper()
        tier_ral = str(f.get("tier_rally") or "C").strip().upper()
        tier_bear = str(f.get("tier_bear") or tier_ral).strip().upper()

        mult_gar = poids_tier.get(tier_gar, 0.2)
        mult_ral = poids_tier.get(tier_ral, 0.2)
        mult_bear = poids_tier.get(tier_bear, 0.2)

        rarete = str(f.get("rarete") or "Mythique")
        mult_rarete = poids_rarete.get(rarete, 0.6)
        gen = int(f.get("gen") or 1)
        niveau = int(f.get("niveau") or 1)
        arme = int(f.get("arme") or 0)
        widget_desc = str(f.get("widget") or "").lower()

        if arme <= 0 or "aucun" in widget_desc:
            mult_widget = 0.0
        elif mode == "DEFENSIF":
            # En Garnison : un widget Défensif compte à 100%, un Offensif à 30% (stats de base uniquement)
            mult_widget = 1.0 if "défensif" in widget_desc else 0.30
        elif mode == "OFFENSIF":
            # En Rallye : un widget Offensif compte à 100%, un Défensif à 30%
            mult_widget = 1.0 if "offensif" in widget_desc else 0.30
        else:  # mode == "BEAR"
            # En Bear Hunt : seuls les widgets Offensifs et S+ Bear donnent leur plein potentiel
            mult_widget = 1.0 if ("offensif" in widget_desc or tier_bear == "S+") else 0.25

        progression_skill1 = min(1.0, etoiles / 4.0)
        if mode == "BEAR":
            tier_principal = tier_bear
            label_tier = f"Bear {tier_bear}"
            # Priorité absolue aux Joiners S+ de dégâts (Chenko, Yeonwoo, Amadeus, Amane, Margot...)
            bonus_joiner_bear = 1.25 if nom.lower() in joiners_bear_lower else 0.75
            score_joiner = round(
                min(100.0, progression_skill1 * mult_bear * bonus_joiner_bear * 100), 1
            )
            mult_leader = max(mult_bear, mult_ral * 0.80)
        elif mode == "OFFENSIF":
            tier_principal = tier_ral
            label_tier = f"Ral {tier_ral}"
            score_joiner = round(progression_skill1 * mult_ral * 100, 1)
            mult_leader = max(mult_ral, mult_gar * 0.70)
        else:
            tier_principal = tier_gar
            label_tier = f"Gar {tier_gar}"
            score_joiner = round(progression_skill1 * mult_gar * 100, 1)
            mult_leader = max(mult_gar, mult_ral * 0.75)

        facteur_gen = 1.0 + (gen - 1) * 0.07
        pts_etoiles = (min(5.0, etoiles) / 5.0) * 45
        pts_niveau = (min(100, niveau) / 100.0) * 20
        pts_arme = (min(10, arme) / 10.0) * 35 * mult_widget

        score_leader = round(
            min(
                100.0,
                (pts_etoiles + pts_niveau + pts_arme)
                * mult_rarete
                * mult_leader
                * facteur_gen,
            ),
            1,
        )

        actifs.append(
            {
                "id": f.get("id"),
                "nom": nom,
                "gen": gen,
                "classe": f.get("classe"),
                "rarete": rarete,
                "etoiles": etoiles,
                "etoiles_short": f.get("etoiles_short"),
                "niveau": niveau,
                "arme": arme,
                "tier_garrison": tier_gar,
                "tier_rally": tier_ral,
                "tier_bear": tier_bear,
                "tier_actif": tier_principal,
                "label_tier": label_tier,
                "score_leader": score_leader,
                "score_joiner": score_joiner,
                "est_alternatif": tier_principal not in ("S+", "S"),
            }
        )

    utilises = set()

    # 3. ESCOUADE LEADER -> Trio titulaire (Sets #1, #2, #3)
    leaders = []
    for cl in CLASSES_ESCOUADE:
        candidats_cl = [h for h in actifs if h["classe"] == cl]
        candidats_cl.sort(key=lambda x: x["score_leader"], reverse=True)
        if candidats_cl:
            meilleur = dict(candidats_cl[0])
            num_set = INDEX_CLASSE[cl]
            info_set = sets_principaux.get(cl)
            porteur = info_set["porteur_actuel"] if info_set else ""

            meilleur["set_badge"] = f"Set Principal #{num_set} · {cl}"
            meilleur["set_resume"] = (
                info_set["resume"] if info_set else "4 pièces principales"
            )
            meilleur["set_focus"] = info_set["focus"] if info_set else ""
            meilleur["porteur_actuel"] = porteur
            meilleur["deja_equipe"] = (
                porteur.lower() == meilleur["nom"].lower() if porteur else False
            )

            leaders.append(meilleur)
            utilises.add(meilleur["id"])

    # 4. ESCOUADE ÉQUILIBRÉE -> Trio secondaire de rotation (Sets #4, #5, #6)
    equilibres = []
    for cl in CLASSES_ESCOUADE:
        candidats_cl = [
            h
            for h in actifs
            if h["id"] not in utilises and h["classe"] == cl and h["etoiles"] >= 2.5
        ]
        candidats_cl.sort(
            key=lambda x: x["score_leader"] + x["score_joiner"], reverse=True
        )
        if candidats_cl:
            second = dict(candidats_cl[0])
            num_set = INDEX_CLASSE[cl] + 3
            second["set_badge"] = f"Set Secondaire #{num_set} · {cl}"
            second["set_resume"] = "Pièces de réserve (Ne pas dépenser de Forgehammers)"
            second["set_focus"] = ""
            second["porteur_actuel"] = ""
            second["deja_equipe"] = False

            equilibres.append(second)
            utilises.add(second["id"])

    # 5. JOINERS -> Soutiens de renfort (Chenko, Yeonwoo, Amadeus, Amane, Margot en tête en mode BEAR)
    joiners = []
    for h in actifs:
        if (
            h["id"] not in utilises
            and h["etoiles"] >= 2.5
            and (
                h["tier_actif"] in ("S+", "S", "A", "B")
                or (mode == "BEAR" and h["nom"].lower() in joiners_bear_lower)
            )
        ):
            j = dict(h)
            j["set_badge"] = "Aucun set requis (1er slot renfort)"
            joiners.append(j)
    joiners.sort(key=lambda x: x["score_joiner"], reverse=True)

    return {
        "mode_combat": mode,
        "Leader": leaders,
        "Equilibre": equilibres,
        "Joiner": joiners,
        "xp_reforge_dispo": xp_reforge_dispo,
    }

def analyser_hero_drill_camp(heros_qs, tc_niveau: int = 30) -> dict:
    """
    Identifie les 5 Instructeurs du Hero Drill Camp (top 5 niveaux manuels),
    calcule le niveau synchronisé gratuit (= min des 5 instructeurs) et détecte
    les héros en Drill Slot qui gaspillent de l'EXP manuelle (éligibles à Level Reset).
    """
    tous = list(heros_qs)
    if not tous:
        return {
            "instructeurs": [],
            "niveau_drill_sync": 1,
            "slots_debloques": 5,
            "heros_a_reset": [],
            "conseil": "Ajoutez vos héros pour activer l'analyse du Hero Drill Camp.",
        }

    # Trie par niveau décroissant puis par étoiles/génération pour identifier les 5 instructeurs
    tries = sorted(
        tous,
        key=lambda h: (int(h.niveau or 1), float(h.etoiles or 0.0), int(h.generation or 1)),
        reverse=True,
    )
    instructeurs = tries[:5]
    autres = tries[5:]
    niveau_sync = min(int(h.niveau or 1) for h in instructeurs) if instructeurs else 1

    # Slots débloqués selon le niveau du Centre-Ville (5 au départ jusqu'à 20+ à TC 30)
    tc = max(1, int(tc_niveau or 1))
    slots_debloques = 5 if tc < 10 else min(25, 5 + ((tc - 8) // 2) * 2)

    # Tout héros hors Top 5 ayant un niveau manuel > 1 peut être réinitialisé (Level Reset)
    # pour récupérer 100% de son EXP et la concentrer sur les 5 Instructeurs
    heros_a_reset = [
        {"id": h.id, "nom": h.nom, "niveau": int(h.niveau or 1)}
        for h in autres
        if int(h.niveau or 1) > 1 and int(h.niveau or 1) < niveau_sync
    ]

    if heros_a_reset:
        noms_r = ", ".join(f"{h['nom']} (Niv.{h['niveau']})" for h in heros_a_reset[:4])
        conseil = (
            f"♻️ Optimisation EXP : Utilisez 'Level Resets' sur {noms_r} pour récupérer 100% "
            f"de leur EXP, puis placez-les en Drill Slot (ils passeront automatiquement Niv. {niveau_sync}) !"
        )
    elif niveau_sync >= 80:
        conseil = (
            f"🏆 Vos 5 Instructeurs sont Niv. {niveau_sync} Max : tous les héros placés dans vos "
            f"{slots_debloques} Drill Slots sont gratuitement Niv. {niveau_sync} !"
        )
    else:
        conseil = (
            f"🎯 Concentrez 100% de votre EXP Héros uniquement sur vos 5 Instructeurs "
            f"({', '.join(h.nom for h in instructeurs)}) pour monter tous vos Drill Slots au Niv. {niveau_sync}+."
        )

    return {
        "instructeurs": [
            {
                "id": h.id,
                "nom": h.nom,
                "classe": h.classe,
                "niveau": int(h.niveau or 1),
                "etoiles": float(h.etoiles or 0.0),
            }
            for h in instructeurs
        ],
        "niveau_drill_sync": niveau_sync,
        "slots_debloques": slots_debloques,
        "heros_a_reset": heros_a_reset,
        "conseil": conseil,
    }
