MODES_CASTLE_BATTLE = (
    ("INTERNE_CONQUETE", "👑 Royaume Interne — Conquête & Contrôle Tourelles"),
    ("KVK_INVASION", "⚔️ KvK (Prep Gagnée) — Invasion Château Adverse (+Bonus Royaume)"),
    ("KVK_DEFENSE", "🛡️ KvK (Prep Perdue) — Défense Château Natal & Tourelles"),
    ("PETITE_ALLIANCE", "🎯 Alliance Secondaire — Focus Tourelles & Paliers Points"),
)

TABLE_TOURELLES = (
    (
        0,
        "0% / cycle",
        "Idéal — Lancer immédiatement le double rallye sur le Château",
        "+20% Létalité (KvK)",
    ),
    (
        1,
        "2% / cycle",
        "Gérable avec Batch Healing actif (tranches de 30 min)",
        "+15% Létalité (KvK)",
    ),
    (
        2,
        "4% / cycle",
        "Gérable — Reprendre 1 tourelle pour réinitialiser sa cadence",
        "+12% Létalité (KvK)",
    ),
    (
        3,
        "6% / cycle",
        "Critique — Priorité absolue : reprendre les tourelles avant le Château",
        "+8% Létalité (KvK)",
    ),
    (
        4,
        "8% / cycle",
        "Intenable (~80k blessés/cycle sur 1M) — Évacuer ou casser les tourelles",
        "0% Bonus",
    ),
)

CHECKLIST_CASTLE_BATTLE = (
    "Confirmer le timer exact du Château sur la carte du monde (Jour ~54, Samedi, durée 5h / win 2h30).",
    "Vider l'infirmerie et préparer les 2 presets : 50/20/30 (Attaque) et 60/20/20 (Garnison).",
    "Téléporter dans la Zone Interdite au plus tôt 1h avant le début (jamais avant sous peine de TP aléatoire).",
    "Vérifier qu'aucun capitaine de rallye ne traverse la Relique (ralentit la marche et casse la synchro 1-5s).",
    "Désigner à l'avance le futur Roi (fenêtre de nomination limitée après la victoire).",
    "Rappeler le Batch Healing par tranches de ~30 min (débordement hôpital = 30% de pertes définitives).",
)


def generer_plan_castle_battle(
    participants: list[dict],
    mode: str = "INTERNE_CONQUETE",
    futur_roi_uid: str = "",
) -> dict:
    """
    Répartit les combattants en équipes opérationnelles Castle Battle :
    - Double/Triple Rally Captains (Drain 50/20/30, Main 50/20/30, Garrison Hold 60/20/20)
    - 4 Chefs de Tourelles (Nord, Sud, Est, Ouest)
    - Joiners & Relais Batch Healing
    Génère également deux annonces Discord séparées (Rôles & Plan d'Action).
    """
    tries = sorted(participants, key=lambda x: x["puissance_m"], reverse=True)
    if not tries:
        return {
            "total_participants": 0,
            "futur_roi": None,
            "rally_captains": [],
            "tourelles": [],
            "joiners": [],
            "plan_action": [],
            "message_roles": "",
            "message_action": "",
        }

    futur_roi = next((j for j in tries if j["uid"] == futur_roi_uid), tries)

    # 1. Capitaines de Double/Triple Rallye (Top 3)
    roles_rally = [
        (
            "Rally 1 · Drain (Létalité)",
            "50/20/30 · Chenko / Amadeus / Yeonwoo (affaiblit la garnison)",
        ),
        (
            "Rally 2 · Main Power (Capture)",
            "50/20/30 · Meilleur équipement Attaque (impact +1 à +3s)",
        ),
        (
            "Rally 3 · Garrison Hold (Verrou)",
            "60/20/20 · Saul / Gordon (entre immédiatement après Rally 2)",
        ),
    ]
    rally_captains = []
    for idx, (titre_r, desc_r) in enumerate(roles_rally):
        if idx < len(tries):
            rally_captains.append(
                {
                    "role": titre_r,
                    "consigne": desc_r,
                    "joueur": tries[idx],
                }
            )

    # 2. Les 4 Tourelles (Joueurs #4 à #7, ou rotation si effectif réduit)
    noms_tourelles = ("Tourelle Nord", "Tourelle Sud", "Tourelle Est", "Tourelle Ouest")
    tourelles = []
    for i, nom_t in enumerate(noms_tourelles):
        joueur_t = tries[3 + i] if (3 + i) < len(tries) else tries[i % len(tries)]
        tourelles.append(
            {
                "nom": nom_t,
                "joueur": joueur_t,
                "formation": "60/20/20 (Saul / Gordon)",
            }
        )

    # 3. Joiners & Soutien Batch Healing
    joiners = tries[7:] if len(tries) > 7 else tries

    # 4. Plan d'action chronologique selon le mode choisi
    r1_nom = (
        rally_captains[0]["joueur"]["nom"] if len(rally_captains) > 0 else "Capitaine 1"
    )
    r2_nom = (
        rally_captains[0]["joueur"]["nom"] if len(rally_captains) > 1 else "Capitaine 2"
    )
    r3_nom = (
        rally_captains[0]["joueur"]["nom"] if len(rally_captains) > 2 else "Capitaine 3"
    )
    t_noms = ", ".join(f"{t['nom']}: {t['joueur']['nom']}" for t in tourelles)

    if mode == "PETITE_ALLIANCE":
        plan_action = [
            {
                "phase": "T-60m → 00:00",
                "titre": "Placement autour des Tourelles",
                "detail": f"Téléporter dans la Zone Interdite 1h avant. Assigner {t_noms}.",
            },
            {
                "phase": "00:00 → 02:30",
                "titre": "Verrouillage & Reset des Tourelles",
                "detail": "Prendre 1 ou 2 tourelles en 60/20/20 (Saul/Gordon) pour casser la cadence ennemie et accumuler les points d'occupation.",
            },
            {
                "phase": "02:30 → 04:30",
                "titre": "Batch Healing Continu (30 min)",
                "detail": "Soigner par tranches de 30 min avec aide d'alliance. Ne jamais laisser l'infirmerie déborder (30% pertes définitives).",
            },
            {
                "phase": "04:30 → 05:00",
                "titre": "Sprint Paliers Récompenses",
                "detail": "Lancer des attaques coordonnées sur les tourelles contestées pour valider tous les paliers individuels.",
            },
        ]
    elif mode == "KVK_DEFENSE":
        plan_action = [
            {
                "phase": "T-60m → 00:00",
                "titre": "Shell Alliance & Défense Château Natal",
                "detail": f"Vérifier que la Tech Bataille de la Shell Alliance est maxée. Préparer {r3_nom} en garnison 60/20/20.",
            },
            {
                "phase": "00:00 → 01:30",
                "titre": "Contrôle des 4 Tourelles (0% Dégâts Cycle)",
                "detail": f"Tenir les 4 tourelles ({t_noms}) pour empêcher l'envahisseur d'infliger 2% à 8% de pertes/cycle sur notre Château.",
            },
            {
                "phase": "01:30 → 04:00",
                "titre": "Contre-Rallye Instantané & Stack Saul/Gordon",
                "detail": f"En cas d'expulsion du Château, {r1_nom} et {r2_nom} lancent immédiatement un contre-rallye (50/20/30) sans attendre 5 min.",
            },
            {
                "phase": "04:00 → 05:00",
                "titre": "Protection Temps Cumulé & Nomination Roi",
                "detail": f"Surveiller le chronomètre cumulé. En cas de victoire, nommer {futur_roi['nom']} avant la fin du délai.",
            },
        ]
    else:
        plan_action = [
            {
                "phase": "T-60m → 00:00",
                "titre": "Entrée Zone Interdite & Synchro UTC",
                "detail": f"TP 1h avant maximum. Aligner {r1_nom} (Drain), {r2_nom} (Main) et {r3_nom} (Garrison) hors trajectoire de la Relique.",
            },
            {
                "phase": "00:00 → 00:30",
                "titre": "Prise des Tourelles d'abord",
                "detail": f"Sécuriser les 4 tourelles ({t_noms}) en 60/20/20 avant de lancer l'assaut principal sur le Château.",
            },
            {
                "phase": "00:30 → 02:30",
                "titre": "Double Rallye Synchronisé (Écart 1–3s UTC)",
                "detail": f"{r1_nom} (50/20/30) impacte à T+0s, {r2_nom} (50/20/30) à T+2s, suivi de {r3_nom} (60/20/20 Saul/Gordon) pour verrouiller le Château.",
            },
            {
                "phase": "02:30 → 05:00",
                "titre": "Objectif 2h30 Consécutives & Batch Healing",
                "detail": f"Renforts sans héros (sauf slots Saul/Gordon). Batch heal toutes les 30 min. Futur Roi prévu : {futur_roi['nom']}.",
            },
        ]

    # 5. Génération des deux textes Discord séparés
    lignes_roles = [
        f"👑 KING'S CASTLE BATTLE — AFFECTATION DES RÔLES ({len(tries)} Combattants)",
        f"🏆 Futur Roi désigné (en cas de victoire) : {futur_roi['nom']}",
        "----------------------------------------",
        "⚔️ CAPITAINES DE RALLYE (Synchro 1–3s UTC · 50/20/30) :",
    ]
    for rc in rally_captains:
        lignes_roles.append(
            f"  • {rc['role']} ({rc['consigne']}) : {rc['joueur']['nom']} ({rc['joueur']['puissance_m']:g}M)"
        )

    lignes_roles.append("🗼 CHEFS DE TOURELLES (60/20/20 · Saul / Gordon) :")
    for t in tourelles:
        lignes_roles.append(
            f"  • {t['nom']} : {t['joueur']['nom']} ({t['joueur']['puissance_m']:g}M)"
        )

    lignes_roles.extend(
        [
            "----------------------------------------",
            "📌 JOINERS : Attaque 50/20/30 (meilleur héros offensif Slot 1) | Renforts Garnison 60/20/20 SANS HÉROS (sauf Saul/Gordon assignés).",
        ]
    )

    label_mode = dict(MODES_CASTLE_BATTLE).get(mode, mode)
    lignes_action = [
        "⏱️ KING'S CASTLE BATTLE — PLAN D'ACTION (5H / WIN 2H30)",
        f"🎯 Stratégie : {label_mode}",
        "----------------------------------------",
    ]
    for et in plan_action:
        lignes_action.append(f"🕒 [{et['phase']}] {et['titre']}")
        lignes_action.append(f"   👉 {et['detail']}")
    lignes_action.extend(
        [
            "----------------------------------------",
            "🏥 HÔPITAL : Batch Healing par tranches de 30 min (débordement = 30% pertes définitives) !",
        ]
    )

    return {
        "total_participants": len(tries),
        "futur_roi": futur_roi,
        "rally_captains": rally_captains,
        "tourelles": tourelles,
        "joiners": joiners,
        "plan_action": plan_action,
        "message_roles": "\n".join(lignes_roles),
        "message_action": "\n".join(lignes_action),
    }
