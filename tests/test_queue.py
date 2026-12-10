"""Tests for ds/queue.py."""

import pytest

from ds.queue import Queue


def test_new_queue_is_empty():
    q = Queue()
    assert q.is_empty()
    assert q.size() == 0
    assert q.to_list() == []


def test_enqueue_adds_at_back():
    q = Queue()
    q.enqueue("fridge")
    q.enqueue("fan")
    q.enqueue("tv")
    assert q.size() == 3
    assert q.to_list() == ["fridge", "fan", "tv"]


def test_dequeue_is_first_in_first_out():
    q = Queue()
    for x in [1, 2, 3]:
        q.enqueue(x)
    assert q.dequeue() == 1
    assert q.dequeue() == 2
    assert q.dequeue() == 3
    assert q.is_empty()


def test_front_does_not_remove():
    q = Queue()
    q.enqueue("a")
    q.enqueue("b")
    assert q.front() == "a"
    assert q.size() == 2


def test_dequeue_empty_raises():
    with pytest.raises(IndexError):
        Queue().dequeue()


def test_front_empty_raises():
    with pytest.raises(IndexError):
        Queue().front()


def test_tail_reset_after_emptying():
    """The classic bug: forgetting to clear the tail when the queue empties."""
    q = Queue()
    q.enqueue(1)
    q.dequeue()
    q.enqueue(2)
    q.enqueue(3)
    assert q.to_list() == [2, 3]
    assert q.front() == 2


def test_mixed_operations():
    q = Queue()
    q.enqueue(1)
    q.enqueue(2)
    q.dequeue()
    q.enqueue(3)
    assert q.to_list() == [2, 3]
    assert q.size() == 2
