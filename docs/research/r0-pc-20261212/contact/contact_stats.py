from pathlib import Path
import csv,statistics as st,math,sys
from collections import Counter,defaultdict
base=Path(__file__).resolve().parent
def read(name):
    with (base/f'contact_{name}.csv').open(encoding="utf-8-sig") as f:yield from csv.DictReader(f)
def save(name,rows):
    with (base/f'contact_{name}.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
T=[0,0,12.7062,4.30265,3.18245,2.77645,2.57058,2.44691,2.36462,2.306,2.26216,2.22814,2.20099,2.17881,2.16037,2.14479,2.13145,2.11991,2.10982,2.10092,2.09302,2.08596,2.07961,2.07387,2.06866,2.0639,2.05954,2.05553,2.05183,2.04841,2.04523,2.04227,2.03951,2.03693,2.03452,2.03224,2.03011,2.02809,2.02619,2.02439,2.02269,2.02108,2.01954,2.01808,2.01669,2.01537,2.01410,2.01290,2.01174,2.01063,2.00958,2.00856,2.00758,2.00665,2.00575,2.00488,2.00405,2.00324,2.00247,2.00172,2.00100,2.00030,1.99962,1.99897,1.99834054]
def ci(d):
    n=len(d)
    m=st.mean(d.values());h=st.stdev(d.values())*T[n]/n**.5
    return dict(n=n,mean=m,lo=m-h,hi=m+h,positive=sum(x>0 for x in d.values()),zero=sum(x==0 for x in d.values()))
def sub(x,y):
    return {i:x[i]-y[i] for i in x if i in y}
def evaluate(tag='i',seed0=12641001,N=32,reps=8):
    ledger=[];world=[];summary=[];D=defaultdict(dict);dx=Counter()
    tests={'A':('20','10'),'B':('10','11'),'Passive':('10','12'),'Placebo':('20','21'),'Natural':('00','01'),'Damage':('00','10'),'Sham':('00','20'),'OffDiff':('21','11')}
    for bath in (1,3):
        for seed in range(seed0,seed0+N):
            label=f'{seed}_{bath}';meta,=read(tag+'_audit_'+label);starts=list(read(tag+'_starts_'+label));ledger.append(meta)
            assert len(starts)==int(meta['selected']) and int(meta['candidates'])==sum(int(x['n']) for x in starts)
            totals=defaultdict(Counter);z=0
            for row in read(tag+'_raw_'+label):
                r={k:int(v) for k,v in row.items()}
                snap=starts[z//(9*reps)]
                i,m=r['inj'],r['mode'];code=f'{i}{m}'
                assert (i*3+m)==z%9 and r['rep']==z//9%reps and int(snap['frame'])==r['frame'] and r['bath']==bath and r['seed']==seed
                assert r['z']==(seed<<32|bath<<28|r['frame']<<8|r['rep'])
                if z%9==0:rng=r['rng']
                assert rng==r['rng']
                if z%9==3:cost=r['dx'];dx[bath,cost]+=1
                assert (cost==r['dx'] if i else r['dx']==0)
                assert r['E0']==int(snap['E']) and r['E0']+r['dx']+r['bathwork']+r['heat']==r['E']
                assert r['inF']==r['inFtotal'] and int(snap['F'])+r['inF']-r['outFtotal']-r['F1']==r['fwd']-r['rev']
                assert r['fresh']+r['old']+r['other']==r['use']<=r['latePass']
                assert r['fresh']>=max(r['freshF'],r['both'],r['afterExit']) and r['area']>=r['fresh']
                assert 0<=r['early']<=r['earlyAny']<=2048 and 0<=r['mid']<=r['midAny']<=6144
                assert bool(r['recover'])==bool(r['early']) and bool(r['loss'])==(r['early']!=2048)
                assert not r['first'] or r['tf'] and r['first']==r['fate']
                assert not (m==1 and r['tf']+r['tr']) and not (m==2 and r['nfwd']+r['nrev'])
                assert r['refused']<=r['eligible'] and (m or not r['eligible'])
                z+=1
                v={k:int(r[k]>0) for k in 'first recover loss at2048 igone tgone use old other fresh freshF both area latePass afterExit refused'.split()}
                v.update({k:r[k] for k in 'tf tr ti nfwd nrev fwd rev inF outFtotal eligible'.split()})
                v.update(early=r['early']/2048,mid=r['mid']/6144,earlyAny=r['earlyAny']/2048,midAny=r['midAny']/6144,
                        net=r['fwd']-r['rev'],net0=r['nfwd']-r['nrev'],netTF=r['tf']-r['tr'],netrest=r['nfwd']-r['nrev']-r['tf']+r['tr'],ntake=r['fresh'],nuse=r['use'],ndose=r['refused'])
                totals[code].update(v)
            assert z==len(starts)*9*reps
            if not z: continue
            for k,s in sorted(totals.items()):
                scores={c:v*9/z for c,v in s.items()}
                world.append(dict(bath=bath,seed=seed,code=k,origins=len(starts),**scores))
                for c,v in scores.items(): D[bath,k,c][seed]=v
    for c in scores:
        for a in (1,3):
            for k,(x,y) in tests.items():D[a,k,c]=sub(D[a,x,c],D[a,y,c])
            D[a,'B-Placebo',c]=sub(D[a,'B',c],D[a,'Placebo',c])
        for k in [*tests,'B-Placebo']:D[13,k,c]=sub(D[1,k,c],D[3,k,c])
    for (a,k,c),d in sorted(D.items()):
        if len(d)<2:continue
        info=ci(d);summary.append(dict(bath=a,code=k,metric=c,**info))
        if (c=='first' and k=='A' or c in ('recover','at2048','fresh','early','mid','freshF','area') and k=='B' or a==1 and k in ['Passive','Placebo','B-Placebo'] and c in ('recover','early','at2048','loss','fresh')):
            print(a,k,c,*[round(st.mean(D[a,x,c].values()),5) for x in tests[k]] if a!=13 and k in tests else [],*[round(info[j],6) for j in ['mean','lo','hi']])
    for a in [1,3]:
        n=[int(x['selected']) for x in ledger if x['bath']==str(a)]
        print(a,sum(n),min(n),max(n),sum(n)*9*reps)
    print(dx)
    save(tag+'_worlds',world);save(tag+'_ledger',ledger);save(tag+'_summary',summary)
if __name__=='__main__':evaluate()

