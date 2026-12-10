"""Tests for ds/priority_queue.py."""

import pytest

from ds.priority_queue import PriorityQueue, PQEntry


def test_new_pq_is_empty():
    pq = PriorityQueue()
    assert pq.is_empty()
    assert pq.size() == 0
    assert pq.to_list() == []


def test_dequeue_empty_raises():
    with pytest.raises(IndexError):
        PriorityQueue().dequeue()


def test_peek_empty_raises():
    with pytest.raises(IndexError):
        PriorityQueue().peek()


def test_entry_comes_before_rules():
    fridge = PQEntry("fridge", 1, 150)
    fan = PQEntry("fan", 2, 80)
    router = PQEntry("router", 1, 12)
    router_copy = PQEntry("router2", 1, 12)
    assert fridge.comes_before(fan)            # lower priority number wins
    assert not fan.comes_before(fridge)
    assert router.comes_before(fridge)         # same priority -> fewer watts wins
    assert not router.comes_before(router_copy)  # full tie -> not before


def test_served_by_priority():
    pq = PriorityQueue()
    pq.enqueue("AC", 5, 1200)
    pq.enqueue("Fridge", 1, 150)
    pq.enqueue("TV", 4, 100)
    pq.enqueue("Fan", 2, 80)
    assert pq.to_list() == ["Fridge", "Fan", "TV", "AC"]
    assert pq.dequeue() == "Fridge"
    assert pq.dequeue() == "Fan"
    assert pq.size() == 2


def test_tie_broken_by_lower_watts():
    pq = PriorityQueue()
    pq.enqueue("Fridge", 1, 150)
    pq.enqueue("Router", 1, 12)
    pq.enqueue("LED", 1, 15)
    assert pq.to_list() == ["Router", "LED", "Fridge"]


def test_full_tie_keeps_arrival_order():
    pq = PriorityQueue()
    pq.enqueue("Fan-Bedroom", 2, 80)
    pq.enqueue("Fan-Lounge", 2, 80)
    pq.enqueue("Fan-Master", 2, 80)
    assert pq.to_list() == ["Fan-Bedroom", "Fan-Lounge", "Fan-Master"]


def test_insert_at_head_middle_and_tail():
    pq = PriorityQueue()
    pq.enqueue("mid", 3)
    pq.enqueue("tail", 5)
    pq.enqueue("head", 1)
    pq.enqueue("mid2", 4)
    assert pq.to_list() == ["head", "mid", "mid2", "tail"]


def test_peek_does_not_remove():
    pq = PriorityQueue()
    pq.enqueue("x", 3)
    pq.enqueue("y", 1)
    assert pq.peek() == "y"
    assert pq.size() == 2


def test_dequeue_until_empty_then_reuse():
    pq = PriorityQueue()
    pq.enqueue("a", 2)
    pq.dequeue()
    assert pq.is_empty()
    pq.enqueue("b", 3)
    assert pq.peek() == "b"


def test_entries_show_priority_and_watts():
    pq = PriorityQueue()
    assert pq.entries() == []
    pq.enqueue("AC", 5, 1200)
    pq.enqueue("Fridge", 1, 150)
    assert pq.entries() == [("Fridge", 1, 150), ("AC", 5, 1200)]
