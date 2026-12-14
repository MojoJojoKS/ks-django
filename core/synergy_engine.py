from datetime import timedelta
from django.utils import timezone
from core.building_engine import construire_tableau_bord_batiments
from core.gear_engine import (
    analyser_timing_kvk_equipements,
    simuler_roadmap_charmes,
    simuler_roadmap_gov_gear,
    simuler_roadmap_hero_gear,
)
from core.tech_engine import construire_optimiseur_academie
from core.troop_engine import detecter_jours_avant_kvk_j4, planifier_entrainement_kvk_j4

def construire_radar_hors_kvk_vs_kvk(user, inv_dict: dict, age_serveur: int = 100, decalage_cycle: int = 0) -> dict:
    """
    Agrège sur le Dashboard principal toutes les actions autorisées Hors-KvK
    et les réserves sécurisées pour le prochain KvK Prep.
    """
    info_kvk = detecter_jours_avant_kvk_j4(age_serveur=age_serveur, decalage_cycle=decalage_cycle)
    jours_j1 = max(0, info_kvk["jours"] - 3)
    jours_j2 = max(0, info_kvk["jours"] - 2)
    jours_j4 = info_kvk["jours"]

    olander_obj = user.experts.filter(expert_id="olander", debloque=True).first() if hasattr(user, "experts") else None
    olander_lvl = int(olander_obj.skill_1_niv) if olander_obj else 0

    actions_hors_kvk = []
    reserves_kvk = []

    # 1. Bâtiments
    bilan_bat = construire_tableau_bord_batiments(
        batiments_qs=user.batiments.all(),
        stocks={
            "truegold": inv_dict.get("Truegold (Or Pur)", 0),
            "tempered_tg": inv_dict.get("Tempered Truegold (TTG)", 0),
            "accel_const": inv_dict.get("Accélérateurs Construction (min)", 0),
        },
        bonus_vitesse_const_pct=float(getattr(user, "bonus_vitesse_construction", 120.0) or 120.0),
        olander_oration_lvl=olander_lvl,
        jours_avant_kvk=jours_j1,
        deux_files_construction=bool(getattr(user, "deux_files_construction", False)),
    )
    for act in bilan_bat["plan_hors_kvk"]["actions_autorisees"][:2]:
        actions_hors_kvk.append({
            "module": "🏰 Bâtiments",
            "titre": f"{act['batiment']} : {act['action']}",
            "url": "/batiments/",
        })
    if bilan_bat["simu_kvk_j1"]["pts_kvk_j1"] > 0:
        reserves_kvk.append({
            "jour": "KvK Jour 1",
            "module": "🏰 Truegold & Const.",
            "pts": bilan_bat["simu_kvk_j1"]["pts_kvk_j1"],
            "url": "/batiments/",
        })

    # 2. Recherches Académie
    etat_acad = getattr(user, "etat_academie", None)
    if etat_acad:
        total_acc_rech = inv_dict.get("Accélérateurs Recherche (min)", 0) + inv_dict.get("Accélérateurs Universels (min)", 0)
        bilan_tech = construire_optimiseur_academie(
            niveaux_actuels=etat_acad.niveaux_tech_json or {},
            niveau_academie=etat_acad.niveau_academie,
            bonus_vitesse_pct=etat_acad.bonus_vitesse_pct,
            budget_accel_secondes=total_acc_rech * 60,
            jours_avant_kvk_j2=jours_j2,
            olander_oration_lvl=olander_lvl,
        )
        pka = bilan_tech["plan_kvk_acad"]
        if pka["file_hors_kvk"]:
            st = pka["file_hors_kvk"][0]
            actions_hors_kvk.append({
                "module": "🔬 Académie",
                "titre": f"{st['nom']} Lv.{st['step']} ({st['duree_str']} · 0 speedup)",
                "url": "/recherches/",
            })
        if pka["pts_kvk_stock_accel"] > 0:
            reserves_kvk.append({
                "jour": "KvK Jour 2",
                "module": "🔬 Speedups Recherche",
                "pts": pka["pts_kvk_stock_accel"],
                "url": "/recherches/",
            })

    # 3. Troupes (Production continue T-1 Hors-KvK + Surplus d'événement à points + Promotion KvK J4)
    from core.troop_engine import PUISSANCE_PAR_UNITE, simuler_multimarches_bear_hunt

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
        tiers_trouves = [t.tier_actuel for t in troupes_qs if t.tier_actuel in PUISSANCE_PAR_UNITE]
        if tiers_trouves:
            tier_cible = max(tiers_trouves, key=lambda x: int(x.replace("T", "")))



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
        total_acc_dispo_min=inv_dict.get("Accélérateurs Entraînement (min)", 0) + inv_dict.get("Accélérateurs Universels (min)", 0),
        jours_avant_kvk_j4=jours_j4,
        unites_deja_a_promouvoir=troupes_prom,
        manque_bear_unites=bear_sim["manque_arc"] + bear_sim["manque_cav"] + bear_sim["manque_inf"],
        manque_inf_radiant=manque_inf_radiant,
        manque_arc_bear=bear_sim["manque_arc"],
        manque_cav_bear=bear_sim["manque_cav"],
        gain_hebdo_acc_jours=3.5,
        olander_oration_lvl=olander_lvl,
    )

    actions_hors_kvk.append({
        "module": "⚔️ Casernes (Continu)",
        "titre": f"Former des {plan_trp['tier_hors_kvk']} en continu sans speedups (+{plan_trp['troupes_formees_hors_kvk']:,} d'ici J4)",
        "url": "/troupes/",
    })

    # Recommandation dédiée si un surplus de speedups est disponible pour un événement à points
    if plan_trp["peut_depenser_ailleurs"] and plan_trp["troupes_t_moins_1_event_hors_kvk"] > 0:
        details_classes = []
        if plan_trp["alloc_event_inf"] > 0:
            details_classes.append(f"{plan_trp['alloc_event_inf']:,} Inf")
        if plan_trp["alloc_event_cav"] > 0:
            details_classes.append(f"{plan_trp['alloc_event_cav']:,} Cav")
        if plan_trp["alloc_event_arc"] > 0:
            details_classes.append(f"{plan_trp['alloc_event_arc']:,} Arc")

        actions_hors_kvk.append({
            "module": "🎯 Event Entraînement",
            "titre": (
                f"Surplus autorisé ({plan_trp['speedups_utilisables_event_jours']} j.) : accélérer "
                f"+{plan_trp['troupes_t_moins_1_event_hors_kvk']:,} {plan_trp['tier_hors_kvk']} "
                f"({' · '.join(details_classes)}) pendant SG / Brawl"
            ),
            "url": "/troupes/",
        })

    if plan_trp["points_kvk_total_j4"] > 0:
        reserves_kvk.append({
            "jour": "KvK Jour 4",
            "module": f"⚔️ Promotions ({plan_trp['total_a_promouvoir_j4']:,} {plan_trp['tier_cible']})",
            "pts": plan_trp["points_kvk_total_j4"],
            "url": "/troupes/",
        })


    # 4. Équipements (EXP Hero Gear Hors-KvK vs Charmes/Gov Gear/Hammers KvK)
    ratios = {
        "Infanterie": user.ratio_infanterie,
        "Cavalerie": user.ratio_cavalerie,
        "Archers": user.ratio_archers,
    }
    rm_hero = simuler_roadmap_hero_gear(
        list(user.hero_gear.values()),
        {
            "xp_gear": inv_dict.get("EXP d'Équipement Héros (Points)", 0),
            "hammers": inv_dict.get("Forgehammer (Marteau de Forge)", 0),
            "mythic_gear": inv_dict.get("Coffres Équipement Mythique Héros", 0),
            "mithril": inv_dict.get("Mithril (Ascension Red Gear)", 0),
        },
        ratios,
        {"Défense": 1.3, "Attaque": 1.3, "PV (Santé)": 1.2, "Létalité": 1.2},
    )
    rm_charmes = simuler_roadmap_charmes(
        list(user.charmes.values("piece", "classe", "slot_num", "niveau")),
        {
            "guides": inv_dict.get("Charm Guide (Guide de Charme)", 0),
            "designs": inv_dict.get("Charm Design (Plan de Charme)", 0),
            "secrets": inv_dict.get("Charm Secret (Joyau de Charme)", 0),
        },
        ratios,
    )
    timing_gear = analyser_timing_kvk_equipements(
        gov_faisables=[],
        charmes_faisables=[r for r in rm_charmes if r["faisable"]],
        hero_faisables=[r for r in rm_hero if r["faisable"]],
        jours_avant_kvk_j1=jours_j1,
        olander_oration_lvl=olander_lvl,
    )
    for hg in timing_gear["hors_kvk_immediat"][:2]:
        actions_hors_kvk.append({
            "module": "🔨 Hero Gear",
            "titre": f"{hg['action']} (0 pt KvK)",
            "url": "/gear/",
        })
    if timing_gear["total_pts_kvk"] > 0:
        reserves_kvk.append({
            "jour": "KvK J1/J4/J5",
            "module": "🛡️ Charmes & Hammers",
            "pts": timing_gear["total_pts_kvk"],
            "url": "/gear/",
        })
    # 5. Familiers (Pet Food Hors-KvK vs Advanced Marks & Avancements KvK J3)
    adv_marks = inv_dict.get("Marques de Dressage Avancées (Advanced Marks)", inv_dict.get("Wild Marks", 0))
    manuals = inv_dict.get("Manuels de Croissance (Growth Manuals)", 0)
    potions = inv_dict.get("Potions Nutritives (Nutrient Potions)", 0)
    medallions = inv_dict.get("Médaillons de Promotion (Promotion Medallions)", 0)

    mult_ol = 1.0 + (olander_lvl * 0.02)
    pts_pets_j3 = int(round(((adv_marks * 15000) + (manuals * 4000) + (potions * 20000) + (medallions * 50000)) * mult_ol))
    if pts_pets_j3 > 0:
        reserves_kvk.append({
            "jour": "KvK Jour 3",
            "module": "🐺 Familiers (Marks & Avanc.)",
            "pts": pts_pets_j3,
            "url": "/pets/",
        })

    # 6. Experts / Maîtres (File passive Hors-KvK vs Manuscrits, Emblèmes & Speedups J5)
    man_exp = inv_dict.get("Manuscrits d'Expert (Manuscripts)", 0)
    acc_exp = inv_dict.get("Accélérateurs Compétence Expert (min)", 0)
    emb_exp = inv_dict.get("Emblèmes d'Affinité Génériques", 0)
    pts_masters_j5 = int(round(((acc_exp * 30) + (man_exp * 350) + (emb_exp * 6000)) * (1.0 + olander_lvl * 0.02)))
    if pts_masters_j5 > 0:
        reserves_kvk.append({
            "jour": "KvK Jour 5",
            "module": "🎓 Master Academy",
            "pts": pts_masters_j5,
            "url": "/masters/",
        })

    actions_hors_kvk.insert(
        0,
        {
            "module": "🔥 Truegold Crucible",
            "titre": "Effectuer vos 5 raffinages quotidiens (50k Pain/Bois/Pierre/Fer → ~11 TG/j)",
            "url": "/batiments/",
        },
    )


    return {
        "jours_avant_kvk_j1": jours_j1,
        "date_kvk_j4": info_kvk["date_j4"],
        "actions_hors_kvk": actions_hors_kvk,
        "reserves_kvk": reserves_kvk,
        "total_pts_kvk_projetes": sum(r["pts"] for r in reserves_kvk),
    }


def construire_resume_accueil_events(
    user, besoins_rm: dict, details_rm: dict, inv_dict: dict
) -> dict:
    """Prépare les données du widget Événements & Synergies pour la Vue d'ensemble (/)."""
    from apps.events.models import EvenementAlliance, SuiviMobilisationAlliance

    maintenant = timezone.now()
    fenetre_prepa = maintenant + timedelta(hours=24)

    events_actifs = []
    slugs_actifs = set()
    for evt_a in EvenementAlliance.objects.filter(
        actif=True, date_heure_utc__lte=fenetre_prepa
    ):
        duree = max(1, int(evt_a.duree_jours or 1))
        if evt_a.date_heure_utc + timedelta(days=duree, hours=6) >= maintenant:
            events_actifs.append(
                {
                    "titre": evt_a.titre,
                    "categorie": evt_a.get_categorie_display(),
                    "en_cours": evt_a.date_heure_utc <= maintenant,
                    "date_debut": evt_a.date_heure_utc,
                    "duree_jours": evt_a.duree_jours,
                    "consignes": evt_a.consignes,
                }
            )
            if evt_a.outil_slug:
                slugs_actifs.add(evt_a.outil_slug)

    suivi_mob = None
    if "mobilization" in slugs_actifs:
        suivi_mob, _ = SuiviMobilisationAlliance.objects.get_or_create(
            joueur=user,
            date_jour=maintenant.date(),
        )

    matrice = construire_matrice_synergies(
        inventaire_dict=inv_dict,
        besoins_rm=besoins_rm,
        details_rm=details_rm,
        events_actifs_slugs=slugs_actifs,
        uniquement_prets=True,
    )

    return {
        "events_actifs": events_actifs,
        "suivi_mob": suivi_mob,
        "nb_ameliorations_pretes": matrice["nb_pretes"],
        "totaux_events": matrice["totaux_events"],
        "arm_gear_actif": matrice["arm_gear_actif"],
        "arm_shard_actif": matrice["arm_shard_actif"],
    }


def construire_matrice_synergies(
    inventaire_dict: dict,
    besoins_rm: dict,
    details_rm: dict,
    events_actifs_slugs: set | None = None,
    uniquement_prets: bool = False,
) -> dict:
    """
    Centralise toutes les améliorations disponibles du joueur, calcule les scores
    cumulés par événement et filtre optionnellement sur les ressources prêtes.
    """
    actifs = events_actifs_slugs or set()

    hammers_rm = int(besoins_rm.get("hammers", 0))
    hammers_sac = int(inventaire_dict.get("Forgehammer (Marteau de Forge)", 0))
    gov_score = int(besoins_rm.get("gov_score", 0))
    charm_score = int(besoins_rm.get("charm_score", 0))
    tg_sac = int(inventaire_dict.get("Truegold (Or Pur)", 0))
    mithril_sac = int(inventaire_dict.get("Mithril (Ascension Red Gear)", 0))
    shards_sac = int(inventaire_dict.get("Éclats Héros Mythique (Or)", 0))
    speedups_min = int(inventaire_dict.get("Accélérateurs Universels (min)", 0))
    emblemes_spec = sum(
        int(v)
        for k, v in inventaire_dict.items()
        if k.startswith("Emblèmes — ") and int(v) > 0
    )

    pts_mob_hammers = (hammers_rm // 20) * 480 if hammers_rm >= 20 else 0
    pts_mob_gov = (
        520
        if gov_score >= 8900
        else (420 if gov_score >= 6000 else (300 if gov_score >= 3000 else 0))
    )
    pts_mob_charm = (
        530
        if charm_score >= 4900
        else (410 if charm_score >= 2500 else (320 if charm_score >= 1200 else 0))
    )
    pts_mob_tg = (
        (tg_sac // 100) * 510 if tg_sac >= 100 else (350 if tg_sac >= 50 else 0)
    )
    pts_mob_shards = (
        (shards_sac // 30) * 390
        if shards_sac >= 30
        else (240 if shards_sac >= 10 else 0)
    )
    pts_mob_speedups = (
        (speedups_min // 3600) * 360
        if speedups_min >= 3600
        else (270 if speedups_min >= 1800 else 0)
    )

    pts_arm_gear_hammers = hammers_rm * 800
    pts_arm_gear_mithril = mithril_sac * 8000
    pts_arm_shard_shards = shards_sac * 125
    pts_arm_shard_emblemes = emblemes_spec * 200
    pts_arm_gov = gov_score * 3
    pts_arm_tg = tg_sac * 100
    pts_arm_speedups = speedups_min * 1

    lignes = [
        {
            "categorie": "🔨 Marteau de Forge (Hero Gear)",
            "disponible_label": f"{hammers_rm} planifiés ({hammers_sac} en sac)",
            "pret": hammers_rm > 0,
            "actions": details_rm.get("hammers", [])[:3],
            "pts_mob": pts_mob_hammers,
            "mobilization": f"+{pts_mob_hammers:,} pts (lots de 20 à 120 %)"
            if pts_mob_hammers > 0
            else "—",
            "pts_arm_gear": pts_arm_gear_hammers,
            "arm_gear": f"+{pts_arm_gear_hammers:,} pts (800/u)"
            if pts_arm_gear_hammers > 0
            else "0 pt",
            "pts_arm_shard": 0,
            "arm_shard": "❌ Non compté",
            "kvk": "Jour 4 (Équipement Héros)",
            "hog": "Jour Équipement / Puissance",
            "conseil": "Idéal quand Armement (Équipement) + Mobilisation sont actifs ensemble.",
        },
        {
            "categorie": "🛡️ Équipement Gouverneur (Satin / Fils / Visions)",
            "disponible_label": f"+{gov_score:,} score prêt"
            if gov_score > 0
            else "0 étape prête",
            "pret": gov_score > 0,
            "actions": details_rm.get("gov_score", [])[:3],
            "pts_mob": pts_mob_gov,
            "mobilization": f"+{pts_mob_gov:,} pts (palier 120 %)"
            if pts_mob_gov > 0
            else "—",
            "pts_arm_gear": pts_arm_gov,
            "arm_gear": f"+{pts_arm_gov:,} pts (3 pts/score)"
            if pts_arm_gov > 0
            else "0 pt",
            "pts_arm_shard": pts_arm_gov,
            "arm_shard": f"+{pts_arm_gov:,} pts (3 pts/score)"
            if pts_arm_gov > 0
            else "0 pt",
            "kvk": "Jour 2 & Jour 5 (Gov Gear)",
            "hog": "Jour Équipement Gouverneur",
            "conseil": "Compte dans les 2 versions d'Armement + KvK + Mobilisation.",
        },
        {
            "categorie": "💎 Charmes Gouverneur (Guides / Plans / Joyaux)",
            "disponible_label": f"+{charm_score:,} score prêt"
            if charm_score > 0
            else "0 étape prête",
            "pret": charm_score > 0,
            "actions": details_rm.get("charm_score", [])[:3],
            "pts_mob": pts_mob_charm,
            "mobilization": f"+{pts_mob_charm:,} pts (palier 120 %)"
            if pts_mob_charm > 0
            else "—",
            "pts_arm_gear": 0,
            "arm_gear": "❌ Non compté",
            "pts_arm_shard": 0,
            "arm_shard": "❌ Non compté",
            "kvk": "Jour 2 & Jour 5 (Charmes)",
            "hog": "Jour Charmes / Puissance",
            "conseil": "À réserver en priorité pour KvK Prep ou un palier 120 %/200 % Mobilisation.",
        },
        {
            "categorie": "🏰 TrueGold (Or Pur · Bâtiments TG)",
            "disponible_label": f"{tg_sac:,} en sac",
            "pret": tg_sac >= 50,
            "actions": details_rm.get("truegold", [])[:2],
            "pts_mob": pts_mob_tg,
            "mobilization": f"+{pts_mob_tg:,} pts (120 %)" if pts_mob_tg > 0 else "—",
            "pts_arm_gear": pts_arm_tg,
            "arm_gear": f"+{pts_arm_tg:,} pts (100/u)" if pts_arm_tg > 0 else "0 pt",
            "pts_arm_shard": pts_arm_tg,
            "arm_shard": f"+{pts_arm_tg:,} pts (100/u)" if pts_arm_tg > 0 else "0 pt",
            "kvk": "Jour 1 & Jour 5 (Construction)",
            "hog": "Jour Construction",
            "conseil": "Meilleure ressource polyvalente : score partout (KvK, Armement, Mobilisation).",
        },
        {
            "categorie": "🌟 Éclats Héros Mythique (Or)",
            "disponible_label": f"{shards_sac:,} en sac",
            "pret": shards_sac >= 10,
            "actions": [f"Ascension / Étoiles Héros Mythiques ({shards_sac} dispo)"]
            if shards_sac > 0
            else [],
            "pts_mob": pts_mob_shards,
            "mobilization": f"+{pts_mob_shards:,} pts (120 %)"
            if pts_mob_shards > 0
            else "—",
            "pts_arm_gear": 0,
            "arm_gear": "❌ Non compté",
            "pts_arm_shard": pts_arm_shard_shards,
            "arm_shard": f"+{pts_arm_shard_shards:,} pts (125/u)"
            if pts_arm_shard_shards > 0
            else "0 pt",
            "kvk": "Jour 3 (Développement Héros)",
            "hog": "Jour Héros",
            "conseil": "Ne jamais dépenser hors Armement (Éclats), KvK Jour 3 ou Mobilisation 200 %.",
        },
        {
            "categorie": "🔥 Mithril (Ascension Red Gear)",
            "disponible_label": f"{mithril_sac:,} en sac",
            "pret": mithril_sac > 0,
            "actions": [f"Ascension équipement rouge ({mithril_sac} Mithril)"]
            if mithril_sac > 0
            else [],
            "pts_mob": 0,
            "mobilization": "❌ Pas de mission dédiée",
            "pts_arm_gear": pts_arm_gear_mithril,
            "arm_gear": f"+{pts_arm_gear_mithril:,} pts (8 000/u)"
            if pts_arm_gear_mithril > 0
            else "0 pt",
            "pts_arm_shard": 0,
            "arm_shard": "❌ Non compté",
            "kvk": "Jour 4 (Équipement Héros)",
            "hog": "Jour Équipement",
            "conseil": "5 Mithrils = 40 000 pts (valide d'un coup les 4 paliers d'Armement Équipement).",
        },
        {
            "categorie": "🎓 Emblèmes Maîtres Nominatifs",
            "disponible_label": f"{emblemes_spec:,} en sac",
            "pret": emblemes_spec > 0,
            "actions": [f"Affinité Maîtres nominatifs ({emblemes_spec} dispo)"]
            if emblemes_spec > 0
            else [],
            "pts_mob": 0,
            "mobilization": "❌ Pas de mission dédiée",
            "pts_arm_gear": 0,
            "arm_gear": "❌ Non compté",
            "pts_arm_shard": pts_arm_shard_emblemes,
            "arm_shard": f"+{pts_arm_shard_emblemes:,} pts (200/u)"
            if pts_arm_shard_emblemes > 0
            else "0 pt",
            "kvk": "Jour Développement Experts",
            "hog": "—",
            "conseil": "Seuls les emblèmes nominatifs (Wilson, Valora, Pan...) comptent (pas les génériques).",
        },
        {
            "categorie": "⏱️ Accélérateurs Universels & Entraînement",
            "disponible_label": f"{speedups_min:,} min ({speedups_min // 60} h)",
            "pret": speedups_min >= 1800,
            "actions": [
                f"{speedups_min // 60} h dispo (~{int(speedups_min // 0.41):,} T9 formables avec Ministre +50%)"
            ]
            if speedups_min > 0
            else [],
            "pts_mob": pts_mob_speedups,
            "mobilization": f"+{pts_mob_speedups:,} pts (120 %)"
            if pts_mob_speedups > 0
            else "—",
            "pts_arm_gear": pts_arm_speedups,
            "arm_gear": f"+{pts_arm_speedups:,} pts (1 pt/min)"
            if pts_arm_speedups > 0
            else "0 pt",
            "pts_arm_shard": pts_arm_speedups,
            "arm_shard": f"+{pts_arm_speedups:,} pts (1 pt/min)"
            if pts_arm_speedups > 0
            else "0 pt",
            "kvk": "Jours 1, 2, 4 & 5",
            "hog": "Tous les jours selon type",
            "conseil": (
                "Pendant un événement à points, formez uniquement des Tier-1 (T9) avec Ministre Éducation (+50%) "
                "en priorisant Infanterie (Radiant Spire) et Archers (Bear Hunt), tout en gardant la réserve KvK J4."
            ),
        },

    ]

    totaux_events = {
        "mobilization": sum(x["pts_mob"] for x in lignes),
        "arm_gear": sum(x["pts_arm_gear"] for x in lignes),
        "arm_shard": sum(x["pts_arm_shard"] for x in lignes),
    }

    nb_total = len(lignes)
    nb_pretes = sum(1 for x in lignes if x["pret"])
    if uniquement_prets:
        lignes = [x for x in lignes if x["pret"]]

    return {
        "lignes": lignes,
        "nb_total": nb_total,
        "nb_pretes": nb_pretes,
        "totaux_events": totaux_events,
        "mob_actif": "mobilization" in actifs,
        "arm_gear_actif": "armament-gear" in actifs,
        "arm_shard_actif": "armament-shard" in actifs,
    }
