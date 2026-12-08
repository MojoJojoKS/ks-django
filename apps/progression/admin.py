from django.contrib import admin
from .models import (
    BatimentJoueur,
    EtatIleJoueur,
    ExpertJoueur,
    HeroJoueur,
    OrientationRechercheJoueur,
    PetJoueur,
    TroupeJoueur,
)

admin.site.register(BatimentJoueur)
admin.site.register(TroupeJoueur)
admin.site.register(OrientationRechercheJoueur)
admin.site.register(HeroJoueur)
admin.site.register(EtatIleJoueur)
admin.site.register(PetJoueur)
admin.site.register(ExpertJoueur)
