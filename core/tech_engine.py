import math

ANGLES_RECHERCHE = (
    ("CROISSANCE_VITESSE", "🚀 Croissance & Vitesse (Rush Académie / Construction)"),
    ("EQUILIBRE", "⚖️ Équilibré (Vitesse + Économie + Combat)"),
    ("COMBAT_RALLYE", "⚔️ Combat & Rallye (Capacité Marche, Létalité & Santé)"),
    ("ECONOMIE_RECOLTE", "🌾 Économie & Récolte (Or & Ressources)"),
)

# Format : (id, arbre, nom, badge, acad_req, prerequis_id, [(step, sec_base, food, wood, stone, iron), ...])
ARBRES_TECH_DATA = (
    # ======================== GROWTH TREE (I à VII) ========================
    (
        "g_tooling_1",
        "GROWTH",
        "Tooling Up I",
        "BUILD SPEED",
        1,
        None,
        [
            (1, 2, 230, 230, 50, 15),
            (2, 43, 370, 370, 75, 19),
            (3, 105, 810, 810, 160, 40),
        ],
    ),
    (
        "g_ward_1",
        "GROWTH",
        "Ward Expansion I",
        None,
        1,
        "g_tooling_1",
        [
            (1, 13, 310, 310, 65, 16),
            (2, 23, 600, 600, 120, 30),
            (3, 56, 1200, 1200, 240, 60),
        ],
    ),
    (
        "g_camp_1",
        "GROWTH",
        "Camp Expansion I",
        None,
        1,
        "g_tooling_1",
        [
            (1, 27, 1300, 1300, 260, 65),
            (2, 43, 2200, 2200, 440, 110),
            (3, 105, 4800, 4800, 960, 240),
        ],
    ),
    (
        "g_tool_enh_1",
        "GROWTH",
        "Tool Enhancement I",
        "RESEARCH SPEED",
        2,
        "g_ward_1",
        [
            (1, 25, 2200, 2200, 450, 110),
            (2, 54, 4200, 4200, 840, 210),
            (3, 146, 9400, 9400, 1900, 470),
        ],
    ),
    (
        "g_bandaging_1",
        "GROWTH",
        "Bandaging I",
        None,
        3,
        "g_camp_1",
        [
            (1, 94, 6200, 6200, 1200, 310),
            (2, 141, 9400, 9400, 1900, 470),
            (3, 326, 20000, 20000, 4000, 1000),
        ],
    ),
    (
        "g_trainer_1",
        "GROWTH",
        "Trainer Tools I",
        "TRAIN SPEED",
        3,
        "g_camp_1",
        [
            (1, 81, 5400, 5400, 1100, 270),
            (2, 122, 7500, 7500, 1500, 380),
            (3, 324, 16000, 16000, 3200, 810),
        ],
    ),
    (
        "g_cmd_tactics_1",
        "GROWTH",
        "Command Tactics I",
        "MARCH QUEUE",
        4,
        "g_trainer_1",
        [
            (1, 330, 30000, 30000, 6000, 1500),
        ],
    ),
    (
        "g_tooling_2",
        "GROWTH",
        "Tooling Up II",
        "BUILD SPEED",
        5,
        "g_tool_enh_1",
        [
            (1, 324, 37000, 37000, 7400, 1900),
            (2, 455, 39000, 39000, 7800, 1900),
            (3, 1320, 85000, 85000, 17000, 4300),
        ],
    ),
    (
        "g_ward_2",
        "GROWTH",
        "Ward Expansion II",
        None,
        6,
        "g_tooling_2",
        [
            (1, 155, 8700, 8700, 1700, 430),
            (2, 225, 14000, 14000, 2800, 700),
            (3, 600, 33000, 33000, 6600, 1600),
        ],
    ),
    (
        "g_camp_2",
        "GROWTH",
        "Camp Expansion II",
        None,
        6,
        "g_tooling_2",
        [
            (1, 300, 23000, 23000, 4600, 1200),
            (2, 430, 34000, 34000, 6800, 1700),
            (3, 1500, 86000, 86000, 17000, 4300),
        ],
    ),
    (
        "g_tool_enh_2",
        "GROWTH",
        "Tool Enhancement II",
        "RESEARCH SPEED",
        7,
        "g_ward_2",
        [
            (1, 415, 22000, 22000, 4400, 1100),
            (2, 585, 32000, 32000, 6400, 1600),
            (3, 1680, 96000, 96000, 19000, 4800),
        ],
    ),
    (
        "g_bandaging_2",
        "GROWTH",
        "Bandaging II",
        None,
        8,
        "g_camp_2",
        [
            (1, 610, 45000, 45000, 9000, 2200),
            (2, 920, 68000, 68000, 13600, 3400),
            (3, 2100, 145000, 145000, 29000, 7200),
        ],
    ),
    (
        "g_trainer_2",
        "GROWTH",
        "Trainer Tools II",
        "TRAIN SPEED",
        9,
        "g_camp_2",
        [
            (1, 680, 52000, 52000, 10400, 2600),
            (2, 1020, 78000, 78000, 15600, 3900),
            (3, 2400, 165000, 165000, 33000, 8200),
        ],
    ),
    (
        "g_tooling_3",
        "GROWTH",
        "Tooling Up III",
        "BUILD SPEED",
        10,
        "g_tool_enh_2",
        [
            (1, 2100, 150000, 150000, 30000, 7500),
            (2, 3300, 230000, 230000, 46000, 11500),
            (3, 7200, 480000, 480000, 96000, 24000),
        ],
    ),
    (
        "g_tool_enh_3",
        "GROWTH",
        "Tool Enhancement III",
        "RESEARCH SPEED",
        12,
        "g_tooling_3",
        [
            (1, 3600, 260000, 260000, 52000, 13000),
            (2, 5400, 390000, 390000, 78000, 19500),
            (3, 12600, 880000, 880000, 176000, 44000),
        ],
    ),
    (
        "g_cmd_tactics_2",
        "GROWTH",
        "Command Tactics II",
        "MARCH QUEUE",
        13,
        "g_trainer_2",
        [
            (1, 14400, 950000, 950000, 190000, 47500),
        ],
    ),
    (
        "g_tooling_4",
        "GROWTH",
        "Tooling Up IV",
        "BUILD SPEED",
        15,
        "g_tool_enh_3",
        [
            (1, 10800, 750000, 750000, 150000, 37500),
            (2, 16200, 1100000, 1100000, 220000, 55000),
            (3, 32400, 2100000, 2100000, 420000, 105000),
        ],
    ),
    (
        "g_tool_enh_4",
        "GROWTH",
        "Tool Enhancement IV",
        "RESEARCH SPEED",
        17,
        "g_tooling_4",
        [
            (1, 18000, 1250000, 1250000, 250000, 62500),
            (2, 27000, 1850000, 1850000, 370000, 92500),
            (3, 54000, 3600000, 3600000, 720000, 180000),
        ],
    ),
    (
        "g_tooling_5",
        "GROWTH",
        "Tooling Up V",
        "BUILD SPEED",
        20,
        "g_tool_enh_4",
        [
            (1, 43200, 2900000, 2900000, 580000, 145000),
            (2, 64800, 4300000, 4300000, 860000, 215000),
            (3, 129600, 8500000, 8500000, 1700000, 425000),
        ],
    ),
    (
        "g_tool_enh_5",
        "GROWTH",
        "Tool Enhancement V",
        "RESEARCH SPEED",
        22,
        "g_tooling_5",
        [
            (1, 64800, 4400000, 4400000, 880000, 220000),
            (2, 97200, 6500000, 6500000, 1300000, 325000),
            (3, 194400, 12800000, 12800000, 2560000, 640000),
        ],
    ),
    (
        "g_tooling_6",
        "GROWTH",
        "Tooling Up VI",
        "BUILD SPEED",
        25,
        "g_tool_enh_5",
        [
            (1, 151200, 9800000, 9800000, 1960000, 490000),
            (2, 216000, 14200000, 14200000, 2840000, 710000),
            (3, 388800, 25000000, 25000000, 5000000, 1250000),
        ],
    ),
    (
        "g_tool_enh_6",
        "GROWTH",
        "Tool Enhancement VI",
        "RESEARCH SPEED",
        27,
        "g_tooling_6",
        [
            (1, 216000, 14500000, 14500000, 2900000, 725000),
            (2, 324000, 21500000, 21500000, 4300000, 1075000),
            (3, 561600, 37000000, 37000000, 7400000, 1850000),
        ],
    ),
    (
        "g_tooling_7",
        "GROWTH",
        "Tooling Up VII",
        "BUILD SPEED",
        28,
        "g_tool_enh_6",
        [
            (1, 302400, 19500000, 19500000, 3900000, 975000),
            (2, 432000, 28000000, 28000000, 5600000, 1400000),
            (3, 734400, 47000000, 47000000, 9400000, 2350000),
        ],
    ),
    (
        "g_tool_enh_7",
        "GROWTH",
        "Tool Enhancement VII",
        "RESEARCH SPEED",
        30,
        "g_tooling_7",
        [
            (1, 432000, 28500000, 28500000, 5700000, 1425000),
            (2, 604800, 39500000, 39500000, 7900000, 1975000),
            (3, 1036800, 67000000, 67000000, 13400000, 3350000),
        ],
    ),
    # ======================== ECONOMY TREE ========================
    (
        "e_bread_1",
        "ECONOMY",
        "Bread Output I",
        None,
        1,
        None,
        [
            (1, 15, 350, 350, 70, 18),
            (2, 30, 650, 650, 130, 32),
            (3, 75, 1500, 1500, 300, 75),
        ],
    ),
    (
        "e_wood_1",
        "ECONOMY",
        "Logging Output I",
        None,
        2,
        "e_bread_1",
        [
            (1, 25, 600, 600, 120, 30),
            (2, 50, 1100, 1100, 220, 55),
            (3, 120, 2400, 2400, 480, 120),
        ],
    ),
    (
        "e_gather_1",
        "ECONOMY",
        "Gathering Speed I",
        "GATHERING",
        4,
        "e_wood_1",
        [
            (1, 180, 14000, 14000, 2800, 700),
            (2, 320, 24000, 24000, 4800, 1200),
            (3, 720, 52000, 52000, 10400, 2600),
        ],
    ),
    (
        "e_gold_1",
        "ECONOMY",
        "Gold Extraction I",
        "GOLD",
        6,
        "e_gather_1",
        [
            (1, 450, 32000, 32000, 6400, 1600),
            (2, 780, 56000, 56000, 11200, 2800),
            (3, 1800, 125000, 125000, 25000, 6250),
        ],
    ),
    (
        "e_gather_2",
        "ECONOMY",
        "Gathering Speed II",
        "GATHERING",
        10,
        "e_gold_1",
        [
            (1, 2400, 170000, 170000, 34000, 8500),
            (2, 3900, 280000, 280000, 56000, 14000),
            (3, 8400, 590000, 590000, 118000, 29500),
        ],
    ),
    (
        "e_gold_2",
        "ECONOMY",
        "Gold Extraction II",
        "GOLD",
        15,
        "e_gather_2",
        [
            (1, 14400, 980000, 980000, 196000, 49000),
            (2, 21600, 1450000, 1450000, 290000, 72500),
            (3, 43200, 2850000, 2850000, 570000, 142500),
        ],
    ),
    (
        "e_gather_3",
        "ECONOMY",
        "Gathering Speed III",
        "GATHERING",
        20,
        "e_gold_2",
        [
            (1, 54000, 3600000, 3600000, 720000, 180000),
            (2, 86400, 5700000, 5700000, 1140000, 285000),
            (3, 172800, 11200000, 11200000, 2240000, 560000),
        ],
    ),
    (
        "e_gold_3",
        "ECONOMY",
        "Gold Extraction III",
        "GOLD",
        25,
        "e_gather_3",
        [
            (1, 151200, 9900000, 9900000, 1980000, 495000),
            (2, 237600, 15400000, 15400000, 3080000, 770000),
            (3, 432000, 27500000, 27500000, 5500000, 1375000),
        ],
    ),
    # ======================== BATTLE TREE ========================
    (
        "b_weapons_1",
        "BATTLE",
        "Weapons Prep I",
        "ATTACK",
        2,
        None,
        [
            (1, 35, 900, 900, 180, 45),
            (2, 70, 1700, 1700, 340, 85),
            (3, 160, 3800, 3800, 760, 190),
        ],
    ),
    (
        "b_armor_1",
        "BATTLE",
        "Armor Forging I",
        "DEFENSE",
        3,
        "b_weapons_1",
        [
            (1, 60, 1600, 1600, 320, 80),
            (2, 120, 3100, 3100, 620, 155),
            (3, 280, 7200, 7200, 1440, 360),
        ],
    ),
    (
        "b_regiment_1",
        "BATTLE",
        "Regimental Expansion I",
        "MARCH CAP",
        6,
        "b_armor_1",
        [
            (1, 600, 45000, 45000, 9000, 2250),
            (2, 1050, 78000, 78000, 15600, 3900),
            (3, 2400, 175000, 175000, 35000, 8750),
        ],
    ),
    (
        "b_inf_health_1",
        "BATTLE",
        "Infantry Health I",
        "INF HEALTH",
        9,
        "b_regiment_1",
        [
            (1, 1800, 130000, 130000, 26000, 6500),
            (2, 2900, 210000, 210000, 42000, 10500),
            (3, 6300, 450000, 450000, 90000, 22500),
        ],
    ),
    (
        "b_arc_leth_1",
        "BATTLE",
        "Archer Lethality I",
        "ARC LETHALITY",
        11,
        "b_regiment_1",
        [
            (1, 2400, 175000, 175000, 35000, 8750),
            (2, 3800, 275000, 275000, 55000, 13750),
            (3, 8100, 580000, 580000, 116000, 29000),
        ],
    ),
    (
        "b_cav_leth_1",
        "BATTLE",
        "Cavalry Lethality I",
        "CAV LETHALITY",
        12,
        "b_regiment_1",
        [
            (1, 2600, 190000, 190000, 38000, 9500),
            (2, 4100, 295000, 295000, 59000, 14750),
            (3, 8800, 620000, 620000, 124000, 31000),
        ],
    ),
    (
        "b_regiment_2",
        "BATTLE",
        "Regimental Expansion II",
        "MARCH CAP",
        16,
        "b_arc_leth_1",
        [
            (1, 18000, 1250000, 1250000, 250000, 62500),
            (2, 28800, 1950000, 1950000, 390000, 97500),
            (3, 57600, 3800000, 3800000, 760000, 190000),
        ],
    ),
    (
        "b_coalition_1",
        "BATTLE",
        "Coalition Command",
        "RALLY CAP",
        20,
        "b_regiment_2",
        [
            (1, 43200, 2900000, 2900000, 580000, 145000),
            (2, 68400, 4500000, 4500000, 900000, 225000),
            (3, 136800, 8900000, 8900000, 1780000, 445000),
        ],
    ),
    (
        "b_apex_combat",
        "BATTLE",
        "Apex Lethality & Health",
        "COMBAT MAX",
        25,
        "b_coalition_1",
        [
            (1, 151200, 9900000, 9900000, 1980000, 495000),
            (2, 237600, 15400000, 15400000, 3080000, 770000),
            (3, 432000, 27500000, 27500000, 5500000, 1375000),
        ],
    ),
)

TECH_MAP = {t[0]: t for t in ARBRES_TECH_DATA}

from core.kvk_engine import OLANDER_ORATION_PALIERS

def planifier_recherches_hors_kvk_vs_kvk(
    candidats_tries: list[dict],
    budget_accel_secondes: int = 0,
    jours_avant_kvk_j2: int = 12,
    olander_oration_lvl: int = 0,
) -> dict:
    """
    Sépare les prochaines technologies débloquées en deux files stratégiques :
    - 'file_hors_kvk' : Recherches courtes (<= 36h réelles) ou bonus de vitesse à lancer
      en continu en file naturelle d'ici le prochain KvK (0 speedup dépensé).
    - 'file_kvk_j2'   : Recherches longues (> 36h réelles) à garder pour le Jour 2 du KvK
      avec Ministre de la Science + Speedups Recherche (30 pts/min).
    """
    file_hors_kvk = []
    file_kvk_j2 = []

    secondes_naturelles_dispo = max(0, int(jours_avant_kvk_j2)) * 86400
    cumul_sec_hors_kvk = 0
    cumul_sec_kvk = 0

    oration = OLANDER_ORATION_PALIERS.get(
        max(0, min(10, int(olander_oration_lvl))), OLANDER_ORATION_PALIERS[0]
    )
    mult_olander = 1.0 + (oration["bonus_pct"] / 100.0)

    for step in candidats_tries:
        sec_red = int(step.get("sec_reduite") or 0)
        badge = str(step.get("badge") or "")
        est_vitesse = badge in ("RESEARCH SPEED", "BUILD SPEED", "TRAIN SPEED")

        # Critère Hors-KvK : <= 36h (129 600s) ou bonus de vitesse <= 48h (172 800s)
        est_courte = (sec_red <= 129_600) or (est_vitesse and sec_red <= 172_800)

        item = dict(step)
        if est_courte and (cumul_sec_hors_kvk + sec_red <= max(secondes_naturelles_dispo, 172_800)):
            cumul_sec_hors_kvk += sec_red
            item["conseil_timing"] = "✅ Lancer en file naturelle (0 speedup)"
            file_hors_kvk.append(item)
        else:
            cumul_sec_kvk += sec_red
            finançable_j2 = budget_accel_secondes >= cumul_sec_kvk
            pts_kvk = int(round((sec_red / 60.0) * 30 * mult_olander))
            item["finançable_j2"] = finançable_j2
            item["pts_kvk_j2"] = pts_kvk
            item["conseil_timing"] = (
                "👑 Garder pour KvK J2 (+Ministre Science)"
                if finançable_j2
                else "⏳ Manque speedups pour J2"
            )
            file_kvk_j2.append(item)

    minutes_accel_totales = max(0, int(budget_accel_secondes)) // 60
    pts_kvk_stock_accel = int(round(minutes_accel_totales * 30 * mult_olander))

    return {
        "jours_avant_kvk_j2": jours_avant_kvk_j2,
        "file_hors_kvk": file_hors_kvk[:6],
        "file_kvk_j2": file_kvk_j2[:8],
        "jours_accel_dispo": round(minutes_accel_totales / 1440, 1),
        "pts_kvk_stock_accel": pts_kvk_stock_accel,
        "olander_bonus_pct": oration["bonus_pct"],
    }


def formater_duree(secondes: int) -> str:
    sec = max(0, int(secondes))
    if sec < 60:
        return f"{sec}s"
    jours, rem = divmod(sec, 86400)
    heures, rem = divmod(rem, 3600)
    minutes, s = divmod(rem, 60)
    if jours > 0:
        return f"{jours}d {heures}h {minutes}m"
    if heures > 0:
        return f"{heures}h {minutes}m"
    return f"{minutes}m {s}s" if s > 0 else f"{minutes}m"


def formater_court(val: int) -> str:
    v = int(val)
    if v >= 1_000_000:
        return f"{v / 1_000_000:.2f}M".rstrip("0").rstrip(".")
    if v >= 1_000:
        return f"{v / 1_000:.1f}K".rstrip("0").rstrip(".")
    return str(v)


def appliquer_prerequis_cascades(
    niveaux_actuels: dict[str, int],
    tech_id: str,
    nouveau_niveau: int,
    auto_prerequis: bool = True,
) -> dict[str, int]:
    """Met à jour le niveau d'une technologie et valide ses prérequis en cascade si activé."""
    res = dict(niveaux_actuels)
    if tech_id not in TECH_MAP:
        return res

    max_lvl = len(TECH_MAP[tech_id][6])
    nv = max(0, min(max_lvl, int(nouveau_niveau)))
    res[tech_id] = nv

    if nv > 0 and auto_prerequis:
        cur_id = TECH_MAP[tech_id][5]
        while cur_id and cur_id in TECH_MAP:
            req_max = len(TECH_MAP[cur_id][6])
            if res.get(cur_id, 0) < req_max:
                res[cur_id] = req_max
            cur_id = TECH_MAP[cur_id][5]
    return res


def _poids_selon_angle(
    angle: str, arbre: str, badge: str | None, prio_rech: bool, prio_const: bool
) -> float:
    poids = 1.0
    if angle == "CROISSANCE_VITESSE":
        if badge == "RESEARCH SPEED":
            poids = 32.0
        elif badge == "BUILD SPEED":
            poids = 22.0
        elif badge in ("MARCH QUEUE", "TRAIN SPEED"):
            poids = 14.0
        elif arbre == "GROWTH":
            poids = 8.0
    elif angle == "COMBAT_RALLYE":
        if badge in ("MARCH CAP", "MARCH QUEUE", "RALLY CAP"):
            poids = 28.0
        elif badge in ("INF HEALTH", "ARC LETHALITY", "CAV LETHALITY", "COMBAT MAX"):
            poids = 24.0
        elif badge in ("ATTACK", "DEFENSE"):
            poids = 16.0
        elif badge == "RESEARCH SPEED":
            poids = 12.0
    elif angle == "ECONOMIE_RECOLTE":
        if badge in ("GOLD", "GATHERING"):
            poids = 28.0
        elif arbre == "ECONOMY":
            poids = 16.0
        elif badge == "RESEARCH SPEED":
            poids = 14.0
    else:  # EQUILIBRE
        if badge == "RESEARCH SPEED":
            poids = 24.0
        elif badge in ("MARCH CAP", "MARCH QUEUE", "INF HEALTH", "ARC LETHALITY"):
            poids = 18.0
        elif badge in ("BUILD SPEED", "GOLD", "GATHERING"):
            poids = 14.0

    if badge == "RESEARCH SPEED" and prio_rech:
        poids *= 1.4
    if badge == "BUILD SPEED" and prio_const:
        poids *= 1.3
    return poids


def construire_optimiseur_academie(
    niveaux_actuels: dict[str, int],
    niveau_academie: int = 25,
    bonus_vitesse_pct: float = 110.0,
    angle_recherche: str = "CROISSANCE_VITESSE",
    arbres_cibles: list[str] | None = None,
    prio_vitesse_recherche: bool = True,
    prio_vitesse_construction: bool = True,
    mode_kvk: bool = False,
    budget_accel_secondes: int = 0,
    limiter_par_ressources: bool = False,
    stocks_ressources: dict[str, int] | None = None,
    jours_avant_kvk_j2: int = 12,
    olander_oration_lvl: int = 0,
) -> dict:
    """Calcule l'ordre optimal des recherches, le récapitulatif global et les 3 arbres détaillés."""
    cibles = set(arbres_cibles or ["GROWTH", "ECONOMY", "BATTLE"])
    mult_vitesse = 1.0 + (max(0.0, float(bonus_vitesse_pct)) / 100.0)
    res_dispo = dict(stocks_ressources or {"food": 0, "wood": 0, "stone": 0, "iron": 0})

    recap_arbres = {
        "GROWTH": {
            "code": "GROWTH",
            "nom": "Growth Tree",
            "faits": 0,
            "total": 0,
            "sec_restantes": 0,
            "food": 0,
            "wood": 0,
            "stone": 0,
            "iron": 0,
            "cartes": [],
            "lignes": [],
        },
        "ECONOMY": {
            "code": "ECONOMY",
            "nom": "Economy Tree",
            "faits": 0,
            "total": 0,
            "sec_restantes": 0,
            "food": 0,
            "wood": 0,
            "stone": 0,
            "iron": 0,
            "cartes": [],
            "lignes": [],
        },
        "BATTLE": {
            "code": "BATTLE",
            "nom": "Battle Tree",
            "faits": 0,
            "total": 0,
            "sec_restantes": 0,
            "food": 0,
            "wood": 0,
            "stone": 0,
            "iron": 0,
            "cartes": [],
            "lignes": [],
        },
    }

    candidats_optimaux = []

    for tid, arbre, nom, badge, acad_req, prereq_id, steps in ARBRES_TECH_DATA:
        info_a = recap_arbres[arbre]
        lvl_cur = max(0, min(len(steps), int(niveaux_actuels.get(tid, 0))))
        lvl_max = len(steps)

        info_a["faits"] += lvl_cur
        info_a["total"] += lvl_max

        prereq_ok = True
        if prereq_id and prereq_id in TECH_MAP:
            prereq_max = len(TECH_MAP[prereq_id][6])
            prereq_ok = int(niveaux_actuels.get(prereq_id, 0)) >= prereq_max

        acad_ok = int(niveau_academie) >= acad_req

        etapes_carte = []
        for step_num, sec_base, food, wood, stone, iron in steps:
            fait = lvl_cur >= step_num
            sec_reduite = max(1, math.ceil(sec_base / mult_vitesse))
            duree_base_str = formater_duree(sec_base)
            duree_red_str = formater_duree(sec_reduite)
            cout_court = f"🌾{formater_court(food)} 🪵{formater_court(wood)} 🪨{formater_court(stone)} ⛓️{formater_court(iron)}"

            if not fait:
                info_a["sec_restantes"] += sec_reduite
                info_a["food"] += food
                info_a["wood"] += wood
                info_a["stone"] += stone
                info_a["iron"] += iron

            etapes_carte.append(
                {
                    "step": step_num,
                    "fait": fait,
                    "duree_base": duree_base_str,
                    "duree_reduite": duree_red_str,
                    "cout_court": cout_court,
                }
            )

            info_a["lignes"].append(
                {
                    "tech_id": tid,
                    "nom": nom,
                    "badge": badge,
                    "step": step_num,
                    "fait": fait,
                    "duree_base": duree_base_str,
                    "duree_reduite": duree_red_str,
                    "cout_court": cout_court,
                }
            )

            if not fait and arbre in cibles and acad_ok:
                poids = _poids_selon_angle(
                    angle_recherche,
                    arbre,
                    badge,
                    prio_vitesse_recherche,
                    prio_vitesse_construction,
                )
                if not prereq_ok:
                    poids *= 0.20

                score = (poids * 10_000.0) / max(
                    1, sec_reduite + (step_num - lvl_cur) * 30
                )
                ressources_ok = (
                    res_dispo["food"] >= food
                    and res_dispo["wood"] >= wood
                    and res_dispo["stone"] >= stone
                    and res_dispo["iron"] >= iron
                )
                candidats_optimaux.append(
                    {
                        "score": score,
                        "tech_id": tid,
                        "nom": nom,
                        "badge": badge,
                        "arbre_nom": info_a["nom"],
                        "arbre_code": arbre,
                        "step": step_num,
                        "sec_reduite": sec_reduite,
                        "duree_str": duree_red_str,
                        "cout_court": cout_court,
                        "food": food,
                        "wood": wood,
                        "stone": stone,
                        "iron": iron,
                        "ressources_ok": ressources_ok,
                    }
                )

        info_a["cartes"].append(
            {
                "tech_id": tid,
                "nom": nom,
                "badge": badge,
                "acad_req": acad_req,
                "acad_ok": acad_ok,
                "lvl_cur": lvl_cur,
                "lvl_max": lvl_max,
                "complet": lvl_cur >= lvl_max,
                "etapes": etapes_carte,
            }
        )

    candidats_optimaux.sort(key=lambda x: x["score"], reverse=True)
    suggestions = []
    temps_cumule_kvk = 0
    rem_food, rem_wood, rem_stone, rem_iron = (
        res_dispo["food"],
        res_dispo["wood"],
        res_dispo["stone"],
        res_dispo["iron"],
    )

    for c in candidats_optimaux:
        if mode_kvk and budget_accel_secondes > 0:
            if temps_cumule_kvk + c["sec_reduite"] > budget_accel_secondes:
                continue
        if limiter_par_ressources:
            if (
                rem_food < c["food"]
                or rem_wood < c["wood"]
                or rem_stone < c["stone"]
                or rem_iron < c["iron"]
            ):
                continue
            rem_food -= c["food"]
            rem_wood -= c["wood"]
            rem_stone -= c["stone"]
            rem_iron -= c["iron"]

        temps_cumule_kvk += c["sec_reduite"]
        suggestions.append(c)
        if len(suggestions) >= 12:
            break

    tot_faits = tot_steps = tot_sec = 0
    tot_food = tot_wood = tot_stone = tot_iron = 0

    for code_a, a in recap_arbres.items():
        a["pct"] = round((a["faits"] / a["total"]) * 100) if a["total"] > 0 else 0
        a["temps_restant_str"] = formater_duree(a["sec_restantes"])
        a["food_str"] = formater_court(a["food"])
        a["wood_str"] = formater_court(a["wood"])
        a["stone_str"] = formater_court(a["stone"])
        a["iron_str"] = formater_court(a["iron"])
        proch = next((s for s in suggestions if s["arbre_code"] == code_a), None)
        a["prochaine_str"] = (
            f"{proch['nom']} Lv.{proch['step']} ({proch['duree_str']})"
            if proch
            else "Arbre complété"
        )

        tot_faits += a["faits"]
        tot_steps += a["total"]
        tot_sec += a["sec_restantes"]
        tot_food += a["food"]
        tot_wood += a["wood"]
        tot_stone += a["stone"]
        tot_iron += a["iron"]

    proch_g = suggestions[0] if suggestions else None

    plan_kvk_acad = planifier_recherches_hors_kvk_vs_kvk(
        candidats_tries=candidats_optimaux,
        budget_accel_secondes=budget_accel_secondes,
        jours_avant_kvk_j2=jours_avant_kvk_j2,
        olander_oration_lvl=olander_oration_lvl,
    )


    return {
        "suggestions": suggestions,
        "global": {
            "faits": tot_faits,
            "total": tot_steps,
            "pct": round((tot_faits / tot_steps) * 100) if tot_steps > 0 else 0,
            "temps_restant_str": formater_duree(tot_sec),
            "food_str": formater_court(tot_food),
            "wood_str": formater_court(tot_wood),
            "stone_str": formater_court(tot_stone),
            "iron_str": formater_court(tot_iron),
            "prochaine_str": f"{proch_g['nom']} Lv.{proch_g['step']} ({proch_g['duree_str']})"
            if proch_g
            else "Toutes les recherches cibles terminées",
        },
        "arbres": recap_arbres,
        "plan_kvk_acad": plan_kvk_acad,
    }
