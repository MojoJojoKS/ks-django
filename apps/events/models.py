from datetime import timedelta

from django.conf import settings
from django.db import models, transaction
from django.utils import timezone

# ==============================================================================
# 1. MODÈLES GABARITS (POUR LA RÉPLICATION RÉGULIÈRE)
# ==============================================================================


class ModeleEvenement(models.Model):
    nom = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True, default="")
    duree_jours = models.PositiveIntegerField(default=7)
    recurrence_jours = models.PositiveIntegerField(
        default=28,
        help_text="Intervalle en jours avant la prochaine occurrence (0 = événement unique).",
    )
    prochaine_date_debut = models.DateField(default=timezone.localdate)
    actif = models.BooleanField(default=True)

    a_grille = models.BooleanField(default=False)
    a_milestones = models.BooleanField(default=False)
    a_daily_drill = models.BooleanField(default=False)
    a_progression_continue = models.BooleanField(default=False)
    a_boutique = models.BooleanField(default=False)

    nom_jeton_progression = models.CharField(
        max_length=80, default="Jetons d'Événement", blank=True
    )
    nom_monnaie_boutique = models.CharField(
        max_length=80, default="Pièces d'Événement", blank=True
    )

    class Meta:
        verbose_name = "Modèle d'Événement"
        verbose_name_plural = "Modèles d'Événements"

    def __str__(self):
        return f"{self.nom} (tous les {self.recurrence_jours}j)"

    def avancer_cycle(self):
        if self.recurrence_jours > 0:
            self.prochaine_date_debut += timedelta(days=self.recurrence_jours)
            self.save(update_fields=["prochaine_date_debut"])

    @transaction.atomic
    def instancier_pour_joueur(self, joueur, date_debut=None):
        date_cible = date_debut or self.prochaine_date_debut

        existant = Evenement.objects.filter(
            joueur=joueur, modele_source=self, date_debut=date_cible
        ).first()
        if existant:
            return existant

        evt = Evenement.objects.create(
            joueur=joueur,
            modele_source=self,
            nom=self.nom,
            date_debut=date_cible,
            duree_jours=self.duree_jours,
            a_grille=self.a_grille,
            a_milestones=self.a_milestones,
            a_daily_drill=self.a_daily_drill,
            a_progression_continue=self.a_progression_continue,
            a_boutique=self.a_boutique,
            nom_jeton_progression=self.nom_jeton_progression,
            nom_monnaie_boutique=self.nom_monnaie_boutique,
        )

        MilestoneEvenement.objects.bulk_create(
            [
                MilestoneEvenement(
                    evenement=evt,
                    ordre=m.ordre,
                    libelle=m.libelle,
                    type_objectif=m.type_objectif,
                    valeur_num=m.valeur_num,
                    recompense_jetons=m.recompense_jetons,
                )
                for m in self.modeles_milestones.all()
            ]
        )

        TacheDailyDrill.objects.bulk_create(
            [
                TacheDailyDrill(
                    evenement=evt,
                    jour_numero=t.jour_numero,
                    libelle=t.libelle,
                    type_objectif=t.type_objectif,
                    valeur_num=t.valeur_num,
                    recompense_jetons=t.recompense_jetons,
                )
                for t in self.modeles_daily_drills.all()
            ]
        )

        PalierProgressionContinue.objects.bulk_create(
            [
                PalierProgressionContinue(
                    evenement=evt,
                    seuil_jetons=p.seuil_jetons,
                    recompense=p.recompense,
                )
                for p in self.modeles_paliers.all()
            ]
        )

        return evt


class ModeleMilestone(models.Model):
    modele = models.ForeignKey(
        ModeleEvenement, on_delete=models.CASCADE, related_name="modeles_milestones"
    )
    ordre = models.PositiveIntegerField(default=1)
    libelle = models.CharField(max_length=200)
    type_objectif = models.CharField(max_length=100, default="Autre")
    valeur_num = models.BigIntegerField(default=0)
    recompense_jetons = models.PositiveIntegerField(default=0)


class ModeleTacheDailyDrill(models.Model):
    modele = models.ForeignKey(
        ModeleEvenement, on_delete=models.CASCADE, related_name="modeles_daily_drills"
    )
    jour_numero = models.PositiveIntegerField(default=1)
    libelle = models.CharField(max_length=200)
    type_objectif = models.CharField(max_length=100, default="Autre")
    valeur_num = models.BigIntegerField(default=0)
    recompense_jetons = models.PositiveIntegerField(default=0)


class ModelePalierProgression(models.Model):
    modele = models.ForeignKey(
        ModeleEvenement, on_delete=models.CASCADE, related_name="modeles_paliers"
    )
    seuil_jetons = models.PositiveIntegerField()
    recompense = models.CharField(max_length=200)


# ==============================================================================
# 2. MODÈLES D'INSTANCES JOUEURS (VOS MODÈLES EXISTANTS)
# ==============================================================================


class Evenement(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="evenements"
    )
    modele_source = models.ForeignKey(
        ModeleEvenement,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="instances",
    )
    nom = models.CharField(max_length=120)
    date_debut = models.DateField(default=timezone.localdate)
    duree_jours = models.PositiveIntegerField(default=7)

    a_grille = models.BooleanField(default=False)
    a_milestones = models.BooleanField(default=False)
    a_daily_drill = models.BooleanField(default=False)
    a_progression_continue = models.BooleanField(default=False)
    a_boutique = models.BooleanField(default=False)

    nom_jeton_progression = models.CharField(
        max_length=80, default="Jetons d'Événement", blank=True
    )
    score_progression_actuel = models.PositiveIntegerField(default=0)
    nom_monnaie_boutique = models.CharField(
        max_length=80, default="Pièces d'Événement", blank=True
    )
    solde_monnaie_boutique = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["date_debut", "nom"]

    def __str__(self):
        return f"{self.nom} ({self.duree_jours}j)"


class GrilleEvenement(models.Model):
    evenement = models.OneToOneField(
        Evenement, on_delete=models.CASCADE, related_name="grille"
    )
    taille_lignes = models.PositiveIntegerField(default=3)
    taille_colonnes = models.PositiveIntegerField(default=3)


class CaseGrille(models.Model):
    grille = models.ForeignKey(
        GrilleEvenement, on_delete=models.CASCADE, related_name="cases"
    )
    ligne = models.PositiveIntegerField()
    colonne = models.PositiveIntegerField()
    libelle = models.CharField(max_length=200, blank=True, default="")
    type_objectif = models.CharField(max_length=100, default="Autre")
    valeur_num = models.BigIntegerField(default=0)
    recompense_jetons = models.PositiveIntegerField(default=0)
    valide = models.BooleanField(default=False)

    class Meta:
        unique_together = ("grille", "ligne", "colonne")


class MilestoneEvenement(models.Model):
    evenement = models.ForeignKey(
        Evenement, on_delete=models.CASCADE, related_name="milestones"
    )
    ordre = models.PositiveIntegerField(default=1)
    libelle = models.CharField(max_length=200)
    type_objectif = models.CharField(max_length=100, default="Autre")
    valeur_num = models.BigIntegerField(default=0)
    recompense_jetons = models.PositiveIntegerField(default=0)
    valide = models.BooleanField(default=False)


class TacheDailyDrill(models.Model):
    evenement = models.ForeignKey(
        Evenement, on_delete=models.CASCADE, related_name="daily_drills"
    )
    jour_numero = models.PositiveIntegerField(default=1)
    libelle = models.CharField(max_length=200)
    type_objectif = models.CharField(max_length=100, default="Autre")
    valeur_num = models.BigIntegerField(default=0)
    recompense_jetons = models.PositiveIntegerField(default=0)
    valide = models.BooleanField(default=False)


class PalierProgressionContinue(models.Model):
    evenement = models.ForeignKey(
        Evenement, on_delete=models.CASCADE, related_name="paliers_progression"
    )
    seuil_jetons = models.PositiveIntegerField()
    recompense = models.CharField(max_length=200)
    reclame = models.BooleanField(default=False)


class ArticleBoutiqueEvenement(models.Model):
    evenement = models.ForeignKey(
        Evenement, on_delete=models.CASCADE, related_name="articles_boutique"
    )
    nom_article = models.CharField(max_length=150)
    ressource_liee = models.CharField(max_length=120, blank=True, default="")
    quantite_par_achat = models.PositiveIntegerField(default=1)
    cout_monnaie = models.PositiveIntegerField(default=100)
    limite_achat = models.PositiveIntegerField(default=10)
    deja_achete = models.PositiveIntegerField(default=0)

    @property
    def restant_achetable(self):
        return (
            999
            if self.limite_achat == 0
            else max(0, self.limite_achat - self.deja_achete)
        )


class PackEvenement(models.Model):
    evenement = models.ForeignKey(
        Evenement, on_delete=models.CASCADE, related_name="packs"
    )
    slug_pack = models.CharField(max_length=80)
    nom = models.CharField(max_length=150)
    prix_eur = models.DecimalField(max_digits=7, decimal_places=2, default=1.19)
    achat_par_jour = models.PositiveIntegerField(default=1)
    dernier_jour_achat = models.PositiveIntegerField(default=7)
    achat_unique = models.BooleanField(default=False)
    pack_requis_slug = models.CharField(max_length=80, blank=True, default="")
    nom_jeton_intermediaire = models.CharField(
        max_length=80, blank=True, default="Lanterne du Désireux"
    )
    qte_jeton_intermediaire = models.PositiveIntegerField(default=0)
    contenu_items_json = models.JSONField(default=dict, blank=True)
    exclure_items_du_roi = models.BooleanField(default=True)
    note = models.TextField(blank=True, default="")


# ==============================================================================
# 3. AGENDA OFFICIEL DE L'ALLIANCE (R4 / R5)
# ==============================================================================


class EvenementAlliance(models.Model):
    CATEGORIES = (
        ("SPECIAL", "⛵ Événement Spécial / Simulateur"),
        ("BEAR", "🐻 Bear Trap (Chasse à l'Ours)"),
        ("CHAMPIONSHIP", "🏆 Alliance Championship"),
        ("SWORDLAND", "⚔️ Swordland Showdown / Tri-Alliance"),
        ("KVK", "👑 Kingdom of Power (KvK)"),
        ("AUTRE", "📢 Autre événement d'Alliance"),
    )

    OUTILS_DISPONIBLES = (
        ("", "Aucun outil lié (Annonce simple)"),
        (
            "mystic-divination",
            "🔮 Simulateur Mystic Divination (Petra / Cartes & Reset)",
        ),
        ("voyage-of-light", "⛵ Simulateur Voyage of Light"),
        ("brew-workshop", "🧪 Solveur Brew Workshop"),
        ("buccaneer-bounty", "🏴‍☠️ Simulateur Buccaneer Bounty"),
        ("mobilization", "⚔️ Simulateur Mobilisation d'Alliance (20 slots / 200%)"),
        ("armament-shard", "🏆 Compétition d'Armement — Version Éclats (20k)"),
        ("armament-gear", "🔨 Compétition d'Armement — Version Équipement (38k)"),
        ("boutique-json", "🏪 Boutiques & Paliers Événements (JSON importés)"),
    )

    titre = models.CharField(max_length=120)
    categorie = models.CharField(max_length=20, choices=CATEGORIES, default="SPECIAL")
    outil_slug = models.CharField(
        max_length=50, choices=OUTILS_DISPONIBLES, blank=True, default=""
    )
    date_heure_utc = models.DateTimeField(help_text="Date et heure de début (UTC)")
    duree_jours = models.PositiveIntegerField(
        default=3, help_text="Durée en jours (0 si ponctuel)"
    )
    consignes = models.TextField(blank=True, default="")
    actif = models.BooleanField(default=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date_heure_utc"]

    def __str__(self):
        return f"{self.titre} ({self.date_heure_utc.strftime('%d/%m %H:%M')} UTC)"


class PresetEvenementAlliance(models.Model):
    code = models.CharField(max_length=30, unique=True)
    bouton_label = models.CharField(max_length=50, help_text="Ex: 🐻 Bear Trap")
    titre = models.CharField(max_length=120)
    categorie = models.CharField(
        max_length=20, choices=EvenementAlliance.CATEGORIES, default="SPECIAL"
    )
    outil_slug = models.CharField(
        max_length=50,
        choices=EvenementAlliance.OUTILS_DISPONIBLES,
        blank=True,
        default="",
    )
    duree_jours = models.PositiveIntegerField(default=3)
    consignes = models.TextField(blank=True, default="")
    ordre = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["ordre", "bouton_label"]
        verbose_name = "Modèle rapide d'événement (R4/R5)"
        verbose_name_plural = "Modèles rapides d'événements (R4/R5)"

    def __str__(self):
        return f"{self.bouton_label} ({self.titre})"


from django.db import models
from django.utils import timezone


class ConfigurationServeur(models.Model):
    numero_serveur = models.PositiveIntegerField(
        default=1, help_text="Numéro de votre royaume / serveur"
    )
    date_ouverture_serveur = models.DateField(
        default=timezone.localdate,
        help_text="Date exacte du Jour 1 du serveur (calculée automatiquement si vous saisissez son âge en jours).",
    )
    decalage_cycle_jours = models.IntegerField(
        default=0,
        help_text="Ajustement fin (-27 à +27 jours) si le KvK de votre serveur est décalé par rapport au Jour 1.",
    )

    class Meta:
        verbose_name = "Configuration du Serveur"

    @property
    def age_serveur_jours(self) -> int:
        return max(1, (timezone.localdate() - self.date_ouverture_serveur).days + 1)

    @property
    def generation_active(self) -> str:
        age = self.age_serveur_jours
        if age < 70:
            return "Génération 1 (Helga, Jabel, Saul)"
        if age < 150:
            return "Génération 2 (Zoe, Marlin, Hilde)"
        if age < 240:
            return "Génération 3 (Petra, Eric, Jaeger)"
        return "Génération 4+ (Rosa, Alcar, Margot)"


class EvenementBoutiqueModele(models.Model):
    """Modèle d'événement/boutique importé via JSON dans l'administration."""

    slug = models.SlugField(unique=True, max_length=100)
    nom_en = models.CharField(max_length=150)
    nom_fr = models.CharField(max_length=150)
    date_debut = models.DateTimeField(null=True, blank=True)
    date_fin = models.DateTimeField(null=True, blank=True)
    duree_jours = models.PositiveSmallIntegerField(default=3)
    monnaie_boutique_nom = models.CharField(max_length=100, default="Bons d'Alchimie")
    monnaie_action_nom = models.CharField(max_length=100, default="Breuvages Magiques")
    actif = models.BooleanField(default=True)
    config_json = models.JSONField(default=dict)
    date_import = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Modèle d'Événement / Boutique"
        verbose_name_plural = "Modèles d'Événements & Boutiques"
        ordering = ["-date_debut", "nom_fr"]

    def __str__(self):
        return f"{self.nom_fr} ({self.slug})"


class ProgressionEvenementJoueur(models.Model):
    """Suivi personnel du joueur sur un événement importé."""

    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="events_progress",
    )
    evenement = models.ForeignKey(
        EvenementBoutiqueModele, on_delete=models.CASCADE, related_name="progressions"
    )
    actions_utilisees = models.PositiveIntegerField(
        default=0, help_text="Ex: Breuvages Magiques utilisés"
    )
    commandes_terminees = models.PositiveIntegerField(
        default=0, help_text="Ex: Commandes Atelier terminées"
    )
    packs_selectionnes_json = models.JSONField(default=dict, blank=True)
    items_inclus_json = models.JSONField(default=list, blank=True)

    class Meta:
        unique_together = ("joueur", "evenement")

    def __str__(self):
        return f"{self.joueur} — {self.evenement.nom_fr}"


class SuiviMobilisationAlliance(models.Model):
    """Suivi quotidien de la Mobilisation d'Alliance (20 slots/jour + joker 200 %)."""

    PROFILS = (
        ("f2p", "F2P / Économe"),
        ("mid", "Intermédiaire (Mid-Spender)"),
        ("spender", "Top-Up Spender"),
    )

    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="suivis_mobilisation",
    )
    date_jour = models.DateField(default=timezone.now)
    profil = models.CharField(max_length=15, choices=PROFILS, default="f2p")
    topup_prevu_gems = models.PositiveIntegerField(default=0)
    joker_200_utilise = models.BooleanField(default=False)
    slots_utilises = models.PositiveSmallIntegerField(default=0)
    points_valides = models.PositiveIntegerField(default=0)
    historique_missions_json = models.JSONField(default=list, blank=True)

    class Meta:
        unique_together = ("joueur", "date_jour")
        ordering = ["-date_jour"]

    def __str__(self):
        return (
            f"{self.joueur} — Mobilisation {self.date_jour} ({self.points_valides} pts)"
        )


class CategorieEvenement(models.Model):
    code = models.SlugField(max_length=50, unique=True)
    nom = models.CharField(max_length=80)
    duree_defaut = models.PositiveIntegerField(default=2)
    url_simulateur = models.CharField(
        max_length=150,
        blank=True,
        help_text="Ex: /events/officer-project/, /events/roulette/, /events/kvk/",
    )
    actif = models.BooleanField(default=True)
    ordre = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ["ordre", "nom"]

    def __str__(self):
        return self.nom


class ProgrammationEvenementAlliance(models.Model):
    TYPES_EVENTS = [
        ("kvk", "KvK Prep"),
        ("officer", "Officer Project"),
        ("brawl", "Alliance Brawl"),
        # ... vos autres événements existants
    ]
    type_event = models.CharField(max_length=60, default="AUTRE")
    titre_personnalise = models.CharField(max_length=120, blank=True)
    url_outil = models.CharField(max_length=150, blank=True)
    date_debut = models.DateTimeField()
    date_fin = models.DateTimeField()
    consignes = models.TextField(blank=True)
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["date_debut"]

    def __str__(self):
        return f"{self.get_type_event_display()} ({self.date_debut:%d/%m} → {self.date_fin:%d/%m})"


class BoutiqueEvenement(models.Model):
    """Catalogue administrable des Boutiques & Monnaies (Arène, Mystère, Alliance, KvK, Événements)."""

    nom = models.CharField(
        max_length=120,
        unique=True,
        help_text="Ex: Boutique d'Arène, Boutique Mystère...",
    )
    evenement_lie = models.ForeignKey(
        EvenementBoutiqueModele,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="boutiques_admin",
        verbose_name="Modèle d'événement JSON lié (optionnel)",
    )
    nom_monnaie = models.CharField(
        max_length=100,
        default="Jetons d'Arène",
        help_text="Nom exact de la monnaie dans l'Inventaire",
    )
    ICONES_CHOICES = [
        ("🪙", "🪙 Pièce / Jeton"),
        ("⚔️", "⚔️ Arène / Combat"),
        ("🛡️", "🛡️ Alliance / Bouclier"),
        ("🔮", "🔮 Mystère / Divination"),
        ("👑", "👑 KvK / Royaume"),
        ("🎟️", "🎟️ Ticket / Événement"),
        ("💎", "💎 Gemmes / VIP"),
        ("🏅", "🏅 Médaille / Championnat"),
        ("⚙️", "⚙️ Fonderie / Engrenage"),
        ("🧪", "🧪 Alchimie / Atelier"),
        ("🏴‍☠️", "🏴‍☠️ Buccaneer / Trésor"),
        ("⛵", "⛵ Voyage of Light"),
        ("🐻", "🐻 Bear Trap"),
        ("🏰", "🏰 Truegold / Château"),
    ]

    icone_monnaie = models.CharField(
        max_length=15,
        choices=ICONES_CHOICES,
        default="🪙",
        verbose_name="Icône",
    )
    ordre = models.PositiveIntegerField(default=1)
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ["ordre", "nom"]
        verbose_name = "Boutique & Monnaie"
        verbose_name_plural = "Gestionnaire des Boutiques & Monnaies"

    def __str__(self):
        return f"{self.nom} ({self.icone_monnaie} {self.nom_monnaie})"


class RessourceBoutiqueEvenement(models.Model):
    """Article / Ressource achetable dans une boutique avec liaison au calculateur de déficits."""

    CLES_DEFICIT_CHOICES = [
        ("", "Aucune (achat libre / événement)"),
        ("mythic_gear", "mythic_gear — Coffres Équipement Mythique Héros"),
        ("mithril", "mithril — Mithril (Ascension Red Gear)"),
        ("hammers", "hammers — Forgehammer (Marteau de Forge)"),
        ("vision", "vision — Visions d'Artisan (Artisan's Vision)"),
        ("designs", "designs — Charm Design (Plan de Charme)"),
        ("threads", "threads — Fils Dorés (Gilded Threads)"),
        ("secrets", "secrets — Charm Secret (Joyau de Charme)"),
        ("food", "food — Nourriture de Familier (Pet Food)"),
        ("adv_marks", "adv_marks — Marques de Dressage Avancées"),
        ("tp_avance", "tp_avance — Téléporteur Avancé"),
        ("accel", "accel — Accélérateurs Universels (min)"),
    ]

    boutique = models.ForeignKey(
        BoutiqueEvenement,
        on_delete=models.CASCADE,
        related_name="ressources",
    )
    ordre = models.PositiveIntegerField(default=1)
    nom_ressource = models.CharField(
        max_length=150, help_text="Ex: Coffres Équipement Mythique Héros"
    )
    cle_deficit = models.CharField(
        max_length=30,
        choices=CLES_DEFICIT_CHOICES,
        blank=True,
        default="",
        verbose_name="Clé déficit / Inventaire",
    )
    quantite_par_achat = models.PositiveIntegerField(
        default=1,
        verbose_name="Qté créditée / achat",
        help_text="Ex: 1 (ou 480 pour un accélérateur 8h = 480 min)",
    )
    cout_monnaie = models.PositiveIntegerField(
        default=1000, verbose_name="Prix unitaire"
    )
    limite_achat_max = models.PositiveIntegerField(
        default=1,
        verbose_name="Limite hebdo / max",
        help_text="0 = illimité",
    )
    score_base = models.PositiveIntegerField(
        default=80, verbose_name="Priorité (0-100)"
    )
    condition = models.CharField(
        max_length=255,
        blank=True,
        default="",
        verbose_name="Condition / Conseil d'achat",
    )
    disponible = models.BooleanField(default=True)

    class Meta:
        ordering = ["ordre", "-score_base", "cout_monnaie"]
        verbose_name = "Ressource disponible"
        verbose_name_plural = "Ressources disponibles en boutique"

    def __str__(self):
        return f"{self.nom_ressource} ({self.cout_monnaie} {self.boutique.nom_monnaie})"

class SuiviMysticTrial(models.Model):
    joueur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="suivi_mystic_trial",
    )
    records_salles_json = models.JSONField(default=dict, blank=True)
    salle_bloquee = models.CharField(max_length=30, blank=True, default="")
    mis_a_jour_le = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Suivi Mystic Trial"
        verbose_name_plural = "Suivis Mystic Trial"

    def __str__(self):
        return f"Mystic Trial — {self.joueur}"
