"""Deterministic observation only. Supply existing P3 and fresh output folders."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from hashlib import sha256
import os
import subprocess
import sys
import zipfile

here=Path(__file__).resolve().parent
p2=here.parent/'v32_p2'
p3=here.parent/'v32_p3'
sys.path.insert(0,str(p2))
from build import compile_cpp, SUFFIX

raw=Path(sys.argv[1]).resolve(strict=True)
out=Path(sys.argv[2]).resolve(strict=True)
assert __debug__
assert sha256((raw/'branches.csv').read_bytes()).hexdigest()=='b7e5f79e869396a94f6f043aa2ceea297a67c68cc34e9da33cf44e733e5c2e5c'
with zipfile.ZipFile(p2/'raw.zip') as f:
    (out/'v31_core.hpp').write_bytes(f.read('v31_core.hpp'))
group=(p3/'groups.cpp').read_text(encoding='utf-8')
assert group.count('\nint main(')==1
(out/'groups_core.hpp').write_bytes((group.split('\nint main(')[0]+'\n').encode())
compile_cpp(out,here/'succession.cpp','succession')

def run(j):
    path=out/f'{j}.part'
    assert not path.exists()
    subprocess.run([out/('succession'+SUFFIX), str(16*j), str(16*j+16), path], check=True)
    return path

with ThreadPoolExecutor(max_workers=min(20,os.cpu_count() or 1)) as pool:
    with (out/'succession.csv').open('xb') as f:
        f.write(b'h,w,r,arm,phase,hash,alive,chem,local,old,psame,pnew,csame,cnew,hits,with_p,with_c,with_old,p_edges,c_edges,old_edges\n')
        for path in pool.map(run,range(32)):
            f.write(path.read_bytes())
print('observations',sha256((out/'succession.csv').read_bytes()).hexdigest())
