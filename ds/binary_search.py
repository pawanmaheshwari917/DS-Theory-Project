"""Iterative binary search and next_greater with a step counter (next power cut, find a day).

Both functions return TWO things: (answer_index, checked)
    answer_index -> the index found, or -1
    checked      -> a Python list of every middle index we looked at, in order.
                    The Under-the-Hood page shows it: "checked 3 -> 1 -> 2,
                    found in 3 steps". len(checked) = number of steps.
"""


def binary_search(arr, target):
    """Find `target` in a SORTED array. Return (index, checked) or (-1, checked).

    Real-life example: finding a word in a dictionary. Open the middle; if your
    word comes earlier, throw away the right half; otherwise the left half.
    Each step throws away HALF of what is left.

    In PowerPlan: find a day in the history by its date ("YYYY-MM-DD" strings
    sort correctly).

    Big-O: O(log n) time — 1000 items need at most ~10 checks.
    Precondition: arr must be sorted ascending.
    """
    low = 0
    high = len(arr) - 1
    checked = []
    while low <= high:
        mid = (low + high) // 2
        checked.append(mid)
        if arr[mid] == target:
            return mid, checked
        if arr[mid] < target:
            low = mid + 1        # answer can only be on the right
        else:
            high = mid - 1       # answer can only be on the left
    return -1, checked


def next_greater(arr, target):
    """Return (index, checked) of the FIRST element STRICTLY greater than target.

    If no element is greater, index is -1.

    In PowerPlan: cut start hours [8, 14, 20]. It is 10:00 now ->
    next_greater([8, 14, 20], 10) -> index 1 (the 14:00 cut).
    At 21:00 the answer is -1: the next cut is tomorrow's first cut.

    Big-O: O(log n).
    """
    low = 0
    high = len(arr) - 1
    answer = -1
    checked = []
    while low <= high:
        mid = (low + high) // 2
        checked.append(mid)
        if arr[mid] > target:
            answer = mid         # a candidate; maybe an earlier one exists
            high = mid - 1
        else:
            low = mid + 1
    return answer, checked
