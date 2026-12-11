from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class BatimentJoueur(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="batiments"
    )
    nom = models.CharField(max_length=100)
    niveau_actuel = models.PositiveIntegerField(default=25)
    niveau_truegold = models.PositiveIntegerField(default=0)
    sous_palier_tg = models.PositiveIntegerField(default=0)  # 0 à 4 (5 sous-paliers par niveau TG)

    class Meta:
        unique_together = ("joueur", "nom")



class TroupeJoueur(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="troupes"
    )
    classe = models.CharField(max_length=50)
    tier_actuel = models.CharField(max_length=10, default="T9")
    effectif_total = models.PositiveIntegerField(default=100000)
    qte_a_promouvoir = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("joueur", "classe")


class OrientationRechercheJoueur(models.Model):
    ORIENTATIONS_CHOICES = [
        ("COMPTE", "⚡ Optimisation Compte (Vitesse Recherche & Construction)"),
        ("ECONOMIE", "🌾 Ressources & Expansion"),
        ("MILITAIRE", "⚔️ Militaire / Combat"),
    ]
    joueur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="config_recherche",
    )
    orientation = models.CharField(
        max_length=20, choices=ORIENTATIONS_CHOICES, default="COMPTE"
    )
    vitesse_recherche_pct = models.FloatField(default=100.0)
    niveaux_tech_json = models.JSONField(default=dict, blank=True)


class HeroJoueur(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="heros"
    )
    nom = models.CharField(max_length=80)
    generation = models.PositiveIntegerField(default=1)
    classe = models.CharField(max_length=20, default="Infanterie")
    actif = models.BooleanField(default=True)
    etoiles = models.FloatField(default=3.0)
    niveau = models.PositiveIntegerField(default=60)
    equipement_exclusif = models.PositiveIntegerField(default=0)
    score_front = models.PositiveIntegerField(default=50)
    score_back = models.PositiveIntegerField(default=50)
    score_conquete = models.PositiveIntegerField(default=50)
    score_rallye = models.PositiveIntegerField(default=50)
    equipement_exclusif = models.PositiveIntegerField(default=0)
    eclats_specifiques = models.PositiveIntegerField(
        default=0,
        help_text="Éclats nominatifs propres à ce héros (complétés par les éclats génériques de sa rareté).",
    )
    widgets_specifiques = models.PositiveIntegerField(
        default=0,
        help_text="Widgets nominatifs propres à ce héros (complétés par les Coffres de Widgets génériques).",
    )


    class Meta:
        unique_together = ("joueur", "nom")


class EtatIleJoueur(models.Model):
    joueur = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="etat_ile"
    )
    fontaine_niv = models.PositiveIntegerField(default=5)
    essence_stock = models.PositiveIntegerField(default=2000)
    prosperite_jeu = models.PositiveIntegerField(default=0)


class PetJoueur(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pets"
    )
    pet_id = models.CharField(max_length=60)
    nom_fr = models.CharField(max_length=80)
    generation = models.PositiveIntegerField(default=1)
    debloque = models.BooleanField(default=True)
    niveau_actuel = models.PositiveIntegerField(default=1)
    palier_avancement = models.PositiveIntegerField(default=0)
    raffinage_json = models.JSONField(default=dict, blank=True)

    class Meta:
        unique_together = ("joueur", "pet_id")


class ExpertJoueur(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="experts"
    )
    expert_id = models.CharField(max_length=60)
    nom = models.CharField(max_length=80)
    debloque = models.BooleanField(default=False)
    niveau_affinite = models.PositiveIntegerField(default=1)
    skill_1_niv = models.PositiveIntegerField(default=1)
    skill_2_niv = models.PositiveIntegerField(default=1)
    skill_3_niv = models.PositiveIntegerField(default=1)
    skill_4_niv = models.PositiveIntegerField(default=1)
    skill_1_xp = models.PositiveIntegerField(default=0)
    skill_2_xp = models.PositiveIntegerField(default=0)
    skill_3_xp = models.PositiveIntegerField(default=0)
    skill_4_xp = models.PositiveIntegerField(default=0)

    emblemes_specifiques = models.PositiveIntegerField(
        default=0,
        help_text="Emblèmes d'affinité propres à ce Maître (complétés par les Emblèmes Génériques).",
    )

    class Meta:
        unique_together = ("joueur", "expert_id")


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def init_progression_joueur(sender, instance, created, **kwargs):
    if not created:
        return
    BatimentJoueur.objects.bulk_create(
        [
            BatimentJoueur(joueur=instance, nom=b)
            for b in [
                "Centre-Ville (Town Center)",
                "Ambassade",
                "Camp d'Infanterie",
                "Camp de Cavalerie",
                "Camp d'Archers",
                "Centre de Commandement",
                "Académie",
                "Infirmerie",
            ]
        ]
    )
    TroupeJoueur.objects.bulk_create(
        [
            TroupeJoueur(joueur=instance, classe=c)
            for c in ["Infanterie", "Cavalerie", "Archers"]
        ]
    )
    OrientationRechercheJoueur.objects.create(joueur=instance)
    EtatIleJoueur.objects.create(joueur=instance)


class RelevePuissanceJoueur(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="releves_puissance",
    )
    date_releve = models.DateField(default=timezone.localdate)
    master_power = models.BigIntegerField(default=0)
    pet_power = models.BigIntegerField(default=0)
    hero_gear_power = models.BigIntegerField(default=0)
    building_power = models.BigIntegerField(default=0)
    hero_power = models.BigIntegerField(default=0)
    tech_power = models.BigIntegerField(default=0)
    governor_gear = models.BigIntegerField(default=0)
    governor_charm = models.BigIntegerField(default=0)
    troop_power = models.BigIntegerField(default=0)

    class Meta:
        unique_together = ("joueur", "date_releve")
        ordering = ["-date_releve"]

    def as_dict(self) -> dict[str, int]:
        return {
            "master_power": self.master_power,
            "pet_power": self.pet_power,
            "hero_gear_power": self.hero_gear_power,
            "building_power": self.building_power,
            "hero_power": self.hero_power,
            "tech_power": self.tech_power,
            "governor_gear": self.governor_gear,
            "governor_charm": self.governor_charm,
            "troop_power": self.troop_power,
        }


class SeuilServeurPilier(models.Model):
    pilier = models.CharField(max_length=50, unique=True)
    seuil_s = models.BigIntegerField(default=0)


class RoutineQuotidienneJoueur(models.Model):
    MODES_CHOICES = [
        ("EXPRESS", "⚡ Express (10 min — Journée chargée)"),
        ("STANDARD", "🌱 Standard F2P (30 min — Routine complète)"),
        ("COMPETITIF", "⚔️ Compétitif / Événement (KvK · Strongest Governor)"),
    ]
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="routines_quotidiennes",
    )
    date_utc = models.DateField()
    mode_routine = models.CharField(
        max_length=20, choices=MODES_CHOICES, default="STANDARD"
    )
    taches_cochees_json = models.JSONField(default=list, blank=True)

    class Meta:
        unique_together = ("joueur", "date_utc")
        ordering = ["-date_utc"]


class EtatAcademieJoueur(models.Model):
    ANGLES_CHOICES = [
        (
            "CROISSANCE_VITESSE",
            "🚀 Croissance & Vitesse (Rush Académie / Construction)",
        ),
        ("EQUILIBRE", "⚖️ Équilibré (Vitesse + Économie + Combat)"),
        ("COMBAT_RALLYE", "⚔️ Combat & Rallye (Capacité Marche, Létalité & Santé)"),
        ("ECONOMIE_RECOLTE", "🌾 Économie & Récolte (Or & Ressources)"),
    ]

    joueur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="etat_academie",
    )
    niveau_academie = models.PositiveIntegerField(default=25)
    bonus_vitesse_pct = models.FloatField(default=110.0)
    angle_recherche = models.CharField(
        max_length=30, choices=ANGLES_CHOICES, default="CROISSANCE_VITESSE"
    )
    arbres_cibles_json = models.JSONField(
        default=list, blank=True
    )  # ["GROWTH", "ECONOMY", "BATTLE"]
    prio_vitesse_recherche = models.BooleanField(default=True)
    prio_vitesse_construction = models.BooleanField(default=True)
    mode_kvk = models.BooleanField(default=False)
    limiter_par_ressources = models.BooleanField(default=False)
    auto_prerequis = models.BooleanField(default=True)
    niveaux_tech_json = models.JSONField(
        default=dict, blank=True
    )  # {"g_tooling_1": 3, ...}

    def __str__(self):
        return f"Académie {self.joueur} (Acad. {self.niveau_academie})"
