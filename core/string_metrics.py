import difflib
from .normalizer import clean_for_search

def levenshtein_distance(s1: str, s2: str) -> int:
    """Computes standard Levenshtein edit distance between two strings."""
    m, n = len(s1), len(s2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if s1[i-1] == s2[j-1] else 1
            dp[i][j] = min(dp[i-1][j] + 1, dp[i][j-1] + 1, dp[i-1][j-1] + cost)
    return dp[m][n]

def is_similar_spelling(w1: str, w2: str) -> bool:
    """Check if w1 and w2 are essentially the same word with typo/grantha/diacritic variation."""
    c1 = clean_for_search(w1)
    c2 = clean_for_search(w2)
    if c1 == c2:
        return True
    if not c1 or not c2:
        return False
    ratio = difflib.SequenceMatcher(None, c1, c2).ratio()
    if ratio >= 0.75:
        return True
    dist = levenshtein_distance(c1, c2)
    if dist <= 2 and min(len(c1), len(c2)) >= 4:
        return True
    if dist <= 1:
        return True
    return False

def is_separator_split(k_val: str, l_val: str) -> bool:
    """Check if L is simply K with separators inserted between merged words."""
    ck = clean_for_search(k_val)
    cl = clean_for_search(l_val)
    if not ck or not cl:
        return False
    if ck == cl:
        return True
    if difflib.SequenceMatcher(None, ck, cl).ratio() >= 0.85:
        return True
    return False
