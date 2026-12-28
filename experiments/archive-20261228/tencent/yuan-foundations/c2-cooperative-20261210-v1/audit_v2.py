"""Read-only C2-X proposal, lineage, and resource-ledger audit."""
import csv,json,sys,hashlib
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]).resolve();N=1024;L=32;on=512*N;H=1024*N
def read(d,f,w):return np.fromfile(d/f,dtype='<u8').reshape(-1,w).astype(np.int64)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ev(p,i):return (p>>(3*i))&7
def comp(a,b):
 a,b=np.broadcast_arrays(a,b);r=np.zeros(a.shape,dtype=np.int64)
 for i in range(8):r|=ev(a,ev(b,i))<<(3*i)
 return r
def product(r,choice,act):
 return np.where(act,ev(r,0)&3,4*(ev(r,np.where(choice,1,3))&3)+(ev(r,np.where(choice,2,4))&3))
def elig(prod,act,f,v,e):
 return np.where(act,((f>>prod)&1).astype(bool)&(e>0),((f>>(prod%4))&1).astype(bool)&((v>>(prod//4))&1).astype(bool))
def nb(i,d):return ((i//L+(d==0).astype(int)-(d==1).astype(int))%L)*L+(i%L+(d==2).astype(int)-(d==3).astype(int))%L
def rows(d,f):return list(csv.DictReader((d/f).open()))
def snapname(r):return 'history_'+'_'.join(r[k] for k in ['L','chem','seed','mode','rate','arm','t'])
def lookup(keys,t,hkeys,ht,hval,default):
 out=np.full(len(keys),default,dtype=np.int64)
 for k in np.unique(keys):
  idx=np.flatnonzero(keys==k);sel=np.flatnonzero(hkeys==k)
  if not len(sel):continue
  z=np.searchsorted(ht[sel],t[idx],side='right')-1
  m=z>=0;out[idx[m]]=hval[sel[z[m]]]
 return out
result=[]
for seed in map(int,sys.argv[2:]):
 ref=root/str(seed)/'I';previous=root.parent/('c2-local-context-20261210-v1/runs' if seed==261600 else f'c2-multiverse-20261210-v1/{seed}/runs')
 prefix={}
 for name,w in [('lineage.bin',8),('events.bin',8),('flux.bin',10),('joins.bin',8),('contexts.bin',9),('proposals.bin',21)]:
  z=read(ref,name,w);prefix[name]=z[z[:,0]<on]
 snaps=[snapname(r) for r in rows(ref,'run.csv') if int(r['t'])<=on]
 for arm in 'OIRX':
  d=root/str(seed)/arm;legacy=0
  if arm in 'OI':
   for path in (previous/arm).iterdir():
    if path.name in ['manifest.json','run.err']:continue
    assert digest(path)==digest(d/path.name),(seed,arm,path.name)
    legacy+=1
  h=read(d,'lineage.bin',8);e=read(d,'events.bin',8);f=read(d,'flux.bin',10);j=read(d,'joins.bin',8);c=read(d,'contexts.bin',9);p=read(d,'proposals.bin',21)
  for name,z in [('lineage.bin',h),('events.bin',e),('flux.bin',f),('joins.bin',j),('contexts.bin',c),('proposals.bin',p)]:
   assert np.all(np.diff(z[:,0])>=0)
   if arm!='O' or name in ['lineage.bin','events.bin','flux.bin']:assert np.array_equal(z[z[:,0]<on],prefix[name]),(arm,name)
  for name in snaps:
   for ext in ['.bin','.edges']:assert digest(d/(name+ext))==digest(ref/(name+ext))
  for r in rows(d,'run.csv'):
   a=np.fromfile(d/(snapname(r)+'.bin'),dtype='<i4').reshape(N,11);g=a[:,0];q=g>=0
   mass=a[:,2:6].sum(0)+a[:,6:10].sum(0)+np.bincount(g[q]//4,minlength=4)+np.bincount(g[q]%4,minlength=4)
   assert mass.tolist()==[int(r['mass'+str(k)]) for k in range(4)]
   energy=int(a[:,1].sum()+a[:,6:10].sum())
   assert energy==int(r['energy']) and energy+int(r['heat'])==int(r['e0'])+int(r['feed'])
  born=h[h[:,1]!=2];birth=h[h[:,1]==1];n=int(born[:,2].max())+1
  assert np.array_equal(born[:,2],np.arange(1,n))
  rule=np.full(n,0xffffffff,dtype=np.int64);rule[born[:,2]]=born[:,7]
  bt=np.full(n,H,dtype=np.int64);bt[born[:,2]]=born[:,0]
  t,kind,i,di,pa,pb,P,Q,choice,bit,linked,coop,ae,te,fm,vm,donor,z,eligible,success,child=p.T;act=kind==0
  assert len(np.unique(t))==len(t) and np.all((kind==0)|(kind==1))
  assert np.all((ae>=0)&(ae<=4)&(te>=0)&(te<=4)&(fm>=0)&(fm<16)&(vm>=0)&(vm<16))
  assert np.all(np.isin(choice,[0,1])) and np.all(np.isin(bit,[