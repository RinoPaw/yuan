from pathlib import Path
import numpy as np,json,subprocess,shutil,os,sys
from importlib import import_module
m=import_module('40506_scc');B=m.B;O=m.O
mode=int(sys.argv[1]);regime=sys.argv[2]
c=next(r for r in json.load(open(O/'40508_frozen_intervention.json')) if r['cycle_late']>0 and r['lineage']==mode)
d=B/str(mode);w=(d/'initial.bin').stat().st_size//2336
f=max((d/'native').glob('*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
s=np.memmap(f,dtype='<u4',mode='r',shape=(584,w))[:,c['world']].copy()
z=s[8:].reshape(64,9);node=c['cycle_node'];comp=next(v for v in m.components(m.graph(z)) if v>>node&1)
internal=[(i,k) for i in range(64) if comp>>i&1 for k in range(3) if int(z[i,k+1])<64 and comp>>int(z[i,k+1])&1]
outside=[(i,k) for i in range(64) for k in range(3) if int(z[i,k+1])<64 and not (comp>>i&1 and comp>>int(z[i,k+1])&1)]
rng=np.random.default_rng(40510);S=32
seeds=rng.integers(1,2**32,size=S,dtype=np.uint32)
a=np.tile(s,(S,3,2,1))
def cut(v,edges):
 q=v[8:].reshape(64,9)
 for i,k in edges:
  src=int(q[i,1+k]);assert src<64
  slots=np.flatnonzero(q[src,4:6]==i);assert len(slots)==1
  q[src,4+slots[0]]=64;q[i,1+k]=64;q[i,6+k]=0;v[3]+=1
for j in range(S):
 a[j,:,:,0]=seeds[j]
 controls=[outside[k] for k in rng.choice(len(outside),len(internal),replace=False)]
 for v in range(2):
  cut(a[j,1,v],internal);cut(a[j,2,v],controls)
 a[j,:,1,8+9*node]^=1
W=S*6;dest=O/'40510_dynamic'/f'{mode}_{regime}';dest.mkdir(parents=True,exist_ok=True)
for n in ('evolve.exe','evolve.spv'):shutil.copy2(B.parents[1]/n,dest/n)
prev=dest/'input.bin';a.reshape(W,584).T.copy().tofile(prev)
env=os.environ.copy();env['PATH']=r'D:\Environment\msys64\clang64\bin;'+env['PATH']
rows=[];ar,cr=(900,1600) if regime=='native' else (0,0)
for delta in (1024,7168,57344,196608):
 r=subprocess.run([str(dest/'evolve.exe'),str(W),'1024',str(delta//1024),str(mode),str(ar),str(cr),'40510','run',str(prev)],cwd=dest,env=env,capture_output=True,text=True,check=True,timeout=35)
 prev=dest/r.stdout.strip().splitlines()[-1]
 x=np.memmap(prev,dtype='<u4',mode='r',shape=(584,W)).T.reshape(S,3,2,584)
 q=x[:,:,:,8:].reshape(S,3,2,64,9)
 for j in range(S):
  for k,label in enumerate(('intact','cycle_cut','outside_cut')):
   u,v=q[j,k]
   rows.append(dict(seed=int(seeds[j]),t=int(x[j,k,0,1])-int(s[1]),treatment=label,state_difference=float(np.mean((u[:,0]&1)!=(v[:,0]&1))),rule_difference=float(np.mean((u[:,0]&510)!=(v[:,0]&510))),edge_difference=float(np.mean(u[:,1:4]!=v[:,1:4])),original_scc_present=comp in m.components(m.graph(u))))
 (dest/'results.json').write_text(json.dumps(rows,indent=2))
for t in sorted({r['t'] for r in rows}):
 print(t, {k:dict(state_nonzero=sum(r['state_difference']>0 for r in rows if r['t']==t and r['treatment']==k),scc=sum(r['original_scc_present'] for r in rows if r['t']==t and r['treatment']==k),mean_state=round(float(np.mean([r['state_difference'] for r in rows if r['t']==t and r['treatment']==k])),6)) for k in ('intact','cycle_cut','outside_cut')})

