"""Fixed cohort. Preserve the committed first-study branch logic and P2 kernel."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import csv
import hashlib
import os
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
P2 = HERE.parent/'v32_p2'
P4 = HERE.parent/'v32_successor_effect'
sys.path.insert(0,str(P2))
from build import compile_cpp, SUFFIX, SRC

OUT = Path(sys.argv[1]).resolve(strict=True)
PROGRAM = OUT/('paired'+SUFFIX)
COLUMNS={
 'selected':'h,w,t,b,d,origin,prev_origin,prev_t,prev_break,prev_x,prev_y,x,y,inner,near,ready,E,K,B,sites,bits',
 'windows':'h,w,births,replaced,available,chosen',
 'hazards':'h,w,m,arm,direct,birth',
 'branches':'h,w,r,m,arm,phase,seed,origin,direct,birth,net,support,prob,slot7,gross,work,abswork,present,hash',
 'parents':None,
}

def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare():
    assert __debug__
    # Only the loop count and the PRNG seed schedule change in the branch code.
    src=(P4/'effect.cpp').read_bytes().replace(b'\r\n',b'\n')
    assert sha(src)=='af07366c16f1b65ec07b516f2bd8bd31b166a7745247b74f4169903d31e6e8af'
    header=src.split(b'\nint main(')[0]
    for old,new in ((b'1880001+16*h+4*win+r',b'76000000+32*h+r'),(b'r=0;r<4;r++',b'r=0;r<32;r++')):
        assert header.count(old)==1
        header=header.replace(old,new)
    assert sha((SRC/'v32.cpp').read_bytes().replace(b'\r\n',b'\n'))=='0f85271768460b5e68f45243c7d0c03d23f2b33bea0fac13f3238ae8b4c42b76'
    assert sha((SRC/'v3.cpp').read_bytes().replace(b'\r\n',b'\n'))=='be92d69012673e2d7a38f2881aee87ee2e920f146d79491f9188481f900cca97'
    with zipfile.ZipFile(P2/'raw.zip') as archive:
        kernel=archive.read('v31_core.hpp')
    assert sha(kernel)=='53496f52de73a4321fc771169490b95d4ebbe869963890699ef47a9443cd9e70'
    for name,data in [('v31_core.hpp',kernel),('effect_core.hpp',header)]:
        with (OUT/name).open('xb') as f:
            f.write(data)
    compile_cpp(OUT,HERE/'paired.cpp','paired')


def run(j):
    pre=OUT/f'part{j}'
    if any(pre.with_suffix('.'+s).exists() for s in COLUMNS):
        raise FileExistsError(pre)
    subprocess.run([PROGRAM,str(128*j),str(128*j+128),pre],check=True)
    return j


def summarize():
    for name,header in COLUMNS.items():
        dest=OUT/(name+('.csv' if header else '.txt'))
        with dest.open('xb') as f:
            if header:
                f.write((header+'\n').encode())
            for j in range(128):
                f.write((OUT/f'part{j}.{name}').read_bytes())
        print(dest.name,sha(dest.read_bytes()),flush=True)
    with (OUT/'selected.csv').open() as f:
        ids=[int(row['h']) for row in csv.DictReader(f)]
    for bath in (0,1):
        sample=[i for i in ids if i//8192==bath]
        print('supported',bath,len(sample),flush=True)
        for i in sample[:2]:
            pre=OUT/f'again{i}'
            subprocess.run([PROGRAM,str(i),str(i+1),pre],check=True)
            for k in COLUMNS:
                lines=(OUT/f'part{i//128}.{k}').read_bytes().splitlines(keepends=True)
                if k=='parents':
                    reference=b''.join(lines[(i%128)*2:(i%128+1)*2])
                else:
                    reference=b''.join(line for line in lines if line.startswith(f'{i},'.encode()))
                assert reference==pre.with_suffix('.'+k).read_bytes()
            print('repeat',i,'OK',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    prepare()
    with ThreadPoolExecutor(max_workers=min(20,os.cpu_count() or 1)) as pool:
        for n,future in enumerate(as_completed([pool.submit(run,j) for j in range(128)]),1):
            print(n,'/128 done',future.result(),flush=True)
    summarize()
