import pytest
from core.brawl_calculator import calculate_brawl_stats

def test_calculate_brawl_stats_normal_case():
    player_data = {"attack": 100, "defense": 80}
    result = calculate_brawl_stats(player_data)
    assert result["attack_power"] == 120.0
    assert result["defense"] == 64.0


def test_calculate_brawl_stats_missing_keys():
    player_data = {"attack": 50}
    result = calculate_brawl_stats(player_data)
    assert result["attack_power"] == 60.0
    assert result["defense"] == 0.0


def test_calculate_brawl_stats_empty_data():
    player_data = {}
    result = calculate_brawl_stats(player_data)
    assert result["attack_power"] == 0.0
    assert result["defense"] == 0.0