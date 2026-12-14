"""Verify split-damage raw.zip and independently recompute six DRIVE intervals."""
from collections import Counter
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import sys
import zipfile

from scipy.stats import t

REPS = 256
ARMS = ('K', 'L', 'R')
METRICS = {'birth': ('KL2', 'deltaKL'), 'net': ('KL2', 'deltaKL', 'deltaRK', 'I')}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def integrity(z):
    manifest = {}
    for line in z.read('SHA256SUMS').decode('utf8').splitlines():
        sha, name = line.split('  ', 1)
        require(name not in manifest and name != 'SHA256SUMS', ('duplicate', name))
        manifest[name] = sha
    require(Counter(z.namelist()) == Counter([*manifest, 'SHA256SUMS']), 'archive members')
    for name, sha in manifest.items():
        with z.open(name) as f:
            require(hashlib.file_digest(f, 'sha256').hexdigest() == sha, name)
    reports = {}
    for label in ('summary', 'verify', 'hazard', 'replay', 'lineage', 'second'):
        data = reports[label] = json.loads(z.read(label+'.json'))
        if label != 'summary' or 'pass' in data:
            require(data['pass'] is True, (label, 'verification failed'))
        for name, sha in data.get('sha256', {}).items():
            if name in manifest:
                require(sha == manifest[name], (label, name))
        if 'branches_sha256' in data:
            require(data['branches_sha256'] == manifest['branches.csv'], (label, 'branches.csv'))
    initial = reports['hazard']['input_sha256']
    for name in ('hazards', 'selected'):
        require(initial[name] == manifest[name + '.csv'], name + ' digest')
    return reports


def rows(z, name):
    with z.open(name) as f, io.TextIOWrapper(f, encoding='utf-8-sig', newline='') as stream:
        yield from csv.DictReader(stream)


def parent_sums(z):
    # A complete parent has six cells, each containing 256 distinct seeds.
    seen, sums = {}, {}
    for row in rows(z, 'selected.csv'):
        h = int(row['h'])
        require(0 <= h < 32768 and h not in seen and int(row['w']) == 0, ('selection', h))
        require(int(row['origin']) == int(row['prev_origin']) == 7, ('chemical pair', h))
        seen[h] = bytearray(6*REPS)
        sums[h] = {k: [0]*6 for k in METRICS}

    for row in rows(z, 'branches.csv'):
        h, m, r = int(row['h']), int(row['m']), int(row['r'])
        require(h in seen and row['w'] == '0' and row['phase'] == '1'
                and row['origin'] == '7' and m in (1, 2) and 0 <= r < REPS, ('key', h, m, r))
        cell = 3*(m-1) + ARMS.index(row['arm'])
        pos = REPS*cell+r
        require(not seen[h][pos] and int(row['seed']) == 90000000+REPS*h+r,
                ('duplicate or wrong seed', h, cell, r))
        seen[h][pos] = 1
        f3, r3, f5, r5, f7, r7 = (int(row[k]) for k in ('f3','r3','f5','r5','f7','r7'))
        net = f3-r3+f5-r5+f7-r7
        require(min(f3,r3,f5,r5,f7,r7) >= 0 and int(row['birth']) == f7
                and int(row['net']) == net, ('flux', h, cell, r))
        sums[h]['birth'][cell] += f7
        sums[h]['net'][cell] += net
    for h, cells in seen.items():
        require(all(cells), ('incomplete parent', h))
    return sums


def contrasts(cells):
    k1, l1, r1, k2, l2, r2 = cells
    dk = (k2-l2)-(k1-l1)
    dr = (r2-k2)-(r1-k1)
    interaction = (r2-l2)-(r1-l1)
    require(interaction == dk+dr, 'contrast decomposition')
    return {'KL2': k2-l2, 'deltaKL': dk, 'deltaRK': dr, 'I': interaction}


def verify_paths(z, parents, report):
    keys = set()
    bins = {}
    for row in rows(z, 'second.csv'):
        h, m, c, k = int(row['h']), int(row['m']), row['contrast'], row['metric']
        key = (h, m, c, k)
        require(key not in keys and h in parents and m in (1, 2)
                and c in ('KL', 'RK') and k in METRICS, ('second step key', key))
        keys.add(key)
        delta = (float(row['keep'])-float(row['cut']))*(1 if c == 'KL' else -1)
        parts = ('own', 'adj_forward', 'adj_reverse', 'site', 'passive')
        require(abs(delta-float(row['full'])) <= 1e-14
                and abs(delta-math.fsum(float(row[t]) for t in parts)) <= 1e-14,
                ('second step sum', key))
        require(float(row['passive']) == 0 and (m == 2 or
                float(row['adj_forward']) == float(row['adj_reverse']) == 0),
                ('exact zero', key))
        for term in ('full', *parts):
            label = ('DRIVE' if h >= 8192 else 'EQ', f'm{m}', c, k, term)
            bins.setdefault(label, []).append(float(row[term]))
    require(len(keys) == 8*len(parents) == report['rows'], 'path count')
    for (bath, mode, c, k, term), col in bins.items():
        res = report['results'][bath][mode][c][k][term]
        require(abs(math.fsum(col)/len(col)-res['mean']) < 1e-16
                and res['positive'] == sum(v > 1e-14 for v in col)
                and res['negative'] == sum(v < -1e-14 for v in col)
                and res['near_zero'] == sum(abs(v) <= 1e-14 for v in col), 'path summary')


def audit(path):
    with zipfile.ZipFile(path) as z:
        reports = integrity(z)
        sums = parent_sums(z)
        verify_paths(z, sums, reports['second'])
    summary = reports['summary']
    count = 6*REPS*len(sums)
    for item, key, expected in [(summary, 'branches', count), (summary, 'rows', count),
                                (reports['verify'], 'selected', len(sums)),
                                (reports['hazard'], 'states', len(sums))]:
        if key in item:
            require(item[key] == expected, ('count', key))
    drive = [v for h, v in sums.items() if h >= 8192]
    n = len(drive)
    require(n >= 2, 'insufficient independent parents for a t interval')
    cutoff = t.isf(.05/12, n-1)
    for metric, labels in METRICS.items():
        parents = [contrasts(v[metric]) for v in drive]
        for label in labels:
            y = [p[label]/REPS for p in parents]
            mean = statistics.mean(y)
            half = cutoff*statistics.stdev(y)/math.sqrt(n)
            rec = summary['primary'][metric][label]
            require(rec['n'] == n, (metric, label, 'n'))
            for key, value in [('mean', mean), ('lo', mean-half), ('hi', mean+half)]:
                require(abs(value-rec[key]) < 1e-12, (metric, label, key, value, rec[key]))
    print(path, len(sums), 'parents,', count, 'branches,', n, 'DRIVE parents, six paired intervals OK')


if __name__ == '__main__':
    for arg in sys.argv[1:] or [Path(__file__).with_name('raw.zip')]:
        audit(Path(arg).resolve(strict=True))
