#!/usr/bin/env python3
"""Run once from a clean output directory. Runner unchanged from dev E3."""
from pathlib import Path
from hashlib import sha256
import subprocess
import sys

exe = Path(sys.argv[1]).resolve(strict=True)
fingerprint = "4462ee56b162c392e31502e9555b5819b842c8819ed911c362717b26d60d56af"

def require(ok, where):
    if not ok:
        raise RuntimeError(where)

out = Path('e4')
out.mkdir()  # never append to a partial series
for a in range(6):
    m, d = divmod(a, 2)
    for k in range(8):
        p = out / f'a{a}_{k}'
        seed = 2026121625 + 8*a + k
        require(sha256(exe.read_bytes()).hexdigest() == fingerprint, 'build changed')
        cmd = [str(exe), '--engineering-trace', str(m), str(d), str(seed), '1000000', '0', str(p)]
        print('START', p, seed, flush=True)
        with p.with_suffix('.log').open('xb') as log, p.with_suffix('.err').open('xb') as err:
            subprocess.run(cmd, stdout=log, stderr=err, check=True)
        require(not p.with_suffix('.err').stat().st_size, 'unexpected stderr')
        require(not p.with_suffix('.observer').exists(), 'observer ON')
        log = p.with_suffix('.log').read_text().split()
        require(log[:4] == [str(m),str(d),str(seed),'accepted'], 'run identity')
        rows = [s.split() for s in p.with_suffix('.physical').read_text().splitlines()]
        require(len(rows) == 201, 'count of checkpoints')
        # t, packed, E, K, B, global[4], inside[4], X[4], C, S, W, Q, dK,
        # birth, death, accepted, tri_peak, cross2[4], reaction2[4], slots[8], hash, RNG
        with p.with_suffix('.trace').open() as f:
            count = 0
            last = 0
            for n, row in enumerate(rows):
                require(len(row) == 356 and int(row[0]) == 5000*n, 'checkpoint format')
                require(int(row[22])-int(row[23]) == int(row[4]), 'relation ledger')
                require(m != 1 or int(row[25]) == 0, 'trivalent A2')
                target = int(row[24])
                require(target >= count and target == sum(map(int,row[34:42])), 'slot counts')
                while count < target:
                    tick, slot, anchor, direction, u = map(int, next(f).split())
                    require(max(last,5000*(n-1)) < tick <= n*5000, 'trace boundary')
                    last = tick
                    count += 1
            require(not f.read(), 'extra trace')
        require(count == int(log[4]) and log[-1] == rows[-1][1], 'incomplete chain')
        print('DONE', p, seed, count, rows[-1][23], flush=True)
print('END 48/48', flush=True)
