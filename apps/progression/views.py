import os
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from core.hero_engine import calculer_formations_tactiques, simuler_plan_heros
from core.island_engine import simuler_plan_ile
from core.pet_master_engine import charger_json_safe, simuler_plan_experts, simuler_plan_pets
from core.research_engine import (
    charger_referentiel_recherches,
    extraire_catalogue_technologies,
    simuler_roadmap_recherches,
)
from .models import (
    EtatIleJoueur,
    ExpertJoueur,
    HeroJoueur,
    OrientationRechercheJoueur,
    PetJoueur,
)

MULTIPLICATEURS_TIER = {"T6": 18, "T7": 26, "T8": 38, "T9": 55, "T10": 80, "T11": 115}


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
        HeroJoueur.objects.bulk_create([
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
        ])

    base_dir = settings.BASE_DIR
    pets_json = charger_json_safe(os.path.join(base_dir, "data", "pets.json"), key="pets")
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
    pwr_bat = sum((b.niveau_actuel * 85000) + (b.niveau_truegold * 450000) for b in user.batiments.all())
    pwr_trp = 0
    soldats = 0
    for t in user.troupes.all():
        pwr_trp += t.effectif_total * MULTIPLICATEURS_TIER.get(t.tier_actuel, 55)
        soldats += t.effectif_total
    pwr_heros = sum(
        int((h.niveau * 12000) + (h.etoiles * 280000) + (h.equipement_exclusif * 160000))
        for h in user.heros.filter(actif=True)
    )
    pwr_tech = sum(niv * 6500 for niv in (user.config_recherche.niveaux_tech_json or {}).values())
    return {
        "total": pwr_bat + pwr_trp + pwr_heros + pwr_tech,
        "batiments": pwr_bat,
        "troupes": pwr_trp,
        "soldats": soldats,
        "heros": pwr_heros,
        "tech": pwr_tech,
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

    # 1. Arbre de Recherches
    cfg_tech = request.user.config_recherche
    acad_obj = request.user.batiments.filter(nom__icontains="Académie").first()
    niv_academie = acad_obj.niveau_actuel if acad_obj else 25

    ref_tech = charger_referentiel_recherches(os.path.join(settings.BASE_DIR, "data", "research.json"))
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
    etapes_ile, _, _ = simuler_plan_ile({
        "fontaine": ile.fontaine_niv,
        "essence": ile.essence_stock,
        "prosp_jeu": ile.prosperite_jeu,
    })

    ref_pets = charger_json_safe(os.path.join(settings.BASE_DIR, "data", "pets.json"), key="pets")
    pets_qs = request.user.pets.all().order_by("-generation", "-niveau_actuel", "nom_fr")
    plan_pets = simuler_plan_pets(
        ref_pets,
        list(pets_qs.filter(debloque=True).values()),
        {"food": inv.get("Nourriture de Familier (Pet Food)", 0)},
    )

    ref_masters = charger_json_safe(os.path.join(settings.BASE_DIR, "data", "masters.json"))
    experts_qs = request.user.experts.all().order_by("-debloque", "-niveau_affinite", "nom")
    plan_experts = simuler_plan_experts(
        ref_masters,
        list(experts_qs.filter(debloque=True).values()),
        inv.get("Manuscrits d'Expert (Manuscripts)", 0),
        inv.get("EXP Compétence Expert", 0),
    )

    return render(
        request,
        "progression/dashboard.html",
        {
            "bilan": bilan,
            "batiments": request.user.batiments.all(),
            "troupes": request.user.troupes.all(),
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

    for t in request.user.troupes.all():
        if f"trp_tier_{t.id}" in request.POST:
            t.tier_actuel = request.POST.get(f"trp_tier_{t.id}", t.tier_actuel)
            t.effectif_total = max(0, int(request.POST.get(f"trp_eff_{t.id}") or 0))
            t.qte_a_promouvoir = max(0, int(request.POST.get(f"trp_prom_{t.id}") or 0))
            t.save(update_fields=["tier_actuel", "effectif_total", "qte_a_promouvoir"])

    messages.success(request, "✅ Bâtiments, niveaux Truegold et effectifs de troupes enregistrés.")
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

    messages.success(request, "✅ Arbre de recherches, orientation et vitesse mis à jour.")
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
    ref_tech = charger_referentiel_recherches(os.path.join(settings.BASE_DIR, "data", "research.json"))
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
        messages.success(request, f"🔬 Recherche validée : {prem['name_fr']} Niv. {prem['vers_lvl']} ({prem['buff_txt']})")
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

    messages.success(request, "✅ Collection des Héros et formations tactiques mises à jour.")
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
                "etoiles": max(0.0, min(5.0, float(request.POST.get("etoiles") or 1.0))),
                "niveau": max(1, min(80, int(request.POST.get("niveau") or 1))),
                "equipement_exclusif": max(0, min(10, int(request.POST.get("equipement_exclusif") or 0))),
            },
        )
        messages.success(request, f"🦸 Héros « {nom} » ajouté à ta collection.")
    return redirect("progression:dashboard")


@login_required
@require_POST
def sauvegarder_ile_pets_experts(request):
    ile = request.user.etat_ile
    ile.fontaine_niv = max(1, min(12, int(request.POST.get("fontaine_niv") or ile.fontaine_niv)))
    ile.essence_stock = max(0, int(request.POST.get("essence_stock") or 0))
    ile.prosperite_jeu = max(0, int(request.POST.get("prosperite_jeu") or 0))
    ile.save()

    for p in request.user.pets.all():
        if f"pet_niv_{p.id}" in request.POST:
            p.debloque = request.POST.get(f"pet_deb_{p.id}") == "on"
            p.niveau_actuel = max(1, min(100, int(request.POST.get(f"pet_niv_{p.id}") or 1)))
            p.save(update_fields=["debloque", "niveau_actuel"])

    for e in request.user.experts.all():
        if f"exp_aff_{e.id}" in request.POST:
            e.debloque = request.POST.get(f"exp_deb_{e.id}") == "on"
            e.niveau_affinite = max(1, min(100, int(request.POST.get(f"exp_aff_{e.id}") or 1)))
            e.skill_1_niv = max(1, min(10, int(request.POST.get(f"exp_s1_{e.id}") or 1)))
            e.skill_2_niv = max(1, min(10, int(request.POST.get(f"exp_s2_{e.id}") or 1)))
            e.skill_3_niv = max(1, min(10, int(request.POST.get(f"exp_s3_{e.id}") or 1)))
            e.skill_4_niv = max(1, min(10, int(request.POST.get(f"exp_s4_{e.id}") or 1)))
            e.save()

    messages.success(request, "✅ État de l'Île, des Familiers et des Experts enregistré.")
    return redirect("progression:dashboard")
