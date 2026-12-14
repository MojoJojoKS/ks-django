from django.urls import path

from . import views

app_name = "events"

urlpatterns = [
    path("", views.dashboard_evenements, name="dashboard"),
    path("centre/", views.centre_evenements, name="centre_evenements"),
    path(
        "modele/<int:modele_id>/instancier/",
        views.instancier_modele_evenement,
        name="instancier_modele",
    ),
    # path("brawl/", views.brawl_calculator, name="brawl_calculator"),
    path("kvk/", views.kvk_planner, name="kvk_planner"),
    path("sog/", views.sog_planner, name="sog_planner"),
    # Boutiques & Événements JSON
    path(
        "<slug:slug>/sauvegarder/",
        views.sauvegarder_simulation_event,
        name="sauvegarder",
    ),
    path("<slug:slug>/crediter/", views.crediter_gains_inventaire, name="crediter"),
    # Mobilisation d'Alliance
    path("mobilisation/config/", views.configurer_mobilisation, name="mob_config"),
    path(
        "mobilisation/valider/", views.valider_mission_mobilisation, name="mob_valider"
    ),
    path(
        "mobilisation/reset/", views.reinitialiser_jour_mobilisation, name="mob_reset"
    ),
    # Synergie
    path("synergies/", views.matrice_synergies_events, name="synergies"),
    # Events
    path(
        "mystic-divination/",
        views.simulateur_mystic_divination,
        name="mystic_divination",
    ),
    path("roulette/", views.hero_roulette_planner, name="hero_roulette"),
    path("buccaneer/", views.buccaneer_bounty_planner, name="buccaneer_bounty"),
    path("waypost/", views.waypost_sojourner_planner, name="waypost_sojourner"),
    path("officer-project/", views.officer_project_planner, name="officer_project"),
    path("brawl/", views.alliance_brawl_planner, name="alliance_brawl"),
    path("mystic-trial/", views.mystic_trial_hub, name="mystic_trial"),
    path("governor-duel/", views.governor_duel, name="governor_duel"),
    path("treasure-raiders/", views.treasure_raiders_planner, name="treasure_raiders"),
]
