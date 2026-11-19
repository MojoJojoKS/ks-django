import csv
import io
import re
import secrets
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.alliance_vikings_engine import generer_groupes_vikings
from apps.accounts.models import MembreAlliance
from apps.events.models import Evenement, EvenementAlliance, ModeleEvenement
from .models import EvenementAlliance, JoueurAlliance, ParticipationMembre, RelevePuissanceMembre
from core.mightpulse_client import MightPulseClient, MightPulseError
from .models import ConfigurationServeur

from apps.events.models import ModeleEvenement

from core.tri_alliance_engine import (
    CHECKLIST_OFFICIERS_TAC,
    GUIDE_3_ESCOUADES,
    PHASES_TRI_ALLIANCE,
    generer_plan_tri_alliance,
)

from core.swordland_engine import (
    BATIMENTS_SWORDLAND,
    CHECKLIST_SWORDLAND,
    PHASES_SWORDLAND,
    SCENARIOS_SWORDLAND,
    generer_plan_swordland,
)

from core.castle_battle_engine import (
    CHECKLIST_CASTLE_BATTLE,
    MODES_CASTLE_BATTLE,
    TABLE_TOURELLES,
    generer_plan_castle_battle,
)


MULTIPLICATEURS_TIER = {"T6": 18, "T7": 26, "T8": 38, "T9": 55, "T10": 80, "T11": 115}

PRESETS_DEFAUT_R4 = (
    ("BEAR", "🐻 Bear Trap", "🐻 Bear Trap — Chasse à l'Ours", "BEAR", "", 0, "Ralliements lancés par les R4/R5 uniquement. Rejoignez avec Chen / Yeonwoo / Amadeus en 1er slot (ratio 10/10/80).", 1),
    ("CHAMPIONSHIP", "🏆 Championship", "🏆 Alliance Championship (Inscription & Voies)", "CHAMPIONSHIP", "", 5, "Activez vos buffs (Pets, Marshal, ATK%) AVANT de valider votre inscription (50% Inf / 20% Cav / 30% Arch). Suivez la voie attribuée.", 2),
    ("SWORDLAND", "⚔️ Swordland", "⚔️ Swordland Showdown", "SWORDLAND", "", 1, "Présence vocale recommandée 15 min avant le début. Priorité aux sanctuaires et téléportations coordonnées.", 3),
    ("KVK", "👑 KvK", "👑 Kingdom of Power (KvK Prep & Castle)", "KVK", "", 6, "Gardez tous vos accélérateurs, Truegold, Forgehammers et éclats de héros pour les jours correspondants de la semaine KvK.", 4),
    ("VOYAGE", "⛵ Voyage", "⛵ Voyage of Light", "SPECIAL", "voyage-of-light", 3, "Utilisez le simulateur lié pour optimiser vos itinéraires et vos pièces d'événement.", 5),
    ("BREW", "🧪 Brew", "🧪 Brew Workshop", "SPECIAL", "brew-workshop", 3, "Ouvrez le solveur Brew Workshop pour trouver les combinaisons exactes sans gaspiller d'ingrédients.", 6),
    ("BUCCANEER", "🏴‍☠️ Buccaneer", "🏴‍☠️ Buccaneer Bounty", "SPECIAL", "buccaneer-bounty", 3, "Consultez le simulateur Buccaneer Bounty avant d'ouvrir vos coffres.", 7),
)

from apps.events.models import EvenementAlliance, PresetEvenementAlliance

PRESETS_DEFAUT_R4 = (
    ("BEAR", "🐻 Bear Trap", "🐻 Bear Trap — Chasse à l'Ours", "BEAR", "", 0, "Ralliements lancés par les R4/R5 uniquement. Rejoignez avec Chen / Yeonwoo / Amadeus en 1er slot (ratio 10/10/80).", 1),
    ("CHAMPIONSHIP", "🏆 Championship", "🏆 Alliance Championship (Inscription & Voies)", "CHAMPIONSHIP", "", 5, "Activez vos buffs (Pets, Marshal, ATK%) AVANT de valider votre inscription (50% Inf / 20% Cav / 30% Arch). Suivez la voie attribuée.", 2),
    ("SWORDLAND", "⚔️ Swordland", "⚔️ Swordland Showdown", "SWORDLAND", "", 1, "Présence vocale recommandée 15 min avant le début. Priorité aux sanctuaires et téléportations coordonnées.", 3),
    ("KVK", "👑 KvK", "👑 Kingdom of Power (KvK Prep & Castle)", "KVK", "", 6, "Gardez tous vos accélérateurs, Truegold, Forgehammers et éclats de héros pour les jours correspondants de la semaine KvK.", 4),
    ("VOYAGE", "⛵ Voyage", "⛵ Voyage of Light", "SPECIAL", "voyage-of-light", 3, "Utilisez le simulateur lié pour optimiser vos itinéraires et vos pièces d'événement.", 5),
    ("BREW", "🧪 Brew", "🧪 Brew Workshop", "SPECIAL", "brew-workshop", 3, "Ouvrez le solveur Brew Workshop pour trouver les combinaisons exactes sans gaspiller d'ingrédients.", 6),
    ("BUCCANEER", "🏴‍☠️ Buccaneer", "🏴‍☠️ Buccaneer Bounty", "SPECIAL", "buccaneer-bounty", 3, "Consultez le simulateur Buccaneer Bounty avant d'ouvrir vos coffres.", 7),
)


def obtenir_presets_evenements() -> tuple[list[PresetEvenementAlliance], dict]:
    """Charge les modèles rapides depuis la base et initialise ceux par défaut au premier lancement."""
    if not PresetEvenementAlliance.objects.exists():
        PresetEvenementAlliance.objects.bulk_create([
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
        ])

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
        pwr_bat = sum((b.niveau_actuel * 85000) + (b.niveau_truegold * 450000) for b in u.batiments.all())
        pwr_trp = 0
        soldats = 0
        for t in u.troupes.all():
            pwr_trp += t.effectif_total * MULTIPLICATEURS_TIER.get(t.tier_actuel, 55)
            soldats += t.effectif_total
        pwr_heros = sum(
            int((h.niveau * 12000) + (h.etoiles * 280000) + (h.equipement_exclusif * 160000))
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
    events_alliance = EvenementAlliance.objects.all().prefetch_related("participations", "participations__joueur")
    total_events = events_alliance.count()

    event_id = request.GET.get("event_id")
    event_actif = events_alliance.filter(id=event_id).first() if event_id else events_alliance.first()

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

        suivi_membres.append({
            "joueur": j,
            "utilise_app": j.compte_utilisateur is not None,
            "puissance": pwr_actuelle,
            "delta_pwr": delta_pwr,
            "soldats": soldats_actuels,
            "delta_trp": delta_trp,
            "nb_pres": nb_pres,
            "total_events": total_events,
            "taux_presence": taux_presence,
        })

    suivi_membres.sort(key=lambda x: x["puissance"], reverse=True)

    return render(
        request,
        "alliance/dashboard.html",
        {
            "suivi_membres": suivi_membres,
            "events_alliance": events_alliance[:15],
            "event_actif": event_actif,
            "participations_actives": event_actif.participations.select_related("joueur") if event_actif else [],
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
        messages.info(request, f"ℹ️ {joueur.pseudo_jeu} possède déjà un accès actif (ID : {joueur.game_id}).")
        return redirect("alliance:dashboard")

    if not joueur.game_id:
        messages.error(request, f"⚠️ Impossible de créer un accès pour {joueur.pseudo_jeu} : aucun Game ID renseigné.")
        return redirect("alliance:dashboard")

    mdp_genere = f"KS-{secrets.randbelow(900000) + 100000}"

    compte_existant = MembreAlliance.objects.filter(game_id=joueur.game_id).first()
    if compte_existant:
        joueur.compte_utilisateur = compte_existant
        joueur.save(update_fields=["compte_utilisateur"])
        messages.success(request, f"✅ Compte existant relié pour {joueur.pseudo_jeu} (ID : {joueur.game_id}).")
        return redirect("alliance:dashboard")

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
    return redirect("alliance:dashboard")

@login_required
@require_POST
def reinitialiser_mdp_joueur(request, joueur_id):
    """Génère un nouveau mot de passe provisoire pour un membre ayant déjà un compte."""
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    joueur = get_object_or_404(JoueurAlliance, id=joueur_id)
    compte = joueur.compte_utilisateur

    if compte is None:
        messages.error(request, f"⚠️ {joueur.pseudo_jeu} n'a pas encore de compte actif.")
        return redirect("alliance:dashboard")

    nouveau_mdp = f"KS-{secrets.randbelow(900000) + 100000}"
    compte.set_password(nouveau_mdp)
    compte.save(update_fields=["password"])

    messages.success(
        request,
        f"🔄 Mot de passe réinitialisé pour {joueur.pseudo_jeu} — Identifiant (Game ID) : {compte.game_id} | Nouveau mot de passe : {nouveau_mdp}",
    )
    return redirect("alliance:dashboard")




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
            row_clean = {str(k).strip().lower(): str(v or "").replace("\xa0", " ").strip() for k, v in row.items() if k}
            pseudo = row_clean.get("name") or row_clean.get("nom") or row_clean.get("pseudo")
            if not pseudo:
                continue

            gid = row_clean.get("id") or row_clean.get("game_id") or row_clean.get("gameid") or None
            grade = _normaliser_grade(row_clean.get("rank") or row_clean.get("grade") or "R2")
            pwr_str = re.sub(r"\D", "", row_clean.get("current power") or row_clean.get("puissance") or row_clean.get("power") or "0")
            puissance = int(pwr_str) if pwr_str else 0
            tg_level = row_clean.get("tg level") or row_clean.get("tc") or row_clean.get("niveau_tc") or "TC 30"

            defaults_data = {
                "pseudo_jeu": pseudo,
                "role_alliance": grade,
                "puissance_manuelle": puissance,
                "niveau_tc": tg_level,
                "actif_dans_alliance": True,
            }

            if gid:
                defaults_data["game_id"] = gid
                joueur_obj = JoueurAlliance.objects.filter(game_id=gid).first() or JoueurAlliance.objects.filter(pseudo_jeu__iexact=pseudo).first()
                if joueur_obj:
                    for k_attr, v_attr in defaults_data.items():
                        setattr(joueur_obj, k_attr, v_attr)
                    joueur_obj.save()
                else:
                    joueur_obj = JoueurAlliance.objects.create(**defaults_data)
            else:
                joueur_obj, _ = JoueurAlliance.objects.update_or_create(pseudo_jeu=pseudo, defaults=defaults_data)

            if joueur_obj.compte_utilisateur:
                u = joueur_obj.compte_utilisateur
                u.pseudo_jeu = pseudo
                u.role_alliance = grade
                u.niveau_tc = tg_level
                u.save(update_fields=["pseudo_jeu", "role_alliance", "niveau_tc"])

            RelevePuissanceMembre.objects.update_or_create(
                joueur=joueur_obj,
                date_releve=aujourd_hui,
                defaults={"puissance_estimee": puissance, "soldats_totaux": joueur_obj.soldats_manuels, "niveau_tc": tg_level},
            )
            ids_ou_pseudos_presents.add(joueur_obj.id)
            ajouts += 1

        if request.POST.get("desactiver_absents") == "on" and ids_ou_pseudos_presents:
            JoueurAlliance.objects.exclude(id__in=ids_ou_pseudos_presents).update(actif_dans_alliance=False)

        messages.success(request, f"✅ {ajouts} membre(s) importé(s) depuis le CSV (IDs, Grades, Puissances & Niveaux TG mis à jour).")

    pseudo_uniq = request.POST.get("pseudo_jeu", "").replace("\xa0", " ").strip()
    if pseudo_uniq:
        gid = request.POST.get("game_id", "").strip() or None
        JoueurAlliance.objects.update_or_create(
            pseudo_jeu=pseudo_uniq,
            defaults={
                "game_id": gid,
                "role_alliance": _normaliser_grade(request.POST.get("role_alliance", "R2")),
                "niveau_tc": request.POST.get("niveau_tc", "TC 30").strip(),
                "puissance_manuelle": int(request.POST.get("puissance_manuelle") or 0),
                "actif_dans_alliance": True,
            },
        )
        messages.success(request, f"✅ {pseudo_uniq} enregistré dans le Roster.")

    return redirect("alliance:dashboard")

@login_required
@require_POST
def capturer_releve_puissance(request):
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")
    aujourd_hui = timezone.localdate()
    joueurs = JoueurAlliance.objects.filter(actif_dans_alliance=True).select_related("compte_utilisateur")
    for j in joueurs:
        pwr, soldats = _puissance_et_soldats_joueur(j)
        RelevePuissanceMembre.objects.update_or_create(
            joueur=j,
            date_releve=aujourd_hui,
            defaults={"puissance_estimee": pwr, "soldats_totaux": soldats, "niveau_tc": j.niveau_tc},
        )
    messages.success(request, f"📸 Relevé capturé pour les {joueurs.count()} membres du roster au {aujourd_hui}.")
    return redirect("alliance:dashboard")

@login_required
@require_POST
def creer_evenement_alliance(request):
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")
    type_ev = request.POST.get("type_event", "BEAR")
    titre = request.POST.get("titre", "").strip()
    date_ev = request.POST.get("date_event") or timezone.localdate().isoformat()
    if titre:
        ev = EvenementAlliance.objects.create(type_event=type_ev, titre=titre, date_heure_utc=date_ev, cree_par=request.user)
        joueurs = JoueurAlliance.objects.filter(actif_dans_alliance=True)
        ParticipationMembre.objects.bulk_create([ParticipationMembre(evenement=ev, joueur=j, statut="ABSENT") for j in joueurs])
        return redirect(f"/alliance/?event_id={ev.id}")
    return redirect("alliance:dashboard")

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
@login_required
def commandement_r4_r5(request):
    """Centre de commandement unifié R4/R5 : gestion des événements et accès au roster."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5.")
    
    presets_liste, presets_json = obtenir_presets_evenements()
    modeles_events = ModeleEvenement.objects.all().order_by("prochaine_date_debut", "nom")
    events_alliance = EvenementAlliance.objects.all().order_by("-date_heure_utc")[:10]
    membres_actifs = JoueurAlliance.objects.filter(actif_dans_alliance=True).select_related("compte_utilisateur")
    config_serveur, _ = ConfigurationServeur.objects.get_or_create(id=1)

    return render(
        request,
        "alliance/commandement_r4.html",
        {
            "modeles_events": modeles_events,
            "events_alliance": events_alliance,
            "membres_actifs": membres_actifs,
            "config_serveur": config_serveur,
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
    date_cible = timezone.datetime.fromisoformat(date_debut_str).date() if date_debut_str else modele.prochaine_date_debut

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
    date_str = request.POST.get("prochaine_date_debut") or timezone.localdate().isoformat()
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
            messages.success(request, f"✅ Événement « {nom} » créé et déployé à toute l'alliance !")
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
        messages.error(request, "Veuillez renseigner votre clé API MightPulse (kss_...) avant de synchroniser.")
        return redirect("alliance:commandement_r4")

    try:
        client = MightPulseClient(config.mightpulse_api_key)
        infos_royaume = client.get_kingdom_info(config.kingdom_id, tag_secours=config.alliance_tag)

        if infos_royaume.get("date_ouverture"):
            config.date_ouverture_serveur = infos_royaume["date_ouverture"]
            msg_age = f"Âge officiel : {infos_royaume['age_days']} jours (Ouvert le {config.date_ouverture_serveur.strftime('%d/%m/%Y')})."
        else:
            age_manuel = request.POST.get("age_serveur_manuel", "").strip()
            if age_manuel.isdigit() and int(age_manuel) > 0:
                from datetime import date, timedelta
                config.date_ouverture_serveur = date.today() - timedelta(days=int(age_manuel) - 1)
                msg_age = f"Alliance [{config.alliance_tag}] connectée ({infos_royaume['active_players']} membres) · Âge manuel calé à {age_manuel} jours."
            else:
                msg_age = f"Alliance [{config.alliance_tag}] connectée ({infos_royaume['active_players']} membres) ! Renseignez l'âge en jours du #2236 si besoin."

        config.derniere_synchro_utc = timezone.now()
        config.save(update_fields=["date_ouverture_serveur", "derniere_synchro_utc"])
        messages.success(request, f"✅ Connexion MightPulse réussie sur #{config.kingdom_id} ! {msg_age}")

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

        liste.append({
            "uid": f"roster_{j.id}",
            "nom": j.pseudo_jeu,
            "puissance_m": puissance_m,
            "badge": f"{j.role_alliance} · {etat_compte}",
            "source": "Roster",
        })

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
        uids_remplacants = set(request.POST.getlist("remplacants_uids")[:10]) - uids_titulaires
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
        uids_remplacants = set(request.POST.getlist("remplacants_uids")[:10]) - uids_titulaires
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
