import sys,numpy as np,json
from engine import O,W,evolve,read,save
mode,seed=map(int,sys.argv[1:]);d=O/'history'/f'{mode}_{seed}';d.mkdir(parents=True,exist_ok=True)
src=O/'cohort'/f'{mode}_{seed}'/f'state_{seed}_{mode}_{W}_131072.bin'
a=read(src,W).copy();x=[]
for h in (1,2):
 b=evolve(d/f'exposure{h}',W,mode+16*h,seed,32768,src)
 b=evolve(d/f'wash{h}',W,mode,seed,32768,b)
 x.append(read(b,W).copy())
a,b=x;z=np.stack(x,axis=1);q=z[:,:,8:].reshape(W,2,64,9)
# State reset, identical RNG, retain prior topology/rules. Frozen standardized probe.
g=q[:,:,:,0];e=q[:,:,:,1:4];safe=np.minimum(e,63);ix=np.arange(W)[:,None,None,None];jx=np.arange(2)[None,:,None,None]
v=np.zeros_like(g);rng=np.random.default_rng(40516);seq=rng.integers(0,2,size=(128,1,1,64,3),dtype=np.uint32)
trace=[]
for u in seq:
 t=np.where(e==64,u,v[ix,jx,safe]);v=(np.where(t[:,:,:,2],(g>>5)&15,(g>>1)&15)>>(t[:,:,:,0]+2*t[:,:,:,1]))&1;trace.append(v.copy())
trace=np.array(trace)
# fixed feature map; no training or selection inside world
features=np.concatenate([trace[-64:].mean(0),(trace[1:]!=trace[:-1]).mean(0)],axis=2)
rows=dict(mode=mode,seed=seed,W=W,probe_difference=float(np.mean(trace[-64:, :,0]!=trace[-64:,:,1])),edge_diff=float(np.mean(e[:,0]!=e[:,1])),rule_diff=float(np.mean((g[:,0]&510)!=(g[:,1]&510))),features=features.tolist())
save(d/'probe.json',rows)
print(mode,seed,{k:rows[k] for k in ('probe_difference','edge_diff','rule_diff')})

