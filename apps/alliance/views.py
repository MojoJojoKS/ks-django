import csv
import io
import re
import secrets
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.models import MembreAlliance
from .models import EvenementAlliance, JoueurAlliance, ParticipationMembre, RelevePuissanceMembre

MULTIPLICATEURS_TIER = {"T6": 18, "T7": 26, "T8": 38, "T9": 55, "T10": 80, "T11": 115}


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
        ev = EvenementAlliance.objects.create(type_event=type_ev, titre=titre, date_event=date_ev, cree_par=request.user)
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