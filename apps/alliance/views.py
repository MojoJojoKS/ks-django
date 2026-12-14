import csv
import io
import json
import re
import secrets
import uuid
import tempfile
from pathlib import Path
from datetime import timezone as dt_timezone


from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, JsonResponse
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_POST

from apps.accounts.models import MembreAlliance
from apps.events.models import (
    EvenementAlliance as EvenementAgenda,
    ModeleEvenement,
    PresetEvenementAlliance,
)
from core.alliance_vikings_engine import generer_groupes_vikings
from core.castle_battle_engine import (
    CHECKLIST_CASTLE_BATTLE,
    MODES_CASTLE_BATTLE,
    TABLE_TOURELLES,
    generer_plan_castle_battle,
)
from core.mightpulse_client import MightPulseClient, MightPulseError
from core.swordland_engine import (
    BATIMENTS_SWORDLAND,
    CHECKLIST_SWORDLAND,
    PHASES_SWORDLAND,
    SCENARIOS_SWORDLAND,
    generer_plan_swordland,
)
from core.tri_alliance_engine import (
    CHECKLIST_OFFICIERS_TAC,
    GUIDE_3_ESCOUADES,
    PHASES_TRI_ALLIANCE,
    generer_plan_tri_alliance,
)

from django.db import models

from .models import (
    AttributionMedaille,
    ConfigurationServeur,
    DistributionRessourceSanctuaire,
    EvenementAlliance,
    JoueurAlliance,
    MedailleAlliance,
    ParticipationMembre,
    PriseSanctuaire,
    RelevePuissanceMembre,
    TypeRessourceSanctuaire,
    AliasJoueurAlliance,
    PlanBearTrap,
)


BEAR_OCR_TMP_DIR = Path(tempfile.gettempdir()) / "kingshot_bear_ocr"


MULTIPLICATEURS_TIER = {"T6": 18, "T7": 26, "T8": 38, "T9": 55, "T10": 80, "T11": 115}

PRESETS_DEFAUT_R4 = (
    (
        "BEAR",
        "🐻 Bear Trap",
        "🐻 Bear Trap — Chasse à l'Ours",
        "BEAR",
        "",
        0,
        "Ralliements lancés par les R4/R5 uniquement. Rejoignez avec Chen / Yeonwoo / Amadeus en 1er slot (ratio 10/10/80).",
        1,
    ),
    (
        "CHAMPIONSHIP",
        "🏆 Championship",
        "🏆 Alliance Championship (Inscription & Voies)",
        "CHAMPIONSHIP",
        "",
        5,
        "Activez vos buffs (Pets, Marshal, ATK%) AVANT de valider votre inscription (50% Inf / 20% Cav / 30% Arch). Suivez la voie attribuée.",
        2,
    ),
    (
        "SWORDLAND",
        "⚔️ Swordland",
        "⚔️ Swordland Showdown",
        "SWORDLAND",
        "",
        1,
        "Présence vocale recommandée 15 min avant le début. Priorité aux sanctuaires et téléportations coordonnées.",
        3,
    ),
    (
        "KVK",
        "👑 KvK",
        "👑 Kingdom of Power (KvK Prep & Castle)",
        "KVK",
        "",
        6,
        "Gardez tous vos accélérateurs, Truegold, Forgehammers et éclats de héros pour les jours correspondants de la semaine KvK.",
        4,
    ),
    (
        "VOYAGE",
        "⛵ Voyage",
        "⛵ Voyage of Light",
        "SPECIAL",
        "voyage-of-light",
        3,
        "Utilisez le simulateur lié pour optimiser vos itinéraires et vos pièces d'événement.",
        5,
    ),
    (
        "BREW",
        "🧪 Brew",
        "🧪 Brew Workshop",
        "SPECIAL",
        "brew-workshop",
        3,
        "Ouvrez le solveur Brew Workshop pour trouver les combinaisons exactes sans gaspiller d'ingrédients.",
        6,
    ),
    (
        "BUCCANEER",
        "🏴‍☠️ Buccaneer",
        "🏴‍☠️ Buccaneer Bounty",
        "SPECIAL",
        "buccaneer-bounty",
        3,
        "Consultez le simulateur Buccaneer Bounty avant d'ouvrir vos coffres.",
        7,
    ),
)

PRESETS_DEFAUT_R4 = (
    (
        "BEAR",
        "🐻 Bear Trap",
        "🐻 Bear Trap — Chasse à l'Ours",
        "BEAR",
        "",
        0,
        "Ralliements lancés par les R4/R5 uniquement. Rejoignez avec Chen / Yeonwoo / Amadeus en 1er slot (ratio 10/10/80).",
        1,
    ),
    (
        "CHAMPIONSHIP",
        "🏆 Championship",
        "🏆 Alliance Championship (Inscription & Voies)",
        "CHAMPIONSHIP",
        "",
        5,
        "Activez vos buffs (Pets, Marshal, ATK%) AVANT de valider votre inscription (50% Inf / 20% Cav / 30% Arch). Suivez la voie attribuée.",
        2,
    ),
    (
        "SWORDLAND",
        "⚔️ Swordland",
        "⚔️ Swordland Showdown",
        "SWORDLAND",
        "",
        1,
        "Présence vocale recommandée 15 min avant le début. Priorité aux sanctuaires et téléportations coordonnées.",
        3,
    ),
    (
        "KVK",
        "👑 KvK",
        "👑 Kingdom of Power (KvK Prep & Castle)",
        "KVK",
        "",
        6,
        "Gardez tous vos accélérateurs, Truegold, Forgehammers et éclats de héros pour les jours correspondants de la semaine KvK.",
        4,
    ),
    (
        "VOYAGE",
        "⛵ Voyage",
        "⛵ Voyage of Light",
        "SPECIAL",
        "voyage-of-light",
        3,
        "Utilisez le simulateur lié pour optimiser vos itinéraires et vos pièces d'événement.",
        5,
    ),
    (
        "BREW",
        "🧪 Brew",
        "🧪 Brew Workshop",
        "SPECIAL",
        "brew-workshop",
        3,
        "Ouvrez le solveur Brew Workshop pour trouver les combinaisons exactes sans gaspiller d'ingrédients.",
        6,
    ),
    (
        "BUCCANEER",
        "🏴‍☠️ Buccaneer",
        "🏴‍☠️ Buccaneer Bounty",
        "SPECIAL",
        "buccaneer-bounty",
        3,
        "Consultez le simulateur Buccaneer Bounty avant d'ouvrir vos coffres.",
        7,
    ),
)

from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import MiseAJourKingTrack

@login_required
def liste_mises_a_jour(request):
    maintenant = timezone.now()
    mises_a_jour = MiseAJourKingTrack.objects.filter(
        active=True,
        date_ouverture_planif__lte=maintenant,
    ).order_by("-date_deploiement")
    return render(
        request,
        "alliance/mises_a_jour.html",
        {"mises_a_jour": mises_a_jour, "maintenant": maintenant},
    )

@login_required
@require_POST
def marquer_maj_lue(request, maj_id):
    request.session["maj_kt_lue_id"] = maj_id
    return redirect(request.META.get("HTTP_REFERER") or "/")


def obtenir_presets_evenements() -> tuple[list[PresetEvenementAlliance], dict]:
    """Charge les modèles rapides depuis la base et initialise ceux par défaut au premier lancement."""
    if not PresetEvenementAlliance.objects.exists():
        PresetEvenementAlliance.objects.bulk_create(
            [
                PresetEvenementAlliance(
                    code=c,
                    bouton_label=btn,
                    titre=t,
                    categorie=cat,
                    outil_slug=slug,
                    duree_jours=d,
                    consignes=cons,
                    ordre=o,
                )
                for c, btn, t, cat, slug, d, cons, o in PRESETS_DEFAUT_R4
            ]
        )

    presets_qs = list(PresetEvenementAlliance.objects.all())
    presets_dict = {
        p.code: {
            "titre": p.titre,
            "categorie": p.categorie,
            "outil_slug": p.outil_slug,
            "duree_jours": p.duree_jours,
            "consignes": p.consignes,
        }
        for p in presets_qs
    }
    return presets_qs, presets_dict


def _est_officier(user):
    return user.is_staff or user.is_superuser or user.role_alliance in ("R4", "R5")


def _normaliser_grade(grade_brut):
    g = str(grade_brut or "").strip()
    if any(mot in g.lower() for mot in ("chef", "leader", "r5")):
        return "R5"
    if g.upper() in ("R4", "R3", "R2", "R1"):
        return g.upper()
    return "R2"


def _puissance_et_soldats_joueur(joueur_roster):
    u = joueur_roster.compte_utilisateur
    if u is not None:
        pwr_bat = sum(
            (b.niveau_actuel * 85000) + (b.niveau_truegold * 450000)
            for b in u.batiments.all()
        )
        pwr_trp = 0
        soldats = 0
        for t in u.troupes.all():
            pwr_trp += t.effectif_total * MULTIPLICATEURS_TIER.get(t.tier_actuel, 55)
            soldats += t.effectif_total
        pwr_heros = sum(
            int(
                (h.niveau * 12000)
                + (h.etoiles * 280000)
                + (h.equipement_exclusif * 160000)
            )
            for h in u.heros.filter(actif=True)
        )
        pwr_calc = pwr_bat + pwr_trp + pwr_heros
        if pwr_calc > 0:
            return pwr_calc, soldats
    return joueur_roster.puissance_manuelle, joueur_roster.soldats_manuels


@login_required
def dashboard_alliance(request):
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5.")

    joueurs = list(
        JoueurAlliance.objects.filter(actif_dans_alliance=True)
        .select_related("compte_utilisateur")
        .prefetch_related(
            "compte_utilisateur__batiments",
            "compte_utilisateur__troupes",
            "compte_utilisateur__heros",
            "releves_puissance",
            "participations_alliance",
        )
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

    suivi_membres = []
    for j in joueurs:
        pwr_actuelle, soldats_actuels = _puissance_et_soldats_joueur(j)
        releves = list(j.releves_puissance.all()[:2])
        if len(releves) >= 2:
            delta_pwr = releves[0].puissance_estimee - releves[1].puissance_estimee
            delta_trp = releves[0].soldats_totaux - releves[1].soldats_totaux
        elif len(releves) == 1:
            delta_pwr = pwr_actuelle - releves[0].puissance_estimee
            delta_trp = soldats_actuels - releves[0].soldats_totaux
        else:
            delta_pwr = 0
            delta_trp = 0

        nb_pres = j.participations_alliance.filter(statut="PRESENT").count()
        taux_presence = int((nb_pres / total_events) * 100) if total_events > 0 else 100

        suivi_membres.append(
            {
                "joueur": j,
                "utilise_app": j.compte_utilisateur is not None,
                "puissance": pwr_actuelle,
                "delta_pwr": delta_pwr,
                "soldats": soldats_actuels,
                "delta_trp": delta_trp,
                "nb_pres": nb_pres,
                "total_events": total_events,
                "taux_presence": taux_presence,
            }
        )

    suivi_membres.sort(key=lambda x: x["puissance"], reverse=True)

    return render(
        request,
        "alliance/dashboard.html",
        {
            "suivi_membres": suivi_membres,
            "events_alliance": events_alliance[:15],
            "event_actif": event_actif,
            "participations_actives": event_actif.participations.select_related(
                "joueur"
            )
            if event_actif
            else [],
            "medailles_catalogue": MedailleAlliance.objects.all(),
        },
    )


@login_required
@require_POST
def activer_acces_joueur_roster(request, joueur_id):
    """Crée en 1 clic le compte de connexion (GameID + mot de passe généré) pour un membre du Roster."""
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    joueur = get_object_or_404(JoueurAlliance, id=joueur_id)

    if joueur.compte_utilisateur is not None:
        messages.info(
            request,
            f"ℹ️ {joueur.pseudo_jeu} possède déjà un accès actif (ID : {joueur.game_id}).",
        )
        return redirect("alliance:roster")

    if not joueur.game_id:
        messages.error(
            request,
            f"⚠️ Impossible de créer un accès pour {joueur.pseudo_jeu} : aucun Game ID renseigné.",
        )
        return redirect("alliance:roster")

    mdp_genere = f"KS-{secrets.randbelow(900000) + 100000}"

    compte_existant = MembreAlliance.objects.filter(game_id=joueur.game_id).first()
    if compte_existant:
        joueur.compte_utilisateur = compte_existant
        joueur.save(update_fields=["compte_utilisateur"])
        messages.success(
            request,
            f"✅ Compte existant relié pour {joueur.pseudo_jeu} (ID : {joueur.game_id}).",
        )
        return redirect("alliance:roster")

    nouveau_compte = MembreAlliance.objects.create_user(
        game_id=joueur.game_id,
        password=mdp_genere,
        pseudo_jeu=joueur.pseudo_jeu,
        role_alliance=joueur.role_alliance,
        tag_alliance=request.user.tag_alliance,
        niveau_tc=joueur.niveau_tc,
    )
    joueur.compte_utilisateur = nouveau_compte
    joueur.save(update_fields=["compte_utilisateur"])

    messages.success(
        request,
        f"🔑 Accès créé pour {joueur.pseudo_jeu} — Identifiant (Game ID) : {joueur.game_id} | Mot de passe : {mdp_genere}",
    )
    return redirect("alliance:roster")


@login_required
@require_POST
def reinitialiser_mdp_joueur(request, joueur_id):
    """Génère un nouveau mot de passe provisoire pour un membre ayant déjà un compte."""
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    joueur = get_object_or_404(JoueurAlliance, id=joueur_id)
    compte = joueur.compte_utilisateur

    if compte is None:
        messages.error(
            request, f"⚠️ {joueur.pseudo_jeu} n'a pas encore de compte actif."
        )
        return redirect("alliance:roster")

    nouveau_mdp = f"KS-{secrets.randbelow(900000) + 100000}"
    compte.set_password(nouveau_mdp)
    compte.save(update_fields=["password"])

    messages.success(
        request,
        f"🔄 Mot de passe réinitialisé pour {joueur.pseudo_jeu} — Identifiant (Game ID) : {compte.game_id} | Nouveau mot de passe : {nouveau_mdp}",
    )
    return redirect("alliance:roster")


@login_required
@require_POST
def ajouter_membre_roster_sans_compte(request):
    """Importe un CSV (`Name,ID,Rank,Current power,TG level`) ou met à jour un membre manuellement."""
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    aujourd_hui = timezone.localdate()

    fichier_csv = request.FILES.get("csv_file")
    if fichier_csv:
        contenu_texte = fichier_csv.read().decode("utf-8-sig")
        lecteur = csv.DictReader(io.StringIO(contenu_texte))
        ajouts = 0
        ids_ou_pseudos_presents = set()

        for row in lecteur:
            row_clean = {
                str(k).strip().lower(): str(v or "").replace("\xa0", " ").strip()
                for k, v in row.items()
                if k
            }
            pseudo = (
                row_clean.get("name") or row_clean.get("nom") or row_clean.get("pseudo")
            )
            if not pseudo:
                continue

            gid = (
                row_clean.get("id")
                or row_clean.get("game_id")
                or row_clean.get("gameid")
                or None
            )
            grade = _normaliser_grade(
                row_clean.get("rang")
                or row_clean.get("rank")
                or row_clean.get("grade")
                or "R2"
            )
            pwr_str = re.sub(
                r"\D",
                "",
                row_clean.get("puissance actuelle")
                or row_clean.get("current power")
                or row_clean.get("puissance")
                or row_clean.get("power")
                or "0",
            )
            puissance = int(pwr_str) if pwr_str else 0
            tg_level = (
                row_clean.get("niveau tg")
                or row_clean.get("tg level")
                or row_clean.get("tc")
                or row_clean.get("niveau_tc")
                or "TC 30"
            )

            defaults_data = {
                "pseudo_jeu": pseudo,
                "role_alliance": grade,
                "puissance_manuelle": puissance,
                "niveau_tc": tg_level,
                "actif_dans_alliance": True,
            }

            if gid:
                defaults_data["game_id"] = gid
                joueur_obj = (
                    JoueurAlliance.objects.filter(game_id=gid).first()
                    or JoueurAlliance.objects.filter(pseudo_jeu__iexact=pseudo).first()
                )
                if joueur_obj:
                    for k_attr, v_attr in defaults_data.items():
                        setattr(joueur_obj, k_attr, v_attr)
                    joueur_obj.save()
                else:
                    joueur_obj = JoueurAlliance.objects.create(**defaults_data)
            else:
                joueur_obj, _ = JoueurAlliance.objects.update_or_create(
                    pseudo_jeu=pseudo, defaults=defaults_data
                )

            if joueur_obj.compte_utilisateur:
                u = joueur_obj.compte_utilisateur
                u.pseudo_jeu = pseudo
                u.role_alliance = grade
                u.niveau_tc = tg_level
                u.save(update_fields=["pseudo_jeu", "role_alliance", "niveau_tc"])

            RelevePuissanceMembre.objects.update_or_create(
                joueur=joueur_obj,
                date_releve=aujourd_hui,
                defaults={
                    "puissance_estimee": puissance,
                    "soldats_totaux": joueur_obj.soldats_manuels,
                    "niveau_tc": tg_level,
                },
            )
            ids_ou_pseudos_presents.add(joueur_obj.id)
            ajouts += 1

        if request.POST.get("desactiver_absents") == "on" and ids_ou_pseudos_presents:
            JoueurAlliance.objects.exclude(id__in=ids_ou_pseudos_presents).update(
                actif_dans_alliance=False
            )

        messages.success(
            request,
            f"✅ {ajouts} membre(s) importé(s) depuis le CSV (IDs, Grades, Puissances & Niveaux TG mis à jour).",
        )

    pseudo_uniq = request.POST.get("pseudo_jeu", "").replace("\xa0", " ").strip()
    if pseudo_uniq:
        gid = request.POST.get("game_id", "").strip() or None
        JoueurAlliance.objects.update_or_create(
            pseudo_jeu=pseudo_uniq,
            defaults={
                "game_id": gid,
                "role_alliance": _normaliser_grade(
                    request.POST.get("role_alliance", "R2")
                ),
                "niveau_tc": request.POST.get("niveau_tc", "TC 30").strip(),
                "puissance_manuelle": int(request.POST.get("puissance_manuelle") or 0),
                "actif_dans_alliance": True,
            },
        )
        messages.success(request, f"✅ {pseudo_uniq} enregistré dans le Roster.")

    return redirect("alliance:roster")


@login_required
@require_POST
def capturer_releve_puissance(request):
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")
    aujourd_hui = timezone.localdate()
    joueurs = JoueurAlliance.objects.filter(actif_dans_alliance=True).select_related(
        "compte_utilisateur"
    )
    for j in joueurs:
        pwr, soldats = _puissance_et_soldats_joueur(j)
        RelevePuissanceMembre.objects.update_or_create(
            joueur=j,
            date_releve=aujourd_hui,
            defaults={
                "puissance_estimee": pwr,
                "soldats_totaux": soldats,
                "niveau_tc": j.niveau_tc,
            },
        )
    messages.success(
        request,
        f"📸 Relevé capturé pour les {joueurs.count()} membres du roster au {aujourd_hui}.",
    )
    return redirect("alliance:roster")


@login_required
@require_POST
def creer_evenement_alliance(request):
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    from datetime import timedelta
    from django.utils.text import slugify
    from apps.events.models import CategorieEvenement, ProgrammationEvenementAlliance

    titre = request.POST.get("titre", "").strip()
    categorie = request.POST.get("categorie", "AUTRE").strip()
    url_outil = request.POST.get("outil_slug", "").strip()
    duree_jours = max(0, int(request.POST.get("duree_jours") or 0))
    consignes = request.POST.get("consignes", "").strip()
    d_str = request.POST.get("date_heure_utc", "").strip()

    dt = parse_datetime(d_str)
    if not titre or not dt:
        messages.error(
            request, "⚠️ Veuillez renseigner un titre et une date/heure UTC valides."
        )
        return redirect("alliance:commandement_r4")

    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, dt_timezone.utc)

    dt_fin = dt + timedelta(
        days=duree_jours,
        hours=23 if duree_jours == 0 else 0,
        minutes=59 if duree_jours == 0 else 0,
    )


    ProgrammationEvenementAlliance.objects.create(
        type_event=categorie,
        titre_personnalise=titre,
        url_outil=url_outil,
        date_debut=dt,
        date_fin=dt_fin,
        consignes=consignes,
    )

    if request.POST.get("memoriser_preset"):
        code_gen = slugify(titre)[:50] or f"evt-{uuid.uuid4().hex[:6]}"
        CategorieEvenement.objects.update_or_create(
            code=code_gen,
            defaults={
                "nom": titre,
                "duree_defaut": duree_jours,
                "url_simulateur": url_outil,
                "actif": True,
            },
        )

    messages.success(
        request,
        f"📅 Événement « {titre} » publié dans l'Agenda Officiel et synchronisé sur /events/ !",
    )
    return redirect("alliance:commandement_r4")


@login_required
@require_POST
def sauvegarder_participations(request, event_id):
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")
    ev = get_object_or_404(EvenementAlliance, id=event_id)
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
    return redirect(f"/alliance/?event_id={ev.id}")


@login_required
def commandement_r4_r5(request):
    """Centre de commandement unifié R4/R5 : Agenda officiel, Simulateurs et Roster."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5.")

    from apps.events.models import CategorieEvenement, ProgrammationEvenementAlliance
    from apps.events.models import BoutiqueEvenement, EvenementBoutiqueModele

    # Identifie les boutiques temporaires (liées à des mini-événements périodiques)
    MOTS_TEMPORAIRES = ("champagne", "emporium", "buccaneer", "adventure stall", "waypost", "tundra", "mystère", "mystery")

    if request.method == "POST" and request.POST.get("action") == "toggle_boutiques_temporaires":
        ids_actives = {int(x) for x in request.POST.getlist("boutiques_actives") if x.isdigit()}
        for b in BoutiqueEvenement.objects.all():
            if any(m in b.nom.lower() for m in MOTS_TEMPORAIRES):
                nouvel_etat = b.id in ids_actives
                if b.actif != nouvel_etat:
                    b.actif = nouvel_etat
                    b.save(update_fields=["actif"])

        # Synchronise également les modèles JSON correspondants (ex: Champagne Fair)
        cf_active = BoutiqueEvenement.objects.filter(nom__icontains="champagne", actif=True).exists()
        EvenementBoutiqueModele.objects.filter(slug="champagne-fair").update(actif=cf_active)

        messages.success(request, "🛒 Visibilité des boutiques temporaires mise à jour sur /events/ !")
        return redirect("alliance:commandement_r4")

    boutiques_temporaires = [
        b for b in BoutiqueEvenement.objects.all().order_by("ordre", "nom")
        if any(m in b.nom.lower() for m in MOTS_TEMPORAIRES)
    ]

    presets_init = [
        ("bear-trap", "🐻 Bear Trap", 0, "/alliance/bear-trap/", 1),
        ("mobilisation", "📌 Mobilisation d'Alliance", 6, "", 2),
        ("championship", "🏆 Championship", 5, "", 3),
        ("swordland", "⚔️ Swordland", 1, "/alliance/swordland/", 4),
        ("kvk", "👑 KvK Prep", 5, "/events/kvk/", 5),
        ("strongest-governor", "👑 Strongest Governor (SoG)", 7, "/events/sog/", 6),
        ("officer-project", "🎖️ Officer Project", 2, "/events/officer-project/", 7),
        ("hero-roulette", "🎡 Hero Roulette", 2, "/events/roulette/", 8),
        ("mystic-divination", "🔮 Mystic Divination", 2, "/events/mystic-divination/", 9),
        ("champagne-fair", "🥂 Champagne Fair", 2, "/events/?event=champagne-fair", 10),
        ("buccaneer-bounty", "🏴‍☠️ Buccaneer Bounty", 7, "/events/buccaneer/", 11),
        ("waypost-sojourner", "🧭 Waypost Sojourner", 5, "/events/waypost/", 12),
        ("governor-duel", "⚔️ Governor Duel (3v3)", 6, "/events/governor-duel/", 13),
        ("treasure-raiders", "⛏️ Treasure Raiders", 5, "/events/treasure-raiders/", 14),
    ]

    for code, nom, duree, url_sim, ordre in presets_init:
        CategorieEvenement.objects.update_or_create(
            code=code,
            defaults={
                "nom": nom,
                "duree_defaut": duree,
                "url_simulateur": url_sim,
                "ordre": ordre,
            },
        )


    categories = list(CategorieEvenement.objects.all())
    presets_json = {
        cat.code: {
            "titre": cat.nom,
            "type_event": cat.code,
            "duree": cat.duree_defaut,
            "url_outil": cat.url_simulateur,
            "url_simulateur": cat.url_simulateur,
            "consignes": getattr(cat, "consignes_defaut", ""),
        }
        for cat in categories
    }




    simulateurs_disponibles = [
        ("", "Aucun outil lié (Annonce simple)"),
        ("/events/kvk/", "👑 Planificateur KvK Prep (J1–J5)"),
        ("/events/sog/", "👑 Planificateur Strongest Governor (7 Jours)"),
        ("/events/governor-duel/", "⚔️ Governor Duel (3 Escouades & Solveur 3v3)"),
        ("/events/buccaneer/", "🏴‍☠️ Simulateur Buccaneer Bounty"),
        ("/events/waypost/", "🧭 Simulateur Waypost Sojourner & Adventure Stall"),
        ("/events/?event=champagne-fair", "🥂 Champagne Fair (Recyclage & Foire)"),
        ("/events/officer-project/", "🎖️ Calculateur Officer Project (Type 1 & 2)"),
        ("/events/roulette/", "🎡 Simulateur Hero Roulette (Lucky Wheel)"),
        ("/events/mystic-divination/", "🔮 Simulateur Mystic Divination"),
        ("/events/synergies/", "🔀 Matrice Multi-Événements"),
        ("/alliance/bear-trap/", "🐻 Bear Trap & OCR"),
        ("/events/treasure-raiders/", "⛏️ Simulateur Treasure Raiders (Étages & Pioches)"),
    ]




    membres_actifs = JoueurAlliance.objects.filter(
        actif_dans_alliance=True
    ).select_related("compte_utilisateur")
    config_serveur, _ = ConfigurationServeur.objects.get_or_create(id=1)
    evenements_agenda = ProgrammationEvenementAlliance.objects.order_by("-date_debut")

    from datetime import timedelta
    from core.supercycle_engine import evaluer_jour_supercycle

    now_utc = timezone.now()
    decalage_cycle = int(getattr(config_serveur, "decalage_cycle_jours", 0) or 0)
    sc_auj = evaluer_jour_supercycle(now_utc.date(), decalage_jours=decalage_cycle)
    lundi_semaine = now_utc.replace(
        hour=0, minute=0, second=0, microsecond=0
    ) - timedelta(days=now_utc.weekday())
    dimanche_semaine = lundi_semaine + timedelta(days=6, hours=23, minutes=59)

    semaine_deja_programmee = ProgrammationEvenementAlliance.objects.filter(
        date_fin__gte=lundi_semaine,
        date_debut__lte=dimanche_semaine,
        type_event__icontains=sc_auj["semaine_code"],
    ).exists()

    # Si la semaine actuelle est déjà programmée (ou qu'on est le week-end), propose la semaine prochaine !
    if semaine_deja_programmee or now_utc.weekday() >= 4:
        lundi_cible = lundi_semaine + timedelta(days=7)
        dimanche_cible = lundi_cible + timedelta(days=6, hours=23, minutes=59)
        sc_cible = evaluer_jour_supercycle(lundi_cible.date(), decalage_jours=decalage_cycle)
    else:
        lundi_cible = lundi_semaine
        dimanche_cible = dimanche_semaine
        sc_cible = sc_auj

    cible_deja_programmee = ProgrammationEvenementAlliance.objects.filter(
        date_fin__gte=lundi_cible,
        date_debut__lte=dimanche_cible,
        type_event__icontains=sc_cible["semaine_code"],
    ).exists()

    kvk_auto_info = None
    if not cible_deja_programmee:
        code_up = sc_cible["semaine_code"].upper()
        outil_cible = (
            "/events/sog/"
            if ("GOUVERNEUR" in code_up or "SOG" in code_up)
            else sc_cible["outil"]
        )
        kvk_auto_info = {
            "semaine_nom": sc_cible["semaine_nom"],
            "semaine_code": sc_cible["semaine_code"],
            "outil": outil_cible,
            "debut_iso": lundi_cible.strftime("%Y-%m-%dT%H:%M"),
            "debut_str": lundi_cible.strftime("%d/%m/%Y %H:%M"),
            "fin_str": dimanche_cible.strftime("%d/%m/%Y %H:%M"),
            "jour_actuel": now_utc.weekday() + 1,
        }


    return render(
        request,
        "alliance/commandement_r4.html",
        {
            "membres_actifs": membres_actifs,
            "config_serveur": config_serveur,
            "evenements_agenda": evenements_agenda,
            "categories": categories,
            "simulateurs_disponibles": simulateurs_disponibles,
            "presets_json": presets_json,
            "kvk_auto_info": kvk_auto_info,
            "boutiques_temporaires": boutiques_temporaires,
        },
    )


@login_required
@require_POST
def deployer_modele_alliance(request, modele_id):
    """Instancie un ModeleEvenement (récurrent ou ponctuel) pour tous les joueurs ayant un compte."""
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    modele = get_object_or_404(ModeleEvenement, id=modele_id)
    date_debut_str = request.POST.get("date_debut")
    date_cible = (
        timezone.datetime.fromisoformat(date_debut_str).date()
        if date_debut_str
        else modele.prochaine_date_debut
    )

    comptes = MembreAlliance.objects.filter(is_active=True)
    for compte in comptes:
        modele.instancier_pour_joueur(compte, date_debut=date_cible)

    messages.success(
        request,
        f"🚀 Événement « {modele.nom} » (début : {date_cible.strftime('%d/%m/%Y')}) déployé pour {comptes.count()} membre(s) !",
    )
    return redirect("alliance:commandement_r4")


@login_required
@require_POST
def creer_modele_ponctuel_r4(request):
    """Permet à un R4/R5 de créer un événement ponctuel (sans récurrence) et de le déployer."""
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    nom = request.POST.get("nom", "").strip()
    duree = max(1, int(request.POST.get("duree_jours") or 3))
    recurrence = max(0, int(request.POST.get("recurrence_jours") or 0))
    date_str = (
        request.POST.get("prochaine_date_debut") or timezone.localdate().isoformat()
    )
    date_cible = timezone.datetime.fromisoformat(date_str).date()

    if nom:
        modele, _ = ModeleEvenement.objects.update_or_create(
            nom=nom,
            defaults={
                "duree_jours": duree,
                "recurrence_jours": recurrence,
                "prochaine_date_debut": date_cible,
                "actif": True,
            },
        )
        if request.POST.get("deployer_maintenant") == "on":
            comptes = MembreAlliance.objects.filter(is_active=True)
            for compte in comptes:
                modele.instancier_pour_joueur(compte, date_debut=date_cible)
            messages.success(
                request, f"✅ Événement « {nom} » créé et déployé à toute l'alliance !"
            )
        else:
            messages.success(request, f"✅ Événement « {nom} » ajouté au catalogue.")

    return redirect("alliance:commandement_r4")


@login_required
@require_POST
def synchroniser_serveur_mightpulse(request):
    """Enregistre la config API MightPulse et synchronise l'âge exact du serveur (date_ouverture_serveur)."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5.")

    config, _ = ConfigurationServeur.objects.get_or_create(id=1)

    kid_str = request.POST.get("kingdom_id", "").strip()
    if kid_str.isdigit() and int(kid_str) > 0:
        config.kingdom_id = int(kid_str)

    tag_saisi = request.POST.get("alliance_tag", "").strip()
    if tag_saisi:
        config.alliance_tag = tag_saisi

    cle_saisie = request.POST.get("mightpulse_api_key", "").strip()
    if cle_saisie:
        config.mightpulse_api_key = cle_saisie

    decalage_str = request.POST.get("decalage_cycle_jours", "0").strip()
    if decalage_str.lstrip("-").isdigit():
        config.decalage_cycle_jours = int(decalage_str)

    config.est_cle_mighty = request.POST.get("est_cle_mighty") == "on"
    config.save()

    if not config.mightpulse_api_key:
        messages.error(
            request,
            "Veuillez renseigner votre clé API MightPulse (kss_...) avant de synchroniser.",
        )
        return redirect("alliance:commandement_r4")

    try:
        client = MightPulseClient(config.mightpulse_api_key)
        infos_royaume = client.get_kingdom_info(
            config.kingdom_id, tag_secours=config.alliance_tag
        )

        if infos_royaume.get("date_ouverture"):
            config.date_ouverture_serveur = infos_royaume["date_ouverture"]
            msg_age = f"Âge officiel : {infos_royaume['age_days']} jours (Ouvert le {config.date_ouverture_serveur.strftime('%d/%m/%Y')})."
        else:
            age_manuel = request.POST.get("age_serveur_manuel", "").strip()
            if age_manuel.isdigit() and int(age_manuel) > 0:
                from datetime import date, timedelta

                config.date_ouverture_serveur = date.today() - timedelta(
                    days=int(age_manuel) - 1
                )
                msg_age = f"Alliance [{config.alliance_tag}] connectée ({infos_royaume['active_players']} membres) · Âge manuel calé à {age_manuel} jours."
            else:
                msg_age = f"Alliance [{config.alliance_tag}] connectée ({infos_royaume['active_players']} membres) ! Renseignez l'âge en jours du #2236 si besoin."

        config.derniere_synchro_utc = timezone.now()
        config.save(update_fields=["date_ouverture_serveur", "derniere_synchro_utc"])
        messages.success(
            request,
            f"✅ Connexion MightPulse réussie sur #{config.kingdom_id} ! {msg_age}",
        )

    except MightPulseError as e:
        messages.error(request, f"❌ Erreur API MightPulse : {e}")

    return redirect("alliance:commandement_r4")


import json


def _extraire_roster_et_comptes() -> list[dict]:
    """Charge tous les membres actifs du Roster (JoueurAlliance) avec leur puissance calculée."""
    joueurs = (
        JoueurAlliance.objects.filter(actif_dans_alliance=True)
        .select_related("compte_utilisateur")
        .prefetch_related(
            "compte_utilisateur__batiments",
            "compte_utilisateur__troupes",
            "compte_utilisateur__heros",
        )
    )

    liste = []
    for j in joueurs:
        pwr_actuelle, _ = _puissance_et_soldats_joueur(j)
        puissance_m = round(pwr_actuelle / 1_000_000, 1) if pwr_actuelle > 0 else 0.0
        etat_compte = "App" if j.compte_utilisateur is not None else "Manuel"

        liste.append(
            {
                "uid": f"roster_{j.id}",
                "nom": j.pseudo_jeu,
                "puissance_m": puissance_m,
                "badge": f"{j.role_alliance} · {etat_compte}",
                "source": "Roster",
            }
        )

    liste.sort(key=lambda x: x["puissance_m"], reverse=True)
    return liste


@login_required
def coordination_vikings(request):
    """Outil R4/R5 : Génération des groupes Vikings (En ligne / Hors ligne) depuis le Roster."""
    roster_complet = _extraire_roster_et_comptes()

    taille_groupe = 4
    rally_cap_hq = 1_200_000
    uids_selectionnes = {m["uid"] for m in roster_complet}
    uids_en_ligne = set()

    if request.method == "POST":
        taille_groupe = max(3, min(6, int(request.POST.get("taille_groupe") or 4)))
        rally_cap_hq = max(150_000, int(request.POST.get("rally_cap_hq") or 1_200_000))
        uids_selectionnes = set(request.POST.getlist("membres_uids"))
        uids_en_ligne = set(request.POST.getlist("membres_en_ligne"))

    participants = [
        {**m, "en_ligne": (m["uid"] in uids_en_ligne)}
        for m in roster_complet
        if m["uid"] in uids_selectionnes
    ]

    resultat = generer_groupes_vikings(
        participants=participants,
        taille_groupe_cible=taille_groupe,
        rally_cap_hq=rally_cap_hq,
    )

    return render(
        request,
        "alliance/vikings.html",
        {
            "roster_complet": roster_complet,
            "uids_selectionnes": uids_selectionnes,
            "uids_en_ligne": uids_en_ligne,
            "taille_groupe": taille_groupe,
            "rally_cap_hq": rally_cap_hq,
            "resultat": resultat,
        },
    )


@login_required
def coordination_tri_alliance(request):
    """Planificateur R4/R5 Tri-Alliance Clash : 30 Titulaires + 10 Remplaçants, Rôles & Temple."""
    roster_complet = _extraire_roster_et_comptes()

    # Par défaut : les 30 premiers du roster en titulaires, les 10 suivants en remplaçants
    uids_titulaires = {m["uid"] for m in roster_complet[:30]}
    uids_remplacants = {m["uid"] for m in roster_complet[30:40]}
    lead_caller_uid = roster_complet[0]["uid"] if roster_complet else ""
    backup_caller_uid = roster_complet[1]["uid"] if len(roster_complet) > 1 else ""

    if request.method == "POST":
        uids_titulaires = set(request.POST.getlist("titulaires_uids")[:30])
        uids_remplacants = (
            set(request.POST.getlist("remplacants_uids")[:10]) - uids_titulaires
        )
        lead_caller_uid = request.POST.get("lead_caller_uid", "")
        backup_caller_uid = request.POST.get("backup_caller_uid", "")

    titulaires = [m for m in roster_complet if m["uid"] in uids_titulaires]
    remplacants = [m for m in roster_complet if m["uid"] in uids_remplacants]

    plan = generer_plan_tri_alliance(
        titulaires=titulaires,
        remplacants=remplacants,
        lead_caller_uid=lead_caller_uid,
        backup_caller_uid=backup_caller_uid,
    )

    return render(
        request,
        "alliance/tri_alliance.html",
        {
            "roster_complet": roster_complet,
            "uids_titulaires": uids_titulaires,
            "uids_remplacants": uids_remplacants,
            "lead_caller_uid": lead_caller_uid,
            "backup_caller_uid": backup_caller_uid,
            "plan": plan,
            "phases": PHASES_TRI_ALLIANCE,
            "guide_escouades": GUIDE_3_ESCOUADES,
            "checklist_officiers": CHECKLIST_OFFICIERS_TAC,
        },
    )


@login_required
def coordination_swordland(request):
    """Planificateur R4/R5 Swordland Showdown (Légion 1/2, Top 20 Matchmaking, Tanks/Attackers/Support)."""
    roster_complet = _extraire_roster_et_comptes()

    legion_num = 1
    uids_titulaires = {m["uid"] for m in roster_complet[:30]}
    uids_remplacants = {m["uid"] for m in roster_complet[30:40]}
    lead_caller_uid = roster_complet[0]["uid"] if roster_complet else ""
    scenario = "EQUILIBRE"

    if request.method == "POST":
        legion_num = 2 if request.POST.get("legion_num") == "2" else 1
        uids_titulaires = set(request.POST.getlist("titulaires_uids")[:30])
        uids_remplacants = (
            set(request.POST.getlist("remplacants_uids")[:10]) - uids_titulaires
        )
        lead_caller_uid = request.POST.get("lead_caller_uid", "")
        scenario = request.POST.get("scenario", "EQUILIBRE")

    titulaires = [m for m in roster_complet if m["uid"] in uids_titulaires]
    remplacants = [m for m in roster_complet if m["uid"] in uids_remplacants]

    plan = generer_plan_swordland(
        titulaires=titulaires,
        remplacants=remplacants,
        legion_num=legion_num,
        lead_caller_uid=lead_caller_uid,
        scenario=scenario,
    )

    return render(
        request,
        "alliance/swordland.html",
        {
            "roster_complet": roster_complet,
            "legion_num": legion_num,
            "uids_titulaires": uids_titulaires,
            "uids_remplacants": uids_remplacants,
            "lead_caller_uid": lead_caller_uid,
            "plan": plan,
            "phases": PHASES_SWORDLAND,
            "batiments": BATIMENTS_SWORDLAND,
            "checklist": CHECKLIST_SWORDLAND,
            "scenarios": SCENARIOS_SWORDLAND,
            "scenario_choisi": scenario,
        },
    )


from core.castle_battle_engine import (
    CHECKLIST_CASTLE_BATTLE,
    MODES_CASTLE_BATTLE,
    TABLE_TOURELLES,
    generer_plan_castle_battle,
)


@login_required
def coordination_castle_battle(request):
    """Planificateur R4/R5 King's Castle Battle : Double Rallyes, 4 Tourelles, Saul/Gordon & Batch Heal."""
    roster_complet = _extraire_roster_et_comptes()

    mode = "INTERNE_CONQUETE"
    uids_selectionnes = {m["uid"] for m in roster_complet[:25]}
    futur_roi_uid = roster_complet[0]["uid"] if roster_complet else ""

    if request.method == "POST":
        mode = request.POST.get("mode", "INTERNE_CONQUETE")
        uids_selectionnes = set(request.POST.getlist("membres_uids"))
        futur_roi_uid = request.POST.get("futur_roi_uid", "")

    participants = [m for m in roster_complet if m["uid"] in uids_selectionnes]

    plan = generer_plan_castle_battle(
        participants=participants,
        mode=mode,
        futur_roi_uid=futur_roi_uid,
    )

    return render(
        request,
        "alliance/castle_battle.html",
        {
            "roster_complet": roster_complet,
            "uids_selectionnes": uids_selectionnes,
            "mode_choisi": mode,
            "modes": MODES_CASTLE_BATTLE,
            "futur_roi_uid": futur_roi_uid,
            "plan": plan,
            "table_tourelles": TABLE_TOURELLES,
            "checklist": CHECKLIST_CASTLE_BATTLE,
        },
    )


@login_required
@require_POST
def modifier_evenement_alliance(request, event_id: int):
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    from datetime import timedelta
    from apps.events.models import ProgrammationEvenementAlliance

    ev = get_object_or_404(ProgrammationEvenementAlliance, id=event_id)
    ev.titre_personnalise = (
        request.POST.get("titre", ev.titre_personnalise).strip()
        or ev.titre_personnalise
    )
    ev.type_event = request.POST.get("categorie", ev.type_event)
    ev.url_outil = request.POST.get("outil_slug", "")
    ev.consignes = request.POST.get("consignes", "").strip()

    d_str = request.POST.get("date_heure_utc", "")
    duree_jours = max(0, int(request.POST.get("duree_jours") or 0))
    if d_str:
        dt = parse_datetime(d_str)
        if dt:
            ev.date_debut = (
                timezone.make_aware(dt, dt_timezone.utc)
                if timezone.is_naive(dt)
                else dt
            )
            ev.date_fin = ev.date_debut + timedelta(
                days=duree_jours,
                hours=23 if duree_jours == 0 else 0,
                minutes=59 if duree_jours == 0 else 0,
            )

    ev.save()
    messages.success(request, f"💾 Événement « {ev.titre_personnalise} » mis à jour.")
    return redirect("alliance:commandement_r4")


@login_required
@require_POST
def supprimer_evenement_alliance(request, event_id: int):
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    from apps.events.models import ProgrammationEvenementAlliance

    ev = get_object_or_404(ProgrammationEvenementAlliance, id=event_id)
    titre = ev.titre_personnalise or ev.type_event
    ev.delete()
    messages.info(request, f"🗑 Événement « {titre} » supprimé de l'agenda.")
    return redirect("alliance:commandement_r4")


@login_required
@require_POST
def attribuer_medaille_joueur(request):
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    joueur_id = request.POST.get("joueur_id")
    medaille_id = request.POST.get("medaille_id")
    motif = request.POST.get("motif", "").strip()

    joueur = get_object_or_404(JoueurAlliance, id=joueur_id)
    medaille = get_object_or_404(MedailleAlliance, id=medaille_id)

    AttributionMedaille.objects.create(
        joueur=joueur,
        medaille=medaille,
        attribue_par=request.user,
        motif=motif,
    )
    messages.success(
        request, f"🏅 Médaille « {medaille.titre} » décernée à {joueur.pseudo_jeu} !"
    )
    return redirect("alliance:roster")


ORDRE_RANGS = {"R5": 1, "R4": 2, "R3": 3, "R2": 4, "R1": 5}


def _simuler_allocation_grille(
    eligibles_rang: list[dict],
    stock_total: int,
    part_fixe: int,
    mult_k: int,
    bonus_rangs: dict[str, int],
    poids_rangs: dict[str, int],
) -> tuple[list[dict], int]:
    """Simule une répartition précise en respectant les plafonds individuels."""
    stock_restant = stock_total
    allocations = []

    # 1. Part fixe aux participants présents (R2..R5)
    for item in eligibles_rang:
        cap_dispo = item["reste_cap"]
        fixe = 0
        if item["a_participe"] and part_fixe > 0 and cap_dispo > 0:
            fixe = min(part_fixe, cap_dispo, stock_restant)
            stock_restant -= fixe
            cap_dispo -= fixe
        allocations.append(
            {
                "item": item,
                "fixe": fixe,
                "rang": 0,
                "cap_dispo": cap_dispo,
            }
        )

    # 2. Part au rang (strictement identique pour tous les membres non capés d'un même rang)
    for alloc in allocations:
        rang_joueur = alloc["item"]["joueur"].role_alliance
        cible_rang = (mult_k * poids_rangs.get(rang_joueur, 0)) + bonus_rangs.get(
            rang_joueur, 0
        )
        if cible_rang > 0 and alloc["cap_dispo"] > 0:
            part_r = min(cible_rang, alloc["cap_dispo"], stock_restant)
            alloc["rang"] = part_r
            stock_restant -= part_r
            alloc["cap_dispo"] -= part_r

    return allocations, stock_restant


def _calculer_redistribution_sanctuaire(
    joueurs_alliance: list,
    ids_participants: set[int],
    type_ressource: TypeRessourceSanctuaire,
    stock_total: int,
    poids_rangs: dict[str, int],
) -> tuple[list[dict], int, int]:
    """
    Calcule automatiquement la part fixe et la part au rang pour obtenir 0 reliquat,
    avec égalité stricte au sein de chaque rang et respect des plafonds.
    Retourne : (lignes, reste_non_distribue, part_fixe_calculee)
    """
    cumuls = dict(
        DistributionRessourceSanctuaire.objects.filter(
            type_ressource=type_ressource,
            cycle_actif=True,
            joueur__in=joueurs_alliance,
        )
        .values_list("joueur_id")
        .annotate(total=models.Sum("quantite"))
    )

    lignes = []
    for j in joueurs_alliance:
        deja_recu = cumuls.get(j.id, 0)
        cap = type_ressource.plafond_par_joueur
        reste_cap = max(0, cap - deja_recu)
        est_r1 = j.role_alliance == "R1"
        a_participe = j.id in ids_participants
        poids = 0 if est_r1 else max(0, poids_rangs.get(j.role_alliance, 0))

        lignes.append(
            {
                "joueur": j,
                "a_participe": a_participe,
                "deja_recu": deja_recu,
                "cap": cap,
                "reste_cap": reste_cap,
                "poids": poids,
                "part_fixe_allouee": 0,
                "part_rang_allouee": 0,
                "total_alloue": 0,
                "est_r1": est_r1,
                "est_cape": (not est_r1 and reste_cap == 0),
            }
        )

    eligibles_rang = [l for l in lignes if not l["est_r1"] and l["reste_cap"] > 0]
    eligibles_rang.sort(
        key=lambda x: (-x["joueur"].puissance_manuelle, x["joueur"].pseudo_jeu)
    )

    nb_participants = sum(1 for l in eligibles_rang if l["a_participe"])
    somme_poids = sum(l["poids"] for l in eligibles_rang)
    capacite_totale = sum(l["reste_cap"] for l in eligibles_rang)
    stock_cible = min(max(0, stock_total), capacite_totale)

    if stock_cible == 0 or not eligibles_rang:
        lignes.sort(
            key=lambda x: (
                ORDRE_RANGS.get(x["joueur"].role_alliance, 99),
                not x["a_participe"],
                -x["joueur"].puissance_manuelle,
                x["joueur"].pseudo_jeu.lower(),
            )
        )
        return lignes, max(0, stock_total), 0

    # Cible idéale pour la part fixe (~40% du stock réparti entre les participants présents)
    fixe_max = (stock_cible // nb_participants) if nb_participants > 0 else 0
    fixe_ideale = (
        max(1, int((stock_cible * 0.40) / nb_participants)) if fixe_max >= 1 else 0
    )
    fixe_ideale = min(fixe_ideale, fixe_max)

    # Liste des candidats pour la part fixe autour de la cible idéale
    candidats_fixe = (
        sorted(
            set(
                [0, 1, fixe_ideale, fixe_max]
                + list(
                    range(max(0, fixe_ideale - 15), min(fixe_max, fixe_ideale + 15) + 1)
                )
            )
        )
        if nb_participants > 0
        else [0]
    )

    # Préfixes hiérarchiques de rangs pour absorber le reliquat tout en gardant R5 >= R4 >= R3 >= R2
    prefixes_rangs = [
        ("R5",),
        ("R5", "R4"),
        ("R5", "R4", "R3"),
        ("R5", "R4", "R3", "R2"),
    ]

    meilleure_solution = None
    meilleur_score = None

    for f_cand in candidats_fixe:
        reste_apres_fixe = max(0, stock_cible - f_cand * nb_participants)
        k_base = (reste_apres_fixe // somme_poids) if somme_poids > 0 else 0

        for k_cand in sorted(set([max(0, k_base - 1), k_base, k_base + 1])):
            allocs, reste = _simuler_allocation_grille(
                eligibles_rang, stock_cible, f_cand, k_cand, {}, poids_rangs
            )
            if reste < 0:
                continue

            bonus_rangs = {"R5": 0, "R4": 0, "R3": 0, "R2": 0}
            # Absorption gloutonne du reliquat par paliers entiers de rangs
            if reste > 0:
                progres = True
                while reste > 0 and progres:
                    progres = False
                    # On teste du palier le plus large (R5..R2) au plus restreint (R5)
                    for pref in reversed(prefixes_rangs):
                        bonus_test = dict(bonus_rangs)
                        for r in pref:
                            bonus_test[r] += 1
                        allocs_test, reste_test = _simuler_allocation_grille(
                            eligibles_rang,
                            stock_cible,
                            f_cand,
                            k_cand,
                            bonus_test,
                            poids_rangs,
                        )
                        # Vérifie qu'on ne dépasse pas le stock et que tout membre non capé du préfixe reçoit le bonus complet
                        if 0 <= reste_test < reste:
                            bonus_rangs = bonus_test
                            allocs = allocs_test
                            reste = reste_test
                            progres = True
                            break

            # Score : priorité absolue au reliquat == 0, puis proximité avec fixe_ideale, puis minimalité des bonus
            penalite_bonus = sum(bonus_rangs.values())
            penalite_fixe = abs(f_cand - fixe_ideale)
            score = (reste, penalite_fixe, penalite_bonus)

            if meilleur_score is None or score < meilleur_score:
                meilleur_score = score
                meilleure_solution = (allocs, reste, f_cand)

            if reste == 0 and f_cand == fixe_ideale and penalite_bonus == 0:
                break

    allocs_finales, reste_cible, part_fixe_retenue = meilleure_solution
    reste_total = (stock_total - stock_cible) + reste_cible

    for a in allocs_finales:
        item = a["item"]
        item["part_fixe_allouee"] = a["fixe"]
        item["part_rang_allouee"] = a["rang"]
        item["total_alloue"] = a["fixe"] + a["rang"]

    for l in lignes:
        if not l["est_r1"] and (l["deja_recu"] + l["total_alloue"]) >= l["cap"]:
            l["est_cape"] = True

    lignes.sort(
        key=lambda x: (
            ORDRE_RANGS.get(x["joueur"].role_alliance, 99),
            not x["a_participe"],
            -x["joueur"].puissance_manuelle,
            x["joueur"].pseudo_jeu.lower(),
        )
    )
    return lignes, reste_total, part_fixe_retenue


@login_required
def gestion_sanctuaires(request):
    """Historique des prises de Sanctuaires/Forteresses & redistribution capée (Part fixe + Rang, R1=0)."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5.")

    # Initialise 2 types de ressources par défaut au premier accès
    if not TypeRessourceSanctuaire.objects.exists():
        TypeRessourceSanctuaire.objects.bulk_create(
            [
                TypeRessourceSanctuaire(
                    nom="Coffre de Sanctuaire", plafond_par_joueur=2
                ),
                TypeRessourceSanctuaire(
                    nom="Coffre de Forteresse", plafond_par_joueur=1
                ),
            ]
        )

    simulation = None
    params_simu = {
        "prise_id": "",
        "ressource_id": "",
        "stock_total": 10,
        "poids_r5": 4,
        "poids_r4": 3,
        "poids_r3": 2,
        "poids_r2": 1,
    }

    if request.method == "POST":
        action = request.POST.get("action")

        # 1. Enregistrer une prise dans l'historique
        if action == "ajouter_prise":
            nom = request.POST.get("nom", "").strip()
            if nom:
                prise = PriseSanctuaire.objects.create(
                    type_batiment=request.POST.get("type_batiment", "SANCTUAIRE"),
                    nom=nom,
                    date_prise=request.POST.get("date_prise") or timezone.localdate(),
                    notes=request.POST.get("notes", "").strip(),
                )
                ids_participants = request.POST.getlist("participants_ids")
                if ids_participants:
                    prise.participants.set(ids_participants)
                messages.success(
                    request,
                    f"⛩️ Prise « {nom} » enregistrée ({prise.participants.count()} participants).",
                )
            return redirect("alliance:gestion_sanctuaires")

        # 2. Ajouter ou modifier un plafond (Cap) de ressource
        if action == "sauvegarder_cap":
            nom_res = request.POST.get("nom_ressource", "").strip()
            plafond = max(1, int(request.POST.get("plafond_par_joueur") or 1))
            if nom_res:
                TypeRessourceSanctuaire.objects.update_or_create(
                    nom=nom_res,
                    defaults={"plafond_par_joueur": plafond},
                )
                messages.success(
                    request, f"🎯 Cap mis à jour : {nom_res} → max {plafond} / joueur."
                )
            return redirect("alliance:gestion_sanctuaires")

        # 3. Réinitialiser les compteurs de caps (nouveau cycle / nouvelle saison)
        if action == "reset_cycle_caps":
            DistributionRessourceSanctuaire.objects.filter(cycle_actif=True).update(
                cycle_actif=False
            )
            messages.info(
                request, "🔄 Compteurs de plafonds remis à zéro pour le nouveau cycle."
            )
            return redirect("alliance:gestion_sanctuaires")

        # 4. Simuler ou Valider une redistribution
        if action in ("simuler_redistribution", "valider_redistribution"):
            prise = get_object_or_404(PriseSanctuaire, id=request.POST.get("prise_id"))
            ressource = get_object_or_404(
                TypeRessourceSanctuaire, id=request.POST.get("ressource_id")
            )
            stock_total = max(1, int(request.POST.get("stock_total") or 1))
            part_fixe = max(0, int(request.POST.get("part_fixe") or 0))
            poids_rangs = {
                "R5": max(0, int(request.POST.get("poids_r5") or 0)),
                "R4": max(0, int(request.POST.get("poids_r4") or 0)),
                "R3": max(0, int(request.POST.get("poids_r3") or 0)),
                "R2": max(0, int(request.POST.get("poids_r2") or 0)),
                "R1": 0,
            }

            params_simu = {
                "prise_id": prise.id,
                "ressource_id": ressource.id,
                "stock_total": stock_total,
                "poids_r5": poids_rangs["R5"],
                "poids_r4": poids_rangs["R4"],
                "poids_r3": poids_rangs["R3"],
                "poids_r2": poids_rangs["R2"],
            }

            tous_joueurs_actifs = list(
                JoueurAlliance.objects.filter(actif_dans_alliance=True)
            )
            ids_participants = set(prise.participants.values_list("id", flat=True))

            lignes, reste_non_distribue, part_fixe_calculee = (
                _calculer_redistribution_sanctuaire(
                    joueurs_alliance=tous_joueurs_actifs,
                    ids_participants=ids_participants,
                    type_ressource=ressource,
                    stock_total=stock_total,
                    poids_rangs=poids_rangs,
                )
            )

            if action == "valider_redistribution":
                creations = []
                for l in lignes:
                    if l["total_alloue"] > 0:
                        creations.append(
                            DistributionRessourceSanctuaire(
                                prise=prise,
                                type_ressource=ressource,
                                joueur=l["joueur"],
                                quantite=l["total_alloue"],
                                detail_calcul=f"Fixe: {l['part_fixe_allouee']} + Rang ({l['joueur'].role_alliance}): {l['part_rang_allouee']}",
                                cycle_actif=True,
                            )
                        )
                DistributionRessourceSanctuaire.objects.bulk_create(creations)
                messages.success(
                    request,
                    f"🎁 Distribution validée : {stock_total - reste_non_distribue} × {ressource.nom} répartis entre {len(creations)} joueur(s) !",
                )
                return redirect("alliance:gestion_sanctuaires")

            simulation = {
                "prise": prise,
                "ressource": ressource,
                "lignes": lignes,
                "reste_non_distribue": reste_non_distribue,
                "part_fixe_calculee": part_fixe_calculee,
            }

    # --- LECTURE DES DONNÉES ---
    joueurs_actifs = list(
        JoueurAlliance.objects.filter(actif_dans_alliance=True).order_by(
            "role_alliance", "-puissance_manuelle"
        )
    )
    prises = PriseSanctuaire.objects.prefetch_related(
        "participants", "distributions__joueur", "distributions__type_ressource"
    )
    # --- LECTURE DES DONNÉES ---
    joueurs_actifs = sorted(
        JoueurAlliance.objects.filter(actif_dans_alliance=True),
        key=lambda j: (
            ORDRE_RANGS.get(j.role_alliance, 99),
            -j.puissance_manuelle,
            j.pseudo_jeu.lower(),
        ),
    )

    prises = PriseSanctuaire.objects.prefetch_related(
        "participants", "distributions__joueur", "distributions__type_ressource"
    )
    types_ressources = list(TypeRessourceSanctuaire.objects.all())

    # Tableau de suivi des caps cumulés par joueur sur le cycle actif
    cumuls_bruts = (
        DistributionRessourceSanctuaire.objects.filter(cycle_actif=True)
        .values("joueur_id", "type_ressource_id")
        .annotate(total=models.Sum("quantite"))
    )
    map_cumuls = {
        (c["joueur_id"], c["type_ressource_id"]): c["total"] for c in cumuls_bruts
    }

    suivi_caps_joueurs = []
    for j in joueurs_actifs:
        if j.role_alliance == "R1":
            continue
        etat_res = []
        a_recu_qqch = False
        for tr in types_ressources:
            recu = map_cumuls.get((j.id, tr.id), 0)
            if recu > 0:
                a_recu_qqch = True
            etat_res.append(
                {
                    "nom": tr.nom,
                    "recu": recu,
                    "cap": tr.plafond_par_joueur,
                    "atteint": recu >= tr.plafond_par_joueur,
                }
            )
        if a_recu_qqch:
            suivi_caps_joueurs.append({"joueur": j, "ressources": etat_res})

    return render(
        request,
        "alliance/sanctuaires.html",
        {
            "joueurs_actifs": joueurs_actifs,
            "prises": prises[:20],
            "types_ressources": types_ressources,
            "types_batiments": PriseSanctuaire.TYPES_CHOICES,
            "simulation": simulation,
            "params_simu": params_simu,
            "suivi_caps_joueurs": suivi_caps_joueurs,
        },
    )


import os
import tempfile
from datetime import date, timedelta
from django.db.models import Avg, Count, Q, Sum

from core.bear_ocr_engine import extract_bear_scores, fuzzy_match_joueur, number_to_int
from .models import AliasJoueurAlliance


@login_required
def bear_trap_hub(request):
    """Hub Bear Trap : Import OCR de captures, Classements Trap 1/2 & Gestion des Alias."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5.")

    joueurs_actifs = list(
        JoueurAlliance.objects.filter(actif_dans_alliance=True).order_by("pseudo_jeu")
    )
    aliases = list(AliasJoueurAlliance.objects.select_related("joueur").all())

    if request.method == "POST":
        action = request.POST.get("action")

        # 1. Extraction OCR des captures d'écran
        if action == "extraire_ocr":
            fichiers = request.FILES.getlist("screenshots")
            if not fichiers:
                messages.error(
                    request, "⚠️ Veuillez sélectionner au moins une capture d'écran."
                )
                return redirect("alliance:bear_trap")

            BEAR_OCR_TMP_DIR.mkdir(parents=True, exist_ok=True)
            candidats = [(j.id, j.pseudo_jeu) for j in joueurs_actifs]
            candidats.extend((a.joueur_id, a.alias) for a in aliases)

            groupes = {}
            exclus = []
            doublons_supprimes = 0
            vus = set()

            for f in fichiers:
                suffix = Path(f.name).suffix or ".png"
                tmp_path = None
                try:
                    with tempfile.NamedTemporaryFile(
                        delete=False, suffix=suffix
                    ) as tmp:
                        for chunk in f.chunks():
                            tmp.write(chunk)
                        tmp_path = tmp.name

                    res = extract_bear_scores(tmp_path)
                    if res.get("excluded"):
                        exclus.append(f.name)
                        continue

                    trap = res.get("trap", "Trap 1")
                    if trap not in ("Trap 1", "Trap 2"):
                        trap = "Trap 1"

                    # Sauvegarde d'une copie JPEG redimensionnée pour l'aperçu à droite
                    from PIL import Image

                    preview_token = f"{uuid.uuid4().hex}.jpg"
                    with Image.open(tmp_path) as im:
                        im_rgb = im.convert("RGB")
                        im_rgb.thumbnail((900, 1400))
                        im_rgb.save(
                            BEAR_OCR_TMP_DIR / preview_token, format="JPEG", quality=82
                        )

                    groupes.setdefault(trap, {"rows": [], "images": []})
                    groupes[trap]["images"].append(
                        {
                            "token": preview_token,
                            "filename": f.name,
                        }
                    )

                    for item in res["scores"]:
                        cle_dedup = (
                            trap,
                            item["username"].strip().lower(),
                            int(item["damage"]),
                        )
                        if cle_dedup in vus:
                            doublons_supprimes += 1
                            continue
                        vus.add(cle_dedup)

                        matched_id = fuzzy_match_joueur(item["username"], candidats)
                        groupes[trap]["rows"].append(
                            {
                                "ocr_name": item["username"],
                                "matched_joueur_id": matched_id or "",
                                "damage": int(item["damage"]),
                            }
                        )
                finally:
                    if tmp_path and os.path.exists(tmp_path):
                        os.remove(tmp_path)

            request.session["bear_ocr_pending"] = groupes
            if exclus:
                messages.warning(
                    request, f"Captures ignorées (non Bear Trap) : {', '.join(exclus)}"
                )
            if groupes:
                total_lignes = sum(len(v["rows"]) for v in groupes.values())
                messages.success(
                    request,
                    f"✅ {total_lignes} ligne(s) extraite(s) ({doublons_supprimes} doublon(s) écarté(s)). Vérifiez face aux captures à droite.",
                )
            else:
                messages.error(
                    request,
                    "❌ Aucun score Bear Trap n'a pu être extrait de ces images.",
                )
            return redirect("alliance:bear_trap")

        # 2. Sauvegarde des scores vérifiés dans EvenementAlliance & ParticipationMembre
        if action == "sauvegarder_scores_bear":
            trap_key = request.POST.get("trap_key")
            trap_label = request.POST.get("trap_label", "Bear Trap 1")
            date_str = (
                request.POST.get("event_date") or timezone.localdate().isoformat()
            )
            date_evt = date.fromisoformat(date_str)
            nb_rows = int(request.POST.get("nb_rows") or 0)

            titre_evt = f"{trap_label} — {date_evt.strftime('%d/%m/%Y')}"
            evenement, created = EvenementAlliance.objects.get_or_create(
                type_event="BEAR",
                titre=titre_evt,
                date_event=date_evt,
                defaults={"cree_par": request.user},
            )

            # Si l'événement vient d'être créé, initialise les absents pour le roster actif
            if created:
                ParticipationMembre.objects.bulk_create(
                    [
                        ParticipationMembre(
                            evenement=evenement,
                            joueur=j,
                            statut="ABSENT",
                            score_degats=0,
                        )
                        for j in joueurs_actifs
                    ]
                )

            # Agrégation par joueur (on garde le score max en cas de doublon)
            scores_par_joueur = {}
            for i in range(nb_rows):
                if request.POST.get(f"suppr_{i}") == "on":
                    continue
                j_id_str = request.POST.get(f"joueur_id_{i}", "").strip()
                nouveau_pseudo = request.POST.get(f"nouveau_pseudo_{i}", "").strip()
                degats = number_to_int(request.POST.get(f"damage_{i}", "0"))

                if degats <= 0:
                    continue

                joueur_obj = None
                if j_id_str.isdigit():
                    joueur_obj = JoueurAlliance.objects.filter(id=int(j_id_str)).first()
                elif nouveau_pseudo:
                    joueur_obj, _ = JoueurAlliance.objects.get_or_create(
                        pseudo_jeu=nouveau_pseudo,
                        defaults={
                            "game_id": f"OCR-{uuid.uuid4().hex[:8].upper()}",
                            "role_alliance": "R2",
                            "actif_dans_alliance": True,
                        },
                    )

                if joueur_obj:
                    scores_par_joueur[joueur_obj.id] = max(
                        scores_par_joueur.get(joueur_obj.id, 0), degats
                    )

            for j_id, dmg in scores_par_joueur.items():
                ParticipationMembre.objects.update_or_create(
                    evenement=evenement,
                    joueur_id=j_id,
                    defaults={"statut": "PRESENT", "score_degats": dmg},
                )

            pending = request.session.get("bear_ocr_pending", {})
            pending.pop(trap_key, None)
            request.session["bear_ocr_pending"] = pending

            messages.success(
                request,
                f"🐻 {len(scores_par_joueur)} score(s) enregistrés pour « {titre_evt} » (présences mises à jour !).",
            )
            return redirect("alliance:bear_trap")

        # 3. Ajouter / Supprimer un Alias OCR
        if action == "ajouter_alias":
            j_id = request.POST.get("joueur_id")
            alias_txt = request.POST.get("alias", "").strip()
            if j_id and alias_txt:
                AliasJoueurAlliance.objects.get_or_create(
                    alias=alias_txt,
                    defaults={"joueur_id": int(j_id)},
                )
                messages.success(request, f"🏷 Alias « {alias_txt} » enregistré.")
            return redirect("alliance:bear_trap")

        if action == "supprimer_alias":
            AliasJoueurAlliance.objects.filter(id=request.POST.get("alias_id")).delete()
            messages.info(request, "🗑 Alias supprimé.")
            return redirect("alliance:bear_trap")

        # 4. Modifier les métadonnées d'une session Bear Trap (Date / Piège 1 ou 2)
        if action == "modifier_meta_session":
            evt = get_object_or_404(
                EvenementAlliance, id=request.POST.get("event_id"), type_event="BEAR"
            )
            nouvelle_date_str = (
                request.POST.get("event_date") or evt.date_event.isoformat()
            )
            nouveau_trap = request.POST.get("trap_label", "Bear Trap 1")
            nouvelle_date = date.fromisoformat(nouvelle_date_str)

            evt.date_event = nouvelle_date
            evt.titre = f"{nouveau_trap} — {nouvelle_date.strftime('%d/%m/%Y')}"
            evt.save(update_fields=["date_event", "titre"])
            messages.success(request, f"✏️ Session mise à jour : « {evt.titre} ».")
            return redirect(f"/alliance/bear-trap/?edit_session={evt.id}")

        # 5. Supprimer complètement une session Bear Trap
        if action == "supprimer_session_bear":
            evt = get_object_or_404(
                EvenementAlliance, id=request.POST.get("event_id"), type_event="BEAR"
            )
            titre_suppr = evt.titre
            evt.delete()
            messages.info(request, f"🗑 Session « {titre_suppr} » supprimée.")
            return redirect("alliance:bear_trap")

        # 6. Enregistrer les scores modifiés d'une session existante (+ ajout d'un joueur)
        if action == "sauvegarder_edition_session":
            evt = get_object_or_404(
                EvenementAlliance, id=request.POST.get("event_id"), type_event="BEAR"
            )
            nb_lignes = int(request.POST.get("nb_lignes_edit") or 0)

            for i in range(nb_lignes):
                part_id = request.POST.get(f"part_id_{i}")
                if not part_id or not part_id.isdigit():
                    continue
                part = ParticipationMembre.objects.filter(
                    id=int(part_id), evenement=evt
                ).first()
                if not part:
                    continue

                if request.POST.get(f"del_part_{i}") == "on":
                    part.statut = "ABSENT"
                    part.score_degats = 0
                    part.save(update_fields=["statut", "score_degats"])
                else:
                    nouveau_score = number_to_int(
                        request.POST.get(f"edit_dmg_{i}", "0")
                    )
                    part.score_degats = nouveau_score
                    part.statut = "PRESENT" if nouveau_score > 0 else "ABSENT"
                    part.save(update_fields=["statut", "score_degats"])

            # Ajout optionnel d'un participant oublié sur cette session
            ajout_j_id = request.POST.get("ajout_joueur_id", "").strip()
            ajout_dmg = number_to_int(request.POST.get("ajout_damage", "0"))
            if ajout_j_id.isdigit() and ajout_dmg > 0:
                ParticipationMembre.objects.update_or_create(
                    evenement=evt,
                    joueur_id=int(ajout_j_id),
                    defaults={"statut": "PRESENT", "score_degats": ajout_dmg},
                )

            messages.success(
                request, f"✅ Scores de la session « {evt.titre} » mis à jour !"
            )
            return redirect(f"/alliance/bear-trap/?edit_session={evt.id}")

    # --- CALCUL DES CLASSEMENTS (TRAP 1 & TRAP 2) ---
    fenetre = request.GET.get("window", "all")
    date_min = None
    if fenetre == "7d":
        date_min = timezone.localdate() - timedelta(days=7)
    elif fenetre == "30d":
        date_min = timezone.localdate() - timedelta(days=30)

    def _construire_leaderboard(prefixe_trap: str) -> tuple[int, list[dict]]:
        qs_events = EvenementAlliance.objects.filter(
            type_event="BEAR", titre__istartswith=prefixe_trap
        )
        if date_min:
            qs_events = qs_events.filter(date_event__gte=date_min)
        total_events = qs_events.count()

        qs_parts = (
            ParticipationMembre.objects.filter(
                evenement__in=qs_events, score_degats__gt=0
            )
            .values("joueur__id", "joueur__pseudo_jeu", "joueur__role_alliance")
            .annotate(
                total_damage=Sum("score_degats"),
                events_attended=Count("id"),
                avg_damage=Avg("score_degats"),
            )
            .order_by("-total_damage", "joueur__pseudo_jeu")
        )

        rows = []
        for idx, r in enumerate(qs_parts, start=1):
            taux = (
                round((r["events_attended"] / total_events) * 100, 1)
                if total_events > 0
                else 0.0
            )
            rows.append(
                {
                    "rank": idx,
                    "pseudo": r["joueur__pseudo_jeu"],
                    "grade": r["joueur__role_alliance"],
                    "total_damage": int(r["total_damage"] or 0),
                    "events_attended": r["events_attended"],
                    "attendance_rate": taux,
                    "avg_damage": int(r["avg_damage"] or 0),
                }
            )
        return total_events, rows

    tot_t1, lb_trap1 = _construire_leaderboard("Bear Trap 1")
    tot_t2, lb_trap2 = _construire_leaderboard("Bear Trap 2")

    # --- HISTORIQUE DES SESSIONS BEAR TRAP (POUR ÉDITION) ---
    sessions_bear = list(
        EvenementAlliance.objects.filter(type_event="BEAR")
        .annotate(
            total_degats=Sum("participations__score_degats"),
            nb_participants=Count(
                "participations", filter=Q(participations__score_degats__gt=0)
            ),
        )
        .order_by("-date_event", "-id")
    )

    edit_session_id = request.GET.get("edit_session")
    session_selectionnee = None
    participations_edit = []
    joueurs_non_presents = []

    if edit_session_id and edit_session_id.isdigit():
        session_selectionnee = next(
            (s for s in sessions_bear if s.id == int(edit_session_id)), None
        )
    elif sessions_bear:
        session_selectionnee = sessions_bear[0]

    if session_selectionnee:
        participations_edit = list(
            ParticipationMembre.objects.filter(
                evenement=session_selectionnee, score_degats__gt=0
            )
            .select_related("joueur")
            .order_by("-score_degats", "joueur__pseudo_jeu")
        )
        ids_deja_presents = {p.joueur_id for p in participations_edit}
        joueurs_non_presents = [
            j for j in joueurs_actifs if j.id not in ids_deja_presents
        ]

    return render(
        request,
        "alliance/bear_trap.html",
        {
            "joueurs_actifs": joueurs_actifs,
            "aliases": aliases,
            "ocr_pending": request.session.get("bear_ocr_pending", {}),
            "fenetre": fenetre,
            "tot_t1": tot_t1,
            "lb_trap1": lb_trap1,
            "tot_t2": tot_t2,
            "lb_trap2": lb_trap2,
            "aujourd_hui": timezone.localdate().isoformat(),
            "sessions_bear": sessions_bear,
            "session_selectionnee": session_selectionnee,
            "participations_edit": participations_edit,
            "joueurs_non_presents": joueurs_non_presents,
        },
    )


@login_required
def bear_ocr_preview_image(request, img_token: str):
    """Sert la capture d'écran temporaire dans la visionneuse de vérification OCR."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5.")

    # Sécurité anti-traversal : uniquement nom de fichier simple
    safe_name = Path(img_token).name
    file_path = BEAR_OCR_TMP_DIR / safe_name
    if not file_path.is_file():
        raise Http404("Capture introuvable ou expirée.")

    return FileResponse(open(file_path, "rb"), content_type="image/jpeg")


@login_required
def bear_trap_planner(request):
    """Planificateur visuel 2D de la ruche Bear Trap optimisé par participation et puissance."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5.")

    plan, _ = PlanBearTrap.objects.get_or_create(
        id=1,
        defaults={
            "nom": "Plan Officiel Bear Trap",
            "largeur_grille": 44,
            "hauteur_grille": 44,
            "origine_x": 500,
            "origine_y": 500,
            "layout_json": {
                "items": [
                    {
                        "id": "trap1",
                        "type": "trap1",
                        "x": 16,
                        "y": 20,
                        "w": 3,
                        "h": 3,
                        "label": "Trap 1",
                    },
                    {
                        "id": "trap2",
                        "type": "trap2",
                        "x": 25,
                        "y": 20,
                        "w": 3,
                        "h": 3,
                        "label": "Trap 2",
                    },
                    {
                        "id": "hq",
                        "type": "hq",
                        "x": 20,
                        "y": 13,
                        "w": 3,
                        "h": 3,
                        "label": "QG Alliance",
                    },
                ]
            },
        },
    )

    # Sauvegarde AJAX du plan modifié sur le canvas
    if request.method == "POST":
        try:
            payload = json.loads(request.body.decode("utf-8"))
            plan.nom = str(payload.get("nom") or plan.nom)[:100]
            plan.largeur_grille = max(
                20, min(100, int(payload.get("largeur_grille") or 44))
            )
            plan.hauteur_grille = max(
                20, min(100, int(payload.get("hauteur_grille") or 44))
            )
            plan.origine_x = int(payload.get("origine_x") or 500)
            plan.origine_y = int(payload.get("origine_y") or 500)
            plan.layout_json = {"items": payload.get("items", [])}
            plan.save()
            return JsonResponse({"ok": True, "message": "Plan sauvegardé avec succès."})
        except Exception as exc:
            return JsonResponse({"ok": False, "error": str(exc)}, status=400)

        # --- CALCUL DES STATISTIQUES DE PARTICIPATION & DÉGÂTS BEAR TRAP ---
    from django.db.models import Max

    events_t1 = EvenementAlliance.objects.filter(
        type_event="BEAR", titre__istartswith="Bear Trap 1"
    )
    events_t2 = EvenementAlliance.objects.filter(
        type_event="BEAR", titre__istartswith="Bear Trap 2"
    )
    tot_t1 = events_t1.count()
    tot_t2 = events_t2.count()
    tot_bear = tot_t1 + tot_t2

    stats_t1 = {
        r["joueur_id"]: r
        for r in ParticipationMembre.objects.filter(
            evenement__in=events_t1, score_degats__gt=0
        )
        .values("joueur_id")
        .annotate(nb=Count("id"), dmg=Sum("score_degats"))
    }
    stats_t2 = {
        r["joueur_id"]: r
        for r in ParticipationMembre.objects.filter(
            evenement__in=events_t2, score_degats__gt=0
        )
        .values("joueur_id")
        .annotate(nb=Count("id"), dmg=Sum("score_degats"))
    }
    stats_globales = {
        r["joueur_id"]: r
        for r in ParticipationMembre.objects.filter(
            evenement__type_event="BEAR", score_degats__gt=0
        )
        .values("joueur_id")
        .annotate(moy=Avg("score_degats"), record=Max("score_degats"))
    }

    joueurs_actifs = list(
        JoueurAlliance.objects.filter(actif_dans_alliance=True).select_related(
            "compte_utilisateur"
        )
    )

    roster_planner = []
    for j in joueurs_actifs:
        pwr, _ = _puissance_et_soldats_joueur(j)
        s1 = stats_t1.get(j.id, {})
        s2 = stats_t2.get(j.id, {})
        sg = stats_globales.get(j.id, {})

        nb1 = int(s1.get("nb") or 0)
        nb2 = int(s2.get("nb") or 0)
        dmg1 = int(s1.get("dmg") or 0)
        dmg2 = int(s2.get("dmg") or 0)
        nb_tot = nb1 + nb2

        taux_presence = round((nb_tot / tot_bear) * 100, 1) if tot_bear > 0 else 0.0
        moy_degats = int(sg.get("moy") or 0)
        record_degats = int(sg.get("record") or 0)

        # Piège préférentiel déterminé par le nombre de participations, puis par les dégâts cumulés
        if nb1 > nb2 or (nb1 == nb2 and dmg1 > dmg2):
            trap_pref = 1
        elif nb2 > nb1 or (nb1 == nb2 and dmg2 > dmg1):
            trap_pref = 2
        else:
            trap_pref = 0

        roster_planner.append(
            {
                "id": j.id,
                "pseudo": j.pseudo_jeu,
                "grade": j.role_alliance,
                "puissance": pwr,
                "puissance_m": round(pwr / 1_000_000, 1),
                "nb_t1": nb1,
                "nb_t2": nb2,
                "taux_presence": taux_presence,
                "moy_degats": moy_degats,
                "moy_degats_m": round(moy_degats / 1_000_000, 1),
                "record_degats": record_degats,
                "trap_pref": trap_pref,
                "is_leader": False,
            }
        )

    roster_planner.sort(key=lambda x: (-x["puissance"], -x["taux_presence"]))
    seuil_top = max(6, int(len(roster_planner) * 0.15))
    for idx, p in enumerate(roster_planner):
        if p["grade"] in ("R5", "R4") or idx < seuil_top:
            p["is_leader"] = True

    # Tri par puissance pour désigner automatiquement les Rally Leaders (R4/R5 ou Top 15% puissance)
    roster_planner.sort(key=lambda x: (-x["puissance"], -x["taux_presence"]))
    seuil_top = max(6, int(len(roster_planner) * 0.15))
    for idx, p in enumerate(roster_planner):
        if p["grade"] in ("R5", "R4") or idx < seuil_top:
            p["is_leader"] = True

    return render(
        request,
        "alliance/bear_trap_planner.html",
        {
            "plan": plan,
            "plan_items_json": json.dumps(plan.layout_json.get("items", [])),
            "roster_json": json.dumps(roster_planner),
            "tot_t1": tot_t1,
            "tot_t2": tot_t2,
        },
    )


@login_required
def roster_alliance(request):
    """Quartier Général Roster R4/R5 : Membres (App/Manuel), Entrées/Départs, Conseil R2/R3 & Présences."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5 de l'alliance.")

    if request.method == "POST":
        action = request.POST.get("action")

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
                        "puissance_manuelle": max(0, int(request.POST.get("puissance_manuelle") or 0)),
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
            return redirect("alliance:roster")

        elif action == "basculer_statut_alliance":
            joueur = get_object_or_404(JoueurAlliance, id=request.POST.get("joueur_id"))
            motif = request.POST.get("notes_r4", "").strip()
            date_str = timezone.localdate().strftime("%d/%m/%Y")

            joueur.actif_dans_alliance = not joueur.actif_dans_alliance
            if joueur.actif_dans_alliance:
                joueur.notes_r4 = motif or f"Réintégré le {date_str}"
                messages.success(request, f"🟢 {joueur.pseudo_jeu} est de nouveau actif dans l'alliance.")
            else:
                joueur.notes_r4 = motif or f"Départ le {date_str}"
                messages.info(request, f"🔴 Départ enregistré pour {joueur.pseudo_jeu}.")
            joueur.save(update_fields=["actif_dans_alliance", "notes_r4"])
            return redirect("alliance:roster")

        elif action == "changer_grade_joueur":
            joueur = get_object_or_404(JoueurAlliance, id=request.POST.get("joueur_id"))
            nouveau_grade = request.POST.get("nouveau_grade", "").upper()
            if nouveau_grade in ("R1", "R2", "R3", "R4", "R5") and joueur.role_alliance != nouveau_grade:
                ancien_grade = joueur.role_alliance
                joueur.role_alliance = nouveau_grade
                joueur.save(update_fields=["role_alliance"])
                if joueur.compte_utilisateur:
                    joueur.compte_utilisateur.role_alliance = nouveau_grade
                    joueur.compte_utilisateur.save(update_fields=["role_alliance"])
                messages.success(request, f"🎖 Grade mis à jour pour {joueur.pseudo_jeu} : {ancien_grade} → {nouveau_grade}.")
            return redirect("alliance:roster")

        elif action == "creer_feuille_event":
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
                    [ParticipationMembre(evenement=ev, joueur=j, statut="ABSENT") for j in actifs]
                )
                messages.success(request, f"📋 Feuille de présence créée pour « {titre} » ({actifs.count()} joueurs).")
                return redirect(f"{request.path}?event_id={ev.id}#participations")

        elif action == "sauvegarder_presences":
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
            messages.success(request, f"💾 Participations enregistrées pour « {ev.titre} ».")
            return redirect(f"{request.path}?event_id={ev.id}#participations")

    # Synchronisation des comptes actifs vers JoueurAlliance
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

    events_alliance = EvenementAlliance.objects.all().prefetch_related("participations", "participations__joueur")
    total_events = events_alliance.count()
    event_id = request.GET.get("event_id")
    event_actif = events_alliance.filter(id=event_id).first() if event_id else events_alliance.first()

    roster_data = []
    tot_puissance = 0
    tot_soldats = 0
    tot_truegold = 0
    nb_avec_compte = 0

    for j in joueurs_actifs:
        pwr, soldats = _puissance_et_soldats_joueur(j)
        tot_puissance += pwr
        tot_soldats += soldats

        releves = list(j.releves_puissance.all()[:2])
        if len(releves) >= 2:
            delta_pwr = releves[0].puissance_estimee - releves[1].puissance_estimee
        elif len(releves) == 1:
            delta_pwr = pwr - releves[0].puissance_estimee
        else:
            delta_pwr = 0

        u = j.compte_utilisateur
        if u is not None:
            nb_avec_compte += 1
            inv_map = {it.item: it.stock_actuel for it in u.inventaire_items.all()}
            tg = inv_map.get("Truegold (Or Pur)", 0)
            acc_univ_h = inv_map.get("Accélérateurs Universels (min)", 0) // 60
            eclats_or = inv_map.get("Éclats Héros Mythique (Or)", 0)
            tot_truegold += tg
        else:
            tg = acc_univ_h = eclats_or = None

        nb_pres = j.participations_alliance.filter(statut="PRESENT").count()
        taux_presence = int((nb_pres / total_events) * 100) if total_events > 0 else 100

        roster_data.append({
            "joueur": j,
            "a_un_compte": u is not None,
            "puissance": pwr,
            "delta_pwr": delta_pwr,
            "soldats": soldats,
            "truegold": tg,
            "acc_univ_h": acc_univ_h,
            "eclats_or": eclats_or,
            "nb_pres": nb_pres,
            "total_events": total_events,
            "taux_presence": taux_presence,
        })

    roster_data.sort(key=lambda x: x["puissance"], reverse=True)

    # Calcul des recommandations de grade (R2 <-> R3 / R1)
    puissances_triees = [r["puissance"] for r in roster_data if r["puissance"] > 0]
    if puissances_triees:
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
            row["conseil_grade"] = {"code": "CADRE", "label": "👑 Cadre nommé", "raison": "Nomination R4/R5", "cible": None}
        elif grade == "R1":
            row["conseil_grade"] = {
                "code": "R1_INFO",
                "label": "⏳ Essai / Blâme / Inactif",
                "raison": row["joueur"].notes_r4 or "En observation",
                "cible": "R2" if (total_events > 0 and taux >= 60) or delta > 0 else None,
            }
        elif grade == "R2":
            if total_events >= 3 and taux == 0 and delta <= 0:
                row["conseil_grade"] = {"code": "VERS_R1", "label": "⚠️ Inactif (→ R1 ?)", "raison": "0% présence & aucune hausse", "cible": "R1"}
            elif (total_events > 0 and taux >= 75 and pwr >= seuil_puissance_maintien) or (pwr >= seuil_puissance_r3 and (total_events == 0 or taux >= 60)):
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
        "alliance/roster.html",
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
