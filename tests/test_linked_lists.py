"""Tests for ds/node.py and the singly, doubly and circular linked lists."""

import pytest

from ds.node import Node, DNode, TreeNode
from ds.singly_linked_list import SinglyLinkedList
from ds.doubly_linked_list import DoublyLinkedList
from ds.circular_linked_list import CircularLinkedList


# ---------------- Node classes ----------------

def test_node_starts_unlinked():
    n = Node(5)
    assert n.data == 5
    assert n.next is None


def test_dnode_starts_unlinked():
    d = DNode("x")
    assert d.data == "x"
    assert d.prev is None
    assert d.next is None


def test_treenode_defaults():
    t = TreeNode("Kitchen")
    assert t.name == "Kitchen"
    assert t.data == {}
    assert t.children == []
    assert t.is_leaf()


def test_treenodes_do_not_share_data_dict():
    a = TreeNode("A")
    b = TreeNode("B")
    a.data["watts"] = 10
    assert b.data == {}


# ---------------- Singly linked list ----------------

def make_sll(items):
    lst = SinglyLinkedList()
    for x in items:
        lst.append(x)
    return lst


def test_sll_empty():
    lst = SinglyLinkedList()
    assert len(lst) == 0
    assert lst.to_list() == []
    assert lst.find(1) is None
    assert lst.remove(1) is False
    assert list(lst) == []


def test_sll_append_and_prepend():
    lst = SinglyLinkedList()
    lst.append(2)
    lst.append(3)
    lst.prepend(1)
    assert lst.to_list() == [1, 2, 3]
    assert len(lst) == 3


def test_sll_prepend_on_empty_sets_tail():
    lst = SinglyLinkedList()
    lst.prepend("a")
    lst.append("b")
    assert lst.to_list() == ["a", "b"]


def test_sll_insert_after():
    lst = make_sll([1, 3])
    assert lst.insert_after(1, 2) is True
    assert lst.to_list() == [1, 2, 3]
    assert lst.insert_after(99, 5) is False
    assert len(lst) == 3


def test_sll_insert_after_tail_updates_tail():
    lst = make_sll([1, 2])
    lst.insert_after(2, 3)
    lst.append(4)
    assert lst.to_list() == [1, 2, 3, 4]


def test_sll_remove_head_middle_tail():
    lst = make_sll([1, 2, 3, 4])
    assert lst.remove(1) is True      # head
    assert lst.remove(3) is True      # middle
    assert lst.remove(4) is True      # tail
    assert lst.to_list() == [2]
    lst.append(5)                     # tail must be correct after removing old tail
    assert lst.to_list() == [2, 5]
    assert lst.remove(42) is False


def test_sll_remove_only_item_then_append():
    lst = make_sll(["x"])
    lst.remove("x")
    assert len(lst) == 0
    lst.append("y")
    assert lst.to_list() == ["y"]


def test_sll_remove_first_occurrence_only():
    lst = make_sll([1, 2, 1])
    lst.remove(1)
    assert lst.to_list() == [2, 1]


def test_sll_find_returns_node():
    lst = make_sll(["a", "b"])
    node = lst.find("b")
    assert node is not None and node.data == "b"


def test_sll_iter():
    lst = make_sll([1, 2, 3])
    assert [x * 10 for x in lst] == [10, 20, 30]


# ---------------- Doubly linked list ----------------

def make_dll(items):
    lst = DoublyLinkedList()
    for x in items:
        lst.append(x)
    return lst


def test_dll_empty():
    lst = DoublyLinkedList()
    assert len(lst) == 0
    assert lst.to_list() == []
    assert lst.to_list_reverse() == []
    assert lst.get_current() is None
    assert lst.move_next() is False
    assert lst.move_prev() is False
    assert lst.remove(1) is False
    assert lst.find(1) is None


def test_dll_append_prepend_both_directions():
    lst = DoublyLinkedList()
    lst.append(2)
    lst.append(3)
    lst.prepend(1)
    assert lst.to_list() == [1, 2, 3]
    assert lst.to_list_reverse() == [3, 2, 1]
    assert list(lst) == [1, 2, 3]
    assert len(lst) == 3


def test_dll_append_returns_node():
    lst = DoublyLinkedList()
    node = lst.append("day1")
    assert node.data == "day1"


def test_dll_insert_after():
    lst = make_dll([1, 3])
    assert lst.insert_after(1, 2) is True
    assert lst.to_list() == [1, 2, 3]
    assert lst.to_list_reverse() == [3, 2, 1]
    assert lst.insert_after(3, 4) is True       # after tail
    assert lst.to_list_reverse() == [4, 3, 2, 1]
    assert lst.insert_after(99, 0) is False


def test_dll_remove():
    lst = make_dll([1, 2, 3, 4])
    assert lst.remove(1) is True
    assert lst.remove(4) is True
    assert lst.to_list() == [2, 3]
    assert lst.to_list_reverse() == [3, 2]
    assert lst.remove(99) is False


def test_dll_remove_node_o1():
    lst = DoublyLinkedList()
    lst.append("a")
    middle = lst.append("b")
    lst.append("c")
    lst.remove_node(middle)
    assert lst.to_list() == ["a", "c"]
    assert lst.to_list_reverse() == ["c", "a"]
    assert len(lst) == 2


def test_dll_remove_only_node():
    lst = DoublyLinkedList()
    only = lst.append("x")
    lst.remove_node(only)
    assert len(lst) == 0
    assert lst.to_list() == []
    assert lst.get_current() is None


def test_dll_cursor_navigation():
    lst = make_dll(["Mon", "Tue", "Wed"])
    assert lst.get_current() == "Mon"           # cursor starts at the head
    assert lst.move_prev() is False             # nothing before Monday
    assert lst.move_next() is True
    assert lst.get_current() == "Tue"
    assert lst.move_next() is True
    assert lst.get_current() == "Wed"
    assert lst.move_next() is False             # nothing after Wednesday
    assert lst.get_current() == "Wed"
    assert lst.move_prev() is True
    assert lst.get_current() == "Tue"


def test_dll_prepend_on_empty_sets_cursor():
    lst = DoublyLinkedList()
    lst.prepend("only")
    assert lst.get_current() == "only"


def test_dll_removing_current_moves_cursor():
    lst = make_dll(["Mon", "Tue", "Wed"])
    lst.move_next()                             # on Tue
    lst.remove("Tue")
    assert lst.get_current() == "Wed"           # moves to next
    lst.remove("Wed")
    assert lst.get_current() == "Mon"           # no next -> moves to prev


def test_dll_set_current():
    lst = make_dll([1, 2, 3])
    node = lst.find(3)
    lst.set_current(node)
    assert lst.get_current() == 3
    assert lst.move_prev() is True
    assert lst.get_current() == 2


# ---------------- Circular linked list ----------------

def make_ring(n):
    ring = CircularLinkedList()
    for i in range(n):
        ring.append(i)
    return ring


def test_cll_empty():
    ring = CircularLinkedList()
    assert ring.is_empty()
    assert len(ring) == 0
    assert ring.to_list() == []
    assert ring.walk(0, 5) == []
    with pytest.raises(IndexError):
        ring.get(0)
    with pytest.raises(IndexError):
        ring.get_node(0)


def test_cll_single_node_points_to_itself():
    ring = CircularLinkedList()
    ring.append("only")
    node = ring.get_node(0)
    assert node.next is node
    assert ring.walk(0, 3) == ["only", "only", "only"]


def test_cll_append_and_to_list():
    ring = make_ring(24)
    assert len(ring) == 24
    assert not ring.is_empty()
    assert ring.to_list() == list(range(24))      # exactly 24, no infinite loop


def test_cll_last_links_to_first():
    ring = make_ring(24)
    assert ring.get_node(23).next is ring.get_node(0)


def test_cll_get_wraps():
    ring = make_ring(24)
    assert ring.get(0) == 0
    assert ring.get(23) == 23
    assert ring.get(24) == 0
    assert ring.get(25) == 1
    assert ring.get(-1) == 23


def test_cll_walk_wraps_around_midnight():
    ring = make_ring(24)
    assert ring.walk(22, 4) == [22, 23, 0, 1]
    assert ring.walk(5, 0) == []
    assert len(ring.walk(0, 50)) == 50
