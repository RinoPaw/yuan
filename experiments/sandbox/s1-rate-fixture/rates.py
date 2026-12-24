"""S1 paper-rate smoke check; no lattice, sampler, or RNG.
Run: python3 experiments/sandbox/s1-rate-fixture/rates.py
Frozen fixture: F,P,W,A; beta*dE=2 log 2; beta*work=0 (EQ), 4 log 2
(DRIVE); kappa0=1, alpha=log 2; fixed identical spectator c=0/1.
Pass iff both inventories are conserved, paired ratios match the affinity,
the spectator doubles both rates, and the exact EQ pair current vanishes.
These toy parameters test algebra, not calibrated Yuan physics or net output.
"""
from fractions import Fraction as Q

if not __debug__:
    raise RuntimeError("run without -O")
before, after = (1, 1, 0, 0), (0, 0, 1, 1)
change = tuple(y - x for x, y in zip(before, after))
for balance in [(1, 0, 1, 0), (0, 1, 0, 1)]:
    assert sum(x * y for x, y in zip(balance, change)) == 0

for bath, affinity_half_exponent in [("EQ", -1), ("DRIVE", 1)]:
    forward = Q(2) ** affinity_half_exponent
    reverse = 1 / forward
    expected = Q(2) ** (2 * affinity_half_exponent)
    for c in (0, 1):
        f, r = forward * 2**c, reverse * 2**c
        assert f / forward == r / reverse == 2**c
        assert f / r == expected
        if bath == "EQ":
            assert Q(4, 5) * f == Q(1, 5) * r
        print(f"{bath} C={c}: forward={f} reverse={r} ratio={f/r}")
    assert (2 * forward) / reverse != expected  # Reject forward-only multiplier.
print("PASS: inventories, paired ratios, common multiplier, stationary EQ pair")
