"""Cross-check all screened parents, selected states and branch join keys."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'v32_successor_effect'))
from verify import audit_state, check, rows, SELECTED, WINDOWS


def audit(out):
    keys = {(h, 0) for h in range(16384)}
    states = {}
    for line, row in rows(out/'selected.csv', SELECTED):
        key, s = audit_state(row, keys=keys, full_window=True)
        check(key not in states and s['origin'] == s['prev_origin'] == 7, f'selection {line}')
        states[key] = s
    counts = [Counter(), Counter()]
    seen = set()
    for line, row in rows(out/'windows.csv', WINDOWS):
        h, w, births, replaced, available, chosen = map(int, row)
        key = h, w
        check(key in keys and key not in seen, f'window {line}')
        seen.add(key)
        check(chosen == int(key in states), f'{key}: selection mismatch')
        stop = states[key]['t'] if chosen else 1000000
        check(stop-199999 >= births >= replaced >= available >= chosen, f'{key}: funnel')
        counts[h//8192].update(births=births, replaced=replaced, available=available, chosen=chosen)
    check(keys == seen, 'missing windows')
    with (out/'parents.txt').open() as f:
        for h in range(16384):
            snap, digest = f.readline().split(), f.readline().split()
            check(len(snap) >= 5 and int(snap[0]) == h and int(snap[2]) == 1000000, f'parent {h}')
            check(len(snap[-2]) == 64 and len(snap[-1]) == 112, f'configuration {h}')
            check(len(digest) == 2 and all(0 <= int(v) < 2**64 for v in digest), f'hash {h}')
        check(not f.read(), 'unexpected parents')
    with (out/'branches.csv').open(newline='') as f:
        n = Counter((int(r['h']), int(r['w'])) for r in csv.DictReader(f))
    check(n.keys() == states.keys() and all(v == 576 for v in n.values()), 'branch coverage')
    report = {}
    for bath, name in enumerate(('EQ', 'DRIVE')):
        group = [s for (h, _), s in states.items() if h//8192 == bath]
        hist = {k: dict(sorted(Counter(s[k] for s in group).items()))
                for k in ('inner', 'near', 'ready', 'matches', 'inverse')}
        report[name] = dict(parents=len(group), fraction=len(group)/8192, funnel=dict(counts[bath]),
                            histograms=hist, passed=len(group) >= 64)
    return {'pass': True, 'coverage': report, 'selected': len(states),
            'coverage_pass': all(r['passed'] for r in report.values()),
            'sha256': {f: hashlib.sha256((out/f).read_bytes()).hexdigest()
                       for f in ('selected.csv', 'windows.csv', 'parents.txt', 'branches.csv')},
            'scope': 'Static snapshot and record checks. No reconstruction of the first hit or earlier history.'}


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve(strict=True)
    result = audit(out)
    with (out/'verify.json').open('x', encoding='utf8') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    print({k: v['funnel'] for k, v in result['coverage'].items()})
