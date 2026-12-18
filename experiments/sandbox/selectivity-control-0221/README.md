# ORCH-20261219-0221 · equal-current selectivity precheck (STOP)
This is a deterministic, zero-dimensional engineering fixture: no new state or edge, no native S2 integration, no tickets or seeds. It does not establish mutual catalysis, spontaneous emergence or an R0 gate.

## Source lock
- [0111 source lock, lines 8–15](https://github.com/RinoPaw/yuan/blob/01eacb7/experiments/sandbox/dual-channel/SOURCE-LOCK-0111.md#L8-L15): state order (0,1,2,3) is (P, P+F, A+W, A), one carrier; time unit is the inverse base rate, β=1, state energies 0, μ_F=ln z and μ_W=0. EQ z=1, DRIVE z=4. Parameter a here is the original fuel-edge-only multiplier called c in 0111. In this precheck c denotes the multiplier of all edges in the global arm, with the original fuel multiplier fixed at 1.
- [0111 source lock, lines 16–28](https://github.com/RinoPaw/yuan/blob/01eacb7/experiments/sandbox/dual-channel/SOURCE-LOCK-0111.md#L16-L28): steady net current uses oriented, signed edge flow, all four equal in the closed ring; solve the row-generator form pQ=0 and Σp=1 by exact rational elimination. The original 1e−12 tolerance applies. Withdraw heat by removing both directions of 3↔0 while keeping the bath.
- [0111 fixture line 183](https://github.com/RinoPaw/yuan/blob/adfe867/experiments/sandbox/dual-channel/fixture_0111.py#L183) reports active share p₂+p₃, the stationary probability of A+W or A, not an event count. [Results lines 17–25](https://github.com/RinoPaw/yuan/blob/adfe867/experiments/sandbox/dual-channel/RESULTS-0111.md#L17-L25) give the original DRIVE c=1/3 fuel-only rates, global ×3 control and withdraw-heat control.

| Forward step, as in source lock lines 11–14 | Forward / reverse at fixed DRIVE | Bath input (F,W) | Local net (ΔF,ΔW,ΔA) |
|---|---|---|---|
| 0→1 fuel entry | 4 / 1 | (+1,0) | (+1,0,0) |
| 1→2 fuel activation | a / a | (0,0) | (−1,+1,+1) |
| 2→3 waste output | 1 / 1 | (0,−1) | (0,−1,0) |
| 3→0 thermal relaxation | 1 / 1 | (0,0) | (0,0,−1) |

The global arm uses a=1 then multiplies all eight rates by the prescribed c. Each reverse negates its row. Over one complete ring the local inventory returns, bath input is (+1,−1), rate-ratio product is 4, cycle affinity and bath work are ln 4.

## Match feasibility and disposition
The original current expression specializes at DRIVE to J_sel(a)=3/(27+7/a) for finite a>0. Its strict upper bound (supremum) is 1/9 because the other three edges keep their rates. The global arm gives J_glob(c)=3c/34 with unchanged p. The positive matching solution can exist only if c<34/27; the fixed grid is not changed after this result. On that grid the formal matching equation gives a=7c/(34−27c), and c=1 is its only admissible solution.

| Global c | Target J | Feasible selective a | Active share global / selective | Difference, residual or infeasibility gap |
|---:|---:|---:|---|---|
| 1 | 3/34 | 1 | 1/2 / 1/2 | Share difference 0; exact current residual 0; same generator |
| 2 | 3/17 | None | 1/2 / undefined | Target exceeds supremum by 10/153; no match residual exists |
| 3 | 9/34 | None | 1/2 / undefined | Target exceeds supremum by 47/306; no match residual exists |

At unmatched c=3 versus a=3, active shares are still 1/2 versus 47/88; currents are 9/34 versus 9/88. This does not pass a same-current test. The prescribed comparison yields no nontrivial matched point. Stop and retain the failure without reselecting multipliers, expanding the graph or revising the readout. This says nothing about feasible, prospectively specified alternative contrasts or the native S2 system.

## Reproduce
```sh
python3 -I -B match_selectivity_0221.py
python3 -B -m unittest -v test_match_selectivity_0221.py
```
The script checks exact stationarity, normalization and current, directional material and inverse consistency, local affinity, cycle work, and zero bath power with heat withdrawn. Exit 0 means calculation and gates ran correctly, not that the scientific precheck passed.
