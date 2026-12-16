"""Deterministic development-only A/L2/EQ rebuild; no old solution, RNG or dynamics."""
import hashlib
import io
import json
import platform
import sys
from pathlib import Path
import zipfile

import numpy as np
import scipy
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.sparse.csgraph import connected_components

THRESH = 1e-12
def sha(b):
    return hashlib.sha256(b).hexdigest()

if not __debug__:
    raise RuntimeError("assertions required")
out = Path(sys.argv[2])
out.mkdir(exist_ok=False)
raw = Path(sys.argv[1]).read_bytes()
assert sha(raw) == "f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19"
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    inputs = {s:z.read("0."+s) for s in ("states","macro","projection","events")}
def tab(k):
    return np.loadtxt(io.BytesIO(inputs[k]), dtype=np.int64).T

ids, mult, E, K, M, F, W, A, B = tab("states")
gid, g, me, mk, mm, mf, mw, ma, mb = tab("macro")
h, v, count = tab("projection")
i, j, slot, q = tab("events")
n = len(ids)
assert (n, int(mult.sum()), len(gid), len(i)) == (15284, 679127, 43553, 347490)
assert np.array_equal(ids,np.arange(n)) and np.all(mult>0)
assert np.all(np.diff(gid)>0) and np.all(count>0)
mi = np.searchsorted(gid,v)
assert np.array_equal(gid[mi],v)
assert np.array_equal(np.bincount(h,weights=count),mult)
assert np.array_equal(np.bincount(mi,weights=count),g)
for o,m in zip((E,K,M,F,W,A,B),(me,mk,mm,mf,mw,ma,mb)):
    assert np.array_equal(o[h],m[mi])
assert set(slot)==set(range(7)) and np.array_equal(q,np.array([189,189,756,189,108,63,21])[slot])
for k in range(7):
    a=slot==k
    Q=sparse.coo_matrix((q[a]*mult[i[a]],(i[a],j[a])),shape=(n,n)).tocsr()
    assert (Q-Q.T).nnz==0

logw=(-E-20*M+6*F+6*W)/20.-K*np.log(2.)
eq=mult*np.exp(logw)
eq/=eq.sum()
logm=(-me-20*mm+6*mf+6*mw)/20.-mk*np.log(2.)
macro=g*np.exp(logm)
macro/=macro.sum()
dM,dF,dW=[a[j]-a[i] for a in (M,F,W)]
b=slot==4
work=np.where(b,-20*dM+6*dF+6*dW,0)
assert np.array_equal(work,-20*dM+6*dF+6*dW)
zeta=(E[j]-E[i]-work)/20.+(K[j]-K[i])*np.log(2.)
p=q/24192.*np.exp(-np.maximum(0.,zeta))
rev=q/24192.*np.exp(-np.maximum(0.,-zeta))
diag=1.-np.bincount(i,weights=p,minlength=n)
assert np.min(diag)>=0
P=(sparse.coo_matrix((p,(j,i)),shape=(n,n)).tocsr()+sparse.diags(diag)).tocsr()
assert connected_components(P,directed=True,connection="strong",return_labels=False)==1
assert np.max(abs(np.asarray(P.sum(axis=0)).ravel()-1.))<=THRESH
L=(sparse.eye(n,format="csc")-P.tocsc()).tocsc()
a=int(np.argmax(eq))
keep=np.arange(n)!=a
lu=splu(L[keep,:][:,keep].tocsc(),permc_spec="COLAMD",diag_pivot_thresh=1.,options={"Equil":True,"IterRefine":"NOREFINE"})
x=np.ones(n,dtype="<f8")
x[keep]=lu.solve(-L[keep,a].toarray().ravel())
x/=x.sum()
assert np.all(np.isfinite(x)) and np.all(x>0) and abs(x.sum()-1)<=THRESH
vec=out/"A_EQ.npy"
with vec.open("xb") as f:
    np.save(f,x,allow_pickle=False)
blob=vec.read_bytes()
y=np.load(io.BytesIO(blob),allow_pickle=False)
assert np.array_equal(y,x)
p0=eq/mult
u=y/mult
fwd=u[i]*p
rv=u[j]*rev
actual=y[i]*p
pr=np.bincount(mi,weights=u[h]*count,minlength=len(gid))
grid=np.bincount(gid//16,weights=pr)
grid_ref=np.bincount(gid//16,weights=macro)
metrics={
 "theoretical_DB_abs":float(np.max(abs(p0[i]*p-p0[j]*rev))),
 "theoretical_DB_log":float(np.max(abs(np.log(p0[i]*p)-np.log(p0[j]*rev)))),
 "macro_L1":float(abs(pr-macro).sum()),
 "stationary_L1":float(abs(P@y-y).sum()),
 "net_chemical":float(actual@np.where((slot==3)|(slot==5),dW,0)),
 "boundary_power":float(actual@(work/20.)),
 "entropy":float(actual@np.log(fwd/rv)),
}
logerr=abs(np.log(fwd)-np.log(rv))
w=int(logerr.argmax())
maxlog=float(logerr[w])
report=dict(status="PASS" if all(abs(z)<=THRESH for z in metrics.values()) else "FAIL",
 seed=None,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
 raw_sha256=sha(raw),tables_sha256={k:sha(t) for k,t in inputs.items()},
 vector_sha256=sha(blob),anchor=a,scope=[n,int(mult.sum()),len(gid),len(i)],
 metrics=metrics,grid_L1=float(abs(grid-grid_ref).sum()),
 saved_DB_abs=float(np.max(abs(fwd-rv))),saved_DB_log=maxlog,saved_DB_log_flag=maxlog>THRESH,
 worst_channel=[int(i[w]),int(j[w]),int(slot[w]),int(q[w])])
body=json.dumps(report,allow_nan=False,sort_keys=True,indent=2)+"\n"
with (out/"RESULT.json").open("x") as f:
    f.write(body)
print(body,end="")
sys.exit(0 if report["status"]=="PASS" else 2)
