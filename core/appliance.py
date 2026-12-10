"""Appliance model: name, room, watts, priority, wanted hours, icon."""

PRIORITY_NAMES = {1: "Essential", 2: "High", 3: "Medium", 4: "Low", 5: "Luxury"}


class Appliance:
    """One household appliance.

    Fields:
        name          e.g. "Fridge"
        room          e.g. "Kitchen"
        watts         power it draws while ON
        priority      1 = Essential, 2 = High, 3 = Medium, 4 = Low, 5 = Luxury
        wanted_hours  list of (start, end) hour ranges, end NOT included.
                      [(0, 24)] = all day. (22, 2) wraps past midnight = 22, 23, 0, 1.
        icon          an emoji for the UI
    """

    def __init__(self, name, room, watts, priority=3, wanted_hours=None, icon="🔌"):
        self.name = name
        self.room = room
        self.watts = int(watts)
        self.priority = int(priority)
        if wanted_hours is None:
            wanted_hours = [(0, 24)]
        self.wanted_hours = []
        for start, end in wanted_hours:
            self.wanted_hours.append((int(start), int(end)))
        self.icon = icon

    def wants(self, hour):
        """True if the user wants this appliance ON during `hour` (0-23). O(r), r = ranges."""
        for start, end in self.wanted_hours:
            if start <= end:
                if start <= hour < end:
                    return True
            else:
                # Wraps past midnight, e.g. (22, 2)
                if hour >= start or hour < end:
                    return True
        return False

    def wanted_hour_count(self):
        """How many hours of the day this appliance is wanted. O(24 * r)."""
        count = 0
        for hour in range(24):
            if self.wants(hour):
                count += 1
        return count

    def priority_name(self):
        return PRIORITY_NAMES.get(self.priority, "Unknown")

    def key(self):
        """A unique label across the house, e.g. 'Kitchen/Fridge'."""
        return self.room + "/" + self.name

    def to_dict(self):
        return {
            "name": self.name,
            "room": self.room,
            "watts": self.watts,
            "priority": self.priority,
            "wanted_hours": [[start, end] for start, end in self.wanted_hours],
            "icon": self.icon,
        }

    @staticmethod
    def from_dict(d):
        return Appliance(
            d["name"],
            d["room"],
            d["watts"],
            d.get("priority", 3),
            [(r[0], r[1]) for r in d.get("wanted_hours", [[0, 24]])],
            d.get("icon", "🔌"),
        )

    def __repr__(self):
        return "Appliance(%s, %dW, p%d)" % (self.key(), self.watts, self.priority)


def validate_appliance_fields(name, watts, priority, wanted_hours):
    """Return a list of friendly error messages (empty list = valid)."""
    errors = []
    if not name or not str(name).strip():
        errors.append("Please give the appliance a name.")
    try:
        if int(watts) <= 0 or int(watts) > 10000:
            errors.append("Watts must be between 1 and 10000.")
    except (TypeError, ValueError):
        errors.append("Watts must be a whole number.")
    try:
        if int(priority) not in PRIORITY_NAMES:
            errors.append("Priority must be 1 (Essential) to 5 (Luxury).")
    except (TypeError, ValueError):
        errors.append("Priority must be a number from 1 to 5.")
    for start, end in wanted_hours:
        if not (0 <= start <= 23 and 1 <= end <= 24) or start == end:
            errors.append("Hour ranges must look like 0-24 or 18-23.")
            break
    return errors


def parse_hour_ranges(text):
    """Turn '0-24' or '13-17, 22-2' into [(0, 24), (13, 17), (22, 2)].

    Raises ValueError with a friendly message on bad input.
    """
    ranges = []
    text = (text or "").strip()
    if text == "":
        return [(0, 24)]
    for part in text.split(","):
        part = part.strip()
        if "-" not in part:
            raise ValueError("Use ranges like 0-24 or 18-23 (got '%s')." % part)
        left, right = part.split("-", 1)
        try:
            start = int(left.strip())
            end = int(right.strip())
        except ValueError:
            raise ValueError("Hours must be numbers (got '%s')." % part)
        if not (0 <= start <= 23 and 1 <= end <= 24) or start == end:
            raise ValueError("Hours must be 0-23 for start and 1-24 for end (got '%s')." % part)
        ranges.append((start, end))
    return ranges


def format_hour_ranges(ranges):
    """[(0, 24), (13, 17)] -> '0-24, 13-17'."""
    parts = []
    for start, end in ranges:
        parts.append("%d-%d" % (start, end))
    return ", ".join(parts)
