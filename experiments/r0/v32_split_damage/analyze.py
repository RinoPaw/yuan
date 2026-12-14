"""Predeclared parent-level comparisons. One terminal record per 4096-step branch."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import t

PRIMARY = {'birth': ('KL2', 'deltaKL'), 'net': ('KL2', 'deltaKL', 'deltaRK', 'I')}
ARMS = ('K', 'L', 'R')
METRICS = ('birth', 'net', 'forward', 'reverse', 'f3', 'r3', 'f5', 'r5', 'f7', 'r7',
           'direct', 'support', 'prob', 'slot7', 'gross', 'work', 'abswork', 'present')
BATHS = ('EQ', 'DRIVE')


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(f):
    with f.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()


@lru_cache(None)
def cutoff(n, family):
    return float(t.ppf(1-0.025/family, n-1))


def interval(y, primary=False):
    n = len(y)
    family = 6 if primary else 1
    mu = float(y.mean()) if n else None
    result = dict(n=n, mean=mu, sd=None, lo=None, hi=None, half=None, level=1-.05/family)
    if n >= 2:
        sd = float(y.std(ddof=1))
        half = cutoff(n, family)*sd/n**.5
        result.update(sd=sd, half=half, lo=mu-half, hi=mu+half)
    return result


def contrast(x):
    # x has parent, law, and arm axes. Form each difference before estimating its variance.
    k, l, r = np.moveaxis(x, 2, 0)
    a, b, c = k-l, r-k, r-l
    differences = dict(KL1=a[:, 0], KL2=a[:, 1], RK1=b[:, 0], RK2=b[:, 1],
                       D1=c[:, 0], D2=c[:, 1], deltaKL=a[:, 1]-a[:, 0],
                       deltaRK=b[:, 1]-b[:, 0], I=c[:, 1]-c[:, 0])
    require(np.allclose(differences['I'], differences['deltaKL']+differences['deltaRK'],
                        rtol=1e-12, atol=1e-12), 'interaction decomposition')
    return differences


def summarize(x, drive):
    out = {}
    for j, metric in enumerate(METRICS):
        y = x[..., j]
        means = {f'm{i+1}': {arm: float(y[:, i, a].mean()) if len(y) else None
                             for a, arm in enumerate(ARMS)} for i in range(2)}
        result = {'means': means}
        for k, vector in contrast(y).items():
            result[k] = interval(vector, drive and k in PRIMARY.get(metric, ()))
        out[metric] = result
    if len(x):
        for k in ('KL1', 'KL2', 'RK1', 'RK2', 'D1', 'D2', 'deltaKL', 'deltaRK', 'I'):
            require(abs(out['forward'][k]['mean'] - out['reverse'][k]['mean']
                        - out['net'][k]['mean']) < 1e-12, 'signed counts')
    return out


def match(stats, drive):
    pairs = [(m, a, m, b) for m in ('m1', 'm2') for a, b in ('KL', 'RK', 'RL')]
    pairs.extend(('m2', a, 'm1', a) for a in ARMS)
    tests = {}
    for m, a, m0, b in pairs:
        comparisons = {}
        for k in ('slot7', 'abswork', 'work'):
            means = stats[k]['means']
            x, ref = means[m][a], means[m0][b]
            delta = (x-ref)/ref if ref else None
            gated = drive or k != 'work'
            ok = delta is not None and ref > 0 and x > 0 and abs(delta) <= .10
            comparisons[k] = dict(value=x, reference=ref, relative_difference=delta,
                                  gated=gated, passed=ok if gated else None)
        tests[f'{m}_{a}_vs_{m0}_{b}'] = comparisons
    return tests


def parent_means(out):
    data = pd.read_csv(out/'branches.csv', dtype={'hash': str}, float_precision='round_trip')
    selected = pd.read_csv(out/'selected.csv', usecols=['h'])
    parents = np.sort(selected.h.to_numpy())
    require(len(parents) == len(set(parents)) and len(data) == len(parents)*1536, 'branch total')
    data['forward'] = data.f3 + data.f5 + data.f7
    data['reverse'] = data.r3 + data.r5 + data.r7
    require((data.net == data.forward-data.reverse).all() and (data.birth == data.f7).all(),
            'flux identity')
    require((data.seed == 90000000+256*data.h+data.r).all() and data.r.between(0, 255).all()
            and not data.duplicated(['h', 'm', 'arm', 'r']).any(), 'paired replicates')
    groups = data.groupby(['h', 'm', 'arm'], sort=True)
    index = pd.MultiIndex.from_product([parents, (1, 2), ARMS], names=['h', 'm', 'arm'])
    sizes = groups.size()
    require(sizes.index.equals(index) and (sizes == 256).all(), 'incomplete cells')
    cells = groups[list(METRICS)].mean().to_numpy().reshape(len(parents), 2, 3, len(METRICS))
    require(np.isfinite(cells).all(), 'finite parent means')
    return parents, cells


def analyze(out):
    parents, cells = parent_means(out)
    checks = {name: json.loads((out/(name+'.json')).read_text('utf8'))
              for name in ('verify', 'hazard', 'replay', 'lineage')}
    require(checks['verify']['selected'] == checks['lineage']['selected'] == checks['hazard']['states'] == len(parents),
            'audited selection count')
    require(checks['replay']['branches'] == 12, 'replay coverage')
    audits = all(v['pass'] for v in checks.values())
    results, coverage, matching = {}, {}, {}
    for b, bath in enumerate(BATHS):
        use = (parents >= 8192) == b
        n = int(use.sum())
        total, minimum = [(8192, 64), (24576, 240)][b]
        coverage[bath] = dict(parents=n, screened=total, fraction=n/total, minimum=minimum,
                              passed=n >= minimum)
        results[bath] = summarize(cells[use], b == 1)
        matching[bath] = match(results[bath], b == 1)
    support = all(row['passed'] for row in coverage.values())
    matched = all(v['passed'] for bath in matching.values() for pair in bath.values()
                  for v in pair.values() if v['gated'])
    primary = {}
    for metric, labels in PRIMARY.items():
        primary[metric] = {}
        for k in labels:
            v = results['DRIVE'][metric][k].copy()
            limit = .010 if metric == 'birth' else .020
            v.update(target=limit, precise=v['half'] is not None and v['half'] <= limit)
            primary[metric][k] = v

    def verdict(items):
        if not (support and matched and audits):
            return 'descriptive_only'
        if not all(v['precise'] for v in items):
            return 'insufficient_precision'
        return 'positive' if all(v['lo'] > 0 for v in items) else 'not_positive'

    local = [primary[k][c] for k in PRIMARY for c in ('KL2', 'deltaKL')]
    decisions = dict(local=verdict(local), remote=verdict([primary['net']['deltaRK']]),
                     equal_dose=verdict([primary['net']['I']]))
    files = ['selected.csv', 'branches.csv', 'verify.json', 'hazard.json', 'replay.json', 'lineage.json']
    return dict(primary=primary, decisions=decisions, matching_ok=matched, support_ok=support,
                audits_ok=audits, coverage=coverage, matching=matching, results=results,
                branches=len(parents)*1536, rows=len(parents)*1536, proposals=32768000000+len(parents)*1536*4096,
                sha256={name: digest(out/name) for name in files},
                definitions=dict(window='1..4096', modes='m1 uniform, m2 context',
                                 contrasts='KL=K-L, RK=R-K, D=R-L, delta=m2-m1, I=D2-D1',
                                 intervals='paired parent t, Bonferroni over six DRIVE contrasts, otherwise 95%',
                                 units='events per branch, work in 1/20 kBT'))


if __name__ == '__main__':
    folder = Path(sys.argv[1]).resolve(strict=True)
    report = analyze(folder)
    with (folder/'summary.json').open('x', encoding='utf8') as f:
        json.dump(report, f, indent=2, allow_nan=False)
        f.write('\n')
    print(report['decisions'], report['coverage'], report['matching_ok'])
    for metric, rows in report['primary'].items():
        for name, v in rows.items():
            print(metric, name, v['mean'], v['lo'], v['hi'], v['precise'])
