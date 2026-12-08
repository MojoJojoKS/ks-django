from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import InventaireItem, MembreAlliance, ReferentielItem
from apps.alliance.models import ConfigurationServeur


class CreationMembreForm(forms.ModelForm):
    password = forms.CharField(label="Mot de passe attribué", widget=forms.TextInput)

    class Meta:
        model = MembreAlliance
        fields = ("game_id", "pseudo_jeu", "role_alliance", "niveau_tc", "password")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user


@admin.register(MembreAlliance)
class MembreAllianceAdmin(UserAdmin):
    add_form = CreationMembreForm
    model = MembreAlliance
    list_display = ("game_id", "pseudo_jeu", "role_alliance", "niveau_tc", "is_active")
    list_filter = ("role_alliance", "is_active")
    search_fields = ("game_id", "pseudo_jeu")
    ordering = ("role_alliance", "pseudo_jeu")
    fieldsets = (
        ("Identifiants", {"fields": ("game_id", "password")}),
        (
            "Profil KingShot",
            {
                "fields": (
                    "pseudo_jeu",
                    "role_alliance",
                    "tag_alliance",
                    "serveur_id",
                    "niveau_tc",
                )
            },
        ),
        (
            "Ratio Armée (%)",
            {"fields": ("ratio_infanterie", "ratio_cavalerie", "ratio_archers")},
        ),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser")}),
    )
    add_fieldsets = (
        (
            "Nouveau Membre",
            {
                "classes": ("wide",),
                "fields": (
                    "game_id",
                    "pseudo_jeu",
                    "role_alliance",
                    "niveau_tc",
                    "password",
                ),
            },
        ),
    )


@admin.register(ConfigurationServeur)
class ConfigurationServeurAdmin(admin.ModelAdmin):
    list_display = (
        "kingdom_id",
        "alliance_tag",
        "est_cle_mighty",
        "age_serveur_jours",
        "derniere_synchro_utc",
    )

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser and not ConfigurationServeur.objects.exists()


admin.site.register(ReferentielItem)
admin.site.register(InventaireItem)
