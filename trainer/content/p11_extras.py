"""Extras: math, randomness and bit manipulation. Five Interview Cake problems that don't fit the ten patterns."""

import random
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build"))
from iclib import (problem, Viz, array, grid, rects, bars, variables, text, table)  # noqa: E402

MODULE = {
    "id": "ic-11",
    "title": "Math, randomness and bits",
    "folder": "extras-math-and-bits",
    "lesson": r"""
# Math, randomness and bits

These five problems don't fit a data-structure pattern. Each one hinges on a single idea worth carrying into other problems.

## 1. Break 2-D problems into 1-D problems (Rectangular Love)

Two rectangles overlap exactly when their **x-ranges** overlap **and** their **y-ranges** overlap. Each of those is a simple question about two segments on a line. Splitting a geometric problem by axis turns a mess of cases into two small, identical functions.

Overlap of two segments `[a1, a2]` and `[b1, b2]`: the overlap starts at the larger start and ends at the smaller end. It's real only if `start < end`.

```python
start = max(a1, b1)
end = min(a2, b2)
overlap = end - start if start < end else None
```

## 2. Rejection sampling (the dice problems)

To build a fair random choice out of another random source, generate **equally likely outcomes**, keep a set of them whose size is a multiple of what you need, and **reroll on anything else**. The reroll is what keeps every kept outcome equally likely. Taking a remainder (`rand7() % 5`) without rerolling is the classic mistake: some results come up more often.

Two dice give 5 × 5 = 25 equally likely pairs; that's how you get more outcomes than one die has.

## 3. Fisher-Yates (In-Place Shuffle)

A fair shuffle must make every ordering equally likely. Fisher-Yates does it in one pass: for each position from the front, pick a random item **from the part not yet placed** (including the current position) and swap it in. Picking from the *whole* list each time looks similar and is biased.

## 4. XOR cancels pairs (The Stolen Breakfast Drone)

`^` is bitwise exclusive-or. Three facts make it a tool:

- `x ^ x == 0` (anything cancels itself)
- `x ^ 0 == x`
- order doesn't matter: `a ^ b ^ a == b`

So XOR-ing a whole list where everything appears twice except one item leaves exactly that item, in O(1) space.

## 5. Ask "what would a good test show?"

Randomized code is hard to test by looking at one output. Run it many times and check the **distribution**: every outcome should show up about equally often. The tests in this module do exactly that.
""",
    "cards": [
        ("When do two axis-aligned rectangles overlap?",
         "When their x-ranges overlap and their y-ranges overlap."),
        ("What is rejection sampling?",
         "Generate equally likely outcomes, keep a set whose size fits your target, and reroll on the rest."),
        ("The three XOR facts behind 'find the unpaired item'?",
         "x ^ x = 0, x ^ 0 = x, and XOR is order-independent."),
    ],
}


# ---------------------------------------------------------------------------
# Rectangular Love
# ---------------------------------------------------------------------------

def _seg(p1, len1, p2, len2):
    start = max(p1, p2)
    end = min(p1 + len1, p2 + len2)
    if start >= end:
        return None, None
    return start, end - start


def rect_viz():
    out = []
    for r1, r2, title in (({"left_x": 1, "bottom_y": 1, "width": 6, "height": 3}, {"left_x": 5, "bottom_y": 2, "width": 3, "height": 6}, "Overlapping"),
                          ({"left_x": 1, "bottom_y": 1, "width": 3, "height": 3}, {"left_x": 4, "bottom_y": 1, "width": 3, "height": 3}, "Touching edges only")):
        v = Viz(title, "rectangles as (left_x, bottom_y, width, height)")
        sh = lambda extra=(): [dict(x=r1["left_x"], y=r1["bottom_y"], w=r1["width"], h=r1["height"], name="rect1", tone="blue"),
                               dict(x=r2["left_x"], y=r2["bottom_y"], w=r2["width"], h=r2["height"], name="rect2", tone="purple"), *extra]
        v.frame("Rectangles overlap only if their **x-ranges** overlap **and** their **y-ranges** overlap. Check each axis on its own.",
                rects("plane", sh(), span=[0, 10, 0, 9]))
        xs, xw = _seg(r1["left_x"], r1["width"], r2["left_x"], r2["width"])
        v.frame(f"x-axis: rect1 covers {r1['left_x']}–{r1['left_x'] + r1['width']}, rect2 covers {r2['left_x']}–{r2['left_x'] + r2['width']}. Overlap starts at the larger start ({max(r1['left_x'], r2['left_x'])}) and ends at the smaller end ({min(r1['left_x'] + r1['width'], r2['left_x'] + r2['width'])})."
                + (f" Width {xw}." if xw else " Start ≥ end: no overlap on x."),
                rects("plane", sh(), span=[0, 10, 0, 9]), variables(("x overlap start", xs), ("x overlap width", xw)),
                at="highest_start_point = max(point1, point2)")
        ys, yh = _seg(r1["bottom_y"], r1["height"], r2["bottom_y"], r2["height"])
        v.frame("y-axis: the same function, given the bottoms and heights." + (f" Height {yh}." if yh else " No overlap on y."),
                rects("plane", sh(), span=[0, 10, 0, 9]), variables(("x overlap", (xs, xw)), ("y overlap", (ys, yh))),
                at="y_overlap_point, overlap_height = find_range_overlap(")
        if xw and yh:
            v.frame(f"Both axes overlap, so the overlap rectangle starts at ({xs}, {ys}) and is {xw} × {yh}.",
                    rects("plane", sh([dict(x=xs, y=ys, w=xw, h=yh, name="overlap", tone="green", solid=True)]), span=[0, 10, 0, 9]),
                    at="return {")
        else:
            v.frame("One axis has no overlap (here they only share an edge, which has zero width), so there's no overlap rectangle: return `None`.",
                    rects("plane", sh(), span=[0, 10, 0, 9]), text("Touching isn't overlapping: the overlap would have zero area.", "bad"), at="return None")
        out.append(v.out())
    return out


RECT = problem(
    pid="ic-rectangular-love",
    title="Rectangular Love",
    file="rectangular_love.py",
    difficulty="Medium",
    issues=[206, 241, 309, 439, 535, 567, 599],
    func="find_rectangular_overlap",
    params="rect1, rect2",
    statement="""
A dating site wants to show users the area where their location rectangles overlap. Each rectangle is a dict with `left_x`, `bottom_y`, `width` and `height`; sides are parallel to the x and y axes.

Write a function that returns the **overlapping rectangle** in the same format, or `None` if the rectangles don't overlap. Rectangles that only touch along an edge or at a corner don't overlap.
""",
    examples=[
        "rect1 = {left_x: 1, bottom_y: 1, width: 6, height: 3}, rect2 = {left_x: 5, bottom_y: 2, width: 3, height: 6}",
        "  -> {left_x: 5, bottom_y: 2, width: 2, height: 2}",
    ],
    tests=[
        (({"left_x": 1, "bottom_y": 1, "width": 6, "height": 3}, {"left_x": 5, "bottom_y": 2, "width": 3, "height": 6}),
         {"left_x": 5, "bottom_y": 2, "width": 2, "height": 2}),
        (({"left_x": 1, "bottom_y": 1, "width": 3, "height": 3}, {"left_x": 4, "bottom_y": 1, "width": 3, "height": 3}), None),
        (({"left_x": 0, "bottom_y": 0, "width": 10, "height": 10}, {"left_x": 2, "bottom_y": 3, "width": 2, "height": 2}),
         {"left_x": 2, "bottom_y": 3, "width": 2, "height": 2}),
        (({"left_x": 0, "bottom_y": 0, "width": 2, "height": 2}, {"left_x": 2, "bottom_y": 2, "width": 2, "height": 2}), None),
        (({"left_x": 0, "bottom_y": 0, "width": 2, "height": 2}, {"left_x": 5, "bottom_y": 5, "width": 2, "height": 2}), None),
        (({"left_x": -3, "bottom_y": -3, "width": 4, "height": 4}, {"left_x": -1, "bottom_y": -2, "width": 5, "height": 1}),
         {"left_x": -1, "bottom_y": -2, "width": 2, "height": 1}),
        (({"left_x": 1, "bottom_y": 1, "width": 4, "height": 4}, {"left_x": 1, "bottom_y": 1, "width": 4, "height": 4}),
         {"left_x": 1, "bottom_y": 1, "width": 4, "height": 4}),
        (({"left_x": 0, "bottom_y": 0, "width": 5, "height": 1}, {"left_x": 2, "bottom_y": 3, "width": 1, "height": 5}), None),
    ],
    solution='''
def find_range_overlap(point1, length1, point2, length2):
    # The overlap starts at the later start and ends at the earlier end
    highest_start_point = max(point1, point2)
    lowest_end_point = min(point1 + length1, point2 + length2)
    if highest_start_point >= lowest_end_point:
        return None, None
    return highest_start_point, lowest_end_point - highest_start_point


def find_rectangular_overlap(rect1, rect2):
    x_overlap_point, overlap_width = find_range_overlap(
        rect1["left_x"], rect1["width"], rect2["left_x"], rect2["width"])
    y_overlap_point, overlap_height = find_range_overlap(
        rect1["bottom_y"], rect1["height"], rect2["bottom_y"], rect2["height"])
    if not overlap_width or not overlap_height:
        return None
    return {
        "left_x": x_overlap_point,
        "bottom_y": y_overlap_point,
        "width": overlap_width,
        "height": overlap_height,
    }
''',
    approach="split into the x and y axes; on each, the overlap runs from the larger start to the smaller end and exists only if start < end.",
    complexity="O(1) time and space",
    teach=r"""
# Rectangular Love

## The problem in plain words

Two rectangles, sides parallel to the axes. Return the rectangle where they overlap, or `None`.

## Work an example by hand

rect1 spans x from 1 to 7 and y from 1 to 4. rect2 spans x from 5 to 8 and y from 2 to 8. Sketch it: they overlap in a box from x = 5 to 7 and y = 2 to 4. That's left 5, bottom 2, width 2, height 2.

## Start with brute force: case by case

The tempting approach is to enumerate the ways two rectangles can sit: one inside the other, overlapping on the left, on a corner, crossing like a plus sign… There are many cases, each with its own formula, and it's very easy to miss one.

## Why that's a trap

The number of cases is the problem. Every case is a chance for a bug, and the interviewer will find the one you forgot.

## The key insight: one axis at a time

A rectangle is just an **x-range times a y-range**. Two rectangles overlap exactly when their x-ranges overlap **and** their y-ranges overlap, and the overlap rectangle is the x-overlap times the y-overlap.

So solve the **1-D** problem once: where do two segments on a line overlap?

- The overlap **starts** at whichever segment starts later: `max(start1, start2)`.
- It **ends** at whichever segment ends sooner: `min(end1, end2)`.
- If `start >= end`, they don't overlap. (Equal means they only touch: zero length.)

Then call it once for x and once for y. Every "case" from the brute force is handled by those two lines.

## The better way, step by step

1. Write `find_range_overlap(point1, length1, point2, length2)` returning `(start, length)` or `(None, None)`.
2. Call it with the left edges and widths, then the bottom edges and heights.
3. If either axis has no overlap, return `None`.
4. Otherwise return the dict built from the two results.

## Watch it run

[[watch]]

## How fast is it?

- **O(1)** time and space.

## Common mistakes

- **Treating touching as overlapping.** Use `>=` in the "no overlap" test so a shared edge (zero width) returns `None`.
- **Checking `if not overlap_width`** when width could legitimately be 0? It can't be here, since zero-length overlaps are already `None`. But be careful with `not` on numbers: `not 0` is `True`.
- **Mixing up width with right edge.** The input gives width; the right edge is `left_x + width`.

## Edge cases to test

- One rectangle inside the other.
- Touching along an edge, touching at a corner.
- Overlap on x only, or on y only.
- Negative coordinates.
""",
    hints=[
        ("Is there a way to avoid listing every way two rectangles can be arranged?",
         "Treat each axis separately. Rectangles overlap only if their x-ranges overlap and their y-ranges overlap."),
        ("Two segments on a line: where does their overlap start?",
         "At the larger of the two starting points."),
        ("And where does it end, and when is there no overlap?",
         "At the smaller of the two end points. If start >= end, there's no overlap (equal means they only touch)."),
        ("How do you put the two axes back together?",
         "If either axis has no overlap, return None; otherwise build the dict from the x and y results."),
    ],
    cards=[
        ("Overlap of two segments on a line?",
         "start = max(starts), end = min(ends); it exists only if start < end."),
        ("Rectangular Love: the big simplification?",
         "Solve the 1-D overlap once and apply it to the x-axis and the y-axis."),
    ],
    viz=rect_viz,
)


# ---------------------------------------------------------------------------
# Dice
# ---------------------------------------------------------------------------

DICE_HELPERS_7 = '''
import random

ROLLS = [0]


def rand7():
    """A fair 7-sided die. This is the only randomness you may use."""
    ROLLS[0] += 1
    return random.randint(1, 7)
'''

DICE_HELPERS_5 = '''
import random

ROLLS = [0]


def rand5():
    """A fair 5-sided die. This is the only randomness you may use."""
    ROLLS[0] += 1
    return random.randint(1, 5)
'''


def dice_check(func, sides):
    return f"""
trials, seed = args
random.seed(seed)
ROLLS[0] = 0
counts = [0] * {sides}
for _ in range(trials):
    r = {func}()
    if not isinstance(r, int) or not 1 <= r <= {sides}:
        return f"returned {{r!r}}, which isn't a whole number from 1 to {sides}"
    counts[r - 1] += 1
if ROLLS[0] == 0:
    return "never called the die you were given"
expected = trials / {sides}
worst = max(abs(c - expected) / expected for c in counts)
if worst > 0.08:
    return f"not uniform: counts {{counts}}"
return "uniform"
"""


def die5_viz():
    v = Viz("Reroll when the result is too big", "rand5() from rand7()")
    random.seed(4)
    rolls = []
    results = []
    counts = [0] * 7
    v.frame("rand7() gives 1 to 7, each with probability 1/7. Keep 1 to 5; on a 6 or 7, roll again.",
            array("rand7 rolls", rolls), variables(("kept results", results)), at="roll = rand7()")
    for _ in range(9):
        r = random.randint(1, 7)
        rolls.append(r)
        counts[r - 1] += 1
        if r <= 5:
            results.append(r)
            v.frame(f"Rolled {r}: it's 1 to 5, so return it.", array("rand7 rolls", rolls, ok=[len(rolls) - 1]),
                    variables(("kept results", results)), at="return roll")
        else:
            v.frame(f"Rolled {r}: too big. Throw it away and roll again.", array("rand7 rolls", rolls, bad=[len(rolls) - 1]),
                    variables(("kept results", results)), at="while roll > 5:")
    v.frame("Why is that fair? Given that a roll was kept, it's equally likely to be any of 1 to 5. The rerolls only add time, never bias.",
            bars("probability of each kept value", [1, 1, 1, 1, 1], labels=[1, 2, 3, 4, 5], ok=[0, 1, 2, 3, 4]),
            text("rand7() % 5 + 1 would map both 1 and 6 to 2 and both 2 and 7 to 3: 2 and 3 would come up twice as often as 4, 5 or 1.", "bad"))
    return v.out()


DIE5 = problem(
    pid="ic-simulate-5-sided-die",
    title="Simulate 5-sided die",
    file="simulate_5_sided_die.py",
    difficulty="Easy",
    issues=[229, 427, 523, 555, 587],
    func="rand5",
    params="",
    helpers=DICE_HELPERS_7,
    statement="""
You have a function `rand7()` that returns a random whole number from 1 to 7, each equally likely.

Use it to write `rand5()`, which returns a random whole number from 1 to 5, **each equally likely**. `rand7()` is the only randomness you may use.

The tests roll your die tens of thousands of times and check that every face comes up about equally often.
""",
    examples=["rand5() -> 3", "rand5() -> 5", "over many rolls, each of 1..5 shows up about 20% of the time"],
    tests=[
        ((20000, 1), "uniform"),
        ((20000, 2), "uniform"),
        ((20000, 3), "uniform"),
    ],
    call=dice_check("rand5", 5),
    show="""
return f"{args[0]} rolls, seed {args[1]}" """,
    solution='''
def rand5():
    roll = rand7()
    while roll > 5:
        roll = rand7()
    return roll
''',
    approach="rejection sampling: roll rand7 and reroll on 6 or 7; every kept value from 1 to 5 is equally likely.",
    complexity="O(1) expected time (7/5 rolls on average), unbounded in the worst case; O(1) space",
    teach=r"""
# Simulate 5-sided die

## The problem in plain words

You have a fair 7-sided die. Make a fair 5-sided die out of it.

## Work an example by hand

Roll the 7-sided die. If it shows 1 to 5, use that. If it shows 6 or 7, ignore the roll and roll again.

Is that fair? Imagine 700 rolls. About 100 of each face. You keep the 500 rolls that show 1 to 5, about 100 of each. Those kept rolls are evenly spread across 1 to 5. The 6s and 7s just cost you extra rolls.

## Start with brute force: take a remainder

```python
def rand5():
    return rand7() % 5 + 1
```

It looks clever and returns values in the right range.

## Why that's wrong

Map each of the 7 faces through `% 5 + 1`:

| rand7 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| result | 2 | 3 | 4 | 5 | 1 | 2 | 3 |

Results 2 and 3 each come from **two** faces; 1, 4 and 5 from one. So 2 and 3 show up twice as often. Seven outcomes can't be split evenly into five groups. No arithmetic trick on a single roll fixes that.

## The key insight: rejection sampling

When the outcomes don't divide evenly, **throw away the extras and try again**. Keep only the outcomes that split evenly (here, exactly 1 to 5), and reroll on anything else.

## The better way, step by step

1. `roll = rand7()`.
2. While `roll > 5`: `roll = rand7()`.
3. Return `roll`.

## Watch it run

[[watch]]

## How fast is it?

- **Expected O(1).** Each roll is kept with probability 5/7, so you need 7/5 = 1.4 rolls on average.
- **Worst case unbounded:** in theory you could roll 6s forever. In practice the chance of needing more than 20 rolls is about one in 80 billion. Say this in an interview; it shows you understand the trade.

## Common mistakes

- **Taking a remainder.** Biased, as shown above.
- **Scaling with floats**, like `int(rand7() * 5 / 7)`. Still seven outcomes into five buckets: still biased.
- **Rerolling the wrong range.** Keep exactly the values you can return.

## Edge cases to test

The tests can't test a single roll. They roll 20,000 times and check each face lands within 8% of the expected count. A biased version fails by a wide margin.
""",
    hints=[
        ("Try rand7() % 5 + 1. Which results can each come from two different faces?",
         "6 maps to 2 and 7 maps to 3, so 2 and 3 are twice as likely as 1, 4 and 5."),
        ("Seven equally likely outcomes, five buckets. Can any rule on a single roll split them evenly?",
         "No. 7 isn't a multiple of 5, so some bucket always gets more."),
        ("What if you simply didn't accept some outcomes?",
         "Keep 1 to 5, and on 6 or 7 roll again. Every kept value is equally likely."),
        ("How many rolls does that take on average?",
         "7/5 = 1.4, since each roll is kept with probability 5/7."),
    ],
    cards=[
        ("Why is rand7() % 5 + 1 not a fair 5-sided die?",
         "Seven outcomes don't split evenly into five; 2 and 3 each get two faces."),
        ("rand5 from rand7?",
         "Roll rand7 and reroll while the result is above 5."),
    ],
    viz=die5_viz,
)


def die7_viz():
    v = Viz("Two rolls make 25 equally likely cells", "rand7() from rand5()")
    cells = [[None] * 5 for _ in range(5)]
    for r1 in range(5):
        for r2 in range(5):
            outcome = r1 * 5 + r2 + 1
            cells[r1][r2] = (outcome - 1) % 7 + 1 if outcome <= 21 else "✗"
    G = lambda **kw: grid("outcome table", cells, rows=[1, 2, 3, 4, 5], cols=[1, 2, 3, 4, 5], row_title="roll 1", col_title="roll 2", **kw)
    v.frame("One rand5() roll has only 5 outcomes; we need 7. Two rolls give 5 × 5 = 25 equally likely pairs. Number them 1 to 25.",
            grid("pair number", [[r * 5 + c + 1 for c in range(5)] for r in range(5)], rows=[1, 2, 3, 4, 5], cols=[1, 2, 3, 4, 5], row_title="roll 1", col_title="roll 2"),
            at="outcome_number = (roll1 - 1) * 5 + (roll2 - 1) + 1")
    v.frame("21 is the biggest multiple of 7 that fits in 25. Map pairs 1–21 to 1–7 (three cells each) and mark pairs 22–25 as rerolls.",
            G(bad=[(4, 1), (4, 2), (4, 3), (4, 4)]), at="if outcome_number > 21:")
    sevens = [(r, c) for r in range(5) for c in range(5) if cells[r][c] == 7]
    v.frame("Every result from 1 to 7 owns exactly three cells, so each is equally likely. Here are the three cells that produce 7.",
            G(ok=sevens, bad=[(4, 1), (4, 2), (4, 3), (4, 4)]), at="return (outcome_number - 1) % 7 + 1")
    random.seed(11)
    for _ in range(3):
        r1, r2 = random.randint(1, 5), random.randint(1, 5)
        val = cells[r1 - 1][r2 - 1]
        v.frame(f"Rolled ({r1}, {r2}) → pair {(r1 - 1) * 5 + r2}" + (f" → result {val}." if val != "✗" else ": one of the four extras. Roll both again."),
                G(ok=[(r1 - 1, r2 - 1)] if val != "✗" else None, bad=[(r1 - 1, r2 - 1)] if val == "✗" else None, hl=None),
                variables(("roll1", r1), ("roll2", r2)), at="roll1 = rand5()")
    v.frame("Each attempt succeeds with probability 21/25, so on average it takes about 1.19 attempts (2.4 rolls).",
            text("Pick the largest multiple of the target that fits, map it with a remainder, and reroll the rest.", "ok"))
    return v.out()


DIE7 = problem(
    pid="ic-simulate-7-sided-die",
    title="Simulate 7-sided die",
    file="simulate_7_sided_die.py",
    difficulty="Medium",
    issues=[230, 298, 428, 524, 556, 588, 623],
    func="rand7",
    params="",
    helpers=DICE_HELPERS_5,
    statement="""
You have a function `rand5()` that returns a random whole number from 1 to 5, each equally likely.

Use it to write `rand7()`, which returns a random whole number from 1 to 7, **each equally likely**. `rand5()` is the only randomness you may use.

The tests roll your die tens of thousands of times and check that every face comes up about equally often.
""",
    examples=["rand7() -> 6", "over many rolls, each of 1..7 shows up about 14.3% of the time"],
    tests=[
        ((21000, 1), "uniform"),
        ((21000, 2), "uniform"),
        ((21000, 3), "uniform"),
    ],
    call=dice_check("rand7", 7),
    show="""
return f"{args[0]} rolls, seed {args[1]}" """,
    solution='''
def rand7():
    while True:
        # Two rolls give 25 equally likely pairs, numbered 1 to 25
        roll1 = rand5()
        roll2 = rand5()
        outcome_number = (roll1 - 1) * 5 + (roll2 - 1) + 1
        # Pairs 22-25 would make the split uneven: roll again
        if outcome_number > 21:
            continue
        return (outcome_number - 1) % 7 + 1
''',
    approach="two rand5 rolls give 25 equally likely pairs; keep the first 21 (three per result), map them with a remainder, reroll on 22-25.",
    complexity="O(1) expected time (about 1.19 attempts), unbounded worst case; O(1) space",
    teach=r"""
# Simulate 7-sided die

## The problem in plain words

The reverse of the last problem: you have a fair 5-sided die and need a fair 7-sided one. Rejecting rolls alone can't help, because one roll only has 5 outcomes and you need 7.

## Work an example by hand

Roll the 5-sided die **twice**. The pair (first, second) has 5 × 5 = **25** possible values, all equally likely. Number them like a two-digit number in base 5:

```
pair number = (roll1 - 1) * 5 + (roll2 - 1) + 1     → 1 to 25
```

Now you have 25 equally likely outcomes. You need groups of equal size for 7 results. 25 isn't a multiple of 7, but **21** is (7 × 3). So use pairs 1–21 (three each per result) and reroll on 22–25.

## Start with brute force: add the dice

```python
def rand7():
    return (rand5() + rand5()) % 7 + 1
```

## Why that's wrong

Sums aren't evenly distributed: with two dice, a total of 6 has many ways to happen and a total of 2 only one (it's why 7 is the most common roll with two regular dice). Adding destroys the "equally likely" property. You need each **pair** to count as its own outcome, which the base-5 numbering does.

## The key insight

Combine rolls so every combination is a **distinct, equally likely** outcome (multiply the counts, don't add the values). Then apply rejection sampling: keep the largest multiple of 7 that fits (21), map it down with `% 7`, and reroll the rest.

## The better way, step by step

1. Loop forever:
   1. `roll1 = rand5()`, `roll2 = rand5()`.
   2. `outcome_number = (roll1 - 1) * 5 + (roll2 - 1) + 1`.
   3. If `outcome_number > 21`: continue (reroll both).
   4. Return `(outcome_number - 1) % 7 + 1`.

## Watch it run

[[watch]]

## How fast is it?

- **Expected O(1).** Each attempt succeeds with probability 21/25 = 0.84, so about 1.19 attempts, or 2.4 calls to `rand5()`, on average.
- **Worst case unbounded**, with vanishing probability.

A neat refinement: the 4 rejected outcomes are themselves equally likely, so they're a fair 4-sided die you could reuse instead of throwing away. Mention it as an optimization; it isn't needed.

## Common mistakes

- **Adding the two rolls.** Sums aren't uniform.
- **Using all 25 outcomes with `% 7`.** Results 1–4 would get 4 cells and 5–7 only 3.
- **Rerolling only the second die.** After a rejection, start completely fresh.

## Edge cases to test

As with the other dice, the tests roll 21,000 times and check every face is within 8% of the expected count.
""",
    hints=[
        ("One rand5() roll has 5 outcomes, but you need 7. How can you get more equally likely outcomes?",
         "Roll twice. The pair (roll1, roll2) has 25 equally likely values."),
        ("Why not just add the two rolls?",
         "Sums aren't equally likely: middle totals have more ways to happen."),
        ("25 isn't a multiple of 7. What do you do?",
         "Use the first 21 outcomes (three per result) and reroll on 22 to 25."),
        ("How do you turn outcome numbers 1 to 21 into 1 to 7?",
         "(outcome - 1) % 7 + 1."),
    ],
    cards=[
        ("rand7 from rand5?",
         "Two rolls give 25 equally likely pairs; keep 1-21, return (n - 1) % 7 + 1, reroll on 22-25."),
        ("Why does adding two dice break uniformity?",
         "Different totals have different numbers of ways to happen; middle totals are more likely."),
    ],
    viz=die7_viz,
)


# ---------------------------------------------------------------------------
# In-Place Shuffle
# ---------------------------------------------------------------------------

SHUFFLE_HELPERS = '''
import random

CALLS = [0]


def get_random(floor, ceiling):
    """A random whole number from floor to ceiling, inclusive. Use this for randomness."""
    CALLS[0] += 1
    return random.randint(floor, ceiling)
'''


def shuffle_viz():
    v = Viz("Fisher-Yates, front to back", "shuffle([A, B, C, D, E])")
    items = list("ABCDE")
    random.seed(3)
    v.frame("Everything to the left of `i` is final. At each step, choose a random item from the **unplaced** part (from `i` to the end) and swap it into position `i`.",
            array("the_list", items, ptr={"i": 0}, rng=(0, 4)), at="for index_we_are_choosing_for in range(0, len(the_list) - 1):")
    for i in range(len(items) - 1):
        j = random.randint(i, len(items) - 1)
        v.frame(f"`i` = {i}. Pick a random index from {i} to {len(items) - 1}: got {j}.",
                array("the_list", items, ptr={"i": i, "random": j}, rng=(i, len(items) - 1), hl=[j], ok=list(range(i))),
                variables(("choices", len(items) - i)), at="random_choice_index = get_random(index_we_are_choosing_for, last_index_in_the_list)")
        items[i], items[j] = items[j], items[i]
        v.frame(f"Swap positions {i} and {j}" + (" (the same position: the item stays)." if i == j else ".") + f" Position {i} is now final.",
                array("the_list", items, ptr={"i": i}, ok=list(range(i + 1)), rng=(i, len(items) - 1)), at="the_list[index_we_are_choosing_for], the_list[random_choice_index] = \\")
    v.frame("The last position has only one item left, so it's already decided. Each ordering came from a unique sequence of choices: 5 × 4 × 3 × 2 × 1 = 120 sequences for 120 orderings. Fair.",
            array("the_list", items, ok=list(range(5))),
            text("Picking from the whole list each time gives 5⁵ = 3125 sequences for 120 orderings; 3125 isn't divisible by 120, so some orderings must be more likely.", "bad"))
    return v.out()


SHUFFLE = problem(
    pid="ic-in-place-shuffle",
    title="In-Place Shuffle",
    file="in_place_shuffle.py",
    difficulty="Medium",
    issues=[213, 316, 542, 574, 606],
    func="shuffle",
    params="the_list",
    helpers=SHUFFLE_HELPERS,
    statement="""
Write a function that **shuffles a list in place** so that **every possible ordering is equally likely**. Use the provided `get_random(floor, ceiling)` for randomness; it returns a whole number from floor to ceiling, inclusive.

The function returns nothing; it rearranges the list it's given. The tests shuffle a small list many times and check that every ordering shows up about equally often.
""",
    examples=["the_list = [1, 2, 3]; shuffle(the_list)  ->  the_list might be [3, 1, 2]",
              "over many shuffles, each of the 6 orderings shows up about 1/6 of the time"],
    tests=[
        (([1, 2, 3], 24000, 1), "uniform"),
        ((["a", "b", "c", "d"], 24000, 2), "uniform"),
        (([7], 50, 3), "uniform"),
        (([], 10, 4), "uniform"),
    ],
    call="""
from itertools import permutations
original, trials, seed = args
random.seed(seed)
CALLS[0] = 0
counts = {p: 0 for p in permutations(original)}
for _ in range(trials):
    the_list = list(original)
    result = shuffle(the_list)
    if result is not None and result is not the_list:
        return "returned a new list; shuffle in place instead"
    if sorted(map(str, the_list)) != sorted(map(str, original)):
        return f"lost or duplicated items: {the_list}"
    counts[tuple(the_list)] += 1
if len(original) > 1 and CALLS[0] == 0:
    return "never called get_random"
expected = trials / len(counts)
worst = max(abs(c - expected) / expected for c in counts.values())
if len(original) > 1 and worst > 0.07:
    return "not uniform: " + ", ".join(f"{''.join(map(str, p))}={c}" for p, c in counts.items())
return "uniform"
""",
    show="""
return f"{args[0]!r}, shuffled {args[1]} times" """,
    timeout=20,
    solution='''
def shuffle(the_list):
    if len(the_list) <= 1:
        return
    last_index_in_the_list = len(the_list) - 1
    for index_we_are_choosing_for in range(0, len(the_list) - 1):
        # Choose from the items not yet placed (this position included)
        random_choice_index = get_random(index_we_are_choosing_for, last_index_in_the_list)
        if random_choice_index != index_we_are_choosing_for:
            the_list[index_we_are_choosing_for], the_list[random_choice_index] = \\
                the_list[random_choice_index], the_list[index_we_are_choosing_for]
''',
    approach="Fisher-Yates: for each position from the front, swap in a random item chosen from that position to the end.",
    complexity="O(n) time, O(1) space",
    teach=r"""
# In-Place Shuffle

## The problem in plain words

Rearrange the list randomly, in place, such that **every ordering has exactly the same chance**. For 3 items there are 6 orderings, so each must come up 1/6 of the time.

## Work an example by hand

Think of drawing names from a hat to fill seats in order:

1. Seat 1: draw any of the 3 names.
2. Seat 2: draw from the 2 names still in the hat.
3. Seat 3: the last name.

3 × 2 × 1 = 6 ways to draw, one for each ordering. Fair. Fisher-Yates is this, done inside the list: the "hat" is the part of the list to the right of the current position.

## Start with brute force

Pick a random ordering from the list of all orderings. That's fair, but building all n! orderings is impossibly slow for any real list. Or: copy items out of the list one at a time at random positions into a new list (fair, but O(n) extra space, and removing from the middle of a list is O(n) each time).

## The tempting wrong answer

```python
for i in range(len(the_list)):
    j = get_random(0, len(the_list) - 1)     # any index at all
    the_list[i], the_list[j] = the_list[j], the_list[i]
```

It looks random, and it isn't fair. With 3 items, it makes 3 × 3 × 3 = **27** equally likely sequences of choices. Those 27 have to land on 6 orderings, and 27 can't be divided evenly by 6, so some orderings must come up more often than others. (In practice the most common ordering appears about 25% more often than the least common one.)

## The key insight

Only choose from the items **not yet placed**. Position 0 picks from n items, position 1 from n − 1, and so on. That gives n × (n − 1) × … × 1 = **n!** sequences of choices, exactly one per ordering. Every ordering is equally likely.

## The better way, step by step

1. If the list has 0 or 1 items, there's nothing to do.
2. For each index `i` from 0 to `len − 2`:
   1. `j = get_random(i, len − 1)` (note: `i` itself is allowed; an item may stay put).
   2. Swap `the_list[i]` and `the_list[j]`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** One pass, one random number and one swap per position.
- **Space: O(1).**

## Common mistakes

- **Choosing from the whole list each time.** Biased, as above.
- **Choosing from `i + 1` instead of `i`.** Then no item can ever stay in place, which rules out some orderings entirely (it's called Sattolo's algorithm, and it only makes single cycles).
- **Returning a new list.** The problem says in place.

## Edge cases to test

- Empty list and one item.
- The tests shuffle 24,000 times and check each ordering is within 7% of 1/n!. The biased version misses by much more.
""",
    hints=[
        ("Shuffling 3 items by swapping each position with any random index makes 27 equally likely choice sequences. Why can't that be fair?",
         "There are 6 orderings, and 27 sequences can't split evenly across 6, so some orderings must be more likely."),
        ("How would you fair-ly fill seats from names in a hat?",
         "Each seat draws from the names still in the hat: n choices, then n - 1, and so on."),
        ("In the list, what plays the role of 'still in the hat'?",
         "Everything from the current position to the end."),
        ("So what range should get_random use at position i?",
         "From i (allowed: the item stays) to the last index."),
    ],
    cards=[
        ("Fisher-Yates shuffle in one line?",
         "For each i, swap the_list[i] with a random index from i to the end."),
        ("Why is 'swap each position with any random index' biased?",
         "It makes n^n choice sequences for n! orderings, and n^n isn't divisible by n! for n > 2."),
    ],
    viz=shuffle_viz,
)


# ---------------------------------------------------------------------------
# The Stolen Breakfast Drone
# ---------------------------------------------------------------------------

def drone_viz():
    ids = [5, 3, 9, 3, 5]
    v = Viz("XOR cancels pairs", f"delivery ids {ids}")
    acc = 0
    b = lambda x: format(x, "04b")
    v.frame("Every drone that came back logged its id twice (out and back). One id appears once. XOR everything into `unique_delivery_id`, starting from 0.",
            array("delivery_ids", ids), table("bits", [("unique_delivery_id", b(acc))], cols=["", "binary"]), variables(("unique_delivery_id", acc)),
            at="unique_delivery_id = 0")
    for i, x in enumerate(ids):
        before = acc
        acc ^= x
        v.frame(f"`{before} ^ {x} = {acc}`. In binary, each bit flips wherever `{x}` has a 1.",
                array("delivery_ids", ids, ptr={"i": i}, hl=[i], ok=list(range(i))),
                table("bits", [("before", b(before)), (f"^ {x}", b(x)), ("after", b(acc))], hl=["after"], cols=["", "binary"]),
                variables(("unique_delivery_id", acc)), at="unique_delivery_id ^= delivery_id")
    v.frame(f"Each id that appears twice flipped the same bits twice, which cancels out. Only the unpaired id, **{acc}**, is left. O(n) time, O(1) space.",
            array("delivery_ids", ids, ok=[ids.index(acc)]), variables(("unique_delivery_id", acc)), at="return unique_delivery_id")
    return v.out()


DRONE = problem(
    pid="ic-stolen-breakfast-drone",
    title="The Stolen Breakfast Drone",
    file="stolen_breakfast_drone.py",
    difficulty="Medium",
    issues=[245, 313, 539, 571, 603, 638],
    func="find_unique_delivery_id",
    params="delivery_ids",
    statement="""
Your company delivers breakfast by drone. Each drone has a unique id, and when it takes off **and** when it returns, its id is added to a list. One day, one drone never came back, so its id appears in the list **only once**; every other id appears exactly twice.

Write a function that returns the id that appears once. Aim for O(n) time and **O(1) space**.
""",
    examples=["find_unique_delivery_id([5, 3, 9, 3, 5]) -> 9"],
    tests=[
        (([5, 3, 9, 3, 5],), 9),
        (([42],), 42),
        (([1, 2, 1],), 2),
        (([7, 7, 8],), 8),
        (([0, 4, 4],), 0),
        (([100, 200, 300, 100, 300],), 200),
        (([2 ** 40, 17, 17],), 2 ** 40),
    ],
    solution='''
def find_unique_delivery_id(delivery_ids):
    unique_delivery_id = 0
    for delivery_id in delivery_ids:
        unique_delivery_id ^= delivery_id
    return unique_delivery_id
''',
    approach="XOR every id together; pairs cancel (x ^ x = 0) and the unpaired id remains (x ^ 0 = x).",
    complexity="O(n) time, O(1) space",
    teach=r"""
# The Stolen Breakfast Drone

## The problem in plain words

A list where every number appears twice except one. Find the one.

## Work an example by hand

`[5, 3, 9, 3, 5]`. Pair them up: 5 with 5, 3 with 3. Left over: **9**.

## Start with brute force

The hashing way, counting:

```python
def find_unique_delivery_id(delivery_ids):
    counts = {}
    for d in delivery_ids:
        counts[d] = counts.get(d, 0) + 1
    for d, c in counts.items():
        if c == 1:
            return d
```

## Why that falls short

O(n) time, but **O(n) space** for the dict. The question asks for O(1) space. Sorting first would let you compare neighbors with O(1) extra space, but it's O(n log n) time and changes the list.

## The key insight: XOR

`^` (XOR) compares two numbers bit by bit: a result bit is 1 where the inputs differ and 0 where they match. That gives three facts:

- `x ^ x == 0`: a number cancels itself.
- `x ^ 0 == x`: zero changes nothing.
- XOR doesn't care about order: `5 ^ 3 ^ 9 ^ 3 ^ 5` equals `(5 ^ 5) ^ (3 ^ 3) ^ 9` = `0 ^ 0 ^ 9` = **9**.

So XOR the whole list together. Every pair cancels, wherever it sits in the list. What's left is the unpaired id.

## The better way, step by step

1. `unique_delivery_id = 0`.
2. For each id: `unique_delivery_id ^= delivery_id`.
3. Return `unique_delivery_id`.

## Watch it run

[[watch]]

Watch the binary column: each id flips some bits, and its twin flips them back.

## How fast is it?

- **Time: O(n).**
- **Space: O(1).**

## Common mistakes

- **Starting from 1 instead of 0.** Then the answer is off: 0 is the identity for XOR.
- **Using `+` and `-` tricks** like "sum of all ids minus twice the sum of distinct ids". It works, but building the distinct set costs O(n) space again.
- **Assuming the ids are small or positive.** XOR works for any integers, even huge ones.

## Edge cases to test

- One-element list.
- The unique id is 0.
- Very large ids.
""",
    hints=[
        ("What's the simple O(n) space approach?",
         "Count each id in a dict and return the one with count 1."),
        ("Is there an operation where a number cancels itself out?",
         "XOR: x ^ x == 0."),
        ("Does it matter that the two copies of an id are far apart in the list?",
         "No. XOR is order-independent, so pairs cancel wherever they sit."),
        ("What should the running value start at?",
         "0, because x ^ 0 == x."),
    ],
    cards=[
        ("Find the one unpaired number in O(1) space?",
         "XOR all the numbers together; pairs cancel and the unpaired one remains."),
    ],
    viz=drone_viz,
)


PROBLEMS = [RECT, DIE5, DIE7, SHUFFLE, DRONE]
