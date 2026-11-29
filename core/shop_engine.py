MAPPING_ACHAT_INVENTAIRE = {
    "mythic_gear": ("Coffres Équipement Mythique Héros", "Équipement"),
    "mithril": ("Mithril (Ascension Red Gear)", "Équipement"),
    "hammers": ("Forgehammer (Marteau de Forge)", "Équipement"),
    "vision": ("Visions d'Artisan (Artisan's Vision)", "Équipement"),
    "designs": ("Charm Design (Plan de Charme)", "Équipement"),
    "threads": ("Fils Dorés (Gilded Threads)", "Équipement"),
    "secrets": ("Charm Secret (Joyau de Charme)", "Équipement"),
    "food": ("Nourriture de Familier (Pet Food)", "Familiers (Pets)"),
    "adv_marks": ("Marques de Dressage Avancées (Advanced Marks)", "Familiers (Pets)"),
    "tp_avance": ("Téléporteur Avancé", "Divers & Téléporteurs"),
    "accel": ("Accélérateurs Universels (min)", "Accélérateurs"),
}

# Multiplicateur de quantité créditée pour 1 achat (ex: 1 accélérateur 8h = 480 min)
QUANTITE_PAR_ACHAT = {
    "accel": 480,
}


CATALOGUE_BOUTIQUES = [
    # --- BOUTIQUE D'ARÈNE ---
    {
        "boutique": "Boutique d'Arène",
        "monnaie": "Jetons d'Arène",
        "item": "Coffres Équipement Mythique Héros",
        "prix_unitaire": 12000,
        "limite_hebdo": 1,
        "cle_deficit": "mythic_gear",
        "score_base": 100,
        "condition": "Toujours (goulot n°1 Mastery & Ascension Rouge)",
    },
    {
        "boutique": "Boutique d'Arène",
        "monnaie": "Jetons d'Arène",
        "item": "Mithril (Ascension Red Gear)",
        "prix_unitaire": 10000,
        "limite_hebdo": 2,
        "cle_deficit": "mithril",
        "score_base": 92,
        "condition": "Dès TC 30 + Serveur J40 (paliers Expédition 120/160/200)",
    },
    {
        "boutique": "Boutique d'Arène",
        "monnaie": "Jetons d'Arène",
        "item": "Forgehammer (Marteau de Forge)",
        "prix_unitaire": 1500,
        "limite_hebdo": 10,
        "cle_deficit": "hammers",
        "score_base": 80,
        "condition": "Si Coffres Mythiques déjà achetés",
    },

    # --- BOUTIQUE MYSTÈRE ---
    {
        "boutique": "Boutique Mystère",
        "monnaie": "Badges Mystère",
        "item": "Visions d'Artisan (-50 %)",
        "prix_unitaire": 250,
        "limite_hebdo": 0,
        "cle_deficit": "vision",
        "score_base": 95,
        "condition": "Uniquement avec étiquette -50 %",
    },
    {
        "boutique": "Boutique Mystère",
        "monnaie": "Badges Mystère",
        "item": "Charm Design / Charm Guide (-50 %)",
        "prix_unitaire": 150,
        "limite_hebdo": 0,
        "cle_deficit": "designs",
        "score_base": 90,
        "condition": "Uniquement avec étiquette -50 %",
    },
    {
        "boutique": "Boutique Mystère",
        "monnaie": "Badges Mystère",
        "item": "Pet Food / Potions Nutritives (-50 %)",
        "prix_unitaire": 120,
        "limite_hebdo": 0,
        "cle_deficit": "food",
        "score_base": 75,
        "condition": "Uniquement avec étiquette -50 %",
    },

    # --- BOUTIQUE D'ALLIANCE ---
    {
        "boutique": "Boutique d'Alliance",
        "monnaie": "Jetons d'Alliance",
        "item": "Téléporteur Avancé (70 %)",
        "prix_unitaire": 24000,
        "limite_hebdo": 2,
        "cle_deficit": "tp_avance",
        "score_base": 94,
        "condition": "Stock de sécurité minimum : 5 à 10 en sac",
    },
    {
        "boutique": "Boutique d'Alliance",
        "monnaie": "Jetons d'Alliance",
        "item": "Accélérateurs 8h (70 %)",
        "prix_unitaire": 12000,
        "limite_hebdo": 5,
        "cle_deficit": "accel",
        "score_base": 85,
        "condition": "À stocker pour les jours de points KvK",
    },
    {
        "boutique": "Boutique d'Alliance",
        "monnaie": "Jetons d'Alliance",
        "item": "Marques de Dressage Avancées",
        "prix_unitaire": 8000,
        "limite_hebdo": 5,
        "cle_deficit": "adv_marks",
        "score_base": 78,
        "condition": "Pour débloquer les paliers de raffinage Familiers",
    },

    # --- BOUTIQUES ÉVÉNEMENTS / KVK / CHAMPIONNAT ---
    {
        "boutique": "Boutique Championnat / KvK",
        "monnaie": "Jetons Championnat / KvK",
        "item": "Charm Secret (Joyau de Charme)",
        "prix_unitaire": 3000,
        "limite_hebdo": 5,
        "cle_deficit": "secrets",
        "score_base": 98,
        "condition": "Indispensable à partir des Charmes Niv. 12+",
    },
    {
        "boutique": "Boutique Championnat / KvK",
        "monnaie": "Jetons Championnat / KvK",
        "item": "Visions d'Artisan (Artisan's Vision)",
        "prix_unitaire": 1500,
        "limite_hebdo": 10,
        "cle_deficit": "vision",
        "score_base": 91,
        "condition": "Goulot principal du Governor Gear",
    },
    {
        "boutique": "Boutique Championnat / KvK",
        "monnaie": "Jetons Championnat / KvK",
        "item": "Fils Dorés (Gilded Threads)",
        "prix_unitaire": 500,
        "limite_hebdo": 20,
        "cle_deficit": "threads",
        "score_base": 82,
        "condition": "Si vous avez déjà un surplus de Visions d'Artisan",
    },
]

def _charger_offres_depuis_admin() -> list[dict]:
    try:
        from apps.events.models import RessourceBoutiqueEvenement
        qs = (
            RessourceBoutiqueEvenement.objects.filter(disponible=True, boutique__actif=True)
            .select_related("boutique")
            .order_by("boutique__ordre", "ordre", "-score_base")
        )
        if qs.exists():
            return [
                {
                    "boutique": r.boutique.nom,
                    "monnaie": r.boutique.nom_monnaie,
                    "item": r.nom_ressource,
                    "prix_unitaire": r.cout_monnaie,
                    "limite_hebdo": r.limite_achat_max,
                    "cle_deficit": r.cle_deficit,
                    "quantite_par_achat": r.quantite_par_achat,
                    "score_base": r.score_base,
                    "condition": r.condition,
                }
                for r in qs
            ]
    except Exception:
        pass
    return CATALOGUE_BOUTIQUES


def generer_priorites_boutiques(
    manques_dict: dict,
    soldes_monnaies: dict | None = None,
    tc_niveau: int = 30,
    age_serveur: int = 100,
) -> dict:
    """
    Classe les achats prioritaires par boutique en croisant les déficits réels
    du joueur et ses soldes de monnaies actuels.
    """
    soldes = soldes_monnaies or {}
    par_boutique = {}

    for offre in _charger_offres_depuis_admin():
        if offre["cle_deficit"] == "mithril" and (tc_niveau < 30 or age_serveur < 40):
            continue

        manque = int(manques_dict.get(offre["cle_deficit"], 0))
        solde_dispo = int(soldes.get(offre["monnaie"], 0))
        prix = max(1, int(offre["prix_unitaire"]))
        limite = int(offre["limite_hebdo"])

        achetables_brut = solde_dispo // prix
        achetables = min(achetables_brut, limite) if limite > 0 else achetables_brut
        budget_manque = manque * prix

        bonus_urgence = 25 if manque > 0 else 0
        score_final = offre["score_base"] + bonus_urgence

        entree = {
            **offre,
            "manque_actuel": manque,
            "est_urgent": manque > 0,
            "score_final": score_final,
            "solde_dispo": solde_dispo,
            "achetables": achetables,
            "budget_manque": budget_manque,
            "verdict": (
                f"🔥 URGENT (Manque {manque:,})"
                if manque > 0
                else "✅ Stock préventif"
            ),
        }
        par_boutique.setdefault(offre["boutique"], []).append(entree)

    for b_nom in par_boutique:
        par_boutique[b_nom].sort(key=lambda x: x["score_final"], reverse=True)

    return par_boutique
