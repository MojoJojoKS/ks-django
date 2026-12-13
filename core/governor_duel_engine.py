META_GOVERNOR_DUEL_PAR_GEN = {
    3: {
        "cavalerie": {
            "ratio": "50/20/30",
            "meta_trio": "Meilleurs héros Inf / Cav / Arc disponibles",
            "conseil": "Avant la Gen 4 (Alcar & Margot), jouez trois escouades équilibrées en 50/20/30.",
        },
        "archers": {
            "ratio": "50/20/30",
            "meta_trio": "Howard ou Helga / Petra ou Jabel / Saul",
            "conseil": "Répartissez vos 3 meilleurs trios Inf/Cav/Arc sur les 3 escouades.",
        },
        "equilibree": {
            "ratio": "50/20/30",
            "meta_trio": "Meilleurs héros restants (1 Inf + 1 Cav + 1 Arc)",
            "conseil": "Aucune classe à 0% en Gen 1–3 : chaque héros équipé apporte ses statistiques.",
        },
    },
    4: {
        "cavalerie": {
            "ratio": "60/40/0",
            "meta_trio": "Alcar / Margot / Saul (ou Jaeger)",
            "conseil": "Margot découpe les Archers ennemis. Ne mettez PAS votre meilleur équipement sur Saul (0% Archers).",
        },
        "archers": {
            "ratio": "49/2/49",
            "meta_trio": "Amadeus ou Long Fei / Petra (ou Hilde 4★+) / Rosa",
            "conseil": "49/2/49 : les 2% de Cavalerie déclenchent les compétences de Petra/Hilde tout en laissant le héros Cavalerie sans équipement.",
        },
        "equilibree": {
            "ratio": "50/20/30",
            "meta_trio": "Meilleurs héros restants (ex: Howard / Jabel / Quinn)",
            "conseil": "Escouade polyvalente à sacrifier contre la plus grosse escouade adverse.",
        },
    },
    5: {
        "cavalerie": {
            "ratio": "60/40/0",
            "meta_trio": "Alcar / Margot / Saul",
            "conseil": "Build Spender Cavalerie : nécessite de solides stats et équipements Cavalerie sur Margot.",
        },
        "archers": {
            "ratio": "50/0/50",
            "meta_trio": "Amadeus ou Long Fei / Petra / Rosa",
            "conseil": "Build roi F2P (Roulette) : Long Fei / Petra / Rosa en 50/0/50 avec vos meilleurs équipements Inf & Arc.",
        },
        "equilibree": {
            "ratio": "50/15/35",
            "meta_trio": "Long Fei / Thrud / Rosa ou Vivian",
            "conseil": "Gardez au moins 10–15% de Cavalerie si vous déployez Thrud pour activer ses compétences.",
        },
    },
    6: {
        "cavalerie": {
            "ratio": "60/40/0",
            "meta_trio": "Triton / Sophia / Marlin",
            "conseil": "Triton verrouille la ligne de front à 60% Infanterie pendant que Sophia perce en Cavalerie.",
        },
        "archers": {
            "ratio": "48/4/48",
            "meta_trio": "Triton / Petra / Yang",
            "conseil": "4% de Cavalerie suffisent pour déclencher les synergies tout en maximisant Triton et Yang.",
        },
        "equilibree": {
            "ratio": "50/15/35",
            "meta_trio": "Triton / Thrud / Yang (ou restants)",
            "conseil": "Escouade tampon pour absorber le pic de puissance adverse.",
        },
    },
    7: {
        "cavalerie": {
            "ratio": "60/40/0",
            "meta_trio": "Charles ou Triton / Sophia / Wee & Woo",
            "conseil": "Wee & Woo apportent des buffs globaux sans nécessiter d'Archers sur le terrain.",
        },
        "archers": {
            "ratio": "50/0/50",
            "meta_trio": "Charles ou Triton / Ava / Yang",
            "conseil": "Ava remplace Petra sur l'escouade Archers principale.",
        },
        "equilibree": {
            "ratio": "50/20/30",
            "meta_trio": "Meilleurs héros restants (1 Inf + 1 Cav + 1 Arc)",
            "conseil": "Formation équilibrée impossible à contrer d'un seul bloc.",
        },
    },
    8: {
        "cavalerie": {
            "ratio": "60/40/0",
            "meta_trio": "Charles / Liz ou Sophia / Wee & Woo",
            "conseil": "Liz buffe exclusivement la Cavalerie : réservez-la à l'escouade 60/40/0.",
        },
        "archers": {
            "ratio": "50/0/50",
            "meta_trio": "Charles ou Triton / Ava / Luna ou Yang",
            "conseil": "Luna remplace Yang dès qu'elle atteint un niveau d'étoiles et d'arme exclusive équivalent.",
        },
        "equilibree": {
            "ratio": "50/20/30",
            "meta_trio": "Meilleurs héros restants (1 Inf + 1 Cav + 1 Arc)",
            "conseil": "Utilisez cette escouade en appât contre l'escouade n°1 de l'adversaire.",
        },
    },
}

RECOMPENSES_GOVERNOR_DUEL = (
    (
        "1er",
        "1 000",
        "10 Éclats Mythiques Gén.",
        "20× 1h",
        "2 Composants Déco Mythiques + 1 Plan Merveille",
    ),
    ("2e", "800", "8 Éclats Mythiques Gén.", "18× 1h", "2 Composants Déco Mythiques"),
    ("3e", "600", "6 Éclats Mythiques Gén.", "15× 1h", "1 Composant Déco Mythique"),
    ("4e – 6e", "400", "4 Éclats Mythiques Gén.", "12× 1h", "—"),
    ("7e – 10e", "300", "2 Éclats Mythiques Gén.", "10× 1h", "—"),
    ("11e – 20e", "200", "1 Éclat Mythique Gén.", "6× 1h", "—"),
    ("21e +", "100", "—", "2× 1h", "—"),
)

CHECKLIST_GOVERNOR_DUEL = (
    "Dimanche (TC 30+) : s'inscrire ET sauvegarder immédiatement ses 3 escouades (sans escouades sauvegardées, l'inscription est annulée).",
    "Ne claquez aucun buff de ville ni compétence active de familier avant vos duels : seule la progression permanente de votre compte s'applique.",
    "Ne mettez aucun Set Principal sur le héros de la classe à 0% ou 2% (ex: Petra/Hilde en 49/2/49 ou Saul/Jaeger en 60/40/0).",
    "Chaque jour (Lundi–Samedi dès 01:00 UTC) : jouer les 10 défis quotidiens (5 défis = 1 Éclat Mythique garanti en palier).",
    "Avant chaque duel : lire les 3 puissances adverses et placer votre escouade Appât face à leur plus forte (objectif 2–1 = 2 pts).",
    "Gestion du Tiebreak : si vous êtes à égalité de points au classement et qu'un adversaire est imbattable (0–3), passez le combat pour ne pas alourdir vos pertes simulées.",
    "Utilisez uniquement des héros à compétences d'Expédition de combat (Mythiques ou Épiques) : écartez Diana et les héros Bleus (récolte).",
)


from core.gear_engine import bonus_stat_hero_gear
from core.hero_engine import CATALOGUE_37_HEROS

_INDEX_37_GD = {h["nom"].strip().lower(): h for h in CATALOGUE_37_HEROS}
_POIDS_TIER_GD = {"S+": 1.25, "S": 1.15, "A": 1.0, "B": 0.85, "C": 0.7, "D": 0.55}

def _normaliser_classe_gd(classe_brut: str) -> str:
    val = (classe_brut or "").strip().lower()
    if "cav" in val:
        return "Cavalerie"
    if "arc" in val or "tir" in val:
        return "Archers"
    return "Infanterie"


def _piocher_trio_distinct(pool_par_classe: dict[str, list[dict]]) -> list[dict]:
    """Pioche 1 Infanterie, 1 Cavalerie et 1 Archers parmi les meilleurs disponibles de chaque classe."""
    trio = []
    for cl in ("Infanterie", "Cavalerie", "Archers"):
        if pool_par_classe[cl]:
            trio.append(pool_par_classe[cl].pop(0))
    return trio


def _analyser_gear_par_hero(hero_gear_qs) -> dict[str, dict]:
    """Agrège les pièces PieceHeroGear équipées par chaque hero_porteur."""
    par_porteur: dict[str, dict] = {}
    if hero_gear_qs is None:
        return par_porteur

    for p in hero_gear_qs:
        porteur = str(getattr(p, "hero_porteur", "") or "").strip()
        if not porteur:
            continue
        cle = porteur.lower()
        entry = par_porteur.setdefault(
            cle,
            {
                "nom_porteur": porteur,
                "nb_pieces": 0,
                "bonus_total_pct": 0.0,
                "pieces_txt": [],
            },
        )
        bonus_p = bonus_stat_hero_gear(
            rarete=getattr(p, "rarete", "Épique"),
            niveau=int(getattr(p, "niveau_amelioration", 0) or 0),
            niveau_forge=int(getattr(p, "niveau_forge", 0) or 0),
        )
        entry["nb_pieces"] += 1
        entry["bonus_total_pct"] = round(entry["bonus_total_pct"] + bonus_p, 1)
        entry["pieces_txt"].append(
            f"{p.piece[:3]}. {p.rarete[0]}{p.niveau_amelioration}(+{p.niveau_forge})"
        )

    return par_porteur


def _score_heros_gd(h, gear_info: dict | None = None) -> float:
    nom_clean = str(getattr(h, "nom", "") or "").strip()
    meta = _INDEX_37_GD.get(nom_clean.lower(), {})

    etoiles = float(getattr(h, "etoiles", 0) or 0)
    niveau = int(getattr(h, "niveau", 0) or 0)
    arme_excl = int(getattr(h, "equipement_exclusif", 0) or 0)
    generation = int(meta.get("gen") or getattr(h, "generation", 1) or 1)
    rarete = meta.get("rarete", "Mythique")

    # Pondération rôle combat (Rally / Garnison) et widget réel
    best_tier = max(
        _POIDS_TIER_GD.get(meta.get("rally", "B"), 0.85),
        _POIDS_TIER_GD.get(meta.get("garrison", "B"), 0.85),
    )
    widget_desc = str(meta.get("widget", "Aucun"))
    mult_arme = 45_000 if (arme_excl > 0 and "Aucun" not in widget_desc) else 10_000
    bonus_rarete = 160_000 if rarete == "Mythique" else 0
    bonus_gear = (gear_info["bonus_total_pct"] * 1_800) if gear_info else 0

    return round(
        (
            bonus_rarete
            + (etoiles * 100_000)
            + (arme_excl * mult_arme)
            + (niveau * 1_000)
            + (generation * 12_000)
            + bonus_gear
        )
        * best_tier,
        1,
    )


def generer_composition_governor_duel(
    heros_qs=None,
    hero_gear_qs=None,
    gen_actuelle: int = 5,
    profil: str = "F2P",
) -> dict:
    """
    Génère les 3 escouades recommandées pour Governor Duel en intégrant :
    - Le référentiel complet des 37 héros (rareté, génération, tiers Rally/Garnison, widgets)
    - Les équipements PieceHeroGear réellement attribués (hero_porteur)
    - La détection automatique d'équipement gaspillé sur une classe à 0% de troupes.
    """
    gen_cle = max(3, min(8, int(gen_actuelle or 5)))
    meta_gen = META_GOVERNOR_DUEL_PAR_GEN[gen_cle]
    est_f2p = (profil or "F2P").upper() == "F2P"
    gear_par_hero = _analyser_gear_par_hero(hero_gear_qs)

    pool_par_classe: dict[str, list[dict]] = {
        "Infanterie": [],
        "Cavalerie": [],
        "Archers": [],
    }

    HEROS_EXCLUS_DUEL = {"diana", "forrest", "seth", "edwin", "olive"}

    if heros_qs is not None:
        for h in heros_qs:
            if not getattr(h, "actif", True):
                continue
            etoiles = float(getattr(h, "etoiles", 0) or 0)
            if etoiles <= 0:
                continue

            nom_clean = h.nom.strip()
            meta = _INDEX_37_GD.get(nom_clean.lower(), {})
            rarete = meta.get("rarete", "Mythique")

            # Exclut Diana et les héros Rares (Bleus) : compétences non-combat (récolte / chasse)
            if nom_clean.lower() in HEROS_EXCLUS_DUEL or rarete == "Rare":
                continue

            cl = _normaliser_classe_gd(meta.get("classe") or getattr(h, "classe", ""))
            g_info = gear_par_hero.get(nom_clean.lower())

            pool_par_classe[cl].append(
                {
                    "id": getattr(h, "id", None),
                    "nom": nom_clean,
                    "classe": cl,
                    "rarete": meta.get("rarete", "Mythique"),
                    "etoiles": etoiles,
                    "niveau": int(getattr(h, "niveau", 0) or 0),
                    "equipement_exclusif": int(getattr(h, "equipement_exclusif", 0) or 0),
                    "generation": int(meta.get("gen") or getattr(h, "generation", 1) or 1),
                    "gear_info": g_info,
                    "a_du_gear": g_info is not None and g_info["nb_pieces"] > 0,
                    "score": _score_heros_gd(h, gear_info=g_info),
                }
            )

    # 1. Tri par puissance intrinsèque du héros (indépendant du set actuellement équipé)
    # pour que ton meilleur trio reste toujours affecté à ton Escouade Principale !
    for cl in pool_par_classe:
        pool_par_classe[cl].sort(
            key=lambda x: (_score_heros_gd(
                type("H", (), {
                    "nom": x["nom"],
                    "etoiles": x["etoiles"],
                    "niveau": x["niveau"],
                    "equipement_exclusif": x["equipement_exclusif"],
                    "generation": x["generation"],
                })(),
                gear_info=None,
            ), x["etoiles"]),
            reverse=True,
        )


    def _verifier_alertes_stuff(trio: list[dict], ratio_str: str) -> list[str]:
        """Vérifie si un héros équipé d'un set principal est sur une classe à 0% de troupes."""
        alertes = []
        parts = [int(x) for x in ratio_str.split("/") if x.isdigit()]
        if len(parts) != 3:
            return alertes
        pct_par_classe = {
            "Infanterie": parts[0],
            "Cavalerie": parts[1],
            "Archers": parts[2],
        }
        for h_item in trio:
            pct_cl = pct_par_classe.get(h_item["classe"], 0)
            if pct_cl <= 2 and h_item.get("a_du_gear"):
                alertes.append(
                    f"⚠️ {h_item['nom']} porte {h_item['gear_info']['nb_pieces']} pièce(s) (+{h_item['gear_info']['bonus_total_pct']}%) mais {h_item['classe']} est à 0% dans cette escouade !"
                )
        return alertes

    if est_f2p:
        trio_archers = _piocher_trio_distinct(pool_par_classe)
        trio_equilibree = _piocher_trio_distinct(pool_par_classe)
        trio_cavalerie = _piocher_trio_distinct(pool_par_classe)
        ratio_cav = "50/20/30" if gen_cle < 4 else meta_gen["cavalerie"]["ratio"]

        escouades = [
            {
                "id_escouade": "equilibree",
                "ordre_defaut": 1,
                "badge": "🛡️ Appât (1ère ligne par défaut)",
                "titre": "Escouade Équilibrée · Contrôle",
                "ratio": meta_gen["equilibree"]["ratio"],
                "priorite_stuff": "Set d'équipement #3 (restes)",
                "heros_roster": trio_equilibree,
                "meta_trio": meta_gen["equilibree"]["meta_trio"],
                "conseil": "Placée en 1er par défaut (Weakest-First) pour absorber la meilleure escouade adverse.",
                "alertes_gear": _verifier_alertes_stuff(trio_equilibree, meta_gen["equilibree"]["ratio"]),
                "peut_equiper_set_principal": False,
            },
            {
                "id_escouade": "archers",
                "ordre_defaut": 2,
                "badge": "🏹 Escouade Principale F2P (Set #1)",
                "titre": "Escouade Archers · Spécialisée",
                "ratio": meta_gen["archers"]["ratio"],
                "priorite_stuff": "Meilleur équipement Infanterie & Archers (0% Cav -> ne pas équiper le slot Cav)",
                "heros_roster": trio_archers,
                "meta_trio": meta_gen["archers"]["meta_trio"],
                "conseil": meta_gen["archers"]["conseil"],
                "alertes_gear": _verifier_alertes_stuff(trio_archers, meta_gen["archers"]["ratio"]),
                "peut_equiper_set_principal": True,
            },
            {
                "id_escouade": "cavalerie",
                "ordre_defaut": 3,
                "badge": "⚔️ Escouade Secondaire (Set #2)",
                "titre": "Escouade Cavalerie / Polyvalente",
                "ratio": ratio_cav,
                "priorite_stuff": "Set d'équipement #2 (si 60/40/0, ne pas équiper le slot Archers ; sinon jouer 50/20/30)",
                "heros_roster": trio_cavalerie,
                "meta_trio": meta_gen["cavalerie"]["meta_trio"],
                "conseil": "En F2P sans Margot étoilée, passez cette escouade en 50/20/30 pour plus de régularité.",
                "alertes_gear": _verifier_alertes_stuff(trio_cavalerie, ratio_cav),
                "peut_equiper_set_principal": False,
            },
        ]
    else:
        trio_cavalerie = _piocher_trio_distinct(pool_par_classe)
        trio_archers = _piocher_trio_distinct(pool_par_classe)
        trio_equilibree = _piocher_trio_distinct(pool_par_classe)

        escouades = [
            {
                "id_escouade": "equilibree",
                "ordre_defaut": 1,
                "badge": "🛡️ Appât (1ère ligne par défaut)",
                "titre": "Escouade Équilibrée · Contrôle",
                "ratio": meta_gen["equilibree"]["ratio"],
                "priorite_stuff": "Set d'équipement #3 (restes)",
                "heros_roster": trio_equilibree,
                "meta_trio": meta_gen["equilibree"]["meta_trio"],
                "conseil": "Placée en 1er par défaut (Weakest-First) contre le leader adverse.",
                "alertes_gear": _verifier_alertes_stuff(trio_equilibree, meta_gen["equilibree"]["ratio"]),
                "peut_equiper_set_principal": False,
            },
            {
                "id_escouade": "cavalerie",
                "ordre_defaut": 2,
                "badge": "🐎 Escouade Cavalerie (Set #1)",
                "titre": "Escouade Cavalerie · Percée",
                "ratio": meta_gen["cavalerie"]["ratio"],
                "priorite_stuff": "Meilleur équipement Infanterie & Cavalerie (0% Arc -> laisser Saul sans gros stuff)",
                "heros_roster": trio_cavalerie,
                "meta_trio": meta_gen["cavalerie"]["meta_trio"],
                "conseil": meta_gen["cavalerie"]["conseil"],
                "alertes_gear": _verifier_alertes_stuff(trio_cavalerie, meta_gen["cavalerie"]["ratio"]),
                "peut_equiper_set_principal": True,
            },
            {
                "id_escouade": "archers",
                "ordre_defaut": 3,
                "badge": "🏹 Escouade Archers (Set #2)",
                "titre": "Escouade Archers · Dégâts",
                "ratio": meta_gen["archers"]["ratio"],
                "priorite_stuff": "Set d'équipement #2 Infanterie & Archers (0% Cav -> laisser Petra sans gros stuff)",
                "heros_roster": trio_archers,
                "meta_trio": meta_gen["archers"]["meta_trio"],
                "conseil": meta_gen["archers"]["conseil"],
                "alertes_gear": _verifier_alertes_stuff(trio_archers, meta_gen["archers"]["ratio"]),
                "peut_equiper_set_principal": False,
            },
        ]

    # Porteurs actuels des 3 Sets Principaux dans PieceHeroGear
    porteurs_actuels = {}
    if hero_gear_qs is not None:
        for cl in ("Infanterie", "Cavalerie", "Archers"):
            p_cl = next(
            (p for p in hero_gear_qs if p.classe == cl and str(p.hero_porteur or "").strip()),
            None,
            )
            porteurs_actuels[cl] = p_cl.hero_porteur if p_cl else None

        # 2. Attribution explicite des Sets Principaux (#1) et Secondaires (#2 / #3)
    for esc in escouades:
        parts = [int(x) for x in esc["ratio"].split("/") if x.isdigit()]
        pct_map = {
            "Infanterie": parts[0] if len(parts) == 3 else 50,
            "Cavalerie": parts[1] if len(parts) == 3 else 20,
            "Archers": parts[2] if len(parts) == 3 else 30,
        }
        ordre = esc["ordre_defaut"]

        for h_item in esc["heros_roster"]:
            cl = h_item["classe"]
            if pct_map.get(cl, 0) == 0:
                h_item["badge_set_recommande"] = "🚫 Laisser nu (0% troupe)"
                h_item["est_set_secondaire"] = False
            elif h_item.get("a_du_gear"):
                h_item["badge_set_recommande"] = f"🗡️ Set Principal ({h_item['gear_info']['nb_pieces']}p · +{h_item['gear_info']['bonus_total_pct']}%)"
                h_item["est_set_secondaire"] = False
            elif ordre == 2:
                h_item["badge_set_recommande"] = f"👑 Set Principal #1 ({cl[:3]})"
                h_item["est_set_secondaire"] = False
            elif ordre == 3:
                h_item["badge_set_recommande"] = f"🛡️ Set Secondaire #2 ({cl[:3]} · sans Hammers)"
                h_item["est_set_secondaire"] = True
            else:
                h_item["badge_set_recommande"] = f"📦 Set #3 / Restes ({cl[:3]})"
                h_item["est_set_secondaire"] = True

        # Estimation réaliste de la puissance de l'escouade (en Millions) pour pré-remplir le Solveur 3v3
        base_compte_m = 85.0 + (gen_cle * 12.0)
        bonus_heros_m = sum(
            (h["etoiles"] * 4.2) + (h["equipement_exclusif"] * 1.8) + (h["niveau"] * 0.12)
            for h in esc["heros_roster"]
        )
        bonus_gear_m = sum(
            (h["gear_info"]["bonus_total_pct"] * 0.08) if h.get("a_du_gear") else (12.0 if h.get("est_set_secondaire") else 4.0)
            for h in esc["heros_roster"]
        )
        esc["puissance_estimee_m"] = round(base_compte_m + bonus_heros_m + bonus_gear_m, 1)


    return {
        "gen_actuelle": gen_cle,
        "profil": "F2P" if est_f2p else "SPENDER",
        "escouades": escouades,
        "porteurs_actuels": porteurs_actuels,
        "recompenses": RECOMPENSES_GOVERNOR_DUEL,
        "checklist": CHECKLIST_GOVERNOR_DUEL,
    }