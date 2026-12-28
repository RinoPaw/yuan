from blocks12 import *
import csv,collections
def write(fn,rows):
    with open(fn+'.csv','x') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
rows=list(map(json.loads,gzip.open('scored.jsonl.gz','rt')))
assert [r[0] for r in rows]==list(range(354000,354024))
other=[]
totals=[]
mem=[]
for s,lib,spent,warm,seq in rows:
    assert len(seq)==36
    for a in arms:
        x=[r[4][a] for r in seq]
        mem.append(dict(seed=s,arm=a,warm_cpu=warm,warm_work=spent,lib=str(lib),final=str(x[-1][8]),
             maxslots=max(len(v[8]) for v in x),rawslots=x[-1][9],slots=len(x[-1][8])))
        sub=collections.defaultdict(list)
        for it,((kind,cy,cap,terms,allres),v) in enumerate(zip(seq,x)):
            assert len(v[4])==9 and v[3]<=cap
            for field in ['all','round'+str(cy+1),'level'+str(kind),'cap'+str(cap),'shape'+str(abstract(product(tuple(terms[0]))))]:
                sub[field].append([v[0],v[1],v[2],v[3],sum(c in '1234F' for c in v[4]),v[5],v[5]+(warm/36 if a.startswith('warm') else 0),v[7] if kind else np.nan])
        for field,x in sub.items():
            dat=np.array(x);m=dat[:,:-1].mean(0)
            match=dat[:,-1];valid=match[np.isfinite(match)]
            other.append(dict(seed=s,arm=a,part=field,n=len(x),mse=m[0],early=m[1],hit=m[2],work=m[3],calls=m[4],cpu=m[5],total_cpu=m[6],covered=valid.mean() if len(valid) else np.nan))
write('byseed',other);write('libraries',mem)
print('warmups',np.mean([r[2] for r in rows]),np.mean([r[3] for r in rows]))
metrics=list(other[0])[4:]
idx=np.random.default_rng(3421).integers(0,24,(20000,24))
effects=[]
for part in sorted(set(o['part'] for o in other)):
    data={}
    for a in arms:
        L=[r for r in other if r['arm']==a and r['part']==part]
        vals={k:np.array([r[k] for r in L]) for k in metrics}
        data[a]=vals
        totals.append(dict(part=part,arm=a,n=sum(r['n'] for r in L),
         **{k:np.average(v,weights=[r['n'] for r in L]) for k,v in vals.items()}))
    if part.startswith('shape'):continue
    for a,b in [('coldGateFull','warmGateRandom'),('coldGateFull','warmGateFull'),('coldGateFull','coldGateRandom'),('coldGateFull','basic'),('coldGateFull','coldFull'),('warmGateFull','warmGateRandom'),('coldFull','warmFull'),('coldGateRandom','warmGateRandom')]:
        for k in metrics:
            v=data[a][k]-data[b][k]
            assert len(v)==24
            if not np.isfinite(v).all():continue
            lo,hi=np.quantile(v[idx].mean(1),[.025,.975])
            effects.append(dict(part=part,arm=a,ref=b,measure=k,delta=v.mean(),lo=lo,hi=hi))
write('summary',totals);write('effects',effects)
for a in arms[-3:]:
    L=[r for r in mem if r['arm']==a]
    print(a,max(r['maxslots'] for r in L),np.mean([r['slots'] for r in L]),np.mean([r['rawslots'] for r in L]),collections.Counter(r['final'] for r in L).most_common(3))
