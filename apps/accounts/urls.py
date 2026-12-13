from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("", views.mon_inventaire, name="inventaire"),
    path("inventaire/", views.mon_inventaire, name="inventaire_alias"),
    path("profil/", views.mon_profil_exploits, name="profil"),
    path("sauvegarder/", views.sauvegarder_inventaire_et_profil, name="sauvegarder"),
    path("officier/", views.vue_officier_alliance, name="officier"),
    path("officier/creer-membre/", views.creer_membre_rapide, name="creer_membre"),
    path("wizard/<str:mode>/", views.wizard_suivi, name="wizard_suivi_debut"),
    path("wizard/<str:mode>/<slug:etape>/", views.wizard_suivi, name="wizard_suivi"),
    path("onboarding/", views.wizard_suivi, {"mode": "onboarding"}, name="onboarding"),
    path("maj-hebdo/", views.wizard_suivi, {"mode": "maj-hebdo"}, name="maj_hebdo"),
    path(
        "inventaire/save/",
        views.sauvegarder_inventaire_et_profil,
        name="sauvegarder_inventaire",
    ),
]
