"""Sensitivity check for 13 coefficients, chosen after seeing mean stored count. Same test IDs."""
import rotation as rt, networks as nt, batch as bh
from multiprocessing import Pool
import csv,numpy as np
if __name__=='__main__':
    nt.pretrain(3)
    with Pool(5) as pp:
        ds=pp.map(bh.grid,[(3,('adam',lr,w,s)) for lr in [.01,.03,.08] for w in [12,36] for s in [4,12,48,96]],chunksize=1)
    with open('dev3.csv','w') as f:
        w=csv.writer(f);w.writerow(['h','optimizer','lr','buffer','steps','net']);w.writerows(ds)
    win=max(ds,key=lambda a:a[-1])
    print(win,flush=True)
    p=np.load('p3.npy')
    base=np.array([[float(r[k]) for k in ['total','returns']] for r in csv.DictReader(open('rotation.csv')) if r['method']=='yuan'])
    ix=np.random.default_rng(900956).integers(192,size=(20000,192))
    with open('narrow.csv','w') as f:
        w=csv.writer(f);w.writerow(['seed','method','total','returns'])
        for key,recipe in [('batch3',win[1:-1]),('frozen3',('freeze',0,1,0))]:
            func=rt.retro if key.startswith('frozen') else bh.delayed
            r=func(rt.START,rt.N,p,recipe)
            a=np.stack([r.sum(1),r[:,240:].sum(1)],axis=1)
            for i,vals in enumerate(a):w.writerow([rt.START+i,key,*vals])
            d=base-a
            print(key,a.mean(0),d.mean(0),(d>0).sum(0),[np.quantile(z[ix].mean(1),[.025,.975]) for z in d.T],flush=True)
