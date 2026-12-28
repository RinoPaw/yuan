from pathlib import Path
import json
import numpy as np
rows=[json.loads(s) for s in Path("matched.jsonl").read_text().splitlines()]
def values(d,m):
    return [v for v in rows if v["D"]==d and v["model"]==m]
print(len(rows),"of 16")
for d in [16,32]:
    for name in ["Yuan","D2"]:
        q=values(d,name)
        if not q: continue
        mean=lambda k: np.round(np.mean([r[k] for r in q],axis=0),6)
        print(d,name,len(q),'sec/mse/late/net/ev',*[mean(k) for k in ['sec','mse','late','net','ev']])
        print('seconds by cycle',mean('chunk'),'mse by cycle',mean('by_cycle')[:,0])
    for a,b in zip(values(d,"Yuan"),values(d,"D2")):
        assert a['seed']==b['seed']
        print(a['seed'], 'ratio D2 time vs Yuan, deltas Y-D mse net',round(b['sec']/a['sec'],3),round(a['mse']-b['mse'],5),round(a['net']-b['net'],5))
if len(rows)==16:
    assert len({(r['seed'],r['D'],r['model']) for r in rows})==16
    print('Max buffer, memory',max(max(r['buf']) for r in rows),max(max(r['slots']) for r in rows))
