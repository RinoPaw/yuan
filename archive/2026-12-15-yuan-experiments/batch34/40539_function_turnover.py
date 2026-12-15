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
 return set(funcs)

rows=[]
for L in (16,32):
 for m in range(6):
  for seed in range(16):
   def read(t):return np.fromfile(O/f'construct_{L}_{m}_{seed}_0_{t*L*L}.bin',dtype=np.uint8)[L*L:].reshape(L,L)
   a,b,c=[read(t) for t in (0,128,512)];A,B,C=map(assay,(a,b,c))
   # All newly observed functional types relative to initial state. This is a frozen assay, not proof of endogenous use.
   novel=C-A;removed=assay(np.where(np.isin(c,initial),c,a))
   null=[]
   for _ in range(4):
    v=assay(rng.permutation(c.ravel()).reshape(L,L));null.append(len(v-A))
   rows.append(dict(L=L,mode=m,seed=seed,new=len(novel),lost=len(A-C),early_retained=len((B-A)&C),late_new=len(C-(A|B)),new_null=float(np.mean(null)),new_absent_after_replacement=len(novel-removed)))
(O/'40539_function_turnover.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for m in range(6):
  a=[r for r in rows if r['L']==L and r['mode']==m];print(L,m,{k:round(st.mean(r[k] for r in a),3) for k in ('new','lost','early_retained','late_new','new_null','new_absent_after_replacement')})
