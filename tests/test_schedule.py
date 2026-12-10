"""Tests for core/schedule.py and core/settings.py."""

from core.schedule import Schedule, hour_in_range
from core.settings import Settings, validate_settings_input

CUTS = [(8, 10), (14, 16), (20, 22)]


def test_ring_has_24_hours_and_wraps():
    s = Schedule(CUTS)
    assert len(s.ring) == 24
    assert s.ring.get_node(23).next.data.hour == 0


def test_cut_hours_and_starts():
    s = Schedule(CUTS)
    assert s.cut_hours() == [8, 9, 14, 15, 20, 21]
    assert s.cut_starts() == [8, 14, 20]
    assert s.cut_ranges() == [(8, 10), (14, 16), (20, 22)]
    assert s.is_cut(9) and not s.is_cut(10)


def test_hour_in_range_wraps():
    assert hour_in_range(23, 22, 2)
    assert hour_in_range(1, 22, 2)
    assert not hour_in_range(2, 22, 2)


def test_next_cut_uses_binary_search():
    s = Schedule(CUTS)
    info = s.next_cut(10)
    assert info["start"] == 14 and info["hours_away"] == 4
    assert not info["tomorrow"]
    assert len(info["checked"]) >= 1
    assert s.next_cut(14)["start"] == 20          # strictly after


def test_next_cut_wraps_to_tomorrow():
    s = Schedule(CUTS)
    info = s.next_cut(22)
    assert info["start"] == 8
    assert info["hours_away"] == 10
    assert info["tomorrow"]


def test_next_cut_none_without_cuts():
    assert Schedule([]).next_cut(5) is None


def test_remaining_cut_hours():
    s = Schedule(CUTS)
    assert s.remaining_cut_hours(8) == 2
    assert s.remaining_cut_hours(9) == 1
    assert s.remaining_cut_hours(10) == 0


def test_cut_across_midnight():
    s = Schedule([(23, 2)])
    assert s.cut_hours() == [0, 1, 23]
    assert s.cut_starts() == [23]
    assert s.remaining_cut_hours(23) == 3          # 23 -> 0 -> 1
    assert s.cut_ranges() == [(23, 2)]


def test_all_day_cut_is_loop_safe():
    s = Schedule([(0, 24)])
    assert s.remaining_cut_hours(5) == 24
    assert s.cut_starts() == [0]
    assert s.cut_ranges() == [(0, 24)]


def test_toggle_cut():
    s = Schedule(CUTS)
    assert s.toggle_cut(12) is True
    assert s.is_cut(12)
    assert s.toggle_cut(12) is False
    s.toggle_cut(10)                               # joins 8-10 into 8-11
    assert s.cut_ranges() == [(8, 11), (14, 16), (20, 22)]


def test_settings_round_trip_and_load_from():
    a = Settings(cuts=CUTS, unit_price_pkr=55)
    b = Settings.from_dict(a.to_dict())
    assert b.to_dict() == a.to_dict()
    c = Settings()
    c.load_from(a.to_dict())
    assert c.cuts == CUTS and c.unit_price_pkr == 55


def test_validate_settings_input():
    good = {"battery_wh": "2400", "battery_start_percent": "80", "inverter_max_w": "2000",
            "solar_panel_w": "1500", "grid_charge_rate_w": "300", "unit_price_pkr": "60",
            "weather": "sunny"}
    clean, errors = validate_settings_input(good)
    assert errors == [] and clean["battery_wh"] == 2400
    bad = dict(good, battery_wh="lots", battery_start_percent="150", weather="snow")
    _, errors = validate_settings_input(bad)
    assert len(errors) == 3
