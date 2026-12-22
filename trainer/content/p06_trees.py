"""Pattern 06: trees. Four Interview Cake problems."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build"))
from iclib import (problem, Viz, array, tree, stack, variables, text, table)  # noqa: E402

TREE_NODE = '''
class BinaryTreeNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None

    def insert_left(self, value):
        self.left = BinaryTreeNode(value)
        return self.left

    def insert_right(self, value):
        self.right = BinaryTreeNode(value)
        return self.right


def build_tree(level_order):
    """Build a tree from a level-order list, with None for a missing child.
    build_tree([5, 3, 8, None, 4]) is 5 with children 3 and 8, and 4 as 3's right child."""
    if not level_order or level_order[0] is None:
        return None
    root = BinaryTreeNode(level_order[0])
    queue, i = [root], 1
    while queue and i < len(level_order):
        node = queue.pop(0)
        for side in ("left", "right"):
            if i < len(level_order) and level_order[i] is not None:
                child = BinaryTreeNode(level_order[i])
                setattr(node, side, child)
                queue.append(child)
            i += 1
    return root
'''


def level_nodes(level_order):
    """Level-order list -> {id: (value, [left_id, right_id])} for the tree panel; ids are list positions."""
    nodes, queue, i = {}, [], 1
    if not level_order:
        return nodes
    nodes[0] = [level_order[0], [None, None]]
    queue.append(0)
    while queue and i < len(level_order):
        k = queue.pop(0)
        for side in (0, 1):
            if i < len(level_order) and level_order[i] is not None:
                nodes[i] = [level_order[i], [None, None]]
                nodes[k][1][side] = i
                queue.append(i)
            i += 1
    return {k: (v, kids) for k, (v, kids) in nodes.items()}


MODULE = {
    "id": "ic-06",
    "title": "Trees",
    "folder": "dsa/06-trees",
    "lesson": r"""
# Trees

A tree is nodes connected by parent-to-child links, with no loops, starting from one **root**. In a **binary tree** each node has at most two children, `left` and `right`. A node with no children is a **leaf**. The **depth** of a node is how many links it is below the root.

```python
class BinaryTreeNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None
```

## Binary search trees

A **binary search tree** (BST) adds one rule: for every node, **everything** in its left subtree is smaller and **everything** in its right subtree is larger. "Everything" is the word people miss: it's a rule about whole subtrees, not just a node's two children. That rule lets you find any value by walking down one path, choosing left or right at each node, so lookups cost O(height). In a balanced tree, the height is about log n.

## The two ways to walk a tree

**Depth-first (DFS)** goes all the way down one branch before backing up. Use a stack (or recursion, which uses the call stack for you).

```python
stack = [(root, extra_info)]
while stack:
    node, info = stack.pop()
    # ... do something with node ...
    if node.left:  stack.append((node.left,  info_for_left))
    if node.right: stack.append((node.right, info_for_right))
```

**Breadth-first (BFS)** visits level by level: everything at depth 1, then depth 2, and so on. Use a queue (`collections.deque`). You'll lean on BFS in the graphs module.

## Carry information down the tree

Most tree problems become simple once you decide **what each node needs to know from its ancestors**, and push that along with the node onto the stack:

- Balanced Binary Tree carries the node's **depth**.
- BST Checker carries the **range of values** the node is allowed to have.

## Recursion vs an explicit stack

Recursion is shorter to write. An explicit stack never hits Python's recursion limit (about 1,000 levels), which matters on a long, skinny tree. In interviews, either is fine if you can say this trade-off out loud.

## Tries

A **trie** is a tree where each edge is a character. A word is a path from the root. Words that share a prefix share the start of their path, which saves space when many words share prefixes (URLs, a dictionary). MillionGazillion builds one.

## The checklist

1. What does each node need from its ancestors? Push that with it.
2. What's the answer at a leaf, and at `None`?
3. Can you stop early once you know the answer?
4. What's the height in the worst case (a straight line) and does recursion survive it?
""",
    "cards": [
        ("The binary search tree rule, stated precisely?",
         "For every node, every value in its left subtree is smaller and every value in its right subtree is larger."),
        ("DFS vs BFS: which data structure drives each?",
         "DFS uses a stack (or recursion); BFS uses a queue."),
        ("When do you prefer an explicit stack over recursion for a tree?",
         "When the tree could be very deep: recursion hits Python's limit around 1,000 levels."),
    ],
}


def primer_viz():
    lo = [8, 4, 12, 2, 6, None, 14]
    nodes = level_nodes(lo)
    v = Viz("Depth-first with a stack", "Visit every node, carrying each node's depth")
    st = [(0, 0)]
    seen = []
    v.frame("Push the root with depth 0.", tree("tree", nodes, 0), stack("stack (node, depth)", [f"{lo[k]} @ {d}" for k, d in st], hl_top=True))
    while st:
        k, d = st.pop()
        seen.append(k)
        kids = [c for c in nodes[k][1] if c is not None]
        for c in reversed(kids):
            st.append((c, d + 1))
        v.frame(f"Pop `{lo[k]}` (depth {d}) and push its children with depth {d + 1}." if kids else f"Pop `{lo[k]}` (depth {d}). It's a leaf.",
                tree("tree", nodes, 0, hl=[k], ok=seen[:-1], notes={x: f"d={dd}" for x, dd in st}),
                stack("stack (node, depth)", [f"{lo[x]} @ {dd}" for x, dd in st], hl_top=bool(st)))
    return v.out()


MODULE["primer_viz"] = primer_viz


# ---------------------------------------------------------------------------
# Balanced Binary Tree
# ---------------------------------------------------------------------------

def balanced_viz():
    out = []
    for lo, title in (([5, 3, 8, 1, 4, 7, 9], "Every leaf at depth 2"), ([5, 3, 8, 1, 4, 7, 9, 0], "Leaves at depths 2 and 3"),
                      ([1, 2, 3, 4, None, None, None, 5], "Leaves two apart")):
        nodes = level_nodes(lo)
        v = Viz(title, f"level order {[x for x in lo]}")
        st = [(0, 0)]
        depths = []
        leaves = []
        v.frame("Depth-first walk. Each stack entry carries a node and its depth. `depths` collects the distinct depths where we've found leaves.",
                tree("tree", nodes, 0), stack("nodes (node @ depth)", [f"{lo[0]} @ 0"]), variables(("depths", depths)), at="depths = []")
        result = True
        while st:
            k, d = st.pop()
            l, r = nodes[k][1]
            if l is None and r is None:
                leaves.append(k)
                if d not in depths:
                    depths.append(d)
                    if len(depths) > 2 or (len(depths) == 2 and abs(depths[0] - depths[1]) > 1):
                        v.frame(f"Leaf `{lo[k]}` at depth {d}. Now the leaf depths are {depths}: {'three different depths' if len(depths) > 2 else 'two depths more than 1 apart'}. Not superbalanced: return `False`.",
                                tree("tree", nodes, 0, bad=[k], ok=leaves[:-1], notes={x: f"d={dd}" for x, dd in st} | {k: f"leaf d={d}"}),
                                stack("nodes (node @ depth)", [f"{lo[x]} @ {dd}" for x, dd in st]), variables(("depths", depths)), at="return False")
                        result = False
                        break
                    v.frame(f"Leaf `{lo[k]}` at a new depth, {d}. Depths seen: {depths}. Still fine.",
                            tree("tree", nodes, 0, hl=[k], ok=leaves[:-1], notes={k: f"leaf d={d}"}),
                            stack("nodes (node @ depth)", [f"{lo[x]} @ {dd}" for x, dd in st]), variables(("depths", depths)), at="depths.append(depth)")
                else:
                    v.frame(f"Leaf `{lo[k]}` at depth {d}, which we've already seen. Nothing new.",
                            tree("tree", nodes, 0, hl=[k], ok=leaves[:-1], notes={k: f"leaf d={d}"}),
                            stack("nodes (node @ depth)", [f"{lo[x]} @ {dd}" for x, dd in st]), variables(("depths", depths)))
            else:
                for c in (l, r):
                    if c is not None:
                        st.append((c, d + 1))
                v.frame(f"`{lo[k]}` isn't a leaf. Push its children with depth {d + 1}.",
                        tree("tree", nodes, 0, sel=None, hl=[k], ok=leaves, notes={x: f"d={dd}" for x, dd in st}),
                        stack("nodes (node @ depth)", [f"{lo[x]} @ {dd}" for x, dd in st], hl_top=True), variables(("depths", depths)),
                        at="nodes.append((node.left, depth + 1))")
        if result:
            v.frame(f"The stack is empty and every leaf depth is in {sorted(depths)}: superbalanced. Return `True`.",
                    tree("tree", nodes, 0, ok=list(nodes)), variables(("depths", depths)), at="return True")
        out.append(v.out())
    return out


BALANCED = problem(
    pid="ic-balanced-binary-tree",
    title="Balanced Binary Tree",
    file="balanced_binary_tree.py",
    difficulty="Hard",
    issues=[227, 425, 521, 553, 585],
    func="is_balanced",
    params="tree_root",
    helpers=TREE_NODE,
    statement="""
Call a binary tree **superbalanced** if the difference between the depths of **any two leaf nodes** is at most one. (A leaf has no children. The root is at depth 0.)

Write a function that returns `True` if a binary tree is superbalanced. An empty tree counts as superbalanced.

The tests build trees with `build_tree(level_order)`: values row by row, left to right, with `None` for a missing child (a missing node gets no child slots of its own).
""",
    examples=[
        "build_tree([5, 3, 8, 1, 4, 7, 9])  (all leaves at depth 2)        -> True",
        "build_tree([1, 2, 3, 4, None, None, None, 5])  (leaves at 1 and 3) -> False",
    ],
    tests=[
        (([5, 3, 8, 1, 4, 7, 9],), True),
        (([1, 2, 3, 4, None, None, None, 5],), False),
        (([5, 3, 8, 1, 4, 7, 9, 0],), True),
        (([],), True),
        (([1],), True),
        (([1, 2],), True),
        (([1, 2, None, 3],), True),
        (([1, 2, 3, 4, 5, 6, 7, 8, 9],), True),
        (([1, 2, 3, 4, None, None, None, 5, 6],), False),
        (([1, 2, 3, 4, 5, None, None, 6],), False),
        (([1, 2, 3, 4, 5, None, None, 6, 7, 8, 9],), False),
    ],
    call="""
return is_balanced(build_tree(args[0]))
""",
    show="""
return f"build_tree({args[0]!r})" """,
    solution='''
def is_balanced(tree_root):
    if tree_root is None:
        return True
    depths = []  # the distinct depths where we've found a leaf
    nodes = [(tree_root, 0)]
    while nodes:
        node, depth = nodes.pop()
        if not node.left and not node.right:
            if depth not in depths:
                depths.append(depth)
                if len(depths) > 2 or (len(depths) == 2 and abs(depths[0] - depths[1]) > 1):
                    return False
        else:
            if node.left:
                nodes.append((node.left, depth + 1))
            if node.right:
                nodes.append((node.right, depth + 1))
    return True
''',
    approach="depth-first walk carrying each node's depth; record distinct leaf depths and stop as soon as there are three, or two that differ by more than one.",
    complexity="O(n) time, O(n) space (the stack is O(height) for a balanced tree)",
    teach=r"""
# Balanced Binary Tree

## The problem in plain words

Look only at the **leaves** (nodes with no children). Write down each leaf's depth. If the shallowest leaf and the deepest leaf are at most 1 apart, the tree is superbalanced.

This is Interview Cake's own definition, and it's stricter than the textbook "height-balanced" definition (where each node's two subtrees differ in height by at most 1). Read definitions carefully in interviews; ask if one is ambiguous.

## Work an example by hand

```
        1
       / \
      2   3        leaf 3 is at depth 1
     /
    4
   /
  5                leaf 5 is at depth 3
```

Depths 1 and 3 differ by 2. Not superbalanced.

## Start with brute force

Collect every leaf's depth in a list, then compare `max(depths) - min(depths) <= 1`. That's honestly fine: O(n) time.

## Why you can do better

The brute force always walks the **entire** tree and stores a depth per leaf. You can often stop early: the moment you've seen leaf depths that can't work, the answer is `False` and the rest of the tree doesn't matter.

## The key insight

You never need more than **two distinct leaf depths** in a superbalanced tree, and those two must be adjacent (like 2 and 3). So keep a tiny list of distinct depths seen so far. The moment it holds:

- **three** different depths, or
- **two** depths that are more than 1 apart,

return `False`. The list never grows beyond 3 items.

To know each leaf's depth, **carry the depth along** with each node as you walk: the root has depth 0, and every child's depth is its parent's plus 1.

## The better way, step by step

1. An empty tree: return `True`.
2. `depths = []`, `nodes = [(tree_root, 0)]`.
3. While `nodes` isn't empty, pop `(node, depth)`:
   - **Leaf:** if `depth` isn't in `depths`, append it, then check the two failure conditions and return `False` if either holds.
   - **Not a leaf:** push each existing child with `depth + 1`.
4. Return `True`.

Depth-first is a good choice here: it reaches leaves quickly, so it finds a deep leaf (and a possible failure) sooner than a level-by-level walk would.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** Each node is pushed and popped at most once; it can stop earlier.
- **Space: O(n)** in the worst case for the stack, and O(log n) for a balanced tree. `depths` never holds more than 3 items.

## Common mistakes

- **Treating `None` children as leaves.** A node with one child isn't a leaf.
- **Comparing heights of subtrees** (the textbook definition) when the problem asks about leaf depths.
- **Forgetting to carry the depth** and trying to compute it afterwards.

## Edge cases to test

- Empty tree, one node, a root with one child.
- A tree whose leaves sit at exactly two adjacent depths.
- Three distinct depths where each neighbor differs by only 1 (like 1, 2, 3): still `False`.
""",
    hints=[
        ("Which nodes does the definition care about?",
         "Only the leaves, nodes with no children, and their depths."),
        ("How do you know a node's depth while walking the tree?",
         "Carry it: push (child, depth + 1) whenever you push a child."),
        ("What's the most number of distinct leaf depths a superbalanced tree can have?",
         "Two, and they must differ by exactly 1."),
        ("When can you stop and return False?",
         "As soon as you've seen three distinct leaf depths, or two that differ by more than 1."),
    ],
    cards=[
        ("Superbalanced tree: definition?",
         "The depths of any two leaves differ by at most one."),
        ("Superbalanced check: what do you track, and when do you bail out?",
         "Distinct leaf depths; bail when there are three, or two more than 1 apart."),
    ],
    viz=balanced_viz,
)


# ---------------------------------------------------------------------------
# Binary Search Tree Checker
# ---------------------------------------------------------------------------

def _fmt(b):
    return "-∞" if b == float("-inf") else "∞" if b == float("inf") else str(b)


def bst_viz():
    out = []
    for lo, title in (([50, 30, 80, 20, 40, 70, 90], "A valid BST"), ([50, 30, 80, 20, 60, 70, 90], "60 hides in the wrong subtree")):
        nodes = level_nodes(lo)
        v = Viz(title, "each node must fall strictly inside the bounds its ancestors give it")
        st = [(0, float("-inf"), float("inf"))]
        done = []
        bounds = {0: "(-∞, ∞)"}
        v.frame("The root can be anything: bounds `(-∞, ∞)`. Going left, a child inherits the parent's value as its **upper** bound; going right, as its **lower** bound.",
                tree("tree", nodes, 0, notes=bounds), at="node_and_bounds_stack = [(root, -float(\"inf\"), float(\"inf\"))]")
        good = True
        while st:
            k, lb, ub = st.pop()
            val = lo[k]
            if not (lb < val < ub):
                v.frame(f"`{val}` must be between {_fmt(lb)} and {_fmt(ub)}, and it isn't. Its parent was fine with it, but an ancestor wasn't: return `False`.",
                        tree("tree", nodes, 0, bad=[k], ok=done, notes={k: f"({_fmt(lb)}, {_fmt(ub)})"}), variables(("value", val), ("lower", _fmt(lb)), ("upper", _fmt(ub))),
                        at="return False")
                good = False
                break
            done.append(k)
            l, r = nodes[k][1]
            nb = {}
            if l is not None:
                st.append((l, lb, val))
                nb[l] = f"({_fmt(lb)}, {val})"
            if r is not None:
                st.append((r, val, ub))
                nb[r] = f"({val}, {_fmt(ub)})"
            v.frame(f"`{val}` is inside ({_fmt(lb)}, {_fmt(ub)}). ✓" + (f" Push its children with tighter bounds." if nb else " It's a leaf."),
                    tree("tree", nodes, 0, hl=[k], ok=done[:-1], notes=nb | {k: f"({_fmt(lb)}, {_fmt(ub)})"}),
                    variables(("value", val), ("lower", _fmt(lb)), ("upper", _fmt(ub))),
                    at="node_and_bounds_stack.append((node.left, lower_bound, node.value))" if nb else "if node.value <= lower_bound or node.value >= upper_bound:")
        if good:
            v.frame("Every node fit inside its bounds: it's a valid BST. Return `True`.", tree("tree", nodes, 0, ok=list(nodes)), at="return True")
        out.append(v.out())
    return out


BST = problem(
    pid="ic-bst-checker",
    title="Binary Search Tree Checker",
    file="bst_checker.py",
    difficulty="Medium",
    issues=[228, 426, 522, 554, 586, 621],
    func="is_binary_search_tree",
    params="root",
    helpers=TREE_NODE,
    statement="""
Write a function that checks whether a binary tree is a valid **binary search tree**: for every node, every value in its **left subtree** is smaller than it, and every value in its **right subtree** is larger. Assume the values are distinct.

An empty tree is a valid BST.
""",
    examples=[
        "build_tree([50, 30, 80, 20, 40, 70, 90]) -> True",
        "build_tree([50, 30, 80, 20, 60, 70, 90]) -> False   (60 is in 50's left subtree)",
    ],
    tests=[
        (([50, 30, 80, 20, 40, 70, 90],), True),
        (([50, 30, 80, 20, 60, 70, 90],), False),
        (([],), True),
        (([1],), True),
        (([2, 1, 3],), True),
        (([2, 3, 1],), False),
        (([10, 5, 15, None, None, 6, 20],), False),
        (([8, 4, 12, 2, 6, 10, 14, 1, 3, 5, 7, 9, 11, 13, 15],), True),
        (([8, 4, 12, 2, 6, 10, 14, 1, 3, 5, 9, 9.5, 11, 13, 15],), False),
    ],
    call="""
return is_binary_search_tree(build_tree(args[0]))
""",
    show="""
return f"build_tree({args[0]!r})" """,
    solution='''
def is_binary_search_tree(root):
    if root is None:
        return True
    node_and_bounds_stack = [(root, -float("inf"), float("inf"))]
    while node_and_bounds_stack:
        node, lower_bound, upper_bound = node_and_bounds_stack.pop()
        if node.value <= lower_bound or node.value >= upper_bound:
            return False
        if node.left:
            node_and_bounds_stack.append((node.left, lower_bound, node.value))
        if node.right:
            node_and_bounds_stack.append((node.right, node.value, upper_bound))
    return True
''',
    approach="depth-first walk carrying each node's allowed (lower, upper) range from its ancestors; going left tightens the upper bound, going right the lower.",
    complexity="O(n) time, O(n) space",
    teach=r"""
# Binary Search Tree Checker

## The problem in plain words

Check the BST rule everywhere: every node is **bigger than everything to its left below it** and **smaller than everything to its right below it**.

## Work an example by hand

```
         50
       /    \
     30      80
    /  \    /  \
  20   60  70   90
```

Check each node against its children only: 30 has 20 on the left (smaller ✓) and 60 on the right (bigger ✓). 50 has 30 and 80 ✓. Everything passes. **But it's not a BST.** 60 is in 50's *left* subtree, and 60 > 50. If you searched this tree for 60, you'd go right at 50 and never find it.

That's the trap. Checking parent against child isn't enough.

## Start with brute force

For every node, scan its entire left subtree to check everything is smaller, and its entire right subtree to check everything is larger. That's correct, but each node rescans everything below it: **O(n²)** in the worst case.

## Another simple correct approach

An **in-order** walk (left subtree, node, right subtree) of a BST visits values in increasing order. So walk in order and check each value is bigger than the previous one. That's O(n), and it's a fine answer.

## The key insight: carry bounds down

Every node inherits limits from **all** its ancestors, and those limits can be summarized as just two numbers: a lower bound and an upper bound.

- The root can be anything: `(-∞, ∞)`.
- Going **left** from a node with value v: everything down there must be less than v. The child keeps the parent's lower bound and gets **v as its upper bound**.
- Going **right**: the child keeps the parent's upper bound and gets **v as its lower bound**.

In the example, 30 gets `(-∞, 50)`, so 30's right child gets `(30, 50)`. 60 isn't inside `(30, 50)`. Caught.

## The better way, step by step

1. Empty tree: `True`.
2. Push `(root, -inf, inf)` onto a stack.
3. While the stack isn't empty, pop `(node, lower, upper)`:
   1. If `node.value <= lower` or `node.value >= upper`, return `False`.
   2. Push the left child with `(lower, node.value)`.
   3. Push the right child with `(node.value, upper)`.
4. Return `True`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** Each node is checked once.
- **Space: O(n)** for the stack in the worst case (a lopsided tree), O(log n) when balanced.

## Common mistakes

- **Only comparing parents with children.** The classic wrong answer.
- **Using 0 or a huge number as the starting bound.** Negative values or very big values break it. Use `float("-inf")` and `float("inf")`.
- **Using `<` vs `<=` carelessly.** With distinct values, a node equal to a bound is a violation, so the check is `<=` / `>=`.

## Edge cases to test

- A node deep down that violates a bound set at the root.
- A perfectly valid larger tree.
- Two-node trees going each way.
""",
    hints=[
        ("Is it enough to check that each node's left child is smaller and right child is bigger?",
         "No. A node deep in the left subtree could still be bigger than the root; that breaks the BST rule."),
        ("For any node, what range of values is it allowed to have?",
         "A range set by its ancestors: below some upper bound and above some lower bound."),
        ("You go from a node with value v to its left child. How do the bounds change?",
         "The upper bound becomes v; the lower bound stays the same. Going right, the lower bound becomes v."),
        ("How do you visit every node while carrying those bounds?",
         "A stack of (node, lower, upper) tuples, starting with (root, -inf, inf)."),
    ],
    cards=[
        ("BST checker: why isn't comparing each node with its children enough?",
         "The rule covers whole subtrees; a node deep on the left can still exceed the root."),
        ("BST checker: what travels with each node?",
         "Its allowed (lower, upper) range; left child gets (lower, node.value), right gets (node.value, upper)."),
        ("A second O(n) way to check a BST?",
         "In-order traversal must produce strictly increasing values."),
    ],
    viz=bst_viz,
)


# ---------------------------------------------------------------------------
# 2nd Largest Item in a Binary Search Tree
# ---------------------------------------------------------------------------

def second_viz():
    out = []
    for lo, title in (([50, 30, 80, 20, 40, 70, 90], "The largest is a leaf"),
                      ([50, 30, 80, 20, 40, 60, None, None, None, None, None, None, 70], "The largest has a left subtree")):
        nodes = level_nodes(lo)
        v = Viz(title, "walk right; watch what the largest node looks like")
        k = 0
        path = []
        v.frame("The largest value in a BST is the rightmost node: keep going right until you can't.", tree("tree", nodes, 0, hl=[0]), at="current = root_node")
        while True:
            l, r = nodes[k][1]
            path.append(k)
            if r is None and l is not None:
                v.frame(f"`{lo[k]}` has no right child, so it's the **largest**. It has a left subtree, so the 2nd largest is the largest thing in that subtree.",
                        tree("tree", nodes, 0, ok=[k], sel=None, hl=[l], dim=[x for x in nodes if x not in path and x != l]),
                        at="return find_largest(current.left)")
                k = l
                while nodes[k][1][1] is not None:
                    k = nodes[k][1][1]
                    v.frame("Find the largest in that subtree: go right.", tree("tree", nodes, 0, hl=[k]), at="current = current.right")
                v.frame(f"`{lo[k]}` is the 2nd largest.", tree("tree", nodes, 0, ok=[k]), at="return current.value")
                break
            if r is not None and nodes[r][1][0] is None and nodes[r][1][1] is None:
                v.frame(f"`{lo[k]}`'s right child `{lo[r]}` is a leaf, so `{lo[r]}` is the largest and its parent `{lo[k]}` is the 2nd largest.",
                        tree("tree", nodes, 0, ok=[k], hl=[r]), at="return current.value  # current is")
                break
            v.frame(f"At `{lo[k]}`: the right child has its own children, so the largest is further down. Go right.",
                    tree("tree", nodes, 0, hl=[r], sel=None, ok=None, dim=[x for x in nodes if x not in path and x != r]), at="current = current.right  # keep")
            k = r
        out.append(v.out())
    return out


SECOND = problem(
    pid="ic-second-largest-bst",
    title="2nd Largest Item in a Binary Search Tree",
    file="second_largest_bst.py",
    difficulty="Hard",
    issues=[320, 418, 546, 578, 611],
    func="find_second_largest",
    params="root_node",
    helpers=TREE_NODE,
    statement="""
Write a function to find the **2nd largest value** in a binary search tree. Values are distinct.

Raise `ValueError` if the tree has fewer than two nodes.
""",
    examples=[
        "build_tree([50, 30, 80, 20, 40, 70, 90]) -> 80",
        "build_tree([5, 3]) -> 3",
    ],
    tests=[
        (([50, 30, 80, 20, 40, 70, 90],), 80),
        (([50, 30, 80, 20, 40, 60, None, None, None, None, None, None, 70],), 70),
        (([5, 3],), 3),
        (([5, None, 8],), 5),
        (([5, 3, None, 1, 4],), 4),
        (([5],), "ValueError"),
        (([],), "ValueError"),
        (([10, 5, 20, None, None, 15, 30, 12, 17, 25, 40],), 30),
        (([10, 5, 20, None, None, 15, 30, 12, 17, 25, None],), 25),
    ],
    call="""
try:
    return find_second_largest(build_tree(args[0]))
except ValueError:
    return "ValueError"
""",
    show="""
return f"build_tree({args[0]!r})" """,
    solution='''
def find_largest(root_node):
    current = root_node
    while current.right:
        current = current.right
    return current.value


def find_second_largest(root_node):
    if root_node is None or (root_node.left is None and root_node.right is None):
        raise ValueError("Tree must have at least 2 nodes")
    current = root_node
    while current:
        # Case 1: current is the largest and has a left subtree:
        # the 2nd largest is the largest item in that subtree
        if current.left and not current.right:
            return find_largest(current.left)
        # Case 2: current is the parent of the largest, and the largest has no children
        if current.right and not current.right.left and not current.right.right:
            return current.value  # current is the parent of the largest
        current = current.right  # keep walking toward the largest
''',
    approach="walk right toward the largest node; if the largest has a left subtree the answer is that subtree's largest, otherwise it's the largest node's parent.",
    complexity="O(h) time for height h, O(1) space",
    teach=r"""
# 2nd Largest Item in a Binary Search Tree

## The problem in plain words

In a BST, find the second biggest value without looking at the whole tree.

## First, find the largest

In a BST, bigger values are always to the right. So the largest value is the **rightmost** node: start at the root and keep going right until there's no right child. That's O(h), the height of the tree.

## Work an example by hand

```
         50
       /    \
     30      80
    /  \    /  \
  20   40  70   90
```

Largest: 50 → 80 → 90. 90 has no children. The second largest is its parent, **80**.

Now a trickier tree:

```
         50
       /    \
     30      80
            /
          60
            \
             70
```

Largest: 50 → 80, and 80 has no right child, so **80** is the largest. But its parent, 50, isn't the second largest: 60 and 70 are both bigger than 50. The second largest is **the largest value in 80's left subtree**: 60 → 70. **70**.

## Start with brute force

Do an in-order walk (which visits values in increasing order) and take the second-to-last value. That's O(n) time and O(h) or O(n) space.

## Why you can do better

It visits every node, but the answer is always near the right edge of the tree. You only need to walk down that edge.

## The key insight: two cases

Walk right from the root. At each node `current`, check:

1. **`current` is the largest and has a left subtree** (it has a left child but no right child): the answer is the largest value in that left subtree.
2. **`current`'s right child is the largest and is a leaf** (the right child has no children): the answer is `current` itself, the parent of the largest.

If neither applies, move right and check again. One of the two must happen by the time you reach the largest node.

## The better way, step by step

1. If the tree has fewer than two nodes, raise `ValueError`.
2. Write `find_largest(node)`: go right until you can't, return that value.
3. `current = root_node`. Loop:
   - If `current.left` exists and `current.right` doesn't: return `find_largest(current.left)`.
   - If `current.right` exists and it has no children: return `current.value`.
   - `current = current.right`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(h)**, where h is the height. That's O(log n) for a balanced tree and O(n) for a lopsided one.
- **Space: O(1).** It's a loop, so no recursion stack.

## Common mistakes

- **Always returning the parent of the largest.** Wrong when the largest has a left subtree (the second example).
- **Forgetting the root can be the largest.** If the root has no right child, case 1 applies right away.
- **Not validating the input.** A one-node tree has no second largest.

## Edge cases to test

- A root with only a left child, and with only a right child.
- The largest has a left subtree with its own right branch.
- Fewer than two nodes.
""",
    hints=[
        ("Where is the largest value in a BST?",
         "The rightmost node: keep going right from the root until there's no right child."),
        ("If the largest node is a leaf, where is the 2nd largest?",
         "Its parent."),
        ("If the largest node has a left subtree, is its parent still the answer?",
         "No. Everything in that left subtree is bigger than the parent; the answer is the largest value in that subtree."),
        ("How do you check both cases while walking right?",
         "At each node: has a left child but no right child (case 1), or its right child is a leaf (case 2). Otherwise go right."),
    ],
    cards=[
        ("2nd largest in a BST: the two cases?",
         "Largest has a left subtree: answer is that subtree's largest. Largest is a leaf: answer is its parent."),
        ("2nd largest in a BST: complexity?",
         "O(h) time, O(1) space: you only walk down the right edge."),
    ],
    viz=second_viz,
)


# ---------------------------------------------------------------------------
# MillionGazillion
# ---------------------------------------------------------------------------

def _trie_nodes(trie):
    nodes, k = {}, [0]

    def walk(d, label):
        me = k[0]
        k[0] += 1
        kids = []
        nodes[me] = [label, kids]
        for ch in sorted(x for x in d if x != "*"):
            kids.append(walk(d[ch], ch))
        if "*" in d:
            end = k[0]
            k[0] += 1
            nodes[end] = ["*", []]
            kids.append(end)
        return me
    walk(trie, "root")
    return {i: (v, c) for i, (v, c) in nodes.items()}


def _path_ids(nodes, word):
    path, cur = [0], 0
    for ch in word:
        nxt = [c for c in nodes[cur][1] if nodes[c][0] == ch]
        if not nxt:
            break
        cur = nxt[0]
        path.append(cur)
    return path


def trie_viz():
    words = ["cake", "cat", "car", "cat", "ca"]
    v = Viz("Shared prefixes", f"add_word for {words}")
    trie = {}
    nodes = _trie_nodes(trie)
    v.frame("The trie starts as an empty root. Each edge is one character; a `*` child marks 'a word ends here'.",
            tree("trie", nodes, 0, binary=False), at="self.root_node = {}")
    for w in words:
        node, new_chars = trie, []
        for ch in w:
            if ch not in node:
                node[ch] = {}
                new_chars.append(ch)
            node = node[ch]
        is_new = "*" not in node
        node["*"] = {}
        nodes = _trie_nodes(trie)
        path = _path_ids(nodes, w)
        end = [c for c in nodes[path[-1]][1] if nodes[c][0] == "*"]
        if new_chars:
            cap = f"Add `{w}`: walk the existing characters and create nodes for {', '.join(f'`{c}`' for c in new_chars)}. Mark the end. New word: `True`."
        elif is_new:
            cap = f"Add `{w}`: every character already exists (it's a prefix of a stored word), but there's no `*` marker there yet. Add it: `True`."
        else:
            cap = f"Add `{w}`: the whole path exists **and** ends in `*`. Already stored: return `False`."
        v.frame(cap, tree("trie", nodes, 0, binary=False, hl=path, ok=end if is_new else None, bad=None if is_new else end),
                variables(("word", w), ("add_word returns", is_new)),
                at="return False" if not is_new else ("current_node[char] = {}" if new_chars else "current_node[self.END_OF_WORD] = {}"))
    v.frame("Five adds, but `c` and `a` are stored once and shared by every word. With millions of URLs sharing prefixes like `https://www.`, that sharing is the whole point.",
            tree("trie", nodes, 0, binary=False))
    return v.out()


TRIE = problem(
    pid="ic-million-gazillion",
    title="MillionGazillion",
    file="million_gazillion.py",
    difficulty="Hard",
    issues=[239, 307, 437, 533, 565],
    func="Trie",
    statement="""
You're writing a web crawler that must remember every URL it has visited. Storing millions of full URLs takes too much memory, but they share a lot of prefixes (`www.`, `google.com/`…).

Build a `Trie` class with a method `add_word(word)` that stores a string and returns **`True` if the word wasn't already stored**, `False` if it was. A prefix of a stored word (`"goo"` after `"google.com"`) is a different word and is new the first time it's added.
""",
    examples=[
        't = Trie(); t.add_word("google.com") -> True; t.add_word("google.com") -> False',
        't.add_word("goo") -> True;  t.add_word("goo") -> False',
    ],
    stub_code='''
class Trie:
    def __init__(self):
        pass

    def add_word(self, word):
        pass
''',
    tests=[
        ((["google.com", "google.com", "goo", "goo", "google.co"],), [True, False, True, False, True]),
        ((["a"],), [True]),
        ((["", ""],), [True, False]),
        ((["cake", "cat", "car", "cat", "ca", "cake"],), [True, True, True, False, True, False]),
        ((["donut.net", "dogpound.com", "donut.net/home", "donut.net"],), [True, True, True, False]),
        ((["abc", "ab", "a", "abc", "ab", "a"],), [True, True, True, False, False, False]),
    ],
    call="""
t = Trie()
return [t.add_word(w) for w in args[0]]
""",
    show="""
return "add_word for " + repr(args[0])[:60] """,
    solution='''
class Trie:
    END_OF_WORD = "End Of Word"

    def __init__(self):
        self.root_node = {}

    def add_word(self, word):
        current_node = self.root_node
        is_new_word = False
        for char in word:
            if char not in current_node:
                is_new_word = True
                current_node[char] = {}
            current_node = current_node[char]
        if self.END_OF_WORD not in current_node:
            is_new_word = True
            current_node[self.END_OF_WORD] = {}
        if not is_new_word:
            return False
        return True
''',
    approach="nested dicts, one level per character, with an end-of-word marker so a prefix of a stored word still counts as new; the word is new if any node or the marker had to be created.",
    complexity="O(k) time per word of length k; space is shared by common prefixes",
    teach=r"""
# MillionGazillion

## The problem in plain words

Keep a set of strings that saves memory when many strings start the same way, and tell whether each added string is new.

## Work an example by hand

Store `cake`, `cat` and `car` as paths from a root, one character per step:

```
root
 └─ c
     └─ a
         ├─ k ─ e ─ *
         ├─ r ─ *
         └─ t ─ *
```

`c` and `a` are stored **once** and shared by all three words. The `*` means "a word ends here". Now add `ca`: the path `c → a` already exists, but there's no `*` after `a`, so `ca` hasn't been stored yet. Add a `*` there. New word.

## Start with brute force

```python
class Trie:
    def __init__(self):
        self.seen = set()

    def add_word(self, word):
        if word in self.seen:
            return False
        self.seen.add(word)
        return True
```

## Why that falls short

It's fast (O(k) to hash a k-character string) but stores every URL **in full**. A million URLs that all start with `https://www.` store that prefix a million times. The problem is about memory.

## The key insight

A **trie** (from re*trie*val) stores each character as a step in a tree. Strings with a common prefix share the nodes for that prefix. In Python the natural node is a **dict** that maps a character to the child dict.

Two details make it work:

1. **The end marker.** Without it, you couldn't tell "goo was added" from "goo is just a prefix of google.com". Put a special key (one that can't be a real character) in the dict where a word ends.
2. **Deciding "new".** A word is new if you had to **create any node** along the way, or if the final node **didn't have the end marker** yet.

## The better way, step by step

1. `__init__`: `self.root_node = {}`.
2. `add_word(word)`:
   1. `current_node = self.root_node`, `is_new_word = False`.
   2. For each character: if it isn't a key in `current_node`, create `current_node[char] = {}` and set `is_new_word = True`. Then step into `current_node[char]`.
   3. If the end marker isn't in `current_node`, add it and set `is_new_word = True`.
   4. Return `is_new_word`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(k)** per word of length k.
- **Space:** at most one node per character over all words, and much less when prefixes are shared. In Python, a dict per node has real overhead, so the memory win shows up at scale (and in languages with compact node arrays). Saying that honestly in an interview is a plus.

## Common mistakes

- **No end marker.** Then `goo` after `google.com` wrongly returns `False`.
- **Using a real character as the marker.** If the marker is `"."`, the word `"goo."` and the marker collide. Use something that can't appear, like a long sentinel string.
- **Returning `True` only when a node was created.** That misses words that are prefixes of stored words.

## Edge cases to test

- Adding the same word twice.
- Adding a prefix after the longer word, and the longer word after the prefix.
- The empty string.
""",
    hints=[
        ("Many URLs start the same way. How could you store a shared start only once?",
         "A tree where each step is a character: words with the same prefix share the same path from the root."),
        ("What Python type makes a good trie node?",
         "A dict from character to child dict."),
        ("After adding 'google.com', how do you tell whether 'goo' was added or is only a prefix?",
         "Put an end-of-word marker key in the dict where each word ends."),
        ("When is the word you're adding new?",
         "If you created any node on the way, or the final node had no end marker yet."),
    ],
    cards=[
        ("Trie: why the end-of-word marker?",
         "To tell a stored word apart from a prefix of a longer stored word."),
        ("Trie add_word: when is the word new?",
         "If any node had to be created, or the last node lacked the end marker."),
        ("Trie: time per word?",
         "O(k) for a word of length k."),
    ],
    viz=trie_viz,
)


PROBLEMS = [BST, BALANCED, SECOND, TRIE]
