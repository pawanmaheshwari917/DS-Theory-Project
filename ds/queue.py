"""Queue (FIFO) built on linked nodes with head and tail; used for the startup queue."""

from ds.node import Node


class Queue:
    """A queue: First In, First Out (FIFO).

    Real-life example: the line at a bank. New people join at the BACK
    (enqueue); the person at the FRONT is served first (dequeue).

    In PowerPlan: the startup queue. When the grid comes back, appliances are
    switched on one by one in queue order, so they don't all start together
    and cause a power surge.

    How we build it: a chain of Nodes with TWO pointers:
        _head -> the front (next to be served)
        _tail -> the back  (where new items join)

        _head -> [A] -> [B] -> [C] <- _tail

    Keeping a tail pointer is what makes enqueue O(1). Without it we would
    have to walk the whole chain to find the end every time.

    Big-O:
        enqueue  O(1) — we link a new node after the tail
        dequeue  O(1) — we move the head pointer forward
        front    O(1) — we read the head node
        is_empty O(1)
        size     O(1) — we keep a counter
        to_list  O(n) — we visit every node once
    """

    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def enqueue(self, item):
        """Add `item` at the BACK of the queue."""
        new_node = Node(item)
        if self._head is None:
            # Empty queue: the only node is both the front and the back.
            self._head = new_node
            self._tail = new_node
        else:
            self._tail.next = new_node    # link after the old back...
            self._tail = new_node         # ...then move the back pointer
        self._size += 1

    def dequeue(self):
        """Remove and return the item at the FRONT.

        Raises IndexError("dequeue from empty queue") if empty.
        """
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        front_data = self._head.data
        self._head = self._head.next
        self._size -= 1
        if self._head is None:
            # The queue is now empty, so the tail must not point at the
            # node we just removed.
            self._tail = None
        return front_data

    def front(self):
        """Return the front item WITHOUT removing it.

        Raises IndexError("front from empty queue") if empty.
        """
        if self.is_empty():
            raise IndexError("front from empty queue")
        return self._head.data

    def is_empty(self):
        """Return True if there are no items."""
        return self._head is None

    def size(self):
        """Return the number of items."""
        return self._size

    def to_list(self):
        """Return a Python list from FRONT to BACK. Example: [A, B, C]."""
        result = []
        current = self._head
        while current is not None:
            result.append(current.data)
            current = current.next
        return result
