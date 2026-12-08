# Paliers de coffres bonus garantis de la Hero Roulette (sur 3 jours d'événement)
PALIERS_COFFRES_ROULETTE = (
    {"spins": 5, "eclats_garantis": 5, "label": "Palier 1 (5 tirages)"},
    {"spins": 15, "eclats_garantis": 10, "label": "Palier 2 (15 tirages)"},
    {"spins": 35, "eclats_garantis": 20, "label": "Palier 3 (35 tirages)"},
    {"spins": 70, "eclats_garantis": 30, "label": "Palier 4 (70 tirages)"},
    {"spins": 120, "eclats_garantis": 50, "label": "Palier Max (120 tirages)"},
)

# Héros phares de la Hero Roulette par génération
HEROS_ROULETTE_PAR_GEN = {
    1: "Saul (Archers · Buff Construction/Recherche)",
    2: "Zoe (Infanterie · Tank F2P incontournable)",
    3: "Petra (Cavalerie · DPS / Bear Rally)",
    4: "Rosa (Archers · DPS distance)",
    5: "Long Fei (Infanterie · Réponse F2P Gen 5)",
}


def calculer_cout_gemmes_roulette(nb_spins: int, jours_gratuits: int = 3) -> int:
    """
    Calcule le coût minimal en gemmes pour atteindre `nb_spins` tirages :
    - 1 tirage gratuit par jour (jusqu'à 3 sur la durée de l'événement)
    - Packs de 10 tirages à 13 500 gemmes (-10 % vs 1 500 gemmes/tirage)
    - Tirages unitaires restants à 1 500 gemmes
    """
    nb_spins = max(0, int(nb_spins))
    gratuits = min(nb_spins, max(0, min(3, int(jours_gratuits))))
    payants = nb_spins - gratuits

    packs_10 = payants // 10
    reste_unitaire = payants % 10
    return (packs_10 * 13_500) + (reste_unitaire * 1_500)


def simuler_hero_roulette(
    gemmes_dispo: int,
    eclats_actuels_hero: int = 0,
    etoiles_actuelles: float = 0.0,
    gen_serveur: int = 3,
    jours_gratuits: int = 3,
    nb_spins_cible: int | None = None,
) -> dict:
    """
    Simule la Hero Roulette (Lucky Wheel) :
    - Calcule le nombre maximal de tirages possibles avec le stock de gemmes
    - Évalue chaque palier de coffres garantis (5 / 15 / 35 / 70 / 120)
    - Estime les éclats totaux (coffres garantis + moyenne des tirages ~0.72 éclat/spin)
    - Calcule les points KvK Jour 2 / Strongest Governor générés (8 000 pts / tirage)
    """
    gemmes_dispo = max(0, int(gemmes_dispo))

    # Recherche du maximum de tirages finançables avec le stock de gemmes
    max_spins_finançables = 0
    for s in range(1, 301):
        if calculer_cout_gemmes_roulette(s, jours_gratuits) <= gemmes_dispo:
            max_spins_finançables = s
        else:
            break

    # Si aucune cible précise n'est fournie, vise le plus haut palier standard atteignable (ou 120 par défaut)
    if nb_spins_cible is None:
        paliers_atteints = [
            p["spins"]
            for p in PALIERS_COFFRES_ROULETTE
            if p["spins"] <= max_spins_finançables
        ]
        nb_spins_cible = paliers_atteints[-1] if paliers_atteints else 35

    nb_spins_cible = max(1, min(300, int(nb_spins_cible)))
    cout_cible = calculer_cout_gemmes_roulette(nb_spins_cible, jours_gratuits)
    manque_gemmes = max(0, cout_cible - gemmes_dispo)

    # Évaluation des 5 paliers de coffres garantis
    paliers_detail = []
    eclats_coffres_cible = 0
    for p in PALIERS_COFFRES_ROULETTE:
        cout_p = calculer_cout_gemmes_roulette(p["spins"], jours_gratuits)
        faisable = gemmes_dispo >= cout_p
        selectionne = nb_spins_cible >= p["spins"]
        if selectionne:
            eclats_coffres_cible += p["eclats_garantis"]
        paliers_detail.append(
            {
                **p,
                "cout_gemmes": cout_p,
                "faisable": faisable,
                "selectionne": selectionne,
                "manque_gemmes": max(0, cout_p - gemmes_dispo),
            }
        )

    # Moyenne statistique de la roue (~0.72 éclat de héros par tirage hors coffres)
    eclats_roue_estimes = int(round(nb_spins_cible * 0.72))
    total_eclats_gagnes = eclats_coffres_cible + eclats_roue_estimes
    points_kvk_j2 = nb_spins_cible * 8_000

    # Estimation du seuil 4 étoiles (175 éclats cumulés depuis 0★)
    eclats_requis_4_etoiles = max(0, 175 - int(eclats_actuels_hero))
    atteint_4_etoiles = total_eclats_gagnes >= eclats_requis_4_etoiles

    # Conseil stratégique du guide 2026
    if max_spins_finançables < 35:
        verdict = "🛑 Économisez vos gemmes : ne tournez pas en dessous de 35 tirages (attendez la prochaine Roue pour rentabiliser les coffres)."
    elif max_spins_finançables < 70:
        verdict = "👍 Palier 35 tirages accessible : bon compromis F2P (35 éclats garantis) à jouer uniquement le Jour 2 KvK / Strongest Governor."
    elif max_spins_finançables < 120:
        verdict = "🔥 Palier 70 tirages accessible : très rentable (65 éclats garantis). Si vous êtes proche de 162 000 gemmes, visez le palier 120 !"
    else:
        verdict = "👑 Palier 120 tirages débloqué (115 éclats garantis + ~86 éclats sur la roue = ~200 éclats, suffisant pour débloquer 4⭐ en une seule Roue !)."

    return {
        "hero_vedette": HEROS_ROULETTE_PAR_GEN.get(
            gen_serveur, HEROS_ROULETTE_PAR_GEN[3]
        ),
        "gen_serveur": gen_serveur,
        "gemmes_dispo": gemmes_dispo,
        "max_spins_financables": max_spins_finançables,
        "nb_spins_cible": nb_spins_cible,
        "cout_cible": cout_cible,
        "manque_gemmes": manque_gemmes,
        "faisable_cible": manque_gemmes == 0,
        "eclats_coffres_cible": eclats_coffres_cible,
        "eclats_roue_estimes": eclats_roue_estimes,
        "total_eclats_gagnes": total_eclats_gagnes,
        "points_kvk_j2": points_kvk_j2,
        "atteint_4_etoiles": atteint_4_etoiles,
        "paliers": paliers_detail,
        "verdict": verdict,
    }
