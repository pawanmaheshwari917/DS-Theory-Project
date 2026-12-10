"""PowerPlan Flask app: pages + JSON APIs.

All state (house, settings, undo stack, history) lives in memory in STATE and is
saved to data/ after every change, so a restart keeps your house.
"""

import datetime
import math
import os

from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

from core.appliance import (Appliance, PRIORITY_NAMES, format_hour_ranges, parse_hour_ranges,
                            validate_appliance_fields)
from core.bill import format_pkr
from core.history import History, generate_sample_history
from core.planner import make_plans, pretty_hour
from core.schedule import Schedule
from core.settings import validate_settings_input
from core.storage import HISTORY_PATH, STATE_PATH, load_or_sample, load_sample, save_state
from core.undo import UndoManager
from ds.priority_queue import PriorityQueue

app = Flask(__name__)
app.secret_key = os.environ.get("POWERPLAN_SECRET", "powerplan-local-demo")

NAV_ITEMS = [
    {"key": "landing", "endpoint": "landing", "label": "Home", "icon": "i-home"},
    {"key": "house", "endpoint": "house_page", "label": "House", "icon": "i-house"},
    {"key": "schedule", "endpoint": "schedule_page", "label": "Schedule", "icon": "i-clock"},
    {"key": "dashboard", "endpoint": "dashboard", "label": "Dashboard", "icon": "i-chart"},
    {"key": "compare", "endpoint": "compare", "label": "Compare", "icon": "i-compare"},
    {"key": "history", "endpoint": "history_page", "label": "History", "icon": "i-history"},
    {"key": "hood", "endpoint": "under_the_hood", "label": "Under the Hood", "icon": "i-hood"},
]

# Module-level so tests can point them at a temp folder.
STATE_FILE = STATE_PATH
HISTORY_FILE = HISTORY_PATH

ICON_CHOICES = ["🧊", "🌀", "💡", "📺", "📶", "❄️", "👕", "🧺", "🚰", "🔋", "💻", "🍳", "🔥", "🔌"]


# ---------------------------------------------------------------- state

def _load_state():
    house, settings = load_or_sample(STATE_FILE)
    history = History.load(HISTORY_FILE)
    if len(history) == 0:
        history = generate_sample_history(house, settings)
        history.save(HISTORY_FILE)
    return {"house": house, "settings": settings, "undo": UndoManager(), "history": history}


STATE = _load_state()


def save():
    save_state(STATE["house"], STATE["settings"], STATE_FILE)


def now_hm():
    """Current (hour, minute). ?hour=14 on any page overrides it for demos."""
    now = datetime.datetime.now()
    hour = request.args.get("hour", type=int)
    if hour is not None and 0 <= hour <= 23:
        return hour, 0
    return now.hour, now.minute


def plans():
    return make_plans(STATE["house"], STATE["settings"])


def schedule():
    return Schedule(STATE["settings"].cuts)


def next_cut_info(hour, minute):
    info = schedule().next_cut(hour)
    if info is None:
        return None
    minutes = info["hours_away"] * 60 - minute
    info["minutes_away"] = minutes
    info["in_text"] = "%dh %02dm" % (minutes // 60, minutes % 60) if minutes >= 60 else "%d min" % minutes
    info["pretty"] = pretty_hour(info["start"])
    return info


@app.context_processor
def inject_globals():
    return {
        "nav_items": NAV_ITEMS,
        "undo_label": STATE["undo"].last_label(),
        "priority_names": PRIORITY_NAMES,
        "format_pkr": format_pkr,
        "pretty_hour": pretty_hour,
    }


# ---------------------------------------------------------------- landing

@app.route("/")
def landing():
    hour, minute = now_hm()
    result = plans()
    smart = result["smart"]
    battery_now = smart["hours"][hour]["battery_percent_start"]
    nc = next_cut_info(hour, minute)

    paused_text, paused_note, paused_icon = "All appliances fit", "No cuts need pausing", "✅"
    icons = {}
    for a in smart["appliances"]:
        icons[a["key"]] = a["icon"]
    for h in smart["hours"]:
        for key, status in h["statuses"].items():
            if status["state"] == "paused":
                name = key.split("/", 1)[1]
                paused_icon = icons.get(key, "⏸️")
                paused_text = "%s paused to save power" % name
                paused_note = "at %s · %s" % (pretty_hour(h["hour"]), status["reason"].split(" for ")[0].lower())
                break
        if paused_text != "All appliances fit":
            break

    best = 0
    for day in STATE["history"].to_list():
        normal_served = day["normal"]["essential_served"]
        if normal_served > 0:
            best = max(best, 100.0 * day["essential_gain_hours"] / normal_served)
    gain_now = result["compare"]["essential_gain_percent"]
    best = max(best, gain_now)

    stats = {
        "battery_now": battery_now,
        "battery_note": "Smart plan · %s" % pretty_hour(hour, minute),
        "next_cut_text": nc["pretty"] if nc else "—",
        "next_cut_note": ("in " + nc["in_text"]) if nc else "No cuts scheduled",
        "paused_text": paused_text,
        "paused_note": paused_note,
        "paused_icon": paused_icon,
        "longer_text": "%d%%" % round(best),
        "longer_label": "Up to this much longer essential backup",
    }
    return render_template("landing.html", active="landing", stats=stats,
                           house=STATE["house"], settings=STATE["settings"])


@app.route("/quick-start", methods=["POST"])
def quick_start():
    raw = request.form.get("battery_wh", "").strip()
    try:
        value = int(float(raw))
        if value < 100 or value > 100000:
            raise ValueError
    except ValueError:
        flash("Battery size must be a number between 100 and 100000 Wh.", "error")
        return redirect(url_for("landing"))
    settings = STATE["settings"]
    if value != settings.battery_wh:
        STATE["undo"].record("settings", {"old": settings.to_dict()}, "Battery set to %d Wh" % value)
        settings.battery_wh = value
        save()
    flash("Planned your day with a %d Wh battery." % value, "success")
    return redirect(url_for("dashboard"))


# ---------------------------------------------------------------- house

@app.route("/house")
def house_page():
    house = STATE["house"]
    query = request.args.get("q", "").strip().lower()
    rooms = []
    matches = 0
    for name in house.room_names():
        room_node = house.get_room(name)
        apps = []
        for child in room_node.children:
            a = child.data["appliance"]
            hit = bool(query) and (query in a.name.lower() or query in name.lower())
            if hit:
                matches += 1
            apps.append({"a": a, "hours": format_hour_ranges(a.wanted_hours), "hit": hit})
        rooms.append({"name": name, "watts": house.room_watts(name), "appliances": apps})
    return render_template("house.html", active="house", house=house, rooms=rooms, query=query,
                           matches=matches, icons=ICON_CHOICES, undo=STATE["undo"])


def _appliance_from_form(form, room):
    name = form.get("name", "").strip()
    icon = form.get("icon", "🔌").strip() or "🔌"
    try:
        hours = parse_hour_ranges(form.get("hours", "0-24"))
    except ValueError as error:
        return None, [str(error)]
    errors = validate_appliance_fields(name, form.get("watts", ""), form.get("priority", ""), hours)
    if errors:
        return None, errors
    return Appliance(name, room, int(form["watts"]), int(form["priority"]), hours, icon), []


@app.route("/house/room/add", methods=["POST"])
def room_add():
    name = request.form.get("room", "").strip()
    try:
        STATE["house"].add_room(name)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("house_page"))
    STATE["undo"].record("add_room", {"room": name}, "Add room %s" % name)
    save()
    flash("Room '%s' added." % name, "success")
    return redirect(url_for("house_page"))


@app.route("/house/room/delete", methods=["POST"])
def room_delete():
    name = request.form.get("room", "")
    try:
        index, appliances = STATE["house"].remove_room(name)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("house_page"))
    STATE["undo"].record("remove_room", {"room": name, "index": index, "appliances": appliances},
                         "Delete room %s" % name)
    save()
    flash("Room '%s' deleted. Use Undo if that was a mistake." % name, "info")
    return redirect(url_for("house_page"))


@app.route("/house/room/rename", methods=["POST"])
def room_rename():
    old = request.form.get("room", "")
    new = request.form.get("new_name", "").strip()
    if new == old:
        return redirect(url_for("house_page"))
    try:
        STATE["house"].rename_room(old, new)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("house_page"))
    STATE["undo"].record("rename_room", {"old": old, "new": new}, "Rename %s → %s" % (old, new))
    save()
    flash("Room renamed to '%s'." % new, "success")
    return redirect(url_for("house_page"))


@app.route("/house/appliance/add", methods=["POST"])
def appliance_add():
    room = request.form.get("room", "")
    appliance, errors = _appliance_from_form(request.form, room)
    if errors:
        for e in errors:
            flash(e, "error")
        return redirect(url_for("house_page"))
    try:
        STATE["house"].add_appliance(appliance)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("house_page"))
    STATE["undo"].record("add_appliance", {"room": room, "name": appliance.name}, "Add %s" % appliance.name)
    save()
    flash("%s %s added to %s." % (appliance.icon, appliance.name, room), "success")
    return redirect(url_for("house_page"))


@app.route("/house/appliance/edit", methods=["POST"])
def appliance_edit():
    room = request.form.get("room", "")
    old_name = request.form.get("old_name", "")
    appliance, errors = _appliance_from_form(request.form, room)
    if errors:
        for e in errors:
            flash(e, "error")
        return redirect(url_for("house_page"))
    try:
        old = STATE["house"].replace_appliance(room, old_name, appliance)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("house_page"))
    STATE["undo"].record("edit_appliance", {"room": room, "new_name": appliance.name, "old": old.to_dict()},
                         "Edit %s" % old_name)
    save()
    flash("%s updated." % appliance.name, "success")
    return redirect(url_for("house_page"))


@app.route("/house/appliance/delete", methods=["POST"])
def appliance_delete():
    room = request.form.get("room", "")
    name = request.form.get("old_name") or request.form.get("name", "")
    try:
        index, old = STATE["house"].remove_appliance(room, name)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("house_page"))
    STATE["undo"].record("remove_appliance", {"index": index, "appliance": old.to_dict()}, "Delete %s" % name)
    save()
    flash("%s removed from %s." % (name, room), "info")
    return redirect(url_for("house_page"))


@app.route("/undo", methods=["POST"])
def undo():
    label = STATE["undo"].undo(STATE["house"], STATE["settings"])
    if label is None:
        flash("Nothing to undo.", "info")
    else:
        save()
        flash("Undone: %s" % label, "success")
    return redirect(request.form.get("next") or request.referrer or url_for("house_page"))


@app.route("/demo/load", methods=["POST"])
def load_demo():
    old_house = STATE["house"].to_dict()
    old_settings = STATE["settings"].to_dict()
    house, settings = load_sample()
    STATE["house"].name = house.name
    STATE["house"].tree = house.tree
    STATE["settings"].load_from(settings.to_dict())
    STATE["undo"].record("load_house", {"old_house": old_house, "old_settings": old_settings}, "Load demo house")
    save()
    flash("Demo house loaded: 5 rooms, 14 appliances, cuts at 8–10, 14–16 and 20–22.", "success")
    return redirect(request.form.get("next") or url_for("house_page"))


# ---------------------------------------------------------------- schedule

def ring_segments(sched, now_hour):
    """Geometry for the 24-segment SVG clock (centre 200,200)."""
    segments = []
    outer, inner = 180, 118
    for slot in sched.slots():
        a0 = math.radians(slot.hour * 15 - 90 + 0.9)
        a1 = math.radians((slot.hour + 1) * 15 - 90 - 0.9)
        p = [
            (200 + outer * math.cos(a0), 200 + outer * math.sin(a0)),
            (200 + outer * math.cos(a1), 200 + outer * math.sin(a1)),
            (200 + inner * math.cos(a1), 200 + inner * math.sin(a1)),
            (200 + inner * math.cos(a0), 200 + inner * math.sin(a0)),
        ]
        d = "M%.1f %.1f A%d %d 0 0 1 %.1f %.1f L%.1f %.1f A%d %d 0 0 0 %.1f %.1f Z" % (
            p[0][0], p[0][1], outer, outer, p[1][0], p[1][1], p[2][0], p[2][1], inner, inner, p[3][0], p[3][1])
        mid = math.radians(slot.hour * 15 - 90 + 7.5)
        segments.append({
            "hour": slot.hour, "cut": not slot.grid_on, "d": d, "now": slot.hour == now_hour,
            "lx": 200 + 199 * math.cos(mid), "ly": 200 + 199 * math.sin(mid),
            "nx": 200 + 102 * math.cos(mid), "ny": 200 + 102 * math.sin(mid),
        })
    return segments


@app.route("/schedule")
def schedule_page():
    hour, minute = now_hm()
    sched = schedule()
    return render_template("schedule.html", active="schedule", settings=STATE["settings"],
                           segments=ring_segments(sched, hour), next_cut=next_cut_info(hour, minute),
                           cut_ranges=sched.cut_ranges(), cut_count=len(sched.cut_hours()),
                           now_label=pretty_hour(hour, minute), now_hour=hour)


@app.route("/schedule/settings", methods=["POST"])
def schedule_settings():
    clean, errors = validate_settings_input(request.form)
    if errors:
        for e in errors:
            flash(e, "error")
        return redirect(url_for("schedule_page"))
    settings = STATE["settings"]
    old = settings.to_dict()
    settings.battery_wh = int(clean["battery_wh"])
    settings.battery_start_percent = clean["battery_start_percent"]
    settings.inverter_max_w = int(clean["inverter_max_w"])
    settings.solar_panel_w = int(clean["solar_panel_w"])
    settings.grid_charge_rate_w = int(clean["grid_charge_rate_w"])
    settings.unit_price_pkr = clean["unit_price_pkr"]
    settings.weather = clean["weather"]
    if settings.to_dict() != old:
        STATE["undo"].record("settings", {"old": old}, "Change settings")
        save()
        flash("Settings saved. Your plan has been updated.", "success")
    return redirect(url_for("schedule_page"))


@app.route("/schedule/toggle", methods=["POST"])
def schedule_toggle():
    hour = request.form.get("hour", type=int)
    if hour is None and request.is_json:
        hour = (request.get_json(silent=True) or {}).get("hour")
    if not isinstance(hour, int) or not 0 <= hour <= 23:
        if request.is_json:
            return jsonify({"ok": False, "error": "Hour must be 0–23."}), 400
        flash("Hour must be 0–23.", "error")
        return redirect(url_for("schedule_page"))
    settings = STATE["settings"]
    old = settings.to_dict()
    sched = Schedule(settings.cuts)
    now_cut = sched.toggle_cut(hour)
    settings.cuts = sched.cut_ranges()
    label = "%s cut at %02d:00" % ("Add" if now_cut else "Remove", hour)
    STATE["undo"].record("settings", {"old": old}, label)
    save()
    if request.is_json:
        return jsonify({"ok": True, "hour": hour, "cut": now_cut, "cuts": settings.cuts})
    return redirect(url_for("schedule_page"))


@app.route("/schedule/clear", methods=["POST"])
def schedule_clear():
    settings = STATE["settings"]
    if settings.cuts:
        STATE["undo"].record("settings", {"old": settings.to_dict()}, "Clear all cuts")
        settings.cuts = []
        save()
        flash("All cuts cleared.", "info")
    return redirect(url_for("schedule_page"))


# ---------------------------------------------------------------- dashboard / compare

@app.route("/dashboard")
def dashboard():
    hour, minute = now_hm()
    result = plans()
    smart = result["smart"]
    slot = smart["hours"][hour]
    nc = next_cut_info(hour, minute)

    source_text = {"grid": "On grid power", "solar": "Running on solar", "battery": "On battery",
                   "off": "Power is off"}[slot["source"]]
    status_line = source_text
    if not slot["grid_on"]:
        cut_end = hour + slot.get("remaining_cut_hours", 1)
        status_line += " · grid back at %s" % pretty_hour(cut_end)
    elif nc:
        status_line += " · next cut %s (in %s)" % (nc["pretty"], nc["in_text"])

    appliances = []
    for a in smart["appliances"]:
        st = slot["statuses"][a["key"]]
        appliances.append(dict(a, state=st["state"], reason=st["reason"]))

    startup = None
    for s in smart["startups"]:
        if s["hour"] >= hour:
            startup = s
            break
    if startup is None and smart["startups"]:
        startup = smart["startups"][0]

    return render_template("dashboard.html", active="dashboard", plan=smart, slot=slot, hour=hour,
                           minute=minute, status_line=status_line, appliances=appliances,
                           startup=startup, compare=result["compare"], next_cut=nc,
                           settings=STATE["settings"], now_label=pretty_hour(hour, minute))


@app.route("/compare")
def compare():
    result = plans()
    return render_template("compare.html", active="compare", normal=result["normal"], smart=result["smart"],
                           compare=result["compare"], settings=STATE["settings"])


# ---------------------------------------------------------------- history

@app.route("/history")
def history_page():
    history = STATE["history"]
    move = request.args.get("move")
    date = request.args.get("date", "").strip()
    search = None
    if move == "prev":
        history.go_previous()
    elif move == "next":
        history.go_next()
    elif move == "latest":
        history.go_latest()
    if date:
        found, checked, dates = history.find_by_date(date)
        search = {"date": date, "found": found, "checked": checked, "dates": dates}
        if not found:
            flash("No saved day for %s. Try a date between %s and %s." % (
                date, dates[0] if dates else "-", dates[-1] if dates else "-"), "error")
    return render_template("history.html", active="history", day=history.current(),
                           position=history.position(), total=len(history), dates=history.dates(),
                           has_prev=history.has_previous(), has_next=history.has_next(), search=search)


@app.route("/history/save-today", methods=["POST"])
def history_save_today():
    from core.history import summarise_day
    today = datetime.date.today().isoformat()
    STATE["history"].add_day(summarise_day(today, STATE["settings"], plans()))
    STATE["history"].go_to(today)
    STATE["history"].save(HISTORY_FILE)
    flash("Today's plan saved to history.", "success")
    return redirect(url_for("history_page"))


@app.route("/history/regenerate", methods=["POST"])
def history_regenerate():
    STATE["history"] = generate_sample_history(STATE["house"], STATE["settings"])
    STATE["history"].save(HISTORY_FILE)
    flash("7 sample days re-planned with your current house.", "success")
    return redirect(url_for("history_page"))


# ---------------------------------------------------------------- under the hood

def tree_layout(house):
    """Positions for the House → Room → Appliance SVG diagram."""
    rooms = house.tree.root.children
    col_w = 172
    width = max(560, col_w * max(1, len(rooms)))
    nodes, links = [], []
    root = {"x": width / 2, "y": 34, "label": "🏠 " + house.name, "sub": "%d W" % house.total_watts(), "kind": "root"}
    nodes.append(root)
    max_apps = 0
    for i in range(len(rooms)):
        room = rooms[i]
        x = col_w * i + col_w / 2 + (width - col_w * len(rooms)) / 2
        nodes.append({"x": x, "y": 124, "label": room.name, "sub": "%d W" % house.tree.total("watts", room), "kind": "room"})
        links.append((root["x"], root["y"] + 20, x, 104))
        max_apps = max(max_apps, len(room.children))
        for j in range(len(room.children)):
            app_node = room.children[j]
            y = 200 + j * 46
            a = app_node.data["appliance"]
            nodes.append({"x": x, "y": y, "label": "%s %s" % (a.icon, a.name), "sub": "%d W" % a.watts, "kind": "leaf"})
            links.append((x, y - 46 + 20 if j else 144, x, y - 16))
    height = 230 + max(0, max_apps - 1) * 46 + 20
    return {"width": width, "height": height, "nodes": nodes, "links": links}


@app.route("/under-the-hood")
def under_the_hood():
    hour, minute = now_hm()
    house = STATE["house"]
    result = plans()
    smart = result["smart"]
    sched = schedule()

    # Priority queue: the first cut hour from now (wrapping round the ring).
    cut_hours = sched.cut_hours()
    pq_hour = None
    for step in range(24):
        h = (hour + step) % 24
        if h in cut_hours:
            pq_hour = h
            break
    pq_rows, pq_budget = [], None
    if pq_hour is not None:
        pq = PriorityQueue()
        for a in house.all_appliances():
            if a.wants(pq_hour):
                pq.enqueue(a, a.priority, a.watts)
        decisions = {}
        for d in smart["hours"][pq_hour].get("decisions", []):
            decisions[(d["room"], d["name"])] = d["decision"]
        for a, priority, watts in pq.entries():
            pq_rows.append({"name": a.name, "room": a.room, "icon": a.icon, "priority": priority,
                            "watts": watts, "decision": decisions.get((a.room, a.name), "")})
        pq_budget = smart["hours"][pq_hour].get("budget_w")

    startup = smart["startups"][0] if smart["startups"] else None
    for s in smart["startups"]:
        if s["hour"] >= hour:
            startup = s
            break

    nc = next_cut_info(hour, minute)
    history = STATE["history"]
    current_day = history.current()

    ring = []
    for slot in sched.slots():
        angle = math.radians(slot.hour * 15 - 90)
        ring.append({"hour": slot.hour, "cut": not slot.grid_on,
                     "x": 170 + 140 * math.cos(angle), "y": 170 + 140 * math.sin(angle),
                     "source": smart["hours"][slot.hour]["source"],
                     "battery": smart["hours"][slot.hour]["battery_percent_end"]})

    return render_template(
        "under_the_hood.html", active="hood", tree=tree_layout(house), ring=ring, hour=hour,
        pq_rows=pq_rows, pq_hour=pq_hour, pq_budget=pq_budget, startup=startup,
        undo_labels=STATE["undo"].labels(), next_cut=nc, events=smart["events"],
        history_dates=history.dates(), current_date=current_day["date"] if current_day else None,
        remaining=sched.remaining_cut_hours(pq_hour) if pq_hour is not None else 0,
        node_count=house.tree.count(),
    )


# ---------------------------------------------------------------- JSON APIs

@app.route("/api/plan")
def api_plan():
    smart = plans()["smart"]
    return jsonify({
        "labels": ["%02d:00" % h for h in range(24)],
        "battery_percent": smart["battery_percent"],
        "battery_start_percent": smart["battery_start_percent"],
        "sources": smart["sources"],
        "solar_w": [h["solar_w"] for h in smart["hours"]],
        "load_w": [h["load_w"] for h in smart["hours"]],
        "events": smart["events"],
        "startups": smart["startups"],
    })


@app.route("/api/compare")
def api_compare():
    result = plans()
    normal, smart = result["normal"], result["smart"]
    essentials = [a for a in smart["appliances"] if a["priority"] <= 2]
    normal_by_key = {}
    for a in normal["appliances"]:
        normal_by_key[a["key"]] = a
    return jsonify({
        "labels": ["%02d:00" % h for h in range(24)],
        "normal_battery": normal["battery_percent"],
        "smart_battery": smart["battery_percent"],
        "start_percent": smart["battery_start_percent"],
        "cut_hours": schedule().cut_hours(),
        "essential_labels": ["%s %s" % (a["icon"], a["name"]) + (" (%s)" % a["room"]) for a in essentials],
        "essential_wanted": [a["hours_wanted"] for a in essentials],
        "essential_normal": [normal_by_key[a["key"]]["hours_ran"] for a in essentials],
        "essential_smart": [a["hours_ran"] for a in essentials],
        "compare": result["compare"],
    })


@app.route("/api/history")
def api_history():
    days = STATE["history"].to_list()
    return jsonify({
        "dates": [d["date"] for d in days],
        "smart_essential": [d["smart"]["essential_served"] for d in days],
        "normal_essential": [d["normal"]["essential_served"] for d in days],
        "wanted": [d["essential_wanted"] for d in days],
        "weather": [d["weather"] for d in days],
        "days": days,
    })


@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", active=None, code=404,
                           message="That page doesn't exist."), 404


@app.errorhandler(500)
def server_error(_error):
    return render_template("error.html", active=None, code=500,
                           message="Something went wrong. Your data is safe — try going back."), 500


if __name__ == "__main__":
    app.run(debug=True)
