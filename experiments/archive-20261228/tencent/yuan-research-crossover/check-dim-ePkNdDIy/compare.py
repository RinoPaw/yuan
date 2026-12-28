import numpy as np,json
from pathlib import Path
rows=[json.loads(s) for s in Path('window.jsonl').read_text().splitlines()]
assert len(rows)==64
def view(k): return sorted([r for r in rows if r['window']==k],key=lambda r:r['seed'])
a,b=view(48),view(96)
assert [r['seed'] for r in a]==[r['seed'] for r in b]==list(range(13000,13032))
for t in [a,b]:
    print(t[0]['window'],'all3',sum(r['all3'] for r in t),'hits',np.sum([r['hits'] for r in t],0))
for k in ['s','all','p1','p2','p3','net','ev','all3']:
    x,y=np.array([[r[k] for r in t] for t in [a,b]])
    print(k,'48 / 96 means',round(x.mean(),6),round(y.mean(),6),'96 higher,tie,lower',sum(y>x),sum(y==x),sum(y<x))
if Path('seeds.jsonl').exists():
    cloud={r['seed']:r for r in map(json.loads,Path('seeds.jsonl').read_text().splitlines()) if r['model']=='yuan' and r['D']==64}
    print('cloud max diff',max(abs(r[k]-cloud[r['seed']][k]) for r in a for k in ['all','net','p1','p2','p3']))

