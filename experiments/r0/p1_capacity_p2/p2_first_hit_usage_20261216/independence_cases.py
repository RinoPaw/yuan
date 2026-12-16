"""Offline tests for mother_audit.lint; no draws, seeds, engine or trajectories."""
import hashlib
import runpy
import sys
from copy import deepcopy
from fractions import Fraction as Q
from math import comb
from pathlib import Path

SHA = '411e5fa5b6da392c039c7d3d4474911f0251bc9cb18a2c3d2c13ee2ac9c7b6bc'
REVIEW = ['METADATA_ONLY_REVIEW_REQUIRED']


def fixture(n):
    # Abstract positions in a test ledger. Limits have no physical units.
    plan = tuple('toy-mother-%02d' % i for i in range(n))
    rows = [dict(id=m, root_law_ref='toy-law', isolation_ref='toy-scope',
                 root={m+'/root'}, fixed_empty=True, prefix=set(), bath=set(),
                 bath_ref='toy-constant', other=set(), stream_ref='toy-map',
                 streams=[('toy-space', 16, 8*i, 8*i+8)])
            for i, m in enumerate(plan)]
    return plan, rows


def checks(lint, n):
    plan, rows = fixture(n)
    assert lint(plan, rows) == REVIEW
    # Each separate case is unresolved, including all review-only returns.
    tests = {}
    bad = deepcopy(rows)
    for r in bad[:2]:
        r['root'].add('common-master')
    tests['root'] = (bad, ['M4'])
    bad = deepcopy(rows)
    bad[1]['streams'] = [('toy-space', 16, 7, 16)]
    tests['overlap'] = (bad, ['M5'])
    bad = deepcopy(rows)
    for r in bad[:2]:
        r.update(prefix={'snapshot'}, fixed_empty=False)
    tests['initial'] = (bad, ['M2', 'M4'])
    bad = deepcopy(rows)
    for r in bad[:2]:
        r['bath'] = {'weather'}
    tests['bath-outside'] = (deepcopy(bad), ['M3', 'M4'])
    for r in bad[:2]:
        r['root'].add('weather')
    tests['bath-declared'] = (bad, ['M4'])
    bad = deepcopy(rows)
    bad[1]['streams'] = [('alias-of-toy-space', 16, 7, 16)]
    tests['unresolved-alias'] = (bad, REVIEW)
    bad = deepcopy(rows)
    bad[0].update(fixed_empty='false', root_law_ref=' ')
    tests['ill-typed'] = (bad, REVIEW)
    tests['latent-batch-law'] = (rows, REVIEW)
    for label, (candidate, expected) in tests.items():
        actual = lint(plan, candidate)
        if actual != expected:
            raise AssertionError((n, label, expected, actual))
        print(n, label, ','.join(actual), 'UNRESOLVED')


def witness(n):
    # Pairwise independent stratum labels. All arithmetic exact. No W evaluation.
    p = Q(1, 10)
    m, v = n*p, n*(n-1)*p*p
    w4, w5 = (4*m-v)/4, (v-3*m)/5
    law = {0: 1-w4-w5, 4: w4, 5: w5}
    assert min(law.values()) >= 0 and sum(law.values()) == 1
    assert all(Q((x-4)*(x-5), 20) >= int(x == 0) for x in range(n+1))
    assert law[0] == (v-8*m+20)/20 == {32: Q(27,125), 39: Q(181,1000)}[n]
    pair = [sum(w*Q(comb(n-2, k-a-b), comb(n,k)) for k,w in law.items()
                if 0 <= k-a-b <= n-2) for a,b in [(0,0),(0,1),(1,0),(1,1)]]
    assert pair == [Q(x,100) for x in (81,9,9,1)]
    print(n, 'P(X=0,4,5)', *(str(x) for x in law.values()),
          'pair 00/01/10/11', *(str(x) for x in pair),
          'joint-zero', str(law[0]), 'iid-zero %.9f' % float((1-p)**n))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('do not use -O')
    src = (Path(sys.argv[1]) if len(sys.argv) == 2 else
           Path(__file__).resolve().parent.parent/'p2_evidence_route_20261216'/'mother_audit.py')
    if hashlib.sha256(src.read_bytes()).hexdigest() != SHA:
        raise SystemExit('mother_audit.py differs from 347b127; inspect before replay')
    lint = runpy.run_path(str(src))['lint']
    for count in (32, 39):
        checks(lint, count)
        witness(count)
