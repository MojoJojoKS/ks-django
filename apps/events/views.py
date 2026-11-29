import re
from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST



from apps.accounts.models import InventaireItem
from apps.alliance.models import ConfigurationServeur
from core.armament_engine import simuler_competition_armement
from core.event_engine import ROUTINE_QUOTIDIENNE_OFFICIELLE, calculer_etat_supercycle
from core.event_shop_engine import MAPPING_ITEMS_INVENTAIRE, simuler_evenement_boutique
from core.synergy_engine import construire_matrice_synergies
from core.gear_engine import (
    simuler_roadmap_charmes,
    simuler_roadmap_gov_gear,
    simuler_roadmap_hero_gear,
)
from core.mystic_divination_engine import analyser_plateau_mystic_divination
from core.kvk_engine import JOURS_KVK_PREP, simuler_points_kvk_joueur
from core.hero_engine import CATALOGUE_37_HEROS

from core.mobilisation_engine import (
    INDEX_MISSIONS,
    MAPPING_DEDUCTION_INVENTAIRE,
    extraire_stocks_mobilisation,
    planifier_mobilisation,
)

from .models import (
    BoutiqueEvenement,
    Evenement,
    EvenementAlliance,
    EvenementBoutiqueModele,
    ModeleEvenement,
    ProgressionEvenementJoueur,
    RessourceBoutiqueEvenement,
    SuiviMobilisationAlliance,
)



def _est_officier(user):
    return user.is_staff or user.is_superuser or getattr(user, "role_alliance", "R1") in ("R4", "R5")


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
        tc_obj = user.batiments.filter(nom__icontains="Centre-Ville").first() if hasattr(user, "batiments") else None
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
                libelle = r.get("action") or f"{r.get('classe', '')} {r.get('piece', '')} (Forge {r.get('next_fg', '')})"
                details["hammers"].append(f"🔨 {libelle} (-{r['hammers_req']} marteaux)")

    if hasattr(user, "gov_gear") and user.gov_gear.exists() and hasattr(user, "quotas_gov_gear"):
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
                pts_etape = r.get("satin_req", 0) * 1 + r.get("threads_req", 0) * 70 + r.get("vision_req", 0) * 3500
                besoins["gov_score"] += int(pts_etape)
                details["gov_score"].append(f"🛡️ {r.get('action', 'Amélioration Gov Gear')}")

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
                pts_charme = r.get("guides", 0) * 70 + r.get("designs", 0) * 70 + r.get("secrets", 0) * 3500
                besoins["charm_score"] += int(pts_charme)
                details["charm_score"].append(f"💎 {r.get('action', 'Amélioration Charme')}")

    if hasattr(user, "batiments"):
        bat_tg = user.batiments.filter(niveau_actuel__gte=30).order_by("nom").first()
        tg_stock = inv_dict.get("Truegold (Or Pur)", 0)
        if bat_tg and tg_stock >= 50:
            besoins["truegold"] = tg_stock
            details["truegold"].append(f"🏰 {bat_tg.nom} (Niv. {bat_tg.niveau_actuel} → {bat_tg.niveau_actuel + 1})")

    return besoins, details

def _calculer_paniers_rendement_boutiques(user, inv_dict: dict, achats_urgents: list[dict]) -> list[dict]:
    """
    Calcule le panier d'achat optimal par boutique en allouant le solde réel du joueur
    sur les articles offrant le meilleur rendement (remises, goulots prioritaires, coût/impact).
    """
    cles_urgentes = {item["cle"] for item in achats_urgents}
    raisons_urgentes = {item["cle"]: item["sous_titre"] for item in achats_urgents}

    paniers = []
    boutiques = BoutiqueEvenement.objects.filter(actif=True).prefetch_related("ressources").order_by("ordre", "nom")

    for b in boutiques:
        solde_initial = int(inv_dict.get(b.nom_monnaie, 0))
        solde_restant = solde_initial
        offres_evaluees = []

        for r in b.ressources.filter(disponible=True):
            prix = max(1, int(r.cout_monnaie))
            cle = _deduire_cle_ressource_boutique(r)
            cond_low = (r.condition or "").lower()
            nom_low = r.nom_ressource.lower()

            # Détection des remises exceptionnelles (-87%, -70%, -50%, offre du jour)
            est_promo = any(tag in cond_low or tag in nom_low for tag in ("-87", "-70", "-50", "offre du jour", "quotidienne"))
            est_urgent = cle in cles_urgentes

            # Indice de rendement : priorité aux promos, puis aux goulots urgents, puis au score de base
            rendement_score = (
                int(r.score_base)
                + (40 if est_promo else 0)
                + (25 if est_urgent else 0)
            )

            if est_promo:
                badge_roi = "💎 Promo / Rendement Max"
            elif est_urgent:
                badge_roi = "🔥 Goulot Prioritaire"
            elif r.score_base >= 85:
                badge_roi = "⭐ Très Rentable"
            else:
                badge_roi = "👍 Standard"

            offres_evaluees.append({
                "ressource": r,
                "cle": cle,
                "prix": prix,
                "limite": int(r.limite_achat_max or 0),
                "rendement_score": rendement_score,
                "badge_roi": badge_roi,
                "raison": raisons_urgentes.get(cle) or r.condition or "Optimisation de stock",
            })

        # Tri par meilleur rendement décroissant, puis prix croissant
        offres_evaluees.sort(key=lambda x: (-x["rendement_score"], x["prix"]))

        lignes_panier = []
        cout_panier_total = 0

        for off in offres_evaluees:
            # On n'achète dans le panier automatique que les offres rentables (promo, urgent ou score >= 80)
            if off["rendement_score"] < 80:
                continue

            max_achetable_solde = solde_restant // off["prix"]
            if off["limite"] > 0:
                qte_achat = min(max_achetable_solde, off["limite"])
            else:
                # Si pas de limite fixe, on plafonne à 10 lots pour répartir le budget
                qte_achat = min(max_achetable_solde, 10)

            cout_ligne = qte_achat * off["prix"]
            solde_restant -= cout_ligne
            cout_panier_total += cout_ligne

            lignes_panier.append({
                "ressource": off["ressource"],
                "badge_roi": off["badge_roi"],
                "prix_unitaire": off["prix"],
                "qte_recommandee": qte_achat,
                "cout_total": cout_ligne,
                "raison": off["raison"],
                "achetable_maintenant": qte_achat > 0,
            })

        if lignes_panier:
            paniers.append({
                "boutique": b,
                "solde_initial": solde_initial,
                "cout_panier_total": cout_panier_total,
                "solde_restant": solde_restant,
                "lignes": lignes_panier,
            })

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

def _construire_donnees_hub_events(user, inv_dict: dict) -> dict:
    """
    Synchronise le Hub Événements avec les événements réellement programmés par les R4/R5.
    Si aucun événement n'est actif aujourd'hui, passe automatiquement en mode Épargne.
    """
    from datetime import timedelta
    from django.apps import apps
    from django.utils import timezone
    from core.kvk_engine import simuler_points_kvk_joueur

    now_utc = timezone.now()
    today_date = now_utc.date()
    config_srv = ConfigurationServeur.objects.first()
    kingdom_num = (
        f"#{config_srv.kingdom_id}"
        if config_srv and getattr(config_srv, "kingdom_id", None)
        else "#126"
    )

    jours_semaine_fr = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
    mois_fr = ["", "Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]

    # Résolution dynamique du modèle de programmation R4/R5
    ProgModel = None
    for app_label in ("events", "alliance", "accounts"):
        try:
            ProgModel = apps.get_model(app_label, "ProgrammationEvenementAlliance")
            break
        except LookupError:
            continue

        # Lecture unifiée de tous les événements programmés (Programmation R4/R5, EvenementAlliance, Evenement)
    events_programmes = []
    fin_fenetre = now_utc + timedelta(days=5)
    debut_fenetre = now_utc.replace(hour=0, minute=0, second=0, microsecond=0)

    from django.apps import apps

    ProgModel = None
    for app_label in ("events", "alliance", "accounts"):
        try:
            ProgModel = apps.get_model(app_label, "ProgrammationEvenementAlliance")
            break
        except LookupError:
            continue

    events_programmes = []
    fin_fenetre = now_utc + timedelta(days=5)
    debut_fenetre = now_utc.replace(hour=0, minute=0, second=0, microsecond=0)

    for model_cls in (ProgModel, EvenementAlliance, Evenement):
        if model_cls is None:
            continue
        try:
            for ev in model_cls.objects.all():
                d_deb = getattr(ev, "date_debut", None) or getattr(ev, "date_event", None)
                d_fin = getattr(ev, "date_fin", None) or d_deb
                if not d_deb:
                    continue
                d_deb_d = d_deb.date() if hasattr(d_deb, "date") else d_deb
                d_fin_d = d_fin.date() if hasattr(d_fin, "date") else d_deb_d
                if d_fin_d >= debut_fenetre.date() and d_deb_d <= fin_fenetre.date():
                    events_programmes.append((d_deb_d, d_fin_d, ev))
        except Exception:
            continue


    def _to_date(val):
        return val.date() if hasattr(val, "date") else val

    kvk_jours_meta = {
        1: ("gold", "KvK Prep · J1", "Construction & Truegold", "Bâtissez vos paliers Truegold et Charmes.", "30 pts/min"),
        2: ("violet", "KvK Prep · J2", "Héros, Roue & Maîtres", "Hero Roulette, Éclats, Master Academy & Recherche.", "8 000 pts/spin"),
        3: ("blue", "KvK Prep · J3", "Familiers (Pets)", "Raffinez vos Familiers Gen 3+ avec vos Taming Marks.", "15 000 pts/Mark"),
        4: ("red", "KvK Prep · J4", "Troupes & Mithril", "Promotions T9→T10 (+50% Ministre) et Mithril.", "40 000 pts/Mithril"),
        5: ("gold", "KvK Prep · J5", "Sprint Final & Gov Gear", "Governor Gear (36 pts/pt), Widgets & Hammers.", "Jour unique Gov"),
    }

    upcoming_days = []
    event_actif_du_jour = None
    kvk_day_actif = None

    for idx in range(4):
        day_date = today_date + timedelta(days=idx)
        events_du_jour = []
        a_kvk_programme = False

        # 1. Récupère TOUS les événements programmés par les R4/R5 actifs ce jour-là (sans break)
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

                if "kvk" in texte_ev or "prep" in texte_ev or "préparation" in texte_ev:
                    a_kvk_programme = True
                    num_j_kvk = max(1, min(5, (day_date - d_deb).days + 1))
                    cat_cls, cat_lbl, titre, desc, bonus = kvk_jours_meta[num_j_kvk]
                    events_du_jour.append({
                        "type": "kvk",
                        "num_j_kvk": num_j_kvk,
                        "color_class": cat_cls,
                        "category": cat_lbl,
                        "title": titre,
                        "description": desc,
                        "bonus": bonus,
                        "raw_obj": ev,
                    })
                else:
                    titre = raw_titre or (
                        ev.get_type_event_display()
                        if hasattr(ev, "get_type_event_display")
                        else raw_type or "Événement d'Alliance"
                    )
                    if "officer" in texte_ev:
                        cat_cls, cat_lbl, desc, bonus = ("violet", "Officer Project", "Combinez vos objectifs avec l'événement principal.", "Double Points")
                    elif "bear" in texte_ev or "ours" in texte_ev:
                        cat_cls, cat_lbl, desc, bonus = ("red", "Bear Trap", "Préparez vos Joiners (Chenko/Amane/Yeonwoo).", "Rallyes Bear")
                    elif "roulette" in texte_ev or "wheel" in texte_ev:
                        cat_cls, cat_lbl, desc, bonus = ("violet", "Hero Roulette", "Tirez par packs ×10 (13 500 gemmes).", "Paliers 35/70/120")
                    else:
                        cat_cls, cat_lbl, desc, bonus = ("blue", "Événement R4/R5", "Consultez les consignes de l'alliance.", "Programmé")

                    events_du_jour.append({
                        "type": "autre",
                        "color_class": cat_cls,
                        "category": cat_lbl,
                        "title": titre,
                        "description": desc,
                        "bonus": bonus,
                        "raw_obj": ev,
                    })

        # 2. Ajoute aussi la projection KvK Prep (Lundi -> Vendredi) si non programmé manuellement
        if not a_kvk_programme and idx > 0 and day_date.weekday() in (0, 1, 2, 3, 4):
            num_j_kvk = day_date.weekday() + 1
            cat_cls, cat_lbl, titre, desc, bonus = kvk_jours_meta[num_j_kvk]
            events_du_jour.insert(0, {
                "type": "kvk",
                "num_j_kvk": num_j_kvk,
                "color_class": cat_cls,
                "category": cat_lbl,
                "title": titre,
                "description": desc,
                "bonus": bonus,
                "raw_obj": None,
            })

        # 3. Construction de la carte du jour (simple ou combinée)
        if events_du_jour:
            principal = next(iter(events_du_jour))
            secondaires = events_du_jour[1:]

            if idx == 0:
                if principal["type"] == "kvk":
                    kvk_day_actif = principal["num_j_kvk"]
                event_actif_du_jour = principal["raw_obj"]

            if secondaires:
                noms_sec = " + ".join(s["title"] for s in secondaires)
                titre_carte = f"{principal['title']} + {noms_sec}"
                cat_carte = f"{principal['category']} · Synergie ({len(events_du_jour)})"
                desc_carte = f"Double événement actif : {principal['title']} et {noms_sec}. Optimisez vos dépenses communes !"
                bonus_carte = "Synergie ×2"
            else:
                titre_carte = principal["title"]
                cat_carte = principal["category"]
                desc_carte = principal["description"]
                bonus_carte = principal["bonus"]

            upcoming_days.append({
                "is_today": idx == 0,
                "day": day_date.day,
                "weekday": "Aujourd'hui" if idx == 0 else jours_semaine_fr[day_date.weekday()],
                "month": mois_fr[day_date.month],
                "category": cat_carte,
                "color_class": principal["color_class"],
                "title": titre_carte,
                "description": desc_carte,
                "start_time": "En cours" if idx == 0 else "00:00 UTC",
                "bonus": bonus_carte,
            })
        else:
            upcoming_days.append({
                "is_today": idx == 0,
                "day": day_date.day,
                "weekday": "Aujourd'hui" if idx == 0 else jours_semaine_fr[day_date.weekday()],
                "month": mois_fr[day_date.month],
                "category": "Épargne",
                "color_class": "blue",
                "title": "Aucun événement programmé",
                "description": "Conservez vos ressources, accélérateurs et éclats en attente du prochain événement.",
                "start_time": "Journée libre",
                "bonus": "Stockage",
            })



    # 2. Panneau central : dépend de l'événement réellement actif aujourd'hui
    if kvk_day_actif is not None:
        stocks_kvk = {
            "truegold": inv_dict.get("Truegold (Or Pur)", 0),
            "tempered_tg": inv_dict.get("Tempered Truegold (TTG)", 0),
            "speedup_construction_1h": inv_dict.get("Accélérateurs Construction (min)", 0) // 60,
            "speedup_general_1h": inv_dict.get("Accélérateurs Universels (min)", 0) // 60,
            "charm_design": inv_dict.get("Charm Design (Plan de Charme)", 0),
            "charm_guide": inv_dict.get("Charm Guide (Guide de Charme)", 0),
            "roulette_spin": inv_dict.get("Gemmes (Hero Roulette - 1500/tirage)", 0) // 1500,
            "mythic_hero_shard": inv_dict.get("Éclats Héros Mythique (Or)", 0),
            "epic_hero_shard": inv_dict.get("Éclats Héros Épique (Violet)", 0),
            "speedup_research_1h": inv_dict.get("Accélérateurs Recherche (min)", 0) // 60,
            "adv_taming_mark": inv_dict.get("Marques de Dressage Avancées (Advanced Marks)", 0),
            "common_taming_mark": inv_dict.get("Marques de Dressage Communes (Common Marks)", 0),
            "speedup_training_1h": inv_dict.get("Accélérateurs Entraînement (min)", 0) // 60,
            "mithril": inv_dict.get("Mithril (Ascension Red Gear)", 0),
            "artisan_vision": inv_dict.get("Visions d'Artisan (Artisan's Vision)", 0),
            "gilded_threads": inv_dict.get("Fils Dorés (Gilded Threads)", 0),
            "forgehammer": inv_dict.get("Forgehammer (Marteau de Forge)", 0),
        }
        sim_kvk = simuler_points_kvk_joueur(stocks_kvk)
        j_info = sim_kvk["jours"][kvk_day_actif - 1]
        pts_actuels = j_info["total_jour"]
        pts_goal = j_info["objectif_points"]
        c1, c2, c3 = j_info["coffres_standards"]

        current_event = {
            "actif": True,
            "title": j_info["nom"],
            "points": pts_actuels,
            "points_goal": pts_goal,
            "pct_fill": min(100, int((pts_actuels / max(1, pts_goal)) * 100)),
            "paliers": [
                {"pct_pos": int((c1 / pts_goal) * 100), "label": f"{c1 // 1000} k", "reached": pts_actuels >= c1},
                {"pct_pos": int((c2 / pts_goal) * 100), "label": f"{c2 // 1000} k", "reached": pts_actuels >= c2},
                {"pct_pos": 100, "label": f"{c3 // 1000} k", "reached": pts_actuels >= c3},
            ],
        }
        instructions = [
            {
                "title": act,
                "description": j_info["conseil_r4"],
                "synergy_class": "violet" if kvk_day_actif in (2, 3) else "red",
                "synergy_label": f"KvK Prep · Jour {kvk_day_actif}",
                "points": "Prioritaire",
            }
            for act in j_info["actions_cles"]
        ]
    elif event_actif_du_jour is not None:
        titre_actif = (
            getattr(event_actif_du_jour, "titre_personnalise", "")
            or (
                event_actif_du_jour.get_type_event_display()
                if hasattr(event_actif_du_jour, "get_type_event_display")
                else "Événement en cours"
            )
        )
        current_event = {
            "actif": True,
            "title": titre_actif,
            "points": 0,
            "points_goal": 0,
            "pct_fill": 100,
            "paliers": [],
        }
        instructions = [
            {
                "title": f"Participer à {titre_actif}",
                "description": getattr(event_actif_du_jour, "consignes", "") or "Suivez les horaires et consignes annoncés par vos R4/R5.",
                "synergy_class": "red",
                "synergy_label": "Alliance",
                "points": "Actif",
            },
            {
                "title": "Conserver vos stocks KvK (Truegold, Éclats, Marks, Speedups)",
                "description": "Ne dépensez pas vos réserves d'amélioration tant que le KvK Prep n'a pas démarré.",
                "synergy_class": "violet",
                "synergy_label": "Préparation KvK",
                "points": "Épargne",
            },
        ]
    else:
        # Aucun événement actif aujourd'hui (ex. KvK commence demain et n'est pas encore programmé)
        prochain_ev = next(
            (ev for ev in events_programmes if _to_date(ev.date_debut) > today_date),
            None,
        )
        sous_titre = (
            f"Prochain événement programmé : {getattr(prochain_ev, 'titre_personnalise', '') or prochain_ev.get_type_event_display()} ({_to_date(prochain_ev.date_debut).strftime('%d/%m')})"
            if prochain_ev
            else "Aucun événement programmé dans le calendrier R4/R5 (KvK à venir)."
        )
        current_event = {
            "actif": False,
            "title": "Aucun événement actif — Mode Épargne",
            "subtitle": sous_titre,
            "points": 0,
            "points_goal": 0,
            "pct_fill": 0,
            "paliers": [],
        }
        instructions = [
            {
                "title": "Conserver tous vos Accélérateurs (Construction, Recherche, Entraînement)",
                "description": "Attendez l'ouverture officielle du KvK Prep (J1 Construction, J2 Recherche, J4 Troupes).",
                "synergy_class": "red",
                "synergy_label": "KvK Prep J1–J4",
                "points": "0 dépense",
            },
            {
                "title": "Garder vos Truegold, Visions d'Artisan & Forgehammers",
                "description": "Chaque pièce dépensée hors événement perd des milliers de points de coffres.",
                "synergy_class": "violet",
                "synergy_label": "KvK Prep J1 & J5",
                "points": "0 dépense",
            },
            {
                "title": "Conserver vos Éclats de Héros & Taming Marks",
                "description": "Réservez-les pour les journées Héros (J2) et Familiers (J3).",
                "synergy_class": "violet",
                "synergy_label": "KvK Prep J2 & J3",
                "points": "0 dépense",
            },
            {
                "title": "Faire uniquement vos quêtes quotidiennes & récoltes",
                "description": "Complétez vos missions journalières sans entamer les packs de votre sac.",
                "synergy_class": "",
                "synergy_label": "Routine",
                "points": "Quotidien",
            },
        ]

    # 3. Ressources à prioriser (colonne latérale)
    acc_const_h = inv_dict.get("Accélérateurs Construction (min)", 0) // 60
    acc_univ_h = inv_dict.get("Accélérateurs Universels (min)", 0) // 60
    truegold_qte = inv_dict.get("Truegold (Or Pur)", 0)
    eclats_or = inv_dict.get("Éclats Héros Mythique (Or)", 0)

    conseil_action = "À investir aujourd'hui." if kvk_day_actif == 1 else "À conserver pour le KvK."

    priority_resources = [
        {
            "code": "TG",
            "icon_cls": "",
            "name": "Truegold (Or Pur)",
            "stock": f"{truegold_qte:,}",
            "advice": conseil_action,
            "pct": min(100, int((truegold_qte / 300) * 100)),
        },
        {
            "code": "CST",
            "icon_cls": "orange",
            "name": "Accélérateurs Construction",
            "stock": f"{acc_const_h} h",
            "advice": conseil_action,
            "pct": min(100, int((acc_const_h / 120) * 100)),
        },
        {
            "code": "UNV",
            "icon_cls": "blue",
            "name": "Accélérateurs Universels",
            "stock": f"{acc_univ_h} h",
            "advice": "Gardez en réserve pour le KvK.",
            "pct": min(100, int((acc_univ_h / 200) * 100)),
        },
        {
            "code": "SHR",
            "icon_cls": "violet",
            "name": "Éclats Héros Mythique",
            "stock": f"{eclats_or}",
            "advice": "À conserver pour le Jour 2 Héros.",
            "pct": min(100, int((eclats_or / 175) * 100)),
        },
    ]

    return {
        "kingdom": kingdom_num,
        "upcoming_days": upcoming_days,
        "current_event": current_event,
        "instructions": instructions,
        "priority_resources": priority_resources,
    }



@login_required
def dashboard_evenements(request):
    maintenant = timezone.now()
    fenetre_prepa = maintenant + timedelta(hours=24)

    # Lecture des événements actifs publiés dans l'Agenda Officiel R4/R5
    evenements_alliance = []
    outils_actifs = {}
    for evt_a in EvenementAlliance.objects.filter(actif=True, date_heure_utc__lte=fenetre_prepa):
        duree = max(1, int(evt_a.duree_jours or 1))
        fin_utc = evt_a.date_heure_utc + timedelta(days=duree, hours=6)
        if fin_utc < maintenant:
            continue
        evenements_alliance.append({
            "obj": evt_a,
            "est_en_cours": evt_a.date_heure_utc <= maintenant,
            "iso_debut": evt_a.date_heure_utc.isoformat(),
            "categorie_label": evt_a.get_categorie_display(),
        })
        if evt_a.outil_slug:
            outils_actifs[evt_a.outil_slug] = evt_a

    inv_dict = {
        it.item: it.stock_actuel
        for it in InventaireItem.objects.filter(joueur=request.user)
    }

    if request.method == "POST" and request.POST.get("action") == "valider_panier_boutique":
        boutique_id = request.POST.get("boutique_id")
        boutique = BoutiqueEvenement.objects.filter(id=boutique_id, actif=True).first()
        if boutique:
            inv_monnaie = InventaireItem.objects.filter(
                joueur=request.user,
                item=boutique.nom_monnaie,
            ).first()
            solde_actuel = int(inv_monnaie.stock_actuel) if inv_monnaie else 0

            nb_lignes = int(request.POST.get("nb_lignes") or 0)
            cout_total = 0
            achats_a_crediter = []

            for i in range(nb_lignes):
                res_id = request.POST.get(f"res_id_{i}")
                qte = max(0, int(request.POST.get(f"qte_{i}") or 0))
                if not res_id or qte <= 0:
                    continue
                res_obj = RessourceBoutiqueEvenement.objects.filter(id=res_id, boutique=boutique).first()
                if not res_obj:
                    continue
                cout_ligne = qte * max(1, int(res_obj.cout_monnaie))
                if cout_total + cout_ligne <= solde_actuel:
                    cout_total += cout_ligne
                    achats_a_crediter.append((res_obj, qte))

            if achats_a_crediter and inv_monnaie:
                inv_monnaie.stock_actuel = max(0, solde_actuel - cout_total)
                inv_monnaie.save(update_fields=["stock_actuel"])
                for res_obj, qte in achats_a_crediter:
                    _crediter_ressource_inventaire(request.user, res_obj, qte)
                messages.success(
                    request,
                    f"✅ Panier {boutique.nom} validé : -{cout_total:,} {boutique.nom_monnaie} débités et ressources ajoutées à votre Inventaire !",
                )
            else:
                messages.warning(request, f"⚠️ Solde de {boutique.nom_monnaie} insuffisant pour valider ce panier.")
        return redirect("events:dashboard")

    contexte = {
        "est_officier": _est_officier(request.user),
        "maintenant_utc": maintenant,
        "evenements_alliance": evenements_alliance,
        "mob_event": outils_actifs.get("mobilization"),
        "armement_event": outils_actifs.get("armament-gear") or outils_actifs.get("armament-shard"),
        "evenements": [],
        "event_actif": None,
    }

    besoins_rm, details_rm = ({}, {})
    if contexte["mob_event"] or contexte["armement_event"]:
        besoins_rm, details_rm = _extraire_plan_avancement_joueur(request.user, inv_dict)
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
        ev_arm.date_fin_calculee = ev_arm.date_heure_utc + timedelta(days=max(1, int(ev_arm.duree_jours or 1)))
        version_arm = "hero_gear" if ev_arm.outil_slug == "armament-gear" else "hero_shard"
        mode_stock = request.GET.get("arm_stock") == "1"
        autres_ev = [item["obj"] for item in evenements_alliance if item["obj"].id != ev_arm.id]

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
        ev for ev in EvenementBoutiqueModele.objects.filter(actif=True)
        if (not ev.date_debut or ev.date_debut <= fenetre_prepa)
        and (not ev.date_fin or ev.date_fin >= maintenant)
    ]
    if boutiques_actives:
        slug_sel = request.GET.get("event")
        event_actif = next((b for b in boutiques_actives if b.slug == slug_sel), boutiques_actives)
        prog, _ = ProgressionEvenementJoueur.objects.get_or_create(joueur=request.user, evenement=event_actif)
        inv_monnaie, _ = InventaireItem.objects.get_or_create(
            joueur=request.user,
            item=event_actif.monnaie_boutique_nom,
            defaults={"categorie": "Monnaies Boutiques", "stock_actuel": 0},
        )
        simu = simuler_evenement_boutique(event_actif.config_json, prog, inv_monnaie.stock_actuel)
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
        contexte.update({
            "evenements": boutiques_actives,
            "event_actif": event_actif,
            "prog": prog,
            "simu": simu,
            "piste_paliers": piste_paliers,
            "missions": event_actif.config_json.get("missions", []),
            "solde_monnaie_boutique": inv_monnaie.stock_actuel,
        })

# 4. Boutiques permanentes & d'événements gérées dans l'Admin (Trial, Tidal, Swordland, Arène, etc.)
    boutiques_permanentes = []
    for b in BoutiqueEvenement.objects.filter(actif=True).prefetch_related("ressources").order_by("ordre", "nom"):
        solde_joueur = inv_dict.get(b.nom_monnaie, 0)
        articles = []
        for r in b.ressources.filter(disponible=True).order_by("ordre", "-score_base"):
            prix = max(1, r.cout_monnaie)
            max_par_solde = solde_joueur // prix
            achetables = min(max_par_solde, r.limite_achat_max) if r.limite_achat_max > 0 else max_par_solde
            articles.append({
                "obj": r,
                "achetables": achetables,
                "cout_max_limite": prix * r.limite_achat_max if r.limite_achat_max > 0 else None,
            })
        boutiques_permanentes.append({
            "boutique": b,
            "solde_joueur": solde_joueur,
            "articles": articles,
        })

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

    contexte.update(_construire_donnees_hub_events(request.user, inv_dict))
    return render(request, "events/dashboard.html", contexte)



@login_required
@require_POST
def sauvegarder_simulation_event(request, slug):
    event_obj = get_object_or_404(EvenementBoutiqueModele, slug=slug)
    prog, _ = ProgressionEvenementJoueur.objects.get_or_create(joueur=request.user, evenement=event_obj)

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

    messages.success(request, f"✅ Simulation et solde « {event_obj.monnaie_boutique_nom} » enregistrés !")
    return redirect(f"/events/?event={event_obj.slug}")


@login_required
@require_POST
def crediter_gains_inventaire(request, slug):
    event_obj = get_object_or_404(EvenementBoutiqueModele, slug=slug)
    prog, _ = ProgressionEvenementJoueur.objects.get_or_create(joueur=request.user, evenement=event_obj)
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
        ajouts.append(f"+{simu['bons_gagnes_commandes']:,} {event_obj.monnaie_boutique_nom}")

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
        messages.success(request, "🎒 Crédits ajoutés à votre Inventaire : " + " · ".join(ajouts))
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
        messages.error(request, "⚠️ Vous avez déjà atteint la limite quotidienne de 20 missions.")
        return redirect("events:dashboard")

    mission_id = request.POST.get("mission_id")
    multiplicateur = int(request.POST.get("multiplicateur") or 120)
    mission = INDEX_MISSIONS.get(mission_id)

    if not mission:
        messages.error(request, "Mission introuvable.")
        return redirect("events:dashboard")

    if multiplicateur == 200:
        if suivi.joker_200_utilise:
            messages.error(request, "⚠️ Votre joker quotidien 200 % a déjà été utilisé aujourd'hui.")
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
    histo.append({
        "heure": timezone.now().strftime("%H:%M"),
        "label": mission["label"],
        "multiplicateur": multiplicateur,
        "points": pts,
    })
    suivi.historique_missions_json = histo

    if request.POST.get("deduire_stock") == "on" and mission.get("cle_stock"):
        nom_inv = MAPPING_DEDUCTION_INVENTAIRE.get(mission["cle_stock"])
        if nom_inv:
            inv_obj = InventaireItem.objects.filter(joueur=request.user, item=nom_inv).first()
            if inv_obj:
                inv_obj.stock_actuel = max(0, inv_obj.stock_actuel - int(mission["cout"]))
                inv_obj.save(update_fields=["stock_actuel"])

    suivi.save()
    messages.success(request, f"🏆 Mission validée ({multiplicateur} %) : +{pts} pts ({suivi.slots_utilises}/20).")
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
    messages.info(request, "🔄 Compteur quotidien Mobilisation d'Alliance réinitialisé (0/20).")
    return redirect("events:dashboard")


@login_required
def centre_evenements(request):
    """Tableau de bord unifié des événements : Super-Cycle 28j, Agenda R4/R5 et instances joueur."""
    date_sg_str = request.GET.get("ref_sg", "2026-07-27")
    try:
        date_ref = date.fromisoformat(date_sg_str)
    except ValueError:
        date_ref = date(2026, 7, 27)

    etat_cycle = calculer_etat_supercycle(date_ref_sg=date_ref)
    maintenant_utc = timezone.now()

    evenements_alliance = []
    for evt_a in EvenementAlliance.objects.filter(actif=True):
        fin_utc = evt_a.date_heure_utc + timedelta(days=evt_a.duree_jours, hours=6)
        if fin_utc < maintenant_utc:
            continue
        evenements_alliance.append({
            "obj": evt_a,
            "est_en_cours": evt_a.date_heure_utc <= maintenant_utc,
            "iso_debut": evt_a.date_heure_utc.isoformat(),
            "categorie_label": evt_a.get_categorie_display(),
        })

    mes_evenements = Evenement.objects.filter(joueur=request.user).order_by("date_debut", "nom")
    modeles_dispos = ModeleEvenement.objects.filter(actif=True).order_by("prochaine_date_debut", "nom")

    return render(
        request,
        "events/dashboard.html",
        {
            "etat_cycle": etat_cycle,
            "ref_sg_str": date_ref.isoformat(),
            "routine": ROUTINE_QUOTIDIENNE_OFFICIELLE,
            "evenements_alliance": evenements_alliance,
            "mes_evenements": mes_evenements,
            "modeles_dispos": modeles_dispos,
            "est_officier": _est_officier(request.user),
            "maintenant_utc": maintenant_utc,
        },
    )


@login_required
@require_POST
def instancier_modele_evenement(request, modele_id: int):
    modele = get_object_or_404(ModeleEvenement, id=modele_id, actif=True)
    evt = modele.instancier_pour_joueur(request.user)
    messages.success(request, f"🎯 Événement « {evt.nom} » ajouté à votre suivi personnel !")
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
    from core.hero_engine import construire_tableau_bord_heros, evaluer_generation_serveur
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
            duree_min = 5 * 18 * 60 if "5 sous-paliers" in rm.get("action", "") else 24 * 60
            cumul_min_j1 += duree_min
            speedup_ok = budget_const_min >= cumul_min_j1

            ameliorations[1].append({
                "titre": f"🏰 {rm.get('batiment', 'Bâtiment')} — {rm.get('action', '')}",
                "cout": f"{rm.get('cout_txt') or statut} · ⏱️ ~{_formater_duree_heures(duree_min)}",
                "faisable": faisable_tg and speedup_ok,
                "url": "/batiments/",
            })

    if acc_const_min > 0:
        ameliorations[1].append({
            "titre": f"⚡ Vider vos Speedups Construction ({_formater_duree_heures(acc_const_min)}) après Aide d'Alliance + Ministre Intérieur",
            "cout": f"+{(acc_const_min // 60) * 1800:,} pts KvK",
            "faisable": True,
            "url": "/batiments/",
        })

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
            ameliorations[1].append({
                "titre": f"💎 Charme (70 pts/pt) : {r.get('action', 'Amélioration charme')}",
                "cout": f"{r.get('guides', 0)} Guides · {r.get('designs', 0)} Plans · {r.get('secrets', 0)} Secrets",
                "faisable": True,
                "url": "/gear/",
            })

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
        ameliorations[2].append({
            "titre": f"🎡 Hero Roulette ({hero_vedette_court}) : viser le palier {sim_roul['nb_spins_cible']} tirages (packs ×10)",
            "cout": f"+{sim_roul['points_kvk_j2']:,} pts KvK · ~{sim_roul['total_eclats_gagnes']} éclats ({sim_roul['cout_cible']:,} 💎)",
            "faisable": True,
            "url": "/events/roulette/",
        })
    else:
        ameliorations[2].append({
            "titre": f"🎡 Hero Roulette : garder vos {gemmes_roulette:,} 💎 (attendre le palier 35 tirages)",
            "cout": f"Actuel : {sim_roul['max_spins_financables']} / 35 spins min.",
            "faisable": False,
            "url": "/events/roulette/",
        })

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
        etapes_triees = sorted(bilan_h.get("etapes", []), key=lambda x: (not bool(x.get("faisable")), x.get("manque", 0)))
        for et in etapes_triees[:3]:
            cout_ec = et.get("cout") or et.get("cout_eclats") or et.get("eclats_req") or 0
            manque_ec = et.get("manque", 0)
            faisable_h = bool(et.get("faisable", False))
            ameliorations[2].append({
                "titre": f"👑 {et.get('hero', 'Héros')} : {et.get('de', '')}⭐ → {et.get('vers', '')}⭐",
                "cout": f"Coût : {cout_ec} éclats" + ("" if faisable_h else f" (Manque {manque_ec})"),
                "faisable": faisable_h,
                "url": "/heros/",
            })

    emb_gen = inv_map.get("Emblèmes d'Affinité Génériques", 0) + inv_map.get("Emblèmes d'Affinité Expert", 0)
    man_exp = inv_map.get("Manuscrits d'Expert (Manuscripts)", 0)
    if emb_gen > 0 or man_exp > 0:
        ameliorations[2].append({
            "titre": f"🎓 Master Academy : dépenser {emb_gen} Emblèmes (6 000 pts/u) & {man_exp} Manuscrits (60 pts/u)",
            "cout": f"+{(emb_gen * 6000) + (man_exp * 60):,} pts KvK",
            "faisable": True,
            "url": "/masters/",
        })

    etat_acad = getattr(user, "etat_academie", None)
    total_acc_rech = acc_rech_min + acc_univ_min
    if etat_acad:
        bilan_tech = construire_optimiseur_academie(
            niveaux_actuels=etat_acad.niveaux_tech_json or {},
            niveau_academie=etat_acad.niveau_academie,
            bonus_vitesse_pct=etat_acad.bonus_vitesse_pct,
            angle_recherche=etat_acad.angle_recherche,
            arbres_cibles=etat_acad.arbres_cibles_json or ["GROWTH", "ECONOMY", "BATTLE"],
            budget_accel_secondes=total_acc_rech * 60,
        )
        etapes_tech = (
            bilan_tech.get("etapes_optimales")
            or bilan_tech.get("ordre_optimal")
            or bilan_tech.get("etapes")
            or []
        )
        for step in etapes_tech[:2]:
            nom_t = step.get("nom_fr") or step.get("nom") or step.get("title") or "Technologie"
            niv_t = step.get("vers_niveau") or step.get("step") or step.get("next_level") or ""
            ameliorations[2].append({
                "titre": f"🔬 Recherche : {nom_t}" + (f" (Niv. {niv_t})" if niv_t else ""),
                "cout": f"⏱️ {step.get('duree_txt') or step.get('temps_txt') or 'Speedups'}",
                "faisable": bool(step.get("faisable_budget", True)),
                "url": "/recherches/",
            })

    if acc_rech_min > 0:
        ameliorations[2].append({
            "titre": f"⚡ Consommer vos Speedups Recherche ({_formater_duree_heures(acc_rech_min)}) avec Ministre Science",
            "cout": f"+{(acc_rech_min // 60) * 1800:,} pts KvK",
            "faisable": True,
            "url": "/recherches/",
        })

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
                "medallions": inv_map.get("Médaillons de Promotion (Promotion Medallions)", 0),
                "common_marks": common_m,
                "adv_marks": adv_m,
            },
            age_serveur=age_srv,
        )
        for rm in bilan_pets.get("roadmap", [])[:2]:
            ameliorations[3].append({
                "titre": f"🐺 Avancement Familier : {rm.get('action', '')}",
                "cout": rm.get("timing", ""),
                "faisable": True,
                "url": "/pets/",
            })
        if adv_m > 0:
            ameliorations[3].append({
                "titre": f"🎲 Raffiner Familiers Gen 3+ avec vos {adv_m} Advanced Taming Marks (15 000 pts/u)",
                "cout": f"+{adv_m * 15000:,} pts KvK",
                "faisable": True,
                "url": "/pets/",
            })
        if common_m > 0:
            ameliorations[3].append({
                "titre": f"🎲 Raffiner avec vos {common_m} Common Taming Marks (1 150 pts/u)",
                "cout": f"+{common_m * 1150:,} pts KvK",
                "faisable": True,
                "url": "/pets/",
            })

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
                ameliorations[4].append({
                    "titre": f"⚔️ Promouvoir {qte_p:,} {caserne.get('classe', '')} ({caserne.get('tier_actuel', '')} → {caserne.get('tier_cible', 'T10')})",
                    "cout": f"⏱️ {caserne.get('temps_promo_txt', 'Prêt')} (1,8× plus rentable)",
                    "faisable": True,
                    "url": "/troupes/",
                })

    if acc_train_min > 0:
        ameliorations[4].append({
            "titre": f"🪖 Entraînement massif : consommer {_formater_duree_heures(acc_train_min)} de Speedups Entraînement (Ministre Éducation +50%)",
            "cout": f"+{(acc_train_min // 60) * 2100:,} pts KvK",
            "faisable": True,
            "url": "/troupes/",
        })

    mithril_stock = inv_map.get("Mithril (Ascension Red Gear)", 0)
    if mithril_stock > 0:
        ameliorations[4].append({
            "titre": f"✨ Ascension Red Gear : consommer {mithril_stock} Mithril (40 000 pts/u)",
            "cout": f"+{mithril_stock * 40000:,} pts KvK",
            "faisable": True,
            "url": "/gear/",
        })

    # =========================================================================
    # JOUR 5 : SPRINT FINAL — GOVERNOR GEAR, HERO GEAR (HAMMERS/WIDGETS) & RELIQUATS
    # =========================================================================
    tc_obj = user.batiments.filter(nom__icontains="Centre-Ville").first() if hasattr(user, "batiments") else None
    tc_niv = tc_obj.niveau_actuel if tc_obj else 30

    if hasattr(user, "gov_gear") and user.gov_gear.exists() and hasattr(user, "quotas_gov_gear"):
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
            ameliorations[5].append({
                "titre": f"🛡️ Gov Gear (Jour unique · 36 pts/pt) : {r.get('action', 'Amélioration pièce')}",
                "cout": f"{r.get('satin_req', 0)} Satin · {r.get('threads_req', 0)} Fils · {r.get('vision_req', 0)} Visions",
                "faisable": True,
                "url": "/gear/",
            })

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
            ameliorations[5].append({
                "titre": f"🗡️ Hero Gear (4 000 pts/Hammer) : {lib}",
                "cout": f"{r.get('hammers_req', 0)} Forgehammers · {r.get('xp_req', 0):,} EXP",
                "faisable": True,
                "url": "/gear/",
            })

    if acc_univ_min > 0:
        ameliorations[5].append({
            "titre": f"⚡ Écouler vos Speedups Universels restants ({_formater_duree_heures(acc_univ_min)}) sur Recherche / Construction",
            "cout": f"Jusqu'à +{(acc_univ_min // 60) * 1800:,} pts KvK",
            "faisable": True,
            "url": "/recherches/",
        })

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

    troupes_a_prom = (
        sum(int(t.qte_a_promouvoir or 0) for t in request.user.troupes.all())
        if hasattr(request.user, "troupes")
        else 0
    )

    stocks = {
        "truegold": inv_map.get("Truegold (Or Pur)", 0),
        "tempered_tg": inv_map.get("Tempered Truegold (TTG)", 0),
        "speedup_construction_1h": inv_map.get("Accélérateurs Construction (min)", 0) // 60,
        "speedup_general_1h": inv_map.get("Accélérateurs Universels (min)", 0) // 60,
        "charm_design": inv_map.get("Charm Design (Plan de Charme)", 0),
        "charm_guide": inv_map.get("Charm Guide (Guide de Charme)", 0),
        "roulette_spin": sim_roulette["max_spins_financables"],
        "mythic_hero_shard": inv_map.get("Éclats Héros Mythique (Or)", 0),
        "epic_hero_shard": inv_map.get("Éclats Héros Épique (Violet)", 0),
        "master_emblem": inv_map.get("Emblèmes d'Affinité Génériques", 0) + inv_map.get("Emblèmes d'Affinité Expert", 0),
        "master_manuscript": inv_map.get("Manuscrits d'Expert (Manuscripts)", 0),
        "speedup_research_1h": inv_map.get("Accélérateurs Recherche (min)", 0) // 60,
        "truegold_dust": inv_map.get("Truegold Dust (War Academy T11)", 0),
        "adv_taming_mark": inv_map.get("Marques de Dressage Avancées (Advanced Marks)", 0),
        "common_taming_mark": inv_map.get("Marques de Dressage Communes (Common Marks)", 0),
        "pet_adv_materials": inv_map.get("Manuels de Croissance (Growth Manuals)", 0) + inv_map.get("Potions Nutritives (Nutrient Potions)", 0),
        "troops_to_promote": troupes_a_prom,
        "speedup_training_1h": inv_map.get("Accélérateurs Entraînement (min)", 0) // 60,
        "mithril": inv_map.get("Mithril (Ascension Red Gear)", 0),
        "artisan_vision": inv_map.get("Visions d'Artisan (Artisan's Vision)", 0),
        "gilded_threads": inv_map.get("Fils Dorés (Gilded Threads)", 0),
        "forgehammer": inv_map.get("Forgehammer (Marteau de Forge)", 0),
        "exclusive_widget": inv_map.get("Coffres Équipement Mythique Héros", 0),
    }

    objectifs_custom = {}
    if request.method == "POST":
        if "olander_lvl" in request.POST:
            olander_lvl = max(0, min(10, int(request.POST.get("olander_lvl") or 0)))
        for j in JOURS_KVK_PREP:
            num_j = j["jour"]
            if f"obj_j{num_j}" in request.POST:
                objectifs_custom[num_j] = max(10_000, int(request.POST.get(f"obj_j{num_j}") or 200_000))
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
        },
    )


@login_required
def matrice_synergies_events(request):
    maintenant = timezone.now()
    fenetre_prepa = maintenant + timedelta(hours=24)
    filtre_prets = request.GET.get("prets") == "1"

    events_actifs = []
    slugs_actifs = set()
    for evt_a in EvenementAlliance.objects.filter(actif=True, date_heure_utc__lte=fenetre_prepa):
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
            "jetons_disponibles": max(0, int(request.POST.get("jetons_disponibles") or 0)),
            "cartes_retournees": max(0, min(10, int(request.POST.get("cartes_retournees") or 0))),
            "wish_trouve": request.POST.get("wish_trouve") == "on",
            "multiplicateur_actif": max(1, int(request.POST.get("multiplicateur_actif") or 1)),
            "cartes_haute_valeur_restantes": max(0, min(9, int(request.POST.get("cartes_haute_valeur_restantes") or 0))),
            "jetons_deja_depenses_event": max(0, int(request.POST.get("jetons_deja_depenses_event") or 0)),
            "objectif_joueur": request.POST.get("objectif_joueur", "AUTO"),
        }

        # Sauvegarde optionnelle du stock de Jetons de Fortune dans l'inventaire
        if request.POST.get("sauvegarder_jetons") == "on":
            InventaireItem.objects.update_or_create(
                joueur=request.user,
                item="Jetons de Fortune (Fortune Tokens)",
                defaults={"categorie": "Événements", "stock_actuel": params["jetons_disponibles"]},
            )
            messages.success(request, f"🔮 Stock de {params['jetons_disponibles']} Jetons de Fortune enregistré dans votre inventaire.")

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
    if "dressage" in nom or "pet" in nom or "familier" in nom or "sérum" in nom or "serum" in nom:
        return "food"
    if "téléporteur" in nom or "teleport" in nom:
        return "tp_avance"
    if "accélérateur" in nom or "accelerateur" in nom or "speedup" in nom:
        return "accel"
    return ""


def _calculer_achats_optimises_joueur(user, inv_dict: dict) -> list[dict]:
    from core.building_engine import construire_tableau_bord_batiments
    from core.hero_engine import CATALOGUE_37_HEROS, construire_tableau_bord_heros, evaluer_generation_serveur
    from core.pet_engine import construire_tableau_bord_pets

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    gen_info = evaluer_generation_serveur(age_srv)
    gen_max = gen_info["gen_actuelle"]

    tc_obj = user.batiments.filter(nom__icontains="Centre-Ville").first() if hasattr(user, "batiments") else None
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
        "mithril": max(0, 10 - stock_mithril) if (tc_niv >= 30 and age_srv >= 40) else 0,
        "hammers": max(0, 40 - stock_hammers),
        "vision": 0,
        "threads": 0,
        "satin": 0,
        "designs": max(0, 20 - stock_designs),
        "secrets": max(0, 10 - stock_secrets),
        "hero_shards": max(0, 150 - inv_dict.get("Éclats Héros Mythique (Or)", 0)),
        "truegold": max(0, 300 - inv_dict.get("Truegold (Or Pur)", 0)) if (tc_niv >= 28 or age_srv >= 65) else 0,
        "masters": max(0, 50 - inv_dict.get("Emblèmes d'Affinité Expert", 0)) if age_srv >= 95 else 0,
        "food": max(0, 5000 - inv_dict.get("Nourriture de Familier (Pet Food)", 0)) if age_srv >= 55 else 0,
        "adv_marks": max(0, 15 - inv_dict.get("Marques de Dressage Avancées (Advanced Marks)", 0)) if age_srv >= 55 else 0,
        "tp_avance": max(0, 6 - inv_dict.get("Téléporteur Avancé", 0)),
        "accel": max(0, 3000 - inv_dict.get("Accélérateurs Universels (min)", 0)),
    }
    raisons_specifiques = {}

    heros_joueur_map = {}
    rarete_par_nom = {h["nom"].strip().lower(): h.get("rarete", "Mythique") for h in CATALOGUE_37_HEROS}
    etapes_mythiques = []
    etapes_epiques = []


    # 1. Analyse Roadmap Governor Gear (les 6 prochaines étapes cumulent les besoins réels)
    if hasattr(user, "gov_gear") and user.gov_gear.exists() and hasattr(user, "quotas_gov_gear"):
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
            raisons_specifiques["vision"] = f"Gov Gear : manque ~{manques['vision']} Visions ({prochaine_piece or 'paliers suivants'})"
        if cumul_thr > stock_threads:
            manques["threads"] = cumul_thr - stock_threads
            raisons_specifiques["threads"] = f"Gov Gear : manque ~{manques['threads']} Fils Dorés ({prochaine_piece or 'paliers suivants'})"
        if cumul_sat > stock_satin:
            manques["satin"] = cumul_sat - stock_satin

    # 2. Analyse Roadmap Hero Gear
    if hasattr(user, "hero_gear") and user.hero_gear.exists():
        rm_hg = simuler_roadmap_hero_gear(
            list(user.hero_gear.values()),
            {"xp_gear": inv_dict.get("EXP d'Équipement Héros (Points)", 0), "hammers": stock_hammers, "mythic_gear": stock_mythic_gear, "mithril": stock_mithril},
            ratios,
            {"Défense": 1.3, "Attaque": 1.3, "PV (Santé)": 1.2, "Létalité": 1.2},
            pas_xp=5,
            tc_niveau=tc_niv,
            age_serveur=age_srv,
        )
        cumul_ham = sum(int(s.get("hammers_req", 0)) for s in rm_hg[:6])
        if cumul_ham > stock_hammers:
            manques["hammers"] = cumul_ham - stock_hammers
            raisons_specifiques["hammers"] = f"Hero Gear : manque ~{manques['hammers']} Forgehammers sur les prochains paliers"

    # 3. Analyse Héros (strictement séparée entre Mythiques et Épiques)
    heros_joueur_map = {}
    rarete_par_nom = {h["nom"].strip().lower(): h.get("rarete", "Mythique") for h in CATALOGUE_37_HEROS}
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
            raisons_specifiques["hero_shards"] = f"{top_m['hero']} → {top_m['vers']}⭐ (éclats mythiques)"

        etapes_epiques = [
            et for et in bilan_h["etapes"]
            if "épique" in rarete_par_nom.get(str(et.get("hero", "")).strip().lower(), "").lower()
        ]

        if etapes_mythiques:
            top_m = etapes_mythiques
            raisons_specifiques["hero_shards"] = f"{top_m['hero']} → {top_m['vers']}⭐ (éclats mythiques)"

    # 4. Analyse Bâtiments Truegold & Familiers
    if hasattr(user, "batiments") and user.batiments.exists():
        bilan_b = construire_tableau_bord_batiments(user.batiments.all(), {"truegold": inv_dict.get("Truegold (Or Pur)", 0)})
        for rm in bilan_b["roadmap"][:2]:
            if "Manque" in rm.get("statut", ""):
                manques["truegold"] += 200
                raisons_specifiques["truegold"] = f"{rm['batiment']} : {rm['action']}"

        if hasattr(user, "pets") and user.pets.exists() and age_srv >= 55:
            bilan_p = construire_tableau_bord_pets(user.pets.all(), {}, age_serveur=age_srv)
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
    qs_ressources = RessourceBoutiqueEvenement.objects.filter(disponible=True, boutique__actif=True).select_related("boutique")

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
        achetables = min(max_solde, r.limite_achat_max) if r.limite_achat_max > 0 else max_solde

        cat_label, sous_titre = LABELS_CATEGORIES_ACHATS.get(cle, ("🎯 Progression", ""))
        manque_val = manques.get(cle, 0)
        raison_detail = raisons_specifiques.get(cle) or r.condition or sous_titre
        score_item = r.score_base
        nom_low = r.nom_ressource.lower()
        

        if cle == "hero_shards":
            if "épique" in nom_low or "violet" in nom_low:
                if etapes_epiques:
                    top_e = etapes_epiques[0]
                    manque_val = int(top_e.get("manque", 0))
                    raison_detail = f"{top_e['hero']} → {top_e['vers']}⭐ (éclats épiques)"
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
                        raison_detail = f"{hero_cible} : {h_obj.etoiles:.1f}⭐ → 4.0⭐ (nominatif)"

        est_urgent = manque_val > 0
        if not est_urgent:
            continue

        score = score_item + 25 + (15 if achetables > 0 else 0)
        recommandations.append({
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
        })

    recommandations.sort(key=lambda x: (-x["score"], -x["achetables"], x["ressource"].cout_monnaie))
    return recommandations

@login_required
def hero_roulette_planner(request):
    from core.hero_engine import evaluer_generation_serveur
    from core.roulette_engine import simuler_hero_roulette

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    gen_srv = evaluer_generation_serveur(age_srv)["gen_actuelle"]

    inv_gemmes = (
        InventaireItem.objects.filter(joueur=request.user, item="Gemmes (Hero Roulette - 1500/tirage)")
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
