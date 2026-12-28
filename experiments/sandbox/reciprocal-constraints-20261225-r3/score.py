"""Summarize all fixed roots. No solver or simulation import."""
import csv,json,statistics as st
from pathlib import Path
if not __debug__: raise SystemExit('Use normal mode')
p=Path('results')
theory=json.loads((p/'passage.json').read_text())
names=['A1','B1','A4','A5']
pairs=[(1,0),(0,1),(4,0),(5,0)]
expected={(i,j,k) for i in range(912251001,912251017) for j in range(4) for k in range(32)}
arms={n:[] for n in names}
for row in csv.DictReader(open(p/'trials.csv')):
    i,j,k,u,v,m,first=[int(row[x]) for x in 'root arm rep start_A start_B events first'.split()]
    expected.remove((i,j,k))
    assert (u,v)==pairs[j] and first in ([0,3] if v else [1,2])
    a,b=int(row['A']),int(row['B'])
    h,d=float(row['hit64']),float(row['extinct'])
    assert min(a,b)>=0 and m>=abs(a+b-u-v) and (m-a-b+u+v)%2==0
    assert (h==-1 or 0<h<=80) and (d==-1 or 0<d<=80) and ((a+b==0)==(d>0))
    assert not (d>0 and h>d)
    assert a+b<64 or h>0
    arms[names[j]].append((i,h,d,a>=184 and b>=41,first<2,m))
assert not expected
summ={}
ok=True
for name,rows in arms.items():
    n=len(rows)
    assert n==512
    hit=sum(h>0 for _,h,*_ in rows)
    extinct=sum(d>0 for _,_,d,*_ in rows)
    recovered=sum(r[3] for r in rows)
    unresolved=sum(r[1]<0 and r[2]<0 for r in rows)
    q=sum(theory['bounds'][name])/2
    summ[name]=dict(n=n,hit=hit,extinct=extinct,recovered=recovered,unresolved=unresolved,
                    median_hit=st.median([x[1] for x in rows if x[1]>0] or [None]),
                    first_birth=sum(x[4] for x in rows),events=sum(x[5] for x in rows),
                    hit_given_first_birth=sum(x[4] and x[1]>0 for x in rows),
                    recovery_rate=recovered/n,hit_rate=hit/n,theory=q)
    ok &= abs(hit/n-q)<=.08 and abs(hit-recovered)/n<=.04 and unresolved/n<=.01
diff=summ['B1']['recovery_rate']-summ['A1']['recovery_rate']
rootdiff=[sum((1 if name=='B1' else -1)*r[3] for name in ['A1','B1'] for r in arms[name] if r[0]==s)/32 for s in range(912251001,912251017)]
answer=dict(arms=summ,contrast=diff,root_diffs=rootdiff,passage_match=ok,
            endpoint_contrast=diff>=.25,passage_order=theory['prediction'],
            empirical_order=summ['A4']['recovered']<summ['B1']['recovered']<summ['A5']['recovered'])
(p/'summary.json').write_text(json.dumps(answer,indent=2)+'\n')
print(answer)
