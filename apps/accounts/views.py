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
)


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
    user.pseudo_jeu = request.POST.get("pseudo_jeu", user.pseudo_jeu).strip()
    user.tag_alliance = request.POST.get("tag_alliance", user.tag_alliance).strip()
    user.niveau_tc = request.POST.get("niveau_tc", user.niveau_tc).strip()
    user.ratio_infanterie = int(request.POST.get("ratio_infanterie") or 50)
    user.ratio_cavalerie = int(request.POST.get("ratio_cavalerie") or 20)
    user.ratio_archers = int(request.POST.get("ratio_archers") or 30)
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
    """Tableau de bord réservé aux R4/R5 pour suivre le roster, la puissance et les stocks KvK."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5 de l'alliance.")

    membres = MembreAlliance.objects.filter(is_active=True).prefetch_related(
        "batiments", "troupes", "heros", "inventaire_items"
    )

    roster_data = []
    tot_puissance = 0
    tot_soldats = 0
    tot_truegold = 0

    for m in membres:
        pwr, soldats = _estimer_puissance_membre(m)
        inv_map = {it.item: it.stock_actuel for it in m.inventaire_items.all()}
        tg = inv_map.get("Truegold (Or Pur)", 0)
        acc_univ = inv_map.get("Accélérateurs Universels (min)", 0)
        eclats_or = inv_map.get("Éclats Héros Mythique (Or)", 0)
        visions = inv_map.get("Visions d'Artisan (Artisan's Vision)", 0)

        troupes_detail = " / ".join(
            f"{t.classe[:3]} {t.tier_actuel} ({t.effectif_total // 1000}k)"
            for t in m.troupes.all()
        )

        tot_puissance += pwr
        tot_soldats += soldats
        tot_truegold += tg

        roster_data.append(
            {
                "membre": m,
                "puissance": pwr,
                "soldats": soldats,
                "troupes_detail": troupes_detail,
                "truegold": tg,
                "acc_univ_h": acc_univ // 60,
                "eclats_or": eclats_or,
                "visions": visions,
            }
        )

    roster_data.sort(key=lambda x: x["puissance"], reverse=True)

    return render(
        request,
        "accounts/officier_alliance.html",
        {
            "roster_data": roster_data,
            "nb_membres": len(roster_data),
            "tot_puissance": tot_puissance,
            "tot_soldats": tot_soldats,
            "tot_truegold": tot_truegold,
        },
    )


@login_required
@require_POST
def creer_membre_rapide(request):
    """Permet à un R4/R5 de créer un compte membre (GameID + Mot de passe) directement depuis la vue officier."""
    if not _est_officier(request.user):
        raise PermissionDenied("Action réservée aux officiers R4/R5.")

    game_id = request.POST.get("game_id", "").strip()
    pseudo = request.POST.get("pseudo_jeu", "").strip()
    role = request.POST.get("role_alliance", "R2")
    niveau_tc = request.POST.get("niveau_tc", "TC 30").strip()
    password = request.POST.get("password", "").strip()

    if game_id and password:
        if MembreAlliance.objects.filter(game_id=game_id).exists():
            messages.error(request, f"Le GameID {game_id} existe déjà.")
        else:
            MembreAlliance.objects.create_user(
                game_id=game_id,
                password=password,
                pseudo_jeu=pseudo or game_id,
                role_alliance=role,
                tag_alliance=request.user.tag_alliance,
                niveau_tc=niveau_tc,
            )
            messages.success(
                request, f"Compte créé pour {pseudo or game_id} (ID: {game_id})."
            )

    return redirect("accounts:officier")


def _format_fr(valeur):
    return f"{int(valeur):,}".replace(",", " ")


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
