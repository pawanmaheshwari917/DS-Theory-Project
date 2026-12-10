# Report Outline: PowerPlan

Suggested length: 15–20 pages. Screenshots are in `docs/screenshots/`.

## 1. Introduction
- Load-shedding in Pakistan: several planned cuts per day; many homes rely on a UPS/inverter battery and rooftop solar.
- The everyday problem: the battery dies in the middle of a cut because heavy appliances drained it early.
- What PowerPlan is (one-line pitch) and who it is for.

## 2. Problem statement
- Given a load-shedding schedule, a battery (Wh), an inverter limit (W), solar panels (W) and a list of appliances with priorities and wanted hours,
  decide **which appliances run in each hour** so essentials never stop and the battery is not wasted.
- Constraints: battery ≥ 0, inverter limit, solar depends on the hour and weather.

## 3. Objectives
1. Model the house, the day and the battery with hand-written data structures.
2. Produce a smart 24-hour plan and compare it with a normal plan.
3. Warn the user before the battery runs out and show the exact time.
4. Present everything in a clear web UI, with a page that visualises the data structures.
5. Prove correctness with automated tests.

## 4. Data structures used
For each one: what it is, where it's used, why it fits, Big-O table, alternative considered (summarise `docs/data-structures.md`).
- General tree: House → Room → Appliance
- Circular linked list: 24-hour schedule
- Priority queue (sorted singly linked list): serving appliances during a cut
- Queue: startup order
- Stack: undo
- Doubly linked list: history
- Singly linked list: event log
- Binary search + arrays: next cut, find day, solar curve

## 5. Algorithms
- 5.1 Solar model (array lookup).
- 5.2 Smart plan: walk the ring; grid hour vs cut hour; `remaining_cut_hours` by walking forward; budget formula; priority-queue serving; battery update; warnings. Include pseudocode and a worked example (20:00, budget 1200 W, water pump paused).
- 5.3 Normal plan and the exact battery-death minute (`fraction = battery / drain`).
- 5.4 Startup queue (priority order → FIFO, 30 s apart).
- 5.5 Next cut with `next_greater` (wrap to tomorrow when −1).
- 5.6 Comparison metrics: essential hours, death time, kWh, PKR bill, startup surge.
- Complexity of one plan: 24 hours × n priority-queue inserts of O(n) each ⇒ O(24 · n²) worst case, which is instant for n ≈ 15.

## 6. System design
- Architecture diagram: `ds/` → `core/` → `app.py` (Flask) → Jinja templates + Chart.js.
- Data files (JSON) and the in-memory state; save after every change.
- Design system: glassmorphism theme taken from the reference images (see `docs/design-notes.md`).

## 7. Screens
One screenshot + 2–3 lines each: Landing, House, Schedule, Dashboard, Compare, History, Under the Hood.

## 8. Testing
- Tool: pytest, 165 tests.
- Unit tests for every DS method including empty cases.
- Core tests: house, schedule (midnight wrap, all-day cut), undo.
- Planner properties: essentials first, battery never < 0, smart ≥ normal over 11 scenarios, startup order.
- Web smoke tests: every page renders, bad input gives friendly messages, undo end to end.
- Rule check: no banned built-in structures in `ds/`/`core/`.
- Table: test file → what it proves → result.

## 9. Results
- Demo day: normal battery dies at 9:36 PM; smart never runs out; +1.6 essential hours; no 1772 W restart surge.
- 7-day history table (sunny/cloudy, different cut patterns): best gain ≈ 11 hours on the cloudy 8-hour-cut day.
- Charts from the Compare and History pages.

## 10. Limitations
- One-hour time steps (except the battery-death minute).
- Simple solar model (fixed curve × weather factor); no battery efficiency or ageing.
- Appliance power is constant (no fridge compressor cycling, no AC thermostat).
- Single user, local JSON storage.

## 11. Future work
- 15-minute time slots; real solar forecasts from weather data.
- Import cut schedules automatically from the utility's published timetable.
- Notifications on the phone before the battery gets low.
- Learning actual usage from a smart meter.
- A heap-based priority queue for very large homes or buildings.

## 12. Conclusion
- Choosing the right data structure for each job (circle for the day, priority queue for fairness under scarcity, stack for undo) makes the planner simple and correct.

## Appendix
- A: Big-O summary table.
- B: How to run (from README).
- C: Selected code listings (`priority_queue.py`, `planner._smart_cut_hour`).
