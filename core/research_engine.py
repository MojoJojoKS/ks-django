import json
import os


def charger_referentiel_recherches(json_path="data/research.json"):
    if not os.path.exists(json_path):
        return []
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def duree_secondes_node(node):
    return (
        int(node.get("Time (d)", 0)) * 86400
        + int(node.get("Time (h)", 0)) * 3600
        + int(node.get("Time (m)", 0)) * 60
        + int(node.get("Time (s)", 0))
    )


def formater_duree(secondes):
    s = max(1, int(round(secondes)))
    j, reste = divmod(s, 86400)
    h, reste = divmod(reste, 3600)
    m, sec = divmod(reste, 60)
    parts = []
    if j > 0:
        parts.append(f"{j}j")
    if h > 0:
        parts.append(f"{h}h")
    if m > 0:
        parts.append(f"{m}m")
    if sec > 0 and j == 0:
        parts.append(f"{sec}s")
    return " ".join(parts) if parts else "0s"


def extraire_catalogue_technologies(referentiel_tech, niveaux_actuels_dict):
    """Regroupe les niveaux par technologie unique pour l'éditeur interactif."""
    par_tech = {}
    for node in referentiel_tech:
        nom_en = node["Name"]
        if nom_en not in par_tech:
            par_tech[nom_en] = {
                "name_en": nom_en,
                "name_fr": node.get("Fr Name", nom_en),
                "tree": node.get("Tree", "Growth"),
                "buff_type": node.get("Buff Type", ""),
                "max_level": 0,
                "current_level": int(niveaux_actuels_dict.get(nom_en, 0)),
            }
        lvl = int(node.get("Level", 1))
        if lvl > par_tech[nom_en]["max_level"]:
            par_tech[nom_en]["max_level"] = lvl
    return list(par_tech.values())


def simuler_roadmap_recherches(
    referentiel_tech,
    niveaux_actuels_dict,
    niveau_academie=25,
    vitesse_recherche_pct=100.0,
    orientation="COMPTE",
    ratios_classes=None,
    max_etapes=12,
):
    ratios = ratios_classes or {"Infanterie": 50, "Cavalerie": 20, "Archers": 30}
    etat_niv = dict(niveaux_actuels_dict)
    mult_vitesse = 1.0 + (float(vitesse_recherche_pct) / 100.0)
    roadmap = []

    index_nodes = {(n["Name"], int(n["Level"])): n for n in referentiel_tech}
    noms_uniques = list(dict.fromkeys(n["Name"] for n in referentiel_tech))

    for _ in range(max_etapes):
        candidats = []
        for nom_tech in noms_uniques:
            cur_lvl = int(etat_niv.get(nom_tech, 0))
            next_lvl = cur_lvl + 1
            node = index_nodes.get((nom_tech, next_lvl))
            if not node:
                continue

            acad_req = int(node.get("Academy", 0))
            if acad_req > 0 and niveau_academie < acad_req:
                continue

            prerequis_ok = all(
                int(etat_niv.get(req["name"], 0)) >= int(req["level"])
                for req in node.get("reqs", [])
            )
            if not prerequis_ok:
                continue

            tree = node.get("Tree", "Growth")
            buff_type = node.get("Buff Type", "")
            buff_val = float(node.get("Buff Value", 0))
            sec_base = max(1, duree_secondes_node(node))
            sec_reelles = sec_base / mult_vitesse

            poids_orientation = 1.0
            if orientation == "COMPTE":
                if buff_type in ("Research Speed", "Construction Speed"):
                    poids_orientation = 12.0
                elif buff_type == "March Queue":
                    poids_orientation = 10.0
                elif tree == "Growth":
                    poids_orientation = 3.0
                else:
                    poids_orientation = 0.5
            elif orientation == "ECONOMIE":
                if tree == "Economy":
                    poids_orientation = 8.0
                elif buff_type in ("Training Capacity", "Infirmary Capacity", "Training Speed", "Healing Speed", "March Queue"):
                    poids_orientation = 6.0
                elif buff_type in ("Research Speed", "Construction Speed"):
                    poids_orientation = 4.0
                else:
                    poids_orientation = 0.5
            else:  # MILITAIRE
                if tree == "Battle":
                    poids_orientation = 8.0
                    if "Infantry" in buff_type:
                        poids_orientation *= 0.5 + (ratios.get("Infanterie", 50) / 50.0)
                    elif "Cavalry" in buff_type:
                        poids_orientation *= 0.5 + (ratios.get("Cavalerie", 20) / 50.0)
                    elif "Archer" in buff_type:
                        poids_orientation *= 0.5 + (ratios.get("Archers", 30) / 50.0)
                    elif "Squads'" in buff_type:
                        poids_orientation *= 1.5
                elif buff_type in ("Research Speed", "March Queue"):
                    poids_orientation = 3.0
                else:
                    poids_orientation = 0.4

            heures_reelles = max(0.01, sec_reelles / 3600.0)
            score_roi = (poids_orientation * max(0.5, buff_val)) / heures_reelles

            candidats.append({
                "score": score_roi,
                "tree": tree,
                "name_en": nom_tech,
                "name_fr": node.get("Fr Name", nom_tech),
                "de_lvl": cur_lvl,
                "vers_lvl": next_lvl,
                "buff_txt": f"+{buff_val}{node.get('Buff Unit', '')} {buff_type}",
                "duree_reelle": formater_duree(sec_reelles),
                "minutes_reelles": int(round(sec_reelles / 60.0)),
                "power_gain": int(node.get("Power", 0)),
                "bread": int(node.get("Bread", 0)),
                "wood": int(node.get("Wood", 0)),
                "stone": int(node.get("Stone", 0)),
                "iron": int(node.get("iron", 0)),
                "gold": int(node.get("Gold", 0)),
            })

        if not candidats:
            break

        candidats.sort(key=lambda c: c["score"], reverse=True)
        best = candidats[0]
        etat_niv[best["name_en"]] = best["vers_lvl"]
        roadmap.append(best)

    return roadmap