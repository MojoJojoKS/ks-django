# Architecture Technique - KingShot

## Modules principaux
- **Comptes & Alliances :** `apps/accounts`, `apps/alliance`, `core/alliance_vikings_engine.py`, `core/tri_alliance_engine.py`, `core/mightpulse_client.py`
- **Événements & Boutiques :** `apps/events`, `core/event_engine.py`, `core/kvk_engine.py`, `core/castle_battle_engine.py`, `core/bear_ocr_engine.py`, `core/shop_engine.py`, `core/event_shop_engine.py`
- **Progression & Équipement :** `apps/gear`, `apps/progression`, `core/gear_engine.py`, `core/hero_engine.py`, `core/pet_engine.py`, `core/research_engine.py`, `core/troop_engine.py`, `core/synergy_engine.py`
- **Core :** `core/` (modules de calcul métier, OCR, API externes)
  *Fichiers principaux :*
  - `alliance_vikings_engine.py` (logique d'alliance Vikings)
  - `armament_engine.py` (génération d'armements)
  - `bear_ocr_engine.py` (traitement OCR Bear)
  - `brawl_engine.py` (logique de combat)
  - `building_engine.py` (construction de bâtiments)
  - `castle_battle_engine.py` (batailles de châteaux)
  - `db.py` (accès base de données)
  - `event_engine.py` (gestion d'événements)
  - `event_shop_engine.py` (boutiques d'événements)
  - `gear_engine.py` (équipements)
  - `governor_duel_engine.py` (duels de gouverneurs)
  - `hero_engine.py` (héros)
  - `island_engine.py` (îles)
  - `kvk_engine.py` (logique KVK)
  - `master_engine.py` (maîtres)
  - `mightpulse_client.py` (API MightPulse)
  - `mobilisation_engine.py` (mobilisation)
  - `mystic_divination_engine.py` (divination mystique)
  - `officer_project_engine.py` (projets d'officiers)
  - `pet_engine.py` (compagnons)
  - `pet_master_engine.py` (maîtres de compagnons)
  - `progression_db.py` (base de données progression)
  - `progression_tracker_engine.py` (suivi progression)
  - `research_engine.py` (recherches)
  - `roulette_engine.py` (roulette)
  - `routine_engine.py` (routine quotidienne)
  - `shop_engine.py` (boutiques)
  - `supercycle_engine.py` (super cycles)
  - `swordland_engine.py` (logique Swordland)
  - `synergy_engine.py` (synergies)
  - `tech_engine.py` (technologies)
  - `tri_alliance_engine.py` (tri alliance)
  - `troop_engine.py` (troupes)

## Démarrage
- Script de lancement : `./start.sh`
- Serveur Django : `venv/bin/python manage.py runserver`