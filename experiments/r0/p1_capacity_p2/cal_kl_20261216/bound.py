#!/usr/bin/env python3
"""CAL v0.4. Deterministic arithmetic only. No sampling, seed, or engine."""
from fractions import Fraction as F
import math
import platform
import sys

if not __debug__:
    raise RuntimeError("assertions required")

N = 24 * (5_000_000 + 500 * 125_000)
GRID = 1 << 53
SELECTION = F(1, 10**9)
FORMAL = F(1, 10**8)
TOL = F(2, 10**15)
IDEAL = 6000 * 190000 * F(3, 8)**52
assert 125_000 * 41 > 52 * 96768 and 190000**2 > 3**9 * 1801825
assert IDEAL < F(1, 10**13)

def exp_bounds(x):
    """Positive terms through degree 112 and a geometric majorant for the rest."""
    x = F(x)
    if x < 0:
        a, b = exp_bounds(-x)
        return 1 / b, 1 / a
    assert x <= 8
    s = t = F(1)
    for j in range(1, 113):
        t *= x / j
        s += t
    return s, s + t * x / 113 / (1 - x / 114)

def upper_sqrt(x, scale=10**18):
    y = x * scale**2
    z = math.isqrt(y.numerator // y.denominator)
    return F(z + 1, scale)

def show(label, d):
    # TV <= sqrt(N * max_observation_branch_chi2 / 2) + ideal mixture error
    t = upper_sqrt(N * d / 2) + IDEAL
    unit = 10**18
    ceiling = math.ceil(t * unit)
    print(label, "TV_upper_in_1e-18_units", ceiling, "selection", t <= SELECTION,
          "formal", t < FORMAL)
    assert t <= SELECTION and t < FORMAL

print(platform.python_implementation(), sys.version.split()[0], platform.libc_ver())
print("N", N, "ideal_TV_lt_1e-13", IDEAL < F(1,10**13))

# Proof independent of the libm returned by this run, conditional on an exact
# always-accept branch and |floating threshold - exact probability| <= TOL.
assert exp_bounds(F(693,1000))[1] < 2 < exp_bounds(F(694,1000))[0]
# z=k*ln2+v/20. For all k, either nonpositive, or bounded away from zero.
for k in range(-4, 5):
    for v in range(-148,149):
        a,b = sorted([F(v,20)+k*r for r in (F(693,1000), F(694,1000))])
        assert b <= 0 or a >= F(6,1000)
# Effective energy range [-1.4, 2.4], |work|/20<=1 -> z<=4.8, see README.
p_lo, p_hi = F(8,1000), F(995,1000)
assert exp_bounds(F(-48,10))[0] > p_lo
assert exp_bounds(F(-6,1000))[1] < p_hi
err = TOL + F(1,GRID)
low, high = p_lo - err, p_hi + err
assert min(low*(1-low), high*(1-high)) > F(49,10000)
show("conditional_tolerance", err**2 / F(49,10000))

# Separate concrete scalar expression check. Rational bounds on ideal p.
rows = always = 0
worst = (F(-1),0,0)
worst_float = F(0)
for v in range(-148,149):
    el,eh = exp_bounds(F(-v,20))
    for k in range(-4,5):
        rows += 1
        lo,hi = min(F(1),el*F(2)**(-k)), min(F(1),eh*F(2)**(-k))
        a = F.from_float(math.exp(-max(0.,v / 20. + k * math.log(2.))))
        q = F(math.ceil(GRID * a),GRID)
        worst_float = max(worst_float, abs(a-lo), abs(a-hi))
        if lo == 1:
            assert hi == a == q == 1
            always += 1
            continue
        assert 0 < lo <= hi < 1 and 0 < q < 1
        d = max(abs(lo-q), abs(hi-q))**2 / (q*(1-q))
        worst = max(worst,(d,v,k))
assert rows == 2673
print("signatures",rows,"always_accept",always,"worst_chi2_class",worst[1:])
print("threshold_error_upper_in_1e-18_units",math.ceil(worst_float*10**18))
show("local_scalar",worst[0])
