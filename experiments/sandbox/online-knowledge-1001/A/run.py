from pathlib import Path
from itertools import product
import hashlib,json,sys
import numpy as np
import harness as h
ROOT=Path(__file__).resolve().parent
DIMS=(8,32,128)
K=(3,6)
FIT=(24,72)
JITTER=(0.,.15)
CASES=('continuous','binary-product')
ARMS=('yuan','sparse_omp','poly2','truncdict')
MODES=('count','wall')
CELLS=list(product(DIMS,K,FIT,JITTER,CASES))
NROOT=16

def root(i):
    return int.from_bytes(hashlib.sha256(f'LEO-20261222-1001/A/dev/{i:02d}'.encode()).digest()[:8],'big')

def tape(seed,d,k,n,jitter,case):
    # Train, validation and test come from separate streams.
    NT=192
    nv={24:24,72:56}[n]
    streams=np.random.SeedSequence(seed).spawn(10)
    perm=np.random.default_rng(streams[6]).permutation(d)
    rows=[]; clean=[]
    for i,l in enumerate((72,56,NT)):
        x=np.random.default_rng(streams[i]).uniform(-1,1,(l,max(DIMS)))
        eps=np.random.default_rng(streams[i+3]).normal(size=x.shape)
        if case=='binary-product':
            x=np.where(x>=0,1.,-1.)
            y=x[:,0]*x[:,1]*x[:,2]
            if k==6: y=y+x[:,3]*x[:,4]*x[:,5]
            y=y/np.sqrt(k/3)
        else:
            def term(a,b,c):return .45*x[:,a]+.35*np.tanh(3*x[:,b])+.9*x[:,a]*x[:,b]*x[:,c]
            y=term(0,1,2) if k==3 else (term(0,1,2)+term(3,4,5))/np.sqrt(2.)
        rows.append((x[:,:d]+jitter*eps[:,:d])[:,perm])
        clean.append(y)
    return (np.concatenate((rows[0][:n],rows[1][:nv])),np.concatenate((clean[0][:n],clean[1][:nv])),rows[2],clean[2],tuple(np.flatnonzero(perm<k).tolist()))

def encode(r):
    return json.dumps(r,separators=(',',':'),sort_keys=True,allow_nan=False)

def run():
    for line in (ROOT/'LOCK.sha256').read_text().splitlines():
        sha,p=line.split()
        assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==sha,p
    # Standard warm-up from fixed arrays (no dev seed).
    x=np.arange(16*8,dtype=float).reshape(16,8)/137
    for a in ARMS:
        h.armfit(a,'count',x,x[:,0],x,x[:,0],(0,),0,8)
    for i in range(1,NROOT+1):
        sd=root(i)
        order=np.random.default_rng(np.random.SeedSequence([sd,99101])).permutation(len(CELLS))
        for idx in order.tolist():
            d,k,n,j,case=CELLS[idx]
            X,y,T,z,hidden=tape(sd,d,k,n,j,case)
            tape_hash=hashlib.sha256(X.tobytes()+y.tobytes()+T.tobytes()+z.tobytes()).hexdigest()
            rng=np.random.default_rng(np.random.SeedSequence([sd,99102,idx]))
            modes=rng.permutation(MODES).tolist()
            for mode in modes:
                methods=rng.permutation(ARMS).tolist()
                s=int(rng.integers(2**32))
                arms={a:h.armfit(a,mode,X,y,T,z,hidden,s,n) for a in methods}
                print(encode(dict(pair=i,seed_hex=f'{sd:016x}',d=d,k=k,nfit=n,nval=len(y)-n,noise=j,case=case,mode=mode,mode_order=modes,arm_order=methods,cell=idx,tape_sha256=tape_hash,arms=arms)),flush=True)

if __name__=='__main__':
    assert not sys.argv[1:]
    run()
