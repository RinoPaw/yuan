#!/usr/bin/env python3
"""Approved deterministic four-state witness; SOURCE-LOCK-0111.md is the protocol."""
from dataclasses import dataclass
from fractions import Fraction as F
import json
import math

EPS = 1e-12
STATES = ("P", "P+F", "A+W", "A")
# Local inventories (F, W, A), not variables in the bath.
INVENTORY = ((0, 0, 0), (1, 0, 0), (0, 1, 1), (0, 0, 1))
# Oriented ring. Record external input B_F/B_W and internal events K/H.
EDGES = (
    ("feed_F", 0, 1, (1, 0, 0, 0)),
    ("fuel_activation", 1, 2, (0, 0, 1, 0)),
    ("drop_W", 2, 3, (0, -1, 0, 0)),
    ("thermal_relaxation", 3, 0, (0, 0, 0, 1)),
)


class GateFailure(ValueError):
    pass


def require(ok, description):
    if not ok:
        raise GateFailure(description)


@dataclass(frozen=True)
class Case:
    name: str
    z: int
    c: int
    thermal: bool
    clock: int
    expected_p: tuple
    expected_j: F


UNIFORM = (F(1, 4),) * 4
DRIVE_1 = tuple(F(x, 34) for x in (4, 13, 10, 7))
DRIVE_3 = tuple(F(x, 88) for x in (10, 31, 28, 19))
OPEN_PATH = tuple(F(x, 13) for x in (1, 4, 4, 4))
CASES = (
    Case("EQ_c1", 1, 1, True, 1, UNIFORM, F(0)),
    Case("EQ_c3", 1, 3, True, 1, UNIFORM, F(0)),
    Case("DRIVE_c1", 4, 1, True, 1, DRIVE_1, F(3, 34)),
    Case("DRIVE_c3", 4, 3, True, 1, DRIVE_3, F(9, 88)),
    Case("DRIVE_no_thermal_c1", 4, 1, False, 1, OPEN_PATH, F(0)),
    Case("DRIVE_no_thermal_c3", 4, 3, False, 1, OPEN_PATH, F(0)),
    Case("DRIVE_c1_global_x3", 4, 1, True, 3, DRIVE_1, 3 * F(3, 34)),
)


def generator(case):
    """Row generator: rates are the table in the original protocol, not the S2 kernel."""
    z, c, g = case.z, case.c, case.clock
    rates = [(z, 1), (c, c), (1, 1), ((1, 1) if case.thermal else (0, 0))]
    rates = [(F(a * g), F(b * g)) for a, b in rates]
    n = len(STATES)
    q = [[F(0) for _ in STATES] for _ in STATES]
    for (_, i, j, _), (kf, kr) in zip(EDGES, rates, strict=True):
        q[i][j] += kf
        q[j][i] += kr
    for i in range(n):
        q[i][i] = -sum(q[i])
    return q, rates


def stationary(q):
    """Solve p Q = 0 and sum p = 1 by rational Gaussian elimination."""
    n = len(q)
    m = [[q[col][row] for col in range(n)] + [F(0)] for row in range(n-1)]
    m.append([F(1)] * (n+1))
    for j in range(n):
        pivot = next((i for i in range(j, n) if m[i][j]), None)
        require(pivot is not None, "singular stationary solve")
        m[j], m[pivot] = m[pivot], m[j]
        d = m[j][j]
        m[j] = [x / d for x in m[j]]
        for i in range(n):
            if i != j:
                d = m[i][j]
                m[i] = [a - d*b for a, b in zip(m[i], m[j], strict=True)]
    return [row[-1] for row in m]


def ledger_delta(event):
    bf, bw, k, h = event
    return bf-k, bw+k, k-h


def obs(case):
    q, rates = generator(case)
    require(all(sum(r) == 0 and all(rate >= 0 for j, rate in enumerate(r) if i != j)
                for i, r in enumerate(q)), "invalid generator")
    p = stationary(q)
    residual = [sum(p[i]*q[i][j] for i in range(len(q))) for j in range(len(q))]
    require(all(x > 0 for x in p), "non-positive stationary mass")
    pe = max(abs(a-b) for a, b in zip(p, case.expected_p, strict=True))
    re = max(map(abs, residual))
    se = abs(sum(p)-1)
    require(float(max(pe, re, se)) <= EPS, f"{case.name}: stationary probability gate")
    chemical_mu_f = math.log(case.z)
    chemical_mu_w = 0.0
    edge_j, edge_err, local_err = {}, {}, {}
    ring_ratio = F(1)
    ring_log = 0.0
    ring_bf = ring_bw = 0
    net_bf = net_bw = F(0)
    active_edges = inverse_ok = event_ok = 0
    stationary_entropy = 0.0
    for (name, i, j, fwd), (kf, kr) in zip(EDGES, rates, strict=True):
        active = kf > 0 and kr > 0
        require(active or kf == kr == 0, f"{name}: missing reciprocal edge")
        edge_j[name] = p[i]*kf - p[j]*kr
        want = case.expected_j if active else F(0)
        edge_err[name] = abs(edge_j[name] - want)
        if not active:
            continue
        active_edges += 1
        rev = tuple(-x for x in fwd)
        for a, b, event in ((i, j, fwd), (j, i, rev)):
            actual = tuple(v-u for u, v in zip(INVENTORY[a], INVENTORY[b], strict=True))
            require(actual == ledger_delta(event), f"{name}: directed material mismatch")
            event_ok += 1
        require(tuple(a+b for a, b in zip(fwd, rev, strict=True)) == (0, 0, 0, 0),
                f"{name}: inverse event does not reset material ledger")
        inverse_ok += 1
        bf, bw, _, _ = fwd
        ratio = kf/kr
        log_ratio = math.log(float(ratio))
        work_edge = chemical_mu_f*bf + chemical_mu_w*bw  # All state free energies are zero.
        local_err[name] = abs(log_ratio - work_edge)
        ring_ratio *= ratio
        ring_log += log_ratio
        ring_bf += bf
        ring_bw += bw
        net_bf += edge_j[name]*bf
        net_bw += edge_j[name]*bw
        stationary_entropy += float(edge_j[name])*log_ratio
    require(float(max(edge_err.values())) <= EPS, f"{case.name}: net current target gate")
    require(max(local_err.values()) <= EPS, f"{case.name}: local affinity mismatch")
    closed_ring = active_edges == len(STATES)
    require(closed_ring == case.thermal and active_edges == (4 if case.thermal else 3),
            f"{case.name}: wrong effective topology")
    require(net_bf == case.expected_j and net_bw == -case.expected_j,
            f"{case.name}: signed bath flux mismatch")
    require(inverse_ok == active_edges and event_ok == 2*active_edges,
            f"{case.name}: reciprocal material coverage")
    bath_power = chemical_mu_f*float(net_bf) + chemical_mu_w*float(net_bw)
    require(abs(stationary_entropy-bath_power) <= EPS, f"{case.name}: bath power mismatch")
    ring_work = chemical_mu_f*ring_bf + chemical_mu_w*ring_bw if closed_ring else None
    affinity_error = abs(ring_log-ring_work) if closed_ring else None
    if closed_ring:
        require((ring_bf, ring_bw) == (1, -1) and ring_ratio == case.z,
                f"{case.name}: ring material or rate-ratio mismatch")
        require(affinity_error <= EPS, f"{case.name}: cycle affinity does not match bath work")
    else:
        require(bath_power == 0, f"{case.name}: residual dissipation without cycle")
    return {
        "case": case.name,
        "target_p": list(map(str, case.expected_p)),
        "p": list(map(str, p)),
        "target_J": str(case.expected_j),
        "edge_J": {k: str(v) for k, v in edge_j.items()},
        "max_abs_target_error": str(max(pe, *edge_err.values())),
        "stationary_residual_max": str(re),
        "probability_sum": str(sum(p)),
        "inverse_material_pairs": f"{inverse_ok}/{active_edges}",
        "directed_material_events": f"{event_ok}/{2*active_edges}",
        "ring": closed_ring,
        "ring_rate_ratio": str(ring_ratio) if closed_ring else None,
        "ring_bath_F_W": [ring_bf, ring_bw] if closed_ring else None,
        "ring_affinity": ring_log if closed_ring else None,
        "ring_bath_work": ring_work,
        "ring_affinity_abs_error": affinity_error,
        "max_local_affinity_error": max(local_err.values()),
        "net_bath_F_W_per_time": [str(net_bf), str(net_bw)],
        "entropy_per_time": stationary_entropy,
        "bath_power": bath_power,
        "active_share": str(p[2]+p[3]),
        "feed_F_rates": list(map(str, rates[0])),
    }


def main():
    for case in CASES:
        print(json.dumps(obs(case), sort_keys=True))
    print("PASS all seven declared exact cases; tolerance=1e-12; no RNG or trajectory")


if __name__ == "__main__":
    main()
