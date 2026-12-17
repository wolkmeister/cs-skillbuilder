# Problem: Valid Anagram (LeetCode #242)
# Approach: count both strings with Counter and compare. Still O(n)
# Complexity: O(n) time, O(1) space (at most number of chars)
# Given two strings s and t, return True if t is an anagram of s
# (same letters, same counts, any order), otherwise False.
from collections import Counter

def is_anagram(s, t):
    return Counter(s) == Counter(t)




print(is_anagram("anagram", "nagaram"))  # expect True
print(is_anagram("rat", "car"))          # expect False
print(is_anagram("aab", "abb"))          # expect False
print(is_anagram("", ""))                # expect True


# ---- Attempt log ----
# 1. 2026-12-17 03:24  passed  "first solution"
# 2. 2026-12-17 03:39  passed  "second solution: uses one dict that equals zero at the end"
# 3. 2026-12-17 03:50  passed  "third solution: complexity comment fix and save a pass by not using "all""
# 4. 2026-12-17 03:58  passed  "change approach comment"
# 5. 2026-12-17 04:02  passed  "sol 4: using Counter"
# 6. 2026-12-17 04:07  passed  "sol 4: comment corrected."
