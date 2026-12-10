"""24-hour circular schedule with load-shedding cuts and next-cut lookup.

The day is a CircularLinkedList of 24 HourSlot objects. Hour 23's `next`
is hour 0, so questions that cross midnight need no special code.
"""

from ds.circular_linked_list import CircularLinkedList
from ds.binary_search import next_greater


class HourSlot:
    """One node's data = one hour of the day."""

    def __init__(self, hour, grid_on=True):
        self.hour = hour
        self.grid_on = grid_on
        # Filled in by the planner:
        self.solar_w = 0
        self.source = "grid"
        self.appliances_on = []

    def __repr__(self):
        return "HourSlot(%02d:00, %s)" % (self.hour, "grid" if self.grid_on else "CUT")


def hour_in_range(hour, start, end):
    """True if hour is inside [start, end), handling ranges that wrap midnight."""
    if start <= end:
        return start <= hour < end
    return hour >= start or hour < end


class Schedule:
    """24-node ring of HourSlots, built from a list of cut ranges.

    Big-O:
        build            O(24 * c)  (c = number of cut ranges)
        is_cut / toggle  O(h)       — walk to the hour's node (h <= 23)
        cut_starts       O(24)      — one trip round the ring; already sorted
        next_cut         O(24 + log k) — build the array, then binary search
        remaining_cut_hours O(24)   — walk forward until the grid returns
    """

    def __init__(self, cuts=None):
        self.ring = CircularLinkedList()
        if cuts is None:
            cuts = []
        for hour in range(24):
            grid_on = True
            for start, end in cuts:
                if hour_in_range(hour, start, end):
                    grid_on = False
            self.ring.append(HourSlot(hour, grid_on))

    def slot(self, hour):
        return self.ring.get(hour)

    def is_cut(self, hour):
        return not self.ring.get(hour).grid_on

    def toggle_cut(self, hour):
        """Flip one hour between grid and cut. Returns the new state (True = cut)."""
        slot = self.ring.get(hour)
        slot.grid_on = not slot.grid_on
        return not slot.grid_on

    def slots(self):
        """All 24 HourSlots in order (one trip round the ring)."""
        return self.ring.to_list()

    def cut_hours(self):
        """Array of hours that are cut, e.g. [8, 9, 14, 15, 20, 21]."""
        result = []
        for slot in self.slots():
            if not slot.grid_on:
                result.append(slot.hour)
        return result

    def cut_starts(self):
        """SORTED array of hours where a cut BEGINS (cut now, grid the hour before).

        Built by walking the ring 0..23, so it is sorted without any sorting.
        If all 24 hours are cut, returns [0].
        """
        starts = []
        node = self.ring.get_node(23)          # the hour before 00:00
        for _ in range(24):
            current = node.next
            if (not current.data.grid_on) and node.data.grid_on:
                starts.append(current.data.hour)
            node = current
        if len(starts) == 0 and len(self.cut_hours()) == 24:
            starts.append(0)
        return starts

    def cut_ranges(self):
        """Cut blocks as (start, end) pairs, e.g. [(8, 10), (14, 16), (20, 22)]."""
        ranges = []
        for start in self.cut_starts():
            length = self.remaining_cut_hours(start)
            ranges.append((start, (start + length) % 24 if length < 24 else 24))
        return ranges

    def next_cut(self, hour):
        """When does the NEXT cut start after `hour`? Uses binary search.

        Returns None if there are no cuts, otherwise a dict:
            start       hour the cut starts
            hours_away  how many hours from `hour` (1..24)
            checked     indexes binary search looked at (for Under the Hood)
            starts      the sorted array that was searched
            tomorrow    True if we wrapped to tomorrow's first cut
        """
        starts = self.cut_starts()
        if len(starts) == 0:
            return None
        index, checked = next_greater(starts, hour)
        tomorrow = False
        if index == -1:
            index = 0                  # no more cuts today -> first cut tomorrow
            tomorrow = True
        start = starts[index]
        hours_away = (start - hour) % 24
        if hours_away == 0:
            hours_away = 24
        return {"start": start, "hours_away": hours_away, "checked": checked,
                "starts": starts, "tomorrow": tomorrow, "index": index}

    def remaining_cut_hours(self, hour):
        """How many cut hours in a row starting AT `hour` (0 if the grid is on).

        Walks forward through the ring, so 23 -> 0 -> 1 just works.
        """
        count = 0
        node = self.ring.get_node(hour)
        while count < 24 and not node.data.grid_on:   # count < 24 = loop safety
            count += 1
            node = node.next
        return count

    def ring_lines(self):
        """Text drawing of the 24-hour ring for the console demo."""
        cells = []
        for slot in self.slots():
            cells.append("%02d%s" % (slot.hour, "✖" if not slot.grid_on else "·"))
        return [
            " → ".join(cells[0:12]) + " ↘",
            " → ".join(cells[12:24]) + " ↩ (back to 00)",
            "· = grid on   ✖ = load-shedding",
        ]
