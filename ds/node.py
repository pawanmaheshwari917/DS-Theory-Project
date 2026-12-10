"""Node classes: Node (singly linked), DNode (doubly linked), TreeNode (general tree).

A node is one "box" that holds a piece of data and one or more links (pointers)
to other boxes. Every linked structure in this project is built from these boxes.
"""


class Node:
    """One box in a singly linked list.

    Real-life example: a train coach that only knows which coach is behind it.

        [data | next] ---> [data | next] ---> None

    Attributes:
        data: the value stored in this box (anything: a number, an appliance, ...)
        next: the next Node, or None if this is the last one

    Big-O: __init__ O(1)
    """

    def __init__(self, data):
        self.data = data      # the value this box holds
        self.next = None      # a new box is not linked to anything yet


class DNode:
    """One box in a doubly linked list.

    Real-life example: a person in a line who knows BOTH the person in front
    and the person behind.

        None <--- [prev | data | next] <---> [prev | data | next] ---> None

    Attributes:
        data: the stored value
        prev: the previous DNode, or None
        next: the next DNode, or None

    Big-O: __init__ O(1)
    """

    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class TreeNode:
    """One box in a general tree (a node can have ANY number of children).

    Real-life example: a folder on your computer. It has a name, some info
    about itself, and a list of folders/files inside it.

    In PowerPlan: House -> Rooms -> Appliances.

    Attributes:
        name:     a label such as "Kitchen" or "Fridge"
        data:     a dict of extra info, e.g. {"watts": 150}
        children: a plain Python list of child TreeNodes (used as a simple
                  array, not as a stack or queue)

    Big-O: __init__ O(1), is_leaf O(1)
    """

    def __init__(self, name, data=None):
        self.name = name
        # Never write `data={}` in the signature: every node would then
        # share the SAME dict. A new empty dict is made for each node instead.
        if data is None:
            data = {}
        self.data = data
        self.children = []

    def is_leaf(self):
        """Return True if this node has no children. O(1)."""
        return len(self.children) == 0
