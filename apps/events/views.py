from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from core.kvk_engine import JOURS_KVK_PREP, simuler_points_kvk_joueur

from core.event_engine import ROUTINE_QUOTIDIENNE_OFFICIELLE, calculer_etat_supercycle
from .models import Evenement, EvenementAlliance, ModeleEvenement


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
    # Événements d'alliance actifs (non terminés depuis plus de 6h)
    evenements_alliance = []
    for evt_a in EvenementAlliance.objects.filter(actif=True):
        fin_utc = evt_a.date_heure_utc + timedelta(days=evt_a.duree_jours, hours=6)
        if fin_utc < maintenant_utc:
            continue
        est_en_cours = evt_a.date_heure_utc <= maintenant_utc
        evenements_alliance.append({
            "obj": evt_a,
            "est_en_cours": est_en_cours,
            "iso_debut": evt_a.date_heure_utc.isoformat(),
            "categorie_label": evt_a.get_categorie_display(),
        })

    # Événements personnels en cours ou à venir du joueur
    mes_evenements = Evenement.objects.filter(joueur=request.user).order_by("date_debut", "nom")

    # Gabarits récurrents disponibles pour instanciation rapide
    modeles_dispos = ModeleEvenement.objects.filter(actif=True).order_by("prochaine_date_debut", "nom")

    est_officier = getattr(request.user, "role_alliance", "R1") in ("R4", "R5") or request.user.is_staff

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
            "est_officier": est_officier,
            "maintenant_utc": maintenant_utc,
        },
    )


@login_required
@require_POST
def instancier_modele_evenement(request, modele_id: int):
    """Instancie un gabarit d'événement récurrent pour le joueur connecté."""
    modele = get_object_or_404(ModeleEvenement, id=modele_id, actif=True)
    evt = modele.instancier_pour_joueur(request.user)
    messages.success(request, f"🎯 Événement « {evt.nom} » ajouté à votre suivi personnel !")
    return redirect("events:centre_evenements")

@login_required
def kvk_planner(request):
    """Planificateur de préparation KvK (Jours 1 à 5) & Salle de Guerre Castle Battle."""
    stocks = {}
    if request.method == "POST":
        for j in JOURS_KVK_PREP:
            for item in j["items_cibles"]:
                slug = item["slug"]
                stocks[slug] = max(0, int(request.POST.get(f"qte_{slug}") or 0))
    else:
        # Pré-remplit depuis l'inventaire du joueur si disponible
        if hasattr(request.user, "inventaire_items"):
            for inv in request.user.inventaire_items.all():
                cle = getattr(inv, "slug", "") or getattr(inv, "nom_item", "").lower().replace(" ", "_")
                stocks[cle] = int(getattr(inv, "quantite", 0))

    simulation = simuler_points_kvk_joueur(stocks)
    est_officier = getattr(request.user, "role_alliance", "R1") in ("R4", "R5") or request.user.is_staff

    return render(
        request,
        "events/kvk.html",
        {
            "simulation": simulation,
            "est_officier": est_officier,
        },
    )