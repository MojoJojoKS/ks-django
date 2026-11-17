from django.urls import path
from . import views

app_name = "alliance"

urlpatterns = [
    path("", views.dashboard_alliance, name="dashboard"),
    path("ajouter-roster/", views.ajouter_membre_roster_sans_compte, name="ajouter_roster"),
    path("joueur/<int:joueur_id>/activer-acces/", views.activer_acces_joueur_roster, name="activer_acces"),
    path("joueur/<int:joueur_id>/reinit-mdp/", views.reinitialiser_mdp_joueur, name="reinit_mdp"), 
    path("capturer-releve/", views.capturer_releve_puissance, name="capturer_releve"),
    path("creer-evenement/", views.creer_evenement_alliance, name="creer_evenement"),
    path("evenement/<int:event_id>/sauvegarder/", views.sauvegarder_participations, name="sauvegarder_participations"),
]
