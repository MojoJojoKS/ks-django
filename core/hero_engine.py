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

    return {
        "fiches": fiches,
        "nb_actifs": sum(1 for f in fiches if f["actif"]),
        "nb_alertes_bear": sum(1 for f in fiches if f["alerte_bear_4s"]),
        "etapes": etapes,
        "premiere_etape": etapes[0] if etapes else None,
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
            candidats.append((note, gen, etoiles, nom))
        if not candidats:
            return "À définir"
        candidats.sort(reverse=True)
        return candidats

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
