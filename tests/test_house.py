"""Tests for core/appliance.py, core/house.py, core/solar.py and core/storage.py."""

import pytest

from core.appliance import Appliance, parse_hour_ranges, format_hour_ranges, validate_appliance_fields
from core.house import House
from core.solar import solar_w, solar_curve
from core.storage import load_sample, save_state, load_state, load_or_sample


def small_house():
    h = House("Test")
    h.add_room("Kitchen")
    h.add_room("Bedroom")
    h.add_appliance(Appliance("Fridge", "Kitchen", 150, 1))
    h.add_appliance(Appliance("LED", "Kitchen", 15, 3, [(18, 23)]))
    h.add_appliance(Appliance("Fan", "Bedroom", 80, 2))
    return h


# ---------- Appliance ----------

def test_appliance_wants_simple_and_wrapping_ranges():
    a = Appliance("AC", "Master", 1200, 5, [(13, 17), (22, 2)])
    assert a.wants(13) and a.wants(16)
    assert not a.wants(17)
    assert a.wants(23) and a.wants(0) and a.wants(1)
    assert not a.wants(2)
    assert a.wanted_hour_count() == 8


def test_appliance_dict_round_trip():
    a = Appliance("Fan", "Lounge", 80, 1, [(8, 24)], "🌀")
    b = Appliance.from_dict(a.to_dict())
    assert (b.name, b.room, b.watts, b.priority, b.wanted_hours, b.icon) == \
           ("Fan", "Lounge", 80, 1, [(8, 24)], "🌀")
    assert b.priority_name() == "Essential"
    assert b.key() == "Lounge/Fan"


def test_parse_and_format_hour_ranges():
    assert parse_hour_ranges("0-24") == [(0, 24)]
    assert parse_hour_ranges(" 13-17, 22-2 ") == [(13, 17), (22, 2)]
    assert parse_hour_ranges("") == [(0, 24)]
    assert format_hour_ranges([(0, 24), (13, 17)]) == "0-24, 13-17"
    for bad in ["abc", "5", "25-26", "3-3", "x-4"]:
        with pytest.raises(ValueError):
            parse_hour_ranges(bad)


def test_validate_appliance_fields():
    assert validate_appliance_fields("Fan", 80, 2, [(0, 24)]) == []
    assert len(validate_appliance_fields("", "abc", 9, [(0, 24)])) == 3


# ---------- House ----------

def test_house_watts_are_recursive_sums():
    h = small_house()
    assert h.room_watts("Kitchen") == 165
    assert h.room_watts("Bedroom") == 80
    assert h.room_watts("Nowhere") == 0
    assert h.total_watts() == 245


def test_all_appliances_in_room_order():
    h = small_house()
    assert [a.name for a in h.all_appliances()] == ["Fridge", "LED", "Fan"]
    assert h.appliance_count() == 3


def test_duplicate_room_and_appliance_rejected():
    h = small_house()
    with pytest.raises(ValueError):
        h.add_room("Kitchen")
    with pytest.raises(ValueError):
        h.add_room("   ")
    with pytest.raises(ValueError):
        h.add_appliance(Appliance("Fridge", "Kitchen", 100))
    with pytest.raises(ValueError):
        h.add_appliance(Appliance("Lamp", "Garage", 10))


def test_same_appliance_name_in_two_rooms_is_fine():
    h = small_house()
    h.add_appliance(Appliance("LED", "Bedroom", 15))
    assert h.get_appliance("Bedroom", "LED").room == "Bedroom"
    assert h.get_appliance("Kitchen", "LED").room == "Kitchen"


def test_remove_room_returns_contents():
    h = small_house()
    index, appliances = h.remove_room("Kitchen")
    assert index == 0
    assert [a["name"] for a in appliances] == ["Fridge", "LED"]
    assert h.total_watts() == 80
    with pytest.raises(ValueError):
        h.remove_room("Kitchen")


def test_remove_and_replace_appliance():
    h = small_house()
    index, old = h.remove_appliance("Kitchen", "Fridge")
    assert index == 0 and old.watts == 150
    h.add_appliance(old, index)
    new = Appliance("Big Fridge", "Kitchen", 300, 1)
    returned = h.replace_appliance("Kitchen", "Fridge", new)
    assert returned.name == "Fridge"
    assert [a.name for a in h.all_appliances()][:2] == ["Big Fridge", "LED"]
    assert h.room_watts("Kitchen") == 315


def test_replace_with_duplicate_name_keeps_old():
    h = small_house()
    with pytest.raises(ValueError):
        h.replace_appliance("Kitchen", "Fridge", Appliance("LED", "Kitchen", 5))
    assert h.get_appliance("Kitchen", "Fridge") is not None


def test_rename_room_updates_appliances():
    h = small_house()
    h.rename_room("Kitchen", "Cooking")
    assert h.get_appliance("Cooking", "Fridge").room == "Cooking"
    with pytest.raises(ValueError):
        h.rename_room("Cooking", "Bedroom")


def test_house_dict_round_trip_and_tree_lines():
    h = small_house()
    h2 = House.from_dict(h.to_dict())
    assert h2.total_watts() == 245
    assert h2.room_names() == ["Kitchen", "Bedroom"]
    lines = h2.tree_lines()
    assert "245 W" in lines[0]
    assert any("Fridge" in line for line in lines)


# ---------- Solar ----------

def test_solar_curve():
    assert solar_w(12, 1500, "sunny") == 1500
    assert solar_w(12, 1500, "cloudy") == 600
    assert solar_w(2, 1500) == 0
    assert solar_w(9, 1000) == 650
    curve = solar_curve(1000)
    assert len(curve) == 24 and max(curve) == 1000 and curve[0] == 0


# ---------- Storage ----------

def test_sample_house_matches_build_md():
    house, settings = load_sample()
    assert house.room_names() == ["Bedroom", "Lounge", "Kitchen", "Master Bedroom", "Utility"]
    assert house.appliance_count() == 14
    assert house.get_appliance("Kitchen", "Fridge").watts == 150
    assert house.get_appliance("Master Bedroom", "Inverter AC").watts == 1200
    assert settings.battery_wh == 2400
    assert settings.inverter_max_w == 2000
    assert settings.solar_panel_w == 1500
    assert settings.cuts == [(8, 10), (14, 16), (20, 22)]


def test_save_and_load_round_trip(tmp_path):
    house, settings = load_sample()
    path = str(tmp_path / "state.json")
    save_state(house, settings, path)
    house2, settings2 = load_state(path)
    assert house2.to_dict() == house.to_dict()
    assert settings2.to_dict() == settings.to_dict()


def test_load_or_sample_falls_back(tmp_path):
    bad = tmp_path / "broken.json"
    bad.write_text("{not json", encoding="utf-8")
    house, _ = load_or_sample(str(bad))
    assert house.appliance_count() == 14
