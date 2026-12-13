from datetime import timedelta
from django.utils import timezone


def alertes_joueur(request):
    if not request.user.is_authenticated:
        return {"alerte_premiere_co": False, "alerte_maj_hebdo": False}

    user = request.user
    maintenant = timezone.now()

    # 1. Première connexion : si pseudo_jeu vide ou aucune MAJ initiale effectuée
    premiere_co = not bool(user.pseudo_jeu and user.pseudo_jeu.strip())

    # 2. Mise à jour hebdomadaire : si > 7 jours depuis derniere_maj_hebdo
    maj_hebdo = False
    if not premiere_co:
        if user.derniere_maj_hebdo is None or (maintenant - user.derniere_maj_hebdo) >= timedelta(days=7):
            maj_hebdo = True

    return {
        "alerte_premiere_co": premiere_co,
        "alerte_maj_hebdo": maj_hebdo,
    }
