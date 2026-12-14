from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from core.db import lundi_de_la_semaine


class PieceGovGear(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="gov_gear"
    )
    piece = models.CharField(max_length=40)
    classe = models.CharField(max_length=30)
    palier_actuel = models.CharField(max_length=40, default="Purple 0★")

    class Meta:
        unique_together = ("joueur", "piece")


class QuotaEchangeGovGear(models.Model):
    joueur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quotas_gov_gear",
    )
    semaine_lundi = models.DateField(default=lundi_de_la_semaine)
    q100_sat_vis = models.PositiveIntegerField(default=20)
    q100_fil_vis = models.PositiveIntegerField(default=20)
    q100_sat_fil = models.PositiveIntegerField(default=20)
    q50_sat_vis = models.PositiveIntegerField(default=20)
    q50_fil_vis = models.PositiveIntegerField(default=20)
    q50_sat_fil = models.PositiveIntegerField(default=20)
    autoriser_echange_100 = models.BooleanField(default=True)
    autoriser_urgence_50 = models.BooleanField(default=False)


class CharmeGovGear(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="charmes"
    )
    piece = models.CharField(max_length=40)
    classe = models.CharField(max_length=30)
    slot_num = models.PositiveIntegerField()
    niveau = models.PositiveIntegerField(default=3)

    class Meta:
        unique_together = ("joueur", "piece", "slot_num")


class PieceHeroGear(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="hero_gear"
    )
    classe = models.CharField(max_length=30)
    piece = models.CharField(max_length=40)
    stat_type = models.CharField(max_length=40)
    rarete = models.CharField(max_length=20, default="Mythique")
    niveau_amelioration = models.PositiveIntegerField(default=40)
    niveau_forge = models.PositiveIntegerField(default=2)
    hero_porteur = models.CharField(max_length=80, blank=True, default="")

    class Meta:
        unique_together = ("joueur", "classe", "piece")


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def init_gear_joueur(sender, instance, created, **kwargs):
    if not created:
        return
    pieces_liste = [
        ("Casque", "Cavalerie"),
        ("Médaillon", "Cavalerie"),
        ("Manteau", "Infanterie"),
        ("Pantalon", "Infanterie"),
        ("Anneau", "Archers"),
        ("Sceptre", "Archers"),
    ]

    PieceGovGear.objects.bulk_create(
        [PieceGovGear(joueur=instance, piece=pc, classe=cl) for pc, cl in pieces_liste]
    )
    QuotaEchangeGovGear.objects.create(joueur=instance)
    CharmeGovGear.objects.bulk_create(
        [
            CharmeGovGear(joueur=instance, piece=pc, classe=cl, slot_num=sl)
            for pc, cl in pieces_liste
            for sl in (1, 2, 3)
        ]
    )
    sets_hero = [
        ("Infanterie", "Gants", "Défense"),
        ("Infanterie", "Bottes", "Défense"),
        ("Infanterie", "Casque", "Attaque"),
        ("Infanterie", "Plastron", "Attaque"),
        ("Archers", "Casque", "Attaque"),
        ("Archers", "Plastron", "Attaque"),
        ("Archers", "Gants", "Défense"),
        ("Archers", "Bottes", "Défense"),
        ("Cavalerie", "Casque", "Attaque"),
        ("Cavalerie", "Plastron", "Attaque"),
        ("Cavalerie", "Gants", "Défense"),
        ("Cavalerie", "Bottes", "Défense"),
    ]
    PieceHeroGear.objects.bulk_create(
        [
            PieceHeroGear(joueur=instance, classe=cl, piece=pc, stat_type=st)
            for cl, pc, st in sets_hero
        ]
    )
