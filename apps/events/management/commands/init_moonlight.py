from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from apps.events.models import (
    ArticleBoutiqueEvenement,
    CaseGrille,
    GrilleEvenement,
    ModeleEvenement,
    ModeleMilestone,
    ModelePalierProgression,
    ModeleTacheDailyDrill,
)

# 7-day Daily Drills (Governor of the Moon + Lanterns Aglow daily missions)
MOONLIGHT_TASKS = {
    1: [
        ("Se connecter et réclamer le bonus quotidien", "Connexion", 1, 500),
        ("Lancer une lanterne à souhait (Myriad Lantern)", "Lanterne", 1, 2000),
        ("Utiliser 1 Truegold", "Bâtiment", 1, 2000),
        ("Accélérateurs de construction (1 min)", "Accélérateurs", 1, 30),
        ("Participer au défi Pitch-Pot (1 essai)", "Mini-jeu", 1, 1500),
    ],
    2: [
        ("Lancer une lanterne à souhait (Myriad Lantern)", "Lanterne", 1, 2000),
        ("Utiliser 1 Éclat de Héros Mythique", "Héros", 1, 3040),
        ("Utiliser 1 Marteau de Forge (Forgehammer)", "Équipement Héros", 1, 4000),
        ("Accélérateurs de recherche (1 min)", "Accélérateurs", 1, 30),
    ],
    3: [
        ("Lancer une lanterne à souhait (Myriad Lantern)", "Lanterne", 1, 2000),
        ("Chasser des bêtes / rallier des terreurs polaires", "PVE", 1, 800),
        ("Augmenter le score d'avancement Familier (+1)", "Familiers", 1, 50),
        ("Augmenter le score Charme Gouverneur (+1)", "Charmes", 1, 70),
    ],
    4: [
        ("Lancer une lanterne à souhait (Myriad Lantern)", "Lanterne", 1, 2000),
        ("Entraîner ou promouvoir des troupes", "Troupes", 1, 35),
        ("Utiliser 1 Mithril", "Équipement Héros", 1, 40000),
    ],
    5: [
        ("Lancer une lanterne à souhait (Myriad Lantern)", "Lanterne", 1, 2000),
        ("Récolter des ressources sur la carte", "Récolte", 1000, 10),
        ("Dépenser des Gemmes (par tranche de 100)", "Gemmes", 100, 150),
    ],
    6: [
        ("Lancer une lanterne à souhait (Myriad Lantern)", "Lanterne", 1, 2000),
        (
            "Augmenter le score Équipement Gouverneur (+1)",
            "Équipement Gouverneur",
            1,
            36,
        ),
        ("Entraîner des troupes de haut niveau", "Troupes", 1, 40),
    ],
    7: [
        ("Lancer une lanterne à souhait (Myriad Lantern)", "Lanterne", 1, 2000),
        ("Compléter la grille Symphony of Fame", "Grille", 1, 10000),
        ("Dépenser les Mooncakes dans la Boutique Clair de Lune", "Boutique", 1, 500),
    ],
}

# 3x5 Symphony of Fame Grid Missions (Row, Col, Label, Category, Target, Lantern Reward)
SYMPHONY_GRID_CELLS = [
    (1, 1, "Connexion 3 jours", "Connexion", 3, 2),
    (1, 2, "Chasser 15 bêtes", "PVE", 15, 2),
    (1, 3, "Récolter 5M ressources", "Récolte", 5000000, 2),
    (1, 4, "300 min d'accélérateurs", "Accélérateurs", 300, 3),
    (1, 5, "Aider l'alliance 30 fois", "Alliance", 30, 2),
    (2, 1, "Dépenser 5 000 Gemmes", "Gemmes", 5000, 3),
    (2, 2, "Entraîner 5 000 troupes", "Troupes", 5000, 3),
    (2, 3, "5 rallyes Terreur Polaire", "PVE", 5, 3),
    (2, 4, "Utiliser 20 Truegold", "Bâtiment", 20, 4),
    (2, 5, "10 éclats de héros", "Héros", 10, 3),
    (3, 1, "Jouer 5 fois au Pitch-Pot", "Mini-jeu", 5, 2),
    (3, 2, "Lancer 10 Lanternes", "Lanterne", 10, 4),
    (3, 3, "Améliorer 3 charmes", "Charmes", 3, 3),
    (3, 4, "Dons tech alliance x20", "Alliance", 20, 2),
    (3, 5, "600 min d'accélérateurs", "Accélérateurs", 600, 4),
]

# Moonlight Shop Items (Name, Linked Inventory Item, Qty per purchase, Mooncake Cost, Limit)
MOONLIGHT_SHOP_ITEMS = [
    ("Truegold (Or Pur) × 10", "Truegold (Or Pur)", 10, 120, 20),
    ("Mithril × 1", "Mithril (Ascension Red Gear)", 1, 450, 10),
    ("Marteau de Forge × 5", "Forgehammer (Marteau de Forge)", 5, 150, 15),
    ("Éclat Héros Mythique × 5", "Éclats Héros Mythique (Or)", 5, 200, 12),
    ("Vision d'Artisan × 10", "Visions d'Artisan (Artisan's Vision)", 10, 180, 10),
    ("Accélérateur Universel 1h × 5", "Accélérateurs Universels (min)", 300, 80, 25),
]


class Command(BaseCommand):
    help = "Initialise et déploie l'événement Moonlit Celebration (Clair de Lune)."

    @transaction.atomic
    def handle(self, *args, **options):
        modele, _ = ModeleEvenement.objects.update_or_create(
            nom="Moonlit Celebration (Clair de Lune)",
            defaults={
                "description": "Festival de 7 jours regroupant Myriad Lantern, Symphony of Fame, Governor of the Moon et la Boutique Clair de Lune.",
                "duree_jours": 7,
                "recurrence_jours": 0,  # Événement saisonnier (mettre 365 si annuel)
                "prochaine_date_debut": timezone.localdate(),
                "actif": True,
                "a_grille": True,
                "a_milestones": True,
                "a_daily_drill": True,
                "a_progression_continue": True,
                "a_boutique": True,
                "nom_jeton_progression": "Lanternes à Souhait (Wisher's Lanterns)",
                "nom_monnaie_boutique": "Mooncakes (Gâteaux de Lune)",
            },
        )

        # Nettoyage des sous-éléments du gabarit
        modele.modeles_daily_drills.all().delete()
        modele.modeles_milestones.all().delete()
        modele.modeles_paliers.all().delete()

        # 1. Tâches quotidiennes & 4 Milestones par jour
        daily_thresholds = [
            (1, 5000, "2 Lanternes + 50 Mooncakes", 2),
            (2, 25000, "3 Lanternes + 100 Mooncakes", 3),
            (3, 65000, "5 Lanternes + 200 Mooncakes", 5),
            (4, 120000, "8 Lanternes + 350 Mooncakes", 8),
        ]

        for jour, tasks in MOONLIGHT_TASKS.items():
            for lib, cat, val, pts in tasks:
                ModeleTacheDailyDrill.objects.create(
                    modele=modele,
                    jour_numero=jour,
                    libelle=lib,
                    type_objectif=cat,
                    valeur_num=val,
                    recompense_jetons=pts,
                )
            for idx, seuil, rec, lanterns in daily_thresholds:
                ModeleMilestone.objects.create(
                    modele=modele,
                    ordre=idx,
                    libelle=f"Jour {jour} — Palier {idx} ({rec})",
                    type_objectif=f"Jour {jour}",
                    valeur_num=seuil,
                    recompense_jetons=lanterns,
                )

        # 2. Paliers de progression continue (Lanterns Aglow track)
        lantern_track = [
            (10, "500 Gemmes + 100 Mooncakes"),
            (25, "1 000 Gemmes + 5 Marteaux de Forge"),
            (50, "Cadre d'Avatar Clair de Lune + 300 Mooncakes"),
            (100, "10 Éclats Héros Mythique + 500 Mooncakes"),
            (200, "Plaque Nominative Festival des Lanternes"),
            (350, "Skin de Marche Lunar Hopper / Cité"),
        ]
        for seuil, recompense in lantern_track:
            ModelePalierProgression.objects.create(
                modele=modele,
                seuil_jetons=seuil,
                recompense=recompense,
            )

        # 3. Instanciation pour tous les joueurs actifs + création de la Grille & Boutique
        User = get_user_model()
        joueurs = User.objects.filter(is_active=True)

        for joueur in joueurs:
            evt = modele.instancier_pour_joueur(joueur)

            # Création de la grille Symphony of Fame (3x5) si absente
            grille, created = GrilleEvenement.objects.get_or_create(
                evenement=evt,
                defaults={"taille_lignes": 3, "taille_colonnes": 5},
            )
            if created:
                CaseGrille.objects.bulk_create(
                    [
                        CaseGrille(
                            grille=grille,
                            ligne=row,
                            colonne=col,
                            libelle=lib,
                            type_objectif=cat,
                            valeur_num=val,
                            recompense_jetons=reward,
                        )
                        for row, col, lib, cat, val, reward in SYMPHONY_GRID_CELLS
                    ]
                )

            # Création des articles de la Moonlight Shop si absents
            if not evt.articles_boutique.exists():
                ArticleBoutiqueEvenement.objects.bulk_create(
                    [
                        ArticleBoutiqueEvenement(
                            evenement=evt,
                            nom_article=nom,
                            ressource_liee=res_liee,
                            quantite_par_achat=qte,
                            cout_monnaie=cout,
                            limite_achat=limite,
                        )
                        for nom, res_liee, qte, cout, limite in MOONLIGHT_SHOP_ITEMS
                    ]
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Moonlit Celebration déployé avec grille, boutique et tâches pour {joueurs.count()} joueur(s) !"
            )
        )
