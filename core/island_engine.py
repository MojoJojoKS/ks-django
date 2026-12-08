FONTAINE_NIVEAUX = {
    1: {"prod_h": 120, "req_prosp": 500, "cout_essence": 1000},
    2: {"prod_h": 180, "req_prosp": 1500, "cout_essence": 2500},
    3: {"prod_h": 260, "req_prosp": 3500, "cout_essence": 5000},
    4: {"prod_h": 360, "req_prosp": 7000, "cout_essence": 9000},
    5: {"prod_h": 480, "req_prosp": 12000, "cout_essence": 15000},
    6: {"prod_h": 620, "req_prosp": 19000, "cout_essence": 24000},
    7: {"prod_h": 780, "req_prosp": 28000, "cout_essence": 36000},
    8: {"prod_h": 960, "req_prosp": 40000, "cout_essence": 52000},
    9: {"prod_h": 1160, "req_prosp": 55000, "cout_essence": 75000},
    10: {"prod_h": 1400, "req_prosp": 75000, "cout_essence": 105000},
    11: {"prod_h": 1680, "req_prosp": 100000, "cout_essence": 145000},
    12: {"prod_h": 2000, "req_prosp": 130000, "cout_essence": 200000},
}


def simuler_plan_ile(etat, max_steps=10):
    sim_f = int(etat.get("fontaine", 5))
    essence = int(etat.get("essence", 0))
    prosp = int(etat.get("prosp_jeu", 0))
    etapes = []
    while len(etapes) < max_steps and sim_f < 12:
        info = FONTAINE_NIVEAUX.get(sim_f)
        if not info:
            break
        if prosp >= info["req_prosp"]:
            attente = max(
                0.0, (info["cout_essence"] - essence) / max(1, info["prod_h"])
            )
            essence = max(0, essence - info["cout_essence"])
            etapes.append(
                {
                    "action": f"🌳 Fontaine Vitale Niv. {sim_f} ➡️ {sim_f + 1}",
                    "cout": info["cout_essence"],
                    "attente_h": round(attente, 1),
                }
            )
            sim_f += 1
        else:
            deficit = info["req_prosp"] - prosp
            etapes.append(
                {
                    "action": f"🏛️ Poser décorations / bâtiments (+{deficit:,} Prospérité)",
                    "cout": deficit * 2,
                    "attente_h": round((deficit * 2) / max(1, info["prod_h"]), 1),
                }
            )
            prosp = info["req_prosp"]
    return etapes, prosp, sim_f
