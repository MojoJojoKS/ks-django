from core.stock_tracker_engine import analyser_flux_et_budget_libre
from core.troop_engine import MIN_ENTRAINEMENT_PAR_UNITE, MIN_PROMOTION_PAR_UNITE

JOURS_SOG_7 = (
    {
        "jour": 1,
        "nom": "Jour 1 · City Construction & Charms",
        "theme": "Truegold, Speedups (30 pts/m) & Governor Charms (70 pts/pt)",
        "palier_cible_recommande": 3,
        "raison_cible": "Le Palier 3 (186 000 pts) débloque 4 000 Gemmes + 1 Médaille Challenge. Le Palier 4 (333 000 pts) offre 15 Truegold si vous avez du budget libre.",
        "paliers": (
            {"num": 1, "seuil": 6_700, "recompense": "470k Pain/Bois + 90k Pierre + 20k Fer"},
            {"num": 2, "seuil": 80_000, "recompense": "65k EXP VIP + 6h15 Accél. (Const/Rech/Train)"},
            {"num": 3, "seuil": 186_000, "recompense": "4 000 Gemmes + 1 Médaille Challenge + 2.25M Pain/Bois"},
            {"num": 4, "seuil": 333_000, "recompense": "15 Truegold + 1 Médaille Challenge + 450k Pierre + 110k Fer"},
        ),
        "conseil": (
            "Garde-fou KvK : ne dépensez que votre budget libre (Truegold 2 000 pts/u, Speedups 30 pts/m, Charmes 70 pts/pt). "
            "Gardez vos Éclats Héros / Forgehammers / Widgets pour demain Mardi (Double Gain SoG J2 + Officer Project)."
        ),
        "items": (
            ("truegold", "Truegold (Or Pur) dépensé", 2_000, "Truegold (Or Pur)"),
            ("accel_const", "Accélérateurs Construction (min)", 30, "Accélérateurs Construction (min)"),
            ("accel_tech", "Accélérateurs Recherche (min)", 30, "Accélérateurs Recherche (min)"),
            ("accel_train", "Accélérateurs Entraînement (min)", 30, "Accélérateurs Entraînement (min)"),
            ("charm_design", "Score Charmes Gouverneur (70 pts/pt)", 70, "Charm Design (Plan de Charme)"),
        ),
    },
    {
        "jour": 2,
        "nom": "Jour 2 · Hero Development",
        "theme": "Héros, Roulette, Forgehammers, Widgets & Masters",
        "palier_cible_recommande": 3,
        "raison_cible": "Double Gain avec Officer Project Type 2 (Mardi) : vos Éclats Héros, Forgehammers et Widgets scorent dans les 2 événements.",
        "paliers": (
            {"num": 1, "seuil": 50_000, "recompense": "600 Gemmes + 1 Éclat Mythique + 50k XP Héros"},
            {"num": 2, "seuil": 150_000, "recompense": "2 Éclats Mythiques + 1 200 Gemmes + 2 Coffres Widgets"},
            {"num": 3, "seuil": 320_000, "recompense": "3 Éclats Mythiques + 2 000 Gemmes + 3 Coffres Widgets"},
        ),
        "conseil": (
            "🔥 Double Gain avec Officer Project Type 2 : priorisez vos Éclats Héros (3 040/1 220/350 pts), "
            "Forgehammers (4 000 pts) et Widgets (8 000 pts), plus les tirages Roulette gratuits / à -50%."
        ),
        "items": (
            ("hero_shards_mythic", "Éclats Héros Mythique (Or)", 3_040, "Éclats Héros Mythique (Or)"),
            ("hero_shards_epic", "Éclats Héros Épique (Violet)", 1_220, "Éclats Héros Épique (Violet)"),
            ("roulette_spins", "Tirages Roulette Héros (8 000 pts/spin)", 8_000, "Gemmes (Hero Roulette - 1500/tirage)"),
            ("forgehammer", "Forgehammers utilisés (4 000 pts/u)", 4_000, "Forgehammer (Marteau de Forge)"),
            ("exclusive_widget", "Widgets d'Arme Exclusive (8 000 pts/u)", 8_000, "Coffres Widgets Arme Exclusive"),
            ("master_emblem", "Master Emblem Expert (6 000 pts/u)", 6_000, "Emblèmes d'Affinité Expert"),
            ("master_manuscript", "Master's Manuscript (60 pts/u)", 60, "Manuscrits d'Expert (Manuscripts)"),
            ("mithril", "Mithril (40 000 pts/u)", 40_000, "Mithril (Ascension Red Gear)"),
        ),
    },
    {
        "jour": 3,
        "nom": "Jour 3 · Basic Skills Up (Pets & Charmes)",
        "theme": "Familiers (50 pts/pt), Charmes (70 pts/pt), Masters & Roulette",
        "palier_cible_recommande": 2,
        "raison_cible": "Visez le Coffre 2 (140k pts) via Pet Food gratuit (50 pts/pt) + surplus libre. Gardez vos Advanced Marks pour le KvK J3.",
        "paliers": (
            {"num": 1, "seuil": 45_000, "recompense": "500 Gemmes + 5 Manuels Croissance + 3h Accél. Rech."},
            {"num": 2, "seuil": 140_000, "recompense": "1 Éclat Mythique + 1 000 Gemmes + 2 Advanced Marks"},
            {"num": 3, "seuil": 300_000, "recompense": "2 Éclats Mythiques + 1 500 Gemmes + 5 Advanced Marks"},
        ),
        "conseil": (
            "Dépensez votre Pet Food (0 pt KvK, 50 pts/pt de score familier ici) et vos Manuscrits/Emblèmes libres. "
            "Sanctuarisez vos Advanced Taming Marks et Charm Designs pour le KvK Prep."
        ),
        "items": (
            ("pet_adv_marks", "Advanced Taming Marks (15 000 pts/u)", 15_000, "Marques de Dressage Avancées (Advanced Marks)"),
            ("pet_common_marks", "Common Taming Marks (1 150 pts/u)", 1_150, "Marques de Dressage Communes (Common Marks)"),
            ("charm_design", "Score Charmes Gouverneur (70 pts/pt)", 70, "Charm Design (Plan de Charme)"),
            ("master_emblem", "Master Emblem Expert (6 000 pts/u)", 6_000, "Emblèmes d'Affinité Expert"),
            ("master_manuscript", "Master's Manuscript (60 pts/u)", 60, "Manuscrits d'Expert (Manuscripts)"),
            ("roulette_spins", "Tirages Roulette Héros (8 000 pts/spin)", 8_000, "Gemmes (Hero Roulette - 1500/tirage)"),
        ),
    },
    {
        "jour": 4,
        "nom": "Jour 4 · Combat Training",
        "theme": "Troupes (T8=23, T9=30, T10=39), Charmes & Hero Gear",
        "palier_cible_recommande": 2,
        "raison_cible": "Visez le Coffre 1 ou 2 via la récolte naturelle en Tier-1. Conservez vos promotions et speedups réservés pour le KvK J4.",
        "paliers": (
            {"num": 1, "seuil": 60_000, "recompense": "500 Gemmes + 4h Accél. Entraînement + Ressources"},
            {"num": 2, "seuil": 180_000, "recompense": "1 Éclat Mythique + 1 000 Gemmes + 8h Accél. Entraînement"},
            {"num": 3, "seuil": 380_000, "recompense": "2 Éclats Mythiques + 1 500 Gemmes + 12h Accél. Entraînement"},
        ),
        "conseil": (
            "Viser le Coffre #1 ou #2 uniquement via la récolte naturelle continue de vos casernes (en Tier-1, 0 speedup). "
            "Ne dépensez des speedups (en Tier-1 avec Ministre +50%) que s'il vous reste un excédent au-delà de la réserve requise pour les promotions du KvK Jour 4."
        ),
        "items": (
            ("troops_trained", "Troupes entraînées (T8=23, T9=30, T10=39 pts)", 30, None),
            ("charm_design", "Score Charmes Gouverneur (70 pts/pt)", 70, "Charm Design (Plan de Charme)"),
            ("forgehammer", "Forgehammers utilisés (4 000 pts/u)", 4_000, "Forgehammer (Marteau de Forge)"),
            ("exclusive_widget", "Widgets d'Arme Exclusive (8 000 pts/u)", 8_000, "Coffres Widgets Arme Exclusive"),
            ("mithril", "Mithril (40 000 pts/u)", 40_000, "Mithril (Ascension Red Gear)"),
        ),
    },
    {
        "jour": 5,
        "nom": "Jour 5 · Basic Skills Up (Gear, Truegold & Speedups)",
        "theme": "Forgehammers, Widgets, Truegold & Tous Speedups (30 pts/m)",
        "palier_cible_recommande": 2,
        "raison_cible": "Journée polyvalente : complétez le Coffre 2 (160k pts) uniquement avec votre excédent libre de speedups recherche/construction.",
        "paliers": (
            {"num": 1, "seuil": 50_000, "recompense": "600 Gemmes + 3 Forgehammers + 10 Plans Charme"},
            {"num": 2, "seuil": 160_000, "recompense": "2 Éclats Mythiques + 1 200 Gemmes + 6 Forgehammers"},
            {"num": 3, "seuil": 340_000, "recompense": "3 Éclats Mythiques + 1 800 Gemmes + 10 Forgehammers"},
        ),
        "conseil": (
            "Utilisez votre excédent de speedups Recherche/Construction (30 pts/min) et l'EXP Hero Gear gratuit (0 pt KvK). "
            "Gardez votre Mithril et vos réserves Truegold pour le KvK."
        ),
        "items": (
            ("accel_tech", "Accélérateurs Recherche (min) — 30 pts/m", 30, "Accélérateurs Recherche (min)"),
            ("accel_const", "Accélérateurs Construction (min) — 30 pts/m", 30, "Accélérateurs Construction (min)"),
            ("forgehammer", "Forgehammers utilisés (4 000 pts/u)", 4_000, "Forgehammer (Marteau de Forge)"),
            ("exclusive_widget", "Widgets d'Arme Exclusive (8 000 pts/u)", 8_000, "Coffres Widgets Arme Exclusive"),
            ("truegold", "Truegold (Or Pur) dépensé (2 000 pts/u)", 2_000, "Truegold (Or Pur)"),
            ("mithril", "Mithril (40 000 pts/u)", 40_000, "Mithril (Ascension Red Gear)"),
        ),
    },
    {
        "jour": 6,
        "nom": "Jour 6 · Combat Training & Gov Gear",
        "theme": "Governor Gear (36 pts/pt) & Entraînement Troupes (T9=30, T10=39)",
        "palier_cible_recommande": 2,
        "raison_cible": "Récoltez vos Tier-1 naturels et n'utilisez du Governor Gear que sur votre surplus libre (KvK J5 rapporte 70 pts/pt vs 36 pts/pt ici).",
        "paliers": (
            {"num": 1, "seuil": 35_000, "recompense": "400 Gemmes + 3h Accél. Universels + Ressources"},
            {"num": 2, "seuil": 100_000, "recompense": "1 Éclat Mythique + 800 Gemmes + 6h Accél. Universels"},
            {"num": 3, "seuil": 220_000, "recompense": "2 Éclats Mythiques + 1 200 Gemmes + 10h Accél. Universels"},
        ),
        "conseil": (
            "⚠️ Attention au taux : le Governor Gear ne vaut que 36 pts/pt ici (contre 70 pts/pt en KvK J5 et Officer Type 2). "
            "Privilegiez la récolte de vos Tier-1 naturels."
        ),
        "items": (
            ("gov_gear_score", "Score Governor Gear (36 pts/pt)", 36, "Visions d'Artisan (Artisan's Vision)"),
            ("troops_trained", "Troupes entraînées (T8=23, T9=30, T10=39 pts)", 30, None),
        ),
    },
    {
        "jour": 7,
        "nom": "Jour 7 · Final Sprint (Hero Dev, Récolte & All-Round)",
        "theme": "Récolte, Héros, Pets, Truegold, Speedups & Gov Gear",
        "palier_cible_recommande": 2,
                "raison_cible": "Lancez vos marches de récolte 12h avant le reset UTC du Dimanche (gratuit) et complétez le Coffre 2 uniquement avec du Budget Libre.",
        "paliers": (
            {"num": 1, "seuil": 70_000, "recompense": "800 Gemmes + 1 Éclat Mythique + 6h Accél. Universels"},
            {"num": 2, "seuil": 210_000, "recompense": "2 Éclats Mythiques + 1 500 Gemmes + 12h Accél. Universels"},
            {"num": 3, "seuil": 450_000, "recompense": "4 Éclats Mythiques + 2 500 Gemmes + Coffre Sélection"},
        ),
        "conseil": (
            "Journée très complète : récoltez vos tuiles (2 500 Pain/Bois, 500 Pierre ou 100 Fer = 3 pts) dès 00h00 UTC, "
            "mais ne videz jamais vos réserves KvK avant la semaine de guerre."
        ),
        "items": (
            ("gather_res", "Récolte (2.5k Pain/Bois · 500 Pierre · 100 Fer = 3 pts)", 3, None),
            ("hero_shards_mythic", "Éclats Héros Mythique (Or — 3 040 pts/u)", 3_040, "Éclats Héros Mythique (Or)"),
            ("hero_shards_epic", "Éclats Héros Épique (Violet — 1 220 pts/u)", 1_220, "Éclats Héros Épique (Violet)"),
            ("pet_adv_marks", "Advanced Taming Marks (15 000 pts/u)", 15_000, "Marques de Dressage Avancées (Advanced Marks)"),
            ("truegold", "Truegold (Or Pur) dépensé (2 000 pts/u)", 2_000, "Truegold (Or Pur)"),
            ("sprint_accel_all", "Tous Speedups (Const/Rech/Train/Master) — 30 pts/m", 30, "Accélérateurs Universels (min)"),
            ("gov_gear_score", "Score Governor Gear (36 pts/pt)", 36, "Visions d'Artisan (Artisan's Vision)"),
        ),
    },
)

GAINS_CHIFFRES_SOG = {
    (1, 1): {"gemmes": 0},
    (1, 2): {"accel_h": 6},
    (1, 3): {"gemmes": 4000, "medailles": 1},
    (1, 4): {"tg": 15, "medailles": 1},
    (2, 1): {"gemmes": 600, "eclats_or": 1},
    (2, 2): {"gemmes": 1200, "eclats_or": 2, "widgets": 2},
    (2, 3): {"gemmes": 2000, "eclats_or": 3, "widgets": 3},
    (3, 1): {"gemmes": 500, "accel_h": 4},
    (3, 2): {"gemmes": 1000, "eclats_or": 1, "accel_h": 8},
    (3, 3): {"gemmes": 1500, "eclats_or": 2, "accel_h": 12},
    (4, 1): {"gemmes": 400, "accel_h": 3},
    (4, 2): {"gemmes": 800, "eclats_or": 1, "accel_h": 6},
    (4, 3): {"gemmes": 1200, "eclats_or": 2, "accel_h": 10},
    (5, 1): {"gemmes": 500, "accel_h": 3},
    (5, 2): {"gemmes": 1000, "eclats_or": 1, "adv_marks": 2},
    (5, 3): {"gemmes": 1500, "eclats_or": 2, "adv_marks": 5},
    (6, 1): {"gemmes": 600, "hammers": 3},
    (6, 2): {"gemmes": 1200, "eclats_or": 2, "hammers": 6},
    (6, 3): {"gemmes": 1800, "eclats_or": 3, "hammers": 10},
    (7, 1): {"gemmes": 800, "eclats_or": 1, "accel_h": 6},
    (7, 2): {"gemmes": 1500, "eclats_or": 2, "accel_h": 12},
    (7, 3): {"gemmes": 2500, "eclats_or": 4, "widgets": 2},
}


def extraire_actions_roadmaps_sog(
    user, inv_map: dict, jours_avant_kvk: int = 14
) -> dict[int, list[dict]]:
    """
    Sélectionne pour chaque jour du SoG la séquence exacte d'améliorations réelles
    issues des roadmaps (Bâtiments, Héros, Widgets, Troupes, Recherches, Pets, Équipements)
    alignée sur le barème officiel des 7 stages.
    """
    from apps.alliance.models import ConfigurationServeur
    from core.building_engine import construire_tableau_bord_batiments
    from core.gear_engine import simuler_roadmap_hero_gear
    from core.hero_engine import (
        STRATEGIES_HEROS,
        construire_tableau_bord_heros,
        evaluer_generation_serveur,
    )
    from core.pet_engine import STRATEGIES_PETS, construire_tableau_bord_pets
    from core.tech_engine import construire_optimiseur_academie
    from core.troop_engine import (
        PUISSANCE_PAR_UNITE,
        planifier_entrainement_kvk_j4,
        simuler_multimarches_bear_hunt,
    )

    actions_par_jour: dict[int, list[dict]] = {i: [] for i in range(1, 8)}

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    kid_srv = config_srv.kingdom_id if config_srv else 2236
    radar_gen = evaluer_generation_serveur(age_srv, kid_srv)

    # --- JOUR 1 : BÂTIMENTS & TRUEGOLD (2 000 pts/TG, 30 pts/min) ---
    if hasattr(user, "batiments"):
        bilan_bat = construire_tableau_bord_batiments(
            batiments_qs=user.batiments.all(),
            stocks={
                "truegold": inv_map.get("Truegold (Or Pur)", 0),
                "tempered_tg": inv_map.get("Tempered Truegold (TTG)", 0),
                "accel_const": inv_map.get("Accélérateurs Construction (min)", 0),
            },
            bonus_vitesse_const_pct=float(
                getattr(user, "bonus_vitesse_construction", 120.0) or 120.0
            ),
            jours_avant_kvk=jours_avant_kvk,
            deux_files_construction=bool(
                getattr(user, "deux_files_construction", False)
            ),
        )
        cumul_j1 = 0
        for step in bilan_bat.get("roadmap", []):
            if not step.get("faisable"):
                continue
            pts_step = int(step.get("pts_kvk", 0))
            actions_par_jour[1].append(
                {
                    "titre": f"🏰 {step['batiment']} : {step['action']}",
                    "detail": f"Coût : {step['cout']} · Durée : {step['duree_txt']}",
                    "pts_estimes": pts_step,
                    "url": "/batiments/",
                    "action_directe": {
                        "type": "batiment",
                        "batiment_nom": step["batiment"],
                        "cout_tg": step.get("cout_tg", 0),
                        "cout_ttg": step.get("cout_ttg", 0),
                    }
                    if step.get("est_etape_immediate")
                    else None,
                }
            )
            cumul_j1 += pts_step
            if cumul_j1 >= 260_000 or len(actions_par_jour[1]) >= 4:
                break

    # --- JOUR 2 : HÉROS, WIDGETS (8 000 pts) & FORGEHAMMERS (4 000 pts) ---
    if hasattr(user, "heros") and user.heros.exists():
        bilan_heros = construire_tableau_bord_heros(
            heros_qs=user.heros.all(),
            stocks={
                "eclats_or": inv_map.get("Éclats Héros Mythique (Or)", 0),
                "eclats_violet": inv_map.get("Éclats Héros Épique (Violet)", 0),
                "eclats_bleu": inv_map.get("Éclats Héros Rare (Bleu)", 0),
                "widgets_generiques": inv_map.get("Coffres Widgets Arme Exclusive", 0),
            },
            gen_serveur_max=radar_gen["gen_actuelle"],
            strategie=STRATEGIES_HEROS[0],
        )
        cumul_j2 = 0
        for eh in [e for e in bilan_heros.get("etapes_eclats", []) if e.get("faisable")]:
            pts_u = 3_040 if "Mythique" in eh.get("item_sac", "") else 1_220
            pts_e = int(eh.get("cout", 0)) * pts_u
            actions_par_jour[2].append(
                {
                    "titre": f"⭐ {eh['hero']} : {eh['de_label']} ➡️ {eh['vers_label']}",
                    "detail": f"Coût : {eh['cout']} éclats ({eh.get('spec_dispo', 0)} nominatifs)",
                    "pts_estimes": pts_e,
                    "url": f"/heros/?sel={eh['hero_id']}",
                    "action_directe": {
                        "type": "hero_eclat",
                        "hero_id": eh["hero_id"],
                        "vers_etoiles": eh["vers"],
                        "cout_eclats": eh["cout"],
                        "item_sac": eh.get("item_sac", ""),
                    },
                }
            )
            cumul_j2 += pts_e
            if cumul_j2 >= 320_000 or len(actions_par_jour[2]) >= 4:
                break

        if cumul_j2 < 320_000:
            for ew in [w for w in bilan_heros.get("etapes_widgets", []) if w.get("faisable")]:
                pts_w = int(ew.get("cout_widgets", 0)) * 8_000
                actions_par_jour[2].append(
                    {
                        "titre": f"🗡️ Arme {ew['hero']} : +{ew['de']} ➡️ +{ew['vers']}",
                        "detail": f"Coût : {ew['cout_widgets']} widgets · {ew['debloque']}",
                        "pts_estimes": pts_w,
                        "url": f"/heros/?sel={ew['hero_id']}",
                        "action_directe": {
                            "type": "hero_widget",
                            "hero_id": ew["hero_id"],
                            "vers_lvl": ew["vers"],
                            "cout_widgets": ew["cout_widgets"],
                        },
                    }
                )
                cumul_j2 += pts_w
                if cumul_j2 >= 320_000 or len(actions_par_jour[2]) >= 5:
                    break

    # --- JOUR 3 : BASIC SKILLS UP (FAMILIERS 50 pts/pt & CHARMES) ---
    if hasattr(user, "pets") and user.pets.exists():
        bilan_pets = construire_tableau_bord_pets(
            pets_qs=user.pets.all(),
            stocks={
                "food": inv_map.get("Nourriture de Familier (Pet Food)", 0),
                "manuals": inv_map.get("Manuels de Croissance (Growth Manuals)", 0),
                "potions": inv_map.get("Potions Nutritives (Nutrient Potions)", 0),
                "medallions": inv_map.get("Médaillons de Promotion (Promotion Medallions)", 0),
                "adv_marks": inv_map.get("Marques de Dressage Avancées (Advanced Marks)", 0),
            },
            age_serveur=age_srv,
            strategie=STRATEGIES_PETS[0],
        )
        for c_pet in bilan_pets.get("cartes", []):
            if c_pet.get("debloque") and c_pet.get("niveau", 1) < c_pet.get("niv_max", 100):
                actions_par_jour[3].append(
                    {
                        "titre": f"🐺 Familier {c_pet['nom_fr']} : monter avec Pet Food (50 pts/pt · 0 pt KvK)",
                        "detail": f"Niveau actuel : {c_pet['niveau']} / {c_pet['niv_max']}",
                        "pts_estimes": 25_000,
                                                "url": f"/pets/?sel={c_pet['id']}",
                        "action_directe": None,
                    }
                )
                break

    # --- JOUR 4 : COMBAT TRAINING (T8=23, T9=30, T10=39 pts) ---
    if hasattr(user, "troupes"):
        troupes_qs = list(user.troupes.all())
        troupes_prom = sum(int(t.qte_a_promouvoir or 0) for t in troupes_qs)
        effectifs_map = {"Infanterie": 0, "Cavalerie": 0, "Archers": 0}
        tier_cible = "T10"
        for t in troupes_qs:
            cl = str(t.classe or "")
            if "inf" in cl.lower():
                effectifs_map["Infanterie"] += int(t.effectif_total or 0)
            elif "cav" in cl.lower():
                effectifs_map["Cavalerie"] += int(t.effectif_total or 0)
            elif "arc" in cl.lower():
                effectifs_map["Archers"] += int(t.effectif_total or 0)
            if t.tier_actuel in PUISSANCE_PAR_UNITE:
                tier_cible = t.tier_actuel

        cap_marche_estimee = max(sum(effectifs_map.values()) // 3, 100_000)
        bear_sim = simuler_multimarches_bear_hunt(
            nb_marches=6,
            capacite_marche=cap_marche_estimee,
            gen_serveur=3,
            effectifs_casernes=effectifs_map,
        )
        besoin_inf_radiant = int(round(cap_marche_estimee * 3 * 0.516))
        manque_inf_radiant = max(0, besoin_inf_radiant - effectifs_map["Infanterie"])

        plan_trp = planifier_entrainement_kvk_j4(
            tier_cible=tier_cible,
            bonus_vitesse_base_pct=120.0,
            ministre_education_j4=True,
            total_acc_dispo_min=(
                inv_map.get("Accélérateurs Entraînement (min)", 0)
                + inv_map.get("Accélérateurs Universels (min)", 0)
            ),
            jours_avant_kvk_j4=jours_avant_kvk + 3,
            unites_deja_a_promouvoir=troupes_prom,
            manque_bear_unites=bear_sim["manque_arc"] + bear_sim["manque_cav"] + bear_sim["manque_inf"],
            manque_inf_radiant=manque_inf_radiant,
            manque_arc_bear=bear_sim["manque_arc"],
            manque_cav_bear=bear_sim["manque_cav"],
            gain_hebdo_acc_jours=3.5,
        )

        # Barème officiel relevé : T8=23, T9=30, T10=39 pts
        bareme_tier = {"T8": 23, "T9": 30, "T10": 39}
        pts_par_t_moins_1 = bareme_tier.get(plan_trp["tier_hors_kvk"], 30)

        if plan_trp["peut_depenser_ailleurs"] and plan_trp["troupes_t_moins_1_event_hors_kvk"] > 0:
            repartition = []
            if plan_trp["alloc_event_inf"] > 0:
                repartition.append(f"{plan_trp['alloc_event_inf']:,} Inf")
            if plan_trp["alloc_event_cav"] > 0:
                repartition.append(f"{plan_trp['alloc_event_cav']:,} Cav")
            if plan_trp["alloc_event_arc"] > 0:
                repartition.append(f"{plan_trp['alloc_event_arc']:,} Arc")

            qte_event = plan_trp["troupes_t_moins_1_event_hors_kvk"]
            actions_par_jour[4].append(
                {
                    "titre": (
                        f"⚔️ Entraîner +{qte_event:,} {plan_trp['tier_hors_kvk']} "
                        f"({' · '.join(repartition)}) avec Ministre Éducation (+50%)"
                    ),
                    "detail": (
                        f"Surplus autorisé : {plan_trp['excedent_promo_jours']} j. "
                        f"(Réserve de {plan_trp['speedups_reserves_promo_jours']} j. sanctuarisée pour les promotions {plan_trp['tier_cible']} au KvK J4)"
                    ),
                    "pts_estimes": qte_event * pts_par_t_moins_1,
                    "url": "/troupes/",
                    "action_directe": None,
                }
            )
        else:
            actions_par_jour[4].append(
                {
                    "titre": f"🔒 Aucun speedup excédentaire — Conserver 100% pour les promotions KvK J4 ({plan_trp['tier_hors_kvk']} ➡️ {plan_trp['tier_cible']})",
                    "detail": (
                        f"Stock projeté J4 : {plan_trp['stock_projete_kvk_jours']} j. | "
                        f"Réserve requise promotions J4 : {plan_trp['speedups_reserves_promo_jours']} j."
                    ),
                    "pts_estimes": 0,
                    "url": "/troupes/",
                    "action_directe": None,
                }
            )

    # --- JOUR 5 : BASIC SKILLS UP (RECHERCHES 30 pts/m & HERO GEAR 4 000 pts/Hammer) ---
    etat_acad = getattr(user, "etat_academie", None)
    if etat_acad:
        bilan_tech = construire_optimiseur_academie(
            niveaux_actuels=etat_acad.niveaux_tech_json or {},
            niveau_academie=etat_acad.niveau_academie,
            bonus_vitesse_pct=etat_acad.bonus_vitesse_pct,
            budget_accel_secondes=inv_map.get("Accélérateurs Recherche (min)", 0) * 60,
        )
        for st in bilan_tech.get("suggestions", [])[:2]:
            pts_t = int(round((int(st.get("sec_reduite", 0)) / 60.0) * 30))
            actions_par_jour[5].append(
                {
                    "titre": f"🔬 Recherche : {st['nom']} (Lv. {st['step']})",
                    "detail": f"Durée : {st['duree_str']} · {st.get('badge') or st['arbre_nom']}",
                    "pts_estimes": pts_t,
                    "url": "/recherches/",
                    "action_directe": {
                        "type": "tech",
                        "tech_id": st["tech_id"],
                        "step": st["step"],
                    },
                }
            )

    if hasattr(user, "hero_gear"):
        ratios = {
            "Infanterie": getattr(user, "ratio_infanterie", 50),
            "Cavalerie": getattr(user, "ratio_cavalerie", 20),
            "Archers": getattr(user, "ratio_archers", 30),
        }
        rm_hero = simuler_roadmap_hero_gear(
            list(user.hero_gear.values()),
            {
                "xp_gear": inv_map.get("EXP d'Équipement Héros (Points)", 0),
                "hammers": inv_map.get("Forgehammer (Marteau de Forge)", 0),
                "mythic_gear": inv_map.get("Coffres Équipement Mythique Héros", 0),
                "mithril": inv_map.get("Mithril (Ascension Red Gear)", 0),
            },
            ratios,
            {"Défense": 1.3, "Attaque": 1.3, "PV (Santé)": 1.2, "Létalité": 1.2},
        )
        for step in [r for r in rm_hero if r.get("faisable")][:2]:
            pts_g = (
                step.get("hammers_req", 0) * 4_000
                + step.get("mithril_req", 0) * 40_000
            )
            actions_par_jour[5].append(
                {
                    "titre": f"🔨 {step['action']}",
                    "detail": f"{step['gain_stat']} · Coût : {step['cout_str']}",
                    "pts_estimes": pts_g,
                    "url": "/gear/",
                    "action_directe": None,
                }
            )

    # --- JOUR 7 : FINAL SPRINT (RÉCOLTE GRATUITE 3 pts / 2.5k Pain-Bois, 500 Pierre, 100 Fer) ---
    actions_par_jour[7].append(
        {
            "titre": "🌾 Lancer 4 marches de récolte 12h avant le reset UTC du Dimanche",
            "detail": "Récolte gratuite : 2 500 Pain/Bois, 500 Pierre ou 100 Fer = 3 pts",
            "pts_estimes": 25_000,
            "url": "/troupes/",
            "action_directe": None,
        }
    )

    return actions_par_jour


def simuler_plan_sog_7_jours(
    stocks: dict[str, int],
    inventaire_qs,
    historique_qs,
    jours_avant_kvk: int = 14,
    mode_allocation: str = "ARBITRAGE_ROI",
    quantites_saisies: dict[str, int] | None = None,
    actions_roadmaps: dict[int, list[dict]] | None = None,
) -> dict:
    """
    Construit le plan d'action Strongest Governor (7 jours) basé directement sur
    les améliorations concrètes issues des roadmaps du joueur.
    """
    roadmaps = actions_roadmaps or {}
    jours_res = []
    score_total_sog = 0
    coffres_3_debloques = 0

    totaux_recompenses = {
        "gemmes": 0,
        "eclats_or": 0,
        "tg": 0,
        "accel_h": 0,
        "widgets": 0,
        "hammers": 0,
        "adv_marks": 0,
        "total_coffres_debloques": 0,
    }

        for j_meta in JOURS_SOG_7:
        num_j = j_meta["jour"]
        paliers_meta = j_meta["paliers"]
        c_max = paliers_meta[-1]["seuil"]
        num_cible = min(j_meta["palier_cible_recommande"], len(paliers_meta))
        seuil_cible_reco = paliers_meta[num_cible - 1]["seuil"]

        actions_jour = list(roadmaps.get(num_j, []))
        pts_jour = sum(int(a.get("pts_estimes", 0)) for a in actions_jour)

        paliers_detailles = []
        coffres_valides = 0
        for p in paliers_meta:
            atteint = pts_jour >= p["seuil"]
            if atteint:
                coffres_valides += 1
                totaux_recompenses["total_coffres_debloques"] += 1
                gains_p = GAINS_CHIFFRES_SOG.get((num_j, p["num"]), {})
                for k_gain, v_gain in gains_p.items():
                    totaux_recompenses[k_gain] = totaux_recompenses.get(k_gain, 0) + v_gain

            paliers_detailles.append(
                {
                    "num": p["num"],
                    "seuil": p["seuil"],
                    "recompense": p["recompense"],
                    "atteint": atteint,
                    "est_cible_reco": p["num"] == num_cible,
                    "manque": max(0, p["seuil"] - pts_jour),
                }
            )

        if coffres_valides == len(paliers_meta):
            coffres_3_debloques += 1
        score_total_sog += pts_jour

        if pts_jour >= seuil_cible_reco:
            niveau_risque = "VERT"
        elif actions_jour:
            niveau_risque = "ORANGE"
        else:
            niveau_risque = "ROUGE"

        jours_res.append(
            {
                "jour": num_j,
                "nom": j_meta["nom"],
                "theme": j_meta["theme"],
                "palier_cible_recommande": num_cible,
                "raison_cible": j_meta["raison_cible"],
                "paliers": paliers_detailles,
                "conseil": j_meta["conseil"],
                "actions_roadmap": actions_jour,
                "pts_jour": pts_jour,
                "coffres_valides": coffres_valides,
                "pct_coffre_3": min(100, round((pts_jour / max(1, c_max)) * 100)),
                "niveau_risque": niveau_risque,
            }
        )

    return {
        "mode_allocation": mode_allocation,
        "jours_avant_kvk": jours_avant_kvk,
        "jours": jours_res,
        "score_total": score_total_sog,
        "coffres_3_debloques": coffres_3_debloques,
        "totaux_recompenses": totaux_recompenses,
    }