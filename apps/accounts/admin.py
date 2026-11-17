from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import InventaireItem, MembreAlliance, ReferentielItem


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
        ("Profil KingShot", {"fields": ("pseudo_jeu", "role_alliance", "tag_alliance", "serveur_id", "niveau_tc")}),
        ("Ratio Armée (%)", {"fields": ("ratio_infanterie", "ratio_cavalerie", "ratio_archers")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser")}),
    )
    add_fieldsets = (
        ("Nouveau Membre", {"classes": ("wide",), "fields": ("game_id", "pseudo_jeu", "role_alliance", "niveau_tc", "password")}),
    )


admin.site.register(ReferentielItem)
admin.site.register(InventaireItem)