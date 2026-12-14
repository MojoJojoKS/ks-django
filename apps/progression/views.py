import json
import os

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import InventaireItem, PreferenceRoutineJoueur
from apps.alliance.models import ConfigurationServeur
from apps.events.views import _extraire_plan_avancement_joueur
from core.building_engine import (
    CATALOGUE_BATIMENTS,
    construire_tableau_bord_batiments,
    evaluer_timeline_truegold,
)
from core.governor_duel_engine import generer_composition_governor_duel
from core.hero_engine import (
    CATALOGUE_37_HEROS,
    STRATEGIES_HEROS,
    analyser_hero_drill_camp,
    calculer_cout_objectif_hero,
    calculer_formations_tactiques,
    classer_equipement_depuis_fiches,
    classer_equipement_garnison,
    construire_tableau_bord_heros,
    evaluer_generation_serveur,
    simuler_plan_heros,
)
from core.island_engine import simuler_plan_ile
from core.master_engine import (
    ORDRES_PRIORITE_GUIDE,
    charger_referentiel_masters,
    construire_tableau_bord_masters,
    evaluer_disponibilite_masters_serveur,
)
from core.mightpulse_client import MightPulseError, obtenir_client_mightpulse
from core.pet_engine import (
    CATALOGUE_14_PETS,
    STRATEGIES_PETS,
    construire_tableau_bord_pets,
    evaluer_timeline_pets_serveur,
)
from core.pet_master_engine import (
    charger_json_safe,
    simuler_plan_experts,
    simuler_plan_pets,
)
from core.progression_tracker_engine import (
    DETAILS_OBJECTIFS_PILIERS,
    analyser_piliers_synergie,
    evaluer_9_piliers,
    extraire_puissances_bilan_ocr,
    generer_diagnostic_pilier_complet,
)
from core.research_engine import (
    charger_referentiel_recherches,
    extraire_catalogue_technologies,
    simuler_roadmap_recherches,
)
from core.routine_engine import calculer_timers_utc, construire_checklist_quotidienne
from core.synergy_engine import construire_resume_accueil_events
from core.tech_engine import (
    ANGLES_RECHERCHE,
    appliquer_prerequis_cascades,
    construire_optimiseur_academie,
)
from core.troop_engine import TIERS_TROUPES, construire_tableau_bord_troupes

from .models import (
    BatimentJoueur,
    EtatAcademieJoueur,
    EtatIleJoueur,
    ExpertJoueur,
    HeroJoueur,
    OrientationRechercheJoueur,
    PetJoueur,
    RelevePuissanceJoueur,
    RoutineQuotidienneJoueur,
    SeuilServeurPilier,
    TroupeJoueur,
)

MULTIPLICATEURS_TIER = {"T6": 18, "T7": 26, "T8": 38, "T9": 55, "T10": 80, "T11": 115}


@login_required
@require_POST
def toggle_tache_routine(request):
    try:
        data = json.loads(request.body)
        tache_id = str(data.get("tache_id", "")).strip()
    except (json.JSONDecodeError, TypeError):
        return JsonResponse({"erreur": "Données invalides"}, status=400)

    if not tache_id:
        return JsonResponse({"erreur": "Identifiant de tâche manquant"}, status=400)

    timers = calculer_timers_utc()
    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1

    pref, _ = PreferenceRoutineJoueur.objects.get_or_create(joueur=request.user)
    routine_jour, _ = RoutineQuotidienneJoueur.objects.get_or_create(
        joueur=request.user,
        date_utc=timers["date_utc"],
        defaults={"mode_routine": pref.mode_routine_defaut, "taches_cochees_json": []},
    )

    coches = list(routine_jour.taches_cochees_json or [])
    if tache_id in coches:
        coches.remove(tache_id)
        est_fait = False
    else:
        coches.append(tache_id)
        est_fait = True

    routine_jour.taches_cochees_json = coches
    routine_jour.save(update_fields=["taches_cochees_json"])

    checklist = construire_checklist_quotidienne(
        age_serveur=age_srv,
        mode_routine=routine_jour.mode_routine,
        taches_cochees=coches,
    )
    total = sum(len(taches) for taches in checklist.values())
    faites = sum(1 for taches in checklist.values() for t in taches if t["est_fait"])
    pourcentage = round((faites / total) * 100) if total > 0 else 0

    return JsonResponse(
        {
            "ok": True,
            "est_fait": est_fait,
            "pourcentage": pourcentage,
            "faites": faites,
            "total": total,
            "routine_completee": total > 0 and faites == total,
        }
    )


def _initialiser_elements_manquants(user):
    EtatIleJoueur.objects.get_or_create(joueur=user)
    OrientationRechercheJoueur.objects.get_or_create(joueur=user)

    if not user.heros.exists():
        heros_init = [
            # (nom, generation, classe, actif, etoiles, niveau, arme_excl, score_front, score_back, score_conquete, score_rallye)
            ("Zoe", 2, "Infanterie", True, 4.0, 75, 4, 96, 40, 92, 95),
            ("Marlin", 2, "Archers", True, 4.0, 75, 4, 25, 98, 96, 94),
            ("Hilde", 2, "Cavalerie", True, 3.5, 70, 2, 65, 85, 86, 84),
            ("Eric", 3, "Infanterie", True, 3.5, 70, 2, 97, 35, 90, 95),
            ("Petra", 3, "Cavalerie", True, 3.5, 70, 2, 68, 92, 93, 94),
            ("Jaeger", 3, "Archers", True, 3.0, 65, 1, 20, 95, 94, 93),
            ("Helga", 1, "Infanterie", True, 4.0, 75, 4, 92, 40, 88, 90),
            ("Jabel", 1, "Cavalerie", True, 4.5, 80, 4, 72, 84, 86, 85),
            ("Saul", 1, "Archers", True, 4.0, 75, 3, 25, 88, 86, 85),
            ("Howard", 1, "Infanterie", True, 5.0, 80, 0, 85, 30, 76, 75),
            ("Chenko", 1, "Cavalerie", True, 5.0, 80, 0, 65, 80, 78, 88),
            ("Quinn", 1, "Archers", True, 5.0, 80, 0, 25, 82, 78, 76),
        ]
        HeroJoueur.objects.bulk_create(
            [
                HeroJoueur(
                    joueur=user,
                    nom=item[0],
                    generation=item[1],
                    classe=item[2],
                    actif=item[3],
                    etoiles=item[4],
                    niveau=item[5],
                    equipement_exclusif=item[6],
                    score_front=item[7],
                    score_back=item[8],
                    score_conquete=item[9],
                    score_rallye=item[10],
                )
                for item in heros_init
            ]
        )

    base_dir = settings.BASE_DIR
    pets_json = charger_json_safe(
        os.path.join(base_dir, "data", "pets.json"), key="pets"
    )
    for idx, p in enumerate(pets_json):
        PetJoueur.objects.get_or_create(
            joueur=user,
            pet_id=p["id"],
            defaults={
                "nom_fr": p["name"]["FR"],
                "generation": int(p["generation"]),
                "debloque": idx < 5,
            },
        )

    masters_json = charger_json_safe(os.path.join(base_dir, "data", "masters.json"))
    for idx, m in enumerate(masters_json):
        ExpertJoueur.objects.get_or_create(
            joueur=user,
            expert_id=m["id"],
            defaults={
                "nom": m["name"]["FR"],
                "debloque": idx < 4,
            },
        )


def _calculer_puissance_detaillee(user):
    pwr_bat = sum(
        (b.niveau_actuel * 85000) + (b.niveau_truegold * 450000)
        for b in user.batiments.all()
    )
    pwr_trp = 0
    soldats = 0
    for t in user.troupes.all():
        pwr_trp += t.effectif_total * MULTIPLICATEURS_TIER.get(t.tier_actuel, 55)
        soldats += t.effectif_total
    pwr_heros = sum(
        int(
            (h.niveau * 12000) + (h.etoiles * 280000) + (h.equipement_exclusif * 160000)
        )
        for h in user.heros.filter(actif=True)
    )
    pwr_tech = sum(
        niv * 6500 for niv in (user.config_recherche.niveaux_tech_json or {}).values()
    )
    pwr_pets = sum(
        int(p.niveau_actuel * 65000) for p in user.pets.filter(debloque=True)
    )
    pwr_experts = sum(
        int(
            (e.niveau_affinite * 25000)
            + ((e.skill_1_niv + e.skill_2_niv + e.skill_3_niv + e.skill_4_niv) * 45000)
        )
        for e in user.experts.filter(debloque=True)
    )
    pwr_hero_gear = getattr(user, "puissance_hero_gear", 4_070_000)
    pwr_gov_gear = getattr(user, "puissance_gov_gear", 4_850_000)
    pwr_gov_charms = getattr(user, "puissance_gov_charms", 3_620_000)

    total = (
        pwr_bat
        + pwr_trp
        + pwr_heros
        + pwr_tech
        + pwr_pets
        + pwr_experts
        + pwr_hero_gear
        + pwr_gov_gear
        + pwr_gov_charms
    )
    return {
        "total": total,
        "batiments": pwr_bat,
        "troupes": pwr_trp,
        "soldats": soldats,
        "heros": pwr_heros,
        "tech": pwr_tech,
        "pets": pwr_pets,
        "experts": pwr_experts,
        "hero_gear": pwr_hero_gear,
        "gov_gear": pwr_gov_gear,
        "gov_charms": pwr_gov_charms,
    }


@login_required
def dashboard_progression(request):
    _initialiser_elements_manquants(request.user)
    bilan = _calculer_puissance_detaillee(request.user)
    inv = {it.item: it.stock_actuel for it in request.user.inventaire_items.all()}
    ratios = {
        "Infanterie": request.user.ratio_infanterie,
        "Cavalerie": request.user.ratio_cavalerie,
        "Archers": request.user.ratio_archers,
    }

    # 0. Routine quotidienne (synchronisée avec ConfigurationServeur et PreferenceRoutineJoueur)
    timers = calculer_timers_utc()
    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1

    pref_routine, _ = PreferenceRoutineJoueur.objects.get_or_create(joueur=request.user)
    routine_jour, _ = RoutineQuotidienneJoueur.objects.get_or_create(
        joueur=request.user,
        date_utc=timers["date_utc"],
        defaults={
            "mode_routine": pref_routine.mode_routine_defaut,
            "taches_cochees_json": [],
        },
    )

    checklist = construire_checklist_quotidienne(
        age_serveur=age_srv,
        mode_routine=routine_jour.mode_routine,
        taches_cochees=routine_jour.taches_cochees_json or [],
    )

    total_taches = sum(len(taches) for taches in checklist.values())
    taches_faites = sum(
        1 for taches in checklist.values() for t in taches if t["est_fait"]
    )
    pourcentage_routine = (
        round((taches_faites / total_taches) * 100) if total_taches > 0 else 0
    )
    routine_completee = total_taches > 0 and taches_faites == total_taches

    # 1. Arbre de Recherches
    cfg_tech = request.user.config_recherche
    acad_obj = request.user.batiments.filter(nom__icontains="Académie").first()
    niv_academie = acad_obj.niveau_actuel if acad_obj else 25

    ref_tech = charger_referentiel_recherches(
        os.path.join(settings.BASE_DIR, "data", "research.json")
    )
    niveaux_actuels = cfg_tech.niveaux_tech_json or {}

    roadmap_tech = simuler_roadmap_recherches(
        ref_tech,
        niveaux_actuels,
        niveau_academie=niv_academie,
        vitesse_recherche_pct=cfg_tech.vitesse_recherche_pct,
        orientation=cfg_tech.orientation,
        ratios_classes=ratios,
        max_etapes=12,
    )
    catalogue_tech = extraire_catalogue_technologies(ref_tech, niveaux_actuels)

    cumul_buffs = {}
    for node in ref_tech:
        if int(node.get("Level", 0)) <= int(niveaux_actuels.get(node["Name"], 0)):
            b_type = node.get("Buff Type", "")
            b_val = float(node.get("Buff Value", 0))
            b_unit = node.get("Buff Unit", "")
            if b_type:
                cle = f"{b_type} ({b_unit})" if b_unit else b_type
                cumul_buffs[cle] = round(cumul_buffs.get(cle, 0.0) + b_val, 2)

    # 2. Héros & Formations
    heros_qs = request.user.heros.all().order_by("-generation", "-etoiles", "nom")
    heros_actifs = list(heros_qs.filter(actif=True).values())
    frontline, backline, conquete, rallyes = calculer_formations_tactiques(heros_actifs)
    plan_heros = simuler_plan_heros(
        heros_actifs,
        inv.get("Éclats Héros Mythique (Or)", 0),
        inv.get("Éclats Héros Épique (Violet)", 0),
    )

    # 3. Île, Pets & Experts
    ile = request.user.etat_ile
    etapes_ile, _, _ = simuler_plan_ile(
        {
            "fontaine": ile.fontaine_niv,
            "essence": ile.essence_stock,
            "prosp_jeu": ile.prosperite_jeu,
        }
    )

    ref_pets = charger_json_safe(
        os.path.join(settings.BASE_DIR, "data", "pets.json"), key="pets"
    )
    pets_qs = request.user.pets.all().order_by(
        "-generation", "-niveau_actuel", "nom_fr"
    )
    plan_pets = simuler_plan_pets(
        ref_pets,
        list(pets_qs.filter(debloque=True).values()),
        {"food": inv.get("Nourriture de Familier (Pet Food)", 0)},
    )

    ref_masters = charger_json_safe(
        os.path.join(settings.BASE_DIR, "data", "masters.json")
    )
    experts_qs = request.user.experts.all().order_by(
        "-debloque", "-niveau_affinite", "nom"
    )
    plan_experts = simuler_plan_experts(
        ref_masters,
        list(experts_qs.filter(debloque=True).values()),
        inv.get("Manuscrits d'Expert (Manuscripts)", 0),
        inv.get("EXP Compétence Expert", 0),
    )

    dernier_releve = RelevePuissanceJoueur.objects.filter(joueur=request.user).first()
    if dernier_releve:
        mapping_bilan = {
            "batiments": dernier_releve.building_power,
            "tech": dernier_releve.tech_power,
            "troupes": dernier_releve.troop_power,
            "heros": dernier_releve.hero_power,
            "hero_gear": dernier_releve.hero_gear_power,
            "gov_gear": dernier_releve.governor_gear,
            "gov_charms": dernier_releve.governor_charm,
            "pets": dernier_releve.pet_power,
            "experts": dernier_releve.master_power,
        }
        for k_bilan, v_mp in mapping_bilan.items():
            if v_mp > 0:
                bilan[k_bilan] = v_mp
        bilan["total"] = sum(
            bilan[k]
            for k in (
                "batiments",
                "tech",
                "troupes",
                "heros",
                "hero_gear",
                "gov_gear",
                "gov_charms",
                "pets",
                "experts",
            )
        )

    valeurs_piliers = dernier_releve.as_dict() if dernier_releve else {}
    seuils_db = dict(SeuilServeurPilier.objects.values_list("pilier", "seuil_s"))
    piliers_cards = evaluer_9_piliers(bilan, seuils_db)
    from django.urls import reverse

    urls_directes_piliers = {
        "building_power": reverse("progression:batiments_academy"),
        "tech_power": reverse("progression:recherches_academy"),
        "troop_power": reverse("progression:troupes_academy"),
        "hero_power": reverse("progression:heros_academy"),
        "hero_gear_power": reverse("gear:hero_gear"),
        "governor_gear": reverse("gear:gov_gear"),
        "governor_charm": reverse("gear:charmes"),
        "pet_power": reverse("progression:pets_academy"),
        "master_power": reverse("progression:masters_academy"),
    }
    for card in piliers_cards:
        slug_c = card.get("slug") or card.get("cle") or ""
        card["url_directe"] = urls_directes_piliers.get(
            slug_c, reverse("progression:gerer_piliers")
        )

    analyse_piliers = analyser_piliers_synergie(valeurs_piliers, seuils_db)

    inv_dict = {
        it.item: it.stock_actuel
        for it in InventaireItem.objects.filter(joueur=request.user)
    }
    besoins_rm, details_rm = _extraire_plan_avancement_joueur(request.user, inv_dict)
    widget_events = construire_resume_accueil_events(
        user=request.user,
        besoins_rm=besoins_rm,
        details_rm=details_rm,
        inv_dict=inv_dict,
    )

    from core.synergy_engine import construire_radar_hors_kvk_vs_kvk

    decalage_srv = int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0
    radar_kvk_global = construire_radar_hors_kvk_vs_kvk(
        user=request.user,
        inv_dict=inv_dict,
        age_serveur=age_srv,
        decalage_cycle=decalage_srv,
    )

    return render(
        request,
        "progression/dashboard.html",
        {
            "bilan": bilan,
            "batiments": request.user.batiments.all(),
            "troupes": request.user.troupes.all(),
            "classes_troupes": ["Infanterie", "Cavalerie", "Archers"],
            "tiers_choices": ["T6", "T7", "T8", "T9", "T10", "T11"],
            "cfg_tech": cfg_tech,
            "niv_academie": niv_academie,
            "roadmap_tech": roadmap_tech,
            "catalogue_tech": catalogue_tech,
            "cumul_buffs": cumul_buffs,
            "heros": heros_qs,
            "frontline": frontline,
            "backline": backline,
            "conquete": conquete,
            "rallyes": rallyes,
            "plan_heros": plan_heros[:8],
            "ile": ile,
            "etapes_ile": etapes_ile[:6],
            "pets": pets_qs,
            "plan_pets": plan_pets[:6],
            "experts": experts_qs,
            "plan_experts": plan_experts[:6],
            "piliers_cards": piliers_cards,
            "analyse_piliers": analyse_piliers,
            "routine_jour": routine_jour,
            "checklist": checklist,
            "pourcentage_routine": pourcentage_routine,
            "routine_completee": routine_completee,
            "widget_events": widget_events,
            "radar_kvk_global": radar_kvk_global,
        },
    )


@login_required
@require_POST
def sauvegarder_puissance_base(request):
    for b in request.user.batiments.all():
        if f"bat_niv_{b.id}" in request.POST:
            b.niveau_actuel = max(1, int(request.POST.get(f"bat_niv_{b.id}") or 25))
            b.niveau_truegold = max(0, int(request.POST.get(f"bat_tg_{b.id}") or 0))
            b.save(update_fields=["niveau_actuel", "niveau_truegold"])

        tiers_valides = {"T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10", "T11"}

    # 1. Mise à jour des lignes existantes
    for t in list(request.user.troupes.all()):
        if request.POST.get(f"trp_del_{t.id}") == "1":
            t.delete()
            continue
        if f"trp_tier_{t.id}" in request.POST:
            tier_val = request.POST.get(f"trp_tier_{t.id}", t.tier_actuel)
            eff_val = max(0, int(request.POST.get(f"trp_eff_{t.id}") or 0))
            if tier_val in tiers_valides:
                t.tier_actuel = tier_val
            t.effectif_total = eff_val
            t.save(update_fields=["tier_actuel", "effectif_total"])

    # 2. Ajout des nouvelles lignes créées avec le bouton "+"
    new_classes = request.POST.getlist("new_trp_classe[]")
    new_tiers = request.POST.getlist("new_trp_tier[]")
    new_effs = request.POST.getlist("new_trp_eff[]")

    for cl, tr, ef in zip(new_classes, new_tiers, new_effs):
        eff_int = max(0, int(ef or 0))
        if cl in ("Infanterie", "Cavalerie", "Archers") and tr in tiers_valides and eff_int > 0:
            obj, created = TroupeJoueur.objects.get_or_create(
                joueur=request.user,
                classe=cl,
                tier_actuel=tr,
                defaults={"effectif_total": eff_int},
            )
            if not created:
                obj.effectif_total += eff_int
                obj.save(update_fields=["effectif_total"])


    messages.success(
        request, "✅ Bâtiments, niveaux Truegold et effectifs de troupes enregistrés."
    )
    return redirect("progression:dashboard")


@login_required
@require_POST
def sauvegarder_config_recherches(request):
    cfg = request.user.config_recherche
    ori = request.POST.get("orientation")
    if ori in ("COMPTE", "ECONOMIE", "MILITAIRE"):
        cfg.orientation = ori
    vit = request.POST.get("vitesse_recherche_pct")
    if vit is not None:
        cfg.vitesse_recherche_pct = max(0.0, float(vit or 0.0))

    # Mise à jour manuelle des niveaux d'arbre depuis l'éditeur
    nivs = dict(cfg.niveaux_tech_json or {})
    for key, val in request.POST.items():
        if key.startswith("tech_lvl__"):
            nom_en = key.replace("tech_lvl__", "", 1)
            niv_saisi = max(0, int(val or 0))
            if niv_saisi > 0:
                nivs[nom_en] = niv_saisi
            else:
                nivs.pop(nom_en, None)
    cfg.niveaux_tech_json = nivs
    cfg.save()

    messages.success(
        request, "✅ Arbre de recherches, orientation et vitesse mis à jour."
    )
    return redirect("progression:dashboard")


@login_required
@require_POST
def valider_etape_recherche(request):
    cfg = request.user.config_recherche
    acad_obj = request.user.batiments.filter(nom__icontains="Académie").first()
    niv_academie = acad_obj.niveau_actuel if acad_obj else 25
    ratios = {
        "Infanterie": request.user.ratio_infanterie,
        "Cavalerie": request.user.ratio_cavalerie,
        "Archers": request.user.ratio_archers,
    }
    ref_tech = charger_referentiel_recherches(
        os.path.join(settings.BASE_DIR, "data", "research.json")
    )
    roadmap = simuler_roadmap_recherches(
        ref_tech,
        cfg.niveaux_tech_json or {},
        niveau_academie=niv_academie,
        vitesse_recherche_pct=cfg.vitesse_recherche_pct,
        orientation=cfg.orientation,
        ratios_classes=ratios,
        max_etapes=1,
    )
    if roadmap:
        prem = roadmap[0]
        nivs = dict(cfg.niveaux_tech_json or {})
        nivs[prem["name_en"]] = prem["vers_lvl"]
        cfg.niveaux_tech_json = nivs
        cfg.save(update_fields=["niveaux_tech_json"])
        messages.success(
            request,
            f"🔬 Recherche validée : {prem['name_fr']} Niv. {prem['vers_lvl']} ({prem['buff_txt']})",
        )
    return redirect("progression:dashboard")


@login_required
@require_POST
def sauvegarder_heros(request):
    for h in request.user.heros.all():
        h.actif = request.POST.get(f"hero_actif_{h.id}") == "on"
        et = request.POST.get(f"hero_et_{h.id}")
        niv = request.POST.get(f"hero_niv_{h.id}")
        arme = request.POST.get(f"hero_arme_{h.id}")
        if et is not None:
            h.etoiles = max(0.0, min(5.0, float(et)))
        if niv is not None:
            h.niveau = max(1, min(80, int(niv)))
        if arme is not None:
            h.equipement_exclusif = max(0, min(10, int(arme)))
        h.save(update_fields=["actif", "etoiles", "niveau", "equipement_exclusif"])

    messages.success(
        request, "✅ Collection des Héros et formations tactiques mises à jour."
    )
    return redirect("progression:dashboard")


@login_required
@require_POST
def ajouter_hero_perso(request):
    nom = request.POST.get("nom", "").strip()
    if nom:
        HeroJoueur.objects.update_or_create(
            joueur=request.user,
            nom=nom,
            defaults={
                "generation": max(1, int(request.POST.get("generation") or 4)),
                "classe": request.POST.get("classe", "Infanterie"),
                "actif": True,
                "etoiles": max(
                    0.0, min(5.0, float(request.POST.get("etoiles") or 1.0))
                ),
                "niveau": max(1, min(80, int(request.POST.get("niveau") or 1))),
                "equipement_exclusif": max(
                    0, min(10, int(request.POST.get("equipement_exclusif") or 0))
                ),
            },
        )
        messages.success(request, f"🦸 Héros « {nom} » ajouté à ta collection.")
    return redirect("progression:dashboard")


@login_required
@require_POST
def sauvegarder_ile_pets_experts(request):
    ile = request.user.etat_ile
    ile.fontaine_niv = max(
        1, min(12, int(request.POST.get("fontaine_niv") or ile.fontaine_niv))
    )
    ile.essence_stock = max(0, int(request.POST.get("essence_stock") or 0))
    ile.prosperite_jeu = max(0, int(request.POST.get("prosperite_jeu") or 0))
    ile.save()

    for p in request.user.pets.all():
        if f"pet_niv_{p.id}" in request.POST:
            p.debloque = request.POST.get(f"pet_deb_{p.id}") == "on"
            p.niveau_actuel = max(
                1, min(100, int(request.POST.get(f"pet_niv_{p.id}") or 1))
            )
            p.save(update_fields=["debloque", "niveau_actuel"])

    for e in request.user.experts.all():
        if f"exp_aff_{e.id}" in request.POST:
            e.debloque = request.POST.get(f"exp_deb_{e.id}") == "on"
            e.niveau_affinite = max(
                1, min(100, int(request.POST.get(f"exp_aff_{e.id}") or 1))
            )
            e.skill_1_niv = max(
                1, min(10, int(request.POST.get(f"exp_s1_{e.id}") or 1))
            )
            e.skill_2_niv = max(
                1, min(10, int(request.POST.get(f"exp_s2_{e.id}") or 1))
            )
            e.skill_3_niv = max(
                1, min(10, int(request.POST.get(f"exp_s3_{e.id}") or 1))
            )
            e.skill_4_niv = max(
                1, min(10, int(request.POST.get(f"exp_s4_{e.id}") or 1))
            )
            e.save()

    messages.success(
        request, "✅ État de l'Île, des Familiers et des Experts enregistré."
    )
    return redirect("progression:dashboard")


from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.decorators.http import require_POST


@login_required
@require_POST
def synchroniser_piliers_mightpulse(request):
    """Met à jour automatiquement les 9 piliers du joueur connecté via MightPulse."""
    config = ConfigurationServeur.objects.first()

    # Récupère l'ID en jeu du joueur (game_id ou governor_id)
    gov_id = getattr(request.user, "governor_id", None) or getattr(
        request.user, "game_id", None
    )
    if not gov_id:
        messages.error(
            request,
            "Votre ID de Gouverneur (game_id) n'est pas renseigné sur votre profil.",
        )
        return redirect("/")

    try:
        client, source_cle = obtenir_client_mightpulse(
            user=request.user, usage="personnel"
        )
        res = client.get_9_piliers_joueur(
            governor_id=gov_id,
            kid=getattr(config, "kingdom_id", None),
            wait=20,
        )
    except MightPulseError as e:
        messages.error(request, f"❌ Échec de la synchronisation ({e})")
        return redirect("/")

    piliers = res["piliers"]
    user = request.user
    champs_user_maj = []

    if res["puissance_totale"] > 0 and hasattr(user, "puissance"):
        user.puissance = res["puissance_totale"]
        champs_user_maj.append("puissance")
    if piliers["hero_gear_power"] > 0 and hasattr(user, "puissance_hero_gear"):
        user.puissance_hero_gear = piliers["hero_gear_power"]
        champs_user_maj.append("puissance_hero_gear")
    if piliers["governor_gear"] > 0 and hasattr(user, "puissance_gov_gear"):
        user.puissance_gov_gear = piliers["governor_gear"]
        champs_user_maj.append("puissance_gov_gear")
    if champs_user_maj:
        user.save(update_fields=champs_user_maj)

    # Synchronisation automatique de vos héros d'arène renvoyés par MightPulse
    for h_api in res.get("heroes", []):
        nom_h = str(h_api.get("name") or "").strip()
        if nom_h:
            HeroJoueur.objects.filter(joueur=user, nom__iexact=nom_h).update(
                niveau=int(h_api.get("level") or 1),
                etoiles=float(h_api.get("stars") or h_api.get("star") or 1.0),
                equipement_exclusif=int(h_api.get("exclusive_gear_level") or 0),
            )

    releve, _ = RelevePuissanceJoueur.objects.get_or_create(
        joueur=request.user,
        date_releve=timezone.localdate(),
    )
    nb_mis_a_jour = 0
    for cle, val in piliers.items():
        if val > 0:
            setattr(releve, cle, val)
            nb_mis_a_jour += 1
    releve.save()

    for cle, seuil_val in res.get("seuils_royaume", {}).items():
        if seuil_val > 0:
            SeuilServeurPilier.objects.update_or_create(
                pilier=cle,
                defaults={"seuil_s": seuil_val},
            )

    if nb_mis_a_jour == 0:
        messages.warning(
            request,
            f"⚠️ Connexion réussie ({source_cle}), mais MightPulse n'a pas encore publié le détail des 9 piliers "
            f"pour l'ID {gov_id} (puissance totale : {res['puissance_totale']:,}).",
        )
    else:
        messages.success(
            request,
            f"✅ {nb_mis_a_jour} pilier(s) de puissance synchronisés depuis MightPulse ({source_cle}) !",
        )
    return redirect("/")


@login_required
@require_POST
def importer_piliers_ocr(request):
    """Lit les captures d'écran de l'onglet Power par OCR et met à jour les 9 piliers et seuils serveur."""
    fichiers = request.FILES.getlist("captures_power")
    if not fichiers:
        messages.warning(
            request,
            "Veuillez sélectionner au moins une capture d'écran de votre bilan Power.",
        )
        return redirect("progression:dashboard")

    liste_bytes = [f.read() for f in fichiers]
    extraits = extraire_puissances_bilan_ocr(liste_bytes)
    piliers_joueur = extraits.get("joueur", {})
    seuils_serveur = extraits.get("serveur", {})

    if not piliers_joueur and not seuils_serveur:
        messages.error(
            request,
            "❌ Aucune valeur reconnue sur ces images. Vérifiez la netteté des captures.",
        )
        return redirect("progression:dashboard")

    # Met à jour le relevé du jour pour ce joueur
    releve, _ = RelevePuissanceJoueur.objects.get_or_create(
        joueur=request.user,
        date_releve=timezone.localdate(),
    )
    for cle, val in piliers_joueur.items():
        if val > 0:
            setattr(releve, cle, val)
    releve.save()

    # Met à jour les seuils de référence du serveur
    for cle, seuil_val in seuils_serveur.items():
        if seuil_val > 0:
            SeuilServeurPilier.objects.update_or_create(
                pilier=cle,
                defaults={"seuil_s": seuil_val},
            )

    messages.success(
        request,
        f"📸 OCR terminé : {len(piliers_joueur)} pilier(s) joueur et {len(seuils_serveur)} seuil(s) serveur mis à jour !",
    )
    return redirect("progression:dashboard")


@login_required
def gerer_piliers(request):
    """Page dédiée à la mise à jour des 9 piliers de puissance et des seuils serveur (OCR + Formulaire)."""
    releve, _ = RelevePuissanceJoueur.objects.get_or_create(
        joueur=request.user,
        date_releve=timezone.localdate(),
    )

    if request.method == "POST":
        action = request.POST.get("action")

        # 1. Extraction automatique par OCR depuis les captures d'écran
        if action == "ocr":
            fichiers = request.FILES.getlist("captures_power")
            if not fichiers:
                messages.warning(
                    request,
                    "Veuillez sélectionner vos captures d'écran de l'onglet Power.",
                )
                return redirect("progression:gerer_piliers")

            extraits = extraire_puissances_bilan_ocr([f.read() for f in fichiers])
            p_joueur = extraits.get("joueur", {})
            p_serveur = extraits.get("serveur", {})

            if not p_joueur and not p_serveur:
                messages.error(
                    request,
                    "❌ Aucune valeur détectée. Vérifiez la netteté de vos captures.",
                )
                return redirect("progression:gerer_piliers")

            for cle, val in p_joueur.items():
                if val > 0:
                    setattr(releve, cle, val)
            releve.save()

            for cle, val_s in p_serveur.items():
                if val_s > 0:
                    SeuilServeurPilier.objects.update_or_create(
                        pilier=cle, defaults={"seuil_s": val_s}
                    )

            messages.success(
                request,
                f"📸 OCR terminé : {len(p_joueur)} puissance(s) joueur et {len(p_serveur)} seuil(s) serveur mis à jour !",
            )
            return redirect("progression:gerer_piliers")

        # 2. Sauvegarde manuelle (ou correction après OCR)
        elif action == "manuel":
            cles_piliers = (
                "building_power",
                "troop_power",
                "hero_power",
                "hero_gear_power",
                "governor_gear",
                "governor_charm",
                "tech_power",
                "pet_power",
                "master_power",
            )
            for cle in cles_piliers:
                val_j = max(0, int(request.POST.get(f"j_{cle}") or 0))
                val_s = max(0, int(request.POST.get(f"s_{cle}") or 0))
                setattr(releve, cle, val_j)
                if val_s > 0:
                    SeuilServeurPilier.objects.update_or_create(
                        pilier=cle, defaults={"seuil_s": val_s}
                    )

            releve.save()
            messages.success(
                request,
                "✅ Vos 9 piliers et les seuils de référence du serveur ont été enregistrés !",
            )
            return redirect("progression:gerer_piliers")

    # Préparation des données pour le formulaire
    dernier = RelevePuissanceJoueur.objects.filter(joueur=request.user).first()
    valeurs_j = dernier.as_dict() if dernier else {}
    seuils_db = dict(SeuilServeurPilier.objects.values_list("pilier", "seuil_s"))
    analyse = analyser_piliers_synergie(valeurs_j, seuils_db)

    liste_champs = [
        {"cle": "building_power", "icone": "🏰", "label": "Building Power (Bâtiments)"},
        {"cle": "troop_power", "icone": "⚔️", "label": "Troop Power (Troupes)"},
        {"cle": "hero_power", "icone": "👑", "label": "Hero Power (Héros)"},
        {
            "cle": "hero_gear_power",
            "icone": "🗡️",
            "label": "Hero Gear Power (Équipement Héros)",
        },
        {"cle": "governor_gear", "icone": "🛡️", "label": "Governor Gear Power"},
        {"cle": "governor_charm", "icone": "💎", "label": "Governor Charm Power"},
        {"cle": "tech_power", "icone": "🔬", "label": "Tech Power (Recherche)"},
        {"cle": "pet_power", "icone": "🐺", "label": "Pet Power (Familiers)"},
        {"cle": "master_power", "icone": "📜", "label": "Master Power (Experts)"},
    ]
    for c in liste_champs:
        vj = int(valeurs_j.get(c["cle"], 0))
        vs = int(seuils_db.get(c["cle"], 0))
        c["val_joueur"] = vj
        c["val_serveur"] = vs
        c["pct"] = round((vj / vs) * 100, 1) if vs > 0 else 0.0

    # Préparation des données pour le formulaire et l'en-tête Puissance Totale
    bilan = _calculer_puissance_detaillee(request.user)
    dernier = RelevePuissanceJoueur.objects.filter(joueur=request.user).first()
    if dernier:
        mapping_bilan = {
            "batiments": dernier.building_power,
            "tech": dernier.tech_power,
            "troupes": dernier.troop_power,
            "heros": dernier.hero_power,
            "hero_gear": dernier.hero_gear_power,
            "gov_gear": dernier.governor_gear,
            "gov_charms": dernier.governor_charm,
            "pets": dernier.pet_power,
            "experts": dernier.master_power,
        }
        for k_bilan, v_mp in mapping_bilan.items():
            if v_mp > 0:
                bilan[k_bilan] = v_mp
        bilan["total"] = sum(
            bilan[k]
            for k in (
                "batiments",
                "tech",
                "troupes",
                "heros",
                "hero_gear",
                "gov_gear",
                "gov_charms",
                "pets",
                "experts",
            )
        )

    valeurs_j = dernier.as_dict() if dernier else {}
    seuils_db = dict(SeuilServeurPilier.objects.values_list("pilier", "seuil_s"))
    piliers_cards = evaluer_9_piliers(bilan, seuils_db)
    from django.urls import reverse

    urls_directes_piliers = {
        "building_power": reverse("progression:batiments_academy"),
        "tech_power": reverse("progression:recherches_academy"),
        "troop_power": reverse("progression:troupes_academy"),
        "hero_power": reverse("progression:heros_academy"),
        "hero_gear_power": reverse("gear:hero_gear"),
        "governor_gear": reverse("gear:gov_gear"),
        "governor_charm": reverse("gear:charmes"),
        "pet_power": reverse("progression:pets_academy"),
        "master_power": reverse("progression:masters_academy"),
    }
    for card in piliers_cards:
        slug_c = card.get("slug") or card.get("cle") or ""
        card["url_directe"] = urls_directes_piliers.get(
            slug_c, reverse("progression:gerer_piliers")
        )

    analyse = analyser_piliers_synergie(valeurs_j, seuils_db)

    cfg_tech, _ = OrientationRechercheJoueur.objects.get_or_create(joueur=request.user)
    acad_obj = request.user.batiments.filter(nom__icontains="Académie").first()
    niv_academie = acad_obj.niveau_actuel if acad_obj else 25

    liste_champs = [
        {"cle": "building_power", "icone": "🏰", "label": "Building Power (Bâtiments)"},
        {"cle": "troop_power", "icone": "⚔️", "label": "Troop Power (Troupes)"},
        {"cle": "hero_power", "icone": "👑", "label": "Hero Power (Héros)"},
        {
            "cle": "hero_gear_power",
            "icone": "🗡️",
            "label": "Hero Gear Power (Équipement Héros)",
        },
        {"cle": "governor_gear", "icone": "🛡️", "label": "Governor Gear Power"},
        {"cle": "governor_charm", "icone": "💎", "label": "Governor Charm Power"},
        {"cle": "tech_power", "icone": "🔬", "label": "Tech Power (Recherche)"},
        {"cle": "pet_power", "icone": "🐺", "label": "Pet Power (Familiers)"},
        {"cle": "master_power", "icone": "📜", "label": "Master Power (Experts)"},
    ]
    for c in liste_champs:
        vj = int(valeurs_j.get(c["cle"], 0))
        vs = int(seuils_db.get(c["cle"], 0))
        c["val_joueur"] = vj
        c["val_serveur"] = vs
        c["pct"] = round((vj / vs) * 100, 1) if vs > 0 else 0.0

    return render(
        request,
        "progression/piliers.html",
        {
            "bilan": bilan,
            "piliers_cards": piliers_cards,
            "cfg_tech": cfg_tech,
            "niv_academie": niv_academie,
            "liste_champs": liste_champs,
            "analyse": analyse,
        },
    )

@login_required
def masters_academy(request):
    """Page dédiée au suivi et à l'optimisation des 10 Experts / Maîtres (Master Academy)."""
    ref_masters = charger_referentiel_masters(
        os.path.join(settings.BASE_DIR, "data", "masters.json")
    )

    # S'assure que tous les Maîtres du référentiel (dont Olander & Catherine) existent pour ce joueur
    for idx, m in enumerate(ref_masters):
        ExpertJoueur.objects.get_or_create(
            joueur=request.user,
            expert_id=m["id"],
            defaults={
                "nom": m["name"]["FR"],
                "debloque": idx < 1,  # Valora settle toujours en premier
            },
        )

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_master":
            eid = request.POST.get("expert_id", "").strip()
            exp_obj = ExpertJoueur.objects.filter(
                joueur=request.user, expert_id=eid
            ).first()
            if exp_obj:
                exp_obj.debloque = request.POST.get("debloque") == "on"
                exp_obj.niveau_affinite = max(
                    1, min(100, int(request.POST.get("niveau_affinite") or 1))
                )
                exp_obj.skill_1_niv = max(
                    1, min(20, int(request.POST.get("skill_1_niv") or 1))
                )
                exp_obj.skill_2_niv = max(
                    1, min(20, int(request.POST.get("skill_2_niv") or 1))
                )
                exp_obj.skill_3_niv = max(
                    1, min(20, int(request.POST.get("skill_3_niv") or 1))
                )
                exp_obj.skill_4_niv = max(
                    1, min(20, int(request.POST.get("skill_4_niv") or 1))
                )
                exp_obj.save()
                messages.success(
                    request, f"✅ Fiche du Maître « {exp_obj.nom} » mise à jour !"
                )
            return redirect(f"/masters/?sel={eid}")

        elif action == "save_stocks":
            for nom_it, champ in (
                ("Manuscrits d'Expert (Manuscripts)", "manuscrits"),
                ("EXP Compétence Expert", "xp"),
                ("Emblèmes d'Affinité Expert", "emblemes"),
            ):
                val_s = max(0, int(request.POST.get(champ) or 0))
                request.user.inventaire_items.filter(item=nom_it).update(
                    stock_actuel=val_s
                )
            messages.success(request, "✅ Stocks Master Academy enregistrés !")
            return redirect("progression:masters_academy")

    profil_choisi = request.GET.get("profil") or next(
        iter(ORDRES_PRIORITE_GUIDE.keys())
    )
    respect_caps = request.GET.get("caps", "1") == "1"
    mode_kvk_strict = request.GET.get("kvk", "0") == "1"
    from core.troop_engine import detecter_jours_avant_kvk_j4

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1
    kid_srv = config_srv.kingdom_id if config_srv else 2236
    decalage_srv = int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0

    info_kvk = detecter_jours_avant_kvk_j4(age_serveur=age_srv, decalage_cycle=decalage_srv)
    # Le Jour 5 (Vendredi) du KvK est 1 jour après le Jour 4 (Jeudi)
    jours_avant_kvk_j5 = info_kvk["jours"] + 1

    bilan = construire_tableau_bord_masters(
        referentiel=ref_masters,
        experts_qs=request.user.experts.all(),
        stocks=stocks,
        profil_jeu=profil_choisi,
        respecter_soft_caps=respect_caps,
        mode_kvk_strict=mode_kvk_strict,
        jours_avant_kvk_j5=jours_avant_kvk_j5,
    )


    sel_id = request.GET.get("sel", "").lower()
    master_actif = next(
        (c for c in bilan["cartes"] if c["id"] == sel_id),
        bilan["cartes"][0] if bilan["cartes"] else None,
    )

    return render(
        request,
        "progression/masters.html",
        {
            "bilan": bilan,
            "master_actif": master_actif,
            "stocks": stocks,
            "profils_choices": list(ORDRES_PRIORITE_GUIDE.keys()),
            "profil_choisi": profil_choisi,
            "respect_caps": respect_caps,
            "mode_kvk_strict": mode_kvk_strict,
            "radar_serveur": radar_serveur,
        },
    )


@login_required
def masters_academy(request):
    """Page dédiée au suivi et à l'optimisation des 10 Experts / Maîtres (Master Academy)."""
    ref_masters = charger_referentiel_masters(
        os.path.join(settings.BASE_DIR, "data", "masters.json")
    )

    for idx, m in enumerate(ref_masters):
        ExpertJoueur.objects.get_or_create(
            joueur=request.user,
            expert_id=m["id"],
            defaults={
                "nom": m["name"]["FR"],
                "debloque": idx < 1,
            },
        )

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_master":
            eid = request.POST.get("expert_id", "").strip()
            exp_obj = ExpertJoueur.objects.filter(
                joueur=request.user, expert_id=eid
            ).first()
            if exp_obj:
                exp_obj.debloque = request.POST.get("debloque") == "on"
                exp_obj.niveau_affinite = max(
                    1, min(100, int(request.POST.get("niveau_affinite") or 1))
                )
                exp_obj.emblemes_specifiques = max(
                    0, int(request.POST.get("emblemes_specifiques") or 0)
                )
                exp_obj.skill_1_niv = max(
                    0, min(20, int(request.POST.get("skill_1_niv") or 0))
                )
                exp_obj.skill_2_niv = max(
                    0, min(20, int(request.POST.get("skill_2_niv") or 0))
                )
                exp_obj.skill_3_niv = max(
                    0, min(20, int(request.POST.get("skill_3_niv") or 0))
                )
                exp_obj.skill_4_niv = max(
                    0, min(20, int(request.POST.get("skill_4_niv") or 0))
                )
                for idx_s in range(1, 5):
                    setattr(
                        exp_obj,
                        f"skill_{idx_s}_niv",
                        max(
                            0, min(20, int(request.POST.get(f"skill_{idx_s}_niv") or 0))
                        ),
                    )
                    setattr(
                        exp_obj,
                        f"skill_{idx_s}_xp",
                        max(0, int(request.POST.get(f"skill_{idx_s}_xp") or 0)),
                    )
                exp_obj.save()

                # Dans action == "save_master" (juste après exp_obj.save()) :
                from apps.accounts.models import InventaireItem

                InventaireItem.objects.update_or_create(
                    joueur=request.user,
                    item=f"Emblèmes — {exp_obj.nom}",
                    defaults={
                        "categorie": "Experts / Maîtres",
                        "stock_actuel": exp_obj.emblemes_specifiques,
                    },
                )

                bilan_maj = construire_tableau_bord_masters(
                    referentiel=ref_masters,
                    experts_qs=request.user.experts.all(),
                    stocks={},
                    profil_jeu=next(iter(ORDRES_PRIORITE_GUIDE.keys())),
                )
                releve, _ = RelevePuissanceJoueur.objects.get_or_create(
                    joueur=request.user,
                    date_releve=timezone.localdate(),
                )
                releve.master_power = bilan_maj["total_master_power"]
                releve.save(update_fields=["master_power"])
                messages.success(
                    request,
                    f"✅ « {exp_obj.nom} » mis à jour ({bilan_maj['total_master_power']:,} pts) !",
                )
            return redirect(f"{request.path}?sel={eid}")

        elif action == "add_session_xp":
            eid = request.POST.get("expert_id", "").strip()
            s_idx = int(request.POST.get("skill_index") or 1)
            gain_xp = max(0, int(request.POST.get("gain_xp") or 0))
            exp_obj = ExpertJoueur.objects.filter(
                joueur=request.user, expert_id=eid
            ).first()
            if exp_obj and s_idx in (1, 2, 3, 4) and gain_xp > 0:
                champ_xp = f"skill_{s_idx}_xp"
                nouveau_xp = getattr(exp_obj, champ_xp, 0) + gain_xp
                setattr(exp_obj, champ_xp, nouveau_xp)
                exp_obj.save(update_fields=[champ_xp])
                messages.success(
                    request,
                    f"⏱️ +{gain_xp:,} XP crédités sur la compétence #{s_idx} de {exp_obj.nom} (Total : {nouveau_xp:,} XP).",
                )
            return redirect(f"{request.path}?sel={eid}")

        elif action == "finish_skill_level":
            eid = request.POST.get("expert_id", "").strip()
            s_idx = int(request.POST.get("skill_index") or 1)
            xp_req = max(0, int(request.POST.get("xp_requis") or 0))
            man_req = max(0, int(request.POST.get("man_requis") or 0))
            exp_obj = ExpertJoueur.objects.filter(
                joueur=request.user, expert_id=eid
            ).first()

            if exp_obj and s_idx in (1, 2, 3, 4):
                cur_xp = getattr(exp_obj, f"skill_{s_idx}_xp", 0)
                cur_niv = getattr(exp_obj, f"skill_{s_idx}_niv", 0)
                inv_man = request.user.inventaire_items.filter(
                    item="Manuscrits d'Expert (Manuscripts)"
                ).first()
                stock_man = inv_man.stock_actuel if inv_man else 0

                if cur_xp < xp_req:
                    messages.error(
                        request, f"❌ EXP insuffisant ({cur_xp:,} / {xp_req:,} XP)."
                    )
                elif stock_man < man_req:
                    messages.error(
                        request,
                        f"❌ Manuscrits insuffisants ({stock_man:,} / {man_req:,}).",
                    )
                else:
                    # Monte le niveau, conserve le surplus d'EXP et déduit les Manuscrits
                    setattr(exp_obj, f"skill_{s_idx}_niv", cur_niv + 1)
                    setattr(exp_obj, f"skill_{s_idx}_xp", max(0, cur_xp - xp_req))
                    exp_obj.save(
                        update_fields=[f"skill_{s_idx}_niv", f"skill_{s_idx}_xp"]
                    )

                    if inv_man and man_req > 0:
                        inv_man.stock_actuel = max(0, stock_man - man_req)
                        inv_man.save(update_fields=["stock_actuel"])

                    # Met à jour le Master Power du jour
                    bilan_maj = construire_tableau_bord_masters(
                        referentiel=ref_masters,
                        experts_qs=request.user.experts.all(),
                        stocks={},
                        profil_jeu=next(iter(ORDRES_PRIORITE_GUIDE.keys())),
                    )
                    releve, _ = RelevePuissanceJoueur.objects.get_or_create(
                        joueur=request.user,
                        date_releve=timezone.localdate(),
                    )
                    releve.master_power = bilan_maj["total_master_power"]
                    releve.save(update_fields=["master_power"])

                    messages.success(
                        request,
                        f"🎉 Compétence #{s_idx} de {exp_obj.nom} passée au Niv. {cur_niv + 1} ! "
                        f"Surplus conservé : {max(0, cur_xp - xp_req):,} XP.",
                    )
            return redirect(f"{request.path}?sel={eid}")

        elif action == "save_stocks":
            from apps.accounts.models import InventaireItem

            for nom_it, champ in (
                ("Manuscrits d'Expert (Manuscripts)", "manuscrits"),
                ("Accélérateurs Compétence Expert (min)", "accel_min"),
                ("Emblèmes d'Affinité Génériques", "emblemes_generiques"),
            ):
                val_s = max(0, int(request.POST.get(champ) or 0))
                InventaireItem.objects.update_or_create(
                    joueur=request.user,
                    item=nom_it,
                    defaults={"categorie": "Experts / Maîtres", "stock_actuel": val_s},
                )
            messages.success(request, "✅ Stocks Master Academy enregistrés !")
            return redirect(request.path)

    profil_choisi = request.GET.get("profil") or next(
        iter(ORDRES_PRIORITE_GUIDE.keys())
    )
    if "profil" in request.GET:
        respect_caps = request.GET.get("caps") == "1"
    else:
        respect_caps = request.GET.get("caps", "1") == "1"
    mode_kvk_strict = request.GET.get("kvk") == "1"

    inv_map = {it.item: it.stock_actuel for it in request.user.inventaire_items.all()}
    for exp_obj in request.user.experts.all():
        cle_inv = f"Emblèmes — {exp_obj.nom}"
        if cle_inv in inv_map and exp_obj.emblemes_specifiques != inv_map[cle_inv]:
            exp_obj.emblemes_specifiques = inv_map[cle_inv]
            exp_obj.save(update_fields=["emblemes_specifiques"])

    stocks = {
        "manuscrits": inv_map.get("Manuscrits d'Expert (Manuscripts)", 0),
        "accel_min": inv_map.get("Accélérateurs Compétence Expert (min)", 0),
        "emblemes_generiques": inv_map.get("Emblèmes d'Affinité Génériques", 0),
    }

    bilan = construire_tableau_bord_masters(
        referentiel=ref_masters,
        experts_qs=request.user.experts.all(),
        stocks=stocks,
        profil_jeu=profil_choisi,
        respecter_soft_caps=respect_caps,
        mode_kvk_strict=mode_kvk_strict,
    )

    sel_id = request.GET.get("sel", "").lower()
    master_actif = next(
        (c for c in bilan["cartes"] if c["id"] == sel_id),
        bilan["cartes"][0] if bilan["cartes"] else None,
    )

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1
    kid_srv = config_srv.kingdom_id if config_srv else 2236
    radar_serveur = evaluer_disponibilite_masters_serveur(age_srv, kid_srv)

    return render(
        request,
        "progression/masters.html",
        {
            "bilan": bilan,
            "master_actif": master_actif,
            "stocks": stocks,
            "radar_serveur": radar_serveur,
            "profils_choices": list(ORDRES_PRIORITE_GUIDE.keys()),
            "profil_choisi": profil_choisi,
            "respect_caps": respect_caps,
            "mode_kvk_strict": mode_kvk_strict,
        },
    )


@login_required
def heros_academy(request):
    """Page dédiée aux 37 Héros : Radar Génération Serveur, Tier List par rôle et Allocation d'éclats."""
    # 1. Initialise automatiquement les 37 héros du référentiel pour ce joueur s'ils manquent
    for h_meta in CATALOGUE_37_HEROS:
        obj_h, cree = HeroJoueur.objects.get_or_create(
            joueur=request.user,
            nom=h_meta["nom"],
            defaults={
                "generation": h_meta["gen"],
                "classe": h_meta["classe"],
                "actif": h_meta["nom"] in ("Jabel", "Chenko", "Howard", "Quinn"),
                "niveau": 1,
                "etoiles": 1.0 if h_meta["nom"] == "Jabel" else 0.0,
                "equipement_exclusif": 0,
            },
        )
        if not cree and (
            obj_h.generation != h_meta["gen"] or obj_h.classe != h_meta["classe"]
        ):
            obj_h.generation = h_meta["gen"]
            obj_h.classe = h_meta["classe"]
            obj_h.save(update_fields=["generation", "classe"])

    # 2. Traitement des actions POST
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_hero":
            hid = request.POST.get("hero_id")
            hero_obj = HeroJoueur.objects.filter(joueur=request.user, id=hid).first()
            if hero_obj:
                hero_obj.actif = request.POST.get("actif") == "on"
                hero_obj.niveau = max(1, min(100, int(request.POST.get("niveau") or 1)))
                etoiles_val = float(
                    str(request.POST.get("etoiles") or "0").replace(",", ".")
                )
                hero_obj.etoiles = max(0.0, min(5.0, round(etoiles_val * 6) / 6))
                hero_obj.equipement_exclusif = max(
                    0, min(10, int(request.POST.get("arme") or 0))
                )
                hero_obj.eclats_specifiques = max(
                    0, int(request.POST.get("eclats_specifiques") or 0)
                )
                hero_obj.widgets_specifiques = max(
                    0, int(request.POST.get("widgets_specifiques") or 0)
                )
                hero_obj.save()

                InventaireItem.objects.update_or_create(
                    joueur=request.user,
                    item=f"Éclats — {hero_obj.nom}",
                    defaults={
                        "categorie": "Héros",
                        "stock_actuel": hero_obj.eclats_specifiques,
                    },
                )
                messages.success(
                    request, f"✅ Fiche de « {hero_obj.nom} » mise à jour !"
                )
            return redirect(f"{request.path}?sel={hid}")

        elif action == "valider_etape_hero":
            hid = request.POST.get("hero_id")
            vers_et = float(
                str(request.POST.get("vers_etoiles") or "0").replace(",", ".")
            )
            cout_ec = max(0, int(request.POST.get("cout_eclats") or 0))
            item_sac = request.POST.get("item_sac", "")
            hero_obj = HeroJoueur.objects.filter(joueur=request.user, id=hid).first()
            inv_gen = request.user.inventaire_items.filter(item=item_sac).first()

            if hero_obj:
                spec_dispo = hero_obj.eclats_specifiques
                gen_dispo = inv_gen.stock_actuel if inv_gen else 0

                if spec_dispo + gen_dispo >= cout_ec:
                    spec_pris = min(cout_ec, spec_dispo)
                    gen_pris = cout_ec - spec_pris

                    hero_obj.etoiles = vers_et
                    hero_obj.eclats_specifiques = max(0, spec_dispo - spec_pris)
                    hero_obj.save(update_fields=["etoiles", "eclats_specifiques"])

                    InventaireItem.objects.update_or_create(
                        joueur=request.user,
                        item=f"Éclats — {hero_obj.nom}",
                        defaults={
                            "categorie": "Héros",
                            "stock_actuel": hero_obj.eclats_specifiques,
                        },
                    )
                    if inv_gen and gen_pris > 0:
                        inv_gen.stock_actuel = max(0, gen_dispo - gen_pris)
                        inv_gen.save(update_fields=["stock_actuel"])

                    messages.success(
                        request,
                        f"🎉 {hero_obj.nom} est passé à {vers_et:.1f}⭐ ({spec_pris} nominatifs + {gen_pris} génériques) !",
                    )
                else:
                    messages.error(
                        request,
                        "❌ Stock total d'éclats (nominatifs + génériques) insuffisant.",
                    )
        elif action == "appliquer_porteurs_gear":
            mode_combat = request.POST.get("mode_combat", "DEFENSIF")
            # Recalcule la répartition actuelle
            bilan_tmp = construire_tableau_bord_heros(
                heros_qs=request.user.heros.all(),
                stocks={},
                gen_serveur_max=evaluer_generation_serveur(
                    ConfigurationServeur.objects.first().age_serveur_jours
                    if ConfigurationServeur.objects.first()
                    else 1,
                    ConfigurationServeur.objects.first().kingdom_id
                    if ConfigurationServeur.objects.first()
                    else 2236,
                )["gen_actuelle"],
                strategie=STRATEGIES_HEROS[0],
                masquer_futurs=True,
            )
            rep = classer_equipement_depuis_fiches(bilan_tmp["fiches"])

            for h_lead in rep["Leader"]:
                request.user.hero_gear.filter(classe=h_lead["classe"]).update(
                    hero_porteur=h_lead["nom"]
                )

            messages.success(
                request,
                "✅ Les 3 Sets Principaux (12 pièces) ont été assignés automatiquement à votre trio Leader !",
            )
            return redirect(request.path)

        elif action == "sync_drill_camp":
            tc_obj = request.user.batiments.filter(nom__icontains="Centre-Ville").first()
            tc_niv = tc_obj.niveau_actuel if tc_obj else 30
            drill = analyser_hero_drill_camp(request.user.heros.all(), tc_niveau=tc_niv)
            niv_sync = drill["niveau_drill_sync"]
            ids_inst = {i["id"] for i in drill["instructeurs"]}
            nb_maj = (
                request.user.heros.filter(actif=True)
                .exclude(id__in=ids_inst)
                .update(niveau=niv_sync)
            )
            messages.success(
                request,
                f"🎖 Hero Drill Camp : {nb_maj} héros synchronisés gratuitement au Niv. {niv_sync} !",
            )
            return redirect(request.path)


            return redirect(f"{request.path}?sel={hid}")

    # 3. Lecture du serveur, des stocks et des filtres GET
    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1
    kid_srv = config_srv.kingdom_id if config_srv else 2236
    radar_gen = evaluer_generation_serveur(age_srv, kid_srv)

    strategie = request.GET.get("strategie") or STRATEGIES_HEROS[0]
    afficher_futurs = request.GET.get("futurs") == "1"

    inv_map = {it.item: it.stock_actuel for it in request.user.inventaire_items.all()}
    stocks = {
        "eclats_or": inv_map.get("Éclats Héros Mythique (Or)", 0),
        "eclats_violet": inv_map.get("Éclats Héros Épique (Violet)", 0),
        "eclats_bleu": inv_map.get("Éclats Héros Rare (Bleu)", 0),
        "gemmes": inv_map.get("Gemmes (Hero Roulette - 1500/tirage)", 0),
    }

    bilan = construire_tableau_bord_heros(
        heros_qs=request.user.heros.all(),
        stocks=stocks,
        gen_serveur_max=radar_gen["gen_actuelle"],
        strategie=strategie,
        masquer_futurs=not afficher_futurs,
    )

    paliers_etoiles = _construire_paliers_etoiles()
    for f in bilan["fiches"]:
        val_str = _normaliser_valeur_etoile(f.get("etoiles", 0))
        f["etoiles_val_str"] = val_str
        sixiemes = round(float(val_str) * 6)
        et_ent = sixiemes // 6
        tr_ent = sixiemes % 6
        f["etoiles_label"] = f"{et_ent}★ · Tier {tr_ent}"
        f["etoiles_short"] = f"{et_ent}★ · T{tr_ent}" if tr_ent > 0 else f"{et_ent}★"
        f["etoiles_visuel"] = [
            6 if i < et_ent else (tr_ent if i == et_ent else 0) for i in range(5)
        ]

    sel_id = request.GET.get("sel", "")
    hero_actif = next(
        (f for f in bilan["fiches"] if str(f["id"]) == str(sel_id)),
        bilan["fiches"][0] if bilan["fiches"] else None,
    )

    simu_objectif = None
    if hero_actif:
        try:
            et_cible = float(
                str(
                    request.GET.get("et_cible") or max(hero_actif["etoiles"], 4.0)
                ).replace(",", ".")
            )
        except ValueError:
            et_cible = max(hero_actif["etoiles"], 4.0)
        try:
            arme_cible = int(
                request.GET.get("arme_cible") or max(hero_actif["arme"], 4)
            )
        except ValueError:
            arme_cible = max(hero_actif["arme"], 4)

        simu_objectif = calculer_cout_objectif_hero(
            nom_hero=hero_actif["nom"],
            etoiles_actuelles=hero_actif["etoiles"],
            etoiles_cible=et_cible,
            arme_actuelle=hero_actif["arme"],
            arme_cible=arme_cible,
            stocks=stocks,
            eclats_specifiques=hero_actif.get("eclats_specifiques", 0),
        )
        paliers_etoiles = _construire_paliers_etoiles()
    for f in bilan["fiches"]:
        val_str = _normaliser_valeur_etoile(f["etoiles"])
        f["etoiles_val_str"] = val_str
        sixiemes = round(float(val_str) * 6)
        et_ent = sixiemes // 6
        tr_ent = sixiemes % 6
        f["etoiles_label"] = f"{et_ent}★ · T{tr_ent}" if tr_ent > 0 else f"{et_ent}★"
        f["etoiles_visuel"] = [
            6 if i < et_ent else (tr_ent if i == et_ent else 0) for i in range(5)
        ]

    if hero_actif:
        hero_actif["etoiles_val_str"] = _normaliser_valeur_etoile(hero_actif["etoiles"])

    # Juste avant le return render(request, "progression/heros.html", {...})
    repartition_garnison = classer_equipement_garnison(request.user.heros.all())
    # Récupère les pièces d'équipement du joueur (adapte le related_name si différent)
    mode_combat = request.GET.get("mode_combat", "DEFENSIF").upper()
    if mode_combat not in ("DEFENSIF", "OFFENSIF", "BEAR"):
        mode_combat = "DEFENSIF"

    pieces_joueur = list(request.user.hero_gear.values())
    repartition_equipement = classer_equipement_depuis_fiches(
        bilan["fiches"], pieces_list=pieces_joueur, mode_combat=mode_combat
    )

    tc_obj = request.user.batiments.filter(nom__icontains="Centre-Ville").first()
    tc_niv = tc_obj.niveau_actuel if tc_obj else 30
    drill_camp = analyser_hero_drill_camp(request.user.heros.all(), tc_niveau=tc_niv)

    return render(
        request,
        "progression/heros.html",
        {
            "radar_gen": radar_gen,
            "bilan": bilan,
            "hero_actif": hero_actif,
            "paliers_etoiles": paliers_etoiles,
            "stocks": stocks,
            "tirages_roulette": stocks["gemmes"] // 1500,
            "strategies": STRATEGIES_HEROS,
            "strategie_choisie": strategie,
            "afficher_futurs": afficher_futurs,
            "simu_objectif": simu_objectif,
            "repartition_garnison": repartition_garnison,
            "repartition_equipement": repartition_equipement,
            "mode_combat": mode_combat,
            "drill_camp": drill_camp,
        },
    )


@login_required
def troupes_academy(request):
    """Page dédiée aux Troupes, Promotions KvK et Formations Tactiques par Génération."""
    from apps.accounts.models import InventaireItem
    from apps.alliance.models import ConfigurationServeur

    try:
        jours_avant_kvk_j4 = max(0, min(60, int(request.GET.get("jours_kvk", 14))))
    except ValueError:
        jours_avant_kvk_j4 = 14

    try:
        gain_hebdo_acc_jours = max(
            0.0, float(str(request.GET.get("gain_hebdo") or "3.5").replace(",", "."))
        )
    except ValueError:
        gain_hebdo_acc_jours = 3.5

    heros_qs = request.user.heros.all()
    if hasattr(request.user.heros.model, "equipements"):
        heros_qs = heros_qs.prefetch_related("equipements")

    for classe_nom in ("Infanterie", "Cavalerie", "Archers"):
        if not TroupeJoueur.objects.filter(joueur=request.user, classe=classe_nom).exists():
            TroupeJoueur.objects.create(joueur=request.user, classe=classe_nom)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_casernes":
            for t in request.user.troupes.all():
                tier_val = request.POST.get(f"tier_{t.id}", t.tier_actuel)
                if tier_val in TIERS_TROUPES:
                    t.tier_actuel = tier_val
                t.effectif_total = max(0, int(request.POST.get(f"eff_{t.id}") or 0))
                t.qte_a_promouvoir = max(0, int(request.POST.get(f"prom_{t.id}") or 0))
                t.save()
            messages.success(
                request,
                "✅ Effectifs des 3 casernes et files de promotion enregistrés !",
            )
            return redirect(request.path)

        elif action == "save_stocks":
            for nom_it, champ in (
                ("Accélérateurs Entraînement (min)", "accel_entrainement"),
                ("Accélérateurs Universels (min)", "accel_universel"),
                ("Coffres Widgets Arme Exclusive", "widgets_generiques"),
            ):
                val_s = max(0, int(request.POST.get(champ) or 0))
                InventaireItem.objects.update_or_create(
                    joueur=request.user,
                    item=nom_it,
                    defaults={"categorie": "Accélérateurs", "stock_actuel": val_s},
                )
            messages.success(request, "✅ Stocks d'accélérateurs enregistrés !")
            return redirect(request.path)

        elif action == "equiper_trio_evenement":
            mode_cible = request.POST.get("mode_combat", "BEAR").upper()
            if mode_cible not in ("DEFENSIF", "OFFENSIF", "BEAR"):
                mode_cible = "BEAR"

            config_tmp = ConfigurationServeur.objects.first()
            radar_tmp = evaluer_generation_serveur(
                config_tmp.age_serveur_jours if config_tmp else 1,
                config_tmp.kingdom_id if config_tmp else 2236,
            )
            bilan_h_tmp = construire_tableau_bord_heros(
                heros_qs=request.user.heros.all(),
                stocks={},
                gen_serveur_max=radar_tmp["gen_actuelle"],
                strategie=STRATEGIES_HEROS[0],
                masquer_futurs=True,
            )
            rep = classer_equipement_depuis_fiches(
                bilan_h_tmp["fiches"], mode_combat=mode_cible
            )

            noms_equipes = []
            for h_lead in rep["Leader"]:
                request.user.hero_gear.filter(classe=h_lead["classe"]).update(
                    hero_porteur=h_lead["nom"]
                )
                noms_equipes.append(f"{h_lead['nom']} ({h_lead['classe'][:3]})")

            messages.success(
                request,
                f"🗡️ Équipements principaux basculés en mode {mode_cible} sur : {' · '.join(noms_equipes)} !",
            )
            return redirect(request.get_full_path())

        elif action == "valider_etape_widget":
            hid = request.POST.get("hero_id")
            vers_lvl = max(1, min(10, int(request.POST.get("vers_lvl") or 1)))
            cout_w = max(0, int(request.POST.get("cout_widgets") or 0))
            hero_obj = HeroJoueur.objects.filter(joueur=request.user, id=hid).first()
            inv_w_gen = request.user.inventaire_items.filter(
                item="Coffres Widgets Arme Exclusive"
            ).first()

            if hero_obj:
                spec_dispo = hero_obj.widgets_specifiques
                gen_dispo = inv_w_gen.stock_actuel if inv_w_gen else 0

                if spec_dispo + gen_dispo >= cout_w:
                    spec_pris = min(cout_w, spec_dispo)
                    gen_pris = cout_w - spec_pris

                    hero_obj.equipement_exclusif = vers_lvl
                    hero_obj.widgets_specifiques = max(0, spec_dispo - spec_pris)
                    hero_obj.save(update_fields=["equipement_exclusif", "widgets_specifiques"])

                    InventaireItem.objects.update_or_create(
                        joueur=request.user,
                        item=f"Widgets — {hero_obj.nom}",
                        defaults={
                            "categorie": "Héros",
                            "stock_actuel": hero_obj.widgets_specifiques,
                        },
                    )
                    if inv_w_gen and gen_pris > 0:
                        inv_w_gen.stock_actuel = max(0, gen_dispo - gen_pris)
                        inv_w_gen.save(update_fields=["stock_actuel"])

                    messages.success(
                        request,
                        f"🗡️ Arme exclusive de {hero_obj.nom} passée à +{vers_lvl} ({spec_pris} nominatifs + {gen_pris} coffres) !",
                    )
                else:
                    messages.error(request, "❌ Stock de Widgets insuffisant.")
            return redirect(f"{request.path}?sel={hid}")

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1
    kid_srv = config_srv.kingdom_id if config_srv else 2236
    radar_gen = evaluer_generation_serveur(age_srv, kid_srv)

    try:
        capacite_marche = max(10_000, int(request.GET.get("cap") or 150_000))
    except ValueError:
        capacite_marche = 150_000
    preset_id = request.GET.get("preset") or "bear_rally"

    inv_map = {it.item: it.stock_actuel for it in request.user.inventaire_items.all()}
    stocks = {
        "accel_entrainement": inv_map.get("Accélérateurs Entraînement (min)", 0),
        "accel_universel": inv_map.get("Accélérateurs Universels (min)", 0),
        "widgets_generiques": inv_map.get("Widgets Generiques", 0),
    }

    try:
        nb_marches = max(1, min(7, int(request.GET.get("marches") or 6)))
    except ValueError:
        nb_marches = 6
    try:
        bonus_vitesse_pct = max(
            0.0, float(str(request.GET.get("vitesse") or "120").replace(",", "."))
        )
    except ValueError:
        bonus_vitesse_pct = 120.0

    try:
        capacite_rallye_hq = max(150_000, int(request.GET.get("cap_hq") or 1_200_000))
    except ValueError:
        capacite_rallye_hq = 1_200_000

    try:
        difficulte_vikings = max(1, min(25, int(request.GET.get("diff_vik") or 21)))
    except ValueError:
        difficulte_vikings = 21

    ministre_education = request.GET.get("ministre", "1") == "1"
    tier_entrainement = (
        request.GET.get("tier_train")
        if request.GET.get("tier_train") in TIERS_TROUPES
        else "T10"
    )

    qte_train_raw = request.GET.get("qte_train", "").strip()
    qte_custom = int(qte_train_raw) if qte_train_raw.isdigit() else None

    limiter_joiners_archers = request.GET.get("lim_arc", "1") == "1"

    bilan = construire_tableau_bord_troupes(
        troupes_qs=request.user.troupes.all(),
        stocks=stocks,
        gen_serveur=radar_gen["gen_actuelle"],
        capacite_marche=capacite_marche,
        preset_id=preset_id,
        nb_marches=nb_marches,
        heros_qs=request.user.heros.all(),
        bonus_vitesse_pct=bonus_vitesse_pct,
        ministre_education=ministre_education,
        qte_custom_entrainement=qte_custom,
        tier_entrainement=tier_entrainement,
        capacite_rallye_hq=capacite_rallye_hq,
        difficulte_vikings=difficulte_vikings,
        limiter_joiners_archers=limiter_joiners_archers,
        jours_avant_kvk_j4=jours_avant_kvk_j4,
        gain_hebdo_acc_jours=gain_hebdo_acc_jours,  # <-- À ajouter ici
    )


    porteurs_actuels = {
        p.classe: p.hero_porteur for p in request.user.hero_gear.all() if p.hero_porteur
    }
    # Récupère le porteur actuel enregistré sur chaque classe de PieceHeroGear
    porteurs_actuels = {}
    for cl in ("Infanterie", "Cavalerie", "Archers"):
        piece_cl = (
            request.user.hero_gear.filter(classe=cl).exclude(hero_porteur="").first()
        )
        porteurs_actuels[cl] = piece_cl.hero_porteur if piece_cl else None

    return render(
        request,
        "progression/troupes.html",
        {
            "radar_gen": radar_gen,
            "bilan": bilan,
            "stocks": stocks,
            "tiers_choices": TIERS_TROUPES,
            "capacite_marche": capacite_marche,
            "preset_id": preset_id,
            "nb_marches": nb_marches,
            "bonus_vitesse_pct": bonus_vitesse_pct,
            "ministre_education": ministre_education,
            "tier_entrainement": tier_entrainement,
            "qte_train_raw": qte_train_raw,
            "capacite_rallye_hq": capacite_rallye_hq,
            "difficulte_vikings": difficulte_vikings,
            "porteurs_actuels": porteurs_actuels,
            "limiter_joiners_archers": limiter_joiners_archers,
            "jours_avant_kvk_j4": jours_avant_kvk_j4,
            "gain_hebdo_acc_jours": gain_hebdo_acc_jours,
        },
    )


@login_required
def pets_academy(request):
    """Page dédiée aux 14 Familiers (Gen 1 à Gen 7) : Timeline Serveur, Gatekeepers, Avancements & Raffinage."""
    from apps.accounts.models import InventaireItem
    from apps.alliance.models import ConfigurationServeur

    # 1. Initialise les 14 familiers du référentiel pour ce joueur s'ils manquent
    for p_meta in CATALOGUE_14_PETS:
        PetJoueur.objects.get_or_create(
            joueur=request.user,
            pet_id=p_meta["id"],
            defaults={
                "nom_fr": p_meta["nom_fr"],
                "generation": p_meta["gen"],
                "debloque": False,
                "niveau_actuel": 1,
                "palier_avancement": 0,
            },
        )

    # 2. Traitement des actions POST
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_pet":
            pid = request.POST.get("pet_id", "").strip()
            pet_obj = PetJoueur.objects.filter(joueur=request.user, pet_id=pid).first()
            meta_p = next((m for m in CATALOGUE_14_PETS if m["id"] == pid), None)
            if pet_obj and meta_p:
                pet_obj.debloque = request.POST.get("capture") == "on"
                niv_val = max(
                    1,
                    min(meta_p["niv_max"], int(request.POST.get("niveau_actuel") or 1)),
                )
                pet_obj.niveau_actuel = niv_val
                pet_obj.palier_avancement = (niv_val // 10) * 10
                pet_obj.save()
                messages.success(
                    request, f"✅ Fiche du familier « {pet_obj.nom_fr} » mise à jour !"
                )
            return redirect(f"{request.path}?sel={pid}")

        elif action == "save_stocks":
            for nom_it, champ in (
                ("Nourriture de Familier (Pet Food)", "food"),
                ("Manuels de Croissance (Growth Manuals)", "manuals"),
                ("Potions Nutritives (Nutrient Potions)", "potions"),
                ("Médaillons de Promotion (Promotion Medallions)", "medallions"),
                ("Marques de Dressage Communes (Common Marks)", "common_marks"),
                ("Marques de Dressage Avancées (Advanced Marks)", "adv_marks"),
            ):
                val_s = max(0, int(request.POST.get(champ) or 0))
                InventaireItem.objects.update_or_create(
                    joueur=request.user,
                    item=nom_it,
                    defaults={"categorie": "Familiers (Pets)", "stock_actuel": val_s},
                )
            messages.success(request, "✅ Stocks Familiers enregistrés !")
            return redirect(request.path)

        elif action == "advance_pet_10":
            pid = request.POST.get("pet_id", "").strip()
            pet_obj = PetJoueur.objects.filter(
                joueur=request.user, pet_id=pid, debloque=True
            ).first()
            meta_p = next((m for m in CATALOGUE_14_PETS if m["id"] == pid), None)
            if pet_obj and meta_p:
                prochain_palier = ((pet_obj.niveau_actuel // 10) + 1) * 10
                if prochain_palier <= meta_p["niv_max"]:
                    from core.pet_engine import COUTS_AVANCEMENT_PAR_PALIER

                    couts = COUTS_AVANCEMENT_PAR_PALIER.get(
                        prochain_palier, {"manuals": 10, "potions": 0, "medallions": 0}
                    )
                    inv_man = request.user.inventaire_items.filter(
                        item="Manuels de Croissance (Growth Manuals)"
                    ).first()
                    inv_pot = request.user.inventaire_items.filter(
                        item="Potions Nutritives (Nutrient Potions)"
                    ).first()
                    inv_med = request.user.inventaire_items.filter(
                        item="Médaillons de Promotion (Promotion Medallions)"
                    ).first()

                    if (
                        (inv_man.stock_actuel if inv_man else 0) >= couts["manuals"]
                        and (inv_pot.stock_actuel if inv_pot else 0) >= couts["potions"]
                        and (inv_med.stock_actuel if inv_med else 0)
                        >= couts["medallions"]
                    ):
                        if inv_man and couts["manuals"] > 0:
                            inv_man.stock_actuel -= couts["manuals"]
                            inv_man.save(update_fields=["stock_actuel"])
                        if inv_pot and couts["potions"] > 0:
                            inv_pot.stock_actuel -= couts["potions"]
                            inv_pot.save(update_fields=["stock_actuel"])
                        if inv_med and couts["medallions"] > 0:
                            inv_med.stock_actuel -= couts["medallions"]
                            inv_med.save(update_fields=["stock_actuel"])

                        pet_obj.niveau_actuel = prochain_palier
                        pet_obj.palier_avancement = prochain_palier
                        pet_obj.save(
                            update_fields=["niveau_actuel", "palier_avancement"]
                        )
                        messages.success(
                            request,
                            f"🎉 {pet_obj.nom_fr} avancé au Niv. {prochain_palier} (Compétence Niv. {(prochain_palier // 10) + 1}) !",
                        )
                    else:
                        messages.error(
                            request,
                            f"❌ Matériaux d'avancement insuffisants pour le Niv. {prochain_palier}.",
                        )
            return redirect(f"{request.path}?sel={pid}")

        elif action == "save_refinement":
            pid = request.POST.get("pet_id", "").strip()
            pet_obj = PetJoueur.objects.filter(
                joueur=request.user, pet_id=pid, debloque=True
            ).first()
            meta_p = next((m for m in CATALOGUE_14_PETS if m["id"] == pid), None)
            if pet_obj and meta_p:
                max_leg = float(
                    str(meta_p["caps_raffinage"]["legendary"])
                    .replace("%", "")
                    .replace(",", ".")
                )
                nouveau_raff = {}
                for cle in (
                    "inf_hp",
                    "inf_leth",
                    "cav_hp",
                    "cav_leth",
                    "arc_hp",
                    "arc_leth",
                ):
                    raw_val = str(request.POST.get(f"raff_{cle}") or "0").replace(
                        ",", "."
                    )
                    try:
                        val_f = max(0.0, min(max_leg, round(float(raw_val), 2)))
                    except ValueError:
                        val_f = 0.0
                    nouveau_raff[cle] = val_f
                pet_obj.raffinage_json = nouveau_raff
                pet_obj.save(update_fields=["raffinage_json"])
                messages.success(
                    request,
                    f"🎲 Stats de raffinage enregistrées pour {pet_obj.nom_fr} !",
                )
            return redirect(f"{request.path}?sel={pid}")

    # 3. Lecture de la timeline serveur et des stocks
    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1
    kid_srv = config_srv.kingdom_id if config_srv else 2236
    radar_pets = evaluer_timeline_pets_serveur(age_srv, kid_srv)

    strategie = request.GET.get("strategie") or STRATEGIES_PETS[0]
    afficher_futurs = request.GET.get("futurs") == "1"
    compte_ferme = request.GET.get("ferme") == "1"

    inv_map = {it.item: it.stock_actuel for it in request.user.inventaire_items.all()}
    stocks = {
        "food": inv_map.get("Nourriture de Familier (Pet Food)", 0),
        "manuals": inv_map.get("Manuels de Croissance (Growth Manuals)", 0),
        "potions": inv_map.get("Potions Nutritives (Nutrient Potions)", 0),
        "medallions": inv_map.get("Médaillons de Promotion (Promotion Medallions)", 0),
        "common_marks": inv_map.get("Marques de Dressage Communes (Common Marks)", 0),
        "adv_marks": inv_map.get(
            "Marques de Dressage Avancées (Advanced Marks)",
            inv_map.get("Wild Marks", 0),
        ),
    }

    from core.troop_engine import detecter_jours_avant_kvk_j4

    decalage_srv = int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0
    info_kvk = detecter_jours_avant_kvk_j4(age_serveur=age_srv, decalage_cycle=decalage_srv)
    # Le Jour 3 (Mercredi) du KvK est 1 jour avant le Jour 4 (Jeudi)
    jours_avant_kvk_j3 = max(0, info_kvk["jours"] - 1)

    olander_obj = (
        request.user.experts.filter(expert_id="olander", debloque=True).first()
        if hasattr(request.user, "experts")
        else None
    )
    olander_lvl = int(olander_obj.skill_1_niv) if olander_obj else 0

    bilan = construire_tableau_bord_pets(
        pets_qs=request.user.pets.all(),
        stocks=stocks,
        age_serveur=age_srv,
        strategie=strategie,
        masquer_futurs=not afficher_futurs,
        compte_ferme=compte_ferme,
        jours_avant_kvk_j3=jours_avant_kvk_j3,
        olander_oration_lvl=olander_lvl,
    )


    sel_id = request.GET.get("sel", "").lower()
    pet_actif = next(
        (c for c in bilan["cartes"] if c["id"] == sel_id),
        bilan["cartes"][0] if bilan["cartes"] else None,
    )


    return render(
        request,
        "progression/pets.html",
        {
            "radar_pets": radar_pets,
            "bilan": bilan,
            "pet_actif": pet_actif,
            "stocks": stocks,
            "strategies": STRATEGIES_PETS,
            "strategie_choisie": strategie,
            "afficher_futurs": afficher_futurs,
            "compte_ferme": compte_ferme,
        },
    )


@login_required
def batiments_academy(request):
    """Page dédiée aux Bâtiments (TC 1–30), Truegold (TG1–TG8) & War Academy (T11)."""
    from apps.accounts.models import InventaireItem
    from apps.alliance.models import ConfigurationServeur
    from core.vip_engine import PALIERS_VIP

    etat_vip = getattr(request.user, "etat_vip", None)
    vip_lvl = etat_vip.niveau_vip if etat_vip else 1
    bonus_vip_const = PALIERS_VIP.get(vip_lvl, {}).get("construction_pct", 0.0)

    vitesse_const = float(getattr(request.user, "bonus_vitesse_construction", 120.0) or 120.0) + bonus_vip_const


    for b_meta in CATALOGUE_BATIMENTS:
        BatimentJoueur.objects.get_or_create(joueur=request.user, nom=b_meta["nom"])

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_batiments":
            for b in request.user.batiments.all():
                niv_val = max(
                    1, min(30, int(request.POST.get(f"niv_{b.id}") or b.niveau_actuel))
                )
                tg_val = (
                    max(0, min(8, int(request.POST.get(f"tg_{b.id}") or 0)))
                    if niv_val >= 30
                    else 0
                )
                sub_val = (
                    max(0, min(4, int(request.POST.get(f"sub_tg_{b.id}") or 0)))
                    if (niv_val >= 30 and tg_val < 8)
                    else 0
                )
                b.niveau_actuel = niv_val
                b.niveau_truegold = tg_val
                b.sous_palier_tg = sub_val
                b.save()
            messages.success(
                request, "✅ Niveaux des bâtiments et sous-paliers Truegold enregistrés !"
            )
            return redirect(request.path)

        elif action == "save_stocks":
            for nom_it, champ in (
                ("Truegold (Or Pur)", "truegold"),
                ("Tempered Truegold (TTG)", "tempered_tg"),
                ("Truegold Dust (War Academy T11)", "truegold_dust"),
                ("Accélérateurs Construction (min)", "accel_const"),
            ):
                val_s = max(0, int(request.POST.get(champ) or 0))
                InventaireItem.objects.update_or_create(
                    joueur=request.user,
                    item=nom_it,
                    defaults={
                        "categorie": "Bâtiments & Truegold",
                        "stock_actuel": val_s,
                    },
                )
            messages.success(
                request, "✅ Stocks Truegold & Accélérateurs enregistrés !"
            )
            return redirect(request.path)

        elif action == "upgrade_batiment_step":
            nom_bat = request.POST.get("batiment_nom", "").strip()
            bat_obj = request.user.batiments.filter(nom=nom_bat).first()
            if bat_obj:
                if bat_obj.niveau_actuel < 30:
                    bat_obj.niveau_actuel += 1
                    bat_obj.save(update_fields=["niveau_actuel"])
                    messages.success(
                        request,
                        f"🏰 {bat_obj.nom} passé au Niveau {bat_obj.niveau_actuel} !",
                    )
                elif bat_obj.niveau_truegold < 8:
                    cout_tg = max(0, int(request.POST.get("cout_tg") or 0))
                    cout_ttg = max(0, int(request.POST.get("cout_ttg") or 0))
                    inv_tg = request.user.inventaire_items.filter(
                        item="Truegold (Or Pur)"
                    ).first()
                    inv_ttg = request.user.inventaire_items.filter(
                        item="Tempered Truegold (TTG)"
                    ).first()

                    if (inv_tg.stock_actuel if inv_tg else 0) >= cout_tg and (
                        inv_ttg.stock_actuel if inv_ttg else 0
                    ) >= cout_ttg:
                        if inv_tg and cout_tg > 0:
                            inv_tg.stock_actuel -= cout_tg
                            inv_tg.save(update_fields=["stock_actuel"])
                        if inv_ttg and cout_ttg > 0:
                            inv_ttg.stock_actuel -= cout_ttg
                            inv_ttg.save(update_fields=["stock_actuel"])

                        # Avance d'un sous-palier (0/5 -> 1/5 -> ... -> TG suivant)
                        if bat_obj.sous_palier_tg < 4:
                            bat_obj.sous_palier_tg += 1
                            msg = f"✨ {bat_obj.nom} avancé à TG {bat_obj.niveau_truegold} ({bat_obj.sous_palier_tg}/5) !"
                        else:
                            bat_obj.sous_palier_tg = 0
                            bat_obj.niveau_truegold += 1
                            msg = f"🎉 {bat_obj.nom} promu au palier complet TG {bat_obj.niveau_truegold} !"

                        bat_obj.save(update_fields=["niveau_truegold", "sous_palier_tg"])
                        messages.success(request, msg)
                    else:
                        messages.error(
                            request,
                            "❌ Stock Truegold / Tempered Truegold insuffisant pour ce sous-palier.",
                        )
            return redirect(request.path)

            # Dans if request.method == "POST": ajoute ce elif :
        elif action == "save_chantier_config":
            request.user.deux_files_construction = request.POST.get("files2") == "1"
            try:
                vit_val = max(0.0, min(600.0, float(str(request.POST.get("vit_const") or 120.0).replace(",", "."))))
                request.user.bonus_vitesse_construction = vit_val
            except ValueError:
                pass
            request.user.save(update_fields=["deux_files_construction", "bonus_vitesse_construction"])
            messages.success(request, "✅ Paramètres de chantier (2e file & vitesse) enregistrés !")
            return redirect(request.get_full_path())

        elif action == "crediter_crucible":
            tirages_faits = max(1, min(10, int(request.POST.get("tirages_faits") or 5)))
            tg_gagnes = max(0, int(request.POST.get("tg_gagnes") or 0))
            if tg_gagnes > 0:
                inv_tg, _ = InventaireItem.objects.get_or_create(
                    joueur=request.user,
                    item="Truegold (Or Pur)",
                    defaults={"categorie": "Bâtiments & Truegold", "stock_actuel": 0},
                )
                inv_tg.stock_actuel += tg_gagnes
                inv_tg.save(update_fields=["stock_actuel"])
            request.session[f"crucible_faits_{timezone.localdate().isoformat()}"] = tirages_faits
            messages.success(
                request,
                f"🔥 Truegold Crucible crédité : +{tg_gagnes} Truegold ajoutés à votre inventaire !",
            )
            return redirect(request.get_full_path())




    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1
    kid_srv = config_srv.kingdom_id if config_srv else 2236
    radar_tg = evaluer_timeline_truegold(age_srv, kid_srv)

    profil_jeu = (
        request.GET.get("profil")
        or "F2P / Équilibré (Infanterie → Archers → Cavalerie)"
    )
    inv_map = {it.item: it.stock_actuel for it in request.user.inventaire_items.all()}
    stocks = {
        "truegold": inv_map.get("Truegold (Or Pur)", 0),
        "tempered_tg": inv_map.get("Tempered Truegold (TTG)", 0),
        "truegold_dust": inv_map.get("Truegold Dust (War Academy T11)", 0),
        "accel_const": inv_map.get("Accélérateurs Construction (min)", 0),
    }

    vitesse_const = float(getattr(request.user, "bonus_vitesse_construction", 120.0) or 120.0)
    deux_files_construction = bool(getattr(request.user, "deux_files_construction", False))
    ministre_int = request.GET.get("ministre_int", "1") == "1"


    olander_obj = (
        request.user.experts.filter(expert_id="olander", debloque=True).first()
        if hasattr(request.user, "experts")
        else None
    )
    olander_lvl = int(olander_obj.skill_1_niv) if olander_obj else 0
    from core.troop_engine import detecter_jours_avant_kvk_j4

    decalage_srv = int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0
    info_kvk = detecter_jours_avant_kvk_j4(age_serveur=age_srv, decalage_cycle=decalage_srv)
    jours_avant_kvk_j1 = max(0, info_kvk["jours"] - 3)

    crucible_faits_auj = int(
        request.session.get(f"crucible_faits_{timezone.localdate().isoformat()}", 0)
    )

    bilan = construire_tableau_bord_batiments(
        batiments_qs=request.user.batiments.all(),
        stocks=stocks,
        profil_jeu=profil_jeu,
        bonus_vitesse_const_pct=vitesse_const,
        ministre_interieur=ministre_int,
        olander_oration_lvl=olander_lvl,
        jours_avant_kvk=jours_avant_kvk_j1,
        deux_files_construction=deux_files_construction,
        crucible_faits_auj=crucible_faits_auj,
    )


    return render(
        request,
        "progression/batiments.html",
        {
            "radar_tg": radar_tg,
            "bilan": bilan,
            "stocks": stocks,
            "jours_accel": round(stocks["accel_const"] / 1440, 1),
            "profil_jeu": profil_jeu,
            "vitesse_const": vitesse_const,
            "ministre_int": ministre_int,
            "deux_files_construction": deux_files_construction,
        },
    )



@login_required
def routine_quotidienne(request):
    """Check-list quotidienne interactive synchronisée sur l'horloge UTC et l'âge du serveur."""
    from apps.alliance.models import ConfigurationServeur

    timers = calculer_timers_utc()
    routine_obj, _ = RoutineQuotidienneJoueur.objects.get_or_create(
        joueur=request.user,
        date_utc=timers["date_utc"],
        defaults={"mode_routine": "STANDARD", "taches_cochees_json": []},
    )

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1
    kid_srv = config_srv.kingdom_id if config_srv else 2236

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "set_mode":
            nouveau_mode = request.POST.get("mode_routine", "STANDARD")
            if nouveau_mode in ("EXPRESS", "STANDARD", "COMPETITIF"):
                routine_obj.mode_routine = nouveau_mode
                routine_obj.save(update_fields=["mode_routine"])
            return redirect(request.path)

        elif action == "toggle_task":
            tid = request.POST.get("task_id", "").strip()
            coches = list(routine_obj.taches_cochees_json or [])
            if tid in coches:
                coches.remove(tid)
            elif tid:
                coches.append(tid)
            routine_obj.taches_cochees_json = coches
            routine_obj.save(update_fields=["taches_cochees_json"])
            return redirect(request.path)

        elif action == "reset_today":
            routine_obj.taches_cochees_json = []
            routine_obj.save(update_fields=["taches_cochees_json"])
            messages.info(request, "🔄 Check-list du jour réinitialisée.")
            return redirect(request.path)

    checklist = construire_checklist_quotidienne(
        age_serveur=age_srv,
        mode_routine=routine_obj.mode_routine,
        taches_cochees=routine_obj.taches_cochees_json or [],
    )

    return render(
        request,
        "progression/routine.html",
        {
            "timers": timers,
            "routine": routine_obj,
            "checklist": checklist,
            "age_serveur": age_srv,
            "kid_serveur": kid_srv,
            "modes_choices": RoutineQuotidienneJoueur.MODES_CHOICES,
        },
    )


@login_required
def recherches_academy(request):
    """Planificateur de Recherches Académie (Control Panel, Optimal Search Order, Growth/Economy/Battle)."""
    from apps.accounts.models import InventaireItem

    acad_obj = request.user.batiments.filter(nom__icontains="Académie").first()
    acad_defaut = acad_obj.niveau_actuel if acad_obj else 25

    etat, _ = EtatAcademieJoueur.objects.get_or_create(
        joueur=request.user,
        defaults={
            "niveau_academie": acad_defaut,
            "bonus_vitesse_pct": 110.0,
            "angle_recherche": "CROISSANCE_VITESSE",
            "arbres_cibles_json": ["GROWTH", "ECONOMY", "BATTLE"],
            "prio_vitesse_recherche": True,
            "prio_vitesse_construction": True,
            "mode_kvk": False,
            "limiter_par_ressources": False,
            "auto_prerequis": True,
            "niveaux_tech_json": {},
        },
    )

    onglet_actif = request.GET.get("tab") or request.POST.get("tab") or "optimal"

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_control_panel":
            etat.angle_recherche = request.POST.get(
                "angle_recherche", "CROISSANCE_VITESSE"
            )
            etat.bonus_vitesse_pct = max(
                0.0,
                float(
                    str(request.POST.get("bonus_vitesse_pct") or 0).replace(",", ".")
                ),
            )
            etat.niveau_academie = max(
                1, min(30, int(request.POST.get("niveau_academie") or 1))
            )
            cibles = request.POST.getlist("arbres_cibles")
            etat.arbres_cibles_json = (
                cibles if cibles else ["GROWTH", "ECONOMY", "BATTLE"]
            )
            etat.prio_vitesse_recherche = (
                request.POST.get("prio_vitesse_recherche") == "on"
            )
            etat.prio_vitesse_construction = (
                request.POST.get("prio_vitesse_construction") == "on"
            )
            etat.mode_kvk = request.POST.get("mode_kvk") == "on"
            etat.limiter_par_ressources = (
                request.POST.get("limiter_par_ressources") == "on"
            )
            etat.auto_prerequis = request.POST.get("auto_prerequis") == "on"
            etat.save()

            # Mise à jour optionnelle des accélérateurs (jours + heures) dans l'inventaire
            if "accel_jours" in request.POST or "accel_heures" in request.POST:
                j_val = max(0, int(request.POST.get("accel_jours") or 0))
                h_val = max(0, int(request.POST.get("accel_heures") or 0))
                total_min_rech = (j_val * 1440) + (h_val * 60)
                InventaireItem.objects.update_or_create(
                    joueur=request.user,
                    item="Accélérateurs Recherche (min)",
                    defaults={
                        "categorie": "Accélérateurs",
                        "stock_actuel": total_min_rech,
                    },
                )

            messages.success(request, "✅ Réglages du Control Panel enregistrés !")
            return redirect(f"{request.path}?tab={onglet_actif}")

        elif action == "mark_done":
            tid = request.POST.get("tech_id", "").strip()
            step_val = int(request.POST.get("step") or 1)
            etat.niveaux_tech_json = appliquer_prerequis_cascades(
                etat.niveaux_tech_json or {},
                tech_id=tid,
                nouveau_niveau=step_val,
                auto_prerequis=etat.auto_prerequis,
            )
            etat.save(update_fields=["niveaux_tech_json"])
            messages.success(request, "✅ Recherche marquée comme terminée !")
            return redirect(f"{request.path}?tab={onglet_actif}")

        elif action == "toggle_step":
            tid = request.POST.get("tech_id", "").strip()
            step_val = int(request.POST.get("step") or 1)
            cur = int((etat.niveaux_tech_json or {}).get(tid, 0))
            nouveau = (step_val - 1) if cur >= step_val else step_val
            etat.niveaux_tech_json = appliquer_prerequis_cascades(
                etat.niveaux_tech_json or {},
                tech_id=tid,
                nouveau_niveau=nouveau,
                auto_prerequis=etat.auto_prerequis,
            )
            etat.save(update_fields=["niveaux_tech_json"])
            return redirect(f"{request.path}?tab={onglet_actif}")

        elif action == "reset_tree":
            code_arbre = request.POST.get("arbre_code", "").strip()
            prefixe = (
                "g_"
                if code_arbre == "GROWTH"
                else ("e_" if code_arbre == "ECONOMY" else "b_")
            )
            etat.niveaux_tech_json = {
                k: v
                for k, v in (etat.niveaux_tech_json or {}).items()
                if not k.startswith(prefixe)
            }
            etat.save(update_fields=["niveaux_tech_json"])
            messages.info(request, f"🔄 Arbre {code_arbre} réinitialisé.")
            return redirect(f"{request.path}?tab={onglet_actif}")

        elif action == "reset_all":
            etat.niveaux_tech_json = {}
            etat.save(update_fields=["niveaux_tech_json"])
            messages.info(request, "🔄 Toutes les recherches ont été réinitialisées.")
            return redirect(f"{request.path}?tab={onglet_actif}")

    inv_map = {it.item: it.stock_actuel for it in request.user.inventaire_items.all()}
    total_acc_min = inv_map.get("Accélérateurs Recherche (min)", 0) + inv_map.get(
        "Accélérateurs Universels (min)", 0
    )
    acc_jours = total_acc_min // 1440
    acc_heures = (total_acc_min % 1440) // 60

    stocks_ressources = {
        "food": inv_map.get("Pain / Nourriture (Food)", 0),
        "wood": inv_map.get("Bois (Wood)", 0),
        "stone": inv_map.get("Pierre (Stone)", 0),
        "iron": inv_map.get("Fer (Iron)", 0),
    }

    from apps.alliance.models import ConfigurationServeur
    from core.troop_engine import detecter_jours_avant_kvk_j4

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    decalage_srv = int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0

    info_kvk = detecter_jours_avant_kvk_j4(age_serveur=age_srv, decalage_cycle=decalage_srv)
    jours_avant_kvk_j2 = max(0, info_kvk["jours"] - 2)

    olander_obj = (
        request.user.experts.filter(expert_id="olander", debloque=True).first()
        if hasattr(request.user, "experts")
        else None
    )
    olander_lvl = int(olander_obj.skill_1_niv) if olander_obj else 0

    bilan = construire_optimiseur_academie(
        niveaux_actuels=etat.niveaux_tech_json or {},
        niveau_academie=etat.niveau_academie,
        bonus_vitesse_pct=etat.bonus_vitesse_pct,
        angle_recherche=etat.angle_recherche,
        arbres_cibles=etat.arbres_cibles_json or ["GROWTH", "ECONOMY", "BATTLE"],
        prio_vitesse_recherche=etat.prio_vitesse_recherche,
        prio_vitesse_construction=etat.prio_vitesse_construction,
        mode_kvk=etat.mode_kvk,
        budget_accel_secondes=total_acc_min * 60,
        limiter_par_ressources=etat.limiter_par_ressources,
        stocks_ressources=stocks_ressources,
        jours_avant_kvk_j2=jours_avant_kvk_j2,
        olander_oration_lvl=olander_lvl,
    )

    return render(
        request,
        "progression/recherches.html",
        {
            "etat": etat,
            "bilan": bilan,
            "onglet_actif": onglet_actif,
            "angles_choices": ANGLES_RECHERCHE,
            "acc_jours": acc_jours,
            "acc_heures": acc_heures,
            "stocks_ressources": stocks_ressources,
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
                    # Libère le set principal sur la classe à 0% pour le prêter à une autre escouade
                    request.user.hero_gear.filter(classe=cl, hero_porteur=h_item["nom"]).update(hero_porteur="")

            messages.success(
                request,
                f"🗡️ Sets Principaux équipés pour {esc_cible['titre']} ({esc_cible['ratio']}) : {' · '.join(equipes_noms)} !",
            )
        return redirect(f"{request.path}?profil={profil}&gen={gen_actuelle}")

    return render(
        request,
        "progression/governor_duel.html",
        {
            "plan_gd": plan_gd,
            "radar_gen": radar_gen,
            "generations_choices": (3, 4, 5, 6, 7, 8),
        },
    )

def _construire_paliers_etoiles() -> list[dict]:
    """Génère les 31 combinaisons officielles (0★ Tier 0 à 5★ Tier 0, 6 segments par étoile)."""
    paliers = []
    for etoile in range(5):
        for tier in range(6):
            val = round(etoile + (tier / 6.0), 4)
            label = f"{etoile}★ · Tier {tier}" if tier > 0 else f"{etoile}★ · Tier 0"
            paliers.append(
                {
                    "valeur": val,
                    "valeur_str": f"{val:.4f}",
                    "label": label,
                    "etoile": etoile,
                    "tier": tier,
                }
            )
    paliers.append(
        {
            "valeur": 5.0,
            "valeur_str": "5.0000",
            "label": "5★ · Tier 0 (Max)",
            "etoile": 5,
            "tier": 0,
        }
    )
    return paliers


def _normaliser_valeur_etoile(val_brut: float) -> str:
    """Aligne toute valeur existante (ex: 3.5) sur le palier 1/6 le plus proche."""
    val = max(0.0, min(5.0, float(val_brut or 0.0)))
    sixiemes = round(val * 6.0)
    return f"{round(sixiemes / 6.0, 4):.4f}"
