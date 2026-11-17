from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import InventaireItem
from core.gear_engine import (
    LABELS_PALIERS,
    simuler_roadmap_charmes,
    simuler_roadmap_gov_gear,
    simuler_roadmap_hero_gear,
)
from .models import CharmeGovGear, PieceGovGear, PieceHeroGear, QuotaEchangeGovGear


def _get_stocks_et_ratios(user):
    inv = {it.item: it.stock_actuel for it in user.inventaire_items.all()}
    ratios = {
        "Infanterie": user.ratio_infanterie,
        "Cavalerie": user.ratio_cavalerie,
        "Archers": user.ratio_archers,
    }
    return inv, ratios


def _verifier_reset_quotas(quotas_obj):
    from core.db import lundi_de_la_semaine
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
    quotas_obj, _ = QuotaEchangeGovGear.objects.get_or_create(joueur=request.user)
    _verifier_reset_quotas(quotas_obj)

    inv, ratios = _get_stocks_et_ratios(request.user)

    # 1. Gov Gear
    gov_qs = request.user.gov_gear.all()
    roadmap_gov = simuler_roadmap_gov_gear(
        list(gov_qs.values("piece", "classe", "palier_actuel")),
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

    # 2. 18 Charmes (groupés par pièce)
    charmes_qs = request.user.charmes.all()
    charmes_par_piece = {}
    for c in charmes_qs:
        charmes_par_piece.setdefault((c.piece, c.classe), []).append(c)

    roadmap_charmes = simuler_roadmap_charmes(
        list(charmes_qs.values("piece", "classe", "slot_num", "niveau")),
        {
            "guides": inv.get("Charm Guide (Guide de Charme)", 0),
            "designs": inv.get("Charm Design (Plan de Charme)", 0),
            "secrets": inv.get("Charm Secret (Joyau de Charme)", 0),
        },
        ratios,
    )

    # 3. Hero Gear (3 sets)
    hero_gear_qs = request.user.hero_gear.all()
    roadmap_hero = simuler_roadmap_hero_gear(
        list(hero_gear_qs.values()),
        {
            "xp_gear": inv.get("EXP d'Équipement Héros (Points)", 0),
            "hammers": inv.get("Forgehammer (Marteau de Forge)", 0),
            "mythic_gear": inv.get("Coffres Équipement Mythique Héros", 0),
            "mithril": inv.get("Mithril (Ascension Red Gear)", 0),
        },
        ratios,
        {"Défense": 1.3, "Attaque": 1.3, "PV (Santé)": 1.2, "Létalité": 1.2},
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
            "gov_faisables": [r for r in roadmap_gov if r["faisable"]],
            "gov_a_venir": [r for r in roadmap_gov if not r["faisable"]][:6],
            "charmes_faisables": [r for r in roadmap_charmes if r["faisable"]],
            "charmes_a_venir": [r for r in roadmap_charmes if not r["faisable"]][:6],
            "hero_faisables": [r for r in roadmap_hero if r["faisable"]],
            "hero_a_venir": [r for r in roadmap_hero if not r["faisable"]][:6],
            "stocks": {
                "satin": inv.get("Satin (Matériau Équipement)", 0),
                "threads": inv.get("Fils Dorés (Gilded Threads)", 0),
                "vision": inv.get("Visions d'Artisan (Artisan's Vision)", 0),
                "guides": inv.get("Charm Guide (Guide de Charme)", 0),
                "designs": inv.get("Charm Design (Plan de Charme)", 0),
                "secrets": inv.get("Charm Secret (Joyau de Charme)", 0),
                "xp_gear": inv.get("EXP d'Équipement Héros (Points)", 0),
                "hammers": inv.get("Forgehammer (Marteau de Forge)", 0),
                "mythic_gear": inv.get("Coffres Équipement Mythique Héros", 0),
                "mithril": inv.get("Mithril (Ascension Red Gear)", 0),
            },
        },
    )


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

    messages.success(request, "✅ Équipement Gouverneur et quotas hebdomadaires enregistrés.")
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
        prem = faisables
        PieceGovGear.objects.filter(joueur=request.user, piece=prem["piece"]).update(palier_actuel=prem["vers_label"])

        st_ap = prem["stock_apres"]
        InventaireItem.objects.filter(joueur=request.user, item="Satin (Matériau Équipement)").update(stock_actuel=st_ap["satin"])
        InventaireItem.objects.filter(joueur=request.user, item="Fils Dorés (Gilded Threads)").update(stock_actuel=st_ap["threads"])
        InventaireItem.objects.filter(joueur=request.user, item="Visions d'Artisan (Artisan's Vision)").update(stock_actuel=st_ap["vision"])

        q_ap = prem["quotas_apres"]
        for champ in ["q100_sat_vis", "q100_fil_vis", "q100_sat_fil", "q50_sat_vis", "q50_fil_vis", "q50_sat_fil"]:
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
        prem = faisables
        CharmeGovGear.objects.filter(joueur=request.user, piece=prem["piece"], slot_num=prem["slot_num"]).update(niveau=prem["vers_lvl"])
        InventaireItem.objects.filter(joueur=request.user, item="Charm Guide (Guide de Charme)").update(
            stock_actuel=max(0, inv.get("Charm Guide (Guide de Charme)", 0) - prem["guides"])
        )
        InventaireItem.objects.filter(joueur=request.user, item="Charm Design (Plan de Charme)").update(
            stock_actuel=max(0, inv.get("Charm Design (Plan de Charme)", 0) - prem["designs"])
        )
        InventaireItem.objects.filter(joueur=request.user, item="Charm Secret (Joyau de Charme)").update(
            stock_actuel=max(0, inv.get("Charm Secret (Joyau de Charme)", 0) - prem["secrets"])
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
    )
    faisables = [r for r in roadmap if r["faisable"]]
    if faisables:
        prem = faisables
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
            stock_actuel=max(0, inv.get("EXP d'Équipement Héros (Points)", 0) - prem["xp_req"])
        )
        InventaireItem.objects.filter(
            joueur=request.user,
            item="Forgehammer (Marteau de Forge)",
        ).update(
            stock_actuel=max(0, inv.get("Forgehammer (Marteau de Forge)", 0) - prem["hammers_req"])
        )
        InventaireItem.objects.filter(
            joueur=request.user,
            item="Coffres Équipement Mythique Héros",
        ).update(
            stock_actuel=max(0, inv.get("Coffres Équipement Mythique Héros", 0) - prem["mythic_req"])
        )
        InventaireItem.objects.filter(
            joueur=request.user,
            item="Mithril (Ascension Red Gear)",
        ).update(
            stock_actuel=max(0, inv.get("Mithril (Ascension Red Gear)", 0) - prem["mithril_req"])
        )
        messages.success(request, f"🔨 Équipement Héros amélioré : {prem['action']}")
    return redirect("gear:dashboard")
