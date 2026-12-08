from datetime import datetime, timedelta, timezone

CATALOGUE_TACHES_QUOTIDIENNES = (
    # --- PHASE 1 : RÉVEIL & RELANCE DES FILES PASSIVES (PREMIÈRE CONNEXION) ---
    {
        "id": "collect_overnight",
        "phase": "1. Première Connexion · Relancer les files passives",
        "titre": "Récolter la progression de la nuit (Bâtiments, Académie, Troupes, Coffres VIP/Mail)",
        "detail": "Récupérez d'abord tout ce qui est terminé avant de parcourir les menus.",
        "timing": "Dès la connexion",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": None,
        "lien": None,
        "lien_label": None,
    },
    {
        "id": "restart_queues",
        "phase": "1. Première Connexion · Relancer les files passives",
        "titre": "Relancer Construction & Recherche Académie + Demander l'Aide d'Alliance",
        "detail": "Ne laissez jamais les files de construction ou de recherche inactives. Demandez l'aide d'alliance immédiatement.",
        "timing": "Priorité #1",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": "guide",
        "lien": "/batiments/",
        "lien_label": "🏰 Guide Bâtiments",
    },
    {
        "id": "restart_troops",
        "phase": "1. Première Connexion · Relancer les files passives",
        "titre": "Relancer l'entraînement des 3 casernes (Infanterie, Cavalerie, Archers)",
        "detail": "Gardez les 3 files actives en continu. Conservez les promotions massives T-1 pour le Jour 3 KvK ou SG.",
        "timing": "Priorité #2",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": "guide",
        "lien": "/troupes/",
        "lien_label": "⚔️ Guide Troupes",
    },
    {
        "id": "send_gatherers",
        "phase": "1. Première Connexion · Relancer les files passives",
        "titre": "Envoyer toutes les marches inactives en récolte (avec héros récolteurs adaptés)",
        "detail": "Ciblez la ressource qui bloque votre prochain bâtiment/recherche. En KvK actif, utilisez le ratio sécurisé 50/20/30.",
        "timing": "Matin & Midi",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": "guide",
        "lien": "/troupes/",
        "lien_label": "📐 Ratios & Marches",
    },
    # --- PHASE 2 : INTEL, MISSIONS & CONTENU RENOUVELABLE ---
    {
        "id": "clear_intel",
        "phase": "2. Intel Missions, Quêtes & Arène",
        "titre": "Vider les Missions Intel avant le prochain refresh (00:00 · 08:00 · 16:00 UTC)",
        "detail": "Évitez que les nouvelles missions n'écrasent les anciennes. Rapportent des flèches de chasse pour le Bear Hunt.",
        "timing": "Avant 08h / 16h / 00h UTC",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": "event",
        "lien": "/events/",
        "lien_label": "📅 Bear Hunt",
    },
    {
        "id": "daily_missions",
        "phase": "2. Intel Missions, Quêtes & Arène",
        "titre": "Compléter les Missions Quotidiennes et réclamer tous les coffres avant 00:00 UTC",
        "detail": "Combinez les objectifs (récolte, entraînement, aide alliance) et réclamez les récompenses avant le reset.",
        "timing": "Avant 00:00 UTC",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": None,
        "lien": None,
        "lien_label": None,
    },
    {
        "id": "arena_attempts",
        "phase": "2. Intel Missions, Quêtes & Arène",
        "titre": "Utiliser les tentatives gratuites d'Arène (choisir des cibles gagnables)",
        "detail": "Source régulière d'équipement de héros. En F2P, gardez vos gemmes pour la Hero Roulette plutôt que des essais extra.",
        "timing": "Soir",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": "guide",
        "lien": "/heros/",
        "lien_label": "🦸‍♂️ Tier List Héros",
    },
    {
        "id": "mystic_trial",
        "phase": "2. Intel Missions, Quêtes & Arène",
        "titre": "Terminer les salles actives du Mystic Trial (Coliseum 50/10/40 · Forest 50/15/35 · Nexus 50/20/30)",
        "detail": "Vérifiez la salle ouverte du jour avant la fin de la fenêtre.",
        "timing": "Quotidien",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 15,
        "type_lien": "guide",
        "lien": "/troupes/",
        "lien_label": "📐 Ratios Mystic",
    },
    # --- PHASE 3 : ALLIANCE, ÉVÉNEMENTS, BOUTIQUES & DÉCRETS ---
    {
        "id": "alliance_tasks",
        "phase": "3. Alliance, Événements & Boutiques",
        "titre": "Aider tous les alliés (Help All), contribuer à la Tech d'Alliance & ouvrir les cadeaux",
        "detail": "Participez aux rallyes programmés (Bear Hunt, Vikings, événements d'alliance).",
        "timing": "À chaque connexion",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": "event",
        "lien": "/events/",
        "lien_label": "📅 Événements",
    },
    {
        "id": "check_events_before_spend",
        "phase": "3. Alliance, Événements & Boutiques",
        "titre": "Vérifier l'étape d'événement en cours AVANT de dépenser accélérateurs, éclats ou Truegold",
        "detail": "Alignez vos dépenses avec le Strongest Governor, Hall of Governors ou le KvK Prep pour doubler vos récompenses.",
        "timing": "Avant toute dépense",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": "event",
        "lien": "/events/",
        "lien_label": "📅 Calendrier KvK/SG",
    },
    {
        "id": "daily_decrees",
        "phase": "3. Alliance, Événements & Boutiques",
        "titre": "Activer les Décrets dans l'ordre : Productivity Day PUIS Rush Job",
        "detail": "Productivity Day augmente d'abord la production de la ville, maximisant le gain instantané de Rush Job.",
        "timing": "1x / jour",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": None,
        "lien": None,
        "lien_label": None,
    },
    {
        "id": "shops_refresh",
        "phase": "3. Alliance, Événements & Boutiques",
        "titre": "Utiliser les actualisations gratuites du Mystery Shop & vérifier les boutiques d'Alliance",
        "detail": "N'achetez que les matériaux prioritaires (Charm Designs, Forgehammers, Emblèmes) sans gaspiller vos gemmes.",
        "timing": "1x / jour",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": "guide",
        "lien": "/gear/",
        "lien_label": "🗡️ Guide Équipement",
    },
    # --- PHASE 4 : ENDGAME & SYSTÈMES DÉBLOQUÉS PAR ÂGE SERVEUR ---
    {
        "id": "pets_daily",
        "phase": "4. Endgame · Familiers, Maîtres & Truegold",
        "titre": "Activer les compétences quotidiennes des Familiers (Lion · Lynx · Loup Gris) & Pet Adventures",
        "detail": "Récupérez les drops du Lion (Truegold, Forgehammers) et l'endurance du Lynx. Gardez les Taming Marks pour les jours Pets.",
        "timing": "CD 23h",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 55,
        "type_lien": "guide",
        "lien": "/pets/",
        "lien_label": "🐺 Guide Familiers",
    },
    {
        "id": "masters_daily",
        "phase": "4. Endgame · Familiers, Maîtres & Truegold",
        "titre": "Dépenser les Journey Supplies (40/jour, plafond 100) & lancer l'apprentissage passif des Maîtres",
        "detail": "Les Journey Supplies ne donnent 0 point KvK : dépensez-les tous les jours pour ne jamais bloquer au plafond de 100.",
        "timing": "Plafond 100",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 101,
        "type_lien": "guide",
        "lien": "/masters/",
        "lien_label": "🎓 Guide Maîtres",
    },
    {
        "id": "truegold_crucible",
        "phase": "4. Endgame · Familiers, Maîtres & Truegold",
        "titre": "Utiliser le Creuset Truegold (Truegold Crucible) & 1er Super Raffinage quotidien (-50%)",
        "detail": "Convertissez vos ressources de base en Truegold chaque jour et profitez de la remise quotidienne de 50%.",
        "timing": "Reset 00:00 UTC",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 150,
        "type_lien": "guide",
        "lien": "/batiments/",
        "lien_label": "🏰 Guide Truegold",
    },
    # --- PHASE 5 : AVANT DÉCONNEXION / NUIT ---
    {
        "id": "before_bed",
        "phase": "5. Avant Déconnexion · Préparation de la nuit",
        "titre": "Lancer les chantiers/recherches longs, remplir les casernes & envoyer les récoltes longues",
        "detail": "Vérifiez que toutes les récompenses quotidiennes sont réclamées et activez un bouclier si vos stocks sont exposés.",
        "timing": "Avant de dormir",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "type_lien": None,
        "lien": None,
        "lien_label": None,
    },
    # --- PHASE 1 : RÉVEIL & RELANCE DES FILES PASSIVES (PREMIÈRE CONNEXION) ---
    {
        "id": "collect_overnight",
        "phase": "1. Première Connexion · Relancer les files passives",
        "titre": "Récolter la progression de la nuit (Bâtiments, Académie, Troupes, Coffres VIP/Mail)",
        "detail": "Récupérez d'abord tout ce qui est terminé avant de parcourir les menus.",
        "timing": "Dès la connexion",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": None,
        "lien_label": None,
    },
    {
        "id": "restart_queues",
        "phase": "1. Première Connexion · Relancer les files passives",
        "titre": "Relancer Construction & Recherche Académie + Demander l'Aide d'Alliance",
        "detail": "Ne laissez jamais les files de construction ou de recherche inactives. Demandez l'aide d'alliance immédiatement.",
        "timing": "Priorité #1",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": "/batiments/",
        "lien_label": "🏰 Bâtiments",
    },
    {
        "id": "restart_troops",
        "phase": "1. Première Connexion · Relancer les files passives",
        "titre": "Relancer l'entraînement des 3 casernes (Infanterie, Cavalerie, Archers)",
        "detail": "Gardez les 3 files actives en continu. Conservez les promotions massives T-1 pour le Jour 3 KvK ou SG.",
        "timing": "Priorité #2",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": "/troupes/",
        "lien_label": "⚔️ Troupes",
    },
    {
        "id": "send_gatherers",
        "phase": "1. Première Connexion · Relancer les files passives",
        "titre": "Envoyer toutes les marches inactives en récolte (avec héros récolteurs adaptés)",
        "detail": "Ciblez la ressource qui bloque votre prochain bâtiment/recherche. En KvK actif, utilisez le ratio sécurisé 50/20/30.",
        "timing": "Matin & Midi",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": "/troupes/",
        "lien_label": "📐 Formations",
    },
    # --- PHASE 2 : INTEL, MISSIONS & CONTENU RENOUVELABLE ---
    {
        "id": "clear_intel",
        "phase": "2. Intel Missions, Quêtes & Arène",
        "titre": "Vider les Missions Intel avant le prochain refresh (00:00 · 08:00 · 16:00 UTC)",
        "detail": "Évitez que les nouvelles missions n'écrasent les anciennes. Rapportent des flèches de chasse pour le Bear Hunt.",
        "timing": "Avant 08h / 16h / 00h UTC",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": None,
        "lien_label": None,
    },
    {
        "id": "daily_missions",
        "phase": "2. Intel Missions, Quêtes & Arène",
        "titre": "Compléter les Missions Quotidiennes et réclamer tous les coffres avant 00:00 UTC",
        "detail": "Combinez les objectifs (récolte, entraînement, aide alliance) et réclamez les récompenses avant le reset.",
        "timing": "Avant 00:00 UTC",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": None,
        "lien_label": None,
    },
    {
        "id": "arena_attempts",
        "phase": "2. Intel Missions, Quêtes & Arène",
        "titre": "Utiliser les tentatives gratuites d'Arène (choisir des cibles gagnables)",
        "detail": "Source régulière d'équipement de héros. En F2P, gardez vos gemmes pour la Hero Roulette plutôt que des essais extra.",
        "timing": "Soir",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": "/heros/",
        "lien_label": "🦸‍♂️ Héros",
    },
    {
        "id": "mystic_trial",
        "phase": "2. Intel Missions, Quêtes & Arène",
        "titre": "Terminer les salles actives du Mystic Trial (Coliseum 50/10/40 · Forest 50/15/35 · Nexus 50/20/30)",
        "detail": "Vérifiez la salle ouverte du jour avant la fin de la fenêtre.",
        "timing": "Quotidien",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 15,
        "lien": "/troupes/",
        "lien_label": "📐 Ratios Mystic",
    },
    # --- PHASE 3 : ALLIANCE, ÉVÉNEMENTS, BOUTIQUES & DÉCRETS ---
    {
        "id": "alliance_tasks",
        "phase": "3. Alliance, Événements & Boutiques",
        "titre": "Aider tous les alliés (Help All), contribuer à la Tech d'Alliance & ouvrir les cadeaux",
        "detail": "Participez aux rallyes programmés (Bear Hunt, Vikings, événements d'alliance).",
        "timing": "À chaque connexion",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": None,
        "lien_label": None,
    },
    {
        "id": "check_events_before_spend",
        "phase": "3. Alliance, Événements & Boutiques",
        "titre": "Vérifier l'étape d'événement en cours AVANT de dépenser accélérateurs, éclats ou Truegold",
        "detail": "Alignez vos dépenses avec le Strongest Governor, Hall of Governors ou le KvK Prep pour doubler vos récompenses.",
        "timing": "Avant toute dépense",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": "/inventaire/",
        "lien_label": "🎒 Mon Sac",
    },
    {
        "id": "daily_decrees",
        "phase": "3. Alliance, Événements & Boutiques",
        "titre": "Activer les Décrets dans l'ordre : Productivity Day PUIS Rush Job",
        "detail": "Productivity Day augmente d'abord la production de la ville, maximisant le gain instantané de Rush Job.",
        "timing": "1x / jour",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": None,
        "lien_label": None,
    },
    {
        "id": "shops_refresh",
        "phase": "3. Alliance, Événements & Boutiques",
        "titre": "Utiliser les actualisations gratuites du Mystery Shop & vérifier les boutiques d'Alliance",
        "detail": "N'achetez que les matériaux prioritaires (Charm Designs, Forgehammers, Emblèmes) sans gaspiller vos gemmes.",
        "timing": "1x / jour",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": None,
        "lien_label": None,
    },
    # --- PHASE 4 : ENDGAME & SYSTÈMES DÉBLOQUÉS PAR ÂGE SERVEUR ---
    {
        "id": "pets_daily",
        "phase": "4. Endgame · Familiers, Maîtres & Truegold",
        "titre": "Activer les compétences quotidiennes des Familiers (Lion · Lynx · Loup Gris) & Pet Adventures",
        "detail": "Récupérez les drops du Lion (Truegold, Forgehammers) et l'endurance du Lynx. Gardez les Taming Marks pour les jours Pets.",
        "timing": "CD 23h",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 55,
        "lien": "/pets/",
        "lien_label": "🐺 Familiers",
    },
    {
        "id": "masters_daily",
        "phase": "4. Endgame · Familiers, Maîtres & Truegold",
        "titre": "Dépenser les Journey Supplies (40/jour, plafond 100) & lancer l'apprentissage passif des Maîtres",
        "detail": "Les Journey Supplies ne donnent 0 point KvK : dépensez-les tous les jours pour ne jamais bloquer au plafond de 100.",
        "timing": "Plafond 100",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 101,
        "lien": "/masters/",
        "lien_label": "🎓 Maîtres",
    },
    {
        "id": "truegold_crucible",
        "phase": "4. Endgame · Familiers, Maîtres & Truegold",
        "titre": "Utiliser le Creuset Truegold (Truegold Crucible) & 1er Super Raffinage quotidien (-50%)",
        "detail": "Convertissez vos ressources de base en Truegold chaque jour et profitez de la remise quotidienne de 50%.",
        "timing": "Reset 00:00 UTC",
        "modes": ("STANDARD", "COMPETITIF"),
        "jour_min": 150,
        "lien": "/batiments/",
        "lien_label": "🏰 Truegold",
    },
    # --- PHASE 5 : AVANT DÉCONNEXION / NUIT ---
    {
        "id": "before_bed",
        "phase": "5. Avant Déconnexion · Préparation de la nuit",
        "titre": "Lancer les chantiers/recherches longs, remplir les casernes & envoyer les récoltes longues",
        "detail": "Vérifiez que toutes les récompenses quotidiennes sont réclamées et activez un bouclier si vos stocks sont exposés.",
        "timing": "Avant de dormir",
        "modes": ("EXPRESS", "STANDARD", "COMPETITIF"),
        "jour_min": 0,
        "lien": None,
        "lien_label": None,
    },
)


def calculer_timers_utc(now_utc: datetime | None = None) -> dict:
    """Calcule l'heure UTC exacte, le compte à rebours avant reset (00:00 UTC) et le prochain refresh Intel."""
    if now_utc is None:
        now_utc = datetime.now(timezone.utc)

    demain_utc = (now_utc + timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    sec_reset = int((demain_utc - now_utc).total_seconds())
    h_res, rem = divmod(sec_reset, 3600)
    m_res = rem // 60

    # Refresh Intel : 00:00, 08:00 et 16:00 UTC
    heures_intel = (0, 8, 16, 24)
    prochaine_intel = demain_utc
    for h in heures_intel:
        candidat = now_utc.replace(
            hour=0, minute=0, second=0, microsecond=0
        ) + timedelta(hours=h)
        if candidat > now_utc:
            prochaine_intel = candidat
            break

    sec_intel = int((prochaine_intel - now_utc).total_seconds())
    h_int, rem_i = divmod(sec_intel, 3600)
    m_int = rem_i // 60

    return {
        "date_utc": now_utc.date(),
        "heure_utc_str": now_utc.strftime("%H:%M UTC"),
        "reset_dans": f"{h_res}h {m_res:02d}m",
        "intel_dans": f"{h_int}h {m_int:02d}m",
        "prochain_creneau_intel": prochaine_intel.strftime("%H:00 UTC"),
    }


def construire_checklist_quotidienne(
    age_serveur: int,
    mode_routine: str,
    taches_cochees: list[str],
    catalogue: tuple[dict, ...] | list[dict] = CATALOGUE_TACHES_QUOTIDIENNES,
) -> dict[str, list[dict]]:
    """Filtre les tâches Kingshot selon l'âge du serveur (jour_min) et le mode choisi."""
    coches_set = set(taches_cochees or [])
    mode_normalise = (mode_routine or "STANDARD").strip().upper()
    checklist_par_phase: dict[str, list[dict]] = {}

    for tache in catalogue:
        # 1. Filtrage sur l'âge du serveur en jours (jour_min)
        if age_serveur < tache.get("jour_min", 0):
            continue

        # 2. Filtrage sur le mode de routine (EXPRESS, STANDARD, COMPETITIF)
        modes_autorises = [m.upper() for m in tache.get("modes", ())]
        if mode_normalise not in modes_autorises:
            continue

        # 3. Regroupement par phase avec statut de complétion
        phase = tache.get("phase", "Général")
        titre = tache.get("titre", "")
        checklist_par_phase.setdefault(phase, []).append(
            {
                "id": tache["id"],
                "libelle": titre,
                "titre": titre,
                "detail": tache.get("detail", ""),
                "timing": tache.get("timing", ""),
                "type_lien": tache.get("type_lien", "guide"),
                "lien": tache.get("lien"),
                "lien_label": tache.get("lien_label"),
                "est_fait": tache["id"] in coches_set,
            }
        )

    return checklist_par_phase


# Exemple d'utilisation
if __name__ == "__main__":
    resultat = construire_checklist_quotidienne(
        age_serveur=17,
        mode_routine="standard",
        taches_cochees=["mise_en_place_salle"],
    )
    print(resultat)
