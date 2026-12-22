from pathlib import Path
import gzip,json,hashlib,statistics,math
p=Path(__file__).resolve().parent
def decode(x):
    if x[0]=='bias':return []
    if x[0]=='in':return x[1:]
    assert x[0]=='mul';return decode(x[1])+decode(x[2])
s=json.loads((p/'summary.json').read_text())
with gzip.open(p/'pairs.jsonl.gz','rt') as f:rows=list(map(json.loads,f))
assert len(rows)==16 and [r['pair'] for r in rows]==list(range(1,17))
err=0; eq=0; no_target_fit=True
for r in rows:
    assert len(r['x'])==108 and len({tuple(x) for x in r['x']})==108
    assert r['probe_n']==12 and r['holdout_n']==96
    for m in r['source']:
        off=m['offset']
        assert all(all(z==0 for z in x[:off]+x[off+4:]) for x in m['x'])
        assert len(m['x'])==len(m['y'])==48
    for task,rr in r['rows'].items():
        ar=rr['arms'];y=rr['labels']
        sep=[]
        for x in r['x']:
            xx=[]
            for m in r['source']:
                xx.append(sum(w*math.prod(x[m['offset']+j] for j in decode(ast)) for w,ast in zip(m['weights'],m['ast'])))
            sep.append(math.prod(xx))
        for j in range(108):
            err=max(err,abs(sep[j]-ar['frozen_product']['prediction'][j]),abs(sep[j]-ar['generic_symbolic']['prediction'][j]))
        for name,a in ar.items():
            pr=a['prediction']
            e=statistics.mean((u-v)**2 for u,v in zip(pr[:12],y[:12]))
            assert a['accepted']==(e<=.25*statistics.mean(v*v for v in y[:12]))
            assert abs(a['mse_test_raw']-statistics.mean((u-v)**2 for u,v in zip(pr[12:],y[12:])))<1e-12
        if task=='compatible':
            assert ar['frozen_product']['sound']
            eq+=max(abs(a-b) for a,b in zip(ar['frozen_product']['prediction'],ar['generic_symbolic']['prediction']))<=1e-11
        else:assert not ar['frozen_product']['accepted']
        no_target_fit &= ar['frozen_product']['target_fits']==ar['generic_symbolic']['target_fits']==0
assert err<1e-11 and no_target_fit and eq==s['exact_reproduction']==16 and s['joint_h1']==0
print('AUDIT PASS line count, disjoint masks, frozen parameters, independent predictions, probe/heldout arithmetic')
print('max independent prediction error',err,'exact reproduced pairs',eq,'H1',s['joint_h1'])
print('median source proposed scores (both)', statistics.median(sum(x['candidate_scores'] for x in r['source']) for r in rows))
print('compressed raw SHA',hashlib.sha256((p/'pairs.jsonl.gz').read_bytes()).hexdigest())
