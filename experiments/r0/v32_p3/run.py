"""Launch deterministic shards. Reuse only the hash-verified P2 core."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
P2 = HERE.parent / 'v32_p2'
sys.path.insert(0, str(P2))
from build import compile_cpp, SUFFIX, SRC

OUT = Path(sys.argv[1]).resolve(strict=True)
PROGRAM = OUT / ('groups' + SUFFIX)
HEADERS = {
    'selected': 'h,w,t,target,l0,l1,r0,r1,ready,E,K,B,sites,bits',
    'branches': 'h,w,r,m,arm,phase,seed,ready,chem,passive,spatial,alive,other,local,net2,slot7,work,abswork,gross,hash',
    'parents': None,
}
SHARDS = 32


def shard(j, replay=False):
    start = 16*j
    prefix = OUT / (('repeat' if replay else 'part') + str(j))
    for k in HEADERS:
        assert not prefix.with_suffix('.'+k).exists()
    subprocess.run([PROGRAM, str(start), str(start+16), prefix], check=True)
    return prefix


def merge(prefixes):
    for kind, heading in HEADERS.items():
        dest = OUT / (kind + ('.csv' if heading else '.txt'))
        with dest.open('xb') as f:
            if heading:
                f.write((heading+'\n').encode())
            for pre in prefixes:
                f.write(pre.with_suffix('.'+kind).read_bytes())
        print(dest.name, sha256(dest.read_bytes()).hexdigest(), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    raw = P2/'raw.zip'
    assert sha256(raw.read_bytes()).hexdigest()=='8ddf1bdcdfac4bf0943fb3fb7c89431b867f793dcff60cff5555a346a00c6f38'
    with zipfile.ZipFile(raw) as f:
        for name in ('tv', 'ledger', 'equilibrium'):
            assert json.loads(f.read(name+'.json'))['pass']
        core = f.read('v31_core.hpp')
        assert core == (SRC/'v31.cpp').read_bytes().replace(b'\r\n',b'\n').split(b'\nint main(')[0]+b'\n'
        (OUT/'v31_core.hpp').write_bytes(core)
    compile_cpp(OUT, HERE/'groups.cpp', 'groups')
    with ThreadPoolExecutor(max_workers=min(os.cpu_count() or 1, 20)) as pool:
        parts = list(pool.map(shard, range(SHARDS)))
        merge(parts)
        for idx, pre in zip((0,16), pool.map(lambda j: shard(j, True), (0,16))):
            for kind in HEADERS:
                suffix = '.'+kind
                assert parts[idx].with_suffix(suffix).read_bytes() == pre.with_suffix(suffix).read_bytes()
    print('All 512 parents run. Two 16-parent shards reproduced byte-for-byte.')
