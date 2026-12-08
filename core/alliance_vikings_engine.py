import math


def _repartir_serpentin(
    liste_joueurs: list[dict], taille: int, categorie: str
) -> list[dict]:
    """Répartit une liste triée par puissance en groupes équilibrés via tirage en serpentin."""
    if not liste_joueurs:
        return []

    nb_groupes = max(1, math.ceil(len(liste_joueurs) / taille))
    groupes_bruts = [[] for _ in range(nb_groupes)]

    for idx, joueur in enumerate(liste_joueurs):
        cycle = idx // nb_groupes
        pos = idx % nb_groupes
        g_idx = pos if (cycle % 2 == 0) else (nb_groupes - 1 - pos)
        groupes_bruts[g_idx].append(joueur)

    resultat = []
    for i, membres in enumerate(groupes_bruts, 1):
        p_tot = round(sum(m["puissance_m"] for m in membres), 1)
        resultat.append(
            {
                "numero": i,
                "categorie": categorie,
                "membres": membres,
                "effectif": len(membres),
                "puissance_totale_m": p_tot,
            }
        )
    return resultat


def generer_groupes_vikings(
    participants: list[dict],
    taille_groupe_cible: int = 4,
    rally_cap_hq: int = 1_200_000,
) -> dict:
    """
    Sépare les participants en deux pools indépendants (En ligne vs Hors ligne),
    crée des groupes équilibrés de 3 à 6 joueurs pour chacun et formate l'annonce alliance.
    """
    taille = max(3, min(6, int(taille_groupe_cible)))
    cap_par_joueur_hq = max(5_000, int(rally_cap_hq) // 15)

    # Déduplication par nom (insensible à la casse)
    uniques = {}
    for p in participants:
        cle = p["nom"].strip().lower()
        if cle and cle not in uniques:
            uniques[cle] = {
                "nom": p["nom"].strip(),
                "puissance_m": float(p.get("puissance_m", 0.0)),
                "en_ligne": bool(p.get("en_ligne", True)),
                "source": p.get("source", "Roster"),
            }

    en_ligne = sorted(
        [j for j in uniques.values() if j["en_ligne"]],
        key=lambda x: x["puissance_m"],
        reverse=True,
    )
    hors_ligne = sorted(
        [j for j in uniques.values() if not j["en_ligne"]],
        key=lambda x: x["puissance_m"],
        reverse=True,
    )

    groupes_en_ligne = _repartir_serpentin(en_ligne, taille, "EN_LIGNE")
    groupes_hors_ligne = _repartir_serpentin(hors_ligne, taille, "HORS_LIGNE")

    total_joueurs = len(en_ligne) + len(hors_ligne)
    if total_joueurs == 0:
        return {
            "groupes_en_ligne": [],
            "groupes_hors_ligne": [],
            "nb_en_ligne": 0,
            "nb_hors_ligne": 0,
            "total_joueurs": 0,
            "cap_par_joueur_hq": cap_par_joueur_hq,
            "message_chat": "",
        }

    lignes_chat = [
        "🪓 VIKING VENGEANCE — GROUPES DE RENFORTS (75% Inf / 25% Cav / 0% Arc)",
        f"🏛️ Vagues QG 10 & 20 : Max {cap_par_joueur_hq:,} troupes/joueur (15 slots)",
        "----------------------------------------",
    ]

    if groupes_en_ligne:
        lignes_chat.append("🟢 GROUPES EN LIGNE (Priorité Vagues 7, 14 & 17) :")
        for g in groupes_en_ligne:
            noms = ", ".join(
                f"{m['nom']} ({m['puissance_m']:g}M)"
                if m["puissance_m"] > 0
                else m["nom"]
                for m in g["membres"]
            )
            lignes_chat.append(f"  • Groupe Ligne #{g['numero']} : {noms}")

    if groupes_hors_ligne:
        lignes_chat.append("⚪ GROUPES HORS LIGNE (Villes vidées) :")
        for g in groupes_hors_ligne:
            noms = ", ".join(
                f"{m['nom']} ({m['puissance_m']:g}M)"
                if m["puissance_m"] > 0
                else m["nom"]
                for m in g["membres"]
            )
            lignes_chat.append(f"  • Groupe Offline #{g['numero']} : {noms}")

    lignes_chat.append("----------------------------------------")
    lignes_chat.append("⏰ Pré-chargez 1h avant · Gardez vos Archers chez vous !")

    return {
        "groupes_en_ligne": groupes_en_ligne,
        "groupes_hors_ligne": groupes_hors_ligne,
        "nb_en_ligne": len(en_ligne),
        "nb_hors_ligne": len(hors_ligne),
        "total_joueurs": total_joueurs,
        "cap_par_joueur_hq": cap_par_joueur_hq,
        "message_chat": "\n".join(lignes_chat),
    }
