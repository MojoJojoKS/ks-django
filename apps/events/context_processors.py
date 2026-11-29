from django.apps import apps
from django.utils import timezone
from .models import BoutiqueEvenement, EvenementBoutiqueModele


def evenements_actifs_context(request):
    """
    Injecte dans tous les templates les booléens :
    - event_roulette_actif
    - event_mystic_actif
    """
    if not getattr(request, "user", None) or not request.user.is_authenticated:
        return {
            "event_roulette_actif": False,
            "event_mystic_actif": False,
        }

    maintenant = timezone.now()
    types_ou_titres = ""

    # Recherche dynamique du modèle ProgrammationEvenementAlliance (events ou alliance)
    ProgModel = None
    for app_label in ("events", "alliance", "accounts"):
        try:
            ProgModel = apps.get_model(app_label, "ProgrammationEvenementAlliance")
            break
        except LookupError:
            continue

    if ProgModel is not None:
        events_en_cours = ProgModel.objects.filter(
            date_debut__lte=maintenant,
            date_fin__gte=maintenant,
        )
        types_ou_titres = " ".join(
            f"{getattr(ev, 'type_event', '')} {getattr(ev, 'titre_personnalise', '') or ''}".lower()
            for ev in events_en_cours
        )

    # Vérifie également les modèles/boutiques activés dans l'Admin
    modeles_actifs = " ".join(
        f"{m.slug} {m.nom_fr}".lower()
        for m in EvenementBoutiqueModele.objects.filter(actif=True)
    )
    boutiques_actives = " ".join(
        b.nom.lower()
        for b in BoutiqueEvenement.objects.filter(actif=True)
    )

    tout_actif = f"{types_ou_titres} {modeles_actifs} {boutiques_actives}"

    roulette_actif = any(mot in tout_actif for mot in ("roulette", "lucky wheel", "roue"))
    mystic_actif = any(mot in tout_actif for mot in ("mystic", "divination", "fortune"))

    return {
        "event_roulette_actif": roulette_actif,
        "event_mystic_actif": mystic_actif,
    }
