import json
import os


def charger_json_safe(path, key=None):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data.get(key, []) if key else data


def simuler_plan_pets(referentiel_pets, pets_actifs_list, stocks):
    map_json = {p["id"]: p for p in referentiel_pets}
    etapes = []
    for p in pets_actifs_list:
        pj = map_json.get(p["pet_id"])
        if not pj:
            continue
        niv = int(p["niveau_actuel"])
        if niv >= int(pj["maxLevel"]):
            continue
        cible = min(int(pj["maxLevel"]), ((niv // 10) + 1) * 10)
        food_req = sum(
            int(pj.get("petFood", [])[l - 1])
            for l in range(niv, cible)
            if 0 <= l - 1 < len(pj.get("petFood", []))
        )
        etapes.append(
            {
                "nom_fr": p["nom_fr"],
                "de_niv": niv,
                "vers_niv": cible,
                "food": food_req,
                "faisable": stocks.get("food", 0) >= food_req,
            }
        )
    return etapes


def simuler_plan_experts(
    referentiel_masters, experts_actifs_list, stock_manuscrits, stock_xp
):
    map_json = {e["id"]: e for e in referentiel_masters}
    etapes = []
    for r in experts_actifs_list:
        ej = map_json.get(r["expert_id"])
        if not ej:
            continue
        nivs = [
            int(r["skill_1_niv"]),
            int(r["skill_2_niv"]),
            int(r["skill_3_niv"]),
            int(r["skill_4_niv"]),
        ]
        for s_idx, sk in enumerate(ej.get("skills", [])):
            cur = nivs[s_idx]
            lvls = sk.get("levels", [])
            if int(r["niveau_affinite"]) >= int(
                sk.get("unlockRelLevel", 1)
            ) and cur < len(lvls):
                nxt = lvls[cur]
                cm, cx = int(nxt.get("manuscripts", 0)), int(nxt.get("xpCost", 0))
                etapes.append(
                    {
                        "nom_expert": r["nom"],
                        "skill_nom": sk["name"]["FR"],
                        "de": cur,
                        "vers": cur + 1,
                        "manuscrits": cm,
                        "xp": cx,
                        "faisable": stock_manuscrits >= cm and stock_xp >= cx,
                    }
                )
    return etapes
