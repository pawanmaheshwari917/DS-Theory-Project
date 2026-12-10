"""Tests for ds/binary_search.py."""

from ds.binary_search import binary_search, next_greater


# ---------------- binary_search ----------------

def test_bs_empty_array():
    assert binary_search([], 5) == (-1, [])


def test_bs_single_element():
    assert binary_search([7], 7) == (0, [0])
    assert binary_search([7], 3) == (-1, [0])


def test_bs_finds_every_element():
    arr = [2, 5, 8, 12, 16, 23, 38]
    for i, value in enumerate(arr):
        index, checked = binary_search(arr, value)
        assert index == i
        assert len(checked) <= 3          # log2(7) rounded up = 3


def test_bs_step_trace():
    arr = [1, 3, 5, 7, 9, 11, 13]
    index, checked = binary_search(arr, 5)
    assert index == 2
    assert checked == [3, 1, 2]           # middle, then left half, then found


def test_bs_not_found():
    arr = [1, 3, 5, 7]
    assert binary_search(arr, 4)[0] == -1
    assert binary_search(arr, 0)[0] == -1
    assert binary_search(arr, 100)[0] == -1


def test_bs_dates_as_strings():
    days = ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"]
    assert binary_search(days, "2026-12-03")[0] == 2
    assert binary_search(days, "2026-11-30")[0] == -1


def test_bs_is_logarithmic():
    arr = list(range(1024))
    _, checked = binary_search(arr, 1023)
    assert len(checked) <= 11


# ---------------- next_greater ----------------

def test_ng_empty():
    assert next_greater([], 3) == (-1, [])


def test_ng_cut_times():
    cuts = [8, 14, 20]
    assert next_greater(cuts, 0)[0] == 0      # before first cut -> 08:00
    assert next_greater(cuts, 10)[0] == 1     # 10:00 -> 14:00
    assert next_greater(cuts, 14)[0] == 2     # STRICTLY greater: at 14 -> 20
    assert next_greater(cuts, 20)[0] == -1    # after last -> none today
    assert next_greater(cuts, 23)[0] == -1


def test_ng_records_steps():
    index, checked = next_greater([8, 14, 20], 10)
    assert index == 1
    assert checked == [1, 0]
    assert len(checked) >= 1
