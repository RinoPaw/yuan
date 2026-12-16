"""Exact second-proposal response on existing snapshots. No fitting or new Monte Carlo draws."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import io
import json
from pathlib import Path
import statistics
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'v32_p2'))
from build import compile_cpp, SUFFIX

PARTS = ['full', 'own', 'adj_forward', 'adj_reverse', 'site', 'passive']
FIELDS = ['h', 'm', 'contrast', 'metric', 'first', 'keep', 'cut', *PARTS, 'error']


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def evaluate(out):
    with (out/'selected.csv').open(newline='') as f:
        lines = [' '.join(row[k] for k in ('h', 'b', 'd', 'sites', 'bits'))+'\n'
                 for row in csv.DictReader(f)]
    with (out/'hazards.csv').open(newline='') as f:
        initial = {(int(row['h']), int(row['m'])): float(row['birth'])
                   for row in csv.DictReader(f) if row['arm']=='K'}
    assert len(initial) == len(lines)*2

    def run(chunk):
        return subprocess.run([out/('second'+SUFFIX)], input=''.join(chunk),
                              text=True, stdout=subprocess.PIPE, check=True).stdout

    compile_cpp(out, HERE/'second.cpp', 'second')
    with ThreadPoolExecutor(20) as pool:
        body = ','.join(FIELDS)+'\n'+''.join(pool.map(run, (lines[i::40] for i in range(40))))
    keys = set()
    buckets = defaultdict(list)
    error = 0
    for row in csv.DictReader(io.StringIO(body)):
        h, m = int(row['h']), int(row['m'])
        c, metric = row['contrast'], row['metric']
        key = h, m, c, metric
        assert key not in keys and (h, m) in initial and c in ('KL', 'RK') and metric in ('birth', 'net')
        keys.add(key)
        if metric=='birth':
            assert abs(initial[h, m] - float(row['first'])) <= 1e-14
        error = max(error, float(row['error']))
        assert abs(sum(float(row[k]) for k in PARTS[1:])-float(row['full'])) <= 1e-14
        buckets['DRIVE' if h>=8192 else 'EQ', f'm{m}', c, metric].append(row)
    assert len(keys)==8*len(lines) and error<=1e-14
    result = {}
    for (bath, mode, arm, metric), rows in sorted(buckets.items()):
        group = result.setdefault(bath, {}).setdefault(mode, {}).setdefault(arm, {})
        table = group[metric] = {}
        for k in PARTS:
            col = [float(row[k]) for row in rows]
            table[k] = dict(n=len(col), mean=statistics.mean(col),
                            positive=sum(v>1e-14 for v in col), negative=sum(v < -1e-14 for v in col),
                            near_zero=sum(abs(v)<=1e-14 for v in col))
    dest = out/'second.csv'
    with dest.open('x', newline='') as f:
        f.write(body)
    return {'pass': True, 'states': len(lines), 'rows': len(keys), 'max_error': error,
            'units': 'Expectation on proposal 2 only. Signs use a 1e-14 numerical tolerance.',
            'results': result, 'sha256': {p.name: digest(p) for p in
            (dest, out/'zone.hpp', out/'selected.csv', out/'hazards.csv', HERE/'second.py', HERE/'second.cpp')}}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder = Path(sys.argv[1]).resolve(strict=True)
    data = evaluate(folder)
    with (folder/'second.json').open('x', encoding='utf8') as f:
        json.dump(data, f, indent=2)
        f.write('\n')
    print({k:v for k,v in data.items() if k not in ('results','sha256')})
