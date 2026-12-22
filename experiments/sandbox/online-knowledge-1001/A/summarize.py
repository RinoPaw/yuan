from pathlib import Path
from collections import defaultdict
from itertools import product
from statistics import median
import hashlib,json,sys
from run import ARMS,MODES,CELLS,NROOT,root
p=Path(sys.argv[1] if len(sys.argv)>1 else 'pairs.jsonl')
rows=[json.loads(l) for l in p.read_text().splitlines()]
expect={(i,c,m) for i,c,m in product(range(1,NROOT+1),range(len(CELLS)),MODES)}
assert len(rows)==len(expect) and {(r['pair'],r['cell'],r['mode']) for r in rows}==expect
pools=defaultdict(list)
tape={}
for r in rows:
    i,c,m=r['pair'],r['cell'],r['mode']
    assert r['seed_hex']==f'{root(i):016x}'
    assert (r['d'],r['k'],r['nfit'],r['noise'],r['case'])==CELLS[c]
    assert set(r['arms'])==set(ARMS)
    assert tape.setdefault((i,c),r['tape_sha256'])==r['tape_sha256']
    for a,v in r['arms'].items():
        assert (v['cost'] is None)==(a=='poly2')
        if v['cost'] is not None: assert v['cost']==sum(v['breakdown'].values())
        assert (v['score_cap']==2048)==(m=='count')
        assert (v['elapsed_cap_ms']==40.)==(m=='wall')
        if m=='count' and v['cost'] is not None: assert v['cost']<=2048
        if m=='wall':assert v['overrun']==(v['wall_ms']>44.00000000000001)
    pools[c,m].append(r)
out=[]
rivals=ARMS[1:]
for c,cell in enumerate(CELLS):
    for m in MODES:
        rr=pools[c,m]; arm_stats={}; pts=[]
        for a in ARMS:
            aa=[r['arms'][a] for r in rr]
            med={k:median(v[k] for v in aa) for k in ('mse','nmse','wall_ms','infer_ms')}
            med['cost']=None if a=='poly2' else median(v['cost'] for v in aa)
            med.update(overrun=sum(v['overrun'] for v in aa),interrupted=sum(v['timed'] for v in aa),
                       hits=sum(v['nmse'] <=(.02 if cell[-1]=='continuous' else .1) for v in aa))
            arm_stats[a]=med
        for r in rr:
            aa=r['arms']; y=aa['yuan']
            valid={a:not(y['overrun'] or aa[a]['overrun']) for a in rivals}
            q={a:y['mse']<=.90*aa[a]['mse'] and y['mse']<aa[a]['mse'] for a in rivals}
            clk={a:y['wall_ms']<=.90*aa[a]['wall_ms'] for a in rivals}
            both={a:valid[a] and q[a] and clk[a] for a in rivals}
            e=min(('sparse_omp','truncdict'),key=lambda a:(aa[a]['mse'],a))
            score=valid[e] and aa[e]['cost']>0 and y['cost']<=.90*aa[e]['cost']
            pts.append((valid,q,clk,both,all(both.values()),score,score and y['mse']<=aa[e]['mse']))
        support=sum(x[4] for x in pts)
        br=dict(joint=support,score=sum(x[5] for x in pts),error_preserving_score=sum(x[6] for x in pts),
                all_accuracy=sum(all(x[1].values()) for x in pts),all_wall=sum(all(x[2].values()) for x in pts),
                all_valid=sum(all(x[0].values()) for x in pts),
                pairwise={a:{nm:sum(x[i][a] for x in pts) for i,nm in enumerate(('valid','error','clock','pareto'))} for a in rivals})
        out.append(dict(cell=c,factors=cell,mode=m,support=br,pass_gate=support>=15,arms=arm_stats))
cross=[]
for k,n,j,case,m in product((3,6),(24,72),(0.,.15),('continuous','binary-product'),MODES):
    for arm in rivals:
        by={}
        for c,cell in enumerate(CELLS):
            if cell[1:]==(k,n,j,case):
                vals=[z['arms'] for z in pools[c,m] if not(z['arms']['yuan']['overrun'] or z['arms'][arm]['overrun'])]
                for metric in ('mse','wall_ms'):
                    by[cell[0],metric]=(len(vals),median(v['yuan'][metric]-v[arm][metric] for v in vals) if vals else None)
        for a,b in ((8,32),(32,128)):
            for metric in ('mse','wall_ms'):
                left,right=by[a,metric],by[b,metric]
                if left[0]>=8 and right[0]>=8 and ((left[1]<0)!=(right[1]<0)):
                    cross.append(dict(k=k,nfit=n,noise=j,case=case,mode=m,arm=arm,metric=metric,bracket=[a,b],medians=[left,right]))
summary=dict(rows=len(rows),unique_tapes=len(tape),digest=hashlib.sha256(p.read_bytes()).hexdigest(),
             strict_cells=[r for r in out if r['pass_gate']],cells=out,crossover_brackets=cross)
print(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False))
