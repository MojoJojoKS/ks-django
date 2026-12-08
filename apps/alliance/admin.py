from django.contrib import admin
from .models import (
    EvenementAlliance,
    JoueurAlliance,
    ParticipationMembre,
    RelevePuissanceMembre,
)

admin.site.register(JoueurAlliance)
admin.site.register(RelevePuissanceMembre)
admin.site.register(EvenementAlliance)
admin.site.register(ParticipationMembre)
