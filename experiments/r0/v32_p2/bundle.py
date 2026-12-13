"""Bundle immutable outputs, with SHA-256 verified on a second pass."""
import hashlib
from pathlib import Path
import sys
import zipfile


def digest(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()


def bundle(raw, target):
    paths = sorted(p for p in raw.iterdir() if p.is_file()
                   and p.suffix in {'.txt', '.npy', '.npz', '.log', '.json', '.snap',
                                    '.final', '.trace', '.csv', '.tsv', '.hpp'})
    if not paths or target.parent == raw or target.exists():
        raise ValueError('Supply a populated raw directory and a fresh external target')
    manifest = {p.name: digest(p) for p in paths}
    with zipfile.ZipFile(target, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=5) as archive:
        for path in paths:
            archive.write(path, path.name)
        archive.writestr('SHA256SUMS', ''.join(f'{sha}  {name}\n' for name,sha in manifest.items()))
    with zipfile.ZipFile(target) as archive:
        for name,sha in manifest.items():
            with archive.open(name) as member:
                if hashlib.file_digest(member, 'sha256').hexdigest() != sha:
                    raise ValueError(name)
    print(digest(target), len(paths), 'payloads', target.stat().st_size, 'bytes')


if __name__ == '__main__':
    bundle(*(Path(s).resolve() for s in sys.argv[1:]))
