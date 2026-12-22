"""Pattern 03: stacks. Four Interview Cake problems."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build"))
from iclib import (problem, Viz, array, stack, variables, text)  # noqa: E402

MODULE = {
    "id": "ic-03",
    "title": "Stacks",
    "folder": "dsa/03-stacks",
    "lesson": r"""
# Stacks

A stack is a pile: you can only add to the top (**push**) and take from the top (**pop**). The last thing in is the first thing out, which is called **LIFO**. In Python a plain list is a perfectly good stack: `append` pushes, `pop()` pops, and `items[-1]` peeks at the top. All three are O(1).

## Why stacks show up so often

A stack remembers **unfinished business, most recent first**. Whenever something opens and must later close in reverse order, a stack fits:

- An opener `(` is pushed; its closer must match whatever opener is on **top**.
- A function call pushes a frame; returning pops it. That's literally the call stack, and it's why recursion can always be rewritten with an explicit stack.
- "Undo" pops the most recent action.

## Stack tricks in this module

1. **Matching pairs** (Bracket Validator): push openers, and on each closer pop and check it matches.
2. **A counter is a stack of identical things** (Parenthesis Matching): when there's only one kind of bracket, you don't need to remember *which* opener is on top, just how many are open. A number replaces the stack and the space drops to O(1).
3. **A second stack that remembers extra facts** (Largest Stack): keep a parallel stack whose top always answers "what's the max right now?"
4. **Two stacks make a queue** (Queue Two Stacks): pouring one stack into another reverses it, turning LIFO into FIFO.

## The template

```python
stack = []
for token in tokens:
    if opens(token):
        stack.append(token)
    elif closes(token):
        if not stack or not matches(stack.pop(), token):
            return False          # closer with nothing (or the wrong thing) to close
return not stack                  # anything still open is unclosed
```

## How to spot it

- Nesting: brackets, tags, folders, expressions.
- "Most recent" or "undo".
- You need the answer for "everything so far" (a max, a min) while items are added and removed at one end.
- You're asked to build one data structure out of another.

## The checklist

1. What gets pushed, and when?
2. What does popping mean in this problem?
3. What happens if you try to pop an empty stack?
4. What should be true about the stack when the input ends?
""",
    "cards": [
        ("Stack order and the three O(1) operations in Python?",
         "LIFO. append to push, pop() to pop, items[-1] to peek."),
        ("When can a counter replace a stack?",
         "When there's only one kind of item, so you only need to know how many are open, not which."),
        ("Why can every recursive function be rewritten with an explicit stack?",
         "Recursion uses the call stack: each call pushes a frame and each return pops one. An explicit stack does the same bookkeeping."),
    ],
}


def primer_viz():
    v = Viz("Push and pop", "Matching the brackets in ( [ ] )")
    s = []
    seq = list("([])")
    for i, ch in enumerate(seq):
        if ch in "([":
            s.append(ch)
            v.frame(f"`{ch}` opens something. Push it; it's now the most recent unfinished thing.",
                    array("input", seq, ptr={"i": i}, hl=[i]), stack("stack", s, hl_top=True))
        else:
            top = s.pop()
            v.frame(f"`{ch}` closes. Pop the top, `{top}`: it matches, so that pair is finished.",
                    array("input", seq, ptr={"i": i}, ok=[i]), stack("stack", s), variables(("popped", top)))
    v.frame("Input done and the stack is empty, so everything that opened was closed in the right order.",
            array("input", seq, ok=list(range(4))), stack("stack", s, ok=True))
    return v.out()


MODULE["primer_viz"] = primer_viz


# ---------------------------------------------------------------------------
# Bracket Validator
# ---------------------------------------------------------------------------

def bracket_viz():
    out = []
    for code, title in (("{[]()}", "Valid"), ("{[(])}", "Crossed pairs"), ("{[}", "Left open")):
        v = Viz(title, f'"{code}"')
        chars, st = list(code), []
        v.frame("Walk the code. Openers get pushed. Closers must match the opener on top.",
                array("code", chars), stack("openers_stack", st), at="openers_stack = []")
        good = True
        for i, ch in enumerate(chars):
            if ch in "([{":
                st.append(ch)
                v.frame(f"`{ch}` is an opener. Push it.", array("code", chars, ptr={"i": i}, hl=[i], dim=list(range(i + 1, len(chars)))),
                        stack("openers_stack", st, hl_top=True), at="openers_stack.append(char)")
            else:
                want = {")": "(", "]": "[", "}": "{"}[ch]
                top = st[-1] if st else None
                if top == want:
                    st.pop()
                    v.frame(f"`{ch}` closes `{want}`, and `{want}` is on top. Pop it.", array("code", chars, ptr={"i": i}, ok=[i], dim=list(range(i + 1, len(chars)))),
                            stack("openers_stack", st), variables(("closer", ch), ("needs", want)), at="openers_stack.pop()")
                else:
                    v.frame(f"`{ch}` needs `{want}` on top, but the top is `{top}`. The brackets cross: return `False`.",
                            array("code", chars, ptr={"i": i}, bad=[i]), stack("openers_stack", st, bad=True),
                            variables(("closer", ch), ("needs", want), ("top", top)), at="return False")
                    good = False
                    break
        if good:
            if st:
                v.frame(f"The code ended with `{''.join(st)}` still open. Unclosed openers make it invalid: return `False`.",
                        array("code", chars), stack("openers_stack", st, bad=True), at="return not openers_stack")
            else:
                v.frame("The code ended and nothing is left open: return `True`.", array("code", chars, ok=list(range(len(chars)))),
                        stack("openers_stack", st, ok=True), at="return not openers_stack")
        out.append(v.out())
    return out


BRACKETS = problem(
    pid="ic-bracket-validator",
    title="Bracket Validator",
    file="bracket_validator.py",
    difficulty="Medium",
    issues=[217, 319, 417, 545, 577, 610],
    func="is_valid",
    params="code",
    statement="""
You're building a code editor and want to warn about mismatched brackets. Write a function that takes a string of code and returns `True` if its **openers and closers are properly matched and nested**.

There are three kinds: `()`, `[]` and `{}`. Every opener needs a closer of the same kind, and pairs can't cross: `{ [ ] ( ) }` is fine, `{ [ ( ] ) }` isn't. Characters that aren't brackets are ignored.
""",
    examples=[
        'is_valid("{ [ ] ( ) }") -> True',
        'is_valid("{ [ ( ] ) }") -> False   (the ] closes a ( )',
        'is_valid("{ [ }") -> False          (the [ is never closed)',
    ],
    tests=[
        (("{ [ ] ( ) }",), True),
        (("{ [ ( ] ) }",), False),
        (("{ [ }",), False),
        (("print(x[0])",), True),
        (("",), True),
        ((")(",), False),
        (("((((",), False),
        (("}",), False),
        (("def f(a): return {'k': [a, (a)]}",), True),
        (("([)]",), False),
    ],
    solution='''
def is_valid(code):
    openers_to_closers = {"(": ")", "[": "]", "{": "}"}
    closers = set(openers_to_closers.values())
    openers_stack = []
    for char in code:
        if char in openers_to_closers:
            openers_stack.append(char)
        elif char in closers:
            if not openers_stack:
                return False
            last_unclosed_opener = openers_stack.pop()
            if openers_to_closers[last_unclosed_opener] != char:
                return False
    return not openers_stack
''',
    approach="push each opener on a stack; each closer must match the opener popped from the top; the stack must be empty at the end.",
    complexity="O(n) time, O(n) space",
    teach=r"""
# Bracket Validator

## The problem in plain words

Every `(`, `[` or `{` must eventually be closed by the matching `)`, `]` or `}`, and pairs must be **nested**, never crossed. Think of it like boxes: you can put a small box inside a big one, but you can't close the big box while the small one is still open.

## Work an example by hand

`{ [ ] ( ) }`:

- `{` opens. Open: `{`
- `[` opens. Open: `{ [`
- `]` closes. The most recently opened thing is `[`, and `]` matches it. Open: `{`
- `(` opens. Open: `{ (`
- `)` closes `(`. Open: `{`
- `}` closes `{`. Nothing open. Valid.

`{ [ ( ] ) }`:

- After `{ [ (`, a `]` arrives. The most recently opened thing is `(`, and `]` doesn't close a `(`. Invalid.

Notice the phrase that keeps coming up: **"the most recently opened thing."** That's a stack.

## Start with brute force

Repeatedly delete adjacent matching pairs until nothing changes:

```python
def is_valid(code):
    s = "".join(c for c in code if c in "()[]{}")
    while "()" in s or "[]" in s or "{}" in s:
        s = s.replace("()", "").replace("[]", "").replace("{}", "")
    return s == ""
```

It's correct and kind of clever.

## Why that's slow

Each pass scans and rebuilds the string, O(n), and deeply nested input like `((((...))))` only loses one pair per pass. That's up to n/2 passes: **O(n²)**.

## The key insight

A closer must match the **most recent opener that's still open**. Keep the open ones on a stack. When a closer arrives, pop the top: if it's the matching opener, that pair is done; if not (or the stack is empty), the code is invalid. At the end, anything still on the stack was never closed.

## The better way, step by step

1. A dict `openers_to_closers = {"(": ")", "[": "]", "{": "}"}` and a set of closers.
2. `openers_stack = []`.
3. For each character:
   - Opener: push it.
   - Closer: if the stack is empty, return `False`. Otherwise pop; if the popped opener's closer isn't this character, return `False`.
   - Anything else: ignore it.
4. Return `not openers_stack` (valid only if nothing's left open).

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** One pass, O(1) per character.
- **Space: O(n).** In the worst case (all openers), every character is on the stack.

## Common mistakes

- **Popping an empty stack.** `")("` starts with a closer. `[].pop()` raises `IndexError`, so check for emptiness first.
- **Forgetting the final check.** `"(("` never hits a mismatch, but it's still invalid.
- **Counting each bracket type separately.** Three counters say `([)]` is fine (each kind balances), but it's crossed. The stack is what catches crossing.

## Edge cases to test

- Empty string: valid.
- Only openers, only closers.
- Real code with strings and other characters mixed in.
""",
    hints=[
        ("When a closer like ] shows up, which opener is it allowed to close?",
         "Only the most recently opened bracket that's still open."),
        ("What data structure hands you 'the most recent one still open'?",
         "A stack. Push openers; the top is always the most recent unclosed one."),
        ("A closer arrives. What are the two ways it can be wrong?",
         "The stack is empty (nothing to close), or the popped opener is a different kind."),
        ("The loop finished without a mismatch. What else must be true?",
         "The stack must be empty. Leftover openers were never closed."),
    ],
    cards=[
        ("Bracket Validator: why do three separate counters fail?",
         "They miss crossing: ([)] balances each kind but isn't nested. A stack checks the most recent opener."),
        ("Bracket Validator: two checks besides 'popped opener matches'?",
         "Popping from an empty stack means invalid, and a non-empty stack at the end means invalid."),
    ],
    viz=bracket_viz,
)


# ---------------------------------------------------------------------------
# Parenthesis Matching
# ---------------------------------------------------------------------------

SENTENCE = "Sometimes (when I nest them (my parentheticals) too much (like this (and this))) they get confusing."


def paren_viz():
    s = "a (b (c) d) e"
    v = Viz("Counting open parentheses", f'"{s}", opening parenthesis at index 2')
    chars = list(s)
    start = 2
    open_n = 0
    v.frame("We start just after the opening parenthesis at index 2. `open_nested_parens` counts parentheses opened *inside* it.",
            array("sentence", chars, ptr={"start": start}, hl=[start]), variables(("open_nested_parens", 0)),
            at="open_nested_parens = 0")
    for i in range(start + 1, len(chars)):
        ch = chars[i]
        if ch == "(":
            open_n += 1
            v.frame("Another `(` opens inside ours. Count it.", array("sentence", chars, ptr={"start": start, "i": i}, sel=[start], hl=[i]),
                    variables(("open_nested_parens", open_n)), at="open_nested_parens += 1")
        elif ch == ")":
            if open_n == 0:
                v.frame(f"A `)` with no nested ones open: this closes **ours**. Return `{i}`.",
                        array("sentence", chars, ptr={"start": start, "i": i}, ok=[start, i], rng=(start, i)),
                        variables(("open_nested_parens", open_n)), at="return position")
                break
            open_n -= 1
            v.frame("This `)` closes a nested one, not ours. Count it off.", array("sentence", chars, ptr={"start": start, "i": i}, sel=[start], hl=[i]),
                    variables(("open_nested_parens", open_n)), at="open_nested_parens -= 1")
        else:
            if ch != " ":
                v.frame(f"`{ch}` isn't a parenthesis. Skip it.", array("sentence", chars, ptr={"start": start, "i": i}, sel=[start]),
                        variables(("open_nested_parens", open_n)))
    return v.out()


PARENS = problem(
    pid="ic-parenthesis-matching",
    title="Parenthesis Matching",
    file="parenthesis_matching.py",
    difficulty="Medium",
    issues=[232, 300, 430, 526, 558, 590, 625],
    func="get_closing_paren",
    params="sentence, opening_paren_index",
    statement="""
You like using (nested) parentheses in your writing (too much). Write a function that, given a sentence and the **index of an opening parenthesis**, returns the **index of the matching closing parenthesis**.

If the parenthesis is never closed, raise an exception (any kind; the tests expect `ValueError`).
""",
    examples=[
        'S = "Sometimes (when I nest them (my parentheticals) too much (like this (and this))) they get confusing."',
        "get_closing_paren(S, 10) -> 79",
        "get_closing_paren(S, 28) -> 46",
    ],
    tests=[
        ((SENTENCE, 10), 79),
        ((SENTENCE, 28), 46),
        ((SENTENCE, 57), 78),
        ((SENTENCE, 68), 77),
        (("(a)(b)", 3), 5),
        (("()", 0), 1),
        (("a (b (c) d) e", 2), 10),
        (("((", 0), "ValueError"),
        (("(a(b)", 0), "ValueError"),
    ],
    call="""
try:
    return get_closing_paren(*args)
except ValueError:
    return "ValueError"
""",
    show="""
s = repr(args[0])
return (s if len(s) <= 40 else s[:37] + "...'") + f", {args[1]}" """,
    solution='''
def get_closing_paren(sentence, opening_paren_index):
    open_nested_parens = 0
    for position in range(opening_paren_index + 1, len(sentence)):
        char = sentence[position]
        if char == "(":
            open_nested_parens += 1
        elif char == ")":
            if open_nested_parens == 0:
                return position
            open_nested_parens -= 1
    raise ValueError("No closing parenthesis :(")
''',
    approach="scan right from the opener counting parentheses opened inside it; the first ')' seen while that count is zero is the match.",
    complexity="O(n) time, O(1) space",
    teach=r"""
# Parenthesis Matching

## The problem in plain words

You're pointed at one `(`. Find the `)` that closes **that one**, skipping over any pairs nested inside it.

## Work an example by hand

`"a (b (c) d) e"`, opener at index 2.

Walk right from index 3 and keep a tally of how many parentheses have opened *inside* ours:

- `b`: nothing.
- `(` at 5: an inner one opens. Tally 1.
- `c`: nothing.
- `)` at 7: closes the inner one. Tally 0.
- `d`: nothing.
- `)` at 10: the tally is 0, so no inner one is open. This must close ours. **Answer: 10.**

## Start with brute force

Use the stack from Bracket Validator: push indexes of every `(` from the start of the sentence, pop on every `)`, and when you pop the index you were given, the current position is the answer. That works, and it's O(n) time.

## Why that's more than you need

The stack holds **O(n)** items, but every item is the same kind of thing, an opening parenthesis. You never need to know *which* one is on top, only **how many** are open. When everything on a stack is identical, the stack carries no more information than its size.

## The key insight

Replace the stack with a counter. Start scanning **just after** the given opener with `open_nested_parens = 0`:

- `(` → increment (an inner pair opened).
- `)` with the counter above zero → decrement (an inner pair closed).
- `)` with the counter at zero → that's the match.

## The better way, step by step

1. `open_nested_parens = 0`.
2. For each `position` from `opening_paren_index + 1` to the end:
   - `(`: `open_nested_parens += 1`.
   - `)`: if the counter is 0, return `position`; otherwise decrement it.
3. If the loop ends, the opener was never closed: raise an exception.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(n).** At most one pass over the rest of the sentence.
- **Space: O(1).** One integer.

## Common mistakes

- **Starting the scan at the opener itself.** Then the opener counts as "nested" and the answer is off by one pair. Start at `opening_paren_index + 1`.
- **Returning the first `)` you see.** That's only right when nothing is nested.
- **Returning -1 or `None` silently when there's no match.** The function should make the error impossible to miss.

## Edge cases to test

- An opener whose match is the very next character: `"()"`.
- Siblings: `"(a)(b)"` from index 3.
- No match at all.
""",
    hints=[
        ("If you start right after the given ( and walk right, why can't you just return the first ) you meet?",
         "That ) might close a pair nested inside yours."),
        ("What do you need to remember while walking, to know whether a ) is yours?",
         "How many parentheses have opened inside yours and not closed yet."),
        ("Does it matter which inner parenthesis is open, or only how many?",
         "Only how many. There's one kind of bracket, so a single counter replaces a stack."),
        ("You see a ). When is it the answer?",
         "When the counter is 0. Otherwise it closes an inner one, so decrement and keep going."),
    ],
    cards=[
        ("Parenthesis Matching: why does a counter replace the stack?",
         "Everything on the stack would be '(', so only the count matters. O(1) space instead of O(n)."),
        ("Parenthesis Matching: where does the scan start?",
         "One past the given opener, with the nested count at 0."),
    ],
    viz=paren_viz,
)


# ---------------------------------------------------------------------------
# Largest Stack
# ---------------------------------------------------------------------------

STACK_CLASS = '''
class Stack:
    """A plain stack. Use it; don't change it."""

    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if not self.items:
            return None
        return self.items.pop()

    def peek(self):
        if not self.items:
            return None
        return self.items[-1]
'''

OPS_SHOW = """
ops = []
for op in args[0]:
    ops.append(op[0] if len(op) == 1 else f"{op[0]} {op[1]}")
s = ", ".join(ops)
return s if len(s) <= 70 else s[:67] + "..." """


def maxstack_viz():
    v = Viz("A second stack of maxes", "push 3, push 7, push 5, push 7, pop, pop, pop")
    st, mx = [], []
    v.frame("Two stacks: `stack` holds everything; `maxes_stack` holds only items that were the max when pushed. Its top is always the current max.",
            stack("stack", st), stack("maxes_stack", mx), at="self.maxes_stack = Stack()")
    for item in (3, 7, 5, 7):
        st.append(item)
        if not mx or item >= mx[-1]:
            mx.append(item)
            v.frame(f"Push `{item}`. It's ≥ the current max ({mx[-2] if len(mx) > 1 else 'none'}), so push it onto `maxes_stack` too.",
                    stack("stack", st, hl_top=True), stack("maxes_stack", mx, hl_top=True), variables(("get_max()", mx[-1])),
                    at="self.maxes_stack.push(item)")
        else:
            v.frame(f"Push `{item}`. It's smaller than the current max `{mx[-1]}`, so `maxes_stack` doesn't change.",
                    stack("stack", st, hl_top=True), stack("maxes_stack", mx), variables(("get_max()", mx[-1])),
                    at="self.stack.push(item)")
    for _ in range(3):
        item = st.pop()
        if item == mx[-1]:
            mx.pop()
            v.frame(f"Pop `{item}`. It equals the top of `maxes_stack`, so pop that too. The max falls back to `{mx[-1]}`.",
                    stack("stack", st), stack("maxes_stack", mx, ok=True), variables(("popped", item), ("get_max()", mx[-1])),
                    at="self.maxes_stack.pop()")
        else:
            v.frame(f"Pop `{item}`. It isn't the max, so `maxes_stack` stays.", stack("stack", st), stack("maxes_stack", mx),
                    variables(("popped", item), ("get_max()", mx[-1])), at="item = self.stack.pop()")
    v.frame("Why push 7 twice onto `maxes_stack`? With duplicates, popping one 7 must leave the other 7 as the max. Using ≥ handles that.",
            stack("stack", st), stack("maxes_stack", mx), text("Every operation does a constant amount of work: O(1) each.", "ok"))
    return v.out()


MAXSTACK = problem(
    pid="ic-largest-stack",
    title="Largest Stack",
    file="largest_stack.py",
    difficulty="Medium",
    issues=[223, 325, 423, 519, 551, 583, 616],
    func="MaxStack",
    statement="""
You're given a plain `Stack` class with `push`, `pop` and `peek`. Use it to build a `MaxStack` class with:

- `push(item)` and `pop()`, which behave like a normal stack,
- `get_max()`, which returns the **largest item currently in the stack** without removing it.

All three operations must be **O(1)**. You can assume the stack only holds numbers, and that `pop()` and `get_max()` are never called on an empty stack.
""",
    examples=[
        "s = MaxStack(); s.push(3); s.push(7); s.get_max() -> 7",
        "s.push(5); s.get_max() -> 7; s.pop() -> 5; s.pop() -> 7; s.get_max() -> 3",
    ],
    helpers=STACK_CLASS,
    stub_code='''
class MaxStack:
    def __init__(self):
        pass

    def push(self, item):
        pass

    def pop(self):
        pass

    def get_max(self):
        pass
''',
    tests=[
        (([("push", 3), ("push", 7), ("max",), ("push", 5), ("max",), ("pop",), ("pop",), ("max",)],), [7, 7, 5, 7, 3]),
        (([("push", 2), ("push", 2), ("pop",), ("max",)],), [2, 2]),
        (([("push", 1), ("max",)],), [1]),
        (([("push", 5), ("push", 4), ("push", 3), ("max",), ("pop",), ("max",)],), [5, 3, 5]),
        (([("push", 1), ("push", 2), ("push", 3), ("max",), ("pop",), ("max",), ("pop",), ("max",)],), [3, 3, 2, 2, 1]),
        (([("push", 7), ("push", 7), ("push", 7), ("pop",), ("pop",), ("max",)],), [7, 7, 7]),
        (([("push", -4), ("push", -9), ("max",), ("pop",), ("pop",)],), [-4, -9, -4]),
    ],
    call="""
s = MaxStack()
out = []
for op in args[0]:
    if op[0] == "push":
        s.push(op[1])
    elif op[0] == "pop":
        out.append(s.pop())
    else:
        out.append(s.get_max())
return out
""",
    show=OPS_SHOW,
    solution='''
class MaxStack:
    def __init__(self):
        self.stack = Stack()
        self.maxes_stack = Stack()

    def push(self, item):
        self.stack.push(item)
        if self.maxes_stack.peek() is None or item >= self.maxes_stack.peek():
            self.maxes_stack.push(item)

    def pop(self):
        item = self.stack.pop()
        if item == self.maxes_stack.peek():
            self.maxes_stack.pop()
        return item

    def get_max(self):
        return self.maxes_stack.peek()
''',
    approach="keep a second stack holding each item that was a new max (>= the current max) when pushed; pop it alongside when that item leaves; its top is the max.",
    complexity="O(1) time per operation, O(m) extra space for m items",
    teach=r"""
# Largest Stack

## The problem in plain words

Build a stack that can also tell you its biggest item, instantly, at any moment, even as items are pushed and popped.

## Work an example by hand

Push 3, 7, 5. The max is 7. Pop (5 leaves). Still 7. Pop (7 leaves). Now the max is **3**.

That last step is the hard part. When the current max leaves, you need to know what the max was **before it arrived**, without scanning.

## Start with brute force

```python
def get_max(self):
    return max(self.stack.items)
```

## Why that's slow

`max()` scans every item: **O(n)** per call. Caching a single "current max" in a variable fixes `get_max`, but breaks `pop`: when the max is popped, you'd have to scan to find the new one, and that's O(n) again.

## The key insight

The max only changes in a stack-like way. When a new max is pushed, it hides the old one; when it's popped, the old one is the max again. So **keep the history of maxes on a second stack**:

- On push: if the item is **≥** the current max, push it onto `maxes_stack` too.
- On pop: if the popped item **equals** the top of `maxes_stack`, pop `maxes_stack` too.
- `get_max()`: peek at `maxes_stack`.

Why ≥ and not >? Push 7, then 7 again. If you only push strict new maxes, `maxes_stack` holds one 7. Pop a 7 and you'd pop that only 7, even though another 7 is still in the stack. Pushing equal values keeps one entry per copy.

## The better way, step by step

1. `__init__`: two `Stack` objects, `stack` and `maxes_stack`.
2. `push(item)`: push onto `stack`. If `maxes_stack` is empty or `item >= maxes_stack.peek()`, push onto `maxes_stack` too.
3. `pop()`: pop from `stack`. If that item equals `maxes_stack.peek()`, pop `maxes_stack`. Return the item.
4. `get_max()`: return `maxes_stack.peek()`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(1)** for every operation.
- **Space: O(m)** extra in the worst case (items pushed in increasing order all land on `maxes_stack`).

A common alternative pushes the current max onto the second stack for **every** item. It's simpler to reason about and also O(1), at the cost of always using the extra space.

## Common mistakes

- **Using `>` instead of `>=`.** Breaks with duplicate maxes.
- **Using `is` to compare numbers.** `item is peek` can be false for equal large integers. Use `==`.
- **Recomputing the max on pop.** That's the O(n) you were avoiding.

## Edge cases to test

- Duplicate maxes.
- Strictly decreasing pushes (max never changes).
- Negative numbers.
""",
    hints=[
        ("Caching the max in one variable makes get_max O(1). Which operation breaks?",
         "pop. When the max is popped, you don't know the previous max without scanning."),
        ("When the max is popped, which value becomes the max again?",
         "Whatever the max was right before that item was pushed. The maxes come and go in stack order."),
        ("So what could a second stack remember?",
         "Each item that was a new max when pushed. Its top is always the current max."),
        ("Push 7, push 7, pop. Should the second stack get one 7 or two?",
         "Two. Push onto it when item >= the current max, so duplicates are counted."),
    ],
    cards=[
        ("Largest Stack: what does the second stack hold?",
         "Every item that was >= the current max when pushed; its top is always the current max."),
        ("Largest Stack: why >= instead of >?",
         "Duplicate maxes: each copy needs its own entry so popping one leaves the other as the max."),
    ],
    viz=maxstack_viz,
)


# ---------------------------------------------------------------------------
# Implement A Queue With Two Stacks
# ---------------------------------------------------------------------------

def queue_viz():
    v = Viz("In stack and out stack", "enqueue 1, 2, 3, dequeue, enqueue 4, dequeue, dequeue, dequeue")
    ins, outs = [], []
    v.frame("New items always go onto `in_stack`. Items always leave from `out_stack`.",
            stack("in_stack", ins), stack("out_stack", outs), at="self.in_stack = []")
    script = [("enq", 1), ("enq", 2), ("enq", 3), ("deq",), ("enq", 4), ("deq",), ("deq",), ("deq",)]
    for op in script:
        if op[0] == "enq":
            ins.append(op[1])
            v.frame(f"Enqueue `{op[1]}`: push it onto `in_stack`. O(1).", stack("in_stack", ins, hl_top=True), stack("out_stack", outs),
                    at="self.in_stack.append(item)")
        else:
            if not outs:
                v.frame("Dequeue, but `out_stack` is empty. Pour `in_stack` into it: popping and pushing reverses the order, so the **oldest** item ends up on top.",
                        stack("in_stack", ins, hl_top=True), stack("out_stack", outs), at="while self.in_stack:")
                while ins:
                    outs.append(ins.pop())
                v.frame("Poured. The oldest item is now on top of `out_stack`.", stack("in_stack", ins), stack("out_stack", outs, hl_top=True),
                        at="self.out_stack.append(self.in_stack.pop())")
            item = outs.pop()
            v.frame(f"Pop `{item}` from `out_stack`. That's the oldest item: first in, first out.", stack("in_stack", ins), stack("out_stack", outs),
                    variables(("dequeued", item)), at="return self.out_stack.pop()")
    v.frame("Each item is pushed and popped at most twice in its whole life (once per stack), so a long run of operations averages O(1) each.",
            stack("in_stack", ins), stack("out_stack", outs), text("Amortized O(1) per operation.", "ok"))
    return v.out()


QUEUE = problem(
    pid="ic-queue-two-stacks",
    title="Implement A Queue With Two Stacks",
    file="queue_two_stacks.py",
    difficulty="Medium",
    issues=[224, 424, 520, 552, 584, 617],
    func="QueueTwoStacks",
    statement="""
Implement a **queue** (first in, first out) using only **two stacks**. Treat each stack as a Python list that you only `append` to, `pop()` from the end, and check for emptiness.

Write a class `QueueTwoStacks` with `enqueue(item)` and `dequeue()`. `dequeue()` on an empty queue must raise `IndexError`.

Optimize for the time cost of a long series of operations, not any single one.
""",
    examples=[
        "q = QueueTwoStacks(); q.enqueue(1); q.enqueue(2); q.dequeue() -> 1",
        "q.enqueue(3); q.dequeue() -> 2; q.dequeue() -> 3; q.dequeue() -> IndexError",
    ],
    stub_code='''
class QueueTwoStacks:
    def __init__(self):
        pass

    def enqueue(self, item):
        pass

    def dequeue(self):
        pass
''',
    tests=[
        (([("enq", 1), ("enq", 2), ("deq",), ("enq", 3), ("deq",), ("deq",)],), [1, 2, 3]),
        (([("deq",)],), ["IndexError"]),
        (([("enq", "a"), ("deq",), ("deq",)],), ["a", "IndexError"]),
        (([("enq", 1), ("enq", 2), ("enq", 3), ("deq",), ("enq", 4), ("deq",), ("deq",), ("deq",)],), [1, 2, 3, 4]),
        (([("enq", 5), ("enq", 6), ("deq",), ("deq",), ("enq", 7), ("deq",)],), [5, 6, 7]),
    ],
    call="""
q = QueueTwoStacks()
out = []
for op in args[0]:
    if op[0] == "enq":
        q.enqueue(op[1])
    else:
        try:
            out.append(q.dequeue())
        except IndexError:
            out.append("IndexError")
return out
""",
    show=OPS_SHOW,
    solution='''
class QueueTwoStacks:
    def __init__(self):
        self.in_stack = []
        self.out_stack = []

    def enqueue(self, item):
        self.in_stack.append(item)

    def dequeue(self):
        if not self.out_stack:
            while self.in_stack:
                self.out_stack.append(self.in_stack.pop())
        if not self.out_stack:
            raise IndexError("Can't dequeue from an empty queue")
        return self.out_stack.pop()
''',
    approach="enqueue onto an in stack; dequeue from an out stack, refilling it by pouring the whole in stack across only when it's empty.",
    complexity="O(1) amortized per operation, O(n) space",
    teach=r"""
# Implement A Queue With Two Stacks

## The problem in plain words

A queue is a line at a shop: the first person in is the first person served (FIFO). A stack is the opposite (LIFO). Using only stacks, make something that behaves like a line.

## Work an example by hand

Picture two cups of numbered balls, and you may only take balls from the top of a cup.

Drop in 1, 2, 3 (3 on top). To serve the oldest, 1, it's at the bottom. Now pour the whole cup into a second cup, one ball at a time: 3 goes first and lands at the bottom, then 2, then 1 on top. **Pouring reversed the order.** Take 1 off the top of the second cup. Then 2, then 3.

## Start with brute force

On every dequeue, pour everything into the second stack, pop one, then pour everything back so new items go in the right place.

## Why that's slow

Every dequeue moves all n items twice: **O(n)** per dequeue, O(n²) for a long run.

## The key insight

**Never pour back.** Let the second stack (`out_stack`) keep its reversed items. They're already in the order you need: the oldest on top. New items go onto `in_stack` and wait. Only when `out_stack` is completely empty do you pour `in_stack` across, and that pour puts the oldest of the waiting items on top.

Every item is pushed onto `in_stack` once, moved to `out_stack` once, and popped once. That's a constant amount of work **per item**, even though one particular dequeue might move many items. Averaged over the whole run, that's O(1) per operation: an **amortized** O(1).

## The better way, step by step

1. `in_stack = []`, `out_stack = []`.
2. `enqueue(item)`: `in_stack.append(item)`.
3. `dequeue()`:
   1. If `out_stack` is empty, pop everything off `in_stack` and push each onto `out_stack`.
   2. If `out_stack` is still empty, the queue is empty: raise `IndexError`.
   3. Return `out_stack.pop()`.

## Watch it run

[[watch]]

## How fast is it?

- **Time: O(1) amortized** per operation. A single dequeue can be O(n) when it triggers a pour, but each item is poured at most once.
- **Space: O(n)** for n items in the queue.

## Common mistakes

- **Pouring when `out_stack` isn't empty.** That buries older items under newer ones and breaks FIFO.
- **Pouring back after every dequeue.** Correct but O(n) per operation.
- **Returning `None` on empty.** The spec asks for an exception.

## Edge cases to test

- Dequeue on a brand new queue.
- Interleaved enqueues and dequeues, so some items wait in `in_stack` while `out_stack` still has older ones.
""",
    hints=[
        ("Push 1, 2, 3 onto a stack, then pop them all and push each onto a second stack. What order are they in now?",
         "Reversed: 1 is on top of the second stack. Pouring turns LIFO into FIFO."),
        ("After pouring and dequeuing 1, a new item 4 arrives. Where should it go?",
         "Onto the first stack. The second stack still holds 2 and 3, which are older and must come out first."),
        ("When is it safe to pour again?",
         "Only when the second stack is completely empty; otherwise newer items would bury older ones."),
        ("How many times is each item moved over its whole life?",
         "Pushed once, poured once, popped once: constant work per item, so O(1) amortized."),
    ],
    cards=[
        ("Queue with two stacks: when do you pour in_stack into out_stack?",
         "Only when out_stack is empty, on a dequeue."),
        ("Why is the two-stack queue O(1) amortized?",
         "Each item is pushed, poured and popped at most once, so total work is linear in the number of items."),
    ],
    viz=queue_viz,
)


PROBLEMS = [BRACKETS, PARENS, MAXSTACK, QUEUE]
