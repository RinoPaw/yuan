"""Exact paired two-draw decomposition. No samples, no fitted tables."""
from fractions import Fraction
from itertools import permutations

N, HALF = 24, 12
PAIRS = list(permutations(range(N), 2))
D = len(PAIRS)


def rule(x, y, mode):
    if x != 3 or y == 3:
        return y if x == 2 and y in (0, 1) else x
    if y == 2 or mode == "neutral":
        return 2
    return y if mode == "forward" else 1 - y


def measure(mode, color):
    extra = [2] if mode == "speed" else [3]
    start = [color] * HALF + [2] * (HALF - 1) + extra
    # With pure parents, specificity is 4/(7*N) times (own count - opposite count).
    score = [1, -1, 0, 0] if color == 0 else [-1, 1, 0, 0]
    both = changed = live_only = frozen_only = matched = rest = total = 0
    for i, j in PAIRS:
        first = start.copy()
        first[i] = rule(start[i], start[j], mode)
        if first[i] == start[i]:
            # Neither side can reach two writes. The reads are also identical.
            continue
        for t, w in PAIRS:
            live = rule(first[t], first[w], mode)
            frozen = rule(first[t], start[w], mode)
            delta = score[live] - score[frozen]
            total += delta
            if live != first[t] and frozen != first[t]:
                both += 1
                changed += live != frozen
                matched += delta
            else:
                live_only += live != first[t]
                frozen_only += frozen != first[t]
                rest += delta
    assert matched + rest == total
    scale = Fraction(4, 7 * N * D**2)
    return both, changed, live_only, frozen_only, matched * scale, rest * scale


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to keep verification enabled")
    print("mode color both different live_only frozen_only matched rest")
    for mode, sign in (("speed", 0), ("forward", 1), ("reverse", -1), ("neutral", 0)):
        rows = []
        for color in (0, 1):
            row = measure(mode, color)
            print(mode, color, *row)
            rows.append(row)
            # Only 2 -> parent color followed by a 3 reading that slot can
            # change direction while both second targets actually change.
            cases = HALF * (HALF - 1) if sign else 0
            assert row[1] == cases
            assert row[4] == Fraction(4 * sign * cases, 7 * N * D**2)
        assert rows[0] == rows[1]
