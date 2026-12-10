"""General tree; models House -> Rooms -> Appliances with recursive totals."""

from ds.node import TreeNode


class Tree:
    """A general tree: one root, and every node may have many children.

    Real-life example: a family tree, or folders on your computer.

    In PowerPlan:
                       House
              /          |           \\
         Bedroom      Kitchen       Lounge
         /    \\       /     \\        ...
       Fan   LED   Fridge   LED

    The power of a room = its own watts + the watts of everything inside it.
    That "add myself + add all my children" idea is RECURSION.

    Why we pass a parent NODE (not a name) to add_child/remove_child:
    two rooms can both have a "Fan", so names are not unique. Holding the
    actual node avoids any confusion.

    Big-O  (n = number of nodes in the tree, c = number of children of one node):
        add_child     O(1)  — append to the parent's children list
        insert_child  O(c)  — later children shift one place
        index_of_child O(c)
        remove_child  O(c)  — search the parent's children by name
        find          O(n)  — may visit every node (preorder)
        traverse      O(n)  — visits every node exactly once
        total         O(n)  — visits every node in the subtree once
        count         O(n)
    """

    def __init__(self, root_name, root_data=None):
        self.root = TreeNode(root_name, root_data)

    def add_child(self, parent, child_name, data=None):
        """Create a TreeNode(child_name, data), add it to parent.children, return it."""
        child = TreeNode(child_name, data)
        parent.children.append(child)
        return child

    def insert_child(self, parent, child, index):
        """Put an EXISTING node (with its subtree) back at position `index`.

        Used by Undo to restore a deleted room/appliance to the same spot.
        O(c) — the children list may shift.
        """
        if index < 0 or index > len(parent.children):
            index = len(parent.children)
        parent.children.insert(index, child)
        return child

    def index_of_child(self, parent, child_name):
        """Position of the first child named child_name, or -1. O(c)."""
        for i in range(len(parent.children)):
            if parent.children[i].name == child_name:
                return i
        return -1

    def remove_child(self, parent, child_name):
        """Remove the FIRST child of `parent` whose name == child_name.

        Returns the removed TreeNode (with its whole subtree), or None.
        """
        for i in range(len(parent.children)):
            if parent.children[i].name == child_name:
                return parent.children.pop(i)
        return None

    def find(self, name, start=None):
        """Return the first node named `name` in PREORDER, or None.

        start: the node to search from (default: the root).
        """
        if start is None:
            start = self.root
        if start.name == name:
            return start
        for child in start.children:
            found = self.find(name, child)
            if found is not None:
                return found
        return None

    def traverse(self, start=None):
        """Return a Python list of nodes in PREORDER (parent, then children left to right)."""
        if start is None:
            start = self.root
        result = []
        self._preorder(start, result)
        return result

    def _preorder(self, node, result):
        result.append(node)               # visit the parent first...
        for child in node.children:       # ...then each child's whole subtree
            self._preorder(child, result)

    def total(self, attr, start=None):
        """Recursive sum of node.data.get(attr, 0) over the subtree at `start`.

        Example: total("watts", kitchen_node) -> fridge watts + LED watts.
        Base case: a leaf just returns its own value.
        """
        if start is None:
            start = self.root
        result = start.data.get(attr, 0)
        for child in start.children:
            result += self.total(attr, child)
        return result

    def count(self, start=None):
        """Number of nodes in the subtree at `start` (including start). Recursive."""
        if start is None:
            start = self.root
        result = 1
        for child in start.children:
            result += self.count(child)
        return result
