"""Tests for ds/stack.py."""

import pytest

from ds.stack import Stack


def test_new_stack_is_empty():
    s = Stack()
    assert s.is_empty()
    assert s.size() == 0
    assert s.to_list() == []


def test_push_adds_on_top():
    s = Stack()
    s.push(1)
    s.push(2)
    s.push(3)
    assert s.size() == 3
    assert not s.is_empty()
    assert s.to_list() == [3, 2, 1]


def test_pop_is_last_in_first_out():
    s = Stack()
    for x in ["a", "b", "c"]:
        s.push(x)
    assert s.pop() == "c"
    assert s.pop() == "b"
    assert s.size() == 1
    assert s.pop() == "a"
    assert s.is_empty()


def test_peek_does_not_remove():
    s = Stack()
    s.push(10)
    s.push(20)
    assert s.peek() == 20
    assert s.size() == 2


def test_pop_empty_raises():
    with pytest.raises(IndexError):
        Stack().pop()


def test_peek_empty_raises():
    with pytest.raises(IndexError):
        Stack().peek()


def test_reuse_after_emptying():
    s = Stack()
    s.push(1)
    s.pop()
    s.push(2)
    assert s.peek() == 2
    assert s.to_list() == [2]


def test_can_store_none_and_dicts():
    s = Stack()
    s.push(None)
    s.push({"action": "add", "name": "Fan"})
    assert s.pop() == {"action": "add", "name": "Fan"}
    assert s.pop() is None
