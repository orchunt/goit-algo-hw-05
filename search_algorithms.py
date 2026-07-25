"""Substring search algorithms: Boyer-Moore, Knuth-Morris-Pratt, Rabin-Karp.

Every function returns the index of the first occurrence of `pattern`
in `text`, or -1 if there is none.
"""


# ------ Boyer-Moore ------
def build_shift_table(pattern: str) -> dict:
    """Shift table for the bad-character heuristic."""
    table = {}
    length = len(pattern)
    # for every character except the last one: shift = distance to the pattern end
    for index, char in enumerate(pattern[:-1]):
        table[char] = length - index - 1
    # characters absent from the pattern (and the last one) -> shift by full length
    table.setdefault(pattern[-1], length)
    return table


def boyer_moore_search(text: str, pattern: str) -> int:
    if not pattern or len(pattern) > len(text):
        return -1

    shift_table = build_shift_table(pattern)
    i = 0
    n, m = len(text), len(pattern)

    while i <= n - m:
        j = m - 1
        # compare right to left
        while j >= 0 and text[i + j] == pattern[j]:
            j -= 1
        if j < 0:
            return i
        # shift by the character sitting at the end of the current window
        i += shift_table.get(text[i + m - 1], m)

    return -1


# ------ Knuth-Morris-Pratt ------
def compute_lps(pattern: str) -> list:
    """Prefix function: lps[i] is the length of the longest proper prefix
    of pattern[:i+1] that is also its suffix."""
    lps = [0] * len(pattern)
    length = 0
    i = 1

    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length != 0:
            length = lps[length - 1]
        else:
            lps[i] = 0
            i += 1

    return lps


def kmp_search(text: str, pattern: str) -> int:
    n, m = len(text), len(pattern)
    if not pattern or m > n:
        return -1

    lps = compute_lps(pattern)
    i = j = 0

    while i < n:
        if text[i] == pattern[j]:
            i += 1
            j += 1
            if j == m:
                return i - j
        elif j != 0:
            # fall back inside the pattern instead of rewinding the text
            j = lps[j - 1]
        else:
            i += 1

    return -1


# ------- Rabin-Karp ------
def polynomial_hash(s: str, base: int = 256, modulus: int = 101) -> int:
    hash_value = 0
    for char in s:
        hash_value = (hash_value * base + ord(char)) % modulus
    return hash_value


def rabin_karp_search(text: str, pattern: str, base: int = 256, modulus: int = 1_000_003) -> int:
    n, m = len(text), len(pattern)
    if not pattern or m > n:
        return -1

    # base^(m-1) % modulus - used to drop the leading character in O(1)
    high_power = pow(base, m - 1, modulus)

    pattern_hash = polynomial_hash(pattern, base, modulus)
    window_hash = polynomial_hash(text[:m], base, modulus)

    for i in range(n - m + 1):
        if window_hash == pattern_hash:
            # equal hashes may still be a collision, so verify explicitly
            if text[i:i + m] == pattern:
                return i
        if i < n - m:
            # roll the window: drop text[i], append text[i + m]
            window_hash = (window_hash - ord(text[i]) * high_power) % modulus
            window_hash = (window_hash * base + ord(text[i + m])) % modulus

    return -1


ALGORITHMS = {
    "Боєр-Мур": boyer_moore_search,
    "Кнут-Морріс-Пратт": kmp_search,
    "Рабін-Карп": rabin_karp_search,
}
