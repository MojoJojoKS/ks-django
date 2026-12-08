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
    BoutiqueEvenement,
    EvenementBoutiqueModele,
    ProgressionEvenementJoueur,
    RessourceBoutiqueEvenement,
)

MembreAlliance = get_user_model()

import json
from django import forms
from django.contrib import admin, messages
from django.shortcuts import redirect, render
from django.urls import path
from django.utils.dateparse import parse_datetime
from .models import EvenementBoutiqueModele, ProgressionEvenementJoueur


# ==============================================================================
# 1. INLINES POUR LES GABARITS (MODÈLES RÉCURRENTS)
# ==============================================================================


class ModeleTacheDailyDrillInline(admin.TabularInline):
    model = ModeleTacheDailyDrill
    extra = 1
    fields = (
        "jour_numero",
        "libelle",
        "type_objectif",
        "valeur_num",
        "recompense_jetons",
    )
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
    list_filter = (
        "actif",
        "recurrence_jours",
        "a_daily_drill",
        "a_milestones",
        "a_boutique",
    )
    search_fields = ("nom", "description")
    list_editable = ("prochaine_date_debut", "actif")
    actions = ["deployer_pour_tous_les_membres"]

    fieldsets = (
        ("Informations générales", {"fields": ("nom", "description", "actif")}),
        (
            "Planification & Récurrence",
            {
                "fields": ("duree_jours", "recurrence_jours", "prochaine_date_debut"),
                "description": "Définissez l'intervalle en jours (ex: 28 pour Strongest Governor).",
            },
        ),
        (
            "Mécaniques actives de l'événement",
            {
                "fields": (
                    ("a_daily_drill", "a_milestones"),
                    ("a_progression_continue", "nom_jeton_progression"),
                    ("a_boutique", "nom_monnaie_boutique"),
                    "a_grille",
                )
            },
        ),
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


class ImportEvenementJsonForm(forms.Form):
    fichier_json = forms.FileField(
        label="Fichier JSON de l'événement (ex: brewmaster_stall.json)"
    )
    monnaie_boutique_nom = forms.CharField(
        label="Nom de la monnaie de boutique",
        initial="Bons d'Alchimie",
        help_text="Nom affiché dans l'Inventaire (ex: Bons d'Alchimie, Jetons Théâtre...)",
    )


@admin.register(EvenementBoutiqueModele)
class EvenementBoutiqueModeleAdmin(admin.ModelAdmin):
    list_display = (
        "nom_fr",
        "slug",
        "date_debut",
        "date_fin",
        "monnaie_boutique_nom",
        "actif",
    )
    list_filter = ("actif",)
    search_fields = ("nom_fr", "nom_en", "slug")
    change_list_template = "admin/events/evenement_changelist.html"

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path(
                "import-json/",
                self.admin_site.admin_view(self.importer_json_view),
                name="import_event_json",
            ),
        ]
        return custom + urls

    def importer_json_view(self, request):
        if request.method == "POST":
            form = ImportEvenementJsonForm(request.POST, request.FILES)
            if form.is_valid():
                try:
                    data = json.loads(
                        form.cleaned_data["fichier_json"].read().decode("utf-8")
                    )
                    meta = data.get("_meta", {})
                    slug = meta.get("slug") or meta.get("event", "event").lower()
                    explore_fr = (meta.get("exploreName") or {}).get(
                        "FR", "Actions utilisées"
                    )
                    monnaie_boutique = form.cleaned_data["monnaie_boutique_nom"].strip()

                    obj, created = EvenementBoutiqueModele.objects.update_or_create(
                        slug=slug,
                        defaults={
                            "nom_en": meta.get("event", slug),
                            "nom_fr": meta.get("event", slug).replace("_", " "),
                            "date_debut": parse_datetime(meta["startsAt"])
                            if meta.get("startsAt")
                            else None,
                            "date_fin": parse_datetime(meta["endsAt"])
                            if meta.get("endsAt")
                            else None,
                            "duree_jours": int(meta.get("days") or 3),
                            "monnaie_action_nom": explore_fr,
                            "monnaie_boutique_nom": monnaie_boutique,
                            "config_json": data,
                            "actif": True,
                        },
                    )
                    action_txt = "importé" if created else "mis à jour"
                    messages.success(
                        request,
                        f"✅ Modèle « {obj.nom_fr} » {action_txt} avec succès !",
                    )
                    return redirect("..")
                except Exception as exc:
                    messages.error(request, f"❌ Erreur de lecture JSON : {exc}")
        else:
            form = ImportEvenementJsonForm()

        return render(
            request,
            "admin/events/import_json.html",
            {"form": form, "title": "Importer un modèle JSON"},
        )


@admin.register(ProgressionEvenementJoueur)
class ProgressionEvenementJoueurAdmin(admin.ModelAdmin):
    list_display = ("joueur", "evenement", "actions_utilisees", "commandes_terminees")


# ==============================================================================
# 3. GESTIONNAIRE DES BOUTIQUES (MONNAIES & RESSOURCES DISPONIBLES)
# ==============================================================================
from django.utils.safestring import mark_safe


class BoutonsIconeWidget(forms.TextInput):
    """Affiche une rangée de boutons cliquables pour choisir l'icône de la boutique."""

    ICONES = [
        ("🪙", "Pièce"),
        ("⚔️", "Arène"),
        ("🛡️", "Alliance"),
        ("🔮", "Mystère"),
        ("👑", "KvK"),
        ("🎟️", "Ticket"),
        ("💎", "Gemmes"),
        ("🏅", "Médaille"),
        ("⚙️", "Fonderie"),
        ("🧪", "Alchimie"),
        ("🏴‍☠️", "Pirate"),
        ("⛵", "Bateau"),
        ("🐻", "Bear"),
        ("🏰", "Château"),
    ]

    def render(self, name, value, attrs=None, renderer=None):
        val_actuelle = value or "🪙"
        input_id = (attrs or {}).get("id", f"id_{name}")
        boutons_html = []

        for emoji, label in self.ICONES:
            actif = emoji == val_actuelle
            style = (
                "border: 2px solid #f59e0b; background: #451a03; color: #fde68a;"
                if actif
                else "border: 1px solid #475569; background: #1e293b; color: #e2e8f0;"
            )
            boutons_html.append(
                f'<button type="button" data-emoji="{emoji}" '
                f"onclick=\"selectionnerIconeBoutique(this, '{input_id}')\" "
                f'style="{style} padding: 6px 10px; border-radius: 6px; cursor: pointer; font-size: 14px; display: inline-flex; align-items: center; gap: 4px;">'
                f'<span>{emoji}</span><span style="font-size: 11px;">{label}</span>'
                f"</button>"
            )

        hidden_input = f'<input type="hidden" name="{name}" id="{input_id}" value="{val_actuelle}">'
        script = """
        <script>
        function selectionnerIconeBoutique(btn, inputId) {
            const inp = document.getElementById(inputId);
            if (!inp) return;
            inp.value = btn.getAttribute('data-emoji');
            btn.parentElement.querySelectorAll('button').forEach(b => {
                b.style.border = '1px solid #475569';
                b.style.background = '#1e293b';
                b.style.color = '#e2e8f0';
            });
            btn.style.border = '2px solid #f59e0b';
            btn.style.background = '#451a03';
            btn.style.color = '#fde68a';
        }
        </script>
        """
        return mark_safe(
            f'{hidden_input}<div style="display: flex; flex-wrap: wrap; gap: 6px; max-width: 650px;">'
            f"{''.join(boutons_html)}</div>{script}"
        )


class BoutiqueEvenementAdminForm(forms.ModelForm):
    class Meta:
        model = BoutiqueEvenement
        fields = "__all__"
        widgets = {
            "icone_monnaie": BoutonsIconeWidget(),
        }


class RessourceBoutiqueEvenementInline(admin.TabularInline):
    model = RessourceBoutiqueEvenement
    extra = 1
    fields = (
        "ordre",
        "nom_ressource",
        "cle_deficit",
        "quantite_par_achat",
        "cout_monnaie",
        "limite_achat_max",
        "score_base",
        "condition",
        "disponible",
    )
    ordering = ("ordre", "-score_base")


@admin.register(BoutiqueEvenement)
class BoutiqueEvenementAdmin(admin.ModelAdmin):
    form = BoutiqueEvenementAdminForm
    change_list_template = "admin/events/boutique_changelist.html"
    list_display = (
        "ordre",
        "nom",
        "nom_monnaie",
        "icone_monnaie",
        "nb_ressources_dispos",
        "actif",
    )
    ...

    list_display_links = ("nom",)
    list_filter = ("actif",)
    list_editable = ("ordre", "nom_monnaie", "icone_monnaie", "actif")

    search_fields = ("nom", "nom_monnaie", "ressources__nom_ressource")
    inlines = [RessourceBoutiqueEvenementInline]

    fieldsets = (
        (
            "Configuration de la Boutique & Monnaie",
            {
                "fields": (
                    ("ordre", "nom", "actif"),
                    ("nom_monnaie", "icone_monnaie"),
                    "evenement_lie",
                ),
            },
        ),
    )

    def changelist_view(self, request, extra_context=None):
        if not BoutiqueEvenement.objects.exists():
            nb = self._importer_catalogue_initial()
            if nb > 0:
                self.message_user(
                    request,
                    f"✅ {nb} boutique(s) importée(s) depuis votre catalogue existant !",
                    messages.SUCCESS,
                )
        return super().changelist_view(request, extra_context=extra_context)

    def _importer_catalogue_initial(self) -> int:
        # Importe directement depuis votre module Python existant (CATALOGUE_BOUTIQUES)
        try:
            from core.boutiques_engine import CATALOGUE_BOUTIQUES, QUANTITE_PAR_ACHAT
        except ImportError:
            CATALOGUE_BOUTIQUES = []
            QUANTITE_PAR_ACHAT = {}

        icones = {
            "Boutique d'Arène": "⚔️",
            "Boutique Mystère": "🔮",
            "Boutique d'Alliance": "🛡️",
            "Boutique Championnat / KvK": "👑",
        }
        creees = 0

        for idx, offre in enumerate(CATALOGUE_BOUTIQUES, start=1):
            nom_b = offre["boutique"]
            boutique, created = BoutiqueEvenement.objects.get_or_create(
                nom=nom_b,
                defaults={
                    "nom_monnaie": offre["monnaie"],
                    "icone_monnaie": icones.get(nom_b, "🏪"),
                    "ordre": creees + 1,
                    "actif": True,
                },
            )
            if created:
                creees += 1

            cle = offre.get("cle_deficit", "")
            RessourceBoutiqueEvenement.objects.get_or_create(
                boutique=boutique,
                nom_ressource=offre["item"],
                defaults={
                    "ordre": idx,
                    "cle_deficit": cle,
                    "quantite_par_achat": QUANTITE_PAR_ACHAT.get(cle, 1),
                    "cout_monnaie": int(offre.get("prix_unitaire") or 100),
                    "limite_achat_max": int(offre.get("limite_hebdo") or 0),
                    "score_base": int(offre.get("score_base") or 80),
                    "condition": offre.get("condition", ""),
                    "disponible": True,
                },
            )

        # Importe aussi les modèles JSON existants (EvenementBoutiqueModele)
        for modele in EvenementBoutiqueModele.objects.all():
            b_json, created = BoutiqueEvenement.objects.get_or_create(
                nom=modele.nom_fr,
                defaults={
                    "evenement_lie": modele,
                    "nom_monnaie": modele.monnaie_boutique_nom or "Jetons d'Événement",
                    "icone_monnaie": "🎟️",
                    "ordre": creees + 10,
                    "actif": modele.actif,
                },
            )
            if created:
                creees += 1

        return creees

    @admin.display(description="Ressources actives")
    def nb_ressources_dispos(self, obj):
        total = obj.ressources.count()
        dispos = obj.ressources.filter(disponible=True).count()
        return f"{dispos} / {total}"

    def _importer_catalogue_initial(self) -> int:
        # Importe d'abord vos modèles JSON existants (EvenementBoutiqueModele)
        creees = 0
        for modele in EvenementBoutiqueModele.objects.all():
            b_json, created = BoutiqueEvenement.objects.get_or_create(
                nom=modele.nom_fr,
                defaults={
                    "evenement_lie": modele,
                    "nom_monnaie": modele.monnaie_boutique_nom or "Jetons d'Événement",
                    "icone_monnaie": "🎟️",
                    "ordre": creees + 1,
                    "actif": modele.actif,
                },
            )
            if created:
                creees += 1

        # Catalogue complet issu de votre fichier
        catalogue_defaut = [
            (
                "Boutique d'Arène",
                "Jetons d'Arène",
                "⚔️",
                [
                    (
                        "Coffres Équipement Mythique Héros",
                        "mythic_gear",
                        1,
                        12000,
                        1,
                        100,
                        "Toujours (goulot n°1 Mastery & Ascension Rouge)",
                    ),
                    (
                        "Mithril (Ascension Red Gear)",
                        "mithril",
                        1,
                        10000,
                        2,
                        92,
                        "Dès TC 30 + Serveur J40 (paliers Expédition 120/160/200)",
                    ),
                    (
                        "Forgehammer (Marteau de Forge)",
                        "hammers",
                        1,
                        1500,
                        10,
                        80,
                        "Si Coffres Mythiques déjà achetés",
                    ),
                ],
            ),
            (
                "Boutique Mystère",
                "Badges Mystère",
                "🔮",
                [
                    (
                        "Visions d'Artisan (-50 %)",
                        "vision",
                        1,
                        250,
                        0,
                        95,
                        "Uniquement avec étiquette -50 %",
                    ),
                    (
                        "Charm Design / Charm Guide (-50 %)",
                        "designs",
                        1,
                        150,
                        0,
                        90,
                        "Uniquement avec étiquette -50 %",
                    ),
                    (
                        "Pet Food / Potions Nutritives (-50 %)",
                        "food",
                        1,
                        120,
                        0,
                        75,
                        "Uniquement avec étiquette -50 %",
                    ),
                ],
            ),
            (
                "Boutique d'Alliance",
                "Jetons d'Alliance",
                "🛡️",
                [
                    (
                        "Téléporteur Avancé (70 %)",
                        "tp_avance",
                        1,
                        24000,
                        2,
                        94,
                        "Stock de sécurité minimum : 5 à 10 en sac",
                    ),
                    (
                        "Accélérateurs 8h (70 %)",
                        "accel",
                        480,
                        12000,
                        5,
                        85,
                        "À stocker pour les jours de points KvK",
                    ),
                    (
                        "Marques de Dressage Avancées",
                        "adv_marks",
                        1,
                        8000,
                        5,
                        78,
                        "Pour débloquer les paliers de raffinage Familiers",
                    ),
                ],
            ),
            (
                "Boutique Championnat / KvK",
                "Jetons Championnat / KvK",
                "👑",
                [
                    (
                        "Charm Secret (Joyau de Charme)",
                        "secrets",
                        1,
                        3000,
                        5,
                        98,
                        "Indispensable à partir des Charmes Niv. 12+",
                    ),
                    (
                        "Visions d'Artisan (Artisan's Vision)",
                        "vision",
                        1,
                        1500,
                        10,
                        91,
                        "Goulot principal du Governor Gear",
                    ),
                    (
                        "Fils Dorés (Gilded Threads)",
                        "threads",
                        1,
                        500,
                        20,
                        82,
                        "Si vous avez déjà un surplus de Visions d'Artisan",
                    ),
                ],
            ),
        ]

        for idx_b, (nom_b, monnaie, icone, offres) in enumerate(
            catalogue_defaut, start=creees + 1
        ):
            boutique, created = BoutiqueEvenement.objects.get_or_create(
                nom=nom_b,
                defaults={
                    "nom_monnaie": monnaie,
                    "icone_monnaie": icone,
                    "ordre": idx_b,
                    "actif": True,
                },
            )
            if created:
                creees += 1

            for idx_r, (item_nom, cle, qte, prix, lim, score, cond) in enumerate(
                offres, start=1
            ):
                RessourceBoutiqueEvenement.objects.get_or_create(
                    boutique=boutique,
                    nom_ressource=item_nom,
                    defaults={
                        "ordre": idx_r,
                        "cle_deficit": cle,
                        "quantite_par_achat": qte,
                        "cout_monnaie": prix,
                        "limite_achat_max": lim,
                        "score_base": score,
                        "condition": cond,
                        "disponible": True,
                    },
                )

        return creees

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path(
                "import-boutiques-json/",
                self.admin_site.admin_view(self.importer_boutiques_json_view),
                name="import_boutiques_json",
            ),
        ]
        return custom + urls

    def importer_boutiques_json_view(self, request):
        if request.method == "POST":
            form = ImportBoutiquesJsonForm(request.POST, request.FILES)
            if form.is_valid():
                try:
                    raw_data = json.loads(
                        form.cleaned_data["fichier_json"].read().decode("utf-8")
                    )
                    remplacer = form.cleaned_data["remplacer_ressources"]

                    if isinstance(raw_data, dict) and "boutiques" in raw_data:
                        liste_boutiques = raw_data["boutiques"]
                    elif isinstance(raw_data, list):
                        liste_boutiques = raw_data
                    elif isinstance(raw_data, dict) and "nom" in raw_data:
                        liste_boutiques = [raw_data]
                    else:
                        raise ValueError(
                            "Structure JSON invalide : clé 'boutiques' attendue."
                        )

                    nb_boutiques = 0
                    nb_ressources = 0

                    for idx_b, b_data in enumerate(liste_boutiques, start=1):
                        nom_b = str(b_data.get("nom") or f"Boutique #{idx_b}").strip()
                        boutique, _ = BoutiqueEvenement.objects.update_or_create(
                            nom=nom_b,
                            defaults={
                                "nom_monnaie": str(
                                    b_data.get("nom_monnaie") or "Jetons"
                                ).strip(),
                                "icone_monnaie": str(
                                    b_data.get("icone_monnaie") or "🪙"
                                ).strip(),
                                "ordre": int(b_data.get("ordre") or idx_b),
                                "actif": True,
                            },
                        )
                        nb_boutiques += 1

                        if remplacer:
                            boutique.ressources.update(disponible=False)

                        for idx_r, r_data in enumerate(
                            b_data.get("ressources", []), start=1
                        ):
                            nom_r = str(
                                r_data.get("nom_ressource") or f"Article #{idx_r}"
                            ).strip()
                            RessourceBoutiqueEvenement.objects.update_or_create(
                                boutique=boutique,
                                nom_ressource=nom_r,
                                defaults={
                                    "ordre": int(r_data.get("ordre") or idx_r),
                                    "cle_deficit": str(r_data.get("cle_deficit") or ""),
                                    "quantite_par_achat": int(
                                        r_data.get("quantite_par_achat") or 1
                                    ),
                                    "cout_monnaie": int(
                                        r_data.get("cout_monnaie") or 100
                                    ),
                                    "limite_achat_max": int(
                                        r_data.get("limite_achat_max") or 0
                                    ),
                                    "score_base": int(r_data.get("score_base") or 80),
                                    "condition": str(
                                        r_data.get("condition")
                                        or r_data.get("note")
                                        or ""
                                    ),
                                    "disponible": True,
                                },
                            )
                            nb_ressources += 1

                    messages.success(
                        request,
                        f"✅ Import réussi : {nb_boutiques} boutique(s) et {nb_ressources} ressource(s) mises à jour !",
                    )
                    return redirect("..")
                except Exception as exc:
                    messages.error(request, f"❌ Erreur lors de l'import JSON : {exc}")
        else:
            form = ImportBoutiquesJsonForm()

        return render(
            request,
            "admin/events/import_json.html",
            {"form": form, "title": "Importer des Boutiques (JSON)"},
        )


class ImportBoutiquesJsonForm(forms.Form):
    fichier_json = forms.FileField(
        label="Fichier JSON des boutiques (ex: boutiques_captures.json)",
        help_text="Accepte le format {'boutiques': [...]} généré depuis vos captures d'écran.",
    )
    remplacer_ressources = forms.BooleanField(
        label="Désactiver les anciennes ressources absentes du fichier",
        required=False,
        initial=False,
    )


from .models import CategorieEvenement


@admin.register(CategorieEvenement)
class CategorieEvenementAdmin(admin.ModelAdmin):
    list_display = ("nom", "code", "duree_defaut", "url_simulateur", "actif", "ordre")
    list_editable = ("duree_defaut", "url_simulateur", "actif", "ordre")
