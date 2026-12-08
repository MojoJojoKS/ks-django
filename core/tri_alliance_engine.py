PHASES_TRI_ALLIANCE = (
    {
        "minutes": "Min 0 – 3 (3 min)",
        "titre": "Phase 1 · Préparation & Marquage",
        "couleur": "sky",
        "actions": (
            "Placer les marqueurs sur les voies et les 3 premiers objectifs.",
            "Confirmer le Lead Caller, le Backup Caller et les rotations Garnison / Temple.",
            "Rappeler toutes les troupes en ville et vérifier les 3 presets d'escouades.",
        ),
    },
    {
        "minutes": "Min 3 – 20 (17 min)",
        "titre": "Phase 2 · Seize & Conquer",
        "couleur": "emerald",
        "actions": (
            "Capturer le 1er bâtiment assigné sans diviser le groupe de voie.",
            "Sécuriser les Transit Hubs et les routes menant au centre (Garnisons encore sous bouclier).",
            "Ne jamais poursuivre un ennemi isolé : économiser l'énergie pour les bâtiments.",
        ),
    },
    {
        "minutes": "Min 20 – 40 (20 min)",
        "titre": "Phase 3 · Garrison Occupation (1 800 pts/min)",
        "couleur": "amber",
        "actions": (
            "Ouverture des Garnisons à la 20e minute : tenir la vôtre et attaquer uniquement sur appel coordonné.",
            "Rotation Conscript : les joueurs Support couvrent la voie pendant que les Lane Anchors soignent.",
            "Regroupement avant la 40e minute en préservant la route vers le centre.",
        ),
    },
    {
        "minutes": "Min 40 – 60 (20 min)",
        "titre": "Phase 4 · Temple Onslaught (+50 000 pts 1ère capture)",
        "couleur": "rose",
        "actions": (
            "Impact simultané à l'ouverture (40e min) pour décrocher le bonus de 1ère capture (+50 000 pts).",
            "Maintenir le contrôle (+1 800 pts/min) en défendant les Transit Hubs qui alimentent le Temple.",
            "Si pris par l'ennemi en premier : préparer une reprise groupée (les points par minute restent décisifs).",
        ),
    },
)

GUIDE_3_ESCOUADES = (
    {
        "num": 1,
        "nom": "Escouade #1 · Combat Principal (Pression & Temple)",
        "role": "Vos meilleurs héros et votre meilleur ratio combat pour prendre et tenir les Garnisons / Temple.",
    },
    {
        "num": 2,
        "nom": "Escouade #2 · Soutien & Renfort de Voie",
        "role": "Escouade solide destinée à renforcer les Lane Anchors et absorber les vagues.",
    },
    {
        "num": 3,
        "nom": "Escouade #3 · Flexible (Routes & Transit Hubs)",
        "role": "Capture des bâtiments neutres, sécurisation des routes et relais pendant que #1/#2 utilisent Conscript.",
    },
)

CHECKLIST_OFFICIERS_TAC = (
    "Inscrire jusqu'à 30 combattants confirmés + 10 remplaçants actifs (aucun absent).",
    "Choisir le créneau du samedi où l'alliance a la meilleure présence.",
    "Désigner 1 Lead Caller et 1 Backup Caller en vocal.",
    "Assigner les Lane Anchors, les groupes Support et l'Équipe de Réaction avant l'entrée.",
    "Épingler la route d'ouverture et les priorités de Garnisons.",
    "Annoncer la transition Garnisons à la minute 20.",
    "Annoncer le regroupement Temple avant la minute 40 et verrouiller les Transit Hubs.",
)


def generer_plan_tri_alliance(
    titulaires: list[dict],
    remplacants: list[dict],
    lead_caller_uid: str = "",
    backup_caller_uid: str = "",
) -> dict:
    """
    Répartit les 30 combattants confirmés en rôles tactiques (Callers, Lane Anchors,
    Support, Reaction Team) et génère le plan prêt à poster sur Discord / Chat Alliance.
    """
    tit_tries = sorted(titulaires, key=lambda x: x["puissance_m"], reverse=True)[:30]
    remp_tries = sorted(remplacants, key=lambda x: x["puissance_m"], reverse=True)[:10]

    if not tit_tries:
        return {
            "total_titulaires": 0,
            "total_remplacants": len(remp_tries),
            "puissance_totale_m": 0.0,
            "lead_caller": None,
            "backup_caller": None,
            "lane_anchors": [],
            "support_group": [],
            "reaction_team": [],
            "remplacants": remp_tries,
            "message_discord": "",
        }

    # Sélection des Callers (par choix R4/R5 ou les 2 plus forts par défaut)
    # Sélection des Callers (par choix R4/R5 ou les 2 plus forts par défaut)
    lead_caller = next(
        (j for j in tit_tries if j["uid"] == lead_caller_uid), tit_tries[0]
    )
    reste_apres_lead = [j for j in tit_tries if j["uid"] != lead_caller["uid"]]
    backup_caller = next(
        (j for j in reste_apres_lead if j["uid"] == backup_caller_uid),
        reste_apres_lead[0] if reste_apres_lead else None,
    )

    # Répartition des combattants selon la puissance :
    # - Top 35% : Lane Anchors (tiennent les positions clés & Garnisons)
    # - 40% suivants : Support (renforts & relais Conscript)
    # - 25% restants : Reaction Team (Transit Hubs, routes & captures rapides)
    n = len(tit_tries)
    nb_anchors = max(2, round(n * 0.35))
    nb_support = max(1, round(n * 0.40))

    lane_anchors = tit_tries[:nb_anchors]
    support_group = tit_tries[nb_anchors : nb_anchors + nb_support]
    reaction_team = tit_tries[nb_anchors + nb_support :]

    p_totale = round(sum(j["puissance_m"] for j in tit_tries), 1)

    # Génération de l'annonce Discord / Alliance Chat
    lignes = [
        f"⚔️ TRI-ALLIANCE CLASH — PLAN DE BATAILLE ({len(tit_tries)} Titulaires / {len(remp_tries)} Remplaçants)",
        f"🎙️ Lead Caller : {lead_caller['nom']} | Backup : {backup_caller['nom'] if backup_caller else '—'}",
        "----------------------------------------",
        "🛡️ LANE ANCHORS (Positions clés & Garnisons) :",
        "  • " + ", ".join(f"{j['nom']} ({j['puissance_m']:g}M)" for j in lane_anchors),
        "🤝 SUPPORT (Renforts & relais Conscript) :",
        "  • "
        + (
            ", ".join(f"{j['nom']} ({j['puissance_m']:g}M)" for j in support_group)
            or "—"
        ),
        "⚡ REACTION TEAM (Routes, Transit Hubs & captures rapides) :",
        "  • "
        + (
            ", ".join(f"{j['nom']} ({j['puissance_m']:g}M)" for j in reaction_team)
            or "—"
        ),
    ]
    if remp_tries:
        lignes.append("🔄 REMPLAÇANTS (Prêts en réserve) :")
        lignes.append("  • " + ", ".join(j["nom"] for j in remp_tries))

    lignes.extend(
        [
            "----------------------------------------",
            "⏱️ TIMING : Min 0-3 Prep | Min 3-20 Routes | Min 20 Garnisons (1800/m) | Min 40 Temple (+50k 1ère capture)",
            "🔋 Préparez vos 3 presets d'escouades et gardez votre énergie pour le Temple !",
        ]
    )

    return {
        "total_titulaires": len(tit_tries),
        "total_remplacants": len(remp_tries),
        "puissance_totale_m": p_totale,
        "lead_caller": lead_caller,
        "backup_caller": backup_caller,
        "lane_anchors": lane_anchors,
        "support_group": support_group,
        "reaction_team": reaction_team,
        "remplacants": remp_tries,
        "message_discord": "\n".join(lignes),
    }
