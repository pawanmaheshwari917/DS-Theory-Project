"""Console demos.

    python demo.py models   -> house tree + 24-hour ring (Phase 2)
    python demo.py plan     -> smart vs normal plan, hour by hour (Phase 3)
"""

import sys

from core.storage import load_sample
from core.schedule import Schedule


def demo_models():
    house, settings = load_sample()
    print("\n".join(house.tree_lines()))
    print()
    schedule = Schedule(settings.cuts)
    print("24-hour ring (circular linked list):")
    print("\n".join(schedule.ring_lines()))
    info = schedule.next_cut(10)
    print("\nAt 10:00 the next cut starts at %02d:00 (in %d h) — binary search checked indexes %s of %s"
          % (info["start"], info["hours_away"], info["checked"], info["starts"]))
    print("Cut hours left from 20:00: %d" % schedule.remaining_cut_hours(20))


def demo_plan():
    from core.planner import make_plans
    house, settings = load_sample()
    result = make_plans(house, settings)
    for key in ["normal", "smart"]:
        plan = result[key]
        print("\n=== %s PLAN ===" % key.upper())
        print("hour  src      solar  load  battery  on")
        for h in plan["hours"]:
            print("%02d:00 %-8s %5d %5d  %5.1f%%  %s" % (
                h["hour"], h["source"], h["solar_w"], h["load_w"], h["battery_percent_end"],
                ", ".join(h["on"]) if h["on"] else "-"))
        print("Battery dies at: %s" % (plan["battery_death_time"] or "never"))
        print("Essential hours served: %.2f / %d" % (plan["essential_served"], plan["essential_wanted"]))
        print("Grid: %.2f kWh  ->  Rs %.0f" % (plan["grid_kwh"], plan["bill_pkr"]))
        for event in plan["events"]:
            print("  • %02d:%02d %s" % (event["hour"], event["minute"], event["text"]))
    print("\n=== COMPARISON ===")
    for line in result["compare"]["headlines"]:
        print(" * " + line)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "models"
    if what == "plan":
        demo_plan()
    else:
        demo_models()
