from datetime import date, timedelta

# Référence : Lundi 30 novembre 2026 = Jour 1 de la Semaine 1 (KvK Prep)
DATE_REF_LUNDI_SEMAINE_1 = date(2026, 11, 30)

SUPERCYCLE_4_SEMAINES = {
    1: {
        "semaine": 1,
        "code": "kvk",
        "nom": "👑 Semaine 1 · Kingdom of Power (KvK Prep & Battle)",
        "badge": "KvK Prep",
        "outil": "/events/kvk/",
        "jours": {
            0: (
                "gold",
                "KvK Prep · J1",
                "Construction & Truegold",
                "Bâtissez vos paliers Truegold et Charmes.",
                "30 pts/min",
            ),
            1: (
                "violet",
                "KvK Prep · J2",
                "Héros, Roue & Maîtres",
                "Hero Roulette, Éclats, Master Academy & Recherche.",
                "8 000 pts/spin",
            ),
            2: (
                "blue",
                "KvK Prep · J3",
                "Familiers (Pets)",
                "Raffinez vos Familiers Gen 3+ avec vos Taming Marks.",
                "15 000 pts/Mark",
            ),
            3: (
                "red",
                "KvK Prep · J4",
                "Troupes & Mithril",
                "Promotions T9→T10 (+50% Ministre) et Mithril.",
                "40 000 pts/Mithril",
            ),
            4: (
                "gold",
                "KvK Prep · J5",
                "Sprint Final & Gov Gear",
                "Governor Gear (36 pts/pt), Widgets & Hammers.",
                "Jour unique Gov",
            ),
            5: (
                "red",
                "KvK Battle",
                "Castle Battle (12h–17h UTC)",
                "Double rallyes Château & 4 Tourelles (Saul/Gordon).",
                "Phase Guerre",
            ),
            6: (
                "blue",
                "Récupération",
                "Field Triage & Préparation",
                "Récupérez jusqu'à 90% de vos troupes perdues.",
                "Soin 90%",
            ),
        },
    },
    2: {
        "semaine": 2,
        "code": "brawl",
        "nom": "⚔️ Semaine 2 · Alliance Brawl & Swordland Showdown",
        "badge": "Brawl & Swordland",
        "outil": "/alliance/swordland/",
        "jours": {
            0: (
                "blue",
                "Brawl · J1",
                "Alliance Brawl & Championship",
                "Inscrivez vos troupes (50/20/30) avant mercredi 23h UTC.",
                "Duel Alliance",
            ),
            1: (
                "blue",
                "Brawl · J2",
                "Alliance Brawl · Jour 2",
                "Complétez les missions quotidiennes d'alliance.",
                "Points Brawl",
            ),
            2: (
                "violet",
                "Brawl · J3",
                "Officer Project (Type 1)",
                "Troupes, Charmes & Forgehammers (mercredi/jeudi).",
                "Forgehammers",
            ),
            3: (
                "blue",
                "Brawl · J4",
                "Alliance Brawl · Jour 4",
                "Gardez vos grosses réserves pour Strongest Governor (S3).",
                "Épargne S3",
            ),
            4: (
                "gold",
                "Brawl · J5",
                "Armament Competition (Type 2)",
                "Dépensez uniquement le strict nécessaire pour les paliers.",
                "Paliers",
            ),
            5: (
                "blue",
                "Brawl · J6",
                "Sprint Final Alliance Brawl",
                "Clôture du duel d'alliance à 00:00 UTC.",
                "Final Brawl",
            ),
            6: (
                "red",
                "Swordland",
                "Swordland Showdown (Dimanche)",
                "Bataille Légions 1 & 2 (30 titulaires + 10 remplaçants).",
                "30+10 PvP",
            ),
        },
    },
    3: {
        "semaine": 3,
        "code": "sg",
        "nom": "🏆 Semaine 3 · Strongest Governor (7 Jours)",
        "badge": "Strongest Gov",
        "outil": "/events/roulette/",
        "jours": {
            0: (
                "gold",
                "Strongest Gov · J1",
                "Construction de Ville",
                "Bâtiments, recherches et accélérateurs liés.",
                "Étape 1/7",
            ),
            1: (
                "violet",
                "Strongest Gov · J2",
                "Développement Héros",
                "Éclats de Héros, Hero Roulette, Widgets & Hero Gear.",
                "Étape 2/7",
            ),
            2: (
                "blue",
                "Strongest Gov · J3",
                "Basic Skill Up (Héros & Pets)",
                "Amélioration des compétences Héros et Familiers.",
                "Étape 3/7",
            ),
            3: (
                "red",
                "Strongest Gov · J4",
                "Entraînement Combat",
                "Entraînement et promotion de troupes.",
                "Étape 4/7",
            ),
            4: (
                "blue",
                "Strongest Gov · J5",
                "Basic Skill Up (Session 2)",
                "Deuxième fenêtre de compétences Héros & Familiers.",
                "Étape 5/7",
            ),
            5: (
                "red",
                "Strongest Gov · J6",
                "Entraînement Combat (Session 2)",
                "Deuxième fenêtre d'entraînement de troupes.",
                "Étape 6/7",
            ),
            6: (
                "gold",
                "Strongest Gov · J7",
                "Développement Héros & Récolte",
                "Dernier sprint Héros + récolte de ressources.",
                "Étape 7/7",
            ),
        },
    },
    4: {
        "semaine": 4,
        "code": "mobilisation",
        "nom": "📌 Semaine 4 · Alliance Mobilization & Tri-Alliance Clash",
        "badge": "Mobilisation & TAC",
        "outil": "/alliance/tri-alliance/",
        "jours": {
            0: (
                "blue",
                "Mobilisation · J1",
                "Alliance Mobilization (200%)",
                "Sélectionnez les quêtes à 120–200 pts (slots bonus).",
                "Quêtes Alliance",
            ),
            1: (
                "blue",
                "Mobilisation · J2",
                "Eternity's Reach & Quêtes",
                "Créneaux 30 min (inscrivez-vous 15 min avant).",
                "Charms",
            ),
            2: (
                "violet",
                "Mobilisation · J3",
                "Officer Project (Type 1)",
                "Alignez vos quêtes Mobilisation avec Officer Project.",
                "Double Gain",
            ),
            3: (
                "blue",
                "Mobilisation · J4",
                "Préparation Tri-Alliance",
                "Vérifiez vos 3 escouades et vos soins Infirmerie.",
                "Prépa TAC",
            ),
            4: (
                "blue",
                "Mobilisation · J5",
                "Clôture des Quêtes Alliance",
                "Terminez vos dernières missions de Mobilisation.",
                "Final Mob.",
            ),
            5: (
                "red",
                "Tri-Alliance",
                "Tri-Alliance Clash (Samedi)",
                "Bataille 60 min (30 combattants + 10 remplaçants).",
                "30+10 TAC",
            ),
            6: (
                "violet",
                "Prépa KvK",
                "Officer Project (Type 2)",
                "Épargnez pour le KvK Prep qui démarre demain (Lundi) !",
                "KvK Demain",
            ),
        },
    },
}


def evaluer_jour_supercycle(date_cible: date, decalage_jours: int = 0) -> dict:
    """
    Retourne les informations du Supercycle de 28 jours pour `date_cible`
    (Semaine 1..4, jour de la semaine 0..6, et métadonnées de la carte).
    """
    delta_jours = (date_cible - DATE_REF_LUNDI_SEMAINE_1).days + int(
        decalage_jours or 0
    )
    idx_28 = delta_jours % 28
    num_semaine = (idx_28 // 7) + 1
    jour_semaine = idx_28 % 7

    sem_meta = SUPERCYCLE_4_SEMAINES[num_semaine]
    cat_cls, cat_lbl, titre, desc, bonus = sem_meta["jours"][jour_semaine]

    return {
        "num_semaine": num_semaine,
        "jour_semaine": jour_semaine,
        "idx_28": idx_28,
        "semaine_code": sem_meta["code"],
        "semaine_nom": sem_meta["nom"],
        "semaine_badge": sem_meta["badge"],
        "outil": sem_meta["outil"],
        "color_class": cat_cls,
        "category": cat_lbl,
        "title": titre,
        "description": desc,
        "bonus": bonus,
        "est_kvk_prep": (num_semaine == 1 and jour_semaine <= 4),
        "num_j_kvk": (jour_semaine + 1)
        if (num_semaine == 1 and jour_semaine <= 4)
        else None,
    }
