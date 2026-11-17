from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.accounts.models import InventaireItem
from .models import (
    ArticleBoutiqueEvenement,
    Evenement,
    PalierProgressionContinue,
)

THEMES_JOURS = {
    1: ("Construction de la cité", "Développement"),
    2: ("Développement des héros", "Héros"),
    3: ("Compétences de base", "Compétences"),
    4: ("Entraînement au combat", "Combat"),
    5: ("Compétences de base", "Compétences"),
    6: ("Entraînement au combat", "Combat"),
    7: ("Développement des héros", "Héros"),
}

JOURS_FR = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
MOIS_FR = ["", "Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]


def _format_fr(valeur):
    return f"{int(valeur):,}".replace(",", " ")


def _ressources_par_theme(inv, jour_num):
    if jour_num in (1, 5):
        return [
            {
                "short_name": "TG",
                "name": "Truegold (Or Pur)",
                "stock": _format_fr(inv.get("Truegold (Or Pur)", 0)),
                "advice": "2 000 pts par unité dépensée aujourd'hui.",
            },
            {
                "short_name": "AC",
                "name": "Accélérateurs Construction",
                "stock": f"{inv.get('Accélérateurs Construction (min)', 0) // 60} h",
                "advice": "30 pts par minute utilisée.",
            },
            {
                "short_name": "AU",
                "name": "Accélérateurs Universels",
                "stock": f"{inv.get('Accélérateurs Universels (min)', 0) // 60} h",
                "advice": "Complément idéal pour atteindre le palier 4.",
            },
            {
                "short_name": "CH",
                "name": "Plans de Charme (Design)",
                "stock": _format_fr(inv.get("Charm Design (Plan de Charme)", 0)),
                "advice": "70 pts par point de score Charme gagné.",
            },
        ]
    if jour_num in (2, 7):
        return [
            {
                "short_name": "EO",
                "name": "Éclats Héros Mythique (Or)",
                "stock": _format_fr(inv.get("Éclats Héros Mythique (Or)", 0)),
                "advice": "3 040 pts par éclat mythique utilisé.",
            },
            {
                "short_name": "MF",
                "name": "Marteaux de Forge",
                "stock": _format_fr(inv.get("Forgehammer (Marteau de Forge)", 0)),
                "advice": "4 000 pts par marteau (Jour 2 uniquement).",
            },
            {
                "short_name": "MI",
                "name": "Mithril",
                "stock": _format_fr(inv.get("Mithril (Ascension Red Gear)", 0)),
                "advice": "40 000 pts par Mithril dépensé.",
            },
            {
                "short_name": "GM",
                "name": "Gemmes (Roulette Héros)",
                "stock": _format_fr(inv.get("Gemmes (Hero Roulette - 1500/tirage)", 0)),
                "advice": "8 000 pts par tirage sur la Roulette.",
            },
        ]
    if jour_num == 3:
        return [
            {
                "short_name": "PF",
                "name": "Nourriture de Familier",
                "stock": _format_fr(inv.get("Nourriture de Familier (Pet Food)", 0)),
                "advice": "50 pts par point d'avancement Familier.",
            },
            {
                "short_name": "MA",
                "name": "Manuscrits d'Expert",
                "stock": _format_fr(inv.get("Manuscrits d'Expert (Manuscripts)", 0)),
                "advice": "60 pts par manuscrit utilisé.",
            },
            {
                "short_name": "EO",
                "name": "Éclats Héros Mythique (Or)",
                "stock": _format_fr(inv.get("Éclats Héros Mythique (Or)", 0)),
                "advice": "Synergie avec la Roulette des Héros.",
            },
            {
                "short_name": "CH",
                "name": "Guides de Charme",
                "stock": _format_fr(inv.get("Charm Guide (Guide de Charme)", 0)),
                "advice": "70 pts par point de score Charme.",
            },
        ]
    return [
        {
            "short_name": "AE",
            "name": "Accélérateurs Entraînement",
            "stock": f"{inv.get('Accélérateurs Entraînement (min)', 0) // 60} h",
            "advice": "À utiliser pour entraîner ou promouvoir vos troupes.",
        },
        {
            "short_name": "SA",
            "name": "Satin (Équipement Gouverneur)",
            "stock": _format_fr(inv.get("Satin (Matériau Équipement)", 0)),
            "advice": "36 pts par point d'équipement (Jour 6).",
        },
        {
            "short_name": "FD",
            "name": "Fils Dorés",
            "stock": _format_fr(inv.get("Fils Dorés (Gilded Threads)", 0)),
            "advice": "À combiner avec le Satin le Jour 6.",
        },
        {
            "short_name": "VA",
            "name": "Visions d'Artisan",
            "stock": _format_fr(inv.get("Visions d'Artisan (Artisan's Vision)", 0)),
            "advice": "Boost massif de score Gouverneur.",
        },
    ]


@login_required
def centre_evenements(request):
    joueur = request.user
    aujourd_hui = timezone.localdate()

    tous_evenements = Evenement.objects.filter(joueur=joueur).order_by("-date_debut", "nom")

    if not tous_evenements.exists():
        return render(
            request,
            "events.html",
            {
                "headquarters_level": joueur.niveau_tc.replace("TC ", "K"),
                "server_time": timezone.now().strftime("%H:%M UTC"),
                "current_event": None,
                "all_events": [],
            },
        )

    # Sélection de l'événement via ?event=<id> ou par défaut le plus récent en cours
    event_id = request.GET.get("event")
    if event_id and event_id.isdigit():
        evenement = tous_evenements.filter(id=int(event_id)).first() or tous_evenements.first()
    else:
        evenement = (
            tous_evenements.filter(date_debut__lte=aujourd_hui).first()
            or tous_evenements.first()
        )

    ecart_jours = (aujourd_hui - evenement.date_debut).days + 1
    jour_reel = max(1, min(evenement.duree_jours, ecart_jours))

    try:
        jour_affiche = int(request.GET.get("jour", jour_reel))
        jour_affiche = max(1, min(evenement.duree_jours, jour_affiche))
    except ValueError:
        jour_affiche = jour_reel

    # Gestion des actions POST (tâches, grille, paliers continus, boutique)
    if request.method == "POST":
        action = request.POST.get("action", "save_day")

        if action == "save_day":
            taches_validees = request.POST.getlist("taches_validees")
            milestones_valides = request.POST.getlist("milestones_valides")

            for tache in evenement.daily_drills.filter(jour_numero=jour_affiche):
                tache.valide = str(tache.id) in taches_validees
                tache.save(update_fields=["valide"])

            for ms in evenement.milestones.filter(type_objectif=f"Jour {jour_affiche}"):
                ms.valide = str(ms.id) in milestones_valides
                ms.save(update_fields=["valide"])

            pts_milestones = sum(m.recompense_jetons for m in evenement.milestones.filter(valide=True))
            pts_grille = 0
            if evenement.a_grille and hasattr(evenement, "grille"):
                pts_grille = sum(c.recompense_jetons for c in evenement.grille.cases.filter(valide=True))

            evenement.score_progression_actuel = pts_milestones + pts_grille
            evenement.save(update_fields=["score_progression_actuel"])
            messages.success(request, f"Progression du Jour {jour_affiche} enregistrée.")

        elif action == "save_grid" and evenement.a_grille and hasattr(evenement, "grille"):
            cases_validees = request.POST.getlist("cases_validees")
            for case in evenement.grille.cases.all():
                case.valide = str(case.id) in cases_validees
                case.save(update_fields=["valide"])

            pts_milestones = sum(m.recompense_jetons for m in evenement.milestones.filter(valide=True))
            pts_grille = sum(c.recompense_jetons for c in evenement.grille.cases.filter(valide=True))
            evenement.score_progression_actuel = pts_milestones + pts_grille
            evenement.save(update_fields=["score_progression_actuel"])
            messages.success(request, "Grille mise à jour.")

        elif action == "claim_palier":
            palier_id = request.POST.get("palier_id")
            palier = get_object_or_404(PalierProgressionContinue, id=palier_id, evenement=evenement)
            if evenement.score_progression_actuel >= palier.seuil_jetons and not palier.reclame:
                palier.reclame = True
                palier.save(update_fields=["reclame"])
                messages.success(request, f"Palier débloqué réclamé : {palier.recompense}")

        elif action == "update_shop_balance":
            try:
                nouveau_solde = max(0, int(request.POST.get("solde_monnaie", 0)))
                evenement.solde_monnaie_boutique = nouveau_solde
                evenement.save(update_fields=["solde_monnaie_boutique"])
                messages.success(request, "Solde de la boutique mis à jour.")
            except ValueError:
                pass

        elif action == "buy_item":
            article_id = request.POST.get("article_id")
            article = get_object_or_404(ArticleBoutiqueEvenement, id=article_id, evenement=evenement)

            if article.restant_achetable > 0 and evenement.solde_monnaie_boutique >= article.cout_monnaie:
                evenement.solde_monnaie_boutique -= article.cout_monnaie
                evenement.save(update_fields=["solde_monnaie_boutique"])
                article.deja_achete += 1
                article.save(update_fields=["deja_achete"])

                if article.ressource_liee:
                    inv_item = InventaireItem.objects.filter(
                        joueur=joueur,
                        item=article.ressource_liee,
                    ).first()
                    if inv_item:
                        inv_item.stock_actuel += article.quantite_par_achat
                        inv_item.save(update_fields=["stock_actuel"])
                    messages.success(
                        request,
                        f"Achat enregistré : {article.nom_article} (ajouté à votre inventaire).",
                    )
                else:
                    messages.success(request, f"Achat enregistré : {article.nom_article}.")
            else:
                messages.error(request, "Solde insuffisant ou limite d'achat atteinte.")

            return redirect(f"{request.path}?event={evenement.id}&jour={jour_affiche}")

    upcoming_days = []
    for offset in range(4):
        j_num = jour_affiche + offset
        if j_num > evenement.duree_jours:
            break
        date_j = evenement.date_debut + timedelta(days=j_num - 1)
        theme_titre, theme_cat = THEMES_JOURS.get(j_num, ("Événement", "Général"))
        upcoming_days.append(
            {
                "jour_numero": j_num,
                "weekday": JOURS_FR[date_j.weekday()],
                "day": f"{date_j.day:02d}",
                "month": MOIS_FR[date_j.month],
                "category": theme_cat,
                "title": f"Jour {j_num} · {theme_titre}",
                "description": f"Tâches et paliers du Jour {j_num}.",
                "start_time": "00:00 UTC",
                "bonus": "4 paliers",
                "is_today": (j_num == jour_affiche),
            }
        )

    taches_jour = evenement.daily_drills.filter(jour_numero=jour_affiche)
    milestones_jour = evenement.milestones.filter(type_objectif=f"Jour {jour_affiche}").order_by("ordre")

    grille_cases = []
    grille_colonnes = 5
    if evenement.a_grille and hasattr(evenement, "grille"):
        grille_colonnes = evenement.grille.taille_colonnes
        grille_cases = evenement.grille.cases.order_by("ligne", "colonne")

    paliers_continus = evenement.paliers_progression.order_by("seuil_jetons") if evenement.a_progression_continue else []
    articles_boutique = evenement.articles_boutique.all() if evenement.a_boutique else []
    inv = {it.item: it.stock_actuel for it in joueur.inventaire_items.all()}
    priority_resources = _ressources_par_theme(inv, jour_affiche)
    theme_actuel, _ = THEMES_JOURS.get(jour_affiche, ("", ""))

    context = {
        "headquarters_level": joueur.niveau_tc.replace("TC ", "K"),
        "server_time": timezone.now().strftime("%H:%M UTC"),
        "all_events": tous_evenements,
        "current_event": evenement,
        "jour_affiche": jour_affiche,
        "theme_actuel": theme_actuel,
        "upcoming_days": upcoming_days,
        "taches_jour": taches_jour,
        "milestones_jour": milestones_jour,
        "grille_cases": grille_cases,
        "grille_colonnes": grille_colonnes,
        "paliers_continus": paliers_continus,
        "articles_boutique": articles_boutique,
        "priority_resources": priority_resources,
    }
    return render(request, "events.html", context)
