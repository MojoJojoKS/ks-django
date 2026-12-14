from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class JoueurAlliance(models.Model):
    ROLES_CHOICES = [
        ("R5", "R5 — Chef d'Alliance"),
        ("R4", "R4 — Officier"),
        ("R3", "R3 — Vétéran"),
        ("R2", "R2 — Membre"),
        ("R1", "R1 — Recrue"),
    ]

    compte_utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="fiche_roster",
    )
    game_id = models.CharField(max_length=30, unique=True, verbose_name="Game ID")
    pseudo_jeu = models.CharField(max_length=80, verbose_name="Pseudo en jeu")
    role_alliance = models.CharField(max_length=5, choices=ROLES_CHOICES, default="R2")
    niveau_tc = models.CharField(max_length=20, default="TC 30")

    puissance_manuelle = models.BigIntegerField(default=0)
    soldats_manuels = models.PositiveIntegerField(default=0)
    actif_dans_alliance = models.BooleanField(default=True)
    notes_r4 = models.CharField(max_length=200, blank=True, default="")

    class Meta:
        ordering = ["role_alliance", "-puissance_manuelle", "pseudo_jeu"]

    def __str__(self):
        etat_app = "🟢 App" if self.compte_utilisateur else "⚪ Manuel"
        return f"[{self.role_alliance}] {self.pseudo_jeu} ({self.game_id}) — {etat_app}"


class RelevePuissanceMembre(models.Model):
    joueur = models.ForeignKey(
        JoueurAlliance,
        on_delete=models.CASCADE,
        related_name="releves_puissance",
        null=True,
    )
    date_releve = models.DateField(default=timezone.localdate)
    puissance_estimee = models.BigIntegerField(default=0)
    soldats_totaux = models.PositiveIntegerField(default=0)
    niveau_tc = models.CharField(max_length=20, default="TC 30")

    class Meta:
        unique_together = ("joueur", "date_releve")
        ordering = ["-date_releve", "-puissance_estimee"]


class EvenementAlliance(models.Model):
    TYPES_CHOICES = [
        ("BEAR", "🐻 Chasse à l'Ours (Bear Trap)"),
        ("SANCTUAIRE", "⛩️ Sanctuaire / Forteresse"),
        ("KVK", "👑 KvK / Bataille du Château"),
        ("FONDERIE", "🏭 Bataille de la Fonderie / Canyon"),
        ("AUTRE", "⚔️ Autre Événement d'Alliance"),
    ]

    type_event = models.CharField(max_length=20, choices=TYPES_CHOICES, default="BEAR")
    titre = models.CharField(max_length=120)
    date_event = models.DateField(default=timezone.localdate)
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        ordering = ["-date_event", "-id"]

    @property
    def nb_presents(self):
        return self.participations.filter(statut="PRESENT").count()


class ParticipationMembre(models.Model):
    STATUTS_CHOICES = [
        ("PRESENT", "✅ Présent"),
        ("ABSENT", "❌ Absent"),
        ("EXCUSE", "🟡 Excusé"),
    ]

    evenement = models.ForeignKey(
        EvenementAlliance, on_delete=models.CASCADE, related_name="participations"
    )
    joueur = models.ForeignKey(
        JoueurAlliance,
        on_delete=models.CASCADE,
        related_name="participations_alliance",
        null=True,
    )
    statut = models.CharField(max_length=15, choices=STATUTS_CHOICES, default="ABSENT")
    score_degats = models.BigIntegerField(default=0)
    commentaire = models.CharField(max_length=150, blank=True, default="")

    class Meta:
        unique_together = ("evenement", "joueur")
        ordering = ["joueur__role_alliance", "joueur__pseudo_jeu"]


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def lier_compte_au_roster_alliance(sender, instance, created, **kwargs):
    JoueurAlliance.objects.update_or_create(
        game_id=instance.game_id,
        defaults={
            "compte_utilisateur": instance,
            "pseudo_jeu": instance.pseudo_jeu or instance.game_id,
            "role_alliance": instance.role_alliance,
            "niveau_tc": instance.niveau_tc,
            "actif_dans_alliance": instance.is_active,
        },
    )


class MedailleAlliance(models.Model):
    icone = models.CharField(max_length=10, default="🏅", verbose_name="Icône / Emoji")
    titre = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=250)

    class Meta:
        verbose_name = "Médaille d'Alliance"
        verbose_name_plural = "Médailles d'Alliance"
        ordering = ["titre"]

    def __str__(self):
        return f"{self.icone} {self.titre}"


class AttributionMedaille(models.Model):
    joueur = models.ForeignKey(
        JoueurAlliance, on_delete=models.CASCADE, related_name="medailles_recues"
    )
    medaille = models.ForeignKey(
        MedailleAlliance, on_delete=models.CASCADE, related_name="attributions"
    )
    attribue_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    motif = models.CharField(
        max_length=200, blank=True, default="", verbose_name="Motif / Événement"
    )
    date_attribution = models.DateField(default=timezone.localdate)

    class Meta:
        verbose_name = "Attribution de Médaille"
        verbose_name_plural = "Attributions de Médailles"
        ordering = ["-date_attribution", "-id"]

    def __str__(self):
        return f"{self.medaille} → {self.joueur.pseudo_jeu}"


class ConfigurationServeur(models.Model):
    kingdom_id = models.PositiveIntegerField(
        default=1, help_text="Numéro du royaume (kid)"
    )
    alliance_tag = models.CharField(
        max_length=10,
        default="",
        help_text="Tag exact de l'alliance (sensible à la casse)",
    )
    mightpulse_api_key = models.CharField(
        max_length=120, blank=True, default="", help_text="Clé API MightPulse (kss_...)"
    )
    est_cle_mighty = models.BooleanField(
        default=False, help_text="Cocher si compte Mighty (débloque Events & KvK live)"
    )

    date_ouverture_serveur = models.DateField(default=timezone.localdate)
    decalage_cycle_jours = models.IntegerField(default=0)
    derniere_synchro_utc = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Configuration Serveur & API MightPulse"

    @property
    def age_serveur_jours(self) -> int:
        return max(1, (timezone.localdate() - self.date_ouverture_serveur).days + 1)


class PriseSanctuaire(models.Model):
    TYPES_CHOICES = [
        ("SANCTUAIRE", "⛩️ Sanctuaire"),
        ("FORTERESSE", "🏰 Forteresse"),
    ]

    type_batiment = models.CharField(
        max_length=15, choices=TYPES_CHOICES, default="SANCTUAIRE"
    )
    nom = models.CharField(max_length=100, help_text="Ex: Sanctuaire de Combat #1")
    date_prise = models.DateField(default=timezone.localdate)
    participants = models.ManyToManyField(
        JoueurAlliance,
        blank=True,
        related_name="prises_sanctuaires",
    )
    notes = models.CharField(max_length=200, blank=True, default="")

    class Meta:
        ordering = ["-date_prise", "-id"]
        verbose_name = "Prise de Sanctuaire / Forteresse"
        verbose_name_plural = "Historique des Prises"

    def __str__(self):
        return f"{self.get_type_batiment_display()} — {self.nom} ({self.date_prise.strftime('%d/%m/%Y')})"


class TypeRessourceSanctuaire(models.Model):
    nom = models.CharField(
        max_length=100,
        unique=True,
        help_text="Ex: Coffre Sanctuaire, Coffre Forteresse, Truegold...",
    )
    plafond_par_joueur = models.PositiveIntegerField(
        default=2,
        help_text="Quantité maximale cumulable par joueur sur le cycle en cours",
    )

    class Meta:
        ordering = ["nom"]
        verbose_name = "Type de Ressource (Cap)"
        verbose_name_plural = "Types de Ressources & Caps"

    def __str__(self):
        return f"{self.nom} (Cap : {self.plafond_par_joueur}/joueur)"


class DistributionRessourceSanctuaire(models.Model):
    prise = models.ForeignKey(
        PriseSanctuaire,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="distributions",
    )
    type_ressource = models.ForeignKey(
        TypeRessourceSanctuaire,
        on_delete=models.CASCADE,
        related_name="distributions",
    )
    joueur = models.ForeignKey(
        JoueurAlliance,
        on_delete=models.CASCADE,
        related_name="ressources_sanctuaires_recues",
    )
    quantite = models.PositiveIntegerField(default=0)
    detail_calcul = models.CharField(max_length=120, blank=True, default="")
    cycle_actif = models.BooleanField(default=True)
    date_distribution = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ["-date_distribution", "-id"]
        verbose_name = "Distribution de Ressource"
        verbose_name_plural = "Distributions de Ressources"

    def __str__(self):
        return f"{self.joueur.pseudo_jeu} : +{self.quantite} {self.type_ressource.nom}"


class AliasJoueurAlliance(models.Model):
    joueur = models.ForeignKey(
        JoueurAlliance,
        on_delete=models.CASCADE,
        related_name="aliases_ocr",
    )
    alias = models.CharField(
        max_length=100, unique=True, verbose_name="Pseudo OCR / Ancien pseudo"
    )

    class Meta:
        ordering = ["joueur__pseudo_jeu", "alias"]
        verbose_name = "Alias OCR Joueur"
        verbose_name_plural = "Alias OCR Joueurs"

    def __str__(self):
        return f"{self.alias} → {self.joueur.pseudo_jeu}"


class PlanBearTrap(models.Model):
    nom = models.CharField(max_length=100, default="Plan Officiel Bear Trap")
    largeur_grille = models.PositiveIntegerField(default=44)
    hauteur_grille = models.PositiveIntegerField(default=44)
    origine_x = models.IntegerField(
        default=500, help_text="Coordonnée X en jeu du bord gauche"
    )
    origine_y = models.IntegerField(
        default=500, help_text="Coordonnée Y en jeu du bord haut"
    )
    layout_json = models.JSONField(default=dict, blank=True)
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Plan de placement Bear Trap"
        verbose_name_plural = "Plans de placement Bear Trap"

    def __str__(self):
        return f"{self.nom} ({self.largeur_grille}x{self.hauteur_grille})"

class MiseAJourKingTrack(models.Model):
    titre = models.CharField(
        max_length=150,
        help_text="Ex: KingTrack v2.4 — Système VIP, Drill Camp & Multi-Tiers",
    )
    version = models.CharField(max_length=30, blank=True, default="", help_text="Ex: v2.4")
    date_ouverture_planif = models.DateTimeField(
        help_text="Date/heure à partir de laquelle la notification s'affiche aux utilisateurs"
    )
    date_deploiement = models.DateTimeField(
        help_text="Date/heure prévue de la mise en ligne sur KingTrack"
    )
    resume = models.TextField(help_text="Résumé court affiché dans la bannière de notification")
    nouveautes = models.TextField(help_text="Liste des nouvelles fonctionnalités / améliorations")
    correctifs = models.TextField(blank=True, default="", help_text="Bugs corrigés (optionnel)")
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-date_deploiement"]
        verbose_name = "Mise à jour KingTrack"
        verbose_name_plural = "Mises à jour KingTrack"

    def __str__(self):
        return f"{self.titre} ({self.date_deploiement:%d/%m/%Y %H:%M})"
