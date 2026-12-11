import re

try:
    import cv2
except ImportError:
    cv2 = None
import numpy as np
import pytesseract

MOTS_CLES_PILIERS = {
    "master_power": ["master power"],
    "pet_power": ["pet power"],
    "hero_gear_power": ["hero gear power", "hero gear"],
    "building_power": ["building power"],
    "hero_power": ["hero power"],
    "tech_power": ["tech power"],
    "governor_gear": ["governor gear"],
    "governor_charm": ["governor charm"],
    "troop_power": ["troop power"],
}

_RAW_DETAILS_PILIERS = {
    "building_power": {
        "titre": "Building Power (Bâtiments)",
        "icone": "🏰",
        "url_outil": "/batiments/",
        "nom_outil": "Ouvrir le Planificateur Bâtiments",
        "timing": "Strongest Governor J1 · KvK Prep Jour 1",
        "actions": [
            "Hors-KvK : Gardez vos files actives en continu vers TC 30 et faites vos conversions quotidiennes au Creuset Truegold.",
            "KvK Jour 1 : Libérez votre Truegold (2 000 pts/TG), Tempered TG (30 000 pts/TTG) et Accélérateurs Construction (30 pts/min).",
            "Activez impérativement le titre Ministre de l'Intérieur (+50 %) et l'Aide d'Alliance avant d'accélérer.",
        ],
        "conseil": "Après TC 30, montez toujours l'Ambassade et votre Camp principal au même niveau TG pour débloquer le palier suivant du Centre-Ville.",
    },
    "tech_power": {
        "titre": "Tech Power (Recherche)",
        "icone": "🔬",
        "url_outil": "/recherches/",
        "nom_outil": "Ouvrir l'Optimiseur Académie",
        "timing": "Strongest Governor J1 · KvK Prep Jour 2",
        "actions": [
            "Hors-KvK : Enchaînez en file naturelle (0 speedup) les recherches courtes (<= 36h) et les bonus de vitesse (Tooling / Research Speed).",
            "KvK Jour 2 : Accélérez vos recherches longues de combat (Battle) et paliers hauts (30 pts/min).",
            "Demandez le titre Ministre de la Science + Aide d'Alliance avant d'utiliser vos speedups de recherche.",
        ],
        "conseil": "Chaque pourcent gagné en Vitesse de Recherche réduit définitivement le coût en speedups de toutes vos futures technologies.",
    },
    "hero_power": {
        "titre": "Hero Power (Héros)",
        "icone": "👑",
        "url_outil": "/heros/",
        "nom_outil": "Ouvrir l'Académie des Héros",
        "timing": "KvK Prep Jour 2 (Éclats/Roulette) · Jour 5 (Widgets)",
        "actions": [
            "Économisez vos Gemmes pour la Roulette Héros (120 tirages = 162 000 gemmes) le Jour 2 du KvK.",
            "Montez vos Joiners clés (Chenko, Yeonwoo, Hilde, Howard, Gordon) à 4.0⭐ pour débloquer leur compétence d'Expédition Niv. 5.",
            "Sanctuarisez vos Coffres de Widgets d'Arme Exclusive pour le Jour 5 du KvK (8 000 pts / widget).",
        ],
        "conseil": "Privilégiez les paliers pairs (+2, +4, +6) sur les widgets de votre trio Leader principal.",
    },
    "pet_power": {
        "titre": "Pet Power (Familiers)",
        "icone": "🐺",
        "url_outil": "/pets/",
        "nom_outil": "Ouvrir l'Académie des Familiers",
        "timing": "Strongest Governor J3 · KvK Prep Jour 3",
        "actions": [
            "Hors-KvK : Dépensez votre Nourriture de Familier (Pet Food) dès maintenant (0 pt en KvK) jusqu'au plafond de palier.",
            "KvK Jour 3 : Gardez vos Manuels, Potions et Médaillons pour les avancements (+10 niv.).",
            "KvK Jour 3 : Conservez vos Advanced Marks (15 000 pts / marque) pour raffiner Létalité et Santé.",
        ],
        "conseil": "Les compétences actives de familiers (dégâts et buffs de marche) s'appliquent aussi en Alliance Championship.",
    },
    "troop_power": {
        "titre": "Troop Power (Troupes)",
        "icone": "⚔️",
        "url_outil": "/troupes/",
        "nom_outil": "Ouvrir le Planificateur Troupes",
        "timing": "Strongest Governor J4 · KvK Prep Jour 4",
        "actions": [
            "Hors-KvK : Entraînez des troupes Tier-1 (ex. T9) en continu dans vos 3 casernes sans dépenser de speedups.",
            "KvK Jour 4 : Promouvez massivement tout votre stock Tier-1 vers votre Tier max (25 pts / troupe promue).",
            "Activez le titre Ministre de l'Éducation (+50 %) avant de lancer vos promotions avec speedups.",
        ],
        "conseil": "La promotion T9 → T10 rapporte un excellent ratio points/minute tout en évitant d'avoir des troupes obsolètes à l'infirmerie.",
    },
    "hero_gear_power": {
        "titre": "Hero Gear Power (Équipement Héros)",
        "icone": "🗡️",
        "url_outil": "/gear/",
        "nom_outil": "Ouvrir l'Atelier Équipements",
        "timing": "Hors-KvK (EXP) · KvK Jour 4 (Mithril) · Jour 5 (Hammers)",
        "actions": [
            "Hors-KvK : Dépensez votre EXP d'Équipement Héros dès maintenant (0 pt en KvK) sur les 6 pièces prioritaires (Gants/Plastron Inf, Casque/Bottes Arc & Cav).",
            "KvK Jour 4 : Gardez votre Mithril (140 000 pts / Mithril) pour les paliers d'Imbuement Rouge (120, 160, 200).",
            "KvK Jour 5 : Conservez vos Forgehammers (4 000 pts / hammer) pour monter la Mastery de vos 3 sets principaux.",
        ],
        "conseil": "Ne dépensez jamais de Forgehammers sur les pièces secondaires (rangs 7 à 12) : elles servent uniquement de banque d'EXP.",
    },
    "governor_gear": {
        "titre": "Governor Gear Power",
        "icone": "🛡️",
        "url_outil": "/gear/",
        "nom_outil": "Ouvrir l'Atelier Équipements",
        "timing": "Strongest Governor J5 · KvK Prep Jour 5",
        "actions": [
            "Hors-KvK : Validez chaque semaine vos échanges 100 % (Satin / Fils Dorés ➡️ Visions d'Artisan) avant le reset du dimanche soir.",
            "KvK Jour 5 : Dépensez vos stocks de Satin, Fils Dorés et Visions d'Artisan (36 pts / point de score).",
            "Montez vos 6 pièces de manière équilibrée (Infanterie en premier) pour débloquer les bonus de set complets (3/6 et 6/6).",
        ],
        "conseil": "Évitez les échanges d'urgence à 50 % sauf s'il vous manque 1 ou 2 Visions pour boucler un palier en fin de KvK Jour 5.",
    },
    "governor_charm": {
        "titre": "Governor Charm Power",
        "icone": "💎",
        "url_outil": "/gear/",
        "nom_outil": "Ouvrir l'Atelier Charmes",
        "timing": "KvK Prep Jour 1 · Officer Project",
        "actions": [
            "KvK Jour 1 : Sanctuarisez vos Guides, Plans et Joyaux de Charme (70 pts / point de charme).",
            "Priorisez les charmes d'Infanterie (Santé) et d'Archers (Létalité) selon votre rôle.",
            "Gardez vos 18 charmes au même niveau pour maximiser le rendement par matériau dépensé.",
        ],
        "conseil": "Les Charmes Gouverneur apportent des bonus directs de Létalité et de Santé qui font la différence en rallye et garnison.",
    },
    "master_power": {
        "titre": "Master Power (Experts / Maîtres)",
        "icone": "📜",
        "url_outil": "/masters/",
        "nom_outil": "Ouvrir la Master Academy",
        "timing": "Hors-KvK (Sessions XP) · KvK Prep Jour 5 (Manuscrits)",
        "actions": [
            "Hors-KvK : Lancez vos sessions gratuites d'entraînement XP sur les compétences de vos Maîtres actifs.",
            "KvK Jour 5 : Conservez vos Manuscrits d'Expert et Emblèmes d'Affinité pour valider les paliers de niveau.",
            "Montez en priorité Olander (bonus points KvK + coffre supplémentaire) et Valora (vitesse de recherche).",
        ],
        "conseil": "Olander améliore directement votre rentabilité sur tous les futurs KvK Prep grâce à sa compétence Oration.",
    },
}

DETAILS_OBJECTIFS_PILIERS = {
    k: {
        **v,
        "objectifs_rang_s": v["actions"],
        "timing_evenement": v["timing"],
        "astuce_r4": v["conseil"],
    }
    for k, v in _RAW_DETAILS_PILIERS.items()
}


def extraire_puissances_bilan_ocr(liste_images_bytes: list[bytes]) -> dict:
    """
    Extrait les puissances du joueur ('joueur') et les seuils de référence du serveur ('serveur')
    depuis les captures de l'écran Power.
    """
    valeurs_joueur = {}
    valeurs_serveur = {}

    for img_bytes in liste_images_bytes:
        file_bytes = np.asarray(bytearray(img_bytes), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        if img is None:
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
        texte = pytesseract.image_to_string(gray, config="--oem 3 --psm 6")
        lignes = [l.strip() for l in texte.splitlines() if l.strip()]

        for idx, ligne in enumerate(lignes):
            ligne_low = ligne.lower()

            for cle_bdd, aliases in MOTS_CLES_PILIERS.items():
                if cle_bdd == "hero_power" and "gear" in ligne_low:
                    continue

                if any(alias in ligne_low for alias in aliases):
                    zone_recherche = " ".join(lignes[idx : min(len(lignes), idx + 3)])
                    nombres_bruts = re.findall(r"\d[\d\s,.]{3,12}\d", zone_recherche)
                    grands_nombres = []
                    for nb_brut in nombres_bruts:
                        chiffres = re.sub(r"\D", "", nb_brut)
                        if chiffres and int(chiffres) >= 10_000:
                            grands_nombres.append(int(chiffres))

                    if len(grands_nombres) >= 1:
                        valeurs_joueur[cle_bdd] = grands_nombres[0]
                    if len(grands_nombres) >= 2:
                        valeurs_serveur[cle_bdd] = grands_nombres[1]

    return {"joueur": valeurs_joueur, "serveur": valeurs_serveur}


# ==============================================================================
# RÉFÉRENTIEL OFFICIEL DES 9 PILIERS & SEUILS DE RANGS SERVEUR
# ==============================================================================
SEUILS_PILIERS_SERVEUR = (
    {
        "cle": "batiments",
        "nom": "Bâtiments",
        "icone": "🏛️",
        "seuils": {
            "C": 2_500_000,
            "B": 3_800_000,
            "A": 4_500_000,
            "S": 5_079_408,
            "SS": 6_200_000,
        },
    },
    {
        "cle": "tech",
        "nom": "Recherche",
        "icone": "🔬",
        "seuils": {
            "C": 1_800_000,
            "B": 2_600_000,
            "A": 3_300_000,
            "S": 3_879_251,
            "SS": 4_800_000,
        },
    },
    {
        "cle": "troupes",
        "nom": "Troupes",
        "icone": "⚔️",
        "seuils": {
            "C": 15_000_000,
            "B": 22_000_000,
            "A": 28_000_000,
            "S": 34_487_644,
            "SS": 45_000_000,
        },
    },
    {
        "cle": "heros",
        "nom": "Héros",
        "icone": "👑",
        "seuils": {
            "C": 6_000_000,
            "B": 8_500_000,
            "A": 10_500_000,
            "S": 12_161_306,
            "SS": 15_000_000,
        },
    },
    {
        "cle": "hero_gear",
        "nom": "Équipement de Héros",
        "icone": "🗡️",
        "seuils": {
            "C": 2_000_000,
            "B": 3_100_000,
            "A": 4_000_000,
            "S": 5_060_000,
            "SS": 6_800_000,
        },
    },
    {
        "cle": "gov_gear",
        "nom": "Équipement Gouverneur",
        "icone": "🛡️",
        "seuils": {
            "C": 2_200_000,
            "B": 3_400_000,
            "A": 4_400_000,
            "S": 5_400_000,
            "SS": 7_200_000,
        },
    },
    {
        "cle": "gov_charms",
        "nom": "Charmes Gouverneur",
        "icone": "💎",
        "seuils": {
            "C": 1_500_000,
            "B": 2_400_000,
            "A": 3_200_000,
            "S": 4_100_000,
            "SS": 5_500_000,
        },
    },
    {
        "cle": "pets",
        "nom": "Familiers (Pet Power)",
        "icone": "🐺",
        "seuils": {
            "C": 2_500_000,
            "B": 4_000_000,
            "A": 5_200_000,
            "S": 6_644_160,
            "SS": 8_500_000,
        },
    },
    {
        "cle": "experts",
        "nom": "Experts (Master Power)",
        "icone": "🎓",
        "seuils": {
            "C": 2_800_000,
            "B": 4_200_000,
            "A": 5_800_000,
            "S": 7_500_000,
            "SS": 9_800_000,
        },
    },
)

PILIERS_CONFIG = (
    {
        "cle": "master_power",
        "label": "Master Power (Experts)",
        "jour_optimal": "KvK Prep Jour 5 / Strongest Governor",
        "lien_outil": "/master/",
        "conseil": "Investissez vos Manuscrits et Emblèmes d'Affinité uniquement pendant les jours d'événement.",
    },
    {
        "cle": "pet_power",
        "label": "Pet Power (Familiers)",
        "jour_optimal": "SG Jours 3 & 5 · KvK Prep Jour 5",
        "lien_outil": "/events/kvk/",
        "conseil": "Conservez vos Wild Marks, Potions et Médaillons pour les jours dédiés aux familiers.",
    },
    {
        "cle": "hero_gear_power",
        "label": "Hero Gear Power",
        "jour_optimal": "SG Jour 2 · KvK Prep Jour 4",
        "lien_outil": "/gear/",
        "conseil": "Priorisez les gants/bottes Infanterie et casque/armure Archers (Forgehammers & Mithril).",
    },
    {
        "cle": "building_power",
        "label": "Building Power",
        "jour_optimal": "SG Jour 1 · KvK Prep Jour 1",
        "lien_outil": "/events/kvk/",
        "conseil": "Consommez vos Truegold et accélérateurs de construction le Jour 1.",
    },
    {
        "cle": "hero_power",
        "label": "Hero Power",
        "jour_optimal": "SG Jours 2 & 7 · KvK Prep Jour 2",
        "lien_outil": "/events/kvk/",
        "conseil": "Alignez vos éclats mythiques et tirages de Roulette sur les jours Héros.",
    },
    {
        "cle": "tech_power",
        "label": "Tech Power (Académie)",
        "jour_optimal": "SG Jour 1 · KvK Prep Jour 5",
        "lien_outil": "/events/",
        "conseil": "Gardez les recherches Battle rapides (1–2h) pour marquer des points sans accélérateurs.",
    },
    {
        "cle": "governor_gear",
        "label": "Governor Gear",
        "jour_optimal": "SG Jour 2 · KvK Prep Jour 4",
        "lien_outil": "/gear/",
        "conseil": "Échangez vos badges Championship en priorité contre Gilded Threads et Artisan's Vision.",
    },
    {
        "cle": "governor_charm",
        "label": "Governor Charm",
        "jour_optimal": "SG Jour 2 · KvK Prep Jour 4",
        "lien_outil": "/gear/",
        "conseil": "Très haut rendement de points en KvK Jour 4 (Charm Guides & Charm Designs).",
    },
    {
        "cle": "troop_power",
        "label": "Troop Power",
        "jour_optimal": "SG Jours 4 & 6 · KvK Prep Jour 3",
        "lien_outil": "/events/kvk/",
        "conseil": "Activez le titre Ministre de l'Éducation avant de lancer vos accélérations d'entraînement.",
    },
)


def analyser_piliers_synergie(
    valeurs_joueur: dict[str, int], seuils_serveur: dict[str, int] | None = None
) -> dict:
    """
    Analyse les 9 piliers de puissance à partir des seuils dynamiques de la base (SeuilServeurPilier).
    """
    seuils = seuils_serveur or {}
    en_retard = []
    valides = []
    non_calibres = []
    total_joueur = 0
    total_seuil = 0

    for cfg in PILIERS_CONFIG:
        cle = cfg["cle"]
        val_j = int(valeurs_joueur.get(cle, 0))
        val_s = int(seuils.get(cle, 0))
        total_joueur += val_j

        if val_s <= 0:
            non_calibres.append(
                {
                    **cfg,
                    "actuel": val_j,
                    "seuil_s": 0,
                    "pct": 0.0,
                    "pct_barre": 0,
                    "ecart": 0,
                    "est_rang_s": False,
                    "calibre": False,
                }
            )
            continue

        total_seuil += val_s
        pct = round((val_j / val_s) * 100, 1)
        ecart = val_j - val_s

        fiche = {
            **cfg,
            "actuel": val_j,
            "seuil_s": val_s,
            "pct": pct,
            "pct_barre": min(100, int(pct)),
            "ecart": ecart,
            "est_rang_s": val_j >= val_s,
            "calibre": True,
        }
        if val_j < val_s:
            en_retard.append(fiche)
        else:
            valides.append(fiche)

    en_retard.sort(key=lambda x: x["pct"])
    valides.sort(key=lambda x: x["pct"], reverse=True)

    return {
        "total_joueur": total_joueur,
        "total_seuil": total_seuil,
        "en_retard": en_retard,
        "valides": valides,
        "non_calibres": non_calibres,
        "top_priorite": en_retard if en_retard else None,
    }


def determiner_rang_pilier(valeur: int, seuils: dict[str, int]) -> str:
    if valeur >= seuils["SS"]:
        return "SS"
    if valeur >= seuils["S"]:
        return "S"
    if valeur >= seuils["A"]:
        return "A"
    if valeur >= seuils["B"]:
        return "B"
    return "C"


PILIERS_METADATA = (
    ("batiments", "building_power", "🏰", "Bâtiments"),
    ("tech", "tech_power", "🔬", "Recherche"),
    ("troupes", "troop_power", "⚔️", "Troupes"),
    ("heros", "hero_power", "👑", "Héros"),
    ("hero_gear", "hero_gear_power", "🗡️", "Équipement de Héros"),
    ("gov_gear", "governor_gear", "🛡️", "Équipement Gouverneur"),
    ("gov_charms", "governor_charm", "💎", "Charmes Gouverneur"),
    ("pets", "pet_power", "🐺", "Familiers (Pet Power)"),
    ("experts", "master_power", "📜", "Experts (Master Power)"),
)


def evaluer_9_piliers(
    bilan: dict, seuils_serveur: dict[str, int] | None = None
) -> list[dict]:
    """Formate les 9 cartes de puissance en lisant uniquement les seuils dynamiques de la base."""
    seuils = seuils_serveur or {}
    cartes = []

    for k_bilan, k_seuil, icone, label in PILIERS_METADATA:
        val = int(bilan.get(k_bilan, 0))
        seuil_s = int(seuils.get(k_seuil, 0))

        if seuil_s > 0:
            pct = round((val / seuil_s) * 100, 1)
            pct_barre = min(100, int(pct))
            est_rang_s = val >= seuil_s
        else:
            pct = 0.0
            pct_barre = 0
            est_rang_s = False

        cartes.append(
            {
                "cle": k_seuil,
                "icone": icone,
                "label": label,
                "valeur": val,
                "seuil_s": seuil_s,
                "calibre": seuil_s > 0,
                "pct": pct,
                "pct_barre": pct_barre,
                "est_rang_s": est_rang_s,
            }
        )

    return cartes


def generer_diagnostic_pilier_complet(
    pilier_slug: str, user, inv_map: dict[str, int], base_dir: str
) -> dict:
    """
    Exécute le moteur d'optimisation spécifique au pilier demandé à partir des données
    réelles de l'utilisateur et de son inventaire.
    """
    import os

    from core.hero_engine import simuler_plan_heros
    from core.pet_master_engine import (
        charger_json_safe,
        simuler_plan_pets,
    )
    from core.research_engine import (
        charger_referentiel_recherches,
        simuler_roadmap_recherches,
    )

    etapes = []
    indicateurs = []
    alerte_stock = None

    if pilier_slug == "building_power":
        tg = inv_map.get("Truegold (Or Pur)", 0)
        acc_c = inv_map.get("Accélérateurs Construction (min)", 0)
        indicateurs = [
            {"label": "Truegold en sac", "valeur": f"{tg:,}"},
            {
                "label": "Accél. Construction",
                "valeur": f"{acc_c // 60:,} h ({acc_c // 1440:.1f} j)",
            },
        ]
        for b in user.batiments.all():
            etapes.append(
                {
                    "titre": f"{b.nom} (Niv. {b.niveau_actuel} · TG {b.niveau_truegold})",
                    "detail": f"Objectif conseillé : Niv. {min(30, b.niveau_actuel + 1)}"
                    if b.niveau_actuel < 30
                    else f"Monter palier TG {b.niveau_truegold + 1}",
                    "cout": "Truegold + Accél. Construction",
                    "statut": "✅ Prêt"
                    if (tg >= 100 or b.niveau_actuel < 30)
                    else "⏳ Récolter Truegold",
                }
            )

    elif pilier_slug == "tech_power":
        cfg_tech = user.config_recherche
        acad_obj = user.batiments.filter(nom__icontains="Académie").first()
        niv_acad = acad_obj.niveau_actuel if acad_obj else 25
        ref_tech = charger_referentiel_recherches(
            os.path.join(base_dir, "data", "research.json")
        )
        ratios = {
            "Infanterie": user.ratio_infanterie,
            "Cavalerie": user.ratio_cavalerie,
            "Archers": user.ratio_archers,
        }
        roadmap = simuler_roadmap_recherches(
            ref_tech,
            cfg_tech.niveaux_tech_json or {},
            niveau_academie=niv_acad,
            vitesse_recherche_pct=cfg_tech.vitesse_recherche_pct,
            orientation=cfg_tech.orientation,
            ratios_classes=ratios,
            max_etapes=10,
        )
        acc_r = inv_map.get("Accélérateurs Recherche (min)", 0)
        indicateurs = [
            {
                "label": "Vitesse Recherche",
                "valeur": f"+{cfg_tech.vitesse_recherche_pct}%",
            },
            {"label": "Accél. Recherche en sac", "valeur": f"{acc_r // 60:,} h"},
        ]
        for r in roadmap:
            etapes.append(
                {
                    "titre": f"{r['name_fr']} (Niv. {r['vers_lvl']})",
                    "detail": r.get("buff_txt", ""),
                    "cout": r.get("duree_reelle", "—"),
                    "statut": "🎯 Garder SG/HoG"
                    if r.get("arbre") == "Battle"
                    else "▶️ Lancer",
                }
            )

    elif pilier_slug == "troop_power":
        acc_e = inv_map.get("Accélérateurs Entraînement (min)", 0)
        acc_u = inv_map.get("Accélérateurs Universels (min)", 0)
        tot_a_prom = sum(t.qte_a_promouvoir for t in user.troupes.all())
        indicateurs = [
            {"label": "Troupes à promouvoir (T-1)", "valeur": f"{tot_a_prom:,}"},
            {
                "label": "Accél. Entraînement + Univ.",
                "valeur": f"{(acc_e + acc_u) // 1440:.1f} jours",
            },
        ]
        for t in user.troupes.all():
            min_req = int(t.qte_a_promouvoir * 0.35)
            etapes.append(
                {
                    "titre": f"{t.classe} ({t.tier_actuel} · {t.effectif_total:,} actifs)",
                    "detail": f"À promouvoir : {t.qte_a_promouvoir:,} unités vers {t.tier_actuel}",
                    "cout": f"~{min_req:,} min ({min_req / 1440:.1f} j)",
                    "statut": "✅ Couvert"
                    if (acc_e + acc_u) >= min_req
                    else "⚠️ Manque accél.",
                }
            )

    elif pilier_slug == "hero_power":
        eclats_or = inv_map.get("Éclats Héros Mythique (Or)", 0)
        eclats_vi = inv_map.get("Éclats Héros Épique (Violet)", 0)
        indicateurs = [
            {"label": "Éclats Mythiques (Or)", "valeur": f"{eclats_or:,}"},
            {"label": "Éclats Épiques (Violet)", "valeur": f"{eclats_vi:,}"},
        ]
        heros_actifs = list(user.heros.filter(actif=True).values())
        plan_h = simuler_plan_heros(heros_actifs, eclats_or, eclats_vi)
        for h in plan_h[:10]:
            etapes.append(
                {
                    "titre": f"{h['hero']} (Gen {h['gen']}) : {h['de']:.1f}⭐ ➡️ {h['vers']:.1f}⭐",
                    "detail": h.get("debloque", "Bonus stats"),
                    "cout": f"{h['cout_eclats']} éclats ({h['rarete']})",
                    "statut": "✅ Prêt"
                    if h["faisable"]
                    else f"⏳ Manque {h['manque']}",
                }
            )

    elif pilier_slug == "pet_power":
        food = inv_map.get("Nourriture de Familier (Pet Food)", 0)
        adv_marks = inv_map.get(
            "Marques de Dressage Avancées (Advanced Marks)",
            inv_map.get("Wild Marks", 0),
        )
        manuals = inv_map.get("Manuels de Croissance (Growth Manuals)", 0)
        medallions = inv_map.get("Médaillons de Promotion (Promotion Medallions)", 0)
        stocks_affiches = [
            {"label": "Nourriture en sac (Hors-KvK)", "valeur": food},
            {"label": "Advanced Marks (KvK J3)", "valeur": adv_marks},
            {"label": "Manuels & Médaillons (KvK J3)", "valeur": manuals + medallions},
        ]


    elif pilier_slug == "master_power":
        from core.master_engine import (
            ORDRES_PRIORITE_GUIDE,
            charger_referentiel_masters,
            construire_tableau_bord_masters,
        )

        man = inv_map.get("Manuscrits d'Expert (Manuscripts)", 0)
        emb = inv_map.get("Emblèmes d'Affinité Expert", 0)
        indicateurs = [
            {"label": "Manuscrits en sac", "valeur": f"{man:,}"},
            {"label": "Emblèmes d'Affinité", "valeur": f"{emb:,}"},
        ]

        ref_m = charger_referentiel_masters(
            os.path.join(base_dir, "data", "masters.json")
        )
        # On passe un stock XP élevé car l'EXP s'accumule passivement dans la file (1 XP/sec)
        bilan_m = construire_tableau_bord_masters(
            referentiel=ref_m,
            experts_qs=user.experts.all(),
            stocks={"manuscrits": man, "xp": 999_999_999, "emblemes": emb},
            profil_jeu=next(iter(ORDRES_PRIORITE_GUIDE.keys())),
            respecter_soft_caps=True,
            mode_kvk_strict=False,
        )

        for e in bilan_m["etapes_skills"][:10]:
            etapes.append(
                {
                    "titre": f"{e['nom_expert']} — {e['skill_nom']} (Niv. {e['de']} ➡️ {e['vers']})",
                    "detail": e["effet"] or "Amélioration compétence",
                    "cout": f"{e['manuscrits']:,} Man. ({e['duree_file']})",
                    "statut": "✅ Prêt"
                    if e["faisable"]
                    else f"⏳ Manque {e['manque_m']:,} man.",
                }
            )

    elif pilier_slug in ("hero_gear_power", "governor_gear", "governor_charm"):
        hammers = inv_map.get("Forgehammer (Marteau de Forge)", 0)
        mithril = inv_map.get("Mithril (Ascension Red Gear)", 0)
        satin = inv_map.get("Satin (Matériau Équipement)", 0)
        threads = inv_map.get("Fils Dorés (Gilded Threads)", 0)
        visions = inv_map.get("Visions d'Artisan (Artisan's Vision)", 0)
        c_guides = inv_map.get("Charm Guide (Guide de Charme)", 0)
        c_designs = inv_map.get("Charm Design (Plan de Charme)", 0)

        if pilier_slug == "hero_gear_power":
            indicateurs = [
                {"label": "Forgehammers en sac", "valeur": f"{hammers:,} 🔨"},
                {"label": "Mithril (Red Gear)", "valeur": f"{mithril:,}"},
            ]
            etapes = [
                {
                    "titre": "Priorité 1 : Gants & Bottes Infanterie",
                    "detail": "Stats Défense & PV pour tenir la ligne de front",
                    "cout": "EXP + Forgehammers",
                    "statut": "▶️ Prioritaire",
                },
                {
                    "titre": "Priorité 2 : Casque & Plastron Archers",
                    "detail": "Stats Attaque & Létalité DPS",
                    "cout": "EXP + Forgehammers",
                    "statut": "▶️ Prioritaire",
                },
                {
                    "titre": "Ascension Rouge (+101 à +200)",
                    "detail": "Requiert Mythique Niv. 100 + Mastery 10 + 2 pièces Mythiques",
                    "cout": "Mithril + Pièces Mythiques",
                    "statut": "🎯 KvK Jour 4",
                },
            ]
        elif pilier_slug == "governor_gear":
            indicateurs = [
                {"label": "Satin / Fils Dorés", "valeur": f"{satin:,} / {threads:,}"},
                {"label": "Visions d'Artisan", "valeur": f"{visions:,}"},
            ]
            etapes = [
                {
                    "titre": "Équilibrer les 6 pièces du Gouverneur",
                    "detail": "Activer les bonus de set complets (3 pièces / 6 pièces)",
                    "cout": "Satin + Gilded Threads",
                    "statut": "▶️ En cours",
                },
                {
                    "titre": "Paliers Supérieurs (Mythique+)",
                    "detail": "Acheter Artisan's Vision en boutique Foundry & Événements",
                    "cout": "Artisan's Vision",
                    "statut": "🎯 KvK Jour 4",
                },
            ]
        else:
            indicateurs = [
                {"label": "Charm Guides en sac", "valeur": f"{c_guides:,}"},
                {"label": "Charm Designs en sac", "valeur": f"{c_designs:,}"},
            ]
            etapes = [
                {
                    "titre": "Monter les 18 Charmes par paliers homogènes",
                    "detail": "Priorité Infanterie (Santé) et Archers (Létalité)",
                    "cout": "Charm Guides + Charm Designs",
                    "statut": "🎯 KvK Jour 4",
                },
                {
                    "titre": "Boutique de Chasse & Foundry",
                    "detail": "Cibler en priorité les Charm Designs (goulot classique)",
                    "cout": "Jetons Boutique",
                    "statut": "🛒 À acheter",
                },
            ]

    return {
        "indicateurs": indicateurs,
        "etapes": etapes,
        "alerte_stock": alerte_stock,
    }
