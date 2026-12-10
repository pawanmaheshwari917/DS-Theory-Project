# Data Structures in PowerPlan

Every structure below is our own class in `ds/`. Python lists are used only as plain
**arrays** (fixed data, the sorted array for binary search, a tree node's children).

Quick map:

| Structure | File | Used for |
|---|---|---|
| Stack | `ds/stack.py` | Undo |
| Queue | `ds/queue.py` | Startup order when power returns |
| Singly linked list | `ds/singly_linked_list.py` | Event / warning log |
| Doubly linked list | `ds/doubly_linked_list.py` | History: previous / next day |
| Circular linked list | `ds/circular_linked_list.py` | The 24-hour day |
| Priority queue | `ds/priority_queue.py` | Who gets power during a cut |
| General tree | `ds/tree.py` | House → Room → Appliance |
| Binary search | `ds/binary_search.py` | Next cut; find a day by date |
| Array | (plain lists) | Solar curve, sorted cut starts, sorted dates |

---

## 1. Node classes (`ds/node.py`)

- **Node** has `data` and `next`. It is the box used by the stack, queue, singly and circular lists, and the priority queue.
- **DNode** has `data`, `prev` and `next`. It is the box used by the doubly linked list.
- **TreeNode** has `name`, `data` (a dict such as `{"watts": 150}`) and `children` (an array).

Pitfall we avoided: `TreeNode(name, data=None)` creates a **new** dict for every node.
Writing `data={}` in the signature would make every node share one dict.

---

## 2. Stack (`ds/stack.py`) → Undo

**What:** LIFO. Last in, first out. A chain of nodes with a `top` pointer.

**Why here:** the change you made last must be undone first. Each change pushes a record
`{action, data, label}` that holds what is needed to reverse it (for example, a deleted room
and its index). Undo pops it and does the opposite.

| Method | Big-O | Why |
|---|---|---|
| push | O(1) | new node points at the old top; top moves |
| pop | O(1) | top moves down one node |
| peek, is_empty, size | O(1) | read a pointer or a counter |
| to_list | O(n) | visit every node |

**Alternative not chosen:** a Python list with `append`/`pop`. It would work, but the rules
ask for our own structure, and a linked stack never needs to resize. The undo stack is capped
at 50 records (`UndoManager.limit`) so memory stays bounded.

---

## 3. Queue (`ds/queue.py`) → startup queue

**What:** FIFO. First in, first out. Nodes with a `head` (front) and a `tail` (back).

**Why here:** when the grid comes back, switching every appliance on at once causes a
current surge (1,772 W at once in the demo). The planner first orders the wanted appliances
with the priority queue, then puts them into this queue and starts them **one every 30
seconds** in that order.

| Method | Big-O | Why |
|---|---|---|
| enqueue | O(1) | link after the tail, move the tail |
| dequeue | O(1) | move the head; if the queue is now empty also clear the tail |
| front, is_empty, size | O(1) | |
| to_list | O(n) | |

**Alternative not chosen: array-based queue.** Removing from the front of a Python list
(`pop(0)`) is **O(n)** because every other element shifts left. A circular-buffer array
fixes that but needs resizing logic. The linked queue with a tail pointer is O(1) on both
ends and simple.

---

## 4. Singly linked list (`ds/singly_linked_list.py`) → event log

**What:** each node knows only the next node. We keep `head`, `tail` and `size`.

**Why here:** the planner produces warnings **in time order** ("Battery below 20% at
21:59", "Water Pump paused…"). We only ever add to the end and read from start to end:
exactly what a singly linked list with a tail does in O(1) per append.

| Method | Big-O |
|---|---|
| append (tail pointer), prepend | O(1) |
| insert_after, remove, find | O(n) |
| `__len__` | O(1) |
| `__iter__`, to_list | O(n) |

It is also the idea behind our **priority queue** (a sorted singly linked list).

**Alternative not chosen:** doubly linked list. We never walk the log backwards, so the
extra `prev` pointers would be wasted memory.

---

## 5. Doubly linked list (`ds/doubly_linked_list.py`) → history

**What:** each node knows `prev` and `next`. We also keep a **cursor** (`current`), the day
on screen.

**Why here:** the History page has ◀ Previous and Next ▶ buttons. Moving the cursor is one
pointer step in either direction, O(1).

| Method | Big-O |
|---|---|
| append, prepend | O(1) |
| insert_after, remove(data), find | O(n) |
| **remove_node(node)** | **O(1)**: the node already knows both neighbours |
| move_next, move_prev, get_current, set_current | O(1) |
| to_list, to_list_reverse | O(n) |

`History` (in `core/history.py`) also keeps a sorted **array of dates** and a parallel
**array of node references**. A date search is a binary search on the dates (O(log n)),
and the parallel array then jumps straight to the right node (O(1)), with no O(n) walk.

**Alternative not chosen:** a singly linked list. "Previous day" would mean walking from
the head every time, which is O(n).

---

## 6. Circular linked list (`ds/circular_linked_list.py`) → the 24-hour day

**What:** a singly linked list whose last node points back to the first.

**Why here:** a day really is a circle. Questions that cross midnight need no special
code: "how many cut hours are left from 23:00 if the cut is 23:00–02:00?" walks
23 → 0 → 1 naturally. The planner walks the ring exactly **24 steps** for each plan, and
`remaining_cut_hours(h)` walks forward until the grid returns.

| Method | Big-O |
|---|---|
| append (tail pointer; `tail.next = head`) | O(1) |
| get(i), get_node(i) | O(i): no direct access; `i` wraps with `i % size` |
| walk(start, k) | O(start + k) |
| to_list, is_empty, `__len__` | O(n), O(1), O(1) |

**Loop safety:** there is no `None` at the end, so every loop **counts steps** and stops
after `size` nodes (or after 24 in `remaining_cut_hours`). Even an "all-day cut" cannot
loop forever.

**Alternative not chosen:** an array of 24 with `(h + 1) % 24`. It works too, and gives
O(1) random access. We chose the circular list because it models "the next hour" directly
and is what the course asks us to demonstrate. With only 24 nodes, O(i) access costs
nothing noticeable.

---

## 7. Priority queue (`ds/priority_queue.py`) → who runs during a cut

**What:** a **sorted singly linked list**. Each node holds a `PQEntry(item, priority, watts)`.
Order rules (`PQEntry.comes_before`):
1. smaller priority number first (1 Essential … 5 Luxury);
2. same priority → fewer watts first (easier to fit in the budget);
3. full tie → arrival order is kept (stable).

**Why here:** in a cut hour the planner enqueues every wanted appliance, then dequeues them
one by one and switches each on only if it still fits the budget
`min(solar + battery / remaining_cut_hours, inverter limit)`. Essentials are always offered
power first.

| Method | Big-O |
|---|---|
| enqueue | O(n): walk to the sorted position |
| dequeue, peek | O(1): best item is always the head |
| is_empty, size | O(1) |
| to_list, entries | O(n) |

**Alternative not chosen: binary heap.** A heap gives O(log n) for both enqueue and
dequeue, but it is harder to explain and **not stable** (equal priorities may come out in
a different order). With ~15 appliances, O(n) insertion is instant, and the sorted list can
be drawn directly on the Under-the-Hood page in serving order.

---

## 8. General tree (`ds/tree.py`) → House → Room → Appliance

**What:** one root; every node has any number of children (stored in an array).

**Why here:** a house *is* a hierarchy. Appliance nodes store `{"watts": …}`, so the
watts of a room or the whole house is the **recursive** sum `total("watts", node)`:
my value + total of each child.

| Method | Big-O |
|---|---|
| add_child | O(1) |
| insert_child, index_of_child, remove_child | O(c) (c = children of that node) |
| find (preorder), traverse (preorder), total, count | O(n) |

We pass the **parent node** to `add_child` / `remove_child` (not a name), because two rooms
can both contain a "Ceiling Fan". `insert_child` lets Undo put a deleted room back in its old position.

**Alternative not chosen:** a binary tree. A room can have any number of appliances,
so a node needs an array of children, not just `left` and `right`.

---

## 9. Binary search (`ds/binary_search.py`)

Both functions are **iterative** and return `(index, checked)`. `checked` is the list
of middle indexes visited, which the Under-the-Hood page shows step by step.

- `binary_search(arr, target)` finds an exact match. Used to find a day by its date
  (`"YYYY-MM-DD"` strings sort correctly as text).
- `next_greater(arr, target)` finds the first element **strictly greater**. Used for
  "when is the next cut?" on the sorted cut start hours, e.g. `[8, 14, 20]` at 10:00 → index 1 (14:00).
  If the answer is `-1`, the schedule wraps to tomorrow's first cut.

**Big-O:** O(log n) time, O(1) extra memory for the search itself.

**Alternative not chosen:** linear search (O(n)). With 3 cuts there's no visible difference,
but the history can grow to hundreds of days, where 9 checks beat 500.
Precondition: the array **must be sorted**. Ours is built by walking the ring 0 → 23 (the
cut starts) or kept sorted on insert (the dates).

---

## 10. Arrays

- `SOLAR_FACTORS[hour]` (`core/solar.py`): fixed 24-value curve, O(1) lookup.
- Sorted cut start hours: built from the ring for binary search.
- Sorted dates + node references in `History`.
- `TreeNode.children`.

Arrays are perfect when the size is fixed or we need index access. Linked structures are
better when we add or remove at the ends a lot or need pointer navigation.

---

## Big-O summary

| Class | Fast (O(1)) | Linear (O(n)) | Other |
|---|---|---|---|
| Stack | push, pop, peek, size | to_list | |
| Queue | enqueue, dequeue, front, size | to_list | |
| SinglyLinkedList | append, prepend, len | insert_after, remove, find, iterate | |
| DoublyLinkedList | append, prepend, remove_node, move_next/prev | insert_after, remove, find | |
| CircularLinkedList | append, len | to_list | get(i) O(i), walk O(s+k) |
| PriorityQueue | dequeue, peek, size | enqueue, to_list | |
| Tree | add_child | find, traverse, total, count | remove_child O(c) |
| binary_search / next_greater | | | O(log n) |
