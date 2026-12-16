"""Match P3 checksums before comparing eligibility and persistence by parent."""
import hashlib
import sys
import json
from pathlib import Path
from scipy.stats import t
import pandas as pd

raw, folder = [Path(x).resolve(strict=True) for x in sys.argv[1:]]
src = raw / 'branches.csv'
assert __debug__ and hashlib.sha256(src.read_bytes()).hexdigest() == 'b7e5f79e869396a94f6f043aa2ceea297a67c68cc34e9da33cf44e733e5c2e5c'
ref = pd.read_csv(src, dtype={'hash':str})
ref = ref[(ref.m==2) & (ref.arm!='T')]
f = pd.read_csv(folder/'exposure.csv', dtype={'hash':str},
                converters={k: float for k in ('p','uniform','original','first','part')})
keys = ['h','w','r','arm','phase']
check = ['hash','alive','chem']
pd.testing.assert_frame_equal(f.set_index(keys)[check].sort_index(),ref.set_index(keys)[check].sort_index())
assert not f.duplicated(keys).any() and len(f)==49152
assert (f.chem==(f.births>0)).all() and (f.during<=f.births).all()
assert (f.overlap<=f.support).all() and (f.overlap<=f.edge_ticks).all()
assert (f.original<=f.p+1e-12).all() and (f.part<=f.first+1e-12).all()
assert (f[f.arm=='L'][['original','part','overlap','survivors','edge_ticks']]==0).all().all()
assert (f.sort_values(keys).groupby(keys[:-1]).survivors.diff().dropna()<=0).all()
f['ever_overlap'] = (f.overlap>0).astype(int)
f['ever_ready'] = (f.support>0).astype(int)
f['increment'] = f.p-f.uniform
f['residual'] = f.chem-f['first']
metrics = list(f.columns[f.columns.get_loc('chem'):])
result = dict(replay_rows=len(f), checked=check, trajectories=len(f)//3, outcomes={})
for bath,k in [('EQ',0),('DRIVE',1)]:
    result['outcomes'][bath]={}
    for phase,name in enumerate(['early','middle','late']):
        a = f[(f.h//256==k) & (f.phase==phase)]
        g = a.groupby(['h','arm'])[metrics]
        assert len(g)==512 and (g.size()==16).all()
        y=g.mean()
        r=y.xs('R',level=1)
        left=y.xs('L',level=1)
        d=r-left
        margin=t.ppf(.975,255)*d.std()/16
        table=pd.DataFrame(dict(R=r.mean(),L=left.mean(),delta=d.mean(),
                                lo=d.mean()-margin,hi=d.mean()+margin))
        b=a[a.arm=='R']
        result['outcomes'][bath][name]=dict(metrics=table.to_dict(orient='index'),
            retained_total={s:int(b[s].sum()) for s in ('births','during','overlap','ever_overlap','support','survivors','chem')})
result.update(analytic_bound_survivors=2*(1023/1024)**4096,
              direct_bound_after_4096=2*(1023/1024)**4096*1024/6144)
(folder/'summary.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n', encoding='utf8')
print('Verified',len(f),'segments')
for b in ('DRIVE','EQ'):
    for k,q in result['outcomes'][b].items():
        print(b,k,q['retained_total'])
        for metric in ('edge_ticks','support','overlap','p','uniform','original','first','part','chem'):
            v=q['metrics'][metric]
            print(metric,*(f'{x:.7g}' for x in v.values()))
