"""Singly linked list; used for the event/warning log and as the base idea of the priority queue."""

from ds.node import Node


class SinglyLinkedList:
    """A chain of Nodes where each node only knows the NEXT one.

    Real-life example: a treasure hunt. Each clue tells you only where the
    next clue is. To reach clue 5 you must follow clues 1, 2, 3, 4 first.

    In PowerPlan: the event log of a plan ("Battery below 20% at 15:00",
    "AC skipped to save battery", ...) kept in time order.

    We keep three things:
        head  -> first node (or None)
        tail  -> last node (or None), so append is O(1)
        _size -> how many nodes

    Big-O:
        append       O(1) — thanks to the tail pointer
        prepend      O(1) — new node becomes the head
        insert_after O(n) — we must first FIND the target
        remove       O(n) — we must find the node AND the node before it
        find         O(n) — linear search from the head
        to_list      O(n)
        __len__      O(1) — we keep a counter
        __iter__     O(n) for a full loop (O(1) per step)
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def append(self, data):
        """Add data at the END."""
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self._size += 1

    def prepend(self, data):
        """Add data at the START."""
        new_node = Node(data)
        new_node.next = self.head
        self.head = new_node
        if self.tail is None:
            # The list was empty, so this node is also the last one.
            self.tail = new_node
        self._size += 1

    def insert_after(self, target, data):
        """Insert `data` right after the FIRST node whose data == target.

        Returns True if inserted, False if target was not found.
        If the target was the tail, the new node becomes the new tail.
        """
        node = self.find(target)
        if node is None:
            return False
        new_node = Node(data)
        new_node.next = node.next     # link to the rest of the list FIRST
        node.next = new_node          # then hook the new node in
        if node is self.tail:
            self.tail = new_node
        self._size += 1
        return True

    def remove(self, data):
        """Remove the FIRST node whose data == data.

        Returns True if removed, False if not found.
        """
        if self.head is None:
            return False

        # Special case: the head itself holds the data.
        if self.head.data == data:
            self.head = self.head.next
            if self.head is None:
                self.tail = None
            self._size -= 1
            return True

        previous = self.head
        current = self.head.next
        while current is not None:
            if current.data == data:
                previous.next = current.next      # skip over `current`
                if current is self.tail:
                    self.tail = previous
                self._size -= 1
                return True
            previous = current
            current = current.next
        return False

    def find(self, data):
        """Return the first Node whose data == data, or None if not found."""
        current = self.head
        while current is not None:
            if current.data == data:
                return current
            current = current.next
        return None

    def to_list(self):
        """Return all data as a Python list, head to tail."""
        result = []
        for item in self:
            result.append(item)
        return result

    def __len__(self):
        """Lets us write len(my_list)."""
        return self._size

    def __iter__(self):
        """Lets us write `for item in my_list:`. Yields data head to tail."""
        current = self.head
        while current is not None:
            yield current.data
            current = current.next
