from django.contrib import admin
from .models import (
    EvenementAlliance,
    JoueurAlliance,
    ParticipationMembre,
    RelevePuissanceMembre,
    MiseAJourKingTrack,
)

admin.site.register(JoueurAlliance)
admin.site.register(RelevePuissanceMembre)
admin.site.register(EvenementAlliance)
admin.site.register(ParticipationMembre)

@admin.register(MiseAJourKingTrack)
class MiseAJourKingTrackAdmin(admin.ModelAdmin):
    list_display = ("titre", "version", "date_ouverture_planif", "date_deploiement", "active")
    list_filter = ("active",)
    search_fields = ("titre", "version", "resume", "nouveautes")
