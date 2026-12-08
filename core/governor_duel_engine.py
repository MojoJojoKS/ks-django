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
            "ratio": "50/0/50",
            "meta_trio": "Amadeus (ou Alcar) / Petra / Rosa",
            "conseil": "Petra apporte tous ses passifs même à 0% Cavalerie. Équipez en priorité Infanterie et Archers.",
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
    "Dimanche (TC 30+) : s'inscrire ET enregistrer immédiatement ses 3 escouades (sans escouades sauvegardées, l'inscription est annulée).",
    "Vérifier qu'aucun set d'équipement principal n'est équipé sur le héros dont la troupe est à 0% (ex: Saul en 60/40/0 ou Petra en 50/0/50).",
    "Chaque jour (Lundi–Samedi dès 01:00 UTC) : jouer les 10 défis quotidiens (5 défis = 1 Éclat Mythique garanti en palier).",
    "Avant chaque duel : lire les 3 puissances adverses et glisser sa plus faible escouade face à leur plus forte (objectif 2–1 = 2 pts).",
    "Éviter les combats perdus d'avance si vous êtes à égalité de points : les troupes éliminées départagent les ex æquo au classement.",
)


def _normaliser_classe_gd(classe_brut: str) -> str:
    val = (classe_brut or "").strip().lower()
    if "cav" in val:
        return "Cavalerie"
    if "arc" in val or "tir" in val:
        return "Archers"
    return "Infanterie"


def _score_heros_gd(h) -> float:
    etoiles = float(getattr(h, "etoiles", 0) or 0)
    niveau = int(getattr(h, "niveau", 0) or 0)
    arme_excl = int(getattr(h, "equipement_exclusif", 0) or 0)
    generation = int(getattr(h, "generation", 1) or 1)
    score_combat = (
        int(getattr(h, "score_front", 0) or 0)
        + int(getattr(h, "score_back", 0) or 0)
        + int(getattr(h, "score_rallye", 0) or 0)
    )
    return (
        (etoiles * 100_000)
        + (arme_excl * 25_000)
        + (niveau * 1_000)
        + (generation * 5_000)
        + (score_combat * 100)
    )


def _piocher_trio_distinct(pool_par_classe: dict[str, list[dict]]) -> list[dict]:
    """Pioche 1 Infanterie, 1 Cavalerie et 1 Archers parmi les meilleurs disponibles de chaque classe."""
    trio = []
    for cl in ("Infanterie", "Cavalerie", "Archers"):
        if pool_par_classe[cl]:
            trio.append(pool_par_classe[cl].pop(0))
    return trio


def generer_composition_governor_duel(
    heros_qs=None,
    gen_actuelle: int = 5,
    profil: str = "F2P",
) -> dict:
    """
    Génère les 3 escouades recommandées pour Governor Duel (Archers 50/0/50, Cavalerie 60/40/0,
    Équilibrée 50/20/30) à partir du roster HeroJoueur (actif=True) et de la génération du royaume.
    """
    gen_cle = max(3, min(8, int(gen_actuelle or 5)))
    meta_gen = META_GOVERNOR_DUEL_PAR_GEN[gen_cle]
    est_f2p = (profil or "F2P").upper() == "F2P"

    pool_par_classe: dict[str, list[dict]] = {
        "Infanterie": [],
        "Cavalerie": [],
        "Archers": [],
    }

    if heros_qs is not None:
        for h in heros_qs:
            if not getattr(h, "actif", True):
                continue
            cl = _normaliser_classe_gd(getattr(h, "classe", ""))
            pool_par_classe[cl].append(
                {
                    "nom": h.nom.strip(),
                    "classe": cl,
                    "etoiles": float(getattr(h, "etoiles", 0) or 0),
                    "niveau": int(getattr(h, "niveau", 0) or 0),
                    "equipement_exclusif": int(
                        getattr(h, "equipement_exclusif", 0) or 0
                    ),
                    "generation": int(getattr(h, "generation", 1) or 1),
                    "score": _score_heros_gd(h),
                }
            )

    for cl in pool_par_classe:
        pool_par_classe[cl].sort(key=lambda x: (x["score"], x["etoiles"]), reverse=True)

    # Ordre d'attribution des meilleurs héros selon le profil :
    # - F2P : Escouade Archers (50/0/50) en priorité (héros Roulette), puis Équilibrée, puis Cavalerie
    # - Spender : Escouade Cavalerie (60/40/0) et Archers (50/0/50) en tête, puis Équilibrée
    if est_f2p:
        trio_archers = _piocher_trio_distinct(pool_par_classe)
        trio_equilibree = _piocher_trio_distinct(pool_par_classe)
        trio_cavalerie = _piocher_trio_distinct(pool_par_classe)

        escouades = [
            {
                "ordre_defaut": 1,
                "badge": "🛡️ Appât (1ère ligne par défaut)",
                "titre": "Escouade Équilibrée · Contrôle",
                "ratio": meta_gen["equilibree"]["ratio"],
                "priorite_stuff": "Set d'équipement #3 (restes)",
                "heros_roster": trio_equilibree,
                "meta_trio": meta_gen["equilibree"]["meta_trio"],
                "conseil": "Placée en 1er par défaut (Weakest-First) pour absorber la meilleure escouade adverse.",
            },
            {
                "ordre_defaut": 2,
                "badge": "🏹 Escouade Principale F2P (Set #1)",
                "titre": "Escouade Archers · Spécialisée",
                "ratio": meta_gen["archers"]["ratio"],
                "priorite_stuff": "Meilleur équipement Infanterie & Archers (0% Cav -> ne pas équiper le slot Cav)",
                "heros_roster": trio_archers,
                "meta_trio": meta_gen["archers"]["meta_trio"],
                "conseil": meta_gen["archers"]["conseil"],
            },
            {
                "ordre_defaut": 3,
                "badge": "⚔️ Escouade Secondaire (Set #2)",
                "titre": "Escouade Cavalerie / Polyvalente",
                "ratio": "50/20/30" if gen_cle < 4 else meta_gen["cavalerie"]["ratio"],
                "priorite_stuff": "Set d'équipement #2 (si 60/40/0, ne pas équiper le slot Archers ; sinon jouer 50/20/30)",
                "heros_roster": trio_cavalerie,
                "meta_trio": meta_gen["cavalerie"]["meta_trio"],
                "conseil": "En F2P sans Margot étoilée, passez cette escouade en 50/20/30 pour plus de régularité.",
            },
        ]
    else:
        trio_cavalerie = _piocher_trio_distinct(pool_par_classe)
        trio_archers = _piocher_trio_distinct(pool_par_classe)
        trio_equilibree = _piocher_trio_distinct(pool_par_classe)

        escouades = [
            {
                "ordre_defaut": 1,
                "badge": "🛡️ Appât (1ère ligne par défaut)",
                "titre": "Escouade Équilibrée · Contrôle",
                "ratio": meta_gen["equilibree"]["ratio"],
                "priorite_stuff": "Set d'équipement #3 (restes)",
                "heros_roster": trio_equilibree,
                "meta_trio": meta_gen["equilibree"]["meta_trio"],
                "conseil": "Placée en 1er par défaut (Weakest-First) contre le leader adverse.",
            },
            {
                "ordre_defaut": 2,
                "badge": "🐎 Escouade Cavalerie (Set #1)",
                "titre": "Escouade Cavalerie · Percée",
                "ratio": meta_gen["cavalerie"]["ratio"],
                "priorite_stuff": "Meilleur équipement Infanterie & Cavalerie (0% Arc -> laisser Saul sans gros stuff)",
                "heros_roster": trio_cavalerie,
                "meta_trio": meta_gen["cavalerie"]["meta_trio"],
                "conseil": meta_gen["cavalerie"]["conseil"],
            },
            {
                "ordre_defaut": 3,
                "badge": "🏹 Escouade Archers (Set #2)",
                "titre": "Escouade Archers · Dégâts",
                "ratio": meta_gen["archers"]["ratio"],
                "priorite_stuff": "Set d'équipement #2 Infanterie & Archers (0% Cav -> laisser Petra sans gros stuff)",
                "heros_roster": trio_archers,
                "meta_trio": meta_gen["archers"]["meta_trio"],
                "conseil": meta_gen["archers"]["conseil"],
            },
        ]

    return {
        "gen_actuelle": gen_cle,
        "profil": "F2P" if est_f2p else "SPENDER",
        "escouades": escouades,
        "recompenses": RECOMPENSES_GOVERNOR_DUEL,
        "checklist": CHECKLIST_GOVERNOR_DUEL,
    }
