import json,hashlib,sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.stats import t
p=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(p).hexdigest()=="4a85ec812f5f180f34ba1d6255187870bcbe3f8404f708e5332ddf8c52d74491"
arms=defaultdict(list)
metrics=("port_per_tick","legal_share","phi_legal_over_baseline","legal_per_tick")
for line in p.splitlines():
 r=json.loads(line); c=r["config"]; assert r["ok"]
 def window(i,j):
  lo,hi=(r["checkpoints"][k-1] for k in (i,j))
  assert (lo["tick"],hi["tick"])==(i*10_000_000,j*10_000_000)
  P,L,B=(hi[k]-lo[k] for k in ("port_integral","legal_integral","births"))
  T=hi["tick"]-lo["tick"]
  return np.array([P/T,L/P,9216*B/L,L/T])
 x,y=window(6,8),window(8,10)
 arms[c["arm"]].append((x,y))
def summary(x):
 n=len(x); assert n==48
 M=float(np.mean(x)); H=float(t.ppf(.975,n-1)*np.std(x,ddof=1)/n**.5)
 return [M,M-H,M+H]
out={}
for a,pairs in sorted(arms.items()):
 name=["A","A2","A3"][a//2]+"/"+["EQ","DRIVE"][a%2]
 x=np.array(pairs)
 out[name]={k:{"60_80":float(x[:,0,z].mean()),"80_100":float(x[:,1,z].mean()),
                     "paired_difference_ci95":summary(x[:,1,z]-x[:,0,z])} for z,k in enumerate(metrics)}
print(json.dumps(out,indent=2,allow_nan=False))
