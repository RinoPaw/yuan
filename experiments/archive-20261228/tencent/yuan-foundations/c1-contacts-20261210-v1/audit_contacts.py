"""Independent contact event reconstruction and native snapshot audit."""
import sys,json,csv,hashlib
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);arm=sys.argv[2];d=root/'runs'/arm
N=4096;H=2048*N
def read(f,w):
 p=d/f
 assert p.stat().st_size%(8*w)==0
 return np.memmap(p,dtype='<u8',mode='r').reshape(-1,w) if p.stat().st_size else np.empty((0,w),dtype=np.uint64)
h=read('lineage.bin',8);born=h[h[:,1]!=2];dead=h[h[:,1]==2]
n=int(born[:,2].max())+1
bt=np.full(n,-1,dtype=np.int64);dt=np.full(n,H,dtype=np.int64);site=np.full(n,-1,dtype=np.int64);rule=np.zeros(n,dtype=np.int64)
bt[born[:,2]]=born[:,0];dt[dead[:,2]]=dead[:,0];site[born[:,2]]=born[:,3];rule[born[:,2]]=born[:,7]
def nb(i,z):return ((i//64+(z==0)-(z==1)+64)%64)*64+(i%64+(z==2)-(z==3)+64)%64
e=read('contacts.bin',8);m=len(e);key=np.empty(m,dtype=np.int32);delta=np.empty(m,dtype=np.int8);energy=np.empty(m,dtype=np.int8)
last=-1;live=0;count=np.zeros(3,dtype=np.int64)
for start in range(0,m,100000):
 end=min(m,start+100000)
 t,why,i,z,a,b,k,logged=e[start:end].astype(np.int64).T
 assert np.all(t[1:]>=t[:-1]) and t[0]>=last and t[-1]<H
 last=t[-1]
 assert np.all((why>=0)&(why<=2)&(i>=0)&(i<N)&(z>=0)&(z<4)&(a>0)&(a<n)&(b>0)&(b<n)&(k>=0)&(k<=2))
 j=nb(i,z)
 assert np.all((site[a]==i)&(site[b]==j)&(bt[a]<=t)&(bt[b]<=t))
 assert np.all((dt[a]>=t)&(dt[b]>=t))
 assert np.all(np.where(why==2,(dt[a]==t)|(dt[b]==t),(dt[a]>t)&(dt[b]>t)))
 x=((rule[a]>>(6*z))&7)==((rule[b]>>(6*(z^1)))&7)
 y=((rule[a]>>(6*z+3))&7)==((rule[b]>>(6*(z^1)+3))&7)
 expected=np.ones(len(t),dtype=int) if arm in 'UV' else x.astype(int)+y.astype(int)
 assert np.array_equal(k,expected)
 key[start:end]=np.where(z%2==0,2*i+z//2,2*j+z//2)
 de=np.where(why==0,1,-1);delta[start:end]=de;energy[start:end]=-de*k
 cl=live+np.cumsum(de);assert