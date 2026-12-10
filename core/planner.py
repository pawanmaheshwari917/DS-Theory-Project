"""Planner engine: Smart plan (priorities) and Normal plan (no priorities) for comparison.

Both plans walk the 24-node circular schedule ONCE (24 steps) starting at 00:00.

Smart plan (BUILD.md 5.4)
    Grid hour : every wanted appliance runs on grid. Solar first feeds the load,
                spare solar + grid charging fill the battery. If the hour before
                was a cut, appliances restart one by one from a STARTUP QUEUE
                (ordered by priority) to avoid a surge.
    Cut hour  : r = remaining cut hours (walk forward in the ring)
                budget = min(solar + battery / r, inverter limit)
                put wanted appliances in a PRIORITY QUEUE, dequeue one by one,
                switch on if it fits in the budget, else skip with a reason.

Normal plan (BUILD.md 5.5)
    Cut hour  : run every wanted appliance (in house order, up to the inverter
                limit) until the battery hits 0 %. The exact minute is
                battery_left / net_drain * 60. After that everything is off
                until the grid returns.

Events (warnings) are kept in our SinglyLinkedList in time order.
"""

from ds.priority_queue import PriorityQueue
from ds.queue import Queue
from ds.singly_linked_list import SinglyLinkedList
from core.schedule import Schedule
from core.solar import solar_w
from core.bill import daily_bill, monthly_bill

LOW_BATTERY_PERCENT = 20
STARTUP_GAP_SECONDS = 30      # time between two appliances in the startup queue


def time_label(hour, minute=0):
    return "%02d:%02d" % (hour % 24, minute)


def pretty_hour(hour, minute=0):
    """14, 40 -> '2:40 PM'."""
    hour = hour % 24
    suffix = "AM" if hour < 12 else "PM"
    h12 = hour % 12
    if h12 == 0:
        h12 = 12
    return "%d:%02d %s" % (h12, minute, suffix)


class _PlanState:
    """Everything that changes while we walk through the day."""

    def __init__(self, house, settings, name):
        self.name = name
        self.settings = settings
        self.appliances = house.all_appliances()
        self.capacity = max(1, settings.battery_wh)
        self.battery = self.capacity * settings.battery_start_percent / 100.0
        self.events = SinglyLinkedList()
        self.hours = []
        self.grid_wh = 0.0
        self.solar_used_wh = 0.0
        self.death_time = None
        self.death_hour_float = None
        self.death_pretty = None
        self.dead = False                 # normal plan: battery empty in this cut
        self.low_warned = False
        self.min_percent = self.percent()
        self.ran_hours = {}               # appliance key -> hours ran
        for a in self.appliances:
            self.ran_hours[a.key()] = 0.0
        self.startups = []

    def percent(self):
        return 100.0 * self.battery / self.capacity

    def log(self, hour, minute, level, text):
        self.events.append({"hour": hour, "minute": minute, "level": level, "text": text})

    def check_low_battery(self, hour):
        p = self.percent()
        if p < self.min_percent:
            self.min_percent = p
        if p < LOW_BATTERY_PERCENT and not self.low_warned:
            self.low_warned = True
            self.log(hour, 59, "warning", "Battery below %d%% (%.0f%% left at %s)" % (
                LOW_BATTERY_PERCENT, p, time_label(hour + 1)))
        if p >= LOW_BATTERY_PERCENT + 10:
            self.low_warned = False


def _grid_hour(state, hour, wanted, solar):
    """Grid is ON: run every wanted appliance and charge the battery. Returns (load, statuses)."""
    load = 0
    statuses = {}
    for a in wanted:
        load += a.watts
        state.ran_hours[a.key()] += 1
        statuses[a.key()] = {"state": "on", "reason": "Grid power", "minutes": 60}

    solar_to_load = min(solar, load)
    grid_to_load = load - solar_to_load
    spare_solar = solar - solar_to_load

    room = state.capacity - state.battery
    from_solar = min(spare_solar, room)
    room -= from_solar
    from_grid = min(state.settings.grid_charge_rate_w, room)
    state.battery += from_solar + from_grid

    state.grid_wh += grid_to_load + from_grid
    state.solar_used_wh += solar_to_load + from_solar
    return load, statuses


def _charge_from_spare_solar(state, spare):
    add = min(spare, state.capacity - state.battery)
    state.battery += add
    state.solar_used_wh += add


def _hour_record(state, slot, solar, load, statuses, source, start_percent, extra):
    on_names = []
    for a in state.appliances:
        s = statuses.get(a.key())
        if s is not None and s["state"] == "on":
            on_names.append(a.key())
    record = {
        "hour": slot.hour,
        "label": time_label(slot.hour),
        "grid_on": slot.grid_on,
        "source": source,
        "solar_w": solar,
        "load_w": load,
        "battery_percent_start": round(start_percent, 1),
        "battery_percent_end": round(state.percent(), 1),
        "battery_wh_end": round(state.battery, 1),
        "on": on_names,
        "statuses": statuses,
    }
    record.update(extra)
    return record


def _run_startup_queue(state, hour, wanted):
    """Grid just came back: order wanted appliances by priority, then start them one by one."""
    pq = PriorityQueue()
    for a in wanted:
        pq.enqueue(a, a.priority, a.watts)
    startup = Queue()
    while not pq.is_empty():
        startup.enqueue(pq.dequeue())
    order = []
    seconds = 0
    while not startup.is_empty():
        a = startup.dequeue()
        order.append({"key": a.key(), "name": a.name, "room": a.room, "icon": a.icon,
                      "priority": a.priority, "watts": a.watts, "after_seconds": seconds})
        seconds += STARTUP_GAP_SECONDS
    if order:
        state.startups.append({"hour": hour, "order": order})
        state.log(hour, 0, "info", "Power is back — starting %d appliances one by one (%s first)" % (
            len(order), order[0]["name"]))
    return order


def _wanted_at(state, hour):
    result = []
    for a in state.appliances:
        if a.wants(hour):
            result.append(a)
    return result


def _smart_cut_hour(state, hour, wanted, solar, remaining):
    s = state.settings
    budget = min(solar + state.battery / remaining, s.inverter_max_w)
    pq = PriorityQueue()
    for a in wanted:
        pq.enqueue(a, a.priority, a.watts)

    used = 0
    statuses = {}
    decisions = []
    skipped = []
    while not pq.is_empty():
        a = pq.dequeue()
        if used + a.watts <= budget:
            used += a.watts
            state.ran_hours[a.key()] += 1
            statuses[a.key()] = {"state": "on", "reason": "Fits in the power budget", "minutes": 60}
            decisions.append({"name": a.name, "room": a.room, "priority": a.priority,
                              "watts": a.watts, "decision": "on"})
        else:
            if a.watts > s.inverter_max_w:
                reason = "Too big for the %d W inverter" % s.inverter_max_w
            elif remaining > 1:
                reason = "Paused to save battery for %d more cut hours" % (remaining - 1)
            else:
                reason = "Not enough battery left"
            statuses[a.key()] = {"state": "paused", "reason": reason, "minutes": 0}
            decisions.append({"name": a.name, "room": a.room, "priority": a.priority,
                              "watts": a.watts, "decision": "paused"})
            skipped.append(a)

    net = used - solar
    if net > 0:
        state.battery -= net
        if state.battery < 0:            # rounding safety; budget keeps us >= 0
            state.battery = 0.0
        state.solar_used_wh += solar
    else:
        state.solar_used_wh += used
        _charge_from_spare_solar(state, -net)

    for a in skipped:
        if a.priority <= 2:
            state.log(hour, 0, "danger", "%s %s paused — not enough power for an essential" % (a.icon, a.name))
    if skipped:
        names = []
        for a in skipped:
            names.append(a.name)
        state.log(hour, 0, "info", "Paused %s to keep essentials on (budget %d W)" % (
            ", ".join(names), budget))

    if used == 0:
        source = "off"
    elif net <= 0:
        source = "solar"
    else:
        source = "battery"
    return used, statuses, source, {"budget_w": round(budget), "remaining_cut_hours": remaining,
                                    "decisions": decisions}


def _normal_cut_hour(state, hour, wanted, solar):
    s = state.settings
    statuses = {}
    if state.dead:
        for a in wanted:
            statuses[a.key()] = {"state": "off", "reason": "Battery is empty", "minutes": 0}
        _charge_from_spare_solar(state, solar)
        return 0, statuses, "off", {}

    running = []
    used = 0
    for a in wanted:                      # house order, no priorities
        if used + a.watts <= s.inverter_max_w:
            running.append(a)
            used += a.watts
        else:
            statuses[a.key()] = {"state": "off", "reason": "Inverter overloaded", "minutes": 0}

    net = used - solar
    fraction = 1.0
    if net > 0 and net > state.battery:
        fraction = state.battery / net
        minute = int(fraction * 60)
        state.battery = 0.0
        state.dead = True
        state.solar_used_wh += solar * fraction
        if state.death_time is None:
            state.death_time = time_label(hour, minute)
            state.death_hour_float = hour + fraction
            state.death_pretty = pretty_hour(hour, minute)
        state.log(hour, minute, "danger", "Battery died at %s — everything switched off" % pretty_hour(hour, minute))
    elif net > 0:
        state.battery -= net
        state.solar_used_wh += solar
    else:
        state.solar_used_wh += used
        _charge_from_spare_solar(state, -net)

    for a in running:
        state.ran_hours[a.key()] += fraction
        if fraction < 1.0:
            statuses[a.key()] = {"state": "on", "reason": "Ran until the battery died",
                                 "minutes": int(fraction * 60)}
        else:
            statuses[a.key()] = {"state": "on", "reason": "Running on battery/solar", "minutes": 60}

    if used == 0:
        source = "off"
    elif fraction < 1.0:
        source = "battery"
    elif net <= 0:
        source = "solar"
    else:
        source = "battery"
    return used, statuses, source, {"ran_fraction": round(fraction, 3)}


def run_plan(house, settings, smart=True):
    """Simulate one day. Returns a plain dict (JSON-ready)."""
    state = _PlanState(house, settings, "smart" if smart else "normal")
    schedule = Schedule(settings.cuts)

    prev_node = schedule.ring.get_node(23)      # the hour before 00:00
    node = prev_node.next
    for _ in range(24):                          # walk the ring exactly once
        slot = node.data
        hour = slot.hour
        solar = solar_w(hour, settings.solar_panel_w, settings.weather)
        wanted = _wanted_at(state, hour)
        start_percent = state.percent()
        extra = {}

        if slot.grid_on:
            state.dead = False
            if smart and not prev_node.data.grid_on:
                extra["startup_order"] = _run_startup_queue(state, hour, wanted)
            elif (not smart) and (not prev_node.data.grid_on) and wanted:
                surge = 0
                for a in wanted:
                    surge += a.watts
                extra["surge_w"] = surge
                state.log(hour, 0, "info", "Power is back — all %d appliances start at once (%d W surge)" % (
                    len(wanted), surge))
            load, statuses = _grid_hour(state, hour, wanted, solar)
            source = "grid"
        elif smart:
            remaining = schedule.remaining_cut_hours(hour)
            load, statuses, source, more = _smart_cut_hour(state, hour, wanted, solar, remaining)
            extra.update(more)
        else:
            load, statuses, source, more = _normal_cut_hour(state, hour, wanted, solar)
            extra.update(more)

        for a in state.appliances:
            if a.key() not in statuses:
                statuses[a.key()] = {"state": "idle", "reason": "Not needed this hour", "minutes": 0}

        state.check_low_battery(hour)
        state.hours.append(_hour_record(state, slot, solar, round(load), statuses, source, start_percent, extra))
        prev_node = node
        node = node.next

    return _summarise(state)


def _summarise(state):
    s = state.settings
    appliances = []
    essential_served = 0.0
    essential_wanted = 0
    for a in state.appliances:
        wanted = a.wanted_hour_count()
        ran = round(state.ran_hours[a.key()], 2)
        appliances.append({"key": a.key(), "name": a.name, "room": a.room, "icon": a.icon,
                           "priority": a.priority, "priority_name": a.priority_name(),
                           "watts": a.watts, "hours_wanted": wanted, "hours_ran": ran})
        if a.priority == 1:
            essential_served += ran
            essential_wanted += wanted

    grid_kwh = round(state.grid_wh / 1000.0, 2)
    battery_percent = []
    sources = []
    for h in state.hours:
        battery_percent.append(h["battery_percent_end"])
        sources.append(h["source"])

    return {
        "name": state.name,
        "hours": state.hours,
        "battery_percent": battery_percent,
        "battery_start_percent": round(s.battery_start_percent, 1),
        "sources": sources,
        "events": state.events.to_list(),
        "battery_death_time": state.death_time,
        "battery_death_pretty": state.death_pretty,
        "battery_death_hour": state.death_hour_float,
        "min_battery_percent": round(state.min_percent, 1),
        "appliances": appliances,
        "essential_served": round(essential_served, 2),
        "essential_wanted": essential_wanted,
        "grid_kwh": grid_kwh,
        "solar_kwh": round(state.solar_used_wh / 1000.0, 2),
        "bill_pkr": daily_bill(grid_kwh, s.unit_price_pkr),
        "monthly_bill_pkr": monthly_bill(grid_kwh, s.unit_price_pkr),
        "startups": state.startups,
    }


def compare_plans(normal, smart):
    """Numbers and plain-English headlines for the Compare page."""
    gain = round(smart["essential_served"] - normal["essential_served"], 2)
    headlines = []
    if gain > 0:
        headlines.append("Smart plan keeps your essentials (fridge, fans, router) running %s hours longer"
                         % _nice_number(gain))
    elif gain == 0:
        headlines.append("Both plans keep your essentials running for the same time today")
    else:
        headlines.append("Normal plan served essentials %s hours longer today" % _nice_number(-gain))

    if normal["battery_death_time"] and not smart["battery_death_time"]:
        headlines.append("Normal plan: battery dies at %s. Smart plan: battery never runs out (lowest %d%%)"
                         % (normal["battery_death_pretty"], round(smart["min_battery_percent"])))
    elif normal["battery_death_time"] and smart["battery_death_time"]:
        headlines.append("Battery lasts until %s instead of %s"
                         % (smart["battery_death_pretty"], normal["battery_death_pretty"]))
    else:
        headlines.append("Battery never runs out in either plan (smart lowest %d%%, normal lowest %d%%)"
                         % (round(smart["min_battery_percent"]), round(normal["min_battery_percent"])))

    bill_diff = round(normal["bill_pkr"] - smart["bill_pkr"], 2)
    surge_normal = 0
    for h in normal["hours"]:
        surge_normal = max(surge_normal, h.get("surge_w", 0))
    if surge_normal:
        headlines.append("No power surge: appliances restart one by one instead of %d W all at once" % surge_normal)

    longer_percent = 0
    if normal["essential_served"] > 0:
        longer_percent = round(100.0 * gain / normal["essential_served"])
    return {
        "essential_gain_hours": gain,
        "essential_gain_percent": longer_percent,
        "bill_diff_pkr": bill_diff,
        "normal_death": normal["battery_death_pretty"],
        "smart_death": smart["battery_death_pretty"],
        "max_surge_normal_w": surge_normal,
        "headlines": headlines,
    }


def _nice_number(x):
    if abs(x - round(x)) < 0.05:
        return str(int(round(x)))
    return "%.1f" % x


def make_plans(house, settings):
    """Run both plans and compare them."""
    normal = run_plan(house, settings, smart=False)
    smart = run_plan(house, settings, smart=True)
    return {"normal": normal, "smart": smart, "compare": compare_plans(normal, smart)}
