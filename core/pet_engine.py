import json
import os


def charger_referentiel_pets(chemin_json: str) -> list[dict]:
    if not os.path.exists(chemin_json):
        return []
    with open(chemin_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("pets", []) if isinstance(data, dict) else data


def simuler_plan_pets(referentiel: list[dict], pets_db: list[dict], stocks: dict) -> list[dict]:
    """Calcule les prochaines montées de niveau rentables pour les familiers débloqués."""
    food_dispo = int(stocks.get("food", 0))
    ref_map = {p["id"]: p for p in referentiel}
    etapes = []

    for p in sorted(pets_db, key=lambda x: (-int(x.get("generation", 1)), int(x.get("niveau_actuel", 1)))):
        if not p.get("debloque"):
            continue
        niv = int(p.get("niveau_actuel", 1))
        if niv >= 100:
            continue
        cout_food = niv * 1200
        meta = ref_map.get(p.get("pet_id"), {})
        etapes.append({
            "pet_id": p.get("pet_id"),
            "nom_fr": p.get("nom_fr") or meta.get("name", {}).get("FR", "Familier"),
            "generation": int(p.get("generation", 1)),
            "de_niv": niv,
            "vers_niv": niv + 1,
            "food": cout_food,
            "faisable": food_dispo >= cout_food,
            "effet_debloque": meta.get("skill", {}).get("name", {}).get("FR", "Bonus stats"),
        })
    return etapes
