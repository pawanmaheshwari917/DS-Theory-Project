# BUILD.md — PowerPlan: Smart Load-Shedding & Solar Planner

> **For Claude CLI:** This file is the complete build plan. Work **one phase at a time**.
> After finishing a phase: run its checks, print a short summary, list 5 viva questions
> about what you just built (with short answers), and then **STOP and wait** for me to
> type `continue` before starting the next phase. Never skip ahead.

---

## 0. Project Summary

**PowerPlan** plans which home appliances should run during load-shedding so that
essential appliances (fridge, fan, router, lights) never stop, and the UPS/solar battery
is never wasted.

**One-line pitch:** *"It turns your load-shedding schedule, battery and appliances into a
smart 24-hour power plan, and warns you before the battery dies."*

This is a **3rd-semester Data Structures project**. The data structures are the heart of
the project and must be **written by hand as our own Python classes**.

### Tech stack
| Layer | Choice | Why |
|---|---|---|
| Language | Python 3.10+ | Course language |
| Data structures | Own classes in `ds/` | Course requirement |
| Web server | Flask | Simple, full control over design |
| Frontend | HTML (Jinja templates) + CSS + vanilla JS | Needed to match the theme exactly |
| Charts | Chart.js (saved locally in `static/js/`) | Works offline during viva |
| Storage | JSON files in `data/` | No database needed |
| Tests | `pytest` | Prove the DS classes work |

---

## 1. Global Rules (apply to every phase)

1. **Own data structures only.** Inside `ds/` and `core/`, do NOT use `collections.deque`,
   `heapq`, `queue.Queue`, `bisect`, or Python lists *as* a stack/queue. Use our classes.
   Plain Python lists are allowed only as simple **arrays** (fixed data, the binary-search
   array, the children of a tree node, template data).
2. **Student-level code.** Simple, readable Python. No advanced tricks (no metaclasses,
   no complex decorators, no one-line clever code). Clear variable names.
3. **Comment for learning.** Every DS class gets a docstring explaining: what it is, a
   real-life example, and the Big-O of each method. Example: `# push: O(1) — we only change the top pointer`.
4. **Every DS method has a test** in `tests/`.
5. **Theme first.** Before writing any HTML/CSS, look at every image in `theme/` and
   follow Section 3 (Design System). The UI must closely match those images.
6. **Offline-ready.** No CDN at runtime. Download Chart.js and the fonts once into
   `static/` (or use system-font fallbacks if download is not possible).
7. **Do not copy** logos, brand names, or placeholder text from the theme images —
   copy the **style** (glass cards, gradients, blobs, layout), not the content.
8. Keep `requirements.txt` minimal: `flask`, `pytest`.

### Learning mode (optional)
`LEARNING_MODE = OFF`
If I change this to `ON`, then in **Phase 1** do not write the DS method bodies. Create the
files with method signatures, docstrings and `# TODO` comments, explain each method in
simple words, and then review the code I write.

---

## 2. Folder Structure

```
powerplan/
├── BUILD.md
├── README.md
├── requirements.txt
├── app.py                     # Flask app + routes
├── theme/                     # Design reference images (provided by me)
├── ds/                        # OUR data structures
│   ├── __init__.py
│   ├── node.py                # Node classes (single, double, tree)
│   ├── stack.py
│   ├── queue.py
│   ├── singly_linked_list.py
│   ├── doubly_linked_list.py
│   ├── circular_linked_list.py
│   ├── priority_queue.py      # sorted linked list based
│   ├── tree.py                # general tree (House → Room → Appliance)
│   └── binary_search.py
├── core/                      # Project logic built on top of ds/
│   ├── __init__.py
│   ├── appliance.py
│   ├── house.py
│   ├── schedule.py            # 24h circular schedule + load-shedding cuts
│   ├── solar.py
│   ├── planner.py             # Smart plan + Normal plan engine
│   ├── bill.py
│   ├── history.py             # day-by-day history (doubly linked list)
│   ├── undo.py                # undo manager (stack)
│   └── storage.py             # JSON save/load
├── data/
│   ├── sample_house.json
│   └── history.json
├── templates/
│   ├── base.html
│   ├── landing.html
│   ├── house.html
│   ├── schedule.html
│   ├── dashboard.html
│   ├── compare.html
│   ├── history.html
│   └── under_the_hood.html
├── static/
│   ├── css/theme.css
│   ├── js/app.js
│   ├── js/chart.min.js
│   └── fonts/
├── tests/
│   ├── test_stack.py
│   ├── test_queue.py
│   ├── test_linked_lists.py
│   ├── test_priority_queue.py
│   ├── test_tree.py
│   ├── test_binary_search.py
│   └── test_planner.py
└── docs/
    ├── design-notes.md
    ├── data-structures.md
    ├── viva-questions.md
    └── report-outline.md
```

---

## 3. Design System (match the images in `theme/`)

The theme images show a **soft glassmorphism** style: a light lavender background, big
blurred colourful gradient orbs behind frosted-glass panels, rounded pill buttons, a slim
icon sidebar, bold headlines with one gradient word, a bento-style card grid, and floating
3D-looking shapes.

### 3.1 Colours (CSS variables in `theme.css`)
Extract exact values from the images in Phase 0 and write them in `docs/design-notes.md`.
Starting values:
```css
--bg:            #ECE6FA;   /* soft lavender page background */
--bg-dark:       #5E6472;   /* slate panel option (bento image) */
--glass:         rgba(255,255,255,0.35);
--glass-strong:  rgba(255,255,255,0.55);
--glass-border:  rgba(255,255,255,0.65);
--text:          #1E1B3A;   /* deep navy headings */
--text-soft:     #5B5875;
--navy-btn:      #22203F;   /* dark pill button */
--purple:        #8B6CFF;
--violet:        #6A4CFF;
--pink:          #FF4FD8;
--orange:        #FF8A3D;
--yellow:        #FFD43B;
--teal:          #2EE6C5;
--grad-hero:     linear-gradient(90deg, #6A4CFF, #E0457B);   /* gradient headline word */
--grad-orb-1:    radial-gradient(circle at 30% 30%, #FF7AD9, #FF2E93);
--grad-orb-2:    radial-gradient(circle at 30% 30%, #FFE066, #FF8A3D);
--grad-orb-3:    radial-gradient(circle at 30% 30%, #B79CFF, #6A4CFF);
--radius-xl: 32px;  --radius-lg: 24px;  --radius-pill: 999px;
--shadow-glass: 0 20px 60px rgba(80, 50, 160, 0.18);
```
Status colours for power sources: **Grid** = teal, **Solar** = yellow/orange,
**Battery** = purple/pink, **Off** = slate grey.

### 3.2 Typography
- Font: **Poppins** (fallback: `"Segoe UI", system-ui, sans-serif`).
- Hero headline: 56–64px, weight 700, tight line-height (1.05), one word with `--grad-hero`
  as text gradient (`background-clip: text`).
- Small uppercase eyebrow text above headlines ("DO MORE WITH US!" style) → e.g.
  "BEAT LOAD-SHEDDING".
- Body: 15–16px, `--text-soft`.

### 3.3 Components
| Component | Style |
|---|---|
| **Glass panel** | `background: var(--glass); backdrop-filter: blur(24px) saturate(160%); border: 1px solid var(--glass-border); border-radius: var(--radius-xl); box-shadow: var(--shadow-glass);` |
| **Background orbs** | 3–5 absolutely positioned circles (300–600px) with orb gradients and `filter: blur(0–40px)`, partly hidden behind the glass panel, slow floating animation |
| **Sidebar** | Slim vertical glass strip on the left, round icon buttons (Home, House, Schedule, Dashboard, History, Under the Hood), active item = larger white circle with shadow |
| **Top bar** | Logo + name left; glass search pill; **dark navy pill** button + **purple pill** button on the right |
| **Buttons** | Pill-shaped. Primary = navy; secondary = purple; ghost = glass with border |
| **Inputs** | Glass pill inputs, soft inner border, placeholder in soft grey |
| **Bento cards** | Grid of rounded cards of different sizes (one big hero card, tall side card, small cards), each with a gradient or glass fill |
| **3D shapes** | Pure CSS/SVG: glossy spheres (radial gradients + highlight), torus/rings, a floating battery icon, a sun, a plug. Gentle `float` keyframe animation |
| **Floating mini cards** | Small glass cards overlapping the hero (e.g. "🔋 Battery 78%", "⚡ Next cut 2:00 PM") like the floating app icons/chat cards in the images |
| **Stats row** | Big numbers ("24h", "6 cuts", "38% longer") with small labels, separated by thin lines |
| **Charts** | Chart.js with transparent background, rounded bars, gradient fills matching the palette |

### 3.4 Motion
- Orbs float slowly (`20s` loop). Floating cards bob (`6s`).
- Cards lift slightly on hover (`translateY(-4px)` + stronger shadow).
- Page sections fade/slide in on load (CSS only).
- Respect `prefers-reduced-motion`.

### 3.5 Responsive
Desktop first (the viva is on a laptop). Must still look tidy at 1366×768 and 1920×1080;
stack the grid into one column below 900px.

---

## 4. Data Structures → Feature Map

| Data structure (file) | Used for |
|---|---|
| **General Tree** (`ds/tree.py`) | House → Rooms → Appliances. Total watts of a room = recursive sum |
| **Circular Linked List** (`ds/circular_linked_list.py`) | 24 hourly slots (0 → 23 → back to 0). Each node = one hour: power source, solar watts, appliances on |
| **Queue** (`ds/queue.py`) | **Startup queue**: when power returns, appliances switch on one by one (avoids a power surge) |
| **Priority Queue** (`ds/priority_queue.py`, sorted singly linked list) | During a cut, appliances are served by priority: Essential → High → Medium → Low → Luxury |
| **Stack** (`ds/stack.py`) | Undo the last change (add/remove appliance, edit schedule) |
| **Doubly Linked List** (`ds/doubly_linked_list.py`) | Day-by-day history: Previous day ⟵ ⟶ Next day |
| **Singly Linked List** (`ds/singly_linked_list.py`) | Warning/event log of a plan in time order; base of the priority queue |
| **Binary Search** (`ds/binary_search.py`) | "When is the next power cut?" on a sorted array of cut start times; find a day in history by date |
| **Array** | Solar curve values per hour, list of sorted cut times |

---

## 5. Core Logic (the "brain")

### 5.1 Appliance
Fields: `name, room, watts, priority (1=Essential … 5=Luxury), wanted_hours (list of hour ranges, e.g. [(0,24)] or [(13,17)]), icon (emoji)`.

### 5.2 Settings
`battery_wh, battery_start_percent, inverter_max_w, solar_panel_w, weather (sunny/cloudy), grid_charge_rate_w, unit_price_pkr, cuts (list of (start_hour, end_hour))`.
The unit price is a **user input** (no hard-coded tariffs).

### 5.3 Solar model (array)
`solar_w(hour) = solar_panel_w × factor[hour] × (1.0 if sunny else 0.4)` with
factors: 6→0.10, 7→0.25, 8→0.45, 9→0.65, 10→0.80, 11→0.95, 12→1.00, 13→0.95, 14→0.85,
15→0.65, 16→0.45, 17→0.20, 18→0.05, other hours → 0.

### 5.4 Smart plan (walk the circular list for 24 nodes)
For each hour node:
- **Grid ON:** all wanted appliances run on grid. Battery charges from solar + grid charge
  rate (up to capacity). If the previous hour was a cut, put wanted appliances into the
  **startup queue** (by priority) and record the startup order.
- **Cut:**
  1. Count remaining cut hours `r` by walking forward in the circular list.
  2. `budget = solar_w(hour) + battery_wh_now / r`, capped by `inverter_max_w`.
  3. Insert all wanted appliances into the **priority queue**.
  4. Dequeue one by one; switch on if it fits in the budget; otherwise mark it
     *skipped* with a reason ("saving battery for 2 more cut hours").
  5. Subtract the used energy from the battery (minus solar).
- Log warnings in the event list (e.g. "Battery below 20% at 15:00").

### 5.5 Normal plan (for comparison)
Same day, but no priorities: run every wanted appliance (up to the inverter limit) until
the battery hits 0%, then everything is off. Calculate the **exact minute** the battery dies
(fraction of the hour).

### 5.6 Results
For each plan: hours each appliance ran, essential hours served vs wanted, battery % per
hour, battery death time (if any), grid units used (kWh), estimated bill in PKR, and the
event log. **Comparison**: e.g. "Smart plan keeps essentials running 2.5 h longer" and
"Battery lasts until 16:00 instead of 14:40".

---

## 6. Phases

### Phase 0 — Setup & Design Study
**Goal:** Project skeleton and a written design reference.
- Create the folder structure from Section 2 (empty files with a one-line docstring).
- Create `requirements.txt`, a virtual-env note in `README.md`, and a minimal `app.py`
  that serves "PowerPlan is running".
- **Open and study every image in `theme/`.** Write `docs/design-notes.md`: colour hex
  values, fonts, radius, shadows, layout patterns, components seen in each image, and
  how each one maps to a PowerPlan page.
- Download Chart.js and the Poppins font into `static/` (if not possible, note it and use
  fallbacks).

**Done when:** `python app.py` runs; `docs/design-notes.md` is complete.

---

### Phase 1 — Data Structures (`ds/`)
**Goal:** All DS classes, fully tested.
- `node.py`: `Node`, `DNode`, `TreeNode`.
- `stack.py`: `push, pop, peek, is_empty, size, to_list` (linked-list based).
- `queue.py`: `enqueue, dequeue, front, is_empty, size, to_list` (linked-list, head+tail, O(1)).
- `singly_linked_list.py`: `append, prepend, insert_after, remove, find, to_list, __len__, __iter__`.
- `doubly_linked_list.py`: same as above + `prev/next` navigation, `remove_node` O(1).
- `circular_linked_list.py`: `append, get(index), walk(start, steps)`, loop safety.
- `priority_queue.py`: sorted singly linked list; `enqueue(item, priority)` O(n), `dequeue` O(1); ties broken by lower watts first.
- `tree.py`: `add_child, remove_child, find(name), traverse (preorder), total(attr)` recursive.
- `binary_search.py`: `binary_search(arr, target)` and `next_greater(arr, target)` — iterative, with a step counter for the Under-the-Hood page.
- Tests for every method, including empty-structure edge cases.

**Done when:** `pytest` passes 100%. Print a table: class → methods → Big-O.

---

### Phase 2 — Core Models (`core/`)
**Goal:** The house, the schedule and storage.
- `appliance.py`, `house.py` (House built on our Tree: add/remove room, add/remove appliance, room watts, all appliances).
- `schedule.py`: builds the 24-node circular list; marks grid/cut per hour; `next_cut(hour)` via binary search; `remaining_cut_hours(hour)` by walking the list.
- `solar.py`: solar curve from Section 5.3.
- `undo.py`: UndoManager with our Stack (stores action + data needed to reverse it).
- `storage.py`: save/load house + settings to JSON.
- `data/sample_house.json`: realistic Pakistani home — Bedroom (fan 80W, LED 15W, phone charger 10W), Lounge (fan 80W, LED TV 100W, router 12W, lights 30W), Kitchen (fridge 150W, LED 15W), Master Bedroom (AC inverter 1200W, fan 80W), Utility (iron 1000W, washing machine 500W, water pump 750W). Cuts: 08–10, 14–16, 20–22. Battery 2400 Wh, inverter 2000 W, solar 1500 W.

**Done when:** Tests for house/schedule/undo pass; a console script prints the house tree and the 24-hour ring.

---

### Phase 3 — Planner Engine
**Goal:** Smart plan, normal plan, comparison, bill.
- Implement Section 5.4–5.6 in `core/planner.py` and `core/bill.py`.
- Return a clean result dict that the frontend can turn into charts.
- `core/history.py`: DoublyLinkedList of day results; generate 7 sample days (different weather and cut times); binary search by date.
- `tests/test_planner.py`: essentials are always served first; battery never goes below 0; smart plan ≥ normal plan for essential hours; startup queue order is correct.
- Console demo: print both plans hour by hour and the comparison.

**Done when:** All tests pass and the console demo shows smart plan beating normal plan.

---

### Phase 4 — Theme & Layout (`base.html`, `theme.css`, `landing.html`)
**Goal:** The design system from Section 3, matching `theme/` images.
- `theme.css`: variables, glass panel, orbs, sidebar, top bar, buttons, inputs, bento grid, floating cards, 3D CSS shapes, animations, responsive rules.
- `base.html`: background orbs + main glass panel + left icon sidebar + top bar (logo "PowerPlan", search pill, navy "Dashboard" pill, purple "Get Started" pill).
- `landing.html` (inspired by image 1 + 2): eyebrow "BEAT LOAD-SHEDDING", headline "Never lose power to **load-shedding**" (gradient word), short description, glass pill input "Enter battery size (Wh)" + navy "Plan My Day" button, stats row (24h plan · 5 priority levels · up to X% longer backup), right side: 3D CSS battery/sun/sphere composition with floating glass mini cards ("🔋 Battery 78%", "⚡ Next cut 2:00 PM", "❄️ AC paused to save power").

**Done when:** Landing page side-by-side with the theme images looks like the same design family. Take a screenshot if a tool is available and compare.

---

### Phase 5 — App Pages
**Goal:** All screens working with real data.
1. **House** (`/house`): tree view of rooms → appliances as glass cards with emoji icons, watts and a priority badge; add/edit/delete forms; room total watts; **Undo** button (stack) with "last action" label.
2. **Schedule** (`/schedule`): a **24-segment circular clock ring** (SVG) showing grid/cut hours — clicking a segment toggles a cut (visual proof of the circular linked list); battery, inverter, solar, weather and unit price inputs; "Next cut in 1h 20m" badge (binary search).
3. **Dashboard** (`/dashboard`, bento layout like image 3):
   - Big hero card: battery % now + status text ("On battery · lasts until 4:00 PM").
   - 24-hour timeline bar coloured by source (grid/solar/battery/off).
   - Battery % line chart for the day (Chart.js, gradient fill).
   - Warnings card (event log).
   - Appliance cards: ON/OFF/PAUSED per hour with the reason.
   - "Startup order when power returns" card (queue visual: boxes with arrows).
4. **Compare** (`/compare`): normal vs smart side by side — battery line chart with two lines, essential hours bar chart, battery death time, kWh and PKR bill, headline result ("Smart plan keeps your fridge & fans on 2.5 hours longer").
5. **History** (`/history`): one day per card with ◀ Previous / Next ▶ (doubly linked list); search by date (binary search).
6. **Under the Hood** (`/under-the-hood`): live view of the data structures for the viva — house tree diagram, the 24-node ring with a moving pointer, current queue and priority queue contents as boxes with arrows, undo stack as stacked cards, binary search steps ("checked index 3 → 1 → 2, found in 3 steps"). Each with a one-line Big-O note.
- Use `/api/plan`, `/api/compare`, `/api/history` JSON endpoints for charts.

**Done when:** Every page works end to end with the sample house, and the design matches Section 3.

---

### Phase 6 — Polish & Quality
- Empty states (no appliances yet), form validation with friendly messages, no crashes on bad input.
- Smooth animations, hover states, focus outlines, consistent spacing.
- Load sample data with one button ("Load demo house").
- Check at 1366×768 and 1920×1080.
- Run all tests; fix every warning in the console.

**Done when:** A full demo (landing → house → schedule → dashboard → compare → under the hood) runs with no errors.

---

### Phase 7 — Documentation & Viva Prep
- `README.md`: what it is, screenshots, how to install and run, folder structure.
- `docs/data-structures.md`: each DS — what, why we chose it here, Big-O table, alternative we did not choose and why (e.g. "array vs linked list for the queue").
- `docs/viva-questions.md`: 30 likely viva questions with short simple answers.
- `docs/report-outline.md`: report sections (Introduction, Problem, Objectives, DS used, Algorithms, Screens, Testing, Results, Limitations, Future Work).
- **Demo script** (in README): a 3-minute presentation flow ending on the Compare page.

**Done when:** I can present and answer questions using only these docs.

---

## 7. Final Checklist
- [ ] All DS classes are our own and tested
- [ ] No banned built-ins in `ds/` or `core/`
- [ ] Smart plan beats normal plan in the demo
- [ ] UI matches the `theme/` images (glass, orbs, gradients, pills, bento)
- [ ] Works offline
- [ ] Docs + viva questions complete
