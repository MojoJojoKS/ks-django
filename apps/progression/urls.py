from django.urls import path
from . import views

app_name = "progression"

urlpatterns = [
    path("", views.dashboard_progression, name="dashboard"),
    path(
        "sauvegarder-base/", views.sauvegarder_puissance_base, name="sauvegarder_base"
    ),
    path(
        "recherches/config/",
        views.sauvegarder_config_recherches,
        name="sauvegarder_tech",
    ),
    path("recherches/valider/", views.valider_etape_recherche, name="valider_tech"),
    path("heros/sauvegarder/", views.sauvegarder_heros, name="sauvegarder_heros"),
    path("heros/ajouter/", views.ajouter_hero_perso, name="ajouter_hero"),
    path(
        "compagnons/sauvegarder/",
        views.sauvegarder_ile_pets_experts,
        name="sauvegarder_compagnons",
    ),
    path(
        "synchroniser-piliers/",
        views.synchroniser_piliers_mightpulse,
        name="synchroniser_piliers",
    ),
    path(
        "importer-piliers-ocr/", views.importer_piliers_ocr, name="importer_piliers_ocr"
    ),
    path("piliers/", views.gerer_piliers, name="gerer_piliers"),
    path("piliers/<slug:pilier_slug>/", views.detail_pilier, name="detail_pilier"),
    path("masters/", views.masters_academy, name="masters_academy"),
    path("heros/", views.heros_academy, name="heros_academy"),
    path("troupes/", views.troupes_academy, name="troupes_academy"),
    path("pets/", views.pets_academy, name="pets_academy"),
    path("batiments/", views.batiments_academy, name="batiments_academy"),
    path("routine/", views.routine_quotidienne, name="routine_quotidienne"),
    path("routine/toggle/", views.toggle_tache_routine, name="toggle_tache_routine"),
    path("recherches/", views.recherches_academy, name="recherches_academy"),
    path("governor-duel/", views.governor_duel, name="governor_duel"),
]
