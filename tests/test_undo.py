"""Tests for core/undo.py."""

from core.appliance import Appliance
from core.house import House
from core.settings import Settings
from core.undo import UndoManager


def setup():
    h = House()
    h.add_room("Kitchen")
    h.add_appliance(Appliance("Fridge", "Kitchen", 150, 1))
    return h, Settings(cuts=[(8, 10)]), UndoManager()


def test_empty_undo():
    h, s, u = setup()
    assert not u.can_undo()
    assert u.undo(h, s) is None
    assert u.last_label() is None


def test_undo_add_room_and_appliance_in_lifo_order():
    h, s, u = setup()
    h.add_room("Garage")
    u.record("add_room", {"room": "Garage"}, "Added room Garage")
    h.add_appliance(Appliance("Lamp", "Garage", 20))
    u.record("add_appliance", {"room": "Garage", "name": "Lamp"}, "Added Lamp")
    assert u.labels() == ["Added Lamp", "Added room Garage"]
    assert u.undo(h, s) == "Added Lamp"
    assert h.get_appliance("Garage", "Lamp") is None
    assert u.undo(h, s) == "Added room Garage"
    assert h.get_room("Garage") is None


def test_undo_remove_room_restores_everything_in_place():
    h, s, u = setup()
    h.add_room("Bedroom")
    before = h.to_dict()
    index, appliances = h.remove_room("Kitchen")
    u.record("remove_room", {"room": "Kitchen", "index": index, "appliances": appliances}, "Removed Kitchen")
    u.undo(h, s)
    assert h.to_dict() == before


def test_undo_remove_and_edit_appliance():
    h, s, u = setup()
    h.add_appliance(Appliance("LED", "Kitchen", 15))
    before = h.to_dict()
    index, old = h.remove_appliance("Kitchen", "Fridge")
    u.record("remove_appliance", {"index": index, "appliance": old.to_dict()}, "Removed Fridge")
    u.undo(h, s)
    assert h.to_dict() == before

    old = h.replace_appliance("Kitchen", "Fridge", Appliance("Freezer", "Kitchen", 200, 1))
    u.record("edit_appliance", {"room": "Kitchen", "new_name": "Freezer", "old": old.to_dict()}, "Edited Fridge")
    u.undo(h, s)
    assert h.to_dict() == before


def test_undo_rename_room():
    h, s, u = setup()
    h.rename_room("Kitchen", "Cook")
    u.record("rename_room", {"old": "Kitchen", "new": "Cook"}, "Renamed")
    u.undo(h, s)
    assert h.room_names() == ["Kitchen"]


def test_undo_settings_change():
    h, s, u = setup()
    old = s.to_dict()
    s.cuts = [(1, 3)]
    s.unit_price_pkr = 99
    u.record("settings", {"old": old}, "Changed schedule")
    u.undo(h, s)
    assert s.cuts == [(8, 10)]
    assert s.unit_price_pkr == 60


def test_limit_drops_oldest():
    h, s, u = setup()
    u = UndoManager(limit=3)
    for i in range(5):
        u.record("settings", {"old": s.to_dict()}, "change %d" % i)
    assert u.size() == 3
    assert u.labels() == ["change 4", "change 3", "change 2"]
