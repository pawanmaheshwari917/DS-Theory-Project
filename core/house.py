"""House model built on our general Tree (House -> Room -> Appliance).

Tree shape:
    root  TreeNode("House",  {"kind": "house"})
    room  TreeNode("Kitchen", {"kind": "room"})
    leaf  TreeNode("Fridge",  {"kind": "appliance", "watts": 150, "appliance": Appliance})

Because every appliance node stores "watts" in its data, the watts of a
room (or the whole house) is simply tree.total("watts", node) — a recursive sum.
"""

from ds.tree import Tree
from core.appliance import Appliance


class House:
    """A house made of rooms, each room holding appliances.

    Big-O (R = rooms, A = appliances in one room, N = all nodes):
        add_room / remove_room          O(R)   — duplicate check / search rooms
        add_appliance / remove_appliance O(R + A)
        room_watts                       O(A)  — recursive sum of one subtree
        total_watts / all_appliances     O(N)  — visits the whole tree
    """

    def __init__(self, name="My Home"):
        self.name = name
        self.tree = Tree("House", {"kind": "house", "label": name})

    # ---------- rooms ----------

    def room_names(self):
        names = []
        for room in self.tree.root.children:
            names.append(room.name)
        return names

    def get_room(self, room_name):
        """Return the room TreeNode or None. Only looks one level down (rooms)."""
        for room in self.tree.root.children:
            if room.name == room_name:
                return room
        return None

    def add_room(self, room_name, index=-1):
        room_name = (room_name or "").strip()
        if room_name == "":
            raise ValueError("Please give the room a name.")
        if self.get_room(room_name) is not None:
            raise ValueError("A room called '%s' already exists." % room_name)
        node = self.tree.add_child(self.tree.root, room_name, {"kind": "room"})
        if index >= 0:
            # Move it to the requested position (used by Undo).
            self.tree.remove_child(self.tree.root, room_name)
            self.tree.insert_child(self.tree.root, node, index)
        return node

    def remove_room(self, room_name):
        """Remove a room and everything in it. Returns (index, list of appliance dicts)."""
        index = self.tree.index_of_child(self.tree.root, room_name)
        if index == -1:
            raise ValueError("There is no room called '%s'." % room_name)
        room = self.tree.remove_child(self.tree.root, room_name)
        appliances = []
        for child in room.children:
            appliances.append(child.data["appliance"].to_dict())
        return index, appliances

    def rename_room(self, old_name, new_name):
        new_name = (new_name or "").strip()
        room = self.get_room(old_name)
        if room is None:
            raise ValueError("There is no room called '%s'." % old_name)
        if new_name == "":
            raise ValueError("Please give the room a name.")
        if new_name != old_name and self.get_room(new_name) is not None:
            raise ValueError("A room called '%s' already exists." % new_name)
        room.name = new_name
        for child in room.children:
            child.data["appliance"].room = new_name

    # ---------- appliances ----------

    def get_appliance(self, room_name, appliance_name):
        room = self.get_room(room_name)
        if room is None:
            return None
        for child in room.children:
            if child.name == appliance_name:
                return child.data["appliance"]
        return None

    def add_appliance(self, appliance, index=-1):
        room = self.get_room(appliance.room)
        if room is None:
            raise ValueError("There is no room called '%s'." % appliance.room)
        if self.get_appliance(appliance.room, appliance.name) is not None:
            raise ValueError("'%s' already has an appliance called '%s'." % (appliance.room, appliance.name))
        node = self.tree.add_child(
            room, appliance.name,
            {"kind": "appliance", "watts": appliance.watts, "appliance": appliance},
        )
        if index >= 0:
            self.tree.remove_child(room, appliance.name)
            self.tree.insert_child(room, node, index)
        return node

    def remove_appliance(self, room_name, appliance_name):
        """Remove one appliance. Returns (index, removed Appliance)."""
        room = self.get_room(room_name)
        if room is None:
            raise ValueError("There is no room called '%s'." % room_name)
        index = self.tree.index_of_child(room, appliance_name)
        if index == -1:
            raise ValueError("'%s' has no appliance called '%s'." % (room_name, appliance_name))
        node = self.tree.remove_child(room, appliance_name)
        return index, node.data["appliance"]

    def replace_appliance(self, room_name, appliance_name, new_appliance):
        """Edit = remove the old one and put the new one in the SAME position.

        Returns the old Appliance (needed by Undo).
        """
        index, old = self.remove_appliance(room_name, appliance_name)
        try:
            self.add_appliance(new_appliance, index)
        except ValueError:
            self.add_appliance(old, index)    # put things back, then complain
            raise
        return old

    # ---------- totals & listing ----------

    def room_watts(self, room_name):
        room = self.get_room(room_name)
        if room is None:
            return 0
        return self.tree.total("watts", room)

    def total_watts(self):
        return self.tree.total("watts")

    def all_appliances(self):
        """Every Appliance in preorder (room by room). Returns a Python list (array)."""
        result = []
        for node in self.tree.traverse():
            if node.data.get("kind") == "appliance":
                result.append(node.data["appliance"])
        return result

    def appliance_count(self):
        return len(self.all_appliances())

    def tree_lines(self):
        """Text drawing of the tree for the console demo."""
        lines = ["🏠 %s  (%d W total)" % (self.name, self.total_watts())]
        rooms = self.tree.root.children
        for r in range(len(rooms)):
            room = rooms[r]
            last_room = r == len(rooms) - 1
            lines.append(("└── " if last_room else "├── ") + "%s  (%d W)" % (room.name, self.tree.total("watts", room)))
            for a in range(len(room.children)):
                app = room.children[a].data["appliance"]
                branch = "    " if last_room else "│   "
                elbow = "└── " if a == len(room.children) - 1 else "├── "
                lines.append(branch + elbow + "%s %s  %d W  [%s]" % (app.icon, app.name, app.watts, app.priority_name()))
        return lines

    def to_dict(self):
        rooms = []
        for room in self.tree.root.children:
            appliances = []
            for child in room.children:
                appliances.append(child.data["appliance"].to_dict())
            rooms.append({"name": room.name, "appliances": appliances})
        return {"name": self.name, "rooms": rooms}

    @staticmethod
    def from_dict(d):
        house = House(d.get("name", "My Home"))
        for room in d.get("rooms", []):
            house.add_room(room["name"])
            for a in room.get("appliances", []):
                a = dict(a)
                a["room"] = room["name"]
                house.add_appliance(Appliance.from_dict(a))
        return house
