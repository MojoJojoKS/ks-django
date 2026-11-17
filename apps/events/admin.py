from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from .models import (
    Evenement,
    MilestoneEvenement,
    ModeleEvenement,
    ModeleMilestone,
    ModelePalierProgression,
    ModeleTacheDailyDrill,
    PalierProgressionContinue,
    TacheDailyDrill,
)

MembreAlliance = get_user_model()



# ==============================================================================
# 1. INLINES POUR LES GABARITS (MODÈLES RÉCURRENTS)
# ==============================================================================

class ModeleTacheDailyDrillInline(admin.TabularInline):
    model = ModeleTacheDailyDrill
    extra = 1
    fields = ("jour_numero", "libelle", "type_objectif", "valeur_num", "recompense_jetons")
    ordering = ("jour_numero", "id")
    verbose_name = "Tâche quotidienne (gabarit)"
    verbose_name_plural = "Tâches quotidiennes par jour (Jours 1 à 7)"


class ModeleMilestoneInline(admin.TabularInline):
    model = ModeleMilestone
    extra = 1
    fields = ("ordre", "type_objectif", "valeur_num", "libelle", "recompense_jetons")
    ordering = ("ordre",)
    verbose_name = "Palier quotidien (gabarit)"
    verbose_name_plural = "Paliers de points quotidiens (Milestones)"


class ModelePalierProgressionInline(admin.TabularInline):
    model = ModelePalierProgression
    extra = 1
    fields = ("seuil_jetons", "recompense")
    ordering = ("seuil_jetons",)
    verbose_name = "Palier de progression continue (gabarit)"
    verbose_name_plural = "Paliers de progression continue (ex: Médailles de Défi)"


@admin.register(ModeleEvenement)
class ModeleEvenementAdmin(admin.ModelAdmin):
    list_display = (
        "nom",
        "duree_jours",
        "recurrence_jours",
        "prochaine_date_debut",
        "actif",
        "nb_taches",
        "nb_paliers",
    )
    list_filter = ("actif", "recurrence_jours", "a_daily_drill", "a_milestones", "a_boutique")
    search_fields = ("nom", "description")
    list_editable = ("prochaine_date_debut", "actif")
    actions = ["deployer_pour_tous_les_membres"]

    fieldsets = (
        ("Informations générales", {
            "fields": ("nom", "description", "actif")
        }),
        ("Planification & Récurrence", {
            "fields": ("duree_jours", "recurrence_jours", "prochaine_date_debut"),
            "description": "Définissez l'intervalle en jours (ex: 28 pour Strongest Governor)."
        }),
        ("Mécaniques actives de l'événement", {
            "fields": (
                ("a_daily_drill", "a_milestones"),
                ("a_progression_continue", "nom_jeton_progression"),
                ("a_boutique", "nom_monnaie_boutique"),
                "a_grille",
            )
        }),
    )

    inlines = [
        ModeleTacheDailyDrillInline,
        ModeleMilestoneInline,
        ModelePalierProgressionInline,
    ]

    @admin.display(description="Tâches")
    def nb_taches(self, obj):
        return obj.modeles_daily_drills.count()

    @admin.display(description="Paliers")
    def nb_paliers(self, obj):
        return obj.modeles_milestones.count() + obj.modeles_paliers.count()

    @admin.action(description="Déployer maintenant pour tous les membres actifs")
    def deployer_pour_tous_les_membres(self, request, queryset):
        membres = MembreAlliance.objects.filter(is_active=True)
        total_crees = 0

        for modele in queryset:
            for joueur in membres:
                modele.instancier_pour_joueur(joueur)
                total_crees += 1

        self.message_user(
            request,
            f"{queryset.count()} modèle(s) déployé(s) pour {membres.count()} membre(s) actif(s).",
            messages.SUCCESS,
        )


# ==============================================================================
# 2. ADMINISTRATION DES INSTANCES JOUEURS (SUIVI INDIVIDUEL)
# ==============================================================================

class TacheDailyDrillInline(admin.TabularInline):
    model = TacheDailyDrill
    extra = 0
    fields = ("jour_numero", "libelle", "valeur_num", "recompense_jetons", "valide")
    ordering = ("jour_numero", "id")


class MilestoneEvenementInline(admin.TabularInline):
    model = MilestoneEvenement
    extra = 0
    fields = ("ordre", "type_objectif", "valeur_num", "libelle", "valide")
    ordering = ("ordre",)


class PalierProgressionContinueInline(admin.TabularInline):
    model = PalierProgressionContinue
    extra = 0
    fields = ("seuil_jetons", "recompense", "reclame")
    ordering = ("seuil_jetons",)


@admin.register(Evenement)
class EvenementAdmin(admin.ModelAdmin):
    list_display = (
        "nom",
        "joueur",
        "date_debut",
        "duree_jours",
        "score_progression_actuel",
        "solde_monnaie_boutique",
        "modele_source",
    )
    list_filter = ("nom", "date_debut", "modele_source")
    search_fields = ("nom", "joueur__pseudo_jeu", "joueur__game_id")
    autocomplete_fields = ("joueur",)
    date_hierarchy = "date_debut"

    inlines = [
        TacheDailyDrillInline,
        MilestoneEvenementInline,
        PalierProgressionContinueInline,
    ]
