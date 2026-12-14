"""Parent-paired statistical screen for the V3.2 successor intervention."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import t

BATHS = ('EQ', 'DRIVE')
PHASES = ('early', 'main', 'late')
ARMS = ('K', 'L', 'R')
METRICS = ('direct', 'birth', 'net', 'support', 'prob', 'slot7', 'gross', 'work', 'abswork', 'present')
PRIMARY = ('birth', 'net')
KEY = ['h', 'w', 'm', 'arm', 'r', 'phase']
ROWS = 2 * 3 * 4 * 3


def require(ok, cause):
    if not ok:
        raise ValueError(cause)


def load(path, chemical=False):
    repeats = 32 if chemical else 4
    rows = 2 * 3 * repeats * 3
    df = pd.read_csv(path, dtype={'hash': str}, converters={'prob': float})
    require(set(df) == set(KEY + ['origin', 'seed', 'hash', *METRICS]), 'column names')
    if not len(df):
        return np.empty((0, 3), int), np.empty((0, 2, 3, 3, len(METRICS)))
    require(not df.isna().any().any(), 'missing values')
    for k in set(df) - {'prob', 'arm', 'hash'}:
        require(pd.api.types.is_integer_dtype(df[k]), 'non-integer ' + k)
    require(df['hash'].str.fullmatch('[0-9]{1,20}').all()
            and df['hash'].map(int).max() < 2**64, 'invalid terminal hash')
    for k, lo, hi in [('h', 0, 16383 if chemical else 767), ('w', 0, 0 if chemical else 3),
                      ('m', 1, 2), ('r', 0, repeats-1),
                      ('phase', 0, 2), ('origin', 7 if chemical else 6, 7), ('present', 0, 1)]:
        require(df[k].between(lo, hi).all(), k + ' outside protocol')
    require(df.arm.isin(ARMS).all() and not df.duplicated(KEY).any(), 'branch keys')
    groups = df.groupby(['h', 'w'])
    require((groups.size() == rows).all() and (groups.origin.nunique() == 1).all(),
            'incomplete window or inconsistent origin')
    base_seed = 76000000+32*df.h if chemical else 1880001+16*df.h+4*df.w
    require((df.seed == base_seed+df.r).all(), 'unpaired seeds')
    require((df.direct >= 0).all() and (df.birth >= 0).all()
            and (df.direct+df.birth <= df.slot7).all() and (df.slot7 <= df.gross).all()
            and (df.net.abs() <= df.gross).all() and (df.work.abs() <= df.abswork).all(),
            'event or work accounting')
    main = df.phase == 1
    require((df.loc[~main, ['support', 'prob']] == -1).all().all(), 'unexpected opportunity fields')
    a = df.loc[main]
    require(a.support.between(0, 4096).all() and (a.prob >= 0).all()
            and (a.prob <= a.support).all() and ((a.prob > 0) == (a.support > 0)).all()
            and (a.birth <= a.support).all(), 'inconsistent downstream opportunity')
    # Sorted keys let each complete window have fixed axes: mode, arm, repeat, phase.
    df = df.sort_values(KEY)
    index = df[['h', 'w', 'origin']].to_numpy()[::rows]
    x = df[list(METRICS)].to_numpy(dtype=float).reshape(-1, 2, 3, repeats, 3, len(METRICS))
    for k in ['direct', 'birth', 'slot7', 'gross', 'abswork']:
        require((x[..., 0, METRICS.index(k)] <= x[..., 1, METRICS.index(k)]).all(),
                'main phase must include early ' + k)
    return index, x.mean(axis=3)


@lru_cache(None)
def critical(n, family):
    return float(t.ppf(1-.05/(2*family), n-1))


def interval(x, family=1):
    n = len(x)
    ans = dict(n=n, mean=float(x.mean()) if n else None, lo=None, hi=None,
               se=None, sd=None, level=1-.05/family)
    if n >= 2:
        sd = float(x.std(ddof=1))
        se = float(sd/np.sqrt(n))
        radius = critical(n, family)*se
        ans.update(lo=ans['mean']-radius, hi=ans['mean']+radius, sd=sd, se=se)
    return ans


def summarize(h, x, phase, primary=False):
    # Within each parent, average only the supported windows in this analysis.
    parents, idx, counts = np.unique(h, return_inverse=True, return_counts=True)
    y = np.zeros((len(parents), 2, 3, len(METRICS)))
    np.add.at(y, idx, x[:, :, :, phase, :])
    y /= counts[:, None, None, None]
    results = {}
    for k, metric in enumerate(METRICS):
        if phase != 1 and metric in ('support', 'prob'):
            continue
        K, L, R = (y[:, :, j, k] for j in range(3))
        d = R-L
        contrasts = dict(D1=d[:, 0], D2=d[:, 1], I=d[:, 1]-d[:, 0],
                         KL1=(K-L)[:, 0], KL2=(K-L)[:, 1],
                         RK1=(R-K)[:, 0], RK2=(R-K)[:, 1])
        means = {f'm{i+1}': {a: float(y[:, i, j, k].mean()) if len(y) else None
                             for j, a in enumerate(ARMS)} for i in range(2)}
        row = dict(means=means)
        for label, values in contrasts.items():
            adjust = primary and metric in PRIMARY and label in ('D2', 'I')
            row[label] = interval(values, 4 if adjust else 1)
        results[metric] = row
    return results


def match(main, drive):
    tests = {}
    for label, m, a, m0, a0 in [('R_vs_L_uniform', 'm1', 'R', 'm1', 'L'),
                                ('R_vs_L_context', 'm2', 'R', 'm2', 'L'),
                                ('context_vs_uniform_L', 'm2', 'L', 'm1', 'L'),
                                ('context_vs_uniform_R', 'm2', 'R', 'm1', 'R')]:
        tests[label] = {}
        for k in ['slot7', 'abswork', 'work']:
            means = main[k]['means']
            x, ref = means[m][a], means[m0][a0]
            diff = (x-ref)/ref if ref else None
            gated = drive or k != 'work'
            ok = diff is not None and ref > 0 and x > 0 and abs(diff) <= .1
            tests[label][k] = dict(value=x, reference=ref, relative_difference=diff,
                                   gated=gated, passed=ok if gated else None)
    return tests


def analyze(path, chemical=False):
    index, x = load(path, chemical)
    h, w, origin = index.T
    coverage, matching, results, by_origin = {}, {}, {}, {}
    for b, bath in enumerate(BATHS):
        if chemical:
            mask = h//8192 == b
            parents = int(mask.sum())  # exactly one w=0 per selected parent
            coverage[bath] = dict(parents=parents, screened=8192, fraction=parents/8192,
                                  passed=parents >= 64)
            results[bath] = {label: summarize(h[mask], x[mask], p, b == 1 and p == 1)
                             for p, label in enumerate(PHASES)}
            matching[bath] = match(results[bath]['main'], b == 1)
            continue
        mask = h//384 == b
        grid = np.zeros((384, 4), bool)
        grid[h[mask] % 384, w[mask]] = True
        parents = int(grid.any(axis=1).sum())
        fraction = float(grid.mean())
        missing = [(int(384*b+j), int(tick)) for j, tick in np.argwhere(~grid)]
        coverage[bath] = dict(windows=int(grid.sum()), windows_expected=1536, fraction=fraction,
                              parents=parents, missing_h_w=missing,
                              passed=parents == 384 and fraction >= .95)
        results[bath] = {label: summarize(h[mask], x[mask], p, b == 1 and p == 1)
                         for p, label in enumerate(PHASES)}
        matching[bath] = match(results[bath]['main'], b == 1)
        by_origin[bath] = {}
        for slot in (6, 7):
            use = mask & (origin == slot)
            by_origin[bath][str(slot)] = dict(parents=len(np.unique(h[use])), windows=int(use.sum()),
                                              results=summarize(h[use], x[use], 1))
    main = results['DRIVE']['main']
    primary = {k: {c: main[k][c] for c in ('D2', 'I')} for k in PRIMARY}
    lower_ok = all(v['lo'] is not None and v['lo'] > 0 for m in primary.values() for v in m.values())
    kl_ok = all(main[k]['KL2']['mean'] is not None and main[k]['KL2']['mean'] > 0 for k in PRIMARY)
    coverage_ok = all(c['passed'] for c in coverage.values())
    matching_ok = all(v['passed'] for m in matching.values() for tests in m.values()
                      for v in tests.values() if v['gated'])
    status = ('descriptive_only' if not coverage_ok else
              'inconclusive_matching' if not matching_ok else
              'screen_positive' if lower_ok and kl_ok else 'screen_not_positive')
    return dict(status=status, statistical_positive=status == 'screen_positive',
                coverage_ok=coverage_ok, matching_ok=matching_ok, all_lower_positive=lower_ok,
                kl_positive=kl_ok, primary=primary, coverage=coverage, matching=matching,
                results=results, by_origin=by_origin, branches=len(h)*(192 if chemical else 24),
                rows=len(h)*(576 if chemical else ROWS),
                branches_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                definitions=dict(phases=['1..1024', '1..4096', '4097..32768'],
                                 modes=['m1 uniform', 'm2 context'], units='work in 1/20 kBT',
                                 contrasts='D=R-L, I=D2-D1, KL=K-L, RK=R-K',
                                 intervals='Paired parent t, 98.75% for four primary tests, otherwise descriptive 95%.',
                                 scope='Statistical screen only. Physical and replay checks required separately.'))


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve(strict=True)
    result = analyze(out/'branches.csv', chemical='--chemical' in sys.argv[2:])
    with (out/'summary.json').open('x', encoding='utf-8') as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write('\n')
    print(json.dumps({k: result[k] for k in ('status', 'coverage_ok', 'matching_ok',
                                            'all_lower_positive', 'kl_positive', 'primary')}, indent=2))
