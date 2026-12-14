from django.conf import settings
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.progression.models import RoutineQuotidienneJoueur


class MembreAllianceManager(BaseUserManager):
    def create_user(self, game_id, password=None, **extra_fields):
        if not game_id:
            raise ValueError("Le GameID est obligatoire pour créer un compte.")
        game_id = str(game_id).strip()
        user = self.model(game_id=game_id, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, game_id, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role_alliance", "R5")
        return self.create_user(game_id, password, **extra_fields)


class MembreAlliance(AbstractBaseUser, PermissionsMixin):
    ROLES_CHOICES = [
        ("R5", "R5 — Chef d'Alliance"),
        ("R4", "R4 — Officier"),
        ("R3", "R3 — Vétéran"),
        ("R2", "R2 — Membre"),
        ("R1", "R1 — Recrue"),
    ]

    game_id = models.CharField(max_length=30, unique=True, verbose_name="Game ID")
    pseudo_jeu = models.CharField(
        max_length=80, blank=True, default="", verbose_name="Pseudo en jeu"
    )
    role_alliance = models.CharField(max_length=5, choices=ROLES_CHOICES, default="R2")
    tag_alliance = models.CharField(max_length=15, default="CNW")
    serveur_id = models.PositiveIntegerField(default=1)
    niveau_tc = models.CharField(max_length=20, default="TC 30")

    ratio_infanterie = models.PositiveIntegerField(default=50)
    ratio_cavalerie = models.PositiveIntegerField(default=20)
    ratio_archers = models.PositiveIntegerField(default=30)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    deux_files_construction = models.BooleanField(
        default=False,
        verbose_name="2e File de Construction active",
    )
    
    bonus_vitesse_construction = models.FloatField(
        default=120.0,
        verbose_name="Bonus Vitesse Construction (%)",
    )

    mightpulse_api_key = models.CharField(
        max_length=120,
        blank=True,
        default="",
        help_text="Clé API personnelle MightPulse (kss_...) pour synchroniser votre compte sans consommer le quota de l'alliance.",
    )
    puissance_totale = models.BigIntegerField(
        default=0,
        verbose_name="Puissance totale",
    )
    derniere_maj_hebdo = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Dernière mise à jour hebdomadaire",
    )
    etape_wizard_en_cours = models.CharField(
        max_length=30,
        blank=True,
        default="",
        verbose_name="Étape du tunnel en cours",
    )



    objects = MembreAllianceManager()

    USERNAME_FIELD = "game_id"
    REQUIRED_FIELDS = ["pseudo_jeu"]

    class Meta:
        verbose_name = "Membre de l'Alliance"
        verbose_name_plural = "Membres de l'Alliance"
        ordering = ["role_alliance", "pseudo_jeu", "game_id"]

    def __str__(self):
        nom = self.pseudo_jeu or self.game_id
        return f"[{self.tag_alliance}] {nom} (ID: {self.game_id})"


class ReferentielItem(models.Model):
    item_id = models.CharField(max_length=80, primary_key=True)
    nom_fr = models.CharField(max_length=150)
    categorie = models.CharField(max_length=80, default="Ressources")
    valeur_gemmes = models.FloatField(default=0.0)
    item_inventaire_lie = models.CharField(max_length=150, blank=True, default="")
    multiplicateur_inventaire = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["categorie", "nom_fr"]

    def __str__(self):
        return f"{self.nom_fr} ({self.item_id})"


class InventaireItem(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="inventaire_items",
    )
    item = models.CharField(max_length=150)
    categorie = models.CharField(max_length=80, default="Général")
    stock_actuel = models.BigIntegerField(default=0)
    mis_a_jour_le = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("joueur", "item")
        ordering = ["categorie", "item"]

    def __str__(self):
        return f"{self.joueur.game_id} — {self.item} : {self.stock_actuel:,}"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def creer_inventaire_initial(sender, instance, created, **kwargs):
    if not created:
        return
    items_initiaux = [
        ("Accélérateurs Universels (min)", "Accélérateurs"),
        ("Accélérateurs Construction (min)", "Accélérateurs"),
        ("Accélérateurs Recherche (min)", "Accélérateurs"),
        ("Accélérateurs Entraînement (min)", "Accélérateurs"),
        ("Truegold (Or Pur)", "Bâtiments & Truegold"),
        ("Satin (Matériau Équipement)", "Équipement Gouverneur"),
        ("Fils Dorés (Gilded Threads)", "Équipement Gouverneur"),
        ("Visions d'Artisan (Artisan's Vision)", "Équipement Gouverneur"),
        ("Charm Guide (Guide de Charme)", "Charmes Gouverneur"),
        ("Charm Design (Plan de Charme)", "Charmes Gouverneur"),
        ("Charm Secret (Joyau de Charme)", "Charmes Gouverneur"),
        ("Forgehammer (Marteau de Forge)", "Équipement Héros"),
        ("EXP d'Équipement Héros (Points)", "Équipement Héros"),
        ("Coffres Équipement Mythique Héros", "Équipement Héros"),
        ("Mithril (Ascension Red Gear)", "Équipement Héros"),
        ("Éclats Héros Mythique (Or)", "Héros"),
        ("Éclats Héros Épique (Violet)", "Héros"),
        ("Gemmes (Hero Roulette - 1500/tirage)", "Gemmes"),
        ("Nourriture de Familier (Pet Food)", "Familiers (Pets)"),
        ("Manuels de Croissance Pet (Growth Manual)", "Familiers (Pets)"),
        ("Potions Nutritives Pet (Nutrient Potion)", "Familiers (Pets)"),
        ("Médaillons de Promotion Pet (Promotion Medallion)", "Familiers (Pets)"),
        ("Manuscrits d'Expert (Manuscripts)", "Experts / Maîtres"),
        ("EXP Compétence Expert", "Experts / Maîtres"),
        ("Emblèmes d'Affinité Expert", "Experts / Maîtres"),
    ]
    InventaireItem.objects.bulk_create(
        [
            InventaireItem(joueur=instance, item=nom, categorie=cat, stock_actuel=0)
            for nom, cat in items_initiaux
        ]
    )


class PreferenceRoutineJoueur(models.Model):
    joueur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="preference_routine",
    )
    age_serveur = models.PositiveIntegerField(default=1)
    mode_routine_defaut = models.CharField(
        max_length=20,
        choices=RoutineQuotidienneJoueur.MODES_CHOICES,
        default="STANDARD",
    )


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def creer_inventaire_initial(sender, instance, created, **kwargs):
    if not created:
        return
    PreferenceRoutineJoueur.objects.get_or_create(joueur=instance)
    # ... votre code existant pour items_initiaux ...


from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver


class HistoriqueStockRessource(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="historique_stocks",
    )
    item = models.CharField(max_length=150)
    stock_avant = models.BigIntegerField(default=0)
    stock_apres = models.BigIntegerField(default=0)
    delta = models.BigIntegerField(default=0)
    motif = models.CharField(max_length=100, blank=True, default="Relevé inventaire")
    date_releve = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_releve"]

    def __str__(self):
        signe = "+" if self.delta >= 0 else ""
        return f"{self.item} : {signe}{self.delta} ({self.date_releve:%d/%m %H:%M})"


@receiver(pre_save, sender=InventaireItem)
def tracer_variation_inventaire_save(sender, instance, **kwargs):
    if not instance.pk:
        return
    ancien = InventaireItem.objects.filter(pk=instance.pk).only("stock_actuel").first()
    if ancien and int(ancien.stock_actuel) != int(instance.stock_actuel):
        diff = int(instance.stock_actuel) - int(ancien.stock_actuel)
        HistoriqueStockRessource.objects.create(
            joueur=instance.joueur,
            item=instance.item,
            stock_avant=ancien.stock_actuel,
            stock_apres=instance.stock_actuel,
            delta=diff,
            motif="Mise à jour auto",
        )

class EtatVIPJoueur(models.Model):
    joueur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="etat_vip",
    )
    niveau_vip = models.PositiveIntegerField(default=1)
    xp_vip_actuelle = models.PositiveIntegerField(default=0)
    jours_consecutifs = models.PositiveIntegerField(default=1)
    coffre_reclame_date = models.DateField(null=True, blank=True)
    connexion_reclamee_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"VIP {self.niveau_vip} — {self.joueur}"
