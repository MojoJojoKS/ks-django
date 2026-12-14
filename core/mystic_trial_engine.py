from datetime import datetime, timezone
from django.db.models import Avg, Sum

SALLES_MYSTIC_TRIAL = [
    {
        "slug": "coliseum",
        "nom": "Coliseum",
        "icone": "🏛️",
        "jours": "Lundi · Jeudi",
        "jours_idx":[0, 3],
        "pilier": "Héros & Hero Gear",
        "ratio_principal": "50 / 15 / 35",
        "conseil_deblocage": "Seuls vos Héros (étoiles, compétences, widgets) et leur Hero Gear comptent.",
        "marches": 3,
    },
    {
        "slug": "forest",
        "nom": "Forest of Life",
        "icone": "🌲",
        "jours": "Mardi · Vendredi",
        "jours_idx":[1, 4],
        "pilier": "Familiers (Pets)",
        "ratio_principal": "50 / 15 / 35",
        "conseil_deblocage": "Aucun héros. Seuls vos Familiers (niveaux, raffinages, skills) s'appliquent.",
        "marches": 1,
    },
    {
        "slug": "crystal",
        "nom": "Crystal Cave",
        "icone": "💎",
        "jours": "Mardi · Vendredi",
        "jours_idx":[1, 4],
        "pilier": "Governor Charms (Charmes)",
        "ratio_principal": "60 / 20 / 20",
        "conseil_deblocage": "Aucun héros. Basé à 100% sur les niveaux de vos 18 Charmes de Gouverneur.",
        "marches": 1,
    },
    {
        "slug": "knowledge",
        "nom": "Knowledge Nexus",
        "icone": "📚",
        "jours": "Mercredi · Samedi",
        "jours_idx":[2, 5],
        "pilier": "Recherches Académie",
        "ratio_principal": "50 / 20 / 30",
        "conseil_deblocage": "Aucun héros. Basé à 100% sur vos technologies de combat de l'Académie.",
        "marches": 1,
    },
    {
        "slug": "molten",
        "nom": "Molten Fort",
        "icone": "🌋",
        "jours": "Mercredi · Samedi",
        "jours_idx":[2, 5],
        "pilier": "Governor Gear (Équipement Gouverneur)",
        "ratio_principal": "60 / 15 / 25",
        "conseil_deblocage": "Aucun héros. Basé à 100% sur les paliers de vos 6 pièces d'Équipement Gouverneur.",
        "marches": 1,
    },
    {
        "slug": "radiant",
        "nom": "Radiant Spire",
        "icone": "🏰",
        "jours": "Dimanche",
        "jours_idx":[6],
        "pilier": "Compte Complet (Toutes stats + Propres Troupes)",
        "ratio_principal": "50 / 15 / 35",
        "conseil_deblocage": "Cumule toutes vos stats (Héros, Gear, Charmes, Pets, Île, Tech) + vos propres troupes.",
        "marches": 3,
    },
]

def _est_3e_marche_debloquee(stage_str: str) -> bool:
    """Vérifie si le stage actuel de la salle dépasse le palier 25-10 de cette salle."""
    try:
        parts = [int(x) for x in str(stage_str).strip().split("-") if x.isdigit()]
        if len(parts) >= 2:
            return (parts[0], parts[1]) > (25, 10)
    except ValueError:
        pass
    return False


def get_salles_du_jour(date_utc=None):
    """Retourne les salles actives selon le jour UTC actuel (0=Lundi .. 6=Dimanche)."""
    if date_utc is None:
        date_utc = datetime.now(timezone.utc)
    jour_idx = date_utc.weekday()
    actives = [s for s in SALLES_MYSTIC_TRIAL if jour_idx in s["jours_idx"]]
    return actives if actives else [SALLES_MYSTIC_TRIAL[0]]


def evaluer_puissance_pilier(user, salle_slug):
    """
    Évalue le niveau/puissance réel du joueur sur le pilier spécifique de la salle
    à partir de ses modèles HeroJoueur, PetJoueur, PieceGovGear, CharmeGovGear, etc.
    """
    dernier_releve = user.releves_puissance.first() if hasattr(user, "releves_puissance") else None

    if salle_slug == "coliseum":
        heros_actifs = user.heros.filter(actif=True, etoiles__gt=0)
        nb_heros = heros_actifs.count()
        hero_gear_qs = user.hero_gear.all()
        niv_moy_gear = round(hero_gear_qs.aggregate(m=Avg("niveau_amelioration"))["m"] or 0, 1)
        pwr_txt = f" · Puissance Héros+Gear : {dernier_releve.hero_power + dernier_releve.hero_gear_power:,}" if dernier_releve else ""

        return {
            "pilier": "Héros & Hero Gear",
            "resume": f"{nb_heros} héros actifs · Niveau moyen Hero Gear : {niv_moy_gear}{pwr_txt}",
            "leviers_immediats": [
                "Équipez vos 3 sets principaux de Hero Gear sur les 3 meilleurs héros titulaires (1 Inf, 1 Cav, 1 Arc) de l'Escouade 1.",
                "Alignez le ratio de chaque escouade avec le héros fort qui la mène (ex: 50/10/40 si votre meilleur héros est Archer).",
                "Vérifiez que vous n'avez pas d'EXP bloquée sur les pièces secondaires (rangs 7–12) : reforgez-les gratuitement à 100% vers vos Gants Inf / Casque Arc.",
            ],
            "leviers_futurs": [
                "Acheter en priorité le Mithril et les Coffres d'Équipement Héros dans la boutique Mystic Trial.",
                "Monter vos héros clés au palier 4⭐ (débloque les compétences d'expédition niveau 4).",
            ],
        }

    elif salle_slug == "forest":
        pets_debloques = user.pets.filter(debloque=True)
        nb_pets = pets_debloques.count()
        top_pets = list(pets_debloques.order_by("-generation", "-niveau_actuel")[:3])
        top_txt = ", ".join(f"{p.nom_fr} (Niv.{p.niveau_actuel})" for p in top_pets) if top_pets else "Aucun"
        pwr_txt = f" · Pet Power : {dernier_releve.pet_power:,}" if dernier_releve else ""

        return {
            "pilier": "Familiers (Pets)",
            "resume": f"{nb_pets} familiers débloqués (Top : {top_txt}){pwr_txt}",
            "leviers_immediats": [
                "Si vous avez de la Pet Food en stock, montez vos familiers Gen 3+ jusqu'au prochain palier de 10 niveaux (0 pt KvK).",
                "Si la première ligne tombe trop vite, décalez le ratio de 50/15/35 vers 55/10/35.",
            ],
            "leviers_futurs": [
                "Priorisez l'Élan Niv. 15 -> Lion (Gen 3) puis Rhinocéros Niv. 30 -> Bison Puissant (Gen 4).",
                "Raffinez les statistiques PV Infanterie et Létalité Archers sur vos familiers Gen 3+.",
            ],
        }

    elif salle_slug == "crystal":
        charmes_qs = user.charmes.all()
        niv_moy_charmes = round(charmes_qs.aggregate(m=Avg("niveau"))["m"] or 0, 1)
        pwr_txt = f" · Puissance Charmes : {dernier_releve.governor_charm:,}" if dernier_releve else ""

        return {
            "pilier": "Governor Charms (18 Charmes)",
            "resume": f"Niveau moyen de vos 18 charmes : Niv. {niv_moy_charmes}{pwr_txt}",
            "leviers_immediats": [
                "Adaptez le ratio 60/20/20 vers la classe dont vos charmes sont les plus élevés (ex: 60/15/25 si Bottes/Gants Archers sont plus hauts).",
            ],
            "leviers_futurs": [
                "Achetez systématiquement les Charm Designs (Plans de charmes) dans la boutique Mystic Trial.",
                "Montez en priorité les charmes d'Infanterie (Casque/Plastron) et d'Archers (Bottes/Gants).",
            ],
        }

    elif salle_slug == "knowledge":
        acad = getattr(user, "etat_academie", None)
        niv_acad = acad.niveau_academie if acad else 25
        nb_techs = len(acad.niveaux_tech_json) if acad and acad.niveaux_tech_json else 0
        pwr_txt = f" · Tech Power : {dernier_releve.tech_power:,}" if dernier_releve else ""

        return {
            "pilier": "Recherches Académie & War Academy",
            "resume": f"Académie Niv. {niv_acad} · {nb_techs} technologies enregistrées{pwr_txt}",
            "leviers_immediats": [
                "Si une branche militaire (ex: Archers ou Infanterie) est plus avancée dans l'arbre Battle, ajustez le ratio 50/20/30 en sa faveur.",
            ],
            "leviers_futurs": [
                "Achetez la True Gold Dust dans la boutique Mystic Trial pour débloquer les troupes T11 à la War Academy.",
                "Priorisez les recherches d'Attaque, Létalité et Santé dans l'arbre Battle.",
            ],
        }

    elif salle_slug == "molten":
        gov_qs = list(user.gov_gear.all())
        paliers_txt = " · ".join(f"{p.piece[:4]}. {p.palier_actuel}" for p in gov_qs[:3]) if gov_qs else "Non renseigné"
        pwr_txt = f" · Gov Gear Power : {dernier_releve.governor_gear:,}" if dernier_releve else ""

        return {
            "pilier": "Governor Gear (6 Pièces)",
            "resume": f"{paliers_txt}{pwr_txt}",
            "leviers_immediats": [
                "Si vos pièces Infanterie (Casque/Plastron) ont un palier d'avance, passez de 60/15/25 à 65/15/20.",
            ],
            "leviers_futurs": [
                "Utilisez vos échanges hebdomadaires 100% (Satin/Fils -> Artisans Visions) pour monter Casque/Plastron (Inf) et Bottes/Gants (Arc).",
            ],
        }

    else:  # radiant
        troupes_tot = user.troupes.aggregate(tot=Sum("effectif_total"))["tot"] or 0
        ile = getattr(user, "etat_ile", None)
        fontaine = ile.fontaine_niv if ile else 5

        return {
            "pilier": "Compte Complet (Toutes stats + Propres Troupes)",
            "resume": f"{troupes_tot:,} troupes en caserne · Fontaine Île Niv. {fontaine}",
            "leviers_immediats": [
                "Vérifiez que vos 3 marches déploient uniquement vos troupes de plus haut tier (T10/T11).",
                "Placez vos décorations de l'Île donnant Attaque/Santé des troupes (Fontaine Niv. " + str(fontaine) + ").",
                "Répartissez vos 3 meilleurs trios de héros entre les 3 escouades (1 Inf + 1 Cav + 1 Arc par escouade).",
            ],
            "leviers_futurs": [
                "Priorisez Mithril > Charm Designs > True Gold Dust dans la boutique Mystic Trial.",
                "Promouvez vos troupes inférieures vers votre tier maximum lors du Jour 4 KvK.",
            ],
        }


def _normaliser_classe_hero(classe_str):
    c = (classe_str or "").strip().lower()
    if "cav" in c:
        return "Cavalerie"
    if "arc" in c or "tir" in c:
        return "Archers"
    return "Infanterie"


def generer_plan_essai_1(user, salle_slug: str, stage_salle: str = "1-1") -> dict:
    """
    Construit le Plan de Bataille pour le 1er essai à partir des vrais héros (HeroJoueur)
    et des équipements (PieceHeroGear) enregistrés sur le compte du joueur.
    """
    from core.troop_engine import _calculer_score_heros

    salle = next((s for s in SALLES_MYSTIC_TRIAL if s["slug"] == salle_slug), SALLES_MYSTIC_TRIAL[0])
    escouades = []

    if salle_slug in ("coliseum", "radiant"):
        porteurs_gear = set(
            user.hero_gear.exclude(hero_porteur="").values_list("hero_porteur", flat=True)
        )


        # Récupère tous les héros débloqués (étoiles > 0), en priorisant ceux marqués actifs
        tous_heros = list(user.heros.filter(etoiles__gt=0))
        tous_heros.sort(
            key=lambda h: (
                bool(h.actif),
                h.nom in porteurs_gear,
                _calculer_score_heros(h, mode="OFFENSIF")[0],
            ),
            reverse=True,
        )

        par_classe = {"Infanterie": [], "Cavalerie": [], "Archers": []}
        for h in tous_heros:
            cl = _normaliser_classe_hero(h.classe)
            par_classe[cl].append(h)

        # En Radiant Spire, on vérifie les troupes réelles en caserne pour éviter un ratio impossible
        dispo_troupes = {"Infanterie": 0, "Cavalerie": 0, "Archers": 0}
        if salle_slug == "radiant":
            for t in user.troupes.all():
                cl_t = _normaliser_classe_hero(t.classe)
                dispo_troupes[cl_t] += int(t.effectif_total or 0)

        tot_troupes = sum(dispo_troupes.values())
        # Si les troupes réelles sont renseignées en Radiant Spire, on calcule le ratio max soutenable sur 3 marches
        if salle_slug == "radiant" and tot_troupes > 0:
            p_inf_max = round((dispo_troupes["Infanterie"] / tot_troupes) * 100)
            p_cav_max = round((dispo_troupes["Cavalerie"] / tot_troupes) * 100)
            p_arc_max = max(0, 100 - p_inf_max - p_cav_max)
            ratio_moyen_compte = f"{p_inf_max} / {p_cav_max} / {p_arc_max}"
            configs = [
                ("Escouade 1 · Titulaire (Focus DPS)", "45 / 15 / 40", 0),
                ("Escouade 2 · Percée Cavalerie", "35 / 40 / 25", 1),
                (f"Escouade 3 · Reste Casernes (Max {p_inf_max}% Inf)", ratio_moyen_compte, 2),
            ]
        else:
            configs = [
                ("Escouade 1 · Titulaire (Focus DPS)", "50 / 10 / 40", 0),
                ("Escouade 2 · Percée Cavalerie", "50 / 35 / 15", 1),
                ("Escouade 3 · Mur Équilibré", "55 / 15 / 30", 2),
            ]

        for titre, ratio, idx in configs:
            trio_txt = []
            for cl in ("Infanterie", "Cavalerie", "Archers"):
                if idx < len(par_classe[cl]):
                    h = par_classe[cl][idx]
                    badge_gear = " 🛡️" if h.nom in porteurs_gear else ""
                    badge_inactif = " [réserve]" if not h.actif else ""
                    arme_txt = f" · +{h.equipement_exclusif}" if h.equipement_exclusif > 0 else ""
                    trio_txt.append(f"{h.nom} ({cl[:3]} {h.etoiles:.1f}⭐{arme_txt}{badge_gear}{badge_inactif})")
                else:
                    trio_txt.append(f"Héros au choix ({cl[:3]})")

            escouades.append({
                "titre": titre,
                "ratio": ratio,
                "heros": " · ".join(trio_txt),
            })


    else:
        escouades.append({
            "titre": "Escouade Unique (Sans Héros)",
            "ratio": salle["ratio_principal"],
            "heros": "Aucun héros autorisé dans cette salle (100% stats du pilier)",
        })

    if int(salle.get("marches", 1)) >= 3:
        nb_marches_max = 3 if _est_3e_marche_debloquee(stage_salle) else 2
    else:
        nb_marches_max = int(salle.get("marches", 1))
    escouades = escouades[:nb_marches_max]

    pilier_info = evaluer_puissance_pilier(user, salle_slug)
    audit = auditer_equipements_heros_et_troupes(user) if salle_slug in ("coliseum", "radiant") else None

    return {
        "salle": salle,
        "escouades": escouades,
        "pilier_info": pilier_info,
        "audit": audit,
    }





def diagnostiquer_tentative(
    salle_slug: str,
    ratio_utilise: str,
    ennemi_initial: int,
    ennemi_restant: int,
    numero_essai: int = 1,
    user=None,
) -> dict:
    """
    Analyse le résultat d'un essai et détermine s'il s'agit d'un problème de Formation/RNG
    ou d'un Mur de Niveau Général, puis propose le prochain ajustement.
    """
    salle = next((s for s in SALLES_MYSTIC_TRIAL if s["slug"] == salle_slug), SALLES_MYSTIC_TRIAL[0])

    if ennemi_restant <= 0:
        return {
            "statut": "VICTOIRE",
            "badge": "success",
            "titre": "Stage Validé !",
            "explication": "Votre formation a franchi le palier. Vos récompenses hebdomadaires passives sont définitivement augmentées.",
            "prochaine_action": "Passez au stage suivant avec la même formation jusqu'au prochain blocage.",
            "nouveau_ratio": ratio_utilise,
            "ameliorations_immediates": [],
            "ameliorations_futures": [],
        }

    pct_restant = round((ennemi_restant / max(ennemi_initial, 1)) * 100, 1)

    try:
        parts = [int(x.strip()) for x in ratio_utilise.replace("%", "").split("/")]
        inf, cav, arc = parts[0], parts[1], parts[2]
    except Exception:
        inf, cav, arc = 50, 15, 35

    # Cas 1 : Défaite très serrée (< 12% restants) -> RNG / Micro-ajustement 3%
    if pct_restant < 12.0:
        nouveau_ratio = f"{min(inf + 3, 70)} / {max(cav - 3, 5)} / {arc}"
        return {
            "statut": "RNG_OU_MICRO_AJUSTEMENT",
            "badge": "warning",
            "titre": f"Défaite très serrée ({pct_restant}% ennemis restants) — Variance RNG ou micro-ratio",
            "explication": (
                "Votre niveau sur ce pilier est suffisant pour passer ce stage. La variance des compétences "
                "d'Expédition (double tir des Archers, percée Cavalerie) explique ce faible écart."
            ),
            "prochaine_action": f"Relancez immédiatement l'essai #{numero_essai + 1} (essais gratuits) ou testez {nouveau_ratio}.",
            "nouveau_ratio": nouveau_ratio,
            "ameliorations_immediates": [
                "Épuisez vos 5 tentatives quotidiennes avant de tout modifier : le combat peut passer tel quel.",
                f"Si vous bloquez encore après 2 essais, passez à {nouveau_ratio} (+3% Infanterie) pour gagner 1 tour de survie.",
            ],
            "ameliorations_futures": [],
        }

    # Cas 2 : Défaite modérée (12% à 30% restants) -> Problème de Formation / Répartition
    elif pct_restant <= 30.0:
        if numero_essai == 1:
            nouveau_ratio = f"{min(inf + 5, 70)} / {max(cav - 5, 5)} / {arc}"
            conseil_tactique = f"Décalez 5% de Cavalerie vers l'Infanterie ({nouveau_ratio}) pour empêcher la ligne arrière de tomber trop tôt."
        else:
            nouveau_ratio = f"{inf} / {max(cav - 5, 5)} / {min(arc + 5, 50)}"
            conseil_tactique = f"Décalez 5% de Cavalerie vers les Archers ({nouveau_ratio}) pour augmenter les dégâts de fin de combat."

        immediates = [
            f"Appliquez le ratio ajusté : {nouveau_ratio} et lancez l'essai #{numero_essai + 1}.",
        ]
        if salle_slug in ("coliseum", "radiant"):
            immediates.append(
                "Intervertissez l'ordre de vos marches (mettez votre escouade la plus forte en Position 1 ou 2) "
                "et vérifiez que vos pièces de Hero Gear sont bien équipées sur vos 3 titulaires."
            )

        return {
            "statut": "PROBLEME_FORMATION",
            "badge": "info",
            "titre": f"Problème de Formation ({pct_restant}% ennemis restants)",
            "explication": (
                "Ce n'est pas un mur de puissance : un décalage ciblé de 5% de troupes ou une meilleure "
                "répartition des héros/équipements suffit à combler cet écart."
            ),
            "prochaine_action": conseil_tactique,
            "nouveau_ratio": nouveau_ratio,
            "ameliorations_immediates": immediates,
            "ameliorations_futures": [
                "Continuez d'ajuster par pas de 3 à 5% dans la direction qui réduit le plus les survivants ennemis.",
            ],
        }

    # Cas 3 : Défaite nette (> 30% restants) -> Mur de Niveau Général sur le pilier
    else:
        audit_immediat = auditer_equipements_heros_et_troupes(user)["alertes_gear"] if user else [
            "Vérifiez que votre Hero Gear principal est bien équipé sur vos héros actifs (page Équipement)."
        ]
        return {
            "statut": "MUR_DE_NIVEAU",
            "badge": "danger",
            "titre": f"Mur de Puissance / Niveau Général ({pct_restant}% ennemis restants)",
            "explication": (
                f"L'écart dépasse 30% : un simple ajustement de ratio ne suffira pas. "
                f"Votre compte manque actuellement de puissance sur le pilier « {salle['pilier']} »."
            ),
            "prochaine_action": (
                "Arrêtez d'ajuster les ratios sur ce stage : appliquez les optimisations immédiates ci-dessous "
                "ou revenez la semaine prochaine après avoir renforcé ce pilier."
            ),
            "nouveau_ratio": ratio_utilise,
            "ameliorations_immediates": audit_immediat + [
                "Si vous avez de la Pet Food ou de l'EXP Hero Gear en stock (0 pt KvK), dépensez-les maintenant.",
            ],
            "ameliorations_futures": [
                f"Renforcez le pilier : {salle['pilier']} ({salle['conseil_deblocage']}).",
                "Dépensez vos Mystic Crystals en priorité sur le Mithril, les Charm Designs et la True Gold Dust.",
            ],
        }

def auditer_equipements_heros_et_troupes(user):
    """
    1. Vérifie pièce par pièce que le meilleur héros actif de chaque classe porte bien le set principal.
    2. Calcule le déficit exact d'Infanterie pour tenir 3 marches complètes en Radiant Spire.
    """
    from core.troop_engine import _calculer_score_heros

    # 1. Meilleur héros actif par classe
    tous_heros = list(user.heros.filter(actif=True, etoiles__gt=0))
    tous_heros.sort(key=lambda h: _calculer_score_heros(h, mode="OFFENSIF")[0], reverse=True)

    meilleurs_par_classe = {}
    for h in tous_heros:
        cl = _normaliser_classe_hero(h.classe)
        if cl not in meilleurs_par_classe:
            meilleurs_par_classe[cl] = h

    # 2. Vérification des 12 pièces de PieceHeroGear
    alertes_gear = []
    for cl, meilleur_h in meilleurs_par_classe.items():
        pieces_cl = user.hero_gear.filter(classe=cl)
        mauvais_porteurs = set()
        pieces_vides = 0
        for p in pieces_cl:
            porteur = (p.hero_porteur or "").strip()
            if not porteur:
                pieces_vides += 1
            elif porteur.lower() != meilleur_h.nom.strip().lower():
                mauvais_porteurs.add(f"{p.piece} sur {porteur}")

        if mauvais_porteurs or pieces_vides > 0:
            details = []
            if mauvais_porteurs:
                details.append(", ".join(sorted(mauvais_porteurs)))
            if pieces_vides > 0:
                details.append(f"{pieces_vides} pièce(s) non équipée(s)")
            alertes_gear.append(
                f"⚠️ Set {cl} : équipez tout sur {meilleur_h.nom} ({meilleur_h.etoiles:.1f}⭐) — actuellement : {' · '.join(details)}."
            )

    if not alertes_gear and meilleurs_par_classe:
        resume_porteurs = " · ".join(f"{cl[:3]}: {h.nom} ✅" for cl, h in meilleurs_par_classe.items())
        alertes_gear.append(f"✅ Sets principaux Hero Gear correctement équipés ({resume_porteurs}).")

    # 3. Calcul du déficit d'Infanterie sur 3 marches complètes (Radiant Spire)
    troupes_map = {"Infanterie": 0, "Cavalerie": 0, "Archers": 0}
    for t in user.troupes.all():
        cl_t = _normaliser_classe_hero(t.classe)
        troupes_map[cl_t] += int(t.effectif_total or 0)

    total_troupes = sum(troupes_map.values())
    # Capacité estimée d'une marche = total_troupes / 3 (ou min 100k par marche si casernes petites)
    cap_marche_estimee = max(total_troupes // 3, 100_000)
    # Besoin cible pour 3 marches Radiant Spire : ~52% Infanterie sur 3 marches (50% + 50% + 55%)
    besoin_inf_3_marches = int(round(cap_marche_estimee * 3 * 0.516))
    manque_inf_radiant = max(0, besoin_inf_3_marches - troupes_map["Infanterie"])

    return {
        "alertes_gear": alertes_gear,
        "troupes_map": troupes_map,
        "cap_marche_estimee": cap_marche_estimee,
        "besoin_inf_3_marches": besoin_inf_3_marches,
        "manque_inf_radiant": manque_inf_radiant,
    }

def extraire_donnees_rapport_mystic(uploaded_file) -> dict | None:
    """
    Extrait automatiquement les troupes ennemies initiales, les survivants ennemis
    et le numéro de stage depuis une capture d'écran de rapport de combat Mystic Trial.
    """
    import os
    import re
    import tempfile

    tmp_path = None
    try:
        suffix = os.path.splitext(getattr(uploaded_file, "name", "rapport.png"))[1] or ".png"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            for chunk in uploaded_file.chunks():
                tmp.write(chunk)
            tmp_path = tmp.name

        try:
            import pytesseract
            from PIL import Image

            texte = pytesseract.image_to_string(Image.open(tmp_path), config="--psm 6")
        except Exception:
            import easyocr

            reader = easyocr.Reader(["en", "fr"], gpu=False, verbose=False)
            texte = "\n".join(reader.readtext(tmp_path, detail=0))

        # 1. Recherche d'un stage (ex: 26-1, 25-10)
        stage_match = re.search(r"\b(\d{1,2}\s*-\s*\d{1,2})\b", texte)
        stage_trouve = stage_match.group(1).replace(" ", "") if stage_match else None

        # 2. Extraction des grands nombres (troupes totales / survivants)
        nombres_bruts = re.findall(r"\b\d{1,3}(?:[\s,.\u00a0]\d{3})+\b|\b\d{4,8}\b", texte)
        valeurs = []
        for nb in nombres_bruts:
            val = int(re.sub(r"\D", "", nb))
            if val >= 1000:
                valeurs.append(val)

        # Sur un rapport Mystic Trial, la colonne de droite (Ennemi) affiche Total puis Survivants/Blessés
        if len(valeurs) >= 2:
            # Les 2 plus grandes valeurs distinctes ou les valeurs de la colonne droite
            uniques_desc = sorted(set(valeurs), reverse=True)
            ennemi_initial = uniques_desc[0]
            ennemi_restant = min(valeurs[-1], ennemi_initial)
            return {
                "stage": stage_trouve,
                "ennemi_initial": ennemi_initial,
                "ennemi_restant": ennemi_restant,
            }
    except Exception:
        return None
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)

    return None

def diagnostiquer_tentative_multicombats(
    salle_slug: str,
    combats: list[dict],
    numero_essai: int = 1,
    user=None,
) -> dict:
    """
    Analyse une tentative composée de 1 à 3 combats successifs (vagues).
    Identifie la vague bloquante et ajuste uniquement le ratio de l'escouade correspondante.
    """
    combats_valides = [c for c in combats if c.get("init", 0) > 0 or c.get("restant", 0) > 0]
    if not combats_valides:
        combats_valides = [{"num": 1, "ratio": "50 / 15 / 35", "init": 1_000_000, "restant": 0}]

    tot_init = sum(max(c["init"], c["restant"]) for c in combats_valides)
    tot_restant = sum(c["restant"] for c in combats_valides)

    # Cherche le premier combat perdu (restant > 0)
    combat_perdu = next((c for c in combats_valides if c["restant"] > 0), None)

    if combat_perdu is None:
        diag = diagnostiquer_tentative(salle_slug, combats_valides[0]["ratio"], tot_init, 0, numero_essai, user)
        diag["ratios_proposes"] = [c["ratio"] for c in combats]
        diag["tot_restant"] = 0
        diag["pct_restant_global"] = 0.0
        return diag

    # Diagnostique spécifiquement le combat qui a bloqué
    diag = diagnostiquer_tentative(
        salle_slug=salle_slug,
        ratio_utilise=combat_perdu["ratio"],
        ennemi_initial=max(combat_perdu["init"], combat_perdu["restant"], 1),
        ennemi_restant=combat_perdu["restant"],
        numero_essai=numero_essai,
        user=user,
    )

    pct_global = round((tot_restant / max(tot_init, 1)) * 100, 1)
    vagues_gagnees = [f"Combat #{c['num']}" for c in combats_valides if c["restant"] == 0]
    esc_nom = combat_perdu.get("escouade") or f"Escouade #{combat_perdu['num']}"
    prefixe_vague = (
        f"[Bloqué au Combat #{combat_perdu['num']} avec {esc_nom} · {', '.join(vagues_gagnees)} gagné(s)] "
        if vagues_gagnees
        else f"[Bloqué dès le Combat #{combat_perdu['num']} avec {esc_nom}] "
    )

    diag["titre"] = f"{prefixe_vague}{diag['titre']}"
    diag["tot_restant"] = tot_restant
    diag["pct_restant_global"] = pct_global

    # Conserve les ratios des combats gagnés et applique le nouveau ratio uniquement sur la vague perdue
    nouveaux_ratios = []
    for c in combats:
        if c["num"] == combat_perdu["num"]:
            nouveaux_ratios.append(diag["nouveau_ratio"])
        else:
            nouveaux_ratios.append(c["ratio"])
    diag["ratios_proposes"] = nouveaux_ratios
    return diag

def _lire_un_rapport_mystic(uploaded_file) -> dict | None:
    """Extrait les données d'une seule capture d'écran de rapport Mystic Trial."""
    import os
    import re
    import tempfile

    tmp_path = None
    try:
        suffix = os.path.splitext(getattr(uploaded_file, "name", "rapport.png"))[1] or ".png"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            for chunk in uploaded_file.chunks():
                tmp.write(chunk)
            tmp_path = tmp.name

        from PIL import Image

        with Image.open(tmp_path) as im:
            w, h = im.size
            # On découpe la moitié droite (colonne Ennemis) + en-tête (Stage) pour éviter de lire tes propres troupes
            crop_ennemi = im.crop((int(w * 0.48), 0, w, h))
            crop_header = im.crop((0, 0, w, int(h * 0.25)))

            try:
                import pytesseract

                texte_header = pytesseract.image_to_string(crop_header, config="--psm 6")
                texte_ennemi = pytesseract.image_to_string(crop_ennemi, config="--psm 6")
            except Exception:
                import numpy as np
                import easyocr

                reader = easyocr.Reader(["en", "fr"], gpu=False, verbose=False)
                texte_header = "\n".join(reader.readtext(np.array(crop_header), detail=0))
                texte_ennemi = "\n".join(reader.readtext(np.array(crop_ennemi), detail=0))

        # 1. Stage éventuel (ex: 23-5)
        stage_match = re.search(r"\b(\d{1,2}\s*-\s*\d{1,2})\b", texte_header)
        stage_trouve = stage_match.group(1).replace(" ", "") if stage_match else None

        # 2. Extraction des nombres de la colonne droite (Total initial ennemi & Survivants)
        nombres_bruts = re.findall(r"\b\d{1,3}(?:[\s,.\u00a0]\d{3})+\b|\b\d{4,8}\b", texte_ennemi)
        valeurs = []
        for nb in nombres_bruts:
            val = int(re.sub(r"\D", "", nb))
            if val >= 500:
                valeurs.append(val)

        if not valeurs:
            return None

        ennemi_initial = max(valeurs)
        # Cherche explicitement un nombre à côté d'un mot-clé Survivant / Remaining / Alive, sinon prend la valeur finale
        surv_match = re.search(
            r"(?:surviv|remain|alive|restant)[^\d]{0,15}(\d[\d\s,.\u00a0]*)",
            texte_ennemi,
            re.IGNORECASE,
        )
        if surv_match:
            ennemi_restant = min(int(re.sub(r"\D", "", surv_match.group(1)) or 0), ennemi_initial)
        elif len(valeurs) >= 2:
            # Si le dernier nombre est égal au total initial, c'est souvent le total des pertes (= 0 survivant)
            dernier = valeurs[-1]
            ennemi_restant = 0 if dernier == ennemi_initial else min(dernier, ennemi_initial)
        else:
            ennemi_restant = 0

        return {
            "stage": stage_trouve,
            "ennemi_initial": ennemi_initial,
            "ennemi_restant": ennemi_restant,
        }
    except Exception:
        return None
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def extraire_donnees_rapports_mystic(liste_fichiers) -> list[dict]:
    """
    Traite 1 à 3 captures d'écran de rapports de combat Mystic Trial dans l'ordre
    et retourne la liste des combats extraits.
    """
    resultats = []
    for f in list(liste_fichiers)[:3]:
        res = _lire_un_rapport_mystic(f)
        if res:
            resultats.append(res)
    return resultats
