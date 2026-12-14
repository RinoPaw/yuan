"""Additional data-integrity replay of every selected parent and the first h of every shard."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'v32_p2'))
from build import compile_cpp, SUFFIX


def replay(out):
    assert __debug__
    source = HERE.parent/'v32_successor_effect'/'census.cpp'
    code = source.read_bytes().replace(b'\r\n', b'\n')
    assert hashlib.sha256(code).hexdigest() == '67381046cebaa1260437f67bc4d587ca68b99797130e52627989f182ffbc6948'
    header = code.split(b'\nint main(')[0]+b'\n'
    observer = out/'observer.hpp'
    if not observer.exists():
        with observer.open('xb') as f:
            f.write(header)
    assert observer.read_bytes() == header
    compile_cpp(out, HERE/'lineage.cpp', 'lineage')
    selected = {int(line.split(',')[0]): line for line in
                (out/'selected.csv').read_text().splitlines()[1:]}
    targets = sorted(set(selected) | set(range(0, 32768, 128)))
    expected = {('S', h): line for h, line in selected.items()}
    with (out/'windows.csv').open() as f:
        next(f)
        for h, line in enumerate(f):
            if h in targets:
                expected['W', h] = line.strip()
    with (out/'parents.txt').open() as f:
        for h in range(32768):
            snap, hashes = next(f), next(f)
            if h in targets:
                expected['P', h] = snap.strip()
                expected['H', h] = str(h)+' '+hashes.strip()
    assert len(expected) == len(selected)+3*len(targets)

    def run(group):
        return subprocess.run([out/('lineage'+SUFFIX)], input=''.join(f'{h}\n' for h in group),
                              text=True, stdout=subprocess.PIPE, check=True).stdout

    with ThreadPoolExecutor(20) as pool:
        for batch in pool.map(run, (targets[i::40] for i in range(40))):
            for line in batch.splitlines():
                kind, data = line.split(' ', 1)
                h = int(data.replace(',', ' ').split()[0])
                assert data == expected.pop((kind, h)), (kind, h)
    assert not expected
    return {'pass': True, 'selected': len(selected), 'parents': len(targets),
            'unselected': len(targets)-len(selected), 'ids': targets,
            'checks': ['first match, predecessor and carrier IDs', 'funnel', 'snapshot', 'both hashes'],
            'scope': 'Additional integrity check. Same transition kernel. Not a census of excluded histories.',
            'sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                       (HERE/'lineage.cpp', HERE/'lineage.py', observer, out/'selected.csv',
                        out/'parents.txt', out/'windows.csv')}}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder = Path(sys.argv[1]).resolve(strict=True)
    report = replay(folder)
    with (folder/'lineage.json').open('x', encoding='utf8') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print({k: v for k, v in report.items() if k not in ('sha256', 'ids')})
