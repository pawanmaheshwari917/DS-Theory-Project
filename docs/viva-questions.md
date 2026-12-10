# Viva Questions: PowerPlan

Short, simple answers. Numbers refer to the demo house (`data/sample_house.json`).

## A. The project

**1. What does PowerPlan do, in one sentence?**
It turns your load-shedding schedule, battery and appliances into a 24-hour power plan that keeps essentials on and warns you before the battery dies.

**2. What is the difference between the smart plan and the normal plan?**
The normal plan runs everything until the battery is empty. The smart plan shares the battery across all remaining cut hours and serves appliances by priority.

**3. What result does the demo show?**
Normal plan: the battery dies at 9:36 PM. Smart plan: it never runs out (lowest 2%) and essentials run 1.6 hours longer. On the cloudy sample day the gain is about 11 hours.

**4. How is the battery budget for a cut hour calculated?**
`budget = min(solar_w + battery_wh / remaining_cut_hours, inverter_max_w)`. We spread what's left in the battery evenly over the cut hours still to come.

**5. How do you calculate the exact minute the battery dies in the normal plan?**
If the drain this hour (`load − solar`) is more than what's left, the fraction of the hour = `battery_left / drain`. Minutes = fraction × 60. For example, 0.6 of the 21:00 hour = 21:36.

**6. How is solar power modelled?**
`solar_w = panel_w × factor[hour] × (1.0 sunny or 0.4 cloudy)`, where `factor` is a fixed array of 24 values that peaks at 1.0 at 12:00.

**7. How is the bill calculated?**
Grid kWh used (appliances on grid + battery charging from grid) × the unit price the user types in. The monthly estimate is that × 30. Nothing is hard-coded.

## B. Data structures: why each one

**8. Why is the house a tree?**
A house is naturally a hierarchy (House → Rooms → Appliances), and a room can have any number of appliances. Room watts are a recursive sum over its subtree.

**9. Why a general tree and not a binary tree?**
A binary tree allows only two children. A room may have five appliances, so each node keeps an array of children.

**10. How does `total("watts")` work?**
Recursion: a node's total = its own watts + `total` of each child. The base case is a leaf (no children), which returns just its own value. It is O(n).

**11. Why is the 24-hour day a circular linked list?**
Because a day is a circle: after 23:00 comes 00:00. Walking forward over midnight (e.g. a 23:00–02:00 cut) needs no special case.

**12. How do you avoid an infinite loop in the circular list?**
There's no `None` at the end, so every loop counts steps and stops after `size` nodes (or 24).

**13. Where do you use a queue, and why FIFO?**
For the startup queue. When the grid returns, appliances start one by one, 30 seconds apart, in the order they were queued (already sorted by priority). This avoids a current surge.

**14. Where do you use a priority queue?**
In every cut hour. All wanted appliances are enqueued, then dequeued in order Essential → High → Medium → Low → Luxury, and each is switched on only if it fits in the budget.

**15. How are ties broken in the priority queue?**
Same priority → fewer watts first (easier to fit). Same priority and watts → arrival order is kept (stable).

**16. Where do you use a stack?**
For Undo. Every change pushes a record with what's needed to reverse it. Undo pops the newest record and reverses it. Last in, first out.

**17. Where do you use a doubly linked list?**
For the History page. Each node is one day, and ◀ Previous / Next ▶ move a cursor along `prev`/`next` in O(1).

**18. Where do you use a singly linked list?**
For the event/warning log of a plan, kept in time order. We only append at the end and read from the start.

**19. Where do you use binary search?**
(a) "When is the next power cut?" on the sorted array of cut start hours, using `next_greater`. (b) Finding a day in history by date.

## C. Complexity and design choices

**20. What is the Big-O of the stack and the queue operations?**
All of push, pop, peek, enqueue, dequeue and front are O(1). `to_list` is O(n).

**21. Why does the queue need a tail pointer?**
Without it, enqueue must walk to the end of the chain, which is O(n). With the tail it is O(1).

**22. What is the classic bug in a linked queue's dequeue?**
Forgetting to set `tail = None` when the last item is removed. The tail then points at a removed node, and the next enqueue is lost. We have a test for this.

**23. Why is the priority queue's enqueue O(n) and dequeue O(1)?**
Enqueue walks the sorted list to find the right spot. The best item is always at the head, so dequeue just moves the head.

**24. Why not use a heap for the priority queue?**
A heap gives O(log n) for both operations but isn't stable and is harder to draw and explain. With ~15 appliances, the sorted list is simple and fast enough.

**25. Why is binary search O(log n), and what does it require?**
Each step throws away half of what's left. The array must be sorted. Ours are sorted by construction (we walk the ring 0→23; history dates are kept in order).

**26. Why is `remove_node` O(1) in a doubly linked list but `remove(data)` is O(n)?**
`remove(data)` must first search for the node. `remove_node` already has it, and the node knows both neighbours, so we relink two pointers.

**27. Why is `get(i)` O(i) in the circular list? Would an array be better?**
Linked lists have no direct access, so we walk `i` steps. An array gives O(1) access, but the ring models "next hour" naturally, and with only 24 nodes the cost is tiny.

**28. How does history search avoid an O(n) walk after the binary search?**
`History` keeps a parallel array of node references. Binary search finds the index, and `_nodes[index]` gives the node directly.

## D. Testing and engineering

**29. How did you prove the smart plan is correct?**
With `pytest`: essentials are always offered power first, the battery never goes below 0, smart ≥ normal for essential hours in 11 different scenarios, and the startup queue is in priority-then-watts order. 165 tests pass in total.

**30. How do you make sure you didn't use Python's built-in structures?**
A test (`test_no_banned_builtins.py`) scans `ds/` and `core/` and fails if anything imports `heapq`, `bisect`, `collections` or `queue`. Python lists are only used as plain arrays.

### Bonus quick-fire
- **What happens if there are no cuts?** Every hour is grid; both plans are identical.
- **What if an appliance is bigger than the inverter?** It's paused with the reason "Too big for the 2000 W inverter".
- **Does the app need the internet?** No. Chart.js and the fonts are in `static/`.
- **Where is data saved?** JSON files in `data/` (`my_house.json`, `history.json`).
