PALIERS_ARMEMENT = {
    "hero_shard": [
        {"palier": 1, "points": 680, "recompense": "Ressources sécurisées"},
        {"palier": 2, "points": 5100, "recompense": "16k EXP Héros + 135×5m Accél."},
        {"palier": 3, "points": 12000, "recompense": "4 700 Gemmes + Ressources"},
        {
            "palier": 4,
            "points": 20000,
            "recompense": "22 Visions d'Artisan + 10 Manuels Mythiques",
        },
    ],
    "hero_gear": [
        {"palier": 1, "points": 1300, "recompense": "Ressources sécurisées"},
        {"palier": 2, "points": 9700, "recompense": "16k EXP Héros + 135×5m Accél."},
        {"palier": 3, "points": 24000, "recompense": "4 700 Gemmes + Ressources"},
        {
            "palier": 4,
            "points": 38000,
            "recompense": "18 TrueGold + 10 Manuels Mythiques",
        },
    ],
}


def simuler_competition_armement(
    version: str,
    inventaire_dict: dict,
    besoins_roadmap: dict | None = None,
    details_roadmap: dict | None = None,
    utiliser_tout_le_stock: bool = False,
    autres_events_actifs: list | None = None,
    plan_mob: dict | None = None,
) -> dict:
    """
    Calcule :
    1. Les sources de points et les améliorations précises issues du plan d'avancement.
    2. Le plan minimal pour atteindre le Palier 4 sans sur-dépenser.
    3. Les missions validées simultanément dans les autres événements actifs.
    """
    besoins = besoins_roadmap or {}
    details = details_roadmap or {}
    autres_events = autres_events_actifs or []

    tg = (
        int(inventaire_dict.get("Truegold (Or Pur)", 0))
        if utiliser_tout_le_stock
        else int(besoins.get("truegold", 0))
    )
    ttg = (
        int(inventaire_dict.get("Tempered Truegold (TTG)", 0))
        if utiliser_tout_le_stock
        else 0
    )
    dust = (
        int(inventaire_dict.get("Truegold Dust (War Academy T11)", 0))
        if utiliser_tout_le_stock
        else 0
    )
    gov_score = int(besoins.get("gov_score", 0))
    speedups_min = (
        int(inventaire_dict.get("Accélérateurs Universels (min)", 0))
        if utiliser_tout_le_stock
        else int(besoins.get("speedups_libres_min", 0))
    )


    sources = []
    if version == "hero_gear":
        hammers = (
            int(inventaire_dict.get("Forgehammer (Marteau de Forge)", 0))
            if utiliser_tout_le_stock
            else int(besoins.get("hammers", 0))
        )
        mithril = (
            int(inventaire_dict.get("Mithril (Ascension Red Gear)", 0))
            if utiliser_tout_le_stock
            else int(besoins.get("mithril", 0))
        )
        widgets = (
            int(inventaire_dict.get("Coffres Widget Équipement Exclusif", 0))
            if utiliser_tout_le_stock
            else 0
        )

        if hammers > 0:
            sources.append(
                {
                    "cle": "hammers",
                    "label": f"Marteaux de Forge ({hammers})",
                    "points": hammers * 800,
                    "actions": details.get("hammers", []),
                }
            )
        if mithril > 0:
            sources.append(
                {
                    "cle": "mithril",
                    "label": f"Mithril ({mithril})",
                    "points": mithril * 8000,
                    "actions": [],
                }
            )
        if widgets > 0:
            sources.append(
                {
                    "cle": "widgets",
                    "label": f"Widgets Exclusifs ({widgets})",
                    "points": widgets * 1600,
                    "actions": [],
                }
            )
    else:
        eclats_or = int(inventaire_dict.get("Éclats Héros Mythique (Or)", 0))
        manuscrits = (
            int(inventaire_dict.get("Manuscrits d'Expert (Manuscripts)", 0))
            if utiliser_tout_le_stock
            else 0
        )
        emblemes_spec = sum(
            int(v)
            for k, v in inventaire_dict.items()
            if k.startswith("Emblèmes — ") and int(v) > 0
        )

        if eclats_or > 0:
            sources.append(
                {
                    "cle": "shards",
                    "label": f"Éclats Mythiques ({eclats_or})",
                    "points": eclats_or * 125,
                    "actions": [],
                }
            )
        if emblemes_spec > 0:
            sources.append(
                {
                    "cle": "emblemes",
                    "label": f"Emblèmes Maîtres ({emblemes_spec})",
                    "points": emblemes_spec * 200,
                    "actions": [],
                }
            )
        if manuscrits > 0:
            sources.append(
                {
                    "cle": "manuscrits",
                    "label": f"Manuscrits Expert ({manuscrits})",
                    "points": manuscrits * 2,
                    "actions": [],
                }
            )

    if gov_score > 0:
        sources.append(
            {
                "cle": "gov_score",
                "label": f"Équipement Gouverneur (+{gov_score} score)",
                "points": gov_score * 3,
                "actions": details.get("gov_score", []),
            }
        )
    if tg > 0:
        sources.append(
            {
                "cle": "truegold",
                "label": f"TrueGold ({tg})",
                "points": tg * 100,
                "actions": details.get("truegold", []),
            }
        )
    if ttg > 0:
        sources.append(
            {
                "cle": "ttg",
                "label": f"Tempered TrueGold ({ttg})",
                "points": ttg * 1500,
                "actions": [],
            }
        )
    if dust > 0:
        sources.append(
            {
                "cle": "dust",
                "label": f"TrueGold Dust ({dust})",
                "points": dust * 50,
                "actions": [],
            }
        )
    if speedups_min > 0:
        sources.append(
            {
                "cle": "speedups",
                "label": f"Accélérateurs ({speedups_min // 60}h)",
                "points": speedups_min * 1,
                "actions": [],
            }
        )

    total_pts = sum(s["points"] for s in sources)
    objectif_max = PALIERS_ARMEMENT[version][-1]["points"]

    # Sélection du panier minimal pour atteindre le Palier 4 (sans gaspillage)
    etapes_objectif = []
    cumul = 0
    for s in sources:
        if cumul >= objectif_max:
            break
        pts_ajoutes = min(s["points"], objectif_max - cumul)
        etapes_objectif.append(
            {
                "label": s["label"],
                "points_totaux": s["points"],
                "points_utiles": pts_ajoutes,
                "actions": s["actions"][:4],
            }
        )
        cumul += s["points"]

    paliers = []
    for p in PALIERS_ARMEMENT[version]:
        atteint = total_pts >= p["points"]
        paliers.append(
            {
                **p,
                "atteint": atteint,
                "manque": max(0, p["points"] - total_pts),
            }
        )

    # Détection des missions croisées dans les autres événements actifs
    missions_croisees = []
    cles_actives = {s["cle"] for s in sources}

    if plan_mob:
        missions_mob = (
            [plan_mob["mission_200"]] if plan_mob.get("mission_200") else []
        ) + plan_mob.get("missions_120", [])
        for m in missions_mob:
            if m.get("cle_stock") in cles_actives:
                missions_croisees.append(
                    {
                        "event": "⚔️ Mobilisation d'Alliance",
                        "mission": f"{m['label']} ({m['multiplicateur']} %)",
                        "gain": f"+{m['points_estimes']} pts Mobilisation",
                    }
                )

    for ev in autres_events:
        cat = getattr(ev, "categorie", "")
        slug = getattr(ev, "outil_slug", "")
        if cat == "KVK" or slug in ("kvk-prep", "hall-of-governors"):
            if "truegold" in cles_actives or "speedups" in cles_actives:
                missions_croisees.append(
                    {
                        "event": f"👑 {ev.titre}",
                        "mission": "Jour Construction / TrueGold & Accélérateurs",
                        "gain": "Double score simultané",
                    }
                )
            if "gov_score" in cles_actives or "hammers" in cles_actives:
                missions_croisees.append(
                    {
                        "event": f"👑 {ev.titre}",
                        "mission": "Jour Équipement Gouverneur / Héros",
                        "gain": "Double score simultané",
                    }
                )
            if "shards" in cles_actives:
                missions_croisees.append(
                    {
                        "event": f"👑 {ev.titre}",
                        "mission": "Jour Développement des Héros (Éclats)",
                        "gain": "Double score simultané",
                    }
                )

    return {
        "version": version,
        "total_points": total_pts,
        "objectif_max": objectif_max,
        "surplus_points": max(0, total_pts - objectif_max),
        "pourcentage": min(100, int((total_pts / objectif_max) * 100))
        if objectif_max
        else 0,
        "sources": sources,
        "etapes_objectif": etapes_objectif,
        "paliers": paliers,
        "missions_croisees": missions_croisees,
    }
