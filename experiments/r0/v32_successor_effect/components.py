"""Post hoc accounting only. Replay the original main segment, check every key before aggregation."""
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'v32_p2'))
from build import compile_cpp, SUFFIX

KEY = ['h', 'w', 'r', 'm', 'arm']
ITEMS = [f'{s}{d}' for s in (3, 5, 7) for d in ('f', 'r')]
HEADER = KEY + ['seed'] + ITEMS + ['gross', 'hash']


def replay(out, kind):
    if not __debug__ or kind not in ('general', 'chemical'):
        raise ValueError('Enable assertions and specify general or chemical')
    assert not (out/'components.csv').exists() and not (out/'components.json').exists()
    compile_cpp(out, HERE/'components.cpp', 'components')
    inputs = [''] * 40
    with (out/'selected.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            fields = ('h', 'w', 't', 'b', 'd', 'origin', 'sites', 'bits')
            inputs[int(row['h']) % len(inputs)] += ' '.join(row[k] for k in fields)+'\n'

    def run(lines):
        return subprocess.run([out/('components'+SUFFIX), kind], input=lines,
                              text=True, stdout=subprocess.PIPE, check=True).stdout

    with ThreadPoolExecutor(20) as pool:
        body = ','.join(HEADER)+'\n'+''.join(pool.map(run, inputs))
    with (out/'components.csv').open('x', newline='') as f:
        f.write(body)
    return check(out, kind, body)


def check(out, kind, body):
    def key(row):
        return tuple(row[k] for k in KEY)

    expected = {}
    with (out/'branches.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            if row['phase'] == '1':
                assert key(row) not in expected
                expected[key(row)] = row
    count = len(expected)
    groups = [{}, {}]
    per_bath = 8192 if kind == 'chemical' else 384
    for row in csv.DictReader(io.StringIO(body)):
        ref = expected.pop(key(row))
        assert all(row[k] == ref[k] for k in ('hash', 'seed', 'gross')), key(row)
        fields = {k: int(row[k]) for k in ITEMS}
        fields['forward'] = sum(fields[k] for k in ITEMS[::2])
        fields['reverse'] = sum(fields[k] for k in ITEMS[1::2])
        fields['net'] = fields['forward']-fields['reverse']
        assert fields['net'] == int(ref['net']) and fields['7f'] == int(ref['birth']), key(row)
        h = int(row['h'])
        record = groups[h//per_bath].setdefault(h, {})
        record.setdefault(row['m']+row['arm'], []).append(fields)
    assert not expected
    summary = json.loads((out/'summary.json').read_text())
    assert count == summary['branches']
    report = {}
    for bath, parents in zip(('EQ', 'DRIVE'), groups):
        data = {}
        for name in [*ITEMS, 'forward', 'reverse', 'net']:
            d = []
            for h, cells in parents.items():
                stats = {}
                for m in ('1', '2'):
                    k, l, r = (statistics.mean(v[name] for v in cells[m+arm]) for arm in 'KLR')
                    stats.update({'KL'+m:k-l, 'RK'+m:r-k, 'D'+m:r-l})
                for label in ('KL', 'RK', 'D'):
                    stats['delta_'+label] = stats[label+'2']-stats[label+'1']
                assert stats['delta_D'] == stats['delta_KL']+stats['delta_RK']
                d.append(stats)
            data[name] = {k: statistics.mean(z[k] for z in d) for k in d[0]}
            if name in ('7f', 'net'):
                ref = summary['results'][bath]['main']['birth' if name == '7f' else 'net']
                for k, val in data[name].items():
                    if k not in ('delta_KL', 'delta_RK'):
                        assert math.isclose(val, ref['I' if k == 'delta_D' else k]['mean'], abs_tol=1e-13)
                if name == 'net':
                    obs = [z['delta_D'] for z in d]
                    loo = [(sum(obs)-a)/(len(obs)-1) for a in obs]
                    data[name]['leave_one_parent_out_I'] = [min(loo), max(loo)]
        report[bath] = dict(parents=len(parents), components=data)
    return dict(passed=True, cohort=kind, branches=count, baths=report,
                checks=['selected state', 'seed', 'hash', 'gross', 'birth', 'net', 'paired means'],
                sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        (HERE/'components.cpp', HERE/'components.py', out/'components.csv',
                         out/'selected.csv', out/'branches.csv', out/'summary.json')})


if __name__ == '__main__':
    folder = Path(sys.argv[1]).resolve(strict=True)
    result = replay(folder, sys.argv[2])
    with (folder/'components.json').open('x', encoding='utf8') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    print(result['cohort'], result['branches'], result['baths']['DRIVE']['components']['net'])
