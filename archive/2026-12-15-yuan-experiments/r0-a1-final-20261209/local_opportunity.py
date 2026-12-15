import json,numpy as np
from pathlib import Path
from collections import defaultdict
from fixture_observer import partition
P=Path(__file__).resolve().parent
def nb(i,d):
 return ((i//32+(d==0)-(d==1))%32)*32+(i%32+(d==2)-(d==3))%32
def ev(r,i):return (r>>(3*i))&7
def analyze(s):
 h=np.fromfile(P/f'log_2_{s}.bin',dtype='<u8').reshape(-1,8)
 f=np.fromfile(P/f'flux_2_{s}.bin',dtype='<u8').reshape(-1,10)
 fifo=np.load(P/f'fifo_{s}.npy');ids={int(r[2]):int(r[3]) for r in h if r[1]!=2}
 b=h[h[:,1]==1];z=b[:,0]<524288
 a=np.array([(ids[int(r[4])],int(r[3])) for r in b[z]])
 c=np.array([(ids[int(r[5])],int(r[3])) for r in b[z] if r[5]])
 labs=[partition([(v[z,5].astype(int),v[z,9].astype(int)),(a[:,0],a[:,1]),(c[:,0],c[:,1])],32)[0] for v in (f,fifo)]
 events=np.fromfile(P/f'events_{s}.bin',dtype='<u8').reshape(-1,8)
 state=[None]*1024;hp=bi=0;counts=np.zeros((1024,4),int)
 pools=[[defaultdict(float) for k in range(4)] for i in range(1024)]
 obs=np.zeros((2,3));expected=np.zeros((2,3));den=np.zeros(3,int)
 alternatives=np.zeros(2,int);tot=np.zeros(2,int);choices=np.zeros(2,float)
 def advance(row):
  t,kind,uid,site,pa,pb,g,r=map(int,row)
  if kind==2:
   assert state[site] is not None and state[site][0]==uid
   state[site]=None
  else:
   assert state[site] is None
   state[site]=(uid,g,r)
 for t,kind,i,j,k,uid,g,r in events.tolist():
  while hp<len(h) and (int(h[hp,0])<t or (int(h[hp,0])==t and int(h[hp,1])!=1)):
   advance(h[hp]);hp+=1
  hold=t>=524288
  if kind==0:
   cand=[nb(j,d) for d in range(4) if state[nb(j,d)] is not None and ev(state[nb(j,d)][2],0)&3==k]
   assert i in cand and state[i][0]==uid
   for origin in cand:pools[j][k][origin]+=1/len(cand)
   counts[j,k]+=1
