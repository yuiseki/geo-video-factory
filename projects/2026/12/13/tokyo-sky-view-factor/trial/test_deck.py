"""Pedestrian decks: OSM ways one can stand on, above the street and open to the sky."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[5] / "packages" / "pipeline"))

from open_sky import on_deck  # noqa: E402


def test_a_footway_bridge_is_a_deck():
    assert on_deck({"highway": "footway", "bridge": "yes", "layer": "2"})


def test_a_pedestrian_area_on_layer_2_is_a_deck():
    assert on_deck({"highway": "pedestrian", "area": "yes", "layer": "2"})


def test_street_level_tunnels_roofs_and_indoors_are_not():
    assert not on_deck({"highway": "footway"})
    assert not on_deck({"highway": "footway", "layer": "-1", "tunnel": "yes"})
    assert not on_deck({"highway": "footway", "bridge": "yes", "covered": "yes"})
    assert not on_deck({"highway": "footway", "layer": "2", "indoor": "yes"})
    assert not on_deck({"highway": "footway", "layer": "1", "footway": "crossing"})
    assert not on_deck({"highway": "primary", "bridge": "yes"})


def test_a_corridor_for_customers_only_is_not():
    # 上野駅: the corridor over the tracks inside the gates (way 401249117) is drawn as a footway bridge
    assert not on_deck({"highway": "footway", "bridge": "yes", "layer": "2", "level": "1", "access": "customers"})
    assert not on_deck({"highway": "footway", "bridge": "yes", "access": "private"})
