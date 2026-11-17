BAREME_ETOILES = [
    {"de": 0.0, "vers": 1.0, "total_eclats": 10, "debloque": "Compétence Passive 1"},
    {"de": 1.0, "vers": 2.0, "total_eclats": 40, "debloque": "Compétence Passive 2"},
    {"de": 2.0, "vers": 3.0, "total_eclats": 115, "debloque": "Compétences Niv. 3 (Seuil Viable)"},
    {"de": 3.0, "vers": 4.0, "total_eclats": 300, "debloque": "Compétences Niv. 4 (Seuil Compétitif)"},
    {"de": 4.0, "vers": 5.0, "total_eclats": 600, "debloque": "Stats Max & Compétences Niv. 5"},
]
HEROS_EPIQUES = {"Howard", "Quinn", "Chenko", "Yeonwoo", "Amane"}


def rarete_hero(nom):
    return "Épique (Violet)" if nom in HEROS_EPIQUES else "Mythique (Or)"


def cout_prochain_demi_palier(etoiles_actuelles):
    if etoiles_actuelles >= 5.0:
        return None
    et_floor = float(int(etoiles_actuelles))
    for pal in BAREME_ETOILES:
        if pal["de"] == et_floor:
            return {
                "de": etoiles_actuelles,
                "vers": round(etoiles_actuelles + 0.5, 1),
                "eclats": pal["total_eclats"] // 2,
                "debloque": pal["debloque"] if (etoiles_actuelles + 0.5) == pal["vers"] else "Bonus Stats Intermédiaire",
            }
    return None


def simuler_plan_heros(heros_list, stock_or, stock_violet):
    sim_heros = [dict(h) for h in heros_list]
    dispo_or, dispo_violet = int(stock_or), int(stock_violet)
    etapes = []
    for _ in range(20):
        candidats = []
        for idx, h in enumerate(sim_heros):
            et = float(h["etoiles"])
            pas = cout_prochain_demi_palier(et)
            if not pas:
                continue
            rar = rarete_hero(h["nom"])
            score = (int(h["generation"]) * 100) + (40 if pas["vers"] in {3.0, 4.0} else 0) - (pas["eclats"] / 15.0)
            candidats.append((score, idx, h, pas, rar))
        if not candidats:
            break
        candidats.sort(key=lambda x: x[0], reverse=True)
        _, best_idx, best_h, pas, rar = candidats[0]
        cout_req = pas["eclats"]
        if rar == "Mythique (Or)":
            faisable = dispo_or >= cout_req
            if faisable:
                dispo_or -= cout_req
        else:
            faisable = dispo_violet >= cout_req
            if faisable:
                dispo_violet -= cout_req
        sim_heros[best_idx]["etoiles"] = pas["vers"]
        etapes.append({
            "hero": best_h["nom"],
            "rarete": rar,
            "de": pas["de"],
            "vers": pas["vers"],
            "cout_eclats": cout_req,
            "faisable": faisable,
        })
    return etapes


def calculer_formations_tactiques(heros_actifs_list):
    enrichis = []
    for h in heros_actifs_list:
        mult = 0.6 + (float(h["etoiles"]) * 0.16)
        bonus = float(h["niveau"]) * 0.25 + float(h["equipement_exclusif"]) * 2.5
        item = dict(h)
        item["eff_front"] = round(h["score_front"] * mult + bonus, 1)
        item["eff_back"] = round(h["score_back"] * mult + bonus, 1)
        item["eff_conq"] = round(h["score_conquete"] * mult + bonus, 1)
        item["eff_rallye"] = round(h["score_rallye"] * mult + bonus, 1)
        enrichis.append(item)

    frontline = sorted(enrichis, key=lambda x: x["eff_front"], reverse=True)[:2]
    noms_front = {x["nom"] for x in frontline}
    backline = sorted([x for x in enrichis if x["nom"] not in noms_front], key=lambda x: x["eff_back"], reverse=True)[:3]
    conquete = sorted(enrichis, key=lambda x: x["eff_conq"], reverse=True)[:5]
    rallyes = {
        cl: sorted([x for x in enrichis if x["classe"] == cl], key=lambda x: x["eff_rallye"], reverse=True)
        for cl in ["Infanterie", "Cavalerie", "Archers"]
    }
    return frontline, backline, conquete, rallyes
