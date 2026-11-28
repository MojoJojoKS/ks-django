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
from core.mobilisation_engine import (
    INDEX_MISSIONS,
    MAPPING_DEDUCTION_INVENTAIRE,
    extraire_stocks_mobilisation,
    planifier_mobilisation,
)
from .models import (
    Evenement,
    EvenementAlliance,
    EvenementBoutiqueModele,
    ModeleEvenement,
    ProgressionEvenementJoueur,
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


@login_required
def kvk_planner(request):
    stocks = {}
    if request.method == "POST":
        for j in JOURS_KVK_PREP:
            for item in j["items_cibles"]:
                slug = item["slug"]
                stocks[slug] = max(0, int(request.POST.get(f"qte_{slug}") or 0))
    else:
        if hasattr(request.user, "inventaire_items"):
            for inv in request.user.inventaire_items.all():
                cle = getattr(inv, "slug", "") or getattr(inv, "item", "").lower().replace(" ", "_")
                stocks[cle] = int(getattr(inv, "stock_actuel", 0))

    simulation = simuler_points_kvk_joueur(stocks)
    return render(
        request,
        "events/kvk.html",
        {
            "simulation": simulation,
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
