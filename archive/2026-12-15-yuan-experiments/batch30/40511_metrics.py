import numpy as np,csv,json,pathlib
from collections import defaultdict
p=pathlib.Path(__file__).resolve().parent
rows=list(csv.DictReader((p/'40511_pilot.csv').open(encoding='utf-8-sig')))
rng=np.random.default_rng(40511)
def mi(x):
 a=x.ravel().astype(np.int64);b=np.roll(x,-1,axis=1).ravel().astype(np.int64)
 def h(v):
  n=np.bincount(v);q=n[n>0]/len(v);return -float(np.sum(q*np.log2(q)))
 return h(a)+h(b)-h(a*256+b)
out=[]
for r in rows:
 if int(r['steps'])!=3000000:continue
 m,s=int(r['mode']),int(r['seed']);x=np.fromfile(p/f'pilot_state_{m}_{s}.bin',dtype=np.uint8).reshape(32,32)
 v=mi(x);null=[mi(rng.permutation(x.ravel()).reshape(x.shape)) for _ in range(16)]
 out.append(dict(mode=m,seed=s,mass=int(r['mass']),entropy=float(r['entropy']),changed_sites=float(r['changed_sites']),neighbor_bit_diff=float(r['neighbor_bit_diff']),mi=v,mi_null=float(np.mean(null)),mi_excess=v-float(np.mean(null)),activity=int(r['changes'])/int(r['steps'])))
(p/'40511_corrected_metrics.json').write_text(json.dumps(out,indent=2))
d={}
for m in range(5):
 a=[r for r in out if r['mode']==m];d[m]={k:float(np.mean([r[k] for r in a])) for k in ('mass','entropy','changed_sites','neighbor_bit_diff','mi_excess','activity')}
print(json.dumps(d));print('CYCLE CANDIDATES')
print(json.dumps([r for r in json.load(open(p/'40508_frozen_intervention.json')) if r['cycle_late']>0]))

