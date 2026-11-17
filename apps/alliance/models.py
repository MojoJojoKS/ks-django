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
    joueur = models.ForeignKey(JoueurAlliance, on_delete=models.CASCADE, related_name="releves_puissance", null=True)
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
    cree_par = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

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

    evenement = models.ForeignKey(EvenementAlliance, on_delete=models.CASCADE, related_name="participations")
    joueur = models.ForeignKey(JoueurAlliance, on_delete=models.CASCADE, related_name="participations_alliance", null=True)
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
