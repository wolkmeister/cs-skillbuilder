"""Pattern 02: two pointers. Three Interview Cake problems."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build"))
from iclib import (problem, Viz, array, variables, text)  # noqa: E402

MODULE = {
    "id": "ic-02",
    "title": "Two pointers",
    "folder": "dsa/02-two-pointers",
    "lesson": r"""
# Two pointers

A pointer here just means **an index you move by hand**. The two-pointer pattern keeps two of them and moves each one according to a simple rule, so a problem that looks like it needs nested loops gets solved in a single pass.

## The three shapes you'll see

**1. Two inputs, one pointer each (merging).** Two sorted lists, `i` walks the first and `j` walks the second. At every step you compare `a[i]` with `b[j]`, take the smaller, and advance only that pointer. Each element is touched once, so it's O(n + m). Merge Sorted Arrays and Cafe Order Checker both have this shape.

**2. One input, pointers at both ends (squeezing).** `lo` starts at 0 and `hi` at the last index. Swap or compare `items[lo]` and `items[hi]`, then move them toward each other until they meet. Reversing anything in place is this shape, and so is the sorted two-sum trick.

**3. One input, a slow and a fast pointer.** One pointer reads, the other writes or trails behind. You'll see the slow/fast version again in linked lists (cycle detection) and in sliding windows.

## Why it works

Each pointer only ever moves **forward** (or only inward), and it can move at most n times. Two pointers that each move at most n times give at most 2n steps total: **O(n)**. The art is in the rule that decides *which* pointer moves, and convincing yourself that the rule never skips over the answer.

## The template for merging

```python
i = j = 0
while i < len(a) and j < len(b):
    if a[i] <= b[j]:
        take(a[i]); i += 1
    else:
        take(b[j]); j += 1
# one list ran out; take everything left in the other
take_all(a[i:]); take_all(b[j:])
```

## The template for squeezing

```python
lo, hi = 0, len(items) - 1
while lo < hi:
    items[lo], items[hi] = items[hi], items[lo]
    lo += 1
    hi -= 1
```

## How to spot it

- The input is **sorted**, or there are two sorted inputs.
- You need to do something **in place** with O(1) extra space.
- The brute force compares every pair, but the pairs have an order you can exploit.
- The words "merge", "interleave", "reverse", "palindrome" or "partition".

## The checklist before you code

1. Where does each pointer start, and what does it point at?
2. What single comparison decides which pointer moves?
3. When does the loop stop? (`<` or `<=`, and what if one input runs out first?)
4. What's left over when the loop ends, and who handles it?
""",
    "cards": [
        ("Why is a two-pointer pass O(n) even though there are two indexes?",
         "Each pointer only moves one way and at most n times, so together they take at most 2n steps."),
        ("Merging two sorted lists: what decides which pointer moves?",
         "Compare the two current items and advance the pointer whose item you just took (the smaller one)."),
        ("What happens after a merge loop ends?",
         "One list ran out; append everything left in the other one."),
    ],
}


def primer_viz():
    v = Viz("Squeezing from both ends", "Reverse ['c', 'a', 'k', 'e'] in place")
    items = list("cake")
    lo, hi = 0, len(items) - 1
    v.frame("`lo` starts at the first index and `hi` at the last.", array("items", items, ptr={"lo": lo, "hi": hi}, hl=[lo, hi]))
    while lo < hi:
        items[lo], items[hi] = items[hi], items[lo]
        v.frame(f"Swap positions {lo} and {hi}.", array("items", items, ptr={"lo": lo, "hi": hi}, ok=[lo, hi]))
        lo += 1
        hi -= 1
        v.frame("Move both pointers inward." if lo < hi else "The pointers met (or crossed), so every pair has been swapped once.",
                array("items", items, ptr={"lo": lo, "hi": hi}, hl=[lo, hi] if lo < hi else None, ok=None if lo < hi else list(range(4))))
    return v.out()


MODULE["primer_viz"] = primer_viz


# ---------------------------------------------------------------------------
# Merge Sorted Arrays
# ---------------------------------------------------------------------------

def merge_viz():
    a, b = [3, 4, 6, 10, 11, 15], [1, 5, 8, 12, 14, 19]
    v = Viz("Merging two sorted lists", f"my_list = {a}, alices_list = {b}")
    merged, i, j = [], 0, 0
    v.frame("One pointer per list, both at the front. The merged list starts empty.",
            array("my_list", a, ptr={"i": i}), array("alices_list", b, ptr={"j": j}), array("merged", merged),
            at="merged = []")
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            merged.append(a[i])
            v.frame(f"`{a[i]}` ≤ `{b[j]}`, so `{a[i]}` is the smallest item left anywhere. Take it and move `i`.",
                    array("my_list", a, ptr={"i": i}, ok=[i], dim=list(range(i))), array("alices_list", b, ptr={"j": j}, hl=[j], dim=list(range(j))),
                    array("merged", merged, ok=[len(merged) - 1]), at="merged.append(my_list[i])")
            i += 1
        else:
            merged.append(b[j])
            v.frame(f"`{b[j]}` < `{a[i]}`, so take `{b[j]}` and move `j`.",
                    array("my_list", a, ptr={"i": i}, hl=[i], dim=list(range(i))), array("alices_list", b, ptr={"j": j}, ok=[j], dim=list(range(j))),
                    array("merged", merged, ok=[len(merged) - 1]), at="merged.append(alices_list[j])")
            j += 1
    rest_a, rest_b = a[i:], b[j:]
    merged += rest_a + rest_b
    v.frame(f"`my_list` ran out. Everything left in `alices_list` ({rest_b}) is already sorted and bigger than all we took, so append it as is.",
            array("my_list", a, ptr={"i": i}, dim=list(range(len(a)))), array("alices_list", b, ptr={"j": j}, sel=list(range(j, len(b)))),
            array("merged", merged, ok=list(range(len(merged) - len(rest_a) - len(rest_b), len(merged)))), at="merged.extend(alices_list[j:])")
    v.frame("Every item was looked at once: O(n + m) time.", array("merged", merged, ok=list(range(len(merged)))),
            text("Calling sorted(a + b) would be O((n+m) log(n+m)); the merge uses the fact that both inputs are already sorted.", "ok"),
            at="return merged")
    return v.out()


MERGE = problem(
    pid="ic-merge-sorted-arrays",
    title="Merge Sorted Arrays",
    file="merge_sorted_arrays.py",
    difficulty="Easy",
    issues=[216, 318, 352, 544, 576, 609],
    func="merge_lists",
    params="my_list, alices_list",
    statement="""
You and Alice each keep a list of cookie order numbers, already sorted in ascending order. Write a function that merges both lists into **one sorted list**.

Don't just call `sorted(my_list + alices_list)`: use the fact that both inputs are already sorted. Duplicates are kept.
""",
    examples=[
        "merge_lists([3, 4, 6, 10, 11, 15], [1, 5, 8, 12, 14, 19])",
        "  -> [1, 3, 4, 5, 6, 8, 10, 11, 12, 14, 15, 19]",
    ],
    tests=[
        (([3, 4, 6, 10, 11, 15], [1, 5, 8, 12, 14, 19]), [1, 3, 4, 5, 6, 8, 10, 11, 12, 14, 15, 19]),
        (([], [1, 2]), [1, 2]),
        (([1, 2], []), [1, 2]),
        (([], []), []),
        (([2, 2], [2]), [2, 2, 2]),
        (([1, 3, 5], [2, 4, 6, 8, 10]), [1, 2, 3, 4, 5, 6, 8, 10]),
        (([10, 20], [1, 2, 3]), [1, 2, 3, 10, 20]),
        (([-5, 0, 7], [-6, -5, 8]), [-6, -5, -5, 0, 7, 8]),
    ],
    solution='''
def merge_lists(my_list, alices_list):
    merged = []
    i = j = 0
    while i < len(my_list) and j < len(alices_list):
        if my_list[i] <= alices_list[j]:
            merged.append(my_list[i])
            i += 1
        else:
            merged.append(alices_list[j])
            j += 1
    merged.extend(my_list[i:])
    merged.extend(alices_list[j:])
    return merged
''',
    approach="walk both lists with one pointer each, always taking the smaller current item; append whatever is left when one list runs out.",
    complexity="O(n + m) time, O(n + m) space for the output",
    teach=r"""
# Merge Sorted Arrays

## The problem in plain words

Two lists, each already sorted from smallest to largest. Produce one list with everything from both, also sorted.

## Work an example by hand

`[3, 4, 6]` and `[1, 5, 8]`. Imagine two stacks of numbered cards, smallest on top.

- Tops are 3 and 1. Take 1. → `[1]`
- Tops are 3 and 5. Take 3. → `[1, 3]`
- Tops are 4 and 5. Take 4. → `[1, 3, 4]`
- Tops are 6 and 5. Take 5. → `[1, 3, 4, 5]`
- Tops are 6 and 8. Take 6. → `[1, 3, 4, 5, 6]`
- The first stack is empty. Put the rest of the second stack on the end. → `[1, 3, 4, 5, 6, 8]`

That's exactly the algorithm. You only ever compare the two **tops**.

## Start with brute force

```python
def merge_lists(my_list, alices_list):
    return sorted(my_list + alices_list)
```

## Why that's slower than it needs to be

Sorting n + m items costs **O((n + m) log(n + m))**. That's not terrible, but it throws away information: both lists are *already* sorted. A general sort doesn't know that.

## The key insight

The smallest item that hasn't been placed yet is always at the **front** of one of the two lists. There's no need to look anywhere else. So keep one pointer per list, compare the two items they point at, take the smaller, and move that pointer forward.

## The better way, step by step

1. `merged = []`, `i = 0` (into `my_list`), `j = 0` (into `alices_list`).
2. While **both** pointers are still inside their lists:
   - If `my_list[i] <= alices_list[j]`, append `my_list[i]` and move `i`.
   - Otherwise append `alices_list[j]` and move `j`.
3. One list is now used up. Append whatever is left of the other one (`my_list[i:]` and `alices_list[j:]`; one of them is empty, which is fine).
4. Return `merged`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n + m).** Every comparison places one item, so there are at most n + m steps.
- **Space: O(n + m)** for the output list, which you need anyway.

This merge step is the heart of **merge sort**: split a list in half, sort each half, then merge them with exactly this code.

## Common mistakes

- **Forgetting the leftovers.** When the loop ends, one list still has items. Without the two `extend` lines, the biggest numbers vanish.
- **Using `or` in the loop condition.** `while i < len(a) or j < len(b)` lets one pointer run off the end and crash with an `IndexError`.
- **Popping from the front with `list.pop(0)`.** Each `pop(0)` shifts the whole list, which is O(n), making the merge O(n²). Indexes avoid that.

## Edge cases to test

- One or both lists empty.
- All items in one list smaller than all items in the other.
- Duplicates within and across lists.
""",
    hints=[
        ("If you had two stacks of sorted cards face up, which cards would you ever need to look at?",
         "Only the two cards on top. The smallest card left is always one of them."),
        ("How do you track 'the top of each stack' without removing items from the lists?",
         "Keep an index into each list: i for the first, j for the second."),
        ("You compared my_list[i] and alices_list[j]. What happens next?",
         "Append the smaller one to the result and advance only that list's index."),
        ("The loop stops when one list runs out. What's left to do?",
         "Append the rest of the other list. It's already sorted and every item is at least as big as what you've placed."),
    ],
    cards=[
        ("Merge Sorted Arrays: time complexity, and why not just sort?",
         "O(n + m). sorted(a + b) is O((n+m) log(n+m)) and ignores that both inputs are already sorted."),
        ("Why is list.pop(0) a trap in a merge?",
         "It shifts every remaining item, so it's O(n) per pop and the merge becomes O(n²)."),
    ],
    viz=merge_viz,
)


# ---------------------------------------------------------------------------
# Reverse Words
# ---------------------------------------------------------------------------

def reverse_words_viz():
    msg = list("cake pound steal")
    v = Viz("Reverse all, then each word", '"cake pound steal" stored as a list of characters')

    def view(cap, hl=None, ok=None, ptr=None, rng=None, at=None):
        v.frame(cap, array("message", msg, ptr=ptr, hl=hl, ok=ok, rng=rng), at=at)

    view("Goal: `steal pound cake`, done in place. Step one: reverse the **whole** list of characters.", at="reverse_characters(message, 0, len(message) - 1)")
    lo, hi = 0, len(msg) - 1
    swaps = 0
    while lo < hi:
        msg[lo], msg[hi] = msg[hi], msg[lo]
        swaps += 1
        if swaps <= 2 or lo + 1 >= hi - 1:
            view(f"Swap positions {lo} and {hi}, then move both pointers inward.", ok=[lo, hi], ptr={"left": lo, "right": hi},
                 at="message[left_index], message[right_index] = message[right_index], message[left_index]")
        lo += 1
        hi -= 1
    view("Now the words are in the right order, but each word is backwards: `laets dnuop ekac`.", hl=list(range(len(msg))))
    start = 0
    for i in range(len(msg) + 1):
        if i == len(msg) or msg[i] == " ":
            view(f"{'A space' if i < len(msg) else 'The end of the list'} at index {i} closes a word that runs from {start} to {i - 1}. Reverse just that stretch.",
                 ptr={"word start": start, "i": i}, rng=(start, i - 1), hl=list(range(start, i)),
                 at="if i == len(message) or message[i] == \" \":")
            a, b = start, i - 1
            while a < b:
                msg[a], msg[b] = msg[b], msg[a]
                a += 1
                b -= 1
            view(f"Reversed: `{''.join(msg[start:i])}`. The next word starts after the space.", ok=list(range(start, i)),
                 ptr={"word start": start}, at="reverse_characters(message, current_word_start_index, i - 1)")
            start = i + 1
    view("Every character was moved at most twice: once in the big reverse and once in its word's reverse. O(n) time, O(1) extra space.",
         ok=list(range(len(msg))))
    return v.out()


REVERSE_WORDS = problem(
    pid="ic-reverse-words",
    title="Reverse Words",
    file="reverse_words.py",
    difficulty="Medium",
    issues=[220, 322, 420, 516, 548, 580, 613],
    func="reverse_words",
    params="message",
    statement="""
Your team scrambles its messages by reversing the order of the words. Write a function that **reverses the order of the words in a message, in place**.

The message comes as a **list of characters** (Python strings can't be changed in place, so the list stands in for a mutable string). Words are separated by single spaces. The function returns nothing; it rearranges the list it's given.
""",
    examples=[
        'message = list("cake pound steal")',
        'reverse_words(message)',
        '"".join(message) -> "steal pound cake"',
    ],
    tests=[
        (("cake pound steal",), "steal pound cake"),
        (("one",), "one"),
        (("a bb ccc",), "ccc bb a"),
        (("",), ""),
        (("find you will pain only go you recordings security the into if",),
         "if into the security recordings you go only pain will you find"),
        (("ab cd",), "cd ab"),
        (("x y z w",), "w z y x"),
    ],
    call="""
message = list(args[0])
reverse_words(message)
return "".join(message)
""",
    show="""
return f"list({args[0]!r})" """,
    solution='''
def reverse_characters(message, left_index, right_index):
    while left_index < right_index:
        message[left_index], message[right_index] = message[right_index], message[left_index]
        left_index += 1
        right_index -= 1


def reverse_words(message):
    # Step 1: reverse the whole message; the words land in the right order, each one backwards
    reverse_characters(message, 0, len(message) - 1)
    # Step 2: reverse each word back to normal
    current_word_start_index = 0
    for i in range(len(message) + 1):
        if i == len(message) or message[i] == " ":
            reverse_characters(message, current_word_start_index, i - 1)
            current_word_start_index = i + 1
''',
    approach="reverse the whole list of characters, then walk it and reverse each word back, using a two-pointer swap helper.",
    complexity="O(n) time, O(1) extra space",
    teach=r"""
# Reverse Words

## The problem in plain words

`"cake pound steal"` must become `"steal pound cake"`. The **words** swap places, but each word still reads forwards. And it has to happen **in place**: you rearrange the characters inside the list you were handed, with no second list.

## Work an example by hand

Try the obvious thing first and watch what happens. Reverse every character:

```
c a k e _ p o u n d _ s t e a l
l a e t s _ d n u o p _ e k a c
```

Look at that result: `laets dnuop ekac`. The **words are now in the right order** (steal, pound, cake), they're just each spelled backwards. Fix each word by reversing it on its own, and you're done:

```
laets → steal    dnuop → pound    ekac → cake
```

## Start with brute force

Without the in-place rule you'd write:

```python
def reverse_words(message):
    words = "".join(message).split(" ")
    message[:] = list(" ".join(reversed(words)))
```

## Why that breaks the rules

It builds a new string, a list of words, and another new string: O(n) extra memory. The problem asks for in place, which in interviews means **O(1) extra space**. (This mirrors working in a language like C, where you'd be handed a character buffer to rearrange.)

## The key insight

**Reversing twice cancels out.** Reverse the whole message and every character goes to its mirror position, so the word order flips. Each word is also flipped, so reverse each word again and the letters come back to normal. Both steps are just "reverse a stretch of the list in place", which is the two-pointer squeeze from the primer.

## The better way, step by step

1. Write a helper `reverse_characters(message, left, right)` that swaps `message[left]` and `message[right]` and moves both inward until they meet.
2. Call it on the whole list: `reverse_characters(message, 0, len(message) - 1)`.
3. Walk the list with index `i` from 0 to `len(message)` **inclusive**, remembering where the current word started.
   - When `i` hits a space **or the end of the list**, the current word runs from its start to `i - 1`. Reverse that stretch.
   - The next word starts at `i + 1`.

Letting `i` go one past the last index is a neat trick: it treats the end of the list like one more space, so the last word gets reversed without any special case after the loop.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** The full reverse touches each character once. The word reverses together touch each character once more.
- **Space: O(1)** extra. Only a few index variables.

## Common mistakes

- **Forgetting the last word.** If you only reverse a word when you see a space, the last word never gets fixed. Treat the end of the list as a space.
- **Off-by-one in the helper.** The loop is `while left < right`. With `<=`, the middle character swaps with itself (harmless), but swapping the wrong bounds (like `right = len(message)`) crashes.
- **Trying to modify a string.** `s[0] = "x"` fails on a Python string. That's why the input is a list.

## Edge cases to test

- One word: reversing twice gives it back unchanged.
- The empty list.
- Single-letter words: `"x y z w"`.
""",
    hints=[
        ("Reverse every character of 'cake pound steal'. What do you notice about the result?",
         "You get 'laets dnuop ekac': the words are already in the right order, each one is just backwards."),
        ("How do you reverse a stretch of a list in place?",
         "Two pointers: swap message[left] and message[right], move them toward each other, stop when they meet."),
        ("After the full reverse, how do you find each word's start and end?",
         "Walk the list. A word ends right before a space. Keep the index where the current word started."),
        ("The last word has no space after it. How do you avoid a special case?",
         "Let the loop index run to len(message) and treat i == len(message) like a space."),
    ],
    cards=[
        ("Reverse Words in place: the two-step trick?",
         "Reverse the whole character list, then reverse each word back. Words end up in reverse order, letters forward."),
        ("Reverse Words: how do you handle the last word cleanly?",
         "Loop i up to len(message) inclusive and treat the end of the list as a space."),
    ],
    viz=reverse_words_viz,
)


# ---------------------------------------------------------------------------
# Cafe Order Checker
# ---------------------------------------------------------------------------

def cafe_viz():
    out = []
    cases = [([1, 3, 5], [2, 4, 6], [1, 2, 4, 6, 5, 3], "Out of order"),
             ([17, 8, 24], [12, 19, 2], [17, 8, 12, 19, 24, 2], "First come, first served")]
    for take, dine, served, title in cases:
        v = Viz(title, f"take_out {take}, dine_in {dine}, served {served}")
        t = d = 0
        v.frame("One pointer for each register's list and one walking the served orders. Each served order must be the **next** unserved order from one of the registers.",
                array("take_out_orders", take, ptr={"t": t}), array("dine_in_orders", dine, ptr={"d": d}),
                array("served_orders", served), at="take_out_index = 0")
        ok = True
        for k, order in enumerate(served):
            if t < len(take) and order == take[t]:
                v.frame(f"Served `{order}` matches the next take-out order. Move the take-out pointer.",
                        array("take_out_orders", take, ptr={"t": t}, ok=[t], dim=list(range(t))), array("dine_in_orders", dine, ptr={"d": d}, dim=list(range(d))),
                        array("served_orders", served, ptr={"k": k}, ok=[k], dim=list(range(k))), at="take_out_index += 1")
                t += 1
            elif d < len(dine) and order == dine[d]:
                v.frame(f"Served `{order}` matches the next dine-in order. Move the dine-in pointer.",
                        array("take_out_orders", take, ptr={"t": t}, dim=list(range(t))), array("dine_in_orders", dine, ptr={"d": d}, ok=[d], dim=list(range(d))),
                        array("served_orders", served, ptr={"k": k}, ok=[k], dim=list(range(k))), at="dine_in_index += 1")
                d += 1
            else:
                nt = take[t] if t < len(take) else "nothing"
                nd = dine[d] if d < len(dine) else "nothing"
                v.frame(f"Served `{order}`, but the next orders waiting are `{nt}` (take-out) and `{nd}` (dine-in). Someone was served out of turn: return `False`.",
                        array("take_out_orders", take, ptr={"t": t}, bad=[t] if t < len(take) else None, dim=list(range(t))),
                        array("dine_in_orders", dine, ptr={"d": d}, bad=[d] if d < len(dine) else None, dim=list(range(d))),
                        array("served_orders", served, ptr={"k": k}, bad=[k], dim=list(range(k))), at="return False")
                ok = False
                break
        if ok:
            v.frame("Every served order matched, and both registers' lists are used up, so nothing was skipped: return `True`.",
                    array("take_out_orders", take, ok=list(range(len(take)))), array("dine_in_orders", dine, ok=list(range(len(dine)))),
                    array("served_orders", served, ok=list(range(len(served)))), at="return take_out_index == len(take_out_orders)")
        out.append(v.out())
    return out


CAFE = problem(
    pid="ic-cafe-order-checker",
    title="Cafe Order Checker",
    file="cafe_order_checker.py",
    difficulty="Easy",
    issues=[607],
    func="is_first_come_first_served",
    params="take_out_orders, dine_in_orders, served_orders",
    statement="""
A cafe has two registers, one for take-out and one for dine-in. Each register keeps the order numbers it rang up, in the order customers paid. A third list logs the order numbers in the order they were **served**.

Write a function that checks whether service was **first come, first served**: every customer was served in the same order they paid at their register. Order numbers are unique.

Also return `False` if an order was served that no register rang up, or if any order was never served.
""",
    examples=[
        "is_first_come_first_served([1, 3, 5], [2, 4, 6], [1, 2, 4, 6, 5, 3]) -> False   (5 before 3)",
        "is_first_come_first_served([17, 8, 24], [12, 19, 2], [17, 8, 12, 19, 24, 2]) -> True",
    ],
    tests=[
        (([1, 3, 5], [2, 4, 6], [1, 2, 4, 6, 5, 3]), False),
        (([1, 3, 5], [2, 4, 6], [1, 2, 3, 5, 4, 6]), True),
        (([17, 8, 24], [12, 19, 2], [17, 8, 12, 19, 24, 2]), True),
        (([1, 9], [7, 8], [1, 7, 8]), False),
        (([1], [2], [1, 2, 3]), False),
        (([], [2, 3], [2, 3]), True),
        (([], [], []), True),
        (([4, 5], [], [5, 4]), False),
        (([1, 5], [2, 3, 6], [2, 1, 3, 5, 6]), True),
    ],
    solution='''
def is_first_come_first_served(take_out_orders, dine_in_orders, served_orders):
    take_out_index = 0
    dine_in_index = 0
    for order in served_orders:
        if take_out_index < len(take_out_orders) and order == take_out_orders[take_out_index]:
            take_out_index += 1
        elif dine_in_index < len(dine_in_orders) and order == dine_in_orders[dine_in_index]:
            dine_in_index += 1
        else:
            return False
    return take_out_index == len(take_out_orders) and dine_in_index == len(dine_in_orders)
''',
    approach="walk the served list once with a pointer into each register's list; each served order must match the next unserved order of one register, and both registers must be used up at the end.",
    complexity="O(n) time, O(1) extra space",
    teach=r"""
# Cafe Order Checker

## The problem in plain words

Each register's list is a queue: customers paid in that order, so they must be served in that order. The two registers' customers can be **interleaved** any way at all when served, as long as neither register's own order gets scrambled.

This is the merge problem run backwards. Instead of building an interleaving from two lists, you're **checking** whether a given list is a valid interleaving of the two.

## Work an example by hand

Take-out `[1, 3, 5]`, dine-in `[2, 4, 6]`, served `[1, 2, 4, 6, 5, 3]`.

- 1: next take-out is 1. ✓
- 2: next dine-in is 2. ✓
- 4: next dine-in is 4. ✓
- 6: next dine-in is 6. ✓
- 5: next take-out is **3**, and dine-in is used up. 5 jumped ahead of 3. ✗

## Start with brute force

A recursive check: does `served` start with the first take-out order? Then check the rest with that order removed. Or does it start with the first dine-in order? Same.

```python
def is_fcfs(take, dine, served):
    if not served:
        return not take and not dine
    if take and served[0] == take[0] and is_fcfs(take[1:], dine, served[1:]):
        return True
    if dine and served[0] == dine[0] and is_fcfs(take, dine[1:], served[1:]):
        return True
    return False
```

## Why that's slow

Every slice like `take[1:]` copies the list, so each call does O(n) work, and there are n calls: **O(n²)** time and O(n²) space for all those copies. The recursion depth is also n, which hits Python's limit around 1,000 orders.

## The key insight

Because order numbers are **unique**, a served order can match at most one register's next order. There's never a choice to make, so there's nothing to backtrack over. Replace the slicing with **two pointers**: `take_out_index` marks the next take-out order still waiting, `dine_in_index` marks the next dine-in order waiting.

## The better way, step by step

1. Start both indexes at 0.
2. For each served order:
   - If it equals the next waiting take-out order, advance `take_out_index`.
   - Else if it equals the next waiting dine-in order, advance `dine_in_index`.
   - Else it's out of turn (or unknown): return `False`.
3. After the loop, both registers must be fully served. Return `take_out_index == len(take_out_orders) and dine_in_index == len(dine_in_orders)`.

Always check an index is still in range **before** reading the list at that index.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n)** where n is the number of served orders. One pass, O(1) per order.
- **Space: O(1)** extra.

## Common mistakes

- **Skipping the final check.** `served = [1, 7, 8]` with take-out `[1, 9]` matches every served order, but order 9 was never served. The final length comparison catches it.
- **Reading past the end.** Compare `take_out_index < len(take_out_orders)` first, or an exhausted register throws `IndexError`.
- **Checking with `in` instead of "is it next".** An order being present in a register isn't enough; it has to be the *next* one.

## Edge cases to test

- One register empty.
- Everything empty.
- An extra order in `served` that no register rang up.
- An order that was rung up but never served.
""",
    hints=[
        ("Which earlier problem does this look like, read backwards?",
         "Merging two sorted lists: the served list is supposed to be an interleaving of the two register lists."),
        ("For a served order to be fair, which two orders could it possibly be?",
         "Only the next unserved order of the take-out register or the next unserved order of the dine-in register."),
        ("How do you remember 'the next unserved order' for each register without changing the lists?",
         "One index per register, starting at 0, advanced each time that register's order is served."),
        ("Every served order matched. Is that enough to return True?",
         "No. Also check both indexes reached the end of their lists, or an order was never served."),
    ],
    cards=[
        ("Cafe Order Checker: why do two pointers work without backtracking?",
         "Order numbers are unique, so each served order can match at most one register's next order; there's no choice to undo."),
        ("Cafe Order Checker: the check people forget?",
         "After the loop, both register indexes must be at the end of their lists."),
    ],
    viz=cafe_viz,
)


PROBLEMS = [MERGE, REVERSE_WORDS, CAFE]
