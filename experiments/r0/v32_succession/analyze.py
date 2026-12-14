"""Audit observed context-law branches and summarize all paired parents.

Usage: python analyze.py P3_RAW OVERLAP_RAW OUT
All event counts include zero-hit branches. An event may have several origins
among its neighbors, so with_p, with_c and with_old are not exclusive.
"""
import hashlib
import json
from pathlib import Path
import sys

import pandas as pd
from scipy.stats import t

KEY = ['h', 'w', 'r', 'arm', 'phase']
ENDS = ['old', 'psame', 'pnew', 'csame', 'cnew']
EDGES = ['p_edges', 'c_edges', 'old_edges']
METRICS = ['alive', 'chem', 'local', *ENDS, 'hits', 'with_p', 'with_c',
           'with_old', *EDGES]
P3 = 'b7e5f79e869396a94f6f043aa2ceea297a67c68cc34e9da33cf44e733e5c2e5c'
OVERLAP = '0787835826bca0c60b2cd309867b1b96c7eb668b285778be7bf0d91aeb75ded9'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def validate(p3, overlap, out):
    paths = [p3/'branches.csv', overlap/'exposure.csv', out/'succession.csv']
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    check(hashes['branches.csv'] == P3 and hashes['exposure.csv'] == OVERLAP,
          'Reference input differs from archived P3 or overlap output')
    f = pd.read_csv(paths[2], dtype={'hash': str})
    check(list(f) == KEY + ['hash', *METRICS], 'Unexpected succession schema')
    check(len(f) == 512*4*4*2*3 and not f.duplicated(KEY).any(), 'Key coverage')
    check(not f.isna().any().any(), 'Missing observations')
    check(all(pd.api.types.is_integer_dtype(f[c]) for c in METRICS), 'Count types')
    check((f[METRICS] >= 0).all().all(), 'Negative counts')
    indexed = f.set_index(KEY).sort_index()
    for path, columns, rename in [
        (paths[0], ['hash', 'alive', 'chem', 'local'], {}),
        (paths[1], ['hash', 'alive', 'chem', 'survivors', 'births'],
         {'survivors': 'old', 'births': 'hits'}),
    ]:
        cols = KEY + columns + (['m'] if path == paths[0] else [])
        ref = pd.read_csv(path, usecols=cols, dtype={'hash': str})
        if 'm' in ref:
            ref = ref[(ref.m == 2) & ref.arm.isin(['L', 'R'])]
        aligned = ref.set_index(KEY)[columns].rename(columns=rename).sort_index()
        pd.testing.assert_frame_equal(indexed[aligned.columns], aligned, check_exact=True)
    check((f[ENDS].sum(axis=1) == f.local).all() and f.local.le(2).all(),
          'Endpoint classes do not partition occupied local positions')
    check((f.chem == (f.hits > 0)).all(), 'Chemical indicator inconsistent with hits')
    for kind in ['p', 'c', 'old']:
        events, edges = f['with_'+kind], f[kind+'_edges']
        check((events <= f.hits).all() and (events <= edges).all()
              and (edges <= 4*events).all(), 'Neighbor counts for ' + kind)
    f['adjacent_edges'] = f[EDGES].sum(axis=1)
    check((f.adjacent_edges <= 4*f.hits).all(), 'Target valence')
    f['passive_end'] = f.psame + f.pnew
    f['chemical_end'] = f.csame + f.cnew
    f['same_end'] = f.psame + f.csame
    f['new_end'] = f.pnew + f.cnew
    return f, hashes


def paired(frame):
    names = [c for c in frame if c not in KEY + ['hash']]
    groups = frame.groupby(['h', 'arm'])[names]
    check(len(groups) == 512 and (groups.size() == 16).all(), 'Unbalanced parents')
    parents = groups.mean()
    left = parents.xs('L', level='arm')
    right = parents.xs('R', level='arm')
    check(len(left) == 256 and left.index.equals(right.index), 'Parent pairing')
    d = right - left
    delta, se = d.mean(), d.sem(ddof=1)
    radius = t.ppf(0.975, len(d)-1) * se
    stats = pd.DataFrame(dict(L=left.mean(), R=right.mean(), delta=delta, se=se,
                              lo=delta-radius, hi=delta+radius, n=len(d)))
    return dict(totals=frame.groupby('arm')[names].sum().to_dict(orient='index'),
                metrics=stats.to_dict(orient='index'))


def main(p3, overlap, out):
    frame, hashes = validate(p3, overlap, out)
    results = {}
    for b, bath in enumerate(['EQ', 'DRIVE']):
        results[bath] = {}
        for j, phase in enumerate(['early', 'middle', 'late']):
            sub = frame[(frame.h//256 == b) & (frame.phase == j)]
            results[bath][phase] = paired(sub)
    summary = dict(pass_checks=True, rows=len(frame), branches=len(frame)//3,
                   sha256=hashes, outcomes=results,
                   units='Per branch, including zero hits. Endpoint counts cover two positions.',
                   interval='R minus L, descriptive paired 95% t across 256 parent means per bath.',
                   scope='Same trajectories. Neighbor origins at hits may overlap. No causal attribution.')
    with (out/'summary.json').open('x', encoding='utf8') as fp:
        json.dump(summary, fp, indent=2, allow_nan=False)
        fp.write('\n')
    print('Verified', len(frame), 'rows in', len(frame)//3, 'branches')


if __name__ == '__main__':
    main(*(Path(x).resolve(strict=True) for x in sys.argv[1:]))
