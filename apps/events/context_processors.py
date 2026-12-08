from datetime import timedelta
from django.apps import apps
from django.utils import timezone
from .models import BoutiqueEvenement, EvenementBoutiqueModele


def evenements_actifs_context(request):
    """
    Injecte dans tous les templates les événements actifs ou imminents (< 48h)
    ainsi que la liste dynamique des simulateurs liés.
    """
    if not getattr(request, "user", None) or not request.user.is_authenticated:
        return {
            "event_roulette_actif": False,
            "event_mystic_actif": False,
            "event_officer_project_actif": False,
            "officer_project_type_actif": 1,
            "simulateurs_actifs": [],
        }

    maintenant = timezone.now()
    horizon_48h = maintenant + timedelta(days=2)
    types_ou_titres = ""
    simulateurs = []
    urls_vues = set()

    # 1. Résolution sécurisée du modèle ProgrammationEvenementAlliance
    ProgModel = None
    for app_label in ("events", "alliance", "accounts"):
        try:
            ProgModel = apps.get_model(app_label, "ProgrammationEvenementAlliance")
            break
        except LookupError:
            continue

    if ProgModel is not None:
        events_en_cours = ProgModel.objects.filter(
            date_debut__lte=horizon_48h,
            date_fin__gte=maintenant,
        )
        types_ou_titres = " ".join(
            f"{getattr(ev, 'type_event', '')} {getattr(ev, 'titre_personnalise', '') or ''}".lower()
            for ev in events_en_cours
        )
        for ev in events_en_cours:
            url_sim = getattr(ev, "url_outil", "") or ""
            if url_sim and url_sim not in urls_vues:
                urls_vues.add(url_sim)
                simulateurs.append(
                    {
                        "titre": getattr(ev, "titre_personnalise", "")
                        or getattr(ev, "type_event", "Simulateur"),
                        "url": url_sim,
                    }
                )

    # 2. Vérifie aussi les modèles/boutiques activés dans l'Admin
    modeles_actifs = " ".join(
        f"{m.slug} {m.nom_fr}".lower()
        for m in EvenementBoutiqueModele.objects.filter(actif=True)
    )
    boutiques_actives = " ".join(
        b.nom.lower() for b in BoutiqueEvenement.objects.filter(actif=True)
    )

    tout_actif = f"{types_ou_titres} {modeles_actifs} {boutiques_actives}"

    roulette_actif = any(
        mot in tout_actif for mot in ("roulette", "lucky wheel", "roue")
    )
    mystic_actif = any(mot in tout_actif for mot in ("mystic", "divination", "fortune"))
    officer_actif = any(mot in tout_actif for mot in ("officer", "officier", "project"))
    officer_type = 2 if maintenant.weekday() in (6, 0) else 1

    return {
        "event_roulette_actif": roulette_actif,
        "event_mystic_actif": mystic_actif,
        "event_officer_project_actif": officer_actif,
        "officer_project_type_actif": officer_type,
        "simulateurs_actifs": simulateurs,
    }
