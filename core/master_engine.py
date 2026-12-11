import json
import math
import os

ORDRES_PRIORITE_GUIDE = {
    "🌱 F2P / Économie Composée (Pan → Valora → Wilson → Catherine)": (
        "pan",
        "valora",
        "wilson",
        "catherine",
        "olander",
        "roman",
        "isnor",
        "aena",
        "guinevere",
        "cassia",
    ),
    "⚔️ Guerre / Rally Lead (Valora → Cassia → Olander → Wilson)": (
        "valora",
        "cassia",
        "olander",
        "wilson",
        "pan",
        "catherine",
        "guinevere",
        "isnor",
        "aena",
        "roman",
    ),
    "🏟️ Focus Arène (Pan → Valora → Roman → Wilson)": (
        "pan",
        "valora",
        "roman",
        "wilson",
        "catherine",
        "olander",
        "isnor",
        "aena",
        "guinevere",
        "cassia",
    ),
    "🎁 Focus Événements (Pan → Valora → Wilson → Catherine → Aena)": (
        "pan",
        "valora",
        "wilson",
        "catherine",
        "olander",
        "aena",
        "isnor",
        "roman",
        "guinevere",
        "cassia",
    ),
}

FIRST_STOPS_AFFINITE = {
    "pan": {
        "palier": 50,
        "label": "Casual 2 (50)",
        "emblemes_total": 75,
        "note": "Ouvre les récompenses quotidiennes",
    },
    "valora": {
        "palier": 40,
        "label": "Casual 1 (40)",
        "emblemes_total": 50,
        "note": "Ouvre les 4 skills (Forgehammers)",
    },
    "wilson": {
        "palier": 80,
        "label": "Close 2 (80)",
        "emblemes_total": 216,
        "note": "Mobilization & Championship Lv.10",
    },
    "catherine": {
        "palier": 40,
        "label": "Casual 1 (40)",
        "emblemes_total": 80,
        "note": "Ouvre les Countess Chests quotidiens",
    },
    "olander": {
        "palier": 10,
        "label": "Acquaintance 1 (10)",
        "emblemes_total": 20,
        "note": "Oration Lv.1 (coffre 350K KvK)",
    },
    "roman": {
        "palier": 50,
        "label": "Casual 2 (50)",
        "emblemes_total": 120,
        "note": "Récompenses Arène quotidiennes",
    },
    "isnor": {
        "palier": 40,
        "label": "Casual 1 (40)",
        "emblemes_total": 100,
        "note": "Ouvre Backchannels (Eternity's Reach)",
    },
    "aena": {
        "palier": 40,
        "label": "Casual 1 (40)",
        "emblemes_total": 80,
        "note": "Ouvre les 4 skills (Caravanes)",
    },
    "guinevere": {
        "palier": 30,
        "label": "Acquaintance 3 (30)",
        "emblemes_total": 72,
        "note": "Max Efficiency Lv.7 (+70% Relic Coins)",
    },
    "cassia": {
        "palier": 1,
        "label": "Attente / Réserve",
        "emblemes_total": 0,
        "note": "Coût très élevé (420 pour Casual 2)",
    },
}

SOFT_CAPS_SKILLS = {
    "valora": (3, 3, 1, 1),
    "pan": (4, 3, 2, 1),
    "wilson": (10, 4, 10, 3),
    "catherine": (5, 3, 5, 5),
    "olander": (1, 1, 1, 1),
    "roman": (3, 3, 1, 1),
    "isnor": (3, 1, 1, 1),
    "aena": (3, 3, 3, 5),
    "guinevere": (3, 5, 4, 7),
    "cassia": (4, 3, 5, 5),
}

JALONS_ARRIVEE_MASTERS = (
    {
        "vague": "Vague 1 · Master Academy (Valora, Pan, Roman, Cassia)",
        "jour_min": 101,
        "jour_max": 114,
        "prerequis": "Centre-Ville 25 + Héros Génération 3",
        "stock_a_preparer": "125 Emblèmes (75 Pan + 50 Valora) + TC 25 prêt",
    },
    {
        "vague": "Vague 2 · Guinevere & Wilson (Alliance Events)",
        "jour_min": 145,
        "jour_max": 175,
        "prerequis": "Mise à jour Royaume (Gen 4+)",
        "stock_a_preparer": "216 Emblèmes pour Wilson Close 2 + 72 pour Guinevere",
    },
    {
        "vague": "Vague 3 · Aena, Isnor, Olander & Catherine",
        "jour_min": 185,
        "jour_max": 220,
        "prerequis": "Déploiement progressif par tranche de serveurs (Badlands)",
        "stock_a_preparer": "100 Emblèmes (80 Catherine + 20 Olander) + Adventure Supplies",
    },
)

from core.kvk_engine import OLANDER_ORATION_PALIERS

def analyser_timing_kvk_masters(
    cartes: list[dict],
    etapes_atteignables: list[dict],
    etapes_apprentissage: list[dict],
    stocks: dict[str, int],
    jours_avant_kvk_j5: int = 14,
) -> dict:
    """
    Calcule :
    - Le statut dédié d'Olander (niveau d'affinité, niveau Oration, bonus KvK % & coffre bonus)
    - Les actions autorisées Hors-KvK (file passive 1 XP/sec, Journey/Adventure Supplies)
    - Le score KvK Jour 5 sécurisé en sac (Accélérateurs Compétence Expert 30 pts/min + Manuscrits + Emblèmes).
    """
    olander_carte = next((c for c in cartes if c["id"] == "olander"), None)
    olander_debloque = bool(olander_carte and olander_carte.get("debloque"))
    olander_aff = int(olander_carte.get("niveau_affinite", 0)) if olander_debloque else 0

    oration_lvl = 0
    if olander_debloque and olander_carte.get("skills"):
        oration_lvl = int(olander_carte["skills"][0].get("niveau", 0))

    oration_info = OLANDER_ORATION_PALIERS.get(
        max(0, min(10, oration_lvl)), OLANDER_ORATION_PALIERS[0]
    )
    next_oration_info = OLANDER_ORATION_PALIERS.get(min(10, oration_lvl + 1), oration_info)
    mult_olander = 1.0 + (oration_info["bonus_pct"] / 100.0)

    # Estimation des points KvK Jour 5 en sac
    accel_min = int(stocks.get("accel_min", 0))
    manuscrits = int(stocks.get("manuscrits", 0))
    emb_gen = int(stocks.get("emblemes_generiques", 0))
    emb_spec_total = sum(int(c.get("emblemes_specifiques", 0)) for c in cartes)

    # Barème KvK Jour 5 : 30 pts/min d'accélération + valeur des manuscrits & emblèmes dépensés
    pts_accel_j5 = accel_min * 30
    pts_manuscrits_j5 = manuscrits * 350
    pts_emblemes_j5 = (emb_gen + emb_spec_total) * 6_000
    total_pts_j5 = int(round((pts_accel_j5 + pts_manuscrits_j5 + pts_emblemes_j5) * mult_olander))

    # File passive gratuite d'ici le Jour 5 (86 400 XP / jour = 1 XP/sec)
    xp_passive_dispo_j5 = max(0, int(jours_avant_kvk_j5)) * 86_400

    return {
        "jours_avant_kvk_j5": jours_avant_kvk_j5,
        "olander_debloque": olander_debloque,
        "olander_aff": olander_aff,
        "oration_lvl": oration_lvl,
        "oration_bonus_pct": oration_info["bonus_pct"],
        "coffre_olander": oration_info["coffre_bonus"],
        "next_oration_bonus_pct": next_oration_info["bonus_pct"],
        "next_coffre_olander": next_oration_info["coffre_bonus"],
        "olander_prochaine_porte": olander_carte.get("prochaine_porte") if olander_carte else None,
        "xp_passive_dispo_j5": xp_passive_dispo_j5,
        "total_pts_j5": total_pts_j5,
        "nb_etapes_pretes_j5": len(etapes_atteignables) + len(etapes_apprentissage),
    }


def evaluer_disponibilite_masters_serveur(age_serveur_jours: int, kid: int = 0) -> dict:
    """Calcule l'état d'ouverture de la Master Academy et le compte à rebours des prochaines vagues."""
    age = max(1, int(age_serveur_jours))
    academy_ouverte = age >= 101
    jours_avant_ouverture = max(0, 101 - age)

    etapes_vagues = []
    for j in JALONS_ARRIVEE_MASTERS:
        if age >= j["jour_max"]:
            statut = "✅ Déployé sur votre serveur"
            etat_code = "actif"
        elif age >= j["jour_min"]:
            statut = "🟡 Fenêtre d'arrivée en cours !"
            etat_code = "fenetre"
        else:
            reste = j["jour_min"] - age
            statut = f"⏳ Dans ~{reste} jour(s) (Jour {j['jour_min']})"
            etat_code = "futur"

        etapes_vagues.append(
            {
                **j,
                "statut": statut,
                "etat_code": etat_code,
            }
        )

    return {
        "age_serveur": age,
        "kid": kid,
        "academy_ouverte": academy_ouverte,
        "jours_avant_ouverture": jours_avant_ouverture,
        "vagues": etapes_vagues,
    }


def charger_referentiel_masters(chemin_json: str) -> list[dict]:
    if not os.path.exists(chemin_json):
        return []
    with open(chemin_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else data.get("masters", [])


def _formater_duree_apprentissage(secondes: int) -> str:
    if secondes <= 0:
        return "Instantané"
    heures = secondes // 3600
    jours, h_rest = divmod(heures, 24)
    if jours > 0:
        return f"{jours}j {h_rest}h"
    if heures > 0:
        return f"{heures}h {(secondes % 3600) // 60}m"
    return f"{max(1, secondes // 60)} min"


def construire_tableau_bord_masters(
    referentiel: list[dict],
    experts_qs,
    stocks: dict[str, int],
    profil_jeu: str,
    respecter_soft_caps: bool = True,
    mode_kvk_strict: bool = False,
    jours_avant_kvk_j5: int = 14
) -> dict:
    """
    Calcule les cartes des 10 Maîtres, le franchissement des portes d'emblèmes
    (Spécifiques + Génériques) et la file unique de compétences (Manuscrits + Accélérateurs).
    """
    map_json = {
        str(m["id"]).lower(): m
        for m in referentiel
        if isinstance(m, dict) and m.get("id")
    }
    ordre = ORDRES_PRIORITE_GUIDE.get(
        profil_jeu, next(iter(ORDRES_PRIORITE_GUIDE.values()))
    )
    db_map = {str(e.expert_id).lower(): e for e in experts_qs}

    emblemes_generiques = int(stocks.get("emblemes_generiques", 0))
    cartes = []
    total_master_power = 0
    tot_atk = tot_def = tot_let = tot_hp = 0.0

    for mid in ordre:
        meta = map_json.get(mid) or {}
        obj = db_map.get(mid)
        if not obj:
            continue

        debloque = bool(obj.debloque)
        aff_lvl = max(1, int(obj.niveau_affinite)) if debloque else 0
        emb_spec = int(getattr(obj, "emblemes_specifiques", 0))
        stop_info = FIRST_STOPS_AFFINITE.get(
            mid,
            {"palier": 40, "label": "Casual 1 (40)", "emblemes_total": 50, "note": ""},
        )

        affinity_dict = meta.get("affinity") or {}
        affinity_bonus_dict = meta.get("affinityBonus") or {}

        if debloque:
            level_powers = affinity_dict.get("levelPower") or []
            pwr_aff = (
                int(level_powers[aff_lvl - 1])
                if len(level_powers) >= aff_lvl
                else aff_lvl * 12_500
            )

            bonuses = affinity_dict.get("levelBonus") or []
            val_bonus = float(bonuses[aff_lvl - 1]) if len(bonuses) >= aff_lvl else 0.0
            b_type = str(affinity_bonus_dict.get("EN") or "")
            if "Attack" in b_type or "Atk" in b_type:
                tot_atk += val_bonus
            if "Defense" in b_type or "Def" in b_type:
                tot_def += val_bonus
            if "Lethality" in b_type:
                tot_let += val_bonus
            if "Health" in b_type:
                tot_hp += val_bonus
        else:
            pwr_aff = 0

        # Portes d'emblèmes (Breakthroughs tous les 10 niveaux)
        gates = affinity_dict.get("gates") or []
        breakthroughs = []
        prochaine_porte = None
        for g in gates or [
            {"level": (i + 1) * 10, "emblems": (i + 1) * 12} for i in range(10)
        ]:
            if not isinstance(g, dict):
                continue
            lvl_g = int(g.get("level") or 10)
            emb_g = int(g.get("emblems") or 0)
            atteint = debloque and aff_lvl >= lvl_g
            breakthroughs.append({"level": lvl_g, "emblems": emb_g, "atteint": atteint})
            if not atteint and prochaine_porte is None:
                total_dispo_porte = emb_spec + emblemes_generiques
                prochaine_porte = {
                    "level": lvl_g,
                    "emblems": emb_g,
                    "emb_spec": emb_spec,
                    "generiques_a_convertir": max(0, emb_g - emb_spec),
                    "manque": max(0, emb_g - total_dispo_porte),
                    "faisable": total_dispo_porte >= emb_g,
                }

        # 4 Compétences actives
        skills_detail = []
        pwr_skills = 0
        raw_skills = meta.get("skills") or []
        # 1. Dans la boucle des 4 compétences (skills_detail) :
        for s_idx in range(4):
            cur_s = int(getattr(obj, f"skill_{s_idx + 1}_niv", 0)) if debloque else 0
            cur_xp = int(getattr(obj, f"skill_{s_idx + 1}_xp", 0)) if debloque else 0
            s_meta = (raw_skills[s_idx] if s_idx < len(raw_skills) else None) or {}
            req_aff = int(s_meta.get("unlockRelLevel") or (s_idx + 1) * 10)
            levels_list = s_meta.get("levels") or []

            if (
                debloque
                and 0 < cur_s <= len(levels_list)
                and isinstance(levels_list[cur_s - 1], dict)
            ):
                pwr_skills += int(levels_list[cur_s - 1].get("power") or 0)

            next_lvl_info = (
                levels_list[cur_s]
                if (
                    debloque
                    and 0 <= cur_s < len(levels_list)
                    and isinstance(levels_list[cur_s], dict)
                )
                else {}
            )
            xp_requis_suivant = int(next_lvl_info.get("xpCost") or 0)
            man_requis_suivant = int(next_lvl_info.get("manuscripts") or 0)

            effet_actuel = (
                levels_list[cur_s - 1].get("effect", "")
                if (
                    debloque
                    and 0 < cur_s <= len(levels_list)
                    and isinstance(levels_list[cur_s - 1], dict)
                )
                else f"Débloque au Niv. Affinité {req_aff}"
            )
            name_dict = s_meta.get("name") or {}
            desc_dict = s_meta.get("description") or {}
            skills_detail.append(
                {
                    "index": s_idx + 1,
                    "nom": name_dict.get("FR")
                    or name_dict.get("EN")
                    or f"Compétence {s_idx + 1}",
                    "desc": desc_dict.get("FR") or desc_dict.get("EN") or "",
                    "niveau": cur_s,
                    "xp_actuel": cur_xp,
                    "xp_requis": xp_requis_suivant,
                    "man_requis": man_requis_suivant,
                    "xp_pret": xp_requis_suivant > 0 and cur_xp >= xp_requis_suivant,
                    "debloque": debloque and aff_lvl >= req_aff,
                    "unlock_req": req_aff,
                    "effet_actuel": effet_actuel,
                }
            )

        m_name = meta.get("name") or {}
        m_title = meta.get("title") or {}
        m_desc = meta.get("description") or {}

        pwr_master_total = pwr_aff + pwr_skills
        total_master_power += pwr_master_total

        cartes.append(
            {
                "id": mid,
                "db_id": obj.id,
                "rang_prio": ordre.index(mid) + 1,
                "nom": m_name.get("FR") or m_name.get("EN") or obj.nom,
                "titre": m_title.get("FR") or m_title.get("EN") or mid.upper(),
                "description": m_desc.get("FR") or m_desc.get("EN") or "",
                "debloque": debloque,
                "niveau_affinite": aff_lvl,
                "emblemes_specifiques": emb_spec,
                "pwr_affinite": pwr_aff,
                "pwr_skills": pwr_skills,
                "pwr_total": pwr_master_total,
                "first_stop": stop_info,
                "objectif_atteint": debloque and aff_lvl >= stop_info["palier"],
                "prochaine_porte": prochaine_porte,
                "breakthroughs": breakthroughs,
                "skills": skills_detail,
            }
        )

    # Simulation de la file unique d'apprentissage (1 XP/sec + Manuscrits + Accélérateurs)
    # Simulation complète de la file unique jusqu'à épuisement des Manuscrits + 5 étapes suivantes
    etat_sim = {
        c["id"]: {
            "nom": c["nom"],
            "affinite": c["niveau_affinite"],
            "nivs": [s["niveau"] for s in c["skills"]],
            "xps": [s["xp_actuel"] for s in c["skills"]],
        }
        for c in cartes
        if c["debloque"]
    }
    dispo_man = int(stocks.get("manuscrits", 0))
    dispo_accel_min = int(stocks.get("accel_min", 0))

    etapes_atteignables = []
    etapes_apprentissage = []
    etapes_manque_ressources = []

    for _ in range(200):
        if len(etapes_manque_ressources) >= 5:
            break

        candidats = []
        for eid, st_e in etat_sim.items():
            exp_data = map_json.get(eid) or {}
            rang_m = ordre.index(eid) if eid in ordre else 99
            bonus_maitre = (15 - min(15, rang_m)) * 5000

            for s_idx, skill in enumerate(exp_data.get("skills") or []):
                if not isinstance(skill, dict):
                    continue
                cur_lvl = st_e["nivs"][s_idx]
                cur_xp = st_e["xps"][s_idx]
                if st_e["affinite"] < int(skill.get("unlockRelLevel") or 1):
                    continue
                if respecter_soft_caps:
                    caps = SOFT_CAPS_SKILLS.get(eid, (10, 10, 10, 10))
                    if s_idx < len(caps) and cur_lvl >= caps[s_idx]:
                        continue
                levels_list = skill.get("levels") or []
                if cur_lvl >= len(levels_list):
                    continue

                nxt = levels_list[cur_lvl] or {}
                cout_man = int(nxt.get("manuscripts") or 0)
                cout_xp_sec = int(nxt.get("xpCost") or 0)
                xp_restant = max(0, cout_xp_sec - cur_xp)
                min_accel_req = math.ceil(xp_restant / 60)

                score = (bonus_maitre + max(0, (6 - cur_lvl) * 3000)) / max(1, cout_man)
                sk_name = skill.get("name") or {}
                candidats.append(
                    {
                        "score": score,
                        "eid": eid,
                        "nom_expert": st_e["nom"],
                        "s_idx": s_idx,
                        "skill_nom": sk_name.get("FR")
                        or sk_name.get("EN")
                        or f"Skill {s_idx + 1}",
                        "de": cur_lvl,
                        "vers": cur_lvl + 1,
                        "effet": nxt.get("effect") or "",
                        "manuscrits": cout_man,
                        "xp_sec": cout_xp_sec,
                        "xp_restant": xp_restant,
                        "min_accel_req": min_accel_req,
                        "duree_file": _formater_duree_apprentissage(xp_restant),
                    }
                )

        if not candidats:
            break

        candidats.sort(key=lambda x: x["score"], reverse=True)
        best = candidats[0]

        faisable_man = dispo_man >= best["manuscrits"]
        manque_m = max(0, best["manuscrits"] - dispo_man)
        if faisable_man:
            dispo_man -= best["manuscrits"]

        instant_accel = dispo_accel_min >= best["min_accel_req"]
        if faisable_man and instant_accel:
            dispo_accel_min -= best["min_accel_req"]

        xp_deja_la = etat_sim[best["eid"]]["xps"][best["s_idx"]]
        etat_sim[best["eid"]]["nivs"][best["s_idx"]] = best["vers"]
        etat_sim[best["eid"]]["xps"][best["s_idx"]] = max(
            0, xp_deja_la - best["xp_sec"]
        )

        etape_formatee = {
            **best,
            "faisable": faisable_man and not mode_kvk_strict,
            "manque_m": manque_m,
            "instant_accel": instant_accel,
        }

        if not faisable_man:
            etapes_manque_ressources.append(etape_formatee)
        elif best["xp_restant"] == 0:
            etapes_atteignables.append(etape_formatee)
        else:
            etapes_apprentissage.append(etape_formatee)

    timing_kvk_masters = analyser_timing_kvk_masters(
        cartes=cartes,
        etapes_atteignables=etapes_atteignables,
        etapes_apprentissage=etapes_apprentissage,
        stocks=stocks,
        jours_avant_kvk_j5=jours_avant_kvk_j5
    )

    return {
        "cartes": cartes,
        "total_master_power": total_master_power,
        "nb_debloques": sum(1 for c in cartes if c["debloque"]),
        "bonus_globaux": {
            "atk": round(tot_atk, 2),
            "def": round(tot_def, 2),
            "let": round(tot_let, 2),
            "hp": round(tot_hp, 2),
        },
        "etapes_atteignables": etapes_atteignables,
        "etapes_apprentissage": etapes_apprentissage,
        "etapes_manque_ressources": etapes_manque_ressources,
        "etapes_skills": etapes_atteignables
        + etapes_apprentissage
        + etapes_manque_ressources,
        "timing_kvk_masters": timing_kvk_masters,
    }
