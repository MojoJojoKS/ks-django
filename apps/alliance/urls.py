from django.urls import path
from . import views

app_name = "alliance"

urlpatterns = [
    path("", views.dashboard_alliance, name="dashboard"),
    path("nouveautes/", views.liste_mises_a_jour, name="mises_a_jour"),
    path("nouveautes/<int:maj_id>/lue/", views.marquer_maj_lue, name="marquer_maj_lue"),
    path("commandement/", views.commandement_r4_r5, name="commandement_r4"),
    path(
        "commandement/deployer/<int:modele_id>/",
        views.deployer_modele_alliance,
        name="deployer_modele",
    ),
    path(
        "commandement/nouveau-modele/",
        views.creer_modele_ponctuel_r4,
        name="creer_modele_r4",
    ),
    path("evenements/creer/", views.creer_evenement_alliance, name="creer_evenement"),
    path(
        "evenements/<int:event_id>/modifier/",
        views.modifier_evenement_alliance,
        name="modifier_evenement",
    ),
    path(
        "evenements/<int:event_id>/supprimer/",
        views.supprimer_evenement_alliance,
        name="supprimer_evenement",
    ),
    path(
        "evenements/<int:event_id>/participations/",
        views.sauvegarder_participations,
        name="sauvegarder_participations",
    ),
    path(
        "serveur/synchroniser/",
        views.synchroniser_serveur_mightpulse,
        name="synchroniser_serveur",
    ),
    # Roster, CSV, Relevés de puissance & Accès membres
    path("roster/", views.roster_alliance, name="roster"),
    path("roster/releve/", views.capturer_releve_puissance, name="capturer_releve"),
    path(
        "roster/ajouter/",
        views.ajouter_membre_roster_sans_compte,
        name="ajouter_roster",
    ),
    path(
        "roster/<int:joueur_id>/activer/",
        views.activer_acces_joueur_roster,
        name="activer_acces",
    ),
    path(
        "roster/<int:joueur_id>/reset-mdp/",
        views.reinitialiser_mdp_joueur,
        name="reinit_mdp",
    ),
    path(
        "roster/medaille/attribuer/",
        views.attribuer_medaille_joueur,
        name="attribuer_medaille",
    ),
    path("sanctuaires/", views.gestion_sanctuaires, name="gestion_sanctuaires"),
    path("bear-trap/", views.bear_trap_hub, name="bear_trap"),
    path("bear-trap/planner/", views.bear_trap_planner, name="bear_trap_planner"),
    path(
        "bear-trap/preview/<str:img_token>/",
        views.bear_ocr_preview_image,
        name="bear_ocr_preview",
    ),
    # Outils tactiques R4/R5
    path("vikings/", views.coordination_vikings, name="coordination_vikings"),
    path(
        "tri-alliance/",
        views.coordination_tri_alliance,
        name="coordination_tri_alliance",
    ),
    path("swordland/", views.coordination_swordland, name="coordination_swordland"),
    path(
        "castle-battle/",
        views.coordination_castle_battle,
        name="coordination_castle_battle",
    ),
]
