from django.urls import path
from . import views

app_name = "progression"

urlpatterns = [
    path("", views.dashboard_progression, name="dashboard"),
    path("sauvegarder-base/", views.sauvegarder_puissance_base, name="sauvegarder_base"),
    path("recherches/config/", views.sauvegarder_config_recherches, name="sauvegarder_tech"),
    path("recherches/valider/", views.valider_etape_recherche, name="valider_tech"),
    path("heros/sauvegarder/", views.sauvegarder_heros, name="sauvegarder_heros"),
    path("heros/ajouter/", views.ajouter_hero_perso, name="ajouter_hero"),
    path("compagnons/sauvegarder/", views.sauvegarder_ile_pets_experts, name="sauvegarder_compagnons"),
]