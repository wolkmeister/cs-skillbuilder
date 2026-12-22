"""Pattern 09: backtracking and recursion. One Interview Cake problem."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build"))
from iclib import (problem, Viz, tree, stack, chips, variables, text)  # noqa: E402

MODULE = {
    "id": "ic-09",
    "title": "Backtracking and recursion",
    "folder": "dsa/09-backtracking",
    "lesson": r"""
# Backtracking and recursion

A **recursive** function solves a problem by calling itself on a smaller version of the same problem. Every recursive function has two parts:

1. **Base case:** an input so small the answer is obvious. It returns without calling itself. Without it, the function calls itself forever (until Python raises `RecursionError`).
2. **Recursive case:** shrink the problem, call yourself on the smaller piece, and build your answer from what comes back.

```python
def countdown(n):
    if n == 0:            # base case
        return ["liftoff"]
    return [n] + countdown(n - 1)   # recursive case: a smaller n
```

## The leap of faith

The trick to *writing* recursion is to **trust the smaller call**. When you write `countdown(n - 1)`, don't trace it in your head; assume it returns the right answer for n - 1 and ask only: "given that, how do I build the answer for n?" Then check the base case is right. If both are right, the whole thing is right (that's just proof by induction).

## The call stack

Each call gets its own frame on Python's call stack, holding its own local variables. A call waits until the calls it made return. Deep recursion uses a frame per level, so recursion depth costs **memory**, and Python stops at about 1,000 levels by default.

## Backtracking

Backtracking is recursion that **builds a candidate one choice at a time** and explores every way to finish it:

```python
def explore(partial, remaining):
    if done(partial):
        record(partial)
        return
    for choice in options(remaining):
        explore(partial + [choice], remaining - choice)   # choose, then explore
        # returning here "undoes" the choice: that's the backtrack
```

Draw the calls as a tree: each level makes one more choice, each leaf is one complete candidate. Generating all permutations or subsets is exactly this tree, which is why those problems are exponential: the output itself is huge.

## The checklist

1. What's the smallest input, and its answer?
2. How does the input get smaller each call?
3. Assuming the smaller call works, how do you combine its answer?
4. How deep can the recursion go, and how big is the output?
""",
    "cards": [
        ("The two parts every recursive function needs?",
         "A base case that returns without recursing, and a recursive case that calls itself on a smaller input."),
        ("What's the 'leap of faith' in recursion?",
         "Assume the call on the smaller input returns the right answer; only work out how to build your answer from it."),
        ("Why does deep recursion cost memory?",
         "Every active call keeps a frame on the call stack until it returns."),
    ],
}


def primer_viz():
    v = Viz("The call stack", "countdown(3)")
    frames = []
    for n in (3, 2, 1, 0):
        frames.append(f"countdown({n})")
        v.frame(f"`countdown({n})` " + ("is the base case: it returns `['liftoff']` right away." if n == 0 else f"needs `countdown({n - 1})` first, so it waits while that call runs."),
                stack("call stack", frames, hl_top=True))
    result = ["liftoff"]
    for n in (1, 2, 3):
        frames.pop()
        result = [n] + result
        v.frame(f"The call above returned, so `countdown({n})` finishes: it returns `{result}`.", stack("call stack", frames, ok=True), variables(("returned", result)))
    return v.out()


MODULE["primer_viz"] = primer_viz


def perm_viz():
    s = "cat"
    v = Viz("Peel off the last character", f'get_permutations("{s}")')
    nodes = {}
    counter = [0]
    order = []

    def add(label, parent):
        i = counter[0]
        counter[0] += 1
        nodes[i] = (label, [])
        if parent is not None:
            nodes[parent][1].append(i)
        return i

    call_stack = []
    notes = {}

    def snap(cap, hl=None, ok=None, at=None, extra=()):
        v.frame(cap, tree("calls", {k: (val, list(kids)) for k, (val, kids) in nodes.items()}, 0, binary=False,
                          hl=hl, ok=ok, notes=dict(notes)),
                stack("call stack", [f'"{x}"' for x in call_stack], hl_top=True), *extra, at=at)

    def go(word, parent):
        me = add(f'"{word}"', parent)
        call_stack.append(word)
        if len(word) <= 1:
            notes[me] = f"→ {{'{word}'}}"
            snap(f'`"{word}"` has one character: the base case. Its only permutation is itself.', hl=[me], at="return set([string])")
            call_stack.pop()
            return {word}
        last, rest = word[-1], word[:-1]
        snap(f'`"{word}"`: set aside the last character `{last}` and get every permutation of `"{rest}"` first.', hl=[me],
             at="all_chars_except_last = string[:-1]")
        perms = go(rest, me)
        out = set()
        for p in sorted(perms):
            for i in range(len(p) + 1):
                out.add(p[:i] + last + p[i:])
        notes[me] = "→ " + ", ".join(sorted(out))
        snap(f'Back in `"{word}"`: insert `{last}` into every position of each of {sorted(perms)}. That gives {len(out)} permutations.',
             ok=[me], at="permutation = permutation_of_all_chars_except_last[:position] + last_char",
             extra=(chips("permutations", out),))
        call_stack.pop()
        return out

    result = go(s, None)
    v.frame(f"Done: {len(result)} = 3! permutations. Each level multiplied the count by its length: 1 × 2 × 3.",
            tree("calls", {k: (val, list(kids)) for k, (val, kids) in nodes.items()}, 0, binary=False, ok=list(nodes), notes=notes),
            chips("result", result, ok=list(result)), at="return permutations")
    return v.out()


PERMS = problem(
    pid="ic-recursive-string-permutations",
    title="Recursive String Permutations",
    file="recursive_string_permutations.py",
    difficulty="Medium",
    issues=[233, 301, 431, 527, 559, 591, 626],
    func="get_permutations",
    params="string",
    statement="""
Write a **recursive** function that returns a **set** of all permutations of an input string (every ordering of its characters).

Assume every character in the string is unique. Don't use `itertools`.
""",
    examples=[
        'get_permutations("cat") -> {"cat", "cta", "act", "atc", "tca", "tac"}',
        'get_permutations("") -> {""}',
    ],
    tests=[
        (("cat",), {"cat", "cta", "act", "atc", "tca", "tac"}),
        (("",), {""}),
        (("a",), {"a"}),
        (("ab",), {"ab", "ba"}),
        (("abcd",), {"abcd", "abdc", "acbd", "acdb", "adbc", "adcb", "bacd", "badc", "bcad", "bcda", "bdac", "bdca",
                     "cabd", "cadb", "cbad", "cbda", "cdab", "cdba", "dabc", "dacb", "dbac", "dbca", "dcab", "dcba"}),
    ],
    solution='''
def get_permutations(string):
    # Base case: zero or one character has exactly one ordering
    if len(string) <= 1:
        return set([string])
    all_chars_except_last = string[:-1]
    last_char = string[-1]
    # Trust the smaller call: every ordering of all characters but the last
    permutations_of_all_chars_except_last = get_permutations(all_chars_except_last)
    # Put the last character into every possible position of each one
    permutations = set()
    for permutation_of_all_chars_except_last in permutations_of_all_chars_except_last:
        for position in range(len(all_chars_except_last) + 1):
            permutation = permutation_of_all_chars_except_last[:position] + last_char + permutation_of_all_chars_except_last[position:]
            permutations.add(permutation)
    return permutations
''',
    approach="recursively get every permutation of all but the last character, then insert the last character at every position of each one; base case is length 0 or 1.",
    complexity="O(n · n!) time and space: there are n! permutations of length n",
    teach=r"""
# Recursive String Permutations

## The problem in plain words

List every way to order the characters of a string. `"cat"` has 6: cat, cta, act, atc, tca, tac. In general a string of n distinct characters has n! (n factorial) orderings.

## Work an example by hand

Suppose someone hands you every ordering of `"ca"`: `ca` and `ac`. How do you get the orderings of `"cat"`?

The new character `t` can go in any position of each one:

```
ca → tca, cta, cat
ac → tac, atc, act
```

Six. And the orderings of `"ca"` came from the orderings of `"c"` (just `c`) the same way: put `a` before or after it.

## Start with brute force

Try every string of length n built from the characters, and keep the ones that use each character exactly once. That's n^n candidates to check, far more than the n! answers.

## The key insight: recursion

This problem is made of a smaller copy of itself:

- **Base case:** a string of length 0 or 1 has exactly one permutation: itself.
- **Recursive case:** set aside the last character. **Trust** that `get_permutations(rest)` returns every ordering of the rest. Insert the last character into every position (there are `len(rest) + 1` of them) of every one of those orderings.

You never trace the whole recursion in your head. You only check that, **if** the smaller call is right, your combining step is right.

## The better way, step by step

1. If `len(string) <= 1`: return `{string}`.
2. `all_chars_except_last = string[:-1]`, `last_char = string[-1]`.
3. `smaller = get_permutations(all_chars_except_last)`.
4. `permutations = set()`. For each `p` in `smaller`, for each `position` from 0 to `len(p)`: add `p[:position] + last_char + p[position:]`.
5. Return `permutations`.

## Watch it run

[[watch]]

The tree shows each call. Each one waits for the call below it, then builds its answer on the way back up.

## How fast is it?

- **Time: O(n · n!).** There are n! permutations, and building each string costs O(n).
- **Space: O(n · n!)** for the result, plus O(n) for the call stack (one frame per character).

You can't beat O(n!) because the **output itself** has n! items. When the output is that big, the honest goal is to not do much extra work per item.

## Common mistakes

- **No base case for the empty string.** `""` should give `{""}`. If your base case only handles length 1, the empty string recurses forever.
- **`range(len(p))` instead of `range(len(p) + 1)`.** That never puts the character at the very end.
- **Returning a list with duplicates.** A set keeps the result honest.

## Edge cases to test

- `""`, one character, two characters.
- Four characters: 24 results.
""",
    hints=[
        ("Suppose you magically had every permutation of 'ca'. How could you make every permutation of 'cat'?",
         "Insert 't' into every position of each one: ca → tca, cta, cat; ac → tac, atc, act."),
        ("So what smaller problem does get_permutations('cat') depend on?",
         "get_permutations('ca'): the permutations of everything except the last character."),
        ("What input is so small you know the answer without recursing?",
         "Length 0 or 1: the only permutation is the string itself."),
        ("How many positions can the new character go in, for a string of length k?",
         "k + 1: before the first character, between any two, and after the last."),
    ],
    cards=[
        ("Recursive permutations: the recursive step?",
         "Permute all but the last character, then insert the last character into every position of each result."),
        ("Why can't permutations beat O(n!)?",
         "There are n! permutations in the output, so just writing them down takes that long."),
    ],
    viz=perm_viz,
)


PROBLEMS = [PERMS]
