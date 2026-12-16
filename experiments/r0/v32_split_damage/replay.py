"""Check the first eligible parent in each bath, replicate zero, all six arms.

Use the native transition kernel but no native outcome counters. Reconstruct
the observables from successive accepted configurations and proposal keys.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / 'continuous_life/substrate'
BASE = HERE.parent / 'v32_successor_effect'
# Load the shared state reconstruction and hazard functions under a distinct
# module name because this entry point is also called replay.py.
sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location('successor_replay', BASE/'replay.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
sys.path.pop(0)
SPLIT = ('f3', 'r3', 'f5', 'r5', 'f7', 'r7')
EXPECTED = ('K', 'L', 'R')


def inputs(folder):
    first = {}
    for row in base.read(folder/'selected.csv'):
        h = int(row['h'])
        assert 0 <= h < 32768 and int(row['w']) == 0
        bath = int(h >= 8192)
        if bath not in first or h < int(first[bath]['h']):
            first[bath] = row
    assert set(first) == {0, 1}
    selected = {int(row['h']): row for row in first.values()}
    ref = {}
    for row in base.read(folder/'branches.csv'):
        h = int(row['h'])
        if h not in selected or int(row['r']) != 0:
            continue
        assert int(row['w']) == 0 and int(row['phase']) == 1
        assert int(row['seed']) == 90000000+256*h
        assert int(row['origin']) == int(selected[h]['origin']) == int(selected[h]['prev_origin']) == 7
        key = h, int(row['m']), row['arm']
        assert key not in ref
        ref[key] = row
    assert set(ref) == {(h, m, arm) for h in selected for m in (1, 2) for arm in EXPECTED}
    return selected, ref


def inspect_branch(events, row, m, arm, digest, ref):
    h, b, d = (int(row[k]) for k in ('h', 'b', 'd'))
    forbidden = set(base.EDGES[b] + base.EDGES[d])
    shell = set().union(*(base.NEAR[i] for i in base.EDGES[b])) - forbidden

    def zone(sites):
        return sites.isdisjoint(forbidden) and bool(sites & shell)

    s, bound, energy, legal = base.state(row['sites'], row['bits'])
    assert {b, d} <= bound and b != d
    assert (energy, len(legal), len(bound)) == tuple(int(row[k]) for k in ('E', 'K', 'B'))
    sums = dict.fromkeys(base.FIELDS + SPLIT, 0)
    accepted = last = support = 0
    pulse = False
    pieces = []
    for line in events:
        fields = line.split()
        end = fields[0] == 'check'
        tick = int(fields[1] if end else fields[0])
        assert last <= tick <= 4096
        if tick > last:
            # Account for every proposal up to and including the accepted one.
            rate = base.hazard(s, legal, bound, zone, m)
            support += (tick-last)*int(rate > 0)
            pieces.append((tick-last)*rate)
        if end:
            assert tick == 4096 and int(fields[2]) == digest
            break
        slot, i, o = map(int, fields[1:4])
        after, bits, new_energy, valid = base.state(*fields[4:])
        changed = {j for j in range(64) if s[j] != after[j]}
        flips = bound ^ bits
        assert len(flips) == int(slot in (6, 7))
        edge = next(iter(flips), -1)
        if edge >= 0:
            assert base.PAIR[frozenset((i, i+base.DIRECTION[o % 4]))] == edge
        df, dw = (after.count(x)-s.count(x) for x in (9, 10))
        dm = s.count(0)-after.count(0)-df-dw
        chemical = dw != 0 and df == -dw
        assert chemical == (slot in (3, 5, 7))
        work = 0
        if slot == 4:
            assert abs(dm)+abs(df)+abs(dw) == 1
            work = -20*dm + (24*df-12*dw if h >= 8192 else 6*(df+dw))
        else:
            assert dm == 0 and df+dw == 0
        for value in (tick, slot, i, o, new_energy-energy, len(valid)-len(legal), work, edge):
            digest = ((digest ^ (value & base.MASK))*1099511628211) & base.MASK

        if tick == 0:
            assert arm != 'K' and not pulse and not changed
            assert slot == 6 and edge == (b if arm == 'L' else d) and bits == bound-{edge}
            assert energy == new_energy and legal == valid and work == 0
            pulse = True
        else:
            assert tick > last and pulse == (arm != 'K')
            accepted += 1
            sums['work'] += work
            sums['abswork'] += abs(work)
            if chemical:
                assert abs(dw) == 1
                sums['gross'] += 1
                sums['slot7'] += slot == 7
                if slot == 7:
                    assert (dw > 0) == (edge in bits)
                    sums['direct'] += int(dw > 0 and edge != b and edge in base.CONTACTS[b])
                    # The second contact endpoint can remain chemically unchanged.
                    changed.update(base.EDGES[edge])
                assert len(changed) == (2 if slot == 3 else 3)
                if zone(changed):
                    sums['net'] += dw
                    sums['birth'] += int(slot == 7 and dw > 0)
                    sums[('f' if dw > 0 else 'r') + str(slot)] += 1
        s, bound, energy, legal, last = after, bits, new_energy, valid, tick
    else:
        raise ValueError('Incomplete branch trace')

    assert pulse == (arm != 'K') and sums['birth'] == sums['f7']
    assert sums['net'] == sum(sums[f]-sums[r] for f,r in zip(SPLIT[::2], SPLIT[1::2]))
    sums.update(support=support, present=int(b in bound), hash=digest)
    for k, value in sums.items():
        assert int(ref[k]) == value, (h, m, arm, k, value, ref[k])
    prob = math.fsum(pieces)
    err = abs(prob-float(ref['prob']))
    assert err < 1e-11, (h, m, arm, 'prob', err)
    return dict(h=h, w=0, r=0, m=m, arm=arm, accepted=accepted, prob=prob,
                prob_error=err, **sums)


def replay(out):
    chosen, refs = inputs(out)
    lines = ''.join(' '.join(row[k] for k in ('h','t','b','d','sites','bits'))+'\n'
                    for h,row in sorted(chosen.items()))
    core = out/'v31_core.hpp'
    assert core.read_bytes() == (SRC/'v31.cpp').read_bytes().replace(
        b'\r\n', b'\n').split(b'\nint main(')[0]+b'\n'
    exe = out/('replay_states.exe' if os.name == 'nt' else 'replay_states')
    subprocess.run([os.environ.get('CXX', 'g++'), '-std=c++17', '-O3', '-I', str(out),
                    '-I', str(SRC), str(HERE/'replay.cpp'), '-o', str(exe)], check=True)
    run = subprocess.run([str(exe)], input=lines, text=True, stdout=subprocess.PIPE, check=True)
    events = iter(run.stdout.splitlines())
    details = []
    for line in events:
        tag, parent, law, arm, initial = line.split()
        assert tag == 'begin'
        h, m = int(parent), int(law)
        ref = refs.pop((h,m,arm))
        details.append(inspect_branch(events, chosen[h], m, arm, int(initial), ref))
    assert not refs and len(details) == 12
    files = (HERE/'replay.cpp', HERE/'replay.py', BASE/'replay.py', BASE/'hazard.py',
             SRC/'v3.cpp', SRC/'v32.cpp', core, out/'selected.csv', out/'branches.csv')
    return {'pass': True, 'parents': sorted(chosen), 'branches': len(details), 'rows': len(details),
            'accepted_events': sum(d['accepted'] for d in details), 'pulses': 8,
            'max_abs_prob_error': max(d['prob_error'] for d in details),
            'checks': [*base.FIELDS, *SPLIT, 'support', 'prob', 'present', 'hash'],
            'details': details,
            'scope': 'First selected parent per bath, replicate 0, 4096 steps. Shared native '
                     'kernel, separate Python measurements. Hashes start at parent digest. '
                     'Does not independently validate parent selection, rejected RNG or other branches.',
            'sha256': {(p.relative_to(HERE.parents[1]).as_posix() if p.is_relative_to(HERE.parents[1])
                        else p.name): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    folder = Path(sys.argv[1]).resolve(strict=True)
    dest = folder/'replay.json'
    if dest.exists():
        raise FileExistsError(dest)
    result = replay(folder)
    with dest.open('x', encoding='utf8') as f:
        f.write(json.dumps(result, indent=2)+'\n')
    print({k:v for k,v in result.items() if k not in ('details','sha256')})
