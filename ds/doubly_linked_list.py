"""Doubly linked list; used for day-by-day history (previous/next day)."""

from ds.node import DNode


class DoublyLinkedList:
    """A chain of DNodes where each node knows BOTH its previous and next node.

    Real-life example: the Back and Forward buttons in a web browser, or
    flipping pages in a photo album (left and right).

    In PowerPlan: the History page. Each node is one day. "◀ Previous" and
    "Next ▶" just follow the prev/next links from the current day.

    We keep:
        head, tail -> first and last node
        _size      -> node count
        current    -> a "cursor" (the day being shown). It points to the head
                      after the FIRST item is added, and stays where it is
                      when more items are added.

    Big-O:
        append, prepend          O(1)
        insert_after, remove     O(n) — we must find the node first
        find                     O(n)
        remove_node(node)        O(1) — we already HAVE the node, and it
                                        knows both neighbours, so no search
        move_next, move_prev     O(1) — follow one link
        get_current, set_current O(1)
        to_list, to_list_reverse O(n)
        __len__                  O(1)
        __iter__                 O(n) for a full loop
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0
        self.current = None

    def append(self, data):
        """Add at the END. Returns the new DNode (handy for remove_node)."""
        new_node = DNode(data)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
            self.current = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        self._size += 1
        return new_node

    def prepend(self, data):
        """Add at the START. Returns the new DNode."""
        new_node = DNode(data)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
            self.current = new_node
        else:
            new_node.next = self.head
            self.head.prev = new_node
            self.head = new_node
        self._size += 1
        return new_node

    def insert_after(self, target, data):
        """Insert `data` after the first node whose data == target.

        Returns True if inserted, False if target not found.
        """
        node = self.find(target)
        if node is None:
            return False
        new_node = DNode(data)
        new_node.prev = node
        new_node.next = node.next
        if node.next is not None:
            node.next.prev = new_node
        else:
            self.tail = new_node          # node was the tail
        node.next = new_node
        self._size += 1
        return True

    def remove(self, data):
        """Remove the first node whose data == data. True if removed, else False."""
        node = self.find(data)
        if node is None:
            return False
        self.remove_node(node)
        return True

    def remove_node(self, node):
        """Unlink a node we ALREADY have a reference to. O(1)."""
        if node.prev is not None:
            node.prev.next = node.next
        else:
            self.head = node.next

        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev

        if self.current is node:
            # Move the cursor to a neighbour (next first, else previous).
            if node.next is not None:
                self.current = node.next
            else:
                self.current = node.prev

        node.prev = None
        node.next = None
        self._size -= 1

    def find(self, data):
        """Return the first DNode whose data == data, or None."""
        current = self.head
        while current is not None:
            if current.data == data:
                return current
            current = current.next
        return None

    # ----- cursor navigation (History page) -----

    def get_current(self):
        """Return the data at the cursor, or None if the list is empty."""
        if self.current is None:
            return None
        return self.current.data

    def move_next(self):
        """Move the cursor one step forward. True if it moved, else False."""
        if self.current is None or self.current.next is None:
            return False
        self.current = self.current.next
        return True

    def move_prev(self):
        """Move the cursor one step back. True if moved, False otherwise."""
        if self.current is None or self.current.prev is None:
            return False
        self.current = self.current.prev
        return True

    def set_current(self, node):
        """Put the cursor on a given node (used after a search). O(1)."""
        self.current = node

    # ----- output -----

    def to_list(self):
        """Data from head to tail as a Python list."""
        result = []
        for item in self:
            result.append(item)
        return result

    def to_list_reverse(self):
        """Data from TAIL to HEAD, walking with .prev (proves the prev links work)."""
        result = []
        current = self.tail
        while current is not None:
            result.append(current.data)
            current = current.prev
        return result

    def __len__(self):
        return self._size

    def __iter__(self):
        """Yield data from head to tail."""
        current = self.head
        while current is not None:
            yield current.data
            current = current.next
