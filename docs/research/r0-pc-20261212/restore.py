"""Verify all PC study records or restore selected runs to a new absolute directory."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from io import BytesIO
import tarfile

BASE = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(value, name):
    if not value:
        raise ValueError(name)


def safe_name(name):
    require(name and '\\' not in name and ':' not in name and not name.startswith('/'), name)
    require(not set(name.split('/')).intersection({'', '.', '..'}), name)
    return PurePosixPath(name)


def main():
    m = json.loads((BASE / 'MANIFEST.json').read_text(encoding='utf8'))
    records = m['files']
    groups = sorted({safe_name(n).parts[0] for n in records})
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, help='New absolute directory. Without it verify only.')
    p.add_argument('--study', choices=groups, action='append', help='May be repeated. Default all.')
    args = p.parse_args()
    targets = {n for n in records if n.split('/')[0] in (args.study or groups)}
    pending = {}
    dest = args.output
    if dest is not None:
        require(dest.is_absolute() and not dest.exists() and dest.parent.is_dir(), dest)
        require(dest.resolve() == dest and not re.match(r'^[A-Za-z]:/[A-Za-z]/', dest.as_posix()), dest)
        require(BASE not in dest.parents and dest != BASE, dest)
        dest.mkdir()
    for n in targets:
        orig = records[n].get('from')
        source = orig if orig in records else n
        pending.setdefault(source, []).append(n)

    def accept(n, data):
        for name in pending.pop(n):
            row = records[name]
            require(len(data) == row['bytes'] and digest(data) == row['sha256'], name)
            if dest:
                target = (dest / safe_name(name)).resolve()
                require(dest in target.parents, name)
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('xb') as f:
                    f.write(data)

    archives = set()
    for n in list(pending):
        src = records[n].get('from')
        if src is None:
            accept(n, (BASE / safe_name(n)).read_bytes())
        else:
            require(src in m['archives'], src)
            archives.add(src)
    if not args.study:
        require(archives == set(m['archives']), 'unreferenced archive')
    for name in sorted(archives):
        path = BASE / safe_name(name)
        # Larger transfer units may be stored as consecutive binary pieces.
        parts = [path] if path.is_file() else sorted(path.parent.glob(path.name + '.[0-9][0-9][0-9]'))
        payload = b''.join(part.read_bytes() for part in parts)
        require(digest(payload) == m['archives'][name], name)
        with tarfile.open(fileobj=BytesIO(payload), mode='r|xz') as tar:
            for member in tar:
                key = member.name
                require(member.isfile() and key in records and records[key].get('from') == name, key)
                if key in pending:
                    accept(key, tar.extractfile(member).read())
    require(not pending, list(pending)[:5])
    print(f'OK {len(targets)} records, {len(archives)} archives', dest or '(verified only)')


if __name__ == '__main__':
    main()
