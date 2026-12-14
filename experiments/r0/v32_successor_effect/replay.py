"""Replay two fixed parent prefixes. Reuse only native transition sampling.
Python infers the observations from successive accepted configurations.
"""
from pathlib import Path
import csv
import hashlib
import json
import math
import os
import subprocess
import sys

sys.dont_write_bytecode = True
from hazard import EDGES, NEAR, INCIDENT, CONTACTS, UNIFORM, measure

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / 'continuous_life/substrate'
MASK = 2**64 - 1
BOUNDARIES = (1024, 4096, 32768)
FIELDS = ('direct', 'birth', 'net', 'slot7', 'gross', 'work', 'abswork')
PAIR = {frozenset(edge): b for b, edge in enumerate(EDGES)}
DIRECTION = (1, -8, -1, 8)


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def hazard(s, legal, bound, zone, law):
    # Iterate vacant material contacts, both possible initiators, then fuels.
    probs = []
    for edge in legal - bound:
        for i in EDGES[edge]:
            if s[i] > 4:
                continue
            active = sum(s[k] > 4 for j in INCIDENT[i] & legal for k in EDGES[j] if k != i)
            n = len(CONTACTS[edge] & bound)
            factor = UNIFORM if law == 1 else (1+n)/5
            rate = math.exp(min(0, (12*active-8)/20))*factor/6144
            for fuel in NEAR[i]:
                if s[fuel] == 9 and zone(set(EDGES[edge]) | {fuel}):
                    probs.append(rate)
    return math.fsum(probs)


def state(sites, bits):
    s = [int(x, 11) for x in sites]
    bound = {i for i, v in enumerate(bits) if v == '1'}
    energy, legal = measure(s)
    assert bound <= legal
    return s, bound, energy, legal


def replay(out, chemical=False):
    per_bath = 8192 if chemical else 384

    def seed(h, w):
        if chemical:
            return 76000000+32*h
        return 1880001+16*h+4*w

    selected = {}
    for row in read(out/'selected.csv'):
        h, w = int(row['h']), int(row['w'])
        key = h//per_bath
        if key not in selected or (h, w) < selected[key][:2]:
            selected[key] = h, w, row
    assert set(selected) == {0, 1}
    cases = {(h, w): row for h,w,row in selected.values()}
    refs = {}
    for r in read(out/'branches.csv'):
        h,w,rep,m,phase = (int(r[k]) for k in ('h','w','r','m','phase'))
        if (h,w) in cases and rep == 0:
            key = h,w,m,r['arm'],phase
            assert key not in refs
            refs[key] = r
    assert len(refs) == 36
    lines = []
    for (h,w),r in cases.items():
        lines.append(f"{h} {w} {r['t']} {r['b']} {r['d']} {seed(h, w)} "
                     f"{r['origin']} {r['sites']} {r['bits']}\n")
    core = out/'v31_core.hpp'
    assert core.read_bytes() == (SRC/'v31.cpp').read_bytes().replace(
        b'\r\n', b'\n').split(b'\nint main(')[0]+b'\n'
    exe = out/('replay_states.exe' if os.name == 'nt' else 'replay_states')
    subprocess.run([os.environ.get('CXX', 'g++'), '-std=c++17', '-O3', '-I', str(out),
                    '-I', str(SRC), str(HERE/'replay.cpp'), '-o', str(exe)], check=True)
    proc = subprocess.run([str(exe)] + (['chemical'] if chemical else []), input=''.join(lines), text=True, capture_output=True, check=True)
    details = []
    max_error = 0.0
    for line in proc.stdout.splitlines():
        fields = line.split()
        if fields[0] == 'begin':
            h, w, m = map(int, fields[1:4])
            arm, digest = fields[4], int(fields[5])
            r = cases[h,w]
            b, d = int(r['b']), int(r['d'])
            forbidden = set(EDGES[b]+EDGES[d])
            ring = set().union(*(NEAR[i] for i in EDGES[b])) - forbidden

            def zone(footprint):
                return footprint.isdisjoint(forbidden) and bool(footprint & ring)

            s, bound, E, legal = state(r['sites'], r['bits'])
            assert {b,d} <= bound and (E,len(legal),len(bound)) == tuple(int(r[j]) for j in ('E','K','B'))
            last = phase = accepted = support = 0
            prob = 0.0
            pulse = False
            metrics = dict.fromkeys(FIELDS, 0)
            continue
        checkpoint = fields[0] == 'check'
        t = int(fields[1] if checkpoint else fields[0])
        assert t >= last
        # Before an accepted event at tick t, the old state supplies the hazard
        # for t-last trials, including that trial. The early checkpoint is nested.
        if last < 4096 and t > last:
            dt = min(4096, t) - last
            rate = hazard(s, legal, bound, zone, m)
            support += dt*(rate > 0)
            prob += dt*rate
        if checkpoint:
            assert t == BOUNDARIES[phase] and digest == int(fields[2])
            assert pulse == (arm != 'K')
            ref = refs.pop((h,w,m,arm,phase))
            assert int(ref['seed']) == seed(h, w) and ref['origin'] == r['origin']
            expected = dict(metrics, present=int(b in bound), hash=digest,
                            support=support if phase == 1 else -1)
            for k, v in expected.items():
                assert int(ref[k]) == v, (h,w,m,arm,phase,k,v,ref[k])
            err = abs((prob if phase == 1 else -1) - float(ref['prob']))
            max_error = max(max_error, err)
            assert err < 1e-11, (h,w,m,arm,phase,err)
            if phase == 1:
                metrics = dict.fromkeys(FIELDS, 0)
            if phase == 2:
                details.append(dict(h=h,w=w,m=m,arm=arm,accepted=accepted,
                                    support=support,prob=prob))
            last = t
            phase += 1
            continue

        a, i, o = map(int, fields[1:4])
        after, bits, e, valid = state(*fields[4:])
        changed = {j for j in range(64) if s[j]!=after[j]}
        flips = bound ^ bits
        assert len(flips) == int(a in (6,7))
        edge = next(iter(flips), -1)
        if edge >= 0:
            assert PAIR[frozenset((i, i+DIRECTION[o%4]))] == edge
        df, dw = (after.count(x)-s.count(x) for x in (9,10))
        dm = s.count(0)-after.count(0)-df-dw
        is_reaction = dw != 0 and df == -dw
        assert is_reaction == (a in (3,5,7))
        work = -20*dm+((24*df-12*dw) if h>=per_bath else 6*(df+dw))
        if a != 4:
            work = 0
            assert dm == 0 and df+dw == 0
        else:
            assert abs(dm)+abs(df)+abs(dw)==1
        for x in (t,a,i,o,e-E,len(valid)-len(legal),work,edge):
            digest = ((digest ^ (x & MASK))*1099511628211) & MASK
        if t == 0:
            assert arm in ('L','R') and not pulse and not changed
            assert a == 6 and edge == (b if arm == 'L' else d) and bits == bound-{edge}
            assert work == 0 and e == E and valid == legal
            pulse = True
        else:
            assert t > last and pulse == (arm != 'K')
            accepted += 1
            metrics['work'] += work
            metrics['abswork'] += abs(work)
            if is_reaction:
                metrics['gross'] += 1
                metrics['slot7'] += a==7
                if a == 7:
                    assert (dw>0) == (edge in bits)
                    metrics['direct'] += int(dw>0 and edge!=b and edge in CONTACTS[b])
                    changed.update(EDGES[edge])
                assert len(changed) == (2 if a==3 else 3)
                if zone(changed):
                    metrics['net'] += dw
                    metrics['birth'] += int(a==7 and dw>0)
        s, bound, E, legal, last = after,bits,e,valid,t
    assert not refs and len(details)==12
    return dict(passed=True, **{'pass':True}, branches=len(details), rows=36, details=details,
                accepted_events=sum(x['accepted'] for x in details),
                pulses=8, max_abs_prob_error=max_error,
                checks=[*FIELDS,'support','prob','present','hash'],
                scope='First available parent and window per bath, r=0. Same native dynamics. '
                      'Python reconstructs event measures from consecutive states and keys. '
                      'Hashes start at the native parent digest. No independent validation of '
                      'parent selection, rejected RNG draws, or the full cohort.',
                sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        (HERE/'replay.cpp', HERE/'replay.py', HERE/'hazard.py', SRC/'v32.cpp',
                         core, out/'selected.csv', out/'branches.csv')})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder = Path(sys.argv[1]).resolve(strict=True)
    dest = folder/'replay.json'
    if dest.exists():
        raise FileExistsError(dest)
    result = replay(folder, chemical="--chemical" in sys.argv[2:])
    with dest.open('x',encoding='utf8') as f:
        f.write(json.dumps(result, indent=2)+'\n')
    print({k:v for k,v in result.items() if k not in ('details','sha256')})
