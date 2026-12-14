from datetime import UTC, datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import InventaireItem
from apps.alliance.models import EvenementAlliance
from apps.alliance.views import _puissance_et_soldats_joueur
from apps.progression.models import RoutineQuotidienneJoueur

from .models import InventaireItem, MembreAlliance, PreferenceRoutineJoueur

MULTIPLICATEURS_TIER = {"T6": 18, "T7": 26, "T8": 38, "T9": 55, "T10": 80, "T11": 115}

from apps.alliance.models import (
    JoueurAlliance,
    ParticipationMembre,
)
from apps.events.models import (
    BoutiqueEvenement,
    EvenementAlliance,
    EvenementBoutiqueModele,
    ProgrammationEvenementAlliance,
)

MONNAIES_PERMANENTES = (
    "Jetons d'Arène",
    "Jetons d'Alliance",
    "Badges Mystère",
    "Jetons Championnat / KvK",
    "Trial Crystals (Mystic Trial)",
)

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone
from .models import InventaireItem

MAPPING_ITEMS_RAPIDES = {
    "truegold": ("Truegold (Or Pur)", "Bâtiments & Truegold"),
    "accel_construction": ("Accélérateurs Construction (min)", "Accélérateurs"),
    "accel_recherche": ("Accélérateurs Recherche (min)", "Accélérateurs"),
    "accel_entrainement": ("Accélérateurs Entraînement (min)", "Accélérateurs"),
    "eclats_mythiques": ("Éclats Héros Mythique (Or)", "Héros"),
    "gemmes": ("Gemmes (Hero Roulette - 1500/tirage)", "Gemmes"),
}

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone
from .models import InventaireItem

ETAPES_WIZARD = [
    {
        "slug": "profil",
        "titre": "1. Profil & Armée",
        "icone": "👑",
        "description": "Identité, Niveau Centre-Ville (TC), Puissance totale et ratios d'armée.",
        "items": [],
    },
    {
        "slug": "gov-gear",
        "titre": "2. Gov Gear & Charmes",
        "icone": "🛡️",
        "description": "Mettez à jour vos niveaux d'équipement gouverneur et vos stocks de matériaux.",
        "items": [
            ("Satin (Matériau Équipement)", "Équipement Gouverneur"),
            ("Fils Dorés (Gilded Threads)", "Équipement Gouverneur"),
            ("Visions d'Artisan (Artisan's Vision)", "Équipement Gouverneur"),
            ("Charm Guide (Guide de Charme)", "Charmes Gouverneur"),
            ("Charm Design (Plan de Charme)", "Charmes Gouverneur"),
            ("Charm Secret (Joyau de Charme)", "Charmes Gouverneur"),
        ],
    },
    {
        "slug": "batiments",
        "titre": "3. Bâtiments & Truegold",
        "icone": "🏰",
        "description": "Avancement des bâtiments clés et réserves Truegold / Construction.",
        "items": [
            ("Truegold (Or Pur)", "Bâtiments & Truegold"),
            ("Accélérateurs Construction (min)", "Accélérateurs"),
        ],
    },
    {
        "slug": "heros",
        "titre": "4. Héros, Éclats & Widgets",
        "icone": "🦸",
        "description": "Étoiles, équipements exclusifs et réserves d'éclats / gemmes.",
        "items": [
            ("Éclats Héros Mythique (Or)", "Héros"),
            ("Éclats Héros Épique (Violet)", "Héros"),
            ("Gemmes (Hero Roulette - 1500/tirage)", "Gemmes"),
        ],
    },
    {
        "slug": "hero-gear",
        "titre": "5. Équipement Héros",
        "icone": "🗡️",
        "description": "Pièces Mythiques, Red Gear et matériaux de forge.",
        "items": [
            ("Forgehammer (Marteau de Forge)", "Équipement Héros"),
            ("EXP d'Équipement Héros (Points)", "Équipement Héros"),
            ("Coffres Équipement Mythique Héros", "Équipement Héros"),
            ("Mithril (Ascension Red Gear)", "Équipement Héros"),
        ],
    },
    {
        "slug": "pets",
        "titre": "6. Familiers (Pets)",
        "icone": "🐺",
        "description": "Niveaux de familiers et consommables d'évolution.",
        "items": [
            ("Nourriture de Familier (Pet Food)", "Familiers (Pets)"),
            ("Manuels de Croissance Pet (Growth Manual)", "Familiers (Pets)"),
            ("Potions Nutritives Pet (Nutrient Potion)", "Familiers (Pets)"),
            ("Médaillons de Promotion Pet (Promotion Medallion)", "Familiers (Pets)"),
        ],
    },
    {
        "slug": "masters",
        "titre": "7. Maîtres & Experts",
        "icone": "🎓",
        "description": "Progression des experts et stocks de manuscrits / affinités.",
        "items": [
            ("Manuscrits d'Expert (Manuscripts)", "Experts / Maîtres"),
            ("EXP Compétence Expert", "Experts / Maîtres"),
            ("Emblèmes d'Affinité Expert", "Experts / Maîtres"),
        ],
    },
    {
        "slug": "research-ile",
        "titre": "8. Recherches, Troupes & Île",
        "icone": "🏝️",
        "description": "Prospérité de l'Île, recherches et accélérateurs restants.",
        "items": [
            ("Accélérateurs Recherche (min)", "Accélérateurs"),
            ("Accélérateurs Entraînement (min)", "Accélérateurs"),
            ("Accélérateurs Universels (min)", "Accélérateurs"),
        ],
    },
]


from django.apps import apps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone
from .models import InventaireItem

def _get_model_safe(app_label, model_name):
    try:
        return apps.get_model(app_label, model_name)
    except LookupError:
        return None

def _extraire_champs_numeriques(obj, candidats):
    champs = []
    for nom_champ, label in candidats:
        if hasattr(obj, nom_champ):
            champs.append({
                "nom": nom_champ,
                "label": label,
                "valeur": getattr(obj, nom_champ),
            })
    return champs

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone

from apps.accounts.models import InventaireItem
from apps.gear.models import CharmeGovGear, PieceGovGear, PieceHeroGear
from apps.progression.models import (
    BatimentJoueur,
    EtatIleJoueur,
    ExpertJoueur,
    HeroJoueur,
    PetJoueur,
    TroupeJoueur,
)
from apps.progression.views import (
    _construire_paliers_etoiles,
    _initialiser_elements_manquants,
)
from core.gear_engine import LABELS_PALIERS
from core.troop_engine import TIERS_TROUPES

def _format_fr(nombre) -> str:
    """Formate un entier ou flottant avec des espaces comme séparateurs de milliers (ex: 78 905 000)."""
    try:
        val = int(round(float(nombre or 0)))
        return f"{val:,}".replace(",", " ")
    except (ValueError, TypeError):
        return str(nombre or "0")


@login_required
def wizard_suivi(request, mode="maj-hebdo", etape=None):
    user = request.user
    _initialiser_elements_manquants(user)

    slugs = [e["slug"] for e in ETAPES_WIZARD]
    if etape is None:
        etape = user.etape_wizard_en_cours if user.etape_wizard_en_cours in slugs else slugs[0]
        return redirect("accounts:wizard_suivi", mode=mode, etape=etape)

    idx = slugs.index(etape) if etape in slugs else 0
    etape_cfg = ETAPES_WIZARD[idx]
    etape_suivante = slugs[idx + 1] if idx + 1 < len(slugs) else None
    etape_precedente = slugs[idx - 1] if idx > 0 else None

    if request.method == "POST":
        action = request.POST.get("action", "next")

        if action != "skip":
            # 1. PROFIL & RATIO ARMÉE
            if etape == "profil":
                user.pseudo_jeu = request.POST.get("pseudo_jeu", "").strip() or user.pseudo_jeu
                user.tag_alliance = request.POST.get("tag_alliance", "").strip().upper() or user.tag_alliance
                user.niveau_tc = request.POST.get("niveau_tc", "").strip() or user.niveau_tc
                user.puissance_totale = int(request.POST.get("puissance_totale") or 0)
                user.ratio_infanterie = int(request.POST.get("ratio_infanterie") or 50)
                user.ratio_cavalerie = int(request.POST.get("ratio_cavalerie") or 20)
                user.ratio_archers = int(request.POST.get("ratio_archers") or 30)

            # 2. GOV GEAR & 18 CHARMES
            elif etape == "gov-gear":
                for g in user.gov_gear.all():
                    val_p = request.POST.get(f"gov_palier_{g.id}")
                    if val_p in LABELS_PALIERS:
                        g.palier_actuel = val_p
                        g.save(update_fields=["palier_actuel"])
                for c in user.charmes.all():
                    val_c = request.POST.get(f"charme_niv_{c.id}")
                    if val_c is not None:
                        c.niveau = max(0, min(16, int(val_c or 0)))
                        c.save(update_fields=["niveau"])

            # 3. BÂTIMENTS & TRUEGOLD
            elif etape == "batiments":
                for b in user.batiments.all():
                    if f"bat_niv_{b.id}" in request.POST:
                        niv = max(1, min(30, int(request.POST.get(f"bat_niv_{b.id}") or b.niveau_actuel)))
                        tg = max(0, min(8, int(request.POST.get(f"bat_tg_{b.id}") or 0))) if niv >= 30 else 0
                        sub = max(0, min(4, int(request.POST.get(f"bat_sub_{b.id}") or 0))) if (niv >= 30 and tg < 8) else 0
                        b.niveau_actuel = niv
                        b.niveau_truegold = tg
                        b.sous_palier_tg = sub
                        b.save(update_fields=["niveau_actuel", "niveau_truegold", "sous_palier_tg"])

            # 4. HÉROS (ACTIFS / TOP GÉNÉRATIONS)
            elif etape == "heros":
                for h in user.heros.all():
                    if f"hero_et_{h.id}" in request.POST:
                        h.actif = request.POST.get(f"hero_actif_{h.id}") == "on"
                        et_val = float(str(request.POST.get(f"hero_et_{h.id}") or "0").replace(",", "."))
                        h.etoiles = max(0.0, min(5.0, round(et_val * 6) / 6))
                        h.niveau = max(1, min(100, int(request.POST.get(f"hero_niv_{h.id}") or 1)))
                        h.equipement_exclusif = max(0, min(10, int(request.POST.get(f"hero_arme_{h.id}") or 0)))
                        h.eclats_specifiques = max(0, int(request.POST.get(f"hero_ec_{h.id}") or 0))
                        h.widgets_specifiques = max(0, int(request.POST.get(f"hero_wid_{h.id}") or 0))
                        h.save(update_fields=["actif", "etoiles", "niveau", "equipement_exclusif", "eclats_specifiques", "widgets_specifiques"])

            # 5. ÉQUIPEMENT HÉROS (12 PIÈCES)
            elif etape == "hero-gear":
                for hg in user.hero_gear.all():
                    if f"hg_niv_{hg.id}" in request.POST:
                        rar = request.POST.get(f"hg_rar_{hg.id}")
                        if rar in ("Épique", "Mythique", "Rouge"):
                            hg.rarete = rar
                        hg.niveau_amelioration = max(0, min(200, int(request.POST.get(f"hg_niv_{hg.id}") or 0)))
                        hg.niveau_forge = max(0, min(20, int(request.POST.get(f"hg_fg_{hg.id}") or 0)))
                        hg.save(update_fields=["rarete", "niveau_amelioration", "niveau_forge"])

            # 6. FAMILIERS (PETS)
            elif etape == "pets":
                for p in user.pets.all():
                    if f"pet_niv_{p.id}" in request.POST:
                        p.debloque = request.POST.get(f"pet_deb_{p.id}") == "on"
                        niv_p = max(1, min(100, int(request.POST.get(f"pet_niv_{p.id}") or 1)))
                        p.niveau_actuel = niv_p
                        p.palier_avancement = (niv_p // 10) * 10
                        p.save(update_fields=["debloque", "niveau_actuel", "palier_avancement"])

            # 7. MAÎTRES / EXPERTS
            elif etape == "masters":
                for e in user.experts.all():
                    if f"exp_aff_{e.id}" in request.POST:
                        e.debloque = request.POST.get(f"exp_deb_{e.id}") == "on"
                        e.niveau_affinite = max(1, min(100, int(request.POST.get(f"exp_aff_{e.id}") or 1)))
                        e.skill_1_niv = max(0, min(20, int(request.POST.get(f"exp_s1_{e.id}") or 0)))
                        e.skill_2_niv = max(0, min(20, int(request.POST.get(f"exp_s2_{e.id}") or 0)))
                        e.skill_3_niv = max(0, min(20, int(request.POST.get(f"exp_s3_{e.id}") or 0)))
                        e.skill_4_niv = max(0, min(20, int(request.POST.get(f"exp_s4_{e.id}") or 0)))
                        e.save(update_fields=["debloque", "niveau_affinite", "skill_1_niv", "skill_2_niv", "skill_3_niv", "skill_4_niv"])

            # 8. ÎLE & TROUPES
            elif etape == "research-ile":
                ile = user.etat_ile
                ile.fontaine_niv = max(1, min(12, int(request.POST.get("fontaine_niv") or ile.fontaine_niv)))
                ile.essence_stock = max(0, int(request.POST.get("essence_stock") or 0))
                ile.prosperite_jeu = max(0, int(request.POST.get("prosperite_jeu") or 0))
                ile.save()

                tiers_valides = set(TIERS_TROUPES)
                for t in list(user.troupes.all()):
                    if request.POST.get(f"trp_del_{t.id}") == "1":
                        t.delete()
                        continue
                    if f"trp_eff_{t.id}" in request.POST:
                        tier_v = request.POST.get(f"trp_tier_{t.id}", t.tier_actuel)
                        if tier_v in tiers_valides:
                            t.tier_actuel = tier_v
                        t.effectif_total = max(0, int(request.POST.get(f"trp_eff_{t.id}") or 0))
                        t.save(update_fields=["tier_actuel", "effectif_total"])

                for cl, tr, ef in zip(
                    request.POST.getlist("new_trp_classe[]"),
                    request.POST.getlist("new_trp_tier[]"),
                    request.POST.getlist("new_trp_eff[]"),
                ):
                    eff_int = max(0, int(ef or 0))
                    if cl in ("Infanterie", "Cavalerie", "Archers") and tr in tiers_valides and eff_int > 0:
                        obj_t, created_t = TroupeJoueur.objects.get_or_create(
                            joueur=user,
                            classe=cl,
                            tier_actuel=tr,
                            defaults={"effectif_total": eff_int},
                        )
                        if not created_t:
                            obj_t.effectif_total += eff_int
                            obj_t.save(update_fields=["effectif_total"])


            # SAUVEGARDE DES RESSOURCES ATTITRÉES DE L'ÉTAPE (InventaireItem)
            for nom_item, cat in etape_cfg["items"]:
                cle_champ = f"item__{nom_item}"
                if cle_champ in request.POST:
                    val = max(0, int(request.POST.get(cle_champ) or 0))
                    obj, _ = InventaireItem.objects.get_or_create(
                        joueur=user,
                        item=nom_item,
                        defaults={"categorie": cat, "stock_actuel": 0},
                    )
                    obj.stock_actuel = val
                    obj.save()

        # NAVIGATION DU TUNNEL (PAUSE / SUIVANT / FIN)
        if action == "pause":
            user.etape_wizard_en_cours = etape
            user.save(update_fields=["etape_wizard_en_cours"])
            messages.info(request, f"💾 Progression sauvegardée à l'étape « {etape_cfg['titre']} ».")
            return redirect("/")

        if etape_suivante:
            user.etape_wizard_en_cours = etape_suivante
            user.save(update_fields=["etape_wizard_en_cours"])
            return redirect("accounts:wizard_suivi", mode=mode, etape=etape_suivante)
        else:
            user.etape_wizard_en_cours = ""
            user.derniere_maj_hebdo = timezone.now()
            user.save(update_fields=["etape_wizard_en_cours", "derniere_maj_hebdo"])
            messages.success(request, "🎉 Suivi complet enregistré ! La pastille de rappel est réinitialisée pour 7 jours.")
            return redirect("/")

    # CONTEXTE DE L'ÉTAPE EN COURS
    noms_items = [nom for nom, _ in etape_cfg["items"]]
    stocks_map = {
        obj.item: obj.stock_actuel
        for obj in InventaireItem.objects.filter(joueur=user, item__in=noms_items)
    }
    items_etape = [
        {"nom": nom, "categorie": cat, "stock": stocks_map.get(nom, 0)}
        for nom, cat in etape_cfg["items"]
    ]

    charmes_par_piece = {}
    if etape == "gov-gear":
        for c in user.charmes.all().order_by("piece", "slot_num"):
            charmes_par_piece.setdefault(c.piece, []).append(c)

    return render(request, "accounts/wizard_suivi.html", {
        "mode": mode,
        "etapes": ETAPES_WIZARD,
        "etape_cfg": etape_cfg,
        "index_etape": idx + 1,
        "total_etapes": len(ETAPES_WIZARD),
        "pourcentage": int(((idx + 1) / len(ETAPES_WIZARD)) * 100),
        "etape_precedente": etape_precedente,
        "etape_suivante": etape_suivante,
        "items_etape": items_etape,
        "profil": user,
        # Données spécifiques par étape
        "gov_gear_list": user.gov_gear.all() if etape == "gov-gear" else [],
        "charmes_par_piece": charmes_par_piece,
        "labels_paliers": LABELS_PALIERS,
        "batiments_list": user.batiments.all() if etape == "batiments" else [],
        "heros_list": user.heros.all().order_by("-actif", "-generation", "-etoiles", "nom") if etape == "heros" else [],
        "paliers_etoiles": _construire_paliers_etoiles() if etape == "heros" else [],
        "hero_gear_list": user.hero_gear.all().order_by("classe", "piece") if etape == "hero-gear" else [],
        "pets_list": user.pets.all().order_by("-debloque", "-generation", "-niveau_actuel") if etape == "pets" else [],
        "experts_list": user.experts.all().order_by("-debloque", "-niveau_affinite", "nom") if etape == "masters" else [],
        "ile_obj": getattr(user, "etat_ile", None) if etape == "research-ile" else None,
        "troupes_list": user.troupes.all() if etape == "research-ile" else [],
        "tiers_choices": TIERS_TROUPES,
        "troupes_list": user.troupes.all() if etape == "research-ile" else [],
        "classes_troupes": ["Infanterie", "Cavalerie", "Archers"],
        "tiers_choices": TIERS_TROUPES,
    })






def _get_stocks_rapides(user):
    noms = [nom for nom, _ in MAPPING_ITEMS_RAPIDES.values()]
    existants = {
        obj.item: obj.stock_actuel
        for obj in InventaireItem.objects.filter(joueur=user, item__in=noms)
    }
    return {
        cle: existants.get(nom, 0)
        for cle, (nom, _) in MAPPING_ITEMS_RAPIDES.items()
    }


def _sauver_stocks_rapides(user, post_data):
    for cle, (nom_item, cat) in MAPPING_ITEMS_RAPIDES.items():
        if cle in post_data:
            valeur = int(post_data.get(cle) or 0)
            obj, _ = InventaireItem.objects.get_or_create(
                joueur=user,
                item=nom_item,
                defaults={"categorie": cat, "stock_actuel": 0},
            )
            obj.stock_actuel = valeur
            obj.save()  # Déclenche automatiquement HistoriqueStockRessource


@login_required
def onboarding(request):
    user = request.user

    if request.method == "POST":
        user.pseudo_jeu = request.POST.get("pseudo_jeu", "").strip()
        user.tag_alliance = request.POST.get("tag_alliance", "").strip().upper() or "CNW"
        user.niveau_tc = request.POST.get("niveau_tc", "").strip() or "TC 30"
        user.ratio_infanterie = int(request.POST.get("ratio_infanterie") or 50)
        user.ratio_cavalerie = int(request.POST.get("ratio_cavalerie") or 20)
        user.ratio_archers = int(request.POST.get("ratio_archers") or 30)
        user.puissance_totale = int(request.POST.get("puissance_totale") or 0)
        user.derniere_maj_hebdo = timezone.now()
        user.save()

        _sauver_stocks_rapides(user, request.POST)

        messages.success(request, "✅ Configuration initiale enregistrée ! Bienvenue sur KingTrack.")
        return redirect("/")

    return render(request, "accounts/onboarding.html", {
        "profil": user,
        "stocks": _get_stocks_rapides(user),
    })


@login_required
def maj_hebdo(request):
    user = request.user

    if request.method == "POST":
        if "niveau_tc" in request.POST:
            user.niveau_tc = request.POST.get("niveau_tc", "").strip() or user.niveau_tc
        if "puissance_totale" in request.POST:
            user.puissance_totale = int(request.POST.get("puissance_totale") or 0)
        user.derniere_maj_hebdo = timezone.now()
        user.save()

        _sauver_stocks_rapides(user, request.POST)

        messages.success(request, "✅ Point hebdomadaire enregistré ! Prochain rappel dans 7 jours.")
        return redirect("/")

    return render(request, "accounts/maj_hebdo.html", {
        "profil": user,
        "stocks": _get_stocks_rapides(user),
    })


@login_required
def mon_inventaire(request):
    # 1. Initialise toutes les monnaies permanentes + celles des boutiques Admin et JSON actifs
    noms_monnaies = list(MONNAIES_PERMANENTES) + [
        "Jetons d'Épreuve (Trial Tokens)",
        "Jetons des Marées (Tidal Tokens)",
        "Jetons Swordland",
        "Jetons Championnat d'Alliance",
        "Jetons de Fortune (Fortune Tokens)",
    ]

    for b in BoutiqueEvenement.objects.filter(actif=True):
        if b.nom_monnaie and b.nom_monnaie.strip() not in noms_monnaies:
            noms_monnaies.append(b.nom_monnaie.strip())

    for ev in EvenementBoutiqueModele.objects.filter(actif=True):
        if (
            ev.monnaie_boutique_nom
            and ev.monnaie_boutique_nom.strip() not in noms_monnaies
        ):
            noms_monnaies.append(ev.monnaie_boutique_nom.strip())

    for nom_m in noms_monnaies:
        InventaireItem.objects.get_or_create(
            joueur=request.user,
            item=nom_m,
            defaults={"categorie": "Monnaies Boutiques", "stock_actuel": 0},
        )

    # 2. Initialise le reste du catalogue d'inventaire
    NOUVEAUX_ITEMS_INVENTAIRE = (
        # Master Academy (Experts / Maîtres)
        ("Manuscrits d'Expert (Manuscripts)", "Experts / Maîtres"),
        ("Accélérateurs Compétence Expert (min)", "Experts / Maîtres"),
        ("Emblèmes d'Affinité Génériques", "Experts / Maîtres"),
        ("Emblèmes — Valora", "Experts / Maîtres"),
        ("Emblèmes — Pan", "Experts / Maîtres"),
        ("Emblèmes — Roman", "Experts / Maîtres"),
        ("Emblèmes — Cassia", "Experts / Maîtres"),
        ("Emblèmes — Guinevere", "Experts / Maîtres"),
        ("Emblèmes — Wilson", "Experts / Maîtres"),
        ("Emblèmes — Aena", "Experts / Maîtres"),
        ("Emblèmes — Isnor", "Experts / Maîtres"),
        ("Emblèmes — Olander", "Experts / Maîtres"),
        ("Emblèmes — Catherine", "Experts / Maîtres"),
        # Équipement Héros & Gouverneur
        ("EXP d'Équipement Héros (Points)", "Équipement"),
        ("Forgehammer (Marteau de Forge)", "Équipement"),
        ("Mithril (Ascension Red Gear)", "Équipement"),
        ("Satin (Matériau Équipement)", "Équipement"),
        ("Fils Dorés (Gilded Threads)", "Équipement"),
        ("Visions d'Artisan (Artisan's Vision)", "Équipement"),
        # Familiers (Pets · Gen 1 à Gen 7)
        ("Nourriture de Familier (Pet Food)", "Familiers (Pets)"),
        ("Manuels de Croissance (Growth Manuals)", "Familiers (Pets)"),
        ("Potions Nutritives (Nutrient Potions)", "Familiers (Pets)"),
        ("Médaillons de Promotion (Promotion Medallions)", "Familiers (Pets)"),
        ("Marques de Dressage Communes (Common Marks)", "Familiers (Pets)"),
        ("Marques de Dressage Avancées (Advanced Marks)", "Familiers (Pets)"),
        # Bâtiments & Truegold (TG1–TG8 & War Academy T11)
        ("Truegold (Or Pur)", "Bâtiments & Truegold"),
        ("Tempered Truegold (TTG)", "Bâtiments & Truegold"),
        ("Truegold Dust (War Academy T11)", "Bâtiments & Truegold"),
    )

    for nom_item, cat_item in NOUVEAUX_ITEMS_INVENTAIRE:
        InventaireItem.objects.get_or_create(
            joueur=request.user,
            item=nom_item,
            defaults={"categorie": cat_item, "stock_actuel": 0},
        )

    # 3. Lecture finale de tous les items du joueur (les objets ont bien id, item, stock_actuel)
    items = InventaireItem.objects.filter(joueur=request.user).order_by(
        "categorie", "item"
    )
    monnaies_boutiques = [it for it in items if it.categorie == "Monnaies Boutiques"]

    par_categorie = {}
    autres_categories = {}
    for it in items:
        par_categorie.setdefault(it.categorie, []).append(it)
        if it.categorie != "Monnaies Boutiques":
            autres_categories.setdefault(it.categorie, []).append(it)

    from apps.alliance.models import ConfigurationServeur
    from core.stock_tracker_engine import analyser_flux_et_budget_libre
    from core.troop_engine import detecter_jours_avant_kvk_j4

    from .models import HistoriqueStockRessource

    config_srv = ConfigurationServeur.objects.first()
    age_srv = config_srv.age_serveur_jours if config_srv else 100
    decalage_srv = (
        int(getattr(config_srv, "decalage_cycle_jours", 0) or 0) if config_srv else 0
    )

    info_kvk = detecter_jours_avant_kvk_j4(
        age_serveur=age_srv, decalage_cycle=decalage_srv
    )
    jours_avant_kvk_j1 = max(0, info_kvk["jours"] - 3)

    bilan_tresorerie = analyser_flux_et_budget_libre(
        inventaire_qs=items,
        historique_qs=HistoriqueStockRessource.objects.filter(joueur=request.user),
        jours_avant_prochain_kvk=jours_avant_kvk_j1,
    )
    derniers_mouvements = HistoriqueStockRessource.objects.filter(joueur=request.user)[
        :10
    ]

    return render(
        request,
        "accounts/inventaire.html",
        {
            "profil": request.user,
            "monnaies_boutiques": monnaies_boutiques,
            "par_categorie": par_categorie,
            "autres_categories": autres_categories,
            "types_events_choices": ProgrammationEvenementAlliance.TYPES_EVENTS,
            "events_programmes_r4": ProgrammationEvenementAlliance.objects.all(),
            "boutiques_r4": EvenementBoutiqueModele.objects.all(),
            "events_alliance_r4": EvenementAlliance.objects.order_by("-date_heure_utc")[
                :10
            ],
            "bilan_tresorerie": bilan_tresorerie,
            "derniers_mouvements": derniers_mouvements,
            "jours_avant_kvk_j1": jours_avant_kvk_j1,
        },
    )


def _est_officier(user):
    return user.is_staff or user.is_superuser or user.role_alliance in ("R4", "R5")


def _estimer_puissance_membre(membre):
    pwr_bat = sum(
        (b.niveau_actuel * 85000) + (b.niveau_truegold * 450000)
        for b in membre.batiments.all()
    )
    pwr_trp = 0
    soldats = 0
    for t in membre.troupes.all():
        pwr_trp += t.effectif_total * MULTIPLICATEURS_TIER.get(t.tier_actuel, 55)
        soldats += t.effectif_total
    pwr_heros = sum(
        int(
            (h.niveau * 12000) + (h.etoiles * 280000) + (h.equipement_exclusif * 160000)
        )
        for h in membre.heros.filter(actif=True)
    )
    return pwr_bat + pwr_trp + pwr_heros, soldats


@login_required
@require_POST
def sauvegarder_inventaire_et_profil(request):
    user = request.user
    if "mightpulse_api_key" in request.POST:
        request.user.mightpulse_api_key = request.POST.get(
            "mightpulse_api_key", ""
        ).strip()

    user.save()

    from .models import HistoriqueStockRessource

    nb_variations = 0
    for key, val in request.POST.items():
        if key.startswith("stock_"):
            item_id = int(key.replace("stock_", ""))
            inv_obj = InventaireItem.objects.filter(id=item_id, joueur=user).first()
            if inv_obj:
                nouveau_stock = max(0, int(val or 0))
                if int(inv_obj.stock_actuel) != nouveau_stock:
                    HistoriqueStockRessource.objects.create(
                        joueur=user,
                        item=inv_obj.item,
                        stock_avant=inv_obj.stock_actuel,
                        stock_apres=nouveau_stock,
                        delta=nouveau_stock - int(inv_obj.stock_actuel),
                        motif="Relevé manuel",
                    )
                    InventaireItem.objects.filter(id=inv_obj.id).update(
                        stock_actuel=nouveau_stock
                    )
                    nb_variations += 1

    if nb_variations > 0:
        messages.success(
            request,
            f"💾 Inventaire enregistré ({nb_variations} variation(s) archivée(s) dans votre historique de trésorerie).",
        )
    else:
        messages.success(request, "💾 Profil et inventaire enregistrés.")
    return redirect("accounts:inventaire")

    return redirect("accounts:inventaire")


@login_required
def vue_officier_alliance(request):
    return redirect("alliance:roster")

@login_required
def mon_profil_exploits(request):
    user = request.user
    pref_routine, _ = PreferenceRoutineJoueur.objects.get_or_create(joueur=user)

    # Sauvegarde du type de routine et de l'âge du serveur depuis la page Profil / Compte
    if request.method == "POST" and "action_routine" in request.POST:
        nouveau_mode = (
            request.POST.get("mode_routine_defaut", "STANDARD").strip().upper()
        )
        modes_valides = dict(RoutineQuotidienneJoueur.MODES_CHOICES).keys()

        if nouveau_mode in modes_valides:
            pref_routine.mode_routine_defaut = nouveau_mode
            pref_routine.age_serveur = max(
                1, int(request.POST.get("age_serveur") or pref_routine.age_serveur)
            )
            pref_routine.save(update_fields=["mode_routine_defaut", "age_serveur"])

            # Synchronise immédiatement la routine du jour (UTC) pour le dashboard
            date_utc = datetime.now(UTC).date()
            RoutineQuotidienneJoueur.objects.update_or_create(
                joueur=user,
                date_utc=date_utc,
                defaults={"mode_routine": nouveau_mode},
            )
            messages.success(
                request, "✅ Préférence de routine quotidienne enregistrée !"
            )
        return redirect("accounts:profil")

    # ... votre code existant (action_cle_api, fiche, exploits, context) ...

    fiche = getattr(user, "fiche_roster", None)
    medailles_exploits = []

    if fiche:
        pwr_actuelle, soldats_actuels = _puissance_et_soldats_joueur(fiche)
        participations = fiche.participations_alliance.select_related(
            "evenement"
        ).order_by("-evenement__date_event")
        releves = list(fiche.releves_puissance.all()[:7])
        for attr in fiche.medailles_recues.select_related("medaille", "attribue_par"):
            desc = attr.motif if attr.motif else attr.medaille.description
            medailles_exploits.append(
                {
                    "icone": attr.medaille.icone,
                    "titre": attr.medaille.titre,
                    "description": f"{desc} ({attr.date_attribution.strftime('%d/%m/%Y')})",
                    "debloque": True,
                }
            )
    else:
        pwr_actuelle, soldats_actuels = int(getattr(user, "puissance", 0) or 0), 0
        participations = []
        releves = []

    total_events = EvenementAlliance.objects.count()
    nb_presents = sum(1 for p in participations if p.statut == "PRESENT")
    taux_presence = int((nb_presents / total_events) * 100) if total_events > 0 else 100
    meilleur_score_bear = max(
        (p.score_degats for p in participations if p.evenement.type_event == "BEAR"),
        default=0,
    )

    exploits = medailles_exploits + [
        {
            "icone": "🏰",
            "titre": "Bastion Élite (TC 30+)",
            "description": f"Niveau actuel : {user.niveau_tc}",
            "debloque": "30" in str(user.niveau_tc)
            or "TG" in str(user.niveau_tc).upper(),
        },
        {
            "icone": "⚔️",
            "titre": "Seigneur de Guerre (50M+)",
            "description": f"Puissance : {_format_fr(pwr_actuelle)}",
            "debloque": pwr_actuelle >= 50_000_000,
        },
        {
            "icone": "🐻",
            "titre": "Chasseur d'Ours Assidu",
            "description": f"{nb_presents} participation(s) validée(s)",
            "debloque": nb_presents >= 3,
        },
        {
            "icone": "🛡️",
            "titre": "Pilier de l'Alliance (80%+ présence)",
            "description": f"Assiduité actuelle : {taux_presence}%",
            "debloque": total_events > 0 and taux_presence >= 80,
        },
        {
            "icone": "👑",
            "titre": "Cadre de l'Alliance",
            "description": f"Grade : {user.get_role_alliance_display()}",
            "debloque": user.role_alliance in ("R3", "R4", "R5"),
        },
    ]
    context = {
        "profil": user,
        "fiche": fiche,
        "puissance_formatee": _format_fr(pwr_actuelle),
        "soldats_formates": _format_fr(soldats_actuels),
        "nb_presents": nb_presents,
        "total_events": total_events,
        "taux_presence": taux_presence,
        "meilleur_score_bear": _format_fr(meilleur_score_bear),
        "participations": participations[:10],
        "releves": releves,
        "exploits": exploits,
        "nb_exploits_debloques": sum(1 for e in exploits if e["debloque"]),
        "pref_routine": pref_routine,
        "modes_routine": RoutineQuotidienneJoueur.MODES_CHOICES,
    }
    return render(request, "accounts/profil.html", context)


@login_required
def vue_officier_alliance(request):
    """Quartier Général R4/R5 : Roster complet (avec/sans compte), Entrées/Départs, Puissance & Présences."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5 de l'alliance.")

    # --- TRAITEMENT DES ACTIONS RAPIDES (POST) ---
    if request.method == "POST":
        action = request.POST.get("action")

        # 1. Ajouter un joueur sans compte (Entrée dans l'alliance)
        if action == "ajouter_joueur_roster":
            game_id = request.POST.get("game_id", "").strip()
            pseudo = request.POST.get("pseudo_jeu", "").strip()
            if game_id and pseudo:
                joueur, created = JoueurAlliance.objects.update_or_create(
                    game_id=game_id,
                    defaults={
                        "pseudo_jeu": pseudo,
                        "role_alliance": request.POST.get("role_alliance", "R2"),
                        "niveau_tc": request.POST.get("niveau_tc", "TC 30").strip(),
                        "puissance_manuelle": max(
                            0, int(request.POST.get("puissance_manuelle") or 0)
                        ),
                        "actif_dans_alliance": True,
                        "notes_r4": f"Entrée le {timezone.localdate().strftime('%d/%m/%Y')}",
                    },
                )
                messages.success(
                    request,
                    f"✅ {'Nouveau membre ajouté' if created else 'Membre réactivé'} : {joueur.pseudo_jeu} ({joueur.game_id}).",
                )
            else:
                messages.error(request, "⚠️ Le Game ID et le Pseudo sont obligatoires.")
            return redirect("accounts:officier")

        # 2. Enregistrer un départ ou une réintégration
        if action == "basculer_statut_alliance":
            joueur = get_object_or_404(JoueurAlliance, id=request.POST.get("joueur_id"))
            motif = request.POST.get("notes_r4", "").strip()
            date_str = timezone.localdate().strftime("%d/%m/%Y")

            joueur.actif_dans_alliance = not joueur.actif_dans_alliance
            if joueur.actif_dans_alliance:
                joueur.notes_r4 = motif or f"Réintégré le {date_str}"
                messages.success(
                    request,
                    f"🟢 {joueur.pseudo_jeu} est de nouveau actif dans l'alliance.",
                )
            else:
                joueur.notes_r4 = motif or f"Départ le {date_str}"
                messages.info(
                    request, f"🔴 Départ enregistré pour {joueur.pseudo_jeu}."
                )
            joueur.save(update_fields=["actif_dans_alliance", "notes_r4"])
            return redirect("accounts:officier")

        # 3. Créer une feuille d'événement d'alliance (BT, Sanctuaire, KvK...)
        if action == "creer_feuille_event":
            titre = request.POST.get("titre", "").strip()
            type_event = request.POST.get("type_event", "BEAR")
            date_event = request.POST.get("date_event") or timezone.localdate()
            if titre:
                ev = EvenementAlliance.objects.create(
                    type_event=type_event,
                    titre=titre,
                    date_event=date_event,
                    cree_par=request.user,
                )
                actifs = JoueurAlliance.objects.filter(actif_dans_alliance=True)
                ParticipationMembre.objects.bulk_create(
                    [
                        ParticipationMembre(evenement=ev, joueur=j, statut="ABSENT")
                        for j in actifs
                    ]
                )
                messages.success(
                    request,
                    f"📋 Feuille de présence créée pour « {titre} » ({actifs.count()} joueurs).",
                )
                return redirect(f"{request.path}?event_id={ev.id}#participations")

        # 4. Sauvegarder les présences & scores d'un événement
        if action == "sauvegarder_presences":
            ev = get_object_or_404(EvenementAlliance, id=request.POST.get("event_id"))
            for part in ev.participations.all():
                statut = request.POST.get(f"statut_{part.id}")
                score = request.POST.get(f"score_{part.id}")
                rem = request.POST.get(f"rem_{part.id}", "")
                if statut in ("PRESENT", "ABSENT", "EXCUSE"):
                    part.statut = statut
                if score is not None:
                    part.score_degats = max(0, int(score or 0))
                part.commentaire = rem.strip()
                part.save()
            messages.success(
                request, f"💾 Participations enregistrées pour « {ev.titre} »."
            )
            return redirect(f"{request.path}?event_id={ev.id}#participations")

        # 5. Promouvoir ou rétrograder un joueur (R1 / R2 / R3)
        if action == "changer_grade_joueur":
            joueur = get_object_or_404(JoueurAlliance, id=request.POST.get("joueur_id"))
            nouveau_grade = request.POST.get("nouveau_grade", "").upper()
            if (
                nouveau_grade in ("R1", "R2", "R3", "R4", "R5")
                and joueur.role_alliance != nouveau_grade
            ):
                ancien_grade = joueur.role_alliance
                joueur.role_alliance = nouveau_grade
                joueur.save(update_fields=["role_alliance"])
                if joueur.compte_utilisateur:
                    joueur.compte_utilisateur.role_alliance = nouveau_grade
                    joueur.compte_utilisateur.save(update_fields=["role_alliance"])
                messages.success(
                    request,
                    f"🎖 Grade mis à jour pour {joueur.pseudo_jeu} : {ancien_grade} → {nouveau_grade}.",
                )
            return redirect("accounts:officier")

    # --- SYNCHRONISATION & LECTURE DU ROSTER ---
    # S'assure que tout compte existant a bien sa fiche JoueurAlliance
    for m in MembreAlliance.objects.filter(is_active=True):
        JoueurAlliance.objects.get_or_create(
            game_id=m.game_id,
            defaults={
                "compte_utilisateur": m,
                "pseudo_jeu": m.pseudo_jeu or m.game_id,
                "role_alliance": m.role_alliance,
                "niveau_tc": m.niveau_tc,
                "actif_dans_alliance": True,
            },
        )

    joueurs_actifs = list(
        JoueurAlliance.objects.filter(actif_dans_alliance=True)
        .select_related("compte_utilisateur")
        .prefetch_related(
            "compte_utilisateur__batiments",
            "compte_utilisateur__troupes",
            "compte_utilisateur__heros",
            "compte_utilisateur__inventaire_items",
            "releves_puissance",
            "participations_alliance",
        )
    )
    joueurs_partis = list(
        JoueurAlliance.objects.filter(actif_dans_alliance=False)
        .select_related("compte_utilisateur")
        .order_by("pseudo_jeu")
    )

    events_alliance = EvenementAlliance.objects.all().prefetch_related(
        "participations", "participations__joueur"
    )
    total_events = events_alliance.count()
    event_id = request.GET.get("event_id")
    event_actif = (
        events_alliance.filter(id=event_id).first()
        if event_id
        else events_alliance.first()
    )

    roster_data = []
    tot_puissance = 0
    tot_soldats = 0
    tot_truegold = 0
    nb_avec_compte = 0

    for j in joueurs_actifs:
        pwr, soldats = _puissance_et_soldats_joueur(j)
        tot_puissance += pwr
        tot_soldats += soldats

        # Évolution de puissance (relevés)
        releves = list(j.releves_puissance.all()[:2])
        if len(releves) >= 2:
            delta_pwr = releves[0].puissance_estimee - releves[1].puissance_estimee
        elif len(releves) == 1:
            delta_pwr = pwr - releves[0].puissance_estimee
        else:
            delta_pwr = 0

        # Stocks & détails troupes si le joueur a un compte sur le site
        u = j.compte_utilisateur
        if u is not None:
            nb_avec_compte += 1
            inv_map = {it.item: it.stock_actuel for it in u.inventaire_items.all()}
            tg = inv_map.get("Truegold (Or Pur)", 0)
            acc_univ_h = inv_map.get("Accélérateurs Universels (min)", 0) // 60
            eclats_or = inv_map.get("Éclats Héros Mythique (Or)", 0)
            visions = inv_map.get("Visions d'Artisan (Artisan's Vision)", 0)
            troupes_detail = " / ".join(
                f"{t.classe[:3]} {t.tier_actuel} ({t.effectif_total // 1000}k)"
                for t in u.troupes.all()
            )
            tot_truegold += tg
        else:
            tg = acc_univ_h = eclats_or = visions = None
            troupes_detail = f"{soldats // 1000}k soldats (manuel)" if soldats else "—"

        # Taux de participation aux événements d'alliance
        nb_pres = j.participations_alliance.filter(statut="PRESENT").count()
        taux_presence = int((nb_pres / total_events) * 100) if total_events > 0 else 100

        roster_data.append(
            {
                "joueur": j,
                "a_un_compte": u is not None,
                "puissance": pwr,
                "delta_pwr": delta_pwr,
                "soldats": soldats,
                "troupes_detail": troupes_detail,
                "truegold": tg,
                "acc_univ_h": acc_univ_h,
                "eclats_or": eclats_or,
                "visions": visions,
                "nb_pres": nb_pres,
                "total_events": total_events,
                "taux_presence": taux_presence,
            }
        )

    roster_data.sort(key=lambda x: x["puissance"], reverse=True)

    # --- CALCUL DES RECOMMANDATIONS DE GRADE (R2 <-> R3) ---
    puissances_triees = [r["puissance"] for r in roster_data if r["puissance"] > 0]
    if puissances_triees:
        # Seuil R3 = Top 35% de l'alliance ; Seuil maintien = Médiane (Top 50%)
        idx_top35 = min(len(puissances_triees) - 1, int(len(puissances_triees) * 0.35))
        idx_mediane = len(puissances_triees) // 2
        seuil_puissance_r3 = puissances_triees[idx_top35]
        seuil_puissance_maintien = puissances_triees[idx_mediane]
    else:
        seuil_puissance_r3 = 70_000_000
        seuil_puissance_maintien = 55_000_000

    for row in roster_data:
        grade = row["joueur"].role_alliance
        pwr = row["puissance"]
        delta = row["delta_pwr"]
        taux = row["taux_presence"]

        if grade in ("R4", "R5"):
            row["conseil_grade"] = {
                "code": "CADRE",
                "label": "👑 Cadre nommé",
                "raison": "Nomination R4/R5",
                "cible": None,
            }
        elif grade == "R1":
            row["conseil_grade"] = {
                "code": "R1_INFO",
                "label": "⏳ Essai / Blâme / Inactif",
                "raison": row["joueur"].notes_r4 or "En observation",
                "cible": "R2"
                if (total_events > 0 and taux >= 60) or delta > 0
                else None,
            }
        elif grade == "R2":
            if total_events >= 3 and taux == 0 and delta <= 0:
                row["conseil_grade"] = {
                    "code": "VERS_R1",
                    "label": "⚠️ Inactif (→ R1 ?)",
                    "raison": "0% présence & aucune hausse",
                    "cible": "R1",
                }
            elif (
                total_events > 0 and taux >= 75 and pwr >= seuil_puissance_maintien
            ) or (pwr >= seuil_puissance_r3 and (total_events == 0 or taux >= 60)):
                motif = (
                    f"Assiduité {taux}% + {pwr / 1_000_000:.1f}M"
                    if total_events > 0
                    else f"Top 35% puissance ({pwr / 1_000_000:.1f}M)"
                )
                row["conseil_grade"] = {
                    "code": "PROMOUVOIR_R3",
                    "label": "⬆️ Promouvoir R3",
                    "raison": motif,
                    "cible": "R3",
                }
            else:
                row["conseil_grade"] = {
                    "code": "MAINTENIR",
                    "label": "✓ Maintenir R2",
                    "raison": "En progression" if delta > 0 else "Standard",
                    "cible": None,
                }
        elif grade == "R3":
            if total_events >= 3 and taux == 0 and delta <= 0:
                row["conseil_grade"] = {
                    "code": "VERS_R1",
                    "label": "⚠️ Inactif (→ R1 ?)",
                    "raison": "0% présence aux events",
                    "cible": "R1",
                }
            elif (total_events >= 2 and taux < 50) or (
                pwr < seuil_puissance_maintien and delta <= 0
            ):
                motif = (
                    f"Présence faible ({taux}%)"
                    if (total_events >= 2 and taux < 50)
                    else f"Sous médiane ({pwr / 1_000_000:.1f}M)"
                )
                row["conseil_grade"] = {
                    "code": "RETROGRADER_R2",
                    "label": "⬇️ Rétrograder R2",
                    "raison": motif,
                    "cible": "R2",
                }
            else:
                row["conseil_grade"] = {
                    "code": "MAINTENIR",
                    "label": "✓ Maintenir R3",
                    "raison": f"Assiduité {taux}%"
                    if total_events > 0
                    else "Puissance solide",
                    "cible": None,
                }

    return render(
        request,
        "accounts/officier_alliance.html",
        {
            "roster_data": roster_data,
            "joueurs_partis": joueurs_partis,
            "nb_membres": len(roster_data),
            "nb_avec_compte": nb_avec_compte,
            "nb_sans_compte": len(roster_data) - nb_avec_compte,
            "tot_puissance": tot_puissance,
            "tot_soldats": tot_soldats,
            "tot_truegold": tot_truegold,
            "events_alliance": events_alliance[:15],
            "event_actif": event_actif,
            "participations_actives": event_actif.participations.select_related(
                "joueur"
            )
            if event_actif
            else [],
            "types_event_alliance": EvenementAlliance.TYPES_CHOICES,
        },
    )

from django.utils import timezone
from core.vip_engine import (
    BOUTIQUE_VIP_ARTICLES,
    PALIERS_VIP,
    XP_VIP_POUR_NIVEAU_SUIVANT,
    analyser_progression_vip,
    calculer_xp_quotidienne_vip,
)
from .models import EtatVIPJoueur, InventaireItem

ITEM_GEMMES = "Gemmes (Hero Roulette - 1500/tirage)"


def _appliquer_gain_xp_vip(etat_vip: EtatVIPJoueur, gain_xp: int) -> None:
    """Ajoute de l'XP VIP et monte automatiquement de niveau(x) si les seuils sont atteints."""
    lvl = max(1, min(12, int(etat_vip.niveau_vip or 1)))
    xp = max(0, int(etat_vip.xp_vip_actuelle or 0)) + max(0, int(gain_xp))
    while lvl < 12:
        seuil = XP_VIP_POUR_NIVEAU_SUIVANT.get(lvl, 0)
        if seuil > 0 and xp >= seuil:
            xp -= seuil
            lvl += 1
        else:
            break
    if lvl >= 12:
        lvl = 12
        xp = 0
    etat_vip.niveau_vip = lvl
    etat_vip.xp_vip_actuelle = xp


@login_required
def vip_academy(request):
    etat_vip, _ = EtatVIPJoueur.objects.get_or_create(joueur=request.user)
    aujourd_hui = timezone.localdate()

    inv_gemmes, _ = InventaireItem.objects.get_or_create(
        joueur=request.user,
        item=ITEM_GEMMES,
        defaults={"categorie": "Monnaies & Gemmes", "stock_actuel": 0},
    )

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_vip":
            lvl = max(1, min(12, int(request.POST.get("niveau_vip") or 1)))
            seuil = XP_VIP_POUR_NIVEAU_SUIVANT.get(lvl, 0)
            xp = max(0, int(request.POST.get("xp_vip_actuelle") or 0))
            if seuil > 0:
                xp = min(seuil - 1, xp)
            else:
                xp = 0
            etat_vip.niveau_vip = lvl
            etat_vip.xp_vip_actuelle = xp
            etat_vip.jours_consecutifs = max(1, int(request.POST.get("jours_consecutifs") or 1))
            etat_vip.save()
            messages.success(request, f"✅ Statut VIP {lvl} enregistré !")
            return redirect("accounts:vip")

        elif action == "reclamer_connexion":
            if etat_vip.connexion_reclamee_date == aujourd_hui:
                messages.warning(request, "⏳ Bonus quotidien de connexion VIP déjà réclamé aujourd'hui.")
            else:
                etat_vip.jours_consecutifs += 1
                gain = calculer_xp_quotidienne_vip(etat_vip.jours_consecutifs)
                _appliquer_gain_xp_vip(etat_vip, gain)
                etat_vip.connexion_reclamee_date = aujourd_hui
                etat_vip.save()
                messages.success(
                    request,
                    f"📅 Jour {etat_vip.jours_consecutifs} validé : +{gain} XP VIP ajoutés (Niveau VIP {etat_vip.niveau_vip}) !",
                )
            return redirect("accounts:vip")

        elif action == "reclamer_coffre":
            if etat_vip.coffre_reclame_date == aujourd_hui:
                messages.warning(request, "⏳ Coffre quotidien VIP déjà réclamé aujourd'hui.")
            else:
                palier = PALIERS_VIP[max(1, min(12, etat_vip.niveau_vip))]
                ajouts = []
                for lot in palier["coffre_quotidien"]:
                    it_obj, _ = InventaireItem.objects.get_or_create(
                        joueur=request.user,
                        item=lot["item"],
                        defaults={"categorie": "VIP & Coffres", "stock_actuel": 0},
                    )
                    it_obj.stock_actuel += lot["qte"]
                    it_obj.save(update_fields=["stock_actuel"])
                    ajouts.append(f"+{lot['qte']} {lot['item']}")
                etat_vip.coffre_reclame_date = aujourd_hui
                etat_vip.save(update_fields=["coffre_reclame_date"])
                messages.success(request, f"🎁 Coffre VIP {etat_vip.niveau_vip} crédité : {', '.join(ajouts)} !")
            return redirect("accounts:vip")

        elif action == "convertir_gemmes":
            xp_souhaitee = max(0, int(request.POST.get("xp_a_acheter") or 0))
            # Arrondit au multiple de 10 XP supérieur (palier minimum en jeu : 10 XP = 20 Gemmes)
            xp_achetee = ((xp_souhaitee + 9) // 10) * 10
            cout_gemmes = xp_achetee * 2

            if xp_achetee <= 0:
                messages.warning(request, "Indiquez une quantité d'XP VIP supérieure à 0.")
            elif inv_gemmes.stock_actuel < cout_gemmes:
                messages.error(
                    request,
                    f"❌ Gemmes insuffisantes : {cout_gemmes:,} 💎 requis pour +{xp_achetee:,} XP VIP ({inv_gemmes.stock_actuel:,} 💎 disponibles).",
                )
            else:
                inv_gemmes.stock_actuel -= cout_gemmes
                inv_gemmes.save(update_fields=["stock_actuel"])
                _appliquer_gain_xp_vip(etat_vip, xp_achetee)
                etat_vip.save()
                messages.success(
                    request,
                    f"💎 {cout_gemmes:,} Gemmes dépensées ➡ +{xp_achetee:,} XP VIP ajoutés (Niveau VIP {etat_vip.niveau_vip}) !",
                )
            return redirect("accounts:vip")

        elif action == "acheter_boutique":
            item_nom = request.POST.get("item_nom", "").strip()
            qte = max(1, int(request.POST.get("quantite") or 1))
            art = next((a for a in BOUTIQUE_VIP_ARTICLES if a["item"] == item_nom), None)
            if not art:
                messages.error(request, "Article introuvable.")
            elif etat_vip.niveau_vip < art["vip_req"]:
                messages.error(request, f"🔒 Niveau VIP {art['vip_req']} requis.")
            else:
                qte = min(qte, art["limite_hebdo"])
                cout_total = art["prix_gemmes"] * qte
                if inv_gemmes.stock_actuel < cout_total:
                    messages.error(request, f"❌ Gemmes insuffisantes ({cout_total:,} 💎 requis).")
                else:
                    inv_gemmes.stock_actuel -= cout_total
                    inv_gemmes.save(update_fields=["stock_actuel"])
                    qte_item = qte * art.get("qte_lot", 1)
                    it_cible, _ = InventaireItem.objects.get_or_create(
                        joueur=request.user,
                        item=art["item"],
                        defaults={"categorie": "Boutique VIP", "stock_actuel": 0},
                    )
                    it_cible.stock_actuel += qte_item
                    it_cible.save(update_fields=["stock_actuel"])
                    messages.success(
                        request,
                        f"🛒 Achat Boutique VIP : +{qte_item:,} {art['item']} (-{cout_total:,} 💎) !",
                    )
            return redirect("accounts:vip")

    bilan_vip = analyser_progression_vip(
        niveau_vip=etat_vip.niveau_vip,
        xp_actuelle=etat_vip.xp_vip_actuelle,
        jours_consecutifs=etat_vip.jours_consecutifs,
        gemmes_dispo=inv_gemmes.stock_actuel,
        coffre_reclame_auj=(etat_vip.coffre_reclame_date == aujourd_hui),
    )
    bilan_vip["connexion_reclamee_auj"] = (etat_vip.connexion_reclamee_date == aujourd_hui)

    return render(
        request,
        "accounts/vip.html",
        {
            "etat_vip": etat_vip,
            "bilan": bilan_vip,
            "gemmes_dispo": inv_gemmes.stock_actuel,
        },
    )
