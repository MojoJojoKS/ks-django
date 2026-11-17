from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class BatimentJoueur(models.Model):
    joueur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="batiments")
    nom = models.CharField(max_length=100)
    niveau_actuel = models.PositiveIntegerField(default=25)
    niveau_truegold = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("joueur", "nom")


class TroupeJoueur(models.Model):
    joueur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="troupes")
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
    joueur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="config_recherche")
    orientation = models.CharField(max_length=20, choices=ORIENTATIONS_CHOICES, default="COMPTE")
    vitesse_recherche_pct = models.FloatField(default=100.0)
    niveaux_tech_json = models.JSONField(default=dict, blank=True)


class HeroJoueur(models.Model):
    joueur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="heros")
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

    class Meta:
        unique_together = ("joueur", "nom")


class EtatIleJoueur(models.Model):
    joueur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="etat_ile")
    fontaine_niv = models.PositiveIntegerField(default=5)
    essence_stock = models.PositiveIntegerField(default=2000)
    prosperite_jeu = models.PositiveIntegerField(default=0)


class PetJoueur(models.Model):
    joueur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pets")
    pet_id = models.CharField(max_length=60)
    nom_fr = models.CharField(max_length=80)
    generation = models.PositiveIntegerField(default=1)
    debloque = models.BooleanField(default=True)
    niveau_actuel = models.PositiveIntegerField(default=1)
    palier_avancement = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("joueur", "pet_id")


class ExpertJoueur(models.Model):
    joueur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="experts")
    expert_id = models.CharField(max_length=60)
    nom = models.CharField(max_length=80)
    debloque = models.BooleanField(default=False)
    niveau_affinite = models.PositiveIntegerField(default=1)
    skill_1_niv = models.PositiveIntegerField(default=1)
    skill_2_niv = models.PositiveIntegerField(default=1)
    skill_3_niv = models.PositiveIntegerField(default=1)
    skill_4_niv = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("joueur", "expert_id")


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def init_progression_joueur(sender, instance, created, **kwargs):
    if not created:
        return
    BatimentJoueur.objects.bulk_create([
        BatimentJoueur(joueur=instance, nom=b)
        for b in ["Centre-Ville (Town Center)", "Ambassade", "Camp d'Infanterie", "Camp de Cavalerie", "Camp d'Archers", "Centre de Commandement", "Académie", "Infirmerie"]
    ])
    TroupeJoueur.objects.bulk_create([TroupeJoueur(joueur=instance, classe=c) for c in ["Infanterie", "Cavalerie", "Archers"]])
    OrientationRechercheJoueur.objects.create(joueur=instance)
    EtatIleJoueur.objects.create(joueur=instance)