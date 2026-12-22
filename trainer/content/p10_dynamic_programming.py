"""Pattern 10: dynamic programming. Three Interview Cake problems."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build"))
from iclib import (problem, Viz, array, tree, grid, variables, text, table)  # noqa: E402

MODULE = {
    "id": "ic-10",
    "title": "Dynamic programming",
    "folder": "dsa/10-dynamic-programming",
    "lesson": r"""
# Dynamic programming

Dynamic programming (DP) is for problems where a brute-force recursion **solves the same smaller problem over and over**. The fix is simple to say: solve each smaller problem **once**, store the answer, and reuse it.

## Spot the repeated work

Naive Fibonacci:

```python
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
```

`fib(5)` calls `fib(4)` and `fib(3)`. But `fib(4)` *also* calls `fib(3)`. Draw the call tree and `fib(2)` shows up three times, `fib(1)` five times. The tree roughly doubles each level, so this is about **O(2ⁿ)**. Yet there are only n different questions being asked.

## Two ways to stop repeating yourself

**Top-down (memoization):** keep the recursion, add a dict. Before computing `fib(n)`, check if it's in the dict; after computing it, store it. Each distinct `n` is computed once: O(n).

```python
memo = {}
def fib(n):
    if n < 2:
        return n
    if n not in memo:
        memo[n] = fib(n - 1) + fib(n - 2)
    return memo[n]
```

**Bottom-up (tabulation):** skip recursion entirely. Start from the smallest cases and build upward in a loop, filling a table. No call stack, no recursion limit, and often you can keep just the last few values instead of the whole table.

```python
def fib(n):
    if n < 2:
        return n
    prev, cur = 0, 1
    for _ in range(n - 1):
        prev, cur = cur, prev + cur
    return cur
```

## The recipe

1. **Define the subproblem** in words. "`best[c]` = the most value that fits in capacity c." Getting this sentence right is most of the work.
2. **Write the recurrence:** how a subproblem's answer is built from smaller ones.
3. **Base cases:** the smallest subproblems' answers.
4. **Order:** fill the table so every subproblem's ingredients exist before you need them.
5. **Answer:** which cell holds the final result?

## How to spot it

- "Maximum", "minimum", "how many ways", "is it possible".
- Choices that build on earlier choices (take this item or not, step 1 or 2 stairs).
- A brute-force recursion whose call tree repeats the same arguments.

## The three problems here

- **nth Fibonacci** is the cleanest example of the repeated-work idea.
- **The Cake Thief** is the classic unbounded knapsack: a table indexed by capacity.
- **Two Egg Problem** is a puzzle that turns into a small DP (or a neat formula) once you ask the question backwards.
""",
    "cards": [
        ("When is dynamic programming the right tool?",
         "When a brute-force recursion solves the same subproblems repeatedly; store each answer once and reuse it."),
        ("Memoization vs tabulation?",
         "Memoization: recursion plus a cache, top-down. Tabulation: a loop filling a table from the smallest cases up."),
        ("The first step of any DP solution?",
         "Define the subproblem precisely in words, e.g. best[c] = the most value that fits in capacity c."),
    ],
}


def primer_viz():
    v = Viz("Why naive Fibonacci is slow", "the calls fib(5) makes")
    nodes, k = {}, [0]

    def build(n):
        me = k[0]
        k[0] += 1
        nodes[me] = [f"f({n})", []]
        if n >= 2:
            nodes[me][1] = [build(n - 1), build(n - 2)]
        else:
            nodes[me][1] = [None, None]
        return me
    build(5)
    T = {i: (val, kids) for i, (val, kids) in nodes.items()}
    v.frame("Every call splits into two more calls until it reaches f(1) or f(0).", tree("calls", T, 0))
    dup = [i for i, (val, _) in T.items() if val == "f(2)"]
    v.frame(f"`f(2)` is computed {len(dup)} separate times.", tree("calls", T, 0, hl=dup))
    dup3 = [i for i, (val, _) in T.items() if val == "f(3)"]
    v.frame(f"`f(3)` twice. The tree has {len(T)} calls but only 6 different questions (f(0) to f(5)).", tree("calls", T, 0, bad=dup3, hl=dup))
    v.frame("Store each answer the first time and every repeat becomes a lookup: n calls in total.",
            table("memo", {f"f({i})": [0, 1, 1, 2, 3, 5][i] for i in range(6)}, ok=[f"f({i})" for i in range(6)], cols=["call", "value"]),
            text("O(2ⁿ) calls become O(n).", "ok"))
    return v.out()


MODULE["primer_viz"] = primer_viz


# ---------------------------------------------------------------------------
# Compute the nth Fibonacci Number
# ---------------------------------------------------------------------------

def fib_viz():
    n = 7
    v = Viz("Bottom-up with two variables", f"fib({n})")
    seq = [0, 1]
    prev, cur = 0, 1
    v.frame("Start from the two base cases: fib(0) = 0 and fib(1) = 1. We only ever need the last two values.",
            array("fibonacci numbers so far", seq), variables(("prev_prev", prev), ("prev", cur)), at="prev_prev = 0")
    for i in range(2, n + 1):
        nxt = prev + cur
        seq.append(nxt)
        v.frame(f"fib({i}) = fib({i - 1}) + fib({i - 2}) = {cur} + {prev} = {nxt}. Slide the window forward.",
                array("fibonacci numbers so far", seq, ok=[i], hl=[i - 1, i - 2]),
                variables(("prev_prev", cur), ("prev", nxt), ("current", nxt)), at="current = prev + prev_prev")
        prev, cur = cur, nxt
    v.frame(f"fib({n}) = {cur}. {n - 1} additions, two variables: O(n) time, O(1) space.",
            array("fibonacci numbers so far", seq, ok=[n]), at="return current")
    return v.out()


FIB = problem(
    pid="ic-nth-fibonacci",
    title="Compute the nth Fibonacci Number",
    file="nth_fibonacci.py",
    difficulty="Medium",
    issues=[244, 538, 570, 602, 637],
    func="fib",
    params="n",
    statement="""
Write a function `fib(n)` that returns the **nth Fibonacci number**. The sequence starts 0, 1, and every later number is the sum of the two before it: 0, 1, 1, 2, 3, 5, 8, 13, 21, …

So `fib(0)` is 0, `fib(1)` is 1, `fib(4)` is 3. Raise `ValueError` for a negative n. It must handle large n (like 500) quickly.
""",
    examples=["fib(0) -> 0", "fib(1) -> 1", "fib(4) -> 3", "fib(10) -> 55"],
    tests=[
        ((0,), 0),
        ((1,), 1),
        ((2,), 1),
        ((4,), 3),
        ((10,), 55),
        ((30,), 832040),
        ((90,), 2880067194370816120),
        ((500,), 139423224561697880139724382870407283950070256587697307264108962948325571622863290691557658876222521294125),
        ((-1,), "ValueError"),
    ],
    call="""
try:
    return fib(*args)
except ValueError:
    return "ValueError"
""",
    timeout=6,
    solution='''
def fib(n):
    if n < 0:
        raise ValueError("Index was negative. No such thing as a negative index in a series.")
    if n in (0, 1):
        return n
    # Build up from the bottom, keeping only the last two numbers
    prev_prev = 0  # fib(0)
    prev = 1       # fib(1)
    for _ in range(n - 1):
        current = prev + prev_prev
        prev_prev = prev
        prev = current
    return current
''',
    approach="bottom-up: start from fib(0) and fib(1) and add forward n - 1 times, keeping only the last two values.",
    complexity="O(n) time, O(1) space",
    teach=r"""
# Compute the nth Fibonacci Number

## The problem in plain words

Each Fibonacci number is the sum of the previous two, starting from 0 and 1. Return the one at position n.

## Work an example by hand

```
n:      0  1  2  3  4  5  6   7
fib(n): 0  1  1  2  3  5  8  13
```

To get fib(7), you only needed fib(6) and fib(5). By hand, you naturally worked **left to right** and only ever looked at the last two numbers.

## Start with brute force

The definition, written directly:

```python
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
```

## Why that's slow

Each call makes two calls, which make two calls each… `fib(30)` makes over 1.6 million calls, and `fib(50)` would take hours. It's **O(2ⁿ)**, because the same values are recomputed again and again: `fib(n - 2)` is computed once directly and again inside `fib(n - 1)`. The Pattern primer shows that call tree.

## The key insight

Only n + 1 different values exist, fib(0) through fib(n). Compute each **once**. Two ways:

- **Memoize** the recursion with a dict. That's O(n) time, but it still recurses n levels deep, so `fib(5000)` hits Python's recursion limit.
- **Go bottom-up** the way you did by hand: start at fib(0) and fib(1) and add forward. You only need the **last two** values at any time, so two variables are enough.

## The better way, step by step

1. If `n < 0`, raise `ValueError`. If n is 0 or 1, return n.
2. `prev_prev = 0`, `prev = 1`.
3. Repeat n - 1 times: `current = prev + prev_prev`, then slide: `prev_prev = prev`, `prev = current`.
4. Return `current`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** n - 1 additions. (Technically, Fibonacci numbers grow to about 0.7n bits, so the additions themselves get slower for huge n. In interviews, O(n) is the expected answer.)
- **Space: O(1).**

There's even an O(log n) method using matrix exponentiation. Mentioning it is a nice bonus; it's not expected.

## Common mistakes

- **Off-by-one on the loop count.** Check fib(2) = 1 and fib(4) = 3 by hand against your loop.
- **Keeping the whole table** when two variables would do. Correct, but O(n) space.
- **Recursion with memoization for large n.** Fine for n = 500, broken for n = 5,000.

## Edge cases to test

- n = 0, n = 1, n = 2.
- A big n like 500 (Python's integers grow as needed).
- A negative n.
""",
    hints=[
        ("Write fib(5) as a tree of recursive calls. What do you notice?",
         "The same calls (fib(3), fib(2)…) appear over and over. That repeated work is why it's exponential."),
        ("How many different values does fib(n) actually depend on?",
         "Only n + 1: fib(0) through fib(n)."),
        ("If you compute them in order from fib(0) upward, what do you need to keep around?",
         "Only the last two values."),
        ("Write the loop. How many times does it run to reach fib(n)?",
         "n - 1 times, starting from prev_prev = 0 and prev = 1."),
    ],
    cards=[
        ("Naive recursive Fibonacci: complexity and why?",
         "O(2^n): each call makes two calls and the same values are recomputed many times."),
        ("Fibonacci in O(n) time and O(1) space?",
         "Bottom-up with two variables holding the last two values."),
    ],
    viz=fib_viz,
)


# ---------------------------------------------------------------------------
# The Cake Thief
# ---------------------------------------------------------------------------

def cake_viz():
    cakes = [(7, 160), (3, 90), (2, 15)]
    cap = 10
    v = Viz("Best value for every capacity", f"cakes (weight, value) = {cakes}, bag capacity {cap}")
    best = [0] * (cap + 1)
    cols = list(range(cap + 1))
    G = lambda **kw: grid("max_values_at_capacities", [best[:]], rows=["best"], cols=cols, col_title="capacity", **kw)
    v.frame("`best[c]` will be the most value that fits in a bag of capacity c. Capacity 0 holds nothing, so `best[0] = 0`. We fill capacities left to right.",
            G(), at="max_values_at_capacities = [0] * (weight_capacity + 1)")
    for c in range(1, cap + 1):
        options = []
        for w, val in cakes:
            if w <= c:
                options.append((val + best[c - w], w, val))
        if options:
            top = max(options)
            explain = "; ".join(f"cake ({w}, {val}): {val} + best[{c - w}] = {val + best[c - w]}" for (tot, w, val) in options)
            best[c] = top[0]
            src = c - top[1]
            v.frame(f"Capacity {c}. Try each cake that fits as the *last* cake in: {explain}. Keep the best: **{top[0]}**.",
                    G(hl=[(0, src)], ok=[(0, c)]), variables(("capacity", c), ("best cake to add", f"({top[1]}, {top[2]})")),
                    at="max_value_using_cake = cake_value + max_values_at_capacities[current_capacity - cake_weight]")
        else:
            v.frame(f"Capacity {c}: no cake is light enough, so `best[{c}]` stays 0.", G(bad=[(0, c)]), variables(("capacity", c)))
    v.frame(f"`best[{cap}]` = {best[cap]}: three (3, 90) cakes weigh 9 and are worth 270, which beats one 160-value cake plus extras.",
            G(ok=[(0, cap)]), at="return max_values_at_capacities[weight_capacity]")
    return v.out()


CAKE = problem(
    pid="ic-cake-thief",
    title="The Cake Thief",
    file="cake_thief.py",
    difficulty="Hard",
    issues=[314, 540, 572, 604, 639],
    func="max_duffel_bag_value",
    params="cake_tuples, weight_capacity",
    statement="""
You're a renowned thief who has broken into the world's largest privately owned stock of cakes. Each type of cake has a **weight** and a **monetary value**, and the vault has **unlimited** cakes of every type.

Your duffel bag holds a limited total weight. Write a function that takes a list of `(weight, value)` tuples and the bag's weight capacity, and returns the **maximum total value** you can carry.

Weights and the capacity are non-negative integers. If a cake has **weight 0 and positive value**, you could carry infinitely many: return `float("inf")`.
""",
    examples=[
        "max_duffel_bag_value([(7, 160), (3, 90), (2, 15)], 20) -> 555   (six 3-pound cakes and one 2-pound cake)",
        "max_duffel_bag_value([(0, 5)], 10) -> inf",
    ],
    tests=[
        (([(7, 160), (3, 90), (2, 15)], 20), 555),
        (([(7, 160), (3, 90), (2, 15)], 10), 270),
        (([], 10), 0),
        (([(1, 1)], 0), 0),
        (([(4, 4), (5, 5)], 9), 9),
        (([(3, 40), (5, 70)], 9), 120),
        (([(2, 3)], 7), 9),
        (([(0, 5)], 10), float("inf")),
        (([(0, 0), (1, 2)], 3), 6),
        (([(51, 52), (50, 50)], 100), 100),
    ],
    solution='''
def max_duffel_bag_value(cake_tuples, weight_capacity):
    # max_values_at_capacities[c] = the most value that fits in capacity c
    max_values_at_capacities = [0] * (weight_capacity + 1)
    for current_capacity in range(weight_capacity + 1):
        current_max_value = 0
        for cake_weight, cake_value in cake_tuples:
            if cake_weight == 0 and cake_value != 0:
                return float("inf")
            if cake_weight <= current_capacity:
                max_value_using_cake = cake_value + max_values_at_capacities[current_capacity - cake_weight]
                current_max_value = max(max_value_using_cake, current_max_value)
        max_values_at_capacities[current_capacity] = current_max_value
    return max_values_at_capacities[weight_capacity]
''',
    approach="bottom-up unbounded knapsack: best[c] is the max over cakes that fit of value + best[c - weight], filled for c = 0..capacity.",
    complexity="O(n · k) time for n cake types and capacity k, O(k) space",
    teach=r"""
# The Cake Thief

## The problem in plain words

Unlimited copies of each cake type. A bag with a weight limit. Choose how many of each cake to take to maximize total value. (This is the **unbounded knapsack** problem.)

## Work an example by hand

Cakes `(7, 160)`, `(3, 90)`, `(2, 15)`, capacity 10.

A greedy thought: "take the most valuable cake first." One 160-cake uses 7 pounds, leaving 3 for a 90-cake: **250**. Another greedy thought: "take the best value per pound first." The (3, 90) cake is worth 30 per pound, the (7, 160) cake about 23. Three (3, 90) cakes weigh 9 for **270**, and nothing fits in the last pound. Here per-pound greed wins.

It doesn't always. Take cakes `(51, 52)` and `(50, 50)` with capacity 100. Per pound, the 51-pound cake is slightly better (about 1.02 against 1.0), and it's also the more valuable one, so both greedy rules take it first. That leaves 49 pounds, where nothing fits: **52**. Two 50-pound cakes would have given **100**. **Greedy is unreliable**, so you need to consider combinations.

## Start with brute force

Recursively try every cake as the next one in, for every remaining capacity:

```python
def best(capacity):
    answer = 0
    for weight, value in cakes:
        if weight <= capacity:
            answer = max(answer, value + best(capacity - weight))
    return answer
```

## Why that's slow

`best(10)` calls `best(3)`, `best(7)` and `best(8)`; `best(8)` calls `best(1)`, `best(5)`, `best(6)`… and the same capacities get solved again and again. It's exponential.

## The key insight

Look at that recursion: the only thing that changes between calls is **the capacity**. There are only capacity + 1 different subproblems (0, 1, …, k). Solve each once, smallest first, and store the answers:

> `best[c]` = the most value that fits in a bag of capacity c.

For each capacity c, imagine the **last cake** you put in. If it's a cake of weight w and value v, the rest of the bag (capacity c − w) should hold the best possible value for that capacity, which you've **already computed**. So:

> `best[c] = max over cakes with w ≤ c of (v + best[c − w])`, and 0 if nothing fits.

## The zero-weight cake

A cake with weight 0 and positive value can be taken infinitely many times: return infinity. A cake with weight 0 and value 0 is useless; skip it (if you didn't, it would reference `best[c]` while you're still computing it).

## The better way, step by step

1. `best = [0] * (weight_capacity + 1)`.
2. For each `current_capacity` from 0 to `weight_capacity`:
   1. `current_max_value = 0`.
   2. For each `(cake_weight, cake_value)`:
      - If weight is 0 and value isn't 0: return `float("inf")`.
      - If the cake fits: candidate = `cake_value + best[current_capacity - cake_weight]`; keep the larger of it and `current_max_value`.
   3. `best[current_capacity] = current_max_value`.
3. Return `best[weight_capacity]`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n · k)** for n cake types and capacity k.
- **Space: O(k)** for the table.

Note that k is a **number**, not the size of the input. A capacity of a billion means a billion-cell table. That's why knapsack is called "pseudo-polynomial."

## Common mistakes

- **Greedy by value or by value per pound.** Fails on many inputs.
- **Allowing each cake only once.** That's the 0/1 knapsack, a different problem. Here supplies are unlimited, so `best[c − w]` may already include the same cake.
- **Forgetting the weight-0 cases.**

## Edge cases to test

- No cakes, capacity 0.
- A cake heavier than the bag.
- Capacities where no combination fills the bag exactly.
- Zero-weight cakes with and without value.
""",
    hints=[
        ("Is taking the most valuable cake, or the best value per pound, always right?",
         "No. Leftover space matters; some combinations of lighter cakes beat a greedy pick. You have to consider combinations."),
        ("In a recursive brute force, what's the only thing that changes from one call to the next?",
         "The remaining capacity. So there are only capacity + 1 different subproblems."),
        ("Define best[c] as the most value that fits in capacity c. If the last cake in is (w, v), what's the total?",
         "v + best[c - w]. Take the max of that over every cake that fits."),
        ("In what order do you fill best[]? And what about a weight-0 cake?",
         "From c = 0 up to the capacity, so best[c - w] is ready when you need it. Weight 0 with positive value means infinity."),
    ],
    cards=[
        ("Cake Thief recurrence?",
         "best[c] = max over cakes with weight w <= c of (value + best[c - w]); best[0] = 0."),
        ("Cake Thief complexity?",
         "O(n · k) time and O(k) space for n cake types and capacity k."),
        ("Unbounded vs 0/1 knapsack?",
         "Unbounded allows unlimited copies of each item (best[c - w] may reuse it); 0/1 allows each item once."),
    ],
    viz=cake_viz,
)


# ---------------------------------------------------------------------------
# Two Egg Problem
# ---------------------------------------------------------------------------

def egg_viz():
    out = []
    v = Viz("Count floors, not drops", "How many floors can d drops cover with 2 eggs?")
    D = 6
    cover = [[0] * (D + 1) for _ in range(3)]
    rows = ["0 eggs", "1 egg", "2 eggs"]
    G = lambda **kw: grid("floors you can fully check", [r[:] for r in cover], rows=rows, cols=list(range(D + 1)), col_title="drops", **kw)
    v.frame("Flip the question: with a given number of eggs and drops, how many floors can you **guarantee** to sort out? Zero drops or zero eggs: zero floors.", G())
    for d in range(1, D + 1):
        cover[1][d] = d
    v.frame("With one egg you must go up one floor at a time, or a break leaves floors unchecked. So d drops cover d floors.",
            G(ok=[(1, d) for d in range(1, D + 1)]))
    for d in range(1, D + 1):
        cover[2][d] = cover[2][d - 1] + cover[1][d - 1] + 1
        v.frame(f"2 eggs, {d} drops: drop once. If it breaks, the 1 egg + {d - 1} drops below cover {cover[1][d - 1]} floors. If it survives, 2 eggs + {d - 1} drops above cover {cover[2][d - 1]}. Plus the floor you dropped from: {cover[1][d - 1]} + {cover[2][d - 1]} + 1 = **{cover[2][d]}**.",
                G(hl=[(1, d - 1), (2, d - 1)], ok=[(2, d)]), at="floors_covered += drops")
    v.frame("The 2-egg row is 1, 3, 6, 10, 15, 21: the triangular numbers d(d + 1) / 2. For 100 floors we need the first d with d(d + 1)/2 ≥ 100: d = 14 (105).",
            G(ok=[(2, d) for d in range(1, D + 1)]), text("14 drops is the best possible worst case for 100 floors.", "ok"), at="return drops")
    out.append(v.out())

    v2 = Viz("The drop schedule for 100 floors", "first drop from floor 14, then 13 floors higher, then 12 higher…")
    floors, step, f = [], 14, 0
    while f < 100:
        f = min(100, f + step)
        floors.append(f)
        step -= 1
    v2.frame("Plan: first egg from floor 14. If it breaks, check 1–13 one by one with the second egg: at most 13 more drops, 14 total.",
             array("first-egg drop floors", floors, hl=[0]), variables(("worst case", "1 + 13 = 14")))
    v2.frame("If it survives, go up **13** floors to 27, because one drop is used. A break there means checking 15–26: 2 + 12 = 14 drops worst case.",
             array("first-egg drop floors", floors, ok=[0], hl=[1]), variables(("worst case", "2 + 12 = 14")))
    v2.frame("Each skip is one smaller than the last, so every branch has the same worst case: 14. That balance is what makes 14 optimal.",
             array("first-egg drop floors", floors, ok=list(range(len(floors)))), variables(("worst case", 14)))
    out.append(v2.out())
    return out


EGG = problem(
    pid="ic-two-egg-problem",
    title="Two Egg Problem",
    file="two_egg_problem.py",
    difficulty="Medium",
    issues=[243, 441, 537, 569, 601, 636],
    func="min_drops",
    params="floors",
    statement="""
A building has some number of floors. Above a certain floor, an egg breaks when dropped from a window; at or below it, the egg survives. You have **two eggs**, and once an egg breaks it's gone.

Write a function that returns the **fewest drops** that guarantee finding the highest floor an egg survives, in the **worst case**, for a building with `floors` floors. (Interview Cake's version asks about 100 floors; the answer is 14.)
""",
    examples=["min_drops(100) -> 14", "min_drops(1) -> 1", "min_drops(3) -> 2"],
    tests=[
        ((100,), 14),
        ((1,), 1),
        ((2,), 2),
        ((3,), 2),
        ((4,), 3),
        ((6,), 3),
        ((7,), 4),
        ((10,), 4),
        ((36,), 8),
        ((37,), 9),
        ((0,), 0),
        ((1000,), 45),
    ],
    solution='''
def min_drops(floors):
    # With 2 eggs and d drops you can fully check 1 + 2 + ... + d floors:
    # drop the first egg d floors up, then d - 1 higher, then d - 2 higher...
    # (each break leaves exactly enough drops to walk the floors below with egg 2).
    drops = 0
    floors_covered = 0
    while floors_covered < floors:
        drops += 1
        floors_covered += drops
    return drops
''',
    approach="d drops with two eggs can cover 1 + 2 + ... + d floors (skip d, then d - 1, ...); return the smallest d whose triangular number reaches the floor count.",
    complexity="O(√n) time for n floors, O(1) space",
    teach=r"""
# Two Egg Problem

## The problem in plain words

Find the highest safe floor. Each drop either breaks an egg (you learn the floor is too high, and you've lost an egg) or doesn't (you learn it's safe, and keep the egg). You want a plan whose **worst case** uses the fewest drops.

## Work an example by hand: one egg

With a single egg, you have no choice: try floor 1, then 2, then 3… If you skipped a floor and the egg broke, you'd never know whether the skipped floor was safe. So one egg and n floors needs **n drops** in the worst case.

## Start with brute force: two eggs, fixed jumps

Use the first egg to jump ahead, say 10 floors at a time: 10, 20, 30, … When it breaks, use the second egg one floor at a time on the 9 floors below.

Worst case: the first egg survives up to 90, breaks at 100, then you check 91–99. That's 10 + 9 = **19 drops**.

## Why fixed jumps are wasteful

Late in the search, the first egg has **already used many drops**, yet the second egg still might need 9 more. Early on, the first egg has used few drops, so you could afford a bigger gap there. The worst cases aren't balanced.

## The key insight: shrink each jump by one

Balance it so **every** way of failing costs the same total. If the first drop is from floor d and it breaks, egg 2 checks floors 1 to d − 1: 1 + (d − 1) = d drops. If it survives, you've spent one drop, so the next gap must be **one smaller**: drop from d + (d − 1). Then d + (d − 1) + (d − 2), and so on.

The gaps d, d − 1, d − 2, …, 1 cover d + (d − 1) + … + 1 = **d(d + 1)/2** floors. So the answer is the smallest d with d(d + 1)/2 ≥ floors. For 100: 13·14/2 = 91 is too small, 14·15/2 = 105 is enough. **14 drops.**

## The same idea as dynamic programming

Ask the question backwards: "with e eggs and d drops, how many floors can I fully check?" Call it `cover(e, d)`. Drop once:

- It breaks: you have e − 1 eggs and d − 1 drops for the floors **below**: `cover(e − 1, d − 1)` floors.
- It survives: e eggs and d − 1 drops for the floors **above**: `cover(e, d − 1)` floors.
- Plus the floor you dropped from.

`cover(e, d) = cover(e − 1, d − 1) + cover(e, d − 1) + 1`. With one egg that gives d; with two eggs it gives 1, 3, 6, 10, 15… the triangular numbers. Increase d until `cover(2, d)` reaches the number of floors. The visualization fills that table.

## The better way, step by step

1. `drops = 0`, `floors_covered = 0`.
2. While `floors_covered < floors`: `drops += 1`, `floors_covered += drops`.
3. Return `drops`.

(You can also solve d(d + 1)/2 ≥ n with the quadratic formula: d = ⌈(−1 + √(1 + 8n)) / 2⌉. The loop avoids floating-point surprises.)

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(√n).** The loop runs d times, and d grows like √(2n).
- **Space: O(1).**

## Common mistakes

- **Answering 19 or 20** (fixed jumps of 10). It works, but it isn't the minimum.
- **Binary search with the first egg** (drop at 50). If it breaks, the second egg needs up to 49 more drops.
- **Off-by-one on the triangular number:** check 3 floors (2 drops) and 4 floors (3 drops) by hand.

## Edge cases to test

- 0, 1, 2, 3 floors.
- Exactly a triangular number (36 floors → 8) and one more (37 → 9).
""",
    hints=[
        ("With only one egg, what's your only safe strategy, and how many drops can it take?",
         "Go up one floor at a time; n floors can take n drops."),
        ("With two eggs and jumps of 10 floors, what's the worst case for 100 floors, and why is it unbalanced?",
         "19 drops. Late breaks cost many first-egg drops plus 9 more; early breaks cost few. The worst cases differ."),
        ("If every failure should cost the same total, how should each jump compare to the one before?",
         "Each jump is one floor smaller, because one more drop has already been spent."),
        ("Gaps of d, d - 1, ..., 1 cover how many floors?",
         "d(d + 1)/2. Find the smallest d where that reaches the number of floors."),
    ],
    cards=[
        ("Two Egg Problem: answer for 100 floors and why?",
         "14: jumps of 14, 13, 12... cover 14·15/2 = 105 floors with the same worst case on every branch."),
        ("Two Egg Problem as DP?",
         "cover(e, d) = cover(e - 1, d - 1) + cover(e, d - 1) + 1; find the smallest d with cover(2, d) >= floors."),
    ],
    viz=egg_viz,
)


PROBLEMS = [CAKE, FIB, EGG]
