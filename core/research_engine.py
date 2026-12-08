import json
import os


def charger_referentiel_recherches(chemin_json: str) -> list[dict]:
    """Charge le fichier JSON des technologies de l'Académie."""
    if not os.path.exists(chemin_json):
        return []
    with open(chemin_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    for item in data:
        secondes = (
            int(item.get("Time (d)", 0)) * 86400
            + int(item.get("Time (h)", 0)) * 3600
            + int(item.get("Time (m)", 0)) * 60
            + int(item.get("Time (s)", 0))
        )
        item["time_seconds"] = secondes
        item["acad_req"] = int(item.get("Academy") or 1)
    return data


def _formater_duree(secondes: float) -> str:
    sec = int(round(secondes))
    if sec <= 0:
        return "0s"
    j, reste = divmod(sec, 86400)
    h, reste = divmod(reste, 3600)
    m, s = divmod(reste, 60)
    parts = []
    if j:
        parts.append(f"{j}j")
    if h:
        parts.append(f"{h}h")
    if m:
        parts.append(f"{m}m")
    if s and not j:
        parts.append(f"{s}s")
    return " ".join(parts) if parts else "0s"


def extraire_catalogue_technologies(
    referentiel: list[dict], niveaux_actuels: dict
) -> list[dict]:
    """Retourne la liste des technologies uniques avec leur niveau actuel et niveau max."""
    catalogue = {}
    for node in referentiel:
        nom_en = node.get("Name", "")
        if not nom_en:
            continue
        lvl = int(node.get("Level", 1))
        if nom_en not in catalogue:
            catalogue[nom_en] = {
                "name_en": nom_en,
                "name_fr": node.get("Fr Name", nom_en),
                "arbre": node.get("Tree", "Growth"),
                "niveau_actuel": int(niveaux_actuels.get(nom_en, 0)),
                "niveau_max": lvl,
            }
        else:
            catalogue[nom_en]["niveau_max"] = max(catalogue[nom_en]["niveau_max"], lvl)
    return sorted(catalogue.values(), key=lambda x: (x["arbre"], x["name_fr"]))


def simuler_roadmap_recherches(
    referentiel: list[dict],
    niveaux_actuels: dict,
    niveau_academie: int = 25,
    vitesse_recherche_pct: float = 50.0,
    orientation: str = "COMPTE",
    ratios_classes: dict | None = None,
    max_etapes: int = 12,
) -> list[dict]:
    """Calcule les prochaines recherches débloquées triées par priorité stratégique."""
    facteur = 1.0 + max(0.0, float(vitesse_recherche_pct)) / 100.0
    candidats = []

    for node in referentiel:
        nom_en = node.get("Name", "")
        lvl = int(node.get("Level", 1))
        if lvl != int(niveaux_actuels.get(nom_en, 0)) + 1:
            continue
        if int(node.get("acad_req", 1)) > niveau_academie:
            continue

        reqs_ok = all(
            int(niveaux_actuels.get(r.get("name", ""), 0)) >= int(r.get("level", 1))
            for r in node.get("reqs", [])
        )
        if not reqs_ok:
            continue

        arbre = node.get("Tree", "")
        duree_reelle = node.get("time_seconds", 0) / facteur
        score = 50.0

        if "Tool Enhancement" in nom_en:
            score = 100.0
        elif "Command Tactics" in nom_en or "Regimental Expansion" in nom_en:
            score = 95.0
        elif orientation == "ECONOMIE" and arbre in ("Growth", "Economy"):
            score = 85.0
        elif orientation == "MILITAIRE" and arbre == "Battle":
            score = 88.0
        elif arbre == "Growth":
            score = 78.0

        b_val = node.get("Buff Value", "")
        b_unit = node.get("Buff Unit", "")
        b_type = node.get("Buff Type", "")
        buff_txt = f"+{b_val}{b_unit} {b_type}".strip() if b_type else ""

        candidats.append(
            {
                "score": score,
                "arbre": arbre,
                "name_en": nom_en,
                "name_fr": node.get("Fr Name", nom_en),
                "vers_lvl": lvl,
                "buff_txt": buff_txt,
                "duree_reelle": _formater_duree(duree_reelle),
                "duree_sec": duree_reelle,
            }
        )

    candidats.sort(key=lambda x: (-x["score"], x["duree_sec"]))
    return candidats[:max_etapes]
