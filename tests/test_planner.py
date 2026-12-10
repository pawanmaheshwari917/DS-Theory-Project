"""Tests for core/planner.py, core/bill.py and core/history.py."""

import datetime

import pytest

from core.appliance import Appliance
from core.bill import daily_bill, monthly_bill, format_pkr
from core.history import History, generate_sample_history, summarise_day, SAMPLE_DAYS
from core.house import House
from core.planner import make_plans, run_plan, pretty_hour
from core.settings import Settings
from core.storage import load_sample


def sample():
    return load_sample()


def all_scenarios():
    """The sample settings plus every SAMPLE_DAYS variant (sunny/cloudy, many cut patterns)."""
    house, base = sample()
    scenarios = [(house, base)]
    for weather, cuts in SAMPLE_DAYS:
        s = base.copy()
        s.weather = weather
        s.cuts = cuts
        scenarios.append((house, s))
    for start in [0, 30, 100]:
        s = base.copy()
        s.battery_start_percent = start
        scenarios.append((house, s))
    return scenarios


# ---------- basic shape ----------

def test_plan_has_24_hours_in_order():
    house, settings = sample()
    plan = run_plan(house, settings, smart=True)
    assert [h["hour"] for h in plan["hours"]] == list(range(24))
    assert len(plan["battery_percent"]) == 24
    assert len(plan["sources"]) == 24


def test_grid_hours_marked_grid_and_cuts_not():
    house, settings = sample()
    plan = run_plan(house, settings, smart=True)
    for h in plan["hours"]:
        if h["hour"] in (8, 9, 14, 15, 20, 21):
            assert h["source"] in ("solar", "battery", "off")
        else:
            assert h["source"] == "grid"


# ---------- the four required properties ----------

def test_essentials_are_served_first():
    """In every smart cut hour the priority queue hands out appliances in priority order,
    and no lower-priority appliance is ON while an essential is paused."""
    for house, settings in all_scenarios():
        plan = run_plan(house, settings, smart=True)
        for h in plan["hours"]:
            decisions = h.get("decisions", [])
            priorities = [d["priority"] for d in decisions]
            assert priorities == sorted(priorities)
            paused_essential = any(d["priority"] == 1 and d["decision"] == "paused" for d in decisions)
            if paused_essential:
                assert not any(d["priority"] > 1 and d["decision"] == "on" for d in decisions)


def test_battery_never_below_zero():
    for house, settings in all_scenarios():
        for smart in (True, False):
            plan = run_plan(house, settings, smart=smart)
            for h in plan["hours"]:
                assert h["battery_wh_end"] >= 0
                assert 0 <= h["battery_percent_end"] <= 100


def test_smart_at_least_as_good_as_normal_for_essentials():
    for house, settings in all_scenarios():
        result = make_plans(house, settings)
        assert result["smart"]["essential_served"] >= result["normal"]["essential_served"] - 1e-9


def test_startup_queue_order_is_priority_then_watts():
    house, settings = sample()
    plan = run_plan(house, settings, smart=True)
    assert len(plan["startups"]) == 3                  # grid returns at 10, 16 and 22
    for startup in plan["startups"]:
        keys = [(a["priority"], a["watts"]) for a in startup["order"]]
        assert keys == sorted(keys)
        seconds = [a["after_seconds"] for a in startup["order"]]
        assert seconds == sorted(seconds) and seconds[0] == 0
    first = plan["startups"][0]["order"]
    assert first[0]["name"] == "Wi-Fi Router"          # 12 W essential goes first


# ---------- demo story ----------

def test_sample_day_smart_beats_normal():
    house, settings = sample()
    result = make_plans(house, settings)
    assert result["normal"]["battery_death_time"] == "21:36"
    assert result["smart"]["battery_death_time"] is None
    assert result["smart"]["essential_served"] == result["smart"]["essential_wanted"]
    assert result["compare"]["essential_gain_hours"] > 1
    assert "longer" in result["compare"]["headlines"][0]


def test_smart_pauses_water_pump_in_evening_cut():
    house, settings = sample()
    smart = run_plan(house, settings, smart=True)
    status = smart["hours"][20]["statuses"]["Utility/Water Pump"]
    assert status["state"] == "paused"
    assert "save battery" in status["reason"]


def test_normal_plan_records_partial_hour_and_turns_off():
    house, settings = sample()
    normal = run_plan(house, settings, smart=False)
    fridge = normal["hours"][21]["statuses"]["Kitchen/Fridge"]
    assert fridge["minutes"] == 36
    assert any("Battery died" in e["text"] for e in normal["events"])


def test_events_are_in_time_order():
    house, settings = sample()
    for smart in (True, False):
        events = run_plan(house, settings, smart=smart)["events"]
        times = [(e["hour"], e["minute"]) for e in events]
        assert times == sorted(times)


def test_inverter_limit_respected_in_cuts():
    house, settings = sample()
    settings.inverter_max_w = 500
    for smart in (True, False):
        plan = run_plan(house, settings, smart=smart)
        for h in plan["hours"]:
            if not h["grid_on"]:
                assert h["load_w"] <= 500


def test_no_cuts_means_all_grid():
    house, settings = sample()
    settings.cuts = []
    result = make_plans(house, settings)
    assert set(result["smart"]["sources"]) == {"grid"}
    assert result["smart"]["essential_served"] == result["normal"]["essential_served"]


def test_empty_house_does_not_crash():
    result = make_plans(House(), Settings(cuts=[(8, 10)]))
    assert result["smart"]["essential_wanted"] == 0
    assert result["smart"]["sources"][8] == "off"


def test_grid_kwh_and_bill():
    house = House()
    house.add_room("Room")
    house.add_appliance(Appliance("Heater", "Room", 1000, 1, [(0, 24)]))
    settings = Settings(battery_wh=1000, battery_start_percent=100, solar_panel_w=0,
                        grid_charge_rate_w=0, unit_price_pkr=50, cuts=[])
    plan = run_plan(house, settings)
    assert plan["grid_kwh"] == 24.0
    assert plan["bill_pkr"] == 1200.0
    assert plan["monthly_bill_pkr"] == 36000.0


# ---------- bill & helpers ----------

def test_bill_helpers():
    assert daily_bill(10, 60) == 600
    assert monthly_bill(10, 60) == 18000
    assert format_pkr(1234.5) == "Rs 1,234" or format_pkr(1234.5) == "Rs 1,235"
    assert pretty_hour(14, 40) == "2:40 PM"
    assert pretty_hour(0, 5) == "12:05 AM"


# ---------- history ----------

def test_sample_history_has_7_days_in_order():
    house, settings = sample()
    h = generate_sample_history(house, settings, datetime.date(2026, 12, 10))
    assert len(h) == 7
    assert h.dates()[0] == "2026-12-04" and h.dates()[-1] == "2026-12-10"
    assert h.current()["date"] == "2026-12-10"
    assert h.position() == 7


def test_history_previous_next():
    house, settings = sample()
    h = generate_sample_history(house, settings, datetime.date(2026, 12, 10))
    assert not h.has_next()
    assert h.go_previous()
    assert h.current()["date"] == "2026-12-09"
    assert h.go_next()
    assert not h.go_next()


def test_history_binary_search_by_date():
    house, settings = sample()
    h = generate_sample_history(house, settings, datetime.date(2026, 12, 10))
    found, checked, dates = h.find_by_date("2026-12-05")
    assert found and h.current()["date"] == "2026-12-05"
    assert 1 <= len(checked) <= 3
    found, _, _ = h.find_by_date("2025-01-01")
    assert not found
    assert h.current()["date"] == "2026-12-05"     # cursor unchanged on a miss


def test_history_add_older_day_and_replace():
    h = History()
    for d in ["2026-12-03", "2026-12-05"]:
        h.add_day({"date": d, "v": 1})
    h.add_day({"date": "2026-12-04", "v": 1})
    h.add_day({"date": "2026-12-01", "v": 1})
    assert h.dates() == ["2026-12-01", "2026-12-03", "2026-12-04", "2026-12-05"]
    assert [d["date"] for d in h.to_list()] == h.dates()
    h.add_day({"date": "2026-12-04", "v": 2})
    assert len(h) == 4
    h.go_to("2026-12-04")
    assert h.current()["v"] == 2


def test_history_save_and_load(tmp_path):
    house, settings = sample()
    h = generate_sample_history(house, settings, datetime.date(2026, 12, 10))
    path = str(tmp_path / "history.json")
    h.save(path)
    loaded = History.load(path)
    assert loaded.dates() == h.dates()
    assert loaded.current()["date"] == "2026-12-10"


def test_history_load_missing_file(tmp_path):
    assert len(History.load(str(tmp_path / "missing.json"))) == 0


def test_summarise_day_fields():
    house, settings = sample()
    s = summarise_day("2026-12-10", settings, make_plans(house, settings))
    assert s["cut_hours"] == 6
    assert s["normal"]["battery_death"] == "9:36 PM"
    assert s["smart"]["battery_death"] is None
