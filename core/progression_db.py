from datetime import date, timedelta
import re
import sqlite3
import cv2
import numpy as np
import pandas as pd
import pytesseract

DB_FILE = "alliance_kingshot.db"

SEUILS_SERVEUR_S_DEFAUT = {
    "master_power": 7_500_000,
    "pet_power": 6_644_160,
    "hero_gear_power": 5_059_161,
    "building_power": 5_079_408,
    "hero_power": 12_161_306,
    "tech_power": 3_879_251,
    "governor_gear": 4_412_010,
    "governor_charm": 5_294_834,
    "troop_power": 34_487_644,
}

LABELS_PILIERS = {
    "master_power": "Master Power (Experts)",
    "pet_power": "Pet Power (Familiers)",
    "hero_gear_power": "Hero Gear Power",
    "building_power": "Building Power",
    "hero_power": "Hero Power",
    "tech_power": "Tech Power",
    "governor_gear": "Governor Gear",
    "governor_charm": "Governor Charm",
    "troop_power": "Troop Power",
}

MOTS_CLES_PILIERS = {
    "master_power": ["master power"],
    "pet_power": ["pet power"],
    "hero_gear_power": ["hero gear power", "hero gear"],
    "building_power": ["building power"],
    "hero_power": ["hero power"],
    "tech_power": ["tech power"],
    "governor_gear": ["governor gear"],
    "governor_charm": ["governor charm"],
    "troop_power": ["troop power"],
}


def get_connection():
    return sqlite3.connect(DB_FILE)


def init_progression_db():
    """Crée les tables d'historique de progression et des seuils dynamiques du serveur."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS compte_progression (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date_releve TEXT UNIQUE NOT NULL,
                puissance_totale INTEGER DEFAULT 0,
                master_power INTEGER DEFAULT 0,
                pet_power INTEGER DEFAULT 0,
                hero_gear_power INTEGER DEFAULT 0,
                building_power INTEGER DEFAULT 0,
                hero_power INTEGER DEFAULT 0,
                tech_power INTEGER DEFAULT 0,
                governor_gear INTEGER DEFAULT 0,
                governor_charm INTEGER DEFAULT 0,
                troop_power INTEGER DEFAULT 0,
                note TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS serveur_seuils_s (
                pilier TEXT PRIMARY KEY,
                seuil_s INTEGER NOT NULL
            );
            """
        )
        for pilier, val in SEUILS_SERVEUR_S_DEFAUT.items():
            conn.execute(
                "INSERT OR IGNORE INTO serveur_seuils_s (pilier, seuil_s) VALUES (?, ?)",
                (pilier, val),
            )


def charger_seuils_serveur_s() -> dict[str, int]:
    """Charge les seuils S dynamiques du serveur depuis la base de données."""
    with get_connection() as conn:
        rows = conn.execute("SELECT pilier, seuil_s FROM serveur_seuils_s").fetchall()
    seuils = dict(SEUILS_SERVEUR_S_DEFAUT)
    for pilier, val in rows:
        seuils[pilier] = int(val)
    return seuils


def sauvegarder_seuils_serveur_s(nouveaux_seuils: dict[str, int]):
    """Met à jour les seuils S du serveur en base de données."""
    with get_connection() as conn:
        for pilier, val in nouveaux_seuils.items():
            conn.execute(
                """
                INSERT INTO serveur_seuils_s (pilier, seuil_s) VALUES (?, ?)
                ON CONFLICT(pilier) DO UPDATE SET seuil_s = excluded.seuil_s
                """,
                (pilier, int(val)),
            )


def enregistrer_releve_puissance(donnees: dict):
    total = sum(int(donnees[k]) for k in LABELS_PILIERS.keys())
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO compte_progression (
                date_releve, puissance_totale, master_power, pet_power, hero_gear_power,
                building_power, hero_power, tech_power, governor_gear, governor_charm, troop_power, note
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(date_releve) DO UPDATE SET
                puissance_totale = excluded.puissance_totale,
                master_power = excluded.master_power,
                pet_power = excluded.pet_power,
                hero_gear_power = excluded.hero_gear_power,
                building_power = excluded.building_power,
                hero_power = excluded.hero_power,
                tech_power = excluded.tech_power,
                governor_gear = excluded.governor_gear,
                governor_charm = excluded.governor_charm,
                troop_power = excluded.troop_power,
                note = excluded.note
            """,
            (
                donnees["date_releve"],
                total,
                donnees["master_power"],
                donnees["pet_power"],
                donnees["hero_gear_power"],
                donnees["building_power"],
                donnees["hero_power"],
                donnees["tech_power"],
                donnees["governor_gear"],
                donnees["governor_charm"],
                donnees["troop_power"],
                donnees.get("note", ""),
            ),
        )


def charger_historique_progression() -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM compte_progression ORDER BY date_releve ASC", conn
        )


def extraire_puissances_bilan_ocr(liste_images_bytes: list[bytes]) -> dict:
    """
    Extrait à la fois VOS puissances ('joueur') ET les seuils de référence du serveur ('serveur')
    pour chaque pilier détecté sur les captures d'écran.
    """
    valeurs_joueur = {}
    valeurs_serveur = {}

    for img_bytes in liste_images_bytes:
        file_bytes = np.asarray(bytearray(img_bytes), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        if img is None:
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
        texte = pytesseract.image_to_string(gray, config="--oem 3 --psm 6")
        lignes = [l.strip() for l in texte.splitlines() if l.strip()]

        for idx, ligne in enumerate(lignes):
            ligne_low = ligne.lower()

            for cle_bdd, aliases in MOTS_CLES_PILIERS.items():
                if cle_bdd == "hero_power" and "gear" in ligne_low:
                    continue

                if any(alias in ligne_low for alias in aliases):
                    zone_recherche = " ".join(lignes[idx : min(len(lignes), idx + 3)])
                    nombres_bruts = re.findall(r"\d[\d\s,.]{3,12}\d", zone_recherche)
                    grands_nombres = []
                    for nb_brut in nombres_bruts:
                        chiffres = re.sub(r"\D", "", nb_brut)
                        if chiffres and int(chiffres) >= 10_000:
                            grands_nombres.append(int(chiffres))

                    if len(grands_nombres) >= 1:
                        valeurs_joueur[cle_bdd] = grands_nombres[0]
                    if len(grands_nombres) >= 2:
                        valeurs_serveur[cle_bdd] = grands_nombres[1]

    return {"joueur": valeurs_joueur, "serveur": valeurs_serveur}


def calculer_projections_long_terme(
    df: pd.DataFrame, seuils_s: dict[str, int], horizon_jours: int = 60
) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()

    dernier = df.iloc[-1]
    premier = df.iloc[0]
    jours_ecoules = max(
        1,
        (
            date.fromisoformat(dernier["date_releve"])
            - date.fromisoformat(premier["date_releve"])
        ).days,
    )

    lignes = []
    for col, nom in LABELS_PILIERS.items():
        val_actuelle = int(dernier[col])
        seuil = int(seuils_s.get(col, SEUILS_SERVEUR_S_DEFAUT[col]))
        gain_total = val_actuelle - int(premier[col])
        gain_jour = gain_total / jours_ecoules if len(df) > 1 else 0
        projection_horizon = int(val_actuelle + (gain_jour * horizon_jours))

        if val_actuelle >= seuil:
            statut_s = "✅ Palier S atteint"
        elif gain_jour > 0:
            jours_restants = int((seuil - val_actuelle) / gain_jour)
            date_cible = date.fromisoformat(dernier["date_releve"]) + timedelta(
                days=jours_restants
            )
            statut_s = (
                f"🎯 Vers le {date_cible.strftime('%d/%m/%Y')} ({jours_restants} j.)"
            )
        else:
            statut_s = f"⏳ Manque {seuil - val_actuelle:,} pts"

        lignes.append(
            {
                "Catégorie": nom,
                "Actuel": val_actuelle,
                "Seuil S": seuil,
                "Complétion S": f"{min(100.0, val_actuelle / seuil * 100):.1f} %",
                "Rythme / semaine": int(gain_jour * 7),
                f"Projection (+{horizon_jours}j)": projection_horizon,
                "Estimation Palier S": statut_s,
            }
        )

    return pd.DataFrame(lignes)
