import re
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.db import models

from apps.accounts.models import InventaireItem
from apps.alliance.models import ConfigurationServeur
from core.armament_engine import simuler_competition_armement
from core.brawl_engine import (
    simuler_alliance_brawl,  # <-- Vérifiez le nom de votre fichier dans core/
)
from core.event_shop_engine import MAPPING_ITEMS_INVENTAIRE, simuler_evenement_boutique
from core.gear_engine import (
    simuler_roadmap_charmes,
    simuler_roadmap_gov_gear,
    simuler_roadmap_hero_gear,
)

from core.hero_engine import CATALOGUE_37_HEROS
from core.kvk_engine import JOURS_KVK_PREP, simuler_points_kvk_joueur
from core.mobilisation_engine import (
    INDEX_MISSIONS,
    MAPPING_DEDUCTION_INVENTAIRE,
    extraire_stocks_mobilisation,
    planifier_mobilisation,
)
from core.mystic_divination_engine import analyser_plateau_mystic_divination
from core.synergy_engine import construire_matrice_synergies

from core.governor_duel_engine import generer_composition_governor_duel
from core.hero_engine import evaluer_generation_serveur

from .models import (
    BoutiqueEvenement,
    Evenement,
    EvenementAlliance,
    EvenementBoutiqueModele,
    ModeleEvenement,
    ProgrammationEvenementAlliance,  # <-- À ajouter ici
    ProgressionEvenementJoueur,
    RessourceBoutiqueEvenement,
    SuiviMobilisationAlliance,
)

def _initialiser_boutiques_par_defaut():
    """Crée automatiquement les boutiques standards si aucune n'est encore configurée en base."""
    if BoutiqueEvenement.objects.exists():
        return

    config_defaut = [
        (
            "Boutique d'Alliance",
            "Jetons d'Alliance",
            "🛡️",
            1,
            [
                ("Éclat Héros Mythique (Or)", "hero_shards", 1, 40000, 5, 98, "Priorité #1 chaque semaine"),
                ("Marques de Dressage Avancées", "adv_marks", 1, 8000, 5, 88, "Raffinage Familiers (KvK J3)"),
                ("Téléporteur Avancé (-70 %)", "tp_avance", 1, 24000, 2, 92, "Stock sécurité Bear / Vikings / KvK"),
                ("Accélérateurs 8h (-70 %)", "accel", 480, 12000, 5, 85, "À garder pour les jours KvK"),
            ],
        ),
        (
            "Boutique d'Arène",
            "Jetons d'Arène",
            "⚔️",
            2,
            [
                ("Coffres Équipement Mythique Héros", "mythic_gear", 1, 12000, 1, 100, "Priorité #1 : vos 3 sets principaux"),
                ("Mithril (Ascension Red Gear)", "mithril", 1, 10000, 2, 92, "Paliers Expédition 120/160/200 (KvK J4)"),
                ("Forgehammer (Marteau de Forge)", "hammers", 1, 1500, 10, 82, "Maîtrise Hero Gear (KvK J5)"),
            ],
        ),
        (
            "Boutique Championnat / KvK",
            "Jetons Championnat / KvK",
            "🏅",
            3,
            [
                ("Visions d'Artisan (Artisan's Vision)", "vision", 1, 1500, 10, 95, "Goulot principal Governor Gear (KvK J5)"),
                ("Charm Secret (Joyau de Charme)", "secrets", 1, 3000, 5, 96, "Indispensable Charmes Niv. 12+"),
                ("Fils Dorés (Gilded Threads)", "threads", 100, 500, 20, 84, "Amélioration Governor Gear"),
            ],
        ),
        (
            "Boutique Mystère",
            "Badges Mystère",
            "🔮",
            4,
            [
                ("Visions d'Artisan (-50 %)", "vision", 1, 250, 5, 95, "Uniquement avec étiquette -50 %"),
                ("Charm Design / Guide (-50 %)", "designs", 2, 150, 10, 90, "Uniquement avec étiquette -50 %"),
                ("Nourriture de Familier (-50 %)", "food", 1000, 120, 10, 80, "Uniquement avec étiquette -50 %"),
            ],
        ),
    ]

    for nom_b, monnaie, icone, ordre, items in config_defaut:
        b_obj = BoutiqueEvenement.objects.create(
            nom=nom_b,
            nom_monnaie=monnaie,
            icone_monnaie=icone,
            ordre=ordre,
            actif=True,
        )
        RessourceBoutiqueEvenement.objects.bulk_create(
            [
                RessourceBoutiqueEvenement(
                    boutique=b_obj,
                    ordre=idx + 1,
                    nom_ressource=it[0],
                    cle_deficit=it[1],
                    quantite_par_achat=it[2],
                    cout_monnaie=it[3],
                    limite_achat_max=it[4],
                    score_base=it[5],
                    condition=it[6],
                    disponible=True,
                )
                for idx, it in enumerate(items)
            ]
        )

def _initialiser_champagne_fair():
    """Initialise automatiquement la boutique Champagne Fair (BoutiqueEvenement + Modèle JSON)."""
    boutique_cf, _ = BoutiqueEvenement.objects.get_or_create(
        nom="🥂 Champagne Fair (Foire)",
        defaults={
            "nom_monnaie": "Tickets Champagne Fair",
            "icone_monnaie": "🥂",
            "ordre": 5,
            "actif": True,
        },
    )

    RessourceBoutiqueEvenement.objects.filter(
        boutique=boutique_cf, nom_ressource__icontains="Widget"
    ).update(cle_deficit="widgets")


    if not boutique_cf.ressources.exists():
        articles_cf = [
            (
                "Vision d'Artisan (Artisan's Vision)",
                "vision",
                1,
                150,
                10,
                98,
                "Priorité #1 : Goulot Governor Gear (Garder pour KvK J5)",
            ),
            (
                "Coffre Widget Arme Exclusive",
                "mythic_gear",
                1,
                200,
                10,
                96,
                "Priorité #2 : Armes Exclusives +2/+4/+6 (Garder pour KvK J5)",
            ),
            (
                "Mithril (Ascension Red Gear)",
                "mithril",
                1,
                400,
                5,
                94,
                "Priorité #3 : Paliers Expédition 120/160/200 (Garder pour KvK J4)",
            ),
            (
                "Forgehammer (Marteau de Forge)",
                "hammers",
                1,
                50,
                30,
                88,
                "Maîtrise Hero Gear (Garder pour KvK J5)",
            ),
            (
                "Plan de Charme (Charm Design)",
                "designs",
                2,
                40,
                25,
                86,
                "Charmes Gouverneur (Garder pour KvK J1)",
            ),
            (
                "Marque de Dressage Avancée (Advanced Mark)",
                "adv_marks",
                1,
                80,
                15,
                84,
                "Raffinage Familiers (Garder pour KvK J3)",
            ),
            (
                "Fils Dorés (Gilded Threads) x100",
                "threads",
                100,
                30,
                30,
                75,
                "Uniquement si vous manquez de fils pour l'échange 100%",
            ),
        ]
        RessourceBoutiqueEvenement.objects.bulk_create(
            [
                RessourceBoutiqueEvenement(
                    boutique=boutique_cf,
                    ordre=idx + 1,
                    nom_ressource=it[0],
                    cle_deficit=it[1],
                    quantite_par_achat=it[2],
                    cout_monnaie=it[3],
                    limite_achat_max=it[4],
                    score_base=it[5],
                    condition=it[6],
                    disponible=True,
                )
                for idx, it in enumerate(articles_cf)
            ]
        )

    # 2. Modèle JSON complet pour le simulateur dédié (/events/?event=champagne-fair)
    config_json_cf = {
        "description": "Recyclez vos éclats de héros déjà 5★ et surplus inutiles contre des Tickets Champagne Fair.",
        "action_label": "Points de Recyclage cumulés",
        "commande_label": "Échanges / Lots validés",
        "bons_par_commande": 50,
        "explorationMilestones": [
            {"points": 1000, "reward": {"items": {"artisan_vision": 1, "forgehammer": 3}}},
            {"points": 3000, "reward": {"items": {"artisan_vision": 2, "charm_design": 5}}},
            {"points": 6000, "reward": {"items": {"exclusive_widget": 2, "forgehammer": 5}}},
            {"points": 10000, "reward": {"items": {"mithril": 1, "artisan_vision": 3}}},
            {"points": 15000, "reward": {"items": {"exclusive_widget": 3, "mithril": 1}}},
        ],
        "missions": [
            {"titre": "Recycler des éclats de Héros Mythiques (déjà 5.0★)", "detail": "+100 pts par éclat recyclé (0 impact KvK)"},
            {"titre": "Recycler des éclats de Héros Épiques / Rares (déjà 5.0★)", "detail": "+30 pts (Épique) / +10 pts (Rare) par éclat"},
            {"titre": "Recycler les livres de compétences & manuels en surplus", "detail": "Videz uniquement les stocks de héros maxés"},
        ],
        "packs": [],
    }

    EvenementBoutiqueModele.objects.get_or_create(
        slug="champagne-fair",
        defaults={
            "nom_en": "Champagne Fair",
            "nom_fr": "🥂 Champagne Fair (Foire au Recyclage)",
            "monnaie_boutique_nom": "Tickets Champagne Fair",
            "monnaie_action_nom": "Points de Recyclage",
            "config_json": config_json_cf,
            "actif": False,
        },
    )




def _est_officier(user):
    return (
        user.is_staff
        or user.is_superuser
        or getattr(user, "role_alliance", "R1") in ("R4", "R5")
    )


def _extraire_plan_avancement_joueur(user, inv_dict: dict) -> tuple[dict, dict]:
    besoins = {"hammers": 0, "gov_score": 0, "charm_score": 0, "truegold": 0}
    details = {"hammers": [], "gov_score": [], "charm_score": [], "truegold": []}

    ratios = {
        "Infanterie": getattr(user, "ratio_infanterie", 34),
        "Cavalerie": getattr(user, "ratio_cavalerie", 33),
        "Archers": getattr(user, "ratio_archers", 33),
    }

    if hasattr(user, "hero_gear") and user.hero_gear.exists():
        config_srv = ConfigurationServeur.objects.first()
        age_srv = config_srv.age_serveur_jours if config_srv else 1
        tc_obj = (
            user.batiments.filter(nom__icontains="Centre-Ville").first()
            if hasattr(user, "batiments")
            else None
        )
        tc_niv = tc_obj.niveau_actuel if tc_obj else 30

        roadmap_hero = simuler_roadmap_hero_gear(
            list(user.hero_gear.values()),
            {
                "xp_gear": inv_dict.get("EXP d'Équipement Héros (Points)", 0),
                "hammers": inv_dict.get("Forgehammer (Marteau de Forge)", 0),
                "mythic_gear": inv_dict.get("Coffres Équipement Mythique Héros", 0),
                "mithril": inv_dict.get("Mithril (Ascension Red Gear)", 0),
            },
            ratios,
            {"Défense": 1.3, "Attaque": 1.3, "PV (Santé)": 1.2, "Létalité": 1.2},
            pas_xp=5,
            tc_niveau=tc_niv,
            age_serveur=age_srv,
        )
        for r in roadmap_hero:
            if r.get("faisable") and r.get("hammers_req", 0) > 0:
                besoins["hammers"] += int(r["hammers_req"])
                libelle = (
                    r.get("action")
                    or f"{r.get('classe', '')} {r.get('piece', '')} (Forge {r.get('next_fg', '')})"
                )
                details["hammers"].append(
                    f"🔨 {libelle} (-{r['hammers_req']} marteaux)"
                )

    if (
        hasattr(user, "gov_gear")
        and user.gov_gear.exists()
        and hasattr(user, "quotas_gov_gear")
    ):
        q = user.quotas_gov_gear
        roadmap_gov = simuler_roadmap_gov_gear(
            list(user.gov_gear.values("piece", "classe", "palier_actuel")),
            {
                "satin": inv_dict.get("Satin (Matériau Équipement)", 0),
                "threads": inv_dict.get("Fils Dorés (Gilded Threads)", 0),
                "vision": inv_dict.get("Visions d'Artisan (Artisan's Vision)", 0),
            },
            {
                "q100_sat_vis": q.q100_sat_vis,
                "q100_fil_vis": q.q100_fil_vis,
                "q100_sat_fil": q.q100_sat_fil,
                "q50_sat_vis": q.q50_sat_vis,
                "q50_fil_vis": q.q50_fil_vis,
                "q50_sat_fil": q.q50_sat_fil,
            },
            ratios,
            q.autoriser_echange_100,
            q.autoriser_urgence_50,
        )
        for r in roadmap_gov:
            if r.get("faisable"):
                pts_etape = (
                    r.get("satin_req", 0) * 1
                    + r.get("threads_req", 0) * 70
                    + r.get("vision_req", 0) * 3500
                )
                besoins["gov_score"] += int(pts_etape)
                details["gov_score"].append(
                    f"🛡️ {r.get('action', 'Amélioration Gov Gear')}"
                )

    if hasattr(user, "charmes") and user.charmes.exists():
        roadmap_charmes = simuler_roadmap_charmes(
            list(user.charmes.values("piece", "classe", "slot_num", "niveau")),
            {
                "guides": inv_dict.get("Charm Guide (Guide de Charme)", 0),
                "designs": inv_dict.get("Charm Design (Plan de Charme)", 0),
                "secrets": inv_dict.get("Charm Secret (Joyau de Charme)", 0),
            },
            ratios,
        )
        for r in roadmap_charmes:
            if r.get("faisable"):
                pts_charme = (
                    r.get("guides", 0) * 70
                    + r.get("designs", 0) * 70
                    + r.get("secrets", 0) * 3500
                )
                besoins["charm_score"] += int(pts_charme)
                details["charm_score"].append(
                    f"💎 {r.get('action', 'Amélioration Charme')}"
                )

    if hasattr(user, "batiments"):
        bat_tg = user.batiments.filter(niveau_actuel__gte=30).order_by("nom").first()
        tg_stock = inv_dict.get("Truegold (Or Pur)", 0)
        if bat_tg and tg_stock >= 50:
            besoins["truegold"] = tg_stock
            details["truegold"].append(
                f"🏰 {bat_tg.nom} (Niv. {bat_tg.niveau_actuel} → {bat_tg.niveau_actuel + 1})"
            )

    return besoins, details

def _calculer_plan_troupes_hors_kvk(user, inv_dict: dict) -> dict:
    """
    Calcule la capacité réaliste d'entraînement Tier-1 pendant un événement Hors-KvK
    sans entamer la réserve de speedups requise pour les promotions du Jour 4 KvK.
    """
    from core.troop_engine import (
        PUISSANCE_PAR_UNITE,
        detecter_jours_avant_kvk_j4,
        planifier_entrainement_kvk_j4,
        simuler_multimarches_bear_hunt,
    )

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    decalage_srv = int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0
    info_kvk = detecter_jours_avant_kvk_j4(age_serveur=age_srv, decalage_cycle=decalage_srv)

    troupes_qs = list(user.troupes.all()) if hasattr(user, "troupes") else []
    troupes_prom = sum(int(t.qte_a_promouvoir or 0) for t in troupes_qs)
    effectifs_map = {"Infanterie": 0, "Cavalerie": 0, "Archers": 0}
    tier_cible = "T10"

    for t in troupes_qs:
        cl = str(t.classe or "")
        if "inf" in cl.lower():
            effectifs_map["Infanterie"] += int(t.effectif_total or 0)
        elif "cav" in cl.lower():
            effectifs_map["Cavalerie"] += int(t.effectif_total or 0)
        elif "arc" in cl.lower():
            effectifs_map["Archers"] += int(t.effectif_total or 0)
        if t.tier_actuel in PUISSANCE_PAR_UNITE:
            tier_cible = t.tier_actuel

    cap_marche_estimee = max(sum(effectifs_map.values()) // 3, 100_000)
    bear_sim = simuler_multimarches_bear_hunt(
        nb_marches=6,
        capacite_marche=cap_marche_estimee,
        gen_serveur=3,
        effectifs_casernes=effectifs_map,
    )
    besoin_inf_radiant = int(round(cap_marche_estimee * 3 * 0.516))
    manque_inf_radiant = max(0, besoin_inf_radiant - effectifs_map["Infanterie"])

    return planifier_entrainement_kvk_j4(
        tier_cible=tier_cible,
        bonus_vitesse_base_pct=120.0,
        ministre_education_j4=True,
        total_acc_dispo_min=(
            inv_dict.get("Accélérateurs Entraînement (min)", 0)
            + inv_dict.get("Accélérateurs Universels (min)", 0)
        ),
        jours_avant_kvk_j4=info_kvk["jours"],
        unites_deja_a_promouvoir=troupes_prom,
        manque_bear_unites=bear_sim["manque_arc"] + bear_sim["manque_cav"] + bear_sim["manque_inf"],
        manque_inf_radiant=manque_inf_radiant,
        manque_arc_bear=bear_sim["manque_arc"],
        manque_cav_bear=bear_sim["manque_cav"],
        gain_hebdo_acc_jours=3.5,
    )

def _calculer_paniers_rendement_boutiques(
    user, inv_dict: dict, achats_urgents: list[dict]
) -> list[dict]:
    """
    Calcule le panier d'achat optimal par boutique en allouant le solde réel du joueur
    sur les articles offrant le meilleur rendement (remises, goulots prioritaires, coût/impact).
    """
    cles_urgentes = {item["cle"] for item in achats_urgents}
    raisons_urgentes = {item["cle"]: item["sous_titre"] for item in achats_urgents}

    paniers = []
    boutiques = (
        BoutiqueEvenement.objects.filter(actif=True)
        .prefetch_related("ressources")
        .order_by("ordre", "nom")
    )

    for b in boutiques:
        solde_brut = int(inv_dict.get(b.nom_monnaie, 0))
        if "gemme" in b.nom_monnaie.lower():
            solde_initial = max(0, solde_brut - 162_000)
        else:
            solde_initial = solde_brut
        solde_restant = solde_initial
        offres_evaluees = []  # <-- À remettre ici
        manques_urgents = {item["cle"]: int(item["manque_estime"]) for item in achats_urgents}


        for r in b.ressources.filter(disponible=True):
            prix = max(1, int(r.cout_monnaie))
            cle = _deduire_cle_ressource_boutique(r)
            cond_low = (r.condition or "").lower()
            nom_low = r.nom_ressource.lower()

            est_promo = any(
                tag in cond_low or tag in nom_low
                for tag in ("-87", "-70", "-50", "offre du jour", "quotidienne")
            )
            est_urgent = cle in cles_urgentes
            manque_cle = manques_urgents.get(cle, 0)

            # Indice de rendement personnalisé : tes besoins réels passent en tête !
            rendement_score = (
                int(r.score_base)
                + (55 if est_urgent else 0)
                + (35 if est_promo else 0)
            )

            if est_urgent:
                badge_roi = "🔥 Besoin Roadmap"
            elif est_promo:
                badge_roi = "💎 Promo / Rendement Max"
            elif r.score_base >= 85:
                badge_roi = "⭐ Très Rentable"
            else:
                badge_roi = "👍 Optionnel"

            # Affiche en priorité ton déficit personnel avant la note générique
            raison_affiche = (
                raisons_urgentes[cle]
                if est_urgent
                else (r.condition or "Réserve stratégique KvK")
            )

            offres_evaluees.append(
                {
                    "ressource": r,
                    "cle": cle,
                    "prix": prix,
                    "qte_par_achat": max(1, int(r.quantite_par_achat or 1)),
                    "limite": int(r.limite_achat_max or 0),
                    "manque_cle": manque_cle,
                    "est_urgent": est_urgent,
                    "rendement_score": rendement_score,
                    "badge_roi": badge_roi,
                    "raison": raison_affiche,
                }
            )


        # Tri par meilleur rendement décroissant, puis prix croissant
        offres_evaluees.sort(key=lambda x: (-x["rendement_score"], x["prix"]))

        lignes_panier = []
        cout_panier_total = 0

        for off in offres_evaluees:
            if off["rendement_score"] < 80:
                continue

            max_achetable_solde = solde_restant // off["prix"]
            plafond_quota = off["limite"] if off["limite"] > 0 else 10

            if off["est_urgent"] and off["manque_cle"] > 0:
                lots_necessaires = (
                    off["manque_cle"] + off["qte_par_achat"] - 1
                ) // off["qte_par_achat"]
                qte_achat = min(max_achetable_solde, plafond_quota, lots_necessaires)
            elif off["cle"] in (
                "vision",
                "widgets",
                "mithril",
                "hammers",
                "designs",
                "adv_marks",
                "threads",
            ):
                qte_achat = 0
            else:
                qte_achat = min(max_achetable_solde, plafond_quota)

            cout_ligne = qte_achat * off["prix"]
            solde_restant -= cout_ligne
            cout_panier_total += cout_ligne

            lignes_panier.append(
                {
                    "ressource": off["ressource"],
                    "badge_roi": off["badge_roi"],
                    "prix_unitaire": off["prix"],
                    "qte_recommandee": qte_achat,
                    "cout_total": cout_ligne,
                    "raison": off["raison"],
                    "achetable_maintenant": qte_achat > 0,
                }
            )



        if lignes_panier:
            paniers.append(
                {
                    "boutique": b,
                    "solde_initial": solde_initial,
                    "cout_panier_total": cout_panier_total,
                    "solde_restant": solde_restant,
                    "lignes": lignes_panier,
                }
            )

    return paniers


MAP_CLE_VERS_INVENTAIRE = {
    "mythic_gear": ("Coffres Équipement Mythique Héros", "Équipement"),
    "mithril": ("Mithril (Ascension Red Gear)", "Équipement"),
    "hammers": ("Forgehammer (Marteau de Forge)", "Équipement"),
    "vision": ("Visions d'Artisan (Artisan's Vision)", "Équipement"),
    "threads": ("Fils Dorés (Gilded Threads)", "Équipement"),
    "satin": ("Satin (Matériau Équipement)", "Équipement"),
    "designs": ("Charm Design (Plan de Charme)", "Équipement"),
    "secrets": ("Charm Secret (Joyau de Charme)", "Équipement"),
    "hero_shards": ("Éclats Héros Mythique (Or)", "Héros & Éclats"),
    "truegold": ("Truegold (Or Pur)", "Bâtiments & Truegold"),
    "masters": ("Emblèmes d'Affinité Génériques", "Experts / Maîtres"),
    "food": ("Nourriture de Familier (Pet Food)", "Familiers (Pets)"),
    "adv_marks": ("Marques de Dressage Avancées (Advanced Marks)", "Familiers (Pets)"),
    "tp_avance": ("Téléporteur Avancé", "Tactique & Divers"),
    "accel": ("Accélérateurs Universels (min)", "Accélérateurs"),
}


def _crediter_ressource_inventaire(user, ressource_obj, nb_achats: int):
    """Crédite dans l'Inventaire du joueur la quantité achetée pour une ressource de boutique."""
    if nb_achats <= 0:
        return
    qte_totale = nb_achats * max(1, int(ressource_obj.quantite_par_achat or 1))
    cle = _deduire_cle_ressource_boutique(ressource_obj)

    if cle in MAP_CLE_VERS_INVENTAIRE:
        nom_inv, cat_inv = MAP_CLE_VERS_INVENTAIRE[cle]
    else:
        nom_inv = ressource_obj.nom_ressource.strip()
        cat_inv = "Tactique & Divers"

    inv_item, _ = InventaireItem.objects.get_or_create(
        joueur=user,
        item=nom_inv,
        defaults={"categorie": cat_inv, "stock_actuel": 0},
    )
    inv_item.stock_actuel += qte_totale
    inv_item.save(update_fields=["stock_actuel"])


@login_required
def alliance_brawl_planner(request):
    inv_dict = {
        it.item: it.stock_actuel
        for it in InventaireItem.objects.filter(joueur=request.user)
    }
    plan_trp_off = _calculer_plan_troupes_hors_kvk(request.user, inv_map)
    heures_surplus_off = int(round(plan_trp_off["excedent_promo_jours"] * 24))
    
    # Hors-KvK : 0 promotion (gardées pour KvK J4) + uniquement les heures d'accélérateurs en surplus
    stocks_brawl = {
        "troops_t10_h": heures_surplus_off,
        "troop_promotion": 0,  # Les promotions sont strictement réservées au KvK Jour 4
        "speedup_general": 0,
        "troop_healing": inv_dict.get("Blessés en Infirmerie", 0),
        "rally_participation": inv_dict.get("Participations Rallyes Prévues", 0),
    }

    objectif_cible = 250_000
    if request.method == "POST":
        try:
            objectif_cible = int(request.POST.get("objectif_4_coffres", 250_000))
        except ValueError:
            objectif_cible = 250_000
        for k in stocks_brawl:
            val_str = request.POST.get(f"qte_{k}")
            if val_str is not None:
                try:
                    stocks_brawl[k] = max(0, int(val_str))
                except ValueError:
                    pass
        messages.success(request, "✅ Simulation Alliance Brawl mise à jour avec succès !")

    simulation = simuler_alliance_brawl(stocks_brawl, objectif_custom=objectif_cible)
    # Enrichit le conseil Alliance Brawl avec la répartition exacte par classe
    if plan_trp_off["peut_depenser_ailleurs"] and plan_trp_off["troupes_t_moins_1_event_hors_kvk"] > 0:
        rep_off = (
            f"{plan_trp_off['alloc_event_inf']:,} Inf · "
            f"{plan_trp_off['alloc_event_cav']:,} Cav · "
            f"{plan_trp_off['alloc_event_arc']:,} Arc"
        )
        actions_par_slug["troops_t10_h"].append(
            {
                "titre": (
                    f"🪖 Surplus autorisé ({plan_trp_off['excedent_promo_jours']} j.) : entraîner "
                    f"+{plan_trp_off['troupes_t_moins_1_event_hors_kvk']:,} {plan_trp_off['tier_hors_kvk']} ({rep_off})"
                ),
                "cout": f"+{heures_surplus_off * 1050:,} pts (Réserve KvK J4 protégée)",
                "url": "/troupes/",
            }
        )
    else:
        actions_par_slug["troops_t10_h"].append(
            {
                "titre": f"🔒 Aucun surplus — Garder 100% des speedups pour les promotions KvK J4 ({plan_trp_off['tier_hors_kvk']} ➡️ {plan_trp_off['tier_cible']})",
                "cout": f"Réserve requise : {plan_trp_off['speedups_reserves_promo_jours']} j.",
                "url": "/troupes/",
            }
        )

    return render(
        request,
        "events/alliance_brawl.html",
        {
            "simulation": simulation,
            "plan_trp": plan_trp,
        },
    )


def _construire_donnees_hub_events(user, inv_dict: dict, selected_idx: int = 0) -> dict:
    """
    Synchronise le Hub Événements avec les événements programmés par les R4/R5
    et génère le récapitulatif détaillé de la journée cliquée (selected_idx : 0 à 3).
    """
    from datetime import timedelta

    from django.apps import apps
    from django.utils import timezone

    from core.kvk_engine import simuler_points_kvk_joueur
    from core.officer_project_engine import simuler_officer_project
    from core.supercycle_engine import evaluer_jour_supercycle

    now_utc = timezone.now()
    today_date = now_utc.date()
    config_srv = ConfigurationServeur.objects.first()
    decalage_cycle = (
        int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0
    )
    kingdom_num = (
        f"#{config_srv.kingdom_id}"
        if config_srv and getattr(config_srv, "kingdom_id", None)
        else "#2236"
    )

    jours_semaine_fr = [
        "Lundi",
        "Mardi",
        "Mercredi",
        "Jeudi",
        "Vendredi",
        "Samedi",
        "Dimanche",
    ]
    mois_fr = [
        "",
        "Jan",
        "Fév",
        "Mar",
        "Avr",
        "Mai",
        "Juin",
        "Juil",
        "Août",
        "Sep",
        "Oct",
        "Nov",
        "Déc",
    ]

    # 1. Lecture unifiée de tous les événements programmés
    ProgModel = None
    for app_label in ("events", "alliance", "accounts"):
        try:
            ProgModel = apps.get_model(app_label, "ProgrammationEvenementAlliance")
            break
        except LookupError:
            continue

        # 1. Lecture unifiée et dédoublonnée des événements programmés
    events_programmes = []
    vus_ids = set()
    fin_fenetre = now_utc + timedelta(days=5)
    debut_fenetre = now_utc.replace(hour=0, minute=0, second=0, microsecond=0)

    for model_cls in (ProgrammationEvenementAlliance, EvenementAlliance, Evenement):
        if model_cls is None:
            continue
        try:
            for ev in model_cls.objects.all():
                cle_unique = f"{model_cls.__name__}_{ev.id}"
                if cle_unique in vus_ids:
                    continue
                vus_ids.add(cle_unique)

                d_deb = getattr(ev, "date_debut", None) or getattr(ev, "date_heure_utc", None)
                if not d_deb:
                    continue
                d_deb_d = d_deb.date() if hasattr(d_deb, "date") else d_deb

                d_fin = getattr(ev, "date_fin", None)
                if d_fin is not None:
                    # Si date_fin est à 00:00:00 pile (ex: 12/12 + 2j = 14/12 00:00),
                    # le dernier jour actif est la veille (13/12) !
                    if hasattr(d_fin, "hour") and d_fin.hour == 0 and d_fin.minute == 0 and d_fin.date() > d_deb_d:
                        d_fin_d = d_fin.date() - timedelta(days=1)
                    else:
                        d_fin_d = d_fin.date() if hasattr(d_fin, "date") else d_fin
                else:
                    duree_j = max(1, int(getattr(ev, "duree_jours", 1) or 1))
                    d_fin_d = d_deb_d + timedelta(days=duree_j - 1)

                if d_fin_d >= debut_fenetre.date() and d_deb_d <= fin_fenetre.date():
                    events_programmes.append((d_deb_d, d_fin_d, ev))
        except Exception:
            continue


    kvk_jours_meta = {
        1: (
            "gold",
            "KvK Prep · J1",
            "Construction & Truegold",
            "Bâtissez vos paliers Truegold et Charmes.",
            "30 pts/min",
        ),
        2: (
            "violet",
            "KvK Prep · J2",
            "Héros, Roue & Maîtres",
            "Hero Roulette, Éclats, Master Academy & Recherche.",
            "8 000 pts/spin",
        ),
        3: (
            "blue",
            "KvK Prep · J3",
            "Familiers (Pets)",
            "Raffinez vos Familiers Gen 3+ avec vos Taming Marks.",
            "15 000 pts/Mark",
        ),
        4: (
            "red",
            "KvK Prep · J4",
            "Troupes & Mithril",
            "Promotions T9→T10 (+50% Ministre) et Mithril.",
            "40 000 pts/Mithril",
        ),
        5: (
            "gold",
            "KvK Prep · J5",
            "Sprint Final & Gov Gear",
            "Governor Gear (36 pts/pt), Widgets & Hammers.",
            "Jour unique Gov",
        ),
    }

    upcoming_days = []
    jours_struct = []

    for idx in range(4):
        day_date = today_date + timedelta(days=idx)
        events_du_jour = []
        titres_deja_ajoutes = set()
        a_kvk_programme = False

        for d_deb, d_fin, ev in events_programmes:
            if d_deb <= day_date <= d_fin:
                raw_type = str(getattr(ev, "type_event", "") or "")
                raw_titre = str(
                    getattr(ev, "titre_personnalise", "")
                    or getattr(ev, "titre", "")
                    or getattr(ev, "nom", "")
                    or ""
                ).strip()
                texte_ev = f"{raw_type} {raw_titre}".lower()
                cle_dedoublon = (raw_titre or raw_type).lower()
                if cle_dedoublon in titres_deja_ajoutes:
                    continue
                titres_deja_ajoutes.add(cle_dedoublon)
                ...


                if "kvk" in texte_ev or "prep" in texte_ev or "préparation" in texte_ev:
                    a_kvk_programme = True
                    num_j_kvk = max(1, min(5, (day_date - d_deb).days + 1))
                    cat_cls, cat_lbl, titre, desc, bonus = kvk_jours_meta[num_j_kvk]
                    events_du_jour.append(
                        {
                            "type": "kvk",
                            "num_j_kvk": num_j_kvk,
                            "color_class": cat_cls,
                            "category": cat_lbl,
                            "title": titre,
                            "description": desc,
                            "bonus": bonus,
                            "raw_obj": ev,
                        }
                    )
                else:
                    titre = raw_titre or (
                        ev.get_type_event_display()
                        if hasattr(ev, "get_type_event_display")
                        else raw_type or "Événement d'Alliance"
                    )
                    if "officer" in texte_ev:
                        cat_cls, cat_lbl, desc, bonus = (
                            "violet",
                            "Officer Project",
                            "Combinez vos objectifs avec l'événement principal.",
                            "Double Points",
                        )
                    elif "bear" in texte_ev or "ours" in texte_ev:
                        cat_cls, cat_lbl, desc, bonus = (
                            "red",
                            "Bear Trap",
                            "Préparez vos Joiners (Chenko/Amane/Yeonwoo).",
                            "Rallyes Bear",
                        )
                    elif "roulette" in texte_ev or "wheel" in texte_ev:
                        cat_cls, cat_lbl, desc, bonus = (
                            "violet",
                            "Hero Roulette",
                            "Tirez par packs ×10 (13 500 gemmes).",
                            "Paliers 35/70/120",
                        )
                    elif "champagne" in texte_ev or "fair" in texte_ev:
                        cat_cls, cat_lbl, desc, bonus = (
                            "gold",
                            "Champagne Fair",
                            "Recyclez uniquement vos éclats de héros déjà 5★ et achetez Visions / Widgets.",
                            "Recyclage Surplus",
                        )

                    else:
                        cat_cls, cat_lbl, desc, bonus = (
                            "blue",
                            "Événement R4/R5",
                            "Consultez les consignes de l'alliance.",
                            "Programmé",
                        )

                    events_du_jour.append(
                        {
                            "type": "autre",
                            "color_class": cat_cls,
                            "category": cat_lbl,
                            "title": titre,
                            "description": desc,
                            "bonus": bonus,
                            "raw_obj": ev,
                        }
                    )

                # Projection automatique KvK Prep uniquement si AUCUN événement R4/R5 n'est programmé ce jour-là
                # Projection automatique KvK Prep (Lundi -> Vendredi) même si Officer Project est aussi actif
                # Projection automatique du Supercycle 28 jours (Semaines 1 à 4)
                # Projection automatique du Supercycle 28 jours (Semaines 1 à 4)
        sc_info = evaluer_jour_supercycle(day_date, decalage_jours=decalage_cycle)
        deja_meme_type = any(
            sc_info["semaine_code"].lower() in f"{e['category']} {e['title']}".lower()
            for e in events_du_jour
        )
        if not a_kvk_programme and sc_info["est_kvk_prep"]:
            events_du_jour.insert(
                0,
                {
                    "type": "kvk",
                    "num_j_kvk": sc_info["num_j_kvk"],
                    "color_class": sc_info["color_class"],
                    "category": sc_info["category"],
                    "title": sc_info["title"],
                    "description": sc_info["description"],
                    "bonus": sc_info["bonus"],
                    "raw_obj": None,
                },
            )
        elif not deja_meme_type and sc_info.get("semaine_code") != "LIBRE":
            events_du_jour.insert(
                0,
                {
                    "type": "supercycle",
                    "sc_info": sc_info,
                    "color_class": sc_info["color_class"],
                    "category": sc_info["category"],
                    "title": sc_info["title"],
                    "description": sc_info["description"],
                    "bonus": sc_info["bonus"],
                    "raw_obj": None,
                },
            )

        jours_struct.append(
            {
                "idx": idx,
                "date": day_date,
                "date_label": f"{jours_semaine_fr[day_date.weekday()]} {day_date.day} {mois_fr[day_date.month]}",
                "events": events_du_jour,
            }
        )

        if events_du_jour:
            principal = next(iter(events_du_jour))
            secondaires = events_du_jour[1:]
            cat_carte = (
                f"{principal['category']} · Synergie ({len(events_du_jour)})"
                if secondaires
                else principal["category"]
            )
            desc_carte = (
                f"Double événement : {principal['title']} + {', '.join(s['title'] for s in secondaires)}."
                if secondaires
                else principal["description"]
            )
            upcoming_days.append(
                {
                    "idx": idx,
                    "is_today": idx == 0,
                    "is_selected": idx == selected_idx,
                    "day": day_date.day,
                    "weekday": "Aujourd'hui"
                    if idx == 0
                    else jours_semaine_fr[day_date.weekday()],
                    "month": mois_fr[day_date.month],
                    "category": cat_carte,
                    "color_class": principal["color_class"],
                    "title": principal["title"],
                    "secondaires": [s["title"] for s in secondaires],
                    "description": desc_carte,
                    "start_time": "En cours" if idx == 0 else "00:00 UTC",
                    "bonus": "Synergie ×2" if secondaires else principal["bonus"],
                }
            )
        else:
            upcoming_days.append(
                {
                    "idx": idx,
                    "is_today": idx == 0,
                    "is_selected": idx == selected_idx,
                    "day": day_date.day,
                    "weekday": "Aujourd'hui"
                    if idx == 0
                    else jours_semaine_fr[day_date.weekday()],
                    "month": mois_fr[day_date.month],
                    "category": "Épargne",
                    "color_class": "blue",
                    "title": "Aucun événement programmé",
                    "secondaires": [],
                    "description": "Conservez vos ressources, accélérateurs et éclats en attente du prochain événement.",
                    "start_time": "Journée libre",
                    "bonus": "Stockage",
                }
            )

    # 2. Récapitulatif détaillé de la journée sélectionnée (selected_idx)
    jour_sel = jours_struct[selected_idx]
    evs_sel = jour_sel["events"]

    kvk_ev_sel = next((e for e in evs_sel if e["type"] == "kvk"), None)
    officer_ev_sel = next(
        (
            e
            for e in evs_sel
            if "officer" in e["title"].lower() or "officer" in e["category"].lower()
        ),
        None,
    )
    sog_ev_sel = next(
        (
            e
            for e in evs_sel
            if any(
                m in f"{e['title']} {e['category']}".lower()
                for m in ("strongest governor", "strongest gov", "gouverneur", "sog")
            )
        ),
        None,
    )
    num_j_sog = jour_sel["date"].weekday() + 1  # 1 = Lundi ... 7 = Dimanche
    autre_ev_sel = next((e for e in evs_sel if e["type"] == "autre"), None)

    stocks_kvk = {
        "truegold": inv_dict.get("Truegold (Or Pur)", 0),
        "tempered_tg": inv_dict.get("Tempered Truegold (TTG)", 0),
        "speedup_construction_1h": inv_dict.get("Accélérateurs Construction (min)", 0)
        // 60,
        "speedup_general_1h": inv_dict.get("Accélérateurs Universels (min)", 0) // 60,
        "charm_design": inv_dict.get("Charm Design (Plan de Charme)", 0),
        "charm_guide": inv_dict.get("Charm Guide (Guide de Charme)", 0),
        "roulette_spin": inv_dict.get("Gemmes (Hero Roulette - 1500/tirage)", 0)
        // 1500,
        "mythic_hero_shard": inv_dict.get("Éclats Héros Mythique (Or)", 0),
        "epic_hero_shard": inv_dict.get("Éclats Héros Épique (Violet)", 0),
        "speedup_research_1h": inv_dict.get("Accélérateurs Recherche (min)", 0) // 60,
        "adv_taming_mark": inv_dict.get(
            "Marques de Dressage Avancées (Advanced Marks)", 0
        ),
        "common_taming_mark": inv_dict.get(
            "Marques de Dressage Communes (Common Marks)", 0
        ),
        "speedup_training_1h": inv_dict.get("Accélérateurs Entraînement (min)", 0)
        // 60,
        "mithril": inv_dict.get("Mithril (Ascension Red Gear)", 0),
        "artisan_vision": inv_dict.get("Visions d'Artisan (Artisan's Vision)", 0),
        "gilded_threads": inv_dict.get("Fils Dorés (Gilded Threads)", 0),
        "forgehammer": inv_dict.get("Forgehammer (Marteau de Forge)", 0),
    }

    instructions = []
    if kvk_ev_sel is not None:
        num_j = kvk_ev_sel["num_j_kvk"]
        sim_kvk = simuler_points_kvk_joueur(stocks_kvk)
        j_info = sim_kvk["jours"][num_j - 1]
        pts_actuels = j_info["total_jour"]
        pts_goal = j_info["objectif_points"]
        c1, c2, c3 = j_info["coffres_standards"]

        titre_panneau = f"{jour_sel['date_label']} · {j_info['nom']}"
        if officer_ev_sel:
            titre_panneau += " + Officer Project"

        current_event = {
            "actif": True,
            "is_future": selected_idx > 0,
            "kicker": "Récapitulatif de la journée sélectionnée"
            if selected_idx > 0
            else "Événement en cours",
            "title": titre_panneau,
            "points": pts_actuels,
            "points_goal": pts_goal,
            "pct_fill": min(100, int((pts_actuels / max(1, pts_goal)) * 100)),
            "paliers": [
                {
                    "pct_pos": int((c1 / pts_goal) * 100),
                    "label": f"{c1 // 1000} k",
                    "reached": pts_actuels >= c1,
                },
                {
                    "pct_pos": int((c2 / pts_goal) * 100),
                    "label": f"{c2 // 1000} k",
                    "reached": pts_actuels >= c2,
                },
                {
                    "pct_pos": 100,
                    "label": f"{c3 // 1000} k",
                    "reached": pts_actuels >= c3,
                },
            ],
        }

        # Récupération des actions concrètes calculées pour ce jour KvK
        ameliorations_jour = _generer_ameliorations_kvk_par_jour(user, inv_dict).get(
            num_j, []
        )

        for act in j_info["actions_cles"]:
            act_low = act.lower()
            if "roulette" in act_low or "éclat" in act_low or "héros" in act_low:
                actions_liees = [
                    am
                    for am in ameliorations_jour
                    if any(ic in am["titre"] for ic in ("🎡", "👑"))
                ]
            elif "master" in act_low:
                actions_liees = [am for am in ameliorations_jour if "🎓" in am["titre"]]
            elif "recherche" in act_low or "académie" in act_low:
                actions_liees = [
                    am
                    for am in ameliorations_jour
                    if any(ic in am["titre"] for ic in ("🔬", "⚡"))
                ]
            elif any(
                k in act_low
                for k in (
                    "truegold",
                    "construction",
                    "bâtiment",
                    "troupe",
                    "promouvoir",
                    "familier",
                    "mark",
                )
            ):
                actions_liees = [
                    am
                    for am in ameliorations_jour
                    if not any(
                        ic in am["titre"] for ic in ("💎", "🎓", "🔬", "🎡", "👑")
                    )
                ]
            elif "charme" in act_low or "gov" in act_low:
                actions_liees = [
                    am
                    for am in ameliorations_jour
                    if any(
                        w in am["titre"].lower() for w in ("charme", "gov", "hero gear")
                    )
                ]
            else:
                actions_liees = []

            instructions.append(
                {
                    "title": act,
                    "description": j_info["conseil_r4"],
                    "synergy_class": "violet" if num_j in (2, 3) else "red",
                    "synergy_label": f"KvK Prep · Jour {num_j}",
                    "points": "KvK Prep",
                    "sub_actions": actions_liees,
                }
            )

        if officer_ev_sel:
            off_type = 2 if jour_sel["date"].weekday() in (6, 0, 1) else 1
            toutes_ameliorations = _generer_ameliorations_kvk_par_jour(user, inv_dict)

            if num_j == 2 and off_type == 2:
                instructions.insert(
                    0,
                    {
                        "title": "🔥 Double Gain (KvK J2 + Officer Project Type 2) · Ascension de Héros",
                        "description": "Vos éclats rapportent dans les 2 événements aujourd'hui (3 040 pts Or · 1 220 pts Épique).",
                        "synergy_class": "violet",
                        "synergy_label": "Synergie Parfaite · J2 + Officer",
                        "points": f"+{(stocks_kvk['mythic_hero_shard'] * 3040) + (stocks_kvk['epic_hero_shard'] * 1220):,}",
                        "sub_actions": [
                            am
                            for am in toutes_ameliorations.get(2, [])
                            if "👑" in am["titre"]
                        ],
                    },
                )
            elif num_j == 1 and off_type == 2:
                raw_off = officer_ev_sel.get("raw_obj")
                d_fin_off = getattr(raw_off, "date_fin", None)
                finit_ce_soir = (
                    d_fin_off is not None
                    and (d_fin_off.date() if hasattr(d_fin_off, "date") else d_fin_off)
                    <= jour_sel["date"]
                )

                if finit_ce_soir:
                    instructions.append(
                        {
                            "title": "⏰ Dernier jour Officer Project Type 2 (finit ce soir 00:00 UTC) · Héros & Gov Gear",
                            "description": "Ne sera plus actif demain : utilisez uniquement le strict nécessaire pour sécuriser vos coffres Forgehammers/Charm Designs, et gardez le surplus d'éclats pour KvK J2 demain.",
                            "synergy_class": "violet",
                            "synergy_label": "Fin ce soir · Dépense ciblée",
                            "points": f"+{(stocks_kvk['mythic_hero_shard'] * 3040) + (stocks_kvk['epic_hero_shard'] * 1220):,}",
                            "sub_actions": [
                                am
                                for am in (
                                    toutes_ameliorations.get(2, [])
                                    + toutes_ameliorations.get(5, [])
                                )
                                if any(ic in am["titre"] for ic in ("👑", "🛡️", "🗡️"))
                            ][:5],
                        }
                    )
                else:
                    instructions.append(
                        {
                            "title": "⏳ Officer Project Type 2 actif : gardez vos Éclats de Héros pour demain (KvK J2)",
                            "description": "En attendant demain 00:00 UTC, vos éclats marqueront à la fois pour KvK Jour 2 et Officer Project.",
                            "synergy_class": "violet",
                            "synergy_label": "Reporté à Demain (J2)",
                            "points": "Attendre J2",
                            "sub_actions": [],
                        }
                    )

            elif num_j == 1 and off_type == 1:
                instructions.insert(
                    0,
                    {
                        "title": "🔥 Double Gain (KvK J1 + Officer Project Type 1) · Governor Charms",
                        "description": "Vos améliorations de Charmes scorent dans les 2 événements (70 pts/pt de score).",
                        "synergy_class": "violet",
                        "synergy_label": "Synergie Parfaite · J1 + Officer",
                        "points": f"+{(stocks_kvk['charm_design'] + stocks_kvk['charm_guide']) * 4900:,}",
                        "sub_actions": [
                            am
                            for am in toutes_ameliorations.get(1, [])
                            if "💎" in am["titre"]
                        ],
                    },
                )
            elif num_j == 4 and off_type == 1:
                instructions.insert(
                    0,
                    {
                        "title": "🔥 Double Gain (KvK J4 + Officer Project Type 1) · Troupes & Mithril",
                        "description": "Vos promotions de troupes et votre Mithril scorent dans les 2 événements aujourd'hui.",
                        "synergy_class": "red",
                        "synergy_label": "Synergie Parfaite · J4 + Officer",
                        "points": f"+{(stocks_kvk['speedup_training_1h'] * 1050) + (stocks_kvk['mithril'] * 60000):,}",
                        "sub_actions": [
                            am
                            for am in toutes_ameliorations.get(4, [])
                            if any(ic in am["titre"] for ic in ("⚔️", "🪖", "✨"))
                        ],
                    },
                )
            elif num_j == 5:
                mots_j5 = ("🗡️", "🛡️") if off_type == 2 else ("🗡️",)
                instructions.insert(
                    0,
                    {
                        "title": f"🔥 Double Gain (KvK J5 + Officer Project Type {off_type}) · Équipements",
                        "description": "Vos Forgehammers et Widgets scorent dans les 2 événements aujourd'hui.",
                        "synergy_class": "violet",
                        "synergy_label": "Synergie Parfaite · J5 + Officer",
                        "points": f"+{stocks_kvk['forgehammer'] * 6000:,}",
                        "sub_actions": [
                            am
                            for am in toutes_ameliorations.get(5, [])
                            if any(ic in am["titre"] for ic in mots_j5)
                        ],
                    },
                )

    elif officer_ev_sel is not None or sog_ev_sel is not None:
        off_type = 2 if jour_sel["date"].weekday() in (6, 0, 1) else 1
        toutes_ameliorations = _generer_ameliorations_kvk_par_jour(user, inv_dict)

        sim_off = (
            simuler_officer_project(
                {
                    "mithril": stocks_kvk["mithril"],
                    "widget": inv_dict.get("Coffres Équipement Mythique Héros", 0),
                    "forgehammer": stocks_kvk["forgehammer"],
                    "charm_score": stocks_kvk["charm_design"] + stocks_kvk["charm_guide"],
                    "troops_t10_h": stocks_kvk["speedup_training_1h"],
                    "mythic_shard": stocks_kvk["mythic_hero_shard"],
                    "epic_shard": stocks_kvk["epic_hero_shard"],
                    "gov_gear_score": stocks_kvk["artisan_vision"]
                    + (stocks_kvk["gilded_threads"] // 10),
                },
                type_event=off_type,
            )
            if officer_ev_sel is not None
            else None
        )

        # Titre et barre de progression combinés
        if sog_ev_sel and sim_off:
            titre_combine = f"{jour_sel['date_label']} · Strongest Governor (J{num_j_sog}) + {sim_off['nom']}"
            kicker_txt = "Synergie Multi-Événements"
            pts_actuels = sim_off["total_points"]
            pts_goal = sim_off["objectif_4_coffres"]
            pct_fill = sim_off["pct_barre"]
        elif sog_ev_sel:
            from core.sog_engine import JOURS_SOG_7
            meta_sog = JOURS_SOG_7[num_j_sog - 1]
            titre_combine = f"{jour_sel['date_label']} · Strongest Governor — {meta_sog['nom']}"
            kicker_txt = "Strongest Governor (7 Jours)"
            pts_actuels = 0
            pts_goal = meta_sog["paliers"][1]["seuil"]
            pct_fill = 0
        else:
            titre_combine = f"{jour_sel['date_label']} · {sim_off['nom']}"
            kicker_txt = "Événement en cours"
            pts_actuels = sim_off["total_points"]
            pts_goal = sim_off["objectif_4_coffres"]
            pct_fill = sim_off["pct_barre"]

        current_event = {
            "actif": True,
            "is_future": selected_idx > 0,
            "kicker": kicker_txt,
            "title": titre_combine,
            "points": pts_actuels,
            "points_goal": pts_goal,
            "pct_fill": pct_fill,
            "paliers": [
                {"pct_pos": 20, "label": "Coffre 1", "reached": pts_actuels >= int(pts_goal * 0.2)},
                {"pct_pos": 45, "label": "Coffre 2", "reached": pts_actuels >= int(pts_goal * 0.45)},
                {"pct_pos": 75, "label": "Coffre 3", "reached": pts_actuels >= int(pts_goal * 0.75)},
                {"pct_pos": 100, "label": f"{pts_goal // 1000} k", "reached": pts_actuels >= pts_goal},
            ],
        }

        instructions = []
        tot_speedups_min = (
            inv_dict.get("Accélérateurs Construction (min)", 0)
            + inv_dict.get("Accélérateurs Recherche (min)", 0)
            + inv_dict.get("Accélérateurs Entraînement (min)", 0)
            + inv_dict.get("Accélérateurs Universels (min)", 0)
        )

        # =====================================================================
        # A. OBJECTIFS STRONGEST GOVERNOR SELON LE JOUR (1 À 7)
        # =====================================================================
        if sog_ev_sel and num_j_sog == 1:
            instructions.extend([
                {
                    "title": "🏰 Strongest Governor J1 · Truegold (2 000 pts/u) & Speedups (30 pts/min)",
                    "description": "Truegold & Speedups Construction / Recherche / Troupes / Master Skills (30 pts/min). Garde-fou : utilisez uniquement votre budget libre avant KvK.",
                    "synergy_class": "blue",
                    "synergy_label": "Strongest Governor · Stage 1",
                    "points": f"+{(stocks_kvk['truegold'] * 2000) + (tot_speedups_min * 30):,}",
                    "sub_actions": [
                        am for am in toutes_ameliorations.get(1, [])
                        if any(ic in am["titre"] for ic in ("🏰", "⚡"))
                    ],
                },
                {
                    "title": "💎 Strongest Governor J1 · Governor Charms (70 pts par point de score)",
                    "description": "Même barème que KvK J1 (70 pts/pt). Ne dépensez que l'excédent au-dessus de votre réserve KvK.",
                    "synergy_class": "violet",
                    "synergy_label": "Strongest Governor · Stage 1",
                    "points": f"+{(stocks_kvk['charm_design'] + stocks_kvk['charm_guide']) * 4900:,}",
                    "sub_actions": [
                        am for am in toutes_ameliorations.get(1, []) if "💎" in am["titre"]
                    ],
                },
            ])


        elif sog_ev_sel and num_j_sog == 2:
            double_off2 = officer_ev_sel is not None and off_type == 2
            instructions.extend([
                {
                    "title": "👑 Stage 2 · Ascension de Héros (3 040 pts Mythique · 1 220 pts Épique · 350 pts Rare)",
                    "description": (
                        "🔥 DOUBLE GAIN avec Officer Project Type 2 : vos éclats scorent dans les 2 événements en même temps !"
                        if double_off2 else "Priorisez vos héros titulaires sous 4⭐ et vos tirages Hero Roulette (8 000 pts/tirage)."
                    ),
                    "synergy_class": "gold" if double_off2 else "violet",
                    "synergy_label": "✨ DOUBLE GAIN (SoG J2 + Officer T2)" if double_off2 else "Strongest Governor · Stage 2",
                    "points": f"+{(stocks_kvk['mythic_hero_shard'] * 3040) + (stocks_kvk['epic_hero_shard'] * 1220):,}",
                    "sub_actions": [
                        am for am in toutes_ameliorations.get(2, []) if "👑" in am["titre"]
                    ],
                },
                {
                    "title": "🗡️ Stage 2 · Hero Gear (4 000 pts/Hammer · 8 000 pts/Widget · 40 000 pts/Mithril)",
                    "description": (
                        "🔥 DOUBLE GAIN avec Officer Project Type 2 (qui ajoute +6 000 pts/Hammer et +12 000 pts/Widget) !"
                        if double_off2 else "Montez la maîtrise de vos pièces principales (Gants/Ceinture Inf, Lunettes/Bottes Arc)."
                    ),
                    "synergy_class": "gold" if double_off2 else "red",
                    "synergy_label": "✨ DOUBLE GAIN (SoG J2 + Officer T2)" if double_off2 else "Strongest Governor · Stage 2",
                    "points": f"+{stocks_kvk['forgehammer'] * 4000:,}",
                    "sub_actions": [
                        am for am in toutes_ameliorations.get(5, []) if "🗡️" in am["titre"]
                    ],
                },
            ])

        elif sog_ev_sel and num_j_sog == 3:
            instructions.extend([
                {
                    "title": "🐺 Stage 3 · Familiers (50 pts/pt · 15 000 pts/Adv Mark · 1 150 pts/Common Mark)",
                    "description": "Dépensez votre Pet Food (0 pt KvK) et vos Common Marks. Gardez vos Advanced Marks pour KvK J3.",
                    "synergy_class": "violet",
                    "synergy_label": "Strongest Governor · Stage 3",
                    "points": f"+{(inv_dict.get('Marques de Dressage Avancées (Advanced Marks)', 0) * 15000):,}",
                    "sub_actions": [
                        am for am in toutes_ameliorations.get(3, []) if "🐺" in am["titre"]
                    ],
                },
                {
                    "title": "💎 Stage 3 · Governor Charms (70 pts/pt) & Master Skills (6 000 pts Emblem · 60 pts Manuscript)",
                    "description": "Complétez vos paliers de coffres uniquement avec vos ressources libres.",
                    "synergy_class": "gold",
                    "synergy_label": "Strongest Governor · Stage 3",
                    "points": f"+{(stocks_kvk['charm_design'] + stocks_kvk['charm_guide']) * 4900:,}",
                    "sub_actions": [
                        am for am in toutes_ameliorations.get(1, []) if "💎" in am["titre"]
                    ],
                },
            ])

        elif sog_ev_sel and num_j_sog == 4:
            double_off1 = officer_ev_sel is not None and off_type == 1
            instructions.append({
                "title": "⚔️ Stage 4 · Combat Training (T8 = 23 pts · T9 = 30 pts · T10 = 39 pts)",
                "description": (
                    "🔥 DOUBLE GAIN avec Officer Project Type 1 : entraînez/promouvez vos troupes avec le Ministre Éducation (+50%)."
                    if double_off1 else "Récoltez vos Tier-1 naturels (0 speedup). Sanctuarisez vos speedups pour les promotions KvK J4."
                ),
                "synergy_class": "gold" if double_off1 else "red",
                "synergy_label": "✨ DOUBLE GAIN (SoG J4 + Officer T1)" if double_off1 else "Strongest Governor · Stage 4",
                "points": f"+{stocks_kvk['speedup_training_1h'] * 1800:,}",
                "sub_actions": [
                    am for am in toutes_ameliorations.get(4, []) if "⚔️" in am["titre"]
                ],
            })

        elif sog_ev_sel and num_j_sog == 5:
            instructions.append({
                "title": "🔬 Stage 5 · Recherches & Construction (30 pts/min) + Hero Gear (4 000 pts/Hammer)",
                "description": "Tous les speedups (Recherche, Construction, Entraînement, Master Skills) rapportent 30 pts/min + Truegold (2 000 pts/u).",
                "synergy_class": "violet",
                "synergy_label": "Strongest Governor · Stage 5",
                "points": f"+{tot_speedups_min * 30:,}",
                "sub_actions": [
                    am for am in toutes_ameliorations.get(1, []) if "⚡" in am["titre"]
                ][:2],
            })

        elif sog_ev_sel and num_j_sog == 6:
            instructions.append({
                "title": "⚔️ Stage 6 · Combat Training (T9 = 30 pts · T10 = 39 pts) & Gov Gear (36 pts/pt)",
                "description": "⚠️ Le Governor Gear ne vaut que 36 pts/pt ici (vs 70 pts/pt en KvK J5). Privilégiez l'entraînement de troupes.",
                "synergy_class": "red",
                "synergy_label": "Strongest Governor · Stage 6",
                "points": f"+{stocks_kvk['speedup_training_1h'] * 1800:,}",
                "sub_actions": [
                    am for am in toutes_ameliorations.get(4, []) if "⚔️" in am["titre"]
                ],
            })

        elif sog_ev_sel and num_j_sog == 7:
            instructions.append({
                "title": "🌾 Stage 7 · Sprint Final (Récolte gratuite, Pets, Héros, Speedups & Truegold)",
                "description": "Lancez vos marches de récolte 12h avant le reset UTC (2 500 Pain/Bois, 500 Pierre ou 100 Fer = 3 pts). Complétez uniquement avec du budget libre.",
                "synergy_class": "gold",
                "synergy_label": "Strongest Governor · Stage 7",
                "points": f"+{(stocks_kvk['mythic_hero_shard'] * 3040) + (stocks_kvk['truegold'] * 2000):,}",
                "sub_actions": [
                    am for am in toutes_ameliorations.get(2, []) if "👑" in am["titre"]
                ][:2],
            })

        # =====================================================================
        # B. OBJECTIFS OFFICER PROJECT COMPLÉMENTAIRES (SI ACTIF EN PARALLÈLE)
        # =====================================================================
        if officer_ev_sel is not None:
            if off_type == 2:
                if num_j_sog != 2:
                    instructions.extend([
                        {
                            "title": "👑 Officer Project T2 · Ascension de Héros (3 040 pts Mythique · 1 220 pts Épique)",
                            "description": "💡 Conseil : si Strongest Governor J2 démarre demain Mardi, attendez demain pour scorer en Double Gain !",
                            "synergy_class": "violet",
                            "synergy_label": "Officer Project · Type 2",
                            "points": f"+{(stocks_kvk['mythic_hero_shard'] * 3040) + (stocks_kvk['epic_hero_shard'] * 1220):,}",
                            "sub_actions": [
                                am for am in toutes_ameliorations.get(2, []) if "👑" in am["titre"]
                            ],
                        },
                        {
                            "title": "🗡️ Officer Project T2 · Hero Gear (6 000 pts / Forgehammer · 12 000 pts / Widget)",
                            "description": "💡 Conseil : si Strongest Governor J2 démarre demain Mardi, attendez demain pour scorer en Double Gain !",
                            "synergy_class": "red",
                            "synergy_label": "Officer Project · Type 2",
                            "points": f"+{stocks_kvk['forgehammer'] * 6000:,}",
                            "sub_actions": [
                                am for am in toutes_ameliorations.get(5, []) if "🗡️" in am["titre"]
                            ],
                        },
                    ])
                instructions.append({
                    "title": "🛡️ Officer Project T2 · Governor Gear (70 pts par point de score)",
                    "description": "Meilleur taux hors-KvK (70 pts/pt, absent de Strongest Governor J1 et J2) : idéal à faire pendant Officer Type 2.",
                    "synergy_class": "violet",
                    "synergy_label": "Officer Project · Type 2 (Exclusif)",
                    "points": f"+{(stocks_kvk['artisan_vision'] + (stocks_kvk['gilded_threads'] // 10)) * 4900:,}",
                    "sub_actions": [
                        am for am in toutes_ameliorations.get(5, []) if "🛡️" in am["titre"]
                    ],
                })
            else:
                if num_j_sog != 4:
                    instructions.append({
                        "title": "💎 Officer Project T1 · Charmes Gouverneur (70 pts/pt) & Entraînement T10",
                        "description": "Synchronisez vos Charmes et vos entraînements avec les stages correspondants de Strongest Governor.",
                        "synergy_class": "violet",
                        "synergy_label": "Officer Project · Type 1",
                        "points": f"+{(stocks_kvk['charm_design'] + stocks_kvk['charm_guide']) * 4900:,}",
                        "sub_actions": [
                            am for am in toutes_ameliorations.get(1, []) if "💎" in am["titre"]
                        ],
                    })

   


    elif autre_ev_sel is not None and autre_ev_sel.get("type") == "supercycle":
        sc = autre_ev_sel["sc_info"]
        current_event = {
            "actif": True,
            "is_future": selected_idx > 0,
            "kicker": sc["semaine_nom"],
            "title": f"{jour_sel['date_label']} · {sc['title']}",
            "points": 0,
            "points_goal": 0,
            "pct_fill": 100,
            "paliers": [],
        }
        instructions = [
            {
                "title": f"{sc['category']} : {sc['title']}",
                "description": sc["description"],
                "synergy_class": sc["color_class"]
                if sc["color_class"] in ("red", "violet")
                else "violet",
                "synergy_label": sc["semaine_badge"],
                "points": sc["bonus"],
                "sub_actions": [
                    {
                        "titre": f"🎯 Ouvrir l'outil associé ({sc['semaine_badge']})",
                        "cout": "Planificateur",
                        "faisable": True,
                        "url": sc["outil"],
                    }
                ],
            },
            {
                "title": "Conserver vos stocks majeurs pour le KvK Prep (Semaine 1)",
                "description": "Ne dépensez hors KvK que pour atteindre les paliers rentables de l'événement en cours.",
                "synergy_class": "red",
                "synergy_label": "Gestion Ressources",
                "points": "Épargne",
                "sub_actions": [],
            },
        ]
    elif any("strongest" in f"{e.get('category', '')} {e.get('title', '')}".lower() for e in evs_sel):
        sc_ev = next(
            e for e in evs_sel
            if "strongest" in f"{e.get('category', '')} {e.get('title', '')}".lower()
        )
        autres_du_jour = [e for e in evs_sel if e is not sc_ev]

        current_event = {
            "actif": True,
            "is_future": selected_idx > 0,
            "kicker": sc_ev["category"],
            "title": f"{jour_sel['date_label']} · {sc_ev['title']}",
            "points": 0,
            "points_goal": 0,
            "pct_fill": 100,
            "paliers": [],
        }

        # 1. Carte principale : Strongest Governor (avec lien direct vers /events/sog/)
        instructions = [
            {
                "title": sc_ev["title"],
                "description": sc_ev["description"],
                "synergy_class": "violet",
                "synergy_label": sc_ev["category"],
                "points": "Plan SoG",
                "sub_actions": [
                    {
                        "titre": "👑 Ouvrir le Planificateur Strongest Governor (7 Jours) pour voir les actions du jour",
                        "cout": "Arbitrage ROI",
                        "faisable": True,
                        "url": "/events/sog/",
                    }
                ],
            }
        ]

        # 2. Cartes séparées pour les événements secondaires du même jour (ex: Bear Trap)
        for ev_sec in autres_du_jour:
            instructions.append(
                {
                    "title": f"{ev_sec['category']} — {ev_sec['title']}",
                    "description": ev_sec["description"],
                    "synergy_class": ev_sec["color_class"] if ev_sec["color_class"] in ("red", "violet") else "red",
                    "synergy_label": ev_sec["category"],
                    "points": ev_sec["bonus"],
                    "sub_actions": [],
                }
            )

    else:
        ev_fallback = autre_ev_sel or (evs_sel[0] if evs_sel else None)
        titre_fb = ev_fallback["title"] if ev_fallback else "Aucun événement majeur"
        cat_fb = ev_fallback["category"] if ev_fallback else "Épargne & Préparation"
        desc_fb = (
            ev_fallback["description"]
            if ev_fallback
            else "Conservez vos ressources en attente du prochain événement."
        )
        current_event = {
            "actif": ev_fallback is not None,
            "is_future": selected_idx > 0,
            "kicker": cat_fb,
            "title": f"{jour_sel['date_label']} · {titre_fb}",
            "points": 0,
            "points_goal": 0,
            "pct_fill": 100 if ev_fallback else 0,
            "paliers": [],
        }

        if ev_fallback and "champagne" in titre_fb.lower():
            surplus_5_etoiles = []
            if hasattr(user, "heros"):
                for h in user.heros.filter(etoiles__gte=5.0, eclats_specifiques__gt=0):
                    surplus_5_etoiles.append(
                        {
                            "titre": f"♻️ Recycler {h.eclats_specifiques} éclats surplus de {h.nom} (déjà 5.0⭐)",
                            "cout": "100% Gratuit · 0 impact KvK",
                            "faisable": True,
                            "url": "/heros/",
                        }
                    )

            instructions = [
                {
                    "title": "1. Recycler uniquement les éclats de héros déjà à 5.0⭐",
                    "description": "Ne recyclez jamais vos éclats génériques ni vos héros en cours de montée.",
                    "synergy_class": "gold",
                    "synergy_label": "Champagne Fair · Recyclage",
                    "points": f"{len(surplus_5_etoiles)} héros 5★",
                    "sub_actions": surplus_5_etoiles,
                },
                {
                    "title": "2. Priorités Boutique : Visions d'Artisan > Coffres Widgets > Mithril / Forgehammers",
                    "description": "Sanctuarisez ces achats rares pour les jours KvK Prep (J1, J4, J5).",
                    "synergy_class": "violet",
                    "synergy_label": "Boutique Champagne Fair",
                    "points": "ROI Max",
                    "sub_actions": [
                        {
                            "titre": "🛒 Voir mes déficits Gov Gear, Widgets & Hammers dans les Paniers Boutiques",
                            "cout": "Optimiseur",
                            "faisable": True,
                            "url": "/events/#paniers-boutiques",
                        }
                    ],
                },
            ]
        else:
            instructions = [
                {
                    "title": titre_fb,
                    "description": desc_fb,
                    "synergy_class": ev_fallback["color_class"]
                    if ev_fallback and ev_fallback["color_class"] in ("red", "violet")
                    else "violet",
                    "synergy_label": cat_fb,
                    "points": ev_fallback["bonus"] if ev_fallback else "Stockage",
                    "sub_actions": [],
                }
            ]


        # Détection stricte : passe en doré UNIQUEMENT si l'action score réellement
    # dans les 2 événements en même temps (ex: SoG J2 + Officer T2, ou SoG J4 + Officer T1)
    for inst in instructions:
        txt_inst = f"{inst.get('title', '')} {inst.get('synergy_label', '')}".lower()
        if "double gain" in txt_inst:
            inst["is_multi_event"] = True
            inst["synergy_class"] = "gold"
            if "✨" not in inst.get("synergy_label", ""):
                inst["synergy_label"] = f"✨ Double Gain · {inst.get('synergy_label', '')}"
        else:
            inst["is_multi_event"] = False

    # 3. Ressources à prioriser (colonne latérale)
    acc_const_h = inv_dict.get("Accélérateurs Construction (min)", 0) // 60
    acc_univ_h = inv_dict.get("Accélérateurs Universels (min)", 0) // 60
    truegold_qte = inv_dict.get("Truegold (Or Pur)", 0)
    eclats_or = inv_dict.get("Éclats Héros Mythique (Or)", 0)

    kvk_sel_num = kvk_ev_sel["num_j_kvk"] if kvk_ev_sel else None
    conseil_tg = (
        "À investir ce jour-là !"
        if kvk_sel_num in (1, 5)
        else "À conserver pour KvK J1/J5."
    )

    priority_resources = [

        {
            "code": "TG",
            "icon_cls": "",
            "name": "Truegold (Or Pur)",
            "stock": f"{truegold_qte:,}",
            "advice": conseil_tg,
            "pct": min(100, int((truegold_qte / 300) * 100)),
        },
        {
            "code": "CST",
            "icon_cls": "orange",
            "name": "Accélérateurs Construction",
            "stock": f"{acc_const_h} h",
            "advice": "À vider au Jour 1 KvK."
            if kvk_sel_num == 1
            else "À garder pour KvK J1.",
            "pct": min(100, int((acc_const_h / 120) * 100)),
        },
        {
            "code": "UNV",
            "icon_cls": "blue",
            "name": "Accélérateurs Universels",
            "stock": f"{acc_univ_h} h",
            "advice": "Idéal sur Recherche J2."
            if kvk_sel_num == 2
            else "Gardez en réserve.",
            "pct": min(100, int((acc_univ_h / 200) * 100)),
        },
        {
            "code": "SHR",
            "icon_cls": "violet",
            "name": "Éclats Héros Mythique",
            "stock": f"{eclats_or}",
            "advice": "À utiliser ce jour-là !"
            if kvk_sel_num == 2
            else "À conserver pour Jour 2.",
            "pct": min(100, int((eclats_or / 175) * 100)),
        },
    ]

    from apps.accounts.models import HistoriqueStockRessource, InventaireItem
    from core.stock_tracker_engine import analyser_flux_et_budget_libre
    from core.troop_engine import detecter_jours_avant_kvk_j4

    age_srv = config_srv.age_serveur_jours if config_srv else 100
    info_kvk = detecter_jours_avant_kvk_j4(
        age_serveur=age_srv, decalage_cycle=decalage_cycle
    )
    jours_avant_kvk_j1 = max(0, info_kvk["jours"] - 3)

    budget_hors_kvk = []
    # Affiche le garde-fou uniquement les jours hors KvK Prep
    if kvk_ev_sel is None:
        bilan_flux = analyser_flux_et_budget_libre(
            inventaire_qs=InventaireItem.objects.filter(joueur=user),
            historique_qs=HistoriqueStockRessource.objects.filter(joueur=user),
            jours_avant_prochain_kvk=jours_avant_kvk_j1,
        )
        # Filtre les ressources pertinentes pour l'événement du jour (Officer Project, SG, etc.)
        titre_jour_low = current_event["title"].lower()
        for r in bilan_flux:
            nom_low = r["item"].lower()
            if "officer" in titre_jour_low:
                pertinent = any(
                    k in nom_low
                    for k in ("éclat", "forgehammer", "mithril", "vision", "fils", "charme", "entraînement")
                )
            else:
                pertinent = True

            if pertinent:
                budget_hors_kvk.append(r)

    # Juste avant le return { de _construire_donnees_hub_events :
    titre_low = current_event["title"].lower()
    est_sog_actif = any(
        mot in titre_low for mot in ("strongest governor", "gouverneur", "sog", "hall of governors")
    )
    est_kvk_actif = kvk_ev_sel is not None or ("kvk" in titre_low)

    texte_jour_complet = f"{current_event.get('kicker', '')} {current_event.get('title', '')}".lower()
    lien_planificateur = None

    if any(m in texte_jour_complet for m in ("strongest gov", "strongest governor", "gouverneur", "sog")):
        lien_planificateur = {
            "url": "/events/sog/",
            "label": "👑 Ouvrir le Planificateur Strongest Governor (7 Jours)",
            "style": "background: #f59e0b; color: #0f172a; font-weight: 700;",
        }
    elif "buccaneer" in texte_jour_complet:
        lien_planificateur = {
            "url": "/events/buccaneer/",
            "label": "🏴‍☠️ Ouvrir le Simulateur Buccaneer Bounty",
            "style": "background: #0284c7; color: #fff; font-weight: 700;",
        }
    elif "waypost" in texte_jour_complet:
        lien_planificateur = {
            "url": "/events/waypost/",
            "label": "🧭 Ouvrir le Simulateur Waypost Sojourner",
            "style": "background: #059669; color: #fff; font-weight: 700;",
        }
    elif "champagne" in texte_jour_complet:
        lien_planificateur = {
            "url": "/events/#paniers-boutiques",
            "label": "🥂 Ouvrir le Convertisseur & Boutique Champagne Fair",
            "style": "background: #d97706; color: #fff; font-weight: 700;",
        }
    elif kvk_ev_sel is not None or "kvk" in texte_jour_complet:
        lien_planificateur = {
            "url": "/events/kvk/",
            "label": "⚡ Ouvrir le Planificateur KvK Prep",
            "style": "background: #8b5cf6; color: #fff; font-weight: 700;",
        }


    jours_jusqua_dimanche = (6 - now_utc.weekday()) % 7
    fin_semaine_utc = (now_utc + timedelta(days=jours_jusqua_dimanche)).replace(
        hour=23, minute=59, second=59, microsecond=0
    )
    heures_avant_reset_hebdo = max(0, int((fin_semaine_utc - now_utc).total_seconds() // 3600))
    reset_hebdo_info = {
        "jours": heures_avant_reset_hebdo // 24,
        "heures": heures_avant_reset_hebdo % 24,
        "urgence": heures_avant_reset_hebdo <= 36,
    }

    return {
        "kingdom": kingdom_num,
        "selected_idx": selected_idx,
        "upcoming_days": upcoming_days,
        "current_event": current_event,
        "instructions": instructions,
        "priority_resources": priority_resources,
        "budget_hors_kvk": budget_hors_kvk,
        "jours_avant_kvk_j1": jours_avant_kvk_j1,
        "lien_planificateur": lien_planificateur,
        "reset_hebdo_info": reset_hebdo_info,
    }



@login_required
def dashboard_evenements(request):
    _initialiser_boutiques_par_defaut()

    maintenant = timezone.now()
    fenetre_prepa = maintenant + timedelta(hours=24)

    # Synchronisation automatique de l'état actif de Champagne Fair selon l'Agenda R4/R5
    cf_programme = (
        ProgrammationEvenementAlliance.objects.filter(
            date_debut__lte=fenetre_prepa,
            date_fin__gte=maintenant,
        )
        .filter(
            models.Q(type_event__icontains="champagne")
            | models.Q(titre_personnalise__icontains="champagne")
        )
        .exists()
    )
    EvenementBoutiqueModele.objects.filter(slug="champagne-fair").update(
        actif=cf_programme or (request.GET.get("event") == "champagne-fair")
    )


    # Lecture des événements actifs publiés dans l'Agenda Officiel R4/R5
    evenements_alliance = []
    outils_actifs = {}
    for evt_a in EvenementAlliance.objects.filter(
        actif=True, date_heure_utc__lte=fenetre_prepa
    ):
        duree = max(1, int(evt_a.duree_jours or 1))
        fin_utc = evt_a.date_heure_utc + timedelta(days=duree, hours=6)
        if fin_utc < maintenant:
            continue
        evenements_alliance.append(
            {
                "obj": evt_a,
                "est_en_cours": evt_a.date_heure_utc <= maintenant,
                "iso_debut": evt_a.date_heure_utc.isoformat(),
                "categorie_label": evt_a.get_categorie_display(),
            }
        )
        if evt_a.outil_slug:
            outils_actifs[evt_a.outil_slug] = evt_a

    inv_dict = {
        it.item: it.stock_actuel
        for it in InventaireItem.objects.filter(joueur=request.user)
    }

    if (
        request.method == "POST"
        and request.POST.get("action") == "recycler_eclats_champagne"
    ):
        from core.hero_engine import CATALOGUE_37_HEROS

        rarete_map = {
            h["nom"].strip().lower(): h.get("rarete", "Mythique").lower()
            for h in CATALOGUE_37_HEROS
        }
        taux_par_rarete = {"mythique": 100, "épique": 30, "epique": 30, "rare": 10}

        tickets_gagnes = 0
        details_recyclage = []

        if hasattr(request.user, "heros"):
            for h in request.user.heros.filter(etoiles__gte=5.0, eclats_specifiques__gt=0):
                qte_rec = max(
                    0,
                    min(
                        int(h.eclats_specifiques),
                        int(request.POST.get(f"rec_hero_{h.id}") or 0),
                    ),
                )
                if qte_rec > 0:
                    rar = rarete_map.get(h.nom.strip().lower(), "épique")
                    taux = taux_par_rarete.get(rar, 30)
                    gain = qte_rec * taux
                    tickets_gagnes += gain

                    h.eclats_specifiques -= qte_rec
                    h.save(update_fields=["eclats_specifiques"])

                    InventaireItem.objects.filter(
                        joueur=request.user, item=f"Éclats — {h.nom}"
                    ).update(stock_actuel=h.eclats_specifiques)

                    details_recyclage.append(f"{qte_rec}× {h.nom} (+{gain:,})")

        if tickets_gagnes > 0:
            inv_cf, _ = InventaireItem.objects.get_or_create(
                joueur=request.user,
                item="Tickets Champagne Fair",
                defaults={"categorie": "Monnaies Boutiques", "stock_actuel": 0},
            )
            inv_cf.stock_actuel = int(inv_cf.stock_actuel) + tickets_gagnes
            inv_cf.save(update_fields=["stock_actuel"])
            messages.success(
                request,
                f"🥂 Recyclage validé : +{tickets_gagnes:,} Tickets Champagne Fair ajoutés ({', '.join(details_recyclage)}) !",
            )
        else:
            messages.warning(request, "⚠️ Aucun éclat sélectionné pour le recyclage.")
        return redirect("events:dashboard")


    contexte = {
        "est_officier": _est_officier(request.user),
        "maintenant_utc": maintenant,
        "evenements_alliance": evenements_alliance,
        "mob_event": outils_actifs.get("mobilization"),
        "armement_event": outils_actifs.get("armament-gear")
        or outils_actifs.get("armament-shard"),
        "evenements": [],
        "event_actif": None,
    }

    besoins_rm, details_rm = ({}, {})
    if contexte["mob_event"] or contexte["armement_event"]:
        besoins_rm, details_rm = _extraire_plan_avancement_joueur(
            request.user, inv_dict
        )
        contexte["besoins_rm"] = besoins_rm
        contexte["details_rm"] = details_rm

    # 1. Mobilisation d'Alliance (si programmée dans l'agenda R4/R5)
    if contexte["mob_event"]:
        suivi_mob, _ = SuiviMobilisationAlliance.objects.get_or_create(
            joueur=request.user,
            date_jour=maintenant.date(),
        )
        stocks_mob = extraire_stocks_mobilisation(inv_dict)
        contexte["suivi_mob"] = suivi_mob
        contexte["plan_mob"] = planifier_mobilisation(
            stocks=stocks_mob,
            profil=suivi_mob.profil,
            joker_200_dispo=not suivi_mob.joker_200_utilise,
            slots_utilises=suivi_mob.slots_utilises,
            topup_prevu_gems=suivi_mob.topup_prevu_gems,
            besoins_roadmap=besoins_rm,
            details_roadmap=details_rm,
        )

    # 2. Compétition d'Armement (si programmée dans l'agenda R4/R5)
    if contexte["armement_event"]:
        ev_arm = contexte["armement_event"]
        ev_arm.date_fin_calculee = ev_arm.date_heure_utc + timedelta(
            days=max(1, int(ev_arm.duree_jours or 1))
        )
        version_arm = (
            "hero_gear" if ev_arm.outil_slug == "armament-gear" else "hero_shard"
        )
        mode_stock = request.GET.get("arm_stock") == "1"
        autres_ev = [
            item["obj"] for item in evenements_alliance if item["obj"].id != ev_arm.id
        ]

        contexte["simu_arm"] = simuler_competition_armement(
            version=version_arm,
            inventaire_dict=inv_dict,
            besoins_roadmap=besoins_rm,
            details_roadmap=details_rm,
            utiliser_tout_le_stock=mode_stock,
            autres_events_actifs=autres_ev,
            plan_mob=contexte.get("plan_mob"),
        )
        contexte["arm_mode_stock"] = mode_stock

    # 3. Boutiques JSON (si un événement boutique est actif ou lié dans l'agenda)
    boutiques_actives = [
        ev
        for ev in EvenementBoutiqueModele.objects.filter(actif=True)
        if (not ev.date_debut or ev.date_debut <= fenetre_prepa)
        and (not ev.date_fin or ev.date_fin >= maintenant)
    ]
    if boutiques_actives:
        slug_sel = request.GET.get("event")
        event_actif = next(
            (b for b in boutiques_actives if b.slug == slug_sel), boutiques_actives[0]
        )
        prog, _ = ProgressionEvenementJoueur.objects.get_or_create(
            joueur=request.user, evenement=event_actif
        )
        inv_monnaie, _ = InventaireItem.objects.get_or_create(
            joueur=request.user,
            item=event_actif.monnaie_boutique_nom,
            defaults={"categorie": "Monnaies Boutiques", "stock_actuel": 0},
        )
        simu = simuler_evenement_boutique(
            event_actif.config_json, prog, inv_monnaie.stock_actuel
        )
        nb_act = int(prog.actions_utilisees)
        piste_paliers = [
            {
                "points": int(m.get("points", 0)),
                "acquis": nb_act >= int(m.get("points", 0)),
                "manque": max(0, int(m.get("points", 0)) - nb_act),
                "items": m.get("reward", {}).get("items", []),
            }
            for m in event_actif.config_json.get("explorationMilestones", [])
        ]
        contexte.update(
            {
                "evenements": boutiques_actives,
                "event_actif": event_actif,
                "prog": prog,
                "simu": simu,
                "piste_paliers": piste_paliers,
                "missions": event_actif.config_json.get("missions", []),
                "solde_monnaie_boutique": inv_monnaie.stock_actuel,
            }
        )

    # 4. Boutiques permanentes & d'événements gérées dans l'Admin (Trial, Tidal, Swordland, Arène, etc.)
    boutiques_permanentes = []
    for b in (
        BoutiqueEvenement.objects.filter(actif=True)
        .prefetch_related("ressources")
        .order_by("ordre", "nom")
    ):
        solde_joueur = inv_dict.get(b.nom_monnaie, 0)
        articles = []
        for r in b.ressources.filter(disponible=True).order_by("ordre", "-score_base"):
            prix = max(1, r.cout_monnaie)
            max_par_solde = solde_joueur // prix
            achetables = (
                min(max_par_solde, r.limite_achat_max)
                if r.limite_achat_max > 0
                else max_par_solde
            )
            articles.append(
                {
                    "obj": r,
                    "achetables": achetables,
                    "cout_max_limite": prix * r.limite_achat_max
                    if r.limite_achat_max > 0
                    else None,
                }
            )
        boutiques_permanentes.append(
            {
                "boutique": b,
                "solde_joueur": solde_joueur,
                "articles": articles,
            }
        )

    achats_urgents = _calculer_achats_optimises_joueur(request.user, inv_dict)
    boutiques_urgentes = []
    boutiques_vues = set()
    for item in achats_urgents:
        b = item["boutique"]
        if b.id not in boutiques_vues:
            boutiques_vues.add(b.id)
            boutiques_urgentes.append(b)

    contexte["achats_optimises"] = achats_urgents
    contexte["boutiques_urgentes"] = boutiques_urgentes
    contexte["paniers_boutiques"] = _calculer_paniers_rendement_boutiques(
        request.user, inv_dict, achats_urgents
    )

    try:
        selected_idx = max(0, min(3, int(request.GET.get("idx") or 0)))
    except ValueError:
        selected_idx = 0

    contexte.update(
        _construire_donnees_hub_events(
            request.user, inv_dict, selected_idx=selected_idx
        )
    )

    from core.hero_engine import CATALOGUE_37_HEROS

    rarete_map_cf = {
        h["nom"].strip().lower(): h.get("rarete", "Mythique").lower()
        for h in CATALOGUE_37_HEROS
    }
    taux_cf = {"mythique": 100, "épique": 30, "epique": 30, "rare": 10}
    surplus_champagne = []

    if hasattr(request.user, "heros"):
        for h in request.user.heros.filter(etoiles__gte=5.0, eclats_specifiques__gt=0).order_by("nom"):
            rar = rarete_map_cf.get(h.nom.strip().lower(), "épique")
            taux = taux_cf.get(rar, 30)
            surplus_champagne.append(
                {
                    "id": h.id,
                    "nom": h.nom,
                    "etoiles": h.etoiles,
                    "dispo": int(h.eclats_specifiques),
                    "taux": taux,
                    "tickets_potentiels": int(h.eclats_specifiques) * taux,
                }
            )
    contexte["surplus_champagne"] = surplus_champagne

    simulateurs_en_cours = []
    urls_deja_vues = {"/events/kvk/", "/events/sog/"}

    for prog_ev in ProgrammationEvenementAlliance.objects.filter(
        date_debut__lte=maintenant,
        date_fin__gte=maintenant,
    ).order_by("date_debut"):
        url_sim = (prog_ev.url_outil or "").strip()
        if url_sim and url_sim not in urls_deja_vues:
            urls_deja_vues.add(url_sim)
            simulateurs_en_cours.append(
                {
                    "titre": prog_ev.titre_personnalise or prog_ev.type_event,
                    "url": url_sim,
                }
            )

    for item_all in evenements_alliance:
        if item_all["est_en_cours"]:
            ev_obj = item_all["obj"]
            url_sim = f"/events/?event={ev_obj.outil_slug}" if ev_obj.outil_slug else ""
            if url_sim and url_sim not in urls_deja_vues:
                urls_deja_vues.add(url_sim)
                simulateurs_en_cours.append(
                    {
                        "titre": ev_obj.titre,
                        "url": url_sim,
                    }
                )

    contexte["simulateurs_en_cours"] = simulateurs_en_cours

    return render(request, "events/dashboard.html", contexte)


@login_required
@require_POST
def sauvegarder_simulation_event(request, slug):
    event_obj = get_object_or_404(EvenementBoutiqueModele, slug=slug)
    prog, _ = ProgressionEvenementJoueur.objects.get_or_create(
        joueur=request.user, evenement=event_obj
    )

    prog.actions_utilisees = max(0, int(request.POST.get("actions_utilisees") or 0))
    prog.commandes_terminees = max(0, int(request.POST.get("commandes_terminees") or 0))

    packs_sel = {}
    for pk in event_obj.config_json.get("packs", []):
        pid = pk["id"]
        qte = max(0, int(request.POST.get(f"pack_qte_{pid}") or 0))
        if qte > 0:
            packs_sel[pid] = qte

    for pk in event_obj.config_json.get("packs", []):
        req = pk.get("requires")
        if req and packs_sel.get(req, 0) == 0:
            packs_sel.pop(pk["id"], None)

    prog.packs_selectionnes_json = packs_sel
    prog.save()

    solde_saisi = max(0, int(request.POST.get("solde_monnaie_boutique") or 0))
    InventaireItem.objects.update_or_create(
        joueur=request.user,
        item=event_obj.monnaie_boutique_nom,
        defaults={"categorie": "Monnaies Boutiques", "stock_actuel": solde_saisi},
    )

    messages.success(
        request,
        f"✅ Simulation et solde « {event_obj.monnaie_boutique_nom} » enregistrés !",
    )
    return redirect(f"/events/?event={event_obj.slug}")


@login_required
@require_POST
def crediter_gains_inventaire(request, slug):
    event_obj = get_object_or_404(EvenementBoutiqueModele, slug=slug)
    prog, _ = ProgressionEvenementJoueur.objects.get_or_create(
        joueur=request.user, evenement=event_obj
    )
    simu = simuler_evenement_boutique(event_obj.config_json, prog)

    ajouts = []
    if simu["bons_gagnes_commandes"] > 0:
        it_b, _ = InventaireItem.objects.get_or_create(
            joueur=request.user,
            item=event_obj.monnaie_boutique_nom,
            defaults={"categorie": "Monnaies Boutiques", "stock_actuel": 0},
        )
        it_b.stock_actuel += simu["bons_gagnes_commandes"]
        it_b.save(update_fields=["stock_actuel"])
        ajouts.append(
            f"+{simu['bons_gagnes_commandes']:,} {event_obj.monnaie_boutique_nom}"
        )

    cumul_items = dict(simu["gains_paliers"])
    for k, v in simu["gains_packs_filtres"].items():
        cumul_items[k] = cumul_items.get(k, 0) + v

    for item_id, qte in cumul_items.items():
        nom_inv = MAPPING_ITEMS_INVENTAIRE.get(item_id)
        if nom_inv and qte > 0:
            inv_obj, _ = InventaireItem.objects.get_or_create(
                joueur=request.user,
                item=nom_inv,
                defaults={"categorie": "Événements", "stock_actuel": 0},
            )
            inv_obj.stock_actuel += qte
            inv_obj.save(update_fields=["stock_actuel"])
            ajouts.append(f"+{qte:,} {nom_inv}")

    if ajouts:
        messages.success(
            request, "🎒 Crédits ajoutés à votre Inventaire : " + " · ".join(ajouts)
        )
    else:
        messages.info(request, "Aucun gain à créditer pour le moment.")
    return redirect(f"/events/?event={event_obj.slug}")


@login_required
@require_POST
def configurer_mobilisation(request):
    suivi, _ = SuiviMobilisationAlliance.objects.get_or_create(
        joueur=request.user,
        date_jour=timezone.now().date(),
    )
    profil = request.POST.get("profil")
    if profil in ("f2p", "mid", "spender"):
        suivi.profil = profil
    suivi.topup_prevu_gems = max(0, int(request.POST.get("topup_prevu_gems") or 0))
    suivi.save()
    messages.success(request, "✅ Paramètres Mobilisation d'Alliance mis à jour.")
    return redirect("events:dashboard")


@login_required
@require_POST
def valider_mission_mobilisation(request):
    suivi, _ = SuiviMobilisationAlliance.objects.get_or_create(
        joueur=request.user,
        date_jour=timezone.now().date(),
    )
    if suivi.slots_utilises >= 20:
        messages.error(
            request, "⚠️ Vous avez déjà atteint la limite quotidienne de 20 missions."
        )
        return redirect("events:dashboard")

    mission_id = request.POST.get("mission_id")
    multiplicateur = int(request.POST.get("multiplicateur") or 120)
    mission = INDEX_MISSIONS.get(mission_id)

    if not mission:
        messages.error(request, "Mission introuvable.")
        return redirect("events:dashboard")

    if multiplicateur == 200:
        if suivi.joker_200_utilise:
            messages.error(
                request, "⚠️ Votre joker quotidien 200 % a déjà été utilisé aujourd'hui."
            )
            return redirect("events:dashboard")
        pts = mission["pts_200"]
        suivi.joker_200_utilise = True
    elif multiplicateur == 120:
        pts = mission["pts_120"]
    else:
        multiplicateur = 100
        pts = mission["pts_100"]

    if pts <= 0:
        messages.error(request, "Ce multiplicateur n'existe pas pour cette mission.")
        return redirect("events:dashboard")

    suivi.slots_utilises += 1
    suivi.points_valides += pts
    histo = list(suivi.historique_missions_json or [])
    histo.append(
        {
            "heure": timezone.now().strftime("%H:%M"),
            "label": mission["label"],
            "multiplicateur": multiplicateur,
            "points": pts,
        }
    )
    suivi.historique_missions_json = histo

    if request.POST.get("deduire_stock") == "on" and mission.get("cle_stock"):
        nom_inv = MAPPING_DEDUCTION_INVENTAIRE.get(mission["cle_stock"])
        if nom_inv:
            inv_obj = InventaireItem.objects.filter(
                joueur=request.user, item=nom_inv
            ).first()
            if inv_obj:
                inv_obj.stock_actuel = max(
                    0, inv_obj.stock_actuel - int(mission["cout"])
                )
                inv_obj.save(update_fields=["stock_actuel"])

    suivi.save()
    messages.success(
        request,
        f"🏆 Mission validée ({multiplicateur} %) : +{pts} pts ({suivi.slots_utilises}/20).",
    )
    return redirect("events:dashboard")


@login_required
@require_POST
def reinitialiser_jour_mobilisation(request):
    suivi, _ = SuiviMobilisationAlliance.objects.get_or_create(
        joueur=request.user,
        date_jour=timezone.now().date(),
    )
    suivi.joker_200_utilise = False
    suivi.slots_utilises = 0
    suivi.points_valides = 0
    suivi.historique_missions_json = []
    suivi.save()
    messages.info(
        request, "🔄 Compteur quotidien Mobilisation d'Alliance réinitialisé (0/20)."
    )
    return redirect("events:dashboard")


@login_required
def centre_evenements(request):
    return redirect("alliance:commandement_r4")


@login_required
@require_POST
def instancier_modele_evenement(request, modele_id: int):
    modele = get_object_or_404(ModeleEvenement, id=modele_id, actif=True)
    evt = modele.instancier_pour_joueur(request.user)
    messages.success(
        request, f"🎯 Événement « {evt.nom} » ajouté à votre suivi personnel !"
    )
    return redirect("events:centre_evenements")


def _formater_duree_heures(minutes: int) -> str:
    heures = max(0, int(minutes)) // 60
    jours = heures // 24
    reste_h = heures % 24
    if jours > 0:
        return f"{jours}j {reste_h}h ({heures:,}h)"
    return f"{heures:,}h"


def _generer_ameliorations_kvk_par_jour(user, inv_map: dict) -> dict[int, list[dict]]:
    from core.building_engine import construire_tableau_bord_batiments
    from core.hero_engine import (
        construire_tableau_bord_heros,
        evaluer_generation_serveur,
    )
    from core.pet_engine import construire_tableau_bord_pets
    from core.tech_engine import construire_optimiseur_academie
    from core.troop_engine import construire_tableau_bord_troupes

    ameliorations = {1: [], 2: [], 3: [], 4: [], 5: []}

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    radar_gen = evaluer_generation_serveur(age_srv)

    ratios = {
        "Infanterie": getattr(user, "ratio_infanterie", 34),
        "Cavalerie": getattr(user, "ratio_cavalerie", 33),
        "Archers": getattr(user, "ratio_archers", 33),
    }

    acc_const_min = inv_map.get("Accélérateurs Construction (min)", 0)
    acc_train_min = inv_map.get("Accélérateurs Entraînement (min)", 0)
    acc_rech_min = inv_map.get("Accélérateurs Recherche (min)", 0)
    acc_univ_min = inv_map.get("Accélérateurs Universels (min)", 0)

    # =========================================================================
    # JOUR 1 : BÂTIMENTS / TRUEGOLD + SPEEDUPS CONSTRUCTION + GOVERNOR CHARMS
    # =========================================================================
    if hasattr(user, "batiments") and user.batiments.exists():
        bilan_bat = construire_tableau_bord_batiments(
            batiments_qs=user.batiments.all(),
            stocks={
                "truegold": inv_map.get("Truegold (Or Pur)", 0),
                "tempered_tg": inv_map.get("Tempered Truegold (TTG)", 0),
                "truegold_dust": inv_map.get("Truegold Dust (War Academy T11)", 0),
                "accel_const": acc_const_min,
            },
        )
        budget_const_min = acc_const_min + acc_univ_min
        cumul_min_j1 = 0

        for rm in bilan_bat.get("roadmap", [])[:4]:
            statut = str(rm.get("statut", ""))
            faisable_tg = "Prêt" in statut or "✅" in statut
            duree_min = (
                5 * 18 * 60 if "5 sous-paliers" in rm.get("action", "") else 24 * 60
            )
            cumul_min_j1 += duree_min
            speedup_ok = budget_const_min >= cumul_min_j1

            ameliorations[1].append(
                {
                    "titre": f"🏰 {rm.get('batiment', 'Bâtiment')} — {rm.get('action', '')}",
                    "cout": f"{rm.get('cout_txt') or statut} · ⏱️ ~{_formater_duree_heures(duree_min)}",
                    "faisable": faisable_tg and speedup_ok,
                    "url": "/batiments/",
                }
            )

    if acc_const_min > 0:
        ameliorations[1].append(
            {
                "titre": f"⚡ Vider vos Speedups Construction ({_formater_duree_heures(acc_const_min)}) après Aide d'Alliance + Ministre Intérieur",
                "cout": f"+{(acc_const_min // 60) * 1800:,} pts KvK",
                "faisable": True,
                "url": "/batiments/",
            }
        )

    if hasattr(user, "charmes") and user.charmes.exists():
        rm_ch = simuler_roadmap_charmes(
            list(user.charmes.values("piece", "classe", "slot_num", "niveau")),
            {
                "guides": inv_map.get("Charm Guide (Guide de Charme)", 0),
                "designs": inv_map.get("Charm Design (Plan de Charme)", 0),
                "secrets": inv_map.get("Charm Secret (Joyau de Charme)", 0),
            },
            ratios,
        )
        for r in [x for x in rm_ch if x.get("faisable")][:3]:
            ameliorations[1].append(
                {
                    "titre": f"💎 Charme (70 pts/pt) : {r.get('action', 'Amélioration charme')}",
                    "cout": f"{r.get('guides', 0)} Guides · {r.get('designs', 0)} Plans · {r.get('secrets', 0)} Secrets",
                    "faisable": True,
                    "url": "/gear/",
                }
            )

    # =========================================================================
    # JOUR 2 : HERO ROULETTE + HÉROS + MASTER ACADEMY + RECHERCHES
    # =========================================================================
    from core.roulette_engine import simuler_hero_roulette

    gemmes_roulette = inv_map.get("Gemmes (Hero Roulette - 1500/tirage)", 0)
    sim_roul = simuler_hero_roulette(
        gemmes_dispo=gemmes_roulette,
        gen_serveur=radar_gen["gen_actuelle"],
    )
    hero_vedette_court = sim_roul["hero_vedette"].split("(")[0].strip()

    if sim_roul["max_spins_financables"] >= 35:
        ameliorations[2].append(
            {
                "titre": f"🎡 Hero Roulette ({hero_vedette_court}) : viser le palier {sim_roul['nb_spins_cible']} tirages (packs ×10)",
                "cout": f"+{sim_roul['points_kvk_j2']:,} pts KvK · ~{sim_roul['total_eclats_gagnes']} éclats ({sim_roul['cout_cible']:,} 💎)",
                "faisable": True,
                "url": "/events/roulette/",
            }
        )
    else:
        ameliorations[2].append(
            {
                "titre": f"🎡 Hero Roulette : garder vos {gemmes_roulette:,} 💎 (attendre le palier 35 tirages)",
                "cout": f"Actuel : {sim_roul['max_spins_financables']} / 35 spins min.",
                "faisable": False,
                "url": "/events/roulette/",
            }
        )

    if hasattr(user, "heros") and user.heros.exists():
        bilan_h = construire_tableau_bord_heros(
            heros_qs=user.heros.all(),
            stocks={
                "eclats_or": inv_map.get("Éclats Héros Mythique (Or)", 0),
                "eclats_violet": inv_map.get("Éclats Héros Épique (Violet)", 0),
                "eclats_bleu": inv_map.get("Éclats Héros Rare (Bleu)", 0),
                "gemmes": inv_map.get("Gemmes (Hero Roulette - 1500/tirage)", 0),
            },
            gen_serveur_max=radar_gen["gen_actuelle"],
        )
        etapes_triees = sorted(
            bilan_h.get("etapes", []),
            key=lambda x: (not bool(x.get("faisable")), x.get("manque", 0)),
        )
        for et in etapes_triees[:3]:
            cout_ec = (
                et.get("cout") or et.get("cout_eclats") or et.get("eclats_req") or 0
            )
            manque_ec = et.get("manque", 0)
            faisable_h = bool(et.get("faisable", False))
            ameliorations[2].append(
                {
                    "titre": f"👑 {et.get('hero', 'Héros')} : {et.get('de', '')}⭐ → {et.get('vers', '')}⭐",
                    "cout": f"Coût : {cout_ec} éclats"
                    + ("" if faisable_h else f" (Manque {manque_ec})"),
                    "faisable": faisable_h,
                    "url": "/heros/",
                }
            )

    emb_gen = inv_map.get("Emblèmes d'Affinité Génériques", 0) + inv_map.get(
        "Emblèmes d'Affinité Expert", 0
    )
    man_exp = inv_map.get("Manuscrits d'Expert (Manuscripts)", 0)
    # --- MASTER ACADEMY : LECTURE DIRECTE DE VOTRE ROADMAP /MASTERS/ ---
    if hasattr(user, "experts") and user.experts.exists():
        import os

        from django.conf import settings

        from core.master_engine import (
            ORDRES_PRIORITE_GUIDE,
            charger_referentiel_masters,
            construire_tableau_bord_masters,
        )

        # Localise automatiquement le fichier JSON des Masters dans le projet
        chemin_masters_json = ""
        for racine, _, fichiers in os.walk(settings.BASE_DIR):
            for f in fichiers:
                if f.endswith(".json") and any(
                    k in f.lower() for k in ("master", "expert")
                ):
                    chemin_masters_json = os.path.join(racine, f)
                    break
            if chemin_masters_json:
                break

        referentiel_m = charger_referentiel_masters(chemin_masters_json)
        profil_m = getattr(user, "profil_jeu", "") or next(
            iter(ORDRES_PRIORITE_GUIDE.keys())
        )

        bilan_masters = construire_tableau_bord_masters(
            referentiel=referentiel_m,
            experts_qs=user.experts.all(),
            stocks={
                "emblemes_generiques": inv_map.get("Emblèmes d'Affinité Génériques", 0)
                + inv_map.get("Emblèmes d'Affinité Expert", 0),
                "manuscrits": inv_map.get("Manuscrits d'Expert (Manuscripts)", 0),
                "accel_min": inv_map.get("Accélérateurs Universels (min)", 0),
            },
            profil_jeu=profil_m,
            respecter_soft_caps=True,
            mode_kvk_strict=False,
        )

        # 1. Portes d'emblèmes (Breakthroughs) prêtes ou prioritaires
        for carte in bilan_masters.get("cartes", []):
            porte = carte.get("prochaine_porte")
            if carte.get("debloque") and porte and porte.get("faisable"):
                ameliorations[2].append(
                    {
                        "titre": f"🎓 {carte['nom']} : Franchir Porte Affinité Niv. {porte['level']}",
                        "cout": f"{porte['emblems']} Emblèmes (+{porte['emblems'] * 6000:,} pts KvK)",
                        "faisable": True,
                        "url": "/masters/",
                    }
                )

        # 2. Compétences de la file d'apprentissage (Atteignables + Apprentissage)
        skills_m = bilan_masters.get("etapes_atteignables", []) + bilan_masters.get(
            "etapes_apprentissage", []
        )
        for st in skills_m[:4]:
            duree_txt = (
                "Instantané (XP prêt)"
                if st.get("xp_restant", 0) == 0
                else f"⏱️ {st.get('duree_file', '')}"
            )
            ameliorations[2].append(
                {
                    "titre": f"🎓 {st['nom_expert']} · {st['skill_nom']} (Niv. {st['de']} → {st['vers']})",
                    "cout": f"{st['manuscrits']:,} Manuscrits (+{st['manuscrits'] * 60:,} pts) · {duree_txt}",
                    "faisable": True,
                    "url": "/masters/",
                }
            )

    etat_acad = getattr(user, "etat_academie", None)
    total_acc_rech = acc_rech_min + acc_univ_min
    if etat_acad:
        bilan_tech = construire_optimiseur_academie(
            niveaux_actuels=etat_acad.niveaux_tech_json or {},
            niveau_academie=etat_acad.niveau_academie,
            bonus_vitesse_pct=etat_acad.bonus_vitesse_pct,
            angle_recherche=etat_acad.angle_recherche,
            arbres_cibles=etat_acad.arbres_cibles_json
            or ["GROWTH", "ECONOMY", "BATTLE"],
            budget_accel_secondes=total_acc_rech * 60,
        )
        etapes_tech = (
            bilan_tech.get("etapes_optimales")
            or bilan_tech.get("ordre_optimal")
            or bilan_tech.get("etapes")
            or []
        )
        for step in etapes_tech[:2]:
            nom_t = (
                step.get("nom_fr")
                or step.get("nom")
                or step.get("title")
                or "Technologie"
            )
            niv_t = (
                step.get("vers_niveau")
                or step.get("step")
                or step.get("next_level")
                or ""
            )
            ameliorations[2].append(
                {
                    "titre": f"🔬 Recherche : {nom_t}"
                    + (f" (Niv. {niv_t})" if niv_t else ""),
                    "cout": f"⏱️ {step.get('duree_txt') or step.get('temps_txt') or 'Speedups'}",
                    "faisable": bool(step.get("faisable_budget", True)),
                    "url": "/recherches/",
                }
            )

    if acc_rech_min > 0:
        ameliorations[2].append(
            {
                "titre": f"⚡ Consommer vos Speedups Recherche ({_formater_duree_heures(acc_rech_min)}) avec Ministre Science",
                "cout": f"+{(acc_rech_min // 60) * 1800:,} pts KvK",
                "faisable": True,
                "url": "/recherches/",
            }
        )

    # =========================================================================
    # JOUR 3 : FAMILIERS (TAMING MARKS & AVANCEMENTS)
    # =========================================================================
    if hasattr(user, "pets") and user.pets.exists() and age_srv >= 55:
        common_m = inv_map.get("Marques de Dressage Communes (Common Marks)", 0)
        adv_m = inv_map.get("Marques de Dressage Avancées (Advanced Marks)", 0)
        bilan_pets = construire_tableau_bord_pets(
            pets_qs=user.pets.all(),
            stocks={
                "food": inv_map.get("Nourriture de Familier (Pet Food)", 0),
                "manuals": inv_map.get("Manuels de Croissance (Growth Manuals)", 0),
                "potions": inv_map.get("Potions Nutritives (Nutrient Potions)", 0),
                "medallions": inv_map.get(
                    "Médaillons de Promotion (Promotion Medallions)", 0
                ),
                "common_marks": common_m,
                "adv_marks": adv_m,
            },
            age_serveur=age_srv,
        )
        for rm in bilan_pets.get("roadmap", [])[:2]:
            ameliorations[3].append(
                {
                    "titre": f"🐺 Avancement Familier : {rm.get('action', '')}",
                    "cout": rm.get("timing", ""),
                    "faisable": True,
                    "url": "/pets/",
                }
            )
        if adv_m > 0:
            ameliorations[3].append(
                {
                    "titre": f"🎲 Raffiner Familiers Gen 3+ avec vos {adv_m} Advanced Taming Marks (15 000 pts/u)",
                    "cout": f"+{adv_m * 15000:,} pts KvK",
                    "faisable": True,
                    "url": "/pets/",
                }
            )
        if common_m > 0:
            ameliorations[3].append(
                {
                    "titre": f"🎲 Raffiner avec vos {common_m} Common Taming Marks (1 150 pts/u)",
                    "cout": f"+{common_m * 1150:,} pts KvK",
                    "faisable": True,
                    "url": "/pets/",
                }
            )

    # =========================================================================
    # JOUR 4 : TROUPES (PROMOTIONS & ENTRAÎNEMENT MASSIF) + MITHRIL
    # =========================================================================
    if hasattr(user, "troupes") and user.troupes.exists():
        bilan_trp = construire_tableau_bord_troupes(
            troupes_qs=user.troupes.all(),
            stocks={
                "accel_entrainement": acc_train_min,
                "accel_universel": acc_univ_min,
            },
            gen_serveur=radar_gen["gen_actuelle"],
        )
        for caserne in bilan_trp.get("casernes", []):
            qte_p = int(caserne.get("qte_a_promouvoir") or 0)
            if qte_p > 0:
                ameliorations[4].append(
                    {
                        "titre": f"⚔️ Promouvoir {qte_p:,} {caserne.get('classe', '')} ({caserne.get('tier_actuel', '')} → {caserne.get('tier_cible', 'T10')})",
                        "cout": f"⏱️ {caserne.get('temps_promo_txt', 'Prêt')} (1,8× plus rentable)",
                        "faisable": True,
                        "url": "/troupes/",
                    }
                )

    if acc_train_min > 0:
        ameliorations[4].append(
            {
                "titre": f"🪖 Entraînement massif : consommer {_formater_duree_heures(acc_train_min)} de Speedups Entraînement (Ministre Éducation +50%)",
                "cout": f"+{(acc_train_min // 60) * 2100:,} pts KvK",
                "faisable": True,
                "url": "/troupes/",
            }
        )

    mithril_stock = inv_map.get("Mithril (Ascension Red Gear)", 0)
    if mithril_stock > 0:
        ameliorations[4].append(
            {
                "titre": f"✨ Ascension Red Gear : consommer {mithril_stock} Mithril (40 000 pts/u)",
                "cout": f"+{mithril_stock * 40000:,} pts KvK",
                "faisable": True,
                "url": "/gear/",
            }
        )

    # =========================================================================
    # JOUR 5 : SPRINT FINAL — GOVERNOR GEAR, HERO GEAR (HAMMERS/WIDGETS) & RELIQUATS
    # =========================================================================
    from core.hero_engine import simuler_roadmap_widgets

    if hasattr(user, "heros") and user.heros.exists():
        bilan_h_j5 = construire_tableau_bord_heros(
            heros_qs=user.heros.all(),
            stocks={
                "widgets_generiques": inv_map.get("Coffres Widgets Arme Exclusive", 0),
            },
            gen_serveur_max=radar_gen["gen_actuelle"],
        )
        for ew in [x for x in bilan_h_j5.get("etapes_widgets", []) if x.get("faisable")][:2]:
            ameliorations[5].append(
                {
                    "titre": f"🗡️ Arme Exclusive {ew['hero']} : +{ew['de']} → +{ew['vers']} ({ew['cout_widgets']} widgets)",
                    "cout": f"+{ew['pts_kvk_j5']:,} pts KvK J5",
                    "faisable": True,
                    "url": "/heros/",
                }
            )

    
    tc_obj = (
        user.batiments.filter(nom__icontains="Centre-Ville").first()
        if hasattr(user, "batiments")
        else None
    )
    tc_niv = tc_obj.niveau_actuel if tc_obj else 30

    if (
        hasattr(user, "gov_gear")
        and user.gov_gear.exists()
        and hasattr(user, "quotas_gov_gear")
    ):
        q = user.quotas_gov_gear
        rm_gg = simuler_roadmap_gov_gear(
            list(user.gov_gear.values("piece", "classe", "palier_actuel")),
            {
                "satin": inv_map.get("Satin (Matériau Équipement)", 0),
                "threads": inv_map.get("Fils Dorés (Gilded Threads)", 0),
                "vision": inv_map.get("Visions d'Artisan (Artisan's Vision)", 0),
            },
            {
                "q100_sat_vis": q.q100_sat_vis,
                "q100_fil_vis": q.q100_fil_vis,
                "q100_sat_fil": q.q100_sat_fil,
                "q50_sat_vis": q.q50_sat_vis,
                "q50_fil_vis": q.q50_fil_vis,
                "q50_sat_fil": q.q50_sat_fil,
            },
            ratios,
            q.autoriser_echange_100,
            q.autoriser_urgence_50,
        )
        for r in [x for x in rm_gg if x.get("faisable")][:3]:
            ameliorations[5].append(
                {
                    "titre": f"🛡️ Gov Gear (Jour unique · 36 pts/pt) : {r.get('action', 'Amélioration pièce')}",
                    "cout": f"{r.get('satin_req', 0)} Satin · {r.get('threads_req', 0)} Fils · {r.get('vision_req', 0)} Visions",
                    "faisable": True,
                    "url": "/gear/",
                }
            )

    if hasattr(user, "hero_gear") and user.hero_gear.exists():
        rm_hg = simuler_roadmap_hero_gear(
            list(user.hero_gear.values()),
            {
                "xp_gear": inv_map.get("EXP d'Équipement Héros (Points)", 0),
                "hammers": inv_map.get("Forgehammer (Marteau de Forge)", 0),
                "mythic_gear": inv_map.get("Coffres Équipement Mythique Héros", 0),
                "mithril": inv_map.get("Mithril (Ascension Red Gear)", 0),
            },
            ratios,
            {"Défense": 1.3, "Attaque": 1.3, "PV (Santé)": 1.2, "Létalité": 1.2},
            pas_xp=5,
            tc_niveau=tc_niv,
            age_serveur=age_srv,
        )
        for r in [x for x in rm_hg if x.get("faisable")][:3]:
            lib = r.get("action") or f"{r.get('classe', '')} {r.get('piece', '')}"
            ameliorations[5].append(
                {
                    "titre": f"🗡️ Hero Gear (4 000 pts/Hammer) : {lib}",
                    "cout": f"{r.get('hammers_req', 0)} Forgehammers · {r.get('xp_req', 0):,} EXP",
                    "faisable": True,
                    "url": "/gear/",
                }
            )

    if acc_univ_min > 0:
        ameliorations[5].append(
            {
                "titre": f"⚡ Écouler vos Speedups Universels restants ({_formater_duree_heures(acc_univ_min)}) sur Recherche / Construction",
                "cout": f"Jusqu'à +{(acc_univ_min // 60) * 1800:,} pts KvK",
                "faisable": True,
                "url": "/recherches/",
            }
        )

    return ameliorations


@login_required
def kvk_planner(request):
    from core.hero_engine import evaluer_generation_serveur
    from core.roulette_engine import simuler_hero_roulette

    inv_map = {
        it.item: int(it.stock_actuel)
        for it in InventaireItem.objects.filter(joueur=request.user)
    }

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    gen_srv = evaluer_generation_serveur(age_srv)["gen_actuelle"]

    # Simulation précise de la Hero Roulette (3 tirages gratuits + packs x10 à 13 500 gemmes)
    gemmes_dispo = inv_map.get("Gemmes (Hero Roulette - 1500/tirage)", 0)
    sim_roulette = simuler_hero_roulette(gemmes_dispo=gemmes_dispo, gen_serveur=gen_srv)

    # Détection automatique du niveau Oration d'Olander du joueur
    olander_obj = (
        request.user.experts.filter(expert_id="olander", debloque=True).first()
        if hasattr(request.user, "experts")
        else None
    )
    olander_lvl = int(olander_obj.skill_1_niv) if olander_obj else 0

    from core.troop_engine import (
        detecter_jours_avant_kvk_j4,
        planifier_entrainement_kvk_j4,
    )

    decalage_srv = (
        int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0
    )

    # 1. Détection automatique de la date du prochain KvK Jour 4
    kvk_prog = (
        ProgrammationEvenementAlliance.objects.filter(
            type_event__icontains="kvk", date_fin__gte=timezone.now()
        )
        .order_by("date_debut")
        .first()
    )
    date_kvk_prog = kvk_prog.date_debut if kvk_prog else None
    if not date_kvk_prog:
        kvk_all = (
            EvenementAlliance.objects.filter(
                actif=True,
                categorie="KVK",
                date_heure_utc__gte=timezone.now() - timedelta(days=5),
            )
            .order_by("date_heure_utc")
            .first()
        )
        date_kvk_prog = kvk_all.date_heure_utc if kvk_all else None

    info_kvk_j4 = detecter_jours_avant_kvk_j4(
        age_serveur=age_srv,
        decalage_cycle=decalage_srv,
        date_kvk_debut_programme=date_kvk_prog,
    )

    # 2. Calcul du volume projeté à promouvoir le Jour 4 (caserne actuelle + production T-1)
    troupes_caserne_a_prom = (
        sum(int(t.qte_a_promouvoir or 0) for t in request.user.troupes.all())
        if hasattr(request.user, "troupes")
        else 0
    )
    tier_max_joueur = (
        max(
            (t.tier_actuel for t in request.user.troupes.all()),
            key=lambda x: int(x.replace("T", "")) if x.startswith("T") else 9,
            default="T10",
        )
        if hasattr(request.user, "troupes") and request.user.troupes.exists()
        else "T10"
    )
    vitesse_entrainement = float(
        getattr(request.user, "bonus_vitesse_entrainement", 120.0) or 120.0
    )

    plan_j4 = planifier_entrainement_kvk_j4(
        tier_cible=tier_max_joueur,
        bonus_vitesse_base_pct=vitesse_entrainement,
        ministre_education_j4=True,
        total_acc_dispo_min=inv_map.get("Accélérateurs Entraînement (min)", 0)
        + inv_map.get("Accélérateurs Universels (min)", 0),
        jours_avant_kvk_j4=info_kvk_j4["jours"],
        unites_deja_a_promouvoir=troupes_caserne_a_prom,
        olander_oration_lvl=olander_lvl,
    )

    # Injection automatique du total projeté dans le simulateur KvK
    troupes_a_prom = plan_j4["total_a_promouvoir_j4"]

    # Cumul des Coffres de Widgets génériques + Widgets nominatifs sur vos héros
    widgets_generiques = inv_map.get("Coffres Widgets Arme Exclusive", 0)
    widgets_nominatifs = (
        sum(int(getattr(h, "widgets_specifiques", 0) or 0) for h in request.user.heros.all())
        if hasattr(request.user, "heros")
        else 0
    )
    total_widgets_j5 = widgets_generiques + widgets_nominatifs

    stocks = {
        "truegold": inv_map.get("Truegold (Or Pur)", 0),
        "tempered_tg": inv_map.get("Tempered Truegold (TTG)", 0),
        "speedup_construction_1h": inv_map.get("Accélérateurs Construction (min)", 0)
        // 60,
        "speedup_general_1h": inv_map.get("Accélérateurs Universels (min)", 0) // 60,
        "charm_design": inv_map.get("Charm Design (Plan de Charme)", 0),
        "charm_guide": inv_map.get("Charm Guide (Guide de Charme)", 0),
        "roulette_spin": sim_roulette["max_spins_financables"],
        "mythic_hero_shard": inv_map.get("Éclats Héros Mythique (Or)", 0),
        "epic_hero_shard": inv_map.get("Éclats Héros Épique (Violet)", 0),
        "master_emblem": inv_map.get("Emblèmes d'Affinité Génériques", 0)
        + inv_map.get("Emblèmes d'Affinité Expert", 0),
        "master_manuscript": inv_map.get("Manuscrits d'Expert (Manuscripts)", 0),
        "speedup_research_1h": inv_map.get("Accélérateurs Recherche (min)", 0) // 60,
        "truegold_dust": inv_map.get("Truegold Dust (War Academy T11)", 0),
        "adv_taming_mark": inv_map.get(
            "Marques de Dressage Avancées (Advanced Marks)", 0
        ),
        "common_taming_mark": inv_map.get(
            "Marques de Dressage Communes (Common Marks)", 0
        ),
        "pet_adv_materials": inv_map.get("Manuels de Croissance (Growth Manuals)", 0)
        + inv_map.get("Potions Nutritives (Nutrient Potions)", 0),
        "troops_to_promote": troupes_a_prom,
        "speedup_training_1h": inv_map.get("Accélérateurs Entraînement (min)", 0) // 60,
        "mithril": inv_map.get("Mithril (Ascension Red Gear)", 0),
        "artisan_vision": inv_map.get("Visions d'Artisan (Artisan's Vision)", 0),
        "gilded_threads": inv_map.get("Fils Dorés (Gilded Threads)", 0),
        "forgehammer": inv_map.get("Forgehammer (Marteau de Forge)", 0),
        "exclusive_widget": total_widgets_j5,
    }

    objectifs_custom = {}
    if request.method == "POST":
        if "olander_lvl" in request.POST:
            olander_lvl = max(0, min(10, int(request.POST.get("olander_lvl") or 0)))
        for j in JOURS_KVK_PREP:
            num_j = j["jour"]
            if f"obj_j{num_j}" in request.POST:
                objectifs_custom[num_j] = max(
                    10_000, int(request.POST.get(f"obj_j{num_j}") or 200_000)
                )
            for item in j["items_cibles"]:
                slug = item["slug"]
                if f"qte_{slug}" in request.POST:
                    stocks[slug] = max(0, int(request.POST.get(f"qte_{slug}") or 0))

    simulation = simuler_points_kvk_joueur(
        stocks,
        olander_oration_lvl=olander_lvl,
        objectifs_custom=objectifs_custom,
    )
    ameliorations_par_jour = _generer_ameliorations_kvk_par_jour(request.user, inv_map)
    for j_dict in simulation["jours"]:
        j_dict["ameliorations"] = ameliorations_par_jour.get(j_dict["jour"], [])

    return render(
        request,
        "events/kvk.html",
        {
            "simulation": simulation,
            "sim_roulette": sim_roulette,
            "est_officier": _est_officier(request.user),
            "plan_j4": plan_j4,
            "info_kvk_j4": info_kvk_j4,
        },
    )


@login_required
def matrice_synergies_events(request):
    maintenant = timezone.now()
    fenetre_prepa = maintenant + timedelta(hours=24)
    filtre_prets = request.GET.get("prets") == "1"

    events_actifs = []
    slugs_actifs = set()
    for evt_a in EvenementAlliance.objects.filter(
        actif=True, date_heure_utc__lte=fenetre_prepa
    ):
        duree = max(1, int(evt_a.duree_jours or 1))
        if evt_a.date_heure_utc + timedelta(days=duree, hours=6) >= maintenant:
            events_actifs.append(evt_a)
            if evt_a.outil_slug:
                slugs_actifs.add(evt_a.outil_slug)

    inv_dict = {
        it.item: it.stock_actuel
        for it in InventaireItem.objects.filter(joueur=request.user)
    }
    besoins_rm, details_rm = _extraire_plan_avancement_joueur(request.user, inv_dict)
    matrice = construire_matrice_synergies(
        inventaire_dict=inv_dict,
        besoins_rm=besoins_rm,
        details_rm=details_rm,
        events_actifs_slugs=slugs_actifs,
        uniquement_prets=filtre_prets,
    )

    return render(
        request,
        "events/synergies.html",
        {
            "matrice": matrice,
            "events_actifs": events_actifs,
            "filtre_prets": filtre_prets,
        },
    )


@login_required
def simulateur_mystic_divination(request):
    """Simulateur Mystic Divination : choix du Wish Reward selon l'objectif & décision Reset vs Continuer."""
    inv_dict = {
        it.item: it.stock_actuel
        for it in InventaireItem.objects.filter(joueur=request.user)
    }
    besoins_rm, _ = _extraire_plan_avancement_joueur(request.user, inv_dict)

    # Récupère le stock de Jetons de Fortune s'il existe dans l'inventaire
    stock_jetons_inv = inv_dict.get("Jetons de Fortune (Fortune Tokens)", 0)

    params = {
        "jetons_disponibles": stock_jetons_inv,
        "cartes_retournees": 0,
        "wish_trouve": False,
        "multiplicateur_actif": 1,
        "cartes_haute_valeur_restantes": 1,
        "jetons_deja_depenses_event": 0,
        "objectif_joueur": "AUTO",
    }

    if request.method == "POST":
        params = {
            "jetons_disponibles": max(
                0, int(request.POST.get("jetons_disponibles") or 0)
            ),
            "cartes_retournees": max(
                0, min(10, int(request.POST.get("cartes_retournees") or 0))
            ),
            "wish_trouve": request.POST.get("wish_trouve") == "on",
            "multiplicateur_actif": max(
                1, int(request.POST.get("multiplicateur_actif") or 1)
            ),
            "cartes_haute_valeur_restantes": max(
                0, min(9, int(request.POST.get("cartes_haute_valeur_restantes") or 0))
            ),
            "jetons_deja_depenses_event": max(
                0, int(request.POST.get("jetons_deja_depenses_event") or 0)
            ),
            "objectif_joueur": request.POST.get("objectif_joueur", "AUTO"),
        }

        # Sauvegarde optionnelle du stock de Jetons de Fortune dans l'inventaire
        if request.POST.get("sauvegarder_jetons") == "on":
            InventaireItem.objects.update_or_create(
                joueur=request.user,
                item="Jetons de Fortune (Fortune Tokens)",
                defaults={
                    "categorie": "Événements",
                    "stock_actuel": params["jetons_disponibles"],
                },
            )
            messages.success(
                request,
                f"🔮 Stock de {params['jetons_disponibles']} Jetons de Fortune enregistré dans votre inventaire.",
            )

    analyse = analyser_plateau_mystic_divination(
        **params,
        inventaire_dict=inv_dict,
        besoins_roadmap=besoins_rm,
    )

    return render(
        request,
        "events/mystic_divination.html",
        {
            "params": params,
            "analyse": analyse,
            "est_officier": _est_officier(request.user),
        },
    )


LABELS_CATEGORIES_ACHATS = {
    "mythic_gear": ("⚔️ Équipement Héros", "Ascension Mythique & Mastery"),
    "mithril": ("⚔️ Équipement Héros", "Ascension Rouge (Red Gear)"),
    "hammers": ("⚔️ Équipement Héros", "Forge / Maîtrise"),
    "vision": ("🛡️ Équipement Gouverneur", "Paliers Mythiques Gov Gear"),
    "threads": ("🛡️ Équipement Gouverneur", "Amélioration Gov Gear"),
    "satin": ("🛡️ Équipement Gouverneur", "Matériau de base Gov Gear"),
    "designs": ("💎 Charmes Gouverneur", "Plans & Guides de Charme"),
    "secrets": ("💎 Charmes Gouverneur", "Charmes Niv. 12+"),
    "hero_shards": ("👑 Héros & Widgets", "Étoiles & Compétences (Seuil 4⭐)"),
    "truegold": ("🏰 Bâtiments Truegold", "Paliers TG1–TG8"),
    "masters": ("🎓 Maîtres & Experts", "Portes d'Affinité & Manuscrits"),
    "food": ("🐾 Familiers", "Paliers & Gatekeepers Familiers"),
    "adv_marks": ("🐾 Familiers", "Raffinage Familiers"),
    "tp_avance": ("🗺️ Tactique", "Stock de sécurité KvK / Bear"),
    "accel": ("🔬 Recherche & Croissance", "Accélérateurs Académie / KvK"),
}


def _deduire_cle_ressource_boutique(ressource_obj) -> str:
    """Identifie le pilier de progression associé à un article de boutique."""
    if ressource_obj.cle_deficit:
        return ressource_obj.cle_deficit
    nom = ressource_obj.nom_ressource.lower()
    if "mithril" in nom:
        return "mithril"
    if "forgehammer" in nom or "marteau" in nom:
        return "hammers"
    if "mythique" in nom or "mythic" in nom or "exclusif" in nom or "widget" in nom:
        return "mythic_gear"
    if "vision" in nom:
        return "vision"
    if "fils" in nom or "thread" in nom:
        return "threads"
    if "satin" in nom:
        return "satin"
    if "secret" in nom or "joyau" in nom:
        return "secrets"
    if "charme" in nom or "charm" in nom:
        return "designs"
    if "éclat" in nom or "eclat" in nom or "shard" in nom:
        return "hero_shards"
    if "truegold" in nom or "cristal de feu" in nom or "or pur" in nom:
        return "truegold"
    if "manuscrit" in nom or "emblème" in nom or "embleme" in nom:
        return "masters"
    if "marque" in nom or "mark" in nom:
        return "adv_marks"
    if (
        "dressage" in nom
        or "pet" in nom
        or "familier" in nom
        or "sérum" in nom
        or "serum" in nom
    ):
        return "food"
    if "téléporteur" in nom or "teleport" in nom:
        return "tp_avance"
    if "accélérateur" in nom or "accelerateur" in nom or "speedup" in nom:
        return "accel"
    return ""


def _calculer_achats_optimises_joueur(user, inv_dict: dict) -> list[dict]:
    from core.building_engine import construire_tableau_bord_batiments
    from core.hero_engine import (
        construire_tableau_bord_heros,
        evaluer_generation_serveur,
    )
    from core.pet_engine import construire_tableau_bord_pets

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    gen_info = evaluer_generation_serveur(age_srv)
    gen_max = gen_info["gen_actuelle"]

    tc_obj = (
        user.batiments.filter(nom__icontains="Centre-Ville").first()
        if hasattr(user, "batiments")
        else None
    )
    tc_niv = tc_obj.niveau_actuel if tc_obj else 30

    ratios = {
        "Infanterie": getattr(user, "ratio_infanterie", 34),
        "Cavalerie": getattr(user, "ratio_cavalerie", 33),
        "Archers": getattr(user, "ratio_archers", 33),
    }

    stock_vision = inv_dict.get("Visions d'Artisan (Artisan's Vision)", 0)
    stock_threads = inv_dict.get("Fils Dorés (Gilded Threads)", 0)
    stock_satin = inv_dict.get("Satin (Matériau Équipement)", 0)
    stock_hammers = inv_dict.get("Forgehammer (Marteau de Forge)", 0)
    stock_mythic_gear = inv_dict.get("Coffres Équipement Mythique Héros", 0)
    stock_mithril = inv_dict.get("Mithril (Ascension Red Gear)", 0)
    stock_designs = inv_dict.get("Charm Design (Plan de Charme)", 0)
    stock_secrets = inv_dict.get("Charm Secret (Joyau de Charme)", 0)

    manques = {
        "mythic_gear": max(0, 2 - stock_mythic_gear),
        "mithril": max(0, 10 - stock_mithril)
        if (tc_niv >= 30 and age_srv >= 40)
        else 0,
        "hammers": max(0, 40 - stock_hammers),
        "vision": 0,
        "threads": 0,
        "satin": 0,
        "designs": max(0, 20 - stock_designs),
        "secrets": max(0, 10 - stock_secrets),
        "hero_shards": max(0, 150 - inv_dict.get("Éclats Héros Mythique (Or)", 0)),
        "truegold": max(0, 300 - inv_dict.get("Truegold (Or Pur)", 0))
        if (tc_niv >= 28 or age_srv >= 65)
        else 0,
        "masters": max(0, 50 - inv_dict.get("Emblèmes d'Affinité Expert", 0))
        if age_srv >= 95
        else 0,
        "food": max(0, 5000 - inv_dict.get("Nourriture de Familier (Pet Food)", 0))
        if age_srv >= 55
        else 0,
        "adv_marks": max(
            0, 15 - inv_dict.get("Marques de Dressage Avancées (Advanced Marks)", 0)
        )
        if age_srv >= 55
        else 0,
        "tp_avance": max(0, 6 - inv_dict.get("Téléporteur Avancé", 0)),
        "accel": max(0, 3000 - inv_dict.get("Accélérateurs Universels (min)", 0)),
        "widgets": 0,
    }
    raisons_specifiques = {}

    heros_joueur_map = {}
    rarete_par_nom = {
        h["nom"].strip().lower(): h.get("rarete", "Mythique")
        for h in CATALOGUE_37_HEROS
    }
    etapes_mythiques = []
    etapes_epiques = []

    # 1. Analyse Roadmap Governor Gear (les 6 prochaines étapes cumulent les besoins réels)
    if (
        hasattr(user, "gov_gear")
        and user.gov_gear.exists()
        and hasattr(user, "quotas_gov_gear")
    ):
        q = user.quotas_gov_gear
        rm_gg = simuler_roadmap_gov_gear(
            list(user.gov_gear.values("piece", "classe", "palier_actuel")),
            {"satin": stock_satin, "threads": stock_threads, "vision": stock_vision},
            {
                "q100_sat_vis": q.q100_sat_vis,
                "q100_fil_vis": q.q100_fil_vis,
                "q100_sat_fil": q.q100_sat_fil,
                "q50_sat_vis": q.q50_sat_vis,
                "q50_fil_vis": q.q50_fil_vis,
                "q50_sat_fil": q.q50_sat_fil,
            },
            ratios,
            q.autoriser_echange_100,
            q.autoriser_urgence_50,
        )
        cumul_vis, cumul_thr, cumul_sat = 0, 0, 0
        prochaine_piece = ""
        for step in rm_gg[:6]:
            cumul_vis += int(step.get("vision_req", 0))
            cumul_thr += int(step.get("threads_req", 0))
            cumul_sat += int(step.get("satin_req", 0))
            if not prochaine_piece and not step.get("faisable"):
                prochaine_piece = step.get("action", "Prochain palier Gov Gear")

        if cumul_vis > stock_vision:
            manques["vision"] = cumul_vis - stock_vision
            raisons_specifiques["vision"] = (
                f"Gov Gear : manque ~{manques['vision']} Visions ({prochaine_piece or 'paliers suivants'})"
            )
        if cumul_thr > stock_threads:
            manques["threads"] = cumul_thr - stock_threads
            raisons_specifiques["threads"] = (
                f"Gov Gear : manque ~{manques['threads']} Fils Dorés ({prochaine_piece or 'paliers suivants'})"
            )
        if cumul_sat > stock_satin:
            manques["satin"] = cumul_sat - stock_satin

    # 2. Analyse Roadmap Hero Gear
    if hasattr(user, "hero_gear") and user.hero_gear.exists():
        rm_hg = simuler_roadmap_hero_gear(
            list(user.hero_gear.values()),
            {
                "xp_gear": inv_dict.get("EXP d'Équipement Héros (Points)", 0),
                "hammers": stock_hammers,
                "mythic_gear": stock_mythic_gear,
                "mithril": stock_mithril,
            },
            ratios,
            {"Défense": 1.3, "Attaque": 1.3, "PV (Santé)": 1.2, "Létalité": 1.2},
            pas_xp=5,
            tc_niveau=tc_niv,
            age_serveur=age_srv,
        )
        cumul_ham = sum(int(s.get("hammers_req", 0)) for s in rm_hg[:6])
        if cumul_ham > stock_hammers:
            manques["hammers"] = cumul_ham - stock_hammers
            raisons_specifiques["hammers"] = (
                f"Hero Gear : manque ~{manques['hammers']} Forgehammers sur les prochains paliers"
            )

    # 3. Analyse Héros (strictement séparée entre Mythiques et Épiques)
    heros_joueur_map = {}
    rarete_par_nom = {
        h["nom"].strip().lower(): h.get("rarete", "Mythique")
        for h in CATALOGUE_37_HEROS
    }
    etapes_epiques = []

    if hasattr(user, "heros") and user.heros.exists():
        for h in user.heros.all():
            heros_joueur_map[h.nom.strip().lower()] = h

        bilan_h = construire_tableau_bord_heros(
            user.heros.all(),
            {
                "eclats_or": inv_dict.get("Éclats Héros Mythique (Or)", 0),
                "eclats_violet": inv_dict.get("Éclats Héros Épique (Violet)", 0),
            },
            gen_serveur_max=gen_max,
        )

        if etapes_mythiques:
            top_m = etapes_mythiques[0]
            raisons_specifiques["hero_shards"] = (
                f"{top_m['hero']} → {top_m['vers']}⭐ (éclats mythiques)"
            )

        etapes_epiques = [
            et
            for et in bilan_h["etapes"]
            if "épique"
            in rarete_par_nom.get(str(et.get("hero", "")).strip().lower(), "").lower()
        ]

        if etapes_mythiques:
            top_m = etapes_mythiques[0]
            raisons_specifiques["hero_shards"] = (
                f"{top_m['hero']} → {top_m['vers']}⭐ (éclats mythiques)"
            )
        # Calcul du déficit réel en Widgets d'Arme Exclusive (paliers pairs +2/+4/+6 sur héros actifs)
        from core.hero_engine import simuler_roadmap_widgets

        widgets_gen = inv_dict.get("Coffres Widgets Arme Exclusive", 0)
        bilan_h_w = construire_tableau_bord_heros(
            user.heros.all(),
            {"widgets_generiques": widgets_gen},
            gen_serveur_max=gen_max,
        )
        cumul_w_req = sum(int(w.get("gen_requis", 0)) for w in bilan_h_w.get("etapes_widgets", [])[:4])
        if cumul_w_req > 0:
            manques["widgets"] = cumul_w_req
            top_w = bilan_h_w["etapes_widgets"][0]
            raisons_specifiques["widgets"] = (
                f"Arme {top_w['hero']} (+{top_w['de']} ➡️ +{top_w['vers']}) : manque {cumul_w_req} widgets"
            )

    # 4. Analyse Bâtiments Truegold & Familiers
    if hasattr(user, "batiments") and user.batiments.exists():
        bilan_b = construire_tableau_bord_batiments(
            user.batiments.all(), {"truegold": inv_dict.get("Truegold (Or Pur)", 0)}
        )
        for rm in bilan_b["roadmap"][:2]:
            if "Manque" in rm.get("statut", ""):
                manques["truegold"] += 200
                raisons_specifiques["truegold"] = f"{rm['batiment']} : {rm['action']}"

        if hasattr(user, "pets") and user.pets.exists() and age_srv >= 55:
            bilan_p = construire_tableau_bord_pets(
                user.pets.all(), {}, age_serveur=age_srv
            )
            if bilan_p["alertes_gatekeepers"]:
                manques["food"] += 5000
                raisons_specifiques["food"] = bilan_p["alertes_gatekeepers"][0]

    noms_heros_catalogue = [h["nom"] for h in CATALOGUE_37_HEROS]

    def _detecter_hero_nominatif(nom_article: str) -> str | None:
        nom_low = nom_article.lower()
        if any(w in nom_low for w in ("mythique", "épique", "epique", "rare")):
            return None
        for nom_h in noms_heros_catalogue:
            if re.search(rf"\b{re.escape(nom_h.lower())}\b", nom_low):
                return nom_h
        return None

    # 5. Évaluation de toutes les offres de boutique
    recommandations = []
    qs_ressources = RessourceBoutiqueEvenement.objects.filter(
        disponible=True, boutique__actif=True
    ).select_related("boutique")

    for r in qs_ressources:
        cle = _deduire_cle_ressource_boutique(r)
        if not cle:
            continue
        if cle == "mithril" and (tc_niv < 30 or age_srv < 40):
            continue
        if cle == "truegold" and tc_niv < 28 and age_srv < 65:
            continue

        solde = inv_dict.get(r.boutique.nom_monnaie, 0)
        prix = max(1, r.cout_monnaie)
        max_solde = solde // prix
        achetables = (
            min(max_solde, r.limite_achat_max) if r.limite_achat_max > 0 else max_solde
        )

        cat_label, sous_titre = LABELS_CATEGORIES_ACHATS.get(
            cle, ("🎯 Progression", "")
        )
        manque_val = manques.get(cle, 0)
        raison_detail = raisons_specifiques.get(cle) or r.condition or sous_titre
        score_item = r.score_base
        nom_low = r.nom_ressource.lower()

        if cle == "hero_shards":
            if "épique" in nom_low or "violet" in nom_low:
                if etapes_epiques:
                    top_e = etapes_epiques[0]
                    manque_val = int(top_e.get("manque", 0))
                    raison_detail = (
                        f"{top_e['hero']} → {top_e['vers']}⭐ (éclats épiques)"
                    )
                else:
                    manque_val = 0

            elif "rare" in nom_low or "bleu" in nom_low:
                manque_val = 0
            else:
                hero_cible = _detecter_hero_nominatif(r.nom_ressource)
                if hero_cible:
                    h_obj = heros_joueur_map.get(hero_cible.lower())
                    if not h_obj or not h_obj.actif or float(h_obj.etoiles) >= 4.0:
                        manque_val = 0
                    else:
                        manque_val = int((4.0 - float(h_obj.etoiles)) * 80)
                        raison_detail = (
                            f"{hero_cible} : {h_obj.etoiles:.1f}⭐ → 4.0⭐ (nominatif)"
                        )

        est_urgent = manque_val > 0
        if not est_urgent:
            continue

        score = score_item + 25 + (15 if achetables > 0 else 0)
        recommandations.append(
            {
                "ressource": r,
                "boutique": r.boutique,
                "cle": cle,
                "categorie_label": cat_label,
                "sous_titre": raison_detail,
                "solde_dispo": solde,
                "achetables": achetables,
                "manque_estime": manque_val,
                "est_urgent": True,
                "score": score,
            }
        )

    recommandations.sort(
        key=lambda x: (-x["score"], -x["achetables"], x["ressource"].cout_monnaie)
    )
    return recommandations


@login_required
def hero_roulette_planner(request):
    from core.hero_engine import evaluer_generation_serveur
    from core.roulette_engine import simuler_hero_roulette

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    gen_srv = evaluer_generation_serveur(age_srv)["gen_actuelle"]

    inv_gemmes = (
        InventaireItem.objects.filter(
            joueur=request.user, item="Gemmes (Hero Roulette - 1500/tirage)"
        )
        .values_list("stock_actuel", flat=True)
        .first()
        or 0
    )

    gemmes = int(inv_gemmes)
    jours_gratuits = 3
    nb_spins_cible = None

    if request.method == "POST":
        gemmes = max(0, int(request.POST.get("gemmes_dispo") or gemmes))
        jours_gratuits = max(0, min(3, int(request.POST.get("jours_gratuits") or 3)))
        if request.POST.get("nb_spins_cible"):
            nb_spins_cible = max(1, min(300, int(request.POST.get("nb_spins_cible"))))

    sim = simuler_hero_roulette(
        gemmes_dispo=gemmes,
        gen_serveur=gen_srv,
        jours_gratuits=jours_gratuits,
        nb_spins_cible=nb_spins_cible,
    )

    return render(
        request,
        "events/roulette.html",
        {
            "sim": sim,
            "est_officier": _est_officier(request.user),
        },
    )


@login_required
def officer_project_planner(request):
    from django.utils import timezone

    from core.hero_engine import (
        construire_tableau_bord_heros,
        evaluer_generation_serveur,
    )
    from core.officer_project_engine import simuler_officer_project
    from core.troop_engine import construire_tableau_bord_troupes

    inv_map = {
        it.item: int(it.stock_actuel)
        for it in InventaireItem.objects.filter(joueur=request.user)
    }

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    radar_gen = evaluer_generation_serveur(age_srv)

    tc_obj = (
        request.user.batiments.filter(nom__icontains="Centre-Ville").first()
        if hasattr(request.user, "batiments")
        else None
    )
    tc_niv = tc_obj.niveau_actuel if tc_obj else 30

    ratios = {
        "Infanterie": getattr(request.user, "ratio_infanterie", 34),
        "Cavalerie": getattr(request.user, "ratio_cavalerie", 33),
        "Archers": getattr(request.user, "ratio_archers", 33),
    }

    type_defaut = 2 if timezone.now().weekday() in (6, 0) else 1
    type_choisi = int(request.GET.get("type") or type_defaut)

    stocks = {
        "mithril": inv_map.get("Mithril (Ascension Red Gear)", 0),
        "widget": inv_map.get("Coffres Équipement Mythique Héros", 0),
        "forgehammer": inv_map.get("Forgehammer (Marteau de Forge)", 0),
        "charm_score": inv_map.get("Charm Design (Plan de Charme)", 0)
        + inv_map.get("Charm Guide (Guide de Charme)", 0),
        "troops_t10_h": inv_map.get("Accélérateurs Entraînement (min)", 0) // 60,
        "mythic_shard": inv_map.get("Éclats Héros Mythique (Or)", 0),
        "epic_shard": inv_map.get("Éclats Héros Épique (Violet)", 0),
        "rare_shard": inv_map.get("Éclats Héros Rare (Bleu)", 0),
        "gov_gear_score": inv_map.get("Visions d'Artisan (Artisan's Vision)", 0)
        + (inv_map.get("Fils Dorés (Gilded Threads)", 0) // 10),
    }

    objectif_custom = None
    if request.method == "POST":
        type_choisi = int(request.POST.get("type_event") or type_choisi)
        if request.POST.get("objectif_4_coffres"):
            objectif_custom = max(10_000, int(request.POST.get("objectif_4_coffres")))
        for k in list(stocks.keys()):
            if f"qte_{k}" in request.POST:
                stocks[k] = max(0, int(request.POST.get(f"qte_{k}") or 0))

    sim = simuler_officer_project(
        stocks, type_event=type_choisi, objectif_custom=objectif_custom
    )

    # --- ASSOCIATION DES DÉPENSES AUX ACTIONS CONCRÈTES DU JOUEUR ---
    actions_par_slug = {
        "gov_gear_score": [],
        "forgehammer": [],
        "widget": [],
        "mithril": [],
        "charm_score": [],
        "mythic_shard": [],
        "epic_shard": [],
        "rare_shard": [],
        "troops_t10_h": [],
    }

    # 1. Governor Gear
    if (
        hasattr(request.user, "gov_gear")
        and request.user.gov_gear.exists()
        and hasattr(request.user, "quotas_gov_gear")
    ):
        q = request.user.quotas_gov_gear
        rm_gg = simuler_roadmap_gov_gear(
            list(request.user.gov_gear.values("piece", "classe", "palier_actuel")),
            {
                "satin": inv_map.get("Satin (Matériau Équipement)", 0),
                "threads": inv_map.get("Fils Dorés (Gilded Threads)", 0),
                "vision": inv_map.get("Visions d'Artisan (Artisan's Vision)", 0),
            },
            {
                "q100_sat_vis": q.q100_sat_vis,
                "q100_fil_vis": q.q100_fil_vis,
                "q100_sat_fil": q.q100_sat_fil,
                "q50_sat_vis": q.q50_sat_vis,
                "q50_fil_vis": q.q50_fil_vis,
                "q50_sat_fil": q.q50_sat_fil,
            },
            ratios,
            q.autoriser_echange_100,
            q.autoriser_urgence_50,
        )
        for r in [x for x in rm_gg if x.get("faisable")][:4]:
            actions_par_slug["gov_gear_score"].append(
                {
                    "titre": f"🛡️ {r.get('action', 'Amélioration Gov Gear')}",
                    "cout": f"{r.get('satin_req', 0)} Satin · {r.get('threads_req', 0)} Fils · {r.get('vision_req', 0)} Visions",
                    "url": "/gear/",
                }
            )

    # 2. Hero Gear (Forgehammers, Widgets & Mithril)
    if hasattr(request.user, "hero_gear") and request.user.hero_gear.exists():
        rm_hg = simuler_roadmap_hero_gear(
            list(request.user.hero_gear.values()),
            {
                "xp_gear": inv_map.get("EXP d'Équipement Héros (Points)", 0),
                "hammers": stocks["forgehammer"],
                "mythic_gear": stocks["widget"],
                "mithril": stocks["mithril"],
            },
            ratios,
            {"Défense": 1.3, "Attaque": 1.3, "PV (Santé)": 1.2, "Létalité": 1.2},
            pas_xp=5,
            tc_niveau=tc_niv,
            age_serveur=age_srv,
        )
        for r in [x for x in rm_hg if x.get("faisable")][:5]:
            lib = r.get("action") or f"{r.get('classe', '')} {r.get('piece', '')}"
            ham_req = int(r.get("hammers_req", 0))
            mit_req = int(r.get("mithril_req", 0))
            if ham_req > 0:
                actions_par_slug["forgehammer"].append(
                    {
                        "titre": f"🗡️ {lib}",
                        "cout": f"{ham_req} Forgehammers (+{ham_req * 6000:,} pts)",
                        "url": "/gear/",
                    }
                )
            if mit_req > 0:
                actions_par_slug["mithril"].append(
                    {
                        "titre": f"✨ Ascension {lib}",
                        "cout": f"{mit_req} Mithril (+{mit_req * 60000:,} pts)",
                        "url": "/gear/",
                    }
                )

    # 3. Governor Charms
    if hasattr(request.user, "charmes") and request.user.charmes.exists():
        rm_ch = simuler_roadmap_charmes(
            list(request.user.charmes.values("piece", "classe", "slot_num", "niveau")),
            {
                "guides": inv_map.get("Charm Guide (Guide de Charme)", 0),
                "designs": inv_map.get("Charm Design (Plan de Charme)", 0),
                "secrets": inv_map.get("Charm Secret (Joyau de Charme)", 0),
            },
            ratios,
        )
        for r in [x for x in rm_ch if x.get("faisable")][:4]:
            actions_par_slug["charm_score"].append(
                {
                    "titre": f"💎 {r.get('action', 'Amélioration Charme')}",
                    "cout": f"{r.get('guides', 0)} Guides · {r.get('designs', 0)} Plans · {r.get('secrets', 0)} Secrets",
                    "url": "/gear/",
                }
            )

    # 4. Héros (Mythiques, Épiques, Rares)
    if hasattr(request.user, "heros") and request.user.heros.exists():
        rarete_map = {
            h["nom"].strip().lower(): h.get("rarete", "Mythique").lower()
            for h in CATALOGUE_37_HEROS
        }
        bilan_h = construire_tableau_bord_heros(
            heros_qs=request.user.heros.all(),
            stocks={
                "eclats_or": stocks["mythic_shard"],
                "eclats_violet": stocks["epic_shard"],
                "eclats_bleu": stocks["rare_shard"],
            },
            gen_serveur_max=radar_gen["gen_actuelle"],
        )
        for et in [x for x in bilan_h.get("etapes", []) if x.get("faisable")]:
            h_nom = str(et.get("hero", ""))
            rar = rarete_map.get(h_nom.strip().lower(), "mythique")
            cout_ec = int(
                et.get("cout") or et.get("cout_eclats") or et.get("eclats_req") or 0
            )
            item_h = {
                "titre": f"👑 {h_nom} : {et.get('de', '')}⭐ → {et.get('vers', '')}⭐",
                "cout": f"{cout_ec} éclats",
                "url": "/heros/",
            }
            if "épique" in rar:
                actions_par_slug["epic_shard"].append(item_h)
            elif "rare" in rar:
                actions_par_slug["rare_shard"].append(item_h)
            else:
                actions_par_slug["mythic_shard"].append(item_h)

    # 5. Troupes (Promotions & Entraînement)
    if hasattr(request.user, "troupes") and request.user.troupes.exists():
        bilan_trp = construire_tableau_bord_troupes(
            troupes_qs=request.user.troupes.all(),
            stocks={"accel_entrainement": stocks["troops_t10_h"] * 60},
            gen_serveur=radar_gen["gen_actuelle"],
        )
        for caserne in bilan_trp.get("casernes", []):
            qte_p = int(caserne.get("qte_a_promouvoir") or 0)
            if qte_p > 0:
                actions_par_slug["troops_t10_h"].append(
                    {
                        "titre": f"⚔️ Promouvoir {qte_p:,} {caserne.get('classe', '')} ({caserne.get('tier_actuel', '')} → {caserne.get('tier_cible', 'T10')})",
                        "cout": f"⏱️ {caserne.get('temps_promo_txt', 'Prêt')}",
                        "url": "/troupes/",
                    }
                )
        if stocks["troops_t10_h"] > 0:
            actions_par_slug["troops_t10_h"].append(
                {
                    "titre": f"🪖 Entraîner des T10/T11 avec {stocks['troops_t10_h']}h de speedups (Ministre Éducation +50%)",
                    "cout": f"+{stocks['troops_t10_h'] * 1050:,} pts",
                    "url": "/troupes/",
                }
            )

    # Rattache les actions concrètes à chaque ligne du tableau ET au Plan Minimal
    for l in sim["lignes"]:
        l["actions_concretes"] = actions_par_slug.get(l["slug"], [])[:4]

    if "plan_minimal" in sim:
        for pl in sim["plan_minimal"]["lignes"]:
            pl["actions_concretes"] = actions_par_slug.get(pl["slug"], [])[:3]

    return render(
        request,
        "events/officer_project.html",
        {
            "sim": sim,
            "est_officier": _est_officier(request.user),
        },
    )

@login_required
def sog_planner(request):
    """Planificateur Strongest Governor (7 Jours) avec Arbitrage ROI / Reconstitution avant KvK."""
    from apps.accounts.models import HistoriqueStockRessource, InventaireItem
    from apps.alliance.models import ConfigurationServeur
    from core.sog_engine import JOURS_SOG_7, simuler_plan_sog_7_jours
    from core.troop_engine import detecter_jours_avant_kvk_j4

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    decalage_srv = (
        int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0
    )

    info_kvk = detecter_jours_avant_kvk_j4(
        age_serveur=age_srv, decalage_cycle=decalage_srv
    )
    jours_avant_kvk_j1 = max(0, info_kvk["jours"] - 3)

    inv_qs = InventaireItem.objects.filter(joueur=request.user)
    inv_map = {it.item: it.stock_actuel for it in inv_qs}

    troupes_a_prom = (
        sum(int(t.qte_a_promouvoir or 0) for t in request.user.troupes.all())
        if hasattr(request.user, "troupes")
        else 0
    )

    inv_qs = request.user.inventaire_items.all()
    inv_map = {it.item: it.stock_actuel for it in inv_qs}

    def _stock_par_mots(*mots_cles) -> int:
        total = 0
        for nom_it, qte in inv_map.items():
            nom_l = nom_it.lower()
            if all(m.lower() in nom_l for m in mots_cles):
                total += int(qte or 0)
        return total

    troupes_a_prom = (
        sum(int(t.qte_a_promouvoir or 0) for t in request.user.troupes.all())
        if hasattr(request.user, "troupes")
        else 0
    )
    widgets_nom = (
        sum(int(getattr(h, "widgets_specifiques", 0) or 0) for h in request.user.heros.all())
        if hasattr(request.user, "heros")
        else 0
    )

    stocks = {
        "truegold": inv_map.get("Truegold (Or Pur)") or _stock_par_mots("truegold", "or pur"),
        "tempered_tg": inv_map.get("Tempered Truegold (TTG)") or _stock_par_mots("tempered"),
        "accel_const": inv_map.get("Accélérateurs Construction (min)") or _stock_par_mots("construction", "min"),
        "hero_shards_mythic": inv_map.get("Éclats Héros Mythique (Or)") or _stock_par_mots("éclats", "mythique"),
        "hero_shards_epic": inv_map.get("Éclats Héros Épique (Violet)") or _stock_par_mots("éclats", "épique"),
        "roulette_spins": (inv_map.get("Gemmes (Hero Roulette - 1500/tirage)") or _stock_par_mots("gemmes")) // 1500,
        "exclusive_widget": (inv_map.get("Coffres Widgets Arme Exclusive") or _stock_par_mots("widget")) + widgets_nom,
        "troops_promoted": troupes_a_prom,
        "troops_trained": (inv_map.get("Accélérateurs Entraînement (min)") or _stock_par_mots("entraînement", "min")) // 2,
        "accel_train": inv_map.get("Accélérateurs Entraînement (min)") or _stock_par_mots("entraînement", "min"),
        "gather_food_wood": 40,
        "gather_stone": 30,
        "gather_iron": 30,
        "accel_tech": inv_map.get("Accélérateurs Recherche (min)") or _stock_par_mots("recherche", "min"),
        "pet_adv_marks": inv_map.get("Marques de Dressage Avancées (Advanced Marks)") or _stock_par_mots("advanced", "marks") + _stock_par_mots("wild marks"),
        "pet_manuals": inv_map.get("Manuels de Croissance (Growth Manuals)") or _stock_par_mots("manuels"),
        "pet_medallions": inv_map.get("Médaillons de Promotion (Promotion Medallions)") or _stock_par_mots("médaillons"),
        "forgehammer": inv_map.get("Forgehammer (Marteau de Forge)") or _stock_par_mots("forgehammer"),
        "mithril": inv_map.get("Mithril (Ascension Red Gear)") or _stock_par_mots("mithril"),
        "charm_design": (inv_map.get("Charm Design (Plan de Charme)") or _stock_par_mots("charm design")) * 15,
        "gov_vision": inv_map.get("Visions d'Artisan (Artisan's Vision)") or _stock_par_mots("vision"),
        "sprint_accel_all": inv_map.get("Accélérateurs Universels (min)") or _stock_par_mots("universels", "min"),
        "sprint_tg": inv_map.get("Truegold (Or Pur)") or _stock_par_mots("truegold", "or pur"),
        "sprint_troops": troupes_a_prom,
    }


    mode_allocation = (
        request.GET.get("mode")
        or request.POST.get("mode_allocation")
        or "ARBITRAGE_ROI"
    )
    if mode_allocation not in ("STRICT_LIBRE", "ARBITRAGE_ROI", "FULL_RUSH"):
        mode_allocation = "ARBITRAGE_ROI"

    quantites_saisies = {}
    if request.method == "POST":
        for j in JOURS_SOG_7:
            for cle, _, _, _ in j["items"]:
                if cle in request.POST:
                    try:
                        quantites_saisies[cle] = max(0, int(request.POST.get(cle) or 0))
                    except ValueError:
                        quantites_saisies[cle] = 0


    from core.sog_engine import extraire_actions_roadmaps_sog, simuler_plan_sog_7_jours

    actions_roadmaps = extraire_actions_roadmaps_sog(
        user=request.user,
        inv_map=inv_map,
        jours_avant_kvk=jours_avant_kvk_j1,
    )

    simulation = simuler_plan_sog_7_jours(
        stocks=stocks,
        inventaire_qs=inv_qs,
        historique_qs=HistoriqueStockRessource.objects.filter(joueur=request.user),
        jours_avant_kvk=jours_avant_kvk_j1,
        mode_allocation=mode_allocation,
        quantites_saisies=quantites_saisies if request.method == "POST" else None,
        actions_roadmaps=actions_roadmaps,
    )

    return render(
        request,
        "events/sog.html",
        {
            "simulation": simulation,
            "info_kvk": info_kvk,
            "jours_avant_kvk_j1": jours_avant_kvk_j1,
        },
    )

@login_required
def buccaneer_bounty_planner(request):
    """Simulateur Officiel Buccaneer Bounty (Grille en direct, Monte-Carlo, Harbor Drill & Emporium)."""
    from core.buccaneer_engine import (
        CATALOGUE_EMPORIUM,
        PACKS_BUCCANEER,
        QUETES_DAILY_DRILL,
        calculer_cles_harbor_drill,
        calculer_panier_emporium,
        comparer_strategies_buccaneer,
        conseiller_grille_actuelle,
    )

    inv_map = {
        it.item: int(it.stock_actuel)
        for it in InventaireItem.objects.filter(joueur=request.user)
    }

    # Lecture des stocks en sac
    nb_cles = inv_map.get("Corsair Keys (Buccaneer Bounty)", 300)
    perles_sac = inv_map.get("Pearls of Enigma (Buccaneer Bounty)", 0)
    points_depart = 0
    refreshs_gratuits = 6
    jours_suivants = 2

    # Grille en direct
    nb_splendid = 0
    nb_exquisite = 2
    nb_regular = 5

    # Harbor Drill
    pts_drill = 1200
    harbor_tome = False
    quetes_auj = ["speedup", "beasts", "recruit", "troops"]
    quetes_futur = [q["id"] for q in QUETES_DAILY_DRILL]

    # Panier Emporium & Packs
    panier_souhaite = {}
    packs_choisis = {}

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_stocks_buccaneer":
            nb_cles = max(0, int(request.POST.get("nb_cles") or 0))
            perles_sac = max(0, int(request.POST.get("perles_sac") or 0))
            InventaireItem.objects.update_or_create(
                joueur=request.user,
                item="Corsair Keys (Buccaneer Bounty)",
                defaults={"categorie": "Événements", "stock_actuel": nb_cles},
            )
            InventaireItem.objects.update_or_create(
                joueur=request.user,
                item="Pearls of Enigma (Buccaneer Bounty)",
                defaults={"categorie": "Monnaies Boutiques", "stock_actuel": perles_sac},
            )
            messages.success(request, "🏴‍☠️ Stocks Corsair Keys & Pearls of Enigma enregistrés dans votre sac !")
            return redirect(request.path)

        nb_cles = max(0, int(request.POST.get("nb_cles") or nb_cles))
        perles_sac = max(0, int(request.POST.get("perles_sac") or perles_sac))
        points_depart = max(0, int(request.POST.get("points_depart") or 0))
        refreshs_gratuits = max(0, int(request.POST.get("refreshs_gratuits") or 0))
        jours_suivants = max(0, min(14, int(request.POST.get("jours_suivants") or 2)))

        nb_splendid = max(0, min(9, int(request.POST.get("nb_splendid") or 0)))
        nb_exquisite = max(0, min(9, int(request.POST.get("nb_exquisite") or 0)))
        nb_regular = max(0, min(9, int(request.POST.get("nb_regular") or 0)))

        pts_drill = max(0, int(request.POST.get("pts_drill") or 0))
        harbor_tome = request.POST.get("harbor_tome") == "1"
        quetes_auj = request.POST.getlist("quetes_auj")
        quetes_futur = request.POST.getlist("quetes_futur")

        for item in CATALOGUE_EMPORIUM:
            panier_souhaite[item["id"]] = max(0, int(request.POST.get(f"emp_{item['id']}") or 0))

        for pk in PACKS_BUCCANEER:
            packs_choisis[pk["id"]] = max(0, int(request.POST.get(f"pack_{pk['id']}") or 0))

        # Action optionnelle : créditer les achats Emporium dans l'Inventaire
        if action == "crediter_emporium":
            bilan_p = calculer_panier_emporium(perles_sac, panier_souhaite)
            if bilan_p["realisable"] and bilan_p["cout_total"] > 0:
                inv_perles = InventaireItem.objects.filter(
                    joueur=request.user, item="Pearls of Enigma (Buccaneer Bounty)"
                ).first()
                if inv_perles:
                    inv_perles.stock_actuel = max(0, int(inv_perles.stock_actuel) - bilan_p["cout_total"])
                    inv_perles.save(update_fields=["stock_actuel"])

                ajouts = []
                for l in bilan_p["lignes"]:
                    if l["cle_inv"]:
                        it_obj, _ = InventaireItem.objects.get_or_create(
                            joueur=request.user,
                            item=l["cle_inv"],
                            defaults={"categorie": "Événements", "stock_actuel": 0},
                        )
                        it_obj.stock_actuel = int(it_obj.stock_actuel) + l["qte_inv"]
                        it_obj.save(update_fields=["stock_actuel"])
                        ajouts.append(f"+{l['qte_inv']} {l['cle_inv']}")

                messages.success(
                    request,
                    f"🦪 Achats Emporium validés (-{bilan_p['cout_total']} Perles) : {', '.join(ajouts) or 'Skins débloqués'} !",
                )
            else:
                messages.warning(request, "⚠️ Solde de Perles en sac insuffisant pour valider ce panier.")
            return redirect(request.path)

    bilan_drill = calculer_cles_harbor_drill(
        points_actuels_drill=pts_drill,
        quetes_du_jour_restantes=quetes_auj,
        jours_suivants=jours_suivants,
        quetes_quotidiennes_habituelles=quetes_futur,
        harbor_tome_actif=harbor_tome,
    )

    cles_totales_projetees = nb_cles + bilan_drill["total_cles_drill"]
    for pk in PACKS_BUCCANEER:
        cles_totales_projetees += packs_choisis.get(pk["id"], 0) * pk["cles"]

    strategies = comparer_strategies_buccaneer(
        nb_cles=cles_totales_projetees,
        refreshs_gratuits=refreshs_gratuits,
        points_depart=points_depart,
    )
    meilleure = strategies[0]

    conseil_grille = conseiller_grille_actuelle(
        nb_splendid=nb_splendid,
        nb_exquisite=nb_exquisite,
        nb_regular=nb_regular,
        cles_dispo=nb_cles,
        refreshs_gratuits=refreshs_gratuits,
        points_actuels=points_depart,
    )

    budget_perles_total = perles_sac + meilleure["perles_moyennes"]
    bilan_emporium = calculer_panier_emporium(budget_perles_total, panier_souhaite)

    # Classement personnalisé de l'Emporium of Enigma selon les besoins réels du joueur
    achats_urgents = _calculer_achats_optimises_joueur(request.user, inv_map)
    manques_par_item = {
        a["ressource"].nom_ressource: a for a in achats_urgents
    }
    manques_par_cle = {
        a["cle"]: a for a in achats_urgents
    }

    correspondance_emp_cle = {
        "truegold_10": "truegold",
        "essence_stone": "vision",
        "forgehammer": "hammers",
        "widget_chest": "widgets",
        "mythic_shard": "hero_shards",
        "design_plan": "designs",
        "speedup_8h": "accel",
    }

    catalogue_emporium_ui = []
    for idx_orig, it in enumerate(CATALOGUE_EMPORIUM):
        cle_cible = correspondance_emp_cle.get(it["id"])
        besoin_info = manques_par_cle.get(cle_cible) if cle_cible else None
        est_urgent = besoin_info is not None and int(besoin_info.get("manque_estime", 0)) > 0
        abordable = budget_perles_total >= int(it["cout_perles"])

        if est_urgent:
            score_perso = 200 + (30 if abordable else 0) - idx_orig
            badge_besoin = f"🔥 Besoin Roadmap ({besoin_info['sous_titre']})"
        elif cle_cible is None:
            # Skins : prioritaires uniquement si le budget atteint leur prix (800 / 1500 perles)
            score_perso = 120 if abordable else 10
            badge_besoin = "✨ Collection / Bonus Permanent" if abordable else "🔒 Hors budget actuel"
        else:
            score_perso = 80 + (20 if abordable else 0) - idx_orig
            badge_besoin = f"✅ Réserve stratégique · {it['priorite']}"

        catalogue_emporium_ui.append(
            {
                **it,
                "qte_choisie": panier_souhaite.get(it["id"], 0),
                "score_perso": score_perso,
                "est_urgent": est_urgent,
                "abordable": abordable,
                "badge_besoin": badge_besoin,
            }
        )

    catalogue_emporium_ui.sort(key=lambda x: (-x["score_perso"], x["cout_perles"]))

    packs_ui = [
        {**pk, "qte_choisie": packs_choisis.get(pk["id"], 0)}
        for pk in PACKS_BUCCANEER
    ]
    quetes_ui = [
        {
            **q,
            "cles_affichees": q["cles_f2p"] * (2 if harbor_tome else 1),
            "coche_auj": q["id"] in quetes_auj,
            "coche_futur": q["id"] in quetes_futur,
        }
        for q in QUETES_DAILY_DRILL
    ]

    return render(
        request,
        "events/buccaneer.html",
        {
            "nb_cles": nb_cles,
            "perles_sac": perles_sac,
            "points_depart": points_depart,
            "refreshs_gratuits": refreshs_gratuits,
            "jours_suivants": jours_suivants,
            "nb_splendid": nb_splendid,
            "nb_exquisite": nb_exquisite,
            "nb_regular": nb_regular,
            "conseil_grille": conseil_grille,
            "strategies": strategies,
            "meilleure": meilleure,
            "pts_drill": pts_drill,
            "harbor_tome": harbor_tome,
            "quetes_ui": quetes_ui,
            "bilan_drill": bilan_drill,
            "cles_totales_projetees": cles_totales_projetees,
            "budget_perles_total": round(budget_perles_total, 1),
            "catalogue_emporium_ui": catalogue_emporium_ui,
            "packs_ui": packs_ui,
            "bilan_emporium": bilan_emporium,
        },
    )


@login_required
def waypost_sojourner_planner(request):
    """Simulateur Officiel Waypost Sojourner & Adventure Stall (Minstrel Legends 5,99 €)."""
    from core.waypost_engine import (
        BOUTIQUE_ADVENTURE_STALL,
        QUETES_WAYPOST_DAILY,
        simuler_waypost_sojourner,
    )

    inv_map = {
        it.item: int(it.stock_actuel)
        for it in InventaireItem.objects.filter(joueur=request.user)
    }

    travel_pts = 800
    adv_coins_sac = inv_map.get("Adventure Coins (Waypost Sojourner)", 0)
    jours_restants = 4
    minstrel_actif = False

    # Par défaut sur ta capture : les 5 premières quêtes sont déjà faites, il reste purchase + spend_50..1000
    quetes_auj = ["purchase", "spend_50", "spend_150"]
    quetes_futur = [q["id"] for q in QUETES_WAYPOST_DAILY if q["gratuite"] and q["id"] not in ("spend_350", "spend_600", "spend_1000")]
    panier_stall = {}

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_coins_waypost":
            adv_coins_sac = max(0, int(request.POST.get("adv_coins_sac") or 0))
            InventaireItem.objects.update_or_create(
                joueur=request.user,
                item="Adventure Coins (Waypost Sojourner)",
                defaults={"categorie": "Monnaies Boutiques", "stock_actuel": adv_coins_sac},
            )
            messages.success(request, "🪙 Stock d'Adventure Coins enregistré dans votre sac !")
            return redirect(request.path)

        travel_pts = max(0, int(request.POST.get("travel_pts") or 0))
        adv_coins_sac = max(0, int(request.POST.get("adv_coins_sac") or adv_coins_sac))
        jours_restants = max(0, min(7, int(request.POST.get("jours_restants") or 0)))
        minstrel_actif = request.POST.get("minstrel_actif") == "1"
        quetes_auj = request.POST.getlist("quetes_auj")
        quetes_futur = request.POST.getlist("quetes_futur")

        for art in BOUTIQUE_ADVENTURE_STALL:
            panier_stall[art["id"]] = max(0, int(request.POST.get(f"stall_{art['id']}") or 0))

        if action == "crediter_stall":
            sim_tmp = simuler_waypost_sojourner(
                travel_pts_actuels=travel_pts,
                adv_coins_sac=adv_coins_sac,
                jours_restants=0,
                minstrel_legends_actif=minstrel_actif,
                panier_stall=panier_stall,
            )
            if adv_coins_sac >= sim_tmp["cout_panier_coins"] and sim_tmp["cout_panier_coins"] > 0:
                inv_c = InventaireItem.objects.filter(
                    joueur=request.user, item="Adventure Coins (Waypost Sojourner)"
                ).first()
                if inv_c:
                    inv_c.stock_actuel = max(0, int(inv_c.stock_actuel) - sim_tmp["cout_panier_coins"])
                    inv_c.save(update_fields=["stock_actuel"])

                ajouts = []
                for l in sim_tmp["lignes_panier"]:
                    if l["cle_inv"]:
                        it_obj, _ = InventaireItem.objects.get_or_create(
                            joueur=request.user,
                            item=l["cle_inv"],
                            defaults={"categorie": "Événements", "stock_actuel": 0},
                        )
                        it_obj.stock_actuel = int(it_obj.stock_actuel) + l["qte_inv"]
                        it_obj.save(update_fields=["stock_actuel"])
                        ajouts.append(f"+{l['qte_inv']} {l['cle_inv']}")

                messages.success(
                    request,
                    f"🏕️ Achats Adventure Stall validés (-{sim_tmp['cout_panier_coins']} Adventure Coins) : {', '.join(ajouts)} !",
                )
            else:
                messages.warning(request, "⚠️ Solde d'Adventure Coins en sac insuffisant pour valider ce panier.")
            return redirect(request.path)

    sim = simuler_waypost_sojourner(
        travel_pts_actuels=travel_pts,
        adv_coins_sac=adv_coins_sac,
        jours_restants=jours_restants,
        quetes_auj_restantes=quetes_auj,
        quetes_quotidiennes_habituelles=quetes_futur,
        minstrel_legends_actif=minstrel_actif,
        panier_stall=panier_stall,
    )

    mult = 2 if minstrel_actif else 1
    quetes_ui = [
        {
            **q,
            "coins_affiches": q["adv_coins"] * mult,
            "eclats_affiches": q["eclats_or"] * mult,
            "coche_auj": q["id"] in quetes_auj,
            "coche_futur": q["id"] in quetes_futur,
        }
        for q in QUETES_WAYPOST_DAILY
    ]

    achats_urgents = _calculer_achats_optimises_joueur(request.user, inv_map)
    cles_urgentes = {a["cle"] for a in achats_urgents}
    raisons_urgentes = {a["cle"]: a["sous_titre"] for a in achats_urgents}
    map_stall_cle = {
        "stall_vision": "vision",
        "stall_widget": "widgets",
        "stall_hammer": "hammers",
        "stall_shard": "hero_shards",
        "stall_charm": "designs",
        "stall_mark": "adv_marks",
        "stall_speed": "accel",
    }

    boutique_ui = []
    for idx_o, art in enumerate(BOUTIQUE_ADVENTURE_STALL):
        c_cle = map_stall_cle.get(art["id"])
        est_urg = c_cle in cles_urgentes
        boutique_ui.append(
            {
                **art,
                "qte_choisie": panier_stall.get(art["id"], 0),
                "est_urgent": est_urg,
                "score_tri": (200 if est_urg else 100) - idx_o,
                "badge_besoin": f"🔥 Besoin Roadmap ({raisons_urgentes[c_cle]})" if est_urg else art["priorite"],
            }
        )
    boutique_ui.sort(key=lambda x: (-x["score_tri"], x["cout_coins"]))

    return render(
        request,
        "events/waypost.html",
        {
            "sim": sim,
            "travel_pts": travel_pts,
            "adv_coins_sac": adv_coins_sac,
            "jours_restants": jours_restants,
            "minstrel_actif": minstrel_actif,
            "quetes_ui": quetes_ui,
            "boutique_ui": boutique_ui,
        },
    )

from django.contrib.auth.decorators import login_required
from core.mystic_trial_engine import (
    SALLES_MYSTIC_TRIAL,
    get_salles_du_jour,
    generer_plan_essai_1,
    diagnostiquer_tentative,
)

@login_required
def mystic_trial_hub(request):
    from .models import SuiviMysticTrial

    user = request.user
    salles_actives = get_salles_du_jour()
    default_slug = salles_actives[0]["slug"]

    suivi_mt, _ = SuiviMysticTrial.objects.get_or_create(joueur=user)
    records_salles = dict(suivi_mt.records_salles_json or {})

    salle_slug = (
        request.GET.get("salle")
        or request.POST.get("salle_slug")
        or request.POST.get("salle")
        or request.session.get("mt_salle")
        or default_slug
    ).strip().lower()

    # Charge le dernier stage bloquant mémorisé pour CETTE salle (ou "1-1" par défaut)
    stage_sauvegarde = records_salles.get(salle_slug, "1-1")
    stage_cible = (
        request.POST.get("stage_cible")
        or request.GET.get("stage")
        or stage_sauvegarde
    ).strip()

    # Sauvegarde immédiate si l'utilisateur met à jour le stage bloquant de cette salle
    if stage_cible and records_salles.get(salle_slug) != stage_cible:
        records_salles[salle_slug] = stage_cible
        suivi_mt.records_salles_json = records_salles
        suivi_mt.salle_bloquee = salle_slug
        suivi_mt.save(update_fields=["records_salles_json", "salle_bloquee", "mis_a_jour_le"])

    if (
        request.GET.get("reset") == "1"
        or request.POST.get("action") == "reset_essais"
        or request.session.get("mt_stage") != stage_cible
        or request.session.get("mt_salle") != salle_slug
    ):
        request.session["mt_salle"] = salle_slug
        request.session["mt_stage"] = stage_cible
        request.session["mt_historique"] = []

    historique = request.session.get("mt_historique", [])
    numero_essai = len(historique) + 1

    plan_base = generer_plan_essai_1(user, salle_slug, stage_salle=stage_cible)
    diagnostic = None

    from core.mystic_trial_engine import (
            diagnostiquer_tentative_multicombats,
            extraire_donnees_rapports_mystic,
        )
    
    # Ratios par défaut pour Combat 1, Combat 2 et Combat 3 (Escouade 1 réutilisée ou 3e escouade)
    esc_list = plan_base.get("escouades", [])
    r1_def = esc_list[0]["ratio"] if len(esc_list) >= 1 else plan_base["salle"]["ratio_principal"]
    r2_def = esc_list[1]["ratio"] if len(esc_list) >= 2 else r1_def
    r3_def = esc_list[2]["ratio"] if len(esc_list) >= 3 else r1_def
    ratios_proposes = [r1_def, r2_def, r3_def]

    if request.method == "POST" and request.POST.get("action") == "analyser_essai":
        combats = []
        for idx_c in (1, 2, 3):
            choix_esc = (request.POST.get(f"escouade_c{idx_c}") or "").strip()
            if "|" in choix_esc:
                num_esc, r_c = choix_esc.split("|", 1)
                esc_label = f"Escouade {num_esc.strip()}"
            else:
                esc_label = f"Escouade {idx_c}"
                r_c = (request.POST.get(f"ratio_c{idx_c}") or ratios_proposes[idx_c - 1]).strip()

            init_c = int(request.POST.get(f"init_c{idx_c}") or 0)
            rest_c = int(request.POST.get(f"restant_c{idx_c}") or 0)
            combats.append({
                "num": idx_c,
                "escouade": esc_label,
                "ratio": r_c.strip(),
                "init": init_c,
                "restant": rest_c,
            })

        fichiers_ocr = request.FILES.getlist("screenshot_rapport")
        if fichiers_ocr:
            rapports_ocr = extraire_donnees_rapports_mystic(fichiers_ocr)
            for idx_ocr, rep in enumerate(rapports_ocr[:3]):
                combats[idx_ocr]["init"] = rep["ennemi_initial"]
                combats[idx_ocr]["restant"] = rep["ennemi_restant"]


        # Fallback si seul le Combat 1 a été rempli sans ennemi_initial
        if all(c["init"] == 0 and c["restant"] == 0 for c in combats):
            combats[0]["init"] = 1_000_000

        diagnostic = diagnostiquer_tentative_multicombats(
            salle_slug=salle_slug,
            combats=combats,
            numero_essai=numero_essai,
            user=user,
        )
        ratios_proposes = diagnostic["ratios_proposes"]
        ennemi_restant = diagnostic["tot_restant"]

        if ennemi_restant == 0:
            parts = [int(x) for x in stage_cible.split("-") if x.isdigit()]
            if len(parts) == 2:
                chap, niv = parts
                stage_suivant = f"{chap + 1}-1" if niv >= 10 else f"{chap}-{niv + 1}"
                records_salles[salle_slug] = stage_suivant
                suivi_mt.records_salles_json = records_salles
                suivi_mt.save(update_fields=["records_salles_json", "mis_a_jour_le"])
                stage_cible = stage_suivant
                request.session["mt_stage"] = stage_suivant

            historique = []
            request.session["mt_historique"] = []
            numero_essai = 1
        else:
            combats_actifs = [c for c in combats if c["init"] > 0 or c["restant"] > 0]
            resume_ratios = " | ".join(f"C{c['num']}: {c['ratio']}" for c in combats_actifs)
            historique.append({
                "essai": numero_essai,
                "ratio": resume_ratios,
                "ennemi_restant": ennemi_restant,
                "pct_restant": diagnostic["pct_restant_global"],
                "statut": diagnostic["statut"],
            })
            request.session["mt_historique"] = historique
            numero_essai = len(historique) + 1



    ratio_propose = diagnostic["nouveau_ratio"] if diagnostic else plan_base["salle"]["ratio_principal"]

    return render(
        request,
        "events/mystic_trial.html",
        {
            "toutes_salles": SALLES_MYSTIC_TRIAL,
            "salles_actives": salles_actives,
            "salle_slug": salle_slug,
            "stage_cible": stage_cible,
            "records_salles": records_salles,
            "plan_base": plan_base,
            "diagnostic": diagnostic,
            "historique": historique,
            "numero_essai": numero_essai,
            "ratio_propose": ratio_propose,
            "ratios_proposes": ratios_proposes,
        },
    )


@login_required
def governor_duel(request):
    """Planificateur 3 escouades & Solveur de Matchups Governor Duel (TC 30+)."""
    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    kid_srv = config_srv.kingdom_id if config_srv else 2236
    radar_gen = evaluer_generation_serveur(age_srv, kid_srv)

    profil = (request.GET.get("profil") or request.POST.get("profil") or "F2P").upper()
    if profil not in ("F2P", "SPENDER"):
        profil = "F2P"

    gen_raw = request.GET.get("gen") or request.POST.get("gen")
    if gen_raw and str(gen_raw).isdigit():
        gen_actuelle = int(gen_raw)
    else:
        gen_actuelle = radar_gen["gen_actuelle"]

    plan_gd = generer_composition_governor_duel(
        heros_qs=request.user.heros.all(),
        hero_gear_qs=request.user.hero_gear.all() if hasattr(request.user, "hero_gear") else None,
        gen_actuelle=gen_actuelle,
        profil=profil,
    )

    if request.method == "POST" and request.POST.get("action") == "equiper_set_duel":
        esc_id = request.POST.get("id_escouade", "")
        esc_cible = next((e for e in plan_gd["escouades"] if e["id_escouade"] == esc_id), None)
        if esc_cible and hasattr(request.user, "hero_gear"):
            parts = [int(x) for x in esc_cible["ratio"].split("/") if x.isdigit()]
            pct_map = {
                "Infanterie": parts[0] if len(parts) == 3 else 50,
                "Cavalerie": parts[1] if len(parts) == 3 else 20,
                "Archers": parts[2] if len(parts) == 3 else 30,
            }
            equipes_noms = []
            for h_item in esc_cible["heros_roster"]:
                cl = h_item["classe"]
                if pct_map.get(cl, 0) > 0:
                    request.user.hero_gear.filter(classe=cl).update(hero_porteur=h_item["nom"])
                    equipes_noms.append(f"{h_item['nom']} ({cl[:3]})")
                else:
                    request.user.hero_gear.filter(classe=cl, hero_porteur=h_item["nom"]).update(hero_porteur="")

            messages.success(
                request,
                f"🗡️ Sets Principaux équipés pour {esc_cible['titre']} ({esc_cible['ratio']}) : {' · '.join(equipes_noms)} !",
            )
        return redirect(f"{request.path}?profil={profil}&gen={gen_actuelle}")

    return render(
        request,
        "events/governor_duel.html",
        {
            "plan_gd": plan_gd,
            "radar_gen": radar_gen,
            "generations_choices": (3, 4, 5, 6, 7, 8),
        },
    )

@login_required
def treasure_raiders_planner(request):
    """Simulateur Officiel Treasure Raiders (Étages 1–100, Pioches Garanties vs Moyenne & Packs)."""
    from core.treasure_raiders_engine import (
        PACKS_TREASURE_RAIDERS,
        QUETES_QUOTIDIENNES_TREASURE,
        simuler_treasure_raiders,
    )

    inv_map = {
        it.item: int(it.stock_actuel)
        for it in InventaireItem.objects.filter(joueur=request.user)
    }

    pioches_sac = inv_map.get("Pickaxes (Treasure Raiders)", 0)
    etage_actuel = 1
    etage_objectif = 25
    jours_restants = 5
    quetes_coches = [q["id"] for q in QUETES_QUOTIDIENNES_TREASURE]
    packs_par_jour = {"p5": 1, "p10": 1}

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_pickaxes":
            pioches_sac = max(0, int(request.POST.get("pioches_sac") or 0))
            InventaireItem.objects.update_or_create(
                joueur=request.user,
                item="Pickaxes (Treasure Raiders)",
                defaults={"categorie": "Événements", "stock_actuel": pioches_sac},
            )
            messages.success(request, f"⛏️ Stock de {pioches_sac} pioches enregistré dans votre sac !")
            return redirect(request.path)

        pioches_sac = max(0, int(request.POST.get("pioches_sac") or pioches_sac))
        etage_actuel = max(1, min(120, int(request.POST.get("etage_actuel") or 1)))
        etage_objectif = max(etage_actuel, min(120, int(request.POST.get("etage_objectif") or 25)))
        jours_restants = max(0, min(7, int(request.POST.get("jours_restants") or 5)))
        quetes_coches = request.POST.getlist("quetes")
        packs_par_jour = {
            pk["id"]: max(0, min(pk["limite_jour"], int(request.POST.get(f"pack_{pk['id']}") or 0)))
            for pk in PACKS_TREASURE_RAIDERS
        }

    sim = simuler_treasure_raiders(
        pioches_sac=pioches_sac,
        etage_actuel=etage_actuel,
        etage_objectif=etage_objectif,
        jours_restants=jours_restants,
        quetes_coches=quetes_coches,
        packs_par_jour=packs_par_jour,
    )

    quetes_ui = [{**q, "coche": q["id"] in quetes_coches} for q in QUETES_QUOTIDIENNES_TREASURE]
    packs_ui = [{**pk, "qte": packs_par_jour.get(pk["id"], 0)} for pk in PACKS_TREASURE_RAIDERS]

    return render(
        request,
        "events/treasure_raiders.html",
        {
            "sim": sim,
            "quetes_ui": quetes_ui,
            "packs_ui": packs_ui,
        },
    )
