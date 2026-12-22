"""Pattern 04: binary search. Two Interview Cake problems."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build"))
from iclib import (problem, Viz, array, variables, text, bars)  # noqa: E402

MODULE = {
    "id": "ic-04",
    "title": "Binary search",
    "folder": "dsa/04-binary-search",
    "lesson": r"""
# Binary search

Binary search finds something by **throwing away half of the remaining possibilities with every question**. Guessing a number from 1 to 100 with "higher or lower" hints takes at most 7 guesses, because 100 → 50 → 25 → 13 → 7 → 4 → 2 → 1. That halving is what O(log n) means: a million items take about 20 steps, a billion about 30.

## What it needs

Binary search doesn't strictly need a sorted list. It needs a **yes/no question you can ask about the middle** whose answer tells you which half can't contain the answer. A sorted list gives you that question for free ("is the middle bigger than my target?"), but this module shows two other kinds of questions:

- **Find Rotation Point** asks "is this word after the first word?" on a list that's sorted except for one break.
- **Find Repeat** binary searches over **values**, not positions. The question is "do more numbers fall in the lower range than could fit without a repeat?"

## The template

```python
lo, hi = 0, len(items) - 1          # the answer is somewhere in [lo, hi]
while lo < hi:
    mid = (lo + hi) // 2
    if answer_is_at_or_left_of(mid):
        hi = mid                    # keep mid: it might be the answer
    else:
        lo = mid + 1                # mid is ruled out
return lo                           # lo == hi: the only possibility left
```

The comment on the first line is the whole trick. Decide what `lo` and `hi` **mean** (an inclusive range that must contain the answer), and make every update keep that true. Most binary search bugs come from mixing `hi = mid` with `hi = mid - 1` without thinking about whether `mid` could still be the answer.

## Why the loop always ends

With `lo < hi`, `mid` is strictly less than `hi`. So `hi = mid` shrinks the range, and `lo = mid + 1` shrinks it too. The range gets smaller every step, so it must reach one item.

## How to spot it

- The input is sorted, or "almost sorted" (rotated).
- You're told to beat O(n), which usually means O(log n).
- The answer is a number in a known range and you can test "is the answer ≤ x?"
- Some condition flips from false to true exactly once as you move along the input.

## The checklist

1. What range must contain the answer, and is it inclusive?
2. What's the question you ask at `mid`?
3. For each answer, can `mid` itself still be the answer? (That decides `mid` versus `mid ± 1`.)
4. Does the loop end, and what's left when it does?
""",
    "cards": [
        ("Why is binary search O(log n)?",
         "Each step halves the range; you can only halve n about log2(n) times before one item is left."),
        ("Binary search: when do you write hi = mid instead of hi = mid - 1?",
         "When mid could still be the answer. Keep the invariant: the answer is always inside [lo, hi]."),
        ("Does binary search always need a sorted list?",
         "No. It needs a yes/no question at mid that rules out one half; sorted data is just the common case."),
    ],
}


def primer_viz():
    items = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    target = 23
    v = Viz("Halving the range", f"Find {target} in a sorted list of {len(items)} items")
    lo, hi, asked = 0, len(items) - 1, 0
    v.frame("The answer is somewhere in `[lo, hi]`, which starts as the whole list.", array("items", items, ptr={"lo": lo, "hi": hi}, rng=(lo, hi)))
    while lo < hi:
        mid = (lo + hi) // 2
        asked += 1
        if items[mid] >= target:
            v.frame(f"`items[{mid}]` is {items[mid]}, which is ≥ {target}. The target can't be to the right of `mid`: keep `[lo, mid]`.",
                    array("items", items, ptr={"lo": lo, "mid": mid, "hi": hi}, rng=(lo, hi), hl=[mid]))
            hi = mid
        else:
            v.frame(f"`items[{mid}]` is {items[mid]}, which is < {target}. Everything up to `mid` is too small: keep `[mid + 1, hi]`.",
                    array("items", items, ptr={"lo": lo, "mid": mid, "hi": hi}, rng=(lo, hi), bad=[mid]))
            lo = mid + 1
    v.frame(f"`lo == hi`: one candidate left, `items[{lo}]` = {items[lo]}. Ten items took {asked} questions; a million would take about 20.", array("items", items, ptr={"lo": lo, "hi": hi}, rng=(lo, hi), ok=[lo]))
    return v.out()


MODULE["primer_viz"] = primer_viz


# ---------------------------------------------------------------------------
# Find Rotation Point
# ---------------------------------------------------------------------------

WORDS = ["ptolemaic", "retrograde", "supplant", "undulate", "xenoepist", "asymptote",
         "babka", "banoffee", "engender", "karpatka", "othellolagkage"]


def rotation_viz():
    out = []
    for w, title in ((WORDS, "Rotated dictionary"), (["m", "n", "o", "p", "a", "b", "c"], "Break in the middle"),
                     (["a", "b", "c", "d"], "Never rotated")):
        v = Viz(title, f"{len(w)} words, sorted, then rotated so the list starts at '{w[0]}'" if w[0] > w[-1] else f"{w}: already sorted")
        first = w[0]
        lo, hi = 0, len(w) - 1
        v.frame(f"Before the break, every word comes **after** `{first}` alphabetically; after the break, every word comes **before** it. We're looking for the first word of the second group.",
                array("words", w, ptr={"floor": lo, "ceiling": hi}, rng=(lo, hi)), variables(("first_word", first)), at="first_word = words[0]")
        if w[0] <= w[-1]:
            v.frame(f"`{w[0]}` ≤ `{w[-1]}`: the first word isn't after the last, so there's no break at all. Return 0 right away.",
                    array("words", w, ptr={"floor": lo, "ceiling": hi}, ok=[0]), at="return 0")
            v.frame("Without this check, every comparison would say 'go right' and we'd wrongly return the last index.",
                    array("words", w, bad=[len(w) - 1], ok=[0]), text("Always ask: what if the input wasn't rotated?", "hl"))
            out.append(v.out())
            continue
        while lo < hi:
            mid = (lo + hi) // 2
            if w[mid] >= first:
                v.frame(f"`{w[mid]}` ≥ `{first}`, so `mid` is still before the break. The rotation point is to the right: `floor = mid + 1`.",
                        array("words", w, ptr={"floor": lo, "mid": mid, "ceiling": hi}, rng=(lo, hi), bad=[mid]),
                        variables(("first_word", first), ("words[mid]", w[mid])), at="floor_index = guess_index + 1")
                lo = mid + 1
            else:
                v.frame(f"`{w[mid]}` < `{first}`, so `mid` is past the break. It might be the rotation point itself, so keep it: `ceiling = mid`.",
                        array("words", w, ptr={"floor": lo, "mid": mid, "ceiling": hi}, rng=(lo, hi), hl=[mid]),
                        variables(("first_word", first), ("words[mid]", w[mid])), at="ceiling_index = guess_index")
                hi = mid
        v.frame(f"`floor == ceiling` at index {lo}: `{w[lo]}` is the alphabetically first word.",
                array("words", w, ptr={"floor": lo, "ceiling": hi}, ok=[lo]), at="return floor_index")
        out.append(v.out())
    return out


ROTATION = problem(
    pid="ic-find-rotation-point",
    title="Find Rotation Point",
    file="find_rotation_point.py",
    difficulty="Medium",
    issues=[238, 436, 532, 564, 596, 631],
    func="find_rotation_point",
    params="words",
    statement="""
You were building a list of words in alphabetical order, but you started somewhere in the middle of the alphabet, reached the end, and wrapped around to the start. The list is **sorted, then rotated**.

Write a function that returns the **index of the rotation point**: the position of the alphabetically first word. If the list was never rotated, that's index 0.

The list has no duplicates and can be very long, so beat O(n).
""",
    examples=[
        'find_rotation_point(["ptolemaic", "retrograde", "supplant", "undulate", "xenoepist",',
        '                     "asymptote", "babka", "banoffee", "engender", "karpatka", "othellolagkage"]) -> 5',
        'find_rotation_point(["cat", "dog", "apple", "bat"]) -> 2',
    ],
    tests=[
        ((WORDS,), 5),
        ((["cat", "dog", "apple", "bat"],), 2),
        ((["b", "a"],), 1),
        ((["a", "b", "c", "d"],), 0),
        ((["only"],), 0),
        ((["k", "l", "m", "n", "o", "a"],), 5),
        ((["z", "a", "b", "c", "d", "e"],), 1),
        ((["m", "n", "o", "p", "a", "b", "c"],), 4),
    ],
    solution='''
def find_rotation_point(words):
    first_word = words[0]
    floor_index = 0
    ceiling_index = len(words) - 1
    if words[floor_index] <= words[ceiling_index]:
        return 0  # never rotated: the list is fully sorted
    while floor_index < ceiling_index:
        guess_index = (floor_index + ceiling_index) // 2
        if words[guess_index] >= first_word:
            floor_index = guess_index + 1
        else:
            ceiling_index = guess_index
    return floor_index
''',
    approach="binary search comparing the middle word with the first word: at or after it means the break is to the right, before it means the break is at or left of the middle.",
    complexity="O(log n) time, O(1) space",
    teach=r"""
# Find Rotation Point

## The problem in plain words

Take a sorted list and cut it somewhere, then move the front part to the back:

```
sorted:  asymptote babka banoffee engender karpatka othellolagkage ptolemaic retrograde supplant undulate xenoepist
rotated: ptolemaic retrograde supplant undulate xenoepist | asymptote babka banoffee engender karpatka othellolagkage
```

Find the index of the cut: where `asymptote`, the alphabetically first word, ended up. Here, 5.

## Work an example by hand

The rotated list is **two sorted runs**. Every word in the first run is ≥ the first word of the list (`ptolemaic`). Every word in the second run is < it, because the second run is the start of the alphabet. So for any position you can tell which run it's in by comparing it to `words[0]`:

| index | word | ≥ "ptolemaic"? |
|---|---|---|
| 0–4 | ptolemaic … xenoepist | yes |
| 5–10 | asymptote … othellolagkage | no |

"Yes yes yes yes yes no no no no no no." The answer is where yes flips to no.

## Start with brute force

```python
def find_rotation_point(words):
    for i in range(1, len(words)):
        if words[i] < words[i - 1]:
            return i
    return 0
```

## Why that's slow

It reads up to every word: **O(n)**. On a dictionary of a million words, that's a million comparisons, and the problem asks you to beat it.

## The key insight

A sequence of "yes" followed by "no" is exactly what binary search eats. Check the middle:

- `words[mid] >= words[0]`: `mid` is in the first run, so the flip is to the **right** of `mid`. `floor = mid + 1`.
- `words[mid] < words[0]`: `mid` is in the second run. The flip is at `mid` **or to its left**, and `mid` might be the answer itself. `ceiling = mid`.

When `floor == ceiling`, that index is the first "no": the rotation point.

## The unrotated case

If the list was never rotated, every word is ≥ `words[0]`, every check says "go right", and the search walks off to the last index, which is wrong (the answer is 0). Catch it up front: if `words[0] <= words[-1]`, the list is fully sorted. Return 0.

## The better way, step by step

1. `first_word = words[0]`, `floor = 0`, `ceiling = len(words) - 1`.
2. If `words[floor] <= words[ceiling]`, return 0.
3. While `floor < ceiling`:
   1. `guess = (floor + ceiling) // 2`.
   2. If `words[guess] >= first_word`: `floor = guess + 1`.
   3. Else: `ceiling = guess`.
4. Return `floor`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(log n).** The range halves each step. Comparing two words is technically O(length of the words), which we treat as constant.
- **Space: O(1).**

## Common mistakes

- **`ceiling = guess - 1`.** That throws away `guess`, which might be the rotation point.
- **Comparing against the neighbor instead of the first word.** It works only when you happen to land right on the break.
- **Forgetting the unrotated list.**

## Edge cases to test

- One word, two words.
- Rotation point at index 1 and at the last index.
- No rotation at all.
""",
    hints=[
        ("Compare each word to the first word of the list. What pattern do the answers make?",
         "Every word before the break is >= words[0]; every word after it is smaller. A run of yes, then a run of no."),
        ("You're looking for the spot where yes turns into no. What's the fast way to find a flip in an ordered yes/no sequence?",
         "Binary search: check the middle and keep the half that must contain the flip."),
        ("words[mid] < words[0]. Is mid ruled out?",
         "No. mid is past the break and might be the first word after it, so set ceiling = mid (not mid - 1)."),
        ("What happens if the list was never rotated?",
         "Every check says 'go right' and you'd return the last index. Check words[0] <= words[-1] first and return 0."),
    ],
    cards=[
        ("Find Rotation Point: what does each middle word get compared to?",
         "The first word. >= it means you're before the break (go right); < it means at or after the break (keep mid, go left)."),
        ("Find Rotation Point: the special case?",
         "An unrotated list: words[0] <= words[-1] means the answer is 0."),
    ],
    viz=rotation_viz,
)


# ---------------------------------------------------------------------------
# Find Repeat, Space Edition
# ---------------------------------------------------------------------------

def repeat_viz():
    nums = [3, 1, 5, 4, 2, 5]
    n = len(nums) - 1
    v = Viz("Binary search on the range of values", f"{nums}: {len(nums)} numbers, each between 1 and {n}")
    lo, hi = 1, n
    v.frame(f"We binary search **values**, not positions. The repeat is a number in `[{lo}, {hi}]`. Six numbers can't fit into five distinct values, so some value repeats.",
            array("numbers", nums), variables(("floor", lo), ("ceiling", hi)), at="floor = 1")
    while lo < hi:
        mid = (lo + hi) // 2
        lo1, hi1, lo2, hi2 = lo, mid, mid + 1, hi
        inside = [i for i, x in enumerate(nums) if lo1 <= x <= hi1]
        distinct = hi1 - lo1 + 1
        counts = [sum(1 for x in nums if x == val) for val in range(1, n + 1)]
        v.frame(f"Split the range into `[{lo1}, {hi1}]` and `[{lo2}, {hi2}]`. Count how many numbers land in the lower half: {len(inside)}.",
                array("numbers", nums, hl=inside), variables(("floor", lo), ("ceiling", hi), ("lower range", f"{lo1}..{hi1}"), ("items in it", len(inside))),
                bars("how many of each value", counts, labels=list(range(1, n + 1)), hl=[x - 1 for x in range(lo1, hi1 + 1)]),
                at="for item in the_list:")
        if len(inside) > distinct:
            v.frame(f"{len(inside)} numbers but only {distinct} possible values in `[{lo1}, {hi1}]`: by the pigeonhole principle, a repeat is in there. Keep the lower half.",
                    array("numbers", nums, ok=inside), variables(("floor", lo1), ("ceiling", hi1)), at="floor, ceiling = lower_range_floor, lower_range_ceiling")
            lo, hi = lo1, hi1
        else:
            v.frame(f"{len(inside)} numbers fit into {distinct} values without needing a repeat, so the repeat must be in `[{lo2}, {hi2}]`. Keep the upper half.",
                    array("numbers", nums, dim=inside), variables(("floor", lo2), ("ceiling", hi2)), at="floor, ceiling = upper_range_floor, upper_range_ceiling")
            lo, hi = lo2, hi2
    v.frame(f"The range is a single value: `{lo}` repeats. We never modified the list and used O(1) extra space.",
            array("numbers", nums, ok=[i for i, x in enumerate(nums) if x == lo]), variables(("answer", lo)), at="return floor")
    return v.out()


REPEAT = problem(
    pid="ic-find-repeat-space",
    title="Find Repeat, Space Edition",
    file="find_repeat_space.py",
    difficulty="Medium",
    issues=[234, 302, 432, 528, 560, 592, 627],
    func="find_repeat",
    params="the_list",
    statement="""
You have a list of **n + 1** integers, and every integer is in the range **1 to n** (inclusive). So at least one integer appears more than once.

Write a function that returns **one** number that appears more than once. Optimize for **space**: use O(1) extra memory, and don't modify the input list. You may trade some time for that.
""",
    examples=[
        "find_repeat([1, 2, 3, 2]) -> 2",
        "find_repeat([3, 1, 5, 4, 2, 5]) -> 5",
    ],
    tests=[
        (([1, 2, 3, 2],), 2),
        (([3, 1, 5, 4, 2, 5],), 5),
        (([1, 1],), 1),
        (([2, 1, 2],), 2),
        (([4, 1, 4, 8, 3, 2, 7, 6, 5],), 4),
        (([1, 3, 4, 2, 2],), 2),
        (([7, 7, 7, 7, 7, 7, 7, 7],), 7),
    ],
    call="""
before = list(args[0])
got = find_repeat(args[0])
if args[0] != before:
    return "modified the list!"
return got
""",
    solution='''
def find_repeat(the_list):
    floor = 1
    ceiling = len(the_list) - 1
    while floor < ceiling:
        midpoint = floor + (ceiling - floor) // 2
        lower_range_floor, lower_range_ceiling = floor, midpoint
        upper_range_floor, upper_range_ceiling = midpoint + 1, ceiling
        items_in_lower_range = 0
        for item in the_list:
            if lower_range_floor <= item <= lower_range_ceiling:
                items_in_lower_range += 1
        distinct_possible_in_lower_range = lower_range_ceiling - lower_range_floor + 1
        if items_in_lower_range > distinct_possible_in_lower_range:
            floor, ceiling = lower_range_floor, lower_range_ceiling
        else:
            floor, ceiling = upper_range_floor, upper_range_ceiling
    return floor
''',
    approach="binary search over the range of values: count items in the lower half of the range; more items than possible distinct values there means a repeat is there (pigeonhole).",
    complexity="O(n log n) time, O(1) space",
    teach=r"""
# Find Repeat, Space Edition

## The problem in plain words

`n + 1` numbers, each between 1 and n. There are only n different values available and n + 1 slots, so **at least one value must repeat**. Find one. The catch is memory: you may only use a few variables, and you can't rearrange or mark the list.

## Work an example by hand

`[3, 1, 5, 4, 2, 5]`: six numbers, values 1 to 5. Eyeballing it, 5 repeats. The question is how to find it without a set.

## Start with brute force

The O(n)-space way is the hashing pattern:

```python
def find_repeat(the_list):
    seen = set()
    for x in the_list:
        if x in seen:
            return x
        seen.add(x)
```

The O(1)-space brute force compares every pair:

```python
for i in range(len(the_list)):
    for j in range(i + 1, len(the_list)):
        if the_list[i] == the_list[j]:
            return the_list[i]
```

Sorting first would also work, but sorting modifies the list (or copies it, which costs O(n) space).

## Why those fall short

The set breaks the space rule. The nested loops are **O(n²)** time. You want something in between.

## The key insight: the pigeonhole principle

If you put more pigeons than holes, some hole has two pigeons. Apply that to a **range of values**:

- Split the possible values `1..n` into a lower half and an upper half, like `1..2` and `3..5`.
- Count how many numbers in the list fall into the lower half. That's one O(n) pass.
- The lower half has room for `2` distinct values. If **more than 2** numbers land there, some value in `1..2` must repeat. Otherwise the extra number must be in the upper half.

Either way, half the remaining values are ruled out. That's binary search, done on **values** instead of positions.

## The better way, step by step

1. `floor = 1`, `ceiling = n` (which is `len(the_list) - 1`).
2. While `floor < ceiling`:
   1. `midpoint = floor + (ceiling - floor) // 2`. Lower range: `floor..midpoint`. Upper range: `midpoint + 1..ceiling`.
   2. Count the items whose value is inside the lower range.
   3. The lower range can hold `midpoint - floor + 1` distinct values. If the count is bigger, keep the lower range; otherwise keep the upper range.
3. When `floor == ceiling`, that value is a repeat. Return it.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n log n).** About log n rounds, each a full O(n) pass to count.
- **Space: O(1).** A handful of integers.

There's a faster O(n) time, O(1) space solution that treats the list as a linked list and looks for a cycle. That's the BEAST MODE version in the linked lists module.

## Common mistakes

- **Binary searching positions.** The list isn't sorted, so positions mean nothing. The search space is the **values 1..n**.
- **Using `>=` instead of `>`.** If the lower range has exactly as many numbers as values, it might have no repeat at all.
- **Sorting the list.** It works, but it modifies the input.

## Edge cases to test

- The smallest case: `[1, 1]`.
- The repeat at the very top of the range.
- One value repeated many times.
""",
    hints=[
        ("n + 1 numbers, only n possible values. Why must something repeat?",
         "Pigeonhole: more items than distinct values means two items share a value."),
        ("Pick the values 1..m. If more than m numbers in the list fall in that range, what do you know?",
         "A repeat exists inside 1..m, for the same pigeonhole reason."),
        ("How could you use that to rule out half of the possible values at a time?",
         "Binary search over values: count items in the lower half of the current range and keep whichever half must hold a repeat."),
        ("What's your counting test exactly, and when do you stop?",
         "Keep the lower half when its count > its number of distinct values; stop when floor == ceiling and return it."),
    ],
    cards=[
        ("Find Repeat (space): what do you binary search over?",
         "The range of values 1..n, counting how many items fall in each half."),
        ("Find Repeat (space): complexity of the binary search version?",
         "O(n log n) time, O(1) space. The linked-list cycle version gets O(n) time."),
    ],
    viz=repeat_viz,
)


PROBLEMS = [ROTATION, REPEAT]
