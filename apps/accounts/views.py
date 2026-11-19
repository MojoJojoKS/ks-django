from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from datetime import datetime, timezone as dt_timezone
from .models import InventaireItem, MembreAlliance, PreferenceRoutineJoueur
from apps.alliance.views import _puissance_et_soldats_joueur
from apps.alliance.models import EvenementAlliance
from apps.progression.models import RoutineQuotidienneJoueur

MULTIPLICATEURS_TIER = {"T6": 18, "T7": 26, "T8": 38, "T9": 55, "T10": 80, "T11": 115}




def _est_officier(user):
    return user.is_staff or user.is_superuser or user.role_alliance in ("R4", "R5")


def _estimer_puissance_membre(membre):
    pwr_bat = sum((b.niveau_actuel * 85000) + (b.niveau_truegold * 450000) for b in membre.batiments.all())
    pwr_trp = 0
    soldats = 0
    for t in membre.troupes.all():
        pwr_trp += t.effectif_total * MULTIPLICATEURS_TIER.get(t.tier_actuel, 55)
        soldats += t.effectif_total
    pwr_heros = sum(int((h.niveau * 12000) + (h.etoiles * 280000) + (h.equipement_exclusif * 160000)) for h in membre.heros.filter(actif=True))
    return pwr_bat + pwr_trp + pwr_heros, soldats


@login_required
def mon_inventaire(request):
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
        # Équipement Héros & Gouverneur (rappel catalogue)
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

    items = InventaireItem.objects.filter(joueur=request.user)
    par_categorie = {}
    for it in items:
        par_categorie.setdefault(it.categorie, []).append(it)
    return render(request, "accounts/inventaire.html", {"profil": request.user, "par_categorie": par_categorie})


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
        request.user.mightpulse_api_key = request.POST.get("mightpulse_api_key", "").strip()

    user.save()

    for key, val in request.POST.items():
        if key.startswith("stock_"):
            item_id = int(key.replace("stock_", ""))
            InventaireItem.objects.filter(id=item_id, joueur=user).update(stock_actuel=max(0, int(val or 0)))

    return redirect("accounts:inventaire")


@login_required
def vue_officier_alliance(request):
    """Tableau de bord réservé aux R4/R5 pour suivre le roster, la puissance et les stocks KvK."""
    if not _est_officier(request.user):
        raise PermissionDenied("Accès réservé aux officiers R4 et R5 de l'alliance.")

    membres = MembreAlliance.objects.filter(is_active=True).prefetch_related("batiments", "troupes", "heros", "inventaire_items")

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

        troupes_detail = " / ".join(f"{t.classe[:3]} {t.tier_actuel} ({t.effectif_total // 1000}k)" for t in m.troupes.all())

        tot_puissance += pwr
        tot_soldats += soldats
        tot_truegold += tg

        roster_data.append({
            "membre": m,
            "puissance": pwr,
            "soldats": soldats,
            "troupes_detail": troupes_detail,
            "truegold": tg,
            "acc_univ_h": acc_univ // 60,
            "eclats_or": eclats_or,
            "visions": visions,
        })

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
            messages.success(request, f"Compte créé pour {pseudo or game_id} (ID: {game_id}).")

    return redirect("accounts:officier")
def _format_fr(valeur):
    return f"{int(valeur):,}".replace(",", " ")


@login_required
def mon_profil_exploits(request):
    user = request.user
    pref_routine, _ = PreferenceRoutineJoueur.objects.get_or_create(joueur=user)

    # Sauvegarde du type de routine et de l'âge du serveur depuis la page Profil / Compte
    if request.method == "POST" and "action_routine" in request.POST:
        nouveau_mode = request.POST.get("mode_routine_defaut", "STANDARD").strip().upper()
        modes_valides = dict(RoutineQuotidienneJoueur.MODES_CHOICES).keys()

        if nouveau_mode in modes_valides:
            pref_routine.mode_routine_defaut = nouveau_mode
            pref_routine.age_serveur = max(1, int(request.POST.get("age_serveur") or pref_routine.age_serveur))
            pref_routine.save(update_fields=["mode_routine_defaut", "age_serveur"])

            # Synchronise immédiatement la routine du jour (UTC) pour le dashboard
            date_utc = datetime.now(dt_timezone.utc).date()
            RoutineQuotidienneJoueur.objects.update_or_create(
                joueur=user,
                date_utc=date_utc,
                defaults={"mode_routine": nouveau_mode},
            )
            messages.success(request, "✅ Préférence de routine quotidienne enregistrée !")
        return redirect("accounts:profil")

    # ... votre code existant (action_cle_api, fiche, exploits, context) ...

    


    fiche = getattr(user, "fiche_roster", None)
    medailles_exploits = []

    if fiche:
        pwr_actuelle, soldats_actuels = _puissance_et_soldats_joueur(fiche)
        participations = fiche.participations_alliance.select_related("evenement").order_by("-evenement__date_event")
        releves = list(fiche.releves_puissance.all()[:7])
        for attr in fiche.medailles_recues.select_related("medaille", "attribue_par"):
            desc = attr.motif if attr.motif else attr.medaille.description
            medailles_exploits.append({
                "icone": attr.medaille.icone,
                "titre": attr.medaille.titre,
                "description": f"{desc} ({attr.date_attribution.strftime('%d/%m/%Y')})",
                "debloque": True,
            })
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
            "debloque": "30" in str(user.niveau_tc) or "TG" in str(user.niveau_tc).upper(),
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

