"""Keep subprocess shards immutable. Reproduce one shard per bath."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor

HERE=Path(__file__).resolve().parent
P2=HERE.parent/'v32_p2'
sys.path.insert(0,str(P2))
from build import SUFFIX, SRC, compile_cpp

OUT=Path(sys.argv[1]).resolve(strict=True)
EXE=OUT/('effect'+SUFFIX)
COLUMNS={
 'selected':'h,w,t,b,d,origin,prev_origin,prev_t,prev_break,prev_x,prev_y,x,y,inner,near,ready,E,K,B,sites,bits',
 'windows':'h,w,births,replaced,available,chosen',
 'hazards':'h,w,m,arm,direct,birth',
 'branches':'h,w,r,m,arm,phase,seed,origin,direct,birth,net,support,prob,slot7,gross,work,abswork,present,hash',
 'parents':None,
}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def shard(i,repeat=False):
    prefix=OUT/(('repeat' if repeat else 'part')+str(i))
    if any(prefix.with_suffix('.'+k).exists() for k in COLUMNS):
        raise FileExistsError(prefix)
    subprocess.run([EXE,str(i*16),str(i*16+16),prefix], check=True)
    print(prefix.name, 'OK',flush=True)
    return prefix


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert digest(P2/'raw.zip')=='8ddf1bdcdfac4bf0943fb3fb7c89431b867f793dcff60cff5555a346a00c6f38'
    assert hashlib.sha256((SRC/'v32.cpp').read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='0f85271768460b5e68f45243c7d0c03d23f2b33bea0fac13f3238ae8b4c42b76'
    assert hashlib.sha256((SRC/'v3.cpp').read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='be92d69012673e2d7a38f2881aee87ee2e920f146d79491f9188481f900cca97'
    with zipfile.ZipFile(P2/'raw.zip') as z:
        core=z.read('v31_core.hpp')
        assert core==(SRC/'v31.cpp').read_bytes().replace(b'\r\n',b'\n').split(b'\nint main(')[0]+b'\n'
        with (OUT/'v31_core.hpp').open('xb') as f:
            f.write(core)
    compile_cpp(OUT,HERE/'effect.cpp','effect')
    with ThreadPoolExecutor(max_workers=min(20,os.cpu_count() or 1)) as pool:
        futures=[pool.submit(shard,i) for i in range(48)]
        repeats={i:pool.submit(shard,i,True) for i in (0,24)}
        initial=[f.result() for f in futures]
        for i,f in repeats.items():
            r=f.result()
            for name in COLUMNS:
                assert r.with_suffix('.'+name).read_bytes()==initial[i].with_suffix('.'+name).read_bytes()
    for name,header in COLUMNS.items():
        file=OUT/(name+('.csv' if header else '.txt'))
        with file.open('xb') as f:
            if header:
                f.write((header+'\n').encode())
            for pre in initial:
                f.write(pre.with_suffix('.'+name).read_bytes())
        print(file.name,digest(file))
    print('All shards completed, 32 parents and their branches reproduced byte for byte.')
