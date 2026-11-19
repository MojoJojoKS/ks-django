from django.urls import path
from . import views

app_name = "events"

urlpatterns = [
    path("", views.centre_evenements, name="index"),
    path("kvk/", views.kvk_planner, name="kvk_planner"),
]