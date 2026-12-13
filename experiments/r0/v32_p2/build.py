"""Keep legacy CLI sources byte-identical. Generate the shared core only in OUT."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys

SRC = Path(__file__).resolve().parents[3] / 'continuous_life/substrate'
CXX = os.environ.get('CXX', 'g++')
SUFFIX = '.exe' if os.name == 'nt' else ''


def compile_cpp(out, src, name):
    cmd = [CXX, '-std=c++17', '-O3', '-Wall', '-Wextra', '-I', str(SRC), '-I', str(out),
           str(src), '-o', str(out / (name + SUFFIX))]
    print(cmd, flush=True)
    subprocess.run(cmd, check=True)


def build(out):
    for f, sha in [('v3.cpp', 'be92d69012673e2d7a38f2881aee87ee2e920f146d79491f9188481f900cca97'),
                   ('v31.cpp', '6341f9328b7a97b3d70c9c0e5b745b32ff784d0f1b7109034d4ba19b476f7e16')]:
        data = (SRC / f).read_bytes().replace(b'\r\n', b'\n')
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError('Check pinned source hash for ' + f)
    assert data.count(b'\nint main(') == 1
    (out / 'v31_core.hpp').write_bytes(data.split(b'\nint main(')[0] + b'\n')
    compile_cpp(out, SRC / 'v31.cpp', 'v31')
    compile_cpp(out, SRC / 'v32.cpp', 'v32')


if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve())
