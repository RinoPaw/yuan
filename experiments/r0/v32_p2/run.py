"""P2 deterministic phase, spatial regressions, calibrated runs and checks."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
import os
import subprocess
import sys
from build import SUFFIX

OUT = Path(sys.argv[1]).resolve(strict=True)
HERE = Path(__file__).resolve().parent
V32 = OUT / ('v32' + SUFFIX)
V31 = OUT / ('v31' + SUFFIX)


def cli(cmd, output=None):
    if output:
        with (OUT / output).open('xb') as f:
            subprocess.run(cmd, stdout=f, check=True)
    else:
        subprocess.run(cmd, check=True)


def audit(name):
    cli([sys.executable, '-B', HERE / (name + '.py'), OUT])
    if name != 'reference':
        assert json.loads((OUT / (name + '.json')).read_text())['pass']


def run(tag, L, mode, bath, seed, ticks, obs, exe=V32):
    path = OUT / tag
    if Path(str(path)+'.final').exists():
        raise FileExistsError(tag)
    cli([exe, 'run', str(L), str(mode), str(bath), str(seed), str(ticks), str(obs), path])


def deterministic(pool):
    cli([V32, 'neighbors'], 'neighbors.txt')
    assert len((OUT / 'neighbors.txt').read_text().splitlines()) == 32
    jobs = [pool.submit(cli, [V32, 'enumerate', str(b)], f'channels_{b}.txt') for b in range(2)]
    for job in jobs:
        job.result()
    audit('reference')
    audit('equilibrium')


def spatial(pool):
    for b in range(2):
        run(f'legacy_{b}', 8, 3, b, 138299, 100000, 0, V31)
        run(f'baseline_{b}', 8, 0, b, 138299, 100000, 0)
        assert (OUT/f'legacy_{b}.final').read_bytes() == (OUT/f'baseline_{b}.final').read_bytes()
    jobs = []
    for m in (1, 2):
        for b in range(2):
            for obs, tag in [(0, 'silent'), (2, 'obs')]:
                jobs.append(pool.submit(run, f'{tag}_{m}_{b}', 8, m, b, 138299, 100000, obs))
            for s in range(138201,138209):
                jobs.append(pool.submit(run, f'l8_{m}_{b}_{s}', 8, m, b, s, 1000000, 1))
    for job in jobs:
        job.result()
    for m in (1, 2):
        for b in range(2):
            assert (OUT/f'obs_{m}_{b}.final').read_bytes() == (OUT/f'silent_{m}_{b}.final').read_bytes()
    print('L8 native invariants and observer pairs OK', flush=True)


def sample(pool):
    assert json.loads((OUT/'equilibrium.json').read_text())['pass']
    jobs = [pool.submit(run, f'l2_{m}_{s}', 2, m, 0, s, 30000000, 1)
            for m in (1, 2) for s in range(138101,138109)]
    for job in jobs:
        job.result()
    print('16 equilibrium chains complete', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    with ThreadPoolExecutor(max_workers=min(16, os.cpu_count() or 1)) as pool:
        deterministic(pool)
        spatial(pool)
        sample(pool)
        checks = [pool.submit(audit, name) for name in ['ledger','tv']]
        for job in checks:
            job.result()
    print('V3.2 P2 development checks PASS')
