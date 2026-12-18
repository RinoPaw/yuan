# ORCH-20261219-0237 · closeout of the fixed four-state same-current curve

The finite rate comparison is now closed analytically. It corrects the scope of 0221: integer overall multipliers {1,2,3} had no nontrivial match, but a finite open interval does. No native S2 mechanism, physical rule, RNG, event format, seed, or experiment is changed or run. The S2 run request stays withdrawn.

## Frozen inputs and readouts
- [0111 source lock, lines 8–15](https://github.com/RinoPaw/yuan/blob/01eacb7/experiments/sandbox/dual-channel/SOURCE-LOCK-0111.md#L8-L15): order (P, P+F, A+W, A); one carrier, β=1, state energy 0, μ_F=ln z, μ_W=0, EQ z=1, DRIVE z=4. Time is measured in inverse baseline rate units.
- [0111 source lock, lines 16–21,26–28](https://github.com/RinoPaw/yuan/blob/01eacb7/experiments/sandbox/dual-channel/SOURCE-LOCK-0111.md#L16-L28): pQ=0, Σp=1 by rational Gaussian elimination; all four signed edge currents agree in the closed ring, with one net F in and W out per cycle; heat withdrawal removes both rates on 3↔0. [0111 fixture line 183](https://github.com/RinoPaw/yuan/blob/adfe867/experiments/sandbox/dual-channel/fixture_0111.py#L183) defines active share p₂+p₃; [RESULTS line 25](https://github.com/RinoPaw/yuan/blob/adfe867/experiments/sandbox/dual-channel/RESULTS-0111.md#L25) records the original unmatched 1/2 versus 47/88.
- [0221 README lines 5–19](https://github.com/RinoPaw/yuan/blob/cf2a323/experiments/sandbox/selectivity-control-0221/README.md#L5-L19) separates the original fuel multiplier a from the common scale c and identifies the strict upper bound; [0221 script lines 38–48,67,80,84–90](https://github.com/RinoPaw/yuan/blob/cf2a323/experiments/sandbox/selectivity-control-0221/match_selectivity_0221.py#L38-L90) gives the implemented rates, signed current, active share and match. This fixture independently checks the rational stationary vector by cofactors of the row-generator Laplacian.

| Oriented edge | DRIVE selective forward / reverse | Net bath input F,W |
|---|---|---|
| P → P+F | 4 / 1 | (+1,0) |
| P+F → A+W | a / a | (0,0) |
| A+W → A | 1 / 1 | (0,−1) |
| A → P | 1 / 1 | (0,0) |

The overall arm sets a=1 and multiplies every rate by c; the selective arm changes only a. Matching is of the signed steady **cycle rate** J (frequency per unit time), not gross events or energy per cycle. Both arms have affinity and bath work ln 4 per cycle, hence equal J also matches bath power J ln 4. Each law and its exact reverse retain the 0111 material ledger.

## Open interval and endpoint
Solving the signed-current equalities gives J_sel(a)=3/(27+7/a), J_over(c)=3c/34. The supremum of J_sel is 1/9 and cannot be taken at finite a>0. For c≥1 the unique finite a*=7c/(34−27c) exists if and only if c<34/27; nontrivial matching is **1<c<34/27**. Equality at c_max is only a→∞. The 1% and 0.5% inner points multiply c_max by .99 and .995, respectively.

For selective current J the vector is ((1−2J), (4−15J), (1+12J), (1+5J))/7. At equal J, p_sel(active)=(4+3c)/14 while p_over(active)=1/2. Thus the difference 3(c−1)/14 is strictly increasing. Its supremum on the finite interval is 1/18 (5.555556 pp), with no attained finite maximum. At the endpoint the limiting probability vector is (1/9,1/3,1/3,2/9) and signed currents approach 1/9. The quantity a(p₁−p₂) has that finite limit even though p₁−p₂→0. Limiting flow-balance residual is zero; a finite-generator residual at a=∞ is not defined.

The existence of different occupancy at the same J distinguishes the two stipulated mechanisms inside this graph. Occupancy difference still varies with the shared J along the curve. This neither supplies a transferable S2 effect size nor reopens experimental or mechanism-search requests. The 0234 resolution rejection for S2 remains in force.

```sh
python3 -I -B selectivity_curve_0237.py
python3 -B -m unittest -v test_selectivity_curve_0237.py
```
Only deterministic algebra is executed; the tests compare closed forms with finite-generator cofactors, check the limit separately, and verify EQ/withdraw-heat controls.
