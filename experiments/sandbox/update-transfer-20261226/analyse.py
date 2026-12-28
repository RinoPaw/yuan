"""Frozen second analysis of stored forecasts. No simulation, no RNG, no environment imports.
Run python3 -B analyse.py path_to_new_output_directory
"""
from pathlib import Path
import numpy as np, csv, json, gzip, sys, hashlib, math
from collections import Counter
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'survival-20261221'/'11-reversible'
H={
 'scored':'37c1df8bf4edd0e6e9f38ae89545b74e1a1c7f987843ed9230de8cb6012ad9be',
 'new':'6c31020395f56d4c66b6eafa4cab3953da36388f3bcca5c74632b91ef1cc6b20',
 'weights':'b07509f00c67572ee3333b64b291c7714ffd4511cd171916227bd2ca9b2debe7'}
TAGS=['stable','noise','shrink','flip','patch','delay']
def load(k):
 p=SRC/(k+'.jsonl.gz')
 assert hashlib.sha256(p.read_bytes()).hexdigest()==H[k]
 with gzip.open(p,'rt') as f:return list(map(json.loads,f))
def parse(k):
 rows=load(k)
 keys=[(r[0],r[1]) for r in rows]
 assert len(set(keys))==len(rows)==288
 assert all(v==6 for v in Counter(s for s,t in keys).values())
 assert all(r[3]==12*int(r[1]=='delay') and len(r[-1])==120 for r in rows)
 data=np.array([r[-1] for r in rows],float)
 assert np.isfinite(data).all() and np.max(abs(data[:,:,1]))<=1
 return keys,data
def save(name,rows):
 with (OUT/name).open('x',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def clip(x):return np.clip(x,-1,1)
def lag(x):return np.pad(x[:,:-1],((0,0),(1,0)))
def build(h,s,o):
 h=clip(h);s=clip(s)
 m=(h+s)*.5;d=(h-s)*.5;r=o-m
 a=lag(r*m)*m;b=lag(r*d)*d
 return m,r,{'two':np.stack([a,b],2),'one':(a+b)[:,:,None],'common':a[:,:,None],
             'diff':b[:,:,None],'static':np.stack([m,d],2)}
def fit(h,s,o):
 m,r,z=build(h,s,o)
 def reg(x):
  d=x.shape[-1];x=x.reshape(-1,d)
  return np.linalg.solve(np.eye(d)+x.T@x,x.T@r.ravel())
 return {k:reg(x) for k,x in z.items()}
def online(x,r):
 # Sufficient statistics strictly before t. Starting correction zero.
 def past(v):return np.cumsum(np.concatenate([np.zeros_like(v[:,:1]),v[:,:-1]],axis=1),axis=1)
 a=x[:,:,0];b=x[:,:,1]
 aa=1+past(a*a);bb=1+past(b*b);ab=past(a*b)
 ar=past(a*r);br=past(b*r)
 return ((bb*ar-ab*br)*a+(aa*br-ab*ar)*b)/(aa*bb-ab**2)
def calc(h,s,o,params):
 m,r,z=build(h,s,o)
 out={'mid':m,'left':clip(h),'right':clip(s),'unit':clip(m+z['one'][:,:,0])}
 for k,c in params.items():
  for n,b in c.items():out[k+n]=clip(m+z[n]@b)
 for n in ['static','two']:out['live_'+n]=clip(m+online(z[n],r))
 return out
def comp(v):
 n=len(v);mu=np.mean(v);hw=2.011740514*float(np.std(v,ddof=1))/math.sqrt(n)
 assert n==48
 return dict(diff=mu,lo=mu-hw,hi=mu+hw,w=int((v<-1.e-12).sum()),tie=int((abs(v)<=1.e-12).sum()),l=int((v>1.e-12).sum()))
def run():
 ka,A=parse('scored');kb,B=parse('new')
 assert set(s for s,t in ka).isdisjoint(s for s,t in kb)
 w={(s,k):v for s,k,v in load('weights')}
 assert len(w)==288 and set(w)==set(kb)
 W=np.asarray([w[key] for key in kb]);assert W.min()>=0 and W.max()<=1
 sub=np.array([t in TAGS[:3] for s,t in ka])
 params={k:fit(X[:,:,2],X[:,:,4],X[:,:,1]) for k,X in [('',A),('norev_',A[sub])]}
 (OUT/'coefficients.json').write_text(json.dumps({k:{n:v.tolist() for n,v in b.items()} for k,b in params.items()},indent=2)+'\n')
 print('params',params)
 scores=[];summary=[];paired=[];bounds=[]
 for pair,left,right in [('HS',2,4),('LP',5,7)]:
  h=B[:,:,left];s=B[:,:,right];o=B[:,:,1]
  out=calc(h,s,o,params)
  # Output at j may not change under any replacement of feedback at j and later.
  for j in [0,1,11,12,23,24,50,119]:
   alt=o.copy();alt[:,j:]*=-1
   compare=calc(h,s,alt,params)
   assert all(np.allclose(v[:,:j+1],compare[k][:,:j+1],rtol=0,atol=1e-12) for k,v in out.items())
  swap=calc(s,h,o,params)
  assert all(np.allclose(swap[k],out[k],atol=1e-12) for k in ['mid','two','one','common','diff','unit','live_static','live_two'])
  # Compare recursive statistics with direct prior-only normal equations on selected prefixes.
  m,r,xx=build(h,s,o)
  for t in [0,1,12,24,60,119]:
   for i in [0,15,287]:
    for n in ['two','static']:
     z=xx[n][i,:t]
     p=clip(m[i,t]+xx[n][i,t]@np.linalg.solve(np.eye(2)+z.T@z,z.T@r[i,:t]))
     assert abs(out['live_'+n][i,t]-p)<1e-10
  out['hybrid']=clip(B[:,:,2]);out['five']=clip(B[:,:,6])
  out['blend']=(1-W)*clip(B[:,:,2])+W*clip(B[:,:,4])
  # Only the evaluation section receives clean targets or timing.
  y=B[:,:,0]
  low=np.minimum(clip(h),clip(s));high=np.maximum(clip(h),clip(s))
  out['oracle_interval']=np.clip(y,low,high)
  roots=sorted(set(r for r,t in kb));D={key:i for i,key in enumerate(kb)}
  groups=np.array([[D[r,t] for t in TAGS] for r in roots])
  for n in [12,24,48,108]:
   js=np.arange(n)[None,:]+np.array([12*int(t=='delay') for r,t in kb])[:,None]
   L={k:np.take_along_axis((v-y)**2,js,1).mean(1)[groups] for k,v in out.items()}
   assert np.all(L['oracle_interval']<=L['mid']+1.e-12)
   for i,(root,t) in enumerate(kb):
    scores.append(dict(pair=pair,root=root,case=t,n=n,**{k:float(v[roots.index(root),TAGS.index(t)]) for k,v in L.items()}))
   for g,ix in list(zip(TAGS,([i] for i in range(6))))+[('all',list(range(6))),('reversed',[3,4,5]),('no_flip',[0,1,2,4,5])]:
    M={k:v[:,ix].mean(1) for k,v in L.items()}
    summary.append(dict(pair=pair,n=n,group=g,**{k:float(v.mean()) for k,v in M.items()}))
    for ref in M:
     if ref=='two':continue
     paired.append(dict(pair=pair,n=n,group=g,rule='two',ref=ref,**comp(M['two']-M[ref])))
    for rule,ref in [('norev_two','mid'),('live_two','mid'),('live_static','two'),('two','oracle_interval'),('common','mid'),('two','norev_two'),('oracle_interval','five')]:
     if rule=='two':continue
     paired.append(dict(pair=pair,n=n,group=g,rule=rule,ref=ref,**comp(M[rule]-M[ref])))
    if n==24 and g=='all': print(pair, {k:round(float(v.mean()),6) for k,v in M.items()})
    if n==24:
     ids=groups[:,ix].ravel()
     def sub(X):return np.take_along_axis(X,js,1)[ids]
     outside=(sub(y)<sub(low))|(sub(y)>sub(high))
     bj=sub(out['two']);beyond=(bj<sub(low))|(bj>sub(high))
     bounds.append(dict(pair=pair,group=g,total=outside.size,outside=int(outside.sum()),
       lower=float(M['oracle_interval'].mean()),mid=float(M['mid'].mean()),ratio=float(M['oracle_interval'].mean()/M['mid'].mean()),
       corrected_beyond=int(beyond.sum()),beyond_better=int((beyond & (abs(bj-sub(y))<abs(sub(m)-sub(y)))).sum())))
 with (SRC/'newpaired.csv').open() as f:
  orig={(int(r['seed']),r['kind']):r for r in csv.DictReader(f)}
 for r in scores:
  if r['pair']=='HS' and r['n']!=108:
   for k,q in [('hybrid','hybrid'),('five','five'),('mid','half'),('blend','blend')]:
    assert abs(r[k]-float(orig[r['root'],r['case']][q+'m'+str(r['n'])]))<1.e-9
 save('paired.csv',paired);save('means.csv',summary);save('by_root.csv',scores);save('bounds.csv',bounds)
 print('PASS data, no overlapping roots, causal prefixes, symmetry, direct solves, archived score reproduction (3456 checks)')
if __name__=='__main__':
 OUT=Path(sys.argv[1]);OUT.mkdir(mode=0o700,exist_ok=False)
 run()
