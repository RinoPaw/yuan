"""O. Read-only replay of one eligible matched continuation in each study/bath.

The independent Python sampler below is shared with mobile_check.py (N).
O does its own bookkeeping with sets of material IDs, using no C++ state.
Checks of unusual observations here are for implementation, not evidence.
"""
import math
from collections import Counter
from mobile_check import (read, energy, joined, forward_rate, MASK, TIMES,
                          NB, DIR, BATHS, EDGES)

LABELS = tuple(a+b for a in "ACHI" for b in "UR")


def depth(i):
    y, x = divmod(i, 8)
    return min(x, y, 7-x, 7-y)


def alternative(g, i, t):
    """Choose a disjoint edge independently from current degrees and depths."""
    edges = [(x,y) for x in range(64) for y,d in NB[x].items()
             if joined(g[x], g[y], d)]
    degree = Counter(x for x,_ in edges)
    result = []
    for x,y in edges:
        if {x,y} & {i,t} or (g[x]>4)!=(g[i]>4) or (g[y]>4)!=(g[t]>4):
            continue
        loss = sum(abs(depth(a)-depth(b))+abs(degree[a]-degree[b])
                   for a,b in ((i,x),(t,y)))
        result.append((loss,x,y))
    return min(result, default=(-1,-1,-1))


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

    prior, = (r for r in read('mobile_n_'+label)
              if int(r['z']) == rng and int(r['mode']) == mode)
    fuel = {v: 'stock' for v in range(64) if g[v] == 9}
    score = Counter()
    tags = {}
    for t in range(1, TIMES[-1] + 1):
        ev = propose(t)
        if ev is not None:
            k, i, j, z, u, callers = ev
            # Follow actual fuel provenance, independently of material labels.
            if k == 4:
                fuel.pop(i, None)
                if g[i] == 9:
                    fuel[i] = 'F'
            elif k == 0 and z == 9:
                fuel[j] = fuel.pop(i)
            elif k == 3:
                if z > 4:
                    fuel[j] = 'W'
                else:
                    source = fuel.pop(j)
            if (not tags and t <= 2048 and ids[I] == idI and ids[T] == idT
                    and joined(g[I], g[T], NB[I][T])):
                ct['recover'] = t
                alt = alternative(g, I, T)
                assert alt == tuple(int(prior[f]) for f in ('match','ai','at'))
                assert alt[0] == int(branch['match']) and alt[0] >= 0
                control = {ids[alt[1]], ids[alt[2]]}
                tags = {name: ({idI, idT}, control.copy()) for name in LABELS}
            if tags:
                # Rebuild the available holders with their IDs after moves;
                # loss applies even to isolated or inactive original members.
                if k in (0, 1, 4) and z <= 8 and g[i] <= 8:
                    present = set(ids) - {0}
                    attached = set()
                    for x, y, d in EDGES:
                        if joined(g[x], g[y], d):
                            attached.update((ids[x], ids[y]))
                if k in (2, 3) or (k in (0, 1, 4) and z <= 8 and g[i] <= 8):
                    active = {p for v,p in enumerate(ids) if 5 <= g[v] <= 8}
                    keep = dict(A=active, C=attached, H=active | attached, I=present)
                    for name, (main, other) in tags.items():
                        main.intersection_update(keep[name[0]])
                        other.intersection_update(keep[name[0]])
                        if not main and not score[name+'Dead']:
                            score[name+'Dead'] = t
                if k == 3 and z <= 4 and callers:
                    user = ids[i]
                    upstream = {ids[v] for v in callers}
                    new = {p for p in upstream if p > initial}
                    if t > 2048 and ct['igone'] and ct['tgone'] and user > initial and new:
                        score['any'] += 1
                        for name, (main, other) in tags.items():
                            # No credit for a label acquired by this same reaction.
                            hit = user in main and bool(new & main)
                            alt_hit = user in other and bool(new & other)
                            score[name] += hit
                            score[name+'P'] += alt_hit
                            score[name+'J'] += hit and alt_hit
                            score[name+'Fin'] = int(hit)
                            score[name+'PFin'] = int(alt_hit)
                            if hit:
                                score[name+'First'] = score[name+'First'] or t
                                score[name+'Last'] = t
                                if source != 'stock':
                                    score[name+source] += 1
                    # R restricts transmission, not the terminal work test.
                    for name, groups in tags.items():
                        if name[1] == 'U' or u >= forward_rate(len(upstream)-1):
                            for marked in groups:
                                if marked & upstream:
                                    marked.add(user)
        if t in old:
            assert E == energy(g, range(64))
            assert set(fuel) == {i for i,x in enumerate(g) if x == 9}
            obs = dict(E0=e0, E=E, h=hist, rng=rng, bathwork=work,
                       heat=E-e0-work, F1=g.count(9))
            for key in ('igone','tgone','recover','fwd','rev','inF','outF'):
                obs[key] = ct[key]
            for key, value in obs.items():
                assert value == int(old[t][key]), (study, seed, t, key, value, old[t][key])
    assert ct['igone'] and ct['tgone'] and score['any'] > 0
    score.update(dict(recover=ct['recover'], hash=hist, rng=rng))
    checked = ['recover', 'hash', 'rng', 'any']
    for name, (main, other) in tags.items():
        score[name+'End'] = len(main)
        score[name+'PEnd'] = len(other)
        checked.extend(name+s for s in ('','P','J','F','W','First','Last','Dead','Fin','PFin','End','PEnd'))
    assert len(checked) == 100
    for key in checked:
        assert score[key] == int(branch[key]), (study, seed, bath, frame, rep, mode, key, score[key], branch[key])
    for kind in ('R','U'):
        for suffix in ('','P','J'):
            assert score['C'+kind+suffix] == int(prior['any'+suffix+kind])
    return (f'PASS O {study.upper()} {seed} bath={bath} frame={frame} rep={rep} mode={mode} '
            f"any={score['any']} IR/P/J={score['IR']}/{score['IRP']}/{score['IRJ']} "
            f"CR={score['CR']} HR={score['HR']} HU={score['HU']} CU={score['CU']}")


def samples():
    # Outcome-enriched software checks only. Never use this sample for inference.
    for study,seed in [('l',12642001), ('m',12643001)]:
        for bath in (1,3):
            # Cover both intervention arms as well as both environments.
            mode = 0 if study == 'l' else 3
            rows = [r for sd in range(seed, seed+64) for r in read(f'mobile_o_{sd}_{bath}.csv')
                    if int(r['mode']) == mode and int(r['match']) >= 0 and int(r['IRJ']) > 0]
            assert rows
            def rank(r):
                return tuple(int(r[name]) > 0 for name in ('CR','HR','CU','HU','AU')) + (int(r['IRJ']),)
            yield study, max(rows, key=rank)


def worker(item):
    return replay(*item)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Python assertions must be enabled.')
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        for result in pool.map(worker, samples()):
            print(result)
    print('PASS O: four branches, 16 archived physical checkpoints, 8 x 12 observer fields per branch')

