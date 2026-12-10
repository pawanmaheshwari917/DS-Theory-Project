"""Stack (LIFO) built on linked nodes; used by the undo manager.

Written as the worked example for the other ds/ files.
"""

from ds.node import Node


class Stack:
    """A stack: Last In, First Out (LIFO).

    Real-life example: a pile of plates. You put a plate on top (push) and you
    take the plate from the top (pop). The last plate added is the first removed.

    In PowerPlan: the Undo button. Every change is pushed; Undo pops the most
    recent change and reverses it.

    How we build it: a chain of Nodes. `self._top` points to the top Node.
    Each Node's `next` points to the plate BELOW it.

        _top -> [C] -> [B] -> [A] -> None      (C was pushed last)

    Big-O:
        push     O(1) — we only change the top pointer
        pop      O(1) — we only move the top pointer down one node
        peek     O(1) — we only read the top node
        is_empty O(1) — we check one pointer
        size     O(1) — we keep a counter, we do not count every time
        to_list  O(n) — we must visit every node once
    """

    def __init__(self):
        self._top = None      # empty stack: there is no top plate yet
        self._size = 0        # counter, so size() is O(1)

    def push(self, item):
        """Put `item` on top of the stack. Returns nothing."""
        new_node = Node(item)          # step 1: make a box for the item
        new_node.next = self._top      # step 2: the new box sits ON the old top
        self._top = new_node           # step 3: the new box is now the top
        self._size += 1                # step 4: one more plate

    def pop(self):
        """Remove the top item and return it.

        Raises IndexError("pop from empty stack") if the stack is empty.
        """
        if self.is_empty():                              # step 1: nothing to take
            raise IndexError("pop from empty stack")
        top_data = self._top.data                        # step 2: remember the answer
        self._top = self._top.next                       # step 3: the plate below becomes the top
        self._size -= 1                                  # step 4: one plate fewer
        return top_data

    def peek(self):
        """Return the top item WITHOUT removing it.

        Raises IndexError("peek from empty stack") if the stack is empty.
        """
        if self.is_empty():
            raise IndexError("peek from empty stack")
        return self._top.data          # just look, do not move the top pointer

    def is_empty(self):
        """Return True if the stack has no items."""
        return self._top is None

    def size(self):
        """Return how many items are in the stack."""
        return self._size

    def to_list(self):
        """Return a Python list of the items from TOP to BOTTOM.

        Example: push 1, push 2, push 3  ->  [3, 2, 1]
        (Used only for showing the stack on screen and in tests.)
        """
        result = []
        current = self._top            # start at the top plate
        while current is not None:     # stop when we fall off the bottom
            result.append(current.data)
            current = current.next     # move one plate down
        return result
