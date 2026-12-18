# Problem: Group Anagrams (LeetCode #49)
# Approach: Using Counter for first soln to get all chars in strings counted, adding to dict where keys are Counters using frozenset and values are lists of words from the input list, then should be able to build the set of sets with the dict
# Complexity: O(n•k) time, O(n•k) space; where n is number of words and k is length of longest string
#
# Given a list of words, group the words that are anagrams of each other.
# Return a list of groups. The order of the groups, and of the words
# inside each group, doesn't matter.
from collections import Counter

def group_anagrams(words):
    groups = {}
    for w in words:
        key = frozenset(Counter(w).items())
        if key in groups:
            groups[key].append(w)
        else:
            groups[key] = [w]
    return list(groups.values())

# Sorted so the output is easy to compare no matter what order you build it in
def check(groups):
    return sorted(sorted(g) for g in groups)

print(check(group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"])))
# expect [['ate', 'eat', 'tea'], ['bat'], ['nat', 'tan']]
print(check(group_anagrams([""])))      # expect [['']]
print(check(group_anagrams(["a"])))     # expect [['a']]


# ---- Attempt log ----
# 1. 2026-12-17 16:19  passed  "soln1: unpolished, wrong complexity but works"
#      4 runs since the last checkpoint, errors along the way:
#        - SyntaxError: cannot assign to function call here. Maybe you meant '==' instead …
#        - SyntaxError: 'function call' is an illegal expression for augmented assignment
#        - TypeError: 'dict' object is not callable
# 2. 2026-12-17 16:20  asked Claude  "before I commit, did I get the complexity correct"
# 3. 2026-12-17 17:01  passed  "soln1 cleaned up and complexity corrected"
