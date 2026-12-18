#!/usr/bin/env python3
"""ORCH-1728: deterministic arithmetic, no world import or random input."""
import argparse, csv, math, sys

H, CLOCK, SLOT, BATH, KMAX = 1024, 128, 32, 86016, 21
START, TARGET, D, PROD_MAX = 24, 20, .30, .60
# PR25 c8de2e7 PROTOCOL.md; A START=24 is the engineering null,
# B changes initial F=24 -> 31 (draft); 2bfabc3 gives B's optimistic bound.
N = TARGET + 1


def a_table(use_cap):
    live = [[0.] * N for _ in range(N)]
    live[0][0] = 1.
    passed = exited = expected = 0.
    yield 0, 1., passed, exited, expected
    for t in range(1, H + 1):
        new = [[0.] * N for _ in range(N)]
        for i, row in enumerate(live):
            for j, mass in enumerate(row):
                if not mass:
                    continue
                p = D * (START - i) * (1 - (i + 1) / BATH) / CLOCK
                q = D * (START - j) * (1 - (j + 1) / BATH) / CLOCK
                if not use_cap:
                    # Once a family passes 20, its further flow is irrelevant
                    # to the joint first hit if there is no capacity cutoff.
                    p = p if i < TARGET else 0.
                    q = q if j < TARGET else 0.
                new[i][j] += mass * (1 - p - q)
                expected += mass * (p + q)
                for ii, jj, weight in ((i+1, j, p), (i, j+1, q)):
                    if not weight:
                        continue
                    if ii > TARGET or jj > TARGET:
                        exited += mass * weight
                    elif ii == jj == TARGET:
                        passed += mass * weight
                    else:
                        new[ii][jj] += mass * weight
        live = new
        transient = sum(map(sum, live))
        assert abs(transient + passed + exited - 1) < 1e-10, (t, use_cap)
        yield t, transient, passed, exited, expected


def b_table():
    # For all possible histories before censoring: optimistic upper bounds
    # on total active count, summed exports and tail; not observed rates.
    r, cap, goal = KMAX / BATH, 2 * SLOT, 2 * TARGET
    future = [[float(z == goal) for z in range(goal + 1)] for a in range(cap+1)]
    count, expected = 2., 0.
    yield 0, count, expected, future[2][0]
    for t in range(1, H + 1):
        expected += D * count / CLOCK
        count = count * (1 + (PROD_MAX - D*(1-r))/CLOCK) + cap*D*r/CLOCK
        new = [[0.] * goal + [1.] for a in range(cap+1)]
        for a, row in enumerate(future):
            for z in range(goal):
                v = row[z]
                up = max(0., future[a+1][z]-v) if a < cap else 0.
                down = max(0., future[a-1][z]-v) if a else 0.
                out = future[a-1][z+1]-v if a else 0.
                q = v + (up*(PROD_MAX*a+cap*D*r) + down*PROD_MAX*a
                         + out*D*a*(1. if out >= 0 else 1-r)) / CLOCK
                new[a][z] = min(1., q)
        future = new
        yield t, count, expected, future[2][0]


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--csv", default="-", help="step table, '-' for stdout")
    args = parser.parse_args()
    rows = list(zip(a_table(True), a_table(False), b_table()))
    a, ignoring, b = rows[-1]
    old = (16/15) * (45/80) * (31*24)/(32**2)
    new = (16/15) * (45/80) * (31*31)/(32**2)
    # Original reporting rounds the analytic bounds upward, never to nearest.
    out = (f"{100*a[2]:.4f}", f"{100*ignoring[2]:.4f}", f"{old:.5f}",
           f"{new:.5f}", f"{math.ceil(1000*b[2])/1000:.3f}",
           f"{math.ceil(10000*b[3])/100:.2f}")
    declared = ("29.1793", "88.5252", "0.43594", "0.56309", "20.112", "13.94")
    if out != declared:
        raise SystemExit(f"STOP: reported={declared} recomputed={out}; no patch work")
    print(f"PASS {out}; B raw E={b[2]:.12f}, tail={b[3]:.12f}",file=sys.stderr)
    stream = sys.stdout if args.csv == "-" else open(args.csv, "w", newline="")
    w = csv.writer(stream)
    w.writerow(("tick","A_live","A_first_hit","A_exited_before_hit","A_expected_counted_exports",
                "A_no_cap_live","A_no_cap_first_hit","A_no_cap_absorbed_exit",
                "A_no_cap_expected_counted_exports","B_active_upper","B_expected_exports_upper",
                "B_tail_upper_from_2_and_0"))
    for row_a, row_nocap, row_b in rows:
        w.writerow((*row_a, *row_nocap[1:], *row_b[1:]))
    if stream is not sys.stdout:
        stream.close()

if __name__ == "__main__":
    main()
