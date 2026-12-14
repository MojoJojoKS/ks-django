# ==============================================================================
# 1. HERO GEAR (0-200, MASTERY 0-20 & RED IMBUEMENT — CALIBRÉ KINGSHOT OPTIMIZER)
# ==============================================================================
def construire_table_xp_hero_gear():
    xp_inc = {0: 0}
    for lvl in range(1, 201):
        if lvl in (120, 140, 160, 180, 200):
            xp_inc[lvl] = 0
        elif lvl <= 25:
            xp_inc[lvl] = 10 + (lvl - 1) * 5
        elif lvl <= 35:
            xp_inc[lvl] = 130 + (lvl - 25) * 10
        elif lvl <= 40:
            xp_inc[lvl] = 210 + (lvl - 35) * 12
        elif lvl <= 60:
            xp_inc[lvl] = 270 + (lvl - 40) * 20
        elif lvl <= 65:
            xp_inc[lvl] = 680 + (lvl - 60) * 30
        elif lvl <= 70:
            xp_inc[lvl] = 830 + (lvl - 65) * 32
        elif lvl <= 75:
            xp_inc[lvl] = 990 + (lvl - 70) * 40
        elif lvl <= 80:
            xp_inc[lvl] = 1190 + (lvl - 75) * 42
        elif lvl <= 160:
            xp_inc[lvl] = 1400 + (lvl - 80) * 50
        else:
            xp_inc[lvl] = 5150 + (lvl - 160) * 100
    return xp_inc


XP_INCREMENTAL = construire_table_xp_hero_gear()

# Priorité vérifiée par pièce (Kingshot Mastery & Kingshot Optimizer)
PRIORITE_PIECES_HERO_GEAR = {
    ("Infanterie", "Gants"): {
        "rang": 1,
        "poids": 1.50,
        "stat_cle": "Health + Défense",
        "role": "Priorité #1 (Frontline)",
    },
    ("Archers", "Casque"): {
        "rang": 2,
        "poids": 1.45,
        "stat_cle": "Létalité + Attaque",
        "role": "Priorité #2 (DPS principal)",
    },
    ("Cavalerie", "Casque"): {
        "rang": 3,
        "poids": 1.35,
        "stat_cle": "Létalité + Attaque",
        "role": "Priorité #3 (DPS mobile)",
    },
    ("Infanterie", "Plastron"): {
        "rang": 4,
        "poids": 1.15,
        "stat_cle": "Health + Attaque",
        "role": "Priorité #4 (Survie Inf.)",
    },
    ("Archers", "Bottes"): {
        "rang": 5,
        "poids": 1.10,
        "stat_cle": "Létalité + Défense",
        "role": "Priorité #5 (DPS Archers)",
    },
    ("Cavalerie", "Bottes"): {
        "rang": 6,
        "poids": 1.00,
        "stat_cle": "Létalité + Défense",
        "role": "Priorité #6 (DPS Cavalerie)",
    },
    ("Infanterie", "Casque"): {
        "rang": 7,
        "poids": 0.45,
        "stat_cle": "Létalité + Défense",
        "role": "Secondaire (Banque d'EXP)",
    },
    ("Infanterie", "Bottes"): {
        "rang": 8,
        "poids": 0.45,
        "stat_cle": "Létalité + Défense",
        "role": "Secondaire (Banque d'EXP)",
    },
    ("Archers", "Gants"): {
        "rang": 9,
        "poids": 0.40,
        "stat_cle": "Health + Attaque",
        "role": "Secondaire (Banque d'EXP)",
    },
    ("Archers", "Plastron"): {
        "rang": 10,
        "poids": 0.40,
        "stat_cle": "Health + Attaque",
        "role": "Secondaire (Banque d'EXP)",
    },
    ("Cavalerie", "Gants"): {
        "rang": 11,
        "poids": 0.30,
        "stat_cle": "Health + Attaque",
        "role": "Dernier (Banque d'EXP)",
    },
    ("Cavalerie", "Plastron"): {
        "rang": 12,
        "poids": 0.30,
        "stat_cle": "Health + Attaque",
        "role": "Dernier (Banque d'EXP)",
    },
}

RED_IMBUEMENT_PALIERS = {
    120: {
        "req_mastery": 11,
        "mithril": 10,
        "mythic_gear": 3,
        "expedition": True,
        "milestone": "+20% Expédition (Atk/Def)",
    },
    140: {
        "req_mastery": 12,
        "mithril": 20,
        "mythic_gear": 5,
        "expedition": False,
        "milestone": "+7.5% PV Héros Conquête",
    },
    160: {
        "req_mastery": 13,
        "mithril": 30,
        "mythic_gear": 5,
        "expedition": True,
        "milestone": "+30% Expédition (Def/Atk)",
    },
    180: {
        "req_mastery": 14,
        "mithril": 40,
        "mythic_gear": 10,
        "expedition": False,
        "milestone": "+15% Atk/Def Héros Conquête",
    },
    200: {
        "req_mastery": 15,
        "mithril": 50,
        "mythic_gear": 10,
        "expedition": True,
        "milestone": "+50% Expédition (Atk/Def)",
    },
}


def cout_xp_hero_gear(niv_debut, niv_fin):
    if niv_fin <= niv_debut:
        return 0
    return sum(XP_INCREMENTAL.get(l, 0) for l in range(niv_debut + 1, niv_fin + 1))


def bonus_stat_hero_gear(rarete, niveau, niveau_forge=0):
    """Formule multiplicative : Base(Niveau) * (1 + 0.1 * Mastery)."""
    lvl = max(0, int(niveau))
    mst = max(0, int(niveau_forge))
    if rarete == "Épique":
        base = 9.0 + (min(80, lvl) * 0.21)
    elif rarete == "Mythique":
        base = 15.0 + (min(100, lvl) * 0.35)
    else:
        base = 50.0 + ((max(100, min(200, lvl)) - 100) * 0.50)
    return round(base * (1.0 + 0.1 * mst), 2)


def calculer_xp_reforge_recuperable(pieces_list):
    """Calcule l'EXP récupérable gratuitement à 100% sur les pièces secondaires (rangs 7-12) non-Rouges."""
    xp_recup = 0
    for g in pieces_list:
        meta = PRIORITE_PIECES_HERO_GEAR.get((g["classe"], g["piece"]), {"rang": 99})
        if (
            meta["rang"] >= 7
            and g["rarete"] != "Rouge"
            and int(g["niveau_amelioration"]) > 0
        ):
            xp_recup += cout_xp_hero_gear(0, int(g["niveau_amelioration"]))
    return xp_recup


def simuler_roadmap_hero_gear(
    pieces_list,
    stocks,
    ratios_classes,
    poids_stats,
    pas_xp=5,
    tc_niveau=30,
    age_serveur=100,
    mode_equilibre=False,
):

    sim_list = [dict(piece) for piece in pieces_list]
    dispo = dict(stocks)
    roadmap = []
    imbuement_ouvert = (int(tc_niveau) >= 30) and (int(age_serveur) >= 40)

    for _ in range(30):
        candidats = []

        for idx, g in enumerate(sim_list):
            cl, pc, st_t, rar = g["classe"], g["piece"], g["stat_type"], g["rarete"]
            niv_am, niv_fg = int(g["niveau_amelioration"]), int(g["niveau_forge"])
            meta_p = PRIORITE_PIECES_HERO_GEAR.get((cl, pc), {"rang": 99, "poids": 0.5})
            poids_piece = 1.0 if (mode_equilibre and meta_p["rang"] >= 7) else meta_p["poids"]
            mult = (
                poids_piece
                * (ratios_classes.get(cl, 33.3) / 33.3)
                * poids_stats.get(st_t, 1.0)
            )

            mult = (
                meta_p["poids"]
                * (ratios_classes.get(cl, 33.3) / 33.3)
                * poids_stats.get(st_t, 1.0)
            )

            # 1. Ascension Rouge (Mythique 100 + Mastery 10 + 2 Mythic Gear + TC 30 + J40)
            if (
                rar == "Mythique"
                and niv_am >= 100
                and niv_fg >= 10
                and imbuement_ouvert
            ):
                faisable = dispo["mythic_gear"] >= 2
                candidats.append(
                    {
                        "roi": (25.0 * mult * 100.0) / 300.0,
                        "type_op": "ascension_rouge",
                        "idx": idx,
                        "classe": cl,
                        "piece": pc,
                        "rang": meta_p["rang"],
                        "action": f"🔴 Ascension Rouge : {cl} — {pc} (Mythique 100 ➡️ Rouge 101)",
                        "gain_stat": "Débloque niveaux 101–200 & paliers Expédition",
                        "xp_req": 0,
                        "hammers_req": 0,
                        "mythic_req": 2,
                        "mithril_req": 0,
                        "cout_str": "2 Mythic Gear",
                        "faisable": faisable,
                        "manque_str": f"{2 - dispo['mythic_gear']} Mythic"
                        if not faisable
                        else "—",
                        "next_rar": "Rouge",
                        "next_am": 101,
                        "next_fg": niv_fg,
                    }
                )

            # 2. Imbuement Rouge : cible uniquement les paliers Expédition (120, 160, 200)
            elif rar == "Rouge" and (niv_am + 1) in RED_IMBUEMENT_PALIERS:
                cible = niv_am + 1
                pal = RED_IMBUEMENT_PALIERS[cible]
                if not pal["expedition"] and cible < 200:
                    # Saute les paliers Conquest (140, 180) vers le palier Expédition suivant (160, 200)
                    cible = cible + 1
                    pal = RED_IMBUEMENT_PALIERS[cible]

                if niv_fg >= pal["req_mastery"]:
                    faisable = (
                        dispo["mithril"] >= pal["mithril"]
                        and dispo["mythic_gear"] >= pal["mythic_gear"]
                    )
                    candidats.append(
                        {
                            "roi": 55.0 * mult,
                            "type_op": "imbuement",
                            "idx": idx,
                            "classe": cl,
                            "piece": pc,
                            "rang": meta_p["rang"],
                            "action": f"💎 Imbuement Rouge : {cl} — {pc} ({niv_am} ➡️ {cible})",
                            "gain_stat": pal["milestone"],
                            "xp_req": 0,
                            "hammers_req": 0,
                            "mythic_req": pal["mythic_gear"],
                            "mithril_req": pal["mithril"],
                            "cout_str": f"{pal['mithril']} Mithril + {pal['mythic_gear']} Mythic",
                            "faisable": faisable,
                            "manque_str": "Mithril / Mythic" if not faisable else "—",
                            "next_rar": "Rouge",
                            "next_am": cible,
                            "next_fg": niv_fg,
                        }
                    )

            # 3. Montée d'EXP (jalons 75 -> 100 en Mythique)
            else:
                max_lvl = 80 if rar == "Épique" else (100 if rar == "Mythique" else 200)
                if niv_am < max_lvl:
                    if rar == "Mythique" and niv_am < 75:
                        cible = min(75, niv_am + max(pas_xp, 15))
                    else:
                        cible = min(max_lvl, niv_am + pas_xp)
                    cout_x = cout_xp_hero_gear(niv_am, cible)
                    g_brut = round(
                        bonus_stat_hero_gear(rar, cible, niv_fg)
                        - bonus_stat_hero_gear(rar, niv_am, niv_fg),
                        2,
                    )
                    faisable = dispo["xp_gear"] >= cout_x
                    candidats.append(
                        {
                            "roi": (g_brut * mult * 1000.0) / max(1, cout_x),
                            "type_op": "xp",
                            "idx": idx,
                            "classe": cl,
                            "piece": pc,
                            "rang": meta_p["rang"],
                            "action": f"⬆️ {cl} — {pc} ({rar}) : Niv. {niv_am} ➡️ {cible}",
                            "gain_stat": f"+{g_brut:.2f}% {st_t}",
                            "xp_req": cout_x,
                            "hammers_req": 0,
                            "mythic_req": 0,
                            "mithril_req": 0,
                            "cout_str": f"{cout_x:,} EXP",
                            "faisable": faisable,
                            "manque_str": f"{cout_x - dispo['xp_gear']:,} EXP"
                            if not faisable
                            else "—",
                            "next_rar": rar,
                            "next_am": cible,
                            "next_fg": niv_fg,
                        }
                    )

            # 4. Forge Mastery (+10% par niveau de Mastery, débloqué à TC 20 + Mythique Niv. 20)
            if (
                niv_fg < 20
                and (rar in ("Mythique", "Rouge"))
                and (niv_am >= 20 or rar == "Rouge")
                and int(tc_niveau) >= 20
            ):
                cible_fg = niv_fg + 1
                ham_req = cible_fg * 10
                myth_req = max(0, cible_fg - 10)
                g_brut_fg = round(
                    bonus_stat_hero_gear(rar, niv_am, cible_fg)
                    - bonus_stat_hero_gear(rar, niv_am, niv_fg),
                    2,
                )
                faisable_fg = (
                    dispo["hammers"] >= ham_req and dispo["mythic_gear"] >= myth_req
                )
                # Pénalité d'irréversibilité sur les Forgehammers (remboursement 50% seulement)
                cout_normalise = (ham_req * 1.5) + (myth_req * 250)
                candidats.append(
                    {
                        "roi": (g_brut_fg * mult * 100.0) / max(1.0, cout_normalise),
                        "type_op": "forge",
                        "idx": idx,
                        "classe": cl,
                        "piece": pc,
                        "rang": meta_p["rang"],
                        "action": f"🔨 {cl} — {pc} : Mastery +{niv_fg} ➡️ +{cible_fg}",
                        "gain_stat": f"+{g_brut_fg:.2f}% {st_t}",
                        "xp_req": 0,
                        "hammers_req": ham_req,
                        "mythic_req": myth_req,
                        "mithril_req": 0,
                        "cout_str": f"{ham_req} Hammers"
                        + (f" + {myth_req} Mythic" if myth_req > 0 else ""),
                        "faisable": faisable_fg,
                        "manque_str": "Hammers / Mythic" if not faisable_fg else "—",
                        "next_rar": rar,
                        "next_am": niv_am,
                        "next_fg": cible_fg,
                    }
                )

        if not candidats:
            break

        candidats.sort(key=lambda c: (c["faisable"], c["roi"]), reverse=True)
        best = candidats[0]

        if best["faisable"]:
            dispo["xp_gear"] -= best["xp_req"]
            dispo["hammers"] -= best["hammers_req"]
            dispo["mythic_gear"] -= best["mythic_req"]
            dispo["mithril"] -= best["mithril_req"]

        sim_list[best["idx"]]["rarete"] = best["next_rar"]
        sim_list[best["idx"]]["niveau_amelioration"] = best["next_am"]
        sim_list[best["idx"]]["niveau_forge"] = best["next_fg"]
        roadmap.append(best)

    return roadmap


# ==============================================================================
# 2. GOVERNOR GEAR (GREEN 0★ -> RED T6 3★ & ÉCHANGES HEBDOMADAIRES 100%/50%)
# ==============================================================================
def construire_catalogue_paliers_gov_gear():
    paliers = [
        ("Green 0★", 1500, 15, 0, 9.35, 9.35, 2.0),
        ("Green 1★", 3800, 40, 0, 3.40, 12.75, 2.5),
        ("Blue 0★", 7000, 70, 0, 4.25, 17.00, 3.0),
        ("Blue 1★", 9700, 95, 0, 4.25, 21.25, 3.5),
        ("Blue 2★", 1000, 10, 45, 4.25, 25.50, 4.0),
        ("Blue 3★", 1000, 10, 50, 4.25, 29.75, 4.5),
        ("Purple 0★", 1500, 15, 60, 4.25, 34.00, 5.0),
        ("Purple 1★", 1500, 15, 70, 2.89, 36.89, 5.0),
        ("Purple 2★", 6500, 65, 40, 2.89, 39.78, 5.0),
        ("Purple 3★", 8000, 80, 50, 2.89, 42.67, 5.0),
        ("Purple T1 0★", 10000, 95, 60, 2.89, 45.56, 6.0),
        ("Purple T1 1★", 11000, 110, 70, 2.89, 48.45, 6.0),
        ("Purple T1 2★", 13000, 130, 85, 2.89, 51.34, 6.0),
        ("Purple T1 3★", 15000, 160, 100, 2.89, 54.23, 6.0),
        ("Gold 0★", 22000, 220, 40, 2.55, 56.78, 7.0),
        ("Gold 1★", 23000, 230, 40, 2.55, 59.33, 7.0),
        ("Gold 2★", 25000, 250, 45, 2.55, 61.88, 7.0),
        ("Gold 3★", 26000, 260, 45, 2.55, 64.43, 7.0),
        ("Gold T1 0★", 28000, 280, 45, 2.55, 66.98, 8.0),
        ("Gold T1 1★", 30000, 300, 55, 2.55, 69.53, 8.0),
        ("Gold T1 2★", 32000, 320, 55, 2.55, 72.08, 8.0),
        ("Gold T1 3★", 35000, 340, 55, 2.55, 74.63, 8.0),
        ("Gold T2 0★", 38000, 360, 55, 2.55, 77.18, 9.0),
        ("Gold T2 1★", 43000, 430, 75, 2.55, 79.73, 9.0),
        ("Gold T2 2★", 45000, 460, 80, 2.55, 82.28, 9.0),
        ("Gold T2 3★", 48000, 500, 85, 2.55, 84.83, 9.0),
    ]

    blocs_5 = [
        ("Gold T3 0★", 12000, 120, 24, 0.51, 9.0, 10.0),
        ("Gold T3 1★", 14000, 140, 28, 0.51, 10.0, 10.0),
        ("Gold T3 2★", 16000, 160, 32, 0.51, 10.0, 10.0),
        ("Gold T3 3★", 18000, 180, 36, 0.50, 10.0, 10.0),
        ("Red 0★", 21600, 216, 44, 0.50, 10.0, 12.0),
        ("Red 1★", 22800, 228, 46, 0.50, 12.0, 12.0),
        ("Red 2★", 24200, 242, 48, 0.50, 12.0, 12.0),
        ("Red 3★", 25600, 256, 50, 0.50, 12.0, 12.0),
        ("Red T1 0★", 30800, 308, 60, 0.50, 12.0, 14.0),
        ("Red T1 1★", 32600, 326, 64, 0.50, 14.0, 14.0),
        ("Red T1 2★", 34600, 346, 68, 0.50, 14.0, 14.0),
        ("Red T1 3★", 36600, 366, 72, 0.50, 14.0, 14.0),
        ("Red T2 0★", 44000, 440, 86, 0.50, 14.0, 16.5),
        ("Red T2 1★", 46600, 466, 92, 0.50, 16.5, 16.5),
        ("Red T2 2★", 49400, 494, 98, 0.50, 16.5, 16.5),
        ("Red T2 3★", 52400, 524, 104, 0.50, 16.5, 16.5),
        ("Red T3 0★", 57600, 576, 114, 0.55, 16.5, 19.5),
        ("Red T3 1★", 60400, 604, 120, 0.55, 19.5, 19.5),
        ("Red T3 2★", 63400, 634, 126, 0.55, 19.5, 19.5),
        ("Red T3 3★", 66600, 666, 132, 0.55, 19.5, 19.5),
        ("Red T4 0★", 73200, 732, 146, 0.55, 19.5, 23.0),
        ("Red T4 1★", 76800, 768, 154, 0.55, 23.0, 23.0),
        ("Red T4 2★", 80600, 806, 162, 0.55, 23.0, 23.0),
        ("Red T4 3★", 84600, 846, 170, 0.55, 23.0, 23.0),
        ("Red T5 0★", 93000, 930, 188, 0.60, 23.0, 26.5),
        ("Red T5 1★", 95800, 958, 194, 0.60, 26.5, 26.5),
        ("Red T5 2★", 98600, 986, 200, 0.60, 26.5, 26.5),
        ("Red T5 3★", 101600, 1016, 206, 0.60, 26.5, 26.5),
        ("Red T6 0★", 109800, 1098, 222, 0.60, 26.5, 30.0),
        ("Red T6 1★", 113000, 1130, 228, 0.60, 30.0, 30.0),
        ("Red T6 2★", 116400, 1164, 234, 0.60, 30.0, 30.0),
        ("Red T6 3★", 119800, 1198, 242, 0.60, 30.0, 30.0),
    ]

    cumul = 84.83
    for nom_pal, sat, th, vis, g_step, set_av, set_ap in blocs_5:
        for st_idx in range(5):
            cumul = round(cumul + g_step, 2)
            lbl = f"{nom_pal} ({st_idx + 1}/5)" if st_idx < 4 else nom_pal
            paliers.append(
                (lbl, sat, th, vis, g_step, cumul, set_av if st_idx < 4 else set_ap)
            )

    catalogue = []
    for i, (
        label,
        satin,
        threads,
        vision,
        gain_stat,
        cumul_stat,
        set_bonus,
    ) in enumerate(paliers):
        catalogue.append(
            {
                "idx": i,
                "label": label,
                "satin": satin,
                "threads": threads,
                "vision": vision,
                "gain_stat": gain_stat,
                "cumul_stat": cumul_stat,
                "set_bonus": set_bonus,
            }
        )
    return catalogue


PALIERS_GOV_GEAR = construire_catalogue_paliers_gov_gear()
LABELS_PALIERS = [p["label"] for p in PALIERS_GOV_GEAR]


def resoudre_echange_strategique(
    stock_cur,
    quotas_cur,
    req_satin,
    req_threads,
    req_vision,
    autoriser_100=True,
    autoriser_50_urgence=False,
):
    s = int(stock_cur.get("satin", 0))
    t = int(stock_cur.get("threads", 0))
    v = int(stock_cur.get("vision", 0))
    q = dict(quotas_cur)

    if s >= req_satin and t >= req_threads and v >= req_vision:
        return (
            True,
            {
                "satin": s - req_satin,
                "threads": t - req_threads,
                "vision": v - req_vision,
            },
            q,
            "Direct",
            "—",
            0,
        )

    conversions = []
    pen_urg = 0

    if v < req_vision:
        mv = req_vision - v
        if autoriser_100 and mv > 0:
            p = min(mv, q.get("q100_sat_vis", 0), max(0, s - req_satin) // 500)
            if p > 0:
                s -= p * 500
                v += p
                q["q100_sat_vis"] = q.get("q100_sat_vis", 0) - p
                mv -= p
                conversions.append(f"{p}×(500 Sat➡️1 Vis)")

        if autoriser_100 and mv > 0:
            p = min(mv, q.get("q100_fil_vis", 0), max(0, t - req_threads) // 5)
            if p > 0:
                t -= p * 5
                v += p
                q["q100_fil_vis"] = q.get("q100_fil_vis", 0) - p
                mv -= p
                conversions.append(f"{p}×(5 Fils➡️1 Vis)")

        if autoriser_50_urgence and mv > 0:
            p = min(mv, q.get("q50_sat_vis", 0), max(0, s - req_satin) // 1000)
            if p > 0:
                s -= p * 1000
                v += p
                q["q50_sat_vis"] = q.get("q50_sat_vis", 0) - p
                mv -= p
                pen_urg += p
                conversions.append(f"{p}×(1k Sat➡️1 Vis [50%])")

        if autoriser_50_urgence and mv > 0:
            p = min(mv, q.get("q50_fil_vis", 0), max(0, t - req_threads) // 10)
            if p > 0:
                t -= p * 10
                v += p
                q["q50_fil_vis"] = q.get("q50_fil_vis", 0) - p
                mv -= p
                pen_urg += p
                conversions.append(f"{p}×(10 Fils➡️1 Vis [50%])")

        if v < req_vision:
            return (
                False,
                stock_cur,
                quotas_cur,
                "—",
                f"Manque {req_vision - v} Visions",
                0,
            )

    if t < req_threads:
        mt = req_threads - t
        if autoriser_100 and mt > 0:
            p = min(mt, q.get("q100_sat_fil", 0), max(0, s - req_satin) // 100)
            if p > 0:
                s -= p * 100
                t += p
                q["q100_sat_fil"] = q.get("q100_sat_fil", 0) - p
                mt -= p
                conversions.append(f"{p}×(100 Sat➡️1 Fil)")

        if autoriser_50_urgence and mt > 0:
            p = min(mt, q.get("q50_sat_fil", 0), max(0, s - req_satin) // 200)
            if p > 0:
                s -= p * 200
                t += p
                q["q50_sat_fil"] = q.get("q50_sat_fil", 0) - p
                mt -= p
                pen_urg += p
                conversions.append(f"{p}×(200 Sat➡️1 Fil [50%])")

        if t < req_threads:
            return (
                False,
                stock_cur,
                quotas_cur,
                "—",
                f"Manque {req_threads - t} Fils",
                0,
            )

    if s < req_satin:
        return False, stock_cur, quotas_cur, "—", f"Manque {req_satin - s:,} Satin", 0

    return (
        True,
        {"satin": s - req_satin, "threads": t - req_threads, "vision": v - req_vision},
        q,
        " + ".join(conversions),
        "—",
        pen_urg,
    )


def simuler_roadmap_gov_gear(
    gov_list,
    stocks,
    quotas,
    ratios_classes,
    autoriser_100=True,
    autoriser_50_urgence=False,
    inclure_projections=True,
):
    sim_pieces = [
        {
            "piece": r["piece"],
            "classe": r["classe"],
            "idx": LABELS_PALIERS.index(r["palier_actuel"])
            if r["palier_actuel"] in LABELS_PALIERS
            else 0,
        }
        for r in gov_list
    ]

    dispo = dict(stocks)
    dispo_q = dict(quotas)
    roadmap = []

    for _ in range(25):
        candidats = []
        for i, p in enumerate(sim_pieces):
            if p["idx"] >= len(PALIERS_GOV_GEAR) - 1:
                continue

            cur = PALIERS_GOV_GEAR[p["idx"]]
            nxt = PALIERS_GOV_GEAR[p["idx"] + 1]
            poids = ratios_classes.get(p["classe"], 33.3) / 100.0
            roi = (nxt["gain_stat"] * poids * 100.0) / max(
                1.0, (nxt["satin"] / 100.0) + nxt["threads"] + nxt["vision"] * 5.0
            )

            faisable, st_ap, q_ap, instr, manque, pen = resoudre_echange_strategique(
                dispo,
                dispo_q,
                nxt["satin"],
                nxt["threads"],
                nxt["vision"],
                autoriser_100,
                autoriser_50_urgence,
            )

            candidats.append(
                {
                    "roi": roi,
                    "pen": pen,
                    "idx_piece": i,
                    "piece": p["piece"],
                    "classe": p["classe"],
                    "vers_label": nxt["label"],
                    "action": f"🛡️ {p['piece']} ({p['classe']}) : {cur['label']} ➡️ {nxt['label']}",
                    "detail_gain": f"+{nxt['gain_stat']:.2f}% {p['classe']}",
                    "satin_req": nxt["satin"],
                    "threads_req": nxt["threads"],
                    "vision_req": nxt["vision"],
                    "cout_str": f"{nxt['satin']:,} Satin | {nxt['threads']} Fils | {nxt['vision']} Visions",
                    "faisable": faisable,
                    "echange_str": instr,
                    "stock_apres": st_ap,
                    "quotas_apres": q_ap,
                    "manque_str": manque,
                }
            )

        if not candidats:
            break

        candidats.sort(key=lambda c: (c["faisable"], -c["pen"], c["roi"]), reverse=True)
        best = candidats[0]

        if not best["faisable"] and not inclure_projections:
            break

        if best["faisable"]:
            dispo = best["stock_apres"]
            dispo_q = best["quotas_apres"]
        else:
            # Consomme virtuellement le stock restant pour projeter les étapes suivantes
            dispo["satin"] = max(0, dispo["satin"] - best["satin_req"])
            dispo["threads"] = max(0, dispo["threads"] - best["threads_req"])
            dispo["vision"] = max(0, dispo["vision"] - best["vision_req"])

        sim_pieces[best["idx_piece"]]["idx"] += 1
        roadmap.append(best)

    return roadmap


# ==============================================================================
# 3. LES 18 CHARMES GOUVERNEUR (NIVEAUX 0 -> 16)
# ==============================================================================
BAREME_CHARMES = {
    1: {"guides": 5, "designs": 5, "secrets": 0, "gain_pct": 9.0, "cumul_pct": 9.0},
    2: {"guides": 40, "designs": 15, "secrets": 0, "gain_pct": 3.0, "cumul_pct": 12.0},
    3: {"guides": 60, "designs": 40, "secrets": 0, "gain_pct": 4.0, "cumul_pct": 16.0},
    4: {"guides": 80, "designs": 100, "secrets": 0, "gain_pct": 3.0, "cumul_pct": 19.0},
    5: {
        "guides": 100,
        "designs": 200,
        "secrets": 0,
        "gain_pct": 6.0,
        "cumul_pct": 25.0,
    },
    6: {
        "guides": 120,
        "designs": 300,
        "secrets": 0,
        "gain_pct": 5.0,
        "cumul_pct": 30.0,
    },
    7: {
        "guides": 140,
        "designs": 400,
        "secrets": 0,
        "gain_pct": 5.0,
        "cumul_pct": 35.0,
    },
    8: {
        "guides": 200,
        "designs": 400,
        "secrets": 0,
        "gain_pct": 5.0,
        "cumul_pct": 40.0,
    },
    9: {
        "guides": 300,
        "designs": 400,
        "secrets": 0,
        "gain_pct": 5.0,
        "cumul_pct": 45.0,
    },
    10: {
        "guides": 420,
        "designs": 420,
        "secrets": 0,
        "gain_pct": 5.0,
        "cumul_pct": 50.0,
    },
    11: {
        "guides": 560,
        "designs": 420,
        "secrets": 0,
        "gain_pct": 5.0,
        "cumul_pct": 55.0,
    },
    12: {
        "guides": 580,
        "designs": 450,
        "secrets": 15,
        "gain_pct": 9.0,
        "cumul_pct": 64.0,
    },
    13: {
        "guides": 580,
        "designs": 450,
        "secrets": 30,
        "gain_pct": 9.0,
        "cumul_pct": 73.0,
    },
    14: {
        "guides": 600,
        "designs": 500,
        "secrets": 45,
        "gain_pct": 9.0,
        "cumul_pct": 82.0,
    },
    15: {
        "guides": 600,
        "designs": 500,
        "secrets": 70,
        "gain_pct": 9.0,
        "cumul_pct": 91.0,
    },
    16: {
        "guides": 650,
        "designs": 550,
        "secrets": 100,
        "gain_pct": 9.0,
        "cumul_pct": 100.0,
    },
}


def simuler_roadmap_charmes(
    charmes_list, stocks, ratios_classes, inclure_projections=True
):
    sim_list = [dict(charm) for charm in charmes_list]
    dispo = dict(stocks)
    roadmap = []

    for _ in range(30):
        candidats = []

        for idx, charm in enumerate(sim_list):
            niv = int(charm["niveau"])
            if niv >= 16:
                continue

            pal = BAREME_CHARMES[niv + 1]
            poids = ratios_classes.get(charm["classe"], 33.3) / 100.0
            roi = (pal["gain_pct"] * poids * 100.0) / max(
                1.0, pal["guides"] + pal["designs"] * 1.2 + pal["secrets"] * 12.0
            )
            faisable = (
                dispo["guides"] >= pal["guides"]
                and dispo["designs"] >= pal["designs"]
                and dispo["secrets"] >= pal["secrets"]
            )

            manques = []
            if dispo["guides"] < pal["guides"]:
                manques.append(f"{pal['guides'] - dispo['guides']} Guides")
            if dispo["designs"] < pal["designs"]:
                manques.append(f"{pal['designs'] - dispo['designs']} Plans")
            if dispo["secrets"] < pal["secrets"]:
                manques.append(f"{pal['secrets'] - dispo['secrets']} Secrets")

            cout_parts = [f"{pal['guides']} Guides", f"{pal['designs']} Plans"]
            if pal["secrets"] > 0:
                cout_parts.append(f"{pal['secrets']} Secrets")

            candidats.append(
                {
                    "roi": roi,
                    "idx": idx,
                    "piece": charm["piece"],
                    "classe": charm["classe"],
                    "slot_num": charm["slot_num"],
                    "vers_lvl": niv + 1,
                    "action": f"💎 {charm['piece']} Charme #{charm['slot_num']} ({charm['classe']}) : Niv. {niv} ➡️ {niv + 1}",
                    "gain_txt": f"+{pal['gain_pct']:.1f}% Létalité/Santé {charm['classe']}",
                    "guides": pal["guides"],
                    "designs": pal["designs"],
                    "secrets": pal["secrets"],
                    "cout_str": " | ".join(cout_parts),
                    "faisable": faisable,
                    "manque_str": " + ".join(manques) if manques else "—",
                }
            )

        if not candidats:
            break

        candidats.sort(key=lambda x: (x["faisable"], x["roi"]), reverse=True)
        best = candidats[0]

        if not best["faisable"] and not inclure_projections:
            break

        dispo["guides"] = max(0, dispo["guides"] - best["guides"])
        dispo["designs"] = max(0, dispo["designs"] - best["designs"])
        dispo["secrets"] = max(0, dispo["secrets"] - best["secrets"])

        sim_list[best["idx"]]["niveau"] = best["vers_lvl"]
        roadmap.append(best)

    return roadmap


def synthetiser_besoins_futurs(
    roadmap_hero,
    roadmap_gov,
    roadmap_charmes,
    stocks_hero,
    stocks_gov,
    stocks_charmes,
    horizon_etapes=10,
):
    """Calcule le total brut requis et le déficit net à farmer sur les N prochaines étapes."""
    h_slice = roadmap_hero[:horizon_etapes]
    g_slice = roadmap_gov[:horizon_etapes]
    c_slice = roadmap_charmes[:horizon_etapes]

    req = {
        "xp_gear": sum(x.get("xp_req", 0) for x in h_slice),
        "hammers": sum(x.get("hammers_req", 0) for x in h_slice),
        "mythic_gear": sum(x.get("mythic_req", 0) for x in h_slice),
        "mithril": sum(x.get("mithril_req", 0) for x in h_slice),
        "satin": sum(x.get("satin_req", 0) for x in g_slice),
        "threads": sum(x.get("threads_req", 0) for x in g_slice),
        "vision": sum(x.get("vision_req", 0) for x in g_slice),
        "guides": sum(x.get("guides", 0) for x in c_slice),
        "designs": sum(x.get("designs", 0) for x in c_slice),
        "secrets": sum(x.get("secrets", 0) for x in c_slice),
    }

    tous_stocks = {**stocks_hero, **stocks_gov, **stocks_charmes}
    manque_net = {
        cle: max(0, total - int(tous_stocks.get(cle, 0))) for cle, total in req.items()
    }

    return {"total_requis": req, "manque_a_farmer": manque_net}

from core.kvk_engine import OLANDER_ORATION_PALIERS

# Barème officiel des points KvK pour les équipements & charmes
PTS_KVK_GOV_GEAR_PAR_PALIER = 45_000     # ~1 250 pts de score × 36 pts au Jour 5
PTS_KVK_CHARME_PAR_NIVEAU = {
    1: 12_000, 2: 20_000, 3: 32_000, 4: 48_000, 5: 70_000,
    6: 95_000, 7: 125_000, 8: 160_000, 9: 200_000, 10: 250_000,
    11: 310_000, 12: 380_000, 13: 460_000, 14: 550_000, 15: 650_000, 16: 760_000,
}

def analyser_timing_kvk_equipements(
    gov_faisables: list[dict],
    charmes_faisables: list[dict],
    hero_faisables: list[dict],
    jours_avant_kvk_j1: int = 10,
    olander_oration_lvl: int = 0,
) -> dict:
    """
    Sépare les améliorations faisables entre :
    - 'hors_kvk_immediat' : Améliorations à 0 pt KvK (EXP Hero Gear) & échanges hebdomadaires 100%
    - 'reserve_kvk'       : Améliorations à garder pour le KvK (Charmes J1, Mithril J4, Gov Gear & Hammers J5)
    et calcule le total des points KvK sécurisés.
    """
    oration = OLANDER_ORATION_PALIERS.get(
        max(0, min(10, int(olander_oration_lvl))), OLANDER_ORATION_PALIERS[0]
    )
    mult_olander = 1.0 + (oration["bonus_pct"] / 100.0)

    hors_kvk_immediat = []
    reserve_kvk = []

    pts_j1_charmes = 0
    pts_j4_mithril = 0
    pts_j5_gov_et_hammers = 0

    # 1. Hero Gear : sépare l'EXP pur (0 pt KvK -> Hors-KvK) des Hammers & Mithril (KvK J4/J5)
    for step in hero_faisables:
        op = step.get("type_op")
        if op == "xp":
            hors_kvk_immediat.append(
                {
                    "categorie": "🔨 Hero Gear (EXP)",
                    "action": step["action"],
                    "gain": step["gain_stat"],
                    "conseil": "✅ Dépenser maintenant (0 pt en KvK)",
                }
            )
        elif op == "forge":
            pts = int(round(step.get("hammers_req", 0) * 4000 * mult_olander))
            pts_j5_gov_et_hammers += pts
            reserve_kvk.append(
                {
                    "jour": "KvK Jour 5",
                    "action": step["action"],
                    "cout": step["cout_str"],
                    "pts_kvk": pts,
                }
            )
        elif op in ("imbuement", "ascension_rouge"):
            pts = int(round(step.get("mithril_req", 0) * 140_000 * mult_olander))
            pts_j4_mithril += pts
            reserve_kvk.append(
                {
                    "jour": "KvK Jour 4",
                    "action": step["action"],
                    "cout": step["cout_str"],
                    "pts_kvk": pts,
                }
            )

    # 2. Charmes Gouverneur -> KvK Jour 1 (70 pts / pt de charme)
    for step in charmes_faisables:
        lvl = int(step.get("vers_lvl", 1))
        pts = int(round(PTS_KVK_CHARME_PAR_NIVEAU.get(lvl, 40_000) * mult_olander))
        pts_j1_charmes += pts
        reserve_kvk.append(
            {
                "jour": "KvK Jour 1",
                "action": step["action"],
                "cout": step["cout_str"],
                "pts_kvk": pts,
            }
        )

    # 3. Gov Gear -> KvK Jour 5 (36 pts / pt de score)
    for step in gov_faisables:
        pts = int(round(PTS_KVK_GOV_GEAR_PAR_PALIER * mult_olander))
        pts_j5_gov_et_hammers += pts
        reserve_kvk.append(
            {
                "jour": "KvK Jour 5",
                "action": step["action"],
                "cout": step["cout_str"],
                "pts_kvk": pts,
            }
        )

    return {
        "jours_avant_kvk_j1": jours_avant_kvk_j1,
        "hors_kvk_immediat": hors_kvk_immediat[:8],
        "reserve_kvk": reserve_kvk[:12],
        "pts_j1_charmes": pts_j1_charmes,
        "pts_j4_mithril": pts_j4_mithril,
        "pts_j5_gov_et_hammers": pts_j5_gov_et_hammers,
        "total_pts_kvk": pts_j1_charmes + pts_j4_mithril + pts_j5_gov_et_hammers,
        "olander_bonus_pct": oration["bonus_pct"],
    }

