"""Pattern 08: graphs. Two Interview Cake problems. (Pattern 07, heaps, has no Interview Cake problems in this set.)"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build"))
from iclib import (problem, Viz, array, graph, table, chips, variables, text)  # noqa: E402

MODULE = {
    "id": "ic-08",
    "title": "Graphs",
    "folder": "dsa/08-graphs",
    "lesson": r"""
# Graphs

A graph is a set of **nodes** joined by **edges**. Trees and linked lists are special graphs; general graphs can have loops, many paths between two nodes, and pieces that aren't connected at all.

## Storing a graph

The usual way in an interview is an **adjacency list**: a dict from each node to the nodes it touches.

```python
network = {
    "Min":    ["William", "Jayden", "Omar"],
    "William": ["Min", "Noam"],
    ...
}
```

Or give each node object a `neighbors` set. Either way, "who is next to X?" is one lookup.

| term | meaning |
|---|---|
| degree | how many edges touch a node |
| directed | edges have a direction (A → B doesn't mean B → A) |
| cycle | a path that comes back to where it started |
| connected | every node can reach every other |

## Walking a graph

Same two walks as trees, with one addition: **remember what you've visited**, or a cycle will loop you forever.

**Breadth-first search (BFS)** explores in rings: the start, then everything one edge away, then two edges away. Because it reaches each node by the fewest edges first, BFS finds **shortest paths** in an unweighted graph. It uses a queue.

```python
from collections import deque
queue = deque([start])
came_from = {start: None}          # doubles as the visited set
while queue:
    node = queue.popleft()
    for neighbor in graph[node]:
        if neighbor not in came_from:
            came_from[neighbor] = node
            queue.append(neighbor)
```

**Depth-first search (DFS)** goes as deep as it can first. Use it to explore everything, detect cycles, or check connectivity. It uses a stack.

## Use `deque`, not `list`, for queues

`list.pop(0)` shifts every element, which is O(n). `deque.popleft()` is O(1). On a big graph that's the difference between O(n + m) and O(n²).

## Greedy coloring

Graph Coloring shows a different graph idea: if every node has at most D neighbors, then D + 1 colors are always enough, because when you color a node, its neighbors can use up at most D colors and one is always left. A greedy pass that never looks back works.

## The checklist

1. How is the graph stored, and how do I get a node's neighbors?
2. What marks a node as visited, and **when** do I mark it (when I add it to the queue, not when I pop it)?
3. Is the graph possibly disconnected? Then a single walk from one start can miss nodes.
4. Do I need the path itself? Then record where each node was reached from, and walk that backwards at the end.
""",
    "cards": [
        ("Why does BFS find the shortest path in an unweighted graph?",
         "It reaches nodes in order of distance: everything 1 edge away, then 2, and so on."),
        ("BFS: when should a node be marked visited?",
         "When it's added to the queue, so it can't be added twice."),
        ("Why deque instead of list for a BFS queue?",
         "deque.popleft() is O(1); list.pop(0) is O(n)."),
        ("How do you rebuild the path after BFS?",
         "Store came_from[node] for each node reached, then walk backwards from the end and reverse."),
    ],
}

POS = {"A": (10, 50), "B": (35, 15), "C": (35, 85), "D": (65, 15), "E": (65, 85), "F": (92, 50)}
EDGES = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "E"), ("D", "F"), ("E", "F"), ("B", "C")]


def primer_viz():
    adj = {n: [] for n in POS}
    for a, b in EDGES:
        adj[a].append(b)
        adj[b].append(a)
    v = Viz("Breadth-first, ring by ring", "Start at A")
    came = {"A": None}
    queue = ["A"]
    dist = {"A": 0}
    v.frame("Put A in the queue and mark it reached.", graph("graph", list(POS), EDGES, pos=POS, hl=["A"], notes={"A": "0"}), array("queue", queue))
    while queue:
        node = queue.pop(0)
        new = []
        for nb in adj[node]:
            if nb not in came:
                came[nb] = node
                dist[nb] = dist[node] + 1
                queue.append(nb)
                new.append(nb)
        v.frame(f"Take `{node}` off the front. " + (f"Its unreached neighbors {', '.join(new)} are one edge further: add them to the back." if new else "All its neighbors are already reached."),
                graph("graph", list(POS), EDGES, pos=POS, hl=[node], sel=new, ok=[x for x in came if x not in new and x != node],
                      notes={k: str(d) for k, d in dist.items()}, edge_hl=[(came[x], x) for x in new]),
                array("queue", queue))
    v.frame("Every node is labeled with its distance from A, found in the order of that distance.",
            graph("graph", list(POS), EDGES, pos=POS, ok=list(POS), notes={k: str(d) for k, d in dist.items()},
                  edge_hl=[(came[x], x) for x in came if came[x]]))
    return v.out()


MODULE["primer_viz"] = primer_viz


# ---------------------------------------------------------------------------
# Graph Coloring
# ---------------------------------------------------------------------------

GRAPH_NODE = '''
class GraphNode:
    def __init__(self, label):
        self.label = label
        self.neighbors = set()
        self.color = None


def make_graph(labels, edges):
    """Build GraphNodes from labels and (label, label) edges; returns the list of nodes."""
    nodes = {label: GraphNode(label) for label in labels}
    for a, b in edges:
        nodes[a].neighbors.add(nodes[b])
        nodes[b].neighbors.add(nodes[a])
    return list(nodes.values())
'''

COLOR_CHECK = """
labels, edges = args
graph = make_graph(labels, edges)
max_degree = max((len(node.neighbors) for node in graph), default=0)
colors = ["red", "green", "blue", "yellow", "purple", "orange", "teal", "pink", "gray", "white"][:max_degree + 1]
try:
    color_graph(graph, colors)
except ValueError:
    return "ValueError"
for node in graph:
    if node.color not in colors:
        return f"{node.label} has color {node.color!r}"
    for neighbor in node.neighbors:
        if neighbor is not node and neighbor.color == node.color:
            return f"{node.label} and {neighbor.label} are both {node.color}"
return "valid coloring"
"""


def coloring_viz():
    labels = ["A", "B", "C", "D", "E", "F"]
    pos = POS
    edges = EDGES
    adj = {n: set() for n in labels}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    D = max(len(x) for x in adj.values())
    colors = ["red", "green", "blue", "yellow", "purple"][:D + 1]
    col = {}
    v = Viz("Greedy coloring with D + 1 colors", f"max degree D = {D}, so we bring {D + 1} colors: {', '.join(colors)}")
    v.frame(f"The busiest node has {D} neighbors. With {D + 1} colors, any node's neighbors can use up at most {D}, so a free color always exists.",
            graph("graph", labels, edges, pos=pos, notes={n: f"deg {len(adj[n])}" for n in labels}), chips("colors", colors, keep_order=True))
    for n in labels:
        if n in adj[n]:
            continue
        taken = {col[x] for x in adj[n] if x in col}
        pick = next(c for c in colors if c not in taken)
        v.frame(f"`{n}`: neighbors already use {sorted(taken) if taken else 'nothing'}. Take the first color not in that set.",
                graph("graph", labels, edges, pos=pos, colors=col, hl=[n], sel=[x for x in adj[n] if x in col]),
                chips("colors", colors, bad=list(taken), keep_order=True), variables(("node", n), ("illegal colors", sorted(taken))),
                at="illegal_colors = {")
        col[n] = pick
        v.frame(f"Color `{n}` {pick}.", graph("graph", labels, edges, pos=pos, colors=col, ok=[n]),
                chips("colors", colors, ok=[pick], bad=list(taken), keep_order=True), at="node.color = color")
    v.frame("Every node is colored and no edge joins two nodes of the same color. Each node looked at its neighbors once: O(N + M).",
            graph("graph", labels, edges, pos=pos, colors=col), at="for node in graph:")
    return v.out()


COLORING = problem(
    pid="ic-graph-coloring",
    title="Graph Coloring",
    file="graph_coloring.py",
    difficulty="Medium",
    issues=[219, 419, 515, 547, 579, 612],
    func="color_graph",
    params="graph, colors",
    helpers=GRAPH_NODE,
    statement="""
Given an undirected graph with **maximum degree D** (no node has more than D neighbors), find a **legal coloring** using **at most D + 1 colors**. Legal means no edge connects two nodes of the same color.

The graph is a list of `GraphNode` objects; each has a `label`, a set of `neighbors`, and a `color` that starts as `None`. You're given a list of D + 1 colors. Set each node's `color`.

If a node is its own neighbor (a loop), no legal coloring exists: raise `ValueError`. Aim for linear time in the number of nodes and edges.
""",
    examples=[
        "a triangle A-B-C plus D attached to C: D = 3, colors = 4",
        "  one legal result: A red, B green, C blue, D red",
    ],
    tests=[
        ((["A", "B", "C", "D"], [("A", "B"), ("B", "C"), ("A", "C"), ("C", "D")]), "valid coloring"),
        ((["A", "B", "C", "D", "E", "F"], EDGES), "valid coloring"),
        ((["A"], []), "valid coloring"),
        ((["A", "B"], [("A", "B")]), "valid coloring"),
        ((["A", "B", "C"], [("A", "A")]), "ValueError"),
        ((["A", "B", "C", "D", "E"], [("A", "B"), ("A", "C"), ("A", "D"), ("A", "E"), ("B", "C"), ("C", "D"), ("D", "E"), ("E", "B")]), "valid coloring"),
        ((["1", "2", "3", "4", "5", "6"], [(a, b) for a in "123" for b in "456"]), "valid coloring"),
        ((["X", "Y", "Z"], []), "valid coloring"),
    ],
    call=COLOR_CHECK,
    show="""
labels, edges = args
s = f"{len(labels)} nodes, edges {edges!r}"
return s if len(s) <= 70 else s[:67] + "..." """,
    solution='''
def color_graph(graph, colors):
    for node in graph:
        if node in node.neighbors:
            raise ValueError(f"Legal coloring impossible for node with loop: {node.label}")
        # Colors the neighbors already took
        illegal_colors = {
            neighbor.color for neighbor in node.neighbors if neighbor.color
        }
        # The first color that's still free; one always exists with D + 1 colors
        for color in colors:
            if color not in illegal_colors:
                node.color = color
                break
''',
    approach="greedy: for each node, collect its neighbors' colors in a set and take the first color not in it; D + 1 colors guarantee a free one.",
    complexity="O(N + M) time for N nodes and M edges, O(D) extra space",
    teach=r"""
# Graph Coloring

## The problem in plain words

Paint every node so that **no two connected nodes share a color**. You're allowed D + 1 colors, where D is the most neighbors any node has. (Think of scheduling exams: nodes are exams, edges join exams that share a student, colors are time slots.)

## Work an example by hand

Triangle A–B–C, with D hanging off C. C has 3 neighbors, so D = 3 and you get 4 colors: red, green, blue, yellow.

- A: no colored neighbors. Red.
- B: neighbor A is red. Green.
- C: neighbors A (red), B (green), D (uncolored). Blue.
- D: neighbor C is blue. Red works.

Each time, you just picked the first color that no neighbor had.

## Start with brute force

Try every combination of colors for every node and test each one: (D + 1)^N combinations. Exponential. Finding the *minimum* number of colors really is that hard in general, but you're not asked for the minimum.

## Why the easy version is easy

You get **D + 1** colors. When you go to color any node, it has at most D neighbors, so at most D colors are taken. There are D + 1 colors. **At least one is always free.** That means a greedy pass never paints itself into a corner: you never need to undo a choice.

## The key insight

For each node, gather its neighbors' colors into a **set** (O(1) lookups), then walk the color list and take the first one not in the set.

## The loop case

A node that is its own neighbor would need to differ from itself. That's impossible, so check for it and raise `ValueError`.

## The better way, step by step

1. For each `node` in `graph`:
   1. If `node in node.neighbors`, raise `ValueError`.
   2. `illegal_colors = {n.color for n in node.neighbors if n.color}`.
   3. For each color in `colors`: if it's not illegal, set `node.color` and stop.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(N + M).** Building a node's set of illegal colors looks at each of its edges once, which is 2M edge-looks across the whole graph. The color scan stops at the first free color, and at most deg(node) colors can be taken, so it checks at most deg(node) + 1 colors. Added up over all nodes, that's O(N + M) too.
- **Space: O(D)** for the set.

## Common mistakes

- **Scanning a list of neighbor colors with `in`.** Use a set, or each check is O(D).
- **Forgetting nodes with no edges.** They still need a color.
- **Assuming the graph is connected and walking from one node.** Loop over every node in the list instead.

## Edge cases to test

- A single node, two connected nodes.
- A self-loop.
- A dense graph where every color gets used.
""",
    hints=[
        ("When you're about to color one node, how many of the colors could its neighbors already be using?",
         "At most D, since it has at most D neighbors."),
        ("You have D + 1 colors. What does that guarantee?",
         "At least one color is always free for the node you're coloring, so a greedy choice never gets stuck."),
        ("How do you check 'is this color used by a neighbor?' quickly?",
         "Put the neighbors' colors in a set first; then each check is O(1)."),
        ("Which input makes a legal coloring impossible?",
         "A node that is its own neighbor (a loop). Raise ValueError."),
    ],
    cards=[
        ("Graph coloring with D + 1 colors: why does greedy always work?",
         "A node has at most D neighbors, so at most D colors are taken; one of D + 1 is always free."),
        ("Graph coloring: time complexity of the greedy approach?",
         "O(N + M): each node checks its edges once, using a set of neighbor colors."),
    ],
    viz=coloring_viz,
)


# ---------------------------------------------------------------------------
# MeshMessage
# ---------------------------------------------------------------------------

NETWORK = {
    "Min": ["William", "Jayden", "Omar"],
    "William": ["Min", "Noam"],
    "Jayden": ["Min", "Amelia", "Ren", "Noam"],
    "Ren": ["Jayden", "Omar"],
    "Amelia": ["Jayden", "Adam", "Miguel"],
    "Adam": ["Amelia", "Miguel", "Sofia", "Lucas"],
    "Miguel": ["Amelia", "Adam", "Liam", "Nathan"],
    "Noam": ["Nathan", "Jayden", "William"],
    "Omar": ["Ren", "Min", "Scott"],
    "Liam": ["Miguel"],
    "Nathan": ["Miguel", "Noam"],
    "Sofia": ["Adam"],
    "Lucas": ["Adam"],
    "Scott": ["Omar"],
}

NET_POS = {"Min": (6, 45), "William": (22, 10), "Jayden": (26, 50), "Omar": (20, 88), "Ren": (40, 80),
           "Noam": (45, 12), "Amelia": (50, 52), "Nathan": (68, 12), "Miguel": (72, 45), "Adam": (66, 82),
           "Liam": (94, 30), "Sofia": (90, 92), "Lucas": (52, 96), "Scott": (34, 100)}


def _edges(net):
    seen, out = set(), []
    for a, bs in net.items():
        for b in bs:
            k = tuple(sorted((a, b)))
            if k not in seen:
                seen.add(k)
                out.append(k)
    return out


def mesh_viz():
    net, start, end = NETWORK, "Jayden", "Adam"
    E = _edges(net)
    names = list(net)
    v = Viz("Breadth-first from Jayden to Adam", "find the route with the fewest hops")
    came = {start: None}
    queue = [start]
    v.frame("Queue the sender. `how_we_reached_nodes` records which neighbor first reached each node; it also serves as the visited set.",
            graph("network", names, E, pos=NET_POS, hl=[start], notes={start: "start", end: "goal"}),
            array("nodes_to_visit (a queue)", queue), table("how_we_reached_nodes", {start: None}, cols=["node", "reached from"]),
            at="nodes_to_visit = deque()")
    found = False
    while queue:
        node = queue.pop(0)
        if node == end:
            found = True
            break
        new = []
        for nb in net[node]:
            if nb not in came:
                came[nb] = node
                queue.append(nb)
                new.append(nb)
        v.frame(f"Dequeue `{node}`. " + (f"New neighbors: {', '.join(new)}. Record that `{node}` reached them and queue them." if new else "Every neighbor was already reached by a path at least as short."),
                graph("network", names, E, pos=NET_POS, hl=[node], sel=new, dim=[x for x in names if x not in came],
                      edge_hl=[(came[x], x) for x in new], notes={end: "goal"}),
                array("nodes_to_visit (a queue)", queue, sel=list(range(len(queue) - len(new), len(queue)))),
                table("how_we_reached_nodes", came, hl=new, cols=["node", "reached from"]),
                at="how_we_reached_nodes[neighbor] = current_node")
    path = []
    cur = end
    while cur is not None:
        path.append(cur)
        cur = came[cur]
    path.reverse()
    v.frame(f"`{end}` comes off the queue: the first time we reach it is by a shortest route. Walk `how_we_reached_nodes` backwards from `{end}`: {' ← '.join(reversed(path))}.",
            graph("network", names, E, pos=NET_POS, ok=path, edge_hl=list(zip(path, path[1:])), dim=[x for x in names if x not in came]),
            table("how_we_reached_nodes", came, ok=path, cols=["node", "reached from"]), at="return reconstruct_path(how_we_reached_nodes, end_node)")
    v.frame(f"Reverse it to get the route: {' → '.join(path)}. {len(path) - 1} hops, the fewest possible.",
            array("route", path, ok=list(range(len(path)))), at="reversed_shortest_path.reverse()")
    return v.out()


MESH = problem(
    pid="ic-mesh-message",
    title="MeshMessage",
    file="mesh_message.py",
    difficulty="Hard",
    issues=[236, 434, 530, 562, 594, 629],
    func="get_path",
    params="graph, start_node, end_node",
    statement="""
Your phones can pass messages to each other without a cell network, as long as they're in range. Each phone can only reach the phones next to it, so a message hops from phone to phone.

The network is a dict mapping each user's name to a list of the users in range. Write a function that returns the **shortest route** (fewest hops) from the sender to the recipient as a **list of names**, starting with the sender and ending with the recipient.

Return `None` if no route exists. Raise `ValueError` if either user isn't in the network.
""",
    examples=[
        'get_path({"a": ["b", "c"], "b": ["a", "d"], "c": ["a", "e"], "d": ["b"], "e": ["c"]}, "a", "e") -> ["a", "c", "e"]',
        'get_path(NETWORK, "Jayden", "Adam") -> ["Jayden", "Amelia", "Adam"]',
    ],
    helpers="NETWORK = " + repr(NETWORK),
    tests=[
        (({"a": ["b", "c"], "b": ["a", "d"], "c": ["a", "e"], "d": ["b"], "e": ["c"]}, "a", "e"), ["a", "c", "e"]),
        (({"a": ["b"], "b": ["a"]}, "a", "a"), ["a"]),
        (({"a": ["b"], "b": ["a"], "c": []}, "a", "c"), None),
        ((NETWORK, "Jayden", "Adam"), ["Jayden", "Amelia", "Adam"]),
        ((NETWORK, "Min", "Liam"), ["Min", "Jayden", "Amelia", "Miguel", "Liam"]),
        ((NETWORK, "Scott", "Lucas"), ["Scott", "Omar", "Min", "Jayden", "Amelia", "Adam", "Lucas"]),
        ((NETWORK, "Min", "Nobody"), "ValueError"),
        (({"a": ["b"], "b": ["a", "c"], "c": ["b", "d"], "d": ["c", "a"]}, "a", "d"), ["a", "b", "c", "d"]),
    ],
    call="""
try:
    return get_path(*args)
except ValueError:
    return "ValueError"
""",
    same="""
graph, start, end = args
if not isinstance(want, list) or not isinstance(got, list):
    return got == want
if len(got) != len(want) or got[0] != start or got[-1] != end:
    return False
return all(b in graph.get(a, []) for a, b in zip(got, got[1:]))
""",
    show="""
graph, start, end = args
name = "NETWORK" if graph == NETWORK else repr(graph)
s = f"{name}, {start!r}, {end!r}"
return s if len(s) <= 70 else s[:30] + "..." + s[-35:] """,
    solution='''
from collections import deque


def reconstruct_path(how_we_reached_nodes, end_node):
    reversed_shortest_path = []
    current_node = end_node
    while current_node is not None:
        reversed_shortest_path.append(current_node)
        current_node = how_we_reached_nodes[current_node]
    reversed_shortest_path.reverse()
    return reversed_shortest_path


def get_path(graph, start_node, end_node):
    if start_node not in graph:
        raise ValueError("Start node not in graph")
    if end_node not in graph:
        raise ValueError("End node not in graph")
    nodes_to_visit = deque()
    nodes_to_visit.append(start_node)
    # Maps each node we've reached to the node we came from; doubles as "visited"
    how_we_reached_nodes = {start_node: None}
    while nodes_to_visit:
        current_node = nodes_to_visit.popleft()
        if current_node == end_node:
            return reconstruct_path(how_we_reached_nodes, end_node)
        for neighbor in graph[current_node]:
            if neighbor not in how_we_reached_nodes:
                nodes_to_visit.append(neighbor)
                how_we_reached_nodes[neighbor] = current_node
    return None
''',
    approach="breadth-first search from the sender, recording which node reached each neighbor first; when the recipient is dequeued, walk those records backwards and reverse.",
    complexity="O(N + M) time for N users and M connections, O(N) space",
    teach=r"""
# MeshMessage

## The problem in plain words

Users are nodes; "in range" is an edge. Find the route with the **fewest hops** from one user to another, and return the actual list of names along it.

## Work an example by hand

```
a — b — d
|
c — e
```

From `a` to `e`: one hop reaches `b` and `c`. Two hops reach `d` (via b) and `e` (via c). So `a → c → e`, 2 hops.

Notice how you searched: **everything 1 hop away, then everything 2 hops away**. That's breadth-first search.

## Start with brute force

Try every possible route (DFS through all paths, never revisiting a node within a path) and keep the shortest. On a dense network the number of routes explodes exponentially.

## Why plain DFS isn't the fix

DFS follows one branch deep before trying others. It finds **a** route, but the first route it finds can be long. To be sure it's shortest you'd have to explore all of them.

## The key insight

BFS explores in **rings of distance**. The first time it reaches any node, it has used the fewest hops possible to get there. So the first time the recipient comes off the queue, you've found a shortest route.

The other half is **recording the route**. A visited set only says *whether* you reached a node. Replace it with a dict, `how_we_reached_nodes`, mapping each node to **the node you reached it from**. At the end, start at the recipient and follow those links back to the sender (whose entry is `None`). That gives the route backwards; reverse it.

## The better way, step by step

1. If the sender or recipient isn't in the graph, raise `ValueError`.
2. A `deque` with the sender; `how_we_reached_nodes = {start_node: None}`.
3. While the queue isn't empty:
   1. `current_node = popleft()`.
   2. If it's the recipient: rebuild and return the path.
   3. For each neighbor not yet in `how_we_reached_nodes`: record `how_we_reached_nodes[neighbor] = current_node` and enqueue it.
4. The queue emptied without reaching the recipient: return `None`.

Mark nodes as reached **when you enqueue them**. If you only mark them when you dequeue them, the same node can be queued many times.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(N + M).** Each user is enqueued at most once and each connection is looked at twice (once from each end). Rebuilding the path is O(N).
- **Space: O(N)** for the queue and the dict.

## Common mistakes

- **`list.pop(0)` for the queue.** O(N) per dequeue; use `collections.deque`.
- **Marking visited on dequeue.** Correct but wasteful; marking on enqueue keeps each node in the queue once.
- **Returning the path reversed,** or forgetting to include the sender.
- **Not handling an unreachable recipient.**

## Edge cases to test

- Sender equals recipient: the route is just `[sender]`.
- A recipient in a disconnected piece of the network.
- A name that isn't in the network at all.
""",
    hints=[
        ("Searching from the sender, in what order should you explore users so the first route you find is the shortest?",
         "By distance: everyone 1 hop away, then 2 hops, and so on. That's breadth-first search."),
        ("What data structure gives you 'the next closest unexplored user'?",
         "A queue (collections.deque): new users go on the back, you take from the front."),
        ("A visited set says you reached a user. What do you need to recover the route itself?",
         "For each user, which user you reached them from: a dict like how_we_reached_nodes[user] = previous."),
        ("You've reached the recipient. How do you turn that dict into the route?",
         "Follow the 'reached from' links back to the sender (whose entry is None), then reverse the list."),
    ],
    cards=[
        ("MeshMessage: which search, and why?",
         "BFS: it reaches every node by the fewest hops first, so the first arrival at the target is a shortest route."),
        ("MeshMessage: how do you return the path, not just its length?",
         "Record how_we_reached_nodes[neighbor] = current when enqueuing; walk back from the target and reverse."),
    ],
    viz=mesh_viz,
)


PROBLEMS = [COLORING, MESH]
