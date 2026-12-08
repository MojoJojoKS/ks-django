from datetime import timedelta
from django.utils import timezone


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
            "categorie": "⏱️ Accélérateurs Universels",
            "disponible_label": f"{speedups_min:,} min ({speedups_min // 60} h)",
            "pret": speedups_min >= 1800,
            "actions": [f"{speedups_min // 60} heures disponibles en sac"]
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
            "conseil": "Toujours utiliser les objets d'accélération (jamais de gemmes directes = 0 pt).",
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
