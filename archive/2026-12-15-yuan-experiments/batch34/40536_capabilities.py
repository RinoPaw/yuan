import pathlib,csv,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent
rng=np.random.default_rng(40536)
initial=[6,7,8,14]
def combine(a,b,g):
 z=np.zeros_like(a,dtype=np.uint16)
 for k,v in enumerate(((~a)&(~b),a&(~b),(~a)&b,a&b)):
  z|=np.where((g>>k)&1,v,0).astype(np.uint16)
 return z
def assay(g):
 # Exact three-layer, two-neighbor directional circuit, frozen rules.
 L=g.shape[0];dirs=[(-1,0),(1,0),(0,-1),(0,1)]
 # use perpendicular pairs, no opposite directions
 pairs=[(dirs[i],dirs[j]) for i in (0,1) for j in (2,3)]
 funcs=[];counts=[]
 for d,k in pairs:
  a=[np.full((L,L),sum(((q>>i)&1)<<q for q in range(16)),dtype=np.uint16) for i in range(4)]
  for level in (2,1,0):
   out=[]
   for i in range(level+1):
    offset=(i*d[0]+(level-i)*k[0],i*d[1]+(level-i)*k[1])
    r=np.roll(g,(-offset[0],-offset[1]),axis=(0,1))
    out.append(combine(a[i+1],a[i],r))
   a=out
  t=a[0];ok=np.ones_like(t,dtype=bool)
  for i,mask in enumerate((0x5555,0x3333,0x0f0f,0x00ff)):ok&=((t^(t>>(1<<i)))&mask)!=0
  funcs.extend(map(int,t[ok]));counts.append(float(ok.mean()))
 return dict(frac=float(np.mean(counts)),unique=len(set(funcs)))
rows=[]
for L in (16,32):
 for m in range(6):
  for s in range(16):
   def read(t,a=0):return np.fromfile(O/f'construct_{L}_{m}_{s}_{a}_{t*L*L}.bin',dtype=np.uint8)[L*L:].reshape(L,L)
   a,b,c=[read(t) for t in (0,128,512)]
   for label,z in [('initial',a),('early',b),('late',c),('shuffle',rng.permutation(c.ravel()).reshape(L,L)),('novel_removed',np.where(np.isin(c,initial),c,b)),('fork_native',read(640,1)),('fork_rewind',read(640,2)),('fork_shuffle',read(640,3))]:
    # novel_removed is a partial rewind, early tables may also be novel; separate true removal
    if label=='novel_removed':z=np.where(np.isin(c,initial),c,a)
    rows.append(dict(L=L,mode=m,seed=s,arm=label,**assay(z)))
(O/'40536_capabilities.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for m in range(6):
  a=[r for r in rows if r['L']==L and r['mode']==m]
  print(L,m,{k:[round(st.mean(r[v] for r in a if r['arm']==k),4) for v in ('frac','unique')] for k in ('initial','early','late','shuffle','novel_removed','fork_native','fork_rewind','fork_shuffle')})

