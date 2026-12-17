# Problem: Valid Anagram (LeetCode #242)
# Approach: one dict; count up for s, down for t, fail as soon as a count goes negative
# Complexity: O(?) time, O(?) space
# Complexity: O(n) time, O(1) space (at most number of chars)
# Given two strings s and t, return True if t is an anagram of s
# (same letters, same counts, any order), otherwise False.


def is_anagram(s, t):
    if len(s) != len(t):
        return False
    counts_s={}
    for c in s:
        if c in counts_s: 
            counts_s[c] += 1
        else:
            counts_s[c] = 1
    for c in t:
        if c in counts_s: 
            counts_s[c] -= 1
            if counts_s[c] < 0:
                return False
        else:
            return False
    return True




print(is_anagram("anagram", "nagaram"))  # expect True
print(is_anagram("rat", "car"))          # expect False
print(is_anagram("aab", "abb"))          # expect False
print(is_anagram("", ""))                # expect True


# ---- Attempt log ----
# 1. 2026-12-17 03:24  passed  "first solution"
# 2. 2026-12-17 03:39  passed  "second solution: uses one dict that equals zero at the end"
# 3. 2026-12-17 03:50  passed  "third solution: complexity comment fix and save a pass by not using "all""
# 4. 2026-12-17 03:58  passed  "change approach comment"
