"""Day-by-day history stored in our doubly linked list, searchable by date.

Each node holds one DaySummary dict. Days are kept in date order, so:
  * ◀ Previous / Next ▶   = move the DLL cursor (O(1))
  * "Go to 2026-12-07"     = binary search on the sorted array of dates (O(log n)),
                             then jump straight to the node via a parallel array of
                             node references (O(1)).
"""

import datetime

from ds.doubly_linked_list import DoublyLinkedList
from ds.binary_search import binary_search
from core.planner import make_plans
from core.storage import HISTORY_PATH, load_json, save_json


def summarise_day(date_text, settings, plans):
    """Shrink a full make_plans() result into what the History page needs."""
    normal = plans["normal"]
    smart = plans["smart"]
    return {
        "date": date_text,
        "weather": settings.weather,
        "cuts": [[a, b] for a, b in settings.cuts],
        "cut_hours": _count_cut_hours(settings.cuts),
        "smart": {
            "essential_served": smart["essential_served"],
            "battery_death": smart["battery_death_pretty"],
            "min_battery_percent": smart["min_battery_percent"],
            "grid_kwh": smart["grid_kwh"],
            "bill_pkr": smart["bill_pkr"],
            "battery_percent": smart["battery_percent"],
            "sources": smart["sources"],
        },
        "normal": {
            "essential_served": normal["essential_served"],
            "battery_death": normal["battery_death_pretty"],
            "min_battery_percent": normal["min_battery_percent"],
            "grid_kwh": normal["grid_kwh"],
            "bill_pkr": normal["bill_pkr"],
            "battery_percent": normal["battery_percent"],
        },
        "essential_wanted": smart["essential_wanted"],
        "essential_gain_hours": plans["compare"]["essential_gain_hours"],
        "headline": plans["compare"]["headlines"][0],
    }


def _count_cut_hours(cuts):
    total = 0
    for start, end in cuts:
        if start < end:
            total += end - start
        else:
            total += 24 - start + end
    return total


class History:
    """Big-O: add_day O(1) when the date is newest (the normal case), O(n) otherwise;
    previous/next O(1); find_by_date O(log n)."""

    def __init__(self):
        self.days = DoublyLinkedList()
        self._dates = []        # sorted array of "YYYY-MM-DD" (for binary search)
        self._nodes = []        # parallel array: _nodes[i] is the DNode for _dates[i]

    def __len__(self):
        return len(self.days)

    def add_day(self, summary):
        """Add a day, keeping date order. Replaces an existing day with the same date."""
        date = summary["date"]
        index, _ = binary_search(self._dates, date)
        if index != -1:
            self._nodes[index].data = summary
            return
        if len(self._dates) == 0 or date > self._dates[-1]:
            node = self.days.append(summary)
            self._dates.append(date)
            self._nodes.append(node)
            return
        # Older date: find its place (rare), insert in the DLL and in both arrays.
        position = 0
        while position < len(self._dates) and self._dates[position] < date:
            position += 1
        if position == 0:
            node = self.days.prepend(summary)
        else:
            self.days.insert_after(self._nodes[position - 1].data, summary)
            node = self._nodes[position - 1].next
        self._dates.insert(position, date)
        self._nodes.insert(position, node)

    def current(self):
        return self.days.get_current()

    def go_previous(self):
        return self.days.move_prev()

    def go_next(self):
        return self.days.move_next()

    def go_latest(self):
        if self.days.tail is not None:
            self.days.set_current(self.days.tail)

    def has_previous(self):
        return self.days.current is not None and self.days.current.prev is not None

    def has_next(self):
        return self.days.current is not None and self.days.current.next is not None

    def find_by_date(self, date_text):
        """Binary search for a date. Moves the cursor there if found.

        Returns (found, checked_indexes, dates_array).
        """
        index, checked = binary_search(self._dates, date_text)
        if index == -1:
            return False, checked, list(self._dates)
        self.days.set_current(self._nodes[index])
        return True, checked, list(self._dates)

    def go_to(self, date_text):
        found, _, _ = self.find_by_date(date_text)
        return found

    def dates(self):
        return list(self._dates)

    def position(self):
        """1-based position of the current day (for 'Day 3 of 7')."""
        current = self.days.get_current()
        if current is None:
            return 0
        index, _ = binary_search(self._dates, current["date"])
        return index + 1

    def to_list(self):
        return self.days.to_list()

    def save(self, path=HISTORY_PATH):
        save_json(self.to_list(), path)

    @staticmethod
    def load(path=HISTORY_PATH):
        history = History()
        data = load_json(path, default=[])
        if isinstance(data, list):
            for summary in data:
                if isinstance(summary, dict) and "date" in summary:
                    history.add_day(summary)
        history.go_latest()
        return history


# Seven different days: (weather, cuts). Mix of easy and hard days.
SAMPLE_DAYS = [
    ("sunny", [(8, 10), (14, 16), (20, 22)]),
    ("cloudy", [(8, 10), (14, 16), (20, 22)]),
    ("sunny", [(6, 8), (12, 14), (18, 20)]),
    ("cloudy", [(10, 13), (19, 22)]),
    ("sunny", [(2, 4), (11, 13), (21, 23)]),
    ("cloudy", [(7, 9), (13, 16), (20, 23)]),
    ("sunny", [(9, 11), (17, 19)]),
]


def generate_sample_history(house, base_settings, end_date=None):
    """Plan 7 days ending on end_date (default: today) and return a History."""
    if end_date is None:
        end_date = datetime.date.today()
    history = History()
    first = end_date - datetime.timedelta(days=len(SAMPLE_DAYS) - 1)
    for i in range(len(SAMPLE_DAYS)):
        weather, cuts = SAMPLE_DAYS[i]
        settings = base_settings.copy()
        settings.weather = weather
        settings.cuts = cuts
        day = first + datetime.timedelta(days=i)
        plans = make_plans(house, settings)
        history.add_day(summarise_day(day.isoformat(), settings, plans))
    history.go_latest()
    return history
