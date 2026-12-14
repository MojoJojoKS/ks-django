from django.utils import timezone
from .models import MiseAJourKingTrack

def notification_maj_kingtrack(request):
    if not getattr(request, "user", None) or not request.user.is_authenticated:
        return {}
    maintenant = timezone.now()
    maj = (
        MiseAJourKingTrack.objects.filter(
            active=True,
            date_ouverture_planif__lte=maintenant,
        )
        .order_by("-date_deploiement")
        .first()
    )
    return {
        "maj_kingtrack": maj,
        "maj_kingtrack_a_venir": bool(maj and maj.date_deploiement > maintenant),
    }
