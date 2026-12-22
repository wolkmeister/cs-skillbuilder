"""Pattern 01: hashing. Four Interview Cake problems."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build"))
from iclib import (problem, Viz, array, table, chips, stack, variables, text)  # noqa: E402

MODULE = {
    "id": "ic-01",
    "title": "Hashing",
    "folder": "dsa/01-hashing",
    "lesson": r"""
# Hashing

A hash map (Python's `dict`) and a hash set (`set`) answer two questions in about the same time no matter how much they hold: *"have I seen this before?"* and *"what did I store under this key?"* That single ability is behind every problem in this module.

## What actually happens inside

When you write `seen.add(80)`, Python runs `hash(80)` to get a big integer, reduces it to a slot number inside an internal array, and stores 80 in that slot. Later, `80 in seen` hashes 80 again, jumps straight to the same slot and looks. No scanning is involved, which is why the lookup costs O(1) on average.

Two different keys can land in the same slot. That's called a **collision**, and Python handles it by probing a few other slots. When the table gets about two-thirds full, Python allocates a bigger array and moves everything over. That move is expensive, but it happens so rarely that adds still average out to O(1). That averaging is called **amortized** cost.

Only **immutable** values can be keys: numbers, strings, tuples of immutable things. A list can't be a key, because if you changed it after storing it, its hash would change and Python could never find it again. When you need a list as a key, convert it to a tuple.

## The core trade

Hashing almost always trades **memory for time**. You spend O(n) extra space on a set or dict, and in return an inner loop that was searching for something disappears. A nested O(n²) solution becomes a single O(n) pass.

## How to spot a hashing problem

- You need a **pair** that adds up to something: store what you've seen, then ask whether the partner is already there.
- You need to **count** things: a dict from item to count.
- You need to know if something is a **duplicate**: a set of what you've seen.
- You need to **group** items that are "the same" in some way: a dict from a fingerprint to the group.
- Your brute force has an **inner loop that searches**. That search can usually become a lookup.

## Templates to keep in your head

```python
# 1. Seen-before, or find-the-partner
seen = set()
for x in items:
    if target - x in seen:      # O(1) average
        return True
    seen.add(x)

# 2. Counting
counts = {}
for x in items:
    counts[x] = counts.get(x, 0) + 1

# 3. First occurrence wins (originals vs copies)
first = {}
for item in items_in_some_order:
    key = fingerprint(item)
    if key in first:
        handle_duplicate(item, first[key])
    else:
        first[key] = item
```

## The order to check before you code

1. What would the brute force be? Say it out loud, even if it's slow.
2. Where does the brute force *search*? Can a set or dict answer that search instantly?
3. What goes in the set or dict, and *when* do you add it? (Adding too early is the classic bug.)
4. What's the space cost, and is that acceptable?

Press **Watch** to see the seen-set template run on a small input.
""",
    "cards": [
        ("What do a set and a dict buy you, and what do they cost?",
         "Average O(1) add and lookup by key. They cost O(n) extra memory."),
        ("Why can't a list be a dict key or a set member?",
         "It's mutable. If it changed after being stored, its hash would change and it could never be found again. Use a tuple instead."),
        ("What does amortized O(1) mean for adding to a dict?",
         "Most adds are O(1). An occasional resize costs O(n), but spread across all the adds the average stays O(1)."),
        ("A brute force has an inner loop that searches the list for a partner value. What's the standard fix?",
         "Keep a set (or dict) of what you've already seen and replace the inner search with one O(1) membership check."),
    ],
}


def primer_viz():
    v = Viz("The seen-set template", "Does any pair in [3, 9, 4, 6] add up to 10?")
    items, seen = [3, 9, 4, 6], set()
    v.frame("We walk the list once. The set starts empty.",
            array("items", items), chips("seen", seen), variables(("target", 10)))
    for i, x in enumerate(items):
        need = 10 - x
        if need in seen:
            v.frame(f"`{x}` needs `{need}`, and `{need}` is already in the set. Found a pair without any inner loop.",
                    array("items", items, ptr={"x": i}, ok=[i, items.index(need)]), chips("seen", seen, ok=[need]),
                    variables(("x", x), ("need", need)))
            break
        v.frame(f"`{x}` needs `{need}`. It isn't in the set yet, so remember `{x}` and move on.",
                array("items", items, ptr={"x": i}, hl=[i]), chips("seen", seen | {x}, hl=[x]),
                variables(("x", x), ("need", need)))
        seen.add(x)
    return v.out()


MODULE["primer_viz"] = primer_viz


# ---------------------------------------------------------------------------
# Inflight Entertainment
# ---------------------------------------------------------------------------

def inflight_viz():
    out = []
    for movies, flight, title in (([80, 30, 50, 60], 110, "A pair exists"),
                                  ([40, 60, 40], 80, "Only the same movie twice would work... or would it?"),
                                  ([60, 20, 90], 120, "No pair exists")):
        v = Viz(title, f"Movies {movies}, flight length {flight}")
        seen = set()
        v.frame("Start with an empty set of movie lengths we've already passed.",
                array("movie_lengths", movies), chips("seen", seen), variables(("flight_length", flight)),
                at="seen = set()")
        found = False
        for i, length in enumerate(movies):
            need = flight - length
            v.frame(f"Look at movie {i}: `{length}` minutes. To fill the flight it needs a partner of `{flight} - {length} = {need}`.",
                    array("movie_lengths", movies, ptr={"i": i}, hl=[i], dim=list(range(i + 1, len(movies)))),
                    chips("seen", seen), variables(("length", length), ("need", need)),
                    at="second_length = flight_length - first_length")
            if need in seen:
                j = movies.index(need)
                v.frame(f"`{need}` is in the set, so an earlier movie has exactly that length. Two different movies fill the flight: return `True`.",
                        array("movie_lengths", movies, ptr={"i": i}, ok=[j, i]),
                        chips("seen", seen, ok=[need]), variables(("length", length), ("need", need)),
                        text(f"{movies[j]} + {length} = {flight}", "ok"),
                        at="return True")
                found = True
                break
            seen.add(length)
            v.frame(f"`{need}` isn't in the set. Add `{length}` *after* the check, so a movie can never pair with itself.",
                    array("movie_lengths", movies, ptr={"i": i}, sel=list(range(i + 1)),
                          dim=list(range(i + 1, len(movies)))),
                    chips("seen", seen, hl=[length]), variables(("length", length), ("need", need)),
                    at="movie_lengths_seen.add(first_length)")
        if not found:
            v.frame("We reached the end without a match, so no two movies fill the flight: return `False`.",
                    array("movie_lengths", movies, bad=list(range(len(movies)))), chips("seen", seen),
                    text("Every movie checked its partner exactly once. That's n lookups, O(n) total.", "bad"),
                    at="return False")
        out.append(v.out())
    return out


INFLIGHT = problem(
    pid="ic-inflight-entertainment",
    title="Inflight Entertainment",
    file="inflight_entertainment.py",
    difficulty="Easy",
    issues=[237, 305, 435, 531, 563, 630],
    func="can_two_movies_fill_flight",
    params="movie_lengths, flight_length",
    statement="""
Users on long flights like to start a second movie right when their first one ends, and they don't want to watch the same movie twice.

Write a function that takes a flight length in minutes and a list of movie lengths in minutes, and returns `True` if there are **two different movies** whose lengths add up **exactly** to the flight length.

Two movies of the same length are fine, as long as they are two separate entries in the list. Optimize for runtime over memory.
""",
    examples=[
        "can_two_movies_fill_flight([30, 50, 60], 80) -> True   (30 + 50)",
        "can_two_movies_fill_flight([50], 100) -> False          (only one movie)",
        "can_two_movies_fill_flight([50, 50], 100) -> True       (two separate movies)",
    ],
    tests=[
        (([30, 50, 60], 80), True),
        (([50], 100), False),
        (([50, 50], 100), True),
        (([20, 40, 90], 100), False),
        (([], 10), False),
        (([40, 60, 40], 80), True),
        (([40, 60], 80), False),
        (([1, 2, 3, 4, 5], 9), True),
        (([10, 20, 30], 60), False),
        (([120, 5, 115], 120), True),
    ],
    solution='''
def can_two_movies_fill_flight(movie_lengths, flight_length):
    movie_lengths_seen = set()
    for first_length in movie_lengths:
        second_length = flight_length - first_length
        if second_length in movie_lengths_seen:
            return True
        movie_lengths_seen.add(first_length)
    return False
''',
    approach="one pass with a set of lengths already seen; for each movie, check whether its partner length is in the set before adding it.",
    complexity="O(n) time, O(n) space",
    teach=r"""
# Inflight Entertainment

## The problem in plain words

You have a list of movie lengths and one number, the flight length. You need to answer one yes/no question: **can I pick two different entries from the list that add up to exactly the flight length?**

"Different entries" is the important part. If the flight is 100 minutes and the list is `[50]`, the answer is `False`, because you'd have to watch the one 50-minute movie twice. If the list is `[50, 50]`, the answer is `True`, because those are two separate movies that happen to be the same length.

## Work an example by hand

Flight is 110 minutes, movies are `[80, 30, 50, 60]`.

- 80 needs a partner of 30. Is there a 30 somewhere else? Yes. Done, the answer is `True`.

That was easy because you could *see* the whole list at once. A computer has to look, and how it looks is the whole problem.

## Start with brute force

The most direct idea: try every pair.

```python
def can_two_movies_fill_flight(movie_lengths, flight_length):
    n = len(movie_lengths)
    for i in range(n):
        for j in range(i + 1, n):          # j starts after i, so i != j
            if movie_lengths[i] + movie_lengths[j] == flight_length:
                return True
    return False
```

This is correct, and you should be able to write it without thinking. Starting `j` at `i + 1` handles the "different movies" rule for free, and it also avoids checking each pair twice.

## Why that's slow

For each of the n movies, the inner loop scans up to n more. That's about n²/2 additions. With 10,000 movies that's 50 million checks. Double the list and the work quadruples. That's **O(n²)** time.

Look closely at what the inner loop is really doing: for a fixed movie `i`, it is **searching** the list for one specific value, `flight_length - movie_lengths[i]`. Searching is the slow part.

## The key insight

You don't need to search for the partner if you can **remember** what you've already passed. A set answers "is this value in here?" in O(1) on average. So walk the list once, and for each movie ask: *"is the length I need already in my set of earlier movies?"*

The second insight is about **timing**. Check the set *before* you add the current movie. That way the set only ever holds movies that come earlier in the list, so a movie can never pair with itself. With `[50]` and a 100-minute flight, you check for 50 in an empty set (no), then add 50, then the list ends: `False`. With `[50, 50]`, the second 50 finds the first one already in the set: `True`.

## The better way, step by step

1. Make an empty set, `movie_lengths_seen`.
2. For each `first_length` in the list:
   1. Work out the partner you'd need: `second_length = flight_length - first_length`.
   2. If `second_length` is already in the set, an **earlier** movie has that length. Return `True`.
   3. Otherwise add `first_length` to the set and keep going.
3. If the loop ends, no pair worked. Return `False`.

## Watch it run

[[watch]]

The second scenario, `[40, 60, 40]` with an 80-minute flight, is the one to study. The first 40 can't pair with itself because 40 isn't in the set yet when it's checked. The second 40 finds the first one and returns `True`.

## How fast is it?

- **Time: O(n).** One pass, and each step does one subtraction, one set lookup and maybe one add, all O(1) on average.
- **Space: O(n).** In the worst case (no pair exists) every length ends up in the set.

That's the classic trade: O(n) extra memory to drop from O(n²) to O(n) time. The problem said to optimize for runtime, so this is the right trade here.

There's a middle option worth knowing: sort the list first (O(n log n)), then walk two pointers in from both ends. That uses O(1) extra space if you're allowed to sort in place. You'll see that technique in the two-pointers module.

## Common mistakes

- **Adding before checking.** If you add `first_length` and then look for `second_length`, the movie `[50]` will find itself and you'll wrongly return `True`.
- **Using a list for "seen".** `x in some_list` scans the list, so you're back to O(n²) without noticing.
- **Returning the pair when the question asks for a bool.** Read what the function must return.
- **Forgetting the empty list and the one-movie list.** Both should return `False`, and the loop above handles them with no special case.

## Edge cases to test

- `[]` and `[50]`: not enough movies.
- `[50, 50]` with 100: duplicates that are allowed.
- `[40, 60]` with 80: the only "pair" would reuse 40.
- A pair at the very start or the very end of the list.
""",
    hints=[
        ("Forget speed for a moment. How would you check every possible pair?",
         "Two nested loops: for each index i, try every j after it. That's correct but O(n²)."),
        ("In the nested version, what is the inner loop actually searching for?",
         "For movie i it's looking for one exact value: flight_length - movie_lengths[i]. Searching is what makes it slow."),
        ("What data structure answers \"have I seen this value?\" in O(1)?",
         "A set. Walk the list once and keep a set of the lengths you've already passed."),
        ("When should you add the current movie to the set: before or after you look for its partner?",
         "After. Checking first means the set only holds earlier movies, so a movie can never pair with itself."),
    ],
    cards=[
        ("Inflight Entertainment: what's the O(n) idea?",
         "One pass with a set of earlier lengths. For each movie, check whether flight_length - length is already in the set, then add the movie."),
        ("Inflight Entertainment: why check the set before adding the current movie?",
         "So the set only contains earlier movies and a single movie can't be used twice."),
    ],
    viz=inflight_viz,
)


# ---------------------------------------------------------------------------
# Permutation Palindrome
# ---------------------------------------------------------------------------

def palindrome_viz():
    out = []
    for word in ("civic", "ivicc", "civil"):
        v = Viz(f'"{word}"', f'Can some rearrangement of "{word}" be a palindrome?')
        odd = set()
        chars = list(word)
        v.frame("Keep a set of characters that have shown up an **odd** number of times so far. It starts empty.",
                array("input", chars), chips("unpaired_characters", odd), at="unpaired_characters = set()")
        for i, ch in enumerate(chars):
            if ch in odd:
                odd.remove(ch)
                v.frame(f"`{ch}` was waiting for a partner and just found one. A matched pair can sit on opposite ends of a palindrome, so remove `{ch}` from the set.",
                        array("input", chars, ptr={"i": i}, ok=[i], dim=list(range(i + 1, len(chars)))),
                        chips("unpaired_characters", odd), variables(("char", ch), ("count so far", "even")),
                        at="unpaired_characters.remove(char)")
            else:
                odd.add(ch)
                v.frame(f"`{ch}` now has an odd count. Add it to the set until a partner shows up.",
                        array("input", chars, ptr={"i": i}, hl=[i], dim=list(range(i + 1, len(chars)))),
                        chips("unpaired_characters", odd, hl=[ch]), variables(("char", ch), ("count so far", "odd")),
                        at="unpaired_characters.add(char)")
        good = len(odd) <= 1
        msg = (f"Done. {len(odd)} unpaired character{'s' if len(odd) != 1 else ''} left. A palindrome can have at most one (it goes in the middle), so return `{good}`.")
        v.frame(msg, array("input", chars, ok=list(range(len(chars))) if good else None,
                           bad=None if good else [i for i, c in enumerate(chars) if c in odd]),
                chips("unpaired_characters", odd, ok=list(odd) if good else None, bad=None if good else list(odd)),
                text("At most one unpaired character: yes" if good else "More than one unpaired character: no", "ok" if good else "bad"),
                at="return len(unpaired_characters) <= 1")
        out.append(v.out())
    return out


PALINDROME = problem(
    pid="ic-permutation-palindrome",
    title="Permutation Palindrome",
    file="permutation_palindrome.py",
    difficulty="Easy",
    issues=[299, 429, 525, 557, 589],
    func="has_palindrome_permutation",
    params="the_string",
    statement="""
Write a function that checks whether **any rearrangement** (permutation) of an input string is a palindrome.

You can assume the input is lowercase letters only. You don't need to find the palindrome, only say whether one exists.
""",
    examples=[
        'has_palindrome_permutation("civic") -> True',
        'has_palindrome_permutation("ivicc") -> True    ("civic")',
        'has_palindrome_permutation("civil") -> False',
        'has_palindrome_permutation("livci") -> False',
    ],
    tests=[
        (("civic",), True),
        (("ivicc",), True),
        (("civil",), False),
        (("livci",), False),
        (("",), True),
        (("a",), True),
        (("ab",), False),
        (("aabb",), True),
        (("aabbc",), True),
        (("aabbcd",), False),
        (("abcabcabc",), False),
    ],
    solution='''
def has_palindrome_permutation(the_string):
    unpaired_characters = set()
    for char in the_string:
        if char in unpaired_characters:
            unpaired_characters.remove(char)
        else:
            unpaired_characters.add(char)
    return len(unpaired_characters) <= 1
''',
    approach="track characters with an odd count in a set, adding on odd and removing on even; a palindrome allows at most one leftover.",
    complexity="O(n) time, O(k) space for k distinct characters",
    teach=r"""
# Permutation Palindrome

## The problem in plain words

A palindrome reads the same forwards and backwards: `civic`, `level`, `abba`. The question isn't whether the string *is* a palindrome. It's whether you could **shuffle its letters** into one. `ivicc` isn't a palindrome, but it shuffles into `civic`, so the answer is `True`.

## Work an example by hand

Think about how a palindrome is built. Fold `civic` in half:

```
c i v i c
↑ ↑ ↑ ↑ ↑
1 2 3 2 1
```

Every letter on the left half has a twin on the right half. The only letter allowed to have no twin is the one in the very middle, and that only exists when the length is odd.

So for any palindrome:

- every character appears an **even** number of times, **except**
- **at most one** character may appear an odd number of times (it sits in the middle).

Check `civil`: c×2, i×2, v×1, l×1. Two characters with odd counts, and only one middle seat. `False`.

## Start with brute force

Generate every permutation and test each one:

```python
from itertools import permutations

def has_palindrome_permutation(the_string):
    for p in permutations(the_string):
        if list(p) == list(reversed(p)):
            return True
    return False
```

## Why that's slow

A string of length n has n! permutations. For 12 characters that's 479 million strings, each taking O(n) to check. This is **O(n! · n)**, which is hopeless for anything but tiny inputs.

The brute force does far more work than the question needs, because the question only depends on **how many times each letter appears**, and counting is cheap.

## The key insight

You only care whether each count is **odd or even**. Here's a neat way to track that with a set:

- The first time you see a letter, its count is 1 (odd): **add** it.
- The second time, its count is 2 (even): **remove** it.
- The third time, odd again: add it back.

At the end, the set holds exactly the letters with odd counts. If the set has 0 or 1 letters, a palindrome is possible.

You could also use a dict of counts and then count how many are odd. That's equally correct. The set version is just a little tighter.

## The better way, step by step

1. Make an empty set, `unpaired_characters`.
2. For each character:
   - If it's already in the set, it just found its partner. Remove it.
   - Otherwise add it. It's waiting for a partner.
3. Return `len(unpaired_characters) <= 1`.

## Watch it run

[[watch]]

Compare `civic` (one leftover, the `v`) with `civil` (two leftovers, `v` and `l`).

## How fast is it?

- **Time: O(n).** One pass, constant work per character.
- **Space: O(k)**, where k is the number of distinct characters. For lowercase letters that's at most 26, so you could even call it O(1).

## Common mistakes

- **Checking whether the input itself is a palindrome.** Reread the question: any rearrangement counts.
- **Requiring every count to be even.** That rejects `civic`, which is a real palindrome. One odd count is allowed.
- **Forgetting the empty string.** It has zero unpaired characters, and the empty string reads the same both ways, so it's `True`.

## Edge cases to test

- `""` and `"a"`: both `True`.
- `"ab"`: two leftovers, `False`.
- `"aabbc"`: one leftover in the middle, `True`.
""",
    hints=[
        ("Does the order of the letters matter for this question at all?",
         "No. You're allowed to rearrange, so the only thing that matters is how many of each letter you have."),
        ("Picture a palindrome folded in half. What has to be true about each letter's count?",
         "Each letter needs a twin on the other side, so counts are even, except one letter may sit alone in the middle."),
        ("Can you track 'odd or even' per letter without storing full counts?",
         "Yes: a set. Add a letter when you see it, remove it when you see it again. What's left has odd counts."),
        ("What's the final test on that set?",
         "len(set) <= 1. Zero or one unpaired letter is fine; two or more can't all fit in the middle."),
    ],
    cards=[
        ("Permutation Palindrome: the rule about character counts?",
         "At most one character may have an odd count; every other count must be even."),
        ("Permutation Palindrome: how does a set track odd counts?",
         "Add a character on first sight, remove it on the next, toggle each time. Leftovers are the odd-count characters."),
    ],
    viz=palindrome_viz,
)


# ---------------------------------------------------------------------------
# Word Cloud Data
# ---------------------------------------------------------------------------

def _wc_is_letter(s, i):
    ch = s[i]
    if ch.isalpha():
        return True
    if ch in "'-" and 0 < i < len(s) - 1 and s[i - 1].isalpha() and s[i + 1].isalpha():
        return True
    return False


def wordcloud_viz():
    sentence = "Add milk, then add Bill's eggs."
    v = Viz("Splitting and counting", f'"{sentence}"')
    chars = list(sentence)
    counts, cur = {}, []
    v.frame("Walk the sentence one character at a time. `current_word` collects letters; `word_to_count` holds the tallies.",
            array("text", chars, idx=False), variables(("current_word", "")), table("word_to_count", counts, cols=["word", "count"]),
            at="word_to_count = {}")
    for i, ch in enumerate(chars):
        if _wc_is_letter(sentence, i):
            cur.append(ch.lower())
            special = ch in "'-"
            if special or len(cur) == 1:
                cap = (f"`{ch}` sits between two letters, so it belongs to the word: keep it." if special
                       else f"`{ch}` is a letter, so a new word starts here. Lowercase it and keep collecting until a separator.")
                v.frame(cap, array("text", chars, idx=False, ptr={"i": i}, hl=[i], dim=list(range(i + 1, len(chars)))),
                        variables(("current_word", "".join(cur))), table("word_to_count", counts, cols=["word", "count"]),
                        at="current_word.append(char.lower())")
        else:
            if cur:
                w = "".join(cur)
                counts[w] = counts.get(w, 0) + 1
                v.frame(f"`{ch if ch != ' ' else 'space'}` ends a word. Count `{w}`: it's now {counts[w]}. Then clear `current_word`.",
                        array("text", chars, idx=False, ptr={"i": i}, sel=[i], dim=list(range(i + 1, len(chars)))),
                        variables(("current_word", "")), table("word_to_count", counts, hl=[w], cols=["word", "count"]),
                        at="add_word(word_to_count, current_word)")
                cur = []
            elif ch != " ":
                v.frame(f"`{ch}` is punctuation right after a word ended. There's nothing to flush, so skip it.",
                        array("text", chars, idx=False, ptr={"i": i}, dim=list(range(i + 1, len(chars)))),
                        variables(("current_word", "")), table("word_to_count", counts, cols=["word", "count"]))
    v.frame("Every word got flushed when a separator closed it. Note that `Add` and `add` were counted together because we lowercased.",
            array("text", chars, idx=False), table("word_to_count", counts, ok=["add"], cols=["word", "count"]),
            at="return word_to_count")
    return v.out()


WORDCLOUD = problem(
    pid="ic-word-cloud-data",
    title="Word Cloud Data",
    file="word_cloud_data.py",
    difficulty="Medium",
    issues=[242, 310, 440, 536, 568, 635],
    func="word_counts",
    params="text",
    statement="""
You want to build a word cloud: an image where each word's size shows how often it appears in some text.

Write a function that takes a string of text and returns a dict mapping each word to the number of times it appears.

- Ignore case: `Add` and `add` are the same word, stored lowercase.
- Punctuation and spaces separate words and are never part of them.
- An apostrophe or a hyphen that sits **between two letters** is part of the word: `bill's`, `mille-feuille`.
""",
    examples=[
        'word_counts("Add milk and eggs, then add flour.") -> {"add": 2, "milk": 1, "and": 1, "eggs": 1, "then": 1, "flour": 1}',
        'word_counts("Bill\'s mille-feuille!") -> {"bill\'s": 1, "mille-feuille": 1}',
    ],
    tests=[
        (("Add milk and eggs, then add flour and sugar.",),
         {"add": 2, "milk": 1, "and": 2, "eggs": 1, "then": 1, "flour": 1, "sugar": 1}),
        (("We came, we saw, we ate Bill's mille-feuille cake.",),
         {"we": 3, "came": 1, "saw": 1, "ate": 1, "bill's": 1, "mille-feuille": 1, "cake": 1}),
        (("",), {}),
        (("...!!!",), {}),
        (("Hello",), {"hello": 1}),
        (("  spaced   out  ",), {"spaced": 1, "out": 1}),
        (("It's a well-known fact - really.",), {"it's": 1, "a": 1, "well-known": 1, "fact": 1, "really": 1}),
        (("'quoted' words",), {"quoted": 1, "words": 1}),
        (("Cake? CAKE! cake.",), {"cake": 3}),
    ],
    solution='''
def add_word(word_to_count, letters):
    word = "".join(letters)
    word_to_count[word] = word_to_count.get(word, 0) + 1


def is_word_char(text, i):
    char = text[i]
    if char.isalpha():
        return True
    inside = 0 < i < len(text) - 1
    return char in "'-" and inside and text[i - 1].isalpha() and text[i + 1].isalpha()


def word_counts(text):
    word_to_count = {}
    current_word = []
    for i, char in enumerate(text):
        if is_word_char(text, i):
            current_word.append(char.lower())
        elif current_word:
            add_word(word_to_count, current_word)
            current_word = []
    if current_word:
        add_word(word_to_count, current_word)
    return word_to_count
''',
    approach="scan characters once, building the current word and flushing it into a count dict at each separator; keep ' and - only between letters.",
    complexity="O(n) time, O(n) space",
    teach=r"""
# Word Cloud Data

## The problem in plain words

Turn a sentence into a tally: how many times does each word appear? Two things make it more than a one-liner:

1. **Splitting** the text into words correctly, when the text has commas, periods, exclamation marks and odd spacing.
2. **Counting** each word, treating `Cake` and `cake` as the same word.

Counting is the hashing part, and it's the easy part. Splitting is where the bugs live.

## Work an example by hand

`"Add milk, then add Bill's eggs."`

- `Add` → `add`, count 1
- `milk` (the comma ends it) → count 1
- `then` → 1
- `add` → now 2
- `Bill's`: the apostrophe has a letter on each side, so it stays → `bill's`, 1
- `eggs` (the period ends it) → 1

## Start with brute force

The tempting shortcut is `text.split()`:

```python
def word_counts(text):
    counts = {}
    for w in text.lower().split():
        counts[w] = counts.get(w, 0) + 1
    return counts
```

It counts correctly, but it splits badly. `"milk,"` and `"eggs."` keep their punctuation, so `"eggs."` and `"eggs"` would be two different words. You could try stripping punctuation off each piece, but then `"well - known"` versus `"well-known"` and quotes like `'quoted'` turn into a pile of special cases.

## Why that falls short

This one isn't about Big-O; `split()` is already O(n). The problem is **correctness**. The rules about what counts as part of a word depend on the character *and its neighbors*, and `split()` only knows about spaces.

## The key insight

Make **one pass, character by character**, and decide for each character: *"is this part of a word?"*

- A letter: yes.
- An apostrophe or hyphen **with a letter on both sides**: yes.
- Anything else: no, and if a word was being built, that word just **ended**.

While you're inside a word, append characters to a buffer. When a word ends, flush the buffer into the dict. The dict does the counting in O(1) per word.

## The better way, step by step

1. `word_to_count = {}` and `current_word = []` (a list of characters is cheap to append to).
2. For each index `i`:
   1. If `text[i]` is a word character (by the rules above), append its lowercase form.
   2. Otherwise, if `current_word` is non-empty, join it, add 1 to its count, and reset it.
3. **After the loop**, flush whatever is still in `current_word`. Text that ends without punctuation (`"Hello"`) would lose its last word otherwise.
4. Return the dict.

Splitting the "is this a word character" test into its own small function keeps the main loop readable and lets you test the rule on its own.

## Watch it run

[[watch]]

Watch the moment the apostrophe in `Bill's` is checked: its neighbors are `l` and `s`, so it stays.

## How fast is it?

- **Time: O(n).** Each character is examined once, and each flush is a dict update. Joining characters costs O(length of the word), and all words together add up to at most n.
- **Space: O(n)** for the dict and the buffer.

## Common mistakes

- **Forgetting the final flush.** The most common bug in this problem. Test with text that ends in a letter.
- **Building the word with `+=` on a string.** Python strings are immutable, so each `+=` copies the whole word. A list plus one `"".join()` at the end is the standard fix.
- **Letting a leading or trailing apostrophe in.** `'quoted'` should count `quoted`, so an apostrophe needs letters on *both* sides.
- **Forgetting to lowercase.**

## Edge cases to test

- `""` and `"...!!!"`: no words, `{}`.
- Multiple spaces in a row.
- A word at the very end with no punctuation after it.
- Hyphens used as dashes: `"fact - really"` (spaces around the hyphen, so it's a separator).
""",
    hints=[
        ("Which half of this problem is the hard half: counting the words or finding them?",
         "Finding them. Counting is a dict with counts[w] = counts.get(w, 0) + 1. Splitting correctly is where the edge cases live."),
        ("What goes wrong with text.split()?",
         "It only splits on whitespace, so punctuation sticks to words: 'eggs.' and 'eggs' would count separately."),
        ("Can you decide, one character at a time, whether a character belongs to a word?",
         "Yes. Letters do. An apostrophe or hyphen does only when there's a letter on both sides. Everything else is a separator."),
        ("You flush the current word when you hit a separator. What about the very last word?",
         "If the text ends inside a word, no separator comes. Flush once more after the loop."),
    ],
    cards=[
        ("Word Cloud Data: the classic bug?",
         "Forgetting to flush the last word after the loop when the text doesn't end with punctuation."),
        ("Why build a word in a list and join it, instead of using += on a string?",
         "Strings are immutable, so += copies the whole word each time. Appending to a list and joining once is linear."),
    ],
    viz=wordcloud_viz,
)


# ---------------------------------------------------------------------------
# Find Duplicate Files
# ---------------------------------------------------------------------------

DRIVE = {
    "home": {
        "notes.txt": "buy cake",
        "pics": {"cat.jpg": "<cat>", "cat (1).jpg": "<cat>"},
    },
    "backup": {"notes.txt": "buy cake", "old.txt": "hello"},
}
DRIVE_TIMES = {"/home/notes.txt": 10, "/home/pics/cat.jpg": 3, "/home/pics/cat (1).jpg": 7,
               "/backup/notes.txt": 15, "/backup/old.txt": 1}


def dup_viz():
    v = Viz("Walking a small drive", "Two folders, five files, two sets of copies")
    todo = [("", DRIVE)]
    first = {}
    pairs = []

    def todo_view():
        return [p or "/" for p, _ in todo]

    v.frame("Put the root folder on a stack of places to visit. We'll walk the drive without recursion.",
            stack("folders and files to visit", todo_view(), hl_top=True), table("first_seen (fingerprint → path, time)", {}),
            at="stack = [(\"\", root)]")
    while todo:
        path, node = todo.pop()
        if isinstance(node, dict):
            for name, child in node.items():
                todo.append((f"{path}/{name}", child))
            v.frame(f"`{path or '/'}` is a folder. Push everything inside it onto the stack.",
                    stack("folders and files to visit", todo_view(), hl_top=True),
                    table("first_seen (fingerprint → path, time)", {k: f"{p} @ {t}" for k, (p, t) in first.items()}),
                    variables(("visiting", path or "/")),
                    at="for name, child in node.items():")
            continue
        fp = f'h("{node}")'
        t = DRIVE_TIMES[path]
        view = lambda hl=None, ok=None: table("first_seen (fingerprint → path, time)",
                                              {k: f"{p} @ {tt}" for k, (p, tt) in first.items()}, hl=hl, ok=ok)
        if fp not in first:
            first[fp] = (path, t)
            v.frame(f"`{path}` is a file. Its fingerprint is new, so remember this path and its time.",
                    stack("folders and files to visit", todo_view()), view(hl=[fp]),
                    variables(("file", path), ("modified", t)), chips("copies found", [f"{d} ← {o}" for d, o in pairs], keep_order=True),
                    at="files_seen_already[file_hash] = (path, modified_time)")
        else:
            old_path, old_t = first[fp]
            if t > old_t:
                pairs.append((path, old_path))
                cap = f"Same fingerprint as `{old_path}`. This one was edited later (time {t} > {old_t}), so it's the copy."
            else:
                pairs.append((old_path, path))
                first[fp] = (path, t)
                cap = f"Same fingerprint as `{old_path}`, but this one is older (time {t} < {old_t}). The earlier entry was the copy; this file becomes the original."
            v.frame(cap, stack("folders and files to visit", todo_view()), view(ok=[fp]),
                    variables(("file", path), ("modified", t)),
                    chips("copies found", [f"{d} ← {o}" for d, o in pairs], ok=[f"{pairs[-1][0]} ← {pairs[-1][1]}"], keep_order=True),
                    at="duplicates.append")
    v.frame("The stack is empty, so every file was visited once. Sort the pairs for a stable answer.",
            stack("folders and files to visit", []), table("first_seen (fingerprint → path, time)",
                                                           {k: f"{p} @ {tt}" for k, (p, tt) in first.items()}),
            chips("copies found", [f"{d} ← {o}" for d, o in sorted(pairs)], ok=[f"{d} ← {o}" for d, o in pairs], keep_order=True),
            at="return sorted(duplicates)")
    return v.out()


DUPFILES = problem(
    pid="ic-find-duplicate-files",
    title="Find Duplicate Files",
    file="find_duplicate_files.py",
    difficulty="Medium",
    issues=[221, 421, 517, 549, 581, 614],
    func="find_duplicate_files",
    params="root, modified",
    statement="""
Your computer has filled up with copies of files. Write a function that walks the whole drive and finds every duplicate.

So this runs anywhere, the drive is given as nested dicts: a **dict is a folder** (names map to children) and a **string is a file** (the string is the file's contents). A second dict, `modified`, maps each file's full path (like `"/home/notes.txt"`) to its last-modified time.

Two files are duplicates when their contents are identical. In each group of identical files, the one with the **earliest** modified time is the original and every other one is a copy.

Return a **sorted** list of `(copy_path, original_path)` tuples.
""",
    examples=[
        'root = {"a.txt": "hi", "b.txt": "hi"}, modified = {"/a.txt": 2, "/b.txt": 1}',
        '  -> [("/a.txt", "/b.txt")]    (b.txt is older, so a.txt is the copy)',
    ],
    tests=[
        (({"a.txt": "hi", "b.txt": "hi", "c.txt": "yo"}, {"/a.txt": 2, "/b.txt": 1, "/c.txt": 3}),
         [("/a.txt", "/b.txt")]),
        (({"x": "1", "y": "1", "z": "1"}, {"/x": 5, "/y": 3, "/z": 9}),
         [("/x", "/y"), ("/z", "/y")]),
        (({"only": "a"}, {"/only": 1}), []),
        (({}, {}), []),
        ((DRIVE, DRIVE_TIMES),
         [("/backup/notes.txt", "/home/notes.txt"), ("/home/pics/cat (1).jpg", "/home/pics/cat.jpg")]),
        (({"d1": {"d2": {"deep.txt": "same"}}, "top.txt": "same"}, {"/d1/d2/deep.txt": 1, "/top.txt": 2}),
         [("/top.txt", "/d1/d2/deep.txt")]),
        (({"a": "x", "b": "y", "c": "x", "d": "y"}, {"/a": 4, "/b": 1, "/c": 2, "/d": 3}),
         [("/a", "/c"), ("/d", "/b")]),
    ],
    solution='''
import hashlib


def fingerprint(contents):
    # Real files can be huge, so a real version hashes a few sample chunks.
    # Here the contents are short strings, so hash all of it.
    return hashlib.sha256(contents.encode()).hexdigest()


def find_duplicate_files(root, modified):
    files_seen_already = {}
    duplicates = []
    stack = [("", root)]
    while stack:
        path, node = stack.pop()
        if isinstance(node, dict):
            for name, child in node.items():
                stack.append((path + "/" + name, child))
            continue
        modified_time = modified[path]
        file_hash = fingerprint(node)
        if file_hash not in files_seen_already:
            files_seen_already[file_hash] = (path, modified_time)
            continue
        seen_path, seen_time = files_seen_already[file_hash]
        if modified_time > seen_time:
            duplicates.append((path, seen_path))
        else:
            duplicates.append((seen_path, path))
            files_seen_already[file_hash] = (path, modified_time)
    return sorted(duplicates)
''',
    approach="walk the folder tree with an explicit stack; map each content fingerprint to the oldest file seen so far, and record the newer one of each match as the copy.",
    complexity="O(n) time over all files (plus hashing their contents and sorting the result), O(n) space",
    teach=r"""
# Find Duplicate Files

## The problem in plain words

You have a drive full of folders. Somewhere in it, the same file exists more than once. For every file that's a copy, report it next to its original. The **original** is the oldest one, judged by last-modified time.

There are really two jobs:

1. **Visit every file** in a tree of folders.
2. **Notice when two files have the same contents**, and decide which one is older.

Job 2 is the hashing part. Job 1 is a tree walk, which you'll see again in the trees and graphs modules.

## Work an example by hand

```
/home/notes.txt        "buy cake"   time 10
/home/pics/cat.jpg     "<cat>"      time 3
/home/pics/cat (1).jpg "<cat>"      time 7
/backup/notes.txt      "buy cake"   time 15
/backup/old.txt        "hello"      time 1
```

- The two `notes.txt` files match. Time 10 is older than 15, so `/backup/notes.txt` is the copy.
- The two cat pictures match. Time 3 is older than 7, so `cat (1).jpg` is the copy.
- `old.txt` matches nothing.

## Start with brute force

Collect every file, then compare every pair of files' contents:

```python
files = all_files(root)                 # list of (path, contents)
for i in range(len(files)):
    for j in range(i + 1, len(files)):
        if files[i][1] == files[j][1]:  # compare whole contents
            ...
```

## Why that's slow

There are n²/2 pairs, and comparing two files can mean reading both of them in full. On a real drive with 100,000 files of a few megabytes each, that's billions of comparisons, each touching megabytes. **O(n²)** comparisons is the core problem.

## The key insight

Same contents means **same fingerprint**. Compute a short fingerprint (a hash) of each file once, then use a dict from fingerprint to *the oldest file seen with that fingerprint so far*. Every new file needs just one O(1) lookup to learn whether its contents have been seen before. The n² pair comparisons disappear.

When a fingerprint matches, compare times:

- If the new file is **newer**, it's the copy. The dict keeps the old entry.
- If the new file is **older**, the earlier entry was actually the copy. Record that, and replace the dict entry with this older file, because it's now the best "original" for any later matches.

## Walking the folders

A folder can contain folders, so the drive is a tree. Instead of recursion, use an explicit **stack**: start with the root, pop an item, and if it's a folder push its children; if it's a file, process it. This never hits Python's recursion limit on deep folder structures, which is a real concern on actual drives.

## The better way, step by step

1. `files_seen_already = {}`, `duplicates = []`, `stack = [("", root)]`.
2. While the stack isn't empty, pop `(path, node)`.
   - If `node` is a dict (a folder): push `(path + "/" + name, child)` for every child. Continue.
   - Otherwise it's a file: compute its fingerprint and look it up.
     - Not found: store `(path, modified_time)`.
     - Found and this file is newer: append `(path, seen_path)`.
     - Found and this file is older: append `(seen_path, path)` and store this file instead.
3. Return `sorted(duplicates)`.

## Watch it run

[[watch]]

## A note on real fingerprints

On a real drive you wouldn't hash a whole 4 GB video; that's slow. A practical trick is to hash the file size plus a few sample chunks (the start, the middle and the end). Different files almost never collide on that, and you can do a full byte-by-byte check only on the rare matches. Saying this out loud in an interview scores points.

## How fast is it?

- **Time: O(n)** dict operations for n files, plus the cost of reading each file once to fingerprint it, plus O(d log d) to sort d duplicates.
- **Space: O(n)** for the dict and the stack.

## Common mistakes

- **Assuming the first file you visit is the original.** Walk order has nothing to do with age. Always compare times.
- **Forgetting to update the dict when an older file shows up.** If three copies exist, the third must be compared against the true oldest.
- **Using recursion on a deep tree** in a language with a recursion limit. The stack version avoids it.

## Edge cases to test

- An empty drive, and a drive with one file.
- Three or more identical files.
- The oldest copy visited last.
- Files nested several folders deep.
""",
    hints=[
        ("Two separate jobs hide in this problem. What are they?",
         "Visiting every file in a tree of folders, and spotting files with identical contents."),
        ("How can you visit every file without recursion?",
         "Keep a stack of (path, node). Pop one; if it's a folder push its children, if it's a file process it."),
        ("Comparing every pair of files is O(n²). What can you store so each file needs only one check?",
         "A dict from a fingerprint (hash) of the contents to the oldest file seen with those contents."),
        ("A fingerprint matches. How do you decide which file is the copy?",
         "Compare modified times. The newer one is the copy. If the new file is older, it becomes the stored original."),
    ],
    cards=[
        ("Find Duplicate Files: what does the dict map?",
         "A content fingerprint to the oldest (path, time) seen with that fingerprint so far."),
        ("Why walk a folder tree with an explicit stack instead of recursion?",
         "Deep folders can exceed the recursion limit. A stack does the same depth-first walk with no limit."),
        ("How do you fingerprint huge files cheaply?",
         "Hash the size plus a few sample chunks; confirm the rare matches with a full comparison."),
    ],
    viz=dup_viz,
)


PROBLEMS = [INFLIGHT, PALINDROME, WORDCLOUD, DUPFILES]
