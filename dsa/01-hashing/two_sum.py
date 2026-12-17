# Problem: Two Sum (LeetCode #1)
# Approach: iterate through the list, filling the dict while checking if the correct difference exists. will catch the first pair that adds to the target.
# Complexity: O(n) time, O(n) space
#
# Given a list of numbers and a target, return the indices of the two
# numbers that add up to target. Exactly one answer exists, and you
# can't use the same element twice.


def two_sum(nums, target):
    check_dict = {}
    for i, n in enumerate(nums):
        need = target - n
        if (need) in check_dict:
            return [check_dict[need], i]
        check_dict[n] = i
    return []


print(two_sum([2, 7, 11, 15], 9))   # expect [0, 1]
print(two_sum([3, 2, 4], 6))        # expect [1, 2]
print(two_sum([3, 3], 6))           # expect [0, 1]
print(two_sum([3, 9, 1, 8], 10))    # expect [1, 2]


# ---- Attempt log ----
# 1. 2026-12-17 04:31  asked Claude  "Ok I dont see the issue on line 13 here"
# 2. 2026-12-17 04:40  passed  "sol 1"
# 3. 2026-12-17 04:50  passed  "sol2 cleaned up"
