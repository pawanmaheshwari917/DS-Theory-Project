"""Undo manager using our Stack: stores each action and the data needed to reverse it.

Every change pushes a record {"action", "data", "label"} onto the stack.
Undo pops the newest record and does the OPPOSITE action. LIFO is exactly
right: the last change must be undone first.
"""

from ds.stack import Stack
from core.appliance import Appliance


class UndoManager:
    """Big-O: record O(1), undo O(1) stack work (+ the cost of the reverse action),
    last_label O(1), labels O(n)."""

    def __init__(self, limit=50):
        self.stack = Stack()
        self.limit = limit

    def record(self, action, data, label):
        """Remember one change. Example: record("add_room", {"room": "Garage"}, "Added room Garage")."""
        self.stack.push({"action": action, "data": data, "label": label})
        if self.stack.size() > self.limit:
            self._drop_oldest()

    def _drop_oldest(self):
        """Keep memory bounded: rebuild the stack without its bottom item. O(n), rare."""
        items = self.stack.to_list()           # top -> bottom
        self.stack = Stack()
        for i in range(len(items) - 2, -1, -1):   # skip the last (oldest) one
            self.stack.push(items[i])

    def can_undo(self):
        return not self.stack.is_empty()

    def last_label(self):
        """Text for the 'Undo: ...' button, or None."""
        if self.stack.is_empty():
            return None
        return self.stack.peek()["label"]

    def labels(self):
        """All labels, newest first (for the Under-the-Hood stack picture)."""
        result = []
        for record in self.stack.to_list():
            result.append(record["label"])
        return result

    def size(self):
        return self.stack.size()

    def undo(self, house, settings):
        """Reverse the most recent change. Returns its label, or None if nothing to undo."""
        if self.stack.is_empty():
            return None
        record = self.stack.pop()
        action = record["action"]
        data = record["data"]

        if action == "add_room":
            house.remove_room(data["room"])
        elif action == "remove_room":
            house.add_room(data["room"], data["index"])
            for a in data["appliances"]:
                house.add_appliance(Appliance.from_dict(a))
        elif action == "rename_room":
            house.rename_room(data["new"], data["old"])
        elif action == "add_appliance":
            house.remove_appliance(data["room"], data["name"])
        elif action == "remove_appliance":
            house.add_appliance(Appliance.from_dict(data["appliance"]), data["index"])
        elif action == "edit_appliance":
            house.replace_appliance(data["room"], data["new_name"], Appliance.from_dict(data["old"]))
        elif action == "settings":
            settings.load_from(data["old"])
        elif action == "load_house":
            restored = house.__class__.from_dict(data["old_house"])
            house.name = restored.name
            house.tree = restored.tree
            settings.load_from(data["old_settings"])
        else:
            raise ValueError("Unknown undo action: " + str(action))
        return record["label"]
