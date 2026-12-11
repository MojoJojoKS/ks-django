from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.db import transaction

from apps.accounts.models import InventaireItem
from apps.alliance.models import ConfigurationServeur
from core.db import lundi_de_la_semaine
from core.gear_engine import (
    LABELS_PALIERS,
    PRIORITE_PIECES_HERO_GEAR,
    bonus_stat_hero_gear,
    calculer_xp_reforge_recuperable,
    simuler_roadmap_charmes,
    simuler_roadmap_gov_gear,
    simuler_roadmap_hero_gear,
    synthetiser_besoins_futurs,
)
from core.shop_engine import (
    CATALOGUE_BOUTIQUES,
    MAPPING_ACHAT_INVENTAIRE,
    QUANTITE_PAR_ACHAT,
)
from core.shop_engine import generer_priorites_boutiques
from .models import (
    CharmeGovGear,
    PieceGovGear,
    PieceHeroGear,
    QuotaEchangeGovGear,
    init_gear_joueur,
)


def _get_stocks_et_ratios(user):
    inv = {it.item: it.stock_actuel for it in user.inventaire_items.all()}
    ratios = {
        "Infanterie": user.ratio_infanterie,
        "Cavalerie": user.ratio_cavalerie,
        "Archers": user.ratio_archers,
    }
    return inv, ratios


def _verifier_reset_quotas(quotas_obj):
    lundi_cur = lundi_de_la_semaine()
    if quotas_obj.semaine_lundi != lundi_cur:
        quotas_obj.semaine_lundi = lundi_cur
        quotas_obj.q100_sat_vis = 20
        quotas_obj.q100_fil_vis = 20
        quotas_obj.q100_sat_fil = 20
        quotas_obj.q50_sat_vis = 20
        quotas_obj.q50_fil_vis = 20
        quotas_obj.q50_sat_fil = 20
        quotas_obj.save()


@login_required
def dashboard_gear(request):
    if not request.user.gov_gear.exists():
        pieces_gov = [
            ("Casque", "Infanterie"),
            ("Plastron", "Infanterie"),
            ("Anneau", "Cavalerie"),
            ("Amulette", "Cavalerie"),
            ("Gants", "Archers"),
            ("Bottes", "Archers"),
        ]
        PieceGovGear.objects.bulk_create(
            [
                PieceGovGear(joueur=request.user, piece=pc, classe=cl)
                for pc, cl in pieces_gov
            ],
            ignore_conflicts=True,
        )

    if not request.user.charmes.exists():
        pieces_gov = [
            ("Casque", "Infanterie"),
            ("Plastron", "Infanterie"),
            ("Anneau", "Cavalerie"),
            ("Amulette", "Cavalerie"),
            ("Gants", "Archers"),
            ("Bottes", "Archers"),
        ]
        CharmeGovGear.objects.bulk_create(
            [
                CharmeGovGear(joueur=request.user, piece=pc, classe=cl, slot_num=slot)
                for pc, cl in pieces_gov
                for slot in (1, 2, 3)
            ],
            ignore_conflicts=True,
        )

    if not request.user.hero_gear.exists():
        sets_hero = [
            ("Infanterie", "Gants", "Défense"),
            ("Infanterie", "Bottes", "Défense"),
            ("Infanterie", "Casque", "Attaque"),
            ("Infanterie", "Plastron", "Attaque"),
            ("Archers", "Casque", "Attaque"),
            ("Archers", "Plastron", "Attaque"),
            ("Archers", "Gants", "Défense"),
            ("Archers", "Bottes", "Défense"),
            ("Cavalerie", "Casque", "Attaque"),
            ("Cavalerie", "Plastron", "Attaque"),
            ("Cavalerie", "Gants", "Défense"),
            ("Cavalerie", "Bottes", "Défense"),
        ]
        PieceHeroGear.objects.bulk_create(
            [
                PieceHeroGear(joueur=request.user, classe=cl, piece=pc, stat_type=st)
                for cl, pc, st in sets_hero
            ],
            ignore_conflicts=True,
        )

    quotas_obj, _ = QuotaEchangeGovGear.objects.get_or_create(joueur=request.user)
    _verifier_reset_quotas(quotas_obj)

    inv, ratios = _get_stocks_et_ratios(request.user)

    # 1. Gov Gear
    gov_qs = request.user.gov_gear.all()
    stocks_gov = {
        "satin": inv.get("Satin (Matériau Équipement)", 0),
        "threads": inv.get("Fils Dorés (Gilded Threads)", 0),
        "vision": inv.get("Visions d'Artisan (Artisan's Vision)", 0),
    }
    roadmap_gov = simuler_roadmap_gov_gear(
        list(gov_qs.values("piece", "classe", "palier_actuel")),
        stocks_gov,
        {
            "q100_sat_vis": quotas_obj.q100_sat_vis,
            "q100_fil_vis": quotas_obj.q100_fil_vis,
            "q100_sat_fil": quotas_obj.q100_sat_fil,
            "q50_sat_vis": quotas_obj.q50_sat_vis,
            "q50_fil_vis": quotas_obj.q50_fil_vis,
            "q50_sat_fil": quotas_obj.q50_sat_fil,
        },
        ratios,
        quotas_obj.autoriser_echange_100,
        quotas_obj.autoriser_urgence_50,
    )

    # 2. 18 Charmes (groupés par pièce)
    charmes_qs = request.user.charmes.all()
    charmes_par_piece = {}
    for c in charmes_qs:
        charmes_par_piece.setdefault((c.piece, c.classe), []).append(c)

    stocks_charmes = {
        "guides": inv.get("Charm Guide (Guide de Charme)", 0),
        "designs": inv.get("Charm Design (Plan de Charme)", 0),
        "secrets": inv.get("Charm Secret (Joyau de Charme)", 0),
    }
    roadmap_charmes = simuler_roadmap_charmes(
        list(charmes_qs.values("piece", "classe", "slot_num", "niveau")),
        stocks_charmes,
        ratios,
    )

    # 3. Hero Gear (3 sets)
    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1
    tc_obj = request.user.batiments.filter(nom__icontains="Centre-Ville").first()
    tc_niv = tc_obj.niveau_actuel if tc_obj else 30

    hero_gear_qs = request.user.hero_gear.all()
    pieces_hero_data = []
    for g in hero_gear_qs:
        meta_p = PRIORITE_PIECES_HERO_GEAR.get(
            (g.classe, g.piece),
            {"rang": 99, "poids": 0.5, "stat_cle": g.stat_type, "role": "Standard"},
        )
        pieces_hero_data.append(
            {
                "id": g.id,
                "classe": g.classe,
                "piece": g.piece,
                "stat_type": g.stat_type,
                "rarete": g.rarete,
                "niveau_amelioration": g.niveau_amelioration,
                "niveau_forge": g.niveau_forge,
                "hero_porteur": g.hero_porteur,
                "rang": meta_p["rang"],
                "stat_cle": meta_p["stat_cle"],
                "role": meta_p["role"],
                "bonus_actuel": bonus_stat_hero_gear(
                    g.rarete, g.niveau_amelioration, g.niveau_forge
                ),
            }
        )

    pieces_hero_data.sort(key=lambda x: x["rang"])
    xp_reforge_dispo = calculer_xp_reforge_recuperable(pieces_hero_data)

    stocks_hero = {
        "xp_gear": inv.get("EXP d'Équipement Héros (Points)", 0),
        "hammers": inv.get("Forgehammer (Marteau de Forge)", 0),
        "mythic_gear": inv.get("Coffres Équipement Mythique Héros", 0),
        "mithril": inv.get("Mithril (Ascension Red Gear)", 0),
    }

    roadmap_hero = simuler_roadmap_hero_gear(
        pieces_list=pieces_hero_data,
        stocks=stocks_hero,
        ratios_classes=ratios,
        poids_stats={
            "Défense": 1.3,
            "Attaque": 1.3,
            "PV (Santé)": 1.2,
            "Létalité": 1.2,
        },
        pas_xp=5,
        tc_niveau=tc_niv,
        age_serveur=age_srv,
    )

    besoins_futurs = synthetiser_besoins_futurs(
        roadmap_hero=roadmap_hero,
        roadmap_gov=roadmap_gov,
        roadmap_charmes=roadmap_charmes,
        stocks_hero=stocks_hero,
        stocks_gov=stocks_gov,
        stocks_charmes=stocks_charmes,
        horizon_etapes=10,
    )

    soldes_monnaies = {
        "Jetons d'Arène": inv.get("Jetons d'Arène", 0),
        "Jetons d'Alliance": inv.get("Jetons d'Alliance", 0),
        "Badges Mystère": inv.get("Badges Mystère", 0),
        "Jetons Championnat / KvK": inv.get("Jetons Championnat / KvK", 0),
    }

    priorites_boutiques = generer_priorites_boutiques(
        manques_dict=besoins_futurs["manque_a_farmer"],
        soldes_monnaies=soldes_monnaies,
        tc_niveau=tc_niv,
        age_serveur=age_srv,
    )

    from core.gear_engine import analyser_timing_kvk_equipements
    from core.troop_engine import detecter_jours_avant_kvk_j4

    decalage_srv = int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0
    info_kvk = detecter_jours_avant_kvk_j4(age_serveur=age_srv, decalage_cycle=decalage_srv)
    jours_avant_kvk_j1 = max(0, info_kvk["jours"] - 3)

    olander_obj = (
        request.user.experts.filter(expert_id="olander", debloque=True).first()
        if hasattr(request.user, "experts")
        else None
    )
    olander_lvl = int(olander_obj.skill_1_niv) if olander_obj else 0

    gov_faisables_list = [r for r in roadmap_gov if r["faisable"]]
    charmes_faisables_list = [r for r in roadmap_charmes if r["faisable"]]
    hero_faisables_list = [r for r in roadmap_hero if r["faisable"]]

    timing_kvk_gear = analyser_timing_kvk_equipements(
        gov_faisables=gov_faisables_list,
        charmes_faisables=charmes_faisables_list,
        hero_faisables=hero_faisables_list,
        jours_avant_kvk_j1=jours_avant_kvk_j1,
        olander_oration_lvl=olander_lvl,
    )

    return render(
        request,
        "gear/dashboard.html",
        {
            "ratios": ratios,
            "quotas": quotas_obj,
            "labels_paliers": LABELS_PALIERS,
            "gov_gear": gov_qs,
            "charmes_par_piece": charmes_par_piece,
            "hero_gear": hero_gear_qs,
            "pieces_hero_data": pieces_hero_data,
            "xp_reforge_dispo": xp_reforge_dispo,
            "imbuement_rouge_ouvert": (tc_niv >= 30 and age_srv >= 40),
            "gov_faisables": [r for r in roadmap_gov if r["faisable"]],
            "gov_a_venir": [r for r in roadmap_gov if not r["faisable"]][:6],
            "charmes_faisables": [r for r in roadmap_charmes if r["faisable"]],
            "charmes_a_venir": [r for r in roadmap_charmes if not r["faisable"]][:6],
            "hero_faisables": [r for r in roadmap_hero if r["faisable"]],
            "hero_a_venir": [r for r in roadmap_hero if not r["faisable"]][:6],
            "besoins_futurs": besoins_futurs,
            "stocks": {
                **stocks_gov,
                **stocks_charmes,
                **stocks_hero,
                "arene": inv.get("Jetons d'Arène", 0),
                "alliance": inv.get("Jetons d'Alliance", 0),
                "mystere": inv.get("Badges Mystère", 0),
                "kvk": inv.get("Jetons Championnat / KvK", 0),
            },
            "soldes_monnaies": soldes_monnaies,
            "priorites_boutiques": priorites_boutiques,
            "timing_kvk_gear": timing_kvk_gear,
        },
    )


@login_required
@require_POST
def sauvegarder_monnaies_boutiques(request):
    correspondances = (
        ("Jetons d'Arène", "monnaie_arene"),
        ("Jetons d'Alliance", "monnaie_alliance"),
        ("Badges Mystère", "monnaie_mystere"),
        ("Jetons Championnat / KvK", "monnaie_kvk"),
    )
    for nom_item, champ_post in correspondances:
        val = max(0, int(request.POST.get(champ_post) or 0))
        InventaireItem.objects.update_or_create(
            joueur=request.user,
            item=nom_item,
            defaults={"categorie": "Monnaies Boutiques", "stock_actuel": val},
        )
    messages.success(request, "✅ Soldes des monnaies de boutiques mis à jour !")
    return redirect("gear:dashboard")


@login_required
@require_POST
def sauvegarder_gov_gear_et_quotas(request):
    for g in request.user.gov_gear.all():
        val = request.POST.get(f"gov_palier_{g.id}")
        if val in LABELS_PALIERS:
            g.palier_actuel = val
            g.save(update_fields=["palier_actuel"])

    q = request.user.quotas_gov_gear
    q.q100_sat_vis = max(0, min(20, int(request.POST.get("q100_sat_vis") or 0)))
    q.q100_fil_vis = max(0, min(20, int(request.POST.get("q100_fil_vis") or 0)))
    q.q100_sat_fil = max(0, min(20, int(request.POST.get("q100_sat_fil") or 0)))
    q.q50_sat_vis = max(0, min(20, int(request.POST.get("q50_sat_vis") or 0)))
    q.q50_fil_vis = max(0, min(20, int(request.POST.get("q50_fil_vis") or 0)))
    q.q50_sat_fil = max(0, min(20, int(request.POST.get("q50_sat_fil") or 0)))
    q.autoriser_echange_100 = request.POST.get("autoriser_echange_100") == "on"
    q.autoriser_urgence_50 = request.POST.get("autoriser_urgence_50") == "on"
    q.save()

    messages.success(
        request, "✅ Équipement Gouverneur et quotas hebdomadaires enregistrés."
    )
    return redirect("gear:dashboard")


@login_required
@require_POST
def appliquer_etape_gov_gear(request):
    quotas_obj = request.user.quotas_gov_gear
    inv, ratios = _get_stocks_et_ratios(request.user)
    roadmap = simuler_roadmap_gov_gear(
        list(request.user.gov_gear.values("piece", "classe", "palier_actuel")),
        {
            "satin": inv.get("Satin (Matériau Équipement)", 0),
            "threads": inv.get("Fils Dorés (Gilded Threads)", 0),
            "vision": inv.get("Visions d'Artisan (Artisan's Vision)", 0),
        },
        {
            "q100_sat_vis": quotas_obj.q100_sat_vis,
            "q100_fil_vis": quotas_obj.q100_fil_vis,
            "q100_sat_fil": quotas_obj.q100_sat_fil,
            "q50_sat_vis": quotas_obj.q50_sat_vis,
            "q50_fil_vis": quotas_obj.q50_fil_vis,
            "q50_sat_fil": quotas_obj.q50_sat_fil,
        },
        ratios,
        quotas_obj.autoriser_echange_100,
        quotas_obj.autoriser_urgence_50,
    )
    faisables = [r for r in roadmap if r["faisable"]]
    if faisables:
        prem = faisables[0]
        PieceGovGear.objects.filter(joueur=request.user, piece=prem["piece"]).update(
            palier_actuel=prem["vers_label"]
        )

        st_ap = prem["stock_apres"]
        InventaireItem.objects.filter(
            joueur=request.user, item="Satin (Matériau Équipement)"
        ).update(stock_actuel=st_ap["satin"])
        InventaireItem.objects.filter(
            joueur=request.user, item="Fils Dorés (Gilded Threads)"
        ).update(stock_actuel=st_ap["threads"])
        InventaireItem.objects.filter(
            joueur=request.user, item="Visions d'Artisan (Artisan's Vision)"
        ).update(stock_actuel=st_ap["vision"])

        q_ap = prem["quotas_apres"]
        for champ in [
            "q100_sat_vis",
            "q100_fil_vis",
            "q100_sat_fil",
            "q50_sat_vis",
            "q50_fil_vis",
            "q50_sat_fil",
        ]:
            setattr(quotas_obj, champ, q_ap[champ])
        quotas_obj.save()
        messages.success(request, f"🛡️ Étape validée : {prem['action']}")
    return redirect("gear:dashboard")


@login_required
@require_POST
def sauvegarder_charmes(request):
    for c in request.user.charmes.all():
        val = request.POST.get(f"charme_niv_{c.id}")
        if val is not None:
            c.niveau = max(0, min(16, int(val or 0)))
            c.save(update_fields=["niveau"])
    messages.success(request, "✅ Niveaux des 18 charmes enregistrés.")
    return redirect("gear:dashboard")


@login_required
@require_POST
def appliquer_etape_charme(request):
    inv, ratios = _get_stocks_et_ratios(request.user)
    roadmap = simuler_roadmap_charmes(
        list(request.user.charmes.values("piece", "classe", "slot_num", "niveau")),
        {
            "guides": inv.get("Charm Guide (Guide de Charme)", 0),
            "designs": inv.get("Charm Design (Plan de Charme)", 0),
            "secrets": inv.get("Charm Secret (Joyau de Charme)", 0),
        },
        ratios,
    )
    faisables = [r for r in roadmap if r["faisable"]]
    if faisables:
        prem = faisables[0]
        CharmeGovGear.objects.filter(
            joueur=request.user,
            piece=prem["piece"],
            slot_num=prem["slot_num"],
        ).update(niveau=prem["vers_lvl"])

        InventaireItem.objects.filter(
            joueur=request.user,
            item="Charm Guide (Guide de Charme)",
        ).update(
            stock_actuel=max(
                0, inv.get("Charm Guide (Guide de Charme)", 0) - prem["guides"]
            )
        )
        InventaireItem.objects.filter(
            joueur=request.user,
            item="Charm Design (Plan de Charme)",
        ).update(
            stock_actuel=max(
                0, inv.get("Charm Design (Plan de Charme)", 0) - prem["designs"]
            )
        )
        InventaireItem.objects.filter(
            joueur=request.user,
            item="Charm Secret (Joyau de Charme)",
        ).update(
            stock_actuel=max(
                0, inv.get("Charm Secret (Joyau de Charme)", 0) - prem["secrets"]
            )
        )
        messages.success(request, f"💎 Charme amélioré : {prem['action']}")
    return redirect("gear:dashboard")


@login_required
@require_POST
def sauvegarder_hero_gear(request):
    for hg in request.user.hero_gear.all():
        rar = request.POST.get(f"hg_rar_{hg.id}")
        niv = request.POST.get(f"hg_niv_{hg.id}")
        fg = request.POST.get(f"hg_fg_{hg.id}")
        port = request.POST.get(f"hg_port_{hg.id}")
        if rar in ("Épique", "Mythique", "Rouge"):
            hg.rarete = rar
        if niv is not None:
            hg.niveau_amelioration = max(0, min(200, int(niv or 0)))
        if fg is not None:
            hg.niveau_forge = max(0, min(20, int(fg or 0)))
        if port is not None:
            hg.hero_porteur = port.strip()
        hg.save()
    messages.success(request, "✅ Sets d'Équipement Héros enregistrés.")
    return redirect("gear:dashboard")


@login_required
@require_POST
def appliquer_etape_hero_gear(request):
    inv, ratios = _get_stocks_et_ratios(request.user)
    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1
    tc_obj = request.user.batiments.filter(nom__icontains="Centre-Ville").first()
    tc_niv = tc_obj.niveau_actuel if tc_obj else 30

    roadmap = simuler_roadmap_hero_gear(
        list(request.user.hero_gear.values()),
        {
            "xp_gear": inv.get("EXP d'Équipement Héros (Points)", 0),
            "hammers": inv.get("Forgehammer (Marteau de Forge)", 0),
            "mythic_gear": inv.get("Coffres Équipement Mythique Héros", 0),
            "mithril": inv.get("Mithril (Ascension Red Gear)", 0),
        },
        ratios,
        {"Défense": 1.3, "Attaque": 1.3, "PV (Santé)": 1.2, "Létalité": 1.2},
        pas_xp=5,
        tc_niveau=tc_niv,
        age_serveur=age_srv,
    )
    faisables = [r for r in roadmap if r["faisable"]]
    if faisables:
        prem = faisables[0]
        PieceHeroGear.objects.filter(
            joueur=request.user,
            classe=prem["classe"],
            piece=prem["piece"],
        ).update(
            rarete=prem["next_rar"],
            niveau_amelioration=prem["next_am"],
            niveau_forge=prem["next_fg"],
        )
        InventaireItem.objects.filter(
            joueur=request.user,
            item="EXP d'Équipement Héros (Points)",
        ).update(
            stock_actuel=max(
                0, inv.get("EXP d'Équipement Héros (Points)", 0) - prem["xp_req"]
            )
        )
        InventaireItem.objects.filter(
            joueur=request.user,
            item="Forgehammer (Marteau de Forge)",
        ).update(
            stock_actuel=max(
                0, inv.get("Forgehammer (Marteau de Forge)", 0) - prem["hammers_req"]
            )
        )
        InventaireItem.objects.filter(
            joueur=request.user,
            item="Coffres Équipement Mythique Héros",
        ).update(
            stock_actuel=max(
                0, inv.get("Coffres Équipement Mythique Héros", 0) - prem["mythic_req"]
            )
        )
        InventaireItem.objects.filter(
            joueur=request.user,
            item="Mithril (Ascension Red Gear)",
        ).update(
            stock_actuel=max(
                0, inv.get("Mithril (Ascension Red Gear)", 0) - prem["mithril_req"]
            )
        )
        messages.success(request, f"🔨 Équipement Héros amélioré : {prem['action']}")
    return redirect("gear:dashboard")


@login_required
@require_POST
def acheter_offre_boutique(request):
    item_nom = request.POST.get("item_nom", "").strip()
    quantite_achat = max(1, int(request.POST.get("quantite") or 1))

    offre = next((o for o in CATALOGUE_BOUTIQUES if o["item"] == item_nom), None)
    if not offre:
        messages.error(request, "Offre de boutique introuvable.")
        return redirect("gear:dashboard")

    cle_def = offre["cle_deficit"]
    cible_inv = MAPPING_ACHAT_INVENTAIRE.get(cle_def)
    if not cible_inv:
        messages.error(
            request, "Correspondance d'inventaire non configurée pour cet article."
        )
        return redirect("gear:dashboard")

    cout_total = int(offre["prix_unitaire"]) * quantite_achat
    gain_unitaire = QUANTITE_PAR_ACHAT.get(cle_def, 1)
    gain_total = gain_unitaire * quantite_achat

    with transaction.atomic():
        monnaie_obj, _ = InventaireItem.objects.select_for_update().get_or_create(
            joueur=request.user,
            item=offre["monnaie"],
            defaults={"categorie": "Monnaies Boutiques", "stock_actuel": 0},
        )
        if monnaie_obj.stock_actuel < cout_total:
            messages.error(
                request,
                f"⚠️ Solde insuffisant en {offre['monnaie']} ({monnaie_obj.stock_actuel:,} dispo / {cout_total:,} requis).",
            )
            return redirect("gear:dashboard")

        # 1. Déduit la monnaie dépensée
        monnaie_obj.stock_actuel -= cout_total
        monnaie_obj.save(update_fields=["stock_actuel"])

        # 2. Crédite l'objet acheté dans l'inventaire
        nom_item_inv, cat_item_inv = cible_inv
        objet_obj, _ = InventaireItem.objects.select_for_update().get_or_create(
            joueur=request.user,
            item=nom_item_inv,
            defaults={"categorie": cat_item_inv, "stock_actuel": 0},
        )
        objet_obj.stock_actuel += gain_total
        objet_obj.save(update_fields=["stock_actuel"])

    messages.success(
        request,
        f"🛒 Achat validé : +{gain_total:,} {nom_item_inv} (-{cout_total:,} {offre['monnaie']}).",
    )
    return redirect("gear:dashboard")
