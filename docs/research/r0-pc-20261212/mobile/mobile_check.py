"""N: independent Python replay. No simulator imports, no file writes.

The physical sampler uses the V2 transition probabilities. History labels live in
sets of material IDs. The graph is rebuilt from observed orientations, not read
from the C++ observer. Reported checkpoint values are checked against the
archived L/M branches as well as the new observations.
"""
import csv
import math
from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache

ROOT = Path(__file__).resolve().parent
MASK = (1 << 64) - 1
TIMES = (32768, 65536, 131072, 262144)
BATHS = {1: {9: 24, 10: -12}, 3: {9: 6, 10: 6}}


def read(filename):
    with (ROOT / filename).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def adjacent(i):
    y, x = divmod(i, 8)
    return tuple(r * 8 + c if 0 <= r < 8 and 0 <= c < 8 else -1
                 for r, c in ((y, x+1), (y-1, x), (y, x-1), (y+1, x)))


DIR = tuple(adjacent(i) for i in range(64))
NB = tuple({v: d for d, v in enumerate(row) if v >= 0} for row in DIR)
EDGES = tuple((i, j, d) for i in range(64) for j, d in NB[i].items() if i < j)


def joined(a, b, d):
    return (1 <= a <= 8 and 1 <= b <= 8 and (a-1) % 4 != d
            and (b-1) % 4 != (d+2) % 4)


@lru_cache(maxsize=None)
def pair(a, b, d):
    if not a or not b:
        return 0
    if max(a, b) >= 9:
        return -2 * (min(a, b) <= 8)
    if not joined(a, b, d):
        return -3
    return -3 - (25 if min(a, b) >= 5 else 13)


def energy(g, nodes):
    total = 0
    for i in nodes:
        a = g[i]
        total += 12 if 5 <= a <= 8 else -4 if a == 10 else 0
        for v, d in NB[i].items():
            if v > i or v not in nodes:
                total += pair(a, g[v], d)
    return total


def propagate(graph, old):
    # Climb all paths starting at previously tagged material IDs which
    # currently have a contact. A single isolated node is not a component.
    reached = old.intersection(graph)
    todo = list(reached)
    while todo:
        unseen = graph[todo.pop()] - reached
        todo.extend(unseen)
        reached.update(unseen)
    return reached


def forward_rate(k):
    assert 0 <= k <= 3
    return (k + 1) / 4 * math.exp(min(0., (12*k - 8)/20))


def replay(study, branch):
    seed, bath, frame, rep, rng, mode = (int(branch[k]) for k in
                                       ('seed', 'bath', 'frame', 'rep', 'z', 'mode'))
    prefix = 'j' if study == 'l' else 'm'
    label = f"{seed}_{bath}.csv"
    snap, = (r for r in read(f'contact_{prefix}_starts_{label}') if int(r['frame']) == frame)
    old = {int(r['u']): r for r in read(f'contact_{study}_long_{label}')
           if int(r['z']) == rng and int(r['mode']) == mode}
    assert tuple(old) == TIMES
    assert rng == ((seed << 32) | (bath << 28) | (frame << 8) | rep)
    g = [int(s, 16) for s in snap['state']]
    ids = list(map(int, snap['ids'].split()))
    assert energy(g, range(64)) == int(snap['E'])
    I, T, F, initial = [int(snap[k]) for k in ('i', 't', 'f', 'serial')]
    idI, idT = ids[I], ids[T]
    assert joined(g[I], g[T], NB[I][T])
    g[I] = 5 + NB[I][T]
    serial = initial
    e0 = E = energy(g, range(64))
    work = hist = 0
    ct = Counter()
    local = set()
    geom = set()
    func = set()
    loose = set()

    def rand64():
        nonlocal rng
        rng = (rng + 0x9e3779b97f4a7c15) & MASK
        x = rng
        for r, m in [(30, 0xbf58476d1ce4e5b9), (27, 0x94d049bb133111eb)]:
            x = ((x ^ (x >> r)) * m) & MASK
        return x ^ (x >> 31)

    def propose(t):
        nonlocal E, work, hist, serial
        a = rand64()
        b = rand64()
        while b < 2:
            b = rand64()
        u = (rand64() >> 11) / (1 << 53)
        i, k, d = a % 64, a // 64 % 8, a // 512 % 4
        j = DIR[i][d] if k == 0 or 3 <= k <= 6 else -1
        z = g[i]
        rate = 1.
        w = 0
        callers = ()
        if k == 0 and j >= 0 and z and g[j] == 0:
            change = {i: 0, j: z}
        elif k == 1 and 1 <= z <= 8 and (z - 1) % 4 != d:
            change = {i: 1 + d + 4*(z > 4)}
        elif k == 2 and 1 <= z <= 8:
            change = {i: 1 + (z + 3) % 8}
        elif (3 <= k <= 6 and j >= 0 and
              ((1 <= z <= 4 and g[j] == 9) or (5 <= z <= 8 and g[j] == 10))):
            if mode == 0 and t <= 2048 and i == T and j == F:
                return
            k = 3
            callers = tuple(v for v, direction in NB[i].items()
                            if 5 <= g[v] <= 8 and joined(z, g[v], direction))
            rate = (1 + len(callers)) / 4
            change = {i: 1 + (z + 3) % 8, j: 19 - g[j]}
        elif k == 7 and len(NB[i]) < 4 and z in (0, 1, 2, 3, 4, 9, 10):
            k = 4
            target = (0, 1, 2, 3, 4, 9, 10)[b % 7]
            if bool(target) == bool(z):
                return
            w = (-1 if z else 1) * BATHS[bath].get(z or target, -20)
            change = {i: target}
        else:
            return
        saved = {v: g[v] for v in change}
        before = energy(g, change)
        for v, val in change.items():
            g[v] = val
        delta = energy(g, change) - before
        if k == 3 and z <= 4:
            assert delta == 8 - 12*len(callers)
        if u >= rate * math.exp(min(0., (w-delta)/20)):
            for v, val in saved.items():
                g[v] = val
            return
        E += delta
        work += w
        if k == 0:
            ids[i], ids[j] = 0, ids[i]
        elif k == 4:
            if ids[i] == idI:
                ct['igone'] = t
            if ids[i] == idT:
                ct['tgone'] = t
            if 1 <= g[i] <= 4:
                serial += 1
                ids[i] = serial
            else:
                ids[i] = 0
            ct['outF'] += z == 9
            ct['inF'] += g[i] == 9
        elif k == 3:
            ct['fwd' if z <= 4 else 'rev'] += 1
        hist = (hist*1000003 + ((400000+t) << 24) + (i << 18)
                + ((j+1) << 10) + (g[i] << 5) + (g[j] if j >= 0 else 0)) & MASK
        return k, i, j, z, u, callers

    def update_contacts(t):
        nonlocal geom, func, loose, local
        if not ct['recover']:
            if t > 2048 or ids[I] != idI or ids[T] != idT or not joined(g[I], g[T], NB[I][T]):
                return
            ct['recover'] = t
            geom = func = loose = local = {idI, idT}
        if not geom and not local and ct['wideLost']:
            return
        graph, narrow = defaultdict(set), defaultdict(set)
        for a, b, d in EDGES:
            if joined(g[a], g[b], d):
                x, y = ids[a], ids[b]
                graph[x].add(y)
                graph[y].add(x)
                if a == I or a == T or b == I or b == T:
                    narrow[x].add(y)
                    narrow[y].add(x)
        geom = propagate(graph, geom)
        func = func.intersection(graph)
        loose = loose.intersection(graph)
        local = propagate(narrow, local)
        assert func <= loose <= geom and local <= geom
        for key, alive in [('chainLost', local), ('wideLost', narrow),
                           ('geomLost', geom), ('funcLost', func), ('looseLost', loose)]:
            if not alive and not ct[key]:
                ct[key] = t

    # Only a forward event can transfer the two functional markers.
    # The physical configuration is already updated when propose returns, but
    # the callers are the pre-reaction active contacts. IDs and geometry stay
    # fixed in this event. Both work counters use markers BEFORE this transfer.
    score = Counter()
    local_work = Counter()
    for t in range(1, TIMES[-1] + 1):
        ev = propose(t)
        if ev is not None:
            k, i, j, z, u, callers = ev
            if k == 0 or k == 1 or k == 4:
                update_contacts(t)
            elif k == 3 and z <= 4 and callers:
                user = ids[i]
                upstream = {ids[v] for v in callers}
                fresh = {person for person in upstream if person > initial}
                if t > 2048 and ct['igone'] and ct['tgone'] and user > initial and fresh:
                    fixed = (i == T and I in callers and ids[I] > initial)
                    score['any'] += 1
                    score['fix'] += fixed
                    if fixed:
                        local_work['success'] += 1
                        local_work['linked'] += user in local and ids[I] in local
                    for name, marked in [('G', geom), ('R', func), ('U', loose)]:
                        if user in marked:
                            score['any'+name] += bool(fresh & marked)
                            score['fix'+name] += fixed and ids[I] in marked
                if upstream & loose:
                    loose.add(user)
                if upstream & func and u >= forward_rate(len(upstream)-1):
                    func.add(user)
                assert func <= loose <= geom
        if t in old:
            expected = old[t]
            values = dict(E0=e0, E=E, h=hist, rng=rng, bathwork=work,
                          heat=E-e0-work, F1=g.count(9))
            assert E == energy(g, range(64))
            assert len(set(ids)-{0}) == sum(bool(x) for x in ids)
            for key in ('igone', 'tgone', 'recover', 'chainLost', 'wideLost',
                        'inF', 'outF', 'fwd', 'rev'):
                values[key] = ct[key]
            for key in ('success', 'linked'):
                values[key] = local_work[key]
            for key, value in values.items():
                assert value == int(expected[key]), (study, rng, mode, t, key, value, expected[key])
            local_work.clear()
    assert ct['igone'] and ct['tgone']
    assert score['fixR'] <= score['fixU'] <= score['fixG'] <= score['fix']
    assert score['anyR'] <= score['anyU'] <= score['anyG'] <= score['any']
    final = {k: score[k] for k in ('any','anyG','anyR','anyU','fix','fixG','fixR','fixU')}
    final.update(igone=ct['igone'], tgone=ct['tgone'], recover=ct['recover'], hash=hist, rng=rng)
    for name, value in final.items():
        assert value == int(branch[name]), (study, seed, bath, frame, rep, mode, name, value, branch[name])
    return f"PASS N {study.upper()} seed {seed} bath {bath} frame {frame} rep {rep} mode {mode}"


def worker(item):
    return replay(*item)


def samples():
    selected = {}
    for study, start in [('l', 12642001), ('m', 12643001)]:
        for bath in [1, 3]:
            first = strong = None
            for seed in range(start, start + 64):
                for row in read(f'mobile_n_{seed}_{bath}.csv'):
                    if first is None:
                        first = row
                    if int(row['anyR']):
                        strong = row
                        break
                if strong is not None:
                    break
            assert first is not None, (study, bath, 'no eligible branches')
            for row in (first, strong):
                if row is not None:
                    selected[row['z'], row['mode']] = study, row
    return list(selected.values())


def main():
    if not __debug__:
        raise SystemExit("Assertions are required; run Python without -O.")
    from concurrent.futures import ProcessPoolExecutor
    jobs = samples()
    with ProcessPoolExecutor(max_workers=min(6, len(jobs))) as pool:
        lines = list(pool.map(worker, jobs))
    for line in lines:
        print(line)
    print(f'PASS N {len(lines)} branches, {4*len(lines)} historical checkpoints, 8 work counters per branch')


if __name__ == '__main__':
    main()

