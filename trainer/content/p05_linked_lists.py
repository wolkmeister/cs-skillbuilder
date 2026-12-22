"""Pattern 05: linked lists. Five Interview Cake problems."""

import math
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build"))
from iclib import (problem, Viz, array, linked, graph, variables, text)  # noqa: E402

NODE = '''
class LinkedListNode:
    def __init__(self, value):
        self.value = value
        self.next = None


def build(values):
    """Make a linked list from a Python list and return its head (or None)."""
    head = None
    for value in reversed(values):
        node = LinkedListNode(value)
        node.next = head
        head = node
    return head


def to_list(head, limit=1000):
    """Read a linked list back into a Python list (stops at limit, in case of a cycle)."""
    out = []
    while head and len(out) < limit:
        out.append(head.value)
        head = head.next
    return out
'''

MODULE = {
    "id": "ic-05",
    "title": "Linked lists",
    "folder": "dsa/05-linked-lists",
    "lesson": r"""
# Linked lists

A linked list is a chain of **nodes**. Each node holds a value and a pointer (`next`) to the following node; the last node's `next` is `None`. You hold on to the list by its first node, the **head**.

```python
class LinkedListNode:
    def __init__(self, value):
        self.value = value
        self.next = None
```

## What it's good and bad at

| operation | Python list | linked list |
|---|---|---|
| read item i | O(1) | O(i): walk from the head |
| insert or delete at the front | O(n): everything shifts | O(1): rewire one pointer |
| insert or delete after a node you hold | O(n) | O(1) |
| extra memory | compact | one pointer per item |

You'll rarely build one in Python for real, but interviewers love them because every problem is about **pointer manipulation** you can't fake.

## The moves you'll use

**Walk it.** `current = head; while current: ...; current = current.next`.

**Rewire it.** Changing `node.next` changes the structure. Before you overwrite a `next`, save whatever you'll still need, or that part of the list is lost for good.

**Two pointers.** Linked lists bring back the two-pointer pattern in two forms:

- **A fixed gap** (Kth to Last): move one pointer k steps ahead, then move both until the leader hits the end. The trailer is k from the end.
- **Fast and slow** (Cycle, BEAST MODE): `slow` moves one step, `fast` moves two. If there's a loop, `fast` eventually laps `slow` and they land on the same node. If there isn't, `fast` falls off the end.

## The reversal pattern

```python
previous = None
current = head
while current:
    next_node = current.next    # save it before you overwrite it
    current.next = previous     # turn this arrow around
    previous = current          # step both forward
    current = next_node
return previous                 # the old tail is the new head
```

## How to spot it

- You're handed a `head` or a single node.
- "In place", "O(1) space" with a chain of things.
- Anything about cycles, loops, or "where does this repeat?", even in a plain list of numbers (BEAST MODE).

## The checklist

1. What if the list is empty (`head is None`) or has one node?
2. Before every `x.next = ...`, have you saved what you'll still need?
3. When a pointer moves two steps, did you check both steps exist (`fast and fast.next`)?
4. What do you return: a node, a value, or nothing?
""",
    "cards": [
        ("Linked list vs Python list: what's O(1) for a linked list but O(n) for a Python list?",
         "Inserting or deleting at the front (or after a node you already hold)."),
        ("The golden rule before overwriting node.next?",
         "Save anything you'll still need (usually the old next) or that part of the list is lost."),
        ("Fast and slow pointers: why does fast need the 'fast and fast.next' check?",
         "Fast moves two steps; both the next node and the one after it must exist or you'll hit None."),
    ],
}


def primer_viz():
    v = Viz("Fast and slow pointers", "Find the middle of 1 → 2 → 3 → 4 → 5")
    vals = [1, 2, 3, 4, 5]
    s = f = 0
    v.frame("Both start at the head. Slow moves one node per step, fast moves two.", linked("list", vals, ptr={"slow": s, "fast": f}, hl=[s]))
    while f + 2 < len(vals):
        s += 1
        f += 2
        v.frame("One step for slow, two for fast.", linked("list", vals, ptr={"slow": s, "fast": f}, hl=[s], sel=[f]))
    v.frame("Fast can't take two more steps. Slow covered half the distance, so it's at the middle.", linked("list", vals, ptr={"slow": s, "fast": f}, ok=[s]))
    return v.out()


MODULE["primer_viz"] = primer_viz


def _nodes(vals, ptr, nxt=None, **kw):
    return linked("nodes", vals, nxt=nxt, ptr=ptr, **kw)


# ---------------------------------------------------------------------------
# Reverse A Linked List
# ---------------------------------------------------------------------------

def reverse_viz():
    vals = ["A", "B", "C", "D"]
    nxt = [1, 2, 3, None]
    v = Viz("Turning the arrows around", "A → B → C → D")
    prev, cur = None, 0

    def ptrs(prev, cur, nn=None):
        p = {}
        if prev is not None:
            p["previous"] = prev
        p["current"] = cur if cur is not None else len(vals)
        if nn is not None:
            p["next_node"] = nn
        return p
    v.frame("`previous` starts as `None` (nothing is behind the head yet) and `current` at the head.",
            _nodes(vals, ptrs(prev, cur), nxt), variables(("previous", "None"), ("current", "A")), at="previous_node = None")
    while cur is not None:
        nn = nxt[cur]
        v.frame(f"Save `{vals[cur]}`'s next node ({vals[nn] if nn is not None else 'None'}) before touching its arrow, or we'd lose the rest of the list.",
                _nodes(vals, ptrs(prev, cur, nn), nxt, hl=[cur]), variables(("previous", vals[prev] if prev is not None else "None"), ("current", vals[cur]), ("next_node", vals[nn] if nn is not None else "None")),
                at="next_node = current_node.next")
        nxt[cur] = prev
        v.frame(f"Point `{vals[cur]}` back at {vals[prev] if prev is not None else 'None'}. This arrow is now reversed.",
                _nodes(vals, ptrs(prev, cur, nn), nxt, ok=[cur]), variables(("previous", vals[prev] if prev is not None else "None"), ("current", vals[cur]), ("next_node", vals[nn] if nn is not None else "None")),
                at="current_node.next = previous_node")
        prev, cur = cur, nn
        v.frame("Step forward: `previous` becomes this node, `current` becomes the saved next node.",
                _nodes(vals, ptrs(prev, cur), nxt, ok=list(range(prev + 1))), variables(("previous", vals[prev]), ("current", vals[cur] if cur is not None else "None")),
                at="current_node = next_node")
    v.frame("`current` fell off the end. `previous` is the old tail, `D`, which is the new head: D → C → B → A.",
            _nodes(vals, {"new head": prev}, nxt, ok=list(range(4))), at="return previous_node")
    return v.out()


REVERSE = problem(
    pid="ic-reverse-linked-list",
    title="Reverse A Linked List",
    file="reverse_linked_list.py",
    difficulty="Medium",
    issues=[308, 438, 534, 566, 598],
    func="reverse",
    params="head_of_list",
    helpers=NODE,
    statement="""
Write a function that **reverses a linked list in place** and returns the new head. Reuse the existing nodes: don't create new ones.

The list is made of `LinkedListNode` objects (provided). The tests build lists with `build([...])` and read your result with `to_list(head)`.
""",
    examples=[
        "reverse(build([1, 2, 3, 4]))  ->  the list 4 -> 3 -> 2 -> 1",
        "reverse(None) -> None",
    ],
    tests=[
        (([1, 2, 3, 4],), [4, 3, 2, 1]),
        (([1],), [1]),
        (([],), []),
        (([1, 2],), [2, 1]),
        ((["a", "b", "c"],), ["c", "b", "a"]),
        (([5, 5, 6],), [6, 5, 5]),
    ],
    call="""
head = build(args[0])
before = set()
node = head
while node:
    before.add(id(node))
    node = node.next
new_head = reverse(head)
after = set()
node = new_head
while node and len(after) < 1000:
    after.add(id(node))
    node = node.next
if before != after:
    return "made new nodes instead of reusing them"
return to_list(new_head)
""",
    show="""
return f"build({args[0]!r})" """,
    solution='''
def reverse(head_of_list):
    current_node = head_of_list
    previous_node = None
    while current_node:
        next_node = current_node.next
        current_node.next = previous_node
        previous_node = current_node
        current_node = next_node
    return previous_node
''',
    approach="walk the list once with previous and current pointers, saving next before pointing each node back at previous; previous ends as the new head.",
    complexity="O(n) time, O(1) space",
    teach=r"""
# Reverse A Linked List

## The problem in plain words

`1 → 2 → 3 → 4` must become `4 → 3 → 2 → 1`, using the **same node objects**. Only the `next` pointers change.

## Work an example by hand

Think of each arrow separately. The arrow `1 → 2` must become `2 → 1`, which means **node 2's** `next` should point at node 1, and node 1's `next` should become `None` (it's the new tail). Every node just needs its arrow turned around to point at the node **before** it.

The only difficulty: in a singly-linked list, a node doesn't know what's before it. So carry that information along as you walk.

## Start with brute force

Copy the values into a Python list, then write them back in reverse:

```python
def reverse(head):
    values = []
    node = head
    while node:
        values.append(node.value)
        node = node.next
    node = head
    while node:
        node.value = values.pop()
        node = node.next
    return head
```

## Why that falls short

It uses **O(n) extra space** for the copy, and it reverses the values without reversing the list. In real code nodes often carry more than a value, and other code may hold references to specific nodes, so swapping values around isn't the same thing.

## The key insight

Walk the list once with two pointers:

- `current_node`: the node whose arrow you're turning around.
- `previous_node`: the node that should come after it in the reversed list (the one before it in the original).

There's one trap. The moment you write `current_node.next = previous_node`, you've lost your only path to the rest of the list. So **save `current_node.next` first**.

## The better way, step by step

1. `previous_node = None`, `current_node = head_of_list`.
2. While `current_node` isn't `None`:
   1. `next_node = current_node.next` (save the rest of the list).
   2. `current_node.next = previous_node` (turn the arrow around).
   3. `previous_node = current_node` (step forward).
   4. `current_node = next_node` (step forward).
3. Return `previous_node`. It's the old tail, now the head.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** One pass.
- **Space: O(1).** Three pointers, no matter how long the list is.

A recursive version is elegant but uses O(n) space on the call stack, and on a long list it hits Python's recursion limit.

## Common mistakes

- **Overwriting `next` before saving it.** The rest of the list vanishes.
- **Returning `head_of_list`.** After the loop, the original head is the tail; it points to `None`.
- **Forgetting the empty list.** With `head_of_list = None`, the loop doesn't run and `previous_node` is `None`, which is correct. Make sure your version agrees.

## Edge cases to test

- Empty list, one node, two nodes.
- Duplicate values (proves you're moving nodes, not matching values).
""",
    hints=[
        ("To reverse the list, what has to happen to each node's next pointer?",
         "It has to point at the node that was before it. The first node's next becomes None."),
        ("A node doesn't know its predecessor. How can you know it while walking?",
         "Carry it along: keep a previous_node pointer that trails one step behind current_node."),
        ("You set current.next = previous. What did you just lose?",
         "Your only link to the rest of the list. Save current.next in a variable before overwriting it."),
        ("When the loop ends, which pointer is the new head?",
         "previous_node: the last node you processed, which was the old tail."),
    ],
    cards=[
        ("Reverse a linked list: the four lines inside the loop?",
         "next_node = current.next; current.next = previous; previous = current; current = next_node."),
        ("Reverse a linked list: what do you return?",
         "previous_node, the old tail."),
    ],
    viz=reverse_viz,
)


# ---------------------------------------------------------------------------
# Delete Node
# ---------------------------------------------------------------------------

def delete_viz():
    vals = ["A", "B", "C", "D"]
    nxt = [1, 2, 3, None]
    v = Viz("Copy the next node into this one", "Delete B from A → B → C → D, given only B")
    v.frame("We're handed `B` and nothing else. We can't reach `A` to change its arrow, because a singly-linked list has no backwards pointers.",
            _nodes(vals, {"node_to_delete": 1}, nxt, hl=[1]), at="next_node = node_to_delete.next")
    v.frame("Trick: make `B` *become* the node after it. First copy C's value into B.",
            _nodes(["A", "C", "C", "D"], {"node_to_delete": 1, "next_node": 2}, nxt, hl=[1], sel=[2]), at="node_to_delete.value = next_node.value")
    nxt2 = [1, 3, 3, None]
    v.frame("Then copy C's `next` pointer, so B skips over C and points at D.",
            _nodes(["A", "C", "C", "D"], {"node_to_delete": 1}, nxt2, ok=[1], dim=[2]), at="node_to_delete.next = next_node.next")
    v.frame("Reading from the head now gives A → C → D. The value B is gone; technically the old C node is what got unlinked.",
            linked("nodes", ["A", "C", "D"], ok=[1]), text("This can't work on the last node: there's no next node to copy from.", "bad"))
    return v.out()


DELETE = problem(
    pid="ic-delete-node",
    title="Delete Node",
    file="delete_node.py",
    difficulty="Easy",
    issues=[212, 315, 541, 573, 605],
    func="delete_node",
    params="node_to_delete",
    helpers=NODE,
    statement="""
Delete a node from a singly-linked list, **given only a reference to that node**. You don't get the head.

Raise `ValueError` if you're asked to delete the **last** node, since it can't be done this way.
""",
    examples=[
        "a -> b -> c, delete_node(b)  ->  a -> c",
        "a -> b -> c, delete_node(c)  ->  ValueError",
    ],
    tests=[
        ((["a", "b", "c"], 1), ["a", "c"]),
        (([1, 2, 3, 4], 0), [2, 3, 4]),
        (([1, 2, 3, 4], 2), [1, 2, 4]),
        (([1, 2], 0), [2]),
        ((["a", "b", "c"], 2), "ValueError"),
        (([9], 0), "ValueError"),
    ],
    call="""
values, index = args
head = build(values)
node = head
for _ in range(index):
    node = node.next
try:
    delete_node(node)
except ValueError:
    return "ValueError"
return to_list(head)
""",
    show="""
return f"the node at index {args[1]} of build({args[0]!r})" """,
    solution='''
def delete_node(node_to_delete):
    next_node = node_to_delete.next
    if next_node is None:
        raise ValueError("Can't delete the last node with this technique!")
    node_to_delete.value = next_node.value
    node_to_delete.next = next_node.next
''',
    approach="copy the next node's value and next pointer into this node, which unlinks the next node; impossible for the tail.",
    complexity="O(1) time, O(1) space",
    teach=r"""
# Delete Node

## The problem in plain words

Normally, to remove a node from a linked list, you change the **previous** node's `next` to skip it. Here you're only handed the node itself. You can't walk backwards, so you can't reach the previous node.

## Work an example by hand

`A → B → C → D`, and you're holding `B`.

You can't touch `A`. But you can change `B` in any way you like. What if `B` turned itself into a copy of `C`?

- Copy C's value into B: `A → C → C → D` (the second "C" is the old C node).
- Copy C's next pointer into B, so B points at D: `A → C → D`.

From the head, the list now reads `A → C → D`. Mission accomplished. Strictly speaking, the node object that left the list was the old `C`, and the node you were handed now carries C's value.

## Start with brute force

If you had the head, you'd walk from it to find the node before `B` and rewire it, which is O(n). Without the head, there's no brute force at all; you need the trick.

## The key insight

You can't delete **this** node, but you can make it **impersonate the next one** and delete *that* one instead. Two assignments, O(1).

## The catch

There's no next node to impersonate when you're handed the **tail**. Possible workarounds (setting the value to a sentinel, making it "dead") push work onto every other function that reads the list, and they're fragile. The honest answer is to raise an error, and saying so in an interview is part of a good answer.

This technique also has side effects worth naming:

- Any other variable holding a reference to the old `C` node now points at a node that's no longer in the list.
- Anyone holding a reference to `B` will see its value suddenly change to C's.

## The better way, step by step

1. `next_node = node_to_delete.next`.
2. If `next_node` is `None`, raise `ValueError`.
3. `node_to_delete.value = next_node.value`.
4. `node_to_delete.next = next_node.next`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(1).**
- **Space: O(1).**

## Common mistakes

- **Copying only the value.** Then the list reads `A → C → C → D`.
- **Copying only the pointer.** Then B's value stays and C's value disappears: `A → B → D`.
- **Silently doing nothing for the tail.** The caller thinks the node was deleted.

## Edge cases to test

- Deleting the head (works fine: the head becomes a copy of the second node).
- Deleting the second-to-last node.
- Deleting the tail: `ValueError`.
""",
    hints=[
        ("To delete a node normally, which node's pointer changes?",
         "The previous node's next pointer. You can't reach the previous node here."),
        ("You can't change the node before you. What can you change?",
         "This node itself: its value and its next pointer."),
        ("What if this node turned into a copy of the next node?",
         "Copy the next node's value and next pointer into this one. The next node is now skipped."),
        ("Which node can this never work for?",
         "The last node: there's no next node to copy. Raise an error."),
    ],
    cards=[
        ("Delete a node given only that node: the trick?",
         "Copy the next node's value and next pointer into it, unlinking the next node instead."),
        ("Delete Node: what can't it handle, and what are the side effects?",
         "The tail. Also, references to the unlinked next node go stale, and references to this node see its value change."),
    ],
    viz=delete_viz,
)


# ---------------------------------------------------------------------------
# Kth to Last Node
# ---------------------------------------------------------------------------

def kth_viz():
    vals = ["Angel Food", "Bundt", "Cheese", "Devil's Food", "Eccles"]
    k = 2
    v = Viz("A ruler of length k", f"k = {k} on a 5-node list")
    left = right = 0
    v.frame("Put two pointers on the head. We'll open a gap of `k - 1` nodes between them, then slide both until the right one reaches the tail.",
            linked("nodes", vals, ptr={"left/right": 0}), variables(("k", k)), at="left_node = head")
    for step in range(k - 1):
        right += 1
        v.frame(f"Move only `right_node` ahead. The gap is now {right - left} node{'s' if right - left != 1 else ''}.",
                linked("nodes", vals, ptr={"left": left, "right": right}, sel=[right]), at="right_node = right_node.next")
    while right + 1 < len(vals):
        left += 1
        right += 1
        v.frame("Slide both forward together. The gap never changes.", linked("nodes", vals, ptr={"left": left, "right": right}, hl=[left], sel=[right]),
                at="left_node = left_node.next")
    v.frame(f"`right_node` is on the tail, so `left_node` is exactly k = {k} from the end: `{vals[left]}`. One pass, O(1) space.",
            linked("nodes", vals, ptr={"left": left, "right": right}, ok=[left]), at="return left_node")
    return v.out()


KTH = problem(
    pid="ic-kth-to-last-node",
    title="Kth to Last Node in a Singly-Linked List",
    file="kth_to_last_node.py",
    difficulty="Medium",
    issues=[215, 317, 351, 543, 575, 608],
    func="kth_to_last_node",
    params="k, head",
    helpers=NODE,
    statement="""
You run a website that shows a linked list of cakes, and you want to show the one **k from the end**.

Write a function that takes `k` and the `head` of a singly-linked list and returns the **kth to last node** (so `k = 1` is the last node). Raise `ValueError` if `k` is less than 1 or bigger than the list's length.
""",
    examples=[
        "list: Angel Food -> Bundt -> Cheese -> Devil's Food -> Eccles",
        "kth_to_last_node(2, head) -> the Devil's Food node",
    ],
    tests=[
        ((2, ["Angel Food", "Bundt", "Cheese", "Devil's Food", "Eccles"]), "Devil's Food"),
        ((1, [1, 2, 3]), 3),
        ((3, [1, 2, 3]), 1),
        ((1, [7]), 7),
        ((4, [1, 2, 3]), "ValueError"),
        ((0, [1, 2, 3]), "ValueError"),
        ((5, list(range(10))), 5),
    ],
    call="""
k, values = args
try:
    node = kth_to_last_node(k, build(values))
except ValueError:
    return "ValueError"
return node.value if node is not None else None
""",
    show="""
return f"{args[0]}, build({args[1]!r})" """,
    solution='''
def kth_to_last_node(k, head):
    if k < 1:
        raise ValueError(f"Impossible to find less than first to last node: {k}")
    left_node = head
    right_node = head
    for _ in range(k - 1):
        if not right_node.next:
            raise ValueError(f"k is larger than the length of the linked list: {k}")
        right_node = right_node.next
    while right_node.next:
        left_node = left_node.next
        right_node = right_node.next
    return left_node
''',
    approach="open a gap of k - 1 nodes between two pointers, then move both until the leader is on the tail; the trailer is kth to last.",
    complexity="O(n) time, O(1) space",
    teach=r"""
# Kth to Last Node in a Singly-Linked List

## The problem in plain words

Count k nodes back from the end. `k = 1` means the last node, `k = 2` the one before it. The problem: you can only walk forwards, and you don't know the length.

## Work an example by hand

`Angel Food → Bundt → Cheese → Devil's Food → Eccles`, k = 2. Counting from the end: Eccles is 1st to last, Devil's Food is 2nd to last.

## Start with brute force: two passes

```python
def kth_to_last_node(k, head):
    length = 0
    node = head
    while node:
        length += 1
        node = node.next
    if k < 1 or k > length:
        raise ValueError(k)
    node = head
    for _ in range(length - k):   # kth to last is at index length - k
        node = node.next
    return node
```

This is actually **O(n) time and O(1) space**, and it's a perfectly good answer. Say it first in an interview.

## Why you might want better

It walks the list up to twice. If the list is huge and lives somewhere slow (or nodes are scattered across memory), one pass can matter. Interviewers often ask, "can you do it in one pass?"

## The key insight

Use a **ruler**: two pointers exactly `k - 1` nodes apart. Slide the ruler along the list. When the right end of the ruler sits on the tail, the left end is the kth to last node, because it's exactly `k - 1` nodes behind the last one.

## The better way, step by step

1. If `k < 1`, raise `ValueError`.
2. Put `left_node` and `right_node` on the head.
3. Move `right_node` forward `k - 1` times. If it runs out of nodes, k is too big: raise `ValueError`.
4. While `right_node.next` exists, move both pointers one step.
5. Return `left_node`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** Both approaches are O(n); the ruler does it in one walk.
- **Space: O(1).**

It's worth noticing that both pointers together still step about 2n times. The real win is that you never have to restart from the head, which matters for streaming or slow-to-access lists.

## Common mistakes

- **Off-by-one on the gap.** `k = 1` should return the tail, so the gap is `k - 1`, not k.
- **Not validating k.** A k bigger than the list should raise an error before anything crashes with `AttributeError: 'NoneType' object has no attribute 'next'`.
- **Returning the value instead of the node.**

## Edge cases to test

- `k = 1` (the tail) and `k = length` (the head).
- A one-node list.
- k = 0 and k bigger than the length.
""",
    hints=[
        ("Ignore efficiency: how would you find the kth to last node with two walks over the list?",
         "First walk counts the length; second walk goes length - k steps from the head."),
        ("How could two pointers measure 'k from the end' in one walk?",
         "Keep them a fixed distance apart, like a ruler, and slide both together."),
        ("How far apart should they be so that k = 1 returns the tail?",
         "k - 1 nodes: when the leader is on the tail, the trailer is k - 1 behind it."),
        ("Where do the error checks go?",
         "k < 1 up front; and while opening the gap, if the leader runs out of nodes, k is longer than the list."),
    ],
    cards=[
        ("Kth to last node in one pass?",
         "Two pointers k - 1 apart; move both until the leader is on the tail. The trailer is the answer."),
        ("Is the two-pass (count then walk) answer acceptable?",
         "Yes: it's also O(n) time and O(1) space. The ruler just avoids restarting from the head."),
    ],
    viz=kth_viz,
)


# ---------------------------------------------------------------------------
# Does This Linked List Have A Cycle?
# ---------------------------------------------------------------------------

def cycle_viz():
    out = []
    for vals, back, title in (([1, 2, 3, 4, 5, 6], 2, "A loop back to node 3"), ([1, 2, 3, 4], None, "No loop")):
        n = len(vals)
        nxt = [i + 1 if i + 1 < n else back for i in range(n)]
        v = Viz(title, "fast moves two nodes per step, slow moves one")
        s = f = 0
        v.frame("Both runners start at the head.", linked("nodes", vals, nxt=nxt, ptr={"slow": s, "fast": f}), at="slow_runner = first_node")
        found = False
        while True:
            if f is None or nxt[f] is None:
                break
            f = nxt[nxt[f]]
            s = nxt[s]
            if f is None:
                break
            if s == f:
                v.frame("They landed on the same node: fast lapped slow, which can only happen if the list loops. Return `True`.",
                        linked("nodes", vals, nxt=nxt, ptr={"slow = fast": s}, ok=[s]), at="return True")
                found = True
                break
            v.frame("Slow takes one step, fast takes two. They don't meet yet.",
                    linked("nodes", vals, nxt=nxt, ptr={"slow": s, "fast": f}, hl=[s], sel=[f]), at="fast_runner = fast_runner.next.next")
        if not found:
            v.frame("Fast reached the end of the list (its next is `None`), so there's no loop. Return `False`.",
                    linked("nodes", vals, nxt=nxt, ptr={"slow": s, "fast": f if f is not None else n}), at="return False")
        out.append(v.out())
    return out


CYCLE = problem(
    pid="ic-linked-list-cycle",
    title="Does This Linked List Have A Cycle?",
    file="linked_list_cycle.py",
    difficulty="Medium",
    issues=[222, 324, 422, 518, 550, 582, 615],
    func="contains_cycle",
    params="first_node",
    helpers=NODE + '''

def with_cycle(values, back_to):
    """build(values), then point the last node back at index back_to (None for no loop)."""
    head = build(values)
    if back_to is None or head is None:
        return head
    target = head
    for _ in range(back_to):
        target = target.next
    tail = head
    while tail.next:
        tail = tail.next
    tail.next = target
    return head
''',
    statement="""
A singly-linked list has a **cycle** if some node's `next` points back to an earlier node, so walking the list loops forever.

Write a function that takes the first node of a list and returns `True` if the list has a cycle. Use **O(1)** extra space.
""",
    examples=[
        "1 -> 2 -> 3 -> 4 -> (back to 2)   ->  True",
        "1 -> 2 -> 3 -> 4                  ->  False",
    ],
    tests=[
        (([1, 2, 3, 4], None), False),
        (([1, 2, 3, 4], 1), True),
        (([1], 0), True),
        (([1], None), False),
        (([], None), False),
        (([1, 2], 0), True),
        (([1, 2, 3, 4, 5, 6], 5), True),
        ((list(range(50)), None), False),
    ],
    call="""
return contains_cycle(with_cycle(*args))
""",
    show="""
loop = "no loop" if args[1] is None else f"last node loops back to index {args[1]}"
return f"{args[0]!r}, {loop}" """,
    solution='''
def contains_cycle(first_node):
    slow_runner = first_node
    fast_runner = first_node
    while fast_runner is not None and fast_runner.next is not None:
        slow_runner = slow_runner.next
        fast_runner = fast_runner.next.next
        if fast_runner is slow_runner:
            return True
    return False
''',
    approach="fast and slow runners (Floyd): fast moves two nodes per step, slow one; they meet only if there's a loop, and fast hits the end otherwise.",
    complexity="O(n) time, O(1) space",
    teach=r"""
# Does This Linked List Have A Cycle?

## The problem in plain words

Walk the list. Either you reach `None` (no cycle), or you go round and round forever (cycle). You need to tell which, without walking forever and without remembering every node.

## Work an example by hand

`1 → 2 → 3 → 4 → back to 2`. Walking it: 1, 2, 3, 4, 2, 3, 4, 2, … You'd notice you've been to 2 before. That "have I been here?" check is the hashing pattern.

## Start with brute force

```python
def contains_cycle(first_node):
    seen = set()
    node = first_node
    while node:
        if node in seen:
            return True
        seen.add(node)
        node = node.next
    return False
```

## Why that falls short

It's O(n) time, which is great, but **O(n) space**: every node goes into the set. The problem asks for O(1).

## The key insight: two runners on a track

Picture a circular running track. Two runners start together; one runs twice as fast. The fast one will eventually **lap** the slow one and they'll be side by side again. On a straight road with an end, the fast runner just reaches the end first and they never meet again.

So: `slow` moves one node per step, `fast` moves two.

- **No cycle:** `fast` hits `None`. Return `False`.
- **Cycle:** once both are in the loop, `fast` closes the distance to `slow` by exactly one node per step, so it can't jump over it. They meet. Return `True`.

This is called **Floyd's cycle detection**, or the tortoise and the hare.

## The better way, step by step

1. `slow_runner = fast_runner = first_node`.
2. While `fast_runner` and `fast_runner.next` both exist:
   1. `slow_runner = slow_runner.next`.
   2. `fast_runner = fast_runner.next.next`.
   3. If they're the **same node** (`is`), return `True`.
3. Return `False`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** If there's no loop, `fast` reaches the end in n/2 steps. If there is one, both runners enter it within n steps, and `fast` catches `slow` within one more lap.
- **Space: O(1).** Two pointers.

## Common mistakes

- **Comparing values instead of nodes.** Two different nodes can hold the same value. Use `is`.
- **Checking only `fast_runner.next`.** If `fast_runner` itself is `None`, `.next` crashes. Check both, in that order.
- **Comparing before moving.** They start on the same node, so a check before the first move always says "cycle".

## Edge cases to test

- An empty list.
- One node pointing at itself.
- A loop back to the head, and a loop that only includes the last few nodes.
""",
    hints=[
        ("How would you detect a loop if memory were no object?",
         "Keep a set of nodes you've visited; seeing one twice means a loop. That's O(n) space."),
        ("Two runners on a circular track, one twice as fast. What eventually happens?",
         "The fast one laps the slow one and they're side by side again."),
        ("And if the track is a straight road with an end?",
         "The fast runner reaches the end and they never meet. That's your 'no cycle' case."),
        ("What exactly do you check, and when?",
         "Move slow one step and fast two, then check slow is fast. Loop while fast and fast.next exist."),
    ],
    cards=[
        ("Cycle detection in O(1) space?",
         "Floyd's fast and slow runners: they meet if there's a loop; fast hits None otherwise."),
        ("Why can't the fast runner jump over the slow one inside the loop?",
         "Each step closes the gap by exactly one node, so the gap reaches zero instead of skipping it."),
    ],
    viz=cycle_viz,
)


# ---------------------------------------------------------------------------
# Find Repeat, Space Edition BEAST MODE
# ---------------------------------------------------------------------------

def _beast_layout(nums):
    n = len(nums) - 1
    start = n + 1
    order, seen = [], {}
    p = start
    while p not in seen:
        seen[p] = len(order)
        order.append(p)
        p = nums[p - 1]
    cyc_start = seen[p]
    tail, cyc = order[:cyc_start], order[cyc_start:]
    pos = {}
    for i, node in enumerate(tail):
        pos[node] = (4 + i * (36 / max(1, len(tail))), 50)
    cx, cy, r = 70, 50, 26
    for i, node in enumerate(cyc):
        a = math.pi - 2 * math.pi * i / len(cyc)
        pos[node] = (cx + r * math.cos(a), cy - r * 1.4 * math.sin(a))
    others = [x for x in range(1, n + 2) if x not in pos]
    for i, node in enumerate(others):
        pos[node] = (8 + i * 14, 95)
    return pos, cyc, order[cyc_start]


def beast_viz():
    nums = [2, 3, 1, 3]
    n = len(nums) - 1
    nodes = list(range(1, n + 2))
    edges = [(p, nums[p - 1]) for p in nodes]
    pos, cyc, entrance = _beast_layout(nums)
    G = lambda **kw: graph("positions (each points to position = its value)", nodes, edges, pos=pos, directed=True, **kw)
    v = Viz("The list as a linked list", f"{nums}: position p points to position the_list[p - 1]")
    v.frame(f"Read the list as pointers: position 1 holds 2, so 1 → 2; position 2 holds 3, so 2 → 3; position 3 holds 1, so 3 → 1; position 4 holds 3, so 4 → 3.",
            array("the_list (1-based positions shown below)", nums, ptr={f"pos {i + 1}": i for i in range(len(nums))}), G())
    v.frame(f"No value is {n + 1}, so nothing points at position {n + 1}: it's the head of a chain. And a repeated value means **two positions point at the same node**. That node is where the chain enters a loop.",
            G(hl=[n + 1], ok=[entrance]), text(f"Two arrows into {entrance}: from {[p for p in nodes if nums[p - 1] == entrance]}. The entrance of the loop is the repeat.", "hl"))
    slow = fast = n + 1
    step = lambda p: nums[p - 1]
    v.frame("Phase 1, Floyd: `slow` takes one step, `fast` takes two, both from the head.", G(notes={slow: "slow / fast"}), at="slow = fast = n + 1")
    while True:
        slow = step(slow)
        fast = step(step(fast))
        notes = {slow: "slow"} if slow != fast else {slow: "slow = fast"}
        if slow != fast:
            notes[fast] = "fast"
        v.frame("One step for `slow`, two for `fast`." if slow != fast else "They meet inside the loop.",
                G(notes=notes, hl=[slow], sel=[fast] if slow != fast else None), at="fast = the_list[the_list[fast - 1] - 1]")
        if slow == fast:
            break
    finder = n + 1
    v.frame("Phase 2: put a second pointer back on the head. Move it and `slow` one step at a time. They meet exactly at the loop's entrance (the math is in the lesson).",
            G(notes={slow: "slow", finder: "finder"} if slow != finder else {slow: "both"}, hl=[slow, finder]), at="finder = n + 1")
    while finder != slow:
        finder, slow = step(finder), step(slow)
        notes = {slow: "slow", finder: "finder"} if slow != finder else {slow: "finder = slow"}
        v.frame("Both move one step." if finder != slow else f"They meet at position {slow}: the loop's entrance. So **{slow}** is a repeated value.",
                G(notes=notes, hl=[slow, finder] if finder != slow else None, ok=[slow] if finder == slow else None),
                at="return finder" if finder == slow else "finder = the_list[finder - 1]")
    return v.out()


BEAST = problem(
    pid="ic-find-repeat-beast-mode",
    title="Find Repeat, Space Edition BEAST MODE",
    file="find_repeat_beast_mode.py",
    difficulty="Hard",
    issues=[235, 303, 433, 529, 561, 593, 628],
    func="find_duplicate",
    params="the_list",
    statement="""
Same setup as Find Repeat, Space Edition: a list of **n + 1** integers, each in the range **1 to n**, so at least one repeats.

This time, find a repeated number in **O(n) time** and **O(1) space**, without modifying the list.
""",
    examples=[
        "find_duplicate([2, 3, 1, 3]) -> 3",
        "find_duplicate([4, 1, 4, 8, 3, 2, 7, 6, 5]) -> 4",
    ],
    tests=[
        (([2, 3, 1, 3],), 3),
        (([1, 1],), 1),
        (([4, 1, 4, 8, 3, 2, 7, 6, 5],), 4),
        (([1, 3, 4, 2, 2],), 2),
        (([3, 1, 3, 4, 2],), 3),
        (([2, 2, 2, 2, 2],), 2),
        (([1, 5, 3, 4, 2, 5],), 5),
    ],
    call="""
before = list(args[0])
got = find_duplicate(args[0])
if args[0] != before:
    return "modified the list!"
return got
""",
    solution='''
def find_duplicate(the_list):
    n = len(the_list) - 1
    # Position p "points to" position the_list[p - 1]. Nothing points to
    # position n + 1, so start there and walk; the walk must enter a loop,
    # and the node where it enters has two arrows into it: a repeated value.
    slow = fast = n + 1
    while True:
        slow = the_list[slow - 1]
        fast = the_list[the_list[fast - 1] - 1]
        if slow == fast:
            break
    finder = n + 1
    while finder != slow:
        finder = the_list[finder - 1]
        slow = the_list[slow - 1]
    return finder
''',
    approach="treat each value as a pointer to a position; the walk from position n + 1 enters a loop at a node with two incoming pointers (the repeat); find it with Floyd's two phases.",
    complexity="O(n) time, O(1) space",
    teach=r"""
# Find Repeat, Space Edition BEAST MODE

## The problem in plain words

Same input as before: n + 1 numbers, values 1 to n, find a repeat. The binary search version was O(n log n) time with O(1) space. Now hit **O(n) time** with O(1) space, without touching the list.

This needs a change of viewpoint that's genuinely surprising the first time. Go slowly.

## The change of viewpoint

Treat each **position** as a node and each **value** as an arrow. Using 1-based positions, position p holds a value v, so draw an arrow **p → v**.

For `[2, 3, 1, 3]`:

| position | value | arrow |
|---|---|---|
| 1 | 2 | 1 → 2 |
| 2 | 3 | 2 → 3 |
| 3 | 1 | 3 → 1 |
| 4 | 3 | 4 → 3 |

Every node has exactly one outgoing arrow, so this is a linked list where you can follow `next` forever.

## Two facts that make it work

1. **Position n + 1 has no arrows pointing into it**, because no value equals n + 1. So it's a perfect place to start: it's the head of a chain.
2. **A repeated value means two arrows point into the same node.** In the table, both 2 and 4 point at 3. That node with two incoming arrows is where the chain runs **into a loop**: one arrow comes from the chain, the other comes from inside the loop.

So the repeated value is exactly **the entrance of the cycle** you hit when you walk from position n + 1. Finding a cycle's entrance in a linked list with O(1) space is a solved problem.

## Start with brute force

The O(n log n) binary search from the binary search module, or a set (O(n) space). Neither meets both limits.

## The key insight: Floyd's algorithm, both phases

**Phase 1, get inside the loop.** Run `slow` (one step) and `fast` (two steps) from the head until they meet. You know from the cycle problem that they will meet, and they'll meet somewhere inside the loop.

**Phase 2, find the entrance.** Put a new pointer, `finder`, back on the head. Move `finder` and `slow` **one step at a time**. Where they meet is the entrance.

Why phase 2 works, in plain numbers: say the chain before the loop is `a` nodes long and the loop is `L` nodes around. When they met, `fast` had walked twice as far as `slow`, and the extra distance was some whole number of laps. Work it through and you find that the meeting point is exactly `a` steps (plus whole laps) short of coming back round to the entrance. So a pointer starting `a` steps away at the head and the pointer at the meeting point both reach the entrance at the same moment.

Interview Cake's own walkthrough reaches the entrance a slightly different way: walk n + 1 steps to be sure you're inside the loop, walk once around to measure the loop's length L, then start two pointers L apart from the head. The meeting point is the same. Both are O(n) time and O(1) space; pick whichever you can explain.

## The better way, step by step

1. `n = len(the_list) - 1`. Following an arrow from position p means `the_list[p - 1]`.
2. `slow = fast = n + 1`. Repeat: `slow` one step, `fast` two steps, until they're equal.
3. `finder = n + 1`. While `finder != slow`: step both once.
4. Return `finder`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** Each phase takes at most a couple of trips around the chain and loop, and both are at most n + 1 nodes.
- **Space: O(1).**

## Common mistakes

- **Mixing 0-based and 1-based.** Positions are 1..n+1; Python indexes are 0..n. Following an arrow from p is `the_list[p - 1]`. Write that once, carefully.
- **Starting at position 1.** Position 1 might already be inside the loop, and then the entrance you find might not be a repeated value. Start at n + 1, which nothing points to.
- **Returning the meeting point from phase 1.** That's somewhere in the loop, not necessarily the entrance.

## Edge cases to test

- `[1, 1]`: the smallest case.
- A value repeated many times.
- A long chain before the loop, and a loop that includes almost everything.
""",
    hints=[
        ("Pretend each position p has an arrow to position the_list[p - 1]. What kind of structure is that?",
         "A linked list: every node has exactly one next pointer, so you can walk it forever."),
        ("Which position has no arrow pointing into it, and why does that matter?",
         "Position n + 1, because no value is n + 1. It's a safe head to start walking from."),
        ("What does a repeated value look like in this picture?",
         "Two arrows into the same node. That node is where the walk enters a loop."),
        ("How do you find where a linked list's loop begins with O(1) space?",
         "Floyd: fast/slow until they meet, then a new pointer from the head and slow both step by one; they meet at the entrance."),
    ],
    cards=[
        ("BEAST MODE: why is the repeated value the cycle's entrance?",
         "Two positions hold that value, so two arrows point into that node: one from the chain, one from inside the loop."),
        ("Floyd phase 2: how do you find a cycle's entrance?",
         "After fast and slow meet, start a pointer at the head and step it and slow one at a time; they meet at the entrance."),
        ("BEAST MODE: where does the walk start and why?",
         "At position n + 1, because no value points to it, so it can't be inside the loop."),
    ],
    viz=beast_viz,
)


PROBLEMS = [REVERSE, DELETE, KTH, CYCLE, BEAST]
