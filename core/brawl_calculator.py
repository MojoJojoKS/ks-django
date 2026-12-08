def calculate_brawl_stats(player_data):
    """Calcule les statistiques de combat pour un joueur.

    Args:
        player_data (dict): Données du joueur contenant des clés comme 'attack', 'defense', etc.

    Returns:
        dict: Statistiques calculées avec des clés comme 'attack_power', 'defense', etc.
    """
    # Exemple de logique : multiplier les attaques par 1.2 et les défenses par 0.8
    return {
        "attack_power": player_data.get("attack", 0) * 1.2,
        "defense": player_data.get("defense", 0) * 0.8,
    }