from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path

urlpatterns = [
    path(
        "sw.js", lambda request: HttpResponse("", content_type="application/javascript")
    ),
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("events/", include("apps.events.urls")),
    path("gear/", include("apps.gear.urls")),
    path("alliance/", include("apps.alliance.urls")),
    path(
        "progression/",
        include(
            ("apps.progression.urls", "progression"), namespace="progression_prefix"
        ),
    ),
    path("", include("apps.progression.urls")),
]
