"""Priority queue as a sorted singly linked list; serves appliances by priority during a cut."""

from ds.node import Node


class PQEntry:
    """What each Node of the priority queue holds: the item plus its sort keys.

    Big-O: comes_before O(1)
    """

    def __init__(self, item, priority, watts=0):
        self.item = item
        self.priority = priority
        self.watts = watts

    def comes_before(self, other):
        """Return True if THIS entry should be served before `other`.

        Rules:
          1. Smaller priority number first (1 = Essential ... 5 = Luxury).
          2. Same priority -> smaller watts first (a small load is easier to fit
             in the battery budget).
          3. Same priority AND same watts -> NOT before (the one that arrived
             first stays first; this keeps the queue "fair"/stable).
        """
        if self.priority != other.priority:
            return self.priority < other.priority
        return self.watts < other.watts


class PriorityQueue:
    """A queue where the MOST IMPORTANT item is always served first.

    Real-life example: a hospital emergency room. A serious patient is seen
    before someone with a small cut, even if the small cut arrived earlier.

    In PowerPlan: during a load-shedding cut the battery can't run everything.
    We put every wanted appliance in this queue and take them out in order
    Essential -> High -> Medium -> Low -> Luxury, switching each one on only
    if it still fits in the power budget.

    How we build it: a SORTED singly linked list. We do the hard work when
    inserting (find the right spot), so removing is easy (always the head).

        head -> [Fridge p1 150W] -> [Fan p2 80W] -> [TV p4 100W] -> [AC p5 1200W]

    Big-O:
        enqueue   O(n) — walk to find the correct sorted position
        dequeue   O(1) — the best item is always at the head
        peek      O(1)
        is_empty  O(1)
        size      O(1)
        to_list   O(n)

    (A binary heap would make enqueue O(log n) but dequeue O(log n) too.
     With ~15 appliances the sorted list is simpler and fast enough.)
    """

    def __init__(self):
        self.head = None
        self._size = 0

    def enqueue(self, item, priority, watts=0):
        """Insert item in its sorted position."""
        entry = PQEntry(item, priority, watts)
        new_node = Node(entry)

        if self.head is None or entry.comes_before(self.head.data):
            # New best item: it goes at the front.
            new_node.next = self.head
            self.head = new_node
        else:
            # Walk until the NEXT node should come after our new entry.
            current = self.head
            while current.next is not None and not entry.comes_before(current.next.data):
                current = current.next
            new_node.next = current.next
            current.next = new_node
        self._size += 1

    def dequeue(self):
        """Remove and return the ITEM (not the PQEntry) with the best priority.

        Raises IndexError("dequeue from empty priority queue") if empty.
        """
        if self.is_empty():
            raise IndexError("dequeue from empty priority queue")
        entry = self.head.data
        self.head = self.head.next
        self._size -= 1
        return entry.item

    def peek(self):
        """Return the best ITEM without removing it. IndexError if empty."""
        if self.is_empty():
            raise IndexError("peek from empty priority queue")
        return self.head.data.item

    def is_empty(self):
        return self.head is None

    def size(self):
        return self._size

    def to_list(self):
        """Items (not entries) in serving order, as a Python list."""
        result = []
        current = self.head
        while current is not None:
            result.append(current.data.item)
            current = current.next
        return result

    def entries(self):
        """(item, priority, watts) tuples in serving order — for the Under-the-Hood page."""
        result = []
        current = self.head
        while current is not None:
            entry = current.data
            result.append((entry.item, entry.priority, entry.watts))
            current = current.next
        return result
