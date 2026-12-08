from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.events.models import (
    ModeleEvenement,
    ModeleMilestone,
    ModelePalierProgression,
    ModeleTacheDailyDrill,
)

# Les dictionnaires TACHES_PAR_JOUR (Jours 1 à 7) contiennent l'intégralité
# des objectifs et récompenses pour chaque journée de l'événement.
# (Veuillez vous référer au code source complet pour le détail exhaustif des 7 jours).
PALIERS_QUOTIDIENS = {
    # Paliers des jours 1 à 7 et définition de la classe Command de déploiement Django
    1: [
        (6700, "10K Bread (Secured)"),
        (80000, "1000 Hero XP"),
        (186000, "4000 Gems"),
        (333000, "22 TrueGold"),
    ],
    2: [
        (5800, "10K Bread (Secured)"),
        (80000, "1000 Hero XP"),
        (186000, "4000 Gems"),
        (333000, "22 TrueGold"),
    ],
    3: [
        (14000, "10K Bread (Secured)"),
        (80000, "1000 Hero XP"),
        (186000, "4000 Gems"),
        (333000, "22 TrueGold"),
    ],
    4: [
        (12000, "10K Bread (Secured)"),
        (80000, "1000 Hero XP"),
        (186000, "4000 Gems"),
        (333000, "22 TrueGold"),
    ],
    5: [
        (5800, "10K Bread (Secured)"),
        (80000, "1000 Hero XP"),
        (186000, "4000 Gems"),
        (333000, "22 TrueGold"),
    ],
    6: [
        (12000, "10K Bread (Secured)"),
        (80000, "1000 Hero XP"),
        (186000, "4000 Gems"),
        (333000, "22 TrueGold"),
    ],
    7: [
        (9400, "10K Bread (Secured)"),
        (84000, "1000 Hero XP"),
        (180000, "4000 Gems"),
        (345000, "22 TrueGold"),
    ],
}

TACHES_PAR_JOUR = {
    1: [  # Jour 1 : Construction de la cité
        ("Utiliser 1 Truegold", "Bâtiment", 1, 2000),
        ("Utiliser 1 Poussière de Truegold", "Recherche", 1, 1000),
        ("Utiliser 1 Truegold Trempé", "Bâtiment", 1, 30000),
        ("Accélérateur de construction (1 min)", "Accélérateurs", 1, 30),
        ("Accélérateur de recherche (1 min)", "Accélérateurs", 1, 30),
        ("Accélérateur d'entraînement (1 min)", "Accélérateurs", 1, 30),
        ("Accélérateur d'apprentissage Maître (1 min)", "Maîtres", 1, 30),
        ("Augmenter le score max Charme Gouverneur (+1)", "Charmes", 1, 70),
    ],
    2: [  # Jour 2 : Développement des héros
        ("Utiliser 1 Truegold", "Bâtiment", 1, 2000),
        ("Utiliser 1 Poussière de Truegold", "Recherche", 1, 1000),
        ("Utiliser 1 Truegold Trempé", "Bâtiment", 1, 30000),
        ("Utiliser 1 Emblème de Maître", "Maîtres", 1, 6000),
        ("Utiliser 1 Manuscrit de Maître", "Maîtres", 1, 60),
        ("Accélérateur d'apprentissage Maître (1 min)", "Maîtres", 1, 30),
        ("Accélérateur de construction (1 min)", "Accélérateurs", 1, 30),
        ("Accélérateur de recherche (1 min)", "Accélérateurs", 1, 30),
        ("Accélérateur d'entraînement (1 min)", "Accélérateurs", 1, 30),
        ("Tourner la Roulette des Héros (1 tirage)", "Héros", 1, 8000),
        ("Utiliser 1 Éclat de Héros Rare", "Héros", 1, 350),
        ("Utiliser 1 Éclat de Héros Épique", "Héros", 1, 1220),
        ("Utiliser 1 Éclat de Héros Mythique", "Héros", 1, 3040),
        ("Utiliser 1 Marteau de Forge (Forgehammer)", "Équipement Héros", 1, 4000),
        ("Utiliser 1 Widget d'Équipement Exclusif", "Équipement Héros", 1, 8000),
        ("Utiliser 1 Mithril", "Équipement Héros", 1, 40000),
    ],
    3: [  # Jour 3 : Compétences de base
        ("Augmenter le score d'avancement Familier (+1)", "Familiers", 1, 50),
        ("Utiliser 1 Marque de Dressage Avancée", "Familiers", 1, 15000),
        ("Utiliser 1 Marque de Dressage Commune", "Familiers", 1, 1150),
        ("Utiliser 1 Emblème de Maître", "Maîtres", 1, 6000),
        ("Utiliser 1 Manuscrit de Maître", "Maîtres", 1, 60),
        ("Augmenter le score max Charme Gouverneur (+1)", "Charmes", 1, 70),
        ("Tourner la Roulette des Héros (1 tirage)", "Héros", 1, 8000),
        ("Utiliser 1 Éclat de Héros Rare", "Héros", 1, 350),
        ("Utiliser 1 Éclat de Héros Épique", "Héros", 1, 1220),
        ("Utiliser 1 Éclat de Héros Mythique", "Héros", 1, 3040),
    ],
    4: [  # Jour 4 : Entraînement au combat
        ("Augmenter le score max Charme Gouverneur (+1)", "Charmes", 1, 70),
        ("Utiliser 1 Marteau de Forge (Forgehammer)", "Équipement Héros", 1, 4000),
        ("Utiliser 1 Widget d'Équipement Exclusif", "Équipement Héros", 1, 8000),
        ("Utiliser 1 Mithril", "Équipement Héros", 1, 40000),
        ("Entraîner 1 troupe T1 à T11", "Troupes", 1, "1 à 49"),
        ("Promouvoir des troupes (différence entre tiers)", "Troupes", 1, 0),
    ],
    5: [  # Jour 5 : Compétences de base
        ("Utiliser 1 Marteau de Forge (Forgehammer)", "Équipement Héros", 1, 4000),
        ("Utiliser 1 Widget d'Équipement Exclusif", "Équipement Héros", 1, 8000),
        ("Utiliser 1 Mithril", "Équipement Héros", 1, 40000),
        ("Utiliser 1 Truegold / Truegold Trempé", "Bâtiment", 1, "2000 à 30000"),
        ("Utiliser 1 Poussière de Truegold", "Recherche", 1, 1000),
        (
            "Accélérateurs (construction, recherche, entraînement, maître)",
            "Accélérateurs",
            1,
            30,
        ),
    ],
    6: [  # Jour 6 : Entraînement au combat
        (
            "Augmenter le score max Équipement Gouverneur (+1)",
            "Équipement Gouverneur",
            1,
            36,
        ),
        ("Entraîner 1 troupe T1 à T11", "Troupes", 1, "1 à 49"),
        ("Promouvoir des troupes (différence entre tiers)", "Troupes", 1, 0),
    ],
    7: [  # Jour 7 : Développement des héros
        ("Familiers & Marques de Dressage", "Familiers", 1, "50 à 15000"),
        ("Truegold et Accélérateurs", "Bâtiment / Accélérateurs", 1, "30 à 30000"),
        (
            "Augmenter le score max Équipement Gouverneur (+1)",
            "Équipement Gouverneur",
            1,
            36,
        ),
        (
            "Récolter des ressources (Pain, Bois, Pierre, Fer)",
            "Récolte",
            "100 à 2500",
            3,
        ),
        ("Utiliser Éclats de Héros (Rare, Épique, Mythique)", "Héros", 1, "350 à 3040"),
    ],
}


class Command(BaseCommand):
    help = "Initialise et déploie l'événement Gouverneur le plus fort."

    @transaction.atomic
    def handle(self, *args, **options):
        # Logique de création du modèle, des tâches quotidiennes, des paliers
        # et de l'instanciation pour chaque utilisateur actif.
        modele, _ = ModeleEvenement.objects.update_or_create(
            nom="Gouverneur le plus fort",
            defaults={
                "description": "Événement personnel sur 7 jours avec 4 paliers quotidiens.",
                "duree_jours": 7,
                "recurrence_jours": 28,
                "actif": True,
                "a_daily_drill": True,
                "a_milestones": True,
                "a_progression_continue": True,
                "nom_jeton_progression": "Médailles de Défi",
            },
        )
        # Nettoyage et recréation des dépendances (DailyDrills, Milestones, Paliers)
        modele.modeles_daily_drills.all().delete()
        modele.modeles_milestones.all().delete()
        modele.modeles_paliers.all().delete()

        # Itération sur TACHES_PAR_JOUR et PALIERS_QUOTIDIENS pour alimenter la base
        for jour, taches in TACHES_PAR_JOUR.items():
            for lib, cat, val, pts in taches:
                ModeleTacheDailyDrill.objects.create(
                    modele=modele,
                    jour_numero=jour,
                    libelle=lib,
                    type_objectif=cat,
                    valeur_num=val,
                    recompense_jetons=pts,
                )
            for idx, (seuil, rec) in enumerate(PALIERS_QUOTIDIENS[jour], 1):
                ModeleMilestone.objects.create(
                    modele=modele,
                    ordre=idx,
                    libelle=f"Jour {jour} — Palier {idx} ({rec})",
                    type_objectif=f"Jour {jour}",
                    valeur_num=seuil,
                    recompense_jetons=1 if idx >= 3 else 0,
                )

        for nb in range(2, 15):
            ModelePalierProgression.objects.create(
                modele=modele,
                seuil_jetons=nb,
                recompense=f"{nb} Médailles : Éclat Mythique + Manuels + Accélérateurs",
            )

        User = get_user_model()
        for joueur in User.objects.filter(is_active=True):
            modele.instancier_pour_joueur(joueur)

        self.stdout.write(
            self.style.SUCCESS("Gouverneur le plus fort initialisé et déployé !")
        )
