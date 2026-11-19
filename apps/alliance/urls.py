from django.urls import path
from . import views

app_name = "alliance"

urlpatterns = [
    path("", views.dashboard_alliance, name="dashboard"),
    path("commandement/", views.commandement_r4_r5, name="commandement_r4"),
    path("commandement/deployer/<int:modele_id>/", views.deployer_modele_alliance, name="deployer_modele"),
    path("commandement/nouveau-modele/", views.creer_modele_ponctuel_r4, name="creer_modele_r4"),
    path("evenements/creer/", views.creer_evenement_alliance, name="creer_evenement"),
    path("serveur/synchroniser/", views.synchroniser_serveur_mightpulse, name="synchroniser_serveur"),
    path("vikings/", views.coordination_vikings, name="coordination_vikings"),
    path("tri-alliance/", views.coordination_tri_alliance, name="coordination_tri_alliance"),
    path("swordland/", views.coordination_swordland, name="coordination_swordland"),
    path("castle-battle/", views.coordination_castle_battle, name="coordination_castle_battle"),
    #path("evenements/<int:event_id>/modifier/", views.modifier_evenement_alliance, name="modifier_evenement"),
    #path("evenements/<int:event_id>/supprimer/", views.supprimer_evenement_alliance, name="supprimer_evenement"),


]
