from django.urls import path
from . import views

app_name = "gear"

urlpatterns = [
    path("hero/", views.hero_gear_academy, name="hero_gear"),
    path("governor/", views.gov_gear_academy, name="gov_gear"),
    path("charmes/", views.charmes_academy, name="charmes"),
    path(
        "gov-gear/sauvegarder/",
        views.sauvegarder_gov_gear_et_quotas,
        name="sauvegarder_gov",
    ),
    path("gov-gear/appliquer/", views.appliquer_etape_gov_gear, name="appliquer_gov"),
    path("charmes/sauvegarder/", views.sauvegarder_charmes, name="sauvegarder_charmes"),
    path("charmes/appliquer/", views.appliquer_etape_charme, name="appliquer_charme"),
    path(
        "hero-gear/sauvegarder/", views.sauvegarder_hero_gear, name="sauvegarder_hero"
    ),
    path(
        "hero-gear/appliquer/", views.appliquer_etape_hero_gear, name="appliquer_hero"
    ),
    path(
        "monnaies/save/",
        views.sauvegarder_monnaies_boutiques,
        name="sauvegarder_monnaies",
    ),
    path("boutiques/acheter/", views.acheter_offre_boutique, name="acheter_offre"),
]
