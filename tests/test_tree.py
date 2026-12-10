"""Tests for ds/tree.py."""

from ds.tree import Tree


def build_house():
    """House -> Bedroom(Fan 80, LED 15), Kitchen(Fridge 150, LED 15)."""
    t = Tree("House")
    bed = t.add_child(t.root, "Bedroom")
    kit = t.add_child(t.root, "Kitchen")
    t.add_child(bed, "Fan", {"watts": 80})
    t.add_child(bed, "LED", {"watts": 15})
    t.add_child(kit, "Fridge", {"watts": 150})
    t.add_child(kit, "LED", {"watts": 15})
    return t, bed, kit


def test_new_tree_has_root_only():
    t = Tree("House")
    assert t.root.name == "House"
    assert t.root.children == []
    assert t.count() == 1
    assert t.total("watts") == 0
    assert [n.name for n in t.traverse()] == ["House"]


def test_root_data():
    t = Tree("House", {"city": "Lahore"})
    assert t.root.data == {"city": "Lahore"}


def test_add_child_returns_node():
    t = Tree("House")
    room = t.add_child(t.root, "Lounge")
    assert room.name == "Lounge"
    assert room.data == {}
    assert t.root.children[0] is room


def test_find():
    t, bed, kit = build_house()
    assert t.find("Kitchen") is kit
    assert t.find("Fridge").data["watts"] == 150
    assert t.find("Nope") is None


def test_find_returns_first_in_preorder():
    t, bed, kit = build_house()
    assert t.find("LED") is bed.children[1]        # Bedroom's LED comes first
    assert t.find("LED", kit) is kit.children[1]   # search inside Kitchen only


def test_traverse_preorder():
    t, _, _ = build_house()
    names = [n.name for n in t.traverse()]
    assert names == ["House", "Bedroom", "Fan", "LED", "Kitchen", "Fridge", "LED"]


def test_traverse_subtree():
    t, _, kit = build_house()
    assert [n.name for n in t.traverse(kit)] == ["Kitchen", "Fridge", "LED"]


def test_total_recursive():
    t, bed, kit = build_house()
    assert t.total("watts") == 260
    assert t.total("watts", bed) == 95
    assert t.total("watts", kit) == 165
    assert t.total("missing_attr") == 0


def test_count():
    t, bed, _ = build_house()
    assert t.count() == 7
    assert t.count(bed) == 3


def test_remove_child():
    t, bed, kit = build_house()
    removed = t.remove_child(kit, "Fridge")
    assert removed.name == "Fridge"
    assert t.total("watts") == 110
    assert t.remove_child(kit, "Fridge") is None   # already gone


def test_remove_whole_room():
    t, bed, _ = build_house()
    removed = t.remove_child(t.root, "Bedroom")
    assert removed is bed
    assert len(removed.children) == 2              # subtree comes with it
    assert t.find("Fan") is None
    assert t.count() == 4


def test_remove_from_leaf_returns_none():
    t, _, _ = build_house()
    fan = t.find("Fan")
    assert fan.is_leaf()
    assert t.remove_child(fan, "anything") is None


def test_index_of_child():
    t, bed, kit = build_house()
    assert t.index_of_child(t.root, "Kitchen") == 1
    assert t.index_of_child(t.root, "Garage") == -1


def test_insert_child_restores_position():
    t, bed, kit = build_house()
    removed = t.remove_child(t.root, "Bedroom")
    t.insert_child(t.root, removed, 0)
    assert [c.name for c in t.root.children] == ["Bedroom", "Kitchen"]
    assert t.total("watts") == 260


def test_insert_child_bad_index_appends():
    t, bed, kit = build_house()
    fan = t.remove_child(bed, "Fan")
    t.insert_child(bed, fan, 99)
    assert [c.name for c in bed.children] == ["LED", "Fan"]
