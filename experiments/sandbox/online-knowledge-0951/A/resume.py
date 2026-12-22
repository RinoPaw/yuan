"""Only finish preregistered missing keys after transport killed first batch."""
import json
from benchmark import ROOT,DIMS,CASES,MODES,ARMS,PAIRS,root,R,build_tape,armfit
def key(r):return r['pair'],r['d'],r['case'],r['mode']
done=[key(json.loads(x)) for x in (ROOT/'paired-first.jsonl').read_text().splitlines()]
assert len(set(done))==len(done)==142
allkeys=[(i,D,c,m) for i in range(1,PAIRS+1) for D in DIMS for c in CASES for m in MODES]
assert done==allkeys[:142]
for i,D,condition,mode in allkeys[142:]:
    s=root(i)
    X,y,z,h=build_tape(s,D,condition)
    order=R(s+D*123+int(mode=='wall')+int(condition=='binary-parity')*103).permutation(ARMS)
    arms={arm:armfit(arm,mode,X[:128],y[:128],X[128:],z[128:],h,s+D*61) for arm in order}
    print(json.dumps(dict(pair=i,seed_hex=f'{s:016x}',d=D,case=condition,mode=mode,support=h,order=order.tolist(),arms=arms),allow_nan=False),flush=True)
