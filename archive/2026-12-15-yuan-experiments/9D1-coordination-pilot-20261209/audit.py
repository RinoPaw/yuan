import numpy as np,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
rows=[json.loads(s) for s in (p/"runs.jsonl").read_text().splitlines()]
assert len(rows)==240
for r in rows:
 tag=f'{r["split"][0]}_{r["lags"][0]}_{r["lags"][1]}_{r["arm"]}_{r["seed"]}'
 f=p/"traces"/(tag+".npz")
 assert hashlib.sha256(f.read_bytes()).hexdigest()==r["sha256"]
 with np.load(f) as z:a=z["trace"]
 n=len(a);assert n==r["steps"] and np.isfinite(a).all()
 eq=lambda a,b:np.testing.assert_allclose(a,b,atol=1e-9,rtol=1e-8)
 eq(a[:,6:8]-a[:,4:6],a[:,14:16]-a[:,18:20]-a[:,21:23]+a[:,23:25])
 eq(1.25*(a[:,10:12]-a[:,8:10]),-a[:,12:14]+1.25*a[:,25:27])
 eq(a[:,16:18],np.cumsum(a[:,12:14]-a[:,14:16],axis=0))
 for k,l in enumerate(r["lags"]):eq(a[:,14+k],np.r_[np.zeros(l),a[:,12+k]][:n])
 eq(a[:-1,6:8],a[1:,4:6]);eq(a[:-1,10:12],a[1:,8:10]);eq(a[:-1,20],a[1:,1])
 b=.075 if r["seed"]%2==0 else -.075
 eq(a[:,20],(a[:,1]+.7*a[:,2]+b*a[:,3])%8)
 eq(a[1:,2],(.7*a[:,2]+b*a[:,3])[:-1])
 assert np.all((a[:,6:8]>=0)&(a[:,6:8]<=2)) and np.all((a[:,10:12]>=0)&(a[:,10:12]<=1))
 assert (a[:-1,6:8]>0).all()
 assert r["alive"]==(n==12000 and (a[-1,6:8]>0).all())
 if n<12000:assert min(a[-1,6:8])==0
out=dict(audited=len(rows),ticks=sum(r["steps"] for r in rows),status="PASS")
(p/"audit.json").write_text(json.dumps(out,indent=2));print(out)
