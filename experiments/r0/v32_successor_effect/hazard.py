"""Independent first-step audit. Only two native aggregates are supplied per arm.

Recompute all initial forward slot-7 channels from the selected sites and bits.
Independently compare downstream support and probabilities for slots 3, 5 and 7
in both directions across the three interventions. No trajectory simulation.
"""
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

UNIFORM = 0.3958472145555219
ARMS = ('K', 'L', 'R')
SLOTS = (3, 5, 7)
N = 64
EDGES = [(i, j) for i in range(N) for j in (i+1, i+8)
         if j < N and (j == i+8 or j % 8)]
POSITIONS = [set(pair) for pair in EDGES]
INCIDENT = [{k for k, pair in enumerate(EDGES) if i in pair} for i in range(N)]
CONTACTS = [INCIDENT[i] | INCIDENT[j] for i, j in EDGES]
NEAR = [[j for j in range(N) if abs(i//8-j//8)+abs(i%8-j%8) == 1] for i in range(N)]
SITE = [0, 0, 0, 0, 0, 12, 12, 12, 12, 0, -4]


def require(ok, label):
    if not ok:
        raise ValueError(label)


def edge_terms(a, b, horizontal):
    if 1 <= a <= 8 and 1 <= b <= 8:
        d = 0 if horizontal else 3
        ok = (a-1) % 4 != d and (b-1) % 4 != (d+2) % 4
        return (-3 - (13 + 12*(a > 4 and b > 4))*ok, ok)
    return (-2 if 1 <= min(a, b) <= 8 < max(a, b) else 0, False)


TABLE = {(a, b, hor): edge_terms(a, b, hor)
         for a in range(11) for b in range(11) for hor in (False, True)}


def measure(s):
    energy = sum(SITE[a] for a in s)
    eligible = set()
    for edge, (i, j) in enumerate(EDGES):
        cost, ok = TABLE[s[i], s[j], j == i+1]
        energy += cost
        if ok:
            eligible.add(edge)
    return energy, eligible


def channels(s, energy, legal):
    """Generate site proposals once. Occupancy feasibility is tested per arm."""
    for i, v in enumerate(s):
        for j in NEAR[i]:
            if (1 <= v <= 4 and s[j] == 9) or (5 <= v <= 8 and s[j] == 10):
                sign = 1 if v <= 4 else -1
                # Slots 3 and 7 change activation, never orientation or K.
                active = sum(s[u] > 4 for edge in INCIDENT[i] & legal
                             for u in EDGES[edge] if u != i)
                de = sign * (8 - 12*active)
                p = math.exp(min(0, -de/20))
                yield (3, i, j, -1), {i, j}, p/2048, sign, None, None
                for edge in INCIDENT[i] & legal:
                    yield (7, i, j, edge), POSITIONS[edge] | {j}, p/6144, sign, edge, None
            # Concerted displacement. Recompute total E and K on the product.
            forward = 1 <= v <= 4 and s[j] == 9
            reverse = v == 10 and s[j] == 0
            if not (forward or reverse):
                continue
            for k in NEAR[i]:
                if j == k:
                    continue
                t = s.copy()
                if forward and s[k] == 0:
                    t[i], t[j], t[k] = 10, 0, v+4
                elif reverse and 5 <= s[k] <= 8:
                    t[i], t[j], t[k] = s[k]-4, 9, 0
                else:
                    continue
                end, valid = measure(t)
                delta = (end-energy)/20 + (len(valid)-len(legal))*math.log(2)
                yield (5, i, j, k), {i, j, k}, math.exp(min(0, -delta))/6144, (
                    1 if forward else -1), None, valid


def inspect(row, actual, stats):
    key = int(row['h']), int(row['w'])
    b, d = int(row['b']), int(row['d'])
    require(0 <= b < 112 and 0 <= d < 112 and b != d, (key, 'damage edges'))
    require(len(row['sites']) == 64 and set(row['sites']) <= set('0123456789a')
            and len(row['bits']) == 112 and set(row['bits']) <= set('01'), (key, 'state'))
    s = [int(x, 11) for x in row['sites']]
    occupied = {j for j, bit in enumerate(row['bits']) if bit == '1'}
    energy, legal = measure(s)
    require({b, d} <= occupied <= legal, (key, 'bit support'))
    require((energy, len(legal), len(occupied)) == tuple(int(row[k]) for k in ('E', 'K', 'B')),
            (key, 'E/K/B'))
    forbidden = POSITIONS[b] | POSITIONS[d]
    shell = set().union(*(NEAR[i] for i in EDGES[b])) - forbidden
    proposals = list(channels(s, energy, legal))
    for m in (1, 2):
        direct, remote = {}, {}
        base_delta = []
        for arm, bits in zip(ARMS, (occupied, occupied-{b}, occupied-{d})):
            direct[arm], remote[arm] = {}, {}
            for event, footprint, base, sign, edge, valid in proposals:
                if valid is not None and not bits <= valid:
                    continue
                rate = base
                if edge is not None:
                    if (edge in bits) != (sign == -1):
                        continue
                    n = len((CONTACTS[edge] - {edge}) & bits)
                    require(n <= 4, (key, 'valence'))
                    rate *= UNIFORM if m == 1 else (1+n)/5
                    if sign > 0 and edge != b and edge in CONTACTS[b]:
                        direct[arm][event] = rate
                        if arm == 'K' and m == 2:
                            base_delta.append(base/5)
                if not (footprint & forbidden) and footprint & shell:
                    remote[arm][event] = (sign, rate)
            obs = actual.pop((*key, m, arm), None)
            require(obs is not None, (key, m, arm, 'missing native aggregate'))
            first = math.fsum(direct[arm].values())
            second = math.fsum(p for e, (a, p) in remote[arm].items() if e[0] == 7 and a > 0)
            for metric, value in (('direct', first), ('birth', second)):
                error = abs(obs[metric] - value)
                require(math.isclose(obs[metric], value, rel_tol=2e-14, abs_tol=2e-18),
                        (key, m, arm, metric, obs[metric], value))
                stats['max_abs_error'][metric] = max(stats['max_abs_error'][metric], error)
            stats['native_rows'] += 1

        require(remote['K'] == remote['L'] == remote['R'], (key, m, 'downstream support/rate'))
        require(len(direct['K']) == int(row['ready']) > 0, (key, 'direct opportunity'))
        require(direct['K'] == direct['R'] and direct['K'].keys() == direct['L'].keys(),
                (key, m, 'direct channel identity'))
        if m == 1:
            require(direct['L'] == direct['R'], (key, 'uniform direct difference'))
        else:
            changes = [p - direct['L'][e] for e, p in direct['R'].items()]
            require(all(v > 0 for v in changes) and math.isclose(math.fsum(changes),
                    math.fsum(base_delta), rel_tol=2e-14), (key, 'context direct difference'))
            stats['direct_channels'] += len(changes)
            for event, (sign, rate) in remote['K'].items():
                bucket = 'forward' if sign > 0 else 'reverse'
                stats['downstream_channels'][str(event[0])][bucket] += 1
    stats['states'] += 1


def audit(folder, result):
    files = {}
    for name in ('selected', 'hazards'):
        path = folder / (name + '.csv')
        files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    result['input_sha256'] = files
    actual = {}
    with (folder / 'hazards.csv').open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            key = int(row['h']), int(row['w']), int(row['m']), row['arm']
            require(key not in actual, (key, 'duplicate hazard row'))
            actual[key] = {k: float(row[k]) for k in ('direct', 'birth')}
    with (folder / 'selected.csv').open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            inspect(row, actual, result)
    require(result['states'] > 0 and not actual, 'empty selection or surplus hazard rows')


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve(strict=True)
    report = {'pass': False, 'states': 0, 'native_rows': 0, 'direct_channels': 0,
              'downstream_channels': {str(k): {'forward': 0, 'reverse': 0} for k in SLOTS},
              'max_abs_error': {'direct': 0.0, 'birth': 0.0},
              'scope': 'Channel counts once per state. Independent per-key downstream checks '
                       'cover slots 3, 5, 7 in both modes. Native comparisons use aggregate '
                       'forward slot-7 probabilities only. No trajectory or selection replay.'}
    try:
        audit(out, report)
        report['pass'] = True
    except Exception as exc:
        report['failure'] = repr(exc)
        raise
    finally:
        (out / 'hazard.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf8')
    print(json.dumps(report))
