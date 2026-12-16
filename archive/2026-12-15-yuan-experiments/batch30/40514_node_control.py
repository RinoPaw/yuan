import numpy as np,json,subprocess,os,sys,shutil
from importlib import import_module
m=import_module('40506_scc');O=m.O;B=m.B;mode=int(sys.argv[1])
c=next(r for r in json.load(open(O/'40508_frozen_intervention.json')) if r['cycle_late']>0 and r['lineage']==mode)
d=B/str(mode);w=(d/'initial.bin').stat().st_size//2336;f=max((d/'native').glob('*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
s=np.memmap(f,dtype='<u4',mode='r',shape=(584,w))[:,c['world']].copy();z=s[8:].reshape(64,9);node=c['cycle_node'];adj=m.graph(z)
cy=set(i for v in m.components(adj) for i in range(64) if v>>i&1)
deg=[(adj[i].bit_count(),sum(bool(v>>i&1) for v in adj)) for i in range(64)]
def distance(i):return sum(abs(a-b) for a,b in zip(deg[node],deg[i]))
outside=set(range(64))-cy;best=min(map(distance,outside));matched=sorted(i for i in outside if distance(i)==best)
rng=np.random.default_rng(4051400+mode);S=128;W=S*6;a=np.tile(s,(S,3,2,1));seeds=rng.integers(1,2**32,size=S,dtype=np.uint32)
ctrl=rng.choice(matched,S);random=rng.integers(0,64,size=S)
for j in range(S):
 a[j,:,:,0]=seeds[j]
 for k,v in enumerate((node,ctrl[j],random[j])):a[j,k,1,8+9*v]^=1
dest=O/'40514_node_control'/str(mode);dest.mkdir(parents=True,exist_ok=True)
for n in ('evolve.exe','evolve.spv'):shutil.copy2(B.parents[1]/n,dest/n)
prev=dest/'input.bin';a.reshape(W,584).T.copy().tofile(prev)
env=os.environ.copy();env['PATH']=r'D:\Environment\msys64\clang64\bin;'+env['PATH']
rows=[]
for delta in (1024,7168,57344,196608):
 r=subprocess.run([str(dest/'evolve.exe'),str(W),'1024',str(delta//1024),str(mode),'900','1600','40514','run',str(prev)],cwd=dest,env=env,capture_output=True,text=True,check=True,timeout=35)
 prev=dest/r.stdout.strip().splitlines()[-1];x=np.memmap(prev,dtype='<u4',mode='r',shape=(584,W)).T.reshape(S,3,2,584);q=x[:,:,:,8:].reshape(S,3,2,64,9)
 assert np.all(q[:,0,0]==q[:,1,0]) and np.all(q[:,0,0]==q[:,2,0])
 for j in range(S):
  for k,label in enumerate(('cycle','degree_matched','random')):
   u,v=q[j,k];rows.append(dict(seed=int(seeds[j]),node=int((node,ctrl[j],random[j])[k]),t=int(x[j,k,0,1])-int(s[1]),arm=label,state=float(np.mean((u[:,0]&1)!=(v[:,0]&1))),rule=float(np.mean((u[:,0]&510)!=(v[:,0]&510))),edge=float(np.mean(u[:,1:4]!=v[:,1:4]))))
 (dest/'results.json').write_text(json.dumps(dict(candidate=c,degree=deg[node],matched_nodes=matched,degree_distance=best,rows=rows),indent=2))
print('candidate',mode,'degree',deg[node],'matched',matched,'distance',best)
for t in sorted({r['t'] for r in rows}):
 print(t,{k:dict(nonzero=sum(r['state']>0 for r in rows if r['t']==t and r['arm']==k),state=round(float(np.mean([r['state'] for r in rows if r['t']==t and r['arm']==k])),5),edge=round(float(np.mean([r['edge'] for r in rows if r['t']==t and r['arm']==k])),5)) for k in ('cycle','degree_matched','random')})

