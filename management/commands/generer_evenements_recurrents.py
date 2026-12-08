from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import MembreAlliance
from votre_app.models import ModeleEvenement


class Command(BaseCommand):
    help = "Instancie les événements récurrents arrivés à échéance pour tous les membres actifs."

    def handle(self, *args, **options):
        aujourd_hui = timezone.localdate()
        # On génère l'événement dès qu'il commence aujourd'hui (ou dans les 2 prochains jours pour l'anticipation)
        limite_anticipation = aujourd_hui + timedelta(days=2)

        modeles = ModeleEvenement.objects.filter(
            actif=True, prochaine_date_debut__lte=limite_anticipation
        )
        membres = MembreAlliance.objects.filter(is_active=True)

        for modele in modeles:
            for joueur in membres:
                modele.instancier_pour_joueur(joueur)

            # Si la date de début est atteinte ou dépassée, on programme déjà le cycle suivant (+28j)
            if modele.prochaine_date_debut <= aujourd_hui:
                modele.avancer_cycle()

            self.stdout.write(
                self.style.SUCCESS(
                    f"Événement '{modele.nom}' déployé pour {membres.count()} joueurs."
                )
            )
