"""Circular linked list; used for the 24 hourly slots (hour 23 links back to hour 0)."""

from ds.node import Node


class CircularLinkedList:
    """A singly linked list whose LAST node points back to the FIRST node.

    Real-life example: a clock face. After 11 comes 12, after 12 comes 1 again.
    There is no "end": you can keep walking forever.

    In PowerPlan: the 24-hour day. Node 0 = 00:00, node 23 = 23:00, and
    node 23's `next` is node 0. So "how many cut hours are left starting from
    22:00?" can walk 22 -> 23 -> 0 -> 1 without any special code.

        head -> [0] -> [1] -> ... -> [23] --+
                 ^                          |
                 +--------------------------+

    LOOP SAFETY: because there is no None at the end, a normal
    `while current is not None` loop would NEVER stop. We always count steps
    and stop after `self._size` nodes.

    Big-O:
        append      O(1)  — we keep a tail pointer; tail.next = head
        get(i)      O(i)  — we must walk i steps from head (no direct access)
        get_node(i) O(i)
        walk(s, k)  O(s + k) — reach start, then take k steps
        is_empty    O(1)
        to_list     O(n)  — exactly n steps, never more (loop safety)
        __len__     O(1)
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def append(self, data):
        """Add at the end and keep the circle closed (tail.next = head)."""
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
            new_node.next = new_node      # a circle of one points to itself
        else:
            self.tail.next = new_node
            self.tail = new_node
            self.tail.next = self.head    # close the circle again
        self._size += 1

    def get_node(self, index):
        """Return the Node at position `index`, WRAPPING around.

        With 24 nodes, get_node(25) is node 1 and get_node(-1) is node 23.
        Raises IndexError("circular list is empty") if empty.
        """
        if self._size == 0:
            raise IndexError("circular list is empty")
        index = index % self._size        # Python's % also handles negatives
        current = self.head
        for _ in range(index):
            current = current.next
        return current

    def get(self, index):
        """Return the DATA at `index` (same wrapping rules as get_node)."""
        return self.get_node(index).data

    def walk(self, start, steps):
        """Start at index `start` and collect `steps` items, wrapping around.

        Example with nodes 0..23:  walk(22, 4) -> [22, 23, 0, 1]
        """
        if steps <= 0 or self._size == 0:
            return []
        result = []
        node = self.get_node(start)
        for _ in range(steps):            # counted loop: always stops
            result.append(node.data)
            node = node.next
        return result

    def is_empty(self):
        return self._size == 0

    def to_list(self):
        """All data once round the circle, starting at head (exactly size items)."""
        return self.walk(0, self._size)

    def __len__(self):
        return self._size
