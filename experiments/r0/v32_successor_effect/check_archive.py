"""Check either committed raw.zip in place. Independent integer sums for the four primary intervals."""
from collections import Counter, defaultdict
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


def audit(archive):
    with zipfile.ZipFile(archive) as z:
        manifest = dict()
        for line in z.read('SHA256SUMS').decode().splitlines():
            sha, name = line.split('  ', 1)
            assert name not in manifest
            manifest[name] = sha
        assert set(z.namelist()) == set(manifest) | {'SHA256SUMS'}
        assert len(z.namelist()) == len(manifest)+1
        for name, sha in manifest.items():
            assert hashlib.sha256(z.read(name)).hexdigest() == sha, name

        def rows(name):
            with z.open(name) as f:
                yield from csv.DictReader(io.TextIOWrapper(f, encoding='utf8', newline=''))

        chem = 'effect_core.hpp' in manifest
        boundary, reps, windows = (8192, 32, 1) if chem else (384, 4, 4)
        summary = json.loads(z.read('summary.json'))
        assert manifest['branches.csv'] == summary['branches_sha256']
        reports = ['verify.json', 'hazard.json', 'replay.json', 'components.json']
        if not chem:
            reports.append('replay_final.json')
            census = json.loads(z.read('census.json'))
            assert all(census[k] for k in ('first_state_check', 'windows_check', 'parent_terminal_check'))
        for name in reports:
            item = json.loads(z.read(name))
            assert item.get('pass', item.get('passed')), name
            for key, sha in item.get('sha256', {}).items():
                if key in manifest:
                    assert sha == manifest[key]
        selections = {(int(r['h']), int(r['w'])) for r in rows('selected.csv')}
        assert len(selections) == json.loads(z.read('verify.json'))['selected']
        covered = Counter(h for h, _ in selections)
        assert all(n == windows for n in covered.values())
        keys = set()
        sums = defaultdict(Counter)
        for row in rows('branches.csv'):
            if row['phase'] != '1':
                continue
            h, w, m, r = (int(row[k]) for k in ('h', 'w', 'm', 'r'))
            arm = row['arm']
            key = (h, w, m, r, arm)
            assert key not in keys and (h, w) in selections
            assert 0 <= r < reps and m in (1, 2) and arm in ('K', 'L', 'R')
            seed = 76000000+32*h+r if chem else 1880001+16*h+4*w+r
            assert int(row['seed']) == seed
            keys.add(key)
            if h >= boundary:
                for label in ('birth', 'net'):
                    sums[h][label, m, arm] += int(row[label])
        assert len(keys) == summary['branches'] == len(selections)*reps*6
        assert len(sums) == summary['coverage']['DRIVE']['parents']
        for label in ('birth', 'net'):
            d2, interaction = [], []
            for count in sums.values():
                a, b = [(count[label, m, 'R']-count[label, m, 'L'])/(windows*reps) for m in (1, 2)]
                d2.append(b)
                interaction.append(b-a)
            for name, values in [('D2', d2), ('I', interaction)]:
                n = len(values)
                mu = statistics.mean(values)
                half = t.isf(.05/8, n-1)*statistics.stdev(values)/math.sqrt(n)
                expected = summary['primary'][label][name]
                assert n == expected['n']
                for k, v in [('mean', mu), ('lo', mu-half), ('hi', mu+half)]:
                    assert abs(v-expected[k]) < 1e-12, (k, v, expected[k])
        print(archive, len(manifest), 'files,', len(keys), 'branches, four paired intervals OK')


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) < 2:
        raise ValueError('Enable assertions and supply paths to raw.zip')
    for arg in sys.argv[1:]:
        audit(Path(arg).resolve(strict=True))
