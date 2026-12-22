# Problem: Two Sum (LeetCode #1, easy)
# Approach: As we iterate the list, we store in diffs{} the difference between the target and n as our key and the index as our value, we check if each n is in diffs{}, when found we return the current index and the stored index value.
# Complexity: O(n) time, O(n) space
#
# Given a list of numbers and a target, return the indices of the two numbers
# that add up to the target. Exactly one answer exists, and you can't use the
# same element twice. Return the two indices in either order.
#
# Examples:
#   two_sum([2, 7, 11, 15], 9) -> [0, 1]
#   two_sum([3, 2, 4], 6) -> [1, 2]


def two_sum(nums, target):
    diffs = {}
    for i, n, in enumerate(nums):
        diff = target - n
        if n in diffs:
            return [i , diffs[n]]
        else:
            diffs[diff] = i



# ---- Tests -----------------------------------------------------------------
# Ctrl+Enter runs these. Add your own cases to TESTS as (args, expected).
TESTS = [
    (([1, 2, 3,], 5), [1, 2]),
    (([3, 2, 4], 6), [1, 2]),
    (([3, 3], 6), [0, 1]),
    (([3, 9, 1, 8], 10), [1, 2]),
    (([-3, 4, 3, 90], 0), [0, 2]),
    (([5, 75, 25], 100), [1, 2]),
]


def _call(args):
    return two_sum(*args)


def _same(got, want, args):
    try:
        return sorted(got) == sorted(want)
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
        call = f"two_sum({_show(args)})"
        if err:
            print(f"ERROR {call}\n      {err}")
        elif ok:
            print(f"PASS  {call} -> {_short(got)}")
        else:
            print(f"FAIL  {call} -> {_short(got)}\n      expected {_short(want)}")
    print(f"Passed {passed}/{len(TESTS)}")


# ---- Attempt log ----
# 1. 2026-12-17 04:31  asked Claude  "Ok I dont see the issue on line 13 here"
# 2. 2026-12-17 04:40  passed  "sol 1"
#      6 runs since the last checkpoint, errors along the way:
#        - SyntaxError: '[' was never closed
#        - TypeError: unhashable type: 'list'
# 3. 2026-12-17 04:50  passed  "sol2 cleaned up"
# 4. 2026-12-21 16:44  asked Claude  "Hint 1: nudge"
# 5. 2026-12-21 16:50  asked Claude  "Hint 2: pattern"
# 6. 2026-12-21 16:50  asked Claude  "n?"
# 7. 2026-12-21 16:51  asked Claude  "not diffs?"
# 8. 2026-12-21 16:51  asked Claude  "diff doesnt it?"
# 9. 2026-12-21 16:52  asked Claude  "n"
# 10. 2026-12-21 16:54  asked Claude  "Oh I get it now. I had to recall the last one for the diff in the diff to matte…"
# 11. 2026-12-21 16:55  asked Claude  "hows my approach and complexity now"
# 12. 2026-12-21 17:01  asked Claude  "I am having trouble elegantly and concisely explaining it need a structure I ca…"
# 13. 2026-12-21 17:04  asked Claude  "hows that and how can i improve my approach comment"
# 14. 2026-12-21 17:09  asked Claude  "now almost moving to sudo code but i tried your structure, better or how to imp…"
# 15. 2026-12-21 17:10  asked Claude  "now check"
# 16. 2026-12-21 17:11  asked Claude  "it means the difference has been found already therefore the value there is one…"
# 17. 2026-12-21 17:11  asked Claude  "We have seen that difference before"
# 18. 2026-12-21 17:12  asked Claude  "the current index which where the current n is in the list, and the index where…"
# 19. 2026-12-21 17:16  asked Claude  "As we iterate the list, we store in the difference between n and the target as …"
# 20. 2026-12-21 17:17  asked Claude  "As we iterate the list, we store in the difference between n and the target as …"
# 21. 2026-12-21 17:18  asked Claude  "it reads as n minus target but im not sure"
# 22. 2026-12-21 17:19  asked Claude  "As we iterate the list, we store in the difference between the target and n as …"
# 23. 2026-12-21 17:20  asked Claude  "As we iterate the list, we store in the difference between the target and n as …"
# 24. 2026-12-21 17:21  asked Claude  "As we iterate the list, we store in diffs{} the difference between the target a…"
# 25. 2026-12-21 17:23  asked Claude  "as we iterate the list?"
# 26. 2026-12-21 17:24  asked Claude  "key lookups in hashmaps average to O(1) time, if it scanned a list instead we'd…"
# 27. 2026-12-21 17:25  asked Claude  "In the worst case it would hold n entries, which would take up O(2n) space or O…"
# 28. 2026-12-21 17:28  asked Claude  "no actually. in my worst case I have n-1 entries in the diffs dict"
# 29. 2026-12-21 17:29  asked Claude  "It doesnt change it, its a summed constant and also drops off"
# 30. 2026-12-21 17:31  asked Claude  "because we'd catch it having already been entered. for any even target where on…"
# 31. 2026-12-21 17:35  asked Claude  "after the first pass diffs would store {3:0}, the if would check if nums[1] is …"
# 32. 2026-12-21 17:38  asked Claude  "first pass diffs = {7:0}, second pass checks if nums[1] or 7 is a key in diffs,…"
# 33. 2026-12-21 17:38  asked Claude  "i think it does, does it?"
# 34. 2026-12-21 17:39  asked Claude  "its one sentence but the part: we store in diffs{} the difference between the t…"
# 35. 2026-12-21 17:39  asked Claude  "Walk-through"
# 36. 2026-12-21 17:40  asked Claude  "Hint 3: key step"
# 37. 2026-12-21 17:41  6/6 tests  "soln 1"
#      10 runs since the last checkpoint, errors along the way:
#        - IndentationError: expected an indented block after 'else' statement on line 20
#        - 1/6 tests passed
