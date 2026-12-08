PHASES_SWORDLAND = (
    {
        "etape": "Avant le match (Dimanche)",
        "titre": "Préparation & Infirmerie Vide",
        "actions": (
            "Vider impérativement l'infirmerie (entrée impossible avec des blessés).",
            "Rappeler toutes les marches en ville avant le début de l'heure.",
            "Règle d'or : aucune perte définitive — quitter le champ de bataille soigne tout gratuitement (CD 12 min).",
        ),
    },
    {
        "etape": "Phase 1 · 00:00 – 15:00",
        "titre": "Ouverture : Royal Stables & Bell Tower d'abord",
        "actions": (
            "1. Royal Stables (-50% cooldown TP gratuit : 12 min ➡️ 6 min) · 2. Bell Tower (-50% temps de capture).",
            "3. Capturer les 2 Sanctums (1 200 pts/min) et 4 Abbeys (600 pts/min) pour les bonus de 1er contrôle (26 400 pts).",
            "Attackers capturent puis passent la main aux Tanks ; Support ramasse les Baggage Trains.",
        ),
    },
    {
        "etape": "Phase 2 · Dès 15:00 (900s)",
        "titre": "Hall of Reformation & Swordshrine",
        "actions": (
            "Capturer immédiatement Hall of Reformation (+15% Attaque & -15% Dégâts subis pour toute l'alliance).",
            "Swordshrine ouvre à 15:00 (+9 000 pts 1ère capture + 1 800 pts/min). Si trop contesté, sécuriser les 2 Sanctums.",
            "Utiliser Mercenary Camp juste avant un rallye groupé pour affaiblir la garnison ennemie.",
        ),
    },
    {
        "etape": "Phase 3 · 15:00 & 20:00+",
        "titre": "Undercellars & Sprint Baggage Trains",
        "actions": (
            "2 vagues d'Undercellars apparaissent à 15:00 et 20:00 (repérables via la loupe de la mini-carte).",
            "Bonus d'occupation 30 min : garder un bâtiment 30 min augmente le taux de Points de Relique personnels.",
            "Dernières 5–10 min : retourner les bâtiments ennemis chargés en points stockés (50% tombent en Baggage Trains).",
        ),
    },
)

BATIMENTS_SWORDLAND = (
    (
        "Swordshrine (Central)",
        "Points (Phase 2 · 15m)",
        "1 800 pts/min (+9 000 1ère capture)",
    ),
    ("2× Sanctums", "Points (Phase 1 · 0m)", "1 200 pts/min chacun"),
    ("4× Abbeys", "Points (Phase 1 · 0m)", "600 pts/min chacun"),
    (
        "Bell Tower",
        "Buff Prioritaire",
        "Divise par 2 le temps de capture (-50%) · 240 pts/min",
    ),
    (
        "Royal Stables",
        "Buff Prioritaire",
        "Divise par 2 le cooldown TP gratuit (6 min) · 240 pts/min",
    ),
    (
        "Hall of Reformation",
        "Buff Combat (15m)",
        "+15% Attaque & -15% Dégâts subis · 240 pts/min",
    ),
    (
        "Mercenary Camp",
        "Attaque (15m)",
        "Lance un raid mercenaire avant un rallye · 240 pts/min",
    ),
)

CHECKLIST_SWORDLAND = (
    "Inscrire 30 titulaires présents + 10 remplaçants (les remplaçants entrent auto dans les 180 premières secondes).",
    "Vérifier le Top 20 puissance d'escouade (base du matchmaking).",
    "Demander à tous de vider leur infirmerie et rappeler leurs troupes avant l'entrée.",
    "Assigner les Tanks (Howard + Quinn en garnison), les Attackers (rallieurs) et les Supports (Baggage Trains / Undercellars).",
    "Rappeler la méthode Exit-to-Heal : sortir soigne 100% gratuitement avec 12 min de recharge.",
)

SCENARIOS_SWORDLAND = (
    ("EQUILIBRE", "⚖️ Match Équilibré (Contrôle carte + Bonus 30 min)"),
    ("FAVORABLE", "🏆 Matchup Favorable (Échanges de bâtiments & Farm Baggage Trains)"),
    ("DEFAVORABLE", "🥷 Matchup Défavorable (Guérilla Points Perso & Exit-to-Heal)"),
)


def generer_plan_action_swordland(
    tanks: list[dict],
    attackers: list[dict],
    supports: list[dict],
    scenario: str = "EQUILIBRE",
) -> list[dict]:
    """
    Construit une feuille de route minutée (00:00 -> 60:00) avec les joueurs assignés
    à chaque bâtiment et objectif selon le scénario choisi.
    """

    def noms(liste, debut=0, fin=None):
        extrait = liste[debut:fin]
        return ", ".join(j["nom"] for j in extrait) if extrait else "À désigner"

    # Répartition des joueurs sur les cibles de la carte
    att_stables = noms(attackers, 0, 2)
    att_bell = noms(attackers, 2, 4) if len(attackers) > 2 else noms(attackers, 0, 1)
    att_harass = noms(attackers, 4) if len(attackers) > 4 else noms(attackers, 0, 2)

    tank_sanctum_1 = noms(tanks, 0, 2)
    tank_sanctum_2 = noms(tanks, 2, 4) if len(tanks) > 2 else noms(tanks, 0, 2)
    tank_abbeys = noms(tanks, 4) if len(tanks) > 4 else noms(tanks, 1, 3)

    sup_baggage = noms(supports, 0, 5)
    sup_undercellar = noms(supports, 5) if len(supports) > 5 else noms(supports, 0, 4)

    if scenario == "DEFAVORABLE":
        return [
            {
                "chrono": "00:00 – 03:00",
                "objectif": "⚡ Rush Buffs & Premières Captures",
                "escouade": f"Attackers ({att_stables}) + Supports ({sup_baggage})",
                "consigne": "Prendre Royal Stables (TP 6 min) et les Abbeys libres pour encaisser les bonus de 1er contrôle (26 400 pts).",
            },
            {
                "chrono": "03:00 – 15:00",
                "objectif": "🥷 Guérilla & Chasse aux Villes Isolées",
                "escouade": f"Attackers ({att_harass}) + Tanks ({tank_sanctum_1})",
                "consigne": "Ne pas s'épuiser en défense frontale. Téléporter près des joueurs ennemis isolés pour marquer 80 pts / 10k puissance tuée.",
            },
            {
                "chrono": "15:00 – 35:00",
                "objectif": "📦 Vol de Baggage Trains & Undercellars",
                "escouade": f"Supports ({sup_baggage} / {sup_undercellar})",
                "consigne": "Ignorer le Swordshrine. Capturer en solo les bâtiments peu défendus puis ramasser immédiatement tous les Baggage Trains + Undercellars (15m & 20m).",
            },
            {
                "chrono": "35:00 – 60:00",
                "objectif": "🔄 Cycle Exit-to-Heal & Sprint Final",
                "escouade": "Toute la Légion",
                "consigne": "Dès que l'infirmerie est pleine, quitter la carte (soin 100% gratuit, recharge 12 min) et revenir pour les 10 dernières minutes.",
            },
        ]

    if scenario == "FAVORABLE":
        return [
            {
                "chrono": "00:00 – 15:00",
                "objectif": "🏰 Verrouillage Complet de la Carte",
                "escouade": f"Stables: {att_stables} | Bell: {att_bell} | Sanctums: {tank_sanctum_1}",
                "consigne": "Prendre Royal Stables, Bell Tower, les 2 Sanctums et les 4 Abbeys pour sécuriser la victoire de la Légion 1.",
            },
            {
                "chrono": "15:00 – 30:00",
                "objectif": "🏛️ Hall of Reformation & Swordshrine",
                "escouade": f"Shrine: {tank_sanctum_1} + {att_stables} | Abbeys: {tank_abbeys}",
                "consigne": "Capturer Hall of Reformation (+15% Atk) puis le Swordshrine (+9 000 pts). Maintenir les bâtiments jusqu'à la 30e min (bonus pts perso).",
            },
            {
                "chrono": "30:00 – 50:00",
                "objectif": "🤝 Échanges de Bâtiments & Farm Baggage Trains",
                "escouade": f"Supports ({sup_baggage}) + Attackers ({att_bell})",
                "consigne": "Après le bonus des 30 min, céder et reprendre des Abbeys chargées en points stockés pour faire apparaître des vagues de Baggage Trains.",
            },
            {
                "chrono": "50:00 – 60:00",
                "objectif": "🎯 Maximisation du Rang Personnel (MVP)",
                "escouade": f"Toute la Légion ({sup_undercellar} aux Undercellars)",
                "consigne": "Téléporter près du spawn adverse pour provoquer des combats et vider les derniers Undercellars avant le gong final.",
            },
        ]

    # Scénario par défaut : EQUILIBRE
    return [
        {
            "chrono": "00:00 – 03:00",
            "objectif": "🚀 Ouverture : Royal Stables & Bell Tower",
            "escouade": f"Royal Stables : {att_stables} | Bell Tower : {att_bell}",
            "consigne": "Priorité absolue aux 2 bâtiments de buff pour diviser par 2 le cooldown TP (6 min) et le temps de capture.",
        },
        {
            "chrono": "03:00 – 15:00",
            "objectif": "🛡️ Ancrage Sanctums & Abbeys (Objectif 30 min)",
            "escouade": f"Sanctum Nord : {tank_sanctum_1} | Sanctum Sud : {tank_sanctum_2} | Abbeys : {tank_abbeys}",
            "consigne": "Les Attackers capturent puis passent le relais aux Tanks (Howard + Quinn). Les Supports remplissent les garnisons et ramassent les Baggage Trains.",
        },
        {
            "chrono": "15:00 – 45:00",
            "objectif": "🏛️ Hall of Reformation, Swordshrine & Undercellars",
            "escouade": f"Reformation/Shrine : {att_stables} + {tank_sanctum_1} | Undercellars (15m/20m) : {sup_undercellar}",
            "consigne": "Prendre Reformation (+15% Atk / -15% Dégâts) puis contester le Swordshrine (1 800 pts/min). Si trop disputé, tenir les 2 Sanctums + 4 Abbeys.",
        },
        {
            "chrono": "45:00 – 60:00",
            "objectif": "⚡ Sprint Final & Retournement de Bâtiments Chargés",
            "escouade": f"Chasseurs Baggage Trains : {sup_baggage} | Rallies : {att_harass}",
            "consigne": "Cibler les bâtiments ennemis avec une grosse réserve de points au-dessus (50% tombent en Baggage Trains à la capture). Garder 1 TP pour les 5 dernières min.",
        },
    ]


def generer_plan_swordland(
    titulaires: list[dict],
    remplacants: list[dict],
    legion_num: int = 1,
    lead_caller_uid: str = "",
    scenario: str = "EQUILIBRE",
) -> dict:
    """
    Répartit les 30 combattants Swordland Showdown en 3 rôles (Tanks, Attackers, Support/Joiners),
    calcule le score de matchmaking Top 20 et génère le plan Discord.
    """
    tit_tries = sorted(titulaires, key=lambda x: x["puissance_m"], reverse=True)[:30]
    remp_tries = sorted(remplacants, key=lambda x: x["puissance_m"], reverse=True)[:10]

    # Matchmaking basé sur le Top 20 parmi titulaires + remplaçants
    pool_matchmaking = sorted(
        tit_tries + remp_tries, key=lambda x: x["puissance_m"], reverse=True
    )[:20]
    score_matchmaking_top20 = round(sum(j["puissance_m"] for j in pool_matchmaking), 1)

    if not tit_tries:
        return {
            "legion_num": legion_num,
            "total_titulaires": 0,
            "total_remplacants": len(remp_tries),
            "puissance_totale_m": 0.0,
            "score_matchmaking_top20": score_matchmaking_top20,
            "lead_caller": None,
            "tanks": [],
            "attackers": [],
            "supports": [],
            "remplacants": remp_tries,
            "message_discord": "",
            "message_plan_action": "",
        }

    lead_caller = next(
        (j for j in tit_tries if j["uid"] == lead_caller_uid), tit_tries[0]
    )

    # Répartition des 3 rôles :
    # - Tanks (30% les plus solides) : tiennent Swordshrine, Sanctums & Abbeys (30 min bonus)
    # - Attackers (30% suivants) : prennent Royal Stables, Bell Tower, Reformation & brûlent les villes
    # - Support / Joiners (40% restants) : renforts, Baggage Trains & Undercellars
    n = len(tit_tries)
    nb_tanks = max(2, round(n * 0.30))
    nb_attackers = max(2, round(n * 0.30))

    tanks = tit_tries[:nb_tanks]
    attackers = tit_tries[nb_tanks : nb_tanks + nb_attackers]
    supports = tit_tries[nb_tanks + nb_attackers :]

    p_totale = round(sum(j["puissance_m"] for j in tit_tries), 1)

    lignes = [
        f"⚔️ SWORDLAND SHOWDOWN — LÉGION {legion_num} ({len(tit_tries)} Titulaires / {len(remp_tries)} Remplaçants)",
        f"🎙️ Shotcaller : {lead_caller['nom']} | 📊 Puissance Matchmaking Top 20 : {score_matchmaking_top20:g}M",
        "----------------------------------------",
        "🛡️ TANKS / GARNISONS (Swordshrine, Sanctums & Abbeys · Howard+Quinn) :",
        "  • " + ", ".join(f"{j['nom']} ({j['puissance_m']:g}M)" for j in tanks),
        "🔥 ATTACKERS / RALLY LEADERS (Royal Stables ➡️ Bell Tower ➡️ Reformation) :",
        "  • "
        + (", ".join(f"{j['nom']} ({j['puissance_m']:g}M)" for j in attackers) or "—"),
        "🎒 SUPPORT / JOINERS (Renforts, Baggage Trains & Undercellars 15m/20m) :",
        "  • "
        + (", ".join(f"{j['nom']} ({j['puissance_m']:g}M)" for j in supports) or "—"),
    ]
    if remp_tries:
        lignes.append(
            "🔄 REMPLAÇANTS (Auto-entrée dans les 3 premières minutes si absent) :"
        )
        lignes.append("  • " + ", ".join(j["nom"] for j in remp_tries))

    lignes.extend(
        [
            "----------------------------------------",
            "⚠️ INFIRMERIE VIDE OBLIGATOIRE · Aucune perte définitive (Exit-to-Heal gratuit, CD 12m) · Visez le Top Points Perso !",
        ]
    )

    plan_action = generer_plan_action_swordland(
        tanks=tanks,
        attackers=attackers,
        supports=supports,
        scenario=scenario,
    )

    plan_action = generer_plan_action_swordland(
        tanks=tanks,
        attackers=attackers,
        supports=supports,
        scenario=scenario,
    )

    label_scenario = dict(SCENARIOS_SWORDLAND).get(scenario, scenario)
    lignes_action = [
        f"⏱️ SWORDLAND SHOWDOWN — PLAN D'ACTION (LÉGION {legion_num})",
        f"🎯 Stratégie : {label_scenario}",
        "----------------------------------------",
    ]
    for etape in plan_action:
        lignes_action.append(f"🕒 [{etape['chrono']}] {etape['objectif']}")
        lignes_action.append(f"   👥 {etape['escouade']}")
        lignes_action.append(f"   👉 {etape['consigne']}")
    lignes_action.append("----------------------------------------")
    lignes_action.append(
        "🔊 Tous en vocal 15 min avant · Infirmerie vide obligatoire !"
    )

    return {
        "legion_num": legion_num,
        "total_titulaires": len(tit_tries),
        "total_remplacants": len(remp_tries),
        "puissance_totale_m": p_totale,
        "score_matchmaking_top20": score_matchmaking_top20,
        "lead_caller": lead_caller,
        "tanks": tanks,
        "attackers": attackers,
        "supports": supports,
        "remplacants": remp_tries,
        "message_discord": "\n".join(lignes),
        "plan_action": plan_action,
        "scenario": scenario,
        "message_plan_action": "\n".join(lignes_action),
    }
