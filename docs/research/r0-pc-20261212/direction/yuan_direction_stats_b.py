"""Validate arms and compute paired intervals, independent unit = world seed."""
import csv,statistics as st
from pathlib import Path
base=Path(__file__).resolve().parent
def read(s):
    with (base/('yuan_direction_'+s+'.csv')).open() as f:
        return [{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
def write(s,rows):
    with (base/('yuan_direction_'+s+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
meta=read('pairs')
assert len(meta)==32
blocks={};rng=set();summary=[]
for m in meta:
    seed,arm=m['seed'],m['arm']
    rows=read('pair_%d_%d'%(seed,arm))
    assert len(rows)==64*m['pairs']
    assert len({(r['tick'],r['repeat']) for r in rows})==len(rows)
    assert all(r['seed']==seed and r['arm']==arm and 0<=r['repeat']<64 for r in rows)
    assert len({r['tick'] for r in rows})==m['pairs']
    if not rows:
        print('NO SUPPORT',seed,arm);continue
    for r in rows:
        assert r['rng'] not in rng;rng.add(r['rng'])
        assert r['A']!=r['B'] and r['fuel_neighbors']>=1
        for side in ['open','closed']:
            if r['second_'+side]:
                assert 0<r['first_'+side]<r['second_'+side]<=8192 and not r['unfinished_'+side]
    v=dict(seed=seed,arm=arm,starts=m['pairs'],eligible=m['pairs']/m['supported'])
    for key in ['first','second','unfinished','fwd','net']:
        for side in ['open','closed']:
            v[key+'_'+side]=st.mean((int(r[key+'_'+side]>0) if key in ['first','second'] else r[key+'_'+side]) for r in rows)
        v[key+'_change']=v[key+'_open']-v[key+'_closed']
    blocks[seed,arm]=v
write('paired_byseed',list(blocks.values()))
for a in (1,3):
    m=[r for r in meta if r['arm']==a]
    print(a,'eligible, supported',sum(r['pairs'] for r in m),sum(r['supported'] for r in m),'min & max',min(r['pairs'] for r in m),max(r['pairs'] for r in m))
print('random pairs',len(rng),'continuation ticks',len(rng)*2*8192)
for key in list(next(iter(blocks.values())))[2:]:
    for a in [1,3,13]:
        v=[blocks[sd,a][key] for sd,z in sorted(blocks) if a==z] if a!=13 else [blocks[sd,1][key]-blocks[sd,3][key] for sd,z in sorted(blocks) if z==1 and (sd,3) in blocks]
        if len(v)<2:continue
        crit=[0,0,12.7062,4.30265,3.18245,2.77645,2.57058,2.44691,2.36462,2.306,2.26216,2.22814,2.20099,2.17881,2.16037,2.14479,2.131449546][len(v)]
        avg=st.mean(v);half=crit*st.stdev(v)/len(v)**.5
        summary.append(dict(key=key,arm=a,n=len(v),mean=avg,lo=avg-half,hi=avg+half,positive=sum(t>0 for t in v)))
        if a!=13 or 'change' in key:print(a,key,*(round(x,7) for x in (avg,avg-half,avg+half)),summary[-1]['positive'])
write('paired_summary',summary)
