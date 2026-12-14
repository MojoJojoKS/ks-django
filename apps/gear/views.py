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


def _garantir_initialisation_gear(user):
    if not user.gov_gear.exists():
        pieces_gov = [
            ("Casque", "Infanterie"),
            ("Plastron", "Infanterie"),
            ("Anneau", "Cavalerie"),
            ("Amulette", "Cavalerie"),
            ("Gants", "Archers"),
            ("Bottes", "Archers"),
        ]
        PieceGovGear.objects.bulk_create(
            [PieceGovGear(joueur=user, piece=pc, classe=cl) for pc, cl in pieces_gov],
            ignore_conflicts=True,
        )

    if not user.charmes.exists():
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
                CharmeGovGear(joueur=user, piece=pc, classe=cl, slot_num=slot)
                for pc, cl in pieces_gov
                for slot in (1, 2, 3)
            ],
            ignore_conflicts=True,
        )

    if not user.hero_gear.exists():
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
                PieceHeroGear(joueur=user, classe=cl, piece=pc, stat_type=st)
                for cl, pc, st in sets_hero
            ],
            ignore_conflicts=True,
        )


def _contexte_commun_gear(user):
    from core.troop_engine import detecter_jours_avant_kvk_j4

    _garantir_initialisation_gear(user)
    inv, ratios = _get_stocks_et_ratios(user)
    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 1
    decalage_srv = int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0
    tc_obj = user.batiments.filter(nom__icontains="Centre-Ville").first()
    tc_niv = tc_obj.niveau_actuel if tc_obj else 30

    info_kvk = detecter_jours_avant_kvk_j4(age_serveur=age_srv, decalage_cycle=decalage_srv)
    jours_avant_kvk_j1 = max(0, info_kvk["jours"] - 3)

    soldes_monnaies = {
        "Jetons d'Arène": inv.get("Jetons d'Arène", 0),
        "Jetons d'Alliance": inv.get("Jetons d'Alliance", 0),
        "Badges Mystère": inv.get("Badges Mystère", 0),
        "Jetons Championnat / KvK": inv.get("Jetons Championnat / KvK", 0),
    }

    return {
        "inv": inv,
        "ratios": ratios,
        "age_srv": age_srv,
        "tc_niv": tc_niv,
        "jours_avant_kvk_j1": jours_avant_kvk_j1,
        "soldes_monnaies": soldes_monnaies,
    }


@login_required
def hero_gear_academy(request):
    ctx = _contexte_commun_gear(request.user)
    inv, ratios = ctx["inv"], ctx["ratios"]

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
        poids_stats={"Défense": 1.3, "Attaque": 1.3, "PV (Santé)": 1.2, "Létalité": 1.2},
        pas_xp=5,
        tc_niveau=ctx["tc_niv"],
        age_serveur=ctx["age_srv"],
    )

    besoins_futurs = synthetiser_besoins_futurs(
        roadmap_hero=roadmap_hero,
        roadmap_gov=[],
        roadmap_charmes=[],
        stocks_hero=stocks_hero,
        stocks_gov={"satin": 0, "threads": 0, "vision": 0},
        stocks_charmes={"guides": 0, "designs": 0, "secrets": 0},
        horizon_etapes=10,
    )
    priorites_boutiques = generer_priorites_boutiques(
        manques_dict=besoins_futurs["manque_a_farmer"],
        soldes_monnaies=ctx["soldes_monnaies"],
        tc_niveau=ctx["tc_niv"],
        age_serveur=ctx["age_srv"],
    )

    faisables = [r for r in roadmap_hero if r["faisable"]]
    pts_j4_mithril = sum(r.get("mithril_req", 0) * 40_000 for r in faisables)
    pts_j5_hammers = sum(r.get("hammers_req", 0) * 4_000 for r in faisables)

    from core.hero_engine import CATALOGUE_37_HEROS

    ordre_pieces_jeu = {"Casque": 1, "Gants": 2, "Plastron": 3, "Bottes": 4}
    meta_sets = [
        ("Infanterie", "🛡 Set Infanterie", "Tank & Ligne de front"),
        ("Archers", "🏹 Set Archers", "DPS & Létalité"),
        ("Cavalerie", "🐎 Set Cavalerie", "Percée & Mobilité"),
    ]

    heros_par_classe = {"Infanterie": [], "Archers": [], "Cavalerie": []}
    for h_cat in CATALOGUE_37_HEROS:
        cl_h = h_cat.get("classe", "")
        if cl_h in heros_par_classe:
            heros_par_classe[cl_h].append(h_cat["nom"])

    sets_hero_groupes = []
    for cl_nom, cl_titre, cl_role in meta_sets:
        pieces_du_set = [p for p in pieces_hero_data if p["classe"] == cl_nom]
        pieces_du_set.sort(key=lambda x: ordre_pieces_jeu.get(x["piece"], 9))
        porteur_set = next((p["hero_porteur"] for p in pieces_du_set if p["hero_porteur"]), "")
        sets_hero_groupes.append(
            {
                "classe": cl_nom,
                "titre": cl_titre,
                "role": cl_role,
                "porteur": porteur_set,
                "pieces": pieces_du_set,
                "heros_dispo": sorted(heros_par_classe.get(cl_nom, [])),
            }
        )


    return render(
        request,
        "gear/hero_gear.html",
        {
            **ctx,
            "pieces_hero_data": pieces_hero_data,
            "xp_reforge_dispo": xp_reforge_dispo,
            "imbuement_rouge_ouvert": (ctx["tc_niv"] >= 30 and ctx["age_srv"] >= 40),
            "hero_faisables": faisables,
            "hero_a_venir": [r for r in roadmap_hero if not r["faisable"]][:6],
            "besoins_futurs": besoins_futurs,
            "stocks": {
                **stocks_hero,
                "arene": inv.get("Jetons d'Arène", 0),
                "alliance": inv.get("Jetons d'Alliance", 0),
                "mystere": inv.get("Badges Mystère", 0),
                "kvk": inv.get("Jetons Championnat / KvK", 0),
            },
            "priorites_boutiques": priorites_boutiques,
            "pts_j4_mithril": pts_j4_mithril,
            "pts_j5_hammers": pts_j5_hammers,
            "sets_hero_groupes": sets_hero_groupes,
        },
    )


@login_required
def gov_gear_academy(request):
    ctx = _contexte_commun_gear(request.user)
    inv, ratios = ctx["inv"], ctx["ratios"]

    quotas_obj, _ = QuotaEchangeGovGear.objects.get_or_create(joueur=request.user)
    _verifier_reset_quotas(quotas_obj)

    ORDRE_GOV = {
        "Casque": 1,
        "Médaillon": 2,
        "Manteau": 3,
        "Pantalon": 4,
        "Anneau": 5,
        "Sceptre": 6,
    }
    gov_qs = sorted(request.user.gov_gear.all(), key=lambda x: ORDRE_GOV.get(x.piece, 9))

    stocks_gov = {
        "satin": inv.get("Satin (Matériau Équipement)", 0),
        "threads": inv.get("Fils Dorés (Gilded Threads)", 0),
        "vision": inv.get("Visions d'Artisan (Artisan's Vision)", 0),
    }
    roadmap_gov = simuler_roadmap_gov_gear(
        [
            {"piece": g.piece, "classe": g.classe, "palier_actuel": g.palier_actuel}
            for g in gov_qs
        ],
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

    besoins_futurs = synthetiser_besoins_futurs(
        roadmap_hero=[],
        roadmap_gov=roadmap_gov,
        roadmap_charmes=[],
        stocks_hero={"xp_gear": 0, "hammers": 0, "mythic_gear": 0, "mithril": 0},
        stocks_gov=stocks_gov,
        stocks_charmes={"guides": 0, "designs": 0, "secrets": 0},
        horizon_etapes=10,
    )
    priorites_boutiques = generer_priorites_boutiques(
        manques_dict=besoins_futurs["manque_a_farmer"],
        soldes_monnaies=ctx["soldes_monnaies"],
        tc_niveau=ctx["tc_niv"],
        age_serveur=ctx["age_srv"],
    )

    faisables = [r for r in roadmap_gov if r["faisable"]]
    pts_kvk_j5 = sum(r.get("pts_kvk", 0) for r in faisables)

    return render(
        request,
        "gear/gov_gear.html",
        {
            **ctx,
            "quotas": quotas_obj,
            "labels_paliers": LABELS_PALIERS,
            "gov_gear": gov_qs,
            "gov_faisables": faisables,
            "gov_a_venir": [r for r in roadmap_gov if not r["faisable"]][:6],
            "besoins_futurs": besoins_futurs,
            "stocks": {
                **stocks_gov,
                "arene": inv.get("Jetons d'Arène", 0),
                "alliance": inv.get("Jetons d'Alliance", 0),
                "mystere": inv.get("Badges Mystère", 0),
                "kvk": inv.get("Jetons Championnat / KvK", 0),
            },
            "priorites_boutiques": priorites_boutiques,
            "pts_kvk_j5": pts_kvk_j5,
        },
    )


@login_required
def charmes_academy(request):
    ctx = _contexte_commun_gear(request.user)
    inv, ratios = ctx["inv"], ctx["ratios"]

    ORDRE_GOV = {
        "Casque": 1,
        "Médaillon": 2,
        "Manteau": 3,
        "Pantalon": 4,
        "Anneau": 5,
        "Sceptre": 6,
    }
    charmes_qs = sorted(
        request.user.charmes.all(),
        key=lambda c: (ORDRE_GOV.get(c.piece, 9), c.slot_num),
    )
    charmes_par_piece = {}
    for c in charmes_qs:
        charmes_par_piece.setdefault((c.piece, c.classe), []).append(c)

    stocks_charmes = {
        "guides": inv.get("Charm Guide (Guide de Charme)", 0),
        "designs": inv.get("Charm Design (Plan de Charme)", 0),
        "secrets": inv.get("Charm Secret (Joyau de Charme)", 0),
    }
    roadmap_charmes = simuler_roadmap_charmes(
        [
            {
                "piece": c.piece,
                "classe": c.classe,
                "slot_num": c.slot_num,
                "niveau": c.niveau,
            }
            for c in charmes_qs
        ],
        stocks_charmes,
        ratios,
    )

    besoins_futurs = synthetiser_besoins_futurs(
        roadmap_hero=[],
        roadmap_gov=[],
        roadmap_charmes=roadmap_charmes,
        stocks_hero={"xp_gear": 0, "hammers": 0, "mythic_gear": 0, "mithril": 0},
        stocks_gov={"satin": 0, "threads": 0, "vision": 0},
        stocks_charmes=stocks_charmes,
        horizon_etapes=10,
    )
    priorites_boutiques = generer_priorites_boutiques(
        manques_dict=besoins_futurs["manque_a_farmer"],
        soldes_monnaies=ctx["soldes_monnaies"],
        tc_niveau=ctx["tc_niv"],
        age_serveur=ctx["age_srv"],
    )

    faisables = [r for r in roadmap_charmes if r["faisable"]]
    pts_kvk_j1 = sum(r.get("pts_kvk", 0) for r in faisables)

    return render(
        request,
        "gear/charmes.html",
        {
            **ctx,
            "charmes_par_piece": charmes_par_piece,
            "charmes_faisables": faisables,
            "charmes_a_venir": [r for r in roadmap_charmes if not r["faisable"]][:6],
            "besoins_futurs": besoins_futurs,
            "stocks": {
                **stocks_charmes,
                "arene": inv.get("Jetons d'Arène", 0),
                "alliance": inv.get("Jetons d'Alliance", 0),
                "mystere": inv.get("Badges Mystère", 0),
                "kvk": inv.get("Jetons Championnat / KvK", 0),
            },
            "priorites_boutiques": priorites_boutiques,
            "pts_kvk_j1": pts_kvk_j1,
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
    return redirect(request.META.get("HTTP_REFERER") or "gear:hero_gear")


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
    return redirect("gear:gov_gear")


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
    return redirect("gear:gov_gear")


@login_required
@require_POST
def sauvegarder_charmes(request):
    for c in request.user.charmes.all():
        val = request.POST.get(f"charme_niv_{c.id}")
        if val is not None:
            c.niveau = max(0, min(16, int(val or 0)))
            c.save(update_fields=["niveau"])
    messages.success(request, "✅ Niveaux des 18 charmes enregistrés.")
    return redirect("gear:charmes")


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
    return redirect("gear:charmes")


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
    return redirect("gear:hero_gear")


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
    return redirect("gear:hero_gear")


@login_required
@require_POST
def acheter_offre_boutique(request):
    item_nom = request.POST.get("item_nom", "").strip()
    quantite_achat = max(1, int(request.POST.get("quantite") or 1))

    offre = next((o for o in CATALOGUE_BOUTIQUES if o["item"] == item_nom), None)
    if not offre:
        messages.error(request, "Offre de boutique introuvable.")
        return redirect(request.META.get("HTTP_REFERER") or "gear:hero_gear")

    cle_def = offre["cle_deficit"]
    cible_inv = MAPPING_ACHAT_INVENTAIRE.get(cle_def)
    if not cible_inv:
        messages.error(
            request, "Correspondance d'inventaire non configurée pour cet article."
        )
        return redirect(request.META.get("HTTP_REFERER") or "gear:hero_gear")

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
            return redirect(request.META.get("HTTP_REFERER") or "gear:hero_gear")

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
    return redirect(request.META.get("HTTP_REFERER") or "gear:hero_gear")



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
    return redirect(request.META.get("HTTP_REFERER") or "gear:hero_gear")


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
    return redirect("gear:gov_gear")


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
    return redirect("gear:gov_gear")


@login_required
@require_POST
def sauvegarder_charmes(request):
    for c in request.user.charmes.all():
        val = request.POST.get(f"charme_niv_{c.id}")
        if val is not None:
            c.niveau = max(0, min(16, int(val or 0)))
            c.save(update_fields=["niveau"])
    messages.success(request, "✅ Niveaux des 18 charmes enregistrés.")
    return redirect("gear:charmes")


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
    return redirect("gear:charmes")


@login_required
@require_POST
def sauvegarder_hero_gear(request):
    for hg in request.user.hero_gear.all():
        rar = request.POST.get(f"hg_rar_{hg.id}")
        niv = request.POST.get(f"hg_niv_{hg.id}")
        fg = request.POST.get(f"hg_fg_{hg.id}")
        port_set = request.POST.get(f"set_porteur_{hg.classe}")
        if rar in ("Épique", "Mythique", "Rouge"):
            hg.rarete = rar
        if niv is not None:
            hg.niveau_amelioration = max(0, min(200, int(niv or 0)))
        if fg is not None:
            hg.niveau_forge = max(0, min(20, int(fg or 0)))
        if port_set is not None:
            hg.hero_porteur = port_set.strip()
        hg.save()
    messages.success(request, "✅ Sets d'Équipement Héros enregistrés.")
    return redirect("gear:hero_gear")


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
    return redirect("gear:hero_gear")


@login_required
@require_POST
def acheter_offre_boutique(request):
    item_nom = request.POST.get("item_nom", "").strip()
    quantite_achat = max(1, int(request.POST.get("quantite") or 1))

    offre = next((o for o in CATALOGUE_BOUTIQUES if o["item"] == item_nom), None)
    if not offre:
        messages.error(request, "Offre de boutique introuvable.")
        return redirect(request.META.get("HTTP_REFERER") or "gear:hero_gear")

    cle_def = offre["cle_deficit"]
    cible_inv = MAPPING_ACHAT_INVENTAIRE.get(cle_def)
    if not cible_inv:
        messages.error(
            request, "Correspondance d'inventaire non configurée pour cet article."
        )
        return redirect(request.META.get("HTTP_REFERER") or "gear:hero_gear")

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
            return redirect(request.META.get("HTTP_REFERER") or "gear:dashboard")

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
    return redirect(request.META.get("HTTP_REFERER") or "gear:dashboard")
