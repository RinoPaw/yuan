from fractions import Fraction as F
from itertools import product

# E and U are independent fair binary ranks, enumerated exactly, never drawn.
ranks = tuple(product((0, 1), repeat=2))
count = lambda f: F(sum(f(e, u) for e, u in ranks), len(ranks))

# All three models yield W=(1/4,1/2); follow-up use is fixed conditional on birth.
protect = [count(lambda e, u: e and u), count(lambda e, u: u)]
promote = [count(lambda e, u: e and u), count(lambda e, u: u)]
enable = [count(lambda e, u: e and not u), count(lambda e, u: e)]
assert all(v == [F(1, 4), F(1, 2)] for v in (protect, promote, enable))
# Native interpretation is not interchangeable: at the same prebirth opportunity,
# the protection arm changes earlier survival; promotion changes a positive
# acceptance probability; enable opens distinct producing key 1.
signatures = {
    "protection": ((F(1, 2), 1), ((F(1, 2),), (F(1, 2),))),
    "promotion": ((1, 1), ((F(1, 4),), (F(1, 2),))),
    "added_support": ((1, 1), ((F(1, 2), 0), (F(1, 2), F(1, 2))))
}
assert len(set(signatures.values())) == 3
# In the third row key 0 and key 1 are distinct and equally likely offers.
for survival, rates in signatures.values():
    assert [s*sum(r)/len(r) for s, r in zip(survival, rates)] == protect

# With target already absent, production under an unsupported rescue is unknown.
# Vary only that unobserved continuation: natural endpoints unchanged.
assert [F(1, 4)-r/2 for r in (F(0), F(1, 2), F(1))] == [F(1, 4), F(0), F(-1, 4)]

# Natural observations have a diagonal alias between retained mark m and cue s.
# At fixed clock phase, only a legal discordant state distinguishes these models.
assert all(m == s for m, s in ((0, 0), (1, 1)))
assert {(m, s) for m, s in ranks if m != s} == {(0, 1), (1, 0)}
print("exact synthetic checks: equal endpoint/rule signatures, missing support and cue alias passed")
