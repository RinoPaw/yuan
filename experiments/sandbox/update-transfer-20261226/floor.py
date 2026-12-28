"""Post-hoc information bound on 11B. No use of targets in a predictor."""
import analyse
from analyse import *
def bound():
 keys,B=parse('new')
 tab={key:B[i] for i,key in enumerate(keys)}
 stats=[]; hist=Counter()
 for root in sorted(set(r for r,k in keys)):
  streams={k:tab[root,k] for k in TAGS}
  # Positions and columns specified in run.py. Side info from current outcome never enters group keys.
  for k in TAGS:
   assert np.array_equal(streams[k][0,2:8],streams['stable'][0,2:8])
  assert np.array_equal(streams['stable'][:12,1:8],streams['delay'][:12,1:8])
  assert np.array_equal(streams['stable'][12,2:8],streams['delay'][12,2:8])
  assert streams['stable'][0,0]==-streams['flip'][0,0]
  groups={}
  for k,X in streams.items():
   start=12 if k=='delay' else 0
   for t in range(start,start+24):
    obs=(t,tuple(X[:t,1]),tuple(X[:t+1,2:8].ravel()))
    groups.setdefault(obs,[]).append(X[t])
  assert sum(map(len,groups.values()))==144
  for pair,(i,j) in [('HS',(2,4)),('LP',(5,7))]:
   U=C=D=F=V=M=0.; ct=0
   for key,G in groups.items():
    x=np.stack(G);y=x[:,0];n=len(y);mu=y.mean()
    assert np.all(x[:,[i,j]]==x[0,[i,j]])
    lo,hi=sorted(clip(x[0,[i,j]]))
    U+=np.sum((y-mu)**2)
    C+=np.sum((y-np.clip(mu,lo,hi))**2)
    D+=n*(mu-np.clip(mu,lo,hi))**2
    F+=np.sum((y-np.clip(y,lo,hi))**2)
    V+=np.sum((y-clip(x[:,6]))**2)
    M+=np.sum((y-(lo+hi)/2)**2)
    if np.ptp(y)>0:ct+=n
    if pair=='HS':hist[n]+=1
   assert abs(U+D-C)<1e-10 and U<=V+1e-12 and C<=M+1e-12 and F<=C+1e-12
   stats.append(dict(pair=pair,root=root,ambiguous=ct,n=144,any=U/144,interval=C/144,restriction=D/144,point=F/144,mid=M/144,five=V/144))
 save('prefix_by_root.csv',stats)
 print('groups by number of branch records',dict(hist))
 for pair in ['HS','LP']:
  K=[r for r in stats if r['pair']==pair]
  print(pair,'ambiguous records',sum(r['ambiguous'] for r in K))
  X={k:np.array([r[k] for r in K]) for k in ['any','interval','restriction','point','mid','five']}
  print({k:float(v.mean()) for k,v in X.items()})
  print('interval-five',comp(X['interval']-X['five']))
  print('per-root interval worse',sum(X['interval']>X['five']))
if __name__=='__main__':
 analyse.OUT=Path(sys.argv[1]);analyse.OUT.mkdir(mode=0o700,exist_ok=False)
 bound()
