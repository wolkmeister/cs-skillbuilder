# Problem: Contains Duplicate (LeetCode #217, easy)
# Approach: iterate nums with running set dupes, check if n in dupes, if so return true, add n to set, when nums fully iterated return false
# Complexity: O(n) time, O(n) space
#
# Given a list of integers, return True if any value appears at least twice,
# and False if every value is distinct.
#
# Examples:
#   contains_duplicate([1, 2, 3, 1]) -> True
#   contains_duplicate([1, 2, 3, 4]) -> False


def contains_duplicate(nums):
    dupes = set()
    for n in nums:
        if n in dupes:
            return True
        dupes.add(n)
    return False


# ---- Tests -----------------------------------------------------------------
# Ctrl+Enter runs these. Add your own cases to TESTS as (args, expected).
TESTS = [
    (([1, 2, 3, 1],), True),
    (([1, 2, 3, 4],), False),
    (([],), False),
    (([7],), False),
    (([1, 1, 1, 3, 3, 4, 3, 2, 4, 2],), True),
    (([-1, 0, 1, -1],), True),
]


def _call(args):
    return contains_duplicate(*args)


def _same(got, want, args):
    try:
        return got == want
    except Exception:
        return False


def _show(args):
    s = ", ".join(repr(a) for a in args)
    return s if len(s) <= 70 else s[:67] + "..."


def _short(x):
    r = repr(x)
    return r if len(r) <= 110 else r[:107] + "..."


if __name__ == "__main__":
    import copy
    import traceback
    passed = 0
    for args, want in TESTS:
        try:
            got = _call(copy.deepcopy(args))
            ok, err = bool(_same(got, want, args)), None
        except Exception as e:
            frames = traceback.extract_tb(e.__traceback__)
            here = [f for f in frames if f.filename == frames[0].filename]
            ok, err = False, f"{type(e).__name__} on line {here[-1].lineno}: {e}"
        passed += ok
        call = f"contains_duplicate({_show(args)})"
        if err:
            print(f"ERROR {call}\n      {err}")
        elif ok:
            print(f"PASS  {call} -> {_short(got)}")
        else:
            print(f"FAIL  {call} -> {_short(got)}\n      expected {_short(want)}")
    print(f"Passed {passed}/{len(TESTS)}")


# ---- Attempt log ----
# 1. 2026-12-21 18:40  worked through it with the Claude coach (2 messages)
# 2. 2026-12-21 18:46  6/6 tests  "sol1 used set instead of dict"
#      4 runs since the last checkpoint
